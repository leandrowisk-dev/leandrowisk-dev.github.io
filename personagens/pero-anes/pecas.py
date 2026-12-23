"""As peças do Pero, de dentro para fora: chama os módulos comuns com as medidas dele. O corpo é ereto; a curva é da
pose, e a camisa é desenhada na metade dela e trazida de volta, para o pano ter com que se curvar."""
import numpy as np

import props as PR
from comum import avental as AE, bocas as BO, cabeca_pano as CP, corpo as C, malha as M, mechas as K, pose as PO, rosto as RO, roupa as R
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
CY = -.040                                   # eixo do tronco
Z_BARRA, Z_ABRE, Z_PIV = .610, .720, .850    # barra da camisa, alto da abertura lateral, pivô dos painéis
Z_EM = 1.172                                 # onde o tronco em grade emenda na casca dos ombros
X_OM, X_MANGA = .178, .478                   # costura do ombro e boca da manga, no meio do antebraço
Z_CALCA, Z_CORDAO = .105, .385
RAIO_CABO = .0162
MEIA = (("Spine", 7.), ("Spine1", 9.), ("Spine2", 7.))      # metade da curva da pose parada: 23 dos 46 graus
ALVOS, MACROS = {}, {}

NOMES = ["sec_arma", "sec_elo", "sec_pirtigo", "sec_camisa_FE", "sec_camisa_FD", "sec_camisa_TE", "sec_camisa_TD", "sec_touca"]
VOLTA = {"sec_arma": {"RightHand": 1}, "sec_elo": {"RightHand": 1}, "sec_pirtigo": {"RightHand": 1}, "sec_touca": {"Head": 1},
         **{f"sec_camisa_{a}{k}": {l_ + "UpLeg": .7 if a == "F" else .3, "Hips": .3 if a == "F" else .7} for a in "FT" for k, l_ in (("E", "Left"), ("D", "Right"))}}
NO = np.array([.040, -.098, 1.379])          # nó da fita, à esquerda do queixo


def ossos(c):
    pd = palma(c, "Right", RAIO_CABO)
    v = np.array([-.10, 0, 0])
    e = pd + [0, -PR.PIVO_ELO / 1000, 0]
    p = e + [0, -PR.PASSO / 1000, 0]
    L = [("sec_arma", "RightHand", pd, pd + v, (0, -1, 0)), ("sec_elo", "sec_arma", e, e + v, (0, -1, 0)), ("sec_pirtigo", "sec_elo", p, p + v, (0, -1, 0))]
    for a, y, y1 in (("F", -.150, -.185), ("T", .095, .120)):
        for k, s in (("E", 1), ("D", -1)):
            L.append((f"sec_camisa_{a}{k}", "Hips", (s * .095, y, Z_PIV), (s * .115, y1, Z_BARRA), None))
    return L + [("sec_touca", "Head", NO, NO + [0, -.006, -.100], (0, -1, 0))]


def cores(p, k, pre=""):
    d = p[k]
    g = lambda n, r: lin(d[pre + "_" + n if pre and n != "base" else (pre or n)]) if (pre + "_" + n if pre and n != "base" else (pre or n)) in d else r  # noqa: E731
    b = g("base", None)
    return dict(base=b, vale=g("vale", b * .5), crista=g("crista", b * 1.2), avesso=lin(d["avesso"]) if "avesso" in d else g("vale", b * .5) * .8)


def pesos_coluna(c, z):
    """Quadril -> três vértebras só pela altura, cada passagem com 140: o pano das costas se curva sem degrau."""
    t = [liso(c.junta[o][2] - .070, c.junta[o][2] + .070, z) for o in ("Spine", "Spine1", "Spine2")]
    return dict(Hips=1 - t[0], Spine=t[0] * (1 - t[1]), Spine1=t[0] * t[1] * (1 - t[2]), Spine2=t[0] * t[1] * t[2])


def pesos_camisa(c, V, aba=0):
    """Tronco pela coluna; de z 880 à barra, o painel do quadrante, com a frente seguindo a coxa ~60%. `aba` (+1 frente,
    -1 costas): abaixo da abertura lateral cada pano só tem os painéis dele."""
    x, y, z = V.T
    co = pesos_coluna(c, z)
    t = liso(.885, .745, z)
    f = liso(CY + .045, CY - .045, y)
    e = liso(-1, 1, x / (.045 + .065 * f))
    if aba:
        k = liso(Z_ABRE + .010, Z_ABRE - .055, z)
        f = f * (1 - k) + (aba > 0) * k
    cx = t * (.78 * f * (.62 + .38 * liso(.015, .090, abs(x))) + .28 * (1 - f))
    lat = liso(.125, .175, abs(x)) * t                      # do lado o pano deita na coxa que abre
    cx = np.maximum(cx, .82 * lat)
    q = np.maximum(t - cx, 0)
    co["Hips"] = co["Hips"] * (1 - t)
    return c.w(len(V), **co, LeftUpLeg=cx * e, RightUpLeg=cx * (1 - e), sec_camisa_FE=q * f * e, sec_camisa_FD=q * f * (1 - e), sec_camisa_TE=q * (1 - f) * e, sec_camisa_TD=q * (1 - f) * (1 - e))


# ==========================================================================
def borda_touca(V):
    """Testa a 12 do cabelo, desce diante da orelha, cobre-a e fecha baixa na nuca."""
    return np.interp(V[:, 1], [-.17, -.125, -.100, -.084, -.074, -.064, -.050, -.020, .020, .060], [1.5440, 1.5420, 1.5340, 1.5140, 1.4720, 1.4280, 1.4120, 1.4060, 1.3990, 1.3980])


def gola_de(c):
    return CP.Gola(c, 1.306, 1.350, .017, .0070, .0016, -.016, fundo=.050, colunas=24, lado=.012)


