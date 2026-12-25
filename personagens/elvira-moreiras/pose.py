"""Poses da Elvira: parada do design (o cabo em diagonal, do ombro esquerdo ao molho no chão, à direita), as das ações e as de prova.

`vassoura` põe a arma no mundo (`PR.matriz`) e leva cada palma a um ponto do cabo, em mm a partir da ponta; `fim` abre a saia só o que as
pernas pedem (o avental tem os pesos dela)."""
import numpy as np

import pecas as PE
import props as PR
from comum import pose as PO
from comum.malha import unit

X, Y, Z = np.eye(3)
EIXOS = {"sec_saia_FE": (.55, -.835), "sec_saia_FD": (-.55, -.835), "sec_saia_F": (0, -1), "sec_saia_T": (0, 1), "sec_saia_FF": (0, -1), "sec_saia_TT": (0, 1)}
TETO = {"sec_saia_FE": 95, "sec_saia_FD": 95, "sec_saia_F": 70, "sec_saia_T": 60, "sec_saia_FF": 40, "sec_saia_TT": 50}
MINIMO = {"Index": (22, 36, 20), "Middle": (26, 40, 22), "Ring": (28, 42, 22), "Pinky": (30, 42, 22), "Thumb": (26, 40, 26)}
ORDEM = ["Index", "Middle", "Ring", "Pinky"]
RAIO = PE.RAIO_CABO
LIVRE = dict(lat=(-40, 95), frente=(-60, 100), obliqua=30, punho=60)


def uni(*v):
    return unit(np.array([v], float))[0]


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {k: PO.palma(c, k, RAIO) for k in ("Left", "Right")}
        c.pele_palma = {k: PO.palma(c, k, -.004) for k in ("Left", "Right")}
        c.arma0 = PE.matriz_vassoura(c)
    return PO.Pose(c)


def pega(mt, s):
    """Ponto do eixo do cabo a `s` mm da ponta, no mundo (m)."""
    return (np.asarray(mt) @ np.array([0, PR.eixo(s) / 1000, (s - 470) / 1000, 1.]))[:3]


def mundo(ps, o, mt, nasce):
    ps.matriz(o, np.array(mt) @ np.linalg.inv(nasce) @ ps.rest[o])


def vassoura(ps, mt, s_dir=470., s_esq=None, d_kw=None, e_kw=None, sinal=(0, 0)):
    """`mt`: a vassoura no mundo; `s_dir`, `s_esq`: onde cada palma pega (None: não pega). `sinal`: +1 = polegar para o molho, -1 = para a
    ponta, 0 = o que menos torce. Devolve torções e o que falta aos braços."""
    mt = np.array(mt)
    e = mt[:3, 2]
    r = {}
    pegas = [(k, s, g, w) for k, s, g, w in (("Right", s_dir, sinal[0], d_kw), ("Left", s_esq, sinal[1], e_kw)) if s is not None]
    for lado, s, g, w in pegas:
        r[lado] = _braco(ps, lado, pega(mt, s), e, g, w)
    mundo(ps, "sec_arma", mt, ps.c.arma0)
    for lado, s, _, _ in pegas:
        r[lado + "_dedos"] = _fecha(ps, lado, pega(mt, s), e)
    r["ponta"], r["fim_do_molho"] = (np.round(pega(mt, s) * 1000).tolist() for s in (0, 1500))
    return r


def _fecha(ps, lado, p, e):
    f = PO.fechar(ps, lado, p - e * .1, p + e * .1, RAIO, minimo=MINIMO)
    ok = [k for k in ORDEM if f[k][1] < 88]
    for k in ORDEM:                                          # o dedo que passou do cabo sem lhe tocar fecha como o vizinho
        if f[k][1] >= 88 and ok:
            v = min(ok, key=lambda j: abs(ORDEM.index(j) - ORDEM.index(k)))
            for q, x in zip("123", f[v][:3]):
                ps.local(f"{lado}Hand{k}{q}", 0, 0, -PO.LADOS[lado] * (x + 3))
            f[k] = [*f[v][:3], "como " + v]
    return f


