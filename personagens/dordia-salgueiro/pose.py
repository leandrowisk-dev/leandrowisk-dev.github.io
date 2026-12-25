"""Poses da Dórdia: parada do design (palmas para cima, vela na esquerda), as das ações e as de prova.

`palma_em` põe a palma num ponto com a mão orientada (dedos, polegar) e o cotovelo para um lado; `prato` nivela a vela no mundo;
`veu` leva os quatro ossos do véu: os dos lados seguem o antebraço e pendem a prumo, os das costas caem pelo peso."""
import numpy as np

import pecas as PE
from comum import pose as PO
from comum.malha import unit

SAIA = PE.SAIA
EIXOS = {"sec_saia_FE": (.42, -.907), "sec_saia_FD": (-.42, -.907), "sec_saia_F": (0, -1), "sec_saia_T": (0, 1)}
TETO = {"sec_saia_FE": 95, "sec_saia_FD": 95, "sec_saia_F": 70, "sec_saia_T": 60}
DENTRO = 1.                                  # quanto o corpo segura o pano que iria para dentro dele
SEGUE = .85                                  # quanto a asa acompanha o meio do antebraço
X, Y, Z = np.eye(3)


def uni(*v):
    return unit(np.array([v], float))[0]


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {k: PO.palma(c, k, -PE.FUNDO_PALMA) for k in ("Left", "Right")}
        c.antebraco = {k: (c.junta[k + "ForeArm"] * .45 + c.junta[k + "Hand"] * .55) for k in ("Left", "Right")}
    return PO.Pose(c)


def palma_em(ps, lado, alvo, dedos, polegar, cotovelo, prona=.55, ombro=0.):
    """Palma (12 dentro da carne) em `alvo`; `dedos` e `polegar`: direções do mundo; `cotovelo`: para onde ele aponta."""
    c, s = ps.c, PO.LADOS[lado]
    R0 = PO.base3((s, 0, 0), (0, -1, 0))
    Dh = PO.base3(np.asarray(dedos, float), np.asarray(polegar, float)) @ R0.T
    ob, fb, hb = (ps.rest[PO.P + lado + n] for n in ("Arm", "ForeArm", "Hand"))
    L1, L2 = np.linalg.norm(fb[:3, 3] - ob[:3, 3]), np.linalg.norm(hb[:3, 3] - fb[:3, 3])
    S = ps.cabeca(lado + "Arm")
    W = np.asarray(alvo, float) - Dh @ (c.palma[lado] - hb[:3, 3])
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
    cs = np.clip(U @ G, -1, 1)
    ang = np.arccos(cs)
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
    # o ombro também roda um pouco: a torção reparte-se por braço, antebraço e punho
    gs = min((k * T0 for k in (1, -1)), key=lambda g: abs(torce(PO.rot(G, g * prona) @ Df)))
    if ombro:
        Da = PO.rot(U, gs * ombro) @ Da
    ps.orientar(lado + "Arm", Da), ps.orientar(lado + "ForeArm", PO.rot(G, gs * prona) @ Df), ps.orientar(lado + "Hand", Dh)
    p = (ps.delta(lado + "Hand") @ np.r_[c.palma[lado], 1])[:3]
    q = ps.delta(lado + "ForeArm")[:3, :3].T @ Dh
    return dict(torcao=round(float(torce(PO.rot(G, gs * prona) @ Df)), 1), total=round(float(T0), 1), dobra=round(float(np.degrees(np.arccos(np.clip((q @ x0) @ x0, -1, 1)))), 1), cotovelo=round(float(np.degrees(ang)), 1),
                falta_mm=round(falta * 1000, 1), erro_mm=round(float(np.linalg.norm(p - alvo)) * 1000, 1), cotovelo_em=[round(float(x) * 1000) for x in E])


