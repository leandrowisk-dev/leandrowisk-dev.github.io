"""Poses do Garcia: parada do design (plantado, o chuço cravado ao lado), as das ações e as de prova.

`chuco` põe a arma no mundo e leva as palmas às pegas (s em mm a partir do pé da haste: parada, direita 1060; `attack`, 620 e 1180;
`alert`, 620 e 1200); `fim` abre a barra do gibão só o que as pernas pedem e deixa cair as pontas da faixa."""
import numpy as np

import gibao as GB
import pecas as PE
import props as PR
from comum import pose as PO
from comum.malha import unit

X, Y, Z = np.eye(3)
EIXOS = {"sec_barra_FE": (.38, -.925), "sec_barra_FD": (-.38, -.925), "sec_barra_TE": (.38, .925), "sec_barra_TD": (-.38, .925)}
TETO = {"sec_barra_FE": 14, "sec_barra_FD": 14, "sec_barra_TE": 14, "sec_barra_TD": 14}     # a mais do que a coxa já lhe dá
MINIMO = {"Index": (24, 40, 22), "Middle": (28, 44, 24), "Ring": (30, 44, 24), "Pinky": (32, 44, 24), "Thumb": (20, 30, 16)}
ORDEM = ["Index", "Middle", "Ring", "Pinky"]
RAIO = PE.RAIO_HASTE
S0 = PR.ORIGEM_S
LIVRE = dict(lat=(-60, 180), frente=(-60, 180), obliqua=30, punho=55)
A_FRENTE = dict(lat=(12, 70), frente=(5, 80), obliqua=30, punho=60)      # o cotovelo da frente para baixo e para fora, nunca para dentro do peito
ATRAS = dict(lat=(10, 95), frente=(-75, 30), obliqua=30, punho=60)


def uni(*v):
    return unit(np.array([v], float))[0]


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {k: PO.palma(c, k, RAIO) for k in ("Left", "Right")}
        c.pele_palma = {k: PO.palma(c, k, -.004) for k in ("Left", "Right")}
        c.arma0 = PE.matriz_chuco(c)
    return PO.Pose(c)


# ==========================================================================
# Chuço, mãos, braços
# ==========================================================================
def ponto(mt, s):
    """Ponto do eixo da haste a `s` mm do pé, no mundo (m)."""
    return (np.asarray(mt) @ np.array([0, 0, (s - S0) / 1000, 1.]))[:3]


def chuco(ps, mt, dir_=1060., esq=None, d_kw=None, e_kw=None, sinal=(1, 1)):
    """`mt`: o chuço no mundo (`PR.matriz(palma em mm, direção, s_palma=pega)`). `dir_`, `esq`: pegas em s; None = mão livre."""
    mt = np.array(mt)
    e = mt[:3, 2]
    r = {}
    for lado, s, k, kw in (("Right", dir_, sinal[0], d_kw), ("Left", esq, sinal[1], e_kw)):
        if s is not None:
            r[lado] = _braco(ps, lado, ponto(mt, s), e, k, kw)
    por(ps, mt)
    for lado, s in (("Right", dir_), ("Left", esq)):
        if s is not None:
            r[lado + "_dedos"] = _fecha(ps, lado, ponto(mt, s), e)
    r["pe"], r["ponta"] = (np.round(ponto(mt, s) * 1000).tolist() for s in (0, 1780))
    return r


def por(ps, mt):
    """O chuço no mundo, sem mãos."""
    ps.matriz("sec_arma", np.array(mt) @ np.linalg.inv(ps.c.arma0) @ ps.rest["sec_arma"])


def _fecha(ps, lado, p, e):
    f = PO.fechar(ps, lado, p - e * .1, p + e * .1, RAIO, minimo=MINIMO)
    ok = [k for k in ORDEM if f[k][1] < 92]
    for k in ORDEM:                                          # o dedo que passou da haste sem lhe tocar fecha como o vizinho
        if f[k][1] >= 92 and ok:
            v = min(ok, key=lambda j: abs(ORDEM.index(j) - ORDEM.index(k)))
            for q, x in zip("123", f[v][:3]):
                ps.local(f"{lado}Hand{k}{q}", 0, 0, -PO.LADOS[lado] * (x + 3))
            f[k] = [*f[v][:3], "como " + v]
    return f


