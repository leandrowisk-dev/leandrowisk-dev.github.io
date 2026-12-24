"""
Versão leve do Venâncio, textura: abrir o UV, passar a cheia para o atlas (cor, normal, ORM, emissão) e gravar o `.glb`.

A passagem é por raio: cada texel da leve sai do ponto dele, ao longo da normal, até a peça de mesmo nome na cheia, e traz a
cor e o relevo de lá. A forma que a redução tirou e a trama do pano viram mapa de normal.
"""
from __future__ import annotations

import io
import json
import struct

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image
from scipy.ndimage import distance_transform_edt

import leve_malha as M
from leve_malha import unit


def lin(s):
    s = np.asarray(s, np.float32)
    return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


# ==========================================================================
# Normais, UV e tangentes da malha leve
# ==========================================================================
def normais_canto(m, carta, vinco=66.0):
    """Normal por canto (m,3,3). Os cantos do mesmo ponto na mesma carta de UV dividem a normal (nenhum vértice repetido à toa);
    entre cartas, a quina mais aberta que `vinco` também sai lisa. O resto da forma vem do mapa de normal."""
    nf, A = m.normais(), m.areas()
    P = m.V[m.F]
    ang = np.stack([np.arccos(np.clip((unit(P[:, (i + 1) % 3] - P[:, i]) * unit(P[:, (i + 2) % 3] - P[:, i])).sum(1), -1, 1))
                    for i in range(3)], 1)
    G = (m.solda()[m.F] + (m.g * 10_000_000)[:, None]).ravel()       # peças diferentes não se misturam
    ordem = np.argsort(G, kind="stable")
    ini = np.flatnonzero(np.r_[True, np.diff(G[ordem]) > 0, True])
    r, cos, w = np.zeros((len(G), 3)), np.cos(np.radians(vinco)), (ang * np.sqrt(A)[:, None]).ravel()
    for a, b in zip(ini[:-1], ini[1:]):
        c = ordem[a:b]
        n, wc, cc = nf[c // 3], w[c], carta[c // 3]
        for k in np.unique(cc):
            q = cc == k
            x = unit((n[q] * wc[q, None]).sum(0))
            s = (n @ x > cos) * wc
            y = (n * s[:, None]).sum(0) if s.any() else x
            r[c[q]] = y if y @ x > 0.3 * np.linalg.norm(y) else x
    r = unit(r).reshape(-1, 3, 3)
    ruim = np.linalg.norm(r, axis=2) < 0.5
    r[ruim] = np.repeat(nf[:, None], 3, 1)[ruim]
    return r


def normais_em_pose(m, carta, em_pose):
    """`normais_canto`, com as peças de `em_pose` {grupo: matrizes} medidas posadas e trazidas de volta ao descanso."""
    nc = normais_canto(m, carta)
    for k, B in (em_pose or {}).items():
        q = m.g == k
        n = normais_canto(M.Malha(m.posar(B), m.F, m.W).faces(q), carta[q])
        G = np.linalg.inv(m.giro(B)[:, :3, :3])[m.F[q]]
        nc[q] = unit(np.einsum("mkab,mkb->mka", G, n))
    return nc


def normais_da_cheia(alta, m, nc, faces):
    """Nas `faces` (pano), troca a normal do canto pela do mesmo vértice na cheia. Assim o mapa de normal quase não corrige a forma, e
    a luz fica igual à da cheia em qualquer pose, não só na pose em que o mapa foi lido."""
    casa = {}
    f = np.unique(alta.F[np.isin(alta.g, np.unique(m.g[faces]))])
    for p, n in zip(np.round(alta.V[f], 6).tolist(), alta.N[f]):
        casa.setdefault(tuple(p), []).append(n)
    nc = nc.copy()
    for i in np.flatnonzero(faces):
        for j, p in enumerate(np.round(m.V[m.F[i]], 6).tolist()):
            n = [x for x in casa.get(tuple(p), []) if x @ nc[i, j] > 0.5]
            if n:
                nc[i, j] = unit(np.mean(n, axis=0))
    return nc


def _objeto(m, nome="leve"):
    me = bpy.data.meshes.new(nome)
    me.from_pydata(m.V.tolist(), [], m.F.tolist())
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    return ob


def cartas(m, setor=None, cone=80.0, farelo=6e-4):
    """Divide a malha em cartas para o UV. `setor` (m): >= 0 marca pano, que abre como folha (a prega não corta a carta);
    -1 = o resto, que cresce por faces viradas para o mesmo lado."""
    G = m.solda()[m.F]
    nf, A = m.normais(), m.areas()
    n = len(m.F)
    e = np.sort(np.stack([G, np.roll(G, -1, 1)], 2).reshape(-1, 2), 1)
    chave = e[:, 0] * (G.max() + 1) + e[:, 1]
    comp = np.linalg.norm((m.V[m.F] - np.roll(m.V[m.F], -1, 1)).reshape(-1, 3), axis=1)
    o = np.argsort(chave, kind="stable")
    igual = np.flatnonzero(chave[o][1:] == chave[o][:-1])
    f1, f2, L = o[igual] // 3, o[igual + 1] // 3, comp[o[igual]]
    k = (m.g[f1] == m.g[f2]) & (f1 != f2)
    f1, f2, L = f1[k], f2[k], L[k]
    setor = np.full(n, -1) if setor is None else setor
    viz = [[] for _ in range(n)]
    for a, b, c in zip(f1.tolist(), f2.tolist(), L.tolist()):
        viz[a].append((b, c))
        viz[b].append((a, c))
    carta = np.full(n, -1)

    def crescer(quais, graus, k0):
        cc, pode = np.cos(np.radians(graus)), np.zeros(n, bool)
        pode[quais] = True
        for ini in quais[np.argsort(-A[quais])]:
            if carta[ini] >= 0:
                continue
            soma, fila = nf[ini] * A[ini], [ini]
            carta[ini] = k0
            for f in fila:
                for g, _ in viz[f]:
                    if carta[g] < 0 and pode[g] and setor[g] == setor[ini] and (
                            setor[g] >= 0 or nf[g] @ soma > cc * np.linalg.norm(soma)):
                        carta[g] = k0
                        soma = soma + nf[g] * A[g]
                        fila.append(g)
            k0 += 1
        return k0

    def fundir(k0):
        """Carta miúda entra na vizinha com quem divide mais borda."""
        for _ in range(6):
            t, q = np.bincount(carta, A, k0), np.bincount(carta, minlength=k0)
            med = unit(np.stack([np.bincount(carta, nf[:, x] * A, k0) for x in range(3)], 1))
            miuda = (t < farelo) | (q < 4)
            c1, c2 = carta[f1], carta[f2]
            borda = {}
            for a, b, c in zip(np.r_[c1, c2].tolist(), np.r_[c2, c1].tolist(), np.r_[L, L].tolist()):
                if a != b and miuda[a] and t[b] >= t[a]:
                    borda[a, b] = borda.get((a, b), 0) + c
            melhor = {}
            for (a, b), c in borda.items():
                pano = setor[np.argmax(carta == a)] >= 0
                if (pano or med[a] @ med[b] > 0.1) and c > melhor.get(a, (0, 0))[0]:
                    melhor[a] = (c, b)
            if not melhor:
                break
            troca = np.arange(k0)
            for a, (_, b) in melhor.items():
                if troca[b] == b:
                    troca[a] = b
            carta[:] = troca[carta]
    k0, il = 0, m.ilhas()                                                # conta de terço, elo: duas metades bastam
    pequena = np.bincount(il, A)[il] < 8e-4
    for i in np.unique(il[pequena]):
        q = np.flatnonzero(il == i)
        c = m.V[m.F[q]].reshape(-1, 3)
        eixo = np.linalg.eigh(np.cov((c - c.mean(0)).T))[1][:, 0]
        carta[q] = k0 + (nf[q] @ eixo > 0)
        k0 += 2
    k0 = crescer(np.flatnonzero(carta < 0), cone, k0)
    if cone > 25:
        fundir(k0)
    return carta, k0


def abrir_uv(m, dens, px, margem=2.0, setor=None):
    """UV por canto (m,3,2) no quadrado 0..1; `dens` (m) = texels por metro relativos de cada face."""
    carta, k0 = cartas(m, setor)
    A = m.areas()
    # um ponto por carta, para o Blender abrir cada uma sozinha
    G0 = G = m.solda()[m.F]
    n = len(m.F)
    P0 = np.zeros((G.max() + 1, 3))
    P0[G.ravel()] = m.V[m.F.ravel()]
    for volta, graus in enumerate((62, 62, 45, 30, 20, 0)):
        u, inv = np.unique(np.c_[G0.ravel(), np.repeat(carta, 3)], axis=0, return_inverse=True)
        ob = _objeto(M.Malha(P0[u[:, 0]], inv.ravel().reshape(-1, 3), None))
        ob.data.uv_layers.new(name="UVMap")
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=False, margin=0.0)
        bpy.ops.object.mode_set(mode="OBJECT")
        uv = np.zeros(n * 6, np.float32)
        ob.data.uv_layers.active.data.foreach_get("uv", uv)
        bpy.data.objects.remove(ob, do_unlink=True)
        uv = uv.reshape(-1, 3, 2).astype(float)
        d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
        a2 = (d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / 2
        c = np.unique(carta, return_inverse=True)[1].ravel()
        esc = np.sqrt(np.bincount(c, A) / np.maximum(np.bincount(c, np.abs(a2)), 1e-14))
        uv *= esc[c][:, None, None]                                       # cada carta em metros
        a2 *= esc[c] ** 2
        sinal = np.sign(np.bincount(c, a2))
        mau = (a2 * sinal[c] < 0.12 * A)
        torto = np.bincount(c, A * mau)                                  # espremido no UV: a textura sairia chapada ali
        ruim = np.flatnonzero(((torto > 0.03 * np.bincount(c, A)) | (torto > 1.5e-4)) & (np.bincount(c) > 1))
        ruim = np.union1d(ruim, _sobre_si(uv, c)).astype(int)
        lado = lambda x: np.array([np.ptp(x[c == i].reshape(-1, x.shape[-1]), axis=0).max() for i in range(c.max() + 1)])  # noqa: E731
        ruim = np.union1d(ruim, np.flatnonzero((lado(uv) > 3.5 * lado(m.V[m.F])) & (np.bincount(c) > 1)))   # abriu em fiapo
        arcos = _arcos(m, uv, c, A) if volta < 2 else []
        for q, w in arcos:                                                # tira em arco e anel: o abraço vazio estraga o atlas
            if c[q[0]] not in ruim:
                carta[q] = k0 + w
                k0 += w.max() + 1
        if not graus or not (len(ruim) or arcos):
            break
        q = np.isin(c, ruim)
        carta[q] = -1
        if setor is not None:
            setor = np.where(q, -1, setor)
        if q.any():
            k0 = _recortar(m, carta, setor, graus, k0, q)
    ganho = np.bincount(c, A * dens) / np.maximum(np.bincount(c, A), 1e-12)
    uv *= ganho[c][:, None, None]
    # fita mais comprida que o atlas (haste, friso) seria o gargalo da escala: cortada em trechos, no próprio UV
    gf = ganho[c]
    limite = 0.8 * np.sqrt((A * gf ** 2).sum())
    for i in range(c.max() + 1):
        q = np.flatnonzero(c == i)
        x = uv[q].mean(1)
        x = (x - x.mean(0)) @ np.linalg.eigh(np.cov(uv[q].reshape(-1, 2).T))[1][:, 1]
        n_ = int(np.ceil((np.ptp(x) + 1e-9) / limite))
        if n_ > 1:
            w = np.minimum(((x - x.min()) / np.ptp(x) * n_).astype(int), n_ - 1)
            c[q[w > 0]] = c.max() + w[w > 0]
    # a carta ainda pode ter uma ponta em cima dela mesma: a face que sobra vira carta sozinha
    so = _por_cima(uv, c, 2 * px * np.sqrt(0.62 / (A * gf ** 2).sum()))
    c[so] = c.max() + 1 + np.arange(len(so))
    c = np.unique(c, return_inverse=True)[1].ravel()
    uv, uso = empacotar(uv, c, px, margem)
    return uv, c, uso


def empacotar(uv, c, px, margem=2.0):
    """Encaixa as cartas (já na escala relativa certa) no quadrado 0..1 por máscara: a miúda entra no vão da grande. O
    empacotador do Blender deixa 40% do atlas vazio."""
    R = min(px, 512)
    folga = int(np.ceil(margem * R / px))
    c = np.unique(c, return_inverse=True)[1].ravel()
    n = c.max() + 1
    area = np.zeros(n)
    d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    np.add.at(area, c, np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / 2)
    pecas = []
    for i in range(n):
        x = uv[c == i]
        p = x.reshape(-1, 2)
        melhor = min(np.radians(np.arange(0, 90, 5)), key=lambda t: np.prod(np.ptp(p @ _rot(t), axis=0)))
        x = x @ _rot(melhor)
        if np.ptp(x[..., 0]) < np.ptp(x[..., 1]):
            x = x @ _rot(np.pi / 2)
        pecas.append(x)
    ordem = np.argsort([-np.prod(np.ptp(x.reshape(-1, 2), axis=0) + 1e-9) for x in pecas])
    esc, r = np.sqrt(0.70 / area.sum()) * R, None                         # sobe enquanto cabe, desce até caber
    while True:
        t = _tentar(pecas, ordem, esc, R, folga)
        if t is not None:
            r, boa = t, esc
            esc *= 1.03
        elif r is not None:
            break
        else:
            esc *= 0.96
    esc = boa
    out = np.zeros_like(uv)
    for i in range(n):
        out[c == i] = r[i] / R
    return np.clip(out, 0, 1), float(area.sum() * (esc / R) ** 2)


def _rot(t):
    return np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])


