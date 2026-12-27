"""Modelo 3D da Besta do Ossário. Rodar: python3 personagens/gigante-do-ossario/modelo.py [cheia] [leve] [imagens]

forma.py    as peças pesadas do desenho escolhido, na pose de descanso
limpa.py    a malha do jogo, peça por peça (cheia e leve)
assar.py    UV, normal, oclusão, cor e emissão provisórias
postura.py  esqueleto de 41 ossos, cinemática inversa e poses de prova
provas.py   folgas e medidas; retratos.py as imagens
Sem argumentos faz tudo: exporta as duas versões, confere e tira as imagens."""
import json
import os
import pathlib
import sys
import tempfile
import time

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.dont_write_bytecode = True
sys.modules["modelo"] = sys.modules[__name__]                # corrido como programa, `materiais.py` tem de achar este e não o de outra pasta
os.environ.setdefault("LACAIO_CACHE", str(pathlib.Path(tempfile.gettempdir()) / "besta_do_ossario_cache"))      # as peças pesadas ficam guardadas entre corridas
sys.path[:0] = [str(AQUI), str(RAIZ / "estudio"), str(RAIZ / "personagens")]

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import materiais  # noqa: E402  (antes de `forma`, que põe no caminho pastas com ficheiros do mesmo nome)
import forma  # noqa: E402
import limpa  # noqa: E402
import assar  # noqa: E402
import postura as PO  # noqa: E402
import provas  # noqa: E402

NOME = "gigante-do-ossario"
FORCA = 3.0                                                  # emissão dos olhos (o jogo baixa-a a zero na `death`)


def limpar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.render.fps = 30


def armadura():
    a = bpy.data.objects.new("esqueleto", bpy.data.armatures.new("esqueleto"))
    bpy.context.scene.collection.objects.link(a)
    bpy.context.view_layer.objects.active = a
    a.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    M0 = PO.descanso()
    for n in PO.OSS.nomes:
        b = a.data.edit_bones.new(n)
        b.head, b.tail = PO.OSS.cab[n], PO.OSS.pta[n]
        b.align_roll(M0[n][:3, 2])
        if PO.OSS.pai[n]:
            b.parent = a.data.edit_bones[PO.OSS.pai[n]]
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in a.pose.bones:
        b.rotation_mode = "QUATERNION"
    e = max(np.abs(np.array(a.data.bones[n].matrix_local)[:3, :3] - M0[n][:3, :3]).max() for n in PO.OSS.nomes)
    assert e < 1e-3, f"eixos dos ossos fora do sítio: {e}"
    return a


def pesos(Q):
    n = sum(len(p.V) for p in Q)
    W, a = np.zeros((n, len(PO.OSS.nomes))), 0
    for p in Q:
        for o, w in (p.W or {p.osso: 1.0}).items():
            W[a:a + len(p.V), PO.OSS.i[o]] = w
        a += len(p.V)
    return W


def corpo(Q, arm):
    """Uma malha só, com UV, normais lisas por peça e pesos."""
    V, F = limpa.junta(*[(p.V, p.F) for p in Q])
    me = bpy.data.meshes.new("corpo")
    me.from_pydata(V.tolist(), [], F.tolist())
    ob = bpy.data.objects.new("corpo", me)
    bpy.context.scene.collection.objects.link(ob)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.vstack([p.UV for p in Q]).astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    N = []
    for p in Q:
        T = p.V[p.F]
        fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-15
        vn = np.zeros_like(p.V)
        for i in range(3):                                    # normal do vértice pesada pelo ângulo do canto
            a, b = T[:, (i + 1) % 3] - T[:, i], T[:, (i + 2) % 3] - T[:, i]
            g = np.arccos(np.clip((a * b).sum(1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1) + 1e-15), -1, 1))
            np.add.at(vn, p.F[:, i], fn * g[:, None])
        N.append((vn / (np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12))[p.F].reshape(-1, 3))
    me.normals_split_custom_set(np.vstack(N).tolist())
    W = pesos(Q)
    for n, i in PO.OSS.i.items():
        g = ob.vertex_groups.new(name=n)
        w = W[:, i]
        um = np.where(w > .999)[0]
        if len(um):
            g.add(um.tolist(), 1.0, "REPLACE")
        for v in np.where((w > 0) & (w <= .999))[0]:
            g.add([int(v)], float(w[v]), "REPLACE")
    m = ob.modifiers.new("esqueleto", "ARMATURE")
    m.object = arm
    ob.parent = arm
    return ob


