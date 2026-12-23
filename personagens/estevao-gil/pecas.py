"""As peças do Estêvão, de dentro para fora: chama os módulos comuns com as medidas dele."""
import numpy as np

import colete as CO
from comum import corpo as C, malha as M, mechas as K, roupa as R
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
ZC, ZB, CY = 1.015, .880, -.045              # cinto, barra do colete, eixo do tronco
Z_TUN = .640
X_ROLO, ALT_ROLO = .438, .045                # fim do rolo: 25 acima do cotovelo (x 463)
CAP = CO.CAP
ESC, TR = 1.0105, np.array([0, 0, -.0181])   # cabeça do corpo do design -> cabeça do cepo
RAIO_CABO = .0165


def ref(V):
    """Ponto do modelo -> cabeça do design, onde o rosto foi desenhado."""
    return (np.asarray(V) - TR) / ESC


def novo(P):
    return np.asarray(P) * ESC + TR


def ossos(c0):
    """Seis extras. `c0`: corpo já em T-pose."""
    pal = palma(c0, "Right", RAIO_CABO)
    a = np.radians(-41.8)                                    # a cunha pendura por fora do velo
    rc = float(c0.raio_h("tronco", np.array([.985]), np.array([a]), (0, CY))[0]) + .062
    cu = np.array([np.sin(a) * rc, CY - np.cos(a) * rc])
    return [("sec_arma", "RightHand", pal, pal + [.10, 0, 0], (0, -1, 0)), ("sec_cunha", "Hips", (*cu, .996), (*cu, .840), None),
            ("sec_tunica_F", "Hips", (0, -.140, .930), (0, -.215, Z_TUN), None), ("sec_tunica_T", "Hips", (0, .100, .930), (0, .150, Z_TUN), None),
            ("sec_tunica_E", "Hips", (.225, CY, .930), (.250, CY, Z_TUN), None), ("sec_tunica_D", "Hips", (-.225, CY, .930), (-.250, CY, Z_TUN), None)]


VOLTA = {"sec_arma": {"RightHand": 1}, "sec_cunha": {"Hips": 1}, "sec_tunica_F": {"LeftUpLeg": .35, "RightUpLeg": .35, "Hips": .3}, "sec_tunica_T": {"Hips": .6, "LeftUpLeg": .2, "RightUpLeg": .2},
         "sec_tunica_E": {"LeftUpLeg": .6, "Hips": .4}, "sec_tunica_D": {"RightUpLeg": .6, "Hips": .4}}


def cores(p, k="ruivo"):
    d = p[k]
    b = lin(d["base"]) * .90
    return dict(base=b, vale=lin(d["vale"]), crista=lin(d["crista"]) if "crista" in d else np.clip(b * 1.18, 0, 1), avesso=lin(d["avesso"]) if "avesso" in d else b * .35)


def pesos_tunica(c, V):
    """Do cinto para baixo: quadril -> 4 painéis pelo ângulo; do lado, um pouco da coxa."""
    x, y, z = V.T
    th = np.arctan2(x, -(y - CY))
    t = liso(.960, .80, z)
    f, tr = np.clip(np.cos(th), 0, 1) ** 2, np.clip(-np.cos(th), 0, 1) ** 2
    e, d = np.clip(np.sin(th), 0, 1) ** 2, np.clip(-np.sin(th), 0, 1) ** 2
    e_ = liso(-.045, .045, x)
    ab = np.abs(np.degrees(th))
    cx = t * (.78 * liso(110, 70, ab) + .20 * liso(70, 110, ab) * liso(165, 120, ab))      # frente e lados seguem a coxa: sem isto o joelho alto fura a lã
    q = t - cx
    return c.w(len(V), Hips=1 - t, LeftUpLeg=cx * e_, RightUpLeg=cx * (1 - e_), sec_tunica_F=q * f, sec_tunica_T=q * tr, sec_tunica_E=q * e, sec_tunica_D=q * d)


