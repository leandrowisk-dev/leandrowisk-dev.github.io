"""Varinha do Venâncio, refeita: duas opções com a mesma pega (A, osso fino; B, madeira negra). Só conceito: não escreve nenhum `.glb`.

    LACAIO_CACHE=<pasta> BRUXA_TRAB=<pasta> python3 varinha_3.py --trab <pasta> [--so A B] [--que solo mao pega lancar jogo mini folha]

Ferramentas, luzes e forma de segurar vêm das armas de maga da Bruxa do Fogo (`armas_2.py`); aqui ficam as duas varinhas, a mão dele e as
poses. Varinha em mm: origem no meio do punho, +Z para a ponta. Corpo: `venancio-cardo.glb`, só para leitura, sem o cajado.
"""
import argparse
import math
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
VEN = AQUI.parent
sys.path.insert(0, str(VEN.parent / "bruxa-do-fogo" / "conceitos"))

import armas_2 as Q  # noqa: E402  (põe os caminhos do estúdio)
from armas_2 import A, A3, C, Ba, Conjunto, Fo, K, No, P3b, Z, bate, bpy, curva, giro, peca, quinas, rgba, ruido, smax  # noqa: E402
from corpo import Pose  # noqa: E402

Ba.MODULOS += ("varinha_3",)
OP = "mixamorig:"
VERDE = "#3DFFC4"
K.LUME = VERDE                                                            # só neste processo: a luz dele é a dos mortos


# --------------------------------------------------------------------------
# Matéria
# --------------------------------------------------------------------------
def _luz(s, k, forca):
    e = s.n("Emission", e={"Color": s.mix(s.faixa(k, .1, .9), rgba("#0A9C78"), rgba("#4DFFCB")), "Strength": s.mat("MULTIPLY", k, forca)})
    e.name = "FOGO"
    return e


def osso(nome="osso_velho"):
    """Osso de ave, curtido de fumo e de mão. `escuro` (0 a 1) = quanto escureceu; `luz` = entalhe aceso."""
    s = No(nome)
    loc, q, su, k = s.atr("loc", True), s.atr("quina"), s.atr("dentro"), s.atr("escuro")
    n1, n2, n3 = s.ruido(loc, 34, 6, .65, (1, 1, .35)), s.ruido(loc, 210, 5, .7, (1, 1, .12)), s.ruido(loc, 75, 6, .72)
    c = s.mix(s.faixa(n1, .34, .66), rgba("#8A8068"), rgba("#5C5341"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .52, .64), .5), c, rgba("#2B241B"))                   # veios
    c = s.mix(s.mat("MULTIPLY", s.faixa(n3, .54, .70), .7), c, rgba("#382A1C"))                    # manchas
    e = s.faixa(s.mat("ADD", k, s.mat("MULTIPLY", s.mat("SUBTRACT", n1, .5), 1.0)), .12, .95)
    c = s.mix(e, c, s.mix(s.faixa(n3, .40, .66), rgba("#1E1712"), rgba("#3A2E22")))
    c = s.mix(s.mat("MULTIPLY", s.faixa(s.mat("ADD", q, s.mat("SUBTRACT", n3, .5)), .45, 1.0), .7), c, rgba("#ADA386"))
    c = s.mix(s.mat("MULTIPLY", su, .95), c, rgba("#120D09"))
    po = s.faixa(s.n("TexVoronoi", e={"Vector": s.n("VectorMath", operation="MULTIPLY", e={0: loc, 1: (1, 1, .38)}), "Scale": 620.}).outputs[0], .30, .16)
    po = s.mat("MULTIPLY", po, s.faixa(n3, .50, .62))                                               # poros abertos, aos grupos
    c = s.mix(po, c, rgba("#14100C"))
    b = s.n("Bump", e={"Strength": .85, "Distance": .0018, "Height": s.mat("SUBTRACT", s.mat("ADD", s.mat("MULTIPLY", n2, .5), s.mat("MULTIPLY", n3, .8)), po)}).outputs[0]
    p = s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": s.faixa(n3, .3, .7, .36, .62), "Normal": b, "Specular IOR Level": .45})
    return s.fim(s.n("AddShader", e={0: p, 1: _luz(s, s.atr("luz"), 2.0)}))


