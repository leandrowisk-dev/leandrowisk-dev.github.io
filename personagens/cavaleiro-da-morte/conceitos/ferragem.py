"""Ferragem comum, segunda volta: pernas, braços, pés, cintura e materiais que servem a qualquer das três propostas.

Regras de forma: quina ao meio em vez de cilindro; perfil que estreita e torna a abrir na beira; lâminas que se sobrepõem de
cima para baixo, cada uma com a sua sombra; beirada virada grossa. Tudo em mm, no descanso, lado esquerdo.

Uso: `vestir(figura)` no lugar de `figura.base()`, `cintura(figura)` e `materiais(Z)` depois de `Z.materiais()`.
"""
import math

import numpy as np

import armadura as A
from campo import cap, gauss, haste, liso, ruido, smax, smin, v3
from cavalo import unit
from forja import Carta, chapa, domo, fivela, forma, junta, peca, rebite, revolto

A3 = lambda *p: np.array(p, float)  # noqa: E731


def vinco(b, larg, alto):
    """Duas faces planas que se encontram numa quina: é isto que tira o ar de tubo."""
    return alto * np.clip(1.02 - np.sqrt((b / larg) ** 2 + .0012), 0, 1)


# --------------------------------------------------------------------------
# Perna
# --------------------------------------------------------------------------
COXA_B = [(900, 114, -41, 106, 108, 100), (800, 122, -42, 98, 104, 94), (705, 130, -38, 84, 92, 84), (645, 138, -34, 73, 80, 72), (585, 145, -32, 76, 84, 70)]
JOELHO_B = [(690, 134, -35, 82, 88, 78), (546, 153, -31, 72, 82, 68), (420, 166, -2, 70, 84, 78)]
CANELA_B = [(486, 166, -10, 70, 84, 68), (425, 167, 0, 66, 78, 80), (350, 178, 3, 62, 70, 78), (250, 197, -2, 49, 56, 55), (165, 205, -5, 40, 48, 44), (118, 205, -8, 43, 55, 49), (78, 204, -10, 56, 76, 60)]


@peca
def coxa_lamina(k):
    """Três lâminas da coxa, de cima (0) para o joelho (2), com o bico para baixo."""
    c = revolto(COXA_B, frente=math.radians(-68))
    a, b = ((764, 886), (694, 806), (600, 742))[k]
    f, q = chapa(c, lambda q: smax(np.abs(q.b + 6) - (196, 190, 176)[k], np.maximum(a + .20 * np.abs(q.b) - q.z, q.z - b), 16),
                 sobe=(15, 8, 1)[k], esp=6, rolo=6.5, chanfro=20, cai=6, extra=lambda q: vinco(q.b, 96, 17), sem=k)
    return f, q, (-20, -190, 580), (260, 90, 905)


@peca
def joelho_copa():
    """Copa em quilha, comprida, com bico em baixo."""
    c = domo((153, -36, 546), (68, 92, 94), (.10, -1, .04), (0, 0, 1), abre=112)
    pol = [(-52, 58), (0, 84), (52, 58), (64, 0), (44, -58), (0, -96), (-44, -58), (-64, 0)]
    f, q = chapa(c, lambda q: np.maximum(forma(q.x - 154, q.z - 546, pol, 14), 40 * (q.y > 4) - 20), chanfro=18, cai=5, rolo=6.5, extra=lambda q: vinco(q.x - 153, 58, 27) * liso(122, 40, q.a))
    return f, q, (50, -190, 420), (260, 60, 670)


@peca
def joelho_asa():
    """Asa de fora do joelho: leque com raio ao meio, afastada da perna."""
    y, z = np.linspace(-120, 92, 100), np.linspace(434, 658, 106)
    Y, Z = np.meshgrid(y, z, indexing="ij")
    X = 205 + 54 * np.clip((Y + 120) / 180, 0, 1) ** .72 - 12 * ((Z - 546) / 90) ** 2 + 8 * liso(30, 92, Y)
    c = Carta(np.stack([X, Y, Z], -1), (100, -20, 546), 53)
    pol = [(-104, -26), (-48, -54), (18, -88), (62, -66), (50, 0), (62, 66), (18, 88), (-48, 54), (-104, 26)]
    f, q = chapa(c, lambda q: forma(q.y, q.z - 546, pol, 8), esp=5, rolo=6, chanfro=14, cai=4, martelo=.3, extra=lambda q: vinco(q.z - 546, 40, 11) + 5 * gauss(np.abs(q.z - 546) - (q.y + 110) * .36, 7))
    return f, q, (180, -140, 430), (300, 100, 665), 2.0


