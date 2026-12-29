"""As peças da Bruxa do Fogo, por encaixe. Medidas em metros, no descanso do modelo.

corpo: cabeça, cabelo, trança, antebraços e mãos | peito_t1: casaco, gola, painel, fechos, ombreira, cinto, fivela
bracos_t1: mangas, cabeça da manga, canhões      | pernas_t1: saia e calças | pes_t1: botas e correias
"""
import math

import numpy as np

import fina as Fi
from mathutils import Vector
from scipy.spatial import cKDTree
from mathutils.bvhtree import BVHTree

from campo import liso
from cavalo import unit
from esqueleto import A3, SEGUE_OMBRO, giro  # noqa: F401
import parte
from parte import Parte, do_corpo, grade, para_fora, reduz, vs


def _fina(m):
    return m[0], m[1]


def rija(osso):
    return {osso: 1.0}


# --------------------------------------------------------------------------
# Corpo
# --------------------------------------------------------------------------
def cabeca(e):
    """Cabeça e pescoço; os olhos são duas calotas à parte."""
    V, N, F, _, (Vo, Fo, iris) = Fi.pele()
    c = V[F].mean(1)
    q = (np.abs(c[:, 0]) < .105) & (c[:, 2] > 1.425) & ((np.hypot(c[:, 0], c[:, 1] + .034) < .125) | (c[:, 1] < -.05))
    q &= (c[:, 2] < 1.66) | (_linha(c) < .020)                         # debaixo do cabelo não há pele
    us, inv = np.unique(F[q], return_inverse=True)
    X, G = V[us], inv.reshape(-1, 3)
    # guarda: olhos, boca e nariz primeiro, depois o contorno da cara; pescoço e nuca com pouco
    z, ax, y = X[:, 2], np.abs(X[:, 0]), X[:, 1]
    olho = np.exp(-(((ax - .032) / .022) ** 2 + ((z - 1.634) / .015) ** 2)) * (y < -.09)
    boca = np.exp(-((X[:, 0] / .030) ** 2 + ((z - 1.581) / .014) ** 2)) * (y < -.09)
    nariz = np.exp(-((X[:, 0] / .020) ** 2 + ((z - 1.608) / .018) ** 2)) * (y < -.09)
    g = np.clip(.30 + .70 * np.maximum(np.maximum(olho, boca), nariz) + .18 * liso(-.05, -.09, y) - .22 * liso(1.52, 1.50, z), 0, .93)
    P, T = reduz(X, G, vs(3240, 1050), g)
    r = [Parte("cabeca", "corpo", "pele", P, T, do_corpo(e, P, 4, .008), (V[us], N[us]), 75)]
    for k, l in ((1, "E"), (-1, "D")):
        m = (Vo[Fo].mean(1)[:, 0] * k > 0) & (Vo[Fo].mean(1)[:, 1] < np.median(Vo[:, 1]) + .003)
        P, T = reduz(Vo, Fo[m], vs(48, 14))
        r.append(Parte("olho_" + l, "corpo", "olhos", P, T, rija("Head"), None, 80))
    return r


def _linha(P):
    """Altura (m) acima da linha do cabelo."""
    import cabelo as H
    return H.linha_do_cabelo(P * 1000 - [0, 0, 48.]) / 1000


