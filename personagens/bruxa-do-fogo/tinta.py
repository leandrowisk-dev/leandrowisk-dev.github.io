"""A pintura da Bruxa do Fogo. `pinta` recebe os mapas do relevo e da superfície de um encaixe e devolve as imagens do material.

Tudo é pintado no espaço, pela posição em descanso: não há emendas entre ilhas nem entre peças. As receitas são as do desenho
(`conceitos/materia.py`), passadas de nós do Blender para numpy. Nenhuma imagem de fora.
"""
import math

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

import fina as Fi
from relevo import IDS, fios

FORCA = 1.6                                                           # emissão do material; a imagem leva a força de cada zona
FIOS = 3
COSTURA = ([(66, 1418), (56, 1390), (25, 1294), (-30, 1206), (-84, 1124), (-93, 1090)], [(74, 1088), (131, 1176), (143, 1290), (137, 1380), (132, 1400)])   # a do conceito, x e z em mm
OLHOS = np.array([.0287, -.1395, 1.6315])


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def lin(h):
    x = rgb(h) if isinstance(h, str) else np.asarray(h, float)
    return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4).astype(np.float32)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)


def faixa(x, a, b, c=0.0, d=1.0):
    """Degrau suave de c a d, entre a e b."""
    t = np.clip((x - a) / (b - a), 0, 1)
    return (c + (d - c) * t * t * (3 - 2 * t)).astype(np.float32)


def mix(f, a, b):
    f = np.asarray(f, np.float32)
    f = f[..., None] if f.ndim else f
    a, b = (lin(q) if isinstance(q, str) else q for q in (a, b))
    return a * (1 - f) + b * f


TORTO = np.linalg.qr(np.random.default_rng(12).normal(size=(3, 3)))[0].astype(np.float32)
_DADO = np.random.default_rng(5).random((64, 64, 64)).astype(np.float32)


def grao(P, cel, sem):
    """Ruído de uma oitava, 0 a 1, contínuo no espaço."""
    p = P / cel + np.random.default_rng(sem).random(3).astype(np.float32) * 60
    i = np.floor(p)
    f = p - i
    return ndi.map_coordinates(_DADO, (i + f * f * (3 - 2 * f)).T, order=1, mode="grid-wrap", prefilter=False)


