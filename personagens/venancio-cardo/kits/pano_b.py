"""Peças de pano da segunda família: a superfície do próprio pano, recortada e empurrada para fora, com os mesmos pesos.

O pano é lido do `corpo.glb` (o cheio ou o leve), não da cena: é a malha que vai para o jogo, e por isso a peça assenta nela em
qualquer pose. `Pano` guarda uma folha (posição, normal, pesos); `refinar` parte arestas, `cortar` recorta por um campo (mm, < 0
dentro) e `peca` empurra e fecha a beirada até um pouco abaixo do pano.
"""
from __future__ import annotations

import pathlib

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import leve as L
import leve_malha as M

AQUI = pathlib.Path(__file__).resolve().parent
unit = M.unit


class Pano:
    """V (n,3), N (n,3), W (n,ossos), F (m,3), sem vértice repetido."""

    def __init__(s, V, N, W, F, ossos):
        s.V, s.N, s.W, s.F, s.ossos = V, N, W, F, ossos

    def faces(s, m):
        u, i = np.unique(s.F[m], return_inverse=True)
        return Pano(s.V[u], s.N[u], s.W[u], i.reshape(-1, 3), s.ossos)

    def arestas(s):
        e = np.sort(np.concatenate([s.F[:, [0, 1]], s.F[:, [1, 2]], s.F[:, [2, 0]]]), 1)
        return np.unique(e, axis=0, return_counts=True)

    def borda(s):
        """Arestas de borda, no sentido das faces."""
        d = np.concatenate([s.F[:, [0, 1]], s.F[:, [1, 2]], s.F[:, [2, 0]]])
        _, i, n = np.unique(np.sort(d, 1), axis=0, return_inverse=True, return_counts=True)
        return d[n[i.ravel()] == 1]

    def arvore(s):
        return BVHTree.FromPolygons(s.V.tolist(), s.F.tolist(), all_triangles=True)

    def areas(s):
        return np.linalg.norm(np.cross(s.V[s.F[:, 1]] - s.V[s.F[:, 0]], s.V[s.F[:, 2]] - s.V[s.F[:, 0]]), axis=1) / 2

    def misturar(s, campo, voltas):
        """Média com os vizinhos."""
        e = s.arestas()[0]
        x = np.asarray(campo, float).copy()
        g = np.bincount(e.ravel(), minlength=len(s.V)).astype(float)
        k = (slice(None),) + (None,) * (x.ndim - 1)
        for _ in range(voltas):
            y = np.zeros_like(x)
            np.add.at(y, e[:, 0], x[e[:, 1]])
            np.add.at(y, e[:, 1], x[e[:, 0]])
            x = 0.5 * x + 0.5 * y / np.maximum(g, 1)[k]
        return x

    def em(s, P, arv=None):
        """(ponto, normal, pesos) do pano mais perto de cada ponto de P."""
        arv = arv or s.arvore()
        Q, N, W = [], [], []
        for p in np.atleast_2d(P):
            q, _, f, _ = arv.find_nearest(Vector(p))
            t = s.F[f]
            a, b, c = s.V[t]
            v0, v1, v2 = b - a, c - a, np.array(q) - a
            d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
            k = d00 * d11 - d01 * d01 + 1e-18
            y, z = (d11 * d20 - d01 * d21) / k, (d00 * d21 - d01 * d20) / k
            w = np.clip([1 - y - z, y, z], 0, 1)
            w /= w.sum()
            Q.append(np.array(q))
            N.append(unit(w @ s.N[t]))
            W.append(w @ s.W[t])
        return np.array(Q), np.array(N), np.array(W)


def _levar(s, campo, P):
    """Um campo dos vértices da folha, lido nos pontos P (o lugar mais perto)."""
    arv, r = s.arvore(), []
    for q in P:
        h, _, i, _ = arv.find_nearest(Vector(q))
        a, b, c = s.F[i]
        w = M.baricentro(np.array([h[:]]), s.V[[a]], s.V[[b]], s.V[[c]])[0]
        r.append(np.clip(w, 0, 1) @ np.asarray(campo)[[a, b, c]])
    return np.array(r)


Pano.levar = _levar


