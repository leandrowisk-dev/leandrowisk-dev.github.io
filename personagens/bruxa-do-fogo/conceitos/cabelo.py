"""Cabelo de fios verdadeiros: puxado para trás, apanhado na nuca, numa trança grossa de três mechas com a ponta queimada."""
import math

import numpy as np
from scipy.spatial import cKDTree

import corpo_b as B
from base import A3, C, Pele, curva, gauss, liso, ruido, unit

CENTRO = A3(0, -40, 1606)                                              # meio do crânio, em descanso (mm)


def linha_do_cabelo(P):
    """> 0 onde nasce cabelo: distância (mm) acima da linha, à volta da cabeça."""
    d = P - CENTRO
    f = np.degrees(np.arctan2(np.abs(d[:, 0]), -d[:, 1]))              # 0 = testa, 180 = nuca
    z = np.interp(f, [0, 22, 38, 52, 66, 78, 96, 112, 130, 180], [1646, 1647, 1642, 1631, 1614, 1586, 1599, 1580, 1528, 1508])
    return P[:, 2] - z - 4.0 * ruido(P.astype(np.float32), 26, 201) - 5 * gauss(f - 8, 9)


def raizes(n, sem=0):
    V0, F, *_, mi = B.descanso()
    V = V0 * 1000
    F = F[mi == 0]
    c = V[F].mean(1)
    k = (c[:, 2] > 1490) & (np.linalg.norm(c - CENTRO, axis=1) < 140)
    F = F[k]
    a, b, d = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    ar = np.linalg.norm(np.cross(b - a, d - a), axis=1)
    rg = np.random.default_rng(sem)
    i = rg.choice(len(F), n * 4, p=ar / ar.sum())
    u, v = rg.random((2, n * 4))
    m = u + v > 1
    u[m], v[m] = 1 - u[m], 1 - v[m]
    P = a[i] + (b - a)[i] * u[:, None] + (d - a)[i] * v[:, None]
    # as orelhas ficam de fora
    ore = (np.abs(P[:, 0]) > 66) & (P[:, 2] < 1622) & (P[:, 1] > -62) & (P[:, 1] < -8)
    h = linha_do_cabelo(P)
    P = P[(h > rg.uniform(0, 7, len(P))) & ~ore][:n]
    return P, rg


def penteado(nuca, n=15000, sem=0):
    """Fios colados à cabeça, da raiz à nuca (descanso, mm): (n x k x 3), tom."""
    P, rg = raizes(n, sem)
    n = len(P)
    pe = Pele(14)
    K = 26
    t = np.linspace(0, 1, K)
    a, g = unit(P - CENTRO), unit(np.asarray(nuca, float) - CENTRO)
    # por cima da orelha e não por ela: o meio do caminho sobe
    lat = np.abs(a[:, 0])
    m = unit(a + g[None] * .9 + A3(0, .25, .62)[None] * (.35 + .75 * lat)[:, None] + np.c_[a[:, 0] * .55, 0 * lat, 0 * lat])
    tt = t[None, :, None]
    D = unit((1 - tt) ** 2 * a[:, None] + 2 * tt * (1 - tt) * m[:, None] + tt ** 2 * g[None, None])
    # raio: pele + altura do cabelo
    r = np.linspace(60, 150, 46)
    Q = CENTRO + D.reshape(-1, 3)[:, None] * r[None, :, None]
    H = pe.h(Q.reshape(-1, 3).astype(np.float32)).reshape(-1, len(r))
    tuf = ruido((a * 260).astype(np.float32), (34, 90, 90), 211)
    alto = 1.0 + (6.5 + 2.6 * tuf)[:, None] * np.sin(np.clip(t * 1.25, 0, 1) * math.pi * .5)[None] ** .7 * (.55 + .45 * rg.random(n))[:, None]
    al = alto.reshape(-1)
    k = (H > al[:, None]).argmax(1).clip(1)
    ii = np.arange(len(H))
    h0, h1 = H[ii, k - 1], H[ii, k]
    R = r[k - 1] + np.clip((al - h0) / (h1 - h0 + 1e-6), 0, 1) * (r[1] - r[0])
    X = CENTRO + D * R.reshape(n, K, 1)
    # sulcos do pente
    s = ruido((X.reshape(-1, 3) * [1, .25, .25]).astype(np.float32), 9, 212).reshape(n, K)
    X = X + D * (1.0 * s)[..., None]
    # juntam-se na nuca, num molho com volume
    j = liso(.80, 1.0, t)[None, :, None]
    alvo = np.asarray(nuca, float) + (a * [24, 14, 24] * rg.uniform(.35, 1, (n, 1)))[:, None]
    X = X * (1 - j) + alvo * j
    X += np.cumsum(rg.normal(0, .10, X.shape), 1) * t[None, :, None]
    return X, rg.beta(2, 1.6, n)


