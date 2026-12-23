"""As peças da Constança, de dentro para fora: chama os módulos comuns com as medidas dela."""
import numpy as np

from comum import corpo as C, malha as M, mechas as K, panos as N_, roupa as R
from comum.pose import palma
import props as PR

lin, liso, unit = M.lin, M.liso, M.unit
ZC, CY = 1.000, -.050                        # cinto, eixo do tronco
Z_BAIXO, Z_COS = .230, .860                  # barra e alto (escondido) da saia de baixo
RAIO_CABO = .0148
X_ROLO, ALT_ROLO = .372, .035                # rolo do vestido, 28 acima do cotovelo (x 400)
X_CAMISA = .512                              # fim da manga da camisa, meio do antebraço
PINOS = (58, -62)


def ossos(c):
    pal = palma(c, "Right", RAIO_CABO)
    L = [("sec_arma", "RightHand", pal, pal + [.10, 0, 0], (0, -1, 0)), ("sec_lenco", "Neck", (0, .040, 1.400), (0, .075, 1.235), None)]
    for k, a, b, t in (("F", (0, -.170, .720), (0, -.215, .470), (0, -.250, .230)), ("E", (.200, CY, .720), (.235, CY, .470), (.265, CY, .230)), ("D", (-.200, CY, .720), (-.235, CY, .470), (-.265, CY, .230)), ("T", (0, .090, .720), (0, .125, .470), (0, .150, .230))):
        L += [(f"sec_saia_{k}1", "Hips", a, b, None), (f"sec_saia_{k}2", f"sec_saia_{k}1", b, t, None)]
    return L


NOMES = ["sec_arma", "sec_lenco"] + [f"sec_saia_{k}{i}" for k in "FEDT" for i in "12"]
_cx = {"F": {"LeftUpLeg": .35, "RightUpLeg": .35, "Hips": .3}, "E": {"LeftUpLeg": .6, "Hips": .4}, "D": {"RightUpLeg": .6, "Hips": .4}, "T": {"LeftUpLeg": .25, "RightUpLeg": .25, "Hips": .5}}
VOLTA = {"sec_arma": {"RightHand": 1}, "sec_lenco": {"Neck": 1}, **{f"sec_saia_{k}{i}": v for k, v in _cx.items() for i in "12"}}


def cores(p, k):
    d = p[k]
    b = lin(d["base"]) * (.90 if k == "ruivo" else 1)
    return dict(base=b, vale=lin(d.get("vale", d.get("dobra", d["base"]))), crista=lin(d["crista"]) if "crista" in d else np.clip(b * 1.16, 0, 1), avesso=lin(d["avesso"]) if "avesso" in d else b * .45)


def pesos_saia(c, V, lados=.40, coxa=.90):
    """Quadril e parte da coxa até z ~680; daí para baixo, 4 painéis de 2 ossos."""
    x, y, z = V.T
    th = np.arctan2(x, -(y - CY))
    ab = np.abs(np.degrees(th))
    fr, tr = liso(100, 62, ab), liso(105, 145, ab)            # o painel da frente cobre as duas coxas
    la = 1 - fr - tr
    lados = lados + .30 * liso(.86, .74, z)                  # abaixo do gomo o lado também acompanha a coxa
    coxa = lados + (coxa - lados) * fr                       # as duas saias iguais na frente; nos gomos, menos
    t1 = liso(.74, .60, z) * (1 - fr) + liso(.66, .48, z) * fr      # na frente o pano vai com a coxa até o joelho; dali cai
    t2 = liso(.565, .375, z)
    cx = coxa * liso(.90, .74, z) * (1 - .55 * tr)
    cx = np.where(z < .74, cx * (1 - liso(.74, .60, z)) + (1 - t1) * liso(.74, .60, z), cx)
    cx = np.minimum(cx, 1 - t1)
    e_ = liso(-.085, .085, x)
    w = dict(F=fr, T=tr, E=la * (x > 0), D=la * (x <= 0))
    k = {}
    for a, b in w.items():
        k[f"sec_saia_{a}1"], k[f"sec_saia_{a}2"] = t1 * (1 - t2) * b, t1 * t2 * b
    return c.w(len(V), Hips=1 - t1 - cx, LeftUpLeg=cx * e_, RightUpLeg=cx * (1 - e_), **k)


