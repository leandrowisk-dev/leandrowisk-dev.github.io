"""Poses do Domingos: parada do design e as de teste (passo, braços erguidos, agachado, acerto do martelo, cabeça virada, ajoelhado, sentado, deitado)."""
import numpy as np

import pecas as PE
import props as PR
from comum import pose as PO

EIXOS = {f"sec_avental_{k}{i}": (0, -1) for k in "ED" for i in "12"}
TETO = {"sec_avental_E1": 85, "sec_avental_D1": 85, "sec_avental_E2": 60, "sec_avental_D2": 60, "sec_camisa_T": 45}
MIN_D = {"Index": (24, 36, 18), "Middle": (36, 48, 24), "Ring": (36, 48, 24), "Pinky": (36, 48, 24), "Thumb": (24, 36, 18)}
MIN_E = {"Index": (24, 24, 12), "Middle": (24, 24, 12), "Ring": (24, 24, 12), "Pinky": (24, 24, 12), "Thumb": (0, 0, 0)}


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {"Right": PO.palma(c, "Right", PE.RAIO_MARTELO), "Left": PO.palma(c, "Left", PE.RAIO_TENAZ)}
    return PO.Pose(c)


def _pes(ps, esq, dir_, fora=(25, 25), calc=(0, 0)):
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    a = {}
    for lado, (x, y, dz), f, k in (("Left", esq, fora[0], calc[0]), ("Right", dir_, fora[1], calc[1])):
        s, g = PO.LADOS[lado], np.radians(f)
        a[lado] = PO.perna(ps, lado, (x, y, z + dz), f, (s * np.sin(g), -np.cos(g), 0), pe_x=k)
    return a


def _hastes(c, sobe=0.):
    """Cada haste na altura da mão (`sobe` m da pega do design para o rebite), medida na malha: {osso: (centro, eixo, raio)}."""
    if not hasattr(c, "hastes_"):
        c.hastes_ = {}
    if sobe not in c.hastes_:
        saida = c.hastes_[sobe] = {}
        for osso, peca in (("sec_tenaz", "tenaz"), ("sec_tenaz_b", "tenaz_b")):
            I = np.linalg.inv(np.array(c.arm.data.bones[osso].matrix_local))
            V = c.pecas[peca].V @ I[:3, :3].T + I[:3, 3]
            z0 = sobe + (0. if osso == "sec_tenaz" else -.250)        # a origem de `b` é o rebite, 250 à frente da palma
            T = c.pecas[peca].tris()[0]
            A = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
            P, Q = V[A[:, 0]], V[A[:, 1]]
            f = []
            for z in (z0 - .035, z0 + .035):                 # corte da haste em duas alturas
                k = (P[:, 2] - z) * (Q[:, 2] - z) < 0
                f.append(P[k] + (Q[k] - P[k]) * ((z - P[k, 2]) / (Q[k, 2] - P[k, 2]))[:, None])
            o = [(q.max(0) + q.min(0)) / 2 for q in f]
            saida[osso] = ((o[0] + o[1]) / 2, (o[1] - o[0]) / np.linalg.norm(o[1] - o[0]), float(max(np.ptp(q[:, :2], 0).mean() for q in f) / 2))
    return c.hastes_[sobe]


def _dedos_tenaz(c, ps, sobe=0.):
    """A haste de cima (`a`) fica no vão do polegar, contra a palma; os quatro dedos passam por ela e puxam a de baixo (`b`)."""
    r = {}
    for osso, dedos, pol in (("sec_tenaz_b", ("Index", "Middle", "Ring", "Pinky"), False), ("sec_tenaz", (), True)):
        q, eixo, raio = _hastes(c, sobe)[osso]
        M = ps.M[osso]
        p, e = M[:3, :3] @ q + M[:3, 3], M[:3, :3] @ eixo
        r.update(PO.fechar(ps, "Left", p - e * .1, p + e * .1, raio, dedos=dedos, minimo=MIN_E, polegar=pol))
    return {"Left_dedos": r}


