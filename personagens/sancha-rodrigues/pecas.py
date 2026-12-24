"""As peças da Sancha, de dentro para fora: chama os módulos comuns com as medidas dela. Trança e túnica aberta dos lados são daqui."""
import numpy as np
from mathutils import Vector

import props as PR
from comum import acabamento as AC, assento as AS, avental as AE, bocas as BO, cabeca_pano as CP, corpo as C, malha as M, mechas as K, rosto as RO, roupa as R
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
CY = -.040                                   # eixo do tronco
ZC = 1.010                                   # cinto: 1030 à esquerda, 990 à direita
Z_BARRA, Z_FENDA, Z_CAMISA = .500, .880, .620
X_OM, X_MANGA, X_PUNHO = .222, .548, .582    # casca do ombro caído; boca da manga; punho da camisa
X_FIO, X_TIRA = .498, (.598, .628)           # fio que aperta a manga esquerda; tira de couro no antebraço
RAIO_PEGA, RAIO_FLECHA = .0145, .0050
Z1 = 1.000                                   # pivôs dos três ossos da túnica
TRANCA = ((0, .095, 1.550), (0, .125, 1.380), (0, .130, 1.200), (0, .130, 1.000))
Z_BOCA, Z_OLHO, Z_QUEIXO = 1.5780, 1.6372, 1.543

# Alvos por cima dos do design, que davam um rosto andrógino e o pescoço comprido demais: busto pequeno, cintura e quadril de mulher magra,
# rosto oval, olho maior, lábio cheio, queixo fino. Zero = anula o do design
ALVOS = {"neck/neck-scale-vert-incr": .15, "neck/measure-neck-height-incr": .10, "neck/neck-scale-horiz-decr": .25, "torso/measure-bust-circ-decr": 0., "torso/measure-hips-circ-decr": 0., "hip/hip-scale-horiz-decr": 0., "hip/hip-scale-horiz-incr": .15,
         "torso/measure-waist-circ-decr": .35, "buttocks/buttocks-volume-decr": .15, "torso/torso-scale-horiz-decr": .35, "head/head-age-incr": 0., "head/head-oval": .55, "head/head-fat-decr": .15, "chin/chin-width-decr": .55, "chin/chin-jaw-drop-decr": .35,
         "chin/chin-bones-decr": .40, "chin/chin-prominent-decr": .10, "nose/nose-scale-vert-incr": .15, "nose/nose-width2-decr": .35, "nose/nose-scale-horiz-decr": .30, "nose/nose-point-up": .15, "mouth/mouth-lowerlip-volume-incr": .55,
         "mouth/mouth-upperlip-volume-incr": .45, "mouth/mouth-scale-horiz-decr": .10, "mouth/mouth-angles-up": .20, "eyes/l-eye-height2-incr": .35, "eyes/r-eye-height2-incr": .20, "eyes/r-eye-height2-decr": 0.,
         **{k.format(s): v for s in "lr" for k, v in {"cheek/{}-cheek-volume-decr": 0., "cheek/{}-cheek-bones-incr": .45, "eyes/{}-eye-scale-incr": .70, "eyes/{}-eye-bag-incr": .05}.items()}}
MACROS = {"cupsize": .62, "firmness": .60, "weight": .25}

ARCO = ["sec_arco", "sec_arco_cima", "sec_arco_baixo", "sec_corda"]
NOMES = ["sec_arma"] + ARCO + ["sec_aljava", "sec_tranca1", "sec_tranca2", "sec_tranca3", "sec_saia_FE1", "sec_saia_FD1", "sec_saia_T1"]
VOLTA = {"sec_arma": {"RightHand": 1}, **{k: {"LeftHand": 1} for k in ARCO}, "sec_aljava": {"Hips": 1}, **{f"sec_tranca{i}": {"Head": 1} for i in (1, 2, 3)},
         "sec_saia_FE1": {"Hips": .4, "LeftUpLeg": .6}, "sec_saia_FD1": {"Hips": .4, "RightUpLeg": .6}, "sec_saia_T1": {"Hips": 1}}


def ossos(c):
    pd, pe = palma(c, "Right", RAIO_FLECHA), palma(c, "Left", RAIO_PEGA)
    Y, Z = np.array([-1., 0, 0]), np.array([0, -1., 0])      # eixos do arco e da flecha no descanso: +Z para o polegar
    zc = (0, -1, 0)
    L = [("sec_arma", "RightHand", pd, pd + Y * .10, zc), ("sec_arco", "LeftHand", pe, pe + Y * .10, zc)]
    L += [("sec_arco_cima", "sec_arco", pe + Z * .090, pe + Z * .090 + Y * .06, zc), ("sec_arco_baixo", "sec_arco", pe - Z * .090, pe - Z * .090 + Y * .06, zc), ("sec_corda", "sec_arco", pe + Y * .150, pe + Y * .210, zc)]
    L += [("sec_aljava", "Hips", (-.200, -.060, 1.005), (-.215, .060, .780), None)]
    L += [(f"sec_tranca{i + 1}", "Head" if i == 0 else f"sec_tranca{i}", TRANCA[i], TRANCA[i + 1], None) for i in range(3)]
    return L + [("sec_saia_FE1", "Hips", (.080, -.115, Z1), (.105, -.160, Z_BARRA), None), ("sec_saia_FD1", "Hips", (-.080, -.115, Z1), (-.105, -.160, Z_BARRA), None), ("sec_saia_T1", "Hips", (0, .100, Z1), (0, .120, Z_BARRA), None)]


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
    return CP.Gola(c, 1.428, 1.470, .023, .0050, .0016, -.016, fundo=.045, colunas=18 if leve else 26, lado=.010)


def campo_cabelo(V):
    """Linha do cabelo: testa alta, têmpora recuada, por cima e por trás da orelha, nuca."""
    x, y, z = V.T
    ax = abs(x)
    zl = np.interp(y, [-.150, -.132, -.115, -.100, -.084, -.070, -.052, -.036, -.018, .000, .016, .034, .06], [1.6990, 1.6985, 1.6950, 1.6860, 1.6680, 1.6540, 1.6590, 1.6600, 1.6480, 1.6100, 1.5600, 1.5300, 1.522])
    zl = zl - .007 * np.exp(-((ax - .034) / .012) ** 2) * (y < -.10)
    zl = np.where((y > -.004) & (ax < .055), np.minimum(zl, 1.544 + .30 * np.maximum(ax - .030, 0)), zl)      # a nuca desce em bico até a raiz da trança
    f = z - zl
    o = np.sqrt(((y + .030) / .027) ** 2 + ((z - 1.622) / .044) ** 2) - 1
    return np.where(ax > .058, np.minimum(f, o * .026), f)