def _braco(ps, lado, alvo, e, sinal, kw):
    """`sinal`: +1 = polegar para o molho, -1 = para a ponta, 0 = o que menos torce."""
    kw = {"lat": (-60, 90), "frente": (-60, 110), "obliqua": 25, **(kw or {})}
    k = min((PO.braco(ps, lado, alvo, e * k, ps.c.palma[lado], **kw)["custo"], k) for k in ((sinal,) if sinal else (1, -1)))[1]
    return {**PO.braco(ps, lado, alvo, e * k, ps.c.palma[lado], **kw), "polegar": k}


def segura(ps):
    """A vassoura fica como nasceu na mão direita; só fecha os dedos."""
    mt = ps.delta("RightHand") @ ps.c.arma0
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


PUNHO = {"Index": (54, 72, 40), "Middle": (58, 76, 42), "Ring": (62, 78, 42), "Pinky": (64, 78, 42)}      # fechado, com o avental na mão
CHAPA = {"Index": (5, 8, 4), "Middle": (5, 8, 4), "Ring": (6, 9, 5), "Pinky": (8, 10, 6)}      # aberta, de chapa no chão
SOLTA = {"Index": (14, 20, 10), "Middle": (18, 24, 12), "Ring": (22, 28, 14), "Pinky": (26, 30, 16)}


def dedos(ps, lado, d, polegar=(0, 0)):
    s = PO.LADOS[lado]
    for n, g in d.items():
        for k, x in zip("123", g):
            ps.local(f"{lado}Hand{n}{k}", 0, 0, -s * x)
    ps.local(lado + "HandThumb1", polegar[0], 0, s * polegar[1])


def punho(ps):
    """Mão esquerda fechada, o polegar dobrado por cima do indicador."""
    dedos(ps, "Left", PUNHO)
    ps.local("LeftHandThumb1", 0, -20, 0), ps.local("LeftHandThumb2", 0, 0, 46), ps.local("LeftHandThumb3", 0, 0, 46)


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


def _braco_caido(ps, lado, frente=0., fora=10., dobra=20.):
    s = PO.LADOS[lado]
    ps.girar(lado + "Arm", Y, s * (90 - fora)), ps.girar(lado + "Arm", X, -frente)
    D = ps.delta(lado + "Arm")[:3, :3]
    ps.girar(lado + "ForeArm", unit(np.cross(D @ (X * s), [0, -1., 0])[None])[0], dobra)


def no_colo(ps, desce=0.):
    """Coxas dobradas a mais de 40 graus: o painel de cada lado vai com a coxa dele (giro e posição) e o do meio com a média das duas;
    `desce`: graus que o pano ainda cai sobre a coxa. O pano pousa no colo sem a perna os atravessar."""
    E, D = ps.delta("LeftUpLeg"), ps.delta("RightUpLeg")
    m = (E + D) / 2
    u, _, v = np.linalg.svd(m[:3, :3])
    m[:3, :3] = u @ v
    for o, mt in (("FE", E), ("FD", D), ("F", m)):
        ps.matriz("sec_saia_" + o, mt @ ps.rest["sec_saia_" + o])
        ps.girar("sec_saia_" + o, ps.delta("Hips")[:3, 0], desce)


def fim(c, ps, r, chao=None):
    """Depois do corpo e dos braços, o pano. `chao`: {osso da saia: graus em X}, à mão, quando ela está no chão."""
    for o, g in (chao or {}).items():
        ps.girar("sec_saia_" + o, X, g)
    p = getattr(c, "pecas", None)
    if not chao and p and "saia" in p and "_pernas" in p:
        r["barra"] = PO.soltar_saia(ps, [p["saia"]], [p[k] for k in ("_pernas", "sapato_E", "sapato_D") if k in p], EIXOS, folga=.006, voltas=40, alav=.06, teto=TETO, centro=(0, PE.CY))
    return ps, r


