"""Imagens da pintura, tiradas dos `.glb` entregues, com a luz, o chão e o fogo do desenho aprovado.

    python3 provas_pintura.py ver --vista rosto peito [--versao leve] [--k .5] [--apagada] [--saida x.png]
    python3 provas_pintura.py jogo          modelo leve à câmera do jogo
    python3 provas_pintura.py pintura       renders/pintura.png
    python3 provas_pintura.py prova         renders/pintura_prova.jpg
    python3 provas_pintura.py preview       preview.png
"""
import argparse

import modelo as M
import provas as V
from esqueleto import A3

import bpy  # noqa: E402
import cena as Z  # noqa: E402
import comum as K  # noqa: E402
import fogo as Fo  # noqa: E402
import materia  # noqa: E402
import proposta_3b as P3b  # noqa: E402

RENDERS, TRAB, AZ = V.RENDERS, M.TRAB, P3b.AZ
#           azimute, altura, alvo (osso, desvio em descanso), escala (m), tamanho
VISTAS = {"rosto": (18, 4, ("Head", (0, -.09, 1.635)), .30, (800, 800)), "perfil": (72, 6, ("Head", (0, -.07, 1.625)), .34, (800, 800)), "peito": (12, 6, ("Spine2", (.02, -.16, 1.31)), .42, (800, 800)),
          "saia": (33, 5, ("Hips", (0, 0, .80)), .96, (800, 800)), "saia_costas": (213, 5, ("Hips", (0, 0, .80)), .96, (800, 800)), "mao": (10, 14, ("RightHand", (-.74, -.05, 1.39)), .30, (800, 800)),
          "botas": (50, 10, ("RightFoot", (-.17, -.06, .15)), .46, (800, 800)), "bota_esq": (-60, 8, ("LeftFoot", (.17, -.05, .16)), .50, (800, 800)), "cinto": (18, 4, ("Hips", (.03, -.12, 1.08)), .36, (800, 800)),
          "ombro": (48, 14, ("LeftShoulder", (.20, -.06, 1.44)), .46, (800, 800)), "costas": (200, 8, ("Spine2", (0, .05, 1.36)), .60, (800, 800)), "braco": (-10, 10, ("RightArm", (-.28, -.05, 1.40)), .50, (800, 800)),
          "frente": (33, 4, None, 1.95, (700, 900)), "tras": (213, 4, None, 1.95, (700, 900))}


def cena(versao="cheia", aceso=True):
    """A cena do desenho com o modelo do jogo dentro, em pose, como malha solta."""
    Z.limpar()
    Z.NEVOA = K.NEVOA
    materia.materiais()
    materia.pegada()
    Fo.material()
    Fo.material_faulha()
    ma, arm, e = V.poe("desenho", versao)
    dep = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ma.evaluated_get(dep), preserve_all_data_layers=True, depsgraph=dep)
    o = bpy.data.objects.new("fig_bruxa", me)
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = ma.matrix_world.copy()
    for x in (ma, arm):
        bpy.data.objects.remove(x, do_unlink=True)
    if not aceso:
        for n in me.materials[0].node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Emission Strength"].default_value = 0
    bpy.context.view_layer.update()
    return e


class _Pose:
    """O que `proposta_3b.lume` pede da figura do desenho, respondido pelo esqueleto do jogo."""

    def __init__(s, e):
        s.e, s.pose = e, s
        s.palma = e.leva("RightHand", e.h0("RightHand") + A3(-.095, 0, -.045))

    def leva(s, osso, p):
        return s.e.leva(osso, A3(p[0], .030, .024))


def luz(az, k=1.0, onde=(0, 0, 0)):
    Z.tirar("luz")
    K.luzes(Z, az, onde, k)
    Z.ambiente("#7C89A2", .30, K.NEVOA, K.NOITE)


def ver(vistas, versao="cheia", k=1.0, am=32, aceso=True, saida=None, colunas=None):
    e = cena(versao, aceso)
    P3b.chao(Z)
    ims = []
    for n in vistas:
        az, el, al, esc, px = VISTAS[n]
        al = Z.Vector(tuple(A3(*(al or (0, 0, .90))) if al is None or not isinstance(al[0], str) else e.leva(al[0], A3(*al[1]))))
        luz(az)
        Z.camera(al + Z.orbita(az, el, 9), al, escala=esc)
        arq = TRAB / "_pv.png"
        Z.render(arq, tuple(int(x * k) for x in px), am, .30)
        from PIL import Image
        ims.append(Image.open(arq).convert("RGB"))
    return V.cola(ims, saida, colunas)


