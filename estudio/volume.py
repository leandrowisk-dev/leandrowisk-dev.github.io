"""Peça rígida por campo de distância (SDF): numpy -> marching cubes -> malha do Blender.

Método das placas da referência: a peça é DESENHADA num campo (chapa com espessura,
beirada virada, moldura, cristas, lascas, furos) e não montada com primitivas.

Fluxo:
  1. Carta: superfície medida na peça de baixo (pano, pele) no momento do build, com
     coordenadas (i, j) da grade e altura h (mm) ao longo da normal. A peça é escrita
     "aberta" (volume i × j × h, reto e barato) e dobrada sobre a superfície no fim.
     Os campos 2D (distância a um contorno, a uma crista) saem em mm reais, medidos
     em 3D sobre a superfície, então a moldura tem a mesma largura em toda a volta.
     Peça solta (sem superfície embaixo): Caixa, volume reto em mm.
  2. Campo f (mm, negativo dentro) com smin/smax, lamina(), bastao(), ruido()...
  3. malhar(): alisa o campo, marching cubes, dobra na carta, mede quina e cavidade.
  4. reduzir(): Decimate, devolve os vértices à superfície densa, tira a normal da
     superfície densa (quina viva fica viva) e grava os atributos de vértice
     "quina" (0–1, onde gasta), "cavidade" (0–1) e, com ao_raios(), "ao" (1 = aberto).

Unidades: mm dentro do campo e da carta; metros só na malha do Blender.
Depende de numpy, scipy e scikit-image (estudio/setup.sh).
"""
from __future__ import annotations

import math

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

# ==========================================================================
# Operadores (arrays em mm; negativo = dentro)
# ==========================================================================


def smin(a, b, k):
    """União com solda: incha no máximo k/4 na emenda (k em mm, 5–9% do tamanho)."""
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    """Interseção (ou corte: smax(f, -g)) com quina boleada de raio ~k/2."""
    return -smin(-a, -b, k)


