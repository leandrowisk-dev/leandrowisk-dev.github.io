"""Imagens de prova, tiradas dos ficheiros entregues, com a luz e o chão dos desenhos aprovados.

    python3 provas.py ver --pose desenho --az 14 200 [--versao leve] [--alvo x y z] [--escala m] [--saida x.png]
    python3 provas.py costas | frente | vistas | closes | axila | capa | jogo | cinza | contorno | armas | folha
    python3 provas.py tudo
"""
import argparse
import math

import numpy as np

import modelo as M
import esqueleto as E
import poses
import palco as P
from esqueleto import A3, giro

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

Z, K = P.Z, P.K
RENDERS, TRAB, CONCEITOS = E.AQUI / "renders", E.TRAB, E.AQUI / "conceitos"
VEU = {}


def veste(versao):
    if versao not in VEU:
        VEU[versao] = M.tudo(versao)
    return VEU[versao]


def em_pose(pose, versao="cheia"):
    e = E.Esqueleto()
    # a capa assenta-se na versão cheia; a leve usa os mesmos ângulos
    e.roupa = veste("cheia")
    (poses.POSES[pose] if isinstance(pose, str) else pose)(e)
    return e


def poe(pose, versao="cheia", lugar=(0, 0, 0), roda=0):
    """Traz o `.glb` e põe-no na pose pelos ossos."""
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(E.AQUI / f"{M.NOME[versao]}.glb"))
    novos = [o for o in bpy.data.objects if o not in antes]
    arm = next(o for o in novos if o.type == "ARMATURE")
    ma = next(o for o in novos if o.type == "MESH" and o.find_armature() is arm)
    for o in novos:
        if o not in (arm, ma):
            bpy.data.objects.remove(o)
    e = em_pose(pose, versao)
    D = {(k if k.startswith("sec_") else E.P + k): m for k, m in e.matrizes().items()}
    MA = np.array(arm.matrix_world)
    rest = {b.name: MA @ np.array(b.matrix_local) for b in arm.data.bones}
    Q = {n: D[n] @ rest[n] for n in rest}
    for b in arm.data.bones:
        n = b.name
        X = np.linalg.inv(np.linalg.inv(rest[b.parent.name]) @ rest[n]) @ np.linalg.inv(Q[b.parent.name]) @ Q[n] if b.parent else np.linalg.inv(rest[n]) @ Q[n]
        arm.pose.bones[n].rotation_mode = "QUATERNION"
        arm.pose.bones[n].matrix_basis = Matrix(X.tolist())
    G = np.eye(4)
    G[:3, :3], G[:3, 3] = giro((0, 0, 1), roda), lugar
    arm.matrix_world = Matrix((G @ MA).tolist())
    arm.hide_render = True
    bpy.context.view_layer.update()
    ma.name = "fig_cacador"
    return ma, arm, e


def chao(escuro=None):
    if escuro is None:
        K.atras = lambda _: A3(0, 0, 0)
        P.couros.materiais()
        K.chao(Z, None)
        return
    me = bpy.data.meshes.new("chao")
    s = 60
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("chao", me)
    bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new("chao")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (escuro, escuro, escuro * 1.1, 1), .95
    me.materials.append(m)


def tira_foto(arq, al, az, el, px, am=24, escala=None, fov=None, dist=8.5, k=1.0, exp=.25, luz=True):
    if luz:
        Z.tirar("luz")
        for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
            bpy.data.objects.remove(o, do_unlink=True)
        P.luzes(az, onde=(al[0], al[1], al[2] - .97), k=k)
    Z.ambiente("#8A90A2", .24, P.NEVOA, P.NOITE)
    v = Vector(tuple(map(float, al)))
    Z.camera(v + Z.orbita(az, el, dist), v, fov=fov, escala=escala)
    Z.render(arq, px, am, exp)
    return Image.open(arq).convert("RGB")


def cola(ims, colunas=None, fundo=(24, 25, 28)):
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
    return W


def letra(t):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", t)
    except OSError:
        return ImageFont.load_default(size=t)


def legenda(im, txt, t=22):
    d = ImageDraw.Draw(im)
    d.text((10, 8), txt, fill=(235, 235, 238), font=letra(t), stroke_width=2, stroke_fill=(20, 20, 24))
    return im


def apaga():
    """Multiplicador a 0."""
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Strength"].default_value != 1.0 or n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Color"].is_linked:
                    n.inputs["Emission Strength"].default_value = 0


def ver(a):
    Z.limpar()
    poe(a.pose, a.versao)
    chao(.05)
    cola([tira_foto(TRAB / "_v.png", a.alvo, z, a.el, a.px, a.am, escala=a.escala) for z in a.az]).save(a.saida)