KD = dict(lat=(5, 70), frente=(-20, 50), obliqua=30)
KE = dict(lat=(5, 80), frente=(-30, 60), obliqua=30)
PARADA = ((-22, -277, 941), (-.387, -.227, -.894))


def corpo_parado(c):
    """Pés a 240, o peso um pouco atrás, pescoço a prumo, a cabeça 5 graus para a direita."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .012, -.006]))
    r = _pes(ps, (.120, -.030, 0), (-.120, -.010, 0), (10, 14))
    ps.girar("Neck", Z, -2), ps.girar("Head", Z, -3)
    return ps, r


def _na_parada(ps):
    return vassoura(ps, PR.matriz_na_pose(*PARADA), 470., 190., KD, KE, (-1, -1))


def parada(c):
    ps, r = corpo_parado(c)
    r.update(_na_parada(ps))
    return fim(c, ps, r)


def passo(c):
    """`walk-loop`: contato do passo de 480; a vassoura ao lado da perna, o molho no alto atrás do ombro."""
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.016]))
    r = _pes(ps, (.095, -.255, .012), (-.095, .225, .092), (6, 6), (-12, 28))
    r.update(vassoura(ps, PR.matriz((-330, -80, 880), (-.05, .35, .935), (1, 0, 0), 700), 700., d_kw=LIVRE, sinal=(1, 1)))
    _braco_caido(ps, "Left", -14, 14, 24), dedos(ps, "Left", SOLTA, (6, -8))
    return fim(c, ps, r)


def corrida(c):
    """`run-loop`: passo de 680, tronco 10 graus à frente; a esquerda apanha o avental junto à anca."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.010, -.024]))
    r = _pes(ps, (.095, -.330, .036), (-.095, .350, .160), (5, 5), (-14, 48))
    _tronco(ps, 10, 0)
    r.update(vassoura(ps, PR.matriz((-300, -60, 900), (-.05, .6, .8), (1, 0, 0), 700), 700., d_kw=LIVRE, sinal=(1, 1)))
    r["Left"] = palma_em(ps, "Left", (.165, -.300, .845), uni(-.62, -.10, -.78), uni(-.10, -.99, .10), (.9, .55, .1))
    punho(ps)
    return fim(c, ps, r)


def _golpe(ps, r, palma, centro, s_esq=120.):
    """A palma direita em s 560 e o centro do molho (s 1250) nos pontos dados, em mm; o leque de chapa, com a largura a prumo."""
    d = np.array(centro, float) - np.array(palma, float)
    r.update(vassoura(ps, PR.matriz(tuple(palma), tuple(d), (0, 0, 1), 560), 560., s_esq, LIVRE, LIVRE, (-1, 1)))


def arma(c):
    """`attack`, quadro 8: o molho sobe à direita, o tronco 40 graus para lá."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .010, -.020]))
    ps.girar("Hips", Z, -10)
    r = _pes(ps, (.120, -.030, 0), (-.120, -.010, 0), (8, 20))
    _tronco(ps, 0, 30)
    _golpe(ps, r, (-240, -372, 1080), (-850, -420, 1250))
    return fim(c, ps, r)


def golpe(c):
    """`attack`, quadros 14 a 15: a giesta passa pela frente, à altura da cara; pé direito 140 à frente, tronco 35 graus para a esquerda."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.050, -.020]))
    ps.girar("Hips", Z, 10)
    r = _pes(ps, (.120, -.030, 0), (-.110, -.150, 0), (16, 4))
    _tronco(ps, 2, -25)
    _golpe(ps, r, (172, -351, 1198), (0, -1000, 1360))
    return fim(c, ps, r)