def cabelo(e):
    """Casco puxado para trás em faixas que vão da linha do cabelo à nuca, com os sulcos do pente na malha."""
    import cabelo as H
    X = Fi.fios().astype(float)
    pts = X[:, 4:23].reshape(-1, 3)
    nc, m = vs(48, 24), vs(15, 8)
    # linha do cabelo à volta da cabeça, em ângulo a partir da testa
    x = np.linspace(-1, 1, 2001)                                       # colunas mais juntas à frente
    d_ = np.cumsum(1 + 1.3 * liso(.62, .40, np.abs(x)))
    f = np.interp((np.arange(nc) + .5) / nc, (d_ - d_[0]) / (d_[-1] - d_[0]), x) * 180
    fr = np.radians(f)
    ze = np.interp(np.abs(f), [0, 22, 38, 52, 66, 78, 96, 112, 130, 180], [1646, 1647, 1642, 1631, 1614, 1586, 1599, 1580, 1528, 1508])
    # bico suave ao meio, entradas nas têmporas, e madeixas que acabam a alturas desiguais
    rg = np.random.default_rng(5)
    ze = ze - 6.5 * np.exp(-(f / 9) ** 2) + 5.5 * np.exp(-((np.abs(f) - 34) / 9) ** 2) - 9 * np.exp(-((np.abs(f) - 59) / 12) ** 2) - 2.5 * liso(60, 30, np.abs(f))
    ze = ze + (np.where(np.arange(nc) % 2, 1, -1) * rg.uniform(.8, 2.8, nc) + rg.uniform(-1.5, 1.5, nc)) * liso(100, 70, np.abs(f)) * vs(1, .6)
    pe = Fi.Pele(14)
    a = []
    for q, z in zip(fr, ze):                                          # ponto da pele nesse ângulo e altura
        r = np.linspace(30, 130, 200)
        P = np.stack([np.sin(q) * r, -40 - np.cos(q) * r, 0 * r + z], 1)
        h = pe.h(P.astype(np.float32))
        a.append(P[min(np.argmax(h > 0), 199)])
    a = np.array(a)
    u0, g = unit(a - H.CENTRO), unit(Fi.NUCA - H.CENTRO)
    fw = liso(105, 20, np.abs(f))[:, None]                             # à frente passa por cima da cabeça; aos lados, por cima da orelha
    me = (1 - fw) * unit(u0 * .8 + g[None] * .8 + A3(0, .1, .75)[None]) + fw * np.c_[np.sin(fr) * 1.15, 0 * fr + .10, 0 * fr + 1.25]
    t = np.linspace(0, 1, m) ** 1.12
    tt = t[None, :, None]
    D = unit((1 - tt) ** 2 * u0[:, None] + 2 * tt * (1 - tt) * me[:, None] + tt ** 2 * g[None, None])
    R = Fi._raios(D.reshape(-1, 3), H.CENTRO, pts).reshape(nc, m)
    sulco = np.where(np.arange(nc) % 2 == 0, vs(.8, 0), vs(-1.0, 0))[:, None] * np.sin(np.clip(t * 1.3, 0, 1) * math.pi * .5)[None]
    V = H.CENTRO + D * (R + sulco)[..., None]
    # a raiz entra um nada na pele do próprio modelo e o casco sobe devagar: sem degrau
    ca = cabeca(e)[0]
    ca = BVHTree.FromPolygons(((ca.V - [0, 0, .048]) * 1000).tolist(), ca.F.tolist())
    r1 = np.linalg.norm(V - H.CENTRO, axis=-1)
    for i in range(6):
        for j in range(nc):
            d = ca.ray_cast(Vector(H.CENTRO + D[j, i] * 170), Vector(-D[j, i]))[3]
            pele_ = 170 - d if d is not None else 0
            if i == 0:
                r0 = np.linalg.norm(a[j] - H.CENTRO)
                r1[j, 0] = pele_ - .2 if abs(pele_ - r0) < 6 else r0 - (5 if abs(f[j]) < 105 else 1.5)       # atrás da orelha não há pele por baixo
                continue
            k = liso(0, vs(.42, .55), t[i])
            if pele_ > r1[j, i] - 25:
                r1[j, i] = max(min(r1[j, i], pele_ + vs(.8, 1.5) + 6 * k) * (1 - k) + k * r1[j, i], pele_ + vs(.8, 1.5))
    base = r1.copy()
    for _ in range(4):                                                # a meio das faces a pele não pode furar o casco
        for i in range(vs(4, 3)):
            for j in range(nc):
                k = (j + 1) % nc
                for w in ((.5, 0), (.5, .5), (.25, .5), (.75, 0), (.25, 0)):
                    p = (1 - w[0]) * ((1 - w[1]) * D[j, i] * r1[j, i] + w[1] * D[k, i] * r1[k, i]) + w[0] * ((1 - w[1]) * D[j, i + 1] * r1[j, i + 1] + w[1] * D[k, i + 1] * r1[k, i + 1])
                    y = np.linalg.norm(p)
                    d = ca.ray_cast(Vector(H.CENTRO + p / y * 170), Vector(-p / y))[3]
                    fura = 170 - d + .35 - y if d is not None else 0
                    if 0 < fura < 6 and abs(f[j]) < 64:
                        for c in (j, k) if w[1] else (j,):
                            r1[c, i] = min(r1[c, i] + .6 * fura, base[c, i] + vs(.25, (.15, 1.8, 2.4, 2.4)[i]))
                            r1[c, i + 1] = min(r1[c, i + 1] + .6 * fura, base[c, i + 1] + vs(4, 2.4))
    V = H.CENTRO + D * r1[..., None]
    F = grade(nc, m)
    F = np.concatenate([F, np.stack([(nc - 1) * m + np.arange(m - 1), (nc - 1) * m + np.arange(1, m), np.arange(1, m), np.arange(m - 1)], 1)])
    V = V.reshape(-1, 3)
    # planta: cada faixa a direito, da raiz à nuca
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V.reshape(nc, m, 3).mean(0), axis=0), axis=1))]
    U = np.stack([np.repeat(np.arange(nc + 1)[:, None] * 11.0, m, 1), np.repeat(np.linspace(0, 190, m)[None], nc + 1, 0)], -1).reshape(-1, 2)
    del L
    Fu = F.copy()
    Fu[-(m - 1):, 2:] += nc * m
    T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
    Tu = np.concatenate([Fu[:, [0, 1, 2]], Fu[:, [0, 2, 3]]])
    vira = np.einsum("ij,ij->i", np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), V[T].mean(1) - H.CENTRO) < 0
    T[vira], Tu[vira] = T[vira][:, ::-1], Tu[vira][:, ::-1]
    r = [Parte("cabelo", "corpo", "cabelo", V / 1000 + [0, 0, .048], T, rija("Head"), None, 80, U[Tu] / 1000)]
    # à frente, tiras curtas que nascem na pele, abaixo da linha, e entram no casco penteadas para trás
    casco = BVHTree.FromPolygons(V.tolist(), T.tolist())
    cara = cabeca(e)[0]
    cara = BVHTree.FromPolygons(((cara.V - [0, 0, .048]) * 1000).tolist(), cara.F.tolist())

    def raio(b, o):
        d = [b.ray_cast(Vector(H.CENTRO + x * 170), Vector(-x))[3] for x in o]
        return np.array([170 - y if y is not None else 0 for y in d])
    for i, (g_, antes, depois, foge, larg) in enumerate(vs(TIRAS, TIRAS[1:10:2])):
        k = int(np.argmin(np.abs(f - g_)))
        s = np.linspace(0, 1, vs(5, 4))
        c0, c1 = H.CENTRO + D[k, 0] * r1[k, 0], H.CENTRO + D[k, vs(4, 2)] * r1[k, vs(4, 2)]
        w = unit(c1 - c0)
        x = c0 + w * (-antes + s * (antes + depois))[:, None] + np.cross(w, D[k, 0]) * (foge * (1 - s) ** 2)[:, None]
        o = unit(x - H.CENTRO)
        rc, rs = raio(cara, o), raio(casco, o)
        alto = np.maximum(rc + np.interp(s, [0, .3, 1], [.02, .25, .5]), rs + np.interp(s, [0, .5, .8, 1], [.05, .25, .1, -1.2]))
        r.append(tira(f"madeixa_{i}", H.CENTRO + o * alto[:, None], o, np.interp(s, [0, .35, 1], [.12, 1, .8]) * larg, i * .013))
    # e uns fios curtos fora do contorno, só na cheia
    for i, (g_, j, para, sobe_) in enumerate(vs(FIOS_SOLTOS, ())):
        k = int(np.argmin(np.abs(f - g_)))
        s = np.linspace(0, 1, 5)
        c0 = H.CENTRO + D[k, j] * (r1[k, j] - .8)
        x = c0 + D[k, j] * (sobe_ * np.sin(s * 1.9))[:, None] + A3(*para) * (s ** 1.3)[:, None]
        r.append(tira(f"madeixa_{20 + i}", x, np.tile(A3(0, -1, .35), (5, 1)), np.interp(s, [0, .5, 1], [.7, .55, .1]), i * .017))
    return r


# ângulo a partir da testa, quanto desce na pele, quanto entra no casco e quanto foge para o lado (mm), meia largura (mm)
TIRAS = ((-13, 2, 24, -17, 1.2), (5, 3, 26, 18, .9), (12, 2, 21, 24, 1.3), (29, 8, 26, 14, .9), (43, 3, 24, 23, 1.4), (58, 8, 28, 21, 1.0), (-21, 5, 21, -22, .9), (-38, 3, 27, -16, 1.3), (-44, 8, 24, -23, .9), (-60, 5, 27, -20, 1.2))
# ângulo, fila do casco, para onde foge (mm), quanto levanta (mm)
FIOS_SOLTOS = ((-58, 6, (-20, 6, 4), 8), (-40, 7, (-15, 12, 2), 7), (52, 6, (19, 8, 3), 8), (38, 8, (14, 14, -1), 6), (8, 7, (8, 10, 2), 9))


