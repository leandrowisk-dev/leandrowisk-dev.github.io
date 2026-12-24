"""Afonso Pires: que superfície vai em cada peça e onde o ofício gastou. Os pintores estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dele."""
import numpy as np

from comum import pintura as PT
from comum.malha import lin, liso

# fotos de materiais.png: (título, azimute, altura, alvo, largura em m, luz)
CENTRO_X = 0.
LARGURA = 1.9
CLOSES = [("rosto no capuz", 14, 0, (0, -.14, 1.44), .34, ""), ("ombro ao sol, correia, camisa", 16, 10, (0, -.14, 1.16), .62, ""), ("barra: terra, bainha descosida, remendo", 205, 10, (0, .16, .48), .74, ""), ("avesso da capa e faixas", 18, 4, (0, -.10, .42), .74, ""),
          ("funda e pedra", -20, 14, (-.30, -.22, .86), .52, ""), ("bolsa: boca engordurada", 62, 34, (.27, -.04, .84), .40, ""), ("malhete com a pedra, chocalho entupido", -10, -14, (.06, -.20, .92), .30, ""), ("costas", 200, 14, (0, .06, .92), 1.2, "")]
CLOSES_LEVE = [("rosto", 14, 0, (0, -.14, 1.44), .40, ""), ("camisa, correia, bolsa", 16, 12, (.05, -.16, 1.02), .90, ""), ("faixas e avesso", 18, 4, (0, -.10, .40), .84, ""), ("costas", 200, 14, (0, .06, .90), 1.2, "")]

I = {}
CY, ZC = -30., 950.
ROSTO = dict(fecha=.45, sobr=1488., boca=(23.5, 1402.), nariz=1432., y_nariz=-170., frente=-80., x_orelha=69., labio=(4.0, 5.8), palpebra=7.0, cilio=3.6, cilio_b=4.4,
             cor_labio="#94594A", corado="#A3654A", testa="#BC9270", frio="#8E6A57", sol=.34)
PELE, SOL = "#AC7E5C", "#9E654A"             # o render empurra a pele para o rosa: sai do design 3 graus para o amarelo

# Velo pardo por tingir, de campo: um tom abaixo do design no meio, e a barra mais escura ainda. A camisa sobe outro tanto: são dois
# panos de valor diferente à distância de jogo (antes, os dois davam o mesmo cinza claro).
CAPA = dict(base="#7C684D", vale="#3E3323", crista="#9A8567", desbotado="#A28C6C", avesso="#7A6750", cru="#B5A280", preto="#453726")
CAMISA = dict(base="#C2B392", vale="#85775A", crista="#D9CCAC")


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"])


def poses_de_oclusao(PZ, c):
    """Além da T-pose: braço esquerdo abaixado e acima da cabeça, e o direito na volta da funda. Só a de T-pose cinzava a camisa na axila."""
    return [PZ.BRACO["baixo"](c)[0], PZ.BRACO["alto"](c)[0], PZ.POSES["erguido"](c)[0]]


def _cores(k, pre=""):
    d = I["p"][k]
    s = pre + "_" if pre else ""
    return lin(d[pre or "base"]), lin(d[s + "vale"]), lin(d[s + "crista"])


