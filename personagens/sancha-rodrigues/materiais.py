"""Sancha Rodrigues: que superfície vai em cada peça e onde o ofício gastou. Os pintores estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dela."""
import numpy as np

from comum import pintura as PT
from comum.malha import lin, liso

# fotos de materiais.png: (título, azimute, altura, alvo, largura em m, luz)
CENTRO_X = .04
LARGURA = 1.9
CLOSES = [("rosto", 14, 0, (0, -.14, 1.62), .32, ""), ("risca, raiz e trança", 190, 30, (0, .04, 1.62), .46, ""), ("túnica: ombro desbotado, lado da corda", 16, 8, (.02, -.14, 1.26), .60, ""), ("barra puída e remendo", 24, 8, (.04, -.16, .66), .62, ""),
          ("costas e trança", 196, 10, (0, .10, 1.24), .74, ""), ("aljava e lado roçado", -62, 16, (-.24, -.02, .92), .60, ""), ("arco: cerne, alburno, pega", 60, 10, (.32, -.20, .92), .50, ""), ("calça riscada de silva e sapato", 22, 8, (0, -.10, .26), .62, "")]
CLOSES_LEVE = [("rosto", 14, 0, (0, -.14, 1.62), .40, ""), ("túnica", 16, 10, (0, -.14, 1.12), .90, ""), ("costas e trança", 196, 12, (0, .08, 1.20), 1.0, ""), ("pernas", 22, 8, (0, -.10, .34), .84, "")]

I = {}
CY, ZC, Z_BARRA = -40., 1010., 500.
X_FIO = 498.
NUCA = (0., 58., 1566.)                      # para onde o cabelo é puxado: a raiz da trança
RISCA = 6.                                   # x da risca
ROSTO = dict(fecha=.45, sulco=.25, sobr=1656., boca=(22.5, 1578.), nariz=1609., y_nariz=-160., frente=-72., x_orelha=70., labio=(6.0, 7.8), palpebra=7.4, cilio=4.6, cilio_b=4.8,
             cor_labio="#A85E50", corado="#B4755B", testa="#CBA181", frio="#A07C66", sol=.12)
PELE, SOL = "#BB8E6D", "#A97055"             # o render empurra a pele para o rosa: sai do design 3 graus para o amarelo

# Tinta de casa (giesta sobre lã parda): verde de musgo mais baixo e mais pardo que o do design no meio, para o desbotado e a crista
# é que chegarem à cor dele. Antes era um verde-limão só.
VERDE = dict(base="#665B37", vale="#322D19", crista="#85784E", desbotado="#9C8E68", avesso="#665B3B", palha="#8B7848", forte="#4B4629")
CAMISA = dict(base="#BFB293", vale="#81755C", crista="#D2C6A9")
COBRE = dict(base="#8E6334", ponta="#B98B55", raiz="#5A3A1A")


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"])


def _cores(k, pre=""):
    d = I["p"][k]
    s = pre + "_" if pre else ""
    return lin(d[pre or "base"]), lin(d[s + "vale"]), lin(d[s + "crista"])


# ==========================================================================
def musgo(F, f, avesso=False):
    """Lã batida em casa, tafetá de 1,5, tingida em panela pequena: a tinta pegou em nuvem, e cada meada saiu de um verde."""
    b, v, c = (lin(VERDE[k]) for k in ("base", "vale", "crista"))
    if avesso:
        b = lin(VERDE["avesso"])
        v, c = b * .55, b * 1.30
    q = PT.pano(F, b, v, c, 1.6, "tafeta", .945, .10, .24, .05, "caban", 250, np.clip(f, -1.3, 1.3), dob=.92)
    a, r = PT.ruido(F.P, 95, 901, 3), PT.ruido(F.P, 30, 902, 3, texel=F.passo)
    n = .75 * a + .45 * r
    cz = q["cor"].mean(1, keepdims=True) / float(b.mean())
    q["cor"] = PT.mix(q["cor"], cz * lin(VERDE["palha"]) * .92, .50 * np.clip(n, 0, 1) * (.6 if avesso else 1))      # tinta que falhou: palha
    q["cor"] = PT.mix(q["cor"], cz * lin(VERDE["forte"]) * 1.12, .55 * np.clip(-n, 0, 1))                          # tinta que assentou
    X = np.c_[F.u, F.v]
    me = PT.ruido(X, 11 if not F.leve else 22, 903, 2, (9, 1), F.passo)      # barra de meada, atravessada
    q["cor"] = q["cor"] * (1 + .065 * me)[:, None]
    if not F.leve:
        p = PT.ruido(X, 1.6, 904, 1, (1, 7))
        q["cor"] = PT.mix(q["cor"], lin("#9A8D62"), .10 * liso(.6, 1.3, p))  # fibra crua que a tinta não pegou
        q["h"] = q["h"] + .10 * p + .20 * PT.ruido(F.P, 6, 905, 2, texel=F.passo)
    return q


