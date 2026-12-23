"""Martim Peres: que superfície vai em cada peça e onde o ofício gastou. Os pintores estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dele."""
import numpy as np

from comum import pintura as PT
from comum.malha import lin, liso

# fotos de materiais.png: (título, azimute, altura, alvo, largura em m, luz)
CENTRO_X = 0.
LARGURA = 2.0
CLOSES = [("rosto", 14, 0, (0, -.20, 1.63), .32, ""), ("chapéu: trança e aba comida", 28, 34, (0, -.16, 1.74), .56, ""), ("túnica: ombro desbotado, papo e cinto", 20, 8, (0, -.12, 1.25), .66, ""), ("barra: terra, palha, pano puído", 200, 8, (0, .05, .90), .56, ""),
          ("fita da Aldonça", 30, 12, (.02, -.36, 1.02), .24, ""), ("dentes do forcado", 28, 46, (.38, -.98, .74), .50, ""), ("calça, joelheira e tornozelo", 25, 8, (0, -.10, .36), .72, ""), ("mão direita e cabo", -30, 20, (-.26, -.12, 1.08), .40, "")]
CLOSES_LEVE = [("rosto", 14, 0, (0, -.20, 1.64), .40, ""), ("túnica e fita", 20, 8, (0, -.2, 1.15), .90, ""), ("pernas", 25, 8, (0, -.10, .40), .90, ""), ("costas", 200, 10, (0, 0, 1.20), .90, "")]

I = {}
CY, ZC, Z_BARRA, Z_CALCA = -34., 1085., 770., 190.
ROSTO = dict(fecha=.45, sobr=1744., boca=(23., 1664.), nariz=1690., y_nariz=-169., frente=-80., x_orelha=70., labio=(3.4, 4.8), palpebra=7.0, cilio=3.6, cilio_b=4.4,
             cor_labio="#94594A", corado="#A5604A", testa="#C79C80", frio="#987261", sol=.42)


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"])


def _cores(k):
    d = I["p"][k]
    return lin(d["base"]), lin(d["vale"]), lin(d["crista"])


# terra ruim: castanho cinzento. O burel da Maria é ocre, feltro e sem fio à vista; este é sarja rala, mais fria, com o fio aparecendo
BARRO = dict(base="#88694A", vale="#4E3825", crista="#9C7E5E", desbotado="#A9906F", avesso="#5A4430")


def barro(F, f=None, avesso=False):
    F.cores = _cores("barro")
    f = PT.dobra(F, *F.cores) if f is None else f
    b, v, c = (lin(BARRO[k]) for k in ("base", "vale", "crista"))
    if avesso:
        b = lin(BARRO["avesso"])
        v, c = b * .5, b * 1.25
    return PT.la_rala(F, b, v, c, f)


