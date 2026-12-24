"""As peças do Soeiro, de dentro para fora: chama os módulos comuns com as medidas dele. A capa, a almofada e a corda estão em capa.py."""
import numpy as np

import props as PR
from comum import acabamento as AC, avental as AE, bocas as BO, cabeca_pano as CP, corpo as C, malha as M, mechas as K, rosto as RO, roupa as R, saia_perna as SP
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
ZC, CY = 1.060, -.030                        # cinto, eixo do tronco
Z_BARRA, Z_FENDA = .620, .780                # barra e fundo da abertura dos lados (160)
Z_EM = 1.372                                 # onde o tronco em grade emenda na casca dos ombros
X_OM = .236                                  # costura do ombro
X_MANGA, X_VIRA = .744, .702                 # boca da manga e onde a volta dela começa
Z_CANO = .400                                # boca da bota
N_PREGAS = 10
Z1, Z2 = .930, .775                          # pivôs da túnica
CHAPEU = (0., -.054, 1.779)                  # centro da copa no plano da aba
Z_BOCA, Z_OLHO, Z_QUEIXO = 1.670, 1.744, 1.618
S_PALMA, S_APOIO = 680., 1050.
RAIO_CABO = float(PR.raio(S_PALMA)) / 1000
# pose parada, em metros: palma na vara, eixo da vara na calha da almofada, palma na corda
D_VARA = np.array([-.20, .49, .848]) / np.linalg.norm([-.20, .49, .848])
APOIO = np.array([-.215, -.082, 1.532]) + np.array([-.001, -.0100, .0058]) + D_VARA * .052      # o design mais o que o ombro medido pediu
MAO_VARA = APOIO - D_VARA * (S_APOIO - S_PALMA) / 1000
MAO_CORDA = np.array([.170, -.190, 1.130])
EIXO_CORDA = unit(np.array([[-.72, -.10, .62]]))[0]

MACROS = {"weight": .72, "muscle": .80}
ALVOS = {"torso/measure-waist-circ-incr": .9, "stomach/stomach-pregnant-incr": .10, "torso/torso-scale-depth-incr": .40, "neck/neck-scale-horiz-incr": .60, "neck/neck-scale-vert-decr": .35, "head/head-age-incr": .60, "head/head-fat-incr": .20,
         "chin/chin-bones-incr": .35, "eyes/l-eye-bag-incr": .40, "eyes/r-eye-bag-incr": .45, "eyes/l-eye-scale-incr": .35, "eyes/r-eye-scale-incr": .35, "eyebrows/eyebrows-trans-down": .30,
         "legs/l-lowerleg-muscle-incr": .30, "legs/r-lowerleg-muscle-incr": .30}

TUNICA = ["sec_tunica_FE", "sec_tunica_FD", "sec_tunica_F", "sec_tunica_T", "sec_tunica_TT"]
NOMES = ["sec_arma", "sec_pano_1", "sec_pano_A", "sec_pano_B", "sec_chapeu", "sec_capa_F", "sec_capa_T"] + TUNICA
VOLTA = {"sec_arma": {"RightHand": 1}, "sec_pano_1": {"RightHand": 1}, "sec_pano_A": {"RightHand": 1}, "sec_pano_B": {"RightHand": 1}, "sec_chapeu": {"Head": 1},
         "sec_capa_F": {"Spine2": .75, "RightArm": .25}, "sec_capa_T": {"Spine2": .75, "RightArm": .25},
         "sec_tunica_FE": {"LeftUpLeg": .65, "Hips": .35}, "sec_tunica_FD": {"RightUpLeg": .65, "Hips": .35}, "sec_tunica_F": {"LeftUpLeg": .25, "RightUpLeg": .25, "Hips": .5},
         "sec_tunica_T": {"LeftUpLeg": .2, "RightUpLeg": .2, "Hips": .6}, "sec_tunica_TT": {"LeftUpLeg": .2, "RightUpLeg": .2, "Hips": .6}}


def ossos(c):
    pd = palma(c, "Right", RAIO_CABO)
    A = np.array(PR.matriz_na_tpose(tuple(1000 * pd)))
    no = lambda x, y, z: (A @ np.array([x / 1000, y / 1000, z / 1000, 1]))[:3]  # noqa: E731
    p1, pa, pb = (no(*PR.PIVOS[k][0]) for k in ("sec_pano_1", "sec_pano_A", "sec_pano_B"))
    dz = np.array([0, 0, .10])
    L = [("sec_arma", "RightHand", pd, pd + A[:3, 1] * .10, A[:3, 2]), ("sec_pano_1", "sec_arma", p1, p1 - dz * 1.4, (0, -1, 0)), ("sec_pano_A", "sec_pano_1", pa, pa - dz * 3, (0, -1, 0)), ("sec_pano_B", "sec_pano_1", pb, pb - dz * 3, (0, -1, 0)),
         ("sec_chapeu", "Head", CHAPEU, (0, CHAPEU[1], CHAPEU[2] + .10), (0, -1, 0)),
         ("sec_capa_F", "Spine2", (-.250, -.110, 1.330), (-.265, -.135, 1.190), (0, -1, 0)), ("sec_capa_T", "Spine2", (-.250, .110, 1.330), (-.265, .135, 1.190), (0, 1, 0)),
         ("sec_tunica_FE", "Hips", (.100, -.130, Z1), (.125, -.185, Z_BARRA), None), ("sec_tunica_FD", "Hips", (-.100, -.130, Z1), (-.125, -.185, Z_BARRA), None),
         ("sec_tunica_F", "Hips", (0, -.150, Z1), (0, -.200, Z_BARRA), None), ("sec_tunica_T", "Hips", (0, .130, Z1), (0, .165, Z2), None), ("sec_tunica_TT", "sec_tunica_T", (0, .165, Z2), (0, .185, Z_BARRA), None)]
    return L


def cores(c, k, pre=""):
    """base, vale, crista, avesso de `cores_pintadas`; `pre` escolhe a variante (gola, almofada, calca)."""
    d = c.design["cores_pintadas"][k]
    g = lambda n, r: lin(d[n]) if n in d else r  # noqa: E731
    b = lin(d[pre or "base"])
    p = pre + "_" if pre else ""
    return dict(base=b, vale=g(p + "vale", b * .5), crista=g(p + "crista", b * 1.2), avesso=g("avesso", b * .4) if not pre else b * .4)


def pesos_tronco(c, V):
    P = V.copy()
    P[:, 2] = np.maximum(P[:, 2], ZC)
    return C.so_tronco(c, C.pesos_da_pele(c, P, 60, c.peso("Spine", "Spine1", "Spine2", "Hips") > .6), .0)


