"""Malha em numpy para as peças dos camponeses: posição, faces, UV em METROS DO PANO, superfície,
cor e pesos andam juntos do começo ao fim. O bpy só entra para reduzir, juntar e exportar."""
from __future__ import annotations

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SUPS: list[str] = []                       # nomes das superfícies do design, na ordem em que aparecem


def sup_id(nome: str) -> int:
    if nome not in SUPS:
        SUPS.append(nome)
    return SUPS.index(nome)


def lin(h: str) -> np.ndarray:
    """#hex -> RGB linear."""
    c = np.array([int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def liso(a, b, x):
    """smoothstep; aceita a > b."""
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mistura(a, b, t):
    """Mistura duas cores lineares por vértice (t: n)."""
    t = np.asarray(t, float)[..., None]
    return np.asarray(a) * (1 - t) + np.asarray(b) * t


def unit(v, eps=1e-12):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), eps)


class Ruido:
    """Ruído suave e repetível: soma de senos com direções sorteadas (n pontos, d dimensões) -> ~[-1, 1]."""

    def __init__(self, semente=0, escala=1.0, oitavas=3, dim=3):
        r = np.random.default_rng(semente)
        self.k = [(unit(r.normal(size=(6, dim))) * (2 * np.pi / escala) * (1.9 ** o) * r.uniform(.7, 1.3, (6, 1)), r.uniform(0, 6.28, 6), .55 ** o)
                  for o in range(oitavas)]

    def __call__(self, P):
        P = np.asarray(P, float)
        s, t = 0, 0
        for k, f, a in self.k:
            s = s + a * np.sin(P @ k.T + f).sum(-1) / 2.4
            t += a
        return np.clip(s / t * 1.2, -1.3, 1.3)


