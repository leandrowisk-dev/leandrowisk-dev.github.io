"""As peças da Senhorinha, de dentro para fora: chama os módulos comuns com as medidas dela. O lenço de ombros está em lenco.py.
Medidas em metros."""
import numpy as np

import props as PR
from comum import acabamento as AC, avental as AE, bocas as BO, cabeca_pano as CP, corpo as C, malha as M, mechas as K, rosto as RO, roupa as R, saia_perna as SP
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
ZC, CY = 1.025, -.054                        # cinto; eixo do tronco
ZS = ZC - .018                               # onde a saia nasce, atrás do cinto
Z_BARRA = .098
Z_EM = 1.062                                 # onde o franzido da cintura emenda na casca do tronco: por baixo do lenço
X_OM = .238                                  # costura do ombro
X_ROLO, ALT_ROLO = .566, .088                # fim da manga arregaçada; altura do rolo
X_PELE = .500                                # onde começa o antebraço que se vê
N_PREGAS = 12
Z1, Z2 = .910, .500                          # pivôs da saia
Z_OLHO, Z_BOCA, Z_QUEIXO, X_OLHO = 1.5936, 1.5255, 1.488, .0300
RAIO_VARA = .0225
BOLSA = (.020, 1.235)

MACROS = {"weight": .74, "cupsize": .35, "firmness": .20, "age": .80}
# os alvos do design davam uma moça magra: aqui são os 60 anos larga de ossos, de cintura cheia, pescoço curto e cara que começa a cair
ALVOS = {"torso/measure-shoulder-dist-incr": .80, "torso/torso-scale-horiz-incr": .65, "torso/measure-waist-circ-incr": 1., "torso/measure-hips-circ-incr": .40, "torso/measure-bust-circ-decr": .40,
         "neck/neck-scale-horiz-incr": .45, "neck/neck-scale-vert-decr": .35, "neck/neck-double-incr": .60, "head/head-age-incr": .85, "head/head-fat-incr": .30, "head/head-square": .28, "chin/chin-bones-decr": .30, "chin/chin-width-decr": .25,
         "head/head-scale-horiz-incr": .20, "mouth/mouth-laugh-lines-in": .55, "mouth/mouth-upperlip-volume-decr": .10, "nose/nose-scale-horiz-decr": .10, "nose/nose-scale-vert-decr": .35, "nose/nose-hump-decr": .30, "forehead/forehead-nubian-incr": .15,
         **{k.format(s): v for s in "lr" for k, v in {"cheek/{}-cheek-trans-down": .50, "cheek/{}-cheek-volume-incr": .60, "eyes/{}-eye-scale-incr": .25, "eyes/{}-eye-bag-incr": .60, "eyes/{}-eye-corner1-down": .35, "arms/{}-lowerarm-fat-incr": .40}.items()}}

SAIA = ["sec_saia_FE", "sec_saia_FD", "sec_saia_F", "sec_saia_FF", "sec_saia_T", "sec_saia_TT"]
NOMES = ["sec_arma", "sec_lenco_T"] + SAIA
VOLTA = {"sec_arma": {"RightHand": 1}, "sec_lenco_T": {"Spine2": 1},
         "sec_saia_FE": {"LeftUpLeg": .65, "Hips": .35}, "sec_saia_FD": {"RightUpLeg": .65, "Hips": .35},
         **{"sec_saia_" + k: {"LeftUpLeg": .25, "RightUpLeg": .25, "Hips": .5} for k in ("F", "FF")}, **{"sec_saia_" + k: {"LeftUpLeg": .2, "RightUpLeg": .2, "Hips": .6} for k in ("T", "TT")}}
PIVO_LENCO = (0, .100, 1.050)


def matriz_vara(c):
    """A aguilhada na palma direita da T-pose, deitada ao longo de Y, a ponteira para o lado do polegar."""
    p = palma(c, "Right", RAIO_VARA)
    A = np.eye(4)
    A[:3, 0], A[:3, 1], A[:3, 2] = (0, 0, 1), (1, 0, 0), (0, -1, 0)
    A[:3, 1] = np.cross(A[:3, 2], A[:3, 0])
    A[:3, 3] = p
    return A


def ossos(c):
    A = matriz_vara(c)
    p = A[:3, 3]
    return [("sec_arma", "RightHand", p, p + A[:3, 2] * .10, A[:3, 0]), ("sec_lenco_T", "Spine2", PIVO_LENCO, (0, .150, .820), None),
            ("sec_saia_FE", "Hips", (.105, -.160, Z1), (.150, -.260, Z_BARRA), None), ("sec_saia_FD", "Hips", (-.105, -.160, Z1), (-.150, -.260, Z_BARRA), None),
            ("sec_saia_F", "Hips", (0, -.180, Z1), (0, -.240, Z2), None), ("sec_saia_FF", "sec_saia_F", (0, -.240, Z2), (0, -.290, Z_BARRA), None),
            ("sec_saia_T", "Hips", (0, .100, Z1), (0, .200, Z2), None), ("sec_saia_TT", "sec_saia_T", (0, .200, Z2), (0, .260, Z_BARRA), None)]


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
    h = liso(ZC - .005, .955, V[:, 2])[:, None]
    W = pesos_tronco(c, V * [1, 1, 0] + [0, 0, ZC])
    return W * (1 - h) + h * SP.pesos(c, V, CY, Z1, Z2, lados=.40, centro=dict(pre="sec_saia_", largura=.110, troca=.080, atras=(.170, .100), lado=.180, coxa_lado=.45, coxa_atras=.32))


