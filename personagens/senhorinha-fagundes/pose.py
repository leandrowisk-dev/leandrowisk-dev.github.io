"""Poses da Senhorinha: parada do design (as duas mãos em cima da vara cravada), as das ações e as de prova.

`vara` põe a aguilhada no mundo e leva as palmas às pegas do eixo torto; `fim` abre a saia só o que as pernas pedem e pendura a
ponta de trás do lenço a prumo, por fora dela."""
import numpy as np

import pecas as PE
import props as PR
from comum import pose as PO
from comum.malha import unit

X, Y, Z = np.eye(3)
EIXOS = {"sec_saia_FE": (.42, -.907), "sec_saia_FD": (-.42, -.907), "sec_saia_F": (0, -1), "sec_saia_T": (0, 1), "sec_saia_FF": (0, -1), "sec_saia_TT": (0, 1)}
TETO = {"sec_saia_FE": 95, "sec_saia_FD": 95, "sec_saia_F": 70, "sec_saia_T": 60, "sec_saia_FF": 40, "sec_saia_TT": 50}
MINIMO = {"Index": (12, 24, 14), "Middle": (20, 32, 16), "Ring": (20, 32, 16), "Pinky": (20, 32, 16), "Thumb": (20, 30, 16)}
ORDEM = ["Index", "Middle", "Ring", "Pinky"]
RAIO = .0220                                 # a vara vista pelos dedos


def uni(*v):
    return unit(np.array([v], float))[0]


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {k: PO.palma(c, k, PE.RAIO_VARA) for k in ("Left", "Right")}
        c.pele_palma = {k: PO.palma(c, k, -.004) for k in ("Left", "Right")}
        c.vara0 = PE.matriz_vara(c)
    return PO.Pose(c)


def _poe(ps, o, A, A0):
    ps.matriz(o, np.asarray(A) @ np.linalg.inv(A0) @ ps.rest[o])


def pega(mt, s):
    return (mt @ np.r_[np.array(PR.pega(s)), 1])[:3]


def vara(ps, mt, s_dir=1100., s_esq=None, d_kw=None, e_kw=None, sinal=(1, 1)):
    """`mt`: a aguilhada no mundo (`PR.matriz`); `s_dir`, `s_esq`: onde cada palma pega. Devolve torções e o que falta aos braços."""
    mt = np.array(mt)
    e = lambda s: unit((pega(mt, s + 40) - pega(mt, s - 40))[None])[0]  # noqa: E731
    r = {"Right": _braco(ps, "Right", pega(mt, s_dir), e(s_dir), sinal[0], d_kw)}
    if s_esq:
        r["Left"] = _braco(ps, "Left", pega(mt, s_esq), e(s_esq), sinal[1], e_kw)
    _poe(ps, "sec_arma", mt, ps.c.vara0)
    for lado, s in (("Right", s_dir), ("Left", s_esq)):
        if s:
            f = r[lado + "_dedos"] = PO.fechar(ps, lado, pega(mt, s) - e(s) * .1, pega(mt, s) + e(s) * .1, RAIO, minimo=MINIMO)
            ok = [k for k in ("Middle", "Ring", "Index", "Pinky") if f[k][1] < 88]
            for k in ("Index", "Middle", "Ring", "Pinky"):   # o dedo que passou da vara sem lhe tocar fecha como o vizinho
                if f[k][1] >= 88 and ok:
                    v = min(ok, key=lambda j: abs(ORDEM.index(j) - ORDEM.index(k)))
                    for q, x in zip("123", f[v][:3]):
                        ps.local(f"{lado}Hand{k}{q}", 0, 0, -PO.LADOS[lado] * (x + 3))
                    f[k] = [*f[v][:3], "como " + v]
    r["pazinha"], r["ponteira"] = (np.round(pega(mt, s) * 1000).tolist() for s in (0, 1850))
    return r