def _braco(ps, lado, alvo, e, sinal, kw):
    """`sinal`: +1 = polegar para o ferro, -1 = para o pé, 0 = o que menos torce."""
    kw = {"lat": (-60, 90), "frente": (-60, 110), "obliqua": 25, **(kw or {})}
    k = min((PO.braco(ps, lado, alvo, e * k, ps.c.palma[lado], **kw)["custo"], k) for k in ((sinal,) if sinal else (1, -1)))[1]
    return {**PO.braco(ps, lado, alvo, e * k, ps.c.palma[lado], **kw), "polegar": k}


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


PUNHO = {"Index": (62, 84, 48), "Middle": (66, 88, 50), "Ring": (70, 90, 50), "Pinky": (72, 90, 50)}      # mão esquerda fechada, vazia
CHAPA = {"Index": (5, 8, 4), "Middle": (5, 8, 4), "Ring": (6, 9, 5), "Pinky": (8, 10, 6)}
SOLTA = {"Index": (14, 20, 10), "Middle": (18, 24, 12), "Ring": (22, 28, 14), "Pinky": (26, 30, 16)}


def dedos(ps, lado, d, polegar=(0, 0)):
    s = PO.LADOS[lado]
    for n, g in d.items():
        for k, x in zip("123", g):
            ps.local(f"{lado}Hand{n}{k}", 0, 0, -s * x)
    ps.local(lado + "HandThumb1", polegar[0], 0, s * polegar[1])


def fecha_vazia(ps, lado):
    """Punho sem nada: os dedos no corpo da mão, o polegar deitado por cima do indicador e do médio."""
    c, P = ps.c, PO.P + lado + "Hand"
    dedos(ps, lado, PUNHO)
    o1, o2, o3 = (f"{P}Thumb{i}" for i in (1, 2, 3))
    c.polegar_punho = getattr(c, "polegar_punho", {})
    if lado not in c.polegar_punho:
        b = c.alta
        W = b.W
        w3 = W[:, c.ossos.index(o3)] > .5
        outros = W[:, [c.ossos.index(P + d + k) for d in ("Index", "Middle") for k in "123"]].sum(1) > .5
        D = ps.delta(lado + "Hand")[:3, :3]
        V = lambda q: PO.deformar(b.V[q], W[q], ps.deltas())  # noqa: E731
        F_ = V(outros)
        alvo = (ps.cabeca(lado + "HandIndex2") + ps.cabeca(lado + "HandIndex3") + ps.cabeca(lado + "HandMiddle2") + ps.cabeca(lado + "HandMiddle3")) / 4 + D @ np.array([0, -.004, -.019])
        melhor = None
        for x in range(-60, 71, 10):
            for z in range(-60, 61, 10):
                for k in (0, 20, 40, 60):
                    for s_ in (1, -1):
                        for o, g in ((o1, (x, 0, z)), (o2, (s_ * k, 0, 0)), (o3, (s_ * k * .7, 0, 0))):
                            ps.basis[o][:3, :3] = PO.rot((0, 0, 1), g[2]) @ PO.rot((1, 0, 0), g[0])
                        ps.fk()
                        T_ = V(w3)
                        d = np.linalg.norm(T_[:, None] - F_[None], axis=2).min()
                        custo = np.linalg.norm(T_.mean(0) - alvo) + 3 * max(0, .0045 - d) + (abs(x) + abs(z) + k) / 40000
                        if melhor is None or custo < melhor[0]:
                            melhor = (custo, x, z, s_ * k, d)
        c.polegar_punho[lado] = melhor
        print("polegar do punho", lado, melhor)
    _, x, z, k, _ = c.polegar_punho[lado]
    for o, g in ((o1, (x, 0, z)), (o2, (k, 0, 0)), (o3, (k * .7, 0, 0))):
        ps.basis[o][:3, :3] = PO.rot((0, 0, 1), g[2]) @ PO.rot((1, 0, 0), g[0])
    ps.fk()


