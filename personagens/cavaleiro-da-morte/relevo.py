"""O relevo das formas finas passado para as malhas do jogo, texel a texel.

Cada `Parte` sabe de que forma fina vem (`campo`) e onde ficavam os seus vértices no espaço em que ela foi desenhada (`S`, mm). As formas
finas são as do conceito: funções de distância, não malhas. Para cada texel: ponto da malha do jogo -> encosta à forma fina -> normal, quina
gasta e oclusão dela. Nada pesado se guarda: gera-se tudo daqui.

    m = assa(partes, corpo, encaixe, versao)      -> dicionário de imagens (h x w), linha 0 em cima
"""
import importlib
import math

import bpy
import numpy as np
from scipy import ndimage as ndi

import campo as C
import montar
import planta
from chapas import apanha, cantos
from cavalo import unit
from campo import gauss, liso, v3

IDS = ("vazio", "ferro", "ferro_pardo", "osso", "manta", "crina", "malha", "couro", "brasa", "negro", "dente")


# --------------------------------------------------------------------------
# Formas finas
# --------------------------------------------------------------------------
class Fina:
    """f(P) = distância (mm, negativa dentro); quina(P) -> (quina 0 a 1, avesso 0 ou 1); alcance = até onde o texel se pode mexer."""

    def __init__(s, f, quina=None, alcance=16.0, folga=5.0):
        s.f, s.quina, s.alcance, s.folga = f, quina, alcance, folga


class Superficie:
    """Malha fina (vértices em mm): ponto mais perto e normal lisa."""

    def __init__(s, V, F, alcance=22.0):
        from mathutils.bvhtree import BVHTree
        s.V, s.F, s.alcance = np.asarray(V, float), np.asarray(F), alcance
        s.N = C.normais(s.V, s.F)
        s.t = BVHTree.FromPolygons(s.V.tolist(), s.F.tolist())

    def perto(s, P):
        N, d = np.zeros((len(P), 3)), np.full(len(P), 99.0)
        for i, p in enumerate(P.tolist()):
            q, _, f, dist = s.t.find_nearest(p)
            if q is None:
                continue
            a, b, c = s.V[s.F[f]]
            u, v, w = b - a, c - a, np.array(q) - a
            uu, uv, vv, wu, wv = u @ u, u @ v, v @ v, w @ u, w @ v
            x = uu * vv - uv * uv + 1e-12
            y, z = (vv * wu - uv * wv) / x, (uu * wv - uv * wu) / x
            N[i] = s.N[s.F[f]].T @ (1 - y - z, y, z)
            d[i] = dist
        return unit(N), d


_FEITAS = {}


def fina(campo, esq):
    """O que está por trás do nome guardado em `Parte.campo`."""
    k = repr(campo[:3]) + repr(campo[3:]) if campo[0] != "malha" else None
    if k and k in _FEITAS:
        return _FEITAS[k]
    if campo[0] == "chapa":
        from forja import chapa
        _, mod, nome, a, kw = campo
        r = apanha(getattr(importlib.import_module(mod), nome), *a, **dict(kw))
        f, q = chapa(r.c, r.corte, sobe=r.sobe, esp=r.esp, rolo=r.rolo, chanfro=r.chanfro, cai=r.cai, mossas=r.mossas, extra=r.extra, martelo=r.martelo, sem=r.sem)
        out = Fina(f, q)
    elif campo[0] == "cranio":
        import cavalo as K
        out = Fina(K._cranio, None, 14.0, 4.0)
    elif campo[0] == "costela":
        import peca_peito
        out = Fina(peca_peito.costela_fina(*campo[1:]), None, 18.0, 7.0)
    elif campo[0] == "luva":
        out = _luva(esq)
    elif campo[0] == "corpo":
        out = Superficie(esq.V0 * 1000, esq.F, 30.0)
    else:
        out = Superficie(campo[1], campo[2], 40.0)
    if k:
        _FEITAS[k] = out
    return out


