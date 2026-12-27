"""A pintura do Cavaleiro da Morte. `pinta` recebe os mapas do relevo de um encaixe e devolve as imagens do material.

Tudo é pintado no espaço, pela posição em descanso: não há emendas entre ilhas nem entre peças. As receitas de ferro, osso, lã, couro e
geada são as do desenho (`conceitos/cena.py` e `ferragem.py`), passadas de nós do Blender para numpy.

`m` (imagens h x w, linha 0 em cima; tudo vale para a cheia e para a leve):
    id      matéria do texel: índice em relevo.IDS (ferro, ferro_pardo, osso, manta, crina, malha, couro, brasa, negro, dente)
    peca    índice em m["nomes"] (o nome da parte: "ombreira_esquerda_0", "costela_2_E"...)
    pos     posição em descanso (m); nor = normal com o relevo, em descanso
    quina   0 a 1 onde a chapa se gasta (beiras, vincos, mossas, dentes); avesso = 1 na face de dentro da chapa
    ao      oclusão (1 = aberto); alto = altura do desenho da matéria (argolas, fios, acolchoado), 0 a 1
    tela    coordenadas da superfície (m): nas mechas, costelas, correias e na manta, a segunda corre ao comprido
    normal  normal tangente (0 a 1), pronta; aqui soma-se-lhe o martelado, os riscos, os poros e a trama
"""
import math

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

import esqueleto as E
from relevo import IDS
from texturas import ruido3, voronoi3

COR = {"ferro": "#565B61", "ferro_pardo": "#625C57", "osso": "#D3C7AC", "manta": "#3D3129", "crina": "#1D1A1F", "malha": "#4A4C50", "couro": "#33261D", "brasa": "#E03018", "negro": "#0E0908", "dente": "#EDE3C4"}
FORCA = 1.6                                                           # emissão do material; a imagem leva o resto
BRASA = {"brasa_olho_E": .86, "brasa_olho_D": .86, "brasa_dentes": .60, "brasa_costas": .96}


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def lin(h):
    x = rgb(h) if isinstance(h, str) else np.asarray(h, float)
    return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4).astype(np.float32)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)


def faixa(x, a, b, c=0.0, d=1.0):
    """Degrau suave de c a d, entre a e b (como o MapRange do desenho)."""
    t = np.clip((x - a) / (b - a), 0, 1)
    return c + (d - c) * t * t * (3 - 2 * t)


def mix(f, a, b):
    f = np.asarray(f, np.float32)
    f = f[..., None] if f.ndim else f
    a, b = (lin(q) if isinstance(q, str) else q for q in (a, b))
    return a * (1 - f) + b * f


def _escala(oit, rug):
    """Desvio da soma de oitavas, para os limiares valerem o mesmo em toda a parte (0,166 é o de uma só)."""
    return .166 * math.sqrt(sum(rug ** (2 * o) for o in range(oit)))


TORTO = np.linalg.qr(np.random.default_rng(12).normal(size=(3, 3)))[0]


