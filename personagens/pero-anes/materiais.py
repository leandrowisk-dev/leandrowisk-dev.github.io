"""Pero Anes: que superfície vai em cada peça e onde o ofício gastou. Os pintores estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dele."""
import numpy as np

from comum import pintura as PT
from comum.malha import lin, liso

# fotos de materiais.png: (título, azimute, altura, alvo, largura em m, luz)
CENTRO_X = 0.
LARGURA = 1.9
CLOSES = [("rosto, touca e barba por fazer", 14, 2, (0, -.36, 1.36), .34, ""), ("camisa: gola amarelada, axila, alecrim", 32, 16, (.08, -.26, 1.18), .52, ""), ("costas: linho gasto e remendo", 196, 24, (0, 0, 1.05), .74, ""), ("alecrim no ombro", 24, 30, (.14, -.24, 1.20), .22, ""),
          ("mãos e cabo lustrado", 14, 34, (-.12, -.36, .92), .56, ""), ("elo de couro e capuzes", 40, 10, (.33, -1.18, .98), .26, ""), ("pírtigo batido e lascado", 30, 6, (.335, -1.19, .42), .50, ""), ("calça encaroçada e remendos", 24, 8, (0, -.08, .36), .70, "")]
CLOSES_LEVE = [("rosto", 14, 2, (0, -.36, 1.36), .40, ""), ("camisa e alecrim", 24, 14, (0, -.2, 1.05), .90, ""), ("axila e cotovelo esquerdos", 70, 6, (.20, -.24, 1.05), .50, ""), ("pernas", 24, 8, (0, -.08, .40), .90, "")]

I = {}
CY, Z_BARRA, Z_CALCA, Z_CORDAO = -40., 610., 105., 385.
ROSTO = dict(fecha=.35, sobr=1504., boca=(21., 1423.), nariz=1449., y_nariz=-165., frente=-76., x_orelha=72., labio=(2.0, 3.4), palpebra=6.2, cilio=3.0, cilio_b=4.2,
             cor_labio="#9A6556", corado="#AF6C58", testa="#C2977C", frio="#94766C", sol=.24)


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"])


def _cores(k, pre=""):
    d = I["p"][k]
    s = pre + "_" if pre else ""
    return lin(d[pre or "base"]), lin(d[s + "vale"]), lin(d[s + "crista"])


# ==========================================================================
def velho(F, f=None, avesso=False):
    """Linho lavado sessenta anos: perdeu a goma e a trama; ficou mole, cinza-manteiga, ralo em mancha. Quase nada de quadrícula."""
    F.cores = _cores("linho")
    f = PT.dobra(F, *F.cores) if f is None else f
    b, v, c = F.cores
    b, v, c = b * [1., .985, 1.0], v * .82, c
    if avesso:
        b = lin(I["p"]["linho"]["avesso"])
        v, c = b * .55, b * 1.15
    q = PT.linho(F, b, v, c, f, .91, 1.6, .10)
    a, r = PT.ruido(F.P, 90, 601, 3), PT.ruido(F.P, 24, 602, 3, texel=F.passo)
    q["cor"] = q["cor"] * (1 + .055 * a + .035 * r)[:, None]
    if not F.leve:                                            # nó de fio, solto; e o amassado mole
        no = liso(.80, 1.15, PT.ruido(F.uv, 2.4, 603, 1, (1, 5)))
        q["cor"] = q["cor"] * (1 - .06 * no)[:, None]
        q["h"] = q["h"] + .25 * no + .7 * PT.ruido(F.P, 30, 604, 2)
        w = PT.ruido(F.uv + 9 * np.c_[r, a], 34, 605, 2, (1.7, 1), F.passo)
        k = np.exp(-(w / .06) ** 2) * liso(.1, .8, a + r)
        q["cor"] = q["cor"] * (1 - .06 * k)[:, None]
        q["h"] = q["h"] - .35 * k
    return q