def _claro(q, k=1.):
    cz = q["cor"].mean(1, keepdims=True)
    return np.clip(cz * lin(VERDE["desbotado"]) / lin(VERDE["base"]).mean() * k, 0, 1)


def tunica(F, nm):
    x, y, z = F.P.T
    ax = np.abs(x)
    J = I["junta"]
    if nm in ("tunica_corpo", "manga_E", "manga_D"):          # corpo e manga se atravessam no ombro: a sombra de um no outro viraria mancha
        w = liso(1330, 1375, z) * (liso(165, 190, ax) if nm == "tunica_corpo" else liso(295, 260, ax))
        F.perto, F.longe = F.perto + (np.maximum(F.perto, .97) - F.perto) * w, F.longe + (np.maximum(F.longe, .95) - F.longe) * w
        F.longe = .30 + .70 * F.longe
    av = "avesso" in nm or "boca" in nm or "fresta" in nm
    G = F.so(np.ones(len(F), bool))
    G.cv = F.cv0
    G.cores = _cores("musgo")
    if av:
        F.perto, F.longe = .5 * F.perto + .5, .5 * F.longe + .5
        f = np.clip(PT.ruido(np.c_[np.arctan2(x, -(y - CY)) * 200, z], 40, 911, 1, (1, 6)), -1, 1) * .7
        q = musgo(F, f, True)
        if "tunica" in nm:
            PT.pinta(q, "#6F6246", .30 * liso(Z_BARRA + 70, Z_BARRA, z))
        return q
    f = PT.dobra(G, *G.cores)
    q = musgo(F, f * 1.10)
    r, r2 = PT.ruido(F.P, 44, 912, 3, texel=F.passo), PT.ruido(F.P, 14, 913, 3, texel=F.passo)
    cima = liso(.05, .8, F.N[:, 2])
    s = np.arctan2(x, -(y - CY)) * 200
    es = PT.ruido(np.c_[s, z], 24, 914, 2, (1, 7), F.passo)   # escorrido de chuva
    # sol: ombro e alto das costas quase palha; desce em riscas pela crista das dobras
    if nm == "tunica_corpo":
        k = .82 * liso(1372, 1440, z + 18 * r) + .30 * liso(1160, 1370, z + 60 * es) * (.65 + .5 * np.clip(f, -1, 1))
        k = np.maximum(k, .46 * liso(1230, 1330, z) * (y > CY))
    elif nm[:6] == "manga_":
        k = .72 * cima * liso(520, 250, ax + 34 * r) + .12
    else:
        k = .22 * liso(-.1, .8, f) * (.7 + .5 * es)
    q["cor"] = PT.mix(q["cor"], _claro(q), np.clip(k * (.85 + .25 * r), 0, .88))
    # lado da corda: do seio esquerdo à axila a corda roça a cada tiro. Pelo comido, fio à vista, lustro baço
    if nm == "tunica_corpo":
        e = np.hypot((x - 92 - .42 * (z - 1290)) / 34, (z - 1275) / 105) + .20 * r
        co = liso(1.05, .35, e) * liso(CY - 25, CY - 70, y)
        q["cor"] = PT.mix(q["cor"], _claro(q, 1.04), .40 * co * (.8 + .3 * r2))
        q["rug"] = q["rug"] - .08 * co
        if not F.leve:
            fi = PT.ruido(np.c_[F.u, F.v], 2.0, 915, 1, (1, 12))
            q["cor"] = PT.mix(q["cor"], lin("#A2966E"), .22 * co * liso(.2, 1.1, fi))
            q["h"] = q["h"] - .25 * co
    if nm == "manga_E":                                       # antebraço do arco: abaixo do fio a corda bate por dentro
        co = liso(X_FIO - 60, X_FIO - 10, x) * liso(.2, -.5, F.N[:, 1])
        q["cor"] = PT.mix(q["cor"], _claro(q, 1.05), .50 * co * (.7 + .4 * r2))
        q["cor"] = q["cor"] * (1 - .30 * np.exp(-((x - X_FIO) / (9 if not F.leve else 13)) ** 2))[:, None]
    # lado da aljava: anca direita, onde o couro balança. Lustrado e escurecido no meio, ralo na volta
    if nm in ("tunica_corpo", "tunica_frente", "tunica_tras"):
        e = np.hypot((y + 10) / 78, (z - 900) / 170) + .16 * r
        al = (x < -90) * 1.
        me_ = liso(.95, .45, e) * al
        an = np.exp(-((e - .98) / .16) ** 2) * al
        PT.pinta(q, "#4B4428", .46 * me_ * (.7 + .4 * r2))
        q["rug"] = q["rug"] - .14 * me_
        q["cor"] = PT.mix(q["cor"], _claro(q, 1.05), .42 * an)
    if nm[:6] == "manga_":
        xe = J["LeftForeArm"][0]
        co = np.exp(-((ax - xe) / 42) ** 2) * liso(-.2, .5, F.N[:, 1])
        q["cor"] = PT.mix(q["cor"], _claro(q, 1.02), .46 * co * (.8 + .4 * r2))
        d = np.abs(ax - 548)
        w = 1.4 if not F.leve else 4
        q["cor"] = q["cor"] * (1 - .30 * PT.g_(d, 11, w))[:, None]
        PT.pinta(q, "#5B5030", .34 * liso(24, 3, d + 7 * r2))
        q["cor"] = PT.mix(q["cor"], _claro(q, 1.1), .50 * liso(4.5 if not F.leve else 6, .5, d + 1.6 * r2))
    if nm[:7] == "tunica_" and nm != "tunica_corpo":
        d, a = PT.bainha(F, lambda m: m[:, 2] < 540, (0, CY))
        d = np.minimum(d, 200)
        tras = "tras" in nm
        q = PT.beira(F, q, d, a, 12., "#B0A37C", 1.4, .35)
        # 200 da barra de trás varrem o chão quando ela se agacha à espera: abriram em fio
        n = PT.ruido(np.c_[a, z * .2], 8, 916, 2, texel=F.passo)
        on = liso(120, 85, np.abs(x - 20)) if tras else liso(.25, .9, PT.ruido(np.c_[a, a * 0], 110, 917, 2)) * .7
        pu = liso(13, .5, d + 6 * n) * on
        fi = PT.ruido(np.c_[a, d], 1.6 if not F.leve else 4, 918, 1, (1, 7))
        q["cor"] = PT.mix(q["cor"], lin("#A49A70"), .72 * pu * (.5 + .5 * np.clip(fi, -1, 1)))
        q["cor"] = q["cor"] * (1 - .46 * pu * liso(.2, .9, -fi))[:, None]
        q["h"] = q["h"] - .5 * pu + .3 * pu * fi
        mo = liso(170, 15, d + 46 * PT.ruido(np.c_[a, z], 32, 919, 3, (1, 2), F.passo))
        q["cor"] = q["cor"] * (1 - np.c_[.20, .25, .24] * mo[:, None])
        q = PT.poeira(F, q, Z_BARRA - 8, 78, "#85754F", .50)
        res = liso(.50, .95, PT.ruido(np.c_[a, z], 17 if not F.leve else 28, 920, 3, (1, 1.5), F.passo)) * liso(640, 540, z)
        PT.pinta(q, "#6A5B3C", .50 * res)
        q["h"] = q["h"] + .4 * res
        if F.leve and nm == "tunica_frente":                  # o retalho da leve mergulha na prega: o mesmo, pintado por baixo, fecha o vão
            g0 = np.radians(58)
            s_ = x * np.cos(g0) + y * np.sin(g0) - CY * np.sin(g0)
            w = (np.abs(s_) < 53) & (np.abs(z - 715) < 38) & (x > 60)
            if w.any():
                R = F.so(w)
                R.u, R.v = s_[w], z[w]
                m = remendo(R)
                for i in q:
                    q[i][w] = m[i]
        q = PT.palhinhas(F, q, np.c_[a, z], .14 * liso(700, 540, z), "#6E5A33", 26., 8., .8)
    if nm == "tunica_corpo":                                  # vinco e sebo por cima do cinto
        zc = ZC + 20 * np.sin(np.arctan2(x, -(y - CY)))
        PT.pinta(q, "#4A4226", .34 * liso(62, 10, z - zc + 10 * r2) * (.7 + .4 * r))
    return q