def pesos_tunica(c, V, folha=0):
    """Do cinto à barra: `saia_perna.pesos_centro`. `folha` (+1 frente, -1 costas): abaixo da abertura cada folha é só do lado dela."""
    z = V[:, 2]
    h = liso(ZC - .005, .985, z)[:, None]
    W = pesos_tronco(c, V * [1, 1, 0] + [0, 0, ZC])
    Q = V - np.c_[0 * z, folha * .055 * liso(Z_FENDA + .04, Z_FENDA - .06, z), 0 * z]
    return W * (1 - h) + h * SP.pesos(c, Q, CY, Z1, Z2, centro=dict(pre="sec_tunica_", largura=.090, troca=.060, lado=.140, coxa_lado=.50, coxa_atras=.36))


# ==========================================================================
# Pele, olhos, mãos, cabelo e barba
# ==========================================================================
def gola_de(c, leve=False):
    return CP.Gola(c, 1.530, 1.580, .018, .0080, .0016, -.022, fundo=.045, colunas=16 if leve else 26, lado=.036)


def campo_cabelo(V):
    """Linha do cabelo: testa, têmpora, costeleta, volta da orelha, nuca."""
    x, y, z = V.T
    ax = abs(x)
    zl = np.interp(y, [-.150, -.138, -.118, -.100, -.084, -.070, -.052, -.030, -.012, .004, .020, .05], [1.800, 1.798, 1.790, 1.776, 1.752, 1.704, 1.704, 1.748, 1.692, 1.645, 1.618, 1.612])
    f = z - zl
    o = np.sqrt(((y + .040) / .021) ** 2 + ((z - 1.722) / .038) ** 2) - 1
    f = np.where(ax > .062, np.minimum(f, o * .022), f)
    return f + .004 * np.sin(ax * 170 + 1) * (y < -.11)


def campo_barba(V):
    """Barba curta: queixo e linha do maxilar, sobe rala à costeleta; buço fino."""
    x, y, z = V.T
    ax = abs(x)
    alto = np.interp(y, [-.165, -.150, -.130, -.110, -.090, -.070, -.055], [1.657, 1.656, 1.659, 1.666, 1.688, 1.710, 1.712])
    baixo = np.interp(y, [-.160, -.130, -.100, -.080, -.060], [1.618, 1.613, 1.620, 1.628, 1.640])
    f = np.minimum(np.minimum(alto - z, z - baixo), -.050 - y)
    labio = np.sqrt((x / .027) ** 2 + ((z - 1.6640) / .0078) ** 2) - 1
    f = np.minimum(f, np.where(y < -.12, labio * .010, 9))
    buco = np.where((ax < .034) & (y < -.13), np.minimum(1.6900 - .16 * ax - z, z - 1.6775 + .10 * ax), -9)
    return np.maximum(f, buco) + .0012 * np.sin(ax * 420 + z * 300)


OLHO_DENSO = (.64, .34)                          # malha a mais nas pálpebras: sem ela o contorno sai diferente de cada lado