def tangentes(ob, Q):
    """[(tangente, sinal, normal) por canto] das peças únicas, como o Mikktspace as dá aos motores."""
    me = ob.data
    me.calc_tangents()
    n = len(me.loops)
    T, S, N = np.empty(n * 3), np.empty(n), np.empty(n * 3)
    me.loops.foreach_get("tangent", T)
    me.loops.foreach_get("bitangent_sign", S)
    me.loops.foreach_get("normal", N)
    T, S, N = T.reshape(-1, 3, 3), S.reshape(-1, 3), N.reshape(-1, 3, 3)
    out, a = [], 0
    for p in Q:
        if p.par is None:
            out.append((T[a:a + len(p.F)], S[a:a + len(p.F)], N[a:a + len(p.F)]))
        a += len(p.F)
    return out


def _img(nome, X, srgb):
    px = X.shape[0]
    im = bpy.data.images.new(nome, px, px, alpha=False)
    im.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
    X = np.clip(X, 0, 1)
    if srgb:
        X = np.where(X <= .0031308, X * 12.92, 1.055 * X ** (1 / 2.4) - .055)
    im.pixels.foreach_set(np.concatenate([X, np.ones((px, px, 1))], -1).astype(np.float32).ravel())
    im.pack()
    return im


def material(cor, nr, orm, em):
    return _ligar({k: _img("besta_" + k, X, k in ("cor", "emissao")) for k, X in (("cor", cor), ("normal", nr), ("orm", orm), ("emissao", em))})


def material_de(pasta, fbx=False):
    """O material com as imagens de uma pasta (as de `materiais.py`)."""
    I = {}
    for k in ("cor", "normal", "emissao", *(("fbx_rugosidade", "fbx_metal") if fbx else ("orm",))):
        I[k] = bpy.data.images.load(str(pathlib.Path(pasta) / f"besta_{k}.jpg"))
        I[k].colorspace_settings.name = "sRGB" if k in ("cor", "emissao") else "Non-Color"
    return _ligar(I)


