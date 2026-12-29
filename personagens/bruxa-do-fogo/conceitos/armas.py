"""As quatro armas da Bruxa do Fogo, em conceito: formas por função, para reaproveitar no modelo final.

    LACAIO_CACHE=<pasta> BRUXA_TRAB=<pasta> python3 armas.py --trab <pasta> [--so mangual tocha frascos bastao] [--que solo perto mao pega jogo mini folha]

Cada arma nasce em mm: origem no meio da pega da mão direita (nos frascos, da esquerda), +Z ao longo do cabo, para o lado do
polegar. `ARMAS[nome]()` devolve um `Conjunto`; o fogo é à parte (`chamas`) e sobe sempre a prumo. Grava só `armas.jpg`.
"""
import argparse
import math
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parent), str(AQUI)]

import modelo  # noqa: E402,F401  (põe os caminhos do estúdio)
import provas as V  # noqa: E402
import poses  # noqa: E402
import base as Ba  # noqa: E402
import bpy  # noqa: E402
import cena as Z  # noqa: E402
import comum as K  # noqa: E402
import fogo as Fo  # noqa: E402
import materia  # noqa: E402
import proposta_3b as P3b  # noqa: E402
from base import C, Placa, cap, curva, forma, peca, rebite, ruido, smin, smax, tubo  # noqa: E402
from cavalo import unit  # noqa: E402
from cena import No, rgba  # noqa: E402
from esqueleto import giro  # noqa: E402

A3 = lambda *p: np.array(p, float)  # noqa: E731
Ba.MODULOS += ("armas", "__main__")
AZ = P3b.AZ
NOMES = ("mangual", "tocha", "frascos", "bastao")


# --------------------------------------------------------------------------
# Ferramentas
# --------------------------------------------------------------------------
class Conjunto:
    """Peças por material, no referencial da arma (mm), que vão inteiras a qualquer lugar."""

    def __init__(s):
        s.l = []

    def poe(s, p, mat, R=np.eye(3), t=(0, 0, 0), **extra):
        for q in p if isinstance(p, (list, tuple)) else [p]:
            s.l.append((Placa((q.V @ np.asarray(R).T + t).astype(np.float32), (q.N @ np.asarray(R).T).astype(np.float32), q.F, q.quina, q.dentro), mat, extra))
        return s

    def mais(s, o, R=np.eye(3), t=(0, 0, 0)):
        for p, m, x in o.l:
            s.poe(p, m, R, t, **x)
        return s

    def monta(s, R=np.eye(3), t=(0, 0, 0)):
        """R, t (m): arma -> mundo."""
        f = Ba.Figura(None)
        for p, m, x in s.l:
            f._junta(p.V / 1000. @ np.asarray(R).T + t, p.N @ np.asarray(R).T, p, m, None, False, {n: np.broadcast_to(v, len(p.V)) for n, v in x.items()})
        f.monta(Z)


def quinas(f, e=3.5):
    """Aresta viva (claro gasto) e fundo (sujo), lidos da curvatura do próprio campo."""
    def q(P):
        l = sum(f(P + Ba.v3(d)) + f(P - Ba.v3(d)) for d in np.eye(3) * e) - 6 * f(P)
        l = l / e
        return np.clip((l - .25) / 1.1, 0, 1), np.clip((-l - .5) / 1.6, 0, .8)
    return q


def volta(pol, r=3.0, mossa=.8, esc=26, sem=0):
    """Peça de torno batida a martelo: pol = contorno fechado em (raio, altura)."""
    def f(P):
        return forma(np.hypot(P[:, 0], P[:, 1]), P[:, 2], pol, r) + mossa * ruido(P, esc, sem)
    return f


def roda(k, n, g0=0.0):
    return giro((0, 0, 1), g0 + 360 * k / n)


def para(d, ref=(0, 1, 0)):
    """Giro que leva +Z para d, com o X o mais perto possível de ref."""
    z = unit(np.asarray(d, float))
    x = np.asarray(ref, float)
    x = unit(x - z * (x @ z))
    return np.stack([x, np.cross(z, x), z], 1)


# --------------------------------------------------------------------------
# Matéria
# --------------------------------------------------------------------------
def ferro(nome="ferro"):
    """Ferro de lareira: negro, batido, casca de forja; quina gasta a cinzento quente."""
    s = No(nome)
    loc, q, dn = s.atr("loc", True), s.atr("quina"), s.atr("dentro")
    n1, n2, n3 = s.ruido(loc, 9, 6, .65), s.ruido(loc, 34, 6, .7), s.ruido(loc, 150, 3, .7)
    c = s.mix(s.faixa(n1, .36, .64), rgba("#4A4745"), rgba("#2C2A2A"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .52, .72), .55), c, rgba("#4A2E20"))
    g = s.faixa(s.mat("ADD", q, s.mat("MULTIPLY", s.mat("SUBTRACT", s.ruido(loc, 26, 7, .75), .5), 1.6)), .42, 1.0)
    c = s.mix(s.mat("MULTIPLY", g, .8), c, rgba("#A39A90"))
    c = s.mix(dn, c, rgba("#100E0D"))
    r = s.mat("SUBTRACT", s.faixa(n2, .3, .7, .44, .68), s.mat("MULTIPLY", g, .10))
    v = s.n("TexVoronoi", feature="SMOOTH_F1", e={"Vector": loc, "Scale": 60.0, "Smoothness": .4}).outputs[0]
    h = s.mat("ADD", s.mat("MULTIPLY", v, 1.1), s.mat("ADD", s.mat("MULTIPLY", n3, .22), s.mat("MULTIPLY", n2, .5)))
    b = s.n("Bump", e={"Strength": .45, "Distance": .004, "Height": h}).outputs[0]
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Metallic": s.mat("SUBTRACT", .85, s.mat("MULTIPLY", dn, .6)), "Specular IOR Level": .4}))