def pele(c, leve, gola):
    p = c.design["cores_pintadas"]["pele"]
    base, claro, vale = (lin(p[k]) for k in ("base", "sob_o_chapeu", "vale"))
    quei = base * .82 + vale * .16
    olho = lambda V: np.exp(-(np.linalg.norm((np.abs(V) * [1, 0, 1] + V * [0, 1, 0] - [.034, -.125, Z_OLHO]) * [1, .5, 1.5], axis=1) / .020) ** 4)  # noqa: E731
    cab, _ = C.cabeca(c, 610 if leve else 2300, 1.465, ajuste=gola.recuar, esconder=lambda V: liso(.004, .020, campo_cabelo(V)) - OLHO_DENSO[bool(leve)] * olho(V), orelha=.25 if leve else .35)
    ce = cab.centros()
    gola.decote(ce)
    fora = np.hypot(ce[:, 0], ce[:, 1] - gola.cy) > np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi) - .002
    cab = cab.filtra((ce[:, 2] > gola.labio_z(ce) - gola.fundo - .012) & (abs(ce[:, 0]) < .115) & ~(fora & (ce[:, 2] < gola.labio_z(ce) + (-.034 if leve else .010))))
    th = np.arctan2(cab.V[:, 0], -(cab.V[:, 1] - gola.cy))   # o que sobrou do trapézio fica sempre por dentro da tira
    rv = np.hypot(cab.V[:, 0], cab.V[:, 1] - gola.cy)
    lim = np.interp(th, gola.th, gola._r0, period=2 * np.pi) - (.0095 if leve else .0065)
    ab = cab.V[:, 2] - gola.labio_z(cab.V)
    k = np.where(ab < .014, np.minimum(1, lim / np.maximum(rv, 1e-6)), 1)
    # e anda com a gola: com o peso do ombro voltaria a sair quando ele sobe
    G_ = _peso_gola(c, gola)
    q = np.maximum(liso(.002, -.012, ab), liso(1., .97, k))[:, None]
    cab.W = cab.W * (1 - q) + np.stack([np.interp(th, gola.th, w, period=2 * np.pi) for w in G_.T], 1) * q
    cab.V[:, 0] *= k
    cab.V[:, 1] = gola.cy + (cab.V[:, 1] - gola.cy) * k
    boca = np.unique(np.concatenate([np.array(k) for k in M.contornos(cab)]))      # os dois lábios encostam: boca fechada
    q = cab.V[boca]
    boca = boca[(abs(q[:, 0]) < .027) & (q[:, 2] > Z_BOCA - .010) & (q[:, 2] < Z_BOCA + .0075) & (q[:, 1] < -.125)]
    cab.V[boca, 2] = Z_BOCA - .0005 + (cab.V[boca, 2] - Z_BOCA) * (.25 if leve else .08)
    if leve:
        M.tampar(cab, .15, .06, base, lambda q: abs(q[:, 2].mean() - Z_BOCA) > .012 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base
    f = RO.pintar(base, quei, vale, claro, z_olho=Z_OLHO, z_boca=Z_BOCA, z_queixo=Z_QUEIXO, barba=lin(p["barba"]), chapeu=1.776, velho=.55, lado_fundo=1)
    ra = lin(c.design["cores_pintadas"]["cabelo"]["raiz"])

    def tinta(P, cor):
        cor = f(P, cor)
        cor = M.mistura(cor, np.tile(lin(p["barba"]) * .85, (len(P), 1)), .55 * liso(-.010, .006, campo_barba(P)))
        if leve:                                             # na leve o buço é pintado: em malha seriam dois remendos
            cor = M.mistura(cor, np.tile(lin(p["barba"]) * .80, (len(P), 1)), .85 * liso(-.001, .002, campo_barba(P)) * liso(1.6625, 1.6645, P[:, 2]) * (P[:, 1] < -.128))
        return M.mistura(cor, np.tile(ra * 1.3, (len(P), 1)), .75 * liso(-.006, .004, campo_cabelo(P)))
    cab.tinta = tinta
    c.rosto_bvh = cab.bvh()
    out = {"cabeca": cab}
    ol = c.design["cores_pintadas"]["olhos"]["base"]
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#8E8375", "iris": ol, "pupila": "#0E0C0A"})
    out["olho_E"], out["olho_D"] = (AC.olho_ao_canto(out[k]) for k in ("olho_E", "olho_D"))
    m, _ = C.mao_antebraco(c, "Left", 170 if leve else 740, X_MANGA - .026)
    n = m.normais()
    nos = np.zeros(len(m.V))
    for d in ("Index", "Middle", "Ring", "Pinky"):
        for i in (1, 2, 3):
            nos += np.exp(-(np.linalg.norm(m.V - c.junta[f"LeftHand{d}{i}"], axis=1) / .009) ** 2)
    m.cor = np.tile(base * .45 + quei * .55, (len(m.V), 1)) * (1 - .20 * np.clip(nos, 0, 1) * (n[:, 2] > 0))[:, None]
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    return out


def pelos(c, leve):
    p = c.design["cores_pintadas"]["cabelo"]
    b, pt, ra = (lin(p[k]) for k in ("base", "ponta", "raiz"))
    marca = lambda V: np.exp(-((V[:, 2] - (CHAPEU[2] + .004 + .05 * (V[:, 1] + .055))) / .008) ** 2)  # noqa: E731
    alt = lambda V: .0085 - .0035 * marca(V) + .0070 * liso(1.755, 1.700, V[:, 2]) * liso(-.02, .01, V[:, 1])  # noqa: E731
    cal, alta = K.calota(c, campo_cabelo, alt, "cabelo", b, 90 if leve else 380, telha=(.012, .070, .5, .0024, 4), voltas=2, alisar=3, sombra=.42)
    ru = M.Ruido(5, .012, 2)
    cinza = pt

    def tinta(P, cor):
        x, y, z = P.T
        a = np.arctan2(x, y - .010)
        f = np.sin(a * 62 + 2.0 * ru(P) + 40 * (z - 1.7) * np.sign(x))
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(ra, (len(P), 1)), .55 * (.5 - .5 * f))
        cor = M.mistura(cor, np.tile(cinza, (len(P), 1)), .70 * (np.sin(a * 31 + ru(P * 2)) > .70))      # um fio em quatro
        return cor * (1 - .32 * marca(P))[:, None], .0006 * f
    cal.tinta = tinta
    chao = alta.bvh()
    r = np.random.default_rng(3)
    Q, D, L = [], [], []
    for s in (1, -1):
        for y, z, l_ in ((-.104, 1.780, .036), (-.088, 1.762, .038), (-.012, 1.712, .042), (.004, 1.684, .044), (.022, 1.660, .044)):
            q, _, _ = M.perto(chao, np.array([s * .09, y, z]))
            Q.append(q), D.append(np.array([s * .05, .25 if y < -.05 else .05, -1.])), L.append(l_ * r.uniform(.85, 1.15))
    for x in (-.034, -.012, .012, .034):
        q, _, _ = M.perto(chao, np.array([x, .06, 1.650]))
        Q.append(q), D.append(np.array([x * .8, 0, -1.])), L.append(.042)
    o = {"cabelo": cal}
    if not leve:
        o["cabelo_mechas"] = K.plantar(chao, Q, D, L, .019, "cabelo", (ra, b, pt * .9), 3, (-.003, .0030, .0008), .15, .22, semente=4, giro=.2)
    pele_ = c.parte("cabeca")
    ab = lambda V: .0045 + .0030 * liso(1.655, 1.625, V[:, 2]) * liso(-.10, -.14, V[:, 1])  # noqa: E731
    cb = lin(c.design["cores_pintadas"]["pele"]["barba"])
    ba, _ = K.calota(c, (lambda V: np.minimum(campo_barba(V), np.maximum(1.6630 - V[:, 2], V[:, 1] + .128))) if leve else campo_barba, ab, "cabelo", cb, 60 if leve else 220, telha=(.010, .030, .5, .0016, 6), voltas=2, alisar=2, sombra=.40, nome="barba")
    rb = M.Ruido(9, .006, 2)

    def tinta_b(P, cor):                                     # pelo curto, para baixo, com um fio cinza em quatro
        f = np.sin(P[:, 0] * 1500 + 3 * rb(P) + P[:, 2] * 260 * np.sign(P[:, 0]))
        cor = M.mistura(np.tile(cb, (len(P), 1)), np.tile(b * .9, (len(P), 1)), .50 * (.5 - .5 * f))
        return M.mistura(cor, np.tile(lin("#8F867B"), (len(P), 1)), .45 * (rb(P * 1.7) > .35)), .0004 * f
    ba.tinta = tinta_b
    o["barba"] = ba
    o["sobrancelha"] = K.sobrancelhas(getattr(c, "rosto_bvh", pele_), .0105, .0520, lambda u: 1.7552 + .0034 * np.sin(np.pi * (.05 + .72 * u)) - .0030 * u, .0098, (0., .0012), b * .85, 4 if leve else 9, y=-.24)
    so = o["sobrancelha"]
    chao_ = getattr(c, "rosto_bvh", pele_)
    T = so.tris()[0]
    for _ in range(3):                                       # onde a pele ainda passa pela fita, a fita sai
        for w in ((1, 1, 1), (1, 1, 0), (0, 1, 1), (1, 0, 1)):
            for t in T:
                q = (np.array(w)[:, None] * so.V[t]).sum(0) / sum(w)
                h = chao_.ray_cast(M.Vector((q[0], -.24, q[2])), M.Vector((0, 1, 0)), .3)[0]
                if h is not None and q[1] > h[1] - .0004:
                    so.V[t, 1] -= q[1] - h[1] + .0005
    for x in o.values():
        x.W = c.w(len(x.V), Head=1)
    cal.W = C.pesos_da_pele(c, cal.V, 8)
    return o