def _luva(esq):
    """As falanges de ferro do desenho, por cima do couro: cada uma no espaço do seu osso, em descanso."""
    import armadura as A
    from chapas import _de_dentro
    dentro = _de_dentro(A.falange)
    antes = A.falange
    A.falange = lambda *a: a
    try:
        l = A.dedos_ferro({n: esq.d.h0(n) * 1000 for n in esq.d.nomes})
    finally:
        A.falange = antes
    ps = []
    for a, osso in l:
        f, q, lo, hi, _ = dentro(*a)
        ps.append((f, q, np.asarray(lo, float), np.asarray(hi, float), esq.d.quadro(osso)))
    return ps


# --------------------------------------------------------------------------
# Desenhos que se repetem: argolas, fios, acolchoado
# --------------------------------------------------------------------------
def argolas(t, passo):
    """Altura (0 a 1) da cota de malha: filas de argolas que alternam o tombo. t em metros."""
    u, v = t[:, 0] / passo, t[:, 1] / (passo * .72)
    fila = np.floor(v)
    x, y = (u + (fila % 2) * .5) % 1 - .5, v % 1 - .5
    r = np.sqrt(1.25 * x * x + .62 * y * y)
    aro = np.clip((.19 - np.abs(r - .36)) / .15, 0, 1)
    return np.clip(aro * (.72 + .5 * x * ((fila % 2) * 2 - 1)), 0, 1)


def tela_da_malha(P):
    """Coordenadas (m) das argolas, pela posição em descanso: à volta do braço, da perna ou de frente."""
    ang = lambda a, b, c: np.arctan2(a, b) * c  # noqa: E731
    x, y, z = P.T
    braco, perna = np.abs(x) > .27, z < 1.06
    return np.where(braco[:, None], np.stack([ang(z - 1.635, -(y + .019), .055), x], 1),
                    np.where(perna[:, None], np.stack([ang(np.abs(x) - .14, -(y + .02), .085), z], 1), np.stack([ang(x, -(y + .02) * 1.5, .19), z], 1)))


PASSO = {"malha_das_pernas": (.021, .044), "saia_de_malha": (.0175, .030), "malha_da_axila": (.0155, .026), "malha_da_cintura": (.0155, .026), "camal": (.0115, .026)}   # argola (m): cheia, leve


def desenho(nome, cor, P, tela, versao):
    """(altura 0 a 1, força em metros) do desenho da matéria no texel."""
    leve = versao == "leve"
    if cor == "malha":
        passo = next((v for k, v in PASSO.items() if nome.startswith(k)), (.0135, .026))[leve]
        return argolas(tela_da_malha(P), passo), .0036 if leve else .0028
    if cor == "crina":
        u, v = tela.T
        h = .5 + .28 * np.sin(u * 2 * math.pi / .0125 + 2.2 * np.sin(v * 9 + u * 30)) + .22 * np.sin(u * 2 * math.pi / .0052 + 1.4 * np.sin(v * 14))
        return np.clip(h, 0, 1), .0022 if leve else .0016
    if nome.startswith("gibao") or nome == "gola":
        t = P[:, 0] if nome.startswith("gibao_manga") else np.arctan2(P[:, 0], -(P[:, 1] + .03)) * .15
        return np.abs(np.sin(t * math.pi / .030)) ** .55, .0045
    return np.full(len(P), .5), 0.0


# --------------------------------------------------------------------------
# Forno
# --------------------------------------------------------------------------
def pinta_triangulos(UV, w, h, dono, B, k0):
    """Por texel: triângulo e baricêntricas. v para cima; a imagem tem a linha 0 em cima."""
    X = UV * [w, h]
    X[..., 1] = h - X[..., 1]
    for k, (a, b, c) in enumerate(X):
        x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)).astype(int), (w, h))
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9 or x1 <= x0 or y1 <= y0:
            continue
        x, y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        w1 = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / d
        w2 = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / d
        ok = (w1 >= -1e-6) & (w2 >= -1e-6) & (w1 + w2 <= 1 + 1e-6)
        iy, ix = y[ok].astype(int), x[ok].astype(int)
        dono[iy, ix] = k0 + k
        B[iy, ix] = np.stack([1 - w1[ok] - w2[ok], w1[ok], w2[ok]], -1)


