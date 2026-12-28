"""A roupa das três propostas: gibão, gola, pano do pescoço, cinto, mangas, calças, botas, ombreira e a saia apanhada."""
import math

import numpy as np

import corpo_b as B
import sem_cavalo_b as SB
from base import A3, C, Carta, Pele, Placa, cap, chapa, curva, forma, gauss, grelha, haste, junta, liso, peca, rebite, revolto, ruido, simula, smax, smin, unit, v3, espessa, giro
from forja import fivela


def vinca(P, esc, sem):
    """Rugas de couro ou pano: cristas moles, vales vincados."""
    return 1 - np.abs(ruido(P, esc, sem)) * 1.1


# --------------------------------------------------------------------------
# Gibão de couro
# --------------------------------------------------------------------------
def _frente(q):
    return liso(-34, -62, q.y)


def _aba(z):
    """Quanto o gibão se afasta do corpo abaixo da cintura."""
    return 15 * liso(1046, 900, z)


@peca
def gibao():
    c = Pele(70)

    def corte(q):
        ax = np.abs(q.x)
        cava_ = smax(163 - ax, 1246 - q.z, 46)                         # o que sai pela cava
        g = -cava_
        r = np.hypot(q.x, (q.y + 34) * 1.05)
        g = smax(g, np.where(q.z > 1370, 76 - r, -60.), 10)
        g = np.maximum(g, q.z - 1470)
        bar = 884 + 16 * gauss(np.abs(q.x) - 172, 40) - 10 * gauss(q.x + 6, 70) * (q.y < -30)
        g = smax(g, bar - q.z, 8)
        # rachas da aba: à frente, fora do meio, e atrás
        for x0, fr in ((62, 1), (-104, 1), (0, -1)):
            lado = np.where(q.y * fr < -22, 0, 200)
            g = smax(g, 13 * liso(1010, 890, q.z) - np.abs(q.x - x0) - lado - 60 * (q.z > 1010), 6)
        return g

    def aba_x(q):
        """Linha da sobreposição: do pescoço, à esquerda, até a anca direita."""
        return np.interp(q.z, [880, 1070, 1250, 1430], [-34, -20, 22, 48])

    def extra(q):
        P = q.P
        e = _aba(q.z)
        f = _frente(q)
        e = e + 5.5 * f * liso(1.6, -1.6, q.x - aba_x(q)) * (q.z < 1440)
        # costuras de feitio: vala entre dois lombos
        for x0 in (-1, 1):
            xs = x0 * np.interp(q.z, [880, 1060, 1200, 1330, 1420], [112, 82, 96, 118, 112])
            d = q.x - xs
            e = e + 2.2 * gauss(np.abs(d) - 7, 4) - 3.4 * gauss(d, 2.6)
        # rugas: deitadas na cintura, em leque da axila
        cin = liso(1190, 1120, q.z) * liso(1030, 1070, q.z)
        e = e + 3.6 * cin * vinca(P, (150, 150, 26), 41) + 2.2 * liso(1090, 1000, q.z) * vinca(P, (46, 46, 150), 43)
        ax = liso(80, 160, np.abs(q.x)) * liso(1150, 1230, q.z)
        e = e + 3.4 * ax * vinca(P + np.stack([q.z * .5, 0 * q.x, 0 * q.x], 1), (34, 90, 60), 42)
        return e + 1.8 * ruido(P, 120, 44)
    f, w = chapa(c, corte, sobe=10, esp=6.5, rolo=6.5, chanfro=11, cai=3.0, extra=extra, martelo=.5, sem=1)

    def quina(P):
        a, d = w(P)
        q = c(P)
        a = np.maximum(a, .75 * _frente(q) * gauss(q.x - aba_x(q) + 3, 4))
        for x0 in (-1, 1):
            xs = x0 * np.interp(q.z, [880, 1060, 1200, 1330, 1420], [112, 82, 96, 118, 112])
            a = np.maximum(a, .5 * gauss(np.abs(q.x - xs) - 8, 4))
        cin = liso(1190, 1120, q.z) * liso(1030, 1070, q.z)
        return np.maximum(a, .55 * cin * liso(.55, .95, vinca(P, (150, 150, 26), 41))), d
    return f, quina, (-250, -240, 850), (250, 130, 1490), 2.3


def tecido(p, escala=.17):
    """Atributos da lã para uma peça de campo: coordenada de trama, fora da orla, crista das rugas."""
    V = p.V
    return dict(tela=np.stack([np.arctan2(V[:, 0], -(V[:, 1] + 30)) * escala, V[:, 2] / 1000, 0 * V[:, 0]], 1), vivo=np.full(len(V), 3.0), crista=p.quina * .8, avesso=np.asarray(p.dentro, float))


