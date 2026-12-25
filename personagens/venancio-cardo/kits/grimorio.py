"""Grimório "Livro proibido" (design-varinha-grimorio.md, secção 2, forma B): uma arma, um visual só.

  python3 kits/grimorio.py --base <base.blend> --campos <pasta>          kits/glb/arma_grimorio_t1.glb, pintado
  python3 kits/grimorio.py --leve --campos <pasta> --receitas <pasta>    kits/glb_leve/arma_grimorio_t1.glb

Livro aberto, rígido na mão ESQUERDA, seguro por baixo da lombada. Medidas em mm, no referencial do livro: x para a direita de quem lê, y do pé para a
cabeça, z para cima, z 0 no fundo da lombada. `NO_OSSO` leva esse referencial ao osso da mão. A mesma `pecas` faz a cheia e a leve, com menos passos.
Contorno e desenho das folhas são os da prancha aprovada, conceitos/varinha_grimorio.py (LIVRO["B"], aberto e pintar_folha).
"""
import argparse
import contextlib
import json
import math
import pathlib
import sys
import types

AQUI = pathlib.Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent, AQUI.parents[2] / "estudio"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np  # noqa: E402

import cajado as CJ  # noqa: E402
import gadanha as GA  # noqa: E402

NOME, TAU = "arma_grimorio_t1", 2 * math.pi
Z = CJ.PEGA_Z                                                                # os campos caj_p contam o z como no báculo
OSSO = "mixamorig:LeftHand"
H, TAB = 170.0, 16.0                                                         # meia altura e grossura das tábuas
DOBRA, BEIRA = (40.0, 23.0), (266.0, 63.0)
PAGINA = ((0, 52), (14, 70), (45, 84), (110, 90), (180, 99), (258, 110))     # a folha de cima, da dobra para fora (x, z)
FOLHA_H = 326.0
FECHOS, ELOS, PERNA, CANTO = (-85, 85), 5, 76.0, 14.0
# a tira de couro que passa pelas costas da mão (x, z), presa às duas tábuas: medida na mão aberta, entre a raiz do polegar e a dos dedos
TIRA_Y, TIRA_MEIA = -108.0, 14.0
TIRA = ((-64, 31), (-66.5, 8), (-64, -18), (-52, -42), (-28, -62), (-6, -66), (20, -55), (42, -38), (53, -14), (55, 8), (55, 30))
LUZ = (0.0, 0.0, 62.0)                                                       # meio da dobra: onde o jogo põe a luz
# livro -> osso da mão: colunas x, y, z do livro nos eixos do osso (X = para onde a palma olha, Y = dedos, Z = lado do polegar) e a origem, em metros
NO_OSSO = np.array([[0, 0, 1, .032], [0, 1, 0, .212], [-1, 0, 0, .004], [0, 0, 0, 1.0]])
COMP = math.hypot(BEIRA[0] - DOBRA[0], BEIRA[1] - DOBRA[1])
EX, EZ = (BEIRA[0] - DOBRA[0]) / COMP, (BEIRA[1] - DOBRA[1]) / COMP


# ==========================================================================
# Forma: cada peça é (nome, superfície, vértices em mm, triângulos, campos por vértice)
# ==========================================================================
def na_tabua(s, p):
    """(a da dobra para a beira, y, t da face de fora para a de dentro) -> livro; s = +1 à direita de quem lê, -1 à esquerda."""
    a, y, t = np.moveaxis(np.asarray(p, float), -1, 0)
    return np.stack([s * (DOBRA[0] + a * EX - t * EZ), y, DOBRA[1] + a * EZ + t * EX], -1)


def grade(P, fora, fecha=False):
    """(n, k, 3) -> malha aberta; `fora` (3) ou função dos centros diz para onde olham as faces."""
    n, k = P.shape[:2]
    i, j = np.meshgrid(np.arange(n - 1), np.arange(k if fecha else k - 1), indexing="ij")
    a, b, c, d = i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j
    F = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
    V = P.reshape(-1, 3)
    if fora is not None:
        nn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        f = fora(V[F].mean(1)) if callable(fora) else np.array(fora, float)
        F = np.where(((nn * f).sum(1) < 0)[:, None], F[:, ::-1], F)
    return V, F


def loft(an):
    V, F = GA._loft(np.asarray(an, float))
    a, b, c = (V[F[:, i]] - V.mean(0) for i in range(3))
    return V, F if (np.cross(a, b) * c).sum() > 0 else F[:, ::-1]


def varre(c, sec, ref):
    """Curva (n, 3) e corte (n ou 1, k, 2): o primeiro eixo do corte segue `ref`, tirado o que vai ao longo da curva."""
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    ref = np.broadcast_to(np.array(ref, float), c.shape)
    e = ref - (ref * t).sum(1, keepdims=True) * t
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    sec = np.broadcast_to(sec, (len(c), *np.shape(sec)[-2:]))
    return c[:, None] + e[:, None] * sec[..., :1] + np.cross(t, e)[:, None] * sec[..., 1:]


def folha_perfil(m=600):
    """Linha de cima da folha: x, z e mm ao longo dela."""
    from scipy.interpolate import PchipInterpolator
    p = np.array(PAGINA, float)
    x = p[-1, 0] * np.linspace(0, 1, m) ** 1.25
    z = PchipInterpolator(p[:, 0], p[:, 1])(x)
    return x, z, np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]


def largura_da_folha():
    return float(folha_perfil()[2][-1])


def fundo_do_miolo(x):
    """Onde o maço de folhas assenta: na lombada ao meio, na tábua para fora."""
    ox, oz = DOBRA[0] - TAB * EZ, DOBRA[1] + TAB * EX
    return np.where(x > ox, oz + (x - ox) * EZ / EX, np.interp(x, (0, ox), (18, oz)))