def madeira(nome="madeira_negra"):
    """Teixo quase preto, polido só onde a mão passa."""
    s = No(nome)
    loc, q, su = s.atr("loc", True), s.atr("quina"), s.atr("dentro")
    n1, n2, n3 = s.ruido(loc, 40, 5, .62, (1, 1, .10)), s.ruido(loc, 190, 6, .7, (1, 1, .05)), s.ruido(loc, 80, 6, .72)
    c = s.mix(s.faixa(n1, .32, .68), rgba("#2A221E"), rgba("#141110"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .50, .62), .7), c, rgba("#3D2B22"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n3, .58, .72), .45), c, rgba("#4B4540"))                   # pó cinzento nos poros
    c = s.mix(s.mat("MULTIPLY", s.faixa(s.mat("ADD", q, s.mat("SUBTRACT", n3, .5)), .45, 1.0), .75), c, rgba("#6E5A49"))
    c = s.mix(s.mat("MULTIPLY", su, .9), c, rgba("#070605"))
    b = s.n("Bump", e={"Strength": .75, "Distance": .0017, "Height": s.mat("ADD", n2, s.mat("MULTIPLY", n3, .5))}).outputs[0]
    p = s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": s.faixa(n3, .3, .7, .34, .60), "Normal": b, "Specular IOR Level": .5})
    return s.fim(s.n("AddShader", e={0: p, 1: _luz(s, s.atr("luz"), 2.0)}))


def frio():
    """A chama e as faúlhas da Bruxa passam a luz de mortos: mesma forma, outra cor, mais rala."""
    Fo.material(dens=17.0)
    for e, c in zip(next(n for n in bpy.data.materials["chama"].node_tree.nodes if n.type == "VALTORGB").color_ramp.elements,
                    ("#02201B", "#064438", "#0D8069", "#1FC79A", "#3DFFC4", "#B8FFE8")):
        e.color = rgba(c)
    Fo.material_faulha()
    m = next(n for n in bpy.data.materials["faulha"].node_tree.nodes if n.type == "MIX")
    a, b = [i for i in m.inputs if i.type == "RGBA"][:2]
    a.default_value, b.default_value = rgba("#0FAE88"), rgba("#7DFFDA")


def materiais():
    Q.materiais()
    osso()
    madeira()
    frio()


# --------------------------------------------------------------------------
# As duas varinhas
# --------------------------------------------------------------------------
def _eixo(qual):
    p = {"A": [(0, 0, -72), (0, 0, 30), (.8, .2, 90), (2.4, .4, 150), (3.0, .2, 210), (2.0, 0, 256), (.4, 0, 292)],         # o arco leve de um osso
         "B": [(0, 0, -74), (0, 0, 60), (0, 0, 150), (.4, .3, 230), (0, 0, 290)]}[qual]
    return curva(np.array(p, float), .7)


FUSO = dict(
    A=((-73, 10.4), (-68, 11.0), (-63, 11.4), (-57, 10.6), (-50, 9.3), (-44, 9.0), (-28, 10.6), (0, 11.2), (22, 10.2), (36, 8.6), (44, 8.2), (52, 8.6), (62, 8.0), (110, 6.6), (180, 5.1), (245, 3.5), (286, 2.0), (292, .8)),
    B=((-74, 9.6), (-70, 10.2), (-67, 10.6), (-61, 9.8), (-57, 7.6), (-53, 9.6), (-34, 11.0), (-4, 11.8), (20, 10.4), (32, 8.4), (36, 7.9), (39.5, 10.2), (43, 7.9), (47, 8.0), (57, 8.0), (60, 9.8), (63.5, 7.8), (70, 7.6), (120, 6.4), (190, 4.9), (250, 3.4), (284, 2.0), (290, .8)))


def _risco(u, z, z0, z1, meia=.55):
    """Entalhe fino: u = desvio de lado (mm), corre de z0 a z1. 1 no fundo, 0 fora."""
    return np.clip(1.6 - np.abs(u) / meia, 0, 1) * np.clip((z - z0) / 2.5, 0, 1) * np.clip((z1 - z) / 2.5, 0, 1)


def _lado(g, r, a):
    """Desvio em mm, à volta, a contar do ângulo `a`."""
    return ((g - a + math.pi) % (2 * math.pi) - math.pi) * r


