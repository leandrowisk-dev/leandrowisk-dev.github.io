"""Junta as partes de um encaixe numa malha com esqueleto e um material, e grava `.glb` e `.fbx`."""
import pathlib
import tempfile

import bpy
import numpy as np
from PIL import Image

import esqueleto as E
import tinta
import montar
import planta
from relevo import IDS  # noqa: F401

AQUI = pathlib.Path(__file__).resolve().parent


def limpar():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def uma_malha(partes, nome, arm, mat, uv=lambda p: p.UV):
    """Um objeto com todas as partes: normais de canto, UV e pesos."""
    V, F, N, U, k = [], [], [], [], 0
    W = {}
    total = sum(len(p.V) for p in partes)
    for p in partes:
        V.append(p.V)
        F.append(p.F + k)
        N.append(p.N if p.N is not None else montar.cantos(p.V, p.F, p.quina))
        U.append(uv(p))
        for o, w in p.W.items():
            W.setdefault(o, np.zeros(total))[k:k + len(p.V)] = w
        k += len(p.V)
    me = bpy.data.meshes.new(nome)
    me.from_pydata(np.vstack(V).tolist(), [], np.vstack(F).tolist())
    me.materials.append(mat)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.vstack(U).astype(np.float32).ravel())
    me.normals_split_custom_set(np.vstack(N).reshape(-1, 3).tolist())
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    for osso, w in W.items():
        g = o.vertex_groups.new(name=osso if osso.startswith("sec_") else E.P + osso)
        for q in np.unique(np.round(w[w > 0], 4)):
            g.add(np.flatnonzero(np.round(w, 4) == q).tolist(), float(q), "REPLACE")
    o.parent = arm
    m = o.modifiers.new("esqueleto", "ARMATURE")
    m.object = arm
    return o


def imagens(pint, pasta, nome):
    """Grava as imagens (JPEG, sem perder cor na normal) e devolve os caminhos."""
    out = {}
    for k, x in pint.items():
        c = pathlib.Path(pasta) / f"{nome}_{k}.jpg"
        Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).save(c, quality=93 if k == "normal" else 88, subsampling=0 if k in ("normal", "orm") else 2)
        out[k] = c
    if "orm" in pint:
        for k, i in (("fbx_aspereza", 1), ("fbx_metal", 2)):
            c = pathlib.Path(pasta) / f"{nome}_{k}.jpg"
            Image.fromarray((np.clip(pint["orm"][..., i], 0, 1) * 255).astype(np.uint8)).save(c, quality=88)
            out[k] = c
    return out


def material(nome, cam, fbx=False):
    """Um material opaco de duas faces. Para o .glb, oclusão, aspereza e metal vão numa imagem; o .fbx só leva imagens ligadas a direito."""
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    m.use_backface_culling = False
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    p, sai = N.new("ShaderNodeBsdfPrincipled"), N.new("ShaderNodeOutputMaterial")
    L.new(p.outputs[0], sai.inputs["Surface"])

    def tex(k, srgb=False):
        t = N.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(cam[k]))
        t.image.name = f"{nome}_{k}"
        t.image.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
        return t.outputs[0]
    L.new(tex("cor", True), p.inputs["Base Color"])
    if fbx:
        L.new(tex("fbx_aspereza"), p.inputs["Roughness"])
        L.new(tex("fbx_metal"), p.inputs["Metallic"])
    else:
        s = N.new("ShaderNodeSeparateColor")
        L.new(tex("orm"), s.inputs[0])
        L.new(s.outputs["Green"], p.inputs["Roughness"])
        L.new(s.outputs["Blue"], p.inputs["Metallic"])
        g = bpy.data.node_groups.get("glTF Material Output")          # é assim que a oclusão chega ao .glb
        if g is None:
            g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
            g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        o = N.new("ShaderNodeGroup")
        o.node_tree = g
        L.new(s.outputs["Red"], o.inputs["Occlusion"])
    n = N.new("ShaderNodeNormalMap")
    L.new(tex("normal"), n.inputs["Color"])
    L.new(n.outputs[0], p.inputs["Normal"])
    if "emissao" in cam:
        L.new(tex("emissao", True), p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = tinta.FORCA
    return m


def glb(caminho):
    pathlib.Path(caminho).parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(caminho), export_format="GLB", export_apply=False, export_skins=True, export_animations=False, export_yup=True, export_influence_nb=4,
                              export_cameras=False, export_lights=False, export_image_format="AUTO", export_attributes=False, export_normals=True, export_tangents=False)


def fbx(caminho):
    import humano as H
    H.exportar_fbx(caminho, animacoes=False)


def grava_peca(partes, pint, nome, caminho, esq):
    limpar()
    arm = E.armadura(esq)
    with tempfile.TemporaryDirectory() as t:
        uma_malha(partes, nome, arm, material(nome, imagens(pint, t, nome)))
        glb(caminho)


def junta_atlas(pints, versao):
    """As imagens dos encaixes, cada uma no seu sítio do quadro inteiro."""
    k = 1 if versao == "cheia" else 2
    S = 2048 // k
    out = {}
    for m, fundo in (("cor", (.05, .05, .05)), ("normal", (.5, .5, 1)), ("orm", (1, .8, 0)), ("emissao", (0, 0, 0))):
        X = np.empty((S, S, 3), np.float32)
        X[:] = fundo
        for enc, p in pints.items():
            if m in p:
                x, y = (q // k for q in planta.LUGAR[enc])
                h, w = p[m].shape[:2]
                X[y:y + h, x:x + w] = p[m]
        out[m] = X
    return out


def uv_do_atlas(enc):
    w, h = planta.QUADRO[enc]
    x, y = planta.LUGAR[enc]
    return lambda U: np.stack([(x + U[..., 0] * w) / 2048, 1 - (y + (1 - U[..., 1]) * h) / 2048], -1)


def grava_vestido(pecas, pints, versao, nome, esq):
    """pecas: encaixe -> partes. Uma malha, um material; `.glb` e `.fbx`."""
    limpar()
    arm = E.armadura(esq)
    lugar = {id(p): uv_do_atlas(enc) for enc, ps in pecas.items() for p in ps}
    todas = [p for ps in pecas.values() for p in ps]
    with tempfile.TemporaryDirectory() as t:
        cam = imagens(junta_atlas(pints, versao), t, "cavaleiro")
        o = uma_malha(todas, "cavaleiro", arm, material("cavaleiro", cam), lambda p: lugar[id(p)](p.UV))
        glb(AQUI / f"{nome}.glb")
        o.material_slots[0].material = material("cavaleiro_fbx", cam, True)
        fbx(AQUI / f"{nome}.fbx")
    return len(o.data.polygons), len(arm.data.bones)
