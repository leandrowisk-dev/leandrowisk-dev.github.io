"""O que a tinta precisa de saber da superfície, texel a texel e ao dobro da janela: peça, tamanho do texel, oclusão com a
personagem vestida, curvatura (quinas e pregas), distância à beira solta do pano. Fica em memória na pasta de trabalho.

    s = mapas(partes, m, encaixe, versao, todas, pasta)   -> dicionário de imagens H x W e "nomes"
"""
import hashlib
import math
import pickle

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

import relevo
from cavalo import unit
from parte import _arv

VERSAO = 5
FIOS = 3


def curva(V, N, r):
    """Curvatura (1/m) nos pontos, medida num raio r: > 0 quina ou alto de prega, < 0 fundo."""
    _, i = np.unique(np.round(V / (r / 3)).astype(int), axis=0, return_index=True)
    S, M = V[i], N[i]
    d, j = cKDTree(S).query(V, k=24, distance_upper_bound=1.6 * r, workers=FIOS)
    ok = np.isfinite(d)
    j = np.where(ok, j, 0)
    v = S[j] - V[:, None]
    ok &= (M[j] * N[:, None]).sum(-1) > -.15
    w = ok * np.exp(-(np.where(ok, d, 1) / r) ** 2)
    q = (w * np.where(ok, d, 0) ** 2).sum(1)
    return np.where(q > 1e-12, -2 * (w * (v * N[:, None]).sum(-1)).sum(1) / np.maximum(q, 1e-12), 0).astype(np.float32)


def _arestas(p):
    """Pontos ao longo das arestas vivas (convexas) e das beiras abertas da malha."""
    V, F = p.V, p.F
    vis = {tuple(x): i for i, x in enumerate(np.unique(np.round(V, 6), axis=0).tolist())}
    s = np.array([vis[tuple(x)] for x in np.round(V, 6).tolist()])
    n = unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]))
    ce = V[F].mean(1)
    lado = {}
    for f, t in enumerate(F):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            x, y = s[t[a]], s[t[b]]
            lado.setdefault((min(x, y), max(x, y)), []).append((f, t[a], t[b]))
    viva, solta = [], []
    for fs in lado.values():
        _, a, b = fs[0]
        L = np.linalg.norm(V[a] - V[b])
        p_ = V[a] + (V[b] - V[a]) * np.linspace(0, 1, max(2, int(L / .0008)))[:, None]
        if len(fs) == 1:
            solta.append(p_)
        elif n[fs[0][0]] @ n[fs[1][0]] < math.cos(math.radians(32)) and (ce[fs[1][0]] - ce[fs[0][0]]) @ n[fs[0][0]] < 0:
            viva.append(p_)
    return viva, solta