@peca
def joelho_lamina(k):
    c = revolto(JOELHO_B, frente=math.radians(-80))
    a, b = ((596, 652), (438, 500))[k]
    f, q = chapa(c, lambda q: smax(np.abs(q.b) - 132, np.maximum(a + (.16 if k == 0 else .22) * np.abs(q.b) - q.z, q.z - b - (.16 if k == 0 else .1) * np.abs(q.b)), 12), sobe=(5, 6)[k], chanfro=14, cai=4, rolo=5.5, extra=lambda q: vinco(q.b, 84, 15))
    return f, q, (40, -180, 420), (270, 80, 690)


@peca
def canela():
    """Greva: quina à frente, barriga da perna atrás, tornozelo fino, boca aberta sobre o pé, junta das duas metades."""
    c = revolto(CANELA_B, frente=math.radians(-86))
    f, q = chapa(c, lambda q: np.maximum(82 + 24 * np.clip(-q.y / 60, -1, 1) - q.z, q.z - 456 - 20 * np.clip(1 - np.abs(q.b) / 60, 0, 1) + 30 * liso(0, 60, q.y)), chanfro=20, cai=5, rolo=7,
                 extra=lambda q: vinco(q.b, 78, 17) * liso(96, 150, q.z) - 5 * gauss(np.abs(q.b) - 112 * np.interp(q.z, [80, 200, 420], [.95, .78, 1.05]), 3.2))
    return f, q, (80, -150, 50), (290, 130, 500)


@peca
def canela_reforco():
    """Segunda chapa na canela: escudo comprido, em bico."""
    c = revolto(CANELA_B, frente=math.radians(-86))
    pol = [(-58, 438), (0, 456), (58, 438), (50, 330), (0, 236), (-50, 330)]
    f, q = chapa(c, lambda q: forma(q.b, q.z, pol, 8), sobe=9, esp=6, chanfro=14, cai=4, rolo=5.5, extra=lambda q: vinco(q.b, 78, 17))
    return f, q, (80, -150, 215), (270, 60, 475), 2.0


@peca
def correia(z, larg=24, coxa=False):
    c = revolto(COXA_B if coxa else CANELA_B, frente=math.pi / 2)
    f, q = chapa(c, lambda q: np.maximum(np.abs(q.z - z - .12 * q.x) - larg / 2, -(q.y + 24)), sobe=8, esp=6, rolo=0, chanfro=3, cai=1.4, martelo=.3)
    return f, q, (0, -160, z - 60), (290, 130, z + 70)


# pé: afilado, com calcanhar justo
def _pe(y):
    """Centro x, meia largura, topo z, por y."""
    return [np.interp(y, [-262, -240, -204, -158, -108, -50, 0, 36, 58], t) for t in
            ([184, 186, 191, 196, 200, 203, 204, 204, 204], [10, 21, 34, 44, 44, 38, 35, 32, 20], [15, 23, 34, 47, 66, 94, 112, 102, 80])]


def _calcado(P):
    y = np.linspace(-222, 56, 40)
    cx, w, tz = _pe(y)
    w, tz = w - 7, tz - 8
    d = haste(P, np.stack([cx, y, (tz - 14) / 2, (tz + 14) / 2, w], 1), ref=(0, 0, 1), quina=2.4, passo=3)
    d = smin(d, cap(P, (204, 2, 60), (206, -14, 150), 38, 27), 14)
    d = smax(d, -10 - P[:, 2], 6)
    cx, w, _ = _pe(P[:, 1])
    s = np.maximum(np.abs(P[:, 0] - cx) - w - 1, np.maximum(-258 - P[:, 1], P[:, 1] - 60))
    sola = smax(s, np.abs(P[:, 2] + 13) - 6, 3)
    salto = smax(smax(s, 4 - P[:, 1], 3), np.abs(P[:, 2] + 17) - 9, 3)
    return smin(d, np.minimum(sola, salto), 1.5) + .5 * ruido(P, 18, 2)