def _ligar(I):
    """Um material opaco. Com `orm`, os nós do .glb; com `fbx_rugosidade` e `fbx_metal`, ligações directas, que são as que o .fbx leva."""
    m = bpy.data.materials.get("besta") or bpy.data.materials.new("besta")
    m.use_nodes = True
    m.use_backface_culling = False                           # duas faces: a mortalha é folha simples
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    p, sai = N.new("ShaderNodeBsdfPrincipled"), N.new("ShaderNodeOutputMaterial")
    L.new(p.outputs[0], sai.inputs["Surface"])
    t = {}
    for k, im in I.items():
        t[k] = N.new("ShaderNodeTexImage")
        t[k].image = im
    L.new(t["cor"].outputs[0], p.inputs["Base Color"])
    if "orm" in t:
        sep = N.new("ShaderNodeSeparateColor")
        L.new(t["orm"].outputs[0], sep.inputs[0])
        L.new(sep.outputs["Green"], p.inputs["Roughness"])
        L.new(sep.outputs["Blue"], p.inputs["Metallic"])
        g = bpy.data.node_groups.get("glTF Material Output")  # é assim que a oclusão chega ao .glb
        if g is None:
            g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
            g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        o = N.new("ShaderNodeGroup")
        o.node_tree = g
        L.new(sep.outputs["Red"], o.inputs["Occlusion"])
    else:
        L.new(t["fbx_rugosidade"].outputs[0], p.inputs["Roughness"])
        L.new(t["fbx_metal"].outputs[0], p.inputs["Metallic"])
    nm = N.new("ShaderNodeNormalMap")
    L.new(t["normal"].outputs[0], nm.inputs["Color"])
    L.new(nm.outputs[0], p.inputs["Normal"])
    L.new(t["emissao"].outputs[0], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = FORCA
    p.inputs["Specular IOR Level"].default_value = .5
    return m


def reduzir(X, k, normal=False):
    if k == 1:
        return X
    px = X.shape[0] // k
    Y = X.reshape(px, k, px, k, -1).mean((1, 3))
    if normal:
        n = Y * 2 - 1
        Y = n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
    return Y


def gerar(versao, pecas, info, px, rapido=False):
    """Constrói uma versão na cena. Devolve (objeto, esqueleto, peças limpas, medidas)."""
    t = time.time()
    limpar()
    Q = limpa.montar(pecas, info, versao)
    ppm = assar.desdobrar(Q, px)
    arm = armadura()
    ob = corpo(Q, arm)
    TSN = tangentes(ob, Q)
    k = 1 if versao == "cheia" else 2                        # a leve pinta-se ao dobro e reduz-se
    if rapido:
        k = 1
    maps, med = assar.mapas(Q, pecas, info, TSN, px * k)
    assert med["cobertura"] > .42, "atlas mal arrumado: " + str(med["cobertura"])
    limpar()                                                  # o forno usa outras cenas
    arm = armadura()
    ob = corpo(Q, arm)
    ob.data.materials.append(material(*[reduzir(x, k, i == 1) for i, x in enumerate(maps)]))
    W = pesos(Q)
    med |= dict(triangulos=sum(len(p.F) for p in Q), vertices=sum(len(p.V) for p in Q), ossos=len(arm.data.bones), influencias=int((W > 0).sum(1).max()), soma_dos_pesos=[round(float(x), 4) for x in (W.sum(1).min(), W.sum(1).max())], px_por_metro=ppm,
               ilhas=sum(getattr(p, "ilhas", 1) for p in Q if p.par is None), segundos=round(time.time() - t))
    return ob, arm, Q, med


def posar(arm, p):
    from mathutils import Matrix
    for n, (t, R, s) in p.base().items():
        m = np.eye(4)
        m[:3, :3], m[:3, 3] = R * s, t
        arm.pose.bones[n].matrix_basis = Matrix(m)
    bpy.context.view_layer.update()


def exportar(nome):
    bpy.ops.export_scene.gltf(filepath=str(AQUI / f"{nome}.glb"), export_format="GLB", export_apply=False, export_skins=True, export_cameras=False, export_lights=False, export_yup=True,
                              export_influence_nb=4, export_animations=False, export_image_format="JPEG", export_image_quality=88, export_attributes=False)
    exportar_fbx(nome)


def exportar_fbx(nome, animacoes=False):
    """O .fbx da cena aberta, com as imagens que estão no .glb do mesmo nome: a aspereza e o metal vão em imagens à parte, porque o
    exportador de FBX só leva o que está ligado directamente. É por aqui que o Animador deve exportar (animacoes=True), depois do .glb."""
    import humano as H
    from PIL import Image
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for k, b in materiais.imagens_do_glb(AQUI / f"{nome}.glb").items():
            (t / f"besta_{k}.jpg").write_bytes(b)
        orm = Image.open(t / "besta_orm.jpg").convert("RGB").split()
        orm[1].save(t / "besta_fbx_rugosidade.jpg", quality=88)
        orm[2].save(t / "besta_fbx_metal.jpg", quality=88)
        antigo = bpy.data.materials["besta"]
        antigo.name = "besta_glb"
        novo = material_de(t, True)
        donos = [(o, i) for o in bpy.data.objects if o.type == "MESH" for i, x in enumerate(o.material_slots) if x.material == antigo]
        for o, i in donos:
            o.material_slots[i].material = novo
        try:
            H.exportar_fbx(AQUI / f"{nome}.fbx", animacoes=animacoes)
        finally:
            for o, i in donos:
                o.material_slots[i].material = antigo
            bpy.data.materials.remove(novo)
            antigo.name = "besta"


def principal(argv):
    t0 = time.time()
    design = json.loads((AQUI / "design.json").read_text(encoding="utf-8"))
    if argv == ["imagens"]:
        from retratos import tirar
        return tirar(AQUI)
    pecas, info = forma.montar()
    print("peças pesadas:", sum(len(p.F) for p in pecas), "triângulos,", round(time.time() - t0), "s", flush=True)
    for v in [v for v in ("cheia", "leve") if v in argv] or ["cheia", "leve"]:
        ob, arm, Q, med = gerar(v, pecas, info, design["versoes"][v]["atlas_px"])
        print(v, json.dumps(med, ensure_ascii=False), flush=True)
        nome = NOME if v == "cheia" else f"{NOME}_leve"
        exportar(nome)
        if v == "leve":
            provas.todas([(p.V, p.F, p.osso) for p in Q if p.mat in ("osso", "chifre", "ferro")])
    materiais.tudo([v for v in ("cheia", "leve") if v in argv] or ["cheia", "leve"], pecas, info)      # pintura final, por cima da provisória
    if not argv or "imagens" in argv:
        from retratos import tirar
        tirar(AQUI)
    print("tempo total", round(time.time() - t0), "s")


if __name__ == "__main__":
    principal(sys.argv[1:])
