"""Poses da Sancha: parada do design e as de teste (passo, braços erguidos, agachada, tiro, mirando a pé, cabeça virada, ajoelhada, deitada)."""
import numpy as np
from mathutils import Matrix

import pecas as PE
import props as PR
from comum import pose as PO

EIXOS = {"sec_saia_FE1": (.30, -1.), "sec_saia_FD1": (-.30, -1.), "sec_saia_T1": (0., 1.)}
EIXOS = {k: tuple(np.array(v) / np.linalg.norm(v)) for k, v in EIXOS.items()}
TETO = {"sec_saia_FE1": 60, "sec_saia_FD1": 60, "sec_saia_T1": 50}
MINIMO = {"Index": (24, 36, 18), "Middle": (24, 36, 18), "Ring": (24, 36, 18), "Pinky": (24, 36, 18), "Thumb": (24, 36, 18)}
MOLE = {"Index": (8, 14, 8), "Middle": (14, 20, 12), "Ring": (18, 24, 14), "Pinky": (22, 26, 14)}


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {"Right": PO.palma(c, "Right", PE.RAIO_FLECHA), "Left": PO.palma(c, "Left", PE.RAIO_PEGA)}
    return PO.Pose(c)


def _poe(ps, osso, mundo, ref):
    """mundo: matriz (m) do prop; ref: osso cujo descanso é o referencial do prop."""
    ps.matriz(osso, np.array(mundo, float) @ np.linalg.inv(ps.rest[ref]) @ ps.rest[osso])


def arco(ps, mundo, puxada=PR.RECUO):
    m = Matrix(np.array(mundo).tolist())
    b = m.copy()
    b.translation = m.translation * 1000
    for o, k in PR.matrizes_do_arco(puxada, b).items():
        k = np.array(k)
        k[:3, 3] /= 1000
        _poe(ps, o, k, "sec_arco")


def flecha(ps, mundo=None):
    """None = escondida, como no jogo: escala 0,001 no osso."""
    if mundo is None:
        M = ps.M["sec_arma"].copy()
        M[:3, :3] *= .001
        ps.matriz("sec_arma", M)
    else:
        _poe(ps, "sec_arma", mundo, "sec_arma")


def _pes(ps, esq, dir_, fora=(12, 12), calc=(0, 0), joelho=None):
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    a = {}
    for lado, (x, y, dz), f, k in (("Left", esq, fora[0], calc[0]), ("Right", dir_, fora[1], calc[1])):
        s, g = PO.LADOS[lado], np.radians(f)
        a[lado] = PO.perna(ps, lado, (x, y, z + dz), f, (s * np.sin(g), -np.cos(g), 0), pe_x=k)
    return a


def dedos(ps, lado, tab=MOLE, k=1.):
    s = PO.LADOS[lado]
    for d, g in tab.items():
        for i, a in enumerate(g):
            ps.local(f"{lado}Hand{d}{i + 1}", 0, 0, -s * a * k)


def pega(c, ps, mundo, r, puxada=PR.RECUO, **kw):
    """A mão esquerda fecha na pega do arco."""
    mt = np.array(mundo)
    e, p = mt[:3, 2], mt[:3, 3]
    r["Left"] = PO.braco(ps, "Left", p, e, c.palma["Left"], **{**dict(lat=(5, 50), frente=(0, 70), obliqua=30), **kw})
    arco(ps, mt, puxada)
    r["Left_dedos"] = PO.fechar(ps, "Left", p - e * .1, p + e * .1, PE.RAIO_PEGA, minimo=MINIMO)


def _solto(c, ps, r, puxada=PR.RECUO):
    """Arco como a mão o levar, para as provas do corpo."""
    M = ps.delta("LeftHand") @ ps.rest["sec_arco"]
    arco(ps, M, puxada)
    e, p = M[:3, 2], M[:3, 3]
    r["Left_dedos"] = PO.fechar(ps, "Left", p - e * .1, p + e * .1, PE.RAIO_PEGA, minimo=MINIMO)


def pano(c, ps, r):
    """Trança solta nas costas; aljava com o quadril; barra afastada das coxas."""
    D = ps.delta("Spine2")[:3, :3]
    y = D @ np.array([0, 0, -1.])
    g = np.degrees(np.arctan2(D[1, 0], D[0, 0]))
    Z = PO.rot((0, 0, 1), g)
    frente = Z @ np.array([0, -1., 0])
    rumo = D if y @ frente < 0 else Z                        # curvada para a frente, a trança deita nas costas; senão cai a prumo
    for i in (1, 2, 3):
        ps.orientar(f"sec_tranca{i}", rumo)
    p = getattr(c, "pecas", None)
    if p and "tunica_frente" in p:
        r["barra"] = PO.soltar_saia(ps, [p["tunica_frente_avesso"], p["tunica_tras_avesso"]], [p[k].filtra(p[k].centros()[:, 2] < .84) for k in ("calca_E", "calca_D")], EIXOS, folga=.004, voltas=30, alav=.08, teto=TETO)


