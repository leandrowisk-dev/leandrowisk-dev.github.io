"""As peças próprias de cada proposta: elmos, ombros, peitos, fraldões, armas e o osso que as acompanha (mm, descanso)."""
import math

import numpy as np
from scipy.interpolate import PchipInterpolator

import campo as C
from armadura import tronco
from campo import cap, cava, curva, el, gauss, haste, liso, ruido, smax, smin, tubo as tubo_campo, v3  # noqa: F401
from cavalo import unit
from forja import Carta, chapa, domo, fivela, forma, junta, linha, peca, poligono, rebite, revolto, rret, tubo

A3 = lambda *p: np.array(p, float)  # noqa: E731
CAB = A3(0, -62, 1770)                                                  # centro da cabeça


# ==========================================================================
# Comum
# ==========================================================================
QUADRIL = [(1120, 0, -20, 180, 146, 120), (1060, 0, -20, 196, 158, 138), (980, 0, -20, 220, 176, 162), (880, 0, -20, 244, 196, 186), (740, 0, -20, 262, 214, 206)]


def quadril(lado="frente"):
    return revolto(QUADRIL, frente=-math.pi / 2 if lado == "frente" else math.pi / 2, passo=2.6, pot=2.2)


@peca
def cinto(larg=72, z=1112, sobe=9, esp=7):
    c = revolto(QUADRIL[:2] + [(1200, 0, -22, 178, 144, 112)], frente=math.pi / 2, passo=2.6, pot=2.2)
    f, q = chapa(c, lambda q: np.abs(q.z - z) - larg / 2, sobe=sobe, esp=esp, rolo=0, chanfro=6, cai=2.2, martelo=.4)
    return f, q, (-220, -200, z - 60), (220, 150, z + 60)


@peca
def aro_quadril(k):
    """Duas lâminas largas à volta da anca, por baixo do cinto."""
    c = quadril()
    a, b = ((1046, 1112), (986, 1062))[k]
    f, q = chapa(c, lambda q: np.maximum(np.abs(q.z - (a + b) / 2 + 10 * gauss(q.x, 60) * (q.y < 0)) - (b - a) / 2, 0 * q.x - 99), sobe=(5, 0)[k], chanfro=20, cai=5)
    return f, q, (-250, -220, 950), (250, 180, 1130)


@peca
def escarcela(b0, b1, z0, z1, bico=26, canto=30, tras=False, sobe=0, vinco=8, mossa=None):
    """Chapa pendente da coxa: larga, em bico rombo, com vinco ao meio."""
    c = quadril("tras" if tras else "frente")
    m, l = (b0 + b1) / 2, (b1 - b0) / 2
    pol = [(b0 + 8, z1), (b1 - 8, z1), (b1, z1 - 60), (b1 - 6, z0 + bico), (m, z0), (b0 + 6, z0 + bico), (b0, z1 - 60)]
    f, q = chapa(c, lambda q: forma(q.b, q.z, pol, canto), sobe=sobe, chanfro=26, cai=6, extra=lambda q: vinco * gauss(q.b - m, l * .16) + 3 * gauss(q.b - m, l * .7),
                 mossas=[(c.ab(0, 0)[0] * 0 + mossa[0], mossa[1], mossa[2])] if mossa else ())
    return f, q, (-300, -260, z0 - 20), (300, 230, z1 + 20)


def brasa_bola(c, r, sem=0):
    """Pedaço de carvão (mm)."""
    @peca
    def _brasa(c, r, sem):
        f = lambda P: el(P, c, r) + 3.2 * ruido(P, 24, 7 + sem) + 1.4 * ruido(P, 10, 8)  # noqa: E731
        return f, lambda P: (np.zeros(len(P)), np.zeros(len(P))), A3(*c) - A3(*r) * 1.3 - 8, A3(*c) + A3(*r) * 1.3 + 8, 2.0
    return _brasa(tuple(map(float, c)), tuple(map(float, r)), sem)


# ==========================================================================
# 1. O Cavaleiro sem Cavalo
# ==========================================================================
ELMO1 = [(1636, 0, -52, 96, 98, 92), (1690, 0, -58, 104, 116, 98), (1750, 0, -60, 110, 124, 106), (1810, 0, -60, 109, 118, 108), (1860, 0, -58, 95, 100, 96), (1896, 0, -56, 66, 70, 68), (1914, 0, -55, 34, 36, 36), (1920, 0, -55, 6, 6, 6)]


@peca
def elmo1():
    c = revolto(ELMO1, passo=2.0, pot=2.1)
    fenda = lambda q: rret(q.b, q.z - 5 * np.abs(q.b / 90) ** 2, -92, 92, 1766, 1783, 7) + 400 * (q.y > -60)  # noqa: E731
    f, q = chapa(c, lambda q: np.maximum(1642 - q.z, -fenda(q)), chanfro=14, cai=5, extra=lambda q: (13 * gauss(q.b, 12) * liso(1766, 1740, q.z) + 6 * gauss(q.z - 1800, 13) * liso(135, 100, np.abs(q.b))) * (q.y < -60))
    return f, q, (-135, -215, 1625), (135, 75, 1935), 2.0


QUEIXO1 = [(-448, 1606, 6, 6), (-440, 1606, 15, 30), (-420, 1608, 21, 42), (-350, 1628, 27, 46), (-270, 1650, 38, 62), (-205, 1668, 52, 92), (-140, 1680, 66, 119), (-60, 1684, 76, 128), (-10, 1686, 78, 122)]