# ==========================================================================
# Cabeça e mãos
# ==========================================================================
def borda_touca(V):
    """Testa a 12 da raiz do cabelo, desce diante da orelha, cobre-a e fecha baixa na nuca."""
    return np.interp(V[:, 1], [-.175, -.132, -.108, -.092, -.082, -.073, -.060, -.030, .015, .055], [1.6480, 1.6460, 1.6380, 1.6180, 1.5760, 1.5330, 1.5180, 1.5110, 1.5030, 1.5010])


def gola_de(c, leve=False):
    return CP.Gola(c, 1.404, 1.452, .012, .0065, .0016, -.036, fundo=.045, colunas=14 if leve else 24, lado=.014)


def _peso_gola(c, gola):
    """Um peso por coluna da gola, já com 4 ossos: tira, lábio, avesso e borda do vestido andam juntos em qualquer pose."""
    th, r = gola.th, gola._r0
    W = C.pesos_da_pele(c, np.c_[np.sin(th) * r, gola.cy - np.cos(th) * r, gola.base(th) + .006], 24)
    W = (np.roll(W, 1, 0) + 2 * W + np.roll(W, -1, 0)) / 4
    W[W < np.sort(W, 1)[:, -4][:, None]] = 0
    return W / W.sum(1, keepdims=True)


def sob_a_touca(V):
    """O couro cabeludo e a orelha cobertos entram: na malha reduzida furavam o pano."""
    k = .008 * liso(.006, .022, V[:, 2] - borda_touca(V)) * (V[:, 2] > 1.49)
    q = V - unit(V - np.array([0, -.055, 1.585])) * k[:, None]
    o = liso(.072, .080, abs(V[:, 0])) * liso(1.50, 1.52, V[:, 2]) * liso(1.64, 1.62, V[:, 2]) * liso(-.105, -.09, V[:, 1])      # a orelha encosta ao crânio
    q[:, 0] = np.sign(q[:, 0]) * (abs(q[:, 0]) * (1 - o) + np.minimum(abs(q[:, 0]), .072 + .20 * np.maximum(abs(q[:, 0]) - .072, 0)) * o)
    return q


OLHO_DENSO = (.64, .34)                      # malha a mais nas pálpebras


def pele(c, leve, gola):
    p = c.paleta["pele"]
    base, vale, claro, manc = (lin(p[k]) for k in ("base", "vale", "crista", "mancha"))
    quei = base * .80 + vale * .18
    olho = lambda V: np.exp(-(np.linalg.norm((np.abs(V) * [1, 0, 1] + V * [0, 1, 0] - [X_OLHO, -.140, Z_OLHO]) * [1, .5, 1.5], axis=1) / .020) ** 4)  # noqa: E731
    cab, _ = C.cabeca(c, 700 if leve else 2300, 1.330, ajuste=lambda V: sob_a_touca(gola.recuar(V)), esconder=lambda V: liso(.008, .024, V[:, 2] - borda_touca(V)) - OLHO_DENSO[bool(leve)] * olho(V))
    alto = cab.V[:, 2] - borda_touca(cab.V)
    cab = cab.filtra(~((alto[np.maximum(cab.F, 0)] > .018) & (cab.V[np.maximum(cab.F, 0), 2] > 1.53)).all(1))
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
    pinta = AC.mulher(RO.pintar(base, quei, vale, z_olho=Z_OLHO, z_boca=Z_BOCA, z_queixo=Z_QUEIXO, x_olho=X_OLHO, velho=.80, mancha=base * .55 + manc * .45, semente=9, x_boca=.0245, lado_fundo=-1), lin("#9A6A5C"), Z_BOCA, .0245, quei, Z_OLHO, X_OLHO, .45, .35)

    def tinta(P, cor):
        cor = pinta(P, cor)
        g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731
        fr = P[:, 1] < -.115
        te = sum(g(P[:, 2] + .10 * P[:, 0] ** 2 / .03, z0, .0016) for z0 in (1.629, 1.638)) * liso(.046, .030, abs(P[:, 0])) * fr      # duas rugas fundas na testa
        cor = M.mistura(cor, np.tile(vale, (len(P), 1)), .50 * np.clip(te, 0, 1))
        # a sombra que a cara e a touca fazem no pescoço: separa a cabeça do lenço
        return cor * (1 - .36 * liso(1.496, 1.474, P[:, 2]))[:, None]
    cab.tinta = tinta
    c.rosto_bvh = cab.bvh()
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#A39A8C", "iris": c.paleta["olhos"]["base"], "pupila": "#0E0C0A"})
    out["olho_E"], out["olho_D"] = (AC.olho_ao_canto(out[k]) for k in ("olho_E", "olho_D"))
    m, _ = C.mao_antebraco(c, "Left", 216 if leve else 960, X_PELE)
    nos = [c.junta[f"LeftHand{d}{i}"] for d in ("Index", "Middle", "Ring", "Pinky") for i in (1, 2, 3)]
    jm, jh = c.junta["LeftHandMiddle1"], c.junta["LeftHand"]
    rm = M.Ruido(9, .015, 2)

    def mao(P, cor):
        """Palma mais clara; nós dos dedos, três veias e manchas de sol nas costas da mão e no antebraço queimado."""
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
        cor = M.mistura(cor, t(manc), .60 * liso(.45, .9, rm(P)) * (1 - pal))
        return cor * (1 - .15 * k)[:, None], .0009 * k
    m.tinta = mao
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    return out