# ==========================================================================
def burel(F, f, avesso=False, cor=None):
    """Lã de ovelha parda, fiada grossa e pisoada: sarja de 2,2 quase tapada pelo pelo, com fibra crua e fibra preta no mesmo fio."""
    b, v, c = (lin((cor or CAPA)[k]) for k in ("base", "vale", "crista"))
    if avesso:
        b = lin(CAPA["avesso"])
        v, c = b * .55, b * 1.30
    q = PT.pano(F, b, v, c, 2.2, "sarja", .965, .10, .28, .045, "caban", 230, np.clip(f, -1.3, 1.3), dob=.92)
    a = PT.ruido(F.P, 90, 801, 3)
    q["cor"] = q["cor"] * (1 + .05 * a)[:, None]
    if F.leve:
        m = PT.ruido(np.c_[F.u, F.v], 15, 802, 2, (3, 1))
        q["cor"] = q["cor"] * (1 + .07 * m)[:, None]
        return q
    X = np.c_[F.u, F.v]
    m = PT.ruido(X, 2.4, 803, 1, (3.5, 1))                      # mescla de velos: o fio da trama muda de tom de palmo em palmo
    m2 = PT.ruido(X, 1.5, 804, 1, (1, 6))
    q["cor"] = PT.mix(q["cor"], lin(CAPA["cru"]) * (.62 if avesso else 1), .13 * liso(.35, 1.1, m) + .14 * liso(.7, 1.3, m2))
    q["cor"] = PT.mix(q["cor"], lin(CAPA["preto"]), .18 * liso(.35, 1.1, -m))
    p = PT.ruido(F.P, 6., 805, 2, texel=F.passo)
    q["cor"] = q["cor"] * (1 + .05 * p)[:, None]
    q["h"] = q["h"] + .30 * p + .12 * m2
    return q