def grande(az, az2, saida, px, am, costas=(-1.06, .30), centro=(-.53, .95), fov=15.0, el=4, versao="cheia"):
    """A mesma pose, as mesmas câmaras e a mesma luz da imagem aprovada."""
    Z.limpar()
    d, fu = K.direitos(az)
    onde = d * costas[0] + fu * costas[1]
    a, *_ = poe("desenho", versao)
    b, *_ = poe("desenho", versao, onde, az - az2)
    K.atras = lambda _: onde
    P.couros.materiais()
    K.chao(Z, None)
    ch = [o for o in bpy.data.objects if o.name.startswith("chao")]
    P.luzes(az, so=K.colecao("frente", [a] + ch))
    P.luzes(az, onde, 1.0, K.colecao("tras", [b]))
    Z.ambiente("#8A90A2", .24, P.NEVOA, P.NOITE)
    al = Vector(tuple(d * centro[0] + A3(0, 0, centro[1])))
    Z.camera(al + Z.orbita(az, el, P.MIRA), al, fov=fov)
    Z.render(saida, px, am, .25)
    return Image.open(saida).convert("RGB")


def lado(desenho, saida, feito):
    a = Image.open(CONCEITOS / desenho).convert("RGB").resize(feito.size, Image.LANCZOS)
    cola([legenda(a, "Desenho aprovado", 30), legenda(feito.copy(), "Modelo", 30)]).save(saida, quality=90)


def costas(px=(1380, 1080), am=40):
    lado("capa_b.png", RENDERS / "lado_costas.jpg", grande(222, 176, TRAB / "costas.png", px, am))


def frente(px=(1380, 1080), am=40):
    lado("proposta_1.png", RENDERS / "lado_frente.jpg", grande(14, 168, TRAB / "frente.png", px, am))


def vistas():
    """T-pose e a pose do desenho, quatro vistas, cheia em cima e leve em baixo."""
    for pose, px, esc in (("descanso", (620, 600), 2.08), ("desenho", (470, 600), 2.08)):
        ims = []
        for v in ("cheia", "leve"):
            Z.limpar()
            poe(pose, v)
            chao(.05)
            for z in (0, 90, 180, 225):
                ims.append(legenda(tira_foto(TRAB / "_v.png", (0, 0, .95), z, 4, px, 24, escala=esc), f"{v} {z}"))
        cola(ims, 4).save(RENDERS / f"vistas_{'tpose' if pose == 'descanso' else 'pose_1'}.jpg", quality=88)


def closes():
    Z.limpar()
    _, _, e = poe("desenho")
    chao(.05)
    ce = e.leva("Head", A3(0, -.05, 1.755))
    q = lambda n, *p: e.leva(n, A3(*p))  # noqa: E731
    lv = lambda g: g + math.degrees(math.atan2(e.R["Head"][1, 1] * 0 + -e.R["Head"][0, 1], e.R["Head"][1, 1]))  # noqa: E731
    ims = [tira_foto(TRAB / "_v.png", al, z, el, (560, 560), 40, escala=s) for al, z, el, s in (
        (ce, lv(0), 2, .36), (ce, lv(90), 2, .36), (q("Spine2", 0, .11, 1.44), 190, 6, .52), (q("Hips", 0, .05, 1.10), 200, 4, .56),
        (q("Spine2", .02, -.12, 1.47), 20, 6, .44), (q("Hips", 0, -.1, 1.05), 15, 4, .58), (q("LeftFoot", .2, -.08, .16), 75, 12, .56), (e.p["LeftHand"], 40, 10, .36))]
    cola(ims, 4).save(RENDERS / "closes.jpg", quality=88)


def axila():
    ims = []
    for g in (0, 90, 140):
        Z.limpar()
        _, _, e = poe(f"braco_{g}")
        chao(.05)
        p = e.p["LeftArm"] + [-.03, 0, -.07]
        for z, el in ((18, -4), (160, -4)):
            ims.append(legenda(tira_foto(TRAB / "_v.png", p, z, el, (560, 560), 32, escala=.62), f"braço {g}"))
    for g in (0, 90, 140):
        Z.limpar()
        _, _, e = poe(f"braco_d_{g}")
        chao(.05)
        p = e.p["RightArm"] + [.05, 0, .03]
        for z, el in ((-18, 8), (-160, 8)):
            ims.append(legenda(tira_foto(TRAB / "_v.png", p, z, el, (560, 560), 32, escala=.66), f"ombreira {g}"))
    cola(ims, 6).save(RENDERS / "axila_e_ombreira.jpg", quality=88)


MEXE = ("corrida_e", "corrida_d", "impulso", "agachado", "rola_60", "rola_150", "rola_240")


