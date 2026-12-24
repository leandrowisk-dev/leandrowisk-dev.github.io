"""Soeiro Nogueira: que superfície vai em cada peça e onde a obra gastou. Os pintores comuns estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dele.
O que é só dele: couro cru, cal de obra, corda torcida e feltro."""
import sys

import numpy as np

import texturas as T
from comum import materiais as MT, pintura as PT
from comum.malha import lin, liso

ARMAS = ("vara", "pano_de_sinal")                             # `corda` aqui é a de puxar, vestida
QUALI = {"leve": dict(cor=88, normal=88, orm=80)}            # as ações ainda vão somar ~650 KB: a leve tem de chegar abaixo de 1,2 MB
# fotos de materiais.png: (título, azimute, altura, alvo, largura em m, luz)
CENTRO_X, SOBE = -.10, .46
LARGURA = 2.22
PREVIEW = -26
TPOSE = ((0, -.05, .955), 2.12)
CLOSES = [("capa e almofada", -34, 22, (-.14, -.10, 1.40), .60, ""), ("capa: costas", 205, 14, (-.08, 0, 1.36), .66, ""), ("corda e nó", 14, 12, (.02, -.2, 1.28), .46, ""), ("pano da vara", 160, 6, (-.44, .50, 2.28), .66, ""),
          ("chapéu, de cima", 14, 46, (0, -.05, 1.80), .46, ""), ("botas e cal", 28, 16, (0, -.10, .20), .56, ""), ("túnica: ombro, manga e barra", 48, 10, (.06, -.05, 1.12), 1.06, ""), ("rosto", 12, -2, (0, -.20, 1.70), .32, "")]
CLOSES_LEVE = CLOSES
NA_POSE = ("capa", "capa_beira", "capa_avesso", "almofada", "tunica_corpo", "tunica_cintura")
DOBRAS = ((-14., 8., .75), (-92., 11., 1.), (-128., 10., 1.1))      # as três dobras do couro, como em capa.py

I = {}
CY, ZC, Z_BARRA, Z_CANO = -30., 1060., 620., 400.
CHAPEU, R_ABA = np.array([0., -54., 1779.]), 190.
CAL, CAL_CLARA = "#A79E8C", "#C2BAA8"


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"], ombro=dict(np.load(MT._pasta_base("soeiro-nogueira", versao) / "ombro.npz")))


def poses_de_oclusao(PZ, c):
    """A pose parada, que é a que o jogo mostra: na T-pose a capa é uma asa e tapa o braço. De caminho, guarda onde cada ponto do ombro
    fica nessa pose, para a pintura achar a calha da vara, a faixa da corda e as dobras do couro."""
    ps = PZ.POSES["parada"](c)[0]
    D = ps.deltas()[:, :3]
    k = {"eixo_p": c.ombro["eixo"][0], "eixo_d": c.ombro["eixo"][1], "raio": c.ombro["eixo"][2], "corda": np.vstack(c.ombro["voltas"])}
    for nm in NA_POSE:
        m = c.pecas[nm]
        k[nm + "_V"], k[nm + "_M"] = m.V, np.einsum("nb,bij->nij", m.W, D)
    k["oval_uv"] = c.pecas["almofada"].oval[0]
    np.savez(MT._pasta_base("soeiro-nogueira", sys.argv[3]) / "ombro.npz", **k)
    return [ps]


def _parado(F, nm):
    """Onde o ponto está na pose parada, em mm, e a sua normal lá."""
    from scipy.spatial import cKDTree
    o = I["ombro"]
    d, i = cKDTree(o[nm + "_V"]).query(F.P / 1000, 4, workers=2)
    w = 1 / np.maximum(d, 1e-5) ** 2
    M = np.einsum("nk,nkij->nij", w / w.sum(1, keepdims=True), o[nm + "_M"][i])
    X = np.einsum("nij,nj->ni", M[:, :, :3], F.P / 1000) + M[:, :, 3]
    N = np.einsum("nij,nj->ni", M[:, :, :3], F.N)
    return (X * 1000).astype(np.float32), (N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)).astype(np.float32)


def _perto_de(X, A):
    """Distância (mm) de cada ponto à nuvem A (m)."""
    from scipy.spatial import cKDTree
    return cKDTree(np.asarray(A) * 1000).query(X, workers=2)[0].astype(np.float32)


def _da_beira(F, peca):
    """Distância (mm, em descanso) à beirada aberta de uma peça, ao longo das arestas e não só dos vértices."""
    return PT.bainha(PT.Pontos(**{**F.__dict__, "peca": peca}), lambda m: m[:, 2] > -1)[0]


def _cores(k, pre=""):
    d = I["p"][k]
    s = pre + "_" if pre else ""
    return lin(d[pre or "base"]), lin(d[s + "vale"]), lin(d[s + "crista"])


def cal(F, q, k, cor=CAL, grao=1.):
    """Pó de pedra e cal: véu fosco que assenta em grão. k = quanto há (0..1)."""
    n = PT.ruido(F.P, 5, 601, 2, texel=F.passo) if not F.leve else 0.
    k = np.clip(k * (1 + .35 * grao * n), 0, 1)
    PT.pinta(q, cor, k)
    q["rug"] = q["rug"] + (.96 - q["rug"]) * np.clip(1.4 * k, 0, 1)
    return q


# ==========================================================================
# Couro cru: a peça que se vê de cima
# ==========================================================================
# o tom do design (#B39272) sob a luz quente sai rosado: a mesma claridade, 6 graus para o ocre e um pouco mais cinza
CRU = dict(base="#AC9470", crista="#D3C09E", vale="#5F4C38", cinza="#9F9078", ocre="#9F815B", sebo="#6E563A")


