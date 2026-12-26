"""Poses da Mécia: parada do design (mãos vazias, abertas, palmas 40 graus para a frente), as das ações e as de prova.

`palma_em` põe a palma num ponto com a mão orientada; `corpo` dobra os joelhos ao grau pedido e inclina o tronco em linha reta; `pegar`
fecha a direita nos cabos das colheres; `fim` abre a saia só o que as pernas pedem e tira as pontas da faixa de dentro dela."""
import numpy as np

import pecas as PE
from comum import pose as PO
from comum.malha import unit

X, Y, Z = np.eye(3)
EIXOS = {"sec_saia_FE": (.55, -.835), "sec_saia_FD": (-.55, -.835), "sec_saia_F": (0, -1), "sec_saia_T": (0, 1), "sec_saia_FF": (0, -1), "sec_saia_TT": (0, 1)}
TETO = {"sec_saia_FE": 95, "sec_saia_FD": 95, "sec_saia_F": 70, "sec_saia_T": 60, "sec_saia_FF": 40, "sec_saia_TT": 50}
RAIO_CABOS = .0095                           # os dois cabos juntos: 28 a 32 de largo por 8 de fundo


def uni(*v):
    return unit(np.array([v], float))[0]


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {k: PO.palma(c, k, RAIO_CABOS) for k in ("Left", "Right")}
        c.pele_palma = {k: PO.palma(c, k, -.002) for k in ("Left", "Right")}
    return PO.Pose(c)


def palma_em(ps, lado, alvo, dedos_, polegar, cotovelo, prona=.55, ombro=.25):
    """Palma em `alvo`; `dedos_` e `polegar`: direções do mundo; `cotovelo`: para onde ele aponta. A torção reparte-se: `ombro` no braço,
    `prona` no antebraço, o resto no punho."""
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
    if np.linalg.norm(fl) < .05:
        fl = -e - U * (-e @ U)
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
    Da = PO.rot(U, gs * ombro) @ Da
    ps.orientar(lado + "Arm", Da), ps.orientar(lado + "ForeArm", PO.rot(G, gs * prona) @ Df), ps.orientar(lado + "Hand", Dh)
    p = (ps.delta(lado + "Hand") @ np.r_[c.pele_palma[lado], 1])[:3]
    q = ps.delta(lado + "ForeArm")[:3, :3].T @ Dh
    return dict(torcao=round(float(torce(PO.rot(G, gs * prona) @ Df)), 1), total=round(float(T0), 1), dobra=round(float(np.degrees(np.arccos(np.clip((q @ x0) @ x0, -1, 1)))), 1), cotovelo=round(float(np.degrees(ang)), 1),
                falta_mm=round(falta * 1000, 1), alcance_pct=round(float(np.linalg.norm(p - S) / (L1 + L2 + np.linalg.norm(c.pele_palma[lado] - hb[:3, 3])) * 100), 1), ombro_a_palma=round(float(np.linalg.norm(p - S)) * 1000), cotovelo_em=[round(float(x) * 1000) for x in E])


ABERTA = {"Index": (6, 10, 6), "Middle": (9, 13, 8), "Ring": (12, 16, 9), "Pinky": (15, 18, 10)}
PAUSA = {k: tuple(x + d for x, d in zip(v, (5, 6, 4))) for k, v in ABERTA.items()}
TAPA = {"Index": (0, 4, 3), "Middle": (1, 5, 4), "Ring": (3, 7, 5), "Pinky": (5, 9, 6)}
ANDAR = {"Index": (9, 14, 8), "Middle": (13, 18, 10), "Ring": (16, 21, 12), "Pinky": (19, 24, 13)}


def dedos(ps, lado, d, polegar=(0, 0), junta=0.):
    """`junta`: graus que o leque da T-pose se fecha (negativo: abre mais)."""
    s = PO.LADOS[lado]
    for n, g in d.items():
        for k, x in zip("123", g):
            ps.local(f"{lado}Hand{n}{k}", 0, 0, -s * x)
    if junta:
        D = ps.delta(lado + "Hand")[:3, :3]
        for n, k in (("Index", 1), ("Middle", .25), ("Ring", -.45), ("Pinky", -1.1)):
            ps.girar(f"{lado}Hand{n}1", D @ Z, s * k * junta)
    ps.local(lado + "HandThumb1", polegar[0], 0, s * polegar[1])


