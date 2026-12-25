"""As peças da Marinha, de dentro para fora: chama os módulos comuns com as medidas dela. A capinha, o assento do canudo, a correia e a trança
estão em capinha.py; canudo, correia e faca vêm de props.py. Medidas em metros."""
import numpy as np

import props as PR
from comum import acabamento as AC, avental as AE, bocas as BO, cabeca_pano as CP, corpo as C, malha as M, mechas as K, rosto as RO, roupa as R, saia_perna as SP
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
ZC, CY = .963, -.050                         # cinta de pano; eixo do tronco
ZS = ZC - .012                               # onde a saia nasce, atrás da cinta
Z_BARRA = .430
Z_EM = 1.004                                 # onde o franzido da cintura emenda no corpete
X_OM = .188                                  # cava: aqui acaba o corpete e começa a manga da camisa
X_PUNHO, X_PELE = .586, .556                 # fim da manga; onde começa a pele do braço que se vê
N_PREGAS = 10
Z1 = .850                                    # pivôs da saia
Z_ATA = .120                                 # atadura da calça
Z_OLHO, Z_BOCA, Z_QUEIXO, X_OLHO = 1.4715, 1.4120, 1.3740, .0286
RAIO_CABO = .0142

# o rosto do design tinha as pálpebras quase fechadas e a boca em risco: abre-as um pouco, sem aumentar o globo mais do que isso
ALVOS = {"eyes/l-eye-scale-incr": .25, "eyes/r-eye-scale-incr": .25, "eyes/l-eye-height2-incr": .35, "eyes/r-eye-height2-incr": .30, "mouth/mouth-lowerlip-volume-incr": .40,
         "mouth/mouth-upperlip-volume-incr": .35, "head/head-oval": .25}

SAIA = ["sec_saia_FE", "sec_saia_FD", "sec_saia_F", "sec_saia_T"]
PONTAS = ["sec_ponta_E1", "sec_ponta_E2", "sec_ponta_D1", "sec_ponta_D2"]
TRANCA = ["sec_tranca_1", "sec_tranca_2"]
NOMES = ["sec_arma"] + PONTAS + TRANCA + SAIA
VOLTA = {"sec_arma": {"RightHand": 1}, **{k: {"Spine2": 1} for k in PONTAS}, **{k: {"Head": 1} for k in TRANCA}, "sec_saia_FE": {"LeftUpLeg": .65, "Hips": .35}, "sec_saia_FD": {"RightUpLeg": .65, "Hips": .35},
         "sec_saia_F": {"LeftUpLeg": .25, "RightUpLeg": .25, "Hips": .5}, "sec_saia_T": {"LeftUpLeg": .2, "RightUpLeg": .2, "Hips": .6}}
# a direita nasce mais abaixo: o canudo assenta em cima da raiz dela
PIVO = {"sec_ponta_E1": (.090, .078, 1.060), "sec_ponta_E2": (.092, .118, .800), "sec_ponta_D1": (-.085, .074, .985), "sec_ponta_D2": (-.090, .112, .765), "sec_tranca_1": (0, .058, 1.345), "sec_tranca_2": (0, .165, 1.130)}


def matriz_faca(c):
    """A faca na palma direita da T-pose, ao longo de Y, a ponta para o lado do polegar e o fio para longe do corpo: é assim que as ações a pegam."""
    A = np.eye(4)
    A[:3, 0], A[:3, 1], A[:3, 2], A[:3, 3] = (0, 0, -1), (1, 0, 0), (0, -1, 0), palma(c, "Right", RAIO_CABO)
    return A


def ossos(c):
    A = matriz_faca(c)
    p = A[:3, 3]
    q = {k: np.array(v) for k, v in PIVO.items()}
    return [("sec_arma", "RightHand", p, p + A[:3, 2] * .10, A[:3, 0]),
            *[x for s in "ED" for x in ((f"sec_ponta_{s}1", "Spine2", q[f"sec_ponta_{s}1"], q[f"sec_ponta_{s}2"], None), (f"sec_ponta_{s}2", f"sec_ponta_{s}1", q[f"sec_ponta_{s}2"], q[f"sec_ponta_{s}2"] * [1, 1, 0] + [0, .02, .520], None))],
            ("sec_tranca_1", "Head", q["sec_tranca_1"], q["sec_tranca_2"], None), ("sec_tranca_2", "sec_tranca_1", q["sec_tranca_2"], q["sec_tranca_2"] - [0, 0, .230], None),
            ("sec_saia_FE", "Hips", (.092, -.130, Z1), (.112, -.200, Z_BARRA), None), ("sec_saia_FD", "Hips", (-.092, -.130, Z1), (-.112, -.200, Z_BARRA), None),
            ("sec_saia_F", "Hips", (0, -.145, Z1), (0, -.225, Z_BARRA), None), ("sec_saia_T", "Hips", (0, .100, Z1), (0, .150, Z_BARRA), None)]


def cores(c, k, pre=""):
    """base, vale, crista, avesso de `cores_pintadas`."""
    d = c.design["cores_pintadas"][k]
    b = lin(d[pre or "base"])
    g = lambda ns, r: next((lin(d[n]) for n in ns if n in d and not pre), r)  # noqa: E731
    return dict(base=b, vale=g(("vale", "vinco"), b * .5), crista=g(("crista", "quina"), b * 1.2), avesso=g(("avesso",), b * .42))


