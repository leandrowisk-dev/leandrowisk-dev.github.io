"""Esqueleto do Cavaleiro da Morte: 52 ossos Mixamo com as proporções do desenho já em descanso, mais 12 `sec_*`.

O conceito esticava as pernas e aumentava as mãos na pose; aqui isso entra no descanso. Metros, frente -Y, sola em z 0.
`Esqueleto` é a `Pose` do conceito (mesma cinemática inversa) sobre este descanso, com os ossos secundários a acompanhar.
"""
import math
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
for _p in (AQUI / "conceitos", RAIZ / "estudio", AQUI):
    sys.path.insert(0, str(_p)) if str(_p) not in sys.path else None

import corpo as Q  # noqa: E402
from cavalo import unit  # noqa: E402
from corpo import giro  # noqa: E402

P = "mixamorig:"
A3 = lambda *p: np.array(p, float)  # noqa: E731
OMBRO_CIMA, OMBRO_BAIXO = 23, 52                                     # graus a que as ombreiras já estão levantadas na T-pose
SEGUE = {1: .35, 2: .80}                                              # quanto cada placa segue o braço
SEC = [                                                               # nome, pai, cabeça, cauda
    ("sec_ombro_E1", "LeftShoulder", (.15, -.01, 1.69), (.41, -.01, 1.78)),
    ("sec_ombro_E2", "sec_ombro_E1", (.41, -.01, 1.78), (.52, -.01, 1.83)),
    ("sec_ombro_D1", "RightShoulder", (-.15, -.01, 1.69), (-.30, -.01, 1.79)),
    ("sec_ombro_D2", "sec_ombro_D1", (-.30, -.01, 1.79), (-.45, -.01, 1.85)),
    ("sec_manta_1", "Spine2", (0, .20, 1.50), (0, .24, 1.10)),
    ("sec_manta_E1", "sec_manta_1", (.17, .24, 1.10), (.22, .26, .76)),
    ("sec_manta_E2", "sec_manta_E1", (.22, .26, .76), (.25, .28, .42)),
    ("sec_manta_D1", "sec_manta_1", (-.17, .24, 1.10), (-.22, .26, .76)),
    ("sec_manta_D2", "sec_manta_D1", (-.22, .26, .76), (-.25, .28, .42)),
    ("sec_crina_1", "Neck", (.05, .20, 1.85), (.13, .24, 1.55)),
    ("sec_crina_2", "sec_crina_1", (.13, .24, 1.55), (.14, .25, 1.30)),
    ("sec_topete", "Head", (0, -.10, 2.06), (0, -.24, 1.98)),
]


def parcial(R, f):
    """Rotação R feita só em parte (0 a 1)."""
    an = math.degrees(math.acos(np.clip((np.trace(R) - 1) / 2, -1, 1)))
    if an < .05:
        return np.eye(3)
    if an > 179:
        an = 179
    return giro(A3(R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]), an * f)


def entre(a, b):
    """A rotação mais curta que leva a direção a para b."""
    a, b = unit(a), unit(b)
    c = np.cross(a, b)
    if np.linalg.norm(c) < 1e-6:
        return np.eye(3)
    return giro(c, math.degrees(math.atan2(np.linalg.norm(c), a @ b)))


def desenho():
    """O descanso do conceito levado às proporções finais: é por ele que cada peça desenhada passa para o modelo."""
    Q.ESTICA = 1.07
    ps = Q.Pose()
    pe = (ps.h0("LeftLeg") - ps.h0("LeftUpLeg")), (ps.h0("LeftFoot") - ps.h0("LeftLeg"))
    sobe = .07 * -(pe[0][2] + pe[1][2]) + Q.SOLA
    ps.p["Hips"] = ps.h0("Hips") + [0, 0, sobe]
    ps.filhos("Hips")
    return ps


