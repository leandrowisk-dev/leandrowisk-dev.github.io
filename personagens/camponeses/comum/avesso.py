"""Fecha os furos de uma malha de uma face só: acha, por raios de fora em várias poses, as faces que alguém vê pelas
costas (apareceriam como buraco escuro) e devolve a peça `forro`, com o verso só dessas faces."""
from __future__ import annotations

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from .malha import SUPS, Malha, juntar

CAMERAS = [(a, 8) for a in range(0, 360, 30)] + [(a, 52) for a in range(0, 360, 45)] + [(a, -1) for a in range(15, 360, 30)]


def _varrer(pecas, ks, poses, passo, centro, meio, extra=None):
    """Gera (BVH das peças, BVH do `extra`, origens dos raios, direção, peso) por pose e câmera."""
    r = np.random.default_rng(1)
    for ps, peso in poses:
        V, T, n = [], [], 0
        for k in ks:
            m = pecas[k]
            v = m.V if ps is None else ps.malha(m)
            V.append(v)
            T.append(m.tris()[0] + n)
            n += len(v)
        b = BVHTree.FromPolygons([tuple(v) for v in np.vstack(V)], [tuple(int(i) for i in t) for t in np.vstack(T)])
        be = None
        if extra is not None:
            v = extra.V if ps is None else ps.malha(extra)
            be = BVHTree.FromPolygons([tuple(q) for q in v], [tuple(int(i) for i in t) for t in extra.tris()[0]])
        for az, el in CAMERAS:
            a, e = np.radians(az), np.radians(el)
            d = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])
            u = np.array([np.cos(a), np.sin(a), 0])
            w = np.cross(d, u)
            I, J = np.meshgrid(np.arange(-meio[0], meio[0], passo), np.arange(-meio[1], meio[1], passo), indexing="ij")
            yield b, be, np.array(centro) + (I.ravel() + r.uniform(0, passo))[:, None] * u + (J.ravel() + r.uniform(0, passo))[:, None] * w + d * 2.5, Vector(-d), peso