def entalhes(qual, g, z, r):
    """(no punho, na haste): onde o ferro cortou. Os da haste é que levam luz."""
    rg = np.random.default_rng(12)
    punho, haste = np.zeros_like(z), np.zeros_like(z)
    if qual == "A":
        for zc in (27, 30.5):                                            # um par de cordões a fechar a pega
            punho = np.maximum(punho, np.clip(1.6 - np.abs(z - zc) / .6, 0, 1))
        for i, zc in enumerate((-35, -18, -1, 16)):                       # hastes de pena, como na escrita dele: não é letra nenhuma
            for j in range(9):
                h = rg.uniform(4, 7)
                punho = np.maximum(punho, _risco(_lado(g, r, (j + .5 * (i % 2)) * 2 * math.pi / 9) + .22 * (z - zc), z, zc - h, zc + h))
        for a in (.0, math.pi):                                          # o cálamo: uma linha de cada lado, com barbas curtas
            haste = np.maximum(haste, _risco(_lado(g, r, a), z, 66, 292, .42))
            for zc in np.arange(76, 246, 13.):
                for l in (1, -1):
                    u = _lado(g, r, a) * l
                    haste = np.maximum(haste, _risco(z - zc - 1.5 * u, u, .2, 4.2 - 2.4 * (zc - 76) / 170, .7) * (r > 2))
    else:
        for j in range(12):                                              # caneluras direitas do torno
            punho = np.maximum(punho, .9 * _risco(_lado(g, r, j * math.pi / 6), z, -47, 26, .7))
        for a in (math.pi / 6, math.pi / 6 + 2 * math.pi / 3, math.pi / 6 + 4 * math.pi / 3):      # um veio a direito em três das seis faces
            haste = np.maximum(haste, _risco(_lado(g, r, a), z, 100, 290, .42))
            for zc in (76, 81, 86, 91):                                  # quatro golpes de contagem
                haste = np.maximum(haste, _risco(z - zc, _lado(g, r, a) + 2.6, 0, 5.2, .6))
    return punho, haste


@peca
def vara(qual):
    from scipy.spatial import cKDTree
    c = _eixo(qual)
    t = cKDTree(c)

    def f(P):
        q, j = t.query(P, workers=C.FIOS)
        z = c[j, 2]
        e = P - c[j]
        g = np.arctan2(e[:, 1], e[:, 0])
        r = np.interp(z, *zip(*FUSO[qual]))
        h = np.clip((z - 62) / 14, 0, 1)
        if qual == "A":                                                  # osso de asa: um triângulo de cantos moles
            no = np.clip((-46 - z) / 16, 0, 1)                             # a junta do osso, gasta: dois lombos com um rego
            r = r * (1 + .075 * np.cos(3 * g) * (.35 + .65 * h) * (1 - no) + no * (.17 * np.cos(2 * g) - .13 * np.clip((-60 - z) / 12, 0, 1) * np.exp(-(np.abs(np.cos(g)) / .28) ** 2))) + .35 * ruido(P, (9, 9, 60), 31) + .10 * ruido(P, 4, 32)
        else:                                                            # haste de seis faces, como a tampa
            m = (g + math.pi / 6) % (math.pi / 3) - math.pi / 6
            r = r * ((1 - h) + h * .985 / np.maximum(np.cos(m), .9)) + .16 * ruido(P, (5, 5, 40), 33)
        pu, ha = entalhes(qual, g, z, r)
        d = (q - r + 1.15 * pu + np.minimum(.8, .34 * r) * ha).astype(np.float32) * .9
        return smax(d, -71.5 - P[:, 2] + (.5 * ruido(P, 9, 36) if qual == "A" else 0), 4.5)           # topo cortado, de quina mole
    return f, quinas(f, 1.1), (-17, -17, -78), (18, 18, 296), .50


