"""Braços, pernas, mãos e botas iguais nas três propostas, e o molde do tronco. Tudo em mm, no descanso (lado esquerdo)."""
import math

import numpy as np

import campo as C
from campo import cap, cava, el, gauss, haste, liso, ruido, smax, smin, v3
from cavalo import unit
from forja import (Carta, Placa, chapa, domo, fivela, forma, junta, linha, peca, rebite, revolto, rret, tubo)

A3 = lambda *p: np.array(p, float)  # noqa: E731
MAO = 1.13


# --------------------------------------------------------------------------
# Tronco
# --------------------------------------------------------------------------
TRONCO = [(1000, 0, -20, 192, 140, 142), (1050, 0, -20, 182, 136, 128), (1110, 0, -22, 172, 134, 112), (1170, 0, -24, 171, 138, 106),
          (1240, 0, -25, 180, 148, 110), (1320, 0, -25, 201, 163, 122), (1400, 0, -25, 221, 169, 136), (1460, 0, -25, 228, 162, 140),
          (1520, 0, -25, 222, 142, 134), (1570, 0, -24, 188, 114, 112), (1610, 0, -22, 140, 90, 86), (1650, 0, -20, 104, 74, 66)]


def tronco(lado="frente", passo=2.6):
    k = ("tr", lado, passo)
    if k not in _T:
        _T[k] = revolto(TRONCO, frente=-math.pi / 2 if lado == "frente" else math.pi / 2, passo=passo, pot=2.25)
    return _T[k]


_T = {}


# --------------------------------------------------------------------------
# Braço (eixo x; b = 0 para fora, + para trás)
# --------------------------------------------------------------------------
BRACO = [(330, 1543, -16, 72, 70, 70), (400, 1542, -17, 70, 68, 66), (490, 1541, -19, 62, 62, 60)]
ANTEB = [(560, 1541, -22, 60, 57, 57), (620, 1541, -21, 61, 58, 57), (700, 1541, -20, 53, 50, 49), (775, 1541, -19, 45, 42, 42), (800, 1541, -19, 44, 42, 42)]


@peca
def braco_chapa():
    c = revolto(BRACO, "x", frente=0)
    f, q = chapa(c, lambda q: rret(q.x, q.b, 352, 484, -128, 128, 26), chanfro=22, cai=5)
    return f, q, (330, -110, 1440), (500, 80, 1640)


@peca
def cotoveleira():
    e = unit((0, .93, .36))
    c = domo((527, -22, 1540), (84, 80, 80), e, (1, 0, 0), abre=112)
    cr = lambda q: 10 * gauss(((q.P - v3((527, -22, 1540))) @ v3(np.cross(e, (1, 0, 0)))), 9) * liso(110, 40, q.a)  # noqa: E731
    f, q = chapa(c, lambda q: np.hypot(q.x - 527, ((q.P - v3((527, -22, 1540))) @ v3(np.cross(e, (1, 0, 0)))) * .86) - 74 + 40 * (q.a > 150), chanfro=20, cai=5, extra=cr)
    return f, q, (420, -110, 1420), (630, 90, 1660)


@peca
def cotoveleira_lamina(qual):
    c = revolto([(440, 1541, -19, 68, 66, 66), (527, 1541, -20, 72, 68, 70), (620, 1541, -22, 65, 62, 62)], "x", frente=math.radians(50))
    a, b = ((458, 500), (556, 600))[qual]
    f, q = chapa(c, lambda q: rret(q.x, q.b, a, b, -118, 118, 18), chanfro=12, cai=3, rolo=5)
    return f, q, (430, -110, 1440), (630, 80, 1640)


@peca
def bracal(fora):
    c = revolto(ANTEB, "x", frente=0 if fora else math.pi)
    if fora:
        f, q = chapa(c, lambda q: rret(q.x, q.b, 584, 786, -118 + (q.x - 584) * .17, 118 - (q.x - 584) * .17, 22), sobe=6, chanfro=20, cai=4, extra=lambda q: 5 * gauss(q.b, 7) * liso(780, 740, q.x) * liso(590, 630, q.x))
    else:
        f, q = chapa(c, lambda q: rret(q.x, q.b, 588, 782, -100, 100, 12), chanfro=0, rolo=4)
    return f, q, (570, -110, 1460), (800, 70, 1625)


