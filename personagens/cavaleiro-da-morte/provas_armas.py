"""Imagens de prova das armas do jogo, sempre a partir dos `.glb` entregues e de `armas.json`.

    LACAIO_CACHE=<pasta> python3 personagens/cavaleiro-da-morte/provas_armas.py --trab <pasta> [--so espada ...] [--que solo mao jogo folha]

`solo`: conceito, cheia e leve com a mesma luz; `mao`: na mão do modelo; `jogo`: câmera do jogo (42 graus, 14 m), de frente e de costas.
O corpo vem de $CAVALEIRO_GLB (ou desta pasta). A arma é posta com as contas do glTF: osso do ficheiro, posição e rotação de `armas.json`.
"""
import argparse
import json
import math
import os
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import bpy  # noqa: E402
import esqueleto as E  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix  # noqa: E402

import armas as A  # noqa: E402
import cena as Z  # noqa: E402

A3 = lambda *p: np.array(p, float)  # noqa: E731
CORPO = pathlib.Path(os.environ.get("CAVALEIRO_GLB", AQUI))
NOMES = ("espada", "escudo", "machado", "lanca", "maca")
YUP = np.array([(1, 0, 0), (0, 0, -1), (0, 1, 0)], float)              # glTF -> Blender
ARMA = np.array([(0, -1, 0), (0, 0, -1), (1, 0, 0)], float)            # conceito -> Blender, como em armas_jogo.py


def ficheiro(nome, versao):
    return AQUI / ("pecas" if versao == "cheia" else "pecas_leve") / f"arma_{nome}.glb"


def importa(arq, M=np.eye(4)):
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(arq))
    o = next(o for o in bpy.data.objects if o not in antes and o.type == "MESH")
    o.matrix_world = Matrix(np.asarray(M).tolist())
    return o


def h4(R=np.eye(3), t=(0, 0, 0)):
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = R, t
    return M


def do_conceito(nome):
    """Desfaz a volta que o ficheiro dá à arma."""
    return h4(np.eye(3) if nome == "escudo" else ARMA.T)


QUADRO = dict(espada=((0, 1, 0), 0, 14, (700, 1500), 1.56, 529), escudo=((0, 1, 0), 0, 20, (1000, 1300), .92, -60), machado=((0, 1, 0), -20, 20, (900, 1500), 1.70, 150),
              lanca=((0, 1, 0), -14, 22, (900, 1500), 2.50, 560), maca=((0, 1, 0), -20, 14, (900, 1300), 1.04, 275))
PERTO = dict(espada=(0, 150, .52), escudo=(0, -190, .50), machado=(60, A.MH - 40, .72), lanca=(0, A.LZ + 150, .62), maca=(0, A.GH - 20, .42))


def solo(nome, trab, am, k, quais=("conceito", "cheia", "leve"), perto=True):
    for v in quais:
        Z.limpar()
        A.materiais(Z)
        eixo, g, vira, px, alt, cz = QUADRO[nome]
        R = A._giro((0, 1, 0), g) @ A._giro((0, 0, 1), vira)
        if v == "conceito":
            f = A._mesa()
            A.ARMAS[nome]().leva(f, R)
            f.monta(Z, A._gelo)
        else:
            importa(ficheiro(nome, v), h4(R) @ do_conceito(nome))
        for q, al, h, p in (("solo", A3(0, 0, cz), alt, px), ("perto", A3(PERTO[nome][0], 0, PERTO[nome][1]), PERTO[nome][2], (1000, 1000))):
            if q == "perto" and not perto:
                continue
            a = R @ al / 1000
            A.luzes_solo(Z, a, 1.2 if q == "solo" else .8)
            Z.camera(Z.Vector(a) + Z.orbita(0 if q == "solo" else -16, 4, 6), a, fov=math.degrees(2 * math.atan(h / 2 / 6)))
            Z.render(trab / f"{q}_{nome}_{v}.png", (int(p[0] * k), int(p[1] * k)), am, .35)