def tunica(F, nm):
    x, y, z = F.P.T
    ax = np.abs(x)
    J = I["junta"]
    if nm in ("tunica_corpo",) or nm[:6] == "manga_":         # corpo e manga se atravessam no ombro: a sombra de um no outro viraria mancha
        w = liso(1340, 1385, z) * (liso(165, 190, ax) if nm == "tunica_corpo" else liso(290, 255, ax))
        F.perto, F.longe = F.perto + (np.maximum(F.perto, .97) - F.perto) * w, F.longe + (np.maximum(F.longe, .95) - F.longe) * w
        F.longe = .25 + .75 * F.longe
    av = "avesso" in nm or "boca" in nm
    q = barro(F, avesso=av)
    if av:
        return q
    r, r2 = PT.ruido(F.P, 62, 501, 3, texel=F.passo), PT.ruido(F.P, 16, 502, 3, texel=F.passo)
    d_ = lin(BARRO["desbotado"])
    # sol: vem de cima; ombro, alto do braço, pouco no alto do papo e das costas. O fundo da ruga guarda a cor velha
    tom = np.clip(q["cor"].mean(1, keepdims=True) / lin(BARRO["base"]).mean(), .3, 1.4)
    cima = liso(.05, .75, F.N[:, 2])
    if nm == "tunica_corpo":
        k = .78 * liso(1425, 1505, z + 16 * r) + .20 * liso(1330, 1450, z) * (y > CY)
    elif nm[:6] == "manga_":
        k = .74 * cima * liso(600, 260, ax + 30 * r) + .10
    elif nm == "tunica_papo":
        k = .16 * liso(1180, 1330, z)
    else:
        k = .12 * liso(1050, 900, z)
    q = PT.gasto(q, np.clip(k * (.85 + .25 * r), 0, .85), d_ * tom)
    if nm[:6] == "manga_":                                    # cotovelo ralo e punho encardido
        xe = J["LeftForeArm"][0]
        co = np.exp(-((ax - xe) / 44) ** 2) * liso(-.2, .5, F.N[:, 1])
        q = PT.gasto(q, .42 * co * (.8 + .4 * r2), d_ * 1.02 * tom, .90)
        PT.pinta(q, "#5C4630", .34 * liso(555, 597, ax) * (.7 + .5 * r))
        d = PT.bainha_uv(F, "alto") if False else np.abs(ax - 597)
        q["cor"] = q["cor"] * (1 - .28 * PT.g_(d, 12, 1.5 if not F.leve else 4))[:, None]
    if nm == "tunica_corpo":                                  # sal de suor na nuca e entre as espáduas
        s = np.exp(-((z - 1440) / 70) ** 2 - (x / 60) ** 2) * (y > CY)
        PT.pinta(q, "#6B5238", .26 * s * (.7 + .5 * r))
    if nm[:12] == "tunica_barra" or nm[:12] == "tunica_beira":
        d, a = PT.bainha(F, lambda m: m[:, 2] < 800, (0, CY))
        d = np.minimum(d, 200)
        q = PT.beira(F, q, d, a, 12., "#C0B08C", 1.4, .85)
        # puído: a dobra da barra já se abriu em fio claro, em dentes desiguais
        n = PT.ruido(np.c_[a, z * .2], 9, 503, 2, texel=F.passo)
        pu = liso(8.5, .5, d + 5.5 * n) * liso(-.45, .35, PT.ruido(np.c_[a, a * 0], 95, 504, 2))
        fi = PT.ruido(np.c_[a, d], 1.5 if not F.leve else 4, 505, 1, (1, 7))
        PT.pinta(q, "#B59C78", .66 * pu * (.55 + .45 * np.clip(fi, -1, 1)))
        q["cor"] = q["cor"] * (1 - .42 * pu * liso(.25, .9, -fi))[:, None]
        q["h"] = q["h"] - .5 * pu + .3 * pu * fi
        q = PT.poeira(F, q, Z_BARRA - 14, 150, "#8F7E62", .66)
        res = liso(.45, .95, PT.ruido(np.c_[a, z], 24, 506, 3, (1, 1.6), F.passo)) * liso(900, 800, z)      # terra seca que respingou
        PT.pinta(q, "#5E4A33", .62 * res)
        q["h"] = q["h"] + .4 * res
        q = PT.palhinhas(F, q, np.c_[a, z], .34 * liso(905, 800, z))
    return q


def calca(F, nm):
    """Lã cinza de trama aberta, dois fios de cinza diferente: lê-se como outro pano mesmo ao lado da túnica."""
    F.cores = _cores("burel")
    b, v, c = (x * [.98, 1., 1.] for x in F.cores)
    f = PT.dobra(F, *F.cores)
    q = PT.la_aberta(F, b, v, c, 2.6, .95, f)
    if "boca" in nm:
        return q
    x, y, z = F.P.T
    J = I["junta"]
    r = PT.ruido(F.P, 34, 511, 3, texel=F.passo)
    me = PT.ruido(np.c_[F.u, F.v], 3.2 if not F.leve else 11, 512, 2, (1, 8), F.passo)       # mescla: risco claro e escuro ao longo do fio
    q["cor"] = q["cor"] * (1 + .12 * np.clip(me, -1.2, 1.2))[:, None]
    kz, kx, ky = J["LeftLeg"][2], J["LeftLeg"][0], J["LeftLeg"][1]
    jo = np.exp(-((z - kz + 12) / 58) ** 2 - ((np.abs(x) - kx) / 42) ** 2) * liso(ky + 10, ky - 30, y)
    q = PT.gasto(q, .70 * jo * (.85 + .3 * r), lin(I["p"]["burel"]["joelho"]), .87)
    PT.pinta(q, "#8A7858", .34 * jo * liso(.0, .7, r + .1))   # terra de ajoelhar
    pe = np.exp(-((z - Z_CALCA - 12) / (1.5 if not F.leve else 4)) ** 2)
    q["cor"] = q["cor"] * (1 - .30 * pe)[:, None]
    X = np.c_[np.arctan2(np.abs(x) - kx, -(y - ky)) * 55, z]
    q = PT.poeira(F, q, Z_CALCA, 105, "#8B7B60", .62)
    return PT.palhinhas(F, q, X, .20 * liso(330, 210, z))


