"""As peças da Elvira, de dentro para fora: chama os módulos comuns com as medidas dela. O avental de tear e a fita estão em avental_tear.py;
rodilha e vassoura vêm de props.py. Medidas em metros."""
from types import SimpleNamespace

import numpy as np

import props as PR
from comum import acabamento as AC, avental as AE, bocas as BO, cabeca_pano as CP, corpo as C, malha as M, mechas as K, rosto as RO, roupa as R, saia_perna as SP
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
ZC, CY = .960, -.054                         # fita do avental; eixo do tronco
ZS = ZC - .010                               # onde a saia nasce, atrás da fita
Z_BARRA = .110
Z_EM = 1.004                                 # onde o franzido da cintura emenda no corpete
X_OM = .200                                  # cava: aqui acaba o corpete e começa a manga da camisa
X_ROLO, ALT_ROLO = .482, .056                # fim da manga em rolo, abaixo do cotovelo; altura do rolo
X_PELE = .442                                # onde começa o antebraço que se vê
N_PREGAS = 12
Z1, Z2 = .850, .470                          # pivôs da saia
Z_OLHO, Z_BOCA, Z_QUEIXO, X_OLHO = 1.4770, 1.4160, 1.3790, .0296
RAIO_CABO = .0150
CY_CAB = -.050                               # meio da cabeça visto de cima: é aí que a rodilha assenta

MACROS = {"cupsize": .70, "firmness": .40}
# os alvos do design davam uma mulher magra de cara dura: aqui, ancas largas, cintura de quem teve filhos, antebraço de bater linho e rosto redondo
ALVOS = {"torso/torso-scale-horiz-incr": .55, "torso/measure-shoulder-dist-incr": .10, "torso/measure-bust-circ-decr": 0., "torso/measure-bust-circ-incr": .45,
         "torso/measure-waist-circ-incr": .55, "torso/measure-hips-circ-incr": .55, "hip/hip-scale-horiz-incr": .75, "stomach/stomach-tone-decr": .40,
         "neck/neck-scale-horiz-incr": 0., "neck/neck-double-incr": .15, "head/head-age-incr": .50, "head/head-fat-incr": .25, "head/head-round": .55,
         "head/head-scale-horiz-incr": .10, "chin/chin-width-decr": .50, "chin/chin-height-decr": .20, "chin/chin-jaw-drop-decr": .35,
         "mouth/mouth-lowerlip-volume-incr": .45, "mouth/mouth-upperlip-volume-incr": .40, "mouth/mouth-laugh-lines-in": .40, "nose/nose-scale-vert-decr": .35,
         "nose/nose-width2-incr": .15, "nose/nose-point-up": .15, "cheek/l-cheek-volume-incr": .55, "cheek/r-cheek-volume-incr": .55,
         "cheek/l-cheek-bones-incr": .25, "cheek/r-cheek-bones-incr": .25, "arms/l-lowerarm-muscle-incr": .70, "arms/r-lowerarm-muscle-incr": .70,
         "arms/l-lowerarm-fat-incr": .60, "arms/r-lowerarm-fat-incr": .60, "arms/l-upperarm-fat-incr": .40, "arms/r-upperarm-fat-incr": .40,
         "eyes/l-eye-scale-incr": .65, "eyes/r-eye-scale-incr": .65, "eyes/l-eye-height2-incr": .35, "neck/neck-scale-horiz-decr": .15,
         "eyes/r-eye-height2-incr": .15}

SAIA = ["sec_saia_FE", "sec_saia_FD", "sec_saia_F", "sec_saia_FF", "sec_saia_T", "sec_saia_TT"]
NOMES = ["sec_arma", "sec_rodilha"] + SAIA
VOLTA = {"sec_arma": {"RightHand": 1}, "sec_rodilha": {"Head": 1},
         "sec_saia_FE": {"LeftUpLeg": .65, "Hips": .35}, "sec_saia_FD": {"RightUpLeg": .65, "Hips": .35},
         **{"sec_saia_" + k: {"LeftUpLeg": .25, "RightUpLeg": .25, "Hips": .5} for k in ("F", "FF")}, **{"sec_saia_" + k: {"LeftUpLeg": .2, "RightUpLeg": .2, "Hips": .6} for k in ("T", "TT")}}
Z_RODILHA = 1.540                            # base do anel, assente no alto do lenço


def matriz_vassoura(c):
    """A vassoura na palma direita da T-pose, deitada ao longo de Y, o molho para o lado do polegar e a face larga para cima."""
    p = palma(c, "Right", RAIO_CABO)
    A = np.eye(4)
    A[:3, 0], A[:3, 2] = (0, 0, 1), (0, -1, 0)
    A[:3, 1] = np.cross(A[:3, 2], A[:3, 0])
    A[:3, 3] = p
    return A


def ossos(c):
    A = matriz_vassoura(c)
    p = A[:3, 3]
    return [("sec_arma", "RightHand", p, p + A[:3, 2] * .10, A[:3, 0]), ("sec_rodilha", "Head", (0, CY_CAB, Z_RODILHA), (0, CY_CAB, Z_RODILHA + .064), None),
            ("sec_saia_FE", "Hips", (.100, -.150, Z1), (.140, -.230, Z_BARRA), None), ("sec_saia_FD", "Hips", (-.100, -.150, Z1), (-.140, -.230, Z_BARRA), None),
            ("sec_saia_F", "Hips", (0, -.170, Z1), (0, -.225, Z2), None), ("sec_saia_FF", "sec_saia_F", (0, -.225, Z2), (0, -.270, Z_BARRA), None),
            ("sec_saia_T", "Hips", (0, .120, Z1), (0, .185, Z2), None), ("sec_saia_TT", "sec_saia_T", (0, .185, Z2), (0, .230, Z_BARRA), None)]