# --------------------------------------------------------------------------
# Na mão: poses e encaixe
# --------------------------------------------------------------------------
def parado(acao="idle-loop", q=1):
    """Quadro de uma ação de uma mão, pelas contas de `animar.py`: osso -> matriz de deformação, e a pose."""
    import animar
    ac = animar.acao(acao)
    p = ac.P[int(np.argmin(np.abs(np.asarray(ac.q) - q)))]
    return {n: np.vstack([m, [0, 0, 0, 1]]) for n, m in zip(p.o.nomes, p.matrizes())}, p


def duas_maos(nome, gira=0):
    """As poses do conceito para a haste, sobre o esqueleto do jogo. São só para a prova: as ações de duas mãos ainda não existem."""
    import poses
    e = E.Esqueleto()
    e.tronco(quadril=(-.045, .0, 0), bacia=(-3, 6, 10))
    pe, pd = A3(.235, -.165, poses.CHAO), A3(-.175, .075, poses.CHAO)
    e.assenta({"Right": pd}, .992)
    e.dorso(coluna=dict(machado=(6, -4, -8), lanca=(6, -4, -14))[nome], cabeca=(2, 5, 20))
    e.perna("Right", pd, (-.38, -1, 0), 26)
    e.perna("Left", pe, (.34, -1, 0), 20)
    e.ombro("Left", 4, -3)
    e.ombro("Right", 6, -5)
    if nome == "machado":
        a, b = A3(-.28, -.40, 1.36), A3(.07, -.31, 1.02)
        d = unit(a - b)
        ce, cd = (.80, .45, -.2), (-.80, .45, -.4)
    else:
        a, b = A3(-.33, -.22, .98), A3(.15, -.42, 1.27)
        d = unit(b - a)
        ce, cd = (.85, .2, -.5), (-.80, .55, -.2)
    H = e.segura("Right", a, d, cd, raio=.022, obliqua=0)
    if gira:                                                           # a mão roda à volta da haste, para virar a chapa
        H = A._giro(d, gira) @ H
        e.braco("Right", a - H @ A3(-.078, 0, -.052), cd, H)
    e.segura("Left", b, d, ce, raio=.022, obliqua=0)
    for l in ("Right", "Left"):
        e.dedos(l, *A.FECHA)
    poses.manta(e, frente=14, lado=26)
    return e.matrizes(), (a, b, d)


def unit(v):
    return np.asarray(v, float) / np.linalg.norm(v)


def pose(nome):
    return duas_maos(nome, -15 if nome == "machado" else 0) if nome in ("machado", "lanca") else parado()


def descanso(versao):
    """osso -> matriz do osso do ficheiro (eixos do glTF) em descanso, no mundo do Blender."""
    import mexer
    arq = CORPO / f"cavaleiro-da-morte{'' if versao == 'cheia' else '_leve'}.glb"
    return arq, {n.replace("mixamorig:", ""): m for n, (_, m) in mexer.Glb(arq).ossos().items()}


def quat(q):
    from scipy.spatial.transform import Rotation
    return Rotation.from_quat(q).as_matrix()


def no_osso(nome, mats, rest, enc=None):
    """Matriz do objeto importado: osso posto x encaixe x (Blender -> glTF)."""
    enc = enc or json.loads((AQUI / "armas.json").read_text())["armas"][nome]["encaixe"]
    o = enc["osso"].replace("mixamorig:", "")
    return mats[o] @ rest[o] @ h4(quat(enc["rotacao"]), enc["posicao"]) @ h4(YUP.T)