def carvao_aceso(nome="carvao_aceso", forca=2.7):
    """Lenha em carvão: escama negra com cinza nas quinas; `racha` (0 a 1) é por onde se vê o lume."""
    s = No(nome)
    loc, q, k = s.atr("loc", True), s.atr("quina"), s.atr("racha")
    n1, n2, n3 = s.ruido(loc, 12, 6, .66), s.ruido(loc, 60, 6, .72), s.ruido(loc, 170, 4, .7)
    c = s.mix(s.faixa(n1, .36, .64), rgba("#1C1917"), rgba("#0E0C0B"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(s.mat("ADD", q, s.mat("MULTIPLY", s.mat("SUBTRACT", n2, .5), 1.8)), .50, 1.05), .75), c, rgba("#77706A"))
    h = s.mat("ADD", s.mat("MULTIPLY", n2, 1.2), s.mat("MULTIPLY", n3, .5))
    b = s.n("Bump", e={"Strength": .8, "Distance": .005, "Height": h}).outputs[0]
    p = s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": .82, "Normal": b, "Specular IOR Level": .3})
    x = s.mat("MULTIPLY", k, s.faixa(s.mat("ADD", s.mat("MULTIPLY", n1, .5), s.mat("MULTIPLY", n2, .5)), .36, .60, .25, 1.0))
    cor = s.mix(s.faixa(x, .10, .50), rgba("#8E1804"), s.mix(s.faixa(x, .45, .95), rgba("#F0560E"), rgba("#FFB040")))
    e = s.n("Emission", e={"Color": cor, "Strength": s.mat("MULTIPLY", s.faixa(x, .05, .85), forca)})
    e.name = "FOGO"
    return s.fim(s.n("AddShader", e={0: p, 1: e}))


def vidro(nome="vidro", forca=1.3):
    """Vidro grosso e fumado com brasa dentro: aceso no meio e em baixo, escuro na beira, onde o vidro é mais fundo."""
    s = No(nome)
    loc, k = s.atr("loc", True), s.atr("lume")
    n1, n2 = s.ruido(loc, 22, 5, .6), s.ruido(loc, 58, 5, .7)
    fa = s.n("LayerWeight", e={"Blend": .5}).outputs["Facing"]
    b = s.n("Bump", e={"Strength": .35, "Distance": .004, "Height": s.ruido(loc, 34, 3, .5)}).outputs[0]
    p = s.n("BsdfPrincipled", e={"Base Color": s.mix(s.faixa(fa, .2, .9), rgba("#4A2410"), rgba("#1A0E08")), "Roughness": s.faixa(n1, .35, .7, .10, .26), "Normal": b, "Specular IOR Level": .7, "Coat Weight": .5, "Coat Roughness": .08})
    x = s.mat("MULTIPLY", s.mat("MULTIPLY", k, s.faixa(fa, .95, .25)), s.faixa(s.mat("ADD", s.mat("MULTIPLY", n1, .6), s.mat("MULTIPLY", n2, .4)), .40, .62, .10, 1.0))
    cor = s.mix(s.faixa(x, .10, .45), rgba("#9A1E05"), s.mix(s.faixa(x, .40, .95), rgba("#F2600F"), rgba("#FFB848")))
    e = s.n("Emission", e={"Color": cor, "Strength": s.mat("MULTIPLY", x, forca)})
    e.name = "FOGO"
    return s.fim(s.n("AddShader", e={0: p, 1: e}))


def materiais():
    materia.materiais()
    materia.pegada()
    ferro()
    carvao_aceso()
    vidro()
    Fo.material()
    Fo.material_faulha()


# --------------------------------------------------------------------------
# Peças comuns
# --------------------------------------------------------------------------
@peca
def bate(pol, r=3.0, mossa=.8, vox=2.0, sem=0, janelas=()):
    """Peça de torno; janelas = (n, graus, z, meia largura, meia altura) abertas de lado a lado."""
    p = np.array(pol, float)
    f0 = volta(pol, r, mossa, sem=sem)

    def f(P):
        d = f0(P)
        if janelas:
            n, g, z, a, h = janelas
            q = (np.degrees(np.arctan2(P[:, 1], P[:, 0])) - g + 180 / n) % (360 / n) - 180 / n
            u = np.hypot(P[:, 0], P[:, 1]) * np.sin(np.radians(q))
            w = np.hypot(np.maximum(np.abs(u) - (a - 7), 0), np.maximum(np.abs(P[:, 2] - z) - (h - 7), 0)) - 7
            d = smax(d, -np.maximum(w, 25 - np.hypot(P[:, 0], P[:, 1])), 3.0)
        return d
    m = p[:, 0].max() + 6
    return f, quinas(f), (-m, -m, p[:, 1].min() - 6), (m, m, p[:, 1].max() + 6), vox


@peca
def pau(z0, z1, r0, r1, sem=0, torto=3.0, vox=2.2):
    """Cabo de madeira queimada, um pouco torto, com nós."""
    zz = np.linspace(z0, z1, 9)
    x = torto * np.sin(zz * .011 + sem) * np.minimum(1, np.abs(zz) / 200)
    y = torto * np.sin(zz * .008 + 2 + sem) * np.minimum(1, np.abs(zz) / 200)
    pts = np.c_[x, y, zz]

    def f(P):
        a = np.interp(P[:, 2], zz, pts[:, 0])
        b = np.interp(P[:, 2], zz, pts[:, 1])
        t = np.clip((P[:, 2] - z0) / (z1 - z0), 0, 1)
        d = np.hypot(P[:, 0] - a, P[:, 1] - b) - (r0 + (r1 - r0) * t) + 1.3 * ruido(P, (16, 16, 90), 4 + sem) + .8 * ruido(P, 14, 8 + sem)
        return smax(d, np.abs(P[:, 2] - (z0 + z1) / 2) - (z1 - z0) / 2, 3)
    m = max(r0, r1) + torto + 6
    return f, quinas(f), (-m, -m, z0 - 4), (m, m, z1 + 4), vox


@peca
def enrola(z0, z1, r, passo=15.0, sem=0):
    """Tira de couro enrolada em espiral, com a beira por cima da volta anterior."""
    def f(P):
        a = np.arctan2(P[:, 1], P[:, 0]) / (2 * math.pi)
        u = ((P[:, 2] / passo - a) % 1.0)
        d = np.hypot(P[:, 0], P[:, 1]) - (r + 2.6 * u - 2.0 * np.exp(-(np.minimum(u, 1 - u) / .07) ** 2)) + .5 * ruido(P, 12, sem)
        return smax(d, np.abs(P[:, 2] - (z0 + z1) / 2) - (z1 - z0) / 2, 3)
    m = r + 9
    return f, quinas(f, 2.0), (-m, -m, z0 - 4), (m, m, z1 + 4), 1.5