def _braco(ps, lado, alvo, e, sinal, kw):
    """`sinal`: +1 = polegar para a ponteira, -1 = para a pazinha, 0 = o que menos torce."""
    kw = {"lat": (-60, 90), "frente": (-60, 110), "obliqua": 25, **(kw or {})}
    ops = [(PO.braco(ps, lado, alvo, e * k, ps.c.palma[lado], **kw)["custo"], k) for k in ((sinal,) if sinal else (1, -1))]
    k = min(ops)[1]
    return {**PO.braco(ps, lado, alvo, e * k, ps.c.palma[lado], **kw), "polegar": k}


def segura(ps):
    """A vara fica como nasceu na mão direita; só fecha os dedos."""
    mt = ps.delta("RightHand") @ ps.c.vara0
    p, e = mt[:3, 3], mt[:3, 2]
    return {"Right_dedos": PO.fechar(ps, "Right", p - e * .1, p + e * .1, RAIO, minimo=MINIMO)}


def palma_em(ps, lado, alvo, dedos, polegar, cotovelo, prona=.55, ombro=0.):
    """Palma em `alvo`; `dedos` e `polegar`: direções do mundo; `cotovelo`: para onde ele aponta."""
    c, s = ps.c, PO.LADOS[lado]
    R0 = PO.base3((s, 0, 0), (0, -1, 0))
    Dh = PO.base3(np.asarray(dedos, float), np.asarray(polegar, float)) @ R0.T
    ob, fb, hb = (ps.rest[PO.P + lado + n] for n in ("Arm", "ForeArm", "Hand"))
    L1, L2 = np.linalg.norm(fb[:3, 3] - ob[:3, 3]), np.linalg.norm(hb[:3, 3] - fb[:3, 3])
    S = ps.cabeca(lado + "Arm")
    W = np.asarray(alvo, float) - Dh @ (c.pele_palma[lado] - hb[:3, 3])
    d = W - S
    L = np.linalg.norm(d)
    falta = max(0., L - (L1 + L2) * .9985)
    L = min(L, (L1 + L2) * .9985)
    u = unit(d[None])[0]
    a = (L1 * L1 - L2 * L2 + L * L) / (2 * L)
    h = np.sqrt(max(L1 * L1 - a * a, 0))
    e = np.asarray(cotovelo, float)
    e = unit((e - u * (e @ u))[None])[0]
    E = S + u * a + e * h
    U, G = (E - S) / L1, (S + u * L - E) / L2
    fl = G - U * (G @ U)
    if np.linalg.norm(fl) < .05:
        fl = -e - U * (-e @ U)
    ang = np.arccos(np.clip(U @ G, -1, 1))
    f0 = unit(fl[None])[0]
    Da = PO.base3(U, f0) @ R0.T
    Df = PO.base3(G, f0 * np.cos(ang) - U * np.sin(ang)) @ R0.T
    x0 = np.array([s, 0, 0.])

    def torce(D):
        q = D.T @ Dh
        f_, p_ = q @ x0, q @ np.array([0, -1., 0])
        v, k = np.cross(f_, x0), float(f_ @ x0)
        t = p_ * k + np.cross(v, p_) + v * (v @ p_) / max(1 + k, 1e-6)
        return np.degrees(np.arctan2(-t[2], -t[1])) * s
    T0 = torce(Df)
    gs = min((k * T0 for k in (1, -1)), key=lambda g: abs(torce(PO.rot(G, g * prona) @ Df)))
    if ombro:
        Da = PO.rot(U, gs * ombro) @ Da
    ps.orientar(lado + "Arm", Da), ps.orientar(lado + "ForeArm", PO.rot(G, gs * prona) @ Df), ps.orientar(lado + "Hand", Dh)
    q = ps.delta(lado + "ForeArm")[:3, :3].T @ Dh
    return dict(torcao=round(float(torce(PO.rot(G, gs * prona) @ Df)), 1), dobra=round(float(np.degrees(np.arccos(np.clip((q @ x0) @ x0, -1, 1)))), 1), cotovelo=round(float(np.degrees(ang)), 1), falta_mm=round(falta * 1000, 1), cotovelo_em=[round(float(x) * 1000) for x in E])


