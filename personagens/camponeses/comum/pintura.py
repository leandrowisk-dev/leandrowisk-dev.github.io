"""Pintura das superfícies dos camponeses, ponto a ponto do atlas. Medidas em mm, cores lineares.

Cada função recebe um `Pontos` (só os pontos de uma peça ou superfície) e devolve dict(cor, rug, met, h), com h = relevo em mm.
O que não se repete (mancha, sujeira, desgaste) é desenhado na posição 3D em T-pose: não aparece emenda entre ilhas de UV.
Trama, mecha e fio seguem o pano (UV em mm). Na leve o ponto mede ~5 mm: a trama fina sai e o desenho grande ganha contraste."""
from __future__ import annotations

import numpy as np

import texturas as T
from .malha import lin, liso

_r = np.random.default_rng(77)
_G3 = _r.random((64, 64, 64)).astype(np.float32)
_G2 = _r.random((512, 512)).astype(np.float32)
_LAD = {}


# ==========================================================================
# Ruídos (em mm; a oitava menor que o ponto não entra: viraria chiado)
# ==========================================================================
def _amostra(G, q):
    from scipy.ndimage import map_coordinates
    i = np.floor(q)
    f = q - i
    f = f * f * (3 - 2 * f)
    return map_coordinates(G, (i + f).T, order=1, mode="grid-wrap", prefilter=False)


def ruido(X, cel, seed=0, oit=3, estica=None, texel=0.):
    """Ruído de valor em [-1, 1] nos pontos X (n, 2 ou 3), em mm. `cel`: tamanho da mancha maior; `estica`: alonga por eixo."""
    X = np.asarray(X, np.float32)
    if estica is not None:
        X = X / np.asarray(estica, np.float32)
    r = np.random.default_rng(seed)
    G = _G3 if X.shape[1] == 3 else _G2
    s, t, a = 0., 0., 1.
    for o in range(oit):
        c = cel / 2 ** o
        if o and c < 1.6 * texel:
            break
        s = s + a * (_amostra(G, X / c + r.random(X.shape[1]) * 60 + o * 17) * 2 - 1)
        t += a * a
        a *= .55
    return np.clip(s / np.sqrt(t) * 1.25, -1.4, 1.4)


def _h(i, j, k):
    a = np.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453
    return a - np.floor(a)


def foto(F, asset, largura_mm):
    """Irregularidade de um tecido ou couro de verdade (Poly Haven, CC0): cinza de média 0 e desvio ~1. None sem rede."""
    if asset not in _LAD:
        r = T.baixar("polyhaven", asset, "1k")
        if r is not None:                                     # nem toda foto é quadrada (caban: 1024 x 1018)
            from PIL import Image
            r = T.linear(np.asarray(Image.open(r[0]["cor"]).convert("L").resize((1024, 1024), Image.LANCZOS), np.float32) / 255)
        _LAD[asset] = r
    a = _LAD[asset]
    if a is None:
        return 0 * F.u
    return T.amostrar(dict(det=a, escala=largura_mm), np.c_[F.u, F.v], F.passo)


def mix(a, b, t):
    t = np.asarray(t, np.float32)[..., None]
    return a * (1 - t) + b * t


g_ = lambda x, m, s: np.exp(-((x - m) / s) ** 2)  # noqa: E731


# ==========================================================================
class Pontos:
    """Campos por ponto: P e N (T-pose, mm), u e v (mm do pano; v cresce para cima), cv (cor do modelador), h0 (dobra desenhada, mm),
    curva (quina + / canto -), perto e longe (oclusão 0..1), dens (px finais por mm), passo (mm por ponto pintado), leve, peca."""

    def __init__(self, **k):
        self.__dict__.update(k)

    def __len__(self):
        return len(self.u)

    def so(self, m):
        return Pontos(**{k: v[m] if isinstance(v, np.ndarray) and len(v) == len(self.u) else v for k, v in self.__dict__.items()})

    @property
    def uv(self):
        return np.c_[self.u, self.v]

    @property
    def x(self):
        return self.P[:, 0]

    @property
    def y(self):
        return self.P[:, 1]

    @property
    def z(self):
        return self.P[:, 2]


def saida(cor, rug, h=None, met=0.):
    n = len(cor)
    c = lambda q: np.broadcast_to(np.asarray(q, np.float32), (n,)).copy()  # noqa: E731
    return dict(cor=np.asarray(cor, np.float32), rug=c(rug), h=c(0. if h is None else h), met=c(met))


def dobra(F, base, vale, crista):
    """Desfaz a cor do modelador: -1 no fundo da prega, +1 na crista (canal verde)."""
    l_, b, v, c = F.cv[:, 1], base[1], vale[1], crista[1]
    return np.where(l_ < b, (l_ - b) / max(b - v, 1e-4), (l_ - b) / max(c - b, 1e-4)).clip(-1.3, 1.3).astype(np.float32)


def bainha(F, filtro, eixo=(0., -45.), passo=1.0):
    """Distância (mm) de cada ponto à beirada da peça, só nos trechos aceitos por `filtro(meio do trecho)`, e a posição ao
    longo dela (mm, pelo ângulo em volta do corpo)."""
    from scipy.spatial import cKDTree
    B = F.borda.get(F.peca)
    if B is None:
        return np.full(len(F), 1e3, np.float32), F.u
    B = np.asarray(B, float) * 1000
    B = B[filtro(B.mean(1))]
    if not len(B):
        return np.full(len(F), 1e3, np.float32), F.u
    L = np.linalg.norm(B[:, 1] - B[:, 0], axis=1)
    Q = np.concatenate([a + (b - a) * np.linspace(0, 1, max(2, int(l_ / passo)))[:, None] for (a, b), l_ in zip(B, L)])
    d, i = cKDTree(Q).query(F.P, workers=2)
    q = Q[i]
    th = np.arctan2(q[:, 0] - eixo[0], -(q[:, 1] - eixo[1]))
    return d.astype(np.float32), (th * np.median(np.hypot(Q[:, 0] - eixo[0], Q[:, 1] - eixo[1]))).astype(np.float32)


def bainha_uv(F, lado="baixo"):
    """O mesmo, para tubo ou tira: pela UV em mm da própria ilha."""
    d = np.zeros(len(F), np.float32)
    for i in np.unique(F.ilha):
        k = F.ilha == i
        d[k] = {"baixo": F.v[k] - F.v[k].min(), "alto": F.v[k].max() - F.v[k], "esq": F.u[k] - F.u[k].min(), "dir": F.u[k].max() - F.u[k]}[lado]
    return d


def pontos_de_linha(d, s, alvo, passo=8.0, ponto=5.0, grosso=.95):
    """Pesponto: (linha 0..1, furo e sulco 0..1). d = distância à beirada, s = posição ao longo dela."""
    c = s / passo
    i = np.floor(c)
    x = (c - i - .5) * passo
    dd = d - alvo - .5 * (_h(i, 3, 1) - .5) - .12 * x * (_h(i, 5, 2) - .5)
    fio = liso(grosso, grosso * .45, np.abs(dd)) * liso(ponto / 2 + .5, ponto / 2 - .5, np.abs(x) - .4 * (_h(i, 9, 3) - .5))
    sulco = np.exp(-((d - alvo) / 1.9) ** 2)
    return fio.astype(np.float32), sulco.astype(np.float32)


# ==========================================================================
# Panos
# ==========================================================================
def _fio_a_fio(F, fio, tipo):
    """Trama em escala real. O ponto da cheia mede ~0,6 a 0,9 mm: o fio de 1,8 aparece como risco irregular e a diagonal da
    sarja (repete a cada ~5 mm) é o que se lê. Devolve (tom ~-1..1, altura 0..1)."""
    u, v, t = F.u, F.v, F.passo
    # cada fio tem o seu tom, que muda ao longo dele (fiado à mão)
    a = ruido(np.c_[u, v], fio * 1.15, 11, 1, (1, 26)) + .5 * ruido(np.c_[u, v], fio * 2.6, 12, 1, (1, 22))
    b = ruido(np.c_[u, v], fio * 1.15, 13, 1, (26, 1)) + .5 * ruido(np.c_[u, v], fio * 2.6, 14, 1, (22, 1))
    if tipo == "sarja":
        L = fio * 2.83                                       # 2/2: quatro fios na diagonal
        k = float(np.clip(1.25 - t * 2 / L, 0, 1))
        x = (u + v) / L + .10 * ruido(F.uv, 14, 15, 2)
        d = (.5 + .5 * np.sin(2 * np.pi * x)) ** .8
        q = .5 + .5 * np.sin(2 * np.pi * (u - v) / L)         # quebra a diagonal em pontos
        alt = d * (.72 + .28 * q)
        return .40 * a + .34 * b + k * .75 * (alt - .5), k * alt + .10 * (a + b)
    L = fio * 2
    k = float(np.clip(1.2 - t * 2.2 / L, 0, 1))
    p, q = np.sin(2 * np.pi * u / L + .5 * a), np.sin(2 * np.pi * v / L + .5 * b)
    alt = .5 + .5 * p * q
    return .55 * a + .50 * b + k * .55 * (alt - .5), k * alt + .16 * (a + b)


