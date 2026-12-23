"""As peças do Domingos, de dentro para fora: chama os módulos comuns com as medidas dele."""
import numpy as np

import props as PR
from comum import avental as AE, cabeca_pano as CP, corpo as C, malha as M, mechas as K, roupa as R
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
ZC, CY = 1.005, -.040                        # correia da cintura, eixo do tronco
Z_PEITO, Z_AV, Z_FENDA = 1.325, .250, .560   # alto, barra e começo da fenda do avental
Z_CAM = .650                                 # barra da camisa, atrás e dos lados
Z_Y = 1.190                                  # onde as duas correias viram uma, nas costas
RAIO_MARTELO, RAIO_TENAZ = .0125, .0376
X_ROLO, L_ROLO, X_PELE = .258, .042, .268    # rolo no alto do braço e corte da pele por baixo dele

ALVOS = {"stomach/stomach-pregnant-incr": .54, "stomach/stomach-tone-decr": .60, "torso/measure-waist-circ-incr": .45, "torso/torso-scale-horiz-incr": .50, "torso/torso-scale-depth-incr": .55, "legs/lowerlegs-height-decr": .60,
         "legs/upperlegs-height-decr": .50, "neck/neck-scale-vert-decr": .70, "neck/neck-scale-horiz-incr": .45, "neck/neck-scale-depth-incr": .45, "neck/neck-double-incr": .50, "head/head-age-incr": .60, "head/head-fat-incr": .45, "head/head-square": .40,
         "nose/nose-volume-incr": .60, "nose/nose-width2-incr": .70,
         **{k.format(s): v for s in "lr" for k, v in {"arms/{}-upperarm-muscle-incr": .60, "arms/{}-upperarm-fat-incr": .55, "arms/{}-upperarm-shoulder-muscle-incr": .50, "arms/{}-lowerarm-muscle-incr": .90, "arms/{}-lowerarm-fat-incr": .40,
                                                     "legs/{}-upperleg-fat-incr": .40, "legs/{}-lowerleg-fat-incr": .30, "eyes/{}-eye-bag-incr": .30, "eyes/{}-eye-height2-decr": .35}.items()}}


def ossos(c):
    pd, pe = palma(c, "Right", RAIO_MARTELO), palma(c, "Left", RAIO_TENAZ)
    re = pe + [0, -PR.REBITE / 1000, 0]
    L = [("sec_arma", "RightHand", pd, pd + [.10, 0, 0], (0, -1, 0)), ("sec_tenaz", "LeftHand", pe, pe + [0, 0, -.10], (0, -1, 0)), ("sec_tenaz_b", "sec_tenaz", re, re + [0, 0, -.10], (0, -1, 0))]
    for k, s in (("E", 1), ("D", -1)):
        L += [(f"sec_avental_{k}1", "Hips", (s * .115, -.255, .900), (s * .125, -.268, .500), None), (f"sec_avental_{k}2", f"sec_avental_{k}1", (s * .125, -.268, .500), (s * .130, -.272, Z_AV), None)]
    return L + [("sec_camisa_T", "Hips", (0, .100, .900), (0, .140, Z_CAM), None)]


NOMES = ["sec_arma", "sec_tenaz", "sec_tenaz_b", "sec_avental_E1", "sec_avental_E2", "sec_avental_D1", "sec_avental_D2", "sec_camisa_T"]
VOLTA = {"sec_arma": {"RightHand": 1}, "sec_tenaz": {"LeftHand": 1}, "sec_tenaz_b": {"LeftHand": 1}, "sec_camisa_T": {"Hips": .6, "LeftUpLeg": .2, "RightUpLeg": .2},
         **{f"sec_avental_{k}{i}": {l_ + "UpLeg": .6, "Hips": .4} for k, l_ in (("E", "Left"), ("D", "Right")) for i in "12"}}


def cores(p, k, pre=""):
    d = p[k]
    g = lambda n, r: lin(d[pre + "_" + n if pre and n != "base" else (pre or n)]) if (pre + "_" + n if pre and n != "base" else (pre or n)) in d else r  # noqa: E731
    b = g("base", None)
    return dict(base=b, vale=g("vale", b * .5), crista=g("crista", b * 1.2), avesso=lin(d["avesso"]) if "avesso" in d else g("vale", b * .5) * .8)


def pesos_couro(c, V, t, aba=None):
    """Duas colunas, uma por perna: até 60 do meio cada lado é de um osso; no meio, metade de cada. Abaixo da fenda cada aba
    (`aba` = +1 esquerda, -1 direita) só tem o osso do seu lado. Em cima, os pesos da camisa em que ele encosta."""
    x, _, z = V.T
    P = V.copy()
    P[:, 2] = np.maximum(P[:, 2], ZC + .010)
    W = AE.pesos_de(t, P, 14)
    hq = liso(1.03, .95, z)[:, None]
    W = W * (1 - hq) + c.w(len(V), Hips=1) * hq
    t1, t2 = liso(.935, .80, z), liso(.565, .43, z)
    e = liso(-.060, .060, x)
    if aba is not None:
        k = liso(Z_FENDA - .002, Z_FENDA - .10, z)
        e = e * (1 - k) + (aba > 0) * k
    cx = .28 * liso(.90, .76, z) * liso(.46, .60, z)
    W = W * (1 - t1)[:, None]
    q = t1 * (1 - cx)
    W += c.w(len(V), LeftUpLeg=t1 * cx * e, RightUpLeg=t1 * cx * (1 - e), sec_avental_E1=q * (1 - t2) * e, sec_avental_E2=q * t2 * e, sec_avental_D1=q * (1 - t2) * (1 - e), sec_avental_D2=q * t2 * (1 - e))
    return W


