"""Poses do Soeiro: parada do design (vara ao ombro, polegar na corda) e as de teste."""
import numpy as np
from mathutils import Matrix

import pecas as PE
import props as PR
from comum import pose as PO

TUNICA = ["sec_tunica_FE", "sec_tunica_FD", "sec_tunica_F", "sec_tunica_T"]
EIXOS = {"sec_tunica_FE": (.30, -1), "sec_tunica_FD": (-.30, -1), "sec_tunica_F": (0, -1), "sec_tunica_T": (0, 1)}
EIXOS = {k: tuple(np.array(v) / np.linalg.norm(v)) for k, v in EIXOS.items()}
TETO = {"sec_tunica_FE": 100, "sec_tunica_FD": 100, "sec_tunica_F": 60, "sec_tunica_T": 45}
MINIMO = {"Index": (12, 24, 14), "Middle": (20, 32, 16), "Ring": (20, 32, 16), "Pinky": (20, 32, 16), "Thumb": (20, 30, 16)}
S0, RC = PE.S_PALMA, PE.RAIO_CABO
D_VARA = np.array([-.20, .49, .848]) / np.linalg.norm([-.20, .49, .848])


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {"Right": PO.palma(c, "Right", RC), "Left": PO.palma(c, "Left", .0175)}
    return PO.Pose(c)


def _pes(ps, esq, dir_, fora=(20, 12), calc=(0, 0)):
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    a = {}
    for lado, (x, y, dz), f, k in (("Left", esq, fora[0], calc[0]), ("Right", dir_, fora[1], calc[1])):
        s, g = PO.LADOS[lado], np.radians(f)
        a[lado] = PO.perna(ps, lado, (x, y, z + dz), f, (s * np.sin(g), -np.cos(g), 0), pe_x=k)
    return a


def _vara(c, ps, direita, outro=None, s_outro=1050., s_dir=S0, direcao=None, d_kw=None, esquerda=None, e_kw=None):
    """A vara passa pela palma direita (m) em `s_dir`; `outro` (m) em `s_outro`, ou uma `direcao`. `esquerda`: s da mão esquerda no cabo."""
    d = np.asarray(direita, float)
    o = d + np.asarray(direcao, float) / np.linalg.norm(direcao) * .4 if outro is None else np.asarray(outro, float)
    so = s_dir + 400 if outro is None else s_outro
    mt = np.array(PR.matriz(tuple(d * 1000), tuple(o * 1000), so, s_dir))
    e = mt[:3, 2]
    r = {}
    r["Right"] = PO.braco(ps, "Right", d, e, c.palma["Right"], **(d_kw or {}))
    if esquerda:
        p = (mt @ np.r_[np.array(PR.pega(esquerda)) , 1])[:3]
        r["Left"] = PO.braco(ps, "Left", p, e, c.palma["Left"], **(e_kw or {}))
        ps.matriz("sec_arma", mt)
        r["Left_dedos"] = PO.fechar(ps, "Left", p - e * .1, p + e * .1, float(PR.raio(esquerda)) / 1000, minimo=MINIMO)
    ps.matriz("sec_arma", mt)
    r["Right_dedos"] = PO.fechar(ps, "Right", d - e * .1, d + e * .1, float(PR.raio(s_dir)) / 1000, minimo=MINIMO)
    pano(ps, mt)
    return r


def pano(ps, mt=None, para=(0, 0, -1), abre=0.):
    """As tiras a prumo: giro e posição de `sec_pano_1`; `abre`: graus entre as duas."""
    mt = ps.M["sec_arma"] if mt is None else mt
    L = np.array(PR.pano_a_prumo(Matrix(np.asarray(mt).tolist()), para))
    r0 = lambda o: ps.rest[o]  # noqa: E731
    inv = np.linalg.inv(r0("sec_arma"))
    ps.matriz("sec_pano_1", np.asarray(mt) @ L @ inv @ r0("sec_pano_1"))
    if abre:
        ps.girar("sec_pano_A", (0, 1, 0), abre / 2), ps.girar("sec_pano_B", (0, 1, 0), -abre / 2)


def _segura(c, ps):
    """A vara fica como nasceu na mão direita; só fecha os dedos."""
    D = ps.delta("RightHand")
    p, e = (D @ np.r_[c.palma["Right"], 1])[:3], D[:3, :3] @ np.array([0, 1., 0])
    r = {"Right_dedos": PO.fechar(ps, "Right", p - e * .1, p + e * .1, RC, minimo=MINIMO)}
    pano(ps)
    return r


