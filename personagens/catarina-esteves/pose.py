"""Poses da Catarina: parada do design e as de teste (passo, golpe de baixo, golpe do alto, alerta com a mão no nó de 20, agachada,
ajoelhada, deitada, braços erguidos)."""
import numpy as np

import pecas as PE
import props as PR
from comum import pose as PO, saia_perna as SP

TETO = {**{k: 75 for k in ("sec_saia_FE1", "sec_saia_FD1")}, **{k: 60 for k in ("sec_saia_FE2", "sec_saia_FD2")}, **{k: 45 for k in ("sec_saia_TE1", "sec_saia_TD1")}, "sec_saia_TE2": 30, "sec_saia_TD2": 30}
MINIMO = {"Index": (12, 24, 14), "Middle": (24, 36, 18), "Ring": (24, 36, 18), "Pinky": (24, 36, 18), "Thumb": (24, 36, 18)}

# Palmas (direita, esquerda), mm. Os alvos do design, (-148, -333, 848) e (-70, -250, 900), dobravam o punho esquerdo 80 graus: o cabo vinha
# quase no rumo do antebraço. Aqui o cabo cruza mais à frente do corpo; a ponta da pá fica a 60 do lugar pedido
PARADA = ((-69, -396, 833), (30, -327, 865))
PEGA = (dict(lat=(5, 60), frente=(-45, 35), obliqua=30), dict(lat=(-10, 55), frente=(-10, 70), obliqua=30))


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {s: PO.palma(c, s, PE.RAIO_CABO) for s in ("Left", "Right")}
    return PO.Pose(c)


def _pes(ps, esq, dir_, fora=(12, 12), calc=(0, 0), joelho=None):
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    a = {}
    for lado, (x, y, dz), f, k in (("Left", esq, fora[0], calc[0]), ("Right", dir_, fora[1], calc[1])):
        s, g = PO.LADOS[lado], np.radians(f)
        a["Pe_" + lado[0]] = PO.perna(ps, lado, (x, y, z + dz), f, joelho or (s * np.sin(g), -np.cos(g), 0), pe_x=k, ponta=max(k, 0))
    return a


def _batedor(c, ps, direita, esquerda, d_kw=None, e_kw=None, giro=25.):
    """As duas mãos no cabo: palmas nos alvos (mm), dedos fechados."""
    mt = np.array(PR.matriz_na_pose(tuple(direita), tuple(esquerda), giro))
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


def barra(c, ps, r, teto=TETO):
    p = getattr(c, "pecas", None)
    if not p or "_pernas" not in p:
        return
    r.update(SP.soltar(ps, [getattr(c, "saia_prova", p["vestido_saia"])], [p[k] for k in ("_pernas", "meia_E", "meia_D", "sapato_E", "sapato_D")], teto))
    # o cordel é só para fora: vai com o painel que está por baixo dele
    s = ps.copia()
    d = s.delta("sec_saia_FE1")[:3, :3] @ np.array([0, 0, -1.])
    a = np.degrees(np.arctan2(-d[1], -d[2]))
    ps.girar("sec_cordel", (1, 0, 0), -max(a, 0) * .9)


def _tronco(ps, frente=0., lado=0., giro=0.):
    """Dobra (graus) somada nas três vértebras: frente +, lado + = para a direita dela, giro + = vira para a esquerda dela."""
    for o in ("Spine", "Spine1", "Spine2"):
        ps.girar(o, (1, 0, 0), frente / 3), ps.girar(o, (0, 1, 0), -lado / 3), ps.girar(o, (0, 0, 1), giro / 3)


def _ombros(ps, abre=0., sobe=0.):
    for s, n in ((1, "Left"), (-1, "Right")):
        ps.girar(n + "Shoulder", (0, 0, 1), s * abre), ps.girar(n + "Shoulder", (0, -1, 0), s * sobe)


def _corpo_parado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .010, -.022]))
    _tronco(ps, 10, 12)
    ps.girar("Neck", (0, 1, 0), 5), ps.girar("Head", (0, 1, 0), 7), ps.girar("Neck", (1, 0, 0), -3), ps.girar("Head", (1, 0, 0), -8)
    r = _pes(ps, (.230, -.015, 0), (-.230, .010, 0), (25, 25))
    return ps, r


def parada(c):
    ps, r = _corpo_parado(c)
    r.update(_batedor(c, ps, *PARADA, *PEGA))
    barra(c, ps, r)
    return ps, r


def passo(c):
    """Andar: passo de 340, o batedor baixo à direita."""
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.030]))
    _tronco(ps, 8, 6, -4)
    ps.girar("Head", (1, 0, 0), -6)
    r = _pes(ps, (.150, -.200, .018), (-.150, .175, .045), (14, 14), (-12, 30))
    r.update(_batedor(c, ps, *(tuple(np.add(q, (-8, -8, 6))) for q in PARADA), *PEGA))
    barra(c, ps, r)
    return ps, r