def pele(c, leve, gola):
    p = c.paleta["pele"]
    base, quei, vale = (lin(p[k]) for k in ("base", "queimado", "vale"))

    def ajuste(V):
        V = gola.recuar(V)
        k = .007 * liso(.008, .024, V[:, 2] - borda_touca(V)) * (V[:, 2] > 1.39)
        return V - unit(V - np.array([0, -.055, 1.480])) * k[:, None]
    cab, _ = C.cabeca(c, 800 if leve else 2700, 1.245, ajuste=ajuste, esconder=lambda V: liso(.010, .03, V[:, 2] - borda_touca(V)))
    alto = cab.V[:, 2] - borda_touca(cab.V)
    cab = cab.filtra(~(alto[np.maximum(cab.F, 0)] > .016).all(1))
    ce = cab.centros()
    gola.decote(ce)
    fora = np.hypot(ce[:, 0], ce[:, 1] - gola.cy) > np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi) - .002
    cab = cab.filtra((ce[:, 2] > gola.labio_z(ce) - gola.fundo - .012) & (abs(ce[:, 0]) < .110) & ~(fora & (ce[:, 2] < gola.labio_z(ce) + .010)))
    zb = 1.423
    if leve:
        for ct in M.contornos(cab):
            q = cab.V[ct]
            if len(ct) > 5 and abs(q[:, 2].mean() - zb) < .010 and np.ptp(q[:, 0]) > .02:
                cab.V[ct, 2] = zb + (q[:, 2] - zb) * .30
        M.tampar(cab, .13, .06, base, lambda q: abs(q[:, 2].mean() - zb) > .010 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base
    cab.tinta = RO.pintar(base, quei, vale, z_olho=1.4915, z_boca=zb, z_queixo=1.380, barba=lin(p["barba"]), forca_barba=.36, velho=1., mancha=lin(p["mancha"]), x_boca=.0205, semente=8)
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#A39786", "iris": "#6B665C", "pupila": "#0E0C0A"})
    m, _ = C.mao_antebraco(c, "Left", 190 if leve else 860, X_MANGA - .075)
    n = m.normais()
    nos = np.zeros(len(m.V))
    for d in ("Index", "Middle", "Ring", "Pinky"):
        for i in (1, 2, 3):
            nos += np.exp(-(np.linalg.norm(m.V - c.junta[f"LeftHand{d}{i}"], axis=1) / .009) ** 2)
    m.cor = np.tile(base * .5 + quei * .5, (len(m.V), 1)) * (1 - .22 * np.clip(nos, 0, 1) * (n[:, 2] > 0))[:, None]
    ru, rm = M.Ruido(6, .010, 2), M.Ruido(9, .015, 2)
    jm, jh = c.junta["LeftHandMiddle1"], c.junta["LeftHand"]

    def veias(P, cor):
        """Três veias nas costas da mão e manchas de sol."""
        x, y, z = P.T
        u = (x - jh[0]) / (jm[0] - jh[0])
        k = np.zeros(len(x))
        for y0, a in ((-.014, .010), (.004, -.006), (.020, .004)):
            k = np.maximum(k, np.exp(-((y - jh[1] - y0 - a * u - .003 * np.sin(u * 7 + y0 * 300)) / .0018) ** 2))
        k = k * liso(-.6, -.2, u) * liso(1.05, .9, u) * (z > jh[2])
        ma = liso(.45, .9, rm(P)) * (z > jh[2] - .01)
        cor = M.mistura(cor, np.tile(lin(p["mancha"]), (len(x), 1)), .55 * ma)
        return cor * (1 - .16 * k - .05 * np.clip(ru(P), 0, 1))[:, None], .0009 * k
    m.tinta = veias
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    t = BO.anel_de_pele(c, "Left", .030, .135, 84 if leve else 230, base * .75 + vale * .25)
    n_, k = t.normais(2), liso(.092, .070, t.V[:, 2])[:, None]
    t.V -= n_ * .0045 * k                                    # o peito do pé enche a boca do sapato, um pouco menor que ele
    t.V[:, 1] -= .012 * k[:, 0] * liso(.010, .035, t.V[:, 1] - c.junta["LeftFoot"][1])
    out["tornozelo_E"], out["tornozelo_D"] = t, t.espelhar(c.ossos)
    return out


def pelos(c, leve):
    """Cabelo branco: 12 à mostra na testa, um tufo em cada têmpora; sobrancelha grossa e desgrenhada."""
    p = c.paleta["cabelo"]
    b, pt, ra = (lin(p[k]) for k in ("base", "ponta", "raiz"))
    chao = c.parte("cabeca")

    def campo(V):
        y = V[:, 1]
        linha = np.interp(y, [-.150, -.125, -.100, -.086, -.078, -.070, -.060], [1.5310, 1.5290, 1.5180, 1.4900, 1.4560, 1.4480, 1.4700])
        return np.minimum(np.minimum(V[:, 2] - linha, borda_touca(V) + .012 - V[:, 2]), -.060 - y)
    cal, alta = K.calota(c, campo, lambda V: .0045 + 0 * V[:, 0], "cabelo", b, 46 if leve else 150, telha=(.010, .030, .5, .0020, 4), voltas=2, alisar=3, sombra=.35)
    ru = M.Ruido(5, .010, 2)

    def tinta(P, cor):
        x, y, z = P.T
        u = np.where(abs(x) > .05, y + .3 * z, x)
        f = np.sin(u / .0024 * 2 * np.pi + 1.8 * ru(P))
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(ra, (len(P), 1)), .50 * (.5 - .5 * f))
        return M.mistura(cor, np.tile(pt, (len(P), 1)), .5 * (np.sin(u / .0097 * 6.28 + 2 * ru(P)) > .2)), .0006 * f
    cal.tinta = tinta
    o = {"cabelo": cal}
    so = K.sobrancelhas(chao, .0100, .0520, lambda u: 1.5060 + .0040 * np.sin(np.pi * (.10 + .7 * u)) - .0060 * u, .0110, (0., -.0012), b * 1.02, 4 if leve else 9, y=-.24)
    o["sobrancelha"] = so
    if not leve:
        Q, D, L = [], [], []
        r = np.random.default_rng(4)
        for s in (1, -1):
            for k, u in enumerate(np.linspace(.08, .92, 7)):
                x = .0100 + .0420 * u
                q, _, _ = M.perto(chao, np.array([s * x, -.145 + .02 * u, 1.5060 + .0040 * np.sin(np.pi * (.10 + .7 * u)) - .0060 * u + (-.0012 if s > 0 else 0) + r.uniform(-.002, .002)]))
                Q.append(q), D.append(np.array([s * (.75 + .5 * u), 0, .75 - 1.3 * u + r.uniform(-.25, .25)])), L.append(r.uniform(.013, .019))
        o["sobrancelha_fios"] = K.plantar(chao, Q, D, L, .0068, "cabelo", (ra * 1.2, b, pt), 2, (.0004, .0040, .0016), .08, .25, semente=2, giro=.25, onda=.001)
    for x in o.values():
        x.W = c.w(len(x.V), Head=1)
    return o


