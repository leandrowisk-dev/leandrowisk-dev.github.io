"""A malha do jogo: poucos triângulos por peça, assentes na forma pesada.

Cada osso é reduzido sozinho, com o seu orçamento: quádricas com pesos (mais malha onde o olho pousa, meia peça espelhada quando é
simétrica) e, no fim, os vértices são postos por mínimos quadrados sobre a superfície pesada. Medido nesta besta, isso erra metade do que
erram os anéis ao longo do osso com os mesmos triângulos. Chifres, corda, argola, corrente, olhos, raízes e mortalha são feitos à mão."""
from __future__ import annotations

import math
from types import SimpleNamespace as Ns

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.sparse import coo_matrix, vstack as svstack
from scipy.sparse.linalg import spsolve

A = lambda *p: np.array(p, float)  # noqa: E731


def un(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def arvore(V, F):
    return BVHTree.FromPolygons(np.asarray(V, float).tolist(), np.asarray(F).tolist())


def junta(*malhas):
    V, F, n = [], [], 0
    for v, f in malhas:
        V.append(np.asarray(v, float))
        F.append(np.asarray(f) + n)
        n += len(v)
    return np.vstack(V), np.vstack(F)


def volume(V, F):
    c = V - V.mean(0)
    return np.einsum("ij,ij->i", c[F[:, 0]], np.cross(c[F[:, 1]], c[F[:, 2]])).sum() / 6


# ==========================================================================
# Ajuste à forma pesada
# ==========================================================================
def amostra(V, F, n, sem=0):
    rg = np.random.default_rng(sem)
    a = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)
    k = rg.choice(len(F), n, p=a / a.sum())
    r = np.sqrt(rg.uniform(0, 1, n))
    s = rg.uniform(0, 1, n)
    return V[F[k, 0]] * (1 - r)[:, None] + V[F[k, 1]] * (r * (1 - s))[:, None] + V[F[k, 2]] * (r * s)[:, None]


def _perto(T, P, lim=9.):
    out = np.zeros((len(P), 3))
    f = np.zeros(len(P), int)
    d = np.zeros(len(P))
    for i, p in enumerate(P.tolist()):
        c, _, k, e = T.find_nearest(p, lim)
        out[i], f[i], d[i] = c, k, e
    return out, f, d


def _bari(P, A_, B, C):
    a, b, c = B - A_, C - A_, P - A_
    d00, d01, d11, d20, d21 = (a * a).sum(1), (a * b).sum(1), (b * b).sum(1), (c * a).sum(1), (c * b).sum(1)
    e = d00 * d11 - d01 ** 2 + 1e-18
    v, w = (d11 * d20 - d01 * d21) / e, (d00 * d21 - d01 * d20) / e
    return np.stack([1 - v - w, v, w], 1)


def ajusta(V, F, alto, voltas=4, n=None, segura=.10, plano=None, fixos=None):
    """Mexe nos vértices para a malha limpa ficar o mais perto possível da pesada. plano = vértices que ficam em x 0."""
    V = V.copy()
    n = n or int(np.clip(len(F) * 14, 1200, 9000))
    P = amostra(*alto, n, 3)
    m = len(V)
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    e = np.unique(np.sort(e, 1), axis=0)
    g = np.bincount(e.ravel(), minlength=m).astype(float)
    r = np.r_[e[:, 0], e[:, 1], np.arange(m)]
    c = np.r_[e[:, 1], e[:, 0], np.arange(m)]
    L = coo_matrix((np.r_[-1 / g[e[:, 0]], -1 / g[e[:, 1]], np.ones(m)], (r, c)), (m, m)).tocsr()
    k = n / m
    for _ in range(voltas):
        Q, f, _ = _perto(arvore(V, F), P)
        W = np.clip(_bari(Q, *(V[F[f, i]] for i in range(3))), 0, 1)
        B = coo_matrix((W.ravel(), (np.repeat(np.arange(n), 3), F[f].ravel())), (n, m)).tocsr()
        a1, a2 = math.sqrt(k * segura), math.sqrt(k * segura)
        I = coo_matrix((np.ones(m), (range(m), range(m))), (m, m)).tocsr()
        M = svstack([B, L * a1, I * a2])
        D = np.vstack([P, (L @ V) * a1, V * a2])
        X = np.stack([spsolve((M.T @ M).tocsc(), M.T @ D[:, i]) for i in range(3)], 1)
        if plano is not None:
            X[plano, 0] = 0
        if fixos is not None:
            X[fixos] = V[fixos]
        V = X
    return V