def couro_cru(F, X, seme=0, liso_=0., grao=1.):
    """Pele grossa curtida ao sol: mancha larga, poro, ruga de pele, cicatriz e lustro que vai e vem. Nada de trama nem de felpa.
    `liso_` (0..1): onde o uso fechou o poro. Devolve (q, tom largo)."""
    b, v, c = (lin(CRU[k]) for k in ("base", "vale", "crista"))
    n = len(F)
    X = np.asarray(X, np.float32) @ np.float32([[.80, .36, -.48], [-.60, .48, -.64], [0, .80, .60]])      # fora dos eixos: a grelha do ruído não alinha com o corte
    a = PT.ruido(X, 170, 611 + seme, 2)
    w = np.c_[PT.ruido(X, 60, 612, 2), PT.ruido(X, 60, 613, 2), PT.ruido(X, 60, 614, 2)] * 22
    m = PT.ruido(X + w, 66, 615 + seme, 4, texel=F.passo)
    f = PT.ruido(X + .5 * w, 17, 616 + seme, 3, texel=F.passo)
    cor = np.broadcast_to(b, (n, 3))
    cor = PT.mix(cor, lin(CRU["cinza"]), .75 * liso(-.15, .75, m))
    cor = PT.mix(cor, lin(CRU["ocre"]), .60 * liso(-.10, -.85, m))
    cor = cor * (1 + .10 * a + .07 * f)[:, None]
    # mancha de água: poça que secou, com a beira escura
    r = PT.ruido(X + 1.3 * w, 120, 617 + seme, 3, texel=F.passo)
    cor = cor * (1 - .13 * np.exp(-((r - .42) / .045) ** 2) - .06 * liso(.40, .55, r))[:, None]
    # sebo e chuva: malhas escuras e lisas; entre elas o couro secou, claro e fosco. É esta troca de brilho que o separa de um pano
    s1 = liso(.05, .75, PT.ruido(X + w, 95, 618 + seme, 3, texel=F.passo) + .35 * f)
    cor = PT.mix(cor, lin(CRU["sebo"]), .40 * s1)
    rug = .77 + .05 * f - .22 * s1
    h = .30 * f
    if F.leve:
        ru = PT.ruido(X + .35 * w, 30, 621, 2, (1, 1, 2.2), F.passo)      # sem poro o couro clareava e lia pano: ruga larga e um tom abaixo
        ru = np.exp(-(ru / .13) ** 2) * liso(-.4, .5, a + .5 * m)
        cor = PT.mix(cor * [.90, .87, .82] * (1 + .10 * f)[:, None], v, .26 * ru)
        return PT.saida(cor, rug - .30 * liso_, h - .5 * ru), m
    ft = PT.foto(F, "fabric_leather_02", 300)
    # rugas da pele: rede de linhas finas e tortas, mais juntas onde a pele era frouxa
    z = liso(-.55, .55, a + .5 * m)
    r1, r2 = PT.ruido(X + .35 * w, 13, 621, 2, (1, 1, 2.3), F.passo), PT.ruido(X + .35 * w, 8, 622, 2, (2.0, 1, 1), F.passo)
    ru = np.maximum(np.exp(-(r1 / .085) ** 2), .75 * np.exp(-(r2 / .10) ** 2)) * z * (1 - .7 * liso_)
    d1, d2, val = T.voronoi3(X.astype(np.float64), 3.4, 623)
    po = liso(.20, .03, d2 - d1) * (1 - .8 * liso_)
    g3 = PT.ruido(X, 2.4, 624, 1)
    cor = cor * (1 + .045 * ft + .03 * g3 + .05 * (val - .5))[:, None]
    cor = PT.mix(cor, v, .16 * po + .30 * ru)
    h = h + grao * (-.20 * po - .42 * ru + .14 * ft + .10 * (val - .5))
    # cicatriz e arranhão de pedra
    for u, s_ in ((.7, 625), (-1.1, 626), (.1, 627)):
        k = PT.ruido(np.c_[X[:, 0] + u * X[:, 2], X[:, 2] - u * X[:, 0]], 4.0, s_, 1, (1, 26)) * liso(-.1, .6, f * np.sign(u) + .3)
        k = liso(1.02, 1.25, k)
        cor, h = PT.mix(cor, c, .50 * k), h - .25 * k
    return PT.saida(cor, rug + .05 * po + .04 * ru - .30 * liso_, h), m


def capa(F, nm):
    X, N = _parado(F, nm)
    o, le = I["ombro"], F.leve
    b, v, c = (lin(CRU[k]) for k in ("base", "vale", "crista"))
    cima = liso(.15, .85, N[:, 2])
    kk = 2. if le else 1.
    dc = _perto_de(X, o["corda"]) - 17                        # à face da corda
    faixa = liso(16, 2, dc)
    q, m = couro_cru(F, X, 0, .8 * faixa)
    r2 = PT.ruido(X, 26, 631, 3, texel=F.passo)
    if nm == "capa":
        g = np.degrees(np.arctan2(X[:, 0], -(X[:, 1] + 26)))
        g = np.where(g > 60, g - 360, g)
        U = np.clip((1560 - X[:, 2]) / 360, 0, 1)
        fz, cr = np.zeros(len(F)), np.zeros(len(F))
        for gk, w, f in DOBRAS:                               # dobra dura: vale largo dos lados, fio claro e gasto na crista
            d = (g - gk - 5 * np.sin(2.4 * U)) / w + .16 * r2
            fz += f * (np.exp(-np.abs(d) ** 1.5) - .80 * np.exp(-((np.abs(d) - 1.7) / .65) ** 2)) * U ** .8
            cr += f * np.exp(-(d / (.16 * kk)) ** 2) * liso(.12, .5, U) * liso(-.9, .3, PT.ruido(np.c_[g * 6, X[:, 2]], 30, 632, 3, (1, 2), F.passo))
        PT.pinta(q, v, .62 * np.clip(-fz, 0, 1))
        PT.pinta(q, c, .34 * np.clip(fz, 0, 1))
        PT.pinta(q, c * 1.06, .72 * np.clip(cr, 0, 1))
        q["rug"] = q["rug"] - .12 * np.clip(fz, 0, 1)
        q["h"] = q["h"] + F.h0 * .9 + .4 * np.clip(cr, 0, 1)
        # vincos de dobrar, atravessados, onde o couro parte ao erguer o braço
        lado = liso(-40, -62, g) * liso(-150, -112, g)
        vi = PT.ruido(np.c_[g * 5.5 + 8 * r2, X[:, 2] + 10 * m], 30, 633, 2, (3.4, 1), F.passo)
        vi = np.exp(-(vi / (.055 * kk)) ** 2) * liso(.1, .7, lado + .35 * r2) * liso(1230, 1290, X[:, 2])
        PT.pinta(q, v, (.50 if not le else .42) * vi)
        PT.pinta(q, c, .30 * liso(.02, .10, vi) * (1 - liso(.3, .7, vi)))
        q["h"] = q["h"] - .5 * vi
        # sebo do pescoço, da mão que segura a vara e em volta da almofada
        al = _da_beira(F, "almofada")
        se = np.clip(.60 * liso(1510, 1575, X[:, 2] + 14 * r2) + .55 * np.exp(-(((X[:, 0] + 150) / 60) ** 2 + ((X[:, 2] - 1215) / 45) ** 2)) * (X[:, 1] < -60) * (.8 + .4 * r2), 0, 1)
        PT.pinta(q, CRU["sebo"], .62 * se)
        q["rug"] = q["rug"] - .16 * se
        so = liso(26, 2, al + 3 * r2)
        PT.pinta(q, v, .52 * so)
        db = np.where(X[:, 2] > 1500, 99, _da_beira(F, "capa"))
        e = db + 3.5 * r2
        PT.pinta(q, c, .62 * liso(9 if not le else 10, 2, e) * liso(-1.0, .1, r2 + m))      # beira crua, mais clara, comida aqui e ali
        PT.pinta(q, v, .46 * np.exp(-((e - 15) / (6 if not le else 8)) ** 2))
        q["h"] = q["h"] + .7 * liso(18, 6, e)
        ba = liso(70, 5, X[:, 2] - np.interp(np.abs(g), [0, 40, 75, 100, 140, 180], [1180, 1196, 1220, 1212, 1156, 1120]) + 26 * r2)
        po = np.clip(.42 * cima * liso(-.35, .55, r2 + .6 * m) + .34 * ba * liso(-.2, .6, r2) + .28 * np.clip(-fz, 0, 1) * liso(-.2, .5, r2), 0, .7)
    else:
        fi = PT.ruido(np.c_[F.u, F.v], 3 * kk, 634, 2, (3, 1), F.passo)
        q["cor"] = PT.mix(q["cor"], c * (1.02 + .12 * fi)[:, None], .74)
        q["rug"] = np.full(len(F), .84, np.float32)
        q["h"] = q["h"] + .25 * fi
        po = .12 * cima
    PT.pinta(q, v, .55 * faixa)                               # a corda aperta e suja o couro
    PT.pinta(q, CRU["sebo"], .35 * liso(34, 6, dc) * (1 - faixa) * (.6 + .5 * r2))
    q = cal(F, q, po * (1 - .7 * faixa), "#C6BEAC")
    ao = .35 * F.perto + .65 * F.longe
    q["cor"] = PT.mix(q["cor"], v * .55, np.clip(1 - ao, 0, 1) ** 1.2 * .62)
    q["rug"] = np.clip(q["rug"], .42, .96)
    return q