@peca
def calcado():
    return _calcado, lambda P: (.35 * liso(-4, -10, P[:, 2]), np.zeros(len(P))), (130, -300, -32), (280, 90, 190), 2.4


@peca
def sabatao(k):
    """Cinco lâminas do pé, do tornozelo (0) à ponta (4), em espinha."""
    y = np.linspace(14, -276, 150)
    cx, w, tz = _pe(np.maximum(y, -262))
    fecha = np.sqrt(np.clip(1 - (np.clip(-246 - y, 0, None) / 30) ** 2, .0004, 1))                 # a ponta fecha
    w, tz = (w + 6) * fecha - 6, (tz + 4) * fecha - 4
    q = np.radians(np.linspace(-106, 106, 110))
    S = np.stack([cx[:, None] + (w + 6)[:, None] * np.sign(np.sin(q)) * np.abs(np.sin(q)) ** .9, np.repeat(y[:, None], 110, 1), 3 + (tz + 4)[:, None] * np.cos(q)], -1)
    c = Carta(S, np.stack([cx, y, 0 * y], -1)[:, None], 55)
    a, b = ((-62, 12), (-112, -40), (-160, -90), (-204, -138), (-300, -182))[k]
    e = lambda q: q.y + .30 * np.abs(q.b)  # noqa: E731
    f, r = chapa(c, lambda q: np.maximum(np.maximum(a - e(q), e(q) - b), 2 - q.z), sobe=(14, 10, 7, 3, 0)[k], esp=5, rolo=(5.4, 5, 4.6, 4.4, 3.6)[k], chanfro=12, cai=3,
                 extra=lambda q: vinco(q.x - np.interp(q.y, [-280, -108, 0], [184, 200, 204]), 40, 10), martelo=.3)
    return f, r, (130, -310, -8), (280, 50, 160), 1.8


@peca
def calcanhar():
    c = revolto([(-6, 204, 6, 40, 40, 58), (40, 204, 6, 39, 40, 58), (96, 204, 0, 42, 40, 58)], frente=math.pi / 2)
    f, q = chapa(c, lambda q: smax(np.abs(q.b) - 74, np.maximum(-4 - q.z, q.z - 84 + .25 * np.abs(q.b)), 10), sobe=3, esp=5, rolo=5, chanfro=12, cai=3, extra=lambda q: vinco(q.b, 40, 7))
    return f, q, (140, -60, -20), (270, 90, 105), 2.0


def pernas():
    r = [(coxa_lamina(k), ("ferro", "ferro", "ferro2")[k], "LeftUpLeg") for k in range(3)]
    r += [(joelho_lamina(0), "ferro", "LeftKnee"), (joelho_lamina(1), "ferro", "LeftKnee"), (joelho_copa(), "ferro2", "LeftKnee"), (joelho_asa(), "ferro", "LeftKnee"),
          (canela(), "ferro", "LeftLeg"), (canela_reforco(), "ferro2", "LeftLeg"), (correia(664, coxa=True), "couro", "LeftUpLeg"), (correia(392), "couro", "LeftLeg"), (correia(210), "couro", "LeftLeg"),
          (calcado(), "couro", "LeftFoot"), (calcanhar(), "ferro", "LeftFoot")]
    r += [(sabatao(k), "ferro2" if k in (1, 4) else "ferro", "LeftFoot") for k in range(5)]
    r.append((junta([rebite(A3(261, y, z), (1, 0, 0), 8, 6) for y, z in ((-14, 546),)]), "ferro2", "LeftKnee"))
    return r


# --------------------------------------------------------------------------
# Braço
# --------------------------------------------------------------------------
BRACO_B = [(330, 1543, -16, 74, 72, 72), (410, 1542, -17, 69, 67, 65), (500, 1541, -19, 62, 62, 60)]
ANTEB_B = [(552, 1541, -22, 72, 68, 66), (600, 1541, -22, 64, 62, 60), (650, 1541, -21, 60, 57, 55), (720, 1541, -20, 50, 47, 46), (780, 1541, -19, 43, 41, 41), (800, 1541, -19, 43, 41, 41)]


