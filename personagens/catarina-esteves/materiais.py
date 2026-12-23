"""Catarina Esteves: que superfície vai em cada peça e onde o ofício gastou. Os pintores estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dela."""
import numpy as np

from comum import pintura as PT
from comum.malha import lin, liso

# fotos de materiais.png: (título, azimute, altura, alvo, largura em m, luz)
CENTRO_X = -.06
LARGURA = 1.9
CLOSES = [("rosto e lenço", 14, 0, (0, -.24, 1.36), .34, ""), ("manto: sarja feltrada, beira de pelo", 14, 12, (.02, -.26, 1.10), .56, ""), ("barra encharcada, linha da água, anágua", 20, 12, (0, -.18, .28), .72, ""), ("a barra de costas", 200, 14, (0, .1, .34), .78, ""),
          ("mãos e cabo", 0, 34, (-.10, -.34, .88), .36, ""), ("pá: face das costas, gasta de água", -14, 50, (-.29, -.48, .77), .40, ""), ("remendo do joelho", -14, 6, (-.12, -.26, .50), .34, ""), ("cordel de sete nós", 14, 8, (.12, -.28, .74), .44, "")]
CLOSES_LEVE = [("rosto", 14, 0, (0, -.24, 1.36), .38, ""), ("manto e mãos", 14, 14, (-.02, -.26, 1.04), .84, ""), ("barra e anágua", 20, 12, (0, -.18, .34), .84, ""), ("costas", 200, 14, (0, 0, .95), 1.0, "")]

I = {}
ZC, CY, Z_BARRA, Z_BAIXO = 905., -45., 142., 125.
S0 = 13.0                                    # meio do remendo do joelho, ao longo do pano
ROSTO = dict(olho=(32., 1390.6), sobr=1416., boca=(25., 1327.5), nariz=1366., y_nariz=-169., frente=-80., x_orelha=77., labio=(4.8, 6.4), palpebra=7.4, cilio=5.4, cilio_b=5.4, fecha=.55,
             cor_labio="#9A5F4E", corado="#AE7056", testa="#C49C78", frio="#97735E", sol=.16)
PELE, SOL = "#B58D6C", "#A0714F"             # o render empurra o tom claro para o rosa: a base sai do design 4 graus para o amarelo


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"])


def _cores(k, pre=""):
    d = I["p"][k]
    s = pre + "_" if pre else ""
    return lin(d[pre or "base"]), lin(d[s + "vale"]), lin(d[s + "crista"])


def _linha(F):
    """Quanto falta (mm) para a linha da água: > 0 seco, < 0 molhado. A água sobe pelo fio em dedos desiguais."""
    import pecas as PE
    x, y, z = F.P.T
    a = np.arctan2(x, -(y - CY))
    zw = PE.linha_da_agua(a) * 1000
    s = a * 290
    if not F.leve:
        return z - zw - 6 * PT.ruido(np.c_[s, z], 46, 701, 3) - 4 * PT.ruido(np.c_[s, z], 17, 702, 2, (1, 3), F.passo)
    return z - zw - 9 * PT.ruido(np.c_[s, z], 60, 701, 2)


# ==========================================================================
def aveia(F, f=None, avesso=False):
    """Lã do vestido: trama aberta de 2, fiada em casa, com mescla. Mais amarela e mais clara que o tabaco da Guiomar."""
    F.cores = _cores("aveia")
    f = PT.dobra(F, *F.cores) if f is None else f
    b, v, c = lin("#8D7755"), lin("#4F402C"), lin("#AA926D")
    if avesso:
        b = lin(I["p"]["aveia"]["avesso"])
        v, c = b * .55, b * 1.25
    q = PT.la_aberta(F, b, v, c, 2.0, .95, np.clip(f * 1.15, -1.3, 1.3))
    a = PT.ruido(F.P, 105, 711, 3)
    q["cor"] = q["cor"] * (1 + .06 * a)[:, None]
    return q


