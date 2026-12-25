"""
Versão leve do Venâncio, malha: ler o `.glb` cheio, posar, achar o que nunca se vê e reduzir (ver `leve.py`).

Tudo no espaço do Blender (Z para cima, frente = -Y, metros). O `.glb` é lido e gravado direto, sem importador: esqueleto,
matrizes de ligação e animações da leve são os MESMOS números da cheia.
"""
from __future__ import annotations

import heapq
import io
import json
import struct

import bpy  # noqa: F401  (antes do mathutils)
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

TIPO = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
Z = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], np.float64)          # glTF (Y) -> Blender (Z)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def bvh(V, F):
    return BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True)


# ==========================================================================
# .glb
# ==========================================================================
class Glb:
    def __init__(s, caminho):
        d = open(caminho, "rb").read()
        n = struct.unpack("<I", d[12:16])[0]
        s.j, s.b = json.loads(d[20:20 + n]), d[28 + n:]
        s.nome = s.j["meshes"][0]["name"].split(".")[0]
        nos = s.j["nodes"]
        s.juntas = s.j["skins"][0]["joints"]
        s.ossos = [nos[i]["name"].replace("mixamorig:", "") for i in s.juntas]
        s.pai = {f: i for i, x in enumerate(nos) for f in x.get("children", [])}
        s.inv = s.acc(s.j["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
        if s.ossos[-1] == "sec_matraca_1" and all(s.acc(p["attributes"]["JOINTS_0"]).max() < len(s.ossos) - 1 for m in s.j["meshes"] for p in m["primitives"]):
            s.juntas, s.ossos, s.inv = s.juntas[:-1], s.ossos[:-1], s.inv[:-1]   # osso só da matraca: o corpo tem-no, as peças de antes não

    def pedaco(s, v):
        v = s.j["bufferViews"][v]
        o = v.get("byteOffset", 0)
        return s.b[o:o + v["byteLength"]]

    def acc(s, i):
        a = s.j["accessors"][i]
        k = NC[a["type"]]
        x = np.frombuffer(s.pedaco(a["bufferView"]), TIPO[a["componentType"]], a["count"] * k, a.get("byteOffset", 0))
        return x if k == 1 else x.reshape(-1, k)

    def imagem(s, textura):
        im = s.j["images"][s.j["textures"][textura]["source"]]
        return np.asarray(Image.open(io.BytesIO(s.pedaco(im["bufferView"]))).convert("RGB"))

    # --- pose -------------------------------------------------------------
    def matrizes(s, acao=None, t=0.0):
        """Matriz de pele (91, 4, 4) de uma ação no tempo t (s); sem ação, o descanso (T-pose)."""
        trs = {i: dict(translation=[0, 0, 0], rotation=[0, 0, 0, 1], scale=[1, 1, 1]) | {
            k: x[k] for k in ("translation", "rotation", "scale") if k in x} for i, x in enumerate(s.j["nodes"])}
        if acao:
            a = next(a for a in s.j["animations"] if a["name"] == acao)
            for c in a["channels"]:
                q = a["samplers"][c["sampler"]]
                T, Y = s.acc(q["input"]), s.acc(q["output"])
                i = int(np.clip(np.searchsorted(T, t, side="right") - 1, 0, len(T) - 2)) if len(T) > 1 else 0
                if len(T) == 1 or q.get("interpolation") == "STEP":
                    y = Y[i]
                else:
                    f = np.clip((t - T[i]) / (T[i + 1] - T[i]), 0, 1)
                    b = Y[i + 1] * (-1 if c["target"]["path"] == "rotation" and Y[i] @ Y[i + 1] < 0 else 1)
                    y = Y[i] * (1 - f) + b * f
                trs[c["target"]["node"]][c["target"]["path"]] = y
        M = {}

        def mundo(i):
            if i not in M:
                x, y, z, w = unit(np.array(trs[i]["rotation"], float))
                L = np.eye(4)
                L[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * trs[i]["scale"]
                L[:3, 3] = trs[i]["translation"]
                M[i] = mundo(s.pai[i]) @ L if i in s.pai else L
            return M[i]
        return np.stack([Z @ mundo(i) @ b @ np.linalg.inv(Z) for i, b in zip(s.juntas, s.inv)])

    def duracao(s, acao):
        a = next(a for a in s.j["animations"] if a["name"] == acao)
        return max(float(s.acc(q["input"])[-1]) for q in a["samplers"])

    # --- malha ------------------------------------------------------------
    def malha(s):
        """Triângulos da malha: por canto, posição, normal, UV e material; pesos (n, 91) por vértice."""
        V, N, U, F, M, W, n = [], [], [], [], [], [], 0
        for p in s.j["meshes"][0]["primitives"]:
            a = {k: s.acc(i) for k, i in p["attributes"].items()}
            f = s.acc(p["indices"]).reshape(-1, 3).astype(np.int64)
            V.append(a["POSITION"])
            N.append(a["NORMAL"])
            U.append(a["TEXCOORD_0"])
            w = np.zeros((len(a["POSITION"]), len(s.juntas)), np.float32)
            np.add.at(w, (np.arange(len(w))[:, None], a["JOINTS_0"].astype(int)), a["WEIGHTS_0"])
            W.append(w)
            F.append(f + n)
            M.append(np.full(len(f), p["material"]))
            n += len(w)
        gira = lambda x: x.astype(float) @ Z[:3, :3].T  # noqa: E731
        return Malha(gira(np.concatenate(V)), np.concatenate(F), np.concatenate(W), np.concatenate(M),
                     gira(np.concatenate(N)), np.concatenate(U).astype(float))


class Malha:
    """V (n,3), F (m,3), W (n,91), mat (m), N e U por vértice (só a alta tem)."""

    def __init__(s, V, F, W, mat=None, N=None, U=None):
        s.V, s.F, s.W, s.mat, s.N, s.U = V, F, W, mat, N, U
        s.g = np.zeros(len(F), int)

    def junto(s, g):
        s.g = g
        return s

    def faces(s, m):
        """Só as faces `m`, com os vértices que sobram."""
        F = s.F[m]
        u, inv = np.unique(F, return_inverse=True)
        k = lambda x: None if x is None else x[u]  # noqa: E731
        r = Malha(s.V[u], inv.reshape(-1, 3), s.W[u], None if s.mat is None else s.mat[m], k(s.N), k(s.U))
        r.g = s.g[m]
        return r

    def normais(s):
        return unit(np.cross(s.V[s.F[:, 1]] - s.V[s.F[:, 0]], s.V[s.F[:, 2]] - s.V[s.F[:, 0]]))

    def areas(s):
        return np.linalg.norm(np.cross(s.V[s.F[:, 1]] - s.V[s.F[:, 0]], s.V[s.F[:, 2]] - s.V[s.F[:, 0]]), axis=1) / 2

    def solda(s):
        """Índice do ponto (vértices na mesma posição viram um só)."""
        return np.unique(np.round(s.V, 5), axis=0, return_inverse=True)[1].ravel()

    def ilhas(s):
        G = s.solda()[s.F]
        e = np.r_[G[:, :2], G[:, 1:]]
        n = G.max() + 1
        l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1]
        return np.unique(l[G[:, 0]], return_inverse=True)[1].ravel()

    def giro(s, B):
        """Matriz de pele por vértice (n,4,4)."""
        return np.einsum("nj,jab->nab", s.W, B)

    def posar(s, B):
        M = s.giro(B)
        return np.einsum("nab,nb->na", M[:, :3, :3], s.V) + M[:, :3, 3]


def somar(ms):
    F, n = [], 0
    for m in ms:
        F.append(m.F + n)
        n += len(m.V)
    r = Malha(np.concatenate([m.V for m in ms]), np.concatenate(F), np.concatenate([m.W for m in ms]),
              None if ms[0].mat is None else np.concatenate([m.mat for m in ms]),
              None if ms[0].N is None else np.concatenate([m.N for m in ms]),
              None if ms[0].U is None else np.concatenate([m.U for m in ms]))
    r.g = np.concatenate([m.g for m in ms])
    return r


# ==========================================================================
# O que a câmera vê
# ==========================================================================
def camaras(n=96, baixo=-20.0):
    """Direções (do objeto para a câmera) espalhadas da elevação `baixo` até a vertical."""
    z = np.sin(np.radians(baixo)) + (1 - np.sin(np.radians(baixo))) * (np.arange(n) + 0.5) / n
    a = np.arange(n) * 2.399963
    r = np.sqrt(1 - z * z)
    return np.c_[r * np.cos(a), r * np.sin(a), z]


def vistas(m, poses, so=None, outra=None, por_pose=26, semente=1, incha=None, folga=0.015):
    """Conta de raios que saem livres de cada face de `m` (para 2 lados), nas `poses`; `outra` só tapa. Para em 2.
    `incha` (faces): o pano que sobe `folga` antes da conta; o que só aparece porque o fura passa a contar como escondido."""
    rg, D = np.random.default_rng(semente), camaras()
    conta = np.zeros(len(m.F), int)
    falta = np.arange(len(m.F)) if so is None else np.flatnonzero(so)
    for B in poses:
        P = m.posar(B)
        if incha is not None:
            q = m.F[incha]
            n = np.zeros_like(P)
            for j in range(3):
                np.add.at(n, q[:, j], np.cross(P[q[:, 1]] - P[q[:, 0]], P[q[:, 2]] - P[q[:, 0]]))
            P = P + folga * unit(n) * (np.linalg.norm(n, axis=1) > 0)[:, None]
        f, V = m.F, P
        if outra is not None:
            f, V = np.r_[f, outra.F + len(P)], np.r_[P, outra.posar(B)]
        arv = bvh(V, f)
        t = P[m.F[falta]]
        nf = unit(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))
        b = rg.dirichlet((2, 2, 2), len(falta))
        c = np.einsum("nk,nkx->nx", b, t)
        for i, ci, ni in zip(falta.tolist(), c, nf):
            q = D[rg.permutation(len(D))[:por_pose]]
            pr = q @ ni
            for d, x in zip(q[np.abs(pr) > 0.12], pr[np.abs(pr) > 0.12]):
                if arv.ray_cast(Vector(ci + ni * (3e-4 if x > 0 else -3e-4)), Vector(d))[0] is None:
                    conta[i] += 1
                    if conta[i] >= 2:
                        break
        falta = falta[conta[falta] < 2]
    return conta


def nota(m, poses, outra=None, raios=10, semente=2):
    """Quanto cada face aparece (0..1): fração dos raios, do lado da frente, que saem livres nas `poses`."""
    rg, D = np.random.default_rng(semente), camaras()
    livre, total = np.zeros(len(m.F)), np.zeros(len(m.F))
    for B in poses:
        P = m.posar(B)
        f, V = m.F, P
        if outra is not None:
            f, V = np.r_[f, outra.F + len(P)], np.r_[P, outra.posar(B)]
        arv = bvh(V, f)
        t = P[m.F]
        nf = unit(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))
        for j in range(raios):
            c = np.einsum("nk,nkx->nx", rg.dirichlet((1, 1, 1), len(t)), t) + nf * 4e-4
            d = D[rg.integers(0, len(D), len(t))]
            for i in np.flatnonzero((d * nf).sum(1) > 0.1).tolist():
                total[i] += 1
                livre[i] += arv.ray_cast(Vector(c[i]), Vector(d[i]))[0] is None
    return livre / np.maximum(total, 1)


