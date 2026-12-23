"""Poses do Estêvão: parada do design e as de teste (passo, braços erguidos, agachado, quadro forte do golpe)."""
import numpy as np

import pecas as PE
import props as PR
from comum import pose as PO

EIXOS = {"sec_tunica_F": (0, -1), "sec_tunica_T": (0, 1), "sec_tunica_E": (1, 0), "sec_tunica_D": (-1, 0)}


def _barra(c, ps, r):
    p = getattr(c, "pecas", None)
    if p:
        r["barra"] = PO.soltar_saia(ps, [p["tunica_saia"]], [p["calca_E"], p["calca_D"]], EIXOS, folga=.003, teto=55, alav=.10, voltas=45)


def _maos(ps, mt, pegas, dedos=True, **kw):
    """Leva as duas palmas às pegas do machado (mt: machado -> mundo) e fecha os dedos. A direita primeiro."""
    mt = np.array(mt)
    eixo = mt[:3, 2]
    rel = {}
    for lado, k in (("Right", "direita"), ("Left", "esquerda")):
        alvo = (mt @ np.r_[np.array(PR.PEGAS_LOCAL[pegas][k]), 1])[:3]
        rel[lado] = PO.braco(ps, lado, alvo, eixo, ps.c.palma[lado], **kw.get(lado, {}))
    M = np.array(mt)
    ps.matriz("sec_arma", M)
    if dedos:
        for lado, k in (("Right", "direita"), ("Left", "esquerda")):
            p = (mt @ np.r_[np.array(PR.PEGAS_LOCAL[pegas][k]), 1])[:3]
            rel[lado + "_dedos"] = PO.fechar(ps, lado, p - eixo * .1, p + eixo * .1, PE.RAIO_CABO, minimo=(24, 36, 18))
    return rel


def _segura(c, ps):
    """Só a direita segura o machado."""
    D = ps.delta("RightHand")
    p, e = (D @ np.r_[c.palma["Right"], 1])[:3], D[:3, :3] @ np.array([0, -1., 0])
    return {"Right_dedos": PO.fechar(ps, "Right", p - e * .1, p + e * .1, PE.RAIO_CABO, minimo=(24, 36, 18))}


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {s: PO.palma(c, s, PE.RAIO_CABO) for s in ("Left", "Right")}
    return PO.Pose(c)


def _pes(ps, esq, dir_, fora=20, **kw):
    a = {}
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    for lado, (x, y, dz) in (("Left", esq), ("Right", dir_)):
        s = PO.LADOS[lado]
        f = np.radians(fora)
        a[lado] = PO.perna(ps, lado, (x, y, z + dz), fora, (s * np.sin(f), -np.cos(f), 0), **kw.get(lado, {}))
    return a


def parada(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .015, -.020]))
    for o in ("Spine", "Spine1", "Spine2"):
        ps.girar(o, (1, 0, 0), 2)
    ps.girar("Neck", (1, 0, 0), 6)
    ps.girar("Head", (1, 0, 0), -3)
    r = _pes(ps, (.262, .015, 0), (-.262, .015, 0))
    # ombro esquerdo um pouco à frente: o cabo cruza a barriga
    for s, n in ((1, "Left"), (-1, "Right")):
        ps.girar(n + "Shoulder", (0, 0, 1), -10 if s > 0 else 0)
        ps.girar(n + "Shoulder", (0, 1, 0), s * 7)
    mt = np.array(PR.matriz_na_pose())
    mt[:3, 3] += (-.11, -.13, .01)                           # com o velo e a barriga do cepo, o cotovelo direito precisa deste espaço
    r.update(_maos(ps, mt, "parado", Right=dict(lat=(34, 65), frente=(-40, 40), obliqua=15, punho=28, torce_max=58, prona=.56), Left=dict(obliqua=20, punho=26)))
    _barra(c, ps, r)
    return ps, r


def passo(c):
    """Passo largo, braços soltos."""
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.055]))
    ps.girar("Spine", (1, 0, 0), 4)
    ps.girar("Spine1", (0, 0, 1), 8)
    r = {"Left": PO.perna(ps, "Left", (.13, -.36, ps.rest["mixamorig:LeftFoot"][2, 3] + .02), 8, pe_x=-14), "Right": PO.perna(ps, "Right", (-.13, .34, ps.rest["mixamorig:LeftFoot"][2, 3] + .075), 8, pe_x=32)}
    ps.local("LeftArm", 0, 0, -62), ps.local("RightArm", 0, 0, 62)
    ps.girar("LeftArm", (1, 0, 0), 24), ps.girar("RightArm", (1, 0, 0), -28)
    ps.local("LeftForeArm", 25), ps.local("RightForeArm", 35)
    r.update(_segura(c, ps))
    _barra(c, ps, r)
    return ps, r


def erguidos(c):
    ps = base(c)
    ps.girar("LeftShoulder", (0, -1, 0), 14), ps.girar("RightShoulder", (0, 1, 0), 14)
    ps.girar("LeftArm", (0, -1, 0), 50), ps.girar("RightArm", (0, 1, 0), 50)
    ps.local("LeftForeArm", 40), ps.local("RightForeArm", 40)
    return ps, _segura(c, ps)


def agachado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .16, -.34]))
    for o in ("Spine", "Spine1", "Spine2"):
        ps.girar(o, (1, 0, 0), 9)
    r = _pes(ps, (.25, -.02, 0), (-.25, -.02, 0), 22)
    ps.local("LeftArm", 0, 0, -50), ps.local("RightArm", 0, 0, 50)
    ps.girar("LeftArm", (1, 0, 0), -38), ps.girar("RightArm", (1, 0, 0), -38)
    ps.local("LeftForeArm", 60), ps.local("RightForeArm", 60)
    r.update(_segura(c, ps))
    _barra(c, ps, r)
    return ps, r


def golpe(c):
    """Quadro 18: fio a ~400 do chão e ~1000 à frente, joelhos a 35 graus, a direita correu para 230."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.03, -.165]))
    for o, g in (("Spine", 15), ("Spine1", 15), ("Spine2", 15)):
        ps.girar(o, (1, 0, 0), g)
    ps.girar("Neck", (1, 0, 0), -6)
    r = _pes(ps, (.25, -.12, 0), (-.27, .13, 0), 18)
    for s, n in ((1, "Left"), (-1, "Right")):
        ps.girar(n + "Shoulder", (0, 0, 1), s * -18)
        ps.girar(n + "Shoulder", (0, 1, 0), s * 10)
    pe = np.array([.0, -.335, .725]) * 1000
    d = PO.unit(np.array([-.10, -.925, -.36]))
    livre = dict(lat=(-20, 50), frente=(0, 90), obliqua=22)
    r.update(_maos(ps, PR.matriz_na_pose(pe, pe + d * 797, (0, -.39, -.92)), "ataque_no_acerto", Left=livre, Right=livre))
    _barra(c, ps, r)
    return ps, r


POSES = {"parada": parada, "passo": passo, "erguidos": erguidos, "agachado": agachado, "golpe": golpe}
