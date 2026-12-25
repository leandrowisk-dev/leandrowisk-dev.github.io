"""As peças do Brás, de dentro para fora: chama os módulos comuns com as medidas dele. O avental está em avental_mestre.py; o cesto, a
carga, as correias e o pau vêm de props.py. Medidas em metros."""
import numpy as np

import props as PR
from comum import acabamento as AC, avental as AE, bocas as BO, cabeca_pano as CP, corpo as C, malha as M, mechas as K, rosto as RO, roupa as R, saia_perna as SP
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
CY = -.030                                   # eixo do tronco
ZC, ZC2 = 1.000, .968                        # as duas voltas da correia
ZS = .960                                    # onde a saia da túnica nasce, atrás da volta de baixo
Z_BARRA = .620
Z_EM = 1.236                                 # onde o tronco em grade emenda na casca dos ombros
X_OM = .216                                  # costura do ombro
X_MANGA, X_VIRA, X_PUNHO = .652, .618, .666  # boca da manga, começo da volta dela, punho da camisa
N_PREGAS = 8
Z1 = .900                                    # pivô da túnica
Z_OLHO, Z_BOCA, Z_QUEIXO, X_OLHO = 1.5735, 1.5055, 1.4620, .0288
PIVO = np.array([0., .112, 1.300])           # sec_cesto: 28 à frente do design, para o cesto encostar mesmo às costas
RAIO_PAU = .0225

MACROS = {}
ALVOS = {"torso/measure-shoulder-dist-incr": .30, "torso/torso-vshape-incr": .25, "neck/neck-scale-horiz-incr": .15, "eyes/l-eye-scale-incr": .20, "eyes/r-eye-scale-incr": .20, "ears/l-ear-rot-forward": .30, "ears/r-ear-rot-forward": .30}

SAIA = ["sec_saia_FE", "sec_saia_FD", "sec_saia_F", "sec_saia_T"]
NOMES = ["sec_arma", "sec_cesto"] + SAIA
VOLTA = {"sec_arma": {"RightHand": 1}, "sec_cesto": {"Spine2": 1}, "sec_saia_FE": {"LeftUpLeg": .65, "Hips": .35}, "sec_saia_FD": {"RightUpLeg": .65, "Hips": .35},
         "sec_saia_F": {"LeftUpLeg": .25, "RightUpLeg": .25, "Hips": .5}, "sec_saia_T": {"LeftUpLeg": .2, "RightUpLeg": .2, "Hips": .6}}


def matriz_pau(c):
    """O pau na palma direita da T-pose, deitado ao longo de Y, o encaixe para o lado do polegar (é assim que as ações o pegam)."""
    p = palma(c, "Right", RAIO_PAU)
    return np.array(PR.matriz(tuple(1000 * p), (0, -1, 0), (0, 0, 1)))


def ossos(c):
    A = matriz_pau(c)
    p = A[:3, 3]
    return [("sec_arma", "RightHand", p, p + A[:3, 2] * .10, A[:3, 0]), ("sec_cesto", "Spine2", PIVO, PIVO - [0, 0, .30], (0, 1, 0)),
            ("sec_saia_FE", "Hips", (.092, -.130, Z1), (.112, -.175, Z_BARRA), None), ("sec_saia_FD", "Hips", (-.092, -.130, Z1), (-.112, -.175, Z_BARRA), None),
            ("sec_saia_F", "Hips", (0, -.145, Z1), (0, -.190, Z_BARRA), None), ("sec_saia_T", "Hips", (0, .110, Z1), (0, .140, Z_BARRA), None)]


def cores(c, k, pre=""):
    """base, vale, crista, avesso de `cores_pintadas`; `pre` escolhe a variante (remendo, risco, debrum)."""
    d = c.design["cores_pintadas"][k]
    b = lin(d[pre or "base"])
    g = lambda ns, r: next((lin(d[n]) for n in ns if n in d and not pre), r)  # noqa: E731
    return dict(base=b, vale=g(("vale", "vinco"), b * .5), crista=g(("crista", "quina"), b * 1.2), avesso=b * .42)


def pesos_tronco(c, V):
    P = V.copy()
    P[:, 2] = np.maximum(P[:, 2], ZC)
    return C.so_tronco(c, C.pesos_da_pele(c, P, 60, c.peso("Spine", "Spine1", "Spine2", "Hips") > .6), .0)


def pesos_tunica(c, V):
    """Da correia à barra. Só depende do sítio: o avental usa a mesma conta e nunca se separa da túnica."""
    h = liso(.965, .915, V[:, 2])[:, None]
    W = pesos_tronco(c, V * [1, 1, 0] + [0, 0, ZC])
    return W * (1 - h) + h * SP.pesos(c, V, CY, Z1, None, centro=dict(pre="sec_saia_", largura=.080, troca=.055, lado=.140, coxa_lado=.50, coxa_atras=.40))


# ==========================================================================
# Cabeça, mãos e cabelo
# ==========================================================================
def ref(V):
    """Altura na cabeça onde as linhas do cabelo foram desenhadas (a do Martim)."""
    V = np.asarray(V, float)
    return V[:, 0], V[:, 1], (V[:, 2] - Z_OLHO) / .92 + 1.732


def campo_cabelo(V):
    """Linha do cabelo: testa alta e torta, têmpora, costeleta até meio da orelha, volta da orelha, nuca baixa."""
    x, y, z = ref(V)
    ax = abs(x)
    zl = np.interp(y, [-.160, -.145, -.128, -.110, -.094, -.080, -.066, -.052, -.030, -.012, .004, .020, .05], [1.797, 1.796, 1.790, 1.778, 1.752, 1.706, 1.700, 1.712, 1.748, 1.700, 1.650, 1.622, 1.612])
    f = (z - zl) * .92
    o = np.sqrt(((y + .042) / .021) ** 2 + ((z - 1.714) / .037) ** 2) - 1
    f = np.where(ax > .060, np.minimum(f, o * .020), f)
    return f + (.005 * np.sin(x * 105 + .6) + .003 * np.sin(x * 230)) * (y < -.115)