def _polegar(c, ps, alvo=None):
    """Mão esquerda pousada na corda, na frente do flanco: polegar por trás dela, dedos por fora, frouxos."""
    alvo = PE.MAO_CORDA if alvo is None else alvo
    r = {"Left": PO.braco(ps, "Left", np.asarray(alvo), PE.EIXO_CORDA, c.palma["Left"], polegar=1, lat=(5, 60), frente=(-30, 40), obliqua=25, dedos=(-.75, -.35, -.45))}
    for d, (a, b, g) in {"Index": (26, 34, 16), "Middle": (30, 38, 18), "Ring": (32, 40, 18), "Pinky": (34, 40, 18)}.items():
        for k, x in zip((1, 2, 3), (a, b, g)):
            _dobra(ps, f"LeftHand{d}{k}", x)
    return r


def _dobra(ps, o, g):
    """Fecha uma falange `g` graus para a palma."""
    lado = "Left"
    D = ps.delta(lado + "Hand")[:3, :3]
    ps.girar(o, D @ np.array([0, 1., 0]), g)


def _tronco(ps, frente=0., direita=0.):
    for o, k in (("Spine", .35), ("Spine1", .35), ("Spine2", .30)):
        ps.girar(o, (0, 0, 1), -direita * k)
    for o, k in (("Spine", .35), ("Spine1", .35), ("Spine2", .30)):
        ps.girar(o, (1, 0, 0), frente * k)
    ps.girar("Neck", (1, 0, 0), -frente * .3), ps.girar("Head", (1, 0, 0), -frente * .5)
    ps.girar("Neck", (0, 0, 1), direita * .4), ps.girar("Head", (0, 0, 1), direita * .5)


def _ombros(ps, cai=(0., 0.), frente=(0., 0.)):
    for k, (s, n) in enumerate(((1, "Left"), (-1, "Right"))):
        ps.girar(n + "Shoulder", (0, 1, 0), s * cai[k])
        ps.girar(n + "Shoulder", (0, 0, 1), -s * frente[k])


def barra(c, ps, r, teto=TETO):
    p = getattr(c, "pecas", None)
    if p and "tunica_barra_F" in p:
        r["barra"] = PO.soltar_saia(ps, [p[k] for k in ("tunica_barra_F", "tunica_barra_T")], [p[k] for k in ("_pernas", "calca_E", "calca_D") if k in p], EIXOS, folga=.004, voltas=40, alav=.06, teto=teto)


def corpo_parado(c):
    """Pernas, tronco e ombros da pose parada; os braços vêm depois."""
    ps = base(c)
    ps.mover("Hips", np.array([-.018, .012, -.014]))
    r = _pes(ps, (.150, -.150, 0), (-.128, .034, 0), (20, 14))
    _tronco(ps, 2, 4)
    _ombros(ps, (6, 3), (0, 0))
    return ps, r


def parada(c, esquerda=True):
    ps, r = corpo_parado(c)
    r.update(_vara(c, ps, PE.MAO_VARA, PE.APOIO, PE.S_APOIO, d_kw=dict(lat=(6, 50), frente=(-40, 30), obliqua=25)))
    r.update(_polegar(c, ps))
    barra(c, ps, r)
    return ps, r


def passo(c):
    """Andar: a esquerda vai quase reta, a vara continua no ombro."""
    ps = base(c)
    ps.mover("Hips", np.array([-.010, 0, -.050]))
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    r = {"Pe_E": PO.perna(ps, "Left", (.140, -.330, z + .02), 12, pe_x=-14), "Pe_D": PO.perna(ps, "Right", (-.110, .310, z + .105), 8, pe_x=34)}
    _tronco(ps, 4, 6)
    _ombros(ps, (6, 3))
    k = np.array([.008, -.004, -.036])
    r.update(_vara(c, ps, PE.MAO_VARA + k, PE.APOIO + k, PE.S_APOIO, d_kw=dict(lat=(6, 50), frente=(-40, 30), obliqua=25)))
    r.update(_polegar(c, ps, PE.MAO_CORDA + k))
    barra(c, ps, r)
    return ps, r


def erguidos(c):
    """Prova: os dois braços 48 graus acima da T-pose."""
    ps = base(c)
    ps.girar("LeftShoulder", (0, -1, 0), 14), ps.girar("RightShoulder", (0, 1, 0), 14)
    ps.girar("LeftArm", (0, -1, 0), 48), ps.girar("RightArm", (0, 1, 0), 48)
    ps.local("LeftForeArm", 40), ps.local("RightForeArm", 40)
    return ps, _segura(c, ps)


