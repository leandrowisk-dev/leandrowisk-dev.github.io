"""Modelo 3D da gralha-preta. Rodar: python3 personagens/gralha/modelo.py [so_modelo] [so_imagens]

Duas malhas sem ossos, `pousada` e `voando`, cada uma na sua origem, com uma textura de 64 x 64 pintada aqui.
Medidas em milímetros, frente = -Y, esquerda dela = +X. As imagens e os GIFs estão em `fotos.py`."""
import json
import math
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path[:0] = [str(RAIZ / "estudio"), str(RAIZ / "personagens"), str(RAIZ / "personagens" / "camponeses")]

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector, geometry  # noqa: E402

import blender_lib as bl  # noqa: E402

PX = 64
# zonas da textura em píxeis (x0, y0, x1, y1), a contar do canto de cima à esquerda; entre elas ficam 2 de margem
ZONA = dict(asa=(1, 1, 63, 32), corpo=(1, 34, 32, 51), fechada=(1, 53, 32, 63), cauda=(34, 34, 46, 56), cabeca=(48, 34, 63, 48), bico=(48, 50, 55, 56), perna=(57, 50, 63, 56))
ASA_MM = (40., -112., 463., 100.)                            # o que a zona `asa` cobre: x0, y0, x1, y1
CAUDA_MM = (0., 60., 77., 232.)


def liso(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- malha
class Malha:
    """Junta peças: vértices, UV (0 a 1 dentro da zona), marca de movimento, e as faces já viradas para fora."""

    def __init__(self):
        self.V, self.UV, self.m, self.F, self.grupo, self.parte = [], [], [], [], [], []

    def peca(self, parte, V, F, zona, st, marca, fora, grupo=None):
        """fora(centro do triângulo) -> sentido para onde a face deve olhar."""
        n, V = len(self.V), np.asarray(V, float)
        x0, y0, x1, y1 = ZONA[zona]
        for v, (s, t), k in zip(V, st, marca):
            self.V.append(v)
            self.UV.append(((x0 + s * (x1 - x0)) / PX, 1 - (y0 + t * (y1 - y0)) / PX))
            self.m.append(float(k))
        for f in F:
            a, b, c = V[list(f)]
            if np.cross(b - a, c - a) @ np.asarray(fora((a + b + c) / 3), float) < 0:
                f = (f[0], f[2], f[1])
            self.F.append(tuple(n + i for i in f))
            self.grupo.append(grupo or parte)
            self.parte.append(parte)

    def fechar(self):
        V, F = np.array(self.V), np.array(self.F)
        g = {n: i for i, n in enumerate(dict.fromkeys(self.grupo))}
        g = np.array([g[x] for x in self.grupo])
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        assert (np.linalg.norm(fn, axis=1) > 4).all(), "triângulo sem área"
        soma = {}
        ch = lambda i, k: (g[k], *np.round(V[i], 2))  # noqa: E731
        for k, f in enumerate(F):
            for i in f:
                soma[ch(i, k)] = soma.get(ch(i, k), 0) + fn[k]
        N = np.array([[soma[ch(i, k)] for i in f] for k, f in enumerate(F)])
        N /= np.linalg.norm(N, axis=2, keepdims=True)
        N[[k for k, g_ in enumerate(self.grupo) if g_.startswith("fechada")]] += [0, 0, .7]        # a asa fechada apanha a luz de cima por igual
        return dict(V=V, F=F, UV=np.array(self.UV), m=np.array(self.m), N=N / np.linalg.norm(N, axis=2, keepdims=True), parte=np.array(self.parte))


def anel(cima, baixo, w, lados, larga=.36):
    """Um anel pelo ponto de cima e o de baixo (y, z) e a meia largura. Devolve [(x, y, z, a)], a = -1..1: 0 em cima, positivo no lado +X, 1 em baixo."""
    c, b = np.array(cima, float), np.array(baixo, float)
    meio = {6: [(.33, 1., larga - .08), (.67, .86, larga + .36)], 5: [(.40, 1., larga + .04), (.80, .56, .97)], 4: [(.5, 1., .5)], 3: [(.67, 1., 1.)]}[lados]
    P = [(0., 0., 0.)] + [(a, x * w, t) for a, x, t in meio] + ([(1., 0., 1.)] if lados % 2 == 0 else []) + [(-a, -x * w, t) for a, x, t in meio[::-1]]
    return [(x, *(c + (b - c) * t), a) for a, x, t in P]


def ponte(A, B, i0, j0):
    """Triângulos entre dois anéis com números de lados quaisquer."""
    n, m = len(A), len(B)
    ta = [x[3] % 2 / 2 for x in A] + [1.]
    tb = [x[3] % 2 / 2 for x in B] + [1.]
    i = j = 0
    F = []
    while i < n or j < m:
        if j == m or (i < n and ta[i + 1] + 1e-6 < tb[j + 1]) or (i < n and abs(ta[i + 1] - tb[j + 1]) < 1e-5 and (ta[i] + ta[i + 1]) / 2 < .5):
            F.append((i0 + i % n, i0 + (i + 1) % n, j0 + j % m))
            i += 1
        else:
            F.append((i0 + i % n, j0 + (j + 1) % m, j0 + j % m))
            j += 1
    return F


def tubo(M, parte, aneis, zona, marcas, s0=0., s1=1., ponta=None, grupo="corpo", s=None):
    """aneis: lista de `anel`; ponta: (y, z) que fecha o fim. O eixo da textura (s) corre de um anel ao outro."""
    c = [np.mean([p[:3] for p in a], 0) for a in aneis] + ([np.array([0, *ponta])] if ponta else [])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    s = s0 + (s1 - s0) * d / d[-1] if s is None else s
    V, st, mk, F, ini = [], [], [], [], []
    for a, si, k in zip(aneis, s, marcas):
        ini.append(len(V))
        V += [p[:3] for p in a]
        st += [(si, abs(p[3])) for p in a]
        mk += [k] * len(a)
    for k in range(len(aneis) - 1):
        F += ponte(aneis[k], aneis[k + 1], ini[k], ini[k + 1])
    if ponta:
        V.append((0, *ponta))
        st.append((s[-1], .4))
        mk.append(marcas[-1])
        n = len(aneis[-1])
        F += [(ini[-1] + i, ini[-1] + (i + 1) % n, len(V) - 1) for i in range(n)]
    C = np.array(c)

    def fora(p):
        t = [np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1) for a, b in zip(C[:-1], C[1:])]
        q = [a + (b - a) * x for a, b, x in zip(C[:-1], C[1:], t)]
        return p - min(q, key=lambda z: np.linalg.norm(p - z))
    M.peca(parte, V, F, zona, st, mk, fora, grupo)


