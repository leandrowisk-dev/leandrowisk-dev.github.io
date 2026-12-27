"""O que todas as peças usam: `Parte`, a passagem do desenho para o descanso, pesos, forro tirado do corpo."""
import numpy as np
from scipy.spatial import cKDTree

import esqueleto as E
from esqueleto import A3, giro, unit
from campo import liso
from chapas import Malha

L_, R_ = "Left", "Right"
MISTURA = {"Knee": (("UpLeg", .5), ("Leg", .5)), "Elbow": (("Arm", .5), ("ForeArm", .5)), "Tasset": (("UpLeg", .55), ("Hips", .45))}


LEVE = [False]                                                       # que versão se está a fazer


def vs(cheia, leve):
    """O valor desta versão."""
    return leve if LEVE[0] else cheia


class Parte:
    """Um objeto do modelo: malha no descanso (m), pesos por osso, encaixe e cor. `quina` = ângulo a partir do qual a aresta é viva."""

    def __init__(s, nome, encaixe, cor, M, W, quina=33):
        s.nome, s.encaixe, s.cor, s.V, s.F, s.quina = nome, encaixe, cor, M.V, M.F, quina
        if M.T is not None:                                            # planta à escala da peça (m)
            x = lambda A, B: np.linalg.norm(np.cross(A, B), axis=1).sum()  # noqa: E731
            t = np.pad(M.T, ((0, 0), (0, 0), (0, 1)))
            M.T = M.T * np.sqrt(x(M.V[M.F[:, 1]] - M.V[M.F[:, 0]], M.V[M.F[:, 2]] - M.V[M.F[:, 0]]) / max(x(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), 1e-12))
        s.N, s.S, s.campo, s.T, s.vira = M.N, M.S, M.campo, M.T, M.vira
        n = len(M.V)
        s.W = {o: np.broadcast_to(np.asarray(w, float), (n,)).copy() for o, w in W.items()}
        t = sum(s.W.values())
        s.W = quatro({o: w / t for o, w in s.W.items()})


def pesos(osso):
    """Nome de osso do desenho -> pesos do modelo."""
    for k, l in MISTURA.items():
        if osso.endswith(k):
            lado = osso[:-len(k)]
            return {(q if q == "Hips" else lado + q): w for q, w in l}
    return {osso: 1.0}


def assenta(esq, M, osso):
    """Peça em mm no descanso do desenho -> metros no descanso do modelo."""
    R, t, h = esq.d.quadro(osso)
    V, N = (cinta(M.V, M.N) if osso in ("Spine1", "Spine2", "Hips") else (M.V, M.N))
    return Malha((V / 1000 - h) @ R.T + t, M.F, None if N is None else N @ R.T, de=M)


CINTA = .13


def cinta(V, N=None):
    """Aperta a cintura (mm do desenho): o tórax fica mais largo do que ela e a figura deixa de ser uma caixa."""
    z = V[:, 2]
    k = CINTA * liso(1000, 1130, z) * liso(1400, 1200, z)
    e = np.stack([1 - k, 1 - .45 * k, np.ones(len(V))], 1)
    X = (V - [0, -22, 0]) * e + [0, -22, 0]
    return X, N if N is None else unit(N / np.array([1 - CINTA * .5, 1, 1]) if k.max() > .06 else N)


def dos_dois(esq, nome, encaixe, cor, M, osso, W=None, **k):
    """Peça do lado esquerdo e o seu espelho."""
    out = []
    W = W(M) if callable(W) else W
    for l, X, o in (("E", M, osso), ("D", M.espelho(), osso.replace(L_, R_))):
        w = pesos(o) if W is None else {q.replace(L_, R_) if l == "D" else q: v for q, v in W.items()}
        out.append(Parte(f"{nome}_{l}", encaixe, cor, assenta(esq, X, o), w, **k))
    return out


def um(esq, nome, encaixe, cor, M, osso, W=None, **k):
    return [Parte(nome, encaixe, cor, assenta(esq, M, osso), W or pesos(osso), **k)]


def do_corpo(esq, V, k=6, ossos=None):
    """Pesos do corpo humano nos pontos V, no máximo 4 por vértice."""
    d, i = cKDTree(esq.V0).query(V, k=k)
    w = 1 / (d + .002) ** 2
    w = np.einsum("nk,nkb->nb", w / w.sum(1, keepdims=True), esq.W[i])
    if ossos:
        w[:, [q for q, n in enumerate(esq.nomes) if n not in ossos]] = 0
        w += 1e-9 * (np.array(esq.nomes) == ossos[0])
        w /= w.sum(1, keepdims=True)
    return quatro({n: w[:, q] for q, n in enumerate(esq.nomes) if w[:, q].max() > .01})


def quatro(W):
    ns = list(W)
    M = np.stack([np.broadcast_to(W[n], np.shape(next(iter(W.values())))) for n in ns], 1).copy()
    if M.shape[1] > 4:
        c = np.sort(M, 1)[:, -4][:, None]
        M[M < c] = 0
    M[M < .02] = 0
    M /= M.sum(1, keepdims=True)
    return {n: M[:, q] for q, n in enumerate(ns) if M[:, q].max() > 0}


