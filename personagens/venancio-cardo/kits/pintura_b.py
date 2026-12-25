"""Pintura da segunda família: pele de carneiro, crina, linho e chumbo; corda, bronze e osso são os pintores de pintura.py.

Empresta o `pintar_kit` (uma textura por encaixe) com a paleta e as superfícies daqui e devolve tudo no fim, como em arma_b.py.
Além dos campos de sempre, cada peça de pano traz a sua régua em atributos de vértice (`fb_*`, de 0 a 1): distância à beira,
altura no pano, costura. `MASCARAS` guarda, por texel, o que é metal, pano, tinta: é o que muda de um nível para o outro.
"""
from __future__ import annotations

import contextlib
import json
import math
import types

import numpy as np

import texturas as T

L, sd = T.lin_hex, T.suave_degrau
REGUAS = ("fb_v", "fb_e", "fb_dentro")
LADO = {"pernas": 1024, "peito": 1024, "cabeca": 1024, "bracos": 1024, "pes": 512, "carta": 512}
BRACO = {}                                                                  # punho e direção do antebraço direito, deixados por miudos_b.py
CARTA = (.030, 1.375)                                                       # x e z do meio da carta (m): o alfinete precisa de gola por baixo
ESTADO = {}                                                                 # por texel: a peça pintada agora e as máscaras dela
EIXO = np.array([0.0, -0.045, 0.0], np.float32)


def _mix(a, b, k):
    return a + (b - a) * np.clip(k, 0, 1)[:, None]


def _tangente(n, d):
    """Direção `d` deitada na superfície."""
    e = d - n * (d * n).sum(1, keepdims=True)
    return (e / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-5)).astype(np.float32)


def _pelo(pos, e, celula, semente, comp, n=7):
    import pintura as PT
    return PT._estica(PT._fio(pos, e, celula, semente, 1, comp, n))


