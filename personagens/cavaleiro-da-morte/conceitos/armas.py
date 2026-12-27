"""As quatro armas do Cavaleiro da Morte, em conceito: formas por função, para reaproveitar no modelo final.

    LACAIO_CACHE=<pasta> python3 armas.py --trab <pasta de trabalho> [--arma espada machado lanca maca] [--so solo mao jogo folha]
    ... armas.py --trab <pasta> --so cmp guarda eg_mao eg_jf eg_jc     # a espada grande; depois --so folha_grande

Cada arma nasce em mm: origem no meio da pega da mão direita, +Z ao longo da haste (para o lado do polegar), gume em X, chapa
em Y. O escudo: origem no antebraço, face de fora em -Y, +Z para cima. `ARMAS[nome]()` devolve um `Conjunto` de peças por
material, que `leva(figura, R, t)` põe em qualquer lugar. Grava só `armas.jpg` e
`espada_grande.jpg` (esta usa o modelo pintado e a pose parada de `animar.py`).
"""
import argparse
import math
import pathlib
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import cavalo as K  # noqa: E402
import campo as C  # noqa: E402
import panos as T  # noqa: E402
import pecas as P  # noqa: E402
from campo import caixa, cap, cava, curva, el, gauss, haste, liso, ruido, smax, smin, v3  # noqa: E402,F401
from cavalo import poligono, unit  # noqa: E402
from forja import Carta, chapa, forma, junta, peca, rebite, tubo  # noqa: E402

A3 = lambda *p: np.array(p, float)  # noqa: E731


# --------------------------------------------------------------------------
# Conjunto: as peças de uma arma
# --------------------------------------------------------------------------
class Conjunto:
    def __init__(s, alto, baixo):
        s.pecas, s.ossos, s.crina, s.brasas = [], [], [], []
        s.alto, s.baixo = alto, baixo                                  # mm, para enquadrar

    def poe(s, p, mat, tom=.3):
        s.pecas.append((p, mat, tom))

    def osso(s, p, tom=.2, dente=None):
        s.ossos.append((p, tom, dente))

    def leva(s, f, R=np.eye(3), t=(0, 0, 0)):
        """Põe tudo na figura `f` por R e t (m). A crina cai na vertical do mundo."""
        R, t = np.asarray(R, float), np.asarray(t, float)
        for p, mat, tom in s.pecas:
            f.solta(p, mat, R, t, tom)
        for p, tom, dente in s.ossos:
            f.ossos.append(K.Osso(p.V / 1000 @ R.T + t, p.F, p.V[:, [0, 1, 2]] / 1000, dente, tom))
        for faz in s.crina:
            V, F, at = faz(R, t)
            f.soltos.append(("crina_arma", V, F, "crina", at))
        for p, w in s.brasas:
            f.luzes.append((np.asarray(p, float) / 1000 @ R.T + t, w, .012))


def _pele(d, P_, forte=1.0):
    """Superfície de forja: leve ondulação de martelo."""
    return d + forte * (.35 * ruido(P_, 60, 31) + .16 * ruido(P_, 22, 32))


@peca
def punho_couro(z0, z1, a, b, passo=13.0, sem=0):
    """Tira de couro enrolada em espiral, com a beira de cada volta por cima da outra."""
    def f(P):
        z, an = P[:, 2], np.arctan2(P[:, 1], P[:, 0])
        u = ((z + (an / (2 * math.pi)) * passo + .8 * ruido(P, 40, 4 + sem)) / passo) % 1.0
        r = np.hypot(P[:, 0] / a, P[:, 1] / b)
        k = 1.5 * u - 1.3 * np.exp(-((u - 1) / .035) ** 2) - 1.0 * np.exp(-(u / .035) ** 2)
        return np.maximum((r - 1) * min(a, b) - k + .35 * ruido(P, 9, 6 + sem), np.maximum(z0 - z, z - z1)).astype(np.float32)

    def q(P):
        z, an = P[:, 2], np.arctan2(P[:, 1], P[:, 0])
        u = ((z + (an / (2 * math.pi)) * passo) / passo) % 1.0
        return .15 + .75 * gauss(u - .85, .16), np.zeros(len(P))
    m = max(a, b) + 8
    return f, q, (-m, -m, z0 - 4), (m, m, z1 + 4), 1.0


@peca
def cabo(z0, z1, a, b, sem=0):
    """Haste de freixo de seção oval, quase direita, enegrecida."""
    def f(P):
        r = np.hypot(P[:, 0] / a, P[:, 1] / b)
        an = np.arctan2(P[:, 1], P[:, 0])
        d = (r - 1 - .025 * np.cos(8 * an)) * min(a, b) + .5 * ruido(P, (12, 12, 160), 3 + sem)
        return np.maximum(d, np.maximum(z0 - P[:, 2], P[:, 2] - z1)).astype(np.float32)
    m = max(a, b) + 6
    return f, lambda P: (.15 + .5 * liso(.6, 1.8, ruido(P, (20, 20, 160), 3 + sem)), np.zeros(len(P))), (-m, -m, z0 - 4), (m, m, z1 + 4), 1.8


@peca
def anel(z, a, b, alto, grosso):
    """Braçadeira de ferro: aro com beira dobrada em cima e em baixo."""
    def f(P):
        r = (np.hypot(P[:, 0] / a, P[:, 1] / b) - 1) * min(a, b)
        h = np.abs(P[:, 2] - z)
        d = smax(r - grosso, h - alto / 2, 2.5)
        d = smin(d, np.hypot(r - grosso, h - alto / 2 + 3) - 3.4, 2)
        return _pele(d, P, .7).astype(np.float32)
    m = max(a, b) + grosso + 8
    return f, lambda P: (liso(alto / 2 - 9, alto / 2 - 2, np.abs(P[:, 2] - z)), np.zeros(len(P))), (-m, -m, z - alto / 2 - 8), (m, m, z + alto / 2 + 8), 1.2


# --------------------------------------------------------------------------
# 1a. Primeira espada, 1,12 m: trocada pela grande (abaixo); fica só para a comparação de `espada_grande.jpg`
# --------------------------------------------------------------------------
@peca
def espada_lamina():
    """Lâmina larga de dois gumes, quase direita, ponta curta. O vão central leva a brasa."""
    TOPO = 985
    ZK, WK = [60, 84, 104, 250, 600, 840, 905, 950, TOPO], [18, 26, 46, 45, 42, 38.5, 30, 17, .5]
    MOSSAS = [(1, 322, 7, 9), (-1, 505, 5, 7), (1, 688, 10, 12), (-1, 760, 5, 6), (1, 790, 4, 6)]

    def larg(P):
        z = P[:, 2]
        w = PchipInterpolator(ZK, WK)(np.clip(z, ZK[0], TOPO)).astype(np.float32)
        for s, zm, fundo, r in MOSSAS:
            u = (z - zm) / r
            w = w - fundo * np.clip(1 - np.where(u > 0, u * .55, -u * 1.5), 0, 1) * (P[:, 0] * s > 0)
        return w

    def f(P):
        z, x, y = P[:, 2], np.abs(P[:, 0]), np.abs(P[:, 1])
        w = larg(P)
        c = np.interp(z, [60, 600, 940, TOPO], [6.6, 5.6, 4.2, 1.5])
        g = w - x
        t = np.minimum(c, .75 + np.clip(g, 0, 99) * .30)                                  # bisel claro do gume
        vao = liso(600, 480, z)
        t = t - 3.1 * vao * (1 - liso(8.5, 13, x))
        d = np.maximum((y - t) * .96, -g * .9)
        return np.maximum(_pele(d, P, .35), 60 - z).astype(np.float32)

    def q(P):
        g = larg(P) - np.abs(P[:, 0])
        return np.maximum(liso(17.5, 15.5, g), .35 * gauss(np.abs(P[:, 0]) - 12.5, 1.8) * liso(600, 500, P[:, 2])), np.zeros(len(P))
    return f, q, (-54, -14, 54), (54, 14, TOPO + 6), 1.0


@peca
def espada_guarda():
    """Ferradura gasta: aberta para a ponta, sulco e furos de cravo. Os braços sobem encostados à lâmina: nunca faz cruz."""
    ARCO = [(-64, 0, 252, 11, 9), (-86, 0, 214, 15, 10), (-92, 0, 170, 18, 11), (-78, 0, 126, 20.5, 12), (-44, 0, 98, 23, 13), (0, 0, 88, 25, 14.5),
            (44, 0, 98, 23, 13), (78, 0, 126, 20.5, 12), (92, 0, 170, 18, 11), (86, 0, 214, 15, 10), (64, 0, 252, 11, 9)]
    c = curva(ARCO, 1.0)
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1))]
    furos = [c[np.argmin(np.abs(s_ / s_[-1] - u)), :3] for u in (.13, .215, .30, .70, .785, .87)]

    def f(P):
        d = haste(P, ARCO, ref=(0, .001, 1), quina=4.2, passo=1.0)
        i = C.cKDTree(c[:, :3]).query(P, workers=C.FIOS)[1]
        rad = np.linalg.norm((P - c[i, :3])[:, [0, 2]], axis=1)
        som = np.abs(np.linspace(-1, 1, len(c))[i])
        d = d + 3.0 * gauss(rad, 4.0) * liso(.10, .20, som) * liso(.92, .80, som)         # sulco dos cravos
        for p in furos:
            q = P - v3(p)
            d = smax(d, -np.maximum(np.maximum(np.abs(q[:, 0]) - 3.8, np.abs(q[:, 2]) - 3.8), -99), 1.0)
        d = smin(d, caixa(P, (0, 0, 80), (31, 13, 12), 5), 8)
        return _pele(d, P).astype(np.float32)

    def q(P):
        i = C.cKDTree(c[:, :3]).query(P, workers=C.FIOS)[1]
        rad = np.linalg.norm((P - c[i, :3])[:, [0, 2]], axis=1)
        return liso(.66, .95, rad / c[i, 3]) * .9, np.zeros(len(P))
    return f, q, (-125, -26, 55), (125, 26, 275), 1.2


