"""Junta as peças numa malha, limita os pesos, pinta o atlas provisório e exporta .glb e .fbx (58+ ossos) e
_mixamo.fbx (52). Também guarda o .blend de trabalho, com cada peça inteira e o corpo todo."""
from __future__ import annotations

import pathlib

import bpy
import numpy as np

import humano as H
from . import atlas as A
from .corpo import P, ilhas_uv
from .malha import SUPS, Malha, escalar_uv, juntar


# ==========================================================================
# Props (outro setor): objeto do Blender -> Malha, com o pintor deles
# ==========================================================================
def de_prop(ob, corpo, osso, mt, pintor=None, nome=None):
    """mt (4x4): prop -> mundo no descanso. Guarda loc, zona, rel e a normal de cada canto."""
    me = ob.data
    n = len(me.vertices)
    V = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    mt = np.asarray(mt, float)
    ls = [list(p.loop_indices) for p in me.polygons]
    F, UV, Nc, rel = np.full((len(ls), 4), -1), np.zeros((len(ls), 4, 2)), np.zeros((len(ls), 4, 3)), np.zeros((len(ls), 4, 2))
    uv, cn = me.uv_layers.active.data, me.corner_normals
    r = me.attributes.get("rel")
    k = 0
    faces, sup, zona, de = [], [], [], []
    z = me.attributes.get("zona")
    for p, l_ in zip(me.polygons, ls):
        for c in ([l_] if len(l_) <= 4 else [[l_[0], l_[i], l_[i + 1]] for i in range(1, len(l_) - 1)]):
            faces.append(c)
            de.append(p.index)
            sup.append(me.materials[p.material_index].name.split(".")[0])
            zona.append(z.data[p.index].value if z else 0)
    F, UV, Nc, rel = np.full((len(faces), 4), -1), np.zeros((len(faces), 4, 2)), np.zeros((len(faces), 4, 3)), np.zeros((len(faces), 4, 2))
    for i, c in enumerate(faces):
        for j, li in enumerate(c):
            F[i, j] = me.loops[li].vertex_index
            UV[i, j] = uv[li].uv
            Nc[i, j] = mt[:3, :3] @ np.array(cn[li].vector)
            if r:
                rel[i, j] = r.data[li].vector
    from .malha import sup_id
    m = Malha(V @ mt[:3, :3].T + mt[:3, 3], F, UV, np.array([sup_id(s) for s in sup]), nome=nome or ob.name)
    loc = V * 1000
    a = me.attributes.get("loc")
    if a:
        loc = np.array([d.vector for d in a.data])
    m.prop = dict(pintor=pintor, nrm=Nc @ mt[:3, :3], loc=loc[np.maximum(F, 0)], rel=rel, zona=np.array(zona), Nc=Nc)
    ilhas_uv(m)
    escalar_uv(m, vertical=False)
    m.W = np.zeros((n, len(corpo.ossos)))
    if osso:
        m.W[:, corpo.ossos.index(osso if osso.startswith("sec_") else P + osso)] = 1
    else:                                                    # o prop já traz os grupos de vértices (dedais)
        g_ = {g.index: g.name for g in ob.vertex_groups}
        for v in me.vertices:
            for g in v.groups:
                m.W[v.index, corpo.ossos.index(g_[g.group])] += g.weight
    m.prop["face"] = np.array(de)
    if osso:
        bpy.data.objects.remove(ob, do_unlink=True)
    else:                                                    # o pintor ainda consulta os grupos do objeto
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        ob.parent = None
        m.prop["ob"] = ob
    del k
    return m


def limitar(W, maximo=4, minimo=.02):
    W = np.where(W < minimo, 0, W)
    o = np.argsort(-W, 1)[:, maximo:]
    np.put_along_axis(W, o, 0, 1)
    return W / np.maximum(W.sum(1, keepdims=True), 1e-12)