def _tentar(pecas, ordem, esc, R, folga):
    from PIL import ImageDraw
    from scipy.fft import irfft2, rfft2
    from scipy.ndimage import binary_dilation
    ocup, r = np.zeros((R, R), np.float32), [None] * len(pecas)
    ocup_f = rfft2(ocup)
    viz = np.ones((2 * folga + 1,) * 2, bool)
    for i in ordem:
        melhor = None
        voltas = (0, 1, 2, 3) if np.ptp(pecas[i].reshape(-1, 2), axis=0).max() * esc > 16 else (0, 1)
        for k in voltas:
            x = pecas[i] @ _rot(k * np.pi / 2) * esc
            x = x - x.reshape(-1, 2).min(0) + folga + 0.01
            w, h = (np.ceil(x.reshape(-1, 2).max(0)).astype(int) + folga)
            if w > R or h > R:
                continue
            im = Image.new("1", (int(w), int(h)))
            d = ImageDraw.Draw(im)
            for t in x:
                d.polygon([(float(a), float(b)) for a, b in t], fill=1, outline=1)
            m = np.asarray(im)
            g = np.zeros((R, R), np.float32)
            g[:h, :w] = binary_dilation(m, viz)
            livre = irfft2(ocup_f * np.conj(rfft2(g)), (R, R))[:R - h + 1, :R - w + 1] < 0.5
            if not livre.any():
                continue
            y0, x0 = np.nonzero(livre)
            j = np.argmin(np.maximum(y0 + h, x0 + w) * 4.0 + y0 + x0)       # cresce em quadrado, do canto para fora
            nota = max(y0[j] + h, x0[j] + w) * 4.0 + y0[j] + x0[j]
            if melhor is None or nota < melhor[0]:
                melhor = (nota, y0[j], x0[j], m, x)
        if melhor is None:
            return None
        _, y, x, m, p = melhor
        ocup[y:y + m.shape[0], x:x + m.shape[1]] += m
        ocup_f = rfft2(ocup)
        r[i] = p + [x, y]
    return r