@peca
def espada_pomo():
    """Pomo em casco: bloco de ferro que abre para baixo, chato na sola."""
    def f(P):
        z = -P[:, 2]                                                                       # 78 a 138
        k = np.interp(z, [74, 88, 132, 142], [19, 23, 34, 33])
        d = (np.hypot(P[:, 0], P[:, 1] * 1.28 - 2) - k) * .9
        d = smax(d, np.abs(z - 107) - 31, 5)
        d = smin(d, np.maximum(np.hypot(P[:, 0], P[:, 1]) - 22, np.abs(z - 78) - 5), 3)
        d = smax(d, -cap(P, (0, 8, -150), (0, 40, -128), 9), 3)
        return _pele(d, P).astype(np.float32)
    return f, lambda P: (np.maximum(liso(126, 136, -P[:, 2]), .2), np.zeros(len(P))), (-44, -40, -146), (44, 40, -66), 1.1


def espada_antiga():
    c = Conjunto(985, -140)
    c.poe(espada_lamina(), "lamina", .2)
    c.poe(espada_guarda(), "ferro", .2)
    c.poe(espada_pomo(), "ferro", .3)
    c.poe(punho_couro(-68, 70, 20, 17, 21), "couro", .3)
    for s in (-1, 1):
        c.poe(P.brasa_bola((0, s * 1.6, 168), (7, 3.2, 40), 6), "brasa_arma")
    c.brasas = [((0, -26, 165), .035), ((0, 26, 165), .035)]
    return c


# --------------------------------------------------------------------------
# 1b. Espada grande: a lâmina assenta em ombros sobre os talões da ferradura
# --------------------------------------------------------------------------
PONTA = 1250                                                           # mm da pega à ponta


@peca
def grande_lamina():
    """Lâmina de executor: grossa, larga nos ombros, mal afina e torna a alargar antes de uma ponta curta e forte."""
    TOPO = 1250
    ZK, WK = [70, 96, 118, 292, 318, 340, 420, 700, 960, 1070, 1125, 1185, 1225, TOPO], [30, 42, 57, 58, 72, 77, 73.5, 67, 67.5, 69, 62, 38.5, 17.5, 3]
    MOSSAS = [(1, 474, 15, 17), (-1, 612, 8, 10), (-1, 818, 21, 23), (1, 896, 7, 9), (1, 1034, 13, 15)]

    def larg(P):
        z = P[:, 2]
        w = PchipInterpolator(ZK, WK)(np.clip(z, ZK[0], TOPO)).astype(np.float32)
        lado = np.sign(P[:, 0])
        for s, zm, fundo, r in MOSSAS:
            u = (z - zm + 2.2 * ruido(P, 13, 8)) / r
            w = w - fundo * np.clip(1 - np.where(u > 0, u * .55, -u * 1.5), 0, 1) ** 1.15 * (lado == s)
        fio = np.stack([lado * 40, 0 * z, z], 1)                       # só depende da altura e do lado: falhas miúdas do fio
        return w - liso(330, 380, z) * (.7 * ruido(fio, 90, 12) + 2.6 * np.clip(ruido(fio, 13, 13) - 1.75, 0, 1))

    def vaos(P):
        return np.abs(np.abs(P[:, 0]) - 20), smin(P[:, 2] - 60, 850 - P[:, 2], 4)

    def f(P):
        z, x, y = P[:, 2], np.abs(P[:, 0]), np.abs(P[:, 1])
        c = np.interp(z, [70, 700, 1130, TOPO], [11, 9.5, 7.0, 3.5])
        g = larg(P) - x
        t = np.minimum(c, .9 + np.clip(g, 0, 99) * (.46 + .03 * ruido(P, 45, 14)))
        u, k = vaos(P)
        t = t - 5.6 * liso(0, 26, k) * (1 - liso(10, 14.5, u))
        d = np.maximum((y - t) * .92, -g * .85)
        d = _pele(d, P, 1.1) + .8 * np.clip(ruido(P, 13, 15) - 1.25, 0, 1.2) * liso(12, 20, g)                       # martelo e picado
        return np.maximum(np.maximum(d, 70 - z), z - TOPO).astype(np.float32)

    def q(P):
        g = larg(P) - np.abs(P[:, 0]) + 1.6 * ruido(P, (30, 30, 80), 16)
        u, k = vaos(P)
        return np.maximum(liso(18, 12, g) * liso(312, 332, P[:, 2]), .55 * gauss(u - 14.5, 1.8) * liso(0, 20, k) * liso(-.6, .8, ruido(P, 60, 17))), np.zeros(len(P))
    return f, q, (-88, -18, 64), (88, 18, TOPO + 5), 1.1


@peca
def grande_brasa(lado):
    """Leito de carvão no fundo das duas caneluras, a morrer aos bocados para o lado da ponta."""
    def f(P):
        x, y, z = np.abs(np.abs(P[:, 0]) - 20), P[:, 1] * lado, P[:, 2]
        fim = np.where(P[:, 0] < 0, 340, 285)
        alto = 5.9 + .9 * ruido(P, 17, 21) + .4 * ruido(P, 8, 22) - 3.6 * liso(fim - 150, fim, z)
        return np.maximum(np.maximum(y - alto, 2 - y), np.maximum(x - 11.5, np.maximum(120 - z, z - fim))).astype(np.float32)
    return f, lambda P: (np.zeros(len(P)), np.zeros(len(P))), (-40, min(0, lado * 12), 112), (40, max(0, lado * 12), 380), 1.1


@peca
def grande_guarda():
    """Ferradura de cavalo de tiro: grossa, larga em baixo, com os talões virados para dentro a segurar os ombros da lâmina."""
    ARCO = [(-64, 0, 288, 14.5, 15), (-90, 0, 258, 15.5, 21), (-102, 0, 208, 17, 25.5), (-92, 0, 154, 19, 30), (-54, 0, 117, 21, 33), (0, 0, 104, 23, 35),
            (54, 0, 117, 21, 33), (92, 0, 154, 19, 30), (102, 0, 208, 17, 25.5), (90, 0, 258, 15.5, 21), (64, 0, 288, 14.5, 15)]
    c = curva(ARCO, 1.0)
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1))]
    furos = [c[np.argmin(np.abs(s_ / s_[-1] - u)), :3] for u in (.12, .20, .28, .72, .80, .88)]

    def f(P):
        d = haste(P, ARCO, ref=(0, 1, 0), quina=5.0, passo=1.0)
        i = C.cKDTree(c[:, :3]).query(P, workers=C.FIOS)[1]
        rad = np.linalg.norm((P - c[i, :3])[:, [0, 2]], axis=1)
        som = np.abs(np.linspace(-1, 1, len(c))[i])
        d = d + 4.2 * gauss(rad, 5.5) * liso(.16, .30, som) * liso(.94, .82, som)
        for p in furos:
            q = P - v3(p)
            d = smax(d, -np.maximum(np.abs(q[:, 0]) - 4.6, np.abs(q[:, 2]) - 6.0), 1.2)
        for p, r in (((-133, 14, 190), 14), ((76, -22, 100), 13), ((116, -18, 244), 12), ((-40, -24, 78), 9)):                 # pancadas na beira
            d = smax(d, -(np.linalg.norm((P - v3(p)) * [1, .8, .7], axis=1) - r + 2.5 * ruido(P, 9, 5)), 2.0)
        return (_pele(d, P, 2.6) + .9 * np.clip(ruido(P, 11, 23) - 1.1, 0, 1.2)).astype(np.float32)

    def q(P):
        i = C.cKDTree(c[:, :3]).query(P, workers=C.FIOS)[1]
        rad = np.linalg.norm((P - c[i, :3])[:, [0, 2]], axis=1)
        return liso(.70, .97, rad / c[i, 4]) * .9, np.zeros(len(P))
    return f, q, (-150, -34, 58), (150, 34, 318), 1.3


@peca
def grande_pomo():
    """Contrapeso em casco: bloco maciço de oito faces, curto e largo, com a ranilha aberta na sola."""
    def f(P):
        z = -P[:, 2] + 32                                                                  # 102 a 192 mm atrás da mão
        k = np.interp(z, [134, 150, 204, 224], [31, 36, 50, 48.5])
        x, y = np.abs(P[:, 0]), np.abs(P[:, 1]) * 1.22
        d = smax(smax(x, y, 2), (x + y) * .7071 * 1.035, 2) - k
        d = smax(d * .92, np.abs(z - 180) - 44, 5)
        d = d + 2.6 * gauss(z - 199, 2.6)
        d = smax(d, -cap(P, (0, 12, -200), (0, 60, -174), 12), 3)
        d = smax(d, -(np.linalg.norm(P - v3((46, -22, -182)), axis=1) - 13 + 2 * ruido(P, 9, 6)), 2)
        return _pele(d, P, 2.2).astype(np.float32)

    def q(P):
        x, y = np.abs(P[:, 0]), np.abs(P[:, 1]) * 1.22
        a = np.arctan2(y, x)
        return np.maximum(liso(176, 188, -P[:, 2]) * .9, .7 * np.maximum(gauss(a - math.pi / 8, .05), gauss(a - 3 * math.pi / 8, .05))), np.zeros(len(P))
    return f, q, (-60, -52, -198), (60, 52, -96), 1.3


def espada():
    c = Conjunto(PONTA, -192)
    c.poe(grande_lamina(), "lamina_grande", .2)
    c.poe(grande_guarda(), "ferro", .2)
    c.poe(grande_pomo(), "ferro", .3)
    c.poe(punho_couro(-108, 78, 21.5, 18.5, 23), "couro", .3)
    c.poe(anel(-60, 21.5, 18.5, 11, 4), "ferro", .3)
    for s in (-1, 1):
        c.poe(grande_brasa(s), "brasa_funda")
    c.brasas = [((0, -34, 215), .06), ((0, 34, 215), .06)]
    return c


# --------------------------------------------------------------------------
# 1c. Escudo: amêndoa de cavaleiro com a queixada do cavalo pregada a ferro
# --------------------------------------------------------------------------
CONTORNO = [(0, 330), (92, 322), (176, 288), (232, 226), (254, 140), (246, 40), (212, -80), (158, -200), (92, -318), (34, -410), (0, -446)]