class Texels:
    """Os texels de uma matéria: posição, normal e o que o relevo já sabe. `px` = lado do texel em metros."""

    def __init__(s, m, q, px, leve, local):
        s.q, s.px, s.leve, s.local = q, px, leve, local[q]
        s.nitido = faixa(s.local / px, 3.2, 1.6)                      # 0 onde a planta estica: aí não há riscos nem poros
        s.P, s.N, s.T = m["pos"][q].astype(float), m["nor"][q], m["tela"][q]
        s.ao, s.quina, s.avesso, s.alto = (m[k][q].astype(np.float32) for k in ("ao", "quina", "avesso", "alto"))
        s.nomes = np.array(m["nomes"])
        s.peca = m["peca"][q]
        s.nome = s.nomes[s.peca]
        s.h = np.zeros(len(s.P), np.float32)                          # relevo miúdo, em metros

    def eh(s, *n):
        return np.isin(s.peca, [i for i, x in enumerate(s.nomes) if x.startswith(n)])

    def ruido(s, cel, sem=0, oit=5, rug=.6, estica=None, P=None):
        """Ruído de média 0,5 e desvio 0,11, como o do Blender. As oitavas mais finas que o texel ficam de fora."""
        P = s.P if P is None else P
        if estica is not None:
            P = P * estica
        if P.shape[1] == 2:
            P = np.pad(P, ((0, 0), (0, 1)))
        P = P @ TORTO                                                 # a rede do ruído fica de viés: sem isto as beiras direitas saíam tracejadas
        px = s.local * (1 if estica is None else float(np.max(estica)))
        out, amp = np.zeros(len(P), np.float32), 1.0
        for o in range(oit):                                          # cada oitava apaga-se onde o texel já não a apanha
            f = faixa(cel / 2 ** o / px, 1.1, 2.6)
            if o and f.max() <= 0:
                break
            out += amp * (f if o else np.maximum(f, .15)) * (ruido3(P, cel / 2 ** o, 100 + sem + 7919 * o, 1) - .5)
            amp *= rug
        return .5 + out / _escala(oit, rug) * .11

    def golpes(s, sem, por_dm2, comp, larg, onde=None):
        """Riscos de golpe: traços direitos e curtos, afilados, espalhados ao acaso pela superfície. Devolve 0 a 1."""
        rg = np.random.default_rng(sem)
        out = np.zeros(len(s.P), np.float32)
        cand = np.arange(len(s.P)) if onde is None else np.flatnonzero(onde)
        if not len(cand):
            return out
        arv = cKDTree(s.P)
        for i in rg.choice(cand, max(3, int(len(cand) * s.px ** 2 * 100 * por_dm2))):
            d = rg.normal(size=3)
            d -= s.N[i] * (d @ s.N[i])
            d /= np.linalg.norm(d)
            L = comp * rg.uniform(.35, 1.0) ** 1.5
            q = np.array(arv.query_ball_point(s.P[i], L))
            v = s.P[q] - s.P[i]
            a = v @ d
            w = max(larg * rg.uniform(.6, 1.3), s.px * .62)
            f = np.clip(1.4 - np.linalg.norm(v - a[:, None] * d, axis=1) / w, 0, 1) * np.sqrt(np.clip(1 - (a / L) ** 2, 0, 1))
            out[q] = np.maximum(out[q], f * rg.uniform(.45, 1) * (s.N[q] @ s.N[i] > .6))
        return out

    def geada(s, c, r, base, forca=.88):
        """Camada clara e fosca que se parte em grão. Devolve (cor, aspereza, máscara)."""
        n, f = s.ruido(1 / 22, 41, 7, .78), s.ruido(max(.006, s.px * 2.4), 42, 2, .8)
        g = faixa(base + (n - .5) * 2.2 + (f - .5) * .9, .40, 1.05) * (base > .001)
        s.h += g * .0006
        return mix(g * forca, c, "#BCC9D2"), r * (1 - g) + g * .85, g


# --------------------------------------------------------------------------
# Matérias. Cada uma devolve (cor linear, aspereza, metal) e soma em t.h o seu relevo
# --------------------------------------------------------------------------
def _frio(t):
    """Quanto a geada pega: só no que olha para cima nas ombreiras. Estão levantadas em T; aqui voltam ao sítio."""
    nz = t.N[:, 2].copy()
    for n, g in (("ombreira_esquerda_0", E.OMBRO_CIMA), ("ombreira_esquerda_1", E.OMBRO_BAIXO), ("ombreira_direita_0", -E.OMBRO_CIMA), ("ombreira_direita_1", -E.OMBRO_CIMA),
                 ("ombreira_direita_2", -E.OMBRO_BAIXO), ("ombreira_direita_3", -E.OMBRO_BAIXO)):
        q = t.eh(n)
        if q.any():
            nz[q] = (t.N[q] @ E.giro((0, 1, 0), g).T)[:, 2]
    alto = t.eh("ombreira").astype(np.float32)
    return np.clip((nz - .55) / .4, 0, 1) * alto


