"""As peças do Martim, de dentro para fora: chama os módulos comuns com as medidas dele. O corpo é fino; a roupa é de
um homem mais gordo e pende dele."""
import numpy as np

import props as PR
from comum import avental as AE, bocas as BO, cabeca_pano as CP, corpo as C, malha as M, mechas as K, rosto as RO, roupa as R
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
ZC, CY = 1.085, -.034                        # cinto, eixo do tronco
Z_BARRA, Z_FENDA = .770, .890                # barra e começo da fenda da túnica
Z_EM = 1.372                                 # onde o tronco em grade emenda na casca dos ombros
X_OM = .197                                  # costura do ombro, 50 abaixo da junta
X_MANGA, X_PUNHO = .597, .624                # boca da manga (95 antes do punho) e da camisa
Z_CALCA = .190
RAIO_CABO = .0165
N_PREGAS = 12
CHAPEU = (0., -.054, 1.777)                  # centro da copa no plano da aba
Z_CHAPEU = CHAPEU[2]
ALVOS, MACROS = {}, {}

NOMES = ["sec_arma", "sec_chapeu", "sec_fita", "sec_tunica_FE", "sec_tunica_FD", "sec_tunica_TE", "sec_tunica_TD"]
VOLTA = {"sec_arma": {"RightHand": 1}, "sec_chapeu": {"Head": 1}, "sec_fita": {"LeftForeArm": 1},
         **{f"sec_tunica_{a}{k}": {l_ + "UpLeg": .6 if a == "F" else .35, "Hips": .4 if a == "F" else .65} for a in "FT" for k, l_ in (("E", "Left"), ("D", "Right"))}}


def pulso(c):
    """Centro do pulso esquerdo onde a fita dá as voltas."""
    j = c.junta["LeftHand"]
    return np.array([X_PUNHO - .0135, j[1], j[2]])


def ossos(c):
    pd = palma(c, "Right", RAIO_CABO)
    p = pulso(c)
    L = [("sec_arma", "RightHand", pd, pd + [-.10, 0, 0], (0, -1, 0)), ("sec_chapeu", "Head", CHAPEU, (0, CHAPEU[1], Z_CHAPEU + .10), (0, -1, 0)),
         ("sec_fita", "LeftForeArm", p + [0, 0, -.034], p + [0, 0, -.115], (0, -1, 0))]
    for a, y, y1 in (("F", -.120, -.150), ("T", .085, .110)):
        for k, s in (("E", 1), ("D", -1)):
            L.append((f"sec_tunica_{a}{k}", "Hips", (s * .085, y, .960), (s * .100, y1, Z_BARRA), None))
    return L


def cores(p, k, pre=""):
    d = p[k]
    g = lambda n, r: lin(d[pre + "_" + n if pre and n != "base" else (pre or n)]) if (pre + "_" + n if pre and n != "base" else (pre or n)) in d else r  # noqa: E731
    b = g("base", None)
    return dict(base=b, vale=g("vale", b * .5), crista=g("crista", b * 1.2), avesso=lin(d["avesso"]) if "avesso" in d else g("vale", b * .5) * .8)


def pesos_tronco(c, V):
    """Pano do peito ao cinto: a pele do tronco, bem espalhada. O papo pesa com o cinto em que se apoia."""
    P = V.copy()
    P[:, 2] = np.maximum(P[:, 2], ZC)
    return C.so_tronco(c, C.pesos_da_pele(c, P, 60, c.peso("Spine", "Spine1", "Spine2", "Hips") > .6), .0)


def pesos_tunica(c, V, aba=0):
    """Do cinto à barra: até z 1000 quadril; daí, o painel do quadrante, com mistura de 80. Na frente a coxa leva ~3/4.
    `aba` (+1 esquerda, -1 direita): abaixo da fenda a frente só tem o lado dela."""
    x, y, z = V.T
    h = liso(ZC - .005, 1.030, z)[:, None]
    W = pesos_tronco(c, V * [1, 1, 0] + [0, 0, ZC]) * (1 - h)
    t = liso(1.000, .860, z)
    e = liso(-.040, .040, x)
    f = liso(CY + .040, CY - .040, y)
    if aba:
        k = liso(Z_FENDA - .002, Z_FENDA - .085, z) * f
        e = e * (1 - k) + (aba > 0) * k
    cx = t * (.74 * f * (.45 + .55 * liso(.015, .090, abs(x))) + .50 * (1 - f))      # junto da fenda manda o painel: é ele que fecha a aba
    cx = np.maximum(cx, .80 * t * liso(.115, .160, abs(x)))                         # do lado o pano deita na coxa que abre
    q = np.maximum(t - cx, 0)
    return W + h * c.w(len(V), Hips=1 - t, LeftUpLeg=cx * e, RightUpLeg=cx * (1 - e), sec_tunica_FE=q * f * e, sec_tunica_FD=q * f * (1 - e), sec_tunica_TE=q * (1 - f) * e, sec_tunica_TD=q * (1 - f) * (1 - e))


# ==========================================================================
def gola_de(c):
    return CP.Gola(c, 1.518, 1.556, .018, .0085, .0016, -.022, fundo=.042, colunas=24, lado=.010)


