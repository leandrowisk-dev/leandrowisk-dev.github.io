"""Proposta 3: armadura de casca de teixo. Cinco placas nas costas, uma no peito, escamas nos ombros e caneleiras, todas com bisel de madeira clara e aro de ferro.

Tudo em descanso (mm), lado esquerdo dele = +x.
"""
import math

import numpy as np

import homem as Hm  # noqa: F401
import base as Ba
import vestes as Ve
from base import curva, forma, gauss, junta, liso, rebite, ruido, smax, unit
from forja import Carta
from homem import A3, Corpo
from vestes import costurada, par, tronco, vinca


# --------------------------------------------------------------------------
# A matéria: lascas ao alto
# --------------------------------------------------------------------------
def _lascas(P, sem):
    """Relevo de 2 em lascas compridas, e onde ficam os sulcos entre elas (0 a 1)."""
    a, b = ruido(P, (34, 34, 120), sem), ruido(P, (22, 22, 84), sem + 1)
    h = 1.5 * liso(-.10, .10, a) + 1.2 * liso(.55, .72, b) + .5 * ruido(P, (10, 10, 60), sem + 2)
    s = np.maximum(liso(.13, .02, np.abs(a + .04)), .8 * liso(.10, .02, np.abs(b - .60)))
    return h, s


def _corte(q, c, graus, comp, larg, eixo):
    """Golpe de machado: cunha comprida, mais larga numa ponta. Distância com sinal."""
    a = math.radians(graus)
    x, z = eixo(q)
    x, z = x - c[0], z - c[1]
    u, v = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
    k, l = comp / 2, larg / 2
    return forma(u, v, [(-k, -.28 * l), (k * .9, -l), (k, .55 * l), (k * .8, l), (-k * .96, .30 * l)], 1.5)


XZ = lambda q: (q.x, q.z)  # noqa: E731


def _teixo(c, cor, sobe, inclina, lo, hi, sem, golpe=None, vox=1.7, nervo=None):
    """Uma placa: casca de 10 com bisel de 16, aro de ferro por baixo e, se houver golpe, paredes e fundo de luar.
    Devolve {casca, aro, parede, fundo}: dicionários para `costurada`."""
    def alto(q):
        return inclina(q) + (nervo(q) if nervo else 0)
    k = dict(c=c, ponto=0, lo=lo, hi=hi, sem=sem)
    fora = (lambda q: smax(cor(q), -golpe(q), 1)) if golpe else cor

    def relevo(q):
        return alto(q) + _lascas(q.P, 800 + 7 * sem)[0] * liso(-14, -20, cor(q)) + 1.0 * ruido(q.P, 80, 790)
    casca = dict(k, corte=fora, extra=lambda q: relevo(q) - 6.5 * liso(-13, 0, cor(q)), quina=lambda q: .9 * gauss(cor(q) + 13, 2.2), sobe=sobe, esp=10, rolo=0, chanfro=0, cai=0, vox=vox, martelo=.3, gasta=3)
    aro = dict(k, corte=lambda q: smax(cor(q) - 7, -(cor(q) + 12), 1), extra=alto, sobe=sobe - 8.5, esp=5, rolo=2.6, chanfro=5, cai=1, vox=1.6, martelo=.8)
    if not golpe:
        return dict(casca=casca, aro=aro)
    parede = dict(k, corte=lambda q: smax(golpe(q) - 7, -golpe(q), .6), extra=alto, sobe=sobe - .6, esp=17, rolo=0, chanfro=0, vox=1.4, martelo=0)
    fundo = dict(k, corte=lambda q: golpe(q) - 4, extra=alto, sobe=sobe - 12.5, esp=5, rolo=0, chanfro=0, vox=1.7, martelo=0)
    return dict(casca=casca, aro=aro, parede=parede, fundo=fundo)


# --------------------------------------------------------------------------
# Placas das costas e do peito
# --------------------------------------------------------------------------
#        topo, largura, graus do golpe, comprimento, desvio, luz
COSTAS = [(1565, 340, 20, 196, 0, 1.0), (1450, 400, -35, 158, 14, .80), (1335, 380, 50, 132, -18, .60), (1220, 320, -15, 206, 6, .50), (1105, 300, 30, 160, -6, .40)]