def almofada(F, nm):
    """Acolchoada, cosida a ponto grosso: mais escura de sebo que a capa e lustrosa onde a vara roça."""
    from scipy.spatial import cKDTree
    o, le = I["ombro"], F.leve
    X, N = _parado(F, nm)
    d, i = cKDTree(o["almofada_V"]).query(F.P / 1000, 3)
    w = 1 / np.maximum(d, 1e-5) ** 2
    p = ((w / w.sum(1, keepdims=True))[..., None] * o["oval_uv"][i]).sum(1) * 1000
    r = (np.abs(p[:, 0] / 115) ** 2.3 + np.abs(p[:, 1] / 85) ** 2.3) ** (1 / 2.3)
    a = np.arctan2(p[:, 1] / 85, p[:, 0] / 115)
    kk = 2. if le else 1.
    s = (X / 1000 - o["eixo_p"]) @ o["eixo_d"]
    dv = np.linalg.norm(X / 1000 - o["eixo_p"] - s[:, None] * o["eixo_d"], axis=1) * 1000 - float(o["raio"]) * 1000
    r2 = PT.ruido(X, 14, 641, 3, texel=F.passo)
    pol = liso(17, 2, dv + 3 * r2)                            # calha da vara
    dc = _perto_de(X, o["corda"]) - 17
    fx = liso(12, 1, dc)
    alto = liso(.80, .25, r) * liso(.2, .8, N[:, 2])
    q, _ = couro_cru(F, X, 40, np.clip(.45 * alto + pol + .7 * fx, 0, 1), .8)
    b, v, c = lin("#A28760"), lin("#5D4830"), lin("#CDB68C")
    q["cor"] = q["cor"] * (b / lin(CRU["base"]))
    PT.pinta(q, c, .30 * alto * (1 - pol) * (.8 + .3 * r2))
    PT.pinta(q, "#8A6A41", .66 * pol)                         # couro brunido: escuro, quente e liso, com a beira clara
    PT.pinta(q, c, .55 * np.exp(-((dv - 17 - 3 * r2) / (4 * kk)) ** 2))
    PT.pinta(q, v, .55 * fx)
    # gomos do acolchoado
    go = np.maximum(np.exp(-(p[:, 1] / (2.6 * kk)) ** 2), np.exp(-(p[:, 0] / (2.6 * kk)) ** 2)) * (r < .84)
    q["cor"] = q["cor"] * (1 - .30 * go * (1 - .5 * pol))[:, None]
    q["h"] = q["h"] - 1.1 * go
    # pesponto grosso de linha encerada, afundado 2
    ra = 100 * (r - .885)
    su = np.exp(-(ra / (4.2 * kk ** .5)) ** 2)
    q["cor"] = q["cor"] * (1 - .42 * su)[:, None]
    npt = 44 if not le else 20
    fase = (a / (2 * np.pi) * npt) % 1 - .5
    fio = liso(.36, .28, np.abs(fase)) * liso(2.1 * kk, 1.1 * kk, np.abs(ra + 4 * fase))
    PT.pinta(q, "#D3C5A2", (.92 if not le else .16) * fio)
    q["h"] = q["h"] - 2.0 * su + 1.3 * fio * (not le)
    PT.pinta(q, v, .62 * liso(.93, 1.0, r))
    q = cal(F, q, (.26 if not le else .10) * liso(.55, .85, r) * liso(.0, .7, r2) * (1 - fio) * (1 - pol), "#C6BEAC")
    ao = .35 * F.perto + .65 * F.longe
    q["cor"] = PT.mix(q["cor"], v * .6, np.clip(1 - ao, 0, 1) ** 1.2 * .55)
    q["rug"] = np.clip(.70 + .05 * r2 - .10 * alto - .28 * pol - .20 * fx + .12 * su, .38, .95)
    return q


def avesso_cru(F):
    """O lado da carne: camurça felpuda, sem poro."""
    b = lin("#85704F")
    m1, m2, m3 = PT.ruido(F.P, 60, 651, 3), PT.ruido(F.P, 13, 652, 3, texel=F.passo), PT.ruido(F.P, 2.6, 653, 2, texel=F.passo)
    cor = b * (1 + .12 * m1 + .10 * m2 + (0 if F.leve else .10 * m3))[:, None]
    ao = .4 * F.perto + .6 * F.longe
    return PT.saida(PT.mix(cor, b * .35, np.clip(1 - ao, 0, 1) * .6), .93, .3 * m2 + (0 if F.leve else .18 * m3))


# ==========================================================================
# Lã: túnica, gola e calça
# ==========================================================================
# cinza de pedra: o tom do design puxado 1 grau para o quente, porque a contraluz fria o levava para o verde-água
PEDRA = dict(base="#696257", vale="#38322B", crista="#7F766A", avesso="#3F3932", desbotado="#83796B")