def pele(c, leve, gola):
    p = c.paleta["pele"]
    base, sol, vale, clara, olheira = (lin(p[k]) for k in ("base", "sol", "vale", "crista", "olheira"))
    cab, _ = C.cabeca(c, 760 if leve else 2500, 1.360, ajuste=gola.recuar, esconder=lambda V: liso(.004, .020, campo_cabelo(V)), orelha=.30 if leve else .45)
    ce = cab.centros()
    gola.decote(ce)
    fora = np.hypot(ce[:, 0], ce[:, 1] - gola.cy) > np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi) - .002
    cab = cab.filtra((ce[:, 2] > gola.labio_z(ce) - gola.fundo - .012) & (abs(ce[:, 0]) < .110) & ~(fora & (ce[:, 2] < gola.labio_z(ce) + .010)))
    if leve:
        for ct in M.contornos(cab):
            q = cab.V[ct]
            if len(ct) > 5 and abs(q[:, 2].mean() - Z_BOCA) < .010 and np.ptp(q[:, 0]) > .02:
                cab.V[ct, 2] = Z_BOCA + (q[:, 2] - Z_BOCA) * .20
                cab.V[ct, 1] = np.minimum(q[:, 1], -.1465 + .010 * liso(.004, .018, abs(q[:, 0])))        # o fundo vem à frente: boca fechada
            elif len(ct) > 3 and abs(q[:, 2].mean() - Z_OLHO) < .008:
                e = q[:, 2] - q[:, 2].mean()
                cab.V[ct, 2] = q[:, 2].mean() + e * np.where(e < 0, .58, .86)                            # pálpebra larga abria em bico além do olho
        k = (abs(cab.V[:, 0]) < .013) & (abs(cab.V[:, 2] - Z_BOCA) < .0035) & (cab.V[:, 1] < -.125) & (cab.V[:, 1] > -.1455)
        cab.V[k, 1], cab.V[k, 2] = -.1475 + .25 * abs(cab.V[k, 0]), Z_BOCA
        d = cab.V[:, 2] - Z_BOCA
        cab.V[:, 2] -= .62 * d * (abs(d) < .0070) * liso(.024, .012, abs(cab.V[:, 0])) * (cab.V[:, 1] < -.13)
        M.tampar(cab, .15, .06, base, lambda q: abs(q[:, 2].mean() - Z_BOCA) > .010 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base
    labio = M.mistura(sol[None], lin("#9A5148")[None], np.array([.45]))[0]
    f = AC.mulher(RO.pintar(base, sol, vale, clara, z_olho=Z_OLHO, z_boca=Z_BOCA, z_queixo=Z_QUEIXO, x_olho=.0290, velho=.06, semente=5, x_boca=.0225), labio, Z_BOCA, .0225, sol, Z_OLHO, .0290)
    ra = lin(c.paleta["cabelo"]["raiz"])
    r = np.random.default_rng(8)
    sarda = np.c_[r.normal(0, .020, 34), r.normal(1.607, .008, 34)]

    def tinta(P, cor):
        cor = f(P, cor)
        x, y, z = P.T
        fr = liso(-.085, -.110, y)
        cor = M.mistura(cor, np.tile(olheira, (len(P), 1)), .30 * np.exp(-((abs(x) - .028) / .012) ** 2 - ((z - Z_OLHO + .014) / .0045) ** 2) * fr)
        s = sum(np.exp(-((x - a) ** 2 + (z - b) ** 2) / .0011 ** 2) for a, b in sarda)
        cor = cor * (1 - .20 * np.clip(s, 0, 1) * fr)[:, None]
        return M.mistura(cor, np.tile(ra * 1.4, (len(P), 1)), .75 * liso(-.006, .004, campo_cabelo(P)))
    cab.tinta = tinta
    out = {"cabeca": cab}
    o1, o2 = C.olhos(c, 16 if leve else 36, cores={"branco": "#B4A99A", "iris": c.paleta["olhos"]["base"], "pupila": "#0E0C0A"})
    al = .0055 if leve else .0022
    out["olho_E"], out["olho_D"] = AC.olho_ao_canto(o1, alto=al), AC.olho_ao_canto(o2, alto=al)
    if leve:                                                 # a borda de baixo do olho vem à frente, até a pálpebra: de cima não se vê o fundo
        for o_ in (out["olho_E"], out["olho_D"]):
            b_ = np.unique(np.concatenate([np.asarray(k) for k in M.contornos(o_)]))
            q = np.clip((o_.V[:, 2].mean() - o_.V[b_, 2]) / .009, 0, 1)
            o_.V[b_, 1] -= .0055 * q
    m, _ = C.mao_antebraco(c, "Left", 200 if leve else 860, X_PUNHO - .036)
    n = m.normais()
    nos = np.zeros(len(m.V))
    for d in ("Index", "Middle", "Ring", "Pinky"):
        for i in (1, 2, 3):
            nos += np.exp(-(np.linalg.norm(m.V - c.junta[f"LeftHand{d}{i}"], axis=1) / .008) ** 2)
    m.cor = np.tile(base * .6 + sol * .4, (len(m.V), 1)) * (1 - .16 * np.clip(nos, 0, 1) * (n[:, 2] > 0))[:, None]
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    ca = cores(c.paleta, "terra")                            # a calça entra no sapato
    t = BO.anel_de_pele(c, "Left", .026, .118, 60 if leve else 150, ca["base"] * .8)
    n_, k = t.normais(2), liso(.066, .048, t.V[:, 2])[:, None]
    t.V += n_ * (.0036 - .0076 * k)
    t.V[:, 1] -= .012 * k[:, 0] * liso(.010, .035, t.V[:, 1] - c.junta["LeftFoot"][1])
    t.sup[:] = M.sup_id("terra")
    t.nome = "calca_pe"
    out["calca_pe_E"], out["calca_pe_D"] = t, t.espelhar(c.ossos)
    return out


def pelos(c, leve):
    """Risca ao meio, 6 fora; puxado para trás das orelhas até a nuca, onde nasce a trança. Fios fugidos na têmpora e na nuca."""
    p = c.paleta["cabelo"]
    b, pt, ra = (lin(p[k]) for k in ("base", "ponta", "raiz"))
    risca = lambda V: np.exp(-((V[:, 0] - .006) / .0042) ** 2) * liso(-.02, -.06, V[:, 1]) * (V[:, 2] > 1.66)  # noqa: E731
    g = lambda V, q, s: np.exp(-(((V - np.array(q)) / np.array(s)) ** 2).sum(1))  # noqa: E731
    alt = lambda V: .0060 + .0050 * liso(.020, .055, abs(V[:, 0])) * liso(1.640, 1.690, V[:, 2]) - .0042 * risca(V) + .017 * g(V, (0, .045, 1.572), (.026, .030, .024)) + .003 * liso(1.70, 1.74, V[:, 2]) + .015 * sum(g(V, (s * .054, .020, 1.576), (.022, .030, .026)) for s in (1, -1))  # noqa: E731
    cal, alta = K.calota(c, campo_cabelo, alt, "cabelo", b, 130 if leve else 640, telha=(.011, .11, .5, .0020, 6), voltas=2, alisar=2, sombra=.38)
    ru = M.Ruido(5, .012, 2)

    def tinta(P, cor):
        """Fios que saem da risca e correm para a nuca."""
        x, y, z = P.T
        a = np.arctan2(z - 1.560, y - .075) + .0 * x
        f = np.sin(a * 46 + 2. * ru(P * [1, 1, 1]) + 8 * np.sign(x - .006))
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(ra, (len(P), 1)), .50 * (.5 - .5 * f))
        cor = M.mistura(cor, np.tile(pt, (len(P), 1)), .50 * (np.sin(a * 15 + ru(P * 2)) > .62))
        return cor * (1 - .55 * risca(P))[:, None], .0007 * f
    cal.tinta = tinta
    chao = alta.bvh()
    pele_ = c.alta
    cabeca = M.juntar([M.Malha(alta.V, alta.F, sup="?"), M.Malha(pele_.V, pele_.F, sup="?").filtra((c.peso("Head", "Neck")[np.maximum(pele_.F, 0)] > .5).all(1))]).bvh()
    ps = [((.062, -.098, 1.690), (.35, .20, -1.), .128, .0095), ((-.060, -.100, 1.692), (-.4, .10, -1.), .118, .0090), ((-.064, -.086, 1.678), (-.25, .5, -1.), .060, .0055), ((.066, -.088, 1.676), (.2, .5, -1.), .070, .0055)]
    ps = ps[:2] if leve else ps
    so_ = K.plantar(cabeca, [M.perto(cabeca, np.array(x[0]))[0] for x in ps], [np.array(x[1]) for x in ps], [x[2] for x in ps], [x[3] * (1.4 if leve else 1) for x in ps], "cabelo", (ra, b, pt), 3 if leve else 7, (.0010, .0036, .0040), .30, .22, fecha=True, semente=5, giro=.2, onda=.010, massa=.7)
    so = K.sobrancelhas(c.parte("cabeca"), .0125, .0490, lambda u: 1.6545 + .0065 * np.sin(np.pi * (.12 + .68 * u)) - .0050 * u, .0058, (.0, .0012), ra * 1.1, 4 if leve else 9, y=-.24)
    o = {"cabelo": cal, "cabelo_solto": so_, "sobrancelha": so}
    for x in o.values():
        x.W = c.w(len(x.V), Head=1)
    cal.W = C.pesos_da_pele(c, cal.V, 8)
    k = liso(.055, .075, cal.V[:, 1])[:, None] * liso(1.590, 1.550, cal.V[:, 2])[:, None]
    cal.W = cal.W * (1 - k) + c.w(len(cal.V), Head=1) * k
    del chao
    return o


