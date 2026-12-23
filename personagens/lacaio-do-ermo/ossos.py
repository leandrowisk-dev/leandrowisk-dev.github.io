"""Ossos do Lacaio do Ermo (menos o crânio, em cranio.py), por campo de distância.

Cada ILHA é um osso ou um grupo rígido, 100% presa a um osso do rig. As juntas J vêm do
esqueleto do Venâncio x 0,942 (T-pose), em mm; modelo.py confere se batem com o rig.
Regra das juntas: a cabeça de cada osso é uma bola (ou cilindro) centrada NA junta do rig;
o vizinho encosta nela com 1 a 3 mm de sobreposição. Assim o giro não abre vão.
"""
import math

import numpy as np

import cranio as K
from campo import (cap, caixa, cava, curva, el, eixos, gauss, gradiente, haste, liso, nuvem, quadro,
                   ruido, smax, smin, tubo, une, v3)

J = {
    "quadril": (105.5, 4.0, 861.3), "joelho": (143.0, -27.0, 480.7), "tornozelo": (175.8, -9.3, 65.9),
    "dedos_pe": (172.2, -145.3, 28.3),
    "Spine": (0, -21.2, 996.1), "Spine1": (0, -1.0, 1092.2), "Spine2": (0, 49.3, 1203.6),
    "Neck": (0, -11.5, 1395.6), "Head": (1.3, -19.0, 1431.1),
    "ombro": (166.0, -14.8, 1298.5), "cotovelo": (396.8, -14.8, 1298.5), "punho": (629.7, -14.8, 1298.5),
    "Thumb": [(662.7, -43.7, 1298.3), (671.9, -65.0, 1279.0), (694.2, -88.4, 1263.6), (715.6, -98.3, 1250.5)],
    "Index": [(725.9, -54.4, 1301.6), (749.7, -61.7, 1296.2), (769.8, -67.0, 1286.6), (790.9, -72.7, 1272.8)],
    "Middle": [(728.6, -29.1, 1305.6), (760.6, -29.5, 1295.8), (785.0, -31.4, 1285.4), (807.8, -32.6, 1272.5)],
    "Ring": [(725.4, -9.5, 1304.6), (753.3, -4.8, 1296.7), (775.8, -3.0, 1287.9), (798.3, 0.4, 1275.5)],
    "Pinky": [(719.2, 9.6, 1298.1), (738.1, 15.0, 1291.3), (751.2, 17.9, 1284.1), (767.6, 22.1, 1274.7)],
}
J = {k: np.array(v, float) for k, v in J.items()}


def esp(P):
    q = P.copy()
    q[:, 0] = np.abs(q[:, 0])
    return q


def poro(P, d, forca=1.0, pontas=()):
    """Pele do osso: ondulação larga, grão fino; mais porosa perto das pontas (centro, raio)."""
    r = .26 * ruido(P, 19, 1) + .12 * ruido(P, 6.5, 2) + .05 * ruido(P, 2.4, 3)
    if pontas:
        w = np.zeros(len(P), np.float32)
        for c, rr in pontas:
            w = np.maximum(w, 1 - liso(rr * .6, rr, np.linalg.norm(P - v3(c), axis=1)))
        n = ruido(P, 2.6, 5)
        r = r + w * (.30 * np.maximum(n - .5, 0) + .10 * ruido(P, 1.7, 6))
    return d + forca * r


# ==========================================================================
# Bacia e sacro
# ==========================================================================
def _asa():
    """Asa do ilíaco: chapa curva da crista ao teto do encaixe. (pontos, meia espessura)"""
    # contorno de cima (crista) e de baixo, de trás (PSIS) para a frente (ASIS)
    crista = curva([(42, 70, 922), (48, 70, 952), (70, 60, 974), (102, 37, 984), (126, 6, 983), (134, -22, 971), (127, -44, 948), (121, -46, 932)], 2.0)
    baixo = curva([(48, 52, 908), (60, 44, 906), (78, 33, 897), (91, 22, 888), (99, 8, 884), (104, -8, 884), (109, -22, 890), (114, -32, 899)], 2.0)
    n = 90
    f = lambda c: np.stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(c)), c[:, k]) for k in range(3)], 1)  # noqa: E731
    a, b = f(crista), f(baixo)
    P, R = [], []
    s = np.linspace(0, 1, n)
    for t in np.linspace(0, 1, 60):
        m = b * (1 - t) + a * t
        # fossa ilíaca: a chapa cava para fora no meio
        bojo = 4 * t * (1 - t) * np.sin(np.pi * np.clip(s, 0, 1))
        m[:, 0] += 5.5 * bojo
        m[:, 1] += 3.0 * bojo
        beira = max(gauss(1 - t, .085), 0)
        r = 2.3 + 2.0 * beira + 4.5 * (1 - t) ** 3 + 5.5 * gauss(s - .06, .10) * (1 - .55 * t) + 1.8 * gauss(s - .98, .06)
        r = r + 1.1 * gauss(s - .70, .07) * t                        # tubérculo da crista
        P.append(m)
        R.append(r)
    return np.concatenate(P), np.concatenate(R)


def _sacro():
    linha = curva([(0, -8, 984), (0, 13, 958), (0, 32, 932), (0, 42, 908), (0, 40, 886), (0, 30, 868), (0, 20, 858)], 1.5)
    s = np.linspace(0, 1, len(linha))
    t, nn, _ = quadro(linha, (0, 1, 0))
    larg = np.interp(s, [0, .10, .30, .50, .66, .78, .90, 1], [46, 50, 47, 35, 22, 10, 6, 3])
    esps = np.interp(s, [0, .15, .4, .7, .85, 1], [12, 11, 9, 6, 4, 2.6])
    P, R = [], []
    for u in np.linspace(-1, 1, 71):
        p = linha.copy()
        p[:, 2] -= 15 * u * u * np.interp(s, [0, .3, .5], [1, .4, 0])           # a asa do sacro cai para os lados
        p[:, 0] = u * larg
        p -= nn * (6.5 * u * u * np.interp(s, [0, .6, 1], [1, .8, .1]))[:, None]    # côncavo na frente
        P.append(p)
        R.append(esps * (1 - .30 * abs(u) ** 2))
    return np.concatenate(P), np.concatenate(R)