def pesos_tronco(c, V):
    P = V.copy()
    P[:, 2] = np.maximum(P[:, 2], ZC)
    return C.so_tronco(c, C.pesos_da_pele(c, P, 60, c.peso("Spine", "Spine1", "Spine2", "Hips") > .6), .0)


def pesos_saia(c, V):
    """Da cinta à barra: `saia_perna.pesos_centro`, uma coluna no meio da frente e outra atrás, sem segundo andar."""
    h = liso(ZC - .005, .905, V[:, 2])[:, None]
    W = pesos_tronco(c, V * [1, 1, 0] + [0, 0, ZC])
    return W * (1 - h) + h * SP.pesos(c, V, CY, Z1, None, centro=dict(pre="sec_saia_", largura=.080, troca=.060, atras=(.110, .080), lado=.150, coxa_lado=.50, coxa_atras=.36))


# ==========================================================================
# Cabeça, mãos e cabelo
# ==========================================================================
_AF = np.array([[1.0459, -.0014, .0006], [.0018, 1.0167, .0072], [-.0003, -.0074, 1.0253]])


def ref(V):
    """Ponto da cabeça dela -> a mesma feição na cabeça da Sancha, onde a linha do cabelo foi desenhada (ajuste de 1 mm em média)."""
    return np.asarray(V, float) @ _AF + [.0006, .0098, .1294]


def deref(V):
    return (np.asarray(V, float) - [.0006, .0098, .1294]) @ np.linalg.inv(_AF)


def campo_cabelo(V):
    """Testa alta, têmpora recuada, por cima e por trás da orelha, nuca em bico até à raiz da trança (em m, > 0 = cabelo)."""
    x, y, z = ref(V).T
    ax = abs(x)
    zl = np.interp(y, [-.150, -.132, -.115, -.100, -.084, -.070, -.052, -.036, -.018, .000, .016, .034, .06], [1.6990, 1.6985, 1.6950, 1.6860, 1.6680, 1.6520, 1.6480, 1.6420, 1.6300, 1.6020, 1.5600, 1.5300, 1.522])
    zl = zl - .006 * np.exp(-((ax - .040) / .012) ** 2) * (y < -.10) + .004 * np.exp(-((ax - .020) / .010) ** 2) * (y < -.12)
    zl = np.where((y > -.004) & (ax < .055), np.minimum(zl, 1.544 + .30 * np.maximum(ax - .030, 0)), zl)
    f = z - zl
    o = np.sqrt(((y + .0325) / .0200) ** 2 + ((z - 1.6060) / .0265) ** 2) - 1
    return np.where(ax > .058, np.minimum(f, o * .024), f) * .975


def gola_de(c, leve=False):
    return CP.Gola(c, 1.286, 1.332, .016, .0060, .0016, -.022, fundo=.045, colunas=14 if leve else 24, lado=.010)


def peso_gola(c, gola):
    """Um peso por coluna da gola, já com 4 ossos: tira, lábio, avesso, decote e raiz da capinha andam juntos em qualquer pose."""
    th, r = gola.th, gola._r0
    W = C.pesos_da_pele(c, np.c_[np.sin(th) * r, gola.cy - np.cos(th) * r, gola.base(th) + .006], 24)
    W = (np.roll(W, 1, 0) + 2 * W + np.roll(W, -1, 0)) / 4
    W[W < np.sort(W, 1)[:, -4][:, None]] = 0
    return W / W.sum(1, keepdims=True)