# ==========================================================================
# Túnica, cinto, calça e botas
# ==========================================================================
def roupa(c, leve, gola):
    pe, co = cores(c, "pedra"), cores(c, "couro")
    cq = c.design["cores_pintadas"]
    co["vale"], co["crista"] = lin(cq["couro"]["vinco"]), lin(cq["couro"]["quina"])
    cal = lin(cq["pedra"]["cal"])
    o, alto = {}, {}
    rb = AE.Anel(c.parte("tronco_pernas"), .58, 1.40, CY, nz=56, nt=96)
    rcin = lambda a: rb(a, np.full(np.shape(a), ZC)) + .0065  # noqa: E731   (o cinto aperta 8)
    zb = lambda a: Z_BARRA + .004 * np.sin(2 * np.asarray(a) + 1) + .003 * np.sin(5 * np.asarray(a))  # noqa: E731
    fr_tr = lambda a: np.cos(np.asarray(a)) ** 2  # noqa: E731
    sa = R.Saia(ZC, zb, rcin, (.282, .205, CY + .004), N_PREGAS, .042, semente=8, centro=(0, CY), nasce=.30, irregular=.45, perna=lambda a, z: rb(a, np.maximum(z, .60)), folga_perna=.016,
                calma=lambda a, t: .72 + .28 * fr_tr(a), expoente=.62)
    J = c.junta["LeftArm"]
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (Z_EM - .05), X_OM + .03 - abs(V[:, 0])), 1.62 - V[:, 2])  # noqa: E731

    def campo(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .155
        d = np.minimum(np.minimum(V[:, 2] - Z_EM, X_OM - abs(V[:, 0])), 1.62 - V[:, 2])
        return np.minimum(d, np.where(perto, gola.decote(V, -.001), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    fg = lambda V: .0085 + .0120 * liso(1.510, 1.400, V[:, 2]) * liso(.22, .15, abs(V[:, 0]))  # noqa: E731
    t = R.casca_pano(c, dentro, fg, "pedra", pe["base"], voltas=22, campo=campo, nome="tunica_corpo")
    t.W = C.pesos_da_pele(c, t.V, 50)
    k = liso(Z_EM + .085, Z_EM + .004, t.V[:, 2])[:, None]
    t.W = t.W * (1 - k) + pesos_tronco(c, t.V) * k
    an = AE.Anel([t], Z_EM + .0005, Z_EM + .030, CY, nz=5, nt=96)
    rt = lambda a: an(a, np.full(np.shape(a), Z_EM + .002))  # noqa: E731

    def rugas(P):
        """Fios tensos do ombro à axila e ao peito; queda larga das espáduas."""
        x, y, z = P.T
        ax = abs(x)
        h = np.zeros(len(x))
        for s, x0, z0, dx, dz, w, f in ((1, .160, 1.462, -.62, -.78, .011, 1.), (-1, .162, 1.458, -.70, -.71, .011, .9), (1, .125, 1.478, -.40, -.92, .013, .6), (-1, .122, 1.478, -.35, -.93, .012, .7), (1, .185, 1.440, -.80, -.60, .011, .8)):
            u, v = (s * x - x0) * dx + (z - z0) * dz, -(s * x - x0) * dz + (z - z0) * dx
            v = v + .7 * u * u
            h += f * np.where(y < CY, 1., .75) * (np.exp(-(v / w) ** 2) - .85 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.03, .03, u) * liso(.26, .10, u)
        a = np.arctan2(x, -(y - CY))
        return h + .35 * (R.onda(a * 5 / (2 * np.pi) + .2) - .62) * liso(1.45, 1.30, z) * (ax < .22)
    desb = pe["crista"]

    def tinta(P, _c):
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        h = rugas(P)
        fase, _ = sa._fase(a, 0 * a)
        pr = (R.onda(fase) - .62) * liso(1.20, 1.08, z)
        cor = R._cor_prega(np.clip(h + 1.6 * pr, -1, 1), pe)
        cor = M.mistura(cor, np.tile(desb, (len(x), 1)), .55 * liso(1.46, 1.54, z) * liso(.02, .08, x))      # o ombro esquerdo desbotou
        so = np.exp(-((gola.decote(P, -.001) - .010) / .0017) ** 2) * (np.hypot(x, y - gola.cy) < .155)
        co_ = np.exp(-((abs(x) - X_OM + .001) / .0016) ** 2)
        return cor * (1 - .26 * so - .34 * co_)[:, None], .0045 * np.clip(h, -1, 1) - .0010 * so - .0012 * co_
    t.V += t.normais(2) * (np.clip(rugas(t.V), -.9, 1.1) * .0095 * liso(Z_EM, Z_EM + .03, t.V[:, 2]))[:, None]
    # grade do peito ao cinto, com 30 de franzido em cima dele
    a0, _ = sa.colunas(3 if leve else 4)
    nc = len(a0)
    fase, _ = sa._fase(a0, 0 * a0)
    on = R.onda(fase) - .60
    sobra = .60 + .40 * fr_tr(a0)
    zp = ZC + .006 - .008 * on                               # o pano mal passa do alto do cinto
    rc, r_t = rcin(a0), rt(a0)
    P_, Hh = [], []
    for q in (0., .22, .44, .64, .80, .92) if not leve else (0., .55, .93):
        z = Z_EM + (zp + .030 - Z_EM) * q
        r = r_t
        if q:
            r = np.maximum(r_t - .34 * np.maximum(r_t - (rc + .024 * sobra), 0) * liso(.1, .9, q), rc + .024 * sobra * liso(.15, .95, q))
            r = np.maximum(r, rb(a0, z) + .011)
        amp = .0185 * liso(.35, .95, q)
        P_.append((r + amp * on, z)), Hh.append(np.clip(on * 2.2 * liso(.30, .9, q), -1, 1))
    ru_, zu = P_[-1]
    for dr, dz, kk in ((-.002, -.013, 1.), (-.010, -.021, .6)) if not leve else ((-.004, -.017, .8),):
        P_.append((np.maximum(ru_ + dr, rc + .004), zu + dz)), Hh.append(np.clip(on * 2 * kk, -1, 1) - (1 - kk) * .8)
    P_.append((rc - .0010, np.full(nc, ZC + .006))), Hh.append(-np.ones(nc))
    G = np.array([np.c_[np.sin(a0) * r, CY - np.cos(a0) * r, np.broadcast_to(z, nc)] for r, z in P_])
    Hh = np.array(Hh)
    g = M.grade(G, "pedra", R._cor_prega(Hh, pe), fechada=True, nome="tunica_cintura")
    ce = g.centros()
    if (np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])[:nc] * unit((ce - [0, CY, 0]) * [1, 1, 0])[:nc]).sum() < 0:
        g.inverter()
    g.W = pesos_tronco(c, g.V)

    def tinta_g(P, _c):
        cor, rel = tinta(P, _c)
        k_ = .60 * liso(ZC + .034, ZC + .014, P[:, 2])
        return M.mistura(cor, np.tile(pe["vale"], (len(P), 1)), k_), rel
    g.tinta = tinta_g
    tl = M.reduzir(t, 205 if leve else 840, .30 + .30 * liso(.13, .20, abs(t.V[:, 0])) + .30 * liso(Z_EM + .03, Z_EM, t.V[:, 2]), uv=False)
    BO.emendar(tl, g, nc, 0, (0, CY), Z_EM)
    _decote(c, tl, gola)
    for lado, s in (("Left", 1), ("Right", 2)):
        mg, nm = _manga(c, lado, s, leve, pe)
        R.costurar(tl, mg, nm, c.junta[lado + "Arm"])
        k = "ED"[s - 1]
        o["manga_" + k], o["manga_boca_" + k] = mg, BO.labio(mg, nm, -1, .0034, .034, "pedra__avesso", pe["avesso"] * 1.3, .003)
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > -.03).astype(int))
    t.tinta = tl.tinta = tinta
    go = cores(c, "pedra", "gola")
    o["tunica_corpo"], o["tunica_cintura"], alto["tunica"] = tl, g, t
    g_ = o["gola"] = gola.malha("pedra__gola", go["base"], leve=leve, desce=.032)
    n = len(gola.th)
    g_.W[:] = np.tile(_peso_gola(c, gola), (len(g_.V) // n, 1))
    o.update(_barra(c, sa, pe, cal, leve))
    o["cinto"] = _cinto(c, sa, rcin, co, leve)
    o.update(_calca(c, leve))
    o.update(_botas(c, co, leve))
    del J
    return o, alto


def _peso_gola(c, gola):
    """Um peso por coluna da gola, já com 4 ossos: tira, lábio, avesso e borda da túnica andam juntos em qualquer pose."""
    th, r = gola.th, gola._r0
    W = C.pesos_da_pele(c, np.c_[np.sin(th) * r, gola.cy - np.cos(th) * r, gola.base(th) + .006], 24)
    W = (np.roll(W, 1, 0) + 2 * W + np.roll(W, -1, 0)) / 4
    W[W < np.sort(W, 1)[:, -4][:, None]] = 0
    return W / W.sum(1, keepdims=True)


def _decote(c, t, gola):
    """A borda do decote vai toda para a tira da gola: nem fresta nem ombro à vista entre as duas."""
    ct = max((k for k in M.contornos(t) if t.V[k][:, 2].mean() > 1.49 and np.ptp(t.V[k][:, 0]) < .34 and abs(t.V[k][:, 0].mean()) < .05), key=len)
    th = np.arctan2(t.V[ct, 0], -(t.V[ct, 1] - gola.cy))
    r = np.interp(th, gola.th, gola._r0, period=2 * np.pi) + gola.esp * .4
    Q = np.c_[np.sin(th) * r, gola.cy - np.cos(th) * r, gola.base(th) + .0035]
    print("decote:", len(ct), "andou até", round(float(np.linalg.norm(Q - t.V[ct], axis=1).max()) * 1000, 1), "mm")
    t.V[ct] = Q
    from scipy.spatial import cKDTree
    k = liso(.060, .004, cKDTree(M.reamostrar(Q, n=120, fechada=True)).query(t.V)[0])[:, None]      # junto da gola, os pesos dela
    G_ = _peso_gola(c, gola)
    a = np.arctan2(t.V[:, 0], -(t.V[:, 1] - gola.cy))
    t.W = t.W * (1 - k) + np.stack([np.interp(a, gola.th, w, period=2 * np.pi) for w in G_.T], 1) * k
    # quem ficou por dentro da borda nova vai para fora dela e o pano em volta relaxa: nenhum triângulo dobrado
    livre = np.ones(len(t.V), bool)
    livre[ct] = False
    for _ in range(6):
        a = np.arctan2(t.V[:, 0], -(t.V[:, 1] - gola.cy))
        rr = np.hypot(t.V[:, 0], t.V[:, 1] - gola.cy)
        re = np.interp(a, gola.th, gola._r0, period=2 * np.pi) + .007
        quem = livre & (rr < re) & (t.V[:, 2] > gola.base(a) - .030)
        t.V[quem, 0] = np.sin(a[quem]) * re[quem]
        t.V[quem, 1] = gola.cy - np.cos(a[quem]) * re[quem]
        V0 = t.V.copy()
        t.alisar(1, .5, liso(.045, .010, cKDTree(Q).query(t.V)[0]), borda=False)
        t.V[~livre] = V0[~livre]
    T = t.tris()[0]
    n = np.cross(t.V[T[:, 1]] - t.V[T[:, 0]], t.V[T[:, 2]] - t.V[T[:, 0]])
    x = t.V[T].mean(1) - [0, gola.cy, 1.45]
    perto = cKDTree(Q).query(t.V[T].mean(1))[0] < .05
    print("decote: triângulos virados", int(((n * x).sum(1) < 0)[perto].sum()), flush=True)


def _manga(c, lado, s, leve, pe):
    """Larga, até o punho, com a boca enrolada uma vez."""
    e, w = c.junta["LeftForeArm"][0], c.junta["LeftHand"][0]
    dob = [(e - .036, .85, .012, .013, 2.6 + s), (e, 1.10, .013, -.012, .5 + s), (e + .038, .85, .011, .012, 3.4 - s), (e + .080, .8, .012, -.010, 1.2 * s), (w - .110, .8, .011, .008, 2.0 + s), (w - .080, .7, .010, -.008, .4 * s), (.350, .7, .018, .014, 3.3), (.290, .6, .020, .016, 2.4 - s)]
    xs = [.214, .234, .262, .31, .36, .41, e - .046, e - .030, e - .014, e + .002, e + .018, e + .036, e + .060, .605, .635, .655, .675, X_VIRA - .006, X_VIRA + .001, X_MANGA] if not leve else [.216, .238, .31, .40, e - .030, e + .010, e + .050, .64, X_VIRA - .006, X_VIRA + .002, X_MANGA]
    nm = 9 if leve else 15
    vira = lambda X: .0050 * liso(X_VIRA - .005, X_VIRA + .001, X)  # noqa: E731
    fg = lambda X: .0065 + .0095 * liso(.234, .290, X) - .0060 * liso(.60, .69, X) + vira(X)  # noqa: E731
    g = R.manga(c, lado, xs[0], xs[-1], nm, np.array(xs), fg, dob if not leve else dob[:4], "pedra", pe, s)
    j = c.junta[lado + "Arm"]
    b = liso(-.010, -.045, g.V[:, 2] - j[2])
    x = abs(g.V[:, 0])
    g.V[:, 2] -= b * (.010 * liso(.24, .30, x) * liso(.48, .40, x) + .010 * liso(.52, .60, x) * liso(.70, .67, x))
    f0 = g.cor.copy()

    def tinta(P, cor):
        x_ = abs(P[:, 0])
        so = np.exp(-((x_ - X_VIRA + .003) / .0022) ** 2)
        fio = np.exp(-((x_ - X_MANGA + .006) / .0012) ** 2)
        cor = M.mistura(cor, np.tile(pe["crista"], (len(P), 1)), .55 * liso(.42, .24, x_) * liso(j[2] - .01, j[2] + .05, P[:, 2]) * (P[:, 0] > 0))
        return cor * (1 - .50 * so - .22 * fio)[:, None] * np.where(x_ > X_VIRA, 1.06, 1.)[:, None], -.0012 * so
    g.tinta = tinta
    del f0
    return g, nm


def _barra(c, sa, pe, cal, leve):
    """Túnica do cinto à barra, em duas folhas (F e T) cosidas dos lados até z 780; abaixo disso estão abertas."""
    a, b = sa.colunas(3 if leve else 4)
    L = ZC - Z_BARRA
    vb = .014
    zs = [ZC - .004, 1.030, .990, .940, .885, .830, Z_FENDA, .745, .705, Z_BARRA + vb + .010, Z_BARRA + vb, Z_BARRA + vb * .45, Z_BARRA] if not leve else [ZC - .004, 1.000, .890, Z_FENDA, .700, Z_BARRA + .012, Z_BARRA]
    T = (ZC - np.array(zs)) / L
    i0 = zs.index(Z_FENDA)
    abre = .010 * liso(Z_FENDA + .002, Z_BARRA, np.array(zs))    # as duas folhas afastam-se até 20 na barra
    out = {}
    H90 = np.pi / 2
    for nome, s0, cen in (("F", 1, 0.), ("T", -1, np.pi)):
        w = lambda x: (np.asarray(x) - cen + np.pi) % (2 * np.pi) - np.pi  # noqa: E731, B023
        cols = [k for k in range(len(a)) if abs(w(a[k])) < H90 - .06 and abs(w(b[k])) < H90 - .06]
        cols = sorted(cols, key=lambda k: w(a[k]))
        TH = w(a[cols])[None] * (1 - T[:, None]) + w(b[cols])[None] * T[:, None]
        bei = np.full((len(T), 1), H90) - (abre / .27)[:, None]
        TH = np.hstack([-bei, TH, bei]) + cen
        P_, H = sa(TH, np.repeat(T[:, None], TH.shape[1], 1))
        n = np.stack([np.sin(TH), -np.cos(TH), 0 * TH], -1)
        d = (1 - T[:, None]) * L
        P_ = P_ + n * R.beirada_virada(d, vb, .0022)[..., None] * (1 if not leve else .6)
        H = H * liso(0, .12, T)[:, None] - .7 * liso(ZC - .034, ZC - .010, np.array(zs))[:, None]      # sombra sob o cinto
        linhas = [i0 - 1, i0 + 1, i0 + 3, len(zs) - 1] if not leve else [i0 - 1, i0 + 1, len(zs) - 1]
        fr, pa, av = AE.folha(P_, CY, "pedra", pe, "pedra__avesso", pe["avesso"], esp=.0035 if not leve else .005, H=H, lados="ebd", labio=.009, linhas=linhas, salto=2, nome="tunica_barra_" + nome, desde={"e": i0, "d": i0})
        fr.angulo = 88.
        nc = P_.shape[1]
        nn = fr.normais()
        fr.Nc = np.zeros_like(fr.V)
        for i in range(i0 + 1):                              # costura do lado: a normal é uma só nas duas folhas
            for j in (0, nc - 1):
                q = nn[i * nc + j] * [1, 0, 1]
                fr.Nc[i * nc + j] = unit(q[None])[0]
        rp = M.Ruido(21, .05, 3)

        def tinta(P, cor, rp=rp):
            x, y, z = P.T
            aa = np.arctan2(x, -(y - CY))
            zb = sa.zb(aa)
            pesp = np.exp(-((z - zb - .0145) / .0015) ** 2)
            fio = np.exp(-((y - CY) / .0016) ** 2) * liso(Z_FENDA - .004, Z_FENDA + .004, z)      # costura do lado
            po = np.clip(liso(.058, .004, z - zb) + .35 * rp(P) * liso(.09, .02, z - zb), 0, 1)
            cor = cor * (1 - .26 * pesp - .30 * fio)[:, None]
            return M.mistura(cor, np.tile(cal, (len(P), 1)), .52 * po), -.0010 * pesp - .0008 * fio
        fr.tinta = tinta
        for m in (fr, pa, av):
            m.W = pesos_tunica(c, m.V, s0)
        out["tunica_barra_" + nome], out["tunica_beira_" + nome], out["tunica_avesso_" + nome] = fr, pa, av
    return out


def _cinto(c, sa, rcin, co, leve):
    """Correia de 28 com nó simples, sem ferro; as duas pontas caem à esquerda, abaixo da corda."""
    raio = lambda a, z: rcin(a) + .0010  # noqa: E731
    ps = [R.cinto(raio, ZC, .028, .0035, "couro", co["base"], 12 if leve else 24, (0, CY), ondula=.0015, leve=leve)]
    th0 = np.radians(24.)
    dr = lambda a: np.array([np.sin(a), -np.cos(a), 0.])  # noqa: E731
    p0 = np.array([0, CY, ZC]) + dr(th0) * (float(rcin(np.array([th0]))[0]) + .0060)
    ps.append(AE.no_pano(p0, dr(th0), (0, 0, 1), (.034, .032, .016), "couro", dict(base=co["base"], vale=co["vale"], crista=co["crista"]), voltas=2, leve=True, nome="cinto_no"))
    for s, L in ((1, .150), (-1, .105)):
        n = 2 if leve else 6
        q = np.linspace(0, 1, n)
        aa = th0 + s * (.045 + .07 * q)
        zz = ZC - .010 - L * q
        P_, _ = sa(aa, (ZC - zz) / (ZC - Z_BARRA))
        dd = np.array([dr(x) for x in aa])
        r = np.maximum.accumulate((P_ - [0, CY, 0])[:, 0] * dd[:, 0] + (P_ - [0, CY, 0])[:, 1] * dd[:, 1]) + .0085
        Q = np.c_[dd[:, 0] * r, CY + dd[:, 1] * r, zz]
        Q[0] = p0 + [s * .006, 0, -.008]
        w = np.full(n, .0095)
        w[-1] = .0060
        ps.append(M.varrer(Q, np.array([[(-x, -.0014), (-x, .0016), (x, .0016), (x, -.0014)] for x in w]), dd, "couro", co["base"] * .92))
    m = M.juntar(ps, "cinto")
    k = liso(ZC - .016, ZC - .045, m.V[:, 2])[:, None]
    m.W = pesos_tronco(c, m.V * [1, 1, 0] + [0, 0, ZC]) * (1 - k) + pesos_tunica(c, m.V, 1) * k
    return m


def _calca(c, leve):
    """Lã escura metida na bota, com 30 de sobra caída sobre o cano."""
    bu = cores(c, "feltro", "calca")
    kz = c.junta["LeftLeg"][2]
    zt = Z_CANO
    zs = [.96, .88, .80, .72, .64, kz + .075, kz + .045, kz + .022, kz, kz - .022, kz - .048, zt + .058, zt + .036, zt + .016, zt - .004, zt - .016] if not leve else [.94, .80, .64, kz + .035, kz - .030, zt + .044, zt + .012, zt - .014]
    sob = lambda Z: .0190 * np.exp(-((Z - zt - .014) / .021) ** 2)  # noqa: E731
    fgc = lambda Z: .0065 + .0055 * np.exp(-((Z - kz + .02) / .07) ** 2) + sob(Z)  # noqa: E731
    o = {}
    for lado, s in (("Left", 1), ("Right", 2)):
        nm = 9 if leve else 15
        dob = [(kz + .036, .0070, .016, .016, np.pi), (kz + .004, .0090, .017, -.012, np.pi + .3 * (s - 1.5)), (kz - .030, .0065, .016, .014, np.pi - .2), (zt + .050, .0050, .012, .010, .6 * s), (.860, .007, .018, .020, .4), (.700, .006, .018, .024, .2)]
        m = R.calca(c, lado, .96, zs[-1], nm, zs, fgc, "feltro__calca", bu, dob if not leve else dob[1:2], s, joelho=.0070, some=(.80, .90, .004))
        o["calca_" + "ED"[s - 1]] = m
    return o


def _botas(c, co, leve):
    """Cano mole até z 400, três rugas no tornozelo, duas tiras com nó por fora, marca de cal até z 180."""
    o = {}
    cq = c.design["cores_pintadas"]["couro"]
    cal, calc = lin(cq["cal"]), lin(cq["cal_crista"])
    to, kn = c.junta["LeftFoot"], c.junta["LeftLeg"]
    vi = [((to[0], -.085, .080), (0, .62, .78), .009, .0040, .060), ((to[0], -.068, .108), (0, .45, .89), .009, .0036, .060), ((to[0], -.058, .138), (0, .30, .95), .009, .0030, .060), ((to[0], -.150, .045), (0, .95, .3), .007, .0018, .05)]
    b, balta = R.calcado(c, "Left", Z_CANO, .0065, .008, "couro", co["base"], 96 if leve else 500, 26 if leve else 76, vincos=vi, larg_sola=.0030, bico=.004)
    eixo = lambda z: np.array([np.interp(z, [to[2], kn[2]], [to[i], kn[i]]) for i in (0, 1)]).T  # noqa: E731

    def mole(V):
        """O cano cai: enche o vão do tendão, alarga em cima e amassa em três ondas no tornozelo."""
        z = V[:, 2]
        e = eixo(z) + np.c_[0 * z, .010 * liso(.10, .25, z)]
        d = V[:, :2] - e
        r = np.hypot(*d.T)
        a = np.arctan2(d[:, 0], -d[:, 1])
        k = liso(.085, .135, z)
        alvo = np.interp(z, [.10, .16, .24, .33, .40], [.058, .057, .060, .064, .066]) + .0040 * np.sin((z - .10) * 2 * np.pi / .046 + .8 * np.cos(a)) * liso(.24, .16, z) + .0022 * np.sin((z - .24) * 2 * np.pi / .075 + 1.4 * np.sin(a + 1)) * liso(.20, .26, z)
        rn = np.maximum(r + .002, alvo * (1 + .05 * np.cos(2 * a)))
        q = V.copy()
        q[:, :2] = e + d * (1 + k * (rn / np.maximum(r, 1e-6) - 1))[:, None]
        return q
    b.V, balta.V = mole(b.V), mole(balta.V)
    ru = M.Ruido(12, .03, 3)
    linha = lambda P: .158 + .014 * np.sin(np.arctan2(P[:, 0] - to[0], -(P[:, 1] - to[1])) * 2 + 1) + .007 * np.sin(np.arctan2(P[:, 0] - to[0], -(P[:, 1] - to[1])) * 5)  # noqa: E731
    y0 = b.V[:, 1].min()

    def tinta(P, cor):
        x, y, z = P.T
        a = np.arctan2(x - to[0], -(y - to[1]))
        h = np.sin((z - .10) * 2 * np.pi / .046 + .8 * np.cos(a)) * liso(.24, .16, z) * liso(.080, .11, z)
        cor = M.mistura(cor, np.tile(co["vale"], (len(P), 1)), .55 * np.clip(-h, 0, 1))
        cor = M.mistura(cor, np.tile(co["crista"], (len(P), 1)), .35 * np.clip(h, 0, 1) + .5 * liso(y0 + .05, y0, y) * (z > .010) + .45 * liso(Z_CANO - .012, Z_CANO, z))
        d = linha(P) - z                                     # acima de zero: molhou e secou muitas vezes
        k = liso(-.002, .004, d) * np.clip(.62 + .30 * ru(P) - .30 * liso(.02, .10, d), .10, .95) * (z > .009)
        risco = np.exp(-(d / .0035) ** 2)
        cor = M.mistura(cor, np.tile(cal, (len(P), 1)), k)
        return M.mistura(cor, np.tile(calc, (len(P), 1)), .75 * risco), .0010 * np.clip(h, -1, 1)
    b.tinta = tinta
    ce = b.centros()
    b.sup[(ce[:, 2] < .160) & (b.sup == M.sup_id("couro"))] = M.sup_id("couro__cal")
    o["bota_E"], o["bota_D"] = b, b.espelhar(c.ossos)
    o["bota_boca_E"] = _boca(c, balta, b, co, leve)
    o["bota_boca_D"] = o["bota_boca_E"].espelhar(c.ossos)
    bb = balta.bvh()
    ti = []
    for z0, dz in ((.118, .010), (.352, -.004))[: 1 if leve else 2]:
        n = 9 if leve else 10
        C_, N_ = [], []
        for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
            z = z0 + dz * np.cos(a)
            e, d = np.r_[eixo(np.array([z]))[0], z], np.array([np.sin(a), -np.cos(a), 0])
            r = M.mais_longe(bb, e, d, .15)
            C_.append(e + d * ((r if np.isfinite(r) else .06) + (.0065 if leve else .0022))), N_.append(d)
        C_, N_ = np.array(C_), np.array(N_)
        pf = [(-.0060, -.001), (-.0050, .0030), (.0050, .0030), (.0060, -.001)] if not leve else [(-.0065, -.001), (0, .0040), (.0065, -.001)]
        ti.append(M.varrer(C_, pf, N_, "couro", co["vale"] * 1.5, fechada=True))
        k = n // 4
        k0, n0 = C_[k], N_[k]
        ti.append(R.no(k0 + n0 * .005, n0, .0075, "couro", co["base"] * .85))
        for s, L in ((1, .052), (-1, .040)) if not leve else ():
            lp = np.array([k0 + n0 * .005, k0 + n0 * .010 + np.array([0, s * .010, -.010]), k0 + n0 * .009 + np.array([0, s * .015, -L])])
            ti.append(M.varrer(lp, [(-.0035, -.0010), (-.0035, .0014), (.0035, .0014), (.0035, -.0010)], np.tile(n0, (3, 1)), "couro", co["base"] * .8))
    T_ = M.juntar(ti, "tira")
    T_.W = C.pesos_da_pele(c, T_.V, 16, c.alta.V[:, 0] > 0)
    o["tira_E"], o["tira_D"] = T_, T_.espelhar(c.ossos)
    return o


def _boca(c, alta, b, co, leve):
    """Aresta grossa da boca do cano: lábio de 3 mm que entra 16 por dentro, encostado na calça."""
    ct = max((k for k in M.contornos(b) if b.V[k][:, 2].mean() > Z_CANO - .03), key=len)
    A = b.V[ct]
    ce = A.mean(0)
    ra = unit((A - ce) * [1, 1, 0])
    P_ = np.array([A, A + [0, 0, .0022] - ra * .0014, A - ra * .0032 - [0, 0, .0010], A - ra * .0060 - [0, 0, .018]])
    cc = np.array([1.35, 1.25, .8, .4])[:, None, None] * np.ones((4, len(A), 1)) * co["base"]
    g = M.grade(P_, "couro", np.clip(cc, 0, 1), fechada=True, nome="bota_boca")
    nn = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
    k = np.arange(len(g.F)) >= 2 * len(A)
    if (nn[k] * (ce - g.centros()[k])).sum() < 0:
        g.inverter()
    g.W = np.tile(b.W[ct], (4, 1))
    return g


# ==========================================================================
# Chapéu de feltro
# ==========================================================================
def chapeu(c, leve):
    """Copa redonda e baixa de 110, aba reta de 88, Ø 380; entalhe em V de 46 x 30, 12 graus à esquerda, com o feltro claro na ferida."""
    f = cores(c, "feltro")
    fer = lin(c.design["cores_pintadas"]["feltro"]["ferida"])
    R_, esp, bx, by = .190, .005, .0885, .1150
    g0, boca, fundo = np.radians(12.), .046 / 2 / R_, .030
    n = 15 if leve else 32
    pts = [(-1.18, 0), (-1, 0), (-.52, .50), (-.06, 1), (.10, .97), (.55, .46), (1, 0), (1.18, 0)] if not leve else [(-1, 0), (0, 1), (1, 0)]
    ex = g0 + np.array([x for x, _ in pts]) * boca
    uni = np.linspace(0, 2 * np.pi, n, endpoint=False) + .06
    d = np.abs((uni[:, None] - ex[None] + np.pi) % (2 * np.pi) - np.pi).min(1)
    th = np.r_[uni[(d > .55 * np.pi / n)], ex]
    fal = np.r_[np.zeros((d > .55 * np.pi / n).sum()), [y * fundo for _, y in pts]]
    k = np.argsort(th % (2 * np.pi))
    th, fal = (th % (2 * np.pi))[k], fal[k]
    m = len(th)
    s, co_ = np.sin(th), np.cos(th)
    rc = 1 / np.sqrt((s / bx) ** 2 + (co_ / by) ** 2)
    onda = .0030 * np.sin(3 * th + .5) + .0012 * np.sin(5 * th + 2)
    cai = np.tan(np.radians(1.2 + .8 * np.cos(2 * th)))
    borda = R_ + .0014 * np.sin(4 * th + .7) + .0010 * np.sin(7 * th) - fal

    def anel(r, z):
        return np.c_[s * r, -co_ * r, np.broadcast_to(z, m)]

    def aba(t, dz=0.):
        r = rc * 1.045 + (borda - rc * 1.045) * t
        q = (r - rc) / (R_ - rc)
        return anel(r, dz - (r - rc) * cai + onda * q ** 2)
    amassa = lambda e, z: -.0050 * np.exp(-(((s * e * bx - .020) / .045) ** 2 + ((-co_ * e * by + .035) / .05) ** 2)) + .0020 * np.sin(2 * th + .6) * e * liso(.05, .1, z)  # noqa: E731
    copa = [(.30, .1095), (.62, .1065), (.82, .0985), (.94, .0830), (.990, .0600), (1.0, .0300), (1.004, .0080)] if not leve else [(.50, .1085), (.86, .0950), (.99, .0560), (1.004, .0060)]
    alto = [anel(rc * e, z + amassa(e, z)) for e, z in copa[: 4 if not leve else 2]]
    ap = np.tile([[0, 0, .1100 - .004]], (m, 1))
    ps = []
    faz = lambda P_, cor, sup="feltro", ilha=0: M.grade(np.array(P_), sup, cor, fechada=True, nome="chapeu", ilha=ilha)  # noqa: E731
    base = f["base"]
    plano = lambda g: _uv_plano(g)  # noqa: E731
    # alto da copa (plano), lado, aba por cima, aresta, aba por baixo, dentro
    ps.append(plano(faz([ap] + alto, base * 1.05)))
    lado_ = [alto[-1]] + [anel(rc * e, z + amassa(e, z)) for e, z in copa[len(alto):]] + [aba(0., .0004)]
    ps.append(faz(lado_, base, ilha=1))
    cima = [aba(0., .0004)] + ([aba(.42)] if not leve else []) + [aba(1.)]
    ps.append(plano(faz(cima, base, ilha=2)))
    baixo = [aba(1., -esp), aba(.45, -esp) if not leve else aba(.5, -esp), anel(rc * .955, -esp * .8)]
    ar = faz([aba(1.), aba(1., -esp)], np.where((fal > 1e-4)[None, :, None], fer, f["crista"]) * np.ones((2, m, 1)), ilha=3)
    ps.append(ar)
    ps.append(plano(faz(baixo, base * .80, "feltro", ilha=4)))
    ps.append(faz([baixo[-1], anel(rc * .945, .030), anel(rc * .90, .062)] if not leve else [baixo[-1], anel(rc * .91, .058)], base * .45, ilha=5))
    for q in ps:                                             # cada face para fora do feltro
        nn = np.cross(q.V[q.F[:, 1]] - q.V[q.F[:, 0]], q.V[q.F[:, 2]] - q.V[q.F[:, 0]])
        alvo = {0: [0, 0, 1], 2: [0, 0, 1], 4: [0, 0, -1]}.get(int(q.ilha[0]))
        ra = unit(q.centros() * [1, 1, 0]) * (-1 if q.ilha[0] == 5 else 1)
        if (nn * (np.array(alvo) if alvo else ra)).sum() < 0:
            q.inverter()
    g = M.limpar(M.juntar(ps, "chapeu"), 1e-5)
    a = np.radians(3.)                                       # tombo de 3 para trás
    g.V = g.V @ np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    Ri = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    g.V += CHAPEU
    g.W = c.w(len(g.V), sec_chapeu=1)
    g.angulo = 50.
    ru, ru2 = M.Ruido(31, .022, 3), M.Ruido(32, .0045, 2)

    def tinta(P, cor):
        q = (P - CHAPEU) @ Ri.T
        r, an = np.hypot(q[:, 0], q[:, 1]), np.arctan2(q[:, 0], -q[:, 1])
        d_ = np.abs((an - g0 + np.pi) % (2 * np.pi) - np.pi) * r
        dentro = (r < rc.mean()) & (q[:, 2] < .070) & (r < np.interp(an % (2 * np.pi), th, rc, period=2 * np.pi) * .985)
        k = .5 + .5 * np.clip(ru(P), -1, 1)
        cor = M.mistura(cor, np.tile(f["crista"], (len(P), 1)), .32 * k * ~dentro)
        cor = M.mistura(cor, np.tile(f["vale"], (len(P), 1)), .30 * (1 - k) + .45 * np.exp(-((r - 1.05 * np.interp(an % (2 * np.pi), th, rc, period=2 * np.pi)) / .009) ** 2) * (q[:, 2] > -.004))
        gasto = liso(R_ - .010, R_ - .001, r + np.interp(an % (2 * np.pi), th, fal, period=2 * np.pi)) + .7 * liso(.080, .098, q[:, 2]) * liso(.045, .075, r)
        cor = M.mistura(cor, np.tile(f["crista"], (len(P), 1)), np.clip(.55 * gasto, 0, 1))
        fr = np.interp(an % (2 * np.pi), th, fal, period=2 * np.pi)
        na = (fr > 1e-4) * liso(.007, .0015, R_ - fr - r) * (d_ < .03)
        cor = M.mistura(cor, np.tile(fer, (len(P), 1)), .9 * na)
        return cor * (1 + .04 * ru2(P))[:, None], .0001 * ru2(P)
    g.tinta = tinta
    return {"chapeu": g}


def _uv_plano(g):
    f = np.maximum(g.F, 0)
    g.UV = g.V[f][..., :2].copy()
    return g