def tira(nome, p, n, larg, u0):
    """Fita chata de cabelo (mm do conceito), com a luz da superfície em que assenta."""
    b = unit(np.cross(unit(np.gradient(p, axis=0)), n)) * larg[:, None]
    V = np.stack([p - b, p + b], 1).reshape(-1, 3) / 1000 + [0, 0, .048]
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    U = np.stack([(np.c_[-larg, larg]).ravel() / 1000 + u0, np.repeat(s_, 2) / 1000], -1)
    F = grade(len(p), 2)
    q = Parte(nome, "corpo", "cabelo", V, F, rija("Head"), None, 80, U[F])
    m = np.repeat(unit(n), 2, 0)
    d = cKDTree(V).query(q.V)[1]
    q.N = m[d][q.F]
    if (np.cross(q.V[q.F[:, 1]] - q.V[q.F[:, 0]], q.V[q.F[:, 2]] - q.V[q.F[:, 0]]) * q.N[:, 0]).sum() < 0:
        q.F, q.N, q.T = q.F[:, ::-1], q.N[:, ::-1], q.T[:, ::-1]
    return q


def fita(nome, enc, cor, p, n, larg, W, grossa=.0012):
    """Mecha em telha: três fios ao comprido, o do meio levantado."""
    t = unit(np.gradient(p, axis=0))
    b = unit(np.cross(t, n))
    V = np.stack([p - b * larg[:, None], p + n * grossa, p + b * larg[:, None]], 1).reshape(-1, 3)
    F = grade(len(p), 3)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    U = np.stack([np.tile([-1, 0, 1], len(p)) * larg.max(), np.repeat(s, 3)], -1)
    return Parte(nome, enc, cor, V, F, W, None, 80, U[F])


CAMINHO = [(0, 34, 1541), (0, 66, 1524), (0, 94, 1486), (3, 96, 1420), (3, 78, 1370), (-3, 80, 1290), (4, 88, 1200), (0, 92, 1110), (3, 94, 1034)]


def caminho_da_tranca(passo=.002):
    from base import curva
    pe = Fi.Pele(70)
    c = np.array(CAMINHO, float)
    q, _ = pe.assenta(c[3:], 47.0)
    c[3:] = q
    return curva(c, 2.0) / 1000 + [0, 0, .048]


def tranca(e):
    """Três mechas de verdade, cruzadas; atilho de couro e pincel queimado."""
    c = caminho_da_tranca()
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    L = s[-1]
    passo = vs(.100, .118)
    k, lados = int(L / passo * vs(8, 6.0)) + 1, vs(7, 5)
    u = np.linspace(0, L, k)
    c = np.stack([np.interp(u, s, c[:, j]) for j in range(3)], 1)
    T = unit(np.gradient(c, axis=0))
    N = np.repeat(A3(0, 1, 0)[None], k, 0)
    N = unit(N - T * (N * T).sum(1, keepdims=True))
    Bi = np.cross(T, N)
    R = np.interp(u / L, [0, .5, 1], [.041, .035, .027]) * np.interp(u / L, [0, .05], [.72, 1])
    r = []
    for j in range(3):
        f = 2 * math.pi * (u / passo) + j * 2 * math.pi / 3
        m = c + Bi * (.54 * np.sin(f) * R)[:, None] + N * (.34 * np.sin(2 * f) * R)[:, None]
        tm = unit(np.gradient(m, axis=0))
        n1 = unit(N - tm * (N * tm).sum(1, keepdims=True))
        b1 = np.cross(tm, n1)
        q = np.arange(lados) * 2 * math.pi / lados + math.pi / 2
        V = m[:, None] + b1[:, None] * (np.cos(q)[None] * (R * .56)[:, None])[..., None] + n1[:, None] * (np.sin(q)[None] * (R * .44)[:, None])[..., None]
        V = V.reshape(-1, 3)
        F = grade(k, lados, True)
        U = np.stack([np.tile(np.arange(lados + 1) * .105 / lados, k), np.repeat(u, lados + 1)], -1)
        i, jj = np.meshgrid(np.arange(k - 1), np.arange(lados), indexing="ij")
        Fu = np.stack([i * (lados + 1) + jj, i * (lados + 1) + jj + 1, (i + 1) * (lados + 1) + jj + 1, (i + 1) * (lados + 1) + jj], -1).reshape(-1, 4)
        ce = m[(F[:, 0] // lados)]
        n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if (n * (V[F].mean(1) - ce)).sum() < 0:
            F, Fu = F[:, ::-1], Fu[:, ::-1]
        r.append(Parte(f"tranca_{j}", "corpo", "cabelo", V, F, pesos_da_tranca(V), None, 75, U[Fu]))
    p, t, n, b, rr = c[-1], T[-1], N[-1], Bi[-1], R[-1]
    # atilho: duas voltas de couro
    l = vs(9, 6)
    q = np.arange(l) * 2 * math.pi / l
    hs = np.array(vs([-.014, -.012, -.001, .009, .011], [-.013, -.001, .011]))
    es = np.array(vs([.86, 1.04, .98, 1.02, .82], [.98, 1.04, .94]))
    V = (p + t * hs[:, None])[:, None] + ((b[None] * np.cos(q)[:, None] + n[None] * np.sin(q)[:, None] * .86)[None] * (rr * es)[:, None, None])
    V = V.reshape(-1, 3)
    F = grade(len(hs), l, True)
    F = para_fora(V, np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]), p)
    r.append(Parte("atilho", "corpo", "correia", V, F, pesos_da_tranca(V), None, 60))
    # pincel
    l = vs(8, 5)
    q = np.arange(l) * 2 * math.pi / l
    hs, es = np.array(vs([.006, .026, .056, .088], [.006, .040, .088])), np.array(vs([.78, 1.0, .74, .10], [.80, .96, .08]))
    on = 1 + .16 * np.where(np.arange(l) % 2, 1, -1)
    V = (p + t * hs[:, None])[:, None] + ((b[None] * np.cos(q)[:, None] + n[None] * np.sin(q)[:, None] * .8)[None] * (rr * es)[:, None, None]) * on[None, :, None]
    V = V.reshape(-1, 3)
    F = grade(len(hs), l, True)
    F = para_fora(V, np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]), p + t * .04)
    r.append(Parte("pincel", "corpo", "cabelo", V, F, pesos_da_tranca(V), None, 75))
    return r


def pesos_da_tranca(V):
    z = V[:, 2]
    a = liso(1.565, 1.525, z)                                         # raiz: só a cabeça
    b, c = liso(1.445, 1.395, z), liso(1.265, 1.215, z)
    return {"Head": 1 - a, "sec_tranca_1": a * (1 - b), "sec_tranca_2": b * (1 - c), "sec_tranca_3": b * c}


def bracos_nus(e):
    """Antebraços e mãos, a começar 0,03 dentro do canhão."""
    V, N, F, *_ = Fi.pele()
    r = []
    for k, l in ((1, "E"), (-1, "D")):
        q = V[F].mean(1)[:, 0] * k > .384
        us, inv = np.unique(F[q], return_inverse=True)
        X = V[us]
        g = np.clip(.34 + .40 * liso(.63, .74, X[:, 0] * k), 0, 1)
        P, T = reduz(X, inv.reshape(-1, 3), vs(950, 350), g)
        r.append(Parte("mao_" + l, "corpo", "pele", P, T, do_corpo(e, P, 4, .006), (X, N[us]), 75))
    return r


