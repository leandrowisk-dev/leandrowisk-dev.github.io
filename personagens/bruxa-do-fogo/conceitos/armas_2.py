"""Segunda volta das armas da Bruxa do Fogo, agora maga pura: varinha, orbe, livro e cajado. Só conceito.

    LACAIO_CACHE=<pasta> BRUXA_TRAB=<pasta> python3 armas_2.py --trab <pasta> [--so varinha orbe livro cajado] [--que solo perto mao pega jogo mini folha]

As ferramentas, a matéria e as luzes vêm de `armas.py` (primeira volta). Cada arma nasce em mm; +Z é o comprimento, do lado do
polegar. O orbe tem a origem no centro; o livro, no lombo, com X para os lados, Y ao longo do lombo e Z para cima. Grava só `armas_2.jpg`.
"""
import argparse
import json
import math
import pathlib
import struct

import numpy as np

import armas as A
from armas import A3, C, Ba, Fo, K, No, P3b, V, Z, barra, bate, bpy, cap, cravos, curva, enrola, giro, para, pau, peca, poses, quinas, rebite, rgba, roda, ruido, smax, smin, tubo, unit
from base import B
from corpo import quadro

AQUI = pathlib.Path(__file__).resolve().parent
PERS = AQUI.parents[1]
Ba.MODULOS += ("armas_2",)
NOMES = ("varinha", "orbe", "livro", "cajado")


# --------------------------------------------------------------------------
# Matéria nova: a folha que arde devagar
# --------------------------------------------------------------------------
def folha_queimada(nome="folha_queimada"):
    """Pergaminho tisnado. `beira` = mm até à orla queimada; `tela` = (ao longo da folha, ao longo do lombo) em m."""
    s = No(nome)
    uv, d0 = s.atr("tela", True), s.atr("beira")
    n1, n2, n3 = s.ruido(uv, 9, 6, .66), s.ruido(uv, 44, 6, .7), s.ruido(uv, 130, 5, .7)
    d = s.mat("ADD", d0, s.mat("ADD", s.mat("MULTIPLY", s.mat("SUBTRACT", n2, .5), 26.), s.mat("MULTIPLY", s.mat("SUBTRACT", n3, .5), 9.)))
    c = s.mix(s.faixa(n1, .34, .66), rgba("#A98A5E"), rgba("#7C5F3C"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .52, .72), .5), c, rgba("#4E3822"))
    w = s.n("SeparateXYZ", e={0: uv})
    lin = s.faixa(s.mat("SINE", s.mat("MULTIPLY", w.outputs[0], 2 * math.pi / .0135)), .25, .55)      # linhas de escrita que não se lê
    pal = s.faixa(s.ruido(uv, 60, 3, .6, (.25, 1.6, 1)), .47, .53)
    c = s.mix(s.mat("MULTIPLY", s.mat("MULTIPLY", lin, pal), s.faixa(d, 26, 40, 0, .75)), c, rgba("#1E130C"))
    c = s.mix(s.faixa(d, 44, 14), c, rgba("#3A2213"))
    c = s.mix(s.faixa(d, 18, 6), c, rgba("#0F0C0B"))
    b = s.n("Bump", e={"Strength": .5, "Distance": .002, "Height": s.mat("ADD", n2, s.mat("MULTIPLY", n3, .5))}).outputs[0]
    p = s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": .9, "Normal": b, "Specular IOR Level": .1})
    x = s.mat("MULTIPLY", s.faixa(d, 8.5, 1.5), s.faixa(n1, .34, .50, .45, 1.0))
    e = s.n("Emission", e={"Color": s.mix(s.faixa(x, .15, .9), rgba("#A81E04"), rgba("#FF8A22")), "Strength": s.mat("MULTIPLY", x, 2.1)})
    e.name = "FOGO"
    return s.fim(s.n("MixShader", e={0: s.mat("GREATER_THAN", d, 0.), 1: s.n("BsdfTransparent"), 2: s.n("AddShader", e={0: p, 1: e})}))


class Conjunto(A.Conjunto):
    """O da primeira volta, que aceita também atributos de três números (`tela`)."""

    def monta(s, R=np.eye(3), t=(0, 0, 0)):
        f = Ba.Figura(None)
        for p, m, x in s.l:
            f._junta(p.V / 1000. @ np.asarray(R).T + t, p.N @ np.asarray(R).T, p, m, None, False,
                     {n: v if np.ndim(v) == 2 else np.broadcast_to(v, len(p.V)) for n, v in x.items()})
        f.monta(Z)


_base = A.materiais


def materiais():
    _base()
    A.materia.couro("capa_brasa", "#3A2820", "#28201B", "#110D0B", "#76563C", (.46, .70), fenda=True)
    folha_queimada()
    madeira()


A.materiais = materiais


# --------------------------------------------------------------------------
# 1. Varinha: um galho que ficou na lareira
# --------------------------------------------------------------------------
GALHO = [(0, 0, -70), (0, 0, 30), (.6, .3, 80), (-1.6, 1.2, 135), (1.6, 2.4, 190), (3.4, .6, 240), (1.4, -1.0, 296)]    # quase direita
FUSO = ((-70, 4), (-68, 8), (-62, 10.2), (-56, 9.6), (-52.5, 7.4), (-49, 9.4), (-44, 10), (-20, 11.4), (6, 11.6), (30, 9.8), (38, 8.6), (42, 8.0), (45, 10.2), (49, 10.2), (52, 7.6), (56, 8.6),
        (60, 7.6), (100, 6.9), (180, 5.4), (250, 3.8), (292, 2.2), (296, 1.0))                                            # z, raio: punho torneado e haste a afinar


