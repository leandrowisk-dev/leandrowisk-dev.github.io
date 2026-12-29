"""Imagens de prova, tiradas dos `.glb` entregues e postos em pose pelo esqueleto.

    python3 provas.py ver --pose desenho --az 33 [--versao leve] [--alvo x y z] [--escala m] [--saida x.png]
    python3 provas.py forma            renders/forma.png
    python3 provas.py prova            renders/forma_prova.jpg
"""
import argparse
import math

import numpy as np

import modelo as M
import esqueleto as E
import poses
from esqueleto import A3, giro

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

RENDERS, TRAB = M.AQUI / "renders", M.TRAB


def orbita(az, el, d):
    a, e = math.radians(az), math.radians(el)
    return A3(math.sin(a) * math.cos(e) * d, -math.cos(a) * math.cos(e) * d, math.sin(e) * d)


def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w = bpy.data.worlds.new("mundo")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    r, m = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMix")      # a câmera vê o fundo; a figura recebe a luz
    m.data_type = "RGBA"
    m.inputs[6].default_value, m.inputs[7].default_value = (.085, .09, .10, 1), (.075, .080, .090, 1)
    nt.links.new(r.outputs["Is Camera Ray"], m.inputs[0])
    nt.links.new(m.outputs[2], nt.nodes["Background"].inputs[0])


def poe(pose, versao="cheia", lugar=(0, 0, 0), roda=0, arquivo=None, extra=None):
    """Traz o `.glb` e põe-no na pose."""
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(arquivo or M.AQUI / f"{M.NOME[versao]}.glb"))
    novos = [o for o in bpy.data.objects if o not in antes]
    arm = next(o for o in novos if o.type == "ARMATURE")
    ma = next(o for o in novos if o.type == "MESH" and o.find_armature() is arm)
    for o in novos:
        if o not in (arm, ma):
            bpy.data.objects.remove(o)
    e = E.Esqueleto()
    e.zera()
    (poses.POSES[pose] if isinstance(pose, str) else pose)(e)
    if extra:
        extra(e)
    D = {(k if k.startswith("sec_") else E.P + k): m for k, m in e.matrizes().items()}
    MA = np.array(arm.matrix_world)
    rest = {b.name: MA @ np.array(b.matrix_local) for b in arm.data.bones}
    P = {n: D[n] @ rest[n] for n in rest}
    for b in arm.data.bones:
        n = b.name
        if b.parent:
            q = b.parent.name
            X = np.linalg.inv(np.linalg.inv(rest[q]) @ rest[n]) @ np.linalg.inv(P[q]) @ P[n]
        else:
            X = np.linalg.inv(rest[n]) @ P[n]
        arm.pose.bones[n].rotation_mode = "QUATERNION"
        arm.pose.bones[n].matrix_basis = Matrix(X.tolist())
    G = np.eye(4)
    G[:3, :3], G[:3, 3] = giro((0, 0, 1), roda), lugar
    arm.matrix_world = Matrix((G @ MA).tolist())
    bpy.context.view_layer.update()
    return ma, arm, e


def malha(ma):
    """(V no mundo, F, matéria de cada vértice não existe: uma malha só)."""
    o = ma.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = o.data
    V = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", V)
    W = np.array(o.matrix_world)
    me.calc_loop_triangles()
    F = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", F)
    return V.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3], F.reshape(-1, 3)


def chao(cinza=.045):
    me = bpy.data.meshes.new("chao")
    s = 60
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("chao", me)
    bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new("chao")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (cinza, cinza, cinza * 1.08, 1), .95
    me.materials.append(m)


def luz(pos, alvo, forca, tam):
    l = bpy.data.lights.new("l", "AREA")
    l.energy, l.size = forca, tam
    o = bpy.data.objects.new("l", l)
    bpy.context.scene.collection.objects.link(o)
    o.location = Vector(pos)
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()