def remendo(F, nm=""):
    if nm[-5:] == "ponto":
        return PT.linho(F, *_cores("linho"), np.zeros(len(F), np.float32), .9, 1.2, .3)
    F.cores = _cores("musgo", "remendo")
    q = PT.la_aberta(F, lin("#86734B"), lin("#4B4029"), lin("#A28E66"), 2.6, .95, PT.dobra(F, *F.cores))
    r = PT.ruido(F.P, 16, 931, 3, texel=F.passo)
    d = np.minimum(np.minimum(PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir")), np.minimum(PT.bainha_uv(F, "baixo"), PT.bainha_uv(F, "alto")))
    q["cor"] = q["cor"] * (1 - .40 * liso(5, 1, d))[:, None]
    q["h"] = q["h"] + 1.0 * liso(2, 8, d)
    PT.pinta(q, "#6E5E3E", .30 * np.clip(.3 + r, 0, 1))
    if F.leve:
        ds, dt = np.minimum(F.u - F.u.min(), F.u.max() - F.u), np.minimum(F.v - F.v.min(), F.v.max() - F.v)
        fio, _ = PT.pontos_de_linha(d, np.where(ds < dt, F.v, F.u), 9., 20., 12., 3.2)
        q["cor"] = PT.mix(q["cor"], lin("#CFC4A8"), .65 * fio)
    return q


def calca(F, nm):
    """Lã castanha de malha, justa: riscos de silva no joelho e na canela."""
    F.cores = _cores("terra")
    f = PT.dobra(F, *F.cores)
    b, v, c = lin("#655641"), lin("#382F22"), lin("#7F6E55")
    if nm[:8] == "calca_pe":
        b, v, c = b * .8, v * .8, c * .8
    q = PT.pano(F, b, v, c, 1.8, "sarja", .94, .10, .24, .05, "caban", 250, np.clip(f * 1.1, -1.3, 1.3))
    x, y, z = F.P.T
    J = I["junta"]["LeftLeg"]
    r, r2 = PT.ruido(F.P, 30, 941, 3, texel=F.passo), PT.ruido(F.P, 9, 942, 2, texel=F.passo)
    jo = np.exp(-((z - J[2] + 6) / 54) ** 2 - ((np.abs(x) - J[0]) / 42) ** 2) * liso(J[1] + 10, J[1] - 30, y)
    q = PT.gasto(q, .60 * jo * (.85 + .3 * r), lin("#94815F"), .84)
    PT.pinta(q, "#5E6038", .20 * jo * liso(.1, .7, -r))        # erva esmagada
    a = np.arctan2(np.abs(x) - J[0], -(y - J[1])) * 58
    fr = liso(110, 60, np.abs(a)) * liso(170, 250, z) * liso(640, 540, z)
    k = 1. if not F.leve else 2.6                             # silva: puxão de fio, claro com sombra ao lado, sempre de través
    t = a * .8 + z * .6
    ri = PT.ruido(np.c_[a * .6 - z * .8, t], 3.2 * k, 943, 1, (1, 13 / k))
    on = liso(.95, 1.25, ri) * fr
    PT.pinta(q, "#94815F", .55 * on)
    q["cor"] = q["cor"] * (1 - .30 * liso(.95, 1.25, PT.ruido(np.c_[a * .6 - z * .8 + 2.2 * k, t], 3.2 * k, 943, 1, (1, 13 / k))) * fr * (1 - on))[:, None]
    q["h"] = q["h"] + .4 * on
    q = PT.poeira(F, q, 92, 150, "#84714F", .52)
    q["cor"] = q["cor"] * (1 - .05 * r2)[:, None]
    return PT.palhinhas(F, q, np.c_[a, z], .16 * liso(330, 150, z), "#6E5A33", 24., 8., .8)


def linhos(F, nm):
    F.cores = _cores("linho")
    f = PT.dobra(F, *F.cores)
    b, v, c = (lin(CAMISA[k]) for k in ("base", "vale", "crista"))
    q = PT.linho(F, b, v, c, f, .91, 1.2, .25)
    r = PT.ruido(F.P, 20, 951, 3, texel=F.passo)
    if nm[:5] == "punho":
        d = np.abs(np.abs(F.x) - 582)
        PT.pinta(q, "#8C7B56", .40 * liso(28, 2, d + 5 * r) * (.7 + .4 * r))
    elif nm == "camisa_gola":
        PT.pinta(q, "#9C8A62", .32 * (.6 + .5 * r))
    elif nm == "camisa_nesga":
        PT.pinta(q, "#8E7E5B", .30 * liso(700, 625, F.z + 14 * r))
        q["cor"] = PT.mix(q["cor"], v * .8, np.clip(1 - (.4 * F.perto + .6 * F.longe), 0, 1) * .5)
    else:                                                     # fio da manga e da trança: linha crua já encardida
        PT.pinta(q, "#94835E", .40 * np.clip(.5 + r, 0, 1))
    return q


def couro(F, nm):
    p = I["p"]["couro"]
    q = PT.couro(F, p, .62, tira=nm in ("cinto", "tira_antebraco"))
    q["cor"] = q["cor"] * [.95, .95, .88]
    r = PT.ruido(F.P, 9, 7, 3, texel=F.passo)
    if nm == "tira_antebraco":                                # a corda bate aqui: risca lisa por dentro
        k = liso(.1, -.6, F.N[:, 1])
        q = PT.gasto(q, .55 * k * (.7 + .4 * r), lin(p["quina"]), .46)
        return q
    if nm == "cinto" or nm[:4] == "tira":
        return q
    q = PT.gasto(q, liso(-150, -205, F.y) * liso(10, 24, F.z) * (.45 + .40 * r), lin(p["quina"]) * .95, .66)
    if not F.leve:
        ri = PT.ruido(np.c_[F.x * .7 + F.y * .7, F.y - F.x + F.z], 2.4, 961, 1, (1, 11))
        q = PT.gasto(q, .5 * liso(.75, 1.0, ri) * liso(14, 26, F.z), lin("#8E6E50"))
    q = PT.terra_no_calcado(F, q, 10., .85)
    PT.pinta(q, "#6F5F40", .36 * liso(34, 12, F.z + 10 * r))
    return q


# ==========================================================================
# Cabelo: o fio nasce na risca, cruza o lado da cabeça e entra na raiz da trança
# ==========================================================================
def _cor_do_fio(F, f, f3, tom=1., claro=1.):
    b, pt, rz = (lin(COBRE[k]) for k in ("base", "ponta", "raiz"))
    cor = PT.mix(np.broadcast_to(rz, (len(F), 3)), b, liso(-.65 if F.leve else -.95, .02, f))
    cor = PT.mix(cor, pt, liso(.20, 1.0, f) * (.75 if F.leve else .58) * claro)
    ao = .45 * F.perto + .55 * F.longe
    cor = PT.mix(cor * np.reshape(tom, (-1, 1)), rz * .5, np.clip(1 - ao, 0, 1) ** 1.2 * .60)
    return PT.saida(cor, np.clip(.67 - .11 * liso(.1, .9, f) + .04 * f3, .52, .82), 0.)


def cabeleira(F):
    x, y, z = F.P.T
    s = np.sign(x - RISCA)
    dy, dz = NUCA[1] - y, z - NUCA[2]
    a = np.arctan2(dz, np.maximum(dy, .5))
    t = np.hypot(dz, dy)
    k = 3.0 if F.leve else 1.
    A = a * 125 + s * 400 + 1.6 * PT.ruido(np.c_[a * 125, t], 38, 971, 1, (1, 2))
    X = np.c_[A, np.hypot(t, x)]
    # atrás do alto da cabeça a risca acabou: o fio cai pelos meridianos que vão dar à nuca
    N, C = np.array([0., 46., 1560.]), np.array([0., -45., 1665.])
    e3 = (N - C) / np.linalg.norm(N - C)
    dd = F.P - C
    ps = np.arctan2(dd[:, 0], dd @ np.cross(e3, [1., 0, 0])) * 80
    Y = np.c_[ps + 1.5 * PT.ruido(np.c_[ps, z], 40, 975, 1, (1, 2)), dd @ e3]
    at = liso(-14, 22, y + 9 * PT.ruido(np.c_[x, z], 9, 976, 2))
    f1, f2, f3 = (PT.ruido(X, m_, s_, o_, (1, l_)) * np.sqrt(1 - at) + PT.ruido(Y, m_, s_, o_, (1, l_)) * np.sqrt(at)
                  for m_, s_, o_, l_ in ((1.9 * k, 972, 1, 45), (5.2 * k, 973, 1, 30), (14, 974, 2, 9)))
    f = .62 * f1 + .34 * f2 + .15 * f3 if F.leve else .42 * f1 + .42 * f2 + .34 * f3
    topo = liso(1655, 1690, z) * liso(26, -4, y)
    dr = np.abs(x - RISCA - 1.2 * np.sin(y * .11))
    raiz = np.exp(-(dr / 15) ** 2) * topo                     # raiz escura dos dois lados; ao sol, o meio do cumprimento clareia
    sol = liso(20, 60, dr) * liso(1610, 1680, z)
    q = _cor_do_fio(F, f, f3, 1 - .30 * raiz + .12 * sol)
    PT.pinta(q, COBRE["raiz"], .34 * raiz)
    w = 1.5 if not F.leve else 4.6
    ri = liso(w, w * .3, dr + .5 * f1) * topo
    PT.pinta(q, "#9C7354", .70 * ri)
    q["rug"] = q["rug"] + .10 * ri
    q["h"] = .40 * f1 + .75 * f2 + .7 * f3 - 1.2 * ri
    fim = np.exp(-(np.hypot(t, x) / 30) ** 2)                 # apertado na nuca: sombra funda
    q["cor"] = q["cor"] * (1 - .22 * fim)[:, None]
    return q


def tranca(F):
    """Cada perna tem o seu fio, ao comprido dela (UV); clareia na barriga da volta e escurece onde mergulha."""
    X = np.c_[F.u, F.v]
    k = 2.4 if F.leve else 1.
    f1, f2, f3 = PT.ruido(X, 1.9 * k, 981, 1, (1, 30)), PT.ruido(X, 5 * k, 982, 1, (1, 16)), PT.ruido(X, 13, 983, 1, (1, 7))
    f = .46 * f1 + .42 * f2 + .28 * f3
    d = F.cv0[:, 1] / max(float(np.median(F.cv0[:, 1])), 1e-4)
    po = liso(1250, 1000, F.z)                                # do meio para a ponta, cabelo de anos: queimado de sol
    q = _cor_do_fio(F, f + .20 * po, f3, np.clip(.30 + .72 * d, .45, 1.25) * (1 + .10 * po))
    ao = .6 * F.perto + .4 * F.longe
    PT.pinta(q, lin(COBRE["raiz"]) * .55, .75 * liso(.80, .35, ao))
    q["h"] = .42 * f1 + .8 * f2 + .4 * f3
    return q


def cabelo(F, nm):
    p = dict(I["p"]["cabelo"], **COBRE)
    if nm == "sobrancelha":
        q = PT.sobrancelha(F, p)
        q["cor"] = q["cor"] * [.72, .74, .80]
        return q
    if nm == "cabelo_solto":
        return PT.cabelo(F, p, .9)
    if nm == "tranca":
        return tranca(F)
    return cabeleira(F)


# ==========================================================================
def cabeca(F):
    import pecas as PE
    c = I["olho"]["olho_E"][0]
    M = dict(ROSTO, olho=(c[0] + .3, c[2] + .8), base=lin(PELE), queimado=lin(SOL))
    F.longe = .25 + .75 * F.longe
    q = PT.rosto(F, M)
    x, y, z = F.P.T
    ax, g = np.abs(x), PT.g_
    n = PT.ruido(F.P, 24, 991, 3, texel=F.passo)
    fr = liso(-72, -98, y)
    xo, zo = M["olho"]
    zn = ROSTO["nariz"]
    # sol de mato: cana do nariz e um véu na maçã; a nuca, que a trança deixa à mostra
    PT.pinta(q, "#A8674C", np.clip(.08 * g(z, zn + 4, 15) * liso(-138, -153, y) * liso(17, 7, ax) + .07 * g(z, zn + 5, 15) * g(ax, 42, 17) * fr * (1 + .3 * n), 0, .34))
    PT.pinta(q, "#A96F51", .30 * liso(-15, 25, y) * liso(1560, 1530, z))
    PT.pinta(q, "#C4997A", .18 * liso(1540, 1515, z) * (y < -30))
    w = 1. if not F.leve else 2.1
    L = .35 * sum(g(z, zo + dz + (ax - xo - 17) * dz * .12, .6 * w) for dz in (-3.5, 1)) * liso(xo + 17, xo + 20, ax) * liso(xo + 28, xo + 22, ax)
    q["cor"] = q["cor"] * (1 - .14 * np.clip(L, 0, 1))[:, None]
    if not F.leve:                                            # sarda leve, na cana do nariz e na maçã
        from texturas import voronoi3
        d1, _, val = voronoi3(F.P.astype(np.float64), 5.2, 992)
        sa = liso(.26, .12, d1 / (.45 + .8 * val)) * (val > .52)
        PT.pinta(q, "#8E583C", .42 * sa * np.clip(1.1 * g(z, zn + 6, 11) * liso(56, 34, ax) * fr, 0, 1))
    PT.boca_entreaberta(F, q, M, "#9C6150")
    u = np.clip((ax - 12.5) / 36.5, 0, 1)                     # pelo miúdo em volta da sobrancelha: arqueada e fina
    zs = 1654.5 + 6.5 * np.sin(np.pi * (.12 + .68 * u)) - 5 * u
    fio = PT.ruido(np.c_[ax - .9 * (z - zs), z + .5 * ax], 1.6 * (2 if F.leve else 1), 993, 1, (1, 4))
    PT.pinta(q, "#6E4727", .52 * np.exp(-((z - zs) / 3.0) ** 2) * liso(9, 15, ax) * liso(54, 45, ax) * fr * np.clip(.62 + .6 * fio, 0, 1))
    f = PT.ruido(np.c_[np.where(ax > 55, y + .4 * z, x), z], 2., 12, 2, (1, 5))
    k = liso(-3.5, 3.5, PE.campo_cabelo(F.P.astype(float) / 1000) * 1000 + 3.2 * f)
    PT.pinta(q, lin(COBRE["raiz"]) * 1.35, .88 * k)
    q["h"] = q["h"] + .2 * k * f
    return q


def mao(F, nm):
    q = PT.mao(F, I["junta"], I["ponta"], lin(PELE), lin(SOL), .24, homem=False, unha="#CDA58D", sujo="#5E4432")
    x = np.abs(F.x)
    r = PT.ruido(F.P, 11, 994, 2, texel=F.passo)
    J = I["junta"]["LeftHand"]
    PT.pinta(q, "#A0654B", .16 * liso(J[0] - 20, J[0] + 60, x) * liso(-.2, .4, F.N[:, 2]))
    if nm == "mao_D":                                         # calo da corda nos dois dedos
        k = np.zeros(len(F), np.float32)
        P = np.c_[x, F.y, F.z]
        for d in ("Index", "Middle"):
            k = np.maximum(k, np.exp(-(np.linalg.norm(P - np.array(I["ponta"][f"LeftHand{d}3"]), axis=1) / 15) ** 2))
        PT.pinta(q, "#B98463", .40 * k * liso(.2, -.5, F.N[:, 2]))
    PT.pinta(q, "#5B4630", .13 * liso(J[0] + 80, J[0] + 150, x) * (.6 + .5 * r))
    return q


def peca(nm, F):
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        c, r = I["olho"][nm]
        return PT.olho(F, np.array(c) - [0, 0, .6], r, "#7F8073" if F.leve else "#62645A", (-.27, .16))
    if nm[:4] == "mao_":
        return mao(F, nm)
    if nm[:6] == "cabelo" or nm in ("sobrancelha", "tranca"):
        return cabelo(F, nm)
    if nm[:6] == "tunica" or nm[:6] == "manga_":
        return tunica(F, nm)
    if nm[:7] == "remendo":
        return remendo(F, nm)
    if nm[:5] == "calca":
        return calca(F, nm)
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
        if x[:5] == "musgo":
            r = musgo(G, f, True)
        elif x == "terra":
            r = PT.la_aberta(G, lin("#554834"), lin("#382F22"), lin("#6C5D46"), 2.0, .95, f)
        elif x == "linho":
            r = PT.linho(G, *(lin(CAMISA[i]) * .7 for i in ("base", "vale", "crista")), f)
        elif x == "couro":
            r = PT.couro(G, I["p"]["couro"])
        elif x == "cabelo":
            r = cabeleira(G)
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
    L, m = c["loc"], c["mat"]
    if nm == "arco":
        # um pau só, rachado do tronco: cerne castanho-avermelhado na barriga (lado da corda), alburno pálido nas costas; a linha entre
        # os dois ondula ao longo da lâmina
        k = m == "madeira"
        y = L[:, 1] - PR.RECUO * (np.maximum(np.abs(L[:, 2]) - 46, 0) / (PR.MEIO - 46)) ** 1.75
        on = 1.6 * PT.ruido(np.c_[L[:, 0] * .5, L[:, 2]], 70, 995, 2) + .8 * PT.ruido(np.c_[L[:, 0], L[:, 2]], 9, 996, 2, (1, 5))
        ce = liso(-3.4 if not F.leve else -5, -.6 if not F.leve else 2, y + on)
        t = np.clip(q["cor"].mean(1, keepdims=True) / float(lin("#B08A57").mean()), .15, 1.6)
        q["cor"] = np.where(k[:, None], PT.mix(t * lin("#B2946A"), t * lin("#875630"), ce), q["cor"])
        fr = np.exp(-((y + on + 2) / 1.1) ** 2) * k * (not F.leve)
        q["cor"] = q["cor"] * (1 - .16 * fr)[:, None]
        s = PT.ruido(L, 40, 997, 3, texel=F.passo)
        PT.pinta(q, "#6E4A28", .26 * k * liso(260, 60, np.abs(L[:, 2])) * (.7 + .4 * s))      # sebo da mão junto à pega
    if nm in ("corda", "flecha", "aljava", "pena"):
        k = m == "pena"
        if k.any():                                           # pena de ganso e garça: cinza que não azula, barra escura na ponta
            g = q["cor"].mean(1, keepdims=True)
            r = PT.ruido(L, 9, 998, 2, texel=F.passo)
            q["cor"] = np.where(k[:, None], g * lin("#A39C8C") / lin("#A39C8C").mean() * .92 * (1 + .12 * r)[:, None], q["cor"])
        w = m == "madeira"
        if nm == "aljava" and w.any():                        # hastes de tamanhos e idades diferentes, sem amarelo de pau novo
            q["cor"] = np.where(w[:, None], q["cor"] * [.88, .84, .76], q["cor"])
    if nm == "aljava":
        k = m == "couro"
        q["cor"] = PT.mix(q["cor"], q["cor"] * .45, np.clip(1 - .5 * F.perto - .5 * F.longe, 0, 1) * .6 * k)
    if nm == "corda":
        q["cor"] = q["cor"] * [1.0, .95, .84]
    return q