# ==========================================================================
def rosto(V):
    """Abertura do lenço: oval do meio da testa até sob o queixo; > 0 dentro (m)."""
    x, y, z = V.T
    a = np.interp(z, [1.40, 1.43, 1.47, 1.51, 1.55, 1.57], [.030, .044, .0535, .0575, .0545, .050])
    f = np.minimum(a - abs(x + .001), np.minimum(1.5665 - .06 * abs(x) - z, z - 1.4085 - 2.6 * x * x))
    return np.where(y < -.052, f, -.03)


def pele(c, leve, campo_l):
    p = c.paleta["pele"]
    base, quei, clara = (lin(p[k]) for k in ("base", "queimado", "sob_o_lenco"))
    cab, _ = C.cabeca(c, 596 if leve else 1900, 1.335, esconder=lambda V: liso(.004, .02, campo_l(V)) * liso(1.375, 1.40, V[:, 2]))
    cb = campo_l(cab.V)
    cab = cab.filtra(~((cb[np.maximum(cab.F, 0)] > .010).all(1) & (cab.centros()[:, 2] > 1.392)))
    ce = cab.centros()
    cab = cab.filtra(~((abs(ce[:, 0]) > .066) & (ce[:, 2] < 1.40)))      # ombro nu: o vestido cobre, e na leve ele furava o pano
    if leve:                                                 # a redução abria a boca num losango preto: lábios juntos e fundo fechado
        for ct in M.contornos(cab):
            q = cab.V[ct]
            if len(ct) > 7 and abs(q[:, 2].mean() - 1.4605) < .004 and np.ptp(q[:, 0]) > .03:
                cab.V[ct, 2] = 1.4605 + (q[:, 2] - 1.4605) * .30
        M.tampar(cab, .13, .06, base, lambda q: abs(q[:, 2].mean() - 1.4605) > .004 or np.ptp(q[:, 0]) < .03)
    cab.cor[:] = base

    def tinta(P, _c):
        x, y, z = P.T
        g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731
        fr = liso(-.09, -.12, y)
        nariz = g(z, 1.488, .020) * liso(-.146, -.160, y)
        maca = g(z, 1.482, .019) * g(abs(x), .040, .019) * fr
        cor = M.mistura(np.tile(base, (len(x), 1)), np.tile(quei, (len(x), 1)), np.clip(.8 * nariz + .75 * maca, 0, 1))
        cor = M.mistura(cor, np.tile(clara, (len(x), 1)), .8 * liso(1.546, 1.562, z))
        orb = g(z, 1.5245, .0120) * g(abs(x), .030, .018) * fr
        linha = g(z, 1.5325, .0020) * g(abs(x), .030, .013) * fr
        cilio = g(z, 1.5275, .0017) * g(abs(x), .0305, .013) * fr
        cor = cor * (1 - .28 * orb - .26 * linha - .58 * cilio)[:, None]
        lab = g(z, 1.4515, .0062) * g(x, 0, .0195) * liso(-.128, -.140, y)
        cor = M.mistura(cor, np.tile(lin("#93513F"), (len(x), 1)), .72 * lab)
        cor = cor * (1 - .60 * g(z, 1.4525, .0010) * g(x, 0, .0215) * liso(-.125, -.138, y))[:, None]
        cor = cor * (1 - .16 * g(z, 1.4395, .003) * g(x, 0, .012) * fr)[:, None]
        cabelo = liso(.004, -.004, rosto(P) - .0035) * liso(1.50, 1.52, z) * (y < -.05)       # cabelo que some sob o lenço
        return M.mistura(cor, np.tile(lin("#4A2F20") * .7, (len(x), 1)), .85 * np.clip(cabelo, 0, 1))
    cab.tinta = tinta
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#B8AC9B", "iris": "#6E5436", "pupila": "#120D0A"})
    m, _ = C.mao_antebraco(c, "Left", 200 if leve else 780, .470)
    t = liso(.48, .62, m.V[:, 0])
    m.cor = M.mistura(np.tile(base, (len(m.V), 1)), np.tile(quei, (len(m.V), 1)), .30 + .40 * t)
    n = m.normais()
    nos = np.zeros(len(m.V))
    for d in ("Index", "Middle", "Ring", "Pinky"):
        for i in (1, 2, 3):
            nos += np.exp(-(np.linalg.norm(m.V - c.junta[f"LeftHand{d}{i}"], axis=1) / .010) ** 2)
    m.cor *= (1 - .18 * np.clip(nos, 0, 1) * (n[:, 2] > 0))[:, None]
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    return out