def varinha(qual):
    c = Conjunto()
    p = vara(qual)
    eixo = _eixo(qual)
    k = np.clip(np.searchsorted(eixo[:, 2], p.V[:, 2]), 0, len(eixo) - 1)
    e, z = p.V - eixo[k], p.V[:, 2]
    g, r = np.arctan2(e[:, 1], e[:, 0]), np.interp(z, *zip(*FUSO[qual]))
    _, ha = entalhes(qual, g, z, r)
    luz = np.maximum(ha * np.clip(.25 + (z - 66) / 210, 0, 1), np.clip((z - 268) / 20, 0, 1))
    if qual == "A":
        c.poe(p, "osso_velho", luz=luz, escuro=np.clip(.68 + (z - 60) / 290, .60, 1))
    else:
        c.poe(p, "madeira_negra", luz=luz)
        an = bate([(6.5, 46.8), (9.0, 46.8), (9.7, 48.2), (9.7, 55.8), (9.0, 57.2), (6.5, 57.2)], .8, .15, .45, 34)
        c.poe(an, "osso_velho", luz=0., escuro=.12)                       # o anel de osso, com a mesma cor do cajado
        c.poe(bate([(0, -73.4), (3.8, -73.2), (5.6, -72.4), (5.8, -70.5), (0, -70)], .5, .25, .45, 35), "ferro")           # a cabeça do prego do caixão, batida rente
    c.lume = A3(*eixo[-1]) - [0, 0, 4]
    return c


# --------------------------------------------------------------------------
# O corpo dele: ossos do `.glb`, pose das ações e braço direito refeito
# --------------------------------------------------------------------------
class Dele(Pose):
    def __init__(s, arm, ma=None):
        MA = np.array(arm.matrix_world)
        s.rest = {b.name: MA @ np.array(b.matrix_local) for b in arm.data.bones}
        s.nomes = [n.replace(OP, "") for n in s.rest]
        s.i = {n: k for k, n in enumerate(s.nomes)}
        s.hd = np.array([m[:3, 3] for m in s.rest.values()])
        s.pai = np.array([s.i[b.parent.name.replace(OP, "")] if b.parent else -1 for b in arm.data.bones])
        s.E = {n: np.eye(3) for n in s.nomes}
        s.R, s.p = {}, {}
        for n, m in s.rest.items():
            D = MA @ np.array(arm.pose.bones[n].matrix) @ np.linalg.inv(m)
            s.R[n.replace(OP, "")] = D[:3, :3] / np.cbrt(np.linalg.det(D[:3, :3]))
            s.p[n.replace(OP, "")] = (MA @ np.array(arm.pose.bones[n].matrix))[:3, 3]

    def aplica(s, arm):
        """Só o braço direito muda; o resto fica como a ação o deixou."""
        inv = np.linalg.inv
        for n in s.nomes:
            if not n.startswith(("RightArm", "RightForeArm", "RightHand")):
                continue
            a, q = OP + n, arm.pose.bones[OP + n].parent.name
            D = np.eye(4)
            D[:3, :3], D[:3, 3] = s.R[n], s.p[n] - s.R[n] @ s.h0(n)
            pq = s.pai_mundo(arm, q)
            X = inv(inv(s.rest[q]) @ s.rest[a]) @ inv(pq) @ D @ s.rest[a]
            b = arm.pose.bones[a]
            b.rotation_mode = "QUATERNION"
            b.matrix_basis = Z.Matrix(X.tolist())
        bpy.context.view_layer.update()

    def pai_mundo(s, arm, q):
        n = q.replace(OP, "")
        if n.startswith(("RightArm", "RightForeArm", "RightHand")):
            D = np.eye(4)
            D[:3, :3], D[:3, 3] = s.R[n], s.p[n] - s.R[n] @ s.h0(n)
            return D @ s.rest[q]
        return np.array(arm.matrix_world) @ np.array(arm.pose.bones[q].matrix)


def corpo(acao, quadro_):
    """Traz o modelo sem o cajado e põe-no num quadro de uma ação já aprovada."""
    bpy.ops.import_scene.gltf(filepath=str(VEN / "venancio-cardo.glb"))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    malhas = [o for o in bpy.data.objects if o.type == "MESH" and o.find_armature() is arm]
    for o in [o for o in malhas if o.name.startswith("cajado")]:
        bpy.data.objects.remove(o, do_unlink=True)
    malhas = [o for o in bpy.data.objects if o.type == "MESH" and o.find_armature() is arm]
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(VEN / "acoes" / "venancio_acoes.glb"))
    ac = bpy.data.actions[acao]
    for o in set(bpy.data.objects) - antes:
        bpy.data.objects.remove(o, do_unlink=True)
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)
    arm.animation_data.action = ac
    if ac.slots:
        arm.animation_data.action_slot = ac.slots[0]
    bpy.context.scene.frame_set(int(quadro_), subframe=quadro_ % 1)
    bpy.context.view_layer.update()
    B_ = {b.name: b.matrix_basis.copy() for b in arm.pose.bones}
    arm.animation_data.action = None
    for b in arm.pose.bones:
        b.matrix_basis = B_[b.name]
    bpy.context.view_layer.update()
    return arm, malhas