def tranca(pts, raio=(40, 34, 27), passo=88, fios=620, sem=1):
    """Trança de três pelo caminho dado no mundo (mm). Devolve os fios (n x k x 3), tom, queima e o fim."""
    rg = np.random.default_rng(sem)
    c = curva(np.asarray(pts, float), 3.0)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    L = s[-1]
    K = int(L / 5)
    u = np.linspace(0, L, K)
    c = np.stack([np.interp(u, s, c[:, e]) for e in range(3)], 1)
    T = unit(np.gradient(c, axis=0))
    return c, T, L, u, rg, raio, passo, fios


def fios_da_tranca(pts, frente, raio=(41, 35, 26), passo=92, fios=1100, sem=1):
    """frente: direção (n x 3 ou 3) para onde olha a face larga da trança, nos pontos dados."""
    c, T, L, u, rg, *_ = tranca(pts)
    K = len(c)
    fr = np.asarray(frente, float)
    if fr.ndim > 1:
        q = np.linspace(0, 1, len(fr))
        fr = np.stack([np.interp(u / L, q, fr[:, e]) for e in range(3)], 1)
    else:
        fr = np.repeat(fr[None], K, 0)
    N = unit(fr - T * (fr * T).sum(1, keepdims=True))
    Bi = np.cross(T, N)
    R = np.interp(u / L, np.linspace(0, 1, len(raio)), raio) * liso(-.02, .06, u / L) ** .5
    X, tom, q = [], [], []
    nucleo = []
    for k in range(3):
        f = 2 * math.pi * (u / passo) + k * 2 * math.pi / 3
        lado, fundo = .52 * np.sin(f), .30 * np.sin(2 * f)
        m = c + Bi * (lado * R)[:, None] + N * (fundo * R)[:, None]
        tm = unit(np.gradient(m, axis=0))
        n1 = unit(N - tm * (N * tm).sum(1, keepdims=True))
        b1 = np.cross(tm, n1)
        nucleo.append((m, R * .30))
        # cada mecha tem madeixas: fios próximos andam juntos
        z = rg.normal(0, 1, (26, 2))
        z = z / np.maximum(np.linalg.norm(z, axis=1, keepdims=True), 1) * rg.uniform(.55, .98, (26, 1))
        for i in range(fios):
            p = z[rg.integers(26)] * .90 + rg.normal(0, .16, 2)
            p /= max(1, np.linalg.norm(p) / 1.04)
            gi = .9 * u / passo + rg.normal(0, .06)
            x, y = p[0] * np.cos(gi) - p[1] * np.sin(gi), p[0] * np.sin(gi) + p[1] * np.cos(gi)
            jj = np.cumsum(rg.normal(0, .10, (K, 3)), 0)
            jj -= np.linspace(0, 1, K)[:, None] * jj[-1]
            X.append(m + b1 * (x * R * .56)[:, None] + n1 * (y * R * .46)[:, None] + jj)
            tom.append(rg.beta(2, 1.6))
            q.append(liso(.80, 1.0, u / L))
    return np.array(X), np.array(tom), np.array(q), nucleo, (c[-1], T[-1], N[-1], R[-1])


def pincel(fim, comp=85, n=700, sem=5):
    """A ponta solta e queimada, abaixo do atilho."""
    p, t, nn, r = fim
    rg = np.random.default_rng(sem)
    b = np.cross(t, nn)
    K = 18
    s = np.linspace(0, 1, K)
    X = []
    for i in range(n):
        a = rg.normal(0, .42, 2)
        L = comp * rg.uniform(.45, 1.05)
        w = np.interp(s, [0, .35, 1], [.62, 1.0, .45 + .5 * rg.random()])
        X.append(p + t * (s * L)[:, None] + (b * a[0] + nn * a[1] * .8) * (w * r * .95)[:, None] + A3(0, 0, -1) * (s ** 2 * L * .15)[:, None] + np.cumsum(rg.normal(0, .35, (K, 3)), 0))
    return np.array(X), rg.beta(2, 1.6, n), np.repeat(liso(-.3, .75, s)[None], n, 0)