def _escudo_carta():
    x, z = np.linspace(-280, 280, 187), np.linspace(-480, 360, 281)
    X, Z = np.meshgrid(x, z, indexing="ij")
    Y = 74 * (np.abs(X) / 254) ** 1.7 + 26 * (Z / 446) ** 2 - 92
    return Carta(np.stack([X, Y, Z], -1).transpose(1, 0, 2), (0, 400, 0), 93)


def _escudo_pol():
    d = curva([(x, z, 0) for x, z in CONTORNO], 14)[:, :2]
    return np.vstack([d, d[-2:0:-1] * [-1, 1]])


@peca
def escudo_campo():
    """Chapa única com quina ao meio, amolgada, com um corte fundo na beira."""
    c, pol = _escudo_carta(), _escudo_pol()
    f, q = chapa(c, lambda q: poligono(q.x, q.z, pol) + 12, esp=8, rolo=0, chanfro=0, extra=lambda q: 9 * np.clip(1 - np.abs(q.x) / 120, 0, 1),
                 mossas=[((-128, -92, 150), (70, 60, 84), 15), ((120, -92, -150), (54, 60, 66), 11)], martelo=.8)
    return f, q, (-280, -130, -480), (280, 60, 360), 2.2


@peca
def escudo_aro():
    """Aro largo e grosso, como uma ferradura fechada em bico: sulco ao meio e uma mordida em baixo."""
    c, pol = _escudo_carta(), _escudo_pol()
    g = lambda q: poligono(q.x, q.z, pol)  # noqa: E731
    corte = lambda q: smax(np.abs(g(q) + 25) - 25, -(np.hypot((q.x - 222) * .8 + (q.z + 118) * .45, (q.z + 118) * 1.5) - 34 + 5 * ruido(q.P, 26, 3)), 3)  # noqa: E731
    f, q = chapa(c, corte, sobe=11, esp=19, rolo=0, chanfro=9, cai=5, extra=lambda q: -3.6 * gauss(g(q) + 25, 5), martelo=.9)
    return f, q, (-280, -130, -480), (280, 70, 360), 2.0


RAMO = [(158, 262, 11, 20), (174, 206, 11, 34), (176, 130, 12, 46), (158, 52, 15, 46), (130, -30, 18, 33), (99, -112, 19, 27), (66, -196, 18, 22), (38, -262, 17, 21), (18, -300, 16, 19)]


def _sobre_escudo(x, z, h):
    """Ponto a h mm da face do escudo."""
    return (x, 74 * (abs(x) / 254) ** 1.7 + 26 * (z / 446) ** 2 - 92 - h, z)


def _dentes_escudo(P):
    """Doze molares em fila, seis de cada lado, e os incisivos em leque na ponta."""
    q = P.copy()
    q[:, 0] = np.abs(q[:, 0])
    c = curva([(x, z, 0) for x, z, _, _ in RAMO], 2)[:, :2]
    d = np.full(len(P), 60.0, np.float32)
    for i in range(6):
        k = np.argmin(np.abs(c[:, 1] - (44 - 34 * i)))
        tg = unit(c[min(k + 4, len(c) - 1)] - c[k - 4])
        n = A3(tg[1], -tg[0])
        n = n if n[0] < 0 else -n                                      # para dentro
        b = c[k] + n * (18 - 1.5 * i)
        al, ca = (49, 54, 51, 55, 50, 45)[i], (15.2, 14.2, 15.6, 14.6, 15.4, 13.4)[i]
        a0, a1 = A3(*_sobre_escudo(*b, 20)), A3(*_sobre_escudo(*(b + n * (13 + i % 2 * 3)), al))
        t = haste(q, [(*a0, ca * .92, 11), (*((a0 + a1) / 2), ca, 11.5), (*a1, ca * .98, 10.5)], ref=(tg[0], 0, tg[1]), quina=4.0)
        fora = unit(a1 - a0)
        for k_ in (-.45, .40):                                         # sulcos da mesa do dente
            m = a1 + fora * 9 + A3(tg[0], 0, tg[1]) * ca * k_
            t = cava(t, cap(q, m + A3(n[0], 0, n[1]) * 14, m - A3(n[0], 0, n[1]) * 14, 3.6), 3)
        t = t + 1.0 * ruido(P, 13, 21 + i)
        if i == 2:
            t = np.where(P[:, 0] < 0, np.maximum(t, a0[1] - 6 - P[:, 1] + 2.5 * ruido(P, 8, 3)), t)                # um partido pela raiz
        d = np.minimum(d, t)
    for x, r, L, ab in ((9.5, 9.6, 74, .02), (28.5, 9.4, 69, .13), (46, 8.6, 58, .27)):                          # compridos, juntos, gastos na ponta
        u = A3(math.sin(ab), 0, -math.cos(ab))
        p = A3(x * .86, _sobre_escudo(0, -300, 24)[1], -296 + 13 * (x / 46) ** 2)
        t = haste(q, [(*p, 9, r * .84), (*(p + u * L * .5 + [0, -13, 0]), 9.5, r), (*(p + u * L + [0, -22, 0]), 6, r * 1.02)], ref=(0, 1, 0), quina=3.0)
        t = cava(t, cap(q, p + [0, -12, 0], p + u * L + [0, -31, 0], 2.2), 3)                                  # sulco do dente
        d = np.minimum(d, t)
    return d


@peca
def escudo_queixada():
    """A queixada do cavalo, inteira e de dentes para fora: os dois ramos descem com a beira do escudo e juntam-se em baixo."""
    R_ = [(*_sobre_escudo(x, z, a + 3), a, b) for x, z, a, b in RAMO]

    def f(P):
        q = P.copy()
        q[:, 0] = np.abs(q[:, 0])
        d = haste(q, R_, ref=(0, 1, 0), quina=3.0)
        d = smin(d, haste(q, [(*_sobre_escudo(162, 236, 14), 10, 16), (*_sobre_escudo(160, 284, 20), 12, 25)], ref=(0, 1, 0)), 12)      # côndilo
        d = smin(d, haste(q, [(*_sobre_escudo(138, 170, 16), 9, 26), (*_sobre_escudo(112, 226, 22), 8, 15), (*_sobre_escudo(110, 276, 26), 6, 7)], ref=(0, 1, 0)), 14)        # coronoide
        d = smin(d, haste(q, [(*_sobre_escudo(190, 196, 24), 6, 8), (*_sobre_escudo(196, 120, 27), 8, 8), (*_sobre_escudo(170, 44, 32), 9, 9), (*_sobre_escudo(132, -40, 38), 8, 9), (*_sobre_escudo(92, -130, 38), 5, 8)], ref=(0, 1, 0)), 12)
        d = cava(d, el(q, _sobre_escudo(158, 146, 40), (31, 28, 60)), 5)                                                              # cova do músculo
        d = smin(d, haste(q, [(*_sobre_escudo(30, -276, 17), 15, 17), (*_sobre_escudo(0, -288, 17), 16, 24)], ref=(0, 1, 0)), 14)        # onde se juntam
        d = smax(d, -(cap(q, _sobre_escudo(66, -206, 26), _sobre_escudo(54, -176, 40), 5.5)), 4)                                       # furo do queixo
        for pts in ([(-186, 176), (-166, 120), (-172, 60), (-150, 8)], [(112, -84), (96, -140), (74, -186)], [(182, 210), (168, 160), (182, 110)]):
            c = curva([_sobre_escudo(x, z, 34) for x, z in pts], 3)
            dd = np.linalg.norm((P - c[C.cKDTree(c[:, [0, 2]]).query(P[:, [0, 2]], workers=C.FIOS)[1]])[:, [0, 2]], axis=1) + 2.2 * np.abs(ruido(P, 12, 5))
            d = d + 4.5 * gauss(dd, 2.0)                                                                                             # rachas
        d = d + 1.0 * ruido(P, (11, 11, 80), 7)
        d = smin(d, _dentes_escudo(P), 1.0)
        d = smax(d, -(el(P, _sobre_escudo(150, 292, 20), (30, 34, 22)) + 3 * ruido(P, 11, 9)), 1.5)                                     # côndilo partido
        return (d + 1.0 * ruido(P, 38, 4) + .6 * ruido(P, 12, 5) + 1.6 * np.clip(ruido(P, 9, 12) - 1.4, 0, 1) * (1 - liso(4, 0, _dentes_escudo(P)))).astype(np.float32)
    return f, lambda P: (np.zeros(len(P)), np.zeros(len(P))), (-240, -170, -400), (240, 40, 320), 1.8


@peca
def escudo_tala(k):
    """Cintas de ferro que prendem os ramos à chapa, em ponte por cima do osso."""
    c = _escudo_carta()
    x0, z0, g = ((152, 128, 6), (-152, 128, -6), (0, -216, 0))[k]
    l, alto = ((92, 34), (92, 34), (112, 34))[k]
    co, se = math.cos(math.radians(g)), math.sin(math.radians(g))
    pol = [(x0 + a * co - b * se, z0 + a * se + b * co) for a, b in ((-l, -alto / 2), (l, -alto / 2), (l, alto / 2), (-l, alto / 2))]
    f, q = chapa(c, lambda q: forma(q.x, q.z, pol, 7), sobe=10, esp=8, rolo=0, chanfro=7, cai=3, extra=lambda q: (43, 43, 44)[k] * liso(l - 20, l - 40, np.abs(q.x - x0)))
    return f, q, (x0 - l - 20, -190, z0 - 50), (x0 + l + 20, 20, z0 + 50), 1.6