@peca
def queixo1():
    """Babeira de ferro em forma de queixada: é a metade de baixo da cabeça do cavalo. Calha aberta em cima; lá dentro fica a fenda."""
    L = np.array(QUEIXO1, float)
    y = np.r_[np.linspace(-448, -420, 26)[:-1], np.linspace(-420, -10, 170)]
    zc, hh, hw = PchipInterpolator(L[:, 0], L[:, 1:], axis=0)(y).T
    t = np.linspace(-math.pi, math.pi, 230)
    sg = lambda v, e: np.sign(v) * np.abs(v) ** e  # noqa: E731
    S = np.stack([hw[:, None] * sg(np.sin(t), .85), y[:, None] + 0 * t, zc[:, None] - hh[:, None] * sg(np.cos(t), .85)], -1)
    c = Carta(S, np.stack([0 * y, y, zc], -1)[:, None], 115)
    topo = lambda q: np.interp(q.y, [-448, -400, -300, -190, -120, -20], [1612, 1624, 1668, 1722, 1752, 1764])  # noqa: E731
    f, q = chapa(c, lambda q: np.maximum(q.z - topo(q), q.y + 34 + .25 * (q.z - 1690)), chanfro=20, cai=4, rolo=6.5, extra=lambda q: 7 * gauss(q.z - topo(q) + 52, 13) * liso(-380, -330, q.y) * liso(-60, -110, q.y) + 9 * gauss(q.x, 9) * (q.z < 1660))
    return f, q, (-150, -470, 1580), (150, 10, 1790), 2.0


@peca
def nuca1(k):
    """Lâminas da nuca (barda do pescoço): cauda de lagosta."""
    z1 = 1884 - 62 * k
    r = np.interp(z1, [1620, 1700, 1780, 1884], [152, 138, 126, 116])
    c = revolto([(z1 - 92, 0, -44 + 2 * k, r + 22, r, r + 24), (z1 - 40, 0, -46 + 2 * k, r + 10, r, r + 10), (z1 + 10, 0, -48 + 2 * k, r - 3, r, r - 3)], frente=math.pi / 2, passo=2.2)
    lg = 172 + 12 * k
    f, q = chapa(c, lambda q: forma(q.b, q.z + .0010 * q.b ** 2, [(-lg, z1 - 84), (lg, z1 - 84), (lg, z1), (-lg, z1)], 18), chanfro=20, cai=5, extra=lambda q: 9 * gauss(q.b, 12))
    return f, q, (-220, -120, z1 - 170), (220, 200, z1 + 20), 2.2


def _garupa(q, S):
    return q


@peca
def garupa(lado):
    """Ombro: metade da garupa da barda. Casco liso, comprido da frente para trás."""
    ce = A3(256, -14, 1492)
    c = domo(ce, (192, 220, 150), unit((.60, 0, .80)), (0, -1, 0), abre=112, passo=2.8, pot=2.12)
    pol = [(-290, 1482), (-290, 1720), (290, 1720), (290, 1470), (150, 1446), (0, 1420), (-150, 1452)]

    def corte(q):
        g = forma(q.y + 14, q.z, pol, 40)
        return smax(g, 152 - q.x, 24)
    mossa = [((330, 128, 1560), (88, 74, 74), 15)] if lado else []
    f, q = chapa(c, corte, esp=7, rolo=7.5, chanfro=30, cai=8, mossas=mossa, extra=lambda q: 14 * gauss(q.y + 14, 17) * liso(150, 230, q.x) + 9 * liso(-46, -58, corte(q)) * -1 + 7 * gauss(np.abs(q.y + 14) - 96, 60))
    return f, q, (140, -260, 1360), (485, 250, 1690), 2.6


GARUPA = ((256, -14, 1492), (192, 220, 150), (.60, 0, .80))


@peca
def garupa_reforco():
    """Remendo de outro ferro por cima da garupa, junto ao pescoço: uma tira larga, com rebites."""
    c = domo(GARUPA[0], GARUPA[1], unit(GARUPA[2]), (0, -1, 0), abre=112, passo=2.8, pot=2.12)
    f, q = chapa(c, lambda q: smax(rret(q.x, q.y + 14, 158, 262, -176, 186, 40), 1500 - q.z, 20), sobe=9, esp=7, rolo=6.5, chanfro=22, cai=5, extra=lambda q: 8 * gauss(q.y + 14, 14) * liso(150, 230, q.x))
    return f, q, (130, -230, 1470), (300, 220, 1700), 2.4


def garupa_rebites():
    c = domo(GARUPA[0], GARUPA[1], unit(GARUPA[2]), (0, -1, 0), abre=112, passo=2.8, pot=2.12)
    return [rebite(p + n * 6, n, 10) for p, n in (c.perto((242, y, 1640 - .0022 * y * y)) for y in (-148, -88, 60, 122))]


@peca
def ombro_lamina(k, larg=1.0):
    """Lâminas que seguem o braço por baixo do casco (descanso do braço: eixo x)."""
    x0 = 300 + 58 * k
    r = 100 - 10 * k
    c = revolto([(x0 - 30, 1530, -16, r + 10, (r + 26) * larg, (r + 26) * larg), (x0 + 74, 1532, -17, r + 1, (r + 12) * larg, (r + 12) * larg)], "x", frente=0, passo=2.4)
    f, q = chapa(c, lambda q: rret(q.x, q.b, x0, x0 + 66, -178 + 14 * k, 178 - 14 * k, 24), chanfro=20, cai=5)
    return f, q, (x0 - 40, -170, 1380), (x0 + 90, 140, 1670), 2.4


PESCOCO = [(-96, 1600), (-70, 1572), (-36, 1550), (0, 1544), (36, 1550), (70, 1572), (96, 1600)]


@peca
def peito1(cima):
    c = tronco()
    if cima:
        pol = [(-250, 1340), (-150, 1316), (0, 1296), (150, 1316), (250, 1340), (282, 1392), (226, 1470), (196, 1560), (168, 1620)] + [(x, z) for x, z in PESCOCO[::-1]] + [(-168, 1620), (-196, 1560), (-226, 1470), (-282, 1392)]
        f, q = chapa(c, lambda q: forma(q.b, q.z, pol, 22), sobe=17, esp=7, rolo=7, chanfro=30, cai=8, extra=lambda q: 12 * gauss(q.b, 16) * liso(1560, 1480, q.z) + 6 * gauss(np.abs(q.b) - 110, 70) * gauss(q.z - 1430, 80), mossas=[((120, -190, 1370), 62, 11)])
        return f, q, (-270, -250, 1270), (270, 60, 1640), 2.5
    pol = [(-300, 1118), (0, 1096), (300, 1118), (312, 1250), (300, 1400), (0, 1420), (-300, 1400), (-312, 1250)]
    f, q = chapa(c, lambda q: forma(q.b, q.z, pol, 30), sobe=5, chanfro=26, cai=6, extra=lambda q: 14 * gauss(q.b, 15) * liso(1100, 1160, q.z))
    return f, q, (-270, -250, 1080), (270, 80, 1440), 2.5