def ferro(t, pardo):
    cor, fundo, gasto = [("#474B51", "#2A2D31", "#A9AEB2"), ("#524A44", "#302A26", "#ADA598")][pardo]
    P = t.P
    larga, media, fina = t.ruido(.21, 1, 6, .66), t.ruido(.055, 2, 6, .72), t.ruido(.0105, 3, 4, .7)
    chapa = np.random.default_rng(3).random(len(t.nomes))[t.peca]       # cada chapa veio de outro homem: tom próprio
    c = mix(faixa(larga, .36, .62), cor, fundo)
    c = mix(faixa(media, .46, .70) * .35, c, fundo)
    c = c * (.70 + .34 * chapa[:, None])
    # martelado e mossas
    d1 = voronoi3(P + .012 * (t.ruido(.05, 4, 2)[:, None] - .5), .042, 5)[0]
    d2 = voronoi3(P, .105, 6)[0]
    mossa = faixa(d2, .34, .10) * faixa(t.ruido(.16, 7, 2), .50, .58)
    c = mix(faixa(d1, .55, .15) * .12, c, "#7D8287" if not pardo else "#857D75")   # o fundo de cada pancada ficou polido
    c = mix(mossa * .45, c, fundo)
    # riscos de golpe, em dois sentidos
    fora = (t.avesso < .5) & (t.ao > .45)
    fora &= t.ruido(.11, 8, 2) > .53                                  # os golpes caem em grupos
    r1 = np.maximum(t.golpes(9, .9 if t.leve else 1.5, .046, .0007, fora), .5 * t.golpes(10, .8 if t.leve else 2.2, .020, .0005, fora))
    c = mix(r1 * .55, c, gasto)
    c = mix(faixa(t.ruido(.036, 11, 4, .74, (1, 1, .10)), .62, .76) * .15, c, gasto)
    # ferrugem: só onde a chapa entra debaixo de outra
    esc = t.ruido(.09, 12, 6, .7)
    so = faixa(t.ao + (esc - .5) * 1.1, .46, .16) * (1 - t.quina * .6)
    c = mix(so * .72, c, mix(faixa(fina, .38, .62), "#3B2013", "#1C100B"))
    c = c * faixa(t.ao, .05, .55, .45, 1.0)[:, None]                   # a junta guarda sombra e sebo
    # quina nua, partida pelo ruído
    baixo = faixa(P[:, 2], 1.16, 1.06) * t.eh("coxa", "joelho", "canela", "greva", "sapato", "pe_", "perna", "escarcela")   # pernas: o gasto não sai da quina
    solto = 1 - .66 * baixo
    q = faixa(t.quina * (1.0 if t.leve else .92) + ((t.ruido(.060, 13, 6, .8) - .5) * (2.2 if t.leve else 1.7) + (t.ruido(max(.0075, t.px * 2.2), 14, 2, .7) - .5) * 1.1) * solto, .74, 1.14) * faixa(t.quina, .02, .02 + .35 * baixo + 1e-3)
    q = q * (1 - .25 * baixo)
    c = mix(q * .85, c, gasto)
    r = faixa(media * .55 + larga * .45, .32, .68, .42, .56) + so * .28 - q * .12 + (fina - .5) * .35 - r1 * .06 + .05 * pardo
    # o que olha para cima, das ancas para baixo, está roçado: é o que a câmera do jogo vê sobre o chão escuro
    cima = faixa(t.N[:, 2], .15, .85) * faixa(P[:, 2], 1.24, 1.10) * (1 - t.avesso) * faixa(t.ao, .25, .6)
    c = mix(cima * faixa(media, .30, .80) * (.34 if t.leve else .22), c, "#8C9196" if not pardo else "#928A7F")
    met = .80 - so * .65 - q * .22
    # avesso da chapa
    c, r = mix(t.avesso, c, "#08080A"), np.maximum(r, t.avesso * .85)
    c, r, g = t.geada(c, r, .60 * _frio(t))
    met = np.clip(met * (1 - g), 0, 1) * (1 - .8 * t.avesso)
    t.h += -.0021 * (1 - faixa(d1, 0, .75)) - .0042 * mossa + .0010 * (media - .5) + .0010 * (fina - .5) - .0007 * r1
    return c, r, met


