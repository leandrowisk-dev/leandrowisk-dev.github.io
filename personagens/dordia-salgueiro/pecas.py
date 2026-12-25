"""As peças da Dórdia, de dentro para fora: chama os módulos comuns com as medidas dela. O véu está em veu.py."""
import numpy as np

import props as PR
from comum import acabamento as AC, avental as AE, bocas as BO, cabeca_pano as CP, corpo as C, malha as M, mechas as K, rosto as RO, roupa as R, saia_perna as SP
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
ZC, CY = .975, -.055                         # cinto; eixo do tronco (ela é magra e leva o peito à frente)
Z_BARRA = .110
Z_EM = 1.090                                 # onde o tronco em grade emenda na casca dos ombros
X_OM = .206                                  # costura do ombro
X_PUNHO = .572                               # boca da manga, 17 antes do punho
N_PREGAS = 10
Z1 = .860                                    # pivôs da saia
Z_OLHO, Z_BOCA, Z_QUEIXO, X_OLHO = 1.4870, 1.4255, 1.388, .0295
FUNDO_PALMA = .012                           # a origem do prato fica 12 dentro da carne da palma

MACROS = {"cupsize": .30, "firmness": .35}
# o pescoço do design saía de manequim e o rosto, de moça: aqui o pescoço é o normal dela e a cara tem os 48 anos
ALVOS = {"neck/neck-scale-vert-incr": 0., "neck/neck-scale-horiz-decr": .10, "neck/neck-double-incr": .20, "head/head-age-incr": .95, "head/head-rectangular": .15, "head/head-oval": .30, "torso/measure-bust-circ-decr": .55,
         "torso/measure-waist-circ-incr": .35, "chin/chin-bones-decr": .20, "mouth/mouth-laugh-lines-in": .70, "eyebrows/eyebrows-trans-down": .20,
         **{k.format(s): v for s in "lr" for k, v in {"cheek/{}-cheek-trans-down": .45, "cheek/{}-cheek-volume-decr": .30, "eyes/{}-eye-bag-incr": .65, "eyes/{}-eye-corner1-down": .35}.items()}}

SAIA = ["sec_saia_FE", "sec_saia_FD", "sec_saia_F", "sec_saia_T"]
NOMES = ["sec_prato", "sec_chama", "sec_colar", "sec_veu_T1", "sec_veu_T2", "sec_veu_E", "sec_veu_D"] + SAIA
VOLTA = {"sec_prato": {"LeftHand": 1}, "sec_chama": {"LeftHand": 1}, "sec_colar": {"Spine2": 1}, "sec_veu_T1": {"Spine2": 1}, "sec_veu_T2": {"Spine2": 1},
         "sec_veu_E": {"Spine2": .45, "LeftArm": .55}, "sec_veu_D": {"Spine2": .45, "RightArm": .55},
         "sec_saia_FE": {"LeftUpLeg": .65, "Hips": .35}, "sec_saia_FD": {"RightUpLeg": .65, "Hips": .35}, "sec_saia_F": {"LeftUpLeg": .25, "RightUpLeg": .25, "Hips": .5},
         "sec_saia_T": {"LeftUpLeg": .2, "RightUpLeg": .2, "Hips": .6}}
VEU = {"sec_veu_T1": (0, .070, 1.150), "sec_veu_T2": (0, .150, .780), "sec_veu_E": (.255, -.030, 1.130), "sec_veu_D": (-.255, -.030, 1.130)}


def matriz_prato(c):
    """O prato colado à palma na T-pose: a palma olha para baixo, e o prato com ela. Com a palma para cima ele fica de pé."""
    A = np.eye(4)
    A[:3, 0], A[:3, 1], A[:3, 2] = (0, -1, 0), (-1, 0, 0), (0, 0, -1)
    A[:3, 3] = palma(c, "Left", -FUNDO_PALMA)
    return A


def ossos(c):
    A = matriz_prato(c)
    p = A[:3, 3]
    ch = (A @ np.r_[np.array(PR.PIVO_CHAMA) / 1000, 1])[:3]
    v = {k: np.array(x) for k, x in VEU.items()}
    dz = np.array([0, 0, .30])
    return [("sec_prato", "LeftHand", p, p + A[:3, 1] * -.08, A[:3, 2]), ("sec_chama", "sec_prato", ch, ch + A[:3, 2] * .05, None), ("sec_colar", "Spine2", np.array(PR.PIVO_COLAR) / 1000, (0, -.150, 1.150), None),
            ("sec_veu_T1", "Spine2", v["sec_veu_T1"], v["sec_veu_T2"], None), ("sec_veu_T2", "sec_veu_T1", v["sec_veu_T2"], (0, .19, .450), None),
            ("sec_veu_E", "Spine2", v["sec_veu_E"], v["sec_veu_E"] - dz, None), ("sec_veu_D", "Spine2", v["sec_veu_D"], v["sec_veu_D"] - dz, None),
            ("sec_saia_FE", "Hips", (.095, -.170, Z1), (.130, -.270, Z_BARRA), None), ("sec_saia_FD", "Hips", (-.095, -.170, Z1), (-.130, -.270, Z_BARRA), None),
            ("sec_saia_F", "Hips", (0, -.180, Z1), (0, -.300, Z_BARRA), None), ("sec_saia_T", "Hips", (0, .060, Z1), (0, .200, Z_BARRA), None)]