PES = ((.055, -.030, 0), (-.055, -.030, 0))


def topo(ps):
    c = ps.c
    if not hasattr(c, "_topo"):
        z = c.alta.V[:, 2]
        k = z > z.max() - .012
        c._topo = (c.alta.V[k], c.alta.W[k])
    from comum.corpo import deformar
    return float(deformar(*c._topo, ps.deltas())[:, 2].max())


def corpo(c, joelho=22., frente=8., queixo=8., vira=0., pes=PES, fora=(6, 6), calc=(0, 0), ombros=0., desce=0., recuo=None):
    """`joelho`: graus do ângulo entre coxa e perna, que na T-pose já é 13; `frente`: inclinação do tronco, em linha reta da anca à nuca; `queixo`: graus para baixo, no mundo; `vira`: cabeça, +
    para a esquerda, 40% no pescoço; `ombros`: mm que caem."""
    r = {}
    lo, hi = .0, .16
    for _ in range(18):                                      # desce a bacia até o joelho mais direito dobrar o pedido
        dz = (lo + hi) / 2
        ps = base(c)
        ps.mover("Hips", np.array([0, (.0022 * frente if recuo is None else recuo), -dz]))
        ps.girar("Hips", X, frente * .5)
        r = _pes(ps, *pes, fora, calc)
        g = min(r["Pe_Left"]["joelho"], r["Pe_Right"]["joelho"])
        lo, hi = (dz, hi) if g < joelho else (lo, dz)
    ps.girar("Spine", X, frente * .35), ps.girar("Spine1", X, frente * .15)
    g = queixo - frente                                      # o que falta à cabeça
    ps.girar("Neck", X, g * .45 - 5), ps.girar("Head", X, g * .55 + 5)      # nuca um pouco atrás: linha reta, sem pescoço de ave
    if vira:
        ps.girar("Neck", Z, vira * .4), ps.girar("Head", Z, vira * .6)
    if ombros:
        for lado, s in PO.LADOS.items():
            ps.girar(lado + "Shoulder", Y, s * np.degrees(ombros / 1000 / .095))
    r["topo_mm"] = round(topo(ps) * 1000)
    return ps, r


def _pes(ps, esq, dir_, fora=(6, 6), calc=(0, 0)):
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    r = {}
    for lado, (x, y, dz), f, k in (("Left", esq, fora[0], calc[0]), ("Right", dir_, fora[1], calc[1])):
        s, g = PO.LADOS[lado], np.radians(f)
        r["Pe_" + lado] = PO.perna(ps, lado, (x, y, z + dz), f, (s * np.sin(g), -np.cos(g), 0), pe_x=k)
    return r


def mao_aberta(ps, lado, alvo, graus=40., dedos_=ABERTA, junta=5., cotovelo=(.34, .94, -.05), frente=.16, fora=.08):
    """Mão que não traz nada: dedos para baixo, a palma virada `graus` da coxa para a frente."""
    s = PO.LADOS[lado]
    g = np.radians(graus)
    d = uni(s * fora, -frente, -1)
    r = palma_em(ps, lado, alvo, d, (s * np.sin(g), -np.cos(g), 0), (s * cotovelo[0], cotovelo[1], cotovelo[2]))
    dedos(ps, lado, dedos_, (4, 8), junta)
    return r