def osso(t):
    """Osso velho: creme sujo, castanho nas covas, rachas compridas, poros. Os dentes são mais amarelos."""
    P = t.P
    cost = t.eh("costela")
    V = P * [1, 1, 1]
    if cost.any():                                                    # o veio corre ao comprido da costela
        V[cost] = np.stack([t.T[cost, 0], t.T[cost, 1], t.peca[cost] * .37], 1)
    est = np.where(cost[:, None], (5, .9, 5), (4, 1.1, 1.6)).astype(np.float32)
    larga = t.ruido(.18, 21, 5, .62)
    veio = t.ruido(.15, 22, 4, .65, P=V * est)
    grao = t.ruido(.011, 23, 3, .6)
    c = mix(faixa(larga, .36, .64), "#CFC2A6", "#AD9A79")
    c = mix(faixa(veio, .47, .66) * .55, c, "#7F6A4B")
    c = mix(faixa(t.ruido(.07, 24, 5, .7), .50, .68) * .70, c, "#5F4B35")   # nódoas de terra
    c = mix(t.quina * faixa(larga, .25, .55) * .55, c, "#F0E8D2")
    # covas e o que a luz não vê
    suj = t.ao + (larga - .5) * .5 + (grao - .5) * .3
    c = mix(faixa(suj, .62, .26) * .80, c, "#4A3725")
    c = mix(faixa(suj, .34, .10) * .85, c, "#1B120B")
    c = c * (1 + (t.ruido(max(.0045, t.px * 2), 26, 2, .7, P=V * est * .36) - .5) * 1.1)[:, None]      # fibra
    # rachas compridas, ao correr do osso
    est2 = np.where(cost[:, None], (1.5, .10, 1.5), (1.3, .20, .75)).astype(np.float32)
    W = V + .012 * np.stack([t.ruido(.035, 27 + k, 3) - .5 for k in range(3)], 1)
    n = t.ruido(.050, 25, 2, .4, P=W * est2)
    larg = .010 + 4.2 * t.px
    racha = np.clip(1.5 - np.abs(n - .5) / larg, 0, 1) * faixa(t.ruido(.085, 28, 2), .55, .63) * t.nitido
    c = mix(racha * .85, c, "#1E150E")
    # poros: em cachos, de tamanhos desiguais
    d, _, val = voronoi3(P, max(.0115, t.px * 6), 30)
    raio = .10 + .24 * val ** 2
    furo = faixa(d, raio + .07, raio) * faixa(t.ruido(.10, 31, 3), .545, .64) * (val > .25) * t.nitido
    c = mix(furo * .75, c, "#33241A")
    r = faixa(larga, .3, .7, .56, .74) + (grao - .5) * .35 - t.quina * .06
    t.h += .0010 * (veio - .5) + .0007 * (grao - .5) - .0012 * racha - .0016 * furo
    crn = t.eh("cranio")
    if crn.any():
        x = P[:, 0] + .0016 * np.sin(P[:, 1] * 260) + .0012 * np.sin(P[:, 1] * 610)
        sut = np.clip(1 - np.abs(x) / max(.0022, t.px * .8), 0, 1) * crn * faixa(P[:, 1], -.42, -.36) * faixa(t.N[:, 2], .1, .4)
        c = mix(sut * .75, c, "#2A1D13")
        t.h -= .0008 * sut
    if cost.any():
        ce = np.zeros(len(P))                                         # a face de dentro da costela é escura: solta-a do ferro
        ce[cost] = (t.N[cost, :2] * _unit2(P[cost, :2] - [0, -.05])).sum(1)
        c = mix(faixa(ce, .05, -.45) * cost * .88, c, "#120C08")
        c = mix(faixa(-t.N[:, 2], .35, .95) * cost * .45, c, "#2A1D13")
        comp = np.zeros(len(P))
        for i in np.unique(t.peca[cost]):
            k = t.peca == i
            comp[k] = (t.T[k, 1] - t.T[k, 1].min()) / np.ptp(t.T[k, 1])
        c = mix(faixa(comp + (veio - .5) * .4, .10, .0) * cost * .6, c, "#4A3725")
    den = t.dente
    if den.any():
        D = mix(faixa(t.ruido(.03, 32, 4), .40, .66), "#DFCB92", "#A98748")
        fio = t.ruido(.013, 33, 3, .6, (1.6, 1.6, .22))
        D = mix(faixa(fio, .52, .70) * .55, D, "#7A5C30")
        D = mix(faixa(suj, .66, .30) * .85, D, "#3A2614")
        c = np.where(den[:, None], D, c)
        r = np.where(den, .42 + .3 * faixa(fio, .4, .7), r)
    return c, r, np.zeros(len(P))


def _unit(v):
    return v / np.linalg.norm(v)


def _unit2(v):
    return v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)


def manta(t):
    """Lã castanha: trama grossa, desbotada nas cristas, puída na beira, barra com geada e fiapos."""
    pano = t.eh("manta")
    U = t.T.astype(float)
    if pano.any():
        import peca_peito
        U = U * [1, -1] * _medida_do_pano(U[pano] * [1, -1], t.leve)
    u, v = U.T
    n1, n2 = t.ruido(.33, 51, 6, .65, P=U), t.ruido(.06, 52, 6, .7, (1, .35), P=U)
    c = mix(faixa(n1, .34, .62), "#413329", "#2B211A")
    c = mix(faixa(n2, .46, .70) * .6, c, "#211914")
    c = mix(faixa(t.ruido(.20, 53, 4, P=U), .50, .74) * .40, c, "#57483C")      # desbotado
    # trama: sarja de fios grossos
    p = max(.0062, t.px * 3.1)
    a, b = (u + v * .5) * 2 * math.pi / p, (v - u * .5) * 2 * math.pi / p
    fio = .5 + .5 * np.sin(a + .9 * np.sin(b)) * (.75 + .25 * np.sin(b))
    pelo = t.ruido(.014, 54, 4, .7, P=U)
    c = c * (.70 + .42 * fio + 1.3 * (pelo - .5))[:, None]
    c = mix(faixa(t.ao + (n2 - .5) * .4, .92, .45) * .85, c, "#17110D")
    r = np.full(len(u), .95) - .06 * fio
    t.h += .0011 * fio + .0022 * (n2 - .5) + .0012 * (pelo - .5)
    if pano.any():
        d = peca_peito.beira_da_manta(u, v, t.leve)                    # m até à beira mais perta
        rot = d + (t.ruido(.03, 55, 4, .7, P=U) - .5) * .05
        c = mix(faixa(rot, .030, .004) * .75, c, "#1A120D")            # beira encardida
        puido = faixa(t.ruido(.028, 56, 4, .7, (1, .5), P=U), .55, .66) * faixa(d, .11, .02)
        c = mix(puido * .45, c, "#6B5B4F")
        # pesponto comprido, já falhado
        w = .330 * (1 + 1.10 * v / 1.26) * .985 - .034
        larg = max(.0030, t.px * .9)
        ponto = faixa(np.abs(np.abs(u) - w), larg * 1.25, larg * .6) * faixa(np.sin(v * 2 * math.pi / max(.026, t.px * 6)), -.25, .1) * (v < .92) * faixa(t.ruido(.12, 57, 2, P=U), .40, .43)
        c = mix(ponto * (.60 if t.leve else .80), c, "#B9AB8B")
        t.h += .0012 * ponto
        # barra: geada e fiapos a prumo
        barra = np.clip((v - .93) / .2, 0, 1)
        fi = t.ruido(.011, 58, 3, .6, (1, .10), P=U)
        c = mix(faixa(fi, .53, .64) * faixa(d, .075, .0) * (v > .8) * .8, c, "#0F0B08")
        c = mix(faixa(fi, .46, .36) * faixa(d, .060, .0) * (v > .8) * .55, c, "#8E8272")
        q = np.hypot(u + .066, v - .205) - .118                       # à volta do buraco: queimado
        c = mix(faixa(q + (n2 - .5) * .10, .055, .0) * .85, c, "#0C0705")
        c = mix(faixa(q + (pelo - .5) * .05, .020, .0) * .35, c, "#5A1A12")
        g0 = barra * .54 + .30 * np.clip((.05 - v) / .05, 0, 1)
        c, r, _ = t.geada(c, r, g0 * (.75 + .5 * fio), .80)
    else:                                                             # gibão acolchoado e calças
        sulco = faixa(t.alto, .55, .05)
        c = mix(sulco * .8 * t.eh("gibao", "gola"), c, "#120D0A")
        joelho = np.exp(-((t.P[:, 2] - .60) / .09) ** 2) * faixa(-t.N[:, 1], .1, .8) * t.eh("calca")
        c = mix(joelho * faixa(n2, .35, .60) * .6, c, "#7C6B59")
        c = mix(t.eh("calca") * faixa(t.P[:, 2], .62, .44) * .5, c, "#17110D")
        q = np.linalg.norm((t.P - [-.055, .09, 1.41]) / [.09, .2, .11], axis=1)
        c = mix(t.eh("gibao_costas") * faixa(q + (n2 - .5) * 1.2, 1.75, .85) * .92, c, "#080504")
    return c, r, np.zeros(len(u))


