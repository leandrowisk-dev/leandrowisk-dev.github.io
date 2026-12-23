"""Uma malha, um material, um atlas: empacota as ilhas (metros x densidade), pinta o atlas provisório por
texel e devolve o objeto do Blender com cor, normal e oclusão/rugosidade/metal (mapas do design)."""
from __future__ import annotations

import bpy
import numpy as np

from .malha import SUPS, Malha, unit


def _caixas(m, esc):
    """Ilhas por id: caixa em unidades escaladas."""
    n = m.ilha.max() + 1
    q = m.F[:, 3] >= 0
    U = m.UV.copy()
    U[~q, 3] = U[~q, 0]
    mn, mx = np.full((n, 2), 9e9), np.full((n, 2), -9e9)
    np.minimum.at(mn, m.ilha, U.min(1))
    np.maximum.at(mx, m.ilha, U.max(1))
    return mn, (mx - mn) * esc[:, None]


def empacotar(m, dens, px, margem=3):
    """Prateleiras de caixas (maior primeiro), com meia-volta de 90° quando ajuda a ficar em pé. `dens` por
    ilha. Procura a maior escala que cabe. Devolve UV 0..1 e px por metro por ilha."""
    n = m.ilha.max() + 1
    mn, tam = _caixas(m, np.ones(n))
    tam = np.maximum(tam, 1e-5) * dens[:, None]
    # ilhas deitadas ficam de pé
    vira = tam[:, 0] > tam[:, 1] * 1.05
    tv = np.where(vira[:, None], tam[:, ::-1], tam)

    def tenta(s):
        w, h = np.ceil(tv[:, 0] * s) + margem * 2, np.ceil(tv[:, 1] * s) + margem * 2
        if w.max() > px or h.max() > px:
            return None
        ordem = np.lexsort((-w, -h))
        ceu = np.zeros(px, int)                              # linha do céu: altura ocupada por coluna
        pos = np.zeros((n, 2), int)
        passo = max(1, px // 512)
        for i in ordem:
            a, b = int(w[i]), int(h[i])
            # máximo móvel do céu em janelas de largura a
            c = px - a
            xs = np.arange(0, c + 1, passo)
            jan = np.lib.stride_tricks.sliding_window_view(ceu, a)[xs].max(1)
            k = jan.argmin()
            if jan[k] + b > px:
                return None
            pos[i] = xs[k], jan[k]
            ceu[xs[k]: xs[k] + a] = jan[k] + b
        return pos
    lo, hi = 0.0, px / np.sqrt((tv[:, 0] * tv[:, 1]).sum())
    bom = None
    s = hi * .75
    for _ in range(9):
        p = tenta(s)
        if p is None:
            hi = s
        else:
            lo, bom = s, p
        s = (lo + hi) / 2 if bom is not None else s * .85
    s = lo
    UV = (m.UV - mn[m.ilha][:, None]) * dens[m.ilha][:, None, None]
    v = vira[m.ilha]
    UV[v] = np.stack([UV[v][:, :, 1], tam[m.ilha[v]][:, None, 0] - UV[v][:, :, 0]], -1)      # gira -90°
    UV = (UV * s + bom[m.ilha][:, None] + margem) / px
    return UV, s * dens


def _raster(m, UV, px):
    """Por texel: face de triângulo e baricêntricas."""
    T, of, oc = m.tris()
    t = UV[of[:, None], oc] * px
    dono = np.full((px, px), -1, np.int32)
    B = np.zeros((px, px, 3), np.float32)
    dup = 0
    for k, (a, b, c) in enumerate(t):
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int)
        x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int)
        x0, y0 = max(x0, 0), max(y0, 0)
        X, Y = np.meshgrid(np.arange(x0, min(x1, px)) + .5, np.arange(y0, min(y1, px)) + .5)
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9 or not X.size:
            continue
        w1 = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / d
        w2 = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / d
        w0 = 1 - w1 - w2
        ok = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        iy, ix = Y[ok].astype(int), X[ok].astype(int)
        ant = dono[iy, ix]
        dentro = (w0[ok] > .02) & (w1[ok] > .02) & (w2[ok] > .02)
        dup += int(((ant >= 0) & dentro).sum())
        dono[iy, ix] = k
        B[iy, ix] = np.stack([w0[ok], w1[ok], w2[ok]], -1)
    return dono, B, T, of, oc, dup