@peca
def correia_braco(x, larg=22):
    c = revolto(ANTEB if x > 540 else BRACO, "x", frente=0)
    f, q = chapa(c, lambda q: np.abs(q.x - x) - larg / 2, sobe=10 if x > 540 else 8, esp=5, rolo=0, chanfro=3, cai=1.4, martelo=.3)
    return f, q, (x - 30, -110, 1440), (x + 30, 80, 1640)


# --------------------------------------------------------------------------
# Mão (escala MAO à volta do punho)
# --------------------------------------------------------------------------
PUNHO = A3(803, -19, 1541)


def mm(x, y, z):
    return PUNHO + (A3(x, y, z) - PUNHO) * MAO


@peca
def punho():
    c = revolto([(778, 1541, -19, 47, 45, 45), (812, 1541, -18, 41, 41, 39), (836, 1541, -20, 38, 46, 40)], "x", frente=0, passo=1.6)
    f, q = chapa(c, lambda q: np.maximum(782 - q.x, q.x - 830 - 6 * np.cos(q.b / 42)), esp=4, rolo=4, chanfro=10, cai=2.5, martelo=.3)
    return f, q, (768, -80, 1480), (850, 40, 1600), 1.6


@peca
def dorso():
    x, y = np.linspace(824, 936, 90), np.linspace(-92, 46, 110)
    X, Y = np.meshgrid(x, y, indexing="ij")
    nos = sum(4.2 * gauss(Y - k, 9) for k in (-72, -38, -11, 16)) * gauss(X - 922, 15)
    Z = 1575 - 22 * np.abs((Y + 27) / 66) ** 2.6 - 9 * liso(905, 945, X) + nos + 2 * gauss(X - 870, 30)
    c = Carta(np.stack([X, Y, Z], -1), (880, -25, 1500), 55)
    f, q = chapa(c, lambda q: forma(q.x, q.y, [(834, -50), (862, -70), (900, -88), (930, -84), (936, -30), (928, 30), (900, 36), (856, 20), (834, 6)], 14), esp=4, rolo=3.6, chanfro=12, cai=3, martelo=.3)
    return f, q, (815, -105, 1500), (950, 60, 1610), 1.5


@peca
def falange(ax, ay, az, bx, by, bz, r, fim=False):
    a, b = A3(ax, ay, az), A3(bx, by, bz)
    d = unit(b - a)
    L = np.linalg.norm(b - a)
    y = unit(np.cross((0, 0, 1), d))
    z = np.cross(d, y)
    t, q = np.linspace(-6, L + (9 if fim else 3), 40), np.radians(np.linspace(-112, 112, 60))
    rr = r * (1 + .10 * np.cos(np.linspace(0, 2 * math.pi, 40))) * (np.sqrt(np.clip(1 - np.clip((t - L * .55) / (L * .45 + 10), 0, 1) ** 2 * .75, .05, 1)) if fim else 1)
    S = a + d * t[:, None, None] + rr[:, None, None] * (y * np.sin(q)[None, :, None] + z * np.cos(q)[None, :, None] * 1.02)
    c = Carta(S, (a + d * t[:, None])[:, None], 30)
    f, w = chapa(c, lambda q: rret(q.a, q.b, 3, t[-1] + 6 - 2, -r * 1.55, r * 1.55, 5), esp=2.6, rolo=2.0, chanfro=5, cai=1.2, martelo=.12)
    lo = np.minimum(a, b) - r * 1.8
    return f, w, lo, np.maximum(a, b) + r * 1.8, 1.05


def dedos_ferro(hd):
    """hd: nome -> cabeça do osso (mm, já na escala da mão). Devolve [(Placa, osso)]."""
    out = []
    for d in ("Index", "Middle", "Ring", "Pinky"):
        p = [hd[f"LeftHand{d}{k}"] for k in (1, 2, 3)]
        r = 12.6 if d != "Pinky" else 11.2
        for k in range(3):
            fim = k == 2
            q = p[k + 1] if not fim else p[2] + unit(p[2] - p[1]) * 25
            out.append((falange(*np.round(p[k] + [0, 0, .5], 1), *np.round(q, 1), r - .7 * k, fim), f"LeftHand{d}{k + 1}"))
    p = [hd[f"LeftHandThumb{k}"] for k in (1, 2, 3)]
    fim = p[2] + unit(p[2] - p[1]) * 30
    out.append((falange(*np.round(p[1], 1), *np.round(p[2], 1), 14.0), "LeftHandThumb2"))
    out.append((falange(*np.round(p[2], 1), *np.round(fim, 1), 13.0, True), "LeftHandThumb3"))
    return out