def pedra(F, f=None, avesso=False):
    F.cores = _cores("pedra")
    f = PT.dobra(F, *F.cores) if f is None else f
    b, v, c = (lin(PEDRA[k]) for k in ("base", "vale", "crista"))
    if avesso:
        b = lin(PEDRA["avesso"])
        v, c = b * .5, b * 1.3
    q = PT.pano(F, b, v, c, 1.8, "sarja", .95, .110, .28, .055, "caban", 274, f, dob=1.05)
    # lã de ovelha branca e preta fiada junta: mescla ao longo do fio, e meada que muda de tom
    me = PT.ruido(np.c_[F.u, F.v], 3.0 if not F.leve else 12, 661, 2, (1, 9), F.passo)
    fx = PT.ruido(np.c_[F.u, F.v], 15, 662, 2, (12, 1), F.passo)
    q["cor"] = q["cor"] * (1 + .085 * np.clip(me, -1.2, 1.2) + .045 * fx)[:, None]
    n = PT.ruido(F.P, 80, 663, 3, texel=F.passo)
    q["cor"] = PT.mix(q["cor"], q["cor"].mean(1, keepdims=True) * lin("#8E7F68") / lin("#8E7F68").mean(), .55 * np.clip(n, 0, 1))
    if not F.leve:
        q["h"] = q["h"] + .12 * me
    return q


def tunica(F, nm):
    x, y, z = F.P.T
    ax = np.abs(x)
    J = I["junta"]
    if nm == "tunica_corpo" or nm[:6] == "manga_":            # corpo e manga atravessam-se no ombro: a sombra de um no outro viraria mancha
        w = liso(1340, 1390, z) * (liso(165, 195, ax) if nm == "tunica_corpo" else liso(300, 260, ax))
        F.perto, F.longe = F.perto + (np.maximum(F.perto, .97) - F.perto) * w, F.longe + (np.maximum(F.longe, .95) - F.longe) * w
        F.longe = .25 + .75 * F.longe
    if nm in ("tunica_corpo", "tunica_cintura"):              # a emenda das duas cascas a meio do peito não faz sombra
        w = np.exp(-((z - 1372) / 14) ** 2)
        F.perto, F.longe = F.perto + (1 - F.perto) * w, F.longe + (np.maximum(F.longe, .9) - F.longe) * w
    av = "avesso" in nm or "boca" in nm
    q = pedra(F, avesso=av)
    if av:
        return q
    r, r2 = PT.ruido(F.P, 62, 671, 3, texel=F.passo), PT.ruido(F.P, 16, 672, 3, texel=F.passo)
    d_ = lin(PEDRA["desbotado"])
    tom = np.clip(q["cor"].mean(1, keepdims=True) / lin(PEDRA["base"]).mean(), .3, 1.4)
    esq = liso(-20, 60, x)                                    # sol e chuva só no ombro que a capa não cobre
    if nm == "tunica_corpo":
        k = .58 * liso(1420, 1510, z + 18 * r) * esq
    elif nm[:6] == "manga_":
        k = .52 * liso(.05, .75, F.N[:, 2]) * liso(620, 260, ax + 34 * r) * (x > 0) + .06
    else:
        k = .14 * np.clip(r, 0, 1)
    q = PT.gasto(q, np.clip(k * (.85 + .3 * r), 0, .85), d_ * tom)
    if nm[:6] == "manga_":
        xe = J["LeftForeArm"][0]
        co = np.exp(-((ax - xe) / 46) ** 2) * liso(-.2, .5, F.N[:, 1])
        q = PT.gasto(q, .46 * co * (.8 + .4 * r2), d_ * 1.02 * tom, .88)      # cotovelo ralo
        PT.pinta(q, "#5B5142", .30 * liso(655, 700, ax) * (.7 + .5 * r))      # punho encardido
        q = cal(F, q, .34 * liso(560, 730, ax + 40 * r) * liso(.0, .75, r2), CAL_CLARA)
        q["cor"] = q["cor"] * (1 - .34 * PT.g_(ax, 699, 2.2 if not F.leve else 5))[:, None]
    if nm in ("tunica_corpo", "tunica_cintura"):
        X, _ = _parado(F, nm)
        dc = _perto_de(X, I["ombro"]["corda"]) - 17           # a corda enegrece e feltra a lã por onde passa
        PT.pinta(q, "#4B4337", .50 * liso(26, 0, dc + 5 * r2))
        q["h"] = q["h"] * (1 - .5 * liso(20, 0, dc))
        q = cal(F, q, .10 * liso(.1, .8, r + .5 * r2) * liso(1130, 1300, z), CAL)
    if nm[:12] == "tunica_barra" or nm[:12] == "tunica_beira":
        d, a = PT.bainha(F, lambda m: m[:, 2] < 648, (0, CY))
        d = np.minimum(d, 200)
        q = PT.beira(F, q, d, a, 14., "#A79C86", 1.4, .75)
        # onde limpa a mão da cal, na coxa direita
        mao = np.exp(-(((x + 120) / 60) ** 2 + ((z - 905 + .3 * x) / 95) ** 2)) * (y < CY)
        G = np.float32([[.80, .36, -.48], [-.60, .48, -.64], [0, .80, .60]])      # fora dos eixos: alinhado, o ruído fazia quadrados
        X = F.P.astype(np.float32)
        w = np.c_[PT.ruido(X @ G, 40, 675, 2), PT.ruido(X @ G, 40, 676, 2), PT.ruido(X @ G, 40, 677, 2)] * 16
        ri = PT.ruido(((X + w) * [1, 1, .42]) @ G, 21, 673, 3, texel=F.passo)
        q = cal(F, q, .44 * mao * liso(-.5, .9, ri), CAL_CLARA)
        q = PT.poeira(F, q, Z_BARRA - 6, 110, CAL, .62)
        res = liso(.50, .95, PT.ruido((X + w) @ G, 30, 674, 3, texel=F.passo)) * liso(800, 690, z)      # respingo de argamassa
        q = cal(F, q, .46 * res, CAL, .4)
        q["h"] = q["h"] + .5 * res
    return q