def _maos(c, ps, martelo=None, tenaz=None, graus=5., d_kw=None, e_kw=None, sobe=0.):
    """martelo, tenaz: matrizes no mundo (ou None: ficam onde a mão está). `sobe`: a mão escorrega para o rebite (tenaz aberta)."""
    r = {}
    for lado, mt, kw, osso in (("Right", martelo, d_kw, "sec_arma"), ("Left", tenaz, e_kw, "sec_tenaz")):
        if mt is None:
            continue
        mt = np.array(mt)
        p, pal = mt[:3, 3], c.palma[lado]
        if lado == "Left" and sobe:                          # perto do rebite as hastes ficam mais juntas: a palma encosta na `a`
            q, _, rh = _hastes(c, sobe)["sec_tenaz"]
            p, pal = p + mt[:3, 2] * sobe, PO.palma(c, "Left", abs(float(q[1])) + rh)
        r[lado] = PO.braco(ps, lado, p, mt[:3, 2], pal, **(kw or {}))
        ps.matriz(osso, mt)
    Mb = np.array(PR.abertura(graus)[1])
    ps.matriz("sec_tenaz_b", ps._antes("sec_tenaz_b") @ Mb)
    M = ps.M["sec_arma"]
    r["Right_dedos"] = PO.fechar(ps, "Right", M[:3, 3] - M[:3, 2] * .1, M[:3, 3] + M[:3, 2] * .1, PE.RAIO_MARTELO, minimo=MIN_D)
    r.update(_dedos_tenaz(c, ps, sobe))
    return r


def barra(c, ps, r):
    """Cada aba abre só o que a coxa do seu lado empurra; o painel de baixo volta à vertical (peso do couro)."""
    p = getattr(c, "pecas", None)
    if not p:
        return
    e1, e2 = ({k: v for k, v in EIXOS.items() if k[-1] == i} for i in "12")
    q, so = ([p["avental"]], [p["calca_E"], p["calca_D"], p["_pernas"]]), {}
    r["barra"] = PO.soltar_saia(ps, *q, e1, soma_=so, voltas=20, teto=TETO, folga=.004)
    Rq = ps.delta("Hips")[:3, :3]
    for o, e in e2.items():
        ps.girar(o, Rq @ np.cross([0, 0, -1.], np.array([*e, 0.])), -.75 * so[o[:-1] + "1"])
    r["barra2"] = PO.soltar_saia(ps, *q, e2, voltas=20, alav=.06, teto=TETO, folga=.010)
    r["camisa"] = PO.soltar_saia(ps, [p["camisa_barra"]], q[1], {"sec_camisa_T": (0, 1)}, voltas=16, teto=TETO, folga=.004)


def _tronco(ps, tras=8., quadril=(0, -.040, -.010)):
    """Quadril à frente, tronco para trás, queixo baixo."""
    ps.mover("Hips", np.array(quadril, float))
    for o, k in (("Spine", .40), ("Spine1", .35), ("Spine2", .25)):
        ps.girar(o, (1, 0, 0), -tras * k)
    ps.girar("Neck", (1, 0, 0), 6 + tras * .5), ps.girar("Head", (1, 0, 0), 5 + tras * .4)


def parada(c):
    ps = base(c)
    _tronco(ps)
    r = _pes(ps, (.200, -.030, 0), (-.200, .015, 0))
    for s, n in ((1, "Left"), (-1, "Right")):
        ps.girar(n + "Shoulder", (0, 0, 1), -10 * s), ps.girar(n + "Shoulder", (0, 1, 0), 5 * s)
    d = np.array([0, -28, 0.])
    r.update(_maos(c, ps, PR.matriz_martelo_na_pose(tuple(np.array([-235, -300, 1010.]) + d), tuple(np.array([-126, -456, 1144.]) + d)),
                   PR.matriz_tenaz_na_pose(tuple(np.array([205, -330, 985.]) + d), tuple(np.array([43, -678, 1053.]) + d)),
                   d_kw=dict(lat=(12, 60), frente=(-20, 60), obliqua=25), e_kw=dict(lat=(12, 60), frente=(-10, 60), obliqua=20)))
    barra(c, ps, r)
    return ps, r


def passo(c):
    """Passo curto, tronco para trás, ferramentas baixas e apontadas para a frente."""
    ps = base(c)
    _tronco(ps, 6, (0, -.02, -.030))
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    r = {"Pe_E": PO.perna(ps, "Left", (.150, -.270, z + .02), 18, pe_x=-14), "Pe_D": PO.perna(ps, "Right", (-.150, .230, z + .092), 18, pe_x=28)}
    ps.local("LeftArm", 0, 0, -64), ps.local("RightArm", 0, 0, 62)
    ps.girar("LeftArm", (1, 0, 0), 12), ps.girar("RightArm", (1, 0, 0), -22)
    ps.local("LeftForeArm", 38), ps.local("RightForeArm", 48)
    r.update(_maos(c, ps))
    barra(c, ps, r)
    return ps, r


def erguidos(c):
    ps = base(c)
    ps.girar("LeftShoulder", (0, -1, 0), 14), ps.girar("RightShoulder", (0, 1, 0), 14)
    ps.girar("LeftArm", (0, -1, 0), 46), ps.girar("RightArm", (0, 1, 0), 46)
    ps.local("LeftForeArm", 60), ps.local("RightForeArm", 75)
    return ps, _maos(c, ps, graus=16)


