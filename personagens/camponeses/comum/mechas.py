"""Mechas: velo, cabelo, barba e sobrancelha. Cada mecha é uma tira em forma de telhado (dois lados e uma
crista) que nasce enterrada, corre assentada na superfície e solta a ponta; as fileiras se cobrem como telha."""
from __future__ import annotations

import numpy as np
from mathutils import Vector

from .malha import Malha, grade, juntar, liso, mistura, unit


def semear(m, passo, semente=0, aceita=None, tam=None):
    """Pontos sobre a malha com distância mínima `passo` (número, ou `tam(p)`), sorteio por área."""
    r = np.random.default_rng(semente)
    T, _, _ = m.tris()
    A, B, C = (m.V[T[:, k]] for k in range(3))
    n = np.cross(B - A, C - A)
    a = np.linalg.norm(n, axis=1)
    N = 40000
    t = r.choice(len(T), N, p=a / a.sum())
    u, v = r.random(N), r.random(N)
    f = u + v > 1
    u[f], v[f] = 1 - u[f], 1 - v[f]
    Q = A[t] + (B - A)[t] * u[:, None] + (C - A)[t] * v[:, None]
    ok = np.ones(N, bool) if aceita is None else aceita(Q)
    Q, t = Q[ok], t[ok]
    raio = np.full(len(Q), passo) if tam is None else tam(Q)
    cel, out = {}, []
    g = float(raio.max())
    for i, p in enumerate(Q):
        k = tuple((p // g).astype(int))
        bom = True
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for j in cel.get((k[0] + dx, k[1] + dy, k[2] + dz), ()):
                        if ((Q[j] - p) ** 2).sum() < raio[i] ** 2:
                            bom = False
                            break
                    if not bom:
                        break
                if not bom:
                    break
            if not bom:
                break
        if bom:
            cel.setdefault(k, []).append(i)
            out.append(i)
    return Q[out], unit(n[t[out]])


def pentear(sup, p0, d0, comp, n, altura, queda=0., livre=.006, torce=None, onda=None):
    """Linha da mecha: anda na direção d0 assentada em `sup` (BVH) a `altura(t)`; fora da borda cai solta.
    Devolve pontos (n+1,3) e normais."""
    P, N = [], []
    p, d = np.array(p0, float), unit(np.array(d0, float))
    passo = comp / n
    nn = None
    solta = False
    for k in range(n + 1):
        t = k / n
        h = sup.find_nearest(Vector(p))
        q, m = np.array(h[0]), np.array(h[1])
        lado = p - q - m * ((p - q) @ m)
        if solta or np.linalg.norm(lado) > livre:           # passou da beirada: cai
            solta = True
            m = unit(nn * .9 + m * .1) if nn is not None else m
            P.append(p + m * altura(t) * .9)
            d = unit(d * .55 + np.array([0, 0, -1]) * .45)
        else:
            P.append(q + m * altura(t))
            p = q
            d = unit(d + np.array([0, 0, -1]) * queda)
            d = unit(d - m * (d @ m))
        nn = m
        N.append(m)
        if torce is not None:
            e = np.cross(m, d)
            d = unit(d + e * torce(t))
        p = p + d * passo
    P, N = np.array(P), np.array(N)
    if onda is not None:                                     # S de lado, cresce para a ponta
        P = P + unit(np.cross(N, unit(np.gradient(P, axis=0)))) * np.array([onda(k / n) for k in range(n + 1)])[:, None]
    return P, N


def tira(P, N, larg, sup, cores, crista=.35, fecha=False, giro=0., achata_raiz=True, uvw=1.0, ponta=.0, afunda=.0, massa=0., lado=.74):
    """Mecha sobre a linha P (k,3) com normais N. larg(t): largura; crista: altura do telhado / largura.
    cores: (raiz, meio, ponta) lineares, ou função t -> cor. `fecha` põe o lado de baixo."""
    k = len(P)
    t = np.linspace(0, 1, k)
    T = unit(np.gradient(P, axis=0))
    L = unit(np.cross(N, T))
    if giro:
        a = giro * t ** 2
        L = L * np.cos(a)[:, None] + np.cross(T, L) * np.sin(a)[:, None]
    M = unit(np.cross(T, L))
    w = np.array([larg(x) for x in t]) / 2
    h = 2 * w * crista
    e, c, d = P - L * w[:, None] - M * afunda, P + M * h[:, None], P + L * w[:, None] - M * afunda
    m = k - 1                                                # a última linha vira um ponto só
    V = np.vstack([np.stack([e[:m], c[:m], d[:m]], 1).reshape(-1, 3), P[-1:]])
    F, U = [], []
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = lambda i, j: ((j - 1) * w[min(i, m - 1)] * 1.12, -s[i])  # noqa: E731
    for i in range(m - 1):
        for j in range(2):
            a, b = i * 3 + j, i * 3 + j + 1
            F.append([a, a + 3, b + 3, b])
            U.append([u(i, j), u(i + 1, j), u(i + 1, j + 1), u(i, j + 1)])
    p = len(V) - 1
    for j in range(2):
        a = (m - 1) * 3 + j
        F.append([a, p, a + 1, -1])
        U.append([u(m - 1, j), (0, -s[-1]), u(m - 1, j + 1), (0, 0)])
    IL = [0] * len(F)
    if fecha:                                                # barriga plana: e -> d
        off = 4 * w.max()
        for i in range(m - 1):
            a, b = i * 3, i * 3 + 2
            F.append([a, b, b + 3, a + 3])
            U.append([(off + w[i], -s[i]), (off - w[i], -s[i]), (off - w[i + 1], -s[i + 1]), (off + w[i + 1], -s[i + 1])])
            IL.append(1)
        a = (m - 1) * 3
        F.append([a, a + 2, p, -1])
        U.append([(off + w[m - 1], -s[m - 1]), (off - w[m - 1], -s[m - 1]), (off, -s[-1]), (0, 0)])
        IL.append(1)
    C = cores(t) if callable(cores) else _tres(cores, t)
    cv = np.vstack([np.stack([C[:m] * lado, C[:m], C[:m] * lado], 1).reshape(-1, 3), C[-1:]])
    g = Malha(V, np.array(F), np.array(U), sup, cv, ilha=np.array(IL))
    if massa:                                                # sombreia com a normal da massa, não com a da tira
        g.Nc = np.vstack([np.repeat(N[:m], 3, 0), N[-1:]])
        lat = np.vstack([np.stack([-L[:m], 0 * L[:m], L[:m]], 1).reshape(-1, 3), 0 * L[-1:]])
        g.Nc = unit(g.Nc * massa + (1 - massa) * lat) 
    # orientação: a crista olha para M
    f = g.F[0]
    if np.cross(g.V[f[1]] - g.V[f[0]], g.V[f[2]] - g.V[f[0]]) @ M[0] < 0:
        g.inverter()
    return g


def _tres(c, t):
    r, m, p = (np.asarray(x) for x in c)
    a = mistura(np.tile(r, (len(t), 1)), np.tile(m, (len(t), 1)), liso(.05, .5, t))
    return mistura(a, np.tile(p, (len(t), 1)), liso(.55, 1, t))


_ = juntar


# ==========================================================================
# Cabelo e barba: calota com volume + mechas no contorno
# ==========================================================================
def calota(corpo, campo, altura, sup, cor, tris, telha=None, voltas=3, alisar=4, sombra=.45, nome="cabelo", peso=None, V=None, chave=None):
    """Volume que sai da pele onde campo(V) > 0 (m até a borda): almofada de `altura(V)`, com tufos em relevo.
    telha = (larg, comp, linha, relevo, semente). Devolve (baixa, alta)."""
    from . import malha as M
    from .superficies import telha as T_
    a = corpo.alta.copia()
    if V is not None:
        a.V = V
    d = campo(a.V)
    dom = a.W[:, [corpo.i("Head"), corpo.i("Neck")]].sum(1) > .5
    f = (d[np.maximum(a.F, 0)] > -.02).all(1) & dom[np.maximum(a.F, 0)].all(1) & (a.sup == 0)
    m = a.filtra(f)
    W = m.W
    m.UV[:] = 0
    m = M.subdividir(m, 1)
    m.alisar(alisar, .5)
    m = M.subdividir(m, 1)
    m = M.recortar(m, campo(m.V))
    m = M.desdobrar(m, (m.centros()[:, 0] > 0).astype(int) if chave is None else chave(m))
    uv = np.zeros((len(m.V), 2))
    q = m.F >= 0
    uv[m.F[q]] = m.UV[q]
    N = m.normais(6)
    e = np.sqrt(liso(-.002, .014, campo(m.V)))
    h = altura(m.V)
    tf = 0.5
    if telha is not None:
        tf, _, _ = T_(uv[:, 0], uv[:, 1], telha[0], telha[1], telha[2], semente=telha[4], onda=.2)
        h = h + telha[3] * (tf - .45)
    m.V = m.V + N * (h * e - .0012 * (1 - e))[:, None]
    m.alisar(voltas - 2 if voltas > 2 else 1, .4)
    m.sup[:] = M.sup_id(sup)
    m.cor = np.asarray(cor) * (1 - sombra + sombra * 1.6 * np.broadcast_to(tf, len(m.V)))[:, None]
    m.nome = nome
    b = M.reduzir(m, tris, peso(m.V) if peso else None)
    del W
    return b, m


def plantar(chao, pontos, dirs, comp, larg, sup, cores, n=3, altura=(-.003, .004, .002), queda=.1, crista=.22, fecha=False, massa=.6, semente=0, onda=.003, giro=.4, grav=None):
    """Mechas em pontos dados: comp, larg = números ou listas. Devolve Malha."""
    r = np.random.default_rng(semente)
    ms = []
    for i, (p, d) in enumerate(zip(pontos, dirs)):
        L = comp[i] if np.ndim(comp) else comp
        w = larg[i] if np.ndim(larg) else larg
        f, a = r.uniform(0, 6.28), onda * r.uniform(.5, 1.4)
        P_, N = pentear(chao, p, d, L, n, lambda t: altura[0] + (altura[1] - altura[0]) * float(liso(0, .45, t)) + altura[2] * t ** 2, queda=queda, onda=lambda t: a * np.sin(f + 4.4 * t) * (.2 + t))
        t_ = 1 + .10 * r.normal()
        g = tira(P_, N, lambda t: w * (1 - .55 * float(liso(.3, 1, t))) * (.75 + .25 * float(liso(0, .3, t))), sup, tuple(np.asarray(c) * t_ for c in cores), crista=crista, giro=r.normal(0, giro), fecha=fecha, afunda=.002, massa=massa, lado=.78)
        g.UV[:, :, 0] += .05 * i
        ms.append(g)
    return juntar(ms, sup)


def enxugar(m, outras, limite=.30, area=2.0e-5):
    """Tira as mechas soltas que mostram o avesso (uma face só: viram um risco escuro). Para cada face, 26 direções
    por trás; se de alguma ela é vista sem nada na frente, conta. `limite`: fração da área da mecha."""
    T, of, _ = m.tris()
    tudo = juntar([m, *outras]).bvh()
    A, B, C_ = (m.V[T[:, k]] for k in range(3))
    n = np.cross(B - A, C_ - A)
    ar = np.linalg.norm(n, axis=1) / 2
    n, ce = unit(n), (A + B + C_) / 3
    D = unit(np.array([[np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)] for e in (0., .35, .9) for a in np.linspace(0, 2 * np.pi, 9)[:-1]]))
    ve = np.zeros(len(T))
    for i in range(len(T)):
        k = 0
        for d in D[D @ n[i] < -.25]:
            k += tudo.ray_cast(Vector(ce[i] + d * 6e-4), Vector(d), .25)[0] is None
        ve[i] = k >= 2
    pai = np.arange(len(m.V))                                # componentes ligadas

    def raiz(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]
            i = pai[i]
        return i
    for t in T:
        a = raiz(t[0])
        for b in t[1:]:
            pai[raiz(b)] = a
    comp = np.array([raiz(t[0]) for t in T])
    fora = [k for k in np.unique(comp) if (comp == k).sum() < 40 and (ar * ve)[comp == k].sum() > max(limite * ar[comp == k].sum(), area)]
    fica = np.ones(len(m.F), bool)
    fica[of[np.isin(comp, fora)]] = False
    return m.filtra(fica), len(fora)


def sobrancelhas(chao, x0, x1, arco, largura, sobe, cor, passos=9, y=-.20):
    """Duas sobrancelhas de contorno limpo, espelhadas: fita que segue o arco, afina na ponta de fora, com o meio mais
    alto e as beiras coladas na pele. arco(u): z ao longo (u de 0, no nariz, a 1); sobe: (direita, esquerda) em m."""
    ms = []
    u = np.linspace(0, 1, passos)
    w = largura / 2 * np.interp(u, [0, .10, .45, .75, 1], [.62, .92, 1., .72, .10])
    for s, dz in ((-1, sobe[0]), (1, sobe[1])):
        P_ = []
        for v, alt in ((-1, .0002), (0, .0013), (1, .0002)):
            l_ = []
            for ui, wi in zip(u, w):
                h = chao.ray_cast(Vector((s * (x0 + (x1 - x0) * ui), y, float(arco(ui)) + dz + v * wi)), Vector((-.0 * s, 1, 0)), .3)
                l_.append(np.array(h[0]) + np.array(h[1]) * alt)
            P_.append(l_)
        g = grade(np.array(P_), "cabelo", np.array([.95, 1.1, .95])[:, None, None] * np.ones((3, passos, 1)) * cor, nome="sobrancelha", ilha=int(s > 0))
        if g.normais()[:, 1].mean() > 0:
            g.inverter()
        ms.append(g)
    return juntar(ms, "sobrancelha")