class Esqueleto(Q.Pose):
    def __init__(s):
        d = desenho()
        s.d = d
        Q.ESTICA = 1.0
        s.F, s.pai, s.W = d.F, d.pai, d.W
        s.nomes = list(d.nomes)
        s.V0 = d.pele()
        s.hd = np.array([d.p[n] for n in s.nomes])
        s.tl = np.array([d.leva(n, d.tl[d.i[n]]) for n in s.nomes])
        s.i = {n: k for k, n in enumerate(s.nomes)}
        s.sec = {n: (p, A3(*h), A3(*t)) for n, p, h, t in SEC}
        s.zera()

    def zera(s):
        s.R = {n: np.eye(3) for n in s.nomes}
        s.p = {n: s.h0(n) for n in s.nomes}
        s.E = {n: np.eye(3) for n in s.nomes}
        s.mexe = {}                                                    # giros a mais nos sec_* (no espaço do pai)
        s.desliza = {}

    def h0(s, n):
        return s.sec[n][1] if n in s.sec else s.hd[s.i[n]].astype(float)

    @property
    def todos(s):
        return s.nomes + list(s.sec)

    def secundarios(s):
        """Põe os 12 ossos `sec_*` conforme os outros."""
        for n, (pai, h, t) in s.sec.items():
            s.p[n] = s.leva(pai, h)
            s.E[n] = np.eye(3)
            s.R[n] = s.R[pai]
        T = s.R["Spine2"]
        for l, k, L in (("Left", 1, "E"), ("Right", -1, "D")):
            q = entre((k, 0, 0), T.T @ s.R[l + "Arm"] @ A3(k, 0, 0))
            a, b = f"sec_ombro_{L}1", f"sec_ombro_{L}2"
            s.R[a] = T @ parcial(q, SEGUE[1])
            s.p[a] = s.leva(l + "Shoulder", s.h0(a)) + T @ A3(*s.desliza.get(a, (0, 0, 0)))
            s.R[b] = T @ parcial(q, SEGUE[2])
            s.p[b] = s.leva(a, s.h0(b)) + T @ A3(*s.desliza.get(b, (0, 0, 0)))
        for n, (pai, h, t) in s.sec.items():
            if "ombro" in n:
                continue
            s.p[n] = s.leva(pai, h)
            s.R[n] = s.R[pai] @ s.mexe.get(n, np.eye(3))

    def matrizes(s):
        """osso -> 4x4 de deformação (descanso -> pose)."""
        s.secundarios()
        out = {}
        for n in s.todos:
            M = np.eye(4)
            M[:3, :3] = s.R[n]
            M[:3, 3] = s.p[n] - s.R[n] @ s.h0(n)
            out[n] = M
        return out


def armadura(esq):
    """Cria o esqueleto no Blender, com os nomes Mixamo e os `sec_*`."""
    import bpy
    import humano as H
    from mathutils import Vector
    m = bpy.data.materials.new("_pele")
    corpo, arm = H.criar_humano(Q.HOMEM, m, altura_m=1.90)
    H.tpose(arm)
    bpy.data.objects.remove(corpo, do_unlink=True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    for b in eb:
        b.use_connect = False
    for n in esq.nomes:
        b = eb[P + n]
        r = b.roll
        b.head, b.tail = Vector(esq.hd[esq.i[n]]), Vector(esq.tl[esq.i[n]])
        b.roll = r
    for n, (pai, h, t) in esq.sec.items():
        b = eb.new(n)
        b.head, b.tail = Vector(h), Vector(t)
        b.align_roll(Vector((0, -1, 0)))
        b.parent = eb[pai if pai.startswith("sec_") else P + pai]
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.name = arm.data.name = "esqueleto"
    return arm


def aplica(arm, esq):
    """Leva a pose calculada para os ossos do Blender."""
    import bpy
    from mathutils import Matrix
    for n, M in esq.matrizes().items():
        b = arm.pose.bones[n if n.startswith("sec_") else P + n]
        b.matrix = Matrix(M.tolist()) @ b.bone.matrix_local
        bpy.context.view_layer.update()
