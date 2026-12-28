"""O corpo da Bruxa do Fogo: base humana do estúdio (dados CC0 do MakeHuman), 52 anos, seca e rija. Metros, frente -Y.

Aproveita a `Pose` do Cavaleiro (`cavaleiro-da-morte/conceitos/corpo.py`) com outras medidas e com os olhos na malha.
"""
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "cavaleiro-da-morte" / "conceitos"))
sys.path.insert(0, str(AQUI))

import corpo as Q  # noqa: E402
import campo as C  # noqa: E402
from corpo import A3, giro  # noqa: E402,F401
from cavalo import unit  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

MULHER = {"gender": 0.0, "age": .70, "muscle": .68, "weight": .45, "height": .62, "proportions": .72, "cupsize": .30, "firmness": .45,
          "race": {"caucasian": .88, "african": .08, "asian": .04},
          "alvos": {"torso/measure-shoulder-dist-incr": .30, "torso/measure-bust-circ-decr": .30, "torso/torso-muscle-dorsi-incr": .2, "torso/measure-waist-circ-decr": .55, "hip/hip-scale-horiz-incr": .40, "neck/neck-scale-horiz-decr": .45, "neck/neck-scale-depth-decr": .3,
                    "arms/l-lowerarm-muscle-incr": .7, "arms/r-lowerarm-muscle-incr": .7, "neck/neck-scale-vert-incr": .08,}}
U = "expression/units/caucasian/"
ROSTO = {"head/head-oval": .45, "head/head-invertedtriangular": .35, "head/head-scale-horiz-decr": .15, "head/head-fat-decr": .25,
         "cheek/l-cheek-bones-incr": 1.0, "cheek/r-cheek-bones-incr": 1.0, "cheek/l-cheek-trans-up": .25, "cheek/r-cheek-trans-up": .25,
         "cheek/l-cheek-inner-decr": .45, "cheek/r-cheek-inner-decr": .45, "cheek/l-cheek-volume-decr": .55, "cheek/r-cheek-volume-decr": .55,
         "chin/chin-width-decr": .75, "chin/chin-bones-decr": .5, "chin/chin-prominent-incr": .15, "nose/nose-hump-incr": .25, "nose/nose-scale-horiz-decr": .30,
         "nose/nose-width2-decr": .3, "nose/nose-volume-decr": .2, "mouth/mouth-laugh-lines-in": .30, "mouth/mouth-upperlip-volume-incr": .30, "mouth/mouth-lowerlip-volume-incr": .30,
         "eyes/l-eye-scale-incr": .30, "eyes/r-eye-scale-incr": .30, "eyes/l-eye-corner2-up": .4, "eyes/r-eye-corner2-up": .4,
         "eyebrows/eyebrows-angle-down": .45, U + "eyebrows-left-down": .62, U + "eyebrows-right-down": .62, U + "eyebrows-left-extern-up": .30, U + "eyebrows-right-extern-up": .15,
         U + "eye-left-slit": .55, U + "eye-right-slit": .60, U + "mouth-corner-puller": .55, "asym/asym-mouth-1-r": .45}
ALTO = 1.70
SOLA = .020
Q.ESTICA, Q.MAO = 1.035, 1.06


def descanso(altura=ALTO):
    def conta():
        import bpy
        import humano as H
        m, o = bpy.data.materials.new("_pele"), bpy.data.materials.new("_olho")
        corpo, arm = H.criar_humano({**MULHER, "alvos": {**MULHER["alvos"], **ROSTO}}, m, olhos=o, altura_m=altura)
        H.tpose(arm)
        me = corpo.data
        V = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", V)
        me.calc_loop_triangles()
        F = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", F)
        mi = np.empty(len(me.loop_triangles), np.int32)
        me.loop_triangles.foreach_get("material_index", mi)
        nomes = [b.name.replace(Q.P, "") for b in arm.data.bones]
        hd = np.array([b.head_local for b in arm.data.bones])
        tl = np.array([b.tail_local for b in arm.data.bones])
        pai = np.array([nomes.index(b.parent.name.replace(Q.P, "")) if b.parent else -1 for b in arm.data.bones])
        W = np.zeros((len(me.vertices), len(nomes)), np.float32)
        gi = {g.index: nomes.index(g.name.replace(Q.P, "")) for g in corpo.vertex_groups if g.name.replace(Q.P, "") in nomes}
        for v in me.vertices:
            for g in v.groups:
                if g.group in gi:
                    W[v.index, gi[g.group]] = g.weight
        W /= W.sum(1, keepdims=True) + 1e-9
        for x in (corpo, arm):
            bpy.data.objects.remove(x, do_unlink=True)
        return V.reshape(-1, 3), F.reshape(-1, 3), np.array(nomes), hd, tl, pai, W, mi
    return C.guardar("bru_corpo", conta, repr(MULHER), repr(ROSTO), altura)


