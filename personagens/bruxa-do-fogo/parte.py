"""O que todas as peças usam: `Parte`, redução guiada pela forma fina, normais, pesos."""
import bpy
import numpy as np
from scipy.spatial import cKDTree

import esqueleto  # noqa: F401  (põe os caminhos)
from cavalo import unit

LEVE = [False]                                                       # que versão se está a fazer


def vs(cheia, leve):
    """O valor desta versão."""
    return leve if LEVE[0] else cheia


class Parte:
    """Um objeto do modelo: malha no descanso (m), pesos por osso, encaixe e matéria. `fina` = (V, N) de onde vem o relevo."""

    def __init__(s, nome, encaixe, cor, V, F, W, fina=None, quina=40, T=None):
        s.nome, s.encaixe, s.cor, s.quina, s.fina, s.T = nome, encaixe, cor, quina, fina, T
        V, F = np.asarray(V, float), np.asarray(F)
        if len(F) and F.shape[1] == 4:
            F = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
            s.T = None if T is None else np.concatenate([T[:, [0, 1, 2]], T[:, [0, 2, 3]]])
        a = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)
        F, s.T = F[a > 1e-9], None if s.T is None else s.T[a > 1e-9]
        us, inv = np.unique(F, return_inverse=True)
        s.V, s.F = V[us], inv.reshape(-1, 3)
        s.W = quatro({o: np.broadcast_to(np.asarray(w, float), (len(V),))[us].copy() for o, w in W.items()})
        s.N = None
        s.normais()

    def normais(s):
        c = cantos(s.V, s.F, s.quina)
        if getattr(s, "grelha", None) is not None:
            n = da_grelha(s.grelha, s.T.reshape(-1, 2)).reshape(c.shape)
            k = .6 * np.clip(((n * c).sum(-1, keepdims=True) - .1) / .4, 0, 1)
            c = unit(c * (1 - k) + n * k)
        if s.fina is not None and s.fina[1] is not None:              # a sombra da forma fina na malha do jogo, onde as duas concordam
            Vf, Nf = s.fina[:2]
            t = _arv(Vf)
            d, i = t.query(s.V, k=min(24, len(Vf)))
            w = np.exp(-(d / (d[:, :1] + .0035)) ** 2)
            n = c.copy()
            X, M = Nf[i][s.F], w[s.F]                                  # f x 3 x k x 3
            g = np.maximum(np.einsum("fckx,fcx->fck", X, c) - .30, 0) * M
            u = np.einsum("fck,fckx->fcx", g, X)
            q = np.linalg.norm(u, axis=-1) > 1e-6
            n[q] = unit(u[q])
            c = unit(.35 * c + .65 * n)
        s.N = c


def da_grelha(g, t):
    """Normal do pano em t = (volta em rad * 0,22, metros de pano a contar do cós)."""
    from scipy.ndimage import map_coordinates
    N, comp = g
    m, n = N.shape[:2]
    j = (t[:, 0] / .22 / (2 * np.pi) * n) % n
    i = np.clip(t[:, 1] / np.interp(j, np.arange(n + 1), np.r_[comp, comp[0]]), 0, 1) * (m - 1)
    X = np.concatenate([N, N[:, :2]], 1)
    return unit(np.stack([map_coordinates(X[..., k], [i, j], order=1, mode="nearest") for k in range(3)], -1).astype(float))


_AR = {}


def _arv(V):
    k = id(V)
    if k not in _AR:
        _AR[k] = (cKDTree(V), V)
    return _AR[k][0]


def cantos(V, F, quina):
    """Normal de cada canto: média das faces vizinhas que não passam de `quina` graus."""
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    a = np.linalg.norm(n, axis=1) + 1e-15
    u = n / a[:, None]
    e = V[F] - V[F].mean(1, keepdims=True)
    del e
    lista = [[] for _ in V]
    for i, f in enumerate(F):
        for v in f:
            lista[v].append(i)
    lim = np.cos(np.radians(quina))
    out = np.empty((len(F), 3, 3))
    for i, f in enumerate(F):
        for c, v in enumerate(f):
            j = np.array(lista[v])
            j = j[u[j] @ u[i] > lim]
            out[i, c] = (u[j] * a[j, None]).sum(0) + 1e-12
    return unit(out)


def quatro(W):
    ns = list(W)
    M = np.stack([W[n] for n in ns], 1)
    if M.shape[1] > 4:
        c = np.sort(M, 1)[:, -4][:, None]
        M = np.where(M < c, 0, M)
        o = np.argsort(-M, 1)[:, 4:]
        np.put_along_axis(M, o, 0, 1)
    M = np.where(M < .02, 0, M)
    M /= M.sum(1, keepdims=True)
    return {n: M[:, k] for k, n in enumerate(ns) if M[:, k].max() > 0}


def do_corpo(esq, V, k=8, larga=.02, so=None):
    """Pesos do corpo nos pontos V. so = começos dos nomes de osso que valem."""
    W = esq.pesos(np.asarray(V, float), k, larga)
    if so:
        m = np.array([any(n.startswith(q) for q in so) for n in esq.nomes])
        W = W * m
        W /= W.sum(1, keepdims=True) + 1e-12
    return {n: W[:, j] for j, n in enumerate(esq.nomes) if W[:, j].max() > .01}


def solda(V, F, casas=6):
    _, i, inv = np.unique(np.round(V, casas), axis=0, return_index=True, return_inverse=True)
    F = inv.reshape(-1)[F]
    q = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
    return V[i], F[q]


def reduz(V, F, n, guarda=None, sim=False):
    """Colapso de arestas do Blender até n triângulos. guarda (0 a 1 por vértice) = onde ficam mais."""
    V, F = solda(np.asarray(V, float), np.asarray(F)) if guarda is None else (np.asarray(V, float), np.asarray(F))
    me = bpy.data.meshes.new("_r")
    me.from_pydata((V * 10).tolist(), [], F.tolist())
    o = bpy.data.objects.new("_r", me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("d", "DECIMATE")
    m.decimate_type = "COLLAPSE"
    m.ratio = min(1.0, n / len(F))
    m.use_collapse_triangulate = True
    if sim:
        m.use_symmetry, m.symmetry_axis = True, "X"
    if guarda is not None:
        g = o.vertex_groups.new(name="g")
        q = np.round(guarda, 2)
        for x in np.unique(q):
            g.add(np.flatnonzero(q == x).tolist(), float(1 - x), "REPLACE")
        m.vertex_group, m.vertex_group_factor = "g", 1.0
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    X = np.empty(len(e.vertices) * 3, np.float32)
    e.vertices.foreach_get("co", X)
    e.calc_loop_triangles()
    G = np.empty(len(e.loop_triangles) * 3, np.int32)
    e.loop_triangles.foreach_get("vertices", G)
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
    return X.reshape(-1, 3).astype(float) / 10, G.reshape(-1, 3)


def grade(m, n, volta=False):
    i, j = np.meshgrid(np.arange(m - 1), np.arange(n if volta else n - 1), indexing="ij")
    k = (j + 1) % n
    return np.stack([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j], -1).reshape(-1, 4)


def para_fora(V, F, dentro):
    """Vira as faces para longe dos pontos `dentro` (um por face ou um só)."""
    c = V[F].mean(1)
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    m = (n * (c - dentro)).sum(1) < 0
    F = F.copy()
    F[m] = F[m][:, ::-1]
    return F
