"""Prancha de conceito da Foice: as duas formas (A, B) e os seis níveis. Só imagem: nada daqui vai para o jogo.

  python3 conceitos/foice.py --trab <pasta de rascunho> [--so inteira|corpo|niveis|medir|montar] [--amostras 96] [--escala 1]

Desenho em kits/design-armas-novas.md, secção 1. O cabo, a pega, os manípulos, o gancho, o sino e as cores dos níveis vêm do
kits/gadanha.py (só lidos); a lâmina, a argola e a corda são feitas aqui. Medidas em mm: u para a ponta, z a partir da ponteira.
"""
import argparse
import math
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
VEN = AQUI.parent
for _p in (VEN / "kits", VEN, VEN.parents[1] / "estudio"):
    sys.path.insert(0, str(_p))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from scipy.interpolate import CubicSpline, PchipInterpolator  # noqa: E402

import arma as ARMA  # noqa: E402
import cajado as CJ  # noqa: E402
import gadanha as G  # noqa: E402
import niveis_b as NB  # noqa: E402
import texturas as T  # noqa: E402

sd, L = T.suave_degrau, T.lin_hex
U = np.array([*(CJ.U_XY / np.hypot(*CJ.U_XY)), 0.0])                         # para a ponta da lâmina
W = np.array([-U[1], U[0], 0.0])                                             # de través à chapa
# da pega (m) para a T-pose do corpo: a mesma mão das outras armas (kits.colocar_arma)
NA_MAO = Matrix(((.728327, .685229, 0, -.757511), (0, 0, -1, -.027314), (-.685229, .728327, 0, 1.344739), (0, 0, 0, 1)))

FORMAS = {
    "A": dict(
        costas=((27, 2092), (74, 2190), (165, 2282), (285, 2352), (410, 2390), (535, 2396), (650, 2374), (750, 2328), (832, 2268), (890, 2204)),
        fio=((91, 2028), (158, 2114), (230, 2196), (324, 2263), (425, 2306), (530, 2324), (632, 2319), (729, 2293), (815, 2249), (890, 2204)),
        grosso=3.4, nervo=(14, 9), gume=24, redondo=46, bico=0, argola=17, esporao=None, viva=False, faixa=30, letra=24, ate=56),
    "B": dict(
        costas=((27, 2092), (60, 2212), (132, 2328), (245, 2424), (385, 2476), (525, 2482), (650, 2444), (748, 2370), (806, 2286), (830, 2215)),
        fio=((134, 2030), (187, 2130), (246, 2224), (315, 2303), (409, 2358), (513, 2384), (615, 2376), (712, 2335), (785, 2275), (830, 2215)),
        grosso=4.6, nervo=(18, 12), gume=34, redondo=0, bico=13, argola=22,
        esporao=((-12, 2096), (-62, 2117), (-120, 2107), (-172, 2064)), viva=True, faixa=38, letra=30, ate=70),
}
NIVEIS = {1: "Couro", 2: "Ferro", 3: "Aço", 4: "Gravado", 5: "Encantado", 6: "Abismo"}
COR = dict(G.NIVEL)
COR[1] = dict(ferro="#6F6A64", rug=.62, dorso="#2B2622", fio="#A8A29A", nervo="#4A443E", nervo_rug=.66, anel="#7A5A34", sino="#7A5A34", quina="#A8A29A",
              madeira="#5A4430", couro="#8A6A46", corda="#B7A57C")
PX = 2.5                                                                     # pontos por mm na pintura da chapa


# ==========================================================================
# Malha
# ==========================================================================
def _p(u, z, v=0.0):
    """(u, z, v) em mm -> metros no referencial da pega."""
    u, z, v = np.broadcast_arrays(np.asarray(u, float), z, v)
    return (u[..., None] * U + v[..., None] * W + z[..., None] * np.array([0, 0, 1.0]) - np.array([0, 0, CJ.PEGA_Z])) / 1000


def _objeto(nome, V, F, mat, uv=None, liso=True):
    me = bpy.data.meshes.new(nome)
    me.from_pydata(V.reshape(-1, 3).tolist(), [], [tuple(map(int, f)) for f in F])
    if uv is not None:
        lay = me.uv_layers.new(name="UVMap")
        vi = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", vi)
        lay.data.foreach_set("uv", uv.reshape(-1, 2)[vi].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [liso] * len(me.polygons))
    me.materials.append(mat)
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _grade(n, k, vira=False, fecha=False, base=0):
    i, j = np.meshgrid(np.arange(n - 1), np.arange(k if fecha else k - 1), indexing="ij")
    a, b = i * k + j, i * k + (j + 1) % k
    f = np.stack([a, b, b + k, a + k], -1).reshape(-1, 4) + base
    return f[:, ::-1] if vira else f


def _tubo(nome, aneis, mat, angulo=None):
    """Anéis (n, k, 3) -> sólido liso com tampas; `angulo` marca as quinas vivas."""
    n, k = aneis.shape[:2]
    F = list(_grade(n, k, fecha=True)) + [np.arange(k)[::-1], np.arange(k) + (n - 1) * k]
    ob = _objeto(nome, aneis, F, mat)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    if angulo:
        ob.data.set_sharp_from_angle(angle=math.radians(angulo))
    return ob


def linhas(forma, n=520):
    """Costas e fio em pares (u, z), mm ao longo da chapa e largura: as duas linhas partilham o parâmetro, por isso nunca se cruzam."""
    q = FORMAS[forma]
    a, b = np.array(q["costas"], float), np.array(q["fio"], float)
    m = (a + b) / 2
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))]
    k = np.linspace(0, 1, n)
    k = np.unique(np.r_[k, 1 - .06 * np.linspace(0, 1, 40) ** 2, .06 * np.linspace(0, 1, 60)]) * t[-1]
    ca, cb = CubicSpline(t, a)(k), CubicSpline(t, b)(k)
    mais = ca + (cb - ca) * np.clip(34 / np.maximum(np.linalg.norm(cb - ca, axis=1), 34), 0, 1)[:, None]
    x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mais, axis=0), axis=1))]
    w = np.linalg.norm(cb - ca, axis=1)
    if q["redondo"]:                                                         # calcanhar redondo
        r = q["redondo"]
        s = np.sqrt(np.clip(1 - (1 - np.clip(x, 0, r) / r) ** 2, 0, 1))
        s = .45 + .55 * s
        cb = ca + (cb - ca) * s[:, None]
        w = w * s
    return ca, cb, x, w