def pano(F, base, vale, crista, fio=1.8, tipo="sarja", rug=.95, forca=.075, relevo=.16, mancha=.055, asset=None, tam_foto=274, f=None, dob=.95, k_foto=1.):
    """Pano de lã ou linho: prega na cor (fundo escuro), fio a fio, irregularidade de tecido fotografado e mancha larga."""
    f = dobra(F, *F.cores) if f is None else f
    le = F.leve
    cor = mix(np.broadcast_to(base, (len(F), 3)), vale, np.clip(-f * 1.15, 0, 1) ** .80 * dob)
    cor = mix(cor, crista, np.clip(f, 0, 1) * (.75 if le else .60))
    m1, m2 = ruido(F.P, 120, 21, 2), ruido(F.P, 34, 22, 3, texel=F.passo)
    tom = mancha * m1 + mancha * .8 * m2
    if le:
        fibra = ruido(F.uv, 14, 23, 2, (1, 3.2)) + ruido(F.uv, 14, 24, 2, (3.2, 1))
        tom = tom * 1.35 + .045 * k_foto * fibra
        h = .5 * fibra
        rug_ = rug + .02 * m2
    else:
        t, alt = _fio_a_fio(F, fio, tipo)
        ft = foto(F, asset, tam_foto) if asset else 0.
        tom = tom + forca * t + .038 * k_foto * ft
        h = relevo * alt + .055 * k_foto * ft
        rug_ = rug + .025 * m2 - .025 * (alt - .5)
    # a oclusão entra na cor de leve: o fundo do vinco nunca fica preto
    ao = .30 * F.perto + .70 * F.longe
    cor = cor * (1 + tom)[:, None]
    cor = mix(cor, vale * .80, np.clip(1 - ao, 0, 1) ** 1.2 * (.72 if le else .64))
    return saida(cor, np.clip(rug_, .80, 1.), h + F.h0 * (.9 if le else .75))


def cruz(F, passo=22., braco=7.5, grosso=2.4, dentro=13.):
    """X de linha crua em volta do retalho, pela UV em mm."""
    u0, u1, v0, v1 = F.u.min(), F.u.max(), F.v.min(), F.v.max()
    k = np.zeros(len(F), np.float32)
    for lado in range(4):
        a, b = (F.u, F.v) if lado < 2 else (F.v, F.u)
        a0, a1, b0, b1 = (u0, u1, v0, v1) if lado < 2 else (v0, v1, u0, u1)
        n = max(2, round((a1 - a0 - 20) / passo))
        x = (a - a0 - 10) / (a1 - a0 - 20) * n
        xx = (x - np.floor(x) - .5) * (a1 - a0 - 20) / n
        yy = b - (b0 + dentro if lado % 2 == 0 else b1 - dentro)
        m = (x > 0) & (x < n) & (np.abs(yy) < braco) & (np.abs(xx) < braco)
        k = np.maximum(k, m * liso(grosso, grosso * .4, np.minimum(np.abs(xx - yy), np.abs(xx + yy)) / 1.414))
    return k


def poeira(F, q, z0, alto, cor="#9A8463", forca=.45, piso=0.):
    """Terra seca só embaixo: some para cima, presa na trama, mais forte na beirada."""
    k = liso(z0 + alto, z0 + .15 * alto, F.z + .28 * alto * ruido(F.P, 38, 31, 3, texel=F.passo)) * (.62 + .38 * ruido(F.P, 9, 32, 2, texel=F.passo).clip(-1, 1))
    k = np.clip(k * forca, piso, 1)
    q["cor"] = mix(q["cor"], lin(cor), k)
    q["rug"] = q["rug"] + (.97 - q["rug"]) * np.clip(k * 1.2, 0, 1)
    return q


def beira(F, q, d, s, alvo=14., linha="#B9AC8C", alt=1.5, puido=.35, passo=9., ponto=5.6):
    """Bainha virada: volume, sulco, pesponto de linha crua e o fio puído na aresta."""
    k = 1.6 if F.leve else 1.
    vira = liso(alvo + 3, alvo - 2, d)
    q["h"] = q["h"] + alt * k * vira - 1.2 * k * g_(d, alvo + 1, 2.2 * k)
    q["cor"] = q["cor"] * (1 + .05 * vira - (.34 if F.leve else .30) * g_(d, alvo + 2.5 * k, 2.6 * k))[:, None]
    fio, _ = pontos_de_linha(d, s, alvo - 1.5, passo * (2.2 if F.leve else 1), ponto * (2.4 if F.leve else 1), 1.15 * (2.3 if F.leve else 1))
    q["cor"] = mix(q["cor"], lin(linha), fio * (.62 if F.leve else .85))
    q["h"] = q["h"] + .5 * fio
    p = liso(4.5 * k, .3, d + 1.6 * ruido(F.P, 7, 35, 2)) * puido
    q["cor"] = mix(q["cor"], np.clip(q["cor"] * 1.45 + .012, 0, 1), p)
    return q


def gasto(q, k, cor, rug=None):
    """Desgaste: desbota (ou lustra, se vier `rug`)."""
    k = np.clip(k, 0, 1)
    q["cor"] = mix(q["cor"], cor, k)
    if rug is not None:
        q["rug"] = q["rug"] * (1 - k) + rug * k
    return q


# O ruivo do design (#8F4A30) é o que se quer VER. A lã rebate luz nela mesma nas pregas e a luz quente empurra o matiz 3 a 4
# graus para o vermelho; o mapa leva o tom já compensado, 3 graus para o castanho e um pouco menos saturado.
RUIVO = dict(base="#8B5034", vale="#592D1D", crista="#9A5A3D", avesso="#6A3E2A", avesso_crista="#7C4F38", remendo="#9F6848")
DESBOTA = lin("#9F6A4C") / lin("#8B5034")


def la_ruiva(F, p, avesso=False, f=None, ponto=None):
    """O pano dos Gil, igual nos dois: ruivo de tinta caseira, que pegou desigual (ora mais castanho, ora mais desbotado)."""
    del p
    base, vale, crista = (lin(RUIVO[k]) for k in ("base", "vale", "crista"))
    if avesso:
        base, crista = lin(RUIVO["avesso"]), lin(RUIVO["avesso_crista"])
        vale = vale * .8
    if ponto is not None:                                     # remendo: outro pano, da mesma tintura
        base = lin(RUIVO["remendo"])
        crista = base * 1.15
    q = pano(F, base, vale, crista, 1.8, "sarja", .96, .085, .20, .05, "caban", 274, f)
    t1, t2 = ruido(F.P, 150, 41, 3), ruido(F.P, 46, 42, 3, texel=F.passo)
    k = np.clip(.5 * t1 + .5 * t2, -1, 1)
    q["cor"] = mix(q["cor"], q["cor"].mean(1, keepdims=True) * lin("#7E5540") / lin("#7E5540").mean(), .60 * np.clip(k, 0, 1))
    q["cor"] = mix(q["cor"], q["cor"].mean(1, keepdims=True) * lin("#8C4B2F") / lin("#8C4B2F").mean(), .50 * np.clip(-k, 0, 1))
    q["cor"] = q["cor"] * (1 + (.09 if F.leve else .07) * ruido(F.P, 95, 44, 3))[:, None]       # banho desigual
    # fio cru que a tinta não pegou: pontinhos claros soltos, só de perto
    if not F.leve:
        n = ruido(np.c_[F.u, F.v], 2.2, 43, 1, (1, 5))
        q["cor"] = mix(q["cor"], lin("#9E6A50"), .16 * liso(.95, 1.25, n))
    return q


def la_aberta(F, base, vale, crista, fio=2.2, rug=.95, f=None):
    """Lã de trama aberta (aveia, castanho): tafetá de fio grosso, com mescla."""
    q = pano(F, base, vale, crista, fio, "tafeta", rug, .10, .26, .06, None, f=f)
    if not F.leve:                                            # mescla: fibra clara e escura no mesmo fio
        m = ruido(np.c_[F.u, F.v], 2.6, 51, 1, (1, 7)) - ruido(np.c_[F.u, F.v], 2.6, 52, 1, (7, 1))
        q["cor"] = q["cor"] * (1 + .07 * np.clip(m, -1, 1))[:, None]
    return q