def maco(s, leve):
    """Um maço de folhas: a folha pintada, que levanta num canto, uma solta por baixo, e o corte à volta."""
    X, Zp, S = folha_perfil()
    Lp = S[-1]
    st = np.array([0, 5, 13, 24, 40, 70, 130, 185, 220, Lp]) if leve else np.r_[0, 3, 7, 12, 18, 25, 34, 46, np.linspace(64, Lp - 60, 5), Lp - 40, Lp - 20, Lp]
    y = np.linspace(-FOLHA_H / 2, FOLHA_H / 2, 4 if leve else 7)
    x, z, g = np.interp(st, S, X), np.interp(st, S, Zp), st / Lp
    canto = np.clip((y * s + FOLHA_H / 2) / FOLHA_H, 0, 1)                   # à direita levanta na cabeça, à esquerda no pé
    onda = 0 if leve else g[:, None] * (.9 * np.sin(y / 47 + s) + .6 * np.sin(y / 21 + 2 * s))[None]
    sobe = lambda k, a: k * g[:, None] ** 3.2 * (.45 + .9 * canto ** 2)[None] + a                     # noqa: E731

    def lamina(alto, de=0, lado=0):
        G = np.broadcast_to(st[:, None], (len(st), len(y)))
        P = np.stack([np.broadcast_to(s * x[:, None], G.shape), np.broadcast_to(y[None], G.shape), z[:, None] + onda + alto], -1)[de:]
        C = np.stack([G, np.broadcast_to(y + FOLHA_H / 2, G.shape), np.full(G.shape, lado, float)], -1)[de:]
        return (*grade(P, (0, 0, 1)), C.reshape(-1, 3))
    meio = len(st) - (3 if leve else 5)
    soltas = [lamina(sobe(0, 0) * np.ones((1, len(y))), meio)] + ([] if leve else [lamina(sobe(3.2, .5), meio)])
    r = [("folha", "folha", *lamina(sobe(6.8, 1.0), 0, s)), *(("solta", "folha", *q) for q in soltas)]
    zb, topo = fundo_do_miolo(x), z[:, None] + onda + np.zeros((1, len(y)))
    q = np.linspace(0, 1, 2 if leve else 4)
    dente = 0 * q if leve else np.array([0, 1.4, -.6, 0])                    # as folhas não acertam todas pela mesma régua
    for j, f in ((0, -1), (-1, 1)):                                          # corte do pé e da cabeça
        zc = zb[:, None] * (1 - q) + topo[:, j][:, None] * q
        P = np.stack([np.broadcast_to(s * x[:, None], zc.shape), np.broadcast_to(y[j] - f * dente, zc.shape), zc], -1)
        C = np.stack([np.broadcast_to(st[:, None], zc.shape) + 700 * (f > 0), zc - zb[:, None], topo[:, j][:, None] - zc], -1)
        r.append(("corte", "corte", *grade(P, (0, f, 0)), C.reshape(-1, 3)))
    zc = zb[-1] * (1 - q) + topo[-1][:, None] * q                            # corte da frente
    P = np.stack([s * (x[-1] - np.broadcast_to(dente, zc.shape)), np.broadcast_to(y[:, None], zc.shape), zc], -1)
    C = np.stack([np.broadcast_to(y[:, None], zc.shape) + 1700 + 700 * (s > 0), zc - zb[-1], topo[-1][:, None] - zc], -1)
    r.append(("frente", "corte", *grade(P, (s, 0, 0)), C.reshape(-1, 3)))
    k = [0, int(np.searchsorted(x, DOBRA[0]))]                               # por baixo, junto da lombada
    P = np.stack([np.stack([s * x[k], np.full(2, v), zb[k]], -1) for v in (y[0], y[-1])], 1)
    r.append(("fundo", "corte", *grade(P, (0, 0, -1)), np.stack([P[..., 1] + 3300, P[..., 0] * 0 + 4, P[..., 0] * 0 + 9], -1).reshape(-1, 3)))
    return r


CONTORNO = [(-CANTO, -CANTO + 5), (-CANTO + 5, -CANTO), (PERNA - 16, -10), (PERNA - 5, -13), (PERNA, -3), (PERNA - 6, 6), (PERNA - 17, 9), (40, 15), (27, 27),
            (15, 40), (9, PERNA - 17), (6, PERNA - 6), (-3, PERNA), (-13, PERNA - 5), (-10, PERNA - 16)]


def placa(poli, t0, t1, chanfro):
    """Polígono (a, y) extrudido em t, com as beiras quebradas."""
    from mathutils.geometry import tessellate_polygon
    p = np.array(poli, float)
    n = len(p)
    if ((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()) < 0:
        p = p[::-1]
    d = np.roll(p, -1, 0) - p
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    nn = np.stack([-d[:, 1], d[:, 0]], 1)
    b = nn + np.roll(nn, 1, 0)
    dentro = p + chanfro * b / np.maximum((b * nn).sum(1, keepdims=True), .5)
    aneis = [(dentro, t0), (p, t0 + chanfro), (p, t1 - chanfro), (dentro, t1)] if chanfro else [(p, t0), (p, t1)]
    V = np.concatenate([np.c_[q, np.full(n, t)] for q, t in aneis])
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n) for i in range(len(aneis) - 1) for j in range(n)]
    F += [(i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(aneis) - 1) for j in range(n)]
    tp = [tuple(t) for t in tessellate_polygon([[(*q, 0) for q in dentro.tolist()] if chanfro else [(*q, 0) for q in p.tolist()]])]
    F += [t[::-1] for t in tp] + [tuple(i + (len(aneis) - 1) * n for i in t) for t in tp]
    V, F = np.array(V), np.array(F)
    a, b_, c = (V[F[:, i]] - V.mean(0) for i in range(3))
    u = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])            # a tampa pode vir virada: a de cima olha para cima
    for m, s in ((np.all(F < n, 1), -1), (np.all(F >= len(V) - n, 1), 1)):
        F[m & (u[:, 2] * s < 0)] = F[m & (u[:, 2] * s < 0)][:, ::-1]
    return V, F


def cravo(a, y, t, r, sent, k=6):
    an = np.array([[(a + q * r * math.cos(b), y + q * r * math.sin(b), t + sent * h * r) for b in np.arange(k) * TAU / k] for q, h in ((1, -.3), (.82, .42))] )
    V = np.vstack([an.reshape(-1, 3), [(a, y, t + sent * .66 * r)]])
    F = [(j, (j + 1) % k, k + (j + 1) % k) for j in range(k)] + [(j, k + (j + 1) % k, k + j) for j in range(k)] + [(k + j, k + (j + 1) % k, 2 * k) for j in range(k)]
    return V, np.array(F)[:, ::1 if sent > 0 else -1]