# origem da varinha na mão (mm), rumo (graus), dobras do indicador, médio, anelar e mindinho, e polegar; achado por contato com a malha da mão dele
PEGA = (-104.5, -9.7, -32.2, 33.0, -5.6, 5.0, 5.0, 5.0, 20.0, 30.0, 48.3, 81.7, 86.7, 36.3, 88.0, 44.8, 15.0, 11.9, 35.0, 0.0, 0.0)
# ação de onde vem o corpo, quadro, punho (m), rumo da varinha, costas da mão, cotovelo
POSE = dict(guarda=("idle_light-loop", 1, (-.41, -.32, 1.18), (-.57, -.70, .43), (-.57, .77, .28), (-.33, -.34, -.88)),
            lancar=("wand_1", 7, (-.63, -.31, 1.28), (-.72, -.67, .15), (-.52, .78, .35), (-.68, .25, -.69)))


def risco(ponta, forte=1.0):
    """O traço frio que a ponta deixa no ar, como quem escreve: é efeito do jogo, não é a varinha."""
    p = [(0, 0, 0, .009), (-.05, .01, .030, .013), (-.12, .03, .030, .015), (-.19, .05, -.030, .016), (-.225, .07, -.13, .014), (-.20, .09, -.23, .010), (-.14, .10, -.29, .004)]
    P3b.solto(Z, ponta, [[(x * forte, y * forte, z * forte, r) for x, y, z, r in p]], 9, .0024, [((-.10, 0, .02), 1.0), ((-.2, 0, -.12), .8)],
              rastro=True, torce=(.006, .006, .003), solta=.08, come=.30)


def lume(ponta):
    """Halo curto na ponta: sem chama, para não parecer a varinha da Bruxa."""
    Z.luz("POINT", ponta, None, .55, .012, Z.lin(VERDE), "luz_fogo")


def cena(qual, qp):
    Z.limpar()
    Z.NEVOA = K.NEVOA
    materiais()
    acao, qd, punho, rumo, costas, cotovelo = POSE[qp]
    arm, malhas = corpo(acao, qd)
    e = Dele(arm)
    Q.PEGA = PEGA
    R, t = Q.empunha(e, A3(*punho), rumo, costas, cotovelo)
    e.aplica(arm)
    dep = bpy.context.evaluated_depsgraph_get()
    for o in malhas:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dep), preserve_all_data_layers=True, depsgraph=dep)
        n = bpy.data.objects.new("fig_" + o.name, me)
        bpy.context.scene.collection.objects.link(n)
        n.matrix_world = o.matrix_world.copy()
    for o in (*malhas, arm):
        bpy.data.objects.remove(o, do_unlink=True)
    c = varinha(qual)
    c.monta(R, t)
    p = R @ (c.lume / 1000) + t
    lume(p)
    risco(p, 1.0 if qp == "guarda" else 1.25)
    bpy.context.view_layer.update()
    return R, t


def tira_risco():
    for o in [o for o in bpy.data.objects if "rastro" in o]:
        bpy.data.objects.remove(o, do_unlink=True)


# --------------------------------------------------------------------------
# Fotografias
# --------------------------------------------------------------------------
def solo(qual, trab, k, am):
    Z.limpar()
    materiais()
    R = giro((0, 1, 0), 17) @ giro((0, 0, 1), {"A": -72, "B": -112}[qual])         # um entalhe virado para quem vê
    c = varinha(qual)
    c.monta(R)
    lume(R @ (c.lume / 1000))
    al = R @ A3(0, 0, .110)
    A.luzes_solo(1.15, al)
    Z.camera(Z.Vector(tuple(al)) + Z.orbita(0, 6, 6), tuple(al), fov=math.degrees(2 * math.atan(.43 / 12)))
    K.bate(Z, trab / f"solo_{qual}.png", (int(900 * k), int(1200 * k)), am, .35)
    for n, z in (("punho", .010), ("ponta", .205)):
        p = R @ A3(0, 0, z)
        Z.camera(Z.Vector(tuple(p)) + Z.orbita(-14, 14, 6), tuple(p), fov=math.degrees(2 * math.atan(.20 / 12)))
        K.bate(Z, trab / f"{n}_{qual}.png", (int(700 * k), int(900 * k)), am, .35)