def erro(V, F, alto, n=3000):
    """(médio, p95) em mm, da pesada para a limpa."""
    d = _perto(arvore(V, F), amostra(*alto, n, 9))[2] * 1000
    return round(float(d.mean()), 1), round(float(np.percentile(d, 95)), 1)


# ==========================================================================
# Anéis
# ==========================================================================
def _curva(pts, n):
    from scipy.interpolate import CubicSpline
    p = np.asarray(pts, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    if len(p) == 2:
        return p[0] + (p[1] - p[0]) * np.linspace(0, 1, n)[:, None]
    return CubicSpline(s, p)(np.linspace(0, s[-1], n))


def _quadro(C, ref):
    T = un(np.gradient(C, axis=0))
    ref = np.broadcast_to(np.asarray(ref, float), C.shape)
    N = un(ref - T * (T * ref).sum(1, keepdims=True))
    return T, N, np.cross(T, N)


def perfil(alto, eixo, ref, n, fase=0., denso=61, centra=True, folga=.012):
    """Raios vindos de fora: raio r[k, j] em `denso` secções. Se `centra`, o eixo passa pelo meio de cada secção."""
    V, F = alto
    T = arvore(V, F)
    e = np.asarray(eixo, float)
    # estica o eixo até às pontas da peça
    for a, b in ((0, 1), (-1, -2)):
        d = un(e[a] - e[b])
        q = (V - e[a]) @ d
        perto = np.linalg.norm(V - e[a] - q[:, None] * d, axis=1) < .30
        e[a] = e[a] + d * (q[perto].max() if len(e) == 2 or a == 0 or True else 0)
    C = _curva(e, denso)
    T_, N, B = _quadro(C, ref)
    q = fase + np.arange(n) * 2 * math.pi / n
    Dd = N[:, None] * np.cos(q)[None, :, None] + B[:, None] * np.sin(q)[None, :, None]
    u = np.linspace(0, 1, denso)
    for _ in range(3 if centra else 1):
        R = np.zeros((denso, n))
        for k in range(denso):
            c = C[k] + T_[k] * ((folga if k == 0 else 0) - (folga if k == denso - 1 else 0))
            for j in range(n):
                o = c + Dd[k, j] * .9
                h = T.ray_cast(Vector(o), Vector(-Dd[k, j]), 1.2)
                R[k, j] = .9 - h[3] if h[0] is not None else np.nan
        if centra:
            X = C[:, None] + Dd * np.nan_to_num(R)[:, :, None]
            ok = np.isfinite(R).all(1)
            m = np.where(ok[:, None], X.mean(1), np.nan)
            for i in range(3):
                m[:, i] = np.interp(u, u[ok], m[ok, i])
            from scipy.ndimage import gaussian_filter1d
            d = gaussian_filter1d(m - C, 1.5, axis=0, mode="nearest")
            C = C + (d - T_ * (d * T_).sum(1, keepdims=True))
    ok = np.isfinite(R).all(1)
    for j in range(n):
        R[:, j] = np.interp(u, u[ok], R[ok, j])
    return Ns(C=C, D=Dd, R=np.maximum(R, .002), u=u, T=T_, bvh=T)


def escolhe(X, k):
    """k secções (com a primeira e a última) que menos erram quando se liga em linha recta. X = (m, ...)."""
    m = len(X)
    Y = X.reshape(m, -1)
    custo = np.full((m, m), np.inf)
    for i in range(m - 1):
        for j in range(i + 1, m):
            t = ((np.arange(i, j + 1) - i) / (j - i))[:, None]
            custo[i, j] = ((Y[i] * (1 - t) + Y[j] * t - Y[i:j + 1]) ** 2).sum()
    D, P = np.full((k, m), np.inf), np.zeros((k, m), int)
    D[0, 0] = 0
    for q in range(1, k):
        for j in range(q, m):
            c = D[q - 1, :j] + custo[:j, j]
            P[q, j] = c.argmin()
            D[q, j] = c.min()
    out = [m - 1]
    for q in range(k - 1, 0, -1):
        out.append(P[q, out[-1]])
    return out[::-1]


def pele(X, polos=(None, None)):
    """Anéis X (k, n, 3) -> malha fechada; polo = ponto da ponta (leque) ou None (tampa lisa). Diz também o corte para a UV."""
    k, n = X.shape[:2]
    V = X.reshape(-1, 3)
    F, cortes = [], set()
    for i in range(k - 1):
        for j in range(n):
            a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j
            if np.linalg.norm(V[a] - V[c]) <= np.linalg.norm(V[b] - V[d]):
                F += [(a, b, c), (a, c, d)]
            else:
                F += [(a, b, d), (b, c, d)]
        cortes.add((i * n, (i + 1) * n))
    for q, (i0, p) in enumerate(((0, polos[0]), ((k - 1) * n, polos[1]))):
        an = [i0 + j for j in range(n)]
        if p is None:                                         # tampa em leque alternado
            a, b = 1, n - 1
            tri, vez = [(an[0], an[1], an[-1])], True
            while b - a > 1:
                if vez:
                    tri.append((an[a], an[a + 1], an[b]))
                    a += 1
                else:
                    tri.append((an[a], an[b - 1], an[b]))
                    b -= 1
                vez = not vez
            tri = [t if t[1] != t[2] else None for t in tri]
        else:
            V = np.vstack([V, p])
            tri = [(an[j], an[(j + 1) % n], len(V) - 1) for j in range(n)]
        F += [(t[0], t[2], t[1]) if q == 0 else t for t in tri]
        for j in range(n):
            if j != n // 2:
                cortes.add(tuple(sorted((an[j], an[(j + 1) % n]))))
    F = np.array(F)
    if volume(V, F) < 0:
        F = F[:, ::-1]
    return V, F, cortes


def aneis(alto, eixo, ref, n, k, polos=(False, False), fase=0., centra=True, bojo=.5, pontas=(.0, .0), segura=.10, voltas=3, escada=0.):
    """Peça comprida: k anéis de n lados. bojo = quanto se engorda o polígono para não perder volume."""
    p = perfil(alto, eixo, ref, n, fase, centra=centra)
    m = len(p.u)
    a, b = int(round(pontas[0] * (m - 1))) + 1, m - 2 - int(round(pontas[1] * (m - 1)))
    X = p.C[:, None] + p.D * (p.R * (1 + bojo * (1 / math.cos(math.pi / n) - 1)))[:, :, None]
    s = [a + i for i in escolhe(X[a:b + 1], k)]
    Y = X[s].copy()
    if escada:                                               # ressaltos no contorno (anéis do chifre)
        f = 1 + escada * np.where(np.arange(k) % 2, 1, -1) * np.clip(1.25 - 1.6 * np.arange(k) / k, 0, 1)
        Y = p.C[s][:, None] + (Y - p.C[s][:, None]) * f[:, None, None]
    V, F, c = pele(Y, tuple((p.C[0], p.C[-1])[i] if polos[i] else None for i in (0, 1)))
    if voltas:
        V = ajusta(V, F, alto, voltas, segura=segura)
    return V, F, c


# ==========================================================================
# Quádricas com pesos
# ==========================================================================
def _objeto(V, F):
    me = bpy.data.meshes.new("_r")
    me.from_pydata(np.asarray(V).tolist(), [], np.asarray(F).tolist())
    o = bpy.data.objects.new("_r", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def _le(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    me.calc_loop_triangles()
    V = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", V)
    F = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", F)
    e.to_mesh_clear()
    m = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(m)
    return V.reshape(-1, 3).astype(float), F.reshape(-1, 3)


def limpa_soltos(V, F):
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]
    us, inv = np.unique(F, return_inverse=True)
    return V[us], inv.reshape(-1, 3)


def reduz(alto, alvo, peso=None, meio=False, voltas=4, segura=.10, funde=0.):
    """Quádricas até `alvo` triângulos. peso(V) de 0 a 1 = quanto se quer guardar ali. meio = faz metade (x > 0) e espelha.
    funde = tamanho do voxel (m) para soldar primeiro várias pedras num bloco."""
    V, F = alto
    if funde:
        o = _objeto(V, F)
        md = o.modifiers.new("v", "REMESH")
        md.mode, md.voxel_size = "VOXEL", funde
        V, F = _le(o)
    if meio:
        import bmesh
        bm = bmesh.new()
        me = bpy.data.meshes.new("_m")
        me.from_pydata(V.tolist(), [], F.tolist())
        bm.from_mesh(me)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True, dist=1e-6)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()
        V = np.array([v.co for v in me.vertices])
        F = np.array([p.vertices for p in me.polygons])
        bpy.data.meshes.remove(me)
        alvo = alvo // 2
    lado = (V, F)
    o = _objeto(V, F)
    if peso is not None:
        w = np.clip(peso(V), 0, 1)
        g = o.vertex_groups.new(name="p")
        for q in range(21):
            i = np.where(np.round(w * 20) == q)[0]
            if len(i):
                g.add(i.tolist(), 1 - q / 20, "REPLACE")
    d = o.modifiers.new("d", "DECIMATE")
    d.ratio = min(1, alvo / len(F))
    if peso is not None:
        d.vertex_group, d.vertex_group_factor = "p", 1.0
    d.use_collapse_triangulate = True
    V, F = limpa_soltos(*_le(o))
    if not meio:
        return (ajusta(V, F, alto if not funde else lado, voltas, segura=segura), F, set()) if voltas else (V, F, set())
    borda = np.where(np.abs(V[:, 0]) < .012)[0]
    # só conta como plano o que está na beira aberta
    e = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
    u, c = np.unique(e, axis=0, return_counts=True)
    aberta = np.unique(u[c == 1])
    borda = np.intersect1d(borda, aberta)
    V[borda, 0] = 0
    if voltas:
        V = ajusta(V, F, lado, voltas, segura=segura, plano=borda)
    n = len(V)
    mapa = np.arange(n) + n
    mapa[borda] = borda
    V2 = np.vstack([V, V * [-1, 1, 1]])
    return (*limpa_soltos(V2, np.vstack([F, mapa[F][:, ::-1]])), set())


# ==========================================================================
# Peças feitas à mão
# ==========================================================================
def _grelha(X, fecha=True):
    """Faces de uma grelha (k, n, 3); fecha = a última coluna liga à primeira."""
    k, n = X.shape[:2]
    F = []
    for i in range(k - 1):
        for j in range(n if fecha else n - 1):
            a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j
            F += [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
    return X.reshape(-1, 3), np.array(F)


def cabo(pts, r, n, k, fase=0.):
    """Tubo com ponta em bico: k anéis de n lados. r = número ou lista."""
    C = _curva(pts, 40)
    T, N, B = _quadro(C, (.13, 1, .07))
    q = fase + np.arange(n) * 2 * math.pi / n
    s = np.linspace(0, 39, k).round().astype(int)
    rr = np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)) * (1 + .5 * (1 / math.cos(math.pi / n) - 1))
    X = C[s][:, None] + rr[:, None, None] * (N[s][:, None] * np.cos(q)[None, :, None] + B[s][:, None] * np.sin(q)[None, :, None])
    return pele(X, (None, C[-1] + T[-1] * rr[-1] * .5))[:2]