def escudo():
    c = Conjunto(330, -446)
    ca = _escudo_carta()
    c.poe(escudo_campo(), "ferro2", .75)
    c.poe(escudo_aro(), "ferro", .2)
    q = escudo_queixada()
    c.osso(q, .0, .45 * liso(3, .5, _dentes_escudo(q.V)))
    pol = curva([(x, z, 0) for x, z in CONTORNO], 4)[:, :2]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pol, axis=0), axis=1))]
    pr = []
    for u in (.07, .22, .37, .52, .68, .84):
        i = np.argmin(np.abs(s / s[-1] - u))
        tg = unit(pol[min(i + 1, len(pol) - 1)] - pol[i - 1])
        dentro = pol[i] + A3(tg[1], -tg[0]) * -25 * -1 * np.sign(tg[1] * -pol[i][0] + -tg[0] * -pol[i][1] + 1e-9)
        for l in (-1, 1):
            if (l, u) == (1, .68):
                continue                                               # cravo perdido, junto da mordida
            q, n = ca.perto((l * dentro[0], -60, dentro[1]))
            pr.append(rebite(q + n * 11, n, 11, 8, 8))
    c.poe(junta(pr), "ferro2", .1)
    for k in range(3):
        c.poe(escudo_tala(k), "ferro", .3)
    q = [ca.perto((x, -60, z)) for x, z in ((74, 120), (-74, 120), (100, -216), (-100, -216))]
    c.poe(junta([rebite(a + b * 8, b, 10, 7) for a, b in q]), "ferro2", .1)
    # por trás: braçadeira e pega de couro
    for z0, r in ((0, 0),):
        c.poe(tubo([(-112, -40, -62), (-104, 24, -64), (-100, 62, 0), (-104, 24, 64), (-112, -40, 62)], 17, 14, 4, chato=.25, ref=(1, 0, 0)), "couro", .3)
        c.poe(tubo([(96, -44, -58), (100, 16, -52), (102, 34, 0), (100, 16, 52), (96, -44, 58)], 10, 12, 4), "couro", .3)
    return c


# --------------------------------------------------------------------------
# 2. Machado de guerra: meia-lua enorme que desce e volta ao cabo
# --------------------------------------------------------------------------
MH = 660                                                               # altura do olho
FIO_M = [(150, 258), (206, 176), (240, 80), (250, -30), (236, -140), (196, -238), (128, -318)]


@peca
def machado_lamina():
    """Uma lâmina só. O gume tem mais de meio metro; a barba volta para o cabo e deixa um vão."""
    fio = curva([(x, z, 0) for x, z in FIO_M], 3)[:, :2]
    COSTAS = [(128, -318), (112, -250), (118, -178), (104, -112), (64, -66), (0, -58), (-10, 0), (0, 56), (62, 62), (104, 104), (124, 170), (150, 258)]
    cos = np.vstack([curva([(x, z, 0) for x, z in COSTAS[:5]], 8)[:, :2], COSTAS[5:8], curva([(x, z, 0) for x, z in COSTAS[8:]], 8)[:, :2]])
    pol = np.vstack([fio, cos[1:-1]])
    MO = [(247, 28, 9), (226, -168, 13), (222, 140, 6)]

    def med(P):
        x, z = P[:, 0], P[:, 2] - MH
        g = poligono(x, z, pol)
        for a, b, r in MO:
            g = smax(g, -(np.hypot(x - a - r * .5, (z - b) * 1.2) - r), 1.5)
        gume = C.cKDTree(fio).query(np.stack([x, z], 1), workers=C.FIOS)[0]
        return x, z, g, gume

    def f(P):
        x, z, g, gu = med(P)
        t = np.interp(x, [0, 60, 150, 250], [22, 13, 8.5, 6.5])
        t = np.minimum(t, 1.1 + gu * .19)
        t = np.where((gu > 32) & (x > 40), t - 1.6 * liso(32, 38, gu) * liso(6, 16, -g), t)                       # campo rebaixado atrás do gume
        return _pele(smax((np.abs(P[:, 1]) - t) * .97, g, 1.6), P, .6).astype(np.float32)

    def q(P):
        x, z, g, gu = med(P)
        return np.maximum(liso(33, 30, gu), .55 * liso(-7, -2, g)), np.zeros(len(P))
    return f, q, (-30, -30, MH - 335), (265, 30, MH + 275), 1.2


@peca
def machado_olho():
    """O olho do machado e, atrás, um martelo curto e grosso que lhe dá o peso."""
    def f(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2] - MH
        d = smax(np.hypot(x * .92, y) - 34, np.abs(z) - 74, 6)
        for k in (-60, 60):
            d = smin(d, smax(np.hypot(x * .92, y) - 38, np.abs(z - k) - 11, 4), 3)
        m = smax(smax(np.abs(y) - np.interp(-x, [20, 60, 100], [22, 24, 33]), np.abs(z) - np.interp(-x, [20, 60, 100], [34, 32, 44]), 7), smax(-x - 112, x, 5), 6)
        d = smin(d, m, 9)
        d = smin(d, smax(np.abs(y) - 25, poligono(x, z, [(0, 58), (74, 48), (96, 0), (74, -48), (0, -58)]), 8), 6)
        return _pele(d, P).astype(np.float32)

    def q(P):
        return np.maximum(liso(-92, -106, P[:, 0]), .35 * gauss(np.abs(P[:, 2] - MH) - 68, 5)), np.zeros(len(P))
    return f, q, (-125, -52, MH - 90), (110, 52, MH + 90), 1.5


@peca
def osso_comprido(z0, z1, r, abre=1.35):
    """Canela de cavalo entre dois anéis de ferro: corpo quase direito, sulco atrás, pontas que alargam e entram no ferro."""
    L = z1 - z0

    def f(P):
        z = P[:, 2] - z0
        k = PchipInterpolator([-20, 0, .12 * L, .30 * L, .72 * L, .90 * L, L, L + 20], np.array([abre, abre, abre * .90, 1.03, 1.0, abre * .92, abre * 1.04, abre]))(z).astype(np.float32) * r
        d = np.hypot(P[:, 0] / 1.14, P[:, 1]) - k
        d = d + 3.4 * gauss(P[:, 0], 4) * liso(.10 * L, .24 * L, z) * liso(.94 * L, .74 * L, z)                   # sulco do corpo
        d = d - 2.2 * gauss(np.abs(P[:, 0]) - r * .55, 5) * liso(.60 * L, .95 * L, z)                              # começo dos dois côndilos
        d = np.maximum(d + .55 * ruido(P, (16, 16, 120), 4) + .3 * ruido(P, 11, 5) + 1.3 * np.clip(ruido(P, 7, 9) - 1.3, 0, 1), np.maximum(-z, z - L))
        q = cap(P, (r * .9, -r * .8, z0 + .30 * L), (r * 1.1, -r * .3, z0 + .52 * L), .1) + 1.6 * ruido(P, 9, 8)                 # uma racha comprida
        d = d + 2.6 * gauss(q, 1.6)
        for a, u0, u1 in ((.5, .08, .46), (2.3, .40, .88), (3.6, .12, .62), (4.7, .55, .93), (5.7, .20, .50)):                    # rachas finas ao comprido
            w = np.angle(np.exp(1j * (np.arctan2(P[:, 1], P[:, 0]) - a - .10 * ruido(P, (30, 30, 34), 11)))) * r
            d = d + 1.7 * gauss(w, 1.2) * liso(u0 * L, (u0 + .08) * L, z) * liso(u1 * L, (u1 - .08) * L, z)
        return d.astype(np.float32)
    m = r * abre * 1.3 + 12
    return f, lambda P: (np.zeros(len(P)), np.zeros(len(P))), (-m, -m, z0 - 8), (m, m, z1 + 8), 1.3


def machado():
    c = Conjunto(MH + 258, -640)
    c.poe(cabo(-600, MH + 78, 21, 18, 2), "haste", .5)
    c.poe(machado_lamina(), "lamina", .25)
    c.poe(machado_olho(), "ferro", .2)
    c.osso(osso_comprido(MH - 372, MH - 72, 23, 1.32), .15)
    for z in (MH - 92, MH - 362):
        c.poe(anel(z, 32, 30, 34, 6), "ferro", .3)
    c.poe(punho_couro(-560, -240, 23.5, 20.5, 26, 1), "couro", .3)
    c.poe(punho_couro(-110, 130, 23.5, 20.5, 26, 2), "couro", .5)
    c.poe(anel(-606, 24, 21, 44, 6), "ferro", .3)
    c.poe(ponteira(-640, 24), "ferro", .3)
    return c


@peca
def ponteira(z, r):
    f = lambda P: _pele(smax(np.hypot(P[:, 0], P[:, 1]) - np.interp(P[:, 2], [z, z + 40], [r * .8, r * 1.1]), np.abs(P[:, 2] - z - 22) - 22, 6), P)  # noqa: E731
    return f, lambda P: (liso(z + 12, z + 2, P[:, 2]), np.zeros(len(P))), (-r - 10, -r - 10, z - 6), (r + 10, r + 10, z + 50), 1.4


# --------------------------------------------------------------------------
# 3. Lança: folha larga cravada na canela do cavalo, com a crina por baixo
# --------------------------------------------------------------------------
LZ = 1020                                                              # onde o osso começa


@peca
def lanca_folha():
    """Ferro comprido de cavalaria: larga em baixo, nervo alto ao meio, gume limpo."""
    Z0, Z1 = LZ + 232, LZ + 770
    ZK, WK = [Z0, Z0 + 62, Z0 + 74, Z0 + 92, Z0 + 190, Z0 + 350, Z0 + 470, Z1], [12, 14, 44, 74, 62, 42, 24, .5]

    def larg(P):
        z = P[:, 2]
        w = PchipInterpolator(ZK, WK)(np.clip(z, Z0, Z1)).astype(np.float32)
        for s, zm, fu, r in ((1, Z0 + 238, 7, 9), (-1, Z0 + 330, 5, 7)):
            u = (z - zm) / r
            w = w - fu * np.clip(1 - np.where(u > 0, u * .55, -u * 1.5), 0, 1) * (P[:, 0] * s > 0)
        return w

    def f(P):
        z, x, y = P[:, 2], np.abs(P[:, 0]), np.abs(P[:, 1])
        g = larg(P) - x
        t = np.minimum(np.interp(z, [Z0, Z1], [6.0, 3.4]), 1.0 + np.clip(g, 0, 99) * .28)
        d = np.maximum((y - t) * .96, -g * .86)
        nervo = np.hypot(x * .9, y) - np.interp(z, [Z0, Z0 + 120, Z1 - 30, Z1], [15, 11, 4, .5])
        return np.maximum(_pele(smin(d, nervo, 7), P, .4), np.maximum(Z0 - z, z - Z1)).astype(np.float32)

    def q(P):
        g = larg(P) - np.abs(P[:, 0])
        return np.maximum(liso(18, 15.5, g) * liso(Z0 + 40, Z0 + 70, P[:, 2]), .4 * gauss(np.abs(P[:, 0]), 3.0)), np.zeros(len(P))
    return f, q, (-80, -24, Z0 - 4), (80, 24, Z1 + 4), .9