def tranca(c, leve, tunica, cabelo):
    """Trança de três: três cordas chatas em oito, 48 a 26 de largura, onze cruzes à vista, solta por cima das costas da túnica."""
    p = c.paleta["cabelo"]
    b, pt, ra = (lin(p[k]) for k in ("base", "ponta", "raiz"))
    bv = tunica.bvh()
    n = 23 if leve else 45
    t = np.linspace(0, 1, n)
    pts = np.array(TRANCA)
    zr = 1.584                                               # a raiz nasce dentro do cabelo da nuca, acima do osso
    z = zr + (pts[-1, 2] - zr) * t
    y = np.interp(-z, -pts[:, 2], pts[:, 1])
    larg = np.interp(t, [0, .06, .9, 1], [.040, .048, .030, .026])
    esp = larg * .36
    for i in range(n):                                       # encosta no pano sem entrar
        h = [bv.ray_cast(Vector((x, .40, z[i])), Vector((0, -1, 0)), .5)[0] for x in (-.015, 0, .015)]
        h = [q.y for q in h if q is not None]
        if h and z[i] < 1.51:
            y[i] = max(y[i], max(h) + esp[i] + .006)
    bc = cabelo.bvh()
    y0 = next(q.y for q in (bc.ray_cast(Vector((x, .30, zr + dz)), Vector((0, -1, 0)), .5)[0] for dz in (0, .01, .02) for x in (0, .006, -.006)) if q is not None) - .008
    print("raiz da trança: y", round(y0 * 1000), "mm", flush=True)
    k = liso(1.500, zr, z)
    y = y * (1 - k) + y0 * k
    for _ in range(3):
        y[4:-1] = np.maximum(y[4:-1], (y[3:-2] + y[5:]) / 2)
    eixo = np.c_[.004 * np.sin(5 * t), y, z]
    voltas = 6 / 3 if leve else 11 / 3
    ms = []
    lados = 4 if leve else 6
    for q in range(3):
        f = 2 * np.pi * (voltas * t + q / 3)
        Q = eixo + np.c_[np.cos(f) * larg * .27, np.sin(2 * f) * esp * .55, 0 * t]
        T = unit(np.gradient(Q, axis=0))
        N = unit(np.cross(T, [1., 0, 0]))
        N = N * np.sign(N[:, 1:2])
        a = np.linspace(0, 2 * np.pi, lados, endpoint=False) + np.pi / lados
        w, h = larg * .29, esp * .62
        L = np.cross(N, T)
        G = Q[:, None] + L[:, None] * (np.cos(a)[None] * w[:, None])[..., None] + N[:, None] * (np.sin(a)[None] * h[:, None])[..., None]
        cor = np.tile(M.mistura(np.tile(b, (n, 1)), np.tile(pt, (n, 1)), .55 * t)[:, None], (1, lados, 1)) * (.62 + .46 * np.clip(.5 + .5 * np.sin(a)[None] * 1 + .5 * np.sin(2 * f)[:, None], 0, 1))[..., None]
        g = M.grade(G, "cabelo", np.clip(cor, 0, 1), fechada=True, nome="tranca")
        ce = np.repeat(Q[:-1], lados, 0)
        nn = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
        if (nn * (g.centros() - ce)).sum() < 0:
            g.inverter()
        s_ = np.repeat(t, lados)
        g.tinta = _fios(eixo, t, larg, f, ra, pt)
        ms.append(g)
        del s_
    tufo = M.grade(np.array([[eixo[-1] + [np.cos(x) * r_, np.sin(x) * r_ * .7, dz] for x in np.linspace(0, 2 * np.pi, 5 if leve else 7, endpoint=False)] for r_, dz in ((.010, .006), (.013, -.012), (.008, -.034), (.0008, -.052))]), "cabelo", pt * .85, fechada=True, nome="tranca")
    if (tufo.normais() * (tufo.V - eixo[-1]) * [1, 1, 0]).sum() < 0:
        tufo.inverter()
    # duas voltas de fio que prendem a ponta e a raiz
    li = lin(c.paleta["linho"]["base"])
    an = []
    for z0, r_ in ((eixo[-1] + [0, 0, .004], .0135),):
        a = np.linspace(0, 2 * np.pi, 6 if leve else 9, endpoint=False)
        for dz in (0.,) if leve else (0., .0065):
            an.append(M.varrer(np.c_[z0[0] + np.cos(a) * r_, z0[1] + np.sin(a) * r_ * .8, np.full(len(a), z0[2] + dz)], [(-.0032, 0), (0, .0030), (.0032, 0)], np.c_[np.cos(a), np.sin(a), 0 * a], "linho", li, fechada=True, tampas=False))
    o = {"tranca": M.juntar(ms + [tufo], "tranca"), "tranca_fio": M.juntar(an, "tranca_fio")}
    tin = ms[0].tinta
    o["tranca"].tinta = tin
    zs = [q[2] for q in TRANCA]
    for m in o.values():
        zz = m.V[:, 2]
        k1, k2 = liso(zs[1] + .045, zs[1] - .045, zz), liso(zs[2] + .045, zs[2] - .045, zz)
        he = liso(1.520, 1.555, zz)
        m.W = c.w(len(zz), Head=he, sec_tranca1=(1 - he) * (1 - k1), sec_tranca2=k1 * (1 - k2), sec_tranca3=k2)
        m.angulo = 75.
    return o, eixo[-1] + np.array([0, .004, -.012])