_ASA, _SACRO = _asa(), _sacro()
EIXO_ENCAIXE = np.array([.80, -.36, -.48]) / np.linalg.norm([.80, -.36, -.48])
R_CABECA = 23.0


def bacia(P):
    q = esp(P)
    h = J["quadril"]
    asa = nuvem(q, *_ASA)
    # encaixe do fêmur: taça de borda viva, aberta para fora, para a frente e para baixo
    taca = el(q, h - EIXO_ENCAIXE * 2.5, (30.5, 30.5, 30.5))
    lado = (q - v3(h)) @ v3(EIXO_ENCAIXE)
    taca = smax(taca, lado - 4.5, 3)
    d = smin(asa, taca, 13)
    # ísquio e tuberosidade
    d = smin(d, haste(q, [(96, 20, 852, 14, 13), (82, 33, 822, 12.5, 10.5), (73, 38, 794, 13.5, 12), (67, 32, 775, 14.5, 12.5)], ref=(0, 1, 0)), 12)
    d = smin(d, tubo(q, [(88, 30, 850, 8), (80, 45, 843, 5), (73, 53, 838, 2.6)]), 9)                              # espinha isquiática
    # ramo de cima do púbis, corpo e ramo de baixo
    d = smin(d, haste(q, [(92, -10, 866, 11, 10), (66, -31, 862, 8.2, 7.5), (40, -44, 851, 7.8, 7), (20, -47, 842, 9.5, 7.5)], ref=(0, 0, 1)), 11)
    d = smin(d, tubo(q, [(27, -48, 853, 4.2), (24, -49, 852, 3.4)]), 6)                            # tubérculo
    d = smin(d, el(q, (12, -44, 831), (9.5, 8.5, 20)), 9)
    d = smin(d, haste(q, [(13, -40, 816, 7, 5), (31, -21, 793, 6.6, 5), (50, 6, 775, 8.5, 7), (64, 25, 770, 11, 10)], ref=(.6, 0, .8)), 8)
    # articulação de trás com o sacro
    d = smin(d, haste(q, [(55, 30, 942, 20, 7), (50, 42, 932, 24, 9), (45, 57, 922, 17, 8)], ref=(0, 0, 1)), 10)
    # taça vazada
    d = cava(d, el(q, h, (R_CABECA + 1.6,) * 3), 1.6)
    d = cava(d, el(q, h + np.array([-9, -4, -15]), (20, 9, 13)), 4)                              # incisura da taça
    d = cava(d, el(q, (47, 58, 878), (26, 22, 17)), 8)                                        # incisura ciática
    # sínfise (cartilagem)
    d = smin(d, el(P, (0, -44, 831), (6, 7, 17)), 3)
    # sacro
    sc = nuvem(P, *_SACRO, k=6)
    sc = smin(sc, el(P, (0, -9, 981), (25, 18, 11), eixos((0, -.50, .86))), 7)
    sc = smin(sc, haste(P, [(0, 20, 982, 9, 3.4), (0, 35, 960, 9, 3.6), (0, 49, 933, 7.5, 3.4), (0, 55, 908, 5, 3)], ref=(0, 1, .4)), 7)
    for i, (y, z) in enumerate(((36, 972), (47, 947), (55, 924), (56, 905))):
        sc = smin(sc, el(P, (0, y, z), (4.4, 8 - i, 8 - i)), 6)                              # crista mediana
    for i, (y, z, x) in enumerate(((17, 955, 22), (32, 934, 19.5), (40, 914, 16.5), (42, 896, 13))):
        n = [np.array([0, .75, .66]), np.array([0, .86, .5]), np.array([0, .96, .27]), np.array([0, 1, .05])][i]
        for sy in (11, -11):
            sc = cava(sc, el(q, np.array([x, y, z]) + n * sy, (4.6 - .5 * i, 7.5, 4.0 - .4 * i), eixos(n)[[0, 2, 1]]), 2.5)
    sc = smin(sc, haste(q, [(16, 23, 988, 7, 4), (19, 26, 999, 5, 3.4)], ref=(1, 0, 0)), 5)       # facetas de cima
    d = smin(d, sc, 4)
    return d


def bacia_alta(P):
    d = bacia(P)
    q = esp(P)
    d = d + .35 * gauss(np.abs(P[:, 0]) - 7.0, .9) * (np.abs(P[:, 2] - 831) < 26) * (P[:, 1] < -25)
    # linhas glúteas e estrias da crista
    cr = liso(945, 965, P[:, 2])
    d = d + cr * .28 * np.sin(q[:, 1] * 1.1 + q[:, 0] * .6)
    return poro(P, d, 1.0, [((60, 32, 772), 30), ((-60, 32, 772), 30)])


# ==========================================================================
# Coluna
# ==========================================================================
_EIXO_COL = curva([(0, 8, 972), (0, -10, 996), (0, -14, 1028), (0, -11, 1060), (0, 1, 1092), (0, 16, 1130), (0, 33, 1168), (0, 47, 1204), (0, 55, 1245), (0, 55, 1286), (0, 46, 1326), (0, 34, 1366)], .5)
VERT = [("L5", 996, 1028, "l"), ("L4", 1028, 1060, "l"), ("L3", 1060, 1092, "l"), ("L2", 1092, 1130, "l"), ("L1", 1130, 1168, "l"),
        ("T12", 1168, 1204, "m"), ("T11", 1204, 1232, "t"), ("T10", 1232, 1259, "t"), ("T9", 1259, 1286, "t")]
COL = {"Spine": VERT[0:3], "Spine1": VERT[3:6], "Spine2": VERT[6:9]}


def _no_eixo(z):
    i = int(np.argmin(np.abs(_EIXO_COL[:, 2] - z)))
    t = _EIXO_COL[min(i + 6, len(_EIXO_COL) - 1)] - _EIXO_COL[max(i - 6, 0)]
    return _EIXO_COL[i], t / np.linalg.norm(t)


