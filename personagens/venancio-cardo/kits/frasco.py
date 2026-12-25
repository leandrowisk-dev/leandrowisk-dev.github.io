"""Frasco da poção de vida (forma A da prancha conceitos/frasco_1_formas.png): bojo vermelho em ninho de ferro, rolha lacrada a cera.

  python3 kits/frasco.py                      kits/glb/frasco_vida.glb, kits/glb_leve/frasco_vida.glb e frasco_vida_aberto.glb (sem rolha, para beber)
  python3 kits/frasco.py --icone <pasta>      kits/icones/frasco_vida_256.png e _96.png, da cena da prancha (a pasta é de rascunho)

Serve às seis classes: por isso não traz esqueleto. É uma malha solta, um material opaco; o jogo prende-a a um osso (secção "Frasco" do LEIA.md).
Origem no meio do bojo, gargalo para cima (+Y no ficheiro, +Z aqui). Desenho em mm, com o z 0 no fundo do vidro, como na prancha.
O vidro é pintado: os reflexos, a beira clara e a linha do líquido estão na cor, e o líquido está na imagem de luz.
"""
import argparse
import importlib.util
import json
import math
import pathlib
import struct
import sys
import types

AQUI = pathlib.Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent, AQUI.parents[2] / "estudio"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

import gadanha as GA  # noqa: E402
import leve_malha as M  # noqa: E402
import leve_textura as X  # noqa: E402
import texturas as T  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402  (depois do leve_textura, que traz o bpy)

NOME, TAU = "frasco_vida", 2 * math.pi
sd, L = T.suave_degrau, T.lin_hex
MEIO = 48.0                                                                  # a origem: o meio do bojo
# o da prancha com o vidro 2 mm mais magro: o ferro por fora dele acaba nos 48 mm de raio com que a ação `drink` fecha a mão
VIDRO = ((1, 0), (16, .5), (26, 5), (37.4, 17), (44.6, 34), (46, 48), (43.4, 64), (35.2, 80), (23, 92), (17, 100), (15.5, 110), (16, 117), (19, 120), (19.5, 123), (18, 125))
NINHO = 2.0                                                                  # grossura do ferro por fora do vidro
NIVEL, COLAR, ALTO = 77.0, (101.0, 110.0), 146.0
ORELHA = (0.0, 25.0, 105.5)                                                  # a argola de ferro por onde se pendura, atrás (+y)
FORCA = 1.0                                                                  # como na Varinha: a imagem de luz já traz a cor
PECAS = ("vidro", "ninho", "pe", "cravo", "colar", "orelha", "cera", "rolha", "cordao", "cordel", "ossinho", "boca")
G = {n: i for i, n in enumerate(PECAS)}
# o que manda na nitidez de cada peça no atlas
DENSIDADE = dict(vidro=1.25, ninho=1.0, pe=.7, cravo=.9, colar=1.0, orelha=.6, cera=1.1, rolha=.9, cordao=1.0, cordel=.8, ossinho=1.3, boca=1.0)
PINGOS = np.sort((np.arange(7) * TAU / 7 + np.random.default_rng(3).uniform(-.25, .25, 7)) % TAU)
QUEDA = np.array([12, 16, 9, 15, 7, 13, 10.0])                               # mm que cada pingo de cera desce abaixo da beira
OSSINHO = -62.0                                                              # graus: o ossinho pende à frente, um pouco para o lado


