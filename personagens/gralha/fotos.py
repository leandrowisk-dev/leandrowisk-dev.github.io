"""As imagens de prova da gralha: vistas, tamanho do jogo e as duas animações feitas só com a cor do vértice."""
from __future__ import annotations

import math
import pathlib
import tempfile

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw

from camponeses.comum import vista as VI

RAIZ = pathlib.Path(__file__).resolve().parents[2]
ESCURO, CLARO, MEIO = "#2A2D2A", "#8C7F64", "#5A5648"        # chãos de prova: terra escura, restolho, terra
CAMERA, CAMPO, LONGE = 42., 32., 14.                         # a câmera do jogo: graus abaixo da horizontal, campo vertical, metros


# ---------------------------------------------------------------- o movimento, tal como o jogo o faz (metros, eixos do Blender)
def bater(V, m, volta, forca=1.):
    """volta: 0 a 1 é uma batida. A ponta atrasa-se em relação ao ombro, e é isso que dobra o pulso."""
    h = m * (.22 * forca * np.sin(2 * math.pi * volta - .9 * m) - .04)
    P = V.copy()
    P[:, 2] += h
    P[:, 0] -= np.sign(V[:, 0]) * h * h / np.maximum(.83 * m, .001)       # a asa roda, não estica
    return P


def _roda(P, k, eixo, graus):
    """Inclina para a frente em volta de um ponto (y, z); k = quanto de cada vértice."""
    a = np.radians(graus) * k
    y, z = P[:, 1] - eixo[0], P[:, 2] - eixo[1]
    return np.c_[P[:, 0], eixo[0] + y * np.cos(a) - z * np.sin(a), eixo[1] + z * np.cos(a) + y * np.sin(a)]


def bicar(V, m, b):
    """b: 0 em pé, 1 com o bico no chão. Primeiro o pescoço dobra pela marca; depois o corpo inclina sobre as pernas paradas."""
    liso = lambda a, c, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (c - a), 0, 1))  # noqa: E731
    k = np.maximum(liso(.055, .105, V[:, 2]), V[:, 1] > .07)
    return _roda(_roda(V, m, (-.040, .180), 52 * b), k, (.010, .112), 33 * b)


def bicada(t):
    """Ciclo de 1,6 s: duas bicadas e pausa a olhar."""
    s = t * 1.6
    f = lambda s0: float(np.interp(s - s0, [0, .13, .19, .36], [0, 1, 1, .0]))  # noqa: E731
    x = f(.15) + f(.58) * .96
    return x * x * (3 - 2 * x)


def copia(ob, V, onde=(0, 0, 0), vira=0., escala=1.):
    me = ob.data.copy()
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.update()
    o = bpy.data.objects.new("_copia", me)
    o.location, o.rotation_euler, o.scale = onde, (0, 0, math.radians(vira)), (escala,) * 3
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- fotografar
def _texto(im, t, x=8, y=6, tam=15):
    ImageDraw.Draw(im).text((x, y), t, fill="#E4E6EC", font=VI._fonte(tam))
    return im


def _foto(az, el, alvo, larg, px, am=16):
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t) / "a.png"
        VI.foto(f, az, el, alvo, larg, px, am, limpo=True)
        return Image.open(f).convert("RGB")