def ler(corpo, material, peca, lado=None):
    """A folha `material` da `peca` (nomes do leve.py) de um corpo.glb cheio, soldada."""
    g = M.Glb(corpo)
    m = g.malha()
    L.grupos_do_corpo(g, m)
    k = next(i for i, x in enumerate(g.j["materials"]) if x["name"] == material)
    return soldar(m.faces((m.mat == k) & (m.g == L.NOMES.index(peca))), g.ossos)


def ler_leve(corpo, cheio, alcance=0.012, furos=False):
    """A mesma folha no corpo leve (um material só): as faces que estão rentes à folha cheia e viradas para o mesmo lado."""
    g = M.Glb(corpo)
    m = g.malha()
    arv, n = cheio.arvore(), m.normais()
    c = m.V[m.F].mean(1)
    ok = np.zeros(len(m.F), bool)
    for i, (p, q) in enumerate(zip(c, n)):
        h = arv.find_nearest(Vector(p), alcance)
        ok[i] = h[0] is not None and h[1] @ Vector(q) > 0.3
    G = m.solda()[m.F]                                                       # na dobra apertada a face vira-se: entra quando os três cantos já são da folha
    rente = np.array([arv.find_nearest(Vector(p), .025)[0] is not None for p in c])
    for _ in range(6):
        tem = np.zeros(G.max() + 1, bool)
        tem[G[ok]] = True
        nova = rente & ~ok & tem[G].all(1)
        if not nova.any():
            break
        ok |= nova
    s = soldar(m.faces(ok), g.ossos)
    W, V, F = s.W / s.W.sum(1, keepdims=True), s.V, s.F                       # na leve o peso vem em inteiros
    # o fundo de prega que o corpo leve não tem (nunca se vê) é remendado: a peça passa por cima dele
    for v in volta(s.borda())[2 if furos else 99:]:
        if v[0] != v[-1] or len(v) > 30:
            continue
        v = v[:-1]
        F = np.vstack([F, [(b, a, len(V)) for a, b in zip(v, v[1:] + v[:1])]])
        V, W = np.vstack([V, V[v].mean(0)]), np.vstack([W, W[v].mean(0)])
    return Pano(V, unit(cheio.em(V)[1]), W, F, s.ossos)


def soldar(m, ossos):
    i = m.solda()
    n = i.max() + 1
    c = np.bincount(i)[:, None]
    V, W = np.zeros((n, 3)), np.zeros((n, m.W.shape[1]))
    np.add.at(V, i, m.V)
    np.add.at(W, i, m.W)
    F = i[m.F]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]
    V, W = V / c, W / c
    N = np.zeros((n, 3))
    q = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for k in range(3):
        np.add.at(N, F[:, k], q)
    return Pano(V, unit(N), W, F, ossos)


def _partir(p, marca):
    """Parte ao meio as arestas marcadas (índices de `p.arestas()`), sem deixar nó solto."""
    e, _ = p.arestas()
    n = len(p.V)
    novo = np.full(len(e), -1)
    novo[marca] = n + np.arange(len(marca))
    casa = {tuple(x): k for x, k in zip(e[marca].tolist(), novo[marca].tolist())}
    a, b = e[marca].T
    V, N, W = np.vstack([p.V, (p.V[a] + p.V[b]) / 2]), np.vstack([p.N, unit(p.N[a] + p.N[b])]), np.vstack([p.W, (p.W[a] + p.W[b]) / 2])
    F = []
    for t in p.F.tolist():
        m = [casa.get((min(t[i], t[(i + 1) % 3]), max(t[i], t[(i + 1) % 3]))) for i in range(3)]
        q = sum(x is not None for x in m)
        if q == 0:
            F.append(t)
        elif q == 3:
            F += [[t[0], m[0], m[2]], [m[0], t[1], m[1]], [m[2], m[1], t[2]], m]
        else:
            i = next(k for k in range(3) if (m[k] is not None and (q == 1 or m[(k + 1) % 3] is not None)))
            x, y, z, u, v = t[i], t[(i + 1) % 3], t[(i + 2) % 3], m[i], m[(i + 1) % 3]
            if q == 1:
                F += [[x, u, z], [u, y, z]]
            elif np.linalg.norm(V[x] - V[v]) < np.linalg.norm(V[u] - V[z]):
                F += [[u, y, v], [x, u, v], [x, v, z]]
            else:
                F += [[u, y, v], [x, u, z], [u, v, z]]
    return Pano(V, N, W, np.array(F), p.ossos)


