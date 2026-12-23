"""Luz de estúdio, fotos e folhas de imagens dos camponeses."""
from __future__ import annotations

import math
import pathlib

import bpy
import numpy as np
from mathutils import Vector

import blender_lib as bl


def estudio(fundo="#2A2D38", forca=.36, chao=None, ganho=.52):
    """Principal quente de frente-esquerda-alto, preenchimento, duas contraluzes frias e um ambiente com
    painéis claros e vãos escuros (o metal precisa deles)."""
    s = bpy.context.scene
    w = bpy.data.worlds.new("estudio")
    w.use_nodes = True
    s.world = w
    nt = w.node_tree
    N, L = nt.nodes, nt.links
    bg = N["Background"]
    lin_ = lambda h: bl.hex_para_linear(h)[:3]  # noqa: E731
    # painéis: onda na direção do reflexo
    tc, sx = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sx.inputs[0])
    at = N.new("ShaderNodeMath")
    at.operation = "ARCTAN2"
    L.new(sx.outputs[0], at.inputs[0])
    L.new(sx.outputs[1], at.inputs[1])
    m1 = N.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    m1.inputs[1].default_value = 3
    L.new(at.outputs[0], m1.inputs[0])
    sn = N.new("ShaderNodeMath")
    sn.operation = "SINE"
    L.new(m1.outputs[0], sn.inputs[0])
    rp = N.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = .52, .72
    rp.color_ramp.elements[0].color = (.16, .17, .20, 1)
    rp.color_ramp.elements[1].color = (2.6, 2.55, 2.5, 1)
    sc = N.new("ShaderNodeMapRange")
    sc.inputs[1].default_value, sc.inputs[2].default_value = -1, 1
    L.new(sn.outputs[0], sc.inputs[0])
    L.new(sc.outputs[0], rp.inputs[0])
    lp, mx = N.new("ShaderNodeLightPath"), N.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    c = [i for i in mx.inputs if i.type == "RGBA"]
    c[0].default_value = (*[x * forca for x in lin_("#DFE6FF")], 1)
    L.new(rp.outputs[0], c[1])
    L.new(lp.outputs["Is Glossy Ray"], mx.inputs["Factor"])
    m2 = N.new("ShaderNodeMix")
    m2.data_type = "RGBA"
    d = [i for i in m2.inputs if i.type == "RGBA"]
    o1, o2 = (next(o for o in m.outputs if o.type == "RGBA") for m in (mx, m2))
    L.new(o1, d[0])
    d[1].default_value = (*lin_(fundo), 1)
    L.new(lp.outputs["Is Camera Ray"], m2.inputs["Factor"])
    L.new(o2, bg.inputs[0])
    out = []
    for rot, e, cor in (((50, 0, -40), 4.2, "#FFF1DD"), ((62, 0, 55), .9, "#DFE6FF"), ((-55, 0, 25), 2.6, "#DFE6FF"), ((-60, 0, -35), 1.4, "#DFE6FF")):
        l_ = bpy.data.lights.new("_luz", "SUN")
        l_.energy, l_.color, l_.angle = e * ganho, lin_(cor), .06
        o = bpy.data.objects.new("_luz", l_)
        o.rotation_euler = [math.radians(x) for x in rot]
        s.collection.objects.link(o)
        out.append(o)
    if chao:
        me = bpy.data.meshes.new("_chao")
        me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)])
        o = bpy.data.objects.new("_chao", me)
        m = bpy.data.materials.new("_chao")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*lin_(chao), 1)
        b.inputs["Roughness"].default_value = .95
        b.inputs["Specular IOR Level"].default_value = .1
        me.materials.append(m)
        s.collection.objects.link(o)
        out.append(o)
    return out


def uma_face(ob):
    """O jogo só desenha a face da frente: no Cycles, a de costas fica transparente para a câmera."""
    for m in ob.data.materials:
        N, L = m.node_tree.nodes, m.node_tree.links
        if "_uf" in N:
            continue
        sai = next(x for x in N if x.type == "OUTPUT_MATERIAL")
        de = sai.inputs["Surface"].links[0].from_socket
        g, t, x, lp, mu = (N.new(k) for k in ("ShaderNodeNewGeometry", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeLightPath", "ShaderNodeMath"))
        x.name = "_uf"
        mu.operation = "MULTIPLY"
        L.new(g.outputs["Backfacing"], mu.inputs[0])
        L.new(lp.outputs["Is Camera Ray"], mu.inputs[1])
        L.new(mu.outputs[0], x.inputs[0])
        L.new(de, x.inputs[1])
        L.new(t.outputs[0], x.inputs[2])
        L.new(x.outputs[0], sai.inputs["Surface"])


def foto(caminho, az, el, alvo, larg, px=(800, 800), am=48, limpo=False):
    s = bpy.context.scene
    c = bpy.data.cameras.new("_cam")
    c.type, c.clip_end = "ORTHO", 60
    o = bpy.data.objects.new("_cam", c)
    s.collection.objects.link(o)
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    o.location, o.rotation_euler = Vector(alvo) + d * 8, d.to_track_quat("Z", "Y").to_euler()
    c.ortho_scale = larg * max(1.0, px[1] / px[0])
    s.camera = o
    r = s.render
    r.engine = "CYCLES"
    r.threads_mode, r.threads = "FIXED", 2
    s.cycles.device, s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = "CPU", am, limpo, 4
    s.cycles.sample_clamp_indirect = 2
    r.resolution_x, r.resolution_y = px
    r.image_settings.file_format = "PNG"
    s.view_settings.view_transform, s.view_settings.look = "Standard", "None"
    for m in ("filename", "date", "time", "render_time", "camera", "scene", "frame", "hostname", "memory"):
        if hasattr(r, "use_stamp_" + m):
            setattr(r, "use_stamp_" + m, False)
    r.filepath = str(caminho)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(o, do_unlink=True)


def _fonte(tam=15):
    from PIL import ImageFont
    import glob
    f = sorted(glob.glob("/usr/share/fonts/**/DejaVuSans.ttf", recursive=True) + glob.glob("/usr/share/fonts/**/LiberationSans-Regular.ttf", recursive=True))
    return ImageFont.truetype(f[0], tam) if f else ImageFont.load_default()


def folha(vistas, saida, px=(600, 800), am=40, colunas=None, titulos=None):
    """vistas: [(az, el, alvo, largura)]. Junta tudo numa imagem."""
    import tempfile
    from PIL import Image, ImageDraw
    tmp = pathlib.Path(tempfile.mkdtemp())
    I = []
    for i, (az, el, al, la) in enumerate(vistas):
        foto(tmp / f"{i}.png", az, el, al, la, px, am)
        I.append(Image.open(tmp / f"{i}.png").convert("RGB"))
    n = colunas or len(I)
    T = Image.new("RGB", (px[0] * n, px[1] * math.ceil(len(I) / n)), "#15171D")
    d = ImageDraw.Draw(T)
    for i, im in enumerate(I):
        x, y = i % n * px[0], i // n * px[1]
        T.paste(im, (x, y))
        if titulos:
            d.text((x + 10, y + 8), titulos[i], fill="#C8CCD8", font=_fonte())
    T.save(saida)
    return T


def limpar_luz(luz):
    for o in luz:
        bpy.data.objects.remove(o, do_unlink=True)


_ = np