@peca
def braco_lamina(k):
    c = revolto(BRACO_B, "x", frente=0)
    a, b = ((338, 434), (408, 492))[k]
    f, q = chapa(c, lambda q: smax(np.abs(q.b) - 138, np.maximum(a - q.x, q.x + .16 * np.abs(q.b) - b), 14), sobe=(8, 1)[k], chanfro=16, cai=5, rolo=6, extra=lambda q: vinco(q.b, 72, 10))
    return f, q, (320, -115, 1430), (505, 90, 1645)


@peca
def cotovelo_copa():
    e = unit((0, .93, .36))
    c = domo((527, -22, 1540), (86, 92, 88), e, (1, 0, 0), abre=112)
    w = np.cross(e, (1, 0, 0))
    lado = lambda q: (q.P - v3((527, -22, 1540))) @ v3(w)  # noqa: E731
    f, q = chapa(c, lambda q: forma(q.x - 527, lado(q), [(-82, 0), (-40, 62), (40, 62), (82, 0), (40, -62), (-40, -62)], 14) + 40 * (q.a > 150), chanfro=16, cai=5, rolo=6, extra=lambda q: vinco(lado(q), 60, 15) * liso(120, 60, q.a))
    return f, q, (420, -110, 1420), (630, 110, 1670)


@peca
def cotovelo_asa():
    """Asa de fora do cotovelo; com o braço caído olha para o lado."""
    x, y = np.linspace(430, 624, 98), np.linspace(-112, 78, 96)
    X, Y = np.meshgrid(x, y, indexing="ij")
    Z = 1612 + 34 * np.clip((60 - Y) / 150, 0, 1) ** .8 - 11 * ((X - 527) / 80) ** 2
    c = Carta(np.stack([X, Y, Z], -1), (527, -20, 1500), 48)
    pol = [(-22, 68), (-50, 10), (-80, -48), (-58, -88), (0, -74), (58, -88), (80, -48), (50, 10), (22, 68)]
    f, q = chapa(c, lambda q: forma(q.x - 527, q.y, pol, 8), esp=5, rolo=5.5, chanfro=13, cai=4, martelo=.3, extra=lambda q: vinco(q.x - 527, 36, 10))
    return f, q, (430, -125, 1580), (625, 90, 1675), 2.0


@peca
def bracal(fora):
    c = revolto(ANTEB_B, "x", frente=0 if fora else math.pi)
    if fora:
        f, q = chapa(c, lambda q: smax(np.abs(q.b) - 116 + (q.x - 574) * .19, np.maximum(566 + .16 * np.abs(q.b) - q.x, q.x - 772), 14), sobe=7, chanfro=16, cai=5, rolo=6.5, extra=lambda q: vinco(q.b, 62, 13) * liso(790, 720, q.x))
    else:
        f, q = chapa(c, lambda q: np.maximum(np.abs(q.b) - 100, np.abs(q.x - 676) - 98), chanfro=0, rolo=4)
    return f, q, (550, -115, 1450), (800, 80, 1640)


@peca
def correia_braco(x, larg=20):
    c = revolto(ANTEB_B, "x", frente=0)
    f, q = chapa(c, lambda q: np.maximum(np.abs(q.x - x) - larg / 2, 44 - np.abs(q.b)), sobe=10, esp=5, rolo=0, chanfro=3, cai=1.4, martelo=.3)
    return f, q, (x - 30, -110, 1440), (x + 30, 80, 1650)


@peca
def punho_sino():
    """Canhão da manopla: abre em sino por cima do braçal."""
    c = revolto([(734, 1541, -19, 74, 68, 68), (766, 1541, -19, 60, 56, 56), (800, 1541, -19, 47, 45, 45), (838, 1541, -20, 39, 47, 41)], "x", frente=0, passo=1.8)
    f, q = chapa(c, lambda q: np.maximum(740 - 12 * np.clip(1 - np.abs(q.b) / 60, 0, 1) - q.x, q.x - 830 - 6 * np.cos(q.b / 42)), esp=4.5, rolo=5.5, chanfro=14, cai=4, martelo=.3, extra=lambda q: vinco(q.b, 50, 8) * liso(836, 800, q.x))
    return f, q, (715, -110, 1450), (850, 70, 1640), 1.8