CHAPA = {"Index": (6, 10, 5), "Middle": (7, 11, 6), "Ring": (9, 13, 7), "Pinky": (12, 15, 8)}      # mão aberta, de chapa na bolsa
PUNHO = {"Index": (52, 66, 34), "Middle": (56, 70, 36), "Ring": (60, 72, 38), "Pinky": (62, 72, 38)}      # a segurar a ponta do lenço
SOLTA = {"Index": (14, 20, 10), "Middle": (18, 24, 12), "Ring": (22, 28, 14), "Pinky": (26, 30, 16)}      # caída


def dedos(ps, lado, d, polegar=(0, 0)):
    s = PO.LADOS[lado]
    for n, g in d.items():
        for k, x in zip("123", g):
            ps.local(f"{lado}Hand{n}{k}", 0, 0, -s * x)
    ps.local(lado + "HandThumb1", polegar[0], 0, s * polegar[1])


def prumo(ps, o, quanto=1.):
    d = ps.delta(o)[:3, :3] @ np.array([0, 0, -1.])
    e = np.cross(d, [0, 0, -1.])
    n = np.linalg.norm(e)
    if n > 1e-6:
        ps.girar(o, e / n, quanto * np.degrees(np.arctan2(n, -d[2])))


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


def fim(c, ps, r, solta=True, chao=None):
    """Depois do corpo e dos braços: saia e ponta do lenço. `chao`: {osso da saia: graus em X}, à mão, quando ela está no chão."""
    for o, g in (chao or {}).items():
        ps.girar("sec_saia_" + o, X, g)
    p = getattr(c, "pecas", None)
    if solta and not chao and p and "vestido_saia" in p and "_pernas" in p:
        r["barra"] = PO.soltar_saia(ps, [p["vestido_saia"]], [p[k] for k in ("_pernas", "sapato_E", "sapato_D") if k in p], EIXOS, folga=.006, voltas=40, alav=.06, teto=TETO, centro=(0, PE.CY))
    r["lenco"] = ponta(ps, p)
    return ps, r


def ponta(ps, p, teto=50, folga=.006):
    """A ponta das costas pende a prumo do osso dela e pousa na saia: sai para trás só o que a saia empurra."""
    o = "sec_lenco_T"
    prumo(ps, o)
    if not (p and "lenco" in p and "vestido_saia" in p):
        return None
    from mathutils import Vector
    from comum.malha import Malha
    m = p["lenco"]
    V0 = np.where(m.W[:, ps.c.i(o)] > .5)[0]
    b = Malha(ps.malha(p["vestido_saia"]), p["vestido_saia"].F, sup="?").bvh()
    R_ = ps.delta(o)[:3, :3]
    fora, lado = R_ @ Y, R_ @ X
    g = 0.

    def falta():
        V = ps.malha(m)[V0]
        c_ = ps.cabeca(o)
        d = [(.30 + folga - h[3]) / max(.06, np.linalg.norm(v - c_)) for v, h in ((v, b.ray_cast(Vector(v + fora * .30), Vector(-fora), .30 + folga)) for v in V) if h[0] is not None]
        return max(d) if d else 0.
    for _ in range(24):
        f = falta()
        if f < .004 or g >= teto:
            break
        d = min(np.degrees(f) * .7 + .3, teto - g)
        ps.girar(o, lado, d)
        g += d
    return round(float(g), 1)


PARADA = ((20, -380, 0), (-110, -256, 1841))


def corpo_parado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.006]))
    r = _pes(ps, (.150, -.010, 0), (-.150, -.010, 0), (12, 12))
    return ps, r


KD = dict(lat=(14, 60), frente=(-10, 40), obliqua=25)
KE = dict(lat=(14, 60), frente=(-10, 22), obliqua=30)


def parada(c):
    ps, r = corpo_parado(c)
    r.update(vara(ps, PR.matriz_na_pose(*PARADA), 1085., 1212., KD, KE))
    return fim(c, ps, r)