def pelos(c, leve):
    """Cabelo branco penteado para dentro da touca: 12 à vista na testa, 10 nas têmporas; sobrancelha direita e rala."""
    p = c.paleta["cabelo"]
    b, pt, ra = (lin(p[k]) for k in ("base", "ponta", "raiz"))
    a = sob_a_touca(c.alta.V)

    def campo(V):
        y = V[:, 1]
        linha = np.interp(y, [-.170, -.132, -.110, -.094, -.085, -.076, -.066, -.050], [1.6350, 1.6330, 1.6240, 1.6010, 1.5640, 1.5450, 1.5500, 1.60])
        return np.minimum(V[:, 2] - linha + .0012 * np.sin(V[:, 0] * 160 + .6), borda_touca(V) + (.013 if leve else .018) - V[:, 2])
    cal, _ = K.calota(c, campo, lambda V: .0050 + 0 * V[:, 0], "cabelo", b, 44 if leve else 160, telha=(.010, .030, .5, .0020, 4), voltas=2, alisar=3, sombra=.35, V=a)
    ru = M.Ruido(5, .010, 2)

    def tinta(P, cor):
        x, y, z = P.T
        u = np.where(abs(x) > .055, z + .4 * y, x + .3 * z * np.sign(x))
        f = np.sin(u / .0022 * 2 * np.pi + 1.6 * ru(P))
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(ra, (len(P), 1)), .50 * (.5 - .5 * f))
        return M.mistura(cor, np.tile(pt, (len(P), 1)), .5 * (np.sin(u / .0097 * 6.28 + 2 * ru(P)) > .2)), .0005 * f
    cal.tinta = tinta
    so = K.sobrancelhas(c.rosto_bvh, .0120, .0510, lambda u: 1.6085 + .0026 * np.sin(np.pi * (.10 + .75 * u)) - .0040 * u, .0050, (.0004, -.0010), b * .62 + lin(c.paleta['pele']['vale']) * .25, 4 if leve else 9, y=-.27)
    cal.W, so.W = C.pesos_da_pele(c, cal.V, 8), c.w(len(so.V), Head=1)
    return {"cabelo": cal, "sobrancelha": so}


NO = np.array([.030, -.118, 1.478])          # nó da fita, à esquerda, debaixo do queixo


