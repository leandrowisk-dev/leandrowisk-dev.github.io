"""Provas da pintura, sempre a partir dos `.glb` entregues, com a luz, o chão e a câmera do desenho escolhido (`conceitos/fotos.py`).

    python3 personagens/cavaleiro-da-morte/provas_pintura.py comparacao vistas bases preview     # folhas de `renders/` e `preview.png`
    python3 personagens/cavaleiro-da-morte/provas_pintura.py ver --vista cranio --versao leve --saida x.png
"""
import argparse
import math

import modelo as M
import esqueleto as E
import poses
import provas_folhas as F

import bpy  # noqa: E402
from PIL import Image  # noqa: E402

import cena as Z  # noqa: E402  (do conceito)
import folha  # noqa: E402
import fotos  # noqa: E402
import sem_cavalo_b as S  # noqa: E402

T = M.TRAB
ENC = ("cabeca", "peito", "bracos", "pernas", "pes")


def vestido(v):
    return [M.AQUI / f"{M.NOME[v]}.glb"]


def solto(v, vazios):
    P = M.AQUI / ("pecas" if v == "cheia" else "pecas_leve")
    return [P / "corpo.glb"] + [P / (f"{q}_t0.glb" if q in vazios else f"{q}_t1.glb") for q in ENC if not (q == "cabeca" and q in vazios)]


def monta(fs, chao="terra"):
    """Os ficheiros na pose do desenho, sobre a terra do desenho ou um chão liso (cor linear)."""
    Z.limpar()
    Z.mat_chao()
    Z.mat_simples("pedra", "#4A4640", "#26231F", 6, .9, relevo=.8, dist=.02)
    if chao == "terra":
        fotos.terreiro(Z)
    else:
        bpy.ops.mesh.primitive_plane_add(size=80)
        o = bpy.context.object
        o.name = "chao"
        m = bpy.data.materials.new("liso")
        m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (chao, chao * .97, chao * .92, 1), .95
        o.data.materials.append(m)
    e = E.Esqueleto()
    poses.POSES["desenho"](e)
    n = F.posa(fs, e.matrizes())
    z = min(c[2] for c in _pontos())                                  # assenta os pés no chão
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            o.location.z -= z + (.013 if chao == "terra" else .001)
    return n


def _pontos():
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    return [o.matrix_world @ v.co for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers) for v in o.evaluated_get(dg).data.vertices]


def luz_do_jogo(az, tom):
    """Uma luz alta e um céu fraco, fria (noite) ou quente (fogueira)."""
    Z.tirar("luz")
    cor, ceu = {"fria": ((.62, .76, 1), "#6F86AC"), "quente": ((1, .66, .36), "#7A5A3C")}[tom]
    al = Z.Vector((0, 0, 1.0))
    R = Z.Matrix.Rotation(math.radians(az), 3, "Z")
    Z.luz("AREA", al + R @ Z.Vector((-3.0, -2.2, 4.4)), al, 620, 1.6, cor)
    Z.luz("AREA", al + R @ Z.Vector((3.4, 2.6, 3.0)), al, 260, 1.6, cor)
    Z.ambiente(ceu, .55)


VISTAS = {                                                             # azimute, altura, distância, alvo, campo, tamanho
    "frente": (28, -1.2, 9.5, (0, 0, 1.09), 15.0, (900, 1300)), "costas": (206, 9, 9.5, (0, 0, 1.08), 14.8, (900, 1300)),
    "cranio": (26, 0, 5, (.04, -.22, 1.775), 10.4, (1030, 1100)), "peito": (24, 1, 5, (0, -.12, 1.33), 9.8, (1030, 1100)),
    "olho": (62, 4, 5, (.03, -.18, 1.93), 4.2, (900, 900)), "ombro": (150, 30, 5, (0, .05, 1.55), 9.0, (1030, 1000)), "barra": (206, 6, 5, (.15, .2, .62), 8.6, (1000, 1000)),
    "perna": (28, 4, 5, (0, 0, .5), 11.5, (1000, 1100)), "braco": (40, 4, 5, (.42, 0, 1.2), 7.5, (900, 1000)), "olho_frente": (10, 42, 5, (0, -.2, 1.93), 5.5, (900, 900)), "olho_45": (65, 30, 5, (.03, -.18, 1.93), 5.0, (900, 900)), "olho_lado": (110, 8, 5, (.03, -.18, 1.93), 5.0, (900, 900)),
    "queda": (28, 2, 5, (.12, 0, 1.85), 7.0, (900, 900)), "queda_tras": (215, 12, 5, (.05, .1, 1.72), 9.5, (900, 1000)), "brasa": (195, 8, 5, (0, .1, 1.42), 5.5, (900, 900))}


