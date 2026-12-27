"""Ossos brutos para a concept art do Gigante do Ossário.

Cada osso nasce em mm, na pose de descanso (os do Lacaio do Ermo vêm de lacaio-do-ermo/ossos.py e cranio.py), vira malha
uma vez só e depois é encaixado entre duas juntas do gigante. As PONTAS crescem por inteiro e a HASTE é encurtada:
é isso que dá osso de bicho pesado (junta larga, haste curta) em vez de esqueleto humano ampliado.
No mundo: metros, frente = -Y, esquerda dele = +X, chão em z 0.
"""
import math
import os
import pathlib
import sys

import numpy as np
from scipy.sparse import coo_matrix, diags

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "lacaio-do-ermo"))

import campo as C  # noqa: E402
import cranio as K  # noqa: E402
import ossos as O  # noqa: E402
from campo import cap, caixa, cava, curva, el, eixos, gauss, haste, liso, nuvem, quadro, ruido, smax, smin, tubo, une, v3  # noqa: E402

GROSSO = float(os.environ.get("OSSADA_VOXEL", "1"))            # 1 = final; 2 ou 3 = rascunho rápido


# ==========================================================================
# Contas de encaixe
# ==========================================================================
A3 = lambda *p: np.array(p, float)  # noqa: E731


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def base(d, frente):
    """Linhas = eixos: z ao longo do osso, -y para a frente, x = y x z."""
    z = unit(d)
    y = -np.asarray(frente, float)
    y = unit(y - z * (y @ z))
    return np.stack([np.cross(y, z), y, z])


def giro(eixo, graus):
    k = unit(eixo)
    a = math.radians(graus)
    M = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(a) * M + (1 - math.cos(a)) * M @ M


def euler(x=0, y=0, z=0):
    return giro((0, 0, 1), z) @ giro((0, 1, 0), y) @ giro((1, 0, 0), x)


class Peca:
    """Malha de um osso no espaço de descanso: V (mm), F, eixo a -> b, frente, dentes (0 a 1)."""

    def __init__(s, V, F, a=(0, 0, 0), b=(0, 0, 100), frente=(0, -1, 0), dente=None, tom=None):
        s.V, s.F = np.asarray(V, float), np.asarray(F, int)
        s.a, s.b, s.frente = np.asarray(a, float), np.asarray(b, float), np.asarray(frente, float)
        s.dente = np.zeros(len(s.V)) if dente is None else dente
        s.tom = tom

    def espelho(s):
        m = np.array([-1.0, 1, 1])
        return Peca(s.V * m, s.F[:, ::-1], s.a * m, s.b * m, s.frente * m, s.dente, s.tom)


def _alisa(V, F, n, w=.6):
    m = len(V)
    i = np.concatenate([F[:, 0], F[:, 1], F[:, 2]])
    j = np.concatenate([F[:, 1], F[:, 2], F[:, 0]])
    A = coo_matrix((np.ones(len(i)), (i, j)), (m, m)).tocsr()
    A = ((A + A.T) > 0).astype(np.float32)
    L = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    X = V.astype(np.float32)
    for _ in range(n):
        X = X * (1 - w) + w * (L @ X)
    return X


def cavidade(V, F, N, tam):
    """+ na cova, - na quina, em proporção do tamanho da malha."""
    c = np.zeros(len(V))
    for n, p in ((4, .5), (24, .5)):
        d = ((_alisa(V, F, n) - V) * N).sum(1)
        c += p * d / (np.percentile(np.abs(d), 96) + 1e-9)
    return np.clip(c, -1.5, 1.5)


_CACHE = {}


def molde(nome, f, lo, hi, vox=1.2, relevo=1.0, minimo=.02):
    """Campo -> malha (guardada em disco se LACAIO_CACHE existir)."""
    ch = (nome, vox * GROSSO)
    if ch not in _CACHE:
        g = (lambda P: O.poro(P, f(P), relevo)) if relevo else f
        _CACHE[ch] = C.guardar("gig_" + nome, lambda: C.maiores(*C.malhar(g, lo, hi, vox * GROSSO), minimo), nome, vox * GROSSO, relevo, f.__code__.co_code.hex()[:4000], repr(f.__code__.co_consts)[:4000])
    return _CACHE[ch]