def _fios(eixo, t, larg, f, ra, pt):
    def tinta(P, cor):
        z = P[:, 2]
        u = np.interp(-z, -eixo[:, 2], t)
        w = np.interp(u, t, larg)
        s = (P[:, 0] - np.interp(u, t, eixo[:, 0])) / w
        fi = np.sin(s * 34 + (P[:, 2] * 210) * np.sign(s + 1e-9))
        cor = M.mistura(cor, np.tile(ra, (len(P), 1)), .38 * (.5 - .5 * fi))
        return M.mistura(cor, np.tile(pt, (len(P), 1)), .25 * (fi > .75)), .0006 * fi
    return tinta


# ==========================================================================
# Pesos
# ==========================================================================
def zc_de(a):
    """O cinto frouxo desce para a direita, onde a aljava puxa."""
    return ZC + .020 * np.sin(np.asarray(a, float))


def pesos_tunica(c, V, frente=None):
    """Do cinto à barra. `frente`: True/False para os dois panos; a coxa manda no quadrante dela, o resto é do painel."""
    x, y, z = V.T
    t = liso(.985, .820, z)
    f = liso(CY + .030, CY - .030, y) if frente is None else np.full(len(x), float(frente))
    k = liso(Z_FENDA + .02, Z_FENDA - .10, z)
    f = f if frente is None else f * k + liso(CY + .030, CY - .030, y) * (1 - k)
    e = liso(-.055, .055, x)
    cx = t * (.80 * f + .50 * (1 - f))
    q = t - cx
    return c.w(len(V), Hips=1 - t, LeftUpLeg=cx * e, RightUpLeg=cx * (1 - e), sec_saia_FE1=q * f * e, sec_saia_FD1=q * f * (1 - e), sec_saia_T1=q * (1 - f))


def pesos_fralda(c, V):
    x, _, z = V.T
    cx = .80 * liso(.960, .800, z)
    e = liso(-.075, .075, x)
    return c.w(len(V), Hips=1 - cx, LeftUpLeg=cx * e, RightUpLeg=cx * (1 - e))


# ==========================================================================
# Roupa
# ==========================================================================
DOBRAS = np.radians([-42, -15, 17, 45, 139, 166, 193, 222])  # quatro à frente, quatro atrás, do ombro e do peito à barra


def fio(a, z):
    """-1 a 1: as oito dobras compridas. `a` = ângulo em volta do eixo. Nascem no peito, abrem para baixo."""
    h = 0
    for i, d in enumerate(DOBRAS):
        s = np.angle(np.exp(1j * (a - d - .05 * np.sin(z * 9 + i)))) * .155
        h = h + AE.prega_de_peso(s, .017 + .004 * liso(1.0, .55, z)) * (.85 + .15 * np.sin(3 * i))
    return h


def _manga(c, lado, s, leve, mu):
    """Larga, até o meio do antebraço. A esquerda é atada por um fio: franze ali e abre de novo."""
    J = c.junta[lado + "ForeArm"][0] * (1 if s == 1 else -1)
    dob = [(J - .004, .9, .013, .013, 2.6 + s), (J - .032, .9, .013, -.012, .5 + s), (J + .026, .8, .013, .012, 3.4 - s), (J - .064, .7, .013, .012, 1.2 * s), (.300, .7, .020, .014, 3.3), (.505, .5, .014, .010, 1. + s)]
    xs = [.200, .222, .240, .265, .295, .325, .352, .374, .392, .408, .424, .440, .458, .478, .488, .498, .508, .524, X_MANGA] if not leve else [.204, .222, .290, .355, .405, .450, .498, X_MANGA]
    nm = 9 if leve else 14
    ata = (lambda X: np.exp(-((X - X_FIO) / .016) ** 2)) if s == 1 else (lambda X: 0 * X)
    fg = lambda X: -.0006 + .0165 * liso(.205, .265, X) + .0060 * liso(.36, .44, X) + .005 * liso(.50, X_MANGA, X) - .0215 * ata(X) + (.004 * liso(.50, .54, X) if s == 1 else 0)  # noqa: E731
    g = R.manga(c, lado, xs[0], xs[-1], nm, np.array(xs), fg, dob if not leve else dob[:4:3], "musgo", mu, s)
    j = c.junta[lado + "Arm"]
    x = abs(g.V[:, 0])
    g.V[:, 2] -= liso(-.010, -.045, g.V[:, 2] - j[2]) * (.016 * liso(.23, .32, x) * liso(.44, .37, x) + .014 * liso(.43, .47, x) * (1 - .8 * ata(x)))
    return g, nm