def _vertebra(P, z0, z1, tipo, i, fina=True):
    c, t = _no_eixo((z0 + z1) / 2)
    R = eixos(t).astype(np.float32)                # x lado, y trás, z eixo
    q = (P - v3(c)) @ R.T
    s = q.copy()
    s[:, 0] = np.abs(s[:, 0])
    H = (z1 - z0) / 2 / t[2]
    k = np.interp((z0 + z1) / 2, [1010, 1090, 1150, 1220, 1275], [1.0, .96, .90, .80, .74])
    W, D = 25.0 * k, 17.5 * k
    x, y, z = s[:, 0], s[:, 1], s[:, 2]
    # corpo: carretel com lábio; o disco (cartilagem) fecha até a vizinha
    zz = np.clip(z / (H - 2.6), -1.25, 1.25)
    cint = .78 + .22 * np.clip(np.abs(zz), 0, 1.05) ** 3
    rr = np.sqrt((x / W) ** 2 + ((y - 1) / D) ** 2)
    d = smax((rr - cint) * D, np.abs(z) - (H - 2.4), 1.6)
    disco = smax((rr - .87) * D, np.abs(z) - (H + 1.7), 1.0)
    d = smin(d, disco, .8)
    # pedículos, lâmina, processos
    d = smin(d, haste(s, [(13 * k, 10 * k, 4, 6.5 * k, 4.4 * k), (15 * k, 25 * k, 3, 7.5 * k, 4.2 * k)], ref=(0, 0, 1)), 4)
    d = smin(d, haste(s, [(15 * k, 25 * k, 3, 8.5 * k, 3.6), (8 * k, 32 * k, 0, 10 * k, 3.2), (0, 37 * k, -2, 10 * k, 3.2)], ref=(0, 0, 1)), 4)
    fc = 17 * k if tipo == "l" else 12 * k
    d = smin(d, haste(s, [(fc, 25 * k, 5, 4.6, 5.2), (fc - 1, 26 * k, H + 2.5, 3.2, 4.4)], ref=(0, 1, 0)), 3)
    d = smin(d, haste(s, [(fc - 3, 29 * k, -4, 4.2, 5.0), (fc - 3, 29.5 * k, -H - 3, 3.0, 4.2)], ref=(0, 1, 0)), 3)
    j = [.6, -1.0, .4, 1.1, -.7, .3, -.9, 1.0, -.4][i]
    if tipo == "l":
        d = smin(d, haste(s, [(17 * k, 22 * k, 3, 5.4, 3.6), (26 * k, 25.5 * k, 3.5, 6.0, 3.8), (33 * k, 28 * k, 4 + j * .6, 7.2, 4.6)], ref=(0, 0, 1), quina=2.6), 5)
        d = smin(d, haste(s, [(j * .3, 36 * k, -2, 10 * k, 3.4), (j * .7, 48 * k, -4, 10.5 * k, 2.6), (j, 59 * k, -6, 11 * k, 3.6)], ref=(0, 0, 1), quina=2.6), 5)
    elif tipo == "m":
        d = smin(d, haste(s, [(15 * k, 23 * k, 3, 5.4, 4.0), (24 * k, 30 * k, 4, 6.2, 4.8)], ref=(0, 0, 1), quina=2.6), 5)
        d = smin(d, haste(s, [(j * .3, 36 * k, -2, 9 * k, 3.4), (j, 58 * k, -9, 8.5 * k, 3.2)], ref=(0, 0, 1), quina=2.6), 5)
    else:
        d = smin(d, haste(s, [(14 * k, 24 * k, 4, 5.4, 4.2), (25 * k, 35 * k, 7, 5.4, 4.6), (30 * k, 39 * k, 7.5 + j * .6, 6.6, 5.4)], ref=(0, 0, 1), quina=2.6), 5)
        d = smin(d, haste(s, [(j * .3, 35 * k, -2, 7.5 * k, 3.6), (j * .7, 48 * k, -13, 6 * k, 2.8), (j, 59 * k, -24, 5 * k, 3.2)], ref=(0, .3, 1)), 5)
    return d


def coluna(nome):
    vs = COL[nome]

    def f(P):
        d = np.full(len(P), 60.0, np.float32)
        for v in vs:
            i = VERT.index(v)
            m = (P[:, 2] > v[1] - 42) & (P[:, 2] < v[2] + 22)
            if m.any():
                d[m] = smin(d[m], _vertebra(P[m], v[1], v[2], v[3], i), 1.2)
        if nome == "Spine2":                          # toco de T6 a T8: some sob a capa
            m = P[:, 2] > 1270
            if m.any():
                e = _EIXO_COL[(_EIXO_COL[:, 2] > 1280) & (_EIXO_COL[:, 2] < 1352)][::6]
                q = P[m]
                pts = np.concatenate([e + [dx, dy, 0] for dx in (-6, 0, 6) for dy in (-3, 5)])
                g = nuvem(q, pts, np.full(len(pts), 9.5 + 0 * pts[:, 0]))
                g = smin(g, nuvem(q, e + [0, 20, 0], np.full(len(e), 6.0)), 9)
                d[m] = smin(d[m], g, 2)
        # a emenda de baixo gira na junta: arredonda o último disco em volta dela
        return d
    return f


# ==========================================================================
# Costelas (6 a 12), cartilagem e ponta do esterno
# ==========================================================================
_PLANTA = {  # n: (z da cabeça, meia largura, [frente (x, y, z)], solta?)
    6: (1345, 118, (74, -92, 1206)), 7: (1322, 126, (72, -94, 1160)), 8: (1297, 131.5, (90, -80, 1121)),
    9: (1271, 131.5, (104, -62, 1084)), 10: (1244, 127, (115, -36, 1056)),
    11: (1216, 119, (117, 2, 1068)), 12: (1190, 100, (92, 47, 1108)),
}


def caminho_costela(n):
    z0, W, fr = _PLANTA[n]
    c, _ = _no_eixo(z0)
    yb = c[1]
    fz = z0 - fr[2]
    if n == 12:
        return [(15, yb + 10, z0), (38, yb + 24, z0 - 6), (66, yb + 20, z0 - 38), fr]
    p = [(14, yb + 6, z0 + 1), (32, yb + 22, z0), (60, 74 - max(0, n - 9) * 2, z0 - .10 * fz), (99, 53, z0 - .32 * fz), (W - 5, 22, z0 - .52 * fz)]
    if n == 11:
        return p[:4] + [(W, 24, z0 - .72 * fz), fr]
    m = (W, -18, z0 - .74 * fz)
    ant = ((fr[0] + W) / 2 + 9, (fr[1] - 18) / 2 - 7, z0 - .92 * fz)
    return p + [m, ant, fr]