def tecer(borda, dentro):
    """Triangula um contorno (x, y) com pontos por dentro. Os vértices saem pela ordem dada."""
    P = [Vector(p[:2]) for p in borda + dentro]
    n = len(borda)
    _, _, F, orig, *_ = geometry.delaunay_2d_cdt(P, [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-4)
    assert all(len(o) == 1 for o in orig)
    return [tuple(orig[i][0] for i in f) for f in F]


# ---- a asa aberta, vista de cima (mm, lado esquerdo)
FRENTE = [(40, -66), (108, -92), (190, -110), (292, -104)]   # bordo da frente, do ombro à mão
PONTAS = [(398, -88), (438, -46), (460, 3), (449, 50), (413, 86)]   # ponta de cada dedo
RAIZES = [(302, -78), (318, -47), (324, -12), (318, 22), (302, 52)]   # onde cada dedo nasce
LARGO = [15, 16.5, 17, 16.5, 15]                           # meia largura dos dedos
TRAS = [(256, 80), (188, 88), (108, 98), (29, 80)]           # bordo de trás, da mão ao corpo
FIADAS = [(108, -46), (188, -58), (262, -52), (108, 14), (188, 14), (250, 12), (40, 8)]


def contorno_asa():
    B = list(FRENTE)
    for k, (p, r, w) in enumerate(zip(PONTAS, RAIZES, LARGO)):
        p, r = np.array(p, float), np.array(r, float)
        d = (p - r) / np.linalg.norm(p - r)
        n = np.array([-d[1], d[0]])                          # para trás
        if k:
            B.append(tuple(r + d * 12 - n * w * .62))        # fundo da fenda, lado deste dedo
        B += [tuple(p - d * 13 - n * w * .92), tuple(p + n * w * .35)]     # bico da pena: redondo à frente, cortado atrás
        B.append(tuple(r + d * 12 + n * w * .62))            # fundo da fenda, lado do dedo seguinte
    return B + TRAS


def altura_asa(x, y):
    """Curva da asa em repouso: 6 graus para cima, bojo da frente para trás, mão arqueada e pontas a virar para cima."""
    fr = np.interp(x, [p[0] for p in FRENTE] + [440], [p[1] for p in FRENTE] + [-60])
    c = np.clip((y - fr) / 190, 0, 1)
    bojo = 17 * np.interp(c, [0, .28, 1], [0, 1, -.55]) * np.interp(x, [42, 190, 330, 460], [.6, 1, .8, 0])
    return 20 + (x - 45) * math.tan(math.radians(6)) + bojo + 13 * math.sin(math.pi * min(max((x - 42) / 300, 0), 1)) + 16 * float(liso(330, 460, x))


def marca_asa(x):
    return float(np.clip((x - 45) / 413.9, 0, 1))


def voando():
    M = Malha()
    tronco = [anel((102, 9), (98, -8), 24, 4), anel((34, 33), (26, -33), 44, 5), anel((-42, 45), (-46, -46), 54, 5), anel((-104, 36), (-108, -27), 34, 5)]
    tubo(M, "corpo", tronco, "corpo", [0] * 4)
    cab = [tronco[-1], anel((-138, 43), (-134, -20), 32.5, 5), anel((-163, 37), (-160, -9), 25, 5), anel((-177, 23), (-174, 0), 10.5, 4)]
    tubo(M, "corpo", cab, "cabeca", [0] * 4)
    tubo(M, "bico", [cab[-1]], "bico", [0], ponta=(-226, 1), s=[0, 1])
    # cauda: leque quase reto, com a crista do meio mais alta
    x = [(23, 96, 0), (47, 160, -3), (74, 214, -9), (43, 226, -5)]
    B = x + [(0, 228, 0)] + [(-a, b, c) for a, b, c in x[::-1]]
    D = [(0, 99, 9), (0, 164, 5)]
    B = B + [D[0]]
    V = B + [D[1]]
    M.peca("cauda", V, tecer(B, [D[1]]), "cauda", [((abs(p[0]) - CAUDA_MM[0]) / (CAUDA_MM[2] - CAUDA_MM[0]), (p[1] - CAUDA_MM[1]) / (CAUDA_MM[3] - CAUDA_MM[1])) for p in V], [0] * len(V), lambda p: (0, 0, 1))
    B = contorno_asa()
    F = tecer(B, FIADAS)
    P = np.array(B + FIADAS, float)
    st = [(max(x - ASA_MM[0], 0) / (ASA_MM[2] - ASA_MM[0]), (y - ASA_MM[1]) / (ASA_MM[3] - ASA_MM[1])) for x, y in P]
    for l_, nome in ((1, "asa_E"), (-1, "asa_D")):
        M.peca(nome, [(l_ * x, y, altura_asa(x, y)) for x, y in P], F, "asa", st, [marca_asa(x) for x, _ in P], lambda p: (0, 0, 1))
    return M.fechar()


# ---- pousada: contorno de lado, em pares (cima, baixo)
QUILHA = [((104, 160), (92, 121), 27), ((50, 204), (12, 106), 49), ((-18, 243), (-60, 142), 55), ((-66, 272), (-94, 206), 37.5)]
# asa fechada, lado esquerdo: três linhas de pontos (x, y, z): costas, bojo, bordo de baixo
FECHADA = dict(cima=[(24, -23, 234), (17, 28, 212), (9, 84, 174), (4, 150, 138)],
               meio=[(57, -33, 218), (60, 22, 180), (47, 82, 147), (28, 152, 118)],
               baixo=[(48, -36, 165), (46, 24, 131), (34, 86, 117), (22, 160, 102)], ponta=(11, 248, 82))


def pousada():
    M = Malha()
    tr = [anel(a, b, w, 6) for a, b, w in QUILHA]
    tubo(M, "corpo", tr, "corpo", [0, 0, 0, .4])
    cab = [tr[-1], anel((-98, 289), (-104, 221), 34, 6), anel((-128, 282), (-126, 233), 26, 6), anel((-139, 268), (-136, 242), 11, 3)]
    tubo(M, "corpo", cab, "cabeca", [.4, 1, 1, 1])
    tubo(M, "bico", [cab[-1], anel((-164, 262), (-161, 244), 7, 3)], "bico", [1, 1], ponta=(-186, 245), s=[0, .55, 1])
    V = [(26, 98, 143), (0, 102, 160), (-26, 98, 143), (31, 262, 68), (0, 267, 75), (-31, 262, 68)]
    M.peca("cauda", V, [(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4)], "cauda", [(abs(v[0]) / 34, (v[1] - 85) / 182) for v in V], [0] * 6, lambda p: (0, .3, 1))
    L = [FECHADA[k] for k in ("cima", "meio", "baixo")]
    V = sum(L, []) + [FECHADA["ponta"]]
    F = [f for k in (0, 4) for i in range(3) for f in ((k + i, k + i + 1, k + i + 5), (k + i, k + i + 5, k + i + 4))] + [(3, 12, 7), (7, 12, 11)]
    s = [.10, .33, .57, .80]
    st = [(x, 0) for x in s] + [(x, .5) for x in s] + [(x, 1) for x in s] + [(1, .5)]
    for l_, nome in ((1, "asa_E"), (-1, "asa_D")):
        M.peca(nome, [(l_ * x, y, z) for x, y, z in V], F, "fechada", st, [0] * 13, lambda p, l_=l_: (l_, .1, .6), "fechada" + nome)
    for l_, nome in ((1, "perna_E"), (-1, "perna_D")):       # calça de penas, canela e pé de quatro dedos
        V, F = [], []
        for (x, y, z), r in (((29, 12, 124), 19), ((27, 26, 60), 5.5), ((29, 4, 3), 4)):
            V += [(l_ * (x + r * math.cos(a)), y + r * math.sin(a), z) for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
        for k in (0, 3):
            F += [f for i in range(3) for f in ((k + i, k + (i + 1) % 3, k + 3 + i), (k + (i + 1) % 3, k + 3 + (i + 1) % 3, k + 3 + i))]
        c = np.array([29, 4])
        for d in ((-14, -40), (3, -46), (19, -36), (3, 30)):
            u = np.array(d) / np.hypot(*d) * 5
            n = len(V)
            V += [(l_ * (c[0] - u[1]), c[1] + u[0], 3), (l_ * (c[0] + u[1]), c[1] - u[0], 3), (l_ * (c[0] + d[0]), c[1] + d[1], 1)]
            F.append((n, n + 1, n + 2))
        eixo = lambda p, l_=l_: (0, 0, 1) if p[2] < 3.1 else (p[0] - l_ * 28, p[1] - np.interp(p[2], [3, 60, 124], [4, 26, 12]), 0)  # noqa: E731
        M.peca(nome, V, F, "perna", [(.5, .15)] * 3 + [(.5, .6)] * 3 + [(.5, .85)] * (len(V) - 6), [0] * len(V), eixo)
    return M.fechar()


# ---------------------------------------------------------------- pintura
K = 8                                                        # pinta a 8 x 8 por píxel e reduz


def escamas(s, t, n, m, fio=.22):
    """Penas curtas em telha: 0 no meio da pena, 1 na borda. n ao comprido, m de lado."""
    f = np.floor(s * n)
    a, b = s * n - f, (t * m + .5 * (f % 2)) % 1 - .5
    return liso(1 - fio, 1, a + 1.6 * b * b)


TINTA = dict(brilho="#5C656F", preto="#292D34")              # os do design, puxados do violeta para o azul-cinza: na luz do jogo #596070 dá matiz 228


def pintar(pal):
    """Devolve a cor (64, 64, 3) em sRGB. O brilho é uma mistura g de `preto` para `brilho`: a luz vem pintada; g negativo escurece para `bico`."""
    rgb = {k: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255 for k, h in (pal | TINTA).items()}
    n = PX * K
    G = np.zeros((n, n))
    dono = np.full((n, n), -1)
    yy, xx = (np.mgrid[:n, :n] + .5) / K
    S, T = {}, {}
    dist = np.full((n, n), 9e9)
    for i, (z, (x0, y0, x1, y1)) in enumerate(ZONA.items()):
        d = np.hypot(np.maximum(np.maximum(x0 - xx, xx - x1), 0), np.maximum(np.maximum(y0 - yy, yy - y1), 0))
        q = d < dist
        dist[q], dono[q] = d[q], i
        S[z], T[z] = (xx - x0) / (x1 - x0), (yy - y0) / (y1 - y0)
    zona = lambda z: dono == list(ZONA).index(z)  # noqa: E731
    # corpo: dorso claro, barriga preta
    s, t = S["corpo"], np.clip(T["corpo"], 0, 1)
    g = .62 * (1 - liso(.10, .40, t)) * (.6 + .4 * liso(.0, .5, s)) - .7 * liso(.40, .75, t)
    q = zona("corpo")
    G[q] = (g * (1 - .5 * escamas(1 - s, t, 7, 5)))[q]
    # cabeça: a coroa apanha luz, a cara é preta
    s, t = S["cabeca"], np.clip(T["cabeca"], 0, 1)
    q = zona("cabeca")
    G[q] = (.52 * (1 - liso(.10, .36, t)) * (1 - .6 * liso(.72, 1, s)) - .6 * liso(.36, .7, t))[q]
    # asa aberta, em milímetros
    x, y = ASA_MM[0] + S["asa"] * (ASA_MM[2] - ASA_MM[0]), ASA_MM[1] + T["asa"] * (ASA_MM[3] - ASA_MM[1])
    fr = np.interp(x, [p[0] for p in FRENTE] + [400], [p[1] for p in FRENTE] + [-88])
    d = y - fr
    cob = 1 - liso(58, 66, d)                                # as coberteiras: a faixa clara
    g = cob * (1.05 - .33 * liso(20, 62, d)) * (1 - .55 * escamas(d / 62, x / 22, 3, 1))
    gr = liso(58, 64, d) * (1 - liso(92, 98, d))             # as grandes, a meio tom
    g += gr * (.34 - .50 * liso(.70, .95, np.abs((x / 21) % 1 - .5) * 2))
    rem = liso(92, 98, d)                                    # as penas de voo, escuras com o bordo claro
    g += rem * (-.55 + .75 * liso(.62, .9, (x / 21 + d * .002) % 1))
    mao = liso(285, 325, x)
    f = np.zeros_like(x)
    perto = np.full_like(x, 9e9)
    for p, r, w in zip(PONTAS, RAIZES, LARGO):
        p, r = np.array(p, float), np.array(r, float)
        e = (p - r) / np.linalg.norm(p - r)
        a, b = (x - r[0]) * e[0] + (y - r[1]) * e[1], -(x - r[0]) * e[1] + (y - r[1]) * e[0]
        k = np.abs(b) < perto
        perto[k] = np.abs(b)[k]
        f[k] = (1.25 * (1 - liso(-.40, .10, b / w)) * (1 - .20 * liso(40, 130, a)) - .55)[k]
    q = zona("asa")
    G[q] = (g * (1 - mao) + f * mao)[q]
    # asa fechada: s da frente à ponta, t das costas ao bordo de baixo
    s, t = S["fechada"], np.clip(T["fechada"], 0, 1)
    c = 1 - liso(.32, .52, s + .24 * (t - .4))
    g = c * (1.0 - .75 * liso(.45, 1, t)) * (.25 + .75 * liso(.06, .24, s)) * (1 - .5 * escamas(s, t, 13, 3))
    pen = -.45 + 1.0 * (1 - liso(.10, .34, (t * 3.2) % 1)) * (1 - .55 * liso(.6, 1, s))
    g += (1 - c) * (pen * (1 - .5 * liso(.5, 1, t)))
    q = zona("fechada")
    G[q] = g[q]
    # cauda: penas do meio para fora
    s, t = np.abs(S["cauda"]), T["cauda"]
    q = zona("cauda")
    G[q] = (-.45 + 1.05 * (1 - liso(.08, .36, (s * 4.) % 1)) * (1 - .3 * liso(.80, .97, t)) + .45 * (1 - liso(.0, .4, t)))[q]
    C = rgb["preto"] + (rgb["brilho"] - rgb["preto"]) * np.clip(G, 0, 1.15)[..., None] + (rgb["bico"] - rgb["preto"]) * np.clip(-G, 0, 1)[..., None]
    # bico e pernas
    q = zona("bico") | zona("perna")
    C[q] = rgb["bico"]
    u = zona("bico") * (1 - liso(.10, .45, np.clip(T["bico"], 0, 1))) * .55 + zona("perna") * .18
    C += (rgb["brilho"] - C) * u[..., None]
    q = zona("perna") & (T["perna"] < .3)                    # as calças são pena
    C[q] = rgb["preto"]
    # olho: um ponto com um píxel de luz
    ox, oy = 48 + 15 * .66, 34 + 14 * .42
    C[(np.hypot(xx - ox, yy - oy) < 1.8)] = rgb["olhos"]
    C[(np.floor(xx) == math.floor(ox - .4)) & (np.floor(yy) == math.floor(oy - .6))] = rgb["brilho"] * 1.1
    lin = np.where(C <= .04045, C / 12.92, ((C + .055) / 1.055) ** 2.4)
    lin = lin.reshape(PX, K, PX, K, 3).mean((1, 3))
    return np.where(lin <= .0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - .055)


def material(cor):
    im = bpy.data.images.new("gralha_cor", PX, PX, alpha=False)
    im.pixels.foreach_set(np.concatenate([cor[::-1], np.ones((PX, PX, 1))], -1).astype(np.float32).ravel())
    im.pack()
    mt = bpy.data.materials.new("gralha")
    mt.use_nodes = True
    mt.use_backface_culling = False                          # as asas e a cauda são folhas de duas faces
    b = mt.node_tree.nodes["Principled BSDF"]
    t = mt.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = im
    mt.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .85
    b.inputs["Metallic"].default_value = 0
    b.inputs["Specular IOR Level"].default_value = .15       # pena preta: com o reflexo normal o céu fá-la cinzenta (no .glb: KHR_materials_specular, opcional)
    return mt


# ---------------------------------------------------------------- cena e ficheiros
def objeto(nome, M, mt):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(v / 1000) for v in M["V"]], [], [tuple(int(i) for i in f) for f in M["F"]])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", M["UV"][M["F"]].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.normals_split_custom_set([tuple(x) for x in M["N"].reshape(-1, 3)])
    c = me.color_attributes.new("marca", "FLOAT_COLOR", "POINT")          # branco, com a marca no alfa (linear): o material é opaco e ignora-o, logo a marca nunca tinge
    c.data.foreach_set("color", np.c_[np.ones((len(M["m"]), 3)), M["m"]].astype(np.float32).ravel())
    me.color_attributes.active_color = c
    me.materials.append(mt)
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def exportar():
    """Só as duas malhas estão na cena. A cor do vértice sai em linear nos dois ficheiros: 0,35 lê-se 0,35."""
    import humano as H
    bpy.ops.export_scene.gltf(filepath=str(AQUI / "gralha.glb"), export_format="GLB", export_yup=True, export_animations=False, export_cameras=False, export_lights=False,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_image_format="AUTO", export_attributes=False)
    bpy.ops.export_scene.fbx(filepath=str(AQUI / "gralha.fbx"), object_types={"MESH"}, colors_type="LINEAR", apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             mesh_smooth_type="FACE", path_mode="COPY", embed_textures=True, bake_anim=False)
    H._sem_caminhos_da_maquina(AQUI / "gralha.fbx")


