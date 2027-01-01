"""Proposta 2: haste de cervo na ombreira esquerda, meia capa de lobo no ombro direito, casaco fechado de lado, correia larga e rodela.

Haste, ombreira e correia nascem em descanso (mm); a pele de lobo cai sobre a figura já em pose e leva pelo verdadeiro, em madeixas.
"""
import math

import numpy as np
from scipy import ndimage as ndi

import homem as Hm  # noqa: F401
import base as Ba
import lua_nova as Ln
import vestes as Ve
from base import curva, forma, gauss, haste, junta, liso, rebite, ruido, smax, smin, unit
from homem import A3, Corpo
from vestes import _ramos, costurada, par, tronco, vinca


# --------------------------------------------------------------------------
# Casaco
# --------------------------------------------------------------------------
FECHO = [(1520, 118), (1440, 152), (1300, 150), (1180, 128), (1100, 122), (960, 128), (760, 150)]   # a beira da banda que cruza, à esquerda


def _fecho(z):
    F = np.array(FECHO[::-1], float)
    return np.interp(z, F[:, 0], F[:, 1]).astype(np.float32)


class Saia(Corpo):
    """Corpo com o vão das pernas tapado: a aba cai por fora das duas coxas, sem rasgo ao meio."""

    def __init__(s):
        super().__init__(70)
        s.largo = Corpo(170)

    def h(s, P):
        w = liso(1050, 930, P[:, 2])
        return (super().h(P) * (1 - w) + s.largo.h(P) * w).astype(np.float32)


@costurada
def casaco(debrum=False):
    """debrum: só a faixa de couro da barra. Lã grossa e lisa até ao meio da coxa, cruzada para a esquerda; pregas presas pelo cinto, que abrem na aba."""
    c = Saia()

    def corte(q):
        ax = np.abs(q.x)
        g = np.where(q.z > 1390, ax - 226, -60.)
        r = np.hypot(q.x, (q.y + 22) * 1.02)
        g = smax(g, np.where(q.z > 1500, 70 - r, -60.), 8)
        bar = 752 + 12 * np.sin(np.arctan2(q.x, -(q.y + 25)) * 4) + 10 * gauss(q.x - 90, 60) * (q.y < 0)
        g = smax(g, np.maximum(bar - q.z, q.z - bar - 46) if debrum else bar - q.z, 6)
        g = smax(g, 30 * liso(1000, 800, q.z) - np.abs(q.y + 24 + .10 * (1000 - q.z)) - 200 * (ax < 60) - 60 * (q.z > 1000), 6)
        return smax(g, 26 * liso(990, 780, q.z) - np.abs(q.x - _fecho(q.z) - 10) - 200 * (q.y > -30) - 60 * (q.z > 990), 6)

    def prega(q):
        a = np.arctan2(q.x / 1.12, -(q.y + 25))
        return np.abs(np.sin(a * 7.5 + .5 * np.sin(a * 3) + .35 * np.sin(q.z / 70.)))

    def extra(q):
        ab = liso(1075, 800, q.z)
        ci = gauss(q.z - 1165, 62)
        puxa = vinca(q.P + np.stack([0 * q.x, 0 * q.x, .55 * np.abs(q.x)], 1), (130, 130, 40), 611)       # rugas que o cinto puxa
        alto = gauss(q.z - 1400, 90) * vinca(q.P + np.stack([0 * q.x, 0 * q.x, -.8 * q.x], 1), (140, 140, 46), 612)
        ban = 6 * (q.y < -30) * liso(4, -4, q.x - _fecho(q.z))
        return 24 * ab * (.35 + prega(q) ** .75) + 6.0 * ci * np.clip(puxa, -.2, 1) + 6.5 * np.clip(alto, -.2, 1) + 2.2 * ruido(q.P, 90, 613) + ban

    def qx(q):
        return .5 * liso(1040, 900, q.z) * liso(.9, 1, prega(q)) + .6 * gauss(q.x - _fecho(q.z), 5) * (q.y < -30)
    return dict(c=c, corte=corte, extra=extra, quina=qx, sobe=17 if debrum else 10, esp=6, rolo=4.6, chanfro=8, cai=2, ponto=9 if debrum else 14, passo=16, martelo=.3, lo=(-270, -290, 715), hi=(270, 200, 1610), vox=2.3, sem=61, gasta=8)