def capa(s, leve):
    """Tábua forrada, friso nas três beiras, dois cantos de ferro com cravos; à esquerda, por fora, a bossa e os dois trincos."""
    r = []

    def poe(nome, sup, V, F):
        r.append((nome, sup, na_tabua(s, V), F if s > 0 else F[:, ::-1], np.c_[V[:, 0], V[:, 1], V[:, 2]]))
    a, y = (-1, COMP - 3), (-H + 4, H - 4)
    P = np.array([[(p, q, 0) for q in y] for p in a], float)
    poe("tabua", "capa", *grade(P, (0, 0, -1)))                              # por dentro não há face: as folhas tapam-na toda
    P = np.array([[(-1, q, t) for q in y] for t in (0, TAB)], float)
    poe("tabua", "capa", *grade(P, (-1, 0, 0)))
    # friso: um corte só, que dá a volta às três beiras
    cam = np.array([(0, -(H + 1)), (COMP + 1, -(H + 1)), (COMP + 1, H + 1), (0, H + 1)], float)
    fora = np.array([(0, -1), (1, -1), (1, 1), (0, 1)], float)               # nos cantos o corte vai em esquadria
    if leve:
        sec = [(-7, -2.5), (0, -3.8), (4.5, -2.5), (7, 0), (7, TAB), (4.5, TAB + 2.5), (0, TAB + 3.8), (-7, TAB + 2.5)]
    else:
        sec = [(-7, 0), (-5, -2.5), (-1.8, -2.5), (0, -4.4), (1.8, -2.5), (4.5, -2.5), (7, 0), (7, TAB), (4.5, TAB + 2.5), (1.8, TAB + 2.5), (0, TAB + 4.4), (-1.8, TAB + 2.5), (-5, TAB + 2.5), (-7, TAB)]
    P = np.array([[(*(c + f * w), t) for w, t in sec] for c, f in zip(cam, fora)])
    m = np.array([COMP / 2, 0, TAB / 2])
    V, F = grade(P, None)
    nn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if (nn * (V[F].mean(1) - m)).sum() < 0:
        F = F[:, ::-1]
    k = len(sec)
    pontas = [(0, i, i + 1) for i in range(1, k - 1)]                        # as duas pontas, junto da lombada
    F = np.vstack([F, [t for t in pontas], [tuple(i + 3 * k for i in t[::-1]) for t in pontas]])
    poe("friso", "friso", V, F)
    des = [CONTORNO[i] for i in (0, 1, 3, 4, 6, 8, 10, 12, 13)] if leve else CONTORNO
    for v in (-1, 1):
        poe("canto", "friso", *placa([(COMP - p, v * (H - q)) for p, q in des], -5, TAB + 5.5, 0 if leve else 1.8))
        if not leve:
            for p, q in ((3, 3), (PERNA - 12, -2), (-2, PERNA - 12)):
                for t, sent in ((TAB + 5.5, 1), (-5, -1)):
                    poe("cravo", "ferro", *cravo(COMP - p, v * (H - q), t, 4.2, sent))
    if s < 0:
        b = np.arange(10 if leve else 14) * TAU / (10 if leve else 14)
        pf = [(44, 1), (41, -5), (31, -7), (18, -18), (5, -20.5)] if leve else [(44, 1), (43, -4), (36, -5), (32, -8), (26, -14), (14, -19), (4, -20.5)]
        an = np.array([[(COMP / 2 + q * math.cos(w), q * math.sin(w), t) for w in b] for q, t in pf])
        V, F = loft(an)
        poe("bossa", "friso", V, F)
        for yy in FECHOS:
            oito = [(-16, -9), (-9, -16), (9, -16), (14, -9), (14, 9), (9, 16), (-9, 16), (-16, 9)]
            poe("trinco", "ferro", *placa([(COMP - 36 + p, yy + q) for p, q in (oito[::1] if not leve else [(-16, -14), (13, -14), (13, 14), (-16, 14)])], -8.5, 0, 0 if leve else 1.5))
            if not leve:
                poe("cravo", "ferro", *cravo(COMP - 37, yy, -8.5, 6.5, -1))
    return r


def raio_da_lombada():
    R = (DOBRA[0] ** 2 + DOBRA[1] ** 2) / (2 * DOBRA[1])
    return R, math.asin(DOBRA[0] / R)


def lombada(leve):
    """Couro em arco de uma dobra à outra, com quatro nervos por fora."""
    R, am = raio_da_lombada()
    r, c = [], lambda a, raio: np.stack([raio * np.sin(a), R - raio * np.cos(a)], -1)
    a = np.linspace(-am, am, 7 if leve else 11)
    ys = np.array([-H, H])
    for raio, sinal in ((R, -1), (R - 5, 1)):
        p = c(a, raio)
        P = np.stack([np.stack([p[:, 0], np.full(len(a), y), p[:, 1]], -1) for y in ys])
        r.append(("lombada", "capa", *grade(P, (0, 0, sinal)), np.stack([np.broadcast_to(a * R, P.shape[:2]), P[..., 1], np.full(P.shape[:2], -40.0)], -1).reshape(-1, 3)))
    for y, f in ((-H, -1), (H, 1)):
        P = np.stack([np.c_[q[:, 0], np.full(len(a), y), q[:, 1]] for q in (c(a, R), c(a, R - 5))])
        r.append(("lombada", "capa", *grade(P, (0, f, 0)), np.stack([np.broadcast_to(a * R, P.shape[:2]), P[..., 1], np.full(P.shape[:2], -40.0)], -1).reshape(-1, 3)))
    a = np.linspace(-am * .97, am * .97, 5 if leve else 9)
    for y in np.array([-.72, -.25, .25, .72]) * H:
        sec = [(-5, 0), (0, 4.2), (5, 0)] if leve else [(-5.5, -.3), (-2.8, 3.4), (2.8, 3.4), (5.5, -.3)]
        P = np.array([[(*c(w, R + h)[:1], y + d, c(w, R + h)[1]) for d, h in sec] for w in a])
        r.append(("nervo", "capa", *grade(P, lambda v: v - np.c_[0 * v[:, 0], v[:, 1], 0 * v[:, 0] + R]), np.stack([np.broadcast_to((a * R)[:, None], P.shape[:2]), P[..., 1], np.full(P.shape[:2], -60.0)], -1).reshape(-1, 3)))
    return r