# ==========================================================================
# Forma
# ==========================================================================
def raio(z):
    p = np.array(VIDRO, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    q = np.linspace(0, s[-1], 500)
    return np.interp(z, PchipInterpolator(s, p[:, 1])(q), PchipInterpolator(s, p[:, 0])(q))


def beira_do_ninho(a, leve=False):
    """Altura da beira da taça de ferro: quatro pontas, uma à frente. Na leve as pontas são triângulos: a malha e a pintura seguem a mesma linha."""
    if leve:
        return np.interp(np.abs(np.angle(np.exp(4j * a))) / 4, np.radians([0, 22.5, 45]), [46.0, 18.5, 16.5])
    return 16.5 + 30 * np.abs(np.cos(2 * a)) ** 9


def pingo(a):
    """0 a 1: quanto se está em cima de um pingo de cera; e quanto esse desce."""
    d = np.abs(np.angle(np.exp(1j * (np.asarray(a, float)[..., None] - PINGOS))))
    i = d.argmin(-1)
    return np.exp(-(d.min(-1) / .155) ** 4), QUEDA[i]


class Monte:
    def __init__(s):
        s.P, s.F, s.g = [], [], []

    def poe(s, peca, an, baixo=False, cima=False):
        """Anéis (n, k, 3) de baixo para cima, a rodar para a esquerda; tampas só onde se veem."""
        an = np.asarray(an, float)
        V, f = GA._loft(an)
        n, k = (an.shape[0] - 1) * an.shape[1] * 2, an.shape[1] - 2
        f = np.vstack([f[:n], *([f[n:n + k]] if baixo else []), *([f[n + k:]] if cima else [])])
        s.F.append(f + sum(map(len, s.P)))
        s.P.append(V)
        s.g.append(np.full(len(f), G[peca]))

    def malha(s):
        P, F, g = np.vstack(s.P), np.concatenate(s.F), np.concatenate(s.g)
        m = M.Malha(P, F, np.zeros((len(P), 1)))
        bom = m.areas() > 1e-6
        m.F, m.g = F[bom], g[bom]
        return m


def torno(perfil, a):
    """Perfil ((raio, z), ...) à volta do eixo, nos ângulos `a`."""
    r, z = (np.array(perfil, float).T[:, :, None] * np.ones(len(a)))
    return np.stack([r * np.cos(a), r * np.sin(a), z], -1)


def cano(c, ra, rb, k, para_fora):
    """Tubo de `k` lados ao longo dos pontos `c`; `ra` na direção `para_fora`, `rb` de lado."""
    c = np.asarray(c, float)
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    e = para_fora - t * (t @ para_fora)[:, None]
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    b = np.cross(t, e)
    q = np.arange(k) * TAU / k
    ra, rb = (np.broadcast_to(x, len(c))[:, None, None] for x in (ra, rb))
    return c[:, None] + ra * np.cos(q)[None, :, None] * e[:, None] + rb * np.sin(q)[None, :, None] * b[:, None]


def modelar(leve, aberto=False):
    o = Monte()
    volta = lambda k, d=0.0: np.arange(k) * TAU / k + d                                           # noqa: E731
    z = np.array([13.5, 29, 46, 63, 82, 101.5] if leve else [13.5, 22, 31, 40, 49, 58, 67, 75.5, 83, 89.5, 95.5, 102])
    rv = raio(z) * (1.008 if leve else 1)                                    # menos lados cortam para dentro do círculo: o meio-termo
    o.poe("vidro", torno(np.c_[rv, z], volta(16 if leve else 32)))
    # ninho: a face de fora sobe em ponta e, na cheia, dobra para o vidro. Na leve tem os mesmos lados do vidro, para ele não a furar
    um = np.radians([-45, -30, -21, -14, -9, -4, 0, 4, 9, 14, 21, 30])
    a = volta(16) if leve else np.concatenate([um + i * TAU / 4 for i in range(4)])
    alto, an, t = beira_do_ninho(a, leve), [], NINHO
    for f, fora in (((0, t), (None, t), (1, t)) if leve else ((0, t), (.5, t + .3), (.96, t - .1), (1, t - .9), (1, -.3))):
        zz = np.where(alto > 30, 29, 13.5) if f is None else 8 + f * (alto - 8)
        r = (np.interp(zz, np.r_[8, z], np.r_[raio(8), rv]) if leve else raio(zz)) + fora + (.9 * (np.abs(np.cos(2 * a)) < .9) if leve else 0)
        an.append(np.stack([r * np.cos(a), r * np.sin(a), zz], 1))
    o.poe("ninho", an)
    o.poe("pe", torno(((23, -7), (25, -4.8), (21, -1), (32, 9)) if leve else ((22.6, -7), (25, -5.4), (24, -3.4), (21, -1), (24.5, 3), (31.4, 8.8)), volta(8 if leve else 20)), baixo=True)
    if not leve:                                                             # na leve os cravos são pintados
        for i in range(4):
            b = i * TAU / 4
            c, n = np.array([(raio(33) + t) * math.cos(b), (raio(33) + t) * math.sin(b), 33.0]), np.array([math.cos(b), math.sin(b), -.30])
            n /= np.linalg.norm(n)
            x = np.array([-math.sin(b), math.cos(b), 0])
            y, q = np.cross(n, x), volta(6)
            o.poe("cravo", [c + n * h + r * (np.cos(q)[:, None] * x + np.sin(q)[:, None] * y) for h, r in ((-.5, 3.5), (1.2, 2.7), (1.9, .9))], cima=True)
    z0, z1 = COLAR
    r = 16.8
    o.poe("colar", torno(((r, z0 - 1), (r + 3.2, z0 + .6), (r + 3.2, z1 - .6), (r, z1 + 1)) if leve else ((r - .5, z0 - 1), (r + 2.4, z0 - .6), (r + 3.2, z0 + 1.4), (r + 3.2, z1 - 1.4), (r + 2.4, z1 + .6), (r - .5, z1 + 1)),
                         volta(8) if leve else volta(18)))
    q = np.linspace(-.80 * math.pi, .80 * math.pi, 4 if leve else 7)         # a orelha entra no colar pelos dois pés
    c = np.array(ORELHA) + 5.8 * np.stack([0 * q, np.cos(q), np.sin(q)], 1)
    o.poe("orelha", cano(c, 2.1, 2.1, 3 if leve else 5, np.array([1.0, 0, 0])))
    # cera: sela a boca e escorre em pingos; entre eles vê-se o gargalo escuro. No frasco aberto só fica a que escorreu, e o beiço do vidro à vista
    topo = ((19.4, 122.4),) if aberto else ((22.0, 125.6), (19.6, 129.6), (15.4, 131.0))
    if leve:
        o.poe("cera", torno(((18.2, 109.8), (22.0, 120), *(topo if aberto else ((21.4, 128.2), topo[-1]))), volta(10)))
    else:
        a = np.sort(np.concatenate([PINGOS + d for d in (-.27, -.125, .125, .27)]) % TAU)
        k, queda = pingo(a)
        an = []
        for f, fora in ((1.0, .2), (.86, 2.6), (.45, 2.6), (.0, 2.8)):
            zz = 121.5 - f * queda * k - f * 1.5
            an.append((np.where(k > .5, raio(zz) + fora, 19.4 + 2.2 * (1 - f)), zz))
        an += [(0 * a + r_, 0 * a + z_) for r_, z_ in topo]
        o.poe("cera", [np.stack([r * np.cos(a), r * np.sin(a), zz], 1) for r, zz in an])
        o.poe("cera", torno(((16.2, 109.5), (16.8, 119), (20.4, 121.5)), volta(14)))                # o gargalo, por baixo da cera
    if aberto:
        o.poe("boca", torno(((19.6, 121.6), (16.4, 125.4), (13.2, 114)) if leve else ((19.6, 121.6), (18.2, 125), (14.2, 124.6), (13.2, 114)), volta(8) if leve else volta(18)), cima=True)
    else:
        o.poe("rolha", torno(((15.8, 128), (18.0, 145.6)) if leve else ((15.6, 128), (17.8, 143.6), (16.2, 146)), volta(9) if leve else volta(16)), cima=True)
    r = raio(97.0)
    o.poe("cordao", torno(((24.6, 92.8), (21.0, 100.8)) if leve else ((r + 1, 92.6), (r + 4.6, 93.8), (r + 3.2, 96.4), (r + 4.0, 98.6), (r - .5, 100.8)), volta(8) if leve else volta(20)))
    b = math.radians(OSSINHO)
    lado = np.array([math.cos(b), math.sin(b), 0])
    for peca, z, fora, k in (("cordel", np.linspace(68, 96, 2 if leve else 5), 2.4, 3 if leve else 4),
                             ("ossinho", np.array([43.5, 47, 58, 66.5, 70.2]) if leve else np.array([43.4, 44.6, 48.0, 52.5, 59, 65.5, 69, 70.6]), 4.2, 5 if leve else 8)):
        c = lado * (raio(z) + fora)[:, None] + np.array([0, 0, 1.0]) * z[:, None]
        ra = rb = 1.3
        if peca == "ossinho":
            rb = PchipInterpolator((43.4, 44.6, 48, 53, 60, 65, 69, 70.6), (1.4, 3.6, 4.5, 2.9, 2.7, 3.6, 4.6, 1.6))(z) * (1.12 if leve else 1)
            ra = .80 * rb
        o.poe(peca, cano(c, ra, rb, k, lado), baixo=peca == "ossinho", cima=peca == "ossinho")
    return o.malha()


# ==========================================================================
# Pintura: tudo sai da posição e da peça, por isso a cheia e a leve levam a mesma
# ==========================================================================
FERRO, QUINA, CERA, CORTICA, COURO, OSSO = "#4A5058", "#C9D0D8", "#D9C592", "#A3723E", "#4A3226", "#D8CAA4"


def liquido(P, z):
    """Luz do preparado (linear): vermelho vivo com fios que rodam, miolo alaranjado; acima do nível só fica o clarão no vidro."""
    d = (P - np.array([0, 0, MEIO])) / 48
    torce = np.stack([T.ruido3(d.astype(np.float32), .80, 2101 + k, 2) for k in range(3)], 1) - .5
    w = (d * np.array([1, 1, 1.35]) + .95 * torce).astype(np.float32)
    f = .76 * T.ruido3(w, .40, 2111, 2) + .24 * T.ruido3(w, .15, 2112, 2)
    f = np.clip((f - .33) / .36, 0, 1)
    f = np.clip(f * (.60 + .55 * np.exp(-((z - 42) / 26) ** 2)), 0, 1)[:, None]
    c = [L(k) for k in ("#B80A0A", "#F21612", "#FF4C32")]
    luz = np.where(f < .5, c[0] + (c[1] - c[0]) * f / .5, c[1] + (c[2] - c[1]) * np.maximum(f - .5, 0) / .5)
    d1, _, ident = T.voronoi3((P / 1000).astype(np.float32), .011, 2120)      # bolhas miúdas
    luz += (sd(.13, .08, d1) * (ident < .30))[:, None] * (L("#FFC08A") - luz) * .8
    cima = sd(NIVEL - .3, NIVEL + .5, z)[:, None]
    vazio = L("#A01212")[None] * (.55 + .5 * sd(98, 78, z)[:, None])
    luz = luz * (1 - cima) + vazio * cima
    linha = np.exp(-((z - NIVEL) / 1.0) ** 2)[:, None]
    return luz * (1 - .75 * linha) + L("#FF8468")[None] * .75 * linha


def reflexo(a, z):
    """0 a 1: a janela que se vê no vidro. Quatro tiras altas, desiguais, com um quadrado mais fraco ao lado: há sempre uma à vista."""
    k = np.zeros(len(a))
    for g, larg, z0, z1, forte in ((-38, 5.2, 50, 87, 1), (52, 4.4, 54, 86, .85), (143, 5.4, 48, 87, 1), (232, 4.6, 52, 86, .9)):
        for desvio, w, b, t, q in ((0, larg, z0, z1, forte), (-31, 6.5, 57, 72, .42), (-29, 4.5, 38, 49, .18)):
            d = np.degrees(np.angle(np.exp(1j * (a - math.radians(g + desvio)))))
            k = np.maximum(k, q * sd(w + 1.0, w - .6, np.abs(d)) * sd(b - 1, b + 1.2, z) * sd(t + 1, t - 1.2, z))
    return k


def ferro(P, quina, sem):
    p = (P / 1000).astype(np.float32)
    m1, m2, m3 = T.ruido3(p, .030, sem, 3), T.ruido3(p, .009, sem + 1, 3), T.ruido3(p, .0026, sem + 2, 2)
    d1, _, cel = T.voronoi3(p + .003 * (m3[:, None] - .5), .0085, sem + 3)
    c = L(FERRO)[None] * (1 + .7 * (m2 - .5) + .5 * (m1 - .5) + .45 * (cel - .5))[:, None]
    k = np.clip(quina * (.55 + .8 * m2) + .22 * sd(.62, .9, .5 * m2 + .5 * cel), 0, 1)[:, None]
    c = c * (1 - .8 * k) + L(QUINA)[None] * .8 * k
    return c, .40 + .2 * (m2 - .5) - .08 * k[:, 0], .16 * np.clip(d1 / .6, 0, 1) + .09 * m2


def pintar(P, g, leve):
    """Cor, luz, rugosidade, metal e relevo (mm) de cada ponto."""
    n = len(P)
    a, z = np.arctan2(P[:, 1], P[:, 0]), P[:, 2]
    p = (P / 1000).astype(np.float32)
    cor, luz = np.zeros((n, 3)), np.zeros((n, 3))
    rug, met, h = np.full(n, .6), np.zeros(n), np.zeros(n)
    m1, m2, m3 = T.ruido3(p, .022, 2001, 3), T.ruido3(p, .0075, 2002, 3), T.ruido3(p, .0024, 2003, 3)

    q = g == G["vidro"]
    luz[q] = liquido(P[q], z[q])
    cor[q] = .12 * luz[q] + .5 * L("#4A0506")
    sobre = z[q] - beira_do_ninho(a[q], leve)
    beira = np.exp(-((sobre - 2.2) / (1.5 if leve else .95)) ** 2)
    ombro = np.exp(-((z[q] - 90.8) / 1.6) ** 2)
    r = np.clip(np.maximum.reduce([reflexo(a[q], z[q]), .62 * beira, .28 * ombro]), 0, 1)[:, None]
    luz[q] = luz[q] * (1 - .55 * sd(1.6, -.2, sobre)[:, None]) * (1 - .9 * r) + L("#FFB9AC")[None] * .42 * r
    cor[q] = cor[q] * (1 - r) + L("#FFF1EC")[None] * .80 * r
    rug[q] = .16

    for nome, sem in (("ninho", 2201), ("pe", 2211), ("cravo", 2221), ("colar", 2231), ("orelha", 2241)):
        q = g == G[nome]
        if not q.any():
            continue
        zz = z[q]
        abaixo = np.maximum(beira_do_ninho(a[q], leve) - zz, 0)
        if nome == "ninho":
            quina = np.exp(-(abaixo / (2.0 if leve else 1.5)) ** 2)
        elif nome == "pe":
            quina = np.maximum(np.exp(-((zz + 5.0) / 1.5) ** 2), .75 * np.exp(-((zz - 7.6) / 1.2) ** 2))
        elif nome == "colar":
            quina = np.maximum(np.exp(-((zz - COLAR[0] - .4) / 1.1) ** 2), np.exp(-((zz - COLAR[1] + .4) / 1.1) ** 2)) + .25 * np.exp(-((zz - 106) / 1.4) ** 2)
        else:
            quina = np.full(q.sum(), .55 if nome == "cravo" else .30)
        cor[q], rug[q], h[q] = ferro(P[q], quina, sem)
        if nome == "pe":                                                     # por baixo, o pé é um anel: ao beber vê-se o fundo do vidro aceso, e não uma tampa cinzenta
            r = np.hypot(P[q, 0], P[q, 1])
            k = (sd(17.4, 16.2, r) * (zz < -6.9))[:, None]
            fundo = liquido(P[q] + np.array([0, 0, 14.0]), zz + 14) * (1 - .6 * sd(9, 16.5, r)[:, None])
            cor[q] = cor[q] * (1 - k) * (1 - .35 * (zz < -6.9)[:, None]) + .15 * fundo * k
            luz[q] = fundo * k
        met[q] = .35                                                         # metal só em parte, como na Varinha: no jogo não há mapa de ambiente
        if nome == "ninho":
            d = np.hypot(np.angle(np.exp(4j * a[q])) / 4 * 48, zz - 33)      # à volta do cravo: sombra; na leve, o próprio cravo
            cor[q] *= (1 - .55 * np.exp(-((d - 4.3) / 1.1) ** 2))[:, None]
            if leve:
                k = sd(3.9, 3.1, d)[:, None]
                cor[q] = cor[q] * (1 - k) + L(QUINA)[None] * (.35 + .35 * sd(-3, 3, zz - 33)[:, None]) * k
            luz[q] = L("#FF2A18")[None] * .035 * np.exp(-(abaixo / 5) ** 2)[:, None]
            cor[q] *= (1 - .45 * sd(16, 8, zz))[:, None]
    q = g == G["cera"]
    k, queda = pingo(a[q])
    tapa = np.maximum(sd(118.2, 119.8, z[q]), (k > .42) * sd(-1.2, .3, z[q] - (121 - queda)))                  # onde há cera; o resto é o gargalo
    c = L(CERA)[None] * (.86 + .5 * (m1[q] - .5) + .25 * (m2[q] - .5))[:, None]
    c *= (.62 + .38 * sd(110, 124, z[q]))[:, None] * (1 - .28 * np.exp(-((k - .42) / .16) ** 2) * sd(121, 118, z[q]))[:, None]
    fundo = L("#5B3A20")[None] * (.5 + .7 * m2[q])[:, None]
    cor[q] = c * tapa[:, None] + fundo * (1 - tapa[:, None])
    rug[q], h[q] = .42 + .25 * (1 - tapa), .5 * m1[q] + .12 * m2[q] + (.8 * tapa if leve else 0)
    q = g == G["rolha"]
    if q.any():
        d1, _, ident = T.voronoi3(p[q] * np.array([1, 1, .6], np.float32), .0036, 2301)
        poro = sd(.30, .12, d1) * (ident < .35)
        c = L(CORTICA)[None] * (.86 + .75 * (m2[q] - .5) + .5 * (m3[q] - .5))[:, None] * (1 - .5 * poro)[:, None]
        cor[q] = c * (1 + .28 * np.exp(-((z[q] - 145) / 1.3) ** 2) - .45 * sd(133, 129, z[q]))[:, None]
        rug[q], h[q] = .88, .25 * m3[q] - .5 * poro
    q = g == G["boca"]
    if q.any():                                                              # o beiço do vidro, claro, e o escuro lá dentro com o clarão do líquido
        dentro = sd(14.6, 13.6, np.hypot(P[q, 0], P[q, 1]))[:, None]
        cor[q] = L("#D9A59A")[None] * (1 - dentro) + L("#2A0506")[None] * dentro
        luz[q] = L("#A31410")[None] * (.10 + .40 * dentro)
        rug[q] = .18
    for nome in ("cordao", "cordel"):
        q = g == G[nome]
        fio = .5 + .5 * np.cos(TAU * ((z[q] - 93) / 3.9 + a[q] / TAU)) if nome == "cordao" else np.ones(q.sum())
        cor[q] = L(COURO)[None] * (.45 + .75 * fio + .6 * (m3[q] - .5))[:, None]
        rug[q], h[q] = .66, .5 * fio
    q = g == G["ossinho"]
    pontas = np.maximum(sd(50, 45, z[q]), sd(64, 69, z[q]))
    c = L(OSSO)[None] * (.98 + .35 * (m2[q] - .5) - .18 * pontas)[:, None]
    d1, _, ident = T.voronoi3(p[q], .0026, 2401)
    cor[q] = c * (1 - .6 * sd(.34, .15, d1) * (ident < .16 + .2 * pontas))[:, None]
    rug[q], h[q] = .6, .15 * m2[q]
    luz[q] = L("#FF2A18")[None] * .03
    return cor, luz, rug, met, h


def oclusao(m, P, N, raios=40, alcance=30.0):
    """Quanto céu cada ponto vê, com um raio curto: é a sombra das juntas."""
    arv = BVHTree.FromPolygons(m.V.tolist(), m.F.tolist())
    r = np.random.default_rng(5)
    u, v = (np.arange(raios) + .5) / raios, TAU * ((np.arange(raios) * .618034) % 1)
    s = np.stack([np.sqrt(u) * np.cos(v), np.sqrt(u) * np.sin(v), np.sqrt(1 - u)], 1)
    k = np.zeros(len(P))
    for i, (p, n) in enumerate(zip(P, N)):
        x = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0))
        x /= np.linalg.norm(x)
        y, g = np.cross(n, x), r.uniform(0, TAU)
        for d in s @ np.stack([x * math.cos(g) + y * math.sin(g), y * math.cos(g) - x * math.sin(g), n]):
            t = arv.ray_cast((p + n * .25).tolist(), d.tolist(), alcance)[3]
            k[i] += 0 if t is None else 1 - (t / alcance) ** .7
    return 1 - k / raios