def forro(pecas, poses, teto, passo=.0065, minimo=2, cor=.62, fora=(), centro=(0, -.10, .90), meio=(.62, .98)):
    """pecas: {nome: Malha}; poses: lista de (Pose ou None = descanso, peso); teto: máximo de triângulos do verso.
    `fora`: peças que nunca ganham verso. Devolve (Malha ou None, relatório)."""
    ks = [k for k, m in pecas.items() if m is not None and len(m.F) and k[0] != "_"]
    of, dono = [], []
    for i, k in enumerate(ks):
        _, o, _ = pecas[k].tris()
        of.append(o)
        dono.append(np.full(len(o), i))
    of, dono = np.concatenate(of), np.concatenate(dono)
    conta = np.zeros(len(of))
    for b, _, O, dv, peso in _varrer(pecas, ks, poses, passo, centro, meio):
        for o in O:
            h = b.ray_cast(Vector(o), dv, 5.)
            if h[0] is not None and h[1].dot(dv) > 0:
                conta[h[2]] += peso
    pior = {}
    faces = {}
    for t in np.argsort(-conta):
        if conta[t] < minimo:
            break
        k = ks[dono[t]]
        if k not in fora and not (getattr(pecas[k], "prop", None) and SUPS[pecas[k].sup[of[t]]] == "linho"):     # cordão fechado não tem avesso
            faces.setdefault((k, int(of[t])), conta[t])
            pior[k] = pior.get(k, 0) + int(conta[t])
    ms, usado, nt = [], {}, 0
    for (k, f), _ in sorted(faces.items(), key=lambda a: -a[1]):
        c = 2 if pecas[k].F[f, 3] >= 0 else 1
        if nt + c > teto:
            continue
        nt += c
        usado.setdefault(k, []).append(f)
    for k, fs in usado.items():
        m = pecas[k]
        fs = np.array(sorted(fs))
        F, UV = m.F[fs], m.UV[fs].copy()
        ids = np.unique(F[F >= 0])
        novo = np.full(len(m.V), -1)
        novo[ids] = np.arange(len(ids))
        F = np.where(F >= 0, novo[np.maximum(F, 0)], -1)
        q = F[:, 3] >= 0
        G, W_ = F.copy(), UV.copy()
        G[q], W_[q] = F[q][:, [2, 1, 0, 3]], UV[q][:, [2, 1, 0, 3]]      # mesma diagonal: quadrado torto não fura o outro lado
        G[~q, :3], W_[~q, :3] = F[~q][:, [2, 1, 0]], UV[~q][:, [2, 1, 0]]
        base = m.cor[ids]
        if getattr(m, "prop", None):
            base = np.full((len(ids), 3), .12)
        W_[..., 0] *= -1                                     # espelha o desenho para a ilha não sair virada
        ilha = np.unique(np.c_[_ilhas(G), m.ilha[fs]], axis=0, return_inverse=True)[1].ravel()
        # cada face com os próprios vértices, 0,8 mm para dentro: nunca coincide com a face de fora, nem numa dobra fechada
        cheio = np.where(G >= 0, G, G[:, 2:3])
        S = m.V[ids][cheio]
        n = np.cross(S[:, 1] - S[:, 0], S[:, 2] - S[:, 0]) + np.cross(S[:, 2] - S[:, 0], S[:, 3] - S[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
        usa = G >= 0
        num = np.full(G.shape, -1)
        num[usa] = np.arange(usa.sum())
        x = Malha((S + n[:, None] * .0008)[usa], num, W_, m.sup[fs], (base * cor)[cheio][usa], m.W[ids][cheio][usa], ilha, "forro")
        ms.append(x)
    if not ms:
        return None, {"vistos": pior, "tris": 0}
    f = juntar(ms, "forro")
    # prova: a face de verso que aparece onde antes se via o lado certo está furando uma dobra: sai
    _, ff, _ = f.tris()
    bom, mau = np.zeros(len(f.F)), np.zeros(len(f.F))
    for b, be, O, dv, _ in _varrer(pecas, ks, poses, passo * .8, centro, meio, f):
        for o in O:
            h = be.ray_cast(Vector(o), dv, 5.)
            if h[0] is None or h[1].dot(dv) > 0:
                continue
            g = b.ray_cast(Vector(o), dv, 5.)
            if g[0] is None or g[3] > h[3]:
                (mau if g[0] is not None and g[1].dot(dv) < 0 and g[3] - h[3] < .004 else bom)[ff[h[2]]] += 1
    fica = mau <= .15 * bom
    f = f.filtra(fica)
    return f, {"vistos": pior, "tris": f.n_tris(), "furavam": int((~fica).sum())}


def fechar(c, p, poses, versao, limite):
    """Acrescenta p["forro"] com o que ainda cabe no limite de triângulos. poses: {nome: função}."""
    c.pecas = p
    ps = [(None, 1.)] + [(poses[k](c)[0], w) for k, w in (("parada", 3.), ("passo", 1.5), ("golpe", 1.))]
    livre = limite - sum(m.n_tris() for k, m in p.items() if m is not None and k[0] != "_") - 4
    p["forro"], rel = forro(p, ps, livre)
    if p["forro"] is None:
        del p["forro"]
    print(f"forro {versao}: cabiam {livre}", {k: round(v) if not isinstance(v, dict) else v for k, v in rel.items()}, flush=True)


def _ilhas(F):
    """Componentes ligadas por vértice."""
    pai = np.arange(F.max() + 1)

    def raiz(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]
            i = pai[i]
        return i
    for f in F:
        a = raiz(f[0])
        for v in f[1:]:
            if v >= 0:
                pai[raiz(v)] = a
    return np.unique([raiz(f[0]) for f in F], return_inverse=True)[1]