ABERTA = {"Index": (10, 16, 10), "Middle": (12, 18, 12), "Ring": (15, 20, 13), "Pinky": (18, 22, 14)}
VAZIA = {"Index": (6, 12, 8), "Middle": (10, 16, 10), "Ring": (14, 20, 12), "Pinky": (18, 24, 14)}
PLANA = {"Index": (-6, 4, 4), "Middle": (-6, 4, 4), "Ring": (-5, 5, 4), "Pinky": (-4, 6, 4)}
FECHADA = {"Index": (38, 52, 26), "Middle": (42, 56, 28), "Ring": (46, 58, 30), "Pinky": (50, 60, 30)}


def dedos(ps, lado, d, polegar=(0, 0), abre=0.):
    s = PO.LADOS[lado]
    for n, g in d.items():
        for k, x in zip("123", g):
            ps.local(f"{lado}Hand{n}{k}", 0, 0, -s * x)
    if abre:
        D = ps.delta(lado + "Hand")[:3, :3]
        for n, k in (("Index", 1), ("Middle", .3), ("Ring", -.4), ("Pinky", -1.)):
            ps.girar(f"{lado}Hand{n}1", D @ Z, -s * k * abre)
    ps.local(lado + "HandThumb1", polegar[0], 0, s * polegar[1])


def prato(ps, nivel=1., chama=(0, 0)):
    """O prato fica na palma, de pé no mundo; gira só com o rumo da mão."""
    D = ps.delta("LeftHand")
    p = (D @ np.r_[ps.c.palma["Left"], 1])[:3]
    f = D[:3, :3] @ X
    f = f * [1, 1, 0]
    f = unit((f if np.linalg.norm(f) > .2 else np.array([0, -1., 0]))[None])[0]
    A = np.eye(4)
    A[:3, 1], A[:3, 2] = -f, Z
    A[:3, 0] = np.cross(A[:3, 1], Z)
    A[:3, 3] = p
    A0 = PE.matriz_prato(ps.c)
    ps.matriz("sec_prato", A @ np.linalg.inv(A0) @ ps.rest["sec_prato"])
    if chama[1]:
        ps.girar("sec_chama", (np.cos(np.radians(chama[0])), np.sin(np.radians(chama[0])), 0), chama[1])


def prumo(ps, o, quanto=1., rumo=None):
    """Gira o osso até a queda dele apontar para baixo no mundo, sem lhe mudar o rumo."""
    d = ps.delta(o)[:3, :3] @ np.array([0, 0, -1.])
    e = np.cross(d, [0, 0, -1.])
    n = np.linalg.norm(e)
    if n > 1e-6:
        ps.girar(o, e / n, quanto * np.degrees(np.arctan2(n, -d[2])))


def _asa_parada(c):
    """Quanto o antebraço está para fora (m), na parada, em relação à T-pose."""
    if not hasattr(c, "asa_parada"):
        c.asa_parada = {}
        ps, r = corpo_parado(c)
        _maos_paradas(ps, r)
        S = ps.delta("Spine2")
        for k, lado, s in (("E", "Left", 1), ("D", "Right", -1)):
            q = np.r_[c.antebraco[lado], 1]
            c.asa_parada[k] = float(((ps.delta(lado + "ForeArm") @ q)[:3] - (S @ q)[:3]) @ (S[:3, :3] @ np.array([s, 0, 0.])))
    return c.asa_parada