@peca
def vara():
    """Uma peça só de madeira: punho torneado com caneluras de goiva, haste com veios e nós rasos."""
    from scipy.spatial import cKDTree
    c = curva(np.array(GALHO, float), .7)
    t = cKDTree(c)

    def f(P):
        q, j = t.query(P, workers=C.FIOS)
        z = c[j, 2]
        g = np.arctan2(P[:, 1], P[:, 0])
        so = np.clip((z + 44) / 6, 0, 1) * np.clip((34 - z) / 10, 0, 1)
        d = q.astype(np.float32) - np.interp(z, *zip(*FUSO)) + so * 1.3 * np.abs(np.cos(4 * g + z / 26)) ** 6
        no = np.exp(-((z - 118) / 5) ** 2) * .8 + np.exp(-((z - 203) / 4) ** 2) * .6                      # nós do ramo
        h = np.clip((z - 60) / 60, 0, 1)
        d = d - no + h * (.45 * ruido(P, (5, 5, 30), 81) + .9 * np.clip(1 - np.abs(ruido(P, (7, 7, 44), 83)) / .16, 0, 1) * np.clip((z - 120) / 120, 0, 1))
        return d * .9 + .12 * ruido(P, 5, 82)
    return f, quinas(f, 1.2), (-16, -16, -74), (18, 18, 300), .62


def madeira(nome="madeira_varinha"):
    """Madeira escura encerada pela mão; `carvao` (0 a 1) = quanto queimou; `racha` = por onde se vê a brasa."""
    s = No(nome)
    loc, q, su = s.atr("loc", True), s.atr("quina"), s.atr("dentro")
    n1, n2, n3 = s.ruido(loc, 40, 5, .6, (1, 1, .12)), s.ruido(loc, 150, 6, .7, (1, 1, .07)), s.ruido(loc, 70, 5, .7)
    c = s.mix(s.faixa(n1, .32, .68), rgba("#6A3F22"), rgba("#3E2212"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .47, .60), .85), c, rgba("#22120A"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(s.mat("ADD", q, s.mat("SUBTRACT", n3, .5)), .45, 1.0), .6), c, rgba("#94683F"))
    c = s.mix(s.mat("MULTIPLY", su, .8), c, rgba("#170C07"))
    k = s.faixa(s.mat("ADD", s.atr("carvao"), s.mat("MULTIPLY", s.mat("SUBTRACT", n1, .5), 1.1)), .30, .62)
    c = s.mix(k, c, s.mix(s.faixa(n3, .52, .70), rgba("#14110F"), rgba("#4A443F")))
    b = s.n("Bump", e={"Strength": .8, "Distance": .002, "Height": s.mat("ADD", n2, s.mat("MULTIPLY", n3, .4))}).outputs[0]
    p = s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": s.mat("ADD", s.faixa(n3, .3, .7, .40, .58), s.mat("MULTIPLY", k, .27)), "Normal": b, "Specular IOR Level": .4})
    x = s.mat("MULTIPLY", s.atr("racha"), s.faixa(n3, .34, .60, .45, 1.0))
    e = s.n("Emission", e={"Color": s.mix(s.faixa(x, .10, .55), rgba("#8E1804"), s.mix(s.faixa(x, .45, .95), rgba("#F0560E"), rgba("#FFB040"))), "Strength": s.mat("MULTIPLY", s.faixa(x, .05, .85), 2.7)})
    e.name = "FOGO"
    return s.fim(s.n("AddShader", e={0: p, 1: e}))


def varinha():
    c = Conjunto()
    g = vara()
    z = g.V[:, 2]
    fen = np.clip(1 - np.abs(ruido(g.V, (7, 7, 44), 83)) / .19, 0, 1) * np.clip((z - 130) / 110, 0, 1)
    c.poe(g, "madeira_varinha", carvao=np.clip((z - 95) / 130, 0, 1), racha=np.maximum(fen, np.clip((z - 258) / 32, 0, 1)))
    c.poe(bate([(6, -55), (8.4, -55), (8.8, -52.5), (8.4, -50), (6, -50)], .6, .12, .5, 62), "cobre")        # um anel fino, assente no rebaixo
    c.lume = A3(1.4, -1.0, 290)
    return c


# --------------------------------------------------------------------------
# 2. Orbe: um sol a apagar
# --------------------------------------------------------------------------
RO, NP = 104., 48
VIRA = giro((0, 0, 1), 150) @ giro((1, 0, 0), 62)                       # o lado da crosta que fica para a frente: nenhuma cara


def _centros():
    k = np.arange(NP) + .5
    fi, te = np.arccos(1 - 2 * k / NP), math.pi * (1 + 5 ** .5) * k
    n = np.stack([np.cos(te) * np.sin(fi), np.sin(te) * np.sin(fi), np.cos(fi)], 1)
    return unit(n + np.random.default_rng(7).normal(0, .17, n.shape))


@peca
def casca(k):
    """Uma placa da crosta: a fatia da esfera mais perto do centro k, com as beiras partidas."""
    n = _centros()

    def f(P):
        r = np.linalg.norm(P, axis=1)
        u = P / np.maximum(r, 1)[:, None]
        x = u @ n.T.astype(np.float32)
        meu = x[:, k].copy()
        x[:, k] = -9
        d = (x.max(1) - meu) * RO * .75 + 1.2 + 2.6 * ruido(P, 16, 91)
        return smax(smax(d, r - RO + 3.0 * ruido(P, 34, 92) + 1.5 * ruido(P, 13, 93), 5), RO - 21 - r, 3)
    c = n[k] * RO
    lo, hi = np.maximum(c - 74, -RO - 10), np.minimum(c + 74, RO + 10)
    return f, quinas(f, 3), tuple(lo), tuple(hi), 1.8


@peca
def miolo():
    def f(P):
        return np.linalg.norm(P, axis=1) - (RO - 17) + 5 * ruido(P, 26, 94)
    return f, quinas(f, 4), (-RO,) * 3, (RO,) * 3, 2.4