def touca(c, leve):
    """Duas metades de linho com costura no meio: cobre a orelha; fita de 34 que passa sob o queixo e o nó à esquerda."""
    co = cores(c.paleta, "touca")
    suor = lin(c.paleta["touca"]["suor"])
    g = lambda V, c_, s_: np.exp(-(((V - np.array(c_)) / np.array(s_)) ** 2).sum(-1))  # noqa: E731
    costura = lambda x: np.exp(-(x / .0040) ** 2)  # noqa: E731

    def volume(V):
        return .004 * liso(1.55, 1.585, V[:, 2]) + .006 * g(V, (0, .055, 1.470), (.07, .05, .05)) + .003 * liso(1.46, 1.42, V[:, 2])

    def rugas(P):
        """O pano franze em leque atrás da orelha e em cima da nuca, onde a fita puxa."""
        x, y, z = P.T
        h = np.zeros(len(x))
        for a0, w, f in ((62, 6, 1.), (84, 6.5, .8), (108, 7, .9), (134, 7, .7), (40, 6, .6)):
            dy, dz = y + .052, z - 1.418
            an = np.degrees(np.arctan2(dz, dy))
            r = np.hypot(dy, dz)
            q = (an - a0 + 40 * (r - .05)) / w
            h += f * (np.exp(-q * q) - .8 * np.exp(-((q - 1.6) / .9) ** 2)) * liso(.012, .035, r) * liso(.125, .06, r)
        return h * liso(.030, .055, abs(x))

    def tinta(P, _c):
        x, y, z = P.T
        k = costura(x)
        vz = np.exp(-((abs(x) - .0070) / .0028) ** 2)
        h = rugas(P)
        cor = R._cor_prega(np.clip(.55 * k - .40 * vz + h, -1, 1), co)
        cor = M.mistura(cor, np.tile(suor, (len(x), 1)), .55 * liso(-.10, -.135, y) * liso(1.575, 1.555, z))
        return cor, .0014 * k - .0008 * vz + .0030 * h
    ba, bo, alta, campo = CP.justo(c, borda_touca, volume, "touca", co["base"], 240 if leve else 780, barra=.016, esp=.0032, n_barra=16 if leve else 34, folga=.0055, passo_liso=30, nome="touca", peso=lambda V, b: .30 + .35 * b + .40 * (abs(V[:, 0]) < .008))
    for m in (alta, ba):
        m.V = m.V + m.normais(1) * (.0024 * costura(m.V[:, 0]) + .0030 * np.clip(rugas(m.V), -.8, 1) * (0 if leve else 1))[:, None]
        m.tinta = tinta
    o = {"touca": ba, "touca_barra": bo}
    # ---- fita: sai da ponta da touca, rente ao maxilar, e passa sob o queixo ----
    pele_ = c.alta.filtra((c.peso("Head", "Neck")[np.maximum(c.alta.F, 0)] > .5).all(1))
    chao = M.juntar([M.Malha(m.V, m.F, sup="?") for m in (alta, pele_)]).bvh()
    guia = [(.074, -.052, 1.424), (.066, -.062, 1.398), (.046, -.084, 1.379), (.022, -.098, 1.371), (0, -.102, 1.369)]
    guia = guia + [(-x, y, z) for x, y, z in guia[-2::-1]]
    guia = [tuple(q + n_ * .002) for q, n_, _ in (M.perto(chao, np.array(g_)) for g_ in guia)]
    Q, N = AE.assentar(guia, chao, .0035, 9 if leve else 17, voltas=5, puxa=.35)
    w = .030 * np.interp(np.linspace(0, 1, len(Q)), [0, .15, .5, .85, 1], [1.05, 1., .82, 1., 1.05])
    fi = AE.correia(Q, N, w, .0024, "touca", co["base"] * .97, leve, tampas=False, nome="touca_fita")
    k = int(np.argmin(np.linalg.norm(Q - NO, axis=1)))
    no, nn = Q[k] + N[k] * .007, unit(N[k] + np.array([.3, -.5, 0]))
    ms = [AE.no_pano(no, nn, (0, .2, 1), (.026, .022, .018), "touca", co, voltas=2, leve=leve, nome="touca_no")]
    fi.W = c.w(len(fi.V), Head=1)
    ms[0].W = c.w(len(ms[0].V), Head=1)
    pts = []
    for s, L in ((1, .110), (-1, .080)):
        t = np.linspace(0, 1, 4 if leve else 7)
        P_ = np.c_[no[0] + s * (.004 + .017 * t), no[1] - .004 - .008 * np.sin(np.pi * t * .9), no[2] - .004 - L * t]
        pts.append(AE.fita_pano(P_, np.tile([s * .25, -1., .1], (len(P_), 1)), lambda q: .012 + .015 * float(liso(0, .4, q)), "touca", co, esp=.0040 if leve else .0020, pregas=1, fundo=lambda q: .0050 - .0025 * q, leve=leve, torce=.45 * s))
    pt = M.juntar(pts, "touca_pontas")
    k = liso(.002, .022, no[2] - pt.V[:, 2])
    pt.W = c.w(len(pt.V), Head=1 - k, sec_touca=k)
    pt.angulo = 70.
    o.update(touca_fita=fi, touca_no=ms[0], touca_pontas=pt)
    return o, alta