def calca(F, nm):
    F.cores = _cores("feltro", "calca")
    b, v, c = F.cores
    q = PT.la_aberta(F, b, v, c, 2.8, .95)
    x, y, z = F.P.T
    J = I["junta"]
    r = PT.ruido(F.P, 34, 681, 3, texel=F.passo)
    me = PT.ruido(np.c_[F.u, F.v], 3.4 if not F.leve else 12, 682, 2, (1, 8), F.passo)
    q["cor"] = q["cor"] * (1 + .13 * np.clip(me, -1.2, 1.2))[:, None]
    kx, ky, kz = J["LeftLeg"]
    jo = np.exp(-((z - kz + 8) / 58) ** 2 - ((np.abs(x) - kx) / 44) ** 2) * liso(ky + 10, ky - 30, y) * np.where(x < 0, 1., .45)
    q = PT.gasto(q, .62 * jo * (.85 + .3 * r), c * 1.12, .86)
    q = cal(F, q, .40 * jo * liso(-.1, .7, r), CAL)
    return PT.poeira(F, q, Z_CANO - 16, 110, CAL, .34)


def gola(F, nm):
    F.cores = _cores("pedra", "gola")
    b, v, c = F.cores
    q = PT.linho(F, b * [1.0, .97, .92], v * .85, c, None, .92, 1.1, .6)
    PT.pinta(q, "#7F6E54", .40 * (.6 + .6 * PT.ruido(F.P, 20, 691, 3, texel=F.passo)))      # suor na dobra
    return q


# ==========================================================================
# Couro engraxado e a cal da obra
# ==========================================================================
def couro(F, nm):
    p = I["p"]["couro"]
    q = PT.couro(F, p, .60, tira=nm == "cinto" or nm[:4] == "tira")
    if nm == "cinto":
        PT.pinta(q, p["quina"], .35 * liso(ZC - 40, ZC - 120, F.z))
        return q
    if nm[:4] == "tira":
        return cal(F, q, .55 * liso(190, 120, F.z), CAL)
    if "boca" in nm:
        return q
    x, y, z = F.P.T
    le = F.leve
    to = I["junta"]["LeftFoot"]
    ax = np.abs(x)
    a = np.arctan2(ax - to[0], -(y - to[1]))
    P = F.P * [1, 1, 1] + 0
    w = np.c_[PT.ruido(P, 40, 701, 2), PT.ruido(P, 40, 702, 2), PT.ruido(P, 40, 703, 2)] * 14
    n1, n2, n3 = PT.ruido(P + w, 74, 704, 3, texel=F.passo), PT.ruido(P + w, 24, 705, 3, texel=F.passo), PT.ruido(P, 6, 706, 2, texel=F.passo)
    # três rugas moles do tornozelo e a queda do cano: as do modelo, na cor e no relevo
    h = np.sin((z - 100) * 2 * np.pi / 46 + .8 * np.cos(a)) * liso(240, 160, z) * liso(80, 110, z)
    PT.pinta(q, p["vinco"], .60 * np.clip(-h, 0, 1))
    PT.pinta(q, p["quina"], .40 * np.clip(h, 0, 1) * (.7 + .5 * n2))
    q["h"] = q["h"] + 1.0 * h
    y0 = y.min()
    bico = liso(y0 + 85, y0 + 12, y) * liso(95, 40, z)
    PT.pinta(q, p["quina"], .45 * liso(Z_CANO - 22, Z_CANO - 4, z + 5 * n2) + .30 * liso(.3, .9, n1) * liso(200, 260, z))
    q["rug"] = q["rug"] - .08 * liso(200, 260, z) * liso(-.3, .5, n1)
    # costura da sola
    s = PT.g_(z, 9, 1.8 if not le else 4) * (np.abs(F.N[:, 2]) < .8)
    q["cor"], q["h"] = q["cor"] * (1 - .55 * s)[:, None], q["h"] - 1.1 * s
    # cal: véu até à linha onde a lama chega, crosta grossa na sola e no bico, que falha para cima em ilhas largas; a ruga e o peito do pé
    # largam-na ao dobrar
    linha = 160 + 15 * np.sin(2 * a + 1) + 8 * np.sin(5 * a) + 9 * n2
    dentro = liso(-5, 7, linha - z)
    veu = dentro * np.clip(.34 + .20 * n1 + .10 * n2, 0, .7)
    ve = 1.15 * liso(78, 8, z) + .85 * bico + .35 * np.clip(-h, 0, 1) - .55 * liso(35, 120, z) - .55 * np.clip(h, 0, 1)
    cr = liso(-.05, .42, ve - .47 + .55 * n1 + .30 * n2 + (0 if le else .10 * n3)) * dentro
    q["cor"] = PT.mix(q["cor"], lin(CAL) * (1 + .05 * n2)[:, None], np.clip(veu, 0, 1))
    q["cor"] = PT.mix(q["cor"], lin("#AAA08D") * (1 + .13 * n2 + .08 * n1 + (0 if le else .06 * n3))[:, None], .84 * cr)
    ro = liso(.35, .85, PT.ruido(P + w, 30, 709, 3, texel=F.passo)) * liso(8, 22, z)      # onde o pé roça na pedra a crosta caiu e o couro volta
    q["cor"] = PT.mix(q["cor"], lin(p["base"]) * (1.05 + .2 * n2)[:, None], .55 * ro * cr)
    cr = cr * (1 - .6 * ro)
    ri = np.exp(-((linha - z - 3) / (3.2 if not le else 6)) ** 2) * liso(-.75, .2, n2 + .5 * n1)      # tideira: a beira seca é mais clara
    q["cor"] = PT.mix(q["cor"], lin(CAL_CLARA), .62 * ri)
    q["rug"] = q["rug"] + (.96 - q["rug"]) * np.clip(1.5 * np.maximum(np.maximum(veu, cr), ri), 0, 1)
    if not le:
        d1, d2, _ = T.voronoi3((P + 2.2 * np.c_[n3, n3, n2]).astype(np.float64), 12., 707)      # crosta gretada, só onde é grossa
        ra = liso(.075, .015, d2 - d1) * liso(.55, .95, cr) * liso(-.2, .4, n1)
        q["cor"] = PT.mix(q["cor"], lin("#6E6252"), .50 * ra)
        q["h"] = q["h"] + .55 * cr - .45 * ra
        d1, _, val = T.voronoi3(P.astype(np.float64), 26., 708)      # respingo no cano
        sp = liso(.13, .07, d1 / (.5 + val)) * (val > .62) * liso(330, 180, z) * (1 - dentro)
        q["cor"] = PT.mix(q["cor"], lin(CAL_CLARA), .75 * sp)
        q["rug"] = q["rug"] + (.96 - q["rug"]) * sp
    else:
        q["h"] = q["h"] + .5 * cr
    so = liso(5, 0, z) * (F.N[:, 2] < -.5)
    PT.pinta(q, "#8B8070", .7 * so)
    return q


