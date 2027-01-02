"""Esqueleto do Caçador Sombrio: 52 ossos Mixamo com as proporções do desenho já em descanso, mais 10 `sec_*`.

O conceito esticava as pernas e aumentava as mãos na pose; aqui isso entra no descanso. Metros, frente -Y, sola em z 0.
`Esqueleto` é a `Pose` do conceito (mesma cinemática inversa) sobre este descanso, com capa, capuz, tira e ombreira a acompanhar.
"""
import math
import os
import pathlib
import sys
import tempfile

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
TRAB = pathlib.Path(os.environ.get("CACADOR_TRAB") or pathlib.Path(tempfile.gettempdir()) / "cacador_trab")
os.environ.setdefault("LACAIO_CACHE", str(TRAB / "cache"))             # as formas finas guardam-se aqui, fora do repositório
for _p in (RAIZ / "estudio", AQUI / "conceitos", AQUI):
    sys.path.insert(0, str(_p)) if str(_p) not in sys.path else None

import homem as Hm  # noqa: E402
import corpo as Q  # noqa: E402
from cavalo import unit  # noqa: E402
from corpo import giro  # noqa: E402

B = Hm.B
P = "mixamorig:"
ESTICA, MAO = 1.035, 1.07
Q.ESTICA, Q.MAO = 1.0, MAO
A3 = lambda *p: np.array(p, float)  # noqa: E731
SEGUE_OMBRO = .40                                                     # quanto as lâminas de cima acompanham o braço
SEC = [                                                               # nome, pai, cabeça, cauda
    ("sec_capa_M", "Spine2", (0, .13, 1.26), (0, .14, 1.10)),
    ("sec_capa_E1", "sec_capa_M", (.07, .14, 1.10), (.08, .16, .84)),
    ("sec_capa_E2", "sec_capa_E1", (.08, .16, .84), (.08, .17, .58)),
    ("sec_capa_E3", "sec_capa_E2", (.08, .17, .58), (.08, .18, .33)),
    ("sec_capa_D1", "sec_capa_M", (-.07, .14, 1.10), (-.08, .16, .84)),
    ("sec_capa_D2", "sec_capa_D1", (-.08, .16, .84), (-.08, .17, .58)),
    ("sec_capa_D3", "sec_capa_D2", (-.08, .17, .58), (-.08, .18, .33)),
    ("sec_capuz", "Head", (0, .03, 1.86), (.02, .075, 1.72)),
    ("sec_tira", "Hips", (-.12, -.16, 1.03), (-.15, -.16, .88)),
    ("sec_ombro_D", "RightShoulder", (-.17, -.02, 1.54), (-.29, -.02, 1.56)),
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
    V[..., 2] = np.where(z < .9494, .0905 + (z - .078) * ESTICA, z + .043)
    V[..., 2] = np.where(z < .078, z + .0125, V[..., 2])
    return V


def desce(z):
    """Altura no modelo -> altura no conceito."""
    z = np.asarray(z, float)
    return np.where(z < .9924, np.where(z < .0905, z - .0125, .078 + (z - .0905) / ESTICA), z - .043)


class Esqueleto(Hm.Pose):
    def __init__(s):
        Q.ESTICA, Q.MAO, s.sec = 1.0, MAO, {}
        super().__init__()                                             # as mãos já saem 1,07 maiores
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
        T = s.R["RightShoulder"]
        s.R["sec_ombro_D"] = T @ parcial(entre((-1, 0, 0), T.T @ s.R["RightArm"] @ A3(-1, 0, 0)), SEGUE_OMBRO) @ s.mexe.get("sec_ombro_D", np.eye(3))

    def filhos_p(s, n):
        """Volta a pôr as cabeças dos filhos sem mexer nos giros."""
        for m in s.nomes:
            if s.pai[s.i[m]] == s.i[n]:
                s.p[m] = s.leva(n, s.h0(m))
                s.filhos_p(m)

    def sobe_ao_chao(s, tudo=False):
        """Assenta o ponto mais baixo no chão: das solas, ou de tudo o que veste."""
        M = s.matrizes()
        z = 9.
        if tudo and getattr(s, "roupa", None) is not None:
            import montar
            z = min(montar.deforma(p, M)[p.V[:, 2] > (1.2 if p.nome.startswith("capa_") else 0), 2].min() for p in s.roupa if not p.nome.startswith(("capa_beira", "cinto_tira")))
        else:
            for l, k in (("Left", 1), ("Right", -1)):
                S = np.array([(k * x, y, 0) for x, y in ((.198, .068), (.17, .05), (.228, .05), (.24, -.12), (.152, -.13), (.193, -.23), (.165, -.20), (.22, -.20))])
                z = min(z, (S @ M[l + "Foot"][:3, :3].T + M[l + "Foot"][:3, 3])[:, 2].min())
        s.p["Hips"] = s.p["Hips"] - [0, 0, z - .0005]
        s.filhos_p("Hips")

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
    corpo, arm = H.criar_humano(Hm.HOMEM, m, altura_m=Hm.ALTO)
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


if __name__ == "__main__":
    e = Esqueleto()
    for n in e.nomes:
        if "Hand" not in n or n.endswith("Hand"):
            print(n, np.round(e.h0(n), 3))
    print(len(e.todos), "ossos; alto", e.V0[:, 2].max())
