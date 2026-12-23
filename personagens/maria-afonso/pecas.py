"""As peças da Maria, de dentro para fora: chama os módulos comuns com as medidas dela."""
import numpy as np

from comum import avental as AE, cabeca_pano as CP, corpo as C, malha as M, mechas as K, roupa as R
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
ZC, CY = 1.080, -.045                        # tira do avental, eixo do tronco
Z_BARRA, Z_BAIXO = .170, .150                # barra do vestido e o que aparece da saia de baixo
Z_AV, Z_PEITO = .500, 1.372                  # barra e alto do avental
Z1, Z2 = .790, .505                          # pivôs dos ossos da saia
RAIO_CABO = .015
X_ROLO, ALT_ROLO = .452, .060                # rolo da manga, 25 acima do cotovelo (x 477)
ZC_CAR = 1.180                               # furo do carimbo
PREGAS = (-.150, .020, .170)                 # onde nascem as três pregas de peso (x na tira)

# o corpo pronto com os alvos do design saiu magro e jovem; a primeira correção lia como homem. Aqui: forte e grande, com busto,
# cintura, quadril, ombro em queda, pescoço e queixo de mulher. Chave repetida vale sobre a do design
ALVOS = {"torso/measure-shoulder-dist-incr": 0., "torso/measure-shoulder-dist-decr": .20, "torso/torso-vshape-incr": 0., "torso/torso-scale-horiz-incr": .45, "torso/torso-scale-depth-incr": .40, "torso/measure-bust-circ-incr": .75, "torso/measure-waist-circ-decr": .30,
         "torso/measure-hips-circ-incr": .55, "hip/hip-scale-horiz-incr": .75, "stomach/stomach-tone-decr": .45, "buttocks/buttocks-volume-incr": .45,
         "neck/neck-scale-horiz-incr": 0., "neck/neck-scale-horiz-decr": .25, "neck/neck-scale-vert-decr": .25, "neck/neck-double-incr": .15, "head/head-age-incr": .42, "head/head-fat-incr": .30, "head/head-round": .40, "head/head-oval": .35,
         "chin/chin-width-incr": 0., "chin/chin-width-decr": .45, "chin/chin-height-decr": .20, "chin/chin-jaw-drop-decr": .45, "chin/chin-prominent-decr": .10, "cheek/l-cheek-volume-incr": .50, "cheek/r-cheek-volume-incr": .45,
         "mouth/mouth-laugh-lines-in": .30, "mouth/mouth-lowerlip-volume-incr": .55, "mouth/mouth-upperlip-volume-incr": .50, "mouth/mouth-scale-horiz-incr": .10, "nose/nose-scale-vert-decr": .40, "nose/nose-width2-incr": .15, "nose/nose-point-width-incr": .10,
         **{k.format(s): v for s in "lr" for k, v in {"arms/{}-upperarm-fat-incr": .55, "arms/{}-lowerarm-fat-incr": .35, "arms/{}-lowerarm-muscle-incr": .35, "legs/{}-upperleg-fat-incr": .45, "legs/{}-lowerleg-fat-incr": .40,
                                                     "eyes/{}-eye-bag-incr": .15, "eyes/{}-eye-scale-incr": .60}.items()}}
MACROS = {"cupsize": .90, "firmness": .45}


def ossos(c):
    pal = palma(c, "Right", RAIO_CABO)
    L = [("sec_arma", "RightHand", pal, pal + [-.10, 0, 0], (0, -1, 0)), ("sec_lenco", "Head", (0, .040, 1.575), (0, .075, 1.44), None), ("sec_carimbo", "Spine2", (0, -.110, 1.450), (0, -.20, 1.180), None)]
    for k, a, b, t in (("F", (0, -.185), (0, -.215), (0, -.255)), ("E", (.215, CY), (.245, CY), (.285, CY)), ("D", (-.215, CY), (-.245, CY), (-.285, CY)), ("T", (0, .110), (0, .145), (0, .170))):
        L += [(f"sec_saia_{k}1", "Hips", (*a, Z1), (*b, Z2), None), (f"sec_saia_{k}2", f"sec_saia_{k}1", (*b, Z2), (*t, Z_BARRA), None)]
    L.insert(5, ("sec_avental", "sec_saia_F1", (0, -.225, .750), (0, -.235, Z_AV), None))
    return L


NOMES = ["sec_arma", "sec_lenco", "sec_carimbo"] + [f"sec_saia_{k}{i}" for k in "FEDT" for i in "12"] + ["sec_avental"]
_cx = {"F": {"LeftUpLeg": .35, "RightUpLeg": .35, "Hips": .3}, "E": {"LeftUpLeg": .6, "Hips": .4}, "D": {"RightUpLeg": .6, "Hips": .4}, "T": {"LeftUpLeg": .25, "RightUpLeg": .25, "Hips": .5}}
VOLTA = {"sec_arma": {"RightHand": 1}, "sec_lenco": {"Head": 1}, "sec_carimbo": {"Spine2": 1}, "sec_avental": _cx["F"], **{f"sec_saia_{k}{i}": v for k, v in _cx.items() for i in "12"}}


def cores(p, k):
    d = p[k]
    return dict(base=lin(d["base"]), vale=lin(d["vale"]), crista=lin(d["crista"]), avesso=lin(d["avesso"]) if "avesso" in d else lin(d["vale"]) * .7)


def pesos_saia(c, V, avental=False):
    return CP.pesos_saia(c, V, CY, Z1, Z2, avental=(Z_AV, .250) if avental else None)


# ==========================================================================
def borda_lenco(V):
    """Reta e baixa na testa, sobe para passar atrás da orelha e desce à nuca."""
    y = V[:, 1]
    return np.interp(y, [-.155, -.115, -.075, -.045, -.022, -.008, .004, .020, .045], [1.7300, 1.7270, 1.7160, 1.7060, 1.6960, 1.6740, 1.6330, 1.5930, 1.5700]) - .10 * abs(V[:, 0]) * liso(-.09, -.12, y)


X_ORELHA = .0745