COVA1 = (62, 1318)                                                    # centro do buraco das costas (b, z), do lado direito dele


@peca
def costas1():
    c = tronco("tras")
    pol = [(-300, 1112), (0, 1100), (300, 1112), (312, 1250), (286, 1392), (228, 1470), (204, 1560), (176, 1616), (80, 1604), (0, 1590), (-80, 1604), (-176, 1616), (-204, 1560), (-228, 1470), (-286, 1392), (-312, 1250)]
    vao = lambda q: np.hypot((q.b - COVA1[0]) / 82, (q.z - COVA1[1]) / 100) * 88 - 88  # noqa: E731
    f, q = chapa(c, lambda q: np.maximum(forma(q.b, q.z, pol, 24), -vao(q)), sobe=8, chanfro=24, cai=6, extra=lambda q: 9 * gauss(q.b, 14) * liso(1330, 1400, q.z))
    return f, q, (-270, -80, 1080), (270, 190, 1640), 2.5


def costela1(k, lado, quebra=False):
    """Costela de cavalo: nasce alta ao centro das costas, passa sob o braço e desce em arco para fechar no peito."""
    z = 1516 - 88 * k
    c, c2 = tronco("tras", 3.2), tronco("frente", 3.2)
    fim = 126 if quebra else 172 - 3 * k
    g = np.linspace(10, fim, 70)
    queda = np.array([0, 6, 48, 122, 128, 96]) * (1 - .06 * k)                     # desce pelo lado e torna a subir para o esterno
    zz = z - PchipInterpolator([0, 30, 80, 128, 150, 172], queda)(g)
    pts = []
    for a, h in zip(g, zz):
        ang = math.pi / 2 - lado * math.radians(a)                                 # a partir das costas (+y), pelo lado
        cc = c if a < 90 else c2
        i = np.argmin(np.abs(cc.g[:, 0, 2] - h))
        lin, nn = cc.g[i], cc.gN[i]
        u = unit((lin - [0, -25, h])[:, :2])
        j = np.argmax(u @ A3(math.cos(ang), math.sin(ang)))
        p = lin[j] + nn[j] * (27 + 14 * liso(95, 140, a))
        pts.append(np.r_[p, nn[j]])
    pts = np.array(pts)
    from scipy.ndimage import gaussian_filter1d
    pts = gaussian_filter1d(pts, 2.0, axis=0, mode="nearest")
    t = np.linspace(0, 1, len(pts))
    larg = np.interp(t, [0, .05, .16, .45, .70, .90, .96, 1], [20, 28, 24, 28, 33, 21, 23, 14]) * (1 - .05 * k)
    if quebra:
        larg = np.interp(t, [0, .06, .2, .6, 1], [18, 25, 21, 25, 27])
    grosso = np.interp(t, [0, .1, .5, .9, 1], [13, 12, 10, 9, 7])

    def f(P):
        cc = pts[:, :3]
        T = unit(np.gradient(cc, axis=0))
        N = unit(pts[:, 3:] - T * (T * pts[:, 3:]).sum(1, keepdims=True))
        B = np.cross(T, N)
        fino = np.linspace(0, len(cc) - 1, 420)
        I = lambda X: np.stack([np.interp(fino, np.arange(len(cc)), X[:, q]) for q in range(X.shape[1])], 1)  # noqa: E731
        cf, Tf, Nf, Bf = I(cc), I(T), I(N), I(B)
        lf, gf = np.interp(fino, np.arange(len(cc)), larg), np.interp(fino, np.arange(len(cc)), grosso)
        from scipy.spatial import cKDTree
        i = cKDTree(cf).query(P, workers=C.FIOS)[1]
        d = P - cf[i]
        x, y, w = (d * Bf[i]).sum(1), (d * Nf[i]).sum(1), (d * Tf[i]).sum(1)
        q = np.clip(x / lf[i], -1.4, 1.4)
        y = y + 8 * q ** 2 - 3.5 * gauss(q + .35, .3)                                  # abaulada, com a quina do costado
        r = (np.abs(x / lf[i]) ** 2.2 + np.abs(y / gf[i]) ** 2.2 + np.abs(w / 16) ** 2.2 + 1e-9) ** (1 / 2.2)
        s = (r - 1) * np.minimum(gf[i], 11)
        if quebra:
            s = smax(s, (P - v3(cf[-1])) @ v3(Tf[-1]) + 8 + 9 * ruido(P, 13, 5), 1.5)
        return (s + 1.0 * ruido(P, 46, 3) + .3 * ruido(P, 14, 6)).astype(np.float32)
    lo, hi = pts[:, :3].min(0) - 46, pts[:, :3].max(0) + 46
    V, F = C.guardar(f"cav_costela{k}{lado}{quebra}", lambda: C.maiores(*C.malhar(f, lo, hi, 2.2), .05), np.round(pts, 1).tobytes().hex(), f.__code__.co_code.hex(), repr([c for c in f.__code__.co_consts if not hasattr(c, "co_code")]))
    return V, F, pts