def arco(r, g0, g1, larg, gros, sem):
    """Aro de cobre partido: g0 a g1 em graus."""
    q = np.radians(np.linspace(g0, g1, 22))
    pts = np.c_[r * np.cos(q), r * np.sin(q), 0 * q]
    c = curva(pts, 1.5)
    fora = unit(c * [1, 1, 0])

    from scipy.spatial import cKDTree
    t = cKDTree(c)
    T = unit(np.gradient(c, axis=0))
    larg_ = larg * np.interp(np.linspace(0, 1, len(c)), (0, .12, .88, 1), (.35, 1, 1, .5))

    @peca
    def aro(r, g0, g1, larg, gros, sem):
        def f(P):
            _, j = t.query(P, workers=C.FIOS)
            e = P - c[j]
            q = np.stack([np.abs(e[:, 2]) - larg_[j] / 2, np.abs((e * fora[j]).sum(1)) - gros / 2, np.abs((e * T[j]).sum(1)) - 1.5], 1) + 1.8
            return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - 1.8 + 1.5 * ruido(P, 24, sem)
        m = r + 12
        return f, quinas(f, 2.5), (-m, -m, -larg), (m, m, larg), 1.8
    return aro(r, g0, g1, larg, gros, sem)


def orbe():
    c = Conjunto()
    m = miolo()
    c.poe(m, "carvao_aceso", racha=np.clip(.74 + .5 * ruido(m.V, 30, 95), .35, 1))
    n = _centros()
    rg = np.random.default_rng(11)
    for k in range(NP):
        q = casca(k)
        r = np.linalg.norm(q.V, axis=1)
        ra = np.clip((RO - 8 - r) / 9, 0, 1) * .95                          # por dentro e nas beiras, quente
        solta = VIRA @ n[k] @ unit(A3(.62, -.30, .72))                             # de um lado a crosta já largou
        fuga = 3 + 3 * rg.random() + (24 + 26 * rg.random() if solta > .80 else 9 if solta > .5 else 0)
        R = giro(rg.normal(size=3), rg.uniform(8, 20) if solta > .80 else 2)
        p = n[k] * RO
        c.poe(q, "carvao_aceso", VIRA @ R, VIRA @ (p - R @ p + n[k] * fuga), racha=ra)
    for i, (g, h, e) in enumerate(((30, 28, .42), (205, -34, .34), (150, 46, .30), (330, -8, .26))):      # lascas soltas em órbita
        q = casca(3 + 5 * i)
        o = roda(0, 1, g) @ A3(162, 0, h)
        R = giro(rg.normal(size=3), rg.uniform(20, 160))
        c.poe(Ba.Placa((q.V - q.V.mean(0)) * e, q.N, q.F, q.quina, q.dentro), "carvao_aceso", R, o, racha=.35 + .3 * q.dentro)
    A1 = giro((0, 1, 0), 24) @ giro((1, 0, 0), 16)
    a = arco(143, -210, 62, 26, 6, 96)
    c.poe(a, "cobre", A1)
    for g in (-196, -140, -84, -28, 40):
        d = giro((0, 0, 1), g) @ A3(1, 0, 0)
        c.poe(rebite(A1 @ (d * 146), A1 @ d, 6.5, 5), "ferro")
    c.poe(arco(130, 100, 350, 13, 5, 97), "cobre", giro((0, 1, 0), -58) @ giro((1, 0, 0), 30))
    c.lume = A3(0, 0, 62)
    return c


# --------------------------------------------------------------------------
# 3. Livro: abre em leque e arde pelas pontas
# --------------------------------------------------------------------------
CL, CA, ABRE = 212., 268., 66.                                         # largura e altura da capa, graus de cada capa a contar do prumo


def _orla(u, v, sem, larg):
    """mm até à orla queimada de uma folha; negativo fora."""
    v2 = np.asarray(v, float)
    f = larg * (.80 + .16 * np.sin(v2 / 47 + sem * 1.7) + .10 * np.sin(v2 / 21 + sem * 2.9))
    return np.minimum(np.minimum(f - u, CA / 2 - 10 - v2 + 4 * np.sin(u / 17 + sem)), CA / 2 - 10 + v2 + 4 * np.sin(u / 23 + sem * 2))


def folha_de(graus, sem, larg=196., enrola_=22., raiz=(0, 0)):
    """Folha presa ao lombo que sobe, verga para fora e se enrola na ponta queimada."""
    U, W = np.meshgrid(np.linspace(0, larg * 1.08, 60), np.linspace(-CA / 2 + 4, CA / 2 - 4, 70), indexing="ij")
    an = np.radians(graus * np.clip(U / 70, 0, 1) ** .7 + enrola_ * (U / larg) ** 2.2 * (1 + .5 * np.sin(W / 60 + sem)) * (1 if graus >= 0 else -1))
    du = larg * 1.08 / 59
    x, z = np.cumsum(np.sin(an) * du, 0) - np.sin(an) * du, np.cumsum(np.cos(an) * du, 0) - np.cos(an) * du
    P = np.stack([x + raiz[0] + 2.5 * np.sin(W / 34 + sem) * U / larg, W, z + raiz[1]], -1)
    N = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
    F = Ba.grelha(*U.shape, False)
    F = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
    n = U.size
    p = Ba.Placa(P.reshape(-1, 3).astype(np.float32), N.reshape(-1, 3).astype(np.float32), F, np.zeros(n, np.float32), np.zeros(n, np.float32))
    return p, dict(beira=_orla(U, W, sem, larg).ravel(), tela=np.stack([U.ravel() + 311 * sem, W.ravel(), 0 * U.ravel()], 1) / 1000)


@peca
def capa(lado):
    """Couro queimado sobre tábua: X = da lombada para fora, Y = altura, Z = grossura. O canto de cima ardeu."""
    def f(P):
        q = np.stack([np.abs(P[:, 0] - CL / 2) - CL / 2 + 9, np.abs(P[:, 1]) - CA / 2 + 9], 1)
        d = np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - 9
        for x, y, r in ((CL + 8, lado * CA / 2 + 6, 74), (CL + 14, lado * 30, 33), (CL * .55, lado * CA / 2 + 20, 38)):
            d = smax(d, r + 9 * ruido(P * [1, 1, 0], 24, 101) - np.hypot(P[:, 0] - x, P[:, 1] - y), 4)
        return smax(d, np.abs(P[:, 2]) - 5.5 + .8 * ruido(P, 30, 102), 3)
    return f, quinas(f, 3), (-6, -CA / 2 - 6, -10), (CL + 8, CA / 2 + 6, 10), 2.0