def borda_cabelo(V):
    """> 0 onde há cabelo: riscado ao meio, desce em massa pela têmpora, passa diante e por cima do alto da orelha e some na nuca."""
    y = V[:, 1]
    return V[:, 2] - np.interp(y, [-.150, -.128, -.112, -.100, -.090, -.078, -.066, -.054, -.040, -.022, -.004, .012, .030], [1.7060, 1.7020, 1.6920, 1.6780, 1.6620, 1.6440, 1.6330, 1.6270, 1.6240, 1.6160, 1.5800, 1.5420, 1.5300])


def gola_de(c):
    return CP.Gola(c, 1.468, 1.514, .017, .0040, .0016, -.024, colunas=26, lado=.014)


def sob_o_lenco(V):
    """O couro cabeludo coberto entra 7: na malha reduzida ele furava o pano."""
    k = .007 * liso(.008, .026, V[:, 2] - borda_lenco(V)) * (V[:, 2] > 1.56)
    V = V.copy()                                             # o alto da orelha fica por baixo do cabelo
    dx = np.maximum(abs(V[:, 0]) - (X_ORELHA - .004), 0) * liso(-.004, .004, borda_cabelo(V)) * (V[:, 2] > 1.58)
    V[:, 0] -= np.sign(V[:, 0]) * dx
    k = np.maximum(k, .0045 * liso(.003, .010, borda_cabelo(V)) * liso(-.060, -.085, V[:, 1]) * (V[:, 2] > 1.66))      # testa sob o cabelo riscado
    return V - unit(V - np.array([0, -.045, 1.640])) * k[:, None]