def tangentes(partes):
    """Por parte: (tangente, sinal, normal) de cada canto, como as calculam os motores (Mikktspace)."""
    m = bpy.data.materials.new("_t")
    out = {}
    for p in partes:
        o = montar.objeto(p, m, nome="_t")
        me = o.data
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", p.UV.astype(np.float32).ravel())
        me.calc_tangents()
        n = len(me.loops)
        T, S, N = np.empty(n * 3, np.float32), np.empty(n, np.float32), np.empty(n * 3, np.float32)
        me.loops.foreach_get("tangent", T)
        me.loops.foreach_get("bitangent_sign", S)
        me.loops.foreach_get("normal", N)
        out[p.nome] = T.reshape(-1, 3, 3).astype(float), S.reshape(-1, 3).astype(float), N.reshape(-1, 3, 3).astype(float)
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)
    bpy.data.materials.remove(m)
    return out


def _para_ca(p):
    """Por vértice: matriz que leva normais do espaço do desenho para o descanso do modelo."""
    s, v = p.S[p.F], p.V[p.F]
    e1, e2, E1, E2 = s[:, 1] - s[:, 0], s[:, 2] - s[:, 0], v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]
    n, N = np.cross(e1, e2) * p.vira, np.cross(E1, E2)
    a = np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    k = math.sqrt(np.linalg.norm(N, axis=1).sum() / a.sum())
    A = np.stack([e1, e2, n / np.sqrt(a)], -1)
    B = np.stack([E1, E2, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-15) * np.sqrt(a) * k], -1)
    J = B @ np.linalg.pinv(A)
    w = a[:, 0]
    M = np.zeros((len(p.V), 3, 3))
    for q in range(3):
        np.add.at(M, p.F[:, q], J * w[:, None, None])
    return np.linalg.pinv(M).transpose(0, 2, 1)


def _encosta(F_, P0, nb):
    """Leva os pontos à forma fina; devolve (ponto, normal, aceite)."""
    f, e = F_.f, .7
    P = (P0 + nb * F_.folga).astype(np.float32)                       # parte de fora: assim não cai no avesso da chapa
    E = np.eye(3, dtype=np.float32) * e
    for _ in range(3):
        v = f(P)
        g = np.stack([f(P + d) - v for d in E], 1) / e
        P = P - (np.clip(v, -6, 6) / np.maximum((g * g).sum(1), .3))[:, None] * g
    E *= 2.6                                                          # normal medida em 2 mm: apaga as facetas da curva
    g = np.stack([f(P + d) - f(P - d) for d in E], 1)
    n = unit(g)
    ok = (np.linalg.norm(P - P0, axis=1) < F_.alcance) & (np.abs(f(P)) < 1.5) & ((n * nb).sum(1) > .15)
    return P, n, ok


def _concavo(f, P, n):
    """Oclusão miúda (1 = aberto) e convexidade (1 = quina), pela própria distância."""
    ao = np.ones(len(P))
    for d, k in ((4.0, .55), (11.0, .45)):
        ao -= k * np.clip(1 - f((P + n * d).astype(np.float32)) / d, 0, 1)
    q = np.clip(1 + f((P - n * 5).astype(np.float32)) / 5.0, 0, 1)
    return np.clip(ao, 0, 1), q