def linho(F, base, vale, crista, f=None, rug=.92, fio=1.3, trama=1.):
    """Linho: fio irregular, com nós compridos; amassado miúdo. `trama`: força da trama na cor (no pano claro e grande, 1 vira quadrícula
    de longe)."""
    q = pano(F, base, vale, crista, fio, "tafeta", rug, .06 * trama, .13 * min(1, .5 + .5 * trama), .04, "hessian_230", 269, f, k_foto=min(1, 1.3 * trama))
    n = ruido(F.uv, 3.0, 55, 1, (1, 9)).clip(.55, 1.4) - .55 + ruido(F.uv, 3.0, 56, 1, (9, 1)).clip(.55, 1.4) - .55
    a = ruido(F.P, 22, 57, 2)
    if not F.leve:
        q["cor"] = q["cor"] * (1 - .13 * trama * n)[:, None]
        q["h"] += .16 * trama * n
    q["h"] += .35 * a
    q["cor"] = q["cor"] * (1 + .03 * a)[:, None]
    return q


# ==========================================================================
# Velo e cabelo
# ==========================================================================
def _telha(x, y, larg, comp, linha, fios, semente):
    """Mechas que se cobrem como telha, com ponta torcida e fio frisado. Devolve (altura 0..1, 0 raiz..1 ponta, fio 0..1, sorteio)."""
    n0 = len(x)
    melhor, tt, ff, ss = np.full(n0, -9., np.float32), np.zeros(n0, np.float32), np.zeros(n0, np.float32), np.zeros(n0, np.float32)
    j0 = np.floor(y / linha)
    for dj in range(-1, int(np.ceil(comp * 1.25 / linha)) + 1):
        j = j0 + dj
        des = _h(j, 3, semente) * larg
        i0 = np.floor((x - des) / larg)
        for di in (-1, 0, 1):
            i = i0 + di
            a, b, c, e = (_h(i, j, semente + k) for k in (1, 2, 5, 8))
            L = comp * (.70 + .60 * a)
            t = ((j + .9 * b) * linha + linha * .4 - y) / L
            w = larg * (.46 + .52 * c) * (1 - .70 * liso(.40, 1., t))
            xc = des + (i + .5 + .7 * (e - .5)) * larg + larg * (.30 * np.sin(6.3 * a + t * (3.5 + 3 * c)) * (.25 + t) + .55 * (b - .5) * t)
            s = (x - xc) / w
            ok = (np.abs(s) < 1) & (t > 0) & (t < 1)
            h = np.where(ok, np.maximum(1 - s * s, 0) ** .55 * liso(1.02, .80, t) * (.5 + .5 * liso(0, .3, t)) + .70 * t + .40 * e, -9)
            m = h > melhor
            f = .5 + .5 * np.sin((s * fios + .26 * np.sin(t * 13 + 6 * c)) * np.pi + 6 * e)
            melhor, tt, ff, ss = np.where(m, h, melhor), np.where(m, t, tt), np.where(m, f, ff), np.where(m, e, ss)
    v = melhor < -8
    return np.where(v, 0, melhor / 2.), np.where(v, 0, tt), np.where(v, 0, ff), ss


def velo(F, p, gasto_=0.):
    """Pele de carneiro: mecha de 45 a 75 mm, raiz parda, ponta clara. O pano da mecha é entortado por um ruído largo e tem dois
    tamanhos que se revezam, para as costas não virarem estampa."""
    r, m, q_ = (lin(p[k]) for k in ("raiz", "meio", "ponta"))
    w1, w2 = ruido(F.P, 150, 61, 2), ruido(F.P, 150, 62, 2)
    x = F.u + 24 * w1 + 7 * ruido(F.P, 45, 63, 2)
    y = F.v + 20 * w2 + 7 * ruido(F.P, 45, 64, 2)
    k = 1.55 if F.leve else 1.
    ha, ta, fa, sa = _telha(x, y, 25 * k, 74 * k, 23 * k, 2.6, 1)
    hb, tb, fb, sb = _telha(x * .97 + 31, y + 13, 16 * k, 50 * k, 16 * k, 2.2, 40)
    qual = liso(-.25, .25, ruido(F.P, 70, 65, 2) + .8 * (ha - hb))
    h, t, f, s = (a * qual + b * (1 - qual) for a, b in ((ha, hb), (ta, tb), (fa, fb), (sa, sb)))
    h = h * (1 - .45 * gasto_)
    tufo = np.clip(F.cv[:, 1] / m[1], .5, 1.15)               # sombra dos tufos grandes que estão na malha
    cor = mix(np.broadcast_to(r * .55, (len(F), 3)), r, liso(.08, .30, h))
    cor = mix(cor, m, liso(.24, .56, h))
    cor = mix(cor, q_, liso(.46, .82, h) * (.62 + .38 * t))
    cor = cor * (1 - .15 * (1 - f) * liso(.02, .3, t))[:, None] * (1 + .10 * (s - .5))[:, None]
    # lanolina: áreas mais amarelas e outras acinzentadas; chuva e fumaça
    a1, a2 = ruido(F.P, 130, 66, 2), ruido(F.P, 40, 67, 2)
    cor = mix(cor, cor * lin("#D9BE8C") / lin("#D2C2A0"), .50 * np.clip(a1 + .3 * a2, 0, 1))
    cor = mix(cor, cor * lin("#B9AD97") / lin("#D2C2A0"), .55 * np.clip(-a1 - .3 * a2, 0, 1))
    cor = cor * (.60 + .40 * tufo)[:, None]
    ao = .45 * F.perto + .55 * F.longe
    cor = mix(cor, r * .55, np.clip(1 - ao, 0, 1) ** 1.3 * .55)
    return saida(cor, .95 - .03 * h, h * (11. if F.leve else 8.) + f * .20 * liso(0, .3, t) * (not F.leve))


def velo_mecha(F, p):
    """Mecha solta, de malha: fio frisado ao comprido, raiz parda e ponta clara."""
    r, m, q_ = (lin(p[k]) for k in ("raiz", "meio", "ponta"))
    d = bainha_uv(F, "baixo")
    L = np.maximum(d + bainha_uv(F, "alto"), 20)
    t = 1 - d / L                                             # 0 raiz, 1 ponta
    f = ruido(np.c_[F.u + 1.1 * np.sin(F.v * .42), F.v], 3.4 if not F.leve else 9, 68, 2, (1, 9), F.passo)
    tom = np.clip(F.cv[:, 1] / m[1], .45, 1.12)
    cor = mix(np.broadcast_to(r, (len(F), 3)), m, liso(-.05, .45, t + .16 * f))
    cor = mix(cor, q_, .55 * liso(.45, .95, t + .25 * f))
    lado = np.minimum(bainha_uv(F, "esq"), bainha_uv(F, "dir"))
    cor = mix(cor, r * .8, .55 * liso(5., 0., lado) * liso(1., .6, t))        # beirada da mecha na sombra da vizinha
    cor = cor * (.50 + .45 * tom)[:, None] * (1 + .24 * f)[:, None]
    cor = cor * (1 + .08 * ruido(F.P, 60, 69, 2))[:, None]
    ao = .5 * F.perto + .5 * F.longe
    cor = mix(cor, r * .55, np.clip(1 - ao, 0, 1) ** 1.4 * .45)
    return saida(cor, .94, 1.1 * f)


def cabelo(F, p, claro=1., denso=1.):
    """Fio a fio ao longo da mecha: três larguras de risco, raiz escura, ponta queimada de sol e lustro só na crista."""
    b, pt, rz = lin(p["base"]), lin(p["ponta"]), lin(p.get("raiz", "#2E1C13"))
    x = F.u + 1.6 * np.sin(F.v * .075) + 1.2 * ruido(F.uv, 30, 71, 1)
    X = np.c_[x, F.v]
    k = 2.2 if F.leve else 1.
    f1 = ruido(X, 2.1 * k, 72, 1, (1, 34))
    f2 = ruido(X, 5.5 * k, 73, 1, (1, 16))
    f3 = ruido(X, 13., 74, 1, (1, 7))
    f = .45 * f1 + .40 * f2 + .30 * f3
    tom = np.clip(F.cv[:, 1] / (b[1] * .85), .35, 1.5)
    cor = mix(np.broadcast_to(rz, (len(F), 3)), b, liso(-1.0, -.05, f))
    cor = mix(cor, pt, liso(.15, 1.0, f) * .60 * claro)
    cor = cor * (.42 + .58 * tom)[:, None] * 1.12
    ao = .45 * F.perto + .55 * F.longe
    cor = mix(cor, rz * .45, np.clip(1 - ao, 0, 1) ** 1.3 * .6)
    return saida(cor, np.clip(.70 - .10 * liso(.1, .9, f) + .05 * f3, .55, .85), (.42 * f1 + .75 * f2 + .5 * f3) * denso * (1.6 if F.leve else 1))