# --------------------------------------------------------------------------
# Perna (eixo z)
# --------------------------------------------------------------------------
COXA = [(900, 114, -41, 104, 104, 100), (793, 124, -42, 98, 100, 96), (705, 130, -38, 86, 91, 86), (616, 141, -32, 73, 78, 72), (570, 147, -31, 70, 74, 68)]
JOELHO = [(660, 138, -34, 78, 82, 74), (546, 153, -31, 76, 86, 70), (440, 164, -4, 68, 78, 72)]
CANELA = [(480, 166, -10, 65, 75, 66), (407, 167, 2, 65, 73, 76), (322, 183, 2, 62, 67, 68), (236, 199, -2, 53, 58, 57), (150, 206, -5, 45, 52, 52), (70, 204, -6, 52, 62, 62)]


@peca
def coxote():
    c = revolto(COXA, frente=math.radians(-62))
    f, q = chapa(c, lambda q: np.maximum(rret(q.b, q.z, -205, 190, 612, 868, 40), 0 * q.b - 400), chanfro=26, cai=6, extra=lambda q: 6 * gauss(q.b + 20, 10) * liso(620, 680, q.z) * liso(860, 780, q.z))
    return f, q, (0, -170, 590), (250, 80, 890)


@peca
def joelheira():
    c = domo((153, -36, 546), (80, 86, 86), (.12, -1, .05), (0, 0, 1), abre=112)
    f, q = chapa(c, lambda q: np.hypot((q.x - 156) * .92, (q.z - 548)) - 74 + 40 * (q.y > 10), chanfro=22, cai=5, extra=lambda q: 11 * gauss(q.x - 153, 9) * liso(100, 40, q.a))
    return f, q, (50, -150, 440), (260, 60, 660)


@peca
def joelheira_lamina(qual):
    c = revolto(JOELHO, frente=math.radians(-78))
    a, b = ((592, 640), (448, 500))[qual]
    f, q = chapa(c, lambda q: rret(q.b, q.z, -128, 140, a, b, 20), chanfro=14, cai=4, rolo=5, extra=lambda q: 7 * gauss(q.x - 155, 9))
    return f, q, (40, -150, 430), (270, 70, 660)


@peca
def greva():
    c = revolto(CANELA, frente=math.radians(-86))
    f, q = chapa(c, lambda q: np.maximum(92 + 20 * np.clip(-q.y / 60, -1, 1) - q.z, q.z - 468 + 34 * liso(0, 60, q.y)), chanfro=22, cai=5, extra=lambda q: 9 * gauss(q.b, 8) * liso(130, 180, q.z) * liso(468, 430, q.z))
    return f, q, (80, -130, 50), (280, 120, 480)


@peca
def correia_perna(z, larg=26):
    c = revolto(COXA if z > 560 else CANELA, frente=math.pi / 2)
    f, q = chapa(c, lambda q: np.abs(q.z - z - .10 * q.x) - larg / 2, sobe=6, esp=5, rolo=0, chanfro=3, cai=1.4, martelo=.3)
    return f, q, (0, -160, z - 50), (270, 110, z + 50)


def _peso(y):
    """Bota: centro x, meia largura, topo z, por y."""
    return [np.interp(y, [-236, -216, -180, -136, -84, -30, 20, 62, 84], t) for t in
            ([192, 193, 195, 198, 201, 203, 203, 203, 203], [30, 42, 50, 55, 51, 46, 45, 42, 26], [30, 42, 52, 64, 84, 108, 120, 110, 80])]


def _bota(P):
    y = np.linspace(-206, 84, 40)
    cx, w, tz = _peso(y)
    bico = 9 * liso(-70, -160, y)                                          # à frente o couro recua, para não furar a biqueira
    w, tz = w - bico, tz - bico
    d = haste(P, np.stack([cx, y, (tz - 14) / 2, (tz + 14) / 2, w], 1), ref=(0, 0, 1), quina=2.5, passo=3)
    d = smin(d, cap(P, (204, 4, 60), (206, -16, 150), 44, 27), 16)
    d = smax(d, -10 - P[:, 2], 6)
    # sola e salto
    cx, w, _ = _peso(P[:, 1])
    s = np.abs(P[:, 0] - cx) - w - 3
    s = np.maximum(s, np.maximum(-240 - P[:, 1], P[:, 1] - 86))
    sola = smax(s, np.abs(P[:, 2] + 13) - 6, 3)
    salto = smax(smax(s, 12 - P[:, 1], 3), np.abs(P[:, 2] + 17) - 9, 3)
    d = smin(d, np.minimum(sola, salto), 1.5)
    d = d - 2.2 * gauss(ruido(P, (60, 26, 26), 4), .5) * liso(30, 70, P[:, 2]) * gauss(P[:, 1] + 10, 60)
    return d + .5 * ruido(P, 18, 2)