class Malha:
    """V (n,3) | F (m,4), triângulo com -1 no fim | UV (m,4,2) em metros | ilha, sup (m) | cor (n,3) | W (n,ossos)."""

    def __init__(self, V, F, UV=None, sup="?", cor=(.5, .5, .5), W=None, ilha=None, nome="", grupos=None):
        self.V = np.asarray(V, float).reshape(-1, 3)
        F = np.asarray(F, int)
        if F.size == 0:
            F = np.zeros((0, 4), int)
        if F.shape[1] == 3:
            F = np.c_[F, -np.ones(len(F), int)]
        self.F = F
        self.UV = np.zeros((len(F), 4, 2)) if UV is None else np.asarray(UV, float)
        if self.UV.shape[1] == 3:
            self.UV = np.concatenate([self.UV, np.zeros((len(F), 1, 2))], 1)
        self.sup = np.full(len(F), sup_id(sup), int) if isinstance(sup, str) else np.asarray(sup, int)
        self.ilha = np.zeros(len(F), int) if ilha is None else np.asarray(ilha, int)
        c = np.asarray(cor, float)
        self.cor = np.tile(c, (len(self.V), 1)) if c.ndim == 1 else c.copy()
        self.W = W
        self.nome = nome
        self.angulo = 60.0                 # acima disto a aresta fica viva
        self.densidade = 1.0               # peso da peça no atlas
        self.Nc = None                     # normal própria por vértice (0 = usa a da malha)
        self.tinta = None                  # f(P, cor) -> cor: desenho por texel pela posição em T-pose

    # ---- básicos ----------------------------------------------------------
    def copia(self):
        m = Malha(self.V.copy(), self.F.copy(), self.UV.copy(), self.sup.copy(), self.cor.copy(), None if self.W is None else self.W.copy(), self.ilha.copy(), self.nome)
        m.angulo, m.densidade = self.angulo, self.densidade
        m.Nc, m.tinta = None if self.Nc is None else self.Nc.copy(), self.tinta
        return m

    def tris(self):
        """(k,3) índices, (k,) face de origem, (k,3) canto de origem."""
        q = self.F[:, 3] >= 0
        i = np.arange(len(self.F))
        T = np.vstack([self.F[:, :3], self.F[q][:, [0, 2, 3]]])
        return T, np.r_[i, i[q]], np.vstack([np.tile([0, 1, 2], (len(i), 1)), np.tile([0, 2, 3], (int(q.sum()), 1))])

    def n_tris(self):
        return int(len(self.F) + (self.F[:, 3] >= 0).sum())

    def normais(self, voltas=0):
        T, _, _ = self.tris()
        n = np.cross(self.V[T[:, 1]] - self.V[T[:, 0]], self.V[T[:, 2]] - self.V[T[:, 0]])
        N = np.zeros_like(self.V)
        for k in range(3):
            np.add.at(N, T[:, k], n)
        N = unit(N)
        for _ in range(voltas):
            N = unit(self._media(N))
        return N

    def arestas(self):
        T, _, _ = self.tris()
        q = self.F[:, 3] >= 0
        f3, f4 = self.F[~q], self.F[q]
        E = [f3[:, [0, 1]], f3[:, [1, 2]], f3[:, [2, 0]], f4[:, [0, 1]], f4[:, [1, 2]], f4[:, [2, 3]], f4[:, [3, 0]]]
        return np.unique(np.sort(np.vstack(E), 1), axis=0)

    def borda(self):
        q = self.F[:, 3] >= 0
        f3, f4 = self.F[~q], self.F[q]
        E = np.sort(np.vstack([f3[:, [0, 1]], f3[:, [1, 2]], f3[:, [2, 0]], f4[:, [0, 1]], f4[:, [1, 2]], f4[:, [2, 3]], f4[:, [3, 0]]]), 1)
        u, c = np.unique(E, axis=0, return_counts=True)
        return u[c == 1]

    def _media(self, X, E=None):
        E = self.arestas() if E is None else E
        S, c = np.zeros_like(X), np.zeros(len(X))
        np.add.at(S, E[:, 0], X[E[:, 1]])
        np.add.at(S, E[:, 1], X[E[:, 0]])
        np.add.at(c, E.ravel(), 1)
        c = np.maximum(c, 1)
        return S / (c[:, None] if X.ndim > 1 else c)

    def alisar(self, voltas=1, f=.5, peso=None, borda=True):
        """Laplaciano. `peso` (n) dosa por vértice; a borda não anda se `borda`."""
        E = self.arestas()
        w = np.ones(len(self.V)) if peso is None else np.asarray(peso, float).copy()
        if borda and len(b := self.borda()):
            w[np.unique(b)] = 0
        for _ in range(voltas):
            self.V += (self._media(self.V, E) - self.V) * f * w[:, None]
        return self

    def filtra(self, faces):
        """Fica só com as faces marcadas; limpa vértices soltos."""
        F = self.F[faces]
        us = np.unique(F[F >= 0])
        novo = -np.ones(len(self.V) + 1, int)
        novo[us] = np.arange(len(us))
        m = Malha(self.V[us], novo[F], self.UV[faces], self.sup[faces], self.cor[us], None if self.W is None else self.W[us], self.ilha[faces], self.nome)
        m.angulo, m.densidade = self.angulo, self.densidade
        m.Nc, m.tinta = None if self.Nc is None else self.Nc[us], self.tinta
        return m

    def centros(self):
        q = (self.F[:, 3] >= 0)[:, None]
        P = self.V[self.F]
        return np.where(q, P.mean(1), P[:, :3].mean(1))

    def inverter(self):
        q = self.F[:, 3] >= 0
        self.F[:, [1, 2]] = np.where(q[:, None], self.F[:, [1, 2]], self.F[:, [2, 1]])
        self.UV[~q] = self.UV[~q][:, [0, 2, 1, 3]]
        self.F[q] = self.F[q][:, [0, 3, 2, 1]]
        self.UV[q] = self.UV[q][:, [0, 3, 2, 1]]
        return self

    def espelhar(self, B=None):
        """Cópia do outro lado (x -> -x). Troca Left/Right nos pesos se B (lista de ossos) vier."""
        m = self.copia()
        m.V[:, 0] *= -1
        if self.tinta is not None:
            m.tinta = lambda P, c, f=self.tinta: f(P * [-1, 1, 1], c)
        if m.Nc is not None:
            m.Nc[:, 0] *= -1
        m.UV[:, :, 0] *= -1
        m.inverter()
        if m.W is not None and B is not None:
            tr = {"Left": "Right", "Right": "Left", "_E": "_D", "_D": "_E"}
            idx = []
            for n in B:
                o = next((n.replace(a, b) for a, b in tr.items() if a in n and n.replace(a, b) in B), n)
                idx.append(B.index(o))
            m.W = m.W[:, idx]
        return m

    def bvh(self):
        T, _, _ = self.tris()
        return BVHTree.FromPolygons([tuple(v) for v in self.V], [tuple(int(i) for i in t) for t in T])

    # ---- bpy ----------------------------------------------------------------
    def para_bpy(self, nome=None):
        me = bpy.data.meshes.new(nome or self.nome or "peca")
        me.from_pydata([tuple(v) for v in self.V], [], [tuple(int(i) for i in f if i >= 0) for f in self.F])
        me.update()
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        for p in me.polygons:
            p.use_smooth = True
        return ob


