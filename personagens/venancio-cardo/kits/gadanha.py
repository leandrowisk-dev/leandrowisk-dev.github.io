"""Foice "de guerra" (design-armas-novas.md, secção 1): uma malha para os seis níveis. Os ficheiros continuam `arma_gadanha`.

  python3 kits/gadanha.py --base <base.blend> --campos <pasta>          kits/glb/arma_gadanha_t1.glb, pintada
  python3 kits/gadanha.py --leve --campos <pasta> --receitas <pasta>    kits/glb_leve/arma_gadanha_t1.glb e niveis/arma_gadanha_*

Mesmo contrato do arma.py e do arma_b.py: metros no referencial da pega, +Z = ponta; "sino" vai no osso `sec_campainha_1`, o resto na mão.
Desenho em mm: z a partir da ponteira, -y = frente, +x = lado do corpo; a lâmina fica no plano (u, z) do báculo, a 55 graus da frente
para a esquerda dele, que é para onde a `scythe_spin` a leva deitada. O contorno é o da prancha aprovada, conceitos/foice.py, forma B.
"""
import argparse
import contextlib
import functools
import json
import math
import pathlib
import sys
import types

AQUI = pathlib.Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent, AQUI.parents[2] / "estudio"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np  # noqa: E402

import cajado as CJ  # noqa: E402

NOME = "arma_gadanha_t1"
_m, _marca = CJ._m, CJ._marca
LAMINA, NERVO, ARGOLA = 90, 91, 92                               # códigos da pintura (caj_v)
TOPO = 2130.0
EIXO = ((0, 0, 0, 43),) + CJ.EIXO_HASTE + ((1850, 0, 0, 38.5), (2010, 0, 0, 37.5), (2130, 0, 0, 36))
# ---- a lâmina: costas e fio em pares (u, z), por isso as duas linhas nunca se cruzam
COSTAS = ((27, 2092), (60, 2212), (132, 2328), (245, 2424), (385, 2476), (525, 2482), (650, 2444), (748, 2370), (806, 2286), (830, 2215))
GUME = ((134, 2030), (187, 2130), (246, 2224), (315, 2303), (409, 2358), (513, 2384), (615, 2376), (712, 2335), (785, 2275), (830, 2215))
ESPIGAO = ((23, 2004), (23, 2030), (23.5, 2056), (24.5, 2078))
ESPORAO = ((-12, 2096), (-62, 2117), (-120, 2107), (-172, 2064))
GROSSO, FIO, BICO = 4.6, 34.0, 13.0                                         # chapa; largura do gume amolado; quanto o calcanhar é cavado
NERVO_ALTO, NERVO_LARGO = 18.0, 12.0
CAVA = 4.0                                                                  # a chapa é um prato raso: a luz corre pela face
GUME_FOSCO = .50                                                            # o gume só é metal em parte: acha a luz mesmo sem nada para refletir
CHAPA_METAL = .35                                                           # e a chapa, o nervo e o esporão também: no jogo não há mapa de ambiente


@functools.lru_cache(None)
def linhas(n=1200):
    """Costas e fio (u, z), mm ao longo da chapa (medidos 34 abaixo das costas) e largura."""
    from scipy.interpolate import CubicSpline
    a, b = np.array(COSTAS, float), np.array(GUME, float)
    m = (a + b) / 2
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))]
    k = np.linspace(0, 1, n)
    k = np.unique(np.r_[k, 1 - .06 * np.linspace(0, 1, 40) ** 2]) * t[-1]
    ca, cb = CubicSpline(t, a)(k), CubicSpline(t, b)(k)
    w = np.linalg.norm(cb - ca, axis=1)
    x = ca + (cb - ca) * np.clip(34 / np.maximum(w, 34), 0, 1)[:, None]
    return ca, cb, np.r_[0, np.cumsum(np.linalg.norm(np.diff(x, axis=0), axis=1))], w


def em(q):
    """Na estação `q` (mm ao longo): costas, fio, largura, largura do gume, meia grossura e o rumo da lâmina."""
    ca, cb, x, w = linhas()
    g = np.gradient((ca + cb) / 2, x, axis=0)
    a, b, g = (np.stack([np.interp(q, x, v[:, i]) for i in (0, 1)], -1) for v in (ca, cb, g))
    w = np.interp(q, x, w)
    return a, b, w, np.minimum(FIO, .42 * w), GROSSO / 2 * np.minimum(1, .30 + w / 80), g / np.linalg.norm(g, axis=-1, keepdims=True)


def comprimento():
    return float(linhas()[2][-1])


def na_chapa(q, y, lado):
    """Ponto (u, z, v) da chapa a `y` mm das costas, na face `lado` (+1, -1 ou 0 no fio)."""
    a, b, w, f, meia, g = em(q)
    v = np.clip(y / max(w, 1e-6), 0, 1)
    face = min(y / max(w - f, 1e-6), 1)
    h = meia * (1 - .30 * math.sin(math.pi * face)) if face < 1 else meia * (w - y) / max(f, 1e-6) + .12
    p = a + (b - a) * v + g * BICO * math.sin(math.pi * v) * max(0, 1 - q / 60) ** 2
    return (*p, lado * h + CAVA * math.sin(math.pi * v) * min(1, w / 100) * min(1, q / 130))