@peca
def lanca(comp=2300):
    """Lança lisa: ferro largo em folha, com nervura, alvado comprido e conto. z ao longo, ponta em cima."""
    def f(P):
        z = P[:, 2]
        r = np.hypot(P[:, 0], P[:, 1])
        T = comp - 400
        w = np.interp(z, [T + 40, T + 70, T + 120, T + 230, T + 330, T + 398, T + 402], [12, 50, 62, 47, 25, 2, .5])
        t = np.interp(z, [T + 40, T + 150, T + 398], [13, 11, 3])
        folha = (np.abs(P[:, 0]) / w + np.abs(P[:, 1]) / t - 1) * t * .92
        folha = smax(folha, np.maximum(T + 30 - z, z - T - 402), 2)
        nerv = np.maximum(np.hypot(P[:, 0], P[:, 1] * .75) - np.interp(z, [T, T + 330], [13, 3]), np.maximum(T - z, z - T - 340))
        alv = np.maximum(r - np.interp(z, [T - 170, T - 150, T + 60], [34, 31, 17]), np.maximum(T - 170 - z, z - T - 70))
        for k in (T - 160, T - 20):
            alv = smin(alv, np.maximum(r - np.interp(k, [T - 170, T + 60], [38, 27]), np.abs(z - k) - 9), 3)
        d = smin(folha, smin(nerv, alv, 5), 6)
        conto = np.maximum(r - np.interp(z, [-6, 20, 110], [12, 28, 30]), np.maximum(-6 - z, z - 110))
        return smin(d, conto, 1).astype(np.float32)

    def q(P):
        z = P[:, 2]
        T = comp - 400
        w = np.interp(z, [T + 40, T + 70, T + 120, T + 230, T + 330, T + 398], [12, 50, 62, 47, 25, 2])
        return np.where(z > T + 30, liso(.70, .92, np.abs(P[:, 0]) / w) * .95, .25), np.zeros(len(P))
    return f, q, (-76, -46, -20), (76, 46, comp + 20), 2.0


@peca
def haste_pau(comp, r, z0=0, torto=5):
    """Haste de freixo, quase direita, com nós."""
    def f(P):
        z = P[:, 2]
        x = P[:, 0] - torto * np.sin(z / comp * 5)
        y = P[:, 1] - torto * .6 * np.sin(z / comp * 7 + 1)
        a = np.arctan2(y, x)
        return np.maximum(np.hypot(x, y) - r * (1 + .03 * np.cos(6 * a)) + .7 * ruido(P, (14, 14, 160), 3) - 1.6 * gauss(ruido(P, (60, 60, 240), 5) - 1.6, .4), np.maximum(z0 - z, z - comp)).astype(np.float32)
    return f, lambda P: (.2 + .5 * liso(.6, 1.8, ruido(P, (20, 20, 160), 3)), np.zeros(len(P))), (-r - 14, -r - 14, z0 - 5), (r + 14, r + 14, comp + 5), 2.2


# ==========================================================================
# 2. A Companhia às Costas
# ==========================================================================
ELMO2 = [(1640, 0, -56, 100, 104, 94), (1690, 0, -60, 113, 126, 106), (1750, 0, -62, 121, 136, 116), (1810, 0, -62, 121, 130, 118), (1856, 0, -61, 106, 110, 104), (1890, 0, -60, 76, 80, 78), (1910, 0, -60, 42, 44, 44), (1917, 0, -60, 6, 6, 6)]


@peca
def elmo2():
    c = revolto(ELMO2, passo=2.0, pot=2.15)
    fenda = lambda q: rret(q.b, q.z, -98, 98, 1764, 1786, 9) + 400 * (q.y > -60)  # noqa: E731
    f, q = chapa(c, lambda q: np.maximum(1646 - q.z, -fenda(q)), chanfro=14, cai=4, extra=lambda q: 9 * gauss(q.z - 1803, 14) * liso(190, 150, np.abs(q.b)) * (q.y < 0) + 6 * gauss(q.x, 9) * liso(1800, 1830, q.z),
                 mossas=[((52, -150, 1846), (52, 60, 44), 13)])
    return f, q, (-150, -235, 1630), (150, 85, 1935), 2.0


@peca
def viseira2():
    c = revolto(ELMO2, passo=2.0, pot=2.15)
    f, q = chapa(c, lambda q: forma(q.b, q.z, [(-196, 1690), (-90, 1652), (0, 1628), (90, 1652), (196, 1690), (206, 1772), (130, 1770), (0, 1756), (-130, 1770), (-206, 1772)], 14), sobe=9, chanfro=20, cai=5,
                 extra=lambda q: 30 * gauss(q.b, 26) * liso(1630, 1700, q.z) + 10 * gauss(q.b, 70))
    return f, q, (-160, -270, 1610), (160, 40, 1795), 2.0


@peca
def gola2(k):
    r = (138, 158)[k]
    z0, z1 = ((1592, 1664), (1550, 1612))[k]
    c = revolto([(z0 - 20, 0, -34, r + 18, r + 16, r + 10), (z1 + 10, 0, -40, r - 8, r - 2, r - 6)], passo=2.2)
    f, q = chapa(c, lambda q: np.maximum(z0 - q.z - 24 * gauss(q.x, 70) * (q.y < 0), q.z - z1), chanfro=18, cai=4)
    return f, q, (-200, -230, 1520), (200, 160, 1690), 2.2


MORTO_E = [(0, 0, 0, 128, 146, 146), (90, 0, 0, 132, 150, 150), (180, 0, 0, 126, 142, 142), (232, 0, 0, 104, 118, 118), (258, 0, 0, 62, 70, 70), (268, 0, 0, 6, 6, 6)]
MORTO_D = [(0, 0, 0, 124, 140, 140), (80, 0, 0, 130, 148, 146), (160, 0, -6, 122, 138, 136), (220, 0, -14, 88, 104, 102), (262, 0, -22, 38, 46, 46), (276, 0, -25, 5, 5, 5)]