def corpo(e):
    r, c = cabeca(e), cabelo(e)
    _afunda(r[0], c[0])
    return r + c + tranca(e) + bracos_nus(e)


def _afunda(pele, casco):
    """A pele tapada pelo casco desce para baixo dele: não o fura entre vértices."""
    import cabelo as H
    o = H.CENTRO / 1000 + [0, 0, .048]
    b = BVHTree.FromPolygons(casco.V.tolist(), casco.F.tolist())
    beira = cKDTree(casco.V[::vs(15, 8)])
    v = pele.V - o
    r = np.linalg.norm(v, axis=1)
    for i in np.flatnonzero((pele.V[:, 1] < -.02) & (pele.V[:, 2] > 1.64)):
        d = b.ray_cast(Vector(o + v[i] / r[i] * .17), Vector(-v[i] / r[i]))[3]
        longe = beira.query(pele.V[i])[0]
        if d is not None and abs(.17 - d - r[i]) < .006 and longe > vs(.003, .006):   # só onde o casco está mesmo por cima, e nunca na beira
            pele.V[i] = o + v[i] / r[i] * min(r[i], .17 - d - .0012 * liso(vs(.003, .006), vs(.009, .014), longe))
    pele.normais()


# --------------------------------------------------------------------------
# Peito
# --------------------------------------------------------------------------
def _tirada(nome, n, corta=None, lado=1, guarda=None):
    """Forma fina `nome` reduzida a n triângulos; corta(c) diz as faces que ficam."""
    V, N, F = Fi.forma_(nome)
    if corta is not None:
        F = F[corta(V[F].mean(1))]
        us, inv = np.unique(F, return_inverse=True)
        V, N, F = V[us], N[us], inv.reshape(-1, 3)
    P, T = reduz(V, F, n, None if guarda is None else guarda(V))
    if lado < 0:
        return P * [-1, 1, 1], T[:, ::-1], (V * [-1, 1, 1], N * [-1, 1, 1])
    return P, T, (V, N)


def casaco(e):
    P, T, f = _tirada("casaco", vs(1350, 430), lambda c: c[:, 2] > 1.050)
    return [Parte("casaco", "peito", "la_ferrugem", P, T, do_corpo(e, P, 10, .03, ("Hips", "Spine", "Neck", "LeftShoulder", "RightShoulder", "LeftArm", "RightArm")), f, 70)]


def gola(e):
    P, T, f = _tirada("gola", vs(620, 200))
    return [Parte("gola", "peito", "couro_queimado", P, T, rija("Spine2"), f, 55)]


def painel(e):
    P, T, f = _tirada("painel", vs(650, 170))
    # por cima do casaco: o meio folgado, a beira a tocar
    V, N, _ = Fi.forma_("casaco")
    ar = np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
    ar, n = np.unique(ar, axis=0, return_counts=True)
    fora = np.zeros(len(P), bool)
    fora[np.unique(ar[n == 1])] = True
    from parte import _arv
    d, i = _arv(V).query(P, k=8)
    no = unit(N[i].mean(1))
    s = ((P[:, None] - V[i]) * N[i]).sum(-1).mean(1)
    q = d[:, 0] < .03
    P = P + no * np.where(q, np.maximum(np.where(fora, -.0005, vs(.0065, .0080)) - s, 0), 0)[:, None]
    return [Parte("painel", "peito", "couro_queimado", P, T, do_corpo(e, P, 10, .03, ("Hips", "Spine", "LeftShoulder", "LeftArm")), f, 50)]


FECHO = ((.084, 1.440), (.043, 1.351), (-.007, 1.274), (-.066, 1.184))


def _canto(u0, u1, v0, v1, r, n):
    """Contorno de um retângulo de cantos redondos, sentido direto."""
    out = []
    for cu, cv, a0 in ((u1 - r, v1 - r, 0), (u0 + r, v1 - r, 90), (u0 + r, v0 + r, 180), (u1 - r, v0 + r, 270)):
        for a in np.radians(a0 + np.linspace(0, 90, n)):
            out.append((cu + r * math.cos(a), cv + r * math.sin(a)))
    return np.array(out)


def chapinha(c, x, y, n, u0, u1, v0, v1, r, alto, esp, chanfro, cantos_, lados=True, domo=0.0):
    """Chapa lisa de contorno direito e chanfro: c = origem, (x, y, n) = quadro, `alto` = topo acima de c."""
    a = _canto(u0, u1, v0, v1, r, cantos_)
    k = len(a)
    me = np.array([(u0 + u1) / 2, (v0 + v1) / 2])
    b = me + (a - me) * (1 - chanfro / np.maximum(np.abs(a - me).max(1, keepdims=True), 1e-6))
    V = [np.c_[b, np.full(k, alto + domo)], np.c_[a, np.full(k, alto - chanfro)]] + ([np.c_[a, np.full(k, alto - esp)]] if lados else [])
    V = np.vstack(V)
    F = [np.array([(0, i, i + 1) for i in range(1, k - 1)])]
    for q in range(2 if lados else 1):
        i = np.arange(k)
        j = (i + 1) % k
        F += [np.stack([q * k + i, (q + 1) * k + i, (q + 1) * k + j], 1), np.stack([q * k + i, (q + 1) * k + j, q * k + j], 1)]
    return c + V @ np.stack([x, y, n]), np.vstack(F)


def aro(p, n, r, lados, dobra=1.0):
    """Tubo fechado pelos pontos p, com a normal n."""
    k = len(p)
    t = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0))
    b = unit(np.cross(t, n))
    q = np.arange(lados) * 2 * math.pi / lados + math.pi / 4
    V = (p[:, None] + b[:, None] * (np.cos(q) * r)[None, :, None] + np.asarray(n)[None, None] * (np.sin(q) * r * dobra)[None, :, None]).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(k), np.arange(lados), indexing="ij")
    f = np.stack([i * lados + j, i * lados + (j + 1) % lados, (i + 1) % k * lados + (j + 1) % lados, (i + 1) % k * lados + j], -1).reshape(-1, 4)
    F = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    return V, para_fora(V, F, np.repeat(p, lados, 0)[np.concatenate([f[:, 0], f[:, 0]])])


def junta(ms):
    V, F, k = [], [], 0
    for v, f in ms:
        V.append(v)
        F.append(f + k)
        k += len(v)
    return np.vstack(V), np.vstack(F)


def _assenta_painel(x, z):
    """Ponto da superfície do painel (ou do casaco) à frente, e a sua normal."""
    from parte import _arv
    A = [Fi.forma_("painel"), Fi.forma_("casaco")]
    y, no = [], []
    for V, N, _ in A:
        q = (N[:, 1] < -.05) & (V[:, 1] < .0)
        if id(V) not in _FR:
            _FR[id(V)] = (V[q], N[q])
        P, M = _FR[id(V)]
        d = np.hypot(P[:, 0] - x, P[:, 2] - z)
        i = np.argsort(d)[:60]
        i = i[d[i] < d[i[0]] + .006]
        if len(i):
            j = i[np.argmin(P[i, 1])]
            y.append(P[j, 1])
            no.append(unit(M[i].sum(0)))
    del _arv
    k = int(np.argmin(y))
    return A3(x, y[k], z), no[k]