def _arcos(m, uv, c, A):
    """[(faces, trecho de cada uma)] das cartas compridas demais ou curvas, que enchem menos de 40% do próprio retângulo."""
    from scipy.spatial import cKDTree
    r, ctr = [], m.V[m.F].mean(1)
    for i in range(c.max() + 1):
        q = np.flatnonzero(c == i)
        if len(q) < 8:
            continue
        x = uv[q].reshape(-1, 2)
        x = x - x.mean(0)
        t = np.ptp(x @ np.linalg.eigh(x.T @ x)[1], axis=0)
        p = ctr[q]
        comp = np.linalg.norm(np.ptp(p, axis=0))
        fita = t.max() > 0.3 and A[q].sum() < 0.05 * t.max() ** 2
        if not fita and (A[q].sum() > 0.40 * t[0] * t[1] or comp < 0.06):
            continue
        n = int(np.clip(np.ceil(t.max() / 0.25 if fita else comp / 0.09), 2, 8))
        k = p[np.argmax(np.linalg.norm(p - p.mean(0), axis=1))][None]
        while len(k) < n:
            k = np.vstack([k, p[np.argmax(cKDTree(k).query(p)[0])]])
        for _ in range(6):
            w = cKDTree(k).query(p)[1]
            k = np.array([p[w == j].mean(0) if (w == j).any() else k[j] for j in range(n)])
        r.append((q, np.unique(w, return_inverse=True)[1].ravel()))
    return r