def capa(F, nm):
    import capa as CA
    x, y, z = F.P.T
    if nm in ("capa_avesso", "capuz_avesso"):
        F.perto, F.longe = .55 + .45 * F.perto, .60 + .40 * F.longe      # a cena já o põe na sombra: castanho, nunca preto
        F.cores = _cores("burel")
        a = np.arctan2(x, -(y - CY))
        f = np.clip(PT.ruido(np.c_[a * 280, z], 46, 811, 1, (1, 7)), -1, 1) * .8
        q = burel(F, f, True)
        r = PT.ruido(F.P, 30, 812, 3, texel=F.passo)
        if nm == "capuz_avesso":                              # sebo do cabelo
            PT.pinta(q, "#4A3A29", .24 * (.6 + .5 * r))
            return q
        d = z - CA.barra(np.degrees(a)) * 1000                # por dentro a barra traz terra e a dobra da bainha
        PT.pinta(q, "#66553D", .40 * liso(90, 12, d + 14 * r))
        w = 1.6 if not F.leve else 4
        q["cor"] = q["cor"] * (1 - .32 * PT.g_(d, 17, w))[:, None]
        q["h"] = q["h"] + 1.2 * liso(20, 14, d)
        return q
    G = F.so(np.ones(len(F), bool))
    G.cv = F.cv0
    G.cores = _cores("burel")
    f = PT.dobra(G, *G.cores)
    dr = liso(85, 130, x) * liso(1165, 1215, z) * (nm == "capa") * F.leve      # na leve a pala do ombro esquerdo é malha nova, sem dobra na cor
    f = f * (1 - .6 * dr) + dr * (.62 * PT.ruido(np.c_[y + .25 * x, x], 30, 823, 2, (1, 4)) - .06)
    q = burel(F, np.clip(f * 1.15, -1.3, 1.3))
    q["cor"] = q["cor"] * (1 + dr * (.13 * PT.ruido(np.c_[F.u, F.v], 17, 824, 2, (3, 1)) + .05 * PT.ruido(F.P, 42, 825, 3)))[:, None]
    r, r2, g_ = PT.ruido(F.P, 60, 813, 3, texel=F.passo), PT.ruido(F.P, 17, 814, 3, texel=F.passo), PT.ruido(F.P, 130, 815, 2)
    cz = q["cor"].mean(1, keepdims=True)
    des = np.clip(cz * lin(CAPA["desbotado"]) / lin(CAPA["base"]).mean(), 0, 1)
    cima = liso(.10, .85, F.N[:, 2])
    if nm in ("capuz", "capuz_beira"):
        q["cor"] = PT.mix(q["cor"], des, np.clip(.62 * cima * (.8 + .3 * r), 0, .8))
        if nm == "capuz":                                     # beirada do rosto: mão e suor, lustrada
            d = PT.bainha(F, lambda m: m[:, 1] < 40, (0, CY))[0]
            PT.pinta(q, "#54432F", .40 * liso(24, 4, d + 7 * r2))
            w = 1.4 if not F.leve else 4
            q["cor"] = q["cor"] * (1 - .30 * PT.g_(d, 13, w))[:, None]
        return q
    if nm == "capa_beira":
        PT.pinta(q, "#5A4B38", .40)
        return q
    # chuva e sol: ombros e alto das costas lavados, em escorrido para baixo; a crista da dobra clareia, o fundo guarda a cor
    es = PT.ruido(np.c_[np.arctan2(x, -(y - CY)) * 260, z], 26, 816, 2, (1, 6), F.passo)
    k = .82 * liso(1195, 1275, z + 26 * r) + .26 * liso(900, 1190, z + 60 * es) * (.6 + .5 * np.clip(f, -1, 1))
    q["cor"] = PT.mix(q["cor"], des, np.clip(k * (1 - .42 * dr), 0, .85))
    # a barra: varre mato e terra molhada. Escurece de baixo para cima em línguas; por cima, a crosta clara que secou
    a = np.arctan2(x, -(y - CY))
    zb = CA.barra(np.degrees(a)) * 1000
    d = z - zb
    s = a * 285
    li = PT.ruido(np.c_[s, z], 34, 817, 3, (1, 2.2), F.passo)
    mo = liso(330, 40, d + 75 * li + 35 * g_)
    q["cor"] = q["cor"] * (1 - np.c_[.47, .50, .54] * mo[:, None])
    po = liso(84, 10, d + 26 * li) * (.55 + .5 * r2)
    PT.pinta(q, "#8A7552", np.clip(.36 * po, 0, .5))
    res = liso(.50, .95, PT.ruido(np.c_[s, z], 19 if not F.leve else 30, 818, 3, (1, 1.5), F.passo)) * liso(230, 60, d)
    PT.pinta(q, "#94815F", .34 * res)
    q["h"] = q["h"] + .5 * res
    g = np.degrees(a) % 360
    solta = liso(196, 201, g) * liso(236, 228, g)             # bainha que se soltou: marca da dobra velha e fio pendurado
    w = 1.5 if not F.leve else 4
    vi = PT.g_(d, 16, w) * (1 - solta) + PT.g_(d, 34, w) * solta
    q["cor"] = q["cor"] * (1 - .34 * vi)[:, None]
    q["h"] = q["h"] + 1.3 * liso(18, 13, d) * (1 - solta) - .6 * vi
    n = PT.ruido(np.c_[s, z * .2], 9, 819, 2, texel=F.passo)
    pu = liso(9, .5, d + 5 * n)
    PT.pinta(q, "#A8956F", .45 * pu)
    if not F.leve:
        fio, _ = PT.pontos_de_linha(d, s, 14.5, 11, 5.5, 1.1)
        q["cor"] = PT.mix(q["cor"], lin("#A99B7C"), .75 * fio * (1 - solta) * liso(-.6, .1, r))
        q = PT.palhinhas(F, q, np.c_[s, z], .20 * liso(330, 60, d), "#6B5532", 24., 9., .9)      # mato seco preso
        q = PT.encarocada(F, q, lin(CAPA["cru"]), .55 * liso(1000, 1180, z) * liso(-.2, .5, r), 9., 821)
    # o retalho afunda na prega: o mesmo pano, pintado por baixo, fecha o vão
    g0 = np.radians(152)
    s_, t_ = -x * np.cos(g0) - (y - CY) * np.sin(g0) - 7, z - 501.5
    w = (np.abs(s_) < 74) & (np.abs(t_) < 57) & (y > 60)
    if w.any():
        R = F.so(w)
        R.u, R.v = s_[w], t_[w]
        m = remendo(R, "remendo", f[w] * .5)
        for i in q:
            q[i][w] = m[i]
    # lustro escuro debaixo e ao lado da correia: roça ao andar
    so = np.clip(1 - F.perto, 0, 1) * liso(960, 1000, z)
    PT.pinta(q, "#4A3C2A", .30 * so)
    return q