def juntar(ms, nome=""):
    ms = [m for m in ms if m is not None and len(m.F)]
    V, F, UV, sup, cor, W, ilha, n, ni = [], [], [], [], [], [], [], 0, 0
    for m in ms:
        V.append(m.V)
        F.append(np.where(m.F >= 0, m.F + n, -1))
        UV.append(m.UV)
        sup.append(m.sup)
        cor.append(m.cor)
        W.append(m.W)
        _, il = np.unique(m.ilha, return_inverse=True)
        ilha.append(il + ni)
        n += len(m.V)
        ni += il.max() + 1
    r = Malha(np.vstack(V), np.vstack(F), np.concatenate(UV), np.concatenate(sup), np.vstack(cor), None if any(w is None for w in W) else np.vstack(W), np.concatenate(ilha), nome or ms[0].nome)
    r.angulo, r.densidade = ms[0].angulo, ms[0].densidade
    if any(m.Nc is not None for m in ms):
        r.Nc = np.vstack([m.Nc if m.Nc is not None else np.zeros_like(m.V) for m in ms])
    return r


# ==========================================================================
# Construção
# ==========================================================================
def grade(P, sup, cor=(.5, .5, .5), fechada=False, uv=None, inverter=False, nome="", ilha=0):
    """Grade P[i, j] -> quads. i = linha (descendo), j = coluna (rodando). `fechada`: a última coluna emenda
    na primeira. A normal sai para (d/dj x d/di): para um tubo com j anti-horário visto de cima e i descendo,
    isso dá para FORA. UV em metros: comprimento de arco médio, ou `uv` (U[i,j], V[i,j]) com ncol+1 se fechada."""
    P = np.asarray(P, float)
    n, m = P.shape[:2]
    mc = m if fechada else m - 1
    I, J = np.meshgrid(np.arange(n - 1), np.arange(mc), indexing="ij")
    J1 = (J + 1) % m
    F = np.stack([I * m + J, (I + 1) * m + J, (I + 1) * m + J1, I * m + J1], -1).reshape(-1, 4)
    if uv is None:
        Q = np.concatenate([P, P[:, :1]], 1) if fechada else P
        du = np.linalg.norm(np.diff(Q, axis=1), axis=2).mean(0)
        dv = np.linalg.norm(np.diff(Q, axis=0), axis=2).mean(1)
        U, V = np.meshgrid(np.r_[0, np.cumsum(du)], -np.r_[0, np.cumsum(dv)])
    else:
        U, V = uv
    UV = np.stack([np.stack([U[I, J], V[I, J]], -1), np.stack([U[I + 1, J], V[I + 1, J]], -1),
                   np.stack([U[I + 1, J + 1], V[I + 1, J + 1]], -1), np.stack([U[I, J + 1], V[I, J + 1]], -1)], 2).reshape(-1, 4, 2)
    c = np.asarray(cor, float)
    if c.ndim == 3:
        c = c.reshape(-1, 3)
    g = Malha(P.reshape(-1, 3), F, UV, sup, c, nome=nome, ilha=np.full(len(F), ilha))
    if inverter:
        g.inverter()
    # quad degenerado (polo) vira triângulo
    return g