def pegar(ps, r, z=.935, sobe=0., aperta=0, afasta=16.):
    """A direita fecha-se nos cabos por cima das conchas; `sobe`: m que as colheres vêm com ela;
    `afasta`: graus que rodam na laçada, para os dedos caberem entre os cabos e a saia."""
    c = ps.c
    H = ps.delta("Hips")
    t = np.radians(afasta)
    u = np.array([0, np.sin(t), np.cos(t)])                  # os cabos, de baixo para cima
    p = (H @ np.r_[np.array(PE.PIVO_COLHERES), 1])[:3] + [0, 0, sobe] + u * (z - PE.PIVO_COLHERES[2])
    kw = dict(lat=(-25, 80), frente=(-60, 70), obliqua=30, punho=50, torce_max=55)
    r["Right"] = PO.braco(ps, "Right", p, u, c.palma["Right"], **kw)
    prumo(ps, "sec_colheres")
    ps.girar("sec_colheres", X, -afasta)
    ps.mover("sec_colheres", np.array([0, 0, sobe]))
    r["Right_dedos"] = PO.fechar(ps, "Right", p - u * .1, p + u * .1, RAIO_CABOS, minimo={"Index": (30 + aperta, 44, 24), "Middle": (32 + aperta, 46, 24), "Ring": (34 + aperta, 46, 24), "Pinky": (36 + aperta, 46, 24)})
    r["Right_polegar"] = polegar_por_cima(ps, "Right", p - u * .1, p + u * .1, RAIO_CABOS)


def polegar_por_cima(ps, lado, a, b, raio, resto=.0155):
    """O polegar atravessa os cabos e pousa no indicador já fechado, em vez de ficar ao alto ao longo deles."""
    c = ps.c
    os_ = [f"{lado}HandThumb{i}" for i in (1, 2, 3)]
    ix = [(ps.delta(f"{lado}HandIndex{i}") @ np.r_[q, 1])[:3] for i, q in ((2, c.junta[f"{lado}HandIndex2"]), (3, c.junta[f"{lado}HandIndex3"]), (3, c.ponta[f"{lado}HandIndex3"]))]
    u = unit((b - a)[None])[0]
    fora = unit((((a + b) / 2 - [0, PE.CY, 0]) * [1, 1, 0])[None])[0]

    def seg(p, q, r_, t):
        """Menor distância entre dois segmentos, por amostras."""
        k = np.linspace(0, 1, 7)[:, None]
        A, B = p + (q - p) * k, r_ + (t - r_) * k
        return np.linalg.norm(A[:, None] - B[None], axis=2).min()

    def custo(x, z, k2, k3):
        for o, g in zip(os_, ((x, 0, z), (k2, 0, 0), (k3, 0, 0))):
            ps.basis[PO.P + o][:3, :3] = PO.rot((0, 0, 1), g[2]) @ PO.rot((1, 0, 0), g[0])
        ps.fk()
        J = [ps.cabeca(o) for o in os_] + [(ps.delta(os_[2]) @ np.r_[c.ponta[os_[2]], 1])[:3]]
        eixo = lambda q: np.linalg.norm((q - a) - ((q - a) @ u) * u)  # noqa: E731
        t = 0.
        for i in (1, 2):                                     # não entra nos cabos
            for f in (0., .5, 1.):
                t += 6 * max(0, raio + .0085 - eixo(J[i] + (J[i + 1] - J[i]) * f))
        t += sum(8 * max(0, .002 - (q - a - ((q - a) @ u) * u) @ fora) for q in J[2:])       # passa por diante dos cabos, nunca pela cintura dentro
        d = min(seg(J[2], J[3], ix[0], ix[1]), seg(J[2], J[3], ix[1], ix[2]))
        d2 = min(seg(J[1], J[2], ix[0], ix[1]), seg(J[1], J[2], ix[1], ix[2]))
        return t + 5 * max(0, resto - d) + 1.6 * max(0, d - resto) + 4 * max(0, resto - d2) + .5 * abs((J[3] - J[2]) @ u) + .00006 * (abs(x) + abs(z)) + .00005 * (abs(k2) + abs(k3))
    v = (55., 0., -50., -42.)                                  # sempre do mesmo lado: de uma pose para a outra o polegar não salta
    best = (custo(*v), *v)
    for passo in (10, 5, 2.5):
        for _ in range(3):
            m0 = best
            for i in range(1, 5):
                for d in (-passo, passo):
                    v = list(best[1:])
                    v[i - 1] += d
                    if abs(v[i - 1]) <= 70:
                        best = min(best, (custo(*v), *v))
            if best == m0:
                break
    custo(*best[1:])
    return [round(float(x), 3) for x in best]


