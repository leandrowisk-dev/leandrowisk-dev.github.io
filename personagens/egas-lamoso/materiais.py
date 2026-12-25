"""Egas Lamoso: que superfície vai em cada peça e onde o uso gastou. Os pintores comuns estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dele."""
import sys

import numpy as np

import texturas as T
from comum import materiais as MT, pintura as PT
from comum.malha import lin, liso

SLUG = "egas-lamoso"
ARMAS = ("vara", "corrente_curta", "pedra")
NA_POSE = ("garnacha_ombros", "garnacha_saia", "garnacha_fita", "manga_E", "manga_D", "manga_fita_E", "manga_fita_D", "cota_E", "cota_D")


def poses_de_oclusao(PZ, c):
    """A parada e a de chamar: na T-pose as folhas das mangas são um arco em cima dos braços. De caminho guarda onde o pano, a corrente
    e as mãos ficam na pose parada, para a pintura achar o que a corrente e os dedos roçam."""
    ps = {k: PZ.POSES[k](c)[0] for k in ("parada", "chamar")}
    k = {}
    for nm in NA_POSE + ("corrente_de_oficio", "mao_E", "mao_D"):
        m = c.pecas[nm]
        k[nm + "_V"], k[nm + "_P"], k[nm + "_F"] = m.V, ps["parada"].malha(m), m.tris()[0]
    import garnacha as GA
    from comum import acabamento as AC
    a, z = np.linspace(-np.pi, np.pi, 721), np.linspace(.030, GA.Z_EM, 120)
    A, Z = np.meshgrid(a, z, indexing="ij")
    k["prega"] = AC.tabela_da_prega(c.saia, .03, GA.Z_EM)(A.ravel(), Z.ravel()).reshape(A.shape).astype(np.float32)      # altura das doze pregas
    np.savez(MT._pasta_base(SLUG, sys.argv[3]) / "parado.npz", **k)
    return [ps["parada"], ps["chamar"]]



CENTRO_X, SOBE, LARGURA = -.12, .11, 1.62
PREVIEW = 28
TPOSE = ((0, -.05, 1.0), 2.35)
QUALI = {"leve": dict(cor=88, normal=88, orm=80)}             # as ações ainda vão somar: a leve tem de caber em 1,2 MB
CLOSES = [("corrente, medalha e ventre", 14, 12, (.02, -.22, 1.36), .62, ""), ("costas: ombros e corrente", 200, 16, (0, 0, 1.50), .74, ""), ("manga: forro, fita e costura", 60, 10, (.28, 0, 1.24), .70, ""), ("barra, fita e pó", 24, 8, (.05, -.30, .20), .56, ""),
          ("pedra, cinta e cravos", -20, 6, (-.55, -.26, 1.74), .40, ""), ("pedra: fundo raspado", -20, -52, (-.55, -.30, 1.68), .30, ""), ("vara e mão", -30, 10, (-.48, -.18, 1.16), .36, ""), ("rosto, cabelo e barba", 24, 4, (0, -.10, 1.71), .38, "")]
CLOSES_LEVE = CLOSES
CY, Z_EM, Z_BARRA, FITA_B, X_OM = -10., 1395., 32., 40., 262.
BURACO = np.float32([[.80, .36, -.48], [-.60, .48, -.64], [0, .80, .60]])      # fora dos eixos: alinhado, o ruído faz quadrados

# o vinho do design (#93455A) lia-se rosa: a luz quente e a contraluz fria clareiam o verde e o azul. No mapa vai um tom mais fundo e
# mais cheio, e a crista quase não ganha branco
VINHO = dict(base="#602333", crista="#753142", vale="#33101C", avesso="#32151E", gasto="#6B3A42", po="#77604F", lama="#4A382B")
CLARO = dict(base="#B8A784", crista="#CFC09B", vale="#6B5B3E", sujo="#7E6847", linha="#745541")

I = {}


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"], parado=dict(np.load(MT._pasta_base(SLUG, versao) / "parado.npz")))


