"""Deforma as partes, tira os triângulos que nunca se veem e cria objetos no Blender."""
import numpy as np

import poses
from parte import cantos

def deforma(p, mats):
    """Vértices da parte na pose (mistura linear, como na engine)."""
    V = np.zeros_like(p.V)
    for o, w in p.W.items():
        M = mats[o]
        V += w[:, None] * (p.V @ M[:3, :3].T + M[:3, 3])
    return V


def voltas(P, T):
    """Quantas voltas a malha de triângulos T (n x 3 x 3) dá a cada ponto: ~1 por dentro, ~0 por fora, mesmo com a malha aberta."""
    out = np.zeros(len(P))
    for i in range(0, len(P), 64):
        A = T[None] - P[i:i + 64][:, None, None]
        l = np.linalg.norm(A, axis=-1)
        a, b, c = A[:, :, 0], A[:, :, 1], A[:, :, 2]
        n = (a * np.cross(b, c)).sum(-1)
        d = l.prod(-1) + (a * b).sum(-1) * l[:, :, 2] + (b * c).sum(-1) * l[:, :, 0] + (c * a).sum(-1) * l[:, :, 1]
        out[i:i + 64] = (2 * np.arctan2(n, d)).sum(1) / (4 * np.pi)
    return out


def distancia_com_sinal(b, P, perto=.10, T=None):
    """Distância (m) de cada ponto à roupa `b` (BVH de malhas abertas). Negativa por dentro; a beira de uma peça aberta não engana."""
    from mathutils import Vector
    out = np.full(len(P), perto)
    for i, p in enumerate(np.asarray(P).tolist()):
        c, n, _, d = b.find_nearest(p, perto)
        if c is not None:
            out[i] = -d if d < .09 and (Vector(p) - c) @ n < 0 else d
    q = np.flatnonzero(out < 0)
    if T is not None and len(q):
        fora = voltas(np.asarray(P)[q], T) < .5
        out[q[fora]] *= -1
    return out


def deforma_n(p, mats):
    """Normais dos cantos na pose."""
    N = p.N if getattr(p, "N", None) is not None else cantos(p.V, p.F, p.quina)
    R = np.zeros_like(N)
    for o, w in p.W.items():
        R += w[p.F][..., None] * (N @ mats[o][:3, :3].T)
    return R / (np.linalg.norm(R, axis=-1, keepdims=True) + 1e-12)


PARTILHA = ("bracos", "pernas", "pes")                                # os dois lados com a mesma pintura


def limpa_escondidos(partes, esq, encaixe, nomes_poses, raios=48, alcance=.9):
    """Apaga as faces que, em nenhuma das poses, se veem de fora do encaixe. Só o próprio encaixe tapa: as peças trocam."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    ps = [p for p in partes if p.encaixe == encaixe]
    F = np.vstack([p.F + k for p, k in zip(ps, np.r_[0, np.cumsum([len(p.V) for p in ps])])])
    rg = np.random.default_rng(1)
    d = rg.normal(size=(raios, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    ve = np.zeros(len(F), bool)
    for nome in nomes_poses:
        esq.zera()
        poses.POSES[nome](esq)
        mats = esq.matrizes()
        V = np.vstack([deforma(p, mats) for p in ps])
        b = BVHTree.FromPolygons(V.tolist(), F.tolist())
        n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        for i in np.flatnonzero(~ve):
            for w in ((1 / 3, 1 / 3, 1 / 3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8)):
                c = V[F[i]].T @ np.array(w)
                for e in d:
                    s = 1.0 if e @ n[i] > 0 else -1.0                   # as duas faces contam: o material é de dupla face
                    if abs(e @ n[i]) < .08:
                        continue
                    if b.ray_cast(Vector(c + n[i] * s * .0008), Vector(e), alcance)[0] is None:
                        ve[i] = True
                        break
                if ve[i]:
                    break
    if encaixe in PARTILHA:                                           # os dois lados ficam iguais: partilham o UV
        ini = dict(zip([p.nome for p in ps], np.r_[0, np.cumsum([len(p.F) for p in ps])][:-1]))
        for p in ps:
            if p.nome.endswith("_E"):
                a, b, n = ini[p.nome], ini[p.nome[:-1] + "D"], len(p.F)
                ve[a:a + n] = ve[b:b + n] = ve[a:a + n] | ve[b:b + n]
    k = 0
    for p in ps:
        m = ve[k:k + len(p.F)]
        k += len(p.F)
        f = p.F[m]
        us, inv = np.unique(f, return_inverse=True)
        p.V, p.F = p.V[us], inv.reshape(-1, 3)
        p.T = None if p.T is None else p.T[m]
        p.W = {o: w[us] for o, w in p.W.items()}
        p.N = p.N[m] if p.N is not None else None
    esq.zera()
    return int((~ve).sum())


def objeto(p, mat, V=None, N=None, nome=None):
    import bpy
    me = bpy.data.meshes.new(nome or p.nome)
    me.from_pydata((p.V if V is None else V).tolist(), [], p.F.tolist())
    me.materials.append(mat)
    me.polygons.foreach_set("use_smooth", np.ones(len(p.F), bool))
    if N is None:
        N = p.N if getattr(p, "N", None) is not None else cantos(p.V, p.F, p.quina)
    me.normals_split_custom_set(N.reshape(-1, 3).tolist())
    o = bpy.data.objects.new(nome or p.nome, me)
    bpy.context.scene.collection.objects.link(o)
    return o