# ==========================================================================
# Feltro
# ==========================================================================
def chapeu(F, nm):
    """Lã batida: sem trama e sem riscado. Só pelo miúdo sem direção, sol no alto, suor no pé da copa e aresta coçada."""
    b, v, c = _cores("feltro")
    b, v = b * 1.02, v * 1.0
    fer = lin(I["p"]["feltro"]["ferida"])
    a3 = np.radians(3.)
    R = np.array([[1, 0, 0], [0, np.cos(a3), -np.sin(a3)], [0, np.sin(a3), np.cos(a3)]])
    q_ = (F.P - CHAPEU) @ R
    r, zz = np.hypot(q_[:, 0], q_[:, 1]), q_[:, 2]
    an = np.arctan2(q_[:, 0], -q_[:, 1])
    G = np.float32([[.80, .36, -.48], [-.60, .48, -.64], [0, .80, .60]])
    X = F.P.astype(np.float32) @ G
    # mancha larga e mole: com oitavas miúdas ou dobradas a aba virava mármore
    n1, n2 = PT.ruido(X, 130, 714, 2), .7 * PT.ruido(X, 46, 715, 2) + .3 * PT.ruido(X @ G, 21, 713, 1)
    cor = np.broadcast_to(b, (len(F), 3)) * (1 + .10 * n1 + .05 * n2)[:, None]
    h = .25 * n2
    if not F.leve:                                            # pelo: pontos miúdos em três tamanhos, sem direção
        p1, p2 = PT.ruido(X, 4.2, 716, 1), PT.ruido(X @ G, 2.3, 717, 1)
        d1, _, val = T.voronoi3(X.astype(np.float64), 5.5, 718)
        cor = cor * (1 + .075 * p1 + .09 * p2)[:, None]
        cor = PT.mix(cor, c, .22 * liso(.34, .10, d1) * (val > .5))
        h = h + .12 * p1 + .14 * p2
    dentro = np.array(F.N[:, 2] * 0 + ((r < 112) & (zz < 66) & ((F.N[:, :2] * q_[:, :2]).sum(1) < 0)), np.float32)
    baixo = (F.N[:, 2] < -.5) * (1 - dentro)
    fora = (1 - dentro) * (1 - baixo)
    cima = liso(.35, .95, F.N[:, 2]) * fora
    # sol: alto da copa e meio da aba, em mancha; nunca igual
    cor = PT.mix(cor, c * [1., .98, .94], .34 * cima * liso(-1.3, 1.3, n1 + .4 * n2) * np.where(zz > 60, 1., .75))
    rc = 1 / np.sqrt((np.sin(an) / 88.5) ** 2 + (np.cos(an) / 115.) ** 2)
    pe = np.exp(-((r - rc - 3) / 7.) ** 2) * (zz > -6) * fora
    suor = liso(34, 12, zz + 5 * n1) * liso(-4, 2, zz) * (r < rc + 8) * fora
    cor = PT.mix(cor, v, .60 * pe + .42 * suor)
    sal = np.exp(-((zz + 5 * n1 + 3 * n2 - 30) / (4.5 if not F.leve else 7)) ** 2) * (r < rc + 8) * fora * liso(-.5, .5, n1)      # tideira do suor
    cor = PT.mix(cor, lin("#766A5C"), .30 * sal)
    cor = PT.mix(cor, lin(CAL), .10 * cima * liso(-1.0, 1.2, n2 + .4 * n1) * (zz < 60))      # pó de pedra na aba
    e = np.clip(liso(R_ABA - 9, R_ABA - 1, r + 2 * n2 * (not F.leve)) + .40 * liso(74, 97, zz) * liso(36, 80, r) * liso(-1.2, .8, n2), 0, 1) * (1 - dentro)
    cor = PT.mix(cor, c * 1.12, .62 * e)
    # o corte: feltro novo, claro, na ferida (o desenho do modelador diz onde)
    na = liso(c[1] * 1.08, fer[1] * .85, F.cv[:, 1]) * (np.abs(np.degrees(an) - 12) < 14)
    cor = PT.mix(cor, fer, .92 * na)
    cor = cor * (1 - .22 * baixo - .45 * dentro)[:, None]
    ao = .4 * F.perto + .6 * F.longe
    cor = PT.mix(cor, v * .6, np.clip(1 - ao, 0, 1) * .5)
    return PT.saida(cor, np.clip(.95 + .02 * n2 - .05 * e - .10 * suor, .8, .98), h)


# ==========================================================================
# Pele e pelo
# ==========================================================================
ROSTO = dict(fecha=.50, sobr=1754., boca=(25., 1670.), nariz=1700., y_nariz=-172., frente=-80., x_orelha=72., labio=(3.2, 4.4), palpebra=7.0, cilio=3.6, cilio_b=4.4,
             cor_labio="#93594A", corado="#A5604A", testa="#C79F82", frio="#987261", sol=.45)