def cores(c, k, pre=""):
    """base, vale, crista, avesso de `cores_pintadas`; `pre` escolhe a variante (lista, cordel, matraca)."""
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
    """Do cinto à barra: `saia_perna.pesos_centro`, com a coluna do meio que cai entre as pernas."""
    h = liso(ZC - .005, .905, V[:, 2])[:, None]
    W = pesos_tronco(c, V * [1, 1, 0] + [0, 0, ZC])
    return W * (1 - h) + h * SP.pesos(c, V, CY, Z1, None, centro=dict(pre="sec_saia_", largura=.090, troca=.070, lado=.160, coxa_lado=.50, coxa_atras=.36))


# ==========================================================================
# Cabeça e mãos
# ==========================================================================
def borda_veu(V):
    """Beira do véu na cabeça: 45 acima da sobrancelha na testa, desce à frente da orelha."""
    return np.interp(V[:, 1], [-.165, -.138, -.118, -.100, -.084, -.072, -.062, -.054, -.046, 0.], [1.5470, 1.5470, 1.5400, 1.5260, 1.5020, 1.4720, 1.4400, 1.4120, 1.3850, 1.33])


def borda_cabelo(V):
    """> 0 onde há cabelo: 20 à mostra, repartido ao meio e alisado para trás."""
    x, y = V[:, 0], V[:, 1]
    z = np.interp(y, [-.165, -.138, -.120, -.106, -.094, -.084, -.076, -.066, -.050, 0.], [1.5270, 1.5270, 1.5160, 1.4980, 1.4760, 1.4560, 1.4420, 1.4300, 1.4200, 1.40])
    fr = liso(-.095, -.125, y)
    return V[:, 2] - z - (.009 * np.exp(-(x / .010) ** 2) - .007 * liso(.012, .050, abs(x))) * fr + .0012 * np.sin(x * 150 + .6) * fr


def gola_de(c, leve=False):
    return CP.Gola(c, 1.300, 1.340, .012, .0065, .0016, -.030, fundo=.045, colunas=14 if leve else 24, lado=.016)


def _peso_gola(c, gola):
    """Um peso por coluna da gola, já com 4 ossos: tira, lábio, avesso e borda do vestido andam juntos em qualquer pose."""
    th, r = gola.th, gola._r0
    W = C.pesos_da_pele(c, np.c_[np.sin(th) * r, gola.cy - np.cos(th) * r, gola.base(th) + .006], 24)
    W = (np.roll(W, 1, 0) + 2 * W + np.roll(W, -1, 0)) / 4
    W[W < np.sort(W, 1)[:, -4][:, None]] = 0
    return W / W.sum(1, keepdims=True)


def sob_o_veu(V):
    """O couro cabeludo e a orelha cobertos entram: na malha reduzida furavam o pano."""
    a = V[:, 2] - borda_veu(V)
    k = .007 * liso(.006, .022, a) * (V[:, 2] > 1.40)
    k = np.maximum(k, .0035 * liso(.003, .010, borda_cabelo(V)) * liso(-.070, -.095, V[:, 1]) * (V[:, 2] > 1.45))
    q = V - unit(V - np.array([0, -.045, 1.480])) * k[:, None]
    o = liso(.070, .078, abs(V[:, 0])) * liso(1.40, 1.42, V[:, 2]) * liso(1.53, 1.51, V[:, 2]) * liso(-.10, -.085, V[:, 1])      # a orelha encosta ao crânio
    q[:, 0] = np.sign(q[:, 0]) * (abs(q[:, 0]) * (1 - o) + np.minimum(abs(q[:, 0]), .070 + .15 * np.maximum(abs(q[:, 0]) - .070, 0)) * o)
    return q


OLHO_DENSO = (.64, .34)                      # malha a mais nas pálpebras