def limpar(m, tol=1e-6):
    """Funde vértices repetidos dentro da peça e joga fora faces sem área."""
    k = np.round(m.V / tol).astype(np.int64)
    _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    F = np.where(m.F >= 0, inv[np.maximum(m.F, 0)], -1)
    nF, nU, keep = [], [], []
    for a, (f, u) in enumerate(zip(F, m.UV)):
        s, t = [], []
        for x, y in zip(f, u):
            if x >= 0 and x not in s:
                s.append(x)
                t.append(y)
        if len(s) >= 3:
            nF.append(s + [-1] * (4 - len(s)))
            nU.append(t + [np.zeros(2)] * (4 - len(s)))
            keep.append(a)
    r = Malha(m.V[i], np.array(nF), np.array(nU), m.sup[keep], m.cor[i], None if m.W is None else m.W[i], m.ilha[keep], m.nome)
    r.angulo, r.densidade = m.angulo, m.densidade
    return r


def subdividir(m, vezes=1):
    """Catmull-Clark pelo Blender (só posição); para peça que sai da pele antes das dobras. Leva W junto."""
    ob = m.para_bpy()
    if m.W is not None:
        at = [ob.data.attributes.new(f"w{k}", "FLOAT", "POINT") for k in range(m.W.shape[1])]
        for k in range(m.W.shape[1]):
            if m.W[:, k].any():
                ob.data.attributes[f"w{k}"].data.foreach_set("value", m.W[:, k].astype(np.float32))
        del at
    md = ob.modifiers.new("s", "SUBSURF")
    md.levels = md.render_levels = vezes
    md.boundary_smooth = "PRESERVE_CORNERS"
    r = de_bpy(ob, m, W=m.W is not None)
    bpy.data.objects.remove(ob, do_unlink=True)
    return r


def de_bpy(ob, base, W=False):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    n = len(me.vertices)
    V = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", V)
    F = np.array([list(p.vertices) + [-1] * (4 - len(p.vertices)) for p in me.polygons], int)
    w = None
    if W:
        w = np.zeros((n, base.W.shape[1]))
        for k in range(base.W.shape[1]):
            if base.W[:, k].any():
                b = np.empty(n, np.float32)
                me.attributes[f"w{k}"].data.foreach_get("value", b)
                w[:, k] = b
    ev.to_mesh_clear()
    r = Malha(V.reshape(-1, 3), F, sup=SUPS[base.sup[0]] if len(base.sup) else "?", cor=base.cor[0], W=w, nome=base.nome)
    r.angulo, r.densidade = base.angulo, base.densidade
    return r


# ==========================================================================
# Alta -> baixa: Decimate e transferência de UV, cor, pesos e superfície pelo ponto mais perto
# ==========================================================================
def _bary(p, a, b, c):
    v0, v1, v2 = b - a, c - a, p - a
    d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
    den = d00 * d11 - d01 * d01
    if abs(den) < 1e-18:
        return np.array([1., 0, 0])
    v, w = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
    r = np.clip([1 - v - w, v, w], 0, 1)
    return r / r.sum()