def roupa(c, leve, gola):
    p = c.paleta
    mu, li, te, co = cores(p, "musgo"), cores(p, "linho"), cores(p, "terra"), cores(p, "couro")
    co["vale"], co["crista"] = lin(p["couro"]["vinco"]), lin(p["couro"]["quina"])
    desb = lin(p["musgo"]["desbotado"])
    rem = {k: lin(p["musgo"][v]) for k, v in (("base", "remendo"), ("vale", "remendo_vale"), ("crista", "remendo_crista"))}
    o, alto = {}, {}
    # ---- túnica, corpo ----
    ang = lambda V: np.arctan2(V[:, 0], -(V[:, 1] - CY))  # noqa: E731
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (zc_de(ang(V)) - .035), X_OM - abs(V[:, 0])), 1.53 - V[:, 2])  # noqa: E731

    def campo_c(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .140
        return np.minimum(dentro(V), np.where(perto, gola.decote(V, -.001), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    t = R.casca_pano(c, dentro, lambda V: .0095 + .0030 * liso(1.40, 1.30, V[:, 2]), "musgo", mu["base"], voltas=24, campo=campo_c, nome="tunica_corpo")
    an = AE.Anel([t.filtra(abs(t.centros()[:, 0]) < .185)], ZC - .06, 1.33, CY, nz=40, nt=72)
    solto = AE.Anel([t.filtra(abs(t.centros()[:, 0]) < .185)], ZC - .06, 1.33, CY, nz=40, nt=72).esticar(ZC - .01, 1.30)
    th, rr = ang(t.V), np.hypot(t.V[:, 0], t.V[:, 1] - CY)
    z = t.V[:, 2]
    zc = zc_de(th)
    k = liso(1.300, 1.240, z) * liso(.200, .175, abs(t.V[:, 0]))
    # acompanha de leve o busto e a cintura: metade do caminho entre a pele e o tubo reto
    alvo = rr + .22 * np.maximum(solto(th, z) - rr, 0)
    sobra = (.010 if leve else .017) * np.exp(-((z - zc - .034) / .021) ** 2) * (.75 + .25 * np.sin(4 * th + 1))
    r2 = rr + (np.maximum(alvo, an(th, z)) - rr) * k + sobra * k - .005 * liso(zc - .010, zc - .024, z)
    t.V[:, 0], t.V[:, 1] = np.sin(th) * r2, CY - np.cos(th) * r2

    def dobras(P, _c):
        """Oito dobras compridas, ruga da axila, franzido curto no cinto, ombro desbotado."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        h = .9 * fio(a, z) * liso(1.40, 1.24, z) * (abs(x) < .19)
        for s, x0, z0, dx, dz, w, q in ((1, .135, 1.385, -.62, -.78, .010, 1.), (-1, .135, 1.382, -.70, -.71, .010, .9), (1, .110, 1.395, -.38, -.92, .011, .6), (-1, .110, 1.392, -.35, -.93, .011, .6)):
            u, v = (s * x - x0) * dx + (z - z0) * dz, -(s * x - x0) * dz + (z - z0) * dx
            v = v + .7 * u * u
            h += .62 * q * (np.exp(-(v / w) ** 2) - .85 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.03, .03, u) * liso(.13, .03, u)
        f = a * 15 / (2 * np.pi) + .3 * np.sin(2 * a + 1)
        h += .8 * (R.onda(f) - .70) * liso(zc_de(a) + .070, zc_de(a) + .015, z)
        cor = R._cor_prega(np.clip(h, -1, 1), mu)
        cor = M.mistura(cor, np.tile(desb, (len(x), 1)), .55 * liso(1.40, 1.455, z))
        # sob o busto o pano escurece: a forma lê-se de longe
        cor = cor * (1 - .15 * np.exp(-((z - 1.175) / .040) ** 2) * np.exp(-((abs(x) - .055) / .055) ** 2) * liso(CY - .02, CY - .07, y))[:, None]
        so = np.exp(-((gola.decote(P, -.001) - .009) / .0016) ** 2) * (np.hypot(x, y - gola.cy) < .13)
        cv = np.exp(-((abs(x) - X_OM + .001) / .0016) ** 2)
        return cor * (1 - .26 * so - .26 * cv)[:, None], .0040 * np.clip(h, -1, 1) - .0010 * so - .0008 * cv
    h = dobras(t.V, None)[1]
    t.V += t.normais(2) * (np.clip(h, -.004, .004) * 1.2 * liso(1.42, 1.32, t.V[:, 2]))[:, None]
    tl = M.reduzir(t, 380 if leve else 1500, .28 + .35 * liso(.14, .20, abs(t.V[:, 0])) + .15 * liso(.10, .16, np.abs(t.V[:, 2] - 1.23) + .06), uv=False)
    for lado, s in (("Left", 1), ("Right", 2)):
        k = "ED"[s - 1]
        mg, nm = _manga(c, lado, s, leve, mu)
        AC.costura(tl, mg, nm, c.junta[lado + "Arm"])
        o["manga_" + k], o["manga_boca_" + k] = mg, BO.labio(mg, nm, -1, .0030, .040 if s == 1 else .034, "musgo__avesso", mu["avesso"] * 1.5, .003)
        if leve:
            o["manga_boca_" + k] = o["manga_boca_" + k].filtra(np.arange(nm * 3) >= 2 * nm)
        if s == 1:                                           # o avesso segue o franzido até o fio
            q = AC.avesso_manga(mg, nm, "musgo__avesso", mu["avesso"] * 1.15, leve)
            o["manga_boca_" + k] = q.filtra(q.centros()[:, 0] > X_FIO - .004)
        # punho da camisa: sai 34 da manga
        xs = np.array([X_MANGA - (.052 if s == 1 else .024), X_MANGA + .010, X_PUNHO - .006, X_PUNHO] if not leve else [X_MANGA - .020, X_PUNHO])
        n2 = 8 if leve else 13
        pu = R.manga(c, lado, xs[0], xs[-1], n2, xs, lambda X: .0012 + .0050 * liso(X_FIO, X_FIO + .022, X) + .0014 * np.sin(X * 300 + s) * (X > .53), [], "linho", li, 3 + s)
        bo = BO.labio(pu, n2, -1, .0020, .020, "linho", li["vale"] * .8, .002)
        o["punho_" + k], o["punho_boca_" + k] = pu, bo.filtra(np.arange(len(bo.F)) >= 2 * n2) if leve else bo
        if s == 2:                                           # remendo do cotovelo direito
            q = c.junta["RightForeArm"] + np.array([0, .060, -.004])
            if not leve:
                _, pt = R.remendo(mg, q, (1, 0, 0), (0, 0, 1), .090, .070, "musgo__remendo", rem["base"], li["base"], (5, 4), pontos=4, relevo=.0030)
                pt.W = AE.pesos_de(mg, pt.V, 4)
                pt.V += (0, .0034, 0)
                o["remendo_cotovelo_ponto"] = pt
            ce = mg.centros()                                # o retalho é o próprio pano do cotovelo, 3 mm para fora: dobra igual e a manga não o fura
            fx = (ce[:, 0] < -(.355 if leve else .374)) & (ce[:, 0] > -(.450 if leve else .458))
            n_ = 4 if leve else 15
            y0_ = np.sort(ce[fx, 1])[-n_] - 1e-6
            rm = mg.filtra(fx & (ce[:, 1] > y0_))
            rm = M.Malha(rm.V + rm.normais() * .0030, rm.F, rm.UV, "musgo__remendo", rem["base"], W=rm.W, nome="remendo")
            rm.V[:, 0] = rm.V[:, 0].mean() + (rm.V[:, 0] - rm.V[:, 0].mean()) * .95
            rm.ilha[:] = 0
            o["remendo_cotovelo"] = rm
        else:                                                # fio de linho, três voltas
            bm = mg.bvh()
            j = c.junta["LeftArm"]
            f = np.linspace(0, 2 * np.pi, 8 if leve else 11, endpoint=False)
            an_ = []
            for dx in (0.,) if leve else (-.0052, 0., .0050):
                r = np.array([M.mais_longe(bm, (X_FIO + dx, j[1], j[2]), (0, np.sin(x), np.cos(x)), .12) for x in f]) + .0008
                Q = np.c_[X_FIO + dx + .0016 * np.sin(f * 2 + dx * 900), j[1] + np.sin(f) * r, j[2] + np.cos(f) * r]
                w = .0085 if leve else .0022
                an_.append(M.varrer(Q, [(-w, -.0006), (0, .0030), (w, -.0006)], np.c_[0 * f, np.sin(f), np.cos(f)], "linho", li["base"], fechada=True, tampas=False))
            m = M.juntar(an_, "fio_manga")
            m.W = C.pesos_da_pele(c, m.V, 24)
            o["fio_manga"] = m
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > -.03).astype(int))
    t.tinta = tl.tinta = dobras
    o["tunica_corpo"], alto["tunica"] = tl, t
    o["camisa_gola"] = gola.malha("linho", li["base"], leve=leve)
    # do decote da túnica à gola da camisa: sem isto abre um vão escuro no alto do ombro
    bg = [k_ for k_ in M.contornos(t) if t.V[k_][:, 2].mean() > 1.38 and abs(t.V[k_][:, 0].mean()) < .05]
    Q = M.reamostrar(t.V[max(bg, key=len)], n=14 if leve else 30)
    nn = np.array([M.perto(t.bvh(), q)[1] for q in Q])
    a = np.arctan2(Q[:, 0], -(Q[:, 1] - gola.cy))
    r0 = np.interp(a, gola.th, gola._r0, period=2 * np.pi) + .0005
    tf = AC.tapa_fresta(Q - nn * .0012, np.c_[np.sin(a) * r0, gola.cy - np.cos(a) * r0, np.minimum(Q[:, 2] - .008, gola.base(a) + .004)], "musgo", mu["vale"], (0, 0, 1), "tunica_fresta")
    q_ = tf.V[tf.F[:, :3]]
    n_ = np.cross(q_[:, 1] - q_[:, 0], q_[:, 2] - q_[:, 0])
    alvo = np.array([0, gola.cy, 0]) - tf.centros()
    alvo = unit(alvo * [1, 1, 0]) + [0, 0, 1.]
    print("fresta da gola: faces ao contrário", int(((n_ * alvo).sum(1) < 0).sum()), "de", len(tf.F), flush=True)
    tf.W = AE.pesos_de(t, tf.V, 4)
    tf.W[len(Q):] = C.pesos_da_pele(c, tf.V[len(Q):], 24)
    o["tunica_fresta"] = tf
    # tira de couro no antebraço da corda
    xs = np.array([X_TIRA[0], X_TIRA[0] + .003, X_TIRA[1] - .003, X_TIRA[1]] if not leve else X_TIRA)
    nt = 8 if leve else 12
    ti = R.manga(c, "Left", xs[0], xs[-1], nt, xs, lambda X: .0012 + .0020 * liso(0, .003, np.minimum(X - X_TIRA[0], X_TIRA[1] - X)) + (.002 if leve else 0), [], "couro", co, 5)
    o["tira_antebraco"] = ti
    # ---- calça, justa ----
    kz = c.junta["LeftLeg"][2]
    zs = [.93, .88, .82, .76, .68, .60, kz + .075, kz + .045, kz + .022, kz, kz - .022, kz - .048, .390, .320, .250, .190, .150, .128, .106, .092] if not leve else [.93, .82, .66, kz + .035, kz - .030, .36, .23, .14, .092]
    fgc = lambda Z: .0042 + .0040 * np.exp(-((Z - kz + .02) / .05) ** 2) + .0030 * liso(.20, .12, Z)  # noqa: E731
    for lado, s in (("Left", 1), ("Right", 2)):
        dob = [(kz + .034, .0070, .014, .014, np.pi), (kz + .004, .0085, .015, -.012, np.pi + .3 * (s - 1.5)), (kz - .028, .0070, .014, .012, np.pi - .2), (.145, .0070, .010, .010, .4 * s), (.118, .0075, .010, -.008, 2.4 + s), (.840, .005, .018, .020, .4)]
        m = R.calca(c, lado, .93, .092, 9 if leve else 14, zs, fgc, "terra", te, dob if not leve else dob[1:2], s, joelho=.0060, some=(.84, .925, .009))
        o["calca_" + "ED"[s - 1]] = m
    o.update(_sapatos(c, co, p, leve))
    # ---- túnica, do cinto à barra: dois panos ----
    tudo = AE.Anel([t.filtra(abs(t.centros()[:, 0]) < .19)], ZC - .045, ZC + .045, CY, nz=13, nt=96)
    rcin = lambda a: tudo(a, zc_de(a) - .012)  # noqa: E731
    o.update(_panos(c, rcin, mu, li, rem, p, leve))
    # ---- cinto ----
    bc = M.juntar([M.Malha(m.V, m.F, sup="?") for m in (t.filtra(abs(t.centros()[:, 0]) < .19), o["tunica_frente"], o["tunica_tras"])])
    an2 = AE.Anel([bc], ZC - .050, ZC + .050, CY, nz=15, nt=96)
    puxa = lambda a: (.0085 if leve else .0040) + .0085 * np.exp(-((np.angle(np.exp(1j * (a + 1.40)))) / .30) ** 2)  # noqa: E731  (a aljava afasta-o do pano)
    raio = lambda a, z: an2(a, z) + puxa(np.asarray(a)) - .004  # noqa: E731
    ci = R.cinto(raio, ZC, .024, .0032, "couro", co["base"], 18 if leve else 32, (0, CY), ondula=.0015, leve=leve, tomba=lambda a: .020 * np.sin(a))
    o["cinto"] = _no_do_cinto(c, ci, raio, o, co, leve)
    alto["raio_cinto"] = raio
    return o, alto


def _panos(c, rcin, mu, li, rem, p, leve):
    """Frente e costas: um tubo de 440 na barra, aberto dos dois lados de z 880 para baixo, com quatro dobras em cada pano."""
    desb = lin(p["musgo"]["desbotado"])
    rq = AE.Anel(c.parte("tronco_pernas"), .56, 1.03, CY, nz=36, nt=72)
    rq.pendurar(1.03)
    zb = lambda a: Z_BARRA + .004 * np.sin(3 * a + 1) + .003 * np.sin(7 * a)  # noqa: E731

    def raio(a, z):
        base = np.maximum(rq(a, np.maximum(z, .60)) + .0135 + (.0165 if leve else .0030) * liso(.99, .93, z), 0)
        el = 1 / np.sqrt((np.sin(a) / .220) ** 2 + (np.cos(a) / .158) ** 2)
        r = np.maximum(base, el * liso(1.05, .52, z) + base * (1 - liso(1.05, .52, z)))
        k = liso(zc_de(a) - .075, zc_de(a) - .012, z)
        return r * (1 - k) + (rcin(a) - .003) * k
    vb = .012
    zs = np.array([0, .955, .925, .900, Z_FENDA, .850, .790, .720, .650, .585, Z_BARRA + vb + .010, Z_BARRA + vb, Z_BARRA] if not leve else [0, .940, Z_FENDA, .780, .660, Z_BARRA + .010, Z_BARRA])
    i0 = int(np.where(zs == Z_FENDA)[0][0])
    out = {}
    for nome, meio, mul in (("tunica_frente", 0., 1), ("tunica_tras", np.pi, 1)):
        ds = np.sort([np.angle(np.exp(1j * (d - meio))) for d in DOBRAS if abs(np.angle(np.exp(1j * (d - meio)))) < 1.5])
        w = .14
        cs = [-np.pi / 2, np.pi / 2] + [d + k for d in ds for k in ((-w * .9, 0, w * .9) if not leve else (0,))] + ([-1.25, 1.25] if not leve else [])
        cs += [(a + b) / 2 for a, b in zip(ds[:-1], ds[1:])]
        cs = np.array(sorted(cs))
        cs = cs[np.r_[True, np.diff(cs) > .06]]
        cs[-1] = np.pi / 2
        A = np.tile(cs + meio, (len(zs), 1))
        Z = np.tile(zs[:, None], (1, len(cs)))
        Z[0] = zc_de(A[0]) - .010
        Z[1] = np.minimum(Z[1], Z[0] - .022)
        d_ = np.clip((Z - Z_BARRA) / (Z_FENDA - Z_BARRA), 0, None)
        Z = np.where(Z < Z_FENDA, zb(A) + (Z - Z_BARRA) * (Z_FENDA - zb(A)) / (Z_FENDA - Z_BARRA), Z)
        # na fenda os panos se afastam um pouco
        ab = np.radians(2.6) * liso(Z_FENDA + .001, Z_FENDA - .10, Z)
        A = A + np.where(np.arange(len(cs)) == 0, 1, np.where(np.arange(len(cs)) == len(cs) - 1, -1, 0))[None] * ab
        H = fio(A, Z) * liso(ZC + .01, ZC - .10, Z)
        r = raio(A, Z) + (.0085 if leve else .0135) * np.clip(H, -1, 1) * liso(ZC - .01, .60, Z) + .004 * liso(ZC - .02, .8, Z)
        r = r + (.0025 if nome == "tunica_frente" else -.0015) * liso(Z_FENDA, Z_FENDA - .06, Z) * (np.abs(np.arange(len(cs)) - (len(cs) - 1) / 2) > (len(cs) - 1) / 2 - .5)
        P_ = np.stack([np.sin(A) * r, CY - np.cos(A) * r, Z], -1)
        nn = np.stack([np.sin(A), -np.cos(A), 0 * A], -1)
        P_ = P_ + nn * R.beirada_virada(Z - zb(A), vb, .0020 if not leve else .001)[..., None]
        lin_ = [i0 - 1, i0, i0 + 1, i0 + 2, i0 + 4, len(zs) - 1] if not leve else [i0 - 1, i0, i0 + 1, i0 + 2, len(zs) - 1]
        esq = P_[0, 0, 0] > P_[0, -1, 0]
        del esq, d_
        fr, pa, av = AE.folha(P_, CY, "musgo", mu, "musgo__avesso", mu["avesso"], esp=.0032 if not leve else .0055, H=np.clip(H * 1.1, -1, 1), lados="ebd", labio=.008, linhas=lin_, salto=1 if leve else 1, nome=nome, desde={"e": i0, "d": i0})
        # emenda dos dois panos acima da fenda: a mesma normal
        nc = len(cs)
        fr.Nc = np.zeros_like(fr.V)
        for i in range(i0):
            for j in (0, nc - 1):
                q = P_[i, j] - [0, CY, P_[i, j, 2]]
                fr.Nc[i * nc + j] = unit(q[None])[0]

        def tinta(P, cor, tras=nome == "tunica_tras"):
            x, y, z = P.T
            a = np.arctan2(x, -(y - CY))
            d = z - zb(a)
            pesp = np.exp(-((d - .0125) / .0015) ** 2)
            pu = liso(.0, .12, .10 - abs(x - .02)) * tras * liso(.016, .004, d + .004 * np.sin(x * 260))     # 200 de barra puída atrás
            po = liso(.075, .015, d + .010 * np.sin(x * 40))
            cor = M.mistura(cor, np.tile(lin("#8C7D5C"), (len(x), 1)), .38 * po)
            cor = M.mistura(cor, np.tile(desb, (len(x), 1)), .6 * pu)
            som = liso(zc_de(a) - .055, zc_de(a) - .014, z)
            return cor * (1 - .22 * pesp * (1 - pu) - .30 * som)[:, None], -.0009 * pesp - .0012 * pu * np.sin(x * 900)
        fr.tinta = tinta
        for m in (fr, pa, av):
            m.W = pesos_tunica(c, m.V, nome == "tunica_frente")
        from scipy.spatial import cKDTree
        for m in (pa, av):                                   # os pesos do ponto de fora: dobrado, o avesso não passa para a frente
            m.W = fr.W[cKDTree(fr.V).query(m.V)[1]]
        for m in (fr, av):
            AS.mesma_diagonal(m, (0, CY))
        out[nome], out[nome + "_beira"], out[nome + "_avesso"] = fr, pa, av
    # camisa nas fendas: duas nesgas até z 620
    ns = []
    for s in (1, -1):
        a = s * np.radians(np.linspace(58, 122, 4 if leve else 6))
        zz = np.array([.930, .80, .70, Z_CAMISA] if not leve else [.930, .76, Z_CAMISA])
        Z, A = np.meshgrid(zz, a, indexing="ij")
        r = np.maximum(rq(A, np.maximum(Z, .60)) + .0075, 0)
        g = M.grade(np.stack([np.sin(A) * r, CY - np.cos(A) * r, Z], -1), "linho", R._cor_prega(.6 * np.cos(A * 19) * liso(.93, .75, Z), li), nome="camisa_nesga", ilha=int(s > 0))
        if (g.normais() * (g.V - [0, CY, 0]) * [1, 1, 0]).sum() < 0:
            g.inverter()
        ns.append(g)
    g = M.juntar(ns, "camisa_nesga")
    g.W = pesos_fralda(c, g.V)
    out["camisa_nesga"] = g
    # remendo da coxa esquerda, junto à fenda
    f = out["tunica_frente"]
    g0 = np.radians(58)
    d = np.array([np.sin(g0), -np.cos(g0), 0])
    h = f.bvh().ray_cast(Vector(np.array([0, CY, .715]) + d * .5), Vector(-d), .5)
    rm, pt = R.remendo(f, np.array(h[0]), (-d[1], d[0], 0), (0, 0, 1), .110, .080, "musgo__remendo", rem["base"], li["base"], (3, 2) if leve else (6, 4), pontos=0 if leve else 5, relevo=.0080 if leve else .0034)
    rm.W = pesos_tunica(c, rm.V, True)
    out["remendo_coxa"] = rm
    if pt is not None:
        pt.W = pesos_tunica(c, pt.V, True)
        out["remendo_coxa_ponto"] = pt
    return out


def _no_do_cinto(c, ci, raio, o, co, leve):
    """Nó à esquerda da frente e a ponta de 120 que cai por cima da saia."""
    a0 = np.radians(27.)
    z0 = float(zc_de(a0))
    d = np.array([np.sin(a0), -np.cos(a0), 0])
    e = np.array([np.cos(a0), np.sin(a0), 0])
    p0 = np.array([0, CY, z0]) + d * (float(raio(np.array([a0]), np.array([z0]))[0]) + .006)
    b = o["tunica_frente"].bvh()
    Q = [p0, p0 - [0, 0, .014] + e * .004]
    for q in (.030, .060, .090, .120) if not leve else (.055, .120):
        a = a0 + .06 + .25 * q
        dd = np.array([np.sin(a), -np.cos(a), 0])
        r = M.mais_longe(b, (0, CY, z0 - q), dd, .5)
        Q.append(np.array([0, CY, z0 - q]) + dd * ((r if np.isfinite(r) else .15) + .0050))
    Q = np.array(Q)
    w = np.full(len(Q), .0105)
    w[-1] = .005
    pt = M.varrer(Q, np.array([[(-x, -.0013), (-x, .0015), (x, .0015), (x, -.0013)] for x in w]), unit((Q - [0, CY, 0]) * [1, 1, 0]), "couro", co["base"])
    n = R.no(p0 + d * .003, d, .0125, "couro", co["crista"] * .9)
    m = M.juntar([ci, pt, n], "cinto")
    m.W = pesos_tunica(c, m.V, None)
    up = liso(ZC - .06, ZC - .02, m.V[:, 2])[:, None]
    m.W = m.W * (1 - up) + c.w(len(m.V), Hips=.75, Spine=.25) * up
    m.angulo = 40.
    return m


def _sapatos(c, co, p, leve):
    o = {}
    to = c.junta["LeftFoot"]
    vi = [((to[0], -.080, .058), (0, .62, .78), .008, .0030, .050), ((to[0], -.140, .040), (0, .95, .3), .007, .0018, .05)]
    b, balta = R.calcado(c, "Left", .073, .005, .005, "couro", co["base"], 78 if leve else 300, 26 if leve else 78, vincos=vi, boca=lambda V: np.interp(V[:, 1], [to[1] - .080, to[1] - .045, to[1], to[1] + .045], [.060, .067, .070, .074]), larg_sola=.0022, bico=.003)
    y0 = b.V[:, 1].min()
    b.cor = M.mistura(b.cor, np.tile(co["crista"], (len(b.V), 1)), .60 * np.clip(liso(y0 + .06, y0, b.V[:, 1]) + .5 * liso(.02, .05, b.V[:, 0] - to[0]), 0, 1) * (b.V[:, 2] > .008))
    o["sapato_E"], o["sapato_D"] = b, b.espelhar(c.ossos)
    if not leve:
        bb = balta.bvh()
        lp, ln = [], []
        for g in np.radians(np.linspace(-95, 95, 9)):
            e, d = np.array([to[0], to[1] - .055, .028]), np.array([np.sin(g), 0, np.cos(g)])
            r = M.mais_longe(bb, e, d, .12)
            lp.append(e + d * ((r if np.isfinite(r) else .033) + .0008))
            ln.append(d)
        T_ = M.juntar([M.varrer(np.array(lp), [(-.0045, -.001), (-.0038, .0022), (.0038, .0022), (.0045, -.001)], np.array(ln), "couro", co["vale"] * 1.5, tampas=False), R.no(lp[6] + ln[6] * .004, ln[6], .0060, "couro", co["base"])], "tira")
        T_.W = C.pesos_da_pele(c, T_.V, 16)
        o["tira_E"], o["tira_D"] = T_, T_.espelhar(c.ossos)
    return o