def assa(partes, corpo, encaixe, versao, conta=print):
    """partes: as do encaixe, já com UV. corpo: as partes que tapam luz além das próprias (o corpo fixo).
    Devolve imagens: normal (tangente, 0 a 1), ao, quina, avesso, id, pos, nor (descanso, m), tela (m), alto (desenho da matéria)."""
    from esqueleto import Esqueleto
    esq = Esqueleto()
    base = encaixe.split("_")[0]
    w, h = planta.quadro(base, versao)
    sup = 2                                                           # faz-se ao dobro e reduz-se: beiras lisas
    w, h = w * sup, h * sup
    dono, B = np.full((h, w), -1, np.int32), np.zeros((h, w, 3), np.float32)
    Q, k = [p for p in partes if not p.par], 0
    ini = []
    for p in Q:
        pinta_triangulos(p.UV.copy(), w, h, dono, B, k)
        ini.append(k)
        k += len(p.F)
    TSN = tangentes(Q)
    im = {n: np.zeros((h, w) + s, np.float32) for n, s in (("normal", (3,)), ("ao", ()), ("quina", ()), ("avesso", ()), ("pos", (3,)), ("nor", (3,)), ("tela", (2,)), ("alto", ()))}
    im["id"] = np.zeros((h, w), np.uint8)
    im["ao"][:] = 1
    im["normal"][:] = (.5, .5, 1)
    peca = np.full((h, w), -1, np.int16)
    maus = []
    for ip, p in enumerate(Q):
        yx = np.nonzero((dono >= ini[ip]) & (dono < ini[ip] + len(p.F)))
        if not len(yx[0]):
            maus.append(p.nome + " (sem texels)")
            continue
        f, b = dono[yx] - ini[ip], B[yx].astype(float)
        I = lambda A: np.einsum("nk,nk...->n...", b, A)  # noqa: E731
        T, Sg, N = TSN[p.nome]
        P, N, T, Sg = I(p.V[p.F[f]]), unit(I(N[f])), I(T[f]), Sg[f, 0]
        tl = I(p.T[f]) if p.T is not None else I(p.U[f])
        n, ao, q, av = N.copy(), np.ones(len(f)), np.zeros(len(f)), np.zeros(len(f))
        ids = np.full(len(f), IDS.index(p.cor), np.uint8)
        if p.campo is not None:
            fi = fina(p.campo, esq)
            P0 = I(p.S[p.F[f]])
            cr = np.cross(p.S[p.F[:, 1]] - p.S[p.F[:, 0]], p.S[p.F[:, 2]] - p.S[p.F[:, 0]]) * p.vira
            nb = unit(cr)[f]
            if isinstance(fi, Superficie):
                n1, d = fi.perto(P0)
                n1 = n1 * np.sign((n1 * nb).sum(1) + 1e-9)[:, None]
                ok = (d < fi.alcance) & ((n1 * nb).sum(1) > .2)
                Hn = n1
            elif isinstance(fi, Fina):
                H, Hn, ok = _encosta(fi, P0, nb)
                a_, c_ = _concavo(fi.f, H, Hn)
                ao[ok] = a_[ok]
                if fi.quina is not None:
                    q_, av_ = fi.quina(H.astype(np.float32))
                    q[ok], av[ok] = q_[ok], av_[ok]
                else:
                    q[ok] = liso(.12, .6, c_)[ok]
                if p.campo[0] == "cranio":
                    ids[:] = _zonas_do_cranio(H if ok.mean() > .5 else P0)
            else:                                                     # luva: falanges de ferro
                ok, Hn, H = np.zeros(len(f), bool), nb.copy(), P0
                fora = np.full(len(f), 6.0)
                for g, gq, lo, hi, (R, t, h0) in fi:
                    X = ((P0 / 1000 - t) @ R + h0) * 1000
                    j = np.flatnonzero(((X > lo) & (X < hi)).all(1))
                    if not len(j):
                        continue
                    nj = nb[j] @ R
                    Y, m, o = _encosta(Fina(g, gq, 10.0), X[j], nj)
                    v = Y - X[j]
                    lado = np.linalg.norm(v - nj * (v * nj).sum(1, keepdims=True), axis=1)
                    o &= (lado < 3.2) & (nb[j, 2] > .10) & (lado < fora[j])
                    j, Y, m, lado = j[o], Y[o], m[o], lado[o]
                    fora[j] = lado
                    ok[j], Hn[j] = True, m @ R.T
                    a_, c_ = _concavo(g, Y, m)
                    ao[j], q[j], av[j], ids[j] = a_, gq(Y.astype(np.float32))[0], 0, IDS.index("ferro")
                ao[~ok] = .82
            G = _para_ca(p)
            n2 = unit(np.einsum("nij,nj->ni", np.einsum("nk,nkij->nij", b, G[p.F[f]]), Hn))
            ok &= (n2 * N).sum(1) > .05
            peso = _suave(yx, ok, (h, w))
            n = unit(N * (1 - peso) + np.where(ok[:, None], n2, N) * peso)
            if not isinstance(fi, list) and ok.mean() < .85:
                maus.append(f"{p.nome} {ok.mean():.2f}")
        # desenho da matéria: a altura inclina a normal
        alt, forca = desenho(p.nome, p.cor, P, tl, versao)
        if forca:
            e = .0008
            t1 = unit(np.cross(n, np.where(np.abs(n[:, :1]) < .8, [[1.0, 0, 0]], [[0, 1.0, 0]])))
            t2 = np.cross(n, t1)
            if p.cor == "crina":                                      # a tela é a da ilha: deriva-se pela tangente
                d1 = (desenho(p.nome, p.cor, P, tl + [e, 0], versao)[0] - alt) / e * forca
                ti = unit(_direcao_u(p, f))
                n = unit(n - ti * np.clip(d1, -1.2, 1.2)[:, None])
            else:
                d1, d2 = ((desenho(p.nome, p.cor, P + t * e, tl, versao)[0] - alt) / e * forca for t in (t1, t2))
                n = unit(n - t1 * np.clip(d1, -1.4, 1.4)[:, None] - t2 * np.clip(d2, -1.4, 1.4)[:, None])
            ao *= .55 + .45 * np.clip(alt * 1.3, 0, 1)
        Bt = np.cross(N, T) * Sg[:, None]
        nt = np.stack([(n * T).sum(1), (n * Bt).sum(1), np.maximum((n * N).sum(1), .02)], 1)
        im["normal"][yx] = unit(nt) * .5 + .5
        for a, x in (("ao", ao), ("quina", q), ("avesso", av), ("pos", P), ("nor", n), ("tela", tl), ("alto", alt), ("id", ids)):
            im[a][yx] = x
        peca[yx] = ip
    im["ao"] *= sombra(im["pos"], im["nor"], dono >= 0, partes, corpo, 4 if versao == "cheia" else 3)
    cobre = float((dono >= 0).mean())
    im, peca = _alarga(im, dono >= 0, peca)
    if sup > 1:
        im, peca = _reduz(im, sup, peca)
    im["peca"], im["nomes"] = peca, [p.nome for p in Q]
    conta(f"  relevo {versao}/{encaixe}: {w}x{h}, cobre {cobre:.2f}" + (", pouco encosto: " + ", ".join(maus) if maus else ""), flush=True)
    return im