def pintar(m, UV, ppm, px, acha, ao=None):
    """Mapas (px, px, 3) lineares: cor, normal (0..1) e ORM. `acha(nome)` = superficies.tabela(...)."""
    from scipy.ndimage import distance_transform_edt
    dono, B, T, of, oc, dup = _raster(m, UV, px)
    vazio = dono < 0
    ind = distance_transform_edt(vazio, return_distances=False, return_indices=True)
    cheio = dono >= 0
    iy, ix = np.where(cheio)
    k, b = dono[cheio], B[cheio]
    uvm = np.einsum("nk,nki->ni", b, m.UV[of[k][:, None], oc[k]])
    cv = np.einsum("nk,nki->ni", b, m.cor[T[k]])
    a = np.ones(len(k)) if ao is None else np.einsum("nk,nk->n", b, ao[T[k]])
    fk = of[k]
    extra = np.zeros(len(k))
    for a0, b0, f in getattr(m, "tintas", []):               # desenho pela posição (rosto, mão)
        q = (fk >= a0) & (fk < b0)
        if q.any():
            r_ = f(np.einsum("nk,nki->ni", b[q], m.V[T[k[q]]]), cv[q])
            if isinstance(r_, tuple):                        # (cor, altura em m): dobra desenhada no relevo
                cv[q], extra[q] = r_
            else:
                cv[q] = r_
    if "olhos" in SUPS:
        a = np.where(m.sup[fk] == SUPS.index("olhos"), np.maximum(a, .80), a)
    cor, H = np.zeros((px, px, 3), np.float32), np.zeros((px, px), np.float32)
    orm = np.zeros((px, px, 3), np.float32)
    orm[..., 0], orm[..., 1] = 1, .9
    C, h, R, Mt = cv.copy(), np.zeros(len(k)), np.full(len(k), .9), np.zeros(len(k))
    s = m.sup[of[k]]
    livre = np.ones(len(k), bool)
    for a0, b0, p in getattr(m, "props", []):                # props: o pintor do setor deles, por texel
        q = (fk >= a0) & (fk < b0)
        if not q.any() or p["pintor"] is None:
            continue
        livre &= ~q
        ff, cc, bb = fk[q] - a0, oc[k[q]], b[q]
        campo = dict(loc=np.einsum("nk,nki->ni", bb, p["loc"][ff[:, None], cc]).astype(np.float32), rel=np.einsum("nk,nki->ni", bb, p["rel"][ff[:, None], cc]).astype(np.float32),
                     nrm=np.einsum("nk,nki->ni", bb, p["nrm"][ff[:, None], cc]).astype(np.float32), zona=p["zona"][ff], mat=np.array(SUPS)[m.sup[fk[q]]], texel=float(1000 / ppm[m.ilha[fk[q]]].mean()), ob=p.get("ob"), face=p["face"][ff])
        c_, r_, m_, h_ = p["pintor"](campo)
        C[q], R[q], Mt[q], h[q] = c_, r_, m_, h_ / 1000
    for i in np.unique(s[livre]):
        q = (s == i) & livre
        c_, h_, r_, m_ = acha(SUPS[i])(uvm[q, 0], uvm[q, 1], cv[q])
        C[q], h[q], R[q], Mt[q] = c_, h_, r_, m_
    h = h + extra
    C = C * (.42 + .58 * a)[:, None]                         # oclusão de leve na cor (guia, seção 0)
    cor[iy, ix], H[iy, ix] = np.clip(C, 0, 1), h * ppm[m.ilha[of[k]]]                     # altura em px
    orm[iy, ix] = np.stack([a, np.clip(R, .05, 1), Mt], -1)
    cor, H, orm = (X[ind[0], ind[1]] for X in (cor, H, orm))
    gy, gx = np.gradient(H)
    sz = np.where(cheio, 1, 0)
    nr = np.stack([-gx, -gy, np.ones_like(H)], -1)
    # sem degrau na beira da ilha
    from scipy.ndimage import binary_erosion
    dentro = binary_erosion(sz, iterations=1)
    nr[~dentro] = (0, 0, 1)
    nr = unit(nr) * .5 + .5
    return cor, nr, orm, dict(cobertura=round(float(cheio.mean()), 3), texels_sobrepostos=dup)