def reduz_malha(V, F, alvo, simetria=False, peso=None, protege=None):
    """Redução por colapso (Blender). protege: vértices que não se mexem (0 a 1 = o quanto pode reduzir)."""
    import bpy
    me = bpy.data.meshes.new("_r")
    me.from_pydata(np.asarray(V).tolist(), [], np.asarray(F).tolist())
    o = bpy.data.objects.new("_r", me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio = min(1.0, alvo / len(F))
    if simetria:
        m.use_symmetry, m.symmetry_axis = True, "X"
    if protege is not None:
        g = o.vertex_groups.new(name="p")
        for q in np.unique(np.round(protege, 1)):
            g.add(np.flatnonzero(np.round(protege, 1) == q).tolist(), float(q), "REPLACE")
        m.vertex_group, m.vertex_group_factor = "p", 1.0
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    e.calc_loop_triangles()
    X = np.array([v.co for v in e.vertices])
    T = np.array([t.vertices for t in e.loop_triangles])
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
    return Malha(X, T)


def forro(esq, dentro, alvo, sai=.006, simetria=False):
    """Malha de ferro ou luva: a zona do corpo escolhida por `dentro(V)`, empurrada para fora e reduzida."""
    import campo as C
    V = esq.V0
    N = C.normais(V, esq.F)
    F = esq.F[dentro(V)[esq.F].all(1)]
    us, inv = np.unique(F, return_inverse=True)
    M = reduz_malha((V + N * sai)[us], inv.reshape(-1, 3), alvo, simetria)
    M.V, M.S = M.V, M.V * 1000
    M.campo = ("corpo",)
    return M


def tira(C, N, larg, alto=4.0, plana=False):
    """Correia: duas águas baixas (3 vértices de través); `plana` = folha de dois. C, N em mm."""
    if plana:
        return _fita(C, N, larg)
    C, N = np.asarray(C, float), np.asarray(N, float)
    T = unit(np.gradient(C, axis=0))
    B = np.cross(T, N)
    G = np.stack([C - B * larg / 2 - N * alto, C + N * 1.0, C + B * larg / 2 - N * alto], 1)
    m = len(G)
    F = []
    for i in range(m - 1):
        for j in range(2):
            a, b, c, d = i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3
            F += [(a, b, c), (a, c, d)]
    M = Malha(G.reshape(-1, 3), F)
    c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    M.T = np.stack([(M.F % 3 - 1) * larg / 2, c[M.F // 3]], -1) / 1000
    q = M.F[0]
    if np.cross(M.V[q[1]] - M.V[q[0]], M.V[q[2]] - M.V[q[0]]) @ N[0] < 0:
        M.F, M.T = M.F[:, ::-1], M.T[:, ::-1]
    return M


def _fita(C, N, larg):
    C, N = np.asarray(C, float), np.asarray(N, float)
    B = np.cross(unit(np.gradient(C, axis=0)), N) * larg / 2
    m = len(C)
    i = np.arange(m - 1)
    F = np.vstack([np.stack([i, i + 1, m + i], 1), np.stack([i + 1, m + i + 1, m + i], 1)])
    M = Malha(np.vstack([C - B, C + B]), F)
    c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    M.T = np.stack([np.where(F < m, -larg / 2, larg / 2), c[F % m]], -1) / 1000
    q = M.F[0]
    if np.cross(M.V[q[1]] - M.V[q[0]], M.V[q[2]] - M.V[q[0]]) @ N[0] < 0:
        M.F, M.T = M.F[:, ::-1], M.T[:, ::-1]
    return M


def tira_na_chapa(peca, *a, n=9, larg=None, plana=False, **k):
    """Correia desenhada como chapa (Fe.correia...) -> tira pela linha do meio do recorte."""
    from chapas import Folha, apanha
    rec = apanha(peca, *a, **k)
    F_ = Folha(rec)
    ce, no = [], []
    for j in range(F_.forma[1]):
        i = np.flatnonzero(F_.D[:, j] < 0)
        if len(i):
            q = int(i.mean())
            ce.append(F_.P[q, j])
            no.append(F_.N[q, j])
            comp = len(i) * F_.pa[q, j]
    s = np.linspace(0, len(ce) - 1, n).astype(int)
    return tira(np.array(ce)[s] + np.array(no)[s] * 5.0, np.array(no)[s], larg or comp + 4, 6.0, plana)


def pedra(c, r, sem=0, nivel=1, rugas=.16):
    """Carvão: icosfera amassada."""
    import bmesh
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=nivel, radius=1.0)
    V = np.array([v.co for v in b.verts])
    F = np.array([[v.index for v in f.verts] for f in b.faces])
    b.free()
    rg = np.random.default_rng(sem)
    return Malha(np.asarray(c, float) + V * (1 + rg.uniform(-rugas, rugas, (len(V), 1))) * np.asarray(r, float), F)
