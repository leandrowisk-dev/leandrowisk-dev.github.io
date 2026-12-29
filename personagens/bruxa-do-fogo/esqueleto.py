"""Esqueleto da Bruxa do Fogo: 52 ossos Mixamo com as proporções da imagem já em descanso, mais 12 `sec_*`.

O conceito esticava as pernas e aumentava as mãos na pose; aqui isso entra no descanso. Metros, frente -Y, sola em z 0.
`Esqueleto` é a `Pose` do conceito (mesma cinemática inversa) sobre este descanso, com saia, trança e ombreira a acompanhar.
"""
import math
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
for _p in (RAIZ / "estudio", AQUI / "conceitos", AQUI):
    sys.path.insert(0, str(_p)) if str(_p) not in sys.path else None

import corpo_b as B  # noqa: E402
import corpo as Q  # noqa: E402
from cavalo import unit  # noqa: E402
from corpo import giro  # noqa: E402

P = "mixamorig:"
ESTICA = 1.035
A3 = lambda *p: np.array(p, float)  # noqa: E731
SEGUE_OMBRO = .40                                                     # quanto a folha de cima acompanha o braço
SEC = [                                                               # nome, pai, cabeça, cauda
    ("sec_saia_FD1", "Hips", (-.16, -.09, .98), (-.20, -.12, .70)),
    ("sec_saia_FD2", "sec_saia_FD1", (-.20, -.12, .70), (-.23, -.14, .46)),
    ("sec_saia_FE1", "Hips", (.11, -.14, .98), (.14, -.19, .70)),
    ("sec_saia_FE2", "sec_saia_FE1", (.14, -.19, .70), (.16, -.22, .48)),
    ("sec_saia_TE1", "Hips", (.12, .12, .98), (.16, .18, .70)),
    ("sec_saia_TE2", "sec_saia_TE1", (.16, .18, .70), (.18, .21, .42)),
    ("sec_saia_TD1", "Hips", (-.12, .12, .98), (-.16, .18, .70)),
    ("sec_saia_TD2", "sec_saia_TD1", (-.16, .18, .70), (-.18, .21, .42)),
    ("sec_tranca_1", "Head", (0, .06, 1.56), (0, .13, 1.42)),
    ("sec_tranca_2", "sec_tranca_1", (0, .13, 1.42), (0, .13, 1.24)),
    ("sec_tranca_3", "sec_tranca_2", (0, .13, 1.24), (0, .13, 1.02)),
    ("sec_ombro_E", "LeftShoulder", (.13, -.03, 1.40), (.25, -.03, 1.43)),
]


def parcial(R, f):
    """Rotação R feita só em parte (0 a 1)."""
    an = math.degrees(math.acos(np.clip((np.trace(R) - 1) / 2, -1, 1)))
    if an < .05:
        return np.eye(3)
    an = min(an, 179)
    return giro(A3(R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]), an * f)


def entre(a, b):
    """A rotação mais curta que leva a direção a para b."""
    a, b = unit(a), unit(b)
    c = np.cross(a, b)
    if np.linalg.norm(c) < 1e-6:
        return np.eye(3)
    return giro(c, math.degrees(math.atan2(np.linalg.norm(c), a @ b)))


def sobe(V):
    """Do descanso do conceito (m) para o do modelo: sola, e pernas 3,5% mais compridas."""
    V = np.asarray(V, float).copy()
    z = V[..., 2].copy()
    V[..., 2] = np.where(z < .874, .094 + (z - .074) * ESTICA, z + .048)
    V[..., 2] = np.where(z < .074, z + .020, V[..., 2])
    return V


class Esqueleto(B.Pose):
    def __init__(s):
        Q.ESTICA, Q.MAO, s.sec = 1.0, 1.06, {}
        super().__init__()                                             # as mãos já saem 1,06 maiores
        s.V0 = sobe(s.V0)
        s.hd, s.tl = sobe(s.hd), sobe(s.tl)
        s.sec = {n: (p, A3(*h), A3(*t)) for n, p, h, t in SEC}
        us = np.unique(s.F[s.mi == 0])
        s._us = us
        from scipy.spatial import cKDTree
        s._t = cKDTree(s.V0[us])
        s.zera()

    def zera(s):
        s.R = {n: np.eye(3) for n in s.nomes}
        s.p = {n: s.h0(n) for n in s.nomes}
        s.E = {n: np.eye(3) for n in s.nomes}
        s.mexe = {}                                                    # giros a mais nos `sec_*`, no espaço do pai

    def h0(s, n):
        return s.sec[n][1] if n in s.sec else s.hd[s.i[n]].astype(float)

    @property
    def todos(s):
        return s.nomes + list(s.sec)

    def secundarios(s):
        for n, (pai, h, t) in s.sec.items():
            s.E[n] = np.eye(3)
            s.p[n] = s.leva(pai, h)
            s.R[n] = s.R[pai] @ s.mexe.get(n, np.eye(3))
        T = s.R["LeftShoulder"]
        s.R["sec_ombro_E"] = T @ parcial(entre((1, 0, 0), T.T @ s.R["LeftArm"] @ A3(1, 0, 0)), SEGUE_OMBRO)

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
    corpo, arm = H.criar_humano(B.MULHER, m, altura_m=B.ALTO)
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