# ==========================================================================
# Couro, madeira solta
# ==========================================================================
def couro(F, p, rug=.60, quina=1., grao=1., tira=False):
    """Couro curtido em casa: grão fino, vinco escuro, quina raspada clara e lisa, lustro que vai e vem."""
    b, q_, vi = lin(p["base"]), lin(p["quina"]), lin(p["vinco"])
    ft = foto(F, "fabric_leather_02", 300)
    m1, m2, m3 = ruido(F.P, 70, 81, 3), ruido(F.P, 20, 82, 3, texel=F.passo), ruido(F.P, 5, 83, 2, texel=F.passo)
    _, _, _ = m1, m2, m3
    tom = np.clip(F.cv[:, 1] / b[1], .35, 1.35)
    cor = np.broadcast_to(b, (len(F), 3)) * (.45 + .55 * tom)[:, None]
    ru = ruido(F.uv + 6 * np.c_[m2, m1], 16, 84, 2, (1, 2.4), F.passo)       # vincos: linhas finas onde o ruído cruza zero
    vin = np.exp(-(ru / .09) ** 2) * liso(-.1, .5, m1 + .4 * m2)
    k = np.clip(F.curva * 2.6, -1, 1)
    if tira:                                                  # correia fina: a malha é toda quina; vale só a beirada dela
        k = liso(3.2, .6, np.minimum(bainha_uv(F, "baixo"), bainha_uv(F, "alto"))) * .75 - .1
    esc = np.clip(.42 * (1 - F.perto) + .40 * (1 - F.longe) + .28 * np.clip(-m1, 0, 1) + .55 * vin * (not F.leve) + .35 * np.clip(-k, 0, 1), 0, 1)
    cor = mix(cor * (1 + .10 * m2 + .06 * m3 + .05 * ft)[:, None], vi, esc * .85)
    cl = np.clip(quina * liso(.30, .95, k + .26 * m2 + .15 * m3) + .10 * np.clip(m1 - .3, 0, 1), 0, 1)
    cor = mix(cor * .92, q_, cl * .70)
    r = rug + .07 * m1 + .05 * m2 - .20 * cl + .12 * esc + .02 * ft
    return saida(cor, np.clip(r, .36, .9), grao * (.10 * ft + .14 * m3 - .55 * vin * (not F.leve)) + .35 * m2)


def aco(F, q, corpo, fio, marca):
    """Metal forjado: corpo batido (escuro no fundo da batida, claro na crista) e fio polido, para os dois se separarem de longe."""
    h = q["h"]
    if corpo.any():
        a = h[corpo] - np.median(h[corpo])
        a = np.clip(a / max(float(np.std(a)), 1e-3), -2, 2)
        q["cor"][corpo] *= (.76 + .15 * a)[:, None]
        q["rug"][corpo] = np.clip(q["rug"][corpo] - .05 * a, .36 if F.leve else .26, .62)
        q["h"][corpo] = h[corpo] * (1.7 if not F.leve else 1.9)
    if F.leve and fio.any():
        q["cor"][fio] = np.maximum(q["cor"][fio], lin("#C6C8CA"))
        q["rug"][fio] = .18
    del marca


def camurca(F, p):
    """O lado da carne: fosco, macio, com a beirada escurecida pela mão."""
    b = lin(p["camurca"])
    m1, m2, m3 = ruido(F.P, 60, 85, 3), ruido(F.P, 14, 86, 3, texel=F.passo), ruido(F.P, 3, 87, 2, texel=F.passo)
    tom = np.clip(F.cv[:, 1] / b[1], .3, 1.25)
    cor = b * (.45 + .55 * tom)[:, None] * (1 + .12 * m2 + .07 * m3)[:, None]
    esc = np.clip(.5 * (1 - F.longe) + .4 * np.clip(-F.curva * 3, 0, 1) + .30 * np.clip(m1, 0, 1), 0, 1)
    cor = mix(cor, lin("#6E5436"), .62 * esc)
    cor = mix(cor, lin("#C3A67C"), .45 * liso(.2, .8, F.curva * 3 + .3 * m2))
    return saida(cor, .86 + .04 * m2, .16 * m3 + .3 * m2)


def terra_no_calcado(F, q, z_sola, forca=1.):
    """Pó no peito do pé e terra seca na sola e na costura dela."""
    m = ruido(F.P, 26, 91, 3, texel=F.passo)
    k = np.clip(liso(z_sola + 26, z_sola - 4, F.z + 9 * m) * .62 + .14 * liso(.3, .9, F.N[:, 2]) * liso(-.2, .8, m), 0, 1) * forca
    q["cor"] = mix(q["cor"], lin("#86704F"), k * .55)
    q["rug"] = q["rug"] + (.92 - q["rug"]) * k
    # a costura da sola: sulco escuro
    s = g_(F.z, z_sola, 1.8 if not F.leve else 4) * (np.abs(F.N[:, 2]) < .8)
    q["cor"] = q["cor"] * (1 - .55 * s)[:, None]
    q["h"] = q["h"] - 1.1 * s
    return q


# ==========================================================================
# Pele
# ==========================================================================
def pele_base(F, base, queimado, k, seme=101):
    """Pele curtida: k = quanto o sol pegou. Mancha de sangue, amarelado e poro; nunca um tom só."""
    base, queimado = np.asarray(base, float), np.asarray(queimado, float)
    n1, n2, n3 = ruido(F.P, 38, seme, 3, texel=F.passo), ruido(F.P, 11, seme + 1, 3, texel=F.passo), ruido(F.P, 3.2, seme + 2, 2, texel=F.passo)
    cor = mix(np.broadcast_to(base, (len(F), 3)), queimado, np.clip(k + .10 * n1, 0, 1))
    san = np.clip(.55 * n1 + .45 * n2, -1, 1)
    cor = cor * (1 + np.c_[.045 * san + .03 * n3, -.095 * san + .045 * n3, -.125 * san + .045 * n3])
    return saida(cor, .585 + .035 * n1 + .03 * n2, .035 * n3 + .05 * n2)


def pinta(q, cor, k):
    q["cor"] = mix(q["cor"], lin(cor) if isinstance(cor, str) else cor, np.clip(k, 0, 1))