def _recortar(m, carta, setor, graus, k0, q):
    """As faces `q` (carta que dobrou sobre si) crescem de novo num cone mais fechado."""
    s = m.faces(q)
    c2, _ = cartas(s, None if setor is None else setor[q], graus, 2e-4)
    c2 = np.unique(c2, return_inverse=True)[1].ravel()
    carta[q] = k0 + c2
    return k0 + c2.max() + 1


def _por_cima(uv, c, esc):
    """Faces a tirar para nenhuma carta ter duas no mesmo lugar do UV (em amostras de 1/`esc`): sai a que mais atrapalha."""
    fora = []
    for i in range(c.max() + 1):
        f = np.flatnonzero(c == i)
        if len(f) < 3:
            continue
        x = (uv[f] - uv[f].reshape(-1, 2).min(0)) * esc
        dono, pares = {}, {}
        for j, t in enumerate(x):
            p0, p1 = np.floor(t.min(0)).astype(int), np.ceil(t.max(0)).astype(int) + 1
            X, Y = np.mgrid[p0[0]:p1[0], p0[1]:p1[1]] + 0.5
            den = (t[1, 1] - t[2, 1]) * (t[0, 0] - t[2, 0]) + (t[2, 0] - t[1, 0]) * (t[0, 1] - t[2, 1])
            if abs(den) < 1e-9:
                continue
            l0 = ((t[1, 1] - t[2, 1]) * (X - t[2, 0]) + (t[2, 0] - t[1, 0]) * (Y - t[2, 1])) / den
            l1 = ((t[2, 1] - t[0, 1]) * (X - t[2, 0]) + (t[0, 0] - t[2, 0]) * (Y - t[2, 1])) / den
            k = (l0 > 1e-3) & (l1 > 1e-3) & (l0 + l1 < 0.999)
            for v in zip(X[k].astype(int).tolist(), Y[k].astype(int).tolist()):
                for o in dono.setdefault(v, []):
                    pares[o, j] = pares.get((o, j), 0) + 1
                dono[v].append(j)
        pares = [p for p, n in pares.items() if n > 2]
        while pares:
            u, n = np.unique(np.array(pares), return_counts=True)
            area = np.abs(np.linalg.det(x[u][:, 1:] - x[u][:, :1]))
            j = u[np.lexsort((area, -n))[0]]
            fora.append(f[j])
            pares = [p for p in pares if j not in p]
    return np.array(fora, int)


def _sobre_si(uv, c, lado=160):
    """Cartas com duas faces no mesmo lugar do UV (mais de 2% da área delas)."""
    ruins = []
    ordem = np.argsort(c, kind="stable")
    ini = np.flatnonzero(np.r_[True, np.diff(c[ordem]) > 0, True])
    for a, b in zip(ini[:-1], ini[1:]):
        f = ordem[a:b]
        if len(f) < 3:
            continue
        x = uv[f]
        x = x - x.reshape(-1, 2).min(0)
        x = x / max(x.max(), 1e-12) * lado
        conta = np.zeros((lado + 2, lado + 2), np.int16)
        for t in x:
            p0, p1 = np.floor(t.min(0)).astype(int), np.ceil(t.max(0)).astype(int) + 1
            X, Y = np.mgrid[p0[0]:p1[0], p0[1]:p1[1]] + 0.5
            den = (t[1, 1] - t[2, 1]) * (t[0, 0] - t[2, 0]) + (t[2, 0] - t[1, 0]) * (t[0, 1] - t[2, 1])
            if abs(den) < 1e-9:
                continue
            l0 = ((t[1, 1] - t[2, 1]) * (X - t[2, 0]) + (t[2, 0] - t[1, 0]) * (Y - t[2, 1])) / den
            l1 = ((t[2, 1] - t[0, 1]) * (X - t[2, 0]) + (t[0, 0] - t[2, 0]) * (Y - t[2, 1])) / den
            conta[p0[0]:p1[0], p0[1]:p1[1]] += (l0 > 0.02) & (l1 > 0.02) & (l0 + l1 < 0.98)
        if (conta > 1).sum() > 0.02 * max((conta > 0).sum(), 1) + 2:
            ruins.append(int(c[f[0]]))
    return np.array(ruins, int)


