"""Guiomar Nunes: que superfície vai em cada peça e onde o ofício gastou. Os pintores estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dela."""
import numpy as np

from comum import pintura as PT
from comum.malha import lin, liso

# fotos de materiais.png: (título, azimute, altura, alvo, largura em m, luz)
CENTRO_X = .02
LARGURA = 1.9
CLOSES = [("rosto, bandós e véu", 14, 0, (0, -.22, 1.46), .34, ""), ("véu de linho, costas", 200, 14, (0, .06, 1.32), .56, ""), ("tampa: giz, talhos, marca de água", 30, 24, (.25, -.36, .98), .56, ""), ("saia: pregas, nesgas, poeira", -14, 8, (-.12, -.2, .40), .94, ""),
          ("cutelo: chapa escura, fio claro", -40, 40, (-.23, -.38, .98), .36, "paineis"), ("chaves", -8, 6, (-.06, -.28, .86), .30, "paineis"), ("lã, rolo e manga de linho", -20, 10, (-.20, -.14, 1.14), .44, ""), ("barra de costas", 200, 12, (0, .2, .26), .90, "")]
CLOSES_LEVE = [("rosto", 14, 0, (0, -.22, 1.46), .38, ""), ("tampa, chaves e cutelo", 0, 20, (0, -.34, .98), .90, ""), ("saia", -14, 8, (-.05, -.2, .44), 1.0, ""), ("costas", 200, 14, (0, 0, 1.05), 1.1, "")]

I = {}
ZC, CY, Z_BARRA = 985., -34., 11.
ROSTO = dict(olho=(30.4, 1482.8), sobr=1509., boca=(23., 1419.5), nariz=1449., y_nariz=-182., frente=-92., x_orelha=77., labio=(3.2, 4.6), palpebra=6.4, cilio=4.4, cilio_b=4.8, fecha=.55,
             cor_labio="#95604F", corado="#A96E58", testa="#C49E7E", frio="#8E6E5E", sol=.14)
PELE, SOL = "#B48E70", "#9C7053"
LA = dict(base="#665040", vale="#30241B", crista="#8D745C")      # o frio do render puxa o castanho para o roxo: 3 graus para o amarelo
NESGAS = np.radians([-128., -74., -31., 27., 71., 131., 180.])   # costuras a prumo da roda da saia


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"])


def _cores(k):
    d = I["p"][k]
    return lin(d["base"]), lin(d["vale"]), lin(d["crista"])


# ==========================================================================
def tabaco(F, f=None, avesso=False):
    """Lã de luto que trabalha: burel pisoado, fio de 1,6 quase fechado, tinta que desceu desigual e desbotou no alto da prega."""
    F.cores = _cores("tabaco")
    f = PT.dobra(F, *F.cores) if f is None else f
    b, v, c = (lin(LA[k]) for k in ("base", "vale", "crista"))
    if avesso:
        b = lin(I["p"]["tabaco"]["avesso"]) * 1.1
        v, c = b * .5, b * 1.35
    f = np.clip(f, -1.3, 1.3)
    q = PT.pano(F, b, v, c, 1.6, "sarja", .94, .095, .20, .06, "caban", 250, f, dob=1.)
    a, r = PT.ruido(F.P, 130, 801, 3), PT.ruido(F.P, 34, 802, 3, texel=F.passo)
    cz = q["cor"].mean(1, keepdims=True)
    q["cor"] = PT.mix(q["cor"], cz * lin("#6A5744") / lin("#6A5744").mean() * 1.10, .55 * np.clip(.7 * a + .4 * r, 0, 1))      # lavada
    q["cor"] = PT.mix(q["cor"], cz * lin("#5F4536") / lin("#5F4536").mean() * .88, .55 * np.clip(-.7 * a - .4 * r, 0, 1))      # tinta velha
    q["cor"] = PT.mix(q["cor"], c * 1.12, .34 * np.clip(f, 0, 1) ** 1.4 * (.8 + .4 * r))
    if F.leve:
        return q
    from texturas import voronoi3
    fio = PT.ruido(np.c_[F.u, F.v], 1.7, 803, 1, (1, 4.5))      # fibra clara solta na lã escura: é ela que tira o plástico
    d1, _, val = voronoi3(F.P.astype(np.float64), 8., 804)
    bo = liso(.22, .08, d1) * (val > .6)
    p1 = PT.ruido(F.P, 5.5, 805, 2, texel=F.passo)
    q["cor"] = PT.mix(q["cor"], lin("#A48C72"), .10 * liso(.85, 1.4, fio) + .14 * bo)
    q["cor"] = q["cor"] * (1 + .06 * p1)[:, None]
    q["h"] = q["h"] + .20 * p1 + .12 * fio + .45 * bo
    return q