def _placa_costas(k):
    topo, larg, gr, comp, dx, _ = COSTAS[k]
    bx, m = topo - 160, larg / 2
    pol = [(-m * .90, topo), (m * .90, topo), (m, topo - 46), (m * .97, bx + 34), (m - 40, bx), (26, bx), (0, bx - 9), (-26, bx), (-m + 40, bx), (-m * .97, bx + 34), (-m, topo - 46)]
    a = math.radians(abs(gr))
    meio = bx + 17 + (comp * math.sin(a) + 40 * math.cos(a)) / 2
    return pol, (dx, meio), gr, comp


@costurada
def costas(k, qual):
    """Uma das cinco placas; cada uma pousa por cima da de baixo e afasta-se do corpo na beira de baixo."""
    pol, c, gr, comp = _placa_costas(k)
    topo = COSTAS[k][0]
    cor = lambda q: smax(forma(q.x, q.z, pol, 7), -24 - q.y, 5)  # noqa: E731
    gol = lambda q: np.where(q.y > 0, _corte(q, c, gr, comp, 45, XZ), 60.).astype(np.float32)  # noqa: E731
    d = _teixo(Corpo(70), cor, 33, lambda q: 15 * np.clip((topo - q.z) / 160, 0, 1.1), (-225, -50, topo - 190), (225, 230, topo + 20), 30 + k, gol, nervo=lambda q: 4 * gauss(q.x, 12) * liso(-10, 30, -gol(q) * 0 + np.abs(gol(q))))
    return d[qual]


PEITO3 = [(-62, 1420), (6, 1462), (96, 1492), (150, 1486), (188, 1410), (190, 1310), (150, 1252), (70, 1236), (-20, 1262), (-58, 1330)]


@costurada
def placa_peito(qual):
    cor = lambda q: smax(forma(q.x, q.z, PEITO3, 6), q.y + 26, 5)  # noqa: E731
    gol = lambda q: np.where(q.y < -20, _corte(q, (66, 1362), 42, 196, 42, XZ), 60.).astype(np.float32)  # noqa: E731
    return _teixo(Corpo(70), cor, 42, lambda q: 0 * q.z, (-90, -300, 1210), (220, 0, 1515), 41, gol)[qual]


# --------------------------------------------------------------------------
# Ombros e canelas
# --------------------------------------------------------------------------
PERFIL3 = [(96, 1556), (140, 1560), (188, 1562), (230, 1550), (266, 1518), (290, 1472), (304, 1418), (312, 1360)]