def bracos(hd):
    r = [(braco_lamina(0), "ferro", "LeftArm"), (braco_lamina(1), "ferro2", "LeftArm"), (A.cotoveleira_lamina(0), "ferro", "LeftElbow"), (A.cotoveleira_lamina(1), "ferro", "LeftElbow"), (cotovelo_copa(), "ferro2", "LeftElbow"), (cotovelo_asa(), "ferro", "LeftElbow"),
         (bracal(False), "ferro", "LeftForeArm"), (bracal(True), "ferro", "LeftForeArm"), (correia_braco(622), "couro", "LeftForeArm"), (correia_braco(700), "couro", "LeftForeArm"),
         (punho_sino(), "ferro2", "LeftHand"), (A.dorso(), "ferro", "LeftHand")]
    r += [(p, "ferro", o) for p, o in A.dedos_ferro(hd)]
    c = revolto(ANTEB_B, "x", frente=0)
    p, n = c.perto((622, -92, 1548))
    r.append((junta(fivela(p + n * 11, n, (0, .2, 1), 30, 3)), "ferro2", "LeftForeArm"))
    return r


# --------------------------------------------------------------------------
# Cintura
# --------------------------------------------------------------------------
ANCA_B = [(1130, 0, -20, 176, 142, 116), (1060, 0, -20, 192, 156, 136), (980, 0, -20, 222, 182, 166), (880, 0, -20, 248, 204, 192), (720, 0, -20, 268, 222, 212)]


def anca():
    return revolto(ANCA_B, frente=-math.pi / 2, passo=2.6, pot=2.15)


@peca
def saiote(k):
    """Três lâminas à volta da anca, com bico à frente; cada uma tapa a de baixo."""
    c = anca()
    z1 = 1112 - 42 * k
    f, q = chapa(c, lambda q: np.maximum(z1 - 58 - 20 * np.clip(1 - np.abs(q.b) / 110, 0, 1) - q.z, q.z - z1), sobe=(17, 10, 3)[k], esp=6, rolo=6.5, chanfro=16, cai=5, extra=lambda q: vinco(q.b, 110, 13), sem=k)
    return f, q, (-270, -250, z1 - 100), (270, 210, z1 + 20), 2.4


@peca
def escarcela(b0, b1, z0, z1, parte):
    """Chapa pendente em duas lâminas (parte 0 em cima, 1 em baixo), quina ao meio e bico comprido."""
    c = anca()
    m, l = (b0 + b1) / 2, (b1 - b0) / 2
    zm = z0 + (z1 - z0) * .56
    if parte == 0:
        pol = [(b0 + 6, z1), (b1 - 6, z1), (b1, zm - 6), (m, zm - 40), (b0, zm - 6)]
    else:
        pol = [(b0 + 8, zm + 30), (b1 - 8, zm + 30), (b1 - 12, z0 + 60), (m, z0), (b0 + 12, z0 + 60)]
    f, q = chapa(c, lambda q: forma(q.b, q.z, pol, 10), sobe=11 if parte == 0 else 2, chanfro=18, cai=5, rolo=7, extra=lambda q: vinco(q.b - m, l * 1.05, 20), sem=parte)
    return f, q, (-310, -290, z0 - 20), (310, 240, z1 + 20), 2.4


def vestir(fig):
    """No lugar de `Figura.base()`: ferro novo, luvas e malha."""
    for e in (False, True):
        for p, m, o in pernas() + bracos(fig.hd):
            fig.poe(p, m, o, e)
    fig.luvas()
    fig.forro()


def cintura(fig, escarcelas=True):
    for k in range(3):
        fig.poe(saiote(k), ("ferro", "ferro2", "ferro")[k], "Hips")
    if escarcelas:
        for e in (False, True):
            for p in (1, 0):
                fig.poe(escarcela(42, 226, 752, 992, p), ("ferro2", "ferro")[p], "LeftTasset", e)
                fig.poe(escarcela(236, 408, 790, 994, p), ("ferro", "ferro2")[p] if e else "ferro", "LeftTasset", e)


