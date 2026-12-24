"""As peças do Afonso, de dentro para fora: chama os módulos comuns com as medidas dele. A capa e o capuz estão em capa.py."""
import numpy as np
from mathutils import Vector

import capa as CA
import props as PR
from comum import acabamento as AC, avental as AE, bocas as BO, cabeca_pano as CP, corpo as C, malha as M, mechas as K, rosto as RO, roupa as R
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
ZC, CY = .950, -.030                         # cinto, eixo do tronco
Z_BARRA = .640                               # barra da camisa
X_OM, X_PUNHO = .214, .626                   # casca do ombro; boca da manga, no punho
Z_CALCA = .350                               # a calça acaba sob as faixas
Z_FAIXA = (.084, .398)
RAIO_CORDA = .0085                           # as duas cordas juntas na mão
BOLSA = (.258, -.040, .900)                  # meio da boca da bolsa
CHOCALHO, FACA = 22., -98.                   # graus em volta do cinto
Z_BOCA, Z_OLHO, Z_QUEIXO = 1.4020, 1.4722, 1.374

# Alvos por cima dos do design: 25 anos, seco, pescoço fino, ombro estreito, olho mais aberto, orelha um pouco de abano
ALVOS = {"neck/neck-scale-horiz-decr": .35, "head/head-age-incr": .10, "head/head-oval": .20, "torso/measure-shoulder-dist-incr": 0., "torso/torso-scale-horiz-decr": .25, "chin/chin-width-incr": 0., "chin/chin-bones-incr": .45,
         "mouth/mouth-lowerlip-volume-incr": .25, "eyes/l-eye-height2-incr": .35, "eyes/r-eye-height2-incr": .35, "ears/l-ear-wing-incr": .35, "ears/r-ear-wing-incr": .45}
MACROS = {"age": .46}

FUNDA = ["sec_arma", "sec_funda_2", "sec_funda_malha", "sec_funda_solta1", "sec_funda_solta2", "sec_pedra"]
NOMES = FUNDA + ["sec_bolsa", "sec_capuz", "sec_capa_T1", "sec_capa_T2", "sec_capa_E1", "sec_capa_E2"]
VOLTA = {**{k: {"RightHand": 1} for k in FUNDA}, "sec_bolsa": {"Hips": 1}, "sec_capuz": {"Head": 1},
         "sec_capa_T1": {"Spine2": .4, "Hips": .6}, "sec_capa_T2": {"Hips": 1}, "sec_capa_E1": {"Spine2": .4, "Hips": .6}, "sec_capa_E2": {"Hips": 1}}


def ossos(c):
    pd = palma(c, "Right", RAIO_CORDA)
    X, Y, Z = np.array([0, 0, 1.]), np.array([-1., 0, 0]), np.array([0, -1., 0])       # eixos da funda no descanso
    L = []
    for n in FUNDA:
        p, pai, _ = PR.PIVOS[n]
        p = np.array(p, float) / 1000
        q = pd + X * p[0] + Y * p[1] + Z * p[2]
        L.append((n, pai.replace("mixamorig:", ""), q, q + Y * .06, tuple(Z)))
    L += [("sec_bolsa", "Hips", (.222, BOLSA[1], BOLSA[2]), (.222, BOLSA[1], BOLSA[2] - .18), None), ("sec_capuz", "Neck", (0, .035, 1.375), (0, .035, 1.500), None)]
    for k, a, b, t in (("T", (0, .130, CA.Z1), (0, .165, CA.Z2), (0, .205, .300)), ("E", (.120, -.130, CA.Z1), (.150, -.165, CA.Z2), (.170, -.200, .335))):
        L += [(f"sec_capa_{k}1", "Spine2", a, b, None), (f"sec_capa_{k}2", f"sec_capa_{k}1", b, t, None)]
    return L


def cores(p, k, pre=""):
    d = p[k]
    n_ = lambda n: (pre if n == "base" else f"{pre}_{n}") if pre else n  # noqa: E731
    b = lin(d[n_("base")])
    g = lambda n, f: lin(d[n_(n)]) if n_(n) in d else b * f  # noqa: E731
    return dict(base=b, vale=g("vale", .45), crista=g("crista", 1.2), avesso=lin(d["avesso"]) if "avesso" in d else b * .40)


# ==========================================================================
# Cabeça e mãos
# ==========================================================================
def gola_de(c, leve=False):
    return CP.Gola(c, 1.270, 1.314, .017, .0060, .0016, -.026, fundo=.045, colunas=16 if leve else 24, lado=.012)


def campo_cabelo(V):
    """Linha do cabelo: testa, têmpora, costeleta, volta da orelha, nuca (> 0 há cabelo)."""
    x, y, z = V.T
    ax = abs(x)
    zl = np.interp(y, [-.160, -.145, -.125, -.108, -.092, -.078, -.066, -.050, -.032, -.014, .004, .020, .05], [1.538, 1.5365, 1.532, 1.522, 1.502, 1.462, 1.448, 1.450, 1.484, 1.446, 1.402, 1.372, 1.366])
    f = z - zl
    o = np.sqrt(((y + .042) / .021) ** 2 + ((z - 1.456) / .037) ** 2) - 1
    f = np.where(ax > .062, np.minimum(f, o * .022), f)
    return f + .004 * np.sin(ax * 170 + 1) * (y < -.11)


