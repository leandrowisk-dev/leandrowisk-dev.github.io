"""Domingos Vasques: que superfície vai em cada peça e onde o ofício gastou. Os pintores estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dele."""
import numpy as np

from comum import pintura as PT
from comum.malha import lin, liso

# fotos de materiais.png: (título, azimute, altura, alvo, largura em m, luz)
CENTRO_X = 0.
CLOSES = [("rosto", 10, -2, (0, -.20, 1.53), .32, ""), ("peito do avental e ferradura", 20, 8, (.02, -.2, 1.22), .44, ""), ("barriga lustrada, fagulhas e reforço", 14, 10, (.02, -.26, .84), .56, ""), ("barra seca e chamuscada", 14, 8, (0, -.24, .40), .56, ""),
          ("martelo, estúdio de painéis", 4, 30, (-.13, -.45, 1.12), .26, "paineis"), ("tenaz, estúdio de painéis", 16, 34, (.13, -.46, 1.02), .46, "paineis"), ("rolo, braço e mão", 62, 18, (.24, -.22, 1.08), .56, ""), ("costas: linho e correias", 196, 10, (0, 0, 1.08), .78, "")]
CLOSES_LEVE = [("rosto", 10, -2, (0, -.20, 1.53), .36, ""), ("avental", 14, 8, (0, -.2, .78), 1.10, ""), ("martelo e tenaz, estúdio de painéis", 14, 32, (.04, -.46, 1.06), .52, "paineis"), ("costas", 196, 10, (0, 0, 1.08), .78, "")]

I = {}
ZC, CY, Z_CAM, Z_FENDA = 1005., -40., 650., 560.
ROSTO = dict(olho=(31.1, 1567.4), sobr=1585., boca=(24., 1489.), nariz=1526., y_nariz=-170., frente=-78., x_orelha=76., labio=(2.6, 5.4), palpebra=6.6, cilio=3.0, cilio_b=4.4,
             cor_labio="#8E5141", corado="#9A523C", testa="#BE8E70", frio="#93705C", sol=.34)
# fagulhas: as grandes contadas uma a uma, (x, z, raio); as miúdas são sorteadas no leque que sai da bigorna, na altura da barriga
BRASAS = [(-46, 884, 3.0), (28, 812, 4.2), (-92, 742, 3.2), (60, 598, 2.8), (-20, 668, 5.0), (-58, 540, 3.6), (96, 902, 2.5), (-138, 636, 2.9), (22, 470, 3.8)]


def _fagulhas(leve):
    r = np.random.default_rng(31)
    n = 26 if leve else 170
    x = r.normal(-12, 74, n)
    z = 700 + r.normal(0, 128, n) - .25 * np.abs(x)
    t = r.uniform(.8, 1.9, n) * (1 + 1.1 * (r.random(n) > .88))
    k = [(a, b, c, r.uniform(.5, 1)) for a, b, c in zip(x, z, t * (1.9 if leve else 1)) if 360 < b < 1010 and abs(a) < 225]
    return k + [(a, b, c * (1.6 if leve else 1), 1.) for a, b, c in BRASAS]


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"])


def _cores(k, pre=""):
    d = I["p"][k]
    s = "_" if pre else ""
    b = lin(d[pre or "base"])
    return b, lin(d.get(pre + s + "vale", d["vale"])), lin(d.get(pre + s + "crista", d["crista"]))


def _escuro():
    p = I["p"]["couro"]
    return dict(base=p["escuro"], quina=p["escuro_crista"], vinco=p["escuro_vale"], camurca=p["camurca"])