@peca
def lanca_alvado():
    """Alvado de ferro: agarra o alto do osso e afina até ao nervo da folha."""
    def f(P):
        z = P[:, 2] - LZ
        r = np.hypot(P[:, 0], P[:, 1])
        d = (r - np.interp(z, [186, 214, 262, 312], [38, 37, 22, 12])) * .9
        d = smax(d, np.maximum(188 - z, z - 312), 3)
        d = smin(d, smax(r - 42, np.abs(z - 198) - 11, 4), 3)
        return _pele(d, P, .8).astype(np.float32)
    return f, lambda P: (gauss(P[:, 2] - LZ - 192, 7) * .9, np.zeros(len(P))), (-50, -50, LZ + 180), (50, 50, LZ + 318), 1.3


def _crina_lanca(R, t):
    """Gola de crina atada sob o osso: abre em sino à volta da haste e cai com o peso, qualquer que seja o ângulo."""
    rg = np.random.default_rng(8)
    leva = lambda q: np.asarray(q, float) / 1000 @ R.T + t  # noqa: E731
    d = R[:, 2]
    M = []
    n = 15
    for i in range(n):
        a = 2 * math.pi * i / n + rg.uniform(-.12, .12)
        u = R @ A3(math.cos(a), math.sin(a), 0)
        L = rg.uniform(.23, .33)
        p0 = leva((22 * math.cos(a), 22 * math.sin(a), LZ - 14))
        baixo = A3(0, 0, -1)
        ao = -d * .5 + baixo * .9
        ao = unit(ao)
        p1 = p0 + u * .022 - d * .035
        p2 = p1 + u * .016 + ao * L * .38
        p3 = p2 + u * .002 + unit(ao + baixo * .8) * L * .36
        p4 = p3 - u * .006 + baixo * L * .28
        M.append(([p0, p1, p2, p3, p4], .012, .021, .004, .5))
    return T.crina(M, 170, .0010, 12)


def lanca():
    c = Conjunto(LZ + 770, -620)
    c.poe(cabo(-590, LZ + 30, 20, 20, 5), "haste", .5)
    c.poe(lanca_folha(), "lamina", .2)
    c.osso(osso_comprido(LZ, LZ + 204, 23, 1.28), .10)
    c.poe(anel(LZ + 12, 33, 31, 34, 6), "ferro", .3)
    c.poe(lanca_alvado(), "ferro", .3)
    c.poe(anel(LZ - 22, 21, 21, 20, 6), "couro", .4)
    c.poe(punho_couro(-130, 130, 22, 22, 26, 3), "couro", .4)
    c.poe(punho_couro(330, 660, 22, 22, 26, 4), "couro", .4)
    c.poe(ponteira(-620, 24), "ferro", .3)
    c.poe(anel(-578, 20, 20, 24, 5), "ferro", .3)
    c.crina = [_crina_lanca]
    return c


# --------------------------------------------------------------------------
# 4. Maça: seis abas grossas fechadas em gaiola, com o lume da guarda dentro
# --------------------------------------------------------------------------
GH = 590                                                               # meio da cabeça


@peca
def maca_cabeca():
    """Seis abas que se fecham em cima e em baixo; pelo vão entre elas vê-se a brasa."""
    ABA = [(20, -128), (42, -128), (52, -84), (76, -30), (124, 34), (120, 48), (84, 74), (56, 128), (20, 134)]

    def med(P):
        r = np.hypot(P[:, 0], P[:, 1])
        a = np.arctan2(P[:, 1], P[:, 0])
        a = (a + math.pi / 6) % (math.pi / 3) - math.pi / 6
        return r * np.cos(a), r * np.sin(a), r, P[:, 2] - GH

    def f(P):
        u, v, r, z = med(P)
        g = poligono(u, z, ABA)
        ab = smax(np.abs(v) - np.interp(u, [30, 60, 96, 122], [11, 16.5, 12, 6.5]), g, 5)
        ab = smax(ab, -(np.hypot(u / 41, (z + 8) / 66) - 1) * 40, 4)                                                    # o oco, onde está a brasa
        d = smin(ab, smax(r - np.interp(z, [-140, -84], [33, 45]), np.abs(z + 106) - 34, 6), 6)                     # copo de baixo
        d = smin(d, smax(r - np.interp(z, [56, 104, 146], [50, 42, 16]), np.abs(z - 102) - 44, 7), 6)               # tampa
        return _pele(d, P, 1.2).astype(np.float32)

    def q(P):
        u, v, r, z = med(P)
        g = poligono(u, z, ABA)
        return np.clip(liso(-13, -4, g) * liso(50, 70, u) + .3 * liso(120, 136, z), 0, 1), np.zeros(len(P))
    return f, q, (-134, -134, GH - 148), (134, 134, GH + 156), 1.5


def maca():
    c = Conjunto(GH + 140, -190)
    c.poe(cabo(-150, GH - 340, 19, 19, 7), "ferro", .5)
    c.poe(maca_cabeca(), "ferro", .15)
    c.poe(cabo(GH - 100, GH + 90, 24, 24, 8), "ferro", .9)                    # miolo: não se vê através
    c.poe(P.brasa_bola((0, 0, GH - 14), (30, 30, 42), 3), "brasa_arma")
    c.osso(osso_comprido(GH - 356, GH - 132, 23, 1.28), .15)
    c.poe(anel(GH - 350, 31, 29, 30, 6), "ferro", .3)
    c.poe(anel(GH - 142, 32, 30, 30, 6), "ferro", .3)
    c.poe(punho_couro(-112, GH - 366, 22, 20, 24, 5), "couro", .3)
    c.poe(maca_pomo(), "ferro", .3)
    c.brasas = [((70 * math.cos(a), 70 * math.sin(a), GH), .05) for a in (math.pi / 6, math.pi * 5 / 6, math.pi * 1.5)]
    return c


@peca
def maca_pomo():
    def f(P):
        z = P[:, 2] + 150
        d = smax(np.hypot(P[:, 0], P[:, 1]) - np.interp(z, [-40, -18, 14, 36], [27, 36, 30, 21]), np.abs(z) - 38, 7)
        return _pele(d, P).astype(np.float32)
    return f, lambda P: (gauss(P[:, 2] + 170, 9) * .8, np.zeros(len(P))), (-45, -45, -196), (45, 45, -104), 1.4


ARMAS = dict(espada=espada, escudo=escudo, machado=machado, lanca=lanca, maca=maca)


# --------------------------------------------------------------------------
# Materiais: os da armadura e dois só das armas
# --------------------------------------------------------------------------
def mat_lamina(Z, nome="lamina", gasta=0):
    """O fio sempre limpo e o resto por limpar: corpo negro de forja, gume de aço nu com riscos de pedra de amolar."""
    s = Z.No(nome)
    rgba = Z.rgba
    loc, pos = s.atr("loc", True), s.n("NewGeometry").outputs["Position"]
    quina, tom = s.atr("quina"), s.atr("tom")
    larga, media, fina = s.ruido(loc, 5.0, 6, .66), s.ruido(loc, 20, 7, .72), s.ruido(loc, 110, 5, .7)
    martelo = s.n("TexVoronoi", feature="SMOOTH_F1", e={"Vector": loc, "Scale": 26.0, "Smoothness": .9}).outputs[0]
    risco = s.ruido(loc, 60, 4, .7, (1, 1, .06))
    c = s.mix(s.faixa(larga, .36, .64), rgba("#565B61"), rgba("#2B2D31"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(media, .44, .70), .75), c, rgba("#232529"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(risco, .60, .74), .20), c, rgba("#8F9498"))
    ao = s.n("AmbientOcclusion", samples=6, e={"Distance": .05}).outputs["AO"]
    so = s.mat("MULTIPLY", s.faixa(s.mat("ADD", ao, s.mat("MULTIPLY", s.mat("SUBTRACT", media, .5), 1.2)), .78, .34), .8)
    c = s.mix(so, c, rgba("#3B2013"))
    if gasta:                                                          # ferro negro, riscado ao comprido, com picado escuro
        c = s.mix(s.faixa(larga, .40, .60), rgba("#45494E"), rgba("#25272B"))
        c = s.mix(s.mat("MULTIPLY", s.faixa(s.ruido(loc, 130, 4, .7, (1, 1, .03)), .56, .70), .55), c, rgba("#7C8185"))
        pico = s.faixa(s.mat("ADD", s.n("TexVoronoi", feature="F1", e={"Vector": loc, "Scale": 150.0}).outputs[0], s.mat("MULTIPLY", s.mat("SUBTRACT", 1.0, media), .9)), .62, .44)
        c = s.mix(s.mat("MULTIPLY", pico, .8), c, rgba("#131417"))
    g = s.faixa(s.mat("ADD", quina, s.mat("MULTIPLY", s.mat("SUBTRACT", media, .5), .9 + .5 * gasta)), .38, .62)
    c = s.mix(g, c, s.mix(s.faixa(risco, .40, .66), rgba("#A9AEB2"), rgba("#8F9498")))
    if gasta:
        c = s.mix(s.mat("MULTIPLY", g, s.faixa(media, .34, .62, .85, .35)), c, s.mix(s.faixa(risco, .40, .66), rgba("#B4B9BC"), rgba("#8B9095")))
    r = s.faixa(s.mat("ADD", s.mat("MULTIPLY", media, .55), s.mat("MULTIPLY", larga, .45)), .36, .64, .40, .64)
    r = s.mat("ADD", s.mat("MULTIPLY", r, s.mat("SUBTRACT", 1.0, g)), s.mat("MULTIPLY", g, s.faixa(risco, .3, .7, .24, .40)))
    c, r, ge = Z._geada(s, c, r, loc, pos)
    metal = s.mat("MAXIMUM", s.mat("SUBTRACT", s.mat("SUBTRACT", 1.0, s.mat("MULTIPLY", so, .85)), ge), 0.0)
    if gasta:                                                          # o fio vive de qualquer luz, não só do reflexo
        metal = s.mat("MULTIPLY", metal, s.mat("SUBTRACT", 1.0, s.mat("MULTIPLY", g, .22)))
    h = s.mat("ADD", s.mat("MULTIPLY", s.mat("ADD", s.mat("MULTIPLY", martelo, 1.6), media), s.mat("SUBTRACT", 1.0, s.mat("MULTIPLY", g, .92))),
              s.mat("ADD", s.mat("MULTIPLY", fina, .10), s.mat("ADD", s.mat("MULTIPLY", risco, .10), s.mat("MULTIPLY", ge, .4))))
    b = s.n("Bump", e={"Strength": .40, "Distance": .005, "Height": h}).outputs[0]
    del tom
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Metallic": metal, "Specular IOR Level": .4}))