_FR = {}


def fechos(e):
    """Quatro fechos de cobre iguais: chapa cravada no painel, encaixe do outro lado da orla, aro que os prende. Cada um é rijo."""
    r = []
    a = math.radians(34)
    for i, (x0, z0) in enumerate(FECHO):
        am = [_assenta_painel(x0 + u * math.cos(a) - v * math.sin(a), z0 + u * math.sin(a) + v * math.cos(a)) for u in (-.036, -.010, .018, .046) for v in (-.014, .014)]
        n = unit(np.sum([m[1] for m in am], 0))
        P = np.array([m[0] for m in am])
        # plano que assenta por fora de todos os pontos
        c = A3(x0, 0, z0)
        c[1] = P[:, 1].mean()
        x = unit(A3(math.cos(a), 0, math.sin(a)) - n * (n @ A3(math.cos(a), 0, math.sin(a))))
        y = np.cross(n, x)
        c = c + n * np.quantile((P - c) @ n, .85) + n * .0015
        ca = vs(3, 2)
        ms = [chapinha(c, x, y, n, .005, .057, -.0205, .0205, .004, .0085, .0100, .0025, ca), chapinha(c, x, y, n, -.050, -.020, -.016, .016, .004, .0085, .0100, .0025, ca, not vs(0, 1))]
        if vs(1, 0):
            h = [(.008, .0085), (-.030, .0085), (-.0385, .0060), (-.0385, -.0060), (-.030, -.0085), (.008, -.0085), (.0150, -.0060), (.0150, .0060)]
            ms.append(aro(np.array([c + x * u + y * v + n * .0112 for u, v in h]), n, .0031, 5))
            for u, v in ((.045, .0115), (.045, -.0115), (-.0295, 0)):
                ms.append(cravo(c + x * u + y * v + n * .0085, x, y, n, .0040 if u > 0 else .0052, .0030, 6))
        else:
            h = _canto(-.040, .016, -.0100, .0100, .004, 1)
            b = _canto(-.034, .010, -.0050, .0050, .002, 1)
            V = np.vstack([c + np.c_[h, np.full(4, .0125)] @ np.stack([x, y, n]), c + np.c_[b, np.full(4, .0125)] @ np.stack([x, y, n])])
            q = np.arange(4)
            j = (q + 1) % 4
            ms.append((V, np.concatenate([np.stack([q, j, 4 + j], 1), np.stack([q, 4 + j, 4 + q], 1)])))
        V, F = junta(ms)
        w = do_corpo(e, c[None] - n * .02, 24, .04, ("Spine", "LeftShoulder"))
        r.append(Parte(f"fecho_{i}", "peito", "cobre", V, F, {o: float(q[0]) for o, q in w.items()}, None, 25))
    return r


def cravo(c, x, y, n, r, alto, k):
    q = np.arange(k) * 2 * math.pi / k
    d = x[None] * np.cos(q)[:, None] + y[None] * np.sin(q)[:, None]
    V = np.vstack([c + d * r, c + d * r * .62 + n * alto * .8, c + n * alto])
    i = np.arange(k)
    j = (i + 1) % k
    return V, np.concatenate([np.stack([i, j, k + j], 1), np.stack([i, k + j, k + i], 1), np.stack([k + i, k + j, 0 * i + 2 * k], 1)])


def _desce(V):
    """A folha de cima já nasce levantada em T: 40% do ângulo a que fica com o braço caído."""
    return V


def ombreira(e):
    r = []
    for k, (o, n) in enumerate((("sec_ombro_E", vs(330, 110)), ("LeftArm", vs(310, 110)))):
        P, T, f = _tirada(f"folha_{k}", n)
        P = P + [.0175, 0, .0035]                                       # folga para a gola e o primeiro fecho com o braço no alto
        r.append(Parte(f"ombreira_{k}", "peito", "couro_queimado", P, T, rija(o), f, 50))
    if vs(1, 0):
        V, N, _ = Fi.forma_("folha_0")
        for i, g in enumerate((58, -58)):
            a = math.radians(g)
            p = A3(.132, -.037 - .098 * math.sin(a), 1.399 + .108 * math.cos(a))
            q = np.argsort(np.linalg.norm(V - p, axis=1))[:40]
            q = q[((V[q] - [.132, -.037, 1.399]) * N[q]).sum(1) > 0]
            n = unit(N[q].mean(0))
            p = V[q[0]] + [.0175, 0, .0035]
            x = unit(np.cross(n, (1, 0, 0)))
            r.append(Parte(f"rebite_{i}", "peito", "cobre", *cravo(p - n * .0008, x, np.cross(n, x), n, .0095, .006, 7), rija("sec_ombro_E"), None, 50))
    return r


def cinto(e):
    V, N, F = Fi.forma_("cinto")
    q = np.linspace(0, 2 * math.pi, vs(22, 12), endpoint=False) + .07
    ps = np.array(vs([(-.050, -.007), (-.047, 0), (-.030, .0015), (0, -.001), (.030, .0015), (.047, 0), (.050, -.007)], [(-.050, -.004), (-.036, .0005), (.036, .0005), (.050, -.004)]))
    from scipy.spatial import cKDTree
    c0 = A3(0, -.022, 1.104)
    A = np.stack([np.sin(q), np.cos(q)], 1)
    t = cKDTree(np.c_[np.arctan2(V[:, 0], V[:, 1] + .022) * .15, V[:, 2] - .045 * V[:, 0]])
    R = np.hypot(V[:, 0], V[:, 1] + .022)
    X = np.empty((len(ps), len(q), 3))
    for i, (dz, da) in enumerate(ps):
        z = 1.104 + np.clip(dz, -.042, .042)
        x_ = np.arctan2(A[:, 0], A[:, 1]) * .15
        d, j = t.query(np.c_[x_, np.full(len(q), z)], k=16)
        rr = np.quantile(R[j], .7, axis=1) + da
        X[i, :, :2] = c0[:2] + A * rr[:, None]
        X[i, :, 2] = 1.104 + dz + .045 * X[i, :, 0]
    X = X.reshape(-1, 3)
    F4 = grade(len(ps), len(q), True)
    F_ = para_fora(X, np.concatenate([F4[:, [0, 1, 2]], F4[:, [0, 2, 3]]]), c0)
    r = [Parte("cinto", "peito", "correia", X, F_, rija("Hips"), (V, N), 60)]
    # fivela: moldura e fundo 0,006 mais baixo
    k = np.abs(V[:, 0] + .006) < .045
    k &= (V[:, 1] < -.05) & (np.abs(V[:, 2] - 1.104) < .04)
    y = np.quantile(V[k][:, 1], .15)
    c, n = A3(-.006, y, 1.104), unit(A3(-.03, -1, 0))
    x = unit(np.cross((0, 0, 1), -n))
    z = np.cross(n, x)
    x = -x if x[0] < 0 else x
    z = np.cross(n, x)
    ca = vs(4, 2)
    an = [(.0560, .0500, .018, -.004), (.0560, .0500, .018, .0095), (.0530, .0470, .016, .0120), (.0440, .0380, .010, .0120), (.0415, .0355, .008, .0060)]
    an = an if vs(1, 0) else [an[0], an[2], an[3], an[4]]
    P = np.vstack([np.c_[_canto(-a, a, -b, b, q_, ca), np.full(4 * ca, h)] for a, b, q_, h in an])
    m = 4 * ca
    F = [np.array([((len(an) - 1) * m, (len(an) - 1) * m + i, (len(an) - 1) * m + i + 1) for i in range(1, m - 1)])]
    for q_ in range(len(an) - 1):
        i = np.arange(m)
        j = (i + 1) % m
        F += [np.stack([q_ * m + i, q_ * m + j, (q_ + 1) * m + j], 1), np.stack([q_ * m + i, (q_ + 1) * m + j, (q_ + 1) * m + i], 1)]
    r.append(Parte("fivela", "peito", "cobre", c + P @ np.stack([x, z, n]), np.vstack(F), rija("Hips"), None, 35))
    return r