def molhada(F, f, avesso=False):
    """Lã encharcada: o mesmo fio achatado; o que a separa da seca é o brilho largo, não só o escuro."""
    b, v, c = _cores("molhada")
    b, v, c = b * [.92, .86, .75], v * [.80, .75, .66], c * [1.16, 1.08, .94]
    if avesso:
        b, v, c = b * .72, v * .7, c * .62
    q = PT.la_aberta(F, b, v, c, 2.0, .95, np.clip(f * 1.2, -1.3, 1.3))
    r, r2 = PT.ruido(F.P, 42, 721, 3, texel=F.passo), PT.ruido(np.c_[F.u, F.v], 13, 722, 2, (1, 3.5), F.passo)
    q["cor"] = q["cor"] * (1 + .10 * r + .06 * r2)[:, None]
    q["h"] = q["h"] * .60 + .30 * r2
    q["rug"] = np.clip(.51 - .12 * np.clip(f, 0, 1) + .05 * r + .035 * r2 + .06 * np.clip(-f, 0, 1), .36, .66) + (.13 if F.leve else .04)      # na leve a face é larga e o brilho estoura inteiro
    return q


def saia(F):
    x, y, z = F.P.T
    G = F.so(np.ones(len(F), bool))
    G.cv = F.cv0
    G.cores = _cores("aveia")
    f = PT.dobra(G, *G.cores)
    a = np.arctan2(x, -(y - CY))
    fz = PT.ruido(np.c_[a * 200, z], 15 if not F.leve else 26, 731, 1, (1, 9)) * liso(ZC - 130, ZC - 30, z)      # franzido curto da cintura
    f = np.clip(f + .8 * fz, -1.3, 1.3)
    F.h0 = 1.6 * fz
    q = aveia(F, f)
    d = _linha(F)
    r = PT.ruido(F.P, 26, 732, 3, texel=F.passo)
    # barriga: respingo de sabão seco, em mancha clara de beira marcada; coxa: gota nova, escura
    if not F.leve:
        from texturas import voronoi3
        P = F.P * [1, .6, .8]
        d1, _, val = voronoi3(P.astype(np.float64), 34., 733)
        w = np.exp(-((z - 720) / 95) ** 2 - ((x + 10) / 150) ** 2) * (y < CY) * (val > .45)
        rr = .14 + .16 * val
        PT.pinta(q, "#B7A17E", (.34 * np.exp(-((d1 - rr) / .035) ** 2) + .12 * liso(rr, rr - .06, d1)) * w)
        d2, _, v2 = voronoi3((F.P * [1, .6, .7]).astype(np.float64), 21., 734)
        w = liso(210, 30, d) * (v2 > .50) * liso(.12 + .16 * v2, .05 + .12 * v2, d2)
        PT.pinta(q, "#54432F", .62 * w)
        q["rug"] = q["rug"] - .22 * w
    else:
        PT.pinta(q, "#B7A17E", .16 * np.exp(-((z - 720) / 95) ** 2 - ((x + 10) / 150) ** 2) * (y < CY) * liso(0, .7, r))
    q["cor"] = q["cor"] * (1 - .20 * liso(62, 8, d))[:, None]                         # úmido por cima da linha
    if F.leve:                                                # o retalho da leve mergulha na prega: o mesmo retalho, pintado por baixo, fecha o vão
        e = (x * 1. - y * .42) / np.hypot(1, .42)
        s_, t_ = e - S0, z - 480.5
        w = (np.abs(s_) < 74) & (np.abs(t_) < 61) & (y < CY)
        if w.any():
            R = F.so(w)
            R.u, R.v = s_[w], t_[w]
            m = remendo(R)
            for i in q:
                q[i][w] = m[i]
    k = liso(9, -26, d)
    m = molhada(F, f)
    for i in ("cor", "rug", "h"):
        q[i] = PT.mix(q[i], m[i], k) if i == "cor" else q[i] * (1 - k) + m[i] * k
    ri = np.exp(-((d - 17) / (4.2 + 2 * r if not F.leve else 8)) ** 2) * np.clip(.42 + 1.1 * r, 0, 1)      # água que secou e deixou o sal
    PT.pinta(q, "#B39D7B", (.78 if not F.leve else .70) * ri)
    ri2 = np.exp(-((d - 44 - 10 * r) / 3.) ** 2) * liso(.0, .5, r) * (not F.leve)      # maré de outro dia
    PT.pinta(q, "#A8926F", .40 * ri2)
    db, s = PT.bainha(F, lambda m_: m_[:, 2] < 180, (0, CY))
    q = PT.beira(F, q, db, s, 15., "#8B7A60", 1.6, .10)
    PT.pinta(q, "#6E6048", .26 * liso(26, 2, db + 9 * r) * (.6 + .4 * r))             # areia fina do rio
    return q


