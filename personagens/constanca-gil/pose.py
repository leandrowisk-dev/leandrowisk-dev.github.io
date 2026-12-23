"""Poses da Constança: parada do design e as de teste (passo, braços erguidos, agachado, puxão da foice)."""
import numpy as np

import pecas as PE
import props as PR
from comum import pose as PO

EIXOS = {f"sec_saia_{k}{i}": e for i in "12" for k, e in (("F", (0, -1)), ("T", (0, 1)), ("E", (1, 0)), ("D", (-1, 0)))}
# dobra dos dedos da mão dos dedais (falange 3 sempre 0 onde há canudo)
ABERTA = {"Index": (12, 18, 10), "Middle": (22, 14, 0), "Ring": (26, 16, 0), "Pinky": (28, 16, 0)}
AGARRA = {"Index": (45, 60, 30), "Middle": (62, 40, 0), "Ring": (66, 42, 0), "Pinky": (66, 40, 0)}


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {s: PO.palma(c, s, PE.RAIO_CABO) for s in ("Left", "Right")}
    return PO.Pose(c)


def _dedos(ps, d):
    for n, g in d.items():
        for i, x in enumerate(g):
            ps.local(f"LeftHand{n}{i + 1}", 0, 0, -x)


def _direita(c, ps, mt, **kw):
    mt = np.array(mt)
    e, p = mt[:3, 2], mt[:3, 3]
    r = {"Right": PO.braco(ps, "Right", p, e, c.palma["Right"], **kw)}
    ps.matriz("sec_arma", mt)
    r["Right_dedos"] = PO.fechar(ps, "Right", p - e * .1, p + e * .1, PE.RAIO_CABO, minimo=MINIMO)
    return r


def _segura(c, ps):
    D = ps.delta("RightHand")
    p, e = (D @ np.r_[c.palma["Right"], 1])[:3], D[:3, :3] @ np.array([0, -1., 0])
    return {"Right_dedos": PO.fechar(ps, "Right", p - e * .1, p + e * .1, PE.RAIO_CABO, minimo=MINIMO)}


def _pes(ps, esq, dir_, fora=(12, 24), calc=(0, 0), **kw):
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    a = {}
    for lado, (x, y, dz), f, k in (("Left", esq, fora[0], calc[0]), ("Right", dir_, fora[1], calc[1])):
        s, g = PO.LADOS[lado], np.radians(f)
        a[lado] = PO.perna(ps, lado, (x, y, z + dz), f, (s * np.sin(g), -np.cos(g), 0), pe_x=k)
    return a


MINIMO = {"Index": (8, 24, 18), "Middle": (24, 36, 18), "Ring": (24, 36, 18), "Pinky": (24, 36, 18), "Thumb": (24, 36, 18)}
TETO = {"sec_saia_F1": 78, "sec_saia_F2": 60, "sec_saia_E1": 30, "sec_saia_E2": 45, "sec_saia_D1": 30, "sec_saia_D2": 45, "sec_saia_T1": 35, "sec_saia_T2": 60}   # os do 2 somam a volta à vertical


def _barra(c, ps, r):
    """O painel de cima abre só o que a coxa empurra; o de baixo volta à vertical (peso da lã) e só abre se a canela tocar."""
    p = getattr(c, "pecas", None)
    if not p:
        return
    e1, e2 = ({k: v for k, v in EIXOS.items() if k[-1] == i} for i in "12")
    q, so = ([p["saia_de_baixo"]], [p["_pernas"], p["meia_E"], p["meia_D"]]), {}
    r["barra"] = PO.soltar_saia(ps, *q, e1, soma_=so, voltas=24, teto=TETO, folga=.001)
    Rq = ps.delta("Hips")[:3, :3]
    for o, e in e2.items():
        ps.girar(o, Rq @ np.cross([0, 0, -1.], np.array([*e, 0.])), -.75 * so[o[:-1] + "1"])
    r["barra2"] = PO.soltar_saia(ps, *q, e2, voltas=24, alav=.06, teto=TETO, folga=.012)