def campo_cabelo(V):
    """Linha do cabelo: testa, têmpora, costeleta curta, volta da orelha, nuca."""
    x, y, z = V.T
    ax = abs(x)
    zl = np.interp(y, [-.150, -.138, -.118, -.100, -.084, -.070, -.052, -.030, -.012, .004, .020, .05], [1.795, 1.793, 1.786, 1.772, 1.750, 1.712, 1.712, 1.748, 1.700, 1.655, 1.628, 1.622])
    f = z - zl
    o = np.sqrt(((y + .040) / .020) ** 2 + ((z - 1.715) / .036) ** 2) - 1
    f = np.where(ax > .062, np.minimum(f, o * .022), f)
    return f + .004 * np.sin(ax * 170 + 1) * (y < -.11)


def pele(c, leve, gola):
    p = c.paleta["pele"]
    base, quei, claro, vale = (lin(p[k]) for k in ("base", "queimado", "sob_o_chapeu", "vale"))
    cab, _ = C.cabeca(c, 690 if leve else 2500, 1.465, ajuste=gola.recuar, esconder=lambda V: liso(.004, .020, campo_cabelo(V)), orelha=.25 if leve else .35)
    ce = cab.centros()
    gola.decote(ce)
    fora = np.hypot(ce[:, 0], ce[:, 1] - gola.cy) > np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi) - .002
    cab = cab.filtra((ce[:, 2] > gola.labio_z(ce) - gola.fundo - .012) & (abs(ce[:, 0]) < .115) & ~(fora & (ce[:, 2] < gola.labio_z(ce) + .010)))      # o trapézio sob a túnica não existe
    if leve:
        for ct in M.contornos(cab):
            q = cab.V[ct]
            if len(ct) > 5 and abs(q[:, 2].mean() - 1.664) < .010 and np.ptp(q[:, 0]) > .02:
                cab.V[ct, 2] = 1.664 + (q[:, 2] - 1.664) * .30
        M.tampar(cab, .15, .06, base, lambda q: abs(q[:, 2].mean() - 1.664) > .010 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base
    f = RO.pintar(base, quei, vale, claro, barba=lin(p["barba"]), chapeu=1.772, velho=.50, lado_fundo=-1)
    ra = lin(c.paleta["cabelo"]["raiz"])

    def tinta(P, cor):
        cor = f(P, cor)
        return M.mistura(cor, np.tile(ra * 1.3, (len(P), 1)), .75 * liso(-.006, .004, campo_cabelo(P)))
    cab.tinta = tinta
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#A69B8C", "iris": "#6B665C", "pupila": "#0E0C0A"})
    m, _ = C.mao_antebraco(c, "Left", 170 if leve else 760, X_PUNHO - .030)
    n = m.normais()
    nos = np.zeros(len(m.V))
    for d in ("Index", "Middle", "Ring", "Pinky"):
        for i in (1, 2, 3):
            nos += np.exp(-(np.linalg.norm(m.V - c.junta[f"LeftHand{d}{i}"], axis=1) / .009) ** 2)
    m.cor = np.tile(base * .45 + quei * .55, (len(m.V), 1)) * (1 - .20 * np.clip(nos, 0, 1) * (n[:, 2] > 0))[:, None]
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    t = BO.anel_de_pele(c, "Left", .030, .222, 66 if leve else 230, base * .8 + vale * .2)
    n_, k = t.normais(2), liso(.092, .070, t.V[:, 2])[:, None]
    t.V -= n_ * .0030 * liso(.180, .200, t.V[:, 2])[:, None]   # sob a barra da calça
    t.V -= n_ * .0045 * k                                    # o peito do pé enche a boca do sapato, um pouco menor que ele
    t.V[:, 1] -= .012 * k[:, 0] * liso(.010, .035, t.V[:, 1] - c.junta["LeftFoot"][1])
    out["tornozelo_E"], out["tornozelo_D"] = t, t.espelhar(c.ossos)
    return out


def pelos(c, leve):
    """Cabeça inteira de cabelo liso, curto, com a marca do chapéu: o chapéu cai na morte."""
    p = c.paleta["cabelo"]
    b, pt, ra = (lin(p[k]) for k in ("base", "ponta", "raiz"))
    marca = lambda V: np.exp(-((V[:, 2] - (Z_CHAPEU + .012 + .105 * (V[:, 1] + .055))) / .007) ** 2)  # noqa: E731
    alt = lambda V: .0068 - .0030 * marca(V) + .0050 * liso(1.755, 1.715, V[:, 2]) * liso(-.02, .01, V[:, 1])  # noqa: E731
    cal, alta = K.calota(c, campo_cabelo, alt, "cabelo", b, 104 if leve else 520, telha=(.012, .070, .5, .0024, 4), voltas=2, alisar=3, sombra=.42)
    ru = M.Ruido(5, .012, 2)

    def tinta(P, cor):
        x, y, z = P.T
        a = np.arctan2(x, y - .010)                          # do redemoinho para fora
        f = np.sin(a * 62 + 2.0 * ru(P) + 40 * (z - 1.7) * np.sign(x))
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(ra, (len(P), 1)), .55 * (.5 - .5 * f))
        cor = M.mistura(cor, np.tile(pt, (len(P), 1)), .55 * (np.sin(a * 23 + ru(P * 2)) > .72))
        return cor * (1 - .32 * marca(P))[:, None], .0006 * f
    cal.tinta = tinta
    chao = alta.bvh()
    r = np.random.default_rng(3)
    Q, D, L = [], [], []
    for s in (1, -1):                                        # têmpora e nuca: a borda se desfaz em mechas
        for y, z, l_ in ((-.104, 1.788, .040), (-.088, 1.768, .040), (-.012, 1.716, .040), (.004, 1.690, .040), (.020, 1.666, .038)):
            q, _, _ = M.perto(chao, np.array([s * .09, y, z]))
            Q.append(q), D.append(np.array([s * .05, .25 if y < -.05 else .05, -1.])), L.append(l_ * r.uniform(.85, 1.15))
    for x in (-.026, 0, .026):
        q, _, _ = M.perto(chao, np.array([x, .06, 1.655]))
        Q.append(q), D.append(np.array([x * .8, 0, -1.])), L.append(.038)
    o = {"cabelo": cal}
    if not leve:
        m = K.plantar(chao, Q, D, L, .017, "cabelo", (ra, b, pt * .9), 3, (-.003, .0028, .0008), .15, .22, semente=4, giro=.2)
        o["cabelo_mechas"] = m
    so = K.sobrancelhas(c.parte("cabeca"), .0110, .0510, lambda u: 1.7455 + .0030 * np.sin(np.pi * (.10 + .7 * u)) - .0050 * u, .0075, (0., .0008), b * .8, 4 if leve else 9, y=-.24)
    o["sobrancelha"] = so
    for x in o.values():
        x.W = c.w(len(x.V), Head=1)
    cal.W = C.pesos_da_pele(c, cal.V, 8)
    return o