def peito(e):
    return casaco(e) + gola(e) + painel(e) + fechos(e) + ombreira(e) + cinto(e)


# --------------------------------------------------------------------------
# Braços
# --------------------------------------------------------------------------
def bracos(e):
    r = []
    for k, l, L in ((1, "E", "Left"), (-1, "D", "Right")):
        P, T, f = _tirada("manga", vs(340, 116), None, k)
        w = do_corpo(e, P, 24, .045, ("Spine2", L + "Shoulder", L + "Arm"))
        t = liso(.235, .285, P[:, 0] * k)                             # a ponta de baixo é do canhão
        w = {o: q * (1 - t) for o, q in w.items()}
        w[L + "Arm"] = w.get(L + "Arm", 0) + t
        r.append(Parte("manga_" + l, "bracos", "la_ferrugem", P, T, w, f, 75))
        P, T, f = _tirada("canhao", vs(330, 70), None, k)
        r.append(Parte("canhao_" + l, "bracos", "la_carvao", P, T, rija(L + "Arm"), f, 60))
    P, T, f = _tirada("cabeca_manga", vs(300, 90), None, -1)
    t = np.clip(.45 + .55 * liso(.14, .22, -P[:, 0]), 0, 1)
    r.append(Parte("cabeca_da_manga", "bracos", "la_ferrugem", P, T, {"RightArm": t, "RightShoulder": 1 - t}, f, 60))
    return r


# --------------------------------------------------------------------------
# Pernas
# --------------------------------------------------------------------------
def _da_imagem(e):
    """O pano da imagem aprovada, desfeita a pose: na pose da imagem fica igual a ela."""
    import poses

    def volta(G, Q, L):
        e.zera()
        poses.desenho(e)
        M, k = e.matrizes(), Q.shape
        W = pesos_da_saia(np.where(Q >= Fi.RACHA[0], Q, Q + 2 * math.pi).ravel(), L.ravel(), Fi.RACHA[0])
        T = sum(w[:, None, None] * M[o] for o, w in W.items())
        X = np.c_[(G + e.p["Hips"]).reshape(-1, 3), np.ones(Q.size)]
        e.zera()
        return (np.linalg.inv(T) @ X[..., None])[:, :3, 0].reshape(*k, 3)
    return Fi.Pano(volta)


# rasgão da barra: de um canto ao outro (-1 a 1), quanto falta para o bico (0) ou para a barra (1); os ímpares caem a meio de duas colunas
BOCA = np.array([-1, -.84, -.68, -.51, -.34, -.17, 0, .15, .30, .50, .70, .85, 1.0]), np.array([1.0, .62, .80, .38, .55, .16, 0, .30, .20, .62, .44, .86, .85])


def _dentes(x, sem):
    """Mordida do lume ao longo de uma beira (m): dentes grandes e pequenos."""
    return .0095 * np.sin(x * 37 + sem) + .006 * np.sin(x * 83 + 2.1 * sem) + .002 * np.sin(x * 171 + 3.3 * sem)