def medir(M):
    V, p = M["V"], M["parte"]
    de = lambda *n: V[np.unique(M["F"][np.isin(p, n)])]  # noqa: E731
    lim = lambda q: [[round(float(x), 1) for x in q.min(0)], [round(float(x), 1) for x in q.max(0)]]  # noqa: E731
    return dict(triangulos=len(M["F"]), por_parte={str(a): int(b) for a, b in zip(*np.unique(p, return_counts=True))}, tudo=lim(V), corpo=lim(de("corpo")), marca=[float(M["m"].min()), float(M["m"].max())])


def montar():
    design = json.loads((AQUI / "design.json").read_text(encoding="utf-8"))
    bl.preparar_cena()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    formas = dict(pousada=pousada(), voando=voando())
    mt = material(pintar(design["paleta"]))
    obs = {n: objeto(n, M, mt) for n, M in formas.items()}
    for n, M in formas.items():
        md = medir(M)
        assert md["triangulos"] <= design["limite_triangulos_por_forma"], (n, md)
        print(n, json.dumps(md, ensure_ascii=False))
    return formas, obs, mt


if __name__ == "__main__":
    formas, obs, mt = montar()
    if "so_imagens" not in sys.argv:
        exportar()
    if "so_modelo" not in sys.argv:
        from gralha import fotos
        fotos.tirar(formas, obs, AQUI)
