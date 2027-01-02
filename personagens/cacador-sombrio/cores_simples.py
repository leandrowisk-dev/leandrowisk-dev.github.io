"""Cores simples por peça, para julgar a forma: cor da ficha, fundo nas dobras, beira gasta clara. Não é a pintura final.

    m = pinta(partes, mapas do relevo, todas as partes)   -> cor, normal, orm, emissao (0 a 1; cor e emissão em sRGB)
"""
import json
import pathlib

import numpy as np

import relevo as Re

C = json.loads((pathlib.Path(__file__).resolve().parent / "design.json").read_text())["cores_pintadas"]
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.  # noqa: E731
_c = lambda k, alto="quina": (hx(C[k]["base"]), hx(C[k]["fundo"]), hx(C[k][alto]))  # noqa: E731
# matéria -> (cor, fundo, beira), aspereza, metal
COR = {"pele": ((hx("#A67B67"), hx("#6E4A3C"), hx("#B98C76")), .60, 0), "olhos": ((hx("#B9B0A8"), hx("#543A26"), hx("#B9B0A8")), .25, 0), "sobrancelha": ((hx("#33261F"),) * 3, .8, 0),
       "ardosia": (_c("ardosia", "claro"), .95, 0), "calca": (_c("ardosia_calca", "claro"), .95, 0), "couro_capa": (_c("couro_negro_capa", "crista"), .76, 0), "couro_capuz": (_c("couro_negro_capuz"), .78, 0),
       "couro_peitoral": (_c("couro_negro_peitoral"), .55, 0), "couro_negro": (_c("couro_negro"), .58, 0), "couro_castanho": (_c("couro_castanho"), .62, 0), "couro_claro": (_c("couro_claro", "claro"), .90, 0),
       "prata": (_c("prata", "claro"), .95, 0), "ferro": (_c("ferro"), .50, .9), "chifre": (_c("chifre", "claro"), .50, 0), "luar": ((hx("#CBC7DB"), hx("#9F90BC"), hx("#F5F3FA")), .80, 0)}
ACESO = {"marca_luz": 1.0, "broche_luz": .5}