@peca
def elmo_morto(lado):
    """Elmo vazio que serve de ombro. Eixo z = topo do elmo; a cara olha para -y."""
    if lado == "E":
        c = revolto(MORTO_E, passo=2.4, pot=2.3)
        fenda = lambda q: rret(q.b, q.z, -104, 104, 128, 158, 11) + 400 * (q.y > 0)  # noqa: E731
        f, q = chapa(c, lambda q: np.maximum(4 - q.z + 16 * gauss(q.b - 70, 50), -fenda(q)), esp=7, rolo=7, chanfro=22, cai=6,
                     extra=lambda q: 10 * gauss(q.z - 178, 12) * (q.y < 0) * liso(200, 150, np.abs(q.b)), mossas=[((40, -30, 262), (120, 110, 90), 26), ((-120, -70, 70), (50, 70, 56), 18)])
    else:
        c = revolto(MORTO_D, passo=2.4, pot=2.1)
        boca = lambda q: forma(q.b, q.z, [(-112, -40), (112, -40), (122, 70), (92, 150), (0, 172), (-92, 150), (-122, 70)], 34) + 400 * (q.y > 10)  # noqa: E731
        rasgo = lambda q: linha(q.b, q.z, [(150, 0), (164, 60), (150, 116)]) - np.interp(q.z, [0, 116], [17, 2])  # noqa: E731
        f, q = chapa(c, lambda q: np.maximum(np.maximum(4 - q.z, -boca(q)), -rasgo(q)), esp=7, rolo=7, chanfro=24, cai=6, extra=lambda q: 10 * gauss(q.x, 10) * (q.z > 150),
                     mossas=[((-70, 40, 210), (90, 90, 80), 30)])
    return f, q, (-175, -200, -20), (175, 190, 300), 2.6


@peca
def peito2(k):
    """Três chapas de três homens, em diagonal."""
    c = tronco()
    base = [(-300, 1112), (0, 1092), (300, 1112), (312, 1250), (290, 1392), (226, 1470), (196, 1560), (168, 1620)] + PESCOCO[::-1] + [(-168, 1620), (-196, 1560), (-226, 1470), (-290, 1392), (-312, 1250)]
    # corte diagonal: sobe para o ombro esquerdo dele
    n = unit(A3(.30, 1.0))
    lim = [None, 1292, 1392][k]

    def corte(q):
        g = forma(q.b, q.z, base, 24)
        if lim:
            g = smax(g, lim + 14 * np.sin(q.b / 90) - (q.b * n[0] + q.z * n[1]) / np.linalg.norm(n) * 1.0 + 0 * q.b, 16)
        return g
    f, q = chapa(c, corte, sobe=(5, 15, 25)[k], esp=7, rolo=7, chanfro=30, cai=8, extra=lambda q: 10 * gauss(q.b, 90), mossas=[((-120, -196, 1440), (80, 60, 70), 15)] if k == 2 else [((130, -190, 1190), 64, 9)] if k == 0 else ())
    return f, q, (-280, -270, 1070), (280, 80, 1640), 2.5


@peca
def costas2():
    c = tronco("tras")
    pol = [(-300, 1112), (0, 1100), (300, 1112), (312, 1250), (286, 1392), (228, 1470), (204, 1560), (176, 1616), (80, 1604), (0, 1590), (-80, 1604), (-176, 1616), (-204, 1560), (-228, 1470), (-286, 1392), (-312, 1250)]
    f, q = chapa(c, lambda q: forma(q.b, q.z, pol, 24), sobe=8, chanfro=24, cai=6)
    return f, q, (-270, -80, 1080), (270, 190, 1640), 2.5


@peca
def travessa():
    """Barra das costas com sete encaixes. Local: x de través, y para trás, z para cima."""
    def f(P):
        d = smax(np.abs(P[:, 2]) - 36, smax(np.abs(P[:, 0]) - 214, np.abs(P[:, 1]) - 17, 6), 6)
        for x in np.linspace(-168, 168, 7):
            d = smin(d, smax(np.abs(P[:, 0] - x) - 27, smax(np.abs(P[:, 2] - 4) - 46, np.abs(P[:, 1] - 14) - 22, 6), 7), 3)
        return (d + .4 * ruido(P, 50, 3)).astype(np.float32)

    def q(P):
        a = np.sort(np.stack([36 - np.abs(P[:, 2]), 214 - np.abs(P[:, 0]), 17 - np.abs(P[:, 1])], 1), 1)
        return np.clip(liso(9, 2, a[:, 1]), 0, 1) * .8, np.zeros(len(P))
    return f, q, (-240, -30, -60), (240, 50, 70), 2.4


@peca
def espada_partida(comp, larg, torto=0.0, partida=True, sem=0):
    """Só a folha: nasce no encaixe e sobe. z ao longo."""
    def f(P):
        z = P[:, 2]
        x = P[:, 0] - torto * (z / comp) ** 2 * 90
        y = P[:, 1] - 22 * torto * np.sin(z / comp * 3)
        w = larg / 2 * np.interp(z, [0, comp * .8, comp], [1, .86, .70 if partida else .04])
        t = 7.0
        d = (np.abs(x) / w + np.abs(y) / (t * 1.5) - 1) * t
        d = smax(d, np.abs(y) - t + 3.4 * gauss(x, larg * .11) * liso(comp * .78, comp * .6, z), 1)
        if partida:
            d = smax(d, (z - comp + 70 + .9 * x * (1 if sem % 2 else -1) + 13 * ruido(P, 24, 3 + sem)), 1.5)
        for k in range(3):                                             # bocas no fio
            zz = comp * (.35 + .2 * k + .05 * sem % .1)
            d = cava(d, el(P, (larg / 2 * (1 if (k + sem) % 2 else -1) + 2, 0, zz), (8, 30, 12)), 2)
        return np.maximum(d, -20 - z).astype(np.float32)

    def q(P):
        x = P[:, 0] - torto * (P[:, 2] / comp) ** 2 * 90
        return liso(.68, .95, np.abs(x) / (larg / 2 * .9)) * .9 + .12, np.zeros(len(P))
    m = abs(torto) * 95 + larg
    return f, q, (-m, -50, -25), (m, 50, comp + 20), 2.0