@peca
def cantoneira(lado):
    """Canto de cobre que abraça a capa por fora e por dentro, no canto que não ardeu."""
    def f(P):
        a, b = CL + 4 - P[:, 0], CA / 2 + 4 - lado * P[:, 1]
        d = smax(np.maximum(-a, -b), np.minimum(np.maximum(a - 22, b - 84), np.maximum(b - 22, a - 78)), 3)
        d = np.minimum(d, np.maximum(np.maximum(-a, -b), (a + b - 52) * .7))
        return smax(d, np.abs(P[:, 2]) - 8.5 + .9 * ruido(P, 16, 108), 2.5)
    y = lado * CA / 2
    return f, quinas(f, 2.5), (CL - 86, min(y, y - lado * 92) - 8, -11), (CL + 8, max(y, y - lado * 92) + 8, 11), 1.7


def livro():
    c = Conjunto()
    for s in (1, -1):
        k = capa(-s)                                                       # à direita ardeu o canto de cá, à esquerda o de lá
        g = math.radians(ABRE)
        R = np.stack([A3(s * math.sin(g), 0, math.cos(g)), A3(0, 1, 0), np.cross(A3(s * math.sin(g), 0, math.cos(g)), A3(0, 1, 0))], 1)
        o = A3(s * 15, 0, 2)
        orla = np.minimum.reduce([np.hypot(k.V[:, 0] - x, k.V[:, 1] - y) - r for x, y, r in ((CL + 8, -s * CA / 2 + 6, 74), (CL + 14, -s * 30, 33), (CL * .55, -s * CA / 2 + 20, 38))])
        c.poe(k, "capa_brasa", R, o, carvao=np.clip(1 - orla / 46, 0, 1), fenda=np.clip(1.15 - orla / 20, 0, 1))
        baixo = -1 if (R @ A3(0, 0, 1))[2] > 0 else 1                       # a face de fora
        c.poe(cantoneira(s), "cobre", R, o)
        for x, y in ((CL - 14, 14), (CL - 14, 62), (CL - 58, 14)):
            for f in (-1, 1):
                c.poe(rebite(R @ A3(x, s * (CA / 2 - y), 9 * f) + o, R @ A3(0, 0, f), 5, 4), "ferro")
        for y in (92, 8, -74):                                             # três dobradiças de porta de forno, em cobre
            L = (172, 142, 104)[(92, 8, -74).index(y)]
            b = barra([(-4, y, baixo * 8), (L * .5, y, baixo * 9), (L, y, baixo * 8.5)], (30, 27, 22, 25, 9), (6, 6, 5), (0, 0, 1), 103)
            c.poe(b, "cobre", R, o)
            for x in (L * .28, L * .56, L * .84):
                c.poe(rebite(R @ A3(x, y, baixo * 12) + o, R @ A3(0, 0, baixo), 6, 5), "ferro")
        c.poe(bate([(0, -3), (13, -3), (13, 3), (0, 3)], 1.5, .3, 1.4, 104), "ferro", R, R @ A3(CL * .74, 40, baixo * 8) + o)
        q = np.linspace(0, 2 * math.pi, 20, endpoint=False)
        c.poe(tubo(np.c_[CL * .74 + 21 * np.cos(q), 22 + 21 * np.sin(q), 0 * q + baixo * 12], 4.2, 10, fechado=True, quina=.5), "ferro", R, o)      # argola de porta
        for i in range(8):                                                 # o maço deitado em cada capa
            p, x = folha_de(s * (ABRE - 5 - 2.6 * i), 20 + i + (9 if s > 0 else 0), 192 - 3 * i, 2, (s * (12 - i), 7 + i))
            c.poe(p, "folha_queimada", **x)
    for i, g in enumerate((-41, -30, -18, -7, 5, 15, 27, 39)):              # as soltas, em leque
        p, x = folha_de(g, 3 + i, (176, 200, 186, 210, 196, 214, 182, 190)[i], (16, 26, 12, 20, 16, 24, 14, 24)[i], (g * .12, 12))
        c.poe(p, "folha_queimada", **x)
    c.poe(bate([(0, -CA / 2 + 4), (19, -CA / 2 + 4), (21, 0), (19, CA / 2 - 4), (0, CA / 2 - 4)], 4, 1.0, 2.0, 105), "couro_queimado", giro((1, 0, 0), -90))
    for y in (92, 8, -74):
        c.poe(bate([(14, y - 13), (23, y - 13), (25, y), (23, y + 13), (14, y + 13)], 2, .9, 1.8, 106), "cobre", giro((1, 0, 0), -90))
    c.lume = A3(0, 0, 96)
    return c


# --------------------------------------------------------------------------
# 4. Cajado: a forquilha aberta, um braço comprido e outro partido
# --------------------------------------------------------------------------
BRACOS = {
    "alto": ([(0, 0, 540), (-70, 4, 612), (-196, 12, 690), (-296, 8, 810), (-326, -2, 960), (-272, -10, 1110), (-168, -12, 1216)], (40, 46, 46, 42, 34, 25, 9)),
    "partido": ([(0, 0, 540), (80, -4, 606), (188, -8, 640), (284, -4, 716), (322, 4, 806)], (40, 46, 43, 35, 25)),
    "ramo": ([(-300, 6, 830), (-372, 14, 896), (-398, 10, 968)], (26, 17, 5))}
CEPO, RC = (-8, 0, 792), 104.
CABECA = .86                                                            # a cabeça inteira, à medida do corpo dela