def touca(c, leve):
    """Linho branco justo, franzido curto na nuca; fita de 5 rente ao maxilar, com o nó 30 à esquerda."""
    co = cores(c, "branco")
    g = lambda V, c_, s_: np.exp(-(((V - np.array(c_)) / np.array(s_)) ** 2).sum(-1))  # noqa: E731

    def volume(V):
        """O cabelo preso enche a touca atrás e em cima."""
        return .005 * liso(1.65, 1.69, V[:, 2]) + .013 * g(V, (0, .055, 1.590), (.075, .055, .060)) + .003 * liso(1.56, 1.52, V[:, 2])

    def rugas(P):
        """O pano franze em leque na nuca, onde a fita o junta."""
        x, y, z = P.T
        h = np.zeros(len(x))
        for a0, w, f in ((-62, 7, .8), (-40, 7, 1.), (-19, 7, .9), (3, 7, 1.), (24, 7, .9), (45, 7, 1.), (67, 7, .8)):
            an = np.degrees(np.arctan2(x, z - 1.490))
            r = np.hypot(x, z - 1.490)
            q = (an - a0) / w
            h += f * (np.exp(-q * q) - .8 * np.exp(-((q - 1.5) / .8) ** 2)) * liso(.010, .030, r) * liso(.115, .05, r)
        for a0, w, f in ((40, 7, .7), (62, 7, .8), (86, 7, .7)):      # e de trás da orelha
            dy, dz = y + .060, z - 1.522
            r = np.hypot(dy, dz)
            q = (np.degrees(np.arctan2(dz, dy)) - a0) / w
            h += f * (np.exp(-q * q) - .8 * np.exp(-((q - 1.6) / .9) ** 2)) * liso(.012, .035, r) * liso(.110, .06, r) * liso(.035, .055, abs(x)) * (y < .02)
        return h * liso(-.02, .03, y + .4 * abs(x)) + 0 * z

    def tinta(P, _c):
        x, y, z = P.T
        h = rugas(P)
        vi = np.exp(-(x / .0014) ** 2) * liso(1.62, 1.64, z)      # vinco passado a ferro
        cor = R._cor_prega(np.clip(h, -1, 1), co)
        d = z - borda_touca(P)
        ps = np.exp(-((d - .0150) / .0013) ** 2) * (y < .03)
        cor = M.mistura(cor, np.tile(co["vale"], (len(x), 1)), .25 * liso(-.12, -.15, y) * liso(1.672, 1.655, z) + .30 * liso(1.535, 1.500, z))
        return cor * (1 - .12 * vi - .16 * ps)[:, None], .0030 * h - .0006 * vi - .0006 * ps
    ba, bo, alta, campo = CP.justo(c, borda_touca, volume, "branco", co["base"], 160 if leve else 560, barra=.014, esp=.0026, n_barra=14 if leve else 30, folga=.0050, passo_liso=30, nome="touca", peso=lambda V, b: .30 + .35 * b + .35 * liso(.02, .05, V[:, 1]) * liso(1.60, 1.54, V[:, 2]))
    for m in (alta, ba):
        m.V = m.V + m.normais(1) * (.0035 * np.clip(rugas(m.V), -.8, 1) * (0 if leve else 1))[:, None]
        m.tinta = tinta
    for m in (alta, ba, bo):                                 # a orelha vai apertada contra a cabeça: um alto manso, não uma aba
        x = abs(m.V[:, 0])
        m.V[:, 0] = np.sign(m.V[:, 0]) * np.where((x > .080) & (m.V[:, 2] < 1.64), .080 + .40 * (x - .080), x)
    o = {"touca": ba, "touca_barra": bo}
    pele_ = c.alta.filtra((c.peso("Head", "Neck")[np.maximum(c.alta.F, 0)] > .5).all(1))
    chao = M.juntar([M.Malha(m.V, m.F, sup="?") for m in (alta, pele_)]).bvh()
    guia = [(.076, -.058, 1.530), (.068, -.070, 1.506), (.048, -.094, 1.487), (.024, -.110, 1.477), (0, -.114, 1.474)]
    guia = guia + [(-x, y, z) for x, y, z in guia[-2::-1]]
    guia = [tuple(q + n_ * .002) for q, n_, _ in (M.perto(chao, np.array(g_)) for g_ in guia)]
    Q, N = AE.assentar(guia, chao, .0022, 7 if leve else 15, voltas=5, puxa=.35)
    fi = AE.correia(Q, N, .0085 if leve else .0070, .0034, "branco", co["base"] * .95, leve, tampas=False, nome="touca_fita")
    k = int(np.argmin(np.linalg.norm(Q - NO, axis=1)))
    no, nn = Q[k] + N[k] * .004, unit(N[k] + np.array([.3, -.5, 0]))
    ms = [fi, AE.no_pano(no, nn, (0, .2, 1), (.018, .015, .013), "branco", co, voltas=2, leve=True, nome="touca_no")]
    for s, L in ((1, .050), (-1, .038)):
        t = np.linspace(0, 1, 2 if leve else 4)
        P_ = np.c_[no[0] + s * (.003 + .012 * t), no[1] - .003 - .004 * np.sin(np.pi * t * .9), no[2] - .003 - L * t]
        ms.append(M.varrer(P_, [(-.0028, -.0010), (-.0028, .0014), (.0028, .0014), (.0028, -.0010)], np.tile([0, -1., 0], (len(P_), 1)), "branco", co["base"] * .92))
    f = o["touca_fita"] = M.juntar(ms, "touca_fita")
    f.W = c.w(len(f.V), Head=1)
    for m in (ba, bo):
        m.W = c.w(len(m.V), Head=1)
    return o, alta