def _tronco(ps, frente=0., vira=0., cabeca=0., deita=0.):
    for o, k in (("Spine", .35), ("Spine1", .35), ("Spine2", .30)):
        ps.girar(o, (0, 0, 1), vira * k)
    fr = PO.rot((0, 0, 1), vira) @ np.array([1., 0, 0])
    for o, k in (("Spine", .35), ("Spine1", .35), ("Spine2", .30)):
        ps.girar(o, fr, frente * k)
    ps.girar("Neck", fr, -frente * .4), ps.girar("Head", fr, -frente * .6)
    ps.girar("Neck", (0, 0, 1), -vira * .45 + cabeca * .4), ps.girar("Head", (0, 0, 1), -vira * .55 + cabeca * .6)
    if deita:
        ps.girar("Head", (0, 1, 0), deita)


def _boca_da_aljava(c, ps, r, alvo=(-.265, -.090, 1.030)):
    """A direita pousa na boca da aljava, cotovelo aberto."""
    r["Right"] = PO.braco(ps, "Right", alvo, (.80, .45, .20), c.palma["Right"], lat=(20, 70), frente=(-70, 20), obliqua=30, dedos=(-.45, -.75, -.55))
    dedos(ps, "Right")
    ps.local("RightHandThumb1", 0, 0, 10)


def parada(c):
    ps = base(c)
    ps.mover("Hips", np.array([.030, .0, -.010]))
    ps.girar("Hips", (0, 1, 0), -3)
    r = _pes(ps, (.125, .020, 0), (-.135, -.130, .058), (10, 16), (0, 20))
    ps.girar("Spine", (0, 1, 0), 3)
    _tronco(ps, -1, 0, 20, 5)
    pega(c, ps, PR.matriz_arco_na_pose(), r)
    _boca_da_aljava(c, ps, r)
    flecha(ps)
    pano(c, ps, r)
    return ps, r


def passo(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.045]))
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    r = {"Pe_E": PO.perna(ps, "Left", (.085, -.330, z + .02), 6, pe_x=-14), "Pe_D": PO.perna(ps, "Right", (-.085, .320, z + .105), 6, pe_x=34)}
    _tronco(ps, 5, 5)
    pega(c, ps, PR.matriz_arco_na_pose((270, -250, 1030), (.42, .25, .87), (353, -151, 961)), r)
    r["Right"] = PO.braco(ps, "Right", (-.330, -.120, .900), (.45, -.80, .2), c.palma["Right"], lat=(5, 60), frente=(-50, 50), obliqua=30, dedos=(-.1, -.4, -1))
    dedos(ps, "Right")
    flecha(ps)
    pano(c, ps, r)
    return ps, r


def erguidos(c):
    ps = base(c)
    r = {}
    ps.girar("LeftShoulder", (0, -1, 0), 14), ps.girar("RightShoulder", (0, 1, 0), 14)
    ps.girar("LeftArm", (0, -1, 0), 48), ps.girar("RightArm", (0, 1, 0), 48)
    ps.local("LeftForeArm", 40), ps.local("RightForeArm", 40)
    _solto(c, ps, r)
    flecha(ps)
    dedos(ps, "Right")
    pano(c, ps, r)
    return ps, r


def agachado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .12, -.30]))
    r = _pes(ps, (.17, -.08, 0), (-.17, .03, 0), (14, 18))
    _tronco(ps, 22)
    pega(c, ps, PR.matriz_arco_na_pose((250, -330, 800), (.70, .25, .66), (330, -231, 720)), r)
    r["Right"] = PO.braco(ps, "Right", (-.270, -.300, .740), (.75, -.5, .2), c.palma["Right"], lat=(5, 60), frente=(0, 70), obliqua=30)
    dedos(ps, "Right")
    flecha(ps)
    pano(c, ps, r)
    return ps, r


def _mira(c, ps, r, puxada=500.):
    """Corpo a 60 graus, braço do arco esticado, a corda nos dedos junto ao queixo."""
    pg = PR.matriz_arco_no_tiro()
    pega(c, ps, pg, r, puxada, lat=(-30, 110), frente=(20, 120), punho=50)
    fl = PR.matriz_flecha()
    d = np.array(fl)[:3, 2]
    # a corda passa na dobra das pontas dos três dedos: a palma fica 78 atrás do encaixe, de lado, polegar para baixo e para dentro
    r["Right"] = PO.braco(ps, "Right", (-.058, -.134, 1.450), (-.12, .10, 1.), c.palma["Right"], lat=(20, 175), frente=(-90, 100), obliqua=25, dedos=d, punho=50)
    for q, g in {"Index": (4, 58, 52), "Middle": (6, 60, 54), "Ring": (8, 62, 54), "Pinky": (40, 70, 40)}.items():
        for i, a in enumerate(g):
            ps.local(f"RightHand{q}{i + 1}", 0, 0, a)
    ps.local("RightHandThumb1", 20, 0, 20), ps.local("RightHandThumb2", 0, 0, 25), ps.local("RightHandThumb3", 0, 0, 25)
    flecha(ps, fl)                                           # depois do braço, que a leva