@peca
def barra(pts, larg, gros, fora=(1, 0, 0), sem=0):
    """Barra de ferro chata pela curva; larg e gros podem ter vários valores ao longo dela."""
    c = curva(np.asarray(pts, float), .8)
    s = np.linspace(0, 1, len(c))
    L, G = (np.interp(s, np.linspace(0, 1, len(np.atleast_1d(v))), np.atleast_1d(v)) for v in (larg, gros))
    T = unit(Ba.ndi.gaussian_filter1d(np.gradient(c, axis=0), 8, axis=0, mode="nearest"))
    N = np.asarray(fora, float) - T * (T @ np.asarray(fora, float))[:, None]
    N = unit(N)
    B = np.cross(T, N)
    from scipy.spatial import cKDTree
    t = cKDTree(c)

    def f(P):
        _, j = t.query(P, workers=C.FIOS)
        e = P - c[j]
        a, b, k = np.abs((e * B[j]).sum(1)) - L[j] / 2, np.abs((e * N[j]).sum(1)) - G[j] / 2, np.abs((e * T[j]).sum(1)) - 1.5
        q = np.stack([a, b, k], 1) + 2.0
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - 2.0 + .7 * ruido(P, 20, sem)
    m = L.max() / 2 + 8
    return f, quinas(f, 2.5), tuple(c.min(0) - m), tuple(c.max(0) + m), 1.8


def elo(a=36., b=21., r=7.0):
    q = np.linspace(0, 2 * math.pi, 20, endpoint=False)
    x, y = np.cos(q), np.sin(q)
    return tubo(np.c_[b * np.sign(x) * np.abs(x) ** .8, 0 * q, a * np.sign(y) * np.abs(y) ** .75], r, 12, 3.0, fechado=True, quina=.45)


def corrente(c, pts, passo=56., mat="ferro"):
    """Elos ao longo da curva, cada um virado um quarto de volta."""
    p = curva(np.asarray(pts, float), 1.0)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    n = int(round(s[-1] / passo))
    T = unit(np.gradient(p, axis=0))
    for k in range(n):
        i = np.argmin(np.abs(s - (k + .5) * s[-1] / n))
        c.poe(elo(), mat, para(T[i], (0, 1, 0)) @ giro((0, 0, 1), 45 + 90 * k + 8 * math.sin(k * 2.3)), p[i])


@peca
def pedra(sem, r=26.0):
    """Uma brasa: calhau facetado."""
    rg = np.random.default_rng(sem)
    n = unit(rg.normal(size=(14, 3)))
    d0 = r * rg.uniform(.72, 1.0, 14)

    def f(P):
        return smax((P @ n.T - d0).max(1), np.linalg.norm(P, axis=1) - r * 1.05, 3) + 1.4 * ruido(P, 12, sem)
    return f, quinas(f, 2.5), (-r * 1.3,) * 3, (r * 1.3,) * 3, 1.8


def brasas(c, sitios, r=26., quente=1.0, sem=0):
    """Monte de brasas: vermelhas por baixo e entre elas, cinza em cima."""
    rg = np.random.default_rng(sem)
    S = np.asarray(sitios, float)
    for k, p in enumerate(S):
        q = pedra(int(k % 7), r)
        R = giro(rg.normal(size=3), rg.uniform(0, 360))
        v = q.V @ R.T + p
        viz = np.sort(np.linalg.norm(v[:, None] - S[None], axis=2), 1)[:, 1]        # perto da vizinha = fundo do monte
        ra = np.clip((1.55 * r - viz) / (.75 * r), 0, 1) * quente
        ra = np.maximum(ra, .75 * quente * np.clip(1 - np.abs(ruido(q.V.astype(np.float32), 20, k + sem)) / .16, 0, 1))
        c.poe(q, "carvao_aceso", R, p, racha=ra)


def monte(raio, z0, z1, passo, sem=0, cone=0.0):
    """Sítios das brasas dentro de um cilindro (ou cone) cheio."""
    rg = np.random.default_rng(sem)
    out = []
    for i, z in enumerate(np.arange(z0, z1 + 1, passo * .8)):
        R = raio * (1 - cone * (z - z0) / max(z1 - z0, 1))
        for rr in np.arange(R, 5, -passo):
            n = max(int(2 * math.pi * rr / passo), 3)
            q = np.arange(n) * 2 * math.pi / n + i * 1.1 + rr
            out += [(rr * math.cos(a), rr * math.sin(a), z) for a in q]
        out.append((0, 0, z))
    return np.array(out) + rg.normal(0, passo * .10, (len(out), 3))


def cravos(c, r, z, n, g0=0., mat="ferro", raio=7.):
    for k in range(n):
        d = roda(k, n, g0) @ A3(1, 0, 0)
        c.poe(rebite(d * r + [0, 0, z], d, raio, 5), mat)


# --------------------------------------------------------------------------
# 1. Mangual: a panela de três pés da lareira, na ponta de uma corrente
# --------------------------------------------------------------------------
CABO, CORRENTE = 372., 285.


def panela():
    """Referencial próprio: a argola da asa na origem, a panela para -Z."""
    c = Conjunto()
    c.poe(tubo([(98, 0, -150), (104, 0, -112), (78, 0, -55), (30, 0, -14), (0, 0, -8), (-30, 0, -14), (-78, 0, -55), (-104, 0, -112), (-98, 0, -150)], 8.5, 12, quina=.5), "ferro")
    bojo = [(86, -146), (98, -150), (112, -182), (114, -212), (104, -244), (78, -270), (40, -284), (0, -288), (0, -276), (38, -272), (70, -260), (92, -238), (102, -210), (100, -184), (88, -160)]
    c.poe(bate(bojo, 2.0, 2.6, 2.0, 1, (6, 30, -208, 15, 30)), "cobre", fuligem=0)
    c.poe(bate([(84, -152), (112, -152), (113, -134), (106, -128), (84, -132)], 3.0, .9, 2.0, 2), "ferro")
    c.poe(bate([(104, -250), (113, -244), (111, -262), (92, -276), (84, -270)], 2.0, .8, 2.0, 3), "ferro")
    for k in range(6):                                                    # a grelha: seis barras em cúpula
        c.poe(barra([(100, 0, -136), (92, 0, -104), (62, 0, -78), (26, 0, -68)], (17, 15), (8, 8), (1, 0, .3), k), "ferro", roda(k, 6, 30))
    c.poe(bate([(14, -74), (36, -76), (36, -62), (14, -60)], 3, .5, 1.8, 4), "ferro")
    for k in range(3):                                                    # os três pés: é com eles que bate
        c.poe(barra([(84, 0, -226), (108, 0, -258), (124, 0, -292), (158, 0, -338)], (42, 40, 34, 14), (28, 28, 26, 12), (1, 0, .4), 9 + k), "ferro", roda(k, 3, 0))
    cravos(c, 111, -258, 3, 60)
    brasas(c, np.vstack([monte(74, -236, -150, 40, 3), monte(58, -122, -98, 36, 5, .5)]), 27, 1.0, 3)
    return c