def linhos(F, nm):
    F.cores = _cores("linho")
    b, v, c = F.cores
    q = PT.linho(F, b, v * .82, c, None, .92, 1.3, .5)
    r = PT.ruido(F.P, 20, 521, 3, texel=F.passo)
    if nm[:5] == "punho":
        PT.pinta(q, "#8A7450", .34 * (.6 + .6 * r) * liso(596, 620, np.abs(F.x)))
        d = np.abs(np.abs(F.x) - 624)
        PT.pinta(q, "#E0D6BE", .5 * liso(3.5, .3, d + 1.5 * r))
    else:
        PT.pinta(q, "#A08A5E", .38 * (.6 + .5 * r))
    return q


def fita(F, nm):
    """Seda gasta: o único pano que brilha nele. Rosa velho, mais vermelho e mais claro que a pele, com ourela e canelado fino."""
    p = I["p"]["fita"]
    F.cores = _cores("fita")
    f = PT.dobra(F, *F.cores)
    b, v, c = lin("#C27A60"), lin("#743C2E"), lin("#EBBFA3")
    r = PT.ruido(F.P, 9, 531, 3, texel=F.passo)
    cor = PT.mix(np.broadcast_to(b, (len(F), 3)), v, np.clip(-f, 0, 1) ** .8 * .50)
    cor = PT.mix(cor, c, np.clip(f, 0, 1) * .75)
    eb, ea = PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir")
    ev, ew = PT.bainha_uv(F, "baixo"), PT.bainha_uv(F, "alto")
    larg_u = (eb + ea).mean() < (ev + ew).mean()
    e = np.minimum(eb, ea) if larg_u else np.minimum(ev, ew)
    s = F.v if larg_u else F.u
    k = 1 if not F.leve else 2.5
    lustro = PT.ruido(np.c_[s, e], 7 * k, 532, 2, (1, 4))     # a seda acende em faixa atravessada
    cor = PT.mix(cor, c * 1.02, .16 * liso(-.6, 1.2, lustro))
    if nm != "fita_no":
        cor = cor * (1 - .34 * PT.g_(e, 2.0 * k, .6 * k))[:, None]      # ourela
        cor = PT.mix(cor, c, .60 * liso(1.6 * k, .6 * k, e))
    can = np.sin(2 * np.pi * s / 1.1) if not F.leve else 0 * s
    ao = .4 * F.perto + .6 * F.longe
    cor = PT.mix(cor, v * .7, np.clip(1 - ao, 0, 1) * .55)
    gasto = liso(.35, .9, F.curva * 3 + .4 * r)
    cor = PT.mix(cor, c * .96, .35 * gasto)
    del p
    return PT.saida(cor, np.clip(.40 + .10 * gasto - .06 * np.clip(lustro, 0, 1), .32, .60), .05 * can + .20 * r)


def couro(F, nm):
    p = I["p"]["couro"]
    sup = np.array(F.nomes)[F.sup]
    q = PT.couro(F, p, .60, tira=nm == "cinto")
    x, y, z = F.P.T
    if nm == "cinto":
        PT.pinta(q, p["ponta_nova"], .55 * liso(ZC - 30, ZC - 70, z))
        m = sup == "madeira"
        if m.any():
            t = PT.ruido(F.P, 3, 541, 2)
            q["cor"][m] = (lin("#8C6B42") * (1 + .25 * t)[:, None])[m]
            q["rug"][m] = .48
        return q
    if nm[:4] == "tira":
        return q
    r = PT.ruido(F.P, 9, 7, 3, texel=F.passo)
    q = PT.gasto(q, liso(-160, -205, y) * liso(10, 24, z) * (.45 + .40 * r), lin(p["quina"]) * .95, .70)
    q["cor"] = q["cor"] * [.86, .90, .90]
    q = PT.terra_no_calcado(F, q, 10., 1.05)
    ba = liso(34, 12, z + 10 * r)                             # barro seco na gáspea: anda na lavra
    PT.pinta(q, "#7F6A4B", .50 * ba)
    q["rug"] = q["rug"] + (.95 - q["rug"]) * .8 * ba
    return q


