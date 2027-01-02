"""As armas do Caçador Sombrio, em conceito: arco (A e B), adagas, besta de mão (A e B) e armadilhas, cada uma com o seu suporte.

    CACADOR_TRAB=<pasta> python3 armas.py --trab <pasta> --glb <cópia do .glb> [--so arco_a ...] [--que solo perto mao pega jogo folha] [--k .5] [--am 16]

Cada arma nasce em mm, com a origem no meio da pega. Arco: +Z ao longo do arco, o alvo para -Y, a corda do lado +Y. Adagas: +Z para a
ponta, o fio para +X. Besta: dispara para -Y, +Z para cima. Armadilhas: assentes em Z 0. Os suportes nascem no descanso do corpo, à
volta da boca de cada um. As mãos fecham-se sozinhas sobre a pega (`Mao`). O corpo vem de uma cópia do `.glb`, só para ler.
"""
import argparse
import json
import math
import pathlib
import re
import struct
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

import esqueleto as E  # noqa: E402  (põe os caminhos)
import base as Ba  # noqa: E402
import couros  # noqa: E402
import palco as P  # noqa: E402
import poses  # noqa: E402
import bpy  # noqa: E402
from base import C, Placa, curva, forma, liso, peca, rebite, ruido, smax, smin, tubo  # noqa: E402
from cena import No, rgba  # noqa: E402
from esqueleto import A3, giro, unit  # noqa: E402
from forja import fivela, linha  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

Z, K, B = P.Z, P.K, E.B
Ba.MODULOS += ("armas", "__main__")
NOMES = ("arco_a", "arco_b", "adagas", "besta_a", "besta_b", "armadilhas")
I3 = np.eye(3)


# --------------------------------------------------------------------------
# Ferramentas
# --------------------------------------------------------------------------
class Conjunto:
    """Peças por material, no referencial da arma (mm), que vão inteiras a qualquer lugar."""

    def __init__(s):
        s.l = []

    def poe(s, p, mat, R=I3, t=(0, 0, 0), **extra):
        for q in p if isinstance(p, (list, tuple)) else [p]:
            s.l.append((Placa((q.V @ np.asarray(R).T + t).astype(np.float32), (q.N @ np.asarray(R).T).astype(np.float32), q.F, q.quina, q.dentro), mat, extra, q.V))
        return s

    def mais(s, o, R=I3, t=(0, 0, 0)):
        for p, m, x, V in o.l:
            s.poe(p, m, R, t, **x)
            s.l[-1] = (*s.l[-1][:3], V)
        return s

    def caixa(s):
        V = np.vstack([p.V for p, *_ in s.l])
        return V.min(0), V.max(0)

    def monta(s, R=I3, t=(0, 0, 0)):
        """R, t (m): arma -> mundo. O grão dos materiais fica no referencial em que cada peça nasceu."""
        f = Ba.Figura(None)
        for p, m, x, V in s.l:
            f._junta(p.V / 1000. @ np.asarray(R).T + t, p.N @ np.asarray(R).T, p, m, None, False,
                     {"loc": V / 1000. + f.rg.uniform(-9, 9, 3), **{n: np.broadcast_to(v, len(p.V)) for n, v in x.items()}})
        f.monta(Z)


def quinas(f, e=2.5):
    """Aresta viva (claro gasto) e fundo (sujo), lidos da curvatura do próprio campo."""
    def q(P):
        l = (sum(f(P + Ba.v3(d)) + f(P - Ba.v3(d)) for d in np.eye(3) * e) - 6 * f(P)) / e
        return np.clip((l - .25) / 1.1, 0, 1), np.clip((-l - .5) / 1.6, 0, .8)
    return q


def para(d, ref=(0, 1, 0)):
    """Giro que leva +Z para d, com o X o mais perto possível de ref."""
    z = unit(np.asarray(d, float))
    x = np.asarray(ref, float)
    x = unit(x - z * (x @ z))
    return np.stack([x, np.cross(z, x), z], 1)


def deita(v):
    """Giro que põe uma peça recortada no plano XZ (grossura em Y) virada para v."""
    y = unit(np.asarray(v, float))
    z = unit(A3(0, 0, 1) - y * y[2]) if abs(y[2]) < .95 else A3(0, 1, 0)
    return np.stack([np.cross(y, z), y, z], 1)


LADO = giro((0, 0, 1), 90)                                             # recorte XZ -> perfil YZ


@peca
def talha(pol, esp, r=3.0, chanfro=2.0, mossa=.4, sem=0, vox=1.4, ramo=None, bojo=0.0):
    """Recorte no plano XZ com `esp` de grossura em Y. ramo = (x0, z0, z1, meia largura, fundo): galho de teixo lavrado nas duas faces."""
    p = np.array(pol, float)

    def f(P):
        x, z = P[:, 0], P[:, 2]
        d2 = forma(x, z, pol, r)
        h = esp / 2 + bojo * (1 - np.exp(np.minimum(d2, 0) / 14))
        if ramo:
            x0, z0, z1, w, fu = ramo
            t = (z - z0) / (z1 - z0)
            u = np.abs(x - x0)
            lar = w * np.sqrt(np.clip(1 - np.clip(t, 0, 1) ** 2.2, 0, 1)) * (t > 0) * (t < 1)
            fo = np.cos((z - .75 * u) * 2 * math.pi / 8.5) * liso(0, 2.5, lar - u) * liso(.6, 2.4, u)
            h = h + fu * (fo * .7 + .8 * np.exp(-(u / 1.3) ** 2) * (t > -.05) * (t < 1.02))
        return smax(d2, np.abs(P[:, 1]) - h, chanfro) + mossa * ruido(P, 18, sem)
    m = esp / 2 + bojo + 4
    return f, quinas(f), (p[:, 0].min() - 3, -m, p[:, 1].min() - 3), (p[:, 0].max() + 3, m, p[:, 1].max() + 3), vox


@peca
def torno(pol, r=2.0, mossa=.5, vox=1.3, sem=0, sulcos=0, esc=14):
    """Peça de torno: pol = contorno fechado em (raio, altura). sulcos = regos ao comprido, como no chifre de veado."""
    p = np.array(pol, float)

    def f(P):
        q = np.hypot(P[:, 0], P[:, 1])
        d = forma(q, P[:, 2], pol, r) + mossa * ruido(P, esc, sem)
        if sulcos:
            d = d + 1.5 * np.clip(1 - np.abs(ruido(P, (6, 6, 46), 40 + sem)) / .5, 0, 1) * liso(3, 9, q)
        return d
    m = p[:, 0].max() + 5
    return f, quinas(f), (-m, -m, p[:, 1].min() - 5), (m, m, p[:, 1].max() + 5), vox


@peca
def enrola(z0, z1, rx, ry, passo=11.0, sem=0):
    """Tira de couro enrolada em espiral numa pega oval."""
    def f(P):
        a = np.arctan2(P[:, 1], P[:, 0]) / (2 * math.pi)
        u = (P[:, 2] / passo - a) % 1.0
        q = np.sqrt((P[:, 0] / rx) ** 2 + (P[:, 1] / ry) ** 2)
        g = np.sqrt((P[:, 0] / rx ** 2) ** 2 + (P[:, 1] / ry ** 2) ** 2) + 1e-6
        d = q * (q - 1) / g - (1.5 * u - 1.5 * np.exp(-(np.minimum(u, 1 - u) / .08) ** 2)) + .25 * ruido(P, 9, sem)
        return smax(d, np.abs(P[:, 2] - (z0 + z1) / 2) - (z1 - z0) / 2, 2)
    m = max(rx, ry) + 5
    return f, quinas(f, 1.6), (-m, -m, z0 - 3), (m, m, z1 + 3), 1.1


@peca
def barra(pts, larg, gros, fora=(1, 0, 0), sem=0, vox=1.4, mossa=.4):
    """Barra chata pela curva; larg e gros podem variar ao longo dela."""
    c = curva(np.asarray(pts, float), .8)
    s = np.linspace(0, 1, len(c))
    L, G = (np.interp(s, np.linspace(0, 1, len(np.atleast_1d(v))), np.atleast_1d(v)) for v in (larg, gros))
    T = unit(Ba.ndi.gaussian_filter1d(np.gradient(c, axis=0), 5, axis=0, mode="nearest"))
    N = np.asarray(fora, float) - T * (T @ np.asarray(fora, float))[:, None]
    N = unit(N)
    B = np.cross(T, N)
    t = cKDTree(c)

    def f(P):
        _, j = t.query(P, workers=C.FIOS)
        e = P - c[j]
        q = np.stack([np.abs((e * B[j]).sum(1)) - L[j] / 2, np.abs((e * N[j]).sum(1)) - G[j] / 2, np.abs((e * T[j]).sum(1)) - 1.0], 1) + 1.2
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - 1.2 + mossa * ruido(P, 16, sem)
    m = L.max() / 2 + 6
    return f, quinas(f, 2.0), tuple(c.min(0) - m), tuple(c.max(0) + m), vox