@costurada
def barra():
    """Debrum largo de couro na banda que cruza, do ombro à barra."""
    c = Corpo(70)
    return dict(c=c, corte=lambda q: smax(np.maximum(np.abs(q.x - _fecho(q.z) + 20) - 21, np.maximum(790 - q.z, q.z - 1478)), q.y + 30, 4), extra=lambda q: 24 * .9 * liso(1075, 800, q.z) + 1.5 * ruido(q.P, 60, 615), sobe=25, esp=5, ponto=8, comp=8, passo=13, fio=1.5,
                lo=(40, -290, 770), hi=(210, 0, 1500), vox=1.9, sem=62, gasta=7)


@costurada
def manga_lisa():
    """Manga larga de lã, sem gomos, com pregas atravessadas no cotovelo e folga que se junta no braçal."""
    c = Corpo(10, "braco")

    def extra(q):
        a = Ve.ANG(q)
        d = q.P + np.stack([26 * np.cos(a), 0 * a, 0 * a], 1)
        co, pu = gauss(q.x - 498, 90), gauss(q.x - 560, 50)
        e = 9 * liso(210, 330, q.x) * liso(620, 420, q.x) + 3.5 * ruido(q.P, (70, 60, 60), 621)
        return e + 6.0 * co * np.clip(vinca(d, (40, 120, 120), 622), -.2, 1) + 4.5 * pu * np.clip(vinca(d, (30, 100, 100), 623), -.2, 1) + 4 * gauss(q.x - 330, 70) * vinca(q.P, (110, 40, 40), 624)
    return dict(c=c, corte=lambda q: np.maximum(196 - q.x, q.x - 640), extra=extra, quina=lambda q: .5 * liso(.8, 1, vinca(q.P, (40, 120, 120), 622)) * gauss(q.x - 498, 90), sobe=8, esp=5, rolo=3.5, chanfro=6, ponto=0,
                lo=(180, -160, 1380), hi=(655, 125, 1630), vox=2.2, sem=63, gasta=5)


PAINEL2 = [(-120, 1196), (60, 1184), (106, 1200), (122, 1300), (122, 1420), (92, 1484), (20, 1470), (-120, 1480)]


@costurada
def painel():
    """Couro lavrado no peito: um ramo só, que sobe da cintura para o ombro da haste."""
    c = Corpo(70)
    r = _ramos("galhada", [[(-96, 16), (-60, 90), (4, 170), (62, 262)], [(-52, 96), (-74, 160), (-70, 232)], [(-10, 150), (-22, 210), (-10, 262)], [(-66, 76), (4, 92), (66, 138)], [(8, 172), (56, 180), (92, 208)]], 130, 290, folha=(31, 7.6), passo=12.5)
    cor = lambda q: smax(forma(q.x, q.z, PAINEL2, 14), q.y + 20, 8)  # noqa: E731
    mold = lambda q: -cor(q) - 24  # noqa: E731
    lav = lambda q: np.where(mold(q) > 3, r(q.x, q.z - 1192), 0)  # noqa: E731
    return dict(c=c, corte=cor, extra=lambda q: np.where(mold(q) > 3, 2.0 * lav(q), 0) + 2.6 * gauss(mold(q), 3.0) + 2.0 * ruido(q.P, 90, 631), quina=lambda q: np.maximum(.66 * liso(.5, .95, lav(q)), .6 * gauss(mold(q), 3.2)),
                sobe=29, esp=6, lo=(-150, -290, 1165), hi=(150, 0, 1505), vox=1.75, sem=64, martelo=.3)