CART = {6: [(74, -92, 1206), (50, -106, 1194), (16, -109, 1200)], 7: [(72, -94, 1160), (50, -106, 1158), (30, -110, 1172), (14, -109, 1187)],
        8: [(90, -80, 1121), (74, -95, 1130), (56, -104, 1152)], 9: [(104, -62, 1084), (93, -79, 1096), (82, -90, 1121)],
        10: [(115, -36, 1056), (110, -51, 1050), (103, -65, 1060), (96, -76, 1085)]}


def secao_costela(n, s):
    """meia altura, meia espessura ao longo (s 0 na coluna, 1 na frente)."""
    a = np.interp(s, [0, .08, .2, .6, 1], [4.6, 4.4, 5.8, 6.0, 6.6]) * (.86 if n >= 11 else 1)
    b = np.interp(s, [0, .08, .2, .6, 1], [4.0, 3.8, 3.5, 3.1, 3.4])
    if n >= 11:
        a = a * np.interp(s, [0, .8, 1], [1, .9, .55])
    return a, b


def costelas(P):
    q = esp(P)
    d = np.full(len(P), 60.0, np.float32)
    for n in _PLANTA:
        c = curva(caminho_costela(n), 2.0)
        s = np.linspace(0, 1, len(c))
        a, b = secao_costela(n, s)
        m = (q[:, 2] < c[:, 2].max() + 14) & (q[:, 2] > c[:, 2].min() - 14)
        if not m.any():
            continue
        g = haste(q[m], np.c_[c, a, b][::4], ref=(0, 0, 1), quina=2.5)
        if n in CART:
            cc = np.array(CART[n], float)
            g = smin(g, haste(q[m], np.c_[cc, np.linspace(5.6, 4.6, len(cc)), np.full(len(cc), 3.6)], ref=(0, 0, 1)), 1.5)
        d[m] = smin(d[m], g, 2.5)
    est = haste(P, [(0, -108, 1262, 15.5, 5.0), (0, -110, 1225, 18, 5.4), (0, -110, 1198, 14, 5.2), (0, -109, 1186, 7, 4.0), (0, -106, 1168, 4.2, 2.8)], ref=(1, 0, 0), quina=2.4)
    return smin(d, est, 5)


# ==========================================================================
# Pescoço
# ==========================================================================
def pescoco(P):
    e = curva([(0, 2, 1366), (0, -10, 1396), (0, -24, 1440), (0, -32, 1484)], 1.0)
    d = np.full(len(P), 60.0, np.float32)
    q = esp(P)
    for i, z in enumerate((1379, 1406, 1433, 1460)):
        k = int(np.argmin(np.abs(e[:, 2] - z)))
        c = e[k]
        d = smin(d, el(q, c, (11.5, 10, 11)), 3)
        d = smin(d, haste(q, [(9, c[1] + 4, z + 2, 6, 4), (19, c[1] + 13, z, 7, 5), (8, c[1] + 24, z - 2, 6.5, 3.6), (0, c[1] + 28, z - 3, 6, 3.6)], ref=(0, 0, 1)), 4)
        d = smin(d, haste(P, [(0, c[1] + 26, z - 3, 5, 3.5), (0, c[1] + 40, z - 8, 4, 3)], ref=(0, 0, 1)), 4)
    d = smin(d, tubo(P, np.c_[e[::12], np.full(len(e[::12]), 10.5)]), 6)
    d = smin(d, el(q, (13, -32, 1482), (9, 12, 8)), 8)
    # topo em calota centrada na junta da cabeça: o crânio gira sobre ela sem abrir vão
    r = np.linalg.norm(P - v3(J["Head"]), axis=1)
    return smax(d, r - 63.0, 2)


# ==========================================================================
# Perna e pé
# ==========================================================================
def femur(P):
    h, k = J["quadril"], J["joelho"]
    d = el(P, h, (R_CABECA,) * 3)
    # colo a ~125 graus da haste, com sela visível entre a cabeça e o trocanter
    colo = haste(P, [(*h, 14, 13), (*(h + [19, 2, -13]), 11.5, 10.5), (*(h + [36, 4, -27]), 16, 13)], ref=(0, 0, 1))
    d = smin(d, colo, 6)
    # haste: arco de 10 para a frente
    a, b = np.array([150.0, 8.0, 826.0]), np.array([143.0, -24.0, 512.0])
    pts = []
    for s in np.linspace(0, 1, 9):
        p = a + (b - a) * s
        p[1] -= 10 * math.sin(math.pi * s)
        r = np.interp(s, [0, .12, .35, .7, .88, 1], [17.5, 16.6, 16, 16, 19, 24])
        pts.append((*p, r * (1.0 if s < .8 else 1.0), r * (.97 if s < .8 else .86)))
    linha = lambda ang, s: 1 + .13 * gauss(np.abs(np.abs(ang) - math.pi / 2 * 0) - math.pi, .30) * liso(.05, .2, s) * liso(.95, .75, s)  # noqa: E731
    pts2 = [(x, y, z, b_, a_) for x, y, z, a_, b_ in pts]             # normal = trás/frente
    fz = haste(P, pts2, ref=(0, -1, 0), forma=linha)
    d = smin(d, fz, 8)
    d = smin(d, el(P, (157, 13, 840), (15.5, 20, 24), eixos((-.12, .1, 1))), 12)      # grande trocânter: ombro largo e redondo,
    d = smin(d, el(P, (159, 17, 853), (11, 14, 11)), 8)                             # na altura do meio da cabeça
    d = smin(d, el(P, (133, 24, 806), (8, 8, 12)), 9)                              # pequeno trocânter
    d = smin(d, tubo(P, [(134, 24, 812, 5), (149, 27, 842, 5.5)]), 7)                # crista entre os dois
    # joelho: dois côndilos, epicôndilos, tróclea
    d = smin(d, haste(P, [(k[0] - 24, k[1] + 1, k[2] + 26, 15, 13), (k[0] + 24, k[1] + 1, k[2] + 26, 15, 13)], ref=(0, 0, 1)), 14)
    for s, w in ((-1, 14.0), (1, 14.5)):
        c = k + [s * 21.5, 0, 0]
        d = smin(d, el(P, c + [0, 5, 0], (w, 24.0, 21.0)), 6)
        d = smin(d, el(P, k + [s * 17, -14, 8], (13, 19 + (s > 0) * 1.5, 19)), 7)
        d = smin(d, el(P, k + [s * 36, 2, 9], (6.0, 10, 11)), 8)
    # vão entre os côndilos, por baixo e por trás, e sulco da patela
    d = cava(d, el(P, k + [0, 22, -10], (9.0, 26, 20)), 5)
    d = cava(d, cap(P, k + [0, -45, -2], k + [0, -42, 34], 13.0), 6)
    # as pontas de baixo ficam no círculo centrado na junta
    cil = np.hypot(P[:, 1] - k[1], P[:, 2] - k[2])
    return smax(d, cil - 21.6 - 22 * liso(-9, 16, P[:, 2] - k[2]) - 500 * liso(12, 60, P[:, 2] - k[2]), 2)


