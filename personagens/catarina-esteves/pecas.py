"""As peças da Catarina, de dentro para fora: chama os módulos comuns com as medidas dela. O manto em X está em manto.py."""
import numpy as np

import manto as MT
from comum import acabamento as AC, avental as AE, cabeca_pano as CP, corpo as C, malha as M, mechas as K, rosto as RO, roupa as R, saia_perna as SP
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
ZC, CY = .905, -.045                         # faixa da cintura, eixo do tronco
Z_BARRA, Z_ATRAS, Z_BAIXO = .150, .135, .125 # barra do vestido na frente e atrás; o que aparece da saia de baixo
Z1, Z2 = .700, .420                          # pivôs dos ossos da saia
RAIO_CABO = .0165
X_OM, X_BOCA = .262, .392                    # casca do ombro; boca da manga, 20 acima do cotovelo (x 412)
CORDEL = (.125, .905)                        # x e z da laçada

# Os alvos do design davam uma mulher sem peito nem quadril. Aqui: baixa, larga e forte, com busto, cintura e quadril; rosto redondo, olho
# grande e afastado, nariz curto e arrebitado, boca larga e cheia. Chave repetida vale sobre a do design
ALVOS = {"torso/torso-scale-horiz-incr": .75, "torso/measure-shoulder-dist-incr": 0., "torso/torso-muscle-dorsi-incr": .30, "torso/measure-bust-circ-incr": .50, "torso/measure-waist-circ-incr": .80, "torso/measure-hips-circ-incr": .50,
         "hip/hip-scale-horiz-incr": .60, "buttocks/buttocks-volume-incr": .40, "neck/neck-scale-horiz-incr": 0., "neck/neck-scale-horiz-decr": .25, "chin/chin-width-decr": .50, "chin/chin-jaw-drop-decr": .40,
         "head/head-round": .55, "head/head-oval": .25, "head/head-fat-incr": .10, "head/head-age-incr": .36, "mouth/mouth-lowerlip-volume-incr": .60, "mouth/mouth-upperlip-volume-decr": 0., "mouth/mouth-upperlip-volume-incr": .45, "mouth/mouth-angles-up": .25,
         "nose/nose-scale-vert-decr": .50, "nose/nose-point-up": .55, "nose/nose-width2-incr": .10,
         **{k.format(s): v for s in "lr" for k, v in {"cheek/{}-cheek-volume-incr": .55, "cheek/{}-cheek-bones-incr": .50, "eyes/{}-eye-scale-incr": .90, "eyes/{}-eye-height2-incr": .40, "eyes/{}-eye-trans-out": .35, "eyes/{}-eye-bag-incr": .20}.items()}}
MACROS = {"cupsize": .80, "firmness": .50}

NOMES = ["sec_arma", "sec_lenco", "sec_manto", "sec_cordel"] + SP.NOMES
VOLTA = {"sec_arma": {"RightHand": 1}, "sec_lenco": {"Head": 1}, "sec_manto": {"Hips": 1}, "sec_cordel": {"Hips": 1}, **SP.VOLTA}
NO_LENCO = np.array([0, -.134, 1.478])
Y_CORDEL = -.226                             # à frente da faixa: medido (ver cordel_lugar)


def ossos(c):
    pal = palma(c, "Right", RAIO_CABO)
    L = [("sec_arma", "RightHand", pal, pal + [-.10, 0, 0], (0, -1, 0)), ("sec_lenco", "Head", NO_LENCO, NO_LENCO + [0, -.03, .065], None),
         ("sec_manto", "Hips", (0, .165, .955), (0, .195, .72), None), ("sec_cordel", "Hips", (CORDEL[0], Y_CORDEL, CORDEL[1]), (CORDEL[0], Y_CORDEL, .53), None)]
    return L + SP.ossos(.105, .150, (-.165, -.200, -.235), (.115, .165, .190), Z1, Z2, Z_BARRA)


def cores(p, k):
    d = p[k]
    b = lin(d["base"])
    g = lambda n, r: lin(d[n]) if n in d else r  # noqa: E731
    return dict(base=b, vale=g("vale", b * .45), crista=g("crista", b * 1.2), avesso=g("avesso", b * .35))


def pesos_saia(c, V):
    return SP.pesos(c, V, CY, Z1, Z2, .140, .160)


# ==========================================================================
# Cabeça
# ==========================================================================
def borda_lenco(V):
    """Baixa na testa, corta a orelha ao meio e sobe um pouco na nuca."""
    y = V[:, 1]
    return np.interp(y, [-.155, -.115, -.090, -.070, -.055, -.035, -.010, .010, .045], [1.4640, 1.4610, 1.4470, 1.4240, 1.4030, 1.3830, 1.3620, 1.3410, 1.3260])


def borda_cabelo(V):
    """> 0 onde há cabelo: uma franja curta na testa, a têmpora até diante da orelha, e 20 na nuca."""
    y = V[:, 1]
    z = np.interp(y, [-.150, -.115, -.096, -.082, -.070, -.060, -.052, -.038, -.012, .010, .030], [1.4400, 1.4360, 1.4230, 1.4080, 1.3920, 1.3860, 1.3880, 1.3790, 1.3550, 1.3080, 1.2960])
    return V[:, 2] - z + .004 * np.sin(V[:, 0] * 130 + .6) * liso(-.09, -.115, y)


def gola_de(c):
    return CP.Gola(c, 1.208, 1.262, .015, .0040, .0016, -.020, colunas=26, lado=.012)


X_ORELHA = .0780


