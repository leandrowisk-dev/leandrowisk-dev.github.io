"""Poses do Brás: parada do design (pau atravessado à frente, a duas mãos, como quem leva carga), as das ações e as de prova.

`pau` põe a arma no mundo e leva as duas palmas às pegas (direita s 250, esquerda s 640); `fim` abre a túnica e o avental só o que as
pernas pedem."""
import numpy as np

import pecas as PE
import props as PR
from comum import pose as PO
from comum.malha import unit

X, Y, Z = np.eye(3)
EIXOS = {"sec_saia_FE": (.55, -.835), "sec_saia_FD": (-.55, -.835), "sec_saia_F": (0, -1), "sec_saia_T": (0, 1)}
TETO = {"sec_saia_FE": 95, "sec_saia_FD": 95, "sec_saia_F": 75, "sec_saia_T": 60}
MINIMO = {"Index": (20, 34, 18), "Middle": (24, 38, 20), "Ring": (26, 38, 20), "Pinky": (28, 38, 20), "Thumb": (20, 30, 16)}
ORDEM = ["Index", "Middle", "Ring", "Pinky"]
RAIO = PE.RAIO_PAU
S_DIR, S_ESQ = 250., 640.
LIVRE = dict(lat=(-60, 180), frente=(-60, 180), obliqua=30, punho=60)


def uni(*v):
    return unit(np.array([v], float))[0]


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {k: PO.palma(c, k, RAIO) for k in ("Left", "Right")}
        c.pele_palma = {k: PO.palma(c, k, -.004) for k in ("Left", "Right")}
        c.pau0 = PE.matriz_pau(c)
    return PO.Pose(c)


def pega(mt, s):
    """Ponto do eixo do pau a `s` mm da ponta lisa, no mundo (m)."""
    return (np.asarray(mt) @ np.array([0, 0, (s - S_DIR) / 1000, 1.]))[:3]


def pau(ps, mt, esq=True, d_kw=None, e_kw=None, sinal=(1, 1), dir_=True):
    """`mt`: o pau no mundo (`PR.matriz(palma direita em mm, direção)`). Devolve torções, cotovelos e o que falta aos braços."""
    mt = np.array(mt)
    e = mt[:3, 2]
    r = {}
    if dir_:
        r["Right"] = _braco(ps, "Right", pega(mt, S_DIR), e, sinal[0], d_kw)
    if esq:
        r["Left"] = _braco(ps, "Left", pega(mt, S_ESQ), e, sinal[1], e_kw)
    ps.matriz("sec_arma", mt @ np.linalg.inv(ps.c.pau0) @ ps.rest["sec_arma"])
    for lado, s, tem in (("Right", S_DIR, dir_), ("Left", S_ESQ, esq)):
        if tem:
            r[lado + "_dedos"] = _fecha(ps, lado, pega(mt, s), e)
    r["ponta_lisa"], r["encaixe"] = (np.round(pega(mt, s) * 1000).tolist() for s in (0, 1300))
    return r


def _fecha(ps, lado, p, e):
    f = PO.fechar(ps, lado, p - e * .1, p + e * .1, RAIO, minimo=MINIMO)
    ok = [k for k in ORDEM if f[k][1] < 88]
    for k in ORDEM:                                          # o dedo que passou do pau sem lhe tocar fecha como o vizinho
        if f[k][1] >= 88 and ok:
            v = min(ok, key=lambda j: abs(ORDEM.index(j) - ORDEM.index(k)))
            for q, x in zip("123", f[v][:3]):
                ps.local(f"{lado}Hand{k}{q}", 0, 0, -PO.LADOS[lado] * (x + 3))
            f[k] = [*f[v][:3], "como " + v]
    return f


def _braco(ps, lado, alvo, e, sinal, kw):
    """`sinal`: +1 = polegar para o encaixe, -1 = para a ponta lisa, 0 = o que menos torce."""
    kw = {"lat": (-60, 90), "frente": (-60, 110), "obliqua": 25, **(kw or {})}
    k = min((PO.braco(ps, lado, alvo, e * k, ps.c.palma[lado], **kw)["custo"], k) for k in ((sinal,) if sinal else (1, -1)))[1]
    return {**PO.braco(ps, lado, alvo, e * k, ps.c.palma[lado], **kw), "polegar": k}


def segura(ps):
    """O pau fica como nasceu na mão direita; só fecha os dedos."""
    mt = ps.delta("RightHand") @ ps.c.pau0
    return {"Right_dedos": _fecha(ps, "Right", mt[:3, 3], mt[:3, 2])}