# ==========================================================================
def avental(F):
    """O couro conta o serviço: liso no peito e na barriga, que encostam na bancada e no bicho, e nas coxas, onde o casco apoia; mão
    limpa dos lados; leque de fagulha no meio; barra seca, craquelada e queimada de fogo e chão."""
    p = I["p"]["couro"]
    G = F.so(np.ones(len(F), bool))
    G.cv = F.cv0
    f = PT.dobra(G, *_cores("couro"))
    x, y, z = F.P.T
    ax = np.abs(x)
    r1, r2, r3 = PT.ruido(F.P, 60, 201, 3, texel=F.passo), PT.ruido(F.P, 20, 202, 3, texel=F.passo), PT.ruido(np.c_[x, z], 22, 203, 3, (1, 5), F.passo)
    g = PT.g_
    barriga = np.exp(-((z - 1040) / 82) ** 2 - (x / 150) ** 2)
    peito = .78 * np.exp(-((z - 1185) / 78) ** 2 - ((x + 12) / 100) ** 2)
    coxa = .82 * np.maximum(np.exp(-((z - 735) / 92) ** 2 - ((x + 128) / 46) ** 2), .9 * np.exp(-((z - 700) / 105) ** 2 - ((x - 128) / 82) ** 2))
    ris = PT.ruido(np.c_[x + .3 * z, z], 9, 207, 2, (6, 1), F.passo)      # roçado de lado a lado: o lustro sai em faixas, nunca liso de bola
    lustro = np.clip(np.maximum(np.maximum(barriga, peito), coxa) * (.86 + .34 * r1 + .20 * r2 + .16 * ris) + .22 * np.clip(f, 0, 1) * liso(520, 700, z), 0, 1)
    seco = liso(520, 300, z + 34 * r1)
    # onde dobra: sob a barriga, na correia, no sovaco do peito e acima do joelho
    dob = np.clip(.95 * g(z, 958, 30) * liso(20, 90, ax) + .55 * g(z, 1092, 30) * liso(60, 130, ax) + .75 * g(z, 600, 48) * liso(30, 90, ax) + .5 * g(z, 1235, 40) * liso(70, 110, ax), 0, 1)
    q = PT.couro_grosso(F, p, f, lustro, seco, dob, rug_lustro=.47 if F.leve else .41)
    # mão suja limpa no quadril: arrasto escuro e gorduroso, para baixo e para trás
    li = PT.ruido(np.c_[x + .45 * z, z - .45 * x], 15, 205, 3, (1, 6), F.passo)
    lado = np.where(x > 0, .85, 1.) * liso(118, 165, ax) * liso(250, 215, ax) * liso(800, 860, z) * liso(985, 940, z)
    PT.pinta(q, "#33231A", .62 * np.clip(lado * (.62 + .55 * li), 0, 1))
    q["rug"] = q["rug"] - .10 * lado * (.6 + .4 * li)
    # fuligem: chega de frente e escorre; mais no meio, some para os lados
    fu = np.exp(-((x + 8) / 108) ** 2) * liso(985, 800, z) * liso(330, 520, z)
    PT.pinta(q, "#32241B", np.clip(fu * (.44 + .30 * r3 + .12 * r2) * (1 - .60 * coxa), 0, .70))
    q["rug"] = q["rug"] + .10 * fu * (1 - lustro)
    # barra: o fogo sobe em línguas da beirada, mais alto no meio e nas mordidas
    d, _ = PT.bainha(F, lambda m: m[:, 2] < 312, (0, CY))
    lin_ = PT.ruido(np.c_[x, z], 46, 206, 3, (1, 2.6), F.passo)
    fogo = sum(a * np.exp(-((x - x0) / w) ** 2) for x0, w, a in ((160, 34, 1.), (-122, 30, .9), (-232, 24, .7), (-10, 60, .55)))
    pel = PT.ruido(np.c_[x, z], 9, 208, 2, (1, 2.2), F.passo)
    alto = 58 + 40 * fogo + 30 * lin_ + 24 * r1 + 16 * r2 + 14 * pel
    k = np.clip(liso(1.7, .1, d / np.maximum(alto, 16)) ** 1.25 * (.78 + .30 * np.clip(fogo, 0, 1) + .18 * r2 + .12 * pel) + .5 * liso(16, 2, d + 6 * r2), 0, 1) + .14 * seco
    PT.chamusco(F, q, k * (1 if not F.leve else 1.05), p)
    PT.fagulhas(F, q, _fagulhas(F.leve), p)
    # beirada do peito e lados: gordura de mão e fumo assentados, que fecham a peça para o meio claro
    bo = np.clip(liso(38, 6, np.interp(z, [250, 850, 1005, 1080, 1170, 1250, 1325], [235, 250, 250, 232, 178, 138, 128]) - ax + 12 * r1), 0, 1) * liso(420, 560, z)
    PT.pinta(q, "#3A281D", bo * (.36 + .16 * r2))
    # tanino com ferro fica quase preto em volta da ferradura e escorre
    fe = np.exp(-(np.maximum(np.hypot((x - 62) / 40, (z - 1236) / 44) - .86, 0) / .30) ** 2) + .5 * g(x, 62, 26) * liso(1130, 1195, z) * liso(1215, 1200, z) * (.6 + .4 * r3)
    PT.pinta(q, "#2C2320", .40 * np.clip(fe, 0, 1))
    # beirada cortada a faca: um dedo raspado, claro em cima e preto embaixo
    b, _ = PT.bainha(F, lambda m: m[:, 2] < 1318, (0, CY))
    kb = liso(6.5 * (1.5 if F.leve else 1), .8, b + 1.6 * r2) * liso(330, 470, z)
    PT.pinta(q, lin(p["camurca"]) * .74, .55 * kb)
    q["rug"] = q["rug"] + .14 * kb
    return q