def _rachas(P):
    a = 1 - np.abs(ruido(P, (30, 30, 80), 61)) / .17
    b = 1 - np.abs(ruido(P, (44, 44, 26), 62)) / .12
    perto = np.clip(1.25 - np.linalg.norm(P - Ba.v3(CEPO), axis=1) / 380, 0, 1)
    topo = np.exp(-(np.linalg.norm(P - Ba.v3((322, 4, 806)), axis=1) / 70) ** 2)
    return np.clip(np.maximum(a, .85 * b), 0, 1) * np.clip(.32 + 1.1 * ruido(P, 70, 63) + .75 * perto + topo, 0, 1)


@peca
def forquilha():
    from scipy.spatial import cKDTree
    eixos = []
    for pts, ra in BRACOS.values():
        c = curva(np.array(pts, float), 3.0)
        u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(pts, float), axis=0), axis=1))]
        w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        eixos.append((cKDTree(c), np.interp(w / w[-1], u / u[-1], ra)))

    def f(P):
        d = cap(P, (0, 0, 455), (0, 0, 560), 30, 42)
        for t, ra in eixos:
            q, j = t.query(P, workers=C.FIOS)
            d = smin(d, (q - ra[j]).astype(np.float32), 24)
        return d + 4.0 * ruido(P, (30, 30, 80), 64) + 2.2 * ruido(P, 22, 65) + 6.0 * _rachas(P) ** .8
    return f, quinas(f, 4), (-425, -75, 440), (365, 75, 1236), 2.6


@peca
def cepo():
    rg = np.random.default_rng(5)
    n = unit(rg.normal(size=(18, 3)))
    d0 = RC * rg.uniform(.80, 1.0, 18)

    def f(P):
        q = P - Ba.v3(CEPO)
        d = smax((q @ n.T - d0).max(1), np.linalg.norm(q * [1, 1, .84], axis=1) - RC, 8) + 3.0 * ruido(P, 30, 71)
        return d + 6.0 * np.clip(1 - np.abs(ruido(P, (24, 24, 36), 72)) / .22, 0, 1)
    k = RC * 1.3
    return f, quinas(f, 4), (CEPO[0] - k, -k, CEPO[2] - k), (CEPO[0] + k, k, CEPO[2] + k), 2.3


def cajado():
    c = Conjunto()
    c.poe(pau(-860, 110, 14.5, 15, 3, 3.0, 2.0), "tabua")
    c.poe(pau(90, 490, 16, 28, 5, 6.0, 2.2), "tabua")
    for z in (0, -430):
        c.poe(enrola(z - 88, z + 88, 15.5, 16., 6), "correia")
    for z in (98, -98, -332, -528):
        c.poe(bate([(12, z - 8), (22, z - 8), (25, z), (22, z + 8), (12, z + 8)], 3, .5, 1.7, 40), "cobre")
    c.poe(bate([(0, -940), (7, -934), (20, -888), (28, -872), (28, -838), (23, -806), (15, -804), (0, -804)], 3, 1.2, 1.9, 41), "ferro")
    c.poe(bate([(18, 350), (30, 350), (36, 366), (34, 392), (39, 450), (52, 512), (58, 530), (58, 556), (46, 558), (18, 450)], 2.5, 2.2, 2.2, 45), "cobre")
    cravos(c, 57, 543, 6, 20, raio=7)
    c, cabo = Conjunto(), c
    p = forquilha()
    dentro = np.clip(1.5 - np.linalg.norm(p.V - Ba.v3(CEPO), axis=1) / (RC * 1.25), 0, 1)
    c.poe(p, "carvao_aceso", racha=np.maximum(np.clip(_rachas(p.V) * 1.4, 0, 1), dentro))
    q = cepo()
    c.poe(q, "carvao_aceso", racha=np.clip(.46 + .7 * np.clip(1 - np.abs(ruido(q.V, (24, 24, 36), 72)) / .42, 0, 1), 0, 1))
    for g in (62, 118, 242, 298):
        c.poe(barra([(48, 0, 540), (78, 0, 625), (114, 0, 720), (116, 0, 810), (86, 0, 890), (62, 0, 918)], (32, 32, 30, 28, 21, 9), (13, 13, 13, 12, 11, 7), (1, 0, .05), 50 + g), "ferro", roda(0, 1, g), (CEPO[0], 0, 0))
    for n, i in (("alto", 3), ("alto", 5), ("partido", 3)):
        pts, ra = BRACOS[n]
        a, d = A3(*pts[i]), unit(A3(*pts[i + 1]) - A3(*pts[i - 1]))
        c.poe(bate([(ra[i] - 7, -22), (ra[i] + 5, -22), (ra[i] + 8, -15), (ra[i] + 6, 15), (ra[i] + 3, 22), (ra[i] - 7, 22)], 2.5, 1.8, 2.0, 44), "cobre", para(d), a)
    cabo.mais(c, np.eye(3) * CABECA, (0, 0, 540 * (1 - CABECA)))
    cabo.lume = A3(CEPO[0] * CABECA, 0, 540 + 322 * CABECA)
    return cabo


ARMAS = dict(varinha=varinha, orbe=orbe, livro=livro, cajado=cajado)


# --------------------------------------------------------------------------
# Fotografias
# --------------------------------------------------------------------------
A.ARMAS.update(ARMAS)
A.LUME.update(varinha=(.022, .080, 1.2), orbe=(.120, .27, 9.), livro=(.105, .30, 6.), cajado=(.185, .48, 13.))
A.QUADRO.update(varinha=((0, 0, .125), .50), orbe=((0, 0, .06), .86), livro=((0, 0, .10), 1.10), cajado=((-.02, 0, .14), 2.56))
A.PERTO.update(varinha=.20, orbe=.37, livro=.46, cajado=.92)
A.GIRA.update(varinha=17, orbe=0, livro=0, cajado=8)