def patela(P):
    k = J["joelho"]
    c = k + [0, -39.5, 8]
    d = el(P, c, (20.5, 9.0, 21.5))
    d = smax(d, -(P[:, 1] - (c[1] - 9.5)), 3)
    d = smin(d, el(P, c + [0, 1.5, -15], (8, 6, 12)), 8)
    return cava(d, el(P, k + [0, 0, 8], (60, 31.8, 31.8)), 1.5)


RECUO_PATELA = 10.0                                                 # mm


def patela_solta(P):
    """Patela da cheia (ilha à parte, presa à canela). Encostada no fêmur em T-pose, ela se afastava até 13,6 mm com o
    joelho dobrado; recuada, encosta na pose parada e o vão fica em até 4,2 mm no run-loop. A leve usa `patela`, fundida à tíbia."""
    return patela(P - v3((0, RECUO_PATELA, 0)))


def canela(P):
    k, t = J["joelho"], J["tornozelo"]
    # platô: apoia nos dois côndilos
    d = haste(P, [(k[0] - 20, k[1] + 5, k[2] - 31, 11.5, 22), (k[0] + 20, k[1] + 5, k[2] - 31, 11.5, 21)], ref=(0, 0, 1), quina=2.6)
    top = np.array([k[0], k[1] + 3, k[2] - 36])
    fim = np.array([t[0] - 1, t[1] + 1, t[2] + 30])
    pts = []
    for s in np.linspace(0, 1, 9):
        p = top + (fim - top) * s
        p[0] += -3.5 * math.sin(2 * math.pi * s)
        p[1] -= 3.0 * math.sin(math.pi * s)
        r = np.interp(s, [0, .10, .22, .45, .75, .92, 1], [25, 21, 17.5, 16, 13.8, 16, 19])
        pts.append((*p, r, r * np.interp(s, [0, .2, .8, 1], [.98, .92, .92, 1.05])))

    def tri(ang, s):                                                 # crista viva na frente, face lisa por dentro
        f = 1 + .20 * gauss(ang, .42) - .10 * gauss(ang + .95, .5) - .13 * gauss(ang - .95, .5) + .06 * gauss(np.abs(ang) - 2.25, .45)
        w = liso(.03, .16, s) * liso(1.0, .78, s)
        return 1 + (f - 1) * w
    d = smin(d, haste(P, pts, ref=(0, -1, 0), forma=tri), 10)
    d = smin(d, el(P, k + [2, -23, -52], (9, 7, 14)), 9)                            # tuberosidade
    d = smin(d, el(P, k + [0, 6, -21], (5, 9, 6)), 5)                               # espinhas do platô
    # tornozelo: teto e maléolo de dentro
    d = smin(d, el(P, t + [-2, 0, 27], (22, 18, 14)), 8)
    d = smin(d, haste(P, [(*(t + [-20, -2, 24]), 12, 7.5), (*(t + [-22, -3, 6]), 9, 5.6), (*(t + [-21.5, -2, -5]), 5.5, 4.2)], ref=(0, 1, 0)), 7)
    # fíbula: fina, por fora e um pouco atrás; encosta em cima e embaixo
    fb = [(k[0] + 34, k[1] + 24, k[2] - 42, 8.5), (k[0] + 35, k[1] + 25, k[2] - 60, 6.0), (k[0] + 37, k[1] + 24, k[2] - 140, 6.2),
          (t[0] + 26, t[1] + 17, t[2] + 120, 6.2), (t[0] + 24.5, t[1] + 9, t[2] + 45, 6.6), (t[0] + 24.0, t[1] + 6, t[2] + 10, 8.4), (t[0] + 22.8, t[1] + 7, t[2] - 12, 5.4)]
    fi = smin(tubo(P, fb, 2.0), el(P, (k[0] + 34, k[1] + 24, k[2] - 40), (9.5, 11, 11)), 5)
    d = smin(d, fi, 3.0)
    # assento dos côndilos e da roldana do tálus
    for s in (-1, 1):
        d = cava(d, el(P, k + [s * 21.5, 0, 0], (24, 20.8, 20.8)), 1.5)
    d = cava(d, np.maximum(np.hypot(P[:, 1] - t[1], P[:, 2] - t[2]) - 18.8, np.abs(P[:, 0] - t[0]) - 16.9), 1.5)
    return d


_MT = [  # base, cabeça do metatarso, raio da haste, raio da cabeça (dedo 1 a 5)
    ((160, -72, 36), (146.5, -148, 13.5), 7.2, 11.2), ((169, -76, 39), (163, -154, 11.5), 4.4, 7.6),
    ((178, -73, 36), (177.5, -149, 10.5), 4.2, 7.2), ((188, -66, 30), (191, -140, 9.8), 4.2, 7.0),
    ((198, -57, 22), (204, -128, 9.2), 4.6, 7.0)]
_DEDO_PE = [  # articulações depois da cabeça do metatarso, raios
    ([(146, -176, 11.5), (148, -193, 9.0)], (8.2, 7.4)), ([(164.5, -176, 13.5), (165.5, -190, 7.0)], (4.6, 4.6)),
    ([(180, -170, 12.5), (181, -183, 6.5)], (4.4, 4.4)), ([(194.5, -160, 11.5), (196, -172, 6.2)], (4.3, 4.2)),
    ([(208, -146, 10.5), (210, -157, 6.0)], (4.2, 4.2))]