def liso(a, b, x):
    """smoothstep; aceita a > b."""
    t = np.clip((np.asarray(x, dtype=np.float32) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def gauss(x, s):
    return np.exp(-(np.asarray(x) / s) ** 2)


def lamina(h, baixo, cima):
    """Chapa entre as alturas `baixo` e `cima` (arrays 2D ou números)."""
    return np.maximum(baixo - h, h - cima)


def caixa2(x, y, mx, my, r=1.0):
    """Retângulo de quina redonda em 2D (meias medidas mx, my), distância exata."""
    qx, qy = np.abs(x) - mx + r, np.abs(y) - my + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def elipsoide(x, y, z, rx, ry, rz):
    k0 = np.sqrt((x / rx) ** 2 + (y / ry) ** 2 + (z / rz) ** 2)
    k1 = np.sqrt((x / rx ** 2) ** 2 + (y / ry ** 2) ** 2 + (z / rz ** 2) ** 2)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def ruido(forma, escala, semente=0, oitavas=1):
    """Ruído liso de média 0 e desvio ~1 numa grade: `escala` em células (número ou por eixo)."""
    rg = np.random.default_rng(semente)
    esc = np.broadcast_to(np.asarray(escala, dtype=float), (len(forma),))
    out, amp = np.zeros(forma, np.float32), 1.0
    for o in range(oitavas):
        r = ndi.gaussian_filter(rg.standard_normal(forma).astype(np.float32), esc / 2 ** o / 2.2, mode="nearest")
        out += amp * r / (r.std() + 1e-9)
        amp *= 0.5
    return out / out.std()


def poligono_dentro(px, py, pol):
    """Pontos (arrays) dentro do polígono (n, 2)."""
    px, py = np.asarray(px), np.asarray(py)
    dentro = np.zeros(px.shape, bool)
    x0, y0 = pol[-1]
    for x1, y1 in pol:
        cruza = ((y0 > py) != (y1 > py))
        with np.errstate(divide="ignore", invalid="ignore"):
            xi = (x1 - x0) * (py - y0) / (y1 - y0 if y1 != y0 else 1e-9) + x0
        dentro ^= cruza & (px < xi)
        x0, y0 = x1, y1
    return dentro


def curva(pts, passo=0.7, fechada=False, macia=True):
    """Polilinha densa (passo em unidades dos pontos); `macia` = Catmull-Rom pelos pontos."""
    p = np.asarray(pts, dtype=float)
    n = len(p)
    if fechada:
        q = np.vstack([p[-1], p, p[0], p[1]])
        ns = n
    else:
        q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
        ns = n - 1
    out = []
    for i in range(ns):
        a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
        m = max(2, int(np.linalg.norm(c - b) / passo))
        t = np.linspace(0, 1, m, endpoint=False)[:, None]
        if macia:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
        else:
            out.append(b + (c - b) * t)
    if not fechada:
        out.append(p[-1:])
    return np.vstack(out)


# ==========================================================================
# Carta (superfície medida) e Caixa (volume reto)
# ==========================================================================

class Carta:
    """Superfície S[i, j] (metros) com normal N[i, j] para fora e altura h (mm).

    a[i, j], b[i, j]: coordenadas em mm em que o desenho é escrito (largura e
    comprimento, medidas sobre a superfície)."""

    def __init__(self, S, a=None, b=None, fora=None, alisar_normal=2.0):
        self.S = np.asarray(S, dtype=np.float64)
        ti = np.gradient(self.S, axis=0)
        tj = np.gradient(self.S, axis=1)
        N = np.cross(ti, tj)
        N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
        if fora is not None and (N * (self.S - np.asarray(fora))).sum(2).mean() < 0:
            N = -N
        if alisar_normal:
            N = ndi.gaussian_filter(N, (alisar_normal, alisar_normal, 0), mode="nearest")
            N /= np.linalg.norm(N, axis=2, keepdims=True)
        self.N = N
        ni, nj = self.S.shape[:2]
        di = np.linalg.norm(np.diff(self.S, axis=0), axis=2) * 1000
        dj = np.linalg.norm(np.diff(self.S, axis=1), axis=2) * 1000
        self.a = a if a is not None else np.concatenate([np.zeros((1, nj)), np.cumsum(di, 0)])
        self.b = b if b is not None else np.concatenate([np.zeros((ni, 1)), np.cumsum(dj, 1)], 1)
        self.passo = (float(np.median(di)), float(np.median(dj)))
        self._kd = None

    def ij(self, a, b):
        """Índices (i, j) fracionários dos pontos do desenho (a, b em mm)."""
        if self._kd is None:
            self._kd = cKDTree(np.stack([self.a.ravel(), self.b.ravel()], 1))
        q = np.stack([np.atleast_1d(a), np.atleast_1d(b)], 1).astype(float)
        _, k = self._kd.query(q)
        i, j = np.unravel_index(k, self.a.shape)
        i, j = i.astype(float), j.astype(float)
        for _ in range(3):          # Newton na grade
            ga = np.stack([self._am(np.gradient(self.a, axis=0), i, j), self._am(np.gradient(self.a, axis=1), i, j)], 1)
            gb = np.stack([self._am(np.gradient(self.b, axis=0), i, j), self._am(np.gradient(self.b, axis=1), i, j)], 1)
            ra, rb = q[:, 0] - self._am(self.a, i, j), q[:, 1] - self._am(self.b, i, j)
            det = ga[:, 0] * gb[:, 1] - ga[:, 1] * gb[:, 0]
            det = np.where(np.abs(det) < 1e-6, 1e-6, det)
            i = np.clip(i + np.clip((ra * gb[:, 1] - rb * ga[:, 1]) / det, -2, 2), 0, self.a.shape[0] - 1)
            j = np.clip(j + np.clip((rb * ga[:, 0] - ra * gb[:, 0]) / det, -2, 2), 0, self.a.shape[1] - 1)
        return i, j

    @staticmethod
    def _am(M, i, j, ordem=1):
        return ndi.map_coordinates(M, [i, j], order=ordem, mode="nearest")

    def mundo(self, i, j, h):
        """(i, j, h mm) -> metros."""
        p = np.stack([self._am(self.S[..., k], i, j, 3) for k in range(3)], 1)
        n = np.stack([self._am(self.N[..., k], i, j) for k in range(3)], 1)
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        return p + n * np.asarray(h)[:, None] / 1000

    def normal(self, i, j):
        n = np.stack([self._am(self.N[..., k], np.atleast_1d(i), np.atleast_1d(j)) for k in range(3)], 1)
        return n / np.linalg.norm(n, axis=1, keepdims=True)

    def recorte(self, a0, a1, b0, b1, passo=0.7):
        """Carta menor e mais fina, com a e b regulares (fivela, argola, janela)."""
        A, B = np.meshgrid(np.arange(a0, a1 + passo, passo), np.arange(b0, b1 + passo, passo), indexing="ij")
        i, j = self.ij(A.ravel(), B.ravel())
        S = np.stack([self._am(self.S[..., k], i, j, 3) for k in range(3)], 1).reshape(A.shape + (3,))
        c = Carta(S, A, B)
        n = np.stack([self._am(self.N[..., k], i, j) for k in range(3)], 1).reshape(S.shape)
        c.N = n / np.linalg.norm(n, axis=2, keepdims=True)
        return c

    def dist(self, pts_ab, com_t=False):
        """Distância (mm, medida em 3D sobre a superfície) de cada célula à polilinha
        densa (m, 2) escrita em (a, b). com_t: também a fração 0..1 ao longo dela."""
        i, j = self.ij(pts_ab[:, 0], pts_ab[:, 1])
        P = np.stack([self._am(self.S[..., k], i, j) for k in range(3)], 1) * 1000
        d, k = cKDTree(P).query(self.S.reshape(-1, 3) * 1000)
        d = d.reshape(self.a.shape).astype(np.float32)
        return (d, (k / max(1, len(P) - 1)).reshape(self.a.shape).astype(np.float32)) if com_t else d

    def contorno(self, pol_ab):
        """Distância com sinal ao contorno fechado (negativa dentro)."""
        d = self.dist(np.vstack([pol_ab, pol_ab[:1]]))
        return np.where(poligono_dentro(self.a, self.b, pol_ab), -d, d)

    def eixos(self, h0, h1, passo_h=0.8):
        """Volume da carta: (H com forma (1,1,nh), eixo h em mm)."""
        hs = np.arange(h0, h1 + passo_h, passo_h, dtype=np.float32)
        return hs[None, None, :], hs


class Caixa:
    """Volume reto em mm; .mundo leva a metros. Para peça solta (fivela, argola)."""

    def __init__(self, mn, mx, vox=0.7):
        self.ax = [np.arange(a, b + vox, vox, dtype=np.float32) for a, b in zip(mn, mx)]
        self.vox = vox
        self.X, self.Y, self.Z = np.meshgrid(*self.ax, indexing="ij")

    def dist_curva(self, pts):
        """Distância à polilinha densa (m, 3): tubos, aros, arames."""
        d, _ = cKDTree(np.asarray(pts)).query(np.stack([self.X.ravel(), self.Y.ravel(), self.Z.ravel()], 1))
        return d.reshape(self.X.shape).astype(np.float32)


# ==========================================================================
# Campo -> malha densa -> malha final
# ==========================================================================

class Densa:
    """Malha densa saída do campo: V (m), F, quina, cavidade, coord (i, j, h) ou mm."""

    def __init__(self, V, F, quina, cav, coord):
        self.V, self.F, self.quina, self.cav, self.coord = V, F, quina, cav, coord

    def manter(self, mascara_faces):
        F = self.F[mascara_faces]
        us, inv = np.unique(F, return_inverse=True)
        return Densa(self.V[us], inv.reshape(-1, 3), self.quina[us], self.cav[us], self.coord[us])


def malhar(f, espaco, hs=None, alisa=0.6, escala_quina=2.2):
    """Marching cubes do campo f. espaco = Carta (com hs = eixo de alturas) ou Caixa.
    `alisa` em células; `escala_quina` em mm (raio em que a curvatura é medida)."""
    from skimage.measure import marching_cubes
    f = np.asarray(f, dtype=np.float32)
    carta = isinstance(espaco, Carta)
    passos = (espaco.passo[0], espaco.passo[1], float(hs[1] - hs[0])) if carta else (espaco.vox,) * 3
    f = np.clip(f, -8, 8)
    if alisa:
        f = ndi.gaussian_filter(f, alisa, mode="nearest")
    curv = (ndi.gaussian_filter(f, [escala_quina / p for p in passos], mode="nearest") - f) / escala_quina
    for eixo in range(3):               # borda da grade = fora: a malha sai fechada
        s = [slice(None)] * 3
        for lado in (0, -1):
            s[eixo] = lado
            f[tuple(s)] = np.maximum(f[tuple(s)], 0.5)
    v, F, _, _ = marching_cubes(f, 0.0)
    k = ndi.map_coordinates(curv, v.T, order=1, mode="nearest")
    if carta:
        h = np.interp(v[:, 2], np.arange(len(hs)), hs)
        V, coord = espaco.mundo(v[:, 0], v[:, 1], h), np.stack([v[:, 0], v[:, 1], h], 1)
    else:
        coord = np.stack([np.interp(v[:, q], np.arange(len(a)), a) for q, a in enumerate(espaco.ax)], 1)
        V = coord / 1000
    # sentido: normal para fora (f cresce para fora)
    q = F[:: max(1, len(F) // 400)]
    c, nf = v[q].mean(1), np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 2]] - v[q[:, 0]])
    gr = np.stack([ndi.sobel(f, axis=e)[tuple(np.round(c).astype(int).T)] for e in range(3)], 1) if len(f.ravel()) < 3e7 else None
    vira = gr is not None and (nf * gr).sum() < 0
    if carta:                           # e a carta pode ser canhota
        det = np.einsum("ijk,ijk->ij", np.cross(np.gradient(espaco.S, axis=0), np.gradient(espaco.S, axis=1)), espaco.N).mean()
        vira ^= det < 0
    if vira:
        F = F[:, ::-1]
    return Densa(V, F.copy(), np.clip(k * 5.0 - 0.15, 0, 1), np.clip(-k * 5.0 - 0.1, 0, 1), coord)


def _mesh(nome, V, F):
    me = bpy.data.meshes.new(nome)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", np.asarray(V, dtype=np.float32).ravel())
    me.loops.add(len(F) * 3)
    me.loops.foreach_set("vertex_index", np.asarray(F, dtype=np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, 3 * len(F), 3, dtype=np.int32))
    me.update(calc_edges=True)
    return me


def _normais(V, F, voltas=2):
    """Normal por vértice pela área, alisada `voltas` vezes pelos vizinhos de face."""
    nf = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    n = np.zeros_like(V)
    for k in range(3):
        np.add.at(n, F[:, k], nf)
    for _ in range(voltas):
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        m = n[F].sum(1)
        n = n * 0.5
        for k in range(3):
            np.add.at(n, F[:, k], m * 0.15)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def atributo(ob, nome, valores):
    at = ob.data.attributes.get(nome) or ob.data.attributes.new(nome, "FLOAT", "POINT")
    at.data.foreach_set("value", np.asarray(valores, dtype=np.float32))


def ler(ob, nome):
    v = np.zeros(len(ob.data.vertices), np.float32)
    at = ob.data.attributes.get(nome)
    if at is not None:
        at.data.foreach_get("value", v)
    return v


def reduzir(nome, densa, tris, mat, angulo_vivo=42, projeta=2, carta=None):
    """Decimate até `tris`, vértices de volta à superfície densa, normal da densa.
    Normal: a do vértice denso; no canto de face que faz mais de `angulo_vivo` com ela,
    a da superfície densa um pouco para dentro da face (quina viva, sem mancha)."""
    me = _mesh(nome, densa.V, densa.F)
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    if len(densa.F) > tris:
        mod = ob.modifiers.new("dec", "DECIMATE")
        mod.ratio = tris / len(densa.F)
        mod.use_collapse_triangulate = True
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-4)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(float)
    t = BVHTree.FromPolygons([tuple(v) for v in densa.V], [tuple(int(i) for i in f) for f in densa.F])
    nd = _normais(densa.V, densa.F)
    kd = cKDTree(densa.V)
    borda = set()
    for e in _bordas(me):
        borda.update(e)
    for _ in range(projeta):
        for i in range(len(co)):
            if i in borda:
                continue
            p = t.find_nearest(Vector(co[i]))[0]
            if p is not None:
                co[i] += (np.array(p) - co[i]) * 0.8
    me.vertices.foreach_set("co", co.astype(np.float32).ravel())
    me.update()

    def nd_em(P):
        d, k = kd.query(P, k=4)
        w = 1 / (d + 1e-6)
        n = (nd[k] * w[..., None]).sum(1)
        return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
    F = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", F)
    F = F.reshape(-1, 3)
    nv = nd_em(co)
    fn = np.cross(co[F[:, 1]] - co[F[:, 0]], co[F[:, 2]] - co[F[:, 0]])
    fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
    cen = co[F].mean(1)
    ln = nv[F]                                                   # (nf, 3, 3)
    dentro = nd_em((co[F] * 0.6 + cen[:, None] * 0.4).reshape(-1, 3)).reshape(-1, 3, 3)
    lim = math.cos(math.radians(angulo_vivo))
    vivo = (ln * fn[:, None]).sum(2) < lim
    ln = np.where(vivo[..., None], np.where(((dentro * fn[:, None]).sum(2) < lim)[..., None],
                                            np.repeat(fn[:, None], 3, 1), dentro), ln)
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    me.normals_split_custom_set([tuple(n) for n in ln.reshape(-1, 3)])
    me.materials.append(mat)
    # quina e cavidade: média dos vértices densos que caem em cada vértice final
    _, dono = cKDTree(co).query(densa.V)
    cont = np.maximum(np.bincount(dono, minlength=len(co)), 1)
    for nome_a, x in (("quina", densa.quina), ("cavidade", densa.cav)):
        m1 = np.bincount(dono, x, minlength=len(co)) / cont
        m2 = np.sqrt(np.bincount(dono, x ** 2, minlength=len(co)) / cont)
        atributo(ob, nome_a, np.clip(0.4 * m1 + 0.6 * m2, 0, 1))
    if carta is not None:
        q = densa.coord[kd.query(co)[1]]
        marcar_carta(ob, carta._am(carta.a, q[:, 0], q[:, 1]), carta._am(carta.b, q[:, 0], q[:, 1]))
    return ob