def rosto(F, M, homem=False):
    """Zonas do rosto por marcos em mm na T-pose: M = dict(olho=(x, z), sobr=z, boca=(meia largura, z), nariz=z, y_nariz, frente=y,
    alto_labio=mm acima e abaixo). Bochecha e nariz queimados, testa amarelada, olheira fria, lábio com risco."""
    x, y, z = F.P.T
    ax = np.abs(x)
    fr = liso(M["frente"], M["frente"] - 25, y)
    xo, zo = M["olho"]
    lb, zb = M["boca"]
    q = pele_base(F, M["base"], M["queimado"], M.get("sol", .25))
    n = ruido(F.P, 9, 111, 2, texel=F.passo)
    # calor: nariz, bochecha, orelha; frio: olheira, em volta da boca
    na = g_(z, M["nariz"], 17) * liso(M["y_nariz"] + 24, M["y_nariz"] + 6, y) * liso(17, 7, ax)
    bo = g_(z, M["nariz"] - 6, 17) * g_(ax, xo + 12, 19) * fr
    ore = liso(M["x_orelha"], M["x_orelha"] + 7, ax)
    pinta(q, M["corado"], .62 * na + .52 * bo * (1 + .25 * n) + .55 * ore)
    pinta(q, M["testa"], .45 * liso(M["sobr"] + 6, M["sobr"] + 22, z) * fr)
    ol = g_(z, zo - 11, 6) * g_(ax, xo - 2, 13) * fr
    pinta(q, M["frio"], .34 * ol)
    # cavidade do olho, dobra da pálpebra, linha dos cílios (mais grossa em cima)
    cav = g_(z, zo + 4, 11) * g_(ax, xo - 2, 18) * fr
    q["cor"] = q["cor"] * (1 - .20 * cav)[:, None]
    q["cor"] = q["cor"] * (1 - .26 * g_(z, zo + M["palpebra"] + .02 * (ax - xo) ** 2 * -.35, 1.7) * liso(17, 11, np.abs(ax - xo)) * fr)[:, None]
    cil = g_(z, zo + M["cilio"] - .012 * (ax - xo) ** 2, 1.35) * liso(16.5, 13, np.abs(ax - xo)) * fr
    pinta(q, "#2A1A12", (.78 if not F.leve else .9) * cil)
    cb = g_(z, zo - M["cilio_b"] + .010 * (ax - xo) ** 2, 1.0) * liso(15, 11, np.abs(ax - xo)) * fr
    pinta(q, "#6E3E30", .42 * cb)
    # sulco da asa do nariz ao canto da boca
    zs = np.interp(ax, [16, 20, lb + 5], [M["nariz"] - 9, M["nariz"] - 17, zb + 1])
    su = np.exp(-((z - zs) / 2.6) ** 2) * liso(14, 18, ax) * liso(lb + 8, lb + 3, ax) * fr * (0 if homem else M.get("sulco", 1))
    q["cor"] = q["cor"] * (1 - .13 * su)[:, None]
    q["h"] = q["h"] - .35 * su
    # narina e sombra debaixo do nariz
    q["cor"] = q["cor"] * (1 - .30 * g_(z, M["nariz"] - 13.5, 3.2) * liso(16, 9, ax) * liso(M["y_nariz"] + 26, M["y_nariz"] + 12, y))[:, None]
    # lábios
    c, b = M["labio"]
    arco = c * (1 - (ax / lb) ** 2) * (1 - .22 * g_(ax, 0, 3.2)) + .3
    baixo = b * (1 - (ax / lb) ** 2.4) + .3
    lab = liso(1.0, -.6, np.maximum(z - zb - arco, zb - baixo - z)) * liso(lb + 1.5, lb - 3, ax) * fr
    risco = ruido(np.c_[x, z], 1.9, 121, 1, (1, 5))
    pinta(q, M["cor_labio"], .74 * lab)
    q["cor"] = q["cor"] * (1 + lab * (.10 * risco + .13 * g_(z, zb - b * .55, 2.0) * liso(14, 4, ax) - .10 * (z > zb)))[:, None]
    q["h"] = q["h"] + lab * .10 * risco
    q["rug"] = q["rug"] - .09 * lab
    fecha = g_(z, zb + .35 * np.cos(ax / lb * np.pi), .75 if not F.leve else 1.7) * liso(lb + 1.5, lb - 2, ax) * fr
    pinta(q, "#35170F", M.get("fecha", .80) * fecha)
    q["cor"] = q["cor"] * (1 - .13 * g_(z, zb - b - 4.2, 2.6) * liso(16, 5, ax) * fr)[:, None]
    # sardas e manchas de sol no nariz e na bochecha
    if not F.leve:
        d1, _, val = T.voronoi3(F.P.astype(np.float64), 6.5, 9)
        sar = liso(.24, .10, d1 / (.45 + .9 * val)) * (val > .45) * np.clip(bo + na + .15, 0, 1)
        pinta(q, "#7C4A33", .36 * sar)
        q["h"] += .10 * ruido(F.P, 2.2, 122, 1) * (bo + na + .4)
    q["rug"] = q["rug"] - .035 * (na + .5 * liso(M["sobr"], M["sobr"] + 18, z) * fr)
    ao = np.clip(.4 * F.perto + .6 * F.longe, 0, 1)
    pinta(q, np.asarray(M["base"]) * [.42, .30, .26], (1 - ao) ** 1.3 * .42)
    return q


def olho(F, centro, raio, iris="#5A4632", luz=(-.30, .34)):
    """Olho: branco sujo com veia no canto, íris com aro escuro e raios, sombra da pálpebra e ponto de luz pintado."""
    q3 = F.P - np.asarray(centro)
    a = np.degrees(np.arctan2(np.hypot(q3[:, 0], q3[:, 2]), -q3[:, 1]))
    th = np.arctan2(q3[:, 2], q3[:, 0])
    n = ruido(F.P, 3, 131, 2)
    br, ir = lin("#B4A999"), lin(iris) * (.80 if F.leve else 1.15) * [1.10, 1., .80]
    a = a * (.74 if F.leve else 1.)                           # na leve a íris tem 4 pontos: maior e mais escura, senão some
    cor = mix(np.broadcast_to(br, (len(F), 3)), lin("#A8705E"), .55 * liso(34, 62, a) + .10 * np.clip(n, 0, 1))
    raios = .5 + .5 * np.sin(th * 23 + 3 * np.sin(th * 5))
    dentro = ir * (1.55 - .55 * liso(10, 21, a) + .30 * raios * (a > 10))[:, None]
    dentro = mix(dentro, ir * .22, liso(18.5, 22.5, a))
    cor = mix(cor, dentro, liso(24.2, 22.4, a))
    cor = mix(cor, lin("#0E0A08"), liso(11.2, 9.4, a))
    cor = cor * (1 - .55 * liso(.10, .52, q3[:, 2] / raio))[:, None]            # sombra da pálpebra de cima
    px, pz = q3[:, 0] / raio - luz[0] * .72, q3[:, 2] / raio - luz[1] * .72
    cor = mix(cor, lin("#F2EEE4"), liso(.125, .055, np.hypot(px, pz) / (1.15 if F.leve else 1.)) * .92)
    return saida(cor, .38 if F.leve else .26, 0.)


def mao(F, J, Q, base, queimado, base_quei, homem=True, unha="#C79A84", sujo="#4A3325", pelo=("#4A2F20", .28)):
    """Mão e antebraço em T-pose (palma para baixo). J, Q = junta e ponta dos ossos em mm (lado esquerdo). Antebraço queimado até o
    punho da manga, nós vermelhos com vinco, tendão, unha, palma mais clara com linhas e encardido no vinco."""
    P = F.P * np.where(F.x[:, None] < 0, [-1, 1, 1], [1, 1, 1])
    dor = liso(-.15, .35, F.N[:, 2])                          # costas da mão = para cima
    pul = np.array(J["LeftHand"])
    q = pele_base(F, base, queimado, base_quei + .20 * liso(pul[0] - 130, pul[0] - 20, P[:, 0]) * (.35 + .65 * dor), 105)
    q["cor"] = q["cor"] * [.94, .965, .93]
    pinta(q, "#CDA084" if homem else "#D0A78A", .40 * (1 - dor) * liso(pul[0] - 25, pul[0] + 10, P[:, 0]))
    n = ruido(F.P, 7, 141, 2, texel=F.passo)
    k = 2. if F.leve else 1.
    for d in ("Index", "Middle", "Ring", "Pinky"):
        js = [np.array(J[f"LeftHand{d}{i}"]) for i in (1, 2, 3)]
        pt = np.array(Q[f"LeftHand{d}3"])
        # tendão do punho ao nó
        a, b = pul + (js[0] - pul) * .25, js[0]
        e = (b - a) / np.linalg.norm(b - a)
        t = (P - a) @ e / np.linalg.norm(b - a)
        la = np.linalg.norm(np.cross(P - a, e)[:, 2:], axis=1)
        te = np.exp(-(la / 2.6) ** 2) * liso(0, .3, t) * liso(1.05, .8, t) * dor
        q["h"] += .55 * te * k
        q["cor"] *= (1 + .05 * te)[:, None]
        for i, j in enumerate(js):
            ex = (js[i + 1] - j if i < 2 else pt - j)
            ex = ex / np.linalg.norm(ex)
            r = np.linalg.norm(P - j, axis=1)
            no = np.exp(-(r / (13. if i == 0 else 9.5)) ** 2)
            pinta(q, "#9A5743", (.36 if i == 0 else .30) * no * dor * (1 + .3 * n))
            if i:
                ao_l = (P - j) @ ex
                vin = sum(np.exp(-((ao_l - s_) / (.65 * k)) ** 2) for s_ in ((-3.2, 0, 3.2) if not F.leve else (0,))) * np.exp(-(r / 10) ** 2) * dor
                pinta(q, sujo, .36 * vin)
                q["h"] -= .32 * vin
        if any(f"LeftHand{d}" in o for o in F.__dict__.get("sem_unha", ())):
            continue
        _unha(F, q, P, js[2], pt, dor, unha, sujo, k)
    js, pt = np.array(J["LeftHandThumb3"]), np.array(Q["LeftHandThumb3"])
    pinta(q, "#9A5743", .26 * np.exp(-(np.linalg.norm(P - js, axis=1) / 11) ** 2) * dor)
    # palma: linhas e encardido
    c = np.array(J["LeftHandMiddle1"])
    pm = (1 - dor) * liso(pul[0], pul[0] + 15, P[:, 0]) * liso(c[0] + 8, c[0] - 8, P[:, 0])
    for s_, cv in ((-14, .010), (-34, .014)):
        d_ = P[:, 0] - c[0] - s_ + cv * (P[:, 1] - c[1]) ** 2 * .4
        li = np.exp(-(d_ / (1.1 * k)) ** 2) * pm
        pinta(q, "#7E4836", .45 * li)
        q["h"] -= .3 * li
    if homem and not F.leve:                                  # pelo do antebraço: risco fino, só na cor
        f = ruido(np.c_[P[:, 0] + .8 * P[:, 1], P[:, 1] * 1.0 - .25 * P[:, 0] + P[:, 2]], 2.0, 145, 1, (8, 1))
        pinta(q, pelo[0], pelo[1] * liso(.55, 1.15, f) * dor * liso(pul[0] - 5, pul[0] - 45, P[:, 0]))
    ao = np.clip(.45 * F.perto + .55 * F.longe, 0, 1)
    pinta(q, np.asarray(base) * [.42, .28, .24], (1 - ao) ** 1.2 * .45)
    q["rug"] = q["rug"] + .03 * (1 - dor)
    return q