def fechos(leve):
    """As duas linguetas soltas na beira direita, cada uma no seu gonzo."""
    r = []
    k = np.linspace(0, 1, 6 if leve else 11)
    x0, z0 = BEIRA[0] + 6 * EX, BEIRA[1] + 7
    for yy in FECHOS:
        c = np.stack([x0 + 34 * np.sin(k * 1.35) / math.sin(1.35), 0 * k + yy, z0 + 3 * k - 26 * k ** 2.2], 1)
        w = np.interp(k, (0, .75, .9, 1), (11, 11, 12.5, 7))
        an = varre(c, np.stack([np.stack([np.array([1.6, 1.6, -1.6, -1.6]), np.array([-1, 1, 1, -1.0]) * q], -1) for q in w]), (0, 0, 1))
        V, F = loft(an)
        s = np.repeat(k * 48, 4)
        r.append(("fecho", "ferro", V, F, np.c_[s, V[:, 1] - yy, 0 * s]))
        q = np.arange(4 if leve else 7) * TAU / (4 if leve else 7)
        an = np.array([[(x0 + 4.2 * math.cos(b), yy + d, z0 + 4.2 * math.sin(b)) for b in q] for d in (-14, 14)])
        V, F = loft(an)
        r.append(("gonzo", "ferro", V, F, np.c_[V[:, 1], V[:, 0], V[:, 2]]))
    return r


def corrente(leve):
    """Cinco elos: o primeiro passa por um furo na cabeça da lombada, os outros caem a prumo com o livro na mão; o último está partido."""
    a, b, rr = 17.0, 11.0, 3.4
    n, k = (8, 3) if leve else (11, 5)
    d = np.array([0, .10, -1.0])
    d /= np.linalg.norm(d)
    lado = np.array([1.0, 0, 0])
    outro = np.cross(d, lado)
    r = []
    for i in range(ELOS):
        c = np.array([0, H + 1.5, 14.5 - rr]) + d * (a + i * (2 * a - 2.2 * rr))
        w = lado if i % 2 else outro
        inteiro = i < ELOS - 1
        q = np.arange(n) * TAU / n + TAU / n / 2 if inteiro else np.linspace(.95, TAU - .1, n) - math.pi / 2
        o = lambda q: c + np.outer(np.cos(q) * a, d) + np.outer(np.sin(q) * b * (1 + .12 * np.cos(q) ** 2), w)       # noqa: E731,B023
        n3 = np.cross(d, w)
        t = o(q + .01) - o(q - .01)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        e = np.cross(t, n3)
        f = np.arange(k) * TAU / k
        an = o(q)[:, None] + rr * (np.cos(f)[None, :, None] * e[:, None] + np.sin(f)[None, :, None] * n3)
        if inteiro:
            V, F = grade(np.concatenate([an, an[:1]]), None, True)
            F = np.where(F >= n * k, F - n * k, F)
            V = V[:n * k]
            u = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
            F = F[:, ::-1] if (u * (V[F].mean(1) - np.repeat(o(q), k, 0)[F[:, 0]])).sum() < 0 else F
        else:
            V, F = loft(an)
        r.append(("elo", "ferro", V, F, np.c_[np.repeat(q, k) * 14 + 90 * i, np.tile(f, len(q)) * rr, np.full(len(V), i, float)]))
    return r


def tira(leve):
    from scipy.interpolate import PchipInterpolator
    p = np.array(TIRA, float)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s = t if leve else np.linspace(0, t[-1], 15)
    q = PchipInterpolator(t, p)(s)
    c = np.stack([q[:, 0], 0 * s + TIRA_Y, q[:, 1]], 1)
    if leve:                                                                 # folha única: o material tem duas faces
        V, F = grade(np.stack([c - (0, TIRA_MEIA, 0), c + (0, TIRA_MEIA, 0)], 1), lambda v: v - (0, TIRA_Y, 0))
        return [("tira", "capa", V, F, np.c_[np.repeat(s, 2), V[:, 1] - TIRA_Y, np.full(len(V), -80.0)])]
    w = TIRA_MEIA
    V, F = loft(varre(c, np.array([(-1.6, w), (-1.6, -w), (1.6, -w), (1.6, w)], float), np.c_[-q[:, 0], 0 * s, -q[:, 1]]))
    return [("tira", "capa", V, F, np.c_[np.repeat(s, 4), V[:, 1] - TIRA_Y, np.full(len(V), -80.0)])]


def pecas(leve=False):
    return [*maco(1, leve), *maco(-1, leve), *capa(1, leve), *capa(-1, leve), *lombada(leve), *fechos(leve), *corrente(leve), *tira(leve)]


NOMES = ("folha", "solta", "corte", "frente", "fundo", "tabua", "lombada", "nervo", "tira", "friso", "canto", "bossa", "cravo", "trinco", "fecho", "gonzo", "elo")
VIVO = dict(folha=60, solta=60, corte=50, frente=50, fundo=50, tabua=40, lombada=50, nervo=70, tira=40, friso=22, canto=34, bossa=30, cravo=70, trinco=34, fecho=40, gonzo=60, elo=80)


def modelar(m):
    """Um objeto por nome de peça, em metros no referencial do livro, já com os campos da pintura."""
    import comum as C
    from scipy.spatial import cKDTree
    por = {}
    for nome, sup, V, F, K in pecas():
        por.setdefault(nome, (sup, []))[1].append((V / 1000, F, K))
    obs = []
    for nome in NOMES:
        sup, partes = por[nome]
        ob = C.solido(nome, [(V, F) for V, F, _ in partes], m[sup], VIVO[nome])
        P, K = np.vstack([q[0] for q in partes]), np.vstack([q[2] for q in partes])
        co = CJ._coords(ob).astype(float)
        K = K[cKDTree(P).query(co)[1]]
        CJ._marca(ob, 100 + NOMES.index(nome), c=K / 1000, l=np.zeros((len(co), 2)))
        obs.append(ob)
    return obs


# ==========================================================================
# Pintura
# ==========================================================================
PAPEL, BORDO, FERRO, COURO = "#CBBE9C", "#A3936F", "#4C5056", "#6E3F28"      # as cores são as da prancha aprovada
TINTA, RUBRICA, VERDE = "#1F1E24", "#7A1C18", "#3DFFC4"
FORCA = 1.0                                                                  # a imagem de luz já traz a cor: a 1,0 a dobra fica verde-água e não rebenta em branco
CHAPA = .35                                                                  # o ferro só é metal em parte: no jogo não há mapa de ambiente


def paleta():
    pal = json.loads((AQUI / "design-armas-novas.json").read_text(encoding="utf-8"))["paleta"]
    return dict(pal, folha=dict(hex=PAPEL, metalico=0, rugosidade=.8), corte=dict(hex=BORDO, metalico=0, rugosidade=.85), capa=dict(hex=COURO, metalico=0, rugosidade=.66),
                friso=dict(hex=FERRO, metalico=1, rugosidade=.45), ferro=dict(hex=FERRO, metalico=1, rugosidade=.36))