def golpe(c):
    """Quadro 21: puxada cheia, um instante antes de largar."""
    ps = base(c)
    ps.mover("Hips", np.array([.02, -.030, -.035]))
    ps.girar("Hips", (0, 0, 1), -35)
    r = _pes(ps, (.060, -.290, 0), (-.130, .230, 0), (-10, 65))
    _tronco(ps, 0, -25)
    ps.girar("Neck", (0, 0, 1), 12), ps.girar("Head", (0, 0, 1), 22)
    ps.girar("Head", (0, 1, 0), -5)
    ps.girar("LeftShoulder", (0, 0, 1), 6), ps.girar("RightShoulder", (0, 0, 1), -10)
    _mira(c, ps, r)
    pano(c, ps, r)
    return ps, r


def alerta(c, lado=1):
    """Cabeça a 40 graus para o lado e 25 para baixo: a prova da gola."""
    ps, r = parada(c)
    ps.girar("Neck", (0, 0, 1), 8 * lado), ps.girar("Head", (0, 0, 1), 12 * lado)
    ps.girar("Neck", (1, 0, 0), 9), ps.girar("Head", (1, 0, 0), 14)
    pano(c, ps, {})
    return ps, r


def ajoelhado(c):
    ps = base(c)
    kz = ps.rest["mixamorig:LeftLeg"][2, 3]
    ps.mover("Hips", np.array([0, .0, -(kz - .052)]))
    ps.girar("Spine", (1, 0, 0), 10), ps.girar("Neck", (1, 0, 0), 8)
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", (1, 0, 0), -12), ps.girar(lado + "UpLeg", (0, -1, 0), 4 * s)
        ps.girar(lado + "Leg", (1, 0, 0), 100), ps.girar(lado + "Foot", (1, 0, 0), 62)
    ps.girar("RightArm", (0, 1, 0), -62), ps.girar("RightArm", (1, 0, 0), -24), ps.local("RightForeArm", 40)
    pega(c, ps, PR.matriz_arco_na_pose((270, -330, 690), (.70, .25, .66), (350, -231, 610)), r)
    dedos(ps, "Right")
    flecha(ps)
    pano(c, ps, r)
    return ps, r


def deitado(c):
    """Fim da queda: de costas, torcida, joelhos juntos caídos para a esquerda, braço direito acima da cabeça. O arco fica ao lado. O pano assenta na animação."""
    ps = base(c)
    zq = ps.cabeca("Hips")[2]
    r = {}
    ps.girar("Hips", (0, 0, 1), 38)
    for o in ("Spine", "Spine1", "Spine2"):
        ps.girar(o, (0, 0, 1), -12)
    ps.girar("Neck", (0, 0, 1), -20), ps.girar("Head", (0, 0, 1), -24)
    D = ps.delta("Hips")[:3, :3]
    for lado, a, j in (("Left", 52, 74), ("Right", 60, 80)):
        ps.girar(lado + "UpLeg", D @ np.array([-1., 0, 0]), a), ps.girar(lado + "Leg", D @ np.array([1., 0, 0]), j), ps.girar(lado + "Foot", D @ np.array([1., 0, 0]), 24)
    ps.girar("RightArm", (0, 1, 0), 62), ps.local("RightForeArm", 45)
    ps.girar("LeftArm", (0, 1, 0), 34), ps.local("LeftForeArm", 25)
    dedos(ps, "Right"), dedos(ps, "Left")
    ps.girar("Hips", (1, 0, 0), -90)
    ps.mover("Hips", np.array([0, 0, -zq + .125]))
    m = np.eye(4)
    m[:3, :3] = np.c_[(0, 0, 1.), PO.unit(np.array([.95, .30, 0])), PO.unit(np.array([-.30, .95, 0]))]
    m[:3, 3] = [.62, .45, .030]
    arco(ps, m)
    flecha(ps)
    for i in (1, 2, 3):
        ps.orientar(f"sec_tranca{i}", ps.delta("Spine2")[:3, :3])
    for o, k in (("sec_saia_FE1", .8), ("sec_saia_FD1", .8)):
        ps.girar(o, ps.delta("Hips")[:3, :3] @ np.array([-1., 0, 0]), 50 * k)
    return ps, r


POSES = {"parada": parada, "passo": passo, "erguidos": erguidos, "agachado": agachado, "golpe": golpe, "alerta": alerta, "ajoelhado": ajoelhado, "deitado": deitado}