def refinar(p, lado, voltas=6):
    """Parte as arestas maiores que `lado(meio)` (m)."""
    for _ in range(voltas):
        e, _ = p.arestas()
        c = np.linalg.norm(p.V[e[:, 0]] - p.V[e[:, 1]], axis=1)
        m = np.flatnonzero(c > lado((p.V[e[:, 0]] + p.V[e[:, 1]]) / 2))
        if not len(m):
            break
        p = _partir(p, m)
    return p


def cortar(p, d, cola=0.22):
    """Só a parte com d < 0 (d em mm, por vértice). O vértice que está quase na linha vai para ela, para não sobrar triângulo fino."""
    d = np.asarray(d, float).copy()
    V, N, W = p.V.copy(), p.N.copy(), p.W.copy()
    e, _ = p.arestas()
    x = e[(d[e[:, 0]] < 0) != (d[e[:, 1]] < 0)]
    t = d[x[:, 0]] / (d[x[:, 0]] - d[x[:, 1]])
    perto = {}
    for (a, b), k in zip(x.tolist(), t.tolist()):
        for v, o, q in ((a, b, k), (b, a, 1 - k)):
            if q < cola and q < perto.get(v, (9,))[0]:
                perto[v] = (q, o)
    for v, (q, o) in perto.items():
        V[v], N[v], W[v] = p.V[v] * (1 - q) + p.V[o] * q, unit(p.N[v] * (1 - q) + p.N[o] * q), p.W[v] * (1 - q) + p.W[o] * q
        d[v] = 0
    casa, nV, nN, nW = {}, [], [], []

    def meio(a, b):
        k = (min(a, b), max(a, b))
        if k not in casa:
            q = d[a] / (d[a] - d[b])
            casa[k] = len(V) + len(nV)
            nV.append(V[a] * (1 - q) + V[b] * q)
            nN.append(unit(N[a] * (1 - q) + N[b] * q))
            nW.append(W[a] * (1 - q) + W[b] * q)
        return casa[k]
    F = []
    for t in p.F.tolist():
        s = d[t]
        if (s <= 0).all():
            if (s < 0).any():
                F.append(t)
            continue
        if (s >= 0).all():
            continue
        pol = []
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            if d[a] <= 0:
                pol.append(a)
            if (d[a] < 0 < d[b]) or (d[b] < 0 < d[a]):
                pol.append(meio(a, b))
        F += [[pol[0], pol[i], pol[i + 1]] for i in range(1, len(pol) - 1)]
    r = Pano(np.vstack([V, *[np.array(x)[None] for x in nV]]) if nV else V, np.vstack([N, np.array(nN)]) if nN else N,
             np.vstack([W, np.array(nW)]) if nW else W, np.array(F), p.ossos)
    return r.faces(r.areas() > 1e-9)


def sem_migalhas(p, menor=30):
    """Tira os pedaços soltos com menos de `menor` faces."""
    n = len(p.V)
    e, _ = p.arestas()
    l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1]
    k = l[p.F[:, 0]]
    return p.faces(np.bincount(k)[k] >= menor)


def por_fora(p, D, alvo, Bs, solto=.25, voltas=6, teto=1.8):
    """Acerta o empurrão `D` (m, por vértice) para que ele fique `alvo` (m) por fora do pano em todas as poses `Bs`. Numa prega que se
    abre, o "para fora" medido em T-pose fica torto e a peça afundaria no pano; aqui a direção é a que serve a todas. A primeira
    pose é a guarda, a que mais se vê: nela a altura é a desenhada."""
    rot = [np.einsum("nk,kij->nij", p.W, B_[:, :3, :3]) for B_ in Bs]
    nor = []
    for B_ in Bs:
        X = M.Malha(p.V, p.F, p.W).posar(B_)
        q = np.cross(X[p.F[:, 1]] - X[p.F[:, 0]], X[p.F[:, 2]] - X[p.F[:, 0]])
        N = np.zeros_like(X)
        for k in range(3):
            np.add.at(N, p.F[:, k], q)
        nor.append(unit(N))
    G = np.stack([np.einsum("nij,ni->nj", R, n) for R, n in zip(rot, nor)])                      # (poses, n, 3): G·d = quanto fica por fora
    d = D.copy()
    I = np.eye(3)[None] * solto * len(Bs) * .04
    for _ in range(voltas):
        falta = np.einsum("knj,nj->kn", G, d) < alvo[None] * .75
        w = np.where(falta, 1.0, .02)
        w[0] = 4.0
        A = np.einsum("kn,kni,knj->nij", w, G, G) + I
        b = np.einsum("kn,kni,n->ni", w, G, alvo) + np.einsum("nij,nj->ni", np.broadcast_to(I, A.shape), D)
        d = np.linalg.solve(A, b[..., None])[..., 0]
    r = np.linalg.norm(d, axis=1) / np.maximum(np.linalg.norm(D, axis=1), 1e-6)
    return d / np.maximum(r / teto, 1)[:, None]