def mat_brasa_funda(Z, nome="brasa_funda"):
    """Carvões quase apagados: crosta preta e, só nas fendas entre eles, vermelho-escuro."""
    s = Z.No(nome)
    pos = s.n("NewGeometry").outputs["Position"]
    torto = s.n("VectorMath", operation="ADD", e={0: pos, 1: s.n("VectorMath", operation="SCALE", e={0: s.n("TexNoise", e={"Vector": pos, "Scale": 60.0}).outputs[1], "Scale": .016}).outputs[0]}).outputs[0]
    fenda = s.n("TexVoronoi", feature="DISTANCE_TO_EDGE", e={"Vector": torto, "Scale": 78.0}).outputs[0]
    fina = s.ruido(pos, 170, 5, .7)
    vivo = s.faixa(s.ruido(pos, 24, 3, .55), .40, .62, .06, 1.0)
    q = s.mat("MULTIPLY", s.faixa(s.mat("ADD", fenda, s.mat("MULTIPLY", s.mat("SUBTRACT", fina, .5), .35)), .22, .0), vivo)
    cor = s.mix(s.faixa(fina, .35, .65), Z.rgba("#0D0C0C"), Z.rgba("#2A2523"))
    b = s.n("Bump", e={"Strength": .9, "Distance": .004, "Height": s.mat("ADD", fenda, s.mat("MULTIPLY", fina, .4))}).outputs[0]
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": cor, "Roughness": .9, "Normal": b, "Emission Color": s.mix(s.faixa(q, .1, .8), Z.rgba("#5A0604"), Z.rgba("#C41C0C")), "Emission Strength": s.faixa(q, .04, .9, .0, 2.4)}))


def mat_haste(Z, nome="haste"):
    """Freixo endurecido ao fogo: quase preto, veio aberto, seco; clareia só onde a mão gastou."""
    s = Z.No(nome)
    rgba = Z.rgba
    loc, pos = s.atr("loc", True), s.n("NewGeometry").outputs["Position"]
    v, n = s.ruido(loc, 90, 6, .72, (1, 1, .045)), s.ruido(loc, 7, 5, .65)
    c = s.mix(s.faixa(v, .40, .62), rgba("#33261D"), rgba("#120D09"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n, .46, .68), .7), c, rgba("#17110D"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(s.mat("ADD", s.atr("quina"), s.mat("SUBTRACT", v, .5)), .35, .8), .35), c, rgba("#5E4836"))
    c, r, g = Z._geada(s, c, s.faixa(v, .3, .7, .62, .85), loc, pos)
    b = s.n("Bump", e={"Strength": .8, "Distance": .004, "Height": v}).outputs[0]
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Specular IOR Level": .25}))


def materiais(Z):
    import ferragem as Fe
    Z.materiais()
    Fe.materiais(Z)
    mat_lamina(Z)
    mat_lamina(Z, "lamina_grande", 1.0)
    mat_haste(Z)
    mat_brasa_funda(Z)
    Z.mat_brasa("brasa_arma", 5.0)


# --------------------------------------------------------------------------
# Fotografia da arma sozinha
# --------------------------------------------------------------------------
def _mesa():
    import figura as G
    f = object.__new__(G.Figura)
    f.pose, f.grupos, f.soltos, f.ossos, f.luzes, f.colide, f.rg = None, {}, [], [], [], [], np.random.default_rng(3)
    return f


def _giro(ax, g):
    from corpo import giro
    return giro(ax, g)


# giro na chapa (graus), giro à volta da haste, quadro (px), altura do quadro (m), centro (mm na arma)
SOLO = dict(espada=(0, 0), machado=(-36, 24, (1080, 1300), 1.56, 150), lanca=(-36, 22, (1080, 1400), 2.12, 560), maca=(-32, 14, (1080, 1080), .96, 275))


def _gelo(V, N):
    return .40 * np.clip((N[:, 2] - .45) / .5, 0, 1)


def luzes_solo(Z, al, k=1.0):
    """Duas faixas largas de lado, para o gume e as quinas acenderem, e um contraluz frio."""
    Z.tirar("luz")
    al = Z.Vector(al)
    Z.luz("AREA", al + Z.Vector((-1.9, -3.0, 2.0)), al, 240 * k, 1.1, (1, .90, .74))
    Z.luz("AREA", al + Z.Vector((2.4, 1.0, 1.4)), al, 150 * k, 1.2, (.66, .79, 1))
    Z.luz("AREA", al + Z.Vector((-1.6, 2.0, -.6)), al, 110 * k, 1.0, (.68, .80, 1))
    Z.luz("AREA", al + Z.Vector((1.9, -2.6, -.4)), al, 34 * k, 2.2, (.80, .88, 1))
    Z.ambiente("#8C98AE", .55, "#363C46", "#1D2129")


def solo(Z, nome, trab, am, k=1.0, so=("grande", "perto", "perto2")):
    so = [q for q in so if q != "perto2" or nome == "espada"]
    Z.limpar()
    materiais(Z)
    f = _mesa()
    if nome == "espada":
        # a espada em pé, à frente e ao lado do escudo
        R = _giro((0, 1, 0), 9) @ _giro((0, 0, 1), 16)
        espada_antiga().leva(f, R, (-.35, -.10, -.40))               # `armas.jpg` ficou como foi aprovada
        escudo().leva(f, _giro((0, 0, 1), 24) @ _giro((0, 1, 0), -4), (.20, .05, .07))
        px, alt, al = (1080, 1240), 1.28, A3(-.045, 0, .02)
    else:
        g, v, px, alt, cz = SOLO[nome]
        R = _giro((0, 1, 0), g) @ _giro((0, 0, 1), v)
        ARMAS[nome]().leva(f, R)
        al = R @ A3(0, 0, cz) / 1000
    f.monta(Z, _gelo)
    for q in so:
        a, h, p, lado = al, alt, px, 0
        if q == "perto":
            a, h, p, lado = _perto(nome, R)
        elif q == "perto2":
            a, h, p, lado = A3(.19, -.04, .02), .66, (1080, 1080), 16
        luzes_solo(Z, a if q != "grande" else al, .8 if q != "grande" else 1.0)
        Z.camera(Z.Vector(a) + Z.orbita(lado, 4, 6), a, fov=math.degrees(2 * math.atan(h / 2 / 6)))
        Z.render(trab / f"solo_{nome}_{q}.png", (int(p[0] * k), int(p[1] * k)), am, .35)


def _perto(nome, R):
    px = (1080, 860)
    if nome == "espada":
        return R @ A3(0, 0, 130) / 1000 + (-.35, -.10, -.40), .44, (1080, 1080), -14
    cz, cx, h, l = dict(machado=(MH - 40, 60, .74, -16), lanca=(LZ + 170, 0, .74, 12), maca=(GH - 20, 0, .42, 10))[nome]
    return R @ A3(cx, 0, cz) / 1000, h, px, l


# --------------------------------------------------------------------------
# Na mão dele: a figura da proposta 1b, com pose por arma
# --------------------------------------------------------------------------
FECHA = ((66, 78, 46), (34, -6, 34, 40))                               # mão fechada numa haste de 40 a 46 mm


def _corpo(cabeca=(2, 5, 20), coluna=(5, -11, -15), bacia=(-3, 6, 10)):
    import cavaleiro as X
    import corpo as Q
    ps = Q.Pose()
    ps.tronco(quadril=(-.045, .0, 0), bacia=bacia)
    pe, pd = A3(.235, -.165, X.CHAO), A3(-.175, .075, X.CHAO)
    ps.assenta({"Right": pd}, .992)
    ps.dorso(coluna=coluna, cabeca=cabeca)
    ps.perna("Right", pd, (-.38, -1, 0), 26)
    ps.perna("Left", pe, (.34, -1, 0), 20)
    ps.ombro("Left", 4, -3)
    ps.ombro("Right", 6, -5)
    return ps


def _solta_esquerda(ps):
    from corpo import giro
    ps.braco("Left", (.50, -.06, 1.045), (.66, .75, -.05), None)
    ps.poe("LeftHand", ps.R["LeftForeArm"] @ giro((0, 1, 0), 8))
    ps.dedos("Left", {"Index": (20, 30, 18), "Middle": (30, 38, 24), "Ring": (36, 44, 26), "Pinky": (40, 46, 28)}, (14, 4, 14, 16), 6)


def pose_espada():
    ps = _corpo()
    d, pega = unit((-.72, -.48, .50)), A3(-.46, -.22, 1.08)
    ps.segura("Right", pega, d, (-.90, .30, -.20), raio=.020)
    ps.dedos("Right", *FECHA)
    ps.braco("Left", (.30, -.26, 1.16), (.90, .10, -.40), None)
    ps.dedos("Left", *FECHA)
    return ps, d, pega


def pose_machado():
    ps = _corpo(coluna=(6, -4, -8))
    a, b = A3(-.28, -.38, 1.36), A3(.07, -.29, 1.02)
    d = unit(a - b)
    ps.segura("Right", a, d, (-.80, .45, -.4), raio=.022)
    ps.segura("Left", b, d, (.80, .45, -.2), raio=.022)
    ps.dedos("Right", *FECHA)
    ps.dedos("Left", *FECHA)
    return ps, d, a


def pose_lanca():
    ps = _corpo(coluna=(6, -4, -14))
    a, b = A3(-.33, -.20, .98), A3(.15, -.40, 1.27)
    d = unit(b - a)
    ps.segura("Right", a, d, (-.80, .55, -.2), raio=.021)
    ps.segura("Left", b, d, (.85, .2, -.5), raio=.021)
    ps.dedos("Right", *FECHA)
    ps.dedos("Left", *FECHA)
    return ps, d, a