# ==========================================================================
def _marcado(th, centro, meia, suave):
    d = np.abs((np.asarray(th) - centro + np.pi) % (2 * np.pi) - np.pi)
    return liso(meia + suave, meia - suave, d)


def roupa(c, leve, gola):
    p = c.paleta
    li, ba, bu, co = cores(p, "linho"), cores(p, "barro"), cores(p, "burel"), cores(p, "couro")
    co["vale"] = lin(p["couro"]["vinco"])
    papo_, desb = lin(p["barro"]["fundo_do_papo"]), lin(p["barro"]["desbotado"])
    o, alto = {}, {}
    # ---- a saia dá o compasso das pregas; o papo usa as mesmas ----
    rb = AE.Anel(c.parte("tronco_pernas"), .72, 1.40, CY, nz=48, nt=96)
    rcin = lambda a: rb(a, np.full(np.shape(a), ZC)) + .0085  # noqa: E731
    desc = lambda a: _marcado(a, -2.45, .36, .06)  # noqa: E731  (barra descosida: atrás, à direita, 170)
    zb = lambda a: Z_BARRA + .004 * np.sin(2 * np.asarray(a) + 1) + .002 * np.sin(5 * np.asarray(a)) - desc(a) * (.013 + .004 * np.sin(np.asarray(a) * 21))  # noqa: E731
    fr_tr = lambda a: np.cos(np.asarray(a)) ** 2  # noqa: E731
    sa = R.Saia(ZC, zb, rcin, (.206, .150, CY - .002), N_PREGAS, .024, semente=6, centro=(0, CY), nasce=.42, irregular=.50, perna=lambda a, z: rb(a, np.maximum(z, .725)), folga_perna=.013,
                calma=lambda a, t: (1 - .55 * liso(.60, 1, t)) * (.70 + .45 * fr_tr(a)), expoente=.75)
    # ---- tronco: casca dos ombros até Z_EM, grade daí ao papo ----
    J = c.junta["LeftArm"]
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (Z_EM - .05), X_OM + .03 - abs(V[:, 0])), 1.60 - V[:, 2])  # noqa: E731

    def campo(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .150
        d = np.minimum(np.minimum(V[:, 2] - Z_EM, X_OM - abs(V[:, 0])), 1.60 - V[:, 2])
        return np.minimum(d, np.where(perto, gola.decote(V, -.001), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    fg = lambda V: .0065 + .0155 * liso(1.500, 1.400, V[:, 2]) * liso(.20, .14, abs(V[:, 0]))  # noqa: E731  (osso no alto do ombro, sobra no peito)
    t = R.casca_pano(c, dentro, fg, "barro", ba["base"], voltas=22, campo=campo, nome="tunica_corpo")
    t.W = C.pesos_da_pele(c, t.V, 50)
    k = liso(Z_EM + .085, Z_EM + .004, t.V[:, 2])[:, None]    # a axila passa devagar do ombro para o tronco: sem quina na emenda
    t.W = t.W * (1 - k) + pesos_tronco(c, t.V) * k
    an = AE.Anel([t], Z_EM + .0005, Z_EM + .030, CY, nz=5, nt=96)
    rt = lambda a: an(a, np.full(np.shape(a), Z_EM + .002))  # noqa: E731

    def rugas(P):
        """Três fios do ombro caído à axila e ao peito, e a queda larga das espáduas."""
        x, y, z = P.T
        ax = abs(x)
        h = np.zeros(len(x))
        for s, x0, z0, dx, dz, w, f in ((1, .150, 1.455, -.62, -.78, .010, 1.), (-1, .152, 1.450, -.70, -.71, .011, .9), (1, .120, 1.470, -.40, -.92, .012, .6), (-1, .118, 1.470, -.35, -.93, .012, .7)):
            u, v = (s * x - x0) * dx + (z - z0) * dz, -(s * x - x0) * dz + (z - z0) * dx
            v = v + .7 * u * u
            lado = np.where(y < CY, 1., .75)
            h += f * lado * (np.exp(-(v / w) ** 2) - .85 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.03, .03, u) * liso(.26, .10, u)
        a = np.arctan2(x, -(y - CY))
        h += .35 * (R.onda(a * 6 / (2 * np.pi) + .2) - .62) * liso(1.45, 1.30, z) * (ax < .2)
        return h

    def tinta(P, _c):
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        h = rugas(P)
        fase, _ = sa._fase(a, 0 * a)
        pr = (R.onda(fase) - .62) * liso(1.24, 1.10, z)
        cor = R._cor_prega(np.clip(h + 1.5 * pr, -1, 1), ba)
        cor = M.mistura(cor, np.tile(desb, (len(x), 1)), .45 * liso(1.47, 1.52, z))
        so = np.exp(-((gola.decote(P, -.001) - .010) / .0017) ** 2) * (np.hypot(x, y - gola.cy) < .15)
        co_ = np.exp(-((abs(x) - X_OM + .001) / .0016) ** 2)
        return cor * (1 - .26 * so - .34 * co_)[:, None], .0045 * np.clip(h, -1, 1) - .0010 * so - .0012 * co_
    t.V += t.normais(2) * (np.clip(rugas(t.V), -.9, 1.1) * .0055 * liso(Z_EM, Z_EM + .03, t.V[:, 2]))[:, None]
    # grade: colunas nas pregas, linhas mais juntas no papo
    a0, _ = sa.colunas(3 if leve else 4)
    a0 = a0 if not leve else a0[::2] if len(a0) > 28 else a0
    nc = len(a0)
    fase, _ = sa._fase(a0, 0 * a0)
    on = R.onda(fase) - .60
    papo = .42 + .58 * liso(.10, .70, fr_tr(a0))             # cai mais na frente e atrás; dos lados o cinto aparece
    cai = .052 * liso(.42, .80, fr_tr(a0)) - .015 * liso(.62, .30, fr_tr(a0)) + .006 * on
    zp = ZC - cai
    rc = rcin(a0)
    linhas = [(0., 0.)] + [(q, 0.) for q in ((.20, .42, .62, .78, .90) if not leve else (.35, .68, .90))]
    P_, Hh = [], []
    r_t, saia_ = rt(a0), .037
    for q, _ in linhas:
        z = Z_EM + (zp + .016 - Z_EM) * q
        corpo_ = rb(a0, z) + .012
        cheio = saia_ * papo * liso(.15, .95, q)
        r = np.maximum(r_t - .30 * np.maximum(r_t - (rc + saia_ * papo), 0) * liso(.1, .9, q), rc + cheio * 1.0) if q else r_t
        r = np.maximum(r, corpo_) if q else r
        amp = .0150 * liso(.40, .95, q)
        P_.append((r + amp * on, z))
        Hh.append(np.clip(on * 2.2 * liso(.30, .9, q), -1, 1))
    ru_, zu = P_[-1]
    for dr, dz, k in ((.0005, -.0085, 1.), (-.0075, -.0148, .7), (-.0190, -.0142, .2)) if not leve else ((-.002, -.0150, .8),):
        P_.append((ru_ + dr, zu + dz)), Hh.append(np.clip(on * 2 * k, -1, 1) - (1 - k) * .8)
    P_.append((rc + .0060, np.maximum(zp + .010, ZC - .028))), Hh.append(-np.ones(nc))
    P_.append((rc - .0015, np.full(nc, ZC + .003))), Hh.append(-np.ones(nc))
    G = np.array([np.c_[np.sin(a0) * r, CY - np.cos(a0) * r, np.broadcast_to(z, nc)] for r, z in P_])
    Hh = np.array(Hh)
    corg = R._cor_prega(Hh, ba)
    corg[-2:] = papo_
    g = M.grade(G, "barro", corg, fechada=True, nome="tunica_papo")
    ce = g.centros()
    if (np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])[:nc] * unit((ce - [0, CY, 0]) * [1, 1, 0])[:nc]).sum() < 0:
        g.inverter()
    g.W = pesos_tronco(c, g.V)
    og = np.argsort(a0 % (2 * np.pi))
    zp_de = lambda a: np.interp(a, (a0 % (2 * np.pi))[og], zp[og], period=2 * np.pi)  # noqa: E731

    def tinta_g(P, _c):
        cor, rel = tinta(P, _c)
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        k = liso(zp_de(a) + .012, zp_de(a) - .002, z) * .55 + liso(.012, .004, np.hypot(x, y - CY) - rcin(a)) * (z < zp_de(a) + .03) * .9
        return M.mistura(cor, np.tile(papo_, (len(x), 1)), np.clip(k, 0, 1)), rel
    g.tinta = tinta_g
    tl = M.reduzir(t, 214 if leve else 1000, .30 + .30 * liso(.12, .18, abs(t.V[:, 0])) + .30 * liso(Z_EM + .03, Z_EM, t.V[:, 2]), uv=False)
    BO.emendar(tl, g, nc, 0, (0, CY), Z_EM)
    mangas = {}
    for lado, s in (("Left", 1), ("Right", 2)):
        mangas[lado] = _manga(c, lado, s, leve, ba)
    for lado, (mg, nm) in mangas.items():
        R.costurar(tl, mg, nm, c.junta[lado + "Arm"])
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > -.03).astype(int))
    t.tinta = tl.tinta = tinta
    o["tunica_corpo"], o["tunica_papo"], alto["tunica"] = tl, g, t
    o["camisa_gola"] = gola.malha("linho", li["base"], leve=leve)
    for lado, k in (("Left", "E"), ("Right", "D")):
        mg, nm = mangas[lado]
        o["manga_" + k] = mg
        o["manga_boca_" + k] = BO.labio(mg, nm, -1, .0030, .030, "barro__avesso", ba["avesso"] * 1.6, .003)
        xs = np.linspace(X_MANGA - .040, X_PUNHO, 3 if leve else 5)
        nm = 8 if leve else 14
        pu = R.manga(c, lado, xs[0], xs[-1], nm, xs, lambda X: .0050 + .0012 * np.sin(X * 400), [], "linho", li, 3)
        o["punho_" + k] = pu
        o["punho_boca_" + k] = BO.labio(pu, nm, -1, .0018, .016, "linho", li["vale"] * .7, .0015)
    # ---- barra da túnica: duas folhas que se encontram atrás e se cruzam na frente ----
    o.update(_barra(c, sa, ba, leve))
    # ---- cinto fino, argola e a ponta que sobra ----
    o.update(_cinto(c, sa, rcin, o, co, p, leve))
    # ---- calça justa e curta ----
    kz = c.junta["LeftLeg"][2]
    zs = [.96, .88, .80, .72, .64, kz + .075, kz + .045, kz + .022, kz, kz - .022, kz - .048, .40, .34, .28, .24, .215, Z_CALCA] if not leve else [.94, .80, .64, kz + .035, kz - .030, .36, .25, Z_CALCA]
    fgc = lambda Z: .0060 + .0050 * np.exp(-((Z - kz + .02) / .07) ** 2) + .0040 * liso(.28, .19, Z)  # noqa: E731
    fun = lin(p["burel"]["joelho"])
    for lado, s in (("Left", 1), ("Right", 2)):
        nm = 9 if leve else 15
        dob = [(kz + .036, .0065, .016, .016, np.pi), (kz + .004, .0090, .017, -.012, np.pi + .3 * (s - 1.5)), (kz - .030, .0065, .016, .014, np.pi - .2), (.860, .007, .018, .020, .4), (.815, .006, .018, .024, .2)]
        m = R.calca(c, lado, .96, Z_CALCA, nm, zs, fgc, "burel", bu, dob if not leve else dob[1:2], s, joelho=.0070, some=(.80, .90, .004))
        jx, jy = c.junta[lado + "Leg"][:2]
        f0 = m.tinta

        def tc(P, cor, f0=f0, jx=jx, jy=jy):                 # joelheira gasta e poeira na barra
            cor, rel = f0(P, cor)
            k = np.exp(-((P[:, 2] - kz + .015) / .055) ** 2 - ((P[:, 0] - jx) / .045) ** 2) * liso(jy + .01, jy - .03, P[:, 1])
            cor = M.mistura(cor, np.tile(fun, (len(P), 1)), .75 * k)
            pesp = np.exp(-((P[:, 2] - Z_CALCA - .012) / .0014) ** 2)
            return M.mistura(cor, np.tile(lin("#8B7F6C"), (len(P), 1)), .30 * liso(.25, .19, P[:, 2])) * (1 - .25 * pesp)[:, None], rel * (1 - .6 * k)
        m.tinta = tc
        k = "ED"[s - 1]
        o["calca_" + k], o["calca_boca_" + k] = m, BO.labio(m, nm, -1, .0030, .022, "burel", bu["vale"], .001)
    o.update(_sapatos(c, co, p, leve))
    return o, alto