def tangentes(m, uv, nc):
    """Tangente e sinal por canto, no padrão MikkTSpace (o que os motores recalculam)."""
    ob = _objeto(m)
    me = ob.data
    lay = me.uv_layers.new(name="UVMap")
    lay.data.foreach_set("uv", uv.astype(np.float32).ravel())
    for p in me.polygons:
        p.use_smooth = True
    me.normals_split_custom_set(nc.reshape(-1, 3).tolist())
    me.calc_tangents(uvmap="UVMap")
    t, s = np.zeros(len(me.loops) * 3, np.float32), np.zeros(len(me.loops), np.float32)
    me.loops.foreach_get("tangent", t)
    me.loops.foreach_get("bitangent_sign", s)
    bpy.data.objects.remove(ob, do_unlink=True)
    return t.reshape(-1, 3, 3).astype(float), s.reshape(-1, 3).astype(float)


# ==========================================================================
# Passagem da cheia para a leve
# ==========================================================================
def _raster(uv, px):
    """Face e baricentro de cada amostra coberta."""
    face = np.full((px, px), -1, np.int32)
    bar = np.zeros((px, px, 3), np.float32)
    T = uv * px
    for f, t in enumerate(T):
        a, b = np.floor(t.min(0) - 0.5).astype(int), np.ceil(t.max(0) + 0.5).astype(int)
        a, b = np.maximum(a, 0), np.minimum(b, px)
        den = (t[1, 1] - t[2, 1]) * (t[0, 0] - t[2, 0]) + (t[2, 0] - t[1, 0]) * (t[0, 1] - t[2, 1])
        if abs(den) < 1e-9 or (b <= a).any():
            continue
        X, Y = np.meshgrid(np.arange(a[0], b[0]) + 0.5, np.arange(a[1], b[1]) + 0.5)
        l0 = ((t[1, 1] - t[2, 1]) * (X - t[2, 0]) + (t[2, 0] - t[1, 0]) * (Y - t[2, 1])) / den
        l1 = ((t[2, 1] - t[0, 1]) * (X - t[2, 0]) + (t[0, 0] - t[2, 0]) * (Y - t[2, 1])) / den
        L = np.stack([l0, l1, 1 - l0 - l1], -1)
        k = L.min(-1) >= -1e-6
        face[a[1]:b[1], a[0]:b[0]][k] = f
        bar[a[1]:b[1], a[0]:b[0]][k] = L[k]
    return face, bar


def _amostra(img, uv):
    """Bilinear com repetição; `uv` do glTF (origem em cima)."""
    h, w = img.shape[:2]
    x, y = (uv[:, 0] % 1) * w - 0.5, (uv[:, 1] % 1) * h - 0.5
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - i)[:, None].astype(np.float32), (y - j)[:, None].astype(np.float32)
    p = lambda a, b: img[b % h, a % w].astype(np.float32) / 255  # noqa: E731
    return (p(i, j) * (1 - fx) + p(i + 1, j) * fx) * (1 - fy) + (p(i, j + 1) * (1 - fx) + p(i + 1, j + 1) * fx) * fy


def acesas(g, m, limiar=0.12):
    """Faces da cheia que emitem luz (olho, órbita, cristal, letra)."""
    r, u = np.zeros(len(m.F), bool), m.U[m.F]
    for k in np.unique(m.mat):
        x, q = g.j["materials"][k], np.flatnonzero(m.mat == k)
        if x.get("emissiveTexture"):
            im = g.imagem(x["emissiveTexture"]["index"])
            r[q] = np.max([_amostra(im, np.einsum("k,nkx->nx", b, u[q])).max(1) for b in
                           np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]]) / [[3], [6], [6], [6]]], axis=0) > limiar ** (1 / 2.2)
    return r


def _acertar(arv, nh, P, N, longe):
    """Para cada ponto, a face da cheia: raio para fora e para dentro (o mais curto que concorda com a normal), senão a mais perto."""
    r_f, r_p = np.full(len(P), -1, np.int64), np.zeros((len(P), 3))
    nl = nh.tolist()
    for i, (p, n) in enumerate(zip(P.tolist(), N.tolist())):
        v, d = Vector(p), Vector(n)
        a = arv.ray_cast(v, d, longe)
        b = arv.ray_cast(v, -d, longe)
        bom = None
        for h in (a, b):
            if h[2] is not None and nl[h[2]][0] * n[0] + nl[h[2]][1] * n[1] + nl[h[2]][2] * n[2] > 0.15 and (
                    bom is None or h[3] < bom[3]):
                bom = h
        if bom is None:
            pior = None
            for h in arv.find_nearest_range(v, longe * 0.7):
                q = nl[h[2]]
                if q[0] * n[0] + q[1] * n[1] + q[2] * n[2] > 0.0 and (pior is None or h[3] < pior[3]):
                    pior = h
            bom = pior or arv.find_nearest(v)
        r_f[i], r_p[i] = bom[2], bom[0][:]
    return r_f, r_p