def camisa(F, nm):
    x, y, z = F.P.T
    ax = np.abs(x)
    J = I["junta"]
    av = "avesso" in nm or "boca" in nm
    if nm == "camisa_corpo" or (nm[:6] == "manga_" and not av):
        w = liso(1140, 1185, z) * (liso(150, 172, ax) if nm == "camisa_corpo" else liso(262, 232, ax))
        F.perto, F.longe = F.perto + (np.maximum(F.perto, .97) - F.perto) * w, F.longe + (np.maximum(F.longe, .95) - F.longe) * w
        F.longe = .25 + .75 * F.longe
    q = velho(F, avesso=av)
    if av:
        return q
    p = I["p"]["linho"]
    r, r2 = PT.ruido(F.P, 40, 611, 3, texel=F.passo), PT.ruido(F.P, 12, 612, 3, texel=F.passo)
    tom = np.clip(q["cor"].mean(1, keepdims=True) / lin(p["base"]).mean(), .3, 1.3)
    # costas, ombro e cotovelo: o pano alisou e clareou
    co = 0 * x
    if nm in ("camisa_corpo", "camisa_costas"):
        co = liso(0, 50, y) * liso(780, 960, z)
    if nm[:6] == "manga_":
        co = .9 * np.exp(-((ax - J["LeftForeArm"][0]) / 50) ** 2) * liso(-.3, .4, F.N[:, 1])
    q = PT.gasto(q, .62 * co * (.85 + .25 * r), lin(p["gasto"]) * 1.03 * tom)
    q["rug"] = q["rug"] - .07 * co
    # amarelo de suor: gola e axila, com a risca escura onde a água parou
    am = 0 * x
    if nm == "camisa_corpo":
        am = np.maximum(liso(145, 82, np.hypot(x, y - CY + 10) + 14 * r), 0) * liso(1270, 1320, z)
        am = np.maximum(am, liso(100, 158, ax + 12 * r) * liso(1262, 1205, z + 14 * r) * .95)
    elif nm == "camisa_gola":
        am = np.ones(len(F))
    elif nm[:6] == "manga_":
        am = liso(268, 196, ax + 16 * r) * liso(.35, -.35, F.N[:, 2])
    elif nm in ("camisa_frente", "camisa_costas"):
        am = liso(120, 175, ax + 12 * r) * liso(1080, 1150, z + 16 * r) * .8
    PT.pinta(q, "#A98B4E", .46 * am * (.75 + .30 * r2))
    PT.pinta(q, "#87693A", .20 * np.exp(-((am - .42 + .16 * r2) / .12) ** 2) * (am > .04))
    if nm == "camisa_corpo":
        _raminho(F, q)
    # remendos de ponto grosso, de outro linho: cotovelo direito, costas, e a barra da frente
    if nm == "manga_D":
        xe, ye, ze = J["LeftForeArm"]
        PT.ponto_grosso(F, q, ax - xe + 26, z - ze + 6, 92, 62, zona=(F.N[:, 1] > .05).astype(float), pano_=(.84, .79, .72))
    if nm == "camisa_costas":
        PT.ponto_grosso(F, q, (x + 92) + .10 * (z - 900), (z - 902) - .10 * (x + 92), 96, 116, zona=1., pano_=(1.13, 1.12, 1.08))
        PT.ponto_grosso(F, q, (x - 118) - .06 * (z - 760), z - 762, 62, 54, zona=1., pano_=(.80, .74, .67))
    if nm == "camisa_frente":
        PT.ponto_grosso(F, q, (x - 86) + .08 * (z - 745), z - 742, 78, 92, zona=1., pano_=(.82, .77, .70))
    if nm in ("camisa_frente", "camisa_costas") or nm[:12] == "camisa_beira":
        d, a = PT.bainha(F, lambda m: m[:, 2] < 730, (0, CY))
        q = PT.beira(F, q, d, a, 12., "#DDD2B6", 1.2, .55)
        q = PT.poeira(F, q, Z_BARRA, 60, "#97835F", .32)
    return q


