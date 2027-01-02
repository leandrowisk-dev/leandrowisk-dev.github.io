"""O corpo do Caçador Sombrio: base humana do estúdio (dados CC0 do MakeHuman), 44 anos, enxuto, costas de arqueiro. Metros, frente -Y.

Reaproveita as ferramentas da Bruxa (`base.py`, `corpo_b.py`) e do Cavaleiro (`corpo.py`, `forja.py`), com outras medidas. Serve às três propostas.
"""
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
PERS = AQUI.parents[1]
sys.path.insert(0, str(PERS / "bruxa-do-fogo" / "conceitos"))

import corpo_b as B  # noqa: E402
import base as Ba  # noqa: E402
from base import A3, C, Pele, liso, unit  # noqa: E402

HOMEM = {"gender": 1.0, "age": .58, "muscle": .80, "weight": .40, "height": .66, "proportions": .90,
         "race": {"caucasian": .92, "african": .05, "asian": .03},
         "alvos": {"torso/torso-vshape-incr": .75, "torso/torso-muscle-dorsi-incr": .6, "torso/measure-waist-circ-decr": .45, "neck/neck-scale-horiz-incr": .25,
                   "arms/l-lowerarm-muscle-incr": .8, "arms/r-lowerarm-muscle-incr": .8, "arms/l-upperarm-shoulder-muscle-incr": .3, "arms/r-upperarm-shoulder-muscle-incr": .3}}
U = "expression/units/caucasian/"
ROSTO = {"head/head-rectangular": .35, "head/head-fat-decr": .55, "cheek/l-cheek-bones-incr": .8, "cheek/r-cheek-bones-incr": .8, "cheek/l-cheek-volume-decr": .6, "cheek/r-cheek-volume-decr": .6,
         "nose/nose-hump-incr": .45, "nose/nose-scale-horiz-decr": .2, "chin/chin-prominent-incr": .2, "eyebrows/eyebrows-angle-down": .4, "eyebrows/eyebrows-trans-down": .25, "eyebrows/eyebrows-trans-forward": .3,
         U + "eyebrows-left-down": .6, U + "eyebrows-right-down": .6, U + "eye-left-slit": .45, U + "eye-right-slit": .45}
ALTO, SOLA = 1.835, .0

B.MULHER, B.ROSTO = HOMEM, ROSTO
B.Q.ESTICA, B.Q.MAO = 1.035, 1.07
_descanso = B.descanso
B.descanso = lambda altura=ALTO: _descanso(altura)
Ba.MODULOS = Ba.MODULOS + ("homem", "vestes", "couros", "lua_nova", "galhada", "casca", "capas", "cai_pano", "palco", "__main__")

CAIXAS = {"tronco": ((-330, -270, -12.), (330, 230, 1900.), 5.0), "braco": ((150, -170, 1380.), (760, 130, 1640.), 3.0), "mao": ((690, -170, 1430.), (1010, 90, 1600.), 1.5), "cabeca": ((-130, -200, 1540.), (130, 150, 1900.), 2.5)}


def _grade(fecha, qual):
    """Distância à pele (mm) numa caixa; as covas mais estreitas do que `fecha` ficam tapadas."""
    def conta():
        from scipy.spatial import cKDTree
        from scipy import ndimage as ndi
        V0, F, _, _, _, _, _, mi = B.descanso()
        F = F[mi == 0]
        V = V0 * 1000.
        a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
        n = unit(np.cross(b - a, c - a))
        ba = [(i / 5, j / 5) for i in range(6) for j in range(6 - i)]                       # amostra apertada: com poucas, as canelas ficam aneladas
        P = np.concatenate([a + (b - a) * u + (c - a) * v for u, v in ba])
        N = np.concatenate([n] * len(ba))
        lo, hi, vox = CAIXAS[qual]
        lo, hi = np.array(lo), np.array(hi)
        k = ((P > lo - 60) & (P < hi + 60)).all(1)
        P, N = P[k], N[k]
        t = cKDTree(P)
        nn = ((hi - lo) / vox).astype(int) + 1
        G = np.stack(np.meshgrid(*[lo[i] + vox * np.arange(nn[i]) for i in range(3)], indexing="ij"), -1).reshape(-1, 3)
        d, i = t.query(G, k=6, workers=C.FIOS)
        s = np.sign(((G[:, None] - P[i]) * N[i]).sum(-1).sum(1))
        D = (d[:, 0] * s).reshape(nn)
        if fecha:
            fora = np.where(D > fecha, 0, ndi.distance_transform_edt(D <= fecha) * vox)
            E = fecha - fora
            D = np.minimum(D, np.where(D < fecha, E, D))
            D = ndi.gaussian_filter(D, min(9, fecha * .3) / vox)
        return D.astype(np.float32), lo, np.array([vox])
    return C.guardar("cac_grade", conta, repr(HOMEM), repr(ROSTO), ALTO, fecha, qual, CAIXAS[qual], 3)


class Corpo(Pele):
    """Como `Pele`, mas de uma zona do corpo."""

    def __init__(s, fecha=70, qual="tronco"):
        s.D, s.lo, v = _grade(fecha, qual)
        s.v = float(v[0])


Ba._grade_corpo = lambda fecha, vox=5.0: _grade(fecha, "tronco")


class Pose(B.Pose):
    def __init__(s):
        super().__init__(ALTO)


quadro_mao = B.quadro_mao