def chamusca(p, k=.8, sem=0):
    """Queimado sem regra, sem manchas soltas que pareçam desenho: sobe das orlas e das rugas."""
    P = p.V.astype(np.float32)
    n = .6 * ruido(P, (120, 120, 200), 170 + sem) + .5 * ruido(P, 38, 171 + sem)
    lado = liso(70, 150, np.abs(P[:, 0])) * (np.abs(P[:, 0]) < 230)
    return k * np.clip(liso(1330, 1090, P[:, 2] + 70 * n) * (P[:, 2] < 1400) + .55 * lado * (.6 + .5 * n) + .5 * p.quina, 0, 1)


@peca
def corpete(qual):
    """O casaco da cintura para cima. 2 = cruzado e folgado; 3 = justo, fechado em diagonal do ombro esquerdo à anca direita."""
    c = Pele(70)
    zs, xs = (([990, 1130, 1280, 1450], [-70, -30, 40, 110]), ([900, 1050, 1250, 1420], [-128, -84, 30, 104]))[qual - 2]
    baixo = (1010, 900)[qual - 2]

    def corte(q):
        g = -smax(163 - np.abs(q.x), 1246 - q.z, 46)
        r = np.hypot(q.x, (q.y + 34) * 1.05)
        g = smax(g, np.where(q.z > 1370, 76 - r, -60.), 10)
        g = np.maximum(g, q.z - 1470)
        g = smax(g, baixo + 5 * np.sin(q.x / 23.) - q.z, 8)
        if qual == 3:                                                    # abre em bico para baixo, à frente
            g = smax(g, 60 * liso(1010, 900, q.z) - np.abs(q.x + 60) - 200 * (q.y > -20) - 80 * (q.z > 1010), 8)
        return g

    linha_ = lambda q: np.interp(q.z, zs, xs)  # noqa: E731

    def rugas(q):
        cin = liso(1250, 1150, q.z) * liso(960, 1050, q.z)
        ax = liso(70, 150, np.abs(q.x)) * liso(1150, 1230, q.z)
        return cin * vinca(q.P + np.stack([0 * q.x, 0 * q.x, q.x * .3], 1), (170, 170, 30), 141), ax * vinca(q.P + np.stack([q.z * .5, 0 * q.x, 0 * q.x], 1), (34, 90, 60), 142)

    def extra(q):
        a, b = rugas(q)
        fr = _frente(q)
        d = q.x - linha_(q)
        return (.35, .15)[qual - 2] * _aba(q.z) + 7 * fr * liso(1.6, -1.6, d) * (q.z < 1440) + 2.0 * fr * gauss(d + 13, 3.5) + (6.5, 3.2)[qual - 2] * a + (5, 3.6)[qual - 2] * b + 2 * ruido(q.P, 110, 144)
    f, w = chapa(c, corte, sobe=(14, 8)[qual - 2], esp=6.5, rolo=6, chanfro=10, cai=3, extra=extra, martelo=.3, sem=30 + qual)

    def quina(P):
        q = c(P)
        a, b = rugas(q)
        return np.maximum(w(P)[0] * .8, .9 * np.maximum(liso(.6, .95, a), liso(.6, .95, b))), w(P)[1]
    return f, quina, (-250, -240, 870), (250, 130, 1490), 2.3


@peca
def faixa(z0, meia, sobe, sem=0):
    """Faixa larga de couro na cintura, com dois lombos."""
    c = Pele(70)
    zq = lambda q: z0 + .045 * q.x  # noqa: E731
    f, w = chapa(c, lambda q: np.abs(q.z - zq(q)) - meia - 2 * np.sin(q.x / 31.), sobe=sobe, esp=8, rolo=6.5, chanfro=12, cai=3.5,
                 extra=lambda q: _aba(q.z) * .5 + 3 * gauss(np.abs(q.z - zq(q)) - meia * .62, 4) + 2.2 * vinca(q.P, (120, 120, 24), 160 + sem), sem=40 + sem)
    return f, w, (-240, -250, z0 - meia - 40), (240, 140, z0 + meia + 40), 2.0