def pele(c, leve, gola):
    p = c.paleta["pele"]
    base, vale, claro = (lin(p[k]) for k in ("base", "vale", "crista"))
    sol = lin("#A5603F")                                     # nariz e maçã do rosto queimados
    olho = lambda V: np.exp(-(np.linalg.norm((np.abs(V) * [1, 0, 1] + V * [0, 1, 0] - [X_OLHO, -.122, Z_OLHO]) * [1, .5, 1.5], axis=1) / .020) ** 4)  # noqa: E731
    labios = lambda V: np.exp(-(np.linalg.norm((V - [0, -.150, Z_BOCA - .002]) * [1, .8, 1.7], axis=1) / .028) ** 4)  # noqa: E731
    cab, _ = C.cabeca(c, 660 if leve else 2380, 1.214, ajuste=gola.recuar, orelha=.20 if leve else .35,
                      esconder=lambda V: liso(.004, .020, campo_cabelo(V)) - (.34 if leve else .60) * olho(V) - (.30 if leve else .50) * labios(V))
    k = liso(.008, .020, campo_cabelo(cab.V)) * (cab.V[:, 2] > 1.400)      # o couro cabeludo que fica entra, para não espreitar pelo cabelo
    cab.V -= unit(cab.V - [0, -.035, 1.475]) * (.0045 * k)[:, None]
    f = campo_cabelo(cab.V)[np.maximum(cab.F, 0)]
    cab = cab.filtra(~((f > (.022 if leve else .016)) & (cab.V[np.maximum(cab.F, 0), 2] > 1.400)).all(1))      # couro cabeludo debaixo do cabelo
    ce = cab.centros()
    gola.decote(ce)
    fora = np.hypot(ce[:, 0], ce[:, 1] - gola.cy) > np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi) - .002
    cab = cab.filtra((ce[:, 2] > gola.labio_z(ce) - gola.fundo - .012) & (abs(ce[:, 0]) < .125) & ~(fora & (ce[:, 2] < gola.labio_z(ce) + (-.030 if leve else .006))))
    th = np.arctan2(cab.V[:, 0], -(cab.V[:, 1] - gola.cy))   # o que sobrou do trapézio fica sempre por dentro da tira
    rv = np.hypot(cab.V[:, 0], cab.V[:, 1] - gola.cy)
    lim = np.interp(th, gola.th, gola._r0, period=2 * np.pi) - (.0085 if leve else .0060)
    ab = cab.V[:, 2] - gola.labio_z(cab.V)
    k = np.where(ab < .012, np.minimum(1, lim / np.maximum(rv, 1e-6)), 1)
    G_ = peso_gola(c, gola)
    q = np.maximum(liso(.002, -.012, ab), liso(1., .97, k))[:, None]
    cab.W = cab.W * (1 - q) + np.stack([np.interp(th, gola.th, w, period=2 * np.pi) for w in G_.T], 1) * q
    cab.V[:, 0] *= k
    cab.V[:, 1] = gola.cy + (cab.V[:, 1] - gola.cy) * k
    boca = np.unique(np.concatenate([np.array(k) for k in M.contornos(cab)]))      # os dois lábios encostam
    q = cab.V[boca]
    boca = boca[(abs(q[:, 0]) < .032) & (abs(q[:, 2] - Z_BOCA) < .011) & (q[:, 1] < -.115)]
    if len(boca):
        cab.V[boca, 2] = Z_BOCA - .0005 + (cab.V[boca, 2] - Z_BOCA) * (.25 if leve else .08)
    if leve:
        M.tampar(cab, .15, .06, base, lambda q: abs(q[:, 2].mean() - Z_BOCA) > .012 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base
    pinta = AC.mulher(RO.pintar(base, sol, vale, z_olho=Z_OLHO, z_boca=Z_BOCA, z_queixo=Z_QUEIXO, x_olho=X_OLHO, velho=.16, semente=9, x_boca=.0225), lin("#97544A"), Z_BOCA, .0225, sol, Z_OLHO, X_OLHO, .62, .55)
    ra = lin(c.paleta["cabelo"]["raiz"])
    des = M.Ruido(17, .010, 2)

    def tinta(P, cor):
        cor = pinta(P, cor)
        x, y, z = P.T
        t = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
        g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731
        nariz = g(z, 1.444, .020) * g(x, 0, .015) * liso(-.140, -.150, y)
        cor = M.mistura(cor, t(claro * 1.10), .55 * nariz * liso(.25, .55, des(P)))      # a pele a descascar
        cor = M.mistura(cor, t(ra * 1.4), .70 * liso(-.006, .004, campo_cabelo(P)))
        return cor * (1 - .32 * liso(1.380, 1.358, z))[:, None]
    cab.tinta = tinta
    c.rosto_bvh = cab.bvh()
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#A79C8D", "iris": c.paleta["olhos"]["base"], "pupila": "#0E0C0A"})
    out["olho_E"], out["olho_D"] = (AC.olho_ao_canto(out[k]) for k in ("olho_E", "olho_D"))
    m, _ = C.mao_antebraco(c, "Left", 190 if leve else 860, X_PELE)
    nos = [c.junta[f"LeftHand{d}{i}"] for d in ("Index", "Middle", "Ring", "Pinky") for i in (1, 2, 3)]
    jh = c.junta["LeftHand"]

    def mao(P, _c):
        """Costas da mão queimadas, palma mais clara, nós dos dedos e pó na ponta."""
        t = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
        n = sum(np.exp(-(np.linalg.norm(P - q, axis=1) / .0090) ** 2) for q in nos)
        pal = liso(jh[2] - .004, jh[2] - .018, P[:, 2])
        cor = M.mistura(t(base * .80 + sol * .20), t(claro), .40 * pal)
        return M.mistura(cor, t(vale), .38 * np.clip(n, 0, 1) * (1 - .4 * pal) + .25 * liso(X_PUNHO + .010, X_PUNHO, P[:, 0]))
    m.tinta = mao
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    return out


def pelos(c, leve):
    """Risca quase ao meio, puxado para trás das orelhas até à nuca; fios fugidos nas têmporas."""
    p = c.paleta["cabelo"]
    b, pt, ra = (lin(p[k]) for k in ("base", "ponta", "raiz"))
    risca = lambda S: np.exp(-((S[:, 0] - .006) / .0042) ** 2) * liso(-.02, -.06, S[:, 1]) * (S[:, 2] > 1.66)  # noqa: E731
    g = lambda S, q, s: np.exp(-(((S - np.array(q)) / np.array(s)) ** 2).sum(1))  # noqa: E731

    def alt(V):
        S = ref(V)
        return .0056 + .0046 * liso(.020, .055, abs(S[:, 0])) * liso(1.640, 1.690, S[:, 2]) - .0040 * risca(S) + .015 * g(S, (0, .045, 1.572), (.026, .030, .024)) + .003 * liso(1.70, 1.74, S[:, 2]) + .013 * sum(g(S, (s * .054, .020, 1.576), (.022, .030, .026)) for s in (1, -1))
    cal, alta = K.calota(c, campo_cabelo, alt, "cabelo", b, 150 if leve else 600, telha=(.011, .11, .5, .0020, 6), voltas=2, alisar=2, sombra=.38)
    ru = M.Ruido(5, .012, 2)

    def tinta(P, _c):
        """Fios que saem da risca e correm para a nuca."""
        S = ref(P)
        x, y, z = S.T
        a = np.arctan2(z - 1.560, y - .075)
        f = np.sin(a * 46 + 2. * ru(P) + 8 * np.sign(x - .006))
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(ra, (len(P), 1)), .50 * (.5 - .5 * f))
        cor = M.mistura(cor, np.tile(pt, (len(P), 1)), .55 * (np.sin(a * 15 + ru(P * 2)) > .55))
        return cor * (1 - .55 * risca(S))[:, None], .0007 * f
    cal.tinta = tinta
    pl = c.alta
    cabeca = M.juntar([M.Malha(alta.V, alta.F, sup="?"), M.Malha(pl.V, pl.F, sup="?").filtra((c.peso("Head", "Neck")[np.maximum(pl.F, 0)] > .5).all(1))]).bvh()
    ps = [((.062, -.098, 1.690), (.35, .20, -1.), .105, .0090), ((-.060, -.100, 1.692), (-.4, .10, -1.), .120, .0090), ((-.064, -.086, 1.678), (-.25, .5, -1.), .060, .0055), ((.066, -.088, 1.676), (.2, .5, -1.), .070, .0055)]
    ps = ps[:2] if leve else ps
    so_ = K.plantar(cabeca, [M.perto(cabeca, deref(x[0]))[0] for x in ps], [np.array(x[1]) for x in ps], [x[2] for x in ps], [x[3] * (1.4 if leve else 1) for x in ps], "cabelo", (ra, b, pt), 3 if leve else 7, (.0010, .0036, .0040), .30, .22, fecha=True, semente=5, giro=.2, onda=.010, massa=.7)
    so = K.sobrancelhas(c.rosto_bvh, .0118, .0470, lambda u: 1.4885 + .0056 * np.sin(np.pi * (.12 + .68 * u)) - .0040 * u, .0058, (-.0004, .0008), ra * 1.05, 5 if leve else 9, y=-.27)
    o = {"cabelo": cal, "cabelo_solto": so_, "sobrancelha": so}
    for x in o.values():
        x.W = c.w(len(x.V), Head=1)
    cal.W = C.pesos_da_pele(c, cal.V, 8)
    k = liso(.040, .060, cal.V[:, 1])[:, None] * liso(1.425, 1.385, cal.V[:, 2])[:, None]
    cal.W = cal.W * (1 - k) + c.w(len(cal.V), Head=1) * k
    c.cabelo_alto = alta
    return o