def assar(g, alta, baixa, uv, nc, px, colados=None, longe=0.012, ss=2, em_pose=None, engorda=None):
    """dict(cor linear, orm, emi, nrm em -1..1) de lado `px`. `colados`: {grupo: Malha} pousada na peça (runa, veia), lida de
    fora para dentro. `em_pose` {grupo: matrizes}: peça que se lê posada (o capuz, cuja aba dobra na T-pose)."""
    V, nc = baixa.V, nc.copy()
    for k, B in (em_pose or {}).items():                                   # como na placa de vídeo: posa o vértice, depois interpola
        q = baixa.g == k
        nc[q] = unit(np.einsum("mkab,mkb->mka", baixa.giro(B)[:, :3, :3][baixa.F[q]], nc[q]))
        V = np.where(np.isin(np.arange(len(V)), baixa.F[q])[:, None], baixa.posar(B), V)
    tg, sg = tangentes(M.Malha(V, baixa.F, baixa.W), uv, nc)
    face, bar = _raster(uv, px * ss)
    ok = face >= 0
    f, b = face[ok], bar[ok].astype(float)
    t = baixa.F[f]
    P = np.einsum("nk,nkx->nx", b, V[t])
    N = unit(np.einsum("nk,nkx->nx", b, nc[f]))
    T = np.einsum("nk,nkx->nx", b, tg[f])
    T = unit(T - N * (T * N).sum(1, keepdims=True))
    B = np.cross(N, T) * np.sign(np.einsum("nk,nk->n", b, sg[f]))[:, None]
    S = {k: np.zeros((len(P), 3), np.float32) for k in ("cor", "orm", "emi", "nrm")}
    imgs, engorda = {}, engorda or {}

    # lado (m) de cada amostra: a textura fina da cheia (trama, barba da pena) entra já na média desse tamanho, senão vira chuvisco
    e1, e2 = V[baixa.F[:, 1]] - V[baixa.F[:, 0]], V[baixa.F[:, 2]] - V[baixa.F[:, 0]]
    d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    passo = np.sqrt(np.linalg.norm(np.cross(e1, e2), axis=1) / np.maximum(np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]), 1e-12))[f] / (px * ss)

    def img(i, nivel=0):
        if (i, nivel) not in imgs:
            a = g.imagem(i) if nivel == 0 else img(i, nivel - 1)
            if nivel and min(a.shape[:2]) > 8:
                a = a[: a.shape[0] // 2 * 2, : a.shape[1] // 2 * 2].astype(np.float32)
                a = (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
            imgs[i, nivel] = a
        return imgs[i, nivel]

    def ler(h, fh, ph, q):
        """Lê a cheia `h` nas faces fh / pontos ph e escreve nas amostras q."""
        th = h.F[fh]
        bh = M.baricentro(ph, h.V[th[:, 0]], h.V[th[:, 1]], h.V[th[:, 2]])
        u = np.einsum("nk,nkx->nx", bh, h.U[th])
        n = unit(np.einsum("nk,nkx->nx", bh, h.N[th]))
        geo = unit(np.cross(h.V[th[:, 1]] - h.V[th[:, 0]], h.V[th[:, 2]] - h.V[th[:, 0]]))
        n = np.where((n * geo).sum(1, keepdims=True) < 0.05, geo, n)
        e1, e2 = h.V[th[:, 1]] - h.V[th[:, 0]], h.V[th[:, 2]] - h.V[th[:, 0]]
        d1, d2 = h.U[th[:, 1]] - h.U[th[:, 0]], h.U[th[:, 2]] - h.U[th[:, 0]]
        det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
        sg_ = np.where(det < 0, -1.0, 1.0)[:, None]
        ta = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) * sg_
        bi = -(e2 * d1[:, :1] - e1 * d2[:, :1]) * sg_                       # o V do glTF cresce para baixo
        ta = unit(ta - n * (ta * n).sum(1, keepdims=True))
        bi = unit(bi - n * (bi * n).sum(1, keepdims=True))
        mt = h.mat[fh]
        for k in np.unique(mt):
            s = np.flatnonzero(mt == k)
            x, m = g.j["materials"][k], q[s]
            pb = x.get("pbrMetallicRoughness", {})
            fino = np.median(np.sqrt(np.abs(det[s]) / np.maximum(np.linalg.norm(np.cross(e1[s], e2[s]), axis=1), 1e-12)) * passo[m])
            def tex(y):
                if not y:
                    return None
                lado = np.sqrt(np.prod(img(y["index"]).shape[:2]))
                return _amostra(img(y["index"], int(np.clip(np.round(np.log2(max(fino * lado, 1e-9))), 0, 6))), u[s])
            c = tex(pb.get("baseColorTexture"))
            S["cor"][m] = (1 if c is None else lin(c)) * np.array(pb.get("baseColorFactor", [1, 1, 1, 1])[:3], np.float32)
            r, o = tex(pb.get("metallicRoughnessTexture")), tex(x.get("occlusionTexture"))
            S["orm"][m, 0] = 1 if o is None else o[:, 0]
            S["orm"][m, 1] = (1 if r is None else r[:, 1]) * pb.get("roughnessFactor", 1)
            S["orm"][m, 2] = (1 if r is None else r[:, 2]) * pb.get("metallicFactor", 1)
            e = tex(x.get("emissiveTexture"))
            forca = x.get("extensions", {}).get("KHR_materials_emissive_strength", {}).get("emissiveStrength", 1.0)
            S["emi"][m] = (1 if e is None else lin(e)) * np.array(x.get("emissiveFactor", [0, 0, 0]), np.float32) * forca
            y = tex(x.get("normalTexture"))
            nn = n[s]
            if y is not None:
                y = y * 2 - 1
                nn = unit(ta[s] * y[:, :1] + bi[s] * y[:, 1:2] + nn * y[:, 2:])
            S["nrm"][m] = np.stack([(nn * T[m]).sum(1), (nn * B[m]).sum(1), (nn * N[m]).sum(1)], 1)

    gr = baixa.g[f]
    for k in np.unique(gr):
        q = np.flatnonzero(gr == k)
        h = alta.faces(alta.g == k)
        if k in (em_pose or {}):
            G = h.giro(em_pose[k])
            h = M.Malha(h.posar(em_pose[k]), h.F, h.W, h.mat, unit(np.einsum("nab,nb->na", G[:, :3, :3], h.N)), h.U)
        fh, ph = _acertar(M.bvh(h.V, h.F), h.normais(), P[q], N[q], longe)
        ler(h, fh, ph, q)
        c = (colados or {}).get(k)
        if c is not None:
            arv, alt, h_ = M.bvh(c.V, c.F), 0.006, [None] * len(q)
            for x, y in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if engorda.get(k) else ((0, 0),):   # traço fino não some no texel
                o = P[q] + N[q] * alt + (T[q] * x + B[q] * y) * engorda.get(k, 0)
                for i, (p, d) in enumerate(zip(o.tolist(), (-N[q]).tolist())):
                    if h_[i] is None:
                        z = arv.ray_cast(Vector(p), Vector(d), 2 * alt)
                        h_[i] = z if z[2] is not None else None
            hits = [x or (None, None, None) for x in h_]
            s = np.array([x[2] is not None for x in hits])
            if s.any():
                ler(c, np.array([x[2] for x in hits if x[2] is not None]), np.array([x[0][:] for x in hits if x[2] is not None]), q[s])
    # junta as ss x ss amostras de cada texel
    out, peso = {}, np.zeros((px * ss, px * ss), np.float32)
    peso[ok] = 1
    red = lambda a: a.reshape(px, ss, px, ss, -1).sum((1, 3))  # noqa: E731
    w = red(peso)[..., 0]
    vazio = w == 0
    perto = distance_transform_edt(vazio, return_distances=True, return_indices=True)
    for k, v in S.items():
        a = np.zeros((px * ss, px * ss, 3), np.float32)
        a[ok] = v
        a = red(a) / np.maximum(w, 1)[..., None]
        if k == "nrm":
            a[..., 2] = np.maximum(a[..., 2], 0.05)
            a = unit(a)
        media = a[~vazio].mean(0)
        a = a[perto[1][0], perto[1][1]]
        a[perto[0] > 12] = [0, 0, 1] if k == "nrm" else media
        out[k] = a
    return out


# ==========================================================================
# Gravação
# ==========================================================================
def _jpg(a, q, lado=None):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)[::-1])            # o V do Blender sobe
    if lado and lado != im.size[0]:
        im = im.resize((lado, lado), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=q, subsampling=0 if q >= 90 else 2, optimize=True, progressive=False)
    return b.getvalue()