def pose_1():
    """Parou e virou-se: peso na direita, atrás; pé esquerdo à frente, ponta para fora; a esquerda na anca abre a capa; a direita cai solta."""
    ps = Pose()
    ps.tronco(quadril=(-.045, 0, 0), bacia=(0, -6, 8))
    pd, pe = A3(-.120, .130, .078 + SOLA), A3(.115, -.190, .078 + SOLA)
    ps.assenta({"Right": pd, "Left": pe}, .990)
    ps.dorso(coluna=(4, 7, 14), cabeca=(4, 1, -18))
    ps.perna("Right", pd, (-.22, -1, 0), 18)
    ps.perna("Left", pe, (.30, -1, 0), 26)
    ps.ombro("Left", -4, 3)
    ps.ombro("Right", -3, -2)
    s = ps.leva("Hips", ps.h0("Hips") + [.262, -.004, .040])
    ps.braco("Left", s, (.95, .50, -.1), quadro_mao((-.42, -.74, -.56), (-.84, .50, .02), "Left"))
    ps.dedos("Left", {"Index": (8, 20, 12), "Middle": (14, 26, 16), "Ring": (20, 30, 18), "Pinky": (24, 32, 20)}, (6, 16, 14, 14), 10)
    ps.braco("Right", ps.p["RightArm"] + [-.185, .055, -.535], (-.45, 1, 0), quadro_mao((-.10, -.18, -1), (.95, .25, -.1), "Right"))
    ps.dedos("Right", {"Index": (6, 16, 8), "Middle": (16, 26, 14), "Ring": (22, 32, 18), "Pinky": (24, 36, 20)}, (2, 14, 12, 16), 12)
    return ps


def _solto(ps, lado, punho, cotovelo, dedos=(-.10, -.20, -1), palma=(.95, .25, -.1)):
    """Braço caído e vivo: punho a partir do ombro, dedos meio abertos com o indicador esticado."""
    k = 1 if lado == "Left" else -1
    m = lambda v: (v[0] * k, v[1], v[2])  # noqa: E731
    ps.braco(lado, ps.p[lado + "Arm"] + np.array(m(punho)), m(cotovelo), quadro_mao(m(dedos), m((-palma[0], palma[1], palma[2])), lado))
    ps.dedos(lado, {"Index": (6, 16, 8), "Middle": (16, 26, 14), "Ring": (22, 32, 18), "Pinky": (24, 36, 20)}, (2, 14, 12, 16), 12)


def pose_2():
    """Dono do lugar: pés a 380, peso na esquerda, direito meio passo à frente; peito aberto, queixo alto, a olhar por cima da pele."""
    ps = Pose()
    ps.tronco(quadril=(.040, 0, 0), bacia=(0, 5, 2))
    pe, pd = A3(.165, .040, .078 + SOLA), A3(-.210, -.120, .078 + SOLA)
    ps.assenta({"Left": pe, "Right": pd}, .993)
    ps.dorso(coluna=(-5, 2, -4), cabeca=(-5, -2, -24))
    ps.perna("Left", pe, (.24, -1, 0), 22)
    ps.perna("Right", pd, (-.26, -1, 0), 24)
    ps.ombro("Left", -5, -5)
    ps.ombro("Right", -5, 2)
    _solto(ps, "Left", (.235, .030, -.505), (.55, 1, 0))
    _solto(ps, "Right", (.215, -.020, -.520), (.50, 1, 0))
    return ps


def pose_3():
    """Segue a presa a passo comprido: direita à frente com o peso, esquerda atrás de calcanhar no ar; braço esquerdo à frente, baixo."""
    ps = Pose()
    ps.tronco(quadril=(-.020, .0, 0), bacia=(5, -3, -8))
    pd, pe = A3(-.085, -.300, .078 + SOLA), A3(.095, .330, .172 + SOLA)
    ps.assenta({"Right": pd}, .965)
    ps.dorso(coluna=(9, 2, -14), cabeca=(-17, -2, 20))
    ps.perna("Right", pd, (-.12, -1, 0), 10)
    ps.perna("Left", pe, (.16, -1, 0), 12, 30)
    ps.ombro("Left", 8, 0)
    ps.ombro("Right", -6, 0)
    ps.braco("Left", ps.p["LeftArm"] + [.100, -.330, -.345], (.75, .75, -.2), quadro_mao((-.05, -.90, -.34), (-.50, .10, -.85), "Left"))
    ps.dedos("Left", {"Index": (4, 12, 8), "Middle": (12, 20, 12), "Ring": (18, 26, 16), "Pinky": (20, 30, 20)}, (0, 16, 10, 14), 8)
    _solto(ps, "Right", (.170, .230, -.470), (.45, 1, .1), (.05, .22, -1), (.90, .20, -.1))
    return ps


if __name__ == "__main__":
    ps = Pose()
    for n in ("Head", "Neck", "LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand", "Spine", "Spine1", "Spine2", "Hips", "LeftUpLeg", "LeftLeg", "LeftFoot", "LeftToeBase", "LeftHandIndex1", "LeftHandThumb1"):
        print(n, np.round(ps.h0(n) * 1000).astype(int))
    V = ps.V0
    ol = V[np.unique(ps.F[ps.mi == 1])]
    print("alto", V[:, 2].max(), "olho", ol[ol[:, 0] > 0].mean(0))
    for z in (1.80, 1.75, 1.70, 1.65, 1.60, 1.55, 1.50, 1.42, 1.34, 1.26, 1.18, 1.10, 1.02, .94, .86, .7, .5, .35, .2):
        q = V[(np.abs(V[:, 2] - z) < .012) & (np.abs(V[:, 0]) < .23)]
        print(z, np.round(q.min(0)[:2] * 1000), np.round(q.max(0)[:2] * 1000))
    for x in (.25, .35, .45, .55, .65, .72):
        q = V[(np.abs(V[:, 0] - x) < .012)]
        q = q[q[:, 2] > 1.2]
        print("braco", x, np.round(q.min(0)[1:] * 1000), np.round(q.max(0)[1:] * 1000))