# ==========================================================================
# Vestido
# ==========================================================================
def vestido(c, leve, gola):
    az = cores(c, "azul")
    cp = c.design["cores_pintadas"]["azul"]
    de_, te = lin(cp["desbotado"]), lin(cp["terra"])
    o, alto = {}, {}
    rb = AE.Anel(c.parte("tronco_pernas"), .20, 1.20, CY, nz=64, nt=96)
    rcin = lambda a: rb(a, np.full(np.shape(a), ZC)) + .0065  # noqa: E731   (o cinto aperta)
    zb = lambda a: Z_BARRA + .004 * np.sin(2 * np.asarray(a) + 1) + .003 * np.sin(5 * np.asarray(a))  # noqa: E731
    rq = AE.Anel(c.parte("tronco_pernas"), .10, 1.10, CY, nz=48, nt=72)
    rq.pendurar(.96)
    sa = R.Saia(ZS, zb, rcin, (.355, .302, -.012), N_PREGAS, .046, semente=7, centro=(0, CY), nasce=.30, irregular=.30, perna=lambda a, z: np.minimum(rq(a, np.maximum(z, .60)), .26), folga_perna=.018, expoente=.48)
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (Z_EM - .05), X_OM + .03 - abs(V[:, 0])), 1.52 - V[:, 2])  # noqa: E731

    def campo(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .150
        d = np.minimum(np.minimum(V[:, 2] - Z_EM, X_OM - abs(V[:, 0])), 1.52 - V[:, 2])
        return np.minimum(d, np.where(perto, gola.decote(V, -.001), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    t = R.casca_pano(c, dentro, lambda V: .0080 + .0040 * liso(1.36, 1.28, V[:, 2]), "azul", az["base"], voltas=34, campo=campo, nome="vestido_corpo")
    # reto: do peito ao cinto o pano não volta para dentro
    b = t.copia()
    b.alisar(160, .5)
    k = (liso(Z_EM, Z_EM + .03, t.V[:, 2]) * liso(1.33, 1.28, t.V[:, 2]) * liso(.215, .180, abs(t.V[:, 0])) * liso(CY + .03, CY - .02, t.V[:, 1]))[:, None]
    t.V = t.V * (1 - k) + b.V * k
    ce = t.centros()
    an = AE.Anel([t.filtra((abs(ce[:, 0]) < .200) | (ce[:, 2] < 1.18))], Z_EM - .002, 1.33, CY, nz=36, nt=72)
    an.esticar(Z_EM - .002, 1.30)
    th, rr = np.arctan2(t.V[:, 0], -(t.V[:, 1] - CY)), np.hypot(t.V[:, 0], t.V[:, 1] - CY)
    k = liso(1.300, 1.230, t.V[:, 2]) * np.maximum(liso(.205, .18, abs(t.V[:, 0])), liso(1.17, 1.13, t.V[:, 2]))
    r2 = rr + np.maximum(an(th, t.V[:, 2]) - rr, 0) * k
    t.V[:, 0], t.V[:, 1] = np.sin(th) * r2, CY - np.cos(th) * r2
    t.W = C.pesos_da_pele(c, t.V, 50)
    k = liso(Z_EM + .110, Z_EM + .004, t.V[:, 2])[:, None]
    t.W = t.W * (1 - k) + pesos_tronco(c, t.V) * k
    at = AE.Anel([t], Z_EM + .0005, Z_EM + .030, CY, nz=5, nt=96)
    rt = lambda a: at(a, np.full(np.shape(a), Z_EM + .002))  # noqa: E731

    def rugas(P):
        """Fios do ombro à axila; o resto está debaixo do lenço."""
        x, y, z = P.T
        h = np.zeros(len(x))
        for s, x0, z0, dx, dz, w, f in ((1, .150, 1.335, -.62, -.78, .011, .8), (-1, .152, 1.331, -.70, -.71, .011, .8), (1, .110, 1.350, -.30, -.95, .013, .6), (-1, .108, 1.350, -.25, -.97, .012, .6)):
            u, v = (s * x - x0) * dx + (z - z0) * dz, -(s * x - x0) * dz + (z - z0) * dx
            v = v + .7 * u * u
            h += f * (np.exp(-(v / w) ** 2) - .85 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.03, .03, u) * liso(.22, .08, u)
        return h

    def tinta(P, _c):
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        fase, _ = sa._fase(a, 0 * a)
        pr = (R.onda(fase) - .62) * liso(1.15, 1.05, z)
        cor = R._cor_prega(np.clip(rugas(P) + 1.5 * pr, -1, 1), az)
        cor = M.mistura(cor, np.tile(de_, (len(P), 1)), .35 * liso(1.36, 1.41, z))
        perto = np.hypot(x, y - gola.cy) < .150
        so = np.exp(-((gola.decote(P, -.001) - .009) / .0016) ** 2) * perto
        pes = np.exp(-(x / .0012) ** 2) * (y < CY)          # abertura do peito, cosida
        return cor * (1 - .26 * so - .40 * pes)[:, None], .0035 * np.clip(rugas(P), -1, 1) - .0010 * so - .0012 * pes
    t.V += t.normais(2) * (np.clip(rugas(t.V), -.9, 1.1) * .0050)[:, None]
    # ---- franzido entre a casca e o cinto ----
    a0, _ = sa.colunas(3 if leve else 4)
    nc = len(a0)
    fase, _ = sa._fase(a0, 0 * a0)
    on = R.onda(fase) - .60
    zp = ZC + (.023 if leve else .022)                       # o franzido acaba no topo do cinto, não lhe cai por cima
    rc, r_t = rcin(a0), rt(a0)
    P_, Hh = [(r_t, np.full(nc, Z_EM))], [0 * on]
    for q in (.45, 1.) if not leve else (1.,):
        z = Z_EM + (zp - Z_EM) * q
        r = np.maximum(r_t * (1 - q) + (rc + .008) * q, rb(a0, np.full(nc, z)) + .008)
        P_.append((r + .007 * liso(0, .9, q) * on, np.full(nc, z))), Hh.append(np.clip(on * 2.2 * q, -1, 1))
    P_.append((rc - (.0060 if leve else .0030), np.full(nc, ZC + (.012 if leve else .008)))), Hh.append(-np.ones(nc))
    G = np.array([np.c_[np.sin(a0) * r, CY - np.cos(a0) * r, z] for r, z in P_])
    g = M.grade(G, "azul", R._cor_prega(np.array(Hh), az), fechada=True, nome="vestido_cintura")
    if (np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])[:nc] * unit((g.centros() - [0, CY, 0]) * [1, 1, 0])[:nc]).sum() < 0:
        g.inverter()
    g.W = pesos_tronco(c, g.V)

    def tinta_g(P, _c):
        cor, rel = tinta(P, _c)
        return M.mistura(cor, np.tile(az["vale"], (len(P), 1)), .55 * liso(ZC + .034, ZC + .018, P[:, 2])), rel
    g.tinta = tinta_g
    tl = M.reduzir(t, 170 if leve else 640, .34 + .30 * liso(.13, .19, abs(t.V[:, 0])) + .25 * liso(Z_EM + .03, Z_EM, t.V[:, 2]) + .2 * liso(.12, .06, abs(t.V[:, 0])) * (t.V[:, 1] < CY), uv=False)
    BO.emendar(tl, g, nc, 0, (0, CY), Z_EM)
    _decote(c, tl, gola)
    for lado, s in (("Left", 1), ("Right", 2)):
        k = "ED"[s - 1]
        mg, nm = _manga(c, lado, s, leve, az, de_)
        R.costurar(tl, mg, nm, c.junta[lado + "Arm"])
        ro = R.rolo_manga(c, lado, X_ROLO, ALT_ROLO, .0165, "azul", dict(az, base=az["base"] * .94), colunas=10 if leve else 18, leve=leve, semente=s + 3)[0]
        ro.W = C.pesos_da_pele(c, ro.V, 24)                  # abaixo do cotovelo: vai com o antebraço
        o["manga_" + k], o["rolo_" + k] = mg, ro
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > CY + .02).astype(int))
    t.tinta = tl.tinta = tinta
    o["vestido_corpo"], o["vestido_cintura"], alto["vestido"] = tl, g, t
    br = cores(c, "branco")
    g_ = o["gola"] = gola.malha("branco", br["base"] * .97, leve=leve, desce=.030)
    g_.W[:] = np.tile(_peso_gola(c, gola), (len(g_.V) // len(gola.th), 1))
    # ---- saia ----
    fo, de = R.malha_saia(sa, 3 if leve else 5, 7 if leve else 15, "azul", "azul__avesso", az, virada=.016, dentro=.22, esp=.006 if leve else .0035, nome="vestido_saia")
    ha = AC.tabela_da_prega(sa, Z_BARRA - .01, ZS)
    for m in (fo, de):                                       # a boca da saia entra por trás do cinto: de cima não se vê fresta
        k = m.V[:, 2] > ZS - .002
        a = np.arctan2(m.V[k, 0], -(m.V[k, 1] - CY))
        r = np.minimum(np.hypot(m.V[k, 0], m.V[k, 1] - CY), rcin(a) + (.0005 if m is fo else -.003))
        m.V[k] = np.c_[np.sin(a) * r, CY - np.cos(a) * r, np.full(k.sum(), ZC - .008)]

    def tinta_s(P, _c):
        """Vale escuro, crista clara; joelhos desbotados; terra nos 90 da barra, em dente irregular."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        h = ha(a, z)
        cor = R._cor_prega(np.clip(h * 1.25, -1, 1), az)
        jo = sum(np.exp(-(((x - s_ * .13) / .10) ** 2 + ((z - .50) / .13) ** 2)) for s_ in (1, -1)) * (y < CY) * np.clip(h + .3, 0, 1)
        cor = M.mistura(cor, np.tile(de_, (len(x), 1)), .55 * np.clip(jo, 0, 1))
        d = z - zb(a)
        n = .074 + .016 * np.sin(5 * a + 1) * np.sin(13 * a) + .007 * np.sin(41 * a + 2)
        cor = M.mistura(cor, np.tile(te * .80, (len(x), 1)), np.clip(liso(n + .014, n * .2, d) * (.62 + .20 * np.clip(h, -1, 1)), 0, 1))
        k2 = (R.onda(a * 38 / (2 * np.pi) + .3 * np.sin(5 * a)) - .70) * liso(ZC - .070, ZC - .02, z)
        ps = np.exp(-((d - .0165) / .0016) ** 2)
        return cor * ((1 - .28 * np.clip(-k2, 0, 1)) * (1 - .24 * ps) * (1 - .45 * liso(ZC - .038, ZC - .018, z)))[:, None], .0026 * k2 - .0009 * ps
    fo.tinta = tinta_s
    for m in (fo, de):
        m.W = pesos_saia(c, m.V)
    o["vestido_saia"], o["saia_avesso"], alto["saia"] = fo, de, fo
    c.saia, c.rcin = sa, rcin
    return o, alto


def _decote(c, t, gola):
    """A borda do decote vai toda para a tira da gola: nem fresta nem ombro à vista entre as duas."""
    from scipy.spatial import cKDTree
    ct = max((k for k in M.contornos(t) if t.V[k][:, 2].mean() > 1.37 and np.ptp(t.V[k][:, 0]) < .32 and abs(t.V[k][:, 0].mean()) < .04), key=len)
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


def _manga(c, lado, s, leve, az, de_):
    """Larga, até o rolo; o cotovelo gasto."""
    e = c.junta["LeftForeArm"][0]
    fim = X_ROLO - ALT_ROLO + .012
    dob = [(e - .040, .85, .011, .013, 2.6 + s), (e, 1.10, .012, -.012, .5 + s), (.300, .6, .016, .013, 3.3), (.350, .6, .014, -.010, 1.3 + s)]
    xs = [X_OM - .020, X_OM, .268, .300, .335, .372, e - .044, e - .026, e - .008, e + .010, fim] if not leve else [X_OM - .018, X_OM + .002, .330, e - .030, e + .006, fim]
    nm = 8 if leve else 14
    g = R.manga(c, lado, xs[0], xs[-1], nm, np.array(xs), lambda X: .0085 + .0035 * liso(X_OM, .280, X), dob if not leve else dob[:2], "azul", az, s)
    j = c.junta[lado + "ForeArm"]
    sg = 1 if lado == "Left" else -1

    def tinta(P, cor):
        cot = np.exp(-(np.linalg.norm((P * [sg, 1, 1] - [e, j[1] + .035, j[2]]) * [.7, 1, 1], axis=1) / .034) ** 2)
        return M.mistura(cor, np.tile(de_, (len(P), 1)), .55 * cot)
    g.tinta = tinta
    return g, nm


def cinto(c, leve, por_cima=None):
    """Couro de 42 x 4 no z do cinto; `por_cima(a)`: raio do que ele aperta (as pontas do lenço). Nó de couro à esquerda, duas pontas curtas."""
    d = c.paleta["couro"]
    co = dict(base=lin(d["base"]), vale=lin(d["vinco"]), crista=lin(d["quina"]))
    r0 = c.rcin if por_cima is None else por_cima
    ps = [R.cinto(lambda a, z: r0(a), ZC, .042, .0040, "couro", co["base"], 16 if leve else 30, (0, CY), ondula=.0012, leve=leve)]
    dr = lambda a: np.array([np.sin(a), -np.cos(a), 0.])  # noqa: E731
    th0 = np.radians(40.)
    p0 = np.array([0, CY, ZC]) + dr(th0) * (float(r0(np.array([th0]))[0]) + .0075)
    ps.append(AE.no_pano(p0, dr(th0), (0, 0, 1), (.040, .038, .018), "couro", co, voltas=2, leve=True, nome="cinto_no"))
    for s, L in ((1, .130), (-1, .095)):
        n = 2 if leve else 5
        q = np.linspace(0, 1, n)
        aa = th0 + s * (.050 + .06 * q)
        zz = ZC - .014 - L * q
        P_, _ = c.saia(aa, np.clip((ZS - zz) / (ZS - Z_BARRA), 0, 1))
        dd = np.array([dr(x) for x in aa])
        r = np.maximum.accumulate(((P_ - [0, CY, 0])[:, :2] * dd[:, :2]).sum(1)) + .008
        Q = np.c_[dd[:, 0] * r, CY + dd[:, 1] * r, zz]
        Q[0] = p0 + [s * .008, 0, -.010]
        w = np.full(n, .0105)
        w[-1] = .0070
        ps.append(M.varrer(Q, np.array([[(-x, -.0016), (-x, .0018), (x, .0018), (x, -.0016)] for x in w]), dd, "couro", co["base"] * .92))
    m = M.juntar(ps, "cinto")
    k = liso(ZC - .024, ZC - .055, m.V[:, 2])[:, None]
    m.W = pesos_tronco(c, m.V * [1, 1, 0] + [0, 0, ZC]) * (1 - k) + pesos_saia(c, m.V) * k
    return m


# ==========================================================================
# Tamancos, bolsa e vara
# ==========================================================================
def tamancos(c, leve):
    """Couro pregado numa sola de pau de 18, bico redondo; o direito mais gasto."""
    d = c.paleta["couro"]
    ba, qu, vi = (lin(d[k]) for k in ("base", "quina", "vinco"))
    so = cores(c, "zambujeiro", "sola")
    te = lin(c.design["cores_pintadas"]["azul"]["terra"]) * .7
    to = c.junta["LeftFoot"]
    vs = [((to[0], -.115, .066), (0, .90, .42), .007, .0018, .045)]
    b, _ = R.calcado(c, "Left", .098, .006, .018, "couro", ba, 92 if leve else 270, 20 if leve else 60, vincos=vs, bico=.009, boca=lambda V: np.interp(V[:, 1], [to[1] - .100, to[1] - .060, to[1], to[1] + .05], [.082, .090, .094, .099]), larg_sola=.005)
    nt = 10 if leve else 20
    b.sup[-(3 * nt + nt - 2):] = M.sup_id("zambujeiro__sola")
    b.cor[-(4 * nt):] *= so["base"] / ba
    y0 = b.V[:, 1].min()
    cravos = [(s, y) for s in (1, -1) for y in (-.060, -.110, -.160)]

    def tinta_de(gasto):
        def tinta(P, cor):
            z = P[:, 2]
            t = lambda k: np.tile(k, (len(P), 1))  # noqa: E731
            cr = t(ba)
            q = (P - np.asarray(vs[0][0])) @ (np.asarray(vs[0][1]) / np.linalg.norm(vs[0][1]))
            cr = M.mistura(cr, t(vi), .6 * np.exp(-(q / .004) ** 2) * (z > .04))
            cr = M.mistura(cr, t(qu), (.45 + .3 * gasto) * liso(y0 + .06, y0 + .006, P[:, 1]) + .45 * liso(.078, .092, z))
            pr = max((np.exp(-(((P[:, 1] - y) ** 2 + (z - .0245) ** 2) / .0030 ** 2) ** 2) for _, y in cravos), key=lambda x: x.sum()) if len(P) == 0 else sum(np.exp(-(((P[:, 1] - y) ** 2 + (z - .0245) ** 2) / .0030 ** 2) ** 2) for _, y in cravos[:3])
            cr = M.mistura(cr, t(lin("#8E8A84") * .8), .9 * np.clip(pr, 0, 1))
            f = np.sin(P[:, 1] * 260 + 9 * np.sin(z * 180 + P[:, 0] * 30))
            sl = M.mistura(t(so["base"]), t(so["vale"]), .35 * (.5 - .5 * f))
            sl = M.mistura(sl, t(so["crista"]), .5 * liso(.012, .018, z))
            sl = M.mistura(sl, t(te), .55 * liso(.012, .002, z))
            cr = M.mistura(cr, t(te), .40 * liso(.045, .020, z))
            e = (z < .0205)[:, None]
            r = np.where(e, sl, cr)
            return r * (1 - .5 * np.exp(-((z - .0205) / .0018) ** 2))[:, None]
        return tinta
    b.tinta = tinta_de(.4)
    o = {"sapato_E": b, "sapato_D": b.espelhar(c.ossos)}
    o["sapato_D"].tinta = tinta_de(1.)
    az = cores(c, "azul")
    me = R.calca(c, "Left", .42, .070, 6 if leve else 8, [.42, .24, .070] if leve else [.42, .32, .22, .13, .070], .003, "azul__avesso", dict(az, base=az["avesso"] * 1.1), [], 1, nome="meia")
    o["meia_E"], o["meia_D"] = me, me.espelhar(c.ossos)
    return o


def bolsa(c, versao, vest):
    """Cosida no peito, no fundo do V: assenta no vestido e leva os pesos dele, uns só para ela não dobrar."""
    from mathutils import Vector
    from comum import montar as MO
    b = vest.bvh()
    x0, z0 = BOLSA

    def toca(x, z):
        h = b.ray_cast(Vector((x, -.60, z)), Vector((0, 1, 0)), .8)[0]
        return h.y
    # um plano com curva só de lado: papel dobrado não faz cova entre os peitos
    zs, xs = np.linspace(-.085, .085, 9), np.linspace(-.070, .070, 9)
    Y = np.array([[toca(x0 + x, z0 + z) for x in xs] for z in zs])
    A = np.stack([np.ones(81), np.tile(xs, 9), np.repeat(zs, 9), np.tile(xs, 9) ** 2], 1)
    k, *_ = np.linalg.lstsq(A, Y.ravel(), rcond=None)
    k[0] -= max((A @ k - Y.ravel()).max(), 0) * .55
    f = lambda x, z: k[0] + k[1] * x + k[2] * z + k[3] * x * x  # noqa: E731

    def assenta(x, z):
        x, z = x / 1000, z / 1000
        n = unit(np.array([[k[1] + 2 * k[3] * x, -1., k[2]]]))[0]
        return tuple(1000 * np.array([x0 + x, f(x, z), z0 + z])), tuple(n)
    m = MO.de_prop(PR.bolsa(versao, assenta=assenta), c, "Spine2", np.eye(4), PR.pintor_bolsa)
    W = AE.pesos_de(vest, np.array([[x0, f(0, 0), z0]]), 24)
    W[0][W[0] < np.sort(W[0])[-4]] = 0
    m.W = np.tile(W / W.sum(), (len(m.V), 1))
    return m


def vara(c, versao):
    from comum import montar as MO
    return MO.de_prop(PR.aguilhada(versao), c, "sec_arma", matriz_vara(c), PR.pintor_aguilhada)