def cose(c, pts, n, dist=15., comp=9., r=1.05, mat="linha"):
    """Pesponto de selaria: pontos de 9 mm a cada 15, pousados na linha `pts`; n = para onde olha a face."""
    p = curva(np.asarray(pts, float), 1.0)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    k = max(int(s[-1] // dist), 1)
    n = unit(np.asarray(n, float))
    for i in range(k):
        a, b = ((i + .5) * s[-1] / k + q for q in (-comp / 2, comp / 2))
        q = np.stack([np.interp((a, (a + b) / 2, b), s, p[:, j]) for j in range(3)], 1)
        c.poe(tubo(q + np.outer((-.5, .5, -.5), n), (.7 * r, r, .7 * r), 8, 1.5, quina=.3), mat)


def argola(c, o, n, r, fio, mat="ferro", estica=1.0, ref=(0, 0, 1)):
    q = np.linspace(0, 2 * math.pi, 18, endpoint=False)
    M = para(n, ref)
    c.poe(tubo(np.c_[r * estica * np.cos(q), r * np.sin(q), 0 * q] @ M.T + o, fio, 10, 1.5, fechado=True, quina=.5), mat)


@peca
def fuso(comp, larg, esp=2.4):
    """O corte do luar: um fuso, o traço da marca das costas."""
    k, w = comp / 2, larg / 2
    pol = [(-k, 0), (-k * .35, -w), (k * .45, -w * .8), (k, 0), (k * .45, w * .8), (-k * .35, w)]

    def f(P):
        return smax(forma(P[:, 2], P[:, 0], pol, .4), np.abs(P[:, 1]) - esp / 2, .5)
    return f, quinas(f, 1.0), (-w - 2, -esp, -k - 2), (w + 2, esp, k + 2), .5


def corte(c, o, n, ao_longo, comp=30., larg=7.):
    """Um corte de luar com a beira em prata. É o único acento de cada arma."""
    z = unit(np.asarray(ao_longo, float))
    y = np.asarray(n, float)
    y = unit(y - z * (z @ y))
    R = np.stack([np.cross(y, z), y, z], 1)
    o = np.asarray(o, float)
    c.poe(fuso(comp + 6.5, larg + 4.6, 2.0), "ferro", R, o)
    p = fuso(comp, larg, 2.0)
    d = np.clip(1 - np.abs(p.V[:, 0]) / (larg * .42), 0, 1) * np.clip((comp / 2 - np.abs(p.V[:, 2])) / 5, 0, 1)
    c.poe(p, "luz_arma", R, o + y * .7, fundo=d)


# --------------------------------------------------------------------------
# Matéria que o corpo ainda não tinha
# --------------------------------------------------------------------------
def teixo_de_arco(nome="teixo_arco"):
    """Teixo rachado ao fio e encerado: cerne castanho-vermelho, alburno claro nas costas do arco (`alburno`, 0 a 1)."""
    s = No(nome)
    loc, q, a = s.atr("loc", True), s.atr("quina"), s.atr("alburno")
    n1, n2 = s.ruido(loc, 30, 5, .62, (1, 1, .10)), s.ruido(loc, 130, 6, .7, (1, 1, .06))
    n3, n4 = s.ruido(loc, 16, 6, .7), s.ruido(loc, 70, 5, .7)
    cer = s.mix(s.faixa(n1, .34, .66), rgba("#544031"), rgba("#392B24"))
    cer = s.mix(s.mat("MULTIPLY", s.faixa(n2, .48, .62), .7), cer, rgba("#241A17"))
    alb = s.mix(s.faixa(n1, .34, .66), rgba("#A08A6C"), rgba("#7D664E"))
    alb = s.mix(s.mat("MULTIPLY", s.faixa(n2, .50, .64), .55), alb, rgba("#57432F"))
    c = s.mix(s.faixa(s.mat("ADD", a, s.mat("MULTIPLY", s.mat("SUBTRACT", n1, .5), .16)), .40, .60), cer, alb)
    c = s.mix(s.mat("MULTIPLY", s.faixa(n3, .54, .74), .5), c, rgba("#33221C"))                         # mão e chuva
    c = s.mix(s.mat("MULTIPLY", s.faixa(s.mat("ADD", q, s.mat("MULTIPLY", s.mat("SUBTRACT", n4, .5), 1.6)), .5, 1.05), .6), c, rgba("#B79C7C"))
    c = s.mix(s.faixa(couros._ao(s, .02), .9, .3, 0, .85), c, rgba("#1C1210"))
    h = s.mat("ADD", s.mat("MULTIPLY", n2, 1.2), s.mat("MULTIPLY", n4, .5))
    b = s.n("Bump", e={"Strength": .55, "Distance": .002, "Height": h}).outputs[0]
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": s.faixa(n3, .3, .7, .40, .62), "Normal": b, "Specular IOR Level": .42}))


def luz_de_arma(nome="luz_arma"):
    """O luar da marca das costas, à escala de um corte de 3 a 5 cm: miolo claro, violeta junto à parede."""
    s = No(nome)
    d = s.atr("fundo")
    c = s.mix(s.faixa(d, .0, .45), rgba("#5D4E7E"), s.mix(s.faixa(d, .40, .85), rgba("#9F90BC"), s.mix(s.faixa(d, .80, 1.1), rgba(couros.LUAR), rgba("#F5F3FA"))))
    e = s.n("Emission", e={"Color": c, "Strength": s.faixa(d, .0, .8, .55, 1.15)})
    e.name = "LUAR"
    return s.fim(e)


def lamina_ferro(nome="lamina"):
    """Aço escuro de forja com o fio amolado à pedra (`fio`, 0 a 1)."""
    s = No(nome)
    loc, q, fi = s.atr("loc", True), s.atr("quina"), s.atr("fio")
    n1, n2, n3 = s.ruido(loc, 20, 6, .66), s.ruido(loc, 70, 6, .7), s.ruido(loc, 300, 4, .7, (1, 1, .08))
    c = s.mix(s.faixa(n1, .36, .64), rgba("#5E5C61"), rgba("#3E3C42"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .52, .72), .6), c, rgba("#2C282B"))
    g = s.faixa(s.mat("ADD", q, s.mat("MULTIPLY", s.mat("SUBTRACT", n2, .5), 1.8)), .5, 1.0)
    c = s.mix(s.mat("MULTIPLY", g, .8), c, rgba("#A9A6AA"))
    f = s.faixa(s.mat("ADD", fi, s.mat("MULTIPLY", s.mat("SUBTRACT", n2, .5), .5)), .35, .70)
    c = s.mix(f, c, s.mix(s.faixa(n3, .35, .65), rgba("#C9C6CC"), rgba("#98959C")))
    c = s.mix(s.mat("MULTIPLY", s.atr("dentro"), .8), c, rgba("#151214"))
    h = s.mat("ADD", s.mat("MULTIPLY", n2, .9), s.mat("MULTIPLY", n3, .5))
    b = s.n("Bump", e={"Strength": .35, "Distance": .0015, "Height": h}).outputs[0]
    r = s.mat("SUBTRACT", s.faixa(n1, .3, .7, .36, .54), s.mat("MULTIPLY", f, .10))
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Metallic": .92}))


def materiais():
    couros.materiais()
    teixo_de_arco()
    luz_de_arma()
    couros.chifre("chifre_arma", "#93826B", "#6E5D4B", "#4B3D32")
    lamina_ferro()
    Z.mat_ferro("prata_m", "#8E8B95", "#5E5B63", "#D2CFD8", (.30, .50), "#2A2528")
    couros.la("pena", "#57535A", "#3A373D", "#242227", "#8D8992", 900., .05)
    couros.la("pena_clara", "#A4A1AB", "#827E87", "#57535A", "#C2BFC8", 900., .05)
    couros.la("corda", "#A8977C", "#85745C", "#57483A", "#C2B192", 1400., .05)


# --------------------------------------------------------------------------
# 1. Arco
# --------------------------------------------------------------------------
# por braço: comprimento (mm), rumo de descanso (mm ao longo, radianos para o lado da corda), onde verga, meia grossura, meia largura, onde prende a corda
ARCOS = dict(
    longo=dict(L=930., rumo=((0, 0), (110, .01), (380, .17), (700, .36), (800, .38), (850, .22), (890, -.45), (930, -1.05)), verga=((0, 0), (120, 0), (300, .8), (700, 1), (800, .3), (930, 0)),
               a=((0, 16.5), (60, 16.5), (120, 18), (500, 14.5), (800, 10.5), (860, 9.5), (930, 1.5)), b=((0, 15), (60, 15.5), (130, 22), (500, 18.5), (800, 11.5), (860, 10), (930, 1.5)), corda=838.),
    recurvo=dict(L=742., rumo=((0, 0), (52, -.05), (105, -.58), (190, -.40), (300, .26), (430, .84), (520, .98), (572, .62), (610, .10), (742, -.10)),
                 verga=((0, 0), (110, 0), (200, .9), (440, 1), (540, .2), (742, 0)),
                 a=((0, 16.5), (55, 16.5), (110, 15), (180, 10), (440, 8), (540, 10.5), (620, 13), (700, 10), (742, 3)), b=((0, 14), (55, 15), (110, 17), (210, 24), (430, 21), (540, 14), (620, 8.5), (700, 7.5), (742, 3)), corda=706.))


def _eixo(nome, k=0.0):
    """Braço de cima no plano YZ: (pontos, rumo, s) a cada mm, vergado de k."""
    a = ARCOS[nome]
    s = np.arange(0, a["L"] + 1)
    r = Ba.ndi.gaussian_filter1d(np.interp(s, *zip(*a["rumo"])), 16, mode="nearest")
    w = np.interp(s, *zip(*a["verga"]))
    r = r - r[0] + k * np.cumsum(w) / w.sum()
    return np.c_[0 * s, np.cumsum(np.sin(r)), np.cumsum(np.cos(r))], r, s


def puxado(nome, puxa):
    """(k, y da corda na mão): k que deixa a corda com o mesmo comprimento quando é puxada até `puxa` mm do meio da pega."""
    i = int(ARCOS[nome]["corda"])
    meia = _eixo(nome)[0][i, 2]                                         # em descanso a corda é uma reta a prumo
    y0 = _eixo(nome)[0][i, 1]
    if puxa <= y0 + 1:
        return 0.0, y0
    lo, hi = 0.0, 2.6
    for _ in range(40):
        k = (lo + hi) / 2
        p = _eixo(nome, k)[0][i]
        lo, hi = (lo, k) if math.hypot(p[1] - puxa, p[2]) < meia else (k, hi)
    return round(k, 4), puxa


@peca
def braco_arco(nome, k, lado, s0, s1, dn=(-9., 9.), cresce=0.0, fios=0.0, sem=0, vox=1.5, nos=0):
    """Um troço do braço do arco, de s0 a s1 mm. dn = que fatia da grossura (negativo = costas, -Y); cresce = mm por fora da madeira."""
    a = ARCOS[nome]
    c, r, s = _eixo(nome, k)
    c, r, s = c[s0:s1 + 1] * [1, 1, lado], r[s0:s1 + 1], s[s0:s1 + 1]
    N = np.c_[0 * r, np.cos(r), -np.sin(r) * lado]                       # para o lado da corda
    T = np.c_[0 * r, np.sin(r), np.cos(r) * lado]
    ga, gb = np.interp(s, *zip(*a["a"])) + cresce, np.interp(s, *zip(*a["b"])) + cresce
    t = cKDTree(c)

    def f(P):
        _, j = t.query(P, workers=C.FIOS)
        e = P - c[j]
        x, y, z = e[:, 0], (e * N[j]).sum(1), (e * T[j]).sum(1)
        g, b = ga[j], gb[j]
        y2 = np.where(y < 0, y * 1.0, y)
        p = 2.4
        q = ((np.abs(y2) / g) ** p + (np.abs(x) / b) ** p) ** (1 / p)
        d = (q - 1) * np.minimum(g, b)
        d = smax(d, -y - g * .80, 2.0)                                   # costas mais chatas: secção em D
        d = smax(smax(d, y - dn[1], 1.2), dn[0] - y, 1.2)
        d = d + .35 * ruido(P, (10, 10, 60), 11 + sem) + .25 * ruido(P, 9, 12 + sem)
        for i in range(nos):                                             # nós do ramo, deixados mais altos pelo arqueiro
            n = c[int(len(c) * (.24 + .21 * i + .05 * math.sin(7 * i + lado + sem)))] + N[0] * -8 + [9 * math.sin(3 * i + sem + lado), 0, 0]
            d = smin(d, np.linalg.norm((P - Ba.v3(n)) / Ba.v3((1, 1, 1.9)), axis=1) - 7.5, 9)
        if fios:
            d = d + .5 * np.cos(s[j] * 2 * math.pi / fios)
        return smax(d, np.abs(z) - 1.0, .8)
    m = max(ga.max(), gb.max()) + 8
    return f, quinas(f, 2.0), tuple(c.min(0) - m), tuple(c.max(0) + m), vox


def _alburno(p, nome, k, lado):
    """Claro do lado das costas, a um terço da grossura, como no teixo verdadeiro."""
    c, r, s = _eixo(nome, k)
    c = c * [1, 1, lado]
    _, j = cKDTree(c).query(p.V)
    y = ((p.V - c[j]) * np.c_[0 * r, np.cos(r), -np.sin(r) * lado][j]).sum(1)
    return np.clip(.5 - (y + .58 * np.interp(s[j], *zip(*ARCOS[nome]["a"]))) / 5., 0, 1)


NOCK = 56.                                                              # a flecha encaixa um pouco acima do meio da corda


def corda(c, nome, k, y):
    """Corda de linho: reta em descanso, em V quando puxada, com o enrolado onde assenta a flecha."""
    q = _eixo(nome, k)[0]
    i = int(ARCOS[nome]["corda"])
    t, r = q[i], _eixo(nome, k)[1][i]
    n = A3(0, math.cos(r), -math.sin(r))
    a = np.interp(i, *zip(*ARCOS[nome]["a"]))
    for l in (1, -1):
        e = lambda p: p * [1, 1, l]  # noqa: E731
        o, m = e(t), A3(0, y, NOCK)
        d = unit(m - o)
        c.poe(tubo([o + d * 4, m], 1.9, 10, 12., quina=.2), "corda")
        c.poe(tubo([m, m - d * (78 - NOCK * l)], 2.7, 10, 6., quina=.6), "couro_negro")
        o = t
        b = np.interp(i, *zip(*ARCOS[nome]["b"])) + 1.2
        g = np.radians(np.linspace(0, 360, 14, endpoint=False))
        for h in (-3, 1, 5):                                             # o laço, à volta da ponta
            c.poe(tubo([e(o + A3(1, 0, 0) * b * math.cos(x) + n * (a + 1.2) * math.sin(x) - unit(np.cross(n, (1, 0, 0))) * h) for x in g], 1.8, 8, 1.5, fechado=True), "corda")


def arco_a(puxa=0.):
    """Arco comprido de um pau só de teixo, com as pontas de chifre viradas ao alvo."""
    c = Conjunto()
    k, y = puxado("longo", puxa)
    for l in (1, -1):
        p = braco_arco("longo", k, l, 0, 812, sem=l, nos=4)
        c.poe(p, "teixo_arco", alburno=_alburno(p, "longo", k, l))
        c.poe(braco_arco("longo", k, l, 788, 930, cresce=1.6, sem=3 + l, vox=1.2), "chifre_claro")
        c.poe(braco_arco("longo", k, l, 776, 806, cresce=3.0, fios=4.0, sem=5 + l, vox=1.1), "couro_negro")
        c.poe(braco_arco("longo", k, l, 62, 78, cresce=2.2, sem=6, vox=1.2), "prata_m")
        c.poe(braco_arco("longo", k, l, 300, 332, cresce=1.5, fios=4.0, sem=7, vox=1.1), "couro_negro")
    c.poe(enrola(-62, 62, 16.5, 17.5, 12., 3), "couro_castanho")
    c.poe(braco_arco("longo", k, 1, 78, 156, (-30., 30.), 1.5, sem=9, vox=1.1), "chifre_arma")          # a chapa onde passa a flecha
    for x in (1, -1):
        corte(c, (x * 22.6, 0, 124), (x, 0, 0), (0, 0, 1), 42, 9)
    corda(c, "longo", k, y)
    c.corda = y
    return c


def arco_b(puxa=0.):
    """Recurvo curto: alma de teixo, barriga de chifre, costas de couro negro cosido, cotovelos direitos."""
    c = Conjunto()
    k, y = puxado("recurvo", puxa)
    for l in (1, -1):
        p = braco_arco("recurvo", k, l, 0, 742, sem=l)
        c.poe(p, "teixo_arco", alburno=0.)
        c.poe(braco_arco("recurvo", k, l, 84, 540, (1.5, 30.), 2.0, sem=3 + l, vox=1.3), "chifre_arma")
        c.poe(braco_arco("recurvo", k, l, 84, 560, (-30., -2.5), 2.0, sem=5 + l, vox=1.3), "couro_negro")
        for a, b in ((64, 92), (196, 212), (430, 446), (536, 574)):
            c.poe(braco_arco("recurvo", k, l, a, b, (-30., 30.), 3.6, fios=3.6, sem=8, vox=1.1), "linha")
        c.poe(braco_arco("recurvo", k, l, 672, 742, (-30., 30.), 1.6, sem=9 + l, vox=1.1), "chifre_claro")
        c.poe(braco_arco("recurvo", k, l, 650, 674, (-30., 30.), 2.6, sem=6, vox=1.1), "prata_m")
    c.poe(enrola(-66, 66, 15.5, 17.5, 12., 4), "couro_castanho")
    q, r, _ = _eixo("recurvo", k)
    o, n = q[612], A3(0, math.cos(r[612]), -math.sin(r[612]))
    for x in (1, -1):
        corte(c, o + A3(x * 9.6, 0, 0), (x, 0, 0), np.cross(n, (1, 0, 0)), 40, 9)
    corda(c, "recurvo", k, y)
    c.corda = y
    return c


PONTA_FLECHA = [(0, 78), (7, 52), (14, 14), (17, -10), (8, 4), (5.5, -4), (-5.5, -4), (-8, 4), (-17, -10), (-14, 14), (-7, 52)]
PENA = [(3, 0), (12, 10), (14, 24), (12, 74), (3, 96)]


def flecha(comp=760., mat="pena"):
    """+Z é o voo; a origem é o encaixe da corda."""
    c = Conjunto()
    c.poe(tubo([(0, 0, 0), (0, 0, comp)], 4.3, 12, 20., quina=.25), "chifre_claro")
    c.poe(torno([(0, -4), (5.6, -4), (6, 2), (5.6, 18), (4.5, 22), (0, 22)], .8, .1, 1.0), "chifre_arma")
    for g in (90, 210, 330):
        c.poe(talha(PENA, 1.3, .8, .5, .15, 3, .7), "pena_clara" if g == 90 else mat, giro((0, 0, 1), g), (0, 0, 30))
    for z in (26, 128):
        c.poe(torno([(3, z), (5.3, z), (5.3, z + 9), (3, z + 9)], .6, .1, .9), "linha")
    c.poe(talha(PONTA_FLECHA, 5.0, 1.0, 1.6, .2, 5, .9), "lamina", t=(0, 0, comp + 20), fio=0.)
    p = c.l[-1][0]
    c.l[-1][2]["fio"] = np.clip(1.25 + forma(p.V[:, 0], p.V[:, 2] - comp - 20, PONTA_FLECHA, 1.0) / 4, 0, 1)
    c.poe(torno([(3, comp - 30), (5.6, comp - 30), (7, comp + 18), (5.5, comp + 30), (3, comp + 30)], 1.2, .2, 1.1), "ferro")
    return c


# --------------------------------------------------------------------------
# 2. Adagas
# --------------------------------------------------------------------------
FIO = [(17, -14), (17, 4), (16, 46), (21, 96), (29, 150), (35, 200), (36, 238), (28, 294)]
DORSO = [(28, 294), (8, 254), (-7, 212), (-16, 160), (-20, 100), (-20, 40), (-18, -14)]


@peca
def lamina():
    """Lâmina de um fio só, larga a dois terços e puxada à frente na ponta: abre, e volta a sair com o mesmo gesto."""
    pol = curva(np.array(FIO, float), 6.).tolist() + curva(np.array(DORSO, float), 6.)[1:].tolist()
    fio = curva(np.array(FIO + [(21, 285), (14, 267)], float), 4.)

    def f(P):
        x, z = P[:, 0], P[:, 2]
        d2 = forma(x, z, pol, .6)
        e = linha(x, z, fio)
        h = np.minimum(np.interp(z, (0, 60, 292), (4.4, 3.9, 2.3)), .35 + .24 * e)
        q = linha(x, z, [(-10, 52), (-9, 150), (-1, 205)])
        h = h - 1.1 * liso(4.2, 1.6, q)                                  # o sangradouro, junto ao dorso
        return smax(d2, (np.abs(P[:, 1]) - h) * .97, .5) + .12 * ruido(P, 12, 21)
    return f, quinas(f, 1.6), (-25, -8, -18), (41, 8, 300), .8


GUARDA = [(0, 5), (20, 1), (36, 8), (50, 30), (54, 34), (50, 12), (38, -8), (20, -19), (0, -21), (-16, -19), (-23, -10), (-22, 3), (-12, 4)]


def adaga():
    """Origem no meio do cabo; a ponta para +Z, o fio para +X."""
    c = Conjunto()
    z = 90.
    p = lamina()
    c.poe(p, "lamina", t=(0, 0, z), fio=np.clip(1.3 - linha(p.V[:, 0], p.V[:, 2], curva(np.array(FIO, float), 4.)) / 8.5, 0, 1))
    c.poe(talha(GUARDA, 15, 2.5, 3.0, .5, 22, 1.1), "ferro", t=(0, 0, z))
    c.poe(torno([(0, 62), (14.5, 62), (16, 66), (15.5, 72), (0, 72)], 1.5, .2, 1.0), "prata_m")
    c.poe(torno([(0, -58), (15, -58), (13.8, -30), (14.6, 5), (14, 40), (13.5, 64), (0, 64)], 2.5, .4, 1.0, 23, 1), "chifre_arma")                        # haste de veado: cabo com sulcos
    c.poe(torno([(0, -78), (12, -78), (19, -72), (24.5, -64), (23, -58), (17, -53), (12, -52), (0, -52)], 2.5, 1.0, 1.0, 24, 1, 10), "chifre_arma")  # a roseta da haste faz de punho
    c.poe(torno([(0, -82), (7, -81), (9, -77), (0, -74)], 1.5, .2, .9), "prata_m")
    for s in (1, -1):
        corte(c, (-1, s * 4.0, z + 24), (0, s, 0), (0, 0, 1), 32, 7.5)
    return c


# --------------------------------------------------------------------------
# 3. Besta de mão
# --------------------------------------------------------------------------
def noz(c, y, z):
    c.poe(torno([(0, -9), (14, -9), (14, 9), (0, 9)], 1.5, .2, 1.1, 31), "chifre_claro", giro((0, 1, 0), 90), (0, y, z - 3))
    for x in (-5.5, 5.5):
        c.poe(talha([(-7, 0), (6, 0), (2, 17), (-4, 17)], 4.5, 1.5, 1.2, .1, 32, .9), "chifre_claro", LADO, (x, y + 2, z + 1))


def virote(c, y, z, comp=172.):
    R = para((0, -1, 0), (1, 0, 0))
    o = A3(0, y, z)
    c.poe(tubo([(0, 0, 0), (0, 0, comp)], (4.8, 5.2, 4.6), 12, 12., quina=.25), "chifre_claro", R, o)
    c.poe(torno([(0, comp - 14), (6, comp - 14), (8, comp + 2), (6.5, comp + 18), (1, comp + 44), (0, comp + 44)], 1.0, .2, .9, 33), "lamina", R, o, fio=.45)
    for g in (55, 180, 305):
        c.poe(talha([(3, 0), (10, 5), (11, 30), (3, 46)], 1.2, .8, .4, .1, 3, .7), "pena_clara" if g == 180 else "pena", R @ giro((0, 0, 1), g), o + A3(0, -22, 0))


CORONHA_A = [(-268, 48), (-268, 74), (-256, 80), (-30, 80), (-8, 77), (12, 62), (24, 42), (29, 20), (28, 0), (31, -18), (38, -46), (40, -64), (26, -72), (6, -70), (-2, -52), (-8, -22), (-10, 8), (-16, 30), (-36, 42), (-120, 46)]
GATILHO = [(0, -50, 50), (0, -46, 30), (0, -38, 14), (0, -44, -2), (0, -56, -12)]


def besta_a():
    """Curta e fechada: arco de aço, coronha de teixo com chapas de ferro."""
    c = Conjunto()
    q = talha(CORONHA_A, 27, 7.0, 7.0, .4, 34, 1.3)
    c.poe(q, "teixo_arco", LADO, alburno=0.)
    c.poe(enrola(-52, 22, 15.2, 20., 11., 5), "couro_negro", para((0, -.16, .98), (1, 0, 0)), (0, 12, -2))
    c.poe(torno([(0, -12), (18, -12), (24, -4), (22, 5), (14, 9), (0, 9)], 2.5, .5, 1.1, 36), "ferro", para((0, -.25, .97), (1, 0, 0)) @ np.diag((.80, 1.12, 1)), (0, 22, -68))
    c.poe(talha([(-5, -254), (5, -254), (5, -102), (-5, -102)], 5, 1.5, 1.2, .15, 35, 1.0), "chifre_arma", giro((1, 0, 0), -90), (0, 0, 80))                # a calha do virote
    for s in (1, -1):
        c.poe(talha([(-122, 48), (-116, 84), (-94, 92), (-66, 84), (-40, 76), (-22, 62), (-40, 50), (-80, 44)], 3.6, 3., 1.4, .3, 37, 1.0), "ferro", LADO, (s * 14.2, 0, 0))
        for y, z in ((-108, 58), (-36, 62)):
            c.poe(rebite((s * 16, y, z), (s, 0, 0), 5, 4), "prata_m")
        corte(c, (s * 16.4, -72, 63), (s, 0, 0), (0, -1, .05), 38, 8)
        c.poe(rebite((s * 13.5, 0, 56), (s, 0, 0), 5.5, 4), "ferro")
    c.poe(barra([(0, -50, 82), (0, -28, 82), (0, -6, 78), (0, 11, 65), (0, 22, 47)], (17, 19, 17, 15, 10), 4, (0, .5, 1), 38, 1.1), "ferro")
    noz(c, -88, 83)
    c.poe(tubo(GATILHO, (4.6, 4.2, 3.8, 3.4), 12, 2., chato=.8, quina=.6), "ferro")
    # o arco de aço e as cintas que o prendem
    arc = [(-168, -172, 86), (-120, -208, 84), (-62, -238, 82), (0, -250, 81), (62, -238, 82), (120, -208, 84), (168, -172, 86)]
    c.poe(barra(arc, (11, 17, 22, 25, 22, 17, 11), (4.5, 6, 7.5, 9, 7.5, 6, 4.5), (0, 1, 0), 39, 1.2), "ferro")
    c.poe(talha([(-20, 44), (20, 44), (20, 66), (16, 72), (-16, 72), (-20, 66)], 30, 3., 2.5, .5, 40, 1.2), "ferro", I3, (0, -262, 0))
    for s in (1, -1):
        c.poe(tubo([(s * 15, -226, 52), (s * 21, -240, 66), (s * 22, -256, 84), (s * 12, -262, 97), (0, -256, 97)], 4.4, 10, 2., quina=.5), "couro_castanho")
        c.poe(tubo([(s * 15, -270, 56), (s * 21, -260, 70), (s * 20, -246, 86), (s * 10, -236, 97), (0, -240, 98)], 4.4, 10, 2., quina=.5), "couro_castanho")
        c.poe(tubo([(s * 166, -169, 86), (s * 5, -82, 91)], 2.1, 10, 8., quina=.3), "corda")
        for h in (-3, 1, 5):
            argola(c, A3(s * (160 - h), -176 - .7 * h, 85.6), (s * .8, .6, 0), 7.4, 1.5, "corda", .62, (0, 1, 0))
    virote(c, -96, 89, 166)
    return c


CORONHA_B = [(-300, 50), (-306, 66), (-292, 80), (-20, 80), (24, 80), (50, 64), (66, 36), (80, 2), (92, -34), (92, -58), (74, -68), (58, -54), (46, -24), (34, 2), (20, 20), (-4, 30), (-40, 36), (-150, 40)]


@peca
def corno(lado):
    """Um corno de cabrão-montês, com os anéis de crescer, aberto para os lados e revirado para o alvo na ponta."""
    pts = np.array([(6, -262, 78), (54, -272, 82), (112, -262, 88), (164, -226, 96), (196, -178, 102), (222, -146, 106), (250, -142, 110), (272, -160, 113)], float) * [lado, 1, 1]
    c = curva(pts, 1.0)
    s = np.linspace(0, 1, len(c))
    r = np.interp(s, (0, .12, .55, .9, 1), (16, 17, 12.5, 6.5, 2.0))
    t = cKDTree(c)
    T = unit(np.gradient(c, axis=0))

    def f(P):
        d, j = t.query(P, workers=C.FIOS)
        e = P - c[j]
        u = np.abs(e[:, 2]) * .22                                       # mais alto do que grosso
        an = np.abs(((j / 15.5 + .25 * np.sin(j / 23.)) % 1.0) - .5) * 2
        k = liso(1.0, .78, j / len(c))
        return d.astype(np.float32) - u - r[j] - (1.9 * k * (1 - an) ** 1.6 - .5) + .4 * ruido(P, 10, 50) + 0 * T[j][:, 0]
    return f, quinas(f, 2.0), tuple(c.min(0) - 24), tuple(c.max(0) + 24), 1.3


def besta_b():
    """Larga: dois cornos de cabrão-montês fazem o arco, e a coronha corre inteira até à mão."""
    c = Conjunto()
    c.poe(talha(CORONHA_B, 29, 8.0, 8.0, .5, 51, 1.3), "teixo_arco", LADO, alburno=0.)
    d = unit(A3(0, -.36, .93))
    c.poe(enrola(-46, 34, 15.8, 19.5, 11., 6), "couro_castanho", para(d, (1, 0, 0)), (0, 62, -8))
    c.poe(talha([(70, -36), (96, -32), (98, -62), (76, -76), (54, -64)], 33, 6., 6., .5, 52, 1.2), "chifre_claro", LADO)
    c.poe(talha([(-5, -284), (5, -284), (5, -92), (-5, -92)], 5, 1.5, 1.2, .15, 35, 1.0), "chifre_arma", giro((1, 0, 0), -90), (0, 0, 80))
    noz(c, -78, 83)
    for s in (1, -1):
        c.poe(corno(s), "chifre_arma")
        c.poe(talha([(-104, 48), (-100, 80), (-82, 90), (-58, 80), (-40, 60), (-60, 46)], 3.4, 3., 1.4, .3, 53, 1.0), "ferro", LADO, (s * 15, 0, 0))
        c.poe(rebite((s * 17, -90, 58), (s, 0, 0), 5, 4), "prata_m")
        c.poe(tubo([(s * 232, -146, 107), (s * 5, -72, 91)], 2.1, 10, 8., quina=.3), "corda")
        for h in (-3, 1, 5):
            argola(c, A3(s * (232 + h), -146, 107), (s, .05, 0), 10.4, 1.5, "corda", 1.0, (0, 1, 0))
        c.poe(talha([(-4, 52), (30, 54), (40, 66), (40, 92), (24, 100), (-4, 102)], 44, 5., 4., .8, 54, 1.3), "ferro", np.diag((s, 1, 1)) if s > 0 else giro((0, 0, 1), 180), (0, -264, 0))
        for z in (62, 92):
            c.poe(rebite((s * 28, -287, z), (0, -1, 0), 4.5, 4), "prata_m")
        corte(c, (s * 15.6, 6, 56), (s, 0, 0), (0, -1, .12), 44, 9)
    c.poe(tubo([(0, -46, 44), (0, -42, 26), (0, -34, 10), (0, -42, -8), (0, -54, -16)], (4.6, 4.2, 3.8, 3.4), 12, 2., chato=.8, quina=.6), "ferro")
    virote(c, -88, 90, 196)
    return c


# --------------------------------------------------------------------------
# 4. Armadilhas
# --------------------------------------------------------------------------
RQ = 112.                                                               # raio das queixadas
DENTE = [(-9, -3), (9, -3), (8, 12), (0, 40), (-8, 12)]


def queixada(lado, graus):
    """Meia-lua de ferro com dentes em folha de teixo. graus = 0 deitada no chão, 90 a prumo."""
    c = Conjunto()
    q = np.radians(np.linspace(0, 180, 15))
    pts = np.c_[RQ * np.cos(q), RQ * .94 * np.sin(q) + 7, 0 * q]
    pts[[0, -1], 1] = 0
    c.poe(barra(pts, (20, 20, 23, 20, 20), (9, 10, 11, 10, 9), (0, 1, .0001), 60, 1.3, .6), "ferro")
    for i, g in enumerate(np.linspace(20, 160, 8) + (0 if lado > 0 else 10)):
        if g > 166:
            continue
        a = math.radians(g)
        o = A3((RQ - 2) * math.cos(a), (RQ - 2) * .94 * math.sin(a) + 7, 6)
        p = talha(DENTE, 6.5, 1.0, 1.8, .2, 61 + i % 3, .9)
        c.poe(p, "lamina", np.stack([A3(-math.sin(a), math.cos(a), 0), -A3(math.cos(a), math.sin(a), 0), A3(0, 0, 1)], 1), o, fio=np.clip((p.V[:, 2] - 12) / 26, 0, .9))
    out = Conjunto()
    R = giro((0, 0, 1), 0 if lado > 0 else 180) @ giro((1, 0, 0), graus)
    out.mais(c, R, (0, lado * 5 if graus < 45 else lado * 4, 24))
    return out


def mola(aberta, dobra=0.):
    """Mola em V, em X positivo: dois braços de folha e o olho que aperta as queixadas."""
    c = Conjunto()
    h = 12. if aberta else 46.
    x0, x1 = RQ - 6, RQ + 104
    c.poe(barra([(x0, 0, 5), (x0 + 50, 0, 4), (x1 - 12, 0, 5), (x1, 0, 12), (x1 - 8, 0, 20), (x0 + 60, 0, 14 + h * .62), (x0 + 26, 0, 17 + h * .86)], (26, 31, 34, 34, 34, 31, 26), (6, 6, 6.5, 7, 6.5, 6, 6), (0, 0, 1), 62, 1.3), "ferro")
    q = np.linspace(0, 2 * math.pi, 18, endpoint=False)
    c.poe(tubo(np.c_[x0 + 10 + 20 * np.cos(q), 19 * np.sin(q), 18 + h * .92 - 2 * np.cos(q)], 5.0, 12, 2., chato=.7, ref=(0, 0, 1), fechado=True, quina=.6), "ferro")
    o = Conjunto()
    p = A3(RQ, 0, 0)
    R = giro((0, 0, 1), dobra)
    return o.mais(c, R, p - R @ p)


def armadilha(aberta=True, dobra=0., corrente=True):
    c = Conjunto()
    c.poe(barra([(-RQ - 12, 0, 5), (0, 0, 5), (RQ + 12, 0, 5)], (22, 28, 22), 6, (0, 0, 1), 63, 1.4), "ferro")
    for s in (1, -1):
        c.poe(talha([(-9, 0), (9, 0), (8, 24), (0, 34), (-8, 24)], 6, 2., 1.5, .3, 64, 1.1), "ferro", LADO, (s * (RQ + 7), 0, 4))
        c.poe(rebite((s * (RQ + 10), 0, 24), (s, 0, 0), 5.5, 5), "prata_m")
        c.mais(queixada(s, 4 if aberta else 86))
        m = mola(aberta, s * dobra)
        c.mais(m, I3 if s > 0 else giro((0, 0, 1), 180))
    v = .98 if aberta else .36
    c.poe(barra([(0, -RQ * .5 * v, 5), (0, 0, 7), (0, RQ * v, 5)], (16, 22, 18), 5, (0, 0, 1), 65, 1.3), "ferro")
    if aberta:                                                             # o prato que se pisa, o gancho que o prende e o corte do luar
        c.poe(torno([(0, 20), (34, 20), (37, 23), (35, 27), (0, 25)], 1.5, .4, 1.1, 66), "chifre_arma")
        c.poe(torno([(33, 18), (38.5, 18), (39.5, 23), (38.5, 28.5), (34, 28)], 1.2, .2, 1.0, 67), "prata_m")
        c.poe(torno([(0, 4), (8, 4), (6, 20), (0, 20)], 1.5, .2, 1.2, 68), "ferro")
        corte(c, (0, 0, 27), (0, 0, 1), (.55, .83, 0), 44, 10)
        c.poe(barra([(0, RQ + 14, 5), (0, RQ + 15, 22), (0, RQ + 9, 37), (0, RQ - 14, 36), (0, 60, 32), (0, 32, 29)], (13, 13, 12, 10, 8, 6), 4.5, (0, .3, 1), 69, 1.1), "ferro")
    else:
        c.poe(torno([(0, 12), (22, 12), (24, 15), (22, 18), (0, 17)], 1.5, .4, 1.1, 66), "chifre_arma")
        corte(c, (0, 0, 18.5), (0, 0, 1), (.55, .83, 0), 30, 7)
    if corrente:
        for i in range(5):
            o = A3(-RQ - 120 - i * 27, -4 * math.sin(i * 1.7), 6)
            argola(c, o, giro((1, 0, 0), 20 + 70 * (i % 2)) @ A3(0, 0, 1), 9.5, 3.0, "ferro", 1.9, (1, .1 * math.cos(i * 2.), 0))
        argola(c, A3(-RQ - 276, 4, 6), (0, .1, 1), 24, 4.2)
    return c


# --------------------------------------------------------------------------
# Suportes, no descanso do corpo (mm). k = lado: +1 esquerda dele, -1 direita
# --------------------------------------------------------------------------
@peca
def estojo(pol, esp, fundo=.55, r=10., sem=0, ramo=None, vox=1.5):
    """Estojo de couro cosido em dois panos, com bojo: recorte em YZ, grossura em X. Oco na boca."""
    p = np.array(pol, float)
    topo = p[:, 1].max()

    def f(P):
        y, z = P[:, 1], P[:, 2]
        d2 = forma(y, z, pol, r)
        h = 2.6 + (esp / 2 - 2.6) * np.clip(-d2 / (esp * fundo), 0, 1) ** .55
        x = np.abs(P[:, 0]) - h + .6 * ruido(P, (40, 26, 26), sem) * liso(0, 12, -d2)
        if ramo:
            y0, z0, z1, w, fu = ramo
            t = (z - z0) / (z1 - z0)
            u = np.abs(y - y0)
            lar = w * np.sqrt(np.clip(1 - np.clip(t, 0, 1) ** 2.2, 0, 1)) * (t > 0) * (t < 1)
            x = x - fu * (.7 * np.cos((z - .75 * u) * 2 * math.pi / 9.5) * liso(0, 2.5, lar - u) * liso(.6, 2.4, u) + .8 * np.exp(-(u / 1.5) ** 2) * (t > -.04) * (t < 1.02))
        d = smax(d2, x, 1.5)
        oco = np.maximum(np.maximum(x + 3.2, d2 + 9), (topo - 60) - z)
        return smax(d, -oco, 1.0) + .25 * ruido(P, 12, 1 + sem)
    m = esp / 2 + 5
    return f, quinas(f, 2.0), (-m, p[:, 0].min() - 4, p[:, 1].min() - 4), (m, p[:, 0].max() + 4, topo + 4), vox


def _costura(c, p, esp, pol, k, dentro=8., abre=True):
    """Pesponto pela face de fora do estojo, à distância `dentro` da beira, assente no couro."""
    a = np.array(pol, float)
    ctr = a.mean(0)
    q = np.vstack([np.linspace(u, v, max(int(np.linalg.norm(v - u) / 2), 2), endpoint=False) for u, v in zip(a, np.roll(a, -1, 0))])
    q = q + unit(ctr - q) * dentro
    q = q[q[:, 1] < a[:, 1].max() - 12] if abre else q
    cima = p.V[np.sign(p.V[:, 0]) == k]
    _, j = cKDTree(cima[:, 1:]).query(q, k=6)
    x = np.abs(cima[:, 0][j]).max(1)
    v = np.linalg.norm(np.diff(q, axis=0), axis=1)
    i = int(np.argmax(v)) + 1 if abre and v.max() > 10 else 0            # começa do lado de lá da boca
    o = np.r_[np.arange(i, len(q)), np.arange(0, i)]
    cose(c, np.c_[k * (x + .2), q][o], (k, 0, 0))


def tira(c, pts, larg=24., fora=(1, 0, 0), mat="couro_castanho", prende=True):
    p = barra(pts, larg, 4.0, fora, 70, 1.3)
    c.poe(p, mat)
    return p


def _pendura(c, k, boca, y0, sobe=74., larg=26.):
    """Tira que sai do cinto largo, por fora, e desce até à boca do suporte; fivela de prata."""
    x, y, z = boca
    a, b = A3(k * 196, y0, z + sobe), A3(x - k * 10, y, z - 12)
    tira(c, [a, a + A3(k * 14, 0, -18), (a + b) / 2 + A3(k * 8, 0, 4), b], larg, (k, 0, .2))
    c.poe(fivela((a + b) / 2 + A3(k * 9, 0, 8), (k, 0, .3), b - a, larg * 1.15, 2.6), "prata_m")


ALJAVA = [(-50, 0), (50, 6), (47, -60), (40, -250), (30, -430), (10, -452), (-14, -452), (-30, -430), (-42, -250), (-50, -60)]


def aljava(k=-1):
    """Chata, de lado para a coxa; oito flechas em leque apertado."""
    c = Conjunto()
    p = estojo(ALJAVA, 50, .5, 12., 71, (2, -396, -84, 24, 1.3), 1.6)
    c.poe(p, "couro_negro")
    _costura(c, p, 50, ALJAVA, k)
    c.poe(estojo([(-53, 8), (53, 12), (51, -24), (-52, -28)], 57, .30, 6., 72), "couro_castanho")
    for y in (-38, 0, 38):
        c.poe(rebite((k * 29, y, -11), (k, 0, 0), 4.5, 4), "prata_m")
    c.poe(estojo([(-25, -410), (27, -410), (24, -440), (12, -462), (-16, -462), (-26, -438)], 34, .4, 6., 73), "chifre_claro")
    f = flecha(200., "pena")
    f.l = [q for q in f.l if q[1] not in ("lamina", "ferro")]
    rg = np.random.default_rng(4)
    for i in range(8):
        y, x = -38 + 11 * i, (-9, 8)[i % 2]
        d = unit(A3(rg.uniform(-.03, .03), (y - 2) * .0009, -1))
        o = A3(x, y, 128 + rg.uniform(-16, 14) + (10 if i % 2 else 0))
        c.mais(f, para(d, (math.cos(i * 1.3), math.sin(i * 1.3), 0)), o)
    o = Conjunto().mais(c, giro((1, 0, 0), 20), (k * 297, 40, 1060))
    _pendura(o, k, (k * 318, 36, 1062), 26, 76, 28)
    return o


def _bainha(k):
    """A bainha segue a curva da lâmina; boca de prata, ponteira de ferro."""
    c = Conjunto()
    pol = [(-23, 0), (22, 0), (22, -50), (28, -100), (37, -160), (42, -215), (41, -260), (33, -298), (14, -262), (-3, -215), (-15, -160), (-23, -100), (-25, -40)]
    p = estojo(pol, 25, .55, 5., 75, (4, -236, -60, 11, 1.0), 1.2)
    c.poe(p, "couro_negro")
    _costura(c, p, 25, pol, k, 6.)
    c.poe(estojo([(-28, 4), (27, 4), (26, -22), (-28, -22)], 31, .35, 4., 76, vox=1.2), "prata_m")
    c.poe(estojo([(5, -240), (47, -240), (45, -272), (36, -308), (31, -306), (16, -276)], 24, .5, 4., 77, vox=1.1), "ferro")
    return c


def bainhas():
    """Uma em cada anca, 8 graus para trás, o fio para a frente."""
    o = Conjunto()
    for k in (1, -1):
        o.mais(_bainha(k), giro((1, 0, 0), 8), (k * 250, 20, 1050))
        _pendura(o, k, (k * 262, 18, 1050), 14, 84, 22)
    return o


COLDRE = [(-62, 0), (48, 10), (56, -30), (40, -96), (24, -180), (18, -286), (4, -300), (-24, -300), (-38, -286), (-50, -180), (-66, -90), (-72, -30)]


def coldre(k=-1):
    """A besta entra de ponta até ao arco, que fica de fora; a tira de cima segura a coronha."""
    c = Conjunto()
    p = estojo(COLDRE, 62, .5, 12., 81, (-14, -262, -70, 20, 1.3), 1.6)
    c.poe(p, "couro_negro")
    _costura(c, p, 62, COLDRE, k)
    c.poe(estojo([(-76, 10), (62, 18), (60, -18), (-76, -26)], 69, .30, 6., 82), "couro_castanho")
    c.poe(estojo([(-30, -268), (22, -268), (18, -296), (4, -310), (-26, -310), (-34, -292)], 40, .4, 6., 83), "ferro")
    tira(c, [(-k * 20, -14, 14), (-k * 4, -14, 52), (k * 22, -14, 42), (k * 36, -14, 6), (k * 36, -14, -34)], 24, (k, 0, .3))
    c.poe(rebite((k * 38.5, -14, -26), (k, 0, 0), 7, 5), "prata_m")
    o = Conjunto().mais(c, giro((1, 0, 0), 8), (k * 288, 20, 1040))
    _pendura(o, k, (k * 316, 26, 1046), 24, 92, 30)
    return o


def bolsa(k=1):
    """Bolsa de virotes: caixa de couro aberta, com os virotes de ponta para baixo e as penas à mão."""
    c = Conjunto()
    pol = [(-60, 0), (60, 0), (58, -80), (48, -100), (-48, -100), (-58, -80)]
    p = estojo(pol, 46, .4, 10., 84, (0, -88, -34, 30, 1.2))
    c.poe(p, "couro_negro")
    _costura(c, p, 46, pol, k)
    c.poe(estojo([(-63, 6), (63, 6), (62, -18), (-62, -18)], 52, .28, 5., 85), "couro_castanho")
    for y in (-46, 46):
        c.poe(rebite((k * 27, y, -7), (k, 0, 0), 4.5, 4), "prata_m")
    for i in range(6):
        v = Conjunto()
        virote(v, 0, 0, 90)
        v.l = [q for q in v.l if q[1] != "lamina"]
        c.mais(v, giro((0, 1, 0), 3 * (i % 3 - 1)) @ giro((1, 0, 0), 90) @ giro((0, 1, 0), 40 * i), (8 * (-1) ** i, -44 + 17.5 * i, 46 + 5 * (i % 2)))
    o = Conjunto().mais(c, I3, (k * 274, 20, 1040))
    _pendura(o, k, (k * 296, 20, 1040), 18, 90, 26)
    return o


def gancho(k=1, quantas=1):
    """Patilha de couro com gancho de ferro; as armadilhas fechadas pendem dele pela argola, de chapa com a coxa."""
    c = Conjunto()
    _pendura(c, k, (k * 262, 34, 1078), 26, 62, 34)
    c.poe(tubo([(k * 264, 30, 1066), (k * 268, 30, 1040), (k * 278, 30, 1022), (k * 296, 30, 1018), (k * 308, 30, 1028), (k * 310, 30, 1044)], (5.5, 5.5, 5, 3.5), 12, 2., quina=.6), "ferro")
    for i in range(quantas):
        a = armadilha(False, 160., False)
        argola(a, A3(-RQ - 24, 0, 14), (0, 1, 0), 15, 3.6)
        R = np.stack([A3(0, 0, -1), A3(k, 0, 0), A3(0, -k, 0)], 1)
        c.mais(a, giro((0, 1, 0), -k * 4) @ R, (k * (290 + 50 * i), 66, 1016 - RQ - 24 + 4 * i))
    return c


SUPORTE = dict(arco_a=aljava, arco_b=aljava, adagas=bainhas, besta_a=lambda: coldre().mais(bolsa()), besta_b=lambda: coldre().mais(bolsa()), armadilhas=gancho)
ARMAS = dict(arco_a=arco_a, arco_b=arco_b, adagas=adaga, besta_a=besta_a, besta_b=besta_b, armadilhas=armadilha)


# --------------------------------------------------------------------------
# O corpo pintado, de uma cópia do `.glb`
# --------------------------------------------------------------------------
GLB = [None]


class _Parte:
    pass


def _ler_corpo(trab):
    """Vértices, pesos e triângulos do `.glb` em descanso: para a capa cair e para as mãos fecharem sobre a pega."""
    arq = trab / "corpo.npz"
    if not arq.exists() or arq.stat().st_mtime < GLB[0].stat().st_mtime:
        Z.limpar()
        ma, arm = _traz(trab)
        W = np.zeros((len(ma.data.vertices), len(arm.data.bones)), np.float32)
        nomes = [b.name.replace(E.P, "") for b in arm.data.bones]
        gi = {g.index: nomes.index(g.name.replace(E.P, "")) for g in ma.vertex_groups}
        for v in ma.data.vertices:
            for g in v.groups:
                W[v.index, gi[g.group]] += g.weight
        W /= W.sum(1, keepdims=True) + 1e-9
        M = np.array(ma.matrix_world)
        V = np.array([v.co for v in ma.data.vertices]) @ M[:3, :3].T + M[:3, 3]
        ma.data.calc_loop_triangles()
        np.savez(arq, V=V, W=W, F=np.array([t.vertices for t in ma.data.loop_triangles]), nomes=nomes)
    d = np.load(arq)
    return d["V"], d["W"], d["F"], [str(n) for n in d["nomes"]]


def _traz(trab):
    """O `.glb` sem animações, para a pose mandar."""
    b = GLB[0].read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    j.pop("animations", None)
    t = json.dumps(j).encode()
    t += b" " * (-len(t) % 4)
    r = b[20 + n:]
    arq = trab / "parado.glb"
    arq.write_bytes(struct.pack("<4sII", b"glTF", 2, 20 + len(t) + len(r)) + struct.pack("<I4s", len(t), b"JSON") + t + r)
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(arq))
    novos = [o for o in bpy.data.objects if o not in antes]
    arm = next(o for o in novos if o.type == "ARMATURE")
    ma = next(o for o in novos if o.type == "MESH" and o.find_armature() is arm)
    for o in novos:
        if o not in (arm, ma):
            bpy.data.objects.remove(o)
    return ma, arm