def pelego(g, p, pal):
    """Pele de carneiro com a lã curta: tufos de 12 a 18 que caem, cada um com o seu rumo, fio a fio; terra na barra e, na borda
    de cima, o ponto grande de linho que aperta a lã. Por dentro da barra vê-se o couro."""
    pos, n = g["pos"], g["nrm"]
    m1, m2, m3 = T.ruido3(pos, .060, 901, 3), T.ruido3(pos, .014, 902, 3), T.ruido3(pos, .0030, 903, 2)
    torto = np.stack([T.ruido3(pos, .015, 904 + k, 2) - .5 for k in range(3)], 1)
    q = (pos + .014 * torto) * np.array([1, 1, .75], np.float32)
    # novelo: bolinhas de lã sem contorno, de dois tamanhos; o vão entre elas é macio e os fios passam por cima
    b1, b2 = np.abs(2 * T.ruido3(q, .0165, 907, 1) - 1), np.abs(2 * T.ruido3(q, .0085, 908, 1) - 1)
    alto = np.clip(.62 * np.clip(b1 / .55, 0, 1) ** .6 + .38 * np.clip(b2 / .55, 0, 1) ** .7, 0, 1)
    # rumo do fio: cai, mas enrola
    giro = 5.5 * (T.ruido3(pos, .019, 911, 2) - .5) + 3.0 * (T.ruido3(pos, .0075, 912, 1) - .5)
    cai = _tangente(n, np.tile(np.array([0, 0, -1], np.float32), (len(pos), 1)))
    lado = np.cross(n, cai)
    e = (cai * np.cos(giro)[:, None] + lado * np.sin(giro)[:, None]).astype(np.float32)
    f1, f2 = _pelo(pos, e, .0014, 909, .0055, 9), _pelo(pos, e, .0034, 910, .0085, 7)
    raiz = sd(.52, .12, alto + .55 * (f2 - .5) + .30 * (f1 - .5)) * (.6 + .6 * m2)
    k = .70 + .22 * (alto - .5) + .50 * (f1 - .5) + .34 * (f2 - .5) + .34 * (m1 - .5)
    c = L(pal["pelego"]["hex"])[None] * np.clip(k, .12, 1.6)[:, None]
    c = _mix(c, L("#C9BB9A")[None] * (.72 + .5 * f1)[:, None], .55 * sd(.50, .95, .55 * alto + .45 * f2))
    c = _mix(c, L("#8A7750")[None] * (.5 + .7 * f2)[:, None], .45 * sd(.55, .80, m1 + .2 * (m2 - .5)))         # gordura da lã, amarela
    c = _mix(c, L("#5A4C36")[None] * (.55 + .6 * m3)[:, None], .62 * raiz)
    # terra: sobe pelos fios, mais nas cristas
    suja = np.clip(sd(.115, .040, pos[:, 2] + .035 * (m1 - .5) + .020 * (f2 - .5)) * (.55 + .6 * m2) + .25 * sd(.6, .85, m1), 0, 1)
    c = _mix(c, L("#6E6048")[None] * (.40 + .55 * f1 + .35 * m2)[:, None], .80 * suja)
    h = 2.3 * alto + .85 * f1 + 1.0 * f2
    # ---- ponto grande na borda de cima
    v = g["fb_v"] * 200
    a = np.arctan2(pos[:, 0], -pos[:, 1])
    PASSO, R = 23.0, 330.0
    u = a * R / PASSO
    i = np.floor(u)
    ac = np.modf(np.abs(np.sin(i * 12.9898) * 43758.5))[0]
    fu = (u - i - .5) * PASSO + (v - 11) * .42 + (ac - .5) * 5                 # deitado
    comp = 8.0 + 2.0 * (ac - .5)
    linha = np.hypot(fu / 1.9, np.maximum(np.abs(v - 11) - comp, 0) / 1.9)
    fora = g["fb_dentro"] < .3
    ponto = sd(1.15, .80, linha) * fora
    aperto = np.exp(-(np.maximum(linha - 1, 0) / 1.9) ** 2) * fora
    fio = .5 + .5 * np.sin((fu * 1.2 + v) * 1.9)
    c = c * (1 - .55 * aperto * (1 - ponto))[:, None]
    c = _mix(c, L("#CFC4A6")[None] * (.55 + .40 * fio + .25 * (m3 - .5))[:, None], ponto)
    h = h * (1 - .8 * aperto) - 1.6 * aperto * (1 - ponto) + ponto * (1.4 * np.sqrt(np.clip(1 - linha ** 2, 0, 1)) + .30 * fio)
    # ---- couro do avesso
    dentro = sd(.35, .6, g["fb_dentro"])
    couro = L("#8E7A56")[None] * (.45 + .5 * m1 + .3 * (m3 - .5))[:, None]
    c = _mix(c, couro, dentro)
    h = h * (1 - dentro) + dentro * .3 * m3
    c = c * (.30 + .70 * g["ao"] ** .9)[:, None]
    return dict(cor=np.clip(c, 0, 1).astype(np.float32), rug=np.full(len(pos), .96, np.float32), met=np.zeros(len(pos), np.float32), h=h.astype(np.float32),
                mascara=dict(pano=1 - ponto))


def crina(g, p, pal):
    """Pano de crina: trama grossa de fio duro, com cerdas soltas que saem para baixo; quase preto, brilho ao comprido e pontas
    queimadas de sol. Na franja só há cerda."""
    pos, n = g["pos"], g["nrm"]
    m1, m2, m3 = T.ruido3(pos, .050, 921, 3), T.ruido3(pos, .012, 922, 3), T.ruido3(pos, .0026, 923, 2)
    franja = g["nome"] == "franja"
    r = pos - EIXO
    a = np.arctan2(r[:, 0], -r[:, 1])
    s = g["fb_v"] * .400
    raio = _tangente(n, (unit2(r) + np.array([0, 0, -.55], np.float32)).astype(np.float32))
    lado = np.cross(n, raio)
    u = a * .235 + .0011 * np.sin(s / .013 + 3 * m1) + .0022 * (m2 - .5)
    v = s + .0022 * (T.ruido3(pos, .016, 924, 2) - .5)
    tom, alt = T.trama_fios(u, v, g["texel_m"], .0040, "tafeta", 31)
    tom, alt = np.where(franja, 0, tom), np.where(franja, .5, alt)
    # cerdas: por dentro do fio e soltas por cima, em dois rumos
    c1 = _pelo(pos, raio, .0010, 925, .011, 9)
    c2 = _pelo(pos, (raio * .80 + lado * .60).astype(np.float32), .0011, 926, .013, 9)
    c3 = _pelo(pos, (raio * .72 - lado * .69).astype(np.float32), .0011, 927, .012, 9)
    solta = np.maximum(sd(.80, .93, c2) * sd(.40, .62, m2), sd(.82, .94, c3) * sd(.62, .42, m2))
    beira = np.where(franja, .35 + .4 * c1, sd(26, 4, g["fb_e"] * 60) * .55)
    k = .28 + .15 * tom + .46 * (c1 - .5) + .34 * (m1 - .5) + .22 * (alt - .5)
    cor = L(pal["crina"]["hex"])[None] * np.clip(k, .15, 2)[:, None]
    cor = _mix(cor, L("#15100C")[None] * np.ones((len(pos), 1), np.float32), .75 * np.where(franja, sd(.35, .08, c1), sd(.36, .16, alt)))
    cor = _mix(cor, L("#6A5A48")[None] * (.65 + .6 * c1)[:, None], np.clip(.34 * solta + .22 * beira * sd(.45, .85, c1) + .03 * sd(.6, .85, m1), 0, .6))
    pena = sd(.62, .80, m1 + .25 * (m3 - .5)) * .10                                                                     # cinza que ficou na trama
    cor = _mix(cor, L("#8A8272")[None] * np.ones((len(pos), 1), np.float32), pena * (1 - np.where(franja, 1, alt)))
    cor = cor * (.35 + .65 * g["ao"] ** .9)[:, None]
    h = np.where(franja, 1.1 * c1, 1.55 * alt + .45 * c1) + .55 * solta
    return dict(cor=np.clip(cor, 0, 1).astype(np.float32), rug=np.clip(.72 - .10 * (c1 - .5) + .12 * (1 - alt), .5, .95).astype(np.float32),
                met=np.zeros(len(pos), np.float32), h=h.astype(np.float32), mascara=dict(pano=1.0))