def agachado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .12, -.20]))
    for o in ("Spine", "Spine1", "Spine2"):
        ps.girar(o, (1, 0, 0), 7)
    r = _pes(ps, (.20, -.04, 0), (-.20, -.04, 0), (25, 25))
    ps.local("LeftArm", 0, 0, -36), ps.local("RightArm", 0, 0, 36)
    ps.girar("LeftArm", (1, 0, 0), -34), ps.girar("RightArm", (1, 0, 0), -30)
    ps.local("LeftForeArm", 45), ps.local("RightForeArm", 45)
    r.update(_maos(c, ps))
    barra(c, ps, r)
    return ps, r


def golpe(c):
    """Quadro 21: a tenaz prende a 14 graus, a cabeça do martelo acerta 115 à frente da boca."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.03, -.045]))
    for o, g in (("Spine", 7), ("Spine1", 7), ("Spine2", 6)):
        ps.girar(o, (1, 0, 0), g)
    ps.girar("Spine1", (0, 0, 1), 12), ps.girar("Spine2", (0, 0, 1), 10), ps.girar("Head", (0, 0, 1), -14)
    r = _pes(ps, (.180, -.290, 0), (-.210, .120, 0), (15, 40))
    ps.girar("RightShoulder", (0, 0, 1), 14), ps.girar("LeftShoulder", (0, 0, 1), -4)
    r.update(_maos(c, ps, PR.matriz_martelo_na_pose((-130, -560, 1105), (-10, -740, 1000), (.0, -.5, -.86)), PR.matriz_tenaz_na_pose((225, -345, 965), (45, -625, 975)), 14., sobe=.10,
                   d_kw=dict(lat=(-5, 70), frente=(10, 95), obliqua=30), e_kw=dict(lat=(0, 70), frente=(-30, 60), obliqua=25)))
    barra(c, ps, r)
    return ps, r


def alerta(c, lado=1):
    """Cabeça a 40 graus para o lado e 25 para baixo: a prova da gola e da papada."""
    ps, r = parada(c)
    ps.girar("Neck", (0, 0, 1), 16 * lado), ps.girar("Head", (0, 0, 1), 24 * lado)
    ps.girar("Neck", (1, 0, 0), 5), ps.girar("Head", (1, 0, 0), 8)
    return ps, r


def ajoelhado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .0, -.390]))
    ps.girar("Spine", (1, 0, 0), 8), ps.girar("Neck", (1, 0, 0), 14)
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", (1, 0, 0), -14), ps.girar(lado + "UpLeg", (0, -1, 0), 6 * s)
        ps.girar(lado + "Leg", (1, 0, 0), 100), ps.girar(lado + "Foot", (1, 0, 0), 60)
        ps.girar(lado + "Arm", (0, 1, 0), 54 * s), ps.girar(lado + "Arm", (1, 0, 0), -26)
        ps.local(lado + "ForeArm", 40)
    r.update(_maos(c, ps))
    barra(c, ps, r)
    return ps, r


def deitado(c):
    """Quadro 32 da queda: sentado, joelhos meio abertos, uma aba sobre cada coxa. O couro assenta na animação (comum/saia.py)."""
    ps = base(c)
    zq = ps.cabeca("LeftUpLeg")[2]
    ps.mover("Hips", np.array([0, .15, -(zq - .125)]))
    ps.girar("Hips", (1, 0, 0), -14), ps.girar("Spine", (1, 0, 0), 10), ps.girar("Neck", (1, 0, 0), 14)
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", (1, 0, 0), -80), ps.girar(lado + "UpLeg", (0, 0, 1), 16 * s)
        ps.girar(lado + "Leg", (1, 0, 0), 22), ps.girar(lado + "Foot", (1, 0, 0), 24)
        ps.girar(lado + "Arm", (0, 1, 0), 50 * s), ps.local(lado + "ForeArm", 30)
    r.update(_maos(c, ps))
    for lado, k in (("Left", "E"), ("Right", "D")):          # cada aba deita com a coxa do seu lado
        o = f"sec_avental_{k}1"
        D = ps.delta(lado + "UpLeg")
        m = D @ ps.rest[o]
        m[:3, 3] += D[:3, :3] @ np.array([0, .115, 0])       # o couro pende longe da coxa em pé; sentado, pousa nela
        ps.matriz(o, m)
    ps.girar("sec_camisa_T", (1, 0, 0), 60)
    return ps, r


POSES = {"parada": parada, "passo": passo, "erguidos": erguidos, "agachado": agachado, "golpe": golpe, "alerta": alerta, "ajoelhado": ajoelhado, "deitado": deitado}