def gola_de(c, leve=False):
    return CP.Gola(c, 1.388, 1.432, .017, .0075, .0016, -.022, fundo=.045, colunas=15 if leve else 26, lado=.012)


def _peso_gola(c, gola):
    """Um peso por coluna da gola, já com 4 ossos: tira, lábio, avesso e borda da túnica andam juntos em qualquer pose."""
    th, r = gola.th, gola._r0
    W = C.pesos_da_pele(c, np.c_[np.sin(th) * r, gola.cy - np.cos(th) * r, gola.base(th) + .006], 24)
    W = (np.roll(W, 1, 0) + 2 * W + np.roll(W, -1, 0)) / 4
    W[W < np.sort(W, 1)[:, -4][:, None]] = 0
    return W / W.sum(1, keepdims=True)


OLHO_DENSO = (.62, .34)                      # malha a mais nas pálpebras


def pele(c, leve, gola):
    p = c.design["cores_pintadas"]["pele"]
    base, claro, vale = (lin(p[k]) for k in ("base", "crista", "vale"))
    quei = base * .80 + vale * .16
    olho = lambda V: np.exp(-(np.linalg.norm((np.abs(V) * [1, 0, 1] + V * [0, 1, 0] - [X_OLHO + .003, -.127, Z_OLHO]) * [1, .5, 1.5], axis=1) / .020) ** 4)  # noqa: E731
    cab, _ = C.cabeca(c, 760 if leve else 2200, 1.325, ajuste=gola.recuar, esconder=lambda V: liso(.004, .020, campo_cabelo(V)) - OLHO_DENSO[bool(leve)] * olho(V), orelha=.25 if leve else .35)
    ce = cab.centros()
    gola.decote(ce)
    fora = np.hypot(ce[:, 0], ce[:, 1] - gola.cy) > np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi) - .002
    cab = cab.filtra((ce[:, 2] > gola.labio_z(ce) - gola.fundo - .012) & (abs(ce[:, 0]) < .115) & ~(fora & (ce[:, 2] < gola.labio_z(ce) + (-.030 if leve else .008))))
    th = np.arctan2(cab.V[:, 0], -(cab.V[:, 1] - gola.cy))   # o que sobrou do trapézio fica sempre por dentro da tira
    rv = np.hypot(cab.V[:, 0], cab.V[:, 1] - gola.cy)
    lim = np.interp(th, gola.th, gola._r0, period=2 * np.pi) - (.0090 if leve else .0062)
    ab = cab.V[:, 2] - gola.labio_z(cab.V)
    k = np.where(ab < .013, np.minimum(1, lim / np.maximum(rv, 1e-6)), 1)
    G_ = _peso_gola(c, gola)                                 # e anda com a gola
    q = np.maximum(liso(.002, -.012, ab), liso(1., .97, k))[:, None]
    cab.W = cab.W * (1 - q) + np.stack([np.interp(th, gola.th, w, period=2 * np.pi) for w in G_.T], 1) * q
    cab.V[:, 0] *= k
    cab.V[:, 1] = gola.cy + (cab.V[:, 1] - gola.cy) * k
    boca = np.unique(np.concatenate([np.array(k) for k in M.contornos(cab)]))      # os dois lábios encostam
    q = cab.V[boca]
    boca = boca[(abs(q[:, 0]) < .030) & (abs(q[:, 2] - Z_BOCA) < .012) & (q[:, 1] < -.115)]
    print("boca:", len(boca), "pontos", np.round(cab.V[boca, 2].mean() * 1000, 1) if len(boca) else [np.round(1000 * cab.V[k].mean(0)).tolist() for k in M.contornos(cab)], flush=True)
    if len(boca):
        cab.V[boca, 2] = Z_BOCA + (cab.V[boca, 2] - Z_BOCA) * (.25 if leve else .08)
    if leve:
        M.tampar(cab, .15, .06, base, lambda q: abs(q[:, 2].mean() - Z_BOCA) > .012 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base
    pinta = RO.pintar(base, quei, vale, claro, z_olho=Z_OLHO, z_boca=Z_BOCA, z_queixo=Z_QUEIXO, x_olho=X_OLHO, barba=lin("#6A5240"), forca_barba=.15, velho=.22, semente=6, x_boca=.0220, lado_fundo=1)
    ra = lin(c.design["cores_pintadas"]["cabelo"]["raiz"])

    def tinta(P, cor):
        cor = pinta(P, cor)
        x, y, z = P.T
        g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731
        roca = liso(.040, .056, abs(x)) * liso(1.440, 1.415, z) * liso(-.09, -.04, y)      # onde a correia lhe roça o pescoço
        cor = M.mistura(cor, np.tile(lin("#A9604A"), (len(P), 1)), .40 * roca)
        cor = cor * (1 - .10 * g(abs(x), .044, .010) * g(z, 1.522, .018) * (y < -.09))[:, None]      # maçã do rosto marcada
        cor = cor * (1 - .30 * liso(1.462, 1.438, z) * liso(-.02, -.06, y))[:, None]      # sombra do queixo no pescoço
        return M.mistura(cor, np.tile(ra * 1.2, (len(P), 1)), .80 * liso(-.006, .004, campo_cabelo(P)))
    cab.tinta = tinta
    c.rosto_bvh = cab.bvh()
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#A89D8E", "iris": c.design["cores_pintadas"]["olhos"]["base"], "pupila": "#0E0C0A"})
    out["olho_E"], out["olho_D"] = (AC.olho_ao_canto(out[k]) for k in ("olho_E", "olho_D"))
    m, _ = C.mao_antebraco(c, "Left", 196 if leve else 860, X_PUNHO - .026)
    nos = [c.junta[f"LeftHand{d}{i}"] for d in ("Index", "Middle", "Ring", "Pinky") for i in (1, 2, 3)]
    jh = c.junta["LeftHand"]
    rm = M.Ruido(9, .012, 2)

    def mao(P, cor):
        """Mãos de oficina: nós escuros, palma encardida, cola seca nos dedos."""
        t = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
        n = sum(np.exp(-(np.linalg.norm(P - q, axis=1) / .0090) ** 2) for q in nos)
        pal = liso(jh[2] - .002, jh[2] - .016, P[:, 2])
        cor = M.mistura(t(base * .70 + quei * .30), t(claro), .30 * pal)
        cor = M.mistura(cor, t(vale), .45 * np.clip(n, 0, 1) * (1 - .4 * pal) + .22 * pal * np.clip(rm(P) + .3, 0, 1))
        return M.mistura(cor, t(lin("#CDBB95")), .50 * liso(.55, .85, rm(P * 1.3)) * liso(jh[0] + .07, jh[0] + .11, P[:, 0]))
    m.tinta = mao
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    return out


REDEMOINHO = np.array([.014, .006, 1.665])


def pelos(c, leve):
    """Cabelo curto, castanho, sem pente: calota em tufos, com madeixas que quebram a linha da testa, o alto e a nuca."""
    p = c.design["cores_pintadas"]["cabelo"]
    b, pt, rz = (lin(p[k]) for k in ("base", "ponta", "raiz"))
    r = np.random.default_rng(11)

    def alt(V):
        x, y, z = ref(V)
        return .0090 + .0100 * liso(1.76, 1.82, z) + .0050 * liso(-.10, -.14, y) * liso(1.80, 1.82, z) + .0035 * liso(.0, .03, y) * liso(1.68, 1.72, z)
    cal, alta = K.calota(c, campo_cabelo, alt, "cabelo", b, 128 if leve else 520, (.027, .058, .024, .0105, 5), voltas=2, alisar=3, sombra=.50)
    chao = alta.bvh()
    Q, N = K.semear(alta, .031 if leve else .0205, 5, lambda Q: (campo_cabelo(Q) < .013) & ((Q[:, 1] < -.075) | (Q[:, 1] > -.02)))
    Q2, N2 = K.semear(alta, .044 if leve else .027, 9, lambda Q: (campo_cabelo(Q) > .02) & (Q[:, 2] > 1.625))
    if leve:
        Q, N, Q2, N2 = Q[:11], N[:11], Q2[:7], N2[:7]
    Q, N = np.vstack([Q, Q2]), np.vstack([N, N2])
    D = []
    for q, n in zip(Q, N):                                   # do redemoinho para fora; na testa cai para a frente e para a esquerda dele
        fr = float(liso(-.08, -.13, q[1]))
        d = unit((q - REDEMOINHO)[None])[0] + np.array([.55 * fr, -.35 * fr, -.35 - .25 * fr]) + r.normal(0, .22, 3)
        D.append(unit((d - n * (d @ n))[None])[0])
    L = r.uniform(.030, .050, len(Q)) * np.where(Q[:, 2] > 1.625, 1.12, .82)
    ms = K.plantar(chao, Q, D, L, r.uniform(.014, .021, len(Q)) * (1.35 if leve else 1), "cabelo", (rz, b * 1.04, pt), 2 if leve else 3, (-.004, .0042, .0052), .06, .26, semente=4, giro=.30, onda=.005)
    if not leve:
        ms, _ = K.enxugar(ms, [cal], .45)
    ru = M.Ruido(5, .011, 2)

    def tinta(P, cor):
        q = P - REDEMOINHO
        a = np.arctan2(q[:, 0], -q[:, 1])
        f = np.sin(a * 46 + 2.4 * ru(P) + 160 * (P[:, 2] - 1.6) * np.sign(q[:, 0]) * liso(1.63, 1.58, P[:, 2]))
        t = lambda k: np.tile(k, (len(P), 1))  # noqa: E731
        k = cor / np.maximum(b, 1e-4)                        # o tufo já vem na cor do vértice
        cc = M.mistura(t(b), t(rz), .55 * (.5 - .5 * f))
        cc = M.mistura(cc, t(pt), .55 * (np.sin(a * 17 + 2 * ru(P * 1.7)) > .55) * liso(1.58, 1.64, P[:, 2]))
        return cc * np.clip(k, .35, 1.35), .0007 * f
    cal.tinta = tinta
    so = K.sobrancelhas(c.rosto_bvh, .0110, .0500, lambda u: Z_OLHO + .0118 + .0036 * np.sin(np.pi * (.08 + .74 * u)) - .0040 * u, .0070, (.0024, -.0004), b * .62, 4 if leve else 9, y=-.27)
    o = {"cabelo": cal, "cabelo_mechas": ms, "sobrancelha": so}
    for x in o.values():
        x.W = c.w(len(x.V), Head=1)
    cal.W = C.pesos_da_pele(c, cal.V, 8)
    return o


# ==========================================================================
# Túnica
# ==========================================================================
FIOS = ((1, .148, 1.336, -.62, -.78, .010, 1.), (-1, .150, 1.332, -.70, -.71, .010, .9), (1, .176, 1.318, -.85, -.52, .010, .7), (-1, .174, 1.316, -.80, -.60, .010, .8))
PANOS = ((1.318, 1.6, .0085, .75), (1.283, 1.9, .0095, 1.), (1.243, 1.7, .0105, .85))      # o pano pende entre as duas correias, em três panos
MEIO_X = .098                                # onde as correias passam no peito


def _rugas(P):
    """Fios do ombro à axila; três panos caídos entre as correias, à frente; queda larga das espáduas."""
    x, y, z = P.T
    ax = abs(x)
    h = np.zeros(len(x))
    for s, x0, z0, dx, dz, w, f in FIOS:
        u, v = (s * x - x0) * dx + (z - z0) * dz, -(s * x - x0) * dz + (z - z0) * dx
        v = v + .7 * u * u
        h += f * np.where(y < CY, 1., .75) * (np.exp(-(v / w) ** 2) - .85 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.03, .03, u) * liso(.22, .09, u)
    fr = liso(CY - .03, CY - .06, y) * liso(MEIO_X + .004, MEIO_X - .046, ax)
    for z0, k, w, f in PANOS:
        q = z - z0 - k * x * x - .16 * x * (.5 if z0 < 1.26 else -.3)      # um lado puxa mais do que o outro
        h += 1.05 * f * fr * (np.exp(-(q / w) ** 2) - .80 * np.exp(-((q - 1.6 * w) / w) ** 2))
    a = np.arctan2(x, -(y - CY))
    return h + .30 * (R.onda(a * 5 / (2 * np.pi) + .2) - .62) * liso(1.33, 1.20, z) * (ax < .2) * (1 - .6 * fr)


class Trilho:
    """As duas correias assentes na túnica: ombro, peito, por baixo do braço e de volta ao cesto. `sulco(P)`: quanto o pano cede debaixo."""

    GUIA = [(.092, .118, 1.338), (.094, .086, 1.376), (.096, .040, 1.408), (.098, -.020, 1.404), (.099, -.066, 1.366), (.101, -.104, 1.300), (.108, -.122, 1.225), (.124, -.112, 1.165), (.146, -.070, 1.120), (.150, -.010, 1.096), (.138, .050, 1.084)]

    def __init__(self, baixo, n=33):
        self.L = {}
        for s in (1, -1):
            g = np.array(self.GUIA) * [s, 1, 1]
            self.L[s], _ = AE.assentar(g, baixo, .0030, n, voltas=10, puxa=.35)
        from scipy.spatial import cKDTree
        self.kd = cKDTree(np.vstack([M.reamostrar(q, passo=.003, fechada=False) for q in self.L.values()]))

    def d(self, P):
        return self.kd.query(P)[0]

    def sulco(self, P):
        d = self.d(P)
        return -.0060 * liso(.021, .012, d) + .0040 * np.exp(-((d - .030) / .0085) ** 2)


def roupa(c, leve, gola):
    tu = cores(c, "tunica")
    serra = lin(c.design["cores_pintadas"]["tunica"]["serradura"])
    o, alto = {}, {}
    rb = AE.Anel(c.parte("tronco_pernas"), .52, 1.30, CY, nz=60, nt=96)
    rcin = lambda a: rb(a, np.full(np.shape(a), .984)) + .0070  # noqa: E731   (a correia aperta 8)
    zb = lambda a: Z_BARRA + .005 * np.sin(2 * np.asarray(a) + 1) + .003 * np.sin(5 * np.asarray(a))  # noqa: E731
    lado_ = lambda a: liso(35, 85, np.abs(np.degrees((np.asarray(a) + np.pi) % (2 * np.pi) - np.pi)))  # noqa: E731   (debaixo do couro o pano vai mais liso)
    sa = R.Saia(ZS, zb, rcin, (.230, .176, CY + .006), N_PREGAS, .036, semente=12, centro=(0, CY), nasce=.32, irregular=.42, perna=lambda a, z: rb(a, np.maximum(z, .60)), folga_perna=.013,
                calma=lambda a, t: .42 + .58 * lado_(a), expoente=.60)
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (Z_EM - .05), X_OM + .03 - abs(V[:, 0])), 1.48 - V[:, 2])  # noqa: E731

    def campo(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .140
        d = np.minimum(np.minimum(V[:, 2] - Z_EM, X_OM - abs(V[:, 0])), 1.48 - V[:, 2])
        return np.minimum(d, np.where(perto, gola.decote(V, -.001), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    fg = lambda V: .0065 + .0100 * liso(1.385, 1.290, V[:, 2]) * liso(.20, .14, abs(V[:, 0]))  # noqa: E731   (osso no ombro, sobra no peito)
    t = R.casca_pano(c, dentro, fg, "tunica", tu["base"], voltas=22, campo=campo, nome="tunica_corpo")
    t.W = C.pesos_da_pele(c, t.V, 50)
    k = liso(Z_EM + .080, Z_EM + .004, t.V[:, 2])[:, None]
    t.W = t.W * (1 - k) + pesos_tronco(c, t.V) * k
    an = AE.Anel([t], Z_EM + .0005, Z_EM + .028, CY, nz=5, nt=96)
    rt = lambda a: an(a, np.full(np.shape(a), Z_EM + .002))  # noqa: E731
    t.V += t.normais(2) * (np.clip(_rugas(t.V), -.9, 1.1) * .0085 * liso(Z_EM, Z_EM + .025, t.V[:, 2]))[:, None]
    # ---- do peito à correia, com 25 de franzido por cima dela ----
    a0, _ = sa.colunas(3 if leve else 5)
    nc = len(a0)
    fase, _ = sa._fase(a0, 0 * a0)
    on = R.onda(fase) - .60
    fr_tr = np.cos(a0) ** 2
    sobra = .55 + .45 * fr_tr
    zp = ZC + .012 - .007 * on
    rc, r_t = rcin(a0), rt(a0)
    P_, Hh = [], []
    for q in (0., .20, .40, .58, .74, .87, .96) if not leve else (0., .42, .78, .96):
        z = Z_EM + (zp + .022 - Z_EM) * q
        r = r_t
        if q:
            cheio = rc + .021 * sobra * liso(.15, .92, q)
            r = np.maximum(r_t - .36 * np.maximum(r_t - (rc + .021 * sobra), 0) * liso(.05, .9, q), cheio)
            r = np.maximum(r, rb(a0, z) + .010)
        amp = .0150 * liso(.30, .95, q)
        P_.append((r + amp * on, z)), Hh.append(np.clip(on * 2.2 * liso(.30, .9, q), -1, 1))
    ru_, zu = P_[-1]
    for dr, dz, kk in ((-.003, -.010, 1.), (-.010, -.017, .6)) if not leve else ((-.005, -.014, .8),):
        P_.append((np.maximum(ru_ + dr, rc + .003), zu + dz)), Hh.append(np.clip(on * 2 * kk, -1, 1) - (1 - kk) * .8)
    for z, dr in ((ZC + .008, 0.), ((ZC + ZC2) / 2, .0035), (ZC2 - .004, -.0005)):      # as duas voltas cavam, entre elas o pano incha
        P_.append((rc + dr + (.0012 * on if dr else 0), np.full(nc, z))), Hh.append(np.clip(on - .7 * (dr <= 0), -1, 1))
    G = np.array([np.c_[np.sin(a0) * r, CY - np.cos(a0) * r, np.broadcast_to(z, nc)] for r, z in P_])
    g = M.grade(G, "tunica", R._cor_prega(np.array(Hh), tu), fechada=True, nome="tunica_cintura")
    if (np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])[:nc] * unit((g.centros() - [0, CY, 0]) * [1, 1, 0])[:nc]).sum() < 0:
        g.inverter()
    # ---- as correias do cesto cavam o pano ----
    tr = c.trilho = Trilho(M.juntar([M.Malha(m.V, m.F, sup="?") for m in (t, g)]).bvh())
    t.V += t.normais(2) * tr.sulco(t.V)[:, None]
    q = tr.sulco(g.V) * liso(Z_EM - .002, Z_EM - .02, g.V[:, 2])
    g.V += unit((g.V - [0, CY, 0]) * [1, 1, 0]) * q[:, None]
    g.W = pesos_tronco(c, g.V)

    def tinta(P, _c):
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        h = _rugas(P)
        fase, _ = sa._fase(a, 0 * a)
        pr = (R.onda(fase) - .62) * liso(1.14, 1.03, z)
        d = tr.d(P)
        su = np.exp(-((d - .019) / .0045) ** 2)              # sombra rente à correia
        cor = R._cor_prega(np.clip(h + 1.6 * pr, -1, 1), tu)
        t_ = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
        cor = M.mistura(cor, t_(tu["crista"]), .40 * liso(1.36, 1.41, z) + .45 * np.exp(-((d - .032) / .010) ** 2) * liso(1.30, 1.38, z))      # ombro lustrado
        cor = M.mistura(cor, t_(tu["vale"]), .55 * su + .60 * liso(ZC + .030, ZC + .012, z))
        so = np.exp(-((gola.decote(P, -.001) - .010) / .0017) ** 2) * (np.hypot(x, y - gola.cy) < .140)
        co_ = np.exp(-((abs(x) - X_OM + .001) / .0016) ** 2)
        return cor * (1 - .26 * so - (.12 if leve else .34) * co_)[:, None], .0042 * np.clip(h, -1, 1) - .0010 * so - .0012 * co_ - .0010 * su
    g.tinta = t.tinta = tinta
    peso = .30 + .28 * liso(.12, .18, abs(t.V[:, 0])) + .25 * liso(Z_EM + .03, Z_EM, t.V[:, 2]) + .35 * liso(.045, .025, tr.d(t.V)) + .22 * liso(CY - .03, CY - .06, t.V[:, 1]) * (abs(t.V[:, 0]) < .10) - .15 * (t.V[:, 1] > .03)
    tl = M.reduzir(t, 230 if leve else 1080, np.clip(peso, .05, 1), uv=False)
    BO.emendar(tl, g, nc, 0, (0, CY), Z_EM)
    _decote(c, tl, gola)
    for lado, s in (("Left", 1), ("Right", 2)):
        mg, nm = _manga(c, lado, s, leve, tu, serra)
        R.costurar(tl, mg, nm, c.junta[lado + "Arm"])
        k = "ED"[s - 1]
        o["manga_" + k], o["manga_boca_" + k] = mg, BO.labio(mg, nm, -1, .0032, .026, "tunica__avesso", tu["avesso"] * 1.3, .002)
        li = cores(c, "linho")
        xs = np.linspace(X_MANGA - .022, X_PUNHO, 2 if leve else 4)
        nm = 7 if leve else 14
        pu = R.manga(c, lado, xs[0], xs[-1], nm, xs, lambda X: .0042 + .0010 * np.sin(X * 400), [], "linho", li, 3)
        o["punho_" + k] = pu
        if not leve:
            o["punho_boca_" + k] = BO.labio(pu, nm, -1, .0018, .014, "linho", li["vale"] * .7, .0015)
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > -.02).astype(int))
    tl.tinta = tinta
    o["tunica_corpo"], o["tunica_cintura"], alto["tunica"] = tl, g, t
    li = cores(c, "linho")
    g_ = o["gola"] = gola.malha("linho", li["base"] * .97, leve=leve, desce=.030)
    g_.W[:] = np.tile(_peso_gola(c, gola), (len(g_.V) // len(gola.th), 1))
    # ---- saia da túnica ----
    fo, de = R.malha_saia(sa, 3 if leve else 5, 4 if leve else 9, "tunica", "tunica__avesso", tu, virada=.014, dentro=.13, esp=.006 if leve else .0035, nome="tunica_saia")
    ha = AC.tabela_da_prega(sa, Z_BARRA - .01, ZS)

    def tinta_s(P, _c):
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        cor = R._cor_prega(np.clip(ha(a, z) * 1.25, -1, 1), tu)
        ps = np.exp(-((z - zb(a) - .0145) / .0015) ** 2)
        k2 = (R.onda(a * 30 / (2 * np.pi) + .3 * np.sin(5 * a)) - .70) * liso(ZS - .075, ZS - .015, z)      # franzido miúdo rente à correia
        cor = M.mistura(cor, np.tile(serra, (len(P), 1)), .30 * liso(.10, .0, z - zb(a)) * np.clip(.4 + M.Ruido(3, .03, 2)(P), 0, 1))
        return cor * ((1 - .25 * np.clip(-k2, 0, 1)) * (1 - .24 * ps) * (1 - .35 * liso(ZS - .035, ZS - .008, z)))[:, None], .0022 * k2 - .0009 * ps
    fo.tinta = tinta_s
    for m in (fo, de):
        m.W = pesos_tunica(c, m.V)
    o["tunica_saia"], o["saia_avesso"], alto["saia"] = fo, de, fo
    c.saia, c.rcin, c.rb = sa, rcin, rb
    return o, alto


def _decote(c, t, gola):
    """A borda do decote vai toda para a tira da gola: nem fresta nem ombro à vista entre as duas."""
    from scipy.spatial import cKDTree
    ct = max((k for k in M.contornos(t) if t.V[k][:, 2].mean() > 1.36 and np.ptp(t.V[k][:, 0]) < .32 and abs(t.V[k][:, 0].mean()) < .04), key=len)
    th = np.arctan2(t.V[ct, 0], -(t.V[ct, 1] - gola.cy))
    r = np.interp(th, gola.th, gola._r0, period=2 * np.pi) + gola.esp * .4
    Q = np.c_[np.sin(th) * r, gola.cy - np.cos(th) * r, gola.base(th) + .0035]
    t.V[ct] = Q
    k = liso(.050, .004, cKDTree(M.reamostrar(Q, n=120, fechada=True)).query(t.V)[0])[:, None]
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
        t.alisar(1, .5, liso(.036, .010, cKDTree(Q).query(t.V)[0]), borda=False)
        t.V[~livre] = V0[~livre]


def _manga(c, lado, s, leve, tu, serra):
    """Folgada, até o punho, com a boca enrolada uma vez; amontoa em três rugas antes do punho."""
    e = c.junta["LeftForeArm"][0]
    dob = [(e - .034, .85, .011, .012, 2.6 + s), (e, 1.10, .012, -.011, .5 + s), (e + .036, .85, .010, .011, 3.4 - s), (.560, .85, .011, .009, 1.2 * s), (.590, .90, .010, -.008, 2.0 + s), (.330, .7, .016, .012, 3.3), (.270, .6, .017, .014, 2.4 - s), (.500, .6, .014, .010, 2.2 * s)]
    xs = [X_OM - .020, X_OM, .236, .268, .304, .348, e - .042, e - .026, e - .012, e + .002, e + .016, e + .032, e + .056, .515, .545, .562, .578, .596, X_VIRA - .005, X_VIRA + .001, X_MANGA] if not leve else [X_OM - .018, X_OM + .002, .275, .350, e - .028, e + .008, e + .050, .550, .592, X_VIRA + .001, X_MANGA]
    nm = 9 if leve else 15
    fg = lambda X: .0060 + .0085 * liso(X_OM, .262, X) - .0030 * liso(.54, .60, X) + .0046 * liso(X_VIRA - .005, X_VIRA + .001, X)  # noqa: E731
    g = R.manga(c, lado, xs[0], xs[-1], nm, np.array(xs), fg, dob if not leve else dob[:5], "tunica", tu, s)
    j = c.junta[lado + "Arm"]
    a0 = g.V[:nm]                                            # o anel de dentro da costura não espreita por cima do ombro
    g.V[:nm, 1:] = a0[:, 1:].mean(0) + (a0[:, 1:] - a0[:, 1:].mean(0)) * (.86 if leve else .93)
    b = liso(-.008, -.040, g.V[:, 2] - j[2])                 # a sobra fica embaixo do braço
    x = abs(g.V[:, 0])
    g.V[:, 2] -= b * (.010 * liso(.215, .27, x) * liso(.42, .35, x) + .009 * liso(.45, .52, x) * liso(.61, .58, x))
    ru = M.Ruido(17, .010, 3)

    def tinta(P, cor):
        x_ = abs(P[:, 0])
        so = np.exp(-((x_ - X_VIRA + .003) / .0022) ** 2)
        fio = np.exp(-((x_ - X_MANGA + .006) / .0012) ** 2)
        t = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
        cor = M.mistura(cor, t(tu["crista"]), .35 * liso(.40, .23, x_) * liso(j[2] - .01, j[2] + .05, P[:, 2]))
        cor = M.mistura(cor, t(serra), .34 * liso(.40, .56, x_) * np.clip(ru(P) + .10, 0, 1))      # serradura no antebraço
        return cor * (1 - .45 * so - .20 * fio)[:, None] * np.where(x_ > X_VIRA, 1.05, 1.)[:, None], -.0012 * so
    g.tinta = tinta
    return g, nm


# ==========================================================================
# Calça e sapatos
# ==========================================================================
def pernas(c, leve):
    o = {}
    ca, re_ = cores(c, "calca"), cores(c, "calca", "remendo")
    kz = c.junta["LeftLeg"][2]
    zs = [.86, .76, .68, .60, kz + .070, kz + .042, kz + .020, kz, kz - .020, kz - .044, .385, .310, .240, .205, .184, .166, .149, .132, .116, .098, .080] if not leve else [.80, .62, kz + .032, kz - .028, .350, .215, .160, .118, .082]
    fg = lambda Z: .0060 + .0035 * liso(.60, .48, Z) + .0055 * liso(.32, .20, Z) + .0075 * np.exp(-((Z - .135) / .040) ** 2)  # noqa: E731
    centro = np.array([c.junta["RightLeg"][0] - .004, c.junta["RightLeg"][1] - .10, kz - .004])
    for lado, s in (("Left", 1), ("Right", 2)):
        dob = [(kz + .032, .0065, .015, .014, np.pi), (kz + .002, .0085, .016, -.011, np.pi + .3 * (s - 1.5)), (kz - .030, .0060, .015, .013, np.pi - .2), (.205, .0095, .015, .012, 2.4 + s), (.155, .0130, .015, -.010, .3 + s), (.118, .0085, .012, .008, 3.0 - s), (.740, .006, .018, .020, .4)]
        k = "ED"[s - 1]
        m = o["calca_" + k] = R.calca(c, lado, zs[0], zs[-1], 9 if leve else 15, zs, fg, "calca", ca, dob if not leve else dob[3:6], s, joelho=.0070, some=(.66, .76, .010))
        f0, jx = m.tinta, c.junta[lado + "Leg"]

        def tinta(P, cor, f0=f0, jx=jx, dir_=s == 2):
            cor, rel = f0(P, cor)
            t = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
            gasto = np.exp(-((P[:, 2] - kz + .012) / .050) ** 2 - ((P[:, 0] - jx[0]) / .042) ** 2) * liso(jx[1] + .01, jx[1] - .03, P[:, 1])
            cor = M.mistura(cor, t(ca["crista"]), .55 * gasto)
            cor = M.mistura(cor, t(lin("#85765F")), .32 * liso(.19, .09, P[:, 2]))      # pó da estrada
            if leve and dir_:                                # na leve o remendo é só tinta
                q = np.maximum(abs(P[:, 0] - centro[0]) / .040, abs(P[:, 2] - centro[2]) / .045)
                w = (P[:, 1] < jx[1])
                cor = M.mistura(cor, t(re_["base"]), liso(1.02, .96, q) * w)
                cor = cor * (1 - .45 * np.exp(-((q - 1) / .07) ** 2) * w)[:, None]
            return cor, rel
        m.tinta = tinta
        o["calca_boca_" + k] = BO.labio(m, 9 if leve else 15, -1, .0028, .008, "calca", ca["vale"], .005)
    if not leve:
        r, pt = R.remendo(o["calca_D"], centro, (1, 0, 0), (0, 0, 1), .080, .090, "calca__remendo", re_["base"], lin("#C4B99C") * .8, n=(5, 5), relevo=.0018, pontos=4, tam=.011, linha="calca__remendo")
        o["remendo"] = M.juntar([r, pt], "remendo") if pt is not None else r
        o["remendo"].W = AE.pesos_de(o["calca_D"], o["remendo"].V, 6)
    co = cores(c, "couro")
    to = c.junta["LeftFoot"]
    vi = [((to[0], -.078, .066), (0, .62, .78), .008, .0030, .050), ((to[0], -.146, .043), (0, .95, .3), .007, .0018, .05)]
    b, balta = R.calcado(c, "Left", .100, .0045, .0055, "couro", co["base"], 96 if leve else 380, 28 if leve else 80, vincos=vi, boca=lambda V: np.interp(V[:, 1], [to[1] - .085, to[1] - .05, to[1], to[1] + .05], [.078, .090, .096, .100]), larg_sola=.0025, bico=.003)
    y0 = b.V[:, 1].min()
    b.cor = M.mistura(b.cor, np.tile(co["crista"], (len(b.V), 1)), .70 * liso(y0 + .050, y0, b.V[:, 1]) * (b.V[:, 2] > .008))      # bico gasto
    o["sapato_E"], o["sapato_D"] = b, b.espelhar(c.ossos)
    if not leve:                                             # a tira que o prende
        bb = balta.bvh()
        lp, ln = [], []
        for g in np.radians(np.linspace(-95, 95, 9)):
            e, d = np.array([to[0], to[1] - .056, .032]), np.array([np.sin(g), 0, np.cos(g)])
            r = M.mais_longe(bb, e, d, .12)
            lp.append(e + d * ((r if np.isfinite(r) else .035) + .0008))
            ln.append(d)
        T_ = M.juntar([M.varrer(np.array(lp), [(-.0045, -.001), (-.0038, .0022), (.0038, .0022), (.0045, -.001)], np.array(ln), "couro", co["base"] * .8, tampas=False), R.no(lp[6] + ln[6] * .004, ln[6], .0060, "couro", co["base"])], "tira")
        T_.W = C.pesos_da_pele(c, T_.V, 16)
        o["tira_E"], o["tira_D"] = T_, T_.espelhar(c.ossos)
    return o


# ==========================================================================
# Cesto, carga, correias e pau
# ==========================================================================
def cesto(c, p, versao, carga="opc_raios"):
    """O cesto encosta às costas (5 de folga no ponto mais saído); as correias saem do aro, assentam na túnica e voltam por baixo do braço."""
    from comum import montar as MO
    mt = np.array(PR.matriz_cesto(tuple(1000 * PIVO)))
    o = {"cesto": MO.de_prop(PR.cesto(versao), c, "sec_cesto", mt, PR.pintor_cesto), carga: MO.de_prop(getattr(PR, carga)(versao), c, "sec_cesto", mt, PR.pintor_carga)}
    pano = M.juntar([M.Malha(p[k].V, p[k].F, sup="?", W=p[k].W) for k in ("tunica_corpo", "tunica_cintura")])
    bp = pano.bvh()
    caminhos = []
    for s in (1, -1):
        q = c.trilho.L[s]
        a, z = np.array([s * .092, PIVO[1] + .010, 1.338]), np.array([s * .118, PIVO[1] + .010, 1.076])
        L = np.vstack([a, [s * .092, PIVO[1] - .010, 1.352], q[2:-1], [s * .128, PIVO[1] - .040, 1.080], z])
        L = M.reamostrar(L, n=26, fechada=False)
        for i in range(1, len(L) - 1):                       # por cima do pano verdadeiro (a malha reduzida)
            h, n, d = M.perto(bp, L[i])
            if d < .0022 or np.linalg.norm(L[i] - h) < .012:
                L[i] = h + n * .0022
        for _ in range(2):
            L[1:-1] = .5 * L[1:-1] + .25 * (L[:-2] + L[2:])
        for i in range(1, len(L) - 1):
            h, n, d = M.perto(bp, L[i])
            if d < .0016:
                L[i] = h + n * .0016
        caminhos.append([tuple(1000 * x) for x in L])

    def normal(q):
        h, n, d = M.perto(bp, np.array(q) / 1000)
        return tuple(unit((n + np.array([0, 0, 1e-3]))[None])[0])
    ob = PR.correias(versao, caminhos=caminhos, normal=normal)
    z = ob.data.attributes["zona"].data
    for f in ob.data.polygons:                               # a tira sai do prop com a face para dentro; o nó, não
        if z[f.index].value in (PR.ZONAS["correia"], PR.ZONAS["correia_lado"]):
            f.flip()
    ob.data.update()
    co = o["correias"] = MO.de_prop(ob, c, None, np.eye(4), PR.pintor_correias)
    V0 = co.V.copy()
    print("correias: ficam", _por_fora(co, bp, .0028 if versao == "leve" else .0012), "mm; subiram até", round(float(np.linalg.norm(co.V - V0, axis=1).max()) * 1000, 1), "mm", flush=True)
    _por_baixo([p["tunica_corpo"], p["tunica_cintura"]], co)
    _normais_do_prop(co)
    W = _pesos_do_pano(pano, co.V)
    k = liso(PIVO[1] - .070, PIVO[1] - .008, co.V[:, 1])[:, None]      # das costas em diante manda o cesto
    co.W = W * (1 - k) + c.w(len(co.V), sec_cesto=1) * k
    return o


def _por_fora(m, bvh, folga, voltas=14):
    """Cada face da tira passa por fora do pano, também no meio dela: os vértices sobem o que faltar. Devolve o que ainda enterra (mm)."""
    F = np.where(m.F >= 0, m.F, m.F[:, 2:3])
    B = np.array([[(1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b] for a in (0, .25, .5, .75, 1) for b in (0, .25, .5, .75, 1)])
    _, junto = np.unique(np.round(m.V, 5), axis=0, return_inverse=True)      # vértices repetidos andam juntos
    junto = junto.ravel()
    for _ in range(voltas):
        falta, dire, pior = np.zeros(junto.max() + 1), np.zeros((junto.max() + 1, 3)), 0.
        for f, P in zip(F, m.V[F]):
            for w, x in zip(B, B @ P):
                h, n, d = M.perto(bvh, x)
                if d < folga and np.linalg.norm(x - h) < .030:
                    pior = max(pior, folga - d)
                    for j in range(4):
                        if w[j] > .2 and folga - d > falta[junto[f[j]]]:
                            falta[junto[f[j]]], dire[junto[f[j]]] = folga - d, n
        if pior < .0004:
            break
        m.V += (dire * falta[:, None])[junto] * .8
    return round(max(pior - folga, 0) * 1000, 1)


def _pesos_do_pano(pano, V):
    """Pesos do ponto exato do pano por baixo de cada vértice: em qualquer pose a tira anda como a face em que assenta."""
    T = pano.tris()[0]
    b = pano.bvh()
    out = np.zeros((len(V), pano.W.shape[1]))
    for i, v in enumerate(V):
        q, _, t, _ = b.find_nearest(tuple(v))
        out[i] = M._bary(np.array(q), *pano.V[T[t]]) @ pano.W[T[t]]
    return out


def _por_baixo(panos, tira, folga=.0014):
    """O que do pano ainda espreita através da tira entra para debaixo dela."""
    F = np.where(tira.F >= 0, tira.F, tira.F[:, 2:3])[tira.prop["zona"] == PR.ZONAS["correia"]]
    b = M.Malha(tira.V, F, sup="?").bvh()
    n_ = 0
    for m in panos:
        for i, v in enumerate(m.V):
            h, n, d = M.perto(b, v)
            if -folga < d < .012 and np.linalg.norm(v - h - n * d) < .002:
                m.V[i] = v - n * (d + folga)
                n_ += 1
    print("pano recuado sob a correia:", n_, "vértices", flush=True)


def _normais_do_prop(m):
    """Refaz a normal de cada canto depois de mexer nos vértices: lisa dentro de cada zona, viva entre zonas."""
    F = np.where(m.F >= 0, m.F, m.F[:, 2:3])
    P = m.V[F]
    n = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1])
    _, junto = np.unique(np.round(m.V, 5), axis=0, return_inverse=True)
    k = junto.ravel()[F] * 100 + m.prop["zona"][:, None]
    _, k = np.unique(k, return_inverse=True)
    k = k.reshape(F.shape)
    S = np.zeros((k.max() + 1, 3))
    for j in range(4):
        np.add.at(S, k[:, j], n)
    N = unit(S)[k]
    ruim = (N * unit(n)[:, None]).sum(-1) < .5               # as duas beiras da tira partilham zona e olham para lados opostos
    m.prop["Nc"] = m.prop["nrm"] = np.where(ruim[..., None], unit(n)[:, None], N)


def pau(c, versao):
    from comum import montar as MO
    return MO.de_prop(PR.pau(versao), c, "sec_arma", matriz_pau(c), PR.pintor_pau)