def _unha(F, q, P, j3, pt, dor, cor, sujo, k):
    e = (pt - j3) / np.linalg.norm(pt - j3)
    c = j3 + e * (np.linalg.norm(pt - j3) - 7.5)
    a = (P - c) @ e
    l_ = np.cross(P - c, e)[:, 2]
    d = np.maximum(np.abs(a) / 6.2, np.abs(l_) / 5.0)
    d = np.where((np.abs(a) / 6.2) ** 2 + (np.abs(l_) / 5.0) ** 2 < 2.2, (np.abs(a / 6.2) ** 3 + np.abs(l_ / 5.0) ** 3) ** (1 / 3), d)
    un = liso(1.0, .86, d) * (dor > .35)
    aro = np.exp(-((d - 1.04) / (.13 * k)) ** 2) * (dor > .3)
    pinta(q, cor, .62 * un)
    pinta(q, "#D9BFA8", .55 * un * liso(4.2, 5.4, a))
    pinta(q, sujo, .42 * aro)
    q["h"] += .28 * un - .25 * aro
    q["rug"] = q["rug"] - .16 * un


def sobrancelha(F, p):
    """Pelo a pelo, deitado para fora; a beirada clareia para a pele, sem recorte duro."""
    q = cabelo(F, p, .4)
    q["cor"] = q["cor"] * .92
    return q



# ==========================================================================
# Oficina: couro grosso de avental, queimadura e ferro de forja
# ==========================================================================
def risco_de_dobra(F, zona, larg=1.4, comp=210., alto=21., seme=151, eixo="z"):
    """Vincos compridos e quase deitados, só onde a peça dobra (`zona` 0..1). Devolve (fundo, crista ao lado), 0..1."""
    X = np.c_[F.x + 14 * ruido(F.P, 60, seme + 1, 2), F.z] if eixo == "z" else np.c_[F.z + 14 * ruido(F.P, 60, seme + 1, 2), F.x]
    r = ruido(X, alto, seme, 2, (comp / alto, 1), F.passo)
    g = 1 / alto * 1.9                                        # inclinação típica do ruído por mm
    forca = liso(.15, .75, zona + .45 * ruido(F.P, 48, seme + 2, 2)) * np.clip(zona * 1.6, 0, 1)
    w = larg * (2.6 if F.leve else 1.)
    return (np.exp(-(r / (g * w)) ** 2) * forca).astype(np.float32), (np.exp(-((r - g * 2.4 * w) / (g * 1.7 * w)) ** 2) * forca).astype(np.float32)


def couro_grosso(F, p, f, lustro, seco, zona_dobra, rug=.62, rug_lustro=.40):
    """Couro de oficina: poro largo, dobra que marca, e três estados que seguem o uso. `lustro`: onde corpo e mão roçam (liso, quente);
    `seco`: onde o fogo e o chão ressecam (fosco, acinzentado, craquelado). Máscaras 0..1; f = dobra da malha."""
    b, cr, va = lin(p["base"]) * [.93, 1., 1.05], lin(p["crista"]) * [.92, 1., 1.06], lin(p["vale"])      # a luz quente e o rebate avermelham: sai um pouco mais pardo
    m1, m2, m3 = ruido(F.P, 170, 161, 2), ruido(F.P, 42, 162, 3, texel=F.passo), ruido(F.P, 9, 163, 2, texel=F.passo)
    ft = 0. if F.leve else foto(F, "fabric_leather_02", 300)
    lustro, seco = np.clip(lustro, 0, 1), np.clip(seco, 0, 1)
    cor = mix(np.broadcast_to(b, (len(F), 3)), va, np.clip(-f, 0, 1) * (.72 if F.leve else .60))
    cor = mix(cor, cr, np.clip(f, 0, 1) * .42)
    cor = cor * (1 + .055 * m1 + .045 * m2 + (0 if F.leve else .035 * m3 + .04 * ft))[:, None]
    # roçado: a cera sobe, o poro fecha; a crista do poro fica clara, o fundo guarda a sujeira
    cor = mix(cor, cr * [.94, .92, .90], .55 * lustro * (.80 + .20 * m2))
    cor = cor * (1 - .16 * np.exp(-((lustro - .30) / .16) ** 2))[:, None]     # em volta do gasto, a gordura escurece
    # seco: perde o vermelho e clareia um pouco
    cz = cor.mean(1, keepdims=True) * lin("#84705C") / lin("#84705C").mean()
    cor = mix(cor, cz * 1.10, .55 * seco)
    ru = rug + .05 * m2 + .02 * m3
    ru = ru * (1 - lustro) + (rug_lustro + .035 * m2 + .03 * m3) * lustro
    ru = ru * (1 - seco) + (.88 + .03 * m2) * seco
    h = .30 * m2 + (0. if F.leve else (.13 * m3 + .10 * ft) * (1 - .6 * lustro))
    fu, ao_lado = risco_de_dobra(F, zona_dobra)
    cor = mix(cor, va * .72, .72 * fu)
    cor = mix(cor, cr * 1.08, .30 * ao_lado)
    ru, h = ru + .10 * fu - .08 * ao_lado, h - .70 * fu + .30 * ao_lado
    if not F.leve:
        # poro largo de couro de boi (3 a 5 mm) e craquelado do trecho seco
        d1, d2, _ = T.voronoi3(F.P.astype(np.float64), 4.2, 164)
        po = liso(.16, .02, d2 - d1)
        cor = cor * (1 - (.10 - .05 * lustro) * po)[:, None]
        h = h - .16 * po * (1 - .5 * lustro)
        Q = (F.P + 3.5 * np.c_[m2, m3, m2]).astype(np.float64)
        e1, e2, _ = T.voronoi3(Q, 13., 165)
        for s_, i_ in ((.6, 166), (-.9, 167)):               # arranhão de ferramenta: fino, claro, para todo lado
            a = ruido(np.c_[F.x + s_ * F.z, F.z - s_ * F.x], 3.2, i_, 1, (1, 22)) * liso(-.2, .6, m2 * s_)
            a = liso(.92, 1.2, a) * (1 - seco)
            cor, h = mix(cor, cr * 1.05, .34 * a), h - .22 * a
        ra = liso(.085, .015, e2 - e1) * liso(.35, .9, seco + .35 * m2)
        cor = mix(cor, va * .55, .62 * ra)
        h, ru = h - .55 * ra, ru + .05 * ra
    ao = .35 * F.perto + .65 * F.longe
    cor = mix(cor, va * .60, np.clip(1 - ao, 0, 1) ** 1.2 * .60)
    return saida(cor, np.clip(ru, .34, .95), h)


def chamusco(F, q, k, p):
    """Fogo que lambeu o couro: do pardo ao preto conforme k (0..1), fosco e encolhido."""
    k = np.clip(k, 0, 1)
    q["cor"] = mix(q["cor"], lin(p["chamuscado"]), .80 * liso(.08, .50, k))
    q["cor"] = mix(q["cor"], lin(p["queimado"]) * .62, .88 * liso(.52, .92, k))
    q["rug"] = q["rug"] + (.90 - q["rug"]) * liso(.1, .6, k)
    q["h"] = q["h"] - .5 * liso(.45, .95, k) + (0 if F.leve else .35 * ruido(F.P, 6, 171, 2, texel=F.passo) * liso(.4, .9, k))
    return q