def alamares():
    """Quatro botões de haste em alça de couro, na beira da banda."""
    pe = Corpo(70)
    bo, al = [], []
    for z in (1432, 1362, 1292, 1222):
        p, n = pe.assenta((float(_fecho(z)) + 6, -150, z), 38)
        p, n = p[0], n[0]
        t = unit(np.cross(n, (0, 0, 1.)))
        t = t * np.sign(t[0])
        q = np.array([p - t * 42 - n * 6, p - t * 20, p + t * 4 + n * 2])
        for dz in (-5, 5):
            al.append(Ve.tubo(q + A3(0, 0, dz), [3.2, 3.4, 3.2], 8, 2.0, quina=.4))
        bo.append(Ve.tubo(np.array([p - A3(0, 0, 20) + n * 4, p - A3(0, 0, 8) + n * 7, p + A3(0, 0, 8) + n * 7, p + A3(0, 0, 20) + n * 4]), [4.5, 7.5, 7.5, 4.0], 12, 1.5, quina=.5))
    return junta(bo), junta(al)


# --------------------------------------------------------------------------
# Cinto, correia, rodela
# --------------------------------------------------------------------------
@costurada
def cinto2():
    c = Corpo(70)
    d = lambda q: np.abs(q.z - 1112 - .02 * q.x) - 50  # noqa: E731
    return dict(c=c, corte=d, extra=lambda q: 4.0 * gauss(d(q) + 27, 3.0) + 1.4 * ruido(q.P, (90, 90, 30), 641) + 6 * liso(1075, 1040, q.z), sobe=33, esp=7, ponto=11, passo=14, lo=(-250, -280, 1030), hi=(250, 140, 1190), vox=2.0, sem=65, gasta=9)


def ferragem_cinto():
    pe = Corpo(70)
    out = []
    p, n = pe.assenta((34, -200, 1113), 41)
    out += Ve.fivela(p[0], n[0], (1, 0, 0), 116, 7.5)
    for x in (-58, -84, -110, -136):
        for z in (1134, 1090):
            a, b = pe.assenta((x, -185, z), 40)
            out.append(rebite(a[0], b[0], 6, 4))
    return junta(out)


def ponta2():
    """A ponta do cinto cai 220 à esquerda, com uma ponteira de ferro."""
    pe = Corpo(70)
    a, n = pe.assenta([(96, -190, 1138), (116, -180, 1100), (122, -175, 1040), (126, -172, 980), (132, -168, 915), (138, -165, 850)], 44)
    a = a + np.array([0, 6, 8, 14, 22, 30])[:, None] * n
    b = curva(a, 6.0)
    return Ve.R_fita(a, n, 48, 6), Ve.R_fita(b[-8:] + n[-1] * 1.5, np.repeat(n[-1:], 8, 0), 52, 8)


def _zc(x):
    return 1408 - .30 * (x + 30)


@costurada
def correia():
    """85 de largura, do ombro direito à axila esquerda, com um ramo lavrado ao comprido; dá a volta por trás."""
    c = Corpo(70)
    r = _ramos("correia", [[(0, 6), (3, 100), (-3, 200), (0, 330)]], 40, 340, folha=(27, 7.0), passo=12)

    def d(q):
        fr = (q.z - _zc(q.x)) * .958
        tr = (q.z - 1338 - .55 * (190 - q.x)) * .876
        w = liso(-30, 10, q.y)
        return np.abs(fr * (1 - w) + tr * w) - 42.5
    lav = lambda q: np.where((q.y < -20) & (d(q) < -12), r((q.z - _zc(q.x)) * .958, (q.x + 120) * 1.04), 0)  # noqa: E731
    return dict(c=c, corte=lambda q: smax(d(q), -150 - q.x, 4), extra=lambda q: 1.8 * lav(q) + 2.2 * gauss(d(q) + 12, 2.6) + 1.5 * ruido(q.P, 80, 651), quina=lambda q: np.maximum(.6 * liso(.5, .95, lav(q)), .5 * gauss(d(q) + 12, 3)),
                sobe=40, esp=7, ponto=6, passo=13, comp=8, fio=1.4, lo=(-170, -300, 1240), hi=(240, 160, 1600), vox=1.8, sem=66, martelo=.3)