def risco(ponta):
    """O traço que a ponta da varinha deixa no ar: nasce nela e afina para trás do gesto. É efeito, não é a varinha."""
    p = np.array([(0, 0, 0, .017), (-.10, -.01, .02, .024), (-.205, -.01, -.05, .028), (-.275, .0, -.19, .027), (-.275, .01, -.35, .022), (-.20, .02, -.49, .014), (-.10, .03, -.57, .004)])
    P3b.solto(Z, ponta, [p.tolist()], 7, .0032, [((-.14, 0, 0), 2.4), ((-.27, 0, -.25), 2.0)], rastro=True, torce=(.010, .009, .005), solta=.14, come=.36)
    pts = np.array([ponta + q[:3] for q in p[1:]])
    Vv, F, at = Fo.faulhas(pts, 26, 5, .20, (0, 0, 0), .02)
    Z.malha("fig_faulha", Vv, F, "faulha", at)


def solo(nome, trab, k, am, quais):
    """Como na primeira volta; o orbe e o livro têm vista própria."""
    Z.limpar()
    materiais()
    R = giro((0, 1, 0), A.GIRA[nome]) @ giro((0, 0, 1), {"livro": 24, "orbe": 0}.get(nome, 0))
    c = ARMAS[nome]()
    c.monta(R)
    A.acende(nome, c, R, np.zeros(3), .0016 if nome == "varinha" else .0025)
    al, h = A.QUADRO[nome]
    el = dict(livro=24, orbe=10).get(nome, 6)
    if "solo" in quais:
        al = R @ A3(*al)
        A.luzes_solo(1.0, al)
        Z.camera(Z.Vector(tuple(al)) + Z.orbita(0, el, 6), tuple(al), fov=math.degrees(2 * math.atan(h / 12)))
        K.bate(Z, trab / f"solo_{nome}.png", (int(900 * k), int(1900 * k)), am, .30)
    if "perto" in quais:
        p = R @ (c.lume / 1000) + A3(*dict(varinha=(-.012, 0, -.050), orbe=(0, 0, -.04), livro=(0, 0, .02), cajado=(-.05, 0, .02))[nome])
        A.luzes_solo(1.0, p)
        Z.camera(Z.Vector(tuple(p)) + Z.orbita(-14, max(el, 14), 6), tuple(p), fov=math.degrees(2 * math.atan(A.PERTO[nome] / 12)))
        K.bate(Z, trab / f"perto_{nome}.png", (int(660 * k), int(840 * k)), am, .30)


POSTO = {}


PEGA = [-85.3, -2.2, -30.5, 32.0, -5.8, 5.0, 8.0, 5.0, 25.0, 30.0, 48.2, 75.0, 86.5, 38.2, 90.0, 41.7, 15.0, 18.7, 30.0, 0.0, 0.0]                                                          # origem da varinha na mão (mm), rumo (graus), dedos e polegar


def empunha(e, punho, rumo, costas, cotovelo):
    """Pega de varinha: polegar ao comprido, indicador quase esticado, os outros três à volta do punho. A varinha segue o antebraço."""
    x = PEGA
    th, fi = math.radians(x[3]), math.radians(x[4])
    d = A3(-math.cos(th) * math.cos(fi), -math.sin(th) * math.cos(fi), math.sin(fi))
    H = quadro(rumo, costas) @ quadro(d, (0, 0, 1)).T
    e.braco("Right", punho, cotovelo, H)
    e.dedos("Right", dict(Index=x[5:8], Middle=x[8:11], Ring=x[11:14], Pinky=x[14:17]), x[17:21])
    ante = unit(e.p["RightHand"] - e.p["RightForeArm"])
    print("[pega] varinha e antebraço: %.0f graus; punho dobra %.0f" % tuple(math.degrees(math.acos(ante @ v)) for v in (unit(rumo), H @ A3(-1, 0, 0))))
    return para(unit(rumo), (1, 0, 0)), e.p["RightHand"] + H @ (A3(*x[:3]) / 1000)


def pose(nome):
    def f(e):
        poses.desenho(e)
        if nome == "varinha":
            POSTO[nome] = empunha(e, A3(-.41, -.33, 1.19), (-.51, -.69, .51), (-.52, .79, .34), (.24, -.07, -.97))
        elif nome == "lancar":
            e.ombro("Right", 12, 3)
            POSTO[nome] = empunha(e, A3(-.40, -.51, 1.29), (-.29, -.95, .14), (-.79, .41, .46), (.53, .36, -.77))
        elif nome == "orbe":
            palma = e.leva("RightHand", e.h0("RightHand") + A3(-.095, 0, -.045))
            POSTO[nome] = np.eye(3), palma + A3(-.012, -.010, .196)
        elif nome == "livro":
            H = B.quadro_mao((-.06, -.96, .10), (.06, .16, .98), "Left")
            e.braco("Left", A3(.36, -.30, 1.13), (.65, .6, -.5), H)
            e.dedos("Left", (6, 14, 10), (10, 14, 10, 14), 10)
            o = e.leva("LeftHand", e.h0("LeftHand") + A3(.085, 0, -.046))
            H = e.R["LeftHand"]
            POSTO[nome] = np.stack([-H[:, 1], -H[:, 0], -H[:, 2]], 1), o
        else:
            a, d = A3(-.19, -.34, 1.22), unit(A3(-.46, -.10, .88))
            A.pega(e, "Right", a, d, (-.7, .5, -.4), .020)
            A.pega(e, "Left", a - d * .43, d, (.8, .45, -.2), .020)
            POSTO[nome] = para(d, (1, 0, 0)), a
        poses.pano(e)
        poses.tranca(e, (6, 4, 0))
        POSTO["e"] = e
    return f


def sem_acoes(trab):
    """Cópia do `.glb` pintado sem as animações, para a pose mandar."""
    b = (AQUI.parent / "bruxa-do-fogo.glb").read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    j.pop("animations", None)
    t = json.dumps(j).encode()
    t += b" " * (-len(t) % 4)
    r = b[20 + n:]
    arq = trab / "bruxa_parada.glb"
    arq.write_bytes(struct.pack("<4sII", b"glTF", 2, 20 + len(t) + len(r)) + struct.pack("<I4s", len(t), b"JSON") + t + r)
    return arq


