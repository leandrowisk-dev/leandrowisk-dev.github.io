"""Imagens da pintura, tiradas dos `.glb` entregues, com a luz e o chão do desenho aprovado.

    python3 provas_pintura.py ver --vista rosto bota [--versao leve] [--k .6] [--apagada] [--saida x.png]
    python3 provas_pintura.py costas | frente     as duas câmaras do desenho, para a folha
    python3 provas_pintura.py folha               renders/folha_pintura.jpg (precisa de costas e frente)
    python3 provas_pintura.py closes              renders/closes_pintura.jpg
"""
import argparse

import provas as V
from esqueleto import A3

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

Z, P, TRAB, RENDERS = V.Z, V.P, V.TRAB, V.RENDERS
#         azimute, altura, osso, ponto em T-pose, escala (m)
VISTAS = {"rosto": (14, 2, "Head", (0, -.05, 1.755), .30), "perfil": (-50, 4, "Head", (0, -.05, 1.72), .42), "peito": (14, 6, "Spine2", (0, -.12, 1.40), .46), "broche": (20, 4, "Spine2", (.05, -.16, 1.46), .22),
          "cinto": (8, 4, "Hips", (-.02, -.1, 1.06), .48), "bota": (70, 12, "LeftFoot", (.18, -.07, .15), .46), "bota_tras": (200, 8, "LeftLeg", (.18, .02, .30), .56), "botas": (20, 8, "Hips", (0, -.05, .28), .74),
          "bracal": (40, 10, "LeftForeArm", (.69, -.04, 1.53), .44), "luva_d": (-60, 4, "RightHand", (-.80, -.03, 1.52), .36), "ombreira": (-38, 18, "RightShoulder", (-.22, -.03, 1.57), .44), "marca": (186, 6, "Spine2", (0, .11, 1.43), .46),
          "capa": (196, 4, "Hips", (0, .1, .78), .96), "barra": (200, 6, "Hips", (0, .1, .50), .50), "carcela": (8, 4, "Hips", (0, -.1, .97), .24), "olhar": (10, 2, "Head", (0, -.1, 1.765), .17), "coxa": (10, 4, "Hips", (0, -.05, .80), .52), "gibao": (-150, 4, "Spine2", (-.10, .05, 1.20), .60),
          "tudo_f": (14, 4, None, (0, 0, .96), 2.0), "tudo_c": (196, 4, None, (0, 0, .96), 2.0)}


def foto(e, nome, px, am, fundo=True):
    az, el, osso, p, esc = VISTAS[nome]
    al = Vector(tuple(map(float, e.leva(osso, A3(*p)) if osso else A3(*p))))
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o, do_unlink=True)
    P.luzes(az, onde=(al[0], al[1], al[2] - .97))
    Z.ambiente("#8A90A2", .24, "#6F7D8E")
    Z.camera(al + Z.orbita(az, el, 8.5), al, escala=esc)
    Z.render(TRAB / "_pp.png", px, am, .25)
    return Image.open(TRAB / "_pp.png").convert("RGB")


def ver(nomes, versao="cheia", k=1.0, am=16, aceso=True, px=800, colunas=None):
    Z.limpar()
    _, _, e = V.poe("desenho", versao)
    V.chao(.05)
    if not aceso:
        V.apaga()
    lado = int(px * k)
    return V.cola([foto(e, n, (lado, lado), am) for n in nomes], colunas)


def jogo(versao="cheia", az=188, px=(900, 860), am=40, aceso=True, fov=10.0):
    Z.limpar()
    V.poe("desenho", versao)
    V.chao(.018)
    if not aceso:
        V.apaga()
    return V.tira_foto(TRAB / "_pj.png", (0, 0, .90), az, 42, px, am, fov=fov, dist=11, k=.5)


def closes():
    nomes = (("rosto", "Rosto e capuz"), ("peito", "Peitoral e broche"), ("cinto", "Cintos"), ("bota", "Bota"), ("bracal", "Braçal e luva"), ("ombreira", "Ombreira"), ("marca", "Costas e marca"), ("capa", "Capa e forro"))
    Z.limpar()
    _, _, e = V.poe("desenho")
    V.chao(.05)
    V.cola([V.legenda(foto(e, n, (700, 700), 48), txt, 26) for n, txt in nomes], 4).save(RENDERS / "closes_pintura.jpg", quality=88)


def folha():
    """Para o telemóvel: 900 px de largo, desenho ao lado do modelo."""
    L = 900

    def corta(arq, x0, x1, y0=.09, y1=.97):
        im = Image.open(arq).convert("RGB")
        w, h = im.size
        c = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
        return c.resize((L // 2 - 6, c.height * (L // 2 - 6) // c.width), Image.LANCZOS)
    d = V.CONCEITOS
    filas = [("De costas", corta(d / "capa_b.png", .17, .50), corta(TRAB / "costas.png", .17, .50)), ("De frente (no desenho, com a capa antiga)", corta(d / "proposta_1.png", .50, .87), corta(TRAB / "frente.png", .50, .87))]
    j = jogo()
    W = Image.new("RGB", (L, 88 + sum(44 + a.height + 12 for _, a, _ in filas) + 44 + j.height), (24, 25, 28))
    t = ImageDraw.Draw(W)
    t.text((14, 10), "Caçador Sombrio: pintado", fill=(240, 240, 244), font=V.letra(32))
    t.text((14, 52), "À esquerda o desenho, à direita o modelo do jogo", fill=(170, 172, 180), font=V.letra(20))
    y = 88
    for nome, a, b in filas:
        t.text((14, y + 8), nome, fill=(215, 215, 222), font=V.letra(24))
        y += 44
        W.paste(V.legenda(a, "Desenho", 24), (0, y))
        W.paste(V.legenda(b, "Modelo", 24), (L // 2 + 6, y))
        y += a.height + 12
    t.text((14, y + 8), "No jogo, de costas", fill=(215, 215, 222), font=V.letra(24))
    W.paste(j, (0, y + 44))
    W.save(RENDERS / "folha_pintura.jpg", quality=90)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("que", choices=["ver", "jogo", "costas", "frente", "folha", "closes"])
    a.add_argument("--vista", nargs="+", default=["rosto"], choices=list(VISTAS))
    a.add_argument("--versao", default="cheia")
    a.add_argument("--k", type=float, default=1.0)
    a.add_argument("--am", type=int, default=16)
    a.add_argument("--colunas", type=int)
    a.add_argument("--apagada", action="store_true")
    a.add_argument("--saida", default=str(TRAB / "ver.png"))
    a = a.parse_args()
    if a.que == "ver":
        ver(a.vista, a.versao, a.k, a.am, not a.apagada, colunas=a.colunas).save(a.saida)
    elif a.que == "jogo":
        V.cola([jogo(a.versao, z, (620, 620), a.am, not a.apagada, 11.5) for z in (188, 8)]).save(a.saida)
    elif a.que == "costas":
        V.grande(222, 176, TRAB / "costas.png", (int(1380 * a.k), int(1080 * a.k)), a.am)
    elif a.que == "frente":
        V.grande(14, 168, TRAB / "frente.png", (int(1380 * a.k), int(1080 * a.k)), a.am)
    elif a.que == "folha":
        folha()
    else:
        closes()