def lamina(forma, mat):
    """A chapa: costas grossas, faces um pouco cavadas, gume biselado. As normais param no bisel, para ele se ler."""
    q = FORMAS[forma]
    ca, cb, x, w = linhas(forma)
    n = len(x)
    g = np.gradient((ca + cb) / 2, x, axis=0)
    g /= np.linalg.norm(g, axis=1, keepdims=True)
    f = np.minimum(q["gume"], .42 * w)
    V, F, UV, base = [], [], [], 0
    Lx, Ly = x[-1], 200.0
    for lado in (1, -1):
        for y0, y1, k in ((0, 1, 16), (1, 2, 6)):                            # face; bisel
            v = np.linspace(y0, y1, k)
            y = np.where(v <= 1, v * (w - f)[:, None], (w - f)[:, None] + (v - 1) * f[:, None])
            meia = q["grosso"] / 2 * np.minimum(1, .30 + w / 80)[:, None]
            h = meia * (1 - .30 * np.sin(np.pi * np.clip(v, 0, 1))) if y1 == 1 else meia * (1 - (v - 1)) + .12
            h = np.broadcast_to(h, y.shape)
            p = ca[:, None] + (cb - ca)[:, None] * (y / np.maximum(w, 1e-6)[:, None])[..., None]
            morde = q["bico"] * np.sin(np.pi * np.clip(y / w[:, None], 0, 1)) * np.clip(1 - x / 60, 0, 1)[:, None] ** 2
            p = p + g[:, None] * morde[..., None]
            V.append(_p(p[..., 0], p[..., 1], lado * h).reshape(-1, 3))
            UV.append(np.stack([np.broadcast_to(x[:, None], y.shape) / Lx, y / Ly], -1).reshape(-1, 2))
            F.append(_grade(n, k, vira=lado > 0, base=base))
            base += n * k
    # topo do calcanhar, entre as duas faces
    ini = np.cumsum([0] + [len(v) for v in V])
    fr = np.r_[ini[0] + np.arange(16), ini[1] + np.arange(1, 6)]
    tr = np.r_[ini[2] + np.arange(16), ini[3] + np.arange(1, 6)]
    F.append(np.stack([fr[:-1], fr[1:], tr[1:], tr[:-1]], -1))
    return _objeto("lamina", np.concatenate(V), np.concatenate(F), mat, np.concatenate(UV))


def nervo(forma, mat):
    """O espigão que sobe junto do cabo e vira o nervo das costas: uma peça de forja só, sem quebra."""
    q = FORMAS[forma]
    ca, cb, x, w = linhas(forma)
    c = np.vstack([[(23, 2004), (23, 2030), (23.5, 2056), (24.5, 2078)], ca[x > 4]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    st = np.unique(np.r_[np.linspace(0, s[-1] - 30, 420), s[-1] - 30 * np.linspace(1, 0, 24) ** 1.5])
    p = np.stack([PchipInterpolator(s, c[:, i])(st) for i in (0, 1)], 1)
    from scipy.ndimage import gaussian_filter1d
    liso = gaussian_filter1d(p, 7, axis=0, mode="nearest")
    k = sd(170, 110, st)[:, None]                                            # só a saída do cabo é amaciada
    p = p * (1 - k) + liso * k
    g = np.gradient(p, st, axis=0)
    g /= np.linalg.norm(g, axis=1, keepdims=True)
    nn = np.stack([g[:, 1], -g[:, 0]], 1)                                    # para o fio
    alto, largo = q["nervo"]
    fim = s[-1]
    A = np.interp(st, [0, 80, 150, fim * .6, fim - 60, fim], [8, 9, alto, alto * .85, alto * .42, .5])
    B = np.interp(st, [0, 80, 150, fim * .6, fim - 60, fim], [8.5, 8.5, largo / 2, largo * .42, largo * .24, .3])
    if q["viva"]:                                                            # quina viva a meio do lombo
        perfil = [(-.52, 0), (-.30, .52), (-.05, .92), (.18, 1), (.62, .80), (1, .34), (1, -.34), (.62, -.80), (.18, -1), (-.05, -.92), (-.30, -.52)]
    else:
        perfil = [(.25 - .72 * math.cos(a), math.sin(a)) for a in np.arange(18) * 2 * math.pi / 18]
    an = np.stack([_p(p[:, 0] + nn[:, 0] * a * A, p[:, 1] + nn[:, 1] * a * A, b * B) for a, b in perfil], 1)
    return _tubo("nervo", an, mat, 30 if q["viva"] else 60)


def cabo(mat):
    """A mesma haste torta da arma de hoje, aqui com a malha inteira do mapa de raios."""
    import volume as V
    tr = CJ.Tronco(G.EIXO)
    z = np.arange(1.0, G.TOPO + 1, 1.5)
    antes, CJ.ANEIS = CJ.ANEIS, ()
    R = CJ.raio_haste(z, na=144, tronco=tr, topo=G.TOPO)
    CJ.ANEIS = antes
    Z = z[:, None]
    alto = V.liso(1980, 2010, Z)
    R = R * (1 - alto) + np.minimum(R, tr.d(Z) / 2 + .3) * alto
    R = R - 5 * V.liso(G.TOPO - 9, G.TOPO + 1, Z) ** 2 - 4 * V.liso(13, 0, Z) ** 1.5
    pega = V.liso(1059, 1064, Z) * V.liso(1251, 1246, Z)
    R = R * (1 - pega) + np.minimum(R, 16.0) * pega
    a = np.arange(R.shape[1]) * 2 * math.pi / R.shape[1]
    P = tr.ponto(Z, a[None], R)
    return _tubo("haste", CJ._m(P), mat, 75)


def argola(forma, mat, mat_esporao):
    """Abraça o cabo e o espigão. A da B é mais alta e o esporão nasce dela."""
    h = FORMAS[forma]["argola"]
    n = 120
    t = np.arange(n) * 2 * math.pi / n
    c, s = np.cos(t), np.sin(t)
    perfil = [(-h + 1, 0), (-h, 1.6), (-h, 4.4), (-h + 1.2, 5.6), (-h + 5.5, 5.6), (-h + 7, 4.6), (-h + 7.8, 3.2)]
    perfil += [(-z, f) for z, f in perfil[::-1]]
    an = [_p(4 + np.sign(c) * abs(c) ** .8 * (25.5 + f), 2070 + z, np.sign(s) * abs(s) ** .8 * (20.2 + f)) for z, f in perfil]
    obs = [_tubo("argola", np.array(an), mat, 40)]
    q = FORMAS[forma]["esporao"]
    if q:
        cc = np.array(q, float)
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cc, axis=0), axis=1))]
        k = np.unique(np.r_[np.linspace(0, t[-1], 90), t[-1] - 25 * np.linspace(0, 1, 20) ** 2])
        p = CubicSpline(t, cc)(k)
        f = k / t[-1]
        larg = 50 * (1 - f) ** .92 * (1 - .10 * np.sin(np.pi * f)) + .4
        baixo = np.stack([p[:, 0] + 14 * np.sin(np.pi * f), p[:, 1] - larg], 1)
        baixo[-1] = p[-1]
        meia = np.interp(k, [0, t[-1] * .7, t[-1]], [6.5, 4.5, .4])
        an = []
        for y, m in ((0, .16), (.22, .92), (.36, 1), (.55, .72), (1, .05), (1, -.05), (.55, -.72), (.36, -1), (.22, -.92), (0, -.16)):
            r = p + (baixo - p) * y
            an.append(_p(r[:, 0], r[:, 1], m * meia))
        obs.append(_tubo("esporao", np.stack(an, 1), mat_esporao, 24))
    return obs