def _erguida(dx, dy, dz, inclina=0.):
    """A vara da parada levada (mm) e inclinada (graus, ponteira para a frente)."""
    a, b = (np.array(x, float) for x in PARADA)
    d = PO.rot(X, inclina) @ (b - a)
    a = a + [dx, dy, dz]
    return PR.matriz(tuple(a), 0., tuple(a + d), 1850.)


def _braco_esq(ps, frente=0., lado=9., dobra=22.):
    """Braço esquerdo caído, a balançar: graus para a frente."""
    ps.girar("LeftArm", Y, 90 - lado)
    ps.girar("LeftArm", X, -frente)
    D = ps.delta("LeftArm")[:3, :3]
    ps.girar("LeftForeArm", unit(np.cross(D @ X, [0, -1., 0])[None])[0], dobra)
    dedos(ps, "Left", SOLTA, (6, -8))
    return {"mao_E": np.round(ps.cabeca("LeftHand") * 1000).tolist()}


def passo(c):
    """`walk-loop`: contato do passo de 480; a vara a prumo na direita, a pazinha a 70 do chão."""
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.014]))
    r = _pes(ps, (.110, -.235, .012), (-.110, .245, .092), (6, 6), (-12, 28))
    r.update(vara(ps, _erguida(-190, 40, 70), d_kw=KD))
    r.update(_braco_esq(ps, -18))
    return fim(c, ps, r)


def corrida(c):
    """`run-loop`: passo de 700, tronco 6 graus à frente; a vara inclinada 20, sem tocar no chão; a esquerda na ponta do lenço, no cinto."""
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.020]))
    r = _pes(ps, (.105, -.320, .036), (-.105, .345, .160), (5, 5), (-14, 48))
    _tronco(ps, 6, 0)
    d = uni(.13, -.34, .93)
    p = np.array([-.375, -.215, 1.060])
    r.update(vara(ps, PR.matriz(tuple(1000 * p), 1100., tuple(1000 * (p + d * .5)), 1600.), d_kw=KD))
    r["Left"] = palma_em(ps, "Left", (.125, -.250, 1.075), uni(-.85, -.20, -.10), uni(.10, -.35, .93), (1, .35, -.5))
    dedos(ps, "Left", PUNHO, (10, -24))
    return fim(c, ps, r)


def _golpe(ps, ponteira, pe_vara, r, d_kw=None, e_kw=None):
    KG = dict(lat=(-60, 95), frente=(-30, 120), obliqua=30)
    r.update(vara(ps, PR.matriz(tuple(pe_vara), 0., tuple(ponteira), 1850., (0, 0, 1)), 750., 1250., {**KG, "frente": (-90, 60), **(d_kw or {})}, {**KG, "obliqua": 12, **(e_kw or {})}, sinal=(1, 0)))


def recolhe(c):
    """`attack`, quadro 12: a vara deitada, puxada para trás; a anca direita recua, os joelhos dobram 15."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .040, -.030]))
    ps.girar("Hips", Z, -16)
    r = _pes(ps, (.150, -.010, 0), (-.150, -.010, 0), (12, 12))
    _tronco(ps, 0, 30)
    _golpe(ps, (-100, -640, 1290), (-640, 1175, 1080), r)    # o pé da vara bem para fora: mais para dentro, a haste corta o lenço
    return fim(c, ps, r)


def golpe(c):
    """`attack`, quadro 19: a estocada reta ao peito, pés no mesmo sítio."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.090, -.030]))
    ps.girar("Hips", Z, -10)
    r = _pes(ps, (.150, -.010, 0), (-.150, -.010, 0), (12, 12))
    _tronco(ps, 5, 25)
    _golpe(ps, (-60, -1000, 1330), (-500, 789, 1080), r)
    return fim(c, ps, r)


BOLSA_E = np.array([.045, -.205, 1.235])     # onde a palma esquerda pousa na bolsa