# ==========================================================================
# Ficheiro
# ==========================================================================
def fazer(leve, alvo, aberto=False):
    px = 256 if leve else 1024
    m = modelar(leve, aberto)
    dens = np.array([DENSIDADE[x] for x in PECAS])[m.g]
    mm = M.Malha(m.V / 1000, m.F, m.W)                                       # o abrir_uv conta em metros
    mm.g = m.g
    uv, carta, uso = X.abrir_uv(mm, dens, px, 1.5 if leve else 3.0)
    nc = X.normais_canto(mm, carta, 48)
    ss = 3 if leve else 2                                                    # pinta maior e encolhe
    lado = px * ss
    face, bar = X._raster(uv, lado)
    k = face >= 0
    f, b = face[k], bar[k].astype(float)
    P = np.einsum("ij,ijk->ik", b, m.V[m.F[f]])
    N = M.unit(np.einsum("ij,ijk->ik", b, nc[f]))
    g = m.g[f]
    cor, luz, rug, met, h = pintar(P, g, leve)
    # sombra das juntas: em poucos pontos, espalhada pelos vizinhos da mesma peça
    q = np.random.default_rng(2).choice(len(P), min(len(P), 26000), replace=False)
    ao = oclusao(m, P[q], N[q])
    chave = np.c_[P, g * 1000.0]
    d, i = cKDTree(chave[q]).query(chave, k=6)
    w = 1 / (d + .3)
    ao = (ao[i] * w).sum(1) / w.sum(1)
    ao = np.where(g == G["vidro"], .5 + .5 * ao, ao)
    cor = cor * (.42 + .58 * ao)[:, None]
    # relevo: inclinação do `h` no próprio atlas, em mm por mm
    H, conta = np.zeros((lado, lado), np.float32), k.astype(np.float32)
    H[k] = h
    H = np.where(k, H, ndi.gaussian_filter(H, 1.5) / np.maximum(ndi.gaussian_filter(conta, 1.5), 1e-3))
    T3, U3 = m.V[m.F], uv * lado
    e1, e2 = U3[:, 1] - U3[:, 0], U3[:, 2] - U3[:, 0]
    por_mm = np.sqrt(np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / np.maximum(np.linalg.norm(np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0]), axis=1), 1e-9))
    du, dv = ndi.sobel(H, 1) / 8, ndi.sobel(H, 0) / 8
    nrm = M.unit(np.stack([-du[k] * por_mm[f], -dv[k] * por_mm[f], np.ones(k.sum())], 1))
    perto = ndi.distance_transform_edt(~k, return_distances=False, return_indices=True)

    def imagem(v):
        a = np.zeros((lado, lado, v.shape[1]), np.float32)
        a[k] = v
        return a[perto[0], perto[1]].reshape(px, ss, px, ss, -1).mean((1, 3))[::-1]                 # a imagem do glTF começa em cima
    nr = imagem(nrm)
    nr = M.unit(nr.reshape(-1, 3)).reshape(nr.shape)
    q = (86, 82, 80, 86) if leve else (90, 88, 86, 90)
    imgs = [("cor", GA._jpg(X.srgb(imagem(cor)), q[0])), ("nrm", GA._jpg(nr * .5 + .5, q[1])), ("orm", GA._jpg(imagem(np.c_[ao, rug, met]), q[2])), ("luz", GA._jpg(X.srgb(imagem(luz)), q[3]))]
    kb = gravar(alvo, m, uv, nc, imgs) / 1024
    r = np.hypot(m.V[:, 0], m.V[:, 1])
    print(f"[frasco] {alvo.parent.name}/{alvo.name}: {len(m.F)} triângulos, {px} px, atlas {uso:.0%} cheio, {kb:.0f} KB;", {x: int((m.g == i).sum()) for x, i in G.items()},
          f"raio maior do ninho {r[np.unique(m.F[m.g == G['ninho']])].max():.1f} mm, do gargalo {r[np.unique(m.F[np.isin(m.g, [G['colar'], G['cera']])])].max():.1f} mm", flush=True)