def _suave(yx, ok, forma, s=2.0):
    """Peso (0 a 1) que cai devagar à volta dos texels sem encosto: sem isto ficavam manchas de beira dura."""
    A, B = np.zeros(forma, np.float32), np.zeros(forma, np.float32)
    A[yx], B[yx] = ok, 1
    k = ndi.gaussian_filter(A, s) / np.maximum(ndi.gaussian_filter(B, s), 1e-6)
    return liso(.45, .95, k[yx])[:, None]


def _direcao_u(p, f):
    """Direção (descanso) em que a primeira coordenada da planta cresce."""
    v, u = p.V[p.F], p.T[..., :2]
    E1, E2, a, b = v[:, 1] - v[:, 0], v[:, 2] - v[:, 0], u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]
    d = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    d = np.where(np.abs(d) < 1e-14, 1e-14, d)[:, None]
    return ((E1 * b[:, 1:] - E2 * a[:, 1:]) / d)[f]


def _zonas_do_cranio(H):
    """Osso, dente ou o escuro da órbita, por texel (mm do conceito)."""
    import cavalo as K
    q = np.asarray(H, np.float32).copy()
    q[:, 0] = np.abs(q[:, 0])
    k = q - K.ORB * [1, 1, 1.2]
    fu = k @ K.ORD
    ra = np.linalg.norm(k - fu[:, None] * K.ORD, axis=1)
    ids = np.full(len(q), IDS.index("osso"), np.uint8)
    z = q.copy()
    z[:, 2] /= K.FUNDO
    ids[K._dentes(z.astype(np.float32)) < 1.2] = IDS.index("dente")
    ids[(ra < 40) & (fu < -3) & (fu > -90)] = IDS.index("negro")
    return ids