def veu(ps, segue=SEGUE, costas=(.55, 1.), abre=(0, 0), rumo=(0, 0)):
    """`rumo`: graus que a beira da frente recua para o lado, quando o braço sai do pano. `sec_veu_E/D`: a cabeça anda `segue` do que o meio do antebraço andou, e o pano pende a prumo; `T1` e `T2` voltam ao prumo."""
    S = ps.delta("Spine2")
    for k, lado, s in (("E", "Left", 1), ("D", "Right", -1)):
        o = "sec_veu_" + k
        a0 = ps.c.antebraco[lado]
        a = (ps.delta(lado + "ForeArm") @ np.r_[a0, 1])[:3]
        fixo = (S @ np.r_[a0, 1])[:3]
        p0 = (S @ np.r_[np.array(PE.VEU[o]), 1])[:3]
        M_ = ps.rest[o].copy()
        yaw = np.arctan2(S[1, 0] - S[0, 1], S[0, 0] + S[1, 1])
        M_[:3, :3] = PO.rot(Z, np.degrees(yaw)) @ M_[:3, :3]
        anda = a - fixo
        fora = S[:3, :3] @ np.array([s, 0, 0.])
        falta = max(_asa_parada(ps.c)[k] - anda @ fora, 0.)               # mais para dentro do que na parada não vai: o corpo segura o pano
        M_[:3, :3] = PO.rot(Z, s * rumo[s < 0]) @ M_[:3, :3]
        M_[:3, 3] = p0 + (segue if np.isscalar(segue) else segue[s < 0]) * (anda + falta * DENTRO * fora)
        ps.matriz(o, M_)
        if abre[s < 0]:
            ps.girar(o, PO.rot(Z, np.degrees(yaw)) @ np.array([0, -1., 0]), s * abre[s < 0])
    # inclinada para a frente, o pano deita nas costas: só o de baixo procura o prumo, e a saia segura-o
    tomba = float((S[:3, :3] @ np.array([0, 0, 1.])) @ (PO.rot(Z, np.degrees(yaw)) @ np.array([0, -1., 0])))
    prumo(ps, "sec_veu_T1", costas[0] if tomba <= 0 else 0), prumo(ps, "sec_veu_T2", costas[1] if tomba <= 0 else costas[1] * .6)


EIXOS_VEU = {"sec_veu_T1": (0, 1), "sec_veu_T2": (0, 1), "sec_veu_E": (.98, .20), "sec_veu_D": (-.98, .20)}


def por_fora(ps, p, r):
    """O véu sai da frente da saia: cada osso dele gira para fora só o que ela empurra."""
    r["veu"] = PO.soltar_saia(ps, [p["veu"]], [p[k] for k in ("vestido_saia", "matraca")], EIXOS_VEU, folga=.006, voltas=30, alav=.12, teto={"sec_veu_T1": 25, "sec_veu_T2": 45, "sec_veu_E": 35, "sec_veu_D": 35}, centro=(0, -.02))


def _pes(ps, esq, dir_, fora=(10, 10), calc=(0, 0)):
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    r = {}
    for lado, (x, y, dz), f, k in (("Left", esq, fora[0], calc[0]), ("Right", dir_, fora[1], calc[1])):
        s, g = PO.LADOS[lado], np.radians(f)
        r["Pe_" + lado] = PO.perna(ps, lado, (x, y, z + dz), f, (s * np.sin(g), -np.cos(g), 0), pe_x=k)
    return r


def _tronco(ps, frente=0., direita=0., cabeca=0.):
    """`cabeca`: graus a mais para baixo; o olhar fica no inimigo."""
    for o, k in (("Spine", .35), ("Spine1", .35), ("Spine2", .30)):
        ps.girar(o, Z, -direita * k), ps.girar(o, X, frente * k)
    ps.girar("Neck", X, -frente * .35 + cabeca * .35), ps.girar("Head", X, -frente * .55 + cabeca * .65)
    ps.girar("Neck", Z, direita * .4), ps.girar("Head", Z, direita * .5)


def _colar(ps):
    """Pende a prumo; com o tronco para trás, encosta no peito e vai com ele."""
    S = ps.delta("Spine2")[:3, :3]
    if (S @ np.array([0, 0, 1.])) @ (S @ np.array([0, -1., 0]) * [1, 1, 0]) >= 0:
        prumo(ps, "sec_colar")


def fim(c, ps, r, segue=SEGUE, solta=True, chao=None, **kw):
    """Depois do corpo e dos braços: prato, saia, véu e colar. `chao`: {osso da saia: graus em X}, à mão, quando ela
    está no chão: ali a folga medida de lado, para quem está de pé, não serve."""
    prato(ps)
    for o, g in (chao or {}).items():
        ps.girar("sec_saia_" + o, X, g)
    p = getattr(c, "pecas", None)
    if solta and not chao and p and "vestido_saia" in p and "_pernas" in p:
        r["barra"] = PO.soltar_saia(ps, [p["vestido_saia"]], [p[k] for k in ("_pernas", "meia_E", "meia_D", "sapato_E", "sapato_D") if k in p], EIXOS, folga=.004, voltas=40, alav=.06, teto=TETO)
    veu(ps, segue, **kw)
    if solta and p and "veu" in p:
        por_fora(ps, p, r)
    _colar(ps)
    return ps, r