def pele(c, leve, gola):
    p = c.paleta["pele"]
    base, quei, clara, vale = (lin(p[k]) for k in ("base", "queimado", "sob_o_lenco", "vale"))
    cab, _ = C.cabeca(c, 770 if leve else 2350, 1.400, ajuste=lambda V: sob_o_lenco(gola.recuar(V)), esconder=lambda V: liso(.010, .03, V[:, 2] - borda_lenco(V)), orelha=.30 if leve else .45)
    alto = cab.V[:, 2] - borda_lenco(cab.V)
    ce = cab.centros()
    cab = cab.filtra(~(alto[np.maximum(cab.F, 0)] > .016).all(1))
    ce = cab.centros()
    fundo = gola.labio_z(ce) - gola.fundo - .012             # abaixo do fundo da gola não há pele: a roupa cobre
    gola.decote(ce)
    por_fora = np.hypot(ce[:, 0], ce[:, 1] - gola.cy) > np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi) - .002
    cab = cab.filtra((ce[:, 2] > fundo) & (abs(ce[:, 0]) < .115) & ~(por_fora & (ce[:, 2] < gola.labio_z(ce) + .010)))      # o trapézio sob o vestido não existe
    zb = 1.5880                                              # linha da boca
    if leve:
        for ct in M.contornos(cab):
            q = cab.V[ct]
            if len(ct) > 5 and abs(q[:, 2].mean() - zb) < .008 and np.ptp(q[:, 0]) > .02:
                cab.V[ct, 2] = zb + (q[:, 2] - zb) * .30
        M.tampar(cab, .13, .06, base, lambda q: abs(q[:, 2].mean() - zb) > .008 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base

    def tinta(P, _c):
        x, y, z = P.T
        n = len(x)
        t = lambda c_: np.tile(c_, (n, 1))  # noqa: E731
        g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731
        fr = liso(-.075, -.105, y)
        nariz = g(z, 1.622, .018) * liso(-.146, -.160, y)
        maca = g(z, 1.617, .020) * g(abs(x), .046, .022) * fr
        cor = M.mistura(t(base), t(quei), np.clip(.85 * nariz + .85 * maca + .25 * g(z, 1.552, .010) * g(x, 0, .02) * fr, 0, 1))
        cor = M.mistura(cor, t(clara), .5 * liso(1.692, 1.712, z))
        olho = g(z, 1.6530, .0130) * g(abs(x), .030, .019) * fr
        linha = g(z, 1.6615, .0020) * g(abs(x), .031, .015) * fr
        cilio = g(z, 1.6572, .0017) * g(abs(x), .0315, .0135) * fr
        olheira = g(z - .10 * (abs(x) - .03), 1.6395, .0030) * g(abs(x), .029, .013) * fr
        cor = cor * (1 - .26 * olho - .26 * linha - .66 * cilio - .14 * olheira)[:, None]
        riso = g(abs(x) - .0175 - .42 * (1.612 - z), 0, .0024) * liso(1.578, 1.588, z) * liso(1.616, 1.604, z) * fr
        cor = cor * (1 - np.where(x > 0, .24, .20) * riso)[:, None]
        lab = g(z, 1.5875, .0085) * g(x, 0, .0200) * liso(-.128, -.140, y)
        cor = M.mistura(cor, t(lin("#95523F")), .66 * lab)
        cor = cor * (1 - .62 * g(z, 1.5880 - .10 * np.maximum(abs(x) - .012, 0), .0011) * g(x, 0, .0220) * liso(-.12, -.133, y))[:, None]
        cor = cor * (1 - .18 * g(z, 1.5730, .0035) * g(x, 0, .013) * fr)[:, None]
        rugas = sum(g(z - .04 * abs(x), zz, .0011) for zz in (1.690, 1.700)) * g(x, 0, .034) * fr
        cor = cor * (1 - (.10 * rugas) - .28 * liso(1.560, 1.53, z) * liso(-.13, -.08, y))[:, None]
        pesc = liso(1.545, 1.51, z)
        cor = M.mistura(cor, t(vale), .25 * pesc * liso(-.02, -.07, y))
        orelha = liso(.068, .080, abs(x))
        return M.mistura(cor, t(quei), .30 * orelha)
    cab.tinta = tinta
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#A89C8A", "iris": "#4A3828", "pupila": "#0E0A08"})
    m, _ = C.mao_antebraco(c, "Left", 200 if leve else 850, .432)
    t = liso(.48, .66, m.V[:, 0])
    m.cor = M.mistura(np.tile(base, (len(m.V), 1)), np.tile(quei, (len(m.V), 1)), .25 + .40 * t)
    n = m.normais()
    nos = np.zeros(len(m.V))
    for d in ("Index", "Middle", "Ring", "Pinky"):
        for i in (1, 2, 3):
            nos += np.exp(-(np.linalg.norm(m.V - c.junta[f"LeftHand{d}{i}"], axis=1) / .010) ** 2)
    m.cor *= (1 - .18 * np.clip(nos, 0, 1) * (n[:, 2] > 0))[:, None]
    po, ru = lin(c.paleta["farinha"]["po"]), M.Ruido(9, .022, 3)

    def farinha(P, cor):                                     # seca nas costas da mão e no antebraço, até 60 do cotovelo
        k = liso(.50, .74, P[:, 0]) * np.clip(.45 + .75 * ru(P), 0, 1) * liso(-.02, .012, P[:, 2] - 1.434 + .010)
        return M.mistura(cor, np.tile(po, (len(P), 1)), .55 * k)
    m.tinta = farinha
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    return out


def pelos(c, leve):
    """25 de cabelo puxado para trás à mostra na testa, nas têmporas e na nuca."""
    p = c.paleta["cabelo"]
    b, pt, ra = lin(p["base"]), lin(p["ponta"]), lin(p["raiz"])

    a = c.alta.V.copy()                                      # a orelha encosta: o cabelo passa por cima do alto dela
    a[:, 0] = np.where(borda_cabelo(a) > -.006, np.sign(a[:, 0]) * np.minimum(abs(a[:, 0]), X_ORELHA), a[:, 0])
    campo = lambda V: np.minimum(borda_cabelo(V), borda_lenco(V) + .012 - V[:, 2])  # noqa: E731
    risca = lambda V: np.exp(-(V[:, 0] / .006) ** 2) * liso(-.09, -.12, V[:, 1])  # noqa: E731
    cal, alta = K.calota(c, campo, lambda V: .0055 + .0085 * liso(.030, .062, abs(V[:, 0])) * liso(1.715, 1.675, V[:, 2]) - .0040 * risca(V) + .0060 * np.exp(-((V[:, 1] + .002) / .020) ** 2 - ((V[:, 2] - 1.635) / .035) ** 2) * liso(.040, .058, abs(V[:, 0])), "cabelo", b, 110 if leve else 460, telha=(.012, .09, .5, .0022, 4), voltas=2, alisar=3, sombra=.40, V=a)
    f_ = np.cross(cal.V[cal.F[:, 1]] - cal.V[cal.F[:, 0]], cal.V[cal.F[:, 2]] - cal.V[cal.F[:, 0]])
    ce = cal.centros()
    cal = cal.filtra(~((abs(ce[:, 0]) > .055) & (ce[:, 2] < 1.645) & (f_[:, 0] * np.sign(ce[:, 0]) < 0)))      # a orelha encostada deixa pregas do avesso
    # atrás e por cima da orelha: cabelo escuro rente ao crânio, para o vão entre a massa e o lenço não mostrar a cabeça oca
    A = c.alta.copia()
    A.V = a
    dom = A.W[:, [c.i("Head"), c.i("Neck")]].sum(1) > .5
    fs = []
    for sx in (1, -1):
        ce = A.centros()
        f = A.filtra((ce[:, 0] * sx > .045) & (ce[:, 1] > -.062) & (ce[:, 1] < .034) & (ce[:, 2] > 1.598) & (ce[:, 2] < 1.690) & (A.sup == 0) & dom[np.maximum(A.F, 0)].all(1) & (borda_cabelo(ce) > -.004))
        n_ = np.cross(f.V[f.F[:, 1]] - f.V[f.F[:, 0]], f.V[f.F[:, 2]] - f.V[f.F[:, 0]])
        f = f.filtra(n_[:, 0] * sx > 0)
        f.V[:, 0] = sx * np.minimum(abs(f.V[:, 0]), .0705)
        f.UV[:] = 0
        f = M.reduzir(f, 14 if leve else 30, uv=False)
        fs.append(M.desdobrar(f, np.zeros(len(f.F), int)))
    fundo = M.juntar(fs, "cabelo_fundo")
    fundo.sup[:], fundo.cor[:] = M.sup_id("cabelo"), ra * .9
    ru = M.Ruido(5, .010, 2)

    def tinta(P, cor):                                       # fio para trás; um em seis cinza
        x, y, z = P.T
        lado = liso(.045, .065, abs(x))
        u = np.where(lado > .5, z * 1. + .55 * y, x)
        f = np.sin(u / .0021 * 2 * np.pi + 1.4 * ru(P))
        cz = np.sin(u / .0123 * 2 * np.pi + ru(P * 2)) > .80
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(ra, (len(P), 1)), .55 * (.5 - .5 * f))
        cor = M.mistura(cor, np.tile(pt * 1.25, (len(P), 1)), .75 * cz)
        return cor, .0006 * f
    cal.tinta = tinta
    # fios soltos: dois de cada lado, da têmpora ao maxilar
    chao = M.juntar([M.Malha(m.V, m.F, sup="?") for m in (alta, c.alta.filtra((c.peso("Head")[np.maximum(c.alta.F, 0)] > .5).all(1)))]).bvh()
    Q, D, L, G = [], [], [], []
    for sx, y0, z0, l_, w_ in ((1, -.106, 1.688, .118, .0095), (-1, -.103, 1.690, .100, .0090), (1, -.090, 1.665, .070, .0070), (-1, -.092, 1.668, .088, .0070))[: 2 if leve else 4]:
        Q.append(M.perto(chao, np.array([sx * .09, y0, z0]))[0]), D.append(np.array([sx * .10, -.02, -1.])), L.append(l_), G.append(w_ * (1.5 if leve else 1))
    sol = K.plantar(chao, Q, D, L, G, "cabelo", (b, b, pt), 3 if leve else 6, (.0015, .0050, .004), .40, .25, fecha=True, semente=5, giro=.2, onda=.006, massa=.8)
    so = K.sobrancelhas(c.parte("cabeca"), .0135, .0490, lambda u: 1.6745 + .0070 * np.sin(np.pi * (.12 + .68 * u)) - .0050 * u, .0050, (-.0012, .0), b * .9, 4 if leve else 9, y=-.24)
    o = {"cabelo": cal, "cabelo_fundo": fundo, "cabelo_solto": sol, "sobrancelha": so}
    for x in o.values():
        x.W = c.w(len(x.V), Head=1) if x is not cal else C.pesos_da_pele(c, x.V, 8)
    return o


