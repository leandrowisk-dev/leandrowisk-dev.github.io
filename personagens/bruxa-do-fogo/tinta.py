"""Cinzentos da etapa de forma: um tom por matéria e, na cara, só o que é forma ou se perde sem contraste (íris, sobrancelha, boca, vincos).

A pintura verdadeira entra aqui na etapa seguinte; a forma do que devolve (`cor`, `normal`, `orm`) já é a que o `exporta.py` espera.
"""
import numpy as np
from scipy.spatial import cKDTree

import fina as Fi
from campo import liso
from relevo import IDS, fios

FORCA = 0.0
CINZA = {"vazio": .05, "pele": .30, "olhos": .62, "cabelo": .52, "la_ferrugem": .20, "la_carvao": .10, "saia": .105, "couro_queimado": .060, "correia": .16, "cobre": .36}
ASPERO = {"pele": .58, "olhos": .22, "cabelo": .5, "la_ferrugem": .92, "la_carvao": .95, "saia": .95, "couro_queimado": .50, "correia": .55, "cobre": .46}


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)


def _cara(P, c):
    V, _, _, (som, lab, ruga), _ = Fi.pele()
    r = c.copy()
    q = (P[:, 2] > 1.44) & (np.abs(P[:, 0]) < .11)
    d, i = cKDTree(V).query(P[q], k=4)
    w = np.exp(-(d / (d[:, :1] + .0005)) ** 2)
    w /= w.sum(1, keepdims=True)
    at = lambda a: (a[i] * w).sum(1)  # noqa: E731
    r[q] *= (1 - .78 * np.clip(at(som), 0, 1)) * (1 - .34 * np.clip(at(lab), 0, 1)) * (1 - .45 * np.clip(at(ruga), 0, 1))
    S = Fi.sobrancelhas()
    d, _ = cKDTree(S).query(P[q], k=5)
    r[q] *= 1 - .46 * liso(.0032, .0008, d.mean(1))
    # os primeiros fios nascem na pele, aquém do casco: a linha da testa esbate-se
    f = Fi.fios()[:, :7].astype(float)
    f = (f[f[:, 0, 1] < 0][:, :, None] * .5 + np.roll(f, -1, 1)[f[:, 0, 1] < 0][:, :, None] * .5)[:, :6].reshape(-1, 3) / 1000 + [0, 0, .048]
    f = np.vstack([f, Fi.fios()[:, :7].reshape(-1, 3) / 1000 + [0, 0, .048]])
    d, _ = cKDTree(f).query(P[q], k=3)
    k = .75 * liso(.0016, .0004, d.mean(1))
    r[q] = r[q] * (1 - k) + CINZA["cabelo"] * .85 * k
    return r


def _olho(P, c):
    Vo, _, iris = Fi.pele()[4]
    d, i = cKDTree(Vo).query(P, k=3)
    w = 1 / (d + 1e-5)
    r = (iris[i] * w).sum(1) / w.sum(1)
    return np.where(r < .40, .012, np.where(r < 1.0, .16, c))


def pinta(m, encaixe, versao):
    ids = m["ids"]
    H, W = ids.shape
    c = np.array([CINZA[n] for n in IDS])[ids].ravel().astype(float)
    a = np.array([ASPERO.get(n, .8) for n in IDS])[ids].ravel()
    P = m["P"].reshape(-1, 3).astype(float)
    ids = ids.ravel()
    q = ids == IDS.index("cabelo")
    if q.any():
        c[q] *= .62 + .55 * fios(m["tela"].reshape(-1, 2)[q].astype(float))
        z = P[q]
        c[q] *= 1 - .75 * liso(1.085, 1.05, z[:, 2])                   # a ponta queimada
    q = ids == IDS.index("pele")
    if q.any():
        c[q] = _cara(P[q], c[q])
    q = ids == IDS.index("olhos")
    if q.any():
        c[q] = _olho(P[q], c[q])
    h, w = H // 2, W // 2
    media = lambda x: x.reshape(h, 2, w, 2).mean((1, 3))  # noqa: E731
    c, a = media(c), media(a)
    me = media((ids == IDS.index("cobre")).astype(float))
    k = srgb(c)
    return dict(cor=np.stack([k, k, k], -1), normal=m["normal"] * .5 + .5, orm=np.stack([np.ones_like(a), a, me * .35], -1))