class Texels:
    """Os texels de uma matéria. `px` = lado do texel final (m); `h` = relevo miúdo (m), que as matérias vão somando."""

    def __init__(s, m, o, q, leve):
        s.q, s.leve = q, leve
        s.P, s.N, s.T = m["P"][q].astype(np.float32), m["n0"][q], m["tela"][q].astype(np.float32)
        s.px = np.maximum(o["sx"][q], o["sy"][q]) * 2
        s.ao, s.quina, s.fino, s.largo, s.beira = (o[k][q] for k in ("ao", "quina", "fino", "largo", "beira"))
        s.peca, s.nomes = o["peca"][q], o["nomes"]
        s.h, s.liso = np.zeros(len(s.P), np.float32), np.ones(len(s.P), np.float32)
        s.passo = float(np.median(s.px))

    def eh(s, *n):
        return np.isin(s.peca, [i for i, x in enumerate(s.nomes) if x.startswith(n)])

    def ruido(s, cel, sem=0, oit=5, rug=.6, estica=None, P=None):
        """Ruído de média 0,5 e desvio 0,11, como o do Blender. As oitavas mais finas do que o texel ficam de fora."""
        P = s.P if P is None else P
        if estica is not None:
            P = P * np.asarray(estica, np.float32)
        if P.shape[1] == 2:
            P = np.pad(P, ((0, 0), (0, 1)))
        P = P @ TORTO
        k = 1 if estica is None else float(np.max(estica))
        out, amp = np.zeros(len(P), np.float32), 1.0
        for o in range(oit):
            f = faixa(cel / 2 ** o / (s.px * k), .8, 2.2)
            if o and f.max() <= 0:
                break
            out += amp * (f if o else np.maximum(f, .15)) * (grao(P, cel / 2 ** o, 100 + sem + 79 * o) - .5)
            amp *= rug
        return .5 + out / (.166 * math.sqrt(sum(rug ** (2 * o) for o in range(oit)))) * .11

    def celulas(s, cel, sem=0, P=None):
        """Voronoi: (distância à parede entre células, em células; número ao acaso de cada célula; centro)."""
        P = s.P if P is None else P
        i = np.floor(P / cel).astype(int)
        lo = i.min(0) - 2
        us = np.unique((i - lo) @ np.array([1, 4096, 4096 ** 2]))
        b = np.stack([us % 4096, us // 4096 % 4096, us // 4096 ** 2], 1) + lo
        viz = np.stack(np.meshgrid(*[(-1, 0, 1)] * 3, indexing="ij"), -1).reshape(-1, 3)
        b = np.unique((b[:, None] + viz).reshape(-1, 3), axis=0)
        rg = lambda k: np.modf(np.abs(np.sin(b @ np.array([127.1, 311.7, 74.7]) + sem * 13.7 + k * 71.3) * 43758.5453))[0]  # noqa: E731
        C = (b + np.stack([rg(0), rg(1), rg(2)], 1)) * cel
        d, j = cKDTree(C).query(P, k=2, workers=FIOS)
        meio = np.linalg.norm(C[j[:, 0]] - C[j[:, 1]], axis=1)
        par = (d[:, 1] ** 2 - d[:, 0] ** 2) / np.maximum(2 * meio, 1e-9)
        return (par / cel).astype(np.float32), rg(3)[j[:, 0]].astype(np.float32), C[j[:, 0]].astype(np.float32)

    def raizes(s, onde, cab):
        """Cabelo curto e desigual a nascer na pele e a correr para o casco: (quanto cobre, tom)."""
        rg = np.random.default_rng(161)
        P, N = s.P[onde], s.N[onde]
        out, tom = np.zeros(len(P), np.float32), np.zeros(len(P), np.float32)
        cand = np.flatnonzero((cab < .020) & (P[:, 2] > 1.60))
        if not len(cand):
            return out, tom
        w = np.exp(-cab[cand] / .0055)
        arv = cKDTree(P)
        for i in rg.choice(len(cand), min(1500 if not s.leve else 500, len(cand) // 4), replace=False, p=w / w.sum()):
            a, n = P[cand[i]], N[cand[i]]
            d = np.array([0, .075, 1.695]) - a                        # penteado para trás, para o nó da trança
            d = d - n * (d @ n)
            d = d / (np.linalg.norm(d) + 1e-6) + rg.normal(size=3) * .20
            d = d - n * (d @ n)
            d /= np.linalg.norm(d)
            L = cab[cand[i]] * 1.3 + .004
            q = np.array(arv.query_ball_point(a + d * L / 2, L * .62))
            if not len(q):
                continue
            v = P[q] - a
            x = v @ d / L
            y = np.linalg.norm(v - (v @ d)[:, None] * d, axis=1)
            larg = max(.00034 * rg.uniform(.7, 1.5), s.passo * .50)
            f = np.clip(1.5 - y / larg, 0, 1) * faixa(x, -.02, .35) * faixa(x, 1.1, .95) * rg.uniform(.5, .95)
            g = f > out[q]
            out[q[g]], tom[q[g]] = f[g], rg.random() ** 1.6
        return out, tom

    def golpes(s, sem, por_dm2, comp, larg, onde=None):
        """Riscos direitos e curtos, afilados, ao acaso. Devolve 0 a 1."""
        rg = np.random.default_rng(sem)
        out = np.zeros(len(s.P), np.float32)
        cand = np.arange(len(s.P)) if onde is None else np.flatnonzero(onde)
        if not len(cand):
            return out
        arv = cKDTree(s.P)
        for i in rg.choice(cand, max(3, int(len(cand) * (s.passo / 2) ** 2 * 100 * por_dm2))):
            d = rg.normal(size=3)
            d -= s.N[i] * (d @ s.N[i])
            d /= np.linalg.norm(d)
            L = comp * rg.uniform(.35, 1.0) ** 1.5
            q = np.array(arv.query_ball_point(s.P[i], L))
            v = s.P[q] - s.P[i]
            a = v @ d
            w = max(larg * rg.uniform(.6, 1.3), s.passo * .55)
            f = np.clip(1.4 - np.linalg.norm(v - a[:, None] * d, axis=1) / w, 0, 1) * np.sqrt(np.clip(1 - (a / L) ** 2, 0, 1))
            out[q] = np.maximum(out[q], f * rg.uniform(.45, 1) * (s.N[q] @ s.N[i] > .6))
        return out


# --------------------------------------------------------------------------
# Lã
# --------------------------------------------------------------------------
def _pano(t):
    """Coordenadas (m) do fio: à volta e ao comprido de cada peça."""
    x, y, z = t.P.T
    u, v = np.arctan2(x, -(y + .05)) * .15, z.copy()
    q = t.eh("manga", "canhao", "cabeca_da")
    u[q], v[q] = np.arctan2(z[q] - 1.39, y[q] + .037) * .065, x[q]
    q = t.eh("calca")
    u[q], v[q] = np.arctan2(np.abs(x[q]) - .115, -(y[q] + .02)) * .075, z[q]
    q = t.eh("saia")
    u[q], v[q] = t.T[q, 0] * 1.1, t.T[q, 1]
    return np.stack([u, v], 1)


def trama(t, UV, fio):
    """Tafetá de fio grosso e torto: (altura 0 a 1, falha 0 a 1 entre fios, tom de cada fio)."""
    n = lambda k: (t.ruido(.030, 300 + k, 3) - .5)  # noqa: E731
    a, b = UV[:, 0] / fio + n(0) * 2.4, UV[:, 1] / fio + n(1) * 2.4
    i, j = np.floor(a), np.floor(b)
    sa, sb = np.abs(np.sin(math.pi * a)) ** .8, np.abs(np.sin(math.pi * b)) ** .8
    cima = (i + j) % 2 == 0
    h = np.where(cima, sa * (.45 + .55 * sb), sb * (.45 + .55 * sa))
    aca = lambda k, s: np.modf(np.abs(np.sin(k * 12.9898 + s) * 43758.5453))[0]  # noqa: E731
    return h.astype(np.float32), (1 - np.maximum(sa, sb)).astype(np.float32), np.where(cima, aca(i, 1.3), aca(j, 4.1)).astype(np.float32)


def la(t, tons, carvao=None, crista=None):
    """Lã grossa: trama à vista onde o pano se gastou, feltro onde não, fiapos, vales escuros. tons: claro, meio, escuro, fundo, desbotado."""
    claro, meio, escuro, fundo, desbota = tons
    UV = _pano(t)
    n1, n2, n3 = t.ruido(.20, 1, 5, .62), t.ruido(.045, 2, 5, .68), t.ruido(.012, 3, 4, .7)
    fio = .0050 if not t.leve else .0088
    tr, falha, tom = trama(t, UV, fio)
    vis = faixa(n2 * .6 + n1 * .4, .40, .56, .42, 1.0) * faixa(t.px / fio, .75, .45)      # feltragem: aí a trama quase some
    cr = np.clip(t.largo / 34, -1, 1) if crista is None else crista
    c = mix(faixa(n1, .36, .62), claro, meio)
    c = mix(faixa(n2, .48, .68) * .60, c, escuro)
    c = mix(faixa(cr + (n3 - .5) * 1.8 + (n2 - .5) * 1.6, .25, 1.05) * .60, c, desbota)
    c = mix(faixa(-cr + (n2 - .5) * 1.2, .10, .95) * .72, c, fundo)
    c = c * (1 + ((tom - .5) * .42 + (tr - .55) * .62) * vis)[:, None]                    # fio a fio
    c = c * (1 + (n3 - .5) * 1.1)[:, None]
    # fiapos: pelo solto, claro, em todas as direções
    pelo = np.zeros(len(t.P), np.float32)
    for k, e in enumerate(((1, .16), (.16, 1), (.75, .75))):
        W = UV if k < 2 else UV @ np.array([[.7, -.7], [.12, .12]], np.float32)
        g = t.ruido(max(.0032, t.passo * 1.5), 20 + k, 2, .5, e if k < 2 else None, P=W)
        pelo = np.maximum(pelo, faixa(g, .62, .74))
    pelo *= faixa(n2, .44, .60)
    c = mix(pelo * .30, c, desbota)
    r = .93 + (n2 - .5) * .35 - faixa(cr, .5, 1.1) * .05
    t.h += .0011 * tr * vis * (fio / .005) + .0009 * (n3 - .5) + .0022 * (n2 - .5) + .0005 * pelo
    if carvao is not None:                                            # chamuscado primeiro, carvão depois
        k = faixa(carvao + (n2 - .5) * 1.5 + (n3 - .5) * .9, .20, .80)
        c = mix(faixa(k, .02, .45) * .70, c, "#4A2A1A")
        cinza = faixa(t.ruido(.018, 31, 4, .7, (1, 1, .35)), .50, .70) * faixa(tr, .3, .8, .4, 1)
        c = mix(k, c, mix(cinza, "#211D1A", "#443D38") * (.80 + .4 * tr)[:, None])
        r = r + .05 * k
        t.h += .0012 * k * (t.ruido(.009, 32, 3, .7) - .5)
    c = mix(faixa(t.ao + (n2 - .5) * .5, .62, .12) * .80, c, fundo)
    return c, np.clip(r, .78, 1), np.zeros(len(r), np.float32)


FERRUGEM = ("#6E3825", "#562A1C", "#3A1F14", "#1A0D09", "#875C48")
FERRUGEM_VELHA = ("#5E2C1A", "#4A2416", "#331A10", "#170B07", "#6B4230")   # a da saia, mais queimada do que a do peito
CARVAO = ("#403935", "#302A27", "#211C1A", "#0D0B0A", "#6A6058")


def la_ferrugem(t):
    z = t.P[:, 2]
    k = np.zeros(len(z), np.float32)
    q = t.eh("casaco")
    k[q] = .95 * faixa(z[q], 1.275, 1.13) + .75 * faixa(t.beira[q], .014, .0) * (z[q] > 1.2)
    q = t.eh("manga")
    k[q] = .80 * faixa(np.abs(t.P[q, 0]), .24, .31)
    q = t.eh("cabeca_da")
    k[q] = .85 * faixa(np.abs(t.P[q, 0]), .195, .240) + .4 * faixa(t.fino[q], 60, 150)
    return la(t, FERRUGEM, k)


def la_carvao(t):
    q = faixa(t.fino, 60, 130)
    c, r, m = la(t, CARVAO)
    g = q * faixa(t.ruido(.022, 41, 5, .7), .40, .56)                 # a dobra do punho gastou-se até ao claro
    c = mix(g * .50, c, "#8A7D71")
    k = faixa(np.abs(t.P[:, 0]) + (t.ruido(.03, 42, 5) - .5) * .12, .375, .425) * t.eh("canhao")
    return mix(k * .55, c, "#181412"), r, m


def saia(t):
    """Dois terços de carvão; a ferrugem só no alto das pregas e perto do cós. Devolve também a brasa da orla."""
    q, v = t.T[:, 0] / .22, t.T[:, 1]
    falta = Fi.comprimento(q).astype(np.float32) - v                  # pano que falta até à barra
    n1, n2, n3 = t.ruido(.16, 51, 4), t.ruido(.040, 52, 5, .68), t.ruido(.011, 53, 4, .7)
    risca = t.ruido(.030, 54, 5, .7, (1, .22), P=t.T)                 # o lume lambeu ao alto
    cr = np.clip(t.largo / 17, -1.3, 1.3)
    # panos inteiros: até onde o lume, que subiu da barra, deixou a ferrugem. `q` é a volta (6,28 = costas, 7,86 = lado esquerdo)
    resta = sum(a * np.exp(-np.abs((q - x) / w) ** 3) for x, w, a in PANOS)
    torto = t.ruido(.19, 58, 4, .55, P=t.T) - .5
    franja = t.ruido(.050, 59, 4, .65, (.45, 1), P=t.T) - .5          # a frente do lume anda deitada
    ponto = resta - v + torto * 1.15 + (.16 * np.sin(q * 3.7 + 1)) * resta + franja * .30 + (n3 - .5) * .10 + .012 * cr
    ponto -= 1.5 * faixa(falta + (n2 - .5) * .34 + (n1 - .5) * .20, .30, .20)
    lim = np.quantile(ponto, .705)
    fe = faixa(ponto, lim - .040, lim + .055)
    h0 = t.h.copy()
    a, r, m = la(t, CARVAO, crista=np.clip(cr, -1, 1) * .30)
    h1, t.h = t.h, h0
    b, _, _ = la(t, FERRUGEM_VELHA, crista=np.clip(cr, -1, 1) * .22)
    t.h = h1
    a = mix(faixa(risca, .52, .68) * .30, a, "#5E544C")               # cinza agarrada, em riscas
    a = mix(faixa(risca, .47, .33) * .35, a, "#12100F")
    sombra = (1 + .13 * np.clip(cr, -1, 1))[:, None]                 # a prega só muda um pouco de valor
    c = mix(faixa(fe, .0, .40) * faixa(fe, 1, .55) * .7, mix(fe, a, b), "#2A1710") * sombra      # entre as duas, o chamuscado
    # franzido debaixo do cinto: papos curtos que se desfazem
    fase = q * 24 + 3.2 * np.sin(q * 3.1) + (t.ruido(.06, 55, 2) - .5) * 9
    j = faixa(v, .012, .040) * faixa(v + (np.sin(fase * .37) * .03), .175, .055)
    papo = np.abs(np.sin(fase * .5)) ** 1.5
    t.h += (.0075 if not t.leve else .0085) * j * papo
    c = mix(j * faixa(papo, .42, .02) * .55, c, "#0E0A08")
    c = mix(j * faixa(papo, .75, 1.) * .18, c, "#7E5140")
    c = c * faixa(v, .015, .055, .35, 1)[:, None]                     # sombra do cinto
    # barra queimada
    d = np.minimum(t.beira, np.where(v < .06, 9, t.beira))
    d = np.where(v < .05, 9., d)
    k = np.maximum(faixa(falta + (n2 - .5) * .22, .15, .02) * .75, faixa(d + (n3 - .5) * .03 + (n2 - .5) * .03, .028, .006))
    c = mix(k * .85, c, mix(faixa(n3, .46, .64), "#141110", "#3D3733"))
    # brasa: em troços da orla, nunca corrida
    tr = np.zeros(len(v), np.float32)
    for x, y, z, raio in TROCOS:
        e = np.linalg.norm((t.P - [x, y, z]) / [1, 1, 1.35], axis=1)
        tr = np.maximum(tr, faixa(e + (n2 - .5) * .10, raio * .80, raio * .48))
    larg = .021 * (.55 + 1.9 * np.clip(t.ruido(.022, 56, 3, .7) - .28, 0, .6))
    vivo = tr * faixa(d + (n3 - .5) * .016, larg, larg * .35)
    bocado = t.ruido(.0085 if not t.leve else .014, 57, 3, .65, (1, 1, 1.7))
    lume = vivo * faixa(bocado + .06 * faixa(d, larg * .6, .0), .38, .56)
    casca = faixa(d, .0, .0022)                                       # a pontinha já é cinza
    lume *= .35 + .65 * casca
    c = mix(faixa(vivo, .05, .5) * .9, c, mix(faixa(bocado, .42, .52), "#0B0908", "#4A4440"))
    t.h += -.0014 * lume
    return c, r, m, brasa(lume * .92), dict(ferrugem=float((fe > .5).mean()), orla=float((vivo[(d < .004)] > .2).mean()))


PANOS = ((4.35, .62, .36), (6.35, .60, .46), (8.45, .72, .44))            # volta, meia largura, queda (m)
TROCOS = ((-.112, -.205, .815, .072), (-.075, -.235, .650, .076), (-.055, -.245, .525, .058), (.235, -.060, .520, .085), (-.262, -.130, .575, .045), (-.33, .11, .455, .058), (-.10, .23, .385, .060), (.03, .15, .50, .040))


def brasa(f):
    """Emissão linear a partir da força 0 a 1: vermelho escuro, laranja, e só no máximo amarelo."""
    e = mix(faixa(f, .15, .60), lin("#7A1002") * .8, lin("#F2600A"))
    e = mix(faixa(f, .55, .95), e, lin("#FFA63C"))
    return e * faixa(f, .02, .35)[:, None]


# --------------------------------------------------------------------------
# Couro
# --------------------------------------------------------------------------
def couro(t, tons, fuligem=0., grao_=1.0, gasto_k=1.0):
    """Couro grosso: poro, vinco, estalado fino em zonas, quina gasta até ao claro. tons: claro, meio, escuro, gasto."""
    claro, meio, escuro, gasto = tons
    n1, n2, n3 = t.ruido(.14, 61, 5, .66), t.ruido(.036, 62, 5, .7), t.ruido(.010, 63, 4, .7)
    c = mix(faixa(n1, .36, .64), claro, meio)
    c = mix(faixa(n2, .48, .70) * .65, c, escuro)
    c = mix(faixa(t.ruido(.075, 64, 4), .54, .70) * .32, c, gasto)    # zonas roçadas
    poro, tom, _ = t.celulas(max(.0042 / grao_, t.passo * 2.6), 65)
    c = c * (.88 + .24 * tom * faixa(poro, .0, .12))[:, None]
    racha, _, _ = t.celulas(.021, 66, t.P + .010 * np.stack([t.ruido(.018, 67 + k, 3) - .5 for k in range(3)], 1) * 2.4)
    onde = faixa(n1 * .5 + t.ruido(.05, 70, 3) * .5, .48, .57)
    rc = faixa(racha, .020 + 1.1 * t.px / .021, .0) * onde * faixa(t.px, .0042, .0022)
    c = mix(rc * .70, c, "#0D0907")
    borda = faixa(racha, .16, .05) * onde * (1 - rc)                   # a beira do estalado levanta e clareia
    c = mix(borda * .16, c, gasto)
    risco = t.golpes(71, .7 if t.leve else 1.5, .034, .0006)
    c = mix(risco * .50, c, gasto)
    # quina gasta: pela curvatura da forma fina e pela aresta da malha
    g = np.maximum(faixa(t.fino, 22, 115), .75 * faixa(t.beira, .006, .001)) * gasto_k
    g = faixa(g * 1.25 + (t.ruido(.030, 72, 5, .75) - .5) * 2.3 + (n3 - .5) * .8, .52, 1.05) * (g > .03)
    c = mix(g * .82, c, gasto)
    c = mix(faixa(g, .75, 1.) * faixa(n3, .48, .6) * .45, c, "#B08E6C")
    f = np.clip(np.asarray(fuligem, np.float32) + (n2 - .5) * 1.0, 0, 1) * (np.asarray(fuligem) > .01)
    c = mix(faixa(f, .15, .85) * .80, c, mix(faixa(n3, .45, .62), "#100D0C", "#2B2623"))
    suj = faixa(t.ao + (n2 - .5) * .6, .60, .15)
    c = mix(suj * .80, c, "#0A0706")
    c = mix(faixa(-t.fino, 25, 90) * .60, c, "#0C0807")               # vincos
    r = .70 + (n2 - .5) * .55 + (tom - .5) * .10 + .16 * suj + .20 * f - .10 * g + .12 * rc
    t.h += .00050 * faixa(poro, .0, .22) + .0011 * (n3 - .5) + .0032 * (n2 - .5) - .0011 * rc - .0005 * risco + .0004 * borda
    return c, np.clip(r, .48, .92), np.zeros(len(r), np.float32)


QUEIMADO = ("#40302A", "#2C221D", "#1A1411", "#8A6448")
CORREIA = ("#56392A", "#3E291E", "#271A13", "#94714F")


def _segmentos():
    """Pontos da costura: (a, b) em metros no plano x, z."""
    out = []
    for lista in COSTURA:
        p = np.array(lista, float) / 1000 + [0, .048]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        d = np.arange(.008, s[-1] - .016, .027)
        at = lambda x: np.stack([np.interp(x, s, p[:, k]) for k in (0, 1)], 1)  # noqa: E731
        out.append(np.stack([at(d), at(d + .016)], 1))
    return np.vstack(out)


def _costura(t, q):
    """Distância (m) ao ponto de linho mais perto, posição ao longo dele e distância ao furo mais perto."""
    X = t.P[q][:, [0, 2]].astype(float)
    S = _segmentos()
    _, j = cKDTree(S.mean(1)).query(X, k=2, workers=FIOS)
    a, b = S[j][:, :, 0], S[j][:, :, 1]
    e = b - a
    n = np.stack([-e[..., 1], e[..., 0]], -1) / (np.linalg.norm(e, axis=-1, keepdims=True) + 1e-12) * .0026
    a, b = a + n, b - n                                               # cada ponto fica um pouco de través
    e = b - a
    u = np.clip(((X[:, None] - a) * e).sum(-1) / (e * e).sum(-1), 0, 1)
    d = np.linalg.norm(X[:, None] - a - u[..., None] * e, axis=-1)
    k = d.argmin(1)
    i = np.arange(len(X))
    f = np.minimum(np.linalg.norm(X[:, None] - a, axis=-1), np.linalg.norm(X[:, None] - b, axis=-1)).min(1)
    return d[i, k], u[i, k], f, j[i, k]


def couro_queimado(t):
    x, z = t.P[:, 0], t.P[:, 2]
    k = np.zeros(len(x), np.float32)
    q = t.eh("painel")
    k[q] = .95 * faixa(z[q], 1.29, 1.13)
    q = t.eh("ombreira_0")
    k[q] = .55 * faixa(x[q], .19, .25)
    q = t.eh("ombreira_1")
    k[q] = .75 * faixa(x[q], .24, .31)
    q = t.eh("gola")
    k[q] = .55 * faixa(z[q], 1.60, 1.63)
    bota = t.eh("bota")
    k[bota] = faixa(z[bota], .42, .16)
    c, r, m = couro(t, QUEIMADO, k)
    # gola: a orla de cima clara, que a separa do chão escuro
    q = t.eh("gola", "ombreira")
    g = q * np.maximum(faixa(t.fino, 60, 130), faixa(t.beira, .006, .001)) * faixa(t.ruido(.024, 81, 5, .7), .40, .56)
    c = mix(g * .45, c, "#94704F")
    q = t.eh("painel")
    if q.any():
        d, u, furo, i = _costura(t, q)
        w = .0036 if not t.leve else .0046
        torce = .5 + .5 * np.sin((u * 16 + d / .0036 * 1.6) * 2.6)    # a linha tem dois cabos
        li = faixa(d, w, w * .72)
        lado = np.random.default_rng(9).random(999)[i]
        cl = mix(faixa(torce, .15, .75), "#6A5C4A", "#C6B598") * (.70 + .45 * lado)[:, None]
        cl = mix(faixa(z[q], 1.22, 1.13) * .55, cl, "#2A2420")
        c[q] = c[q] * (1 - .55 * faixa(d, w * 2.6, w))[:, None]       # o couro repuxa e suja à volta do ponto
        c[q] = mix(li, c[q], cl)
        c[q] = mix(faixa(furo, .0026, .0014) * (1 - li * .4), c[q], "#060403")
        r[q] = r[q] * (1 - li) + .90 * li
        y = np.zeros(len(x), np.float32)
        y[q] = .0026 * np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)) * (.8 + .2 * torce) - .0016 * faixa(d, w * 3, w)
        t.h += y
    e = np.zeros((len(x), 3), np.float32)
    if bota.any():
        f, casco = fendas_da_bota(t)
        f = f * bota
        c = mix(casco * bota * .85, c, mix(faixa(t.ruido(.013, 90, 4, .7), .42, .62), "#14110F", "#39332F"))
        c = mix(casco * bota * .45, c, "#0F0D0C")                     # carvão fosco, para a brasa ler mesmo ao pé do lume
        c = mix(faixa(f, .02, .35), c, "#2A2523")                     # apagada, a fenda é cinza e carvão
        r = np.where(bota, r * (1 - casco) + .88 * casco, r)
        t.h += -.0022 * faixa(f, .02, .5)
        e = brasa(f)
    return c, r, m, e, {}


def _rede(t, P, k, cel, larga, sem):
    """Fendas de carvão aceso: paredes de células tortas, de largura que muda, interrompidas. k = calor 0 a 1."""
    T = np.stack([t.ruido(cel * 1.1, sem + i, 4, .62, P=P) - .5 for i in range(3)], 1)
    d, _, _ = t.celulas(cel, sem, P + T * cel * 2.1)
    abre = faixa(t.ruido(cel * 1.5, sem + 5, 3, .6, P=P) + .12 * k, .42, .66)       # onde a fenda está aberta
    w = larga * (.25 + 1.0 * abre) * (.35 + .75 * k)
    m = d * cel
    w = np.maximum(w, t.px * (.36 if t.leve else .55))
    return np.maximum(faixa(m, w, w * .25), .30 * faixa(m, w * 3.2, w * .6)) * faixa(abre, .06, .40)      # linha viva e o vermelho que ela aquece à volta


def fendas_da_bota(t):
    """Fortes na sola e na biqueira, a morrer para cima; nada acima de z 0,35."""
    x, y, z = t.P.T
    k = np.maximum(faixa(z, .34, .03) ** 1.15 * .72, np.maximum(faixa(z, .036, .004), faixa(y, -.150, -.215) * faixa(z, .10, .05)))
    k = k * faixa(z + (t.ruido(.06, 91, 4) - .5) * .30, .33, .22)
    k = k * faixa(t.ruido(.085, 92, 3), .36, .52, .45, 1)             # umas zonas ainda vivas, outras já frias
    f1 = _rede(t, t.P, k, .054, .0033, 93)
    f2 = _rede(t, t.P, k, .024, .0014, 94) * faixa(t.ruido(.050, 95, 3), .54, .66) * (not t.leve)
    n = t.ruido(.014, 96, 5, .72)
    cheia = faixa(k + (n - .5) * 1.7 + (t.ruido(.045, 97, 3) - .5) * 1.2, .99, 1.45) * (.25 if t.leve else .46)
    f = np.maximum(f1 * (.40 + .80 * k), np.maximum(f2 * (.10 + .60 * k), cheia)) * faixa(k, .03, .30)
    if t.leve:
        f = f * faixa(t.px, .0085, .0050, .12, 1)                    # onde o UV desta malha estica, a rede borrava
    return np.clip(f, 0, 1), faixa(k, .05, .55)


def correia(t):
    x, z = t.P[:, 0], t.P[:, 2]
    c, r, m = couro(t, CORREIA, t.eh("correia") * faixa(z, .22, .10) * .7, 1.2)
    b = faixa(t.beira + (t.ruido(.016, 101, 4, .7) - .5) * .010, .0062, .0014)      # beiras cortadas e roçadas
    c = mix(b * .62, c, "#B08B66")
    t.h += -.0010 * faixa(np.abs(t.beira - .0085), .0016, .0004) * t.eh("cinto")
    c = mix(faixa(np.abs(t.beira - .0085), .0018, .0006) * .55 * t.eh("cinto"), c, "#1A100A")   # vinco de ferro a correr junto à beira
    q = t.eh("cinto")
    if q.any():
        y = t.P[:, 1]
        a = np.arctan2(x, -(y + .045))
        # vincos deitados, de quem se dobra: mais fundos dos lados
        s = np.stack([a * .05, z, 0 * z], 1).astype(np.float32)
        v = t.ruido(.017, 102, 3, .55, P=s) + (t.ruido(.007, 103, 2, .6, P=s) - .5) * .5
        vi = faixa(np.abs(v - .5), .030, .004) * faixa(t.ruido(.05, 104, 2), .42, .56) * q
        c = mix(vi * .62, c, "#150C07")
        c = mix(faixa(np.abs(v - .57), .035, .010) * .22 * q, c, "#A8835F")
        t.h += -.0019 * vi + .0016 * (v - .5) * q
        # dois furos gastos ao lado da fivela, e a zona que ela poliu
        for fx in (.074, .104):
            fz = 1.104 - .045 * -(fx) * 1.0
            d = np.hypot(x - fx, (z - fz) * .82) + (y > 0) * 9
            c = mix(faixa(d, .0125, .0050) * .50, c, "#B8936C")
            c = mix(faixa(d, .0052, .0036), c, "#050302")
            t.h += -.0028 * faixa(d, .0055, .0034) + .0008 * faixa(np.abs(d - .0075), .0025, 0)
            r = r - .12 * faixa(d, .016, .007)
        d = np.maximum(np.abs(x + .006) - .056, np.abs(z - 1.104) - .050) + (y > 0) * 9
        p = faixa(d, .030, .002) * faixa(t.ruido(.02, 105, 4), .38, .55, .4, 1)
        c = mix(p * .30, c, "#8A6444")
        r = r * (1 - .28 * p)
        t.h *= 1 - .45 * p * (t.h > -9)
    return c, np.clip(r, .42, .88), m


# --------------------------------------------------------------------------
# Cobre
# --------------------------------------------------------------------------
def cobre(t):
    """Batido em planos de 8 a 15 mm, com aresta entre eles; fuligem nos fundos, quina viva."""
    n1, n2, n3 = t.ruido(.06, 111, 5, .64), t.ruido(.019, 112, 5, .7), t.ruido(.006, 113, 3, .7)
    par, tom, C = t.celulas(.0125, 114, t.P + .003 * (t.ruido(.02, 119, 2) - .5)[:, None] * 4)
    cova = ((t.P + .003 * (t.ruido(.02, 119, 2) - .5)[:, None] * 4 - C) ** 2).sum(1)                                    # cada pancada é uma cova rasa; as beiras encontram-se em aresta
    t.h += cova * 17 + .0004 * (n3 - .5) + .0010 * (n2 - .5)
    c = mix(faixa(n1, .38, .62), "#B9683C", "#7A4128")
    c = c * ((.84 + .32 * tom) * faixa(cova, 1.5e-5, 5.5e-5, .82, 1.16))[:, None]
    c = mix(faixa(n2, .52, .74) * .40, c, "#4B3026")
    c = mix(faixa(t.ruido(.035, 116, 3), .56, .70) * .30, c, "#8A4A5A")   # roxo de recozido
    fun = faixa(t.ao + (n2 - .5) * .7, .66, .22)
    desg = np.random.default_rng(117).random(len(t.nomes))[t.peca]    # os quatro fechos gastaram-se de maneira diferente
    ful = faixa(n1 * .5 + n2 * .5 + (desg - .5) * .10, .52, .66) * .55
    esc = np.maximum(fun * .90, ful)
    c = mix(esc, c, "#1A1210")
    g = faixa(t.quina + (n2 - .5) * .0050 + (n3 - .5) * .0020, .0026, .0007) * (1 - .5 * fun)
    c = mix(g * .88, c, "#E0996A")
    risco = t.golpes(118, 5 if not t.leve else 2, .014, .0004)
    c = mix(risco * .5, c, "#D08A5E")
    r = .43 + (n2 - .5) * .55 + (tom - .5) * .10 + .34 * esc - .10 * g
    return c, np.clip(r, .30, .85), np.clip(.92 - .62 * esc, .2, .95)


# --------------------------------------------------------------------------
# Pele, olhos, cabelo
# --------------------------------------------------------------------------
def _da_cara(t, q):
    V, _, _, at, _ = Fi.pele()
    d, i = cKDTree(V).query(t.P[q], k=4, workers=FIOS)
    w = np.exp(-(d / (d[:, :1] + .0005)) ** 2)
    w /= w.sum(1, keepdims=True)
    return [(a[i] * w).sum(1).astype(np.float32) for a in at]


PELE = ("#BC8A68", "#A87355")


def _tom_de_pele(t):
    n1, n2 = t.ruido(.060, 121, 5, .64), t.ruido(.012, 122, 4, .7)
    c = mix(faixa(n1, .36, .66), *PELE)
    return c * (1 + (n2 - .5) * .35)[:, None], n1, n2


def pele(t):
    """Pele de 52 anos ao pé do lume. Mão direita: carvão com fendas."""
    x, y, z = t.P.T
    ax = np.abs(x)
    c, n1, n2 = _tom_de_pele(t)
    n3 = t.ruido(max(.0036, t.passo * 1.6), 123, 2, .7)
    r = .63 + (n2 - .5) * .5
    e = np.zeros((len(x), 3), np.float32)
    cara = t.eh("cabeca")
    if cara.any():
        q = cara
        som, _, ruga = _da_cara(t, q)
        X, Y, Z, k = ax[q], y[q], z[q], c[q]
        a1, a2 = n1[q], n2[q]
        frente = faixa(Y, -.060, -.105)
        g = lambda u, v, a, b: np.exp(-((X - u) / a) ** 2 - ((Z - v) / b) ** 2) * frente  # noqa: E731
        k = mix(g(.0, 1.690, .040, .022) * .20, k, "#D2A583")          # testa e osso da face apanham luz
        k = mix(g(.046, 1.612, .013, .008) * .26, k, "#D6A98A")
        rub = np.maximum(g(.043, 1.597, .022, .015) * .55, np.maximum(g(0, 1.603, .011, .010) * .38, faixa(X, .070, .080) * .20 * (Y < -.0)))
        k = mix(rub * (.65 + 1.4 * (a1 - .35)), k, "#A3473A")
        k = mix(g(0, 1.556, .024, .010) * .12, k, "#9A6A52")
        # sardas e manchas do sol
        sd, st, _ = t.celulas(.0075, 124)
        k = mix((faixa(np.linalg.norm(t.P - t.celulas(.0075, 124)[2], axis=1), .0021, .0009) * (st > .60))[q] * faixa(a1, .46, .58) * .22, k, "#7A4A34")
        del sd
        k = mix(np.clip(som, 0, 1) * .26, k, "#7E4E3B")
        k = mix(np.clip(ruga, 0, 1) * .34, k, "#7A4735")
        # lábios, medidos na malha: a máscara da forma fina fica alta demais
        cx, zf = np.clip(X / .0245, 0, 1), 1.5712
        alto = .0098 * (1 - cx ** 2) ** .75 * (1 + .10 * np.exp(-((X - .0060) / .004) ** 2) - .14 * np.exp(-(X / .003) ** 2))
        baixo = .0112 * (1 - cx ** 2) ** .85
        li = faixa(np.where(Z > zf, (Z - zf) / np.maximum(alto, 1e-4), (zf - Z) / np.maximum(baixo, 1e-4)) + (a2 - .5) * .5, 1.10, .78) * (Y < -.12) * (X < .0245)
        k = mix(li * .66, k, mix(faixa(Z, zf - .001, zf + .002), "#A04F45", "#85392F"))
        k = mix(li * faixa(np.abs(Z - zf + .006), .0035, .0) * .22, k, "#C98474")
        r[q] = r[q] - .13 * li
        # fuligem esfumada à volta dos olhos: densa na pálpebra, a fugir para a têmpora
        dx, dz = X - OLHOS[0], Z - OLHOS[2]
        dx = np.where(dx > 0, dx * .62, dx * .95)
        dz = dz - np.maximum(X - OLHOS[0], 0) * .28
        d = np.hypot(dx / .0165, np.where(dz > 0, dz / .0118, dz / .0095)) + (a2 - .5) * .9 + (a1 - .5) * .7
        k = mix(faixa(d, 1.70, .55) ** 1.25 * .82 * frente, k, "#241B18")
        k = mix(faixa(d, .98, .62) * .55 * frente, k, "#0E0A09")
        r[q] = r[q] + .20 * faixa(d, 1.5, .7) * frente
        if t.leve:                                                    # a pálpebra quase tapa o olho desta malha: ele continua pintado na beira dela
            ex, ez = X - .0287, Z - 1.6318
            ol = faixa(np.hypot(ex / .0125, ez / .0058), 1.0, .72) * frente
            ir = np.hypot(ex, Z - 1.6328) / .0062
            k = mix(ol, k, mix(faixa(ir, 1.12, .9), lin("#C9BCAC"), mix(faixa(ir, .50, .30), "#E09A3C", "#0A0604")))
        # umas dedadas de fuligem na testa e no queixo
        k = mix(faixa(t.ruido(.030, 125, 5, .7)[q], .60, .74) * .12, k, "#3A2A22")
        # sobrancelha fina, pelo a pelo
        s0 = np.clip((X - .0135) / .0415, 0, 1)                       # do nariz para a têmpora
        eixo = 1.6452 + .0068 * np.sin(np.clip(s0 / .72, 0, 1) * math.pi / 2) - .0062 * np.clip((s0 - .66) / .34, 0, 1) ** 1.4
        meia = .0027 * faixa(s0, .0, .14, .55, 1) * faixa(s0, 1.0, .45, .30, 1)
        pelos = grao(np.stack([(X + (Z - eixo) * -1.1) / .0011, (Z - eixo) / .006, 0 * X], 1).astype(np.float32), 1.0, 127)
        so = faixa(np.abs(Z - eixo) + (pelos - .5) * .0022, meia, meia * .35) * (X > .0125) * (X < .056) * (Y < -.07)
        k = mix(so * faixa(pelos, .1, .7, .55, .88), k, "#3B2E28")
        t.h[q] += .0004 * so
        # raiz do cabelo: fios pintados na pele, cada vez mais juntos até ao casco
        cab = t.casco(t.P[q])
        k = mix(faixa(cab + (a2 - .5) * .010 + (a1 - .5) * .006, .010, .001) * .62, k, "#81756B")      # sombra da raiz
        f, tom = t.raizes(q, cab)
        k = mix(f, k, mix(tom, "#6B615A", "#A8A098"))
        t.h[q] += .0001 * f + .00035 * (a2 - .5) * 2 + .00025 * (n3[q] - .5) - .0004 * ruga
        t.ao[q] *= faixa(cab, -.001, .005, .85, 1)
        r[q] = np.maximum(r[q], .92 * faixa(cab, .020, .010))
        t.liso[q] = faixa(cab, .006, .022, .10, 1)
        k = mix(faixa(Z, 1.50, 1.44) * .35, k, "#5E3B2B")
        c[q] = k
    mao = ~cara
    if mao.any():
        k = faixa(ax + (n1 - .5) * .24 + (n2 - .5) * .12, .350, .600) * mao              # do cotovelo para a mão
        c = mix(faixa(k, .0, .55) * .80, c, mix(faixa(n2, .40, .62), "#3E2E25", "#5E4636"))
        c = mix(faixa(k, .30, 1.) * .93, c, mix(faixa(n2, .42, .62), "#15110F", "#302822"))
        c = mix(faixa(t.fino, 45, 120) * k * .22, c, "#7A5C48")       # nós dos dedos roçados
        c = mix(faixa(-t.fino, 30, 110) * .45 * mao, c, "#120D0B")
        r = np.where(mao, r + .30 * k, r)
        t.h[mao] += (.0009 * (n2 - .5) + .0005 * (n3 - .5))[mao]
        d = mao & (x < 0)
        if d.any():
            q = faixa(ax + (n1 - .5) * .14, .625, .715) * d
            costa = faixa(t.N[:, 2], -.55, .25, .55, 1)               # menos na palma
            f = np.maximum(_rede(t, t.P, q, .026, .0018, 131) * (.32 + .72 * q) * faixa(t.ruido(.045, 135, 3), .38, .56, .35, 1), _rede(t, t.P, q, .0105, .0009, 132) * .45 * faixa(t.ruido(.03, 133, 3), .48, .60))
            ponta = faixa(ax + (n2 - .5) * .05, .800, .830) * faixa(n2, .50, .62) * .45
            f = np.maximum(f, ponta) * faixa(q, .05, .45) * costa * d
            c = mix(q * .75, c, mix(faixa(n2, .44, .60), "#12100E", "#332C28"))
            c = mix(faixa(f, .02, .35), c, "#2A2523")
            t.h += -.0014 * faixa(f, .02, .5) + .0010 * q * (t.ruido(.007, 134, 3, .7) - .5)
            e = brasa(f * .74)
    c = c * faixa(t.ao, .05, .75, .50, 1)[:, None]
    return c, np.clip(r, .36, .95), np.zeros(len(r), np.float32), e, {}


def olhos(t):
    dx, dz = np.abs(t.P[:, 0]) - .02865, t.P[:, 2] - 1.63365
    a = np.hypot(dx, dz) / (.0066 if t.leve else .0056)
    n = t.ruido(.0022, 141, 3)
    c = mix(faixa(n, .40, .66), "#D6CABC", "#B99C8B")
    c = mix(faixa(a, 1.0, 2.0) * .35, c, "#8E6A5A")
    ir = mix(faixa(a + np.sin(np.arctan2(dz, dx) * 17) * .05, .42, .80), *(("#F2B050", "#C97A26") if t.leve else ("#D89338", "#8E521B")))
    ir = mix(faixa(a, .78, 1.0), ir, "#3A1C0A")
    c = mix(faixa(a, 1.08, .96), c, ir)
    c = mix(faixa(a, .46, .36), c, "#020201")
    z = t.P[:, 2] - OLHOS[2]
    c = c * faixa(z, .0075, .0025, .85 if t.leve else .45, 1)[:, None]                   # sombra da pálpebra
    return c, np.full(len(a), .17, np.float32), np.zeros(len(a), np.float32)


def cabelo(t):
    """Grisalho: raiz só um pouco mais escura, a clarear logo; fio muito fino e desigual; ponta da trança queimada."""
    f = fios(t.T.astype(float)).astype(np.float32)
    casco, tr = t.eh("cabelo"), t.eh("tranca")
    foge = np.stack([(t.ruido(.030, 154, 2, .5, P=t.T) - .5) * .008, 0 * f], 1).astype(np.float32)      # os fios não vão a direito
    W = t.T + foge
    dado = lambda a, b: np.modf(np.abs(np.sin(a * 12.9898 + b * 78.233 + 3.1) * 43758.5453))[0].astype(np.float32)  # noqa: E731
    fio = lambda w, L, s: dado(np.floor(W[:, 0] / w) + s, np.floor(W[:, 1] / L + dado(np.floor(W[:, 0] / w), s)))  # noqa: E731
    p = max(.00075, t.passo * .80)                                    # um fio por texel, cada um com o seu tom e comprimento
    g3, g1 = fio(p, .110 if t.leve else .060, 1.), .5 * (fio(p * 1.7, .045, 2.) + fio(p * 2.9, .080, 3.))
    g2 = t.ruido(.014, 152, 3, .6, P=W * np.array([1, .08], np.float32))
    k = np.clip(.5 + (.50 if t.leve else 1.05) * (g3 - .5) + .60 * (g1 - .5) + .50 * (g2 - .5) + (.22 * tr + .05) * (f - .5), 0, 1)
    solta = t.eh("madeixa")                                           # tiras de dois texels: um tom só em cada uma
    k = np.where(solta, .52 + .30 * dado(np.floor(t.T[:, 0] / .013 + .5), 5.) + .10 * (g2 - .5), k).astype(np.float32)
    c = mix(k, "#4E4641", "#A19A92")
    c = mix(faixa(k, .74, .98) * .60, c, "#C8C2BA")
    c = mix(faixa(k, .30, .05) * .70, c, "#2B2420")
    ra = np.where(casco, np.minimum(t.testa(t.P), t.beira), 9).astype(np.float32)          # distância à pele descoberta ou à beira do casco
    raiz = np.where(casco, faixa(ra + (g2 - .5) * .050 + (g3 - .5) * .020, .038, .006), .0)
    raiz = np.maximum(raiz, .15 * solta)
    c = mix(raiz * .60, c, mix(k, "#4A423D", "#958C84"))
    beira = casco * faixa(ra + (g3 - .5) * .004, .010, .0005)
    c = mix(beira * .30, c, "#6E635B")
    t.ao *= 1 - .12 * beira
    t.ao[t.eh("madeixa")] = 1
    c = mix(faixa(t.ao + (g2 - .5) * .3, .60, .15) * .75, c, "#1E1916")
    c = np.where(tr[:, None], mix(faixa(-t.largo, 8, 60) * .5, c, "#1E1916"), c)
    q = faixa(t.P[:, 2] + (g1 - .5) * .10 + (g2 - .5) * .10, 1.165, 1.085) * (tr | t.eh("pincel"))
    c = c * np.where(tr, .84, 1)[:, None]
    c = mix(q * .92, c, mix(faixa(k, .5, .9), "#120D0B", "#3A2A20"))
    r = .82 + (1 - k) * .08 + .10 * q + .12 * raiz
    t.h += .00016 * k
    t.liso[:] = np.where(casco, .15, .70)
    return c, np.clip(r, .60, 1), np.zeros(len(r), np.float32)


# --------------------------------------------------------------------------
def _inclina(normal, h, o):
    """Soma à normal tangente o declive do relevo miúdo, medido ao dobro da janela."""
    H, W = h.shape
    out = []
    for ax, s in ((1, o["sx"]), (0, o["sy"])):
        a, b = np.roll(h, -1, ax), np.roll(h, 1, ax)
        i = np.where(o["cheio"], o["peca"], -1)
        ok = (np.roll(i, -1, ax) == i) & (np.roll(i, 1, ax) == i) & (i >= 0)
        out.append(np.clip(np.where(ok, (a - b) / (2 * s), 0), -.9, .9))
    m = lambda x: x.reshape(H // 2, 2, W // 2, 2).mean((1, 3))  # noqa: E731
    dx, dy = m(out[0]), m(out[1])
    n = normal / np.maximum(normal[..., 2:], .2)
    n = np.stack([n[..., 0] - dx, n[..., 1] + dy, np.ones_like(dx)], -1)          # linha 0 em cima: v cresce ao contrário
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def pinta(m, o, encaixe, versao):
    """m = relevo.assa, o = superficie.mapas. Devolve cor (sRGB), normal, orm (oclusão, aspereza, metal) e emissao (sRGB), de 0 a 1."""
    leve = versao == "leve"
    H, W = m["ids"].shape
    cor, orm, emi, h = np.zeros((H, W, 3), np.float32), np.zeros((H, W, 3), np.float32), np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
    orm[..., 0], orm[..., 1] = o["ao"], .8
    dist = lambda alvo: (lambda P: cKDTree(alvo).query(P, workers=FIOS)[0].astype(np.float32)) if len(alvo) else (lambda P: np.full(len(P), 9, np.float32))  # noqa: E731
    i = lambda n: (m["ids"] == IDS.index(n)) & o["cheio"]  # noqa: E731
    casco = np.isin(o["peca"], [k for k, n in enumerate(o["nomes"]) if n == "cabelo"]) & o["cheio"]
    pel = i("pele") & (o["ao"] > .30) & (m["P"][..., 1] < .0) & (np.abs(m["P"][..., 0]) < .12)
    if casco.any():                                                   # a pele que o casco tapa não conta como testa
        C, Nc, S = m["P"][casco], m["n0"][casco], m["P"][pel]
        j = cKDTree(C).query(S, workers=FIOS)[1]
        v = S - C[j]
        f = (v * Nc[j]).sum(1)
        pel[pel] = ~((f < .0005) & (np.linalg.norm(v - f[:, None] * Nc[j], axis=1) < .0015))
    d_casco, d_testa = dist(m["P"][casco][::3]), dist(m["P"][pel][::3])
    conta, liso = {}, np.ones((H, W), np.float32)
    for nome, faz in (("la_ferrugem", la_ferrugem), ("la_carvao", la_carvao), ("saia", saia), ("couro_queimado", couro_queimado), ("correia", correia), ("cobre", cobre), ("pele", pele), ("olhos", olhos), ("cabelo", cabelo)):
        q = i(nome)
        if not q.any():
            continue
        t = Texels(m, o, q, leve)
        t.casco, t.testa = d_casco, d_testa
        c, r, k, *e = faz(t)
        cor[q], orm[q, 0], orm[q, 1], orm[q, 2], h[q] = c * faixa(t.ao, .0, .7, .62, 1)[:, None], t.ao, r, k, t.h
        liso[q] = t.liso
        if e:
            emi[q] = e[0]
            conta.update(e[1])
    viz = ndi.distance_transform_edt(~o["cheio"], return_distances=False, return_indices=True)
    cor, orm, emi = (x[tuple(viz)] for x in (cor, orm, emi))
    media = lambda x: x.reshape(H // 2, 2, W // 2, 2, 3).mean((1, 3))  # noqa: E731
    calmo = m["normal"].copy()                                        # o relevo assado dos fios é largo demais: baixa, e fica o fio fino
    calmo[..., :2] *= liso[::2, ::2, None]
    if conta:
        print(f"  {versao}/{encaixe}", {k: round(v, 3) for k, v in conta.items()}, flush=True)
    return dict(cor=srgb(media(cor)).astype(np.float32), normal=(_inclina(calmo, h, o) * .5 + .5).astype(np.float32), orm=np.clip(media(orm), 0, 1), emissao=srgb(media(emi)).astype(np.float32))