# ==========================================================================
def cabeca(F):
    import pecas as PE
    p = I["p"]["pele"]
    c = I["olho"]["olho_E"][0]
    M = dict(ROSTO, olho=(c[0] + .4, c[2] + 1.6), base=lin(p["base"]), queimado=lin(p["queimado"]))
    F.longe = .45 + .55 * F.longe                             # a aba já faz a sombra dela em cena: pintada também, o rosto some no escuro
    q = PT.rosto(F, M, homem=True)
    x, y, z = F.P.T
    ax, g = np.abs(x), PT.g_
    n = PT.ruido(F.P, 24, 551, 3, texel=F.passo)
    fr = liso(-80, -108, y)
    # sol de um lado só do dia: do nariz para baixo, igual em tudo, sem ilha escura; a testa debaixo da aba ficou clara
    sol = liso(1742, 1712, z + 3 * n) * liso(1560, 1600, z)
    PT.pinta(q, "#AE7354", .34 * sol)
    PT.pinta(q, p["sob_o_chapeu"], .55 * liso(1752, 1768, z + 2 * n) * fr)
    PT.pinta(q, "#A9604A", np.clip(.20 * g(z, 1690, 16) * liso(-148, -164, y) * liso(20, 9, ax) + .14 * g(z, 1692, 22) * g(ax, 46, 22) * fr, 0, .4))
    PT.pinta(q, p["queimado"], .30 * liso(-20, 20, y) * liso(1660, 1600, z))      # nuca
    # barba de quatro dias: ponta curta, rala, mais grisalha no queixo
    li_ = 1676 + .9 * np.maximum(ax - 28, 0)
    ba = liso(li_ + 6, li_ - 8, z + 2 * n) * liso(1562, 1596, z) * liso(-30, -62, y)
    ba = np.maximum(ba, g(z, 1677, 5.5) * g(ax, 0, 24) * liso(-120, -135, y))
    ba = np.clip(ba * (1 - .95 * g(ax, 0, 19) * g(z, 1664, 6)), 0, 1)
    PT.barba_rala(F, q, ba * (.75 + .25 * n), "#54483D", "#87695A", 1.6, .42)
    if not F.leve:
        PT.pinta(q, "#A39A8E", .20 * ba * g(ax, 0, 18) * liso(1650, 1635, z))
    w = 1. if not F.leve else 2.1
    L = .55 * sum(g(z - .02 * ax, zz + 1.2 * np.sin(x * .08 + zz), .8 * w) for zz in (1757, 1765)) * liso(40, 22, ax) * fr
    L = L + .55 * sum(g(z, c[2] + dz + (ax - 46) * dz * .11, .7 * w) for dz in (-4, 0, 4)) * liso(46, 50, ax) * liso(63, 55, ax)
    L = L + (.75 + .30 * (x < 0)) * g(ax - 19.5 - .42 * (1690 - z), 0, 1.7 * w) * liso(1652, 1664, z) * liso(1695, 1682, z) * fr
    L = np.clip(L, 0, 1.2)
    q["cor"] = q["cor"] * (1 - .16 * L)[:, None]
    q["h"] = q["h"] - .32 * L
    q["cor"] = q["cor"] * (1 - .08 * g(ax, 45 + .12 * (1700 - z), 9) * g(z, 1678, 18) * fr)[:, None]      # bochecha funda, em sombra larga
    u = np.clip((ax - 11) / 40, 0, 1)                         # pelo miúdo em volta da sobrancelha
    zs = 1744.5 + 3 * np.sin(np.pi * (.10 + .7 * u)) - 5 * u
    fio = PT.ruido(np.c_[ax - .9 * (z - zs), z + .5 * ax], 1.6 * (2 if F.leve else 1), 452, 1, (1, 4))
    PT.pinta(q, lin(I["p"]["cabelo"]["base"]) * [.8, .7, .6], .60 * np.exp(-((z - zs) / 4.6) ** 2) * liso(8, 14, ax) * liso(56, 48, ax) * fr * np.clip(.62 + .6 * fio, 0, 1))
    PT.boca_entreaberta(F, q, M)
    f = PT.ruido(np.c_[np.where(ax > 55, y + .4 * z, x), z], 2., 12, 2, (1, 5))
    k = liso(-3.5, 3.5, PE.campo_cabelo(F.P.astype(float) / 1000) * 1000 + 3.2 * f)
    PT.pinta(q, lin(I["p"]["cabelo"]["raiz"]) * 1.4, .88 * k)
    return q


