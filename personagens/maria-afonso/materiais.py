"""Maria Afonso: que superfície vai em cada peça e onde o ofício gastou. Os pintores estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dela."""
import numpy as np

from comum import pintura as PT
from comum.malha import lin, liso

# fotos de materiais.png: (título, azimute, altura, alvo, largura em m, luz)
CENTRO_X = .20
LARGURA = 2.04                                               # a pá ocupa 1,8 m de lado a lado
CLOSES = [("rosto, cabelo e lenço", 14, 0, (0, -.18, 1.62), .32, ""), ("cabelo penteado, a 60 graus", 62, 8, (0, -.06, 1.63), .30, ""), ("avental: farinha no colo, remendo", 14, 10, (-.02, -.24, .86), .60, ""), ("burel: crista e fundo de prega", 200, 8, (0, .1, .72), .66, ""),
          ("mão, cabo e marca de forno", -28, 34, (-.24, -.20, 1.04), .34, ""), ("disco da pá", 30, 48, (.88, -.78, .80), .46, ""), ("peito, carimbo e rolo", 26, 6, (.06, -.22, 1.24), .46, ""), ("barra, saia de baixo e sapatos", 25, 10, (0, -.12, .20), .64, "")]
CLOSES_LEVE = [("rosto", 14, 0, (0, -.18, 1.62), .36, ""), ("avental", 14, 8, (0, -.2, .90), 1.0, ""), ("mãos e cabo", 10, 34, (-.08, -.28, 1.0), .60, ""), ("costas", 200, 10, (0, 0, 1.20), .90, "")]

I = {}
ZC, CY, Z_BARRA, Z_BAIXO, Z_AV, Z_PEITO = 1080., -45., 170., 150., 500., 1372.
ROSTO = dict(olho=(29.8, 1651.5), sobr=1675., boca=(22., 1588.), nariz=1619., y_nariz=-157., frente=-78., x_orelha=68., labio=(4.8, 6.6), palpebra=6.4, cilio=4.4, cilio_b=4.8,
             cor_labio="#95523F", corado="#AC624A", testa="#CDA286", frio="#9C7562", sol=.20)


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"])


def _cores(k):
    d = I["p"][k]
    return lin(d["base"]), lin(d["vale"]), lin(d["crista"])


# ==========================================================================
# Os três panos: cru grosso e gasto (avental), fino e liso (lenço), lã batida (vestido)
# ==========================================================================
def cru(F, f, avesso=False):
    """Linho do avental: encorpado, lavado mil vezes. Mais cinza que creme, com o fundo da prega pardo; a trama quase só no relevo."""
    b, v, c = _cores("farinha")
    b = b * [.93, .92, .89]
    if avesso:
        b = lin(I["p"]["farinha"]["avesso"])
        v, c = b * .55, b * 1.12
    q = PT.linho(F, b, v * .80, c, f, .93, 1.5, .12)
    a, r = PT.ruido(F.P, 105, 401, 3), PT.ruido(F.P, 30, 402, 3, texel=F.passo)
    q["cor"] = PT.mix(q["cor"], q["cor"] * lin("#C9B68F") / lin("#DCD0B4"), .55 * np.clip(.6 * a + .5 * r, 0, 1))      # lavagem desigual, amarelada
    if not F.leve:                                            # amassado: vinco curto e fino de pano grosso
        w = PT.ruido(F.uv + 9 * np.c_[r, a], 30, 403, 2, (1.7, 1), F.passo)
        k = np.exp(-(w / .055) ** 2) * liso(.0, .7, a + r)
        q["cor"] = q["cor"] * (1 - .07 * k)[:, None]
        q["h"] = q["h"] - .35 * k + .8 * PT.ruido(F.P, 26, 404, 2)
    return q