def gravar(caminho, m, uv, nc, imgs):
    """Um .glb de uma malha solta: um nó, um material opaco, quatro imagens."""
    eixo = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)                                    # noqa: E731
    uvu = np.round(np.c_[uv.reshape(-1, 2)[:, 0], 1 - uv.reshape(-1, 2)[:, 1]] * 65535).clip(0, 65535).astype(np.uint16)
    _, ini, inv = np.unique(np.c_[m.F.ravel(), uvu, np.round(nc.reshape(-1, 3) * 100)].astype(np.int64), axis=0, return_index=True, return_inverse=True)
    pos = (eixo(m.V[m.F.ravel()[ini]] - np.array([0, 0, MEIO])) / 1000).astype(np.float32)
    nor = eixo(M.unit(nc.reshape(-1, 3)[ini])).astype(np.float32)
    buf, vistas = bytearray(), []

    def vista(b, **kk):
        while len(buf) % 4:
            buf.append(0)
        vistas.append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(b)} | kk)
        buf.extend(b)
        return len(vistas) - 1
    acc = [{"bufferView": vista(pos.tobytes(), target=34962), "componentType": 5126, "count": len(pos), "type": "VEC3", "min": pos.min(0).tolist(), "max": pos.max(0).tolist()},
           {"bufferView": vista(nor.tobytes(), target=34962), "componentType": 5126, "count": len(pos), "type": "VEC3"},
           {"bufferView": vista(uvu[ini].tobytes(), target=34962), "componentType": 5123, "normalized": True, "count": len(pos), "type": "VEC2"},
           {"bufferView": vista(inv.ravel().astype(np.uint16).tobytes(), target=34963), "componentType": 5123, "count": inv.size, "type": "SCALAR"}]
    nome = caminho.stem
    j = {"asset": {"version": "2.0", "generator": "estudio: kits/frasco.py"}, "scene": 0, "scenes": [{"name": "Scene", "nodes": [0]}], "nodes": [{"name": nome, "mesh": 0}],
         "meshes": [{"name": nome, "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "indices": 3, "material": 0}]}], "accessors": acc,
         "materials": [{"name": nome, "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 2}}, "normalTexture": {"index": 1},
                        "occlusionTexture": {"index": 2}, "emissiveTexture": {"index": 3}, "emissiveFactor": [1.0, 1.0, 1.0],
                        "extensions": {"KHR_materials_specular": {"specularFactor": .5}, "KHR_materials_emissive_strength": {"emissiveStrength": FORCA}}}],
         "samplers": [{"magFilter": 9729, "minFilter": 9987}], "textures": [{"sampler": 0, "source": i} for i in range(4)],
         "images": [{"bufferView": vista(b), "mimeType": "image/jpeg", "name": f"{nome}_{n}"} for n, b in imgs], "extensionsUsed": ["KHR_materials_emissive_strength", "KHR_materials_specular"]}
    j["bufferViews"], j["buffers"] = vistas, [{"byteLength": len(buf)}]
    t = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
    t += b" " * (-len(t) % 4)
    buf += b"\0" * (-len(buf) % 4)
    j_ = struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(buf), b"BIN\0") + bytes(buf)
    caminho.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(j_)) + j_)
    return 12 + len(j_)