# ==========================================================================
# Saia com corpo, camisa
# ==========================================================================
def rugas(P):
    """Repuxos que nascem na cinta e nos lados do peito, e na axila."""
    x, y, z = P.T
    h = np.zeros(len(x))
    fr = liso(CY + .02, CY - .03, y)
    for s, x0, z0, dx, dz, w, f, la in ((1, .100, 1.150, -.55, -.84, .010, .8, 1), (-1, .104, 1.145, -.62, -.78, .010, .9, 1), (1, .052, 1.010, .35, .94, .011, .9, 1), (-1, .044, 1.010, .28, .96, .011, .8, 1), (1, .088, 1.008, .50, .87, .011, .8, 1), (-1, .084, 1.008, .55, .84, .011, .9, 1),
                                        (1, .080, 1.010, .30, .95, .012, .9, 0), (-1, .070, 1.010, .22, .97, .012, .9, 0), (1, .018, 1.010, -.05, .99, .011, .7, 0)):
        u, v = (s * x - x0) * dx + (z - z0) * dz, -(s * x - x0) * dz + (z - z0) * dx
        v = v + .7 * u * u
        h += f * (np.exp(-(v / w) ** 2) - .85 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.03, .02, u) * liso(.13, .04, u) * (fr if la else 1 - fr)
    return h


