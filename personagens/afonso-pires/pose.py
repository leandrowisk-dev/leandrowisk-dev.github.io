"""Poses do Afonso: parada do design e as de teste (passo, braços erguidos, agachado, largada da pedra, volta da funda, cabeça virada, ajoelhado, deitado)."""
import numpy as np

import pecas as PE
import props as PR
from comum import pose as PO

EIXOS = {"sec_capa_T1": (0., 1.), "sec_capa_T2": (0., 1.), "sec_capa_E1": (.50, -.866), "sec_capa_E2": (.50, -.866)}
TETO = {"sec_capa_T1": 60, "sec_capa_T2": 45, "sec_capa_E1": 55, "sec_capa_E2": 40}
CAPA = tuple(EIXOS)
MINIMO = {"Index": (24, 36, 18), "Middle": (36, 48, 18), "Ring": (36, 48, 18), "Pinky": (36, 48, 18), "Thumb": (24, 36, 18)}
CONCHA = {"Index": (18, 24, 14), "Middle": (20, 28, 16), "Ring": (24, 30, 16), "Pinky": (28, 30, 16)}


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {"Right": PO.palma(c, "Right", PE.RAIO_CORDA), "Left": PO.palma(c, "Left", .025)}       # esquerda: meia pedra e o pano do malhete
    return PO.Pose(c)


def funda(ps, mats):
    """{osso: matriz da funda do descanso ao mundo, mm} -> ossos."""
    T = np.linalg.inv(ps.rest["sec_arma"])
    for o in PE.FUNDA:
        m = np.array(mats[o], float)
        m[:3, 3] /= 1000
        ps.matriz(o, m @ T @ ps.rest[o])


def _pes(ps, esq, dir_, fora=(12, 12), calc=(0, 0)):
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    a = {}
    for lado, (x, y, dz), f, k in (("Left", esq, fora[0], calc[0]), ("Right", dir_, fora[1], calc[1])):
        s, g = PO.LADOS[lado], np.radians(f)
        a[lado] = PO.perna(ps, lado, (x, y, z + dz), f, (s * np.sin(g), -np.cos(g), 0), pe_x=k)
    return a


def _maos(c, ps, direita, esquerda, r, d_kw=None, e_kw=None):
    """Funda em U: cordas fechadas na direita, malhete com a pedra na concha da esquerda, palma para cima."""
    mt = PR.na_pose(tuple(direita), tuple(esquerda))
    funda(ps, mt)
    d = np.array(mt["sec_arma"], float)[:3, 2]
    r["Right"] = PO.braco(ps, "Right", np.asarray(direita, float) / 1000, d, c.palma["Right"], polegar=-1, **{**dict(lat=(10, 60), frente=(-40, 40), obliqua=30), **(d_kw or {})})
    r["Left"] = PO.braco(ps, "Left", np.asarray(esquerda, float) / 1000, (.93, -.30, .10), c.palma["Left"], **{**dict(lat=(5, 50), frente=(0, 70), obliqua=30, dedos=(-.5, -.8, .25)), **(e_kw or {})})
    funda(ps, mt)
    _fecha_direita(c, ps, d, r)
    concha(ps)


def _fecha_direita(c, ps, d, r):
    p = (ps.delta("RightHand") @ np.r_[c.palma["Right"], 1])[:3]
    r["Right_dedos"] = PO.fechar(ps, "Right", p - d * .1, p + d * .1, PE.RAIO_CORDA, minimo=MINIMO)


def concha(ps, lado="Left", k=1.):
    s = PO.LADOS[lado]
    for d, g in CONCHA.items():
        for i, a in enumerate(g):
            ps.local(f"{lado}Hand{d}{i + 1}", 0, 0, -s * a * k)
    ps.local(f"{lado}HandThumb1", 0, 0, -s * 12 * k)


def pano(c, ps, r, bolsa=0.):
    """Capuz com a cabeça; capa a prumo, afastada do que houver por dentro; bolsa a prumo."""
    ps.matriz("sec_capuz", ps.delta("Head") @ ps.rest["sec_capuz"])
    D = ps.delta("Hips")[:3, :3]
    g = np.degrees(np.arctan2(D[1, 0], D[0, 0]))
    Z = PO.rot((0, 0, 1), g)
    for o in CAPA:
        ps.orientar(o, Z)
    ps.orientar("sec_bolsa", Z)
    if bolsa:
        ps.girar("sec_bolsa", Z @ np.array([0, -1., 0]), bolsa)
    p = getattr(c, "pecas", None)
    if p and "capa_avesso" in p:
        r["capa"] = PO.soltar_saia(ps, [p["capa_avesso"]], [p[k] for k in ("_pernas", "calca_E", "calca_D", "camisa_fralda") if k in p], EIXOS, folga=.004, voltas=24, alav=.08, teto=TETO, centro=(0, -.03))