def lenco(c, leve):
    p = c.paleta["linho"]
    co = cores(c.paleta, "linho")
    g = lambda V, c_, s_: np.exp(-(((V - np.array(c_)) / np.array(s_)) ** 2).sum(-1))  # noqa: E731
    volume = lambda V: .078 * g(V, (0, .060, 1.678), (.056, .050, .040)) + .007 + .004 * liso(1.70, 1.75, V[:, 2])  # noqa: E731
    NO = np.array([0, .030, 1.590])

    def tinta(P, _c):
        """Quatro rugas de tração que saem do nó e morrem acima da orelha; duas dobras na testa."""
        x, y, z = P.T
        h = np.zeros(len(x))
        d = P - NO
        r = np.linalg.norm(d, axis=1)
        for s in (1, -1):
            a = np.degrees(np.arctan2(d[:, 2], s * x + 1e-6))
            for k, (a0, w, f) in enumerate(((16, 6.5, 1.), (40, 7.5, .9), (66, 8.5, .7), (-6, 5., .8))):
                q = (a - a0 - 26 * (r - .05)) / w
                h += f * (np.exp(-q * q) - .8 * np.exp(-((q - 1.6) / .9) ** 2)) * liso(.015, .04, r) * liso(.17, .08, r) * (s * x > -.004)
        for zz, k in ((1.7415, .7),):
            q = z - zz - .9 * x * x
            h += k * liso(-.085, -.11, y) * (np.exp(-((q - .003) / .0032) ** 2) - 1.1 * np.exp(-((q + .0015) / .0020) ** 2))
        testa = liso(-.08, -.12, y) * liso(1.75, 1.73, z)
        cor = R._cor_prega(np.clip(h, -1, 1), co)
        return cor * (1 - .10 * testa)[:, None], .0042 * h
    ba, bo, alta, campo = CP.justo(c, borda_lenco, volume, "linho", co["base"], 220 if leve else 760, barra=.022, esp=.0030, n_barra=14 if leve else 30, folga=.006, dobras=1 if leve else 2, nome="lenco",
                                   peso=lambda V, b: .30 + .35 * b + .35 * liso(-.02, .02, V[:, 1]))
    # as rugas de tração também na malha, na cheia
    for m in (alta, ba):
        h = tinta(m.V, None)[1]
        m.V = m.V + m.normais(1) * np.clip(h, -.003, .004)[:, None] * (0 if leve else .8)
    ba.tinta = alta.tinta = tinta
    # nó de três voltas e duas pontas
    q, n, _ = M.perto(alta.bvh(), np.array([0, .12, 1.585]))
    no = q + np.array([0, .008, 0])
    ms = [AE.no_pano(no, (0, 1, .10), (0, 0, 1), (.062, .044, .032), "linho", co, leve=leve, nome="lenco_no")]
    return ba, bo, alta, campo, ms, no


def lenco_pontas(c, no, chao, leve):
    co = cores(c.paleta, "linho")
    ms = []
    for s, comp, dx, tw in ((1, .230, .052, .35), (-1, .190, -.060, -.25)):
        Q = AE.queda_de_ponta(no + [s * .012, .012, -.008], chao, comp, dx, folga=.007, n=5 if leve else 9, solta=.004)
        N = np.tile([s * .12, 1., .10], (len(Q), 1))
        ms.append(AE.fita_pano(Q, N, lambda t: .026 + .046 * float(liso(0, .45, t)) - .010 * float(liso(.9, 1, t)), "linho", co, esp=.0070 if leve else .0022, pregas=1 if leve else 2, fundo=lambda t: .010 - .003 * t, leve=leve, torce=tw))
    m = M.juntar(ms, "lenco_pontas")
    k = liso(.006, .055, no[2] - m.V[:, 2])
    W = c.w(len(m.V), Head=1 - k, sec_lenco=k)
    m.W = W
    m.angulo = 70.
    return m


