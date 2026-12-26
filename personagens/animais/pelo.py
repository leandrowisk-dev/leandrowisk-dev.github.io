"""Pelo pintado no atlas: por texel sabe onde está no corpo, para que lado cresce o pelo e quanta luz lhe chega.

As mechas nascem de ruído no espaço (não no atlas), arrastado ao longo do sentido do pelo: não há emenda entre ilhas. A raiz escura e a
sombra da mecha de cima ficam NA COR; o relevo só acompanha, para o pelo não brilhar."""
from __future__ import annotations

import numpy as np

from camponeses.comum import atlas as A
from texturas import ruido3


def liso(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def un(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class _Tris:
    def __init__(self, F):
        self.F = F

    def tris(self):
        n = len(self.F)
        return self.F, np.arange(n), np.tile([0, 1, 2], (n, 1))


class Texels:
    """Campos por texel cheio: P e Ps (mm; Ps encostado à forma), N (normal da forma), W (pesos), parte, ilha."""

    def __init__(self, M, UV, px, sem=()):
        usa = np.where(~np.isin(M["ilha"], list(sem)))[0]
        F = M["F"][usa]
        dono, B, *_ = A._raster(_Tris(F), UV[usa], px)
        self.px, self.cheio = px, dono >= 0
        self.iy, self.ix = np.where(self.cheio)
        k, b = dono[self.cheio], B[self.cheio].astype(float)
        self.b, self.tri, self.F = b, usa[k], F[k]
        self.P = np.einsum("nk,nki->ni", b, M["V"][self.F])
        self.W = np.einsum("nk,nki->ni", b, M["W"][self.F])
        self.parte, self.ilha = M["parte"][self.tri], M["ilha"][self.tri]
        self.pele = np.isin(self.parte, ["tronco", "cabeca", "queixo", "cauda", "ponta"]) | np.char.startswith(self.parte.astype(str), "braco") | np.char.startswith(self.parte.astype(str), "perna")
        self.Ps, self.oss = self.P.copy(), M["oss"]

    def forma(self, f, Nv, vezes=2):
        """Encosta à forma e tira dela a normal; no que não é pele fica a normal da malha (Nv por canto)."""
        q = self.pele
        P = self.P[q]
        for p in range(vezes):
            P = np.concatenate([x - np.clip(f.campo(x), -12, 12)[:, None] * f.grad(x, 2.) for x in np.array_split(P, max(1, len(P) // 60000))])
        self.Ps[q] = P
        self.N = un(np.einsum("nk,nki->ni", self.b, Nv[self.tri]))
        self.Nm = self.N.copy()
        s = q & (self.parte != "ponta")
        self.N[s] = np.concatenate([f.grad(x, 3.) for x in np.array_split(self.Ps[s], max(1, s.sum() // 60000))])
        return self

    def oclusao(self, f, passos=(8, 20, 45, 90)):
        """Quanta luz chega: compara o campo à frente da pele com a distância andada."""
        q = np.ones(len(self.P), bool)
        s, t = np.zeros(len(self.P)), 0.
        for i, d in enumerate(passos):
            w = .62 ** i
            for D, k in ((self.N, .6), (un(self.N + [0, 0, .8]), .4)):
                x = self.Ps + D * d
                s += w * k * np.clip(np.concatenate([f.campo(y) for y in np.array_split(x, max(1, len(x) // 80000))]) / d, 0, 1)
            t += w
        self.ao = np.where(q, s / t, 1.)
        return self.ao

    def sentido(self, dirs):
        """Sentido do pelo: mistura {osso: direção} pelos pesos e deita-o na pele."""
        D = np.zeros_like(self.P)
        for n, i in self.oss.i.items():
            v = dirs.get(n, dirs.get(n[:-2]))
            if v is not None:
                v = np.array(v, float) * ([-1, 1, 1] if n.endswith("_D") else [1, 1, 1])
                D += self.W[:, i:i + 1] * v / np.linalg.norm(v)
        self.D = un(D)
        return self.D

    def deitar(self):
        self.D = un(self.D - self.N * (self.D * self.N).sum(1, keepdims=True))
        return self.D


def mechas(T, celula, comp, seme, n=9, oitavas=2, puxa=0.):
    """Ruído (média 0, desvio 1) arrastado `comp` mm ao longo do pelo; `puxa` pesa mais o lado da raiz: a mecha acaba em ponta."""
    s = np.linspace(-.5, .5, n)
    w = np.exp(-puxa * (s + .5) * 2)
    out = np.zeros(len(T.P))
    for a, b in zip(s, w / w.sum()):
        q = T.Ps + T.D * (a * comp)
        out += b * ruido3(q / 1000, celula / 1000, seme, oitavas, .5)
    out -= out.mean()
    return out / (out.std() + 1e-9)


def sobrepostas(T, celula, comp, seme):
    """Mechas em telhado: devolve (altura, sombra): a sombra cai logo depois da ponta de cada mecha."""
    h = mechas(T, celula, comp * .8, seme, 13, 1, 1.2)
    P = T.Ps
    T.Ps = P - T.D * (comp * .30)
    g = mechas(T, celula, comp * .8, seme, 13, 1, 1.2)
    T.Ps = P
    return h, np.clip(g - h, 0, 2.5) / 2.5


def gravar(T, cor, rug, altura, TSN, ppm):
    """cor linear (n, 3), rugosidade (n), altura em mm -> imagens (px, px, 3) lineares: cor, normal do espaço tangente e ORM.
    TSN = (tangente, sinal, normal) por canto. `ppm` = texels por mm, por texel."""
    from scipy.ndimage import distance_transform_edt
    px, c = T.px, T.cheio
    ind = distance_transform_edt(~c, return_distances=False, return_indices=True)

    def cheia(x):
        X = np.zeros((px, px) + x.shape[1:], np.float32)
        X[T.iy, T.ix] = x
        return X[ind[0], ind[1]]
    t, s, n = (np.einsum("nk,nk...->n...", T.b, x[T.tri]) for x in TSN)
    s = np.sign(s)[:, None]
    bt = s * np.cross(n, t)
    # normal da forma em relação à da malha, no espaço que o motor usa
    A3 = np.stack([t, bt, n], 1)
    v = np.linalg.solve(A3.transpose(0, 2, 1), T.N[:, :, None])[:, :, 0]
    v = un(v)
    v[:, 2] = np.maximum(v[:, 2], .35)
    v = v / v[:, 2:3]
    H = cheia(altura * ppm)
    gy, gx = np.gradient(H)
    m = np.zeros((px, px), bool)
    m[T.iy, T.ix] = True
    from scipy.ndimage import binary_erosion
    dentro = binary_erosion(m)[T.iy, T.ix]
    v[:, 0] -= gx[T.iy, T.ix] * dentro
    v[:, 1] -= gy[T.iy, T.ix] * dentro
    v = un(v)
    return np.clip(cheia(cor), 0, 1), cheia(v * .5 + .5), np.stack([cheia(T.ao), cheia(np.clip(rug, .05, 1)), np.zeros((px, px), np.float32)], -1)


def reduzir(X, k, normal=False):
    if k == 1:
        return X
    n = X.shape[0] // k
    X = X[:n * k, :n * k].reshape(n, k, n, k, 3).mean((1, 3))
    return un(X * 2 - 1) * .5 + .5 if normal else X


def lin(h):
    c = np.array([int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def lum(c):
    return np.asarray(c) @ [.2126, .7152, .0722]


def mix(a, b, t):
    t = np.asarray(t, float)[..., None]
    return np.asarray(a) * (1 - t) + np.asarray(b) * t