@peca
def gola():
    """Gola em pé, rija: 110 à esquerda e atrás, mais baixa à direita, aberta à frente."""
    c = revolto([(1388, 0, -30, 92, 78, 74), (1420, 0, -33, 84, 72, 66), (1460, 0, -36, 84, 74, 68), (1510, 0, -38, 93, 84, 78), (1560, 0, -40, 104, 96, 88)], passo=2.2)
    def topo(q):                                                        # três bicos: alta à esquerda, funda onde passa a trança
        return 1500 + 66 * liso(-30, 62, q.x) - 26 * gauss(q.b + 92, 34) + 26 * gauss(q.b + 62, 20) - 20 * gauss(q.b - 118, 26) - 6 * np.abs(np.sin(q.b / 9.)) * liso(0, 1, ruido(q.P, 30, 53))

    def corte(q):
        abre = np.interp(q.z, [1390, 1440, 1540], [30, 46, 88])
        return smax(smax(abre - np.abs(q.b), q.z - topo(q), 26), 1398 - q.z, 6)

    def extra(q):
        return 2.4 * gauss(q.z - topo(q) + 17, 5) - 2.6 * gauss(q.z - topo(q) + 26, 3) + 2.0 * vinca(q.P, (40, 40, 90), 51) * liso(1470, 1420, q.z)
    f, w = chapa(c, corte, sobe=0, esp=7, rolo=6.5, chanfro=9, cai=2.5, extra=extra, sem=2)
    return f, w, (-150, -180, 1385), (150, 90, 1620), 1.9


@peca
def pano_pescoco():
    """O pano de defumar, descido: linho enrolado, com rolos que se cruzam."""
    c = revolto([(1385, 0, -44, 80, 74, 58), (1415, 0, -38, 68, 65, 53), (1450, 0, -37, 62, 61, 51), (1490, 0, -40, 64, 65, 53), (1530, 0, -44, 68, 71, 57)], passo=2.0)

    def rolos(q):
        t = q.b / 60.
        e = np.zeros(len(q.P), np.float32)
        for z0, inc, am, fase, l in ((1428, 9, 11, .3, 17), (1450, -10, 10, 1.9, 15), (1472, 7, 12, 3.1, 16), (1492, -8, 9, 4.4, 13)):
            z = z0 + inc * np.sin(t * .9 + fase) + 5 * np.sin(t * 2.3 + fase * 2) - 15 * gauss(q.b, 48)
            e = np.maximum(e, am * np.sqrt(np.clip(1 - ((q.z - z) / l) ** 2, 0, 1)) * (1 + .25 * np.sin(t * 3.7 + fase)))
        fino = vinca(q.P + np.stack([0 * q.x, 0 * q.x, q.b * .35], 1), (70, 70, 9), 61)
        return e + 1.7 * fino

    def corte(q):
        s = 5 * np.sin(q.b / 31.) + 3 * np.sin(q.b / 13. + 1)
        return smax(q.z - 1500 - s + 8 * gauss(q.b, 60), 1408 - 24 * gauss(q.b, 50) + s - q.z, 10)
    f, w = chapa(c, corte, sobe=0, esp=9, rolo=5, chanfro=8, cai=4, extra=rolos, martelo=.6, sem=3)

    def quina(P):
        return w(P)[0] * .4, w(P)[1]
    return f, quina, (-110, -140, 1370), (110, 50, 1540), 1.7


@peca
def cinto():
    c = Pele(70)
    z0 = lambda q: 1072 - 10 * liso(-100, 60, q.y) * 0 + .035 * q.x  # noqa: E731
    f, w = chapa(c, lambda q: np.abs(q.z - z0(q)) - 45, sobe=26, esp=8, rolo=6, chanfro=12, cai=3.5,
                 extra=lambda q: _aba(q.z) * .6 + 2.4 * gauss(np.abs(q.z - z0(q)) - 27, 3.5) + 1.8 * ruido(q.P, (90, 90, 30), 71), sem=4)
    return f, w, (-220, -230, 1000), (220, 120, 1140), 2.0


@peca
def lapela(k):
    """O traçado do peito: folha grossa de couro queimado do ombro esquerdo à anca direita (0) e a virola por cima (1)."""
    c = Pele(70)
    pol = [[(46, 1462), (150, 1436), (166, 1330), (152, 1240), (138, 1110), (-138, 1100), (-150, 1150), (-70, 1246), (-26, 1340), (-14, 1412)],
           [(58, 1470), (158, 1430), (168, 1344), (96, 1262), (20, 1196), (-96, 1168), (-58, 1262), (-34, 1348), (-22, 1430)]][k]

    def corte(q):
        g = forma(q.x, q.z, pol, 7)
        g = g + (3.5 * ruido(q.P, 26, 74 + k) + 2 * ruido(q.P, 11, 76 + k)) * liso(-30, -4, g)
        return smax(g, q.y + 34, 6)

    def extra(q):
        g = forma(q.x, q.z, pol, 7)
        return 2.6 * gauss(g + 20, 4) - 2.8 * gauss(g + 27, 2.6) + (7 if k else 2) * liso(-60, -4, g) * liso(60, -20, q.x) + 2.2 * ruido(q.P, 70, 78 + k) + 2.4 * vinca(q.P, (70, 40, 46), 79 + k)
    f, w = chapa(c, corte, sobe=(18, 27)[k], esp=(7, 8)[k], rolo=7, chanfro=12, cai=4, extra=extra, martelo=.6, sem=20 + k)
    return f, w, (-190, -240, 1080), (200, 20, 1500), 2.1