def _medida_do_pano(U, leve):
    """A planta da manta vem à escala da peça; aqui volta aos metros do corte: a maior medida em que nada cai fora da linha."""
    from peca_peito import _corte_da_manta
    f, X = _corte_da_manta(leve), U[::11]
    return max((k for k in np.arange(.95, 1.35, .005) if np.mean(f(*(X * k).T) < -.004) < .012), default=1.1)


def crina(t):
    """Pelo negro, fio a fio; a geada pega nas pontas."""
    u, v = t.T.T
    ordem = np.argsort(u)                                             # cada mecha está afastada das outras na planta
    salto = np.r_[0, np.cumsum(np.diff(u[ordem]) > .25)]
    qual = np.empty(len(u), int)
    qual[ordem] = salto
    fim = np.full(salto.max() + 1, -9.0)
    np.maximum.at(fim, qual, v)
    s = v / np.maximum(fim[qual], .05)
    tom = np.random.default_rng(6).random(salto.max() + 1)[qual]
    U = np.stack([u, v], 1)
    f1, f2 = t.ruido(max(.0024, t.px * 1.6), 61, 1, .6, (1, .03), P=U), t.ruido(.013, 62, 2, .6, (1, .05), P=U)
    f1 = faixa(f1, .36, .64)                                          # fio a fio: vão preto, fio claro
    fio = np.clip(.62 * f1 + .30 * t.alto + 1.2 * (f2 - .5), 0, 1)
    c = mix(fio * (.55 + .45 * tom), "#040305", "#221E24")
    c = mix(faixa(fio, .66, .95) * .40, c, "#3A353B")
    p = s + (f2 - .5) * .30 + (tom - .5) * .06                         # só o último quinto, fio sim fio não
    g = faixa(p, .82, .98) * faixa(fio, .30, .62)
    c = mix(g * .72, c, "#A4AEB6")
    c = mix(faixa(t.ao, .32, .08) * .6, c, "#040305")
    r = .66 + .18 * (1 - fio) + .12 * g
    t.h += .0011 * f1
    return c, r, .80 * (1 - g)                                        # truque: base negra com metal alto tira o espelho branco que a punha cinzenta


def malha(t):
    """Cota de malha: argola clara e metálica, vão preto."""
    n, n2 = t.ruido(.11, 71, 5), t.ruido(.03, 72, 4)
    aro = faixa(t.alto, .18, .62)
    c = mix(faixa(n, .42, .62), "#868B92", "#4A4038")
    c = c * (.7 + .5 * t.alto)[:, None] * (.8 + .8 * (n2 - .3))[:, None]
    c = mix(faixa(t.alto, .72, .98) * .5, c, "#B4B9BE")
    so = faixa(t.ao + (n - .5) * 1.2, .34, .10)
    c = mix(so * .6, c, "#2C1A10")
    c = mix(aro, "#060607", c)
    r = .44 + (n2 - .5) * .5 + so * .3
    return c, r + .3 * (1 - aro), np.clip(.95 * aro * (1 - so * .5), 0, 1)