ROD = (-22, 1408)


@costurada
def rodela(qual):
    """Disco de haste serrada, 120, com anéis e fendas; aro de ferro de 12."""
    c = Corpo(70)
    r = lambda q: np.hypot(q.x - ROD[0], q.z - ROD[1])  # noqa: E731
    k = dict(c=c, ponto=0, lo=(-110, -330, 1318), hi=(70, -90, 1498), vox=1.2, sem=67 + qual)
    if qual:
        return dict(k, corte=lambda q: np.abs(r(q) - 60) - 6.5, sobe=78, esp=20, rolo=2, chanfro=4, cai=2, martelo=.7)

    def extra(q):
        a = np.arctan2(q.z - ROD[1], q.x - ROD[0])
        rr = r(q) * (1 + .03 * np.sin(5 * a + 1))
        fe = sum(gauss(np.angle(np.exp(1j * (a - b - .012 * rr))) * rr, 1.0) * liso(l0, l0 + 6, rr) for b, l0 in ((.6, 10), (2.0, 22), (3.3, 8), (4.5, 26), (5.4, 16)))
        return .9 * np.sin(rr * 1.15) * liso(6, 16, rr) - 2.6 * fe + 3 * liso(54, 10, rr) + .6 * ruido(q.P, 9, 661)
    return dict(k, corte=lambda q: r(q) - 55, sobe=72, esp=16, rolo=0, chanfro=5, cai=2, extra=extra, quina=lambda q: .8 * liso(.3, 1, np.sin(r(q) * 1.15)), martelo=.2, gasta=4)


# --------------------------------------------------------------------------
# A haste
# --------------------------------------------------------------------------
TRONCO = [(240, -20, 1584, 32, 32), (256, 2, 1642, 30, 30), (272, 48, 1708, 28, 28), (278, 118, 1778, 26, 26), (270, 196, 1846, 24, 24), (250, 254, 1918, 24, 24), (232, 284, 1994, 33, 33)]
GALHOS = [[(262, 20, 1664, 26, 26), (306, -4, 1694, 23, 23), (350, -20, 1746, 23, 23), (372, -16, 1838, 33, 33)],
          [(277, 104, 1764, 25, 25), (322, 122, 1784, 22, 22), (364, 142, 1828, 22, 22), (378, 156, 1908, 32, 32)],
          [(271, 190, 1842, 23, 23), (304, 238, 1864, 21, 21), (338, 276, 1902, 22, 22), (350, 298, 1972, 31, 31)]]
OLHA = [(.10, -.60, .80), (.70, -.40, .60), (.45, .50, .74), (.25, .72, .65)]       # para onde olha cada corte: dois para a frente, dois para trás


def _pontas():
    """Cada ponta: (centro do corte, normal do corte, direção do galho)."""
    out = []
    for L, u in zip([TRONCO] + GALHOS, OLHA):
        p = np.array([q[:3] for q in L], float)
        t = unit(p[-1] - p[-2])
        u = unit(np.array(u))
        s = unit(u - t * (u @ t))
        out.append((p[-1] - t * 20, unit(t * math.cos(math.radians(60)) + s * math.sin(math.radians(60))), t))
    return out