def vestido(c, leve, gola):
    az, li = cores(c, "saia"), cores(c, "linho")
    po = lin(c.design["cores_pintadas"]["capinha"]["po"])
    o, alto = {}, {}
    rb = AE.Anel(c.parte("tronco_pernas"), .40, 1.16, CY, nz=52, nt=96)
    rcin = lambda a: rb(a, np.full(np.shape(a), ZC)) + .0055  # noqa: E731
    zb = lambda a: Z_BARRA + .005 * np.sin(2 * np.asarray(a) + 1) + .004 * np.sin(5 * np.asarray(a))  # noqa: E731
    rq = AE.Anel(c.parte("tronco_pernas"), .40, 1.05, CY, nz=48, nt=72)
    rq.pendurar(.80)
    sa = R.Saia(ZS, zb, rcin, (.236, .212, -.036), N_PREGAS, .040, semente=11, centro=(0, CY), nasce=.30, irregular=.34, perna=lambda a, z: np.minimum(rq(a, np.maximum(z, .60)), .215), folga_perna=.014, expoente=.62)
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (Z_EM - .05), X_OM + .03 - abs(V[:, 0])), 1.41 - V[:, 2])  # noqa: E731

    def campo(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .140
        d = np.minimum(np.minimum(V[:, 2] - Z_EM, X_OM - abs(V[:, 0])), 1.41 - V[:, 2])
        return np.minimum(d, np.where(perto, gola.decote(V, -.001), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    t = R.casca_pano(c, dentro, lambda V: .0070 + .0015 * liso(1.24, 1.17, V[:, 2]), "saia", az["base"], voltas=40, campo=campo, nome="saia_corpo")
    b = t.copia()                                            # pano grosso, que faz ponte entre os peitos e desce quase direito até à cinta
    b.alisar(200, .5)
    k = (liso(Z_EM, Z_EM + .03, t.V[:, 2]) * liso(1.235, 1.185, t.V[:, 2]) * liso(.180, .140, abs(t.V[:, 0])) * liso(CY + .03, CY - .02, t.V[:, 1]))[:, None] * .75
    t.V = t.V * (1 - k) + b.V * k
    ce = t.centros()
    an = AE.Anel([t.filtra((abs(ce[:, 0]) < .165) | (ce[:, 2] < 1.08))], Z_EM - .002, 1.20, CY, nz=36, nt=72)
    an.esticar(Z_EM - .002, 1.17, .62)
    th, rr = np.arctan2(t.V[:, 0], -(t.V[:, 1] - CY)), np.hypot(t.V[:, 0], t.V[:, 1] - CY)
    k = liso(1.170, 1.110, t.V[:, 2]) * np.maximum(liso(.170, .145, abs(t.V[:, 0])), liso(1.07, 1.03, t.V[:, 2]))
    r2 = rr + np.maximum(an(th, t.V[:, 2]) - rr, 0) * k
    t.V[:, 0], t.V[:, 1] = np.sin(th) * r2, CY - np.cos(th) * r2
    t.W = C.pesos_da_pele(c, t.V, 50)
    k = liso(Z_EM + .100, Z_EM + .004, t.V[:, 2])[:, None]
    t.W = t.W * (1 - k) + pesos_tronco(c, t.V) * k
    at = AE.Anel([t], Z_EM + .0005, Z_EM + .030, CY, nz=5, nt=96)
    rt = lambda a: at(a, np.full(np.shape(a), Z_EM + .002))  # noqa: E731

    def tinta(P, _c):
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        fase, _ = sa._fase(a, 0 * a)
        pr = (R.onda(fase) - .62) * liso(Z_EM + .055, Z_EM, z)
        t_ = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
        cor = R._cor_prega(np.clip(rugas(P) + 1.4 * pr, -1, 1), az)
        perto = np.hypot(x, y - gola.cy) < .140
        so = np.exp(-((gola.decote(P, -.001) - .009) / .0016) ** 2) * perto
        co_ = np.exp(-((abs(x) - .080 - .10 * (1.20 - z)) / .0013) ** 2) * (z < 1.27) * (z > Z_EM)
        cor = cor * (1 - .26 * so - .26 * co_)[:, None]
        cor = M.mistura(cor, t_(az["vale"]), .45 * liso(ZC + .022, ZC + .012, z))
        return cor, .0032 * np.clip(rugas(P), -1, 1) - .0010 * so - .0009 * co_
    t.V += t.normais(2) * (np.clip(rugas(t.V), -.9, 1.1) * .0042)[:, None]
    # ---- franzido entre o corpete e a cinta ----
    a0, _ = sa.colunas(3 if leve else 5)
    nc = len(a0)
    fase, _ = sa._fase(a0, 0 * a0)
    on = R.onda(fase) - .60
    rc, r_t = rcin(a0), rt(a0)
    P_, Hh = [(r_t, np.full(nc, Z_EM))], [0 * on]
    for z, dr, am, hh in ((ZC + .030, .0150, .0060, 1.2), (ZC + .0180, .0135, .0070, 1.), (ZC + .0125, .0085, .0050, .2)) if not leve else ((ZC + .022, .0150, .0070, 1.), (ZC + .0125, .0085, .0040, .2)):
        r = np.maximum(r_t * .25 + (rc + dr) * .75, rc + dr) if dr > .012 else rc + dr
        P_.append((np.maximum(r, rb(a0, np.full(nc, z)) + .007) + am * on, np.full(nc, z))), Hh.append(np.clip(on * 2.2 * hh, -1, 1) - (1 - min(hh, 1)) * .3)
    for z, dr in ((ZC + .006, .0020), (ZC - .008, .0010)):
        P_.append((rc + dr, np.full(nc, z))), Hh.append(-np.ones(nc))
    G = np.array([np.c_[np.sin(a0) * r, CY - np.cos(a0) * r, z] for r, z in P_])
    g = M.grade(G, "saia", R._cor_prega(np.array(Hh), az), fechada=True, nome="saia_cintura")
    if (np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])[:nc] * unit((g.centros() - [0, CY, 0]) * [1, 1, 0])[:nc]).sum() < 0:
        g.inverter()
    g.W = pesos_tronco(c, g.V)
    g.tinta = tinta
    x_, y_, z_ = abs(t.V[:, 0]), t.V[:, 1], t.V[:, 2]
    peso = .25 + .20 * liso(.11, .165, x_) + .30 * liso(Z_EM + .05, Z_EM, z_) + .25 * liso(CY - .03, CY - .07, y_) * liso(1.03, 1.07, z_) * liso(1.15, 1.10, z_) - .12 * liso(1.10, 1.16, z_)
    tl = M.reduzir(t, 200 if leve else 900, np.clip(peso, .05, 1), uv=False)      # o peito de cima fica debaixo da capinha
    BO.emendar(tl, g, nc, 0, (0, CY), Z_EM)
    _decote(c, tl, gola)
    for lado, s in (("Left", 1), ("Right", 2)):
        k = "ED"[s - 1]
        mg, nm = _manga(c, lado, s, leve, li)
        R.costurar(tl, mg, nm, c.junta[lado + "Arm"])
        t_ = mg.tinta
        o["manga_" + k] = mg = mg.filtra(~((mg.F >= 0) & (mg.F < nm)).any(1))
        mg.tinta = t_
        if not leve:
            o["cordao_" + k] = _cordao(c, lado, li)
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > CY + .02).astype(int))
    t.tinta = tl.tinta = tinta
    o["saia_corpo"], o["saia_cintura"], alto["saia_corpo"] = tl, g, t
    g_ = o["gola"] = gola.malha("linho", li["base"] * .97, leve=leve, desce=.030)
    g_.W[:] = np.tile(peso_gola(c, gola), (len(g_.V) // len(gola.th), 1))
    # ---- saia ----
    fo, de = R.malha_saia(sa, 3 if leve else 6, 6 if leve else 12, "saia", "saia__avesso", az, virada=.016, dentro=.20, esp=.006 if leve else .0035, nome="saia")
    ha = AC.tabela_da_prega(sa, Z_BARRA - .01, ZS)
    ru = M.Ruido(8, .05, 3)

    def tinta_s(P, _c):
        """Vale escuro, crista clara; pó nos 80 da barra, em dente irregular; dois fios puxados das silvas."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        h = ha(a, z)
        cor = R._cor_prega(np.clip(h * 1.25, -1, 1), az)
        d = z - zb(a)
        n = .074 + .016 * np.sin(5 * a + 1) * np.sin(13 * a) + .006 * np.sin(41 * a + 2)
        cor = M.mistura(cor, np.tile(po * .80, (len(x), 1)), np.clip(liso(n + .014, n * .2, d) * (.50 + .20 * np.clip(h, -1, 1) + .20 * ru(P)), 0, 1))
        k2 = (R.onda(a * 34 / (2 * np.pi) + .3 * np.sin(5 * a)) - .70) * liso(ZC - .070, ZC - .02, z)
        ps = np.exp(-((d - .0165) / .0016) ** 2)
        fio = sum(np.exp(-((z - z0 - .010 * np.sin(a * 9 + z0 * 90)) / .0011) ** 2) * liso(.22, .16, abs(np.remainder(a - a0_ + np.pi, 2 * np.pi) - np.pi)) for z0, a0_ in ((.560, -1.0), (.612, 1.3), (.530, .55)))
        cor = M.mistura(cor, np.tile(az["crista"] * 1.25, (len(x), 1)), .7 * np.clip(fio, 0, 1))
        return cor * ((1 - .28 * np.clip(-k2, 0, 1)) * (1 - .24 * ps) * (1 - .45 * liso(ZC - .030, ZC - .014, z)))[:, None], .0026 * k2 - .0009 * ps
    fo.tinta = tinta_s
    for m in (fo, de):
        m.W = pesos_saia(c, m.V)
    o["saia"], o["saia_avesso"], alto["saia"] = fo, de, fo
    c.saia, c.rcin, c.rb = sa, rcin, rb
    o["cinta"] = _cinta(c, o, az, leve)
    return o, alto


def sob_a_capinha(m, gola, quanto):
    """O corpete que a capinha tapa sempre recua `quanto`: ela pousa nele em todas as poses e nunca o deixa furar."""
    r = np.hypot(m.V[:, 0], m.V[:, 1] - gola.cy) - np.interp(np.arctan2(m.V[:, 0], -(m.V[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi)
    m.V -= m.normais(2) * (quanto * liso(1.100, 1.140, m.V[:, 2]) * liso(.012, .035, r) * liso(X_OM, X_OM - .012, abs(m.V[:, 0])))[:, None]


def _cinta(c, o, az, leve):
    """Cinta de pano da mesma lã, de 26, com o nó chato à esquerda e duas pontas curtas."""
    cin = AE.Anel([o["saia"], o["saia_cintura"]], ZC - .016, ZC + .012, CY, nz=6, nt=144)
    raio = lambda a, z: np.maximum(cin(a, np.full(np.shape(a), ZC - .010)), cin(a, np.full(np.shape(a), ZC + .006))) + (.0026 if leve else .0006)  # noqa: E731
    cor = az["base"] * .86
    ps = [R.cinto(raio, ZC, .026, .0032, "saia", cor, 14 if leve else 34, (0, CY), ondula=.0014, leve=leve)]
    a = np.radians(38.)
    n = np.array([np.sin(a), -np.cos(a), 0])
    p0 = np.array([0, CY, ZC]) + n * (float(raio(np.array([a]), 0)[0]) + .0055)
    ps.append(AE.no_pano(p0, n, (0, 0, 1), (.026, .028, .018), "saia", az, voltas=2, leve=leve, nome="cinta_no"))
    an = AE.Anel([o["saia"]], .80, .955, CY, nz=20, nt=144)
    for L, ab in ((.120, .02), (.095, .16)):
        q = np.linspace(0, 1, 3 if leve else 5)
        b = a + .02 + ab * q
        z = ZC - .006 - L * q
        r = np.maximum.accumulate(an(b, np.minimum(z, .950))) + .0060
        Q = np.c_[np.sin(b) * r, CY - np.cos(b) * r, z]
        Q[0] = p0 - [0, 0, .008]
        ps.append(AE.fita_pano(Q, np.c_[np.sin(b), -np.cos(b), 0 * b], lambda t: .013 + .009 * float(liso(0, .4, t)), "saia", az, esp=.0040 if leve else .0022, pregas=1, fundo=.003, leve=leve, torce=.2, nome="cinta_ponta"))
    m = M.juntar(ps, "cinta")
    k = liso(ZC - .016, ZC - .050, m.V[:, 2])[:, None]
    m.W = pesos_tronco(c, m.V * [1, 1, 0] + [0, 0, ZC]) * (1 - k) + pesos_saia(c, m.V) * k
    return m


def _decote(c, t, gola):
    """A borda do decote vai toda para a tira da gola: nem fresta nem ombro à vista entre as duas."""
    from scipy.spatial import cKDTree
    ct = max((k for k in M.contornos(t) if t.V[k][:, 2].mean() > 1.255 and np.ptp(t.V[k][:, 0]) < .30 and abs(t.V[k][:, 0].mean()) < .04), key=len)
    th = np.arctan2(t.V[ct, 0], -(t.V[ct, 1] - gola.cy))
    r = np.interp(th, gola.th, gola._r0, period=2 * np.pi) + gola.esp * .4
    Q = np.c_[np.sin(th) * r, gola.cy - np.cos(th) * r, gola.base(th) + .0035]
    t.V[ct] = Q
    k = liso(.050, .004, cKDTree(M.reamostrar(Q, n=120, fechada=True)).query(t.V)[0])[:, None]
    G_ = peso_gola(c, gola)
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


def _manga(c, lado, s, leve, li):
    """Camisa de linho, larga, até ao punho: franze no cordão, com quatro dobras acima dele."""
    e = c.junta["LeftForeArm"][0]
    dob = [(e - .038, .85, .011, .012, 2.6 + s), (e - .004, .95, .011, -.011, .5 + s), (e + .034, .80, .011, .010, 3.6 - s), (.262, .75, .014, .012, 3.3), (.500, .75, .0085, .006, .8 + s), (.519, .95, .0080, -.005, 2.9 - s), (.537, .85, .0075, .005, 1.6 + s), (.554, .80, .0070, -.004, 4.2)]
    xs = [X_OM - .020, X_OM, .212, .238, .268, .302, .335, e - .040, e - .022, e - .004, e + .014, e + .034, .450, .480, .496, .508, .520, .532, .544, .556, .568, .575, .583, X_PUNHO, X_PUNHO - .003] if not leve else [X_OM - .018, X_OM + .002, .240, .320, e - .010, .440, .510, .545, .573, X_PUNHO, X_PUNHO - .003]
    nm = 8 if leve else 13
    fg = lambda X: .0090 + .0050 * liso(X_OM, .245, X) + .0030 * liso(.46, .52, X) - .0130 * np.exp(-((X - .574) / .007) ** 2) - .008 * liso(.565, .575, X)  # noqa: E731
    g = R.manga(c, lado, xs[0], X_PUNHO, nm, np.array(xs), fg, dob if not leve else dob[:2], "linho", li, s)
    j = c.junta[lado + "Arm"]
    a0 = g.V[:nm]                                            # o anel de dentro da costura fica debaixo do corpete
    g.V[:nm, 1:] = a0[:, 1:].mean(0) + (a0[:, 1:] - a0[:, 1:].mean(0)) * (.70 if leve else .78)
    q = (1 - (.42 if leve else .36) * liso(.372 if leve else .350, .305 if leve else .290, abs(g.V[:, 0])))[:, None]      # debaixo da capinha afina: é ela que faz o ombro, e assim nunca a fura
    g.V[:, 1:] = j[1:] + (g.V[:, 1:] - j[1:]) * q
    b = g.V[-nm:]                                            # a boca fecha contra a pele do punho
    g.V[-nm:, 1:] = b[:, 1:].mean(0) + (b[:, 1:] - b[:, 1:].mean(0)) * .72
    enc = lin("#8A7D63")

    def tinta(P, cor):
        x = abs(P[:, 0])
        a = np.arctan2(P[:, 1] - j[1], P[:, 2] - j[2])
        f = (R.onda(a * 17 / (2 * np.pi) + .3 * np.sin(3 * a)) - .65) * liso(X_OM + .055, X_OM + .010, x)
        f = f + (R.onda(a * 15 / (2 * np.pi) + .3 * np.sin(2 * a)) - .65) * liso(.530, .566, x)
        cor = cor * (1 - .30 * liso(X_OM + .016, X_OM + .004, x) - .35 * np.exp(-((x - .574) / .004) ** 2))[:, None]
        cor = M.mistura(cor, np.tile(enc, (len(P), 1)), .45 * liso(.555, .583, x))      # punho encardido
        return M.mistura(cor, np.tile(li["vale"], (len(P), 1)), .55 * np.clip(-f, 0, 1)), .0016 * f
    g.tinta = tinta
    return g, nm


def _cordao(c, lado, li):
    """Cordão que ata o punho, com nó por cima."""
    s = C.LADOS[lado]
    j = c.junta[lado + "Arm"]
    th, Ra = R.raios_braco(c, lado, [.570, .574, .578], 12)
    r = Ra[1] + .0022
    Q = np.c_[np.full(12, s * .574), j[1] + r * np.sin(th), j[2] + r * np.cos(th)]
    N = np.c_[0 * th, np.sin(th), np.cos(th)]
    m = M.varrer(Q, [(-.0030, -.001), (0, .0032), (.0030, -.001)], N, "linho", li["base"] * .62, fechada=True, tampas=False)
    m = M.juntar([m, R.no(Q[0] + N[0] * .002, N[0], .0042, "linho", li["base"] * .60)], "cordao")
    m.W = C.pesos_da_pele(c, m.V, 12)
    return m


# ==========================================================================
# Calça e sapatos
# ==========================================================================
def pernas(c, leve):
    """Calça de burel fechada, com joelho gasto, atada em z 120; sapato até z 100."""
    ca, co, li = cores(c, "calca"), cores(c, "couro"), cores(c, "linho")
    po = lin(c.design["cores_pintadas"]["capinha"]["po"])
    zk = c.junta["LeftLeg"][2]
    dob = [(zk - .030, .0070, .015, .012, np.pi), (zk + .020, .0060, .015, -.010, np.pi + .5), (.300, .0050, .018, .014, 2.4), (.225, .0070, .015, -.010, .7), (.182, .0085, .012, .008, 3.4), (.156, .0075, .011, -.006, 1.2)]
    zs = [.790, .700, .620, .550, .505, .478, .455, .432, .405, .370, .325, .285, .245, .215, .192, .172, .155, .140, .128, .118, .107, .092] if not leve else [.780, .600, .500, .440, .360, .240, .160, .120, .092]
    fg = lambda Z: .0065 + .0055 * liso(.42, .30, Z) + .0050 * liso(.21, .150, Z) - .0125 * np.exp(-((Z - Z_ATA) / .012) ** 2)  # noqa: E731
    g = R.calca(c, "Left", .79, .092, 7 if leve else 13, zs, fg, "calca", ca, dob if not leve else dob[:1], 3, joelho=.004)
    pinta = g.tinta
    ru = M.Ruido(14, .030, 3)

    def tinta(P, cor):
        cor, h = pinta(P, cor)
        z = P[:, 2]
        fr = liso(-.045, -.085, P[:, 1])
        n = ru(P)
        cor = M.mistura(cor, np.tile(ca["crista"] * 1.12, (len(P), 1)), np.exp(-((z - zk + .004) / .040) ** 2) * fr * np.clip(.55 + .4 * n, 0, 1))
        cor = M.mistura(cor, np.tile(po * .85, (len(P), 1)), np.clip(liso(.250, .120, z) * (.42 + .35 * n), 0, .8))
        return cor * (1 - .40 * np.exp(-((z - Z_ATA) / .010) ** 2))[:, None], h
    g.tinta = tinta
    o = {"calca_E": g, "calca_D": g.espelhar(c.ossos)}
    to = c.junta["LeftFoot"]
    if not leve:                                             # duas voltas de cordão e nó, do lado de fora
        a = np.linspace(0, 2 * np.pi, 13, endpoint=False)
        bv = g.bvh()
        vs = []
        for z, inc in ((Z_ATA + .004, .003), (Z_ATA - .004, -.003)):
            ce = np.array([np.interp(z, [to[2], zk], [to[i], c.junta["LeftLeg"][i]]) for i in (0, 1)])
            r = np.array([M.mais_longe(bv, (*ce, z), (np.sin(x), -np.cos(x), 0), .1) for x in a])
            r = np.where(np.isfinite(r), r, np.nanmedian(r))
            Q = np.c_[ce[0] + np.sin(a) * r, ce[1] - np.cos(a) * r, z + inc * np.cos(a)]
            vs.append(M.varrer(Q, [(-.0042, -.001), (0, .0040), (.0042, -.001)], np.c_[np.sin(a), -np.cos(a), 0 * a], "linho", li["base"] * .58, fechada=True, tampas=False))
        k = 3
        vs.append(R.no(Q[k] + [.003, 0, .003], (np.sin(a[k]), -np.cos(a[k]), 0), .0062, "linho", li["base"] * .55))
        m = M.juntar(vs, "atadura")
        m.W = C.pesos_da_pele(c, m.V, 12)
        o["atadura_E"], o["atadura_D"] = m, m.espelhar(c.ossos)
    qu, vi_ = (lin(c.paleta["couro"][k]) for k in ("quina", "vinco"))
    vi = [((to[0], -.115, .058), (0, .90, .42), .007, .0020, .045)]
    b, _ = R.calcado(c, "Left", .100, .0040, .0055, "couro", co["base"], 100 if leve else 330, 20 if leve else 60, vincos=vi, boca=lambda V: np.interp(V[:, 1], [to[1] - .085, to[1] - .05, to[1], to[1] + .05], [.076, .092, .098, .102]), larg_sola=.0025, bico=.003)
    y0 = b.V[:, 1].min()
    b.cor = M.mistura(b.cor, np.tile(qu, (len(b.V), 1)), .70 * liso(y0 + .050, y0, b.V[:, 1]) * (b.V[:, 2] > .008))

    def tinta_b(P, cor):
        """Costura do peito do pé e o pó que sobe da sola."""
        f = np.exp(-(((P[:, 1] - to[1] + .052) / .0032) ** 2)) * liso(.030, .036, P[:, 2])
        cor = M.mistura(cor, np.tile(vi_, (len(P), 1)), .75 * f)
        return M.mistura(cor, np.tile(po * .8, (len(P), 1)), np.clip(liso(.050, .008, P[:, 2]) * (.45 + .4 * ru(P)), 0, .75)), .0010 * f
    b.tinta = tinta_b
    o["sapato_E"], o["sapato_D"] = b, b.espelhar(c.ossos)
    return o


def faca(c, versao):
    from comum import montar as MO
    return MO.de_prop(PR.faca(versao), c, "sec_arma", matriz_faca(c), PR.pintor_faca)