def cores(c, k, pre=""):
    """base, vale, crista, avesso de `cores_pintadas`; `pre` escolhe a variante (lista, pega, sola)."""
    d = c.design["cores_pintadas"][k]
    g = lambda n, r: lin(d[n]) if n in d else r  # noqa: E731
    b = lin(d[pre or "base"])
    p = pre + "_" if pre else ""
    return dict(base=b, vale=g(p + "vale", b * .5), crista=g(p + "crista", b * 1.2), avesso=g("avesso", b * .4) if not pre else b * .4)


def pesos_tronco(c, V):
    P = V.copy()
    P[:, 2] = np.maximum(P[:, 2], ZC)
    return C.so_tronco(c, C.pesos_da_pele(c, P, 60, c.peso("Spine", "Spine1", "Spine2", "Hips") > .6), .0)


def pesos_saia(c, V):
    """Do cinto à barra: `saia_perna.pesos_centro`; no meio da frente e das costas dois ossos em cadeia, que só obedecem ao peso."""
    h = liso(ZC - .005, .905, V[:, 2])[:, None]
    W = pesos_tronco(c, V * [1, 1, 0] + [0, 0, ZC])
    return W * (1 - h) + h * SP.pesos(c, V, CY, Z1, Z2, lados=.40, centro=dict(pre="sec_saia_", largura=.100, troca=.075, atras=(.150, .095), lado=.170, coxa_lado=.45, coxa_atras=.32))


# ==========================================================================
# Cabeça e mãos
# ==========================================================================
def borda_lenco(V):
    """Reta na testa, desce diante da orelha, cobre-a e vai atar à nuca."""
    return np.interp(V[:, 1], [-.155, -.115, -.098, -.088, -.080, -.072, -.060, -.030, .0, .04], [1.5315, 1.5300, 1.5220, 1.5000, 1.4600, 1.4200, 1.4040, 1.3960, 1.3890, 1.3870])


def gola_de(c, leve=False):
    return CP.Gola(c, 1.288, 1.334, .013, .0060, .0016, -.036, fundo=.045, colunas=14 if leve else 24, lado=.012)


def _peso_gola(c, gola):
    """Um peso por coluna da gola, já com 4 ossos: tira, lábio, avesso e borda do vestido andam juntos em qualquer pose."""
    th, r = gola.th, gola._r0
    W = C.pesos_da_pele(c, np.c_[np.sin(th) * r, gola.cy - np.cos(th) * r, gola.base(th) + .006], 24)
    W = (np.roll(W, 1, 0) + 2 * W + np.roll(W, -1, 0)) / 4
    W[W < np.sort(W, 1)[:, -4][:, None]] = 0
    return W / W.sum(1, keepdims=True)


def sob_o_lenco(V):
    """O couro cabeludo e a orelha cobertos entram: na malha reduzida furavam o pano. O alto achata: é onde assenta a rodilha."""
    k = .008 * liso(.006, .022, V[:, 2] - borda_lenco(V)) * (V[:, 2] > 1.375)
    q = V - unit(V - np.array([0, -.055, 1.468])) * k[:, None]
    o = liso(.072, .080, abs(V[:, 0])) * liso(1.385, 1.405, V[:, 2]) * liso(1.525, 1.505, V[:, 2]) * liso(-.088, -.073, V[:, 1])      # a orelha encosta ao crânio
    q[:, 0] = np.sign(q[:, 0]) * (abs(q[:, 0]) * (1 - o) + np.minimum(abs(q[:, 0]), .072 + .20 * np.maximum(abs(q[:, 0]) - .072, 0)) * o)
    return q


OLHO_DENSO = (.64, .34)                      # malha a mais nas pálpebras
BOCA_DENSA = (.55, .30)                      # e nos lábios


