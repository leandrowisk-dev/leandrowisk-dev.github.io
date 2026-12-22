"""Encaixe `pes`: solado e biqueira por cima da bota de pano (que é fixa). Rascunho: casca da própria bota.
Quase não aparece sob a saia: não gastar tempo aqui."""
from __future__ import annotations

import bpy
import bmesh
import numpy as np
from mathutils import Vector

import comum as C
import humano as H
import volume as V

P = C.P
MAT = {1: ("couro_gasto", "couro_gasto"), 2: ("couro_marrom", "ferro"), 3: ("couro_escuro", "aco"), 4: ("aco_escurecido", "ouro"),
       5: ("prata", "prata"), 6: ("metal_preto", "metal_preto")}


def _casca(fonte, nome, sg, cortes, esp, mat):
    """Casca lisa da bota: `cortes` = [(ponto, normal)], fica o lado de trás da normal, com a borda cortada no plano."""
    k = fonte.copy()
    k.data = fonte.data.copy()
    k.modifiers.clear()
    k.vertex_groups.clear()
    k.name = nome
    bpy.context.scene.collection.objects.link(k)
    bm = bmesh.new()
    bm.from_mesh(k.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x * sg <= 0], context="FACES")
    for _ in range(6):                                                     # tira as dobras do pano: couro e metal são lisos
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    for p, nn in cortes:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=p, plane_no=nn, clear_outer=True)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * esp / 1000
        v.co.z = max(v.co.z, .0005)
    bm.to_mesh(k.data)
    bm.free()
    for lay in list(k.data.uv_layers):
        k.data.uv_layers.remove(lay)
    mod = k.modifiers.new("e", "SOLIDIFY")
    mod.thickness, mod.offset = esp / 1000 * .8, -1
    dec = k.modifiers.new("d", "DECIMATE")
    dec.ratio = .8
    bpy.context.view_layer.objects.active = k
    for m in ("e", "d"):
        with bpy.context.temp_override(object=k):
            bpy.ops.object.modifier_apply(modifier=m)
    k.data.materials.clear()
    k.data.materials.append(mat)
    k.data.set_sharp_from_angle(angle=.7)
    q, c = C.curvatura(k)
    V.atributo(k, "quina", q)
    V.atributo(k, "cavidade", c)
    return k


def modelar(n, ctx):
    ctx.posar()
    f = ctx.solta("pes_panos")
    arm = ctx.arm
    out = []
    for lado, sg in (("Left", 1), ("Right", -1)):
        tb = arm.data.bones[P + lado + "ToeBase"].head_local
        solo, bico = MAT[n]
        s = _casca(f, f"solado_{lado}", sg, [((0, 0, .019), (0, 0, 1))], 7, ctx.mat(solo))
        b = _casca(f, f"biqueira_{lado}", sg, [((0, tb.y + .012, .03), (0, 1, -.25)), ((0, 0, .012), (0, 0, -1))], 5, ctx.mat(bico))
        H.prender(b, arm, P + lado + "ToeBase")
        H.prender(s, arm, P + lado + "Foot")
        g = s.vertex_groups.new(name=P + lado + "ToeBase")
        fr = [v.index for v in s.data.vertices if v.co.y < tb.y]
        g.add(fr, 1.0, "REPLACE")
        s.vertex_groups[P + lado + "Foot"].remove(fr)
        out += [s, b]
        if n == 6:
            co = np.array([v.co for v in b.data.vertices])
            ga = []
            for x in (-.024, 0, .024):
                q = co[np.abs(co[:, 0] - co[:, 0].mean() - x) < .012]
                q = q[(q[:, 2] > .018) & (q[:, 2] < .034)]                 # nasce na ponta e engancha para baixo: na morte o peito do pé vira para o chão
                p = q[q[:, 1].argmin()] + [0, .008, 0]
                ga.append(C.espinho(p, (x * 6, -.85, -.42), 21, 16, (0, 0, -1), .10))
            g = C.solido(f"garras_{lado}", ga, ctx.mat("osso_negro"), 28)
            H.prender(g, arm, P + lado + "ToeBase")
            out.append(g)
    V.ao_raios(out, [], n=10)
    return out


__all__ = ["modelar", "Vector"]