def fechar(p, h, aneis, alisa=0, minimo=1.0, Bs=None):
    """Empurra `p` por `h` (mm por vértice) e fecha a beirada: cada anel é (mm na normal, mm para dentro da peça) e o primeiro
    recoloca a própria beirada. Os anéis podem ser função da posição do vértice de borda. Devolve (V, F, W, origem do vértice, anel)."""
    V = p.V + p.N * np.asarray(h, float)[:, None] / 1000
    if alisa:                                                               # a lã passa por cima do vinco, mas nunca afunda no pano
        q = p.misturar(V, alisa)
        s = ((q - p.V) * p.N).sum(1, keepdims=True)
        V = q + p.N * np.maximum(minimo / 1000 - s, 0)
    if Bs is not None:
        D = V - p.V
        D = por_fora(p, D, np.maximum((D * p.N).sum(1), 0), Bs)
        V = p.V + p.misturar(D, 2)
    b = p.borda()
    iv = np.unique(b)
    # direção para dentro da peça, deitada no pano
    dentro = np.zeros_like(p.V)
    t = p.V[b[:, 1]] - p.V[b[:, 0]]
    for k in range(2):
        np.add.at(dentro, b[:, k], np.cross(unit(p.N[b[:, 0]] + p.N[b[:, 1]]), t))
    dentro -= p.N * (dentro * p.N).sum(1, keepdims=True)
    dentro = unit(dentro)
    an = aneis(p.V[iv]) if callable(aneis) else [(np.full(len(iv), float(a)), np.full(len(iv), float(c))) for a, c in aneis]
    pos = lambda a, c: p.V[iv] + (p.N[iv] * np.asarray(a)[:, None] + dentro[iv] * np.asarray(c)[:, None]) / 1000  # noqa: E731
    V = V.copy()
    solta = np.isnan(an[0][0])                                              # sem altura: fica a do pano empurrado, só recua
    V[iv] = np.where(solta[:, None], V[iv] + dentro[iv] * an[0][1][:, None] / 1000, pos(np.nan_to_num(an[0][0]), an[0][1]))
    if Bs is not None:                                                      # a borda recolocada também segue a direção que serve a todas
        D = V - p.V
        D = por_fora(p, D, np.maximum((D * p.N).sum(1), 0), Bs)
        V[iv] = np.where(solta[:, None], V[iv], p.V[iv] + D[iv])
    lugar = np.full(len(p.V), -1)
    lugar[iv] = np.arange(len(iv))
    Vs, Fs, Ws, orig, qual, ant = [V], [p.F], [p.W], [np.arange(len(p.V))], [np.zeros(len(p.V), int)], iv
    n = len(V)
    a, c = b.T
    for k, x in enumerate(an[1:], 1):
        novo = n + np.arange(len(iv))
        Vs.append(pos(*x))
        Ws.append(p.W[iv])
        orig.append(iv)
        qual.append(np.full(len(iv), k))
        ia, ic, ja, jc = ant[lugar[a]], ant[lugar[c]], novo[lugar[a]], novo[lugar[c]]
        Fs += [np.stack([ic, ia, ja], 1), np.stack([ic, ja, jc], 1)]
        ant, n = novo, n + len(iv)
    return np.vstack(Vs), np.vstack(Fs), np.vstack(Ws), np.concatenate(orig), np.concatenate(qual)