def punho(ps, r, alvo=(.330, -.070, .880), lado="Left"):
    """A mão vazia: fechada, ao lado da coxa, a 30 ou mais do gibão."""
    s = PO.LADOS[lado]
    r[lado] = palma_em(ps, lado, np.array(alvo) * [s, 1, 1], uni(.05 * s, -.14, -.99), uni(-.20 * s, -.97, .10), (.8 * s, .75, .0))
    fecha_vazia(ps, lado)


# ==========================================================================
# Corpo
# ==========================================================================
def _pes(ps, esq, dir_, fora=(10, 10), calc=(0, 0), sobe=0.):
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    r = {}
    for lado, (x, y, dz), f, k in (("Left", esq, fora[0], calc[0]), ("Right", dir_, fora[1], calc[1])):
        s, g = PO.LADOS[lado], np.radians(f)
        r["Pe_" + lado] = PO.perna(ps, lado, (x, y, z + dz), f, (s * np.sin(g), -np.cos(g), sobe), pe_x=k)
    return r


def _tronco(ps, frente=0., direita=0., cabeca=0.):
    for o, k in (("Spine", .35), ("Spine1", .35), ("Spine2", .30)):
        ps.girar(o, Z, -direita * k), ps.girar(o, X, frente * k)
    ps.girar("Neck", X, -frente * .35 + cabeca * .35), ps.girar("Head", X, -frente * .55 + cabeca * .65)
    ps.girar("Neck", Z, direita * .4), ps.girar("Head", Z, direita * .5)


def prumo(ps, abre=4.):
    """As pontas da faixa caem a direito, por fora da barra."""
    D = ps.delta("sec_faixa")[:3, :3]
    v = D @ np.array([0, 0, -1.])
    alvo = np.array([0, 0, -1.])
    e = np.cross(v, alvo)
    if np.linalg.norm(e) > 1e-4:
        ps.girar("sec_faixa", e, min(50., np.degrees(np.arcsin(np.clip(np.linalg.norm(e), 0, 1)))))
    ps.girar("sec_faixa", ps.delta("Hips")[:3, :3] @ -Y, abre)


def faixa_livre(ps, p, folga=.004):
    """Abre as pontas para fora até não entrarem no gibão."""
    from mathutils import Vector
    from comum.malha import Malha
    b = Malha(ps.malha(p["gibao_corpo"]), p["gibao_corpo"].F, sup="?").bvh()
    R = ps.delta("Hips")[:3, :3]
    e = R @ X
    piv = ps.cabeca("sec_faixa")
    tot = 0.
    for _ in range(12):
        pior = 0.
        for k in ("faixa_ponta_1", "faixa_ponta_2"):
            for q in ps.malha(p[k]):
                if np.linalg.norm(q - piv) < .05:
                    continue
                h = b.ray_cast(Vector(q + e * .25), Vector(-e), .25 + folga)
                if h[0] is not None:
                    pior = max(pior, np.degrees((.25 - h[3] + folga) / np.linalg.norm(q - piv)))
        if pior < .3 or tot > 60:
            break
        ps.girar("sec_faixa", R @ -Y, min(pior, 12))
        tot += min(pior, 12)
    return round(float(tot), 1)


def flexao(ps, lado):
    """Rotação da coxa em relação à bacia e quanto ela vai para a frente (graus; atrás, negativo)."""
    R = ps.delta("Hips")[:3, :3].T @ ps.delta(lado + "UpLeg")[:3, :3]
    d = R @ np.array([0, 0, -1.])
    return R, float(np.degrees(np.arctan2(-d[1], -d[2])) % 360 + 180) % 360 - 180


def com_a_coxa(ps, o, lado, k=1.):
    """`sec_barra_*` roda `k` do que a coxa rodou (só rotação: a cabeça do osso está na anca)."""
    R, _ = flexao(ps, lado)
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
    a = np.degrees(np.arctan2(np.linalg.norm(v), np.trace(R) - 1))
    if a > .01:
        ps.girar("sec_barra_" + o, ps.delta("Hips")[:3, :3] @ v, a * k)