class Pose(Q.Pose):
    def __init__(s, altura=ALTO):
        *_, s.mi = descanso(altura)
        velho, Q.descanso = Q.descanso, lambda a: descanso(a)[:7]
        try:
            super().__init__(altura)
        finally:
            Q.descanso = velho
        s.N0 = C.normais(s.V0, s.F[s.mi == 0])
        us = np.unique(s.F[s.mi == 0])
        s._t = cKDTree(s.V0[us])
        s._us = us

    def pesos(s, V0, k=10, larga=.02):
        """Pesos de pele para pontos em descanso (m), pela vizinhança do corpo."""
        d, i = s._t.query(V0, k=k)
        w = np.exp(-(d / larga) ** 2 / 2) + 1e-6 / (d + 1e-3)
        w /= w.sum(1, keepdims=True)
        return np.einsum("vk,vkj->vj", w, s.W[s._us][i])

    def veste(s, V0, N0=None, W=None):
        """Leva pontos em descanso (m) ao mundo com pesos misturados."""
        W = s.pesos(V0) if W is None else W
        M = np.stack([s.R[n] @ s.E[n] for n in s.nomes])
        t = np.stack([s.p[n] - s.R[n] @ s.E[n] @ s.h0(n) for n in s.nomes])
        B = np.einsum("vj,jab->vab", W, M)
        V = np.einsum("vab,vb->va", B, V0) + W @ t
        if N0 is None:
            return V
        return V, unit(np.einsum("vab,vb->va", B, N0))


def pose_1():
    """Calma de quem já ganhou: peso na anca esquerda, tronco virado para mostrar o fole, cara a olhar para trás por cima do ombro
    direito; a direita erguida e aberta manda no lume, a esquerda pousa no cinto."""
    ps = Pose()
    ps.tronco(quadril=(.050, 0, 0), bacia=(0, 9, 8))
    pe, pd = A3(.090, .030, .074 + SOLA), A3(-.185, -.150, .092 + SOLA)
    ps.assenta({"Left": pe}, .993)
    ps.dorso(coluna=(-3, -10, 24), cabeca=(-9, 5, -56))
    ps.perna("Left", pe, (.30, -1, 0), 24)
    ps.perna("Right", pd, (-.18, -1, 0), 16, 8)
    ps.ombro("Left", -8, -3)
    ps.ombro("Right", 6, 2)
    livre(ps, (-.520, -.190, 1.170))
    s = ps.leva("Hips", ps.h0("Hips") + [.215, -.085, .075])
    ps.braco("Left", s, (.92, .55, -.1), quadro_mao((-.72, -.60, -.34), (-.62, .72, -.10), "Left"))
    ps.dedos("Left", (26, 34, 20), (10, 10, 20, 20), 6)
    return ps


def pose_2():
    """A meio de uma volta: peso na direita, tronco torcido, calcanhar esquerdo no ar; braço esquerdo aberto e baixo."""
    ps = Pose()
    ps.tronco(quadril=(-.050, 0, 0), bacia=(0, -8, -6))
    pd, pe = A3(-.100, -.020, .074 + SOLA), A3(.235, .165, .122 + SOLA)
    ps.assenta({"Right": pd}, .993)
    ps.dorso(coluna=(-2, 9, -24), cabeca=(-8, -4, 22))
    ps.perna("Right", pd, (-.25, -1, 0), 20)
    ps.perna("Left", pe, (.30, -1, 0), 34, 22)
    ps.ombro("Left", 2, 2)
    ps.ombro("Right", 6, 0)
    livre(ps, (-.250, -.400, 1.120))
    ps.braco("Left", A3(.500, -.060, 1.010), (.60, .80, -.1), quadro_mao((.62, -.40, -.66), (-.10, -.70, -.70), "Left"))
    ps.dedos("Left", {"Index": (2, 14, 8), "Middle": (12, 20, 12), "Ring": (20, 26, 16), "Pinky": (16, 28, 20)}, (0, 18, 8, 14), 18)
    return ps