def mangual(baixo=(0, 0, -1), foge=(0, 0, 0)):
    """baixo = para onde puxa o peso, no referencial da arma; foge = quanto a panela se afasta do prumo (mm)."""
    c = Conjunto()
    c.poe(pau(-118, CABO - 60, 16.5, 19, 1, 2.0), "tabua")
    c.poe(enrola(-92, 96, 17.5), "correia")
    c.poe(bate([(0, -150), (18, -148), (28, -136), (27, -120), (20, -106), (15, -106), (15, -118), (0, -120)], 3, 1.0, 1.8, 6), "cobre")
    c.poe(bate([(15, 104), (24, 104), (26, 112), (24, 122), (15, 122)], 3, .5, 1.6, 7), "cobre")
    c.poe(bate([(12, 206), (23, 206), (26, 214), (27, 300), (31, 306), (31, 326), (20, 334), (0, 336), (0, 320), (12, 318)], 2.5, 1.1, 1.8, 8), "cobre")
    cravos(c, 26, 232, 4, 10, raio=6)
    q = np.linspace(0, 2 * math.pi, 18, endpoint=False)
    c.poe(tubo(np.c_[23 * np.cos(q), 0 * q, 23 * np.sin(q)], 8, 12, fechado=True, quina=.5), "ferro", t=(0, 0, CABO - 18))
    b = unit(np.asarray(baixo, float))
    p0 = A3(0, 0, CABO)
    f = np.asarray(foge, float)
    p1 = p0 + b * CORRENTE + f
    corrente(c, [p0 - b * 2, p0 + b * CORRENTE * .5 + f * .32, p1])
    d = unit(b * CORRENTE * .5 + f * .75)
    R = para(-d, (0, 1, 0))
    c.mais(panela(), R, p1)
    c.lume = p1 + R @ A3(0, 0, -128)
    return c


# --------------------------------------------------------------------------
# 2. Tocha: fogaréu de ferro que serve de maça
# --------------------------------------------------------------------------
@peca
def torcida(z0, z1, a, gira=.028):
    """Vergalhão quadrado torcido em quente."""
    def f(P):
        q = np.clip(P[:, 2] - z0, 0, z1 - z0) * gira
        x, y = P[:, 0] * np.cos(q) + P[:, 1] * np.sin(q), -P[:, 0] * np.sin(q) + P[:, 1] * np.cos(q)
        d = np.stack([np.abs(x) - a + 2.5, np.abs(y) - a + 2.5], 1)
        d = np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(1), 0) - 2.5 + .4 * ruido(P, 18, 3)
        return smax(d, np.abs(P[:, 2] - (z0 + z1) / 2) - (z1 - z0) / 2, 2)
    m = a * 1.5 + 5
    return f, quinas(f, 2.5), (-m, -m, z0 - 4), (m, m, z1 + 4), 1.7


def tocha():
    c = Conjunto()
    c.poe(torcida(80, 500, 13.5), "ferro")
    c.poe(bate([(0, -122), (15, -122), (15, 100), (0, 100)], 2, .5, 2.0, 11), "ferro")
    c.poe(enrola(-90, 92, 16.5, sem=2), "correia")
    c.poe(bate([(0, -186), (16, -182), (33, -164), (36, -144), (28, -122), (18, -106), (14, -106), (14, -120), (0, -122)], 3, 1.4, 1.8, 12), "cobre")
    c.poe(bate([(12, 96), (25, 96), (30, 106), (25, 118), (12, 118)], 3, .5, 1.6, 13), "cobre")
    c.poe(bate([(12, 292), (23, 292), (27, 302), (23, 312), (12, 312)], 3, .5, 1.6, 14), "cobre")
    c.poe(bate([(12, 440), (24, 440), (27, 456), (26, 482), (46, 506), (82, 540), (92, 572), (84, 576), (74, 550), (40, 520), (0, 516), (0, 500), (12, 494)], 2.5, 1.8, 2.0, 15), "cobre")
    for k in range(6):                                                    # as barras do cesto abrem em garra
        g = 1.0 if k % 2 else .90
        c.poe(barra([(34, 0, 500), (84, 0, 540), (106, 0, 600), (110, 0, 680), (104, 0, 740), (122, 0, 790), (158 * g, 0, 830 * (.97 + .03 * g))], (30, 32, 30, 30, 28, 24, 8), (13, 13, 12, 12, 13, 13, 7), (1, 0, .1), 20 + k), "ferro", roda(k, 6, 15))
    c.poe(bate([(98, 634), (118, 632), (121, 648), (121, 672), (117, 688), (98, 686)], 2.5, 1.8, 2.0, 16), "cobre")
    cravos(c, 121, 660, 6, 15, raio=8)
    c.poe(bate([(94, 742), (112, 742), (112, 756), (94, 756)], 2.5, .8, 2.0, 17), "ferro")
    brasas(c, np.vstack([monte(74, 560, 716, 42, 8), monte(52, 742, 770, 38, 9, .5)]), 29, 1.0, 8)
    c.lume = A3(0, 0, 752)
    return c


# --------------------------------------------------------------------------
# 3. Frascos: vidro grosso, com brasa fechada lá dentro
# --------------------------------------------------------------------------
def frasco(aceso=1.0, sem=0):
    """Origem no meio do gargalo, que é onde a mão pega; o bojo pende para -Z."""
    c = Conjunto()
    v = bate([(0, 46), (17, 46), (18, -36), (30, -52), (50, -76), (59, -104), (57, -132), (44, -156), (26, -164), (0, -164)], 5, 1.6, 1.9, 30 + sem)
    z = v.V[:, 2]
    c.poe(v, "vidro", lume=aceso * np.clip((-z - 38) / 34, 0, 1) * np.clip((z + 178) / 34, .3, 1))
    c.poe(bate([(14, 38), (25, 38), (28, 47), (25, 56), (14, 56)], 3, .5, 1.6, 31), "cobre")
    c.poe(bate([(0, -152), (40, -152), (44, -160), (40, -172), (0, -172)], 3, .8, 1.8, 32), "ferro")
    c.poe(enrola(-46, -18, 19, 9.0, 5), "correia")
    for k in range(4):                                                    # a rede de couro que o segura
        c.poe(tubo([(23, 0, -40), (36, 0, -56), (55, 0, -78), (63, 0, -104), (61, 0, -132), (46, 0, -158)], 5.2, 10, chato=.7, quina=.5), "correia", roda(k, 4, 45))
    q = np.linspace(0, 2 * math.pi, 24, endpoint=False)
    c.poe(tubo(np.c_[62.5 * np.cos(q), 62.5 * np.sin(q), -106 + 0 * q], 5.6, 10, fechado=True, quina=.5), "correia")
    c.poe(bate([(0, 40), (17, 44), (20, 58), (13, 72), (0, 76)], 4, 2.4, 1.6, 33), "linho_t")
    c.poe(tubo([(0, 0, 66), (4, 2, 86), (-3, 4, 104), (5, 0, 122)], (6.5, 6, 5.5, 4), 10, quina=.2), "linho_t", carvao=.9)
    c.lume = A3(5, 0, 118)
    return c