def cabeca(F):
    import pecas as PE
    p = I["p"]["pele"]
    c = I["olho"]["olho_E"][0]
    quei = "#95603F"
    M = dict(ROSTO, olho=(c[0] + .4, c[2] + 1.), base=lin(p["base"]), queimado=lin(quei))
    F.longe = .45 + .55 * F.longe                             # a sombra da aba é da luz da cena, não da pintura
    q = PT.rosto(F, M, homem=True)
    x, y, z = F.P.T
    ax, g = np.abs(x), PT.g_
    n = PT.ruido(F.P, 24, 721, 3, texel=F.passo)
    fr = liso(-80, -108, y)
    sol = liso(1758, 1728, z + 3 * n) * liso(1560, 1600, z)
    PT.pinta(q, "#A66C4B", .36 * sol)
    PT.pinta(q, p["sob_o_chapeu"], .50 * liso(1762, 1776, z + 2 * n) * fr)
    PT.pinta(q, quei, .34 * liso(-20, 20, y) * liso(1680, 1610, z))
    # barba: a pele por baixo escurece e o pelo desfaz-se para fora do recorte da malha
    fb = PE.campo_barba(F.P.astype(float) / 1000) * 1000
    ba = np.clip(liso(-9, 1, fb + 2.0 * n) * liso(-.045, -.062, y / 1000), 0, 1)
    PT.barba_rala(F, q, .95 * ba, "#4F463C", "#7A6353", 1.5, .55)
    PT.pinta(q, "#5C5147", (.55 * liso(-2, 3, fb)) if not F.leve else .80 * liso(-11, -1, fb) * liso(-45, -62, y) * liso(1672, 1667, z))
    w = 1. if not F.leve else 2.1
    L = .55 * sum(g(z - .02 * ax, zz + 1.2 * np.sin(x * .08 + zz), .8 * w) for zz in (1766, 1774)) * liso(42, 22, ax) * fr
    L = L + .60 * sum(g(z, c[2] + dz + (ax - 46) * dz * .11, .7 * w) for dz in (-4, 0, 4)) * liso(47, 51, ax) * liso(65, 56, ax)      # pé de galinha de quem semicerra
    L = L + .9 * g(ax - 20 - .42 * (1700 - z), 0, 1.8 * w) * liso(1662, 1674, z) * liso(1705, 1692, z) * fr
    L = np.clip(L, 0, 1.2)
    q["cor"] = q["cor"] * (1 - .17 * L)[:, None]
    q["h"] = q["h"] - .32 * L
    u = np.clip((ax - 11) / 40, 0, 1)
    zs = 1755.2 + 3.4 * np.sin(np.pi * (.05 + .72 * u)) - 3 * u
    fio = PT.ruido(np.c_[ax - .9 * (z - zs), z + .5 * ax], 1.6 * (2 if F.leve else 1), 722, 1, (1, 4))
    PT.pinta(q, lin(I["p"]["cabelo"]["base"]) * [.8, .7, .6], .60 * np.exp(-((z - zs) / 5.4) ** 2) * liso(8, 14, ax) * liso(58, 50, ax) * fr * np.clip(.62 + .6 * fio, 0, 1))
    PT.boca_entreaberta(F, q, M)
    if F.leve:                                                # o buço não tem malha na leve: pintado por último, escuro, porque ali a luz bate de cima
        PT.pinta(q, "#3B322B", .90 * liso(1673, 1677, z) * liso(1695, 1690, z + .20 * ax) * liso(37, 30, ax) * liso(-125, -133, y))
    f = PT.ruido(np.c_[np.where(ax > 55, y + .4 * z, x), z], 2., 12, 2, (1, 5))
    k = liso(-3.5, 3.5, PE.campo_cabelo(F.P.astype(float) / 1000) * 1000 + 3.2 * f)
    PT.pinta(q, lin(I["p"]["cabelo"]["raiz"]) * 1.4, .88 * k)
    po = liso(.35, .95, PT.ruido(F.P, 9, 723, 3, texel=F.passo) + .3 * n) * liso(.1, .7, -F.N[:, 1] + F.N[:, 2])      # pó de pedra na maçã do rosto
    return cal(F, q, .13 * po * (z < 1735), CAL)


def mao(F, nm):
    p = I["p"]["pele"]
    q = PT.mao(F, I["junta"], I["ponta"], lin(p["base"]), lin("#95603F"), .42, unha="#C09A84", sujo="#4A3828", pelo=("#4E4238", .24))
    x = np.abs(F.x)
    pu = I["junta"]["LeftHand"][0]
    r, r2 = PT.ruido(F.P, 12, 731, 3, texel=F.passo), PT.ruido(F.P, 34, 732, 2)
    # cal seca de quem mexe em pedra: na ponta dos dedos e nos nós
    k = liso(pu + 20, pu + 130, x) * (.55 + .5 * r) + .25 * liso(pu - 30, pu + 30, x) * liso(.1, .8, r2)
    return cal(F, q, .32 * np.clip(k, 0, 1), CAL_CLARA)


def pelo(F, nm):
    p = I["p"]["cabelo"]
    if nm == "sobrancelha":
        q = PT.sobrancelha(F, p)
        q["cor"] = q["cor"] * ([.74, .64, .55] if F.leve else [.84, .74, .64])
        return q
    if nm == "cabelo_mechas":
        return PT.cabelo(F, p, .8)
    if nm == "barba":
        # pelo curto e crespo a cair do maxilar; mais cinza no queixo. Nada da UV: o risco segue a posição
        x, y, z = F.P.T
        s = np.arctan2(x, -(y + 60)) * 90
        k = 1. if not F.leve else 3.0
        r = PT.ruido(F.P, 14, 741, 2)
        X = np.c_[s + 1.6 * r + .18 * (z - 1640) * np.sign(x), z + .10 * np.abs(s)]
        f1, f2 = PT.ruido(X, 1.7 * k, 742, 1, (1, 7)), PT.ruido(X, 3.6 * k, 743, 2, (1, 5), F.passo)
        f = .55 * f1 + .65 * f2
        b, pt, rz = lin("#5A4F45"), lin("#90867A"), lin("#2E261F")
        cor = PT.mix(np.broadcast_to(rz, (len(F), 3)), b, liso(-.95, .05, f))
        qx = np.exp(-(x / 24) ** 2) * liso(1660, 1635, z)
        cor = PT.mix(cor, pt, liso(.15, .95, f) * (.30 + .34 * qx))
        ao = .45 * F.perto + .55 * F.longe
        cor = PT.mix(cor, rz * .5, np.clip(1 - ao, 0, 1) ** 1.2 * .5)
        return PT.saida(cor, .80 - .06 * liso(.1, .9, f), .45 * f1 + .5 * f2)
    q = PT.penteado(F, p, (0, -45, 1560), (0, -45, 1745), cinza=.42 if not F.leve else 0.)
    if F.leve:                                                # a 512 o fio cinza virava barra: fica o tom, com metade do risco
        q["cor"] = PT.mix(q["cor"], lin("#544A41") * np.clip(.45 + .55 * F.longe, 0, 1)[:, None], .62)
    m = np.exp(-((F.z - (1783 + .05 * (F.y + 55))) / 8.) ** 2)      # anel que o chapéu apertou
    q["cor"] = q["cor"] * (1 - .30 * m)[:, None]
    return q


# ==========================================================================
def peca(nm, F):
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        c, r = I["olho"][nm]
        q = PT.olho(F, np.array(c) - [0, 0, .8], r, "#6E5C48" if F.leve else "#5E4C3A", (-.27, .12))
        q["cor"] = q["cor"] * (.62 if F.leve else .85)        # à sombra da aba
        return q
    if nm[:3] == "mao":
        return mao(F, nm)
    if nm in ("cabelo", "cabelo_mechas", "barba", "sobrancelha"):
        return pelo(F, nm)
    if nm in ("capa", "capa_beira"):
        return capa(F, nm)
    if nm == "capa_avesso":
        return avesso_cru(F)
    if nm == "almofada":
        return almofada(F, nm)
    if nm[:6] == "tunica" or nm[:5] == "manga":
        return tunica(F, nm)
    if nm[:5] == "calca":
        return calca(F, nm)
    if nm == "gola":
        return gola(F, nm)
    if nm == "chapeu":
        return chapeu(F, nm)
    if nm == "cinto" or nm[:4] in ("bota", "tira"):
        return couro(F, nm)
    if nm == "forro":
        return forro(F, np.array(F.nomes)[F.sup])
    raise ValueError(f"peça sem material: {nm}")