def _manga(c, lado, s, leve, ba):
    """Comprida e folgada, curta para o braço: quatro rugas do cotovelo para baixo; o pano pende por baixo do braço."""
    dob = [(.450, .75, .012, .013, 2.6 + s), (.487, .95, .013, -.012, .5 + s), (.524, .75, .011, .012, 3.4 - s), (.560, .90, .012, -.010, 1.2 * s), (.330, .7, .018, .014, 3.3), (.262, .6, .020, .016, 2.4 - s)]
    xs = [.178, .196, .212, .235, .262, .29, .33, .37, .40, .425, .440, .452, .464, .476, .488, .500, .511, .522, .533, .545, .556, .568, .582, X_MANGA] if not leve else [.182, .200, .27, .36, .425, .470, .505, .55, X_MANGA]
    nm = 9 if leve else 16
    fg = lambda X: .0035 + .0125 * liso(.196, .250, X) + .002 * liso(.40, .46, X)  # noqa: E731
    g = R.manga(c, lado, xs[0], xs[-1], nm, np.array(xs), fg, dob if not leve else dob[:3:2], "barro", ba, s)
    j = c.junta[lado + "Arm"]
    b = liso(-.010, -.045, g.V[:, 2] - j[2])                 # a sobra fica embaixo
    x = abs(g.V[:, 0])
    g.V[:, 2] -= b * (.010 * liso(.205, .27, x) * liso(.44, .36, x) + .012 * liso(.43, .50, x) * liso(.60, .575, x))
    return g, nm