def pele(c, leve, gola):
    p = c.paleta["pele"]
    base, vale, claro, = (lin(p[k]) for k in ("base", "vale", "crista"))
    quei = base * .80 + vale * .18
    agua = lin("#A8624E")                                    # mãos vermelhas da água fria
    olho = lambda V: np.exp(-(np.linalg.norm((np.abs(V) * [1, 0, 1] + V * [0, 1, 0] - [X_OLHO, -.122, Z_OLHO]) * [1, .5, 1.5], axis=1) / .020) ** 4)  # noqa: E731
    labios = lambda V: np.exp(-(np.linalg.norm((V - [0, -.150, Z_BOCA - .002]) * [1, .8, 1.7], axis=1) / .028) ** 4)  # noqa: E731
    cab, _ = C.cabeca(c, 660 if leve else 2380, 1.214, ajuste=lambda V: sob_o_lenco(gola.recuar(V)), esconder=lambda V: liso(.008, .024, V[:, 2] - borda_lenco(V)) - OLHO_DENSO[bool(leve)] * olho(V) - BOCA_DENSA[bool(leve)] * labios(V))
    alto = cab.V[:, 2] - borda_lenco(cab.V)
    cab = cab.filtra(~((alto[np.maximum(cab.F, 0)] > .018) & (cab.V[np.maximum(cab.F, 0), 2] > 1.412)).all(1))
    ce = cab.centros()
    gola.decote(ce)
    fora = np.hypot(ce[:, 0], ce[:, 1] - gola.cy) > np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi) - .002
    cab = cab.filtra((ce[:, 2] > gola.labio_z(ce) - gola.fundo - .012) & (abs(ce[:, 0]) < .125) & ~(fora & (ce[:, 2] < gola.labio_z(ce) + (-.030 if leve else .006))))
    th = np.arctan2(cab.V[:, 0], -(cab.V[:, 1] - gola.cy))   # o que sobrou do trapézio fica sempre por dentro da tira
    rv = np.hypot(cab.V[:, 0], cab.V[:, 1] - gola.cy)
    lim = np.interp(th, gola.th, gola._r0, period=2 * np.pi) - (.0085 if leve else .0060)
    ab = cab.V[:, 2] - gola.labio_z(cab.V)
    k = np.where(ab < .012, np.minimum(1, lim / np.maximum(rv, 1e-6)), 1)
    G_ = _peso_gola(c, gola)                                 # e anda com a gola
    q = np.maximum(liso(.002, -.012, ab), liso(1., .97, k))[:, None]
    cab.W = cab.W * (1 - q) + np.stack([np.interp(th, gola.th, w, period=2 * np.pi) for w in G_.T], 1) * q
    cab.V[:, 0] *= k
    cab.V[:, 1] = gola.cy + (cab.V[:, 1] - gola.cy) * k
    boca = np.unique(np.concatenate([np.array(k) for k in M.contornos(cab)]))      # os dois lábios encostam
    q = cab.V[boca]
    boca = boca[(abs(q[:, 0]) < .032) & (abs(q[:, 2] - Z_BOCA) < .011) & (q[:, 1] < -.120)]
    if len(boca):
        cab.V[boca, 2] = Z_BOCA - .0005 + (cab.V[boca, 2] - Z_BOCA) * (.25 if leve else .08)
    print("boca:", len(boca), "pontos", flush=True)
    if leve:
        M.tampar(cab, .15, .06, base, lambda q: abs(q[:, 2].mean() - Z_BOCA) > .012 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base
    pinta = AC.mulher(RO.pintar(base, quei, vale, z_olho=Z_OLHO, z_boca=Z_BOCA, z_queixo=Z_QUEIXO, x_olho=X_OLHO, velho=.34, semente=9, x_boca=.0240, lado_fundo=1), lin("#9C5F50"), Z_BOCA, .0240, quei, Z_OLHO, X_OLHO, .60, .50)

    def tinta(P, cor):
        cor = pinta(P, cor)
        g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731
        fr = P[:, 1] < -.115
        te = sum(g(P[:, 2] + .10 * P[:, 0] ** 2 / .03, z0, .0016) for z0 in (1.5125, 1.5205)) * liso(.046, .030, abs(P[:, 0])) * fr      # duas rugas leves na testa
        cor = M.mistura(cor, np.tile(vale, (len(P), 1)), .22 * np.clip(te, 0, 1))
        # a sombra que a cara faz no pescoço
        return cor * (1 - .34 * liso(1.384, 1.362, P[:, 2]))[:, None]
    cab.tinta = tinta
    c.rosto_bvh = cab.bvh()
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#A39A8C", "iris": c.paleta["olhos"]["base"], "pupila": "#0E0C0A"})
    out["olho_E"], out["olho_D"] = (AC.olho_ao_canto(out[k]) for k in ("olho_E", "olho_D"))
    m, _ = C.mao_antebraco(c, "Left", 200 if leve else 900, X_PELE)
    nos = [c.junta[f"LeftHand{d}{i}"] for d in ("Index", "Middle", "Ring", "Pinky") for i in (1, 2, 3)]
    jm, jh = c.junta["LeftHandMiddle1"], c.junta["LeftHand"]
    rm = M.Ruido(9, .015, 2)

    def mao(P, cor):
        """Palma mais clara; nós dos dedos, três veias; as mãos vermelhas da água e do linho."""
        n_ = len(P)
        t = lambda k_: np.tile(k_, (n_, 1))  # noqa: E731
        n = sum(np.exp(-(np.linalg.norm(P - q, axis=1) / .0095) ** 2) for q in nos)
        pal = liso(jh[2] - .004, jh[2] - .018, P[:, 2])
        u = (P[:, 0] - jh[0]) / (jm[0] - jh[0])
        k = np.zeros(n_)
        for y0, a in ((-.014, .010), (.004, -.006), (.020, .004)):
            k = np.maximum(k, np.exp(-((P[:, 1] - jh[1] - y0 - a * u - .003 * np.sin(u * 7 + y0 * 300)) / .0018) ** 2))
        k = k * liso(-.9, -.2, u) * liso(1.05, .9, u) * (1 - pal)
        cor = M.mistura(t(base * .75 + quei * .25), t(claro), .40 * pal)
        cor = M.mistura(cor, t(vale), .42 * np.clip(n, 0, 1) * (1 - .4 * pal))
        cor = M.mistura(cor, t(agua), (.38 + .18 * rm(P)) * liso(jh[0] - .06, jh[0] + .02, P[:, 0]) * (1 - .5 * pal))
        return cor * (1 - .15 * k)[:, None], .0009 * k
    m.tinta = mao
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    return out


def pelos(c, leve):
    """Cabelo castanho a embranquecer, riscado ao meio: 14 à vista na testa; sobrancelha cheia, a esquerda mais alta."""
    p = c.paleta["cabelo"]
    b, pt, ra = (lin(p[k]) for k in ("base", "ponta", "raiz"))
    a = sob_o_lenco(c.alta.V)

    def campo(V):
        linha = np.interp(V[:, 1], [-.155, -.115, -.098, -.088, -.080, -.072, -.060, -.045], [1.5165, 1.5150, 1.5070, 1.4840, 1.4440, 1.4270, 1.4330, 1.49])
        return np.minimum(V[:, 2] - linha + .0010 * np.sin(V[:, 0] * 160 + .6) - .0040 * np.exp(-(V[:, 0] / .007) ** 2) * (V[:, 1] < -.10), borda_lenco(V) + (.013 if leve else .018) - V[:, 2])
    cal, _ = K.calota(c, campo, lambda V: .0050 - .0030 * np.exp(-(V[:, 0] / .004) ** 2), "cabelo", b, 40 if leve else 150, telha=(.010, .030, .5, .0016, 4), voltas=2, alisar=3, sombra=.35, V=a)
    ru = M.Ruido(5, .010, 2)

    def tinta(P, cor):
        """Fios que partem da risca do meio para as têmporas; um ou outro branco."""
        x, y, z = P.T
        u = z - 1.516 + 1.6 * np.maximum(abs(x) - .01, 0) ** 1.35
        f = np.sin(u / .0021 * 2 * np.pi + 1.6 * ru(P))
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(ra, (len(P), 1)), .55 * (.5 - .5 * f))
        cor = M.mistura(cor, np.tile(pt, (len(P), 1)), .55 * (np.sin(u / .0083 * 6.28 + 2 * ru(P)) > .45))
        return cor * (1 - .55 * np.exp(-(x / .0016) ** 2))[:, None], .0005 * f
    cal.tinta = tinta
    so = K.sobrancelhas(c.rosto_bvh, .0110, .0500, lambda u: 1.4915 + .0034 * np.sin(np.pi * (.10 + .75 * u)) - .0030 * u, .0060, (-.0004, .0016), ra * .9 + lin(c.paleta["pele"]["vale"]) * .10, 5 if leve else 9, y=-.27)
    so.V[:, 1] -= .0009
    cal.W, so.W = C.pesos_da_pele(c, cal.V, 8), c.w(len(so.V), Head=1)
    return {"cabelo": cal, "sobrancelha": so}


