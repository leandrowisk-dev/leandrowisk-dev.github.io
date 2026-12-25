"""Níveis 1 a 6 da segunda família na versão leve: a mesma malha, o mesmo UV e o mesmo relevo; só mudam a cor e o brilho/metal.

    python3 niveis_b.py --campos <pasta> --receitas <pasta> [--encaixes arma,...] [--niveis 1,2,...]

Grava `glb_leve/niveis/<peça>_t<nível>b_cor.jpg` (sRGB) e `_orm.jpg` (dado: verde rugosidade, azul metal, vermelho oclusão) e, do Cilício,
`peito_b_luz.jpg`, em cinza, que serve ao 5 e ao 6. As cores e as medidas são as de design-familia-2.json, `pintura_dos_niveis`.
O nível 1 é a própria textura do .glb. Os outros pintam-se por cima dos campos por texel que a cheia guardou (`--campos`) e passam para o
UV da leve pela mesma assadura (`--receitas`, de leve_b.py): se uma peça mudar, é preciso gerar outra vez as duas pastas.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import pickle

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

import glb_b as G
import leve as L
import leve_malha as M
import leve_textura as X
import pintura_b as PB
import texturas as T

AQUI = pathlib.Path(__file__).resolve().parent
sd, lin_hex, ruido = T.suave_degrau, T.lin_hex, T.ruido3
PN = json.loads((AQUI / "design-familia-2.json").read_text(encoding="utf-8"))["pintura_dos_niveis"]
FILETE = 6.0                                                                 # na leve nenhum filete fica abaixo disto
um = lambda n: np.ones(n, np.float32)                                        # noqa: E731


class Tela:
    """A peça por texel: campos do nível 1 e a pintura do nível novo por cima."""

    def __init__(s, campos, nome):
        z = np.load(pathlib.Path(campos) / f"{nome}.npz")
        s.mask, s.sup, s.nome = z["mask"], z["sup"], z["g_nome"]
        s.pos, s.nrm, s.ao = z["g_pos"], z["g_nrm"], z["g_ao"]
        s.g = {k[2:]: z[k] for k in z.files if k.startswith("g_")}
        s.um = {k[2:]: z[k] for k in z.files if k.startswith("r_")}
        s.masc = z["mascaras"][s.mask].astype(np.float32) / 255
        s.n = len(s.pos)
        s.m1, s.m2, s.m3 = ruido(s.pos, .045, 1201, 3), ruido(s.pos, .011, 1202, 3), ruido(s.pos, .0024, 1203, 2)
        h = np.zeros(s.n, np.float32)
        for k in np.unique(s.sup):
            q = s.sup == k
            a, b = np.percentile(s.um["h"][q], [4, 96])
            h[q] = np.clip((s.um["h"][q] - a) / max(b - a, 1e-6), 0, 1)
        s.alto = h                                                           # 0 no fundo da trama ou do tufo, 1 no alto do fio
        s.fresta = np.clip(.8 * s.g["cav"] + .9 * sd(.80, .30, s.ao) + .5 * np.exp(-(s.g["junta"] / .0016) ** 1.3), 0, 1)
        s.cor, s.rug, s.met = np.zeros((s.n, 3), np.float32), um(s.n), np.zeros(s.n, np.float32)

    def por(s, k, hexa, rug, met=0.0, vale=None, forte=.45, quina=None, quina_mm=2.0):
        """Tinta `hexa` onde `k` (0 a 1): o relevo de baixo continua a ler-se no claro-escuro. `vale`: a cor do fundo dos fios."""
        k = np.clip(np.broadcast_to(np.asarray(k, np.float32), s.n), 0, 1)
        t = .92 + forte * (s.alto - .55) + .16 * (s.m1 - .5) + .12 * (s.m2 - .5)
        c = lin_hex(hexa)[None] * np.clip(t, .2, 1.6)[:, None]
        funda = np.clip(.80 * sd(.45, .10, s.alto) + .8 * s.fresta, 0, 1)
        c = PB._mix(c, lin_hex(vale or hexa)[None] * (np.full((s.n, 1), 1.0 if vale else .35, np.float32)), funda * (.85 if vale else .6))
        if quina:
            c = PB._mix(c, lin_hex(quina)[None] * um((s.n, 1)), .85 * np.exp(-(s.g["viva"] * 1000 / quina_mm) ** 1.6))
        s.cor = PB._mix(s.cor, c, k)
        s.rug = s.rug * (1 - k) + k * np.clip(rug + .10 * (.5 - s.alto) + .06 * (s.m2 - .5), .08, 1)
        s.met = s.met * (1 - k) + k * met

    def fim(s):
        s.cor = np.clip(s.cor * (.38 + .62 * s.ao)[:, None], 0, 1)
        return s

    def e(s, *nomes):
        return np.isin(s.nome, nomes)

    def imagem(s, v):
        im = np.zeros(s.mask.shape + v.shape[1:], np.float32)
        im[s.mask] = v
        return T.dilatar(im if im.ndim == 3 else im[..., None].repeat(3, 2), s.mask, 8)


# ==========================================================================
# Desenhos: todos em mm, u ao comprido da faixa e v de través
# ==========================================================================
def faixa(v, a, b, macio=.5):
    return sd(a - macio, a + macio, v) * sd(b + macio, b - macio, v)


def _seg(x, y, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    k = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
    return np.hypot(x - ax - k * dx, y - ay - k * dy)


def escrita(u, v, volta, semente=7, alt=22.0, traco=5.0):
    """Linha de pena: hastes de 5 em grupos de 3 a 7, com pé quebrado. Lê-se como escrita e não é letra nenhuma. `v` de 0 (baixo) a `alt`.
    Devolve a distância ao traço mais perto, em mm, já descontada a meia largura."""
    passo = 9.6
    n = max(int(volta / passo), 8)
    passo = volta / n
    r = np.random.default_rng(semente)
    vivo, i = np.zeros(n, bool), 1
    while i < n - 2:
        q = r.integers(3, 8)
        vivo[i:min(i + q, n - 1)] = True
        i += q + 1
    tipo = r.choice(5, n, p=[.46, .17, .14, .13, .10])                       # haste curta, sobe, desce, tombada, em arco
    tomba, pe = r.uniform(-.8, .8, n), r.uniform(1.6, 3.4, n)
    u = np.mod(u, volta)
    c = np.floor(u / passo).astype(int)
    d = np.full(len(u), 99.0, np.float32)
    lo, hi, h = alt * .20, alt * .74, traco / 2
    for k in (-1, 0, 1):
        i = np.mod(c + k, n)
        x = u - (c + k + .5) * passo
        t, w = tipo[i], tomba[i]
        baixo = np.where(t == 2, h, lo + h)
        cima = np.where(t == 1, alt - h, hi - h)
        ax = np.where(t == 3, -2.6, w * .5)
        bx = np.where(t == 3, 2.6, -w * .5)
        q = _seg(x, v, ax, baixo, bx, cima)
        q = np.minimum(q, _seg(x, v, bx, cima, bx - pe[i], cima - 1.8) + .9)                     # bico em cima e pé em baixo: fina a ligar
        q = np.minimum(q, _seg(x, v, ax, baixo, ax + pe[i], baixo + 1.8) + .9)
        q = np.where(t == 4, np.minimum(q, _seg(x, v, bx, cima, bx + 4.6, cima - 3.6) + .3), q)
        d = np.minimum(d, np.where(vivo[i], q, 99))
    return d - h


def trepadeira(u, v, alt, volta=None, semente=3, ramo=8.0, passo=27.0):
    """Ramo de 8 que ondula e folhas de 14 a 20, à esquerda e à direita: 1 no desenho. `v` de 0 a `alt`."""
    r = np.random.default_rng(semente)
    n = 400 if volta is None else max(int(round(volta / passo / 4)), 1) * 4
    passo = passo if volta is None else volta / n
    lam = passo * 4
    onda = lambda x: alt / 2 + max(alt / 2 - 13, 3) * np.sin(2 * np.pi * x / lam)              # noqa: E731
    incl = 2 * np.pi / lam * max(alt / 2 - 13, 3) * np.cos(2 * np.pi * u / lam)
    d = np.abs(v - onda(u)) / np.sqrt(1 + incl ** 2) - ramo / 2 * (.80 + .2 * np.sin(u / 7))
    comp, giro = r.uniform(17, 22, n + 2), r.uniform(-.25, .25, n + 2)
    c = np.floor(u / passo).astype(int)
    for k in (-1, 0, 1):
        for lado in (-1, 1):
            i = np.mod(c + k, n)
            x0 = (c + k + .5 + .22 * lado) * passo
            y0 = onda(x0) + lado * ramo * .4
            ang = lado * (.95 + giro[i])
            x, y = u - x0, v - y0
            a, b = x * np.cos(ang) + y * np.sin(ang), -x * np.sin(ang) + y * np.cos(ang)
            s = np.clip(a / comp[i], 0, 1)
            folha = np.abs(b) - (comp[i] * .40 * np.sin(np.pi * s ** .8) ** .9)
            folha = np.where((a > 0) & (a < comp[i]), folha, 9)
            folha = np.maximum(folha, 1.1 - np.abs(b) * np.where(a > comp[i] * .35, 1, 9))                # nervura
            d = np.minimum(d, folha)
    return sd(.7, -.7, d) * faixa(v, 0, alt)


def comprimento(a, r):
    """Arco (mm) em função do ângulo, pela distância média ao eixo: u(ângulo) e a volta inteira."""
    g = np.linspace(-np.pi, np.pi, 181)
    c = (g[1:] + g[:-1]) / 2
    q = np.digitize(a, g) - 1
    m = np.array([np.median(r[q == i]) if (q == i).any() else np.nan for i in range(180)])
    ok = np.isfinite(m)
    m = ndi.gaussian_filter1d(np.interp(c, c[ok], m[ok], period=2 * np.pi), 4, mode="wrap")
    s = np.r_[0, np.cumsum(m * np.diff(g))] * 1000
    return np.interp(a, g, s), s[-1]


# ==========================================================================
# As peças
# ==========================================================================
def _zona(n, k):
    return PN["por_nivel"][str(n)][k]


def _escreve(t, n, onde, d):
    """A linha de escrita: tinta clara, com o halo do 5 ou o miolo do 6. `d` = mm até ao traço."""
    r = _zona(n, "risco")
    if n == 5:
        t.por(onde * .75 * sd(5.0, .5, d), r["halo"]["hex"], .45, forte=.2)
    t.por(onde * sd(.5, -.5, d), r["hex"], r["rugosidade"], forte=.12)
    if n == 6:
        t.por(onde * sd(-1.1, -2.0, d), r["miolo"]["hex"], r["rugosidade"], forte=.1)


def _fundo(t, n, onde):
    f = _zona(n, "fundo")
    met = f["metalico"]
    t.por(onde, f["hex"], f["rugosidade"], met, f.get("vale") or ("#5A5262" if n == 6 else None))
    if n == 2:
        t.por(onde * .6 * sd(.52, .80, t.m1 + .2 * (t.m2 - .5)), f["vale"], .92)
    if n == 3:
        t.por(onde * .25 * t.fresta, "#8E8468", .7)
    if n == 6:
        a, b = f["flocos"]
        t.por(onde * .8 * sd(.60, .72, t.m2), a, .96)
        t.por(onde * .7 * sd(.42, .30, .6 * t.m2 + .4 * t.m1), b, .96)


def _metal(t, z, onde, forte=.35):
    t.por(onde, z["hex"], z["rugosidade"], z.get("metalico", 1), forte=forte, quina=z.get("quina"))


def _dentes(t, v, lim, u, a=4, b=15):
    """Beira comida do carvão do 6: a linha `lim` anda de 4 a 15 para dentro e para fora."""
    q = ruido(np.stack([u * .001, v * .0002, 0 * u], 1).astype(np.float32), .012, 1301, 2)
    return sd(1.5, -1.5, v - lim - (b * (q - .5) * 2 + (a if lim > 0 else 0) * .3))


def cilicio(t, n):
    d = PN["por_peca_mm"]["peito"][str(n)]
    p, s = t.pos, t.g["fb_v"] * 400
    r = p - np.array([0, -.045, 0], np.float32)
    a = np.arctan2(r[:, 0], -r[:, 1])
    gola, franja = t.e("gola"), t.e("franja")
    fenda = (np.abs(p[:, 0]) < .017) & (p[:, 1] < -.1) & (s < 80)
    beira = gola & (t.g["fb_e"] < .035) & (s > 45) & ~fenda
    v = cKDTree(p[beira]).query(p)[0] * 1000                                  # mm da beira de baixo para o capuz
    dentro = np.maximum(s - 15, 0)                                             # mm da beira do capuz para baixo
    rb = np.hypot(r[beira][:, 0], r[beira][:, 1])
    g = np.linspace(-np.pi, np.pi, 181)
    q = np.digitize(a[beira], g) - 1
    perfil = np.array([np.median(rb[q == i]) if (q == i).any() else np.nan for i in range(180)])
    c = (g[1:] + g[:-1]) / 2
    ok = np.isfinite(perfil)
    perfil = ndi.gaussian_filter1d(np.interp(c, c[ok], perfil[ok], period=2 * np.pi), 3, mode="wrap")
    acum = np.r_[0, np.cumsum(perfil * np.diff(g))] * 1000
    u, volta = np.interp(a, g, acum), acum[-1]
    f = _zona(n, "fundo")
    # ---- gola
    meio = d["meio"]
    if n in (2, 3):
        t.por(gola, meio, .72, 0, "#0E0C0B")
    else:
        t.por(gola, meio, f["rugosidade"], f["metalico"], f.get("vale") or "#5A5262")
        if n == 6:
            t.por(gola * .8 * sd(.60, .72, t.m2), f["flocos"][0], .96)
            t.por(gola * .7 * sd(.42, .30, .6 * t.m2 + .4 * t.m1), f["flocos"][1], .96)
    if n == 2:
        for x, y in d["aneis"]["em"]:
            t.por(gola * faixa(v, x - 2, y), d["aneis"]["hex"], .48, 1, "#3A3D42")
    if n == 3:
        t.por(gola * sd(30.5, 29.5, v), d["faixa_de_fora"], .70, 0, "#9C927A")
        _metal(t, _zona(3, "risco"), gola * faixa(v, 30, 30 + FILETE))
    if n == 4:
        alto = np.maximum(v + dentro, 40)                                      # o meio vai da faixa de fora à de dentro
        tr = trepadeira(u, (v - 32) / (alto - 46) * 88, 88, volta, 5)
        x = _zona(4, "risco")
        t.por(gola * tr * sd(31, 33, v) * sd(12, 15, dentro), x["hex"], x["rugosidade"], 0, forte=.3)
        t.por(gola * np.maximum(sd(30.5, 29.5, v), sd(14.5, 13.5, dentro)), d["faixa_de_fora"], .5, 0)
    if n == 5:
        _metal(t, _zona(5, "beira"), gola * np.maximum(sd(16.5, 15.5, v), sd(14.5, 13.5, dentro)))
    if n == 6:
        t.por(gola * _dentes(t, v, 56, u), _zona(6, "margem")["hex"], .85, 0, "#0C0A0F")
        k = np.zeros(t.n)
        for i, x in enumerate(np.linspace(.09, .91, 5) * volta):              # cinco rachas do carvão para o capuz
            torto = x + 9 * np.sin(v / 13 + i) + 4 * np.sin(v / 4.3 + 2 * i)
            k = np.maximum(k, sd(.6, -.6, np.abs(u - torto) - 2.0 * sd(150, 60, v)))
        t.por(gola * k * sd(50, 54, v) * sd(10, 24, dentro), d["rachas"]["hex"], .6, forte=.1)
    if n >= 5:
        w = escrita(u, 45 - v, volta, 11)
        w = np.where(fenda, 99, w)
        _escreve(t, n, gola * faixa(v, 21, 47), w)
        t.luz = gola * faixa(v, 21, 47) * sd(.8, -1.2, w)
    # ---- franja
    fr = d["franja"]
    hexa = fr if isinstance(fr, str) else fr["hex"]
    t.por(franja, hexa, .72 if n < 5 else .4, 1.0 if n == 5 else 0, forte=.6)
    if isinstance(fr, dict):
        lab = ndi.label(t.mask_de(franja))[0][t.mask]
        i = np.unique(lab[franja])
        fim = ndi.maximum(v, lab, i)
        ponta = np.zeros(lab.max() + 1)
        ponta[i] = fim
        t.por(franja * sd(6.5, 5.5, ponta[lab] - v), fr["ponta"], .28 if n == 4 else .9, 1 if n == 4 else 0)
    # ---- cordas, nós e coluna
    nos = t.e("disciplina_e_nos", "disciplina_d_nos")
    corda = (t.sup == "corda") & ~nos
    t.por(corda, d["corda"], .35 if n == 5 else .8, 1.0 if n == 5 else 0, forte=.7)
    t.por(nos, d["nos"], {2: .48, 3: .28, 4: .28}.get(n, .5), 1.0 if n < 5 else 0, forte=.45)
    if n >= 5:
        t.luz = np.maximum(t.luz, nos * (.16 + .16 * t.alto))                 # o nó é claro: com mais luz rebenta para branco
    osso, o = t.sup == "osso_cru", d["coluna"]
    t.por(osso, o["hex"], o["rugosidade"], 0, o.get("vale") or "#6B5638", quina=None)
    if o.get("vale"):
        t.por(osso * .8 * np.clip(1.5 * t.fresta - .2, 0, 1), o["vale"], .6, forte=.1)
    if o.get("quina"):
        t.por(osso * sd(o["quina_mm"] * .6, o["quina_mm"] * .25, t.g["viva"] * 1000), o["quina"], .3, 1.0, forte=.2)


def barra(t, n):
    d = PN["por_peca_mm"]["pernas"][str(n)]
    p, v = t.pos, t.g["fb_v"] * 200
    a = np.arctan2(p[:, 0], -p[:, 1])
    la, ponto = t.sup == "pelego", (t.sup == "pelego") * (1 - t.masc[:, 1])
    u, volta = comprimento(a[la], np.hypot(p[la][:, 0], p[la][:, 1]))
    uu = np.zeros(t.n)
    uu[la] = u
    baixo = p[:, 2] * 1000                                                    # mm acima do chão
    f = _zona(n, "fundo")
    if n == 4:
        k = d["la"]
        t.por(la, f["hex"], k["rugosidade"], 0, k["raiz"], forte=.9)
        tufo = np.clip(t.alto + 1.1 * (t.m2 - .5), 0, 1)
        t.por(la * .85 * sd(.62, .22, tufo), k["raiz"], .75, 0, forte=.3)     # raiz escura e metal só na ponta: senão parece palha
        t.met = np.where(la, k["metalico"] * sd(.35, .75, tufo), t.met)
    else:
        _fundo(t, n, la)
        if n == 5:
            t.por(la * .5 * sd(.6, .95, t.alto), "#1F565A", .3)               # o esmalte pega no alto do tufo
    if n == 2:
        t.por(la * .8 * sd(46, 14, baixo + 26 * (t.m1 - .5)), "#5E5442", .95)
        x = _zona(2, "risco")
        for a0, b0 in d["pautas"]:
            t.por(la * faixa(v, a0, b0, 1), x["hex"], x["rugosidade"], 0, "#0C0B0E")
    if n in (3, 4):
        a0, b0 = d["faixa"]
        x = _zona(n, "margem")
        t.por(la * faixa(v, a0, b0, .8), x["hex"], x["rugosidade"], 0, "#08080A")
        if n == 4:
            t.met = np.where(la & (v > a0) & (v < b0), 0, t.met)
    if n == 5:
        _metal(t, _zona(5, "beira"), la * np.maximum(sd(d["prata_em_cima"] + 5, d["prata_em_cima"] - 5, v + 8 * (t.m2 - .5)), sd(37, 27, baixo + 8 * (t.m2 - .5))) * sd(.22, .5, t.alto))
    if n == 6:
        a0, b0 = d["faixa"]
        t.por(la * _dentes(t, -v, -a0, uu) * _dentes(t, v, b0, uu), _zona(6, "margem")["hex"], .85, 0, "#0C0A0F")
        t.por(la * sd(34, 18, baixo + 20 * (t.m2 - .5)), "#1E1A24", .9)
    # selos: 36 de largo, um ponto cada
    selos = sorted({k for k in np.unique(t.nome) if k.startswith("chumbo") and not k.endswith("_cordao")})
    longe = np.full(t.n, 99.0)
    for i, k in enumerate(selos):
        q = t.nome == k
        c = (p[q].min(0) + p[q].max(0)) / 2
        r = np.linalg.norm(p - c, axis=1) * 1000
        longe = np.minimum(longe, r)
        z = _zona(n, "miudo")
        _metal(t, z, q)
        if n == 4:
            t.por(q * sd(12.5, 14.0, r), z["aro"], .28, 1)
        if n == 6:
            x = np.cos(i * 1.7) * (p[:, 0] * np.cos(np.arctan2(c[0], -c[1])) + p[:, 1] * np.sin(np.arctan2(c[0], -c[1]))) * 1000 + np.sin(i * 1.7) * (p[:, 2] - c[2]) * 1000
            x = x - np.median(x[q]) + 1.6 * np.sin(p[:, 2] * 1000 / 2.6 + i)
            t.por(q * sd(2.6, 1.6, np.abs(x)), z["racha"], .6, forte=.1)
    if n >= 5:
        w = escrita(uu, 121 - v, volta, 13)
        _escreve(t, n, la * faixa(v, 97, 123) * sd(24, 28, longe), w)
    # ponto grande, cordões dos selos e alfinete
    x = d["ponto"]
    metal = n >= 3
    t.por(np.maximum(ponto, t.sup == "corda"), x, .3 if metal else .7, 1.0 if metal else 0, forte=.5)
    b = t.sup == "bronze"
    _metal(t, _zona(n, "miudo").get("alfinetes") or _zona(n, "miudo"), b)


def coifa(t, n):
    d = PN["por_peca_mm"]["cabeca"][str(n)]
    p = t.pos
    touca, boca = t.e("touca"), t.e("boca")
    no = t.e("no_d", "no_e", "no_volta", "ponta_d", "ponta_e")
    e, cost = t.g["fb_e"] * 60, PB.ate_a_costura(p)
    ponto = touca * (1 - t.masc[:, 1])
    c = (p[touca].min(0) + p[touca].max(0)) / 2
    q = p - np.array([0, c[1], 1.625], np.float32)
    testa = np.arctan2(q[:, 2], q[:, 1]) * 122                                # mm da nuca para a testa, por cima
    a = np.arctan2(q[:, 0], -q[:, 1])
    u, volta = np.zeros(t.n), 1.0
    u[touca], volta = comprimento(a[touca], np.hypot(q[touca][:, 0], q[touca][:, 1]))
    _fundo(t, n, touca | no | boca)
    if n == 2:
        x, passo, larg = _zona(2, "risco"), d["passo"], d["largura"]
        k = np.zeros(t.n)
        for i in range(d["pautas"]):
            k = np.maximum(k, faixa(testa, 104 + (i - 0.5) * passo - larg / 2, 104 + (i - 0.5) * passo + larg / 2, .6))
        t.por(touca * k * sd(12, 13, e), x["hex"], x["rugosidade"], 0, "#0C0B0E")
        _metal(t, _zona(2, "beira"), touca * sd(12.5, 11.5, e))
        t.por(touca * sd(5.5, 4.5, np.abs(cost)) * sd(12, 13, e), "#7C7A72", .9)
    if n in (3, 4):
        x = _zona(n, "margem")
        if n == 4:
            r = _zona(4, "risco")
            g = PB.gomo(p)
            i = np.clip(np.floor(g / 52 + 2), 0, 3)
            meio = (g - (i * 52 - 78)) * np.pi / 180 * np.hypot(p[:, 0], p[:, 2] - PB.POLO_Z) * 1000
            t.por(touca * trepadeira(testa + 40 * i, meio + 28, 56, None, 9) * sd(8, 10, np.abs(cost)) * sd(41, 43, e), r["hex"], r["rugosidade"], 0, forte=.3)
        t.por(touca * faixa(e, *d["margem"]), x["hex"], x["rugosidade"], 0, "#08080A")
        if n == 3:
            m = d["filete"]["em"]
            _metal(t, _zona(3, "risco"), touca * faixa(e, m - FILETE / 2, m + FILETE / 2))
        _metal(t, _zona(n, "beira"), touca * sd(12.5, 11.5, e))
    if n == 5:
        _metal(t, _zona(5, "beira"), np.maximum(touca * np.maximum(sd(12.5, 11.5, e), sd(5.5, 4.5, np.abs(cost)) * sd(40, 42, e)), no))
    if n == 6:
        x = _zona(6, "margem")
        t.por(touca * sd(5.5, 4.5, np.abs(cost)) * sd(50, 54, e), d["costuras"], .9)
        t.por(touca * _dentes(t, e, d["margem"][1], u), x["hex"], .85, 0, "#0C0A0F")
        _metal(t, _zona(6, "beira"), np.maximum(touca * sd(12.5, 11.5, e), no))
    if n >= 5:
        _escreve(t, n, touca * faixa(e, 14, 40), escrita(u, e - 16, volta, 17))
    if n == 4:
        _metal(t, _zona(4, "beira"), no)
    t.por(boca, d["boca"], .85 if n != 5 else .4, 0, forte=.5)
    t.por(ponto, {2: "#1F1E24", 3: "#1F1E24", 4: "#2E211C", 5: "#0A2023", 6: "#1E1A24"}[n], .7)
    _metal(t, _zona(n, "miudo").get("alfinetes") or _zona(n, "miudo"), t.sup == "bronze")


def mangas(t, n):
    d = PN["por_peca_mm"]["bracos"][str(n)]
    b, a = PB.no_braco(t.pos)
    x = a * 33.0
    pano, volta = t.sup == "linho", 2 * np.pi * 33
    _fundo(t, n, pano)
    if n == 2:
        r = _zona(2, "risco")
        for c in d["pautas_em"]:
            t.por(pano * faixa(b, c - 8, c + 8), r["hex"], r["rugosidade"], 0, "#0C0B0E")
    if n == 4:
        r = _zona(4, "risco")
        t.por(pano * trepadeira(b, np.mod(x + volta / 2, volta / 4), volta / 4, None, 21, passo=30) * faixa(b, 63, 178), r["hex"], r["rugosidade"], 0, forte=.3)
    if n in (3, 4):
        r = _zona(n, "margem")
        t.por(pano * sd(62.5, 61.5, b), r["hex"], r["rugosidade"], 0, "#08080A")
        if n == 3:
            m = d["filete"]["em"]
            _metal(t, _zona(3, "risco"), pano * faixa(b, m - FILETE / 2, m + FILETE / 2))
    if n == 6:
        t.por(pano * _dentes(t, b, d["margem"][1], x), _zona(6, "margem")["hex"], .85, 0, "#0C0A0F")
    if n >= 5:
        _escreve(t, n, pano * faixa(b, 38, 64), escrita(x + volta / 2, b - 40, volta, 23))
    ink = t.masc[:, 2] * pano
    if n == 2:
        t.por(ink * t.e("manga_d"), "#1F1E24", .7)
    prova = ink * t.e("manga_e")
    t.por(prova, "#1F1E24" if n <= 4 else _zona(n, "risco")["hex"], .7, forte=.1)
    _metal(t, _zona(n, "beira"), pano * np.maximum(sd(34.5, 33.5, b), sd(177.5, 178.5, b)))
    metal = n >= 3
    t.por(t.sup == "corda", d["atilhos"], .3 if metal else .8, 1.0 if metal else 0, forte=.6)
    _metal(t, _zona(n, "miudo").get("alfinetes") or _zona(n, "miudo"), t.sup == "bronze")


def sandalias(t, n):
    d = PN["por_peca_mm"]["pes"][str(n)]
    s, metal = t.sup == "sola", _zona(n, "beira")
    lado = s & (np.abs(t.nrm[:, 2]) < .6)
    perto = cKDTree(t.pos[lado]).query(t.pos)[0] * 1000
    t.por(s, d["sola"], {2: .85, 3: .70, 4: .60, 5: .70, 6: .96}[n], 0, forte=.7)
    beira = s * sd(8.5, 7.0, perto)
    t.por(beira, d["beira"], .55 if n == 3 else metal["rugosidade"], 0 if n == 3 else 1, quina=metal.get("quina") if n != 3 else None)
    c = t.sup == "corda"
    met = {4: .6, 5: 1.0}.get(n, 0)
    t.por(c, d["correias"], .35 if met else .8, met, forte=.7)
    t.por(t.sup == "bronze", d["tacha"], _zona(n, "miudo")["rugosidade"], 1)


def vara(t, n):
    d = PN["por_peca_mm"]["arma"][str(n)]
    z, l = t.g["caj_p"][:, 2], t.g["luz_d"] * 1000
    pau, cabeca = t.sup == "freixo_cinza", t.e("metade_fora", "metade_corpo", "ponta")
    claro = t.um["cor"].mean(1) / lin_hex("#A8A296").mean()                   # a madeira de hoje: veio, nó e carvão ficam onde estão
    k = np.clip(claro / np.maximum(.38 + .62 * t.ao, .2), 0, 1.35)
    escuro = {2: 1.0, 3: .80, 4: .9, 5: 1.0, 6: .9}[n]
    c = lin_hex(d["madeira"])[None] * (k ** escuro)[:, None]
    t.cor[pau] = c[pau]
    t.rug[pau] = (np.clip(t.um["rug"], 0, 1) if n not in (3, 5) else np.full(t.n, d.get("rugosidade", .7)))[pau]
    queimado = sd(.40, .18, k)                                                # carvão nunca leva metal
    if n == 2:
        a = d["aneis"]
        f = np.mod(z - a["z"][0], a["passo"])
        t.por(pau * faixa(f, 0, a["largura"]) * faixa(z, a["z"][0] - 1, a["z"][1] + a["largura"] + 1), "#1F1E24", .7)
    if n == 3:
        t.por(pau * sd(12.5, 10.5, l + 3 * (t.m2 - .5)), "#17181C", .55)
    if n == 4:
        f, g = d["fita_em_espiral"], np.arctan2(t.g["caj_p"][:, 1], t.g["caj_p"][:, 0])
        h = np.mod(z - g / (2 * np.pi) * f["passo"], f["passo"])
        t.por(pau * ~cabeca * faixa(h, 0, f["largura"]) * sd(170, 175, z) * (1 - queimado), f["hex"], .30, 1)
    if n in (4, 5):
        t.por(pau * cabeca * (1 - .8 * queimado), d["cabeca"], .3 if n == 4 else .22, 1, forte=.8)
    if n == 6:
        ponta = sd(.68, .80, t.g["caj_l"][:, 1] if t.g["caj_l"].ndim > 1 else t.g["caj_l"]) * cabeca
        t.por(pau * np.maximum(sd(15, 12, l + 5 * (t.m2 - .5)), ponta), "#1E1A24", .85, 0, "#0C0A0F")
    pano, corda = t.sup == "linho", t.sup == "corda"
    t.por(pano, d["linho"], .3 if n == 5 else .85, 0, _zona(n, "fundo").get("vale") if n in (2, 3) else None, forte=.6)
    met = n in (4, 5)
    t.por(corda, d["corda"], .32 if met else .8, .6 if n == 4 else float(met), forte=.7)
    m = _zona(n, "miudo") if n != 4 else _zona(4, "beira")
    _metal(t, m, t.sup == "bronze")
    b = t.sup == "luz_dele"
    t.cor[b], t.rug[b] = t.um["cor"][b], .85


PECAS = {"arma": vara, "cabeca": coifa, "peito": cilicio, "bracos": mangas, "pernas": barra, "pes": sandalias}


# ==========================================================================
# Assar no UV da leve
# ==========================================================================
def jpg(caminho, a, q):
    pathlib.Path(caminho).write_bytes(X._jpg(a, q))


def imagens_do_glb(caminho):
    """As imagens de cor e de orm do .glb leve, tal e qual: são o nível 1."""
    j, dados = G.abrir(caminho)
    m = j["materials"][0]
    fonte = lambda x: j["textures"][x["index"]]["source"]                     # noqa: E731
    r = {}
    for k, x in (("cor", m["pbrMetallicRoughness"]["baseColorTexture"]), ("orm", m["pbrMetallicRoughness"]["metallicRoughnessTexture"])):
        v = j["bufferViews"][j["images"][fonte(x)]["bufferView"]]
        r[k] = fonte(x), dados[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
    return r


def assar(receita, g, imagens, px=None):
    """`imagens`: {índice da imagem na cheia: (n, n, 3) de 0 a 1} no lugar das dela."""
    alta, baixa, uv, nc, lado, r, k = receita
    velha = g.imagem
    g.imagem = lambda i: (np.clip(imagens[i], 0, 1) * 255).astype(np.float32) if i in imagens else velha(i)
    try:
        return X.assar(g, alta, baixa, uv, nc, px or lado, *r, **k)
    finally:
        g.imagem = velha


BRANDO = {3: (.22, .42), 6: (.13, .28)}                                      # claridade (linear) onde começa e onde acaba de baixar


def brando(cor, n, quanto=.15):
    """Níveis 3 e 6: na luz do jogo o branco estourava. As zonas claras descem 15% na cor linear (a que o motor usa), por igual nos três
    canais, para o matiz ficar; o que é escuro não mexe."""
    if n not in BRANDO:
        return cor
    a, b = BRANDO[n]
    x = np.clip((np.asarray(cor) @ np.array([.2126, .7152, .0722], np.float32) - a) / (b - a), 0, 1)
    return cor * (1 - quanto * x * x * (3 - 2 * x))[..., None]


def fazer(a, e, niveis):
    nome = f"{e}_t1b"
    pasta = a.saida / "niveis"
    pasta.mkdir(parents=True, exist_ok=True)
    if 1 in niveis:
        for k, (_, b) in imagens_do_glb(a.saida / f"{nome}.glb").items():
            (pasta / f"{nome}_{k}.jpg").write_bytes(b)
    if not set(niveis) - {1}:
        return
    g = M.Glb(L.CHEIA / f"{nome}.glb")
    m = g.j["materials"][0]
    ic, io_ = (m["pbrMetallicRoughness"][k]["index"] for k in ("baseColorTexture", "metallicRoughnessTexture"))
    receita = pickle.loads((a.receitas / f"{e}.pkl").read_bytes())
    orm1 = np.asarray(g.imagem(io_))[..., :3].astype(np.float32) / 255
    for n in sorted(set(niveis) - {1}):
        t = Tela(a.campos, nome)
        t.luz = np.zeros(t.n)
        t.mask_de = lambda q, t=t: _na_imagem(t, q)
        PECAS[e](t, n)
        t.fim()
        orm = t.imagem(np.stack([t.rug, t.rug, t.met], 1))
        orm[..., 0] = orm1[..., 0]
        r = assar(receita, g, {ic: G.srgb(t.imagem(t.cor)).astype(np.float32), io_: orm.astype(np.float32)})
        if e == "pernas":
            r["orm"][..., 0] = np.maximum(r["orm"][..., 0], .55)
        f = pasta / f"{e}_t{n}b"
        jpg(f"{f}_cor.jpg", G.srgb(brando(r["cor"], n)), 87)
        jpg(f"{f}_orm.jpg", r["orm"], 82)
        if e == "peito" and n == 5:                                          # uma só, em cinza, para o 5 e o 6
            luz = t.imagem(t.luz.astype(np.float32))
            q = assar(receita, g, {ic: G.srgb(luz).astype(np.float32)}, 256)["cor"][..., 0]
            jpg(pasta / "peito_b_luz.jpg", G.srgb(q / max(q.max(), 1e-6)), 88)
        print("[níveis b]", f.name, {k: (pasta / f"{f.name}_{k}.jpg").stat().st_size // 1024 for k in ("cor", "orm")}, "kB", flush=True)


def _na_imagem(t, q):
    im = np.zeros(t.mask.shape, bool)
    im[t.mask] = q
    return im


def vestir(glb, e, n, pasta, saida, luz=None):
    """Um .glb de prova com as imagens do nível. `luz`: (cor, força) para a peça que acende."""
    j, dados = G.abrir(glb)
    pasta = pathlib.Path(pasta)
    trocas = {i: (pasta / f"{e}_t{n}b_{k}.jpg").read_bytes() for k, (i, _) in imagens_do_glb(glb).items()}
    m = j["materials"][0]
    if luz and "emissiveTexture" not in m:
        b = (pasta / f"{e}_b_luz.jpg").read_bytes()
        j["bufferViews"].append({"buffer": 0, "byteOffset": len(dados), "byteLength": len(b)})
        dados = bytes(dados) + b
        j["images"].append({"bufferView": len(j["bufferViews"]) - 1, "mimeType": "image/jpeg"})
        j["textures"].append({"sampler": 0, "source": len(j["images"]) - 1})
        m["emissiveTexture"] = {"index": len(j["textures"]) - 1}
    if luz:
        c = G.cor_de_luz(*luz)
        m["emissiveFactor"] = c["emissiveFactor"]
        m.setdefault("extensions", {})["KHR_materials_emissive_strength"] = {"emissiveStrength": luz[1]}
        j["extensionsUsed"] = sorted(set(j["extensionsUsed"]) | {"KHR_materials_emissive_strength"})
    G.gravar(saida, j, dados, trocas)


def luz_de(e, n):
    x = PN["luz"].get(e, {}).get(str(n)) if isinstance(PN["luz"].get(e), dict) else None
    return tuple(x) if x else None


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--campos", required=True, type=pathlib.Path)
    ap.add_argument("--receitas", required=True, type=pathlib.Path)
    ap.add_argument("--encaixes", default=",".join(PECAS))
    ap.add_argument("--niveis", default="1,2,3,4,5,6")
    ap.add_argument("--saida", type=pathlib.Path, default=L.LEVE)
    ap.add_argument("--provas", type=pathlib.Path, help="pasta para um .glb leve por nível, com as imagens dele")
    a_ = ap.parse_args()
    nn = [int(x) for x in a_.niveis.split(",")]
    for e_ in a_.encaixes.split(","):
        PB.BRACO.update(punho=np.array([-.6686, -.0157, 1.3786]), d=np.array([1.0, 0, 0]))
        fazer(a_, e_, nn)
        if a_.provas:
            a_.provas.mkdir(parents=True, exist_ok=True)
            for n_ in nn:
                vestir(a_.saida / f"{e_}_t1b.glb", e_, n_, a_.saida / "niveis", a_.provas / f"{e_}_t{n_}b.glb", luz_de(e_, n_))
