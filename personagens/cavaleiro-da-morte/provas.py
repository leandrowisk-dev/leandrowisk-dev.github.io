"""Provas: poses, folgas medidas e as três imagens para o Diretor.

    python3 personagens/cavaleiro-da-morte/provas.py ver --pose desenho --az 28 [--saida x.png]
    python3 personagens/cavaleiro-da-morte/provas.py folgas
    python3 personagens/cavaleiro-da-morte/provas.py folhas        # renders/cinza_*.jpg
    python3 personagens/cavaleiro-da-morte/provas.py folhas --so malhas bases   # dos .glb entregues
"""
import argparse
import math
import pathlib

import numpy as np

import modelo as M
import esqueleto as E
import montar
import poses
from comum import A3, unit

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

RENDERS = M.AQUI / "renders"
TRAB = M.TRAB


# --------------------------------------------------------------------------
# Cena
# --------------------------------------------------------------------------
def orbita(az, el, d):
    a, e = math.radians(az), math.radians(el)
    return A3(math.sin(a) * math.cos(e) * d, -math.cos(a) * math.cos(e) * d, math.sin(e) * d)


def limpa_cena():
    for c in (bpy.data.objects, bpy.data.meshes, bpy.data.lights, bpy.data.cameras, bpy.data.materials):
        for x in list(c):
            c.remove(x)


def luz(pos, alvo, forca, tam):
    l = bpy.data.lights.new("l", "AREA")
    l.energy, l.size = forca, tam
    o = bpy.data.objects.new("l", l)
    bpy.context.scene.collection.objects.link(o)
    o.location = Vector(pos)
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def luzes(az, k=1.0):
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o, do_unlink=True)
    al = A3(0, 0, 1.2)
    luz(al + orbita(az - 48, 42, 4.6), al, 330 * k, 1.3)                # chave
    luz(al + orbita(az + 65, 12, 5.0), al, 75 * k, 2.4)                 # enchimento
    luz(al + orbita(az + 160, 38, 4.6), al, 330 * k, 1.4)               # contra
    luz(al + orbita(az + 5, -4, 5.0), al, 45 * k, 1.8)


def cena(partes, nome, arma=False, chao=True, esq=None, extra=None, liso=False):
    """Monta o cinzento na pose. extra(esq): mexe mais depois da pose (cabeça)."""
    limpa_cena()
    e = esq or E.Esqueleto()
    e.zera()
    poses.POSES[nome](e)
    if extra:
        extra(e)
    mats = e.matrizes()
    mt = montar.lisos() if liso else montar.materiais()
    zmin = 0
    Vs = {p.nome: montar.deforma(p, mats) for p in partes}
    if nome in ("queda",):
        zmin = min(V[:, 2].min() for k, V in Vs.items() if k != "manta")
    for p in partes:
        montar.objeto(p, mt[p.cor], Vs[p.nome] - [0, 0, zmin], montar.deforma_n(p, mats))
    if arma and nome in poses.HASTE:
        a, b = poses.HASTE[nome]
        bpy.ops.mesh.primitive_cylinder_add(radius=.018, depth=float(np.linalg.norm(b - a)), location=(a + b) / 2, vertices=12)
        o = bpy.context.object
        o.rotation_euler = Vector(b - a).to_track_quat("Z", "Y").to_euler()
        o.data.materials.append(mt["couro"])
    if chao:
        me = bpy.data.meshes.new("chao")
        s = 60
        me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
        o = bpy.data.objects.new("chao", me)
        bpy.context.scene.collection.objects.link(o)
        m = bpy.data.materials.new("chao")
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.035, .036, .04, 1)
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .95
        me.materials.append(m)
    w = bpy.data.worlds.get("mundo") or bpy.data.worlds.new("mundo")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    if "raio" not in nt.nodes:                                        # a câmera vê o fundo escuro; a figura recebe a luz do ambiente
        r = nt.nodes.new("ShaderNodeLightPath")
        r.name = "raio"
        m = nt.nodes.new("ShaderNodeMix")
        m.data_type = "RGBA"
        m.inputs[6].default_value, m.inputs[7].default_value = (.07, .075, .085, 1), (.010, .011, .014, 1)
        nt.links.new(r.outputs["Is Camera Ray"], m.inputs[0])
        nt.links.new(m.outputs[2], nt.nodes["Background"].inputs[0])
        nt.nodes["Background"].inputs[1].default_value = 1.6
    return e, Vs