def mao(F, nm):
    p = I["p"]["pele"]
    q = PT.mao(F, I["junta"], I["ponta"], lin(p["base"]), lin(p["queimado"]), .42, unha="#C09A84", sujo="#4A3828", pelo=("#5A4A3A", .20))
    x, z = np.abs(F.x), F.z
    r = PT.ruido(F.P, 12, 561, 2, texel=F.passo)
    pu = I["junta"]["LeftHand"][0]
    PT.pinta(q, "#5B4630", .20 * liso(pu + 70, pu + 150, x) * (.6 + .5 * r))      # terra na ponta dos dedos
    del z
    return q


def cabelo(F, nm):
    p = I["p"]["cabelo"]
    if nm == "sobrancelha":
        q = PT.sobrancelha(F, p)
        q["cor"] = q["cor"] * ([.70, .60, .50] if F.leve else [.80, .69, .58])
        return q
    if nm == "cabelo_mechas":
        return PT.cabelo(F, p, .8)
    q = PT.penteado(F, p, (0, -45, 1560), (0, -45, 1735), cinza=.30)      # liso, cai do alto da cabeça
    m = np.exp(-((F.z - (1789 + .105 * (F.y + 55))) / 7.) ** 2)            # anel que o chapéu apertou
    q["cor"] = q["cor"] * (1 - .30 * m)[:, None] * [1., .93, .84]
    return q


def peca(nm, F):
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        c, r = I["olho"][nm]
        q = PT.olho(F, np.array(c) - [0, 0, .8], r, "#8F8A7C" if F.leve else "#6B665C", (-.27, .12))
        PT.pinta(q, "#A3705A", .85 * liso(9.8, 12.2, np.sign(c[0]) * (F.x - c[0])))      # canto de fora: a pálpebra abre demais e mostraria um fundo escuro
        return q
    if nm[:3] == "mao":
        return mao(F, nm)
    if nm[:9] == "tornozelo":
        p = I["p"]["pele"]
        q = PT.pele_base(F, lin(p["base"]), lin(p["queimado"]), .10, 105)
        r = PT.ruido(F.P, 18, 562, 3, texel=F.passo)
        PT.pinta(q, "#7F6A4B", .34 * liso(150, 80, F.z + 16 * r))
        return q
    if nm[:6] == "cabelo" or nm == "sobrancelha":
        return cabelo(F, nm)
    if nm[:6] == "tunica" or nm[:5] == "manga":
        return tunica(F, nm)
    if nm[:5] == "calca":
        return calca(F, nm)
    if nm[:4] == "fita":
        return fita(F, nm)
    if nm == "cinto" or nm[:6] == "sapato" or nm[:5] == "tira_":
        return couro(F, nm)
    if nm == "forro":
        return forro(F, np.array(F.nomes)[F.sup])
    return linhos(F, nm)


def forro(F, s):
    """Verso das faces: o mesmo pano, na sombra."""
    q = PT.saida(F.cv * 1.1, .95)
    for x in np.unique(s):
        k = s == x
        G = F.so(k)
        G.leve = True
        f = np.full(len(G), -.40, np.float32)
        r = None
        if x[:5] == "barro":
            r = barro(G, f, True)
        elif x == "burel":
            G.cores = _cores("burel")
            r = PT.la_aberta(G, *G.cores, 2.6, .95, f)
        elif x == "linho":
            r = PT.linho(G, *_cores("linho"), f)
        elif x == "couro":
            r = PT.couro(G, I["p"]["couro"])
        elif x == "cabelo":
            r = PT.penteado(G, I["p"]["cabelo"], (0, -45, 1560), (0, -45, 1735))
        elif x == "fita":
            r = PT.saida(np.broadcast_to(lin("#8E5548"), (len(G), 3)).copy(), .5)
        if r:
            for a in q:
                q[a][k] = r[a]
    return q