def sob_o_lenco(V):
    """O couro cabeludo coberto entra 7 (na malha reduzida ele furava o pano), e a orelha encosta."""
    a = V[:, 2] - borda_lenco(V)
    V = V.copy()
    dx = np.maximum(abs(V[:, 0]) - X_ORELHA, 0) * liso(-.026, -.004, a) * (V[:, 2] > 1.32)
    V[:, 0] -= np.sign(V[:, 0]) * dx
    k = .007 * liso(.008, .026, a) * (V[:, 2] > 1.31)
    k = np.maximum(k, .0040 * liso(.003, .010, borda_cabelo(V)) * liso(-.060, -.085, V[:, 1]) * (V[:, 2] > 1.38))
    return V - unit(V - np.array([0, -.045, 1.380])) * k[:, None]


def pele(c, leve, gola):
    p = c.paleta["pele"]
    base, vale, mao, no_, labio = (lin(p[k]) for k in ("base", "vale", "mao", "no_dos_dedos", "labio"))
    cab, _ = C.cabeca(c, 740 if leve else 2350, 1.140, ajuste=lambda V: sob_o_lenco(gola.recuar(V)), esconder=lambda V: liso(.010, .03, V[:, 2] - borda_lenco(V)), orelha=.22 if leve else .40)
    alto = cab.V[:, 2] - borda_lenco(cab.V)
    cab = cab.filtra(~(alto[np.maximum(cab.F, 0)] > .016).all(1))
    ce = cab.centros()
    fundo = gola.labio_z(ce) - gola.fundo - .012             # abaixo do fundo da gola não há pele: a roupa cobre
    gola.decote(ce)
    por_fora = np.hypot(ce[:, 0], ce[:, 1] - gola.cy) > np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi) - .002
    cab = cab.filtra((ce[:, 2] > fundo) & (abs(ce[:, 0]) < .115) & ~(por_fora & (ce[:, 2] < gola.labio_z(ce) + .010)))
    zb = Z_BOCA
    if leve:
        for ct in M.contornos(cab):
            q = cab.V[ct]
            if len(ct) > 5 and abs(q[:, 2].mean() - zb) < .008 and np.ptp(q[:, 0]) > .02:
                cab.V[ct, 2] = zb + (q[:, 2] - zb) * .30
        M.tampar(cab, .13, .06, base, lambda q: abs(q[:, 2].mean() - zb) > .008 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base
    cab.tinta = AC.mulher(RO.pintar(base, M.mistura(base[None], mao[None], np.array([.55]))[0], vale, z_olho=1.3905, z_boca=zb, z_queixo=1.293, x_olho=.0320, velho=.50, semente=6, x_boca=.0250), labio, zb, .0250, mao, 1.3905, .0320)
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#AC9F8E", "iris": c.paleta["olhos"]["base"], "pupila": "#0E0A08"})
    out["olho_E"], out["olho_D"] = (AC.olho_ao_canto(out[k]) for k in ("olho_E", "olho_D"))
    m, _ = C.mao_antebraco(c, "Left", 220 if leve else 1060, .372 if leve else .318)
    m.cor[:] = base
    nos = [c.junta[f"LeftHand{d}{i}"] for d in ("Index", "Middle", "Ring", "Pinky") for i in (1, 2, 3)]
    zc = c.junta["LeftHand"][2]

    def agua(P, cor):
        """Vermelho de água fria: cresce do cotovelo à mão, rachado no nó dos dedos."""
        t = liso(.44, .62, P[:, 0])
        cor = M.mistura(np.tile(base, (len(P), 1)), np.tile(mao, (len(P), 1)), .20 + .75 * t)
        n = sum(np.exp(-(np.linalg.norm(P - q, axis=1) / .0095) ** 2) for q in nos)
        return M.mistura(cor, np.tile(no_, (len(P), 1)), .7 * np.clip(n, 0, 1) * liso(zc - .012, zc + .004, P[:, 2]))
    m.tinta = agua
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    return out


Z_BOCA = 1.3275


def pelos(c, leve):
    """Franja curta que escapa do lenço na testa e nas têmporas, 20 na nuca, a mecha molhada colada na têmpora esquerda."""
    p = c.paleta["cabelo"]
    b, pt, ra = lin(p["base"]), lin(p["ponta"]), lin(p["raiz"])
    a = sob_o_lenco(c.alta.V)
    campo = lambda V: np.minimum(borda_cabelo(V), borda_lenco(V) + .026 - V[:, 2])  # noqa: E731
    nuca = lambda V: liso(-.03, .01, V[:, 1])  # noqa: E731
    cal, alta = K.calota(c, campo, lambda V: .0070 + .0030 * nuca(V) + .0020 * liso(.045, .065, abs(V[:, 0])) - .0035 * np.exp(-((V[:, 0] + .028 + .2 * (V[:, 2] - 1.44)) / .005) ** 2) * liso(-.09, -.12, V[:, 1]), "cabelo", b, 90 if leve else 330, telha=(.012, .09, .5, .0020, 4), voltas=2, alisar=2, sombra=.40, V=a)
    ru = M.Ruido(5, .010, 2)

    def tinta(P, cor):
        x, y, z = P.T
        u = np.where(abs(x) > .055, z * .4 + y, x + .5 * z)
        f = np.sin(u / .0021 * 2 * np.pi + 1.4 * ru(P))
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(ra, (len(P), 1)), .55 * (.5 - .5 * f))
        return M.mistura(cor, np.tile(pt, (len(P), 1)), .5 * (np.sin(u / .0137 * 2 * np.pi + ru(P * 2)) > .7)), .0006 * f
    cal.tinta = tinta
    A = c.alta.copia()
    A.V = a
    chao = M.juntar([M.Malha(m.V, m.F, sup="?") for m in (alta, A.filtra((c.peso("Head", "Neck")[np.maximum(A.F, 0)] > .5).all(1)))]).bvh()
    ms = []
    # a mecha molhada: larga, escura, colada da têmpora ao maxilar
    q = M.perto(chao, np.array([.082, -.096, 1.428]))[0]
    ms.append(K.plantar(chao, [q], [np.array([.02, -.10, -1.])], [.118], [.0125], "cabelo", (ra * 1.1, ra * 1.2, ra), 4 if leve else 9, (.0010, .0026, .0008), .30, .16, fecha=True, semente=3, giro=.05, onda=.006, massa=.85))
    # pontas soltas: têmpora direita e dois fios na nuca
    ps = [((-.083, -.092, 1.424), (-.02, -.16, -1.), .098, .0080), ((.084, -.080, 1.412), (.02, .10, -1.), .070, .0065), ((-.036, .050, 1.316), (-.55, .1, -1.), .040, .0070), ((.030, .054, 1.316), (.45, .1, -1.), .050, .0080)]
    ps = ps[:2] if leve else ps
    ms.append(K.plantar(chao, [M.perto(chao, np.array(x[0]))[0] for x in ps], [np.array(x[1]) for x in ps], [x[2] for x in ps], [x[3] * (1.4 if leve else 1) for x in ps], "cabelo", (b, b, pt), 3 if leve else 6, (.0012, .0040, .003), .35, .25, fecha=True, semente=5, giro=.2, onda=.009, massa=.8))
    so = K.sobrancelhas(c.parte("cabeca"), .0150, .0515, lambda u: 1.4125 + .0075 * np.sin(np.pi * (.12 + .68 * u)) - .0050 * u, .0062, (.0012, .0), b * .9, 4 if leve else 9, y=-.24)
    o = {"cabelo": cal, "cabelo_solto": M.juntar(ms, "cabelo_solto"), "sobrancelha": so}
    for x in o.values():
        x.W = c.w(len(x.V), Head=1) if x is not cal else C.pesos_da_pele(c, x.V, 8)
    return o