def _barra(c, sa, ba, leve):
    """Túnica do cinto à barra. A aba direita passa 30 por cima da esquerda, de z 890 para baixo."""
    a, b = sa.colunas(3 if leve else 5)
    a = np.r_[a, a[0] + 2 * np.pi]
    b = np.r_[b, b[0] + 2 * np.pi]
    L = ZC - Z_BARRA
    vb = .012
    zs = [ZC - .001, 1.045, 1.000, .950, .905, Z_FENDA, .850, .812, Z_BARRA + vb + .008, Z_BARRA + vb, Z_BARRA + vb * .45, Z_BARRA] if not leve else [ZC - .001, 1.02, .95, Z_FENDA, .83, Z_BARRA + .010, Z_BARRA]
    T = (ZC - np.array(zs)) / L
    i0 = zs.index(Z_FENDA)
    ov = .0155 * liso(Z_FENDA + .002, Z_FENDA - .035, np.array(zs))      # quanto cada aba passa do meio
    u = np.arange(len(a)) / 1.
    out, folhas = {}, []
    for lado in (1, -1):
        cols = [k for k in range(len(a) - 1) if .16 < (a[k] % (2 * np.pi)) < np.pi - .10] if lado > 0 else [k for k in range(len(a) - 1) if np.pi + .10 < (a[k] % (2 * np.pi)) < 2 * np.pi - .16]
        cols = sorted(cols, key=lambda k: a[k] % (2 * np.pi))
        A0, B0 = a[cols] % (2 * np.pi), b[cols] % (2 * np.pi)
        TH = A0[None] * (1 - T[:, None]) + B0[None] * T[:, None]
        r0 = .150
        beira = (-ov / r0)[:, None] if lado > 0 else (2 * np.pi + ov / r0)[:, None]
        m1 = np.full((len(T), 1), .075 if lado > 0 else 2 * np.pi - .075)
        meio = np.full((len(T), 1), np.pi)
        TH = np.hstack([beira, m1, TH, meio] if lado > 0 else [meio, TH, m1, beira])
        P_, H = sa(TH, np.repeat(T[:, None], TH.shape[1], 1))
        n = np.stack([np.sin(TH), -np.cos(TH), 0 * TH], -1)
        d = (1 - T[:, None]) * L
        P_ = P_ + n * R.beirada_virada(d, vb, .0020)[..., None] * (1 if not leve else .6)
        if lado < 0:                                         # por cima, e a quina da aba vira um pouco para fora
            P_ = P_ + n * ((.0060 if not leve else .0085) * liso(.30, .12, 2 * np.pi - TH) * liso(Z_FENDA + .004, Z_FENDA - .03, np.array(zs))[:, None])[..., None]
            P_[..., 2] += .006 * liso(.12, -.10, 2 * np.pi - TH) * liso(.88, Z_BARRA, np.array(zs))[:, None]
        else:
            P_ = P_ - n * (.0020 * liso(.20, .05, TH) * liso(Z_FENDA + .004, Z_FENDA - .03, np.array(zs))[:, None])[..., None]
        folhas.append((lado, P_, H))
    for lado, P_, H in folhas:
        ls = "eb" if lado > 0 else "bd"
        k_ = {"e" if lado > 0 else "d": i0}
        lin_ = [i0, i0 + 1, i0 + 2, len(zs) - 1] if not leve else [i0, i0 + 1, len(zs) - 1]
        fr, pa, av = AE.folha(P_, CY, "barro", ba, "barro__avesso", ba["avesso"], esp=.0030 if not leve else .005, H=H, lados=ls, labio=.008, linhas=lin_, salto=2, nome="tunica_barra", desde=k_)
        nc = P_.shape[1]
        n = fr.normais()
        fr.Nc = np.zeros_like(fr.V)
        j = nc - 1 if lado > 0 else 0                        # emenda das costas: a normal é uma só
        for i in range(len(zs)):
            q = n[i * nc + j] * [0, 1, 1]
            fr.Nc[i * nc + j] = unit(q[None])[0]

        def tinta(P, cor, lado=lado):
            x, y, z = P.T
            aa = np.arctan2(x, -(y - CY))
            zb = sa.zb(aa)
            pesp = np.exp(-((z - zb - .0125) / .0015) ** 2) * (1 - .9 * _marcado(aa, -2.45, .36, .06))
            sombra = liso(1.075, 1.02, z)
            fio = np.exp(-((abs(x) - .0030) / .0014) ** 2) * (y < CY) * liso(Z_FENDA + .02, Z_FENDA, z) * liso(Z_FENDA - .012, Z_FENDA, z)      # ponto que segura o começo da fenda
            return cor * (1 - .24 * pesp - .30 * (1 - sombra) - .25 * fio)[:, None], -.0010 * pesp
        fr.tinta = tinta
        for m in (fr, pa, av):
            m.W = pesos_tunica(c, m.V, lado)
        k = "E" if lado > 0 else "D"
        out[f"tunica_barra_{k}"], out[f"tunica_beira_{k}"], out[f"tunica_avesso_{k}"] = fr, pa, av
    del u
    return out