COSTURAS = (-52.0, 0.0, 52.0)                                                 # as três da touca, em graus em volta do eixo testa-nuca
POLO_Z = 1.648


def gomo(P):
    """Graus em volta do eixo que vai da testa à nuca (0 no alto)."""
    return np.degrees(np.arctan2(P[:, 0], P[:, 2] - POLO_Z))


def ate_a_costura(P):
    """mm até a costura mais perto da touca (com sinal do lado)."""
    r = np.hypot(P[:, 0], P[:, 2] - POLO_Z) * 1000
    d = np.stack([(gomo(P) - c) * math.pi / 180 * r for c in COSTURAS], 1)
    return d[np.arange(len(P)), np.abs(d).argmin(1)]


def unit2(r):
    q = r.copy()
    q[:, 2] = 0
    return q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-5)


def no_braco(pos):
    """Manga: (mm acima do punho, ângulo em volta: 0 no dorso, + para a frente). A esquerda mede-se no espelho."""
    q = pos * np.array([1, 1, 1], np.float32)
    q[:, 0] = -np.abs(q[:, 0])
    r = q - BRACO["punho"].astype(np.float32)
    d = BRACO["d"].astype(np.float32)
    b = r @ d
    r = r - b[:, None] * d
    return b * 1000, np.arctan2(-r[:, 1], r[:, 2])