def erguidos(c):
    """Os dois braços ao alto, com o batedor na direita: prova da axila, da manga e do manto no ombro."""
    ps = base(c)
    _ombros(ps, 0, 14)
    ps.girar("LeftArm", (0, -1, 0), 48), ps.girar("RightArm", (0, 1, 0), 48)
    ps.local("LeftForeArm", 40), ps.local("RightForeArm", 40)
    return ps, _segura(c, ps)


def erguido(c):
    """Quadro 22: o batedor lá no alto, sobre o ombro esquerdo."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.19, -.035]))
    _tronco(ps, 12, -4, 14)
    r = _pes(ps, (.140, -.330, 0), (-.180, .100, .040), (10, 25), (0, 18))
    _ombros(ps, -6, 10)
    r.update(_batedor(c, ps, (75, -454, 1335), (24, -543, 1264), dict(lat=(-90, 70), frente=(30, 150), obliqua=30), dict(lat=(-50, 70), frente=(30, 150), obliqua=30)))
    barra(c, ps, r)
    return ps, r


def agachado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .11, -.21]))
    _tronco(ps, 27)
    r = _pes(ps, (.19, -.03, 0), (-.19, -.03, 0), (18, 18))
    ps.local("LeftArm", 0, 0, -40), ps.local("RightArm", 0, 0, 40)
    ps.girar("LeftArm", (1, 0, 0), -40), ps.girar("RightArm", (1, 0, 0), -34)
    ps.local("LeftForeArm", 55), ps.local("RightForeArm", 45)
    r.update(_segura(c, ps))
    barra(c, ps, r)
    return ps, r


def golpe(c):
    """Quadro 14: de baixo para cima, joelhos a 40 graus, passo de 300 com o pé esquerdo."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.190, -.120]))
    _tronco(ps, 38, 4, 4)
    ps.girar("Neck", (1, 0, 0), -8), ps.girar("Head", (1, 0, 0), -14)
    r = _pes(ps, (.170, -.345, 0), (-.200, .070, .045), (14, 25), (0, 18))
    _ombros(ps, -14)
    r.update(_batedor(c, ps, (-101, -632, 655), (-70, -520, 700), dict(lat=(-25, 60), frente=(0, 100), obliqua=30), dict(lat=(-45, 50), frente=(0, 100), obliqua=30)))
    barra(c, ps, r)
    return ps, r


def nos_na_pose(c, ps):
    """Centro do nó de 20 (mm) na pose."""
    x, z = PE.CORDEL
    p = np.array([x, PE.Y_CORDEL, z + PR.NOS[PR.GASTO][0] / 1000])
    return (ps.delta("sec_cordel") @ np.r_[p, 1])[:3]


def alerta(c, lado=1):
    """Cabeça a 40 graus para o lado e 25 para baixo (prova da gola); a esquerda larga o cabo e pega o nó de 20 entre o polegar e dois dedos."""
    ps, r = _corpo_parado(c)
    ps.girar("Neck", (0, 0, 1), 16 * lado), ps.girar("Head", (0, 0, 1), 24 * lado)
    ps.girar("Neck", (1, 0, 0), 9), ps.girar("Head", (1, 0, 0), 16)
    mt = np.array(PR.matriz_na_pose((-250, -375, 808), (-191, -274, 765), 25))
    r["Right"] = PO.braco(ps, "Right", mt[:3, 3], mt[:3, 2], c.palma["Right"], lat=(12, 60), frente=(-45, 30), obliqua=25)
    ps.matriz("sec_arma", mt)
    p, e = mt[:3, 3], mt[:3, 2]
    r["Right_dedos"] = PO.fechar(ps, "Right", p - e * .1, p + e * .1, PE.RAIO_CABO, minimo=MINIMO)
    barra(c, ps, r)
    ps.girar("sec_cordel", (1, 0, 0), -9)                  # ela puxa o cordel para si, longe da saia
    r.update(pinca(c, ps))
    return ps, r