# ==========================================================================
# Uma malha
# ==========================================================================
def unir(pecas, dens):
    """pecas: {nome: Malha}. dens: {nome ou superfície: densidade relativa no atlas}. Devolve (malha única,
    densidade por ilha, faixa de faces por peça)."""
    fx, ds, n = {}, [], 0
    ms = []
    for k, m in pecas.items():
        if m is None or not len(m.F):
            continue
        _, m.ilha = np.unique(m.ilha, return_inverse=True)
        m.W = limitar(m.W)
        fx[k] = (n, n + len(m.F))
        n += len(m.F)
        for i in range(m.ilha.max() + 1):
            s = SUPS[m.sup[m.ilha == i][0]]
            ds.append(dens.get(k, 1.0) * dens.get("sup:" + s, 1.0))
        ms.append(m)
    J = juntar(ms, "tudo")
    J.props = [(fx[k][0], fx[k][1], m.prop) for k, m in pecas.items() if m is not None and getattr(m, "prop", None)]
    J.tintas = [(fx[k][0], fx[k][1], m.tinta) for k, m in pecas.items() if m is not None and len(m.F) and m.tinta is not None]
    J.W = limitar(J.W)
    return J, np.array(ds, float), fx


def montar(corpo, pecas, slug, versao, px, dens, acha, ao=True):
    """Do dicionário de peças ao objeto final, com atlas pintado. Devolve (objeto, malha, info)."""
    J, ds, fx = unir(pecas, dens)
    UV, ppm = A.empacotar(J, ds, px, 3 if px >= 1024 else 1.5 if px < 512 else 2)
    oc = A.oclusao(J) if ao else None
    if ao:                                                   # vão estreito fica escuro, nunca preto
        oc = .30 + .70 * oc
    if ao and "forro" in fx:                                 # o verso das faces não pode virar buraco escuro
        i = np.unique(np.maximum(J.F[slice(*fx["forro"])], 0))
        oc[i] = np.maximum(oc[i], .60)
    cor, nr, orm, inf = A.pintar(J, UV, ppm, px, acha, oc)
    ob = J.para_bpy(slug)
    me = ob.data
    q = J.F[:, 3] >= 0
    msk = np.ones((len(J.F), 4), bool)
    msk[~q, 3] = False
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", UV[msk].astype(np.float32).ravel())
    me.materials.append(A.material(slug, cor, nr, orm))
    N = A.normais_canto(J)
    ini = np.r_[0, np.cumsum(msk.sum(1))]
    for a, b, p in J.props:
        for f in range(a, b):
            N[ini[f]: ini[f + 1]] = p["Nc"][f - a][msk[f]]
    me.normals_split_custom_set([tuple(x) for x in N])
    at = me.attributes.new("superficie", "INT", "FACE")
    at.data.foreach_set("value", J.sup.astype(np.int32))
    for i, o in enumerate(corpo.ossos):
        w = J.W[:, i]
        if (w > 0).any():
            g = ob.vertex_groups.new(name=o)
            for v in np.where(w > 0)[0]:
                g.add([int(v)], float(w[v]), "REPLACE")
    H._skin(ob, corpo.arm)
    inf.update(triangulos=J.n_tris(), vertices=len(J.V), max_influencias=int((J.W > 0).sum(1).max()), soma_pesos=[round(float(J.W.sum(1).min()), 4), round(float(J.W.sum(1).max()), 4)],
               por_peca={k: J.filtra(np.arange(a, b)).n_tris() for k, (a, b) in fx.items()}, sup=list(SUPS), px_por_mm=[round(float(ppm.min()) / 1000, 2), round(float(np.median(ppm)) / 1000, 2), round(float(ppm.max()) / 1000, 2)])
    J.UV01 = UV
    inf["fx"] = fx
    return ob, J, inf


# ==========================================================================
# Exportação
# ==========================================================================
def exportar(ob, corpo, pasta, slug, versao, volta=None):
    """`volta`: {sec_*: {osso Mixamo: fração}} para o arquivo de 52 ossos (só na cheia)."""
    pasta = pathlib.Path(pasta)
    nome = slug if versao == "cheia" else f"{slug}_{versao}"
    arm = corpo.arm
    arm.name = slug
    arm.data.name = slug + "_esqueleto"
    esconde = [o for o in bpy.context.scene.objects if o not in (ob, arm)]
    guard = [(o, o.hide_get(), list(o.users_collection)) for o in esconde]
    filhos = [o for o in bpy.data.objects if o.parent == arm and o is not ob]      # o exportador segue os filhos do esqueleto
    for o in filhos:
        o.parent = None
    for o, _, cs in guard:
        for c in cs:
            c.objects.unlink(o)
    for b in arm.pose.bones:
        b.matrix_basis.identity()
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(pasta / f"{nome}.glb"), export_format="GLB", export_apply=False, export_skins=True, export_cameras=False, export_lights=False, export_yup=True,
                              export_influence_nb=4, export_animations=False, export_image_format="JPEG", export_image_quality=88, export_attributes=False)
    H.exportar_fbx(pasta / f"{nome}.fbx")
    if volta and versao == "cheia":
        _mixamo(ob, corpo, pasta / f"{slug}_mixamo.fbx", volta)
    for o, h, cs in guard:
        for c in cs:
            c.objects.link(o)
    for o in filhos:
        o.parent = arm
    return nome