def palma_em(ps, lado, alvo, dedos_, polegar, cotovelo, prona=.55):
    """Palma em `alvo`; `dedos_` e `polegar`: direções do mundo; `cotovelo`: para onde ele aponta."""
    c, s = ps.c, PO.LADOS[lado]
    R0 = PO.base3((s, 0, 0), (0, -1, 0))
    Dh = PO.base3(np.asarray(dedos_, float), np.asarray(polegar, float)) @ R0.T
    ob, fb, hb = (ps.rest[PO.P + lado + n] for n in ("Arm", "ForeArm", "Hand"))
    L1, L2 = np.linalg.norm(fb[:3, 3] - ob[:3, 3]), np.linalg.norm(hb[:3, 3] - fb[:3, 3])
    S = ps.cabeca(lado + "Arm")
    d = np.asarray(alvo, float) - Dh @ (c.pele_palma[lado] - hb[:3, 3]) - S
    L = np.linalg.norm(d)
    falta = max(0., L - (L1 + L2) * .9985)
    L, u = min(L, (L1 + L2) * .9985), unit(d[None])[0]
    a = (L1 * L1 - L2 * L2 + L * L) / (2 * L)
    e = np.asarray(cotovelo, float)
    E = S + u * a + unit((e - u * (e @ u))[None])[0] * np.sqrt(max(L1 * L1 - a * a, 0))
    U, G = (E - S) / L1, (S + u * L - E) / L2
    fl = G - U * (G @ U)
    ang = np.arccos(np.clip(U @ G, -1, 1))
    f0 = unit(fl[None])[0]
    Da, Df = PO.base3(U, f0) @ R0.T, PO.base3(G, f0 * np.cos(ang) - U * np.sin(ang)) @ R0.T
    x0 = np.array([s, 0, 0.])

    def torce(D):
        q = D.T @ Dh
        f_, p_ = q @ x0, q @ np.array([0, -1., 0])
        v, k = np.cross(f_, x0), float(f_ @ x0)
        t = p_ * k + np.cross(v, p_) + v * (v @ p_) / max(1 + k, 1e-6)
        return np.degrees(np.arctan2(-t[2], -t[1])) * s
    T0 = torce(Df)
    gs = min((k * T0 for k in (1, -1)), key=lambda g: abs(torce(PO.rot(G, g * prona) @ Df)))
    ps.orientar(lado + "Arm", Da), ps.orientar(lado + "ForeArm", PO.rot(G, gs * prona) @ Df), ps.orientar(lado + "Hand", Dh)
    q = ps.delta(lado + "ForeArm")[:3, :3].T @ Dh
    return dict(torcao=round(float(torce(PO.rot(G, gs * prona) @ Df)), 1), dobra=round(float(np.degrees(np.arccos(np.clip((q @ x0) @ x0, -1, 1)))), 1), cotovelo=round(float(np.degrees(ang)), 1), falta_mm=round(falta * 1000, 1), cotovelo_em=[round(float(x) * 1000) for x in E])


PUNHO = {"Index": (54, 72, 40), "Middle": (58, 76, 42), "Ring": (62, 78, 42), "Pinky": (64, 78, 42)}      # a segurar a correia
CHAPA = {"Index": (5, 8, 4), "Middle": (5, 8, 4), "Ring": (6, 9, 5), "Pinky": (8, 10, 6)}      # aberta, de chapa no chão
SOLTA = {"Index": (14, 20, 10), "Middle": (18, 24, 12), "Ring": (22, 28, 14), "Pinky": (26, 30, 16)}


def dedos(ps, lado, d, polegar=(0, 0)):
    s = PO.LADOS[lado]
    for n, g in d.items():
        for k, x in zip("123", g):
            ps.local(f"{lado}Hand{n}{k}", 0, 0, -s * x)
    ps.local(lado + "HandThumb1", polegar[0], 0, s * polegar[1])


def _pes(ps, esq, dir_, fora=(10, 10), calc=(0, 0)):
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    r = {}
    for lado, (x, y, dz), f, k in (("Left", esq, fora[0], calc[0]), ("Right", dir_, fora[1], calc[1])):
        s, g = PO.LADOS[lado], np.radians(f)
        r["Pe_" + lado] = PO.perna(ps, lado, (x, y, z + dz), f, (s * np.sin(g), -np.cos(g), 0), pe_x=k)
    return r


def _tronco(ps, frente=0., direita=0., cabeca=0.):
    for o, k in (("Spine", .35), ("Spine1", .35), ("Spine2", .30)):
        ps.girar(o, Z, -direita * k), ps.girar(o, X, frente * k)
    ps.girar("Neck", X, -frente * .35 + cabeca * .35), ps.girar("Head", X, -frente * .55 + cabeca * .65)
    ps.girar("Neck", Z, direita * .4), ps.girar("Head", Z, direita * .5)