def vestido(F, nm):
    x, y, z = F.P.T
    ax = np.abs(x)
    if nm in ("vestido_corpo", "manga_E", "manga_D"):          # corpo e manga se atravessam no ombro: a sombra de um no outro viraria mancha
        w = liso(1170, 1215, z) * (liso(170, 195, ax) if nm == "vestido_corpo" else liso(292, 262, ax))
        F.perto, F.longe = F.perto + (np.maximum(F.perto, .97) - F.perto) * w, F.longe + (np.maximum(F.longe, .95) - F.longe) * w
        F.longe = .30 + .70 * F.longe
    if nm[:10] == "manga_boca":
        return aveia(F, avesso=True)
    q = aveia(F)
    r = PT.ruido(F.P, 36, 741, 3, texel=F.passo)
    q = PT.gasto(q, .34 * liso(1190, 1250, z) * (.8 + .4 * r), np.clip(q["cor"] * 1.28, 0, 1))
    if nm[:6] == "manga_":                                    # a beira da manga vive úmida
        PT.pinta(q, "#5E4E39", .58 * liso(330, 388, ax + 16 * r))
        q["rug"] = q["rug"] - .16 * liso(345, 388, ax + 16 * r)
        d = PT.bainha(F, lambda m_: np.abs(m_[:, 0]) > 360, (0, CY))[0]
        q = PT.beira(F, q, d, y + z, 12., "#A8987A", 1.3, .20)
    return q