def _parado(F, nm):
    """Onde cada ponto está na pose parada (mm)."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    o = I["parado"]
    V, P, T_ = o[nm + "_V"], o[nm + "_P"], o[nm + "_F"]
    b = BVHTree.FromPolygons(V.tolist(), T_.tolist())
    Q = F.P / 1000
    k = np.fromiter((b.find_nearest(Vector(q))[2] for q in Q.tolist()), np.int64, len(Q))
    A, B, C = (V[T_[k, i]] for i in range(3))
    u, v, w = B - A, C - A, Q - A
    uu, uv, vv, wu, wv = (np.einsum("ni,ni->n", a, c) for a, c in ((u, u), (u, v), (v, v), (w, u), (w, v)))
    d = np.maximum(uu * vv - uv * uv, 1e-18)
    s, t = (vv * wu - uv * wv) / d, (uu * wv - uv * wu) / d
    bar = np.clip(np.c_[1 - s - t, s, t], -.05, 1.05)
    return (np.einsum("nk,nki->ni", bar / bar.sum(1, keepdims=True), P[T_[k]]) * 1000).astype(np.float32)


def _perto_de(X, nm):
    """Distância (mm) a uma peça, na pose parada, medida em cima das arestas dela."""
    from scipy.spatial import cKDTree
    o = I["parado"]
    P, f = o[nm + "_P"] * 1000, o[nm + "_F"]
    A, B, C = (P[f[:, i]] for i in range(3))
    Q = np.vstack([P, (A + B) / 2, (B + C) / 2, (A + C) / 2, (A + B + C) / 3])
    return cKDTree(Q).query(X, workers=2)[0].astype(np.float32)


def _cores(k, pre=""):
    d = I["p"][k]
    s = pre + "_" if pre else ""
    return lin(d[pre or "base"]), lin(d[s + "vale"]), lin(d[s + "crista"])


def _prega(x, y, z):
    """Altura das doze pregas (-1 a 1), da tabela guardada com a malha."""
    from scipy.ndimage import map_coordinates
    t = I["parado"]["prega"]
    a = np.arctan2(x, -(y - CY))
    return map_coordinates(t, [(a + np.pi) / (2 * np.pi) * (t.shape[0] - 1), np.clip((z - 30) / (Z_EM - 30), 0, 1) * (t.shape[1] - 1)], order=1, mode="nearest").astype(np.float32), a


# ==========================================================================
# Lã da garnacha: pano pisoado, de homem com cargo
# ==========================================================================
def la(F, f, uso=0., avesso=False):
    """Pano pisoado: a sarja quase some por baixo do pelo curto, que foi penteado para baixo. Onde o uso o comeu, a trama volta.
    f = altura da prega, uso = quanto está coçado (0 a 1)."""
    b, v, c = (lin(VINHO[k]) for k in ("base", "vale", "crista"))
    if avesso:
        b = lin(VINHO["avesso"])
        v, c = b * .45, b * 1.25
    X = F.P.astype(np.float32) @ BURACO
    uso = np.clip(uso, 0, 1)
    q = PT.pano(F, b, v, c, 2.1, "sarja", .92, .070, .16, .035, "caban", 274, f, dob=.92, k_foto=.9)
    n1, n2 = PT.ruido(X, 170, 911, 2), PT.ruido(X, 44, 912, 3, texel=F.passo)
    # o pelo deitado: riscos moles ao comprido e malhas em que ele está virado, mais escuras e menos foscas
    p1 = PT.ruido(np.c_[F.u + 3 * n2, F.v], 3.6 if not F.leve else 13, 913, 2, (1, 7), F.passo)
    vi = liso(-.10, .55, PT.ruido(X, 75, 914, 3, texel=F.passo) + .25 * n2)
    q["cor"] = q["cor"] * (1 + .055 * n1 + (.060 if not F.leve else .080) * p1 - .075 * vi)[:, None]
    q["rug"] = q["rug"] - .05 * vi
    # a tinta pegou desigual: ora mais roxa, ora mais castanha, sem sair do vinho
    q["cor"] = q["cor"] * (1 + np.clip(n1 + .5 * n2, -1, 1)[:, None] * np.float32([.03, .02, -.07]))
    if not F.leve:
        d1, _, val = T.voronoi3(F.P.astype(np.float64), 6.5, 915)      # borboto, só onde roça
        bo = liso(.20, .08, d1) * (val > .45) * liso(.10, .5, uso)
        q["cor"] = PT.mix(q["cor"], c * 1.15, .40 * bo)
        q["h"] = q["h"] + .13 * p1 + .40 * bo
        t, alt = PT._fio_a_fio(F, 2.1, "sarja")
        q["cor"] = q["cor"] * (1 + .15 * uso * t)[:, None]
        q["h"] = q["h"] + .22 * uso * alt
    tom = np.clip(q["cor"].mean(1, keepdims=True) / b.mean(), .25, 1.5)
    q["cor"] = PT.mix(q["cor"], lin(VINHO["gasto"]) * tom, .60 * uso)
    q["rug"] = np.clip(q["rug"] - .04 * uso, .74, .97)
    return q


def _barra(F, q, a, d, f):
    """Pó do caminho e lama seca, só junto da barra. d = altura acima da fita (mm)."""
    X = F.P.astype(np.float32) @ BURACO
    r, r2 = PT.ruido(X, 60, 921, 3, texel=F.passo), PT.ruido(X, 14, 922, 3, texel=F.passo)
    ln = 58 + 26 * PT.ruido(np.c_[a * 400, 0 * a], 130, 923, 3) + 10 * r2
    po = liso(ln * 1.35, ln * .15, d) * np.clip(.52 + .22 * r + .20 * r2 + .15 * f, 0, 1)
    PT.pinta(q, VINHO["po"], np.clip(po, 0, .66))
    l2 = 24 + 16 * PT.ruido(np.c_[a * 400, 0 * a], 70, 924, 3) + 7 * r2      # até onde molhou: borda nítida
    la_ = liso(l2 + 3, l2 - 5, d) * liso(-.9, .2, r + .5 * r2)
    PT.pinta(q, VINHO["lama"], .66 * la_)
    if not F.leve:
        d1, _, val = T.voronoi3(F.P.astype(np.float64), 24., 925)      # salpicos
        sp = liso(.13, .07, d1 / (.4 + val)) * (val > .55) * liso(150, 50, d)
        PT.pinta(q, VINHO["lama"], .60 * sp)
        la_ = np.maximum(la_, sp)
    q["h"] = q["h"] + .45 * la_
    q["rug"] = q["rug"] + (.97 - q["rug"]) * np.clip(po + la_, 0, 1)
    return q


def garnacha(F, nm):
    import garnacha as GA
    x, y, z = F.P.T
    ax = np.abs(x)
    X = F.P.astype(np.float32) @ BURACO
    n2 = PT.ruido(X, 40, 931, 3, texel=F.passo)
    h, a = _prega(x, y, z)
    mi = GA.miudas(a, z / 1000).astype(np.float32)
    frente = liso(CY - 60, CY - 150, y)
    linha = lambda d, w: np.exp(-(d / (w if not F.leve else max(w, 3.2))) ** 2)  # noqa: E731
    if nm == "garnacha_ombros":
        k = liso(1560, Z_EM, z)
        f = (1.5 * GA.rugas(F.P / 1000) * (1 - .6 * k) + 1.15 * h * k + mi).astype(np.float32)
    elif nm == "garnacha_saia":
        f = 1.15 * h + mi
    else:                                                     # mangas: a dobra é a que o modelador desenhou
        b, v, c = (lin(I["p"]["vinho"][k]) for k in ("base", "vale", "crista"))
        f = PT.dobra(F, b * .66 + v * .34, v, c)
    if nm != "garnacha_saia":                                 # corpo e manga atravessam-se na cava: a sombra de um no outro viraria mancha
        w = liso(200, 235, ax) * liso(330, 290, ax)
        F.perto, F.longe = F.perto + (np.maximum(F.perto, .9) - F.perto) * w, F.longe + (np.maximum(F.longe, .8) - F.longe) * w
    w = linha(z - Z_EM, 14) * (nm != "manga_E") * (nm != "manga_D")      # a emenda das duas malhas do tronco não faz sombra
    F.perto, F.longe = F.perto + (1 - F.perto) * w, F.longe + (np.maximum(F.longe, .92) - F.longe) * w
    uso = .30 * np.clip(f - .25, 0, 1) * liso(-.5, .6, n2)      # o alto das pregas
    dc = None
    if nm in ("garnacha_ombros", "garnacha_saia"):
        alto = z > 1130
        dc = np.full(len(F), 99., np.float32)
        if alto.any():
            G = F.so(alto)
            P = _parado(G, nm)
            dc[alto] = _perto_de(P, "corrente_de_oficio")
        # o ventre: a mão, a mesa e a medalha comeram o pelo
        ve = np.exp(-((x - 30) / 135) ** 2 - ((z - 1165) / 115) ** 2) * frente
        uso = uso + .75 * ve * liso(-1., .5, n2 + .3 * f) + .20 * liso(1520, 1590, z) * liso(-.4, .7, n2)
        uso = uso + .20 * liso(30, 8, dc) * liso(-.9, .4, n2)
    else:
        uso = uso + .25 * liso(-.1, .8, n2) * liso(330, 380, ax)
    q = la(F, f, uso)
    if dc is not None:                                        # o estanho encarde a lã por onde passa
        PT.pinta(q, "#2E141B", .42 * liso(20, 5, dc + 4 * n2))
        q["rug"] = q["rug"] - .10 * liso(24, 6, dc)
    # costuras
    if nm == "garnacha_ombros":
        s = linha(ax - X_OM + 1, 1.7) * liso(1200, 1240, z)
    else:
        s = linha(ax - X_OM - 4, 1.7) * (z > 1330) * (nm != "garnacha_saia")
    if nm == "garnacha_saia":                                 # quatro panos: costura a prumo nos lados
        s = linha(y - CY - 14 - .012 * (z - 900), 1.7) * (ax > 200) * liso(1390, 1330, z)
    q["cor"], q["h"] = q["cor"] * (1 - .46 * s)[:, None], q["h"] - 1.0 * s
    if nm == "garnacha_saia":
        q = _barra(F, q, a, z - GA.zb(a) * 1000 - FITA_B, f)
    return q


def avesso(F, nm):
    return la(F, np.clip(F.cv[:, 1] / lin(I["p"]["vinho"]["avesso"])[1] * .8 - 1.0, -.9, .1).astype(np.float32), 0., True)


# ==========================================================================
# Fita e forro: lã clara de ovelha, cosida à mão
# ==========================================================================
def la_clara(F, f, tom=1.):
    """Lã crua batida, macia: fio grosso torto, pelo solto e malhas mais amarelas."""
    b, v, c = (lin(CLARO[k]) * tom for k in ("base", "vale", "crista"))
    q = PT.pano(F, b, v, c, 4.4, "tafeta", .96, .26, .60, .06, "caban", 150, f, dob=.95, k_foto=1.5)      # fio de 4,4: mais fino do que isto a tira lia borracha
    X = F.P.astype(np.float32) @ BURACO
    n1, n2 = PT.ruido(X, 85, 941, 3, texel=F.passo), PT.ruido(X, 8 if not F.leve else 18, 942, 2, texel=F.passo)
    q["cor"] = PT.mix(q["cor"], q["cor"] * lin("#B79A66") / lin("#B8A684"), .60 * np.clip(n1, 0, 1))
    q["cor"] = q["cor"] * (1 + (.105 if not F.leve else .09) * n2 + .06 * n1)[:, None]
    q["h"] = q["h"] + .55 * n2
    if not F.leve:
        p = PT.ruido(np.c_[F.u, F.v], 4.0, 943, 1, (1, 3)) + PT.ruido(np.c_[F.u, F.v], 4.0, 944, 1, (3, 1))
        q["cor"], q["h"] = q["cor"] * (1 + .085 * p)[:, None], q["h"] + .30 * p
    return q


def fita(F, nm):
    """A tira dobrada por cima da aresta: chuleio grosso do lado do vinho, emendas de retalho e o uso no vinco."""
    le, barra = F.leve, nm == "garnacha_fita"
    X = F.P.astype(np.float32) @ BURACO
    d = float(F.v.max()) - F.v                                # do lado cosido (0) para a aresta (~45)
    L = 46. if barra else 42.
    r, r2 = PT.ruido(X, 48, 951, 3, texel=F.passo), PT.ruido(X, 12, 952, 3, texel=F.passo)
    ps = 11. if not le else 27.                               # um ponto a cada 11
    fase = (F.u + .30 * d) / ps + .10 * PT.ruido(np.c_[F.u, 0 * F.u], 60, 953, 1)
    i = np.floor(fase)
    xx = (fase - i - .5) * ps
    fr = .5 - .5 * np.cos(2 * np.pi * (fase - .5))            # franzido entre dois pontos: 0 no ponto, 1 no meio
    f = np.clip(.55 - 1.5 * np.exp(-d / 5.) - .55 * liso(L * .85, L * 1.15, d) - .30 * (1 - fr) * liso(20, 4, d) + .25 * r, -1, 1).astype(np.float32)
    q = la_clara(F, f)
    q["h"] = q["h"] + 1.6 * liso(0, 9, d) - .9 * (1 - fr) * liso(18, 5, d)
    comp = 10.5 + 2.5 * (PT._h(i, 3, 5) - .5)
    larg = 1.15 if not le else 3.0
    fio = liso(larg, larg * .5, np.abs(xx)) * liso(comp + .8, comp - .8, d)
    PT.pinta(q, CLARO["linha"], (.88 if not le else .55) * fio)
    q["h"] = q["h"] + .7 * fio
    q["cor"] = q["cor"] * (1 - .28 * np.exp(-((np.abs(xx) - 2.4) / 1.1) ** 2) * liso(comp, comp - 2, d) * (not le))[:, None]
    # segunda costura, a meio da tira: segura o pano dobrado e vê-se de frente
    m_ = 27. if barra else 25.
    fi2, _ = PT.pontos_de_linha(d, F.u, m_, 14. if not le else 30., 8.5 if not le else 17., 1.25 if not le else 3.)
    su = np.exp(-((d - m_) / (3.2 if not le else 5.)) ** 2)
    q["cor"], q["h"] = q["cor"] * (1 - .20 * su)[:, None], q["h"] - 1.3 * su
    PT.pinta(q, CLARO["linha"], (.85 if not le else .35) * fi2)
    q["h"] = q["h"] + .8 * fi2
    # emenda de retalho, de palmo e meio em palmo e meio
    e = (F.u + .22 * d) % 415 - 207
    em = np.exp(-(e / (1.5 if not le else 3.)) ** 2)
    q["cor"], q["h"] = q["cor"] * (1 - .42 * em)[:, None], q["h"] - .9 * em
    tom = 1 + .09 * (PT._h(np.floor((F.u + .22 * d) / 415), 7, 9) - .5) * 2
    q["cor"] = q["cor"] * tom[:, None]
    if barra:                                                 # varre o chão: encardida até acima e com lama na aresta
        a = np.arctan2(F.x, -(F.y - CY)) * 400
        suja = np.clip(.40 + .30 * r + .16 * r2 + .30 * liso(10, 40, d), 0, 1)
        PT.pinta(q, CLARO["sujo"], .50 * suja)
        ln = 17 + 13 * PT.ruido(np.c_[a, 0 * a], 85, 955, 3) + 5 * r2
        lm = liso(ln - 3, ln + 4, d - 8)
        PT.pinta(q, VINHO["lama"], .72 * lm * liso(-1., .3, r + .4 * r2))
        q["h"] = q["h"] + .4 * lm
    else:
        z = _parado(F, nm)[:, 2]
        PT.pinta(q, CLARO["sujo"], np.clip(.16 + .26 * r + .14 * r2 + .16 * liso(22, 40, d), 0, 1) * .55)
        fim = liso(1068, 1012, z + 16 * r + 6 * r2)           # a ponta da folha, que roça nos bancos
        PT.pinta(q, CLARO["sujo"], .55 * fim)
        PT.pinta(q, VINHO["lama"], .48 * fim * liso(14, 36, d + 5 * r2))
    ao = .35 * F.perto + .65 * F.longe
    q["cor"] = PT.mix(q["cor"], lin(CLARO["vale"]) * .5, np.clip(1 - ao, 0, 1) ** 1.2 * .5)
    pu = liso(L + 1, L + 7, d) * liso(-.5, .5, r2) * (0 if barra else 1)
    PT.pinta(q, CLARO["crista"], .35 * pu)
    q["rug"] = np.clip(q["rug"], .90, .98)
    return q


def forro_manga(F, nm):
    b, v, c = _cores("forro")
    f = np.clip(PT.dobra(F, b * .95, v * .8, c) * .9 - .10, -1, .8)
    q = la_clara(F, f, .86)
    r = PT.ruido(F.P.astype(np.float32) @ BURACO, 70, 961, 3, texel=F.passo)
    e = (F.u + 60) % 170 - 85                                 # panos estreitos, cosidos um ao outro
    s = np.exp(-(e / (1.6 if not F.leve else 3.5)) ** 2)
    q["cor"], q["h"] = q["cor"] * (1 - .34 * s)[:, None], q["h"] - .8 * s + .5 * np.exp(-((np.abs(e) - 5) / 3) ** 2)
    if not F.leve:
        fio, _ = PT.pontos_de_linha(np.abs(e), F.v, 4., 9., 5., .9)
        PT.pinta(q, CLARO["linha"], .55 * fio)
    PT.pinta(q, CLARO["sujo"], .30 * np.clip(.4 + .6 * r, 0, 1))
    return q


# ==========================================================================
# Cota cinza, sapatos, botões
# ==========================================================================
def cota(F, nm):
    x, y, z = F.P.T
    ax = np.abs(x)
    J = I["junta"]
    b, v, c = (lin(k) for k in ("#57514B", "#26221F", "#746C64"))
    boca = "boca" in nm or nm[:4] == "meia"
    F.cores = _cores("cota")
    f = PT.dobra(F, *F.cores)
    q = PT.pano(F, b * (.55 if boca else 1), v, c * (.6 if boca else 1), 1.9, "sarja", .94, .125, .28, .05, "caban", 274, f if not boca else np.clip(f, -1, 0), dob=.95)
    me = PT.ruido(np.c_[F.u, F.v], 3.0 if not F.leve else 12, 971, 2, (1, 9), F.passo)
    q["cor"] = q["cor"] * (1 + .10 * np.clip(me, -1.2, 1.2))[:, None]
    X = F.P.astype(np.float32) @ BURACO
    r, r2 = PT.ruido(X, 55, 972, 3, texel=F.passo), PT.ruido(X, 13, 973, 3, texel=F.passo)
    q["cor"] = PT.mix(q["cor"], q["cor"].mean(1, keepdims=True) * lin("#6B5B4A") / lin("#6B5B4A").mean(), .55 * np.clip(r, 0, 1))
    if boca or nm == "gola":
        if nm == "gola":
            PT.pinta(q, "#2E2620", .34 * (.7 + .5 * r2))      # suor na dobra
        return q
    e, fim = J["LeftForeArm"], J["LeftHand"][0] - 16
    co = np.exp(-((ax - e[0]) / 46) ** 2) * liso(e[1] - 5, e[1] + 25, y)
    q = PT.gasto(q, .52 * co * (.8 + .4 * r2), lin("#857A6D"), .86)
    d = fim - ax                                              # do punho para cima
    w = 1. if not F.leve else 2.4
    pu = liso(47, 43, d)                                      # punho dobrado, de pano dobrado em dois, cosido em cima
    q["h"] = q["h"] + 1.3 * pu
    q["cor"] = q["cor"] * (1 + .07 * pu - .52 * np.exp(-((d - 47) / (1.8 * w)) ** 2) - .22 * np.exp(-((d - 5) / (1.2 * w)) ** 2))[:, None]
    if not F.leve:
        s = np.arctan2(y - J["LeftArm"][1], z - J["LeftArm"][2]) * 34
        fio, _ = PT.pontos_de_linha(d, s, 41., 7., 4.2, .9)
        PT.pinta(q, "#A79C8B", .60 * fio)
    PT.pinta(q, "#2F2822", .42 * liso(42, 4, d + 8 * r2))     # encardido, com o fio puído na aresta
    PT.pinta(q, "#8E8375", .50 * liso(4., .5, d + 1.5 * r2))
    # abertura dos botões, na linha do mindinho
    t = np.arctan2(z - J["LeftArm"][2], y - J["LeftArm"][1]) - np.arctan2(.37, .93)
    ab = np.exp(-(t * 30 / (1.4 * w)) ** 2) * liso(135, 125, d) * (y > J["LeftArm"][1])
    q["cor"], q["h"] = q["cor"] * (1 - .45 * ab)[:, None], q["h"] - .8 * ab
    if F.leve:                                                # os botões não têm malha na leve
        for k in range(5):
            g = np.hypot(t * 34, d - 16 - 24 * k) / 7.5
            m = liso(1.25, .75, g) * (y > J["LeftArm"][1])
            PT.pinta(q, "#A9A498", .9 * m)
            q["met"], q["rug"] = q["met"] + .3 * m, q["rug"] * (1 - m) + .6 * m
    return q


def sapato(F, nm):
    p = dict(base=I["p"]["cota"]["sapato"], quina=I["p"]["cota"]["sapato_quina"], vinco=I["p"]["cota"]["sapato_vinco"])
    q = PT.couro(F, p, .50)
    x, y, z = F.P.T
    r = PT.ruido(F.P, 24, 981, 3, texel=F.passo)
    s = PT.g_(z, 8.5, 1.6 if not F.leve else 4) * (np.abs(F.N[:, 2]) < .8)
    q["cor"], q["h"] = q["cor"] * (1 - .5 * s)[:, None], q["h"] - .9 * s
    k = liso(34 + 9 * r, 6, z) * (.60 + .3 * r)
    PT.pinta(q, VINHO["po"], np.clip(k, 0, .7))
    q["rug"] = np.clip(q["rug"] + .35 * np.clip(k, 0, 1), .38, .96)
    return q


# ==========================================================================
# Pele, cabelo e barba
# ==========================================================================
ROSTO = dict(sobr=1781., boca=(24.5, 1698.5), frente=-95., x_orelha=74., labio=(2.6, 4.0), palpebra=6.4, cilio=3.8, cilio_b=4.6, fecha=.55, cor_labio="#965C4C", corado="#A9644F", testa="#C39A7E", frio="#8F6A5C", sol=.18)
PELE, SOL = "#B58A6E", "#9A6A4E"


def cabeca(F):
    import pecas as PE
    x, y, z = F.P.T
    ax, g = np.abs(x), PT.g_
    c = I["olho"]["olho_E"][0]
    k = np.where((ax < 6) & (z > 1712) & (z < 1760))[0]
    k = k[np.argmin(y[k])]                                    # ponta do nariz, medida
    M = dict(ROSTO, olho=(c[0] + .4, c[2] + .8), base=lin(PELE), queimado=lin(SOL), nariz=float(z[k]), y_nariz=float(y[k]))
    F.longe = .30 + .70 * F.longe
    q = PT.rosto(F, M, homem=True)
    n = PT.ruido(F.P, 24, 991, 3, texel=F.passo)
    fr = liso(-95, -122, y)
    xo, zo = M["olho"]
    w = 1. if not F.leve else 2.1
    PT.pinta(q, "#8A6456", .40 * g(z - .10 * (ax - xo), zo - 15, 6.5) * g(ax, xo - 2, 15) * fr)      # papo
    PT.manchas_de_idade(F, q, .5 * liso(40, 55, ax) * liso(1735, 1760, z) * liso(0, -40, y), "#8E6248", 15., 992)
    L = .75 * sum(g(z - .03 * ax, zz + 1.3 * np.sin(x * .08 + zz), .85 * w) for zz in (1796, 1805, 1815)) * liso(44, 22, ax) * fr
    L = L + .8 * g(ax, 6 + .05 * (z - 1780), .9 * w) * g(z, 1782, 7) * fr      # entre os sobrolhos
    L = L + .7 * sum(g(z, zo + dz + (ax - xo - 16) * dz * .12, .75 * w) for dz in (-6, -1.5, 3)) * liso(xo + 16, xo + 19, ax) * liso(xo + 33, xo + 24, ax)
    L = L + .9 * g(ax - 19 - .42 * (M["nariz"] + 2 - z), 0, 1.8 * w) * liso(1702, 1712, z) * liso(M["nariz"] + 6, M["nariz"] - 6, z) * fr
    L = np.clip(L, 0, 1.3)
    q["cor"], q["h"] = q["cor"] * (1 - .17 * L)[:, None], q["h"] - .34 * L
    # barba: a pele escurece por baixo e o pelo desfaz-se para fora do recorte da malha
    fb = PE.campo_barba(F.P.astype(float) / 1000) * 1000
    ba = np.clip(liso(-7, 1, fb + 2.0 * n) * liso(-50, -66, y), 0, 1)
    PT.barba_rala(F, q, .90 * ba, "#6E675F", "#7E6656", 1.6, .55)
    PT.pinta(q, "#59524B", .75 * liso(-2.5, 2, fb))
    PT.boca_entreaberta(F, q, M, "#8E5A4B")
    u = np.clip((ax - 11) / 39, 0, 1)
    zs = 1781.2 + 3.6 * np.sin(np.pi * (.05 + .72 * u)) - 1.8 * u
    fio = PT.ruido(np.c_[ax - .9 * (z - zs), z + .5 * ax], 1.6 * (2 if F.leve else 1), 993, 1, (1, 4))
    PT.pinta(q, "#4E463E", .66 * np.exp(-((z - zs) / 4.8) ** 2) * liso(8, 14, ax) * liso(56, 48, ax) * fr * np.clip(.62 + .6 * fio, 0, 1))
    f = PT.ruido(np.c_[np.where(ax > 55, y + .4 * z, x), z], 2., 12, 2, (1, 5))
    PT.pinta(q, "#56504A", .88 * liso(-3.5, 3.5, PE.campo_cabelo(F.P.astype(float) / 1000) * 1000 + 3.2 * f))
    return q


CINZA = dict(base="#67615A", ponta="#A39D93", raiz="#2F2B27", branco="#BDB7AC")


def pelo(F, nm):
    if nm == "sobrancelha":
        q = PT.sobrancelha(F, dict(base="#524A41", ponta="#7D756B", raiz="#29231F"))
        return q
    x, y, z = F.P.T
    b, pt, rz, br = (lin(CINZA[k]) for k in ("base", "ponta", "raiz", "branco"))
    k = 1. if not F.leve else 3.2
    if nm == "barba":                                         # curta e crespa, a cair do maxilar; branca no queixo
        s = np.arctan2(x, -(y + 60)) * 90
        r = PT.ruido(F.P, 14, 1001, 2)
        X = np.c_[s + 1.6 * r + .18 * (z - 1680) * np.sign(x), z + .10 * np.abs(s)]
        f1, f2 = PT.ruido(X, 1.7 * k, 1002, 1, (1, 7)), PT.ruido(X, 3.8 * k, 1003, 2, (1, 5), F.passo)
        f = .55 * f1 + .65 * f2
        cor = PT.mix(np.broadcast_to(rz, (len(F), 3)), b, liso(-.95, .05, f))
        qx = np.exp(-(x / 24) ** 2) * liso(1692, 1665, z)
        cor = PT.mix(cor, pt, liso(.05, .95, f) * (.42 + .25 * qx))
        cor = PT.mix(cor, br, .55 * qx * liso(-.5, .5, f))
        h = .45 * f1 + .5 * f2
    else:                                                     # penteado para trás: o fio nasce na testa e segue até à nuca, pela posição e não pela UV
        eixo = np.interp(y, [-170, -70, -20, 20, 60], [1745, 1738, 1712, 1660, 1570])      # o eixo de onde os fios abrem: a direito na testa, a cair na nuca
        ps, t = np.arctan2(x, z - eixo) * 85, y - (z - 1800) * liso(-30, 45, y)
        ps = ps + 1.5 * PT.ruido(np.c_[ps, t], 46, 1011, 2, (1, 1.6))      # nenhum fio corre a direito
        X = np.c_[ps, t]
        f1, f2, f3 = PT.ruido(X, 1.7 * k, 1012, 1, (1, 20)), PT.ruido(X, 4.6 * k, 1013, 1, (1, 13)), PT.ruido(X, 14, 1014, 2, (1, 8))
        f = .58 * f1 + .34 * f2 + .30 * f3
        cor = PT.mix(np.broadcast_to(rz, (len(F), 3)), b, liso(-.85, .10, f))
        cor = PT.mix(cor, pt, liso(.10, .95, f) * .50)
        tem = np.exp(-(((y + 85) / 34) ** 2 + ((z - 1772) / 38) ** 2)) * (np.abs(x) > 40)
        cor = PT.mix(cor, br, .50 * tem * liso(-.6, .4, f))
        cor = PT.mix(cor, br, .26 * liso(.50, 1.0, PT.ruido(X, 1.7 * k, 1015, 1, (1, 30))) * liso(-.6, .4, f))      # fio branco solto
        h = .40 * f1 + .80 * f2 + .9 * f3
    ao = .45 * F.perto + .55 * F.longe
    cor = PT.mix(cor, rz * .5, np.clip(1 - ao, 0, 1) ** 1.2 * .55)
    return PT.saida(cor, np.clip(.74 - .10 * liso(.1, .9, f), .55, .85), h)


def mao(F, nm):
    q = PT.mao(F, I["junta"], I["ponta"], lin(PELE), lin(SOL), .16, unha="#C6A08A", sujo="#5E4436", pelo=("#5E5650", .26))
    if nm == "mao_E":                                         # os dedos que andam sempre na corrente ficam cinzentos do estanho
        j = [np.array(I["junta"][k]) for k in ("LeftHandIndex3", "LeftHandThumb3", "LeftHandMiddle3")]
        d = np.min([np.linalg.norm(F.P - a, axis=1) for a in j], 0)
        PT.pinta(q, "#6E645C", .28 * liso(26, 8, d) * liso(.2, -.4, F.N[:, 2]))
    return q


# ==========================================================================
def peca(nm, F):
    if nm in ("garnacha_ombros", "garnacha_saia", "manga_E", "manga_D"):
        return garnacha(F, nm)
    if nm == "saia_avesso":
        return avesso(F, nm)
    if nm == "garnacha_fita" or nm[:10] == "manga_fita":
        return fita(F, nm)
    if nm[:11] == "manga_forro":
        return forro_manga(F, nm)
    if nm[:4] in ("cota", "meia") or nm == "gola":
        return cota(F, nm)
    if nm[:6] == "sapato":
        return sapato(F, nm)
    if nm[:6] == "botoes":
        return botoes(F)
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        c, r = I["olho"][nm]
        q = PT.olho(F, np.array(c) - [0, 0, .6], r, "#5A4E42", (-.27, .20))
        q["cor"] = q["cor"] * .88
        return q
    if nm[:3] == "mao":
        return mao(F, nm)
    if nm in ("cabelo", "barba", "sobrancelha"):
        return pelo(F, nm)
    if nm == "forro":
        return forro(F, np.array(F.nomes)[F.sup])
    raise ValueError(f"peça sem material: {nm}")


def forro(F, s):
    """Verso das faces: o mesmo pano, na sombra."""
    q = PT.saida(F.cv * .7, .95)
    for x in np.unique(s):
        k = s == x
        G = F.so(k)
        f = np.full(len(G), -.35, np.float32)
        b = x.split("__")[0]
        if b == "vinho":
            r = la(G, f, 0., True)
        elif b == "forro":
            r = la_clara(G, f, .8)
        else:
            continue
        for a in q:
            q[a][k] = r[a]
    return q


# ==========================================================================
# Estanho, freixo, granito e ferro: o desenho é o de Props; aqui mudam a cor, o brilho e o que faltava de matéria
# ==========================================================================
# o estanho do design (#B9B8B2, 0,40) estourava em branco: um tom abaixo, mais fosco, e o fundo do relevo quase preto
METAIS = dict(estanho=dict(base="#99958A", crista="#B6B1A4", vale="#48443D", risca="#B4AFA2"), ferro=dict(base="#55524E", crista="#74706A", vale="#33302D"), madeira=dict(base="#806441", crista="#A48960", vale="#4A3721"), pedra=dict(base="#807E78", crista="#9A9791", vale="#55534F"))


def _com_cores(PR, f, **troca):
    velho = PR._cores
    d = velho()
    for k, v in {**METAIS, **troca}.items():
        d[k] = {**d[k], **v}
    PR._cores = lambda: d
    try:
        return f()
    finally:
        PR._cores = velho


def botoes(F):
    import props as PR
    cor, rug, met, h = _com_cores(PR, lambda: PR._estanho(F.P.astype(np.float32), .35 * liso(.3, .9, F.N[:, 1]), np.clip(1 - F.perto, 0, 1)))
    return PT.saida(cor, np.clip(rug + .14, .42, .85), h, met)


def prop(nm, F, c):
    import props as PR
    cor, rug, met, h = _com_cores(PR, lambda: getattr(PR, "pintor_" + nm)(c))
    q = PT.saida(cor, rug, h, met)
    L, le = c["loc"], F.leve
    ao = .45 * F.perto + .55 * F.longe
    if nm == "corrente_de_oficio":
        if le:                                                # a 512 o rebaixo escuro mistura-se com a moldura: sem isto o elo ficava branco
            q["cor"] = q["cor"] * .80
        n = PT.ruido(F.P, 40, 1021, 3, texel=F.passo)
        q["cor"] = q["cor"] * (1 + .10 * n)[:, None]
        PT.pinta(q, "#2B2620", .70 * np.clip(1 - F.perto, 0, 1) ** .9)      # sebo onde o elo encosta no pano
        q["rug"] = np.clip(.30 + .62 * q["rug"] + .05 * n, .44, .88)
        q["met"] = q["met"] * .97
        return q
    if nm == "vara":
        r = np.clip(q["met"] / .9, 0, 1) * (c["mat"] == "madeira")
        n, n2 = PT.ruido(L, 11, 1022, 3, texel=F.passo), PT.ruido(L, 2.6, 1023, 1, (1, 1, 7))
        S = L[:, 2] + PR.ORIGEM_S
        dr = np.min([np.abs(S - k) for k in PR.RISCAS], 0)    # ao meio da risca larga mais próxima
        q["cor"] = q["cor"] * (1 - r * np.clip(.10 - .20 * n - .09 * n2, 0, .5))[:, None]      # estanho velho, metido na madeira: baço, riscado, com sebo
        q["cor"] = PT.mix(q["cor"], lin("#2B2620"), .55 * r * liso(PR.RISCA_H / 2 - 5, PR.RISCA_H / 2, dr) * (dr < PR.RISCA_H / 2 + 1))
        if le:
            q["cor"] = q["cor"] * (1 - .26 * r)[:, None]
        else:                                                 # um cravinho por face, a prender a lâmina
            a = np.arctan2(L[:, 1], L[:, 0]) / (np.pi / 4)
            e = np.hypot((a - np.round(a)) * 17.5, dr)
            q["cor"] = PT.mix(q["cor"], lin("#2B2620"), .75 * r * np.exp(-((e - 3.6) / 1.1) ** 2))
            q["cor"] = PT.mix(q["cor"], lin("#A8A396"), .6 * r * liso(2.8, 1.6, e))
            q["h"] = q["h"] + .5 * r * liso(3.4, 1.8, e)
        q["rug"] = q["rug"] * (1 - r) + np.clip(.52 + .10 * n + .04 * n2, .40, .75) * r
    if nm == "pedra":
        q = pedra(F, c, q)
    fe = c["mat"] == "ferro"
    if fe.any():
        q["rug"] = np.where(fe, np.clip(q["rug"] + .04, .34, .9), q["rug"])
        q["h"] = np.where(fe, q["h"] * 1.35, q["h"])
    q["cor"] = PT.mix(q["cor"], q["cor"] * .40, np.clip(1 - ao, 0, 1) * .6)
    return q


def pedra(F, c, q):
    """Granito. Na leve o grão de 2 a 4 mm não cabe no ponto: ela leva o seu, maior, e riscos de cinzel mais largos."""
    import props as PR
    L = c["loc"]
    P = L - np.float32([0, 0, PR.CENTRO - PR.PIVO_2])
    p = {k: lin(v) for k, v in I["p"]["pedra"].items()}
    lado, fundo = c["mat"] == "pedra", c["mat"] == "pedra__raspada"
    a = np.arctan2(P[:, 1], P[:, 0])
    zz = P[:, 2] + 2
    ci = (c["mat"] == "ferro") * liso(17.5, 16, np.abs(zz)) * (np.hypot(P[:, 0], P[:, 1]) > 80)
    k = 1. if not F.leve else 1.5
    for g_ in (1.15 - .42, 1.15 + .42, 1.15 - 1.6, 1.15 + 1.6):      # um cravo de cada lado da emenda e mais dois, à vista de quem olha de frente
        d = np.hypot((np.remainder(a - g_ + np.pi, 2 * np.pi) - np.pi) * 97, zz) / k
        q["cor"] = PT.mix(q["cor"], lin("#1E1C1A"), .80 * ci * np.exp(-((d - 8.2) / 1.6) ** 2))
        m = ci * liso(7.2, 5.6, d)
        q["cor"] = PT.mix(q["cor"], lin("#8A857D"), .75 * m * liso(8, 0, d - zz * .3))
        q["h"] = q["h"] + 1.6 * m * np.sqrt(np.clip(1 - (d / 7.2) ** 2, 0, 1))
    if not F.leve:                                            # a lasca de Props, muito clara e redonda, lia-se como brilho: fica partida e da cor da pedra
        m = np.exp(-(np.remainder(a - 1.0 + np.pi, 2 * np.pi) - np.pi) ** 2 / .10 - ((P[:, 2] - 40) / 15) ** 2)
        m = liso(.30, .55, m + .22 * PT.ruido(P, 9, 1034, 3)) * lado
        _, _, v = T.voronoi3(L.astype(np.float64), 4.2, 52)
        q["cor"] = PT.mix(q["cor"], (p["crista"] * .98) * (.62 + .60 * v)[:, None], .85 * m)
        q["h"] = q["h"] - .8 * m
        return q
    g = np.broadcast_to(p["base"] * .84, (len(P), 3)) * (1 + .10 * PT.ruido(P, 60, 1032, 2) + .07 * PT.ruido(P, 14, 1035, 1))[:, None]
    d1, _, v = T.voronoi3(P.astype(np.float64), 16., 1031)
    d2, _, v2 = T.voronoi3(P.astype(np.float64), 13., 1036)
    g = PT.mix(g, p["crista"], .40 * liso(.46, .26, d2) * (v2 > .45))      # grãos soltos, claros e escuros, e não mancha: mancha lia mármore
    g = PT.mix(g, lin("#3A3936"), .74 * liso(.42, .22, d1) * (v > .35))
    q["cor"][lado] = PT.mix(q["cor"], g, .95)[lado]
    q["rug"][lado], q["h"][lado] = np.clip(.84 + .06 * (v - .5), 0, 1)[lado], (.8 * (v - .5))[lado]
    if fundo.any():
        t = -P[:, 0] * np.sin(.5) + P[:, 1] * np.cos(.5)
        u = P[:, 0] * np.cos(.5) + P[:, 1] * np.sin(.5)
        s = np.exp(-(((u / 18) % 1 - .5) * 18 / 3.6) ** 2) * liso(-.7, -.3, PT.ruido(np.c_[t, np.floor(u / 18) * 57], 34, 1033, 1))
        r = PT.mix(np.broadcast_to(p["raspada"], (len(P), 3)), p["raspada_vale"] * .42, .92 * s)
        q["cor"][fundo], q["h"][fundo], q["rug"][fundo] = r[fundo], (-1.2 * s)[fundo], .95
    return q
