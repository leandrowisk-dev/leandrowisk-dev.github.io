"""Poses do Martim: parada do design e as de teste (passo, braços erguidos, agachado, estocada, forcado erguido, cabeça virada, ajoelhado, deitado)."""
import numpy as np

import pecas as PE
import props as PR
from comum import pose as PO

EIXOS = {"sec_tunica_FE": (.30, -1), "sec_tunica_FD": (-.30, -1), "sec_tunica_TE": (.45, 1), "sec_tunica_TD": (-.45, 1)}
EIXOS = {k: tuple(np.array(v) / np.linalg.norm(v)) for k, v in EIXOS.items()}
TETO = {"sec_tunica_FE": 80, "sec_tunica_FD": 80, "sec_tunica_TE": 50, "sec_tunica_TD": 50}
MINIMO = {"Index": (12, 24, 14), "Middle": (24, 36, 18), "Ring": (24, 36, 18), "Pinky": (24, 36, 18), "Thumb": (24, 36, 18)}


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {s: PO.palma(c, s, PE.RAIO_CABO) for s in ("Left", "Right")}
    return PO.Pose(c)


def _pes(ps, esq, dir_, fora=(12, 12), calc=(0, 0)):
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    a = {}
    for lado, (x, y, dz), f, k in (("Left", esq, fora[0], calc[0]), ("Right", dir_, fora[1], calc[1])):
        s, g = PO.LADOS[lado], np.radians(f)
        a[lado] = PO.perna(ps, lado, (x, y, z + dz), f, (s * np.sin(g), -np.cos(g), 0), pe_x=k)
    return a


def _forcado(c, ps, direita, esquerda, pega="parada", giro=0., d_kw=None, e_kw=None):
    mt = np.array(PR.matriz_na_pose(tuple(direita), tuple(esquerda), pega, giro))
    e = mt[:3, 2]
    r = {}
    for lado, alvo, kw in (("Right", direita, d_kw), ("Left", esquerda, e_kw)):
        r[lado] = PO.braco(ps, lado, np.asarray(alvo, float) / 1000, e, c.palma[lado], **(kw or {}))
    ps.matriz("sec_arma", mt)
    for lado, alvo in (("Right", direita), ("Left", esquerda)):
        p = np.asarray(alvo, float) / 1000
        r[lado + "_dedos"] = PO.fechar(ps, lado, p - e * .1, p + e * .1, PE.RAIO_CABO, minimo=MINIMO)
    return r


def _segura(c, ps):
    D = ps.delta("RightHand")
    p, e = (D @ np.r_[c.palma["Right"], 1])[:3], D[:3, :3] @ np.array([0, -1., 0])
    return {"Right_dedos": PO.fechar(ps, "Right", p - e * .1, p + e * .1, PE.RAIO_CABO, minimo=MINIMO)}


def barra(c, ps, r, teto=TETO, fecha=7.):
    """Cada painel abre só o que a perna do seu lado empurra; `fecha`: as abas da frente voltam ao meio; a fita cai a prumo."""
    p = getattr(c, "pecas", None)
    ax = ps.delta("Hips")[:3, :3] @ np.array([0, 1., 0])
    ps.girar("sec_tunica_FE", ax, fecha), ps.girar("sec_tunica_FD", ax, -fecha)
    if p:
        r["barra"] = PO.soltar_saia(ps, [p[k] for k in ("tunica_barra_E", "tunica_barra_D")], [p["_pernas"], p["calca_E"], p["calca_D"]], EIXOS, folga=.004, voltas=40, alav=.06, teto=teto)
    prumo(ps, "sec_fita")


def prumo(ps, o, quanto=1.):
    """Gira o osso até a ponta apontar para o chão."""
    M = ps.M[o] if not o.startswith("mix") else None
    d = PO.unit(M[:3, 1])
    e = np.cross(d, [0, 0, -1.])
    n = np.linalg.norm(e)
    if n > 1e-4:
        ps.girar(o, e / n, quanto * float(np.degrees(np.arctan2(n, d @ np.array([0, 0, -1.])))))