def prumo(ps, o, quanto=1.):
    """Gira o osso até a queda dele apontar para baixo no mundo."""
    d = ps.delta(o)[:3, :3] @ np.array([0, 0, -1.])
    e = np.cross(d, [0, 0, -1.])
    n = np.linalg.norm(e)
    if n > 1e-6:
        ps.girar(o, e / n, quanto * np.degrees(np.arctan2(n, -d[2])))


def a_prumo(ps, o, quanto=.85):
    """Desfaz no osso a inclinação que a bacia lhe deu."""
    d = ps.delta("Hips")[:3, :3] @ np.array([0, 0, -1.])
    e = np.cross(d, [0, 0, -1.])
    n = np.linalg.norm(e)
    if n > 1e-6:
        ps.girar(o, e / n, quanto * np.degrees(np.arctan2(n, -d[2])))


def fim(c, ps, r, colheres=True):
    """Depois do corpo e dos braços: o que pende a prumo, a saia e as pontas da faixa por fora dela."""
    if colheres:                                             # a prumo de verdade; depois a saia empurra-as para fora só o preciso
        prumo(ps, "sec_colheres")
        ps.girar("sec_colheres", X, np.degrees(getattr(c, "inclina_colheres", 0.)))
    for o in ("sec_saia_FE", "sec_saia_FD", "sec_saia_F", "sec_saia_T"):      # a lã pesa: não segue a bacia que se inclina
        a_prumo(ps, o)
    p = getattr(c, "pecas", None)
    if p and "vestido_saia" in p and "_pernas" in p:
        r["barra"] = PO.soltar_saia(ps, [p["vestido_saia"]], [p[k] for k in ("_pernas", "sapato_E", "sapato_D") if k in p], EIXOS, folga=.006, voltas=40, alav=.06, teto=TETO, centro=(0, PE.CY))
    prumo(ps, "sec_faixa", .8)
    if p and "faixa_pontas" in p:
        r["pontas"] = PO.soltar_saia(ps, [p["faixa_pontas"]], [p["vestido_saia"]], {"sec_faixa": (1, 0)}, folga=.004, voltas=30, alav=.08, teto=35, centro=(0, PE.CY))
    if colheres and p and "colheres" in p:
        r["colheres"] = PO.soltar_saia(ps, [p["colheres"]], [p["vestido_saia"]], {"sec_colheres": (0, -1)}, folga=.002, voltas=30, alav=.03, teto=45, centro=(PE.PIVO_COLHERES[0], PE.CY))
    return ps, r


PALMA_E, PALMA_D = (.256, -.165, .838), (-.256, -.165, .838)


def parada(c):
    ps, r = corpo(c)
    r["Left"], r["Right"] = mao_aberta(ps, "Left", PALMA_E), mao_aberta(ps, "Right", PALMA_D)
    return fim(c, ps, r)


def _andar(c, s):
    """Contato do passo de 440: `s` = +1, o pé esquerdo à frente; o braço contrário vai com ele."""
    fr, tr = (.062 * s, -.235, .012), (-.062 * s, .195, .075)
    ps, r = corpo(c, 6., 3., 3., pes=(fr, tr) if s > 0 else (tr, fr), fora=(5, 5), calc=(-12, 26) if s > 0 else (26, -12), recuo=0.)
    ps.girar("Hips", Z, -4 * s), ps.girar("Spine1", Z, 5 * s), ps.girar("Spine2", Z, 4 * s), ps.girar("Neck", Z, -5 * s)
    r.update(_pes(ps, *((fr, tr) if s > 0 else (tr, fr)), (5, 5), (-12, 26) if s > 0 else (26, -12)))
    for lado, k in (("Left", 1), ("Right", -1)):             # o braço de trás vai quase direito; o da frente dobra um pouco
        if k * s > 0:
            r[lado] = mao_aberta(ps, lado, (k * .272, .000, .812), 26., ANDAR, 7., cotovelo=(.22, .97, 0), frente=-.02)
        else:
            r[lado] = mao_aberta(ps, lado, (k * .250, -.200, .838), 32., ANDAR, 7., cotovelo=(.26, .96, 0), frente=.30)
    return fim(c, ps, r)