def pe(P):
    t = J["tornozelo"]
    # calcanhar: sai para trás
    d = haste(P, [(178, 30, 27, 21, 14.5), (180, 8, 29, 18, 14), (186, -20, 28, 13, 12), (190, -34, 27, 11, 11)], ref=(0, 0, 1), quina=2.4)
    d = smin(d, el(P, (177, 32, 20), (15, 15, 19)), 8)
    d = smin(d, el(P, (166, -6, 40), (9, 13, 6)), 7)                               # sustentáculo
    # tálus: roldana centrada na junta
    rol = np.hypot(P[:, 1] - t[1], P[:, 2] - t[2]) - 19.5 + .9 * gauss(P[:, 0] - t[0], 7)
    rol = smax(rol, np.abs(P[:, 0] - t[0]) - 16.8 - .10 * np.minimum(P[:, 2] - t[2], 0), 6)
    rol = smax(rol, (t[2] - 14) - P[:, 2], 5)
    d = smin(d, smin(rol, el(P, t + [0, 3, -14], (17, 22, 14)), 6), 4)
    d = smin(d, haste(P, [(172, -22, 56, 13, 13), (166, -42, 48, 13.5, 13)], ref=(0, 0, 1)), 8)
    # navicular, cuneiformes, cuboide
    d = smin(d, haste(P, [(150, -48, 43, 11, 7), (166, -53, 50, 13, 7), (180, -48, 44, 10, 7)], ref=(0, 0, 1)), 3)
    d = smin(d, haste(P, [(158, -66, 39, 13.5, 9), (170, -69, 44, 10, 8.5), (181, -66, 39, 10, 8.5)], ref=(0, 0, 1)), 3)
    d = smin(d, haste(P, [(192, -40, 27, 11.5, 11), (195, -55, 25, 10, 10)], ref=(0, 0, 1)), 3)
    for a, b, r, rc in _MT:
        d = smin(d, metatarso(P, a, b, r, rc), 1.2)
    return smax(d, .3 - P[:, 2], 1.5)


def metatarso(P, a, b, r, rc):
    a, b = np.array(a, float), np.array(b, float)
    m = (a + b) / 2 + [0, 0, 3.0]
    d = haste(P, [(*a, r * 1.55, r * 1.35), (*(a * .72 + b * .28 + [0, 0, 2]), r * 1.05, r * .95), (*m, r * .95, r * .85), (*(b * .84 + a * .16 + [0, 0, 1]), r * 1.1, r * 1.0), (*b, r * 1.3, r * 1.2)], ref=(0, 0, 1))
    return smin(d, el(P, b, (rc * .92, rc, rc)), 4)


def dedos_pe(P):
    d = np.full(len(P), 60.0, np.float32)
    for (a, b, r, rc), (js, rs) in zip(_MT, _DEDO_PE):
        g = falange(P, b, js[0], rc - 1.6, rs[0] * 1.35, rs[0] * .80, rs[0])
        g = smin(g, falange(P, js[0], js[1], rs[0] - 1.2, rs[1] * 1.15, rs[1] * .8, rs[1] * .85, ponta=True), .8)
        # miolo dentro da cabeça do metatarso: o rig dobra os dedos numa junta 17 mm acima delas,
        # então a base desliza ~7 mm a 25 graus; o miolo fecha o vão e em repouso não aparece
        u = (js[0] - np.array(b, float))
        u /= np.linalg.norm(u)
        g = smin(g, cap(P, np.array(b, float) - u * rc * .15, np.array(b, float) + u * (rc + 3), rc * .74), 1.0)
        d = np.minimum(d, g)
    return smax(d, .3 - P[:, 2], 1.0)


# ==========================================================================
# Braço e mão (T-pose, palma para baixo: z+ = dorso, -y = polegar)
# ==========================================================================
def falange(P, a, b, sai, rb, rc, rh, ponta=False, chata=.86):
    """Falange da junta a até a junta b: base larga que abraça a bola de a (a `sai` mm da junta),
    cintura fina e cabeça em bola centrada em b."""
    a, b = np.array(a, float), np.array(b, float)
    u = (b - a) / np.linalg.norm(b - a)
    L = np.linalg.norm(b - a)
    p0 = a + u * (sai + min(rb * .5, (L - sai) * .22))
    L1 = (b - p0) @ u
    arco = np.array([0, 0, 1.0]) - u * u[2]
    pts = [(*p0, rb * .92, rb)]
    for s, k in ((.32, .82), (.55, .70), (.80, .82)):
        p = p0 + u * (L1 * s) + arco * (.03 * L * math.sin(math.pi * s))
        r = rc / .70 * k
        pts.append((*p, r * chata, r))
    fim = b - u * (rh * (.35 if not ponta else .8))
    pts.append((*fim, rh * .86, rh))
    d = haste(P, pts, ref=(0, 0, 1), passo=.8)
    d = smin(d, el(P, b if not ponta else fim, (rh * .95, rh, rh * .92), eixos((0, 0, 1), u)[[0, 1, 2]]), 1.5)
    t = (P - v3(a)) @ v3(u)
    return cava(smax(d, sai - t, 1.0), el(P, a, (sai + .2,) * 3), .8)


R_DEDO = {"Index": (7.4, 5.6, 4.8), "Middle": (7.6, 5.8, 5.0), "Ring": (7.2, 5.5, 4.7), "Pinky": (6.4, 4.8, 4.2), "Thumb": (7.4, 6.6, 5.4)}