def _img(nome, A, srgb):
    px = A.shape[0]
    im = bpy.data.images.new(nome, px, px, alpha=False)
    im.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
    X = np.clip(A, 0, 1)
    if srgb:
        X = np.where(X <= .0031308, X * 12.92, 1.055 * X ** (1 / 2.4) - .055)
    im.pixels.foreach_set(np.concatenate([X, np.ones((px, px, 1))], -1).astype(np.float32).ravel())
    im.pack()
    return im


def material(nome, cor, nr, orm):
    mt = bpy.data.materials.new(nome)
    mt.use_nodes = True
    mt.use_backface_culling = False
    N, L = mt.node_tree.nodes, mt.node_tree.links
    p = N["Principled BSDF"]
    t = {k: N.new("ShaderNodeTexImage") for k in ("cor", "normal", "orm")}
    t["cor"].image, t["normal"].image, t["orm"].image = _img(nome + "_cor", cor, True), _img(nome + "_normal", nr, False), _img(nome + "_orm", orm, False)
    sep, nm = N.new("ShaderNodeSeparateColor"), N.new("ShaderNodeNormalMap")
    L.new(t["cor"].outputs[0], p.inputs["Base Color"])
    L.new(t["orm"].outputs[0], sep.inputs[0])
    L.new(sep.outputs["Green"], p.inputs["Roughness"])
    L.new(sep.outputs["Blue"], p.inputs["Metallic"])
    L.new(t["normal"].outputs[0], nm.inputs["Color"])
    L.new(nm.outputs[0], p.inputs["Normal"])
    return mt


def normais_canto(m):
    """Normal por canto: quina viva acima de `angulo` por face vizinha; `Nc` manda onde existe."""
    T, of, oc = m.tris()
    V = m.V
    P = V[m.F]
    q = m.F[:, 3] >= 0
    n = np.cross(P[:, 2] - P[:, 0], np.where(q[:, None], P[:, 3], P[:, 0]) - P[:, 1])
    n[~q] = np.cross(P[~q, 1] - P[~q, 0], P[~q, 2] - P[~q, 0])
    fn = unit(n)
    viz = [[] for _ in range(len(V))]
    for f in range(len(m.F)):
        for i in m.F[f]:
            if i >= 0:
                viz[i].append(f)
    cos = np.cos(np.radians(m.ang_face if hasattr(m, "ang_face") else np.full(len(m.F), m.angulo)))
    out = []
    for f in range(len(m.F)):
        for i in m.F[f]:
            if i < 0:
                continue
            if m.Nc is not None and (m.Nc[i] @ m.Nc[i]) > .01:
                out.append(m.Nc[i])
                continue
            vs = viz[i]
            k = fn[vs] @ fn[f] > cos[f]
            s = (n[vs] * k[:, None]).sum(0)
            out.append(s / max(np.linalg.norm(s), 1e-12))
    return np.array(out)


def oclusao(m, alcance=.10, n=28, semente=1):
    """AO por vértice, por raios contra a própria malha (T-pose ou a pose em que ela estiver)."""
    from mathutils import Vector
    b = m.bvh()
    N = m.normais(1)
    r = np.random.default_rng(semente)
    D = unit(r.normal(size=(n, 3)))
    out = np.zeros(len(m.V))
    for i, (v, k) in enumerate(zip(m.V, N)):
        o = Vector(v + k * .002)
        s = 0.
        for d in D:
            e = d if d @ k > 0 else -d
            h = b.ray_cast(o, Vector(unit(e + k * .5)), alcance)
            s += 1 if h[0] is None else (h[3] / alcance) ** .7
        out[i] = s / n
    return out


_ = Malha