def manto(F, nm):
    """Lã de cobertor, tinta de casca de cebola: sarja grossa de 2,4 já feltrada, com pelo na beira. Fosca de todo; o volume vem do fundo da
    prega e do tom que pegou desigual."""
    F.cores = _cores("mostarda")
    f = PT.dobra(F, *F.cores)
    b, v, c = lin("#AC833C"), lin("#5F431C"), lin("#C79F59")
    q = PT.pano(F, b, v, c, 2.4, "sarja", .965, .105, .30, .05, "caban", 230, np.clip(f * 1.05, -1.3, 1.3), dob=.86)
    x, y, z = F.P.T
    a, r = PT.ruido(F.P, 85, 751, 3), PT.ruido(F.P, 24, 752, 3, texel=F.passo)
    cz = q["cor"].mean(1, keepdims=True)
    q["cor"] = PT.mix(q["cor"], cz * lin("#A2874F") / lin("#A2874F").mean(), .46 * np.clip(.7 * a + .4 * r, 0, 1))      # tinta fraca
    q["cor"] = PT.mix(q["cor"], q["cor"] * [.90, .84, .74], .60 * np.clip(-.7 * a - .4 * r, 0, 1))                      # tinta forte
    sol = liso(1175, 1265, z) * (nm in ("manto_E", "manto_D")) * (.75 + .4 * r)
    q = PT.gasto(q, .42 * sol, np.clip(cz * lin("#C6AC78") / lin("#C6AC78").mean() * 1.22, 0, 1))
    if F.leve:
        return q
    from texturas import voronoi3
    p1, p2 = PT.ruido(F.P, 6., 753, 2, texel=F.passo), PT.ruido(np.c_[F.u, F.v], 1.7, 754, 1, (1, 6))
    d1, _, val = voronoi3(F.P.astype(np.float64), 8.5, 755)
    bo = liso(.22, .08, d1) * (val > .55)
    q["cor"] = q["cor"] * (1 + .06 * p1 + .05 * p2 - .10 * np.exp(-((d1 - .26) / .06) ** 2) * (val > .55))[:, None]
    q["cor"] = PT.mix(q["cor"], lin("#D0AE6E"), .30 * bo + .16 * liso(.9, 1.4, p2))     # bolinha e fio cru solto
    q["h"] = q["h"] + .30 * p1 + .12 * p2 + .50 * bo
    # beira: pelo curto e claro, com a costura de cobertor por dentro
    d = np.minimum(PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir"))
    if nm in ("manto_E", "manto_D", "manto_pontas"):
        pe = liso(17, 9, d + 2.5 * r) * liso(-.2, .9, PT.ruido(np.c_[F.u, F.v], 1.8, 756, 1, (6, 1)))
        q["cor"] = PT.mix(q["cor"], lin("#CDA964"), .34 * pe)
        q["h"] = q["h"] + .35 * pe
    return q


def linhos(F, nm):
    x, y, z = F.P.T
    F.cores = _cores("linho")
    b, v, c = F.cores
    r = PT.ruido(F.P, 24, 761, 3, texel=F.passo)
    if nm == "saia_de_baixo":                                 # linho molhado contra a lã escura: tem de ler a 52 graus
        q = PT.linho(F, lin("#D5CAB0"), lin("#8F8468"), lin("#E8DFC8"), PT.dobra(F, b * .95, v, c), .74, 1.2, .3)
        PT.pinta(q, "#9A8B6A", .30 * liso(Z_BAIXO + 12, Z_BAIXO - 6, z + 5 * r))
        q["rug"] = np.clip(q["rug"] - .12 + .05 * r, .5, .85)
        return q
    if nm[:4] == "meia":
        q = PT.linho(F, b * .52, v * .5, c * .55, np.zeros(len(F), np.float32), .90, 1.6, .6)
        PT.pinta(q, "#4A3E2D", .50 * liso(180, 90, z + 14 * r))
        q["rug"] = q["rug"] - .30 * liso(180, 90, z + 14 * r)
        return q
    q = PT.linho(F, b * [1.02, 1.01, 1.02], v * .82, c * 1.03, PT.dobra(F, *F.cores), .91, 1.2, .16 if nm[:5] == "lenco" else .30)
    if nm in ("lenco", "lenco_barra"):                        # testa úmida
        te = liso(-70, -122, y) * liso(1500, 1466, z + 8 * r)
        PT.pinta(q, "#94855F", .46 * te * (.75 + .4 * r))
        PT.pinta(q, "#7D6E4C", .20 * np.exp(-((te - .4 + .2 * r) / .13) ** 2) * (te > .03))
        q["rug"] = q["rug"] - .16 * te
        q["h"] = q["h"] + .6 * PT.ruido(F.P, 20, 762, 2)
    if nm == "gola":
        PT.pinta(q, "#A08E66", .34 * (.6 + .5 * r))
    if nm == "faixa":                                         # duas voltas: o fundo entre elas e a água que as mãos deixam na frente
        PT.pinta(q, "#8E7F5F", .44 * np.exp(-((x + 40) / 90) ** 2) * (y < -80) * (.6 + .5 * r))
        PT.pinta(q, "#A8936A", .38 * np.clip(.4 + r, 0, 1))
        q["cor"] = q["cor"] * [.97, .94, .87]
        e = np.minimum(PT.bainha_uv(F, "baixo"), PT.bainha_uv(F, "alto"))
        q["cor"] = q["cor"] * (1 - .16 * PT.g_(e, 5, 1.6 if not F.leve else 3.5))[:, None]
    if nm in ("lenco_no", "lenco_pontas"):
        PT.pinta(q, "#A08E66", .24 * (.5 + .5 * r))
    return q


def remendo(F):
    F.cores = _cores("aveia", "remendo")
    q = PT.la_aberta(F, lin("#725D43"), lin("#3E3223"), lin("#8C755A"), 2.6, .95, PT.dobra(F, *F.cores))
    r = PT.ruido(F.P, 16, 771, 3, texel=F.passo)
    d = np.minimum(np.minimum(PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir")), np.minimum(PT.bainha_uv(F, "baixo"), PT.bainha_uv(F, "alto")))
    q = PT.gasto(q, .62 * liso(22, 50, d + 10 * r), lin("#9A8465"))                   # joelho na pedra: puído no meio
    q["cor"] = q["cor"] * (1 - .42 * liso(6, 1, d))[:, None]
    q["h"] = q["h"] + 1.0 * liso(3, 9, d)
    if F.leve:                                                # alinhavo largo: a cruz não cabe em pontos de 5 mm
        fio, _ = PT.pontos_de_linha(d, np.where(np.minimum(F.u - F.u.min(), F.u.max() - F.u) < np.minimum(F.v - F.v.min(), F.v.max() - F.v), F.v, F.u), 10., 20., 12., 3.2)
        q["cor"] = PT.mix(q["cor"], lin("#CFC4A8"), .70 * fio)
    return q


def sapato(F, nm):
    p = I["p"]["couro"]
    q = PT.couro(F, p, .60, tira=False)
    if nm[:4] == "tira":
        return q
    r = PT.ruido(F.P, 12, 7, 3, texel=F.passo)
    q = PT.gasto(q, liso(-160, -205, F.y) * liso(14, 30, F.z) * (.40 + .40 * r), lin(p["quina"]), .62)
    k = liso(38, 25, F.z + 7 * r)                             # empapado até a costura: escuro, liso, com a risca da água em cima
    PT.pinta(q, lin(p["molhado"]) * .70, .82 * k)
    q["rug"] = q["rug"] * (1 - k) + (.37 + .05 * r) * k
    PT.pinta(q, "#A98E68", .40 * np.exp(-((F.z + 7 * r - 42) / (2.2 if not F.leve else 5)) ** 2) * np.clip(.6 + r, 0, 1))
    s = PT.g_(F.z, 11, 1.8 if not F.leve else 4) * (np.abs(F.N[:, 2]) < .8)
    q["cor"] = q["cor"] * (1 - .5 * s)[:, None]
    q["h"] = q["h"] - 1.1 * s
    return q


# ==========================================================================
def cabeca(F):
    import pecas as PE
    M = dict(ROSTO, base=lin(PELE), queimado=lin(SOL))
    q = PT.rosto(F, M)
    x, y, z = F.P.T
    ax, g = np.abs(x), PT.g_
    n2 = PT.ruido(F.P, 24, 781, 3, texel=F.passo)
    fr = liso(-80, -108, y)
    xo, zo = ROSTO["olho"]
    # vento e sol de rio: calor pouco e espalhado, nunca bola rosa na maçã
    PT.pinta(q, "#A66A4C", np.clip(.16 * g(z, 1366, 22) * g(ax, 46, 24) * fr * (1 + .3 * n2) + .16 * g(z, 1368, 12) * liso(18, 8, ax) * liso(-148, -164, y), 0, .4))
    PT.pinta(q, "#BC9A70", .22 * liso(1312, 1290, z) * (.7 + .3 * n2))
    w = 1. if not F.leve else 2.1
    L = .55 * sum(g(z, zz + 1.1 * np.sin(x * .09 + zz), .8 * w) for zz in (1431, 1438)) * liso(38, 20, ax) * fr
    L = L + .8 * sum(g(z, zo + dz + (ax - xo - 17) * dz * .12, .7 * w) for dz in (-4.5, -1, 3)) * liso(xo + 17, xo + 20, ax) * liso(xo + 34, xo + 25, ax)      # aperta os olhos contra o reflexo
    L = L + .7 * g(ax - 19 - .42 * (1360 - z), 0, 1.6 * w) * liso(1322, 1332, z) * liso(1364, 1352, z) * fr
    L = np.clip(L, 0, 1.4)
    q["cor"] = q["cor"] * (1 - .16 * L)[:, None]
    q["h"] = q["h"] - .32 * L
    PT.boca_entreaberta(F, q, M, "#94604F")
    # pelo miúdo em volta da sobrancelha
    u = np.clip((ax - 15) / 36.5, 0, 1)
    zs = 1412.5 + 7.5 * np.sin(np.pi * (.12 + .68 * u)) - 5 * u
    fio = PT.ruido(np.c_[ax - .9 * (z - zs), z + .5 * ax], 1.6 * (2 if F.leve else 1), 782, 1, (1, 4))
    PT.pinta(q, lin(I["p"]["cabelo"]["base"]), .55 * np.exp(-((z - zs) / 3.8) ** 2) * liso(11, 18, ax) * liso(56, 48, ax) * fr * np.clip(.62 + .6 * fio, 0, 1))
    f = PT.ruido(np.c_[np.where(ax > 55, y + .4 * z, x), z], 2., 12, 2, (1, 5))
    k = liso(-3.5, 3.5, PE.borda_cabelo(F.P.astype(float) / 1000) * 1000 + 3.2 * f)
    PT.pinta(q, lin(I["p"]["cabelo"]["raiz"]) * 1.5, .90 * k)
    q["h"] = q["h"] + .2 * k * f
    return q


def mao(F, nm):
    q = PT.mao(F, I["junta"], I["ponta"], lin(PELE), lin(SOL), .16, homem=False, unha="#D8B8A0", sujo="#7E5240")
    x, y, z = np.abs(F.x), F.y, F.z
    J = I["junta"]
    pu, no = J["LeftHand"][0], J["LeftHandMiddle1"][0]
    dor = liso(-.2, .4, F.N[:, 2])
    r, r2 = PT.ruido(F.P, 30, 791, 3, texel=F.passo), PT.ruido(F.P, 9, 792, 3, texel=F.passo)
    # água fria: começa num véu no meio do antebraço e só fecha na mão, mais forte no nó e na ponta dos dedos
    k = .20 * liso(pu - 120, pu - 10, x + 26 * r) + .24 * liso(pu - 15, no, x + 12 * r) + .16 * liso(no + 20, no + 70, x)
    PT.pinta(q, "#AC664F", k * (.85 + .25 * r2) * (.72 + .28 * dor))
    P = np.c_[x, y, z]
    n = np.zeros(len(F), np.float32)
    for d in ("Index", "Middle", "Ring", "Pinky"):
        for i, w in ((1, 12.), (2, 8.5), (3, 7.5)):
            n = np.maximum(n, np.exp(-(np.linalg.norm(P - np.array(J[f"LeftHand{d}{i}"]), axis=1) / w) ** 2))
    PT.pinta(q, "#A0553F", .40 * n * dor)
    if not F.leve:                                            # pele rachada no nó: risco fino, seco, esbranquiçado em volta
        ru = PT.ruido(np.c_[x * 1.6, y], 3.6, 793, 2, (1, 2.2))
        fi = np.exp(-(ru / .10) ** 2) * n * dor
        PT.pinta(q, "#7E3F30", .42 * fi)
        q["h"] = q["h"] - .25 * fi
        ve = np.exp(-((y - J["LeftHand"][1] - 10 * np.sin((x - pu) * .035) - 6) / 1.8) ** 2) * dor * liso(pu - 170, pu - 120, x) * liso(no - 10, no - 40, x)
        q["h"] = q["h"] + .4 * ve
        q["cor"] = q["cor"] * (1 - np.c_[.07 * ve, .02 * ve, 0 * ve])
    q["rug"] = q["rug"] - .06 * liso(pu - 20, no, x)
    return q


def cabelo(F, nm):
    p = I["p"]["cabelo"]
    if nm == "sobrancelha":
        return PT.sobrancelha(F, p)
    if nm == "lenco_fresta":
        return PT.saida(np.broadcast_to(lin(p["raiz"]) * 1.2, (len(F), 3)), .8)
    if nm == "cabelo_solto":
        q = PT.cabelo(F, p, .8)
        mo = (F.x > 55) * liso(-78, -84, F.y)                 # a mecha da têmpora, colada de água
        q["cor"] = q["cor"] * (1 - .35 * mo)[:, None]
        q["rug"] = q["rug"] * (1 - mo) + .42 * mo
        return q
    return PT.penteado(F, p, (0, 40, 1340), (0, -45, 1400), claro=.9)


def peca(nm, F):
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        c, r = I["olho"][nm]
        return PT.olho(F, np.array(c) - [0, 0, .6], r, "#86694A" if F.leve else "#5E4830", (-.27, .16))
    if nm[:4] == "mao_":
        return mao(F, nm)
    if nm[:6] == "cabelo" or nm in ("sobrancelha", "lenco_fresta"):
        return cabelo(F, nm)
    if nm == "vestido_saia":
        return saia(F)
    if nm == "saia_avesso":
        F.cores = _cores("molhada")
        return molhada(F, np.clip(PT.ruido(np.c_[np.arctan2(F.x, -(F.y - CY)) * 280, F.z], 48, 735, 1, (1, 6)), -1, 1), True)
    if nm[:7] == "vestido" or nm[:5] == "manga":
        return vestido(F, nm)
    if nm[:5] == "manto":
        return manto(F, nm)
    if nm == "remendo":
        return remendo(F)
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
        G.cores = _cores("aveia")
        r = None
        if x == "aveia":
            r = aveia(G, f)
        elif x[:7] == "molhada":
            r = molhada(G, f, x.endswith("avesso"))
        elif x == "linho":
            r = PT.linho(G, *_cores("linho"), f)
        elif x == "mostarda":                                 # o verso do manto: a mesma tinta, um tom abaixo
            r = PT.pano(G, lin("#8A672E"), lin("#5F431C"), lin("#AC833C"), 2.4, "sarja", .96, asset="caban", f=f * .5)
        elif x == "couro":
            r = PT.couro(G, I["p"]["couro"])
        elif x == "cabelo":
            r = PT.penteado(G, I["p"]["cabelo"], (0, 40, 1340), (0, -45, 1400))
        elif x == "pele":
            r = PT.pele_base(G, lin(PELE) * .8, lin(SOL), .1)
        if r:
            for a in q:
                q[a][k] = r[a]
    return q


# ==========================================================================
def prop(nm, F, c):
    import props as PR
    cor, rug, met, h = getattr(PR, "pintor_" + nm)(c)
    q = PT.saida(cor, rug, h, met)
    L = c["loc"]
    if nm == "batedor":                                       # lavada de anos: mais cinza e clara que a pá da Maria; a mão deixou o cabo pardo
        s = L[:, 2] + PR.ORIGEM_S
        pa = liso(240, 300, s)
        m = q["cor"].mean(1, keepdims=True)
        q["cor"] = PT.mix(q["cor"], np.clip(m * lin("#BDB094") / lin("#BDB094").mean() * 1.02, 0, 1), .60 * pa)
        q["cor"] = PT.mix(q["cor"], q["cor"] * [.92, .84, .74], .5 * (1 - pa))
        if F.leve:                                            # a 512 o veio some: faixas largas ao comprido
            v = PT.ruido(np.c_[L[:, 0], s], 9, 795, 2, (1, 14))
            q["cor"] = q["cor"] * (1 + .13 * v * pa)[:, None]
    if nm == "cordel":
        q["cor"] = np.clip(q["cor"] * (1.10 if not F.leve else 1.25), 0, 1)
    return q