def frascos():
    """Os três juntos, para a imagem da arma: um inteiro à frente, dois de lado."""
    c = Conjunto()
    c.lumes = []
    for k, (x, y, g, s) in enumerate(((0, -70, 4, 1.0), (-104, 60, -16, .85), (104, 64, 17, .85))):
        R = giro((0, 1, 0), g) @ giro((0, 0, 1), 30 * k)
        f = frasco(s, k)
        c.mais(f, R, (x, y, 0))
        c.lumes.append(R @ f.lume + [x, y, 0])
    return c


# --------------------------------------------------------------------------
# 4. Bastão: um cepo da lareira que nunca acabou de arder
# --------------------------------------------------------------------------
CHIFRES = {                                                           # a forquilha: um braço alto e inteiro, outro mais baixo e partido
    "alto": ([(0, 0, 560), (-50, 4, 640), (-138, 10, 740), (-196, 4, 870), (-190, -4, 1000), (-128, -8, 1130)], (40, 44, 42, 35, 25, 5)),
    "partido": ([(0, 0, 560), (54, -4, 640), (142, -10, 730), (206, -6, 840), (222, 4, 930), (208, 6, 985)], (40, 43, 41, 34, 27, 17))}
CORACAO, RC = (0, 0, 800), 92.


def _rachas(P):
    """Fendas ao comprido e cortes de través, como a lenha abre em carvão: 0 fora, 1 no fundo."""
    a = 1 - np.abs(ruido(P, (30, 30, 90), 61)) / .17
    b = 1 - np.abs(ruido(P, (52, 52, 26), 62)) / .12
    perto = np.clip(1.25 - np.linalg.norm(P - Ba.v3(CORACAO), axis=1) / 330, 0, 1)
    onde = np.clip(.35 + 1.1 * ruido(P, 70, 63) + .75 * perto, 0, 1)
    return np.clip(np.maximum(a, .85 * b), 0, 1) * onde


@peca
def forquilha():
    from scipy.spatial import cKDTree
    eixos = []
    for pts, ra in CHIFRES.values():
        c = curva(np.array(pts, float), 3.0)
        u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(pts, float), axis=0), axis=1))]
        w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        eixos.append((cKDTree(c), np.interp(w / w[-1], u / u[-1], ra)))

    def f(P):
        d = cap(P, (0, 0, 470), (0, 0, 580), 30, 42)
        for t, ra in eixos:
            q, j = t.query(P, workers=C.FIOS)
            d = smin(d, (q - ra[j]).astype(np.float32), 26)
        d = d + 4.0 * ruido(P, (30, 30, 80), 64) + 2.2 * ruido(P, 22, 65)
        return d + 6.0 * _rachas(P) ** .8
    return f, quinas(f, 4), (-250, -70, 455), (265, 70, 1140), 2.4


@peca
def coracao():
    """O cepo em brasa preso na forquilha."""
    rg = np.random.default_rng(5)
    n = unit(rg.normal(size=(18, 3)))
    d0 = RC * rg.uniform(.80, 1.0, 18)

    def f(P):
        q = P - Ba.v3(CORACAO)
        d = smax((q @ n.T - d0).max(1), np.linalg.norm(q * [1, 1, .86], axis=1) - RC, 8) + 3.0 * ruido(P, 30, 71)
        return d + 6.0 * np.clip(1 - np.abs(ruido(P, (24, 24, 36), 72)) / .22, 0, 1)
    k = RC * 1.3
    return f, quinas(f, 4), (-k, -k, 800 - k), (k, k, 800 + k), 2.3


def bastao():
    c = Conjunto()
    c.poe(pau(-860, 110, 14.5, 15, 3, 3.0, 2.0), "tabua")
    c.poe(pau(90, 500, 16, 27, 5, 4.0, 2.2), "tabua")
    for z in (0, -430):
        c.poe(enrola(z - 88, z + 88, 15.5, 16., 6), "correia")
    for z in (98, -98, -332, -528):
        c.poe(bate([(12, z - 8), (22, z - 8), (25, z), (22, z + 8), (12, z + 8)], 3, .5, 1.7, 40), "cobre")
    c.poe(bate([(0, -940), (7, -934), (20, -888), (28, -872), (28, -838), (23, -806), (15, -804), (0, -804)], 3, 1.2, 1.9, 41), "ferro")
    c.poe(bate([(18, 368), (30, 368), (35, 384), (33, 410), (38, 470), (50, 536), (55, 552), (55, 578), (44, 580), (18, 470)], 2.5, 2.2, 2.2, 42), "cobre")
    cravos(c, 54, 565, 6, 20, raio=7)
    p = forquilha()
    dentro = np.clip(1.5 - np.linalg.norm(p.V - Ba.v3(CORACAO), axis=1) / (RC * 1.25), 0, 1)
    c.poe(p, "carvao_aceso", racha=np.maximum(np.clip(_rachas(p.V) * 1.4, 0, 1), dentro))
    q = coracao()
    fen = np.clip(1 - np.abs(ruido(q.V, (24, 24, 36), 72)) / .42, 0, 1)
    c.poe(q, "carvao_aceso", racha=np.clip(.46 + .7 * fen, 0, 1))
    for g in (62, 118, 242, 298):                                         # quatro garras de ferro seguram o cepo
        c.poe(barra([(46, 0, 560), (74, 0, 640), (104, 0, 730), (106, 0, 815), (78, 0, 888), (56, 0, 914)], (30, 30, 28, 26, 20, 9), (12, 12, 12, 12, 11, 7), (1, 0, .05), 50 + g), "ferro", roda(0, 1, g))
    for (pts, ra), i in ((CHIFRES["alto"], 3), (CHIFRES["partido"], 3)):   # cintas de cobre nos dois braços
        a, d = A3(*pts[i]), unit(A3(*pts[i + 1]) - A3(*pts[i - 1]))
        c.poe(bate([(ra[i] - 7, -20), (ra[i] + 5, -20), (ra[i] + 8, -14), (ra[i] + 6, 14), (ra[i] + 3, 20), (ra[i] - 7, 20)], 2.5, 1.8, 2.0, 44), "cobre", para(d), a)
    c.lume = A3(0, 0, 868)
    return c