def saia(F):
    x, y, z = F.P.T
    a = np.arctan2(x, -(y - CY))
    G = F.so(np.ones(len(F), bool))
    G.cv = F.cv0
    G.cores = _cores("tabaco")
    alto = np.clip((ZC - z) / (ZC - Z_BARRA), 0, 1)
    raio = 200 + 210 * alto
    f = 1.25 * PT.dobra(G, *G.cores)
    # prega fina entre as grandes, que nasce na cintura e se abre; e o vinco deitado de quem senta e levanta
    n = PT.ruido(np.c_[a * 330 + 14 * np.sin(3 * a + z * .006), z], 40 if not F.leve else 62, 811, 2, (1, 13))
    n = n * (.55 + .45 * liso(.1, .5, alto))
    ve = np.exp(-(PT.ruido(np.c_[a * raio, z + .16 * a * raio], 40, 812, 2, (3.2, 1), F.passo) / .10) ** 2) * np.exp(-((z - 690) / 150) ** 2) * liso(-.1, .6, PT.ruido(F.P, 120, 813, 2))
    fz = PT.ruido(np.c_[a * 200, z], 14 if not F.leve else 26, 814, 1, (1, 9)) * liso(ZC - 150, ZC - 30, z)
    f = np.clip(f + .75 * n + .9 * fz, -1.3, 1.3)
    F.h0 = 3.0 * n + 1.6 * fz
    q = tabaco(F, f)
    k = ve * (.16 if not F.leve else .10)
    q["cor"] = q["cor"] * (1 - k)[:, None]
    q["h"] = q["h"] - 1.0 * ve
    r, r2 = PT.ruido(F.P, 40, 815, 3, texel=F.passo), PT.ruido(F.P, 11, 816, 3, texel=F.passo)
    tom = q["cor"].mean(1, keepdims=True) / lin("#806A54").mean()
    # nesgas: a roda da saia é de panos costurados a prumo
    ds = np.min(np.abs((a[:, None] - NESGAS + .035 * np.sin(z[:, None] * .004 + NESGAS * 3) + np.pi) % (2 * np.pi) - np.pi), 1) * raio
    w = 1. if not F.leve else 2.6
    co = np.exp(-(ds / (1.3 * w)) ** 2) * liso(ZC - 20, ZC - 60, z)
    q["cor"] = q["cor"] * (1 - (.40 if not F.leve else .22) * co - .10 * PT.g_(ds, 7, 2.2 * w))[:, None]
    q["cor"] = PT.mix(q["cor"], q["cor"] * 1.35, .5 * PT.g_(ds, 3.6 * w, 1.5 * w) * np.clip(.7 + r2, 0, 1))
    q["h"] = q["h"] - 1.3 * co + .6 * PT.g_(ds, 4, 2.)
    # encosta da tampa (quadril esquerdo) e da barriga ao balcão: lã lisa e mais clara; do lado direito, onde a mão se limpa e as chaves batem
    en = np.exp(-((z - 830) / 120) ** 2) * (np.exp(-((a - .75) / .5) ** 2) + .8 * np.exp(-((a + .05) / .35) ** 2))
    q = PT.gasto(q, .40 * np.clip(en, 0, 1) * (.75 + .5 * r), lin("#8A725B") * tom.clip(.5, 1.3))
    q["rug"] = q["rug"] - .09 * np.clip(en, 0, 1)
    PT.pinta(q, "#3A2C20", .36 * np.exp(-((z - 800) / 110) ** 2 - ((a + 1.0) / .30) ** 2) * np.clip(.6 + .8 * r, 0, 1))      # gordura de balcão
    ch = np.exp(-((x + 56) / 52) ** 2) * liso(740, 775, z) * liso(925, 860, z) * (y < 0)
    ri = PT.ruido(np.c_[x + .12 * z, z], 4.5 if not F.leve else 12, 817, 2, (1, 7), F.passo)
    q = PT.gasto(q, .46 * ch * liso(-.2, .8, ri), lin("#8F7760"))
    # barra: bainha, arrasto e pó de chão varrido, mais alto atrás; some no fundo da prega
    db, s = PT.bainha(F, lambda m: m[:, 2] < 60, (0, CY))
    q = PT.beira(F, q, db, s, 20., "#8F7C62", 1.8, .45)
    at = (1 - np.cos(a)) / 2
    d = z - Z_BARRA
    k = liso(150 + 60 * at, 30, d + 46 * r + 10 * r2) * .36 + liso(66 + 26 * at, 14, d + 22 * r + 9 * r2) * .72
    k = k * liso(-1.5, -.1, f) * (.78 + .30 * r2)
    PT.pinta(q, "#A08A6F", np.clip(k, 0, .90))
    PT.pinta(q, "#B49F83", .40 * liso(12, 1, db + 4 * r2) * np.clip(.5 + r, 0, 1))      # aresta esfolada
    q["rug"] = q["rug"] + (.975 - q["rug"]) * np.clip(1.3 * k, 0, 1)
    if not F.leve:
        PT.pinta(q, "#5A4632", .55 * liso(.62, .95, PT.ruido(F.P, 7, 818, 2)) * liso(230, 60, d) * liso(.0, .5, r))      # respingo de barro seco
    return q