def pele(c, leve, gola):
    p = c.paleta["pele"]
    base, sol, testa, vale = (lin(p[k]) for k in ("base", "sol", "testa", "vale"))
    cab, _ = C.cabeca(c, 650 if leve else 2350, 1.205, ajuste=gola.recuar, esconder=lambda V: liso(.004, .020, campo_cabelo(V)), orelha=.22 if leve else .32)
    ce = cab.centros()
    gola.decote(ce)
    fora = np.hypot(ce[:, 0], ce[:, 1] - gola.cy) > np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi) - .002
    cab = cab.filtra((ce[:, 2] > gola.labio_z(ce) - gola.fundo - .012) & (abs(ce[:, 0]) < .110) & ~(fora & (ce[:, 2] < gola.labio_z(ce) + .010)))
    if leve:
        for ct in M.contornos(cab):
            q = cab.V[ct]
            if len(ct) > 5 and abs(q[:, 2].mean() - Z_BOCA) < .010 and np.ptp(q[:, 0]) > .02:
                cab.V[ct, 2] = Z_BOCA + (q[:, 2] - Z_BOCA) * .30
        M.tampar(cab, .15, .06, base, lambda q: abs(q[:, 2].mean() - Z_BOCA) > .010 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base
    f = RO.pintar(base, sol, vale, testa, z_olho=Z_OLHO, z_boca=Z_BOCA, z_queixo=Z_QUEIXO, x_olho=.0290, barba=lin(p["barba"]), forca_barba=.30, chapeu=1.512, velho=.16, semente=5, x_boca=.0235)
    ra = lin(c.paleta["cabelo"]["raiz"])

    def tinta(P, cor):
        cor = f(P, cor)
        x, y, z = P.T
        # sombra dura do maxilar e do pomo: homem feito, não menino
        pomo = np.exp(-((z - 1.336) / .008) ** 2 - (x / .008) ** 2) * (y < -.07)
        cor = cor * (1 - .16 * np.exp(-((z - 1.352) / .012) ** 2) * (y < -.03) + .10 * pomo)[:, None]
        return M.mistura(cor, np.tile(ra * 1.3, (len(P), 1)), .75 * liso(-.006, .004, campo_cabelo(P)))
    cab.tinta = tinta
    out = {"cabeca": cab}
    o1, o2 = C.olhos(c, 16 if leve else 36, cores={"branco": "#AFA391", "iris": c.paleta["olhos"]["base"], "pupila": "#0E0A08"})
    out["olho_E"], out["olho_D"] = AC.olho_ao_canto(o1), AC.olho_ao_canto(o2)
    m, _ = C.mao_antebraco(c, "Left", 176 if leve else 780, X_PUNHO - .034)
    n = m.normais()
    nos = np.zeros(len(m.V))
    for d in ("Index", "Middle", "Ring", "Pinky"):
        for i in (1, 2, 3):
            nos += np.exp(-(np.linalg.norm(m.V - c.junta[f"LeftHand{d}{i}"], axis=1) / .009) ** 2)
    m.cor = np.tile(base * .5 + sol * .5, (len(m.V), 1)) * (1 - .20 * np.clip(nos, 0, 1) * (n[:, 2] > 0))[:, None]
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    # o pé enfaixado enche a boca do sapato
    fx = cores(c.paleta, "linho", "faixa")
    t = BO.anel_de_pele(c, "Left", .026, 128e-3, 52 if leve else 150, fx["base"] * .8)
    n_, k = t.normais(2), liso(.066, .048, t.V[:, 2])[:, None]
    t.V += n_ * (.0040 - .0080 * k)
    t.V[:, 1] -= .012 * k[:, 0] * liso(.010, .035, t.V[:, 1] - c.junta["LeftFoot"][1])
    t.sup[:] = M.sup_id("linho__faixa")
    t.nome = "faixa_pe"
    out["faixa_pe_E"], out["faixa_pe_D"] = t, t.espelhar(c.ossos)
    return out


def pelos(c, leve):
    """Cabeça inteira, cortada à faca: mechas de 60 a 90 com franja. O capuz cai na morte."""
    p = c.paleta["cabelo"]
    b, pt, ra = (lin(p[k]) for k in ("base", "ponta", "raiz"))
    alt = lambda V: .0072 + .0032 * liso(1.500, 1.550, V[:, 2]) + .0030 * liso(1.46, 1.42, V[:, 2]) * liso(-.02, .01, V[:, 1])  # noqa: E731
    cal, alta = K.calota(c, campo_cabelo, alt, "cabelo", b, 104 if leve else 430, telha=(.017, .062, .5, .0034, 4), voltas=2, alisar=3, sombra=.45)
    ru = M.Ruido(5, .012, 2)

    def tinta(P, cor):
        x, y, z = P.T
        a = np.arctan2(x, y - .015)
        f = np.sin(a * 58 + 2.4 * ru(P) + 40 * (z - 1.44) * np.sign(x))
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(ra, (len(P), 1)), .55 * (.5 - .5 * f))
        return M.mistura(cor, np.tile(pt, (len(P), 1)), .55 * (np.sin(a * 21 + ru(P * 2)) > .70)), .0007 * f
    cal.tinta = tinta
    chao = alta.bvh()
    r = np.random.default_rng(5)
    Q, D, L, W_ = [], [], [], []
    for x, z, l_, lado in ((-.052, 1.530, .046, -.5), (-.036, 1.543, .050, -.25), (-.018, 1.549, .044, .15), (.000, 1.551, .052, -.2), (.018, 1.549, .046, .30), (.036, 1.542, .052, .45), (.053, 1.528, .046, .5)):
        q, _, _ = M.perto(chao, np.array([x, -.115, z]))     # franja
        Q.append(q), D.append(np.array([lado, -.55, -.75])), L.append(l_ * r.uniform(.9, 1.1)), W_.append(.019)
    for s in (1, -1):
        for y, z, l_ in ((-.088, 1.512, .046), (-.074, 1.478, .036), (-.012, 1.470, .040), (.006, 1.440, .042), (.022, 1.412, .040)):
            q, _, _ = M.perto(chao, np.array([s * .09, y, z]))
            Q.append(q), D.append(np.array([s * .05, -.15 if y < -.05 else .10, -1.])), L.append(l_ * r.uniform(.85, 1.15)), W_.append(.017)
    for x in (-.026, 0, .026):
        q, _, _ = M.perto(chao, np.array([x, .06, 1.402]))
        Q.append(q), D.append(np.array([x * .8, .1, -1.])), L.append(.038), W_.append(.018)
    o = {"cabelo": cal}
    if leve:
        Q, D, L, W_ = ([x[i] for i in (0, 2, 4, 6)] for x in (Q, D, L, W_))
        W_ = [.030] * 4
    o["cabelo_mechas"] = K.plantar(chao, Q, D, L, W_, "cabelo", (ra, b, pt * .9), 2 if leve else 3, (-.003, .0036, .0020), .22, .24, semente=4, giro=.25)
    corte = lambda u: 1 - .0  # noqa: E731
    so = K.sobrancelhas(c.parte("cabeca"), .0110, .0500, lambda u: 1.4880 + .0040 * np.sin(np.pi * (.10 + .7 * u)) - .0040 * u, .0080, (.0, .0012), b * .8, 4 if leve else 9, y=-.24)
    base = lin(c.paleta["pele"]["testa"])

    def cicatriz(P, cor):                                    # a sobrancelha esquerda cortada por uma cicatriz velha
        k = np.exp(-((P[:, 0] - .0375 - .25 * (P[:, 2] - 1.490)) / .0014) ** 2)
        return M.mistura(cor, np.tile(base, (len(P), 1)), .9 * k)
    so.tinta = cicatriz
    del corte
    o["sobrancelha"] = so
    for x in o.values():
        x.W = c.w(len(x.V), Head=1)
    cal.W = C.pesos_da_pele(c, cal.V, 8)
    return o