def _bordas(me):
    cont = {}
    for p in me.polygons:
        for k in p.edge_keys:
            cont[k] = cont.get(k, 0) + 1
    return [k for k, n in cont.items() if n == 1]


def tira(nome, carta, a, perfil, mat, meia=None, tampas=True, fechada=False, base=True):
    """Correia/faixa em grade: `a` = posições ao longo; perfil = [(b, h, quina)] da
    seção (fechada). `meia(a)` escala b; base=False tira a face que encosta embaixo
    (entre o último e o primeiro ponto do perfil)."""
    n, k = len(a), len(perfil)
    A = np.repeat(np.asarray(a, float), k)
    B = np.tile([q[0] for q in perfil], n) * (np.repeat([meia(x) for x in a], k) if meia else 1.0)
    HH = np.tile([q[1] for q in perfil], n).astype(float)
    i, j = carta.ij(A, B)
    P = carta.mundo(i, j, HH)
    F = []
    for x in range(n if fechada else n - 1):
        y = (x + 1) % n
        for q in range(k if base else k - 1):
            w = (q + 1) % k
            F += [(x * k + q, x * k + w, y * k + w), (x * k + q, y * k + w, y * k + q)]
    if tampas and not fechada:
        for q in range(1, k - 1):
            F += [(0, q + 1, q), ((n - 1) * k, (n - 1) * k + q, (n - 1) * k + q + 1)]
    F = np.array(F)
    c, nf = P[F].mean(1), np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    cen = P.reshape(n, k, 3).mean(1)
    dono = np.minimum(F[:, 0] // k, n - 1)
    if (nf * (c - cen[dono])).sum() < 0:
        F = F[:, ::-1]
    ob = objeto(nome, [(P, F)], mat)
    atributo(ob, "quina", np.tile([q[2] for q in perfil], n))
    marcar_carta(ob, A, B)
    return ob


def marcar_carta(ob, a, b):
    """Atributos carta_a, carta_b: posição no desenho em mm (furo, sulco e pesponto na textura)."""
    atributo(ob, "carta_a", a)
    atributo(ob, "carta_b", b)


# ==========================================================================
# Peças pequenas feitas direto em malha (nítidas com poucos triângulos)
# ==========================================================================

def rebite(p, n, raio=3.5, alto=2.5, lados=8):
    """Cúpula (p, n em metros; raio e alto em mm): (V, F) com 3·lados triângulos."""
    n = Vector(n).normalized()
    x = n.orthogonal().normalized()
    y = n.cross(x)
    V, F = [], []
    for r, h in ((1.0, -0.2), (0.78, 0.66)):
        for k in range(lados):
            a = 2 * math.pi * (k + (0.5 if r < 1 else 0)) / lados
            V.append(np.array(Vector(p) + (x * math.cos(a) + y * math.sin(a)) * (r * raio / 1000) + n * (h * alto / 1000)))
    V.append(np.array(Vector(p) + n * (alto / 1000)))
    for k in range(lados):
        a, b = k, (k + 1) % lados
        F += [(a, b, a + lados), (b, b + lados, a + lados), (a + lados, b + lados, 2 * lados)]
    return np.array(V), np.array(F)


def tubo(pts, raio, lados=8, fechado=False, ref=(0, 0, 1)):
    """Arame: círculo de `raio` mm varrido por pontos em metros (transporte paralelo)."""
    p = np.asarray(pts, dtype=float)
    n = len(p)
    r = np.broadcast_to(np.asarray(raio, dtype=float), (n,)) / 1000
    t = (np.roll(p, -1, 0) - np.roll(p, 1, 0)) if fechado else np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    u = np.cross(ref, t[0])
    u = u if np.linalg.norm(u) > 1e-3 else np.cross((1, 0, 0), t[0])
    V, F = [], []
    for i in range(n):
        u = u - (u @ t[i]) * t[i]
        u /= np.linalg.norm(u)
        w = np.cross(t[i], u)
        for k in range(lados):
            a = 2 * math.pi * k / lados
            V.append(p[i] + r[i] * (u * math.cos(a) + w * math.sin(a)))
    for i in range(n if fechado else n - 1):
        for k in range(lados):
            a, b = i * lados + k, i * lados + (k + 1) % lados
            c, d = (a + lados) % (n * lados), (b + lados) % (n * lados)
            F += [(a, b, c), (b, d, c)]
    if not fechado:
        for base, s in ((0, -1), ((n - 1) * lados, 1)):
            for k in range(1, lados - 1):
                F.append((base, base + k, base + k + 1) if s > 0 else (base, base + k + 1, base + k))
    return np.array(V), np.array(F)


def objeto(nome, partes, mat, quina=0.35, cavidade=0.0):
    """Junta [(V, F), ...] num objeto liso com os atributos."""
    V, F, b = [], [], 0
    for v, f in partes:
        V.append(v)
        F.append(np.asarray(f) + b)
        b += len(v)
    ob = bpy.data.objects.new(nome, _mesh(nome, np.vstack(V), np.vstack(F)))
    bpy.context.scene.collection.objects.link(ob)
    ob.data.polygons.foreach_set("use_smooth", np.ones(len(ob.data.polygons), bool))
    ob.data.materials.append(mat)
    atributo(ob, "quina", np.full(len(ob.data.vertices), quina))
    atributo(ob, "cavidade", np.full(len(ob.data.vertices), cavidade))
    return ob


def ao_raios(obs, oclusores=(), alcance=0.05, n=40, so_perto=None):
    """Atributo "ao" (1 = aberto) por raios na meia esfera contra as próprias peças e
    `oclusores` (BVHTree já montadas ou objetos), na posição em que estão agora."""
    arvs = [o if isinstance(o, BVHTree) else arvore(o) for o in oclusores]
    V, F, b = [], [], 0
    for o in obs:
        V += [tuple(o.matrix_world @ v.co) for v in o.data.vertices]
        F += [tuple(i + b for i in p.vertices) for p in o.data.polygons]
        b = len(V)
    arvs.append(BVHTree.FromPolygons(V, F))
    k = np.arange(n) + 0.5
    z = np.sqrt(1 - k / n)                               # densidade cosseno
    a = math.pi * (3 - math.sqrt(5)) * k
    r = np.sqrt(1 - z * z)
    D = np.stack([r * np.cos(a), r * np.sin(a), z], 1)
    for o in obs:
        nv = np.zeros((len(o.data.vertices), 3))
        for lp, cn in zip(o.data.loops, o.data.corner_normals):
            nv[lp.vertex_index] += cn.vector
        out = np.ones(len(nv))
        for i, v in enumerate(o.data.vertices):
            nn = Vector(nv[i])
            if nn.length < 1e-6:
                continue
            nn.normalize()
            x = nn.orthogonal().normalized()
            y = nn.cross(x)
            p = o.matrix_world @ v.co + nn * 0.0008
            oc = 0.0
            for d in D:
                dd = x * d[0] + y * d[1] + nn * d[2]
                perto = min((h[3] for h in (t.ray_cast(p, dd, alcance) for t in arvs) if h[0] is not None), default=None)
                if perto is not None:
                    oc += 1 - (perto / alcance) ** 0.7 * 0.6
            out[i] = 1 - oc / n
        atributo(o, "ao", np.clip(out, 0, 1))


# ==========================================================================
# Medida na superfície real
# ==========================================================================

def malha_avaliada(ob, filtro_face=None):
    """(V em metros no mundo, faces) do objeto como está posado agora."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    me.transform(ev.matrix_world)
    V = [tuple(v.co) for v in me.vertices]
    F = [tuple(p.vertices) for p in me.polygons if filtro_face is None or filtro_face(me, p)]
    ev.to_mesh_clear()
    return V, F


def arvore(*obs, filtro_face=None):
    V, F = [], []
    for o in obs:
        v, f = malha_avaliada(o, filtro_face)
        F += [tuple(i + len(V) for i in q) for q in f]
        V += v
    return BVHTree.FromPolygons(V, F) if F else None


def raio_max(t, o, d, alcance=0.3, folha=0.009):
    """Do lado de dentro para fora: distância até a face de FORA da primeira folha de
    pano (passa pela espessura: batidas a menos de `folha` uma da outra)."""
    o, d = Vector(o), Vector(d)
    total = None
    p, corrido = o.copy(), 0.0
    for _ in range(6):
        h = t.ray_cast(p, d, alcance - corrido)
        if h[0] is None or (total is not None and h[3] > folha):
            break
        corrido += h[3] + 1e-4
        total = corrido
        p = h[0] + d * 1e-4
    return total


def molde(R, subir=6, alisa=2.0, circular=False):
    """Alisa um mapa de raios (NaN = sem medida) sem nunca descer abaixo do medido:
    a peça não entra no que está embaixo (receita da placa da referência)."""
    R = np.array(R, dtype=float)
    ruim = ~np.isfinite(R)
    if ruim.any():
        k = ndi.distance_transform_edt(ruim, return_distances=False, return_indices=True)
        R = R[tuple(k)]
    modo = ("wrap" if circular else "nearest", "nearest")
    R0 = np.where(ruim, -1, R)
    R = ndi.gaussian_filter(R, alisa, mode=modo)
    for _ in range(subir):
        R = np.maximum(R, R0)
        R = np.maximum(R, ndi.gaussian_filter(R, alisa * 0.6, mode=modo))
    return ndi.gaussian_filter(np.maximum(R, R0), 0.8, mode=modo)


def vestir_na_pose(ob, fonte, arm, trocar=None, ancora=None):
    """Peça modelada na POSE atual sobre `fonte` (pano já com pesos): copia os pesos do
    ponto do pano onde ela assenta, com `trocar` = {osso: osso que recebe o peso dele}, e
    leva ao descanso pela inversa do skinning. ancora(co) -> (osso, 0..1): prende a ponta."""
    import humano as H
    Vp, Fp = malha_avaliada(fonte)
    t = BVHTree.FromPolygons(Vp, Fp)
    nomes = {g.index: g.name for g in fonte.vertex_groups}
    ossos = {b.name for b in arm.data.bones}
    M = {}
    pesos = []
    for v in ob.data.vertices:
        co = ob.matrix_world @ v.co
        loc, _, fi, _ = t.find_nearest(co)
        w = {}
        for i in Fp[fi]:
            k = 1 / ((Vector(Vp[i]) - loc).length + 1e-4)
            for e in fonte.data.vertices[i].groups:
                n = nomes[e.group]
                if n in ossos:
                    n = (trocar or {}).get(n, n)
                    w[n] = w.get(n, 0) + k * e.weight
        s = sum(w.values()) or 1.0
        w = {n: x / s for n, x in w.items()}
        if ancora:
            for n, x in ancora(co):
                w = {q: y * (1 - x) for q, y in w.items()}
                w[n] = w.get(n, 0) + x
        w = dict(sorted(w.items(), key=lambda q: -q[1])[:4])
        s = sum(w.values())
        pesos.append({n: x / s for n, x in w.items() if x / s > 1e-3})
    ns = [None] * len(ob.data.loops)
    inv = []
    for v, w in zip(ob.data.vertices, pesos):
        mt = Matrix(((0,) * 4,) * 4)
        for n, x in w.items():
            if n not in M:
                M[n] = arm.pose.bones[n].matrix @ arm.data.bones[n].matrix_local.inverted()
            mt = mt + M[n] * x
        mt[3][3] = 1.0
        inv.append(mt.inverted())
    for i, (lp, cn) in enumerate(zip(ob.data.loops, ob.data.corner_normals)):
        ns[i] = tuple((inv[lp.vertex_index].to_3x3() @ cn.vector).normalized())
    for v, mi in zip(ob.data.vertices, inv):
        v.co = mi @ (ob.matrix_world @ v.co)
    ob.matrix_world = Matrix.Identity(4)
    ob.data.normals_split_custom_set(ns)
    for g in list(ob.vertex_groups):
        ob.vertex_groups.remove(g)
    for i, w in enumerate(pesos):
        for n, x in w.items():
            (ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add([i], x, "REPLACE")
    H._skin(ob, arm)
    return ob