def correia(F, nm):
    """Couro curtido escuro: beirada lustrada, meio poído no ombro, vinco e pesponto na ponta."""
    e = _escuro()
    b = lin(e["base"])
    G = F.so(np.ones(len(F), bool))
    G.cv = np.broadcast_to(b * .96, F.cv.shape)
    q = PT.couro(G, dict(e), .62, 0.)
    r = F.cv0[:, 1] / b[1]                                    # quina e verso vêm desenhados na malha
    r2, r3 = PT.ruido(F.P, 18, 211, 3, texel=F.passo), PT.ruido(F.uv, 9, 212, 2, (1, 5), F.passo)
    quina = liso(1.02, 1.16, r) if nm == "correias" else liso(1.02, 1.14, r)
    q = PT.gasto(q, .72 * quina * (.75 + .3 * r2), lin(e["quina"]), .42)
    q["cor"] = q["cor"] * (1 - .55 * liso(.86, .55, r))[:, None]
    if nm == "correias":
        om = liso(1375, 1430, F.z) * (.7 + .4 * r3)           # alto do ombro: o peso do avental passa por ali
        q = PT.gasto(q, .42 * om, lin(e["quina"]) * 1.05, .44)
        for z0, s0 in ((1301, 1), (1203, -1)):                # costura da ponta: no peito e no encontro das costas
            fr = (F.y < -100) if s0 > 0 else (F.y > 90) & (np.abs(F.x) < 40)
            fio, su = PT.pontos_de_linha(F.z - z0 + 60, F.x, 60., 7.5 if not F.leve else 16, 5. if not F.leve else 10, 1.1 if not F.leve else 2.6)
            PT.pinta(q, "#A8987A", .80 * fio * fr)
            q["h"] = q["h"] + (.5 * fio - .5 * su) * fr
    else:
        fu = PT.ruido(np.c_[np.arctan2(F.x, -(F.y - CY)) * 230, F.z], 5, 213, 2, (1, 6), F.passo)
        q["cor"] = q["cor"] * (1 - .10 * np.clip(fu, 0, 1))[:, None]
        q = PT.gasto(q, .30 * liso(-200, -250, F.y), lin(e["quina"]), .42)      # na frente a barriga encosta na bancada
    return q