def _tronco(ps, frente=18., vira=0., pescoco=1.):
    for o, k in (("Spine", .35), ("Spine1", .35), ("Spine2", .30)):
        ps.girar(o, (0, 0, 1), vira * k)
    for o, k in (("Spine", .35), ("Spine1", .35), ("Spine2", .30)):
        ps.girar(o, (1, 0, 0), frente * k)
    ps.girar("Neck", (1, 0, 0), -frente * .35 * pescoco), ps.girar("Head", (1, 0, 0), -frente * .60 * pescoco)
    ps.girar("Neck", (0, 0, 1), -vira * .4), ps.girar("Head", (0, 0, 1), -vira * .5)


def parada(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, -.010, -.024]))
    r = _pes(ps, (.110, -.150, .031), (-.110, .110, .031), (10, 20), (10, 10))
    _tronco(ps, 18, -4)
    ps.girar("Head", (0, 0, 1), 6)
    ps.girar("LeftShoulder", (0, 0, 1), -6)
    _maos(c, ps, (-300, -260, 960), (120, -430, 930), r)
    pano(c, ps, r)
    return ps, r


def passo(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.045]))
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    r = {"Pe_E": PO.perna(ps, "Left", (.085, -.280, z + .02), 6, pe_x=-14), "Pe_D": PO.perna(ps, "Right", (-.085, .270, z + .095), 6, pe_x=34)}
    _tronco(ps, 20, 4)
    _maos(c, ps, (-300, -240, 940), (120, -420, 920), r)
    pano(c, ps, r)
    return ps, r


def _pendura(c, ps, r, direcao=(0, -.35, -.94)):
    """Funda esticada a partir da mão direita, para as provas do corpo."""
    p = (ps.delta("RightHand") @ np.r_[c.palma["Right"], 1])[:3]
    funda(ps, PR.girando(tuple(p * 1000), direcao, (1, 0, 0)))
    _fecha_direita(c, ps, np.array(direcao) / np.linalg.norm(direcao), r)


def erguidos(c):
    ps = base(c)
    r = {}
    ps.girar("LeftShoulder", (0, -1, 0), 14), ps.girar("RightShoulder", (0, 1, 0), 14)
    ps.girar("LeftArm", (0, -1, 0), 48), ps.girar("RightArm", (0, 1, 0), 48)
    ps.local("LeftForeArm", 40), ps.local("RightForeArm", 40)
    _pendura(c, ps, r, (-.5, -.3, .8))
    pano(c, ps, r)
    return ps, r


def agachado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .12, -.24]))
    r = _pes(ps, (.16, -.05, 0), (-.16, .02, 0), (14, 18))
    _tronco(ps, 26)
    _maos(c, ps, (-300, -240, 800), (120, -400, 760), r)
    pano(c, ps, r, 8)
    return ps, r


def golpe(c):
    """Quadro 20: larga a corda. A direita à frente e alta; a pedra vai a esticar a funda à direita dele, ainda dentro do malhete."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.120, -.060]))
    r = _pes(ps, (.120, -.370, 0), (-.110, .170, .055), (4, 26), (0, 26))
    _tronco(ps, 14, 28, .8)
    ps.girar("RightShoulder", (0, 1, 0), 10), ps.girar("RightShoulder", (0, 0, 1), 12)
    H, P = np.array([-260, -520, 1500.]), np.array([-915, -450, 1700.])
    d = PO.unit(P - H)
    mt = PR.girando(tuple(H), tuple(d))
    funda(ps, mt)
    r["Right"] = PO.braco(ps, "Right", H / 1000, d, c.palma["Right"], lat=(0, 110), frente=(0, 150), obliqua=40)
    funda(ps, mt)
    _fecha_direita(c, ps, d, r)
    r["Left"] = PO.braco(ps, "Left", (.215, -.330, 1.020), (-.2, -.5, .85), c.palma["Left"], lat=(5, 60), frente=(-20, 80), obliqua=30)
    concha(ps, "Left", .7)
    pano(c, ps, r)
    return ps, r


def erguido(c):
    """Quadro 15: a mão no alto da volta, a funda esticada por trás, por cima do capuz."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.020, -.020]))
    r = _pes(ps, (.120, -.230, 0), (-.120, .130, 0), (6, 30))
    _tronco(ps, 2, -10)
    ps.girar("RightShoulder", (0, 1, 0), 16)
    H = np.array([-210, -40, 1690.])
    d = PO.unit(np.array([.55, .80, .22]))
    mt = PR.girando(tuple(H), tuple(d))
    funda(ps, mt)
    r["Right"] = PO.braco(ps, "Right", H / 1000, d, c.palma["Right"], lat=(60, 180), frente=(-60, 180), obliqua=40)
    funda(ps, mt)
    _fecha_direita(c, ps, d, r)
    r["Left"] = PO.braco(ps, "Left", (.180, -.380, 1.120), (-.2, -.4, .9), c.palma["Left"], lat=(5, 60), frente=(0, 90), obliqua=30)
    concha(ps, "Left", .7)
    pano(c, ps, r)
    return ps, r