# ==========================================================================
# Pesos
# ==========================================================================
def pesos_fralda(c, V):
    """Camisa do cinto à barra: sem osso próprio; a coxa do seu lado leva 85%, com o meio das pernas repartido."""
    x, y, z = V.T
    t = liso(.905, .760, z)
    e = liso(-.075, .075, x)
    fr = liso(CY + .05, CY - .05, y)
    cx = t * (.86 * fr + .62 * (1 - fr))
    return c.w(len(V), Hips=1 - cx, LeftUpLeg=cx * e, RightUpLeg=cx * (1 - e))


# ==========================================================================
# Roupa
# ==========================================================================
def _manga(c, lado, s, leve, li):
    """Comprida, com a boca dobrada uma vez: rugas no cotovelo e no antebraço."""
    dob = [(.402, .9, .013, .013, 2.6 + s), (.376, .8, .013, -.012, .5 + s), (.430, .8, .013, .012, 3.4 - s), (.500, .8, .013, .012, 1.2 * s), (.548, .9, .012, -.010, 3. + s), (.300, .7, .018, .014, 3.3)]
    xs = [.190, .214, .232, .258, .288, .320, .348, .366, .382, .398, .414, .430, .452, .478, .500, .520, .542, .562, .580, .594] if not leve else [.194, .214, .280, .345, .390, .430, .500, .560, .594]
    nm = 9 if leve else 14
    fg = lambda X: -.0010 + .0125 * liso(.200, .250, X) + .003 * np.exp(-((X - .40) / .03) ** 2)  # noqa: E731
    g = R.manga(c, lado, xs[0], xs[-1], nm, np.array(xs), fg, dob if not leve else dob[:4:3], "linho", li, s)
    j = c.junta[lado + "Arm"]
    x = abs(g.V[:, 0])
    g.V[:, 2] -= liso(-.010, -.045, g.V[:, 2] - j[2]) * (.012 * liso(.22, .30, x) * liso(.42, .36, x) + .008 * liso(.41, .47, x) * liso(.58, .52, x))
    return g, nm