def _sombra(P, N, todas, raios=40, longe=.16):
    """Luz que chega a cada ponto (0 a 1), com o modelo inteiro a tapar."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    V, F, k = [], [], 0
    for p in todas:
        V.append(p.V)
        F.append(p.F + k)
        k += len(p.V)
    b = BVHTree.FromPolygons(np.vstack(V).tolist(), np.vstack(F).tolist())
    i = np.arange(raios) + .5
    f, a = np.arccos(1 - i / raios * .96), np.pi * (1 + 5 ** .5) * i
    d = np.stack([np.cos(a) * np.sin(f), np.sin(a) * np.sin(f), np.cos(f)], 1)
    out = np.zeros(len(P))
    for j, (p, n) in enumerate(zip(P, N)):
        t = np.cross(n, (1, 0, 0) if abs(n[0]) < .8 else (0, 1, 0))
        t /= np.linalg.norm(t) + 1e-9
        D = d[:, :1] * t + d[:, 1:2] * np.cross(n, t) + d[:, 2:] * n
        o = Vector(p + n * .0025)
        s = 0.
        for e, w in zip(D, d[:, 2]):
            h = b.ray_cast(o, Vector(e), longe)[3]
            s += w * (1 if h is None else (h / longe) ** .7)
        out[j] = s / d[:, 2].sum()
    return out


def pinta(ps, m, todas):
    from scipy.spatial import cKDTree
    h, w = m["id"].shape
    k2 = m["ids"].shape[0] // h
    ids = m["ids"][::k2, ::k2]
    P, n0, qn = m["P"][::k2, ::k2], m["n0"][::k2, ::k2], m["quina"][::k2, ::k2]
    # oclusão por vértices e meios de face, espalhada pelos texels
    A = np.vstack([np.vstack([p.V[p.F].mean(1), p.V[p.F[:, 0]] * .7 + p.V[p.F[:, 1:]].mean(1) * .3, p.V[p.F[:, 1]] * .7 + p.V[p.F[:, [0, 2]]].mean(1) * .3, p.V[p.F[:, 2]] * .7 + p.V[p.F[:, :2]].mean(1) * .3]) for p in ps])
    n = np.vstack([np.tile((lambda x: x / (np.linalg.norm(x, axis=1, keepdims=True) + 1e-12))(np.cross(p.V[p.F[:, 1]] - p.V[p.F[:, 0]], p.V[p.F[:, 2]] - p.V[p.F[:, 0]])), (4, 1)) for p in ps])
    s = _sombra(A, n, todas)
    ch = ids > 0
    X = np.hstack([P[ch], n0[ch] * .03])
    d, i = cKDTree(np.hstack([A, n * .03])).query(X, k=5)
    we = 1 / (d + .002) ** 2
    oc = np.ones((h, w))
    oc[ch] = (s[i] * we).sum(1) / we.sum(1)
    cor, orm, emi = np.zeros((h, w, 3)), np.ones((h, w, 3)) * (1, .8, 0), np.zeros((h, w, 3))
    for k, nome in enumerate(Re.IDS):
        q = ids == k
        if nome == "vazio" or not q.any():
            continue
        (ba, fu, al), asp, me = COR[nome]
        x = qn[q][:, None]
        g = np.clip(x, -1, 1)
        if nome in ("couro_capa", "prata"):
            g, bo = x * .20, np.clip(x - 1, 0, 1)                     # beira cosida: viva mais clara que a crista
        c = ba + (al - ba) * np.clip(g, 0, 1) * .75 + (fu - ba) * np.clip(-g, 0, 1) * .8
        if nome in ("couro_capa", "prata"):
            c = c * (1 - bo) + hx(C["couro_castanho"]["quina"]) * bo
        c = c * (.55 + .45 * oc[q][:, None])
        cor[q] = c
        orm[q] = np.stack([.25 + .75 * oc[q], asp + .15 * (1 - np.clip(x[:, 0], 0, 1)) * (me == 0) * .4, 0 * oc[q] + me], 1)
    # íris e luar por posição
    for p in ps:
        if p.nome.startswith("olho_"):
            c = p.V.mean(0)
            q = (ids == Re.IDS.index("olhos")) & (P[..., 0] * c[0] > 0)
            ce = c + [0, .002, -.001]
            r = np.hypot(P[q][:, 0] - ce[0], P[q][:, 2] - ce[2])
            t = np.clip((.0068 - r) / .0012, 0, 1)[:, None]
            pu = np.clip((.0030 - r) / .0008, 0, 1)[:, None]
            cor[q] = (cor[q] * (1 - t) + hx("#543A26") * t) * (1 - pu * .9)
            if not any(a.nome.startswith("sobrancelha") for a in ps):  # na leve a sobrancelha é pintada
                u, z = np.abs(P[..., 0]) - abs(c[0]), P[..., 2] - c[2]
                q = (ids == Re.IDS.index("pele")) & (P[..., 0] * c[0] > 0) & (P[..., 1] < -.08)
                h = np.interp(u, [-.019, -.009, .004, .016, .027], [.0135, .0152, .0175, .0180, .0140])
                t = np.clip(1.6 - np.abs(z - h) / np.interp(u, [-.021, -.018, .004, .027], [.0005, .0028, .0030, .0010]), 0, 1) * q
                cor[:] = cor * (1 - t[..., None] * .85) + hx("#33261F") * t[..., None] * .85
        if p.nome in ACESO:
            lo, hi = p.V.min(0) - .004, p.V.max(0) + .004
            q = (ids == Re.IDS.index("luar")) & ((P > lo) & (P < hi)).all(-1)
            if p.nome == "marca_luz":                                 # miolo claro, violeta para a beira
                import capa_fina as Cf
                t = np.clip(-Cf.marca(P[q][:, 0], P[q][:, 2]) / .017, 0, 1)[:, None]
            else:
                c, ax = p.V.mean(0), np.linalg.svd(p.V - p.V.mean(0))[2][1]
                t = np.clip(1 - np.abs((P[q] - c) @ ax)[:, None] / .010, 0, 1)
            K_ = [hx(C["luar_aceso"][k]) for k in ("parede", "passagem", "corpo", "miolo")]
            x = t * 3
            col = K_[0] * np.clip(1 - x, 0, 1) + K_[1] * np.clip(1 - np.abs(x - 1), 0, 1) + K_[2] * np.clip(1 - np.abs(x - 2), 0, 1) + K_[3] * np.clip(x - 2, 0, 1)
            emi[q], cor[q] = col * ACESO[p.nome], col * .45
    q = ids == Re.IDS.index("pele")
    if q.any():                                                       # 44 anos: testa, pálpebras e olheiras
        import rosto
        su, ol = (x[:, None] for x in rosto.sombra(P[q].astype(float)))
        c = cor[q] * (1 - .22 * ol * (1 - hx("#8A6A72") / hx("#A67B67") * .6))
        cor[q] = c * (1 - .38 * su)
    f = ids == 0
    if f.any():                                                       # os intervalos da planta levam a cor do vizinho
        from scipy import ndimage as ndi
        i = ndi.distance_transform_edt(f, return_distances=False, return_indices=True)
        for a in (cor, orm, emi):
            a[:] = a[tuple(i)]
    return dict(cor=cor.astype(np.float32), normal=(m["normal"] * .5 + .5).astype(np.float32), orm=orm.astype(np.float32), emissao=emi.astype(np.float32))