def _raminho(F, q):
    """O alecrim da malha é fino como um risco: por baixo dele o pano leva a sombra e as agulhas que se esmagaram contra o linho."""
    a, b = np.array([110.6, -55.6, 1304.6]), np.array([133.6, 28.1, 1348.9])      # pé e ponta do raminho, T-pose
    e, L = (b - a) / np.linalg.norm(b - a), 66.                # dali para a ponta ele já sai do pano
    t = (F.P - a) @ e
    fora = np.linalg.norm(F.P - a - t[:, None] * e, axis=1)
    n0 = F.N[(fora < 6) & (t > 5) & (t < 45)].mean(0)
    m = np.cross(e, n0)
    s = (F.P - a) @ (m / np.linalg.norm(m))
    perto = liso(26, 18, fora)
    w = 10. * np.clip(np.sin(np.pi * np.clip((t + 2) / (L + 8), 0, 1)), 0, 1) ** .55 * perto
    PT.pinta(q, "#5C5842", .34 * np.exp(-(s / 13) ** 2) * liso(-6, 6, t) * liso(L + 8, L - 4, t) * perto)
    if F.leve:
        PT.pinta(q, "#5F6D55", .55 * liso(w - 1, w - 6, np.abs(s)) * (w > 2))
        return
    n = PT.ruido(np.c_[t, s], 5, 615, 2)
    ag = liso(.30, .16, np.abs(((t - 1.15 * np.abs(s) + 1.2 * n + 1.9 * (s > 0)) / 3.9) % 1 - .5)) * liso(w + .5, w - 1.2, np.abs(s) + 2.2 * n) * (w > 1)
    cor = PT.mix(np.broadcast_to(lin("#58664E"), (len(F), 3)), lin("#98A588"), liso(-.3, .8, n))
    q["cor"] = PT.mix(q["cor"], cor, .92 * ag)
    q["h"] = q["h"] + .7 * ag


def cordao(F, nm):
    F.cores = _cores("linho")
    q = PT.linho(F, *F.cores, np.zeros(len(F), np.float32), .92, 1.3, .6)
    t = np.sin((F.u + F.v) * 1.6)
    q["cor"] = q["cor"] * (.96 + .10 * t * (not F.leve))[:, None]
    if "ponto" in nm:                                         # linha crua, mais clara que o remendo
        q["cor"] = q["cor"] * [1.10, 1.08, 1.02]
    else:
        PT.pinta(q, "#8A7552", .25)
    return q