NO = np.array([.0, .018, 1.398])             # nó do lenço, na nuca


def lenco(c, leve):
    """Lã fina, justa na testa e por cima das orelhas, atada na nuca; a ponta cai pelas costas até z 1230, um pouco para a esquerda."""
    co = cores(c, "lenco")
    g = lambda V, c_, s_: np.exp(-(((V - np.array(c_)) / np.array(s_)) ** 2).sum(-1))  # noqa: E731
    volume = lambda V: .010 * g(V, (0, .045, 1.475), (.070, .050, .055))  # noqa: E731   (o cabelo preso)

    def rugas(P):
        """Rugas de tração que saem do nó e morrem acima da orelha; uma dobra na testa."""
        x, y, z = P.T
        d = P - NO
        r = np.linalg.norm(d, axis=1)
        h = np.zeros(len(x))
        for s in (1, -1):
            a = np.degrees(np.arctan2(d[:, 2], s * x + 1e-6))
            for a0, w, f in ((10, 7., .9), (32, 7.5, 1.), (56, 8.5, .8), (-12, 6., .7)):
                q = (a - a0 - 26 * (r - .05)) / w
                h += f * (np.exp(-q * q) - .8 * np.exp(-((q - 1.6) / .9) ** 2)) * liso(.012, .035, r) * liso(.165, .08, r) * (s * x > -.004)
        q = z - 1.5480 - .9 * x * x
        return h + .7 * liso(-.075, -.10, y) * (np.exp(-((q - .003) / .0032) ** 2) - 1.1 * np.exp(-((q + .0015) / .0020) ** 2))

    def tinta(P, _c):
        h = rugas(P)
        cor = R._cor_prega(np.clip(h, -1, 1), co)
        perto = np.hypot(P[:, 0], P[:, 1] - CY_CAB)
        cor = cor * (1 - .40 * liso(1.532, 1.548, P[:, 2]) * liso(.125, .085, perto))[:, None]      # sombra debaixo da rodilha
        return cor, .0036 * h
    ba, bo, alta, campo = CP.justo(c, borda_lenco, volume, "lenco", co["base"], 170 if leve else 560, barra=.013, esp=.0028, n_barra=14 if leve else 30, folga=.0050, passo_liso=30, nome="lenco", peso=lambda V, b: .30 + .35 * b + .30 * liso(-.02, .02, V[:, 1]))
    for m in (alta, ba):
        m.V = m.V + m.normais(1) * (.0032 * np.clip(rugas(m.V), -.8, 1) * (0 if leve else 1))[:, None]
        m.tinta = tinta
    for m in (alta, ba, bo):
        x = abs(m.V[:, 0])                                   # a orelha vai apertada: um alto manso, não uma aba
        m.V[:, 0] = np.sign(m.V[:, 0]) * np.where((x > .080) & (m.V[:, 2] < 1.52), .080 + .40 * (x - .080), x)
        z = m.V[:, 2]                                        # o alto fica achatado do peso que lá anda
        m.V[:, 2] = np.where(z > 1.555, 1.555 + .40 * (z - 1.555), z)
        m.W = c.w(len(m.V), Head=1)
    q, n, _ = M.perto(alta.bvh(), NO)
    no = q + np.array([0, .007, 0])
    o = {"lenco": ba, "lenco_barra": bo}
    c.lenco_no, c.lenco_alto = no, alta
    n = [AE.no_pano(no, (0, 1, .15), (0, 0, 1), (.046, .036, .028), "lenco", co, leve=k, nome="lenco_no") for k in ((True,) if leve else (False, True))]
    o["lenco_no"] = M.juntar(n, "lenco_no")                  # o miolo cheio tapa os lados das voltas
    o["lenco_no"].W = c.w(len(o["lenco_no"].V), Head=1)
    return o, alta