def parada(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .035, -.034]))
    for o, g in (("Spine", 5), ("Spine1", 5), ("Spine2", 4)):
        ps.girar(o, (1, 0, 0), g)
    ps.girar("Neck", (1, 0, 0), 6), ps.girar("Head", (1, 0, 0), -12)
    r = _pes(ps, (.170, -.115, 0), (-.170, .105, 0))
    for s, n in ((1, "Left"), (-1, "Right")):
        ps.girar(n + "Shoulder", (0, 0, 1), s * (-10 if s > 0 else -3))
        ps.girar(n + "Shoulder", (0, 1, 0), s * 5)
    r["Mao_E"] = PO.braco(ps, "Left", np.array([.120, -.440, .990]), np.array([.45, -.15, .88]), c.palma["Left"], obliqua=10, lat=(6, 40), frente=(5, 70), dedos=(-.15, -1, .15))
    _dedos(ps, ABERTA)
    r.update(_direita(c, ps, PR.matriz_na_pose(), lat=(16, 50), frente=(-25, 40), obliqua=25))
    _barra(c, ps, r)
    return ps, r


def passo(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.045]))
    ps.girar("Spine", (1, 0, 0), 5), ps.girar("Spine1", (0, 0, 1), 8)
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    r = {"Left": PO.perna(ps, "Left", (.105, -.315, z + .02), 6, pe_x=-14), "Right": PO.perna(ps, "Right", (-.105, .290, z + .07), 6, pe_x=32)}
    ps.local("LeftArm", 0, 0, -58), ps.local("RightArm", 0, 0, 58)
    ps.girar("LeftArm", (1, 0, 0), 22), ps.girar("RightArm", (1, 0, 0), -26)
    ps.local("LeftForeArm", 25), ps.local("RightForeArm", 35)
    _dedos(ps, ABERTA)
    r.update(_segura(c, ps))
    _barra(c, ps, r)
    return ps, r


def erguidos(c):
    ps = base(c)
    ps.girar("LeftShoulder", (0, -1, 0), 14), ps.girar("RightShoulder", (0, 1, 0), 14)
    ps.girar("LeftArm", (0, -1, 0), 48), ps.girar("RightArm", (0, 1, 0), 48)
    ps.local("LeftForeArm", 40), ps.local("RightForeArm", 40)
    _dedos(ps, ABERTA)
    return ps, _segura(c, ps)


def agachado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .12, -.22]))
    for o in ("Spine", "Spine1", "Spine2"):
        ps.girar(o, (1, 0, 0), 9)
    r = _pes(ps, (.19, -.03, 0), (-.19, -.03, 0), (18, 18))
    ps.local("LeftArm", 0, 0, -40), ps.local("RightArm", 0, 0, 40)
    ps.girar("LeftArm", (1, 0, 0), -40), ps.girar("RightArm", (1, 0, 0), -34)
    ps.local("LeftForeArm", 55), ps.local("RightForeArm", 45)
    _dedos(ps, ABERTA)
    r.update(_segura(c, ps))
    _barra(c, ps, r)
    return ps, r


def golpe(c):
    """Quadro 14: a esquerda agarrou, a direita puxa a foice para si, rente, a mais de 60 da mão."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .01, -.075]))
    for o, g in (("Spine", 10), ("Spine1", 10), ("Spine2", 9)):
        ps.girar(o, (1, 0, 0), g)
    ps.girar("Spine1", (0, 0, 1), 10)
    ps.girar("Neck", (1, 0, 0), 4), ps.girar("Head", (1, 0, 0), -14)
    r = _pes(ps, (.165, -.24, 0), (-.175, .17, .020), calc=(0, 12))
    for s, n in ((1, "Left"), (-1, "Right")):
        ps.girar(n + "Shoulder", (0, 0, 1), s * -14)
    r["Mao_E"] = PO.braco(ps, "Left", np.array([.050, -.450, .860]), np.array([.25, -.05, .97]), c.palma["Left"], obliqua=15, lat=(-15, 40), frente=(5, 85), dedos=(-.3, -1, -.05))
    _dedos(ps, AGARRA)
    pa = np.array([-215, -430, 790.])
    r.update(_direita(c, ps, PR.matriz_na_pose(pa, pa + [-20, -375, -40], pa + [205, -265, -20]), lat=(0, 60), frente=(-10, 70), obliqua=25))
    _barra(c, ps, r)
    return ps, r


POSES = {"parada": parada, "passo": passo, "erguidos": erguidos, "agachado": agachado, "golpe": golpe}
