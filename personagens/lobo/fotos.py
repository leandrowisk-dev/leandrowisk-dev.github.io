"""As imagens de prova do lobo: vistas, dobras e o tamanho do jogo ao lado de quem já existe."""
from __future__ import annotations

import math
import pathlib
import tempfile

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw

from animais import saida
from camponeses.comum import vista as VI

from . import poses

RAIZ = pathlib.Path(__file__).resolve().parents[2]
CHAO = "#4A4B45"
CAMERA, CAMPO, LONGE = 42., 32., 14.                         # a câmera do jogo: graus abaixo da horizontal, campo vertical e distância em metros
VISTAS = [("frente", 0, 4, (0, -.10, .40), 1.05), ("45 graus", 40, 10, (0, -.14, .40), 1.35), ("lado", 90, 3, (0, -.12, .40), 1.40), ("costas", 180, 4, (0, -.10, .40), 1.05),
          ("costas, 45", 145, 12, (0, -.10, .40), 1.35), ("42 graus, frente", 0, 42, (0, -.15, .38), 1.25), ("42 graus, 45", 45, 42, (0, -.15, .38), 1.40), ("42 graus, lado", 90, 42, (0, -.15, .38), 1.40)]
CARA = [("cara, frente", 0, 6, (0, -.60, .60), .44), ("cara, 45", 42, 8, (0, -.60, .60), .44), ("cara, lado", 90, 0, (0, -.58, .60), .46), ("ombro e braço", 70, 6, (0, -.30, .42), .80), ("coxa e cauda", 125, 8, (0, .28, .42), .80)]


def _texto(im, t, x=8, y=6, tam=15):
    ImageDraw.Draw(im).text((x, y), t, fill="#D8DAE0", font=VI._fonte(tam))
    return im


def _foto(az, el, alvo, larg, px, am):
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t) / "a.png"
        VI.foto(f, az, el, alvo, larg, px, am, limpo=True)
        return Image.open(f).convert("RGB")


def _junta(I, n):
    w, h = I[0].size
    T = Image.new("RGB", (w * n, h * math.ceil(len(I) / n)), "#15171D")
    for i, a in enumerate(I):
        T.paste(a, (i % n * w, i // n * h))
    return T


def perspectiva(f, alvo, px=(1280, 720), am=32):
    """Uma foto com a câmera do jogo."""
    s = bpy.context.scene
    c = bpy.data.cameras.new("_jogo")
    c.sensor_fit, c.angle = "VERTICAL", math.radians(CAMPO)
    o = bpy.data.objects.new("_jogo", c)
    s.collection.objects.link(o)
    e = math.radians(CAMERA)
    d = Vector((0, -math.cos(e), math.sin(e)))
    o.location, o.rotation_euler = Vector(alvo) + d * LONGE, d.to_track_quat("Z", "Y").to_euler()
    s.camera = o
    r = s.render
    r.engine, r.threads_mode, r.threads = "CYCLES", "FIXED", 2
    s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "CPU", am, True
    r.resolution_x, r.resolution_y, r.filepath = *px, str(f)
    r.image_settings.file_format = "PNG"
    s.view_settings.view_transform, s.view_settings.look = "Standard", "None"
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(o, do_unlink=True)


def vistas(ob, arm, M, caminho, px=(560, 460), am=20):
    saida.posar(arm, poses.parada(M["oss"]))
    I = [_texto(_foto(*v[1:], px, am), v[0]) for v in VISTAS]
    I.append(_texto(_cinza(ob, lambda: _foto(*VISTAS[1][1:], px, am)), "forma, sem pintura"))
    I += [_texto(_foto(*v[1:], px, am), v[0]) for v in CARA[:3]]
    _junta(I, 4).save(caminho)


def _cinza(ob, f):
    m = bpy.data.materials.new("_cinza")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.28, .27, .25, 1), .9
    a = ob.data.materials[0]
    ob.data.materials[0] = m
    im = f()
    ob.data.materials[0] = a
    return im


def dobras(ob, arm, M, caminho, px=(520, 400), am=14):
    I = []
    for n, f in poses.POSES.items():
        if n == "parada":
            continue
        p = f(M["oss"])
        saida.posar(arm, p)
        Q = p.pele(M["V"], M["W"]) / 1000
        c = (Q.min(0) + Q.max(0)) / 2
        c = (0 if n != "deitado" else c[0], c[1], max(c[2], .30))
        I += [_texto(_foto(az, el, c, 1.68, px, am), n.replace("_", " ") + t) for az, el, t in ((90, 4, ""), (-50, 14, ", outro lado"), (40, 42, ", 42 graus"))]
    _junta(I, 6 if len(I) > 12 else 3).save(caminho)


def _ator(slug, x, vira, versao=""):
    """Um vizinho já pronto, no primeiro quadro da `idle-loop`."""
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(RAIZ / "personagens" / slug / f"{slug}{versao}.glb"))
    novos = [o for o in bpy.data.objects if o not in antes]
    arm = next(o for o in novos if o.type == "ARMATURE")
    for b in {pb.custom_shape for pb in arm.pose.bones if pb.custom_shape}:
        b.hide_render = True
    a = [a for a in bpy.data.actions if a.name.startswith("idle-loop")][-1]
    arm.animation_data_create()
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    arm.animation_data.action = a
    if len(a.slots):
        arm.animation_data.action_slot = a.slots[0]
    bpy.context.scene.frame_set(int(a.frame_range[0]))
    r = arm
    while r.parent:
        r = r.parent
    r.location.x += x
    r.rotation_mode = "XYZ"
    r.rotation_euler.z += math.radians(vira)