def pele(c, leve, gola):
    p = c.paleta["pele"]
    base, vale, claro, oli = (lin(p[k]) for k in ("base", "vale", "crista", "olheira"))
    quei = base * .86 + vale * .12
    olho = lambda V: np.exp(-(np.linalg.norm((np.abs(V) * [1, 0, 1] + V * [0, 1, 0] - [X_OLHO, -.130, Z_OLHO]) * [1, .5, 1.5], axis=1) / .020) ** 4)  # noqa: E731
    cab, _ = C.cabeca(c, 720 if leve else 2300, 1.235, ajuste=lambda V: sob_o_veu(gola.recuar(V)), esconder=lambda V: liso(.008, .024, V[:, 2] - borda_veu(V)) - OLHO_DENSO[bool(leve)] * olho(V))
    alto = cab.V[:, 2] - borda_veu(cab.V)
    cab = cab.filtra(~((alto[np.maximum(cab.F, 0)] > .020) & (cab.V[np.maximum(cab.F, 0), 2] > 1.43)).all(1))
    ce = cab.centros()
    gola.decote(ce)
    fora = np.hypot(ce[:, 0], ce[:, 1] - gola.cy) > np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi) - .002
    cab = cab.filtra((ce[:, 2] > gola.labio_z(ce) - gola.fundo - .012) & (abs(ce[:, 0]) < .115) & ~(fora & (ce[:, 2] < gola.labio_z(ce) + (-.030 if leve else .006))))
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
    boca = boca[(abs(q[:, 0]) < .030) & (abs(q[:, 2] - Z_BOCA) < .010) & (q[:, 1] < -.120)]
    cab.V[boca, 2] = Z_BOCA - .0005 + (cab.V[boca, 2] - Z_BOCA) * (.25 if leve else .08)
    if leve:
        M.tampar(cab, .15, .06, base, lambda q: abs(q[:, 2].mean() - Z_BOCA) > .012 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base
    pinta = AC.mulher(RO.pintar(base, quei, vale, z_olho=Z_OLHO, z_boca=Z_BOCA, z_queixo=Z_QUEIXO, x_olho=X_OLHO, velho=.85, semente=6, x_boca=.0245, lado_fundo=-1), lin("#96605A"), Z_BOCA, .0245, quei, Z_OLHO, X_OLHO, .55, .45)

    def tinta(P, cor):
        cor = pinta(P, cor)
        g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731
        ol = g(P[:, 2] - .10 * (abs(P[:, 0]) - X_OLHO), Z_OLHO - .0145, .0075) * g(abs(P[:, 0]), X_OLHO - .002, .015) * (P[:, 1] < -.10)
        cor = M.mistura(cor, np.tile(oli, (len(P), 1)), .55 * ol)
        cor = M.mistura(cor, np.tile(claro, (len(P), 1)), .30 * g(P[:, 2], 1.512, .016) * g(P[:, 0], 0, .035) * (P[:, 1] < -.10))
        # a sombra que o véu e a cara fazem no pescoço
        return cor * (1 - .34 * liso(1.392, 1.372, P[:, 2]) * liso(-.075, -.050, -abs(P[:, 0])) - .20 * liso(1.400, 1.386, P[:, 2]))[:, None]
    cab.tinta = tinta
    c.rosto_bvh = cab.bvh()
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#A0968A", "iris": c.paleta["olhos"]["base"], "pupila": "#0E0A08"})
    out["olho_E"], out["olho_D"] = (AC.olho_ao_canto(out[k]) for k in ("olho_E", "olho_D"))
    m, _ = C.mao_antebraco(c, "Left", 230 if leve else 1060, X_PUNHO - (.012 if leve else .024))
    m.cor[:] = base
    nos = [c.junta[f"LeftHand{d}{i}"] for d in ("Index", "Middle", "Ring", "Pinky") for i in (1, 2, 3)]
    zc = c.junta["LeftHand"][2]
    cera = lin(c.paleta["cera"]["base"])

    def mao(P, cor):
        """Palma mais clara, nós e dobras dos dedos mais escuros."""
        n_ = len(P)
        n = sum(np.exp(-(np.linalg.norm(P - q, axis=1) / .0090) ** 2) for q in nos)
        pal = liso(zc - .004, zc - .016, P[:, 2])
        cor = M.mistura(np.tile(base, (n_, 1)), np.tile(claro, (n_, 1)), .45 * pal)
        cor = M.mistura(cor, np.tile(vale, (n_, 1)), .45 * np.clip(n, 0, 1) * (1 - .4 * pal))
        q = np.exp(-(np.linalg.norm((P - nos[1] - [.006, -.004, .006]) * [1, 1.6, 1], axis=1) / .0055) ** 4) * (1 - pal) + np.exp(-(np.linalg.norm((P - nos[3] - [-.012, .002, .008]) * [1, 1.4, 1], axis=1) / .0045) ** 4) * (1 - pal)
        return M.mistura(cor, np.tile(cera, (n_, 1)), .8 * np.clip(q, 0, 1))
    m.tinta = mao
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    return out


def pelos(c, leve):
    """Dois bandós a ficar cinza, da risca do meio para dentro do véu, e a sobrancelha reta."""
    p = c.paleta["cabelo"]
    b, pt, ra = (lin(p[k]) for k in ("base", "ponta", "raiz"))
    a = sob_o_veu(c.alta.V)
    campo = lambda V: np.minimum(borda_cabelo(V), borda_veu(V) + (.016 if leve else .022) - V[:, 2])  # noqa: E731
    risca = lambda V: np.exp(-((V[:, 0] - .001) / .0032) ** 2) * liso(-.09, -.12, V[:, 1])  # noqa: E731
    cal, _ = K.calota(c, campo, lambda V: .0080 + .0050 * liso(.030, .060, abs(V[:, 0])) * liso(-.045, -.07, V[:, 1]) - .0055 * risca(V), "cabelo", b, 80 if leve else 300, telha=(.014, .11, .5, .0022, 6), voltas=2, alisar=2, sombra=.40, V=a)
    ru = M.Ruido(5, .010, 2)

    def tinta(P, cor):
        """Fios que nascem na risca e correm para trás: um em três é cinza."""
        x, y, z = P.T
        u = z + .55 * abs(x) * (abs(x) < .07) - .35 * (y + .10)
        f = np.sin(u / .0019 * 2 * np.pi + 1.4 * ru(P))
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(ra, (len(P), 1)), .65 * (.5 - .5 * f) ** 2)
        cor = M.mistura(cor, np.tile(pt, (len(P), 1)), .6 * (np.sin(u / .0113 * 2 * np.pi + ru(P * 2)) > .30))
        return cor * (1 - .55 * risca(P))[:, None], .0006 * f
    cal.tinta = tinta
    so = K.sobrancelhas(c.rosto_bvh, .0125, .0500, lambda u: 1.5020 + .0022 * np.sin(np.pi * (.10 + .75 * u)) - .0030 * u, .0052, (.0006, .0010), b * .80, 4 if leve else 9, y=-.26)
    T = so.tris()[0]
    for _ in range(3):                                       # onde a pele ainda passa pela fita, a fita sai
        for w in ((1, 1, 1), (1, 1, 0), (0, 1, 1), (1, 0, 1)):
            for t in T:
                q = (np.array(w)[:, None] * so.V[t]).sum(0) / sum(w)
                h = c.rosto_bvh.ray_cast(M.Vector((q[0], -.26, q[2])), M.Vector((0, 1, 0)), .3)[0]
                if h is not None and q[1] > h[1] - .0004:
                    so.V[t, 1] -= q[1] - h[1] + .0005
    cal.W, so.W = C.pesos_da_pele(c, cal.V, 8), c.w(len(so.V), Head=1)
    return {"cabelo": cal, "sobrancelha": so}