def remata(c):
    """`attack`, quadro 20: o molho acaba à esquerda; a mão esquerda já largou, senão o cabo cortava a barriga."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.050, -.020]))
    ps.girar("Hips", Z, 12)
    r = _pes(ps, (.120, -.030, 0), (-.110, -.150, 0), (16, 4))
    _tronco(ps, 2, -34)
    _golpe(ps, r, (60, -390, 1130), (660, -705, 1250), None)
    _braco_caido(ps, "Left", -10, 30, 45), dedos(ps, "Left", SOLTA, (6, -8))
    return fim(c, ps, r)


def dano(c):
    """`hit`: encolhe os ombros, vira a cara para a esquerda, recua o pé direito 120; o cabo sobe à frente da cara."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .050, -.022]))
    r = _pes(ps, (.120, -.030, 0), (-.125, .110, .010), (8, 18), (0, 6))
    _tronco(ps, -7, 0, 14)
    ps.girar("LeftShoulder", Y, -12), ps.girar("RightShoulder", Y, 12)
    ps.girar("Neck", Z, 14), ps.girar("Head", Z, 22)
    r.update(vassoura(ps, PR.matriz((20, -300, 1270), (-.42, -.16, .89), (0, -1, 0), 560), 560., 190., LIVRE, LIVRE, (1, 1)))
    return fim(c, ps, r)


def alerta(c):
    """`alert`, quadro 13: o molho a prumo no alto, a esquerda aberta ao canto da boca, a rodilha 15 acima do lenço."""
    ps, r = corpo_parado(c)
    ps.girar("RightShoulder", Y, 8)
    r.update(vassoura(ps, PR.matriz((-380, -200, 1400), (-.06, -.05, .996), (0, -1, 0), 620), 620., d_kw=LIVRE, sinal=(1, 1)))
    r["Left"] = palma_em(ps, "Left", (.072, -.158, 1.400), uni(-.18, -.30, .94), uni(.10, .92, .30), (.75, -.25, -.65))
    dedos(ps, "Left", CHAPA, (0, -4))
    ps.mover("sec_rodilha", np.array([0, 0, .015]))
    return fim(c, ps, r)


def cabeca(c, lado=1):
    """Prova da gola e da ponta do lenço: cabeça a 40 graus para um lado e 25 para baixo."""
    ps, r = corpo_parado(c)
    ps.girar("Neck", Z, 16 * lado), ps.girar("Head", Z, 24 * lado)
    D = ps.delta("Head")[:3, :3]
    ps.girar("Neck", D @ X, 10), ps.girar("Head", D @ X, 15)
    r.update(_na_parada(ps))
    return fim(c, ps, r)


def erguidos(c):
    """Prova: os dois braços 48 graus acima da T-pose."""
    ps = base(c)
    ps.girar("LeftShoulder", Y, -14), ps.girar("RightShoulder", Y, 14)
    ps.girar("LeftArm", Y, -48), ps.girar("RightArm", Y, 48)
    ps.local("LeftForeArm", 25), ps.local("RightForeArm", 25)
    return fim(c, ps, segura(ps))


def ajoelhada(c):
    """`death`, quadro 20: de joelhos; a vassoura ainda na direita, a tombar."""
    ps = base(c)
    kz = ps.rest["mixamorig:LeftLeg"][2, 3]
    ps.mover("Hips", np.array([0, 0, -(kz - .062)]))
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", X, -10), ps.girar(lado + "Leg", X, 99), ps.girar(lado + "Foot", X, 82), ps.girar(lado + "UpLeg", Z, 14 * s)
    _tronco(ps, 6, -14, 6)
    r = vassoura(ps, PR.matriz((-330, -300, 700), (-.35, -.35, .87), (1, 0, 0), 620), 620., d_kw=LIVRE, sinal=(1, 1))
    r["Left"] = palma_em(ps, "Left", (.185, -.330, .560), uni(-.35, -.90, -.25), uni(-.90, .38, .10), (.9, .5, .1))
    dedos(ps, "Left", CHAPA, (6, -8))
    return fim(c, ps, r, chao={"FE": -6, "FD": -6, "F": -5, "FF": 0, "T": 46, "TT": 8})