# ==========================================================================
def corpo_visivel(c, leve):
    p = c.paleta["pele"]
    base, quei, claro = (lin(p[k]) for k in ("base", "queimado", "braco_de_cima"))
    sob_cabelo = lambda V: liso(0, .012, campo_cabelo(V)) + liso(.004, .016, campo_barba(V))  # noqa: E731
    cab, alta = C.cabeca(c, 500 if leve else 1790, 1.462, esconder=lambda V: np.clip(sob_cabelo(V), 0, 1))
    cab.cor[:] = base

    def tinta(P, _c):
        x, y, z = ref(P).T
        g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731
        nariz = g(z, 1.592, .022) * liso(-.150, -.168, y)
        maca = g(z, 1.590, .020) * g(abs(x), .046, .022) * liso(-.09, -.12, y)
        nuca, testa = liso(.0, .03, y) * liso(1.56, 1.50, z), .30 * liso(1.655, 1.69, z)
        cor = M.mistura(np.tile(base, (len(x), 1)), np.tile(quei * .92, (len(x), 1)), np.clip(.85 * nariz + .65 * maca + .5 * nuca + testa + .7 * liso(.075, .085, abs(x)), 0, 1))
        orb = g(z, 1.6325, .0135) * g(abs(x), .031, .021) * liso(-.09, -.13, y)
        linha = g(z, 1.6415, .0022) * g(abs(x), .031, .015) * liso(-.10, -.13, y)      # vinco da pálpebra
        cilio = g(z, 1.6362, .0016) * g(abs(x), .031, .014) * liso(-.10, -.13, y)
        cor = cor * (1 - .34 * orb - .25 * linha - .45 * cilio)[:, None]
        lab = g(z, 1.5545, .0050) * g(x, 0, .021) * liso(-.145, -.158, y)
        cor = M.mistura(cor, np.tile(lin("#8A5040"), (len(x), 1)), .75 * lab)
        cor = cor * (1 - .65 * g(z, 1.5568, .0011) * g(x, 0, .024) * liso(-.14, -.155, y))[:, None]
        pelo = liso(-.012, .004, np.maximum(campo_barba(P), campo_cabelo(P)))          # pele escura sob o pelo
        return M.mistura(cor, np.tile(lin("#4A2F20") * .8, (len(x), 1)), .80 * pelo)
    cab.tinta = tinta
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#B5A998", "iris": "#6A5238", "pupila": "#120D0A"})
    del claro
    for lado in ("Left",):
        m, _ = C.mao_antebraco(c, lado, 190 if leve else 740, .419)
        xm = c.junta["LeftHand"][0]
        t = liso(.46, .64, m.V[:, 0])
        m.cor = M.mistura(np.tile(base, (len(m.V), 1)), np.tile(quei, (len(m.V), 1)), .25 + .55 * t)
        n = m.normais()
        nos = np.zeros(len(m.V))
        for d in ("Index", "Middle", "Ring", "Pinky"):
            for i in (1, 2, 3):
                nos += np.exp(-(np.linalg.norm(m.V - c.junta[f"LeftHand{d}{i}"], axis=1) / .012) ** 2)
        m.cor *= (1 - .22 * np.clip(nos, 0, 1) * (n[:, 2] > 0) - .10 * (n[:, 2] < -.5) * (m.V[:, 0] < xm + .1) * 0)[:, None]
        out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    return out, alta


def campo_cabelo(V):
    """Linha do cabelo: testa em z 1692, têmpora, costeleta que encontra a barba, atrás da orelha, nuca."""
    x, y, z = ref(V).T
    ax = abs(x)
    # fronteira em altura conforme a profundidade
    zl = np.interp(y, [-.165, -.150, -.120, -.095, -.080, -.055, -.030, -.008, .020, .06], [1.697, 1.695, 1.690, 1.672, 1.610, 1.606, 1.640, 1.600, 1.540, 1.522])
    f = z - zl
    or_ = np.sqrt(((y + .036) / .024) ** 2 + ((z - 1.617) / .034) ** 2) - 1       # em volta da orelha
    f = np.where(ax > .066, np.minimum(f, or_ * .024), f)
    bico = .006 * np.sin(ax * 190)
    return f + bico * (y < -.12)


