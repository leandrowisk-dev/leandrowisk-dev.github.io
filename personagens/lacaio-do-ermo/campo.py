"""Ferramentas do Lacaio do Ermo: campos de distância (mm) -> malha alta e malha baixa.

Tudo em milímetros, no espaço da T-pose (frente = -Y, esquerda dele = +X, chão em z 0).
Um campo é uma função f(P) -> distância, com P (n, 3); negativo = dentro.
"""
from __future__ import annotations

import hashlib
import os
import pathlib

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

FIOS = 3
CACHE = os.environ.get("LACAIO_CACHE")          # pasta de cache (opcional); sem ela, refaz tudo


def v3(p):
    return np.asarray(p, dtype=np.float32)


# --------------------------------------------------------------------------
# Operadores
# --------------------------------------------------------------------------
def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


def une(k, *fs):
    d = fs[0]
    for e in fs[1:]:
        d = smin(d, e, k)
    return d


def cava(d, furo, k=1.0):
    return smax(d, -furo, k)


def liso(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def gauss(x, s):
    return np.exp(-(x / s) ** 2)


# --------------------------------------------------------------------------
# Primitivas
# --------------------------------------------------------------------------
def el(P, c, r, R=None):
    """Elipsoide de centro c e raios r; R = matriz cujas LINHAS são os eixos locais."""
    q = P - v3(c)
    if R is not None:
        q = q @ np.asarray(R, np.float32).T
    r = v3(r)
    k0 = np.linalg.norm(q / r, axis=1)
    k1 = np.linalg.norm(q / (r * r), axis=1)
    return np.where(k1 > 1e-9, k0 * (k0 - 1) / np.maximum(k1, 1e-9), -float(r.min()))


def cap(P, a, b, ra, rb=None):
    a, b = v3(a), v3(b)
    rb = ra if rb is None else rb
    ab = b - a
    t = np.clip((P - a) @ ab / float(ab @ ab), 0, 1)
    return np.linalg.norm(P - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t)


def caixa(P, c, h, r=1.0, R=None):
    q = P - v3(c)
    if R is not None:
        q = q @ np.asarray(R, np.float32).T
    q = np.abs(q) - (v3(h) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r


def eixos(z, x=(1, 0, 0)):
    """Linhas = eixos (x, y, z) com z dado e x o mais perto possível do pedido."""
    z = np.asarray(z, float) / np.linalg.norm(z)
    x = np.asarray(x, float) - z * np.dot(x, z)
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(z, x), z])


def curva(pts, passo=1.0, fechada=False):
    """Catmull-Rom pelos pontos (colunas a mais, como raios, vão junto)."""
    p = np.asarray(pts, float)
    n = len(p)
    if n == 2 and not fechada:
        m = max(2, int(np.linalg.norm((p[1] - p[0])[:3]) / passo) + 1)
        t = np.linspace(0, 1, m)[:, None]
        return (p[0] * (1 - t) + p[1] * t)
    q = np.vstack([p[-1], p, p[0], p[1]]) if fechada else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(n if fechada else n - 1):
        a, b, c, d = q[i:i + 4]
        m = max(2, int(np.linalg.norm((c - b)[:3]) / passo))
        t = np.linspace(0, 1, m, endpoint=False)[:, None]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    if not fechada:
        out.append(p[-1:])
    return np.vstack(out)


def tubo(P, pts, passo=1.0):
    """Tubo redondo por pontos (x, y, z, raio)."""
    c = curva(pts, passo)
    d, i = cKDTree(c[:, :3]).query(P, k=min(3, len(c)), workers=FIOS)
    return (d - c[i, 3]).min(1).astype(np.float32)


def nuvem(P, pts, raios, k=4):
    """Chapa ou volume dado por amostras com raio próprio (malha média + espessura)."""
    d, i = cKDTree(pts).query(P, k=k, workers=FIOS)
    return (d - np.asarray(raios)[i]).min(1).astype(np.float32)


def quadro(c, ref):
    """Tangente, normal (perto de ref) e binormal ao longo da curva c (n, 3)."""
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
    if len(c) > 12:                                   # tangente macia: seção larga não dobra sobre si
        t = ndi.gaussian_filter1d(t, 4.0, axis=0, mode="nearest")
        t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
    ref = np.broadcast_to(np.asarray(ref, float), c.shape)
    n = ref - t * (t * ref).sum(1, keepdims=True)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    return t, n, np.cross(t, n)