# --------------------------------------------------------------------------
# Materiais: ferro negro e lã quase preta
# --------------------------------------------------------------------------
def mat_ferro_negro(Z, nome, cor, fundo, gasto, rug, ferrugem=.8):
    """Ferro de forja por polir: película negra, reflexo largo e partido, luz só na quina gasta, ferrugem onde as peças se tocam."""
    s = Z.No(nome)
    rgba = Z.rgba
    loc, pos = s.atr("loc", True), s.n("NewGeometry").outputs["Position"]
    quina, dentro, tom = s.atr("quina"), s.atr("dentro"), s.atr("tom")
    larga, media, fina = s.ruido(loc, 4.6, 6, .66), s.ruido(loc, 18, 7, .72), s.ruido(loc, 95, 5, .7)
    martelo = s.n("TexVoronoi", feature="SMOOTH_F1", e={"Vector": loc, "Scale": 24.0, "Smoothness": .9}).outputs[0]
    risco = s.ruido(loc, 26, 5, .74, (1, 1, .10))
    c = s.mix(s.faixa(larga, .36, .64), rgba(cor), rgba(fundo))
    c = s.mix(s.mat("MULTIPLY", s.faixa(media, .46, .70), .6), c, rgba(fundo))
    c = s.mix(s.mat("MULTIPLY", tom, .35), c, rgba("#8A7F78"), "MULTIPLY")
    c = s.mix(s.mat("MULTIPLY", s.faixa(risco, .62, .74), .22), c, rgba(gasto))
    # ferrugem: nas juntas e em manchas largas que escorrem
    ao = s.n("AmbientOcclusion", samples=6, e={"Distance": .075}).outputs["AO"]
    escorre = s.ruido(loc, 11, 6, .7, (1, 1, .35))
    so = s.faixa(s.mat("ADD", ao, s.mat("MULTIPLY", s.mat("SUBTRACT", escorre, .5), 1.5)), .82, .34)
    so = s.mat("MULTIPLY", s.mat("MAXIMUM", so, s.mat("MULTIPLY", s.faixa(escorre, .60, .74), .55)), ferrugem)
    c = s.mix(so, c, s.mix(s.faixa(fina, .38, .62), rgba("#3B2013"), rgba("#1C100B")))
    # a quina nua
    q = s.faixa(s.mat("ADD", s.mat("MULTIPLY", quina, .60), s.mat("MULTIPLY", s.mat("SUBTRACT", s.ruido(loc, 15, 8, .80), .5), 3.6)), .58, 1.10)
    c = s.mix(s.mat("MULTIPLY", q, .85), c, rgba(gasto))
    r = s.faixa(s.mat("ADD", s.mat("MULTIPLY", media, .55), s.mat("MULTIPLY", larga, .45)), .36, .64, rug[0], rug[1])
    r = s.mat("ADD", r, s.mat("MULTIPLY", so, .30))
    r = s.mat("SUBTRACT", r, s.mat("MULTIPLY", q, .14))
    c = s.mix(dentro, c, rgba("#060607"))
    r = s.mat("MAXIMUM", r, s.mat("MULTIPLY", dentro, .85))
    c, r, g = Z._geada(s, c, r, loc, pos)
    metal = s.mat("SUBTRACT", s.mat("SUBTRACT", 1.0, s.mat("MULTIPLY", so, .85)), g)
    h = s.mat("ADD", s.mat("ADD", s.mat("MULTIPLY", martelo, 1.5), s.mat("MULTIPLY", media, .9)), s.mat("ADD", s.mat("MULTIPLY", fina, .14), s.mat("MULTIPLY", s.mat("MAXIMUM", g, so), .4)))
    b = s.n("Bump", e={"Strength": .42, "Distance": .006, "Height": h}).outputs[0]
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Metallic": s.mat("MAXIMUM", metal, 0.0), "Specular IOR Level": .4}))


def materiais(Z):
    mat_ferro_negro(Z, "ferro", "#565B61", "#2B2D31", "#8F9498", (.36, .62))
    mat_ferro_negro(Z, "ferro2", "#625C57", "#322E2C", "#99938B", (.40, .66), 1.0)
    Z.mat_brasa("brasa_olho", 7.0)
    p = next(n for n in Z.mat_crina().node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Specular IOR Level"].default_value, p.inputs["Roughness"].default_value = .28, .52
    Z.mat_la("ferrugem", claro="#3B2620", meio="#251713", escuro="#0D0706", medio="#2B1914", desbota="#54413A", brilho=.10)
