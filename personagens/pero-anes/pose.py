"""Poses do Pero: parada do design (curvado a 46 graus) e as de teste: ereto, 58 e 65 graus com a cabeça virada, passo, braços erguidos,
agachado, acerto do mangual, ajoelhado, sentado e deitado."""
import numpy as np

import pecas as PE
import props as PR
from comum import pose as PO

EIXOS = {"sec_camisa_FE": (.0, -1), "sec_camisa_FD": (.0, -1), "sec_camisa_TE": (.15, 1), "sec_camisa_TD": (-.15, 1)}
EIXOS = {k: tuple(np.array(v) / np.linalg.norm(v)) for k, v in EIXOS.items()}
TETO = {"sec_camisa_FE": 80, "sec_camisa_FD": 80, "sec_camisa_TE": 60, "sec_camisa_TD": 60}
MINIMO = {"Index": (12, 24, 14), "Middle": (24, 36, 18), "Ring": (24, 36, 18), "Pinky": (24, 36, 18), "Thumb": (24, 36, 18)}
CURVA = (("Spine", 14.), ("Spine1", 18.), ("Spine2", 14.))


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {s: PO.palma(c, s, PE.RAIO_CABO) for s in ("Left", "Right")}
    return PO.Pose(c)


def curva(ps, graus=46., cabeca=None, quadril=6.):
    """Curva o tronco `graus` na proporção do design e devolve a cabeça ao olhar reto (ou `cabeca` graus)."""
    if quadril:
        ps.girar("Hips", (1, 0, 0), quadril)
    for o, g in CURVA:
        ps.girar(o, (1, 0, 0), g * graus / 46.)
    v = (graus + quadril) * .86 if cabeca is None else cabeca
    ps.girar("Neck", (1, 0, 0), -v * .41), ps.girar("Head", (1, 0, 0), -v * .59)


def _pes(ps, esq, dir_, fora=(20, 22), calc=(0, 0), abre=6.):
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    a = {}
    for lado, (x, y, dz), f, k in (("Left", esq, fora[0], calc[0]), ("Right", dir_, fora[1], calc[1])):
        s, g = PO.LADOS[lado], np.radians(f + abre)
        a[lado] = PO.perna(ps, lado, (x, y, z + dz), f, (s * np.sin(g), -np.cos(g), 0), pe_x=k)
    return a


def pau(ps, dir_=(0, 0, -1.), parte=.5):
    """Dobra o elo e o pírtigo para o pau apontar para `dir_` no mundo; `parte`: quanto da dobra fica no elo."""
    M = ps.M["sec_arma"]
    d = M[:3, :3].T @ PO.unit(np.asarray(dir_, float))
    g, rumo = np.degrees(np.arccos(np.clip(d[2], -1, 1))), np.degrees(np.arctan2(d[1], d[0]))
    E0, P0 = (np.array(x) for x in PR.elos())
    E, P = (np.array(x) for x in PR.elos(g * parte, g * (1 - parte), rumo))
    ps.matriz("sec_elo", ps._antes("sec_elo") @ np.linalg.inv(E0) @ E)
    ps.matriz("sec_pirtigo", ps._antes("sec_pirtigo") @ np.linalg.inv(P0) @ P)
    return round(float(g), 1)


def _mangual(c, ps, direita, esquerda, pega="parada", giro=0., d_kw=None, e_kw=None, cai=(0, 0, -1.)):
    mt = np.array(PR.matriz_na_pose(tuple(direita), tuple(esquerda), pega, giro))
    e = mt[:3, 2]
    r = {}
    for lado, alvo, kw in (("Right", direita, d_kw), ("Left", esquerda, e_kw)):
        r[lado] = PO.braco(ps, lado, np.asarray(alvo, float) / 1000, e, c.palma[lado], **(kw or {}))
    ps.matriz("sec_arma", mt)
    for lado, alvo in (("Right", direita), ("Left", esquerda)):
        p = np.asarray(alvo, float) / 1000
        r[lado + "_dedos"] = PO.fechar(ps, lado, p - e * .1, p + e * .1, PE.RAIO_CABO, minimo=MINIMO)
    r["dobra_do_mangual"] = pau(ps, cai)
    return r


def _segura(c, ps, cai=(0, 0, -1.)):
    D = ps.delta("RightHand")
    p, e = (D @ np.r_[c.palma["Right"], 1])[:3], D[:3, :3] @ np.array([0, -1., 0])
    r = {"Right_dedos": PO.fechar(ps, "Right", p - e * .1, p + e * .1, PE.RAIO_CABO, minimo=MINIMO)}
    if cai is not None:
        r["dobra_do_mangual"] = pau(ps, cai)
    return r