ARMAS = dict(mangual=mangual, tocha=tocha, frascos=frascos, bastao=bastao)


# --------------------------------------------------------------------------
# Lume
# --------------------------------------------------------------------------
def linguas_de(larg, alto):
    """O feixe da tocha do estúdio, à largura e à altura pedidas (m)."""
    return [[(x * larg / .11, y * larg / .11, z * alto / .31, r * larg / .11) for x, y, z, r in c] for c in Fo.TOCHA]


def lume(p, larg, alto, watts, sem=3, inclina=(-.1, 0), faul=20, cel=.003):
    Fo.acende(Z, np.asarray(p, float), np.eye(3), linguas_de(larg, alto), sem, 1.0, watts, K.LUME, cel, inclina, faul)


LUME = dict(mangual=(.150, .40, 9.), tocha=(.165, .46, 12.), frascos=(.030, .115, .9), bastao=(.200, .52, 14.))


def acende(nome, c, R, t, cel=.003, w=1.0):
    la, al, wa = LUME[nome]
    for k, p in enumerate(getattr(c, "lumes", None) or [c.lume]):
        lume(R @ (np.asarray(p) / 1000) + t, la, al, wa * w, 3 + 4 * k, faul=0 if nome == "frascos" else 22, cel=cel if nome != "frascos" else .0016)


# --------------------------------------------------------------------------
# Fotografias
# --------------------------------------------------------------------------
QUADRO = dict(mangual=((-.14, 0, .02), 1.10), tocha=((0, 0, .36), 1.42), frascos=((0, 0, -.02), .90), bastao=((0, 0, .17), 2.46))
PERTO = dict(mangual=.52, tocha=.52, frascos=.36, bastao=.86)
GIRA = dict(mangual=-34, tocha=12, frascos=0, bastao=9)


def luzes_solo(k=1.0, al=(0, 0, 0)):
    Z.tirar("luz")
    a = A3(*al)
    v = lambda *p: Z.Vector(tuple(a + p))  # noqa: E731
    Z.luz("AREA", v(-1.9, -2.6, 2.2), v(0, 0, .1), 150 * k, 1.0, Z.lin("#F2EEE8"))
    Z.luz("AREA", v(2.2, 1.8, 1.6), v(0, 0, .1), 170 * k, 1.0, (.62, .77, 1))
    Z.luz("AREA", v(-2.4, 1.6, 1.0), v(0, 0, .1), 90 * k, 1.0, (.66, .79, 1))
    Z.luz("AREA", v(1.4, -3.2, -.4), v(0, 0, .1), 30 * k, 2.4, (.78, .86, 1))
    Z.ambiente("#7C89A2", .34, "#2B313D", "#1A1D24")


def solo(nome, trab, k, am, quais):
    Z.limpar()
    materiais()
    R = giro((0, 1, 0), GIRA[nome]) @ giro((0, 0, 1), 0 if nome == "bastao" else 20)
    c = mangual(R.T @ A3(0, 0, -1), R.T @ A3(26, 0, 0)) if nome == "mangual" else ARMAS[nome]()
    c.monta(R)
    acende(nome, c, R, np.zeros(3), .0025)
    al, h = QUADRO[nome]
    if "solo" in quais:
        al = A3(*al) if nome not in ("bastao", "tocha") else giro((0, 1, 0), GIRA[nome]) @ A3(*al) + [0, 0, .02]
        luzes_solo(1.0, al)
        Z.camera(Z.Vector(tuple(al)) + Z.orbita(0, 6, 6), tuple(al), fov=math.degrees(2 * math.atan(h / 12)))
        K.bate(Z, trab / f"solo_{nome}.png", (int(900 * k), int(1900 * k)), am, .30)
    if "perto" in quais:
        p = A3(0, 0, -.06) if nome == "frascos" else R @ (c.lume / 1000) + A3(0, 0, -.02 if nome != "bastao" else -.02)
        luzes_solo(1.0, p)
        Z.camera(Z.Vector(tuple(p)) + Z.orbita(-14, 16, 6), tuple(p), fov=math.degrees(2 * math.atan(PERTO[nome] / 12)))
        K.bate(Z, trab / f"perto_{nome}.png", (int(660 * k), int(840 * k)), am, .30)


FECHA = dict(Index=(64, 88, 52), Middle=(68, 92, 54), Ring=(72, 92, 54), Pinky=(74, 90, 52))


def pega(e, lado, a, d, cot, raio=.018):
    e.segura(lado, a, d, cot, raio=raio, obliqua=0, folga=.009, of=.080)
    e.dedos(lado, FECHA, (40, -8, 34, 36))


POSTO = {}


def pose(nome):
    """A pose da pintura aprovada, com as mãos na arma. Guarda em POSTO onde a arma fica (R, t em m)."""
    def f(e):
        poses.desenho(e)
        if nome == "mangual":
            a, d = A3(-.40, -.30, 1.16), unit(A3(-.62, -.10, .78))
            pega(e, "Right", a, d, (-.6, .6, -.5))
        elif nome == "tocha":
            a, d = A3(-.40, -.30, 1.10), unit(A3(-.36, -.16, .90))
            pega(e, "Right", a, d, (-.6, .6, -.5))
        elif nome == "frascos":
            a, d = A3(.45, -.24, 1.27), unit(A3(.16, -.10, .98))
            pega(e, "Left", a, d, (.6, .6, -.5), .020)
        else:
            a, d = A3(-.19, -.34, 1.24), unit(A3(-.56, -.10, .82))
            pega(e, "Right", a, d, (-.7, .5, -.4), .020)
            pega(e, "Left", a - d * .43, d, (.8, .45, -.2), .020)
        poses.pano(e)
        poses.tranca(e, (6, 4, 0))
        POSTO[nome] = (para(d, (1, 0, 0)), a)
        POSTO["e"] = e
    return f