def agachado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .14, -.28]))
    r = _pes(ps, (.19, -.03, 0), (-.19, -.03, 0), (18, 18))
    for o in ("Spine", "Spine1", "Spine2"):
        ps.girar(o, (1, 0, 0), 9)
    ps.local("LeftArm", 0, 0, -50), ps.local("RightArm", 0, 0, 50)
    ps.girar("LeftArm", (1, 0, 0), -36), ps.girar("RightArm", (1, 0, 0), -36)
    ps.local("LeftForeArm", 55), ps.local("RightForeArm", 55)
    r.update(_segura(c, ps))
    barra(c, ps, r)
    return ps, r


def golpe(c):
    """Quadro 19 do ataque: a vara desceu do alto-direita para o ombro do outro."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.120, -.070]))
    r = _pes(ps, (.160, -.080, 0), (-.150, -.300, 0), (24, 6))
    _tronco(ps, 12, -26)
    r.update(_vara(c, ps, (.124, -.430, 1.275), direcao=(-.338, -.900, .276), s_dir=1250., esquerda=770., d_kw=dict(lat=(-60, 40), frente=(0, 100), obliqua=30), e_kw=dict(lat=(-30, 60), frente=(-70, 60), obliqua=30)))
    barra(c, ps, r)
    return ps, r


def erguido(c):
    """`order`: a vara erguida a prumo com a direita, o braço esquerdo aberto, as tiras cheias."""
    ps, r = corpo_parado(c)
    ps.girar("RightShoulder", (0, 1, 0), 16)
    r.update(_vara(c, ps, (-.340, -.240, 2.000), direcao=(0, -.02, 1), s_dir=1100., d_kw=dict(lat=(150, 180), frente=(-180, -140), obliqua=30, punho=60)))
    ps.girar("LeftArm", (0, 1, 0), 40), ps.local("LeftForeArm", 20)
    pano(ps, abre=40)
    barra(c, ps, r)
    return ps, r


def alerta(c, lado=1):
    """Cabeça a 40 graus para o lado e 25 para baixo: a prova da gola."""
    ps, r = parada(c)
    ps.girar("Neck", (0, 0, 1), 16 * lado), ps.girar("Head", (0, 0, 1), 24 * lado)
    ps.girar("Neck", (1, 0, 0), 9), ps.girar("Head", (1, 0, 0), 16)
    return ps, r


def ajoelhado(c):
    ps = base(c)
    kz = ps.rest["mixamorig:LeftLeg"][2, 3]
    ps.mover("Hips", np.array([0, .0, -(kz - .062)]))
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
    """Fim da queda: sobre o lado esquerdo, perna esquerda reta, direita dobrada a 60. O pano assenta na animação."""
    ps = base(c)
    zq = ps.cabeca("Hips")[2]
    r = {}
    for o, g in (("Spine", 8), ("Spine1", 10), ("Spine2", 8), ("Neck", 6), ("Head", 4)):
        ps.girar(o, (1, 0, 0), g)
    for lado, a, j in (("Left", 14, 6), ("Right", 58, 66)):
        ps.girar(lado + "UpLeg", (1, 0, 0), -a), ps.girar(lado + "Leg", (1, 0, 0), j), ps.girar(lado + "Foot", (1, 0, 0), 26)
    ps.girar("LeftArm", (0, 0, 1), -80), ps.girar("LeftArm", (0, 1, 0), 4), ps.local("LeftForeArm", 20)
    ps.girar("RightArm", (0, 1, 0), -52), ps.girar("RightArm", (0, 0, 1), 60), ps.local("RightForeArm", 60)
    for o, g in (("sec_tunica_FE", 14), ("sec_tunica_FD", 50), ("sec_tunica_F", 30), ("sec_tunica_T", -4)):
        ps.girar(o, (1, 0, 0), -g)
    ps.girar("Hips", (0, 1, 0), 90)
    ps.mover("Hips", np.array([0, 0, -zq + .165]))
    r.update(_segura(c, ps))
    return ps, r


POSES = {"parada": parada, "passo": passo, "erguidos": erguidos, "agachado": agachado, "golpe": golpe, "erguido": erguido, "alerta": alerta, "ajoelhado": ajoelhado, "deitado": deitado}