def veste(versao, nomes, mats):
    arq, rest = descanso(versao)
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(arq))
    novos = [o for o in bpy.data.objects if o not in antes]
    arm = next(o for o in novos if o.type == "ARMATURE")
    arm.animation_data_clear()                                         # o corpo traz as ações; aqui manda a pose pedida (a do parado é a mesma do ficheiro)
    for b in arm.pose.bones:
        b.matrix = arm.matrix_world.inverted() @ Matrix(mats[b.name.replace(E.P, "")].tolist()) @ arm.matrix_world @ b.bone.matrix_local
        bpy.context.view_layer.update()
    for o in novos:
        if o.type == "MESH" and not any(m.type == "ARMATURE" for m in o.modifiers):
            bpy.data.objects.remove(o, do_unlink=True)
    return [importa(ficheiro(n, versao), no_osso(n, mats, rest)) for n in nomes]


VISTA = dict(espada=(8, (-.34, 0, 1.08), 2.44, .355, .435), machado=(6, (-.16, 0, 1.12), 2.36, .40, .40), lanca=(6, (.10, 0, 1.12), 2.40, .40, .40), maca=(12, (-.20, 0, 1.12), 2.36, .39, .40))


def na_mao(nome, trab, quais, am, k, versao="cheia"):
    import fotos
    import sem_cavalo_b as B
    Z.limpar()
    Z.materiais()
    mats, _ = pose(nome)
    veste(versao, ("espada", "escudo") if nome == "espada" else (nome,), mats)
    fotos.terreiro(Z)
    az, al, h, x1, x2 = VISTA[nome]
    if "mao" in quais:
        B.luzes_b(Z, az, 1.15, 1.6)
        Z.camera(Z.Vector(al) + Z.orbita(az, 3, 9.5), al, fov=math.degrees(2 * math.atan(h / 2 / 9.5)))
        Z.render(trab / f"mao_{nome}_{versao}.png", (int(1080 * k), int(1080 * k)), am, .4)
    if "pega" in quais:                                                # as mãos de perto, só para conferir
        for lado, pt in (("D", mats["RightHand"]), ("E", mats["LeftHand"])):
            if lado == "E" and nome in ("maca",):
                continue
            c = (pt @ np.r_[E.Esqueleto().h0("RightHand" if lado == "D" else "LeftHand"), 1])[:3] + pt[:3, :3] @ A3(-.08 if lado == "D" else .08, 0, -.05)
            for j, a in enumerate((-40, 60) if lado == "D" else (-10, 75)):
                B.luzes_b(Z, a, 1.2, 1.6)
                Z.camera(Z.Vector(c) + Z.orbita(a, 12, 5), c, fov=6)
                Z.render(trab / f"pega_{nome}_{versao}_{lado}{j}.png", (int(800 * k), int(800 * k)), am, .4)
    rd = bpy.context.scene.render
    for q, a, x0 in (("jf", 15, x1), ("jc", 200, x2)):
        if "jogo" in quais:
            B.luzes_b(Z, a, 1.12)
            Z.camera(Z.Vector((0, 0, .95)) + Z.orbita(a, 42, 14), (0, 0, .95), fov=32)
            rd.use_border = rd.use_crop_to_border = True
            rd.border_min_x, rd.border_max_x, rd.border_min_y, rd.border_max_y = x0, x0 + .22, .30, .685
            Z.render(trab / f"{q}_{nome}_{versao}.png", (int(4096 * k), int(2304 * k)), am, .2)
            rd.use_border = rd.use_crop_to_border = False


TITULO = dict(espada="Espada grande", escudo="Escudo", machado="Machado de guerra", lanca="Lança", maca="Maça")
NOTA = dict(espada="Na mão, com o escudo no braço esquerdo", machado="Na mão (pose de prova: a animação de duas mãos ainda não existe)", lanca="Na mão (pose de prova). A crina ficou com metade e rasgada, como pedido", maca="Na mão")


