"""Poses da Guiomar: parada do design e as de teste (passo, corrida, empurrão com a tampa, corte por cima dela, alerta, agachada,
ajoelhada, deitada, braços erguidos)."""
import numpy as np

import pecas as PE
import props as PR
from comum import pose as PO, saia_perna as SP

TETO = {**{k: 75 for k in ("sec_saia_FE1", "sec_saia_FD1")}, **{k: 60 for k in ("sec_saia_FE2", "sec_saia_FD2")}, **{k: 45 for k in ("sec_saia_TE1", "sec_saia_TD1")}, "sec_saia_TE2": 35, "sec_saia_TD2": 35}
MINIMO = {"Index": (24, 36, 18), "Middle": (24, 36, 18), "Ring": (24, 36, 18), "Pinky": (24, 36, 18), "Thumb": (24, 36, 18)}
TAMPA = ((215, -300, 955), (.50, -.76, .42), (-55, 84, 218))         # palma, normal e alto do design
CUTELO = ((-265, -235, 935), (.25, -.90, .36))
JUNTO = dict(lat=(5, 60), frente=(-35, 45), obliqua=25)


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {"Right": PO.palma(c, "Right", PE.RAIO_CABO), "Left": PO.palma(c, "Left", PE.RAIO_PEGA)}
    return PO.Pose(c)


def _pes(ps, esq, dir_, fora=(12, 12), calc=(0, 0), joelho=None):
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    a = {}
    for lado, (x, y, dz), f, k in (("Left", esq, fora[0], calc[0]), ("Right", dir_, fora[1], calc[1])):
        s, g = PO.LADOS[lado], np.radians(f)
        a["Pe_" + lado[0]] = PO.perna(ps, lado, (x, y, z + dz), f, joelho or (s * np.sin(g), -np.cos(g), 0), pe_x=k, ponta=max(k, 0))
    return a


def cutelo(c, ps, palma, direcao, plano=30., **kw):
    """Cabo do cutelo na palma direita (mm), lâmina para `direcao`."""
    mt = np.array(PR.matriz_cutelo_na_pose(tuple(palma), tuple(direcao), plano))
    p, e = mt[:3, 3], mt[:3, 2]
    r = {"Right": PO.braco(ps, "Right", p, e, c.palma["Right"], **{**JUNTO, **kw})}
    ps.matriz("sec_arma", mt)
    r["Right_dedos"] = PO.fechar(ps, "Right", p - e * .1, p + e * .1, PE.RAIO_CABO, minimo=MINIMO)
    return r


def tampa(c, ps, palma, normal, alto, **kw):
    """Punho fechado na pega, com os nós dos dedos virados para a tábua. `normal`: para onde olha a face de fora."""
    mt = np.array(PR.matriz_tampa_na_pose(tuple(palma), tuple(normal), tuple(alto)))
    p, e = mt[:3, 3], mt[:3, 2]
    r = {"Left": PO.braco(ps, "Left", p, e, c.palma["Left"], dedos=kw.pop("dedos", -mt[:3, 1]), **{**JUNTO, **kw})}
    ps.matriz("sec_tampa", mt)
    r["Left_dedos"] = PO.fechar(ps, "Left", p - e * .1, p + e * .1, PE.RAIO_PEGA, minimo=MINIMO)
    return r


def _segura(c, ps):
    """Fecha as duas mãos no que já seguram, sem mexer nos braços."""
    r = {}
    for lado, o in (("Right", "sec_arma"), ("Left", "sec_tampa")):
        D = ps.delta(lado + "Hand")
        p, e = (D @ np.r_[c.palma[lado], 1])[:3], D[:3, :3] @ np.array([0, -1., 0])
        r[lado + "_dedos"] = PO.fechar(ps, lado, p - e * .1, p + e * .1, PE.RAIO_CABO if lado == "Right" else PE.RAIO_PEGA, minimo=MINIMO)
        if lado == "Left":                                   # no descanso a tampa está de pé; na mão a pega segue a palma
            f = D[:3, :3] @ np.array([1., 0, 0])
            M = np.eye(4)
            M[:3, 2], M[:3, 1] = e, -f
            M[:3, 0], M[:3, 3] = np.cross(-f, e), p
            ps.matriz(o, M)
    return r