def jogo(ob, arm, M, caminho):
    """Na câmera do jogo (42 graus, 32 de campo, 14 m, 720 linhas): cinco lobos com o Lacaio e o Soeiro; em baixo, ao tamanho real, em cor e em cinza."""
    P = [("parada", -1.75, .55, 0), ("parada", -.55, .75, 45), ("trote", 2.35, 1.0, 90), ("bote_encolhido", -1.55, -1.05, 60), ("parada", .95, -1.15, 180), ("uivo", 2.5, -.75, -40)]
    cop = []
    for n, x, y, v in P:
        saida.posar(arm, poses.POSES[n](M["oss"]))
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        o = bpy.data.objects.new("_copia", me)
        o.location, o.rotation_euler = (x, y, 0), (0, 0, math.radians(v))
        bpy.context.scene.collection.objects.link(o)
        cop.append(o)
    ob.hide_render = True
    _ator("lacaio-do-ermo", .35, 0)
    _ator("soeiro-nogueira", 1.25, 0)
    f = pathlib.Path(caminho)
    perspectiva(f, (.35, -.1, .45))
    im = Image.open(f).convert("RGB")
    c = im.crop((225, 175, 1055, 565))
    T = Image.new("RGB", (1660, 780 + 400), "#15171D")
    T.paste(c.resize((1660, 780), Image.LANCZOS), (0, 0))
    T.paste(c, (0, 790))
    T.paste(c.convert("L").convert("RGB"), (830, 790))
    _texto(T, "câmera do jogo (42 graus, 11 mm por pixel), ampliada 2 vezes")
    _texto(T, "tamanho real a 720 linhas", 8, 796)
    T.save(f)
    ob.hide_render = False
    for o in cop:
        bpy.data.objects.remove(o, do_unlink=True)


def tirar(ob, arm, M, versao, pasta):
    VI.estudio(chao=CHAO)
    if versao == "leve":
        vistas(ob, arm, M, pasta / "vistas.png")
        dobras(ob, arm, M, pasta / "rig_teste.png")
        jogo(ob, arm, M, pasta / "tamanho_jogo.png")
    else:
        saida.posar(arm, poses.parada(M["oss"]))
        VI.foto(pasta / "preview.png", 48, 14, (0, -.14, .37), 1.42, (1400, 1050), 64, limpo=True)


_ = np