def _cinto(c, sa, rcin, o, co, p, leve):
    th0 = np.radians(45.)                                    # a argola fica onde o papo já subiu, à esquerda
    raio = lambda a, z: rcin(a) + .0012  # noqa: E731
    g = R.cinto(raio, ZC, .018, .003, "couro", co["base"], 16 if leve else 30, (0, CY), ondula=.0015, leve=leve)
    ps = [g]
    pos = lambda a, z, f=0.: np.array([np.sin(a) * (rcin(a) + f), CY - np.cos(a) * (rcin(a) + f), z])  # noqa: E731
    d = np.array([np.sin(th0), -np.cos(th0), 0])
    e = np.array([np.cos(th0), np.sin(th0), 0])
    # argola de madeira de 30 com pino
    f = np.linspace(0, 2 * np.pi, 7 if leve else 12, endpoint=False)
    ce = pos(th0, ZC, .0070)
    Q = np.array([ce + e * np.cos(x) * .0125 + np.array([0, 0, 1.]) * np.sin(x) * .0125 for x in f])
    pf = [(np.cos(x) * .0033, np.sin(x) * .0033) for x in np.linspace(0, 2 * np.pi, 4 if leve else 6, endpoint=False)]
    ar = M.varrer(Q, pf, np.tile(d, (len(Q), 1)), "madeira", lin(p["madeira"]["pega"]), fechada=True)
    ps.append(ar)
    if not leve:
        ps.append(M.varrer(np.array([ce + e * .013 + d * .001, ce + d * .0045, ce - e * .017 + d * .003]), [(-.0018, -.0016), (-.0018, .0016), (.0018, .0016), (.0018, -.0016)], np.tile(d, (3, 1)), "madeira", lin(p["madeira"]["vale"])))
    # a ponta: passa na argola, dobra por cima do cinto e cai
    barra = M.juntar([M.Malha(m.V, m.F, sup="?") for k, m in o.items() if k.startswith("tunica_barra")]).bvh()
    L = [pos(th0 + .02, ZC + .001, .0052), pos(th0 + .10, ZC + .002, .0072), pos(th0 + .155, ZC - .006, .0092)]
    a1, zz = th0 + .19, np.array([.028, .060, .110, .160, .210, .255]) if not leve else np.array([.030, .130, .255])
    for q in zz:
        aa = a1 + .10 * q + .02 * np.sin(q * 20)
        dd = np.array([np.sin(aa), -np.cos(aa), 0])
        r = M.mais_longe(barra, (0, CY, ZC - q), dd, .5)
        L.append(np.array([0, CY, ZC - q]) + dd * (max(r if np.isfinite(r) else 0, rcin(aa)) + .0060 + .004 * q))
    L = np.array(L)
    for k in range(4, len(L)):                               # cai a prumo: não volta para dentro das pregas
        rk, ra = np.hypot(L[k, 0], L[k, 1] - CY), np.hypot(L[k - 1, 0], L[k - 1, 1] - CY)
        if rk < ra:
            L[k, :2] = np.array([0, CY]) + (L[k, :2] - [0, CY]) * ra / rk
    N = unit((L - [0, CY, 0]) * [1, 1, 0])
    w = np.full(len(L), .0085)
    w[-1] = .0035
    pf = np.array([[(-b, -.0012), (-b, .0014), (b, .0014), (b, -.0012)] for b in w])
    pt = M.varrer(L, pf, N, "couro", co["base"])
    nova = lin(p["couro"]["ponta_nova"])
    pt.cor = M.mistura(np.tile(co["base"], (len(pt.V), 1)), np.tile(nova, (len(pt.V), 1)), liso(ZC - .03, ZC - .07, pt.V[:, 2]))
    ps.append(pt)
    m = M.juntar(ps, "cinto")
    k = liso(ZC - .012, ZC - .035, m.V[:, 2])[:, None]
    m.W = pesos_tronco(c, m.V * [1, 1, 0] + [0, 0, ZC]) * (1 - k) + pesos_tunica(c, m.V * [1, 1, 1] * [1, 1, 1] + [0, 0, 0], 1) * k

    def tinta(P, cor):                                       # vinco claro no furo velho e furo novo, à faca
        a = np.arctan2(P[:, 0], -(P[:, 1] - CY))
        perto = abs(P[:, 2] - ZC) < .012
        vi = np.exp(-((a - th0 - .62) / .012) ** 2) * perto
        fu = np.exp(-(((a - th0 + .30) * .14 / .0022) ** 2 + ((P[:, 2] - ZC) / .0022) ** 2)) * perto
        return M.mistura(cor, np.tile(co["vale"], (len(P), 1)), .7 * vi + .8 * fu), -.0006 * vi - .001 * fu
    m.tinta = tinta
    return {"cinto": m}