def _ramo(P, k):
    """Campo de um só ramo (0 = tronco), com sulcos ao comprido e ainda sem corte."""
    def sulco(a, s):
        return 1 + .05 * np.sin(6 * a + 5 * np.sin(s * 5)) + .03 * np.sin(13 * a + 9 * s)
    d = haste(P, ([TRONCO] + GALHOS)[k], ref=(1, 0, 0), forma=sulco)
    return (d - .7 * ruido(P, (9, 9, 30), 671) - 1.4 * ruido(P, 46, 672)).astype(np.float32)


def _galhada(P):
    d = _ramo(P, 0)
    for k in (1, 2, 3):
        d = smin(d, _ramo(P, k), 16)
    return d


def _por_corte(P, k):
    """(distância ao ramo, altura sobre o plano do corte, distância ao centro)."""
    c, n, _ = _pontas()[k]
    return _ramo(P, k), ((P - c) @ n).astype(np.float32), np.linalg.norm(P - c, axis=1)


@Ba.peca
def galhada():
    """Uma só haste; quatro pontas cortadas em bisel, cada corte escavado a direito."""
    def f(P):
        d = np.full(len(P), 999., np.float32)
        poco = []
        for k in range(4):                                                 # cada ramo leva só o seu corte
            r, h, _ = _por_corte(P, k)
            poco.append(smax(r + 4.5, -h - 7, 0))
            d = smin(d, smax(r, h, 1.5), 16) if k else smax(r, h, 1.5)
        for p in poco:
            d = smax(d, -p, 1.0)
        return d.astype(np.float32)

    def quina(P):
        w = .10 + .22 * np.clip(ruido(P, (9, 9, 30), 671), 0, 2)
        for k in range(4):
            _, h, l = _por_corte(P, k)
            w = np.maximum(w, np.maximum(.8 * (l < 70) * liso(-5, -1, h), .5 * liso(130, 40, l)))
        return w, np.zeros(len(P), np.float32)
    return f, quina, (180, -80, 1560), (430, 380, 2030), 1.7


def _lume_galhada(P):
    w = np.zeros(len(P))
    P = P.astype(np.float32)
    for k in range(4):
        r, h, l = _por_corte(P, k)
        w = np.maximum(w, liso(70, 60, l) * 1.0 * liso(0, -3, h) * (r < -3.2))
    return w


@Ba.peca
def fundo_galhada():
    def f(P):
        out = np.full(len(P), 99., np.float32)
        for k in range(4):
            r, h, _ = _por_corte(P, k)
            out = np.minimum(out, np.maximum(r + 3, np.abs(h + 9) - 4))
        return out.astype(np.float32)
    return f, lambda P: (np.zeros(len(P), np.float32), np.zeros(len(P), np.float32)), (180, -80, 1560), (430, 380, 2030), 1.7


@Ba.peca
def roseta():
    """A base natural da haste: coroa de pérolas, limpa, sem osso."""
    p0, t = np.array([248., -8, 1606]), unit(np.array([22., 24, 50]))
    a = unit(np.cross(t, (0, 1., 0)))
    b = np.cross(t, a)

    def partes(P):
        v = P - p0
        h, x, y = v @ t, v @ a, v @ b
        return h, np.arctan2(y, x), np.hypot(x, y)

    def f(P):
        h, an, r = partes(P)
        R = 44 + 4.5 * np.abs(np.sin(an * 7.5 + .6 * np.sin(an * 2))) + 2.5 * ruido(P, 14, 681)
        return (np.hypot(np.maximum(r - R + 9, 0), h) - 11 - 2 * np.abs(np.sin(an * 7.5))).astype(np.float32)
    return f, lambda P: (.75 * liso(40, 50, partes(P)[2]), np.zeros(len(P), np.float32)), (170, -85, 1550), (325, 70, 1660), 1.5