def fino(F, f=None):
    """Linho do lenço: fio de 0,9, passado e puxado, liso, com brilho seco na crista. Mais frio e mais claro na beira que o avental."""
    b, v, c = _cores("linho")
    F.cores = (b, v, c)
    f = PT.dobra(F, b, v, c) if f is None else f
    q = PT.linho(F, b * [.98, 1., 1.05], v * .82, c * [1., 1., 1.02], f, .86, .9, .14)
    q["rug"] = q["rug"] - .08 * np.clip(f, 0, 1)
    q["h"] = q["h"] * .8
    return q


def grosso(F, f=None):
    """Linho comum: camisa, rolos, tira, alça, cordões."""
    b, v, c = _cores("linho")
    F.cores = (b, v, c)
    return PT.linho(F, b, v * .82, c, f, .92, 1.3, .6)


CODEA = dict(base="#A07140", vale="#573A1E", crista="#BC8C58")      # 3 graus para o amarelo: a luz quente empurra para o ruivo, que é dos Gil


def codea(F, avesso=False, f=None):
    F.cores = _cores("codea")
    b, v, c = (lin(CODEA[k]) for k in ("base", "vale", "crista"))
    if avesso:
        b = lin(I["p"]["codea"]["avesso"]) * [.92, 1., 1.05]
        F.cores = (b, b * .5, b * 1.3)
        v, c = b * .5, b * 1.25
    return PT.burel(F, b, v, c, f)