# ==========================================================================
def roupa(c, leve, gola):
    p = c.paleta
    li = cores(p, "linho")
    gasto = lin(p["linho"]["gasto"])
    o, alto = {}, {}
    # ---- casca dos ombros ----
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (Z_EM - .05), X_OM + .03 - abs(V[:, 0])), 1.40 - V[:, 2])  # noqa: E731

    def campo(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .150
        d = np.minimum(np.minimum(V[:, 2] - Z_EM, np.where(V[:, 2] < 1.202, .05, X_OM - abs(V[:, 0]))), 1.40 - V[:, 2])
        return np.minimum(d, np.where(perto, gola.decote(V, -.001), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    fg = lambda V: .0080 + .0140 * liso(1.300, 1.210, V[:, 2]) + .0060 * liso(.0, .05, V[:, 1]) * liso(1.33, 1.27, V[:, 2]) + .014 * liso(1.255, 1.180, V[:, 2]) * liso(.07, .13, abs(V[:, 0]))  # noqa: E731
    t = R.casca_pano(c, dentro, fg, "linho", li["base"], voltas=24, campo=campo, nome="camisa_corpo")
    t.W = C.pesos_da_pele(c, t.V, 50)
    k = liso(Z_EM + .095, Z_EM + .004, t.V[:, 2])[:, None]
    # nas costas o osso do ombro puxava em degrau: o miolo é só da coluna
    k = np.maximum(k, (.65 * liso(.0, .04, t.V[:, 1]) * liso(.115, .06, abs(t.V[:, 0])) * liso(1.33, 1.28, t.V[:, 2]))[:, None])
    t.W = t.W * (1 - k) + c.w(len(t.V), **pesos_coluna(c, t.V[:, 2])) * k
    alto["camisa"] = t

    def tinta(P, _c):
        """Dezesseis pregas curtas sob a gola, fios do ombro à axila, costas alisadas pelo uso."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - gola.cy))
        d = gola.base(a) - z + .0
        r = np.hypot(x, y - gola.cy)
        f = a * 16 / (2 * np.pi) + .10 * np.sin(3 * a)
        alt = .050 + .050 * np.abs(np.sin(np.floor(f) * 12.99 + 1) * 43758.5 % 1)
        fr = (R.onda(f) - .66) * liso(alt, .012, np.maximum(d, r - .075)) * (abs(x) < .15)
        h = 1.3 * fr
        for s, x0, z0, dx, dz, w, q in ((1, .130, 1.250, -.60, -.80, .010, 1.), (-1, .132, 1.246, -.68, -.73, .011, .9), (1, .105, 1.262, -.38, -.92, .012, .6)):
            u, v = (s * x - x0) * dx + (z - z0) * dz, -(s * x - x0) * dz + (z - z0) * dx
            v = v + .7 * u * u
            h += q * (np.exp(-(v / w) ** 2) - .85 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.03, .03, u) * liso(.24, .10, u)
        cor = R._cor_prega(np.clip(h, -1, 1), li)
        cor = M.mistura(cor, np.tile(gasto, (len(x), 1)), .60 * liso(-.01, .04, y) * liso(.88, 1.0, z))
        so = np.exp(-((gola.decote(P, -.001) - .009) / .0016) ** 2) * (r < .14)
        om = np.exp(-((abs(x) - X_OM + .001) / .0015) ** 2) * (z > Z_EM)
        return cor * (1 - .24 * so - .24 * om)[:, None], .0042 * np.clip(h, -1, 1) - .0010 * so - .0010 * om
    folhas, bv = _grade(c, t, li, leve, tinta)
    tl = M.reduzir(t, 430 if leve else 1150, .30 + .25 * liso(.10, .16, abs(t.V[:, 0])) + .30 * liso(Z_EM + .03, Z_EM, t.V[:, 2]) + .20 * liso(.0, .04, t.V[:, 1]), uv=False)
    BO.emendar(tl, folhas["_anel"], folhas["_anel_n"], 0, (0, CY), Z_EM)
    N0 = folhas["_anel"].Nc[: folhas["_anel_n"]]
    P0 = folhas["_anel"].V[: folhas["_anel_n"]]
    from scipy.spatial import cKDTree
    arv = cKDTree(P0)
    mangas = {lado: _manga(c, lado, s, leve, li) for lado, s in (("Left", 1), ("Right", 2))}
    for lado, (mg, nm) in mangas.items():
        R.costurar(tl, mg, nm, c.junta[lado + "Arm"])
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > -.02).astype(int))
    t.tinta = tl.tinta = tinta
    o["camisa_corpo"] = tl
    for k, m in folhas.items():
        if k[0] != "_":
            if k in ("camisa_frente", "camisa_costas"):
                d, i = arv.query(m.V)
                m.Nc = np.where((d < 1e-6)[:, None], N0[i], m.Nc)
            o[k] = m
    o["camisa_gola"] = gola.malha("linho", li["base"], leve=leve)
    for lado, k in (("Left", "E"), ("Right", "D")):
        mg, nm = mangas[lado]
        o["manga_" + k] = mg
        o["manga_boca_" + k] = _avesso_manga(mg, nm, li, leve)
    o.update(_calca(c, p, leve))
    o.update(_sapatos(c, p, leve))
    return o, alto


def _grade(c, t, li, leve, tinta0):
    """Do peito à barra. O pano é desenhado com o tronco a 23 graus: da frente cai a prumo do peito, longe da barriga;
    atrás vai reto da espádua à anca e daí a prumo. Depois cada ponto volta à T-pose com os pesos dele."""
    ps = PO.Pose(c)
    for os_, g in MEIA:
        ps.girar(os_, (1, 0, 0), g)
    Mt = ps.deltas()
    a = c.alta
    dom = np.array([x.replace("mixamorig:", "") for x in c.ossos])[a.W.argmax(1)]
    bom = np.isin(dom, ["Hips", "Spine", "Spine1", "Spine2", "LeftUpLeg", "RightUpLeg", "LeftShoulder", "RightShoulder"])
    co = a.filtra(bom[np.maximum(a.F, 0)].all(1))
    co.V = C.deformar(co.V, co.W, Mt)
    # colunas: marcadas nas quedas do pano
    marcas = np.radians([14, 40, 66, 112, 138, 163])         # cristas das quedas; vales entre elas
    if leve:
        th = np.radians([-90, -66, -40, -14, 14, 40, 66, 90])
        tb = np.radians([90, 114, 138, 163, 180, 197, 222, 246, 270])
    else:
        meio = [0, 7, 14, 20.5, 27, 33.5, 40, 46.5, 53, 59.5, 66, 73, 81, 90]
        th = np.radians([-g for g in meio[:0:-1]] + meio)
        meio = [0, 8.5, 17, 23.5, 30, 36, 42, 48.5, 55, 61.5, 68, 78, 90]
        tb = np.radians([180 - g for g in meio[::-1]] + [180 + g for g in meio[1:]])
    an = AE.Anel([t], Z_EM + .0005, Z_EM + .030, CY, nz=5, nt=96)
    r0 = lambda th_: an(th_, np.full(np.shape(th_), Z_EM + .002))  # noqa: E731
    W0 = pesos_coluna(c, np.array([Z_EM]))
    B = AE.Anel([co], Z_BARRA - .01, 1.215, CY - .012, nz=52, nt=96)
    B.R += .012 + .010 * liso(.90, 1.02, B.zs)[:, None] * liso(100, 140, np.degrees(np.minimum(B.th, 2 * np.pi - B.th)))[None]      # folga de 22 nas costas
    B.R += .019 * liso(.88, .80, B.zs)[:, None]              # a calça por baixo é larga
    B._fita()
    B.esticar(.84, 1.20).pendurar(1.16, volta=.10).alisar(1)
    zt = (np.array([Z_EM, 1.142, 1.112, 1.080, 1.043, 1.005, .968, .930, .893, .855, .812, .766, Z_ABRE, .672, .6325, .6215, Z_BARRA]) if not leve
          else np.array([Z_EM, 1.110, 1.043, .968, .893, .830, .775, Z_ABRE, .650, Z_BARRA]))
    ia = int(np.argmin(abs(zt - Z_ABRE)))
    # quanto cada linha é vale (-1) ou crista (+1) do fole
    fole = np.interp(zt[::-1], [.855, .893, .930, .968, 1.005, 1.043, 1.080, 1.112, 1.142, Z_EM], [0, .8, -1, .8, -1, .8, -1, .7, 0, 0])[::-1]
    saida = {}
    cruas = []
    for nome, T in (("frente", th), ("costas", tb)):
        nc = len(T)
        ab = np.abs((np.degrees(T) + 180) % 360 - 180)
        P0 = np.c_[np.sin(T) * r0(T), CY - np.cos(T) * r0(T), np.full(nc, Z_EM)]
        w0 = c.w(nc, **{k: np.repeat(v, nc) for k, v in W0.items()})
        H0 = C.deformar(P0, w0, Mt)
        zb = Z_BARRA + .004 * np.sin(2 * T + .6) + .003 * np.sin(5 * T)
        q = (H0[:, 2][None] - 0 * zt[:, None])
        s = (Z_EM - zt) / (Z_EM - Z_BARRA)
        Z = H0[:, 2][None] * (1 - s[:, None]) + zb[None] * s[:, None]
        del q
        a0 = np.arctan2(H0[:, 0], -(H0[:, 1] - B.cy))
        a0 = np.where(a0 - T < -np.pi, a0 + 2 * np.pi, np.where(a0 - T > np.pi, a0 - 2 * np.pi, a0))
        k = liso(0, .16, s)[:, None]
        A = a0[None] * (1 - k) + T[None] * k
        r_c = B(A, Z)
        rh = np.hypot(H0[:, 0], H0[:, 1] - B.cy)
        el = 1 / np.sqrt((np.sin(A) / .200) ** 2 + (np.cos(A) / .125) ** 2)      # nunca mais estreita que isto: 400 de lado a lado
        cheia_ = 1 / np.sqrt((np.sin(A) / .262) ** 2 + (np.cos(A) / .150) ** 2)
        alvo = np.maximum(r_c, el * (.80 + .20 * liso(0, .55, s))[:, None] * liso(-.02, .06, s)[:, None])
        alvo = np.maximum(alvo, cheia_ * liso(.18, 1.05, s)[:, None])
        kk = liso(-.05, .50, s)[:, None]
        kk = (kk - kk[0]) / (1 - kk[0])
        r = rh[None] * (1 - kk) + alvo * kk
        r = np.maximum(r, r_c * (s[:, None] > .02))
        # quedas de peso: nascem no peito e nas espáduas e abrem até a barra
        d = np.abs(ab[None] - np.degrees(marcas)[:, None])
        cr = np.exp(-(d.min(0) / 7.) ** 2) - .45
        amp = (.024 if not leve else .020) * liso(.10, .95, s) ** 1.1
        fv = np.array([np.interp(zt + .016 * np.sin(2.1 * a_ + 1.) + .010 * np.sin(5 * a_), zt[::-1], fole[::-1]) for a_ in T]).T      # o fole ondula: cada dobra desce de um lado
        fv = fv * (.45 + .55 * np.sin(T[None] * 2.6 + zt[:, None] * 47) ** 2)
        fo = fv * (.0105 * liso(80, 40, ab) + .0050 * liso(120, 150, ab))[None]
        r = r + amp[:, None] * cr[None] + fo
        n = np.stack([np.sin(A), -np.cos(A), 0 * A], -1)
        r = r + R.beirada_virada(np.maximum(Z - zb[None], 0), .012, .0018) * (s[:, None] > .9)
        Pm = np.array([0, B.cy, 0]) + n * r[..., None]
        Pm[..., 2] = Z
        Pm[0] = H0
        cruas.append((nome, T, Pm, np.clip(cr[None] * 1.4 * liso(.10, .8, s)[:, None] + fv * .75 * (liso(75, 45, ab) + .5 * liso(120, 150, ab))[None], -1, 1)))
    # as costuras laterais coincidem
    F_, B_ = cruas[0][2], cruas[1][2]
    for i in range(len(zt)):
        for jf, jb in ((-1, 0), (0, -1)):
            m_ = .5 * (F_[i, jf] + B_[i, jb])
            F_[i, jf] = B_[i, jb] = m_

    def volta(V, aba):
        """Da meia curva à T-pose: o peso depende da altura em descanso, que se acha em poucas voltas."""
        X = V.copy()
        for _ in range(12):
            X = .5 * X + .5 * C.desfazer(V, pesos_camisa(c, X, aba), Mt)
        return X

    def tinta(P, cor):
        c0, rel = tinta0(P, cor)
        x, y, z = P.T
        return c0, rel
    rest = {n_: volta(Pm.reshape(-1, 3), 1 if n_ == "frente" else -1).reshape(Pm.shape) for n_, _, Pm, _ in cruas}
    # normais únicas nas costuras do lado
    cheia_v = np.concatenate([rest["frente"], rest["costas"][:, 1:-1]], 1)
    ring = M.grade(cheia_v, "linho", fechada=True)
    if ring.normais()[: len(th)][len(th) // 2] @ np.array([0, -1, 0]) < 0:
        ring.inverter()
    NN = ring.normais().reshape(*cheia_v.shape)
    ring.W = pesos_camisa(c, ring.V)
    saida["_anel"], saida["_anel_n"] = ring, cheia_v.shape[1]
    for nome, T, Pm, H in cruas:
        fr_ = nome == "frente"
        X = rest[nome]
        lin_ = [ia, ia + 1, ia + 2, len(zt) - 1] if not leve else [ia, ia + 1, len(zt) - 1]
        fr, pa, av = AE.folha(X, CY, "linho", li, "linho__avesso", li["avesso"], esp=.0042 if not leve else .005, H=H, lados="ebd", labio=.008, linhas=lin_, salto=1, nome="camisa_" + nome, desde={"e": ia, "d": ia})
        nc = len(T)
        fr.Nc = np.zeros_like(fr.V)
        for i in range(ia + 1):
            e, d_ = (0, len(th) - 1) if fr_ else (len(th) - 1, 0)
            fr.Nc[i * nc] = NN[i, e]
            fr.Nc[i * nc + nc - 1] = NN[i, d_]
        base_cor = fr.cor

        def tn(P, cor, fr_=fr_):
            c0, rel = tinta0(P, cor)
            x, y, z = P.T
            a_ = np.arctan2(x, -(y - CY))
            zb = Z_BARRA + .004 * np.sin(2 * a_ + .6) + .003 * np.sin(5 * a_)
            pesp = np.exp(-((z - zb - .0125) / .0014) ** 2)
            b_ = lin(c.paleta["linho"]["base"])
            c1 = cor * (.55 + .45 * c0 / np.maximum(b_, 1e-3))          # queda e fole vêm da malha; o resto, do desenho
            return c1 * (1 - .20 * pesp)[:, None], rel - .0010 * pesp
        fr.tinta = tn
        del base_cor
        for m in (fr, pa, av):
            m.W = pesos_camisa(c, m.V, 1 if fr_ else -1)
        saida["camisa_" + nome], saida["camisa_beira_" + nome], saida["camisa_avesso_" + nome] = fr, pa, av
    return saida, co


def _manga(c, lado, s, leve, li):
    """Larga e comprida, empurrada até o meio do antebraço: cinco rugas fundas e a boca aberta."""
    dob = [(.462, .9, .010, .010, 2.6 + s), (.436, 1.1, .011, -.010, .5 + s), (.408, 1.1, .011, .010, 3.4 - s), (.380, .9, .011, -.008, 1.2 * s), (.350, .8, .012, .010, 2.9 - s), (.262, .6, .018, .014, 3.3)]
    xs = [.158, .176, .192, .215, .240, .262, .285, .310, .330, .342, .352, .362, .372, .382, .392, .402, .412, .423, .434, .445, .455, .466, X_MANGA] if not leve else [.162, .180, .24, .31, .355, .395, .435, X_MANGA]
    nm = 9 if leve else 16
    fg = lambda X: .0065 + .0165 * liso(.176, .240, X) + .004 * liso(.34, .40, X) + .006 * liso(X_MANGA - .02, X_MANGA, X)  # noqa: E731
    g = R.manga(c, lado, xs[0], xs[-1], nm, np.array(xs), fg, dob if not leve else dob[1:4:2], "linho", li, s)
    j = c.junta[lado + "Arm"]
    b = liso(-.010, -.050, g.V[:, 2] - j[2])
    x = abs(g.V[:, 0])
    g.V[:, 2] -= b * (.020 * liso(.185, .26, x) * liso(.46, .34, x) + .008 * liso(.36, .43, x))
    return g, nm


def _avesso_manga(g, nm, li, leve):
    """O lado de dentro da manga vai anel por anel com as rugas dela, até onde o olho alcança."""
    n = len(g.V) // nm
    N = g.normais()
    if (N[-nm:] * (g.V[-nm:] - g.V[-nm:].mean(0))).sum() < 0:
        N = -N
    ls = [n - 1, n - 1, *range(n - 2, max(n - (5 if leve else 8), 0), -1)]
    G = np.array([g.V[i * nm:(i + 1) * nm] - N[i * nm:(i + 1) * nm] * (0 if k == 0 else .0050 if leve else .0024) for k, i in enumerate(ls)])
    q = np.interp(np.arange(len(ls)), [0, 1, 2, len(ls) - 1], [1.1, 1., .75, .35])
    o = M.grade(G, "linho__avesso", np.clip(q[:, None, None] * np.ones((len(ls), nm, 1)) * li["avesso"] * 1.3, 0, 1), fechada=True, nome="manga_boca")
    F = o.F[nm * 2:]
    nn = np.cross(o.V[F[:, 1]] - o.V[F[:, 0]], o.V[F[:, 2]] - o.V[F[:, 0]])
    if (nn * (o.centros()[nm * 2:] - np.repeat(G[2:].mean(1), nm, 0)[:len(F)])).sum() > 0:
        o.inverter()
    o.W = np.vstack([g.W[i * nm:(i + 1) * nm] for i in ls])
    return o


def _calca(c, p, leve):
    """Larga, com dois gomos: o cordão aperta abaixo do joelho; remendo do pano do Martim no esquerdo, outro na canela direita."""
    o = {}
    ca, li, ba = cores(p, "calca"), cores(p, "linho"), cores(p, "barro")
    rem = lin(p["calca"]["remendo"])
    kz = c.junta["LeftLeg"][2]
    zs = [.80, .73, .66, .595, .55, .51, .475, .445, .420, .402, Z_CORDAO, .368, .350, .325, .290, .250, .212, .182, .158, .138, .122, Z_CALCA] if not leve else [.79, .64, .53, .440, Z_CORDAO, .345, .25, .16, Z_CALCA]
    aperto = lambda Z: np.exp(-((Z - Z_CORDAO) / .017) ** 2)  # noqa: E731
    fg = lambda Z: .015 + .005 * np.exp(-((Z - .455) / .05) ** 2) + .009 * np.exp(-((Z - .315) / .05) ** 2) - .0165 * aperto(Z) - .003 * liso(.30, .20, Z) + .006 * np.exp(-((Z - .135) / .03) ** 2)  # noqa: E731
    for lado, s in (("Left", 1), ("Right", 2)):
        nm = 10 if leve else 16
        dob = [(.432, .0090, .015, .014, .6 * s), (.468, .0080, .017, -.014, np.pi + .4 * s), (kz + .045, .0070, .017, .014, np.pi), (.336, .0085, .014, -.012, 2.4 * s), (.170, .0105, .013, .012, 2.6 + s), (.138, .0110, .012, -.008, .3 + s), (.245, .005, .018, .02, 1. + s)]
        m = R.calca(c, lado, .80, Z_CALCA, nm, zs, fg, "calca", ca, dob if not leve else dob[:1] + dob[4:5], s, joelho=.0070, some=(.68, .78, .012))
        jx, jy = c.junta[lado + "Leg"][0], c.junta[lado + "Leg"][1]
        f0 = m.tinta

        def tc(P, cor, f0=f0):
            """Franzido do cordão, para cima e para baixo; poeira na barra."""
            cor, rel = f0(P, cor)
            a = np.arctan2(P[:, 0] - np.sign(P[:, 0]) * abs(jx), -(P[:, 1] - jy))
            d = np.abs(P[:, 2] - Z_CORDAO)
            fr = (R.onda(a * 13 / (2 * np.pi) + .15 * np.sin(3 * a)) - .6) * liso(.055, .010, d)
            cor = cor * (1 + .55 * np.clip(fr, -1, .3))[:, None]
            return M.mistura(cor, np.tile(lin("#8F8265"), (len(P), 1)), .35 * liso(.195, .11, P[:, 2])), rel + .0028 * fr
        m.tinta = tc
        k = "ED"[s - 1]
        o["calca_" + k], o["calca_boca_" + k] = m, BO.labio(m, nm, -1, .0030, .030, "calca", ca["vale"], .001)
        # cordão com nó por fora e duas pontas
        s_ = 1 if lado == "Left" else -1
        q, k_, t_ = c.junta[lado + "UpLeg"], c.junta[lado + "Leg"], c.junta[lado + "Foot"]
        ce = np.array([np.interp(Z_CORDAO, [t_[2], k_[2]], [t_[i], k_[i]]) for i in (0, 1)])
        bv = m.bvh()
        fi = np.linspace(0, 2 * np.pi, 8 if leve else 16, endpoint=False)
        rr = np.array([np.nanmax([M.mais_longe(bv, (*ce, Z_CORDAO + dz), (np.sin(x), -np.cos(x), 0), .2) for dz in (-.004, 0, .004)]) for x in fi])
        L = np.c_[ce[0] + np.sin(fi) * (rr + (.0036 if leve else .0012)), ce[1] - np.cos(fi) * (rr + (.0036 if leve else .0012)), Z_CORDAO + .003 * np.sin(fi * 2 + s)]
        N = np.c_[np.sin(fi), -np.cos(fi), 0 * fi]
        w = .0050
        cd = [M.varrer(L, [(-w, -.001), (-w * .8, .0034), (w * .8, .0034), (w, -.001)], N, "linho", li["base"] * .95, fechada=True)]
        jn = int(np.argmin(np.abs(fi - (np.radians(62) if s_ > 0 else 2 * np.pi - np.radians(62)))))
        n0, k0 = N[jn], L[jn] + N[jn] * .004
        e_ = np.array([-n0[1], n0[0], 0])
        cd.append(R.no(k0, n0, .0075, "linho", li["base"]))
        for v, comp in ((1, .060), (-1, .052)):
            tt = np.linspace(0, 1, 3 if leve else 4)
            Q = np.array([k0 + n0 * (.001 + .010 * np.sin(np.pi * .7 * x)) + e_ * v * (.003 + .014 * x) - np.array([0, 0, comp * x]) for x in tt])
            cd.append(M.varrer(Q, [(-.0034, -.0012), (-.0034, .0012), (.0034, .0012), (.0034, -.0012)], np.tile(n0, (len(Q), 1)), "linho", li["base"] * .92))
        cdm = M.juntar(cd, "cordao_" + k)
        cdm.W = C.pesos_da_pele(c, np.c_[np.tile(ce, (len(cdm.V), 1)), cdm.V[:, 2]] * [1, 1, 0] + [0, 0, Z_CORDAO], 40)
        o["cordao_" + k] = cdm
        if lado == "Left":
            q = np.array([jx + .004, jy - .12, kz - .010])
            rm, pt = R.remendo(m, q, (1, 0, 0), (0, 0, 1), .118, .140, "barro", ba["base"], li["base"], (3, 4) if leve else (5, 6), pontos=0 if leve else 5, relevo=.0050 if leve else .0024)
            o["remendo_joelho"] = rm
            rm.W = C.pesos_da_pele(c, rm.V, 12)
            if pt is not None:
                pt.W = C.pesos_da_pele(c, pt.V, 12)
                o["remendo_joelho_ponto"] = pt
        else:
            q = np.array([jx - .10, ce[1] - .012, .262])
            rm, pt = R.remendo(m, q, (0, 1, 0), (0, 0, 1), .092, .118, "calca__remendo", rem, li["base"], (3, 3) if leve else (4, 5), pontos=0 if leve else 4, relevo=.0050 if leve else .0024, torto=-.05)
            o["remendo_canela"] = rm
            rm.W = C.pesos_da_pele(c, rm.V, 12)
            if pt is not None:
                pt.W = C.pesos_da_pele(c, pt.V, 12)
                o["remendo_canela_ponto"] = pt
    return o


def _sapatos(c, p, leve):
    o = {}
    co = cores(p, "couro")
    vinco = lin(p["couro"]["vinco"])
    to = c.junta["LeftFoot"]
    vi = [((to[0], -.075, .060), (0, .62, .78), .008, .0032, .050), ((to[0], -.135, .042), (0, .95, .3), .007, .0018, .05)]
    b, balta = R.calcado(c, "Left", .075, .006, .006, "couro", co["base"], 86 if leve else 300, 30 if leve else 80, vincos=vi, boca=lambda V: np.interp(V[:, 1], [to[1] - .075, to[1] - .045, to[1], to[1] + .045], [.064, .071, .074, .076]), larg_sola=.0028, bico=.002)
    y0, y1 = b.V[:, 1].min(), b.V[:, 1].max()
    k = liso(y1 - .045, y1 - .010, b.V[:, 1])
    alto = liso(.020, .070, b.V[:, 2])
    b.V[:, 2] -= (.012 * k * alto + .006 * k * liso(-.01, .03, b.V[:, 0] - to[0]) * liso(.0, .02, b.V[:, 2]))      # calcanhar esmagado, mais baixo por fora
    b.V[:, 1] -= .006 * k * alto
    b.cor = M.mistura(b.cor, np.tile(lin(p["couro"]["quina"]), (len(b.V), 1)), np.clip(.55 * liso(y0 + .05, y0, b.V[:, 1]) + .35 * k * alto, 0, 1) * (b.V[:, 2] > .008))
    o["sapato_E"], o["sapato_D"] = b, b.espelhar(c.ossos)
    if not leve:
        bb = balta.bvh()
        lp, ln = [], []
        for g in np.radians(np.linspace(-95, 95, 9)):
            e, d = np.array([to[0], to[1] - .052, .030]), np.array([np.sin(g), 0, np.cos(g)])
            r = M.mais_longe(bb, e, d, .12)
            lp.append(e + d * ((r if np.isfinite(r) else .035) + .0008))
            ln.append(d)
        T_ = M.juntar([M.varrer(np.array(lp), [(-.0045, -.001), (-.0038, .0022), (.0038, .0022), (.0045, -.001)], np.array(ln), "couro", vinco * 1.5, tampas=False), R.no(lp[6] + ln[6] * .004, ln[6], .0060, "couro", co["base"])], "tira")
        T_.W = C.pesos_da_pele(c, T_.V, 16)
        o["tira_E"], o["tira_D"] = T_, T_.espelhar(c.ossos)
    return o


def alecrim_lugar(camisa, p=(.120, -.020, 1.340), rumo=(.30, .80, .60), ergue=.30):
    """O raminho no alto do ombro esquerdo, na curva da frente para cima: +Y para fora do pano, +Z para a ponta, que passa do contorno."""
    b = camisa.bvh()
    q, _, _ = M.perto(b, np.array(p))
    n = unit(np.mean([M.perto(b, q + np.array([dx, 0, dz]))[1] for dx in (-.02, 0, .02) for dz in (-.02, 0, .02)], 0)[None])[0]
    d = np.array(rumo)
    z = unit((d - n * (d @ n))[None])[0]
    z = unit((z + n * ergue)[None])[0]
    n = n * .35 + [.10, -.62, .79]                          # vira a cara do raminho para quem vem de frente, com ele curvado
    n = unit((n - z * (n @ z))[None])[0]
    mt = np.eye(4)
    mt[:3, 0], mt[:3, 1], mt[:3, 2], mt[:3, 3] = np.cross(n, z), n, z, q + n * .0020
    return mt