def prumo(ps, o, quanto=1.):
    """Gira o osso até a ponta apontar para o chão."""
    d = PO.unit(ps.M[o][:3, 1])
    e = np.cross(d, [0, 0, -1.])
    n = np.linalg.norm(e)
    if n > 1e-4:
        ps.girar(o, e / n, quanto * float(np.degrees(np.arctan2(n, d @ np.array([0, 0, -1.])))))


def barra(c, ps, r, teto=TETO, quadril=6., peito=5.):
    """O pano desfaz o giro do quadril (cai a prumo) e cada painel abre o que a perna empurra. `peito`: a frente pende adiante."""
    ax = ps.delta("Hips")[:3, :3] @ np.array([1., 0, 0])
    for o in EIXOS:
        ps.girar(o, ax, -quadril - (peito if "_F" in o else 0))
    p = getattr(c, "pecas", None)
    if p:
        r["barra"] = PO.soltar_saia(ps, [p["camisa_frente"], p["camisa_costas"]], [p["_pernas"], p["calca_E"], p["calca_D"]], EIXOS, folga=.004, voltas=40, alav=.06, teto=teto)
    prumo(ps, "sec_touca")


def _ombros(ps, cai=0., frente=0.):
    for s, n in ((1, "Left"), (-1, "Right")):
        ps.girar(n + "Shoulder", (0, 1, 0), s * cai)
        ps.girar(n + "Shoulder", (0, 0, 1), -s * frente)


def parada(c, graus=46., cabeca=None, braco_=True):
    ps = base(c)
    ps.mover("Hips", np.array([0, .060, -.030]))
    r = _pes(ps, (.150, .010, 0), (-.150, .010, 0))
    curva(ps, graus, cabeca)
    r.update(_pes(ps, (.150, .010, 0), (-.150, .010, 0)))
    _ombros(ps, 4, 6)
    r.update(_mangual(c, ps, (-250, -190, 850), (-65, -505, 906), "parada", d_kw=dict(lat=(5, 60), frente=(-50, 40), obliqua=25), e_kw=dict(lat=(0, 50), frente=(0, 70), obliqua=25)))
    barra(c, ps, r)
    return ps, r


def passo(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .040, -.045]))
    curva(ps)
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    r = {"Pe_E": PO.perna(ps, "Left", (.130, -.190, z + .012), 20, (.45, -1, 0), pe_x=-8), "Pe_D": PO.perna(ps, "Right", (-.130, .230, z + .060), 24, (-.45, -1, 0), pe_x=22)}
    _ombros(ps, 4, 6)
    r.update(_mangual(c, ps, (-255, -170, 850), (-125, -510, 913), "parada", d_kw=dict(lat=(5, 60), frente=(-50, 40), obliqua=25), e_kw=dict(lat=(-10, 50), frente=(0, 80), obliqua=25), cai=(.05, .12, -1)))
    barra(c, ps, r)
    return ps, r


def erguidos(c):
    ps = base(c)
    ps.girar("LeftShoulder", (0, -1, 0), 14), ps.girar("RightShoulder", (0, 1, 0), 14)
    ps.girar("LeftArm", (0, -1, 0), 48), ps.girar("RightArm", (0, 1, 0), 48)
    ps.local("LeftForeArm", 40), ps.local("RightForeArm", 40)
    r = _segura(c, ps)
    prumo(ps, "sec_touca")
    return ps, r


def ereto(c, lado=1):
    """Curva 0, cabeça a 40 graus para o lado."""
    ps = base(c)
    ps.girar("Neck", (0, 0, 1), 16 * lado), ps.girar("Head", (0, 0, 1), 24 * lado)
    ps.local("LeftArm", 0, 0, -58), ps.local("RightArm", 0, 0, 58)
    r = _segura(c, ps)
    prumo(ps, "sec_touca")
    return ps, r


def agachado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .16, -.22]))
    curva(ps, 46)
    r = _pes(ps, (.17, .0, 0), (-.17, .0, 0), (26, 26))
    ps.local("LeftArm", 0, 0, -58), ps.local("RightArm", 0, 0, 58)
    ps.local("LeftForeArm", 40), ps.local("RightForeArm", 40)
    r.update(_segura(c, ps))
    barra(c, ps, r)
    return ps, r