def pinca(c, ps):
    """A mão esquerda pega o nó de 20 entre a ponta do polegar e a do indicador e do médio."""
    alvo = nos_na_pose(c, ps)
    L = "Left"
    s = 1
    for d, g in (("Index", (48, 44, 22)), ("Middle", (48, 42, 20)), ("Ring", (58, 50, 25)), ("Pinky", (62, 52, 28))):
        for i in (1, 2, 3):
            ps.local(f"{L}Hand{d}{i}", 0, 0, -s * g[i - 1])
    c_, W, V = c, c.alta.W, c.alta.V
    pts = {d: V[W[:, c_.ossos.index(f"mixamorig:{L}Hand{d}3")] > .6] for d in ("Thumb", "Index", "Middle")}

    def ponta(d):
        """Centro da polpa: os pontos da falange da ponta mais perto da palma."""
        D = ps.delta(f"{L}Hand{d}3")
        return pts[d] @ D[:3, :3].T + D[:3, 3]
    melhor = None                                            # polegar que mais se aproxima dos dois dedos, a 20 deles
    for x in range(-60, 61, 10):
        for z in range(-60, 61, 10):
            for k in range(-50, 51, 25):
                ps.local(f"{L}HandThumb1", x, 0, z), ps.local(f"{L}HandThumb2", k), ps.local(f"{L}HandThumb3", k * .6)
                t, i, m = ponta("Thumb").mean(0), ponta("Index").mean(0), ponta("Middle").mean(0)
                a = abs(np.linalg.norm(t - (i + m) / 2) - .041) + .0001 * (abs(x) + abs(z) + abs(k)) * .1 + max(0, .024 - np.linalg.norm(ponta("Thumb")[:, None] - ponta("Index")[None], axis=2).min()) * 0
                if melhor is None or a < melhor[0]:
                    melhor = (a, x, z, k)
    _, x, z, k = melhor
    ps.local(f"{L}HandThumb1", x, 0, z), ps.local(f"{L}HandThumb2", k), ps.local(f"{L}HandThumb3", k * .6)
    D = np.linalg.inv(ps.delta(L + "Hand"))
    q = .5 * ponta("Thumb").mean(0) + .25 * ponta("Index").mean(0) + .25 * ponta("Middle").mean(0)
    of = (D @ np.r_[q, 1])[:3]
    r = PO.braco(ps, L, alvo, (-.75, -.66, 0), of, lat=(0, 55), frente=(-40, 60), obliqua=40, dedos=(-.1, -.3, -.95), punho=45)
    G = {"Index": (48, 44, 22), "Middle": (48, 42, 20)}
    todos = {d: V[(W[:, [c_.ossos.index(f"mixamorig:{L}Hand{d}{i}") for i in (2, 3)]].sum(1)) > .6] for d in G}
    ld = {d: W[(W[:, [c_.ossos.index(f"mixamorig:{L}Hand{d}{i}") for i in (2, 3)]].sum(1)) > .6][:, [c_.ossos.index(f"mixamorig:{L}Hand{d}{i}") for i in (1, 2, 3)]] for d in G}
    for d in G:                                              # com a mão no lugar, cada dedo fecha ou abre até encostar no nó sem entrar nele
        melhor = None
        for k in np.arange(.3, 1.85, .05):
            for ab in range(-12, 13, 4):
                for i in (1, 2, 3):
                    ps.local(f"{L}Hand{d}{i}", 0, ab * (i == 1), -s * G[d][i - 1] * k)
                Ds = [ps.delta(f"{L}Hand{d}{i}") for i in (1, 2, 3)]
                w = ld[d] / ld[d].sum(1, keepdims=True)
                q = sum((todos[d] @ D_[:3, :3].T + D_[:3, 3]) * w[:, [i]] for i, D_ in enumerate(Ds))
                falta = np.linalg.norm(q - alvo, axis=1).min() - .0100
                a = abs(falta) + 3 * max(0, -falta) + .0004 * abs(k - 1) + .00002 * abs(ab)
                if melhor is None or a < melhor[0]:
                    melhor = (a, k, ab)
        for i in (1, 2, 3):
            ps.local(f"{L}Hand{d}{i}", 0, melhor[2] * (i == 1), -s * G[d][i - 1] * melhor[1])
    dist = {d: round((float(np.linalg.norm(ponta(d) - alvo, axis=1).min()) - .010) * 1000, 1) for d in ("Thumb", "Index", "Middle")}
    return {"Left": r, "no_de_20_mm": dist}


def ajoelhado(c):
    """Os dois joelhos no chão, na poça da própria saia."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .0, -.385]))
    _tronco(ps, 16)
    ps.girar("Neck", (1, 0, 0), 18)
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", (1, 0, 0), -10), ps.girar(lado + "UpLeg", (0, -1, 0), 4 * s)
        ps.girar(lado + "Leg", (1, 0, 0), 98), ps.girar(lado + "Foot", (1, 0, 0), 62)
        ps.girar(lado + "Arm", (0, 1, 0), 62 * s), ps.girar(lado + "Arm", (1, 0, 0), -28)
        ps.local(lado + "ForeArm", 35)
    r.update(_segura(c, ps))
    SP.no_chao(ps, dict(F=(12, -4), T=(72, -24)), PE.Z_BARRA)
    ps.girar("sec_cordel", (1, 0, 0), -14)
    return ps, r


def deitado(c):
    """De bruços, joelhos quase esticados: prova grosseira; o pano assenta na animação (comum/saia.py)."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .30, -.605]))
    ps.girar("Hips", (1, 0, 0), 88)
    ps.girar("Head", (0, -1, 0), 55)
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "Foot", (1, 0, 0), 55)
        ps.girar(lado + "Arm", (0, 0, 1), 40 * s)
        ps.local(lado + "ForeArm", 40)
    r.update(_segura(c, ps))
    return ps, r


POSES = {"parada": parada, "passo": passo, "erguidos": erguidos, "agachado": agachado, "golpe": golpe, "erguido": erguido, "alerta": alerta, "ajoelhado": ajoelhado, "deitado": deitado}
