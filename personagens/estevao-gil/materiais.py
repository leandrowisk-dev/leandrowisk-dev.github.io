"""Estêvão Gil: que superfície vai em cada peça e onde o ofício gastou. Os pintores estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose."""
import numpy as np

from comum import pintura as PT
from comum.malha import lin, liso

# fotos de materiais.png: (título, azimute, altura, alvo, largura em m, luz)
CENTRO_X = -.23
CLOSES = [("rosto e barba", 10, 2, (0, -.12, 1.58), .34, ""), ("colete de velo", 24, 10, (0, -.10, 1.18), .74, ""), ("colete, costas", 180, 10, (0, 0, 1.18), .74, ""), ("machado, estúdio de painéis", -5, 32, (-.62, -.42, 1.26), .42, "paineis"),
          ("cinto, cunha e mão", 5, 14, (.02, -.28, .96), .46, ""), ("túnica, barra e remendo", 16, 5, (.05, -.1, .66), .62, ""), ("rolo da manga e antebraço", 50, 14, (.24, -.12, 1.18), .42, ""), ("bota e poeira", 40, 12, (.25, -.06, .12), .42, "")]
CLOSES_LEVE = [("rosto e gola", 10, 4, (0, -.12, 1.54), .46, ""), ("colete, costas", 180, 10, (0, 0, 1.18), .74, ""), ("cinto e túnica", 16, 8, (0, -.1, .84), .70, ""), ("machado, estúdio de painéis", -5, 32, (-.62, -.42, 1.26), .42, "paineis")]

I = {}
ZC, ZB, CY, Z_TUN = 1015., 880., -45., 640.
# marcos do rosto na cabeça do design; pecas.ref leva o ponto do modelo para ela
ROSTO = dict(olho=(31.5, 1632.5), sobr=1647., boca=(24., 1555.), nariz=1594., y_nariz=-172., frente=-95., x_orelha=72., labio=(3.6, 5.6), palpebra=8.6, cilio=4.2, cilio_b=4.8, cor_labio="#8A5344", corado="#A05A42", testa="#C09070", frio="#93705C", sol=.42)


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"])


def _cores(k, manga=False):
    d = I["p"][k]
    b = lin(d["base"]) * .90
    if manga:
        b = b * .75 + lin("#A8624A") * .25
    return b, lin(d["vale"]), lin(d["crista"]) if "crista" in d else np.clip(b * 1.18, 0, 1)


def ruivo(F, avesso=False, ponto=None, f=None, manga=False):
    p = I["p"]["ruivo"]
    a = lin(p["avesso"])
    F.cores = (a, a * .45, a * 1.35) if avesso else _cores("ruivo", manga)
    if ponto:
        f = np.zeros(len(F), np.float32)
    return PT.la_ruiva(F, p, avesso, f, ponto)


def castanho(F, f=None):
    F.cores = _cores("castanho")
    p = I["p"]["castanho"]
    b = lin(p["base"])
    return PT.la_aberta(F, b, lin(p["vale"]) * .80, b * 1.30, fio=2.4, rug=.96, f=f)


def linho(F, f=None):
    p = I["p"]["linho"]
    li, do = lin(p["base"]), lin(p["dobra"])
    F.cores = (li, do * .75, np.clip(li * 1.08, 0, 1))
    return PT.linho(F, li, do * .82, lin("#CFC4A8"), f)


def _gasto_ombro(F):
    """Ombro direito, onde ele carrega a lenha."""
    return liso(-95, -175, F.x) * liso(1375, 1435, F.z + 12 * PT.ruido(F.P, 50, 3, 2))