def _sapatos(c, co, p, leve):
    o = {}
    to = c.junta["LeftFoot"]
    vi = [((to[0], -.080, .066), (0, .62, .78), .008, .0030, .050), ((to[0], -.150, .045), (0, .95, .3), .007, .0018, .05)]
    b, balta = R.calcado(c, "Left", .080, .005, .005, "couro", co["base"], 86 if leve else 320, 30 if leve else 80, vincos=vi, boca=lambda V: np.interp(V[:, 1], [to[1] - .085, to[1] - .05, to[1], to[1] + .05], [.070, .076, .078, .084]), larg_sola=.0025, bico=.003)
    y0 = b.V[:, 1].min()
    b.cor = M.mistura(b.cor, np.tile(lin(p["couro"]["quina"]), (len(b.V), 1)), .55 * liso(y0 + .05, y0, b.V[:, 1]) * (b.V[:, 2] > .008))
    o["sapato_E"], o["sapato_D"] = b, b.espelhar(c.ossos)
    if not leve:
        bb = balta.bvh()
        lp, ln = [], []
        for g in np.radians(np.linspace(-95, 95, 9)):
            e, d = np.array([to[0], to[1] - .058, .030]), np.array([np.sin(g), 0, np.cos(g)])
            r = M.mais_longe(bb, e, d, .12)
            lp.append(e + d * ((r if np.isfinite(r) else .035) + .0008))
            ln.append(d)
        T_ = M.juntar([M.varrer(np.array(lp), [(-.0045, -.001), (-.0038, .0022), (.0038, .0022), (.0045, -.001)], np.array(ln), "couro", co["vale"] * 1.5, tampas=False), R.no(lp[6] + ln[6] * .004, ln[6], .0060, "couro", co["base"])], "tira")
        T_.W = C.pesos_da_pele(c, T_.V, 16)
        o["tira_E"], o["tira_D"] = T_, T_.espelhar(c.ossos)
    return o