def pelos(c, leve):
    p = c.paleta["cabelo"]
    b, pt = lin(p["base"]) * .85, lin(p["ponta"]) * .85
    chao = c.parte("cabeca")
    Q, D, L, W = [], [], [], []
    for s in (1, -1):                                        # têmporas: madeixa larga, que sai do lenço e volta para trás da face
        for i, (x, y, z, dx, l_, w) in enumerate(((.0355, -.122, 1.566, -.02, .052, .014), (.0410, -.116, 1.553, -.12, .050, .011))[: 1 if leve else 2]):
            Q.append(np.array([s * x, y, z]))
            D.append(np.array([s * dx, .16, -1.]))
            L.append(l_ * (1 if s > 0 else .86))
            W.append(w)
    m = K.plantar(chao, Q, D, L, W, "cabelo", (b * .8, b, pt * .9), 3 if leve else 5, (.0010, .0032, .000), .0, .16, semente=3, giro=.0, onda=.003, massa=.9)
    sol = K.plantar(chao, [np.array([.0500, -.108, 1.545])], [np.array([.02, .10, -1.])], [.060], [.0085], "cabelo", (b, b, pt * 1.1), 3 if leve else 6, (.0012, .0030, .0006), .06, .22, semente=5, giro=.1, onda=.003)
    so = K.sobrancelhas(chao, .0125, .0470, lambda u: 1.5385 + .0052 * np.sin(np.pi * (.12 + .74 * u)) - .0040 * u, .0052, (0., .0015), b * .85, 4 if leve else 9)
    o = {"cabelo": M.juntar([m, sol], "cabelo"), "sobrancelha": so}
    for x in o.values():
        x.W = c.w(len(x.V), Head=1)
    return o


def cabeca_de_pano(c, leve):
    p = c.paleta["linho"]
    li, do = lin(p["base"]), lin(p["dobra"])
    vol = lambda V: .017 * liso(-.075, .0, V[:, 1]) * liso(1.42, 1.47, V[:, 2]) * liso(1.625, 1.56, V[:, 2]) + .003 * liso(1.54, 1.60, V[:, 2])  # noqa: E731
    baixo = lambda V: np.interp(V[:, 1], [-.12, -.06, .02], [1.366, 1.366, 1.376])  # noqa: E731

    def tinta(P, _c):
        """2 dobras na testa, rugas que descem da têmpora e apertam sob o queixo, uma volta por cima da outra."""
        x, y, z = P.T
        ax = abs(x)
        fr = liso(-.06, -.09, y)
        h = np.zeros(len(x))
        for zz, k in ((1.5760, .8), (1.5865, 1.)):
            q = z - zz - .10 * x * (1 if k == 1. else -.6) - .8 * x * x
            h += fr * k * (np.exp(-((q - .003) / .0032) ** 2) - 1.2 * np.exp(-((q + .0015) / .0018) ** 2))
        lado = liso(.040, .055, ax) * liso(1.56, 1.53, z) * liso(1.39, 1.42, z)
        f = (y * .95 + (z - 1.47) * .42 + .006 * np.sin(z * 60)) / .024
        h += lado * .8 * (R.onda(f + .35 * np.sin(z * 31 + y * 20)) - .72) * (.55 + .45 * np.sin(f * 1.7)) * liso(.02, -.03, y)
        pesc = liso(1.425, 1.405, z)
        f2 = (z + .55 * x * np.where(y < -.03, 1, 0) + .3 * y) / .017
        h += pesc * .75 * (R.onda(f2 * .62 + .35 * np.sin(x * 33 + 1)) - .70)
        tras = liso(-.01, .02, y) * liso(1.52, 1.44, z)       # atrás as rugas juntam para a nuca
        h += tras * 1.0 * (R.onda(np.arctan2(x, .10 + (1.56 - z) * .6) * 5.5) - .72)
        cor = R._cor_prega(np.clip(h, -1, 1), dict(base=li, vale=do * .75, crista=np.clip(li * 1.08, 0, 1)))
        return cor, .0024 * h
    ba, bo, alta, campo = N_.lenco(c, rosto, baixo, vol, "linho", li, do, 230 if leve else 740, 88 if leve else 260, 1.5665, tinta_extra=tinta, repuxa=lambda V: liso(.045, .062, abs(V[:, 0])) * liso(1.445, 1.475, V[:, 2]) * liso(1.575, 1.545, V[:, 2]) * liso(-.10, -.075, V[:, 1]), passo=.030 if leve else .016)
    return ba, bo, alta, campo