@peca
def haste_lascada(comp, r, sem=0):
    def f(P):
        z = P[:, 2]
        a = np.arctan2(P[:, 1], P[:, 0])
        d = np.hypot(P[:, 0], P[:, 1]) - r + .8 * ruido(P, (12, 12, 150), 3)
        L = comp - 60 + 70 * ruido(np.stack([np.cos(a) * 40, np.sin(a) * 40, z * .10], 1).astype(np.float32), 22, 5 + sem) + 26 * ruido(np.stack([P[:, 0], P[:, 1], z * .06], 1).astype(np.float32), 9, 6)
        return np.maximum(np.maximum(d, (z - L) * .35), -20 - z).astype(np.float32)
    return f, lambda P: (np.clip(.2 + .8 * liso(comp - 170, comp - 60, P[:, 2]), 0, 1), np.zeros(len(P))), (-r - 6, -r - 6, -25), (r + 6, r + 6, comp + 160), 2.0


@peca
def ferro_lanca(dobra=0.0, larg=95, comp=300):
    """Ferro de lança em folha; `dobra` vira a ponta. Origem no alvado."""
    def f(P):
        z = P[:, 2]
        x = P[:, 0] - dobra * np.clip((z - 90) / 200, 0, None) ** 1.6 * 100
        w = np.interp(z, [30, 80, 130, 220, comp], [10, larg * .42, larg / 2, larg * .30, .6])
        d = (np.abs(x) / w + np.abs(P[:, 1]) / 11 - 1) * 10
        d = smax(d, np.maximum(20 - z, z - comp), 2)
        d = smin(d, np.maximum(np.hypot(x, P[:, 1] * .8) - np.interp(z, [0, comp * .85], [15, 3]), np.maximum(-z, z - comp * .85)), 5)
        r = np.hypot(P[:, 0], P[:, 1])
        return smin(d, np.maximum(r - np.interp(z, [-110, 60], [34, 17]), np.maximum(-110 - z, z - 60)), 4).astype(np.float32)

    def q(P):
        x = P[:, 0] - dobra * np.clip((P[:, 2] - 90) / 200, 0, None) ** 1.6 * 100
        w = np.interp(P[:, 2], [30, 80, 130, 220, comp], [10, larg * .42, larg / 2, larg * .30, .6])
        return np.where(P[:, 2] > 40, liso(.7, .95, np.abs(x) / w), .2) * .9, np.zeros(len(P))
    m = larg + abs(dobra) * 130
    return f, q, (-m, -40, -120), (m, 40, comp + 10), 2.0


@peca
def machado(comp=1450):
    """Machado de guerra, z ao longo do cabo, cabeça em cima, gume para +x. Só o ferro."""
    H = comp - 150
    FIO = [(196, -168), (230, -80), (236, 10), (214, 96), (168, 160)]

    def perfil(P):
        x, z = P[:, 0], P[:, 2] - H
        pol = [(-20, -44), (60, -50), (120, -92), (176, -172), (206, -160), (232, -80), (240, 6), (222, 90), (180, 160), (150, 156), (110, 86), (60, 54), (-20, 50)]
        return x, z, poligono(x, z, pol)

    def f(P):
        x, z, g = perfil(P)
        t = np.interp(x, [-20, 60, 150, 236], [27, 17, 9, 1.6])
        fio = np.clip(np.interp(z, [p[1] for p in FIO], [p[0] for p in FIO]) - x, 0, 60)
        t = np.minimum(t, 1.2 + fio * .30)
        d = smax(np.abs(P[:, 1]) - t, g, 3)
        r = np.hypot(P[:, 0], P[:, 1])
        d = smin(d, smax(np.hypot(P[:, 0] * .9, P[:, 1]) - 34, np.abs(z) - 66, 5), 10)
        d = smin(d, smax(smax(np.abs(P[:, 1]) - 21, np.abs(z) - 30, 6), smax(-x - 104, x, 4), 6), 8)           # martelo atrás
        d = smin(d, smax(np.maximum(np.abs(P[:, 1]) - 30, np.abs(z) - 38), np.abs(x + 98) - 14, 6), 4)
        for a in (0, math.pi):                                                                                     # talas pelo cabo abaixo
            d = smin(d, smax(np.hypot(P[:, 0], P[:, 1] - 24 * math.cos(a)) - 10, np.abs(z + 170) - 130, 4), 3)
        d = smin(d, np.maximum(r - 30, np.abs(z + 300) - 11), 2)
        return smin(d, np.maximum(r - 28, np.abs(P[:, 2] - 22) - 26), 2).astype(np.float32)

    def q(P):
        x, z, g = perfil(P)
        fio = np.interp(z, [p[1] for p in FIO], [p[0] for p in FIO]) - x
        return np.maximum(liso(46, 12, fio) * (x > 60), liso(-9, -2, g) * .6 * (np.abs(z) < 190)), np.zeros(len(P))
    return f, q, (-130, -45, -10), (262, 45, comp + 40), 2.2


# ==========================================================================
# 3. A Última Guarda
# ==========================================================================
ELMO3 = [(1596, 0, -52, 114, 128, 114), (1680, 0, -56, 120, 140, 120), (1770, 0, -56, 126, 144, 124), (1830, 0, -54, 126, 138, 124), (1900, 0, -52, 115, 122, 116), (1965, 0, -50, 100, 100, 102)]


