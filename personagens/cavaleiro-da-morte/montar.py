"""Junta as peças, tira os triângulos que nunca se veem e cria os objetos no Blender (cinzento)."""
import numpy as np

import poses
from chapas import Malha
from comum import Parte

CINZAS = {"ferro": .20, "ferro_pardo": .28, "osso": .55, "manta": .085, "crina": .03, "malha": .045, "couro": .10, "brasa": .75, "negro": .02}


def deforma(p, mats):
    """Vértices da parte na pose (mistura linear, como na engine)."""
    V = np.zeros_like(p.V)
    for o, w in p.W.items():
        M = mats[o]
        V += w[:, None] * (p.V @ M[:3, :3].T + M[:3, 3])
    return V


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
    k = 0
    for p in ps:
        m = ve[k:k + len(p.F)]
        k += len(p.F)
        f = p.F[m]
        us, inv = np.unique(f, return_inverse=True)
        p.V, p.F = p.V[us], inv.reshape(-1, 3)
        p.W = {o: w[us] for o, w in p.W.items()}
    esq.zera()
    return int((~ve).sum())


def tira_dupla(V, F, quina):
    """Aresta viva acima do ângulo dado."""
    return V, F


def materiais():
    import bpy
    out = {}
    for n, v in CINZAS.items():
        m = bpy.data.materials.new("cinza_" + n)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (v, v, v, 1)
        b.inputs["Roughness"].default_value = .40 if n.startswith("ferro") else .75
        b.inputs["Metallic"].default_value = .65 if n.startswith("ferro") else 0
        b.inputs["Specular IOR Level"].default_value = .4 if n.startswith("ferro") else .15
        out[n] = m
    return out


def objeto(p, mat, V=None, nome=None):
    import bpy
    import math
    me = bpy.data.meshes.new(nome or p.nome)
    me.from_pydata((p.V if V is None else V).tolist(), [], p.F.tolist())
    me.materials.append(mat)
    me.polygons.foreach_set("use_smooth", np.ones(len(p.F), bool))
    me.set_sharp_from_angle(angle=math.radians(min(p.quina, 179.9)))
    o = bpy.data.objects.new(nome or p.nome, me)
    bpy.context.scene.collection.objects.link(o)
    if p.quina < 60:
        m = o.modifiers.new("normais", "WEIGHTED_NORMAL")
        m.keep_sharp, m.weight = True, 60
    return o


def riggar(p, o, arm):
    for osso, w in p.W.items():
        g = o.vertex_groups.new(name=osso if osso.startswith("sec_") else "mixamorig:" + osso)
        for i in np.flatnonzero(w > 0):
            g.add([int(i)], float(w[i]), "REPLACE")
    o.parent = arm
    m = o.modifiers.new("esqueleto", "ARMATURE")
    m.object = arm