def foto(vista, arq, k=1.0, am=40, luz=None, folga=1.0):
    a, e, d, al, fov, px = VISTAS[vista]
    if luz:
        luz_do_jogo(a, luz)
    else:
        S.luzes_b(Z, a, 1.12 if vista in ("costas", "ombro", "barra", "brasa") else 1.0, 1.2 if vista in ("cranio", "peito", "olho") else 1.0)
    Z.camera(Z.Vector(al) + Z.orbita(a, e, d), al, fov=fov * folga)
    Z.render(arq, (int(px[0] * k), int(px[1] * k)), am, .3)
    return folha._acaba(arq, arq.with_name("_" + arq.name), brilho=0)


def jogo(az, arq, larg=1280, am=48, luz=None):
    """Câmera do jogo: 42 graus, campo de 32, a 14 m. Devolve só o recorte à volta da figura."""
    if luz:
        luz_do_jogo(az, luz)
    else:
        S.luzes_b(Z, az, 1.12)
    Z.camera(Z.Vector((0, 0, .95)) + Z.orbita(az, 42, 14), (0, 0, .95), fov=32)
    r = bpy.context.scene.render
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = .39, .61, .32, .68
    Z.render(arq, (larg, larg * 9 // 16), am, .15)
    r.use_border = r.use_crop_to_border = False
    return Image.open(arq).convert("RGB")


def comparacao():
    """O desenho escolhido e o modelo cheio: mesma pose, luz, chão e câmera."""
    monta(vestido("cheia"))
    az = 28
    co, se = math.cos(math.radians(az)), math.sin(math.radians(az))
    S.luzes_b(Z, az)
    al = Z.Vector((-.49 * co, -.49 * se, 1.09))
    Z.camera(al + Z.orbita(az, -1.2, 9.5), al, fov=16.9)
    d = Image.open(M.AQUI / "conceitos" / "proposta_1b.png").convert("RGB")
    Z.render(T / "comp.png", d.size, 72, .30)
    m = folha._acaba(T / "comp.png", T / "_comp.png", brilho=0)
    n = d.width
    q = (int(n * .50), int(n * .085), int(n * .90), int(n * .93))
    F.grava(F.grade([F.nome_em(d.crop(q), "desenho escolhido"), F.nome_em(m.crop(q), "modelo cheio, pintado")], 2), "pintura_comparacao.jpg")


def altura_px(linhas):
    """Altura da figura, em pontos, numa imagem com este número de linhas, pela câmera posta."""
    from bpy_extras.object_utils import world_to_camera_view as wv
    c = bpy.context.scene
    y = [wv(c, c.camera, p)[1] for p in _pontos()]
    return (max(y) - min(y)) * linhas


def quadro(im, w, h, t=None):
    """Recorta ao centro para w x h."""
    im = folha.recorta(im, w, h)
    return F.nome_em(im, t, 20) if t else im


ESCURO, MEDIO = .012, .085                                             # chãos de prova, cor linear


def vistas():
    """Cheia e leve: frente, costas, crânio e peito com a luz do desenho; câmera do jogo com luz fria e quente, em chão escuro e médio; 64 px."""
    cima, baixo = [], []
    for v in ("cheia", "leve"):
        n = monta(vestido(v))
        cima += [quadro(foto("frente", T / "v.png", .9, 40), 600, 866, f"{v}, {n} triângulos"), quadro(foto("costas", T / "v.png", .9, 40), 600, 866, v)]
        cima += [quadro(foto("cranio", T / "v.png", .9, 40), 700, 866, f"{v}: crânio"), quadro(foto("peito", T / "v.png", .9, 40), 700, 866, f"{v}: peito")]
    for v in ("cheia", "leve"):
        for chao, luz, nome in ((ESCURO, "fria", "chão escuro, luz fria"), (MEDIO, "quente", "chão médio, luz quente")):
            monta(vestido(v), chao)
            for az, lado in ((20, "frente"), (200, "costas")):
                im = jogo(az, T / "v.png", 2560, 40, luz)
                q = quadro(im, 440, 440, f"{v}, {lado}: {nome}" if lado == "frente" else lado)
                k = 64 / altura_px(1440)
                p = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
                t = Image.new("RGB", (190, 440), F.FUNDO)
                t.paste(p, ((190 - p.width) // 2, 40))
                g = p.crop((p.width // 2 - 30, 0, p.width // 2 + 30, p.height)).resize((180, p.height * 3), Image.NEAREST)
                t.paste(g, (5, 160))
                baixo += [q, t]
    L = 2 * (600 + 600 + 700 + 700) // 2 + 50
    W = Image.new("RGB", (L, 10 + 2 * 876 + 2 * 450), F.FUNDO)
    for i, im in enumerate(cima):
        W.paste(im, (10 + (0, 610, 1220, 1930)[i % 4], 10 + 876 * (i // 4)))
    for i, im in enumerate(baixo):
        c = i % 8
        W.paste(im, (10 + (c // 2) * 660 + (c % 2) * 445, 10 + 2 * 876 + 450 * (i // 8)))
    F.grava(W, "pintura_vistas.jpg")


def bases():
    """Encaixes vazios, dos ficheiros soltos: um de cada vez, e tudo vazio na cheia e na leve."""
    ims = []
    for n, v, vz, a in (("cheia, tudo vazio", "cheia", ENC, "frente"), ("cheia, tudo vazio", "cheia", ENC, "costas"), ("leve, tudo vazio", "leve", ENC, "frente"), ("leve, tudo vazio", "leve", ENC, "costas"),
                        ("cheia, peito vazio", "cheia", ("peito",), "costas"), ("cheia, braços vazios", "cheia", ("bracos",), "frente"), ("cheia, pernas vazias", "cheia", ("pernas",), "frente"), ("cheia, pés e cabeça vazios", "cheia", ("pes", "cabeca"), "frente")):
        monta(solto(v, vz))
        ims.append(quadro(foto(a, T / "v.png", .85, 32), 620, 880, n))
    F.grava(F.grade(ims, 4), "pintura_bases.jpg")


def preview():
    """Apresentação: corpo inteiro, cheia, fundo escuro."""
    monta(vestido("cheia"))
    S.luzes_b(Z, 30, 1.12, 1.5)
    al = Z.Vector((.07, 0, 1.10))
    Z.camera(al + Z.orbita(30, 1.5, 9.5), al, fov=15.2)
    Z.render(T / "pv.png", (1200, 1600), 96, .42)
    folha.grava(folha._acaba(T / "pv.png", T / "_pv.png", brilho=0), M.AQUI / "preview.png")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("que", nargs="+")
    a.add_argument("--vista", nargs="+", default=["frente"])
    a.add_argument("--versao", default="cheia")
    a.add_argument("--vazios", nargs="*")
    a.add_argument("--luz")
    a.add_argument("--chao", default="terra")
    a.add_argument("--k", type=float, default=.7)
    a.add_argument("--am", type=int, default=28)
    a.add_argument("--saida", default=str(T / "ver.png"))
    a = a.parse_args()
    if a.que == ["ver"]:
        monta(vestido(a.versao) if a.vazios is None else solto(a.versao, a.vazios), a.chao if a.chao == "terra" else float(a.chao))
        ims = [jogo(20 if v == "jogo_f" else 200, T / "v.png", 2560, a.am, a.luz) if v.startswith("jogo") else foto(v, T / "v.png", a.k, a.am, a.luz) for v in a.vista]
        W = Image.new("RGB", (sum(i.width for i in ims), max(i.height for i in ims)))
        x = 0
        for i in ims:
            W.paste(i, (x, 0))
            x += i.width
        W.save(a.saida)
        return
    for q in a.que:
        globals()[q]()


if __name__ == "__main__":
    main()