def fagulhas(F, q, pontos, p):
    """Queimaduras de fagulha: (x, z, raio em mm, força). Furo preto raso, borda levantada, aro pardo; as grandes escorrem 2 a 3 raios."""
    from scipy.spatial import cKDTree
    pontos = np.asarray(pontos, float)
    k0, aro, halo = (np.zeros(len(F), np.float32) for _ in range(3))
    X = np.c_[F.x, F.z] + (0 if F.leve else 1.) * np.c_[ruido(F.P, 5, 172, 3), ruido(F.P, 5, 173, 3)]
    A = cKDTree(X)
    for x, z, r, a in pontos:
        i = np.asarray(A.query_ball_point((x, z), r * 3.4 + 2), int)
        if not len(i):
            continue
        dx, dz = X[i, 0] - x, X[i, 1] - z
        dz = np.where(dz < 0, dz * (.62 if r > 3 else .85), dz)       # cai enquanto queima
        d = np.hypot(dx, dz) / r
        m = 1 if not F.leve else .9
        k0[i] = np.maximum(k0[i], a * m * liso(1.05, .72, d))
        aro[i] = np.maximum(aro[i], a * np.exp(-((d - 1.22) / .24) ** 2))
        halo[i] = np.maximum(halo[i], a * liso(2.9, 1.0, d))
    q["cor"] = mix(q["cor"], lin(p["chamuscado"]), .50 * halo)
    q["cor"] = mix(q["cor"], lin("#7E5C40"), .30 * aro * (1 - k0))
    q["cor"] = mix(q["cor"], lin(p["queimado"]) * .38, .95 * k0)
    q["rug"] = q["rug"] + (.90 - q["rug"]) * np.clip(k0 + .6 * halo, 0, 1)
    q["h"] = q["h"] + .40 * aro - .85 * k0
    return q


def ferro_de_forja(F, q, corpo, claro, rug=(.40, .60)):
    """Tira o cromo: fora de `claro` (0..1, o que o uso poliu) o ferro fica preto de forja, com o alto da batida raspado e carepa no
    fundo. Segue sendo metal: o escuro vem da cor do reflexo, não de tirar o brilho. `corpo`: máscara dos pontos de ferro."""
    m = np.asarray(corpo, bool)
    cl = np.clip(claro, 0, 1)
    h = q["h"]
    a = np.clip((h - np.median(h[m])) / max(float(np.std(h[m])), 1e-3), -2, 2)
    n1, n2 = ruido(F.P, 24, 181, 3, texel=F.passo), ruido(F.P, 5, 182, 2, texel=F.passo)
    t = np.clip(.42 + .24 * a + .20 * n1 + .08 * n2, 0, 1)
    esc = mix(np.broadcast_to(lin("#2F2E30"), (len(F), 3)), lin("#67686C"), t)
    pl = liso(.25, .55, n1 - .22 * a) * (1 - .4 * F.leve)      # carepa: placa azulada, fosca
    esc = mix(esc, lin("#33343A"), .55 * pl)
    ru = np.clip(rug[1] - (rug[1] - rug[0]) * t + .06 * pl, .30, .72)
    q["cor"] = np.where(m[:, None], mix(esc, q["cor"], cl), q["cor"])
    q["rug"] = np.where(m, ru * (1 - cl) + q["rug"] * cl, q["rug"])
    q["h"] = np.where(m, h * (1.5 - .5 * cl) + .05 * pl * (1 - cl), h)
    return q


# ==========================================================================
# Forno: burel, farinha e marca de queimadura
# ==========================================================================
def burel(F, base, vale, crista, f=None, rug=.96):
    """Burel: lã batida no pisão. A trama some sob o pelo; o que se lê é o feltro, a bolinha de uso e a prega gorda, de crista
    desbotada e fundo escuro."""
    f = dobra(F, *F.cores) if f is None else f
    q = pano(F, base, vale, crista, 2.0, "tafeta", rug, .030, .06, .045, "caban", 274, f, dob=1.)
    cr = np.clip(f + .25 * np.clip(F.curva * 3, -1, 1), 0, 1)
    q["cor"] = mix(q["cor"], crista * 1.10, .42 * cr ** 1.3)
    n1 = ruido(F.P, 90, 301, 3)
    cz = q["cor"].mean(1, keepdims=True)
    q["cor"] = q["cor"] + (cz * lin("#A98A58") / lin("#A98A58").mean() - q["cor"]) * (.30 * np.clip(n1, 0, 1))[:, None]      # lã crua misturada: ora mais parda
    if F.leve:
        return q
    p1, p2 = ruido(F.P, 5.5, 302, 2, texel=F.passo), ruido(F.P, 2.2, 303, 1)
    q["cor"] = q["cor"] * (1 + .055 * p1 + .05 * p2)[:, None]
    d1, _, val = T.voronoi3(F.P.astype(np.float64), 9., 304)      # bolinha de uso
    bo = liso(.20, .08, d1) * (val > .55)
    q["cor"] = mix(q["cor"], crista * 1.02, .16 * bo)
    q["h"] = q["h"] + .22 * p1 + .10 * p2 + .45 * bo
    return q


def farinha(F, q, k, cor="#F0E8D6", X=None):
    """Pó de farinha: assenta no alto do fio e na ruga da pele, em grão, com beira que se desfaz. k = quanto há (0..1), não a mancha."""
    X = F.P if X is None else X
    a, b = ruido(X, 34, 311, 4, texel=F.passo), ruido(X, 4.5, 312, 2, texel=F.passo)
    m = np.clip(k * 1.25 + (.42 * a + (0 if F.leve else .28 * b)) * liso(0, .25, k) - .16, 0, 1) * np.clip(k * 3, 0, 1)
    q["cor"] = mix(q["cor"], lin(cor), .86 * m)
    q["rug"] = q["rug"] + (.97 - q["rug"]) * np.clip(1.3 * m, 0, 1)
    if not F.leve:
        q["h"] = q["h"] + .10 * m * b
    return q


def penteado(F, p, polo, centro, larg=2.0, claro=1., cinza=0.):
    """Cabelo puxado da testa para o nó da nuca: o fio segue os meridianos que vão de um polo ao outro (`polo` = o nó, `centro` = meio
    da cabeça, mm), e não a UV da malha. Usa só a posição: a costura das placas não aparece."""
    b, pt, rz = lin(p["base"]), lin(p["ponta"]), lin(p["raiz"])
    ax = np.asarray(polo, float) - np.asarray(centro, float)
    ax = ax / np.linalg.norm(ax)
    e1 = np.array([1., 0, 0])
    e2 = np.cross(ax, e1)
    d = F.P - np.asarray(centro)
    ps = np.arctan2(d @ e1, d @ e2) * 80
    t = d @ ax
    k = 3.6 if F.leve else 1.                                  # a 512 o ponto tem ~5 mm: mecha, não fio
    ps = ps + 1.5 * ruido(np.c_[ps, t], 40, 321, 1, (1, 2))
    X = np.c_[ps, t]
    f1, f2, f3 = ruido(X, larg * k, 322, 1, (1, 45)), ruido(X, 2.6 * larg * k, 323, 1, (1, 30)), ruido(X, 13, 324, 2, (1, 9))
    f = 1.1 * f1 + .55 * f2 + .15 * f3 + .05 if F.leve else .42 * f1 + .42 * f2 + .42 * f3
    cor = mix(np.broadcast_to(rz, (len(F), 3)), b, liso(-.55 if F.leve else -.85, .10, f))
    cor = mix(cor, pt, liso(.25, 1.0, f) * (.95 if F.leve else .50) * claro)
    if cinza:
        cor = mix(cor, pt * 1.5, cinza * liso(.62, .95, ruido(X, 1.7 * k, 325, 1, (1, 60))))
    ao = .45 * F.perto + .55 * F.longe
    cor = mix(cor, rz * .5, np.clip(1 - ao, 0, 1) ** 1.2 * .65)
    return saida(cor, np.clip((.80 if F.leve else .68) - .10 * liso(.1, .9, f), .5, .85), .40 * f1 + .75 * f2 + .9 * f3)


def marca_de_forno(F, q, marcas, lado=1):
    """Queimadura velha de borda de forno: risco fino atravessado no antebraço, rosa pardo com a beira escura. marcas: (x, y, meio
    comprimento, meia largura, giro, força) em mm, T-pose."""
    x = np.abs(F.x)
    for x0, y0, L, w, g, a in marcas:
        c, s_ = np.cos(g), np.sin(g)
        u, v = (F.y - y0) * c + (x - x0) * s_, -(F.y - y0) * s_ + (x - x0) * c
        v = v - .010 * u * u + .5 * ruido(F.P, 7, 331, 2)
        w = w * (1 - .55 * np.clip(np.abs(u) / L, 0, 1) ** 2)
        k = liso(L * 1.1, L * .75, np.abs(u)) * (F.x * lado > 0) * (F.N[:, 2] > -.1) * a
        if F.leve:
            pinta(q, "#A5644E", .30 * k * np.exp(-(v / 4.5) ** 2))
            continue
        pinta(q, "#94523F", .60 * k * np.exp(-((v - .8 * w) / .8) ** 2))      # uma beira só: risco, não contorno
        pinta(q, "#B5705A", .55 * k * np.exp(-((v + .1 * w) / (.8 * w)) ** 2))
        q["h"] = q["h"] + .18 * k * np.exp(-(v / w) ** 2)
        q["rug"] = q["rug"] - .10 * k * np.exp(-(v / w) ** 2)
    return q