def golpe(c):
    """Quadro 17: o pau na horizontal; tronco a 58 graus. A palma direita vai 70 mais para fora que no design: em -130 o pé do cabo entra na anca."""
    ps = base(c)
    ps.mover("Hips", np.array([.025, -.100, -.080]))
    ps.girar("Hips", (0, 0, 1), -10)
    curva(ps, 58, 44)
    ps.girar("Spine", (0, 0, 1), -10)
    ps.girar("Neck", (0, 0, 1), 10), ps.girar("Head", (0, 0, 1), 14)
    r = _pes(ps, (.140, -.210, 0), (-.160, .120, 0), (14, 30))
    ps.girar("LeftShoulder", (0, 0, 1), -16), ps.girar("RightShoulder", (0, 0, 1), 12)
    r.update(_mangual(c, ps, (-200, -430, 790), (-103, -698, 772), "ataque_no_acerto", d_kw=dict(lat=(-10, 60), frente=(-10, 80), obliqua=30), e_kw=dict(lat=(-10, 50), frente=(0, 90), obliqua=30), cai=(.05, -1, -.02)))
    barra(c, ps, r)
    return ps, r


def alerta(c, lado=1):
    """Curvado, cabeça a 40 graus para o lado: a prova da gola contra a touca."""
    ps, r = parada(c)
    ax = np.array([0, 0, 1.])
    ps.girar("Neck", ax, 16 * lado), ps.girar("Head", ax, 24 * lado)
    prumo(ps, "sec_touca")
    return ps, r


def ajoelhado(c):
    ps = base(c)
    kz = ps.rest["mixamorig:LeftLeg"][2, 3]
    ps.mover("Hips", np.array([0, .0, -(kz - .070)]))
    curva(ps, 40)
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        D = ps.rest["mixamorig:" + lado + "UpLeg"]
        del D
        ps.girar(lado + "UpLeg", (1, 0, 0), -16), ps.girar(lado + "UpLeg", (0, -1, 0), 8 * s)
        ps.girar(lado + "Leg", (1, 0, 0), 98), ps.girar(lado + "Foot", (1, 0, 0), 60)
        ps.girar(lado + "Arm", (0, 1, 0), 58 * s), ps.girar(lado + "Arm", (1, 0, 0), -30)
        ps.local(lado + "ForeArm", 30)
    r.update(_segura(c, ps))
    barra(c, ps, r)
    return ps, r


def sentado(c):
    """Quadro 32 da queda: curva de 65 graus, a frente da camisa cai no colo."""
    ps = base(c)
    zq = ps.cabeca("LeftUpLeg")[2]
    ps.mover("Hips", np.array([0, .10, -(zq - .100)]))
    curva(ps, 65, 20, quadril=-16)
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", (1, 0, 0), -62), ps.girar(lado + "UpLeg", (0, 0, 1), 20 * s)
        ps.girar(lado + "Leg", (1, 0, 0), 28), ps.girar(lado + "Foot", (1, 0, 0), 18)
        ps.girar(lado + "Arm", (0, 1, 0), 56 * s), ps.girar(lado + "Arm", (1, 0, 0), -24), ps.local(lado + "ForeArm", 40)
        k = "E" if s > 0 else "D"
        ps.girar(f"sec_camisa_F{k}", (1, 0, 0), -70), ps.girar(f"sec_camisa_T{k}", (1, 0, 0), 62)
    r.update(_segura(c, ps, None))
    prumo(ps, "sec_touca", .6)
    return ps, r


def deitado(c):
    """Fim da queda: sobre o lado esquerdo, costas ainda em curva, joelhos a 50. O pano assenta na animação."""
    ps = base(c)
    zq = ps.cabeca("Hips")[2]
    curva(ps, 50, 22, quadril=0)
    r = {}
    for lado, s, a, j in (("Left", 1, 50, 52), ("Right", -1, 42, 48)):
        ps.girar(lado + "UpLeg", (1, 0, 0), -a), ps.girar(lado + "Leg", (1, 0, 0), j), ps.girar(lado + "Foot", (1, 0, 0), 24)
        k = "E" if s > 0 else "D"
        ps.girar(f"sec_camisa_F{k}", (1, 0, 0), -a * .85), ps.girar(f"sec_camisa_T{k}", (1, 0, 0), -14)
    ps.girar("LeftArm", (0, 0, 1), -70), ps.local("LeftForeArm", 20)
    ps.girar("RightArm", (0, 1, 0), 46), ps.girar("RightArm", (0, 0, 1), 46), ps.local("RightForeArm", 60)
    ps.girar("Hips", (0, 1, 0), 90)
    ps.mover("Hips", np.array([0, 0, -zq + .150]))
    r.update(_segura(c, ps, None))
    prumo(ps, "sec_touca", .7)
    return ps, r


POSES = {"parada": parada, "passo": passo, "erguidos": erguidos, "agachado": agachado, "golpe": golpe, "alerta": alerta, "ereto": ereto, "ajoelhado": ajoelhado, "sentado": sentado, "deitado": deitado}