def fim(c, ps, r, atras=None, chao=False, abre=4.):
    """Depois do corpo e dos braços, o pano. Frente da barra com a coxa que avança, costas com a que recua; o resto da folga dá-o
    `soltar_saia`. `atras`: quanto as costas da barra acompanham a coxa, à mão. `chao`: as pontas da faixa pousam."""
    p = getattr(c, "pecas", None)
    for l_, k in (("Left", "E"), ("Right", "D")):
        g = flexao(ps, l_)[1]
        com_a_coxa(ps, "F" + k, l_, GB.liso(6, 20, g)), com_a_coxa(ps, "T" + k, l_, GB.liso(-6, -20, g) if atras is None else atras)
    if p and "gibao_corpo" in p and "_pernas" in p:
        r["barra"] = PO.soltar_saia(ps, [p["gibao_corpo"]], [p["_pernas"]], EIXOS, folga=.012, voltas=0 if atras else 30, alav=.06, teto=TETO, centro=(0, GB.CY))
    prumo(ps, abre)
    if p and "faixa_ponta_1" in p:
        r["faixa_abre"] = faixa_livre(ps, p)
        for _ in range(60):
            if not chao or min(ps.malha(p[k])[:, 2].min() for k in ("faixa_ponta_1", "faixa_ponta_2")) > .004:
                break
            ps.girar("sec_faixa", ps.delta("Hips")[:3, :3] @ -Y, 2)
    return ps, r


KD = dict(lat=(12, 75), frente=(-25, 45), obliqua=25)
PARADA = ((-400, -150, 1060), (.014, -.056, .998))


def corpo_parado(c, meio=.240):
    """Plantado: pés a 480, peso igual, joelhos a 6 graus, queixo baixo 6."""
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.016]))
    r = _pes(ps, (meio, -.020, 0), (-meio, -.020, 0), (14, 14))
    _tronco(ps, 3, 0, 6)
    return ps, r


def parada(c):
    ps, r = corpo_parado(c)
    r.update(chuco(ps, PR.matriz(*PARADA), d_kw=KD))
    punho(ps, r)
    return fim(c, ps, r)


def passo(c):
    """`walk-loop`: contato do passo de 560, pesado, pés abertos 260; o chuço a prumo, 60 acima do chão."""
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.030]))
    r = _pes(ps, (.130, -.285, .012), (-.130, .275, .096), (8, 10), (-12, 30))
    _tronco(ps, 4, 0, 4)
    r.update(chuco(ps, PR.matriz((-400, -150, 1120), PARADA[1]), d_kw=KD))
    punho(ps, r, (.330, .050, .885))
    return fim(c, ps, r)


def corrida(c):
    """`run-loop`: passo de 800, tronco 12 graus à frente; o chuço inclinado 35 graus, a ponta à frente e alta."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.010, -.045]))
    r = _pes(ps, (.120, -.390, .042), (-.120, .400, .185), (6, 8), (-14, 52))
    _tronco(ps, 12, 0)
    r.update(chuco(ps, PR.matriz((-355, -80, 1000), (0, -.555, .832)), d_kw=dict(lat=(5, 85), frente=(-60, 50), obliqua=35, punho=55)))
    r["Left"] = palma_em(ps, "Left", (.250, -.300, 1.060), uni(-.30, -.85, .42), uni(-.35, .30, .88), (.75, .6, -.5))
    fecha_vazia(ps, "Left")
    return fim(c, ps, r, abre=14)


def coxas(c):
    """Prova pedida: uma coxa 60 graus à frente, a outra 30 atrás."""
    ps = base(c)
    ps.girar("LeftUpLeg", X, -60), ps.girar("LeftLeg", X, 66)
    ps.girar("RightUpLeg", X, 30), ps.girar("RightLeg", X, 34), ps.girar("RightFoot", X, -8)
    r = {}
    r.update(chuco(ps, PR.matriz(*PARADA), d_kw=KD))
    punho(ps, r)
    return fim(c, ps, r)


def recua(c):
    """`attack`, quadro 13: o pé direito 260 atrás, o chuço deitado e baixo, à espera."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .080, -.075]))
    ps.girar("Hips", Z, -18)
    r = _pes(ps, (.235, -.100, 0), (-.235, .240, 0), (6, 34))
    _tronco(ps, 8, 20, 2)
    A, B = np.array([-300., 230, 995]), np.array([-120., -560, 1050])
    d = B - A
    r.update(chuco(ps, PR.matriz(tuple(A), tuple(d), s_palma=620), 620., 1140., d_kw=ATRAS, e_kw=A_FRENTE))
    return fim(c, ps, r)