def lenco(c, leve, cabelo):
    """Da nuca para a frente: atado no alto da testa com um nó de três voltas e duas pontas tesas, como olhos de rã."""
    co = cores(c.paleta, "linho")
    um = lin(c.paleta["linho"]["testa_umida"])
    g = lambda V, c_, s_: np.exp(-(((V - np.array(c_)) / np.array(s_)) ** 2).sum(-1))  # noqa: E731
    volume = lambda V: .062 * g(V, (0, .066, 1.378), (.052, .046, .036)) + .012 * g(V, (0, .0, 1.47), (.08, .09, .05)) + .0035 + .0045 * liso(.0, .03, V[:, 2] - borda_lenco(V)) + .004 * liso(1.44, 1.49, V[:, 2])  # noqa: E731
    NO = NO_LENCO

    def tinta(P, _c):
        """Três rugas de cada lado saem do nó para trás e morrem acima da orelha; a testa está úmida."""
        x, y, z = P.T
        h = np.zeros(len(x))
        d = P - NO
        r = np.linalg.norm(d, axis=1)
        for s in (1, -1):
            a = np.degrees(np.arctan2(d[:, 2] - .15 * d[:, 1], s * x * .8 + .6 * d[:, 1] + 1e-6))
            for a0, w, f in ((-14, 7.5, 1.), (12, 8., 1.), (40, 9., .8)):
                q = (a - a0 + 60 * (r - .05)) / w
                h += f * (np.exp(-q * q) - .8 * np.exp(-((q - 1.6) / .9) ** 2)) * liso(.012, .035, r) * liso(.165, .08, r) * (s * x > -.004)
        cor = R._cor_prega(np.clip(h, -1, 1), co)
        q = np.exp(-((y + .13) / .05) ** 2 - ((z - 1.463) / .014) ** 2)
        return M.mistura(cor, np.tile(um, (len(x), 1)), .7 * q), .0042 * h
    ba, bo, alta, campo = CP.justo(c, borda_lenco, volume, "linho", co["base"], 200 if leve else 640, barra=.015, esp=.0030, n_barra=14 if leve else 30, folga=.006, dobras=1 if leve else 2, nome="lenco",
                                   peso=lambda V, b: .30 + .35 * b + .35 * liso(-.06, -.10, V[:, 1]))
    for m in (alta, ba):
        h = tinta(m.V, None)[1]
        m.V = m.V + m.normais(1) * np.clip(h, -.003, .004)[:, None] * (0 if leve else .8)
    ba.tinta = alta.tinta = tinta
    from mathutils import Vector
    h = alta.bvh().ray_cast(Vector((0, -.35, NO[2])), Vector((0, 1, 0)), .5)
    p, n = np.array(h[0]), np.array(h[1])
    no = p + n * .012
    cima = unit(np.array([0, .45, 1.]))
    ms = [AE.no_pano(no, n, cima, (.054, .040, .034), "linho", co, leve=leve, nome="lenco_no")]
    pts = []
    for s, comp, ab in ((1, .066, 40), (-1, .054, 43)):
        d0 = unit(np.array([s * np.sin(np.radians(ab)), -.10, np.cos(np.radians(ab))]))
        t = np.linspace(0, 1, 4 if leve else 7)
        Q = no + np.array([s * .020, .002, .006]) + d0 * (t * comp)[:, None] + np.array([s * .35, .55, -.3]) * (.012 * t ** 2)[:, None]
        nn = np.tile(unit(np.array([s * .15, -1., .25])), (len(Q), 1))
        pts.append(AE.fita_pano(Q, nn, lambda q: .017 + .021 * float(liso(0, .55, q)) - .012 * float(liso(.75, 1, q)), "linho", co, esp=.0060 if leve else .0024, pregas=1, fundo=lambda q: .008 - .003 * q, leve=leve, torce=.25 * s))
    n_, m = M.juntar(ms, "lenco_no"), M.juntar(pts, "lenco_pontas")
    k = liso(.010, .040, np.linalg.norm(m.V - no, axis=1))
    # por dentro da barra, do pano ao cabelo: fecha o vão da orelha e da nuca
    a = c.alta.copia()
    a.V = sob_o_lenco(a.V)
    cabeca = M.juntar([M.Malha(x.V, x.F, sup="?") for x in (a.filtra((c.peso("Head", "Neck")[np.maximum(a.F, 0)] > .5).all(1)), cabelo)]).bvh()
    ct = max(M.contornos(alta), key=len)
    Qb = M.reamostrar(alta.V[ct], n=16 if leve else 34)
    nb = np.array([M.perto(alta.bvh(), x)[1] for x in Qb])
    den = unit(np.array([0, -.03, 1.415]) - Qb)
    fu = np.array([M.perto(cabeca, x + [0, 0, .010] + d_ * .004)[0] + d_ * .003 for x, d_ in zip(Qb, den)])
    tf = AC.tapa_fresta(Qb - nb * .0035 + [0, 0, .001], fu, "cabelo", lin(c.paleta["cabelo"]["raiz"]), (0, 0, -1), "lenco_fresta")
    tf.W = c.w(len(tf.V), Head=1)
    n_.W, m.W, m.angulo = c.w(len(n_.V), Head=1), c.w(len(m.V), Head=1 - k, sec_lenco=k), 70.
    return {"lenco": ba, "lenco_barra": bo, "lenco_no": n_, "lenco_pontas": m, "lenco_fresta": tf}, alta