def fechos(pts, alto=30, larg=30, comp=74, vira=0.0):
    """Presilhas lisas de cobre, atravessadas na borda."""
    out = []
    for x, y, z, ang in pts:
        p, n = Pele(70).assenta((x, y, z), alto)
        d = A3(math.cos(math.radians(ang)), 0, math.sin(math.radians(ang)))
        d = unit(d - n[0] * (d @ n[0]))
        out.append(fita([p[0] - d * comp / 2, p[0] + n[0] * 4, p[0] + d * comp / 2], [n[0]] * 3, larg, 9))
        out += [rebite(p[0] + d * s * comp * .32 + n[0] * 8, n[0], 6.5, 5) for s in (-1, 1)]
    return junta(out)


def fivela_grande():
    p, n = Pele(70).assenta((-24, -170, 1071), 30)
    return junta(fivela(p[0], n[0], (1, 0, 0), 88, 7.5))


@peca
def ombreira(k):
    """Três telhas de couro grosso sobre o ombro esquerdo, a de cima por fora."""
    c = SB.telhado([(92, 1424), (140, 1444), (200, 1442), (254, 1408), (292, 1354), (314, 1290), (326, 1226)], (66, 98, 112, 114, 110, 104, 98), (30, 52, 66, 72, 70, 64, 58), y0=-38, passo=2.4)
    a, b = ((6, 142), (108, 214), (184, 292))[k]
    ab = lambda q: np.abs(q.y + 38)  # noqa: E731
    lar = lambda q: np.interp(q.a, [0, 60, 150, 300], [62, 104, 112, 98])  # noqa: E731
    f, w = chapa(c, lambda q: smax(ab(q) - lar(q), np.maximum(a - q.a, q.a + .10 * ab(q) - b), 34), sobe=(20, 11, 2)[k], esp=8, rolo=7.5, chanfro=15, cai=5,
                 extra=lambda q: 5 * gauss(q.y + 38, 12) + 2.6 * gauss(b - q.a - .10 * ab(q) - 22, 4) + 2.0 * ruido(q.P, 80, 81 + k) + 1.0 * vinca(q.P, (60, 24, 60), 84 + k), martelo=.6, sem=5 + k)
    return f, w, (70, -180, 1190), (365, 110, 1500), 2.2


def rebites_ombreira():
    c = SB.telhado([(92, 1424), (140, 1444), (200, 1442), (254, 1408), (292, 1354), (314, 1290), (326, 1226)], (66, 98, 112, 114, 110, 104, 98), (30, 52, 66, 72, 70, 64, 58), y0=-38, passo=2.4)
    out = []
    for a, y, s in ((122, 74, 24), (122, -74, 24), (196, 80, 15), (196, -80, 15)):
        j = np.argmin((c.A - a) ** 2 + (c.S[:, 1] + 38 - y) ** 2)
        out.append(rebite(c.S[j].astype(float) + c.N[j] * s, c.N[j], 10, 6))
    return junta(out)


# --------------------------------------------------------------------------
# Calças, botas, punho enrolado
# --------------------------------------------------------------------------
@peca
def calca():
    """Uma perna (esquerda): lã carvão justa, com pregas atrás do joelho e no tornozelo."""
    c = Pele(10)

    def extra(q):
        jo = gauss(q.z - 480, 90)
        return 2.0 * vinca(q.P, (70, 70, 34), 91) * (.4 + jo) + 4.5 * jo * liso(-60, 10, q.y) * vinca(q.P, (120, 120, 22), 92) - 2 * liso(420, 385, q.z)
    f, w = chapa(c, lambda q: np.maximum(np.maximum(372 - q.z, q.z - 850), 8 - q.x), sobe=5, esp=5, rolo=0, chanfro=0, extra=extra, sem=9)
    return f, w, (0, -170, 270), (230, 110, 860), 2.6


PE = [(180, 24, 42, 42, 29), (179, -20, 56, 54, 30), (176, -84, 42, 40, 35), (173, -146, 28, 29, 40), (170, -196, 22, 22, 33), (167, -240, 16, 14, 13)]
CORREIAS = (104, 148, 322)