@Ba.peca
def berco():
    """Berço de ferro forjado: prato de 130 sobre a copa, quatro garras e duas abraçadeiras de 35 que seguram a haste."""
    te = Ve._telha()
    cu = curva(np.array(TRONCO, float)[:, :3], 1.0)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cu, axis=0), axis=1))]
    an = [(cu[i], unit(cu[i + 4] - cu[i - 4])) for i in (int(np.argmin(np.abs(s - v))) for v in (74, 150))]

    def f(P):
        q = te(P)
        r = np.hypot(q.x - 236, q.y + 18)
        g = r - 66 - 3 * np.cos(4 * np.arctan2(q.y + 18, q.x - 236))
        d = smax(np.abs(q.h - 31 - 3 * liso(66, 30, r)) - 4, g, 3)
        dh = _galhada(P)
        for p, t in an:
            h = ((P - p) @ t).astype(np.float32)
            lo = np.linalg.norm(P - p, axis=1) < 80
            d = np.where(lo, smin(d, smax(np.abs(dh - 3) - 3.4, np.abs(h) - 17.5, 2), 3), d)
            d = np.where(lo, smin(d, smax(np.abs(dh - 5) - 4, np.abs(np.abs(h) - 15.5) - 2.6, 1.5), 1.5), d)
        p = an[0][0]                                                       # quatro garras do prato à primeira abraçadeira
        for k in range(4):
            b = math.pi / 4 + k * math.pi / 2
            x0, y0 = 236 + 54 * math.cos(b), -18 + 54 * math.sin(b)
            L = [(x0, y0, 1576, 8, 5), (x0 + 6, y0 + 8, 1606, 8, 5), (p[0] + 37 * math.cos(b), p[1] + 37 * math.sin(b), p[2] - 4, 8, 5)]
            d = smin(d, haste(P, L, ref=(math.cos(b), math.sin(b), 0), quina=3.0), 4)
        return (d - .5 * ruido(P, 24, 691)).astype(np.float32)

    def quina(P):
        w = np.zeros(len(P))
        for p, t in an:
            h = np.abs((P - p) @ t)
            w = np.maximum(w, .8 * gauss(h - 16, 3) * (np.linalg.norm(P - p, axis=1) < 70))
        return np.maximum(w, .35 * np.clip(ruido(P, 16, 692), 0, 1)), np.zeros(len(P), np.float32)
    return f, quina, (150, -110, 1520), (370, 130, 1790), 1.6


def ombro_da_haste(f):
    """Ombreira, berço e haste. Devolve (ponto, normal) de cada corte no mundo, em metros."""
    for k, o in enumerate(("LeftOmbro", "LeftOmbro", "LeftArm")):
        par(f, Ve.ombreira(k), "couro_negro", None, o, tom=(.3, .5, .2)[k])
    f.presa(Ve.rebites_ombreira(), "ferro", "LeftOmbro", tom=.5)
    f.presa(Ve.correia_ombreira(), "couro_castanho", "LeftArm", tom=.5)
    p = galhada()
    f.presa(p, "haste", "LeftOmbro", tom=.5, lume=_lume_galhada(p.V))
    f.presa(roseta(), "chifre", "LeftOmbro", tom=.5)
    f.presa(berco(), "ferro", "LeftOmbro", tom=.5)
    p = fundo_galhada()
    f.presa(p, "luar", "LeftOmbro", tom=.5, fundo=-_galhada(p.V) * .75 + 5, menos=np.full(len(p.V), -.25))
    R, _, _ = f.pose.quadro("LeftOmbro")
    return [(f.leva("LeftOmbro", c) / 1000, R @ n) for c, n, t in _pontas()]


# --------------------------------------------------------------------------
# A pele de lobo
# --------------------------------------------------------------------------
# decote em descanso, azimute da queda (0 = costas, -90 = direita dele, -180 = frente), través
DECOTE = [(-26, -112, 1528, -176, -560), (-56, -98, 1545, -158, -486), (-84, -66, 1566, -128, -400), (-96, -20, 1586, -98, -310), (-92, 24, 1598, -68, -220), (-58, 52, 1603, -36, -120), (0, 66, 1604, -6, 0), (52, 56, 1603, 14, 110), (78, 38, 1598, 26, 180)]
COMPR, NL, NC = 760, 96, 121


