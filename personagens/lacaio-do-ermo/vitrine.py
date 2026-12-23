"""Imagens do lacaio final (setor Materiais): lê SAIDA/lacaio-do-ermo*.glb e grava materiais.png, preview.png, tpose.png,
com_o_dono.png e leitura_topo.png."""
import json
import math
import pathlib

import bpy
import numpy as np
from mathutils import Matrix
from PIL import Image, ImageDraw

import blender_lib as bl
import conferir as CF

AQUI = pathlib.Path(__file__).resolve().parent
NOME = "lacaio-do-ermo"


def uma_face():
    """O Cycles desenha as duas faces; o jogo, só a da frente (doubleSided falso). Aqui a câmera
    não vê a face de costas, e a sombra vem só dela (o padrão do three.js para material de uma face)."""
    m = bpy.data.materials["lacaio"]
    N, L = m.node_tree.nodes, m.node_tree.links
    sai = next(x for x in N if x.type == "OUTPUT_MATERIAL")
    de = sai.inputs["Surface"].links[0].from_socket
    g, t, x = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
    c, d, a = N.new("ShaderNodeLightPath"), N.new("ShaderNodeMath"), N.new("ShaderNodeMath")
    d.operation, a.operation = "SUBTRACT", "ABSOLUTE"             # câmera: costas somem; outros raios: a frente some
    n = N.new("ShaderNodeMath")
    n.operation = "SUBTRACT"
    n.inputs[0].default_value = 1
    L.new(c.outputs["Is Camera Ray"], n.inputs[1])
    L.new(g.outputs["Backfacing"], d.inputs[0])
    L.new(n.outputs[0], d.inputs[1])
    L.new(d.outputs[0], a.inputs[0])
    L.new(a.outputs[0], x.inputs[0])
    L.new(de, x.inputs[1])
    L.new(t.outputs[0], x.inputs[2])
    L.new(x.outputs[0], sai.inputs["Surface"])