def couro(t):
    """Couro gasto: escuro, quina castanha clara, rugas, pesponto."""
    P = t.P
    n1, n2 = t.ruido(.11, 81, 6, .66), t.ruido(.017, 82, 4, .7)
    a, b, _ = voronoi3(P, max(.0060, t.px * 3.0), 83)
    ruga = faixa(b - a, .22, .03)
    c = mix(faixa(n1, .36, .64), "#46342A", "#1C130E")
    cor = t.eh("correia", "cinto")
    c = np.where(cor[:, None], c * 1.18, c)
    q = np.maximum(t.quina * .8, faixa(t.ao, .80, 1.0) * .35)
    c = mix(faixa(q + (n1 - .5) * 2.4 + (n2 - .5) * .8, .38, .95) * .62, c, "#7A5F48")
    c = mix(ruga * .40, c, "#0C0806")
    c = mix(t.golpes(84, 1.0 if t.leve else 2.5, .024, .0010) * .55, c, "#8A705A")
    c = mix(faixa(t.ao + (n2 - .5) * .3, .62, .15) * .85, c, "#0C0806")
    r = faixa(n1, .3, .7, .50, .74) + ruga * .10 + (n2 - .5) * .3
    t.h += .0013 * (n2 - .5) - .0006 * ruga + .0022 * (n1 - .5)
    tiras = t.eh("correia")
    if tiras.any():                                                   # duas filas de pontos junto às beiras
        for i in np.unique(t.peca[tiras]):
            k = t.peca == i
            u, v = np.abs(t.T[k, 0]), t.T[k, 1]
            w = .0115 if "costelas" not in t.nomes[i] else .0105
            ponto = faixa(np.abs(u - w * .68), max(.0016, t.px * .75), t.px * .3) * (np.sin(v * 2 * math.pi / max(.0095, t.px * 4.2)) > -.15)
            c[k] = mix(ponto * (.30 if t.leve else .55), c[k], "#A8987C")
    # pesponto corrido nas peças grandes, em cotas fixas
    for nome, eixo, onde, corre in PESPONTO:
        k = t.eh(nome)
        if k.any():
            z = P[k][:, eixo]
            ang = np.arctan2(P[k][:, corre[0]] - corre[2], P[k][:, corre[1]] - corre[3]) * corre[4]
            for z0 in onde:
                ponto = faixa(np.abs(z - z0), max(.0022, t.px * .9), t.px * .35) * (np.sin(ang * 2 * math.pi / max(.013, t.px * 4.5)) > -.1)
                c[k] = mix(ponto * (.40 if t.leve else .55), c[k], "#A8987C")
    if t.eh("sola").any():
        c = np.where(t.eh("sola")[:, None], c * .55, c)
    pe = faixa(P[:, 2], .20, .0) * t.eh("gaspea", "cano", "sola", "perneira")
    c = mix(pe * faixa(n1, .30, .62) * .55, c, "#4A4036")             # pó do caminho
    return c, np.clip(r, .3, 1), np.zeros(len(P))


# nome, eixo, cotas (m), (eixo a, eixo b, centro a, centro b, raio): o ponto dá a volta à peça
PESPONTO = (("canhao_de_couro", 0, (.655, .663), (2, 1, 1.635, -.019, .06)), ("perneira", 2, (.468,), (0, 1, .18, -.01, .06)), ("cinto", 2, (1.216, 1.236), (0, 1, 0, -.03, .17)),
            ("cano_da_bota", 2, (.165,), (0, 1, .21, 0, .05)))