def alerta(c, lado=1):
    """Cabeça a 40 graus para o lado e 25 para baixo: a prova da gola e do capuz."""
    ps, r = parada(c)
    ps.girar("Neck", (0, 0, 1), 16 * lado), ps.girar("Head", (0, 0, 1), 24 * lado)
    ps.girar("Neck", (1, 0, 0), 9), ps.girar("Head", (1, 0, 0), 14)
    ps.matriz("sec_capuz", ps.delta("Head") @ ps.rest["sec_capuz"])
    return ps, r


def capuz_caido(c, ps):
    """O capuz arrancado para trás: 105 graus na nuca, seguindo o pescoço."""
    ps.matriz("sec_capuz", ps.delta("Neck") @ ps.rest["sec_capuz"])
    ps.girar("sec_capuz", ps.delta("Neck")[:3, :3] @ np.array([-1., 0, 0]), 105)


def ajoelhado(c):
    ps = base(c)
    kz = ps.rest["mixamorig:LeftLeg"][2, 3]
    ps.mover("Hips", np.array([0, .0, -(kz - .062)]))
    ps.girar("Spine", (1, 0, 0), 14), ps.girar("Neck", (1, 0, 0), -6)
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", (1, 0, 0), -12), ps.girar(lado + "UpLeg", (0, -1, 0), 4 * s)
        ps.girar(lado + "Leg", (1, 0, 0), 100), ps.girar(lado + "Foot", (1, 0, 0), 62)
    _maos(c, ps, (-280, -300, 560), (120, -420, 530), r)
    pano(c, ps, r)
    return ps, r


def deitado(c):
    """Fim da queda: de bruços, braço esquerdo esticado à frente, joelho direito aberto para o lado, capuz caído. O pano assenta na animação."""
    ps = base(c)
    zq = ps.cabeca("Hips")[2]
    r = {}
    ps.girar("Spine2", (1, 0, 0), -6)
    ps.girar("Neck", (0, 0, 1), 32), ps.girar("Head", (0, 0, 1), 38)
    ps.girar("LeftArm", (0, -1, 0), 72), ps.girar("LeftShoulder", (0, -1, 0), 14), ps.local("LeftForeArm", 18)
    ps.girar("RightArm", (0, 1, 0), 30), ps.local("RightForeArm", 70)
    ps.girar("RightUpLeg", (0, 1, 0), 70), ps.girar("RightLeg", (0, -1, 0), 95)
    for s in ("Left", "Right"):
        ps.girar(s + "Foot", ps.delta(s + "Leg")[:3, :3] @ np.array([1., 0, 0]), 55)
    ps.girar("Hips", (1, 0, 0), 90)
    ps.mover("Hips", np.array([0, 0, -zq + .125]))
    ps.matriz("sec_capuz", ps.delta("Neck") @ ps.rest["sec_capuz"])
    ps.girar("sec_capuz", (1, 0, 0), -100)
    for o in ("sec_capa_E1",):
        ps.girar(o, (0, 1, 0), 0)
    _pendura(c, ps, r, (-.9, -.4, -.05))
    return ps, r


POSES = {"parada": parada, "passo": passo, "erguidos": erguidos, "agachado": agachado, "golpe": golpe, "erguido": erguido, "alerta": alerta, "ajoelhado": ajoelhado, "deitado": deitado}


def _esquerdo(ombro, braco, antebraco):
    """Pés da parada, tronco quase reto e o braço esquerdo numa altura dada: a prova da capa em volta dele."""
    def f(c):
        ps = base(c)
        ps.mover("Hips", np.array([0, -.010, -.024]))
        r = _pes(ps, (.110, -.150, .031), (-.110, .110, .031), (10, 20), (10, 10))
        _tronco(ps, 10, -4)
        ps.girar("RightArm", (0, 1, 0), -60)
        for o, L in (("LeftShoulder", ombro), ("LeftArm", braco), ("LeftForeArm", antebraco)):
            for e, g in L:
                ps.girar(o, e, g)
        _pendura(c, ps, r)
        pano(c, ps, r)
        return ps, r
    return f


# braço esquerdo, de baixo até acima da cabeça (ele gira a funda): o conserto da capa é provado nestas
_X, _Y, _Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
BRACO = {"baixo": _esquerdo([], [(_Y, 76)], [(_X, -12)]), "lado": _esquerdo([(_Y, -6)], [(_Y, 0)], [(_Z, -15)]), "frente": _esquerdo([(_Z, -10)], [(_Z, -75)], []),
         "alto": _esquerdo([(_Y, -24)], [(_Y, -62)], [(_Y, -8)]), "gira": _esquerdo([(_Y, -22)], [(_Y, -50), (_Z, 15)], [(_Y, -70)])}