def _larga(ps, palma, d):
    mundo(ps, "sec_arma", PR.matriz(palma, d, (0, 0, 1)), ps.c.arma0)


def _cai_rodilha(ps, x, y):
    """O anel de chapa no chão, em (x, y) mm."""
    m = np.eye(4)
    m[:3, 3] = np.array([x / 1000, y / 1000, 0]) - np.array(ps.c.base_rodilha)
    ps.matriz("sec_rodilha", m @ ps.rest["sec_rodilha"])


def sentada(c):
    """Prova: sentada no chão, pernas à frente, a vassoura deitada ao lado."""
    ps = base(c)
    zq = ps.cabeca("Hips")[2]
    ps.mover("Hips", np.array([0, .10, -zq + .142]))
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", X, -94 - 3 * s), ps.girar(lado + "UpLeg", Z, 5 * s), ps.girar(lado + "Leg", X, 22 + 5 * s), ps.girar(lado + "Foot", X, 10)
    _tronco(ps, 6, 0, 4)
    r = {k: palma_em(ps, k, (s * .165, -.330, .262), uni(-s * .30, -.94, .0), uni(-s * .94, .30, 0), (s * .9, .45, .1)) for k, s in (("Right", -1), ("Left", 1))}
    dedos(ps, "Right", CHAPA, (6, -8)), dedos(ps, "Left", CHAPA, (6, -8))
    _larga(ps, (-420, -300, 62), (-.10, -.99, -.0))
    no_colo(ps, 10)
    return fim(c, ps, r, chao={"FF": 4, "T": 50, "TT": 32})


def deitada(c):
    """`death`, repouso: sobre o lado esquerdo, joelhos a 80 graus, braço esquerdo estendido para lá da cabeça, punho fechado; o anel de chapa
    ao lado dela e a vassoura do outro."""
    ps = base(c)
    zq = ps.cabeca("Hips")
    for lado, a, k, q in (("Right", -56, 80, -16), ("Left", -44, 80, 2)):
        ps.girar(lado + "UpLeg", X, a), ps.girar(lado + "Leg", X, k), ps.girar(lado + "Foot", X, 24), ps.girar(lado + "UpLeg", Y, q)
    _tronco(ps, 6, 0, 6)
    ps.girar("Spine", Y, -4), ps.girar("Spine1", Y, -4)
    ps.girar("Neck", Y, 16), ps.girar("Head", Y, 18)
    ps.girar("LeftShoulder", Y, -18), ps.girar("RightShoulder", Z, 26)
    ps.girar("LeftArm", Y, -63)
    punho(ps), dedos(ps, "Right", SOLTA, (6, -8))
    ps.girar("Hips", Y, 90)
    ps.mover("Hips", np.array([0, 0, -zq[2] + .205]))
    O = ps.cabeca("RightArm")
    r = {"Right": palma_em(ps, "Right", (O[0] - .06, O[1] - .36, .026), uni(.45, -.89, 0), uni(.89, .45, 0), (-.5, -.2, .8))}
    _larga(ps, (-520, 560, 62), (-.95, .30, 0))
    _cai_rodilha(ps, 250, -650)
    no_colo(ps, 8)
    for o, g in (("FE", 14), ("FD", -4), ("F", 3), ("T", 0)):      # a barra é mais larga que a anca: o lado de baixo sobe para o chão
        ps.girar("sec_saia_" + o, Y, g)
    return fim(c, ps, r, chao={"FF": 0, "T": 6, "TT": 0})


POSES = {"parada": parada, "passo": passo, "corrida": corrida, "arma": arma, "golpe": golpe, "remata": remata, "dano": dano, "alerta": alerta, "cabeca": cabeca, "cabeca_dir": lambda c: cabeca(c, -1), "erguidos": erguidos,
         "ajoelhada": ajoelhada, "sentada": sentada, "deitada": deitada}