def remendo(F, nm, f=None):
    if nm == "remendo_ponto":
        return PT.linho(F, *_cores("linho"), np.zeros(len(F), np.float32), .9, 1.2, .3)
    F.cores = _cores("burel", "remendo")
    q = PT.la_aberta(F, lin("#57492F"), lin("#33291B"), lin("#75654A"), 2.8, .95, PT.dobra(F, *F.cores) * .5 if f is None else f)
    d = np.minimum(np.minimum(PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir")), np.minimum(PT.bainha_uv(F, "baixo"), PT.bainha_uv(F, "alto")))
    q["cor"] = q["cor"] * (1 - .38 * liso(6, 1, d))[:, None]
    q["h"] = q["h"] + 1.0 * liso(2, 8, d)
    r = PT.ruido(F.P, 22, 822, 3, texel=F.passo)
    PT.pinta(q, "#8E7B5B", .30 * liso(520, 440, F.z + 20 * r))
    if F.leve:
        ds, dt = np.minimum(F.u - F.u.min(), F.u.max() - F.u), np.minimum(F.v - F.v.min(), F.v.max() - F.v)
        fio, _ = PT.pontos_de_linha(d, np.where(ds < dt, F.v, F.u), 10., 22., 13., 3.4)
        q["cor"] = PT.mix(q["cor"], lin("#CFC4A8"), .70 * fio)
    return q


# ==========================================================================
def camisa(F, nm):
    x, y, z = F.P.T
    ax = np.abs(x)
    if nm in ("camisa_corpo", "manga_E", "manga_D"):          # corpo e manga se atravessam no ombro: a sombra de um no outro viraria mancha
        w = liso(1180, 1225, z) * (liso(165, 190, ax) if nm == "camisa_corpo" else liso(290, 255, ax))
        F.perto, F.longe = F.perto + (np.maximum(F.perto, .97) - F.perto) * w, F.longe + (np.maximum(F.longe, .95) - F.longe) * w
        F.longe = .30 + .70 * F.longe
    F.cores = _cores("linho")
    f = PT.dobra(F, *F.cores)
    b, v, c = (lin(CAMISA[k]) for k in ("base", "vale", "crista"))
    if "avesso" in nm or "boca" in nm:
        b, v, c = b * .55, v * .55, c * .55
    q = PT.linho(F, b, v, c, np.clip(f * 1.1, -1.3, 1.3), .92, 1.5, .18)
    r, r2 = PT.ruido(F.P, 40, 831, 3, texel=F.passo), PT.ruido(F.P, 14, 832, 3, texel=F.passo)
    if nm == "camisa_corpo":
        fr = y < CY
        # suor no peito e debaixo da correia: beira de sal, sem buraco escuro
        e = np.hypot(x / 52, (z - 1190) / 78) + .22 * r
        PT.pinta(q, "#A8946A", .36 * liso(1.1, .45, e) * fr)
        PT.pinta(q, "#8F7A52", .24 * np.exp(-((e - 1.02) / .10) ** 2) * fr * np.clip(.5 + r2, 0, 1))
        PT.pinta(q, "#9A855C", .30 * liso(1010, 960, z + 12 * r) * (.6 + .4 * r2))
        PT.pinta(q, "#A8946A", .40 * liso(1170, 1215, z) * liso(120, 165, ax))
    if nm[:6] == "manga_":                                    # antebraço de quem anda no mato: encardido por baixo, puído no cotovelo
        xe = I["junta"]["LeftForeArm"][0]
        co = np.exp(-((ax - xe) / 42) ** 2) * liso(-.2, .5, F.N[:, 1])
        PT.pinta(q, "#8D7B58", .34 * co * (.7 + .5 * r2))
        PT.pinta(q, "#9C8862", .34 * liso(450, 585, ax + 30 * r) * (.6 + .5 * r2))
        if not F.leve:
            q = PT.palhinhas(F, q, np.c_[ax, y - z], .08 * liso(380, 460, ax), "#8A7143", 26., 8., .8)
    if nm[:5] == "punho":
        PT.pinta(q, "#87724B", .46 * liso(596, 622, ax + 5 * r2) * (.7 + .4 * r2))
        w = 1.4 if not F.leve else 4
        q["cor"] = q["cor"] * (1 - .26 * PT.g_(ax, 590, w))[:, None]
    if nm == "camisa_fralda":
        d, s = PT.bainha(F, lambda m: m[:, 2] < 700, (0, CY))
        d = np.minimum(d, 200)
        q = PT.beira(F, q, d, s, 11., "#8E8060", 1.2, .25)
        PT.pinta(q, "#8D7A56", .38 * liso(80, 8, d + 22 * r) * (.7 + .4 * r2))
    if nm == "camisa_gola":
        PT.pinta(q, "#8F7A52", .42 * (.6 + .5 * r2))
    return q


def calca(F, nm):
    F.cores = _cores("terra")
    f = PT.dobra(F, *F.cores)
    b, v, c = lin("#564A3B"), lin("#2F281F"), lin("#706149")
    q = PT.la_aberta(F, b, v, c, 2.0, .95, np.clip(f * 1.1, -1.3, 1.3))
    x, y, z = F.P.T
    J = I["junta"]["LeftLeg"]
    r = PT.ruido(F.P, 28, 841, 3, texel=F.passo)
    jo = np.exp(-((z - J[2] + 8) / 52) ** 2 - ((np.abs(x) - J[0]) / 42) ** 2) * liso(J[1] + 10, J[1] - 30, y)
    q = PT.gasto(q, .62 * jo * (.85 + .3 * r), lin("#83725A"), .84)      # espera de joelho no chão
    PT.pinta(q, "#8A7553", .34 * jo * liso(0, .7, r))
    PT.pinta(q, CAMISA["base"], liso(722, 730, z))            # a coxa fura a fralda da camisa neste canto escondido: em linho, não se vê
    return q


def faixa(F, nm):
    """Tira tecida de 45, com ourela dos dois lados; a lama do caminho espirrou de baixo para cima."""
    F.cores = _cores("linho", "faixa")
    b, v, c = lin("#A2936F"), lin("#5F5439"), lin("#BBAD88")
    q = PT.linho(F, b, v, c, PT.dobra(F, *F.cores) * .8, .92, 1.6, .30)
    r, r2 = PT.ruido(F.P, 24, 851, 3, texel=F.passo), PT.ruido(F.P, 8, 852, 3, texel=F.passo)
    w = 1. if not F.leve else 2.6
    if nm[:8] != "faixa_pe":
        eb, ea = PT.bainha_uv(F, "baixo"), PT.bainha_uv(F, "alto")
        el, ed = PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir")
        e = np.minimum(eb, ea) if (eb + ea).mean() < (el + ed).mean() else np.minimum(el, ed)
        q["cor"] = q["cor"] * (1 - .22 * PT.g_(e, 4.5 * w, 1.1 * w))[:, None]
        q["cor"] = PT.mix(q["cor"], c * 1.05, .40 * liso(3 * w, 1 * w, e))
    q["cor"] = PT.mix(q["cor"], v * .7, np.clip(1 - (.5 * F.perto + .5 * F.longe), 0, 1) * .55)
    PT.pinta(q, "#6B583B", .56 * liso(215, 85, F.z + 46 * r) * (.75 + .3 * r2))
    PT.pinta(q, "#5C4A32", .55 * liso(.40, .8, r2) * liso(330, 130, F.z))
    return q


def couro(F, nm):
    p = I["p"]["couro"]
    q = PT.couro(F, p, .62, tira=nm in ("cinto", "correia"))
    q["cor"] = q["cor"] * [.90, .92, .84]
    r = PT.ruido(F.P, 9, 7, 3, texel=F.passo)
    if nm == "correia":
        eb, ea = PT.bainha_uv(F, "baixo"), PT.bainha_uv(F, "alto")
        el, ed = PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir")
        tr = (eb + ea).mean() < (el + ed).mean()
        e, s = (np.minimum(eb, ea), F.u) if tr else (np.minimum(el, ed), F.v)
        w = 1. if not F.leve else 2.4
        q["cor"] = q["cor"] * (1 - .26 * PT.g_(e, 7, 1.3 * w))[:, None]
        if not F.leve:
            fio, _ = PT.pontos_de_linha(e, s, 7., 7., 4.2, .8)
            q["cor"] = PT.mix(q["cor"], lin("#A8946C"), .75 * fio)
            q["h"] = q["h"] + .35 * fio
        PT.pinta(q, p["quina"], .38 * np.exp(-((e - 19) / 9) ** 2) * (.6 + .6 * r))      # meio liso de roçar
        q["rug"] = q["rug"] - .08 * np.exp(-((e - 19) / 9) ** 2)
        return q
    if nm == "cinto" or nm[:4] == "tira":
        q["cor"] = q["cor"] * .88
        return q
    q = PT.gasto(q, liso(-140, -195, F.y) * liso(10, 24, F.z) * (.45 + .40 * r), lin(p["quina"]) * .95, .66)
    q = PT.terra_no_calcado(F, q, 10., 1.05)
    q["cor"] = q["cor"] * .84
    PT.pinta(q, "#6F5C3D", .50 * liso(36, 12, F.z + 10 * r))
    return q


# ==========================================================================
def cabeca(F):
    import pecas as PE
    p = I["p"]["pele"]
    c = I["olho"]["olho_E"][0]
    M = dict(ROSTO, olho=(c[0] + .4, c[2] + 1.2), base=lin(PELE), queimado=lin(SOL))
    F.longe = .50 + .50 * F.longe                             # o capuz já faz a sombra dele em cena
    F.perto = .30 + .70 * F.perto
    q = PT.rosto(F, M, homem=True)
    x, y, z = F.P.T
    ax, g = np.abs(x), PT.g_
    n = PT.ruido(F.P, 24, 861, 3, texel=F.passo)
    fr = liso(-80, -108, y)
    zo, zb, zn = c[2], ROSTO["boca"][1], ROSTO["nariz"]
    # nariz e maçãs queimados de vento; a testa debaixo do capuz mais clara
    PT.pinta(q, p["testa"], .36 * liso(1494, 1512, z + 2 * n) * fr)
    PT.pinta(q, "#A3593F", np.clip(.22 * g(z, zn, 15) * liso(-148, -164, y) * liso(19, 8, ax) + .10 * g(z, zn + 6, 17) * g(ax, 44, 18) * fr * (1 + .4 * n), 0, .45))
    # barba de vinte e cinco anos: rala na maçã, mais cheia no buço e no queixo
    li_ = 1410 + 1.0 * np.maximum(ax - 28, 0)
    ba = liso(li_ + 5, li_ - 8, z + 2 * n) * liso(1318, 1342, z) * liso(-20, -52, y)
    ba = np.maximum(ba, g(z, 1416., 4.6) * g(ax, 0, 23) * liso(-120, -135, y))
    ba = np.clip(ba * (1 - .95 * g(ax, 0, 19) * g(z, zb, 6)), 0, 1) * (.55 + .45 * liso(34, 12, ax)) * (.75 + .4 * n)
    PT.barba_rala(F, q, ba, "#40332A", "#7C6353", 1.6, .46)
    w = 1. if not F.leve else 2.1
    L = .9 * sum(g(z, zo + dz + (ax - 46) * dz * .11, .7 * w) for dz in (-4, 0, 4)) * liso(46, 50, ax) * liso(62, 55, ax)      # pé de galinha: olha longe
    L = L + .35 * g(z - .02 * ax, 1505 + 1.1 * np.sin(x * .08), .8 * w) * liso(38, 20, ax) * fr
    L = L + .55 * g(ax - 19 - .42 * (zn - 2 - z), 0, 1.6 * w) * liso(zb - 8, zb + 4, z) * liso(zn - 1, zn - 12, z) * fr
    L = np.clip(L, 0, 1.2)
    q["cor"] = q["cor"] * (1 - .16 * L)[:, None]
    q["h"] = q["h"] - .30 * L
    q["cor"] = q["cor"] * (1 - .09 * g(ax, 44 + .12 * (zn + 8 - z), 9) * g(z, 1416, 17) * fr)[:, None]     # seco: bochecha funda
    u = np.clip((ax - 11) / 39, 0, 1)                         # pelo miúdo em volta da sobrancelha
    zs = 1488.5 + 4 * np.sin(np.pi * (.10 + .7 * u)) - 4 * u
    fio = PT.ruido(np.c_[ax - .9 * (z - zs), z + .5 * ax], 1.6 * (2 if F.leve else 1), 862, 1, (1, 4))
    PT.pinta(q, lin(I["p"]["cabelo"]["base"]) * .9, .60 * np.exp(-((z - zs) / 4.4) ** 2) * liso(7, 13, ax) * liso(55, 47, ax) * fr * np.clip(.62 + .6 * fio, 0, 1))
    PT.boca_entreaberta(F, q, M)
    f = PT.ruido(np.c_[np.where(ax > 52, y + .4 * z, x), z], 2., 12, 2, (1, 5))
    k = liso(-3.5, 3.5, PE.campo_cabelo(F.P.astype(float) / 1000) * 1000 + 3.2 * f)
    PT.pinta(q, lin(I["p"]["cabelo"]["raiz"]) * 1.4, .88 * k)
    return q


def mao(F, nm):
    q = PT.mao(F, I["junta"], I["ponta"], lin(PELE), lin(SOL), .42, unha="#BC9680", sujo="#46352A", pelo=("#4A3A2C", .22))
    x, y = np.abs(F.x), F.y
    J = I["junta"]["LeftHand"]
    r = PT.ruido(F.P, 12, 871, 2, texel=F.passo)
    PT.pinta(q, "#5B4630", .22 * liso(J[0] + 70, J[0] + 150, x) * (.6 + .5 * r))
    if not F.leve:                                            # veia saltada: braço seco
        dor = liso(-.2, .4, F.N[:, 2])
        for k, a in ((.030, -7), (.041, 7)):
            ve = np.exp(-((y - J[1] - 6 * np.sin((x - J[0]) * k + a) - a) / 1.7) ** 2) * dor * liso(J[0] - 40, J[0], x) * liso(J[0] + 82, J[0] + 55, x)
            q["h"] = q["h"] + .55 * ve
            q["cor"] = q["cor"] * (1 - np.c_[.08 * ve, .03 * ve, 0 * ve])
    return q


def cabelo(F, nm):
    p = I["p"]["cabelo"]
    if nm == "sobrancelha":
        q = PT.sobrancelha(F, p)
        n = PT.ruido(np.c_[F.x - .8 * np.sign(F.x) * F.z, F.z], 1.3 if not F.leve else 3, 863, 1, (1, 5))
        d = np.minimum(PT.bainha_uv(F, "baixo"), PT.bainha_uv(F, "alto"))
        q["cor"] = PT.mix(q["cor"] * [1.05, .92, .80], lin("#8A6148"), np.clip(.55 * liso(2.2, .2, d + .8 * n) + .14, 0, .7))      # ralo na beira
        return q
    if nm == "cabelo_mechas":
        q = PT.cabelo(F, p, .8)
    else:
        q = PT.penteado(F, p, (0, 15, 1360), (0, -15, 1530), claro=.8)
    q["cor"] = q["cor"] * [1.06, .95, .80]                    # a luz fria da cena o acinzentava
    q["rug"] = np.clip(q["rug"] + .06, 0, .85)
    return q


def peca(nm, F):
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        c, r = I["olho"][nm]
        q = PT.olho(F, np.array(c) - [0, 0, .6], r, "#54402C" if F.leve else "#524233", (-.27, .14))
        PT.pinta(q, "#95664E", .85 * liso(9.8, 12.2, np.sign(c[0]) * (F.x - c[0])))
        return q
    if nm[:3] == "mao":
        return mao(F, nm)
    if nm[:6] == "cabelo" or nm == "sobrancelha":
        return cabelo(F, nm)
    if nm[:4] == "capa" or nm[:5] == "capuz":
        return capa(F, nm)
    if nm[:7] == "remendo":
        return remendo(F, nm)
    if nm[:5] == "calca":
        return calca(F, nm)
    if nm[:5] == "faixa":
        return faixa(F, nm)
    if nm in ("cinto", "correia", "botao") or nm[:6] == "sapato" or nm[:5] == "tira_":
        if "couro" in np.array(F.nomes)[F.sup]:
            return couro(F, nm)
        q = PT.saida(F.cv * 1., .60)                          # botão de pau
        q["cor"] = q["cor"] * (1 + .2 * PT.ruido(F.P * [1, 1, .3], 2, 872, 2))[:, None]
        return q
    if nm == "forro":
        return forro(F, np.array(F.nomes)[F.sup])
    return camisa(F, nm)


def forro(F, s):
    """Verso das faces: o mesmo pano, na sombra."""
    q = PT.saida(F.cv * 1.1, .95)
    for x in np.unique(s):
        k = s == x
        G = F.so(k)
        G.leve = True
        f = np.full(len(G), -.40, np.float32)
        r = None
        if x[:5] == "burel":
            r = burel(G, f, True)
        elif x == "terra":
            r = PT.la_aberta(G, lin("#4A3F32"), lin("#2F281F"), lin("#5F5340"), 2.0, .95, f)
        elif x[:5] == "linho":
            r = PT.linho(G, *(lin(CAMISA[i]) * .7 for i in ("base", "vale", "crista")), f)
        elif x == "couro":
            r = PT.couro(G, I["p"]["couro"])
        elif x == "cabelo":
            r = PT.penteado(G, I["p"]["cabelo"], (0, 15, 1360), (0, -15, 1530))
        elif x == "pele":
            r = PT.pele_base(G, lin(PELE) * .8, lin(SOL), .2)
        if r:
            for a in q:
                q[a][k] = r[a]
    return q


# ==========================================================================
def _seixo(F, L, q, k):
    """Seixo de rio: a luz fria da cena azulava o granito. Cinza morno, liso e um pouco mais escuro no lado da terra."""
    r = PT.ruido(L, 16, 881, 3, texel=F.passo)
    g = q["cor"].mean(1, keepdims=True)
    c = PT.mix(np.broadcast_to(lin("#7F7767"), (len(L), 3)) * np.clip(g / .245, .35, 1.7), lin("#6B5B44"), .26 * np.clip(.4 + r, 0, 1))
    q["cor"] = np.where(k[:, None], c, q["cor"])
    q["rug"] = np.where(k, .74 + .06 * r, q["rug"])


def prop(nm, F, c):
    import props as PR
    cor, rug, met, h = getattr(PR, "pintor_" + nm)(c)
    q = PT.saida(cor, rug, h, met)
    L, m = c["loc"], c["mat"]
    if nm == "pedra":
        _seixo(F, L, q, np.ones(len(L), bool))
    if nm == "bolsa":
        k = m == "pedra"
        q["cor"] = np.where(k[:, None], q["cor"], q["cor"] * [.92, .94, .86])
        _seixo(F, L, q, k)
        r = PT.ruido(L, 26, 882, 3, texel=F.passo)
        PT.pinta(q, "#4A301D", .30 * (~k) * liso(-120, -190, L[:, 2] + 24 * r))      # fundo pousado no chão
        PT.pinta(q, "#8B7452", .26 * (~k) * liso(-165, -195, L[:, 2] + 18 * r))
        q["cor"] = PT.mix(q["cor"], q["cor"] * .45, np.clip(1 - .5 * F.perto - .5 * F.longe, 0, 1) * .6)
    if nm == "funda":                                         # lã crua de uso: a mão e a pedra escurecem, o resto amarela
        r = PT.ruido(L, 45, 883, 3, texel=F.passo)
        q["cor"] = q["cor"] * [1., .955, .86]
        PT.pinta(q, "#8A7450", .22 * np.clip(.5 + r, 0, 1))
        if F.leve:                                            # corda de 12 com pontos de 5: gomo largo no lugar da trança
            g = np.sin(L[:, 2] * 2 * np.pi / 30 + L[:, 1] * .3)
            q["cor"] = q["cor"] * (1 + .16 * g)[:, None]
    return q