def campos_do_livro(g):
    """mm da própria peça e mm no livro."""
    return g["caj_c"] * 1000, g["caj_p"] - np.array([0, 0, Z], np.float32)


def ossada(u, y):
    """Desenho à pena de uma caixa de costelas com a coluna, no meio da folha: distância aproximada ao traço (mm)."""
    from PIL import Image, ImageDraw, ImageFilter
    from scipy.interpolate import CubicSpline
    k, Lp = 6, largura_da_folha()
    im = Image.new("L", (int(Lp * k), int(FOLHA_H * k)), 0)
    dr = ImageDraw.Draw(im)
    cx, cy = (Lp + 14) / 2, FOLHA_H / 2 - 2

    def risco(p, w0, w1=None):
        p = np.asarray(p, float)
        w1 = w0 if w1 is None else w1
        for i, (q0, q1) in enumerate(zip(p[:-1], p[1:])):
            w = 1.7 * (w0 + (w1 - w0) * i / len(p)) * k
            dr.line([*(q0 * k), *(q1 * k)], 255, max(int(w), 1))
            dr.ellipse([q1[0] * k - w / 2, q1[1] * k - w / 2, q1[0] * k + w / 2, q1[1] * k + w / 2], 255)

    def curva(p, m=40):
        p = np.array(p, float)
        return CubicSpline(np.linspace(0, 1, len(p)), p)(np.linspace(0, 1, m))
    for i in range(16):                                                      # coluna
        z, w = cy - 112 + 15 * i, 5.5 + .62 * i - 1.5 * max(i - 12, 0) ** 1.5
        dr.rounded_rectangle([(cx - w) * k, (z - 4.6) * k, (cx + w) * k, (z + 4.6) * k], 3 * k, 0, 255, int(2.6 * k))
        risco([(cx - w * .3, z - 1), (cx + w * .5, z - 1)], 1.3)
    for i, w in enumerate((30, 41, 49, 54, 57, 58, 56, 50, 40)):             # costelas, duas linhas cada: osso, não arame
        z = cy - 92 + 15 * i
        for s in (-1, 1):
            cai, fim = 20 + 2.6 * i, .16 if i < 6 else .30 + .16 * (i - 6)
            p = [(cx + s * 8, z), (cx + s * w * .62, z - 7), (cx + s * w, z + cai * .35), (cx + s * w * .80, z + cai * .86), (cx + s * w * fim, z + cai)]
            risco(curva(p), 1.9, 1.5)
            risco(curva([(a + s * (0 if j in (0, 4) else -1.5), b + (3.6 if j < 4 else 1.5)) for j, (a, b) in enumerate(p)]), 1.2, .9)
    risco(curva([(cx - 3, cy - 72), (cx - 5, cy - 40), (cx - 4, cy + 2), (cx, cy + 18), (cx + 4, cy + 2), (cx + 5, cy - 40), (cx + 3, cy - 72)]), 1.6)
    for s in (-1, 1):                                                        # clavículas
        risco(curva([(cx + s * 4, cy - 100), (cx + s * 24, cy - 109), (cx + s * 46, cy - 102), (cx + s * 62, cy - 108)]), 3.2, 2.2)
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(k * .22)), np.float32) / 255
    i = np.clip(((FOLHA_H - y) * k).astype(int), 0, m.shape[0] - 1)
    j = np.clip(((Lp - u) * k).astype(int), 0, m.shape[1] - 1)
    return (.5 - m[i, j]) * 1.2