def transferir(baixa, alta, uv=True):
    """Cor, pesos (e UV/ilha/superfície, por canto, dentro da ilha do centro da face) da alta para a baixa."""
    T, of, oc = alta.tris()
    tv = [tuple(v) for v in alta.V]
    tudo = BVHTree.FromPolygons(tv, [tuple(int(i) for i in t) for t in T])
    A = alta.V
    cor, W = np.zeros((len(baixa.V), 3)), None if alta.W is None else np.zeros((len(baixa.V), alta.W.shape[1]))
    for i, p in enumerate(baixa.V):
        q, _, t, _ = tudo.find_nearest(Vector(p))
        b = _bary(np.array(q), *A[T[t]])
        cor[i] = b @ alta.cor[T[t]]
        if W is not None:
            W[i] = b @ alta.W[T[t]]
    baixa.cor, baixa.W = cor, W
    if not uv:
        return baixa
    N = np.cross(A[T[:, 1]] - A[T[:, 0]], A[T[:, 2]] - A[T[:, 0]])
    N = unit(N)
    uvT = alta.UV[of[:, None], oc]
    chave = alta.ilha[of] * 1000 + alta.sup[of]
    arvs = {}
    C = baixa.centros()
    fn = np.cross(baixa.V[baixa.F[:, 1]] - baixa.V[baixa.F[:, 0]], baixa.V[baixa.F[:, 2]] - baixa.V[baixa.F[:, 0]])
    fn = unit(fn)
    for k in np.unique(chave):
        ids = np.where(chave == k)[0]
        arvs[k] = (ids, BVHTree.FromPolygons(tv, [tuple(int(i) for i in T[j]) for j in ids]))
    for f in range(len(baixa.F)):
        cs = [i for i in baixa.F[f] if i >= 0]
        votos = {}
        for p in [C[f]] + [(C[f] + baixa.V[i]) / 2 for i in cs]:
            perto = tudo.find_nearest_range(Vector(p), .004) or [tudo.find_nearest(Vector(p))]
            bons = [x for x in perto if x[2] is not None and N[x[2]] @ fn[f] > .2] or perto
            t = min(bons, key=lambda x: x[3])[2]
            votos[chave[t]] = votos.get(chave[t], 0) + 1
        k = max(votos, key=votos.get)
        ids, ar = arvs[k]
        baixa.ilha[f], baixa.sup[f] = k // 1000, k % 1000
        for c, i in enumerate(cs):
            p = baixa.V[i] * .97 + C[f] * .03            # puxa um fio para dentro: na costura, o canto cai do lado certo
            q, _, t, _ = ar.find_nearest(Vector(p))
            t = ids[t]
            baixa.UV[f, c] = _bary(np.array(q), *A[T[t]]) @ uvT[t]
    return baixa


def reduzir(alta, tris, peso=None, espelho=False, uv=True):
    """Decimate até `tris` triângulos. `peso` (n, 0..1): onde é 1 a malha fica mais densa."""
    if alta.n_tris() <= tris:
        return alta.copia()
    ob = alta.para_bpy("red")
    bpy.context.view_layer.objects.active = ob
    md = ob.modifiers.new("t", "TRIANGULATE")
    md = ob.modifiers.new("d", "DECIMATE")
    md.ratio = tris / alta.n_tris()
    md.use_collapse_triangulate = True
    if espelho:
        md.use_symmetry, md.symmetry_axis = True, "X"
    if peso is not None:
        g = ob.vertex_groups.new(name="p")
        for i, w in enumerate(np.clip(peso, 0, 1)):
            g.add([i], float(1 - w), "REPLACE")         # no Decimate, peso alto = reduz mais
        md.vertex_group, md.vertex_group_factor = "p", 1.0
    b = de_bpy(ob, alta)
    for _ in range(3):                                  # com peso/simetria a razão não bate de primeira
        if b.n_tris() <= tris * 1.02 and b.n_tris() > tris * .93:
            break
        md.ratio *= (tris / b.n_tris()) ** 1.1
        b = de_bpy(ob, alta)
    bpy.data.objects.remove(ob, do_unlink=True)
    return transferir(b, alta, uv)


# ==========================================================================
# Raios e projeção
# ==========================================================================
def mais_longe(bvh, o, d, alcance=1.0):
    """Distância até a ÚLTIMA superfície no raio o + t d (nan se não bater)."""
    p, t, r = Vector(o), 0.0, np.nan
    d = Vector(d)
    while True:
        h = bvh.ray_cast(p + d * t, d, alcance - t)
        if h[0] is None:
            return r
        r = (h[0] - p).length
        t = r + 1e-4