def umero(P, fossas=True):
    o, c = J["ombro"], J["cotovelo"]
    d = smin(el(P, o, (21.5,) * 3), el(P, o + [6, -4, 13], (13, 13, 9)), 9)
    pts = [(*(o + [14, 0, 0]), 17, 17), (*(o + [45, 0, 0]), 14, 14), (*(o + [95, 0, 1]), 12.6, 13), (*(o + [150, -1, 0]), 12.2, 12.6), (*(c + [-44, -1, 0]), 11.5, 16), (*(c + [-22, 0, 0]), 9.5, 24)]
    d = smin(d, haste(P, pts, ref=(0, 1, 0)), 8)
    d = smin(d, el(P, (o[0] + 85, o[1] - 6, o[2] + 7), (30, 8, 8)), 10)                # V do deltoide
    d = smin(d, el(P, c + [-13, 3, -25], (12, 8, 8)), 8)                                # epicôndilo de dentro (sai mais)
    d = smin(d, el(P, c + [-12, 2, 24], (11, 7, 7)), 8)
    # roldana e capítulo: cilindro no eixo do cotovelo
    d = smin(d, tubo(P, [(*(c + [0, 0, -21]), 13.2), (*(c + [0, 0, -9]), 10.2), (*(c + [0, 0, 1]), 11.6), (*(c + [0, 0, 6]), 11.0), (*(c + [0, 0, 16]), 11.8)]), 5)
    if not fossas:                                          # a baixa fica cheia; as fossas vêm do bake
        return smin(d, el(P, c + [-15, 0, 0], (15, 11.5, 21)), 6)
    d = cava(d, el(P, c + [-20, 12, -7], (12, 9, 10)), 4)                               # fossa do olécrano
    d = cava(d, el(P, c + [-18, -13, -5], (9, 7, 11)), 4)
    return d


def antebraco(P):
    c, w = J["cotovelo"], J["punho"]
    # ulna: gancho que abraça a roldana, ponta por trás
    aro = [(*(c + [16.5 * math.cos(a), 16.5 * math.sin(a), -8]), r, h) for a, r, h in
           ((math.radians(-62), 4.6, 8), (math.radians(-30), 7, 10), (math.radians(10), 8, 11), (math.radians(55), 7.4, 11), (math.radians(98), 7.0, 11), (math.radians(125), 5.0, 9))]
    d = haste(P, aro, ref=(0, 0, 1), quina=2.3)
    d = haste(P, [(x, y, z, h, r) for x, y, z, r, h in aro], ref=(0, 0, 1), quina=2.3)
    d = smin(d, el(P, c + [-7, 18, -8], (11, 7.5, 11)), 6)                             # olécrano: capuz redondo atrás da roldana
    d = smin(d, el(P, c + [13, -13, -9], (6.5, 6, 9)), 5)                              # coronoide, na frente
    ul = [(*(c + [20, 7, -8]), 12, 9.5), (*(c + [44, 9, -9]), 9.6, 8.4), (*(c + [90, 12, -7]), 7.9, 7.5), (*(c + [140, 13.5, -4]), 7.4, 7.2), (*(c + [185, 14, -2]), 6.8, 6.6), (*(w + [-22, 15, 0]), 7.6, 7.4)]
    ang = lambda a, s: 1 + .14 * gauss(np.abs(a) - .6, .5) * liso(1, .6, s)  # noqa: E731
    d = smin(d, haste(P, ul, ref=(0, 1, 0), forma=ang), 6)
    d = smin(d, el(P, w + [-17, 15.5, 0], (9, 8.4, 8.4)), 5)
    d = smin(d, el(P, w + [-9, 19.5, 2], (6, 3.6, 3.6)), 3)                              # estiloide
    # rádio: cabeça em disco no capítulo, tuberosidade, ponta larga no punho
    ra = smax(np.hypot(P[:, 1] - c[1], P[:, 2] - (c[2] + 13.5)) - 12.2, np.abs(P[:, 0] - (c[0] + 16.2)) - 5.6, 4)
    rd = [(*(c + [16, 0, 13.5]), 8, 8), (*(c + [36, -1, 13]), 6.8, 6.8), (*(c + [70, -9, 9]), 7.6, 7.2), (*(c + [115, -13.5, 5]), 7.9, 7.4), (*(c + [165, -14.5, 3]), 7.8, 7.4), (*(w + [-38, -14, 2]), 10, 8.6), (*(w + [-18, -10, 0]), 16, 10.5)]
    ra = smin(ra, haste(P, rd, ref=(0, 1, 0)), 4)
    ra = smin(ra, el(P, c + [44, 4, 10], (12, 5, 6)), 5)
    ra = smin(ra, tubo(P, [(*(w + [-16, -24, 1]), 6), (*(w + [-6, -27, 1]), 3.6)]), 5)
    d = smin(d, ra, 1.5)
    # assentos: roldana do úmero e carpo
    d = cava(d, tubo(P, [(*(c + [0, 0, -21]), 11.6), (*(c + [0, 0, -9]), 9.4), (*(c + [0, 0, 1]), 10.4), (*(c + [0, 0, 6]), 9.8), (*(c + [0, 0, 26]), 10.4)]), 1.2)
    return cava(d, el(P, w, (12.3, 24.5, 13.0)), 1.5)


def mao(P):
    w = J["punho"]
    # punho: um bloco com relevo; a fileira de trás é uma calota centrada na junta
    d = el(P, w + [2, -1, 0], (14.8, 21.5, 12.5))
    d = smin(d, haste(P, [(645, -38, 1297, 9, 10), (647, -22, 1301, 9.5, 10.5), (647, -6, 1301, 9.5, 10.5), (644, 7, 1297, 8.5, 9.5)], ref=(0, 0, 1)), 5)
    for c, r in (((652, -36, 1298), 8), ((655, -26, 1302), 8), ((656, -12, 1302), 8.5), ((652, 3, 1298), 8), ((636, 9, 1292), 6), ((640, -24, 1303), 8), ((640, -8, 1303), 8)):
        d = smin(d, el(P, c, (r + .6,) * 3), 1.0)
    bases = {"Index": (661, -33, 1300), "Middle": (663, -22, 1302.5), "Ring": (661, -10, 1301.5), "Pinky": (657, 1.5, 1297)}
    for n, b in bases.items():
        a, j = np.array(b, float), J[n][0]
        rh = R_DEDO[n][0]
        v = j - a
        pts = [(*a, 7.6, 6.4), (*(a + v * .22 + [0, 0, 1.6]), 5.0, 4.6), (*(a + v * .5 + [0, 0, 2.4]), 4.5, 4.1), (*(a + v * .8 + [0, 0, 1.2]), 5.2, 4.7), (*(j - v / np.linalg.norm(v) * rh * .4), rh * .92, rh * .84)]
        g = smin(haste(P, pts, ref=(0, 0, 1)), el(P, j, (rh * .96, rh * .90, rh)), 2)
        d = smin(d, g, 1.2)
    # assento do polegar
    return cava(d, el(P, J["Thumb"][0], (7.8,) * 3), 1)


