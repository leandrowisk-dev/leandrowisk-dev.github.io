"""Queda de um pano com peso, por restrições de posição: o tecido não estica, resiste a vincar, pende e bate no corpo vestido (campo de distância).

    cai(G, campo, ...) -> G depois da queda (grade m x n x 3, em mm; a primeira linha fica presa)
"""
import hashlib
import os
import pathlib
import tempfile

import numpy as np
from scipy import ndimage as ndi


def _par(X, W, a, b, L, rig, so=0):
    """Corrige a distância entre as grades a e b (fatias). so: 1 só impede esticar, -1 só impede encolher."""
    p, q = X[a], X[b]
    d = q - p
    l = np.linalg.norm(d, axis=-1) + 1e-6
    w = W[a] + W[b]
    c = l - L
    c = np.maximum(c, 0) if so > 0 else np.minimum(c, 0) if so < 0 else c
    k = (rig * c / l / np.maximum(w, 1e-6))[..., None] * d
    X[a] = p + k * W[a][..., None]
    X[b] = q - k * W[b][..., None]


def cai(G, campo, puxa=(0, 0, 0), folga=8., passos=420, vinco=.5, presas=3, fenda=None, atrito=.35, fecha=.93):
    """campo: (distâncias em m, origem, lado do voxel). fenda: linha a partir da qual o meio está cortado; devolve então as duas metades."""
    G = np.asarray(G, float)
    D, lo, v = campo
    pasta = pathlib.Path(os.environ.get("LACAIO_CACHE") or tempfile.gettempdir())
    fim = pasta / ("queda_" + hashlib.sha1(np.round(G, 2).tobytes() + repr((list(np.round(puxa, 3)), passos, vinco, presas, fenda, atrito, fecha, 7)).encode() + str(np.round(folga, 1)).encode()
                                           + np.round(D[::9, ::9, ::9], 4).tobytes()).hexdigest()[:16] + ".npz")
    if fim.exists():
        z = np.load(fim)
        return [z[k] for k in z.files]
    D = ndi.gaussian_filter(D, .8).astype(np.float32) * 1000.
    dD = [g.astype(np.float32) for g in np.gradient(D)]
    c = G.shape[1] // 2
    folga = np.broadcast_to(np.asarray(folga, float).reshape(-1, 1), (len(G), 1))
    P = [G[:, :c + 1].copy(), G[:, c:].copy()] if fenda else [G.copy()]
    R = []
    for X in P:
        W = np.ones(X.shape[:2])
        W[:presas] = 0
        n = lambda a, b: np.linalg.norm(a - b, axis=-1)  # noqa: E731
        s_ = np.s_
        pares = []
        for i in (0, 1):
            pares += [(s_[i:-1:2, :], s_[i + 1::2, :], 1., 0), (s_[:, i:-1:2], s_[:, i + 1::2], 1., 0)]
        for i in (0, 1):
            pares += [(s_[i:-1:2, :-1], s_[i + 1::2, 1:], .25, 0), (s_[i:-1:2, 1:], s_[i + 1::2, :-1], .25, 0)]
        for k, r in ((2, vinco), (5, vinco * .5)):
            for i in range(0, 2 * k, k):
                # pares de k em k: o que impede o vinco seco e dá corpo à dobra
                for j in range(k):
                    a = np.arange(i + j, X.shape[1] - k, 2 * k)
                    pares.append((s_[:, a], s_[:, a + k], r, -1, fecha))
                    a = np.arange(i + j, X.shape[0] - k, 2 * k)
                    pares.append((s_[a, :], s_[a + k, :], r, -1, fecha))
        arco = np.r_[np.zeros((1, X.shape[1])), np.cumsum(n(X[1:], X[:-1]), 0)]
        R.append([X, X.copy(), W, [(a, b, n(X[a], X[b]) * (o[0] if o else 1), r, so) for a, b, r, so, *o in pares], arco, X[presas - 1].copy()])
    g = np.array([0, 0, -9810.]) + np.asarray(puxa, float) * 1000.
    dt = 1 / 90.
    for t in range(passos):
        am = .965 if t < passos * .7 else .90
        for r in R:
            X, A, W, pares, arco, topo = r
            V = (X - A) * am
            m = np.linalg.norm(V, axis=-1, keepdims=True)
            V = V * np.minimum(1, 14. / np.maximum(m, 1e-6))
            r[1] = X.copy()
            r[0] = X + (V + g * dt * dt) * W[..., None]
        for it in range(7):
            for r in R:
                X, A, W, pares, arco, topo = r
                for a, b, L, rig, so in pares:
                    _par(X, W, a, b, L, rig, so)
                d = X[presas:] - topo                                     # nunca mais longe da gola do que o pano que há
                l = np.linalg.norm(d, axis=-1)
                e = np.minimum(1, (arco[presas:] - arco[presas - 1]) / np.maximum(l, 1e-6))
                X[presas:] = topo + d * e[..., None]
            if fenda:
                j = (R[0][0][:fenda, -1] + R[1][0][:fenda, 0]) / 2
                R[0][0][:fenda, -1] = R[1][0][:fenda, 0] = j
        for r in R:
            X, A, W = r[:3]
            q = ((X / 1000. - lo) / v).reshape(-1, 3).T
            h = ndi.map_coordinates(D, q, order=1, mode="nearest").reshape(X.shape[:2])
            i = (h < folga) & (W > 0)
            if i.any():
                qi = q[:, i.ravel()]
                N = np.stack([ndi.map_coordinates(k, qi, order=1, mode="nearest") for k in dD], -1)
                N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-6
                X[i] += N * np.minimum((folga - h)[i], 9.)[:, None]
                u = X[i] - A[i]
                u -= (u * N).sum(-1, keepdims=True) * N
                X[i] -= u * atrito
    S = [r[0] for r in R]
    if pasta.is_dir():
        np.savez(fim, *S)
    return S