def perto(bvh, p):
    """(ponto, normal, distância com sinal: + por fora)."""
    q, n, _, d = bvh.find_nearest(Vector(p))
    s = (Vector(p) - q).dot(n)
    return np.array(q), np.array(n), d if s >= 0 else -d


def afastar(V, bvh, folga, voltas=2, alcance=.08):
    """Empurra para fora os pontos a menos de `folga` (m; número ou por vértice) da superfície."""
    V = V.copy()
    folga = np.broadcast_to(folga, len(V))
    for _ in range(voltas):
        for i in range(len(V)):
            h = bvh.find_nearest(Vector(V[i]), alcance)
            if h[0] is None:
                continue
            s = (Vector(V[i]) - h[0]).dot(h[1])
            if s < folga[i]:
                V[i] += np.array(h[1]) * (folga[i] - s)
    return V


def varrer(C, perfil, normal, sup, cor=(.5, .5, .5), fechada=False, tampas=True, nome=""):
    """Varre um perfil [(b, h), ...] (m; b para o lado, h pela normal) por uma linha C (n,3) com normal por
    ponto. Perfil fechado = tira com espessura. Devolve Malha."""
    C, normal = np.asarray(C, float), unit(np.asarray(normal, float))
    d = np.roll(C, -1, 0) - np.roll(C, 1, 0) if fechada else np.gradient(C, axis=0)
    t = unit(d)
    lado = unit(np.cross(normal, t))
    nn = unit(np.cross(t, lado))
    pf = np.asarray(perfil, float)
    if pf.ndim == 2:
        pf = np.tile(pf, (len(C), 1, 1))
    P = C[:, None] + lado[:, None] * pf[:, :, :1] + nn[:, None] * pf[:, :, 1:2]
    if fechada:
        P = np.concatenate([P, P[:1]])
    g = grade(P, sup, cor if np.ndim(cor) == 1 else (.5, .5, .5), fechada=True, nome=nome)
    if fechada:
        g = limpar(g)
    elif tampas:
        k, m = pf.shape[1], len(C)
        cs = []
        for i, inv in ((0, True), (m - 1, False)):
            ids = [i * k + j for j in range(k)]
            for a in range(1, k - 1):
                f = [ids[0], ids[a + 1], ids[a]] if inv else [ids[0], ids[a], ids[a + 1]]
                cs.append(f + [-1])
        T = Malha(g.V, np.array(cs), None, sup, g.cor)
        pl = pf[0]
        T.UV[:, :3] = np.array([[pl[x % k] for x in f[:3]] for f in cs]) + 0
        T.ilha[: len(cs) // 2], T.ilha[len(cs) // 2:] = 1, 2
        g = Malha(g.V, np.vstack([g.F, T.F]), np.concatenate([g.UV, T.UV]), np.r_[g.sup, T.sup], g.cor, None, np.r_[g.ilha, T.ilha], nome)
    # para fora = para longe da linha; o volume com sinal erra em tira fina e torcida
    Tt, _, _ = g.tris()
    A, B, D = (g.V[Tt[:, k]] for k in range(3))
    n, ce = np.cross(B - A, D - A), (A + B + D) / 3
    meio = P[:len(C)].mean(1)
    k = np.argmin(((ce[:, None] - meio[None]) ** 2).sum(-1), 1)
    if (volume(g) if fechada else np.einsum("ij,ij->i", n, ce - meio[k]).sum()) < 0:
        g.inverter()
    return g


def volume(m):
    T, _, _ = m.tris()
    a, b, c = (m.V[T[:, k]] for k in range(3))
    return float((a * np.cross(b, c)).sum() / 6)


# ==========================================================================
# Recorte por campo e contornos
# ==========================================================================
def recortar(m, campo):
    """Fica com campo > 0 (n valores), cortando o triângulo no meio da aresta: borda lisa, sem degrau."""
    T, of, oc = m.tris()
    f = np.asarray(campo, float).copy()
    f[abs(f) < 1e-7] = 1e-7
    V, cor = list(m.V), list(m.cor)
    W = None if m.W is None else list(m.W)
    novo, F, U, S, IL = {}, [], [], [], []

    def meio(a, b, ua, ub):
        k = (min(a, b), max(a, b))
        t = f[a] / (f[a] - f[b])
        if k not in novo:
            novo[k] = len(V)
            V.append(m.V[a] + (m.V[b] - m.V[a]) * t)
            cor.append(m.cor[a] + (m.cor[b] - m.cor[a]) * t)
            if W is not None:
                W.append(m.W[a] + (m.W[b] - m.W[a]) * t)
        return novo[k], ua + (ub - ua) * t
    inteiro = (f[np.maximum(m.F, 0)] > 0).all(1)            # quad inteiro continua quad
    for i in np.where(inteiro)[0]:
        F.append(m.F[i])
        U.append(m.UV[i])
        S.append(m.sup[i])
        IL.append(m.ilha[i])
    for t, o, c in zip(T, of, oc):
        if inteiro[o] or not (f[t] > 0).any():
            continue
        u = m.UV[o][c]
        p = []
        for k in range(3):
            a, b = t[k], t[(k + 1) % 3]
            if f[a] > 0:
                p.append((a, u[k]))
            if (f[a] > 0) != (f[b] > 0):
                p.append(meio(a, b, u[k], u[(k + 1) % 3]))
        F.append([x[0] for x in p] + [-1] * (4 - len(p)))
        U.append([x[1] for x in p] + [np.zeros(2)] * (4 - len(p)))
        S.append(m.sup[o])
        IL.append(m.ilha[o])
    r = Malha(np.array(V), np.array(F), np.array(U), np.array(S), np.array(cor), None if W is None else np.array(W), np.array(IL), m.nome)
    r.angulo, r.densidade = m.angulo, m.densidade
    return r.filtra(np.ones(len(r.F), bool))


def contornos(m):
    """Voltas de borda, como listas de índices na ordem do contorno (superfície à esquerda)."""
    q = m.F[:, 3] >= 0
    f3, f4 = m.F[~q], m.F[q]
    E = np.vstack([f3[:, [0, 1]], f3[:, [1, 2]], f3[:, [2, 0]], f4[:, [0, 1]], f4[:, [1, 2]], f4[:, [2, 3]], f4[:, [3, 0]]])
    par = {tuple(e) for e in E}
    prox = {a: b for a, b in par if (b, a) not in par}
    out = []
    while prox:
        a = next(iter(prox))
        c = [a]
        while c[-1] in prox:
            b = prox.pop(c[-1])
            if b == c[0]:
                break
            c.append(b)
        out.append(c)
    return sorted(out, key=len, reverse=True)


def reamostrar(C, passo=None, n=None, fechada=True, extra=None):
    """Linha C por comprimento de arco: n pontos ou passo em metros. `extra` (k arrays) vai junto."""
    C = np.asarray(C, float)
    Q = np.vstack([C, C[:1]]) if fechada else C
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    n = n or max(4, int(round(s[-1] / passo)) + (0 if fechada else 1))
    t = np.linspace(0, s[-1], n, endpoint=not fechada)
    f = lambda X: np.stack([np.interp(t, s, x) for x in X.T], 1)  # noqa: E731
    r = f(Q)
    if extra is None:
        return r
    return (r, *[f(np.vstack([e, e[:1]]) if fechada else e) for e in extra])


def desdobrar(m, chave=None, vertical=True):
    """UV em metros pelo Blender (costura onde `chave`, por face, muda). Cada ilha é girada até o +Z do corpo
    ficar para cima: o fio do pano segue a queda."""
    from .corpo import ilhas_uv
    ob = m.para_bpy("uv")
    me = ob.data
    chave = m.ilha if chave is None else np.asarray(chave)
    dono = {}
    for p in me.polygons:
        for e in p.edge_keys:
            dono.setdefault(e, []).append(chave[p.index])
    for e in me.edges:
        d = dono.get(tuple(sorted(e.vertices)), [])
        e.use_seam = len(set(d)) > 1
    me.uv_layers.new(name="u")
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=.01)
    bpy.ops.object.mode_set(mode="OBJECT")
    d = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers["u"].data.foreach_get("uv", d)
    d = d.reshape(-1, 2)
    for p in me.polygons:
        m.UV[p.index, : p.loop_total] = d[p.loop_start: p.loop_start + p.loop_total]
    bpy.data.objects.remove(ob, do_unlink=True)
    ilhas_uv(m)
    return escalar_uv(m, vertical)