DEDOS = ((60, 10), (12, 50))


def na_mao(qual, trab, k, am, quais):
    if {"mao", "pega", "jogo"} & set(quais):
        R, t = cena(qual, "guarda")
        P3b.chao(Z)
        if "mao" in quais:
            al = (-.27, 0, .93)
            A.luz(14, 1.1)
            Z.camera(Z.Vector(al) + Z.orbita(14, 5, 9.5), al, fov=math.degrees(2 * math.atan(2.2 / 19)))
            K.bate(Z, trab / f"mao_{qual}.png", (int(1000 * k), int(1350 * k)), am, .35)
        if "jogo" in quais:
            for q, a in (("jf", 14), ("jc", 194)):
                al = (-.18, 0, .95)
                A.luz(a, 1.2)
                Z.camera(Z.Vector(al) + Z.orbita(a, 42, 14), al, fov=10.0)
                K.bate(Z, trab / f"{q}_{qual}.png", (int(660 * k), int(840 * k)), am, .30)
        if "pega" in quais:
            tira_risco()
            p = R @ A3(0, 0, .045) + t
            for a, el in DEDOS:
                A.luz(a, 1.1)
                Z.camera(Z.Vector(tuple(p)) + Z.orbita(a, el, 6), tuple(p), fov=3.0)
                K.bate(Z, trab / f"pega_{qual}_{a}.png", (int(940 * k), int(760 * k)), am, .35)
    if "lancar" in quais:
        cena(qual, "lancar")
        P3b.chao(Z)
        al = (-.40, -.10, 1.12)
        A.luz(34, 1.1)
        Z.camera(Z.Vector(al) + Z.orbita(34, 5, 9.5), al, fov=math.degrees(2 * math.atan(1.55 / 19)))
        K.bate(Z, trab / f"lancar_{qual}.png", (int(1100 * k), int(1100 * k)), am, .35)
        for q, a in (("lf", 14), ("lc", 194), ("ld", 135)):                # a do jogo, a lançar: ver se o capuz tapa
            al = (-.24, -.1, .95)
            A.luz(a, 1.2)
            Z.camera(Z.Vector(al) + Z.orbita(a, 42, 14), al, fov=10.0)
            K.bate(Z, trab / f"{q}_{qual}.png", (int(660 * k), int(840 * k)), am, .30)


def vizinhas(trab, k, am):
    """A varinha atual dele e a da Bruxa, com a mesma luz, só para comparar."""
    Q.vizinho("v_varinha", trab, k, am)
    K.LUME = "#FF9A3C"
    Q.materiais()
    Q.solo("varinha", trab, k, am, ["solo"])
    (trab / "solo_varinha.png").replace(trab / "solo_bruxa.png")
    K.LUME = VERDE


TEXTO = dict(A=("A. Osso fino", "Um só osso comprido, escurecido pela mão. Punho entalhado com os traços da escrita dele.", "0,36 m · uma peça só"),
             B=("B. Madeira negra", "Teixo de caixão, torneado, quase preto. Um anel de osso separa o punho da haste.", "0,36 m · haste de seis faces"))