def chapeu_lugar(lenco_alta):
    """Enfia a copa no lenço até a borda ficar logo acima da dobra da testa (52 mm abaixo do alto do pano) ou até o
    pano encostar na palha, o que vier antes. Tomba 3 graus para trás."""
    V = lenco_alta.V
    a = np.radians(3.)
    Rx = np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]])       # frente sobe
    A, B_, H = PR.COPA_A / 1000 - .0035, PR.COPA_B / 1000 - .0035, PR.COPA_H / 1000 - .0045
    melhor = None
    for z in np.arange(V[:, 2].max() - .052, 1.622, .002):
        for y in np.arange(-.075, -.030, .002):
            q = (V - np.array([0, y, z])) @ Rx
            q = q[q[:, 2] > -.002]
            k = np.interp(q[:, 2], [0, .022, .047, .0575, .0655], [1.0, .985, .965, .90, .55])
            f = np.where(q[:, 2] > H, 9., np.hypot(q[:, 0] / A, q[:, 1] / B_) / k).max()
            if f < 1.0 and (melhor is None or f < melhor[2]):
                melhor = (z, y, f)
        if melhor:
            break
    z, y, f = melhor
    print("chapéu enfiado", round((V[:, 2].max() - z) * 1000), "mm; aperto", round(f, 3))
    mt = np.eye(4)
    mt[:3, :3], mt[:3, 3] = Rx, (0, y, z)
    return mt


def cordao(lenco_alta, borda, mt, corpo):
    """Volta do cordão medida por cima do lenço: plano que passa na copa e sob o queixo. Pontos em mm, no chapéu."""
    b = M.juntar([lenco_alta, borda, corpo.alta.filtra(corpo.alta.W[corpo.alta.F[:, 0], corpo.i("Head")] > .5)]).bvh()
    ce = np.array([0, -.075, 1.49])
    baixo = unit(np.array([0, -.022, -.10]))                  # do meio da cabeça para baixo do queixo
    inv = np.linalg.inv(mt)
    q = []
    for g in np.linspace(-118, 118, 21):
        g = np.radians(g)
        d = np.array([np.sin(g), 0, 0]) + baixo * np.cos(g)
        r = M.mais_longe(b, ce, d, .2)
        q.append(ce + d * ((r if np.isfinite(r) else .08) + .0030))
    q = np.array(q)
    q[0], q[-1] = [(mt @ np.r_[s * (PR.COPA_A / 1000 - .005), -.004, .002, 1])[:3] for s in (-1, 1)]
    return [tuple((inv @ np.r_[x, 1])[:3] * 1000) for x in q]