def cinto(e):
    """Dois frascos presos ao cinto por uma alça, sobre a anca esquerda; sem chama: o lume fica fechado no vidro."""
    out = []
    for k, (x, y, g) in enumerate(((.120, -.150, -10), (.205, .055, 14))):
        n = unit(A3(x, y * 1.2, 0))
        p = A3(x, y, .985) + n * (.058, .040)[k]
        R0 = giro(np.cross((0, 0, 1), n), -10) @ giro((0, 0, 1), math.degrees(math.atan2(n[1], n[0])) + g)
        R, h, t0 = e.R["Hips"], e.p["Hips"], e.h0("Hips")
        Conjunto().mais(frasco(.8, k + 1)).monta(R @ R0, R @ (p - t0) + h)
        cima = A3(x, y, 1.120) + n * .012                                 # tira chata: do cinto, por fora, até à volta do gargalo
        q = Conjunto().poe(tubo(np.array([cima - n * .012 + A3(0, 0, .022), cima + A3(0, 0, .008), cima + n * .008 - A3(0, 0, .040), p + n * .020 + A3(0, 0, .030), p + n * .022 - A3(0, 0, .022)]) * 1000, 15, 14, chato=.24, ref=n, quina=.5), "correia")
        q.poe(rebite((cima + n * .008 - A3(0, 0, .012)) * 1000, n, 8, 5), "cobre")
        q.monta(R, R @ (-t0) + h)
        out.append(p)
    return out


def cena(nome, cel=.003, fogo=True):
    """O modelo pintado, com a arma na mão e o lume dos pés da imagem aprovada."""
    Z.limpar()
    Z.NEVOA = K.NEVOA
    materiais()
    ma, arm, _ = V.poe(pose(nome), "cheia")
    dep = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ma.evaluated_get(dep), preserve_all_data_layers=True, depsgraph=dep)
    o = bpy.data.objects.new("fig_bruxa", me)
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = ma.matrix_world.copy()
    for x in (ma, arm):
        bpy.data.objects.remove(x, do_unlink=True)
    e, (R, t) = POSTO["e"], POSTO[nome]
    if nome == "frascos":
        c = frasco(1.0)
        cinto(e)
    else:
        c = mangual(R.T @ A3(0, 0, -1), R.T @ A3(-45, -10, 0)) if nome == "mangual" else ARMAS[nome]()
    c.monta(R, t)
    if fogo:
        acende(nome, c, R, t, cel)
        if nome == "frascos":                                             # a direita continua a mandar no lume
            palma = e.leva("RightHand", e.h0("RightHand") + A3(-.095, 0, -.045))
            Fo.acende(Z, palma + A3(0, 0, .03), np.eye(3), [[(x * .6, y * .6, z, r * .62) for x, y, z, r in q] for q in Fo.TOCHA], 12, 1.75, 11., K.LUME, cel, (-.3, 0), 16, 1.2)
        for l, alto, longe, sem, w in (("Left", .27, 1.15, 5, 5.0), ("Right", .15, .85, 14, 3.0)):
            k = 1 if l == "Left" else -1
            h = e.leva(l + "Foot", A3(k * .180, .030, .024))
            P3b.solto(Z, h, P3b.lume_do_pe(alto, longe), sem, cel, [((0, .12, .10), w), ((k * .12, -.05, .05), w * .3), ((-k * .11, -.12, .05), w * .25)], torce=(.013, .011, .006), solta=.12, come=.40)
    bpy.context.view_layer.update()
    return e, R, t


def luz(az, k=1.0):
    Z.tirar("luz")
    K.luzes(Z, az, k=k)
    Z.ambiente("#7C89A2", .30, K.NEVOA, K.NOITE)


VISTA = dict(mangual=(20, (-.37, 0, .92), 2.26), tocha=(20, (-.28, 0, 1.06), 2.46), frascos=(8, (.02, 0, .90), 2.16), bastao=(8, (-.26, 0, 1.18), 2.72))


def na_mao(nome, trab, k, am, quais):
    e, R, t = cena(nome)
    P3b.chao(Z)
    az, al, h = VISTA[nome]
    if "mao" in quais:
        luz(az)
        Z.camera(Z.Vector(al) + Z.orbita(az, 5, 9.5), al, fov=math.degrees(2 * math.atan(h / 19)))
        K.bate(Z, trab / f"mao_{nome}.png", (int(1160 * k), int(1900 * k)), am, .30)
    if "pega" in quais:
        ims = []
        for l in ("Right", "Left") if nome == "bastao" else ("Left",) if nome == "frascos" else ("Right",):
            p = e.leva(l + "Hand", e.h0(l + "Hand") + A3(.07 if l == "Left" else -.07, 0, -.02))
            for a in (-35, 60) if l == "Right" else (-60, 35):
                luz(a)
                Z.camera(Z.Vector(tuple(p)) + Z.orbita(a, 10, 6), tuple(p), fov=3.6)
                ims.append(trab / f"pega_{nome}_{l}_{a}.png")
                K.bate(Z, ims[-1], (int(700 * k), int(700 * k)), am, .30)
        if nome == "frascos":
            p = e.leva("Hips", A3(.19, -.06, 1.0))
            luz(40)
            Z.camera(Z.Vector(tuple(p)) + Z.orbita(40, 12, 6), tuple(p), fov=4.6)
            K.bate(Z, trab / "pega_frascos_cinto.png", (int(700 * k), int(700 * k)), am, .30)
    if "jogo" in quais:
        for q, a in (("jf", az), ("jc", 180 + az)):
            luz(a, 1.12)
            al_ = (-.02 if nome == "frascos" else -.20, 0, 1.0)
            Z.camera(Z.Vector(al_) + Z.orbita(a, 42, 14), al_, fov=11.0)
            K.bate(Z, trab / f"{q}_{nome}.png", (int(660 * k), int(840 * k)), am, .25)


def cajado(trab, k, am):
    """O cajado do Venâncio, só para comparar: o `.glb` dele, a mesma luz e o mesmo enquadramento."""
    Z.limpar()
    materiais()
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(AQUI.parents[1] / "venancio-cardo" / "props" / "cajado.glb"))
    ms = [o for o in bpy.data.objects if o not in antes and o.type == "MESH"]
    bpy.context.view_layer.update()
    q = np.array([o.matrix_world @ Z.Vector(v) for o in ms for v in o.bound_box])
    al = (q.min(0) + q.max(0)) / 2
    h = float((q.max(0) - q.min(0))[2]) * 1.15
    luzes_solo(1.0, al)
    Z.camera(Z.Vector(tuple(al)) + Z.orbita(0 if np.ptp(q[:, 0]) > np.ptp(q[:, 1]) else 90, 6, 6), tuple(al), fov=math.degrees(2 * math.atan(h / 12)))
    Z.render(trab / "solo_cajado.png", (int(900 * k), int(1900 * k)), am, .30)