def pesos_camisa(c, V):
    """Barra de trás da camisa: quadril -> coxa dos lados e sec_camisa_T atrás."""
    x, y, z = V.T
    ab = np.abs(np.degrees(np.arctan2(x, -(y - CY))))
    t = liso(.93, .76, z)
    tr = liso(105, 150, ab)
    cx = t * (.62 * (1 - tr) + .22 * tr)
    e = liso(-.06, .06, x)
    return c.w(len(V), Hips=1 - t, LeftUpLeg=cx * e, RightUpLeg=cx * (1 - e), sec_camisa_T=t - cx)


# ==========================================================================
def borda_touca(V):
    """Acima da orelha, baixa na nuca, reta na testa."""
    return np.interp(V[:, 1], [-.17, -.11, -.070, -.045, -.020, .000, .020, .050], [1.6190, 1.6160, 1.6000, 1.5930, 1.5870, 1.5700, 1.5460, 1.5330])


def gola_de(c):
    return CP.Gola(c, 1.383, 1.440, .015, .0040, .0016, -.020, colunas=24, lado=.012)


def pele(c, leve, gola):
    p = c.paleta["pele"]
    base, quei, clara, vale = (lin(p[k]) for k in ("base", "queimado", "braco_de_cima", "vale"))

    def ajuste(V):
        V = gola.recuar(V)
        k = .007 * liso(.008, .024, V[:, 2] - borda_touca(V)) * (V[:, 2] > 1.50)
        return V - unit(V - np.array([0, -.045, 1.555])) * k[:, None]
    cab, _ = C.cabeca(c, 740 if leve else 2700, 1.320, ajuste=ajuste, esconder=lambda V: liso(.010, .03, V[:, 2] - borda_touca(V)), orelha=.20 if leve else .30)
    alto = cab.V[:, 2] - borda_touca(cab.V)
    cab = cab.filtra(~(alto[np.maximum(cab.F, 0)] > .016).all(1))
    ce = cab.centros()
    cab = cab.filtra((ce[:, 2] > gola.labio_z(ce) - gola.fundo - .012) & (abs(ce[:, 0]) < .125))
    zb = 1.4890
    if leve:
        for ct in M.contornos(cab):
            q = cab.V[ct]
            if len(ct) > 5 and abs(q[:, 2].mean() - zb) < .010 and np.ptp(q[:, 0]) > .02:
                cab.V[ct, 2] = zb + (q[:, 2] - zb) * .30
        M.tampar(cab, .15, .06, base, lambda q: abs(q[:, 2].mean() - zb) > .010 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base
    ru = M.Ruido(4, .006, 2)

    def tinta(P, _c):
        x, y, z = P.T
        n = len(x)
        t = lambda c_: np.tile(c_, (n, 1))  # noqa: E731
        g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731
        fr = liso(-.075, -.110, y)
        nariz = g(z, 1.525, .022) * liso(-.150, -.168, y)
        maca = g(z, 1.527, .020) * g(abs(x), .046, .022) * fr
        cor = M.mistura(t(base), t(quei), np.clip(1.0 * nariz + .75 * maca, 0, 1))
        cor = M.mistura(cor, t(clara), .45 * liso(1.600, 1.615, z) * fr)
        # barba de três dias: queixo, bochecha baixa e papada
        ba = np.clip(liso(1.512, 1.492, z + .20 * (abs(x) - .03)) * liso(1.395, 1.425, z) * liso(-.045, -.080, y) * (1 - .9 * g(x, 0, .016) * g(z, 1.4935, .008)), 0, 1)
        cor = M.mistura(cor, t(lin("#5E564E")), ba * (.34 + .10 * ru(P)))
        olho = g(z, 1.5680, .0130) * g(abs(x), .031, .019) * fr
        linha = g(z, 1.5745, .0022) * g(abs(x), .032, .015) * fr
        cilio = g(z, 1.5705, .0017) * g(abs(x), .0325, .0135) * fr
        olheira = g(z - .10 * (abs(x) - .03), 1.5545, .0032) * g(abs(x), .030, .013) * fr
        cor = cor * (1 - .32 * olho - .24 * linha - .58 * cilio - .20 * olheira)[:, None]
        riso = g(abs(x) - .0215 - .42 * (1.514 - z), 0, .0026) * liso(1.478, 1.490, z) * liso(1.520, 1.506, z) * fr
        rugas = sum(g(z - .05 * abs(x), zz, .0012) for zz in (1.592, 1.602)) * g(x, 0, .036) * fr
        testa = g(abs(x), .0085, .0016) * g(z, 1.582, .007) * fr
        cor = cor * (1 - .30 * riso - .18 * rugas - .26 * testa)[:, None]
        lab = g(z, 1.4840, .0060) * g(x, 0, .0210) * liso(-.135, -.147, y)
        cor = M.mistura(cor, t(lin("#8E5141")), .50 * lab)
        cor = cor * (1 - .60 * g(z, 1.4890, .0012) * g(x, 0, .0230) * liso(-.12, -.135, y))[:, None]
        papo = g(z - .10 * abs(x), 1.4310, .0050) * liso(-.05, -.09, y)
        cor = cor * (1 - .20 * papo)[:, None]
        cor = M.mistura(cor, t(vale), .25 * liso(1.44, 1.40, z))
        return M.mistura(cor, t(quei), .35 * liso(.076, .088, abs(x)) * liso(1.50, 1.52, z))
    cab.tinta = tinta
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#A2968A", "iris": "#46382A", "pupila": "#0D0A08"})
    jc = c.junta["LeftForeArm"][0]
    m, _ = C.mao_antebraco(c, "Left", 330 if leve else 1330, X_PELE, denso=lambda x: .42 * np.exp(-((x - jc) / .045) ** 2) - .06 * liso(.40, .34, x))
    fu = lin(c.paleta["fuligem"]["base"])
    n = m.normais()
    nos = np.zeros(len(m.V))
    for d in ("Index", "Middle", "Ring", "Pinky"):
        for i in (1, 2, 3):
            nos += np.exp(-(np.linalg.norm(m.V - c.junta[f"LeftHand{d}{i}"], axis=1) / .009) ** 2)
    t = liso(.36, .56, m.V[:, 0])
    m.cor = M.mistura(np.tile(clara, (len(m.V), 1)), np.tile(quei * .55 + base * .45, (len(m.V), 1)), .10 + .75 * t)
    m.cor = M.mistura(m.cor, np.tile(fu, (len(m.V), 1)), .34 * np.clip(nos, 0, 1) * (n[:, 2] > 0))
    r = np.random.default_rng(6)
    ci = np.c_[r.uniform(.50, .69, 6), r.uniform(-.055, .015, 6), r.uniform(.0025, .0050, 6), r.uniform(0, 3.1, 6)]

    def cicatriz(P, cor):
        k = np.zeros(len(P))
        for x, y, w, a in ci:
            u, v = (P[:, 0] - x) * np.cos(a) + (P[:, 1] - y) * np.sin(a), -(P[:, 0] - x) * np.sin(a) + (P[:, 1] - y) * np.cos(a)
            k = np.maximum(k, np.exp(-((u / w) ** 2 + (v / .0016) ** 2) ** 2))
        k = k * (P[:, 2] > c.junta["LeftForeArm"][2])
        sj = liso(.70, .74, P[:, 0]) * np.clip(ru(P * .5), 0, 1)
        return M.mistura(M.mistura(cor, np.tile(lin(p["cicatriz"]), (len(P), 1)), .8 * k), np.tile(fu, (len(P), 1)), .22 * sj)
    m.tinta = cicatriz
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    return out


def pelos(c, leve):
    p = c.paleta["cabelo"]
    b, pt, ra, fumo = (lin(p[k]) for k in ("base", "ponta", "raiz", "fumo"))
    chao = c.parte("cabeca")

    def campo(V):                                            # têmporas e nuca, 12 de comprido, por baixo da touca
        y = V[:, 1]
        linha = np.interp(y, [-.120, -.095, -.080, -.066, -.052, -.030, -.012, .004, .020, .050], [1.6300, 1.6080, 1.5650, 1.5420, 1.5560, 1.5930, 1.5800, 1.5250, 1.4950, 1.4880])
        return np.minimum(V[:, 2] - linha, borda_touca(V) + .010 - V[:, 2])
    cal, _ = K.calota(c, campo, lambda V: .0050 + 0 * V[:, 0], "cabelo", b, 70 if leve else 280, telha=(.011, .014, .5, .0022, 4), voltas=2, alisar=3, sombra=.40)
    ru = M.Ruido(5, .010, 2)

    def tinta(P, cor):
        x, y, z = P.T
        u = np.where(y > .0, x, y) + .25 * z
        f = np.sin(u / .0023 * 2 * np.pi + 1.8 * ru(P))
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(ra, (len(P), 1)), .55 * (.5 - .5 * f))
        return M.mistura(cor, np.tile(pt, (len(P), 1)), .45 * (np.sin(u / .0093 * 6.28 + 2 * ru(P)) > .3)), .0006 * f
    cal.tinta = tinta
    # ---- bigode: duas massas que nascem no sulco, engrossam no meio e tombam pelos cantos, com mechas por cima ----
    ms = []
    linha_ = lambda u: (np.interp(u, [0, .25, .6, .85, 1], [-.0030, .012, .031, .042, .0475]), np.interp(u, [0, .25, .6, .85, 1], [1.5020, 1.5010, 1.4930, 1.4820, 1.4710]))  # noqa: E731
    pele_y = lambda x, z: C.mais_longe(chao, (x, -.02, z), (0, -1, 0), .3)  # noqa: E731
    nu, nv = (5, 5) if leve else (9, 7)
    for s in (1, -1):
        P_, H = [], []
        for u in np.linspace(0, 1, nu):
            x, z = linha_(u)
            alt = .0135 * (.62 + .60 * np.sin(np.pi * min(1, .20 + .72 * u))) * (1 - .72 * liso(.72, 1, u))
            sal = .0125 * (.55 + .5 * np.sin(np.pi * min(1, .15 + .75 * u))) * (1 - .70 * liso(.72, 1, u))
            y = pele_y(s * x, z)
            y = y if np.isfinite(y) else .12
            y = max(y, 0)
            l_ = []
            for v in np.linspace(0, 2 * np.pi, nv, endpoint=False):
                dz, dy = alt * np.cos(v), sal * np.sin(v)
                l_.append([s * x + s * .004 * np.cos(v) * u, -.02 - y - max(dy, -.004) - .0010, z + dz - .0030 * u])
            P_.append(l_)
        g = M.grade(np.array(P_), "cabelo", b, fechada=True)
        c0 = np.array(P_).mean(1)
        nn = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
        if (nn * (g.centros() - c0[np.arange(len(g.F)) // nv])).sum() < 0:
            g.inverter()
        g = M.tampar(g)
        ms.append(g)
    bg = M.juntar(ms, "bigode")

    def tb(P, cor):
        x, y, z = P.T
        f = np.sin((abs(x) * .55 + (z - 1.49) * 1.0) / .0030 * 2 * np.pi + 1.6 * ru(P) + 60 * abs(x))
        cor = M.mistura(np.tile(b * 1.08, (len(P), 1)), np.tile(ra, (len(P), 1)), .60 * (.5 - .5 * f))
        cor = M.mistura(cor, np.tile(pt, (len(P), 1)), .50 * (np.sin(f * 2 + abs(x) * 700) > .2))
        return M.mistura(cor, np.tile(fumo, (len(P), 1)), .45 * liso(.014, .003, abs(x)) * liso(1.505, 1.490, z)), .0007 * f
    bg.tinta = tb
    o = {"cabelo": cal, "bigode": bg}
    if not leve:
        bb = bg.bvh()
        Q, D, L, W = [], [], [], []
        for s in (1, -1):
            for x, z, dx, dz, l_, w in ((.009, 1.5060, .93, -.30, .030, .0085), (.017, 1.5050, .90, -.42, .032, .0090), (.024, 1.5000, .80, -.62, .028, .0085), (.012, 1.4975, .85, -.50, .024, .0080), (.021, 1.4940, .78, -.62, .024, .0080)):
                h = C.mais_longe(bb, (s * x, -.02, z), (0, -1, 0), .3)
                if np.isfinite(h):
                    Q.append(np.array([s * x, -.02 - h, z]))
                    D.append(np.array([s * dx, 0, dz]))
                    L.append(l_)
                    W.append(w)
        mm = K.plantar(bb, Q, D, L, W, "cabelo", (ra * 1.2, b * 1.05, pt * .95), 4, (-.0014, .0014, .0004), .06, .20, semente=2, giro=.1, onda=.002, massa=.7)
        o["bigode_mechas"] = mm
    so = K.sobrancelhas(chao, .0125, .0510, lambda u: 1.5840 + .0040 * np.sin(np.pi * (.15 + .7 * u)) - .0045 * u, .0088, (-.0010, .0), b * .8, 4 if leve else 9, y=-.24)
    ce = so.centros()
    so = so.filtra(~((ce[:, 0] < 0) & (abs(ce[:, 0]) > .034)))      # metade de fora da direita, queimada
    o["sobrancelha"] = so
    for x in o.values():
        x.W = c.w(len(x.V), Head=1)
    cal.W = C.pesos_da_pele(c, cal.V, 8)
    return o


def touca(c, leve):
    co = cores(c.paleta, "fuligem")
    g = lambda V, c_, s_: np.exp(-(((V - np.array(c_)) / np.array(s_)) ** 2).sum(-1))  # noqa: E731

    def volume(V):
        q = V * [1, 1, 1]
        q[:, 0] = abs(q[:, 0])
        return .004 * liso(1.64, 1.675, V[:, 2]) + .004 * g(V, (0, .06, 1.62), (.08, .05, .05)) - .0045 * g(q, (.078, -.010, 1.632), (.03, .026, .020))
    costura = lambda x: np.exp(-(x / .0042) ** 2)  # noqa: E731

    def tinta(P, _c):
        x, y, z = P.T
        k = costura(x)
        vz = np.exp(-((abs(x) - .0075) / .0030) ** 2)
        suor = liso(-.10, -.14, y) * liso(1.640, 1.625, z)
        am = .5 * np.exp(-((z - 1.628 - .15 * (y + .02)) / .006) ** 2) * liso(.055, .075, abs(x)) * np.exp(-((y + .02) / .05) ** 2)
        cor = R._cor_prega(np.clip(.9 * k - .8 * vz - .7 * am, -1, 1), co)
        cor = M.mistura(cor, np.tile(co["crista"] * 1.35, (len(x), 1)), .45 * suor)
        return cor, .0016 * k - .0008 * vz - .0018 * am
    ba, bo, alta, campo = CP.justo(c, borda_touca, volume, "fuligem", co["base"], 210 if leve else 700, barra=.018, esp=.0034, n_barra=14 if leve else 28, folga=.0055, nome="touca",
                                   peso=lambda V, b: .30 + .35 * b + .45 * (abs(V[:, 0]) < .008))
    for m in (alta, ba):
        m.V = m.V + m.normais(1) * (.0030 * costura(m.V[:, 0]))[:, None]
        m.tinta = tinta
    return ba, bo, alta, campo


# ==========================================================================
def roupa(c, leve, gola):
    p = c.paleta
    li, ca = cores(p, "linho"), cores(p, "fuligem", "calca")
    co, ce_, cm = cores(p, "couro"), cores(p, "couro", "escuro"), cores(p, "couro", "camurca")
    o, alto = {}, {}
    # ---- camisa, corpo: larga, cai das espáduas à correia ----
    X_OM = X_ROLO + .030
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (ZC - .05), X_OM - abs(V[:, 0])), 1.50 - V[:, 2])  # noqa: E731

    def campo_v(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .150
        return np.minimum(dentro(V), np.where(perto, gola.decote(V, -.001), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    t = R.casca_pano(c, dentro, .012, "linho", li["base"], voltas=26, campo=campo_v, nome="camisa_corpo")
    an = AE.Anel([t.filtra(abs(t.centros()[:, 0]) < .215)], ZC - .045, 1.34, CY, nz=36, nt=72)
    an.esticar(ZC - .045, 1.30)
    th, rr = np.arctan2(t.V[:, 0], -(t.V[:, 1] - CY)), np.hypot(t.V[:, 0], t.V[:, 1] - CY)
    k = liso(1.30, 1.24, t.V[:, 2]) * liso(.225, .20, abs(t.V[:, 0])) * liso(60, 100, np.abs(np.degrees(th)))
    r2 = rr + (np.maximum(an(th, t.V[:, 2]) - rr, 0) + .006) * k
    r2 = r2 - .013 * np.exp(-((t.V[:, 2] - ZC) / .020) ** 2) * (abs(t.V[:, 0]) < .24) - .012 * liso(ZC - .004, ZC - .020, t.V[:, 2])
    t.V[:, 0], t.V[:, 1] = np.sin(th) * r2, CY - np.cos(th) * r2
    J = c.junta["LeftArm"]

    def dobras(P, _c):
        """Três rugas do rolo à gola, sobra que tomba sobre a correia atrás, queda larga das espáduas."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        h = np.zeros(len(x))
        ax = abs(x)
        for a0, da, w, f in ((62, -.6, 8., 1.), (96, .2, 8.5, .9), (128, .7, 8., .9), (30, -1.0, 8., .6), (160, 1.2, 8., .6)):      # em volta do ombro, do rolo para dentro
            fi = np.degrees(np.arctan2(z - J[2] + .012, -(y - J[1]))) % 360
            q = (fi - a0 - da * 100 * (X_ROLO - ax)) / w
            h += f * (np.exp(-q * q) - .85 * np.exp(-((q - 1.5) / .9) ** 2)) * liso(X_ROLO - .150, X_ROLO - .050, ax) * liso(X_ROLO + .01, X_ROLO - .01, ax)
        f = a * 15 / (2 * np.pi) + .3 * np.sin(2 * a + 1) + .12 * np.sin(z * 19)
        i = np.floor(f)
        alt = ZC + .06 + .20 * np.abs(np.sin(i * 12.99 + 1) * 43758.5 % 1)
        h += 1.1 * (R.onda(f) - .70) * liso(alt, ZC + .012, z)
        h += .5 * (R.onda(a * 7 / (2 * np.pi) + .15) - .62) * liso(70, 110, np.abs(np.degrees(a))) * liso(1.33, 1.20, z) * (ax < .22)
        cor = R._cor_prega(np.clip(h, -1, 1), li)
        fumo = liso(1.30, 1.38, z) * liso(.08, .16, ax)
        cor = cor * (1 - .10 * fumo)[:, None]
        so = np.exp(-((gola.decote(P, -.001) - .009) / .0017) ** 2) * (np.hypot(x, y - gola.cy) < .14)
        return cor * (1 - .28 * so)[:, None], .0052 * h - .0010 * so
    h = dobras(t.V, None)[1]
    t.V += t.normais(2) * (np.clip(h, -.005, .007) * 1.25)[:, None]
    tl = M.reduzir(t, 400 if leve else 1500, .25 + .35 * liso(.14, .20, abs(t.V[:, 0])) + .15 * liso(-.04, .02, t.V[:, 1]), uv=False)
    ct = tl.centros()                                        # sob o couro, do peito para baixo, a camisa não aparece
    a_ = np.abs(np.degrees(np.arctan2(ct[:, 0], -(ct[:, 1] - CY))))
    tl = tl.filtra(~((ct[:, 2] < 1.10) & (a_ < 38)))
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > -.03).astype(int))
    t.tinta = tl.tinta = dobras
    o["camisa_corpo"], alto["camisa"] = tl, t
    tb = t.bvh()
    o["camisa_gola"] = gola.malha("linho", li["base"], leve=leve)
    for lado, s in (("Left", 1), ("Right", 2)):
        o["rolo_" + "ED"[s - 1]] = CP.rolo_ombro(c, lado, X_ROLO, L_ROLO, .020, "linho", li, 9 if leve else 16, leve, s)
    # ---- camisa, barra: só atrás e dos lados ----
    rq = AE.Anel(c.parte("tronco_pernas"), .30, ZC + .02, CY, nz=36, nt=72)
    rq.pendurar(.95)
    calma = lambda a, t_: liso(45, 80, np.abs(np.degrees((np.asarray(a) + np.pi) % (2 * np.pi) - np.pi)))  # noqa: E731
    sa = R.Saia(ZC - .010, lambda a: Z_CAM + .006 * np.sin(3 * np.asarray(a)) + .004 * np.sin(7 * np.asarray(a) + 1), lambda a: an(a, np.full(np.shape(a), ZC - .008)) - .010, (.240, .205, -.028), 9, .032, semente=7, centro=(0, CY), nasce=.35, irregular=.4,
                perna=lambda a, z: rq(a, np.maximum(z, .55)), folga_perna=.014, calma=calma, expoente=.8)
    fo, de = R.malha_saia(sa, 3 if leve else 5, 3 if leve else 7, "linho", "linho__avesso", li, dentro=.10, esp=.006 if leve else .003, nome="camisa_barra")
    pesp = lambda P, cor: (cor * (1 - .20 * np.exp(-((P[:, 2] - Z_CAM - .0145) / .0016) ** 2))[:, None], 0 * P[:, 2])  # noqa: E731
    fo.tinta = pesp
    for m, k in ((fo, "camisa_barra"), (de, "camisa_avesso")):
        q = m.centros()
        m = m.filtra(np.abs(np.degrees(np.arctan2(q[:, 0], -(q[:, 1] - CY)))) > (66 if k == "camisa_barra" else 72))
        m.W = pesos_camisa(c, m.V)
        o[k] = m
    # ---- calça e sapatos ----
    kz = c.junta["LeftLeg"][2]
    zs = [.80, .70, .62, kz + .05, kz + .022, kz, kz - .025, kz - .055, .40, .33, .26, .225, .205, .185, .168, .150, .134, .116, .090] if not leve else [.78, .62, kz + .03, kz - .03, .36, .205, .160, .092]
    fg = lambda Z: .010 + .006 * liso(.62, .50, Z) + .006 * liso(.30, .20, Z) + .010 * np.exp(-((Z - .150) / .040) ** 2)  # noqa: E731
    for lado, s in (("Left", 1), ("Right", 2)):
        dob = [(kz + .035, .010, .020, .012, np.pi), (kz - .012, .012, .020, -.010, np.pi + .3 * (s - 1.5)), (.215, .012, .016, .012, 2.4 + s), (.160, .016, .016, -.010, .3 + s)]
        o["calca_" + "ED"[s - 1]] = R.calca(c, lado, .80, .09, 9 if leve else 15, zs, fg, "fuligem__calca", ca, dob if not leve else dob[2:], s, joelho=.010, some=(.66, .76, .020))
    to = c.junta["LeftFoot"]
    vi = [((to[0], -.075, .085), (0, .62, .78), .008, .0032, .050), ((to[0], -.145, .045), (0, .95, .3), .007, .0018, .05)]
    b, balta = R.calcado(c, "Left", .100, .006, .006, "couro__escuro", ce_["base"], 86 if leve else 330, 30 if leve else 84, vincos=vi, boca=lambda V: np.interp(V[:, 1], [to[1] - .085, to[1] - .05, to[1], to[1] + .05], [.088, .098, .102, .106]), larg_sola=.003, bico=.002)
    # bico quadrado de tão gasto: a ponta achata
    y0 = b.V[:, 1].min()
    k = liso(y0 + .028, y0, b.V[:, 1])
    b.V[:, 1] += .010 * k
    b.V[:, 0] = to[0] + (b.V[:, 0] - to[0]) * (1 + .28 * k)
    b.cor = M.mistura(b.cor, np.tile(ce_["crista"], (len(b.V), 1)), .65 * liso(y0 + .045, y0, b.V[:, 1]) * (b.V[:, 2] > .008))

    def brasa(P, cor):
        k = np.zeros(len(P))
        for x, y, w in ((to[0] + .014, to[1] - .095, .006), (to[0] - .016, to[1] - .122, .0045)):
            k = np.maximum(k, np.exp(-(((P[:, 0] - x) ** 2 + (P[:, 1] - y) ** 2) / w ** 2) ** 2))
        return M.mistura(cor, np.tile(lin("#1E1510"), (len(P), 1)), .8 * k)
    b.tinta = brasa
    o["sapato_E"], o["sapato_D"] = b, b.espelhar(c.ossos)
    if not leve:
        bb = balta.bvh()
        lp, ln = [], []
        for g in np.radians(np.linspace(-95, 95, 9)):
            e, d = np.array([to[0], to[1] - .052, .035]), np.array([np.sin(g), 0, np.cos(g)])
            r = M.mais_longe(bb, e, d, .12)
            lp.append(e + d * ((r if np.isfinite(r) else .035) + .0010))
            ln.append(d)
        T_ = M.juntar([M.varrer(np.array(lp), [(-.005, -.001), (-.0042, .0024), (.0042, .0024), (.005, -.001)], np.array(ln), "couro__escuro", ce_["crista"] * .9, tampas=False), R.no(lp[6] + ln[6] * .004, ln[6], .0065, "couro__escuro", ce_["crista"])], "tira")
        T_.W = C.pesos_da_pele(c, T_.V, 16)
        o["tira_E"], o["tira_D"] = T_, T_.espelhar(c.ossos)
    # ---- avental de couro: uma pele, duas abas ----
    a = c.alta
    dom = a.W[:, [c.i(x) for x in ("Hips", "Spine", "Spine1", "LeftUpLeg", "RightUpLeg")]].sum(1) > .5
    inf = a.filtra(dom[np.maximum(a.F, 0)].all(1))
    inf.V = inf.V + inf.normais(4) * .015
    fl_ = fo.filtra(np.abs(np.degrees(np.arctan2(fo.centros()[:, 0], -(fo.centros()[:, 1] - CY)))) < 105)
    av = AE.Anel([t.filtra(abs(t.centros()[:, 0]) < .215), inf, fl_], .20, 1.36, CY, nz=70, nt=120, largo=.05)
    av.esticar(ZC - .02, 1.335).pendurar(1.10, volta=.02).alisar(2)
    ru = M.Ruido(23, .16, 2, 1)
    cont = lambda z, s: .007 * ru(np.reshape(z, (-1, 1)) + s * 3.).reshape(np.shape(z))  # noqa: E731
    meia = lambda z: np.interp(z, [.25, .42, .62, .85, ZC, 1.08, 1.17, 1.25, 1.325], [.292, .290, .296, .312, .318, .290, .215, .155, .135])  # noqa: E731
    mord = {1: [(.55, .020, .046)], -1: [(-.42, .014, .036), (-.80, .008, .030)]}
    zs = np.array([Z_PEITO, 1.300, 1.255, 1.20, 1.14, 1.08, 1.03, .98, .92, .85, .775, .70, .63, .575, Z_FENDA, .525, .480, .425, .370, .315, .275, .250]) if not leve else np.array([Z_PEITO, 1.22, 1.11, 1.01, .90, .75, .60, Z_FENDA, .44, .33, .250])
    i0 = int(np.where(zs == Z_FENDA)[0][0])
    nc = 7 if leve else 16
    abas, folhas = [], {}
    for s in (1, -1):
        us = np.linspace(0, 1, nc)
        for u0, f, w in mord[s][: 1 if leve else 9] if s == 1 or not leve else []:
            u0 = abs(u0)
            k = int(abs(us - u0).argmin())
            us[k - 1: k + 2] = [u0 - w * .55, u0, u0 + w * .55]
        Z, U = np.meshgrid(zs, us, indexing="ij")
        z01 = liso(.75, .25, Z)
        dz = .012 * np.sin(5.2 * U * s + .6) + .006 * np.sin(11 * U + s)      # barra torta de pele
        for u0, f, w in mord[s] if not leve else mord[s][:1]:
            q = (U - abs(u0)) / w
            dz = dz + f * np.clip(1.15 - q * q * 1.6, 0, 1)
        Z = Z + dz * liso(.42, .25, Z)
        ov = liso(Z_FENDA, Z_FENDA - .05, Z)
        s0 = -.015 * ov
        S_ = s0 + (meia(Z) + cont(Z, s) - s0) * U
        A = av.angulo(s * S_, Z)
        T = np.clip((ZC - Z) / (ZC - Z_AV), 0, 1)
        h = np.zeros_like(Z)
        d = S_ - (.205 - .060 * T)                           # onda larga que nasce no canto da cintura e desce para o meio da coxa
        h += .034 * AE.prega_de_peso(d, .030 + .030 * T) * liso(-.05, .55, T)
        h += .014 * AE.prega_de_peso(S_ - .30, .030) * liso(.10, .7, T)      # a beirada vira para fora
        h += -.008 * np.exp(-((S_ - .0) / .06) ** 2) * liso(.25, .8, T)      # no meio afunda um pouco entre as pernas
        h += .0035 * M.Ruido(31, .22, 2)(np.stack([S_ * s, Z, 0 * Z], -1))
        r = .010 + .0035 * liso(ZC + .05, ZC + .10, Z) + np.maximum(h, -.005) + (.0050 * ov if s > 0 else 0)
        P_ = av.ponto(A, Z, r)
        lim_ = [3, 4, 5, 6, 7, 9, 10] if leve else [6, 8, 9, 10, 11, 12, 14, 16, 18, 21]
        fl = AE.folha(P_, CY, "couro", co, "couro__camurca", cm["base"] * .62, esp=.0032, H=np.clip(h / .030, -1, 1), beira=("couro__camurca", cm["crista"]), lados="aebd", labio=.007, linhas=lim_, salto=2, nome="avental", desde={"e": i0}, sobra=.011 if leve else .001)
        folhas[s] = fl
        for m in fl:
            m.W = pesos_couro(c, m.V, t, s)
    # as duas abas são uma pele só no desenho do atlas: a direita espelha em volta do meio e usa as mesmas alturas
    f1, f2 = folhas[1][0], folhas[-1][0]
    v1, v2 = (np.unique(np.round(f.UV[..., 1], 5)) for f in (f1, f2))
    f2.UV[..., 1] = np.interp(f2.UV[..., 1], v2, v1)
    f2.UV[..., 0] *= -1
    frente = M.limpar(M.juntar([folhas[1][0], folhas[-1][0]], "avental"), 1e-5)
    _, frente.ilha = np.unique(frente.ilha * 0, return_inverse=True)
    alto["avental"] = frente
    r_ = np.random.default_rng(12)
    ping = np.c_[r_.uniform(-.20, .20, 9), r_.uniform(.52, .95, 9), r_.uniform(.0035, .0085, 9)]
    nq, nq2 = M.Ruido(41, .10, 3), M.Ruido(42, .020, 2)
    esc, esc2 = lin(p["couro"]["chamuscado"]), lin(p["couro"]["queimado"])
    def fina(P, n=6):
        t_ = np.linspace(0, 1, n, endpoint=False)[:, None, None]
        k = np.linalg.norm(np.diff(P, axis=0), axis=1) < .12
        return ((1 - t_) * P[:-1][k] + t_ * P[1:][k]).reshape(-1, 3)
    bordas = [fina(folhas[s][1].beira) for s in (1, -1)]
    from scipy.spatial import cKDTree
    arv = cKDTree(np.vstack(bordas))

    def couro(P, cor):
        """Mancha do colo ao joelho, pingos de brasa, vincos na dobra da barriga, camurça roçada na beirada."""
        x, y, z = P.T
        k = liso(1.00, .86, z) * liso(.42, .62, z) * liso(.29, .13, abs(x)) * np.clip(.72 + .75 * nq(P) + .12 * nq2(P), 0, 1)
        cor = M.mistura(cor, np.tile(esc, (len(x), 1)), .86 * np.clip(k, 0, 1))
        rel = np.zeros(len(x))
        for px, pz, w in ping:
            d = np.hypot(x - px, z - pz) / w
            cor = M.mistura(cor, np.tile(esc2 * .7, (len(x), 1)), .95 * liso(1.0, .75, d))
            rel += .0006 * np.exp(-((d - 1.1) / .22) ** 2) - .0008 * liso(1., .6, d)
        for z0, a_, w in ((.945, .10, .005), (.905, -.16, .006), (1.075, .12, .005), (.700, .22, .006)):      # vincos largos
            q = z - z0 - a_ * abs(x) - .010 * np.sin(x * 21 + z0 * 40)
            v = np.exp(-(q / w) ** 2) * liso(.03, .09, abs(x)) * liso(.30, .20, abs(x))
            cor = cor * (1 - .30 * v)[:, None] * (1 + .16 * np.exp(-((q - 1.8 * w) / w) ** 2) * liso(.03, .09, abs(x)))[:, None]
            rel -= .0016 * v
        lustro = np.exp(-((z - 1.02) / .06) ** 2 - (x / .13) ** 2)
        cor = M.mistura(cor, np.tile(co["crista"], (len(x), 1)), .35 * lustro)
        d = arv.query(P)[0]
        cor = M.mistura(cor, np.tile(cm["base"], (len(x), 1)), .75 * liso(.0055, .0010, d))
        q = liso(.016, .008, abs(d - .0)) * liso(.62, .30, z)
        return cor * (1 - .10 * q)[:, None], rel
    frente.tinta = couro
    o["avental"] = frente
    o["avental_beirada"] = M.juntar([folhas[1][1], folhas[-1][1]], "avental_beirada")
    o["avental_avesso"] = M.juntar([folhas[1][2], folhas[-1][2]], "avental_avesso")
    # reforço da coxa esquerda, onde o casco apoia
    q = av.ponto(np.array([av.angulo(np.array([.130]), np.array([.700]))[0]]), np.array([.700]), .05)[0]
    n_ = unit(np.array([q[0], q[1] - CY, 0]))
    rm, pt = R.remendo(frente, q, (-n_[1], n_[0], 0), (0, 0, 1), .150, .110, "couro__escuro", ce_["base"] * 1.12, li["base"] * .8, (3, 3) if leve else (6, 5), pontos=0 if leve else 6, relevo=.0040, tam=.009, torto=.03)
    rm.W = pesos_couro(c, rm.V, t, 1)
    o["reforco"] = rm
    if pt is not None:
        pt.W = pesos_couro(c, pt.V, t, 1)
        o["reforco_ponto"] = pt
    # ---- correias em Y e a da cintura ----
    cs = []
    pr = M.juntar([M.Malha(m.V, m.F, sup="?") for m in (t, frente)]).bvh()
    for s in (1, -1):
        guia = [(s * .098, -.19, 1.288), (s * .102, -.17, 1.335), (s * .112, -.115, 1.385), (s * .118, -.040, 1.425), (s * .110, .040, 1.410), (s * .088, .105, 1.350), (s * .052, .130, 1.270), (s * .012, .130, Z_Y)]
        Q, N = AE.assentar(guia, pr, .0050 if leve else .0050, 14 if leve else 24)
        cs.append(AE.correia(Q, N, .055, .0035, "couro__escuro", ce_["base"], leve, sobre=pr))
    Q, N = AE.assentar([(0, .13, Z_Y + .030), (0, .12, 1.10), (0, .10, ZC - .012)], pr, .0100 if leve else .0060, 4 if leve else 7)
    cs.append(AE.correia(Q, N, .055, .0035, "couro__escuro", ce_["base"] * 1.05, leve, sobre=pr))
    m = M.juntar(cs, "correias")
    m.W = AE.pesos_de(t, m.V, 8)                             # com os pesos da camisa: rígidas, sumiam dentro do ombro
    o["correias"] = m
    # costura da ponta das correias no peito e do encontro nas costas
    tudo = AE.Anel([t.filtra(abs(t.centros()[:, 0]) < .215), folhas[1][0], folhas[-1][0]], ZC - .014, ZC + .014, CY, nz=5, nt=120)
    cint = [R.cinto(lambda a, z: tudo(a, np.full(np.shape(a), ZC)) + (.006 if leve else .0005), ZC, .032, .0035, "couro__escuro", ce_["base"], 16 if leve else 32, (0, CY), ondula=.004, leve=leve)]
    aa = np.radians(-72)
    n0 = np.array([np.sin(aa), -np.cos(aa), 0])
    k0 = np.array([0, CY, ZC]) + n0 * (float(tudo(aa, ZC)) + .013)
    cint.append(R.no(k0, n0, .017, "couro__escuro", ce_["crista"]))
    for da, L, w in ((-.10, .115, .012), (.09, .075, .0115)):
        lp, ln = [], []
        for q in np.linspace(0, 1, 3 if leve else 5):
            z = ZC - .004 - L * q
            d = np.array([np.sin(aa + da * q), -np.cos(aa + da * q), 0])
            r = max(M.mais_longe(pr, (0, CY, z), d, .5), float(tudo(aa, ZC)) - .01)
            lp.append(np.array([0, CY, z]) + d * (r + .008))
            ln.append(d)
        cint.append(M.varrer(np.array(lp), [(-w, 0), (-w, .003), (w, .003), (w, 0)], np.array(ln), "couro__escuro", ce_["base"] * 1.1, tampas=True))
    m = M.juntar(cint, "correia_cintura")
    m.W = C.so_tronco(c, AE.pesos_de(t, m.V * [1, 1, 0] + [0, 0, ZC + .012], 14), .0)
    k = liso(ZC - .03, ZC - .09, m.V[:, 2])[:, None]
    m.W = m.W * (1 - k) + c.w(len(m.V), Hips=1) * k
    o["correia_cintura"] = m
    return o, alto, t


def ferradura_lugar(avental):
    """A ferradurinha no couro: x 62, z 1235, -Y para fora do pano. Devolve a matriz."""
    b = avental.bvh()
    y = -M.mais_longe(b, (.062, 0, 1.235), (0, -1, 0), .5)
    _, n, _ = M.perto(b, np.array([.062, y, 1.235]))
    ns = [M.perto(b, np.array([.062 + dx, y, 1.235 + dz]))[1] for dx in (-.03, 0, .03) for dz in (-.03, 0, .03)]
    n = unit(np.mean(ns, 0))
    z = unit(np.array([0, 0, 1.]) - n * n[2])
    mt = np.eye(4)
    mt[:3, 0], mt[:3, 1], mt[:3, 2], mt[:3, 3] = np.cross(-n, z), -n, z, np.array([.062, y, 1.235]) + n * .0015
    return mt