# ==========================================================================
def avental(F, nm):
    x, y, z = F.P.T
    a = np.arctan2(x, -(y - CY))
    b, v, c = _cores("farinha")
    G = F.so(np.ones(len(F), bool))
    G.cv = F.cv0
    fr = np.clip(F.h0 / 2.2, -1.2, 1.2) * liso(70, 45, np.abs(z - ZC))        # franzido da tira, desenhado pelo Modelador
    f = np.clip(PT.dobra(G, b, v, c) + 1.1 * fr, -1.3, 1.3)
    F.h0 = F.h0 * liso(70, 45, np.abs(z - ZC))
    q = cru(F, f, nm == "avental_avesso")
    r1, r2 = PT.ruido(F.P, 60, 411, 3, texel=F.passo), PT.ruido(F.P, 16, 412, 3, texel=F.passo)
    lim = np.radians(108)
    if nm == "avental_saia":                                  # bainha de 14 pela conta do molde: embaixo e dos dois lados
        zb = Z_AV + 4 * np.sin(a / lim * 5 + 1) - 25 * liso(.45, 1, a / lim) - 6 * liso(-.6, -1, a / lim)
        db, dl = z - zb, (lim * .95 - np.abs(a)) * 220
        d = np.where(z > ZC - 30, 99, np.minimum(db, dl))
        q = PT.beira(F, q, np.maximum(d, 0), np.where(db < dl, a * 235, z), 14., "#F2EAD8", 1.3, .30)
    if nm == "avental_peito":
        n = np.bincount(F.ilha.astype(int) - F.ilha.min())
        gr = F.ilha == F.ilha.min() + n.argmax()
        d = np.minimum(np.minimum(PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir")), PT.bainha_uv(F, "alto"))
        q = PT.beira(F, q, np.where(gr, d, 4.), np.where(np.abs(x) > 140, z, x), 12., "#F2EAD8", 1.0, .25)
    if nm != "avental_avesso":
        # cor de uso: onde o cabo apoia e a mão limpa, o pano fica pardo e liso; a farinha vem por cima
        us = np.exp(-((z - 960) / 95) ** 2 - ((x + 20) / 165) ** 2)
        PT.pinta(q, "#B49F78", .30 * np.clip(us * (.8 + .5 * r1), 0, 1))
        q["rug"] = q["rug"] - .07 * us
        ba = liso(150, 20, z - Z_AV + 34 * r1) * (nm == "avental_saia")      # pó de chão e cinza na metade de baixo
        PT.pinta(q, "#A08E6C", .30 * ba * (.75 + .4 * r2))
        # carvão: a borda do disco encosta de vez em quando; riscos curtos, à esquerda
        ri = PT.ruido(np.c_[x + .25 * z, z - .25 * x], 11, 413, 2, (7, 1), F.passo)
        ca = np.exp(-((z - 700) / 90) ** 2 - ((x - 95) / 70) ** 2) * liso(.55, 1.0, ri)
        PT.pinta(q, "#6E5E48", .16 * ca)
        # farinha: nuvem no colo, linha presa na tira, e o arrasto das duas mãos, que desce e se desfaz
        colo = np.exp(-((z - 930) / 105) ** 2 - ((x + 6) / 150) ** 2)
        tira = PT.g_(z, ZC - 14, 20) * liso(205, 120, np.abs(x)) + .6 * PT.g_(z, ZC + 22, 16) * liso(180, 100, np.abs(x))
        ar = PT.ruido(np.c_[x + .10 * (z - 800), z], 15 if not F.leve else 26, 414, 2, (1, 7 if not F.leve else 2.5), F.passo)
        mao = sum(k * np.exp(-((x - x0 - .12 * (z - 800)) / 46) ** 2 - ((z - z0) / 80) ** 2) for x0, z0, k in ((-128, 800, 1.), (138, 850, .6)))
        k = .62 * colo + .60 * tira + mao * np.clip(.50 + .55 * ar, 0, 1) + .22 * np.exp(-((z - 1230) / 60) ** 2 - ((x - 20) / 110) ** 2)
        PT.farinha(F, q, np.clip(k * liso(-1.1, .1, f), 0, .95))      # some no fundo da prega
    return q


def vestido(F, nm):
    x, y, z = F.P.T
    ax = np.abs(x)
    if nm in ("vestido_corpo", "vestido_gola") or nm[:5] == "manga":      # corpo e manga se atravessam no ombro: a sombra de um no outro viraria mancha
        w = liso(1330, 1375, z) * (liso(150, 172, ax) if nm[:5] != "manga" else liso(262, 235, ax))
        F.perto, F.longe = F.perto + (np.maximum(F.perto, .97) - F.perto) * w, F.longe + (np.maximum(F.longe, .95) - F.longe) * w
        F.longe = .25 + .75 * F.longe                         # em T-pose o braço erguido tira luz do lado
    if nm == "vestido_saia":
        F.cv, F.h0 = F.cv0, F.h0 * 0
    f = None
    if nm == "vestido_saia":                                  # na frente a malha é quase lisa: a prega gorda que nasce sob o avental é pintada e entra no relevo
        a = np.arctan2(x, -(y - CY))
        n = PT.ruido(np.c_[a * 235 + .05 * (z - 400) * np.sin(3 * a), z], 62, 422, 1, (1, 11)) * liso(2.1, 1.4, np.abs(a)) * liso(620, 380, z)
        b, v, c = _cores("codea")
        G = F.so(np.ones(len(F), bool))
        f = np.clip(PT.dobra(G, b, v, c) + 1.15 * n, -1.2, 1.2)
        F.h0 = F.h0 + 3.2 * n
    q = codea(F, nm == "saia_avesso", f)
    if nm == "saia_avesso":
        return q
    r = PT.ruido(F.P, 55, 421, 3, texel=F.passo)
    sol = {"vestido_corpo": liso(1330, 1450, z), "manga_E": liso(1400, 1450, z) * .9, "manga_D": liso(1400, 1450, z) * .9}.get(nm, 0)
    q = PT.gasto(q, .34 * sol * (.8 + .4 * r), np.clip(q["cor"].mean(1, keepdims=True) * lin("#C29C70") / lin("#C29C70").mean() * 1.22, 0, 1))
    if nm[:5] == "manga" or nm == "vestido_corpo":            # pó no peito e na manga: pouco, de sacudir o pano
        PT.farinha(F, q, .11 * np.exp(-((z - 1390) / 50) ** 2) * (y < -60) if nm == "vestido_corpo" else .13 * liso(345, 400, ax) * (F.N[:, 2] > 0), X=F.P * 2.2)
    if nm == "vestido_saia":
        d, a = PT.bainha(F, lambda m: m[:, 2] < 200, (0, CY))
        d = np.minimum(d, np.abs(z - Z_BARRA))
        q = PT.beira(F, q, d, a, 14., "#7E5C36", 1.5, .30)
        PT.farinha(F, q, .11 * liso(545, 440, z) * liso(330, 450, z) * (y < CY), X=F.P * 1.8)      # o que cai do avental
        q = PT.poeira(F, q, Z_BARRA, 72, "#8E7A58", .40)
    return q


def lenco(F, nm):
    x, y, z = F.P.T
    q = fino(F)
    r = PT.ruido(F.P, 26, 431, 3, texel=F.passo)
    if nm in ("lenco", "lenco_barra"):
        te = liso(-85, -125, y) * liso(1752, 1732, z)
        PT.pinta(q, "#A08E68", .34 * te * (.7 + .5 * r))      # suor da boca do forno
        PT.pinta(q, "#8C7A56", .26 * np.exp(-((te - .45 + .22 * r) / .14) ** 2) * (te > .03))
        q["rug"] = q["rug"] - .06 * te
        PT.farinha(F, q, .26 * np.exp(-((x + 52) / 24) ** 2 - ((z - 1738) / 13) ** 2) * (y < -60))      # o dedo que empurra o lenço
    if nm == "lenco_pontas":
        d = np.minimum(PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir"))
        q["cor"] = q["cor"] * (1 - .16 * PT.g_(d, 7, 1.6 if not F.leve else 4))[:, None]
        q["h"] = q["h"] + .5 * liso(8, 5, d)
    if nm == "lenco_no":
        PT.pinta(q, "#9A8A66", .22 * (.6 + .5 * r))
    return q


def linhos(F, nm):
    x, y, z = F.P.T
    r = PT.ruido(F.P, 24, 441, 3, texel=F.passo)
    if nm[:4] == "meia":
        q = grosso(F, np.zeros(len(F), np.float32))
        q["cor"] = q["cor"] * .62
        return PT.poeira(F, q, 75, 110, "#8E7A58", .40)
    q = grosso(F)
    if nm == "camisa_gola":
        PT.pinta(q, "#A08C64", .30 * (.6 + .5 * r))
    if nm[:5] == "rolo_":                                     # volta puída e farinha presa nela
        al = liso(.05, .5, F.curva * 3 + .2 * r)
        q = PT.gasto(q, .34 * al, np.clip(q["cor"] * 1.2, 0, 1))
        PT.farinha(F, q, .42 * liso(-.3, .6, F.N[:, 2]))
    if nm in ("avental_tira", "avental_alca"):
        q["cor"] = q["cor"] * [.93, .90, .84]
        PT.pinta(q, "#8F7D58", .28 * np.clip(.3 + r, 0, 1))
        if nm == "avental_tira":
            PT.farinha(F, q, .55 * liso(-60, -140, y) * liso(215, 90, np.abs(x)))
    if nm == "saia_de_baixo":
        q = PT.poeira(F, q, Z_BAIXO, 45, "#8E7A58", .50)
    return q


def remendo(F):
    p = I["p"]["farinha"]
    b = lin(p["remendo"]) * [.90, .86, .78]
    q = PT.linho(F, b, b * .5, b * 1.18, np.zeros(len(F), np.float32), .92, 1.9, .9)
    d = np.minimum(np.minimum(PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir")), np.minimum(PT.bainha_uv(F, "baixo"), PT.bainha_uv(F, "alto")))
    q["cor"] = q["cor"] * (1 - .40 * liso(6, 1, d))[:, None]
    q["h"] = q["h"] + 1.0 * liso(3, 9, d)
    if F.leve:
        q["cor"] = PT.mix(q["cor"], lin("#6E5F45"), .80 * PT.cruz(F, 24, 8.5, 3.0))
    PT.farinha(F, q, .30 * liso(8, 30, d))
    return q


def sapato(F, nm):
    p = I["p"]["couro"]
    q = PT.couro(F, p, tira=False)
    if nm[:4] == "tira":
        return q
    r = PT.ruido(F.P, 9, 7, 3, texel=F.passo)
    q = PT.gasto(q, liso(-160, -212, F.y) * liso(10, 24, F.z) * (.40 + .40 * r), lin(p["quina"]) * 1.05, .68)
    q = PT.terra_no_calcado(F, q, 11., .75)
    # cai do avental: peito do pé e a costura da sola, nunca o lado inteiro
    pe = liso(.35, .85, F.N[:, 2]) * liso(16, 34, F.z) * liso(-55, -85, F.y)
    PT.farinha(F, q, np.clip(.30 * pe * (1 - .5 * liso(-150, -200, F.y)) + .34 * PT.g_(F.z, 13, 4 if not F.leve else 6) * (F.y < -20), 0, .6), "#D8CCB2", F.P * 2.4)
    return q


# ==========================================================================
def cabeca(F):
    import pecas as PE
    p = I["p"]["pele"]
    M = dict(ROSTO, base=lin(p["base"]), queimado=lin(p["queimado"]))
    q = PT.rosto(F, M)
    x, y, z = F.P.T
    ax = np.abs(x)
    g = PT.g_
    n, n2 = PT.ruido(F.P, 9, 111, 2, texel=F.passo), PT.ruido(F.P, 24, 451, 3, texel=F.passo)
    fr = liso(-78, -106, y)
    # calor de forno: maçã e nariz, em mancha de beira solta
    PT.pinta(q, "#A9583F", np.clip(.28 * g(z, 1615, 21) * g(ax, 47, 23) * fr * (1 + .15 * n2) + .22 * g(z, 1621, 14) * liso(20, 10, ax) * liso(-140, -156, y), 0, .55))
    if not F.leve:                                            # pano claro de sol e idade; pinta no queixo, à esquerda
        PT.pinta(q, "#9A6248", .16 * liso(.35, .9, n2 + .4 * n) * fr)
        PT.pinta(q, "#5A3526", .75 * liso(1.5, .9, np.hypot(x - 21, z - 1571)) * fr)
    w = 1. if not F.leve else 2.1
    L = sum(a * g(z, zz + 1.2 * np.sin(x * .09 + zz) - .0008 * x * x, .8 * w) for zz, a in ((1689, .7), (1697, .5))) * liso(42, 22, ax) * fr
    L = L + .7 * sum(g(z, 1652 + dz + (ax - 47) * dz * .11, .7 * w) for dz in (-4, -.5, 3)) * liso(46, 49, ax) * liso(61, 54, ax)
    L = L + (1. + .2 * (x > 0)) * g(ax - 17.5 - .42 * (1612 - z), 0, 1.5 * w) * liso(1578, 1589, z) * liso(1615, 1603, z) * fr
    L = L + .5 * g(z - .05 * ax, 1530, 1.8 * w) * liso(-30, -70, y) + .4 * g(z - .05 * ax, 1512, 1.6 * w) * liso(-30, -70, y)
    L = np.clip(L, 0, 1.5)
    q["cor"] = q["cor"] * (1 - .17 * L)[:, None]
    q["h"] = q["h"] - .34 * L
    # pelo miúdo em volta da sobrancelha: a peça solta deixa de parecer colada
    u = np.clip((ax - 13.5) / 35.5, 0, 1)
    zs = 1673.3 + 7 * np.sin(np.pi * (.12 + .68 * u)) - 5 * u
    fio = PT.ruido(np.c_[ax - .9 * (z - zs), z + .5 * ax], 1.6 * (2 if F.leve else 1), 452, 1, (1, 4))
    so = np.exp(-((z - zs) / 4.0) ** 2) * liso(9, 16, ax) * liso(54, 46, ax) * fr
    PT.pinta(q, lin(I["p"]["cabelo"]["base"]) * .9, .62 * so * np.clip(.62 + .6 * fio, 0, 1))
    # sob o cabelo a pele já é raiz: a beirada morre em fio, sem recorte
    f = PT.ruido(np.c_[np.where(ax > 55, y + .4 * z, x), z], 2., 12, 2, (1, 5))
    k = liso(-3.5, 3.5, PE.borda_cabelo(F.P.astype(float) / 1000) * 1000 + 3.2 * f)
    PT.pinta(q, lin(I["p"]["cabelo"]["raiz"]) * 1.4, .90 * k)
    q["h"] = q["h"] + .2 * k * f
    return q


MARCAS = [(548, -14, 13, 1.5, .16, 1.), (584, 2, 10, 1.2, -.20, .8), (629, -20, 12, 1.4, .10, .9)]      # borda do forno: só no direito


def mao(F, nm):
    p = I["p"]["pele"]
    base, quei = lin(p["base"]), lin(p["queimado"])
    q = PT.mao(F, I["junta"], I["ponta"], base, quei, .18, homem=False, unha="#D0A088", sujo="#6E4C38")
    x, y, z = np.abs(F.x), F.y, F.z
    r = PT.ruido(F.P, 34, 461, 3, texel=F.passo)
    dor = liso(-.2, .4, F.N[:, 2])
    J = I["junta"]
    pu = J["LeftHand"][0]
    fo = liso(490, 590, x) * liso(pu + 60, pu - 20, x)
    PT.pinta(q, "#AE664E", .30 * fo * np.clip(.6 + .5 * r, 0, 1))
    if nm == "mao_D":
        PT.marca_de_forno(F, q, MARCAS, -1)
    # farinha: presa no nó, na dobra e em volta da unha; no antebraço só um véu que acaba antes do cotovelo
    P = np.c_[x, y, z]
    no = np.zeros(len(F), np.float32)
    for d in ("Index", "Middle", "Ring", "Pinky"):
        for i, w in ((1, 13.), (2, 9.5), (3, 9.)):
            no = np.maximum(no, np.exp(-(np.linalg.norm(P - np.array(J[f"LeftHand{d}{i}"]), axis=1) / w) ** 2))
    ma = liso(pu - 25, pu + 45, x)
    vi = PT.ruido(F.P, 3.4, 463, 2, texel=F.passo)
    k = ma * (.30 + .10 * r + .10 * vi) + .34 * no * (.55 + .45 * dor) + .16 * ma * (1 - dor) + .12 * liso(540, pu, x) * (.5 + .4 * r) * dor
    # véu: a pele aparece por baixo; um pouco mais no nó e na ponta dos dedos, sem mancha recortada
    k = np.clip(k, 0, .75) * (.85 + .25 * vi)
    q["cor"] = PT.mix(q["cor"], lin("#E2D3BE"), .52 * k)
    q["rug"] = q["rug"] + (.92 - q["rug"]) * np.clip(1.5 * k, 0, 1)
    return q


def cabelo(F, nm):
    p = I["p"]["cabelo"]
    if nm == "sobrancelha":
        q = PT.sobrancelha(F, p)
        q["cor"] = q["cor"] * .80
        return q
    if nm == "cabelo_solto":
        return PT.cabelo(F, p, .8)
    # atrás da orelha a malha dobra sobre si e fecha a luz: sem a sombra pintada, o motor do jogo não mostra furo
    vao = liso(60, 66, np.abs(F.x)) * liso(-66, -56, F.y) * liso(-8, -18, F.y) * liso(1612, 1620, F.z) * liso(1664, 1656, F.z)
    F.perto, F.longe = F.perto + (np.maximum(F.perto, .92) - F.perto) * vao, F.longe + (np.maximum(F.longe, .85) - F.longe) * vao
    q = PT.penteado(F, p, (0, 60, 1600), (0, -45, 1640), cinza=.38)
    if nm == "cabelo":
        x, y, z = F.P.T
        ri = np.exp(-(x / (2.2 if not F.leve else 4)) ** 2) * liso(-95, -120, y)       # risca no meio
        PT.pinta(q, "#8A6048", .55 * ri)
        q["h"] = q["h"] - .8 * ri
    else:                                                     # atrás da orelha, no vão do lenço: a mesma massa, na sombra
        q["cor"] = q["cor"] * .72
    return q


def peca(nm, F):
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        c, r = I["olho"][nm]
        return PT.olho(F, np.array(c) - [0, 0, .5], r, "#93775A" if F.leve else "#5C4229", (-.27, .16))
    if nm[:3] == "mao":
        return mao(F, nm)
    if nm[:6] == "cabelo" or nm == "sobrancelha":
        return cabelo(F, nm)
    if nm in ("avental_saia", "avental_peito", "avental_avesso"):
        return avental(F, nm)
    if nm[:7] == "vestido" or nm[:5] == "manga" or nm == "saia_avesso":
        return vestido(F, nm)
    if nm[:5] == "lenco":
        return lenco(F, nm)
    if nm == "remendo":
        return remendo(F)
    if nm == "remendo_ponto":
        q = grosso(F, np.zeros(len(F), np.float32))
        q["cor"] = q["cor"] * lin("#7A6A4C") / lin("#C0B394")
        return q
    if nm[:6] == "sapato" or nm[:5] == "tira_":
        return sapato(F, nm)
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
        r = (cru(G, f, x.endswith("avesso")) if x[:7] == "farinha" else codea(G, x.endswith("avesso"), f) if x[:5] == "codea" else grosso(G, f) if x == "linho"
             else PT.couro(G, I["p"]["couro"]) if x == "couro" else PT.penteado(G, I["p"]["cabelo"], (0, 60, 1600), (0, -45, 1640)) if x == "cabelo" else None)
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
    if nm == "carimbo" and F.leve:                            # a massa seca do sulco, pintada, acendia de longe
        PT.pinta(q, I["p"]["madeira"]["carimbo_vale"], .62 * liso(.16, .34, q["cor"].mean(1)) * (m == "madeira__carimbo"))
    if nm == "pa":
        cabo = m == "madeira"
        s = L[:, 2] + PR.ORIGEM_S
        r = PT.ruido(L, 60, 471, 3, texel=F.passo)
        # as duas pegas (500 e 900 a 950) e o corredor entre elas: madeira escura e lisa de mão
        k = .50 * liso(120, 330, s) * liso(1130, 1000, s) * (.85 + .25 * r) + .50 * PT.g_(s, 500, 85) + .46 * PT.g_(s, 915, 95) + .26 * PT.g_(s, 180, 60)
        k = np.clip(k, 0, 1) * cabo
        PT.pinta(q, "#4C331C", .84 * k)
        q["rug"] = q["rug"] - .06 * k
        G = F.so(np.ones(len(F), bool))
        PT.farinha(G, q, .20 * cabo * (PT.g_(s, 610, 40) + PT.g_(s, 1030, 45)), X=L)      # pó que a mão deixa ao correr
        if F.leve:                                            # a 512 o arco tostado perde força: reforça a beira
            y = L[:, 1] - PR._CEN[1]
            an = np.degrees(np.arctan2(y, s - PR.DISCO_S))
            d = PR.DISCO_R - np.hypot(y, s - PR.DISCO_S)
            PT.pinta(q, I["p"]["madeira"]["queimado"], .55 * ~cabo * liso(26, 6, d) * liso(100, 70, np.abs(an)))
    return q