def luzes(az, al=(0, 0, 1.1), k=1.0, limpa_=True):
    if limpa_:
        for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
            bpy.data.objects.remove(o, do_unlink=True)
    al = A3(*al)
    luz(al + orbita(az - 50, 40, 4.4), al, 270 * k, .8)                 # chave
    luz(al + orbita(az + 60, 10, 5.0), al, 38 * k, 2.6)                 # enchimento
    luz(al + orbita(az + 158, 34, 4.4), al, 330 * k, 1.2)               # contra
    luz(al + orbita(az - 125, 20, 4.8), al, 110 * k, 1.2)


def camera(pos, alvo, fov=None, escala=None):
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o, do_unlink=True)
    c = bpy.data.cameras.new("c")
    if escala:
        c.type, c.ortho_scale = "ORTHO", escala
    else:
        c.angle = math.radians(fov)
    o = bpy.data.objects.new("c", c)
    bpy.context.scene.collection.objects.link(o)
    o.location = Vector(pos)
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o


def render(arq, px, am=20, exp=0.0):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device, s.cycles.samples = "CPU", am
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 3
    s.render.threads_mode, s.render.threads = "FIXED", 3
    s.render.resolution_x, s.render.resolution_y = px
    s.render.resolution_percentage = 100
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = "AgX", "AgX - Medium High Contrast", exp
    s.render.image_settings.file_format = "PNG"
    s.render.filepath = str(arq)
    bpy.ops.render.render(write_still=True)
    from PIL import Image
    return Image.open(arq).convert("RGB")


def cola(ims, saida, colunas=None, fundo=(24, 25, 28)):
    from PIL import Image
    n = colunas or len(ims)
    filas = [ims[i:i + n] for i in range(0, len(ims), n)]
    W = Image.new("RGB", (max(sum(i.width for i in f) for f in filas), sum(max(i.height for i in f) for f in filas)), fundo)
    y = 0
    for f in filas:
        x = 0
        for i in f:
            W.paste(i, (x, y))
            x += i.width
        y += max(i.height for i in f)
    if saida:
        W.save(saida, quality=90)
    return W


def ver(a):
    limpa()
    poe(a.pose, a.versao, arquivo=a.arquivo)
    chao()
    ims = []
    for z in a.az:
        luzes(z)
        al = A3(*a.alvo)
        camera(al + orbita(z, a.el, 9.5), al, escala=a.escala)
        ims.append(render(TRAB / "_v.png", a.px, a.am))
    cola(ims, a.saida)


AZ, EL, AFASTA = 33, 11, -1.50


def forma(px=(2300, 1800), am=64, saida=None):
    """A mesma câmara e a mesma pose da imagem aprovada: frente três quartos grande, costas mais longe."""
    limpa()
    d, f = unit2(AZ)
    poe("desenho", lugar=(0, 0, 0))
    poe("desenho", lugar=d * AFASTA + f * 3.1, roda=180 + 12)
    chao()
    luzes(AZ)
    p = d * AFASTA + f * 3.1
    luzes(AZ, p + [0, 0, 1.1], .8, False)
    al = d * -.18 + A3(0, 0, .955)
    camera(al + orbita(AZ, EL, 9.5), al, fov=18.2)
    return render(saida or RENDERS / "forma.png", px, am)


def unit2(az):
    """(direita da câmara, para longe da câmara) no chão."""
    a = math.radians(az)
    return A3(math.cos(a), math.sin(a), 0), A3(-math.sin(a), math.cos(a), 0)