def dedo(nome, i):
    js = J[nome]
    r = R_DEDO[nome]
    r = r + (3.9,)                                               # a última é a ponta
    if nome == "Thumb":
        r = (7.6,) + r[:2] + (5.4,)
    rj, rh = r[i], r[i + 1]                                      # bola em que assenta; cabeça
    ultimo = i == 2

    def f(P):
        if nome == "Thumb" and i == 0:
            d = falange(P, js[0], js[1], -6.0, 7.0, 5.0, rh)
            return smin(d, el(P, js[0], (7.6,) * 3), 2)
        return falange(P, js[i], js[i + 1], rj - 1.6, rj * 1.0, rh * .80, rh, ponta=ultimo)
    return f


def linha(P, voltas=14, comp=90.0):
    """Conserto: 14 voltas de linha em volta dos dois ossos do antebraço esquerdo, e a ponta solta."""
    c = J["cotovelo"]
    x0 = c[0] + 72
    t = np.linspace(0, voltas * 2 * math.pi, voltas * 40)
    rg = np.random.default_rng(4)
    des = np.interp(t, np.arange(voltas + 2) * 2 * math.pi, rg.normal(0, .5, voltas + 2))
    px = x0 + comp * t / t[-1] + des
    A, B = meio_antebraco(px)
    meio, eixo = (A + B) / 2, B - A
    vao = np.linalg.norm(eixo, axis=1)
    eixo /= vao[:, None]
    alto_ = np.stack([-eixo[:, 1], eixo[:, 0]], 1)
    e = 2.6
    co, si = np.cos(t), np.sin(t)
    u = (vao / 2 + 9.0) * np.sign(co) * np.abs(co) ** (2 / e)
    v = 9.6 * np.sign(si) * np.abs(si) ** (2 / e)
    yz = meio + eixo * u[:, None] + alto_ * v[:, None]
    pts = np.c_[px, yz]
    rabo = pts[-1] + np.array([[0, 0, 0], [3, 1.5, -3], [7, 2, -8], [8, 1, -12]])
    pts = np.vstack([pts, curva(rabo, .8)])
    return nuvem(P, pts, np.full(len(pts), 2.7), k=2)


def meio_antebraco(px):
    """Centros (y, z) do rádio e da ulna em cada x (iguais aos de antebraco())."""
    c = J["cotovelo"]
    s = px - c[0]
    f = lambda k, v: np.interp(s, k, v)  # noqa: E731
    ra = np.stack([c[1] + f([36, 70, 115, 165], [-1, -9, -13.5, -14.5]), c[2] + f([36, 70, 115, 165], [13, 9, 5, 3])], 1)
    ul = np.stack([c[1] + f([44, 90, 140, 185], [9, 12, 13.5, 14]), c[2] + f([44, 90, 140, 185], [-9, -7, -4, -2])], 1)
    return ra, ul


# ==========================================================================
# Tabela das ilhas: nome -> (campo liso, campo com relevo, caixa, osso, peça, espelha?)
# ==========================================================================
def _cx(*pts, m=30):
    p = np.array(pts, float)
    return p.min(0) - m, p.max(0) + m


def ilhas():
    P_ = "mixamorig:"
    h, k, t = J["quadril"], J["joelho"], J["tornozelo"]
    o, c, w = J["ombro"], J["cotovelo"], J["punho"]
    rel = lambda f, *pt: (lambda P: poro(P, f(P), 1.0, pt))  # noqa: E731
    I = {}
    kl = lambda f: (lambda P: f(P - v3(K.CENTRO)))  # noqa: E731
    I["cranio"] = (kl(lambda P: K.base(P, False)), kl(K.alto), (K.CENTRO + K.LO, K.CENTRO + K.HI), P_ + "Head", "cranio", False)
    I["pescoco"] = (pescoco, rel(pescoco), ((-34, -52, 1356), (34, 52, 1500)), P_ + "Neck", "pescoco", False)
    I["bacia"] = (bacia, bacia_alta, ((-146, -64, 752), (146, 88, 1012)), P_ + "Hips", "bacia", False)
    for n, (z0, z1) in {"Spine": (985, 1104), "Spine1": (1080, 1216), "Spine2": (1168, 1370)}.items():
        f = coluna(n)
        I["coluna_" + n] = (f, rel(f), ((-50, -44, z0), (50, 130, z1)), P_ + n, "coluna", False)
    I["costelas"] = (costelas, rel(costelas), ((-146, -124, 1032), (146, 92, 1362)), P_ + "Spine2", "costelas", False)
    I["femur"] = (femur, rel(femur, (k, 48), (h, 26)), ((74, -80, 452), (182, 46, 892)), P_ + "LeftUpLeg", "femures", True)
    I["patela"] = (patela_solta, rel(patela_solta), _cx(k + [0, RECUO_PATELA - 39, 6], m=28), P_ + "LeftLeg", "femures", True)
    I["canela"] = (canela, rel(canela, (k, 44), (t, 34)), ((98, -66, 46), (214, 36, 474)), P_ + "LeftLeg", "canelas", True)
    I["pe"] = (pe, rel(pe, ((178, 30, 24), 34)), ((130, -168, -4), (220, 54, 94)), P_ + "LeftFoot", "pes", True)
    I["dedos_pe"] = (dedos_pe, rel(dedos_pe), ((130, -210, -4), (220, -120, 36)), P_ + "LeftToeBase", "pes", True)
    I["umero"] = (lambda P: umero(P, False), rel(umero, (c, 38)), ((140, -44, 1262), (418, 18, 1336)), P_ + "LeftArm", "umeros", True)
    I["antebraco"] = (antebraco, rel(antebraco, (c, 30), (w, 34)), ((376, -52, 1272), (632, 18, 1330)), P_ + "LeftForeArm", "antebracos", True)
    I["mao"] = (mao, rel(mao, (w, 28)), ((610, -66, 1276), (742, 24, 1320)), P_ + "LeftHand", "maos", True)
    for n in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
        for i in range(3):
            f = dedo(n, i)
            I[f"dedo_{n}{i + 1}"] = (f, rel(f), _cx(J[n][i], J[n][i + 1], m=13), P_ + f"LeftHand{n}{i + 1}", "maos", True)
    I["linha"] = (linha, linha, ((440, -44, 1280), (590, 14, 1326)), P_ + "LeftForeArm", "linha_antebraco", False)
    return I