def objeto(nome, V, F, W, ossos, mat, vivo=60, atrib=None):
    """Malha no Blender com os pesos (até 4 por vértice), normais suaves e os atributos que a pintura lê."""
    import comum as C
    import volume as VO
    me = bpy.data.meshes.new(nome)
    me.from_pydata(V.tolist(), [], F.tolist())
    me.update()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    pesar(ob, W, ossos)
    me.set_sharp_from_angle(angle=np.radians(vivo))
    q, cv = C.curvatura(ob)
    VO.atributo(ob, "quina", q)
    VO.atributo(ob, "cavidade", cv)
    for k, x in (atrib or {}).items():
        VO.atributo(ob, k, x)
    me.normals_split_custom_set([tuple(c.vector) for c in me.corner_normals])
    return ob


def quatro(W):
    """Os 4 maiores pesos de cada vértice, somando 1."""
    W = np.asarray(W, float)
    c = np.sort(W, 1)[:, -4][:, None]
    W = np.where(W >= np.maximum(c, 1e-3), W, 0)
    return W / W.sum(1, keepdims=True)


def nome_do_osso(n):
    """O .glb lido traz o nome sem o prefixo do esqueleto."""
    return n if n.startswith("sec_") else "mixamorig:" + n


def pesar(ob, W, ossos):
    ob.vertex_groups.clear()
    W = quatro(W)
    if len(W) == 1:
        W = np.repeat(W, len(ob.data.vertices), 0)
    for k in np.flatnonzero(W.max(0) > 0):
        g = ob.vertex_groups.new(name=nome_do_osso(ossos[k]))
        for i in np.flatnonzero(W[:, k] > 0).tolist():
            g.add([i], float(W[i, k]), "REPLACE")
    return ob


def distancia(curva, P):
    """mm até uma polilinha densa (pontos)."""
    return cKDTree(curva).query(P)[0] * 1000


def adensar(P, arestas, passo=0.002):
    """Pontos ao longo das arestas (índices em P)."""
    r = []
    for a, b in arestas:
        n = max(int(np.linalg.norm(P[a] - P[b]) / passo), 1)
        r.append(P[a] + (P[b] - P[a]) * (np.arange(n + 1) / n)[:, None])
    return np.vstack(r)


def enxugar(V, F, W, alvo):
    """Reduz a malha pronta até `alvo` triângulos, olhando as poses em que o pano mais se mexe. Devolve (V, F, W, vértice de origem)."""
    pr = L.chave_poses(M.Glb(L.CHEIA / "corpo.glb"))
    r = M.reduzir(M.Malha(V, F, W), alvo, pr)
    _, i, k = np.unique((r.V * 1e6).round().astype(int), axis=0, return_index=True, return_inverse=True)     # sem ponto repetido
    F = k.ravel()[r.F]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]
    print("[pano_b] redução:", len(r.V), "->", len(i), "pontos", len(F), "faces")
    return r.V[i], F, r.W[i], cKDTree(V).query(r.V[i])[1]


def volta(b):
    """Arestas de borda (no sentido das faces) -> listas de vértices em ordem."""
    seg = {a: c for a, c in b.tolist()}
    ini = [a for a in seg if a not in set(seg.values())]
    out, visto = [], set()
    for a in ini + list(seg):
        r = []
        while a in seg and a not in visto:
            visto.add(a)
            r.append(a)
            a = seg[a]
        if r:
            out.append(r + [a])
    return sorted(out, key=len, reverse=True)