def ponta_do_lenco(c, chao, leve):
    """A ponta que sobra do nó, por cima do corpete. Vai meio com a cabeça, meio com o peito."""
    co = cores(c, "lenco")
    no = c.lenco_no
    Q = AE.queda_de_ponta(no + [.004, .010, -.008], chao, no[2] - 1.232, .040, folga=.009, n=5 if leve else 9, solta=.004)
    N = np.tile([.10, 1., .10], (len(Q), 1))
    m = AE.fita_pano(Q, N, lambda t: .030 + .062 * float(liso(0, .55, t)) - .052 * float(liso(.70, 1, t)), "lenco", co, esp=.0060 if leve else .0036, pregas=1, fundo=lambda t: .008 - .003 * t, leve=leve, torce=.22, nome="lenco_ponta")
    k = liso(.004, .085, no[2] - m.V[:, 2])
    m.W = c.w(len(m.V), Head=1 - .75 * k, Spine2=.75 * k)
    m.angulo = 70.
    return m


def rodilha(c, versao, lenco):
    """O anel assenta no alto do lenço: a base sai da medida, e o disco escuro fica logo acima do pano."""
    from comum import montar as MO
    R_, r = .093, .032
    V = lenco.V
    d = np.hypot(V[:, 0], V[:, 1] - CY_CAB)
    k = (d > R_ - r * .80) & (d < R_ + r * .80) & (V[:, 2] > 1.50)
    fundo_tubo = r - np.sqrt(r * r - (d[k] - R_) ** 2)
    base = float(np.quantile(V[k, 2] - fundo_tubo, .90)) - .002
    alto = float(V[d < R_ - r * .7][:, 2].max())
    print("rodilha: base a", round(base * 1000, 1), "alto do lenço", round(alto * 1000, 1), flush=True)
    c.base_rodilha = (0, CY_CAB, base)
    m = MO.de_prop(PR.rodilha(versao, fundo_z=max(14., (alto - base) * 1000 + 3)), c, "sec_rodilha", np.array(PR.matriz_rodilha((0, CY_CAB * 1000, base * 1000))), PR.pintor_rodilha)
    return m


def vassoura(c, versao):
    from comum import montar as MO
    ob = PR.vassoura(versao)
    n = SimpleNamespace(data=SimpleNamespace(polygons=range(len(ob.data.polygons))))      # o pintor conta as faces do objeto, que no atlas já não existe
    return MO.de_prop(ob, c, "sec_arma", matriz_vassoura(c), lambda k: PR.pintor_vassoura({**k, "ob": n}))


# ==========================================================================
# Saia com corpo, camisa
# ==========================================================================
def _laco(P):
    """Abertura do corpete, atada com cordão em xis: (escuro da fenda, cordão). Só tinta e relevo."""
    x, y, z = P.T
    fr = (y < CY - .03) * liso(1.030, 1.042, z) * liso(1.238, 1.226, z)
    fenda = np.exp(-(x / .0034) ** 2) * fr
    passo = .024
    u = (z - 1.040) / passo
    d = np.minimum(abs(np.remainder(u + x / .040, 1) - .5), abs(np.remainder(u - x / .040, 1) - .5)) * passo * .86
    cord = np.exp(-(d / .0019) ** 2) * liso(.0185, .0165, abs(x)) * fr
    ilhos = np.exp(-(((abs(x) - .0180) / .0026) ** 2 + ((np.remainder(u + .05, .5) - .25) * passo / .0030) ** 2)) * fr
    return fenda, cord, ilhos