def campo_barba(V):
    x, y, z = ref(V).T
    ax = abs(x)
    alto = np.interp(y, [-.175, -.150, -.130, -.105, -.080, -.060], [1.567, 1.560, 1.560, 1.572, 1.612, 1.614])
    baixo = np.interp(y, [-.165, -.12, -.09, -.06, -.04], [1.496, 1.484, 1.494, 1.515, 1.530])
    f = np.minimum(alto - z, z - baixo)
    f = np.minimum(f, -.052 - y)
    labio = np.sqrt((x / .024) ** 2 + ((z - 1.5545) / .0085) ** 2) - 1
    f = np.minimum(f, np.where(y < -.13, labio * .011, 9))
    bigode = np.minimum(1.5765 - .10 * ax - z, z - 1.5615 + .10 * ax)              # buço
    b = np.where((ax < .036) & (y < -.135), bigode, -9)
    return np.maximum(f, b)


def pelos(c, leve):
    p = c.paleta["cabelo"]
    b, pt, rz = lin(p["base"]) * .85, lin(p["ponta"]) * .85, lin(p["raiz"])
    r = np.random.default_rng(3)
    # ---- cabelo: calota com tufos grandes + mechas na borda e no alto ----
    alt_ = lambda V: .014 + .010 * liso(1.68, 1.73, V[:, 2]) + .006 * liso(-.10, -.14, V[:, 1]) * liso(1.69, 1.71, V[:, 2]) + .003 * liso(.0, .03, V[:, 1])  # noqa: E731
    alt = lambda V: alt_(ref(V))  # noqa: E731
    cal, alta = K.calota(c, campo_cabelo, alt, "cabelo", b, 170 if leve else 510, (.030, .062, .026, .012, 2))
    chao = alta.bvh()

    def onde(Q):
        d = campo_cabelo(Q)
        return (d < .014) | (r.random(len(Q)) < .00004)
    Q, N = K.semear(alta, 0.030 if leve else .021, 5, onde)
    Q, N = (Q[:14], N[:14]) if leve else (Q, N)
    alto = K.semear(alta, .036, 9, lambda Q: campo_cabelo(Q) > .02)          # poucas no alto, para quebrar a calota
    if not leve:
        Q, N = np.vstack([Q, alto[0]]), np.vstack([N, alto[1]])
    rod = novo([.012, .012, 1.735])                      # redemoinho
    D = []
    for q, n in zip(Q, N):
        d = unit(q - rod) + np.array([.35 if q[1] < -.08 else 0, 0, -.6])
        D.append(unit(d - n * (d @ n)))
    m1 = K.plantar(chao, Q, D, r.uniform(.036, .058, len(Q)), r.uniform(.015, .023, len(Q)) * (1.4 if leve else 1), "cabelo", (rz, b, pt * .85), 3, (-.005, .003, .003), .12, .26, semente=4, giro=.25, onda=.006)
    out = {"cabelo": M.juntar([cal, m1], "cabelo")}
    # ---- barba ----
    ab_ = lambda V: .010 + .008 * liso(1.545, 1.505, V[:, 2]) * liso(-.09, -.14, V[:, 1]) - .004 * liso(-.09, -.06, V[:, 1])  # noqa: E731

    ab = lambda V: ab_(ref(V))  # noqa: E731

    def chave_b(m):                                          # lados, queixo por baixo e bigode em ilhas próprias
        n, C_ = m.normais(3)[np.maximum(m.F, 0)][:, :3].mean(1), ref(m.centros())
        k = (C_[:, 0] > 0).astype(int)
        k = np.where(M.maioria(m, n[:, 2] < -.55, 3) > 0, 2 + k, k)
        return np.where((C_[:, 2] > 1.5545) & (abs(C_[:, 0]) < .034) & (C_[:, 1] < -.135), 5, k)
    cal, alta = K.calota(c, campo_barba, ab, "cabelo", b, 110 if leve else 380, (.019, .040, .016, .007, 8), nome="barba", chave=chave_b)
    chao = alta.bvh()

    def onde2(Q):
        return ((campo_barba(Q) < .010) & (ref(Q)[:, 2] < 1.55)) | (r.random(len(Q)) < .00004)
    Q, N = K.semear(alta, 0.026 if leve else .0165, 6, onde2)
    Q, N = (Q[:8], N[:8]) if leve else (Q, N)
    D = [unit(np.array([q[0] * -2.0, -.15, -1.])) for q in Q]
    m2 = K.plantar(chao, Q, D, r.uniform(.022, .036, len(Q)), r.uniform(.012, .017, len(Q)) * (1.4 if leve else 1), "cabelo", (rz, b, pt * .85), 2, (-.004, .002, .002), .2, .24, semente=5, giro=.2)
    # bigode: duas mechas de cada lado
    pele = c.parte("cabeca")
    Q = [novo([s * x, -.172, zz]) for s in (1, -1) for x, zz in ((.002, 1.5715), (.012, 1.5700))]
    D = [np.array([s * 1., .25, -g]) for s in (1, -1) for g in (.28, .75)]
    m3 = K.plantar(pele, Q, D, (.036 if leve else .034), .0115, "cabelo", (b, b, pt * .8), 3, (.000, .0040, -.002), .06, .24, semente=6, giro=.1)
    out["barba"] = M.juntar([cal, m2, m3], "barba")
    # ---- sobrancelha grossa: a esquerda mais alta ----
    out["sobrancelha"] = K.sobrancelhas(pele, .0115, .0520, lambda u: 1.6470 + .0060 * np.sin(np.pi * (.12 + .74 * u)) - .0045 * u, .0082, (0., .0025), b * .8, 4 if leve else 8)
    for m in out.values():
        m.W = c.w(len(m.V), Head=1)
    return out