def aro(C, r, n, k):
    """Anel de ferro: k troços de n lados pela linha fechada C."""
    i = np.linspace(0, len(C), k, endpoint=False).round().astype(int)
    c = C.mean(0)
    P = c + (C[i] - c) * (1 + .5 * (1 / math.cos(math.pi / k) - 1))
    nn = un(np.cross(C[0] - c, C[len(C) // 4] - c))
    T = un(np.roll(P, -1, 0) - np.roll(P, 1, 0))
    N = np.cross(T, nn)
    q = np.arange(n) * 2 * math.pi / n
    R = r * (1 + .6 * (1 / math.cos(math.pi / n) - 1))
    X = P[:, None] + R * (N[:, None] * np.cos(q)[None, :, None] + nn[None, None] * np.sin(q)[None, :, None])
    V, F = _grelha(np.concatenate([X, X[:1]]))
    F = F % (k * n)
    V = V[:k * n]
    return V, (F if volume(V, F) > 0 else F[:, ::-1])


def voltas_corda(alto, a, b, voltas, larg, lin):
    """As voltas da corda numa só folha em hélice, com um cume por volta. larg = colunas à roda; lin = linhas por volta (2 = vale e cume)."""
    T = arvore(*alto)
    d = un(b - a)
    u = un(A(0, 0, 1) - d * d[2])
    v = np.cross(d, u)
    H = np.linalg.norm(b - a)
    m = voltas * lin + 1
    X = np.zeros((m, larg + 1, 3))
    for j in range(larg + 1):
        q = 2 * math.pi * j / larg
        dr = u * math.cos(q) + v * math.sin(q)
        for i in range(m):
            t = (i / lin - .5 + j / larg) / voltas
            beira = i in (0, m - 1)
            c = a + d * H * t
            h = T.ray_cast(Vector(c + dr * .8), Vector(-dr), .8)
            r = .8 - h[3] if h[0] is not None and .8 - h[3] > .2 else .30
            if lin == 2:
                r = max(r, .335) if i % 2 else min(r, .305)
            X[i, j] = c + dr * (.285 if beira else r * 1.01)
    return _grelha(X, False)


def olho(c, olhar, n, k):
    """Brasa: gota achatada no fundo da órbita, com a ponta puxada para cima e para fora."""
    z = un(A(0, 0, 1) - olhar * olhar[2])
    x = np.cross(z, olhar)
    X = []
    for i in range(k):
        f = math.pi * (i + 1) / (k + 1)
        h = -math.cos(f)
        r = math.sin(f) * (1 - .22 * h)
        s = np.arange(n) * 2 * math.pi / n
        X.append(c + z * (.056 * h + (.020 if h > .5 else 0)) + x * (np.cos(s) * r * .046)[:, None] + olhar * (np.sin(s) * r * .030 + .010 * max(h, 0))[:, None])
    V, F, _ = pele(np.array(X), (c - z * .056, c + z * .098 + olhar * .014))
    return V, F


def mortalha(info, passo, simp, ruga=0.):
    """O pano simulado, recortado: contorno de `vivo` (com o desfiado largo), simplificado, e pontos por dentro onde o pano dobra."""
    import campo as C
    from mathutils.geometry import delaunay_2d_cdt
    from scipy.ndimage import map_coordinates, gaussian_filter
    from skimage.measure import approximate_polygon, find_contours
    G, tela, vivo = info.pano, info.tela, info.vivo
    m, n = vivo.shape
    e = 4
    iy, ix = np.meshgrid(np.linspace(0, m - 1, (m - 1) * e + 1), np.linspace(0, n - 1, (n - 1) * e + 1), indexing="ij")
    t = np.stack([map_coordinates(tela[..., i], [iy, ix], order=1) for i in (0, 1)], -1)
    pz = np.concatenate([t * 1000, np.zeros((*t.shape[:2], 1))], -1).reshape(-1, 3)
    w = map_coordinates(vivo, [iy, ix], order=1) + .085 * C.ruido(pz.astype(np.float32), (90, 230, 100), 5).reshape(iy.shape)
    w = gaussian_filter(w, 1.0)
    w[[0, -1]], w[:, [0, -1]] = -.1, -.1
    laços = []
    for c in find_contours(w, 0.0):
        p = c[:, ::-1] / e * [2.30 / (n - 1), 1.55 / (m - 1)]                 # em metros da tela
        x, y = p[:, 0], p[:, 1]
        ar = abs(np.sum(x * np.roll(y, -1) - y * np.roll(x, -1))) / 2
        if ar > (.35 if not laços else passo ** 2 * .5) or ar > .02:
            q = approximate_polygon(p, simp)
            if len(q) > 4:
                laços.append(q[:-1])
    laços.sort(key=lambda q: -np.ptp(q[:, 0]))
    P = [k for q in laços for k in q]
    E, a = [], 0
    for q in laços:
        E += [(a + i, a + (i + 1) % len(q)) for i in range(len(q))]
        a += len(q)
    amostra_w = lambda q: map_coordinates(w, [np.array(q)[:, 1] / 1.55 * (m - 1) * e, np.array(q)[:, 0] / 2.30 * (n - 1) * e], order=1)  # noqa: E731
    mundo = lambda q: np.stack([map_coordinates(G[..., i], [np.array(q)[:, 1] / 1.55 * (m - 1), np.array(q)[:, 0] / 2.30 * (n - 1)], order=1) for i in range(3)], 1)  # noqa: E731
    gx, gy = np.meshgrid(np.arange(passo / 2, 2.30, passo), np.arange(passo / 2, 1.55, passo))
    gx[1::2] += passo / 2
    D = np.stack([gx.ravel(), gy.ravel()], 1)
    D = D[(D[:, 0] < 2.28)]
    from scipy.spatial import cKDTree
    D = D[(amostra_w(D) > .02) & (cKDTree(np.array(P)).query(D)[0] > passo * .45)]
    todos = [Vector(p) for p in P] + [Vector(p) for p in D.tolist()]
    v2, _, f2, *_ = delaunay_2d_cdt(todos, E, [], 0, 1e-5)
    v2 = np.array([tuple(v) for v in v2])
    F = np.array([f for f in f2 if len(f) == 3])
    F = F[amostra_w(v2[F].mean(1)) > 0]
    us, inv = np.unique(F, return_inverse=True)
    v2, F = v2[us], inv.reshape(-1, 3)
    return mundo(v2), F, v2


# ==========================================================================
# As duas versões
# ==========================================================================
#            peça: (cheia, leve) por osso; as pares contam-se uma vez
ALVO = {"cranio": (2800, 900), "queixo": (1200, 300), "bacia": (820, 190), "femur_E": (400, 116), "tibia_E": (300, 92), "fibula_E": (170, 48), "patela_E": (80, 20), "omoplata_E": (500, 124),
        "umero_E": (450, 140), "radio_E": (325, 106), "cubito_E": (325, 106), "carpo_E": (330, 84), "tarso_E": (170, 0), "peito_do_pe_E": (0, 96), "terra_1": (60, 0), "terra_2": (120, 0)}
for _d in ("Index", "Middle", "Ring", "Pinky"):
    ALVO |= {f"{_d}1_E": (124, 60), f"{_d}2_E": (124, 58), f"{_d}3_E": (104, 0), f"{_d}4_E": (66, 0), f"{_d}34_E": (0, 42)}
ALVO |= {"Thumb1_E": (124, 60), "Thumb2_E": (124, 60), "Thumb3_E": (80, 40)}
ALVO |= {f"metatarso{i}_E": (34, 0) for i in range(1, 6)} | {f"dedo_pe{i}_E": (32, 10) for i in range(1, 6)}
ALVO |= {f"costela_{i}_E": (216, 84 if 1 < i < 6 else 78) for i in range(1, 7)} | {f"crista_{i}": (200, 60) for i in range(1, 6)}
ALVO |= {f"vertebra_{i:02d}": (170, 48) if i <= 5 or i > 10 else (140, 24) for i in range(1, 13)}


def _peso_cranio(V):
    """Mais malha na órbita, na testa e no nariz; menos por baixo e atrás."""
    import forma as FO
    q = (V - FO.CRANIO) @ FO.R_CRANIO * 1000 / FO.S_CRANIO / [1.22, .94, 1.08]
    x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    g = lambda c, r: np.exp(-(((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) / r ** 2))  # noqa: E731
    w = .22 + .8 * g((86, -40, 24), 46) + .55 * g((14, -270, -40), 70) + .3 * g((30, -330, -80), 40)
    return np.clip(w * np.where(z < -48, .45, 1) * np.where(y > 90, .6, 1), 0, 1)


def _peso_queixo(V):
    import forma as FO
    q = (V - FO.CRANIO) @ FO.R_CRANIO * 1000 / FO.S_CRANIO
    return np.clip(.30 + .6 * np.exp(-((q[:, 1] + 300) / 70) ** 2), 0, 1)


def montar(pecas, info, versao):
    """Junta tudo. Devolve lista de peças limpas: nome, V, F, osso ou W (peso por osso), grupo, mat, alto (nomes das pesadas), par, uv."""
    k = 0 if versao == "cheia" else 1
    D = {p.nome: p for p in pecas}
    out = []

    def mais(nome, V, F, osso, grupo, mat, alto, W=None, uv=None, espelha=False):
        p = Ns(nome=nome, V=np.asarray(V, float), F=np.asarray(F, int), osso=osso, grupo=grupo, mat=mat, alto=alto, W=W, uv=uv, par=None)
        out.append(p)
        if espelha:
            d = lambda s: s[:-2] + "_D" if s.endswith("_E") else s  # noqa: E731
            q = Ns(**vars(p))
            q.V, q.F, q.par, q.nome, q.osso, q.alto = p.V * A(-1, 1, 1), p.F[:, ::-1], nome, d(nome), d(osso), [d(a) for a in alto]
            out.append(q)
        return p
    grupos = {"carpo_E": [f"carpo{i}_E" for i in range(1, 8)], "peito_do_pe_E": ["tarso_E"] + [f"metatarso{i}_E" for i in range(1, 6)]} | {f"{d}34_E": [f"{d}3_E", f"{d}4_E"] for d in ("Index", "Middle", "Ring", "Pinky")}
    for nome, alvo in ALVO.items():
        if not alvo[k]:
            continue
        alto = grupos.get(nome, [nome])
        P = [D[a] for a in alto]
        a = junta(*[(p.V, p.F) for p in P])
        kw = {}
        if nome == "cranio":
            kw = dict(peso=_peso_cranio, meio=True)
        elif nome == "queixo":
            kw = dict(peso=_peso_queixo, meio=True)
        elif nome == "bacia":
            kw = dict(meio=True)
        elif nome in grupos:
            kw = dict(funde=.012 if nome[-4:] == "34_E" or not k else .018)
        V, F, _ = reduz(a, alvo[k], **kw)
        mais(nome, V, F, P[0].osso, P[0].grupo, P[0].mat, alto, espelha=nome.endswith("_E"))
    # chifres: anéis, com os ressaltos no contorno
    c = D["chifre_E"]
    V, F, _ = aneis((c.V, c.F), c.eixo, (0, 0, 1), *((12, 32), (8, 15))[k], polos=(False, True), centra=False, voltas=0, escada=(.016, .030)[k])
    mais("chifre_E", V, F, "cabeca", "chifres", "chifre", ["chifre_E"], espelha=True)
    # olhos
    for l, s in (("E", 1), ("D", -1)):
        V, F = olho(info.olho * A(s, 1, 1), info.olhar * A(s, 1, 1), *((8, 5), (6, 2))[k])
        mais("olho_" + l, V, F, "olhos", "olhos", "olho", [], uv="ponto")
    # ferro
    g = D["argola"].V.reshape(40, 14, 3).mean(1)
    mais("argola", *aro(g, .020, (6, 3)[k], (18, 10)[k]), "sec_argola", "argola_e_corrente", "ferro", ["argola"])
    for i in range(1, 5):
        g = D[f"elo_{i}"].V.reshape(28, 10, 3).mean(1)
        mais(f"elo_{i}", *aro(g, .020, (4, 3)[k], (8, 6)[k]), D[f"elo_{i}"].osso, "argola_e_corrente", "ferro", [f"elo_{i}"])
    # corda
    c = D["voltas"]
    V, F = voltas_corda((c.V, c.F), *info.voltas, 4, (16, 8)[k], 2)
    mais("voltas", V, F, "pescoco_1", "corda", "corda", ["voltas"])
    for i, p in enumerate(info.pontas):
        V, F = cabo(p, .034, (5, 3)[k], ((8, 6), (5, 4))[k][i])
        t = np.clip((p[0][2] - V[:, 2]) / .20, 0, 1)
        W = {"pescoco_1": 1 - t, f"sec_corda_{i + 1}": t}
        mais(f"ponta_{i + 1}", V, F, f"sec_corda_{i + 1}", "corda", "corda", [f"ponta_{i + 1}"], W=W)
    # raízes: só na cheia, as mais compridas
    if not k:
        r = sorted(range(14), key=lambda i: -np.linalg.norm(info.raizes[i][1] - info.raizes[i][0]))[:7]
        for i in r:
            h = D[f"raiz_{i + 1:02d}"]
            rr = info.raizes[i][2]
            # o tronco da raiz é o primeiro tubo da malha pesada: 9 lados por secção
            n_ = len(h.V)
            q = h.V[: n_ - n_ % 9].reshape(-1, 9, 3)
            passo = np.linalg.norm(np.diff(q.mean(1), axis=0), axis=1)
            fim = int(np.argmax(passo > .08)) if (passo > .08).any() else len(q) - 1
            c = q[: fim + 1].mean(1)
            mais(h.nome, *cabo(c[np.linspace(0, len(c) - 1, 5).round().astype(int)], [rr, rr * .85, rr * .6, rr * .25], 3, 4), h.osso, "terra_e_raizes", "raiz", [h.nome])
    # mortalha
    V, F, uv = mortalha(info, *((.094, .014), (.200, .040))[k])
    mais("mortalha", V, F, "lombo", "mortalha", "mortalha", [], W=_pesos_pano(V), uv=uv)
    return out


def _pesos_pano(V):
    """Em cima segue a espinha (peito, lombo, bacia, conforme o y); os lados e a ponta de trás passam para os ossos do pano."""
    s = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))  # noqa: E731
    x, y, z = V.T
    pei, pel = 1 - s(.45, .75, y), s(.95, 1.25, y)
    lom = 1 - pei - pel
    lado = s(.24, .62, np.abs(x)) * s(1.95, 1.55, z)
    tras = s(1.28, 1.55, y) * (1 - lado)
    livre = lado + tras
    W = {"sec_mortalha_E": lado * (x > 0), "sec_mortalha_D": lado * (x <= 0), "sec_mortalha_1": tras, "peito": pei * (1 - livre), "lombo": lom * (1 - livre), "pelvis": pel * (1 - livre)}
    M = np.stack(list(W.values()), 1)
    corte = np.sort(M, 1)[:, -4][:, None]
    M = np.where((M >= corte) & (M > .01), M, 0)
    M /= M.sum(1, keepdims=True)
    return dict(zip(W, M.T))