def reforco(F):
    e = _escuro()
    q = PT.couro(F, e, .60, .6)
    b = np.minimum(np.minimum(PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir")), np.minimum(PT.bainha_uv(F, "baixo"), PT.bainha_uv(F, "alto")))
    q["cor"] = q["cor"] * (1 - .42 * liso(5, .8, b))[:, None]
    meio = np.exp(-((F.u - np.median(F.u)) / 46) ** 2 - ((F.v - np.median(F.v)) / 34) ** 2)
    q = PT.gasto(q, .62 * meio * (.8 + .3 * PT.ruido(F.P, 16, 221, 3, texel=F.passo)), lin(e["quina"]), .40)
    if not F.leve:                                            # casco e cravo arranham atravessado
        a = PT.ruido(np.c_[F.u + .5 * F.v, F.v - .5 * F.u], 3.4, 222, 1, (14, 1))
        s = liso(.80, 1.1, a) * (.35 + .65 * meio)
        PT.pinta(q, "#A07C58", .55 * s)
        q["h"] = q["h"] - .35 * s
    else:
        fio, _ = PT.pontos_de_linha(b, F.u + F.v, 9., 17, 10, 2.8)
        PT.pinta(q, "#A8987A", .8 * fio)
    q["h"] = q["h"] + 1.2 * liso(1, 5, b)
    return q


def linho(F, f=None, avesso=False):
    b, v, c = _cores("linho")
    if avesso:
        b = lin(I["p"]["linho"]["avesso"])
        v, c = b * .55, b * 1.2
    F.cores = (b, v, c)
    return PT.linho(F, b, v * .92, c, f)


def _suor(F, q, k, forca=.30):
    """Suor seco: pano amarelado e um pouco mais escuro, com a linha de sal na beira da mancha."""
    k = np.clip(k, 0, 1)
    PT.pinta(q, "#9A8560", forca * liso(.30, .62, k))
    PT.pinta(q, "#8A7552", forca * .55 * np.exp(-((k - .34) / .055) ** 2))
    return q


def _fumo(F, q, k):
    """Fumo de forja: cinza pardo, preso no alto das rugas."""
    PT.pinta(q, "#6A5C4C", np.clip(k * (.75 + .30 * PT.ruido(F.P, 32, 231, 3, texel=F.passo) + .15 * PT.ruido(F.P, 9, 232, 2, texel=F.passo)), 0, 1))
    return q


def camisa(nm, F):
    x, y, z = F.P.T
    ax = np.abs(x)
    r = PT.ruido(F.P, 55, 233, 3, texel=F.passo)
    if nm == "camisa_corpo":                                  # em T-pose o braço erguido tira luz do lado; de braço baixo ela sobraria
        F.longe, F.perto = .35 + .65 * F.longe, .30 + .70 * F.perto
    if nm == "camisa_barra":
        F.cv = F.cv0
    if nm == "camisa_avesso":
        return linho(F, avesso=True)
    q = linho(F)
    if nm == "camisa_corpo":
        costas = liso(20, 60, y)
        su = np.exp(-(x / 62) ** 2 - ((z - 1235) / 120) ** 2) * costas                       # entre as espáduas, sob o Y
        so = np.exp(-((ax - 205) / 52) ** 2 - ((z - 1235) / 62) ** 2)                          # sovaco
        go = liso(1375, 1445, z + 20 * r) * .75
        _suor(F, q, np.maximum(np.maximum(su, so), go) + .16 * r, .52)
        _fumo(F, q, .40 * liso(1320, 1420, z) * liso(50, 140, ax) + .20 * liso(-60, -120, y))
        # onde a correia passa e escorrega, o linho fica pardo
        _fumo(F, q, .16 * PT.g_(z, ZC + 20, 18))
    elif nm == "camisa_gola":
        _suor(F, q, .62 + .3 * r, .36)
    elif nm[:5] == "rolo_":
        alto = liso(.05, .5, F.curva * 3 + .2 * r)
        _fumo(F, q, .34 + .12 * r)
        q = PT.gasto(q, .30 * alto, np.clip(q["cor"] * 1.22, 0, 1))                          # volta do rolo puída
        _suor(F, q, liso(-10, 25, F.N[:, 2] * -30) * .6 + .2 * r, .22)
    elif nm == "camisa_barra":
        d, a = PT.bainha(F, lambda m: m[:, 2] < 690, (0, CY))
        q = PT.beira(F, q, d, a, 14., "#D8CDB0", 1.2, .30)
        q = PT.poeira(F, q, Z_CAM, 70, "#8E7C60", .30)
        _fumo(F, q, .10 + .10 * liso(-20, -90, y))
    return q


def touca(F, nm):
    """Lã pisoada: a trama sumiu; feltro com pelo curto, sebo na testa e a beirada roçada."""
    b, v, c = _cores("fuligem")
    F.cores = (b, v, c)
    q = PT.pano(F, b, v, c, 2.2, "tafeta", .94, .022, .05, .07, "caban", 274)
    if not F.leve:
        fe = PT.ruido(F.P, 4.5, 241, 2, texel=F.passo)
        q["cor"] = q["cor"] * (1 + .07 * fe)[:, None]
        q["h"] = q["h"] + .16 * fe
    te = liso(-95, -140, F.y) * liso(1650, 1618, F.z)
    PT.pinta(q, "#6E5D4C", .42 * np.exp(-((te - .42 + .14 * PT.ruido(F.P, 16, 242, 2)) / .13) ** 2) * (te > .02))       # linha de sal
    q["cor"] = q["cor"] * (1 - .16 * liso(.5, .9, te))[:, None]
    if nm == "touca_barra":
        q = PT.gasto(q, .30 * liso(.1, .6, F.curva * 3), c)
    return q


def calca(F):
    b, v, c = _cores("fuligem", "calca")
    F.cores = (b, v, c)
    q = PT.la_aberta(F, b, v * .92, c, 2.3, .96, .8 * PT.dobra(F, b, v, c))
    j = I["junta"]["LeftLeg"]
    jo = PT.g_(F.z, j[2] - 20, 60) * liso(-20, -70, F.y - j[1]) * (.75 + .25 * PT.ruido(F.P, 22, 6, 3, texel=F.passo))
    q = PT.gasto(q, .40 * jo, c * 1.12, .84)
    return PT.poeira(F, q, 100, 165, "#8E7A5E", .46)


def sapato(F, nm):
    e = _escuro()
    q = PT.couro(F, e, .60, tira=False)
    if nm[:4] == "tira":
        return q
    to = I["junta"]["LeftFoot"]
    r = PT.ruido(F.P, 9, 7, 3, texel=F.passo)
    bico = liso(-165, -215, F.y) * liso(12, 26, F.z)
    q = PT.gasto(q, bico * (.40 + .45 * r), lin("#946C49"), .72)
    ax = np.abs(F.x)
    H = F.so(np.ones(len(F), bool))
    H.P = np.c_[ax, F.y, F.y].astype(np.float32)              # as duas brasas do peito do pé, em planta
    s = 1.6 if F.leve else 1.1
    topo = F.N[:, 2] > .25
    K = {a: b.copy() for a, b in q.items()}
    PT.fagulhas(H, K, [(to[0] + 14, to[1] - 95, 5 * s, 1), (to[0] - 16, to[1] - 122, 3.8 * s, 1), (to[0] - 4, to[1] - 70, 1.8 * s, .8), (to[0] + 22, to[1] - 128, 1.5 * s, .8)], I["p"]["couro"])
    for a in q:
        q[a][topo] = K[a][topo]
    return PT.terra_no_calcado(F, q, 12., .72)


# ==========================================================================
def cabeca(F):
    p = I["p"]["pele"]
    M = dict(ROSTO, base=lin(p["base"]), queimado=lin(p["queimado"]))
    q = PT.rosto(F, M, homem=True)
    x, y, z = F.P.T
    ax = np.abs(x)
    n, n2 = PT.ruido(F.P, 9, 111, 2, texel=F.passo), PT.ruido(F.P, 26, 251, 3, texel=F.passo)
    fr = liso(-78, -108, y)
    g = PT.g_
    # calor de forja: nariz largo, bochecha e testa baixa vermelhos; testa sob a touca branca
    PT.pinta(q, "#99503B", np.clip(.42 * g(z, 1524, 19) * liso(-150, -168, y) * liso(26, 17, ax) + .34 * g(z, 1522, 24) * g(ax, 50, 24) * fr * (1 + .35 * n2), 0, .7))
    PT.pinta(q, p["braco_de_cima"], .50 * liso(1602, 1616, z + 2 * n) * fr)
    PT.pinta(q, p["queimado"], .40 * liso(0, 30, y) * liso(1520, 1460, z))
    # veia miúda no nariz e na bochecha
    if not F.leve:
        ve = np.exp(-(PT.ruido(F.P, 7, 252, 2) / .10) ** 2) * np.clip(g(z, 1522, 15) * (g(ax, 48, 16) + .8 * g(ax, 12, 9)) * fr, 0, 1)
        PT.pinta(q, "#8A3F33", .26 * ve)
    # barba de três dias: ponto de pelo, só na cor; ralo na maçã, some no pescoço
    ba = np.clip(liso(1514, 1490, z + .22 * (ax - 30)) * liso(1398, 1432, z) * liso(-40, -80, y) * (1 - .9 * g(x, 0, 17) * g(z, 1487, 7)), 0, 1)
    if F.leve:
        PT.pinta(q, "#5E544B", .46 * ba)
    else:
        PT.pinta(q, "#6A5F56", .36 * ba)
        d1, _, val = PT.T.voronoi3(F.P.astype(np.float64), 1.9, 253)
        fio = liso(.42, .18, d1) * ba * (.55 + .45 * (val > .35))
        PT.pinta(q, "#3E3833", .66 * fio)
        PT.pinta(q, "#A39A8E", .30 * fio * (val > .72))
        q["h"] = q["h"] + .12 * fio
    q["rug"] = q["rug"] + .05 * ba
    # rugas: testa, vinco entre as sobrancelhas, pé de galinha de quem aperta o olho no fumo, riso, papada
    w = 1. if not F.leve else 2.1
    L = sum(a * g(z, zz + 1.4 * np.sin(x * .08 + zz), 1.0 * w) for zz, a in ((1595, .9), (1604, .7))) * liso(48, 28, ax) * fr
    L = L + .9 * g(ax, 7.5 + .06 * (z - 1580), 1.0 * w) * g(z, 1581, 8) * fr
    L = L + .8 * sum(g(z, 1567 + dz + (ax - 47) * dz * .11, .8 * w) for dz in (-5, -1, 3.5)) * liso(46, 50, ax) * liso(65, 57, ax)
    L = L + 1.1 * g(ax - 22 - .42 * (1513 - z), 0, 1.8 * w) * liso(1476, 1488, z) * liso(1520, 1508, z) * fr
    L = L + .9 * g(z - .10 * ax, 1431, 2.4 * w) * liso(-50, -90, y)
    L = np.clip(L, 0, 1.1)
    q["cor"] = q["cor"] * (1 - .20 * L)[:, None]
    q["h"] = q["h"] - .42 * L
    PT.pinta(q, "#4A3A31", .16 * L)                           # fuligem mora na ruga
    # sob o cabelo e a touca a pele já é raiz de pelo
    lt = np.interp(y, [-120, -95, -80, -66, -52, -30, -12, 4, 20, 50], [1630, 1608, 1565, 1542, 1556, 1593, 1580, 1525, 1495, 1488])
    f = PT.ruido(np.c_[y, z], 2, 12, 2, (1, 5))
    PT.pinta(q, "#4C443D", .80 * liso(-5, 5, z - lt + 4 * f))
    return q


CICATRIZ = {1: [(520, -40, 3.4, .5), (566, 6, 2.2, 1.9), (601, -22, 4.0, 1.1), (648, -46, 1.8, .2)], -1: [(536, -14, 3.8, 2.3), (590, -44, 2.4, .8), (622, 2, 3.0, 1.5), (676, -28, 2.0, .3), (494, -30, 1.7, 2.)]}


def mao(F, nm):
    p = I["p"]["pele"]
    clara, base, quei = (lin(p[k]) for k in ("braco_de_cima", "base", "queimado"))
    q = PT.mao(F, I["junta"], I["ponta"], base, quei, .30, unha="#BE9079", sujo="#2E231D", pelo=("#5A4C40", .15))
    s = 1 if nm[-1] == "E" else -1
    x, y, z = np.abs(F.x), F.y, F.z
    dor = liso(-.2, .4, F.N[:, 2])
    fr = liso(.3, -.4, F.N[:, 1])
    r, r2 = PT.ruido(F.P, 40, 261, 3, texel=F.passo), PT.ruido(F.P, 8, 262, 2, texel=F.passo)
    # do rolo ao cotovelo a pele é mais branca; dali para baixo o fogo a deixou corada, mais na frente e em cima
    cl = liso(452, 372, x + 22 * r)
    q["cor"] = PT.mix(q["cor"], q["cor"] * (clara / base), .85 * cl)
    fo = liso(440, 560, x) * liso(745, 690, x) * np.clip(.35 + .5 * dor + .4 * fr, 0, 1)
    PT.pinta(q, "#9E5540", .34 * fo * (1 + .4 * r))
    # veia grossa no antebraço
    v = np.exp(-(PT.ruido(np.c_[x + 0 * y, y + z * .5], 34, 263, 1, (5, 1)) / .07) ** 2) * dor * liso(500, 560, x) * liso(790, 740, x)
    q["h"] = q["h"] + .45 * v
    q["cor"] = q["cor"] * (1 - np.c_[.05 * v, .02 * v, -.01 * v])
    # cicatriz de fagulha: lisa, clara, com aro rosado
    for x0, y0, a, t in CICATRIZ[s]:
        u, w = (x - x0) * np.cos(t) + (y - y0) * np.sin(t), -(x - x0) * np.sin(t) + (y - y0) * np.cos(t)
        d = np.sqrt((u / a) ** 2 + (w / max(a * .52, 1.5)) ** 2)
        k = liso(1.1, .75, d) * (F.N[:, 2] > -.1)
        if F.leve:                                            # 5 mm por ponto: cicatriz clara viraria ponto branco; fica um tom, quase nada
            PT.pinta(q, p["crista"], .30 * k)
            continue
        PT.pinta(q, "#A05A48", .45 * np.exp(-((d - 1.3) / .30) ** 2) * (F.N[:, 2] > -.1))
        PT.pinta(q, p["cicatriz"], .85 * k)
        q["rug"], q["h"] = q["rug"] - .12 * k, q["h"] - .18 * k
    # fuligem: nós, vão dos dedos, dorso; a palma tem o encardido de quem segura ferro
    J = I["junta"]
    P = np.c_[x, y, z]
    no = np.zeros(len(F), np.float32)
    for d in ("Index", "Middle", "Ring", "Pinky"):
        for i, w in ((1, 12.), (2, 9.), (3, 8.)):
            no = np.maximum(no, np.exp(-(np.linalg.norm(P - np.array(J[f"LeftHand{d}{i}"]), axis=1) / w) ** 2))
    pu = J["LeftHand"][0]
    sj = np.clip(.85 * no * liso(0, .4, dor) * (.8 + .35 * r2) + .38 * liso(pu - 40, pu + 70, x) * (.6 + .6 * r2) + .34 * (1 - dor) * liso(pu + 10, pu + 50, x) + .10 * liso(pu - 170, pu, x) * np.clip(r, 0, 1), 0, .74)
    PT.pinta(q, "#3B2F28", sj)
    q["rug"] = q["rug"] + .10 * sj
    if F.leve:
        PT.pinta(q, "#3B2F28", .18 * liso(pu + 90, pu + 130, x))
    return q


def cabelo(F, nm):
    p = I["p"]["cabelo"]
    if nm == "sobrancelha":
        q = PT.sobrancelha(F, p)
        q["cor"] = q["cor"] * ([.44, .40, .36] if F.leve else [.60, .56, .50])
        b = np.minimum(np.minimum(PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir")), 3 * np.minimum(PT.bainha_uv(F, "baixo"), PT.bainha_uv(F, "alto")))
        f = PT.ruido(np.c_[F.x + .5 * np.abs(F.z), F.z], 1.5, 281, 1, (1, 6))
        PT.pinta(q, "#9A6B54", (.40 if F.leve else .85) * liso(4.5, 0, b + 2.2 * f))       # pelo solto na beira: a pele aparece entre os fios
        return q
    q = PT.cabelo(F, p, .9 if nm == "cabelo" else 1.05)
    q["cor"] = q["cor"] * (np.array([.70, .67, .62]) if F.leve else np.array([.80, .72, .61]))
    if nm[:6] == "bigode":
        # cerda grossa: sulco escuro entre os fios, fio branco solto, e a massa mais escura por cima e na raiz
        k = 2.4 if F.leve else 1.
        f = PT.ruido(np.c_[F.u + 1.2 * np.sin(F.v * .16), F.v], 2.3 * k, 291, 1, (1, 18))
        f2 = PT.ruido(np.c_[F.u, F.v], 1.5 * k, 292, 1, (1, 26))
        q["cor"] = PT.mix(q["cor"], lin(p["raiz"]) * .62, .80 * liso(.05, -.75, f))
        q["cor"] = PT.mix(q["cor"], lin(p["ponta"]) * 1.12, .60 * liso(.72, 1.1, f2) * (f > -.1))
        q["h"] = q["h"] + .55 * f
    if nm[:6] == "bigode":                                    # amarelo de fumo debaixo do nariz
        k = liso(17, 4, np.abs(F.x)) * liso(1510, 1494, F.z)
        q["cor"] = PT.mix(q["cor"], q["cor"].mean(1, keepdims=True) * lin(p["fumo"]) / lin(p["fumo"]).mean() * 1.12, .70 * k)
    return q


def peca(nm, F):
    p = I["p"]
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        c, r = I["olho"][nm]
        c = np.array(c) - [0, 0, .6 if F.leve else 1.3]                         # olho apertado e olhar baixo: a fresta fica abaixo do meio do globo
        q = PT.olho(F, c, r, "#8A7154" if F.leve else "#45372A", (-.27, .10 if F.leve else .03))
        PT.pinta(q, "#A0604E", .30 * liso(6.2, 9., np.hypot(F.x - c[0], F.z - c[2])))         # irritado de fumo
        return q
    if nm[:3] == "mao":
        return mao(F, nm)
    if nm in ("cabelo", "bigode", "bigode_mechas", "sobrancelha"):
        return cabelo(F, nm)
    if nm[:6] == "camisa" or nm[:5] == "rolo_":
        return camisa(nm, F)
    if nm[:6] == "calca_":
        return calca(F)
    if nm[:6] == "sapato" or nm[:5] == "tira_":
        return sapato(F, nm)
    if nm == "avental":
        return avental(F)
    if nm in ("avental_beirada", "avental_avesso"):
        q = PT.camurca(F, p["couro"])
        if nm == "avental_beirada":                           # corte do couro: claro em cima, preto onde o fogo mordeu
            k = liso(420, 300, F.z + 40 * PT.ruido(F.P, 40, 5, 3, texel=F.passo))
            PT.pinta(q, lin(p["couro"]["queimado"]) * .7, .82 * k)
            PT.pinta(q, "#7A5C3A", .35 * PT.g_(F.z, 900, 90))
        else:
            PT.pinta(q, lin(p["couro"]["camurca_vale"]), .30 + .4 * liso(420, 260, F.z))
        return q
    if nm == "reforco":
        return reforco(F)
    if nm == "reforco_ponto":
        q = linho(F, np.zeros(len(F), np.float32))
        q["cor"] = q["cor"] * [.92, .88, .80]
        return q
    if nm in ("correias", "correia_cintura"):
        return correia(F, nm)
    if nm[:5] == "touca":
        return touca(F, nm)
    if nm == "forro":
        return forro(F, np.array(F.nomes)[F.sup])
    raise KeyError(nm)


def forro(F, s):
    """Verso das faces: o mesmo material, na sombra."""
    q = PT.saida(F.cv * 1.1, .95)
    for x in np.unique(s):
        k = s == x
        G = F.so(k)
        G.leve = True
        f = np.full(len(G), -.40, np.float32)
        if x[:5] == "linho":
            r = linho(G, f, x.endswith("avesso"))
        elif x == "couro__camurca":
            r = PT.camurca(G, I["p"]["couro"])
        elif x[:5] == "couro":
            r = PT.couro(G, _escuro())
        elif x == "fuligem__calca":
            b, v, c = _cores("fuligem", "calca")
            G.cores = (b, v, c)
            r = PT.la_aberta(G, b, v, c, 2.3, .96, f)
        elif x == "fuligem":
            b, v, c = _cores("fuligem")
            G.cores = (b, v, c)
            r = PT.pano(G, b, v, c, 2.2, "tafeta", .94, f=f)
        else:
            continue
        for a in q:
            q[a][k] = r[a]
    return q


# ==========================================================================
def prop(nm, F, c):
    import props as PR
    cor, rug, met, h = getattr(PR, "pintor_" + nm)(c)
    q = PT.saida(cor, rug, h, met)
    L, m, zona = c["loc"], c["mat"], c["zona"]
    r, r2 = PT.ruido(L, 16, 271, 3, texel=F.passo), PT.ruido(L, 5, 272, 2, texel=F.passo)
    quina = liso(.12, .42, F.curva * 2.6 + .16 * r)
    if nm == "martelo":
        fe = m != "madeira"
        u = -L[:, 1]
        face = np.maximum(liso(46.5, 50, u + 1.2 * r), liso(-45, -49, u + 1.2 * r))      # face e gume; nada de brilho subindo pelo corpo
        PT.ferro_de_forja(F, q, fe, np.clip(face + .42 * quina, 0, 1) * fe, (.42, .60))
        S = L[:, 2] + PR.ORIGEM_S
        mo = np.clip(liso(4, 30, S) * liso(285, 185, S) * (.80 + .30 * r), 0, 1) * ~fe      # onde a mão vive: escuro, liso, com fuligem no veio
        PT.pinta(q, "#563D25", .80 * mo)
        q["rug"] = q["rug"] - .05 * mo
        if F.leve:
            k = fe & (face > .5)
            q["cor"][k], q["rug"][k] = np.maximum(q["cor"][k], lin("#C6C8CA")), .20
    elif nm[:5] == "tenaz":
        z = L[:, 2]
        boca = liso(72, 112, z + 9 * r)
        pega = liso(-130, -200, z + 16 * r)
        giro = liso(18.5, 16, np.hypot(L[:, 1], z)) * (np.abs(L[:, 0]) < 1.2)
        cl = np.clip(np.maximum(boca, giro) + (.34 - .24 * pega) * quina, 0, 1)
        PT.ferro_de_forja(F, q, np.ones(len(L), bool), cl, (.40, .60))
        # a pega é preta como o resto, só que lisa de mão: lustro escuro, sem prata
        PT.pinta(q, "#5E5D5E", .45 * pega * (.8 + .3 * r))
        q["rug"] = q["rug"] * (1 - .60 * pega) + .60 * pega * (.33 + .04 * r2)
        q["h"] = q["h"] * (1 - .55 * pega)
        if F.leve:
            k = boca > .6
            q["cor"][k], q["rug"][k] = np.maximum(q["cor"][k], lin("#B0B2B5")), .26
    else:                                                     # ferradura: só o aro que pisou o chão ficou claro
        ins = np.where(L[:, 1] < -.5, c["rel"][:, 1], 99.)
        aro = np.clip(liso(4.2, 1.6, ins + .8 * r2), 0, 1)
        t = c["rel"][:, 0] / max(c["rel"][:, 0].max(), 1)
        pinca = np.exp(-((t - .47) / .10) ** 2) * (ins < 50) * .35
        ferr = met < .5
        cl = np.clip(np.maximum(aro * (.62 + .25 * r), pinca) + .25 * quina, 0, .95)
        PT.ferro_de_forja(F, q, ~ferr, cl, (.38, .56))
        q["cor"][~ferr] = q["cor"][~ferr] * .92
    return q