def passo(c):
    """`walk-loop`, contato: pé esquerdo à frente."""
    return _andar(c, 1)


def passo_dir(c):
    """`walk-loop`, o outro extremo: pé direito à frente."""
    return _andar(c, -1)


def alerta(c):
    """`alert`, quadro 13: o braço esquerdo tapa quem está atrás dela; a direita embaixo, aberta."""
    ps, r = corpo(c, 20., 0., -4.)
    ps.girar("LeftShoulder", Y, -5)
    r["Left"] = palma_em(ps, "Left", (.585, .050, 1.085), uni(.93, .04, -.36), uni(.34, .10, .93), (.1, .75, -.65), ombro=.35)
    dedos(ps, "Left", TAPA, (0, -4), -2.)
    r["Right"] = mao_aberta(ps, "Right", (-.262, -.140, .850))
    return fim(c, ps, r)


def pega(c):
    """`refuse`, 15 a 19: a direita fecha-se nos dois cabos."""
    ps, r = corpo(c, 20., 8., 12.)
    r["Left"] = mao_aberta(ps, "Left", PALMA_E)
    pegar(ps, r)
    return fim(c, ps, r, False)


def aperta(c):
    """`refuse`, 36: puxa as colheres 15 para cima, levanta o rosto; a esquerda fecha um pouco na pausa."""
    ps, r = corpo(c, 23., 8., 6., ombros=8.)
    r["Left"] = mao_aberta(ps, "Left", (.250, -.170, .846), dedos_=PAUSA)
    pegar(ps, r, sobe=.015, aperta=4)
    return fim(c, ps, r, False)


def nao(c, lado=1):
    """`refuse`, o não: a cabeça a 24 graus para um lado, a mão ainda apertada."""
    ps, r = corpo(c, 22., 4., 0., vira=24. * lado)
    r["Left"] = mao_aberta(ps, "Left", (.260, -.162, .846))
    pegar(ps, r, sobe=.015, aperta=4)
    return fim(c, ps, r, False)


def fica(c):
    """`refuse`, 76: um dedo mais alta, a mão de volta, aberta."""
    ps, r = corpo(c, 18., 0., -3.)
    r["Left"], r["Right"] = mao_aberta(ps, "Left", (.264, -.150, .842)), mao_aberta(ps, "Right", (-.256, -.150, .842))
    return fim(c, ps, r)


def cabeca(c, lado=1):
    """Prova da gola: cabeça a 40 graus para um lado e 25 para baixo."""
    ps, r = corpo(c, queixo=8.)
    ps.girar("Neck", Z, 16 * lado), ps.girar("Head", Z, 24 * lado)
    D = ps.delta("Head")[:3, :3]
    ps.girar("Neck", D @ X, 10), ps.girar("Head", D @ X, 15)
    r["Left"], r["Right"] = mao_aberta(ps, "Left", PALMA_E), mao_aberta(ps, "Right", PALMA_D)
    return fim(c, ps, r)


def erguidos(c):
    """Prova: os dois braços 40 graus acima da T-pose."""
    ps = base(c)
    ps.girar("LeftShoulder", Y, -12), ps.girar("RightShoulder", Y, 12)
    ps.girar("LeftArm", Y, -40), ps.girar("RightArm", Y, 40)
    ps.local("LeftForeArm", 25), ps.local("RightForeArm", 25)
    return fim(c, ps, {})


POSES = {"parada": parada, "passo": passo, "passo_dir": passo_dir, "alerta": alerta, "pega": pega, "aperta": aperta, "nao": nao, "nao_dir": lambda c: nao(c, -1), "fica": fica, "cabeca": cabeca, "cabeca_dir": lambda c: cabeca(c, -1), "erguidos": erguidos}