def vestido(F, nm):
    x, y, z = F.P.T
    ax = np.abs(x)
    if nm == "vestido_corpo" or nm[:6] == "manga_":           # corpo e manga se atravessam no ombro: a sombra de um no outro viraria mancha
        w = liso(1235, 1285, z) * (liso(140, 165, ax) if nm == "vestido_corpo" else liso(262, 232, ax))
        F.perto, F.longe = F.perto + (np.maximum(F.perto, .97) - F.perto) * w, F.longe + (np.maximum(F.longe, .95) - F.longe) * w
        F.longe = .30 + .70 * F.longe
    f = None
    r = PT.ruido(F.P, 40, 821, 3, texel=F.passo)
    if nm == "vestido_corpo":                                 # o busto puxa o pano: rugas da axila ao meio, e o papo por cima do cinto
        F.cores = _cores("tabaco")
        n = PT.ruido(np.c_[x + .45 * z * np.sign(x), z], 34, 822, 2, (1.6, 1), F.passo) * (.5 + .5 * liso(60, 150, ax))
        g = PT.ruido(np.c_[x, z], 26, 823, 1, (1, 5)) * liso(1090, 1000, z)
        f = np.clip(PT.dobra(F, *F.cores) + .55 * n + .8 * g, -1.3, 1.3)
        F.h0 = F.h0 + 1.6 * n + 1.8 * g
    q = tabaco(F, f)
    q = PT.gasto(q, .42 * liso(1275, 1345, z) * (.8 + .4 * r), np.clip(q["cor"] * 1.40, 0, 1))      # ombro desbotado
    if nm == "vestido_corpo":
        bu = np.exp(-((z - 1130) / 70) ** 2 - ((ax - 70) / 70) ** 2) * (y < -120)
        q = PT.gasto(q, .26 * bu * (.7 + .5 * r), np.clip(q["cor"] * 1.32, 0, 1))
    if nm[:5] == "rolo_":                                     # volta puída, com a sombra entre as três
        q = PT.gasto(q, .40 * liso(.05, .5, F.curva * 3 + .25 * r), np.clip(q["cor"] * 1.45, 0, 1))
    return q