def sombra(P, N, cobre, partes, corpo, passo, raios=28, longe=.30):
    """Oclusão larga em descanso, um texel em cada `passo`, e alisada."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    ps = partes + corpo
    k = np.r_[0, np.cumsum([len(p.V) for p in ps])]
    t = BVHTree.FromPolygons(np.vstack([p.V for p in ps]).tolist(), np.vstack([p.F + a for p, a in zip(ps, k)]).tolist())
    h, w = cobre.shape
    m = np.zeros_like(cobre)
    m[passo // 2::passo, passo // 2::passo] = True
    y, x = np.nonzero(m & cobre)
    g = (1 + 5 ** .5) / 2
    i = np.arange(raios) + .5
    z, fi = np.sqrt(1 - i / raios), 2 * math.pi * i / g
    D = np.stack([np.cos(fi) * np.sqrt(1 - z * z), np.sin(fi) * np.sqrt(1 - z * z), z], 1)
    p, n = P[y, x].astype(float), N[y, x].astype(float)
    a = unit(np.cross(n, np.where(np.abs(n[:, :1]) < .8, [[1.0, 0, 0]], [[0, 1.0, 0]])))
    b = np.cross(n, a)
    o = p + n * .0065
    R = D[None, :, :1] * a[:, None] + D[None, :, 1:2] * b[:, None] + D[None, :, 2:] * n[:, None]
    ao = np.zeros(len(p))
    cast = t.ray_cast
    for j, (q, r) in enumerate(zip(o.tolist(), R.tolist())):
        q = Vector(q)
        s = 0.0
        for d in r:
            u = cast(q, d, longe)[3]
            s += 1.0 if u is None else (u / longe) ** .7
        ao[j] = s / raios
    G, W = np.zeros((h, w)), np.zeros((h, w))
    G[y, x], W[y, x] = ao, 1
    s = passo * .9
    G, W = ndi.gaussian_filter(G, s), ndi.gaussian_filter(W, s)
    return np.where(cobre & (W > 1e-6), np.clip(G / np.maximum(W, 1e-6), .06, 1), 1).astype(np.float32)


def _alarga(im, cobre, peca):
    """Enche o vazio com o texel mais perto: as ilhas não sangram a cor do fundo."""
    i = ndi.distance_transform_edt(~cobre, return_distances=False, return_indices=True)
    return {k: v[tuple(i)] for k, v in im.items()}, peca[tuple(i)]


def _reduz(im, k, peca):
    out = {}
    h, w = im["id"].shape
    f = lambda v: v.reshape(h // k, k, w // k, k, *v.shape[2:])  # noqa: E731
    for n, v in im.items():
        if n in ("id", "tela", "pos"):
            out[n] = v[k // 2::k, k // 2::k]
        else:
            x = f(v).mean((1, 3))
            if n == "normal":
                x = unit(x * 2 - 1) * .5 + .5
            elif n == "nor":
                x = unit(x)
            out[n] = x.astype(np.float32)
    return out, peca[k // 2::k, k // 2::k]