def abrir(saida, versao="cheia", pose=True):
    """Importa o .glb FINAL (o que o jogo recebe) e põe na pose parada."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(saida / (f"{NOME}.glb" if versao == "cheia" else f"{NOME}_leve.glb")))
    uma_face()
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for o in [o for o in bpy.data.objects if o.type == "MESH" and not any(m.type == "ARMATURE" for m in o.modifiers)]:
        o.hide_render = True
    if pose:
        orig = json.loads((saida / "_mat" / f"pose_{versao}.json").read_text())
        with bpy.data.libraries.load(str(saida / ("lacaio_final.blend" if versao == "cheia" else "lacaio_final_leve.blend"))) as (de, para):
            para.objects = [n for n in de.objects if n == NOME]
        a0 = para.objects[0]
        bpy.context.scene.collection.objects.link(a0)
        a0.hide_render = True
        for b in a0.pose.bones:
            b.rotation_mode = "QUATERNION"
            b.matrix_basis = Matrix(orig[b.name])
        bpy.context.view_layer.update()
        # os eixos dos ossos mudam na importação: copia a deformação (descanso -> pose), não a rotação local
        D = {b.name: b.matrix @ a0.data.bones[b.name].matrix_local.inverted() for b in a0.pose.bones}
        for b in sorted(arm.pose.bones, key=lambda b: len(b.parent_recursive)):
            b.matrix = D[b.name] @ arm.data.bones[b.name].matrix_local
            bpy.context.view_layer.update()
        bpy.data.objects.remove(a0, do_unlink=True)
    return arm


def importar_dono(x=0.0):
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(AQUI.parent / "venancio-cardo" / "venancio-cardo.glb"))
    novos = [o for o in bpy.data.objects if o not in antes]
    a = next(o for o in novos if o.type == "ARMATURE")
    for t in list(a.animation_data.nla_tracks) if a.animation_data else []:
        t.mute = True
    ac = next((x for x in bpy.data.actions if x.name.startswith("idle-loop")), None)
    if ac:
        ad = a.animation_data or a.animation_data_create()
        ad.action = ac
        if ad.action_slot is None and ac.slots:
            ad.action_slot = ac.slots[0]
        bpy.context.scene.frame_set(int(ac.frame_range[0]))
    for o in novos:
        if o.type == "MESH" and not any(m.type == "ARMATURE" for m in o.modifiers):
            o.hide_render = True
    for o in novos:
        if o.parent is None:
            o.location.x += x
    bpy.context.view_layer.update()
    return a, novos


def dupla(saida, arq, versao="cheia", px=(1300, 1000), am=64, az=28, el=12, chao=None):
    """O lacaio ao lado do dono, com a mesma luz."""
    abrir(saida, versao)
    importar_dono(-1.15)
    CF.estudio(chao=chao)
    CF.foto(arq, az, el, (-.50, -.05, 1.09), 3.12, px, am)
    sem_pontos(arq)


def sem_pontos(arq, margem=30):
    """Tira os pontos brancos de um pixel só (ruído do Cycles). Limitar a luz no render também os tira, mas apaga o brilho da lâmina."""
    a = np.asarray(Image.open(arq).convert("RGB")).copy()
    q = np.pad(a, ((1, 1), (1, 1), (0, 0)), "edge")
    v = np.stack([q[1 + i:q.shape[0] - 1 + i, 1 + j:q.shape[1] - 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j])
    y = lambda x: x.astype(float).mean(-1)  # noqa: E731
    s = y(a) > y(v).max(0) + margem
    a[s] = np.median(v, 0)[s].astype(np.uint8)
    Image.fromarray(a).save(arq, optimize=True)


def descanso(saida, arq, am=140):
    """tpose.png: a pose de descanso do .glb final. Os painéis dos ombros sobem 70 graus, só na imagem, para mostrar os braços."""
    import pose as PO
    arm = abrir(saida, pose=False)
    if arm.animation_data:
        arm.animation_data_clear()
    PO.zerar(arm)
    CF.estudio()
    for osso, s in (("sec_capa_E", 1), ("sec_capa_D", -1)):
        PO.girar(arm, osso, (0, 1, 0), -70 * s)
    CF.foto(arq, 20, 12, (0, 0, .80), 1.95, am=am)
    sem_pontos(arq)


VISTAS = {  # nome: azimute, elevação, alvo, largura (m)
    "frente": (0, 10, (0, -.05, .78), 1.70), "tresq": (35, 12, (0, -.05, .78), 1.70), "costas": (180, 10, (0, -.05, .78), 1.70), "costasq": (215, 14, (0, -.05, .78), 1.70),
    "cranio": (28, 12, (0, -.17, 1.43), .34), "capa": (-28, 24, (.02, -.10, 1.18), .62), "mao": (20, 18, (-.09, -.22, .83), .34), "lamina": (12, 48, (-.27, -.23, 1.03), .50),
    "pernas": (30, 8, (0, -.02, .38), .80), "topo_c": (0, 52, (0, -.12, 1.30), .75), "costas_capa": (180, 18, (0, .0, 1.15), .72), "pes": (35, 25, (0, -.1, .08), .60)}


def rapida(saida, nomes, arq, versao="cheia", px=560, am=40, forca=.60):
    abrir(saida, versao)
    CF.estudio(forca=forca)
    qs = []
    for n in nomes:
        az, el, alvo, larg = VISTAS[n]
        CF.foto(saida / "_q.png", az, el, alvo, larg, (px, px), am)
        qs.append(Image.open(saida / "_q.png").convert("RGB"))
    T = Image.new("RGB", (px * len(qs), px))
    for i, q in enumerate(qs):
        T.paste(q, (px * i, 0))
    T.save(arq)


def topo(saida, arq, alturas=(100, 64), versoes=("cheia", "leve"), am=96, graus=52, k=4):
    """Leitura do jogo: câmera a 52 graus, piso escuro, ampliada sem suavizar. Última coluna: o Venâncio."""
    fx = {}
    for v in versoes:
        abrir(saida, v)
        CF.estudio(chao="#2A2D38")
        for h in alturas:
            e = 1.07 / h
            t = (int(1.55 / e), int(1.75 / e))
            for i, az in enumerate((0, 90, 180)):
                CF.foto(saida / "_q.png", az, graus, (.16 if az == 90 else 0, -.05, .72), t[0] * e, t, am)
                fx[v, h, i] = Image.open(saida / "_q.png").convert("RGB")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    importar_dono()
    CF.estudio(chao="#2A2D38")
    for h in alturas:
        e = 1.07 / h
        t = (int(1.55 / e), int(1.75 / e))
        CF.foto(saida / "_q.png", 0, graus, (0, -.05, .82), t[0] * e, t, am)
        fx["dono", h] = Image.open(saida / "_q.png").convert("RGB")
    lin = [(v, h) for h in alturas for v in versoes]
    linhas = []
    for v, h in lin:
        q = [fx[v, h, i] for i in range(3)] + [fx["dono", h]]
        L = Image.new("RGB", (sum(a.width for a in q) * k, q[0].height * k + 24), "#15171D")
        ImageDraw.Draw(L).text((8, 6), f"{v}, {h} px de altura, ampliado {k}x sem suavizar: frente, lado, costas e o Venancio na mesma escala", fill="#C8CCD8")
        x = 0
        for a in q:
            L.paste(a.resize((a.width * k, a.height * k), Image.NEAREST), (x, 24))
            x += a.width * k
        linhas.append(L)
    T = Image.new("RGB", (max(a.width for a in linhas), sum(a.height for a in linhas)), "#15171D")
    y = 0
    for a in linhas:
        T.paste(a, (0, y))
        y += a.height
    T.save(arq)


def imagens(saida, am=110):
    """materiais.png (4 vistas e closes), preview.png, tpose.png, com_o_dono.png e leitura_topo.png, em `saida`."""
    abrir(saida, "cheia")
    CF.estudio()
    T = Image.new("RGB", (2080, 2020), "#2A2D38")
    for i, n in enumerate(("frente", "tresq", "costas", "costasq")):
        az, el, alvo, _ = VISTAS[n]
        CF.foto(saida / "_q.png", az, el, alvo, 1.12, (520, 900), am)
        sem_pontos(saida / "_q.png")
        T.paste(Image.open(saida / "_q.png").convert("RGB"), (520 * i, 0))
    for i, n in enumerate(("cranio", "capa", "mao", "lamina")):
        CF.foto(saida / "_q.png", *VISTAS[n], (520, 520), am)
        sem_pontos(saida / "_q.png")
        T.paste(Image.open(saida / "_q.png").convert("RGB"), (520 * i, 900))
    CF.foto(saida / "preview.png", 28, 12, (.05, -.05, .80), 1.85, (900, 900), am)
    sem_pontos(saida / "preview.png")
    abrir(saida, "leve")
    CF.estudio()
    for i, n in enumerate(("frente", "tresq", "costas", "cranio")):
        az, el, alvo, larg = VISTAS[n]
        CF.foto(saida / "_q.png", az, el, alvo, larg, (520, 520), am)
        sem_pontos(saida / "_q.png")
        T.paste(Image.open(saida / "_q.png").convert("RGB"), (520 * i, 1420 + 40))
    d = ImageDraw.Draw(T)
    d.text((10, 8), "CHEIA (atlas 1024)", fill="#C8CCD8")
    d.text((10, 1432), "LEVE (atlas 512)", fill="#C8CCD8")
    T.crop((0, 0, 2080, 1980)).save(saida / "materiais.png", optimize=True)
    descanso(saida, saida / "tpose.png")
    dupla(saida, saida / "com_o_dono.png", am=am)
    topo(saida, saida / "leitura_topo.png")
    (saida / "_q.png").unlink()