def linhos(F, nm):
    """Camisa: linho lavado, amarelado na gola, úmido e pardo no punho."""
    x, y, z = F.P.T
    p = I["p"]["linho"]
    F.cores = _cores("linho")
    b, v, c = F.cores
    r = PT.ruido(F.P, 24, 831, 3, texel=F.passo)
    if nm[:4] == "meia":
        q = PT.linho(F, b * .50, v * .5, c * .55, np.zeros(len(F), np.float32), .93, 1.6, .7)
        return PT.poeira(F, q, 60, 90, "#8C7560", .45)
    q = PT.linho(F, b, v * .80, c * 1.03, PT.dobra(F, *F.cores), .92, 1.2, .20)
    if nm == "gola":
        PT.pinta(q, "#A38F66", .36 * (.6 + .5 * r))
    if nm[:5] in ("camis", "punho"):
        um = liso(430, 525, np.abs(x) + 14 * r)
        PT.pinta(q, p["punho"], .50 * um)
        PT.pinta(q, "#80704F", .30 * liso(505, 545, np.abs(x) + 8 * r))
        q["rug"] = q["rug"] - .12 * um
    if nm[:10] == "punho_boca":
        q["cor"] = q["cor"] * .45
    if nm[:6] == "punho_" and not F.leve:
        q["cor"] = PT.mix(q["cor"], np.clip(q["cor"] * 1.25, 0, 1), .4 * liso(.05, .5, F.curva * 3 + .2 * r))
    return q