@peca
def bota():
    """Justa à perna até acima da barriga da perna, dobras no tornozelo, três correias."""
    c = Pele(10)

    def pl(P):
        return haste(np.stack([P[:, 0], P[:, 1], 0 * P[:, 2] + 26], 1), [(p[0], p[1], 26, 60, p[4]) for p in PE], ref=(0, 0, 1))

    def corpo_(P):
        d = haste(P, PE, ref=(0, 0, 1), quina=2.6)
        d = smin(d, smax(pl(P) + 1, np.abs(P[:, 2] - 7) - 13, 10), 16)
        z = P[:, 2]
        g = np.maximum(np.maximum(c.h(P) - 6.5, 62 - z), 8 - P[:, 0])
        h = smin(g, d, 34)
        am = gauss(z - 112, 42) + .55 * gauss(z - 215, 60)
        h = h - 4.2 * am * vinca(P + np.stack([0 * z, 0 * z, P[:, 1] * .45], 1), (120, 120, 21), 95) - .8 * ruido(P, 60, 96) + 1.5
        return h

    topo = lambda P: 404 + 22 * liso(-10, -70, P[:, 1])  # noqa: E731

    def cinta(P):
        z = P[:, 2] - .10 * P[:, 1]
        return np.min([np.abs(z - k) for k in CORREIAS], 0)

    def f(P):
        z = P[:, 2]
        h = corpo_(P)
        d = cava(smax(h, z - topo(P), 5), smax(h + 5, 360 - z, 4), 2)
        d = smin(d, np.hypot(h, z - topo(P)) - 4.5, 3)
        d = smin(d, smax(np.abs(h - 1.5) - 3.6, cinta(P) - 12, 3), 1.5)
        d = smax(d, 2 - z, 3)
        return smin(d, smax(pl(P) - 2.5, np.abs(z + 7) - 8, 4), 2.0).astype(np.float32)

    def quina(P):
        z, h = P[:, 2], corpo_(P)
        w = np.maximum(.8 * gauss(z - topo(P), 7), .7 * gauss(cinta(P) - 12, 3))
        w = np.maximum(w, .6 * liso(.6, .98, vinca(P + np.stack([0 * z, 0 * z, P[:, 1] * .45], 1), (120, 120, 21), 95)) * gauss(z - 112, 50))
        w = np.maximum(w, .7 * gauss(P[:, 1] + 238, 20) * (z < 45))
        return np.clip(w, 0, 1), ((h < -4) & (z > 365)).astype(np.float32)
    return f, quina, (80, -290, -24), (270, 120, 450), 2.2


def fivelas_bota():
    out = []
    for z in CORREIAS:
        p, n = Pele(10).assenta((240, -40, z - 4), 15)
        out += fivela(p[0], n[0], (0, 1, 0), 30, 3.4)
    return junta(out)


@peca
def punho(k):
    """A manga enrolada acima do cotovelo: três voltas, que não ficam certas. k muda o jeito de um braço para o outro."""
    c = revolto([(300, 1346, -37, 58, 58, 58), (350, 1346, -37, 53, 54, 54), (412, 1346, -37, 48, 50, 50)], eixo="x", passo=2.0)

    def corte(q):
        s = 4 * np.sin(q.b / 37. + k)
        return np.abs(q.x - 356 - s) - 33

    def extra(q):
        u = q.x - 356 + 7 * np.sin(q.b / 52. + 1.3 * k)
        rolo_ = 6 * np.sqrt(np.clip(1 - ((np.mod(u + 33, 22) - 11) / 12.) ** 2, 0, 1))
        return 9 + rolo_ + 2.6 * vinca(q.P + np.stack([q.b * .5, 0 * q.b, 0 * q.b], 1), (13, 60, 60), 98 + k)
    f, w = chapa(c, corte, sobe=0, esp=14, rolo=4, chanfro=6, cai=3, extra=extra, sem=11 + k)
    return f, (lambda P: (w(P)[0] * .3, w(P)[1])), (300, -130, 1255), (415, 60, 1440), 1.9


def cava(d, furo, k=1.0):
    return smax(d, -furo, k)


# --------------------------------------------------------------------------
# Correias
# --------------------------------------------------------------------------
def fita(pts, nor, larg=44, esp=7, passo=4.0, canto=2.2):
    """Correia de secção retangular boleada pela curva (mm), com a normal dada em cada ponto."""
    p = curva(np.c_[np.asarray(pts, float), np.asarray(nor, float)], passo)
    c, n = p[:, :3], p[:, 3:]
    T = unit(np.gradient(c, axis=0))
    n = unit(n - T * (n * T).sum(1, keepdims=True))
    b = np.cross(T, n)
    q = np.linspace(0, 2 * math.pi, 28, endpoint=False)
    e = .28
    x, y = np.sign(np.cos(q)) * np.abs(np.cos(q)) ** e, np.sign(np.sin(q)) * np.abs(np.sin(q)) ** e
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    ond = (1 + .035 * np.sin(s / 41.))[:, None]
    lomb = 1 + .35 * gauss(np.abs(x) - .72, .12) * (y > 0)
    V = c[:, None] + b[:, None] * (x[None] * larg / 2 * ond)[..., None] + n[:, None] * (y * lomb * esp / 2)[None, :, None]
    m, k = V.shape[:2]
    F4 = grelha(m, k, True)
    F = np.concatenate([F4[:, [0, 1, 2]], F4[:, [0, 2, 3]]])
    a0, a1 = np.arange(1, k - 1), (m - 1) * k + np.arange(1, k - 1)
    F = np.concatenate([F, np.stack([0 * a0, a0 + 1, a0], 1), np.stack([0 * a1 + (m - 1) * k, a1, a1 + 1], 1)])
    V = V.reshape(-1, 3)
    if np.einsum("ij,ij->i", V[F[:, 0]] - V.mean(0), np.cross(V[F[:, 1]] - V.mean(0), V[F[:, 2]] - V.mean(0))).sum() < 0:
        F = F[:, ::-1]
    N = C.normais(V, F)
    w = np.tile(np.clip(liso(.80, 1.0, np.abs(x)), 0, 1) * .9, m)
    return Placa(V.astype(np.float32), N.astype(np.float32), F, w.astype(np.float32), np.zeros(len(V), np.float32))