def brasa(t):
    """Carvão rachado: crosta preta, lume só nas fendas, a morrer para a beira. Pinta também as paredes negras à volta, para o fundo não ter contorno.
    Devolve (cor, aspereza, metal, emissão linear)."""
    P = t.P
    luz, olho = np.zeros(len(P)), np.zeros(len(P))
    for i, n in enumerate(t.nomes):
        k = next((x for x in BRASA if n == x), None)
        if k is None:
            continue
        q = t.peca == i
        c0 = P[q].mean(0)
        raio = np.percentile(np.linalg.norm(P[q] - c0, axis=1), 92)
        v = P - c0
        d = np.linalg.norm(v, axis=1) / raio
        n1 = t.ruido(raio * .8, 91, 4, .65) - .5
        if "olho" in n:                                               # arde virada para fora; morre para dentro e para a beira
            fora = _unit(P[(d < 2.5) & ~q].mean(0) - c0)
            f = faixa(v @ fora / raio + n1 * 1.6, -.75, .10) * faixa(d + n1 * 1.2, 1.55, .95) * (q | t.orbita)
            olho = np.maximum(olho, f * faixa(d + n1, 1.30, .8))
        elif "dentes" in n:                                           # leito comprido: ilhas de lume
            f = np.where(q, faixa(n1, -.16, .06), faixa(cKDTree(P[q]).query(P)[0] + n1 * .03, .022, .0) * .7)
        else:
            f = faixa(d + n1 * 2.6, 1.12, .25)
        luz = np.maximum(luz, BRASA[k] * f * (d < 1.9))
    cel = .0135 if not t.leve else .024
    Q = P + .010 * np.stack([t.ruido(.03, 92 + k, 3) - .5 for k in range(3)], 1) * 3
    a, b, tom = voronoi3(Q, cel, 95)
    fenda = faixa(b - a, .30, .04)
    miolo = faixa(t.ruido(.030, 96, 3), .46, .62)
    q = np.clip(fenda * (.30 + .90 * miolo) + .10 * miolo * tom, 0, 1.15)
    fogo = np.maximum(q * luz, olho * ((.05 if t.leve else .16) + .20 * miolo ** 2 + .08 * (tom - .5)))   # o carvão do olho está em brasa por inteiro: de longe é um ponto, de perto tem fendas
    fogo = np.where(olho > 0, np.minimum(fogo, .29 if t.leve else .37), fogo)            # vermelho-escuro: nunca chega ao tom claro
    c = mix(faixa(t.ruido(.02, 97, 4), .4, .65), "#0B0706", "#1C1310")
    c = mix(np.clip(luz * 1.2, 0, 1) * .7, c, "#2A0705")
    em = mix(faixa(fogo, .05, .42), lin("#3A0403"), lin("#B8150A")) * faixa(fogo, .02, .20)[:, None]
    em = mix(faixa(fogo, .55, 1.0) * .8, em, lin("#E03018"))
    t.h += -.0022 * fenda * (luz > .02)
    return c, np.full(len(P), .92), np.zeros(len(P)), em


# --------------------------------------------------------------------------
def _passo(m):
    """Lado do texel (m): por peça, e texel a texel."""
    P = m["pos"]
    d = [np.linalg.norm(np.diff(P, axis=a), axis=-1) for a in (0, 1)]
    dx = np.pad(d[1], ((0, 0), (0, 1)))
    # texel a texel: o lado maior, sem contar os saltos entre ilhas
    ly = np.minimum(np.pad(d[0], ((0, 1), (0, 0)), constant_values=9), np.pad(d[0], ((1, 0), (0, 0)), constant_values=9))
    lx = np.minimum(np.pad(d[1], ((0, 0), (0, 1)), constant_values=9), np.pad(d[1], ((0, 0), (1, 0)), constant_values=9))
    out = np.zeros(len(m["nomes"]))
    for i in range(len(out)):
        x = dx[(m["peca"] == i) & (dx > 1e-6) & (dx < .02)]
        out[i] = np.median(x) if len(x) else .003
    out = np.maximum(out, 5e-4)
    return out, np.clip(ndi.median_filter(np.maximum(lx, ly), 3), out[m["peca"]] * .8, .05)


def _inclina(normal, h, passo, peca):
    """Soma à normal tangente o declive do relevo miúdo. h e passo em metros."""
    k = passo[peca]
    d = lambda ax: np.where(np.roll(peca, 1, ax) == np.roll(peca, -1, ax), np.roll(h, -1, ax) - np.roll(h, 1, ax), 0) / (2 * k)  # noqa: E731
    dx, dy = np.clip(d(1), -.7, .7), np.clip(d(0), -.7, .7)
    n = normal * 2 - 1
    n = n / np.maximum(n[..., 2:], .15)
    n = np.stack([n[..., 0] - dx, n[..., 1] + dy, np.ones_like(dx)], -1)   # linha 0 em cima: v cresce ao contrário
    return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5


def _entre_ilhas(im, P):
    """Longe das ilhas a imagem fica lisa, na cor média à volta: os mips não apanham riscos e o ficheiro pesa menos."""
    igual = np.zeros(P.shape[:2], bool)
    for ax in (0, 1):
        q = (np.abs(np.diff(P, axis=ax)) < 1e-9).all(-1)
        igual |= np.concatenate([q, np.zeros_like(q[:1] if ax == 0 else q[:, :1])], ax) | np.concatenate([np.zeros_like(q[:1] if ax == 0 else q[:, :1]), q], ax)
    cobre = ndi.binary_opening(~igual, np.ones((2, 2)))
    w = faixa(ndi.distance_transform_edt(~cobre), 4, 9).astype(np.float32)[..., None]
    G = ndi.gaussian_filter(cobre.astype(np.float32), 14)[..., None]
    out = {}
    for k, x in im.items():
        media = x[cobre].mean(0)
        liso = (np.stack([ndi.gaussian_filter(x[..., i] * cobre, 14) for i in range(3)], -1) + media * .02) / (G + .02)
        out[k] = x * (1 - w) + liso * w
    return out