def folha(trab):
    from PIL import Image, ImageDraw

    import folha as Fl
    L, M, G = 1000, 20, 16
    w = (L - 2 * M - G) // 2
    fundo, claro, cinza, luz = (21, 23, 29), (241, 238, 228), (178, 182, 190), (90, 226, 186)
    T = Image.new("RGB", (L, 6000), fundo)
    d = ImageDraw.Draw(T)
    abre = lambda n: Image.open(trab / f"{n}.png").convert("RGB")  # noqa: E731

    def texto(x, y, t, tam, cor, larg):
        f, li = Fl.letra(tam), [""]
        for p in t.split():
            if f.getlength(li[-1] + " " + p) < larg:
                li[-1] = (li[-1] + " " + p).strip()
            else:
                li.append(p)
        for i, q in enumerate(li):
            d.text((x, y + i * int(tam * 1.24)), q, font=f, fill=cor)
        return y + len(li) * int(tam * 1.24)
    y = texto(M, 18, "Varinha do Venâncio: refeita", 52, claro, L) + 4
    y = texto(M, y, "Desenho para escolher. Ainda não é o modelo do jogo. A mão segura igual nas duas.", 26, cinza, L - 2 * M) + 22
    ys = []
    for i, q in enumerate("AB"):
        x = M + i * (w + G)
        a = texto(x, y, TEXTO[q][0], 44, claro, w) + 2
        a = texto(x, a, TEXTO[q][1], 26, cinza, w) + 4
        ys.append(texto(x, a, TEXTO[q][2], 24, luz, w))
    y = max(ys) + 14

    def par(nomes, alt, leg=None, cols=1):
        nonlocal y
        for i, q in enumerate("AB"):
            u = (w - (cols - 1) * 8) // cols
            for c, n in enumerate(nomes):
                x = M + i * (w + G) + c * (u + 8)
                T.paste(Fl.recorta(abre(f"{n[0]}_{q}{n[1]}"), u, alt), (x, y))
                if leg:
                    d.text((x, y + alt + 5), leg[c], font=Fl.letra(22), fill=cinza)
        y += alt + (40 if leg else 12)
    par([("solo", "")], 600)
    par([("punho", ""), ("ponta", "")], 300, ("O punho", "A ponta"), 2)
    par([("mao", "")], 620, ("Na mão dele",))
    par([("pega", "_60")], 370, ("Como ele segura",))
    par([("pega", "_12")], 340, ("Vista de cima",))
    par([("lancar", "")], 470, ("Lançando, de braço estendido",))
    par([("jf", ""), ("jc", "")], 300, ("No jogo, de frente", "De costas"), 2)
    par([("lf", ""), ("lc", "")], 300, ("Lançando no jogo", "De costas"), 2)
    y = texto(M, y + 12, "Em miniatura", 38, claro, L) + 8
    ps = []
    for n in ("v_varinha", "A", "B", "bruxa"):
        if n in "AB":
            im = abre(f"solo_{n}")
            q = Image.new("RGB", (im.height, im.height), im.getpixel((4, im.height // 2)))
            q.paste(im, ((im.height - im.width) // 2, 0))
            ps.append(q.resize((64, 64), Image.LANCZOS))
        else:
            ps.append(Q.mini(trab / f"solo_{n}.png"))
    for n in ("jf_A", "jf_B"):
        im = abre(n)
        ps.append(im.crop((0, (im.height - im.width) // 2, im.width, (im.height + im.width) // 2)).resize((64, 64), Image.LANCZOS))
    u = (L - 2 * M - 5 * 12) // 6
    for i, (p, t) in enumerate(zip(ps, ("A atual", "A", "B", "Da Bruxa", "A na mão", "B na mão"))):
        x = M + i * (u + 12)
        T.paste(p.resize((128, 128), Image.NEAREST), (x, y))
        d.text((x, y + 134), t, font=Fl.letra(22), fill=cinza)
    y += 180
    T = T.crop((0, 0, L, y))
    print("[folha]", T.size)
    Fl.grava(T, AQUI / "varinha_3.jpg", 3.0e6)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--trab", required=True)
    a.add_argument("--so", nargs="*", default=["A", "B"])
    a.add_argument("--que", nargs="*", default=["solo", "mao", "pega", "lancar", "jogo", "mini", "folha"])
    a.add_argument("--k", type=float, default=.55)
    a.add_argument("--am", type=int, default=36)
    a = a.parse_args()
    trab = pathlib.Path(a.trab)
    trab.mkdir(parents=True, exist_ok=True)
    for q in a.so:
        if "solo" in a.que:
            solo(q, trab, a.k, a.am)
        na_mao(q, trab, a.k, a.am, a.que)
    if "mini" in a.que:
        vizinhas(trab, a.k, a.am)
    if "folha" in a.que:
        folha(trab)


if __name__ == "__main__":
    main()