@peca
def elmo3(k):
    """Três chapas: a face de baixo, a testa pesada, que faz pala direita sobre a fenda, e o tampo chato. Sem reforço ao alto: com a fenda faria uma cruz."""
    c = revolto(ELMO3, passo=2.2, pot=2.2)
    if k == 0:
        f, q = chapa(c, lambda q: np.maximum(1600 - q.z, q.z - 1762), sobe=0, chanfro=16, cai=4, rolo=6)
    elif k == 1:
        # à frente acaba na fenda; atrás desce até à nuca
        baixo = lambda q: np.where(q.y < -40, 1784 - q.z, np.maximum(1690 - q.z, np.minimum(1784 - q.z, -(q.y + 40))))  # noqa: E731
        f, q = chapa(c, lambda q: np.maximum(baixo(q), q.z - 1940),
                     sobe=8, chanfro=26, cai=7, rolo=7.5, extra=lambda q: 16 * gauss(q.z - 1800, 30) * liso(-40, -90, q.y) * liso(210, 150, np.abs(q.b)), mossas=[((-70, 70, 1862), (76, 70, 66), 17)])
    else:
        t = np.linspace(0, 1, 60)[:, None]
        a = np.linspace(-math.pi, math.pi, 281)
        r = np.interp(t, [0, .70, .84, 1], [2, 76, 103, 111])
        z = np.interp(t, [0, .70, .84, 1], [1968, 1965, 1946, 1906])
        S = np.stack([r * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .9, -52 + r * 1.04 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .9, z + 0 * a], -1)
        c = Carta(S, (0, -46, 1850), 140, True)
        f, q = chapa(c, lambda q: 1914 - q.z, sobe=14, chanfro=0, rolo=6.5)
    return f, q, (-175, -235, 1580), (175, 115, 2010), 2.2


@peca
def gola3():
    """Aro que sobe até à fenda; atrás é mais baixo."""
    c = revolto([(1520, 0, -34, 214, 192, 160), (1590, 0, -40, 180, 184, 152), (1680, 0, -48, 170, 186, 152), (1770, 0, -50, 174, 192, 156)], passo=2.4, pot=2.1)
    topo = lambda q: np.interp(q.y, [-230, -120, 60, 130], [1738, 1746, 1716, 1700])  # noqa: E731
    f, q = chapa(c, lambda q: np.maximum(1540 - q.z - 26 * gauss(q.x, 90) * (q.y < 0), q.z - topo(q)), esp=8, rolo=9, chanfro=30, cai=9, extra=lambda q: 9 * gauss(q.z - 1612, 16))
    return f, q, (-235, -260, 1495), (235, 150, 1775), 2.4


@peca
def ombro3(k):
    """Telhas: três chapas a pique por lado."""
    m = (0, 1, 2)[k]
    c = Carta(_telha(), (150, -20, 1400), 0)
    a0, a1 = ((6, 212), (182, 352), (322, 486))[m]
    l = (190, 180, 168)[m]
    f, q = chapa(c, lambda q: rret(q.a, q.y + 18, a0, a1, -l, l, 26), sobe=(18, 9, 0)[m], esp=8, rolo=8, chanfro=32, cai=9,
                 extra=lambda q: 5 * gauss(q.y + 18, 90), mossas=[((420, -110, 1250), (70, 80, 60), 14)] if m == 2 else ())
    return f, q, (110, -250, 1160), (500, 210, 1690), 2.6


def _telha():
    pts = curva([(150, 1630), (246, 1632), (340, 1602), (394, 1530), (412, 1430), (422, 1320), (428, 1200)], 3)
    y = np.linspace(-214, 178, 150)
    S = np.stack([np.repeat(pts[:, 0:1], 150, 1), np.repeat(y[None], len(pts), 0), np.repeat(pts[:, 1:2], 150, 1)], -1)
    k = np.abs((y + 18) / 196) ** 2.6
    S[..., 0] -= 78 * k * np.clip((pts[:, :1] - 150) / 200, 0, 1)
    S[..., 2] -= 46 * k * np.clip((pts[:, 1:2] - 1300) / 250, 0, 1)
    return S


GRADE = (1196, 1478)


@peca
def peito3():
    c = tronco()
    pol = [(-300, 1112), (0, 1096), (300, 1112), (312, 1250), (290, 1392), (232, 1480), (206, 1560), (176, 1612), (0, 1600), (-176, 1612), (-206, 1560), (-232, 1480), (-290, 1392), (-312, 1250)]
    vao = lambda q: rret(q.b, q.z, -152, 152, GRADE[0], GRADE[1], 22)  # noqa: E731
    f, q = chapa(c, lambda q: np.maximum(forma(q.b, q.z, pol, 26), -vao(q)), sobe=14, esp=9, rolo=8, chanfro=28, cai=9)
    return f, q, (-280, -250, 1070), (280, 80, 1640), 2.5


@peca
def grade3():
    """Grade levadiça: cinco barras em bico e duas faixas. As barras acabam na faixa de cima, para não fazerem cruzes."""
    c = tronco()

    def f(P):
        q = c(P)
        d = np.full(len(P), 90.0, np.float32)
        for k in range(5):
            b0 = -112 + 56 * k
            b = q.b - b0 + (18 * gauss(q.z - 1330, 60) if k == 1 else 0)
            h = q.h - 12 - (16 * gauss(q.z - 1330, 55) if k == 1 else 0)
            w = np.interp(q.z, [1168, 1212, 1500], [1.5, 14, 14])
            d = np.minimum(d, smax((np.abs(b) + np.abs(h) - w * 1.25) * .72, smax(np.abs(b) - w, np.maximum(q.z - 1462, 1166 - q.z), 2), 2))
        for z in (1452, 1236):
            d = smin(d, smax(np.abs(q.z - z) - 20, smax(np.abs(q.h - 21) - 5, np.abs(q.b) - 172, 3), 3), 2)
        return d.astype(np.float32)

    def w(P):
        q = c(P)
        return np.clip(.75 * liso(14, 24, q.h) * gauss(np.abs((q.b + 140) % 56 - 28) - 0, 9) + .35 * (np.abs(np.abs(q.z - 1344) - 108) < 24), 0, 1), np.zeros(len(P))
    return f, w, (-210, -260, 1150), (210, -90, 1515), 2.0