def roupa(c, leve, gola):
    p = c.paleta
    li, te, co, fx, bu = cores(p, "linho"), cores(p, "terra"), cores(p, "couro"), cores(p, "linho", "faixa"), cores(p, "burel")
    co["vale"] = lin(p["couro"]["vinco"])
    o, alto = {}, {}
    # ---- camisa, corpo ----
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (ZC - .035), X_OM - abs(V[:, 0])), 1.36 - V[:, 2])  # noqa: E731

    def campo_c(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .140
        return np.minimum(dentro(V), np.where(perto, gola.decote(V, -.001), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    t = R.casca_pano(c, dentro, lambda V: .0085 + .0045 * liso(1.24, 1.12, V[:, 2]), "linho", li["base"], voltas=26, campo=campo_c, nome="camisa_corpo")
    an = AE.Anel([t.filtra(abs(t.centros()[:, 0]) < .195)], ZC - .03, 1.17, CY, nz=36, nt=72)
    an.esticar(ZC + .02, 1.12)
    th, rr = np.arctan2(t.V[:, 0], -(t.V[:, 1] - CY)), np.hypot(t.V[:, 0], t.V[:, 1] - CY)
    k = liso(1.135, 1.08, t.V[:, 2]) * liso(.205, .18, abs(t.V[:, 0]))
    solta = .012 * np.exp(-((t.V[:, 2] - ZC - .035) / .022) ** 2) * (.6 + .4 * np.sin(5 * th + 1))       # sobra por cima do cinto
    r2 = rr + np.maximum(an(th, t.V[:, 2]) - rr, 0) * k + solta * k - .006 * liso(ZC - .010, ZC - .024, t.V[:, 2])
    t.V[:, 0], t.V[:, 1] = np.sin(th) * r2, CY - np.cos(th) * r2

    def dobras(P, _c):
        """Franzido da gola, fios do ombro à axila, franzido do cinto, suor no peito."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - gola.cy))
        d, r = gola.base(a) - z, np.hypot(x, y - gola.cy)
        f = a * 15 / (2 * np.pi) + .10 * np.sin(3 * a)
        al = .040 + .050 * np.abs(np.sin(np.floor(f) * 12.99 + 1) * 43758.5 % 1)
        h = 1.2 * (R.onda(f) - .66) * liso(al, .012, np.maximum(d, r - .070)) * (abs(x) < .14)
        for s, x0, z0, dx, dz, w, q in ((1, .150, 1.225, -.62, -.78, .010, 1.), (-1, .150, 1.222, -.70, -.71, .010, .9), (1, .120, 1.235, -.38, -.92, .011, .6)):
            u, v = (s * x - x0) * dx + (z - z0) * dz, -(s * x - x0) * dz + (z - z0) * dx
            v = v + .7 * u * u
            h += q * (np.exp(-(v / w) ** 2) - .85 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.03, .03, u) * liso(.22, .08, u)
        a2 = np.arctan2(x, -(y - CY))
        f = a2 * 17 / (2 * np.pi) + .3 * np.sin(2 * a2 + 1)
        h += 1.1 * (R.onda(f) - .70) * liso(ZC + .11, ZC + .02, z)
        cor = R._cor_prega(np.clip(h, -1, 1), li)
        cor = cor * (1 - .10 * np.exp(-((z - 1.17) / .05) ** 2 - (x / .05) ** 2) * (y < CY))[:, None]
        so = np.exp(-((gola.decote(P, -.001) - .009) / .0016) ** 2) * (r < .13)
        return cor * (1 - .24 * so)[:, None], .0040 * np.clip(h, -1, 1) - .0010 * so
    h = dobras(t.V, None)[1]
    t.V += t.normais(2) * (np.clip(h, -.004, .004) * 1.1 * liso(1.24, 1.14, t.V[:, 2]))[:, None]
    tl = M.reduzir(t, 260 if leve else 860, .28 + .35 * liso(.14, .20, abs(t.V[:, 0])), uv=False)
    mangas = {}
    for lado, s in (("Left", 1), ("Right", 2)):
        mg, nm = _manga(c, lado, s, leve, li)
        AC.costura(tl, mg, nm, c.junta[lado + "Arm"])
        mangas[lado] = mg
        k = "ED"[s - 1]
        o["manga_" + k] = mg
        # a boca dobrada uma vez: anel de 34, um pouco mais grosso
        xs = [.586, .591, .604, .618, X_PUNHO] if not leve else [.588, .594, X_PUNHO]
        n2 = 9 if leve else 14
        esp = .0045 if leve else .0036
        pu = R.manga(c, lado, xs[0], xs[-1], n2, np.array(xs), lambda X, e=esp: .0125 + e * liso(.587, .592, X) - .0040 * liso(.592, .626, X), [], "linho", li, 3 + s)
        pu.V[: n2] = mg.V[-nm:] if n2 == nm else pu.V[: n2]
        o["punho_" + k], bo = pu, BO.labio(pu, n2, -1, .0024, .026, "linho", li["vale"] * .8, .002)
        o["punho_boca_" + k] = bo.filtra(np.arange(len(bo.F)) >= 2 * n2) if leve else bo
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > -.03).astype(int))
    t.tinta = tl.tinta = dobras
    o["camisa_corpo"], alto["camisa"] = tl, t
    o["camisa_gola"] = gola.malha("linho", li["base"], leve=leve)
    # ---- camisa, do cinto à barra ----
    rq = AE.Anel(c.parte("tronco_pernas"), .60, ZC, CY, nz=30, nt=72)
    topo = lambda a: an(a, np.full(np.shape(a), ZC - .014)) - .003  # noqa: E731
    sa = R.Saia(ZC - .014, lambda a: Z_BARRA + .004 * np.sin(3 * np.asarray(a) + 1), topo, (.206, .148, CY), 8 if leve else 10, .020, semente=4, irregular=.35, centro=(0, CY), nasce=.45, perna=lambda a, z: rq(a, z), folga_perna=.010, expoente=.8)
    fo, de = R.malha_saia(sa, 2 if leve else 3, 3 if leve else 5, "linho", "linho", dict(li, avesso=li["vale"] * .8), dentro=.045, esp=.004 if leve else .003, nome="camisa_fralda")
    for m in (fo, de):
        m.W = pesos_fralda(c, m.V)
    o["camisa_fralda"], o["fralda_avesso"] = fo, de
    # ---- cinto ----
    tudo = AE.Anel([t.filtra(abs(t.centros()[:, 0]) < .20), fo], ZC - .022, ZC + .022, CY, nz=7, nt=96)
    rz = lambda a, z: tudo(a, np.clip(z, ZC - .020, ZC + .020)) - .004  # noqa: E731
    ci = R.cinto(rz, ZC, .026, .0032, "couro", co["base"], 12 if leve else 26, (0, CY), ondula=.002, leve=leve)
    ci.W = AE.pesos_de(t, ci.V, 8)
    o["cinto"] = ci
    # ---- calça ----
    kz = c.junta["LeftLeg"][2]
    zs = [.90, .82, .74, .66, .60, kz + .075, kz + .045, kz + .022, kz, kz - .022, kz - .048, .405, .380, Z_CALCA] if not leve else [.88, .74, .60, kz + .035, kz - .030, .405, Z_CALCA]
    fgc = lambda Z: .0065 + .0060 * np.exp(-((Z - kz + .02) / .05) ** 2) - .0030 * liso(.41, .37, Z)  # noqa: E731
    for lado, s in (("Left", 1), ("Right", 2)):
        dob = [(kz + .040, .0075, .016, .016, np.pi), (kz + .006, .0100, .017, -.012, np.pi + .3 * (s - 1.5)), (kz - .032, .0095, .016, .014, np.pi - .2), (kz - .055, .0090, .014, -.010, .4 * s), (.700, .007, .018, .020, .4)]
        m = R.calca(c, lado, .90, Z_CALCA, 9 if leve else 14, zs, fgc, "terra", te, dob if not leve else dob[1:2], s, joelho=.0060, some=(.74, .86, .004))
        o["calca_" + "ED"[s - 1]] = m
    for lado, k in (("Left", "E"), ("Right", "D")):
        o["faixa_" + k] = _faixa(c, lado, fx, leve)
    o.update(_sapatos(c, co, p, leve))
    # ---- capa e capuz ----
    pe = {k: M.Malha(m.V, m.F, sup="?") for k, m in o.items()}
    sem = M.juntar([M.Malha(t.V, t.F, sup="?").filtra(abs(t.centros()[:, 0]) < .185), pe["camisa_fralda"], pe["cinto"], pe["calca_E"], pe["calca_D"]]).bvh()
    cima = M.juntar([M.Malha(t.V, t.F, sup="?"), pe["manga_E"], pe["manga_D"], pe["camisa_gola"]]).bvh()
    gola.decote(np.zeros((1, 3)))
    zn = lambda g: float(gola.base(np.radians(g)) + .012)  # noqa: E731

    def pescoco(g):
        a = np.radians(g)
        r = np.interp(a % (2 * np.pi), gola.th, gola._r0, period=2 * np.pi) + .010
        x, y = np.sin(a) * r, gola.cy - np.cos(a) * r
        return np.hypot(x, y - CY), zn(g)
    capa = CA.Capa(sem, cima, pescoco, leve)
    pesos = lambda V: CA.pesos(c, V)  # noqa: E731
    fr, pa, av = capa.malhas(bu, pesos)
    o["capa"], o["capa_beira"], o["capa_avesso"] = fr, pa, av
    alto["capa"], alto["capa_obj"] = fr, capa
    desb, ru, r2 = lin(p["burel"]["desbotado"]), M.Ruido(7, .045, 3), M.Ruido(8, .02, 2)

    def tinta(P, cor):
        """Ombro desbotado, poeira nos 80 da barra, fio que cai na vertical, a marca da bainha descosida."""
        x, y, z = P.T
        n = ru(P * [1, 1, .28])
        cor = cor * (1 + .10 * n)[:, None]
        cor = M.mistura(cor, np.tile(desb, (len(x), 1)), .50 * liso(1.20, 1.28, z) + .18 * liso(.2, .9, r2(P)))
        zb = CA.barra(np.degrees(np.arctan2(x, -(y - CY))))
        d = z - zb
        cor = M.mistura(cor, np.tile(lin("#9A8A70"), (len(x), 1)), .30 * liso(.10, .02, d + .012 * n))
        g = np.degrees(np.arctan2(x, -(y - CY))) % 360
        solta = liso(196, 201, g) * liso(236, 228, g)
        pe_ = np.exp(-((d - .0160) / .0016) ** 2) * (1 - solta) + .9 * np.exp(-((d - .034) / .0022) ** 2) * solta
        return cor * (1 - .26 * pe_)[:, None], .0022 * n - .0014 * pe_
    fr.tinta = tinta
    # remendo nas costas, à esquerda, embaixo
    fb = fr.bvh()
    d = np.array([np.sin(np.radians(152)), -np.cos(np.radians(152)), 0])
    q = fb.ray_cast(Vector(np.array([0, CY, .500]) + d * .6), Vector(-d), .6)
    br = {k: lin(p["burel"][v]) for k, v in (("base", "remendo"), ("vale", "remendo_vale"), ("crista", "remendo_crista"))}
    rm, pt = R.remendo(fr, np.array(q[0]), (-d[1], d[0], 0), (0, 0, 1), .140, .110, "burel__remendo", br["base"], li["base"], (3, 2) if leve else (6, 5), pontos=0 if leve else 5, relevo=.0060 if leve else .0030)
    rm.W = pesos(rm.V)
    o["remendo"] = rm
    if pt is not None:
        pt.W = pesos(pt.V)
        o["remendo_ponto"] = pt
    return o, alto


def cobre_cabeca(c, leve, o, alto, cabelo):
    """Capuz, por cima do cabelo e da capa."""
    bu = cores(c.paleta, "burel")
    a = c.alta
    cab = M.juntar([M.Malha(x.V, x.F, sup="?") for x in (a.filtra((c.peso("Head", "Neck")[np.maximum(a.F, 0)] > .5).all(1)), cabelo, o["camisa_gola"])]).bvh()
    cz = CA.Capuz(cab, alto["capa"], leve)
    w, pa, av = cz.malhas(c, bu, lambda V: CA.pesos(c, V))
    desb, ru = lin(c.paleta["burel"]["desbotado"]), M.Ruido(9, .035, 3)

    def tinta(P, cor):
        x, y, z = P.T
        n = ru(P * [1, 1, .5])
        so = np.exp(-(x / .0018) ** 2) * liso(-.02, .02, y)
        cor = M.mistura(cor * (1 + .10 * n)[:, None], np.tile(desb, (len(x), 1)), .45 * liso(1.54, 1.60, z))
        return cor * (1 - .30 * so)[:, None], .0022 * n - .0012 * so
    w.tinta = tinta
    alto["capuz_obj"] = cz
    # botão de couro trançado no pescoço
    co = cores(c.paleta, "couro")
    b = M.juntar([M.Malha(m.V, m.F, sup="?") for m in (o["capa"], w)]).bvh()
    h = b.ray_cast(Vector((.004, -.4, 1.283)), Vector((0, 1, 0)), .5)
    p0 = np.array(h[0]) if h[0] is not None else np.array([.004, -.110, 1.283])
    n0 = unit(np.array([.05, -1., .35]))
    bt = R.no(p0 + n0 * .0035, n0, .0105, "couro", co["base"] * 1.1)
    bt.W = CA.pesos(c, bt.V)
    al = M.varrer(np.array([p0 + [-.022, .004, .002], p0 + [-.006, -.0045, .0], p0 + [.010, -.0045, 0], p0 + [.026, .004, -.002]]), [(-.0030, -.001), (-.0025, .0022), (.0025, .0022), (.0030, -.001)], np.tile(n0, (4, 1)), "couro", co["base"] * .8, tampas=False)
    al.W = CA.pesos(c, al.V)
    return {"capuz": w, "capuz_beira": pa, "capuz_avesso": av, "botao": M.juntar([bt, al] if not leve else [bt], "botao")}


def _perna_raio(c, lado, z, nt):
    q, k, t = c.junta[lado + "UpLeg"], c.junta[lado + "Leg"], c.junta[lado + "Foot"]
    e = np.array([np.interp(z, [t[2], k[2], q[2]], [t[i], k[i], q[i]]) for i in (0, 1)] + [z])
    b = c.parte("perna_E" if lado == "Left" else "perna_D")
    th = np.linspace(0, 2 * np.pi, nt, endpoint=False)
    zz = max(z, .105)
    r = np.array([M.mais_longe(b, (e[0], e[1], zz), (np.sin(a), -np.cos(a), 0), .16) for a in th])
    return e, th, C.raio_convexo(th, r)


def _faixa(c, lado, fx, leve):
    """Tira de 45 em espiral, do tornozelo até abaixo do joelho; cada volta cobre a de baixo. Na direita uma volta cedeu."""
    n, nt = (5, 8) if leve else (7, 13)
    z0, z1 = Z_FAIXA
    passo = (z1 - z0) / (n + .6)
    zt = np.linspace(z0 - .01, z1 + .02, 24)
    T = [_perna_raio(c, lado, z, 32) for z in zt]
    from scipy.interpolate import RegularGridInterpolator
    R_ = np.array([x[2] for x in T])
    f = RegularGridInterpolator((zt, np.linspace(0, 2 * np.pi, 33)), np.c_[R_, R_[:, :1]], bounds_error=False, fill_value=None)
    E = np.array([x[0] for x in T])
    s = 1 if lado == "Left" else -1
    ph = np.linspace(0, 2 * np.pi * n, nt * n + 1) + .6
    k = (ph - ph[0]) / (2 * np.pi)
    k = np.maximum(k - .8, 0) * n / (n - .8)                 # volta em que está; a primeira dá a volta deitada
    frouxa = np.exp(-((k - 4.5) / .55) ** 2) * (s < 0) * (0 if leve else 1)
    zb = z0 + passo * k + .004 * np.sin(ph * .7 + s) - .013 * frouxa
    zb = np.maximum(zb, z0 + .002 * np.sin(ph))
    # na beira de baixo sobra a grossura; a de cima entra por baixo da próxima
    perfil = [(-.0010, .0010, .55), (.0, .0054, 1.12), (.55 * passo, .0056, 1.), (passo + .010, .0012, .86)] if not leve else [(-.001, .0005, .6), (.0, .0060, 1.05), (passo + .008, .0008, .9)]
    P_, cc = [], []
    for dz, h, tom in perfil:
        z = zb + dz
        a = s * ph
        r = f(np.stack([np.clip(z, zt[0], zt[-1]), a % (2 * np.pi)], -1)) + h + .0045 * frouxa * (dz < passo * .8) + .0008 * np.sin(5 * ph + dz * 90)
        x, y = np.interp(z, E[:, 2], E[:, 0]), np.interp(z, E[:, 2], E[:, 1])
        P_.append(np.c_[x + np.sin(a) * r, y - np.cos(a) * r, z])
        cc.append(np.full((len(ph), 1), tom) * (fx["base"] if tom < 1.1 else fx["crista"]))
    g = M.grade(np.array(P_), "linho__faixa", np.clip(np.array(cc), 0, 1), nome="faixa")
    eixo = np.c_[np.interp(g.centros()[:, 2], E[:, 2], E[:, 0]), np.interp(g.centros()[:, 2], E[:, 2], E[:, 1])]
    n_ = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
    m = len(ph) - 1
    if (n_[m:, :2] * (g.centros()[m:, :2] - eixo[m:])).sum() < 0:
        g.inverter()
    g.angulo = 50.
    g.W = C.pesos_da_pele(c, g.V, 24, c.alta.V[:, 0] * s > 0)
    ru = M.Ruido(3, .02, 2)

    def tinta(P, cor):                                       # sombra sob a beira de cada volta; barro embaixo
        t = liso(.17, .08, P[:, 2] + .02 * ru(P))
        return M.mistura(cor, np.tile(lin("#6E5C45"), (len(P), 1)), .40 * t), .0004 * ru(P * 3)
    g.tinta = tinta
    return g


def _sapatos(c, co, p, leve):
    o = {}
    to = c.junta["LeftFoot"]
    vi = [((to[0], -.080, .055), (0, .62, .78), .008, .0030, .050), ((to[0], -.135, .040), (0, .95, .3), .007, .0018, .05)]
    b, balta = R.calcado(c, "Left", .072, .005, .005, "couro", co["base"], 72 if leve else 300, 24 if leve else 76, vincos=vi, boca=lambda V: np.interp(V[:, 1], [to[1] - .080, to[1] - .045, to[1], to[1] + .045], [.060, .067, .069, .072]), larg_sola=.0025, bico=.004)
    y0 = b.V[:, 1].min()
    b.cor = M.mistura(b.cor, np.tile(lin(p["couro"]["quina"]), (len(b.V), 1)), .65 * liso(y0 + .06, y0, b.V[:, 1]) * (b.V[:, 2] > .008))
    o["sapato_E"], o["sapato_D"] = b, b.espelhar(c.ossos)
    if not leve:                                             # tira por cima da faixa
        bb = balta.bvh()
        lp, ln = [], []
        for g in np.radians(np.linspace(-95, 95, 9)):
            e, d = np.array([to[0], to[1] - .054, .028]), np.array([np.sin(g), 0, np.cos(g)])
            r = M.mais_longe(bb, e, d, .12)
            lp.append(e + d * ((r if np.isfinite(r) else .033) + .0008))
            ln.append(d)
        T_ = M.juntar([M.varrer(np.array(lp), [(-.0045, -.001), (-.0038, .0022), (.0038, .0022), (.0045, -.001)], np.array(ln), "couro", co["vale"] * 1.5, tampas=False), R.no(lp[6] + ln[6] * .004, ln[6], .0060, "couro", co["base"])], "tira")
        T_.W = C.pesos_da_pele(c, T_.V, 16)
        o["tira_E"], o["tira_D"] = T_, T_.espelhar(c.ossos)
    return o


# ==========================================================================
# Correia da bolsa
# ==========================================================================
def correia(c, o, leve):
    """Tira de 38 do ombro direito à anca esquerda, por cima da capa: segura a aba jogada para trás. Anda com a capa; nas pontas, com a bolsa."""
    co = cores(c.paleta, "couro")
    chao = M.juntar([M.Malha(m.V, m.F, sup="?") for m in (o["capa"], o["capuz"], o["camisa_corpo"], o["cinto"], o["camisa_fralda"])]).bvh()
    bx, by, bz = BOLSA
    za = bz + PR.ALCAS[1][2] / 1000
    a = PR.ALCAS[1][0] / 1000
    fr = [(bx, by - a, za - .010), (bx - .004, by - a, za + .012), (bx - .040, by - a - .002, .968), (.120, -.160, 1.010), (.050, -.160, 1.065), (-.030, -.150, 1.130), (-.098, -.115, 1.205), (-.138, -.060, 1.275)]
    tr = [(-.146, -.010, 1.300), (-.140, .050, 1.275), (-.105, .115, 1.200), (-.045, .150, 1.120), (.030, .165, 1.050), (.110, .150, .995), (bx - .045, by + a + .020, .962), (bx - .004, by + a, za + .012), (bx, by + a, za - .010)]
    G = np.array(fr + tr)
    n = 12 if leve else 28
    Q, N = AE.assentar(G, chao, .0045 if leve else .0030, n, voltas=7, puxa=.22)
    # nas presilhas a tira obedece à bolsa: reta, de frente para fora
    for i0, alvo in ((slice(0, 2), fr[:2]), (slice(-2, None), tr[-2:])):
        Q[i0] = np.array(alvo)
        N[i0] = [1., 0, 0]
    for _ in range(2):
        N[2:-2] = unit(N[2:-2] + .5 * (N[1:-3] + N[3:-1]))
    m = AE.correia(Q, N, .038, .0034, "couro", co["base"], leve, tampas=False, nome="correia", sobre=chao, folga=.0045 if leve else .0032)
    m.W = AE.pesos_de(M.juntar([M.Malha(x.V, x.F, sup="?", W=x.W) for x in (o["capa"], o["capuz"], o["camisa_corpo"])]), m.V, 10)
    k = np.maximum(liso(.985, .945, m.V[:, 2]) * (m.V[:, 0] > .15), 0)[:, None]
    m.W = m.W * (1 - k) + c.w(len(m.V), sec_bolsa=1) * k
    quina = lin(c.paleta["couro"]["quina"])
    s = Q
    from scipy.spatial import cKDTree
    kd = cKDTree(M.reamostrar(s, n=200, fechada=False))

    def tinta(P, cor):                                       # beira gasta e pesponto
        d = kd.query(P)[0]
        return M.mistura(cor, np.tile(quina, (len(P), 1)), .55 * liso(.0165, .0190, d)), -.0008 * np.exp(-((d - .0140) / .0010) ** 2)
    m.tinta = tinta
    return m


def no_cinto(o, graus, fora=.0):
    """(ponto na face de fora do cinto em mm, graus para fora) para os props presos no cinto."""
    b = M.juntar([M.Malha(o["cinto"].V, o["cinto"].F, sup="?")]).bvh()
    a = np.radians(graus)
    d = np.array([np.sin(a), -np.cos(a), 0])
    r = np.nanmax([M.mais_longe(b, (0, CY, ZC + dz), d, .4) for dz in (-.006, 0, .006)])
    n = np.array(b.ray_cast(Vector(np.array([0, CY, ZC]) + d * .4), Vector(-d), .4)[1])
    return tuple((np.array([0, CY, ZC]) + d * (r + fora)) * 1000), float(np.degrees(np.arctan2(n[0], -n[1])))