# ==========================================================================
def roupa(c, leve, gola):
    p = c.paleta
    fa, cd, li = cores(p, "farinha"), cores(p, "codea"), cores(p, "linho")
    couro = lin(p["couro"]["base"])
    o, alto = {}, {}
    # ---- vestido, corpo: reto do ombro ao quadril ----
    X_OM = .255
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (ZC - .035), X_OM - abs(V[:, 0])), 1.56 - V[:, 2])  # noqa: E731

    def campo_v(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .135
        return np.minimum(dentro(V), np.where(perto, gola.decote(V, -.002), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    t = R.casca_pano(c, dentro, .008, "codea", cd["base"], voltas=30, campo=campo_v, nome="vestido_corpo")
    an = AE.Anel([t.filtra(abs(t.centros()[:, 0]) < .205)], ZC - .03, 1.42, CY, nz=36, nt=72)
    quadril = np.array([c.raio_h("tronco_pernas", np.full(72, z), an.th, (0, CY)) for z in (.90, .95, 1.0)])
    quadril = C.raio_convexo(an.th, np.nanmax(quadril, 0))
    an.R[0] = np.maximum(an.R[0], .12 * quadril + .88 * an.R[0])      # a cintura aparece, sem afundar
    an._fita().esticar(ZC - .03, 1.33)
    th, rr = np.arctan2(t.V[:, 0], -(t.V[:, 1] - CY)), np.hypot(t.V[:, 0], t.V[:, 1] - CY)
    k = liso(1.36, 1.30, t.V[:, 2]) * liso(.215, .19, abs(t.V[:, 0]))
    r2 = rr + np.maximum(an(th, t.V[:, 2]) - rr, 0) * k
    # a tira do avental aperta 10 e o pano franze 25 acima dela
    r2 = r2 - .015 * np.exp(-((t.V[:, 2] - ZC) / .018) ** 2) * (abs(t.V[:, 0]) < .23)
    r2 = r2 - .014 * liso(ZC - .002, ZC - .016, t.V[:, 2])      # por dentro da saia
    t.V[:, 0], t.V[:, 1] = np.sin(th) * r2, CY - np.cos(th) * r2

    def dobras(P, _c):
        """Ruga curta que sai da axila; o reto do corpo cai do peito e das espáduas em pregas moles; costura do ombro."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        h = np.zeros(len(x))
        for s in (1, -1):
            for w0, zz, dx, dz, w in ((1., 1.325, -.84, -.54, .010), (.8, 1.300, -.70, -.71, .010), (.6, 1.350, -.97, -.25, .009)):
                u, v = (s * x - .19) * dx + (z - zz) * dz, -(s * x - .19) * dz + (z - zz) * dx
                v = v + 1.3 * u * u
                h += w0 * (np.exp(-(v / w) ** 2) - .9 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.02, .02, u) * liso(.12, .03, u)
        f = a * 16 / (2 * np.pi) + .3 * np.sin(2 * a + 1) + .1 * np.sin(z * 17)
        i = np.floor(f)
        alt = ZC + .06 + .16 * np.abs(np.sin(i * 12.99 + 1) * 43758.5 % 1)
        h += 1.0 * (R.onda(f) - .72) * liso(alt, ZC + .01, z)
        lon = R.onda(a * 7 / (2 * np.pi) + .2) - .62           # queda larga nas costas
        h += .55 * lon * liso(60, 110, np.abs(np.degrees(a))) * liso(1.36, 1.22, z)
        cor = R._cor_prega(np.clip(h, -1, 1), cd)
        cor = cor * (1 + .13 * liso(1.42, 1.47, z) * liso(.09, .14, abs(x)))[:, None]
        so = np.exp(-((gola.decote(P, -.002) - .010) / .0017) ** 2) * (np.hypot(x, y - gola.cy) < .13)
        return cor * (1 - .30 * so)[:, None], .0048 * h - .0010 * so
    h = dobras(t.V, None)[1]
    t.V += t.normais(2) * (np.clip(h, -.004, .006) * 1.2 * liso(1.40, 1.30, t.V[:, 2]))[:, None]
    tl = M.reduzir(t, 455 if leve else 1600, .25 + .35 * liso(.14, .20, abs(t.V[:, 0])), uv=False)
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > -.03).astype(int))
    t.tinta = tl.tinta = dobras
    o["vestido_corpo"], alto["vestido"] = tl, t
    tb = t.bvh()
    bg = [k for k in M.contornos(t) if t.V[k][:, 2].mean() > 1.42 and abs(t.V[k][:, 0].mean()) < .05]
    Q = M.reamostrar(t.V[max(bg, key=len)], n=12 if leve else 28)
    nn = np.array([M.perto(tb, q)[1] for q in Q])
    gs = [M.varrer(Q, [(s * .004, -.0075), (-s * .0015, .0010), (s * .0010, .0030), (s * .0080, .0018)], nn, "codea", cd["base"], fechada=True, nome="vestido_gola") for s in (1, -1)]
    g = max(gs, key=lambda m: m.V[:, 2].max())
    g.cor = cd["base"] * np.tile([.45, .9, 1.15, 1.], len(Q))[:, None]
    g.W = AE.pesos_de(t, g.V, 4)
    o["vestido_gola"] = g
    o["camisa_gola"] = gola.malha("linho", li["base"], leve=leve)
    # ---- mangas e rolo ----
    for lado, s in (("Left", 1), ("Right", 2)):
        k = "ED"[s - 1]
        x1 = X_ROLO - ALT_ROLO + .012
        dob = [(.375, 1., .009, .004, .5 + s), (.352, 1., .0105, .006, 2.3 + s), (.325, .85, .012, .008, .4 * s), (.285, .6, .016, .012, 3.5 - s)]
        xs = np.array([.195, .225, .250, .272, .290, .305, .318, .330, .341, .352, .363, .374, .385, x1]) if not leve else np.array([.238, .258, .305, .352, x1])
        o["manga_" + k] = R.manga(c, lado, .195, x1, 8 if leve else 15, xs, lambda X: .010 + .005 * liso(.30, .355, X) - .003 * liso(.37, .395, X) - (.012 * liso(.253, .240, X) if leve else .003 * liso(.24, .20, X)), dob if not leve else dob[1:3], "codea", cd, s)
        if leve:
            R.costurar(tl, o["manga_" + k], 8, c.junta[lado + "Arm"])
        o["rolo_" + k] = M.juntar(R.rolo_manga(c, lado, X_ROLO, ALT_ROLO, .018, "linho", li, None, None, .0, 9 if leve else 14, leve, s), "rolo")
    # ---- saia do vestido: lisa na frente, dez pregas atrás e dos lados ----
    rq = AE.Anel(c.parte("tronco_pernas"), .10, 1.12, CY, nz=44, nt=72)
    rq.pendurar(1.10)
    calma = lambda a, t_: liso(50, 82, np.abs(np.degrees((np.asarray(a) + np.pi) % (2 * np.pi) - np.pi)))  # noqa: E731
    zb = lambda a: Z_BARRA + .004 * np.sin(3 * np.asarray(a)) + .003 * np.sin(7 * np.asarray(a) + 1)  # noqa: E731
    topo = lambda a: an(a, np.full(np.shape(a), ZC - .012)) - .006  # noqa: E731
    cfg = dict(n_pregas=14, semente=4, centro=(0, CY), irregular=.40, nasce=.30, expoente=.80, calma=calma)
    sa = R.Saia(ZC - .012, zb, topo, (.300, .215, -.045), fundo=.030, perna=lambda a, z: np.minimum(rq(a, np.maximum(z, .60)), .235), folga_perna=.020, **cfg)
    fo, de = R.malha_saia(sa, 2 if leve else 4, 5 if leve else 10, "codea", "codea__avesso", cd, dentro=.10, esp=.006 if leve else .003, nome="vestido_saia")

    def poeira(P, cor):
        z = P[:, 2]
        d = z - Z_BARRA
        cor = cor * (1 - .20 * np.exp(-((d - .0145) / .0016) ** 2))[:, None]
        return M.mistura(cor, np.tile(lin("#7A6A50"), (len(z), 1)), .30 * liso(.065, 0, d)), -.0008 * np.exp(-((d - .0145) / .0018) ** 2)
    fo.tinta = poeira
    for m in (fo, de):
        m.W = pesos_saia(c, m.V)
    o["vestido_saia"], o["saia_avesso"] = fo, de
    # só a barra da saia de baixo: 20 à vista, o resto escondido
    a0, b0 = sa.colunas(2)
    P_ = []
    for zz, dr in ((.225, .010), (Z_BAIXO, .0085), (Z_BAIXO, .0115), (.200, .013)):
        q, _ = sa(b0, np.full(len(b0), 1.))
        r = np.hypot(q[:, 0], q[:, 1] - CY) - dr
        P_.append(np.c_[np.sin(b0) * r, CY - np.cos(b0) * r, zz + .003 * np.sin(4 * b0)])
    m = M.grade(np.array(P_[:3] if leve else P_), "linho", np.array([.75, .95, .7, .5])[: 3 if leve else 4, None, None] * np.ones((3 if leve else 4, len(b0), 1)) * li["base"] * .92, fechada=True, nome="saia_de_baixo")
    if (m.normais()[: len(b0)] * np.c_[np.sin(b0), -np.cos(b0), 0 * b0]).sum() < 0:
        m.inverter()
    m.W = pesos_saia(c, m.V)
    o["saia_de_baixo"] = m
    # ---- avental: peito ----
    baixo = [t.filtra(abs(t.centros()[:, 0]) < .20), fo]
    ap = AE.Anel(baixo, ZC - .03, 1.40, CY, nz=36, nt=96)
    ap.esticar(ZC - .005, Z_PEITO)
    nl, nc = (6, 7) if leve else (10, 15)
    T, U = np.meshgrid(np.linspace(0, 1, nl), np.linspace(-1, 1, nc), indexing="ij")
    Z = Z_PEITO - .012 * (1 - U ** 2) * liso(.5, 0, T) + (ZC - .012 - Z_PEITO) * T      # o alto cede 12 no meio
    meia = np.interp(T, [0, .30, .75, 1], [.150, .190, .200, .185])
    A = ap.angulo(U * meia, Z)
    h = .010 * AE.prega_de_peso((U - .55 * liso(0, 1, T) + .05) * meia, .020) * liso(.0, .5, T) + .008 * AE.prega_de_peso((U + .62 - .25 * T) * meia, .018) * liso(.15, .6, T) * liso(1, .8, T)
    P_ = ap.ponto(A, Z, (.0130 + .008 * np.clip(abs(U) - .5, 0, 1) if leve else .0090) + h)
    peito = AE.folha(P_, CY, "farinha", fa, "farinha__avesso", fa["avesso"], esp=.0022, H=h / .010, beira=("farinha", fa["crista"]), lados="aed", labio=.004 if leve else .012, linhas=None, nome="avental_peito")
    # ---- avental: saia ----
    asa = AE.Anel([t.filtra(abs(t.centros()[:, 0]) < .20), fo], .40, ZC + .03, CY, nz=40, nt=120, largo=.06)
    asa.pendurar(ZC - .03).alisar(1)
    nl, nc = (7, 15) if leve else (16, 43)
    lim = np.radians(108)
    marcas = [np.arcsin(np.clip(x / float(asa(np.arcsin(x / .19), ZC - .05)), -.95, .95)) / lim for x in PREGAS]
    us = AE.colunas(nc, marcas + ([] if leve else [q + d for q in marcas for d in (-.085, .085)]))
    ts = np.r_[0, np.linspace(.05, 1, nl - 1)]
    T, U = np.meshgrid(ts, us, indexing="ij")
    barra = Z_AV + .004 * np.sin(U * 5 + 1) - .025 * liso(.45, 1, U) - .006 * liso(-.6, -1, U)
    Z = ZC + .004 + (barra - ZC - .004) * T
    A = U * lim * (1 - .06 * T)
    rente = AE.Anel([t.filtra(abs(t.centros()[:, 0]) < .20), fo], ZC - .045, ZC + .03, CY, nz=9, nt=120)
    justo = lambda a, z: np.max([rente(a, np.clip(z, ZC - .045, zz)) for zz in (ZC, ZC - .014, ZC - .028)], 0) + .0035  # noqa: E731
    r = asa(A, Z)
    r = r + (np.minimum(justo(A, Z), r) - r) * liso(.13, .0, T)      # na tira o pano encosta no vestido; dali abre
    h = np.zeros_like(T)
    for x0, am, inc in zip(PREGAS, (.9, 1., 1.), (-.010, .012, .010)):     # caem a prumo da tira, abrem e perdem metade antes da barra
        d = (A - np.arcsin(np.clip((x0 + inc * T) / r, -.95, .95))) * r
        h += .031 * am * AE.prega_de_peso(d, .011 + .021 * T) * liso(-.02, .14, T) * (1 - .15 * liso(.50, 1., T))
    h += .006 * (R.onda(A * 9 / (2 * np.pi) + .35) - .6) * liso(.35, 1, T) * liso(75, 100, np.abs(np.degrees(A)))
    fr = .0035 * (R.onda(A * 34 / (2 * np.pi) + .3 * np.sin(5 * A)) - .7) * liso(.10, .0, T)
    rt_ = r + (.007 + .007 * T if leve else .003) + .007 * liso(0, .12, T) + np.maximum(h, -.004) + fr
    passo_z = -np.diff(Z, axis=0, prepend=Z[:1])
    for i in range(1, len(rt_)):                             # pende: volta para dentro no máximo 1 mm a cada 100 de queda
        rt_[i] = np.maximum(rt_[i], rt_[i - 1] - .012 * passo_z[i])
    P_ = asa.ponto(A, Z, rt_ - asa(A, Z))
    lin_av = [2, 4, 6] if leve else [4, 8, 11, 13, 15]
    saia_av = AE.folha(P_, CY, "farinha", fa, "farinha__avesso", fa["avesso"], esp=.0024, H=np.clip(h / .024, -1, 1), beira=("farinha", fa["crista"]), lados="ebd", labio=.014, linhas=lin_av, salto=2, nome="avental_saia", sobra=.005 if leve else .001)
    alto["avental"] = M.juntar([saia_av[0], peito[0]])
    ru, ru2 = M.Ruido(17, .05, 3), M.Ruido(18, .012, 2)
    po, tomb = lin(p["farinha"]["po"]), fa["vale"]
    asb = lambda x, z: np.minimum(abs(abs(x) - 0), 9)  # noqa: E731
    del asb

    def no_avental(P, cor):
        """Franzido na tira, pesponto a 14 da beirada, pó mais denso na barriga e marca de mão na coxa direita."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        f = R.onda(a * 40 / (2 * np.pi) + .3 * np.sin(5 * a)) - .70
        k = f * (liso(ZC - .055, ZC - .012, z) * (z < ZC) + .7 * liso(ZC + .045, ZC + .012, z) * (z >= ZC))
        h = 1.2 * k
        cor = M.mistura(cor, np.tile(tomb, (len(x), 1)), np.clip(-h, 0, 1) * .8)
        zb_ = Z_AV + .004 * np.sin(a / lim * 5 + 1) - .025 * liso(.45, 1, a / lim) - .006 * liso(-.6, -1, a / lim)
        bd = np.minimum(z - zb_, (lim * .95 - abs(a)) * .22)
        bd = np.where(z > ZC, 9, bd)
        ps = np.exp(-((bd - .0145) / .0015) ** 2)
        cor = cor * (1 - .20 * ps - .10 * liso(.014, .009, bd))[:, None]
        g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731
        dens = .55 * g(z, .98, .10) * g(x, 0, .16) + .5 * g(z, ZC, .035) * g(x, 0, .2)
        mao = np.zeros(len(x))
        X, Z_ = x + .115, z - .790                             # palma e quatro dedos arrastados
        mao = np.maximum(mao, g(X, 0, .030) * g(Z_, 0, .032))
        for q, (dx, l_) in enumerate(((-.030, .050), (-.011, .062), (.009, .058), (.028, .046))):
            mao = np.maximum(mao, g(X - dx * (1 + .5 * (Z_ > .03)), 0, .0075) * liso(-.0, .02, Z_) * liso(.035 + l_, .020 + l_, Z_))
        mao = np.maximum(mao, g(X - .045 - .4 * (Z_ - .0), 0, .009) * liso(-.02, .0, Z_) * liso(.035, .02, Z_))
        d_ = np.clip(dens * (.55 + .7 * ru(P)) + .85 * mao * (.75 + .35 * ru2(P)) * (y < CY), 0, 1)
        return M.mistura(cor, np.tile(po, (len(x), 1)), .70 * d_), .0030 * k - .0008 * ps
    for m in (*peito, *saia_av):
        m.W = None
    ce = fo.centros()                                        # por baixo do avental o vestido não existe: nada para furar o pano claro
    ab_ = np.abs(np.degrees(np.arctan2(ce[:, 0], -(ce[:, 1] - CY))))
    alto["saia"] = fo
    o["vestido_saia"] = fo.filtra(~((ce[:, 2] > Z_AV + .080) & (ab_ < 82)))
    ce = tl.centros()
    o["vestido_corpo"] = tl.filtra(~((ce[:, 1] < CY) & (ce[:, 2] < Z_PEITO - .050) & (abs(ce[:, 0]) < np.interp(ce[:, 2], [1.09, 1.10, 1.28, 1.33], [.10, .120, .135, .105]))))
    P1, S1, A1 = M.juntar(peito, "avental_peito"), M.juntar(saia_av[:2], "avental_saia"), saia_av[2]
    A1.nome = "avental_avesso"
    P1.tinta = S1.tinta = A1.tinta = no_avental
    A1.W = pesos_saia(c, A1.V, True)
    P1.W = AE.pesos_de(t, P1.V, 10)
    S1.W = pesos_saia(c, S1.V, True)
    o["avental_peito"], o["avental_saia"], o["avental_avesso"] = P1, S1, A1
    # alça por trás do pescoço, por baixo da gola da nuca
    canto = [P_i for P_i in (ap.ponto(ap.angulo(np.array([s * .138]), np.array([Z_PEITO - .010])), np.array([Z_PEITO - .010]), .010)[0] for s in (1, -1))]
    guia = [canto[0], (.128, -.10, 1.44), (.112, -.045, 1.495), (.090, .005, 1.505), (.045, .035, 1.488), (0, .045, 1.478), (-.045, .035, 1.488), (-.090, .005, 1.505), (-.112, -.045, 1.495), (-.128, -.10, 1.44), canto[1]]
    Q, N = AE.assentar(guia, tb, .0100 if leve else .0045, 15 if leve else 27)
    Q[0], Q[-1] = canto
    al = AE.correia(Q, N, .022, .0024, "linho", li["base"], leve, sobre=tb, fundo=leve)
    al.W = AE.pesos_de(t, al.V, 8)
    # tira da cintura e laço
    tudo = AE.Anel([t.filtra(abs(t.centros()[:, 0]) < .2), fo, peito[0], saia_av[0]], ZC - .008, ZC + .012, CY, nz=5, nt=120)
    ti = R.cinto(lambda a, z: tudo(a, np.full(np.shape(a), ZC)) + (.0085 if leve else 0), ZC, .026, .0026, "linho", li["base"] * .97, 18 if leve else 36, (0, CY), ondula=.003, leve=leve)
    rt = float(tudo(np.pi, ZC))
    k0 = np.array([0, CY + rt + .012, ZC - .002])
    la = [ti, AE.no_pano(k0, (0, 1, 0), (0, 0, 1), (.036, .034, .026), "linho", li, voltas=1, leve=leve, nome="laco")]
    chao = M.juntar([M.Malha(m.V, m.F, sup="?") for m in (t, fo)]).bvh()
    for s, comp, dx in ((1, .240, .040), (-1, .190, -.050)):
        # alça do laço: sai do nó, abre e volta
        f = np.linspace(0, 1, 5 if leve else 8)
        L = np.array([k0 + [s * (.010 + .072 * np.sin(np.pi * q) ** .8), .004 + .016 * np.sin(np.pi * q) - .000, (.014 - .046 * q) - .030 * np.sin(np.pi * q)] for q in f])
        n_ = np.array([[s * .3 * np.cos(np.pi * q), np.sin(np.pi * q) * .6 + .3, np.cos(np.pi * q)] for q in f])
        la.append(AE.fita_pano(L, n_, lambda q: .016 + .010 * np.sin(np.pi * q), "linho", li, esp=.002, pregas=1, fundo=.001, leve=True))
        Q = AE.queda_de_ponta(k0 + [s * .008, .006, -.012], chao, comp, dx, folga=.006, n=4 if leve else 7, solta=.006)
        la.append(AE.fita_pano(Q, np.tile([s * .1, 1., .05], (len(Q), 1)), lambda q: .024, "linho", li, esp=.0050 if leve else .0022, pregas=1, fundo=.003, leve=True, torce=.35 * s))
    m = M.juntar(la, "avental_tira")
    m.W = C.so_tronco(c, C.pesos_da_pele(c, m.V, 40, c.peso("Spine", "Spine1", "Spine2", "Hips") > .6), .0)
    q = m.V[:, 2] < ZC - .05
    k = liso(ZC - .03, ZC - .10, m.V[:, 2])[:, None]
    m.W = np.where(q[:, None] | (k > 0), m.W * (1 - k) + pesos_saia(c, m.V) * k, m.W)
    o["avental_tira"], o["avental_alca"] = m, al
    # remendo na barriga, à direita, onde ela apoia o cabo
    a = np.radians(-30)
    P0 = asa.ponto(np.array([a]), np.array([.965]), .02)[0]
    rm, pt = R.remendo(saia_av[0], P0, (np.cos(a), np.sin(a), 0), (0, 0, 1), .120, .090, "farinha", lin(p["farinha"]["remendo"]), li["vale"] * .8, (3, 3) if leve else (6, 5), pontos=0 if leve else 5, relevo=.0050 if leve else .0030)
    rm.W = pesos_saia(c, rm.V, True)
    o["remendo"] = rm
    if pt is not None:
        pt.W = pesos_saia(c, pt.V, True)
        o["remendo_ponto"] = pt
    # ---- sapatos ----
    to = c.junta["LeftFoot"]
    vi = [((to[0], -.135, .040), (0, .95, .3), .006, .0015, .045)]
    b, balta = R.calcado(c, "Left", .095, .005, .005, "couro", couro, 80 if leve else 330, 30 if leve else 84, vincos=vi, boca=lambda V: np.interp(V[:, 1], [to[1] - .085, to[1] - .05, to[1], to[1] + .05], [.084, .094, .097, .100]), larg_sola=.003)
    b.cor = M.mistura(b.cor, np.tile(lin(p["couro"]["quina"]), (len(b.V), 1)), .6 * liso(-.17, -.215, b.V[:, 1]) * (b.V[:, 2] > .006))
    costura = lambda P, cor: M.mistura(cor, np.tile(po, (len(P), 1)), .45 * np.exp(-((P[:, 2] - .013) / .004) ** 2))  # noqa: E731
    b.tinta = costura
    o["sapato_E"], o["sapato_D"] = b, b.espelhar(c.ossos)
    me = R.calca(c, "Left", .34, .075, 6 if leve else 10, [.34, .20, .075] if leve else [.34, .25, .16, .11, .075], .004, "linho", dict(li, base=li["base"] * .75), [], 1, nome="meia")
    o["meia_E"], o["meia_D"] = me, me.espelhar(c.ossos)
    if not leve:
        bb = M.juntar([balta, me]).bvh()
        lp, ln = [], []
        for g in np.radians(np.linspace(-95, 95, 9)):
            e, d = np.array([to[0], to[1] - .050, .035]), np.array([np.sin(g), 0, np.cos(g)])
            r = M.mais_longe(bb, e, d, .12)
            lp.append(e + d * ((r if np.isfinite(r) else .035) + .0010))
            ln.append(d)
        T_ = M.juntar([M.varrer(np.array(lp), [(-.006, -.001), (-.005, .0022), (.005, .0022), (.006, -.001)], np.array(ln), "couro", lin(p["couro"]["vinco"]) * 1.6, tampas=False),
                       R.no(lp[6] + ln[6] * .004, ln[6], .0065, "couro", lin(p["couro"]["quina"]))], "tira")
        T_.W = C.pesos_da_pele(c, T_.V, 16)
        o["tira_E"], o["tira_D"] = T_, T_.espelhar(c.ossos)
    return o, alto


def recuo_sob_avental(V):
    """Quanto o vestido pode recuar: 35 mm escondido sob o avental, 8 à vista (senão a barra abre em sino)."""
    a = np.abs(np.degrees(np.arctan2(V[:, 0], -(V[:, 1] - CY))))
    return .008 + .027 * liso(Z_AV - .02, Z_AV + .03, V[:, 2]) * liso(104, 88, a)


def carimbo_lugar(c, altas, gola, leve=False):
    """Furo do carimbo 18 à frente do pano, e a volta do cordão medida por cima da roupa e por baixo da dobra da gola."""
    b = M.juntar([M.Malha(m.V, m.F, sup="?") for m in altas]).bvh()
    y = CY - M.mais_longe(b, (0, CY, ZC_CAR), (0, -1, 0), .5) - .0185
    o = np.array([0, y, ZC_CAR])
    guia = [(-.012, y + .012, ZC_CAR + .075), (-.050, -.16, 1.37), (-.072, -.125, 1.455), (-.092, -.060, 1.515), (-.088, .000, 1.530), (-.050, .045, 1.518), (0, .058, 1.512)]
    guia = guia + [(-x, y_, z) for x, y_, z in guia[-2::-1]]
    Q, _ = AE.assentar(guia, b, .0130 if leve else .0085, 19)
    if leve:                                                 # a leve só usa sete pontos: as cordas entre eles também têm de passar por fora
        k = np.linspace(0, len(Q) - 1, 7).round().astype(int)
        q, solto = Q[k], np.array([1, 1, 0, 0, 0, 1, 1.])    # só no peito: atrás o cordão continua por baixo da dobra da gola
        for _ in range(12):
            for i in (0, 1, 4, 5):
                for u in np.linspace(0, 1, 9):
                    x = q[i] * (1 - u) + q[i + 1] * u
                    ponto, n_, _d = M.perto(b, x)
                    f = .009 - (x - ponto).dot(n_)
                    if f > 0:
                        q[i] = q[i] + n_ * f * (1 - u) * solto[i]
                        q[i + 1] = q[i + 1] + n_ * f * u * solto[i + 1]
        Q[k] = q
    mt = np.eye(4)
    mt[:3, 3] = o
    return mt, [tuple((q - o) * 1000) for q in Q]