def panos(c, ps, r, teto=TETO):
    """Saia, chaves e véu: o que o peso e o corpo fazem com eles."""
    ps.orientar("sec_veu", ps.delta("Spine2")[:3, :3])        # a queda deita nas costas, não segue o pescoço
    p = getattr(c, "pecas", None)
    if not p or "_pernas" not in p:
        return
    r.update(SP.soltar(ps, [getattr(c, "saia_prova", p["vestido_saia"])], [p[k] for k in ("_pernas", "meia_E", "meia_D", "sapato_E", "sapato_D")], teto))
    r["encurta"] = SP.pousar(ps, getattr(c, "saia_prova", p["vestido_saia"]))
    a = []
    for o in ("sec_saia_FE1", "sec_saia_FD1"):
        d = ps.delta(o)[:3, :3] @ np.array([0, 0, -1.])
        a.append(np.degrees(np.arctan2(-d[1], -d[2])))
    a = max(.3 * a[0] + .7 * a[1], 0)                        # as chaves pendem sobre o painel direito, perto do meio
    q = np.degrees(np.arctan2(*(ps.delta("Hips")[:3, :3] @ np.array([0, 0, -1.]))[[1, 2]] * [-1, -1]))
    ps.girar("sec_chaves", (1, 0, 0), -(a - q))


def _tronco(ps, frente=0., lado=0., giro=0.):
    """Dobra (graus) somada nas três vértebras: frente +, lado + = para a direita dela, giro + = vira para a esquerda dela."""
    for o in ("Spine", "Spine1", "Spine2"):
        ps.girar(o, (1, 0, 0), frente / 3), ps.girar(o, (0, 1, 0), -lado / 3), ps.girar(o, (0, 0, 1), giro / 3)


def _ombros(ps, abre=0., sobe=0.):
    for s, n in ((1, "Left"), (-1, "Right")):
        ps.girar(n + "Shoulder", (0, 0, 1), s * abre), ps.girar(n + "Shoulder", (0, -1, 0), s * sobe)


def _corpo_parado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.001]))
    _tronco(ps, -2)
    ps.girar("Neck", (1, 0, 0), -1), ps.girar("Head", (1, 0, 0), -3)
    return ps, _pes(ps, (.130, -.030, 0), (-.130, -.015, 0), (10, 10))


def parada(c):
    ps, r = _corpo_parado(c)
    r.update(tampa(c, ps, *TAMPA)), r.update(cutelo(c, ps, *CUTELO))
    panos(c, ps, r)
    return ps, r


def passo(c):
    """Andar: passo de 300, a cabeça nivelada."""
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.022]))
    ps.girar("Head", (1, 0, 0), -4)
    ps.mover("Hips", np.array([0, .008, 0]))
    r = _pes(ps, (.120, -.165, .004), (-.120, .125, .045), (8, 8), (-2, 20))
    r.update(tampa(c, ps, *TAMPA)), r.update(cutelo(c, ps, *CUTELO))
    panos(c, ps, r)
    return ps, r


def corrida(c):
    """Correr: passo de 500, tronco 8 graus à frente, tampa 60 mais alta."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.02, -.050]))
    _tronco(ps, 8)
    ps.girar("Head", (1, 0, 0), -8)
    r = _pes(ps, (.120, -.280, .020), (-.120, .215, .082), (8, 8), (-8, 34))
    r.update(tampa(c, ps, (190, -330, 1015), *TAMPA[1:])), r.update(cutelo(c, ps, (-285, -230, 925), (.12, -.86, .10)))
    panos(c, ps, r)
    return ps, r


def golpe(c):
    """Quadro 13: empurra com a tampa e o corpo todo; o cutelo ainda atrás do ombro."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.235, -.060]))
    _tronco(ps, 16, 0, -22)
    ps.girar("Neck", (0, 0, 1), 10), ps.girar("Head", (0, 0, 1), 10), ps.girar("Head", (1, 0, 0), -12)
    r = _pes(ps, (.130, -.330, 0), (-.140, .035, .062), (6, 20), (0, 26))
    ps.girar("LeftShoulder", (0, 0, 1), -16)
    r.update(tampa(c, ps, (80, -800, 1090), (.05, -.99, .10), (-60, 12, 200), lat=(-40, 60), frente=(20, 100)))
    r.update(cutelo(c, ps, (-380, -20, 1420), (-.35, .45, .82), 60., lat=(20, 110), frente=(-60, 130), punho=50))
    panos(c, ps, r)
    return ps, r