def fim(c, ps, r, chao=None):
    """Depois do corpo e dos braços, o pano. `chao`: {osso da saia: graus em X}, à mão, quando ele está no chão."""
    for o, g in (chao or {}).items():
        ps.girar("sec_saia_" + o, X, g)
    p = getattr(c, "pecas", None)
    if not chao and p and "tunica_saia" in p and "_pernas" in p:
        r["barra"] = PO.soltar_saia(ps, [p["tunica_saia"]], [p["_pernas"]], EIXOS, folga=.006, voltas=40, alav=.06, teto=TETO, centro=(0, PE.CY))
    return ps, r


KD = dict(lat=(10, 70), frente=(-20, 45), obliqua=25)
KE = dict(lat=(10, 80), frente=(-20, 60), obliqua=30)
PARADA = ((-230, -260, 900), (.70, -.05, .712))


def corpo_parado(c, frente=8.):
    """Peso na perna de trás, pé esquerdo 160 à frente, tronco à frente."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .030, -.012]))
    r = _pes(ps, (.130, -.085, 0), (-.130, .075, 0), (8, 16))
    _tronco(ps, frente, 0, -2)
    return ps, r


def parada(c):
    ps, r = corpo_parado(c)
    r.update(pau(ps, PR.matriz(*PARADA), d_kw=KD, e_kw=KE))
    return fim(c, ps, r)


def _na_correia(ps, r, alvo=(.112, -.150, 1.180)):
    """A esquerda agarra a correia no peito: o punho fecha à volta dela, os nós dos dedos para a frente."""
    S = ps.delta("Spine2")
    a = (S @ np.r_[np.array(alvo) + [0, -.022, 0], 1])[:3]
    r["Left"] = palma_em(ps, "Left", a, S[:3, :3] @ uni(-.93, .10, .28), S[:3, :3] @ uni(.28, -.12, .95), (.75, .35, -.7))
    dedos(ps, "Left", PUNHO, (10, -26))


def correia(c):
    """`idle-loop`, quadro 44: a esquerda larga o pau e puxa a correia do cesto; o pau desce 40 na direita."""
    ps, r = corpo_parado(c)
    r.update(pau(ps, PR.matriz((-230, -260, 860), PARADA[1]), esq=False, d_kw=KD))
    _na_correia(ps, r)
    return fim(c, ps, r)


def passo(c):
    """`walk-loop`: contato do passo de 520, tronco 10 graus à frente, pau a duas mãos; o cesto tomba 3."""
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.022]))
    r = _pes(ps, (.100, -.265, .012), (-.100, .255, .092), (6, 8), (-12, 28))
    _tronco(ps, 10, 0)
    ps.girar("sec_cesto", Y, 3)
    r.update(pau(ps, PR.matriz((-230, -285, 885), PARADA[1]), d_kw=KD, e_kw=KE))
    return fim(c, ps, r)


def corrida(c):
    """`run-loop`: passo de 720, curto e pesado; o pau na direita a 60 graus, encaixe para cima; a esquerda na correia."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.010, -.030]))
    r = _pes(ps, (.100, -.330, .036), (-.100, .355, .160), (6, 8), (-14, 48))
    _tronco(ps, 14, 0)
    r.update(pau(ps, PR.matriz((-300, -250, 930), (-.10, -.49, .866)), esq=False, d_kw=dict(lat=(5, 80), frente=(-40, 50), obliqua=35)))
    _na_correia(ps, r)
    return fim(c, ps, r)


def arma(c):
    """`attack`, quadro 12: o pau a prumo à frente, os dois passos dados; encolhe o pescoço."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.010, -.020]))
    r = _pes(ps, (.130, -.150, 0), (-.130, .090, 0), (8, 14))
    _tronco(ps, 0, 12, 6)
    r.update(pau(ps, PR.matriz((-150, -330, 1330), (.04, .10, .995)), d_kw=LIVRE, e_kw=LIVRE))
    return fim(c, ps, r)


def golpe(c):
    """`attack`, quadro 18: a pancada de cima chega ao ombro do outro."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.060, -.045]))
    ps.girar("Hips", Z, -10)
    r = _pes(ps, (.130, -.230, 0), (-.140, .110, 0), (6, 18))
    _tronco(ps, 12, 24)
    r.update(pau(ps, PR.matriz((-233, -160, 1064), (.22, -.866, .45), (-.1, -.45, -.88)), d_kw=LIVRE, e_kw=LIVRE))
    return fim(c, ps, r)