def veu(F, nm):
    """Véu de linho velho: fino, passado a ferro na dobra do meio, ralo e serzido onde o rolo o torce."""
    x, y, z = F.P.T
    F.cores = _cores("veu")
    b, v, c = F.cores
    if F.leve and nm in ("veu", "veu_barra"):                 # a barra e o alto se tocam: a oclusão da malha reduzida virava três manchas na testa
        te = liso(-70, -105, y)
        F.perto, F.longe = F.perto + (np.maximum(F.perto, .95) - F.perto) * te, F.longe + (np.maximum(F.longe, .92) - F.longe) * te
    q = PT.linho(F, b * [1.03, 1.02, 1.0], v * .80, c * 1.05, np.clip(1.15 * PT.dobra(F, *F.cores), -1.3, 1.3), .90, .9, .17)
    r, a = PT.ruido(F.P, 24, 841, 3, texel=F.passo), PT.ruido(F.P, 70, 842, 3)
    q["cor"] = q["cor"] * (1 + .05 * a)[:, None]
    if nm in ("veu", "veu_barra"):
        te = liso(-90, -140, y) * liso(1580, 1545, z + 8 * r)
        PT.pinta(q, "#8C7A5C", .36 * te * (.7 + .5 * r))
        q["rug"] = q["rug"] - .08 * te
    if nm == "veu_queda":
        e = np.minimum(PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir"))
        q["cor"] = q["cor"] * (1 - .20 * PT.g_(e, 7, 1.6 if not F.leve else 4))[:, None]
        db = z - z.min()
        PT.pinta(q, "#8A7A60", .34 * liso(90, 5, db + 26 * r))                        # a ponta que arrasta no balcão
        PT.pinta(q, "#CBBFA8", .34 * liso(4, .5, np.minimum(e, 99) + 1.5 * r))        # ourela esfiapada
    if not F.leve:                                            # lugar ralo: o fio se separa
        ra = liso(.45, .95, PT.ruido(F.P, 30, 843, 3, texel=F.passo))
        g = PT.ruido(np.c_[F.u, F.v], 1.8, 844, 1, (1, 8)) + PT.ruido(np.c_[F.u, F.v], 1.8, 845, 1, (8, 1))
        q["cor"] = q["cor"] * (1 - .12 * ra * liso(0, 1, g))[:, None]
        w = PT.ruido(F.uv + 9 * np.c_[r, a], 30, 846, 2, (1.7, 1), F.passo)
        k = np.exp(-(w / .06) ** 2) * liso(0, .7, a + r)
        q["cor"] = q["cor"] * (1 - .07 * k)[:, None]
        q["h"] = q["h"] - .35 * k + .6 * PT.ruido(F.P, 24, 847, 2)
    return q


def couro(F, nm):
    p = I["p"]["couro"]
    if nm[:6] == "sapato":
        q = PT.couro(F, p, .62, tira=False)
        r = PT.ruido(F.P, 9, 7, 3, texel=F.passo)
        q = PT.gasto(q, liso(-155, -205, F.y) * liso(10, 24, F.z) * (.45 + .40 * r), lin(p["quina"]), .66)
        return PT.terra_no_calcado(F, q, 11., 1.05)
    q = PT.couro(F, p, .56, tira=nm == "cinto")
    if nm == "cinto":                                         # o peso da argola vincou e escureceu o cinto
        k = np.exp(-((F.x + 50) / 16) ** 2) * (F.y < CY)
        PT.pinta(q, p["vinco"], .70 * k)
        q["rug"] = q["rug"] - .14 * k
        q["h"] = q["h"] - 1.2 * k
        e = np.minimum(PT.bainha_uv(F, "baixo"), PT.bainha_uv(F, "alto"))
        q["cor"] = q["cor"] * (1 - .22 * PT.g_(e, 5, 1.3 if not F.leve else 3))[:, None]
    return q


# ==========================================================================
def cabeca(F):
    import pecas as PE
    p = I["p"]["pele"]
    M = dict(ROSTO, base=lin(PELE), queimado=lin(SOL))
    q = PT.rosto(F, M)
    x, y, z = F.P.T
    ax, g = np.abs(x), PT.g_
    n2 = PT.ruido(F.P, 24, 851, 3, texel=F.passo)
    fr = liso(-92, -120, y)
    xo, zo = ROSTO["olho"]
    PT.pinta(q, "#BF9E7E", .26 * (.8 + .3 * n2))              # pele de dentro de casa: pálida e amarelada
    PT.pinta(q, "#A66552", np.clip(.17 * g(z, 1449, 17) * g(ax, 45, 20) * fr * (1 + .3 * n2) + .18 * g(z, 1450, 13) * liso(-162, -176, y) * liso(19, 8, ax), 0, .4))
    PT.manchas_de_idade(F, q, (.30 + .55 * liso(38, 58, ax)) * liso(1428, 1452, z) * liso(10, -40, y) * (1 - g(ax, xo, 16) * g(z, zo, 13)), p["mancha"], 17., 855)
    w = 1. if not F.leve else 2.0
    L = .8 * sum(g(z - .02 * ax, zz + 1.2 * np.sin(x * .09 + zz), .85 * w) for zz in (1520, 1528, 1536)) * liso(44, 24, ax) * fr
    L = L + .7 * g(ax, 6.5 + .05 * (z - 1500), .9 * w) * g(z, 1506, 7) * fr           # entre as sobrancelhas
    L = L + .8 * sum(g(z, zo + dz + (ax - xo - 16) * dz * .12, .75 * w) for dz in (-6, -2, 2.5)) * liso(xo + 16, xo + 19, ax) * liso(xo + 35, xo + 25, ax)
    L = L + .6 * sum(g(z - .12 * np.abs(ax - xo), zo - dz, .8 * w) for dz in (13, 17)) * g(ax, xo, 13) * fr      # bolsa
    L = L + 1.1 * g(ax - 18 - .42 * (1448 - z), 0, 1.7 * w) * liso(1405, 1418, z) * liso(1454, 1441, z) * fr     # nariz à boca
    L = L + .9 * g(ax - 25 - .10 * (1414 - z), 0, 1.5 * w) * liso(1390, 1398, z) * liso(1417, 1411, z) * fr      # canto que cai
    if not F.leve:
        L = L + .5 * sum(g(x, xx, .7) for xx in (-12, -7, -2, 4, 9)) * g(z, 1427, 3.) * liso(-140, -155, y)
    L = L + .7 * sum(g(z - .10 * ax, zz, 1.7 * w) for zz in (1352, 1334, 1318)) * liso(-30, -70, y)
    L = np.clip(L, 0, 1.3)
    q["cor"] = q["cor"] * (1 - .18 * L)[:, None]
    q["h"] = q["h"] - .36 * L
    PT.boca_entreaberta(F, q, M, "#8E5A4B")
    u = np.clip((ax - 14.5) / 34.5, 0, 1)
    zs = 1504 + 9 * np.sin(np.pi * (.12 + .68 * u)) - 7 * u
    fio = PT.ruido(np.c_[ax - .9 * (z - zs), z + .5 * ax], 1.6 * (2 if F.leve else 1), 852, 1, (1, 4))
    PT.pinta(q, "#5C5148", .52 * np.exp(-((z - zs) / 3.4) ** 2) * liso(11, 18, ax) * liso(54, 45, ax) * fr * np.clip(.62 + .6 * fio, 0, 1))
    f = PT.ruido(np.c_[np.where(ax > 55, y + .4 * z, x), z], 2., 12, 2, (1, 5))
    k = liso(-3.5, 3.5, PE.borda_cabelo(F.P.astype(float) / 1000) * 1000 + 3.2 * f)
    PT.pinta(q, lin(I["p"]["cabelo"]["raiz"]), .85 * k)
    q["h"] = q["h"] + .2 * k * f
    return q


def mao(F, nm):
    p = I["p"]["pele"]
    J = I["junta"]
    q = PT.mao(F, J, I["ponta"], lin(PELE), lin(SOL), .16, homem=False, unha="#CFAE98", sujo="#6A4636")
    x, y = np.abs(F.x), F.y
    dor = liso(-.1, .4, F.N[:, 2])
    pu, no = J["LeftHand"][0], J["LeftHandMiddle1"][0]
    r = PT.ruido(F.P, 30, 861, 3, texel=F.passo)
    PT.pinta(q, "#A56C54", .24 * liso(pu - 40, no, x + 20 * r) * (.8 + .3 * r))
    PT.manchas_de_idade(F, q, dor * liso(pu - 60, pu + 10, x) * liso(no + 40, no, x), p["mancha"], 13., 865)
    u = (x - pu) / (no - pu)
    v = np.zeros(len(F), np.float32)
    k = 1. if not F.leve else 2.2
    for y0, a in ((-14, 10), (5, -5), (20, 4)):
        v = np.maximum(v, np.exp(-((y - J["LeftHand"][1] - y0 - a * u - 3 * np.sin(u * 7 + y0 * .3)) / (1.7 * k)) ** 2) * liso(-.7, -.2, u) * liso(1.0, .85, u))
    v = v * dor
    q["cor"] = q["cor"] * (1 - np.c_[.11 * v, .05 * v, .015 * v])
    q["h"] = q["h"] + .55 * v
    if not F.leve:
        ru = PT.ruido(np.c_[x, y], 3.2, 862, 2, (1, 3.5))
        fi = np.exp(-(ru / .10) ** 2) * dor * liso(pu - 40, pu, x)
        q["cor"] = q["cor"] * (1 - .06 * fi)[:, None]
        q["h"] = q["h"] - .11 * fi
    return q


def cabelo(F, nm):
    p = dict(I["p"]["cabelo"])
    p.update(base="#7F7464", ponta="#AA9F8C", raiz="#443B31")      # grisalho quente: o cinza do design sai azul no render
    if nm == "sobrancelha":
        return PT.sobrancelha(F, dict(p, base="#665747"))
    if nm == "veu_fresta":
        return PT.saida(np.broadcast_to(lin(p["raiz"]), (len(F), 3)), .8)
    q = PT.penteado(F, p, (0, 10, 1440), (0, -54, 1480), 2.0, .9, .55)
    x, y, z = F.P.T
    ri = np.exp(-((x - 2) / (2.0 if not F.leve else 4)) ** 2) * liso(-100, -128, y)
    PT.pinta(q, "#9A7C66", .55 * ri)
    q["h"] = q["h"] - .8 * ri
    return q


def peca(nm, F):
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        c, r = I["olho"][nm]
        return PT.olho(F, np.array(c) - [0, 0, .6], r, "#80705C" if F.leve else "#54483C", (-.27, .16))
    if nm[:4] == "mao_":
        return mao(F, nm)
    if nm in ("cabelo", "sobrancelha", "veu_fresta"):
        return cabelo(F, nm)
    if nm == "vestido_saia":
        return saia(F)
    if nm == "saia_avesso":                                   # aparece quando ela agacha e cai: o mesmo pano, com prega e pó na barra
        a = np.arctan2(F.x, -(F.y - CY))
        q = tabaco(F, np.clip(1.1 * PT.ruido(np.c_[a * 400, F.z], 60, 871, 1, (1, 7)), -1, 1), True)
        return PT.poeira(F, q, Z_BARRA, 70, "#8C7560", .45)
    if nm[:7] == "vestido" or nm[:6] == "manga_" or nm[:5] == "rolo_":
        return vestido(F, nm)
    if nm[:3] == "veu":
        return veu(F, nm)
    if nm in ("cinto", "passador", "cinto_no") or nm[:6] == "sapato":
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
        if x[:6] == "tabaco":
            r = tabaco(G, f * .6, x.endswith("avesso"))
        elif x in ("linho", "veu"):
            r = PT.linho(G, *_cores(x), f)
        elif x == "couro":
            r = PT.couro(G, I["p"]["couro"])
        elif x == "cabelo":
            r = cabelo(G, "cabelo")
        elif x == "pele":
            r = PT.pele_base(G, lin(PELE) * .8, lin(SOL), .1)
        if r:
            for a in q:
                q[a][k] = r[a]
    return q


# ==========================================================================
def _tinge(cor, k, alvo):
    a = lin(alvo)
    return PT.mix(cor, cor.mean(1, keepdims=True) * a / a.mean(), k)


def prop(nm, F, c):
    import props as PR
    cor, rug, met, h = getattr(PR, "pintor_" + nm)(c)
    q = PT.saida(cor, rug, h, met)
    L, m = c["loc"], c["mat"]
    if nm == "tampa":                                         # castanho de barril, menos laranja; giz mais vivo, que é a conta de quem deve
        q["cor"] = PT.mix(q["cor"], _tinge(q["cor"], 1., "#8E6C48") * .90, .60)
        r = PT.ruido(L, 70, 881, 3)
        q["cor"] = q["cor"] * (1 + .08 * r)[:, None]
        gz = PR._giz(L[:, 0], L[:, 2]) * (c["zona"] == PR.ZONAS["face"])
        gr = PT.ruido(L, 2.2 if not F.leve else 9, 882, 2, texel=F.passo)
        PT.pinta(q, "#DDD6C6", .80 * np.clip(gz * (.72 + .45 * gr), 0, 1))
        PT.pinta(q, "#B9AE9C", .10 * liso(-150, -70, L[:, 2]) * liso(60, 0, np.abs(L[:, 2] + 30)) * np.clip(r + .3, 0, 1) * (L[:, 1] < -60))      # pó de conta apagada
    if nm == "cutelo":                                        # ferro escuro e quente; claro só no fio, e fosco o bastante para não cromar
        fe = q["met"] > .5
        cl = liso(.22, .42, q["cor"].mean(1)) * fe
        q["cor"] = PT.mix(q["cor"], q["cor"] * [.80, .765, .70], 1. * fe * (1 - cl))
        q["cor"] = PT.mix(q["cor"], q["cor"] * [1., .97, .92], cl)
        q["rug"] = np.where(fe, np.maximum(q["rug"] + .05 * (1 - cl), .27 if not F.leve else .34), q["rug"])
    del m
    return q