def risco(x, y, a, b, meia):
    """1 dentro do traço de `a` a `b` (mm), com a ponta que afina."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    k = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1)
    e = np.hypot(x - a[0] - k * d[0], y - a[1] - k * d[1])
    w = meia * (1 - .6 * k)
    return sd(w + .35, w - .35, e)


def tinta_da_manga(g, m2, m3):
    """Quanto de tinta há em cada ponto: na boca direita, o arrasto da mão até uns 40; na esquerda, três provas de pena."""
    pos = g["pos"]
    b, a = no_braco(pos)
    dire, esq = g["nome"] == "manga_d", g["nome"] == "manga_e"
    b = b - 22.0
    x = a * 33.0                                                             # mm em volta, mais ou menos
    lado = .5 + .5 * np.cos(a - 2.2)                                         # o lado que encosta na mesa
    dedo = T.ruido3(np.stack([x * .001, b * .00016, 0 * x], 1).astype(np.float32), .0052, 971, 2)
    onda = T.ruido3(np.stack([x * .001, 0 * x, 0 * x], 1).astype(np.float32), .017, 972, 2)
    ate = 9 + 25 * lado + 20 * (onda - .5) + 26 * np.clip(dedo - .56, 0, 1) * lado
    chapa = sd(ate + 2.5, ate - 2.5, b + 4 * (m2 - .5))
    borra = .45 * sd(ate + 20, ate, b) * sd(.40, .72, dedo) * (.4 + .6 * lado)
    beira = np.exp(-((b - ate) / 1.7) ** 2) * .5                              # o anel escuro da mancha que secou
    d1, _, cel = T.voronoi3(pos, .0135, 973)
    pingo = sd(.17, .11, d1 / np.maximum(.2 + 1.2 * cel, .1)) * sd(.70, .74, cel) * sd(105, 45, b)
    k = np.where(dire, np.clip(np.max([chapa * (.86 + .3 * (m2 - .5)) + .14 * beira, borra, .9 * pingo], 0), 0, 1), 0)
    if esq.any():
        q = np.zeros(len(pos), np.float32)
        for u, v in (((-16, 74), (-9, 92)), ((-6, 72), (1, 91)), ((4, 71), (13, 86))):
            q = np.maximum(q, risco(x + 1.2 * np.sin(b / 4.0), b, u, v, 1.25))
        for u, v in (((14, 88), (5, 96)), ((-20, 98), (-4, 101))):
            q = np.maximum(q, .8 * risco(x, b + 1.0 * np.sin(x / 3.0), u, v, .8))
        k = np.where(esq, np.clip(q * (.75 + .5 * (m2 - .3)), 0, 1), k)
    return k.astype(np.float32), b, x


def sola(g, p, pal):
    """Freixo da sola: veio reto do calcanhar aos dedos, topo serrado nas pontas, gasto e lustroso onde o pé pisa, terra na beira."""
    pos, n = g["pos"], g["nrm"]
    m1, m2, m3 = T.ruido3(pos, .035, 981, 3), T.ruido3(pos, .009, 982, 3), T.ruido3(pos, .0022, 983, 2)
    q = pos * np.array([1, .07, 1], np.float32) + np.stack([.0016 * np.sin(pos[:, 1] / .021), 0 * m1, 0 * m1], 1).astype(np.float32)
    v1, v2 = T.ruido3(q, .0062, 984, 3), T.ruido3(q, .0017, 985, 2)
    poro = sd(.70, .84, T.ruido3(pos * np.array([1, .16, 1], np.float32), .0013, 986, 1)) * sd(.42, .6, v1)
    topo = np.abs(n[:, 1]) > .75
    aneis = .5 + .5 * np.sin((np.hypot(pos[:, 0] - .19 * np.sign(pos[:, 0]), pos[:, 2] + .03)) / .00042)
    v = np.where(topo, .35 + .4 * aneis, v1)
    k = .74 + .62 * (v - .5) + .34 * (v2 - .5) - .42 * poro + .24 * (m1 - .5)
    c = L(pal["sola"]["hex"])[None] * np.clip(k, .15, 1.6)[:, None]
    fio = np.exp(-(g["viva"] / .0016) ** 1.2)
    c = _mix(c, L("#B9AA8C")[None] * (.7 + .5 * m3)[:, None], .55 * fio * (.4 + .8 * m2))
    terra = np.clip(sd(.0075, .0015, pos[:, 2] + .004 * (m2 - .5)) * .8 + .5 * sd(.6, .8, m1), 0, 1)
    c = _mix(c, L("#4A3E2C")[None] * (.5 + .7 * m3)[:, None], .70 * terra)
    c = _mix(c, L("#2B231A")[None] * np.ones((len(pos), 1), np.float32), .60 * np.clip(sd(.75, .25, g["ao"]) + .8 * np.exp(-(g["junta"] / .002) ** 1.3), 0, 1))
    c = c * (.40 + .60 * g["ao"])[:, None]
    return dict(cor=np.clip(c, 0, 1).astype(np.float32), rug=np.clip(.86 - .12 * sd(.55, .8, m1), .7, .92).astype(np.float32), met=np.zeros(len(pos), np.float32),
                h=(.5 * v + .15 * v2 - .5 * poro).astype(np.float32), mascara=dict())


def pergaminho(g, p, pal):
    """Pele raspada: poro, veia clara, dobra suja de tanto abrir e fechar, e linhas de tinta que não chegam a ser letra."""
    pos = g["pos"]
    m1, m2, m3 = T.ruido3(pos, .018, 991, 3), T.ruido3(pos, .0045, 992, 3), T.ruido3(pos, .0011, 993, 2)
    x, y = (pos[:, 0] - CARTA[0]) * 1000, (pos[:, 2] - CARTA[1]) * 1000
    x, y = x + y * .087, y - x * .087
    d1, _, cel = T.voronoi3(pos, .0016, 994)
    poro = sd(.30, .12, d1) * sd(.45, .7, cel)
    veia = np.exp(-((T.ruido3(pos, .011, 995, 2) - .5) / .012) ** 2) * sd(.5, .7, m1)
    k = .84 + .30 * (m1 - .5) + .18 * (m2 - .5) + .10 * (m3 - .5) - .16 * poro + .10 * veia
    c = L(pal["pergaminho"]["hex"])[None] * k[:, None]
    mao = np.clip(sd(.52, .78, m1) * .5 + np.exp(-(g["viva"] / .0020) ** 1.1) * .75, 0, 1)
    c = _mix(c, L("#6B5230")[None] * (.7 + .5 * m2)[:, None], .55 * mao)
    # linhas: traço que sobe e desce sem formar letra, com palavras de tamanhos desiguais
    lin = np.zeros(len(pos), np.float32)
    frente = g["nrm"][:, 1] < -.3
    for i, y0 in enumerate((27, 21.5, 16, 10.5, -13, -18.5, -24, -29)):
        f = np.sin(x * 1.9 + 3 * i) * .9 + np.sin(x * 3.7 + 1.3 * i) * .7 + .5 * np.sin(x * .7 + i)
        pal_ = sd(.40, .46, T.ruido3(np.stack([x * .001, np.full(len(x), .01 * i), 0 * x], 1).astype(np.float32), .0042, 996, 1))
        fim = sd(18.5 - 6 * ((i * 7) % 5) / 4, 17.5 - 6 * ((i * 7) % 5) / 4, x) * sd(-17.5, -16.5, x)
        lin = np.maximum(lin, sd(.75, .30, np.abs(y - y0 - f)) * pal_ * fim)
    tinta = lin * frente * (.60 + .5 * m2) * sd(.75, .55, m1)
    c = _mix(c, L("#2A2118")[None] * np.ones((len(pos), 1), np.float32), .80 * tinta)
    fresta = np.clip(sd(.80, .30, g["ao"]) + .7 * np.exp(-(g["junta"] / .0014) ** 1.3), 0, 1)
    c = _mix(c, L("#3A2C1A")[None] * np.ones((len(pos), 1), np.float32), .6 * fresta)
    c = c * (.40 + .60 * g["ao"])[:, None]
    return dict(cor=np.clip(c, 0, 1).astype(np.float32), rug=np.clip(.82 - .08 * mao + .05 * (m2 - .5), .6, .95).astype(np.float32), met=np.zeros(len(pos), np.float32),
                h=(.30 * m2 - .35 * poro + .25 * veia).astype(np.float32), mascara=dict(tinta=tinta))


def linho(g, p, pal):
    """Linho cru lavado muitas vezes: fio irregular com caroço, vinco de dobra, franzido na costura; encardido na testa e na beira."""
    pos, n = g["pos"], g["nrm"]
    m1, m2, m3 = T.ruido3(pos, .045, 941, 3), T.ruido3(pos, .011, 942, 3), T.ruido3(pos, .0024, 943, 2)
    touca = g["nome"] == "touca"
    boca = g["nome"] == "boca"
    # o fio corre da testa à nuca e de lado a lado; na tira, ao comprido
    xy = np.where(np.abs(n[:, 1:2]) > .75, np.tile([[1., 0, 0]], (len(pos), 1)), np.tile([[0., 1, 0]], (len(pos), 1))).astype(np.float32)
    urd = _tangente(n, xy)
    tra = np.cross(n, urd).astype(np.float32)
    f1, f2 = _pelo(pos, urd, .0011, 944, .010, 9), _pelo(pos, tra, .0011, 945, .008, 9)
    caro = sd(.80, .95, _pelo(pos, urd, .0021, 946, .014, 7)) + sd(.84, .96, _pelo(pos, tra, .0021, 947, .012, 7))
    # vincos: dobra larga e quina fina
    q1 = np.abs(T.ruido3(pos + .010 * (m2[:, None] - .5), .034, 948, 2) - .5)
    vinco = np.exp(-(q1 / .018) ** 2) * sd(.40, .66, m1)
    amassa = T.ruido3(pos, .019, 949, 2) - .5
    sujo = .55 * sd(.52, .78, m1) + .25 * sd(.55, .8, m2)
    c = np.zeros((len(pos), 3), np.float32)
    h = .36 * f1 + .36 * f2 + .45 * caro - .55 * vinco + 1.7 * amassa
    escuro = np.zeros(len(pos), np.float32)
    ponto = np.zeros(len(pos), np.float32)
    if touca.any():
        d = ate_a_costura(pos)                                                   # mm, com sinal
        e = g["fb_e"] * 60                                                     # mm até a beira
        y = pos[:, 1] * 1000
        ao_longo = np.where(np.abs(d) < 24, y, 0) + pos[:, 2] * 1000 * .55
        longe = np.abs(d)
        franze = np.exp(-(longe / 11) ** 2) * np.sin(ao_longo / 2.15 + 2.2 * m2 + np.sign(d)) * sd(2.0, 5.0, longe)
        h += np.where(touca, .85 * franze + 1.3 * np.exp(-(longe / 2.6) ** 2) - .9 * np.exp(-((longe - 5.2) / 1.5) ** 2), 0)
        fu = np.mod(ao_longo / 6.4, 1)
        tr = sd(.62, .52, np.abs(fu - .5) * 2) * np.exp(-((longe - 5.2) / .95) ** 2) * sd(13, 16, e)
        # beira virada de 12, cosida
        bar = np.exp(-((e - 12.6) / 1.1) ** 2)
        a = np.arctan2(pos[:, 0], pos[:, 1] + .055)
        fb = np.mod(a * 118 / 6.8, 1)
        tb = sd(.60, .50, np.abs(fb - .5) * 2) * np.exp(-((e - 9.6) / .9) ** 2)
        ponto = np.where(touca, np.clip(np.maximum(tr, tb), 0, 1), 0)
        escuro = np.where(touca, .62 * bar + .40 * np.exp(-((longe - 3.6) / 1.2) ** 2) + .20 * np.clip(-franze, 0, 1), 0)
        h += np.where(touca, .9 * sd(12.6, 11.4, e) - .7 * bar, 0) - .7 * ponto
        testa = sd(.045, -.150, pos[:, 1] + .05 * (m1 - .5)) * (.45 + .75 * m2)
        beira = sd(26, 3, e + 10 * (m1 - .5)) * .75
        mare = np.exp(-((testa - .42) / .045) ** 2) * .35                       # o anel que o suor deixa
        sujo = np.where(touca, np.clip(sujo + .80 * testa + .55 * beira + mare, 0, 1), sujo)
    if boca.any():                                                             # o hálito: úmida e escura no meio, puída em baixo
        meio = np.exp(-(pos[:, 0] / .020) ** 2 - ((pos[:, 2] - 1.545) / .011) ** 2)
        sujo = np.where(boca, np.clip(sujo + 1.0 * meio * (.6 + .6 * m2), 0, 1), sujo)
        escuro = np.where(boca, .30 * meio, escuro)
    tinta = np.zeros(len(pos), np.float32)
    manga = (g["nome"] == "manga_d") | (g["nome"] == "manga_e")
    if manga.any():
        tk, b, x = tinta_da_manga(g, m2, m3)
        e = np.minimum(b, 168 - b)                                             # mm até a boca mais perto
        fu = np.mod(x / 5.6, 1)
        tr = sd(.62, .52, np.abs(fu - .5) * 2) * np.exp(-((e - 8.4) / .85) ** 2)
        ponto = np.where(manga, tr * (1 - .6 * tk), ponto)
        h += np.where(manga, .8 * sd(11.0, 9.8, e) - .7 * np.exp(-((e - 11.0) / 1.0) ** 2) - .6 * tr, 0)
        escuro = np.where(manga, .5 * np.exp(-((e - 11.0) / 1.2) ** 2), escuro)
        rasgo = sd(14, 4, np.abs(np.abs(x) - 12)) * sd(44, 40, np.abs(b - 84)) * (g["nome"] == "manga_d")
        sujo = np.where(manga, np.clip(sujo + .45 * sd(20, 3, e) + .35 * rasgo * m1 + .5 * sd(.0, 60, 90 - b) * sd(.45, .7, m1), 0, 1), sujo)
        tinta = np.where(manga, tk, 0).astype(np.float32)
    k = .84 + .26 * (f1 - .5) + .26 * (f2 - .5) + .12 * caro + .30 * (m2 - .5) + .18 * (m3 - .5) - .14 * vinco
    c = L(pal["linho"]["hex"])[None] * k[:, None]
    c = _mix(c, L("#A3946F")[None] * (k * .92)[:, None], .82 * sujo)
    fresta = np.clip(.8 * g["cav"] + .9 * sd(.80, .30, g["ao"]) + .5 * np.exp(-(g["junta"] / .0016) ** 1.3), 0, 1)
    c = _mix(c, L("#5A4C34")[None] * (.6 + .6 * m3)[:, None], .60 * np.clip(fresta + escuro, 0, 1))
    c = _mix(c, L("#2B231A")[None] * np.ones((len(pos), 1), np.float32), .85 * ponto)
    if tinta.any():                                                            # tinta de ferro: preta onde secou grossa, azul-parda onde o pano a chupou
        fundo = L(pal["tinta"]["hex"])[None] * (.75 + .6 * (f1 - .5) + .5 * (f2 - .5) + .3 * m3)[:, None]
        c = _mix(c, L("#4B4A55")[None] * (k * .8)[:, None], sd(.03, .42, tinta))
        c = _mix(c, fundo, sd(.38, .85, tinta))
    c = c * (.36 + .64 * g["ao"])[:, None]
    return dict(cor=np.clip(c, 0, 1).astype(np.float32), rug=(.91 - .28 * sd(.4, .9, tinta)).astype(np.float32), met=np.zeros(len(pos), np.float32), h=h.astype(np.float32),
                mascara=dict(pano=1 - ponto, tinta=tinta))


def chumbo(g, p, pal):
    """Chumbo batido no cunho e gasto: baço, macio, com o alto do lábio alisado e o resto do cunho que já não se lê."""
    import pintura as PT
    r = PT.metal_nobre(g, dict(cor="chumbo", patina="#34363A", beira="#A9ADB1", rug=.62, claro=.92, escova=0., mossa=1.6, mancha=.40), pal)
    pos = g["pos"]
    gasto = T.ruido3(pos, .0052, 961, 2)
    marca = sd(.50, .60, gasto) - sd(.62, .72, gasto)
    r["h"] = r["h"] + .55 * marca
    r["cor"] = r["cor"] * (1 - .28 * sd(.60, .45, gasto))[:, None]
    return dict(r, met=r["met"] * .60, rug=np.clip(r["rug"], .55, .9), mascara=dict())


def _com_mascara(f, **m):
    """Pintor de pintura.py com a máscara da família junto."""
    return lambda g, p, pal: dict(f(g, p, pal), mascara=m)


def superficies(PT):
    return {
        "pelego": (pelego, {}), "crina": (crina, {}), "linho": (linho, {}), "chumbo": (chumbo, {}), "sola": (sola, {}), "pergaminho": (pergaminho, {}),
        "corda": (_com_mascara(PT.corda), dict(cor="corda", beira="#C9B98F", sujo="#2A2114")),
        "bronze": (_com_mascara(PT.metal_nobre, metal=1.0), dict(cor="bronze", patina="#2F3427", beira="#C09A5E", rug=.60, claro=.62, escova=.05, mossa=1.2, mancha=.70)),
        "osso_cru": (_com_mascara(PT.osso_claro), dict(cor="osso_cru", claro=.66, amarelo="#7D6238", encardido=.75, beira="#D8CBA6", sujo="#2B1E10", rug=.82, poro=.7, fenda=1.0)),
    }


def anotar(c, g, sup):
    """Guarda os campos da peça que se vai pintar, para as máscaras e para niveis_b.py."""
    ESTADO.clear()
    ESTADO.update(mask=c["mask"], sup=sup, m={}, g=g, ao=c["ao"], texel=c["texel_m"], r={})


def anotando(superficie):
    """As mesmas superfícies, guardando o que cada pintor devolve."""
    def f(nome, pintor):
        def f_(g, p, pal):
            r = pintor(g, p, pal)
            um = np.ones(len(g["pos"]), np.float32)
            ESTADO["m"][nome] = r.pop("mascara", {"bronze": dict(metal=um), "linho": dict(pano=um)}.get(nome, {}))
            ESTADO["r"][nome] = r
            return r
        return f_
    return {k: (f(k, x), p) for k, (x, p) in superficie.items()}


@contextlib.contextmanager
def emprestar(PT, pal):
    """O pintar_kit com a paleta, as superfícies e as réguas daqui."""
    guarda = PT.NIVEIS[1], PT.json, PT._campos

    def campos(c, cfg, guia, luzes, solidos, sup):
        g = guarda[2](c, cfg, guia, luzes, solidos, sup)
        for k in REGUAS:
            g[k] = np.clip(T.no_texel(c, {o.name: T.attr_np(o, k) for o in c["objs"]}), 0, 1).astype(np.float32)
        g["texel_m"] = c["texel_m"]
        anotar(c, g, sup)
        return Campos(g)
    PT.NIVEIS[1] = dict(superficie=anotando(superficies(PT)), derrama=None, teto="#FFFFFF", especular=.30)

    def ler(txt):
        d = json.loads(txt)
        return {"niveis": [{"paleta": pal}]} if isinstance(d, dict) and "niveis" in d else d
    PT.json = types.SimpleNamespace(loads=ler, dumps=json.dumps)
    PT._campos = campos
    try:
        yield
    finally:
        PT.NIVEIS[1], PT.json, PT._campos = guarda


class Campos(dict):
    """Os campos por texel; `items` esconde o que não é por texel (o pintar_kit fatia tudo por superfície)."""

    def items(s):
        return [(k, Escalar(v) if np.ndim(v) == 0 and v is not None else v) for k, v in super().items()]


class Escalar(float):
    def __getitem__(s, _):
        return float(s)


def pintar(PT, encaixe, obs, pal):
    """[malha única] com a textura do encaixe. Peça que não tem uma régua fica com ela no zero."""
    import volume as V
    for o in obs:
        for k in REGUAS:
            if not o.data.attributes.get(k):
                V.atributo(o, k, np.zeros(len(o.data.vertices), np.float32))
    with emprestar(PT, pal):
        obs = PT.pintar_kit(encaixe, 1, obs, LADO[encaixe])
    obs[0].data.materials[0].name = f"kit1b_{encaixe}"
    return obs


def mascaras():
    """Imagem (n, n, 3) da última peça pintada: R = metal do nível, G = pano, B = tinta."""
    mask, sup = ESTADO["mask"], ESTADO["sup"]
    v = np.zeros((len(sup), 3), np.float32)
    for nome, m in ESTADO["m"].items():
        q = sup == nome
        for i, k in enumerate(("metal", "pano", "tinta")):
            if k in m:
                v[q, i] = m[k]
    im = np.zeros(mask.shape + (3,), np.float32)
    im[mask] = v
    return (np.clip(T.dilatar(im, mask, 6), 0, 1) * 255 + .5).astype(np.uint8)


GUARDA = ("pos", "nrm", "ao", "cav", "viva", "junta", "nome", "corda_a", "corda_t", "corda_d", "eixo", "luz_d", "caj_p", "caj_l", "caj_c", "caj_v") + REGUAS


def guardar_campos(arquivo):
    """Os campos por texel e a pintura do nível 1: é daqui que niveis_b.py tira os outros cinco, sem abrir a cena."""
    g, sup, n = ESTADO["g"], ESTADO["sup"], len(ESTADO["sup"])
    r = {k: np.zeros((n, 3) if k in ("cor", "emi") else n, np.float32) for k in ("cor", "rug", "met", "h", "emi")}
    for nome, x in ESTADO["r"].items():
        for k, v in x.items():
            if k in r:
                r[k][sup == nome] = v
    np.savez(arquivo, mask=ESTADO["mask"], sup=sup, mascaras=mascaras(), ao_px=ESTADO["ao"], texel_m=ESTADO["texel"],
             **{"g_" + k: g[k] for k in GUARDA if g.get(k) is not None}, **{"r_" + k: v for k, v in r.items()})


def gravar(nome, pasta, campos=None):
    """`mascaras/<peça>.png` ao lado dos .glb (R metal do nível, G pano, B tinta), a 512, e os campos se pedirem."""
    import pathlib

    from PIL import Image
    p = pathlib.Path(pasta) / "mascaras"
    p.mkdir(parents=True, exist_ok=True)
    im = Image.fromarray(mascaras())
    im.resize((min(im.width, 512),) * 2, Image.BOX).save(p / f"{nome}.png", optimize=True)
    if campos:
        c = pathlib.Path(campos)
        c.mkdir(parents=True, exist_ok=True)
        guardar_campos(c / f"{nome}.npz")