def dano(c):
    """`hit`: o cesto puxa-o para trás 15 graus, o pé direito recua 140; o pau sobe à frente do peito."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .080, -.030]))
    r = _pes(ps, (.130, -.085, 0), (-.140, .215, .033), (8, 18), (0, 10))
    _tronco(ps, -15, 0, 14)
    ps.girar("sec_cesto", X, 4)
    r.update(pau(ps, PR.matriz((-215, -260, 1010), (.76, -.10, .64)), d_kw=LIVRE, e_kw=LIVRE))
    return fim(c, ps, r)


def alerta(c):
    """`alert`, quadro 13: o pau atravessado por cima da cabeça, a duas mãos."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .020, -.012]))
    r = _pes(ps, (.130, -.085, 0), (-.140, .120, 0), (8, 18))
    _tronco(ps, -3, 0, -4)
    ps.girar("LeftShoulder", Y, -16), ps.girar("RightShoulder", Y, 16)
    r.update(pau(ps, PR.matriz((-195, -180, 1720), (.995, -.05, .10)), d_kw=LIVRE, e_kw=LIVRE, sinal=(0, 0)))
    return fim(c, ps, r)


def cabeca(c, lado=1):
    """Prova da gola e da carga: cabeça a 40 graus para um lado e 25 para baixo."""
    ps, r = corpo_parado(c)
    ps.girar("Neck", Z, 16 * lado), ps.girar("Head", Z, 24 * lado)
    D = ps.delta("Head")[:3, :3]
    ps.girar("Neck", D @ X, 10), ps.girar("Head", D @ X, 15)
    r.update(pau(ps, PR.matriz(*PARADA), d_kw=KD, e_kw=KE))
    return fim(c, ps, r)


def erguidos(c):
    """Prova: os dois braços 48 graus acima da T-pose."""
    ps = base(c)
    ps.girar("LeftShoulder", Y, -14), ps.girar("RightShoulder", Y, 14)
    ps.girar("LeftArm", Y, -48), ps.girar("RightArm", Y, 48)
    ps.local("LeftForeArm", 25), ps.local("RightForeArm", 25)
    return fim(c, ps, segura(ps))


def _braco_caido(ps, lado, frente=0., fora=10., dobra=20.):
    s = PO.LADOS[lado]
    ps.girar(lado + "Arm", Y, s * (90 - fora)), ps.girar(lado + "Arm", X, -frente)
    D = ps.delta(lado + "Arm")[:3, :3]
    ps.girar(lado + "ForeArm", unit(np.cross(D @ (X * s), [0, -1., 0])[None])[0], dobra)


def ajoelhado(c):
    """`death`, a cair: de joelhos, sentado nos calcanhares, o pau ainda na direita."""
    ps = base(c)
    kz = ps.rest["mixamorig:LeftLeg"][2, 3]
    ps.mover("Hips", np.array([0, 0, -(kz - .062)]))
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", X, -10), ps.girar(lado + "Leg", X, 99), ps.girar(lado + "Foot", X, 82), ps.girar(lado + "UpLeg", Z, 12 * s)
    _tronco(ps, 6, 0, 8)
    r = pau(ps, PR.matriz((-290, -330, 520), (.45, -.45, .77)), esq=False, d_kw=LIVRE)
    _na_correia(ps, r)
    return fim(c, ps, r, chao={"FE": -8, "FD": -8, "F": -6, "T": 30})


def no_colo(ps, desce=0.):
    """Coxas dobradas a mais de 40 graus: o painel de cada lado vai com a coxa dele (giro e posição) e o do meio com a média das duas;
    `desce`: graus que o pano ainda cai sobre a coxa. Pano e couro pousam no colo sem a perna os atravessar."""
    E, D = ps.delta("LeftUpLeg"), ps.delta("RightUpLeg")
    m = (E + D) / 2
    u, _, v = np.linalg.svd(m[:3, :3])
    m[:3, :3] = u @ v
    for o, mt in (("FE", E), ("FD", D), ("F", m)):
        ps.matriz("sec_saia_" + o, mt @ ps.rest["sec_saia_" + o])
        ps.girar("sec_saia_" + o, ps.delta("Hips")[:3, 0], desce)