def _na_bolsa(ps, r, alvo=None):
    S = ps.delta("Spine2")
    a = (S @ np.r_[BOLSA_E if alvo is None else alvo, 1])[:3]
    r["Left"] = palma_em(ps, "Left", a, S[:3, :3] @ uni(-.94, .0, .34), S[:3, :3] @ uni(.34, .0, .94), (1, .10, -.75))
    dedos(ps, "Left", CHAPA, (0, -4))


def encolhe(c):
    """`hit`: o peito recua 40; a esquerda vai à bolsa; a vara cravada."""
    ps, r = corpo_parado(c)
    _tronco(ps, -5, 0, 10)
    r.update(vara(ps, PR.matriz_na_pose(*PARADA), d_kw=KD))
    _na_bolsa(ps, r)
    return fim(c, ps, r)


def alerta(c):
    """`alert`, quadro 13: a direita ergue a vara por cima do ombro, a ponteira a descer para a cara do outro; a esquerda na bolsa."""
    ps, r = corpo_parado(c)
    ps.girar("RightShoulder", Y, 20)
    r.update(vara(ps, PR.matriz((-135, -1133, 1367), 1850., (-320, 587, 2015), 0., (0, 0, 1)), 900., d_kw=dict(lat=(60, 180), frente=(-60, 180), punho=60, obliqua=30), sinal=(0, 1)))
    _na_bolsa(ps, r)
    return fim(c, ps, r)


BOCA = np.array([.002, -.180, PE.Z_BOCA - .012])


def assobio(c):
    """`call_group`, quadro 9: dois dedos na boca, a vara cravada na direita."""
    ps, r = corpo_parado(c)
    ps.girar("Neck", X, -2), ps.girar("Head", X, -4)
    r.update(vara(ps, PR.matriz_na_pose(*PARADA), d_kw=KD))
    alvo, boca = np.array([.070, -.215, 1.450]), (ps.delta("Head") @ np.r_[BOCA, 1])[:3]
    for _ in range(5):                                       # a ponta do indicador e a do médio entre os lábios
        r["Left"] = palma_em(ps, "Left", alvo, uni(-.62, .22, .75), uni(-.55, .40, -.58), (.9, -.10, -.6), prona=.6)
        dedos(ps, "Left", {"Index": (12, 18, 8), "Middle": (14, 20, 8), "Ring": (78, 95, 55), "Pinky": (80, 96, 56)}, (16, -30))
        t = np.mean([ps.cabeca(f"LeftHand{k}3") + .022 * unit((ps.cabeca(f"LeftHand{k}3") - ps.cabeca(f"LeftHand{k}2"))[None])[0] for k in ("Index", "Middle")], 0)
        alvo = alvo + boca - t
    r["boca"] = [np.round(ps.cabeca("LeftHand" + k + "3") * 1000).tolist() for k in ("Index", "Middle")]
    return fim(c, ps, r)


def chama(c):
    """`call_group`, quadro 24: a vara na horizontal, a apontar; a esquerda caída."""
    ps, r = corpo_parado(c)
    _tronco(ps, 1, -4)
    r.update(vara(ps, PR.matriz((-245, -330, 1390), 900., (-150, -1280, 1375), 1850., (0, 0, 1)), 900., d_kw=dict(lat=(-30, 80), frente=(0, 110), obliqua=5), sinal=(0, 1)))
    r.update(_braco_esq(ps, 0))
    return fim(c, ps, r)


def cabeca(c, lado=1):
    """Prova da gola: cabeça a 40 graus para um lado e 25 para baixo."""
    ps, r = corpo_parado(c)
    ps.girar("Neck", Z, 16 * lado), ps.girar("Head", Z, 24 * lado)
    D = ps.delta("Head")[:3, :3]
    ps.girar("Neck", D @ X, 10), ps.girar("Head", D @ X, 15)
    r.update(vara(ps, PR.matriz_na_pose(*PARADA), 1085., 1212., KD, KE))
    return fim(c, ps, r)


def erguidos(c):
    """Prova: os dois braços 48 graus acima da T-pose."""
    ps = base(c)
    ps.girar("LeftShoulder", Y, -14), ps.girar("RightShoulder", Y, 14)
    ps.girar("LeftArm", Y, -48), ps.girar("RightArm", Y, 48)
    ps.local("LeftForeArm", 25), ps.local("RightForeArm", 25)
    r = segura(ps)
    return fim(c, ps, r)