# ==========================================================================
# Lavoura e eira: lã rala, lã encaroçada, palha presa, remendo de ponto grosso, pele velha e barba por fazer
# ==========================================================================
def la_rala(F, base, vale, crista, f=None, rug=.95):
    """Sarja barata, já fina de uso: ao contrário do burel, o fio é que manda. Meada que varia de tom em faixa ao longo da trama, e
    lugar ralo onde a urdidura mais clara aparece."""
    f = dobra(F, *F.cores) if f is None else f
    q = pano(F, base, vale, crista, 1.9, "sarja", rug, .115, .26, .05, "caban", 274, f, dob=1.)
    fx = ruido(np.c_[F.u, F.v], 13, 341, 2, (12, 1), F.passo)            # meada
    ra = liso(.05, .75, ruido(F.P, 70, 342, 3, texel=F.passo) + .30 * np.clip(f, -1, 1))
    q["cor"] = q["cor"] * (1 + .055 * fx)[:, None]
    cz = q["cor"].mean(1, keepdims=True) * lin("#A08C70") / lin("#A08C70").mean()
    q["cor"] = mix(q["cor"], cz * 1.06, .42 * ra)
    if not F.leve:
        fio = ruido(np.c_[F.u, F.v], 2.0, 343, 1, (1, 11))
        q["cor"] = mix(q["cor"], crista * 1.15, .30 * ra * liso(.45, 1.1, fio))
        q["h"] = q["h"] + .16 * ra * fio
    return q


def encarocada(F, q, cor, k=1., cel=7.5, seme=351):
    """Caroço de lã velha: bolinhas de feltro presas na trama, mais juntas onde roça, com a sombra delas."""
    if F.leve:
        a = ruido(F.P, 17, seme, 2)
        q["cor"] = q["cor"] * (1 + .13 * k * a)[:, None] if np.isscalar(k) else q["cor"] * (1 + .13 * (k * a))[:, None]
        return q
    for c_, s, lim in ((cel, 0, .38), (cel * .55, 1, .52)):
        d, _, val = T.voronoi3(F.P.astype(np.float64), c_, seme + s)
        r = (.17 + .15 * val) * np.clip(.4 + .6 * k, 0, 1)
        bo, aro = liso(r, r * .45, d) * (val > lim), np.exp(-((d - r * 1.12) / .055) ** 2) * (val > lim)
        q["cor"] = mix(q["cor"], cor, .46 * bo)
        q["cor"] = q["cor"] * (1 - .20 * aro)[:, None]
        q["h"] = q["h"] + .75 * (c_ / cel) * bo
    return q


def palhinhas(F, q, X, k, cor="#C9AC6A", cel=21., comp=12., larg=.85, seme=361):
    """Palha curta agarrada no pano. X = coordenada plana (mm); k = quantas (0..1). Só na cheia: na leve viraria ponto claro."""
    if F.leve:
        return q
    i, j = np.floor(X[:, 0] / cel), np.floor(X[:, 1] / cel)
    m, tom = np.zeros(len(F), np.float32), np.zeros(len(F), np.float32)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            a, b = i + di, j + dj
            h = [_h(a, b, seme + s) for s in range(5)]
            g = h[2] * np.pi
            u, v = X[:, 0] - (a + h[0]) * cel, X[:, 1] - (b + h[1]) * cel
            s, t = u * np.cos(g) + v * np.sin(g), -u * np.sin(g) + v * np.cos(g)
            t = t - .012 * s * s
            c = comp * (.45 + .55 * h[4])
            p = liso(larg, larg * .4, np.abs(t)) * liso(c * .5 + .8, c * .5 - .8, np.abs(s)) * (h[3] < k)
            tom = np.where(p > m, .75 + .5 * h[4], tom)
            m = np.maximum(m, p)
    q["cor"] = mix(q["cor"], lin(cor) * tom[:, None], .88 * m)
    q["rug"] = q["rug"] + (.70 - q["rug"]) * m
    q["h"] = q["h"] + .6 * m
    return q


def ponto_grosso(F, q, s, t, L, A, linha="#CFC4A8", passo=10., braco=5., zona=1., pano_=1., dobra_=4.):
    """Remendo costurado por cima, a chuleio grosso. s, t = coordenada no pano (mm) com o meio em 0; L x A = tamanho.
    `pano_` = cor do pano novo (fator por canal)."""
    k = 2.1 if F.leve else 1.
    tor = 1.4 * np.sin(s * .05 + 1) + 1.1 * np.sin(t * .07)
    ds, dt = L / 2 - np.abs(s + tor), A / 2 - np.abs(t + tor)
    d = np.minimum(ds, dt)
    z = np.asarray(zona, float) * liso(-braco * 2 * k, -braco * k, d)
    den = liso(-.5 * k, .5 * k, d) * z
    q["cor"] = mix(q["cor"], q["cor"] * np.asarray(pano_), den)
    q["cor"] = q["cor"] * (1 - z * (.42 * g_(d, -.6 * k, 1.5 * k) + .16 * g_(d, dobra_ * k, 1.2 * k)))[:, None]
    q["h"] = q["h"] + z * (1.1 * liso(-.4, 1.6 * k, d) + .4 * g_(d, dobra_ * .5 * k, dobra_ * .4 * k))
    w = np.where(ds < dt, t, s)
    w = w + .30 * d                                           # chuleio: ponto deitado
    p = passo * k
    fio = liso(1.15 * k, .55 * k, np.abs((w / p) % 1 - .5) * p) * liso(braco * k, braco * k - 1.2, np.abs(d)) * z
    q["cor"] = mix(q["cor"], lin(linha), (.90 if not F.leve else .62) * fio)
    q["h"] = q["h"] + .8 * fio
    return q


def barba_rala(F, q, k, cor="#D2CCC1", sombra="#8F7468", cel=1.75, forca=.55, seme=371):
    """Barba por fazer: ponta de pelo, uma a uma, só na cor. A pele escurece um nada por baixo; sem relevo, para não ler cicatriz."""
    pinta(q, sombra, .26 * k)
    if F.leve:
        pinta(q, cor, .13 * k)
        q["rug"] = q["rug"] + .05 * k
        return q
    P = F.P * [1, 1, .62]                                     # o pelo deita para baixo
    d, _, val = T.voronoi3(P.astype(np.float64), cel, seme)
    fio = liso(.44, .16, d) * (val > .22) * k
    pinta(q, cor, forca * fio * (.6 + .4 * val))
    pinta(q, cor, .12 * k)
    q["rug"] = q["rug"] + .06 * k
    return q


def manchas_de_idade(F, q, k, cor="#8E6248", cel=15., seme=381):
    """Lentigo: mancha chata, castanha, de beira solta, poucas e de tamanho desigual. Nunca clara, nunca em relevo."""
    P = F.P + 1.3 * np.c_[ruido(F.P, 5, seme, 2), ruido(F.P, 5, seme + 1, 2), ruido(F.P, 5, seme + 2, 2)]
    d, _, val = T.voronoi3(P.astype(np.float64), cel * (1.5 if F.leve else 1), seme + 3)
    r = .10 + .24 * np.clip((val - .5) * 2, 0, 1)
    m = liso(r * 1.25, r * .55, d) * (val > .5)
    pinta(q, cor, (.42 if not F.leve else .30) * m * k * (.6 + .4 * val))
    return q


def boca_entreaberta(F, q, M, cor="#8C5548", fundo=5.):
    """O vão dos lábios é malha virada para dentro: sem luz, fica um risco preto. Recebe carne clara e perde a sombra pintada."""
    lb, zb = M["boca"]
    ax = np.abs(F.x)
    k = liso(lb + 3, lb - 1, ax) * liso(7, 3.5, np.abs(F.z - zb)) * liso(M["frente"] + 25, M["frente"] - 5, F.y)
    pra_dentro = np.clip(liso(.15, -.25, -F.N[:, 1]) + liso(.80, .95, np.abs(F.N[:, 2])), 0, 1)
    pinta(q, cor, .85 * k * pra_dentro)
    del fundo
    return q