def _tronco(ps, frente=10., direita=15.):
    for o, k in (("Spine", .35), ("Spine1", .35), ("Spine2", .30)):
        ps.girar(o, (0, 0, 1), -direita * k)
    for o, k in (("Spine", .35), ("Spine1", .35), ("Spine2", .30)):
        ps.girar(o, (1, 0, 0), frente * k)
    ps.girar("Neck", (1, 0, 0), 5), ps.girar("Head", (1, 0, 0), -frente * .8 - 5)      # pescoço esticado, queixo nivelado
    ps.girar("Neck", (0, 0, 1), direita * .4), ps.girar("Head", (0, 0, 1), direita * .5)


def _ombros(ps, cai=0., frente=0.):
    for s, n in ((1, "Left"), (-1, "Right")):
        ps.girar(n + "Shoulder", (0, 1, 0), s * cai)
        ps.girar(n + "Shoulder", (0, 0, 1), -s * frente)


def parada(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .010, -.022]))
    r = _pes(ps, (.170, -.075, 0), (-.170, .075, 0), (10, 22))
    _tronco(ps)
    _ombros(ps, 7, 4)
    r.update(_forcado(c, ps, (-285, -60, 1090), (-40, -420, 965), "parada", d_kw=dict(lat=(10, 60), frente=(-60, 20), obliqua=25), e_kw=dict(lat=(0, 45), frente=(0, 70), obliqua=25)))
    barra(c, ps, r)
    return ps, r


def passo(c):
    """Andar: passo comprido e mole, o forcado aponta mais para a frente."""
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.050]))
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    r = {"Pe_E": PO.perna(ps, "Left", (.110, -.330, z + .02), 6, pe_x=-14), "Pe_D": PO.perna(ps, "Right", (-.110, .320, z + .105), 6, pe_x=34)}
    _tronco(ps, 10, 6)
    _ombros(ps, 6, 6)
    r.update(_forcado(c, ps, (-280, -20, 1060), (-82, -398, 954), "andar_correr", d_kw=dict(lat=(5, 60), frente=(-70, 20), obliqua=25), e_kw=dict(lat=(-5, 50), frente=(0, 80), obliqua=25)))
    barra(c, ps, r)
    return ps, r


def erguidos(c):
    ps = base(c)
    ps.girar("LeftShoulder", (0, -1, 0), 14), ps.girar("RightShoulder", (0, 1, 0), 14)
    ps.girar("LeftArm", (0, -1, 0), 48), ps.girar("RightArm", (0, 1, 0), 48)
    ps.local("LeftForeArm", 40), ps.local("RightForeArm", 40)
    prumo(ps, "sec_fita")
    return ps, _segura(c, ps)


def agachado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .14, -.28]))
    r = _pes(ps, (.19, -.03, 0), (-.19, -.03, 0), (18, 18))
    for o in ("Spine", "Spine1", "Spine2"):
        ps.girar(o, (1, 0, 0), 8)
    ps.local("LeftArm", 0, 0, -50), ps.local("RightArm", 0, 0, 50)
    ps.girar("LeftArm", (1, 0, 0), -36), ps.girar("RightArm", (1, 0, 0), -36)
    ps.local("LeftForeArm", 55), ps.local("RightForeArm", 55)
    r.update(_segura(c, ps))
    barra(c, ps, r)
    return ps, r