def pele_de_lobo(f, ralo=1.0, livre=None, raio=78):
    """Meia capa: couro por dentro, pelo por fora. livre: ponto do mundo (mm) onde o pelo é rapado (a rodela)."""
    import cabelo as H
    import cena as Z
    G, u, d, h = Ln.perfil(f, DECOTE, COMPR, NL, NC, .22)
    G = G * 1000
    s = np.linspace(0, COMPR, NL)[:, None]
    # pregas largas de coisa pesada, e uma gola que levanta na nuca
    pr = 15 * np.sin(u[None] / 34. + 1.1 * np.sin(u[None] / 120.)) * liso(160, 620, s)
    gola = 24 * np.sqrt(np.clip(1 - ((s - 34) / 52) ** 2, 0, 1)) * liso(-520, -300, u[None])
    fo = unit(d)
    G = G + fo[None] * (pr + gola)[..., None] + A3(0, 0, 1) * (.5 * gola)[..., None]
    for k in range(3):
        G[..., k] = ndi.gaussian_filter(G[..., k], (1.5, 1.5), mode="nearest")
    for _ in range(6):
        hh = h((G / 1000).reshape(-1, 3)).reshape(NL, NC) * 1000
        G = G + (fo[None] * .8 + A3(0, 0, .4)) * np.maximum(13 - hh, 0)[..., None]
    G = np.stack([ndi.zoom(G[..., k], 4, order=3) for k in range(3)], -1)
    m, n = G.shape[:2]
    w = np.linspace(u[0], u[-1], n)
    U, S = np.repeat(w[None], m, 0), np.repeat(np.linspace(0, COMPR, m)[:, None], n, 1)
    hem = np.interp(w, [-560, -500, -420, -330, -240, -140, -40, 60, 180], [470, 500, 420, 372, 410, 560, 640, 690, 660]) + 16 * np.sin(w / 23.) + 10 * np.sin(w / 9.1 + 1)
    vale = (S < hem[None]) & (U > -556 + .05 * S) & (U < 172)
    du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1)
    N = unit(np.cross(du, dv))
    N = N * np.sign((N * (G - A3(0, -30, 1300))).sum(-1).mean())
    id_ = np.arange(m * n).reshape(m, n)
    q = vale[:-1, :-1] & vale[1:, :-1] & vale[1:, 1:] & vale[:-1, 1:]
    a, b, c, e = id_[:-1, :-1][q], id_[1:, :-1][q], id_[1:, 1:][q], id_[:-1, 1:][q]
    Fq = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, e], 1)])
    for desl, mat in ((0, "pelo_couro"), (-5, "avesso")):                  # o couro por dentro
        V = (G + N * desl).reshape(-1, 3) / 1000
        f.panos.append((mat, V, Fq, mat, dict(loc=V, quina=np.zeros(len(V)), crista=np.zeros(len(V)), tom=np.full(len(V), .4)), 0))
    # madeixas
    rg = np.random.default_rng(21)
    area = np.linalg.norm(np.cross(du, dv), axis=-1) * vale
    nm = int(area.sum() / 120 / ralo)
    i = rg.choice(m * n, nm, p=(area / area.sum()).ravel())
    if livre is not None:
        i = i[np.linalg.norm(G.reshape(-1, 3)[i] - livre, axis=1) > raio]
        nm = len(i)
    P, n0, t0 = G.reshape(-1, 3)[i], N.reshape(-1, 3)[i], unit(du).reshape(-1, 3)[i]
    b0 = unit(np.cross(n0, t0))
    si, ui = S.reshape(-1)[i], U.reshape(-1)[i]
    tam = rg.uniform(62, 104, nm) * (1 - .25 * liso(300, 0, si))
    gira = .35 * ruido(P.astype(np.float32), 90, 701) + rg.normal(0, .16, nm)
    di = unit(t0 + b0 * gira[:, None] + A3(0, 0, -.25))
    alto = rg.uniform(9, 24, nm) + 12 * liso(90, 10, si)
    nf, K = int(44 / ralo), 7
    t = np.linspace(0, 1, K)[None, None, :, None]
    ang, ra = rg.uniform(0, 2 * math.pi, (nm, nf)), 10.5 * np.sqrt(rg.random((nm, nf)))
    R0 = (np.cos(ang) * ra)[..., None] * t0[:, None] + (np.sin(ang) * ra)[..., None] * b0[:, None]
    L = (tam[:, None] * rg.uniform(.62, 1.08, (nm, nf)))[..., None, None]
    X = P[:, None, None] + R0[:, :, None] * (1 - .80 * t ** .8) + di[:, None, None] * L * t          # os fios fecham em cunha para a ponta
    X = X + n0[:, None, None] * alto[:, None, None, None] * np.sin(np.clip(t * 1.25, 0, 1) * math.pi * .62) + A3(0, 0, -1) * (L * .16 * t ** 2)
    X = X + rg.normal(0, .9, (nm, nf, 1, 3)) * t * 3
    tom = np.clip(.5 + .22 * ruido(P.astype(np.float32), 70, 702) + rg.normal(0, .16, nm), 0, 1)
    lombo = liso(70, 0, np.abs(ui - 30)) * .6                              # a linha escura do lombo
    H.poe(Z, "pelo", X.reshape(-1, K, 3), np.repeat(tom, nf) + rg.normal(0, .08, nm * nf), np.repeat(np.clip(lombo + .30 * (tom < .3), 0, 1), nf)[:, None].repeat(K, 1), r=.00042, mat="pelo", afina=.15)
    f.colide.append(G[vale] / 1000)