# ==========================================================================
def prop(nm, F, c):
    import props as PR
    cor, rug, met, h = getattr(PR, "pintor_" + nm)(c)
    q = PT.saida(cor, rug, h, met)
    L, m = c["loc"], c["mat"]
    if nm == "forcado":
        # galho que dorme ao relento: fora das pegas a madeira prateou; amarelo só onde a mão e o feno passam
        s = L[:, 2] + 440
        r = PT.ruido(L, 70, 571, 3, texel=F.passo)
        ri = PT.ruido(L * [1, 1, .06], 3.2, 572, 2, texel=F.passo)
        pg = liso(60, 180, s) * liso(1110, 960, s)
        cz = np.clip((1 - pg) * (.62 + .35 * r) + .20, 0, .85) * liso(1690, 1640, s)
        g = q["cor"].mean(1, keepdims=True)
        q["cor"] = PT.mix(q["cor"], g * lin("#A79C86") / lin("#A79C86").mean() * 1.04, .60 * cz)
        q["cor"] = q["cor"] * (1 - .22 * np.clip(ri, 0, 1.2) * (1 - .6 * pg))[:, None]
        PT.pinta(q, "#6A4C2C", .42 * pg * (.8 + .2 * r))
        if F.leve:
            fi = liso(1645, 1672, s)
            PT.pinta(q, I["p"]["madeira"]["queimado"], .55 * fi)
    if nm == "chapeu":
        k = m == "palha"
        b, v, c_ = _cores("burel")                            # fita: o fio de 1,2 do pintor avulso pica no atlas; aqui é lã em mescla
        n = PT.ruido(L, 14, 583, 3, texel=F.passo) + .7 * PT.ruido(L * [1, 1, .3], 4, 584, 2, texel=F.passo)
        q["cor"][~k] = PT.mix(q["cor"], PT.mix(np.broadcast_to(b * .92, (len(L), 3)), v, .55 * liso(.0, -1.1, n)) * (1 + .16 * n)[:, None], .82 * np.ones(len(L)))[~k]
        r = np.hypot(L[:, 0], L[:, 1])
        n, n2 = PT.ruido(L, 60, 581, 3, texel=F.passo), PT.ruido(L, 18, 582, 3, texel=F.passo)
        # trança: puxa o contraste que o pintor comum já tem, para as voltas se lerem de longe
        t = q["cor"][:, 1] / max(float(np.median(q["cor"][k, 1])), 1e-4)
        q["cor"][k] = (q["cor"] * np.clip(t, .3, 1.5)[:, None] ** (.55 if not F.leve else .9))[k]
        g = q["cor"].mean(1, keepdims=True)
        # velho: sol no alto da aba e da copa (cinza-palha), encardido de mão na beira da frente e suor no pé da copa
        so = np.clip(liso(.2, .8, F.N[:, 2]) * (.55 + .4 * n), 0, 1)
        q["cor"] = PT.mix(q["cor"], g * lin("#C9B486") / lin("#C9B486").mean() * 1.06, (.62 * so * k)[:, None][:, 0])
        PT.pinta(q, "#8A6A38", .42 * k * liso(198, 226, r + 12 * n) * liso(20, -90, L[:, 1]) * (.7 + .5 * n2))
        PT.pinta(q, "#7A5C30", .40 * k * np.exp(-((r - 108 - 6 * n2) / 11) ** 2) * (L[:, 2] < 40))
        q["h"][k] = q["h"][k] * 1.35
        ao = .5 * F.perto + .5 * F.longe
        q["cor"] = PT.mix(q["cor"], q["cor"] * lin("#7E6230") / lin("#CBA75C"), np.clip(1 - ao, 0, 1) * .55 * k)
    return q