def _manga(c, lado, s, leve, ru):
    x1 = X_ROLO - ALT_ROLO + .010
    dob = [(.393, .85, .010, .004, .6 + s), (.370, 1.0, .0115, .006, 2.4 + s), (.343, .8, .013, .008, .2 * s), (.303, .55, .016, .012, 3.6 - s)]
    xs = np.array([.180, .215, .24, .268, .288, .304, .318, .332, .343, .354, .365, .374, .384, .394, x1]) if not leve else np.array([.206, .224, .30, .352, x1])
    cr = dict(ru, base=ru["base"] * .75 + lin("#A8624A") * .25)
    return R.manga(c, lado, .180, x1, 9 if leve else 16, xs, lambda X: .008 + .005 * liso(.32, .38, X) - .003 * liso(.38, .406, X) - (.013 * liso(.222, .208, X) if leve else .004 * liso(.235, .185, X)), dob if not leve else dob[1:3], "ruivo", cr, s)


def roupa(c, leve):
    p = c.paleta
    ru, cs, li, co = cores(p), cores(p, "castanho"), lin(p["linho"]["base"]), lin(p["couro"]["base"])
    o, inteiras = {}, {}
    # ---- camisa: gola com fenda e cordão ----
    o["camisa_gola"] = R.gola(c, 1.474, 1.520, .017, .0105 if leve else .0045, .0015, "linho", li, 9 if leve else 16, fenda=.010, cy=-.005)
    # ---- túnica: tronco (casca com ponte), gola, saia de pregas, mangas ----
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (ZC - .03), .224 - abs(V[:, 0])), 1.57 - V[:, 2])  # noqa: E731

    def campo_t(V):
        x, y, z = V.T
        plano = np.interp(y, [-.07, .0, .05], [1.460, 1.493, 1.512]) - z            # decote reto, inclinado
        return np.minimum(dentro(V), plano)
    t = R.casca_pano(c, dentro, .0060, "ruivo", ru["base"], voltas=16, campo=campo_t, nome="tunica_tronco")
    # dobras em V que saem da axila e franzido em cima do cinto
    x, y, z = t.V.T
    h = 0 * x
    for s in (1, -1):
        for dx, dz, a in ((-.10, .035, 1.), (-.115, -.02, .8), (-.09, -.075, .6)):
            A_, B_ = np.array([s * .205, 1.335]), np.array([s * (.205 + dx), 1.335 + dz])
            d = unit((B_ - A_)[None])[0]
            q = np.c_[x, z] - A_
            ao, tr = q @ d, q @ np.array([-d[1], d[0]])
            h += a * np.exp(-(tr / (.006 + .10 * np.clip(ao, 0, 1))) ** 2) * liso(-.01, .02, ao) * liso(.13, .05, ao)
    th = np.arctan2(x, -(y - CY))
    h += .8 * (R.onda(th * 11 / (2 * np.pi) + .15 * np.sin(3 * th)) - .6) * liso(ZC + .24, ZC + .01, z)
    t.V += t.normais(2) * (h * .0075)[:, None]
    t.cor[:] = ru["base"]

    def dobras_t(P, _c):
        """Franzido que o cinto aperta e rugas que saem da axila e da gola, no texel."""
        x, y, z = P.T
        th = np.arctan2(x, -(y - CY))
        f = th * 26 / (2 * np.pi) + .22 * np.sin(3 * th + 1) + .10 * np.sin(z * 21 + 2 * th)
        i = np.floor(f)
        alto = ZC + .09 + .24 * np.abs(np.sin(i * 12.9898 + 3) * 43758.5453 % 1)      # cada prega morre numa altura
        fr = (R.onda(f) - .72) * liso(alto, ZC + .012, z)
        g = np.zeros(len(x))
        for s, a, xx, zz, dx, dz, w in ((1, 1., .10, 1.37, -.75, -.66, .010), (-1, .9, .11, 1.36, -.80, -.60, .011), (1, .7, .11, 1.33, -.9, -.44, .009), (-1, .6, .10, 1.40, -.70, -.71, .009)):
            u, v = (s * x - xx) * dx + (z - zz) * dz, -(s * x - xx) * dz + (z - zz) * dx
            v = v + .9 * u * u
            g += a * (np.exp(-(v / w) ** 2) - .9 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.02, .03, u) * liso(.30, .10, u)
        h = fr * 1.25 + .75 * g * (y < CY + .02)
        return R._cor_prega(np.clip(h * 1.2, -1, 1), ru), h * .0060
    t.tinta = dobras_t
    tl = M.reduzir(t, 200 if leve else 640, uv=False)
    if leve:                                                 # o ombro da túnica acaba no próprio anel da manga
        mangas_leve = {lado: _manga(c, lado, s, True, ru) for lado, s in (("Left", 1), ("Right", 2))}
        for lado, m in mangas_leve.items():
            R.costurar(tl, m, 9, c.junta[lado + "Arm"])
    n0 = len(tl.F)
    tl = M.tampar(tl, pular=lambda P: abs(P[:, 0]).min() < .15)          # fundo da cava: pelo vão do braço não se vê o oco
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > -.02).astype(int) + 2 * (np.arange(len(tl.F)) >= n0) * (1 + (tl.centros()[:, 0] > 0)))
    tl.tinta = dobras_t
    rq = C.Raios(c, ["tronco_pernas"], .62, 1.05, (0, CY), 26)
    sa = R.Saia(ZC + .004, lambda a: Z_TUN + .004 * np.sin(3 * np.asarray(a) + 1) + .003 * np.sin(7 * np.asarray(a)), lambda a: rq(a, np.full(np.shape(a), ZC)) + .0065, (.243, .176, CY), 11, .022, semente=4, centro=(0, CY), perna=lambda a, z: rq(a, z), folga_perna=.018 if leve else .008, irregular=.60, expoente=.45, nasce=.22,
                calma=lambda a, t: 1 + 1.25 * liso(1.45, .95, np.abs((np.asarray(a) + np.pi) % (2 * np.pi) - np.pi)) * liso(.40, .66, t))      # na frente a barriga alisava as pregas
    fo, de = R.malha_saia(sa, 2 if leve else 5, 4 if leve else 7, "ruivo", "ruivo__avesso", ru, dentro=.045 if leve else .085, esp=.007 if leve else .006, nome="tunica_saia")

    def aberta(P, cor):
        """Abertura de 120 de cada lado: a aba da frente deita por cima da de trás (linha funda, pesponto ao lado)."""
        x, y, z = P.T
        d = (y - CY - .012 + .010 * np.sin(z * 30)) + .10 * (z - Z_TUN) * 0
        k = (abs(x) > .08) * liso(Z_TUN + .125, Z_TUN + .110, z)
        fenda, sombra = np.exp(-(d / .0018) ** 2) * k, np.exp(-(np.maximum(d, 0) / .010) ** 2) * (d > 0) * k
        ponto = np.exp(-((d + .012) / .0013) ** 2) * k
        return cor * (1 - .80 * fenda - .34 * sombra * (1 - fenda) - .22 * ponto)[:, None], (.0022 * (d < 0) * liso(-.03, -.004, d) - .0010 * ponto) * k
    fo.tinta = aberta
    for m in (fo, de):
        m.W = pesos_tunica(c, m.V)
        th = np.arctan2(m.V[:, 0], -(m.V[:, 1] - CY))
        lado = np.abs(np.abs(th) - np.pi / 2)
        m.cor *= (1 - .10 * np.exp(-(lado / .05) ** 2) * (m.V[:, 2] < Z_TUN + .13))[:, None]
    # tampa escura por dentro, para o vão da saia não mostrar o céu
    a = np.linspace(0, 2 * np.pi, 8 if leve else 14, endpoint=False)
    P_ = np.stack([np.stack([k * np.sin(a) * .20, CY - k * np.cos(a) * .13, np.full(len(a), .775 + .03 * (1 - k))], -1) for k in (1., .02)])
    tp = M.grade(P_, "ruivo__avesso", ru["vale"] * .8, fechada=True)
    if tp.normais()[:, 2].mean() > 0:
        tp.inverter()
    tp.W = pesos_tunica(c, tp.V)
    tp.W = c.w(len(tp.V), Hips=.5) + .5 * tp.W
    o["_tunica_tronco"], o["_tunica_saia"], o["tunica_avesso"], o["tunica_tampa"] = tl, fo, de, tp
    for lado, s in (("Left", 1), ("Right", 2)):
        o["manga_" + "ED"[s - 1]] = mangas_leve[lado] if leve else _manga(c, lado, s, False, ru)
        rl = R.rolo_manga(c, lado, X_ROLO, ALT_ROLO, .016, "ruivo", ru, "linho", li, .010, 9 if leve else 13, leve, s)
        o["rolo_" + "ED"[s - 1]] = M.juntar(rl, "rolo")
    # ---- calça ----
    kz = c.junta["LeftLeg"][2]
    J3 = .045                                                # passo das 3 rugas largas de trás do joelho
    zs = [.80, .70, .635] + [kz + J3 * k / 2 for k in (4, 3, 2, 1, 0, -1, -2, -3)] + [.39, .30, .238, .216, .196, .178, .160, .144, .128, .112] if not leve else [.80, .66, kz + .045, kz, kz - .045, .33, .205, .165, .118]
    fg = lambda Z: .009 + .004 * liso(.62, .52, Z) + .006 * liso(.30, .20, Z) + .008 * np.exp(-((Z - .160) / .034) ** 2)  # noqa: E731
    for lado, s in (("Left", 1), ("Right", 2)):
        dob = [(kz + J3, .0125, .021, .014, np.pi), (kz, .0155, .021, -.008, np.pi + .3 * (s - 1.5)), (kz - J3, .0125, .021, -.016, np.pi - .2), (kz + .070, .005, .016, .012, .5), (kz - .062, .005, .016, .0, -.4),
               (.226, .0095, .013, .014, 2.6 + s), (.187, .0150, .013, -.010, .3 + s), (.150, .0140, .012, .010, 3.0 - s)]
        o["calca_" + "ED"[s - 1]] = R.calca(c, lado, .80, .11, 10 if leve else 17, zs, fg, "castanho", cs, dob if not leve else dob[:3] + dob[6:7], s, joelho=.0085, some=(.635, .73, .040) if leve else (.650, .740, .028))
    jo = c.junta["LeftLeg"]
    cc = o["calca_E"]
    if not leve:
        q = np.array([jo[0] + .004, -.12, jo[2] - .060])
        rm, pt = R.remendo(cc, q, (1, 0, 0), (0, 0, 1), .078, .092, "ruivo", lin(p["ruivo"]["remendo"]), li, (5, 5), pontos=4, relevo=.0042)
        rm.W, pt.W = C.pesos_da_pele(c, rm.V, 12), C.pesos_da_pele(c, pt.V, 12)
        o["remendo"], o["remendo_ponto"] = rm, pt
    else:
        q = np.array([jo[0] + .004, -.12, jo[2] - .060])
        rm, _ = R.remendo(cc, q, (1, 0, 0), (0, 0, 1), .078, .092, "ruivo", lin(p["ruivo"]["remendo"]), li, (3, 3), pontos=0)
        rm.W = C.pesos_da_pele(c, rm.V, 12)
        o["remendo"] = rm
    # ---- botas ----
    to = c.junta["LeftFoot"]
    vinc = [((to[0], -.075, .088), (0, .62, .78), .008, .0042, .055), ((to[0], -.058, .112), (0, .45, .89), .008, .0030, .055), ((to[0], -.150, .045), (0, .95, .3), .007, .0016, .05)]
    b, balta = R.calcado(c, "Left", .128, .0065, .012, "couro", co, 106 if leve else 330, 34 if leve else 90, vincos=vinc)
    bico = liso(-.19, -.235, b.V[:, 1])
    b.cor = M.mistura(b.cor, np.tile(lin(p["couro"]["quina"]), (len(b.V), 1)), .6 * bico * (b.V[:, 2] > .014))
    o["bota_E"], o["bota_D"] = b, b.espelhar(c.ossos)
    if not leve:
        bb = balta.bvh()
        def volta_(z0, dz, n=16, fase=0.):  # noqa: E306
            C_, N_ = [], []
            for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
                z = z0 + dz * np.cos(a + fase)
                e = np.array([to[0], to[1] - .004, z])
                d = np.array([np.sin(a), -np.cos(a), 0])
                rr = M.mais_longe(bb, e, d, .15)
                C_.append(e + d * ((rr if np.isfinite(rr) else .05) + .0008))
                N_.append(d)
            return np.array(C_), np.array(N_)
        pf = [(-.004, 0), (0, .0032), (.004, 0)]
        ti = []
        for z0, dz, fa in ((.103, .004, 0), (.092, -.004, .5)):
            C_, N_ = volta_(z0, dz, 10, fa)
            ti.append(M.varrer(C_, pf, N_, "couro", lin(p["couro"]["vinco"]) * 1.2, fechada=True))
        C_, N_ = volta_(.097, 0, 16)
        k0, n0 = C_[4], N_[4]                               # nó por fora
        ti.append(R.no(k0 + n0 * .004, n0, .0062, "couro", lin(p["couro"]["vinco"]) * 1.35))
        for s, L in ((1, .040), (-1, .032)):
            lp = np.array([k0 + n0 * .004, k0 + n0 * .009 + np.array([0, s * .009, -.008]), k0 + n0 * .008 + np.array([0, s * .014, -L])])
            ti.append(M.varrer(lp, [(-.003, -.0008), (-.003, .0012), (.003, .0012), (.003, -.0008)], np.tile(n0, (3, 1)), "couro", lin(p["couro"]["base"]) * .8))
        T_ = M.juntar(ti, "tira_bota")
        T_.W = C.pesos_da_pele(c, T_.V, 16)
        o["tira_bota_E"], o["tira_bota_D"] = T_, T_.espelhar(c.ossos)
    return o, inteiras