class Andada:
    """Distância (mm) andada sobre o pano até a beira `curva`: a dobra que passa perto pelo ar não conta. `B`: a pose em que se anda; a
    T-pose estica o canto do ombro. `nos(p)` dá o valor exato nos vértices de um pedaço do pano; chamar com pontos soltos procura o pano
    mais perto em T-pose e só serve longe de dobra apertada."""

    def __init__(s, pano, curva, B, passo=.007, alisa=4):
        s.curva, s.B, s.passo, s.alisa = cKDTree(curva), B, passo, alisa
        s.d, s.V = s._andar(pano)
        s.arv = cKDTree(s.V)

    def _andar(s, pano):
        from scipy.sparse.csgraph import dijkstra
        q = refinar(pano, lambda c: np.full(len(c), s.passo), 5)
        e, _ = q.arestas()
        # também de um triângulo ao vizinho, por cima da aresta: sem isso o caminho anda em ziguezague
        dono, extra = {}, []
        for a, b, c in q.F.tolist():
            for x, y, z in ((a, b, c), (b, c, a), (c, a, b)):
                k = (min(x, y), max(x, y))
                if k in dono:
                    extra.append((dono[k], z))
                dono[k] = z
        e = np.vstack([e, np.array(extra)])
        X = M.Malha(q.V, q.F, q.W).posar(s.B)
        c = np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1)
        n = len(q.V)
        d0 = s.curva.query(q.V)[0]
        ini = np.unique(q.borda())                                          # só a beira: o pano dobrado que encosta nela não conta
        ini = ini[d0[ini] < 1e-4]
        g = coo_matrix((np.r_[c, d0[ini] + 1e-6], (np.r_[e[:, 0], np.full(len(ini), n)], np.r_[e[:, 1], ini])), (n + 1, n + 1)).tocsr()
        d = dijkstra(g, directed=False, indices=n)[:n]
        return q.misturar(np.where(np.isfinite(d), d, d0) * 1000, s.alisa), q.V

    def nos(s, p):
        d, V = s._andar(p)
        assert np.allclose(V[:len(p.V)], p.V), "refinar trocou a ordem dos vértices"
        return d[:len(p.V)]

    def __call__(s, P):
        r, i = s.arv.query(P, k=4)
        w = 1 / (r + 2e-4) ** 2
        return (s.d[i] * w).sum(1) / w.sum(1)


def guarda():
    """Matrizes de pele do primeiro quadro do idle-loop."""
    return M.Glb(L.CHEIA / "corpo.glb").matrizes("idle-loop", 0.0)


def poses(quais, n=4):
    """Matrizes de pele de `n` instantes de cada ação: as do corpo.glb e as de acoes/venancio_acoes.glb, coladas numa cópia temporária."""
    import tempfile
    import sys
    pasta = L.AQUI.parent / "acoes"
    g = M.Glb(L.CHEIA / "corpo.glb")
    tem = {a["name"] for a in g.j["animations"]}
    if set(quais) - tem:
        sys.path[:0] = [str(pasta)]
        from acoes_novas import anexar
        with tempfile.TemporaryDirectory() as d:
            arq = pathlib.Path(d) / "corpo.glb"
            anexar(str(L.CHEIA / "corpo.glb"), str(pasta / "venancio_acoes.glb"), str(arq), sorted(set(quais) - tem))
            g = M.Glb(arq)
    return [g.matrizes("idle-loop", 0.0)] + [g.matrizes(a, t) for a in quais for t in np.linspace(0, g.duracao(a) * .98, n)]


def por_cima(Vv, F, W, anel, pano, Bs, folga=1.0, teto=5.0, voltas=3, so=None):
    """Levanta a peça só onde o pano aparece por cima dela em alguma pose. A peça tem malha mais fina que o pano, e na dobra os dois se
    afastam alguns milímetros mesmo com pesos iguais. O que passa mais que `teto` é o pano dobrado por cima de si mesmo: fica."""
    Vv = Vv.copy()
    fora = F[(anel[F] == 0).any(1)]
    for _ in range(voltas):
        sobe = np.zeros(len(Vv))
        for B_ in Bs:
            X, Y = M.Malha(Vv, fora, W).posar(B_), M.Malha(pano.V, pano.F, pano.W).posar(B_)
            arv = M.bvh(Y, pano.F)
            nf = unit(np.cross(X[fora[:, 1]] - X[fora[:, 0]], X[fora[:, 2]] - X[fora[:, 0]]))
            for peso in ((1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)):
                w = np.array(peso, float) / sum(peso)
                for t, c in enumerate(np.einsum("k,nkx->nx", w, X[fora])):
                    h = arv.ray_cast(Vector(c), Vector(nf[t]), teto / 1000)
                    if h[0] is not None and h[1].dot(Vector(nf[t])) > .2:
                        sobe[fora[t]] = np.maximum(sobe[fora[t]], h[3] * 1000 + folga)
        if not sobe.any():
            break
        N = np.zeros_like(Vv)
        q = np.cross(Vv[F[:, 1]] - Vv[F[:, 0]], Vv[F[:, 2]] - Vv[F[:, 0]])
        for k in range(3):
            np.add.at(N, F[:, k], q)
        sobe[anel > 1] = 0
        if so is not None:
            sobe[~so] = 0
        Vv += unit(N) * sobe[:, None] / 1000
    return Vv
