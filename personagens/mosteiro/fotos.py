"""Imagens da gente do mosteiro, a partir dos .glb finais. Usado por `modelo.py imagens`."""
import math
import pathlib
import tempfile

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw

import conferir as CF
import montagem as MO
import poses as PO

AQUI = pathlib.Path(__file__).resolve().parent
A = PO.A
_POSES = {}


def pose_de(quem, nome, capa=None):
    if (quem, nome) not in _POSES:
        _POSES[quem, nome] = PO.Pessoa(quem).pose(nome)[0]
    return _POSES[quem, nome]


def cena(chao="#3A3E48", fundo="#4A4E5A"):
    """A mesma luz, chão e reflexo das imagens do lacaio."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    CF.estudio(fundo=fundo, forca=.8, chao=chao)
    nt = bpy.data.materials["_chao"].node_tree
    ch, g = nt.nodes.new("ShaderNodeTexChecker"), nt.nodes.new("ShaderNodeNewGeometry")
    a = CF._lin(chao)
    ch.inputs["Color1"].default_value, ch.inputs["Color2"].default_value, ch.inputs["Scale"].default_value = (*a, 1), (*[x * .82 for x in a], 1), 4
    mp = nt.nodes.new("ShaderNodeVectorMath")
    mp.operation, mp.inputs[1].default_value = "ADD", (.003, .003, .007)
    nt.links.new(g.outputs["Position"], mp.inputs[0])
    nt.links.new(mp.outputs[0], ch.inputs["Vector"])
    nt.links.new(ch.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    A._reflexo()


def _uma_face(m):
    """O jogo só desenha a frente das faces (doubleSided falso). A mesma regra de `vitrine.uma_face` do lacaio: a câmara não vê as costas,
    e só faz sombra a face virada para a luz (o raio de sombra parte de trás dela, por isso a conta inverte)."""
    N, L = m.node_tree.nodes, m.node_tree.links
    sai = next((x for x in N if x.type == "OUTPUT_MATERIAL"), None)
    if sai is None or not sai.inputs["Surface"].links:
        return
    de = sai.inputs["Surface"].links[0].from_socket
    g, c, e, t, x = (N.new("ShaderNode" + k) for k in ("NewGeometry", "LightPath", "Math", "BsdfTransparent", "MixShader"))
    e.operation = "COMPARE"                                   # transparente quando "costas" é igual a "raio da câmara"
    e.inputs[2].default_value = .5
    L.new(g.outputs["Backfacing"], e.inputs[0])
    L.new(c.outputs["Is Camera Ray"], e.inputs[1])
    L.new(e.outputs[0], x.inputs[0])
    L.new(de, x.inputs[1])
    L.new(t.outputs[0], x.inputs[2])
    L.new(x.outputs[0], sai.inputs["Surface"])


def por(arq, M=None, x=0.0, y=0.0, gira=0.0, malha=None):
    """Importa um .glb e o põe na pose `M` (descanso -> pose). Devolve o esqueleto."""
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(arq))
    novos = [o for o in bpy.data.objects if o not in antes]
    arm = next(o for o in novos if o.type == "ARMATURE")
    for o in novos:
        if o.type == "MESH" and (not any(m.type == "ARMATURE" for m in o.modifiers) or malha and o.name.split(".")[0] != malha):
            o.hide_render = True
    for m in {s.material for o in novos if o.type == "MESH" for s in o.material_slots if s.material}:
        _uma_face(m)
    ad = arm.animation_data
    if ad:
        ad.action = None
        for t in list(ad.nla_tracks):
            ad.nla_tracks.remove(t)
    if M is not None:
        rest = {b.name: np.array(b.matrix_local) for b in arm.data.bones}
        for b in arm.pose.bones:
            p, n = b.bone.parent, b.name
            W = M[n][0] @ rest[n]
            b.rotation_mode = "QUATERNION"
            rel = rest[n] if p is None else np.linalg.inv(rest[p.name]) @ rest[n]
            pai = np.eye(4) if p is None else M[p.name][0] @ rest[p.name]
            b.matrix_basis = Matrix((np.linalg.inv(pai @ rel) @ W).tolist())
    arm.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(gira), 4, "Z") @ arm.matrix_world
    bpy.context.view_layer.update()
    return arm


def lacaio(x=0.0, versao="leve", gira=0.0):
    M = PO.N.poses_do_glb(PO.N.GLB[versao], "idle-loop")
    return por(PO.N.GLB[versao], {k: v[:1] for k, v in M.items()}, x, gira=gira)


def foto(az, el, alvo, larg, px, am, limpa=False):
    """Câmera sem perspectiva. `limpa` tira o grão com o filtro do Cycles: só nas imagens grandes."""
    s, r = bpy.context.scene, bpy.context.scene.render
    c = bpy.data.cameras.new("_cam")
    c.type, c.clip_end, c.ortho_scale = "ORTHO", 60, larg * max(1.0, px[1] / px[0])
    o = bpy.data.objects.new("_cam", c)
    s.collection.objects.link(o)
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    o.location, o.rotation_euler = Vector(alvo) + d * 8, d.to_track_quat("Z", "Y").to_euler()
    s.camera = o
    r.engine, r.threads_mode, r.threads = "CYCLES", "FIXED", 2
    s.cycles.device, s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = "CPU", am, limpa, 4
    s.cycles.transparent_max_bounces = 64
    r.resolution_x, r.resolution_y = px
    r.image_settings.file_format = "PNG"
    s.view_settings.view_transform, s.view_settings.look = "Standard", "None"
    with tempfile.TemporaryDirectory() as t:
        r.filepath = str(pathlib.Path(t) / "q.png")
        bpy.ops.render.render(write_still=True)
        im = Image.open(r.filepath).convert("RGB").copy()
    bpy.data.objects.remove(o, do_unlink=True)
    return im


def tamanho_jogo(saida, versao="leve", am=48, poses="parado"):
    """42°, sem perspectiva. Em cima, 11 mm por pixel (o jogo), ampliado 2x; embaixo, o lacaio com 64 px de altura."""
    ordem = [("lacaio", None)] + [(q, poses) for q in MO.NOMES]
    linhas = []
    for mm, zoom, t in ((11, 2, "11 mm por pixel, ampliado 2x"), (19.5, 3, "lacaio com 64 px de altura, ampliado 3x")):
        w, h = round(1640 / mm), round(1880 / mm)
        for az, nome in ((0, "frente"), (-90, "lado"), (180, "costas")):
            fila = []
            for q, p in ordem:
                cena()
                if q == "lacaio":
                    lacaio(0, versao)
                else:
                    por(MO.arquivo(q, versao), pose_de(q, p))
                fila.append(foto(az, 42, (0, -.08, .86), max(w, h) * mm / 1000 * (w / max(w, h)), (w, h), am).resize((w * zoom, h * zoom), Image.NEAREST))
            linhas.append((fila, f"{nome}, {t}"))
    W = max(sum(i.width for i in f) for f, _ in linhas)
    O = Image.new("RGB", (W, sum(f[0].height + 22 for f, _ in linhas)), (30, 32, 40))
    d, y = ImageDraw.Draw(O), 0
    for f, t in linhas:
        x = 0
        for i, (q, _) in zip(f, ordem):
            O.paste(i, (x, y + 22))
            d.text((x + 6, y + 5), f"{q}   {t if x == 0 else ''}", fill=(235, 235, 220))
            x += i.width
        y += f[0].height + 22
    O.save(saida, optimize=True)


def lado_a_lado(saida, versao="cheia", am=96, px=620, el=14, poses="parado", linhas=((22, "frente"), (202, "costas")), alt=2.27, z=1.0):
    out = []
    for az, _ in linhas:
        for q in MO.NOMES:
            cena(fundo="#3A3E49")
            por(MO.arquivo(q, versao), pose_de(q, poses))
            out.append(foto(az, el, (0, -.08, z), alt * .74, (round(px * .74), px), am, True))
    w, h = out[0].size
    O = Image.new("RGB", (w * 3, h * len(linhas)))
    for i, x in enumerate(out):
        O.paste(x, (i % 3 * w, i // 3 * h))
    O.save(saida, optimize=True)