def cena(nome, trab, cel=.003):
    Z.limpar()
    Z.NEVOA = K.NEVOA
    materiais()
    ma, arm, _ = V.poe(pose(nome), "cheia", arquivo=sem_acoes(trab))
    dep = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ma.evaluated_get(dep), preserve_all_data_layers=True, depsgraph=dep)
    o = bpy.data.objects.new("fig_bruxa", me)
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = ma.matrix_world.copy()
    for x in (ma, arm):
        bpy.data.objects.remove(x, do_unlink=True)
    e, (R, t) = POSTO["e"], POSTO[nome]
    arma = "varinha" if nome == "lancar" else nome
    c = ARMAS[arma]()
    c.monta(R, t)
    A.acende(arma, c, R, t, .0018 if arma == "varinha" else cel)
    if arma == "varinha":
        risco(R @ (c.lume / 1000) + t)
    if nome == "livro":
        palma = e.leva("RightHand", e.h0("RightHand") + A3(-.095, 0, -.045))
        Fo.acende(Z, palma + A3(0, 0, .03), np.eye(3), [[(x * .6, y * .6, z, r * .62) for x, y, z, r in q] for q in Fo.TOCHA], 12, 1.75, 11., K.LUME, cel, (-.3, 0), 16, 1.2)
    for l, alto, longe, sem, w in (("Left", .27, 1.15, 5, 5.0), ("Right", .15, .85, 14, 3.0)):
        k = 1 if l == "Left" else -1
        h = e.leva(l + "Foot", A3(k * .180, .030, .024))
        P3b.solto(Z, h, P3b.lume_do_pe(alto, longe), sem, cel, [((0, .12, .10), w), ((k * .12, -.05, .05), w * .3), ((-k * .11, -.12, .05), w * .25)], torce=(.013, .011, .006), solta=.12, come=.40)
    bpy.context.view_layer.update()
    return e, R, t


DEDOS = ((60, 10), (12, 50))                                             # os dois lados da mão da varinha: (volta, altura)
VISTA = dict(lancar=(-58, (-.22, -.24, 1.22), 1.30), varinha=(14, (-.27, 0, .92), 2.40), orbe=(16, (-.13, 0, .92), 2.10), livro=(4, (.05, 0, .94), 2.14), cajado=(8, (-.26, 0, 1.18), 2.74))


def na_mao(nome, trab, k, am, quais):
    e, R, t = cena(nome, trab)
    P3b.chao(Z)
    az, al, h = VISTA[nome]
    if "mao" in quais:
        A.luz(az)
        Z.camera(Z.Vector(al) + Z.orbita(az, 5, 9.5), al, fov=math.degrees(2 * math.atan(h / 19)))
        K.bate(Z, trab / f"mao_{nome}.png", (int(1900 * k), int(1300 * k)) if nome == "lancar" else (int(1160 * k), int(1900 * k)), am, .30)
    if "jogo" in quais:
        for q, a in (("jf", az), ("jc", 180 + az)):
            A.luz(a, 1.12)
            al_ = (dict(varinha=-.16, orbe=-.08, livro=.06, cajado=-.20)[nome], 0, 1.0)
            Z.camera(Z.Vector(al_) + Z.orbita(a, 42, 14), al_, fov=11.0)
            K.bate(Z, trab / f"{q}_{nome}.png", (int(660 * k), int(840 * k)), am, .25)
    if "pega" in quais:
        l = "Left" if nome == "livro" else "Right"
        p = e.leva(l + "Hand", e.h0(l + "Hand") + A3(.07 if l == "Left" else -.07, 0, -.02))
        v = nome == "varinha"
        if v:
            p = R @ A3(0, 0, .045) + t
            for o in [o for o in bpy.data.objects if "rastro" in o]:        # o risco taparia os dedos
                bpy.data.objects.remove(o, do_unlink=True)
        for a, el in DEDOS if v else ((-35, 10), (60, 10)):
            A.luz(a)
            Z.camera(Z.Vector(tuple(p)) + Z.orbita(a, el, 6), tuple(p), fov=3.0 if v else 4.4)
            K.bate(Z, trab / f"pega_{nome}_{a}.png", (int(940 * k), int(940 * k)), am, .30)


VIZ = dict(v_varinha="kits/glb/arma_varinha_t1.glb", v_livro="kits/glb/arma_grimorio_t1.glb", v_cajado="props/cajado.glb")


def vizinho(n, trab, k, am):
    """As armas do Venâncio, só para comparar, com a mesma luz. As duas primeiras vêm deitadas, como na mão dele em T-pose."""
    Z.limpar()
    materiais()
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(PERS / "venancio-cardo" / VIZ[n]))
    novos = [o for o in bpy.data.objects if o not in antes]
    ms = [o for o in novos if o.type == "MESH" and o.name.split(".")[0] in ("arma_varinha_t1", "arma_grimorio_t1") or o.type == "MESH" and n == "v_cajado"]
    bpy.context.view_layer.update()
    for o in ms:
        W = o.matrix_world.copy()
        if n == "v_varinha":                                               # de pé, pelo eixo mais comprido
            p = np.array([W @ v.co for v in o.data.vertices])
            d = np.linalg.svd(p - p.mean(0), full_matrices=False)[2][0]
            W = Z.Vector(tuple(d if d[1] < 0 else -d)).rotation_difference(Z.Vector((0, 0, 1))).to_matrix().to_4x4() @ W
        elif n == "v_livro":                                               # com as folhas para cima
            W = Z.Matrix.Rotation(math.pi, 4, "Y") @ W
        o.modifiers.clear()
        o.parent = None
        o.matrix_world = W
    for o in novos:
        if o not in ms:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    q = np.vstack([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in ms])
    al, d = (q.min(0) + q.max(0)) / 2, np.ptp(q, 0)
    az, el = {"v_livro": (90, 45), "v_varinha": (0, 6)}.get(n, (0 if d[0] > d[1] else 90, 6))
    h = float(max(d)) * (1.15 if n != "v_livro" else 2.3)
    A.luzes_solo(1.0, al)
    Z.camera(Z.Vector(tuple(al)) + Z.orbita(az, el, 6), tuple(al), fov=math.degrees(2 * math.atan(h / 12)))
    Z.render(trab / f"solo_{n}.png", (int(900 * k), int(1900 * k)), am, .30)


