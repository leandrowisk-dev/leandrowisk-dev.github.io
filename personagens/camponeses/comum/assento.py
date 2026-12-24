"""Camadas de pano que se tocam: mede em várias poses e acerta no descanso, só movendo vértices."""
import numpy as np
from mathutils import Vector
from scipy.spatial import cKDTree
from mathutils.bvhtree import BVHTree

from . import malha as M

_B = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [.34, .33, .33], [.6, .2, .2], [.2, .6, .2], [.2, .2, .6]])


def _bvh(ms, ps):
    V, T, n = [], [], 0
    for m in ms:
        V.append(m.V if ps is None else ps.malha(m))
        T.append(m.tris()[0] + n)
        n += len(m.V)
    return BVHTree.FromPolygons([tuple(v) for v in np.vstack(V)], [tuple(int(i) for i in t) for t in np.vstack(T)])


def passar(dentro, fora, poses, margem=.0015, alcance=.018, teto=.014, voltas=5, mexe=None, por_fora=False):
    """`dentro` não pode aparecer na frente de `fora`. Normal: recolhe os de dentro, contra a normal deles. `por_fora`: os papéis trocam, e os de
    `dentro` (a correia) sobem para ficar por cima de `fora`. Vértices no mesmo lugar andam juntos. `mexe(V)`: 0 a 1 por vértice. Devolve o que sobrou, mm."""
    n0 = np.r_[0, np.cumsum([len(m.V) for m in dentro])]
    V0 = np.vstack([m.V for m in dentro])
    N = np.vstack([m.normais(1) for m in dentro])
    T = np.vstack([m.tris()[0] + k for m, k in zip(dentro, n0)])
    _, ig = np.unique(np.round(V0, 5), axis=0, return_inverse=True)
    ig = ig.ravel()
    Ng = np.zeros((ig.max() + 1, 3))
    np.add.at(Ng, ig, N)
    N = M.unit(Ng)[ig]
    if por_fora:                                             # a correia sobe inteira, na direção do pano, sem engordar
        b = _bvh(fora, None)
        N = np.array([b.find_nearest(Vector(v))[1] for v in V0])
        d, i = cKDTree(V0).query(V0, min(40, len(V0)))
        N = M.unit((N[i] * np.exp(-(d / .03) ** 2)[..., None]).sum(1))
    lim = teto * (np.ones(len(V0)) if mexe is None else mexe(V0))
    bv = [_bvh(fora, ps) for ps in poses]
    soma = np.zeros(ig.max() + 1)
    lg = np.full(ig.max() + 1, 9.)
    np.minimum.at(lg, ig, lim)
    s_ = 1 if por_fora else -1
    pior = 0.
    for _ in range(voltas):
        falta = np.zeros(ig.max() + 1)
        pior = 0.
        for ps, b in zip(poses, bv):
            W = np.vstack([m.V if ps is None else ps.malha(m) for m in dentro])
            X = np.einsum("kj,tjd->tkd", _B, W[T])
            for t in range(len(T)):
                if lim[T[t]].max() < 1e-4:
                    continue
                for k in range(len(_B)):
                    q, nq, _, d = b.find_nearest(Vector(X[t, k]), alcance)
                    if q is None:
                        continue
                    s = -s_ * float((X[t, k] - np.array(q)) @ np.array(nq))      # > 0: do lado errado
                    if s + margem <= 0 or d > abs(s) + .0012:
                        continue
                    pior = max(pior, s)
                    for j in range(3):
                        if _B[k, j] > .15:
                            g = ig[T[t, j]]
                            falta[g] = max(falta[g], s + margem)
        if falta.max() < 3e-4:
            break
        soma = np.minimum(soma + falta, lg)
        if por_fora:
            d, i = cKDTree(V0).query(V0, min(40, len(V0)))
            liso_ = (soma[ig][i] * np.exp(-(d / .022) ** 2)).max(1)
            np.maximum.at(soma, ig, np.minimum(liso_, lim))
        V = V0 + s_ * N * soma[ig][:, None]
        for m, a, b_ in zip(dentro, n0[:-1], n0[1:]):
            m.V = V[a:b_]
    return round(pior * 1000, 1)


def mesma_diagonal(m, centro=(0., -.04)):
    """Corta cada quadrado em dois triângulos com a diagonal sempre do mesmo lado, visto de fora: a face de fora e o avesso, que têm os
    quadrados ao contrário, passam a dobrar pela mesma linha. Sem isto, num quadrado torcido um passa 10 mm à frente do outro."""
    q = m.F[:, 3] >= 0
    F, UV = m.F[q], m.UV[q]
    a, b = m.V[F[:, 0]], m.V[F[:, 2]]
    pa, pb = a[:, :2] - centro, b[:, :2] - centro
    vira = (pa[:, 0] * pb[:, 1] - pa[:, 1] * pb[:, 0]) * (b[:, 2] - a[:, 2]) < 0
    k = np.where(vira[:, None], np.array([1, 2, 3, 0]), np.arange(4))
    F, UV = np.take_along_axis(F, k, 1), np.take_along_axis(UV, k[..., None], 1)
    z = -np.ones(len(F), int)
    T = np.concatenate([m.F[~q], np.c_[F[:, [0, 1, 2]], z], np.c_[F[:, [0, 2, 3]], z]])
    U = np.concatenate([m.UV[~q], UV[:, [0, 1, 2, 2]], UV[:, [0, 2, 3, 3]]])
    r = lambda v: np.concatenate([v[~q], v[q], v[q]])  # noqa: E731
    m.sup, m.ilha = r(m.sup), r(m.ilha)
    m.F, m.UV = T, U
    return m