# ==========================================================================
# Saia que muda de sete tubos molhados para dez pregas secas
# ==========================================================================
def linha_da_agua(a):
    """z da água no ângulo a: 340 a 380, mais alta atrás."""
    a = np.asarray(a, float)
    return .352 + .012 * (1 - np.cos(a)) / 2 * 1.4 + .010 * np.sin(3 * a + .6) + .006 * np.sin(7 * a + 2)


class Molhada:
    """Mesma chamada de roupa.Saia. Em cima dez pregas; da linha da água para baixo, sete tubos grossos que caem a prumo."""

    def __init__(self, seca, molhada, linhas_t):
        self.a, self.b = seca, molhada
        self.zt, self.c, self.zbarra = seca.zt, seca.c, seca.zbarra
        self.fileira = min(linhas_t, key=lambda t: abs(seca.zt + (Z_BARRA - seca.zt) * t - .358))
        self.vao = linhas_t[1] - linhas_t[0]

    def __call__(self, th, t):
        th, t = np.broadcast_arrays(np.asarray(th, float), np.asarray(t, float))
        L = self.zt - self.zbarra(th)
        q = (self.zt - linha_da_agua(th)) / L - self.fileira     # leva uma fileira da malha para cima da linha da água
        t = t + q * liso(self.vao * 1.9, 0, np.abs(t - self.fileira))
        P1, h1 = self.a(th, t)
        P2, h2 = self.b(th, t)
        k = liso(.44, .32, P1[..., 2])
        return P1 * (1 - k)[..., None] + P2 * k[..., None], h1 * (1 - k) + h2 * k

    def colunas(self, por_prega):
        n = self.a.n * por_prega
        va, vb = self.a.vale0 % (2 * np.pi), self.b.vale1 % (2 * np.pi)
        cr = lambda v: (np.sort(v) + np.diff(np.r_[np.sort(v), np.sort(v)[0] + 2 * np.pi]) / 2)  # noqa: E731
        a, b = SP.colunas(va, cr(va), n), SP.colunas(vb, cr(vb), n)
        return a, SP.alinhar(a, b)


# ==========================================================================
# Roupa
# ==========================================================================
def _manga(c, lado, s, leve, av):
    """Larga e curta: cortada acima do cotovelo, boca de 190 com a beirada virada."""
    xs = [.236, .262, .274, .288, .307, .325, .343, .360, .3745, .3800, X_BOCA] if not leve else [.236, .262, .312, .362, X_BOCA]
    nm = 9 if leve else 16
    fg = lambda X: .010 + .006 * liso(.25, .33, X) + .006 * liso(.33, X_BOCA, X) - .010 * liso(.252, .238, X)  # noqa: E731
    dob = [(.350, .55, .016, .012, .4 + s), (.312, .8, .015, .014, 2.6 * s), (.275, .7, .015, .012, 3.4 - s)]
    g = R.manga(c, lado, xs[0], xs[-1], nm, np.array(xs), fg, dob if not leve else dob[1:2], "aveia", av, s)
    j = c.junta[lado + "Arm"]
    x = abs(g.V[:, 0])
    g.V[:, 2] -= liso(0, -.045, g.V[:, 2] - j[2]) * .016 * liso(.25, .36, x)       # o pano sobra embaixo do braço
    ra = unit(np.c_[0 * x, g.V[:, 1] - j[1], g.V[:, 2] - j[2]])
    if not leve:                                             # beirada virada de 12: volume e sulco
        g.V += ra * (.0022 * liso(.3770, .3800, x) - .0008 * np.exp(-((x - .3745) / .003) ** 2))[:, None]
    g.W = C.pesos_da_pele(c, g.V, 12)
    return g, nm