def folha(trab, saida, larg=900):
    """Uma coluna para o telemóvel: cada arma no conceito, cheia e leve, e depois na mão e na câmera do jogo."""
    from PIL import Image, ImageDraw, ImageFont
    letra = lambda t, forte=False: ImageFont.truetype("DejaVuSans-Bold.ttf" if forte else "DejaVuSans.ttf", t)  # noqa: E731
    reg = json.loads((AQUI / "armas.json").read_text())["armas"]
    fundo, claro, cinza = (24, 28, 35), (240, 236, 226), (176, 184, 194)
    blocos = []

    def texto(t, tam, cor=claro, forte=False, alto=None):
        f, linhas = letra(tam, forte), [""]
        for p in t.split():
            linhas[-1:] = [linhas[-1] + " " + p] if f.getlength(linhas[-1] + " " + p) < larg - 44 else [linhas[-1], p]
        b = Image.new("RGB", (larg, alto or (tam + 9) * len(linhas) + 12), fundo)
        for i, l in enumerate(linhas):
            ImageDraw.Draw(b).text((20, 5 + i * (tam + 9)), l.strip(), font=f, fill=cor)
        blocos.append(b)

    def fila(ims, nomes):
        n = len(ims)
        w = (larg - 6 * (n - 1)) // n
        ims = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in ims]
        b = Image.new("RGB", (larg, ims[0].height + 46), fundo)
        d = ImageDraw.Draw(b)
        for k, (i, t) in enumerate(zip(ims, nomes)):
            x = k * (w + 6)
            b.paste(i, (x, 40))
            d.text((x + 10, 5), t, font=letra(25, True), fill=claro)
        blocos.append(b)

    abre = lambda n: Image.open(trab / f"{n}.png").convert("RGB")  # noqa: E731
    texto("Armas do Cavaleiro da Morte", 44, forte=True)
    texto("Modelos de jogo, cada um ao lado do desenho aprovado. A versão leve é a do celular.", 26, cinza)
    for n in NOMES:
        r = reg[n]
        texto(TITULO[n], 40, forte=True, alto=64)
        texto(f"{r['cheia']['triangulos']} triângulos na cheia, {r['leve']['triangulos']} na leve", 26, cinza)
        fila([abre(f"solo_{n}_{v}") for v in ("conceito", "cheia", "leve")], ("Desenho", "Cheia", "Leve"))
        fila([abre(f"perto_{n}_{v}") for v in ("conceito", "cheia", "leve")], ("Desenho", "Cheia", "Leve"))
        if n == "escudo":
            texto("No braço: ver a espada, acima", 26, cinza)
            continue
        texto(NOTA[n], 26, cinza)
        fila([abre(f"mao_{n}_{v}") for v in ("cheia", "leve")], ("Cheia", "Leve"))
        texto("Na câmera do jogo, de frente e de costas", 26, cinza)
        for v in ("cheia", "leve"):
            fila([abre(f"{q}_{n}_{v}") for q in ("jf", "jc")], (v.capitalize() + ", frente", v.capitalize() + ", costas"))
    f = Image.new("RGB", (larg, sum(b.height for b in blocos)), fundo)
    y = 0
    for b in blocos:
        f.paste(b, (0, y))
        y += b.height
    f.save(saida, quality=88, optimize=True)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--trab", required=True)
    a.add_argument("--so", nargs="*", default=NOMES)
    a.add_argument("--que", nargs="*", default=["solo", "mao", "jogo", "folha"])
    a.add_argument("--quais", nargs="*", default=["conceito", "cheia", "leve"])
    a.add_argument("--amostras", type=int, default=48)
    a.add_argument("--escala", type=float, default=1.0)
    a = a.parse_args()
    trab = pathlib.Path(a.trab)
    trab.mkdir(parents=True, exist_ok=True)
    for n in a.so:
        if "solo" in a.que:
            solo(n, trab, a.amostras, a.escala, a.quais)
        if set(a.que) & {"mao", "jogo", "pega"} and n != "escudo":
            for v in [v for v in a.quais if v != "conceito"]:
                na_mao(n, trab, a.que, a.amostras, a.escala, v)
    if "folha" in a.que:
        folha(trab, AQUI / "renders" / "armas_modelo.jpg")


if __name__ == "__main__":
    main()