PALMA_E, PALMA_D = (.145, -.320, 1.000), (-.165, -.300, .975)
FRENTE_E, FRENTE_D = uni(-.10, -1, .04), uni(.12, -1, .02)
FORA_E, FORA_D = uni(1, -.10, .06), uni(-1, -.12, .08)


def corpo_parado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .004, -.0065]))
    r = _pes(ps, (.100, -.020, 0), (-.100, .004, 0), (9, 12))
    ps.girar("Spine1", X, -1), ps.girar("Spine2", X, -1)
    ps.girar("Neck", X, 2), ps.girar("Head", X, 4)
    ps.girar("LeftShoulder", Y, 4), ps.girar("RightShoulder", Y, -4)
    return ps, r


def _maos_paradas(ps, r, dz=0., E=PALMA_E, D=PALMA_D):
    r["Left"] = palma_em(ps, "Left", np.array(E) + [0, 0, dz], FRENTE_E, FORA_E, (1, .55, -.55))
    r["Right"] = palma_em(ps, "Right", np.array(D) + [0, 0, dz], FRENTE_D, FORA_D, (-1, .55, -.55))
    dedos(ps, "Left", ABERTA, (8, 10)), dedos(ps, "Right", VAZIA, (4, 6))


def parada(c):
    ps, r = corpo_parado(c)
    _maos_paradas(ps, r)
    return fim(c, ps, r)


def passo(c):
    """`walk-loop`: contato, passo de 440."""
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.026]))
    r = _pes(ps, (.092, -.215, .012), (-.092, .225, .070), (6, 6), (-12, 26))
    _tronco(ps, 3, 4)
    ps.girar("LeftShoulder", Y, 4), ps.girar("RightShoulder", Y, -4)
    _maos_paradas(ps, r, -.026)
    return fim(c, ps, r)