def pose_3():
    """Arranca e vira: peso na direita, à frente; esquerda atrás; cara sobre o ombro esquerdo."""
    ps = Pose()
    ps.tronco(quadril=(-.030, -.01, 0), bacia=(3, -6, -12))
    pd, pe = A3(-.090, -.200, .074 + SOLA), A3(.130, .260, .130 + SOLA)
    ps.assenta({"Right": pd}, .990)
    ps.dorso(coluna=(-2, 7, -6), cabeca=(-10, -5, 32))
    ps.perna("Right", pd, (-.10, -1, 0), 8)
    ps.perna("Left", pe, (.22, -1, 0), 16, 26)
    ps.ombro("Left", -4, 0)
    ps.ombro("Right", 4, 0)
    livre(ps, (-.385, -.330, 1.090))
    ps.braco("Left", A3(.420, .130, .960), (.75, .62, 0), quadro_mao((.42, .10, -.90), (-.55, .60, -.55), "Left"))
    ps.dedos("Left", (18, 26, 16), (4, 14, 10, 14), 12)
    return ps


def pose_3b(altura_do_pe, y_frente=-.23, y_tras=.27):
    """Anda sem pressa: direita assente à frente, esquerda a empurrar com o calcanhar no ar; cara para quem olha.
    altura_do_pe(tomba) = altura do tornozelo (m) para a sola tocar no chão com o pé tombado."""
    ps = Pose()
    ps.tronco(quadril=(-.018, .015, 0), bacia=(2, -5, 7))
    pd, pe = A3(-.055, y_frente, altura_do_pe(0)), A3(.050, y_tras, altura_do_pe(24))
    ps.assenta({"Right": pd, "Left": pe}, .992)
    ps.dorso(coluna=(-2, 6, 0), cabeca=(-9, -4, 25))
    ps.perna("Right", pd, (-.06, -1, 0), 5)
    ps.perna("Left", pe, (.10, -1, 0), 6, 24)
    ps.ombro("Left", -4, 0)
    ps.ombro("Right", 4, 0)
    livre(ps, (-.400, -.300, 1.120))
    ps.braco("Left", A3(.385, .160, .945), (.75, .62, 0), quadro_mao((.36, .16, -.92), (-.55, .60, -.55), "Left"))
    ps.dedos("Left", (18, 26, 16), (4, 14, 10, 14), 12)
    return ps


def livre(ps, onde):
    """A mão que manda no lume: palma para cima e para quem olha, dedos em garra solta."""
    ps.braco("Right", A3(*onde), (-.62, .55, -.55), quadro_mao((-.30, -.62, .46), (.10, -.42, .90), "Right"))
    ps.dedos("Right", {"Index": (2, 26, 18), "Middle": (12, 34, 22), "Ring": (20, 40, 26), "Pinky": (14, 40, 30)}, (-6, 26, 10, 20), 20)


def quadro_mao(ded, palma, lado):
    """Giro da mão no mundo: direção dos dedos e para onde olha a palma. Em descanso: dedos = k x, palma = -z."""
    k = 1 if lado == "Left" else -1
    x = unit(np.asarray(ded, float)) * k
    z = -np.asarray(palma, float)
    z = unit(z - x * (x @ z))
    return np.stack([x, np.cross(z, x), z], 1)


if __name__ == "__main__":
    ps = Pose()
    for n in ("Head", "Neck", "LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand", "Spine", "Spine1", "Spine2", "Hips", "LeftUpLeg", "LeftLeg", "LeftFoot", "LeftToeBase", "LeftHandIndex1", "LeftHandThumb1"):
        print(n, np.round(ps.h0(n) * 1000).astype(int))
    V = ps.V0
    print("alto", V[:, 2].max(), "olhos", ps.V0[np.unique(ps.F[ps.mi == 1])].mean(0), V[np.unique(ps.F[ps.mi == 1])][:3])
    for z in (1.45, 1.38, 1.30, 1.22, 1.12, 1.05, .98, .90, .82, .6, .3):
        q = V[(np.abs(V[:, 2] - z) < .012) & (np.abs(V[:, 0]) < .23)]
        print(z, np.round(q.min(0) * 1000), np.round(q.max(0) * 1000))