def saia(e):
    """Folha simples de colunas e filas. A racha tem duas arestas próprias; rasgões, dentes e barra são recorte na malha."""
    from scipy import ndimage as ndi
    P2 = 2 * math.pi
    pano = _da_imagem(e)
    q0, l0, larg = Fi.RACHA
    fim0 = Fi.comprimento
    rasgoes = vs(Fi.RASGOES, ((math.pi * .118, .52, .058), *Fi.RASGOES[1:]))      # a malha leve só acerta as colunas com o de trás mais largo

    def fim(q):                                                       # onde acaba o pano: barra roída e rasgões em V
        f = fim0(q % P2) - 1.3 * _dentes(q * .22, 4.0)
        for a, l, g in rasgoes:
            x = np.angle(np.exp(1j * (q - a))) * .22 / g
            d = np.abs(x)
            boca = fim0(np.array([a]) % P2)[0] - l                    # lábios em degraus, com dentes desiguais como os da racha
            f = np.minimum(f, l + boca * np.interp(x, BOCA[0], BOCA[1]) + 9 * (d >= 1))
        return f
    # colunas: mais juntas onde as pregas dobram
    nc, nf = vs(60, 34), vs(18, 10)
    g = pano.G[20:60]
    c2 = np.linalg.norm(np.gradient(np.gradient(ndi.gaussian_filter1d(g, 1.5, axis=1, mode="wrap"), axis=1), axis=1), axis=-1).mean(0)
    c2 = np.clip(ndi.gaussian_filter1d(c2 / c2.mean(), 2, mode="wrap"), 0, 2.2)
    x = q0 + np.linspace(0, P2, 4000)
    d = np.cumsum(.72 + .28 * np.interp(x % P2, pano.q, c2, period=P2))
    qs = np.interp(np.linspace(0, 1, nc + 1), (d - d[0]) / (d[-1] - d[0]), x)
    postas = [qs[0], qs[-1]]
    for a, _, w in rasgoes:                                        # cada rasgão: o bico, os dentes e os dois cantos
        for da in np.array([0, *BOCA[0][vs([0, 2, 4, 8, 10, 12], [0, 12]) if w > .03 else [0, 12]]]) * w / .22:
            a_ = q0 + (a + da - q0) % P2
            livre = np.where([any(abs(y - z) < 1e-9 for z in postas) for y in qs], 9, 0)
            qs[np.argmin(np.abs(qs - a_) + livre)] = a_
            postas.append(a_)
    qs = np.sort(qs)
    n = len(qs)
    s = np.linspace(0, 1, nf + 1)
    s = s * .82 + .18 * s ** .6
    Q = np.repeat(qs[None], nf + 1, 0)
    f = fim(qs)
    LL = s[:, None] * f[None]
    i0 = int(np.argmin(np.abs(LL[:, 0] - l0)))
    for j in range(4):                                                # uma fila certa onde a racha abre
        for jj in (j, n - 1 - j):
            k = 1 - j / 4
            LL[:, jj] = LL[:, jj] * (1 - k) + k * np.interp(np.arange(nf + 1), [0, i0, nf], [0, l0, f[jj]])

    def beira(l, lado):                                                # meia largura da racha (rad) à altura l
        a = np.clip((l - l0) / (f[0] - l0), 0, 1)
        return (larg * a ** .8 + _dentes(l, 1.0 + 1.7 * lado) * liso(0, .12, a)) / .22
    for k, w in ((0, 1.0), (1, .74), (2, .46), (3, .2)):
        Q[:, k] += w * beira(LL[:, k], 0)
        Q[:, -1 - k] -= w * beira(LL[:, -1 - k], 1)
    LL[-1] = np.minimum(fim(Q[-1]), LL[-1] + 9 * (np.abs(Q[-1] - qs) > 1e-9))
    q_, l_ = list(Q.ravel()), list(LL.ravel())
    idx = np.arange((nf + 1) * n).reshape(nf + 1, n)
    meio = {}
    for j in range(n - 1):                                            # a barra leva um ponto a mais entre colunas; a racha, entre filas
        a = (Q[-1, j] + Q[-1, j + 1]) / 2
        meio[idx[-1, j], idx[-1, j + 1]] = len(q_)
        q_.append(a)
        l_.append(float(fim(np.array([a]))[0]))
    for j, l in ((0, 0), (n - 1, 1)):
        for i in range(i0 + 1, nf):
            y = (LL[i, j] + LL[i + 1, j]) / 2
            meio[idx[i, j], idx[i + 1, j]] = len(q_)
            q_.append(float(q0 + beira(y, 0) if l == 0 else q0 + P2 - beira(y, 1)))
            l_.append(y)
    q_, l_ = np.array(q_), np.array(l_)
    F = []
    for i in range(nf):
        for j in range(n - 1):
            p = [idx[i, j], idx[i, j + 1], idx[i + 1, j + 1], idx[i + 1, j]]
            c = []
            for a, b in zip(p, p[1:] + p[:1]):
                c.append(a)
                m = meio.get((a, b), meio.get((b, a)))
                if m is not None:
                    c.append(m)
            if len(c) == 4:
                F += [(c[0], c[1], c[2]), (c[0], c[2], c[3])] if (i + j) % 2 else [(c[0], c[1], c[3]), (c[1], c[2], c[3])]
            else:                                                     # leque a partir de um canto que não esteja na beira
                k = next(k for k in range(len(c)) if all(c[k] not in x and c[k] not in meio.values() for x in meio)) if any(all(v not in x for x in meio) and v not in meio.values() for v in c) else 0
                c = c[k:] + c[:k]
                F += [(c[0], c[t], c[t + 1]) for t in range(1, len(c) - 1)]
    F = np.array(F)
    V = pano(q_, l_)
    U = np.stack([q_ * .22, l_], -1)
    n_ = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if (n_ * (V[F].mean(1) - [0, 0, .8]))[:, :2].sum() < 0:
        F = F[:, ::-1]
    T = U[F]
    W = pesos_da_saia(q_, l_, q0)                     # antes de soldar: a racha não mistura
    g = np.arange(len(q_))
    g[idx[:i0 + 1, -1]] = idx[:i0 + 1, 0]                              # acima da racha as duas beiras são uma
    F = g[F]
    p = Parte("saia", "pernas", "saia", V, F, W, None, 80, T)
    p.grelha = pano.N, Fi.comp_inteiro(pano.q)                        # relevo pela posição no pano, não pelo ponto mais perto: as dobras tocam-se
    m = (np.abs(e.V0[e.F][..., 0]) < .30).all(1) & (e.V0[e.F][..., 2] < 1.14).all(1) & (e.V0[e.F][..., 2] > .12).all(1)
    afasta(e, p, [Parte("perna", "pernas", "pele", e.V0, e.F[m], do_corpo(e, e.V0, 2, .001))] + [q for q in pes(e) if q.nome.startswith("bota")], vs(.013, .021))
    return [p]


def afasta(e, p, pernas_, folga=.013, voltas=7):
    """Empurra o pano, em descanso, para que a perna não o atravesse na pose nem na passada."""
    import montar
    import poses
    from mathutils.bvhtree import BVHTree
    V0 = p.V.copy()
    viz = [set() for _ in p.V]
    for a, b, c in p.F:
        viz[a] |= {b, c}
        viz[b] |= {a, c}
        viz[c] |= {a, b}
    for _ in range(voltas):
        for nome in ("descanso", "desenho", "passada", "passada_e"):
            e.zera()
            poses.POSES[nome](e)
            m = e.matrizes()
            X = montar.deforma(p, m)
            D = np.zeros_like(X)
            for q in pernas_:
                Y = montar.deforma(q, m)
                b = BVHTree.FromPolygons(Y.tolist(), q.F.tolist())
                for i, x in enumerate(X.tolist()):
                    c, n, _, d = b.find_nearest(x)
                    s = (np.array(x) - c) @ np.array(n)
                    if s < (folga if q.nome == "perna" else folga - .007) and d < .07:
                        D[i] = max(np.array(n) * (folga - s), D[i], key=lambda v: v @ v)
            M = sum(w[:, None, None] * m[o][None, :3, :3] for o, w in p.W.items())
            D = np.einsum("nji,nj->ni", M, D)                          # de volta ao descanso
            for _k in range(5):                                         # e leva os vizinhos, para não ficar bossa
                D = np.array([max(D[i], .86 * np.mean([D[j] for j in viz[i]], 0), key=lambda v: v @ v) for i in range(len(D))])
            p.V = p.V + np.clip(D, -.015, .015)
    d = np.linalg.norm(p.V - V0, axis=1)
    print("pano afastado até", round(float(d.max()), 3), "média", round(float(d.mean()), 4))
    p.normais()
    e.zera()


CEDE = (.5, .14, 34)