def fita(c, punho, leve):
    """A fita da Aldonça: duas voltas por cima do punho da camisa, nó por baixo, duas pontas de 90 e 70."""
    fi = cores(c.paleta, "fita")
    ce = pulso(c)
    b = punho.bvh()
    e1, e2 = np.array([0, 0, 1.]), np.array([0, 1., 0])

    def raio(f, s):
        d = np.cross([1., 0, 0], [0, 1., 0])
        u = unit(np.cross(np.array([1., 0, 0]), np.array([0, 1., 0]))[None])[0]
        v = np.cross(np.array([1., 0, 0]), u)
        k = u * np.cos(f) + v * np.sin(f)
        r = [M.mais_longe(b, ce + np.array([s + q, 0, 0]), k, .08) for q in (-.006, 0, .006)]
        del d
        return float(np.nanmax(r)) + .0012 + .0006 * np.sin(3 * f)
    vo = BO.voltas(ce, (1, 0, 0), raio, .0105, .016, .0011, "fita", fi, 2, 14, leve, "fita_voltas")
    vo.W = c.w(len(vo.V), LeftForeArm=1)
    zn = -float(M.mais_longe(b, ce, (0, 0, -1), .08)) - .0035
    no = ce + np.array([.001, -.004, zn])
    nn = AE.no_pano(no, (0, -.25, -1), (0, -1, .25), (.017, .013, .011), "fita", fi, voltas=2, leve=leve, nome="fita_no")
    nn.W = c.w(len(nn.V), LeftForeArm=1)
    ms = []
    for s, L in ((1, .090), (-1, .070)):
        n = 4 if leve else 8
        t = np.linspace(0, 1, n)
        Q = np.c_[no[0] + s * (.004 + .020 * t ** .8), no[1] - .002 + .006 * np.sin(4 * t + s), no[2] - .002 - L * t]
        N = np.tile([s * .25, -1., .0], (n, 1))
        ms.append(AE.fita_pano(Q, N, lambda q: .009 + .007 * float(liso(0, .3, q)), "fita", fi, esp=.0030 if leve else .0014, pregas=1, fundo=lambda q: .0030 - .0015 * q, leve=True, torce=.9 * s))
    pt = M.juntar(ms, "fita_pontas")
    k = liso(.002, .012, no[2] - pt.V[:, 2])
    pt.W = c.w(len(pt.V), LeftForeArm=1 - k, sec_fita=k)
    pt.angulo = 70.
    del e1, e2
    return {"fita_voltas": vo, "fita_no": nn, "fita_pontas": pt}


_ = PR