def encaixa(p, a, b, frente, s, fino=1.0, ponta=.24, comp=None, largo=1.0):
    """Leva a peça para entre as juntas a e b (m). s = escala das pontas; o comprimento que falta ou sobra sai da haste.
    fino = engrossa (ou afina) só o meio da haste."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    B0, B1 = base(p.b - p.a, p.frente), base(b - a, frente)
    q = (p.V - p.a) @ B0.T
    L0 = np.linalg.norm(p.b - p.a)
    L1 = np.linalg.norm(b - a) * 1000 if comp is None else comp * 1000
    alvo = L1 / s
    e = ponta * L0
    t = np.clip((q[:, 2] - e) / (L0 - 2 * e), 0, 1)
    k = (L0 - alvo) / (L0 - 2 * e)
    if k > .74:
        raise ValueError(f"haste curta demais: k={k:.2f}; baixe a escala {s} (L {L1:.0f})")
    r = .12                                                   # mapa quase reto, só arredondado nas duas pontas
    m = np.where(t < r, t * t / (2 * r), np.where(t > 1 - r, 1 - r - (1 - t) ** 2 / (2 * r), t - r / 2)) / (1 - r)
    q[:, 2] -= (L0 - alvo) * m
    if k > .25:                                               # a haste encurtada enruga: alisa só o meio
        w = np.clip(np.minimum(t, 1 - t) * 6 + .25, 0, 1)[:, None] * ((t > 0) & (t < 1))[:, None]
        q += (_alisa(q, p.F, int(110 / GROSSO ** 2)) - q) * w
    if fino != 1.0:
        w = np.clip(np.minimum(t, 1 - t) * 4, 0, 1)
        w = w * w * (3 - 2 * w)
        q[:, :2] *= (1 + (fino - 1) * w)[:, None]
    loc = q * A3(s * largo, s * largo, s) / 1000
    return Osso(loc @ B1 + a, p.F, loc, p.dente)


def poe(p, centro, R=np.eye(3), s=1.0, orig=None):
    """Coloca a peça inteira: R (colunas = para onde vão x, y, z de descanso), escala s, origem de descanso em `centro` (m)."""
    o = p.a if orig is None else np.asarray(orig, float)
    loc = (p.V - o) * (np.asarray(s, float)) / 1000
    return Osso(loc @ np.asarray(R).T + np.asarray(centro, float), p.F, loc, p.dente)


class Osso:
    """Malha pronta no mundo (m), com a posição local para o veio e o tom próprio."""

    def __init__(s, V, F, loc, dente=None, nome="osso", tom=None):
        s.V, s.F, s.loc = V, F, loc
        s.dente = np.zeros(len(V)) if dente is None else dente
        s.nome, s.tom = nome, tom
        s.N = C.normais(V, F)
        s.cav = cavidade(V, F, s.N, 1)

    def ponto(s, d):
        """Ponto mais afastado na direção d."""
        return s.V[(s.V @ np.asarray(d, float)).argmax()]


# ==========================================================================
# Ossos do corpo (descanso do Lacaio, lado esquerdo)
# ==========================================================================
J = O.J


def femur():
    V, F = molde("femur", O.femur, (74, -80, 445), (190, 50, 895), 1.3)
    return Peca(V, F, J["quadril"], J["joelho"], (0, -1, 0))


def _tibia(P):
    k, t = J["joelho"], J["tornozelo"]
    d = haste(P, [(k[0] - 20, k[1] + 5, k[2] - 31, 11.5, 22), (k[0] + 20, k[1] + 5, k[2] - 31, 11.5, 21)], ref=(0, 0, 1), quina=2.6)
    top, fim = np.array([k[0], k[1] + 3, k[2] - 36]), np.array([t[0] - 1, t[1] + 1, t[2] + 30])
    pts = []
    for s in np.linspace(0, 1, 9):
        p = top + (fim - top) * s
        p[0] -= 6 * math.sin(math.pi * s)
        p[1] -= 3.0 * math.sin(math.pi * s)
        r = np.interp(s, [0, .10, .22, .45, .75, .92, 1], [25, 21, 17.5, 15.5, 13.8, 16, 19])
        pts.append((*p, r, r * np.interp(s, [0, .2, .8, 1], [.98, .92, .92, 1.05])))
    tri = lambda a, s: 1 + (.20 * gauss(a, .42) - .10 * gauss(a + .95, .5) - .13 * gauss(a - .95, .5)) * liso(.03, .16, s) * liso(1.0, .78, s)  # noqa: E731
    d = smin(d, haste(P, pts, ref=(0, -1, 0), forma=tri), 10)
    d = smin(d, el(P, k + [2, -23, -52], (9, 7, 14)), 9)
    d = smin(d, el(P, k + [0, 6, -21], (5, 9, 6)), 5)
    d = smin(d, el(P, t + [-2, 0, 27], (22, 18, 14)), 8)
    d = smin(d, haste(P, [(*(t + [-20, -2, 24]), 12, 7.5), (*(t + [-22, -3, 6]), 9, 5.6), (*(t + [-21.5, -2, -5]), 5.5, 4.2)], ref=(0, 1, 0)), 7)
    for s in (-1, 1):
        d = cava(d, el(P, k + [s * 21.5, 0, 0], (24, 20.8, 20.8)), 1.5)
    return cava(d, np.maximum(np.hypot(P[:, 1] - t[1], P[:, 2] - t[2]) - 18.8, np.abs(P[:, 0] - t[0]) - 16.9), 1.5)


def tibia():
    V, F = molde("tibia", _tibia, (84, -72, 40), (214, 42, 478), 1.3)
    return Peca(V, F, J["joelho"], J["tornozelo"], (0, -1, 0))


def _fibula(P):
    """Fíbula arqueada para fora: deixa ver a luz entre ela e a tíbia."""
    k, t = J["joelho"], J["tornozelo"]
    fb = [(k[0] + 34, k[1] + 24, k[2] - 42, 9.5), (k[0] + 38, k[1] + 25, k[2] - 66, 7.0), (k[0] + 45, k[1] + 22, k[2] - 140, 7.4),
          (t[0] + 34, t[1] + 15, t[2] + 130, 7.4), (t[0] + 27, t[1] + 9, t[2] + 50, 7.6), (t[0] + 24.0, t[1] + 6, t[2] + 10, 9.4), (t[0] + 22.8, t[1] + 7, t[2] - 14, 6)]
    d = smin(tubo(P, fb, 2.0), el(P, (k[0] + 34, k[1] + 24, k[2] - 40), (10.5, 12, 12)), 5)
    return smin(d, el(P, t + [24, 6, 0], (7, 10, 15)), 6)


def fibula():
    V, F = molde("fibula", _fibula, (150, -30, 36), (214, 30, 466), 1.3)
    return Peca(V, F, J["joelho"], J["tornozelo"], (0, -1, 0))


def patela():
    V, F = molde("patela", O.patela, J["joelho"] + [-28, -58, -30], J["joelho"] + [28, -20, 40], 1.0)
    return Peca(V, F, J["joelho"], J["tornozelo"], (0, -1, 0))


def pe():
    f = lambda P: np.minimum(O.pe(P), O.dedos_pe(P))  # noqa: E731
    V, F = molde("pe", f, (126, -212, -4), (224, 58, 98), 1.0)
    return Peca(V, F, J["tornozelo"], J["tornozelo"] - [0, 0, 60], (0, -1, 0))


def umero():
    V, F = molde("umero", O.umero, (138, -46, 1256), (420, 24, 1338), 1.1)
    return Peca(V, F, J["ombro"], J["cotovelo"], (0, -1, 0))


def _ulna(P):
    c, w = J["cotovelo"], J["punho"]
    aro = [(*(c + [16.5 * math.cos(a), 16.5 * math.sin(a), -8]), h, r) for a, r, h in
           ((math.radians(-62), 4.6, 8), (math.radians(-30), 7, 10), (math.radians(10), 8, 11), (math.radians(55), 7.4, 11), (math.radians(98), 7.0, 11), (math.radians(125), 5.0, 9))]
    d = haste(P, aro, ref=(0, 0, 1), quina=2.3)
    d = smin(d, el(P, c + [-9, 19, -8], (13, 9, 12)), 6)
    d = smin(d, el(P, c + [13, -13, -9], (6.5, 6, 9)), 5)
    ul = [(*(c + [20, 7, -8]), 12, 10), (*(c + [44, 11, -10]), 10, 9), (*(c + [90, 17, -10]), 8.6, 8.2), (*(c + [140, 18, -7]), 8, 7.8), (*(c + [185, 16, -4]), 7.4, 7.2), (*(w + [-22, 15, 0]), 8.4, 8.2)]
    ang = lambda a, s: 1 + .14 * gauss(np.abs(a) - .6, .5) * liso(1, .6, s)  # noqa: E731
    d = smin(d, haste(P, ul, ref=(0, 1, 0), forma=ang), 6)
    d = smin(d, el(P, w + [-15, 15.5, 0], (10, 9.4, 9.8)), 5)
    d = smin(d, el(P, w + [-6, 20, 2], (7, 4, 4)), 3)
    d = cava(d, tubo(P, [(*(c + [0, 0, -23]), 11.6), (*(c + [0, 0, -9]), 9.4), (*(c + [0, 0, 1]), 10.4), (*(c + [0, 0, 26]), 10.4)]), 1.2)
    return cava(d, el(P, w, (12.3, 24.5, 13.0)), 1.5)


def _radio(P):
    c, w = J["cotovelo"], J["punho"]
    d = smax(np.hypot(P[:, 1] - c[1], P[:, 2] - (c[2] + 13.5)) - 13, np.abs(P[:, 0] - (c[0] + 16.2)) - 6, 4)
    rd = [(*(c + [16, 0, 13.5]), 8.4, 8.4), (*(c + [36, -2, 14]), 7.4, 7.4), (*(c + [70, -13, 12]), 8.4, 8), (*(c + [115, -17, 7]), 8.8, 8.2), (*(c + [165, -17, 4]), 8.8, 8.2), (*(w + [-38, -15, 2]), 11, 9.4), (*(w + [-18, -10, 0]), 17, 11.5)]
    d = smin(d, haste(P, rd, ref=(0, 1, 0)), 4)
    d = smin(d, el(P, c + [44, 3, 11], (12, 5, 6)), 5)
    d = smin(d, tubo(P, [(*(w + [-16, -24, 1]), 6.6), (*(w + [-5, -28, 1]), 4)]), 5)
    d = cava(d, el(P, c + [2, 0, 13.5], (10.5, 13, 13)), 1.2)
    return cava(d, el(P, w, (12.3, 24.5, 13.0)), 1.5)


def ulna():
    V, F = molde("ulna", _ulna, (372, -46, 1268), (636, 28, 1326), 1.1)
    return Peca(V, F, J["cotovelo"], J["punho"], (0, -1, 0))


def radio():
    V, F = molde("radio", _radio, (396, -56, 1278), (636, 14, 1334), 1.1)
    return Peca(V, F, J["cotovelo"], J["punho"], (0, -1, 0))


def bacia():
    V, F = molde("bacia", O.bacia, (-150, -68, 748), (150, 92, 1016), 1.6)
    return Peca(V, F, (0, 0, 890), (0, 0, 990), (0, -1, 0))


# ==========================================================================
# Vértebra, escápula, clavícula
# ==========================================================================
def _vert(P, esp, inc, lat, gume=1.0, H=17.0):
    """Vértebra de bicho pesado: corpo em carretel, dois braços e a ponta de trás com `esp` mm, caída `inc` graus."""
    q = P.copy()
    q[:, 0] = np.abs(q[:, 0])
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    zz = np.clip(z / (H - 2.6), -1.25, 1.25)
    cint = .76 + .24 * np.clip(np.abs(zz), 0, 1.05) ** 3
    rr = np.sqrt((x / 26) ** 2 + ((y - 1) / 21) ** 2)
    d = smax((rr - cint) * 21, np.abs(z) - (H - 1.5), 2)
    d = smin(d, haste(q, [(14, 12, 4, 8, 6), (15, 27, 3, 9, 6)], ref=(0, 0, 1)), 5)
    d = smin(d, haste(q, [(15, 27, 3, 10, 5), (8, 34, 0, 12, 5), (0, 39, -1, 12, 5)], ref=(0, 0, 1)), 5)
    d = smin(d, haste(q, [(14, 28, 6, 6, 6), (14, 29, H + 3, 4, 5)], ref=(0, 1, 0)), 4)
    d = smin(d, haste(q, [(12, 32, -4, 6, 6), (12, 33, -H - 2, 4, 5)], ref=(0, 1, 0)), 4)
    d = smin(d, haste(q, [(16, 23, 3, 7, 5), (16 + lat * .6, 29, 6, 7, 5), (16 + lat, 33, 9, 9, 7)], ref=(0, 0, 1), quina=2.5), 6)
    a = math.radians(inc)
    dd = np.array([0, math.cos(a), -math.sin(a)])
    p0 = np.array([0, 36, -1.0])
    cv = np.array([0, 0, .06 * esp])
    pts = [(*(p0 + dd * esp * t + cv * math.sin(math.pi * t)), w, e) for t, w, e in (((0, 13, 6), (.3, 10.5, 4.6), (.65, 10, 4.4), (.9, 11.5, 6), (1, 9, 5.5)) if gume == 1 else
           ((0, 15, 9), (.2, 11 * gume, 6 * gume ** .5), (.5, 9.5 * gume, 5.4 * gume ** .5), (.8, 5.6 * gume, 4.2 * gume ** .5), (1, 1.6, 1.6)))]
    return smin(d, haste(P, pts, ref=(0, math.sin(a), math.cos(a)), quina=2.5), 6)


def vertebra(esp=60, inc=20, lat=26, gume=1.0):
    f = lambda P: _vert(P, esp, inc, lat, gume)  # noqa: E731
    a = math.radians(inc)
    y1, z1 = 36 + esp * math.cos(a) + 16, -esp * math.sin(a)
    V, F = molde(f"vert_{esp}_{inc}_{lat}_{gume}", f, (-lat - 30, -26, min(z1 - 16, -30)), (lat + 30, y1, max(z1 + 24 + 8 * gume, 34)), 1.2)
    return Peca(V, F, (0, 0, 0), (0, 0, 30), (0, -1, 0))


def _escapula(P, quatro=False):
    """Omoplata esquerda: lâmina triangular no plano xz (z para cima), costas = +y. Encaixe do ombro em (0, 0, 0)."""
    # contorno: encaixe, canto de cima, canto de baixo
    A, B_, D = np.array([-12, 4, 2.0]), np.array([-112, 14, 52.0]), np.array([-88, 26, -150.0])
    pts, r = [], []
    n = 54
    for i in range(n + 1):
        for j in range(n + 1 - i):
            u, v = i / n, j / n
            w = 1 - u - v
            p = A * w + B_ * u + D * v
            bojo = 27 * u * v * w * 4
            p = p + [0, 9 * bojo / 4, 0]
            p[0] += 10 * math.sin(math.pi * np.clip(v / (v + w + 1e-6), 0, 1)) * (1 - u) * (1 - .4 * v) * (-1 if u < .5 else 0) * .8
            beira = min(u, v, w)
            pts.append(p)
            r.append(3.6 + 3.2 * math.exp(-(min(u, v if w < .7 else 1) / .05) ** 2) + 5 * math.exp(-(w - 1) ** 2 / .02) + 2.5 * math.exp(-(beira / .05) ** 2))
    d = nuvem(P, np.array(pts), np.array(r), k=8)
    d = smin(d, haste(P, [(-22, 4, 0, 16, 11), (-8, 1, 0, 23, 15), (0, 0, 0, 25, 16)], ref=(0, 0, 1)), 12)     # colo e encaixe
    # espinha e acrômio: sobe da beira de dentro e avança por cima do ombro
    if quatro:                                                 # de boi: lâmina comprida, a espinha acaba antes do encaixe
        d = smin(d, haste(P, [(-116, 20, -20, 6, 6), (-84, 34, -10, 13, 7), (-52, 38, -2, 17, 8), (-26, 28, 4, 12, 8), (-10, 16, 8, 6, 7)], ref=(0, 1, 0), quina=2.4), 9)
        return cava(d, el(P, (23, -2, 0), (24, 24, 27)), 2)
    esp_ = [(-112, 22, 26, 5, 6), (-84, 36, 27, 10, 6), (-50, 48, 31, 15, 6.5), (-18, 50, 39, 13, 8), (12, 36, 45, 9, 15), (26, 14, 44, 8, 15), (24, -8, 41, 7, 10)]
    d = smin(d, haste(P, esp_, ref=(0, 1, 0.25), quina=2.4), 9)
    d = smin(d, tubo(P, [(-20, 0, 26, 9), (-14, -18, 34, 8.5), (-4, -34, 28, 8), (2, -42, 18, 7.5)]), 8)      # coracoide
    return cava(d, el(P, (23, -2, 0), (24, 24, 27)), 2)


def escapula(quatro=False):
    V, F = molde("escapula" + "4" * quatro, (lambda P: _escapula(P, True)) if quatro else _escapula, (-134, -56, -172), (48, 72, 78), 1.4)
    return Peca(V, F, (0, 0, 0), (0, 0, 100), (0, -1, 0))


# ==========================================================================
# Mão de gigante: carpo + metacarpos + falanges, já fechada na pose pedida
# ==========================================================================
def _falange(P, L, rb, rc, rh):
    pts = [(0, 0, rb * .35, rb, rb * .86), (0, -L * .03, L * .28, rc * 1.15, rc * .98), (0, -L * .045, L * .55, rc, rc * .86), (0, -L * .02, L * .82, rc * 1.15, rc)]
    d = haste(P, pts, ref=(1, 0, 0))
    d = smin(d, el(P, (0, 0, L), (rh, rh * .98, rh * .92)), rc * .7)
    for s in (-1, 1):                                          # duas cabeças na ponta
        d = smin(d, el(P, (s * rh * .52, 0, L), (rh * .5, rh * 1.04, rh * .98)), rc * .25)
    d = smin(d, el(P, (0, 0, rb * .30), (rb * 1.05, rb * .95, rb * .5)), rc * .5)
    return cava(d, el(P, (0, 0, -rb * .62), (rb * 1.3, rb * .95, rb * .95)), 1.0)


def _garra(P, L, rb):
    """Última falange com garra: base larga e ponta curva para o lado da palma (+y)."""
    pts = [(0, 0, rb * .3, rb, rb * .9), (0, -L * .05, L * .30, rb * .66, rb * .72), (0, -L * .02, L * .58, rb * .50, rb * .58), (0, L * .10, L * .84, rb * .28, rb * .34), (0, L * .20, L, rb * .07, rb * .09)]
    d = haste(P, pts, ref=(1, 0, 0))
    d = smin(d, el(P, (0, rb * .5, L * .22), (rb * .7, rb * .55, rb * .8)), rb * .5)
    return cava(d, el(P, (0, 0, -rb * .62), (rb * 1.3, rb * .95, rb * .95)), 1.0)


def _dedo_malha(tipo, L, a, b=0, c=0):
    L, a, b, c = (round(x, 1) for x in (L, a, b, c))
    m = max(a, c) * 1.5
    if tipo == "g":
        f = lambda P: _garra(P, L, a)  # noqa: E731
    else:
        f = lambda P: _falange(P, L, a, b, c)  # noqa: E731
    v = max(1.0, a / 11)
    V, F = molde(f"dedo_{tipo}_{L}_{a}_{b}_{c}", f, (-m, -m - L * .06, -a), (m, m + L * .25, L + m), v, relevo=min(2.0, a / 14))
    return Peca(V, F, (0, 0, 0), (0, 0, L), (0, -1, 0))


#        raiz no carpo (lado, frente), abertura, metacarpo, falanges, raio
DEDOS = {"Index": ((.40, .08), 13, .92, (.52, .36, .36), .130), "Middle": ((.14, .13), 4, .95, (.58, .40, .38), .134),
         "Ring": ((-.13, .11), -6, .88, (.53, .38, .36), .128), "Pinky": ((-.39, .04), -17, .80, (.42, .30, .32), .114)}


def mao(punho, dedos, dorso, s, fecha, abre=1.0, polegar=(35, 30, 25), lado=1, mete=12, garra=1.0):
    """Mão no mundo. `dedos` = para onde aponta a palma estendida, `dorso` = normal das costas da mão; s = tamanho da palma (m).
    fecha = (graus na 1a, 2a, 3a junta) ou um trio por dedo; lado = 1 mão esquerda, -1 direita."""
    p0 = np.asarray(punho, float)
    z = unit(dedos)
    y = -unit(np.asarray(dorso, float) - z * (np.asarray(dorso, float) @ z))     # y = palma
    x = np.cross(y, z) * (1 if lado > 0 else -1)                             # x = lado do polegar
    out = []
    # carpo: oito pedras em duas fileiras
    rg = np.random.default_rng(5)
    for cx, cz, r in ((-.27, .02, .15), (-.02, -.01, .19), (.24, .03, .17), (-.36, .20, .13), (-.14, .20, .16), (.10, .21, .16), (.33, .20, .15)):
        a = rg.uniform(.85, 1.1, 3) * r
        f = lambda P, a=tuple(np.round(a * 100, 1)): smin(el(P, (0, 0, 0), (a[0], a[1] * .95, a[2])), caixa(P, (0, 0, 0), (a[0] * .8, a[1] * .8, a[2] * .8), a[0] * .3), 4)  # noqa: E731
        V, F = molde("carpo_" + "_".join(f"{t:.1f}" for t in a * 100), f, (-26, -26, -26), (26, 26, 26), 1.2, relevo=1.6)
        out.append(poe(Peca(V, F), p0 + (x * cx + z * (cz + .04) - y * (.10 * (1 - (cx / .4) ** 2) - .02)) * s, np.stack([x, y, z], 1), s * 10))
    tr = fecha if isinstance(fecha, dict) else {k: fecha for k in DEDOS}

    def cadeia(o, z0, y0, comps, r, angs, nome):
        zz, yy, a = z0, y0, o
        rr = [r * 1.04, r * .94, r * .82, r * .70]
        eixo = np.cross(zz, yy)
        for i, L in enumerate(comps):
            if i:
                R = giro(eixo, angs[i - 1])
                zz, yy = R @ zz, R @ yy
            ult = i == len(comps) - 1
            b = a + zz * L
            Lm, k = L * 1000, 1000
            if ult:
                pc = _dedo_malha("g", 100 * garra, 100 * r * .86 * k / Lm)
                out.append(encaixa_dedo(pc, a, b, -yy, Lm / 100, garra))
            else:
                pc = _dedo_malha("f", 100, 100 * rr[i] * k / Lm * (1.08 if i else 1.0), 100 * rr[i] * .62 * k / Lm, 100 * rr[i + 1] * .98 * k / Lm)
                out.append(encaixa_dedo(pc, a, b, -yy, Lm / 100))
            out[-1].nome = nome
            a = b
        return a
    pontas = {}
    for n, ((cx, cy), ab, mt, fs, r) in DEDOS.items():
        R = giro(y, -ab * abre * (1 if lado > 0 else -1))
        zd = R @ z
        o = p0 + (x * cx + z * .30 - y * (cy - .03)) * s
        a3 = tr[n]
        pontas[n] = cadeia(o, unit(zd + y * math.tan(math.radians(mete * abs(cx) * 1.5)) * .4), y, [mt * s * .82] + [q * s * .98 for q in fs], r * s, a3, n)
    # polegar: sai do lado do carpo, virado para dentro
    op = p0 + (x * .40 + z * .10 + y * .06) * s
    zt = unit(z * math.cos(math.radians(48)) + x * math.sin(math.radians(48)) + y * math.sin(math.radians(polegar[0])) * .9)
    yt = unit(y * .55 - x * .85)
    yt = unit(yt - zt * (yt @ zt))
    pontas["Thumb"] = cadeia(op, zt, yt, [.52 * s, .46 * s, .42 * s], .132 * s, polegar[1:], "Thumb")
    return out, pontas


def encaixa_dedo(p, a, b, frente, s, est=1.0):
    B1 = base(np.asarray(b) - np.asarray(a), frente)
    loc = p.V * s / 1000
    return Osso(loc @ B1 + a, p.F, loc)


# ==========================================================================
# Ossos por curva: costela, chifre, clavícula (varredura, sem campo)
# ==========================================================================
def varre(pts, a, b, ref, n=40, passo=None, quina=2.4, torto=.0, sem=0, ponta0=.5, ponta1=.5, sulco=0.0, rug=.02, aneis=0.0):
    """Varre uma seção de meia medida a(s) (ao longo de ref) e b(s) pela curva pts (m). ref (3,) ou por ponto."""
    c = curva(np.asarray(pts, float) * 1000, passo or 6.0 * GROSSO) / 1000
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    L = s[-1]
    t = s / L
    a, b = (np.interp(t, np.linspace(0, 1, len(np.atleast_1d(v))), np.atleast_1d(v)) if np.ndim(v) else np.full(len(t), v) for v in (a, b))
    if np.ndim(ref) == 2:
        ref = np.stack([np.interp(t, np.linspace(0, 1, len(ref)), np.asarray(ref, float)[:, i]) for i in range(3)], 1)
    T, N_, B_ = quadro(c, ref)
    n = max(12, int(n / (GROSSO ** .5)))
    q = np.arange(n) * 2 * math.pi / n
    co, si = np.cos(q), np.sin(q)
    u, v = np.sign(co) * np.abs(co) ** (2 / quina), np.sign(si) * np.abs(si) ** (2 / quina)
    f = 1 - sulco * np.exp(-((q - math.pi * 1.5) / .5) ** 2)
    m0, m1 = min(a[0], b[0]) * ponta0, min(a[-1], b[-1]) * ponta1
    rs = np.sqrt(np.clip(1 - (1 - np.clip(s / max(m0, 1e-6), 0, 1)) ** 2, .02, 1)) * np.sqrt(np.clip(1 - (1 - np.clip((L - s) / max(m1, 1e-6), 0, 1)) ** 2, .02, 1))
    an = 1 + aneis * np.sin(s * 2 * math.pi / .045 + 2 * np.sin(s * 9)) * np.clip(1.1 - t * 1.5, 0, 1)
    X = c[:, None] + (N_[:, None] * (u * f)[None, :, None] * (a * rs * an)[:, None, None] + B_[:, None] * (v * f)[None, :, None] * (b * rs * an)[:, None, None])
    m = len(c)
    V = X.reshape(-1, 3)
    i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing="ij")
    A, Bq, Cq, D = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j
    F = np.concatenate([np.stack([A, Bq, Cq], -1).reshape(-1, 3), np.stack([A, Cq, D], -1).reshape(-1, 3)])
    V = np.vstack([V, c[:1], c[-1:]])
    k = np.arange(n)
    F = np.vstack([F, np.stack([np.full(n, m * n), (k + 1) % n, k], 1), np.stack([np.full(n, m * n + 1), (m - 1) * n + k, (m - 1) * n + (k + 1) % n], 1)])
    x = V[F[:, 0]] - V.mean(0)
    if np.einsum("ij,ij->i", x, np.cross(V[F[:, 1]] - V.mean(0), V[F[:, 2]] - V.mean(0))).sum() < 0:
        F = F[:, ::-1]
    r = np.repeat(np.minimum(a, b), n)
    r = np.r_[r, a[0], a[-1]]
    N = C.normais(V, F)
    G = (V * 1000 + sem * 137.0).astype(np.float32)
    dz = rug * r * (1.4 * ruido(G, 150, 1) + .8 * ruido(G, 55, 2) + .35 * ruido(G, 22, 3))
    V = V + N * dz[:, None]
    ang = np.r_[np.tile(q, m), 0, 0]
    loc = np.stack([np.cos(ang) * r, np.sin(ang) * r, np.r_[np.repeat(s, n), 0, L]], 1)
    o = Osso(V, F, loc)
    o.t = np.r_[np.repeat(t, n), 0, 1]
    return o


# ==========================================================================
# Crânio de gente (do Lacaio), com a mandíbula solta
# ==========================================================================
def _cranio_sup(P):
    q = K._esp(P)
    d = une(30, el(q, (0, 8, 0), (67.5, 84, 68)), el(q, (0, -42, -3), (50, 46, 54)))
    d = smin(d, el(q, (25, 30, 2), (45, 50, 46)), 30)
    d = smin(d, el(q, (0, 56, -10), (48, 37, 36)), 26)
    d = smin(d, el(q, (30, 2, -36), (32, 36, 24)), 16)
    d = smin(d, el(q, (0, 6, -42), (34, 44, 22)), 14)
    d = cava(d, el(q, (92, -38, -14), (39, 50, 44)), 5)
    d = cava(d, el(q, (112, 14, 6), (46, 74, 44)), 6)
    face = une(14, el(q, (0, -62, -46), (30, 30, 34)), el(q, (0, -66, -82), (31, 30, 18)))
    face = smin(face, el(q, (24, -72, -70), (17, 16, 16)), 12)
    maca = une(9, el(q, (47, -72, -60), (14, 12, 12)), cap(q, (47, -72, -62), (27, -82, -76), 9, 7))
    d = smin(d, smin(face, maca, 10), 12)
    d = cava(d, el(q, (67, -34, -48), (21, 28, 40)), 7)
    d = smin(d, nuvem(q, *K._parede()), 5)
    d = smin(d, tubo(q, [(46, -77, -13, 5.4), (51.5, -71, -28, 5.0), (52, -69, -44, 5.4), (49, -72, -58, 7.5)]), 5)
    d = smin(d, haste(q, [(50, -68, -58, 7.4, 4.6), (60.5, -52, -56, 6.4, 3.9), (66, -32, -54.5, 5.6, 3.6), (66, -12, -53, 5.6, 3.6), (58, 2, -50, 6, 4.4)], ref=(0, 0, 1)), 4)
    d = smin(d, tubo(q, [(6, -88.5, -18, 8), (19, -88.5, -11.5, 8.6), (35, -83, -10.5, 7.6), (47.5, -76, -17, 6)]), 12)
    d = smin(d, tubo(q, [(0, -86, -20, 7.0), (0, -86.5, -32, 5.2), (0, -91, -44, 4.4), (0, -95, -50, 3.2)]), 7)
    d = smin(d, tubo(q, [(9, -83, -28, 4.0), (12.5, -80, -48, 4.2), (16, -80, -66, 5.0)]), 6)
    d = smin(d, tubo(q, [(53, 18, -46, 13), (52, 16, -66, 9.5), (50, 13, -78, 5)]), 10)
    ts = np.linspace(-1, 1, 120)
    x, y = K.arcada(ts, 28.5, -92.0, -44.0)
    d = smin(d, nuvem(P, np.stack([x, y, np.full(120, -91.0)], 1), np.full(120, 6.4)), 6)
    d = smin(d, el(q, (0, -62, -84), (24, 26, 8)), 6)
    d = cava(d, el(q, (27, -98, -67), (9, 10, 11)), 7)
    d = cava(d, K.orbitas(q), 1.8)
    d = cava(d, K.nariz(q), 1.4)
    return cava(d, el(q, (0, 8, 2), (52, 66, 52)), 3)                          # oco: a luz cabe dentro


def _mand(P):
    q = K._esp(P)
    corpo = [(-47.5, -14, -115, 11.5, 5.4), (-43, -36, -122, 13, 6.4), (-30, -66, -127, 14, 7), (-13, -82, -130, 15.5, 7.2), (0, -85, -131, 16, 7.4)]
    corpo = corpo + [(-a, b, c, d, e) for a, b, c, d, e in corpo[-2::-1]]
    d = haste(P, corpo, ref=(0, 0, 1), quina=2.5)
    d = smin(d, une(8, el(q, (0, -88, -136), (15, 7.5, 9)), el(q, (14, -84.5, -139), (9, 7.5, 6.5))), 13)
    s_ = []
    for u in np.linspace(-1, 1, 36):
        for w in np.linspace(0, 1, 56):
            z = -115 + w * (60 + (-7.0 * (1 - abs(u)) ** .8 if w > .9 else 0)) + 17 * max(u, 0) ** 2.4 * (1 - w) ** 2
            s_.append((48.5 + 5.0 * w + 1.2 * u * w + 1.5 * (1 - w) ** 2 * max(u, 0), -12 + 9.0 * w + u * (17.5 - 3.0 * math.sin(math.pi * w)), z, 3.6 + 1.6 * (1 - w)))
    s_ = np.array(s_)
    d = smin(d, nuvem(q, s_[:, :3], s_[:, 3]), 6)
    d = smin(d, el(q, (53, 5, -53), (9, 5, 5)), 5)
    ts = np.linspace(-1, 1, 120)
    x, y = K.arcada(ts, 27.0, -89.0, -42.0)
    return smin(d, nuvem(P, np.stack([x, y, np.full(120, -118.0)], 1), np.full(120, 5.8)), 6)


def _dentes_sup(P):
    return K._dentes(K._esp(P), -92, -106.5, 29.5, -95.0, -44.0, (8.6, 6.8, 7.8, 7.2, 7.0, 10.0, 9.6), 3.6)


def _dentes_inf(P):
    return K._dentes(K._esp(P), -118, -104.6, 28.4, -92.4, -43.0, (5.6, 6.0, 7.0, 7.2, 7.2, 11.0, 10.4), 3.4)


def cranio(vox=1.0):
    fs = lambda P: smin(_cranio_sup(P), _dentes_sup(P), 1.0)  # noqa: E731
    fi = lambda P: smin(_mand(P), _dentes_inf(P), 1.0)  # noqa: E731
    V, F = molde("cranio_sup2", fs, (-80, -110, -116), (80, 104, 76), vox)
    W, G = molde("mand2", fi, (-66, -110, -154), (66, 20, -38), vox)
    return (Peca(V, F, dente=liso(1.2, .2, _dentes_sup(V.astype(np.float32)))), Peca(W, G, dente=liso(1.2, .2, _dentes_inf(W.astype(np.float32)))))


EIXO_MAND = np.array([0, 5, -53.0])


def abre_boca(pm, graus, avanca=0.0):
    """Roda a mandíbula em volta dos côndilos."""
    V = (pm.V - EIXO_MAND) @ giro((1, 0, 0), graus).T + EIXO_MAND + [0, -avanca, 0]
    return Peca(V, pm.F, dente=pm.dente)


# ==========================================================================
# Crânio de auroque
# ==========================================================================
def _boi_sup(P):
    """Descanso em mm: testa para cima (+z), focinho para a frente (-y). Do focinho à nuca, cerca de 520."""
    q = K._esp(P)
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    # testa larga, um pouco côncava; nuca reta entre os chifres
    d = haste(P, [(0, 118, 6, 74, 48), (0, 70, 8, 88, 58), (0, 10, 4, 84, 58), (0, -50, -8, 70, 54), (0, -120, -26, 56, 44), (0, -190, -42, 47, 34), (0, -240, -54, 41, 25)], ref=(1, 0, 0), quina=2.7)
    d = smin(d, haste(P, [(-92, 112, 40, 22, 26), (0, 122, 48, 24, 24), (92, 112, 40, 22, 26)], ref=(0, 0, 1)), 18)        # crista da nuca
    d = smin(d, cap(q, (70, 104, 38), (120, 108, 42), 34, 31), 14)                                                   # raiz do chifre
    d = cava(d, el(q, (0, 10, 82), (62, 80, 28)), 22)                                                              # testa côncava
    # sobrancelha e aro da órbita, saltados para fora
    oc = np.array([82, -34, 24.0])
    od = unit([.60, -.55, .58])
    d = smin(d, el(q, oc - 34 * od, (40, 42, 38)), 16)                             # a órbita assenta em osso cheio
    R = eixos(od, (0, 0, 1))
    tt = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    aro = oc + 4 * od + 33 * (np.cos(tt)[:, None] * R[0] + np.sin(tt)[:, None] * R[1])
    d = smin(d, nuvem(q, aro, 9 + 6 * np.clip(np.cos(tt), 0, 1), k=3), 12)
    d = smin(d, tubo(q, [(26, -96, 28, 11), (42, -62, 52, 14), (62, -14, 64, 14), (92, 30, 46, 12)]), 14)
    # fossa atrás da órbita e arco da bochecha
    d = cava(d, el(q, (112, 60, -8), (44, 40, 34)), 9)
    d = smin(d, haste(q, [(84, -62, -34, 14, 8), (100, -30, -30, 12, 7), (106, 20, -26, 10, 6.5), (100, 66, -20, 11, 8), (84, 92, -14, 14, 12)], ref=(0, 0, 1)), 7)
    # maxila funda com a fileira de molares
    d = smin(d, haste(q, [(46, 10, -44, 30, 16), (50, -50, -56, 34, 17), (46, -120, -62, 27, 15), (36, -180, -64, 18, 12)], ref=(0, 0, 1)), 14)
    d = smin(d, haste(q, [(74, -48, -36, 9, 9), (62, -96, -46, 9, 9), (50, -128, -50, 7, 7)], ref=(0, 0, 1)), 12)         # quina da face
    d = smin(d, el(q, (0, 90, -30), (46, 44, 34)), 16)
    d = smin(d, el(q, (24, 142, -22), (17, 20, 17)), 8)                                                           # côndilos da nuca
    # pré-maxila: duas pás que se juntam na ponta
    d = smin(d, haste(q, [(40, -200, -52, 12, 9), (37, -262, -64, 12, 9), (27, -316, -78, 10, 13), (16, -338, -84, 7, 13)], ref=(0, 0, 1)), 9)
    # nariz aberto, com os dois ossos do nariz por cima
    d = cava(d, el(q, (0, -262, -40), (28, 78, 34), eixos((0, .20, 1))), 6)
    d = cava(d, el(q, (0, -308, -78), (9, 34, 30)), 4)
    d = smin(d, haste(q, [(11, -130, 15, 13, 7), (12, -190, -4, 12, 6), (11, -232, -18, 8, 5), (8, -262, -28, 3, 3)], ref=(1, 0, 0)), 5)
    d = cava(d, smax(np.hypot(*(((q - v3(oc)) @ R[:2].T.astype(np.float32)).T)) - 29, -((q - v3(oc)) @ v3(od)) - 46, 8), 4)          # o vão do olho
    d = cava(d, el(q, (60, -118, -34), (7, 12, 7)), 5)                                                           # furo da face
    return d


def _boi_dentes(q, z0, z1, xs):
    d = np.full(len(q), 60.0, np.float32)
    for i in range(6):
        y0 = 4 - i * 27
        w = 13 - (i > 2) * 2.5
        c = np.array([np.interp(y0, [-140, 0], xs), y0, (z0 + z1) / 2])
        h = abs(z1 - z0) / 2 + 2 * (i % 2)
        t = caixa(q, c, (11 - (i > 2) * 2, w - 1, h), 4)
        t = cava(t, cap(q, c + [12, 0, -40], c + [12, 0, 40], 3.2), 2)
        d = np.minimum(d, t)
    return d


def _boi_mand(P):
    q = K._esp(P)
    d = haste(q, [(12, -318, -128, 13, 12), (25, -270, -130, 16, 12), (34, -200, -134, 21, 13), (46, -110, -142, 29, 14), (60, -20, -146, 36, 14), (72, 40, -134, 36, 13)], ref=(0, 0, 1), quina=2.5)
    d = smin(d, haste(q, [(72, 46, -136, 30, 12), (80, 62, -92, 31, 10), (86, 62, -50, 24, 9), (90, 56, -26, 18, 10)], ref=(0, 1, 0), quina=2.5), 14)
    d = smin(d, tubo(q, [(82, 34, -52, 8), (84, 26, -26, 7), (85, 32, -8, 5)]), 8)
    return smin(d, el(q, (0, -312, -128), (22, 26, 11)), 10)


def _boi_incis(P):
    """Dentes da frente de baixo, compridos e gastos em bico."""
    q = K._esp(P)
    d = np.full(len(q), 60.0, np.float32)
    for x, y, L, r, t in ((8, -336, 46, 8.5, .1), (23, -331, 44, 8, .25), (35, -318, 50, 9, .45)):
        d = np.minimum(d, haste(q, [(x, y + 6, -124, r, r * .8), (x + 2 * t, y - 8, -124 + L * .5, r * .95, r * .65), (x + 5 * t, y - 15, -124 + L, r * .35, r * .3)], ref=(1, 0, 0)))
    return d


def cranio_boi(vox=1.8):
    ds = lambda P: _boi_dentes(K._esp(P), -72, -106, (38, 50))  # noqa: E731
    di = lambda P: smin(_boi_dentes(K._esp(P), -122, -96, (36, 50)), _boi_incis(P), 1)  # noqa: E731
    V, F = molde("boi_sup", lambda P: smin(_boi_sup(P), ds(P), 1.5), (-160, -370, -120), (160, 170, 90), vox, relevo=2.0)
    W, G = molde("boi_mand", lambda P: smin(_boi_mand(P), di(P), 1.5), (-110, -370, -196), (110, 110, 10), vox, relevo=2.0)
    return (Peca(V, F, dente=liso(2.5, .5, ds(V.astype(np.float32)))), Peca(W, G, dente=liso(2.5, .5, di(W.astype(np.float32)))))


# ==========================================================================
# Um morto inteiro (adulto), agarrado ao rei
# ==========================================================================
def ik(a, alvo, polo, L1, L2):
    """Junta do meio e ponta: dois ossos de L1 e L2 que vão de a até alvo, dobrados para o lado do polo."""
    a, alvo = np.asarray(a, float), np.asarray(alvo, float)
    v = alvo - a
    D = np.linalg.norm(v)
    d = v / D
    D = np.clip(D, abs(L1 - L2) * 1.15 + .01, (L1 + L2) * .985)
    x = (L1 ** 2 - L2 ** 2 + D ** 2) / (2 * D)
    p = np.asarray(polo, float)
    p = unit(p - d * (p @ d))
    return a + d * x + p * math.sqrt(max(L1 ** 2 - x ** 2, 0)), a + d * D


def morto(espinha, frente, bracos=None, pernas=None, olhar=None, topo=(0, 0, 1), h=1.12, boca=16, forte=1.15, costelas=True):
    """espinha = pontos da bacia à nuca; frente = para onde o peito olha (um vetor por ponto ou só um).
    bracos[lado] = (alvo do punho, polo do cotovelo, dedos, dorso, fecha); pernas[lado] = (alvo do tornozelo, polo do joelho, ponta do pé)."""
    out = []
    c = curva(np.asarray(espinha, float) * 1000, 3) / 1000
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    # comprimento de gente: corta ou estica para 0,60 h (da bacia ao alto do peito e pescoço)
    alvo = .62 * h
    c = c[0] + (c - c[0]) * (alvo / s[-1])
    s = s * alvo / s[-1]
    t = s / s[-1]
    f = np.atleast_2d(np.asarray(frente, float))
    f = np.stack([np.interp(t, np.linspace(0, 1, len(f)), f[:, k]) for k in range(3)], 1) if len(f) > 1 else np.repeat(f, len(c), 0)

    def em(u):
        p = np.array([np.interp(u, t, c[:, k]) for k in range(3)])
        d = unit(np.array([np.interp(min(u + .05, 1), t, c[:, k]) - np.interp(max(u - .05, 0), t, c[:, k]) for k in range(3)]))
        y = -np.array([np.interp(u, t, f[:, k]) for k in range(3)])
        y = unit(y - d * (y @ d))
        return p, np.stack([np.cross(y, d), y, d], 1)
    n = 15
    for i in range(n):
        u = (i + .5) / n
        p, R = em(u)
        out.append(poe(vertebra(35, 35, 16), p, R, alvo / n / .0385 * (1.0 if u < .8 else .92)))
    p, R = em(0)
    out.append(poe(bacia(), p - R[:, 2] * .012 * h, R @ euler(x=12), h * 1.04, orig=(0, 0, 978)))
    quad = {l: p - R[:, 2] * .012 * h + R @ euler(x=12) @ ((J["quadril"] * A3(l, 1, 1) - A3(0, 0, 978)) * h * 1.04 / 1000) for l in (1, -1)}
    if costelas:
        for k, (u, W, D, q) in enumerate(((.36, .112, .135, .50), (.44, .124, .170, .42), (.52, .130, .190, .36), (.60, .128, .190, .30), (.68, .115, .170, .24), (.76, .090, .130, .18))):
            p, R = em(u)
            X_, Y_, Z_ = R.T
            fr = unit(-Y_ - Z_ * q)
            up = np.cross(X_, fr)
            for l in (1, -1):
                x = X_ * l
                pts = [p + x * .018 * h, p + x * W * .55 * h - fr * .035 * h, p + x * W * .93 * h + fr * .25 * D * h, p + x * W * h + fr * .55 * D * h, p + x * W * .8 * h + fr * .9 * D * h, p + x * (.05 if k else .06) * h + fr * 1.12 * D * h]
                out.append(varre(pts, A3(.007, .010, .011, .011, .011, .009) * h * forte, A3(.006, .006, .0055, .0055, .006, .006) * h * forte, up, 16, passo=6, sem=k * 3 + l, rug=.04))
        p, R = em(.60)
        q0 = p - R[:, 1] * .205 * h + R[:, 2] * .055 * h
        out.append(varre([q0 + R[:, 2] * .03 * h, q0 - R[:, 2] * .05 * h, q0 - R[:, 2] * .14 * h], A3(.022, .017, .012) * h, A3(.008, .007, .006) * h, R[:, 0], 16, passo=6, rug=.04))
    p, R = em(.80)
    X_, Y_, Z_ = R.T
    om = {l: p + X_ * l * .172 * h - Y_ * .03 * h for l in (1, -1)}
    for l in (1, -1):
        e = escapula() if l > 0 else escapula().espelho()
        out.append(poe(e, om[l] - X_ * l * .024 * h, R @ euler(z=-28 * l), h))
        out.append(varre([p + X_ * l * .02 * h - Y_ * .115 * h, p + X_ * l * .09 * h - Y_ * .10 * h + Z_ * .012 * h, om[l] + Z_ * .035 * h], .0075 * h * forte, .0065 * h * forte, Z_, 12, passo=5, rug=.04))
    for l, b in (bracos or {}).items():
        alvo_, polo, dd, dorso, fecha = b
        co, pu = ik(om[l], alvo_, polo, .240 * h, .238 * h)
        w = lambda q: q if l > 0 else q.espelho()  # noqa: E731
        fl = -unit(co - (om[l] + pu) / 2 + 1e-5)
        out.append(encaixa(w(umero()), om[l], co, fl, h, forte, largo=1.08))
        out.append(encaixa(w(ulna()), co, pu, fl, h, forte, largo=1.08))
        out.append(encaixa(w(radio()), co, pu, fl, h, forte, largo=1.08))
        out += mao(pu, dd, dorso, .088 * h, fecha, 1.4, (25, 25, 25), l, garra=.72)[0]
    for l, b in (pernas or {}).items():
        alvo_, polo, ponta_ = b
        jo, to = ik(quad[l], alvo_, polo, .383 * h, .415 * h)
        w = lambda q: q if l > 0 else q.espelho()  # noqa: E731
        fl = unit(jo - (quad[l] + to) / 2 + 1e-5)
        for q, a_, b_ in ((femur(), quad[l], jo), (tibia(), jo, to), (fibula(), jo, to), (patela(), jo, to)):
            out.append(encaixa(w(q), a_, b_, fl, h, forte, largo=1.08))
        y = -unit(ponta_)
        z = unit(unit(jo - to) - y * (unit(jo - to) @ y))
        out.append(poe(w(pe()), to, np.stack([np.cross(y, z), y, z], 1), h))
    # cabeça
    p, R = em(1.0)
    y = -unit(olhar if olhar is not None else -R[:, 1])
    z = np.asarray(topo, float)
    z = unit(z - y * (z @ y))
    Rh = np.stack([np.cross(y, z), y, z], 1)
    a, b = cranio()
    b = abre_boca(b, boca)
    ch = p + Rh @ (A3(0, -22, 80) * h / 1000)
    for q in (a, b):
        out.append(poe(q, ch, Rh, h * 1.04, (0, 0, 0)))
    for o in out:
        o.nome = "gente"
    return out, dict(om=om, quad=quad, cab=(ch, Rh))


# ==========================================================================
# Pé de bicho pesado: o tarso do Lacaio com metatarsos e dedos grossos
# ==========================================================================
_RAIOS = [  # base, cabeça do metatarso, ponta (mm, no descanso), raio
    ((158, -66, 32), (138, -136, 16), (133, -192, 6), 12.5), ((168, -72, 35), (159, -144, 16), (157, -200, 6), 10),
    ((178, -72, 34), (179, -142, 15), (181, -196, 6), 9.5), ((188, -66, 29), (199, -134, 14), (205, -184, 6), 9.2), ((197, -56, 23), (217, -120, 13), (227, -165, 6), 9.0)]


def pe_bruto():
    V, F = molde("tarso", lambda P: smax(O.pe(P), -80 - P[:, 1], 4), (126, -86, -4), (224, 58, 98), 1.0)
    Vs, Fs, n = [V], [F], len(V)
    for a, m, b, r in _RAIOS:
        a, m, b = (np.array(q, float) for q in (a, m, b))
        meio = m + (b - m) * .46 + [0, 0, 3]
        for p, q, tipo, r0, r1 in ((a, m, "f", r, r * 1.02), (m, meio, "f", r * .98, r * .86), (meio, b, "g", r * .92, 0)):
            L = np.linalg.norm(q - p)
            k = 100 / L
            o = _dedo_malha("g", 100, r0 * k) if tipo == "g" else _dedo_malha("f", 100, r0 * k, r0 * .66 * k, r1 * k)
            w = (o.V / k) @ base(q - p, (0, -.2, 1)) + p
            Vs.append(w)
            Fs.append(o.F + n)
            n += len(w)
    return Peca(np.vstack(Vs), np.vstack(Fs), J["tornozelo"], J["tornozelo"] - [0, 0, 60], (0, -1, 0))


# ==========================================================================
# Crânio do colosso: arquitetura de gorila velho com cara de morto
# ==========================================================================
def _bruto_sup(P):
    q = K._esp(P)
    d = une(26, el(q, (0, 22, -2), (62, 82, 50)), el(q, (0, -34, -12), (50, 46, 38)))
    d = smin(d, el(q, (0, 70, -20), (58, 36, 36)), 24)
    d = smin(d, el(q, (0, 6, -44), (36, 50, 24)), 14)
    # crista do meio e crista da nuca: onde se prende o músculo da mandíbula
    d = smin(d, haste(P, [(0, -48, 28, 7, 5), (0, -10, 46, 12, 5.5), (0, 40, 56, 16, 6), (0, 84, 40, 17, 7), (0, 108, 8, 13, 9)], ref=(0, .2, 1), quina=2.4), 11)
    d = smin(d, haste(q, [(0, 108, 8, 13, 9), (34, 96, -4, 12, 8), (60, 66, -26, 10, 8), (66, 40, -44, 9, 8)], ref=(0, .7, .6)), 9)
    d = cava(d, el(q, (98, -30, -14), (42, 40, 40)), 8)                                    # têmpora funda
    # viseira: a arcada inteira num só rolo, mais baixa no meio
    d = smin(d, tubo(q, [(0, -90, -19, 9), (14, -95, -14, 11), (34, -93, -7, 12.5), (54, -82, -11, 11), (64, -70, -26, 8.5)]), 9)
    # focinho
    f = une(14, el(q, (0, -78, -52), (30, 34, 34)), el(q, (0, -92, -80), (37, 36, 22)))
    f = smin(f, tubo(q, [(27, -112, -88, 11), (24, -104, -66, 9), (16, -94, -46, 7)]), 8)       # raiz do canino
    d = smin(d, f, 12)
    d = smin(d, tubo(q, [(0, -90, -22, 7), (0, -96, -36, 6), (0, -104, -47, 4)]), 6)
    # maçã larga e arco solto
    d = smin(d, tubo(q, [(64, -70, -26, 8), (66, -72, -44, 9.5), (56, -82, -62, 11), (38, -92, -72, 10)]), 9)
    d = smin(d, haste(q, [(62, -72, -54, 13, 8), (80, -48, -54, 11, 6), (87, -18, -50, 9, 5.5), (82, 14, -46, 9, 6), (64, 34, -44, 11, 9)], ref=(0, 0, 1)), 7)
    d = smin(d, nuvem(q, *K._parede()), 6)
    d = smin(d, tubo(q, [(56, 34, -46, 13), (54, 32, -66, 9), (52, 28, -76, 5)]), 9)
    ts = np.linspace(-1, 1, 120)
    x, y = K.arcada(ts, 34, -122.0, -46.0)
    d = smin(d, nuvem(P, np.stack([x, y, np.full(120, -92.0)], 1), np.full(120, 9.0)), 8)
    d = smin(d, el(q, (0, -82, -86), (28, 38, 10)), 8)
    o = q.copy()                                                                     # olhos caídos para o meio, zangados
    o[:, 0], o[:, 2] = q[:, 0] - 2, q[:, 2] + 3 - .30 * (q[:, 0] - 33)
    o[:, 1] = q[:, 1] + 3
    d = cava(d, K.orbitas(o), 3)
    n = q.copy()
    n[:, 0], n[:, 1], n[:, 2] = q[:, 0] / 1.28, q[:, 1] + 14, q[:, 2] + 1
    d = cava(d, K.nariz(n), 2)
    d = cava(d, el(q, (0, 22, -4), (46, 62, 34)), 3)
    return d


def _bruto_mand(P):
    q = K._esp(P)
    c = [(-64, 0, -118, 17, 8), (-58, -34, -126, 19, 9), (-42, -80, -133, 21, 10), (-20, -108, -138, 24, 11), (0, -114, -140, 25, 12)]
    c = c + [(-a, b, z, d, e) for a, b, z, d, e in c[-2::-1]]
    d = haste(P, c, ref=(0, 0, 1), quina=2.6)
    d = smin(d, une(10, el(q, (0, -120, -154), (22, 11, 12)), el(q, (24, -114, -156), (13, 11, 10))), 14)
    s_ = []
    for u in np.linspace(-1, 1, 36):
        for w in np.linspace(0, 1, 50):
            z = -122 + w * 68 + 14 * max(u, 0) ** 2.4 * (1 - w) ** 2
            s_.append((65 + 5 * w + 4 * (1 - w) ** 2 * max(u, 0), 6 + 12 * w + u * (27 - 6 * math.sin(math.pi * w)), z, 5.5 + 2.5 * (1 - w)))
    s_ = np.array(s_)
    d = smin(d, nuvem(q, s_[:, :3], s_[:, 3]), 8)
    ts = np.linspace(-1, 1, 120)
    x, y = K.arcada(ts, 33, -119.0, -40.0)
    return smin(d, nuvem(P, np.stack([x, y, np.full(120, -118.0)], 1), np.full(120, 8.5)), 8)


def _bruto_ds(P):
    return K._dentes(K._esp(P), -94, -111, 34.5, -126.0, -46.0, (12.5, 10.0, 13.5, 11, 11, 13, 13), 5.0, .6)


def _bruto_di(P):
    return K._dentes(K._esp(P), -122, -108, 33, -122.0, -42.0, (9, 9.5, 13, 11, 11, 14, 14), 4.8, .6)


def cranio_colosso(vox=1.0):
    V, F = molde("bruto_sup", lambda P: smin(_bruto_sup(P), _bruto_ds(P), 1.0), (-100, -142, -118), (100, 128, 82), vox)
    W, G = molde("bruto_mand", lambda P: smin(_bruto_mand(P), _bruto_di(P), 1.0), (-84, -142, -176), (84, 50, -46), vox)
    ds, di = liso(1.4, .2, _bruto_ds(V.astype(np.float32))), liso(1.4, .2, _bruto_di(W.astype(np.float32)))

    def gente(Q):                                              # menos macaco: focinho curto, crista baixa
        x, y, z = Q.astype(float).T
        y = np.where(y < -84, -84 + (y + 84) * .62, y)
        return np.stack([x, y, np.where(z > 46, 46 + (z - 46) * .35, z)], 1)
    return Peca(gente(V), F, dente=ds), Peca(gente(W), G, dente=di)