def pesos_da_saia(Q, L, q0):
    """Cós com a bacia; os ossos 1 até z 0,70, os 2 daí para baixo; à volta, só entre vizinhos e nunca através da racha.
    Q vai de q0 a q0 + 360 graus; L = metros de pano a contar do cós."""
    z = Fi.COS - L * .985
    cos_, b = liso(.955, 1.015, z), liso(.745, .655, z)
    v = np.degrees(Q - q0)                                            # 0 na racha; cresce pela direita dela, costas, esquerda, até 360
    r0 = math.degrees(q0)
    d, t, e_ = 270 - r0, 360 - r0, 450 - r0                           # lado direito, meio das costas, lado esquerdo
    fd, fe = liso(d + 26, d - 26, v), liso(e_ - 26, e_ + 26, v)
    td = (1 - fd) * liso(t + 14, t - 14, v)
    te = np.clip(1 - fd - td - fe, 0, 1)
    # acima do bico da racha o pano é inteiro: aí a passagem de um lado ao outro é suave
    x = (v + 180) % 360 - 180
    a = liso(Fi.COS - Fi.RACHA[1] - .005, Fi.COS - Fi.RACHA[1] + .045, z) * (np.abs(x) < 26)
    y = liso(26, -26, x)
    fe, fd = fe * (1 - a) + a * y, fd * (1 - a) + a * (1 - y)
    # e logo abaixo do bico o lado de dentro ainda é levado pela coxa que sai
    c = CEDE[0] * liso(Fi.COS - Fi.RACHA[1] - CEDE[1], Fi.COS - Fi.RACHA[1], z) * (1 - a) * liso(-CEDE[2], 0, x) * (x < 0)
    fe, fd = fe * (1 - c), fd * (1 - c) + c * (fd + fe)
    out = {}
    for n, w in (("FE", fe), ("FD", fd), ("TE", te), ("TD", td)):
        out[f"sec_saia_{n}1"] = (1 - cos_) * w * (1 - b)
        out[f"sec_saia_{n}2"] = (1 - cos_) * w * b
    out["Hips"] = cos_
    return out


def calcas(e):
    r = []
    for k, l in ((1, "E"), (-1, "D")):
        P, T, f = _tirada("calca", vs(290, 122), lambda c: c[:, 2] < .915, k)
        r.append(Parte("calca_" + l, "pernas", "la_carvao", P, T, do_corpo(e, P, 10, .03, ("Hips", ("Left", "Right")[k < 0])), f, 75))
    return r


def pernas(e):
    return saia(e) + calcas(e)


# --------------------------------------------------------------------------
# Pés
# --------------------------------------------------------------------------
CORREIAS = (.125, .171, .351)


def _pesos_bota(V, L):
    t = liso(.090, .160, V[:, 2])
    b = liso(-.105, -.140, V[:, 1]) * (1 - t)
    return {L + "Leg": t, L + "Foot": (1 - t) - b, L + "ToeBase": b}


def pes(e):
    r = []
    V, N, F = Fi.forma_("bota")
    for k, l, L in ((1, "E", "Left"), (-1, "D", "Right")):
        P, T, f = _tirada("bota", vs(640, 200), None, k)
        if parte.LEVE[0]:                                             # a redução come a biqueira: devolve-lhe a largura
            t = liso(-.160, -.192, P[:, 1])
            xm = P[P[:, 1] < -.16, 0]
            xm = (xm.min() + xm.max()) / 2
            P[:, 0] = xm + (P[:, 0] - xm) * (1 + .14 * t)
        r.append(Parte("bota_" + l, "pes", "couro_queimado", P, T, _pesos_bota(P, L), f, 55))
        for i, (z, tomba) in enumerate(zip(CORREIAS, (-.15, -.04, .03))):
            h, m = (.0095, .0105, .0115)[i], vs(14, 8)
            q = np.linspace(0, 2 * math.pi, m, endpoint=False)
            d = np.stack([np.cos(q), np.sin(q), 0 * q], 1)
            A = V[np.abs(V[:, 2] - tomba * (V[:, 1] + .02) - z) < .006]
            c = (A.min(0) + A.max(0)) / 2
            c[2] = z + tomba * (c[1] + .02)

            def volta(dz, bv=BVHTree.FromPolygons((P * [k, 1, 1]).tolist(), T.tolist())):      # raio da própria malha da bota, à altura desta beira
                o = c + [0, 0, dz]
                R_ = []
                for y in q:
                    x_ = 0
                    for da in np.linspace(-.5, .5, 5) * 2 * math.pi / m:
                        w_ = unit(A3(math.cos(y + da), math.sin(y + da), tomba * math.sin(y + da)))
                        d_ = bv.ray_cast(Vector(o), Vector(w_))[3]
                        x_ = max(x_, (d_ or 0) * math.hypot(w_[0], w_[1]) * (vs(1, math.cos(da) / math.cos(math.pi / m))))
                    R_.append(x_)
                return np.array(R_)
            pf = vs([(-h, -.0010), (-h, .0026), (h, .0026), (h, -.0010)], [(-h, .0004), (h, .0026), (h, -.0004)])
            RR = {b: volta(b) for b in (-h, h)}
            falta = np.maximum(volta(0) - (RR[-h] + RR[h]) / 2, 0) + vs(.0004, .0012)
            RR = {b: x + falta for b, x in RR.items()}
            R = (RR[-h] + RR[h]) / 2
            X = np.concatenate([c + d * (RR[b] + a)[:, None] + [0, 0, b] for b, a in pf])
            X[:, 2] = np.concatenate([[b] * m for b, a in pf]) + z + tomba * (X[:, 1] + .02)
            f4 = grade(len(pf), m, True)
            G = para_fora(X, np.concatenate([f4[:, [0, 1, 2]], f4[:, [0, 2, 3]]]), c)
            ms = [(X, G)]
            Y = X * [k, 1, 1]
            G = G if k > 0 else G[:, ::-1]
            c_ = c * [k, 1, 1]
            r.append(Parte(f"correia_{i}_{l}", "pes", "correia", Y, G, _pesos_bota(Y, L), None, 40))
            if vs(1, 0):                                              # fivela do lado de fora
                x = np.array([1., 0, 0])
                p = c + x * (R[0] + .0042)
                t, n = A3(0, 1, 0), x
                h_ = _canto(-.015, .015, -.0135, .0135, .004, 1)
                b_ = _canto(-.0095, .0095, -.0085, .0085, .002, 1)
                E3 = np.stack([t, np.cross(n, t), n])
                H = np.vstack([p + np.c_[h_, np.zeros(4) - .003] @ E3, p + np.c_[h_, np.zeros(4) + .002] @ E3, p + np.c_[b_, np.zeros(4) + .002] @ E3])
                q_ = np.arange(4)
                j = (q_ + 1) % 4
                f = np.concatenate([np.stack([a + q_, a + j, a + 4 + j], 1) for a in (0, 4)] + [np.stack([a + q_, a + 4 + j, a + 4 + q_], 1) for a in (0, 4)])
                f = f if np.cross(H[f[0, 1]] - H[f[0, 0]], H[f[0, 2]] - H[f[0, 0]]) @ (H[f[0]].mean(0) - p) > 0 else f[:, ::-1]
                H = H * [k, 1, 1]
                w = {o_: float(x_[0]) for o_, x_ in _pesos_bota(H.mean(0)[None], L).items()}
                r.append(Parte(f"fivela_{i}_{l}", "pes", "cobre", H, f if k > 0 else f[:, ::-1], w, None, 30))
            del c_, ms
    return r


TODAS = dict(corpo=corpo, peito=peito, bracos=bracos, pernas=pernas, pes=pes)