def mini(trab):
    """Cada arma inteira em 64 px de alto, e o mesmo quadro ampliado ao lado, sem alisar."""
    from PIL import Image
    from scipy import ndimage as ndi
    out = []
    for n in NOMES + ("cajado",):
        im = Image.open(trab / f"solo_{n}.png").convert("RGB")
        a = np.asarray(im).astype(float)
        f = np.median(a[:, :6], axis=1, keepdims=True)
        m = ndi.binary_dilation(np.abs(a - f).max(-1) > 26, iterations=4)
        l, _ = ndi.label(m)
        m = l == 1 + np.argmax(np.bincount(l.ravel())[1:])
        y, x = np.nonzero(m)
        cy, cx, h = (y.min() + y.max()) / 2, (x.min() + x.max()) / 2, max(np.ptp(y), np.ptp(x)) * 1.04 + 2
        q = im.crop(tuple(int(v) for v in (cx - h / 2, cy - h / 2, cx + h / 2, cy + h / 2)))
        fu = Image.new("RGB", q.size, tuple(int(v) for v in f.mean((0, 1))))
        dx, dy = int(cx - h / 2), int(cy - h / 2)
        fu.paste(im, (-dx, -dy))
        out.append(fu.resize((64, 64), Image.LANCZOS))
    return out


TEXTO = dict(
    mangual=("1. Mangual em chamas", "A panela de três pés da lareira, cheia de brasas, na ponta de uma corrente. Bate com os pés de ferro.", "Mão direita · cabo 0,53 m, corrente 0,29 m, panela 0,34 m"),
    tocha=("2. Tocha", "Ferro torcido e um cesto de barras que abre em garra. Pesa como uma maça.", "Mão direita · 1,02 m · cesto 0,31 m de largo"),
    frascos=("3. Frascos explosivos", "Vidro grosso com brasa fechada lá dentro, rede de couro e pavio. Um na mão, dois no cinto.", "Mão esquerda · 0,29 m com pavio · bojo 0,13 m"),
    bastao=("4. Bastão de brasas", "Uma forquilha queimada que ainda segura o último cepo da lareira. A maior arma dela.", "Duas mãos · 2,07 m · cabeça 0,48 m de largo"))


def folha(trab):
    """Uma coluna de 1000 px: cada arma sozinha, na mão dela, de perto e na câmera do jogo."""
    from PIL import Image, ImageDraw

    import folha as Fl
    L, M, G = 1000, 24, 12
    util = L - 2 * M
    fundo, claro, cinza, lar = (21, 23, 29), (241, 238, 228), (178, 182, 190), (255, 138, 70)
    blocos = []

    def texto(t, tam, cor, topo=4):
        f, li = Fl.letra(tam), [""]
        for p in t.split():
            if f.getlength(li[-1] + " " + p) < util:
                li[-1] = (li[-1] + " " + p).strip()
            else:
                li.append(p)
        b = Image.new("RGB", (L, topo + len(li) * int(tam * 1.22) + 6), fundo)
        for i, x in enumerate(li):
            ImageDraw.Draw(b).text((M, topo + i * int(tam * 1.22)), x, font=f, fill=cor)
        blocos.append(b)

    def fila(ims, larg, alt, nomes=None):
        b = Image.new("RGB", (L, alt + (38 if nomes else 0) + G), fundo)
        x = M
        for i, (n, w) in enumerate(zip(ims, larg)):
            im = Image.open(trab / f"{n}.png").convert("RGB")
            b.paste(Fl.recorta(im, w, alt), (x, 0))
            if nomes:
                ImageDraw.Draw(b).text((x, alt + 6), nomes[i], font=Fl.letra(24), fill=cinza)
            x += w + G
        blocos.append(b)
    texto("As armas da Bruxa do Fogo", 58, claro, 20)
    texto("Desenho para escolher. Ainda não é o modelo do jogo.", 28, cinza)
    for n in NOMES:
        t, d, m = TEXTO[n]
        texto(t, 52, claro, 26)
        texto(d, 30, cinza)
        texto(m, 26, lar)
        a = 390
        fila((f"solo_{n}", f"mao_{n}"), (a, util - a - G), 850)
        w = (util - 2 * G) // 3
        fila((f"perto_{n}", f"jf_{n}", f"jc_{n}"), (w, w, w), 390, ("De perto", "No jogo, de frente", "No jogo, de costas"))
    texto("Em miniatura, ao lado do cajado do Venâncio", 40, claro, 26)
    ms = mini(trab)
    w = (util - 4 * G) // 5
    b = Image.new("RGB", (L, w + 64 + 60), fundo)
    for i, (q, n) in enumerate(zip(ms, ("Mangual", "Tocha", "Frascos", "Bastão", "Cajado dele"))):
        x = M + i * (w + G)
        b.paste(q.resize((w, w), Image.NEAREST), (x, 0))
        b.paste(q, (x, w + 8))
        ImageDraw.Draw(b).text((x, w + 78), n, font=Fl.letra(24), fill=cinza)
    blocos.append(b)
    T = Image.new("RGB", (L, sum(x.height for x in blocos) + M), fundo)
    y = 0
    for x in blocos:
        T.paste(x, (0, y))
        y += x.height
    print("[armas]", T.size)
    Fl.grava(T, AQUI / "armas.jpg", 3.2e6)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--trab", required=True)
    a.add_argument("--so", nargs="*", default=NOMES)
    a.add_argument("--que", nargs="*", default=["solo", "perto", "mao", "jogo", "mini", "folha"])
    a.add_argument("--k", type=float, default=1.0)
    a.add_argument("--am", type=int, default=48)
    a = a.parse_args()
    trab = pathlib.Path(a.trab)
    trab.mkdir(parents=True, exist_ok=True)
    for n in a.so:
        if set(a.que) & {"solo", "perto"}:
            solo(n, trab, a.k, a.am, a.que)
        if set(a.que) & {"mao", "jogo", "pega"}:
            na_mao(n, trab, a.k, a.am, a.que)
    if "mini" in a.que:
        cajado(trab, a.k, a.am)
    if "folha" in a.que:
        folha(trab)


if __name__ == "__main__":
    main()