def peca(nm, F):
    p = I["p"]
    s = np.array(F.nomes)[F.sup]
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        c, r = I["olho"][nm]
        return PT.olho(F, c, r)
    if nm[:3] == "mao":
        return PT.mao(F, I["junta"], I["ponta"], lin(p["pele"]["base"]), lin(p["pele"]["queimado"]), .42)
    if nm in ("cabelo", "barba"):
        q = PT.cabelo(F, p["cabelo"], 1.0 if nm == "cabelo" else .85)
        if nm == "barba":                                     # queixo queimado de sol: ponta mais ruiva
            q["cor"] = PT.mix(q["cor"], q["cor"] * [1.22, 1.0, .85], .55 * liso(1545, 1500, F.z))
        return q
    if nm == "sobrancelha":
        return PT.sobrancelha(F, p["cabelo"])
    if nm == "camisa_gola":
        q = linho(F)
        suor = liso(1500, 1530, F.z) * (.6 + .4 * PT.ruido(F.P, 25, 8, 2))
        q["cor"] = PT.mix(q["cor"], lin("#A08C68"), .30 * suor)
        return q
    if nm[:6] in ("tunica", "manga_") or nm[:5] == "rolo_":
        li = s == "linho"
        if nm[:5] == "manga":                                 # em T-pose o colete faz sombra no ombro; de braço baixo ela sobraria
            F.longe, F.perto = .55 + .45 * F.longe, .45 + .55 * F.perto
        q = ruivo(F, "avesso" in nm or nm == "tunica_tampa", manga=nm[:5] in ("manga", "rolo_"))
        if li.any():
            G = F.so(li)
            r = linho(G, np.zeros(len(G), np.float32))
            for a in q:
                q[a][li] = r[a]
        if nm == "tunica_saia":
            d, a = PT.bainha(F, lambda m: m[:, 2] < 700, (0, CY))
            q = PT.beira(F, q, d, a, 14., puido=.40)
            # o pé do cabo e a coxa roçam na frente
            ro = liso(-60, -130, F.y) * PT.g_(F.z, 790, 70) * (.6 + .4 * PT.ruido(F.P, 30, 6, 3, texel=F.passo))
            q = PT.gasto(q, .26 * ro, q["cor"] * PT.DESBOTA)
            q = PT.poeira(F, q, Z_TUN, 64, forca=.42)
        elif nm[:5] == "manga":
            q = PT.gasto(q, .30 * liso(1395, 1440, F.z) * ~li, q["cor"] * PT.DESBOTA)
        elif nm[:5] == "rolo_":
            q = PT.gasto(q, .32 * liso(.10, .5, F.curva * 3) * ~li, q["cor"] * PT.DESBOTA)
        elif nm == "tunica_tronco":
            q = PT.gasto(q, .20 * liso(1380, 1450, F.z), q["cor"] * PT.DESBOTA)
        return q
    if nm[:6] == "calca_":
        q = castanho(F, (.55 if F.leve else .75) * PT.dobra(F, *_cores("castanho")))      # inteiro, o vinco atrás da coxa virava listra
        kz = I["junta"]["LeftLeg"][2]
        jo = PT.g_(F.z, kz - 55, 62) * liso(-10, -55, F.y - I["junta"]["LeftLeg"][1]) * (.75 + .25 * PT.ruido(F.P, 22, 6, 3, texel=F.passo))
        q = PT.gasto(q, .62 * jo, lin(p["castanho"]["joelho"]) * (1 + .10 * PT.ruido(F.P, 12, 9, 2, texel=F.passo))[:, None], .80)
        en = PT.g_(F.z, 720, 90) * liso(90, 60, np.abs(F.x))     # entreperna: pano ralo
        q["cor"] = q["cor"] * (1 + .10 * en)[:, None]
        return PT.poeira(F, q, 100, 170, forca=.50)
    if nm == "remendo":
        q = ruivo(F, ponto="x")
        b = np.minimum(np.minimum(PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir")), np.minimum(PT.bainha_uv(F, "baixo"), PT.bainha_uv(F, "alto")))
        q["cor"] = q["cor"] * (1 - .45 * liso(7, 1, b))[:, None]
        q["h"] = q["h"] + 1.0 * liso(3, 9, b)
        q = PT.gasto(q, .35 * liso(12, 30, b), q["cor"] * PT.DESBOTA, .84)
        if F.leve:
            q["cor"] = PT.mix(q["cor"], lin("#CFC4A8"), .85 * PT.cruz(F))
        return q
    if nm == "remendo_ponto":
        q = linho(F, np.zeros(len(F), np.float32))
        q["cor"] = q["cor"] * 1.05
        return q
    if nm[:4] == "bota" or nm[:4] == "tira":
        q = PT.couro(F, p["couro"], tira=nm[:4] == "tira")
        if nm[:4] == "bota":
            bico = liso(-170, -235, F.y) * liso(14, 30, F.z)
            q = PT.gasto(q, bico * (.50 + .40 * PT.ruido(F.P, 9, 7, 3, texel=F.passo)), lin(p["couro"]["quina"]) * 1.12, .68)
            q = PT.terra_no_calcado(F, q, 15.)
        return q
    if nm == "velo":
        q = PT.velo(F, p["velo"], _gasto_ombro(F))
        g = _gasto_ombro(F)
        q["cor"] = PT.mix(q["cor"], q["cor"] * lin(p["velo"]["gasto_no_ombro"]) / lin(p["velo"]["meio"]), .75 * g)
        # fuligem e mão: beirada da frente e linha do cinto encardidas
        en = liso(26, 6, np.abs(F.z - ZC)) * .35 + .22 * liso(60, 0, F.z - ZB)
        q["cor"] = PT.mix(q["cor"], lin(p["velo"]["raiz"]) * .8, np.clip(en * (.7 + .3 * PT.ruido(F.P, 22, 5, 2)), 0, 1))
        return q
    if nm == "mechas":
        q = PT.velo_mecha(F, p["velo"])
        g = _gasto_ombro(F)
        q["cor"] = PT.mix(q["cor"], q["cor"] * lin(p["velo"]["gasto_no_ombro"]) / lin(p["velo"]["meio"]), .75 * g)
        return q
    if nm in ("beirada", "couro_dentro"):
        q = PT.camurca(F, p["couro"])
        if nm == "beirada":
            mao = PT.g_(F.z, 1200, 110) * (F.y < 0)
            q["cor"] = PT.mix(q["cor"], lin("#7A5C3A"), .42 * mao * (.6 + .4 * PT.ruido(F.P, 16, 5, 3, texel=F.passo)))
            q["rug"] = q["rug"] - .14 * mao
        return q
    if nm == "cinto":
        return cinto(F)
    if nm == "forro":
        return forro(F, s)
    raise KeyError(nm)


def cinto(F):
    """Correia larga: dobrada na fivela, furos na ponta que sobra, beirada lustrada."""
    q = PT.couro(F, I["p"]["couro"], .56, 1., tira=True)
    th = np.arctan2(F.x, -(F.y - CY))
    r = np.hypot(F.x, F.y - CY)
    rf = np.median(r[np.abs(th) < .2]) if (np.abs(th) < .2).any() else 150.
    s = th * rf
    fo = F.N[:, 1] * -np.cos(th) + F.N[:, 0] * np.sin(th) > .5
    for x0 in (32., 56., 80., 104.):                          # furos; o do uso fica rasgado
        a = 1.5 if x0 == 32. else 1.
        e = np.hypot((s - x0) / a, F.z - ZC + 55 * liso(.30, .62, th) ** 1.3)
        k = liso(3.6, 2.4, e) * fo * (th > .05) * (1. if not F.leve else .8)
        q["cor"] = PT.mix(q["cor"], lin("#1E130C"), .9 * k)
        q["h"] = q["h"] - 1.2 * k
    v = PT.g_(np.abs(s), 27, 3.2) * fo                        # vinco onde a argola morde
    q["cor"] = PT.mix(q["cor"], lin(I["p"]["couro"]["vinco"]), .6 * v)
    q["h"] = q["h"] - .8 * v
    if not F.leve:                                            # risco de guia, a 4 mm de cada beirada
        li = PT.g_(np.abs(F.z - ZC + 55 * liso(.30, .62, th) ** 1.3 * (th > .30)), 14.2, .7) * fo
        q["cor"] = q["cor"] * (1 - .28 * li)[:, None]
        q["h"] = q["h"] - .45 * li
    return q


def forro(F, s):
    """Verso das faces: o mesmo pano, na sombra."""
    q = PT.saida(F.cv * 1.1, .95)
    for x in np.unique(s):
        k = s == x
        G = F.so(k)
        G.leve = True
        f = np.full(len(G), -.40, np.float32)
        r = (ruivo(G, x.endswith("avesso"), f=f) if x[:5] == "ruivo" else castanho(G, f) if x[:8] == "castanho" else linho(G, f) if x == "linho" else PT.camurca(G, I["p"]["couro"]) if x == "couro__camurca"
             else PT.couro(G, I["p"]["couro"]) if x == "couro" else PT.cabelo(G, I["p"]["cabelo"]) if x == "cabelo" else PT.velo_mecha(G, I["p"]["velo"]) if x[:4] == "velo" else None)
        if r:
            for a in q:
                q[a][k] = r[a]
            if x[:4] == "velo":
                q["cor"][k] = q["cor"][k] * .85
    return q


def cabeca(F):
    import pecas as PE
    p = I["p"]["pele"]
    M = dict(ROSTO, base=lin(p["base"]), queimado=lin(p["queimado"]))
    G = F.so(np.ones(len(F), bool))
    G.P = (PE.ref(F.P.astype(float) / 1000) * 1000).astype(np.float32)
    q = PT.rosto(G, M, homem=True)
    x, y, z = G.P.T
    PT.pinta(q, p["queimado"], .45 * liso(0, 30, y) * liso(1565, 1500, z))           # nuca queimada
    # sob a barba e o cabelo a pele já é pelo: a beirada morre em fios, sem mancha
    V = F.P.astype(float) / 1000
    c = np.maximum(PE.campo_barba(V), PE.campo_cabelo(V)) * 1000
    f = PT.ruido(np.c_[np.where(np.abs(x) > 60, y, x), z], 1.8, 12, 2, (1, 6))
    k = liso(-9, 2, c + 4.5 * f)
    PT.pinta(q, lin("#4A2F20") * .72, .88 * k)
    q["cor"] = q["cor"] * (1 + .22 * k * f)[:, None]
    q["h"] = q["h"] + .25 * k * f
    # rugas de quem franze ao sol: duas linhas na testa e o canto do olho
    fr = liso(-110, -135, y) * liso(52, 30, np.abs(x))
    for zz, a in ((1662., .8), (1672., .6)):
        li = PT.g_(z, zz + 1.8 * np.sin(x * .07 + zz) + .0012 * x * x, 1.1 if not F.leve else 2.2) * fr * a
        q["cor"] = q["cor"] * (1 - .16 * li)[:, None]
        q["h"] = q["h"] - .35 * li
    for dz in (-3., 2.5):
        li = PT.g_(z, 1632 + dz + (np.abs(x) - 48) * dz * .10, .9) * liso(46, 50, np.abs(x)) * liso(62, 55, np.abs(x))
        q["cor"] = q["cor"] * (1 - .13 * li)[:, None]
    return q


def prop(nm, F, c):
    import props as PR
    cor, rug, met, h = getattr(PR, "pintor_" + nm)(c)
    q = PT.saida(cor, rug, h, met)
    m = c["mat"]
    if nm == "machado":
        PT.aco(F, q, m == "ferro__olho", m == "ferro__fio", 18.)
        # a mão corre de 80 a 650 do pé: escuro e liso, mais ainda nas duas pegas
        w, z = m == "madeira", c["loc"][:, 2] + PR.ORIGEM_S
        k = liso(60, 130, z) * liso(690, 600, z) * (.55 + .20 * PT.ruido(c["loc"], 70, 5, 3)) + .35 * PT.g_(z, 110, 65) + .40 * PT.g_(z, 610, 75)
        k = np.clip(k, 0, 1) * w
        q["cor"] = PT.mix(q["cor"], q["cor"] * lin("#7A5834") / lin("#A98457"), .80 * k)
        q["rug"] = np.where(w, np.clip(q["rug"] - .06 * k, .44, .9), q["rug"])
    return q