def _junta(I, n, fundo="#15171D"):
    w, h = I[0].size
    T = Image.new("RGB", (w * n, h * math.ceil(len(I) / n)), fundo)
    for i, a in enumerate(I):
        T.paste(a, (i % n * w, i // n * h))
    return T


def perspectiva(alvo, px=(1280, 720), am=32):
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
    r.resolution_x, r.resolution_y = px
    r.image_settings.file_format = "PNG"
    s.view_settings.view_transform, s.view_settings.look = "Standard", "None"
    with tempfile.TemporaryDirectory() as t:
        r.filepath = str(pathlib.Path(t) / "a.png")
        bpy.ops.render.render(write_still=True)
        im = Image.open(r.filepath).convert("RGB")
    bpy.data.objects.remove(o, do_unlink=True)
    return im


def _chao(cor=None, z=0.):
    import blender_lib as bl
    c = bpy.data.objects["_chao"]
    c.location.z = z
    if cor:
        c.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = bl.hex_para_linear(cor)
    return c


def _so(obs, *n):
    for k, o in obs.items():
        o.hide_render = k not in n


def vistas(formas, obs, caminho, px=(480, 400)):
    A = [("frente", 0, 4), ("45 graus", 45, 14), ("lado", 90, 3), ("costas", 180, 12)]
    J = [("42 graus, frente", 0, 42), ("42 graus, 45", 45, 42), ("42 graus, lado", 90, 42), ("42 graus, costas", 180, 42)]
    I = []
    for n, c, L, z in (("pousada", (0, .04, .14), .56, 0), ("voando", (0, 0, .02), 1., -.7)):
        _so(obs, n)
        for t, az, el in A + J:
            _chao(MEIO, z)
            I.append(_texto(_foto(az, el, c, L, px), f"{n}: {t}"))
    _so(obs, "voando")
    _chao(MEIO, -.7)
    I.append(_texto(_foto(0, 89, (0, 0, 0), 1., px), "voando: de cima"))
    _chao().hide_render = True
    I.append(_texto(_foto(0, -70, (0, 0, 0), 1., px), "voando: de baixo"))
    _chao().hide_render = False
    _so(obs, "pousada")
    _chao(MEIO, 0)
    I.append(_texto(_foto(90, 89, (0, .04, .1), .5, px), "pousada: de cima"))
    I.append(_texto(_foto(62, 6, (0, -.12, .245), .2, px), "cabeça"))
    _junta(I, 4).save(caminho, optimize=True)


def preview(formas, obs, caminho):
    """As duas formas juntas: uma pousada, outra a chegar."""
    _so(obs)
    _chao(MEIO, 0)
    m = {n: formas[n]["m"] for n in formas}
    V = {n: formas[n]["V"] / 1000 for n in formas}
    c = [copia(obs["pousada"], V["pousada"], (-.02, -.02, 0), 52), copia(obs["pousada"], bicar(V["pousada"], m["pousada"], 1), (.44, .20, 0), -48), copia(obs["voando"], bater(V["voando"], m["voando"], .20), (.12, .45, .34), 25)]
    VI.foto(caminho, 0, 24, (.17, .15, .31), 1.42, (1400, 1000), 64, limpo=True)
    for o in c:
        bpy.data.objects.remove(o, do_unlink=True)


def _vizinho(arq, onde, vira, acao=None):
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(RAIZ / "personagens" / arq))
    novos = [o for o in bpy.data.objects if o not in antes]
    arm = next(o for o in novos if o.type == "ARMATURE")
    for b in {pb.custom_shape for pb in arm.pose.bones if pb.custom_shape}:
        b.hide_render = True
    a = [a for a in bpy.data.actions if acao and a.name.startswith(acao)]
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks:
            t.mute = True
        arm.animation_data.action = None
    if a:
        arm.animation_data_create()
        arm.animation_data.action = a[-1]
        if len(a[-1].slots):
            arm.animation_data.action_slot = a[-1].slots[0]
        bpy.context.scene.frame_set(int(a[-1].frame_range[0]))
    r = arm
    while r.parent:
        r = r.parent
    r.location = Vector(r.location) + Vector(onde)
    r.rotation_mode = "XYZ"
    r.rotation_euler.z += math.radians(vira)


def bando(formas, obs):
    m = {n: formas[n]["m"] for n in formas}
    V = {n: formas[n]["V"] / 1000 for n in formas}
    P, Q = [], []
    for x, y, v, b in ((-2.05, .1, 0, 0), (-1.45, .1, 45, 0), (-.85, .1, 90, 0), (-2.05, -.75, 180, 0), (-1.45, -.75, -135, 0), (-.75, -.75, -60, 1), (1.0, -1.05, 100, 1), (1.75, -.95, 20, 0), (.15, -1.15, -90, 0)):
        P.append(copia(obs["pousada"], bicar(V["pousada"], m["pousada"], b), (x, y, 0), v, .95 + .02 * (len(P) % 5)))
    for x, y, z, v, f in ((-1.95, 1.0, 1.2, 0, .02), (-.75, 1.0, 1.2, 45, .02), (1.35, 1.0, 1.25, 90, .02), (2.35, 1.0, 1.2, 180, .02), (-1.4, 2.6, .9, 20, .27), (.75, 2.5, .9, -30, .75)):
        Q.append(copia(obs["voando"], bater(V["voando"], m["voando"], f), (x, y, z), v))
    return P + Q


def jogo(formas, obs, caminho):
    """Câmera do jogo (42 graus, 32 de campo, 14 m, 720 linhas): a gralha com o Martim e o lobo, em chão escuro e claro; depois a prova dura, 64 píxeis por pessoa."""
    _so(obs)
    c = bando(formas, obs)
    _vizinho("martim-peres/martim-peres_leve.glb", (.25, -.1, 0), 0, "idle-loop")
    _vizinho("lobo/lobo_leve.glb", (1.45, -.05, 0), 60)
    alvo, cx = (.2, .25, .55), (300, 130, 980, 560)
    G, D = [], []
    for cor in (ESCURO, CLARO):
        _chao(cor, 0)
        G.append(perspectiva(alvo).crop(cx))
        D.append(perspectiva(alvo, (640, 360), 64).crop([v // 2 for v in cx]))        # o adulto cai para uns 64 píxeis
    w, h = G[0].size
    T = Image.new("RGB", (w * 4, h * 2 + 30 + h + 30 + h * 2), "#15171D")
    for i, (g, d) in enumerate(zip(G, D)):
        x = i * w * 2
        T.paste(g.resize((w * 2, h * 2), Image.LANCZOS), (x, 0))
        T.paste(g, (x, h * 2 + 30))
        T.paste(g.convert("L").convert("RGB"), (x + w, h * 2 + 30))
        T.paste(d.resize((w * 2, h * 2), Image.NEAREST), (x, h * 3 + 60))
        T.paste(d, (x + w * 2 - d.width - 4, h * 3 + 64))
    _texto(T, "câmera do jogo a 42 graus, 11 mm por píxel, ampliada 2 vezes: chão escuro e chão claro")
    _texto(T, "tamanho real a 720 linhas, em cor e em cinza", 8, h * 2 + 6)
    _texto(T, "prova dura, cerca de 64 píxeis por pessoa: ampliada 4 vezes sem suavizar, e ao tamanho real no canto", 8, h * 3 + 36)
    T.save(caminho, optimize=True)
    for o in c:
        bpy.data.objects.remove(o, do_unlink=True)


def _gif(I, ms, caminho):
    import os
    n = max(1, len(I) // 6)
    p = _junta(I[::n], 1).quantize(96, method=Image.Quantize.MEDIANCUT, kmeans=2)
    g = [i.quantize(palette=p, dither=Image.Dither.NONE) for i in I]
    g[0].save(caminho, save_all=True, append_images=g[1:], duration=ms, loop=0, optimize=True, disposal=1)
    return os.path.getsize(caminho)


def animacoes(formas, obs, pasta):
    """Dois GIFs e a folha das dobras, tudo com `bater` e `bicar`: nenhuma pose foi feita à mão."""
    pasta.mkdir(exist_ok=True)
    _so(obs)
    v, p = formas["voando"], formas["pousada"]
    # a voar: três batidas e um segundo a planar, 4 por segundo
    n, q = 8, []
    _chao(MEIO, -.75)

    def quadro(ob, V, vis, px):
        o = copia(ob, V)
        I = [_foto(*x, px, 12) for x in vis]
        bpy.data.objects.remove(o, do_unlink=True)
        return _junta(I, len(I))
    VOO = [(0, 8, (0, 0, .03), 1.), (45, 42, (0, 0, .03), 1.), (180, 42, (0, 0, .03), 1.)]
    ciclo = [quadro(obs["voando"], bater(v["V"] / 1000, v["m"], i / n), VOO, (340, 280)) for i in range(n)]
    plano = quadro(obs["voando"], bater(v["V"] / 1000, v["m"], 0, 0), VOO, (340, 280))
    # a força entra e sai aos poucos, para o planar não dar salto
    forca = {0: .25, 1: .75, 20: .85, 21: .62, 22: .38, 23: .15}
    q = [quadro(obs["voando"], bater(v["V"] / 1000, v["m"], i / n, forca[i]), VOO, (340, 280)) if i in forca else ciclo[i % n] for i in range(3 * n)] + [plano]
    _gif(q, [30, 30, 30, 40] * 6 + [900], pasta / "voar.gif")
    _chao(MEIO, 0)
    PIC = [(90, 4, (0, .035, .15), .56), (45, 42, (0, .02, .13), .62), (0, 42, (0, .03, .15), .66)]
    N = 24
    b = [round(bicada(i / N), 2) for i in range(N)]
    q = {x: quadro(obs["pousada"], bicar(p["V"] / 1000, p["m"], x), PIC, (340, 280)) for x in dict.fromkeys(b)}
    _gif([q[x] for x in b], [70, 60, 70] * 8, pasta / "bicar.gif")
    # folha: as dobras de perto
    F = []
    _chao(MEIO, -.75)
    for i in (0, 2, 4, 6):
        F.append(_texto(ciclo[i].copy(), f"batida, {i}/8"))
    _chao(MEIO, 0)
    for b in (0, .35, .7, 1):
        F.append(_texto(quadro(obs["pousada"], bicar(p["V"] / 1000, p["m"], b), PIC, (340, 280)), f"bicada, {b:.2f}".replace(".", ",")))
    _junta(F, 2).save(pasta / "dobras.png", optimize=True)


def tirar(formas, obs, pasta, so=()):
    pasta = pathlib.Path(pasta)
    VI.estudio(chao=MEIO, fundo=MEIO)
    faz = dict(vistas=lambda: vistas(formas, obs, pasta / "vistas.png"), preview=lambda: preview(formas, obs, pasta / "preview.png"), animacoes=lambda: animacoes(formas, obs, pasta / "animacoes"),
               jogo=lambda: jogo(formas, obs, pasta / "tamanho_jogo.png"))
    for n, f in faz.items():
        if not so or n in so:
            f()