def corrida(c):
    """`run-loop`: passo de 640, dez graus à frente; a direita faz concha à volta da chama."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.02, -.048]))
    r = _pes(ps, (.080, -.300, .030), (-.080, .330, .165), (4, 4), (-16, 48))
    _tronco(ps, 10, 5, 4)
    r["Left"] = palma_em(ps, "Left", (.110, -.340, .985), FRENTE_E, FORA_E, (1, .6, -.5))
    r["Right"] = palma_em(ps, "Right", (-.020, -.335, 1.060), uni(.40, -.90, .15), uni(-.10, .05, 1), (-.7, .6, -1))
    dedos(ps, "Left", ABERTA, (8, 10)), dedos(ps, "Right", ABERTA, (4, 6))
    return fim(c, ps, r, abre=(0, 0))


def golpe(c):
    """`attack`, quadro 16: a palma direita bate no peito do outro; a vela fica atrás da anca."""
    ps = base(c)
    ps.mover("Hips", np.array([.010, -.150, -.045]))
    r = _pes(ps, (.115, .130, .034), (-.095, -.290, 0), (20, 4), (16, 0))
    _tronco(ps, 8, -35)
    ps.girar("RightShoulder", Z, 14), ps.girar("LeftShoulder", Z, 6)
    r["Right"] = palma_em(ps, "Right", (-.045, -.780, 1.300), uni(.02, -.42, 1), uni(1, .10, .05), (-1, .2, -.8), prona=.6)
    r["Left"] = palma_em(ps, "Left", (.215, -.250, 1.000), uni(.10, -1, .05), uni(1, .10, .05), (.8, .7, -.8))
    dedos(ps, "Right", PLANA, (0, 14), abre=5), dedos(ps, "Left", ABERTA, (8, 10))
    return fim(c, ps, r, segue=(.65, .60), rumo=(0, 25))        # a beira direita recua e o braço sai pela frente do pano


def recolhe(c):
    """`attack`, quadro 12: a direita junto do ombro, palma para a frente."""
    ps = base(c)
    ps.mover("Hips", np.array([.01, .045, -.030]))
    r = _pes(ps, (.110, .050, 0), (-.095, -.060, .02), (18, 6), (0, 12))
    _tronco(ps, -2, 14)
    r["Right"] = palma_em(ps, "Right", (-.190, -.200, 1.235), uni(0, -.20, 1), uni(1, .10, .05), (-1, .3, -1), prona=.6)
    r["Left"] = palma_em(ps, "Left", (.225, -.215, 1.000), uni(.15, -1, .05), uni(1, .15, .05), (.8, .7, -.8))
    dedos(ps, "Right", PLANA, (0, 12)), dedos(ps, "Left", ABERTA, (8, 10))
    return fim(c, ps, r)


def chamar(c):
    """`call-loop`, quadro 1: braços abertos, palmas para cima; o véu abre em asas."""
    ps, r = corpo_parado(c)
    ps.girar("Spine2", X, -4), ps.girar("Neck", X, -4), ps.girar("Head", X, -8)
    ps.girar("LeftShoulder", Y, -8), ps.girar("RightShoulder", Y, 8)
    r["Left"] = palma_em(ps, "Left", (.545, -.170, 1.240), uni(1, -.45, .10), uni(.45, 1, .0), (.1, .5, -1))
    r["Right"] = palma_em(ps, "Right", (-.545, -.170, 1.240), uni(-1, -.45, .10), uni(-.45, 1, .0), (-.1, .5, -1))
    dedos(ps, "Left", ABERTA, (8, 10)), dedos(ps, "Right", VAZIA, (4, 6), abre=5)
    return fim(c, ps, r, abre=(8, 8))             # as asas: os dois ossos dos lados abrem para fora


def chamou(c):
    """`call_end`, quadro 16: as mãos descem juntas até a cintura, a cabeça baixa 25."""
    ps, r = corpo_parado(c)
    ps.girar("Neck", X, 8), ps.girar("Head", X, 13)
    _maos_paradas(ps, r, -.03, (.105, -.310, 1.0), (-.120, -.305, .985))
    return fim(c, ps, r)


def alerta(c):
    """`alert`, quadro 12: a vela acima da testa, a direita nas tabuinhas."""
    ps, r = corpo_parado(c)
    ps.girar("LeftShoulder", Y, -16), ps.girar("RightShoulder", Y, 4)
    ps.girar("Neck", Z, 10), ps.girar("Head", Z, 16)
    r["Left"] = palma_em(ps, "Left", (.200, -.300, 1.545), uni(-.25, -1, .10), uni(1, -.25, .05), (1, .1, -.6))
    r["Right"] = palma_em(ps, "Right", (-.055, -.215, 1.085), uni(1, -.10, .30), uni(-.25, .1, 1), (-1, .1, -.5))
    dedos(ps, "Left", ABERTA, (8, 10)), dedos(ps, "Right", FECHADA, (0, -10))
    return fim(c, ps, r, segue=(.60, .85), rumo=(20, 0))


def encolhe(c):
    """`hit`: fecha-se em volta da vela, meia volta de 25 graus, queixo no peito."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .03, -.045]))
    r = _pes(ps, (.110, -.060, 0), (-.100, .060, 0), (14, 14))
    _tronco(ps, 20, 25, 25)
    ps.girar("Neck", X, 4), ps.girar("Head", X, 8)
    ps.girar("LeftShoulder", Z, -6), ps.girar("RightShoulder", Z, 6)
    r["Left"] = palma_em(ps, "Left", (.050, -.330, .985), uni(-.45, -1, .04), uni(1, -.45, .05), (.7, .5, -1))
    r["Right"] = palma_em(ps, "Right", (-.075, -.335, 1.065), uni(.40, -.90, .20), uni(-.10, .05, 1), (-.7, .5, -1))
    dedos(ps, "Left", ABERTA, (8, 10)), dedos(ps, "Right", ABERTA, (4, 6))
    return fim(c, ps, r, segue=.5)