def esqueleto(trab):
    """Esqueleto com a roupa do `.glb`, separada no que `poses.pano` precisa: a capa, e o que a empurra."""
    V, W, F, nomes = _ler_corpo(trab)
    e = E.Esqueleto()
    capa = W[:, [i for i, n in enumerate(nomes) if n.startswith("sec_capa")]].sum(1) > .02
    baixo = W[:, [nomes.index(n) for n in ("Hips", "Spine", "Spine1", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg")]].sum(1) > .5
    e.roupa = []
    for nome, q in (("capa_fora", capa), ("gibao", baixo & ~capa)):
        f = F[q[F].all(1)]
        us, inv = np.unique(f, return_inverse=True)
        p = _Parte()
        p.nome, p.V, p.F, p.W = nome, V[us], inv.reshape(-1, 3), {n: W[us, i] for i, n in enumerate(nomes) if W[us, i].any()}
        e.roupa.append(p)
    return e


def poe_corpo(trab, e):
    """O corpo na pose `e`, já sem ossos."""
    ma, arm = _traz(trab)
    D = {(k if k.startswith("sec_") else E.P + k): m for k, m in e.matrizes().items()}
    MA = np.array(arm.matrix_world)
    rest = {b.name: MA @ np.array(b.matrix_local) for b in arm.data.bones}
    Q = {n: D[n] @ rest[n] for n in rest}
    for b in arm.data.bones:
        n, p = b.name, b.parent
        X = np.linalg.inv(np.linalg.inv(rest[p.name]) @ rest[n]) @ np.linalg.inv(Q[p.name]) @ Q[n] if p else np.linalg.inv(rest[n]) @ Q[n]
        arm.pose.bones[n].rotation_mode = "QUATERNION"
        arm.pose.bones[n].matrix_basis = Matrix(X.tolist())
    bpy.context.view_layer.update()
    dep = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ma.evaluated_get(dep), preserve_all_data_layers=True, depsgraph=dep)
    o = bpy.data.objects.new("fig_cacador", me)
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = ma.matrix_world.copy()
    for x in (ma, arm):
        bpy.data.objects.remove(x, do_unlink=True)
    return o


# --------------------------------------------------------------------------
# Mãos
# --------------------------------------------------------------------------
DEDOS = ("Index", "Middle", "Ring", "Pinky")


class Mao:
    """Fecha a luva verdadeira sobre uma pega oval, dedo a dedo, até encostar. Tudo no referencial da mão em descanso (m)."""

    def __init__(s, trab, lado):
        V, W, F, nomes = _ler_corpo(trab)
        s.lado, s.k, s.e = lado, 1 if lado == "Left" else -1, E.Esqueleto()
        ids = [i for i, n in enumerate(nomes) if n.startswith(lado + "Hand")]
        q = W[:, ids].sum(1) > .5
        f = F[q[F].all(1)]
        P = np.vstack([V[q], V[f].mean(1), *[V[f[:, [a, b]]].mean(1) for a, b in ((0, 1), (1, 2), (2, 0))]])
        w = np.vstack([W[q], W[f].mean(1), *[W[f[:, [a, b]]].mean(1) for a, b in ((0, 1), (1, 2), (2, 0))]])[:, ids]
        s.P, s.W, s.n = P, w / w.sum(1, keepdims=True), [nomes[i] for i in ids]
        s.o = s.e.h0(lado + "Hand")
        s.dono = np.array(s.n)[s.W.argmax(1)]

    def malha(s, dobra, polegar, abre=3):
        s.e.dedos(s.lado, dobra, polegar, abre)
        R = np.stack([s.e.R[n] for n in s.n])
        t = np.stack([s.e.p[n] - s.e.R[n] @ s.e.h0(n) for n in s.n])
        return np.einsum("vj,jab,vb->va", s.W, R, s.P, optimize=True) + s.W @ t - s.o

    def fecha(s, rx, rz, of=.083, obliqua=0., folga=.0006, solta=(), teto=.2, polegar=(40, 30, 16, 26)):
        """rx, rz = raios da pega (m) ao longo dos dedos e para fora da palma. Devolve (centro na mão, dobra, polegar)."""
        ax = giro((0, 0, 1), -s.k * obliqua) @ A3(0, -1, 0)
        u = np.cross(ax, (0, 0, 1))

        def sdf(X, c):
            q = X - c
            x, z = q @ u, q[:, 2]
            k0, k1 = np.hypot(x / rx, z / rz), np.hypot(x / rx ** 2, z / rz ** 2) + 1e-9
            return k0 * (k0 - 1) / k1 - folga
        pol = list(polegar)
        g = {d: [8, 8, 8] for d in DEDOS}
        V = s.malha(g, pol)
        palma = s.dono == s.lado + "Hand"
        lo, hi = -.03, .12
        for _ in range(24):                                              # a palma assenta na pega
            m = (lo + hi) / 2
            lo, hi = (lo, m) if sdf(V[palma], A3(s.k * of, 0, -m)).min() > 0 else (m, hi)
        c = A3(s.k * of, 0, -hi)
        for d in DEDOS:
            if d in solta:
                continue
            for f, teto in ((0, 88), (1, 104), (2, 72)):
                q = np.isin(s.dono, [f"{s.lado}Hand{d}{i}" for i in range(f + 1, 4)])
                for a in range(8, teto, 2):
                    g[d][f] = a
                    if sdf(s.malha(g, pol)[q], c).min() < 0:
                        g[d][f] = a - 2
                        break
        po = np.char.find(s.dono.astype(str), "Thumb") >= 0
        ponta = s.dono == s.lado + "HandThumb3"
        de = ~po & ~palma

        def custo(p):
            V = s.malha(g, p)
            h = sdf(V[po], c)
            t = sdf(V[ponta], c)
            m = cKDTree(V[de]).query(V[po])[0].min()
            fuga = np.linalg.norm(V[ponta].mean(0) - meta)               # a ponta do polegar fecha por cima do indicador, do lado oposto à palma
            alto = max(((V[po] - c) @ ax).max() - teto, 0)                # não passa da guarda
            return 14 * fuga + 3e3 * alto + 4e3 * max(-h.min(), 0) + 900 * max(.0035 - m, 0) + 60 * max(t.min(), 0)
        meta = c + ax * .066 + A3(-s.k * .014, 0, -(rz + .006))
        pol = min(([a, b, d, f] for a in (-10, 5, 20, 40, 65, 90) for b in (-60, -40, -20, 0, 25) for d in (0, 20, 40, 60) for f in (0, 20, 40, 60)), key=custo)
        k = custo(pol)
        for passo in (16, 8, 4, 2):
            for _ in range(4):
                mudou = False
                for i in range(4):
                    for d in (passo, -passo):
                        q = list(pol)
                        q[i] = float(np.clip(q[i] + d, (-20, -70, -10, -10)[i], (110, 75, 70, 80)[i]))
                        x = custo(q)
                        if x < k - 1e-6:
                            pol, k, mudou = q, x, True
                if not mudou:
                    break
        V = s.malha(g, pol)
        print(f"[mão {s.lado}] centro {np.round(c * 1000).astype(int).tolist()} mm, {g}, polegar {pol}, pior furo {max(0, -(sdf(V, c) + folga).min() * 1000):.1f} mm", flush=True)
        s.c, s.g, s.pol, s.ax = c, g, pol, ax
        return s

    def agarra(s, e, ponto, eixo, cotovelo, dedos=None, folga=0):
        """Leva a mão à pega no mundo. eixo = para onde aponta o polegar; dedos = direção dos dedos, com `folga` graus para os lados (sem ela, a que menos dobra o punho)."""
        eixo, k = unit(np.asarray(eixo, float)), s.k
        R0 = np.stack([np.cross(s.ax, (0, 0, 1)), s.ax, A3(0, 0, 1)], 1)   # referencial da pega, dentro da mão
        t = para(eixo, (0, 1, 0) if abs(eixo[1]) < .9 else (0, 0, 1))
        cand = [giro(eixo, g) @ t[:, 0] for g in range(0, 360, 5)] if dedos is None else [giro(eixo, g) @ np.asarray(dedos, float) for g in range(-folga, folga + 1, 5)]
        melhor = None
        for d in cand:
            x = unit(np.asarray(d, float) - eixo * (np.asarray(d, float) @ eixo))
            x = x * (1 if R0[:, 0] @ A3(k, 0, 0) > 0 else -1)
            H = np.stack([x, eixo, np.cross(x, eixo)], 1) @ R0.T
            w = np.asarray(ponto, float) - H @ s.c
            j, q = E.Q.dois_ossos(e.p[s.lado + "Arm"], w, *e._l(s.lado), cotovelo)
            erro = math.degrees(math.acos(np.clip(unit(q - j) @ (H @ A3(k, 0, 0)), -1, 1))) + 900 * np.linalg.norm(q - w)
            if melhor is None or erro < melhor[0]:
                melhor = erro, H, w
        erro, H, w = melhor
        e.braco(s.lado, w, cotovelo, H)
        e.dedos(s.lado, s.g, s.pol, 3)
        print(f"[pega {s.lado}] punho dobra {erro:.0f} graus, antebraço torce {getattr(e, 'torcido', 0):.0f}", flush=True)
        return H


# --------------------------------------------------------------------------
# Fotografias
# --------------------------------------------------------------------------
def luzes_solo(al, k=1.0):
    Z.tirar("luz")
    v = lambda *p: Vector(tuple(np.asarray(al, float) + p))  # noqa: E731
    Z.luz("AREA", v(-1.7, -2.6, 2.3), v(0, 0, 0), 125 * k, 1.1, Z.lin("#F2EEE8"))
    Z.luz("AREA", v(2.2, 1.7, 1.5), v(0, 0, 0), 190 * k, 1.0, Z.lin(P.CONTRA))
    Z.luz("AREA", v(-2.4, 1.5, .9), v(0, 0, 0), 120 * k, 1.0, Z.lin(P.CONTRA))
    Z.luz("AREA", v(1.5, -3.1, -.3), v(0, 0, 0), 32 * k, 2.4, Z.lin("#E4E2EC"))
    Z.ambiente("#8A90A2", .30, "#39404C", "#22262E")


def mostra(nome):
    """A arma e o suporte lado a lado, como numa bancada. Devolve [(Conjunto, R, t em m)]."""
    s = Conjunto()
    if nome.startswith("arco"):
        s.mais(aljava(), I3, (262, -40, -1060))
        return [(ARMAS[nome](), giro((0, 1, 0), 4) @ giro((0, 0, 1), -62), A3(-.20, 0, 0)), (s, giro((0, 0, 1), 72), A3(.30, 0, .10)), (flecha(), giro((0, 1, 0), 4), A3(-.005, -.02, -.52))]
    if nome == "adagas":
        b = lambda x, g: (Conjunto().mais(_bainha(-1), giro((0, 0, 1), 90)), giro((0, 1, 0), g), A3(x, .05, .20))  # noqa: E731
        return [(adaga(), giro((0, 1, 0), 6) @ giro((0, 0, 1), 14), A3(.055, 0, -.10)), (adaga(), giro((0, 1, 0), -6) @ giro((0, 0, 1), 166), A3(-.055, 0, -.10)), b(.24, 5), b(-.24, -5)]
    if nome.startswith("besta"):
        q = coldre()
        s.mais(q, I3, (288, -20, -1040))
        b = Conjunto().mais(bolsa(), I3, (-274, -20, -1040))
        y = -.02 if nome == "besta_a" else 0
        return [(ARMAS[nome](), giro((1, 0, 0), 14) @ giro((0, 0, 1), 58), A3(-.14, y, .13)), (ARMAS[nome](), giro((1, 0, 0), 68) @ giro((0, 0, 1), 0), A3(-.10 if nome == 'besta_a' else -.07, 0, -.13)), (s, giro((0, 0, 1), 74), A3(.23 if nome == 'besta_a' else .30, .03, -.24)), (b, giro((0, 0, 1), -74), A3(.05 if nome == 'besta_a' else .06, .12, -.48))]
    f = Conjunto().mais(gancho(), I3, (-290, -50, -1000))
    return [(armadilha(), giro((1, 0, 0), 36) @ giro((0, 0, 1), 24), A3(.06, 0, .22)), (f, giro((0, 0, 1), -62), A3(.0, 0, -.13))]


#              alvo, altura do quadro (m), largura/altura
SOLO = dict(arco_a=((.03, 0, 0), 1.98), arco_b=((.03, 0, 0), 1.50), adagas=((0, 0, .03), .76), besta_a=((0, 0, -.16), .92), besta_b=((.02, 0, -.16), 1.10), armadilhas=((-.02, 0, .03), .96))
PERTO = dict(arco_a=((-.095, 0, .05), .46), arco_b=((-.09, 0, .30), .78), adagas=((0, 0, .02), .34), besta_a=((-.02, 0, .17), .42), besta_b=((-.0, 0, .17), .50), armadilhas=((.06, 0, .20), .44))


def solo(nome, trab, k, am, quais):
    Z.limpar()
    materiais()
    for c, R, t in mostra(nome):
        c.monta(R, t)
    for q, (al, h), px in (("solo", SOLO[nome], (1000, 1400)), ("perto", PERTO[nome], (1000, 1000))):
        if q in quais:
            luzes_solo(al)
            Z.camera(Vector(al) + Z.orbita(0, 4, 6), al, fov=math.degrees(2 * math.atan(h / 12)))
            Z.render(trab / f"{q}_{nome}.png", tuple(int(v * k) for v in px), am, .35)


# --------------------------------------------------------------------------
# Na mão dele
# --------------------------------------------------------------------------
#             lado, raios da pega (m), distância do punho aos dedos, obliquidade[, até onde sobe o polegar]
PEGA = dict(arco=("Left", .0180, .0185, .086, 6), adaga=("Left", .0150, .0150, .084, 10, .067), adaga_d=("Right", .0150, .0150, .084, 10, .067), besta=("Right", .0205, .0165, .080, 4))
MAOS, POSTO = {}, {}


def mao(trab, qual):
    if qual not in MAOS:
        l, rx, rz, of, ob, *teto = PEGA[qual]
        MAOS[qual] = Mao(trab, l).fecha(rx, rz, of, ob, teto=teto[0] if teto else .2)
    return MAOS[qual]


def solta(e, lado, punho, cotovelo=(.5, 1, 0)):
    """Braço caído e vivo, com os dedos meio abertos."""
    poses.Hm._solto(e, lado, punho, cotovelo)


def alvo(d, cima=(0, 0, 1)):
    """Giro que aponta -Y da arma para d."""
    y = -unit(np.asarray(d, float))
    z = np.asarray(cima, float)
    z = unit(z - y * (y @ z))
    return np.stack([np.cross(y, z), y, z], 1)


def pose(nome, e, trab):
    """Põe o corpo e devolve as armas no mundo: [(Conjunto, R, t)]."""
    if nome == "armadilhas":
        return pose_armadilha(e, trab)
    if nome == "puxar":
        return pose_puxar(e, trab)
    poses.desenho(e)
    if nome.startswith("arco"):
        R = alvo((.80, -.60, .05), (.10, .12, 1))
        g = A3(.50, -.38, 1.20)
        mao(trab, "arco").agarra(e, g, R @ A3(0, 0, 1), (.2, .5, -1), R @ A3(-.60, -.80, 0), 40)
        solta(e, "Right", (.16, -.02, -.52))
        ar = [(ARMAS[nome](), R, g)]
        alivia(trab, e, ar, {"Left": (dict(MAOS["arco"].g), MAOS["arco"].pol)})
        return ar
    if nome == "adagas":
        out = []
        for l, g, a, cot in (("Right", A3(-.50, -.27, 1.10), A3(-.42, -.16, .88), (-.3, .8, -.6)), ("Left", A3(.47, -.33, 1.22), A3(.30, -.22, .92), (.3, .8, -.6))):
            m = mao(trab, "adaga" if l == "Left" else "adaga_d")
            H = m.agarra(e, g, a, cot, A3(m.k * .85, -.5, 0), 25)
            out.append((adaga(), para(a, H @ A3(m.k, 0, 0)), g))
        alivia(trab, e, out, {"Left": (dict(MAOS["adaga"].g), MAOS["adaga"].pol), "Right": (dict(MAOS["adaga_d"].g), MAOS["adaga_d"].pol)})
        return out
    R = alvo((-.78, -.62, -.14), (.20, -.50, 1))
    g = A3(-.66, -.38, 1.24)
    e.dorso(coluna=(0, 0, 0), cabeca=(0, 0, -16))
    d = unit(A3(0, -.16, .98) if nome == "besta_a" else A3(0, -.36, .93))
    mao(trab, "besta").agarra(e, g, R @ d, (-.1, .4, -1), R @ A3(0, -1, 0))
    solta(e, "Left", (.30, -.10, -.43))
    c = (A3(0, .012, -.002) if nome == "besta_a" else A3(0, .062, -.008)) - d * (.024 if nome == "besta_a" else .014)      # a mão por baixo da coronha, o indicador no gatilho
    ar = [(ARMAS[nome](), R, g - R @ c)]
    alivia(trab, e, ar, {"Right": ({**MAOS["besta"].g, "Index": [30, 40, 20]}, MAOS["besta"].pol)})
    return ar


def pose_puxar(e, trab, nome="arco_a"):
    poses.arco(e)
    N = e.leva("Head", A3(-.072, -.175, 1.668))
    G = e.p["LeftArm"] + unit(A3(.55, -.84, .03)) * .595
    d = unit(G + [0, 0, NOCK / 1000] - N)
    G = G + np.cross(d, (0, 0, 1)) * 0
    R = alvo(d, (-.10, 0, 1))
    G = N - R @ A3(0, 1, 0) * np.linalg.norm(G + [0, 0, NOCK / 1000] - N) - R @ A3(0, 0, NOCK / 1000)
    y = float((R.T @ (N - G))[1] * 1000)
    mao(trab, "arco").agarra(e, G, R @ A3(0, 0, 1), (.3, .3, -1), R @ A3(-.62, -.78, 0), 30)
    m = Mao(trab, "Right")
    m.ax, m.c = A3(0, -1, 0), A3(-.142, 0, -.016)
    m.g = {"Index": [6, 62, 40], "Middle": [10, 66, 40], "Ring": [12, 64, 40], "Pinky": [40, 60, 30]}
    m.pol = [30, 10, 30, 30]
    m.agarra(e, N - R @ A3(0, 0, .034), R @ A3(0, 0, 1), (-.8, .5, .30), -(R @ A3(0, 1, 0)))
    c = ARMAS[nome](y)
    f, t = A3(24, 0, NOCK + 20), A3(0, y, NOCK)
    c.mais(flecha(), para(f - t, (1, 0, 0)), t)
    ar = [(c, R, G)]
    alivia(trab, e, ar, {"Left": (dict(MAOS["arco"].g), MAOS["arco"].pol), "Right": (m.g, m.pol)})
    return ar


def pose_armadilha(e, trab):
    """Joelho esquerdo no chão: a direita encosta o gancho ao prato, a esquerda firma a mola."""
    e.tronco(quadril=(.0, .05, -.57), bacia=(38, 0, 0))
    e.dorso(coluna=(54, 0, 0), cabeca=(-46, 0, 0))
    e.perna("Right", A3(-.21, -.17, .0905), (-.25, -1, .1), 12, 0)
    e.perna("Left", A3(.15, .24, .150), (.16, -1, -.9), 6, 48)
    R, c = giro((0, 0, 1), -12), A3(.06, -.52, 0)
    for l in ("Left", "Right"):
        e.ombro(l, 14, -4)
    m = lambda *p: R @ A3(*p) / 1000 + c  # noqa: E731
    for l, toca, ded, palma, cot, g, pol in (("Right", m(2, RQ + 21, 45), (.50, -.45, -.62), (.45, .10, -.85), (-1, .35, .2), {"Index": [14, 24, 12], "Middle": [50, 50, 26], "Ring": [62, 60, 30], "Pinky": [66, 62, 30]}, (20, -10, 20, 20)),
                                             ("Left", m(RQ + 58, 0, 38), (-.15, -.72, -.55), (.05, .50, -.85), (1, .35, .2), {"Index": [12, 20, 10], "Middle": [14, 22, 12], "Ring": [16, 24, 12], "Pinky": [18, 26, 14]}, (30, 10, 10, 10))):
        H = B.quadro_mao(ded, palma, l)
        e.braco(l, toca - unit(A3(*ded)) * .17, cot, H)
        e.dedos(l, g, pol, 4)
        ponta = e.leva(l + "HandIndex3", e.tl[e.i[l + "HandIndex3"]])    # acerta o punho para a ponta do indicador tocar
        for _ in range(12):
            e.braco(l, e.p[l + "Hand"] + toca - ponta, cot, H)
            e.dedos(l, g, pol, 4)
            ponta = e.leva(l + "HandIndex3", e.tl[e.i[l + "HandIndex3"]])
        print(f"[armadilha {l}] falta {np.linalg.norm(ponta - toca) * 1000:.0f} mm; ombro {np.round(e.p[l + 'Arm'], 2)}, punho {np.round(e.p[l + 'Hand'], 2)}", flush=True)
    poses._aplica(e, (-2, -14, -20, -25, 2, -16, -20, -25, 2))           # com o tronco deitado, a capa pousa no dorso e cai atrás
    poses.tira(e)
    print("[furos da armadilha]", _furos(trab, e, [(armadilha(), R, c)])[:6], flush=True)
    return [(armadilha(), R, c)]


def _furos(trab, e, ar):
    """Quanto cada ponto da luva entra nas armas (mm): [(dono, fundo, arma, matéria, sítio)], só o que passa de 1,2 mm."""
    V, W, F, nomes = _ler_corpo(trab)
    q = W[:, [i for i, n in enumerate(nomes) if "Hand" in n]].sum(1) > .5
    M = e.matrizes()
    X = sum(W[q, i][:, None] * (V[q] @ M[n][:3, :3].T + M[n][:3, 3]) for i, n in enumerate(nomes) if W[q, i].any())
    dono = np.array(nomes)[W[q].argmax(1)]
    out = []
    for k, (c, R, t) in enumerate(ar):
        Y = (X - t) @ R * 1000
        for p, mat, *_ in c.l:
            d, j = cKDTree(p.V).query(Y, distance_upper_bound=14)
            i = np.flatnonzero(np.isfinite(d))
            f = -((Y[i] - p.V[j[i]]) * p.N[j[i]]).sum(1)
            out += [(str(dono[a]), float(b), k, mat, np.round(Y[a]).astype(int).tolist()) for a, b in zip(i[f > 1.2], f[f > 1.2])]
    return out


def alivia(trab, e, ar, maos):
    """Abre, grau a grau, o dedo que ainda entre na arma verdadeira. maos = {lado: (dobras, polegar)}."""
    for _ in range(14):
        ds = {re.match(r"(Left|Right)Hand(Index|Middle|Ring|Pinky)", x[0]) for x in _furos(trab, e, ar)} - {None}
        ds = {m.groups() for m in ds}
        if not ds:
            break
        for l, d in ds:
            g = maos[l][0]
            g[d] = [max(v - 3, 0) for v in g[d]]
        for l, (g, pol) in maos.items():
            e.dedos(l, g, pol, 3)
    pior = {}
    for x in _furos(trab, e, ar):
        pior[x[0], x[3]] = max(pior.get((x[0], x[3]), (0,)), x[1:])
    print("[furos que restam]", pior or "nenhum", flush=True)


def cena(nome, trab):
    _ler_corpo(trab)                                                     # na primeira vez limpa a cena
    Z.limpar()
    Z.NEVOA = K.NEVOA
    materiais()
    e = esqueleto(trab)
    ar = pose(nome, e, trab)
    poe_corpo(trab, e)
    for c, R, t in ar:
        c.monta(R, t)
    s = SUPORTE["arco_a" if nome == "puxar" else nome]()
    s.monta(e.R["Hips"], e.p["Hips"] - e.R["Hips"] @ e.h0("Hips"))
    K.atras = lambda _: A3(0, 0, 0)
    K.chao(Z, None)
    bpy.context.view_layer.update()
    return e, ar


#              azimute, alvo, altura do quadro
VISTA = dict(arco_a=(8, (.14, 0, 1.02), 2.34), arco_b=(8, (.14, 0, .98), 2.16), puxar=(-52, (.05, -.25, 1.20), 2.60), adagas=(6, (0, 0, .97), 2.14), besta_a=(24, (-.30, 0, .97), 2.14), besta_b=(24, (-.38, 0, .97), 2.14), armadilhas=(-28, (0, -.25, .55), 1.60))


def na_mao(nome, trab, k, am, quais):
    e, ar = cena(nome, trab)
    az, al, h = VISTA[nome]
    if "mao" in quais:
        P.luzes(az)
        Z.ambiente("#8A90A2", .24, P.NEVOA, P.NOITE)
        Z.camera(Vector(al) + Z.orbita(az, 5, 9.5), al, fov=math.degrees(2 * math.atan(h / 19)))
        Z.render(trab / f"mao_{nome}.png", (int(1160 * k), int(1400 * k)), am, .25)
    if "pega" in quais:
        for l in ("Left",) if nome.startswith("arco") else ("Right",) if nome.startswith("besta") else ("Right", "Left"):
            p = e.leva(l + "Hand", e.h0(l + "Hand") + A3(.08 if l == "Left" else -.08, 0, -.02))
            for a, el in ((az - 50, 8), (az + 40, 8)):
                Z.tirar("luz")
                P.luzes(a, onde=(p[0], p[1], p[2] - 1.0))
                Z.ambiente("#8A90A2", .30, P.NEVOA, P.NOITE)
                Z.camera(Vector(tuple(p)) + Z.orbita(a, el, 6), tuple(p), fov=3.4)
                Z.render(trab / f"pega_{nome}_{l}_{int(a - az)}.png", (int(700 * k), int(700 * k)), am, .30)
    if "jogo" in quais:
        for q, a in (("jf", az), ("jc", 186)):
            Z.tirar("luz")
            P.luzes(a, k=.62)
            Z.ambiente("#8A90A2", .24, P.NEVOA, P.NOITE)
            al_ = (.06 if nome.startswith("arco") else -.34 if nome.startswith("besta") else 0, -.1, .95 if nome != "armadilhas" else .6)
            Z.camera(Vector(al_) + Z.orbita(a, 42, 11), al_, fov=11.5)
            Z.render(trab / f"{q}_{nome}.png", (int(660 * k), int(840 * k)), am, .25)


TEXTO = dict(
    arco_a=("Arco", "A. Arco comprido", "Um tronco só de teixo, quase da altura dele, com pontas de chifre.", "Mão esquerda segura, direita puxa · 1,80 m"),
    arco_b=(None, "B. Arco curto e curvo", "Madeira, chifre e couro colados, com os braços bem dobrados.", "Mão esquerda segura, direita puxa · 1,31 m"),
    adagas=("Adagas duplas", None, "Duas facas de caça iguais, com cabo de chifre de veado e fio só de um lado.", "Uma em cada mão · 0,47 m cada"),
    besta_a=("Besta de mão", "A. Arco de aço", "Curta e fechada, de madeira e ferro. Dispara com uma mão só.", "Mão direita · 0,36 m de comprimento, 0,34 m de largura"),
    besta_b=(None, "B. Arco de chifres", "Dois chifres de bode da serra fazem o arco. Maior e mais bruta.", "Mão direita · 0,43 m de comprimento, 0,55 m de largura"),
    armadilhas=("Armadilhas", None, "Ferro de mola com dentes. Uma fica armada no chão, a outra vai fechada no gancho do cinto.", "Direita arma, esquerda firma · 0,44 m armada, sem a corrente"))
RECOMENDO = ("arco_a", "besta_b")


def folha(trab):
    """Coluna de 900 px para o telemóvel."""
    from PIL import Image, ImageDraw

    import folha as Fl
    L, M, G = 900, 24, 12
    util = L - 2 * M
    claro, cinza, lilas = (241, 238, 228), (182, 184, 194), (190, 176, 226)
    blocos = []

    def texto(t, tam, cor, topo=4):
        f, li = Fl.letra(tam), [""]
        for q in t.split():
            li = [*li[:-1], (li[-1] + " " + q).strip()] if f.getlength(li[-1] + " " + q) < util else [*li, q]
        b = Image.new("RGB", (L, topo + len(li) * int(tam * 1.24) + 6), Fl.FUNDO)
        for i, x in enumerate(li):
            ImageDraw.Draw(b).text((M, topo + i * int(tam * 1.24)), x, font=f, fill=cor)
        blocos.append(b)

    def fila(ims, larg, alt, nomes=None, zoom=None):
        b = Image.new("RGB", (L, alt + (40 if nomes else 0) + G), Fl.FUNDO)
        x = M
        for i, (n, w) in enumerate(zip(ims, larg)):
            b.paste(Fl.recorta(Image.open(trab / f"{n}.png").convert("RGB"), w, alt, zoom=(zoom or [1] * 9)[i]), (x, 0))
            if nomes:
                ImageDraw.Draw(b).text((x, alt + 6), nomes[i], font=Fl.letra(26), fill=cinza)
            x += w + G
        blocos.append(b)
    texto("Caçador Sombrio: as armas", 54, claro, 20)
    texto("Desenho para escolher. Ainda não é o modelo do jogo.", 30, cinza)
    m = (util - G) // 2
    for n in NOMES:
        arma, opcao, frase, medida = TEXTO[n]
        if arma:
            texto(arma, 58, claro, 40)
        if opcao:
            texto(opcao + (" (minha escolha)" if n in RECOMENDO else ""), 40, lilas, 12)
        texto(frase, 34, claro)
        texto(medida, 27, cinza)
        fila((f"solo_{n}", f"mao_{n}"), (388, 452), 546)
        g = {"arco_a": "pega_arco_a_Left_-50", "arco_b": "pega_arco_b_Left_-50", "adagas": "pega_adagas_Left_-50", "besta_a": "pega_besta_a_Right_40", "besta_b": "pega_besta_b_Right_40", "armadilhas": "pega_armadilhas_Right_-50"}[n]
        fila((f"perto_{n}", g), (m, m), 400, ("De perto", "Como ele segura" if n != "armadilhas" else "Como ele arma"))
        if n == "arco_b":
            fila(("mao_puxar",), (util,), 1020, ("Puxando o arco A",))
    texto("No jogo", 58, claro, 40)
    w = (util - 2 * G) // 3
    rot = dict(arco_a="Arco A", arco_b="Arco B", adagas="Adagas", besta_a="Besta A", besta_b="Besta B", armadilhas="Armadilhas")
    for q in (NOMES[:3], NOMES[3:]):
        fila([f"jf_{n}" for n in q], (w,) * 3, 340, [rot[n] for n in q])
    texto("No jogo, de costas", 34, claro, 6)
    for q in (NOMES[:3], NOMES[3:]):
        fila([f"jc_{n}" for n in q], (w,) * 3, 340, [rot[n] for n in q])
    T = Image.new("RGB", (L, sum(x.height for x in blocos) + M), Fl.FUNDO)
    y = 0
    for x in blocos:
        T.paste(x, (0, y))
        y += x.height
    print("[armas]", T.size)
    Fl.grava(T, AQUI / "armas.jpg", 3.2e6)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--trab", required=True)
    a.add_argument("--glb", required=True, help="cópia do cacador-sombrio.glb")
    a.add_argument("--so", nargs="*", default=[*NOMES, "puxar"])
    a.add_argument("--que", nargs="*", default=["solo", "perto", "mao", "pega", "jogo", "folha"])
    a.add_argument("--k", type=float, default=1.0)
    a.add_argument("--am", type=int, default=48)
    a = a.parse_args()
    trab, GLB[0] = pathlib.Path(a.trab), pathlib.Path(a.glb)
    trab.mkdir(parents=True, exist_ok=True)
    for n in a.so:
        if set(a.que) & {"solo", "perto"} and n in NOMES:
            solo(n, trab, a.k, a.am, a.que)
        if set(a.que) & {"mao", "jogo", "pega"}:
            na_mao(n, trab, a.k, a.am, a.que)
    if "folha" in a.que:
        folha(trab)


if __name__ == "__main__":
    main()