def _aba_inteira(f, r, mat):
    """Veste o casaco com a passagem de uma coxa para a outra alargada: a aba não rasga ao meio."""
    ps = f.pose
    for p, m in zip(r, (mat, "linha")):
        if p is None:
            continue
        V0 = p.V / 1000.
        W = ps.pesos(V0, 24, .05).copy()
        e = liso(-110, 110, p.V[:, 0])
        for o in ("UpLeg", "Leg"):
            a, b = ps.i["Left" + o], ps.i["Right" + o]
            so = W[:, a] + W[:, b]
            W[:, a], W[:, b] = so * e, so * (1 - e)
        V, N = ps.veste(V0, p.N.astype(float), W)
        f._junta(V, N, p, m, .5, m == mat, {})


def veste(f):
    _aba_inteira(f, casaco(), "ardosia")
    _aba_inteira(f, casaco(True), "couro_castanho")
    par(f, Ve.gola(), "ardosia", tom=.3)
    for l in ("Left", "Right"):
        Ve.mangas(f, l, "ardosia", manga_lisa())
        par(f, Ve.sovaco(), "ardosia", l, tom=.5)
    tronco(f, painel(), "couro_negro", tom=.4)
    tronco(f, barra(), "couro_castanho", tom=.5)
    bo, al = alamares()
    tronco(f, bo, "chifre", tom=.5)
    tronco(f, al, "couro_luva", tom=.5)
    par(f, cinto2(), "couro_castanho", tom=.5)
    f.justa(ferragem_cinto(), "ferro", tom=.5)
    a, b = ponta2()
    f.justa(a, "couro_castanho", tom=.8)
    f.justa(b, "ferro", tom=.5)
    tronco(f, correia(), "couro_castanho", tom=.4)


def onde_rodela(f):
    p = A3(ROD[0], -205, ROD[1])[None] / 1000
    return f.pose.veste(p, W=f.pose.pesos(p, 24, .05))[0] * 1000


def veste_rodela(f):
    tronco(f, rodela(0), "chifre_claro", tom=.5)
    tronco(f, rodela(1), "ferro", tom=.5)