def escalar_uv(m, vertical=True):
    """Cada ilha na escala do mundo; se `vertical`, gira para o Z do mundo apontar para +V."""
    T, of, oc = m.tris()
    e1, e2 = m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]]
    u = m.UV[of[:, None], oc]
    f1, f2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]
    A3 = np.linalg.norm(np.cross(e1, e2), axis=1)
    det = f1[:, 0] * f2[:, 1] - f1[:, 1] * f2[:, 0]
    for k in np.unique(m.ilha):
        s = m.ilha[of] == k
        a2 = abs(det[s]).sum()
        if a2 < 1e-14:
            continue
        esc = np.sqrt(A3[s].sum() / a2)
        R = np.eye(2)
        if vertical:
            # gradiente do Z em UV: resolve z = g . uv em cada triângulo
            dt = np.where(abs(det[s]) < 1e-14, np.nan, det[s])
            z1, z2 = e1[s][:, 2], e2[s][:, 2]
            g = np.c_[(z1 * f2[s][:, 1] - z2 * f1[s][:, 1]) / dt, (z2 * f1[s][:, 0] - z1 * f2[s][:, 0]) / dt]
            g = np.nansum(g * A3[s][:, None], 0)
            if np.linalg.norm(g) > 1e-9:
                g = g / np.linalg.norm(g)
                R = np.array([[g[1], -g[0]], [g[0], g[1]]])
        i = m.ilha == k
        m.UV[i] = m.UV[i] @ R.T * esc
    return m