def golpe(c):
    """Quadro 14: espeta reto e baixo, passo de 420, tronco 22 à frente."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.285, -.130]))
    r = _pes(ps, (.150, -.495, 0), (-.170, .110, .035), (6, 30), (0, 14))
    _tronco(ps, 24, 14)
    ps.girar("LeftShoulder", (0, 0, 1), -18), ps.girar("RightShoulder", (0, 0, 1), 16)
    r.update(_forcado(c, ps, (-100, -656, 1002), (-78, -850, 900), "ataque_no_acerto", d_kw=dict(lat=(-20, 60), frente=(0, 90), obliqua=30), e_kw=dict(lat=(-20, 50), frente=(10, 100), obliqua=30)))
    barra(c, ps, r)
    return ps, r


def erguido(c):
    """Quadro 26: os dentes no alto, à direita."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.060, -.045]))
    r = _pes(ps, (.150, -.330, 0), (-.170, .110, 0), (0, 40))
    _tronco(ps, 4, 45)
    r.update(_forcado(c, ps, (-120, -330, 960), (-330, -465, 1125), "ataque_erguido", d_kw=dict(lat=(-30, 60), frente=(-20, 90), obliqua=30), e_kw=dict(lat=(-45, 45), frente=(0, 100), obliqua=30)))
    barra(c, ps, r)
    return ps, r


def alerta(c, lado=1):
    """Cabeça a 40 graus para o lado e 25 para baixo: a prova da gola."""
    ps, r = parada(c)
    ps.girar("Neck", (0, 0, 1), 16 * lado), ps.girar("Head", (0, 0, 1), 24 * lado)
    ps.girar("Neck", (1, 0, 0), 9), ps.girar("Head", (1, 0, 0), 14)
    return ps, r


def ajoelhado(c):
    ps = base(c)
    kz = ps.rest["mixamorig:LeftLeg"][2, 3]
    ps.mover("Hips", np.array([0, .0, -(kz - .031)]))
    ps.girar("Spine", (1, 0, 0), 14), ps.girar("Neck", (1, 0, 0), 12)
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", (1, 0, 0), -12), ps.girar(lado + "UpLeg", (0, -1, 0), 4 * s)
        ps.girar(lado + "Leg", (1, 0, 0), 100), ps.girar(lado + "Foot", (1, 0, 0), 62)
        ps.girar(lado + "Arm", (0, 1, 0), 58 * s), ps.girar(lado + "Arm", (1, 0, 0), -24)
        ps.local(lado + "ForeArm", 40)
    r.update(_segura(c, ps))
    barra(c, ps, r)
    return ps, r


def deitado(c):
    """Fim da queda: tombado sobre o lado esquerdo, encolhido, coxas a 75 graus, joelhos a 85. O pano assenta na animação."""
    ps = base(c)
    zq = ps.cabeca("Hips")[2]
    r = {}
    for o, g in (("Spine", 12), ("Spine1", 14), ("Spine2", 10), ("Neck", 8), ("Head", 6)):
        ps.girar(o, (1, 0, 0), g)
    for lado, s, a, j in (("Left", 1, 78, 88), ("Right", -1, 68, 82)):
        ps.girar(lado + "UpLeg", (1, 0, 0), -a), ps.girar(lado + "Leg", (1, 0, 0), j), ps.girar(lado + "Foot", (1, 0, 0), 26)
    ps.girar("LeftArm", (0, 0, 1), -80), ps.girar("LeftArm", (0, 1, 0), 4), ps.local("LeftForeArm", 20)
    ps.girar("RightArm", (0, 1, 0), 40), ps.girar("RightArm", (0, 0, 1), 60), ps.local("RightForeArm", 60)
    for lado, k in (("Left", "E"), ("Right", "D")):          # as abas da frente deitam com a coxa
        o = f"sec_tunica_F{k}"
        ps.girar(o, (1, 0, 0), -(78 if lado == "Left" else 68) * .92)
        ps.girar(f"sec_tunica_T{k}", (1, 0, 0), -34)
    ps.girar("Hips", (0, 1, 0), 90)
    ps.mover("Hips", np.array([0, 0, -zq + .150]))
    r.update(_segura(c, ps))
    prumo(ps, "sec_fita")
    return ps, r


POSES = {"parada": parada, "passo": passo, "erguidos": erguidos, "agachado": agachado, "golpe": golpe, "erguido": erguido, "alerta": alerta, "ajoelhado": ajoelhado, "deitado": deitado}