def haste(P, pts, ref=(0, 0, 1), quina=2.0, forma=None, passo=1.0):
    """Haste de seção (a = meia medida na normal, b = na binormal) por pontos
    (x, y, z, a, b). `forma(ang, s)` multiplica o raio (seção triangular, sulco...)."""
    c = curva(pts, passo)
    t, n, b = quadro(c[:, :3], ref)
    i = cKDTree(c[:, :3]).query(P, workers=FIOS)[1]
    d = P - c[i, :3]
    dn, db, dt = (d * n[i]).sum(1), (d * b[i]).sum(1), (d * t[i]).sum(1)
    a, e = c[i, 3], c[i, 4]
    m = np.minimum(a, e)
    f = 1.0
    if forma is not None:
        f = forma(np.arctan2(db, dn), i / (len(c) - 1))
    if quina == 2.0:
        r = np.sqrt((dn / (a * f)) ** 2 + (db / (e * f)) ** 2 + (dt / m) ** 2)
        g = np.sqrt((dn / (a * f) ** 2) ** 2 + (db / (e * f) ** 2) ** 2 + (dt / m ** 2) ** 2)
        return np.where(g > 1e-9, r * (r - 1) / np.maximum(g, 1e-9), -m).astype(np.float32)
    r = (np.abs(dn / (a * f)) ** quina + np.abs(db / (e * f)) ** quina + np.abs(dt / m) ** quina + 1e-9) ** (1 / quina)
    return ((r - 1) * m).astype(np.float32)


# --------------------------------------------------------------------------
# Ruído contínuo no espaço (relevo do osso, do junco)
# --------------------------------------------------------------------------
_RU = {}


def ruido(P, escala, semente=0):
    """Ruído liso de média 0 e desvio ~1; `escala` em mm (número ou por eixo)."""
    if semente not in _RU:
        r = np.random.default_rng(semente).standard_normal((48,) * 3).astype(np.float32)
        r = ndi.gaussian_filter(r, 1.0, mode="wrap")
        _RU[semente] = (r / r.std())
    q = (P / (np.asarray(escala, np.float32) / 2.2)).T
    return ndi.map_coordinates(_RU[semente], q, order=1, mode="grid-wrap")


# --------------------------------------------------------------------------
# Campo -> malha
# --------------------------------------------------------------------------
def malhar(f, lo, hi, vox):
    """Marching cubes em dois níveis: só calcula o campo fino perto da superfície."""
    from skimage.measure import marching_cubes
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    B = 4
    nb = np.ceil((hi - lo) / (vox * B)).astype(int) + 1
    g = np.stack(np.meshgrid(*[lo[a] + (np.arange(nb[a]) + 0.5) * vox * B for a in range(3)], indexing="ij"), -1)
    fg = f(g.reshape(-1, 3).astype(np.float32)).reshape(nb)
    perto = np.abs(fg) < vox * B * 2.4
    vol = np.where(np.repeat(np.repeat(np.repeat(fg, B, 0), B, 1), B, 2) > 0, 9.0, -9.0).astype(np.float32)
    ib = np.argwhere(perto)
    o = np.stack(np.meshgrid(*[np.arange(B)] * 3, indexing="ij"), -1).reshape(-1, 3)
    ii = (ib[:, None] * B + o[None]).reshape(-1, 3)
    for s in range(0, len(ii), 600000):
        q = ii[s:s + 600000]
        vol[q[:, 0], q[:, 1], q[:, 2]] = f((lo + (q + 0.5) * vox).astype(np.float32))
    vol[[0, -1]] = np.maximum(vol[[0, -1]], 1)
    vol[:, [0, -1]] = np.maximum(vol[:, [0, -1]], 1)
    vol[:, :, [0, -1]] = np.maximum(vol[:, :, [0, -1]], 1)
    V, F, _, _ = marching_cubes(vol, 0.0)
    V = lo + (V + 0.5) * vox
    # sentido das faces: normal para onde o campo cresce
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    vol6 = np.einsum("ij,ij->i", a, np.cross(b, c)).sum()
    if vol6 < 0:
        F = F[:, ::-1]
    return V.astype(np.float32), F.astype(np.int32)


def maiores(V, F, minimo=0.02):
    """Tira migalhas: fica com os pedaços com mais de `minimo` das faces."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = len(V)
    e = np.vstack([F[:, :2], F[:, 1:]])
    _, r = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)
    c = np.bincount(r[F[:, 0]])
    F = F[(c[r[F[:, 0]]] > minimo * len(F))]
    us, inv = np.unique(F, return_inverse=True)
    return V[us], inv.reshape(-1, 3).astype(np.int32)


def normais(V, F):
    V = np.asarray(V, float)
    nf = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    n = np.zeros_like(V)
    for k in range(3):
        np.add.at(n, F[:, k], nf)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def gradiente(f, P, e=0.6):
    P = np.asarray(P, np.float32)
    g = np.stack([f(P + v3(d)) - f(P - v3(d)) for d in (np.eye(3) * e)], 1)
    return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)


def espelhar(V, F):
    V = V.copy()
    V[:, 0] *= -1
    return V, F[:, ::-1].copy()


def guardar(chave, fn, *dep):
    """Cache em disco por chave + texto das dependências (só com LACAIO_CACHE)."""
    if not CACHE:
        return fn()
    pasta = pathlib.Path(CACHE)
    pasta.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha1(repr(dep).encode()).hexdigest()[:10]
    arq = pasta / f"{chave}_{h}.npz"
    if arq.exists():
        with np.load(arq, allow_pickle=False) as d:
            return tuple(d[k] for k in d.files)
    r = fn()
    tmp = pasta / f"{chave}_{h}.tmp{os.getpid()}.npz"
    np.savez(tmp, *r)
    os.replace(tmp, arq)
    return r