def camera(pos, alvo, fov=None, escala=None):
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o, do_unlink=True)
    c = bpy.data.cameras.new("c")
    c.clip_end = 60
    if escala:
        c.type, c.ortho_scale = "ORTHO", escala
    else:
        c.angle = math.radians(fov)
    o = bpy.data.objects.new("c", c)
    bpy.context.scene.collection.objects.link(o)
    o.location = Vector(pos)
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o


def render(arq, px, am=20, borda=None, transparente=False):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device, s.cycles.samples = "CPU", am
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 3
    s.render.threads_mode, s.render.threads = "FIXED", 3
    s.render.resolution_x, s.render.resolution_y = px
    s.render.resolution_percentage = 100
    s.render.film_transparent = transparente
    s.view_settings.view_transform = "AgX"
    s.view_settings.exposure = .15
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.render.use_border = s.render.use_crop_to_border = bool(borda)
    if borda:
        s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = borda
    s.render.image_settings.file_format = "PNG"
    s.render.filepath = str(arq)
    s.render.use_file_extension = True
    bpy.ops.render.render(write_still=True)
    return arq


def ver(partes, pose, az, el=8, alvo=(0, 0, 1.08), escala=2.5, px=(700, 900), am=16, saida=None, arma=False, extra=None, nova=True, fov=None, d=8, liso=False):
    if nova:
        cena(partes, pose, arma, extra=extra, liso=liso)
    luzes(az)
    al = A3(*alvo)
    camera(al + orbita(az, el, d), al, fov=fov, escala=None if fov else escala)
    return render(saida, px, am)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("que", choices=["ver", "folgas", "folhas"])
    a.add_argument("--pose", default="descanso")
    a.add_argument("--az", type=float, nargs="+", default=[0])
    a.add_argument("--el", type=float, default=8)
    a.add_argument("--alvo", type=float, nargs=3, default=(0, 0, 1.08))
    a.add_argument("--escala", type=float, default=2.5)
    a.add_argument("--px", type=int, nargs=2, default=(700, 900))
    a.add_argument("--am", type=int, default=16)
    a.add_argument("--encaixes", nargs="*")
    a.add_argument("--sem", nargs="*", default=[])
    a.add_argument("--saida", default=str(TRAB / "ver.png"))
    a.add_argument("--so", nargs="*")
    a.add_argument("--liso", action="store_true")
    a.add_argument("--versao", default="cheia")
    a.add_argument("--vazios", nargs="*", default=[])
    a = a.parse_args()
    if a.que == "ver":
        from PIL import Image
        ps = [p for q in a.encaixes or () for p in M.ler(q, a.versao) if not any(p.nome.startswith(x) for x in a.sem)] if a.encaixes else [p for p in M.tudo(a.versao, a.vazios) if not any(p.nome.startswith(x) for x in a.sem)]
        ims = []
        for i, z in enumerate(a.az):
            ver(ps, a.pose, z, a.el, a.alvo, a.escala, a.px, a.am, TRAB / f"_v{i}.png", nova=i == 0, arma=True, liso=a.liso)
            ims.append(Image.open(TRAB / f"_v{i}.png").convert("RGB"))
        W = Image.new("RGB", (sum(x.width for x in ims), ims[0].height))
        x = 0
        for im in ims:
            W.paste(im, (x, 0))
            x += im.width
        W.save(a.saida)
    else:
        import provas_folhas
        getattr(provas_folhas, a.que)(a.so)