def cabeca(c, lado=1):
    """Prova do véu e da gola: cabeça a 40 graus para um lado e 25 para baixo."""
    ps, r = corpo_parado(c)
    ps.girar("Neck", Z, 16 * lado), ps.girar("Head", Z, 24 * lado)
    D = ps.delta("Head")[:3, :3]
    ps.girar("Neck", D @ X, 8), ps.girar("Head", D @ X, 13)
    _maos_paradas(ps, r)
    return fim(c, ps, r)


def erguidos(c):
    """Prova: os dois braços 48 graus acima da T-pose."""
    ps = base(c)
    ps.girar("LeftShoulder", Y, -14), ps.girar("RightShoulder", Y, 14)
    ps.girar("LeftArm", Y, -48), ps.girar("RightArm", Y, 48)
    ps.local("LeftForeArm", 25), ps.local("RightForeArm", 25)
    return fim(c, ps, {}, solta=False)


def ajoelhado(c):
    ps = base(c)
    kz = ps.rest["mixamorig:LeftLeg"][2, 3]
    ps.mover("Hips", np.array([0, 0, -(kz - .062)]))
    ps.girar("Spine", X, 10), ps.girar("Neck", X, 6)
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", X, -12), ps.girar(lado + "UpLeg", Y, -1 * s)
        ps.girar(lado + "Leg", X, 100), ps.girar(lado + "Foot", X, 76), ps.girar(lado + "UpLeg", Z, 16 * s)
    dz = -(kz - .062)
    _maos_paradas(ps, r, dz, (.145, -.350, 1.0), (-.165, -.340, .975))
    return fim(c, ps, r, chao={"FE": -4, "FD": -4, "F": -2, "T": 63})


def sentada(c):
    """`death`, quadro 26: sentada no chão, joelhos juntos e quase estendidos, sem largar a vela."""
    ps = base(c)
    zq = ps.cabeca("Hips")[2]
    ps.mover("Hips", np.array([0, .10, -zq + .125]))
    ps.girar("Spine", X, 14), ps.girar("Spine1", X, 8), ps.girar("Neck", X, 6)
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", X, -91), ps.girar(lado + "UpLeg", Y, 1 * s), ps.girar(lado + "Leg", X, 4), ps.girar(lado + "Foot", X, 34)
    _maos_paradas(ps, r, 0., (.120, -.300, .430), (-.130, -.290, .420))
    return fim(c, ps, r, segue=.65, chao={"FE": -90, "FD": -90, "F": -86, "T": 72})


def deitado(c):
    """`death`, quadro 74: de costas, braços abertos, palmas para cima. O pano assenta na animação."""
    ps = base(c)
    zq = ps.cabeca("Hips")[2]
    r = {}
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", Y, 5 * s), ps.girar(lado + "Foot", X, 30)
        ps.girar(lado + "Arm", Y, 14 * s), ps.girar(lado + "Arm", X, 30), ps.girar(lado + "ForeArm", X, 72), ps.girar(lado + "Hand", X, 38), ps.girar(lado + "ForeArm", Y, 6 * s)
    for o, g in (("sec_saia_FE", 15), ("sec_saia_FD", 15), ("sec_saia_F", 19), ("sec_saia_T", -7)):      # o pano da frente cai nas pernas e entre elas
        ps.girar(o, X, g)
    veu(ps, costas=(0, 0))                                   # de pé e a prumo; deitada, fica estendido no chão
    ps.girar("sec_veu_T1", X, -3), ps.girar("sec_veu_T2", X, -8)
    ps.girar("Hips", X, -90)
    ps.mover("Hips", np.array([0, -.0, -zq + .092]))
    prato(ps)
    return ps, r


POSES = {"parada": parada, "passo": passo, "corrida": corrida, "chamar": chamar, "chamou": chamou, "recolhe": recolhe, "golpe": golpe, "alerta": alerta, "encolhe": encolhe, "cabeca": cabeca, "cabeca_dir": lambda c: cabeca(c, -1),
         "erguidos": erguidos, "ajoelhado": ajoelhado, "sentada": sentada, "deitado": deitado}