def sentado(c):
    """`death`, quadro 26: sentado contra o cesto, a base dele no chão; o pau caído à frente, fora das mãos."""
    ps = base(c)
    zq = ps.cabeca("Hips")[2]
    ps.mover("Hips", np.array([0, .10, -zq + .142]))
    ps.girar("Hips", X, -7)
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", X, -98 - 4 * s), ps.girar(lado + "UpLeg", Z, 9 * s), ps.girar(lado + "Leg", X, 35 + 8 * s), ps.girar(lado + "Foot", X, 4)
    _tronco(ps, -3, 0, 16)
    r = {"Right": palma_em(ps, "Right", (-.330, .020, .024), uni(-.35, -.94, 0), uni(.94, -.35, 0), (-.8, .6, .2)), "Left": palma_em(ps, "Left", (.150, -.150, .305), uni(-.25, -.95, -.10), uni(-.95, .25, 0), (.9, .45, .1))}
    dedos(ps, "Right", CHAPA, (6, -8)), dedos(ps, "Left", SOLTA, (6, -8))
    ps.matriz("sec_arma", np.array(PR.matriz((-420, -420, 26), (.80, -.60, 0), (0, 0, 1))) @ np.linalg.inv(ps.c.pau0) @ ps.rest["sec_arma"])
    no_colo(ps, 16)
    return fim(c, ps, r, chao={"T": 78})


def deitado(c):
    """`death`, repouso: sobre o lado direito, pernas dobradas, o cesto deitado atrás, a cabeça no braço."""
    ps = base(c)
    zq = ps.cabeca("Hips")
    for lado, a, k, q in (("Left", -58, 78, 20), ("Right", -34, 62, -2)):
        ps.girar(lado + "UpLeg", X, a), ps.girar(lado + "Leg", X, k), ps.girar(lado + "Foot", X, 24), ps.girar(lado + "UpLeg", Y, q)
    _tronco(ps, 8, 0, 6)
    ps.girar("Spine", Y, 4), ps.girar("Spine1", Y, 4)
    ps.girar("Neck", Y, -18), ps.girar("Head", Y, -20)
    ps.girar("RightShoulder", Z, 28), ps.girar("LeftShoulder", Z, -30)
    ps.girar("RightArm", Z, 66), ps.local("RightForeArm", 26)
    dedos(ps, "Right", SOLTA, (6, -8)), dedos(ps, "Left", CHAPA, (6, -8))
    ps.girar("Hips", Y, -90)
    ps.mover("Hips", np.array([0, 0, -zq[2] + .212]))
    O = ps.cabeca("LeftArm")
    r = {"Left": palma_em(ps, "Left", (O[0] + .10, O[1] - .33, .024), uni(-.5, -.85, 0), uni(-.85, .5, 0), (.5, -.2, .8))}
    ps.matriz("sec_arma", np.array(PR.matriz((250, -600, 26), (.96, -.28, 0), (0, 0, 1))) @ np.linalg.inv(ps.c.pau0) @ ps.rest["sec_arma"])
    no_colo(ps, 8)
    return fim(c, ps, r, chao={"T": 6})


def brucos(c):
    """Prova: de bruços, o cesto em cima dele, o pau na mão estendida."""
    ps = base(c)
    zq = ps.cabeca("Hips")[2]
    for lado, a, s in (("Left", -5, 1), ("Right", -7, -1)):
        ps.girar(lado + "UpLeg", X, a), ps.girar(lado + "Foot", X, 66), ps.girar(lado + "UpLeg", Z, 12 * s)
    ps.girar("RightShoulder", Y, 14)
    dedos(ps, "Left", CHAPA, (6, -8))
    ps.girar("Hips", X, 90)
    ps.girar("Neck", Y, 24), ps.girar("Head", Y, 36)
    ps.mover("Hips", np.array([0, 0, -zq + .150]))
    O = ps.cabeca("RightArm") * 1000
    r = pau(ps, PR.matriz((O[0] - 150, O[1] - 430, 34), (.94, -.34, 0), (0, 0, 1)), esq=False, d_kw=dict(lat=(60, 180), frente=(-180, 180), punho=60, obliqua=40), sinal=(0, 1))
    O = ps.cabeca("LeftArm")
    r["Left"] = palma_em(ps, "Left", (O[0] + .16, O[1] - .22, .024), uni(-.35, -.94, 0), uni(-.94, .35, 0), (1, .5, .1))
    return fim(c, ps, r, chao={"FE": 6, "FD": 6, "F": 8, "T": -18})


POSES = {"parada": parada, "passo": passo, "corrida": corrida, "correia": correia, "arma": arma, "golpe": golpe, "dano": dano, "alerta": alerta, "cabeca": cabeca, "cabeca_dir": lambda c: cabeca(c, -1), "erguidos": erguidos,
         "ajoelhado": ajoelhado, "sentado": sentado, "deitado": deitado, "brucos": brucos}