def capa():
    import medir
    ims = []
    for n in MEXE:
        Z.limpar()
        _, _, e = poe(n)
        chao(.05)
        f = medir.folga_capa(e, veste("cheia"))
        c = e.p["Hips"] + [0, .10, 0]
        c[2] = max(.55, min(c[2], .95))
        for z in (100, 205):
            ims.append(legenda(tira_foto(TRAB / "_v.png", c, z, 5, (430, 480), 24, escala=1.95), f"{n}  folga {f:.0f} mm", 18))
    cola(ims, 4).save(RENDERS / "capa_a_mexer.jpg", quality=88)


def jogo(px=(620, 620)):
    ims = []
    for v in ("cheia", "leve"):
        for z in (180, 0):
            Z.limpar()
            poe("desenho", v)
            chao(.018)
            ims.append(legenda(tira_foto(TRAB / f"jogo_{v}_{z}.png", (0, 0, .85), z + 8, 42, px, 32, fov=11.5, dist=11, k=.45), f"{v}, acesa"))
            apaga()
            ims.append(legenda(tira_foto(TRAB / "_v.png", (0, 0, .85), z + 8, 42, px, 32, fov=11.5, dist=11, k=.45), f"{v}, apagada"))
    cola(ims, 4).save(RENDERS / "camera_do_jogo.jpg", quality=88)


def cinza():
    """Cada matéria pelo seu claro-escuro, sem cor."""
    Z.limpar()
    poe("desenho")
    chao(.05)
    ims = [tira_foto(TRAB / "_v.png", (0, 0, .95), z, 4, (480, 620), 32, escala=2.05).convert("L").convert("RGB") for z in (14, 90, 176, 222)]
    cola(ims).save(RENDERS / "em_cinza.jpg", quality=88)


def _silhueta(carrega, alto=64):
    Z.limpar()
    carrega()
    Z.ambiente("#FFFFFF", 0, "#FFFFFF")
    s = bpy.context.scene
    al = Vector((0, 0, 1.0))
    Z.camera(al + Z.orbita(200, 24, 9), al, escala=2.3)
    Z.render(TRAB / "_s.png", (512, 512), 4, 0, transparente=True)
    del s
    im = Image.open(TRAB / "_s.png").split()[3]
    return Image.eval(im.resize((alto, alto), Image.LANCZOS), lambda v: 255 - v).convert("RGB")


def contorno():
    """64 px ao lado de Venâncio, do Cavaleiro e da Bruxa; os outros na pose em que o ficheiro vem."""
    def outro(slug):
        def f():
            bpy.ops.import_scene.gltf(filepath=str(E.RAIZ / "personagens" / slug / f"{slug}.glb"))
            arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
            for o in list(bpy.data.objects):
                if o.type == "MESH" and o.find_armature() is None and o.parent is None:
                    bpy.data.objects.remove(o)
            for n, k in (("LeftArm", 1), ("RightArm", -1)):           # braços descidos, para se compararem
                b = next((b for b in arm.pose.bones if b.name.endswith(n) and "Fore" not in b.name), None)
                if b is not None:
                    Mx = b.matrix.copy()
                    eixo = (arm.matrix_world.inverted().to_3x3() @ Vector((0, 1, 0))).normalized()
                    b.matrix = Matrix.Translation(Mx.translation) @ Matrix.Rotation(math.radians(70 * k), 4, eixo) @ Matrix.Translation(-Mx.translation) @ Mx
            bpy.context.view_layer.update()
        return f
    figs = [("Caçador", lambda: poe("desenho")), ("a correr", lambda: poe("corrida_e")), ("Venâncio", outro("venancio-cardo")), ("Cavaleiro", outro("cavaleiro-da-morte")), ("Bruxa", outro("bruxa-do-fogo"))]
    ims = []
    for nome, f in figs:
        s = _silhueta(f)
        W = Image.new("RGB", (300, 360), (255, 255, 255))
        W.paste(s.resize((256, 256), Image.NEAREST), (22, 30))
        W.paste(s, (118, 290))
        ImageDraw.Draw(W).text((10, 4), nome, fill=(20, 20, 20), font=letra(20))
        ims.append(W)
    cola(ims).save(RENDERS / "contorno_64.png")


CAIXAS = {"arco": [((-.27, .04, 1.06), (.05, .10, .45), 20)], "adagas": [((.245, .02, 1.05), (.03, .05, .30), 8), ((-.245, .02, 1.05), (.03, .05, .30), 8)],
          "besta": [((-.25, .02, 1.04), (.07, .16, .30), 8), ((.25, .02, 1.04), (.04, .12, .10), 0)], "armadilhas": [((.26, .05, .98), (.06, .18, .18), 0)]}