def corte(c):
    """Quadro 20: o cutelo passa por cima da borda da tampa, à altura do pescoço."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.235, -.060]))
    _tronco(ps, 14, 0, 40)
    ps.girar("Neck", (0, 0, 1), -14), ps.girar("Head", (0, 0, 1), -18), ps.girar("Head", (1, 0, 0), -8)
    r = _pes(ps, (.130, -.330, 0), (-.140, .035, .072), (6, 20), (0, 30))
    ps.girar("RightShoulder", (0, 0, 1), 16)
    r.update(tampa(c, ps, (225, -470, 850), (.42, -.76, .50), (-55, 84, 218), lat=(-10, 80), frente=(-60, 60)))
    r.update(cutelo(c, ps, (-60, -780, 1190), (124, -243, -33), 30., lat=(-60, 90), frente=(30, 120), punho=50))
    panos(c, ps, r)
    return ps, r


def alerta(c, lado=-1):
    """Cabeça a 40 graus para o lado (prova da gola e do véu) e 25 para baixo."""
    ps, r = _corpo_parado(c)
    ps.girar("Neck", (0, 0, 1), 16 * lado), ps.girar("Head", (0, 0, 1), 24 * lado)
    ps.girar("Neck", (1, 0, 0), 10), ps.girar("Head", (1, 0, 0), 19)
    r.update(tampa(c, ps, *TAMPA)), r.update(cutelo(c, ps, *CUTELO))
    panos(c, ps, r)
    return ps, r


def alerta_e(c):
    return alerta(c, 1)


def erguidos(c):
    """Os dois braços ao alto: prova da axila, da manga e do rolo."""
    ps = base(c)
    _ombros(ps, 0, 14)
    ps.girar("LeftArm", (0, -1, 0), 48), ps.girar("RightArm", (0, 1, 0), 48)
    ps.local("LeftForeArm", 40), ps.local("RightForeArm", 40)
    r = _segura(c, ps)
    panos(c, ps, r)
    return ps, r


def _bracos_a_frente(ps, a=40, b=50):
    for s, n in ((1, "Left"), (-1, "Right")):
        ps.girar(n + "Arm", (0, 1, 0), 52 * s), ps.girar(n + "Arm", (1, 0, 0), -a)
        ps.local(n + "ForeArm", b)


def agachado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .10, -.20]))
    _tronco(ps, 24)
    ps.girar("Head", (1, 0, 0), -10)
    r = _pes(ps, (.17, -.05, 0), (-.17, -.05, 0), (14, 14))
    _bracos_a_frente(ps)
    r.update(_segura(c, ps))
    panos(c, ps, r)
    return ps, r


def ajoelhado(c):
    """Os dois joelhos no chão, a prumo; a saia abre em roda."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .0, -.408]))
    _tronco(ps, 4)
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", (1, 0, 0), -10), ps.girar(lado + "UpLeg", (0, -1, 0), 2 * s)
        ps.girar(lado + "Leg", (1, 0, 0), 98), ps.girar(lado + "Foot", (1, 0, 0), 62)
    _bracos_a_frente(ps, 44, 48)
    r.update(_segura(c, ps))
    panos(type("s", (), {})(), ps, r)
    SP.no_chao(ps, dict(F=(14, 6), T=(56, -14)), PE.Z_BARRA)
    ps.girar("sec_chaves", (1, 0, 0), -24)
    return ps, r


def deitado(c):
    """De frente no chão, pernas estendidas: prova grosseira; o pano assenta na animação (comum/saia.py)."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .30, -.625]))
    ps.girar("Hips", (1, 0, 0), 88)
    ps.girar("Head", (0, -1, 0), 55)
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "Foot", (1, 0, 0), 55)
        ps.girar(lado + "Arm", (0, 0, 1), 40 * s)
        ps.local(lado + "ForeArm", 40)
    r.update(_segura(c, ps))
    ps.orientar("sec_veu", ps.delta("Spine2")[:3, :3])
    for o, g in (("FE1", 9), ("FD1", 9), ("FE2", 4), ("FD2", 4), ("TE1", -5), ("TD1", -5), ("TE2", -6), ("TD2", -6)):
        ps.girar("sec_saia_" + o, (1, 0, 0), g)              # a frente fica presa por baixo; as costas pesam sobre as pernas
    return ps, r


POSES = {"parada": parada, "passo": passo, "corrida": corrida, "erguidos": erguidos, "agachado": agachado, "golpe": golpe, "corte": corte, "alerta": alerta, "alerta_e": alerta_e, "ajoelhado": ajoelhado, "deitado": deitado}