# ==========================================================================
def roupa(c, leve):
    p = c.paleta
    ru, av, li, co = cores(p, "ruivo"), cores(p, "aveia"), lin(p["linho"]["base"]), lin(p["couro"]["base"])
    cl = cores(p, "linho")
    o = {}
    # ---- vestido, corpo ----
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (ZC - .03), .205 - abs(V[:, 0])), 1.46 - V[:, 2])  # noqa: E731

    def campo_v(V):
        return np.minimum(dentro(V), np.interp(V[:, 1], [-.09, -.02, .03], [1.352, 1.364, 1.374]) - V[:, 2])
    t = R.casca_pano(c, dentro, .0075, "ruivo", ru["base"], voltas=26, campo=campo_v, nome="vestido_corpo")

    def dobras(P, _c):
        """Franzido que nasce no cinto e morre em alturas diferentes; rugas curtas que saem da axila; costura da gola."""
        x, y, z = P.T
        th = np.arctan2(x, -(y - CY))
        f = th * 24 / (2 * np.pi) + .25 * np.sin(3 * th + 2) + .10 * np.sin(z * 23 + 2 * th)
        i = np.floor(f)
        alto = ZC + .050 + .15 * np.abs(np.sin(i * 12.9898 + 1) * 43758.5453 % 1) + .03 * (np.abs(np.sin(th)) > .8)
        h = 1.3 * (R.onda(f) - .72) * liso(alto, ZC + .008, z)
        for s, a, zz, dx, dz, w in ((1, 1., 1.262, -.86, -.50, .0085), (-1, 1., 1.257, -.80, -.60, .009), (1, .8, 1.245, -.72, -.69, .008), (-1, .8, 1.240, -.92, -.38, .008), (1, .6, 1.285, -.98, -.18, .008), (-1, .5, 1.282, -.97, -.24, .008)):
            u, v = (s * x - .150) * dx + (z - zz) * dz, -(s * x - .150) * dz + (z - zz) * dx
            v = v + 1.2 * u * u
            h += a * (np.exp(-(v / w) ** 2) - .95 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.02, .02, u) * liso(.13, .03, u)
        g = np.interp(y, [-.09, -.02, .03], [1.352, 1.364, 1.374]) - z
        cor = R._cor_prega(np.clip(h * 1.15, -1, 1), ru)
        ps = np.exp(-((g - .012) / .0018) ** 2)
        cor = cor * (1 - .30 * ps)[:, None] * (1 + .16 * liso(1.31, 1.35, z) * liso(.06, .11, abs(x)))[:, None]
        return cor, .0050 * h - .0010 * ps
    tb = t.bvh()
    a_ = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    rc = np.array([[M.mais_longe(tb, (0, CY, z), (np.sin(a), -np.cos(a), 0), .4) for a in a_] for z in (ZC - .010, ZC + .010)])
    rc = np.nanmax(rc, 0)
    rc = C.raio_convexo(a_, np.where(np.isfinite(rc), rc, np.nanmedian(rc)))
    raio_c = lambda a: np.interp(np.asarray(a) % (2 * np.pi), np.r_[a_, 2 * np.pi], np.r_[rc, rc[0]])  # noqa: E731
    # o cinto junta o pano: na linha dele o vestido encosta na volta inteira, sem vão atrás
    th, rr = np.arctan2(t.V[:, 0], -(t.V[:, 1] - CY)), np.hypot(t.V[:, 0], t.V[:, 1] - CY)
    k = liso(ZC + .055, ZC + .008, t.V[:, 2])
    r2 = rr + np.maximum(raio_c(th) + .0035 - rr, 0) * k
    t.V[:, 0], t.V[:, 1] = np.sin(th) * r2, CY - np.cos(th) * r2
    tl = M.reduzir(t, 256 if leve else 880, .5 * liso(.10, .16, abs(t.V[:, 0])) if leve else None, uv=False)
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > -.03).astype(int))
    t.tinta = tl.tinta = dobras
    o["vestido_corpo"] = tl
    bg = [k for k in M.contornos(t) if t.V[k][:, 2].mean() > 1.33]
    if bg:                                                   # beirada da gola do vestido
        Q = M.reamostrar(t.V[max(bg, key=len)], n=9 if leve else 26)
        nn = np.array([M.perto(t.bvh(), q)[1] for q in Q])
        g = M.varrer(Q, [(0, -.004), (-.0015, .0010), (.0010, .0028), (.0070, .0018)], nn, "ruivo", ru["base"], fechada=True, nome="vestido_gola")
        g2 = M.varrer(Q, [(0, -.004), (.0015, .0010), (-.0010, .0028), (-.0070, .0018)], nn, "ruivo", ru["base"], fechada=True, nome="vestido_gola")
        g = max((g, g2), key=lambda m: m.V[:, 2].max())
        g.cor = ru["base"] * np.tile([.5, .9, 1.15, 1.], len(Q))[:, None]
        g.W = C.pesos_da_pele(c, g.V, 12)
        o["vestido_gola"] = g
    o["camisa_gola"] = R.gola(c, 1.350, 1.374, .015, .0035, .0015, "linho", li, 7 if leve else 20, fenda=.006, cy=-.028, desce=.007 if leve else .026)
    # ---- mangas: vestido, rolo, camisa e punho dobrado ----
    for lado, s in (("Left", 1), ("Right", 2)):
        k = "ED"[s - 1]
        x1 = X_ROLO - ALT_ROLO + .008
        dob = [(.325, .9, .009, .004, .6 + s), (.302, 1., .0105, .006, 2.4 + s), (.276, .75, .012, .008, .3 * s), (.240, .55, .015, .010, 3.6 - s)]
        xs = np.array([.145, .175, .20, .222, .238, .252, .265, .277, .289, .300, .311, .322, .333, x1]) if not leve else np.array([.188, .205, .258, .305, x1])
        o["manga_" + k] = R.manga(c, lado, .145, x1, 8 if leve else 15, xs, lambda X: .009 + .004 * liso(.26, .31, X) - .003 * liso(.32, .345, X) - (.012 * liso(.203, .190, X) if leve else .003 * liso(.19, .15, X)), dob if not leve else dob[1:3], "ruivo", ru, s)
        if leve:
            R.costurar(tl, o["manga_" + k], 8, c.junta[lado + "Arm"])
        o["rolo_" + k] = M.juntar(R.rolo_manga(c, lado, X_ROLO, ALT_ROLO, .014, "ruivo", ru, None, None, .0, 8 if leve else 13, leve, s), "rolo")
        x2 = X_CAMISA - .025
        dc = [(.412, 1., .011, .005, 1.2 + s), (.440, .8, .011, -.006, 3.8 + s), (.468, .9, .010, .005, .2 + s)]
        xc = np.array([.352, .372, .385, .398, .410, .422, .434, .446, .458, .470, x2]) if not leve else np.array([.355, .40, .44, x2])
        o["camisa_" + k] = R.manga(c, lado, .352, x2, 8 if leve else 14, xc, lambda X: .007 + .006 * liso(.37, .42, X) - .004 * liso(.465, .49, X), dc if not leve else dc[:1], "linho", cl, s + 4)
        pu = R.rolo_manga(c, lado, X_CAMISA, .025, .0085, "linho", cl, None, None, .0, 8 if leve else 13, True, s + 6)
        o["punho_" + k] = M.juntar(pu, "punho")
        o["punho_" + k].W = C.pesos_da_pele(c, o["punho_" + k].V, 16)
    # ---- saia de baixo ----
    rq = C.Raios(c, ["tronco_pernas"], .16, 1.06, (0, CY), 34)
    zs_ = np.linspace(.16, 1.06, 60)
    th_ = np.linspace(0, 2 * np.pi, 73)
    G = rq(*np.meshgrid(th_, zs_))
    G = np.maximum.accumulate(G[::-1], 0)[::-1]               # pendura do ponto mais largo: não volta para dentro
    from scipy.interpolate import RegularGridInterpolator
    fi = RegularGridInterpolator((zs_, th_), G, bounds_error=False, fill_value=None)
    quad = lambda a, z: fi(np.stack(np.broadcast_arrays(np.clip(z, .16, 1.06), np.asarray(a, float) % (2 * np.pi)), -1))  # noqa: E731
    sb = R.Saia(Z_COS, lambda a: Z_BAIXO + .005 * np.sin(3 * np.asarray(a)) + .004 * np.sin(7 * np.asarray(a) + 1), lambda a: quad(a, np.full(np.shape(a), Z_COS)) + .012, (.252, .178, -.036), 12, .024, semente=6, centro=(0, CY),
                perna=lambda a, z: np.minimum(quad(a, np.maximum(z, .70)), .215), folga_perna=.024 if leve else .013, irregular=.45, nasce=.16, expoente=.75)
    fo, de = R.malha_saia(sb, 2 if leve else 3, 5 if leve else 9, "aveia", "aveia__avesso", av, dentro=.13 if leve else .16, esp=.007 if leve else .003, nome="saia_de_baixo")

    def tomada(P, cor):
        """Prega costurada a 90 da barra (encurtaram a saia), poeira na barra."""
        z = P[:, 2]
        d = z - (Z_BAIXO + .090) - .0015 * np.sin(np.arctan2(P[:, 0], P[:, 1]) * 9)
        h = liso(-.004, .001, d) * liso(.016, .010, d)
        cor = cor * (1 - .42 * np.exp(-((d + .004) / .0035) ** 2) + .10 * h - .22 * np.exp(-((d - .0135) / .0015) ** 2))[:, None]
        cor = M.mistura(cor, np.tile(lin("#7A6A50"), (len(z), 1)), .28 * liso(Z_BAIXO + .07, Z_BAIXO, z))
        return cor, .0030 * h
    fo.tinta = tomada
    for m in (fo, de):
        m.W = pesos_saia(c, m.V)
    o["saia_de_baixo"], o["saia_avesso"] = fo, de
    # raio de fora da saia de baixo, com ponte entre as pregas
    tt = np.linspace(0, 1, 40)
    TT, AA = np.meshgrid(tt, np.linspace(0, 2 * np.pi, 97), indexing="ij")
    Pb, _ = sb(AA, TT)
    rb = np.hypot(Pb[..., 0], Pb[..., 1] - CY)
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    rb = uniform_filter1d(maximum_filter1d(rb[:, :-1], 7, axis=1, mode="wrap"), 7, axis=1, mode="wrap")
    rb = np.c_[rb, rb[:, 0]]
    zz = Z_COS + (Z_BAIXO - Z_COS) * tt
    fb = RegularGridInterpolator((zz[::-1], np.linspace(0, 2 * np.pi, 97)), rb[::-1], bounds_error=False, fill_value=None)

    def base(a, z):
        a, z = np.broadcast_arrays(np.asarray(a, float) % (2 * np.pi), np.asarray(z, float))
        r = fb(np.stack([np.clip(z, Z_BAIXO, Z_COS), a], -1))
        return np.where(z > Z_COS, np.maximum(quad(a, z) + .012, 0) * liso(Z_COS, ZC, z) + r * (1 - liso(Z_COS, ZC, z)), r)
    # ---- saia presa ----
    sp = N_.Apanhada(c, ZC, CY, raio_c, base, PINOS)
    pr, pa, palta = sp.malha(450 if leve else 2200, "ruivo", "ruivo__avesso", ru)
    ce = fo.centros()                                        # por baixo da saia presa a de baixo não existe: nada para furar
    tc = np.arctan2(ce[:, 0], -(ce[:, 1] - CY))
    o["saia_de_baixo"] = fo.filtra(ce[:, 2] < np.max([sp.zb(tc + k) for k in (-.3, -.15, 0, .15, .3)], 0) + .070)
    for m in (pr, pa, palta):
        m.W = pesos_saia(c, m.V)
    n_ = len(pa.V) // 3                                      # a faixa de dentro anda dura com a barra: quando o painel dobra ela fica para dentro
    k = liso(2.60, 2.85, np.abs(np.arctan2(pa.V[:n_, 0], -(pa.V[:n_, 1] - CY))))[:, None]
    for i, a in ((1, 1.), (2, .75)):                         # só na ponta de trás, onde o painel dobra mais
        pa.W[i * n_: (i + 1) * n_] = (1 - a * k) * pa.W[i * n_: (i + 1) * n_] + a * k * pa.W[:n_]
    ab = []
    for k, (g, tor) in enumerate(((PINOS[0], 4), (PINOS[1], -7))):
        m = sp.aba(g, "ruivo", "ruivo__avesso", ru, comp=.090 if k == 0 else .098, linhas=2 if leve else 4, cols=7 if leve else 17, pregas=3 if leve else 5, torto=tor, semente=k + 2)
        m.ilha += 10 * k
        ab.append(m)
    ab = M.juntar(ab, "saia_aba")
    ab.W = pesos_saia(c, ab.V)
    o["saia_presa"], o["presa_avesso"], o["saia_aba"] = pr, pa, ab
    a = np.radians(-151)
    P0, _ = sp(np.array([a]), np.array([.62]))
    rm, pt = R.remendo(pr, P0[0], (np.cos(a), np.sin(a), 0), (0, 0, 1), .085, .110, "ruivo", lin(p["ruivo"]["remendo"]), li, (3, 3) if leve else (5, 6), pontos=0 if leve else 5, relevo=.0045)
    rm.W = pesos_saia(c, rm.V)
    o["remendo"] = rm
    if pt is not None:
        pt.W = pesos_saia(c, pt.V)
        o["remendo_ponto"] = pt
    # ---- cinto com nó ----
    rcin = lambda a, z: raio_c(a) + .0075  # noqa: E731
    cs = [R.cinto(rcin, ZC, .024, .0035, "couro", co, 16 if leve else 30, (0, CY), ondula=.002, leve=leve)]
    an = .34
    n0 = np.array([np.sin(an), -np.cos(an), 0])
    k0 = np.array([0, CY, ZC]) + n0 * (float(raio_c(an)) + .015)
    cs.append(R.no(k0, n0, .0135, "couro", lin(p["couro"]["base"]) * 1.1))
    pb = palta.bvh()
    for an1, L, w, m_ in ((.47, .160, .0115, 1.0), (.22, .055, .0110, .85)):
        lp, ln = [], []
        for s in np.linspace(0, 1, 3 if leve else 6):
            aa = an + (an1 - an) * liso(0, .7, s)
            z = ZC - .004 - L * s
            d = np.array([np.sin(aa), -np.cos(aa), 0])
            r = M.mais_longe(pb, (0, CY, z), d, .5)
            r = max(r if np.isfinite(r) else 0, float(raio_c(aa)) + .010)
            lp.append(np.array([0, CY, z]) + d * (r + .006 + .004 * np.sin(s * 5)))
            ln.append(d)
        cs.append(M.varrer(np.array(lp), [(-w, 0), (-w, .003), (w, .003), (w, 0)], np.array(ln), "couro", co * m_, tampas=True))
    m = M.juntar(cs, "cinto")
    m.W = c.w(len(m.V), Hips=1)
    q = m.V[:, 2] < ZC - .04
    m.W[q] = pesos_saia(c, m.V[q])
    o["cinto"] = m
    # ---- meias e sapatos ----
    mk = [(.150, .0070, .010, .010, 2.6), (.118, .0085, .010, -.008, .4)]
    zm = [.42, .34, .26, .215, .185, .168, .155, .143, .131, .120, .109, .092] if not leve else [.40, .25, .16, .092]
    for lado, s in (("Left", 1), ("Right", 2)):
        o["meia_" + "ED"[s - 1]] = R.calca(c, lado, .42, .092, 7 if leve else 13, zm, .005, "aveia", dict(av, base=av["base"] * .92), mk if not leve else mk[1:], s)
    to = c.junta["LeftFoot"]
    vi = [((to[0], -.135, .040), (0, .95, .3), .006, .0015, .045)]
    boca = lambda V: np.interp(V[:, 1], [to[1] - .085, to[1] - .055, to[1] - .01, to[1] + .05], [.066, .090, .104, .110])  # noqa: E731
    b, balta = R.calcado(c, "Left", .115, .005, .005, "couro", co, 72 if leve else 290, 30 if leve else 84, vincos=vi, boca=boca)
    b.cor = M.mistura(b.cor, np.tile(lin(p["couro"]["quina"]), (len(b.V), 1)), .6 * liso(-.17, -.215, b.V[:, 1]) * (b.V[:, 2] > .006))
    o["sapato_E"], o["sapato_D"] = b, b.espelhar(c.ossos)
    if not leve:                                             # tira por cima do peito do pé, nó por fora
        bb = M.juntar([balta, o["meia_E"]]).bvh()
        lp, ln = [], []
        for g in np.linspace(-95, 95, 9):
            g = np.radians(g)
            e, d = np.array([to[0], to[1] - .050, .035]), np.array([np.sin(g), 0, np.cos(g)])
            r = M.mais_longe(bb, e, d, .12)
            lp.append(e + d * ((r if np.isfinite(r) else .035) + .0010))
            ln.append(d)
        ti = [M.varrer(np.array(lp), [(-.006, -.001), (-.005, .0022), (.005, .0022), (.006, -.001)], np.array(ln), "couro", lin(p["couro"]["vinco"]) * 1.6, tampas=False)]
        ti.append(R.no(lp[6] + ln[6] * .004, ln[6], .0065, "couro", lin(p["couro"]["quina"])))
        T_ = M.juntar(ti, "tira")
        T_.W = C.pesos_da_pele(c, T_.V, 16)
        o["tira_E"], o["tira_D"] = T_, T_.espelhar(c.ossos)
    return o, dict(vestido=t, presa=palta, apanhada=sp)


def nuca(c, altas, leve):
    p = c.paleta["linho"]
    chao = M.juntar(altas).bvh()
    q = N_.queda(chao, 1.438, 1.235, (.088, .210), 4, "linho", lin(p["base"]), lin(p["dobra"]), linhas=4 if leve else 8, por=2 if leve else 4)
    W = C.pesos_da_pele(c, q.V, 24, c.alta.W[:, c.i("Neck")] + c.alta.W[:, c.i("Head")] + c.alta.W[:, c.i("Spine2")] > .7)
    k = liso(1.405, 1.33, q.V[:, 2])
    pai = C.pesos_da_pele(c, np.array([[0, .02, 1.42]]), 12)
    W = np.repeat(pai, len(q.V), 0) * (1 - k)[:, None]
    W[:, c.i("sec_lenco")] += k
    q.W = W
    return q
