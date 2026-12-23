"""Poses da Maria: parada do design e as de teste (passo, braços erguidos, agachada, estocada, cabeça virada, ajoelhada, deitada)."""
import numpy as np

import pecas as PE
import props as PR
from comum import pose as PO

EIXOS = {f"sec_saia_{k}{i}": e for i in "12" for k, e in (("F", (0, -1)), ("T", (0, 1)), ("E", (1, 0)), ("D", (-1, 0)))}
TETO = {"sec_saia_F1": 80, "sec_saia_F2": 60, "sec_saia_E1": 30, "sec_saia_E2": 45, "sec_saia_D1": 30, "sec_saia_D2": 45, "sec_saia_T1": 40, "sec_saia_T2": 60}
MINIMO = {"Index": (12, 24, 14), "Middle": (24, 36, 18), "Ring": (24, 36, 18), "Pinky": (24, 36, 18), "Thumb": (24, 36, 18)}


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {s: PO.palma(c, s, PE.RAIO_CABO) for s in ("Left", "Right")}
    return PO.Pose(c)


def _pes(ps, esq, dir_, fora=(12, 12), calc=(0, 0), joelho=None):
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    a = {}
    for lado, (x, y, dz), f, k in (("Left", esq, fora[0], calc[0]), ("Right", dir_, fora[1], calc[1])):
        s, g = PO.LADOS[lado], np.radians(f)
        a[lado] = PO.perna(ps, lado, (x, y, z + dz), f, joelho or (s * np.sin(g), -np.cos(g), 0), pe_x=k)
    return a


def _pa(c, ps, direita, esquerda, pega="parada", giro=0., d_kw=None, e_kw=None):
    """As duas mãos na pá: palmas nos alvos (mm), dedos fechados no cabo."""
    mt = np.array(PR.matriz_na_pose(tuple(direita), tuple(esquerda), pega, giro))
    e = mt[:3, 2]
    r = {}
    for lado, alvo, kw in (("Right", direita, d_kw), ("Left", esquerda, e_kw)):
        p = np.asarray(alvo, float) / 1000
        r[lado] = PO.braco(ps, lado, p, e, c.palma[lado], **(kw or {}))
    ps.matriz("sec_arma", mt)
    for lado, alvo in (("Right", direita), ("Left", esquerda)):
        p = np.asarray(alvo, float) / 1000
        r[lado + "_dedos"] = PO.fechar(ps, lado, p - e * .1, p + e * .1, PE.RAIO_CABO, minimo=MINIMO)
    return r


def _segura(c, ps):
    D = ps.delta("RightHand")
    p, e = (D @ np.r_[c.palma["Right"], 1])[:3], D[:3, :3] @ np.array([0, -1., 0])
    return {"Right_dedos": PO.fechar(ps, "Right", p - e * .1, p + e * .1, PE.RAIO_CABO, minimo=MINIMO)}


def barra(c, ps, r):
    """O painel de cima abre só o que a coxa empurra; o de baixo volta à vertical (peso da lã)."""
    p = getattr(c, "pecas", None)
    if not p:
        return
    e1, e2 = ({k: v for k, v in EIXOS.items() if k[-1] == i} for i in "12")
    q, so = ([p["vestido_saia"]], [p["_pernas"]]), {}
    r["barra"] = PO.soltar_saia(ps, *q, e1, soma_=so, voltas=20, teto=TETO, folga=.002)
    Rq = ps.delta("Hips")[:3, :3]
    for o, e in e2.items():
        ps.girar(o, Rq @ np.cross([0, 0, -1.], np.array([*e, 0.])), -.8 * so[o[:-1] + "1"])
    r["barra2"] = PO.soltar_saia(ps, *q, e2, voltas=20, alav=.06, teto=TETO, folga=.010)


def _ombros(ps, abre=0., sobe=0.):
    for s, n in ((1, "Left"), (-1, "Right")):
        ps.girar(n + "Shoulder", (0, 0, 1), s * abre)
        ps.girar(n + "Shoulder", (0, -1, 0), s * sobe)


def parada(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .004, -.012]))
    r = _pes(ps, (.200, -.015, 0), (-.200, .010, 0))
    ps.girar("LeftShoulder", (0, 0, 1), -8), ps.girar("LeftShoulder", (0, 1, 0), 6), ps.girar("RightShoulder", (0, 1, 0), -6)
    r.update(_pa(c, ps, (-262, -166, 988), (79, -364, 934), "andar_correr", d_kw=dict(lat=(12, 60), frente=(-45, 25), obliqua=25), e_kw=dict(lat=(4, 45), frente=(0, 60), obliqua=25)))
    barra(c, ps, r)
    return ps, r