def _concha():
    """Ombro redondo, sem cumeeira: perfil que desce pelo braço, fatia em meia elipse."""
    p = curva([(x, 0, z) for x, z in PERFIL3], 2.2)
    s = np.linspace(0, 1, len(p))
    tg = unit(np.gradient(p, axis=0))
    n = np.stack([-tg[:, 2], 0 * s, tg[:, 0]], 1)
    n = n * np.sign((n * (p - A3(200, 0, 1400))).sum(1))[:, None]
    W, D = np.interp(s, [0, .3, .6, 1], [88, 106, 106, 92]), np.interp(s, [0, .3, .6, 1], [44, 74, 74, 62])
    u = np.linspace(-1, 1, 97)
    S = p[:, None] - n[:, None] * (D[:, None] * (1 - np.sqrt(1 - (.97 * u[None]) ** 2)))[..., None]
    S[..., 1] = -18 + W[:, None] * u[None]
    return Carta(S, (200, -18, 1400), len(u) // 2)


BRACO3 = [(205, 1484, -20, 86, 84, 82), (260, 1484, -20, 84, 82, 80), (350, 1484, -20, 72, 74, 72)]


def _carta_escama(k):
    """A de cima assenta no ombro; a de baixo dá a volta ao braço e vai com ele."""
    return Ba.revolto(BRACO3, eixo="x", passo=1.8, frente=0) if k else _concha()


@costurada
def escama(k, qual):
    """Duas por ombro, 190 x 130: cantos de baixo cortados, a de cima por fora."""
    a, b = ((16, 146), (14, 140))[k]
    c = _carta_escama(k)
    m = (92, 86)[k]
    pol = [(-m * .86, a), (m * .86, a), (m, a + 34), (m, b - 34), (m - 36, b), (-m + 36, b), (-m, b - 34), (-m, a + 34)]
    cor = lambda q: forma(q.b, q.a, pol, 6)  # noqa: E731
    return _teixo(c, cor, (21, 9)[k], lambda q: 9 * np.clip((q.a - a) / 130, 0, 1.1), (60, -160, 1300), (400, 125, 1640), 45 + k)[qual]


CANELA = [(-44, 452), (0, 470), (44, 452), (58, 400), (52, 262), (34, 176), (0, 158), (-34, 176), (-52, 262), (-58, 400)]


@costurada
def caneleira(qual):
    """300 x 120, só na frente da canela, com nervura ao meio."""
    c = Corpo(10)
    cor = lambda q: smax(forma((q.x - np.interp(q.z, [150, 450], [199, 178])) * .96, q.z, CANELA, 6), q.y + 2, 4)  # noqa: E731
    return _teixo(c, cor, 25, lambda q: 7 * gauss(q.x - np.interp(q.z, [150, 450], [199, 178]), 11), (90, -190, 135), (290, 40, 490), 48)[qual]


@costurada
def correia_canela(z):
    c = Corpo(10)
    return dict(c=c, corte=lambda q: np.maximum(np.abs(q.z - z) - 13, 8 - q.x), sobe=17, esp=5, ponto=0, lo=(20, -180, z - 30), hi=(310, 130, z + 30), vox=1.9, sem=50, gasta=5)


# --------------------------------------------------------------------------
# Couro e lã
# --------------------------------------------------------------------------
@costurada
def gola3():
    """Gola de couro em pé, 120, aberta 70 à frente, com a beira clara virada."""
    c = Ba.revolto([(1530, 0, -12, 88, 80, 68), (1560, 0, -18, 82, 82, 66), (1600, 0, -28, 86, 92, 72), (1665, 0, -36, 99, 108, 84)], passo=2.0)
    topo = lambda q: 1640 + 16 * liso(40, 170, np.abs(q.b)) + 3 * np.sin(q.b / 26.)  # noqa: E731
    return dict(c=c, corte=lambda q: smax(smax(np.interp(q.z, [1545, 1640], [14, 44]) - np.abs(q.b), q.z - topo(q), 16), 1540 - q.z, 4), extra=lambda q: 3 * vinca(q.P, (60, 60, 34), 821) * liso(1600, 1555, q.z) + 1.5 * ruido(q.P, 50, 822), sobe=6, esp=6, rolo=4, chanfro=9, cai=2,
                lo=(-135, -165, 1525), hi=(135, 90, 1685), vox=1.7, sem=51, gasta=10)


FRENTE3 = [(-150, 1176), (150, 1176), (166, 1300), (158, 1400), (118, 1492), (64, 1470), (0, 1452), (-64, 1470), (-118, 1492), (-158, 1400), (-166, 1300)]


@costurada
def frente3():
    """Três panos de couro cosidos ao alto, justos ao peito; os flancos ficam em lã."""
    c = Corpo(70)
    cor = lambda q: smax(forma(q.x, q.z, FRENTE3, 14), q.y + 30, 8)  # noqa: E731
    lin = lambda q: np.abs(q.x) - np.interp(q.z, [1180, 1320, 1480], [46, 66, 84])  # noqa: E731
    return dict(c=c, corte=cor, extra=lambda q: 2.8 * liso(3, -3, lin(q)) - 2.0 * gauss(lin(q) - 4, 2) + 2 * ruido(q.P, 90, 831) + 3.0 * gauss(q.z - 1200, 40) * vinca(q.P, (120, 120, 24), 832), quina=lambda q: .75 * gauss(lin(q), 3.5), sobe=22, esp=6,
                lo=(-195, -270, 1155), hi=(195, 0, 1515), vox=1.9, sem=52, martelo=.3)


@costurada
def costas3():
    """O mesmo couro por baixo das placas, para nada abrir quando se dobra."""
    c = Corpo(70)
    return dict(c=c, corte=lambda q: smax(np.maximum(np.abs(q.x) - 150, np.maximum(1010 - q.z, q.z - 1530)), 10 - q.y, 6), sobe=18, esp=5, ponto=0, lo=(-170, -10, 990), hi=(170, 220, 1550), vox=2.4, sem=53)


@costurada
def faixa():
    """Lã de 130 enrolada na cintura, com as voltas à vista."""
    c = Corpo(70)
    zq = lambda q: q.z - 1116 - .05 * q.x  # noqa: E731
    vo = lambda q: np.abs(np.sin((zq(q) + .16 * q.x + 6 * ruido(q.P, (90, 90, 60), 841)) / 11.5)) ** .7  # noqa: E731
    return dict(c=c, corte=lambda q: smax(np.abs(zq(q)) - 65, np.where(q.y > 0, 132 - np.abs(q.x), -99.), 3), extra=lambda q: 6.0 * vo(q) + 1.6 * ruido(q.P, 50, 842), quina=lambda q: .5 * liso(.8, 1, vo(q)), sobe=29, esp=8, rolo=5, chanfro=8, cai=4, ponto=0, lo=(-250, -280, 1030), hi=(250, 150, 1205), vox=2.0, sem=54, gasta=5)


@costurada
def cinto3():
    c = Corpo(70)
    d = lambda q: np.abs(q.z - 1104 - .03 * q.x) - 35  # noqa: E731
    return dict(c=c, corte=lambda q: smax(d(q), np.where(q.y > 0, 128 - np.abs(q.x), -99.), 3), extra=lambda q: 1.4 * ruido(q.P, (90, 90, 30), 851), sobe=44, esp=7, ponto=9, passo=14, lo=(-260, -290, 1040), hi=(260, 160, 1170), vox=2.0, sem=55, gasta=9)


def ferragem3():
    pe = Corpo(70)
    p, n = pe.assenta((-20, -200, 1104), 51)
    out = list(Ve.fivela(p[0], n[0], (1, 0, 0), 92, 7.0))
    for x in (64, 92, 120):
        a, b = pe.assenta((x, -190, 1107), 51)
        out.append(rebite(a[0], b[0], 7, 4))
    return junta(out)


@costurada
def aba(k):
    """Duas folhas de couro na anca: a de cima curta, a de baixo até z 760."""
    c = Corpo(70)
    z0, m, so = ((880, 74, 40), (760, 85, 28))[k]
    larg = lambda q: m * np.interp(q.z, [z0, 1090], [1.0, .80])  # noqa: E731
    yc = lambda q: q.y + 22  # noqa: E731
    cor = lambda q: smax(smax(np.abs(yc(q)) - larg(q), z0 + .55 * np.maximum(np.abs(yc(q)) - 30, 0) - q.z, 8), np.maximum(q.z - 1092, 60 - q.x), 4)  # noqa: E731
    fil = lambda q: gauss(cor(q) + 24, 2.8)  # noqa: E731
    return dict(c=c, corte=cor, extra=lambda q: 30 * liso(1080, 760, q.z) + 2.2 * fil(q) + 2.2 * ruido(q.P, 80, 861 + k) + 2.5 * gauss(yc(q), 6), quina=lambda q: np.maximum(.55 * fil(q), .5 * gauss(yc(q), 5)), sobe=so, esp=6, lo=(50, -160, z0 - 30), hi=(320, 130, 1110), vox=2.0, sem=56 + k, martelo=.4)


# --------------------------------------------------------------------------
# Vestir
# --------------------------------------------------------------------------
def _poe(f, fn, args, modo, sem, lado=None, menos=0., golpe=None, c=None, cor_sem=None):
    """Põe casca, aro, parede e fundo. modo: "tronco" ou nome do osso."""
    for qual in (("casca", "aro") if golpe is None else ("casca", "aro", "parede", "fundo")):
        p = fn(*args, qual)[0]
        q = c(p.V)
        kk = {}
        if qual == "casca":
            d = cor_sem(q)
            kk = dict(sulco=_lascas(p.V, 800 + 7 * sem)[1] * liso(-14, -20, d) * (p.dentro < .5), madeira=liso(-13.5, -11.5, d))
            if golpe:
                kk["lume"] = .20 * (1 - menos) * liso(40, 2, golpe(q))
        if qual == "parede":
            kk = dict(madeira=np.ones(len(p.V)), lume=.85 * (1 - .6 * menos) * liso(2.5, .4, golpe(q)))
        if qual == "fundo":
            kk = dict(fundo=-golpe(q) * 2.7, menos=np.full(len(p.V), menos))
        mat = {"casca": "teixo", "aro": "ferro", "parede": "teixo", "fundo": "luar"}[qual]
        if modo == "tronco":
            tronco(f, (p, None), mat, tom=.5, **kk)
        else:
            f.presa(Ve.espelha(p) if lado == "Right" else p, mat, modo, tom=.5, **kk)


def _rebites(pe, pts, r=9):
    out = []
    for p, alto in pts:
        a, n = pe.assenta(p, alto)
        out.append(rebite(a[0], n[0], r, 6))
    return junta(out)


def veste(f):
    par(f, Ve.gibao(905), "ardosia", tom=.4)
    for l in ("Left", "Right"):
        Ve.mangas(f, l)
        par(f, Ve.sovaco(), "ardosia", l, tom=.5)
        for k in (1, 0):
            par(f, aba(k), "couro_negro", l, l + "Tasset", tom=(.5, .2)[k])
    tronco(f, costas3(), "couro_negro", tom=.1)
    tronco(f, frente3(), "couro_negro", tom=.4)
    par(f, gola3(), "couro_negro", tom=.5)
    par(f, faixa(), "prata_suja", tom=.5)
    par(f, cinto3(), "couro_castanho", tom=.5)
    f.justa(ferragem3(), "ferro", tom=.5)


def veste_casca(f):
    """Devolve (ponto, normal, força) de cada corte, no mundo, em metros."""
    ps = f.pose
    pe = Corpo(70)
    cortes = []
    for k in range(4, -1, -1):
        pol, c, gr, comp = _placa_costas(k)
        topo, larg = COSTAS[k][:2]
        gol = lambda q, c=c, gr=gr, comp=comp: np.where(q.y > 0, _corte(q, c, gr, comp, 45, XZ), 60.)  # noqa: E731
        cor = lambda q, pol=pol: smax(forma(q.x, q.z, pol, 7), -24 - q.y, 5)  # noqa: E731
        _poe(f, costas, (k,), "tronco", 30 + k, menos=1 - COSTAS[k][5], golpe=gol, c=pe, cor_sem=cor)
        m, bx = larg / 2, topo - 160
        pts = [((s * (m - 34), 120, z), 33 + 15 * (topo - z) / 160 + 1) for s in (-1, 1) for z in (bx + 46, bx + 104)]
        tronco(f, _rebites(pe, pts), "ferro", tom=.5)
        cortes.append((A3(c[0], 130, c[1]), COSTAS[k][5]))
    cor = lambda q: smax(forma(q.x, q.z, PEITO3, 6), q.y + 26, 5)  # noqa: E731
    _poe(f, placa_peito, (), "tronco", 41, menos=.30, golpe=lambda q: np.where(q.y < -20, _corte(q, (66, 1362), 42, 196, 42, XZ), 60.), c=pe, cor_sem=cor)
    tronco(f, _rebites(pe, [((x, -160, z), 43) for x, z in ((-30, 1405), (112, 1464), (160, 1300), (4, 1282))]), "ferro", tom=.5)
    cortes.append((A3(66, -190, 1362), .7))
    for l in ("Left", "Right"):
        for k in (1, 0):
            ch, osso = _carta_escama(k), l + ("Ombro", "Arm")[k]
            a, b = ((16, 146), (14, 140))[k]
            m = (92, 86)[k]
            pol = [(-m * .86, a), (m * .86, a), (m, a + 34), (m, b - 34), (m - 36, b), (-m + 36, b), (-m, b - 34), (-m, a + 34)]
            _poe(f, escama, (k,), osso, 45 + k, lado=l, c=ch, cor_sem=lambda q, pol=pol: forma(q.b, q.a, pol, 6))
            out = []
            for y in (-1, 1):
                for a_ in (b - 52, a + 50):
                    p, n = ch.ab(a_, y * (m - 24))
                    out.append(rebite(p + n * ((22, 10)[k] + 9 * (a_ - a) / 130), n, 9, 6))
            p = junta(out)
            f.presa(Ve.espelha(p) if l == "Right" else p, "ferro", osso, tom=.5)
        c10 = Corpo(10)
        _poe(f, caneleira, (), l + "Leg", 48, lado=l, c=c10, cor_sem=lambda q: smax(forma((q.x - np.interp(q.z, [150, 450], [199, 178])) * .96, q.z, CANELA, 6), q.y + 2, 4))
        for z in (232, 404):
            par(f, correia_canela(z), "couro_luva", l, l + "Leg", tom=.5)
    out = []
    for p, w in cortes:
        W = ps.pesos(p[None] / 1000, 24, .05)
        V, N = ps.veste(p[None] / 1000, A3(0, np.sign(p[1]), .05)[None], W)
        out.append((V[0], N[0], w))
    return out