def cinto(c, velo_alta, leve):
    """Correia sobre o velo apertado; devolve também o centro e a normal da fivela."""
    from comum.malha import mais_longe
    co = lin(c.paleta["couro"]["base"])
    b = velo_alta.bvh()
    th = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    r = np.array([[mais_longe(b, (0, CY, z), (np.sin(a), -np.cos(a), 0), .5) for a in th] for z in (ZC - .010, ZC + .010)])
    r = np.nanmax(np.where(np.isfinite(r), r, np.nan), 0) if np.isfinite(r).any(0).all() else np.fmax(*r)
    r = np.where(np.isfinite(r), r, np.nanmedian(r))
    r = C.raio_convexo(th, r)
    raio = lambda a, z: np.interp(a % (2 * np.pi), np.r_[th, 2 * np.pi], np.r_[r, r[0]]) + .0005  # noqa: E731
    g = R.cinto(raio, ZC, .038, .004, "couro", co, 16 if leve else 28, (0, CY), ondula=.0025, leve=leve)
    ps = [g]
    # ponta de 120: passa na argola e cai por dentro da volta, para a esquerda dele
    cair = lambda a: -.055 * liso(.30, .62, a) ** 1.3  # noqa: E731
    pt = R.cinto(raio, ZC, .034, .0035, "couro", co * .95, 4 if leve else 7, (0, CY), th0=.10, th1=.66, dr=.0045, leve=leve, tomba=cair)
    ps.append(pt)
    rf = float(raio(np.array([0.]), 0)[0])
    m = M.juntar(ps, "cinto")
    m.W = c.w(len(m.V), Hips=1)
    return m, np.array([0, CY - rf - .0045, ZC])