def texto(x, y, topo, lado):
    """Uma folha de riscos de pena em duas colunas, sem letra nenhuma: distância ao traço, a capitular e a barra de rubrica. `x` da esquerda para a direita."""
    import niveis_b as NB
    larg, alt_c, vao, passo, alt = 76.0, 246.0, 13.0, 14.3, 12.5
    ink = np.full(len(x), 99.0, np.float32)
    rub, ramo = np.zeros(len(x), np.float32), np.zeros(len(x), np.float32)
    sorte = np.random.default_rng(71)
    n = int(alt_c // passo)
    for col in (0, 1):
        q = x - col * (larg + vao)
        i = np.floor((topo - y) / passo)
        v = passo - np.mod(topo - y, passo) - 2.0
        comp = np.r_[sorte.uniform(.55, 1.0, n), 0, 0]
        comp[-3 if sorte.random() < .5 else -4] *= .6
        ii = np.clip(i, 0, n).astype(int)
        recuo = np.where((ii < 2) & (col == 0), 27.0, 0.0)                   # espaço da letra grande
        k = 22 / alt
        d = NB.escrita((q + 311 * ii + 977 * col) * k, v * k, 9000.0, 40 + col + 7 * lado, 22, 4.0) / k
        ink = np.minimum(ink, np.where((i >= 0) & (i < n) & (q > recuo) & (q < larg * comp[ii]), d, 99))
        if col == 0:                                                         # capitular: caixa de rubrica com um ramo, não é letra
            by = topo - y
            rub = NB.faixa(q, 0, 24) * NB.faixa(by, 0, 26) * .92
            ramo = .9 * NB.trepadeira(by * 1.7 + 8, q * 1.7, 41, None, 5, passo=15) * NB.faixa(q, 2, 22) * NB.faixa(by, 2, 24)
            rub = np.maximum(rub, NB.faixa(q, -6.0, -3.2) * NB.faixa(by, 0, alt_c * .52))
    return ink, rub, ramo


def dobra_acesa(g):
    """Cor linear da luz em cada ponto das folhas: a linha na costura e o que ela derrama pelas duas páginas."""
    import texturas as T
    sd = T.suave_degrau
    K, P = campos_do_livro(g)
    u, y, lado = K[:, 0], P[:, 1], np.sign(P[:, 0])
    meio = sd(156, 136, np.abs(y))
    viva = .55 + .9 * T.ruido3(np.stack([lado * u * 1.6, y * .5, 0 * u], 1).astype(np.float32) / 1000, .030, 1575, 3)      # a tinta junta-se na costura, aos fios
    linha = np.exp(-(np.maximum(u - 2.2, 0) / (2.4 + 4.2 * (viva - .55))) ** 2) * meio
    perto = np.exp(-np.maximum(u - 3, 0) / 9)
    longe = np.exp(-np.maximum(u - 3, 0) / 26)
    v, nucleo = T.lin_hex(VERDE), T.lin_hex("#8FFFE0")
    cor = (v[None] + (nucleo - v)[None] * (.5 * linha ** 3)[:, None]) * linha[:, None]
    return np.maximum(cor, v[None] * ((.34 * perto + .13 * longe) * meio * viva)[:, None]).astype(np.float32), linha.astype(np.float32), (longe * meio).astype(np.float32)


def papel(g, p, pal):
    """Folha velha: nuvens, fibra, beiras encardidas; filete, texto à direita, costelas à esquerda, dobra acesa."""
    import niveis_b as NB
    import texturas as T
    sd, L = T.suave_degrau, T.lin_hex
    K, P = campos_do_livro(g)
    u, y = K[:, 0], K[:, 1]
    lado = np.where(g["nome"] == "folha", np.sign(P[:, 0]), 0)
    Lp = largura_da_folha()
    pos = np.stack([u * np.sign(P[:, 0]) + 900 * np.sign(P[:, 0]), y, 0 * u], 1).astype(np.float32) / 1000
    r1, r2, r3 = T.ruido3(pos, .070, 1571, 4), T.ruido3(pos, .012, 1572, 3), T.ruido3(pos * np.array([1, 2.4, 1], np.float32), .0024, 1573, 2)
    d = np.minimum(np.minimum(y, FOLHA_H - y), Lp - u)
    beira = d + 7 * (r2 - .5) + 5 * (r1 - .5)
    cor = L(PAPEL)[None] * (p["claro"] * (1 + .34 * (r1 - .5) + .22 * (r2 - .5) + .12 * (r3 - .5)))[:, None]

    def por(cor, k, hexa):
        k = np.clip(k, 0, 1)[:, None]
        return cor * (1 - k) + L(hexa)[None] * (1 + .25 * (r2 - .5) + .15 * (r1 - .5))[:, None] * k
    cor = por(cor, .55 * sd(17, 0, beira), BORDO)
    cor = por(cor, .45 * sd(6, -1, beira), "#4A3620")
    cor = por(cor, .16 * sd(.60, .76, r1), BORDO)                            # nódoas largas
    cor = por(cor, NB.faixa(d, 19.5, 25) * sd(20, 24, u) * (lado != 0) * .92, "#33363B")               # filete preto, medido das três beiras de fora
    ink = np.full(len(u), 99.0, np.float32)
    m = lado < 0
    ink[m] = np.where(d[m] > 27, ossada(u[m], y[m]), 99)
    m = lado > 0
    x0 = Lp - 26 - 12 - 2 * 76 - 13
    t, rub, ramo = texto(u[m] - x0, y[m], (FOLHA_H + 246) / 2, 1)
    ink[m] = t
    r_ = np.zeros((2, len(u)), np.float32)
    r_[:, m] = rub, ramo
    cor = por(cor, r_[0], RUBRICA)
    cor = por(cor, r_[1], PAPEL)
    risco = sd(.35, -.30, ink + .5 * (r2 - .5))
    cor = por(cor, .93 * risco, TINTA)
    cor *= (1 - .50 * sd(34, 6, u) * (1 - .3 * r2))[:, None]                 # sombra funda junto da costura
    cor *= (.45 + .55 * g["ao"])[:, None]
    _, linha, longe = dobra_acesa(g)
    aceso = np.clip(.42 * longe, 0, 1)[:, None]                              # a luz pintada no papel: ele devolve verde-água
    cor = cor * (1 - aceso) + cor * np.array([.55, 1.45, 1.20], np.float32)[None] * aceso
    cor = cor * (1 - linha[:, None]) + .30 * L(VERDE)[None] * linha[:, None]
    return dict(cor=np.clip(cor, 0, 1).astype(np.float32), rug=np.clip(.80 + .12 * (r2 - .5) - .15 * risco, .4, .97).astype(np.float32), met=np.zeros(len(u), np.float32),
                h=(.10 * r3 + .30 * r2 - .10 * risco).astype(np.float32))


def corte_das_folhas(g, p, pal):
    """O corte: folha sobre folha, umas mais fora e claras, outras dentro e escuras; maços que se separam e sujidade de dedos."""
    import texturas as T
    sd, L = T.suave_degrau, T.lin_hex
    s, h, _ = campos_do_livro(g)[0].T
    q = np.stack([s * .03, h, 0 * s], 1).astype(np.float32) / 1000
    onda = T.ruido3(np.stack([s, 0 * s, 0 * s], 1).astype(np.float32) / 1000, .07, 1561, 2) - .5
    q[:, 1] += .004 * onda
    r1, r2, r3 = T.ruido3(q, .0026, 1562, 2), T.ruido3(q, .0085, 1563, 2), T.ruido3(np.stack([s, h * 1.5, 0 * s], 1).astype(np.float32) / 1000, .05, 1564, 4)
    folha = sd(.28, .68, r1)
    maco_ = sd(.40, .30, r2)
    k = (.16 + .62 * folha * (.55 + .75 * r2)) * (1 - .60 * maco_)
    c = (L(BORDO)[None] * .40 + L(PAPEL)[None] * .60) * k[:, None] * (1 - .62 * sd(.42, .70, r3))[:, None]
    c = c * (1 - .55 * sd(5, 0, h))[:, None] * (.40 + .60 * g["ao"])[:, None]
    return dict(cor=np.clip(c, 0, 1).astype(np.float32), rug=np.full(len(s), .88, np.float32), met=np.zeros(len(s), np.float32), h=(.8 * folha + .5 * r2 - .6 * maco_).astype(np.float32))


def couro_da_capa(g, p, pal):
    """Couro castanho com dois filetes a frio na capa; lombada e tira mais usadas."""
    import pintura as PT
    import texturas as T
    sd, L = T.suave_degrau, T.lin_hex
    r = PT.couro(g, p, pal)
    K, _ = campos_do_livro(g)
    a, y, t = K.T
    capa_ = (g["nome"] == "tabua") & (np.abs(t) < 1)
    sulco, labio = np.zeros(len(a)), np.zeros(len(a))
    for d, w in ((30, 1.7), (36, 1.1)):
        q = np.minimum(np.minimum(COMP - d - a, a - (d - 14)), H - d - np.abs(y))
        sulco = np.maximum(sulco, sd(w + .5, w - .5, np.abs(q)))
        labio = np.maximum(labio, np.exp(-((np.abs(q) - w - 1.1) / .8) ** 2))
    sulco, labio = sulco * capa_, labio * capa_
    c = r["cor"] * (1 - .62 * sulco)[:, None]
    c = c * (1 - .30 * labio[:, None]) + L("#A0663F")[None] * .30 * labio[:, None]
    r["cor"], r["h"] = c.astype(np.float32), (r["h"] - .8 * sulco).astype(np.float32)
    return r


def ferro(g, p, pal):
    """Ferro de forja: martelo, carepa, um fio de ferrugem na junta; as quinas gastas claras. O reflexo vai pintado, porque no jogo não há o que refletir."""
    import texturas as T
    sd, L = T.suave_degrau, T.lin_hex
    pos = g["pos"]
    K, _ = campos_do_livro(g)
    m1, m2, m3 = T.ruido3(pos, .045, 1581, 3), T.ruido3(pos, .011, 1582, 3), T.ruido3(pos, .0030, 1583, 2)
    d1, _, cel = T.voronoi3(pos + .003 * (m3[:, None] - .5), .0095, 1584)
    c = L(FERRO)[None] * (p["claro"] * (1 + .65 * (m2 - .5) + .55 * (m1 - .5) + .35 * (cel - .5)))[:, None]
    c = c * (1 - .45 * sd(.52, .64, .6 * m1 + .4 * m2))[:, None]
    quina = np.clip(np.exp(-(g["viva"] / .0011) ** 1.4) * (.35 + .9 * m2) + .4 * sd(.55, .95, g["quina"]), 0, 1)
    lombo = np.zeros(len(pos))
    if p["fio"]:                                                             # o lombo do friso apanha a luz a todo o comprimento
        f = np.minimum(np.abs(K[:, 0] - COMP - 1), np.abs(np.abs(K[:, 1]) - H - 1)) if (g["nome"] == "friso").any() else 9
        lombo = np.exp(-(f / 1.0) ** 2) * (g["nome"] == "friso") * (.35 + .9 * m2)
    brilho = np.clip(.75 * lombo + .12 * sd(.55, .75, m2 + .2 * (cel - .5)), 0, 1)
    c = c * (1 - .60 * brilho[:, None]) + L("#A3ACB6")[None] * .60 * brilho[:, None]
    c = c * (1 - .62 * quina[:, None]) + L("#98A0A9")[None] * .62 * quina[:, None]
    fresta = np.clip(.8 * sd(.55, .15, g["ao"]) + .7 * np.exp(-(g["junta"] / .0024) ** 1.3) + .4 * g["cav"], 0, 1) * (1 - .6 * quina)
    c = c * (1 - .72 * fresta[:, None])
    ferrugem = np.clip(fresta * sd(.50, .66, m2) + .35 * sd(.64, .74, m1), 0, 1)
    c = c * (1 - .45 * ferrugem[:, None]) + L("#4A2C1C")[None] * .45 * ferrugem[:, None]
    c = c * (.42 + .58 * g["ao"])[:, None]
    return dict(cor=np.clip(c, 0, 1).astype(np.float32), rug=np.clip(p["rug"] + .22 * (m2 - .5) + .25 * fresta - .08 * quina, .25, .9).astype(np.float32),
                met=np.full(len(pos), CHAPA, np.float32), h=(.40 * np.clip(d1 / .6, 0, 1) + .30 * m2).astype(np.float32))


@contextlib.contextmanager
def _pintura(PT, pal):
    """Empresta o pintor dos kits com a paleta e as superfícies do livro; devolve tudo no fim."""
    import materiais as MAT
    import pintura_b as PB
    guarda = PT.NIVEIS[1], PT.json, PT._campos

    def campos(c, cfg, guia, luzes, solidos, sup):
        g = guarda[2](c, cfg, guia, luzes, solidos, sup)
        g.update({"caj_" + k: v for k, v in MAT._caj(c).items()})
        PB.anotar(c, g, sup)
        return g
    sup = PB.anotando({
        "folha": (papel, dict(claro=.70)),
        "corte": (corte_das_folhas, {}),
        "capa": (couro_da_capa, dict(cor="capa", uso="#8F5A3A", beira="#99623C", sujo="#24130C", rug=.70, corte=1.4, claro=.95, gasto=.22)),
        "friso": (ferro, dict(claro=.30, rug=.46, fio=True)),
        "ferro": (ferro, dict(claro=.60, rug=.36, fio=False)),
    })
    PT.NIVEIS[1] = dict(superficie=sup, derrama=None, teto="#FFFFFF", especular=.25, nitido=("folha",))

    def ler(txt):
        d = json.loads(txt)
        return {"niveis": [{"paleta": pal}]} if isinstance(d, dict) and "niveis" in d else d
    PT._campos, PT.json = campos, types.SimpleNamespace(loads=ler, dumps=json.dumps)
    try:
        yield
    finally:
        PT.NIVEIS[1], PT.json, PT._campos = guarda


def na_tpose(arm):
    """Matriz (Blender) que leva o livro, em metros, à mão esquerda na T-pose."""
    from mathutils import Matrix
    return arm.matrix_world @ arm.data.bones[OSSO].matrix_local @ Matrix(NO_OSSO.tolist())


def gerar(base, saida=None, campos=None, cru=False):
    """Cena, mão, acabamento, pintura e exportação, como na varinha.py, mas preso na mão esquerda."""
    import bpy
    import comum as C
    import kits as K
    import pintura as PT
    import pintura_b as PB
    bpy.ops.wm.open_mainfile(filepath=base)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    if arm.animation_data:
        arm.animation_data.action = None
    K.H.pose_descanso(arm)
    bpy.context.view_layer.update()
    por, pal = K.separar(), paleta()
    ctx = C.Contexto(arm, por, {"niveis": [{"paleta": pal}]}, 1)
    obs = modelar({k: ctx.mat(k) for k in ("folha", "corte", "capa", "friso", "ferro")})
    ctx.posar()
    M = na_tpose(arm)
    for o in obs:
        C.transformar(o, M)
        K.H.prender(o, arm, OSSO)
    C.V.ao_raios(obs, [], n=12)
    C.acabar(obs, 1)
    print("[grimorio]", {o.name: K.tris(o) for o in obs}, "=", sum(map(K.tris, obs)))
    pasta = pathlib.Path(saida).resolve() if saida else AQUI / "glb"
    if not cru:
        with _pintura(PT, pal):
            obs = PT.pintar_kit("arma", 1, obs)
        obs[0].data.materials[0].name = "kit1_grimorio"
        PB.gravar(NOME, pasta, campos)
    ob = K.juntar(obs, NOME)
    ob.data.validate(verbose=True)
    print("[grimorio]", K.tris(ob), "triângulos,", K.exportar([ob], arm, pasta / f"{NOME}.glb", cor=cru) // 1024, "kB")


# ==========================================================================
# Luz: a imagem leva a cor; o material só leva a força
# ==========================================================================
def tela(campos):
    import niveis_b as NB
    t = NB.Tela(campos, NOME)
    q = t.e("folha")
    t.luz = np.zeros((t.n, 3), np.float32)
    t.luz[q] = dobra_acesa({k: t.g[k][q] for k in ("caj_c", "caj_p")})[0]
    return t


def imagem_da_luz(t):
    """A luz no atlas: cada texel vazio a até 2 texels copia o vizinho mais perto; mais longe fica apagado, senão uma ilha fina ao lado da folha apanhava verde."""
    from scipy.ndimage import distance_transform_edt
    im = np.zeros(t.mask.shape + (3,), np.float32)
    im[t.mask] = t.luz
    longe, (i, j) = distance_transform_edt(~t.mask, return_indices=True)
    return im[i, j] * (longe < 2.5)[..., None]


def _jpg(a, q=92, vira=False):
    """Sem reduzir a cor: com ela a meio, o verde da dobra escorria para as ilhas vizinhas do atlas."""
    import io

    from PIL import Image
    b = io.BytesIO()
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    Image.fromarray(a[::-1] if vira else a).save(b, "JPEG", quality=q, subsampling=0)
    return b.getvalue()


def por_luz(caminho, jpg, forca=FORCA):
    """Põe a imagem de luz no material, já acesa."""
    import glb_b as G
    GA.por_luz(caminho, jpg)
    j, dados = G.abrir(caminho)
    m = j["materials"][0]
    m["emissiveFactor"] = [1.0, 1.0, 1.0]
    m["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"] = forca
    j["images"][j["textures"][m["emissiveTexture"]["index"]]["source"]]["name"] = "arma_grimorio_luz"
    G.gravar(caminho, j, dados)


# ==========================================================================
# Leve: as mesmas peças com menos passos, feitas de novo e não reduzidas
# ==========================================================================
DENS = dict(folha=1.0, solta=.25, corte=.45, tabua=.30, lombada=.32, nervo=.32, tira=.32, friso=.42, canto=.50, bossa=.30, trinco=.32, fecho=.55, gonzo=.4, elo=.40)
JUNTO = dict(frente="corte", fundo="corte", cravo="canto")                  # peças que se leem uma pela outra: as beiras coladas, os cravos pintados


def do_desenho(campos):
    """Matriz (4, 3) que leva os mm do livro à T-pose, tirada dos campos da pintura."""
    z = np.load(pathlib.Path(campos) / f"{NOME}.npz")
    q = np.random.default_rng(1).choice(len(z["g_pos"]), 4000)
    return np.linalg.lstsq(np.c_[z["g_caj_p"][q] - (0, 0, Z), np.ones(len(q))], z["g_pos"][q], rcond=None)[0]


def malha_leve(m, campos):
    import leve_malha as M
    P, F, g, n = [], [], [], 0
    for nome, _, V, f, _ in pecas(True):
        P.append(V), F.append(f + n), g.append(np.full(len(f), NOMES.index(nome)))
        n += len(V)
    P, F = np.vstack(P), np.concatenate(F)
    A = do_desenho(campos)
    if np.linalg.det(A[:3]) < 0:
        F = F[:, ::-1]
    r = M.Malha(np.c_[P, np.ones(len(P))] @ A, F, np.repeat(m.W[m.F[0, 0]][None], len(P), 0))
    r.g = np.concatenate(g)
    return r


def fazer_leve(a):
    import leve as L
    import leve_b as LB
    import leve_malha as M
    L.TRAB = a.trab or L.TRAB
    LB.guardar_receita(a.receitas)
    LB.ATUAL[0] = "arma_grimorio"
    pasta = pathlib.Path(a.saida) if a.saida else L.LEVE
    g = M.Glb(L.CHEIA / f"{NOME}.glb")
    m = g.malha()
    grupo = [NOMES.index(JUNTO.get(k, k)) for k in NOMES]
    m.g = np.array([grupo[NOMES.index(x)] for x in LB.nomes_das_faces(m, a.campos, NOME)])
    b = malha_leve(m, a.campos)
    b.g = np.array(grupo)[b.g]
    dens = np.array([DENS.get(k, 0) for k in NOMES])[b.g]
    print("[grimorio] leve", len(b.F), {k: int((b.g == i).sum()) for i, k in enumerate(NOMES)})
    print("[grimorio] leve", L.terminar(g, m, b, dens, None, pasta / f"{NOME}.glb", NOME, 512, especular=.25, q=(90, 82, 80, 86)))


def luz_da_leve(a):
    """A imagem de luz da cheia passada para a UV da leve."""
    import pickle

    import glb_b as G
    import leve as L
    import leve_malha as M
    import leve_textura as X
    import niveis_b as NB
    from scipy import ndimage as ndi
    g = M.Glb(L.CHEIA / f"{NOME}.glb")
    ic = g.j["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    t = tela(a.campos)
    receita = pickle.loads((a.receitas / "arma_grimorio.pkl").read_bytes())
    luz = NB.assar(receita, g, {ic: G.srgb(imagem_da_luz(t)).astype(np.float32)})["cor"]
    cheio = ndi.binary_dilation(X._raster(receita[2], len(luz))[0] >= 0, iterations=2)
    luz = np.where(cheio[..., None], luz, 0)
    por_luz((pathlib.Path(a.saida) if a.saida else L.LEVE) / f"{NOME}.glb", _jpg(G.srgb(luz), vira=True))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base")
    ap.add_argument("--saida")
    ap.add_argument("--campos")
    ap.add_argument("--receitas", type=pathlib.Path)
    ap.add_argument("--leve", action="store_true")
    ap.add_argument("--trab", type=pathlib.Path)
    ap.add_argument("--cru", action="store_true", help="sem pintura, para ver a forma")
    a_ = ap.parse_args()
    if a_.base:
        gerar(a_.base, a_.saida, a_.campos, a_.cru)
        if a_.campos and not a_.cru:
            t_ = tela(a_.campos)
            por_luz((pathlib.Path(a_.saida) if a_.saida else AQUI / "glb") / f"{NOME}.glb", _jpg(imagem_da_luz(t_) ** (1 / 2.2)))
    if a_.leve:
        fazer_leve(a_)
        luz_da_leve(a_)