def pose_maca():
    ps = _corpo()
    d, pega = unit((-.34, -.30, .89)), A3(-.50, -.30, 1.10)
    ps.segura("Right", pega, d, (-.72, .70, -.2), raio=.021)
    ps.dedos("Right", *FECHA)
    _solta_esquerda(ps)
    return ps, d, pega


# para onde olha o gume (ou o +X da arma)
RODA = -30                                                             # graus da chapa no encaixe da mão, para se ver de frente e de costas
GUME = dict(espada=(.23, .32, .65), machado=(-.52, -.32, -.55), lanca=(.28, -.35, -.69), maca=(1, 0, 0))


def _escudo_no_braco(ps):
    """O escudo segue o antebraço: face para fora do dorso, a 60% do cotovelo ao punho, ao alto."""
    e, w = ps.p["LeftForeArm"], ps.p["LeftHand"]
    u = unit(w - e)
    n = unit(np.asarray((.62, -.78, .02)) - u * (u @ np.asarray((.62, -.78, .02))))
    z = unit(A3(.10, 0, 1) - n * (n @ A3(.10, 0, 1)))
    return np.stack([np.cross(-n, z), -n, z], 1), e + .68 * (w - e) + n * .046 - A3(0, 0, .06)


def na_mao(nome, solto=True):
    """`figura_b` com a pose da arma, sem a lança do desenho e com as correções já aprovadas: crista mais baixa, lã castanha."""
    import cavaleiro as X
    import sem_cavalo_b as B
    pose = globals()["pose_" + nome]()
    print("[armas] punhos", nome, round(pose[0].erro_punho, 1), flush=True)
    guarda, crina = B.pose_b, T.crina

    def baixa(M, fios, r, sem, *a):
        if sem == 2:
            M = [(m if len(m) < 5 else ([m[0][0] + (np.asarray(q) - m[0][0]) * [.80, .90, .62] for q in m[0]],) + tuple(m[1:])) for m in M]
        return crina(M, fios, r, sem, *a)
    B.pose_b, B.T.crina = (lambda: pose), baixa
    try:
        f = B.figura_b(solto)
    finally:
        B.pose_b, B.T.crina = guarda, crina
    n = len(P.lanca(2350).V)
    f.grupos.pop("madeira")
    f.grupos["ferro2"] = [g for g in f.grupos["ferro2"] if len(g[0]) != n]
    ps, d, pega = pose
    (espada_antiga if nome == "espada" else ARMAS[nome])().leva(f, X.eixo_haste(d, GUME[nome]), pega)
    if nome == "espada":
        escudo().leva(f, *_escudo_no_braco(ps))
    return f


# azimute, alvo, campo (altura em m) das fotografias na mão
MAO = dict(espada=(8, (-.18, 0, 1.09), 2.36), machado=(6, (-.16, 0, 1.09), 2.36), lanca=(6, (.13, 0, 1.09), 2.36), maca=(12, (-.10, 0, 1.09), 2.36))


def fotos_mao(Z, nome, trab, quais, am, k, solto=True):
    import cavaleiro as X
    import fotos
    import sem_cavalo_b as B
    Z.limpar()
    materiais(Z)
    Z.mat_la("ferrugem", claro="#3D3129", meio="#2B221C", escuro="#17110D", medio="#33291F", desbota="#5A4A3D", brilho=.10)
    na_mao(nome, solto).monta(Z, X.frio(1))
    fotos.terreiro(Z)
    if "mao" in quais:
        az, al, h = MAO[nome]
        B.luzes_b(Z, az, 1.15, 1.6)
        Z.camera(Z.Vector(al) + Z.orbita(az, 3, 9.5), al, fov=math.degrees(2 * math.atan(h / 2 / 9.5)))
        Z.render(trab / f"mao_{nome}.png", (int(1080 * k), int(1080 * k)), am, .4)
    if "jogo" in quais:
        rd = Z.bpy.context.scene.render
        for q, az in (("jf", 15), ("jc", 200)):
            B.luzes_b(Z, az, 1.12)
            Z.camera(Z.Vector((0, 0, .95)) + Z.orbita(az, 42, 14), (0, 0, .95), fov=32)
            rd.use_border = rd.use_crop_to_border = True
            rd.border_min_x, rd.border_max_x, rd.border_min_y, rd.border_max_y = .37, .63, .30, .70
            Z.render(trab / f"{q}_{nome}.png", (int(2560 * k), int(1440 * k)), am, .2)
            rd.use_border = rd.use_crop_to_border = False


# --------------------------------------------------------------------------
# A espada grande: ao lado da primeira, e na mão do modelo de jogo pintado, na pose parada dele
# --------------------------------------------------------------------------
def _gelo_grande(V, N):
    """Geada que ficou agarrada à ponta, ao degrau e à ferradura (a arma está de pé, sem lado de cima)."""
    z = V[:, 2]
    return np.clip(.40 * np.clip((N[:, 2] - .45) / .5, 0, 1) + .34 * liso(.98, 1.25, z) + .26 * gauss(z - .31, .06) + .22 * liso(.16, .06, z), 0, .42)


def comparacao(Z, trab, am, k, so=("cmp", "guarda")):
    Z.limpar()
    materiais(Z)
    f = _mesa()
    R = _giro((0, 0, 1), 14)
    espada().leva(f, R, (-.20, 0, 0))
    espada_antiga().leva(f, R, (.25, 0, -.050))                        # os pomos assentam na mesma linha
    f.monta(Z, _gelo_grande)
    if "cmp" in so:
        al = A3(-.01, 0, .529)
        luzes_solo(Z, al, 1.35)
        Z.camera(Z.Vector(al) + Z.orbita(0, 2, 9), al, fov=math.degrees(2 * math.atan(.78 / 9)))
        Z.render(trab / "eg_cmp.png", (int(900 * k), int(1560 * k)), am, .35)
    if "guarda" in so:
        al = A3(-.20, 0, .17)
        luzes_solo(Z, al, .8)
        Z.camera(Z.Vector(al) + Z.orbita(-24, 8, 6), al, fov=math.degrees(2 * math.atan(.29 / 6)))
        Z.render(trab / "eg_guarda.png", (int(1080 * k), int(1080 * k)), am, .35)


AFASTA = (-.04, -.03, .02)                                             # m: a mão do parado sai isto da anca, para o pomo passar


def veste_jogo(Z, glb, acao="idle-loop", q=1, afasta=AFASTA):
    """Importa o `.glb` do jogo e põe-no no quadro `q` da ação (contas de `animar.py`). Devolve a pose."""
    sys.path.insert(0, str(AQUI.parent))
    import animar
    animar.PEGA0 = animar.PEGA0 + A3(*afasta)
    from mathutils import Matrix
    bpy = Z.bpy
    ac = animar.acao(acao)
    p = ac.P[int(np.argmin(np.abs(np.asarray(ac.q) - q)))]
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    novos = [o for o in bpy.data.objects if o not in antes]
    arm = next(o for o in novos if o.type == "ARMATURE")
    M = {n: Matrix([*m.tolist(), [0, 0, 0, 1]]) for n, m in zip(p.o.nomes, p.matrizes())}
    for b in arm.pose.bones:
        b.matrix = arm.matrix_world.inverted() @ M[b.name.replace("mixamorig:", "")] @ arm.matrix_world @ b.bone.matrix_local
        bpy.context.view_layer.update()
    for o in novos:
        if o.type == "MESH" and not any(m.type == "ARMATURE" for m in o.modifiers):
            bpy.data.objects.remove(o, do_unlink=True)                 # o desenho dos ossos do importador
    return p


def na_mao_jogo(Z, glb, arma=None, roda=RODA, **k):
    """O modelo pintado, com a espada no encaixe da mão direita e o escudo no antebraço esquerdo."""
    p = veste_jogo(Z, glb, **k)
    H = p.R["RightHand"]
    d, g = H @ A3(0, -1, 0), H @ A3(-1, 0, 0)
    g = _giro(d, roda) @ g
    f = _mesa()
    (arma or espada)().leva(f, X_haste(d, g), p.leva("RightHand", p.o.h["RightHand"] + A3(-.080, 0, -.048)))
    f.monta(Z, lambda V, N: .46 * np.clip((np.abs(N[:, 2]) - .15) / .6, 0, 1))
    f = _mesa()
    escudo().leva(f, *_escudo_no_braco(p))
    f.monta(Z, _gelo)
    return p


def X_haste(d, g):
    """Colunas = gume, chapa, haste."""
    g = unit(g - d * (g @ d))
    return np.stack([g, np.cross(d, g), d], 1)


def fotos_grande(Z, trab, quais, am, k, glb, **o):
    import fotos
    import sem_cavalo_b as B
    Z.limpar()
    materiais(Z)
    na_mao_jogo(Z, glb, **o)
    fotos.terreiro(Z)
    if "eg_mao" in quais:
        al = (-.50, 0, 1.10)
        B.luzes_b(Z, 8, 1.15, 1.6)
        Z.camera(Z.Vector(al) + Z.orbita(8, 3, 9.5), al, fov=math.degrees(2 * math.atan(1.20 / 9.5)))
        Z.render(trab / "eg_mao.png", (int(1080 * k), int(1100 * k)), am, .4)
    for q, az in (("eg_p1", -40), ("eg_p2", 70)):                      # a pega de perto, só para conferir
        if q in quais:
            al = (-.50, -.25, 1.08)
            B.luzes_b(Z, az, 1.2, 1.6)
            Z.camera(Z.Vector(al) + Z.orbita(az, 12, 5), al, fov=6.5)
            Z.render(trab / f"{q}.png", (int(900 * k), int(900 * k)), am, .4)
    rd = Z.bpy.context.scene.render
    for q, az, x0, x1 in (("eg_jf", 15, .355, .575), ("eg_jc", 200, .435, .655)):
        if q in quais:
            B.luzes_b(Z, az, 1.12)
            Z.camera(Z.Vector((0, 0, .95)) + Z.orbita(az, 42, 14), (0, 0, .95), fov=32)
            rd.use_border = rd.use_crop_to_border = True
            rd.border_min_x, rd.border_max_x, rd.border_min_y, rd.border_max_y = x0, x1, .30, .685
            Z.render(trab / f"{q}.png", (int(4096 * k), int(2304 * k)), am, .2)
            rd.use_border = rd.use_crop_to_border = False