def jogo(versao="leve", k=1.0, am=32, fogo=False, px=(620, 700), saida=None):
    from PIL import Image
    e = cena(versao)
    if fogo:
        P3b.lume(_Pose(e), Z)
    P3b.chao(Z)
    ims = []
    for az in (AZ, 180 + AZ):
        luz(az, 1.1)
        al = Z.Vector((0, 0, .85))
        Z.camera(al + Z.orbita(az, 42, 14), al, fov=9.6)
        arq = TRAB / "_pj.png"
        K.bate(Z, arq, tuple(int(x * k) for x in px), am, .25, fogo)
        ims.append(Image.open(arq).convert("RGB"))
    return V.cola(ims, saida)


def pintura(k=1.0, am=64):
    """Mesma pose, luz, fundo e fogo da imagem aprovada."""
    from PIL import Image
    import folha
    e = cena()
    P3b.lume(_Pose(e), Z)
    bpy.context.view_layer.update()
    P3b.grande(Z, TRAB, k, am)
    Image.open(TRAB / "grande.png").convert("RGB").save(TRAB / "_grande.png")
    Z.acabar(TRAB / "_grande.png", brilho=0, vinheta=.20)
    folha.grava(Image.open(TRAB / "_grande.png"), (RENDERS if k == 1 else TRAB) / "pintura.png", 4.8e6)


def _tira(ims, larg, h, f):
    """Uma linha de imagens à mesma altura, com nome por baixo do canto."""
    from PIL import Image, ImageDraw
    ims = [(n, i.resize((round(i.width * h / i.height), h), Image.LANCZOS)) for n, i in ims]
    L = Image.new("RGB", (larg, h + 6), (12, 13, 16))
    x = (larg - sum(i.width for _, i in ims) - 6 * (len(ims) - 1)) // 2
    for n, i in ims:
        L.paste(i, (x, 0))
        d = ImageDraw.Draw(L)
        d.rectangle((x, 0, x + d.textlength(n, font=f) + 20, 38), fill=(12, 13, 16))
        d.text((x + 10, 5), n, font=f, fill=(225, 220, 210))
        x += i.width + 6
    return L


def prova(k=1.0, am=48):
    """Folha para a direção."""
    from PIL import Image

    import folha
    f = folha.letra(22)
    ab = lambda p: Image.open(p).convert("RGB")  # noqa: E731
    um = lambda *a, **b: ver([a[0]], *a[1:], k=k, am=am, saida=str(TRAB / "_u.png"), **b) or ab(TRAB / "_u.png")  # noqa: E731
    linhas = [_tira([("desenho aprovado", ab(M.AQUI / "conceitos" / "proposta_3b.png")), ("modelo de jogo, cheia", ab(RENDERS / "pintura.png"))], 2400, 930, f)]
    jogo("leve", k, am, saida=str(TRAB / "_u.png"))
    j = ab(TRAB / "_u.png")
    linhas.append(_tira([("leve, câmera do jogo", j), ("brasa apagada", um("frente", aceso=False)), ("costas", um("tras"))], 2400, 700, f))
    linhas.append(_tira([(n, um(v)) for n, v in (("rosto", "rosto"), ("fechos e painel", "peito"), ("cinto", "cinto"))], 2400, 795, f))
    linhas.append(_tira([(n, um(v)) for n, v in (("saia", "saia"), ("mão direita", "mao"), ("botas", "botas"))], 2400, 795, f))
    linhas.append(_tira([(n, um(v, w)) for n, v, w in (("cabelo e têmpora", "perfil", "cheia"), ("leve, rosto", "rosto", "leve"), ("leve, botas", "botas", "leve"))], 2400, 795, f))
    S = Image.new("RGB", (2400, sum(x.height for x in linhas)))
    y = 0
    for x in linhas:
        S.paste(x, (0, y))
        y += x.height
    S.save(RENDERS / "pintura_prova.jpg", quality=88)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("que", choices=["ver", "jogo", "pintura", "prova", "preview"])
    a.add_argument("--vista", nargs="+", default=["frente"])
    a.add_argument("--versao", default="cheia")
    a.add_argument("--k", type=float, default=1.0)
    a.add_argument("--am", type=int, default=32)
    a.add_argument("--colunas", type=int)
    a.add_argument("--apagada", action="store_true")
    a.add_argument("--fogo", action="store_true")
    a.add_argument("--saida", default=str(TRAB / "ver.png"))
    a = a.parse_args()
    if a.que == "ver":
        ver(a.vista, a.versao, a.k, a.am, not a.apagada, a.saida, a.colunas)
    elif a.que == "jogo":
        jogo("leve" if a.versao == "cheia" else a.versao, a.k, a.am, a.fogo, saida=a.saida)
    elif a.que == "pintura":
        pintura(a.k, a.am)
    elif a.que == "prova":
        prova(a.k, a.am)
    else:
        VISTAS["pf"], VISTAS["pc"] = (33, 5, (0, 0, .88), 2.0, (700, 1000)), (213, 5, (0, 0, .88), 2.0, (700, 1000))
        ver(["pf", "pc"], k=1.0, am=64, saida=str(M.AQUI / "preview.png"))