# --------------------------------------------------------------------------
# Lã e linho que pendem
# --------------------------------------------------------------------------
def colisor(ps, so=None, folga=.004, vox=16):
    """O corpo na pose (só os ossos pedidos), um pouco inchado e com poucas faces, para o pano assentar depressa (V, F)."""
    from scipy.spatial import cKDTree
    F = ps.F[ps.mi == 0]
    V = ps.pele()
    N = C.normais(V, F)
    if so is not None:
        idx = [ps.i[n] for n in so]
        F = F[(ps.W[:, idx].sum(1)[F] > .3).all(1)]
    us = np.unique(F)
    P, N = (V + N * folga)[us] * 1000, N[us]
    t = cKDTree(P)

    def f(X):
        d, i = t.query(X, k=4, workers=C.FIOS)
        w = 1 / (d ** 2 + 1)
        h = (((X[:, None] - P[i]) * N[i]).sum(-1) * w).sum(1) / w.sum(1)
        return np.where(d[:, 0] > 30, d[:, 0], h).astype(np.float32)
    W, G = C.malhar(f, P.min(0) - 40, P.max(0) + 40, vox)
    return W / 1000, G


def manga(ps, lado):
    """Camisa de linho: tubo folgado do ombro ao punho enrolado, encurtado para fazer rugas."""
    k = 1 if lado == "Left" else -1
    m, n = 34, 60
    x = np.linspace(118, 352, m)
    r = np.interp(x, [118, 170, 230, 300, 352], [66, 70, 72, 64, 49])
    q = np.arange(n) * 2 * math.pi / n
    on = 1 + .06 * np.cos(q * 9)[None] * np.interp(x, [118, 180, 300, 352], [1, .3, .3, 1])[:, None]
    cz = np.interp(x, [118, 170, 230, 352], [1340, 1346, 1346, 1346])
    P0 = np.stack([np.repeat(k * x[:, None], n, 1), -37 + (r[:, None] * on) * np.sin(q)[None], cz[:, None] + (r[:, None] * on) * np.cos(q)[None]], -1) / 1000
    if k > 0:
        P0 = P0[:, ::-1]
    W = ps.pesos(P0.reshape(-1, 3), 24, .05)
    alvo = ps.veste(P0.reshape(-1, 3), W=W).reshape(m, n, 3)
    # começa mais comprida: a ponta de baixo recua até ao sítio
    d = unit(ps.p[lado + "ForeArm"] - ps.p[lado + "Arm"])
    ini = alvo + d * (np.linspace(0, 1, m) ** 1.0 * .075)[:, None, None]
    pr = np.zeros((m, n))
    pr[:2], pr[-2:] = 1, 1
    G = simula(ini, True, pr, alvo, colisor(ps, [lado + n for n in ("Arm", "ForeArm", "Shoulder")] + ["Spine2"], .002, 11), anda=26, quadros=48, massa=.22, dobra=.9, tensao=16, folga=.003)
    s = np.stack([np.repeat((q * .066)[None], m, 0), np.repeat((x / 1000)[:, None], n, 1)], -1)
    return espessa(G, True, s, np.full((m, n), .05), .003, 4, .5)


