"""Da malha em numpy aos ficheiros: desdobra o atlas, monta esqueleto e malha no Blender, e exporta .glb e .fbx."""
from __future__ import annotations

import pathlib

import bpy
import numpy as np

import humano as H
from camponeses.comum import atlas as A

from . import pose as PO


def _objeto(nome, V, F):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in f) for f in F])
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def desdobrar(M, dens, juntas, margem=.004):
    """UV por canto de cada triângulo (n, 3, 2). `dens` = {ilha: densidade}; `juntas` = {ilha direita: ilha esquerda} que partilham o espaço
    (as faces e os vértices das duas estão pela mesma ordem, espelhados)."""
    V, F, il = M["V"] / 1000, M["F"], M["ilha"]
    fica = ~np.isin(il, list(juntas))
    idx = np.where(fica)[0]
    ob = _objeto("_uv", V, F[idx])
    me = ob.data
    me.uv_layers.new(name="UVMap")
    faces_da = {}
    for k, f in zip(idx, F[idx]):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            faces_da.setdefault((min(f[a], f[b]), max(f[a], f[b])), set()).add((il[k], M["parte"][k] == "queixo"))        # o queixo é ilha à parte: senão o focinho encolhe até um ponto
    for e in me.edges:
        k = tuple(sorted(e.vertices))
        e.use_seam = k in M["cortes"] or len(faces_da.get(k, ())) > 1
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", margin=0, iterations=40, fill_holes=False)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 3, 2).astype(float)
    for n in set(il[idx]):
        uv[il[idx] == n] *= np.sqrt(1) * dens.get(n, 1.)
    me.uv_layers[0].data.foreach_set("uv", uv.astype(np.float32).ravel())
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=margem, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    me.uv_layers[0].data.foreach_get("uv", f32 := np.empty(len(me.loops) * 2, np.float32))
    out = np.zeros((len(F), 3, 2))
    out[idx] = f32.reshape(-1, 3, 2)
    bpy.data.objects.remove(ob, do_unlink=True)
    for d, e in juntas.items():
        de, para = np.where(il == e)[0], np.where(il == d)[0]
        assert len(de) == len(para)
        Ve, Vd = V[F[de]], V[F[para]] * [-1, 1, 1]
        for i, k in enumerate(para):                         # o mesmo triângulo, com os cantos noutra ordem
            D = np.linalg.norm(Ve.mean(1) - Vd[i].mean(0), axis=1)
            for j in np.argsort(D)[:6]:
                q = np.linalg.norm(Vd[i][:, None] - Ve[j][None], axis=2)
                if q.min(1).max() < 1e-4:
                    out[k] = out[de[j]][q.argmin(1)]
                    break
            else:
                raise ValueError(f"{d}: triângulo sem par")
    return out


def esqueleto(oss, nome):
    """Os ossos da família: +Y da cabeça à ponta, X paralelo ao do mundo."""
    arm = bpy.data.objects.new(nome, bpy.data.armatures.new(nome + "_esqueleto"))
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    M0 = PO.descanso(oss)
    for n in oss.nomes:
        b = arm.data.edit_bones.new(n)
        b.head, b.tail = oss.cab[n] / 1000, oss.pta[n] / 1000
        b.align_roll(M0[n][:3, 2])
        if oss.pai[n]:
            b.parent = arm.data.edit_bones[oss.pai[n]]
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in arm.pose.bones:
        b.rotation_mode = "QUATERNION"
    erro = max(np.abs(np.array(arm.data.bones[n].matrix_local)[:3, :3] - M0[n][:3, :3]).max() for n in oss.nomes)
    assert erro < 1e-3, f"eixos dos ossos fora do sítio: {erro}"
    return arm


def malha(M, UV, N, arm, nome):
    """A malha única com normais próprias (N por vértice ou por canto), UV e pesos."""
    ob = _objeto(nome, M["V"] / 1000, M["F"])
    me = ob.data
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", UV.astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.normals_split_custom_set([tuple(x) for x in N.reshape(-1, 3)])
    for n, i in M["oss"].i.items():
        w = M["W"][:, i]
        g = ob.vertex_groups.new(name=n)
        for v in np.where(w > 0)[0]:
            g.add([int(v)], float(w[v]), "REPLACE")
    H._skin(ob, arm)
    return ob


def tangentes(ob):
    """Tangente, sinal e normal de cada canto, como o Mikktspace as dá aos motores."""
    me = ob.data
    me.calc_tangents()
    n = len(me.loops)
    T, S, N = np.empty(n * 3), np.empty(n), np.empty(n * 3)
    me.loops.foreach_get("tangent", T)
    me.loops.foreach_get("bitangent_sign", S)
    me.loops.foreach_get("normal", N)
    return T.reshape(-1, 3, 3), S.reshape(-1, 3), N.reshape(-1, 3, 3)


def vestir(ob, nome, cor, nr, orm):
    ob.data.materials.clear()
    ob.data.materials.append(A.material(nome, cor, nr, orm))
    ob.data.materials[0].use_backface_culling = True


def posar(arm, p):
    """Passa uma `Pose` para os ossos do Blender."""
    from mathutils import Matrix
    for n, (t, R) in p.base().items():
        b = arm.pose.bones[n]
        m = np.eye(4)
        m[:3, :3], m[:3, 3] = R, t / 1000
        b.matrix_basis = Matrix(m)
    bpy.context.view_layer.update()


def exportar(ob, arm, pasta, nome, qualidade=86):
    pasta = pathlib.Path(pasta)
    for b in arm.pose.bones:
        b.matrix_basis.identity()
    fora = [(o, list(o.users_collection)) for o in bpy.context.scene.objects if o not in (ob, arm)]
    for o, cs in fora:
        for c in cs:
            c.objects.unlink(o)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(pasta / f"{nome}.glb"), export_format="GLB", export_apply=False, export_skins=True, export_cameras=False, export_lights=False, export_yup=True,
                              export_influence_nb=4, export_animations=False, export_image_format="JPEG", export_image_quality=qualidade, export_attributes=False)
    H.exportar_fbx(pasta / f"{nome}.fbx")
    for o, cs in fora:
        for c in cs:
            c.objects.link(o)