# --------------------------------------------------------------------------
# Folha para o telemóvel
# --------------------------------------------------------------------------
TEXTO = [
    ("espada", "Espada e escudo", "A guarda é uma ferradura que abraça a lâmina. No escudo, a queixada do cavalo, de dentes para fora.", "Espada 1,12 m, uma mão  ·  Escudo 0,78 × 0,51 m", "A ferradura e a queixada, de perto"),
    ("machado", "Machado de guerra", "Uma meia-lua de mais de meio metro de gume, com um martelo atrás para lhe dar peso.", "1,56 m, duas mãos  ·  Gume 0,58 m", "A lâmina presa em osso de cavalo"),
    ("lanca", "Lança", "Ponta larga cravada na canela do cavalo, com a crina dele atada por baixo.", "2,41 m, duas mãos  ·  Ponta 0,54 m", "Ponta, osso e crina"),
    ("maca", "Maça", "Seis abas grossas de ferro fechadas sobre uma brasa que não se apaga.", "0,92 m, uma mão  ·  Cabeça 0,25 m", "A brasa presa no ferro"),
]


def folha_(trab):
    import folha as Fo
    from PIL import Image, ImageDraw
    W, M, V = 900, 24, 14
    U = W - 2 * M
    T_ = Image.new("RGB", (W, 20000), Fo.FUNDO)
    d = ImageDraw.Draw(T_)
    ac = lambda q, **o: Fo._acaba(trab / f"{q}.png", trab / f"_{q}.png", **o)  # noqa: E731

    def texto(t, y, tam, cor, passo=1.2):
        ft, lin = Fo.letra(tam), ""
        for w in t.split(" "):
            if d.textlength((lin + " " + w).strip(), font=ft) > U:
                d.text((M, y), lin, font=ft, fill=cor)
                y, lin = y + int(tam * passo), w
            else:
                lin = (lin + " " + w).strip()
        d.text((M, y), lin, font=ft, fill=cor)
        return y + int(tam * passo)

    def poe(im, x, y, w, h, **o):
        T_.paste(Fo.recorta(im, w, h, **o), (x, y))
        return y + h + V
    y = texto("As armas do Cavaleiro da Morte", 26, 50, Fo.CLARO)
    y = texto("Desenho para aprovar. Ainda não é o modelo do jogo.", y + 2, 32, "#A9AEB2") + 26
    m = (U - V) // 2
    for k, (n, nome, ideia, med, perto) in enumerate(TEXTO):
        d.rectangle((M, y, W - M, y + 3), fill="#3A3F49")
        y = texto(f"{k + 1}. {nome}", y + 24, 70, Fo.CLARO)
        y = texto(ideia, y + 6, 38, "#CFCBBF", 1.25)
        y = texto(med, y + 6, 32, Fo.LARANJA) + 14
        g = ac(f"solo_{n}_grande", brilho=.25, vinheta=.18)
        y = poe(g, M, y, U, int(U * g.height / g.width))
        if n == "espada":
            poe(ac("solo_espada_perto", brilho=.25, vinheta=.18), M, y, m, m)
            y = poe(ac("solo_espada_perto2", brilho=.25, vinheta=.18), M + m + V, y, m, m)
        else:
            y = poe(ac(f"solo_{n}_perto", brilho=.25, vinheta=.18), M, y, U, 678)
        y = texto(perto, y - 4, 32, "#A9AEB2") + 14
        y = poe(ac(f"mao_{n}"), M, y, U, U)
        y = texto("Na mão dele", y - 4, 32, "#A9AEB2") + 14
        for i, q in enumerate(("jf", "jc")):
            fim = poe(ac(f"{q}_{n}", vinheta=0), M + i * (m + V), y, m, m, zoom=1.12)
        y = texto("No jogo, de frente e de costas", fim - 4, 32, "#A9AEB2") + 44
    d.rectangle((M, y, W - M, y + 3), fill="#3A3F49")
    y = texto("As quatro no tamanho do jogo", y + 24, 46, Fo.CLARO) + 12
    for k, (n, *_) in enumerate(TEXTO):                                # 720p, sem ampliar
        im = Image.open(trab / f"_jf_{n}.png")
        im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
        l = min(m, im.width)
        T_.paste(im.crop(((im.width - l) // 2, im.height // 2 - 125, (im.width + l) // 2, im.height // 2 + 125)), (M + k % 2 * (m + V) + (m - l) // 2, y + k // 2 * (250 + V)))
    y += 500 + V + M
    Fo.grava(T_.crop((0, 0, W, y)), AQUI / "armas.jpg")


def folha_grande(trab):
    """`espada_grande.jpg`: uma coluna, para o telemóvel."""
    import folha as Fo
    from PIL import Image, ImageDraw
    W, M, V = 900, 24, 14
    U = W - 2 * M
    T_ = Image.new("RGB", (W, 9000), Fo.FUNDO)
    d = ImageDraw.Draw(T_)
    ac = lambda q, **o: Fo._acaba(trab / f"{q}.png", trab / f"_{q}.png", **o)  # noqa: E731

    def texto(t, y, tam, cor, passo=1.25):
        ft, lin = Fo.letra(tam), ""
        for w in t.split(" "):
            if d.textlength((lin + " " + w).strip(), font=ft) > U:
                d.text((M, y), lin, font=ft, fill=cor)
                y, lin = y + int(tam * passo), w
            else:
                lin = (lin + " " + w).strip()
        d.text((M, y), lin, font=ft, fill=cor)
        return y + int(tam * passo)

    def poe(im, y, **o):
        h = int(U * im.height / im.width)
        T_.paste(Fo.recorta(im, U, h, **o), (M, y))
        return y + h + V
    y = texto("A espada grande", 26, 72, Fo.CLARO)
    y = texto("1,44 m de ferro negro, para um braço só. A ferradura continua sendo a guarda, agora mais grossa, e segura os ombros da lâmina.", y + 4, 38, "#CFCBBF")
    y = texto("Desenho para aprovar. Ainda não é o modelo do jogo.", y + 6, 32, "#A9AEB2") + 18
    topo = y
    y = poe(ac("eg_cmp", brilho=.25, vinheta=.18), y)
    for t, m, x in (("Nova", "1,44 m", .285), ("Anterior", "1,12 m", .79)):
        for q, tam, dy, cor in ((t, 46, 20, Fo.CLARO), (m, 36, 74, Fo.LARANJA)):
            ft = Fo.letra(tam)
            yy = topo + dy + (0 if t == "Nova" else 230)
            d.text((M + U * x + (120 if t == "Nova" else 0) - (0 if t == "Nova" else d.textlength(q, font=ft) / 2), yy), q, font=ft, fill=cor)
    y = texto("As duas na mesma escala", y - 4, 34, "#A9AEB2") + 24
    y = poe(ac("eg_guarda", brilho=.25, vinheta=.18), y)
    y = texto("A guarda de perto: brasa quase apagada no fundo dos canais", y - 4, 34, "#A9AEB2") + 24
    y = poe(ac("eg_mao"), y)
    y = texto("Na mão dele, com o escudo", y - 4, 34, "#A9AEB2") + 24
    for q, t in (("eg_jf", "No jogo, de frente"), ("eg_jc", "No jogo, de costas")):
        im = ac(q, vinheta=0)
        p = im.resize((round(im.width * 1280 / 4096), round(im.height * 1280 / 4096)), Image.LANCZOS)        # como sai numa tela de 720 linhas
        cx = p.width // 2
        p = p.crop((cx - 115, 10, cx + 115, 230))
        y = poe(im, y)
        xi = W - M - p.width - 12
        d.rectangle((xi - 3, y - V - p.height - 15, xi + p.width + 2, y - V - 10), fill="#A9AEB2")
        T_.paste(p, (xi, y - V - p.height - 12))
        y = texto(t + ". No canto, o tamanho real", y - 4, 34, "#A9AEB2") + 24
    y += M
    print("[folha]", y)
    Fo.grava(T_.crop((0, 0, W, y)), AQUI / "espada_grande.jpg")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--trab", required=True)
    a.add_argument("--arma", nargs="*", default=["espada", "machado", "lanca", "maca"])
    a.add_argument("--so", nargs="*", default=["solo", "mao", "jogo", "folha"])
    a.add_argument("--glb", default=str(AQUI.parent / "cavaleiro-da-morte.glb"), help="modelo pintado, para as fotografias eg_*")
    a.add_argument("--roda", type=float, default=RODA)
    a.add_argument("--rijo", action="store_true", help="sem manta nem crina: para acertar a pose")
    a.add_argument("--amostras", type=int, default=48)
    a.add_argument("--escala", type=float, default=1.0)
    a = a.parse_args()
    trab = pathlib.Path(a.trab)
    trab.mkdir(parents=True, exist_ok=True)
    if a.so == ["folha_grande"]:
        return folha_grande(trab)
    if "folha" in a.so and set(a.so) == {"folha"}:
        return folha_(trab)
    if set(a.so) & {"cmp", "guarda", "eg_mao", "eg_jf", "eg_jc", "eg_p1", "eg_p2"}:
        import cena as Z
        if set(a.so) & {"cmp", "guarda"}:
            comparacao(Z, trab, a.amostras, a.escala, a.so)
        if set(a.so) & {"eg_mao", "eg_jf", "eg_jc", "eg_p1", "eg_p2"}:
            fotos_grande(Z, trab, a.so, a.amostras, a.escala, a.glb, roda=a.roda)
        return
    if set(a.so) & {"solo", "mao", "jogo"}:
        import cena as Z
        for n in a.arma:
            if "solo" in a.so:
                solo(Z, n, trab, a.amostras, a.escala)
            if {"mao", "jogo"} & set(a.so):
                fotos_mao(Z, n, trab, a.so, a.amostras, a.escala, not a.rijo)
            print("[armas]", n, flush=True)
    if "folha" in a.so:
        folha_(trab)


if __name__ == "__main__":
    main()