def touca(F, nm):
    p = I["p"]["touca"]
    F.cores = _cores("touca")
    b, v, c = F.cores
    q = PT.linho(F, b * [1.04, 1.04, 1.05], v * .85, c * 1.03, PT.dobra(F, *F.cores), .89, 1.0, .14)
    x, y, z = F.P.T
    r = PT.ruido(F.P, 22, 621, 3, texel=F.passo)
    if nm in ("touca", "touca_barra"):
        PT.pinta(q, p["suor"], .60 * liso(-100, -135, y) * liso(1575, 1553, z + 6 * r) * (.75 + .4 * r))
        if not F.leve:                                        # ponto miúdo dos dois lados da costura
            k, _ = PT.pontos_de_linha(np.abs(x), y + z, 6.5, 6.5, 4., .7)
            q["cor"] = q["cor"] * (1 - .20 * k)[:, None]
    if nm in ("touca_fita", "touca_no", "touca_pontas"):
        PT.pinta(q, "#A8956C", .34 * np.clip(.5 + r, 0, 1) * liso(1440, 1385, z))      # baba e barba: encardida sob o queixo
        e = np.minimum(PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir"))
        PT.pinta(q, "#EEE6D2", .40 * liso(2.5, .3, e + 1.2 * r) * (nm != "touca_no"))
    return q


def _la(F, pre=""):
    F.cores = _cores("calca", pre)
    b, v, c = F.cores
    q = PT.la_aberta(F, b, v, c, 2.4 if not pre else 3.0, .95, PT.dobra(F, *F.cores))
    return q, c


def calca(F, nm):
    q, c = _la(F)
    if "boca" in nm:
        return q
    x, y, z = F.P.T
    J = I["junta"]
    kx, kz = J["LeftLeg"][0], J["LeftLeg"][2]
    r = PT.ruido(F.P, 40, 631, 3, texel=F.passo)
    mescla = PT.ruido(np.c_[F.u, F.v], 4 if not F.leve else 12, 632, 2, (1, 5), F.passo)
    q["cor"] = q["cor"] * (1 + .10 * np.clip(mescla, -1, 1))[:, None]
    roca = np.clip(.45 + .55 * liso(10, -40, np.abs(x) - kx) * liso(300, 620, z) + .35 * np.exp(-((z - kz) / 70) ** 2) + .25 * r, 0, 1)      # entre as pernas e no joelho
    PT.encarocada(F, q, c * 1.25, roca)
    q = PT.gasto(q, .30 * np.exp(-((z - kz + 10) / 60) ** 2) * (y < J["LeftLeg"][1]) * (.8 + .4 * r), c * 1.05)
    return PT.poeira(F, q, Z_CALCA, 95, "#94845F", .58)


def remendo(F, nm):
    if nm == "remendo_joelho":                                # o pano da túnica do filho, mesmo ponto e mesma cor
        F.cores = _cores("barro")
        q = PT.la_rala(F, lin("#94714E"), lin("#4E3825"), lin("#AA8A66"), PT.dobra(F, *F.cores))
        q = PT.gasto(q, .30 * liso(12, 45, np.minimum(PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir"))), lin("#B0956F"))
    else:
        q, c = _la(F, "remendo")
        q["cor"] = q["cor"] * .90
        PT.encarocada(F, q, c * 1.2, .7)
    d = np.minimum(np.minimum(PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir")), np.minimum(PT.bainha_uv(F, "baixo"), PT.bainha_uv(F, "alto")))
    q["cor"] = q["cor"] * (1 - .42 * liso(6, 1, d))[:, None]
    q["h"] = q["h"] + 1.0 * liso(3, 9, d)
    if F.leve:
        q["cor"] = PT.mix(q["cor"], lin("#CFC4A8"), .80 * PT.cruz(F, 26, 9, 3.4))
    return q


def sapato(F, nm):
    p = I["p"]["couro"]
    q = PT.couro(F, p, .62, tira=False)
    if nm[:4] == "tira":
        return q
    r = PT.ruido(F.P, 9, 7, 3, texel=F.passo)
    q = PT.gasto(q, liso(-150, -200, F.y) * liso(10, 24, F.z) * (.50 + .45 * r), lin(p["quina"]) * 1.0, .72)
    q = PT.gasto(q, .45 * liso(35, 62, F.y) * liso(18, 40, F.z) * (.7 + .5 * r), lin(p["quina"]) * .9, .58)      # calcanhar pisado
    return PT.terra_no_calcado(F, q, 11., 1.05)


# ==========================================================================
def cabeca(F):
    import pecas as PE
    p = I["p"]["pele"]
    c = I["olho"]["olho_E"][0]
    M = dict(ROSTO, olho=(c[0] + .4, c[2] + 1.4), base=lin(p["base"]), queimado=lin(p["queimado"]))
    q = PT.rosto(F, M, homem=True)
    x, y, z = F.P.T
    ax, g = np.abs(x), PT.g_
    n2 = PT.ruido(F.P, 26, 641, 3, texel=F.passo)
    fr = liso(-76, -106, y)
    # pele fina de velho: mais amarela e pálida, sangue só no nariz e na maçã, veia miúda
    PT.pinta(q, "#C29C80", .30 * (.8 + .3 * n2))
    PT.pinta(q, "#B0604E", np.clip(.26 * g(z, 1450, 15) * liso(-146, -162, y) * liso(20, 9, ax) + .18 * g(z, 1452, 18) * g(ax, 45, 18) * fr * (1 + .3 * n2), 0, .4))
    if not F.leve:
        ve = np.exp(-(PT.ruido(F.P, 6.5, 642, 2) / .10) ** 2) * np.clip(g(z, 1450, 14) * (g(ax, 44, 14) + .8 * g(ax, 11, 8)) * fr, 0, 1)
        PT.pinta(q, "#9A4A40", .22 * ve)
    PT.manchas_de_idade(F, q, (.45 + .55 * liso(38, 58, ax)) * liso(1428, 1452, z) * liso(10, -40, y) * (1 - g(ax, c[0], 15) * g(z, c[2], 12)) + .35 * liso(1400, 1370, z), p["mancha"])
    # rugas: finas, muitas, na direção certa; o relevo é raso
    w = 1. if not F.leve else 2.0
    L = sum(a * g(z - .03 * ax, zz + 1.3 * np.sin(x * .10 + zz), .85 * w) for zz, a in ((1516, .8), (1524, 1.), (1532, .8))) * liso(50, 28, ax) * fr
    L = L + .8 * g(ax, 7 + .05 * (z - 1500), .9 * w) * g(z, 1503, 7) * fr
    L = L + .8 * sum(g(z, c[2] + dz + (ax - 46) * dz * .12, .75 * w) for dz in (-6, -2, 2, 6)) * liso(45, 49, ax) * liso(68, 57, ax)
    L = L + .7 * sum(g(z - .12 * np.abs(ax - c[0]), c[2] - dz, .8 * w) for dz in (13, 17)) * g(ax, c[0], 14) * fr      # bolsa do olho
    L = L + 1.15 * g(ax - 18 - .42 * (1449 - z), 0, 1.7 * w) * liso(1406, 1420, z) * liso(1456, 1443, z) * fr
    L = L + .55 * sum(g(ax - 26 - i * 7 - .25 * (1432 - z), 0, 1.0 * w) for i in (1, 2)) * g(z, 1420, 16) * fr         # bochecha murcha
    if not F.leve:
        L = L + .7 * sum(g(x, xx, .7) for xx in (-14, -9, -4, 1, 6, 11)) * (g(z, 1430.5, 3.4) + .8 * g(z, 1415.5, 3.0)) * liso(-125, -138, y)      # boca murcha
    L = L + .7 * sum(g(z - .10 * ax, zz, 1.7 * w) for zz in (1366, 1348, 1330)) * liso(-20, -60, y)
    L = np.clip(L, 0, 1.2)
    q["cor"] = q["cor"] * (1 - .19 * L)[:, None]
    q["h"] = q["h"] - .38 * L
    # barba branca por fazer
    li_ = 1436 + .9 * np.maximum(ax - 26, 0)
    ba = liso(li_ + 6, li_ - 8, z + 2.5 * n2) * liso(1322, 1356, z) * liso(-28, -60, y)
    ba = np.maximum(ba, g(z, 1435, 5) * g(ax, 0, 22) * liso(-118, -132, y))
    ba = np.clip(ba * (1 - .95 * g(ax, 0, 18) * g(z, 1423, 4.6)), 0, 1)
    PT.barba_rala(F, q, ba * np.clip(.80 + .30 * n2, 0, 1), "#D8D2C7", "#A07F70", 1.8, .50)
    PT.boca_entreaberta(F, q, M, "#94604F")
    # sob a touca a pele já é cabelo branco curto
    f = PT.ruido(np.c_[np.where(ax > 55, y + .4 * z, x), z], 2., 12, 2, (1, 5))
    k = liso(-4, 3, (F.z - PE.borda_touca(F.P.astype(float) / 1000) * 1000) + 12 + 3 * f) * (z > 1440)
    PT.pinta(q, lin(I["p"]["cabelo"]["raiz"]) * 1.1, .60 * k)
    return q


def mao(F, nm):
    p = I["p"]["pele"]
    base = lin(p["base"])
    J = I["junta"]
    q = PT.mao(F, J, I["ponta"], base, lin(p["queimado"]), .26, unha="#CBB196", sujo="#5A4332", pelo=("#B8B0A4", .12))
    x, y, z = np.abs(F.x), F.y, F.z
    dor = liso(-.1, .4, F.N[:, 2])
    pu, no = J["LeftHand"][0], J["LeftHandMiddle1"][0]
    r = PT.ruido(F.P, 30, 651, 3, texel=F.passo)
    PT.manchas_de_idade(F, q, dor * liso(pu - 120, pu - 10, x) * liso(no + 40, no, x), p["mancha"], 13., 385)
    # veia grossa e azulada: três nas costas da mão, uma que sobe o antebraço
    u = (x - pu) / (no - pu)
    v = np.zeros(len(F), np.float32)
    k = 1. if not F.leve else 2.2
    for y0, a in ((-14, 10), (4, -6), (20, 4)):
        v = np.maximum(v, np.exp(-((y - J["LeftHand"][1] - y0 - a * u - 3 * np.sin(u * 7 + y0 * .3)) / (1.7 * k)) ** 2) * liso(-1.4, -.4, u) * liso(1.05, .9, u))
    v = v * dor
    q["cor"] = q["cor"] * (1 - np.c_[.15 * v, .07 * v, .02 * v])
    q["h"] = q["h"] + .75 * v
    if not F.leve:                                            # pele solta: rede de rugas finas no dorso
        ru = PT.ruido(np.c_[x, y], 3.2, 652, 2, (1, 3.5))
        fi = np.exp(-(ru / .10) ** 2) * dor * liso(pu - 40, pu, x)
        q["cor"] = q["cor"] * (1 - .07 * fi)[:, None]
        q["h"] = q["h"] - .12 * fi
    q["rug"] = q["rug"] + .05
    del z, r
    return q


def cabelo(F, nm):
    p = dict(I["p"]["cabelo"])
    p.update(base="#AFA38F", ponta="#CEC4B2", raiz="#6F6555")
    q = PT.cabelo(F, p, 1.) if nm != "sobrancelha" else PT.sobrancelha(F, p)
    if nm[:11] == "sobrancelha":
        f = PT.ruido(np.c_[F.x + .6 * np.abs(F.z), F.z], 1.6 * (2.2 if F.leve else 1), 661, 1, (1, 6))
        q["cor"] = PT.mix(q["cor"], lin("#8A8176"), .45 * liso(.1, -.8, f))
        q["cor"] = PT.mix(q["cor"], lin("#D2C8B6"), .45 * liso(.1, .9, f))
    return q


def peca(nm, F):
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        c, r = I["olho"][nm]
        q = PT.olho(F, np.array(c) - [0, 0, 1.2], r, "#928D80" if F.leve else "#6E6A60", (-.27, .06))
        PT.pinta(q, "#A3705A", .85 * liso(9.8, 12.2, np.sign(c[0]) * (F.x - c[0])))      # canto de fora: a pálpebra abre demais e mostraria um fundo escuro
        return q
    if nm[:3] == "mao":
        return mao(F, nm)
    if nm[:9] == "tornozelo":
        p = I["p"]["pele"]
        q = PT.pele_base(F, lin(p["base"]), lin(p["queimado"]), .08, 105)
        r = PT.ruido(F.P, 18, 562, 3, texel=F.passo)
        PT.pinta(q, "#8A7350", .30 * liso(130, 70, F.z + 16 * r))
        return q
    if nm[:6] == "cabelo" or nm[:11] == "sobrancelha":
        return cabelo(F, nm)
    if nm[:6] == "camisa" or nm[:5] == "manga":
        return camisa(F, nm)
    if nm[:5] == "touca":
        return touca(F, nm)
    if nm[:5] == "calca":
        return calca(F, nm)
    if nm in ("remendo_joelho", "remendo_canela"):
        return remendo(F, nm)
    if nm[:6] == "sapato" or nm[:5] == "tira_":
        return sapato(F, nm)
    if nm == "forro":
        return forro(F, np.array(F.nomes)[F.sup])
    return cordao(F, nm)


def forro(F, s):
    """Verso das faces: o mesmo pano, na sombra."""
    q = PT.saida(F.cv * 1.1, .95)
    for x in np.unique(s):
        k = s == x
        G = F.so(k)
        G.leve = True
        f = np.full(len(G), -.40, np.float32)
        r = None
        if x[:5] == "linho":
            r = velho(G, f, x.endswith("avesso"))
        elif x == "touca":
            r = PT.linho(G, *_cores("touca"), f)
        elif x[:5] == "calca":
            r = PT.la_aberta(G, *_cores("calca"), 2.4, .95, f)
        elif x == "couro":
            r = PT.couro(G, I["p"]["couro"])
        if r:
            for a in q:
                q[a][k] = r[a]
    return q


# ==========================================================================
def _tinge(cor, k, alvo):
    """Mesmo claro-escuro, outro matiz."""
    a = lin(alvo)
    return PT.mix(cor, cor.mean(1, keepdims=True) * a / a.mean(), k)


def prop(nm, F, c):
    import props as PR
    cor, rug, met, h = getattr(PR, "pintor_" + nm)(c)
    q = PT.saida(cor, rug, h, met)
    L, m = c["loc"], c["mat"]
    if nm == "cabo":                                          # castanho mel, encerado de mão; a pá da Maria é pinho claro e o forcado, galho prateado
        w = m == "madeira"
        s = L[:, 2] + 330
        r = PT.ruido(L, 60, 671, 3, texel=F.passo)
        pg = np.maximum(liso(175, 255, s) * liso(485, 405, s), liso(545, 625, s) * liso(855, 775, s))
        en = np.clip(.45 * liso(120, 240, s) * liso(1150, 850, s) + .55 * pg, 0, 1) * (.88 + .15 * r)
        q["cor"] = PT.mix(q["cor"], _tinge(q["cor"], .75, "#A07750") * .80, w * 1.)
        q["cor"] = PT.mix(q["cor"], q["cor"] * lin("#5E3F26") / lin("#9A6F48"), .75 * en * w)
        q["rug"] = np.where(w, np.clip(q["rug"] - .05 * pg, .34, .92), q["rug"])
    if nm == "pirtigo":                                       # azinho: escuro, frio e fechado; claro só na lasca
        w = m == "madeira__pirtigo"
        la = liso(.16, .30, q["cor"].mean(1))
        q["cor"] = PT.mix(q["cor"], _tinge(q["cor"], .65, "#6E5A48") * .80, w * (1 - la))
        q["cor"] = PT.mix(q["cor"], q["cor"] * 1.18, w * la)
    if nm == "alecrim":                                       # verde-acinzentado e mais escuro que o linho: tem de saltar do ombro
        ag = q["cor"].mean(1)
        verde = (q["cor"][:, 1] >= q["cor"][:, 0] * .86) & (ag < .42)
        a, b, d = lin("#4A5743"), lin("#7D8C72"), lin("#B6C0A6")
        t = np.clip(ag / .20, 0, 2.2)
        v = PT.mix(np.broadcast_to(a, (len(L), 3)), b, liso(.35, 1.0, t))
        v = PT.mix(v, d, liso(1.0, 1.9, t))
        q["cor"] = PT.mix(q["cor"], v, .90 * verde)
        F.perto, F.longe = np.maximum(F.perto, .80), np.maximum(F.longe, .80)
    return q