def forro(F, s):
    """Verso das faces: o mesmo pano, na sombra."""
    q = PT.saida(F.cv * 1.0, .95)
    for x in np.unique(s):
        k = s == x
        G = F.so(k)
        G.leve = True
        f = np.full(len(G), -.40, np.float32)
        b = x.split("__")[0]
        r = None
        if b == "pedra":
            r = pedra(G, f, True)
        elif b == "couro_cru":
            r = avesso_cru(G)
        elif x == "feltro__calca":
            G.cores = _cores("feltro", "calca")
            r = PT.la_aberta(G, *G.cores, 2.8, .95, f)
        elif b == "feltro":
            r = PT.saida(np.broadcast_to(lin(I["p"]["feltro"]["base"]) * .6, (len(G), 3)).copy(), .96)
        elif b == "couro":
            r = PT.couro(G, I["p"]["couro"])
        elif b == "tijolo":
            r = PT.saida(np.broadcast_to(lin("#8E3E25"), (len(G), 3)).copy(), .92)
        if r:
            for a in q:
                q[a][k] = r[a]
    return q


# ==========================================================================
# O que veio do setor de Props
# ==========================================================================
PASSO = 102.                                                  # volta inteira de uma perna: 3 diâmetros, como em corda de verdade


def corda(F, c):
    """Três pernas torcidas. A crista repete a cada 34 mm: com os 15 do avulso, a leve só apanhava pontos soltos."""
    import props as PR
    b, v, cr = _cores("corda")
    b, v, cr = b * 1.06, v * .72, cr * [1.12, 1.08, 1.02]
    le = F.leve
    ang, s, zona = c["rel"][:, 0], c["rel"][:, 1].copy(), c["zona"]
    no = zona == PR.ZONAS["corda_no"]
    # passo acertado para cada volta fechar sem degrau
    fa = c["face"]
    fs = np.zeros(fa.max() + 1)
    np.maximum.at(fs, fa, s)
    idx = np.where(np.bincount(fa) > 0)[0]
    queda = idx[1:][np.diff(fs[idx]) < -500]
    volta = np.searchsorted(queda, fa, side="right")
    ps = np.full(len(s), PASSO)
    for i in range(len(queda) + 1):
        k = (volta == i) & ~no
        if k.sum() > 50:
            Lc = s[k].max()
            ps[k] = 3 * Lc / round(3 * Lc / PASSO)
    fr = 3 * (ang / (2 * np.pi) - s / ps)
    n = np.floor(fr + .5)
    x = 2 * (fr - n)
    n = n % 3
    al = np.sqrt(np.clip(1 - .97 * x * x, 0, 1))              # secção redonda de cada perna
    su = liso(.62, .98, np.abs(x)) if not le else liso(.40, .95, np.abs(x))
    m1, m2 = PT.ruido(F.P, 80, 751, 3), PT.ruido(F.P, 22, 752, 3, texel=F.passo)
    cor = PT.mix(np.broadcast_to(b, (len(F), 3)), cr, np.clip((.72 if not le else .92) * al ** 2 - .12 + .22 * m1, 0, 1))
    h = 5.0 * (al - 1) if not le else 6.5 * (al - 1)
    if not le:                                                # fios de cada perna: quase ao comprido da corda, ao contrário da torção
        q = np.c_[x * 17 + n * 61 + s * .22, s - x * 6]
        f1, f2 = PT.ruido(q, 2.3, 753, 1, (1, 16)), PT.ruido(q, 5.5, 754, 2, (1, 9), F.passo)
        fio = .5 + .5 * np.sin(2 * np.pi * (x * 17 + s * .22) / 4.4 + 1.2 * f2)
        cor = cor * (1 + .34 * (fio - .5) + .16 * f1 + .12 * f2)[:, None]
        h = h + .45 * fio + .22 * f1
        pl = liso(.70, 1.15, PT.ruido(np.c_[ang * 17, s], 2.0, 755, 1, (4, 1)))      # cânhamo solto, atravessado
        cor = PT.mix(cor, cr * 1.6, .52 * pl)
        h = h + .3 * pl
    cor = cor * (1 + .10 * m1 + .08 * m2)[:, None]
    cor = PT.mix(cor, v * .62, .90 * su)
    po = liso(.0, .75, m2 + .4 * m1) * liso(.35, .62, np.abs(x)) * liso(.95, .72, np.abs(x))      # pó de cal junto ao sulco
    cor = PT.mix(cor, lin("#A19A8A"), (.34 if not le else .14) * po)
    topo = zona == PR.ZONAS["corda_topo"]
    if topo.any():
        cor[topo] = (cr * 1.25 * (1 + .3 * PT.ruido(F.P, 3, 756, 2))[:, None])[topo]
        h = np.where(topo, 0, h)
    ao = .45 * F.perto + .55 * F.longe
    cor = PT.mix(cor, v * .45, np.clip(1 - ao, 0, 1) ** 1.1 * .62)
    dentro = liso(-.2, -.8, np.cos(ang)) * ~no
    return PT.saida(cor, np.clip(.88 + .05 * su - .22 * dentro * (1 - su) + .03 * m2, .6, .97), h)


def prop(nm, F, c):
    import props as PR
    if nm == "corda":
        return corda(F, c)
    if nm == "pano_de_sinal" and F.leve:                      # o pesponto cru tem 1 mm: a 512 virava uma fila de pontos claros. Sai da leve
        d = PR._cores()
        d["pedra"]["gola_crista"] = d["tijolo"]["base"]
        velho, PR._cores = PR._cores, lambda: d
        try:
            cor, rug, met, h = PR.pintor_pano_de_sinal(c)
        finally:
            PR._cores = velho
    else:
        cor, rug, met, h = getattr(PR, "pintor_" + nm)(c)
    q = PT.saida(cor, rug, h, met)
    L = c["loc"]
    ao = .4 * F.perto + .6 * F.longe
    if nm == "pano_de_sinal":
        Z = PR.ZONAS
        v = lin(I["p"]["tijolo"]["vale"])
        if F.leve:                                            # o fio do atado, que é largo, continua cru
            w = (c["zona"] == Z["gola"]) * liso(9, 6, np.abs(L[:, 2] - PR.Z_NO))
            PT.pinta(q, "#A89E8A", .85 * w)
        q["cor"] = PT.mix(q["cor"], v * .8, np.clip(1 - ao, 0, 1) * .5)
        q["rug"] = np.clip(q["rug"], .86, .95)
        return q
    q["cor"] = PT.mix(q["cor"], q["cor"] * .45, np.clip(1 - ao, 0, 1) * .5)
    return q