def mini(arq):
    """A arma inteira em 64 px."""
    from PIL import Image
    from scipy import ndimage as ndi
    im = Image.open(arq).convert("RGB")
    a = np.asarray(im).astype(float)
    f = np.median(a[:, :6], axis=1, keepdims=True)
    l, _ = ndi.label(ndi.binary_dilation(np.abs(a - f).max(-1) > 26, iterations=4))
    y, x = np.nonzero(l == 1 + np.argmax(np.bincount(l.ravel())[1:]))
    cy, cx, h = (y.min() + y.max()) / 2, (x.min() + x.max()) / 2, int(max(np.ptp(y), np.ptp(x)) * 1.04 + 2)
    fu = Image.new("RGB", (h, h), tuple(int(v) for v in f.mean((0, 1))))
    fu.paste(im, (int(h / 2 - cx), int(h / 2 - cy)))
    return fu.resize((64, 64), Image.LANCZOS)


TEXTO = dict(
    varinha=("1. Varinha", "Varinha de bruxo clássica: uma peça só de madeira, fina, com punho torneado. Queimou até virar brasa na ponta. O risco de fogo no ar aparece no feitiço.", "Mão direita · 0,37 m · segura nos dedos, com o polegar ao comprido"),
    orbe=("2. Orbe", "Um sol a apagar. A crosta abre em placas, há lascas à volta e dois aros de cobre partidos. Flutua sobre a palma.", "Mão direita · bola de 0,21 m, 0,32 m com aros e lascas"),
    livro=("3. Livro", "As páginas abrem em leque e ardem pelas pontas sem acabar. Capa de couro com dobradiças de porta de forno.", "Mão esquerda · capa 0,27 × 0,21 m, aberto 0,43 m"),
    cajado=("4. Cajado", "A forquilha queimada, agora mais aberta: um braço comprido, outro partido, e o cepo em brasa preso no meio.", "Duas mãos · 2,07 m · cabeça 0,64 m de largo"))


def folha(trab):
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
            b.paste(Fl.recorta(Image.open(trab / f"{n}.png").convert("RGB"), w, alt), (x, 0))
            if nomes:
                ImageDraw.Draw(b).text((x, alt + 6), nomes[i], font=Fl.letra(24), fill=cinza)
            x += w + G
        blocos.append(b)

    def quadros(ims, nomes, z):
        """Imagens de 64 px ampliadas z vezes, sem alisar."""
        n, w = len(ims), 64 * z
        v = (util - n * w) // (n - 1)
        b = Image.new("RGB", (L, w + 48), fundo)
        for i, (q, t) in enumerate(zip(ims, nomes)):
            b.paste(q.resize((w, w), Image.NEAREST), (M + i * (w + v), 0))
            ImageDraw.Draw(b).text((M + i * (w + v), w + 6), t, font=Fl.letra(22), fill=cinza)
        blocos.append(b)
    texto("Bruxa do Fogo: as armas de maga", 54, claro, 20)
    texto("Desenho para escolher. Ainda não é o modelo do jogo.", 28, cinza)
    for n in NOMES:
        t, d, m = TEXTO[n]
        texto(t, 52, claro, 26)
        texto(d, 30, cinza)
        texto(m, 26, lar)
        a = 390
        fila((f"solo_{n}", f"mao_{n}"), (a, util - a - G), 770)
        if n == "varinha":
            w = (util - G) // 2
            fila([f"pega_varinha_{q}" for q, _ in DEDOS], (w, w), 340, ("Como ela segura", "Vista de cima"))
            fila(("mao_lancar",), (util,), 620, ("Lançando, de braço estendido",))
        w = (util - 2 * G) // 3
        fila((f"perto_{n}", f"jf_{n}", f"jc_{n}"), (w, w, w), 385 if n == "cajado" else 285, ("De perto", "No jogo, de frente", "No jogo, de costas"))
    texto("Em miniatura: as dela e as do Venâncio", 38, claro, 26)
    quadros([mini(trab / f"solo_{n}.png") for n in (*NOMES, *VIZ)], ("Varinha", "Orbe", "Livro", "Cajado", "Dele", "Dele", "Dele"), 2)
    texto("Ela inteira, bem pequena", 38, claro, 10)
    ps = []
    for n in NOMES:
        im = Image.open(trab / f"jf_{n}.png").convert("RGB")
        ps.append(im.crop((0, (im.height - im.width) // 2, im.width, (im.height + im.width) // 2)).resize((64, 64), Image.LANCZOS))
    quadros(ps, ("Varinha", "Orbe", "Livro", "Cajado"), 2)
    T = Image.new("RGB", (L, sum(x.height for x in blocos) + M), fundo)
    y = 0
    for x in blocos:
        T.paste(x, (0, y))
        y += x.height
    print("[armas]", T.size)
    Fl.grava(T, AQUI / "armas_2.jpg", 3.2e6)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--trab", required=True)
    a.add_argument("--so", nargs="*", default=NOMES)
    a.add_argument("--que", nargs="*", default=["solo", "perto", "mao", "pega", "jogo", "mini", "folha"])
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
        if n == "varinha" and "mao" in a.que:
            na_mao("lancar", trab, a.k, a.am, ["mao"])
    if "mini" in a.que:
        for n in VIZ:
            vizinho(n, trab, a.k, a.am)
    if "folha" in a.que:
        folha(trab)


if __name__ == "__main__":
    main()