def vizinhas(m):
    """Pares de faces que dividem aresta."""
    vis, out = {}, []
    for f, F in enumerate(m.F):
        k = [i for i in F if i >= 0]
        for a, b in zip(k, k[1:] + k[:1]):
            e = (a, b) if a < b else (b, a)
            if e in vis:
                out.append((vis[e], f))
            else:
                vis[e] = f
    return np.array(out)


def maioria(m, chave, voltas=4):
    """Limpa uma escolha por face (0/1): cada face vai com a maioria das vizinhas."""
    E = vizinhas(m)
    k = np.asarray(chave, float)
    for _ in range(voltas):
        s = k * 1.01
        np.add.at(s, E[:, 0], k[E[:, 1]])
        np.add.at(s, E[:, 1], k[E[:, 0]])
        n = np.full(len(k), 1.01)
        np.add.at(n, E.ravel(), 1)
        k = (s / n > .5).astype(float)
    return k.astype(int)


def tampar(m, menor=9e9, maior=0., cor=None, pular=None):
    """Fecha contornos com perímetro entre `maior` e `menor` com um leque."""
    for c in contornos(m):
        P = m.V[c]
        L = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1).sum()
        if not maior <= L <= menor or (pular and pular(P)):
            continue
        n = len(m.V)
        m.V = np.vstack([m.V, P.mean(0)])
        m.cor = np.vstack([m.cor, m.cor[c].mean(0) if cor is None else cor])
        if m.W is not None:
            m.W = np.vstack([m.W, m.W[c].mean(0)])
        if m.Nc is not None:
            m.Nc = np.vstack([m.Nc, np.zeros(3)])
        F = np.array([[b, a, n, -1] for a, b in zip(c, c[1:] + c[:1])])
        U = np.zeros((len(F), 4, 2))
        U[:, :3] = m.V[F[:, :3]][:, :, [0, 2]]
        m.F, m.UV = np.vstack([m.F, F]), np.concatenate([m.UV, U])
        m.sup, m.ilha = np.r_[m.sup, np.full(len(F), m.sup[0])], np.r_[m.ilha, np.full(len(F), (m.ilha.max() + 1) if len(m.ilha) else 0)]
    return m