def crescer(m, vis, aneis=1):
    """Margem: a face vista leva junto as vizinhas (por ponto)."""
    G = m.solda()[m.F]
    vis = vis.copy()
    for _ in range(aneis):
        p = np.zeros(G.max() + 1, bool)
        p[G[vis].ravel()] = True
        vis |= p[G].any(1)
    return vis


# ==========================================================================
# Redução
# ==========================================================================
def _fi(P):
    """(K, n, 3) -> (n, 10K): os termos que multiplicam a quádrica."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    f = np.stack([x * x, 2 * x * y, 2 * x * z, 2 * x, y * y, 2 * y * z, 2 * y, z * z, 2 * z, np.ones_like(x)], -1)
    return f.transpose(1, 0, 2).reshape(P.shape[1], -1)


def _quadrica(n, p, w):
    """Plano de normal `n` (K,m,3) que passa em `p`, com peso `w` (K,m) -> (m, 10K)."""
    d = -(n * p).sum(-1)
    a, b, c = n[..., 0], n[..., 1], n[..., 2]
    q = np.stack([a * a, a * b, a * c, a * d, b * b, b * c, b * d, c * c, c * d, d * d], -1) * w[..., None]
    return q.transpose(1, 0, 2).reshape(n.shape[1], -1)


def colapsar(P, F, alvo, peso=None, presos=None, liso=2e-3, rigor=True):
    """Redução por colapso de aresta, com o erro somado em várias poses: `P` (K, n, 3). O vértice que fica é um dos dois da
    aresta, então conserva os pesos dele. Devolve (índices que ficam, faces). `peso` (n): quanto o erro custa ali. Sem `rigor`,
    a face pode tombar mais (lâmina fina, como a pena, trava antes de chegar ao alvo)."""
    K, n = P.shape[:2]
    F = F.copy()
    peso = np.ones(n) if peso is None else peso
    a, b, c = P[:, F[:, 0]], P[:, F[:, 1]], P[:, F[:, 2]]
    nf = np.cross(b - a, c - a)
    ar = np.linalg.norm(nf, axis=-1) / 2
    nf = unit(nf)
    Q = np.zeros((n, 10 * K))
    q = _quadrica(nf, a, ar / 3 / K)
    for i in range(3):
        np.add.at(Q, F[:, i], q)
    # borda aberta: plano em pé na aresta
    e = np.sort(np.stack([F, np.roll(F, -1, 1)], 2).reshape(-1, 2), 1)
    u, ini, cont = np.unique(e, axis=0, return_index=True, return_counts=True)
    s = cont == 1
    borda = np.zeros(n, bool)
    if s.any():
        x, fs = u[s], ini[s] // 3
        v = P[:, x[:, 1]] - P[:, x[:, 0]]
        t = unit(np.cross(v, nf[:, fs]))
        q = _quadrica(t, P[:, x[:, 0]], (v ** 2).sum(-1) / K)
        np.add.at(Q, x[:, 0], q)
        np.add.at(Q, x[:, 1], q)
        borda[x.ravel()] = True
    Q *= peso[:, None]
    fi = _fi(P)
    viz_f = [set() for _ in range(n)]
    for i, t in enumerate(F.tolist()):
        for v in t:
            viz_f[v].add(i)
    lF = F.tolist()
    vivas, versao = len(F), [0] * n
    media = float(ar.mean())
    P1 = P.transpose(1, 0, 2)
    fila = []

    def vizinhos(v):
        r = set()
        for f in viz_f[v]:
            r.update(lF[f])
        r.discard(v)
        return r

    def custo(v, w):
        """(custo, some, fica) da melhor direção de cada aresta v-w[i]."""
        w = np.asarray(w)
        S = Q[v] + Q[w]
        cv, cw = S @ fi[v], (S * fi[w]).sum(1)                              # fica v / fica w
        c2 = ((P1[w] - P1[v]) ** 2).sum((1, 2)) / K * liso * media * np.minimum(peso[w], peso[v])
        cv, cw = np.maximum(cv, 0) + c2, np.maximum(cw, 0) + c2
        if rigor:                                                           # a borda só anda ao longo da borda
            if borda[v]:
                cw = np.where(borda[w], cw, np.inf)
            cv = np.where(borda[w] & ~borda[v], np.inf, cv)
        if presos is not None:
            cw = np.where(presos[v], np.inf, cw)
            cv = np.where(presos[w], np.inf, cv)
        return cv, cw

    def por(v, w):
        w = list(w)
        if not w:
            return
        cv, cw = custo(v, w)
        for x, i, j in zip(w, cv.tolist(), cw.tolist()):
            if i <= j:
                if i < np.inf:
                    heapq.heappush(fila, (i, x, v, versao[x], versao[v]))
            elif j < np.inf:
                heapq.heappush(fila, (j, v, x, versao[v], versao[x]))
    for v in range(n):
        por(v, [w for w in vizinhos(v) if w > v])
    morto = np.zeros(n, bool)
    while vivas > alvo and fila:
        _, some, fica, va, vb = heapq.heappop(fila)
        if morto[some] or morto[fica] or versao[some] != va or versao[fica] != vb:
            continue
        comuns = viz_f[some] & viz_f[fica]
        if not comuns:
            continue
        ns, nk = vizinhos(some), vizinhos(fica)
        op = set()
        for f in comuns:
            op.update(lF[f])
        op -= {some, fica}
        if rigor and ((ns & nk) != op or len(comuns) > 2 or (borda[some] and borda[fica] and len(comuns) == 2)):
            continue
        resto = [f for f in viz_f[some] if f not in comuns]
        if resto:
            T = np.array([lF[f] for f in resto])
            A = P1[T]                                                       # (m,3,K,3)
            D = np.where((T == some)[:, :, None, None], P1[fica][None, None], A)
            n0 = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
            n1 = np.cross(D[:, 1] - D[:, 0], D[:, 2] - D[:, 0])
            l0, l1 = np.sqrt((n0 ** 2).sum(-1)), np.sqrt((n1 ** 2).sum(-1))
            if ((n0 * n1).sum(-1) < (0.25 if rigor else -0.3) * l0 * l1).any() or (l1 < 1e-9).any():
                continue
            e2 = max(((D[:, 1] - D[:, 0]) ** 2).sum(-1).max(), ((D[:, 2] - D[:, 0]) ** 2).sum(-1).max(), ((D[:, 2] - D[:, 1]) ** 2).sum(-1).max())
            if rigor and l1.min() < 0.02 * e2 and l0.min() > l1.min():                # não cria farpa
                continue
        for f in comuns:
            for v in lF[f]:
                viz_f[v].discard(f)
        vivas -= len(comuns)
        for f in resto:
            lF[f] = [fica if v == some else v for v in lF[f]]
            viz_f[fica].add(f)
        viz_f[some] = set()
        morto[some] = True
        Q[fica] += Q[some]
        borda[fica] |= borda[some]
        versao[fica] += 1
        por(fica, vizinhos(fica))
    f = np.array([lF[i] for i in sorted(set().union(*viz_f))]).reshape(-1, 3)
    u, inv = np.unique(f, return_inverse=True)
    return u, inv.reshape(-1, 3)


def baricentro(p, a, b, c):
    v0, v1, v2 = b - a, c - a, p - a
    d00, d01, d11 = (v0 * v0).sum(-1), (v0 * v1).sum(-1), (v1 * v1).sum(-1)
    d20, d21 = (v2 * v0).sum(-1), (v2 * v1).sum(-1)
    den = np.maximum(d00 * d11 - d01 * d01, 1e-20)
    v, w = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
    r = np.clip(np.stack([1 - v - w, v, w], -1), 0, 1)
    return r / r.sum(-1, keepdims=True)


def reduzir(alta, alvo, poses, peso=None, minimo=8, guarda=None):
    """Reduz a peça (as faces dadas) até ~`alvo` triângulos, ilha por ilha na mesma proporção, olhando a peça nas `poses`.
    `peso` por face: quanto a forma ali importa (visto de perto, na sombra...). `guarda` por face: fração dos triângulos que a
    ilha não pode perder (cristal, anel e letreiro de luz; 0 = livre); as outras pagam a diferença."""
    G = alta.solda()
    ini = np.unique(G, return_index=True)[1]
    V, W = alta.V[ini], limitar(alta.W[ini])
    F = G[alta.F]
    ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
    _, un = np.unique(np.sort(F, 1), axis=0, return_index=True)
    ok &= np.isin(np.arange(len(F)), un)
    w = np.ones(len(V))
    if peso is not None:
        w = np.bincount(F.ravel(), np.repeat(peso, 3), len(V)) / np.maximum(np.bincount(F.ravel(), minlength=len(V)), 1)
    M_ = Malha(V, F, W)
    P = np.stack([M_.posar(B) for B in poses])
    il = alta.ilhas()
    ids = np.unique(il)
    t = np.array([(ok & (il == i)).sum() for i in ids], float)
    k = min(alvo / max(t.sum(), 1), 1.0)
    piso = np.array([12 if n < 27 and np.linalg.norm(np.ptp(V[np.unique(F[il == i])], axis=0)) > 0.03 else minimo  # pena, tira
                     for i, n in zip(ids, t)])
    alvos = np.maximum(np.round(t * k), piso)
    grandes = t * k > 3 * minimo                                             # as miúdas têm piso; as grandes pagam a diferença
    if guarda is not None:
        fica = np.array([guarda[il == i].max() for i in ids])
        g = fica > 0
        alvos[g] = np.maximum(alvos[g], np.ceil(t[g] * fica[g]))
        grandes &= ~g
    if grandes.any():
        alvos[grandes] = np.maximum(alvos[grandes] + (alvo - alvos.sum()) * t[grandes] / t[grandes].sum(), piso[grandes])
    out = []
    for i, n in zip(ids, alvos):
        f = F[ok & (il == i)]
        if not len(f):
            continue
        u, inv = np.unique(f, return_inverse=True)
        f = inv.reshape(-1, 3)
        if n < len(f):
            q, f = colapsar(P[:, u], f, n, w[u])
            u = u[q]
            if len(f) > 1.05 * n:
                q, f = colapsar(P[:, u], f, n, w[u], rigor=False)
                u = u[q]
        out.append(Malha(V[u], f, W[u]))
    return somar(out)


def limitar(W, n=4):
    """No máximo `n` influências, somando 1."""
    W = W.copy()
    W[W < np.sort(W, axis=1)[:, -n][:, None]] = 0
    return W / np.maximum(W.sum(1, keepdims=True), 1e-9)


def forrar(m, forro, B, poses, grossura=0.0035, beirada=0.001, longe=0.02, teto=0.014):
    """Forro do pano: cópia virada das faces de `m` (a folha de fora, já reduzida) que na cheia têm forro atrás (`forro`), visto
    na pose `B` (a guarda), onde o pano foi desenhado. Mesmos triângulos e mesmos pesos; cada ponto entra no pano para um lado
    que continua sendo dentro em todas as `poses` (com o pano torcido, a normal do descanso já não serve). Na borda a folha afina.
    Devolve (forro, quantas faces não têm um lado que sirva em todas as poses: quem chama vê se elas furam o pano)."""
    P, G = m.posar(B), m.solda()
    nf = unit(np.cross(P[m.F[:, 1]] - P[m.F[:, 0]], P[m.F[:, 2]] - P[m.F[:, 0]]))
    pf = forro.posar(B)
    arv, nh = bvh(pf, forro.F), Malha(pf, forro.F, forro.W).normais()
    w = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]], float)
    w /= w.sum(1, keepdims=True)
    tem = np.zeros(len(m.F), bool)
    for i, f in enumerate(m.F):
        for x in w @ P[f]:
            h = arv.ray_cast(Vector(x - nf[i] * 1e-4), Vector(-nf[i]), longe)
            if h[2] is not None and nh[h[2]] @ nf[i] < -0.2:
                tem[i] = True
                break
    F = G[m.F]
    n = G.max() + 1
    e = np.sort(F[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1)          # borda da folha de fora inteira, não a do pedaço forrado
    u, c = np.unique(e, axis=0, return_counts=True)
    alvo = np.full(n, grossura)
    alvo[u[c == 1].ravel()] = beirada
    ini = np.unique(G, return_index=True)[1]
    canto, face = F.ravel(), np.repeat(np.arange(len(F)), 3)
    vezes = np.bincount(canto, minlength=n)[:, None]
    # fundo de d num canto, na pose p = A[p] . d (d no descanso)
    A = []
    for X in [B, *poses]:
        Q = m.posar(X)[ini]
        nq = unit(np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]))
        A.append(-np.einsum("mab,ma->mb", m.giro(X)[ini, :3, :3][canto], nq[face]))
    soma = np.zeros((n, 3))
    np.add.at(soma, canto, A[0])
    d = unit(soma) * alvo[:, None]
    for volta in range(40):
        for a in A:
            falta = np.maximum(alvo[canto] * 0.6 - (a * d[canto]).sum(1), 0) / np.maximum((a * a).sum(1), 1e-9)
            if falta.any():
                soma[:] = 0
                np.add.at(soma, canto, a * falta[:, None])
                d += 1.5 * soma / vezes
        d *= np.minimum(1, teto / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-12))
    pior = np.min([(a * d[canto]).sum(1) for a in A], axis=0).reshape(-1, 3).min(1)
    ruim = tem & (pior < 0)
    r = m.faces(tem)
    r.V = (m.V + d[G])[np.unique(m.F[tem])]
    r.F = r.F[:, ::-1].copy()
    return r, int(ruim.sum())


def atravessa(m, dentro, poses, folga=0.006, colado=5e-4):
    """Faces do forro (`dentro`) que em alguma pose passam à frente do pano da mesma peça (`g`), onde ele se amassa, ou ficam
    a menos de `colado` atrás dele (a placa de vídeo não separa as duas)."""
    r = np.zeros(len(m.F), bool)
    q = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]], float)
    q /= q.sum(1, keepdims=True)
    for B in poses:
        P = m.posar(B)
        N = unit(np.cross(P[m.F[:, 1]] - P[m.F[:, 0]], P[m.F[:, 2]] - P[m.F[:, 0]]))
        for k in np.unique(m.g[dentro]):
            fi = np.flatnonzero(dentro & (m.g == k) & ~r)
            arv = bvh(P, m.F[fi])
            for i in np.flatnonzero(~dentro & (m.g == k)):
                for x in q @ P[m.F[i]]:
                    h = arv.ray_cast(Vector(x + N[i] * folga), Vector(-N[i]), folga + colado)
                    if h[2] is not None and N[fi[h[2]]] @ N[i] < 0:
                        r[fi[h[2]]] = True
    return r


def lados(m, poses, so, raios=16, folga=5e-4, semente=3):
    """(frente, costas): raios que saem livres de cada lado das faces `so`, somando as `poses`. No forro, frente é ele visto por
    dentro da roupa e costas é ele furando o pano."""
    rg, D = np.random.default_rng(semente), camaras()
    r, alvo = np.zeros((len(m.F), 2), int), np.flatnonzero(so)
    for B in poses:
        P = m.posar(B)
        arv = bvh(P, m.F)
        t = P[m.F[alvo]]
        nf = unit(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))
        c = np.einsum("nk,nkx->nx", rg.dirichlet((1, 1, 1), len(alvo)), t)
        for i, ci, ni in zip(alvo.tolist(), c, nf):
            for d in D[rg.integers(0, len(D), raios)]:
                x = d @ ni
                if abs(x) > 0.12:
                    r[i, int(x < 0)] += arv.ray_cast(Vector(ci + ni * (3e-4 if x > 0 else -folga)), Vector(d))[0] is None
    return r[:, 0], r[:, 1]


def tapadas(m, faixa, rente=0.0025):
    """Faces que ficam inteiras a menos de `rente` atrás das faces `faixa` (o aro atrás do letreiro). Não se veem, e reduzidas
    atravessariam a faixa."""
    r = np.zeros(len(m.F), bool)
    if not faixa.any():
        return r
    arv, N = bvh(m.V, m.F[faixa]), m.normais()
    nl = N[faixa]
    w = np.array([[1, 1, 1], [14, 1, 1], [1, 14, 1], [1, 1, 14], [7, 7, 1], [7, 1, 7], [1, 7, 7]], float)
    w /= w.sum(1, keepdims=True)
    for i in np.flatnonzero(~faixa):
        for p in w @ m.V[m.F[i]]:
            h = arv.ray_cast(Vector(p - N[i] * 1e-4), Vector(N[i]), rente)
            if h[2] is None or abs(nl[h[2]] @ N[i]) < 0.7:
                break
        else:
            r[i] = True
    return r


def coladas(m, valor, B=None, perto=4e-4):
    """Faces a tirar porque têm outra encostada nas costas (pena que perdeu a espessura, avesso na beirada): as duas brigariam
    pelo mesmo pixel. Sai a de menor `valor`, e só se a outra a cobre inteira; o material de duas faces mostra a que fica."""
    P = m.V if B is None else m.posar(B)
    N = unit(np.cross(P[m.F[:, 1]] - P[m.F[:, 0]], P[m.F[:, 2]] - P[m.F[:, 0]]))
    arv = bvh(P, m.F)
    w = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)], float) / 6 * 0.94 + 0.02
    fora, fixa = np.zeros(len(m.F), bool), np.zeros(len(m.F), bool)
    for i in np.argsort(valor, kind="stable"):
        if fixa[i]:
            continue
        d, capas = -N[i], set()
        for p in w @ P[m.F[i]]:
            achou = [h[2] for h in arv.find_nearest_range(Vector(p), perto) if h[2] != i and not fora[h[2]] and N[h[2]] @ d > 0.9]
            if not achou:
                break
            capas.update(achou)
        else:
            fora[i] = True
            fixa[list(capas)] = True
    return fora


def contas(m, faces_max=48, esticada=1.6):
    """Conta de terço vira um barrilzinho de 4 lados (16 triângulos), enfiado na direção da conta vizinha: de qualquer lado o
    contorno é um hexágono, e o redondo vem do mapa de normal. Devolve (malha das contas, faces que não são conta)."""
    il, achadas, resto = m.ilhas(), [], np.ones(len(m.F), bool)
    for i in np.unique(il):
        q = np.flatnonzero(il == i)
        v = np.unique(m.F[q])
        x = m.V[v]
        c = (x.min(0) + x.max(0)) / 2
        r = np.sort(np.linalg.norm(x - c, axis=1))
        if len(q) <= faces_max and r[-1] < esticada * r[0]:
            achadas.append((c, float(r.mean()), v))
            resto[q] = False
    C, out = np.array([a[0] for a in achadas]), []
    for c, r, v in achadas:
        d = np.linalg.norm(C - c, axis=1)
        e = unit(C[np.argsort(d)[1]] - c)
        a = unit(np.cross(e, [0.3, 0.5, 0.81]))
        b = np.cross(e, a)
        P = np.concatenate([[c + e * h * r + (a * x + b * y) * w * r for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))]
                            for h, w in ((-0.86, 0.62), (0, 1.16), (0.86, 0.62))])
        F = [t for k in (0, 4) for j in range(4) for t in ((k + j, k + (j + 1) % 4, k + 4 + j), (k + (j + 1) % 4, k + 4 + (j + 1) % 4, k + 4 + j))]
        perto = v[np.argmin(((P[:, None] - m.V[v][None]) ** 2).sum(-1), 1)]
        out.append(Malha(P, np.array(F), limitar(m.W[perto])))
    return (somar(out) if out else None), resto