def estocada(c):
    """`attack`, quadros 17 e 18: contato na barriga, ponta em (-30, -1000, 1200)."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.060, -.085]))
    ps.girar("Hips", Z, -14)
    r = _pes(ps, (.235, -.160, 0), (-.235, .240, .024), (6, 30), (0, 6))
    _tronco(ps, 10, 21, 2)
    B, d = np.array([-30., -1000, 1200]), np.array([.2246, -.9640, .1350])
    r.update(chuco(ps, PR.matriz(tuple(B), tuple(d), s_palma=1780), 620., 1180., d_kw=ATRAS, e_kw=A_FRENTE))
    return fim(c, ps, r)


def dano(c):
    """`hit`: os pés não recuam; o queixo encolhe, o ombro esquerdo cede 30."""
    ps = base(c)
    ps.mover("Hips", np.array([-.010, .025, -.050]))
    r = _pes(ps, (.240, -.020, 0), (-.240, -.020, 0), (14, 14))
    _tronco(ps, 10, -10, 12)
    ps.girar("LeftShoulder", Z, 12), ps.girar("LeftShoulder", Y, 6), ps.girar("RightShoulder", Y, 8)
    r.update(chuco(ps, PR.matriz(*PARADA), d_kw=KD))
    punho(ps, r, (.320, -.120, .900))
    return fim(c, ps, r)


def alerta(c):
    """`alert`, quadro 13: a tranca, atravessada à frente do peito, a duas mãos; os pés abrem mais 60."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .010, -.060]))
    r = _pes(ps, (.270, -.020, 0), (-.270, -.020, 0), (18, 18))
    _tronco(ps, 2, 0, 4)
    ps.girar("LeftShoulder", Y, -8), ps.girar("RightShoulder", Y, 8)
    A, B = np.array([-330., -350, 1090]), np.array([230., -385, 1230])
    r.update(chuco(ps, PR.matriz(tuple(A), tuple(B - A), s_palma=620), 620., 1200., d_kw=dict(lat=(10, 80), frente=(-20, 80), obliqua=30, punho=55), e_kw=dict(lat=(10, 85), frente=(0, 90), obliqua=30, punho=55), sinal=(0, 0)))
    return fim(c, ps, r)


def ao_lado(ps, x=-720):
    """O chuço em pé, fora das mãos, para as provas de braço."""
    por(ps, PR.matriz((x, -60, 1060), (0, 0, 1)))


def a_frente(c):
    """Prova: os dois braços esticados à frente."""
    ps, r = corpo_parado(c)
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "Shoulder", Z, -14 * s)
        ps.girar(lado + "Arm", Z, -76 * s)
        dedos(ps, lado, SOLTA, (6, -8))
    ao_lado(ps)
    return fim(c, ps, r)


def erguidos(c):
    """Prova: os dois braços ao alto, 70 graus acima da T-pose."""
    ps, r = corpo_parado(c)
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "Shoulder", Y, -20 * s), ps.girar(lado + "Arm", Y, -50 * s)
        ps.local(lado + "ForeArm", 16)
        dedos(ps, lado, SOLTA, (6, -8))
    ao_lado(ps)
    return fim(c, ps, r)


def cruzados(c):
    """Prova: braços cruzados à frente do peito."""
    ps, r = corpo_parado(c)
    ps.girar("LeftShoulder", Z, -14), ps.girar("RightShoulder", Z, 14)
    r["Right"] = palma_em(ps, "Right", (.205, -.262, 1.205), uni(.90, .10, .42), uni(-.35, -.05, .93), (-.75, -.35, -.65))
    r["Left"] = palma_em(ps, "Left", (-.190, -.335, 1.180), uni(-.92, .12, .36), uni(.33, -.05, .94), (.75, -.40, -.65))
    dedos(ps, "Right", CHAPA, (6, -8)), dedos(ps, "Left", CHAPA, (6, -8))
    ao_lado(ps)
    return fim(c, ps, r)