def roda(ps, col, z0=968, comp=lambda q: 580 + 0 * q, abre=(.17, .10), preg=(14, .007, .046), gancho=None, fendas=(), folga=9, sob=.115, queima=.24, vento=None, dobra=9.0, sem=0, cai=True, n=190, m=66):
    """Pano cosido à volta do corpo na altura z0 (mm) e caído: saia ou aba. comp(q) em mm; q: 0 atrás, pi/2 = esquerda dela.
    gancho = (ponto, normal): uma linha de pano sobe toda até ele. fendas = (q, altura onde abre, abertura em baixo).
    cai = False deixa as pregas como nascem (peça curta que o corpo segura)."""
    from scipy import ndimage as ndi
    from scipy.spatial import cKDTree
    cos, _ = Pele(70).anel(z0, n, folga)
    q = np.arange(n) * 2 * math.pi / n
    cq = comp(q)
    s = np.linspace(0, 1, m)
    topo = ps.veste(cos / 1000, W=ps.pesos(cos / 1000, 24, .05))
    ce = topo.mean(0)
    fora = unit((topo - ce) * [1, 1, 0])
    rg = np.random.default_rng(40 + sem)
    fa = q + .55 * np.sin(q * 2 + rg.uniform(0, 6)) + .30 * np.sin(q * 3 + rg.uniform(0, 6))      # pregas de larguras desiguais
    pg = (np.cos(fa * preg[0]) + .45 * np.cos(q * (preg[0] * 2 + 3) + 1)) * (1 + .45 * np.sin(q * 3 + rg.uniform(0, 6)))
    L = s[:, None] * cq[None] / 1000
    P0 = topo[None] + fora[None] * (abre[0] * L + abre[1] * L ** 1.5 + (preg[1] + preg[2] * np.clip(L / .22, 0, 1)) * pg[None])[..., None]
    P0[..., 2] = topo[None, :, 2] - L * .985
    us = np.unique(ps.F[ps.mi == 0])                                      # a perna tem de nascer dentro do pano; a mão, não
    us = us[ps.W[us][:, [ps.i[l + n] for l in ("Left", "Right") for n in ("UpLeg", "Leg")] + [ps.i["Hips"]]].sum(1) > .5]
    pk = ps.pele()[us]
    for i in range(3, m):
        k = pk[(np.abs(pk[:, 2] - P0[i, :, 2].mean()) < .03) & (np.abs(pk[:, 0]) < .36) & (pk[:, 2] < .93)]
        if len(k):
            r2 = P0[i, :, :2] - ce[:2]
            rr, u2 = np.linalg.norm(r2, axis=1), unit(r2)
            s2 = ((k[:, :2] - ce[:2]) @ u2.T).max(0)
            P0[i, :, :2] = ce[:2] + u2 * np.maximum(rr, ndi.gaussian_filter1d(s2 + .022 + .012 * pg, 1.5, mode="wrap"))[:, None]
    P0[3:, :, :2] = ndi.gaussian_filter1d(P0[3:, :, :2], 1.6, axis=0, mode="nearest")
    alvo, pr = P0.copy(), np.zeros((m, n))
    pr[:2] = 1
    if gancho:
        j0 = int(round((3 * math.pi / 2 + .28) / (2 * math.pi) * n))
        i0, i1 = int(.10 * m), int(.90 * m)
        g, gn = gancho
        for i in range(i0, i1 + 1):
            t = (i - i0) / (i1 - i0)
            for dj in (0, 1):
                u = 2 * math.pi * t * 4
                pr[i, j0 + dj] = 1
                alvo[i, j0 + dj] = g + gn * (.006 + .030 * t + .008 * math.sin(u)) + A3(0, 0, .034 - .066 * t) + unit(np.cross((0, 0, 1), gn)) * (dj * .007 + .006 * math.cos(u))
    G = P0.copy() if not cai else simula(P0, True, pr, alvo, col, anda=40, quadros=90, massa=.55, dobra=dobra, tensao=26, atrito=3, folga=.005, ar=1.6, vento=vento)
    if sob:                                                              # por baixo da aba do gibão a lã não pode sair
        Fc = ps.F[ps.mi == 0]
        us = np.unique(Fc)
        Vc = ps.pele()
        Nc, Vc = C.normais(Vc, Fc)[us], Vc[us]
        k = L < sob
        X = G[k]
        d_, i_ = cKDTree(Vc).query(X, k=6)
        w_ = 1 / (d_ + 1e-3)
        h_ = (((X[:, None] - Vc[i_]) * Nc[i_]).sum(-1) * w_).sum(1) / w_.sum(1)
        no = unit((Nc[i_] * w_[..., None]).sum(1))
        G[k] = X - no * np.maximum(h_ - (.010 + .024 * liso(.055, sob, L[k])), 0)[:, None]
        M_ = liso(sob + .055, sob - .015, L)[..., None]
        G = G * (1 - M_) + np.stack([ndi.gaussian_filter(G[..., k], (1.5, 1.1), mode=("nearest", "wrap")) for k in range(3)], -1) * M_
    tela = np.stack([np.repeat((q * .22)[None], m, 0), L], -1)
    vivo = (cq / 1000 - .008)[None] - L - _roido(np.stack([np.cos(q) * 220, np.sin(q) * 220, 0 * q], 1), sem)[None]
    barra = vivo
    for q0, l0, larg in fendas:
        dq = np.abs(np.angle(np.exp(1j * (q - q0)))) * .22
        a = np.clip((L - l0) / (cq[None] / 1000 - l0), 0, 1)
        vivo = np.minimum(vivo, np.where(L > l0, dq[None] - larg * a ** .8 + .006 * ruido((np.stack([L * 0 + 7, L * 0, L], -1) * 1000).reshape(-1, 3).astype(np.float32), 22, 14).reshape(m, n), .05))
    Pn = np.stack([np.cos(q)[None] * 220 + 0 * L, np.sin(q)[None] * 220 + 0 * L, L * 1000], -1).reshape(-1, 3).astype(np.float32)
    car, _ = queimado(Pn, np.minimum(barra, vivo + .5 * queima), queima, (m, n))
    _, lu = queimado(Pn, vivo, queima, (m, n))
    return espessa(G, True, tela, vivo, .0052, 4, .7, carvao=car, lume=lu), G