# ==========================================================================
# Vestido, cinto e sapatos
# ==========================================================================
def roupa(c, leve, gola):
    bu = cores(c, "burel")
    po = lin(c.paleta["linho"]["po"]) * .62
    o, alto = {}, {}
    rb = AE.Anel(c.parte("tronco_pernas"), .20, 1.20, CY, nz=64, nt=96)
    rcin = lambda a: rb(a, np.full(np.shape(a), ZC)) + .0065  # noqa: E731   (o cinto aperta 6)
    zb = lambda a: Z_BARRA + .004 * np.sin(2 * np.asarray(a) + 1) + .003 * np.sin(5 * np.asarray(a))  # noqa: E731
    rq = AE.Anel(c.parte("tronco_pernas"), .10, 1.06, CY, nz=48, nt=72)
    rq.pendurar(.96)
    fr_tr = lambda a: np.cos(np.asarray(a)) ** 2  # noqa: E731
    sa = R.Saia(ZC, zb, rcin, (.320, .280, CY + .015), N_PREGAS, .046, semente=11, centro=(0, CY), nasce=.28, irregular=.40, perna=lambda a, z: np.minimum(rq(a, np.maximum(z, .60)), .24), folga_perna=.016,
                calma=lambda a, t: .74 + .26 * fr_tr(a), expoente=.70)
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (Z_EM - .05), X_OM + .03 - abs(V[:, 0])), 1.40 - V[:, 2])  # noqa: E731

    def campo(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .135
        d = np.minimum(np.minimum(V[:, 2] - Z_EM, X_OM - abs(V[:, 0])), 1.40 - V[:, 2])
        return np.minimum(d, np.where(perto, gola.decote(V, -.001), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    fg = lambda V: .0070 + .0090 * liso(1.245, 1.160, V[:, 2]) * liso(.18, .13, abs(V[:, 0]))  # noqa: E731
    t = R.casca_pano(c, dentro, fg, "burel", bu["base"], voltas=26, campo=campo, nome="vestido_corpo")
    t.W = C.pesos_da_pele(c, t.V, 50)
    k = liso(Z_EM + .075, Z_EM + .004, t.V[:, 2])[:, None]
    t.W = t.W * (1 - k) + pesos_tronco(c, t.V) * k
    an = AE.Anel([t], Z_EM + .0005, Z_EM + .030, CY, nz=5, nt=96)
    rt = lambda a: an(a, np.full(np.shape(a), Z_EM + .002))  # noqa: E731

    def rugas(P):
        """Fios do ombro à axila e ao peito; queda larga das espáduas."""
        x, y, z = P.T
        h = np.zeros(len(x))
        for s, x0, z0, dx, dz, w, f in ((1, .130, 1.240, -.62, -.78, .010, 1.), (-1, .132, 1.236, -.70, -.71, .010, .9), (1, .100, 1.256, -.40, -.92, .012, .6), (-1, .098, 1.256, -.35, -.93, .011, .7), (1, .150, 1.220, -.80, -.60, .010, .8), (-1, .150, 1.222, -.82, -.57, .010, .7)):
            u, v = (s * x - x0) * dx + (z - z0) * dz, -(s * x - x0) * dz + (z - z0) * dx
            v = v + .7 * u * u
            h += f * np.where(y < CY, 1., .75) * (np.exp(-(v / w) ** 2) - .85 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.03, .03, u) * liso(.22, .08, u)
        return h

    def tinta(P, _c):
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        h = rugas(P)
        fase, _ = sa._fase(a, 0 * a)
        pr = (R.onda(fase) - .62) * liso(1.13, 1.03, z)
        cor = R._cor_prega(np.clip(h + 1.6 * pr, -1, 1), bu)
        perto = np.hypot(x, y - gola.cy) < .135
        so = np.exp(-((gola.decote(P, -.001) - .009) / .0016) ** 2) * perto
        co_ = np.exp(-((abs(x) - X_OM + .001) / .0016) ** 2)
        pes = np.exp(-(x / .0012) ** 2) * (y < CY) * liso(1.17, 1.19, z)      # abertura do peito, cosida até meio
        return cor * (1 - .26 * so - .30 * co_ - .45 * pes)[:, None], .0042 * np.clip(h, -1, 1) - .0010 * so - .0012 * co_ - .0012 * pes
    t.V += t.normais(2) * (np.clip(rugas(t.V), -.9, 1.1) * .0070 * liso(Z_EM, Z_EM + .03, t.V[:, 2]))[:, None]
    a0, _ = sa.colunas(3 if leve else 4)
    nc = len(a0)
    fase, _ = sa._fase(a0, 0 * a0)
    on = R.onda(fase) - .60
    sobra = .60 + .40 * fr_tr(a0)
    zp = ZC + .006 - .008 * on
    rc, r_t = rcin(a0), rt(a0)
    P_, Hh = [], []
    for q in (0., .30, .56, .78, .92) if not leve else (0., .55, .93):
        z = Z_EM + (zp + .024 - Z_EM) * q
        r = r_t
        if q:
            r = np.maximum(r_t - .34 * np.maximum(r_t - (rc + .016 * sobra), 0) * liso(.1, .9, q), rc + .016 * sobra * liso(.15, .95, q))
            r = np.maximum(r, rb(a0, z) + .010)
        amp = .0125 * liso(.35, .95, q)
        P_.append((r + amp * on, z)), Hh.append(np.clip(on * 2.2 * liso(.30, .9, q), -1, 1))
    ru_, zu = P_[-1]
    for dr, dz, kk in ((-.002, -.010, 1.), (-.008, -.016, .6)) if not leve else ((-.004, -.013, .8),):
        P_.append((np.maximum(ru_ + dr, rc + .003), zu + dz)), Hh.append(np.clip(on * 2 * kk, -1, 1) - (1 - kk) * .8)
    P_.append((rc - .0010, np.full(nc, ZC + .006))), Hh.append(-np.ones(nc))
    G = np.array([np.c_[np.sin(a0) * r, CY - np.cos(a0) * r, np.broadcast_to(z, nc)] for r, z in P_])
    g = M.grade(G, "burel", R._cor_prega(np.array(Hh), bu), fechada=True, nome="vestido_cintura")
    ce = g.centros()
    if (np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])[:nc] * unit((ce - [0, CY, 0]) * [1, 1, 0])[:nc]).sum() < 0:
        g.inverter()
    g.W = pesos_tronco(c, g.V)

    def tinta_g(P, _c):
        cor, rel = tinta(P, _c)
        return M.mistura(cor, np.tile(bu["vale"], (len(P), 1)), .60 * liso(ZC + .030, ZC + .012, P[:, 2])), rel
    g.tinta = tinta_g
    tl = M.reduzir(t, 210 if leve else 760, .30 + .30 * liso(.11, .17, abs(t.V[:, 0])) + .30 * liso(Z_EM + .03, Z_EM, t.V[:, 2]), uv=False)
    BO.emendar(tl, g, nc, 0, (0, CY), Z_EM)
    if leve:                                                 # o anel de baixo entra por trás do de cima: sem fio de luz entre pontos desencontrados
        g.V[:nc] += -g.Nc[:nc] * [1, 1, 0] * .0025 + [0, 0, .009]
    _decote(c, tl, gola)
    for lado, s in (("Left", 1), ("Right", 2)):
        mg, nm = _manga(c, lado, s, leve, bu)
        R.costurar(tl, mg, nm, c.junta[lado + "Arm"])
        k = "ED"[s - 1]
        o["manga_" + k], o["manga_boca_" + k] = mg, BO.labio(mg, nm, -1, .0028, .022, "burel__avesso", bu["avesso"] * 1.3, .001)
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > CY + .02).astype(int))
    t.tinta = tl.tinta = tinta
    o["vestido_corpo"], o["vestido_cintura"], alto["vestido"] = tl, g, t
    g_ = o["gola"] = gola.malha("burel", bu["base"] * 1.05, leve=leve, desce=.030)
    g_.W[:] = np.tile(_peso_gola(c, gola), (len(g_.V) // len(gola.th), 1))
    # ---- saia ----
    fo, de = R.malha_saia(sa, 3 if leve else 5, 7 if leve else 16, "burel", "burel__avesso", bu, virada=.014, dentro=.16, esp=.006 if leve else .0035, nome="vestido_saia")
    ha = AC.tabela_da_prega(sa, Z_BARRA - .01, ZC)

    def tinta_s(P, _c):
        """Vale escuro, crista clara; pó da estrada nos 70 da barra, em dente irregular."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        h = ha(a, z)
        cor = R._cor_prega(np.clip(h * 1.25, -1, 1), bu)
        d = z - zb(a)
        n = .060 + .014 * np.sin(5 * a + 1) * np.sin(13 * a) + .006 * np.sin(41 * a + 2)
        cor = M.mistura(cor, np.tile(po, (len(x), 1)), np.clip(liso(n + .012, n * .2, d) * (.70 + .20 * np.clip(h, -1, 1)), 0, 1))
        fz = R.onda(a * 34 / (2 * np.pi) + .3 * np.sin(5 * a)) - .70
        k2 = fz * liso(ZC - .075, ZC - .02, z)
        ps = np.exp(-((d - .0145) / .0016) ** 2)
        return cor * ((1 - .28 * np.clip(-k2, 0, 1)) * (1 - .24 * ps) * (1 - .45 * liso(ZC - .034, ZC - .012, z)))[:, None], .0026 * k2 - .0009 * ps
    fo.tinta = tinta_s
    for m in (fo, de):
        m.W = pesos_saia(c, m.V)
    o["vestido_saia"], o["saia_avesso"], alto["saia"] = fo, de, fo
    o["cinto"] = _cinto(c, sa, rcin, leve)
    c.saia, c.rcin = sa, rcin
    o.update(_sapatos(c, leve))
    return o, alto


def _decote(c, t, gola):
    """A borda do decote vai toda para a tira da gola: nem fresta nem ombro à vista entre as duas."""
    from scipy.spatial import cKDTree
    ct = max((k for k in M.contornos(t) if t.V[k][:, 2].mean() > 1.26 and np.ptp(t.V[k][:, 0]) < .30 and abs(t.V[k][:, 0].mean()) < .04), key=len)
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
    T = t.tris()[0]
    n = np.cross(t.V[T[:, 1]] - t.V[T[:, 0]], t.V[T[:, 2]] - t.V[T[:, 0]])
    x = t.V[T].mean(1) - [0, gola.cy, 1.22]
    perto = cKDTree(Q).query(t.V[T].mean(1))[0] < .05
    print("decote: triângulos virados", int(((n * x).sum(1) < 0)[perto].sum()), flush=True)


def _manga(c, lado, s, leve, bu):
    """Justa até o punho, com rugas curtas no cotovelo e no punho."""
    e = c.junta["LeftForeArm"][0]
    dob = [(e - .034, .85, .010, .012, 2.6 + s), (e, 1.10, .011, -.011, .5 + s), (e + .034, .85, .010, .011, 3.4 - s), (X_PUNHO - .060, .8, .009, .008, 2.0 + s), (X_PUNHO - .034, .7, .008, -.007, .4 * s), (.270, .6, .016, .013, 3.3)]
    xs = [X_OM - .020, X_OM, .235, .270, .310, e - .044, e - .029, e - .014, e + .001, e + .016, e + .031, e + .046, .465, .500, .520, .540, .556, X_PUNHO] if not leve else [X_OM - .018, X_OM + .002, .285, e - .028, e + .008, e + .045, .490, X_PUNHO]
    nm = 7 if leve else 13
    fg = lambda X: .0060 + .0040 * liso(X_OM, .260, X) - .0052 * liso(.46, .54, X)  # noqa: E731
    g = R.manga(c, lado, xs[0], xs[-1], nm, np.array(xs), fg, dob if not leve else dob[:3], "burel", bu, s)
    f0 = g.tinta

    def tinta(P, cor):
        if f0 is not None:
            cor, rel = f0(P, cor)
        else:
            rel = np.zeros(len(P))
        x_ = abs(P[:, 0])
        cot = np.exp(-(np.linalg.norm((P * [np.sign(P[0, 0] or 1), 1, 1] - [e, c.junta["LeftForeArm"][1] + .03, c.junta["LeftForeArm"][2]]) * [.7, 1, 1], axis=1) / .030) ** 2)
        cor = M.mistura(cor, np.tile(bu["crista"], (len(P), 1)), .45 * cot)      # cotovelo gasto
        fio = np.exp(-((x_ - X_PUNHO + .010) / .0014) ** 2)
        return cor * (1 - .30 * fio)[:, None], rel - .0008 * fio
    g.tinta = tinta
    return g, nm


def _cinto(c, sa, rcin, leve):
    """Tira de couro de 24, sem ferro, atada à esquerda; duas pontas curtas."""
    d = c.paleta["couro"]
    co = dict(base=lin(d["base"]), vale=lin(d["vinco"]), crista=lin(d["quina"]))
    raio = lambda a, z: rcin(a) + .0012  # noqa: E731
    ps = [R.cinto(raio, ZC, .024, .0032, "couro", co["base"], 12 if leve else 24, (0, CY), ondula=.0012, leve=leve)]
    th0 = np.radians(38.)
    dr = lambda a: np.array([np.sin(a), -np.cos(a), 0.])  # noqa: E731
    p0 = np.array([0, CY, ZC]) + dr(th0) * (float(rcin(np.array([th0]))[0]) + .0055)
    ps.append(AE.no_pano(p0, dr(th0), (0, 0, 1), (.030, .028, .014), "couro", co, voltas=2, leve=True, nome="cinto_no"))
    for s, L in ((1, .120), (-1, .085)):
        n = 2 if leve else 5
        q = np.linspace(0, 1, n)
        aa = th0 + s * (.045 + .07 * q)
        zz = ZC - .010 - L * q
        P_, _ = sa(aa, (ZC - zz) / (ZC - Z_BARRA))
        dd = np.array([dr(x) for x in aa])
        r = np.maximum.accumulate((P_ - [0, CY, 0])[:, 0] * dd[:, 0] + (P_ - [0, CY, 0])[:, 1] * dd[:, 1]) + .008
        Q = np.c_[dd[:, 0] * r, CY + dd[:, 1] * r, zz]
        Q[0] = p0 + [s * .006, 0, -.008]
        w = np.full(n, .0080)
        w[-1] = .0055
        ps.append(M.varrer(Q, np.array([[(-x, -.0014), (-x, .0016), (x, .0016), (x, -.0014)] for x in w]), dd, "couro", co["base"] * .92))
    m = M.juntar(ps, "cinto")
    k = liso(ZC - .016, ZC - .045, m.V[:, 2])[:, None]
    m.W = pesos_tronco(c, m.V * [1, 1, 0] + [0, 0, ZC]) * (1 - k) + pesos_saia(c, m.V) * k
    return m


def _sapatos(c, leve):
    """Fechados, de cano 75, com uma tira e nó no peito do pé; bico raspado e sola gasta."""
    d = c.paleta["couro"]
    ba, qu, vi = (lin(d[k]) for k in ("base", "quina", "vinco"))
    to = c.junta["LeftFoot"]
    vs = [((to[0], -.120, .046), (0, .92, .38), .006, .0018, .045), ((to[0], -.085, .066), (0, .75, .66), .006, .0016, .045)]
    b, alta = R.calcado(c, "Left", .078, .005, .006, "couro", ba, 90 if leve else 320, 20 if leve else 60, vincos=vs, boca=lambda V: np.interp(V[:, 1], [to[1] - .085, to[1] - .05, to[1], to[1] + .05], [.066, .072, .075, .080]), larg_sola=.003)
    y0 = b.V[:, 1].min()
    po = lin(c.paleta["linho"]["po"]) * .7

    def tinta(P, cor):
        z = P[:, 2]
        cor = np.tile(ba, (len(P), 1))
        for p, n, l_, _, ext in vs:
            q = (P - np.asarray(p)) @ (np.asarray(n) / np.linalg.norm(n))
            cor = M.mistura(cor, np.tile(vi, (len(P), 1)), .6 * np.exp(-(q / .003) ** 2) * (abs(P[:, 0] - p[0]) < ext) * (z > .02))
        cor = M.mistura(cor, np.tile(qu, (len(P), 1)), .65 * liso(y0 + .05, y0 + .004, P[:, 1]) * (z > .012) + .35 * liso(.066, .074, z))
        cor = M.mistura(cor, np.tile(po, (len(P), 1)), .40 * liso(.036, .008, z))
        return cor * (1 - .5 * np.exp(-((z - .0075) / .0020) ** 2))[:, None]
    b.tinta = tinta
    o = {"sapato_E": b}
    # a tira: do lado de fora ao de dentro, por cima do peito do pé
    bv = alta.bvh()
    L = []
    for f in np.linspace(-78, 78, 5 if leve else 9):
        a = np.radians(f)
        dv = np.array([np.sin(a), -.20 * np.cos(a), np.cos(a)])
        r = M.mais_longe(bv, (to[0], -.100, .028), dv / np.linalg.norm(dv), .12)
        if not np.isfinite(r):
            continue
        L.append(np.r_[np.array([to[0], -.100, .028]) + dv / np.linalg.norm(dv) * (r + (.004 if leve else .0022)), dv / np.linalg.norm(dv)])
    L = np.array(L)
    ti = [M.varrer(L[:, :3], [(-.0055, -.0012), (-.0045, .0024), (.0045, .0024), (.0055, -.0012)] if not leve else [(-.006, -.001), (0, .0036), (.006, -.001)], L[:, 3:], "couro", vi * 1.6)]
    k = len(L) * 3 // 4
    ti.append(R.no(L[k, :3] + L[k, 3:] * .004, L[k, 3:], .0065, "couro", ba * .85))
    T_ = M.juntar(ti, "tira")
    T_.W = C.pesos_da_pele(c, T_.V, 16, c.alta.V[:, 0] > 0)
    o["tira_E"] = T_
    o["sapato_D"], o["tira_D"] = b.espelhar(c.ossos), T_.espelhar(c.ossos)
    # canela: só aparece de baixo ou no passo; meia da lã do vestido
    bu = cores(c, "burel")
    me = R.calca(c, "Left", .42, .060, 6 if leve else 8, [.42, .24, .060] if leve else [.42, .32, .22, .13, .060], .003, "burel__avesso", dict(bu, base=bu["avesso"] * 1.25), [], 1, nome="meia")
    o["meia_E"], o["meia_D"] = me, me.espelhar(c.ossos)
    return o


# ==========================================================================
# Colar e matraca
# ==========================================================================
def colar(c, p, versao):
    """Laço comprido da nuca à barriga, por fora do vestido, a prumo a partir do peito; 150 de largura."""
    from comum import montar as MO
    b = M.juntar([M.Malha(p[k].V, p[k].F, sup="?") for k in ("vestido_corpo", "vestido_cintura", "vestido_saia", "gola", "cinto")]).bvh()
    xs = [(0., 1.352), (.034, 1.350), (.058, 1.336), (.070, 1.300), (.0745, 1.250), (.0750, 1.180), (.0750, 1.110), (.0740, 1.040), (.0660, .975), (.0500, .930), (.0260, .908), (0., .900)]
    atras = [.052, .044, .012]
    y0, L = None, []
    for i, (x, z) in enumerate(xs):
        if i < 3:
            q = np.array([-x, atras[i], z])
            pt, nn, d = M.perto(b, q)
            q = pt + nn * .0045
        else:
            h = max((M.mais_longe(b, (sx, CY, z), (0, -1, 0), .40) or 0) for sx in (-x - .010, -x, -x + .010, x - .010, x, x + .010))
            y = CY - h - (.0045 if z > 1.26 else .010)
            y0 = y if y0 is None else min(y0, y)             # a prumo: nunca volta para dentro
            q = np.array([-x, y0, z])
        L.append(q)
    e = [q * [-1, 1, 1] for q in L[1:-1]][::-1]
    laco = [tuple(1000 * q) for q in L + e]
    c.laco = np.array(laco) / 1000
    return MO.de_prop(PR.colar(versao, caminho=laco), c, None, _t(np.array(PR.PIVO_COLAR) / 1000), PR.pintor_colar)


def _t(d):
    A = np.eye(4)
    A[:3, 3] = d
    return A


def matraca(c, versao):
    """No quadril direito, com o cabo por cima do cinto; as tábuas caem encostadas à saia, no declive dela."""
    from comum import montar as MO
    a = np.radians(-70.)
    d = np.array([np.sin(a), -np.cos(a), 0])
    r = float(c.rcin(np.array([a]))[0]) + .0055
    b = c.pecas["vestido_saia"].bvh()
    raio = lambda z: M.mais_longe(b, (0, CY, z), d, .6)  # noqa: E731
    k = np.arctan2(max(raio(ZC - x) - r for x in (.10, .16, .22, .27)) + .003, .20)
    q = np.array([0, CY, ZC]) + d * r
    mt = np.array(PR.matriz_matraca(cinto_mm=tuple(q * 1000), para_fora=tuple(d), tomba=3.))
    e = np.cross(d, [0, 0, -1.])                             # a ponta de baixo sai para fora com a saia
    R_ = _roda(e, k)
    if (R_ @ np.array([0, 0, -1.])) @ d < 0:
        R_ = _roda(e, -k)
    mt[:3, :3] = R_ @ mt[:3, :3]
    print("matraca: declive", round(float(np.degrees(k)), 1), flush=True)
    o = MO.de_prop(PR.matraca(versao), c, "Hips", mt, PR.pintor_matraca)
    # as laçadas ficam no cinto; as tábuas vão inteiras com a saia onde encostam, senão entram nela quando a coxa sobe
    s = c.pecas["vestido_saia"]
    d_ = np.linalg.norm(s.V - (mt @ np.r_[0, 0, -.17, 1])[:3], axis=1)
    w = s.W[np.argsort(d_)[:6]].mean(0)
    w[np.argsort(w)[:-4]] = 0
    k_ = M.liso(ZC - .035, ZC - .075, o.V[:, 2])[:, None]
    q_ = o.W * (1 - k_) + w / w.sum() * k_
    o.W = q_
    print("matraca: pesos", {c.ossos[i].split(":")[-1]: round(float(w[i] / w.sum()), 2) for i in np.argsort(-w)[:4]}, flush=True)
    return o


def _roda(e, a):
    K = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