def caixa_da_arma(conj, e):
    """Cantos (8 x 3) de cada caixa, presa à anca. A boca é o meio da face de cima."""
    out = []
    for boca, (x, y, z), g in CAIXAS[conj]:
        c = np.array([(a, b, h) for a in (-x / 2, x / 2) for b in (-y / 2, y / 2) for h in (-z, 0)])
        if conj == "armadilhas":
            c[:, 2] += z / 2
        c = c @ giro((1, 0, 0), g).T + boca
        c[:, 0] += math.copysign(x / 2, boca[0])                       # encosta por fora do cinto
        out.append(e.leva("Hips", c))
    return out


def armas():
    ims = []
    for pose, z in (("desenho", 200), ("corrida_e", 215)):
        for conj in CAIXAS:
            Z.limpar()
            _, _, e = poe(pose)
            chao(.05)
            m = bpy.data.materials.new("caixa")
            m.use_nodes = True
            m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.35, .42, .55, 1)
            for V in caixa_da_arma(conj, e):
                me = bpy.data.meshes.new("caixa")
                me.from_pydata(V.tolist(), [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
                me.materials.append(m)
                bpy.context.scene.collection.objects.link(bpy.data.objects.new("caixa", me))
            ims.append(legenda(tira_foto(TRAB / "_v.png", (0, .05, .95), z, 6, (430, 560), 24, escala=2.05), conj))
    cola(ims, 4).save(RENDERS / "armas_na_anca.jpg", quality=88)


def folha():
    """Para o telemóvel: 900 px de largo."""
    L, f = 900, (24, 25, 28)
    def corta(im, x0, x1, y0=.09, y1=.97, larg=L // 2 - 6):  # noqa: E306
        w, h = im.size
        c = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
        return c.resize((larg, c.height * larg // c.width), Image.LANCZOS)
    b0, b1 = Image.open(CONCEITOS / "capa_b.png").convert("RGB"), Image.open(TRAB / "costas.png").convert("RGB")
    a0, a1 = Image.open(CONCEITOS / "proposta_1.png").convert("RGB"), Image.open(TRAB / "frente.png").convert("RGB")
    Z.limpar()
    poe("desenho")
    chao(.018)
    j = tira_foto(TRAB / "_v.png", (0, 0, .90), 188, 42, (L, 860), 40, fov=10.0, dist=11, k=.5)
    filas = [("Costas", corta(b0, .17, .50), corta(b1, .17, .50)), ("Frente (no desenho, a capa antiga)", corta(a0, .50, .87), corta(a1, .50, .87))]
    H = 76 + sum(44 + a.height + 12 for _, a, _ in filas) + 44 + j.height
    W = Image.new("RGB", (L, H), f)
    d = ImageDraw.Draw(W)
    d.text((14, 8), "Caçador Sombrio: a forma em 3D", fill=(240, 240, 244), font=letra(32))
    d.text((14, 48), "Cores simples, ainda sem a pintura final", fill=(170, 172, 180), font=letra(20))
    y = 76
    for nome, a, b in filas:
        d.text((14, y + 8), nome, fill=(215, 215, 222), font=letra(24))
        y += 44
        W.paste(legenda(a.copy(), "Desenho", 24), (0, y))
        W.paste(legenda(b.copy(), "Modelo 3D", 24), (L // 2 + 6, y))
        y += a.height + 12
    d.text((14, y + 8), "No jogo, de costas", fill=(215, 215, 222), font=letra(24))
    W.paste(j, (0, y + 44))
    W.save(RENDERS / "folha_forma.jpg", quality=88)


if __name__ == "__main__":
    F = dict(costas=costas, frente=frente, vistas=vistas, closes=closes, axila=axila, capa=capa, jogo=jogo, cinza=cinza, contorno=contorno, armas=armas, folha=folha)
    a = argparse.ArgumentParser()
    a.add_argument("que", choices=["ver", "tudo", *F])
    a.add_argument("--pose", default="desenho")
    a.add_argument("--versao", default="cheia")
    a.add_argument("--az", type=float, nargs="+", default=[14])
    a.add_argument("--el", type=float, default=4)
    a.add_argument("--alvo", type=float, nargs=3, default=(0, 0, .95))
    a.add_argument("--escala", type=float, default=2.05)
    a.add_argument("--px", type=int, nargs=2, default=(480, 620))
    a.add_argument("--am", type=int, default=16)
    a.add_argument("--saida", default=str(TRAB / "ver.png"))
    a = a.parse_args()
    RENDERS.mkdir(exist_ok=True)
    TRAB.mkdir(parents=True, exist_ok=True)
    if a.que == "ver":
        ver(a)
    else:
        for n in F if a.que == "tudo" else (a.que,):
            print(n, flush=True)
            F[n]()