def prova():
    from PIL import Image, ImageDraw
    H = 900
    a = Image.open(RENDERS / "forma.png").convert("RGB")
    b = Image.open(M.AQUI / "conceitos" / "proposta_3b.png").convert("RGB")
    larg = H * a.width // a.height
    linhas = [cola([b.resize((larg, H), Image.LANCZOS), a.resize((larg, H), Image.LANCZOS)], None)]
    t = linhas[0].width
    # leve à câmara do jogo, e em 64 px
    limpa()
    poe("desenho", "leve")
    chao()
    ims, mini = [], []
    for z in (AZ, AZ + 180):
        luzes(z, k=1.0)
        al = A3(0, 0, .92)
        camera(al + orbita(z, 42, 14), al, fov=11.0)
        ims.append(render(TRAB / "_p.png", (t // 5, 660), 32))
        c = ims[-1]
        m = c.crop((c.width // 2 - 205, 155, c.width // 2 + 205, 565)).resize((64, 64), Image.LANCZOS)
        mini.append(m)
    M_ = Image.new("RGB", (t // 5, 660), (24, 25, 28))
    for i, m in enumerate(mini):
        M_.paste(m, (30, 40 + i * 330))
        M_.paste(m.resize((64 * 4, 64 * 4), Image.NEAREST), (110, 40 + i * 330))
    # a cheia na mesma câmara
    limpa()
    poe("desenho", "cheia")
    chao()
    for z in (AZ, AZ + 180):
        luzes(z)
        camera(A3(0, 0, .92) + orbita(z, 42, 14), A3(0, 0, .92), fov=11.0)
        ims.append(render(TRAB / "_p.png", (t // 5, 660), 32))
    linhas.append(cola(ims + [M_], None))
    # de perto
    ma, _, e = poe_so("desenho")
    pr = e.leva("RightHand", e.h0("RightHand") + A3(-.09, 0, 0))
    cab = e.leva("Head", A3(0, -.09, 1.625))
    fe = e.leva("Spine2", A3(.01, -.16, 1.31))
    bo = e.leva("RightFoot", e.h0("RightFoot") + A3(0, -.05, .10))
    ims = []
    for al, z, el, esc in ((cab, 18, 4, .34), (cab, 70, 6, .36), (fe, 12, 6, .40), (pr, 10, 14, .30), (bo, 50, 14, .50)):
        luzes(z, al, 1.0)
        camera(A3(*al) + orbita(z, el, 9), al, escala=esc)
        ims.append(render(TRAB / "_p.png", (t // 5, 620), 48))
    linhas.append(cola(ims, None))
    # a saia de frente e as botas de lado, em grande
    ims = []
    for al, z, el, esc, w in ((A3(0, 0, .80), AZ, 5, .92, .36), (A3(0, 0, .80), AZ + 180, 5, .92, .28), (A3(0, -.05, .24), -90, 4, .84, .36)):
        luzes(z, al, 1.0)
        camera(A3(*al) + orbita(z, el, 9), al, escala=esc)
        ims.append(render(TRAB / "_p.png", (int(t * w), 900), 48))
    linhas.append(cola(ims, None))
    W = Image.new("RGB", (t, sum(x.height for x in linhas)))
    y = 0
    for x in linhas:
        W.paste(x, (0, y))
        y += x.height
    d = ImageDraw.Draw(W)
    del d
    W.save(RENDERS / "forma_prova.jpg", quality=90)


def poe_so(pose, versao="cheia"):
    limpa()
    r = poe(pose, versao)
    chao()
    return r


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("que", choices=["ver", "forma", "prova"])
    a.add_argument("--pose", default="desenho")
    a.add_argument("--versao", default="cheia")
    a.add_argument("--arquivo")
    a.add_argument("--az", type=float, nargs="+", default=[33])
    a.add_argument("--el", type=float, default=8)
    a.add_argument("--alvo", type=float, nargs=3, default=(0, 0, .92))
    a.add_argument("--escala", type=float, default=2.0)
    a.add_argument("--px", type=int, nargs=2, default=(600, 700))
    a.add_argument("--am", type=int, default=16)
    a.add_argument("--saida", default=str(TRAB / "ver.png"))
    a = a.parse_args()
    ver(a) if a.que == "ver" else {"forma": forma, "prova": prova}[a.que]()