def _mixamo(ob, corpo, caminho, volta):
    arm = corpo.arm
    o2, a2 = ob.copy(), arm.copy()
    o2.data, a2.data = ob.data.copy(), arm.data.copy()
    for o in (o2, a2):
        bpy.context.scene.collection.objects.link(o)
    n1, n2 = ob.name, arm.name
    cs = [(o, list(o.users_collection)) for o in (ob, arm)]
    for o, c in cs:
        for k in c:
            k.objects.unlink(o)
        o.name += "_x"
    o2.name, a2.name = n1, n2
    W = {}
    for v in o2.data.vertices:
        for g in v.groups:
            W.setdefault(o2.vertex_groups[g.group].name, []).append((v.index, g.weight))
    N = np.zeros((len(o2.data.vertices), len(corpo.ossos)))
    for k, l_ in W.items():
        for i, w in l_:
            for d, f in (volta[k] if k in volta else {k: 1.0}).items():
                N[i, corpo.ossos.index(d if d.startswith(P) else P + d)] += w * f
    N = limitar(N)
    o2.vertex_groups.clear()
    for i, o in enumerate(corpo.ossos):
        s = np.where(N[:, i] > 0)[0]
        if len(s):
            g = o2.vertex_groups.new(name=o)
            for v in s:
                g.add([int(v)], float(N[v, i]), "REPLACE")
    bpy.context.view_layer.objects.active = a2
    bpy.ops.object.mode_set(mode="EDIT")
    for e in list(a2.data.edit_bones):
        if e.name.startswith("sec_"):
            a2.data.edit_bones.remove(e)
    bpy.ops.object.mode_set(mode="OBJECT")
    H._skin(o2, a2)
    H.exportar_fbx(caminho)
    assert len(a2.data.bones) == 52
    for o in (o2, a2):
        bpy.data.objects.remove(o, do_unlink=True)
    for o, c in cs:
        for k in c:
            k.objects.link(o)
    ob.name, arm.name = n1, n2


def trabalho(corpo, inteiras, finais, caminho, mats):
    """.blend com o corpo inteiro, cada peça inteira (um material por superfície) e a malha final."""
    col = bpy.data.collections.new("inteiras")
    bpy.context.scene.collection.children.link(col)
    for k, m in inteiras.items():
        if m is None:
            continue
        ob = m.para_bpy(k)
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        col.objects.link(ob)
        us = np.unique(m.sup)
        for s in us:
            ob.data.materials.append(mats(SUPS[s]))
        ob.data.polygons.foreach_set("material_index", np.searchsorted(us, m.sup).astype(np.int32))
        q = m.F[:, 3] >= 0
        msk = np.ones((len(m.F), 4), bool)
        msk[~q, 3] = False
        ob.data.uv_layers.new(name="metros").data.foreach_set("uv", m.UV[msk].astype(np.float32).ravel())
        ob.data.color_attributes.new("cor", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[m.cor, np.ones(len(m.cor))].astype(np.float32).ravel())
        if m.W is not None:
            W = limitar(m.W)
            for i, o in enumerate(corpo.ossos):
                s = np.where(W[:, i] > 0)[0]
                if len(s):
                    g = ob.vertex_groups.new(name=o)
                    for v in s:
                        g.add([int(v)], float(W[v, i]), "REPLACE")
            H._skin(ob, corpo.arm)
    corpo.ob.hide_render = False
    bpy.ops.wm.save_as_mainfile(filepath=str(caminho), compress=True)
    del finais