def cabeca(c, lado=1):
    """Prova da gola e do gorro: cabeça a 40 graus para um lado e 25 para baixo."""
    ps, r = corpo_parado(c)
    ps.girar("Neck", Z, 16 * lado), ps.girar("Head", Z, 24 * lado)
    D = ps.delta("Head")[:3, :3]
    ps.girar("Neck", D @ X, 8), ps.girar("Head", D @ X, 13)
    r.update(chuco(ps, PR.matriz(*PARADA), d_kw=KD))
    punho(ps, r)
    return fim(c, ps, r)


def agachado(c):
    """Prova: de cócoras, os pés no chão, apoiado no chuço."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .200, -.500]))
    r = _pes(ps, (.200, -.100, 0), (-.200, -.100, 0), (18, 18), sobe=1.)
    _tronco(ps, 34, 0, 4)
    r.update(chuco(ps, PR.matriz((-330, -420, 1060), (.0, .0, 1.)), d_kw=LIVRE))
    r["Left"] = palma_em(ps, "Left", (.270, -.420, .640), uni(-.35, -.85, -.35), uni(-.90, .30, .30), (.9, .2, -.2))
    dedos(ps, "Left", SOLTA, (6, -8))
    return fim(c, ps, r, atras=.25)


def sentado(c):
    """`death`, quadro 24: sentado atrás dos próprios pés."""
    ps = base(c)
    zq = ps.cabeca("Hips")[2]
    ps.mover("Hips", np.array([0, .30, -zq + .150]))
    ps.girar("Hips", X, -8)
    r = _pes(ps, (.200, -.330, 0), (-.200, -.330, 0), (12, 12), sobe=3.)
    _tronco(ps, 10, 0, 6)
    r.update(chuco(ps, PR.matriz((-400, -160, 700), (.05, -.10, .99), s_palma=700), 700., d_kw=LIVRE))
    q, k = ps.cabeca("LeftUpLeg"), ps.cabeca("LeftLeg")       # a mão esquerda no joelho
    d = unit((k - q)[None])[0]
    n = unit(np.cross(X, d)[None])[0]
    n = n if n[2] > 0 else -n
    r["Left"] = palma_em(ps, "Left", k - d * .075 + n * .082, d * .95 - n * .20, uni(-.97, -.10, .10), (.85, .5, -.3))
    dedos(ps, "Left", SOLTA, (6, -8))
    return fim(c, ps, r, atras=.9, chao=True)


def deitado(c):
    """`death`, repouso: de costas, a perna esquerda esticada, o joelho direito tombado para dentro."""
    ps = base(c)
    zq = ps.cabeca("Hips")
    ps.girar("LeftUpLeg", X, -4), ps.girar("LeftUpLeg", Y, -8), ps.girar("LeftLeg", X, 6), ps.girar("LeftFoot", X, 28), ps.girar("LeftUpLeg", Z, 14)
    ps.girar("RightUpLeg", X, -14), ps.girar("RightLeg", X, 34), ps.girar("RightFoot", X, 16), ps.girar("RightUpLeg", Y, -24)
    ps.girar("Neck", X, 12), ps.girar("Head", X, 12), ps.girar("Head", Z, 14)
    for lado, s, a, f in (("Left", 1, 40, 6), ("Right", -1, 30, 10)):
        ps.girar(lado + "Arm", Y, s * a), ps.girar(lado + "Arm", X, f), ps.local(lado + "ForeArm", 18)
        dedos(ps, lado, SOLTA, (6, -8))
    ps.girar("Hips", X, -90)
    ps.mover("Hips", np.array([0, 0, -zq[2] + .144]))
    por(ps, PR.matriz((-620, 60, 18), (.10, -.99, 0), (0, 0, 1)))
    return fim(c, ps, {}, atras=.8, chao=True)


POSES = {"parada": parada, "passo": passo, "corrida": corrida, "coxas": coxas, "recua": recua, "estocada": estocada, "dano": dano, "alerta": alerta, "a_frente": a_frente, "erguidos": erguidos, "cruzados": cruzados,
         "cabeca": cabeca, "cabeca_dir": lambda c: cabeca(c, -1), "agachado": agachado, "sentado": sentado, "deitado": deitado}