def _roido(P, sem=0):
    """Orla comida: dentes largos, dentes miúdos e duas ou três mordidas fundas (m)."""
    P = P.astype(np.float32)
    r = lambda e, k: ruido(P, e, k + sem * 5)  # noqa: E731
    return np.clip(.016 * r(52, 5) + .012 * r(21, 6) + .007 * r(9, 7) + .050 * liso(1.1, 2.2, r(80, 10)), -.012, .085)


def queimado(P, vivo, ate, forma):
    """Carvão que sobe da orla em línguas até `ate` (m) e a brasa que ainda vive em alguns pontos da beira."""
    v = vivo.ravel()
    car = liso(ate, .025, v + .30 * ate * ruido(P, (60, 60, 150), 8) + .020 * ruido(P, 24, 9))
    lu = np.exp(-((v - .003) / .0065) ** 2) * liso(.15, .75, ruido(P, 70, 12)) * liso(-.6, .4, ruido(P, 17, 13))
    return car.reshape(forma), lu.reshape(forma)


def saia(ps, col, gancho):
    """Lã ferrugem: a direito à esquerda, onde está rasgada; à direita uma linha de pano sobe toda ao gancho."""
    comp = lambda q: 600 + 36 * np.cos(q) + 22 * np.sin(q * 2 + 1) - 90 * np.clip(-np.sin(q), 0, 1) ** 1.5  # noqa: E731
    return roda(ps, col, 968, comp, preg=(11, .008, .054), gancho=gancho, fendas=((math.pi * .74, .20, .060), (math.pi * .60, .38, .022), (math.pi * 1.12, .42, .026)))


# --------------------------------------------------------------------------
# Vestir
# --------------------------------------------------------------------------
def espelha(p):
    return p.espelho()


def comum(f, mangas=True, tecido="linho", dobra="manga_t"):
    """O que as três partilham: calças, botas, camisa, pano do pescoço."""
    ps = f.pose
    cal, bo = calca(), bota()
    f.justa(cal, "carvao", tom=.4)
    f.justa(espelha(cal), "carvao", tom=.4)
    for l, b in (("Left", bo), ("Right", espelha(bo))):
        W = np.zeros((len(b.V), len(ps.nomes)), np.float32)
        t = liso(70, 135, b.V[:, 2])                                     # o pé não dobra com a canela
        W[:, ps.i[l + "Leg"]], W[:, ps.i[l + "Foot"]] = t, 1 - t
        V, N = ps.veste(b.V / 1000., b.N.astype(float), W)
        f._junta(V, N, b, "couro_bota", .3, True, {})
        fv = fivelas_bota()
        fv = fv if l == "Left" else espelha(fv)
        W = np.zeros((len(fv.V), len(ps.nomes)), np.float32)
        t = liso(70, 135, fv.V[:, 2])
        W[:, ps.i[l + "Leg"]], W[:, ps.i[l + "Foot"]] = t, 1 - t
        V, N = ps.veste(fv.V / 1000., fv.N.astype(float), W)
        f._junta(V, N, fv, "cobre", .3, False, {})
    f.justa(pano_pescoco(), "linho_t", tom=.3)
    if mangas:
        for k, l in enumerate(("Left", "Right")):
            V, F, at = manga(ps, l)
            at["carvao"] = .9 * liso(.0, 1.0, ruido(np.asarray(at["tela"], np.float32) * 1000 + 300 * k, (60, 60, 90), 181))
            f.panos.append(("manga", V, F, tecido, at, 0))
            p = punho(k)
            f.presa(p if k == 0 else espelha(p), dobra, l + "Arm", tom=.4, colide=False, carvao=chamusca(p, .9, k))