def oclusao(P, N, cheio, todas, passo, raios=32, longe=.26):
    """Oclusão larga em descanso, um texel em cada `passo`, e alisada."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    k = np.r_[0, np.cumsum([len(p.V) for p in todas])]
    t = BVHTree.FromPolygons(np.vstack([p.V for p in todas]).tolist(), np.vstack([p.F + a for p, a in zip(todas, k)]).tolist())
    h, w = cheio.shape
    m = np.zeros_like(cheio)
    m[passo // 2::passo, passo // 2::passo] = True
    y, x = np.nonzero(m & cheio)
    i = np.arange(raios) + .5
    z, fi = np.sqrt(1 - i / raios), 2 * math.pi * i / ((1 + 5 ** .5) / 2)
    D = np.stack([np.cos(fi) * np.sqrt(1 - z * z), np.sin(fi) * np.sqrt(1 - z * z), z], 1)
    p, n = P[y, x].astype(float), N[y, x].astype(float)
    a = unit(np.cross(n, np.where(np.abs(n[:, :1]) < .8, [[1.0, 0, 0]], [[0, 1.0, 0]])))
    b = np.cross(n, a)
    o = p + n * .005
    R = D[None, :, :1] * a[:, None] + D[None, :, 1:2] * b[:, None] + D[None, :, 2:] * n[:, None]
    ao = np.zeros(len(p))
    lanca = t.ray_cast
    for j, (q, r) in enumerate(zip(o.tolist(), R.tolist())):
        q, s = Vector(q), 0.0
        for d in r:
            u = lanca(q, d, longe)[3]
            s += 1.0 if u is None else (u / longe) ** .7
        ao[j] = s / raios
    G, W = np.zeros((h, w)), np.zeros((h, w))
    G[y, x], W[y, x] = ao, 1
    s = passo * .9
    G, W = ndi.gaussian_filter(G, s), ndi.gaussian_filter(W, s)
    return np.where(cheio & (W > 1e-6), np.clip(G / np.maximum(W, 1e-6), .05, 1), 1).astype(np.float32)


def _faz(partes, m, encaixe, versao, todas):
    H, W = m["ids"].shape
    dono, Ba = np.full((H, W), -1, np.int32), np.zeros((H, W, 3), np.float32)
    feitas = [p for p in partes if not getattr(p, "par", None)]
    k0, ini = 0, []
    for p in feitas:
        relevo.pinta_triangulos(p.UV, W, H, dono, Ba, k0)
        ini.append(k0)
        k0 += len(p.F)
    cheio = dono >= 0
    z = lambda x=0.: np.full((H, W), x, np.float32)  # noqa: E731
    o = dict(peca=np.full((H, W), -1, np.int16), sx=z(1e-3), sy=z(1e-3), quina=z(9.), fino=z(), largo=z(), beira=z(9.))
    for k, (p, a) in enumerate(zip(feitas, ini)):
        q = (dono >= a) & (dono < a + len(p.F))
        if not q.any():
            continue
        f = dono[q] - a
        o["peca"][q] = k
        U, X = p.UV[p.F * 0 + np.arange(3)] if p.UV.ndim == 2 else p.UV, p.V[p.F]
        A = np.stack([U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]], -1) * np.array([[W], [H]])          # 2 x 2: texels
        J = np.stack([X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]], -1) @ np.linalg.pinv(A)             # 3 x 2: metros por texel
        s = np.clip(np.linalg.norm(J, axis=1), 1e-4, .02)
        o["sx"][q], o["sy"][q] = s[f, 0], s[f, 1]
        P, n0 = m["P"][q].astype(float), m["n0"][q].astype(float)
        viva, solta = _arestas(p)
        if viva:
            o["quina"][q] = cKDTree(np.vstack(viva)).query(P, workers=FIOS)[0]
        if solta:
            o["beira"][q] = cKDTree(np.vstack(solta)).query(P, workers=FIOS)[0]
        if getattr(p, "grelha", None) is not None:                    # pano da saia: a curvatura à volta, na própria queda
            N, comp = p.grelha
            N = np.asarray(N, float)
            mm, nn = N.shape[:2]
            a_ = np.arange(nn) * 2 * math.pi / nn
            t = np.stack([np.cos(a_), -np.sin(a_), 0 * a_], 1)
            raio = np.linspace(.15, .30, mm)[:, None]
            for ch, g in (("fino", 1.0), ("largo", 2.2)):
                S = ndi.gaussian_filter(N, (2, g, 0), mode=("nearest", "wrap", "nearest"))
                c = ((np.roll(S, -1, 1) - np.roll(S, 1, 1)) * t[None]).sum(-1) / (2 * raio * 2 * math.pi / nn)
                T = m["tela"][q]
                j = (T[:, 0] / .22 / (2 * math.pi) * nn) % nn
                i = np.clip(T[:, 1] / np.interp(j, np.arange(nn + 1), np.r_[comp, comp[0]]), 0, 1) * (mm - 1)
                o[ch][q] = ndi.map_coordinates(np.concatenate([c, c[:, :2]], 1), [i, j], order=1, mode="nearest")
        else:
            fi = p.fina if p.fina is not None and p.fina[1] is not None else None
            if fi is not None:
                V, N = np.asarray(fi[0], float), np.asarray(fi[1], float)
                d, i = _arv(fi[0]).query(P, k=4, workers=FIOS)
                w = np.exp(-(d / (d[:, :1] + .001)) ** 2) * np.clip((N[i] * n0[:, None]).sum(-1) - .1, .001, 1)
                w /= w.sum(1, keepdims=True)
                for ch, r in (("fino", .0045), ("largo", .016)):
                    o[ch][q] = (curva(V, N, r)[i] * w).sum(1)
    o["ao"] = oclusao(m["P"], m["n0"], cheio, todas, 8 if versao == "cheia" else 5)
    i = ndi.distance_transform_edt(~cheio, return_distances=False, return_indices=True)
    o = {k: v[tuple(i)] for k, v in o.items()}
    o["cheio"] = cheio
    o["nomes"] = [p.nome for p in feitas]
    return o


def mapas(partes, m, encaixe, versao, todas, pasta):
    k = hashlib.md5(repr([VERSAO, encaixe, versao, [(p.nome, float(np.abs(p.V).sum()), float(np.abs(p.UV).sum())) for p in partes], [float(p.V.sum()) for p in todas]]).encode()).hexdigest()[:10]
    arq = pasta / versao / f"{encaixe}_superficie_{k}.pkl"
    if arq.exists():
        return pickle.loads(arq.read_bytes())
    o = _faz(partes, m, encaixe, versao, todas)
    arq.write_bytes(pickle.dumps(o, 4))
    return o