@peca
def bota():
    return _bota, lambda P: (.35 * liso(-4, -10, P[:, 2]), np.zeros(len(P))), (120, -285, -32), (290, 110, 190), 2.4


@peca
def escarpe(k):
    """Lâminas do peito do pé, da canela (0) à biqueira (3)."""
    y = np.linspace(4, -250, 130)
    cx, w, tz = _peso(np.maximum(y, -236))
    fecha = np.sqrt(np.clip(1 - (np.clip(-216 - y, 0, None) / 35) ** 2, .0004, 1))                 # a biqueira fecha
    w, tz = (w + 7) * fecha - 7, (tz + 4) * fecha - 4
    q = np.radians(np.linspace(-104, 104, 110))
    S = np.stack([cx[:, None] + (w + 7)[:, None] * np.sign(np.sin(q)) * np.abs(np.sin(q)) ** .85, np.repeat(y[:, None], 110, 1) + 14 * (1 - np.cos(q)) * 1.0, 4 + (tz + 4)[:, None] * np.cos(q)], -1)
    c = Carta(S, np.stack([cx, y, 0 * y], -1)[:, None], 55)
    a, b = ((-58, 2), (-108, -42), (-158, -90), (-236, -142))[k]
    f, r = chapa(c, lambda q: np.maximum(np.maximum(a - (q.y - .0008 * q.b ** 2), (q.y - .0008 * q.b ** 2) - b), 2 - q.z) if k < 3 else np.maximum(np.maximum(-300 - q.y, (q.y - .0008 * q.b ** 2) - b), 2 - q.z),
                 sobe=(9, 6, 3, 0)[k], esp=5, rolo=4.6, chanfro=14, cai=3, extra=lambda q: 6 * gauss(q.x - np.interp(q.y, [-262, 0], [190, 203]), 8), martelo=.3)
    return f, r, (120, -285, -8), (290, 40, 150), 1.9


def pernas():
    """[(Placa, material, osso)] da perna esquerda."""
    r = [(coxote(), "ferro", "LeftUpLeg"), (joelheira_lamina(0), "ferro", "LeftKnee"), (joelheira_lamina(1), "ferro", "LeftKnee"), (joelheira(), "ferro2", "LeftKnee"),
         (greva(), "ferro", "LeftLeg"), (correia_perna(730), "couro", "LeftUpLeg"), (correia_perna(400), "couro", "LeftLeg"), (correia_perna(215), "couro", "LeftLeg"),
         (bota(), "couro", "LeftFoot")]
    r += [(escarpe(k), "ferro", "LeftFoot") for k in range(4)]
    c = revolto(JOELHO, frente=math.radians(-78))
    rb = [rebite(p + n * 1, n, 7) for p, n in (c.ab(np.argmin(np.abs(np.linspace(440, 660, 100) - z)) / 100 * 220, b) for z, b in ((616, -112), (616, 124), (474, -112), (474, 124)))]
    r.append((junta(rb), "ferro2", "LeftKnee"))
    return r


def bracos(hd):
    r = [(braco_chapa(), "ferro", "LeftArm"), (cotoveleira_lamina(0), "ferro", "LeftElbow"), (cotoveleira_lamina(1), "ferro", "LeftElbow"), (cotoveleira(), "ferro2", "LeftElbow"),
         (bracal(False), "ferro", "LeftForeArm"), (bracal(True), "ferro", "LeftForeArm"), (correia_braco(622), "couro", "LeftForeArm"), (correia_braco(738), "couro", "LeftForeArm"),
         (punho(), "ferro", "LeftHand"), (dorso(), "ferro2", "LeftHand")]
    r += [(p, "ferro", o) for p, o in dedos_ferro(hd)]
    c = revolto(ANTEB, "x", frente=0)
    for x in (622, 738):
        p, n = c.perto((x, -90, 1555))
        r.append((junta(fivela(p + n * 11, n, (0, .2, 1), 30, 3)), "ferro2", "LeftForeArm"))
    return r