def roupa(c, leve, gola):
    p = c.paleta
    av, mo, li, mos = cores(p, "aveia"), cores(p, "molhada"), cores(p, "linho"), cores(p, "mostarda")
    o, alto = {}, {}
    # ---- vestido, corpo ----
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (ZC - .035), X_OM - abs(V[:, 0])), 1.31 - V[:, 2])  # noqa: E731

    def campo_v(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .135
        return np.minimum(dentro(V), np.where(perto, gola.decote(V, -.002), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    t = R.casca_pano(c, dentro, .008, "aveia", av["base"], voltas=30, campo=campo_v, nome="vestido_corpo")
    an = AE.Anel([t.filtra(abs(t.centros()[:, 0]) < .215)], ZC - .03, 1.17, CY, nz=36, nt=72)
    quadril = np.array([c.raio_h("tronco_pernas", np.full(72, z), an.th, (0, CY)) for z in (.74, .78, .82)])
    quadril = C.raio_convexo(an.th, np.nanmax(quadril, 0))
    an.R[0] = np.maximum(an.R[0], .30 * quadril + .70 * an.R[0])      # quase sem cintura: seixo, não violão
    an._fita().esticar(ZC - .03, 1.09)
    th, rr = np.arctan2(t.V[:, 0], -(t.V[:, 1] - CY)), np.hypot(t.V[:, 0], t.V[:, 1] - CY)
    k = liso(1.115, 1.06, t.V[:, 2]) * liso(.225, .20, abs(t.V[:, 0]))
    r2 = rr + np.maximum(an(th, t.V[:, 2]) - rr, 0) * k
    r2 = r2 - .008 * np.exp(-((t.V[:, 2] - ZC) / .022) ** 2) * (abs(t.V[:, 0]) < .25)      # a faixa aperta
    r2 = r2 - .012 * liso(ZC - .010, ZC - .024, t.V[:, 2])
    t.V[:, 0], t.V[:, 1] = np.sin(th) * r2, CY - np.cos(th) * r2

    def dobras(P, _c):
        """Franzido curto acima da faixa, ruga da axila, costura do ombro; respingo seco, mais claro, na barriga."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        h = np.zeros(len(x))
        for s in (1, -1):
            for w0, zz, dx, dz, w in ((1., 1.085, -.84, -.54, .010), (.8, 1.060, -.70, -.71, .010), (.6, 1.110, -.97, -.25, .009)):
                u, v = (s * x - .205) * dx + (z - zz) * dz, -(s * x - .205) * dz + (z - zz) * dx
                v = v + 1.3 * u * u
                h += w0 * (np.exp(-(v / w) ** 2) - .9 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.02, .02, u) * liso(.12, .03, u)
        f = a * 15 / (2 * np.pi) + .3 * np.sin(2 * a + 1) + .1 * np.sin(z * 17)
        alt = ZC + .05 + .12 * np.abs(np.sin(np.floor(f) * 12.99 + 1) * 43758.5 % 1)
        h += 1.0 * (R.onda(f) - .72) * liso(alt, ZC + .02, z)
        cor = R._cor_prega(np.clip(h, -1, 1), av)
        so = np.exp(-((gola.decote(P, -.002) - .010) / .0017) ** 2) * (np.hypot(x, y - gola.cy) < .13)
        gota = liso(.62, .80, _pingo(P)) * np.exp(-((z - .98) / .09) ** 2) * (y < CY)
        cor = M.mistura(cor * (1 - .30 * so)[:, None], np.tile(lin(p["aveia"]["risco_de_agua"]), (len(x), 1)), .5 * gota)
        return cor, .0046 * h - .0010 * so
    h = dobras(t.V, None)[1]
    t.V += t.normais(2) * (np.clip(h, -.004, .006) * 1.2 * liso(1.15, 1.06, t.V[:, 2]))[:, None]
    tl = M.reduzir(t, 420 if leve else 1500, .25 + .35 * liso(.15, .21, abs(t.V[:, 0])), uv=False)
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > -.03).astype(int))
    t.tinta = tl.tinta = dobras
    o["vestido_corpo"], alto["vestido"] = tl, t
    tb = t.bvh()
    bg = [k for k in M.contornos(t) if t.V[k][:, 2].mean() > 1.17 and abs(t.V[k][:, 0].mean()) < .05]
    Q = M.reamostrar(t.V[max(bg, key=len)], n=12 if leve else 28)
    nn = np.array([M.perto(tb, q)[1] for q in Q])
    gs = [M.varrer(Q, [(s * .004, -.0075), (-s * .0015, .0010), (s * .0010, .0030), (s * .0080, .0018)], nn, "aveia", av["base"], fechada=True, nome="vestido_gola") for s in (1, -1)]
    g = max(gs, key=lambda m: m.V[:, 2].max())
    g.cor = av["base"] * np.tile([.45, .9, 1.15, 1.], len(Q))[:, None]
    g.W = AE.pesos_de(t, g.V, 4)
    o["vestido_gola"] = g
    # do decote do vestido à gola da camisa
    a = np.arctan2(Q[:, 0], -(Q[:, 1] - gola.cy))
    r0 = np.interp(a, gola.th, gola._r0, period=2 * np.pi) + .0005
    zf = np.minimum(Q[:, 2] - .010, gola.base(a) + .004)
    tf = AC.tapa_fresta(Q - nn * .0025, np.c_[np.sin(a) * r0, gola.cy - np.cos(a) * r0, zf], "aveia", av["vale"], (0, 0, 1), "vestido_fresta")
    tf.W = AE.pesos_de(t, tf.V, 4)
    tf.W[len(Q):] = C.pesos_da_pele(c, tf.V[len(Q):], 24)
    o["vestido_fresta"] = tf
    o["gola"] = gola.malha("linho", li["base"], leve=leve)
    for lado, s in (("Left", 1), ("Right", 2)):
        k = "ED"[s - 1]
        mg, nm = _manga(c, lado, s, leve, av)
        AC.costura(tl, mg, nm, c.junta[lado + "Arm"])
        o["manga_" + k], o["manga_boca_" + k] = mg, AC.avesso_manga(mg, nm, "aveia__avesso", av["avesso"], leve)
    # ---- saia ----
    rq = AE.Anel(c.parte("tronco_pernas"), .10, .98, CY, nz=44, nt=72)
    rq.pendurar(.94)
    zb = lambda a: Z_BARRA + (Z_ATRAS - Z_BARRA) * (1 - np.cos(np.asarray(a))) / 2 + .003 * np.sin(3 * np.asarray(a))  # noqa: E731
    topo = lambda a: an(a, np.full(np.shape(a), ZC - .012)) - .005  # noqa: E731
    pr = lambda a, z: np.minimum(rq(a, np.maximum(z, .58)), .245)  # noqa: E731
    com = dict(centro=(0, CY), nasce=.35, perna=pr, folga_perna=.018)
    nl = 7 if leve else 13
    L = ZC - .012 - Z_BARRA
    ts = np.linspace(0, 1 - .026 / L, nl)
    sa = Molhada(R.Saia(ZC - .012, zb, topo, (.302, .222, -.045), n_pregas=10, fundo=.046, semente=6, irregular=.34, expoente=.72, **com),
                 R.Saia(ZC - .012, zb, topo, (.306, .226, -.045), n_pregas=7, fundo=.074, semente=11, irregular=.22, expoente=.72, **com), ts)
    fo, de = R.malha_saia(sa, 2 if leve else 4, nl, "aveia", "molhada__avesso", av, dentro=.10, esp=.006 if leve else .003, nome="vestido_saia")
    ce = fo.centros()
    molha = ce[:, 2] < linha_da_agua(np.arctan2(ce[:, 0], -(ce[:, 1] - CY)))
    fo.sup[molha] = M.sup_id("molhada")
    fo.ilha[molha] += 1
    ha = AC.tabela_da_prega(sa, .13, ZC)

    def tinta(P, _c):
        """Seco em cima; na linha da água 40 de degradê, com o risco claro da água que secou."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        zw = linha_da_agua(a) + .003 * np.sin(a * 41)
        h = ha(a, z)
        k = liso(zw + .012, zw - .028, z)
        cor = M.mistura(R._cor_prega(np.clip(h, -1, 1), av), R._cor_prega(np.clip(h, -1, 1), mo), k)
        cor = M.mistura(cor, np.tile(lin(p["aveia"]["risco_de_agua"]), (len(x), 1)), .75 * np.exp(-((z - zw - .017) / .0040) ** 2))
        fz = R.onda(a * 34 / (2 * np.pi) + .3 * np.sin(5 * a)) - .70
        k2 = fz * liso(ZC - .085, ZC - .02, z)
        d = z - zb(a)
        cor = cor * (1 - .28 * np.clip(-k2, 0, 1))[:, None] * (1 - .22 * np.exp(-((d - .0145) / .0016) ** 2))[:, None]
        return cor, .0030 * k2 - .0008 * np.exp(-((d - .0145) / .0018) ** 2)
    fo.tinta = tinta
    de.cor = de.cor * (mo["vale"] * .8 / np.maximum(av["avesso"], 1e-4))
    for m in (fo, de):
        m.W = pesos_saia(c, m.V)
    o["vestido_saia"], o["saia_avesso"], alto["saia"] = fo, de, fo
    # a barra da saia de baixo: 25 à vista
    _, b0 = sa.colunas(2)
    P_ = []
    for dz, dr in ((.055, .012), (.0, .0100), (.0, .0130), (.050, .015)):
        q, _ = sa(b0, np.full(len(b0), 1.))
        r = np.hypot(q[:, 0], q[:, 1] - CY) - dr
        z0 = zb(b0) - (Z_BARRA - Z_BAIXO) + .003 * np.sin(4 * b0)
        P_.append(np.c_[np.sin(b0) * r, CY - np.cos(b0) * r, z0 + dz])
    n = 3 if leve else 4
    m = M.grade(np.array(P_[:n]), "linho", np.array([.75, .95, .7, .5])[:n, None, None] * np.ones((n, len(b0), 1)) * li["base"] * .95, fechada=True, nome="saia_de_baixo")
    if (m.normais()[: len(b0)] * np.c_[np.sin(b0), -np.cos(b0), 0 * b0]).sum() < 0:
        m.inverter()
    m.W = pesos_saia(c, m.V)
    for i, j in ((2, 1), (3, 0))[:n - 2]:                    # o verso anda com a frente da mesma coluna: não se cruzam
        m.W[i * len(b0):(i + 1) * len(b0)] = m.W[j * len(b0):(j + 1) * len(b0)]
    o["saia_de_baixo"] = m
    # remendo do joelho direito
    from mathutils import Vector
    fb = fo.bvh()
    d = unit(np.array([-.42, -1., 0]))
    q = fb.ray_cast(Vector(np.array([0, CY, .482]) + d * .6), Vector(-d), .6)
    rm, pt = R.remendo(fo, np.array(q[0]), (-d[1], d[0], 0), (0, 0, 1), .150, .120, "aveia__remendo", lin(p["aveia"]["remendo"]), li["base"] * .9, (3, 3) if leve else (6, 5), pontos=0 if leve else 5, relevo=.0055 if leve else .0032)
    rm.W = pesos_saia(c, rm.V)
    o["remendo"] = rm
    if pt is not None:
        pt.W = pesos_saia(c, pt.V)
        o["remendo_ponto"] = pt
    # ---- faixa da cintura: duas voltas ----
    tudo = AE.Anel([t.filtra(abs(t.centros()[:, 0]) < .23), fo], ZC - .026, ZC + .026, CY, nz=9, nt=120)
    rz = lambda a, z: tudo(a, np.clip(z, ZC - .025, ZC + .025))  # noqa: E731
    fs = [R.cinto(rz, ZC - .006, .034, .0030, "linho", li["base"] * .93, 30, (0, CY), ondula=.002, dr=.0015, leve=True, tomba=lambda a: .003 * np.sin(a + .8))]
    if not leve:
        fs.append(R.cinto(rz, ZC + .008, .030, .0026, "linho", li["base"] * .98, 30, (0, CY), ondula=.002, dr=.0045, leve=True, tomba=lambda a: -.004 * np.sin(a + .4)))
    else:
        fs = [R.cinto(rz, ZC, .045, .0045, "linho", li["base"] * .96, 18, (0, CY), ondula=.002, leve=True)]
    fx = M.juntar(fs, "faixa")
    fx.W = AE.pesos_de(t, fx.V, 8)
    o["faixa"] = fx
    # ---- manto ----
    o.update(_manto(c, t, fo, fx, mos, leve, alto))
    o.update(_pes(c, p, li, leve))
    return o, alto


_pingo_ru = M.Ruido(23, .035, 3)


def _pingo(P):
    return .5 + .5 * _pingo_ru(P)


def _manto(c, t, saia, faixa, co, leve, alto):
    base = M.juntar([M.Malha(m.V, m.F, sup="?") for m in (t.filtra(abs(t.centros()[:, 0]) < .27), saia.filtra(saia.centros()[:, 2] > .75), faixa)])
    chao = _estofo(t, faixa)
    n = 21 if leve else 40
    cols = [-1, -.62, -.33, .02, .33, .62, 1] if leve else [-1, -.90, -.62, -.42, -.33, -.24, 0, .24, .33, .42, .62, .90, 1]
    A, B = MT.Meia(chao, 1, n, cols), MT.Meia(chao, -1, n, cols)
    folga = .0080 if leve else .0055
    fu = .010 if leve else .013
    # beira de dentro das duas metades no meio dos rins: o mesmo pano
    for x in ("P", "N"):
        a, b = getattr(A, x), getattr(B, x)
        a[0] = b[0] = .5 * (a[0] + b[0])
        a[0, :, 0] = b[0, :, 0] = 0
    vest = M.juntar([M.Malha(m.V, m.F, sup="?") for m in (t, faixa)]).bvh()
    for a in (A, B):                                         # a roupa de verdade, sem o alisado, nunca fura a faixa
        a.sobre(vest, lambda t_: 1., .0030)
    kf = lambda t_: float(abs(t_ - A.k_frente) < .13)  # noqa: E731
    kc = lambda t_: float(abs(t_ - A.k_costas) < .11)  # noqa: E731
    fim = lambda t_: float(t_ < .16)  # noqa: E731
    solto = lambda a: _bvh(MT.superficie(a, folga, a.dobra(fu)))  # noqa: E731
    A.sobre(solto(B), kf)                                    # no peito a que vem da esquerda passa por cima
    B.sobre(solto(A), kc)                                    # nas costas, a da direita
    cauda = [M.Malha(m.V, m.F, sup="?") for m in (_pedaco(a, folga, fu, .90) for a in (A, B))]
    b2 = M.juntar(cauda).bvh()
    for a in (A, B):                                         # nos rins o pano passa por cima das próprias pontas
        a.sobre(b2, fim)
    ms = []
    for k, a in (("E", A), ("D", B)):
        outra = B if a is A else A
        m = MT.malha(a, folga, "mostarda", co, leve, fu, M.juntar([M.Malha(vm.V, vm.F, sup="?") for vm in (t, faixa)] + [M.grade(MT.superficie(outra, folga, outra.dobra(fu))[q], "?") for q in _por_cima(a, outra, A)]).bvh())
        W = AE.pesos_de(t, m.V, 10)
        for s in ("Left", "Right"):                          # o ombro do manto segue no máximo 30% do braço
            i, j = c.i(s + "Arm"), c.i(s + "Shoulder")
            sobra = np.maximum(W[:, i] + W[:, c.i(s + "ForeArm")] - .30, 0)
            W[:, c.i(s + "ForeArm")] = 0
            W[:, i] = np.minimum(W[:, i], .30)
            W[:, j] += sobra
        m.W = W / W.sum(1, keepdims=True)
        S = MT.superficie(a, folga, a.dobra(fu))
        m._beira = np.vstack([S[:, 0], S[:, -1]])
        m.angulo = 75.
        ms.append(m)
        alto["manto_" + k] = m
    o = {"manto_E": ms[0], "manto_D": ms[1]}
    alto["manto"] = ms
    # nó e duas pontas nos rins
    q = np.concatenate([MT.superficie(a, folga, a.dobra(fu))[0] for a in (A, B)])
    y0 = q[:, 1].max()
    no = np.array([0, y0 + .012, .950])
    nm = AE.no_pano(no, (0, 1, .05), (0, 0, 1), (.070, .050, .038), "mostarda", co, leve=leve, nome="manto_no")
    nm.W = AE.pesos_de(t, nm.V, 8)
    pts = []
    ch = M.juntar([base, *[M.Malha(m.V, m.F, sup="?") for m in ms]]).bvh()
    chs = M.juntar([M.Malha(m.V, m.F, sup="?") for m in (saia, *ms)]).bvh()
    del ch
    for s, comp, dx, tw in ((1, .250, .055, .22), (-1, .200, -.060, -.18)):
        Q = AE.queda_de_ponta(no + [s * .014, .010, -.012], chs, comp, dx, folga=.008, n=5 if leve else 9, solta=.006)
        pts.append(AE.fita_pano(Q, np.tile([s * .12, 1., .08], (len(Q), 1)), lambda x: .030 + .045 * float(liso(0, .5, x)) - .006 * float(liso(.9, 1, x)), "mostarda", co, esp=.0070 if leve else .0036, pregas=1 if leve else 2, fundo=lambda x: .012 - .004 * x, leve=leve, torce=tw))
    pm = M.juntar(pts, "manto_pontas")
    k = liso(.012, .075, no[2] - pm.V[:, 2])
    pm.W = AE.pesos_de(t, pm.V, 8) * (1 - k)[:, None] + c.w(len(pm.V), sec_manto=k)
    pm.angulo = 70.
    o["manto_no"], o["manto_pontas"] = nm, pm
    return o


def _por_cima(a, outra, A):
    """Trechos da outra metade que ficam por baixo desta: peito para a da esquerda, costas para a da direita, e as pontas nos rins."""
    t = outra.t
    k = outra.k_frente if a is A else outra.k_costas
    return [np.abs(t - k) < .13, t > .90]


def _pedaco(a, folga, fu, t0):
    S = MT.superficie(a, folga, a.dobra(fu))
    return M.grade(S[a.t >= t0], "?")


def _bvh(S):
    return M.grade(S, "?").bvh()


def _estofo(t, faixa):
    """O que o manto sente por baixo: a roupa alisada, para fazer ponte no busto e nas dobras."""
    b = t.copia()
    b.alisar(14, .5)
    b.V = M.afastar(b.V, t.bvh(), .0015, 2)
    return M.juntar([M.Malha(b.V, b.F, sup="?"), M.Malha(faixa.V, faixa.F, sup="?")]).bvh()


def _pes(c, p, li, leve):
    """Sapatos largos e chatos (bico de 112), meias de linho."""
    couro, molh = lin(p["couro"]["base"]), lin(p["couro"]["molhado"])
    o = {}
    to = c.junta["LeftFoot"]
    vi = [((to[0], -.135, .040), (0, .95, .3), .006, .0015, .045)]
    b, balta = R.calcado(c, "Left", .078, .005, .006, "couro", couro, 84 if leve else 330, 30 if leve else 84, vincos=vi, boca=lambda V: np.interp(V[:, 1], [to[1] - .085, to[1] - .05, to[1], to[1] + .05], [.062, .070, .073, .077]), larg_sola=.003)
    y0 = b.V[:, 1].min()
    bico = b.V[b.V[:, 1] < y0 + .09]
    xm, larg = (bico[:, 0].min() + bico[:, 0].max()) / 2, np.ptp(bico[:, 0])
    for m in (b, balta):
        k = 1 + (max(.112 / larg, 1.) - 1) * liso(y0 + .16, y0 + .07, m.V[:, 1])
        m.V[:, 0] = xm + (m.V[:, 0] - xm) * k
        m.V[:, 2] *= 1 - .10 * liso(y0 + .11, y0 + .04, m.V[:, 1]) * (m.V[:, 2] > .012)

    def tinta(P, cor):
        z = P[:, 2]
        cor = M.mistura(np.tile(couro, (len(P), 1)), np.tile(molh, (len(P), 1)), liso(.036, .024, z + .004 * np.sin(P[:, 1] * 90)))
        cor = M.mistura(cor, np.tile(lin(p["couro"]["quina"]), (len(P), 1)), .5 * liso(y0 + .05, y0 + .005, P[:, 1]) * (z > .03))
        return cor * (1 - .5 * np.exp(-((z - .0075) / .0022) ** 2))[:, None]
    b.tinta = tinta
    o["sapato_E"], o["sapato_D"] = b, b.espelhar(c.ossos)
    me = R.calca(c, "Left", .34, .060, 6 if leve else 10, [.34, .20, .060] if leve else [.34, .25, .16, .11, .060], .004, "linho", dict(li, base=li["base"] * .80), [], 1, nome="meia")
    o["meia_E"], o["meia_D"] = me, me.espelhar(c.ossos)
    if not leve:                                             # tira com nó por fora
        bb = M.juntar([balta, me]).bvh()
        lp, ln = [], []
        for g in np.radians(np.linspace(-95, 95, 9)):
            e, d = np.array([to[0], to[1] - .050, .030]), np.array([np.sin(g), 0, np.cos(g)])
            r = M.mais_longe(bb, e, d, .12)
            lp.append(e + d * ((r if np.isfinite(r) else .035) + .0010))
            ln.append(d)
        T_ = M.juntar([M.varrer(np.array(lp), [(-.006, -.001), (-.005, .0022), (.005, .0022), (.006, -.001)], np.array(ln), "couro", lin(p["couro"]["vinco"]) * 1.6, tampas=False),
                       R.no(lp[6] + ln[6] * .004, ln[6], .0065, "couro", lin(p["couro"]["quina"]))], "tira")
        T_.W = C.pesos_da_pele(c, T_.V, 16)
        o["tira_E"], o["tira_D"] = T_, T_.espelhar(c.ossos)
    return o


def cordel_lugar(c, saia, faixa):
    """y da laçada: o cordel pende reto do lado de fora da faixa e da saia, com 5 de folga ao pano no ponto mais saído. mm."""
    from mathutils import Vector
    b = M.juntar([M.Malha(m.V, m.F, sup="?") for m in (saia, faixa)]).bvh()
    x, z = CORDEL
    ys = [(zz, b.ray_cast(Vector((x + dx, -.6, zz)), Vector((0, 1, 0)), .7)[0]) for zz in np.linspace(z + .02, .53, 24) for dx in (-.010, 0, .010)]
    return [(round(zz, 3), round(q.y * 1000)) for zz, q in ys if q is not None]