@peca
def costas3():
    c = tronco("tras")
    pol = [(-300, 1112), (0, 1100), (300, 1112), (312, 1250), (286, 1392), (232, 1480), (208, 1560), (180, 1620), (0, 1612), (-180, 1620), (-208, 1560), (-232, 1480), (-286, 1392), (-312, 1250)]
    fr = lambda q: np.minimum(np.minimum(rret(q.b, q.z, -112, 112, 1466, 1488, 9), rret(q.b, q.z, -106, 106, 1508, 1530, 9)), rret(q.b, q.z, -98, 98, 1550, 1572, 9))  # noqa: E731
    f, q = chapa(c, lambda q: np.maximum(forma(q.b, q.z, pol, 24), -fr(q)), sobe=10, esp=8, chanfro=10, cai=4, rolo=6)
    return f, q, (-270, -80, 1080), (270, 200, 1650), 2.4


@peca
def escarcela3(k):
    """Cinco chapas compridas: 0 e 1 à frente da coxa, 2 ao lado (espelhadas), sobrepostas."""
    c = quadril()
    b0, b1, z0 = ((34, 178, 770), (150, 330, 742), (300, 470, 770))[k]
    f, q = chapa(c, lambda q: rret(q.b, q.z, b0, b1, z0, 1086, 24), sobe=(10, 2, 9)[k], esp=7, rolo=7, chanfro=28, cai=7)
    return f, q, (-60, -260, 720), (310, 220, 1110), 2.6


@peca
def maca(comp=1080):
    """Maça de seis abas grossas; z do pomo (0) à cabeça (comp)."""
    H = comp - 120

    def f(P):
        z, r = P[:, 2], np.hypot(P[:, 0], P[:, 1])
        a = np.arctan2(P[:, 1], P[:, 0])
        a = (a + math.pi / 6) % (math.pi / 3) - math.pi / 6
        u, v = r * np.cos(a), r * np.sin(a)
        ab = smax(np.abs(v) - np.interp(u, [30, 90, 122], [19, 13, 7]), poligono(u, z - H, [(0, -128), (50, -124), (112, -58), (120, 0), (108, 56), (54, 112), (0, 120)]), 4)
        d = smin(ab, smax(r - 44, np.abs(z - H) - 124, 8), 7)
        d = smin(d, el(P, (0, 0, H + 112), (24, 24, 20)), 6)
        d = smin(d, np.maximum(r - 24, np.maximum(-z, z - H)), 2)
        for k in (H - 140, H - 300, 330):
            d = smin(d, smax(r - 32, np.abs(z - k) - 12, 5), 3)
        return smin(d, el(P, (0, 0, 8), (40, 40, 34)), 5).astype(np.float32)

    def q(P):
        r = np.hypot(P[:, 0], P[:, 1])
        return np.where(P[:, 2] > H - 125, liso(84, 112, r) * .95 + .1, .2), np.zeros(len(P))
    return f, q, (-130, -130, -30), (130, 130, comp + 30), 2.2


@peca
def mandibula():
    """Meia mandíbula de cavalo. Local: comprimento em z (ângulo largo em cima), chata em y, dentes para +x."""
    def f(P):
        d = haste(P, [(20, 0, -214, 14, 13), (10, 0, -150, 17, 12), (0, 0, -60, 27, 13), (-10, 0, 40, 40, 12), (-26, 0, 130, 62, 10), (-20, 0, 178, 66, 9)], ref=(1, 0, 0), quina=2.5)
        d = smin(d, haste(P, [(-34, 0, 178, 44, 9), (24, 0, 206, 26, 10), (76, 2, 214, 18, 10), (112, 3, 210, 12, 13)], ref=(0, 0, 1), quina=2.4), 14)       # ramo e côndilo
        d = smin(d, haste(P, [(30, 0, 196, 14, 7), (70, 0, 176, 11, 5), (104, 0, 158, 5, 4)], ref=(0, 0, 1)), 10)                                             # coronoide
        d = cava(d, el(P, (-22, 14, 150), (46, 9, 58)), 8)
        d = cava(d, el(P, (-22, -14, 150), (46, 9, 58)), 8)
        for k in range(6):
            z = -96 + 32 * k
            x = np.interp(z, [-100, 70], [26, 34])
            t = haste(P, [(x - 8, 0, z, 14.6, 10), (x + 24, 0, z - 2, 14.8, 9.4)], ref=(0, 0, 1), quina=3)
            d = smin(d, t, 1.6)
        return (d + .8 * ruido(P, 36, 4) + .4 * ruido(P, 11, 5)).astype(np.float32)
    return f, lambda P: (liso(26, 40, P[:, 0]) * liso(110, 80, np.abs(P[:, 2] + 16)), np.zeros(len(P))), (-110, -40, -250), (150, 40, 250), 2.0


@peca
def escapula():
    """Omoplata de cavalo: lâmina comprida (ponta em baixo), espinha ao centro. x de través, y para trás, z para cima."""
    def f(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        w = np.interp(z, [-196, -150, -90, 40, 150, 178, 192], [34, 26, 32, 62, 92, 92, 74])
        cx = np.interp(z, [-196, 190], [0, 6])
        yy = y + 14 * (np.abs(x - cx) / 90) ** 2 - 10 * np.cos(z / 190 * 1.3) + 10
        d = smax(np.abs(yy) - np.interp(np.abs(x - cx) / w, [0, .8, 1], [5.5, 5, 9]) - np.interp(z, [-196, -120], [14, 0]), smax(np.abs(x - cx) - w, np.abs(z + 2) - 194, 40), 8)
        esp = haste(P, [(4, 6, 176, 5, 4), (4, 18, 110, 13, 5), (4, 26, 20, 17, 6), (2, 24, -70, 14, 5.5), (0, 10, -132, 6, 5)], ref=(0, 1, 0), quina=2.4)
        d = smin(d, esp, 13)
        d = smin(d, el(P, (0, 0, -188), (36, 25, 24)), 12)
        d = cava(d, el(P, (0, 0, -218), (26, 18, 18)), 4)
        return (d + 1.0 * ruido(P, 44, 4) + .45 * ruido(P, 12, 5)).astype(np.float32)
    return f, lambda P: (np.zeros(len(P)), np.zeros(len(P))), (-120, -50, -230), (120, 70, 210), 2.2
