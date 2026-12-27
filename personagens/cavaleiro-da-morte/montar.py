"""Junta as peças, tira os triângulos que nunca se veem e cria os objetos no Blender (cinzento)."""
import numpy as np

import poses
from chapas import cantos
from comum import Parte

CINZAS = {"ferro": .20, "ferro_pardo": .28, "osso": .55, "manta": .085, "crina": .03, "malha": .045, "couro": .10, "brasa": .75, "negro": .02}


def deforma(p, mats):
    """Vértices da parte na pose (mistura linear, como na engine)."""
    V = np.zeros_like(p.V)
    for o, w in p.W.items():
        M = mats[o]
        V += w[:, None] * (p.V @ M[:3, :3].T + M[:3, 3])
    return V


def deforma_n(p, mats):
    """Normais dos cantos na pose."""
    N = p.N if getattr(p, "N", None) is not None else cantos(p.V, p.F, p.quina)
    R = np.zeros_like(N)
    for o, w in p.W.items():
        R += w[p.F][..., None] * (N @ mats[o][:3, :3].T)
    return R / (np.linalg.norm(R, axis=-1, keepdims=True) + 1e-12)


PARTILHA = ("bracos", "pernas", "pes")                                # os dois lados com a mesma pintura


def iguala_lados(ps):
    """O lado direito passa a ser o espelho exato do esquerdo."""
    da = {p.nome: p for p in ps}
    troca = lambda o: o.replace("Left", "\0").replace("Right", "Left").replace("\0", "Right")  # noqa: E731
    for p in ps:
        if p.nome.endswith("_D"):
            q = da[p.nome[:-1] + "E"]
            p.V, p.F = q.V * [-1, 1, 1], q.F[:, ::-1]
            p.N = None if q.N is None else q.N[:, ::-1] * [-1, 1, 1]
            p.T = None if q.T is None else q.T[:, ::-1]
            p.S, p.campo, p.vira = q.S, q.campo, -q.vira
            p.W = {troca(o): w.copy() for o, w in q.W.items()}
    return ps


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
        p.S = None if p.S is None else p.S[us]
        p.T = None if p.T is None else p.T[m]
        p.W = {o: w[us] for o, w in p.W.items()}
        p.N = p.N[m] if p.N is not None else None
    esq.zera()
    return int((~ve).sum())


LISOS = {"ferro": "#565B61", "ferro_pardo": "#625C57", "osso": "#D3C7AC", "manta": "#3F2C20", "crina": "#1D1A1F", "malha": "#4A4C50", "couro": "#33261D", "brasa": "#E03018", "negro": "#0E0908"}


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


def lisos():
    """Ferro simples, osso claro e lã castanha: cor lisa, sem pintura."""
    import bpy
    out = {}
    for n, h in LISOS.items():
        m = bpy.data.materials.new("liso_" + n)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*lin(h), 1)
        fe = n.startswith("ferro")
        b.inputs["Metallic"].default_value = 1.0 if fe else .6 if n == "malha" else 0
        b.inputs["Roughness"].default_value = {"ferro": .36, "ferro_pardo": .44, "osso": .62, "malha": .6, "crina": .62, "couro": .6}.get(n, .9)
        b.inputs["Specular IOR Level"].default_value = .5 if fe or n == "osso" else .25
        if n == "brasa":
            b.inputs["Emission Color"].default_value = (*lin(h), 1)
            b.inputs["Emission Strength"].default_value = 3.0
        out[n] = m
    return out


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


def riggar(p, o, arm):
    for osso, w in p.W.items():
        g = o.vertex_groups.new(name=osso if osso.startswith("sec_") else "mixamorig:" + osso)
        for i in np.flatnonzero(w > 0):
            g.add([int(i)], float(w[i]), "REPLACE")
    o.parent = arm
    m = o.modifiers.new("esqueleto", "ARMATURE")
    m.object = arm