@functools.lru_cache(None)
def linha_do_nervo():
    """Do pé do espigão à ponta, por mm: linha, para onde fica o fio, altura e meia largura, e o mm da chapa a que corresponde."""
    from scipy.interpolate import PchipInterpolator
    from scipy.ndimage import gaussian_filter1d
    ca, _, x, _ = linhas()
    c = np.vstack([ESPIGAO, ca[x > 4]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    st = np.unique(np.r_[np.arange(0, s[-1], 1.0), s[-1]])
    p = np.stack([PchipInterpolator(s, c[:, i])(st) for i in (0, 1)], 1)
    k = np.clip((170 - st) / 60, 0, 1)[:, None]                              # só a saída do cabo é amaciada
    k = k * k * (3 - 2 * k)
    p = p * (1 - k) + gaussian_filter1d(p, 16, axis=0, mode="nearest") * k
    g = np.gradient(p, st, axis=0)
    g /= np.linalg.norm(g, axis=1, keepdims=True)
    fim = s[-1]
    A = np.interp(st, [0, 80, 150, fim * .6, fim - 60, fim], [8, 9, NERVO_ALTO, NERVO_ALTO * .85, NERVO_ALTO * .42, .5])
    B = np.interp(st, [0, 80, 150, fim * .6, fim - 60, fim], [8.5, 8.5, NERVO_LARGO / 2, NERVO_LARGO * .42, NERVO_LARGO * .24, .3])
    return st, p, np.stack([g[:, 1], -g[:, 0]], 1), A, B, np.interp(st, s[len(ESPIGAO):], x[x > 4]) - np.maximum(s[len(ESPIGAO)] - st, 0)


def anel_do_nervo(i, perfil):
    """O corte do nervo no mm `i`: (u, z, v) por ponto do perfil (a para o fio, b para o lado)."""
    st, p, nn, A, B, _ = linha_do_nervo()
    return np.array([(*(p[i] + nn[i] * a * A[i]), b * B[i]) for a, b in perfil])


def anel_do_esporao(f, perfil):
    """Corte do esporão a `f` (0 na argola, 1 no bico); perfil: (0 em cima a 1 em baixo, lado)."""
    from scipy.interpolate import CubicSpline
    c = np.array(ESPORAO, float)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    p = CubicSpline(t, c)(f * t[-1])
    larg = 50 * (1 - f) ** .92 * (1 - .10 * math.sin(math.pi * f)) + .4
    baixo = np.array([p[0] + 14 * math.sin(math.pi * f), p[1] - larg]) if f < 1 else p
    meia = np.interp(f, [0, .7, 1], [6.5, 4.5, .4])
    return np.array([(*(p + (baixo - p) * y), m * meia) for y, m in perfil])


# ==========================================================================
# Malha
# ==========================================================================
def _loft(aneis):
    """Anéis (n, k, 3) em metros -> sólido fechado com tampas."""
    n, k = aneis.shape[:2]
    F = []
    for i in range(n - 1):
        for j in range(k):
            q = (j + 1) % k
            F += [(i * k + j, i * k + q, (i + 1) * k + q), (i * k + j, (i + 1) * k + q, (i + 1) * k + j)]
    for b, vira in ((0, True), ((n - 1) * k, False)):
        F += [((b, b + j, b + j + 1) if not vira else (b, b + j + 1, b + j)) for j in range(1, k - 1)]
    return aneis.reshape(-1, 3), np.array(F)


def _solido(nome, partes, mat, vivo=34):
    import comum as C
    P = []
    for V_, F in partes:                                                    # faces para fora
        a, b, c = (V_[F[:, i]] - V_.mean(0) for i in range(3))
        P.append((V_, F if (np.cross(a, b) * c).sum() > 0 else F[:, ::-1]))
    return C.solido(nome, P, mat, vivo)


def _uz(p):
    """(u, z, v) em mm -> metros no referencial da pega."""
    return np.array([_m(CJ._uz(u, z, v)) for u, z, v in p])


def _com_campos(ob, codigo, P, C):
    """Põe em cada vértice os campos com que o ponto foi desenhado: c = (mm ao longo, mm abaixo das costas, largura ali) / 1000."""
    from scipy.spatial import cKDTree
    C = np.asarray(C, float)[cKDTree(np.asarray(P).reshape(-1, 3)).query(CJ._coords(ob).astype(float))[1]]
    return _marca(ob, codigo, c=C / 1000, l=np.stack([C[:, 0] / 1000, C[:, 0] / comprimento()], 1))


def _nervo(m):
    """O espigão que sobe junto do cabo e vira o nervo das costas, com a quina viva a meio do lombo: uma peça de forja só."""
    st, _, _, A, _, x = linha_do_nervo()
    fim = int(len(st) - 1)
    i = np.unique(np.round(np.r_[0, 45, 72, 88, 100, 112, 126, 142, np.linspace(160, fim - 70, 29), fim - np.array([50, 33, 18, 8, 0])]).astype(int))
    perfil = [(-.52, 0), (-.14, .82), (.20, 1), (.68, .76), (1, .26), (1, -.26), (.68, -.76), (.20, -1), (-.14, -.82)]
    an = np.array([_uz(anel_do_nervo(k, perfil)) for k in i])
    ob = _solido("nervo", [_loft(an)], m["ferro_velho"], 30)
    return _com_campos(ob, NERVO, an, [(x[k], a * A[k], em(max(x[k], 0))[2]) for k in i for a, _ in perfil])


def _chapa(m):
    """A chapa: 4,6 de grosso, faces um pouco cavadas, gume chanfrado nas duas. O calcanhar é cavado e acaba em bico, em baixo."""
    fim = comprimento()
    q = np.r_[0, 7, 16, 27, 42, 60, np.linspace(85, fim - 75, 36), fim - np.array([54, 35, 19, 7, 0])]
    an, C = [], []
    for x in q:
        w, f = em(x)[2:4]
        ys = [min(3, .3 * (w - f)), .36 * (w - f), .72 * (w - f), w - f, w]
        an.append(_uz([na_chapa(x, y, 1) for y in ys] + [na_chapa(x, y, -1) for y in ys[::-1]]))
        C += [(x, y, w) for y in ys + ys[::-1]]
    an = np.array(an)
    V_, F = _loft(an)
    n, k = an.shape[:2]
    F = F[:(n - 1) * k * 2]                                                 # o calcanhar é cavado: tampa em tiras entre as duas faces, não em leque
    tampa = [f_ for j in range(k // 2 - 1) for a, b, c, d in [(j, j + 1, k - 2 - j, k - 1 - j)] for f_ in ((a, c, b), (a, d, c))]
    ob = _solido("lamina", [(V_, np.vstack([F, tampa]))], m["ferro_velho"], 3.0)
    return _com_campos(ob, LAMINA, an, C)


def _esporao(m):
    f = np.array([0, .12, .25, .38, .51, .64, .76, .87, .95, 1])
    perfil = [(0, .16), (.29, 1), (.55, .72), (1, .05), (1, -.05), (.55, -.72), (.29, -1), (0, -.16)]
    an = np.array([_uz(anel_do_esporao(k, perfil)) for k in f])
    ob = _solido("esporao", [_loft(an)], m["ferro_velho"], 24)
    return _com_campos(ob, NERVO, an, [(180 * k, 40 * y, 50) for k in f for y, _ in perfil])


def _cabo(m):
    """A haste torta da família sem talhos, seguida até 2130; a emenda não se vê porque é o mesmo mapa de raios."""
    import volume as V
    tr = CJ.Tronco(EIXO)
    zd = np.arange(1.0, TOPO + 1, 3.0)
    aneis, CJ.ANEIS = CJ.ANEIS, ()
    try:
        R = CJ.raio_haste(zd, tronco=tr, topo=TOPO)
    finally:
        CJ.ANEIS = aneis
    Z = zd[:, None]
    alto = V.liso(1980, 2010, Z)
    R = R * (1 - alto) + np.minimum(R, tr.d(Z) / 2 + .3) * alto                # debaixo da argola o cabo foi aparado
    R = R - 4.5 * V.liso(230, 60, Z)                                          # pé afinado: a bainha da saia passa a milímetros dele no `hit`
    R = R - 5.0 * V.liso(TOPO - 9, TOPO + 1, Z) ** 2                          # topo boleado
    R = R - (3.6 + 1.2 * np.sin(np.arange(R.shape[1])[None] * 2 * np.pi / R.shape[1] * 3)) * V.liso(13, 0, Z) ** 1.5       # ponta gasta pelo chão
    sob = V.liso(1059, 1064, Z) * V.liso(1251, 1246, Z)
    R = R * (1 - sob) + np.minimum(R, 16.0) * sob
    ob = CJ._casca("haste", tr, zd, R, 2500, m["madeira"], manter=lambda z: (z < 1072) | (z > 1238), angulo_vivo=36)
    _marca(ob, "haste", l=np.zeros((len(ob.data.vertices), 2)))
    n = 14
    a = np.arange(n) * 2 * math.pi / n
    r = R[-1].mean() + .4
    aneis = np.array([[_m((q * math.cos(k), q * math.sin(k), z)) for k in a] for q, z in ((r, TOPO - 1), (r * .82, TOPO + 2.2), (r * .35, TOPO + 3.2))])
    topo = _solido("topo", [_loft(aneis)], m["madeira"], 60)
    r = R[0].mean() + .3
    aneis = np.array([[_m((q * math.cos(k), q * math.sin(k), z)) for k in a] for q, z in ((r, 1.4), (r * .8, .2), (r * .3, 0))])
    pe = _solido("ponta", [_loft(aneis)], m["madeira"], 60)
    return [ob, _eixo(topo, (0, 0, TOPO - 40), (0, 0, TOPO + 4)), _marca(pe, "haste", l=np.zeros((len(pe.data.vertices), 2)))]


def _eixo(ob, a, b, codigo="raiz"):
    """Grava a peça como madeira que corre de `a` a `b` (mm)."""
    p = _m(np.linspace(a, b, 40))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    c, l, _ = CJ._ao_da_linha(CJ._coords(ob).astype(float), p, s, s / s[-1])
    return _marca(ob, codigo, c=c, l=l)


def _manipulos(m):
    """Dois tocos torneados que atravessam o cabo; do outro lado sai a cunha que os aperta."""
    tr, obs = CJ.Tronco(EIXO), []
    d = np.array([-.57, -.82, 0]) / math.hypot(.57, .82)
    e, k = np.array([d[1], -d[0], 0]), np.array([0, 0, 1.0])
    for z, i in ((1010.0, 0), (510.0, 1)):
        o = np.array([float(tr.cx(z)), float(tr.cy(z)), z])
        n = 14
        a = np.arange(n) * 2 * math.pi / n
        perfil = ((10, 11.0), (24, 11.5), (27, 14.5), (32, 14.8), (37, 12.6), (62, 14.0), (88, 13.2), (100, 14.2), (108, 17.0), (117, 17.0), (123, 13.0), (125, 6.0))
        aneis = np.array([[_m(o + d * s + (e * math.cos(q) + k * math.sin(q)) * r + k * (.8 * math.sin(s / 25 + i))) for q in a] for s, r in perfil])
        ob = _solido("manipulo", [_loft(aneis)], m["madeira"], 46)
        obs.append(_eixo(ob, o, o + d * 125))
        q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        aneis = np.array([[_m(o - d * s + e * (x * w) + k * (y * h + 1.5)) for x, y in q] for s, w, h in ((8, 4.5, 9), (24, 4.5, 9.5), (28.5, 3.4, 8.0))])
        obs.append(_eixo(_solido("cunha", [_loft(aneis)], m["madeira"], 30), o, o - d * 30))
    return obs


def _ferragem(m):
    """Argola de bronze, de 44, que aperta o espigão contra o cabo e de onde nasce o esporão, e seis voltas de corda por baixo."""
    import comum as C
    a_, b_ = CJ.U_XY / np.hypot(*CJ.U_XY)
    U, W = np.array([a_, b_, 0]), np.array([-b_, a_, 0])
    n = 22
    t = np.arange(n) * 2 * math.pi / n

    def volta(folga, meio=2.0):
        """Contorno que abraça o cabo (r 18,6) e o espigão (até u 31)."""
        c, s = np.cos(t), np.sin(t)
        ex = 2 / 2.5
        return meio * U[None] * 2 + (np.sign(c) * np.abs(c) ** ex * (25.5 + folga))[:, None] * U + (np.sign(s) * np.abs(s) ** ex * (20.2 + folga))[:, None] * W
    perfil = ((-20.5, .2), (-22.0, 2.6), (-21.0, 5.2), (-16.5, 5.6), (-14.4, 3.4), (14.4, 3.2), (16.5, 5.4), (21.0, 5.0), (22.0, 2.4), (20.5, .2))
    aneis = np.array([_m(volta(f) + np.array([0, 0, 2070 + z])) for z, f in perfil])
    V_, F = _loft(aneis)
    F = F[: (len(perfil) - 1) * n * 2]                                       # sem tampas: por dentro passa o cabo
    argola = _solido("argola", [(V_, F)], m["bronze"], 38)
    co = CJ._coords(argola).astype(float)
    _marca(argola, ARGOLA, c=co, l=np.zeros((len(co), 2)))
    # corda
    q = np.linspace(0, 6 * 2 * math.pi, 6 * 22)
    pts = []
    for a in q:
        c, s = math.cos(a + .4), math.sin(a + .4)
        z = 2009 + 36.5 * a / q[-1]
        rx = 21.8 + (8.0 if c > 0 else 0) * abs(c) ** 1.5
        pts.append(U * (rx * c) + W * (21.8 * s) + np.array([0, 0, z]))
    ponta = [U * 26 + W * 9 + np.array([0, 0, 2011]), U * 25 + W * 14 + np.array([0, 0, 2002]), U * 23 + W * 17 + np.array([0, 0, 1985]), U * 23 + W * 17 + np.array([0, 0, 1968])]
    corda = C.cordas("corda", [C.corda(_m(np.array(pts)), 6.4, 5, .34), C.corda(_m(np.array(ponta)), 5.4, 5, .2)], m["corda"])
    return {"argola": [argola], "corda": [corda]}


def modelar(nivel, contexto=None):
    """{parte: [objetos]} no referencial da pega."""
    import arma as A
    ctx = contexto or {}
    pal = ctx.get("paleta") or paleta()
    faz = ctx.get("material") or (lambda k, d: A.material_simples(f"{NOME}_{k}", d))
    m = {k: faz(k, pal[k]) for k in ("madeira", "couro_cru", "corda", "ferro_velho", "bronze")}
    mm = dict(m, cinza_mortalha__couro=m["couro_cru"], ferro=m["ferro_velho"])
    r = {"cabo": _cabo(m), "pega": CJ.pega(mm), "manipulos": _manipulos(m), **_ferragem(m), "lamina": [_nervo(m), _chapa(m), _esporao(m)],
         "gancho": CJ.gancho(mm), "sino": A._sino(mm, "bronze")}
    for obs in r.values():
        for ob in obs:
            A._marcar(ob)
    return r


# ==========================================================================
# Pintura do nível 1
# ==========================================================================
def paleta():
    pal = json.loads((AQUI / "design-armas-novas.json").read_text(encoding="utf-8"))["paleta"]
    return dict(pal, corda=pal["corda_clara"])


def gume(c, m2):
    """0 a 1 no gume amolado, com a margem mordida pela pedra; `c` = campos da lâmina (m)."""
    import texturas as T
    _, y, w = c.T * 1000
    return T.suave_degrau(-.8, .8, y - (w - np.minimum(FIO, .42 * w)) + 1.6 * (m2 - .5)) * (y > 0)


def raiz_do_nervo(y):
    """Sombra onde a chapa entra no nervo."""
    return np.exp(-np.maximum(y - NV, 0) / 5)


NV = NERVO_ALTO * .8                                                        # mm da chapa que o nervo tapa


def ferro_da_lamina(g, p, pal):
    """Ferro velho: nervo escuro de forja, chapa martelada com manchas largas de ferrugem, gume claro da pedra de amolar."""
    import pintura as PT
    import texturas as T
    sd, L, mix = T.suave_degrau, T.lin_hex, PT._mix
    r = PT.ferro_batido(g, p, pal)
    cod = np.round(g["caj_v"]).astype(int)
    q = np.isin(cod, (LAMINA, NERVO))
    if not q.any():
        return r
    pos, c = g["pos"], g["caj_c"]
    x, y, w = c.T * 1000
    m1, m2, m3 = T.ruido3(pos, .060, 1401, 3), T.ruido3(pos, .013, 1402, 3), T.ruido3(pos, .0028, 1403, 2)
    um = np.ones((len(x), 1), np.float32)
    velho, claro, ferrugem = L(pal["ferro_velho"]["hex"]), L(pal["ferro_limpo"]["hex"]), L("#6B4630")
    # as pancadas do martelo, em fila de través, e o risco da pedra, enviesado
    d1, d2, cel = T.voronoi3(np.stack([x / 1000, y / 1400, 0 * x], 1).astype(np.float32) + .0015 * (m3[:, None] - .5), .013, 1404)
    risco = T.ruido3(np.stack([(x + .55 * y) / 1000, (y - .55 * x) * 3e-5, 0 * x], 1).astype(np.float32), .0011, 1405, 2)
    lam, ner = cod == LAMINA, cod == NERVO
    fio = gume(c, m2) * lam
    dorso = np.where(ner, 1, .85 * sd(NV + 26, NV + 2, y + 12 * (m1 - .5)))
    k = 1 + .55 * (m1 - .5) + .40 * (m2 - .5) + .22 * (cel - .5) - .14 * sd(.10, 0, d2 - d1) + .20 * (m3 - .5)
    cor = mix(velho[None] * k[:, None], L("#2B2622")[None] * k[:, None], dorso)
    cor = np.where(ner[:, None], L("#4A443E")[None] * k[:, None], cor)
    pic = sd(.53, .70, .45 * m1 + .35 * m2 + .20 * m3 + .10 * sd(60, 10, y)) * lam
    pic = np.clip(pic + .5 * np.exp(-(g["junta"] / .003) ** 1.3) + .4 * ner * sd(.55, .72, .5 * m1 + .5 * m2), 0, 1) * (1 - fio)
    cor = mix(cor, ferrugem[None] * (.55 + .7 * m3)[:, None], .62 * pic)
    aresta = np.exp(-(g["viva"] / .0016) ** 1.4) * ner * (.45 + .9 * m2)
    cor = mix(cor, claro[None] * um * .85, .6 * aresta)
    cor = mix(cor, claro[None] * (1.10 + .25 * (risco - .5) - .20 * (1 - sd(.2, .5, m2)))[:, None], fio)
    brilho = np.exp(-np.maximum(w - y, 0) / 3) * fio
    cor = mix(cor, L("#EDE9E1")[None] * um, .6 * brilho)
    cor = cor * (1 - .5 * raiz_do_nervo(y) * lam)[:, None] * (.45 + .55 * g["ao"])[:, None]
    q2 = q[:, None]
    r["cor"] = np.where(q2, cor, r["cor"]).astype(np.float32)
    r["rug"] = np.where(q, np.clip((.62 + .10 * pic + .10 * dorso - .10 * (cel - .5)) * (1 - fio) + (.33 + .10 * (risco - .5)) * fio, .2, .95), r["rug"]).astype(np.float32)
    r["met"] = np.where(q, np.where(fio > .5, 1 - GUME_FOSCO, CHAPA_METAL * (1 - .5 * pic)), r["met"]).astype(np.float32)
    r["h"] = np.where(q, (.30 * np.clip(d1 / .6, 0, 1) - .30 * pic * m3) * (1 - fio) + .05 * risco * fio, r["h"]).astype(np.float32)
    return r


def pau(g, p, pal):
    """A madeira do cajado, com o pé encardido de terra e as pegas polidas pela mão."""
    import pintura as PT
    import texturas as T
    r = PAU[0](g, p, pal)
    z, pos = g["caj_p"][:, 2], g["pos"]
    m2, m3 = T.ruido3(pos, .012, 1411, 3), T.ruido3(pos, .003, 1412, 2)
    pe = T.suave_degrau(170, 40, z + 90 * (m2 - .5)) * np.isin(g["nome"], ("haste", "ponta"))
    r["cor"] = PT._mix(r["cor"], T.lin_hex(pal["lama"]["hex"])[None] * (.55 + .9 * m3)[:, None], .85 * pe).astype(np.float32)
    r["rug"] = np.clip(r["rug"] + .1 * pe, 0, .97).astype(np.float32)
    return r


PAU = [None]


@contextlib.contextmanager
def _pintura(PT, pal):
    """Empresta o pintor dos kits com a paleta e as superfícies da gadanha; devolve tudo no fim."""
    import materiais as MAT
    import pintura_b as PB
    guarda = PT.NIVEIS[1], PT.json, PT._campos, PT.madeira

    def campos(c, cfg, guia, luzes, solidos, sup):
        g = guarda[2](c, cfg, guia, luzes, solidos, sup)
        g.update({"caj_" + k: v for k, v in MAT._caj(c).items()})
        PB.anotar(c, g, sup)
        return g
    PAU[0] = PT.madeira
    aneis, CJ.ANEIS = CJ.ANEIS, (-999.0,)                                    # sem anéis cavados nem talhos: esta não é a haste do báculo
    sup = PB.anotando({
        "madeira": (pau, dict(cor="madeira", clareia=1.25, tinge=.6)),
        "couro_cru": (PT.couro, dict(cor="couro_cru", uso="#CDA878", beira="#CDA878", sujo="#6B4E30", rug=.82, corte=2.2, claro=.66, gasto=.26)),
        "corda": (PT.corda, dict(cor="corda", beira="#D8C9A2", sujo="#3A2E1C")),
        "ferro_velho": (ferro_da_lamina, dict(cor="ferro_velho", beira="#A8A29A", sujo="#17130F", rug=.62, martelo=.014, fundo=.6, azul=.05, ferrugem=.9)),
        "bronze": (PT.metal_nobre, dict(cor="bronze", patina="#2F3427", beira="#C09A5E", rug=.60, claro=.62, escova=.05, mossa=1.2, mancha=.70)),
    })
    PT.NIVEIS[1] = dict(superficie=sup, derrama=None, teto="#FFFFFF", especular=.30)
    PT.madeira = sup["madeira"][0]                                           # o pintar_kit reconhece-a pela função, para lhe dar os campos crus

    def ler(txt):
        d = json.loads(txt)
        return {"niveis": [{"paleta": pal}]} if isinstance(d, dict) and "niveis" in d else d
    PT._campos, PT.json = campos, types.SimpleNamespace(loads=ler, dumps=json.dumps)
    try:
        yield
    finally:
        PT.NIVEIS[1], PT.json, PT._campos, PT.madeira = guarda
        CJ.ANEIS = aneis


def gerar(base, saida=None, campos=None, cru=False):
    """Cena, mão, acabamento, pintura e exportação: o caminho do kits.py, com a paleta das armas novas."""
    import bpy
    import comum as C
    import kits as K
    import pintura as PT
    import pintura_b as PB
    bpy.ops.wm.open_mainfile(filepath=base)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    if arm.animation_data:
        arm.animation_data.action = None
    K.H.pose_descanso(arm)
    bpy.context.view_layer.update()
    por, pal = K.separar(), paleta()
    ctx = C.Contexto(arm, por, {"niveis": [{"paleta": pal}]}, 1)
    with PT.desenho_na_textura(C):
        obs = K.colocar_arma(sys.modules[__name__], 1, ctx)
    ctx.posar()
    C.acabar(obs, 1)
    print("[gadanha]", {o.name: K.tris(o) for o in obs}, "=", sum(map(K.tris, obs)))
    pasta = pathlib.Path(saida).resolve() if saida else AQUI / "glb"
    if not cru:
        with _pintura(PT, pal):
            obs = PT.pintar_kit("arma", 1, obs)
        obs[0].data.materials[0].name = "kit1_gadanha"
        PB.gravar(NOME, pasta, campos)
    ob = K.juntar(obs, NOME)
    ob.data.validate(verbose=True)
    print("[gadanha]", K.tris(ob), "triângulos,", K.exportar([ob], arm, pasta / f"{NOME}.glb", cor=cru) // 1024, "kB")


# ==========================================================================
# Níveis: só cor, brilho e metal, na mesma malha (kits.json); e a imagem de luz, em cinza, do 5 e do 6
# ==========================================================================
NIVEL = {
    2: dict(ferro="#4C5056", rug=.48, dorso="#1B1D20", fio="#CDD1D6", nervo="#33363B", nervo_rug=.5, anel="#4C5056", sino="#4C5056", quina="#AEB6BF",
            madeira="#40382F", couro="#5A3B27", corda="#8F7F62"),
    3: dict(ferro="#C3CAD2", rug=.22, dorso="#D0D6DD", fio="#F4F7FA", nervo="#D0D6DD", nervo_rug=.28, anel="#C8A050", sino="#C8A050", quina="#F3D596",
            nervo_quina="#FBFDFF",                                           # dorso em aço claro: em latão confundia-se com o 4 a 64 px
            madeira="#2A2624", couro="#3A281D", corda="#A79F8C"),
    4: dict(ferro="#343942", rug=.36, dorso="#17181C", fio="#D3DAE2", nervo="#D2A24C", nervo_rug=.28, anel="#D2A24C", sino="#D2A24C", quina="#FBE3AC",
            madeira="#2E211C", couro="#3A281D", corda="#8F7F62"),
    5: dict(ferro="#B4C0C8", rug=.24, dorso="#6A7880", fio="#FBFDFF", nervo="#DDE5EA", nervo_rug=.20, anel="#DDE5EA", sino="#DDE5EA", quina="#FBFDFF",
            madeira="#2B3038", couro="#12363A", corda="#93A9B0"),
    6: dict(ferro="#1E1A24", rug=.34, dorso="#0C0A0F", fio="#B9ABD0", nervo="#2B2533", nervo_rug=.34, anel="#1E1A24", sino="#1E1A24", quina="#7A6E8C",
            madeira="#1E1A24", couro="#17131C", corda="#342E3B"),
}
LUZ = {5: ("#3DFFC4", 3.0), 6: ("#9A4DFF", 3.5)}
LETRA, ATE = 30.0, 70.0                                                      # altura da escrita; vai da raiz até a chapa ter 70 de largo


def fim_da_escrita():
    _, _, x, w = linhas()
    return float(x[np.flatnonzero(w >= ATE)[-1]])


def desenho_da_luz(t):
    """mm até ao traço da linha de escrita, junto do nervo: a mesma no 5 e no 6."""
    import niveis_b as NB
    x, y, _ = t.g["caj_c"].T * 1000
    d = NB.escrita(x, NV + 5 + LETRA - y, 1300.0, 31, LETRA)
    return np.where((t.nome == "lamina") & (x > 27) & (x < fim_da_escrita() - 2), d, 99.0)


def nivel(t, n):
    """Pinta a tela `t` (niveis_b.Tela) no nível `n`."""
    import niveis_b as NB
    sd, faixa = NB.sd, NB.faixa
    q = NIVEL[n]
    x, y, w = t.g["caj_c"].T * 1000
    lam, ner = t.e("lamina"), t.e("nervo", "esporao")
    fio, fim = gume(t.g["caj_c"], t.m2) * lam, comprimento()
    ferro = (t.sup == "ferro_velho") & ~lam & ~ner
    t.alto[lam], t.fresta[lam] = (.60 + .5 * (t.m3 - .5))[lam], .3 * t.fresta[lam]      # a picada da ferrugem é do nível 1; nos outros a chapa é lisa
    # ---- madeira: o veio e os nós do nível 1, noutra cor
    pau = t.sup == "madeira"
    k = t.um["cor"].mean(1) / np.maximum(.38 + .62 * t.ao, .2)
    k = np.clip(k / np.median(k[pau]), 0, 1.7) if pau.any() else k
    t.cor[pau] = (NB.lin_hex(q["madeira"])[None] * (k * .95)[:, None])[pau]
    t.rug[pau], t.met[pau] = {6: .85, 4: .6}.get(n, .75), 0
    t.por(t.sup == "couro_cru", q["couro"], .6, 0, forte=.6)
    t.por(t.sup == "corda", q["corda"], .85, 0, forte=.7)
    # ---- a chapa
    t.por(lam, q["ferro"], q["rug"], CHAPA_METAL, forte=.18)
    t.por(lam * .85 * sd(NV + 26, NV + 2, y + 12 * (t.m1 - .5)), q["dorso"], min(q["rug"] + .12, .6), CHAPA_METAL, forte=.15)
    f = np.minimum(FIO, .42 * w)
    h = np.maximum(w - f - NV - 4, 6)                                        # entre o nervo e o gume
    if n == 2:                                                               # carepa que descasca e três rebites na raiz: tudo pintado
        t.por(lam * .6 * sd(.54, .60, .6 * t.m1 + .4 * t.m2), "#23262B", .66, CHAPA_METAL)
        for a, b in ((62, 34), (62, 76), (104, 40)):
            r = np.hypot(x - a, y - b)
            t.por(lam * sd(9.4, 7.8, r), "#141517", .7, 1)
            t.por(lam * sd(7.2, 6.4, r), "#A4A9AF", .34, .4)
    if n == 3:                                                               # um sulco cinzento, a seguir a curva
        meio = NV + 4 + h * .5
        t.por(lam * faixa(y, meio - 4.5, meio + 4.5) * sd(46, 56, x) * sd(fim - 190, fim - 215, x), "#6A727D", .36, CHAPA_METAL, forte=.1)
    if n == 4:                                                               # trepadeira de ouro entre o nervo e o gume, com filete
        v = np.clip((y - NV - 4) / h * 66, -9, 75)
        t.por(lam * NB.trepadeira(x, v, 66, None, 12, passo=27.0) * sd(24, 34, x) * sd(fim - 130, fim - 155, x) * (y > NV + 2), "#D2A24C", .28, .6, forte=.12)
        t.por(lam * faixa(y, w - f - 5.4, w - f - 2.0) * sd(24, 34, x), "#D2A24C", .28, .6, forte=.1)
    if n in LUZ:
        topo, acaba = NV + 5, fim_da_escrita()
        d = desenho_da_luz(t)
        cor, _ = LUZ[n]
        if n == 5:                                                           # a faixa de esmalte, com filete de prata a fechá-la
            f5 = lam * sd(12, 16, x) * sd(acaba + 12, acaba + 8, x)
            t.por(f5 * faixa(y, NV - 6, topo + LETRA + 4), "#12363A", .25, 0, forte=.15)
            t.por(f5 * faixa(y, topo + LETRA + 4, topo + LETRA + 8), "#FBFDFF", .2, 1, forte=.1)
        else:                                                                # duas rachas que descem da escrita para o gume
            r = np.full(t.n, 99.0)
            for c, a, b in ((210, .45, 0), (450, -.35, 2)):
                r = np.minimum(r, np.abs(x - c - a * (y - 40) - 6 * np.sin(y / 9 + b) - 2.5 * np.sin(y / 3.1)) - 4.6 * sd(w, w * .35, y))
            t.por(lam * sd(1.6, 0, r) * sd(NV + 2, NV + 8, y), "#050407", .8, 0, forte=.05)
            t.por(lam * sd(-.5, -1.4, r) * sd(NV + 4, NV + 12, y), "#9A4DFF", .5, 0, forte=.05)
        t.por(lam * .75 * sd(4.5, .5, d), {5: "#0F7F66", 6: "#3A1C66"}[n], .4, 0, forte=.05)
        t.por(lam * sd(.5, -.5, d), cor, .4, 0, forte=.05)
    t.cor[lam] *= (1 - .45 * raiz_do_nervo(y))[lam][:, None]
    t.por(fio, q["fio"], {3: .16, 5: .18}.get(n, .28), 1 - GUME_FOSCO, forte=.1)
    t.por(ner, q["nervo"], q["nervo_rug"], CHAPA_METAL, forte=.2, quina=q.get("nervo_quina", q["quina"]), quina_mm=1.6)
    t.cor[lam] *= (1 - .45 * np.exp(-(np.abs(y - (w - f)) / 1.2) ** 1.5))[lam][:, None]              # o vinco do bisel, para se ler sem reflexo
    # ---- argola, gancho, sino
    arg = t.e("argola")
    t.por(ferro, q["anel"] if n != 5 else "#93A9B0", .34, .65, forte=.3, quina=q["quina"])
    t.por(t.sup == "bronze", q["sino"], {2: .48, 6: .34}.get(n, .28), .65, forte=.3, quina=q["quina"])
    if n == 2:                                                               # cera escorrida na argola, e quatro rebites
        px, py, pz = t.g["caj_p"].T
        g = np.arctan2(py, px)
        cai = 2087 - 30 * np.clip(1 - np.abs(((g + 1.9 + np.pi) % (2 * np.pi)) - np.pi) / .75, 0, 1) * (.65 + .5 * np.sin(9 * g + 1))
        t.por(arg * sd(-1, 1, pz - cai) * sd(.80, .70, np.abs(((g + 1.9 + np.pi) % (2 * np.pi)) - np.pi)), "#D8CDAE", .45, 0, forte=.2)
        for a in np.arange(4) * np.pi / 2 + .3:
            t.por(arg * sd(4.6, 3.8, np.hypot((((g - a + np.pi) % (2 * np.pi)) - np.pi) * 27, pz - 2070)), "#A4A9AF", .34, 1)
    if n == 6:
        px, py, pz = t.g["caj_p"].T
        g = np.arctan2(py, px)
        t.por(arg * sd(2.6, 1.4, np.abs((((g + 1.1 + np.pi) % (2 * np.pi)) - np.pi) * 27 - 5 * np.sin(pz / 5.0))), "#9A4DFF", .5, 0, forte=.05)


def por_luz(caminho, jpg):
    """Põe a imagem de luz no material, **apagada**: cor do nível 5 e força 0. No jogo muda-se a força (e a cor, no 6)."""
    import glb_b as G
    j, dados = G.abrir(caminho)
    m = j["materials"][0]
    if "emissiveTexture" in m:
        i = j["textures"][m["emissiveTexture"]["index"]]["source"]
        trocas = {i: jpg}
    else:
        dados, trocas = bytes(dados) + b"\0" * (-len(dados) % 4), {}
        j["bufferViews"].append({"buffer": 0, "byteOffset": len(dados), "byteLength": len(jpg)})
        dados += jpg
        j["images"].append({"bufferView": len(j["bufferViews"]) - 1, "mimeType": "image/jpeg", "name": "arma_gadanha_luz"})
        j["textures"].append({"sampler": 0, "source": len(j["images"]) - 1})
        m["emissiveTexture"] = {"index": len(j["textures"]) - 1}
    m["emissiveFactor"] = G.cor_de_luz(*LUZ[5])["emissiveFactor"]
    m.setdefault("extensions", {})["KHR_materials_emissive_strength"] = {"emissiveStrength": 0.0}
    j["extensionsUsed"] = sorted(set(j.get("extensionsUsed", [])) | {"KHR_materials_emissive_strength"})
    G.gravar(caminho, j, dados, trocas)


def _jpg(a, q=88, vira=False):
    import io

    from PIL import Image
    b = io.BytesIO()
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    Image.fromarray(a[::-1] if vira else a).save(b, "JPEG", quality=q)
    return b.getvalue()


def tela(campos):
    import niveis_b as NB
    t = NB.Tela(campos, NOME)
    t.luz = NB.sd(.6, -1.0, desenho_da_luz(t)).astype(np.float32)
    return t


def _do_desenho(campos):
    """Matriz (4, 3) que leva os mm do desenho à T-pose, tirada dos campos da pintura."""
    z = np.load(pathlib.Path(campos) / f"{NOME}.npz")
    q = np.random.default_rng(1).choice(len(z["g_pos"]), 4000)
    return np.linalg.lstsq(np.c_[z["g_caj_p"][q], np.ones(len(q))], z["g_pos"][q], rcond=None)[0]


def _lamina_leve(m, campos, passos=36):
    """A lâmina da leve é feita de novo, não reduzida: chapa e nervo numa casca só, com os passos repartidos pela curva. Reduzida, ganhava quinas.
    `g`: 900 lê a chapa da cheia, 901 o nervo e o esporão."""
    import leve_malha as M
    st, p, _, A_, _, xs = linha_do_nervo()
    fim = comprimento()
    # passos: metade pelo comprimento, metade por quanto a linha vira
    vira = np.r_[0, np.cumsum(np.abs(np.diff(np.unwrap(np.arctan2(*np.gradient(p, axis=0).T)))))]
    k = np.flatnonzero((xs >= 0) & (xs <= fim - 12))
    c = .5 * (xs[k] - xs[k[0]]) / np.ptp(xs[k]) + .5 * (vira[k] - vira[k[0]]) / (vira[k[-1]] - vira[k[0]])
    ks = np.unique(np.r_[k[np.searchsorted(c, np.linspace(0, 1, passos - 1)).clip(0, len(k) - 1)], len(st) - 1])
    P, F, g = [], [], []

    def tubo(an, extra=(), tampa=None, grupo=None):
        n, r = len(an), len(an[0])
        V_, f = _loft(np.array(an))
        V_ = np.vstack([V_[:-r], V_[-r:].mean(0)[None], np.array(extra).reshape(-1, 3)])                 # a ponta é um ponto só: em anel, a UV não abria
        ult = (n - 1) * r
        f = f[:ult * 2] if tampa is not None else f
        q = np.array([grupo(x) for x in f]) if grupo else np.full(len(f), 901)
        if tampa is not None:
            f, q = tampa(f, q, ult + 1)
        f = np.where((f >= ult) & (f < ult + r) & (f != ult), ult, f) if tampa is None else f
        ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
        f, q = f[ok], q[ok]
        if (np.cross(V_[f[:, 1]] - V_[f[:, 0]], V_[f[:, 2]] - V_[f[:, 0]]) * (V_[f].mean(1) - V_.mean(0))).sum() < 0:
            f = f[:, ::-1]
        F.append(f + sum(map(len, P))), P.append(V_), g.append(q)

    def uz(an):
        return [CJ._uz(*q) for q in an]

    def pe_do_nervo(i, w, f):
        return min(.95 * A_[i], .8 * (w - f))
    an = []
    for i in ks:                                                             # quina, ombro, pé do nervo, vinco do gume, fio; e a volta pelo outro lado
        x = float(np.clip(xs[i], 0, fim))
        w, f = em(x)[2:4]
        q, o, o2 = anel_do_nervo(i, [(-.52, 0), (.12, 1), (.12, -1)])
        y = pe_do_nervo(i, w, f)
        an.append(uz([q, o, na_chapa(x, y, 1), na_chapa(x, w - f, 1), na_chapa(x, w, 0), na_chapa(x, w - f, -1), na_chapa(x, y, -1), o2]))
    w, f = em(float(max(xs[ks[0]], 0)))[2:4]
    meio = [na_chapa(float(max(xs[ks[0]], 0)), y, k) for k in (1, -1) for y in (.45 * (w - f),)]

    def calcanhar(f, q, n):
        """Tampa cavada: mais um ponto a meio de cada face, só no calcanhar."""
        ult = n - 1
        f = np.where((f >= ult) & (f < ult + 8), ult, f)
        a, b = n, n + 1
        fora = [tuple(x) in ((2, 3, 11), (5, 6, 14)) for x in f.tolist()]
        assert sum(fora) == 2
        novas = [(2, a, 11), (a, 3, 11), (5, b, 14), (b, 6, 14)]
        tampa = [(0, 7, 1), (1, 7, 6), (1, 6, 2), (2, 6, b), (2, b, a), (a, b, 5), (a, 5, 3), (3, 5, 4)]
        return np.vstack([f[~np.array(fora)], novas, tampa]), np.r_[q[~np.array(fora)], [900] * 4, [901] * 3, [900] * 5]
    tubo(an, uz(meio), calcanhar, lambda x: 901 if set((x % 8).tolist()) <= {0, 1, 2, 6, 7} else 900)
    pe = [int(np.searchsorted(st, a)) for a in (58, 92, 124)]                # o espigão, da argola até a chapa o tapar
    tubo([uz(anel_do_nervo(i, [(-.45, 0), (.25, 1), (.95, 0), (.25, -1)])) for i in pe])
    tubo([uz(anel_do_esporao(f, [(0, 0), (.32, 1), (1, 0), (.32, -1)])) for f in (.04, .2, .36, .52, .68, .84, 1)])
    A = _do_desenho(campos)
    V_, F = np.c_[np.concatenate(P), np.ones(sum(map(len, P)))] @ A, np.concatenate(F)
    if np.linalg.det(A[:3]) < 0:
        F = F[:, ::-1]
    r = M.Malha(V_, F, np.repeat(m.W[m.F[0, 0]][None], len(V_), 0))
    r.g = np.concatenate(g)
    return r


def _voltas(m, campos, corda):
    """As seis voltas de corda, na leve: uma manga oval de 72 triângulos que lê o relevo delas. Reduzidas, viravam palha."""
    import leve_malha as M
    A = _do_desenho(campos)
    a, b = CJ.U_XY / np.hypot(*CJ.U_XY)
    U, W, n = np.array([a, b, 0]), np.array([-b, a, 0]), 12
    P = []
    for h, r in ((2004.5, 21.0), (2008.5, 23.7), (2045.5, 23.7), (2050.0, 21.0)):
        for k in range(n):
            c, d = math.cos(2 * math.pi * (k + .5) / n), math.sin(2 * math.pi * (k + .5) / n)
            P.append(U * ((r + (8.0 * abs(c) ** 1.5 if c > 0 else 0)) * c) + W * (r * d) + np.array([0, 0, h]))
    F = np.array([f for i in range(3) for k in range(n) for e in [(k + 1) % n] for f in ((i * n + k, i * n + e, (i + 1) * n + e), (i * n + k, (i + 1) * n + e, (i + 1) * n + k))])
    V_ = np.c_[P, np.ones(len(P))] @ A
    nf = np.cross(V_[F[:, 1]] - V_[F[:, 0]], V_[F[:, 2]] - V_[F[:, 0]])
    F = F if (nf * (V_[F].mean(1) - V_.mean(0))).sum() > 0 else F[:, ::-1]
    return M.Malha(V_, F, np.repeat(m.W[m.F[corda]].mean((0, 1))[None], len(V_), 0))


def fazer_leve(a):
    """Como leve.fazer_peca, com a corda refeita e os triângulos repartidos à mão: a lâmina é o que se vê a 64 px."""
    import leve as L
    import leve_b as LB
    import leve_malha as M
    L.TRAB = a.trab or L.TRAB
    LB.guardar_receita(a.receitas)
    LB.ATUAL[0] = "arma_gadanha"
    pasta = pathlib.Path(a.saida) if a.saida else L.LEVE
    g, gc = M.Glb(L.CHEIA / f"{NOME}.glb"), M.Glb(L.CHEIA / "corpo.glb")
    m, corpo = g.malha(), gc.malha()
    nm = LB.nomes_das_faces(m, a.campos, NOME)
    corda = nm == "corda"
    il = m.ilhas()
    ponta = corda & (np.bincount(il)[il] < .3 * corda.sum())
    vis = L.sem_retalhos(m, M.crescer(m, L.faces_vistas(g, m, NOME, outra=corpo, passo=.8))) & ~corda & ~np.isin(nm, DA_LAMINA)
    m.g = il + 1
    m.g[corda] = 0
    m.g[nm == "lamina"], m.g[np.isin(nm, ("nervo", "esporao"))] = 900, 901
    pr = L.chave_poses(gc)
    nt = L.guardado(f"nota_{NOME}", m, lambda: M.nota(m, pr[::2], outra=corpo))
    voltas = _voltas(m, a.campos, corda & ~ponta)
    lisa = _lamina_leve(m, a.campos)
    b = M.reduzir(m.faces(vis), TRIS - len(voltas.F) - ponta.sum() - len(lisa.F), pr[:4], peso=np.clip(nt[vis] * 4, .12, 1))
    b.g = L.da_ilha(m, b)
    fim = m.faces(ponta)
    voltas.g, fim.g = np.zeros(len(voltas.F), int), np.zeros(len(fim.F), int)
    gs = np.concatenate([b.g, voltas.g, fim.g, lisa.g])
    b = M.somar([b, voltas, fim, lisa])
    b.g = gs
    nb = M.nota(b, pr[::2], outra=corpo)
    fora = M.coladas(b, nb) & (np.arange(len(b.F)) < len(b.F) - len(lisa.F))
    b, nb = b.faces(~fora), nb[~fora]
    nl = LB.nomes_das_faces(b, a.campos, NOME)
    dens = np.clip(nb / .2, .3, 1) * np.where(np.isin(nl, DA_LAMINA), 1.25, 1)
    print("[gadanha] leve", {k: int((nl == k).sum()) for k in np.unique(nl)})
    r = L.terminar(g, m, b, dens, None, pasta / f"{NOME}.glb", NOME, 512, especular=.3, q=(87, 82, 80, 86))
    print("[gadanha] leve", r)


def fazer_niveis(a):
    import pickle

    import glb_b as G
    import leve as L
    import leve_malha as M
    import niveis_b as NB
    leve = pathlib.Path(a.saida) if a.saida else L.LEVE
    pasta, glb = leve / "niveis", leve / f"{NOME}.glb"
    pasta.mkdir(parents=True, exist_ok=True)
    g = M.Glb(L.CHEIA / f"{NOME}.glb")
    m = g.j["materials"][0]
    ic, io_ = (m["pbrMetallicRoughness"][k]["index"] for k in ("baseColorTexture", "metallicRoughnessTexture"))
    receita = pickle.loads((a.receitas / "arma_gadanha.pkl").read_bytes())
    orm1 = np.asarray(g.imagem(io_))[..., :3].astype(np.float32) / 255
    t = tela(a.campos)
    luz = NB.assar(receita, g, {ic: G.srgb(t.imagem(t.luz)).astype(np.float32)})["cor"][..., 0]
    luz = _jpg(G.srgb(luz / max(float(luz.max()), 1e-6)), vira=True)
    por_luz(glb, luz)
    orm = {}
    for n in [int(x) for x in a.niveis.split(",")]:                          # o nível 1 é o que já vem no .glb
        t = tela(a.campos)
        nivel(t, n)
        t.fim()
        q = {ic: G.srgb(t.imagem(t.cor)).astype(np.float32)}
        if ORM[n] == n:
            o = t.imagem(np.stack([t.rug, t.rug, t.met], 1))
            o[..., 0] = orm1[..., 0]
            q[io_] = o.astype(np.float32)
        r = NB.assar(receita, g, q)
        orm[ORM[n]] = pasta / f"arma_gadanha_t{ORM[n]}_orm.jpg"
        cor = pasta / f"arma_gadanha_t{n}_cor.jpg"
        NB.jpg(cor, G.srgb(NB.brando(r["cor"], n)), 82)
        if ORM[n] == n:
            NB.jpg(orm[n], r["orm"], 80)
        print("[gadanha] nível", n, cor.name, cor.stat().st_size // 1024, "kB;", orm[ORM[n]].name, orm[ORM[n]].stat().st_size // 1024, "kB", flush=True)
        if a.provas:
            a.provas.mkdir(parents=True, exist_ok=True)
            j, dados = G.abrir(glb)
            if n in LUZ:
                x = j["materials"][0]
                x["emissiveFactor"] = G.cor_de_luz(*LUZ[n])["emissiveFactor"]
                x["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"] = LUZ[n][1]
            G.gravar(a.provas / f"arma_gadanha_t{n}.glb", j, dados, {i: dict(cor=cor, orm=orm[ORM[n]])[k].read_bytes() for k, (i, _) in NB.imagens_do_glb(glb).items()})


ORM = {2: 2, 3: 3, 4: 3, 5: 3, 6: 2}                                         # de que nível é a imagem de brilho e metal: só duas, para pesar menos
DA_LAMINA = ("lamina", "nervo", "esporao")
TRIS = 2390                                                                  # triângulos da leve, com a lâmina, que é feita à parte


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base")
    ap.add_argument("--saida")
    ap.add_argument("--campos")
    ap.add_argument("--receitas", type=pathlib.Path)
    ap.add_argument("--leve", action="store_true")
    ap.add_argument("--niveis", default="2,3,4,5,6")
    ap.add_argument("--trab", type=pathlib.Path)
    ap.add_argument("--provas", type=pathlib.Path, help="pasta para um .glb leve por nível")
    ap.add_argument("--cru", action="store_true", help="sem pintura, para ver a forma")
    a_ = ap.parse_args()
    if a_.base:
        gerar(a_.base, a_.saida, a_.campos, a_.cru)
        if a_.campos and not a_.cru:                                         # a imagem de luz da cheia sai dos mesmos campos
            t_ = tela(a_.campos)
            por_luz((pathlib.Path(a_.saida) if a_.saida else AQUI / "glb") / f"{NOME}.glb", _jpg(t_.imagem(t_.luz) ** (1 / 2.2), 90))
    if a_.leve:
        fazer_leve(a_)
    if a_.receitas:
        fazer_niveis(a_)