AJ = [14, 46, 8]                             # joelhos: calcanhares para dentro, painéis de trás T e TT


def ajoelhado(c):
    """`death`, quadro 30: de joelhos e direita, pendurada na vara com a direita em s 1250; a esquerda na bolsa."""
    ps = base(c)
    kz = ps.rest["mixamorig:LeftLeg"][2, 3]
    ps.mover("Hips", np.array([0, 0, -(kz - .062)]))
    ps.girar("Spine", X, 3)
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", X, -10), ps.girar(lado + "Leg", X, 99), ps.girar(lado + "Foot", X, 82), ps.girar(lado + "UpLeg", Z, AJ[0] * s)
    r = vara(ps, PR.matriz((-70, -430, 0), 0., (-150, -330, 1846), 1850.), 1250., d_kw=dict(lat=(10, 120), frente=(-10, 150), punho=60))
    _na_bolsa(ps, r)
    return fim(c, ps, r, chao={"FE": -6, "FD": -6, "F": -5, "FF": 0, "T": AJ[1], "TT": AJ[2]})


def sentado(c):
    """Prova: sentada no chão, pernas quase estendidas, a vara em pé ao lado."""
    ps = base(c)
    zq = ps.cabeca("Hips")[2]
    ps.mover("Hips", np.array([0, .10, -zq + .135]))
    ps.girar("Spine", X, 8), ps.girar("Spine1", X, 4)
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", X, -91), ps.girar(lado + "UpLeg", Y, 1 * s), ps.girar(lado + "Leg", X, 4), ps.girar(lado + "Foot", X, 30)
    r = vara(ps, PR.matriz((-480, -150, 0), 0., (-520, -120, 1849), 1850.), 750., d_kw=dict(lat=(10, 90), frente=(-20, 90)))
    _na_bolsa(ps, r)
    return fim(c, ps, r, chao={"FE": -97, "FD": -97, "F": -93, "FF": -3, "T": 62, "TT": 27})


def deitado(c):
    """`death`, repouso: de bruços, o braço direito esticado à frente com a vara, a esquerda debaixo do peito. O pano assenta na animação."""
    ps = base(c)
    zq = ps.cabeca("Hips")[2]
    r = {}
    for lado, a, s in (("Left", -5, 1), ("Right", -7, -1)):
        ps.girar(lado + "UpLeg", X, a), ps.girar(lado + "Foot", X, 66), ps.girar(lado + "UpLeg", Z, 14 * s)
    for o, g in (("FE", 8), ("FD", 8), ("F", 10), ("FF", 4), ("T", -14), ("TT", -12)):
        ps.girar("sec_saia_" + o, X, g)
    ps.girar("RightShoulder", Y, 16)
    _na_bolsa(ps, r, BOLSA_E + [.02, .010, 0])
    ps.girar("Hips", X, 90)
    ps.girar("Neck", Z, 0), ps.girar("Neck", Y, 24), ps.girar("Head", Y, 34)
    ps.mover("Hips", np.array([0, 0, -zq + .123]))
    O = ps.cabeca("RightArm")
    r["Right"] = vara(ps, PR.matriz((-500, O[1] * 1000 + 780, 30), 0., (-360, O[1] * 1000 - 1060, 30), 1850., (0, 0, 1)), 1250., d_kw=dict(lat=(60, 180), frente=(-180, 180), punho=60, obliqua=30), sinal=(0, 1))
    return ps, r


POSES = {"parada": parada, "passo": passo, "corrida": corrida, "recolhe": recolhe, "golpe": golpe, "encolhe": encolhe, "alerta": alerta, "assobio": assobio, "chama": chama, "cabeca": cabeca,
         "cabeca_dir": lambda c: cabeca(c, -1), "erguidos": erguidos, "ajoelhado": ajoelhado, "sentado": sentado, "deitado": deitado}