def gravar(g, m, uv, nc, mapas, caminho, nome, especular=0.35, dupla=True, lados=None, q=(92, 90, 86, 90)):
    """Grava o .glb com o esqueleto e as animações de `g`, a malha `m` e UM material."""
    lados = lados or {}
    j = {k: json.loads(json.dumps(g.j[k])) for k in ("asset", "scene", "scenes", "nodes", "skins")}
    j["asset"]["generator"] = "estudio: kits/leve.py"
    buf, vistas, acc = bytearray(), [], []

    def vista(b, alvo=None):
        while len(buf) % 4:
            buf.append(0)
        vistas.append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(b)} | ({"target": alvo} if alvo else {}))
        buf.extend(b)
        return len(vistas) - 1

    # esqueleto e animações: os mesmos números, num bloco só, sem repetir listas iguais
    junto, novo, achado = bytearray(), {}, {}

    def copia(i):
        if i not in novo:
            a = g.j["accessors"][i]
            x = g.acc(i).tobytes()
            chave = (x, a["type"], a["componentType"])
            if chave not in achado:
                achado[chave] = len(acc)
                acc.append({k: a[k] for k in ("componentType", "count", "type", "min", "max") if k in a} |
                           {"bufferView": 0, "byteOffset": len(junto)})
                junto.extend(x)
            novo[i] = achado[chave]
        return novo[i]
    for s in j["skins"]:
        s["inverseBindMatrices"] = copia(s["inverseBindMatrices"])
    if g.j.get("animations"):
        an = json.loads(json.dumps(g.j["animations"]))
        for a in an:
            for s in a["samplers"]:
                s["input"], s["output"] = copia(s["input"]), copia(s["output"])
            iguais, troca = {}, {}
            for i, s in enumerate(a["samplers"]):
                troca[i] = iguais.setdefault((s["input"], s["output"], s.get("interpolation")), len(iguais))
            a["samplers"] = [dict(input=x, output=y) | ({"interpolation": z} if z and z != "LINEAR" else {}) for x, y, z in iguais]
            for c in a["channels"]:
                c["sampler"] = troca[c["sampler"]]
        j["animations"] = an
    vista(bytes(junto))

    # malha
    Y = Z_ = M.Z[:3, :3]
    del Y
    uvu = np.round(np.c_[uv.reshape(-1, 2)[:, 0], 1 - uv.reshape(-1, 2)[:, 1]] * 65535).astype(np.uint16)
    nn = np.round(nc.reshape(-1, 3), 3)
    ch, ini, inv = np.unique(np.c_[m.F.ravel(), uvu, np.round(nn * 200)].astype(np.int64), axis=0, return_index=True, return_inverse=True)
    v = m.F.ravel()[ini]
    F = inv.ravel().reshape(-1, 3)
    ordem = np.full(len(ch), -1)                                         # vértices na ordem de uso (cache da GPU)
    u, prim = np.unique(F.ravel(), return_index=True)
    fila = u[np.argsort(prim)]
    ordem[fila] = np.arange(len(fila))
    F, v, ini = ordem[F], v[fila], ini[fila]
    W = m.W[v]
    J = np.argsort(-W, axis=1)[:, :4]
    w = np.take_along_axis(W, J, 1)
    w = w / w.sum(1, keepdims=True)
    wi = np.floor(w * 65535).astype(np.int64)
    wi[:, 0] += 65535 - wi.sum(1)
    J = np.where(wi > 0, J, 0)
    pos = (m.V[v] @ Z_).astype(np.float32)

    def ac(x, tipo, alvo=34962, norm=False, **k):
        t = {np.dtype(b): a for a, b in TIPOS}[x.dtype]
        acc.append({"bufferView": vista(x.tobytes(), alvo), "componentType": t, "count": x.size if tipo == "SCALAR" else len(x),
                    "type": tipo} | ({"normalized": True} if norm else {}) | k)
        return len(acc) - 1
    TIPOS = [(a, b) for a, b in M.TIPO.items()]
    at = {"POSITION": ac(pos, "VEC3", min=pos.min(0).tolist(), max=pos.max(0).tolist()),
          "NORMAL": ac((unit(nc.reshape(-1, 3)[ini]) @ Z_).astype(np.float32), "VEC3"),
          "TEXCOORD_0": ac(uvu[ini], "VEC2", norm=True),
          "JOINTS_0": ac(J.astype(np.uint8), "VEC4"),
          "WEIGHTS_0": ac(wi.astype(np.uint16), "VEC4", norm=True)}
    ind = F.ravel().astype(np.uint16 if len(v) < 65535 else np.uint32)
    j["meshes"] = [{"name": nome, "primitives": [{"attributes": at, "indices": ac(ind, "SCALAR", 34963), "material": 0}]}]

    # material
    forca = float(max(mapas["emi"].max(), 1e-6))
    aceso = forca > 0.02
    forca = max(round(forca, 2), 1.0)
    im = [("cor", srgb(mapas["cor"]), q[0]), ("nrm", mapas["nrm"] * 0.5 + 0.5, q[1]), ("orm", mapas["orm"], q[2])]
    if aceso:
        im.append(("emi", srgb(mapas["emi"] / forca), q[3]))
    j["images"], tam = [], {}
    for n, a, qq in im:
        b = _jpg(a, qq, lados.get(n))
        tam[n] = len(b) // 1024
        j["images"].append({"bufferView": vista(b), "mimeType": "image/jpeg", "name": f"{nome}_{n}"})
    j["samplers"] = [{"magFilter": 9729, "minFilter": 9987}]
    j["textures"] = [{"sampler": 0, "source": i} for i in range(len(im))]
    mat = {"name": f"leve_{nome}", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 2}},
           "normalTexture": {"index": 1}, "occlusionTexture": {"index": 2}, "extensions": {"KHR_materials_specular": {"specularFactor": especular}}}
    if dupla:
        mat["doubleSided"] = True
    usa = ["KHR_materials_specular"]
    if aceso:
        mat |= {"emissiveTexture": {"index": 3}, "emissiveFactor": [1, 1, 1]}
        if forca > 1:
            mat["extensions"]["KHR_materials_emissive_strength"] = {"emissiveStrength": forca}
            usa.append("KHR_materials_emissive_strength")
    j["materials"], j["extensionsUsed"] = [mat], usa
    for x in j["nodes"]:
        if "mesh" in x:
            x["name"] = nome
    while len(buf) % 4:
        buf.append(0)
    j["accessors"], j["bufferViews"], j["buffers"] = acc, vistas, [{"byteLength": len(buf)}]
    t = json.dumps(j, separators=(",", ":")).encode()
    t += b" " * (-len(t) % 4)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(buf)) + struct.pack("<I4s", len(t), b"JSON") + t +
                        struct.pack("<I4s", len(buf), b"BIN\0") + bytes(buf))
    return dict(tris=len(F), vertices=len(v), kB=caminho.stat().st_size // 1024, imagens=tam, json=len(t) // 1024, anim=len(junto) // 1024)