def corda(forma, mat):
    """Seis voltas de corda de três fios, torcidos de verdade, e a ponta solta."""
    topo = 2070 - FORMAS[forma]["argola"] - 4
    a = np.linspace(0, 12 * math.pi, 900)
    c, s = np.cos(a + .4), np.sin(a + .4)
    voltas = _p(np.where(c > 0, 22 + 8 * abs(c) ** 1.5, 22) * c, topo - 38 + 38 * a / a[-1], 22 * s)
    solta = CubicSpline(np.linspace(0, 1, 5), _p(*np.array([(26, topo - 37, 9), (28, topo - 45, 14), (25, topo - 62, 18), (24, topo - 82, 17), (25, topo - 98, 18)]).T))(np.linspace(0, 1, 160))
    obs = []
    for p, r in ((voltas, 3.3), (solta, 3.0)):
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))] * 1000
        t = np.gradient(p, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        e = np.cross(t, W if p is solta else [0, 0, 1.0])
        e /= np.linalg.norm(e, axis=1, keepdims=True)
        b = np.cross(t, e)
        q = np.arange(24) * 2 * math.pi / 24
        raio = r * (1 + .20 * (abs(np.cos(1.5 * (q[None] - 2 * math.pi * d[:, None] / 26))) - .6))
        an = p[:, None] + (e[:, None] * np.cos(q)[None, :, None] + b[:, None] * np.sin(q)[None, :, None]) * raio[..., None] / 1000
        obs.append(_tubo("corda", an, mat))
    return obs


# ==========================================================================
# Pintura da chapa, em mm: x ao longo, y das costas para o fio
# ==========================================================================
def pintar(forma, n):
    q, c = FORMAS[forma], COR[n]
    _, _, xs, ws = linhas(forma)
    Lx, Ly = xs[-1], 200.0
    x, y = np.meshgrid((np.arange(int(Lx * PX)) + .5) / PX, (np.arange(int(Ly * PX)) + .5) / PX)
    forma_im = x.shape
    x, y = x.ravel(), y.ravel()
    w = np.interp(x, xs, ws)
    pos = np.stack([x, y, 0 * x], 1).astype(np.float32) / 1000
    m1, m2, m3 = T.ruido3(pos, .060, 1401, 3), T.ruido3(pos, .013, 1402, 3), T.ruido3(pos, .0028, 1403, 2)
    risco = T.ruido3(np.stack([(x + .55 * y) / 1000, (y - .55 * x) * 3e-5, 0 * x], 1).astype(np.float32), .0011, 1405, 2)
    longo = T.ruido3(np.stack([x / 40000, y / 1000, 0 * x], 1).astype(np.float32), .0016, 1406, 3)
    f = np.minimum(q["gume"], .42 * w)
    fio = sd(-.7, .7, y - (w - f) + 1.6 * (m2 - .5))
    nv = q["nervo"][0] * .8
    h = np.maximum(w - f - nv - 4, 6)                                        # do nervo ao gume
    e = dict(cor=np.zeros((len(x), 3), np.float32), rug=np.zeros(len(x)), met=np.ones(len(x)), alto=np.zeros(len(x)), luz=np.zeros(len(x)))

    def por(k, hexa, rug, met=1.0, forte=.2, alto=None):
        k = np.clip(np.broadcast_to(k, x.shape), 0, 1)
        cor = L(hexa)[None] * (1 + forte * (1.1 * (m1 - .5) + .8 * (m2 - .5) + .5 * (m3 - .5)))[:, None]
        e["cor"] = e["cor"] * (1 - k[:, None]) + np.clip(cor, 0, 1) * k[:, None]
        e["rug"] = e["rug"] * (1 - k) + k * np.clip(rug + .16 * (m2 - .5) + .10 * (longo - .5), .08, 1)
        e["met"] = e["met"] * (1 - k) + k * met
        if alto is not None:
            e["alto"] = e["alto"] * (1 - k) + k * alto

    por(1, c["ferro"], c["rug"], forte={1: .7, 2: .55}.get(n, .22))
    por(.85 * sd(nv + 26, nv + 2, y + 12 * (m1 - .5)), c["dorso"], min(c["rug"] + .12, .7))
    if n in (1, 2):                                                          # martelo da forja
        d1, d2, cel = T.voronoi3(np.stack([x / 1000, y / 1400, 0 * x], 1).astype(np.float32) + .0015 * (m3[:, None] - .5), .015, 1404)
        e["alto"] += .32 * np.clip(d1 / .6, 0, 1)
        e["cor"] *= (.86 + .28 * cel)[:, None]
    if n == 1:
        pic = sd(.53, .70, .45 * m1 + .35 * m2 + .20 * m3 + .10 * sd(60, 10, y))
        por(.75 * pic, "#6B4630", .82, .25, forte=1.0)
        e["alto"] -= .22 * pic * m3
    if n == 2:                                                               # carepa que descasca; três rebites na raiz
        por(.6 * sd(.54, .60, .6 * m1 + .4 * m2), "#23262B", .66)
        for a, b in (((62, 34), (62, 76), (104, 40)) if forma == "B" else ((60, 30), (60, 58), (96, 34))):
            r = np.hypot(x - a, y - b)
            por(sd(9.2, 7.6, r), "#141517", .7)
            por(sd(7.2, 6.6, r), "#A4A9AF", .34, alto=1.6 * np.sqrt(np.clip(1 - (r / 7.6) ** 2, 0, 1)))
    if n == 3:                                                               # um sulco cinza, a seguir a curva
        g, meio = {"A": 3.5, "B": 4.5}[forma], nv + 4 + h * .5
        k = NB.faixa(y, meio - g, meio + g) * sd(46, 56, x) * sd(Lx - 190, Lx - 215, x)
        por(k, "#6A727D", .36, forte=.1, alto=-.8)
    if n == 4:                                                               # trepadeira de ouro entre o nervo e o gume
        campo = 66.0
        v = (y - nv - 4) / h * campo
        k = NB.trepadeira(x, np.clip(v, -9, campo + 9), campo, None, 12, passo=27.0) * sd(24, 34, x) * sd(Lx - 130, Lx - 155, x)
        por(k, "#D2A24C", .26, forte=.12, alto=.7)
        por(NB.faixa(y, w - f - 5, w - f - 2.2) * sd(24, 34, x), "#D2A24C", .26, forte=.1, alto=.5)
    if n in G.LUZ:
        cor = G.LUZ[n][0]
        fim = float(xs[np.flatnonzero(ws >= q["ate"])[-1]])
        topo = nv + 5
        d = NB.escrita(x, topo + q["letra"] - y, 1300.0, 31, q["letra"])
        dentro = sd(24, 30, x) * sd(fim, fim - 4, x)
        if n == 5:
            por(NB.faixa(y, nv - 6, topo + q["letra"] + 4) * sd(12, 16, x) * sd(fim + 12, fim + 8, x), "#12363A", .22, 0, forte=.3)
            por(NB.faixa(y, topo + q["letra"] + 4, topo + q["letra"] + 7) * sd(12, 16, x) * sd(fim + 12, fim + 8, x), "#FBFDFF", .2, alto=.5)
        else:                                                                # três rachas pintadas, do nervo ao fio
            r = np.full(len(x), 99.0)
            for a, b, o in ((210, .45, 0), (450, -.35, 2), (690, .30, 4)):
                r = np.minimum(r, abs(x - a - b * (y - 40) - 6 * np.sin(y / 9 + o) - 2.5 * np.sin(y / 3.1)) - 4.6 * sd(w, w * .35, y))
            por(sd(1.6, 0, r) * sd(nv + 2, nv + 8, y), "#050407", .8, 0, alto=-.8)
            por(sd(-.5, -1.4, r) * sd(nv + 4, nv + 12, y), "#8E4BF0", .5, 0)
        por(.75 * sd(4.5, .5, d) * dentro, {5: "#0F7F66", 6: "#3A1C66"}[n], .4, 0)
        por(sd(.5, -.5, d) * dentro, cor, .4, 0, alto=-.4)
        e["luz"] = sd(.5, -.5, d) * dentro
    por(fio, c["fio"], {1: .34, 3: .20, 5: .20}.get(n, .26), .72, forte=.12, alto=0)
    e["cor"] *= (1 - .20 * fio * sd(1, 0, (y - (w - f)) / f))[:, None]          # o bisel clareia até ao gume
    e["alto"] += .05 * (risco - .5) * fio + .05 * (longo - .5) * (1 - fio)
    e["cor"] *= (1 - .5 * np.exp(-np.maximum(y - nv, 0) / 5))[:, None]       # sombra na raiz do nervo
    e["cor"] *= (1 - .45 * np.exp(-(abs(y - (w - f)) / 1.1) ** 1.5) * (.4 + m2))[:, None]
    return {k: v.reshape(*forma_im, *v.shape[1:]).astype(np.float32) for k, v in e.items()}


# ==========================================================================
# Materiais
# ==========================================================================
def _mat(nome):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def no(tipo, entradas=None, **p):
        x = nt.nodes.new(tipo)
        for k, v in p.items():
            setattr(x, k, v)
        for k, v in (entradas or {}).items():
            if isinstance(v, bpy.types.NodeSocket):
                nt.links.new(v, x.inputs[k])
            else:
                x.inputs[k].default_value = v
        return x
    return m, b, no, nt


def _rgba(h, k=1.0):
    return (*np.clip(L(h) * k, 0, 1).tolist(), 1)


def _imagem(nome, a, dados):
    a = a if a.ndim == 3 else a[..., None].repeat(3, 2)
    im = bpy.data.images.new(nome, a.shape[1], a.shape[0], float_buffer=True, is_data=dados)
    im.pixels.foreach_set(np.dstack([a, np.ones(a.shape[:2], np.float32)]).astype(np.float32).ravel())
    im.pack()
    return im


def mat_chapa(forma, n):
    e = pintar(forma, n)
    m, b, no, nt = _mat(f"chapa_{forma}{n}")
    tx = {k: no("ShaderNodeTexImage", image=_imagem(f"{k}_{forma}{n}", v, True), extension="EXTEND") for k, v in e.items() if k != "luz" or n in G.LUZ}
    nt.links.new(tx["cor"].outputs[0], b.inputs["Base Color"])
    nt.links.new(tx["rug"].outputs[0], b.inputs["Roughness"])
    nt.links.new(tx["met"].outputs[0], b.inputs["Metallic"])
    bp = no("ShaderNodeBump", {"Height": tx["alto"].outputs[0], "Strength": .8, "Distance": .001})
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    if n in G.LUZ:
        cor, f = G.LUZ[n]                                                    # metade da força do jogo: aqui não há curva de tom, e a cor queimava
        b.inputs["Emission Color"].default_value = _rgba(cor)
        mx = no("ShaderNodeMath", {0: tx["luz"].outputs[0], 1: .5 * f}, operation="MULTIPLY")
        nt.links.new(mx.outputs[0], b.inputs["Emission Strength"])
    return m


def mat_metal(nome, hexa, rug, quina, sujo=.35, mancha=.65, relevo=.35):
    """Metal de forja: gasto claro na quina, sujo na cova, brilho manchado."""
    m, b, no, nt = _mat(nome)
    co = no("ShaderNodeTexCoord").outputs["Object"]
    r1 = no("ShaderNodeTexNoise", {"Vector": co, "Scale": 70, "Detail": 6})
    r2 = no("ShaderNodeTexNoise", {"Vector": co, "Scale": 420, "Detail": 3})
    mancha = no("ShaderNodeMapRange", {"Value": r1.outputs[0], "From Min": 1 - mancha, "From Max": mancha})
    base = no("ShaderNodeMixRGB", {"Fac": mancha.outputs[0], "Color1": _rgba(hexa, 1 - sujo), "Color2": _rgba(hexa, 1.08)})
    geo = no("ShaderNodeNewGeometry").outputs["Pointiness"]
    q = no("ShaderNodeMapRange", {"Value": geo, "From Min": .515, "From Max": .56})
    cv = no("ShaderNodeMapRange", {"Value": geo, "From Min": .485, "From Max": .43})
    c1 = no("ShaderNodeMixRGB", {"Fac": q.outputs[0], "Color1": base.outputs[0], "Color2": _rgba(quina)})
    c2 = no("ShaderNodeMixRGB", {"Fac": cv.outputs[0], "Color1": c1.outputs[0], "Color2": _rgba(hexa, .22)})
    nt.links.new(c2.outputs[0], b.inputs["Base Color"])
    rr = no("ShaderNodeMapRange", {"Value": r1.outputs[0], "From Min": .3, "From Max": .7, "To Min": max(rug - .08, .08), "To Max": min(rug + .12, .95)})
    nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = 1
    h = no("ShaderNodeMath", {0: r1.outputs[0], 1: r2.outputs[0]}, operation="ADD")
    nt.links.new(no("ShaderNodeBump", {"Height": h.outputs[0], "Strength": relevo, "Distance": .0008}).outputs[0], b.inputs["Normal"])
    return m


def mat_fibra(nome, hexa, rug, veio, escala, forte=.5, relevo=.0008, fundo=.35):
    """Madeira, couro e corda: veio esticado no comprimento (`veio` < 1), cova escura e lombo gasto."""
    m, b, no, nt = _mat(nome)
    mp = no("ShaderNodeMapping", {"Vector": no("ShaderNodeTexCoord").outputs["Object"], "Scale": (1, 1, veio)}).outputs[0]
    r1 = no("ShaderNodeTexNoise", {"Vector": mp, "Scale": escala, "Detail": 8, "Roughness": .65})
    r2 = no("ShaderNodeTexNoise", {"Vector": no("ShaderNodeTexCoord").outputs["Object"], "Scale": 14, "Detail": 4})
    a = no("ShaderNodeMapRange", {"Value": r1.outputs[0], "From Min": .32, "From Max": .68})
    c0 = no("ShaderNodeMixRGB", {"Fac": a.outputs[0], "Color1": _rgba(hexa, 1.15 - forte), "Color2": _rgba(hexa, 1.15 + forte)})
    t = no("ShaderNodeMapRange", {"Value": r2.outputs[0], "From Min": .3, "From Max": .7, "To Min": .72, "To Max": 1.25})
    c1 = no("ShaderNodeMixRGB", {"Fac": 1, "Color1": c0.outputs[0], "Color2": t.outputs[0]}, blend_type="MULTIPLY")
    geo = no("ShaderNodeNewGeometry").outputs["Pointiness"]
    cv = no("ShaderNodeMapRange", {"Value": geo, "From Min": .497, "From Max": .43})
    c2 = no("ShaderNodeMixRGB", {"Fac": cv.outputs[0], "Color1": c1.outputs[0], "Color2": _rgba(hexa, fundo)})
    q = no("ShaderNodeMapRange", {"Value": geo, "From Min": .51, "From Max": .57, "To Max": .6})
    c3 = no("ShaderNodeMixRGB", {"Fac": q.outputs[0], "Color1": c2.outputs[0], "Color2": _rgba(hexa, 2.4)})
    nt.links.new(c3.outputs[0], b.inputs["Base Color"])
    rr = no("ShaderNodeMapRange", {"Value": a.outputs[0], "To Min": min(rug + .1, 1), "To Max": rug - .08})
    nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = .35
    nt.links.new(no("ShaderNodeBump", {"Height": r1.outputs[0], "Strength": .6, "Distance": relevo}).outputs[0], b.inputs["Normal"])
    return m


def foice(forma, n, sino=True):
    """A foice inteira no referencial da pega, com as cores do nível `n`: lista de objetos."""
    c = COR[n]
    m = dict(madeira=mat_fibra("madeira", c["madeira"], .70, .05, 260, .6, .0011),
             couro_cru=mat_fibra("couro", c["couro"], .62, 1, 320, .3, .0006),
             corda=mat_fibra("corda", c["corda"], .88, .5, 900, .35, .0005, .25),
             ferro_velho=mat_metal("nervo", c["nervo"], c["nervo_rug"], c.get("nervo_quina", c["quina"]), *((.35, .65) if n < 3 else (.14, .8, .10))),
             bronze=mat_metal("ferragem", c["anel"], {1: .52, 2: .42}.get(n, .28), c["quina"]))
    mm = dict(m, cinza_mortalha__couro=m["couro_cru"], ferro=m["ferro_velho"])
    obs = [cabo(m["madeira"]), *CJ.pega(mm), *G._manipulos(m), *CJ.gancho(dict(mm, ferro=m["bronze"])), *argola(forma, m["bronze"], m["ferro_velho"]), *corda(forma, m["corda"]),
           nervo(forma, m["ferro_velho"]), lamina(forma, mat_chapa(forma, n))]
    if sino:
        obs += ARMA._sino(mm, "bronze")
    for o in obs:
        if o.name not in bpy.context.scene.collection.all_objects:
            bpy.context.scene.collection.objects.link(o)
    return obs


# ==========================================================================
# Cena
# ==========================================================================
def cena(a, fundo=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = a.amostras
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 5
    s.render.threads_mode = "FIXED"
    s.render.threads = 3
    s.render.film_transparent = fundo is None
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.color_mode = "RGBA"
    s.world = bpy.data.worlds.new("mundo")
    s.world.use_nodes = True
    return s


def _luz(nome, de, para, forca, tam, cor=(1, 1, 1)):
    d = bpy.data.lights.new(nome, "AREA")
    d.energy, d.shape, d.size, d.size_y, d.color = forca, "RECTANGLE", tam[0], tam[1], cor
    o = bpy.data.objects.new(nome, d)
    o.location = de
    o.rotation_euler = (Vector(para) - Vector(de)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def _ceu(degraus):
    """Céu de estúdio em faixas, de baixo (0) para cima (1): é o que o metal reflete. O salto no horizonte separa o bisel da face."""
    nt = bpy.context.scene.world.node_tree
    bg = nt.nodes["Background"]
    co = nt.nodes.new("ShaderNodeTexCoord")
    se = nt.nodes.new("ShaderNodeSeparateXYZ")
    ra = nt.nodes.new("ShaderNodeValToRGB")
    mp = nt.nodes.new("ShaderNodeMapRange")
    mp.inputs["From Min"].default_value = -1
    nt.links.new(co.outputs["Generated"], se.inputs[0])
    nt.links.new(se.outputs[2], mp.inputs[0])
    nt.links.new(mp.outputs[0], ra.inputs[0])
    nt.links.new(ra.outputs[0], bg.inputs[0])
    e = ra.color_ramp.elements
    for (pos, c), i in zip(degraus, range(len(degraus))):
        q = e[i] if i < 2 else e.new(pos)
        q.position, q.color = pos, (*c, 1)


def _camera(de, para, escala=None, fov=None):
    d = bpy.data.cameras.new("cam")
    if escala:
        d.type, d.ortho_scale = "ORTHO", escala
    else:
        d.sensor_fit, d.angle_y = "VERTICAL", fov
        d.sensor_fit = "VERTICAL"
        d.angle_y = fov
    d.clip_end = 200
    o = bpy.data.objects.new("cam", d)
    o.location = de
    o.rotation_euler = (Vector(para) - Vector(de)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o


def _render(a, nome, larg, alt, fator=1.0):
    r = bpy.context.scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = round(larg * fator), round(alt * fator), 100
    r.filepath = str(a.trab / f"{nome}.png")
    bpy.ops.render.render(write_still=True)
    print("[foice]", nome, flush=True)


CEU = ((0, (.004, .005, .008)), (1, (.16, .18, .22)), (.42, (.02, .022, .03)), (.50, (.07, .08, .10)), (.60, (.38, .40, .44)), (.74, (.07, .08, .10)))


def _estudio(alvo, giro):
    """Luz da mesa: uma tira grande que corre pela chapa, um recorte frio por trás e um quente por baixo."""
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    R = Matrix.Rotation(giro, 3, "Z")
    F, D, C = R @ Vector(-W), R @ Vector(U), Vector((0, 0, 1))              # para a câmera, direita, cima
    N = Vector(-W)
    E = (2 * N.dot(F) * N - F).normalized()                                  # para onde a chapa olha: é aí que ficam os painéis
    X = C.cross(E).normalized()
    p = Vector(alvo)
    _luz("painel", p + E * 2.6 + X * .25 + C * .35, p + X * .25 + C * .35, 2.6, (2.4, 2.0), (.86, .92, 1))
    o = _luz("risca", p + E * 2.2 - X * .02, p - X * .02, 3.4, (.16, 2.2), (1, .98, .95))
    o.rotation_euler.rotate_axis("Z", math.radians(-24))                     # a risca de luz atravessa a lâmina enviesada
    _luz("tira", p + F * 2.0 - D * 1.7 + C * 1.7, p, 21, (.5, 2.2), (1, .96, .90))
    _luz("recorte", p - F * 1.6 + D * 1.0 + C * 1.6, p, 90, (1.6, .5), (.72, .84, 1))
    _luz("recorte2", p - F * 1.4 - D * 1.5 - C * .2, p, 45, (.4, 2.4), (1, .82, .62))
    return F, D, C


def ver_formas(a):
    for forma in a.formas:
        cena(a)
        _ceu(CEU)
        foice(forma, 3)
        giro = math.radians(-14)
        alvo = _p(330, 1245)
        F, D, C = _estudio(_p(380, 2200), giro)
        for z in (500, 1300):                                                # o cabo é comprido: mais luz ao longo dele
            _luz("cabo", Vector(_p(0, z)) + F * 1.8 - D * 1.2 + C * .5, _p(0, z), 34, (.5, 1.3), (1, .95, .88))
        _camera(Vector(alvo) + F * 6, alvo, escala=2.60)
        _render(a, f"inteira_{forma}", 1000, 1900, a.escala)
        alvo = _p({"A": 125, "B": 66}[forma], {"A": 2156, "B": 2164}[forma])
        _estudio(_p(150, 2180), math.radians(-24))
        g2 = math.radians(-24)
        F = Matrix.Rotation(g2, 3, "Z") @ Vector(-W)
        _camera(Vector(alvo) + (F + Vector((0, 0, -.10))).normalized() * 3, alvo, escala=.62)
        _render(a, f"perto_{forma}", 620, 760, a.escala)


def vestir(kit):
    """Corpo leve, parado, com as peças da linha base do nível `kit`; devolve a armadura e as malhas."""
    pasta = VEN / "kits" / "glb_leve"
    arm, malhas = None, []
    for arq in ["corpo"] + [f"{e}_t{kit}" for e in ("cabeca", "peito", "bracos", "pernas", "pes")]:
        antes = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(pasta / f"{arq}.glb"))
        novos = set(bpy.data.objects) - antes
        este = next(o for o in novos if o.type == "ARMATURE")
        for o in novos:
            if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers):
                next(m for m in o.modifiers if m.type == "ARMATURE").object = arm or este
                malhas.append(o)
            elif o.type == "MESH":
                bpy.data.objects.remove(o)
        arm = arm or este
        if este is not arm:
            este.hide_render = True
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)
    ac = bpy.data.actions["idle-loop"]
    arm.animation_data.action = ac
    if ac.slots:
        arm.animation_data.action_slot = ac.slots[0]
    bpy.context.scene.frame_set(int(ac.frame_range[0]))
    bpy.context.view_layer.update()
    return arm, malhas


def na_mao(arm, obs):
    pb = arm.pose.bones["mixamorig:RightHand"]
    M = arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ arm.matrix_world.inverted() @ NA_MAO
    for o in obs:
        o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update()
    return M


def medir(forma, obs, malhas):
    """Parado: a que distância a lâmina passa de cada peça do corpo e do chão (mm)."""
    from scipy.spatial import cKDTree
    dg = bpy.context.evaluated_depsgraph_get()
    pts = np.concatenate([[tuple(o.matrix_world @ v.co) for v in o.data.vertices] for o in obs if o.name.split(".")[0] in ("lamina", "nervo", "esporao")])
    for o in malhas:
        e = o.evaluated_get(dg)
        q = np.array([tuple(e.matrix_world @ v.co) for v in e.data.vertices])
        print(f"[foice] {forma} lâmina a {cKDTree(q).query(pts)[0].min() * 1000:.0f} mm de {o.name}; topo da peça {q[:, 2].max() * 1000:.0f}")
    print(f"[foice] {forma} ponto mais baixo da lâmina: {pts[:, 2].min() * 1000:.0f} mm do chão; topo {pts[:, 2].max() * 1000:.0f}")


def ver_corpo(a):
    for forma in a.formas:
        s = cena(a, "chão")
        arm, malhas = vestir(a.kit)
        obs = foice(forma, 3)
        na_mao(arm, obs)
        medir(forma, obs, malhas)
        if a.so == "medir":
            continue
        _ceu(((0, (.05, .05, .055)), (1, (.34, .37, .43))))
        m, b, no, nt = _mat("chao")
        b.inputs["Base Color"].default_value = (.030, .031, .035, 1)
        b.inputs["Roughness"].default_value = .95
        b.inputs["Specular IOR Level"].default_value = .1
        lp = no("ShaderNodeLightPath").outputs["Is Glossy Ray"]              # de cima, a chapa em pé só reflete o chão: aqui ele lhe dá um cinza
        b.inputs["Emission Color"].default_value = (.80, .88, 1, 1)
        nt.links.new(no("ShaderNodeMath", {0: lp, 1: .20}, operation="MULTIPLY").outputs[0], b.inputs["Emission Strength"])
        _objeto("chao", np.array([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], float), [(0, 1, 2, 3)], m)
        for vista, az in (("frente", 0), ("costas", 180)):
            R = Matrix.Rotation(math.radians(az), 3, "Z")
            luzes = [_luz("chave", R @ Vector((-3.2, -3.0, 5.2)), (0, 0, 1.3), 330, (1.6, 1.6), (1, .95, .87)),
                     _luz("frio", R @ Vector((3.4, 2.6, 3.6)), (0, 0, 1.4), 260, (1.2, 2.4), (.70, .82, 1)),
                     _luz("lamina", R @ Vector((1.5, -4.5, 4.0)), (0, 0, 1.9), 120, (2.5, 1.0), (.92, .96, 1))]
            peito, el = Vector((0, 0, .9)), math.radians(42)
            dirc = R @ Vector((0, -math.cos(el), math.sin(el)))
            meio = Vector((0, 0, 1.25))
            alt_m = 2.86                                                     # o que cabe na altura da vinheta, a 14 m
            cam = _camera(peito + dirc * 14, peito, fov=2 * math.atan(alt_m / 2 / 14))
            cam.data.shift_y = a.sobe
            _render(a, f"mao_{forma}_{vista}", 500, 640, a.escala)
            # tamanho do jogo: 32 graus de campo para 720 pontos de alto, sem ampliar
            px = 260
            cam.data.angle_y = 2 * math.atan(math.tan(math.radians(16)) * px / 720)
            cam.data.shift_y = a.sobe
            _render(a, f"jogo_{forma}_{vista}", px * 500 / 640 // 2 * 2, px)
            bpy.data.objects.remove(cam)
            for o in luzes:
                bpy.data.objects.remove(o)


def ver_niveis(a):
    for n in a.niveis:
        cena(a)
        _ceu(CEU)
        foice("B", n, sino=False)
        giro = math.radians(-14)
        alvo = _p(330, 2228)
        F, D, C = _estudio(_p(380, 2250), giro)
        _camera(Vector(alvo) + F * 6, alvo, escala=1.14)
        _render(a, f"nivel_{n}", 980, 640, a.escala)


# ==========================================================================
# Prancha
# ==========================================================================
def _letra(tam, forte=True):
    from PIL import ImageFont
    return ImageFont.truetype("LiberationSans-Bold.ttf" if forte else "LiberationSans-Regular.ttf", tam)


CLARO, CINZA, LINHA = (238, 236, 230), (176, 178, 184), (62, 65, 73)


def _fundo(larg, alt):
    from PIL import Image
    y, x = np.mgrid[0:alt, 0:larg].astype(np.float32)
    k = np.exp(-(((x - larg / 2) / (larg * .62)) ** 2 + ((y - alt * .34) / (alt * .55)) ** 2))
    a = np.array([17, 18, 21])[None, None] + k[..., None] * np.array([21, 22, 26])[None, None]
    a = a + np.random.default_rng(1).normal(0, .7, (alt, larg, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def _abre(a, nome, larg, alt, brilho=0):
    from PIL import Image, ImageFilter
    im = Image.open(a.trab / f"{nome}.png").convert("RGBA").resize((int(larg), int(alt)), Image.LANCZOS)
    if brilho:                                                               # halo curto em volta do que acende
        v = np.asarray(im).astype(np.float32) / 255
        r, g, b = v[..., 0], v[..., 1], v[..., 2]
        k = np.clip((v[..., :3].max(-1) - v[..., :3].min(-1) - .42) / .3, 0, 1) * (v[..., :3].max(-1) > .8)
        h = Image.fromarray((np.clip(v[..., :3] * k[..., None], 0, 1) * 255).astype(np.uint8))
        h = np.asarray(h.filter(ImageFilter.GaussianBlur(7))).astype(np.float32) / 255 * .7 + np.asarray(h.filter(ImageFilter.GaussianBlur(26))).astype(np.float32) / 255 * .8
        im.info["halo"] = h * brilho
    return im


def _cola(tela, im, x, y):
    from PIL import Image
    tela.paste(im, (int(x), int(y)), im)
    h = im.info.get("halo")
    if h is not None:
        cx = (int(x), int(y), int(x) + im.width, int(y) + im.height)
        b = np.asarray(tela.crop(cx)).astype(np.float32) / 255
        tela.paste(Image.fromarray((np.clip(1 - (1 - b) * (1 - np.clip(h, 0, 1)), 0, 1) * 255).astype(np.uint8)), cx[:2])


def prancha_formas(a):
    from PIL import ImageDraw
    ALT = 3320
    t = _fundo(2000, ALT)
    d = ImageDraw.Draw(t)
    for i, (forma, nome, jeito) in enumerate((("A", "A. Foice de ceifeiro", "fina e elegante"), ("B", "B. Foice de guerra", "larga e pesada"))):
        x = i * 1000
        _cola(t, _abre(a, f"inteira_{forma}", 1000, 1900), x, 206)
        d.text((x + 500, 40), nome, CLARO, _letra(80), anchor="ma")
        d.text((x + 500, 134), jeito, CINZA, _letra(62, False), anchor="ma")
        X, Y = x + 340, 1190
        _cola(t, _abre(a, f"perto_{forma}", 620, 760), X, Y)
        d.rounded_rectangle((X, Y, X + 620, Y + 760), 14, outline=LINHA, width=3)
        d.text((X + 310, Y + 772), "O encaixe, de perto", CINZA, _letra(46, False), anchor="ma")
        for j, (v, leg) in enumerate((("frente", "de frente"), ("costas", "de costas"))):
            im = _abre(a, f"mao_{forma}_{v}", 484, 620)
            _cola(t, im, x + 10 + j * 494, 2200)
            d.text((x + 252 + j * 494, 2828), leg, CLARO, _letra(50, False), anchor="ma")
            im = _abre(a, f"jogo_{forma}_{v}", 202, 260)
            _cola(t, im, x + 285 + j * 222, 3020)
        d.text((x + 215, 3150), forma, CLARO, _letra(80), anchor="mm")
        d.text((x + 500, 2124), f"{forma} na mão do Venâncio", CLARO, _letra(54), anchor="ma")
    d.text((1000, 2936), "No tamanho do jogo", CLARO, _letra(54), anchor="ma")
    d.line((1000, 40, 1000, 2900), LINHA, 3)
    t.save(AQUI / "foice_1_formas.png", optimize=True)


def prancha_niveis(a):
    from PIL import ImageDraw
    cel = 790
    t = _fundo(2000, 60 + 3 * cel)
    d = ImageDraw.Draw(t)
    for n, nome in NIVEIS.items():
        i, j = (n - 1) % 2, (n - 1) // 2
        x, y = i * 1000, 40 + j * cel
        _cola(t, _abre(a, f"nivel_{n}", 980, 640, brilho=1 if n in G.LUZ else 0), x + 10, y)
        d.text((x + 500, y + 650), f"{n}. {nome}", CLARO, _letra(76), anchor="ma")
    for j in (1, 2):
        d.line((40, 22 + j * cel, 1960, 22 + j * cel), LINHA, 3)
    d.line((1000, 40, 1000, 20 + 3 * cel), LINHA, 3)
    t.save(AQUI / "foice_2_niveis.png", optimize=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--trab", type=pathlib.Path, required=True)
    ap.add_argument("--so", default="", help="só uma parte: inteira, corpo, niveis, medir ou montar")
    ap.add_argument("--formas", default="AB")
    ap.add_argument("--niveis", type=lambda s: [int(x) for x in s], default=[1, 2, 3, 4, 5, 6])
    ap.add_argument("--kit", type=int, default=3)
    ap.add_argument("--sobe", type=float, default=.16)
    ap.add_argument("--amostras", type=int, default=96)
    ap.add_argument("--escala", type=float, default=1.0)
    a_ = ap.parse_args()
    a_.trab = a_.trab.resolve()
    a_.trab.mkdir(parents=True, exist_ok=True)
    if a_.so in ("", "inteira"):
        ver_formas(a_)
    if a_.so in ("", "corpo", "medir"):
        ver_corpo(a_)
    if a_.so in ("", "niveis"):
        ver_niveis(a_)
    if a_.so in ("", "montar"):
        prancha_formas(a_)
        prancha_niveis(a_)