def passo(c):
    """Andar: a pá mais em pé, disco no alto, à frente e à esquerda (pedido.md)."""
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.045]))
    ps.girar("Spine", (1, 0, 0), 4), ps.girar("Spine1", (0, 0, 1), -4)
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    r = {"Pe_E": PO.perna(ps, "Left", (.120, -.310, z + .02), 6, pe_x=-14), "Pe_D": PO.perna(ps, "Right", (-.120, .290, z + .07), 6, pe_x=32)}
    a, b = np.array([-205., -235., 905.]), None
    g, h = np.radians(55), np.radians(38)
    b = a + 400 * np.array([np.cos(g) * np.sin(h), -np.cos(g) * np.cos(h), np.sin(g)])
    ps.girar("LeftShoulder", (0, 0, 1), -10)
    r.update(_pa(c, ps, a, b, "andar_correr", d_kw=dict(lat=(5, 60), frente=(-40, 40), obliqua=25), e_kw=dict(lat=(-5, 60), frente=(0, 80), obliqua=25)))
    barra(c, ps, r)
    return ps, r


def erguidos(c):
    ps = base(c)
    _ombros(ps, 0, 14)
    ps.girar("LeftArm", (0, -1, 0), 48), ps.girar("RightArm", (0, 1, 0), 48)
    ps.local("LeftForeArm", 40), ps.local("RightForeArm", 40)
    return ps, _segura(c, ps)


def agachado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .12, -.24]))
    for o in ("Spine", "Spine1", "Spine2"):
        ps.girar(o, (1, 0, 0), 9)
    r = _pes(ps, (.19, -.03, 0), (-.19, -.03, 0), (18, 18))
    ps.local("LeftArm", 0, 0, -40), ps.local("RightArm", 0, 0, 40)
    ps.girar("LeftArm", (1, 0, 0), -40), ps.girar("RightArm", (1, 0, 0), -34)
    ps.local("LeftForeArm", 55), ps.local("RightForeArm", 45)
    r.update(_segura(c, ps))
    barra(c, ps, r)
    return ps, r


def golpe(c):
    """Quadro 16: mete o pão. A direita no pé do cabo, a esquerda é o trilho."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.14, -.085]))
    for o, g in (("Spine", 8), ("Spine1", 8), ("Spine2", 7)):
        ps.girar(o, (1, 0, 0), g)
    ps.girar("Spine1", (0, 0, 1), 10), ps.girar("Neck", (1, 0, 0), -6), ps.girar("Head", (1, 0, 0), -10)
    r = _pes(ps, (.150, -.380, 0), (-.190, .150, .030), calc=(0, 20))
    _ombros(ps, 0, 0)
    ps.girar("LeftShoulder", (0, 0, 1), -14), ps.girar("RightShoulder", (0, 0, 1), 14)
    r.update(_pa(c, ps, (-70, -560, 1000), (-63, -729, 988), "ataque_no_acerto", d_kw=dict(lat=(-25, 60), frente=(0, 90), obliqua=30), e_kw=dict(lat=(-45, 50), frente=(0, 95), obliqua=30)))
    barra(c, ps, r)
    return ps, r


def alerta(c, lado=1):
    """Cabeça a 40 graus para o lado e 25 para baixo: a prova da gola."""
    ps, r = parada(c)
    ps.girar("Neck", (0, 0, 1), 16 * lado), ps.girar("Head", (0, 0, 1), 24 * lado)
    ps.girar("Neck", (1, 0, 0), 9), ps.girar("Head", (1, 0, 0), 16)
    return ps, r


def ajoelhado(c):
    """Quadros 17 a 23 da queda: os dois joelhos no chão."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .0, -.455]))
    ps.girar("Spine", (1, 0, 0), 12), ps.girar("Spine2", (1, 0, 0), 10), ps.girar("Neck", (1, 0, 0), 18)
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", (1, 0, 0), -14), ps.girar(lado + "UpLeg", (0, -1, 0), 5 * s)
        ps.girar(lado + "Leg", (1, 0, 0), 100), ps.girar(lado + "Foot", (1, 0, 0), 34)
        ps.girar(lado + "Arm", (0, 1, 0), 62 * s), ps.girar(lado + "Arm", (1, 0, 0), -28)
        ps.local(lado + "ForeArm", 35)
    r.update(_segura(c, ps))
    barra(c, ps, r)
    return ps, r


def deitado(c):
    """De bruços, joelhos quase esticados: prova grosseira; o pano assenta na animação (comum/saia.py)."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .30, -.800]))
    ps.girar("Hips", (1, 0, 0), 88)
    ps.girar("Neck", (0, 0, 1), 0), ps.girar("Head", (0, -1, 0), 55)
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "Foot", (1, 0, 0), 55)
        ps.girar(lado + "Arm", (0, 0, 1), 40 * s)
        ps.local(lado + "ForeArm", 40)
    r.update(_segura(c, ps))
    return ps, r


POSES = {"parada": parada, "passo": passo, "erguidos": erguidos, "agachado": agachado, "golpe": golpe, "alerta": alerta, "ajoelhado": ajoelhado, "deitado": deitado}