def _sombra_das_costelas(m, t, c, r, met):
    """O ferro por trás e por baixo das costelas é escuro: cada uma lê-se solta."""
    cost = np.isin(m["peca"], [i for i, n in enumerate(m["nomes"]) if n.startswith("costela")])
    if not cost.any():
        return c, r, met
    arv = cKDTree(m["pos"][cost][::7])
    k = t.eh("peito", "costas", "barriga")
    d = arv.query(t.P[k] + [0, 0, .012])[0]
    f = np.zeros(len(t.P))
    f[k] = faixa(d + (t.ruido(.05, 99, 3)[k] - .5) * .02, .046, .016)
    c = c * (1 - .80 * f)[:, None]
    lume = np.zeros(len(t.P))
    lume[k] = faixa(np.linalg.norm((t.P[k] - [-.055, .09, 1.41]) / [.10, .12, .12], axis=1) + (t.ruido(.04, 98, 3)[k] - .5) * .8, 1.5, .85)
    return mix(lume * .30, c, "#5A1A12"), r + .15 * f, met * (1 - .4 * f)


def _na_orbita(m, beira):
    """Texels do crânio que ficam da beira da órbita para dentro."""
    import cavalo as K
    import peca_corpo as PC
    leva = PC.Cranio(E.Esqueleto())
    cr = np.isin(m["peca"], [i for i, n in enumerate(m["nomes"]) if n in ("cranio", "orbitas")])
    o = np.zeros(cr.shape, bool)
    p = (m["pos"][cr] - leva.t) @ np.linalg.inv(leva.M).T * 1000
    p[:, 0] = np.abs(p[:, 0])
    k = (p - K.ORB * PC.LIMPO) / PC.LIMPO                             # a órbita é mais alta do que larga
    fu = k @ K.ORD
    lado = np.where((m["pos"][cr] @ [1, 0, 0]) < leva.t[0], -1, 1)[:, None] * [1, 0, 0] + [0, 1, 1]
    dentro = ((leva(K.ORB * PC.LIMPO * lado) - m["pos"][cr]) * m["nor"][cr]).sum(1) > 0       # a face virada para o vão, não a de trás dela
    o[cr] = dentro & (fu < beira) & (fu > -62) & (np.linalg.norm(k - fu[:, None] * K.ORD, axis=1) < 42)
    return o


def pinta(m, encaixe, versao):
    """Devolve cor (h, w, 3; sRGB 0 a 1), normal, orm (oclusão, aspereza, metal) e, no corpo, emissao (sRGB)."""
    leve = versao == "leve"
    forma = m["id"].shape
    passo, local = _passo(m)
    cor, asp, met = np.zeros(forma + (3,), np.float32), np.full(forma, .8, np.float32), np.zeros(forma, np.float32)
    emi, h = np.zeros(forma + (3,), np.float32), np.zeros(forma, np.float32)
    orbita = np.zeros(forma, bool)
    if encaixe == "corpo":                                            # as paredes da órbita são negras até à beira
        orbita = _na_orbita(m, 0 if leve else -3)
        m = dict(m, id=np.where(orbita, IDS.index("negro"), m["id"]))
    eh = lambda *n: np.isin(m["id"], [IDS.index(x) for x in n])  # noqa: E731
    de = lambda *n: np.isin(m["peca"], [i for i, x in enumerate(m["nomes"]) if x.startswith(n)])  # noqa: E731
    for q, faz in ((eh("ferro"), lambda t: _sombra_das_costelas(m, t, *ferro(t, 0))), (eh("ferro_pardo"), lambda t: _sombra_das_costelas(m, t, *ferro(t, 1))), (eh("osso", "dente"), osso),
                   (eh("manta"), manta), (eh("crina") & de("crina"), crina), (eh("crina") & ~de("crina"), crina), (eh("malha"), malha), (eh("couro"), couro), (eh("brasa", "negro"), brasa)):
        if not q.any():
            continue
        t = Texels(m, q, float(np.median(passo[m["peca"][q]])), leve, local)
        t.dente = m["id"][q] == IDS.index("dente")
        t.orbita = orbita[q]
        c, r, k, *e = faz(t)
        cor[q], asp[q], met[q], h[q] = c, r, k, t.h
        if e:
            emi[q] = e[0]
    out = dict(cor=srgb(cor).astype(np.float32), normal=_inclina(m["normal"], h, passo, m["peca"]).astype(np.float32),
               orm=np.stack([m["ao"], np.clip(asp, .28, 1), np.clip(met, 0, 1)], -1).astype(np.float32))
    if encaixe == "corpo":
        out["emissao"] = srgb(emi).astype(np.float32)
    return _entre_ilhas(out, m["pos"])