def vestido(c, leve, gola):
    az, li = cores(c, "saia"), cores(c, "linho")
    po = lin(c.design["cores_pintadas"]["saia"]["po"])
    o, alto = {}, {}
    rb = AE.Anel(c.parte("tronco_pernas"), .18, 1.16, CY, nz=64, nt=96)
    rcin = lambda a: rb(a, np.full(np.shape(a), ZC)) + .0050  # noqa: E731   (a fita aperta 6)
    zb = lambda a: Z_BARRA + .004 * np.sin(2 * np.asarray(a) + 1) + .003 * np.sin(5 * np.asarray(a))  # noqa: E731
    rq = AE.Anel(c.parte("tronco_pernas"), .10, 1.05, CY, nz=48, nt=72)
    rq.pendurar(.86)
    # debaixo do avental o pano vai mais liso: quem faz prega à frente é o linho
    frente = lambda a: liso(75, 45, np.abs(np.degrees((np.asarray(a) + np.pi) % (2 * np.pi) - np.pi)))  # noqa: E731
    sa = R.Saia(ZS, zb, rcin, (.318, .280, -.022), N_PREGAS, .040, semente=7, centro=(0, CY), nasce=.30, irregular=.32, perna=lambda a, z: np.minimum(rq(a, np.maximum(z, .56)), .245), folga_perna=.016, expoente=.52, calma=lambda a, t: 1 - .55 * frente(a))
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (Z_EM - .05), X_OM + .03 - abs(V[:, 0])), 1.41 - V[:, 2])  # noqa: E731

    def campo(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .140
        d = np.minimum(np.minimum(V[:, 2] - Z_EM, X_OM - abs(V[:, 0])), 1.41 - V[:, 2])
        return np.minimum(d, np.where(perto, gola.decote(V, -.001), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    t = R.casca_pano(c, dentro, lambda V: .0075 + .0020 * liso(1.24, 1.17, V[:, 2]), "saia", az["base"], voltas=40, campo=campo, nome="saia_corpo")
    # corpete: pano grosso, que faz ponte entre os peitos e desce quase direito até à fita
    b = t.copia()
    b.alisar(200, .5)
    k = (liso(Z_EM, Z_EM + .03, t.V[:, 2]) * liso(1.235, 1.185, t.V[:, 2]) * liso(.190, .150, abs(t.V[:, 0])) * liso(CY + .03, CY - .02, t.V[:, 1]))[:, None] * .75
    t.V = t.V * (1 - k) + b.V * k
    ce = t.centros()
    an = AE.Anel([t.filtra((abs(ce[:, 0]) < .175) | (ce[:, 2] < 1.08))], Z_EM - .002, 1.20, CY, nz=36, nt=72)
    an.esticar(Z_EM - .002, 1.17, .62)
    th, rr = np.arctan2(t.V[:, 0], -(t.V[:, 1] - CY)), np.hypot(t.V[:, 0], t.V[:, 1] - CY)
    k = liso(1.170, 1.110, t.V[:, 2]) * np.maximum(liso(.180, .155, abs(t.V[:, 0])), liso(1.07, 1.03, t.V[:, 2]))
    r2 = rr + np.maximum(an(th, t.V[:, 2]) - rr, 0) * k
    t.V[:, 0], t.V[:, 1] = np.sin(th) * r2, CY - np.cos(th) * r2
    t.W = C.pesos_da_pele(c, t.V, 50)
    k = liso(Z_EM + .100, Z_EM + .004, t.V[:, 2])[:, None]
    t.W = t.W * (1 - k) + pesos_tronco(c, t.V) * k
    at = AE.Anel([t], Z_EM + .0005, Z_EM + .030, CY, nz=5, nt=96)
    rt = lambda a: at(a, np.full(np.shape(a), Z_EM + .002))  # noqa: E731

    def rugas(P):
        """Repuxos que nascem na fita e nos lados do peito, e na axila."""
        x, y, z = P.T
        h = np.zeros(len(x))
        fr = liso(CY + .02, CY - .03, y)
        for s, x0, z0, dx, dz, w, f, la in ((1, .118, 1.150, -.55, -.84, .011, .8, 1), (-1, .122, 1.145, -.62, -.78, .011, .9, 1), (1, .060, 1.010, .35, .94, .012, .9, 1), (-1, .050, 1.010, .28, .96, .012, .8, 1), (1, .100, 1.008, .50, .87, .012, .8, 1), (-1, .096, 1.008, .55, .84, .012, .9, 1),
                                            (1, .150, 1.215, -.75, -.66, .010, .7, 1), (-1, .152, 1.213, -.70, -.71, .010, .7, 1), (1, .090, 1.010, .30, .95, .013, .9, 0), (-1, .080, 1.010, .22, .97, .013, .9, 0), (1, .020, 1.010, -.05, .99, .012, .7, 0)):
            u, v = (s * x - x0) * dx + (z - z0) * dz, -(s * x - x0) * dz + (z - z0) * dx
            v = v + .7 * u * u
            h += f * (np.exp(-(v / w) ** 2) - .85 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.03, .02, u) * liso(.13, .04, u) * (fr if la else 1 - fr)
        return h

    def tinta(P, _c):
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        fase, _ = sa._fase(a, 0 * a)
        pr = (R.onda(fase) - .62) * liso(Z_EM + .055, Z_EM, z)
        t_ = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
        cor = R._cor_prega(np.clip(rugas(P) + 1.4 * pr, -1, 1), az)
        cor = M.mistura(cor, t_(az["crista"]), .30 * liso(1.24, 1.30, z))
        perto = np.hypot(x, y - gola.cy) < .140
        so = np.exp(-((gola.decote(P, -.001) - .009) / .0016) ** 2) * perto
        co_ = np.exp(-((abs(x) - .092 - .10 * (1.20 - z)) / .0013) ** 2) * (z < 1.27) * (z > Z_EM)      # costuras do corpete, à frente e atrás
        fe, cd, il = _laco(P)
        cor = cor * (1 - .26 * so - .26 * co_)[:, None]
        cor = M.mistura(cor, t_(az["vale"] * .55), np.clip(.85 * fe + .6 * il, 0, .9))
        cor = M.mistura(cor, t_(az["crista"] * 1.45), .85 * cd)
        cor = M.mistura(cor, t_(az["vale"]), .40 * liso(ZC + .018, ZC + .010, z))
        return cor, .0032 * np.clip(rugas(P), -1, 1) - .0010 * so - .0009 * co_ - .0014 * fe + .0016 * cd
    t.V += t.normais(2) * (np.clip(rugas(t.V), -.9, 1.1) * .0042)[:, None]
    # ---- franzido entre o corpete e a fita ----
    a0, _ = sa.colunas(3 if leve else 4)
    nc = len(a0)
    fase, _ = sa._fase(a0, 0 * a0)
    on = R.onda(fase) - .60
    zp = ZC + .012
    rc, r_t = rcin(a0), rt(a0)
    P_, Hh = [(r_t, np.full(nc, Z_EM))], [0 * on]
    for z, dr, am, hh in ((ZC + .030, .0165, .0075, 1.2), (ZC + .0165, .0150, .0085, 1.), (ZC + .0095, .0085, .0050, .2)) if not leve else ((ZC + .020, .0160, .0080, 1.), (ZC + .0095, .0085, .0040, .2)):
        r = np.maximum(r_t * .25 + (rc + dr) * .75, rc + dr) if dr > .012 else rc + dr
        P_.append((np.maximum(r, rb(a0, np.full(nc, z)) + .007) + am * on, np.full(nc, z))), Hh.append(np.clip(on * 2.2 * hh, -1, 1) - (1 - min(hh, 1)) * .3)
    for z, dr in ((ZC + .004, .0020), (ZC - .006, .0010)):   # por dentro da fita, encostado a ela: de cima não se vê o vão
        P_.append((rc + dr, np.full(nc, z))), Hh.append(-np.ones(nc))
    G = np.array([np.c_[np.sin(a0) * r, CY - np.cos(a0) * r, z] for r, z in P_])
    g = M.grade(G, "saia", R._cor_prega(np.array(Hh), az), fechada=True, nome="saia_cintura")
    if (np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])[:nc] * unit((g.centros() - [0, CY, 0]) * [1, 1, 0])[:nc]).sum() < 0:
        g.inverter()
    g.W = pesos_tronco(c, g.V)
    g.tinta = tinta
    x_, y_, z_ = abs(t.V[:, 0]), t.V[:, 1], t.V[:, 2]
    peso = .30 + .28 * liso(.11, .165, x_) + .25 * liso(Z_EM + .03, Z_EM, z_) + .25 * liso(CY - .03, CY - .07, y_) * liso(1.03, 1.07, z_) * liso(1.20, 1.16, z_) - .12 * (y_ > .03)
    tl = M.reduzir(t, 230 if leve else 1080, np.clip(peso, .05, 1), uv=False)
    BO.emendar(tl, g, nc, 0, (0, CY), Z_EM)
    _decote(c, tl, gola)
    for lado, s in (("Left", 1), ("Right", 2)):
        k = "ED"[s - 1]
        mg, nm = _manga(c, lado, s, leve, li)
        R.costurar(tl, mg, nm, c.junta[lado + "Arm"])
        o["cava_" + k] = _cava(c, mg, nm, c.junta[lado + "Arm"], az, leve)
        t_ = mg.tinta                                        # cosido o corpete, o anel de dentro sai: na corrida furava as costas
        o["manga_" + k] = mg = mg.filtra(~((mg.F >= 0) & (mg.F < nm)).any(1))
        mg.tinta = t_
        ro = R.rolo_manga(c, lado, X_ROLO, ALT_ROLO, .0150, "linho", dict(li, base=li["base"] * .96), colunas=9 if leve else 18, leve=leve, semente=s + 3)[0]
        ro.W = C.pesos_da_pele(c, ro.V, 24)                  # abaixo do cotovelo: vai com o antebraço
        o["rolo_" + k] = ro
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > CY + .02).astype(int))
    t.tinta = tl.tinta = tinta
    o["saia_corpo"], o["saia_cintura"], alto["saia_corpo"] = tl, g, t
    g_ = o["gola"] = gola.malha("linho", li["base"] * .97, leve=leve, desce=.030)
    g_.W[:] = np.tile(_peso_gola(c, gola), (len(g_.V) // len(gola.th), 1))
    # ---- saia ----
    fo, de = R.malha_saia(sa, 3 if leve else 5, 7 if leve else 14, "saia", "saia__avesso", az, virada=.016, dentro=.12, esp=.006 if leve else .0035, nome="saia")
    ha = AC.tabela_da_prega(sa, Z_BARRA - .01, ZS)

    def tinta_s(P, _c):
        """Vale escuro, crista clara; pó nos 70 da barra, em dente irregular."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        h = ha(a, z)
        cor = R._cor_prega(np.clip(h * 1.25, -1, 1), az)
        d = z - zb(a)
        n = .066 + .014 * np.sin(5 * a + 1) * np.sin(13 * a) + .006 * np.sin(41 * a + 2)
        cor = M.mistura(cor, np.tile(po * .85, (len(x), 1)), np.clip(liso(n + .014, n * .2, d) * (.52 + .20 * np.clip(h, -1, 1)), 0, 1))
        k2 = (R.onda(a * 34 / (2 * np.pi) + .3 * np.sin(5 * a)) - .70) * liso(ZC - .070, ZC - .02, z)
        ps = np.exp(-((d - .0165) / .0016) ** 2)
        return cor * ((1 - .28 * np.clip(-k2, 0, 1)) * (1 - .24 * ps) * (1 - .45 * liso(ZC - .030, ZC - .012, z)))[:, None], .0026 * k2 - .0009 * ps
    fo.tinta = tinta_s
    for m in (fo, de):
        m.W = pesos_saia(c, m.V)
    o["saia"], o["saia_avesso"], alto["saia"] = fo, de, fo
    c.saia, c.rcin, c.rb = sa, rcin, rb
    return o, alto


def _decote(c, t, gola):
    """A borda do decote vai toda para a tira da gola: nem fresta nem ombro à vista entre as duas."""
    from scipy.spatial import cKDTree
    ct = max((k for k in M.contornos(t) if t.V[k][:, 2].mean() > 1.255 and np.ptp(t.V[k][:, 0]) < .30 and abs(t.V[k][:, 0].mean()) < .04), key=len)
    th = np.arctan2(t.V[ct, 0], -(t.V[ct, 1] - gola.cy))
    r = np.interp(th, gola.th, gola._r0, period=2 * np.pi) + gola.esp * .4
    Q = np.c_[np.sin(th) * r, gola.cy - np.cos(th) * r, gola.base(th) + .0035]
    t.V[ct] = Q
    k = liso(.050, .004, cKDTree(M.reamostrar(Q, n=120, fechada=True)).query(t.V)[0])[:, None]      # junto da gola, os pesos dela
    G_ = _peso_gola(c, gola)
    a = np.arctan2(t.V[:, 0], -(t.V[:, 1] - gola.cy))
    t.W = t.W * (1 - k) + np.stack([np.interp(a, gola.th, w, period=2 * np.pi) for w in G_.T], 1) * k
    livre = np.ones(len(t.V), bool)
    livre[ct] = False
    for _ in range(6):                                       # quem ficou por dentro da borda nova vai para fora dela e o pano relaxa
        a = np.arctan2(t.V[:, 0], -(t.V[:, 1] - gola.cy))
        rr = np.hypot(t.V[:, 0], t.V[:, 1] - gola.cy)
        re = np.interp(a, gola.th, gola._r0, period=2 * np.pi) + .006
        quem = livre & (rr < re) & (t.V[:, 2] > gola.base(a) - .026)
        t.V[quem, 0] = np.sin(a[quem]) * re[quem]
        t.V[quem, 1] = gola.cy - np.cos(a[quem]) * re[quem]
        V0 = t.V.copy()
        t.alisar(1, .5, liso(.040, .010, cKDTree(Q).query(t.V)[0]), borda=False)
        t.V[~livre] = V0[~livre]


def _cava(c, mg, nm, j, az, leve):
    """Viés grosso na cava: é ele que diz que o corpete não tem manga."""
    A, W = mg.V[nm: 2 * nm], mg.W[nm: 2 * nm]
    ra = unit(np.c_[np.zeros(nm), A[:, 1] - j[1], A[:, 2] - j[2]])
    s = np.sign(A[:, 0].mean())
    pf = [(-.0085, -.0010), (-.0050, .0040), (.0045, .0040), (.0070, -.0025)] if not leve else [(-.0080, -.0010), (0, .0055), (.0070, -.0030)]
    G = np.array([A + ra * h + np.array([s * d, 0, 0]) for d, h in pf])
    m = M.grade(G, "saia", np.array([.75, 1.05, 1.12, .60] if not leve else [.8, 1.1, .65])[:, None, None] * np.ones((len(pf), nm, 1)) * az["base"], fechada=True, nome="cava")
    n = np.cross(m.V[m.F[:, 1]] - m.V[m.F[:, 0]], m.V[m.F[:, 2]] - m.V[m.F[:, 0]])
    if (n * np.tile(ra, (len(pf) - 1, 1))).sum() < 0:
        m.inverter()
    m.W = np.tile(W, (len(pf), 1))
    return m


def _manga(c, lado, s, leve, li):
    """Camisa de linho: larga, franzida na cava, até ao rolo."""
    e = c.junta["LeftForeArm"][0]
    fim = X_ROLO - ALT_ROLO + .012
    dob = [(e - .038, .85, .011, .012, 2.6 + s), (e - .004, .95, .011, -.011, .5 + s), (.262, .75, .014, .012, 3.3), (.312, .8, .013, -.010, 1.3 + s)]
    xs = [X_OM - .020, X_OM, .222, .245, .272, .302, .335, e - .042, e - .024, e - .006, e + .010, fim] if not leve else [X_OM - .018, X_OM + .002, .240, .320, e - .016, fim]
    nm = 8 if leve else 14
    g = R.manga(c, lado, xs[0], xs[-1], nm, np.array(xs), lambda X: .0100 + .0060 * liso(X_OM, .245, X), dob if not leve else dob[:2], "linho", li, s)
    j = c.junta[lado + "Arm"]
    a0 = g.V[:nm]                                            # o anel de dentro da costura fica debaixo do corpete
    g.V[:nm, 1:] = a0[:, 1:].mean(0) + (a0[:, 1:] - a0[:, 1:].mean(0)) * (.70 if leve else .78)

    def tinta(P, cor):
        """Franzido miúdo a sair da cava; sombra no viés e no rolo."""
        x = abs(P[:, 0])
        a = np.arctan2(P[:, 1] - j[1], P[:, 2] - j[2])
        f = (R.onda(a * 17 / (2 * np.pi) + .3 * np.sin(3 * a)) - .65) * liso(X_OM + .055, X_OM + .010, x)
        cor = cor * (1 - .30 * liso(X_OM + .016, X_OM + .004, x) - .30 * liso(X_ROLO - ALT_ROLO - .012, X_ROLO - ALT_ROLO, x))[:, None]
        return M.mistura(cor, np.tile(li["vale"], (len(P), 1)), .55 * np.clip(-f, 0, 1)), .0016 * f
    g.tinta = tinta
    return g, nm


# ==========================================================================
# Sapatos e meias
# ==========================================================================
def sapatos(c, leve):
    co = cores(c, "couro")
    qu, vi_ = (lin(c.paleta["couro"][k]) for k in ("quina", "vinco"))
    to = c.junta["LeftFoot"]
    vi = [((to[0], -.115, .058), (0, .90, .42), .007, .0020, .045)]
    b, _ = R.calcado(c, "Left", .088, .0045, .0060, "couro", co["base"], 92 if leve else 300, 20 if leve else 60, vincos=vi, boca=lambda V: np.interp(V[:, 1], [to[1] - .085, to[1] - .05, to[1], to[1] + .05], [.070, .080, .085, .090]), larg_sola=.0025, bico=.003)
    y0 = b.V[:, 1].min()
    b.cor = M.mistura(b.cor, np.tile(qu, (len(b.V), 1)), .70 * liso(y0 + .050, y0, b.V[:, 1]) * (b.V[:, 2] > .008))
    f0 = lambda P: np.exp(-(((P[:, 1] - to[1] + .052) / .0045) ** 2)) * liso(.030, .036, P[:, 2])  # noqa: E731

    def tinta(P, cor):                                       # a tira que o prende, só tinta: a saia tapa-a
        return M.mistura(cor, np.tile(vi_, (len(P), 1)), .75 * f0(P)), .0010 * f0(P)
    b.tinta = tinta
    li = cores(c, "linho")
    me = R.calca(c, "Left", .42, .066, 6 if leve else 8, [.42, .24, .066] if leve else [.42, .32, .22, .13, .066], .003, "linho", dict(li, base=li["base"] * .55), [], 1, nome="meia")
    return {"sapato_E": b, "sapato_D": b.espelhar(c.ossos), "meia_E": me, "meia_D": me.espelhar(c.ossos)}