def soltos(raiz, meio, ponta, n=60, junto=5., sem=3):
    """Madeixa solta: fios de `raiz` a `ponta` pelo `meio`."""
    rg = np.random.default_rng(sem)
    c = curva(np.array([raiz, meio, ponta], float), 4.0)
    s = np.linspace(0, 1, 22)
    c = np.stack([np.interp(s, np.linspace(0, 1, len(c)), c[:, e]) for e in range(3)], 1)
    X = [np.stack([np.interp(s * rg.uniform(.6, 1), s, (c + rg.normal(0, 1, 3) * junto * (.3 + np.sin(s * math.pi) * .7 + s * .5)[:, None] + np.cumsum(rg.normal(0, .5, (22, 3)), 0))[:, e]) for e in range(3)], 1) for _ in range(n)]
    return np.array(X), rg.beta(2.6, 1.3, n), np.repeat((s ** 1.5)[None], n, 0)


def pelos_da_cara(ps, sem=8):
    """Sobrancelhas e pestanas em descanso (mm): fios curtos sobre a pele."""
    rg = np.random.default_rng(sem)
    V0, F, *_, mi = B.descanso()
    V = V0 * 1000
    N = C.normais(V, F[mi == 0])
    us = np.unique(F[mi == 0])
    t = cKDTree(V[us][:, [0, 2]][V[us][:, 1] < -90])
    fr = us[V[us][:, 1] < -90]
    ol = V[np.unique(F[mi == 1])]
    X = []
    for k in (-1, 1):
        c = ol[ol[:, 0] * k > 0].mean(0)
        for i in range(260):
            a = rg.random()
            x = np.interp(a, [0, .5, 1], [-12.5, 5, 25]) + rg.normal(0, .8)
            z = np.interp(a, [0, .35, .7, 1], [10.0, 13.5, 17.5, 12.5]) + rg.normal(0, 1) * np.interp(a, [0, .2, 1], [1.1, 1.0, .4])
            p = np.array([c[0] + k * x, c[2] + z])
            d, j = t.query(p, k=3)
            w = 1 / (d + .1)
            w /= w.sum()
            y = min((V[fr[j], 1] * w).sum(), V[fr[j[0]], 1]) - .9
            n = unit((N[fr[j]] * w[:, None]).sum(0))
            q = np.array([p[0], y, p[1]])
            di = unit(A3(k * np.interp(a, [0, .3, 1], [.25, .9, 1]), 0, np.interp(a, [0, .3, 1], [1, .45, -.35])) + rg.normal(0, .10, 3))
            di = unit(di - n * (di @ n) + n * .15)
            L = rg.uniform(3.5, 6.5)
            s = np.linspace(0, 1, 6)[:, None]
            X.append(q + di * L * s - n * L * .08 * s ** 2 + n * .95)
    return np.array(X)


# --------------------------------------------------------------------------
def poe(Z, nome, X, tom, queima=None, r=.00028, mat="cabelo", afina=.35):
    """Fios (n x k x 3, mm no mundo) -> curvas de cabelo do Blender."""
    import bpy
    X = np.asarray(X, np.float32) / 1000
    n, k = X.shape[:2]
    cu = bpy.data.hair_curves.new(nome)
    cu.add_curves([k] * n)
    cu.attributes["position"].data.foreach_set("vector", X.reshape(-1))
    s = np.linspace(0, 1, k)
    ra = np.repeat((r * np.interp(s, [0, .7, 1], [1, .9, afina]))[None], n, 0) * np.random.default_rng(1).uniform(.7, 1.3, (n, 1))
    at = cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT")
    at.data.foreach_set("value", ra.astype(np.float32).ravel())
    for a, x in (("tom", np.repeat(np.asarray(tom)[:, None], k, 1)), ("ao_longo", np.repeat(s[None], n, 0)), ("queima", np.zeros((n, k)) if queima is None else np.broadcast_to(queima, (n, k)))):
        cu.attributes.new(a, "FLOAT", "POINT").data.foreach_set("value", np.ascontiguousarray(x, dtype=np.float32).ravel())
    cu.materials.append(bpy.data.materials[mat])
    o = bpy.data.objects.new("fig_" + nome, cu)
    bpy.context.scene.collection.objects.link(o)
    return o