# ==========================================================================
# Ícone
# ==========================================================================
def icone(trab):
    """O ícone do botão, da mesma cena da prancha (vidro de verdade): tombado, cheio até ao gargalo, fundo transparente, sem aro."""
    from PIL import Image
    pasta = AQUI.parent / "conceitos"
    sys.path.insert(0, str(pasta))
    espec = importlib.util.spec_from_file_location("frasco_da_prancha", pasta / "frasco.py")          # tem o mesmo nome deste
    C = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(C)
    trab.mkdir(parents=True, exist_ok=True)
    C.ver_formas(types.SimpleNamespace(trab=trab.resolve(), so="icone", formas="A", amostras=64, escala=1.0, apagada=False))
    im = Image.open(trab / "icone_A.png").convert("RGBA")
    x0, y0, x1, y1 = im.getchannel("A").point(lambda v: 255 * (v > 12)).getbbox()
    lado = round(max(x1 - x0, y1 - y0) * 1.05)
    q = Image.new("RGBA", (lado, lado))
    q.paste(im.crop((x0, y0, x1, y1)), ((lado - x1 + x0) // 2, (lado - y1 + y0) // 2))
    a = np.asarray(q, np.float32) / 255                                      # encolhe com a cor já multiplicada, para a beira não ganhar halo escuro
    a = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
    pasta = AQUI / "icones"
    pasta.mkdir(exist_ok=True)
    for n in (256, 96):
        r = np.dstack([np.asarray(Image.fromarray(a[..., i]).resize((n, n), Image.LANCZOS)) for i in range(4)]).clip(0, 1)
        r[..., :3] = np.where(r[..., 3:] > 1e-3, r[..., :3] / np.maximum(r[..., 3:], 1e-3), 0).clip(0, 1)
        Image.fromarray((r * 255 + .5).astype(np.uint8)).save(pasta / f"{NOME}_{n}.png", optimize=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--icone", type=pathlib.Path)
    ap.add_argument("--saida", type=pathlib.Path, default=AQUI, help="outra pasta para glb/ e glb_leve/, para provas")
    a_ = ap.parse_args()
    if a_.icone:
        icone(a_.icone)
    else:
        for pasta_ in ("glb", "glb_leve"):
            (a_.saida / pasta_).mkdir(parents=True, exist_ok=True)
        fazer(False, a_.saida / "glb" / f"{NOME}.glb")
        fazer(True, a_.saida / "glb_leve" / f"{NOME}.glb")
        fazer(True, a_.saida / "glb_leve" / f"{NOME}_aberto.glb", aberto=True)
