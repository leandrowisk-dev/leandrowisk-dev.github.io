"""Dórdia Salgueiro: que superfície vai em cada peça e onde o uso gastou. Os pintores comuns estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dela."""
import sys

import numpy as np

import texturas as T
from comum import materiais as MT, pintura as PT
from comum.malha import lin, liso

SLUG = "dordia-salgueiro"
ARMAS = ("prato_e_vela", "chama", "matraca", "colar")
QUALI = {"leve": dict(cor=88, normal=88, orm=80)}
VEU = ("veu", "veu_beira", "veu_avesso")
ESTICA = ("golpe", "alerta", "chamar", "recolhe")             # poses em que o pano estica no ombro


def poses_de_oclusao(PZ, c):
    """A parada e a de chamar: na T-pose o véu é uma asa em cima dos braços. De caminho guarda, por vértice do véu, onde ele fica na
    pose parada e quanto o pano estica nas ações, para a trama e as listras seguirem o pano e não a malha."""
    ps = {k: PZ.POSES[k](c)[0] for k in ("parada", *ESTICA)}
    k = {}
    for nm in VEU:
        m = c.pecas[nm]
        P = ps["parada"].malha(m)
        F = m.tris()[0]
        E = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
        L = np.maximum(np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1), 2e-3)
        s = np.ones(len(P))
        for a in ESTICA:
            Q = ps[a].malha(m)
            r = np.linalg.norm(Q[E[:, 0]] - Q[E[:, 1]], axis=1) / L
            np.maximum.at(s, E.ravel(), np.repeat(r, 2))
        k.update({nm + "_V": m.V, nm + "_F": F, nm + "_P": P, nm + "_s": s})
    v = c.veu
    k.update(gP=v.P, gV=v.V, gc=v._campos(), gu=v.u)
    np.savez(MT._pasta_base(SLUG, sys.argv[3]) / "veu.npz", **k)
    return [ps["parada"], ps["chamar"]]


EMISSAO = True                                                # a chama tem luz própria, no mesmo material (comum/materiais.py)
CENTRO_X, SOBE, LARGURA = 0., 0., 1.36
PREVIEW = 24
CLOSES = [("véu: trama, lista e bainha", 40, 8, (.24, -.12, .56), .30, ""), ("véu: beira da frente", -30, 8, (-.16, -.16, 1.16), .46, ""), ("véu: costas", 196, 12, (0, .05, 1.16), .84, ""), ("barra do véu, pó e uso", 168, 8, (0, .16, .56), .62, ""),
          ("vela, prato e cera", 40, 16, (.16, -.31, 1.05), .28, ""), ("tabuinhas", 8, 8, (-.02, -.24, 1.04), .34, ""), ("vestido e matraca", -30, 6, (-.06, -.16, .86), .60, ""), ("rosto", 10, -2, (0, -.14, 1.47), .32, "")]
CLOSES_LEVE = CLOSES
CY, ZC = -55., 975.
# o linho do design (#C4B797) puxado meio tom para o quente: a contraluz fria do estúdio levava-o para o verde
LINHO = dict(base="#C6B798", crista="#DACDAF", vale="#7E6F54", avesso="#8C7E65", po="#8F7C5C")
FIO = 2.25                                                    # mm: um fio grosso de roca. Mais fino do que isto o atlas de 2048 não mostra
LISTAS = ((13, 17), (21, 25))                                 # fios castanhos, contados da beira: 9 mm a 34 e a 52
LISTAS_LEVE = ((31., 5.5), (55., 5.5))                        # (meio, meia largura): na leve um ponto mede 5 mm; o vão entre elas tem de ter mais de dois
BURACO = np.float32([[.80, .36, -.48], [-.60, .48, -.64], [0, .80, .60]])      # fora dos eixos: alinhado, o ruído faz quadrados

I = {}


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"], veu=dict(np.load(MT._pasta_base(SLUG, versao) / "veu.npz")))


def _cores(k, pre=""):
    d = I["p"][k]
    s = pre + "_" if pre else ""
    return lin(d[pre or "base"]), lin(d[s + "vale"]), lin(d[s + "crista"])


# ==========================================================================
# O véu: um lençol de linho cru, fiado e tecido em casa
# ==========================================================================
def _beiras(o):
    """As três beiras abertas do véu na pose parada, em cima das arestas da malha: lados, barra e testa (mm)."""
    P, F = o["veu_P"], o["veu_F"]
    par = np.unique(np.round(o["veu_V"], 5), axis=0, return_inverse=True)[1].ravel()      # as costuras das ilhas não são beira
    E = np.sort(par[np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])], 1)
    q = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    _, i, n = np.unique(E, axis=0, return_index=True, return_counts=True)
    q = q[i[n == 1]]
    n, m = o["gP"].shape[:2]
    from scipy.spatial import cKDTree
    k = cKDTree(o["gP"].reshape(-1, 3)).query(P)[1]
    li, co = k // m, k % m
    lado = (co[q] <= 3).all(1) | (co[q] >= m - 4).all(1)
    tipo = np.where((li[q] >= n - 3).all(1) & ~((co[q] == 0).all(1) | (co[q] == m - 1).all(1)), 1, np.where((li[q] <= 1).all(1) & ~lado, 2, 0))
    r = []
    for t in range(3):
        A, B = P[q[tipo == t, 0]] * 1000, P[q[tipo == t, 1]] * 1000
        r.append(np.concatenate([a + (b - a) * np.linspace(0, 1, max(2, int(np.linalg.norm(b - a))))[:, None] for a, b in zip(A, B)]))
    return r


def _na_malha(V, T_, Q):
    """Triângulo mais perto de cada ponto Q e as coordenadas nele: (triângulo, (n, 3))."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    b = BVHTree.FromPolygons(V.tolist(), T_.tolist())
    k = np.fromiter((b.find_nearest(Vector(q))[2] for q in Q.tolist()), np.int64, len(Q))
    A, B, C = (V[T_[k, i]] for i in range(3))
    u, v, w = B - A, C - A, Q - A
    uu, uv, vv, wu, wv = (np.einsum("ni,ni->n", a, c) for a, c in ((u, u), (u, v), (v, v), (w, u), (w, v)))
    d = np.maximum(uu * vv - uv * uv, 1e-18)
    s, t = (vv * wu - uv * wv) / d, (uu * wv - uv * wu) / d
    bar = np.clip(np.c_[1 - s - t, s, t], -.05, 1.05)
    return T_[k], bar / bar.sum(1, keepdims=True)


def _campo(F, nm):
    """Medidas do pano em cada ponto, todas na pose parada: X (mm), distância às beiras (lado, barra, testa), ao meio das costas, à dobra
    do meio, altura da prega e quanto estica nas ações."""
    from scipy.spatial import cKDTree
    o = I["veu"]
    t, bar = _na_malha(o[nm + "_V"], o[nm + "_F"], F.P / 1000)
    X = np.einsum("nk,nki->ni", bar, o[nm + "_P"][t]) * 1000
    sx = np.einsum("nk,nk->n", bar, o[nm + "_s"][t])
    la, ba, te = (cKDTree(q).query(X, workers=2)[0] for q in _beiras(o))
    n, m = o["gP"].shape[:2]                                  # a grade fina em que o véu foi desenhado
    k = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel()
    t, bar = _na_malha(o["gP"].reshape(-1, 3), np.vstack([np.c_[k, k + 1, k + m], np.c_[k + 1, k + m + 1, k + m]]), X / 1000)
    c = np.einsum("nk,nki->ni", bar, o["gc"].reshape(-1, 5)[t])
    lado = np.where(t[:, 0] % m < m // 2, 1., -1.)            # +1 = lado esquerdo dela
    f = lambda a: a.astype(np.float32)  # noqa: E731
    return dict(X=f(X), la=f(la), ba=f(ba), te=f(te), me=f(c[:, 2] * 1000), meio=f((c[:, 3] - c[:, 1]) * 500), alto=f(c[:, 3] * 1000), h=f(np.clip(c[:, 4], -1.2, 1.2)), s=f(sx), lado=f(lado))


def _tear(U, V, t, forca=1.):
    """Tafetá de fio de roca: cada fio tem tom, grossura e nós próprios. U, V em mm (fios que correm em V são os da urdidura).
    Devolve (tom, altura 0..1, urdidura por cima 0..1)."""
    k = float(np.clip(1.35 - t * 1.05 / FIO, 0, 1))
    r = lambda a, b, cel, s, e: PT.ruido(np.c_[a, b], cel, s, 1, e)  # noqa: E731
    # o fio treme: fiado à mão, nunca corre a direito
    U = U + .34 * r(U, V, 7, 801, (1, 3.)) + .22 * r(U, V, 2.4, 802, (1, 4))
    V = V + .34 * r(U, V, 7, 803, (3., 1)) + .22 * r(U, V, 2.4, 804, (4, 1))
    iu, iv = np.floor(U / FIO), np.floor(V / FIO)
    xu, xv = U / FIO - iu - .5, V / FIO - iv - .5
    a, b = PT._h(iu, 7, 3) - .5, PT._h(iv, 5, 11) - .5        # tom de cada fio
    # grossura que muda ao longo do fio; onde engorda muito é um nó
    gu, gv = PT.ruido(np.c_[iu * 9.7, V], 46, 805, 2), PT.ruido(np.c_[U, iv * 9.7], 46, 806, 2)
    nu, nv = liso(.62, 1.05, PT.ruido(np.c_[iu * 7.3, V], 15, 807, 1)), liso(.62, 1.05, PT.ruido(np.c_[U, iv * 7.3], 15, 808, 1))
    c = ((iu + iv) % 2).astype(np.float32)                    # 1: a urdidura passa por cima
    fu, fv = np.maximum(1 - (np.abs(xu) / (.50 + .05 * gu + .12 * nu)) ** 2.2, 0), np.maximum(1 - (np.abs(xv) / (.50 + .05 * gv + .12 * nv)) ** 2.2, 0)
    ar = lambda x: .55 + .45 * np.cos(np.pi * x)  # noqa: E731
    hu, hv = fu * np.where(c > 0, ar(xv), .30), fv * np.where(c > 0, .30, ar(xu))
    cima = np.where(hu > hv, 1., 0.).astype(np.float32)
    alt = np.maximum(hu, hv)
    tf = np.where(cima > 0, .75 * a + .30 * gu + .55 * nu, .95 * b + .34 * gv + .60 * nv)
    return forca * (k * (.95 * (alt - .62)) + (.35 + .65 * k) * tf), k * alt + .35 * k * np.maximum(nu * cima, nv * (1 - cima)), cima


def _vincos(x, y, leve):
    """Vincos de linho amarrotado: traços curtos e quase direitos, de duro a mole, mais juntos nos ombros e onde o braço dobra o pano.
    x = mm a partir do meio das costas, y = mm a partir da testa. Devolve (fundo, beira que apanha luz), 0..1."""
    r = np.random.default_rng(4)
    vr, lz = np.zeros(len(x), np.float32), np.zeros(len(x), np.float32)
    for i in range(84):
        lado = 1 if i % 2 else -1
        alto = i % 3 == 0                                     # um em três nasce no ombro e no cotovelo
        x0 = lado * r.uniform(*((150, 560) if alto else (15, 820)))
        y0 = r.uniform(300, 640) if alto else r.uniform(420, 1080)
        L = r.uniform(26, 75)
        a = lado * np.radians(r.uniform(15, 80)) if alto else np.radians(r.uniform(-75, 75))      # do ombro caem para fora
        torto, f, w = r.uniform(-.0022, .0022), r.uniform(.35, 1.), r.uniform(1.8, 4.2) * (1 if not leve else 2.8)
        k = np.where(np.hypot(x - x0, y - y0) < L * 1.15)[0]
        if not len(k):
            continue
        dx, dy = x[k] - x0, y[k] - y0
        t, n = dx * np.sin(a) + dy * np.cos(a), dx * np.cos(a) - dy * np.sin(a)
        n = n + torto * t * t
        p = f * liso(L, L * .25, np.abs(t))
        larg = w * (.55 + .45 * liso(L, 0, np.abs(t)))
        vr[k] = np.maximum(vr[k], p * np.exp(-(n / larg) ** 2))
        lz[k] = np.maximum(lz[k], p * np.exp(-((n - 2.3 * larg) / (1.7 * larg)) ** 2))
    return vr, lz


def veu(F, nm):
    o = _campo(F, nm)
    X, h, le = o["X"], o["h"], F.leve
    av = nm == "veu_avesso"
    b, v, c = (lin(LINHO[k]) for k in ("base", "vale", "crista"))
    if av:
        b, c, v = lin(LINHO["avesso"]), lin(LINHO["avesso"]) * 1.25, lin(LINHO["vale"]) * .55
    R = X @ BURACO
    n1, n2, n3 = PT.ruido(R, 210, 811, 2), PT.ruido(R, 62, 812, 3, texel=F.passo), PT.ruido(R, 19, 813, 2, texel=F.passo)
    la, ba, te = o["la"], o["ba"], o["te"]
    d1 = np.minimum(la, o["alto"])                            # a beira que corre da barra à testa e volta a descer
    d1 = np.where(X[:, 2] > 1380, d1 - 20 * np.log1p(np.exp(-np.abs(la - o["alto"]) / 20)) * liso(1380, 1440, X[:, 2]), d1)      # na têmpora vira em curva, não em bico
    d = np.minimum(np.minimum(la, te), ba)
    # os fios seguem a beira mais perto; no meio do pano, a UV
    U = np.where(d1 < 95, d1, F.u + 300)
    V = np.where(ba < 95, ba, F.v + 900)
    # ---- amassado: ondas moles e vincos curtos e duros, que o linho guarda
    w = np.c_[PT.ruido(R, 120, 814, 2), PT.ruido(R, 120, 815, 2), PT.ruido(R, 120, 816, 2)] * 26
    mole = PT.ruido((X + w) * [1, 1, .55] @ BURACO, 74, 817, 2)
    vr, lz = _vincos(o["me"] + 6 * n2, o["alto"] + 1.5 * n3, le)
    livre = liso(8, 30, d)
    vr, lz = np.clip(vr, 0, 1.2) * livre, np.clip(lz, 0, 1) * livre
    if le:                                                    # a 512 o vinco inteiro virava mármore: fica meio
        vr, lz = .5 * vr, .5 * lz
    # ---- as duas dobras do lençol guardado: volume mole de cada lado, sem risco a meio
    dob = np.zeros(len(F), np.float32)
    hd = np.zeros(len(F), np.float32)
    kk = 1. if not le else 1.5
    for x_, f_, s_ in ((o["me"], 1., 831), (o["meio"], .55, 832)):
        e = x_ + 2.5 * n2
        on = f_ * liso(-.55, .45, PT.ruido(R, 150, s_, 2) + .30) * liso(70, 130, np.minimum(ba, te)) * liso(1395, 1330, X[:, 2])
        dob += on * (np.exp(-((e - 6 * kk) / (7. * kk)) ** 2) - .70 * np.exp(-((e + 7 * kk) / (8. * kk)) ** 2))
        hd += on * np.exp(-(e / (9. * kk)) ** 2)
    # ---- cor larga: fundo das pregas, crista, manchas de barrela desigual
    f = np.clip(h * 1.15 + .16 * mole + .10 * n2, -1.2, 1.2)
    cor = PT.mix(np.broadcast_to(b, (len(F), 3)), v, np.clip(-f, 0, 1) ** .85 * (.70 if av else .80 if le else .92))
    cor = PT.mix(cor, c, np.clip(f, 0, 1) * .62)
    cor = cor * (1 + .055 * n1 + .050 * n2 + .025 * n3)[:, None]
    cor = PT.mix(cor, cor.mean(1, keepdims=True) * lin("#C9B48A") / lin("#C9B48A").mean(), .45 * liso(-.1, .9, n1 + .4 * n2))
    # meadas: faixas de trama e de urdidura de outro fio, como sai do tear de casa
    fx = PT.ruido(np.c_[o["me"] * .15, o["alto"]], 26, 841, 2, (6, 1), F.passo) * .6 + PT.ruido(np.c_[o["me"], o["alto"] * .15], 34, 842, 2, (1, 6), F.passo) * .4
    cor = cor * (1 + (.050 if not le else .075) * fx)[:, None]
    # ---- listras: fios castanhos na urdidura e na trama, que se cruzam nos cantos
    if le:
        ls1, ls2 = (sum(liso(mw + 3.2, mw - 3.2, np.abs(q_ - m_)) for m_, mw in LISTAS_LEVE) for q_ in (d1, ba))
        ls = np.maximum(ls1, ls2)
        tom, alt = .0 * h, .5 + 0 * h
        fb = PT.ruido(np.c_[o["me"], o["alto"]], 13, 843, 2, (1, 4.5)) + PT.ruido(np.c_[o["me"], o["alto"]], 13, 844, 2, (4.5, 1))
        cor = cor * (1 + .040 * fb)[:, None]
        rel = .35 * fb
        k_l = 1.
    else:
        tr = 1 - .45 * liso(1.35, 2.0, o["s"])                # onde o pano estica nas ações a trama pesa menos
        tom, alt, cima = _tear(U, V, F.passo)
        tom = tom * tr
        treme = .34 * PT.ruido(np.c_[U, V], 7, 801, 1, (1, 3.))
        i1, i2 = np.floor((d1 + treme) / FIO), np.floor((ba + treme) / FIO)
        dentro = lambda i: sum((i >= a) & (i < z) for a, z in LISTAS).astype(np.float32)  # noqa: E731
        ls1, ls2 = dentro(i1), dentro(i2)
        # numa listra da urdidura vê-se o fio castanho por cima e, entre ele, o cru da trama
        ve = np.maximum(ls1 * (.66 + .34 * cima), ls2 * (.66 + .34 * (1 - cima)))
        ls, k_l = ve, .96
        rel = .30 * (alt - .5) * (.75 + .25 * tr)
        ft = PT.foto(F, "hessian_230", 269)
        tom = tom + .10 * ft
        rel = rel + .04 * ft
    lb, lv, lc = (lin(I["p"]["linho"][k]) for k in ("lista", "lista_vale", "lista_crista"))
    lb, lc = lb * .84, lc * .88
    if av:
        lb, lv, lc = lb * .62, lv * .55, lc * .62
    li_ = PT.mix(PT.mix(np.broadcast_to(lb, (len(F), 3)), lv, np.clip(-f, 0, 1) * .85), lc, np.clip(f, 0, 1) * .5)
    li_ = li_ * (1 + .10 * n3 + .10 * fx)[:, None]            # tinta de casca de noz: pega desigual
    cor = PT.mix(cor, li_, k_l * ls)
    cor = cor * (1 + (.17 if not av else .13) * tom)[:, None]
    H = rel + 1.5 * mole * livre + F.h0 * 0 - 1.25 * vr + .75 * lz + 1.1 * hd * (1 if not av else 0)
    # vinco: fundo escuro, beira que apanha luz
    cor = PT.mix(cor, v, (.22 if not le else .30) * vr)
    cor = PT.mix(cor, c * 1.04, .24 * lz + .30 * np.clip(dob, 0, 1))
    cor = PT.mix(cor, v, .26 * np.clip(-dob, 0, 1))
    rug = .93 + .02 * n2 - .03 * lz
    q = PT.saida(cor, rug, H)
    # ---- bainha virada e cosida
    al = 14.
    if not le:
        al = 6.3 * FIO
        s_ = np.where(d1 < ba, X[:, 2], o["me"])
        q["h"] = q["h"] + 1.1 * liso(al + 1.5, al - 1.5, d) - .9 * PT.g_(d, al + 1.2, 1.8)
        q["cor"] = q["cor"] * (1 - .30 * PT.g_(d, al + 1.6, 2.0) + .04 * liso(al, al - 3, d))[:, None]
        fio, su = PT.pontos_de_linha(d, s_ + 0 * d, al - 2.0, 9., 5.2, 1.0)
        q["cor"] = PT.mix(q["cor"], c * 1.05 if not av else c, .75 * fio)
        q["h"] = q["h"] + .5 * fio
    else:
        q["h"] = q["h"] + 1.4 * liso(17, 11, d)
        q["cor"] = q["cor"] * (1 - .20 * PT.g_(d, 17, 4.))[:, None]
    # ---- uso: a beira que a mão puxa, a barra que apanha pó e molha
    if not av:
        mao = np.exp(-((X[:, 2] - 1010) / 95) ** 2) * liso(70, 4, la + 10 * n2)
        PT.pinta(q, "#8F7A57", .42 * mao * (.75 + .35 * n2))
        q["rug"] = q["rug"] - .06 * mao
        PT.pinta(q, "#A48D66", .20 * liso(26, 4, te + 4 * n3) * (X[:, 2] > 1500))      # testa
    ln = 58 + 30 * PT.ruido(np.c_[o["me"], 0 * ba], 190, 851, 2) + 4 * n3                  # até onde a barra já molhou
    po = np.clip(liso(ln, ln * .15, ba) * (.60 + .28 * n2 + .18 * n3), 0, .82)
    q["cor"] = PT.mix(q["cor"], lin(LINHO["po"]) * (1 if not av else .7), po)
    tid = np.exp(-((ba - ln) / (3. if not le else 6.)) ** 2) * liso(-.4, .5, n2 + .4 * n1)
    PT.pinta(q, "#8A7552", .20 * tid)
    # puído: a aresta perde a cor e solta fio
    pu = liso(4.0 if not le else 6., .4, d + (1.8 * PT.ruido(R, 6, 852, 2) if not le else 0)) * (.45 + .40 * liso(200, 0, ba))
    PT.pinta(q, "#E2D6BA" if not av else "#A79A7E", pu * .75)
    if not le and not av:
        # cerzido: um rasgão antigo fechado a fio, nas costas, do lado direito (quase não se nota)
        a, z = o["me"] * 1. - 118, ba - 142
        if o["lado"].max() > 0:
            m_ = liso(1.0, .82, np.maximum(np.abs(a) / 19, np.abs(z) / 30) + .10 * PT.ruido(np.c_[a, z], 9, 853, 2))
            t_ = .5 + .5 * np.sin(np.pi * a / 1.9) * np.sin(np.pi * z / 1.9)
            q["cor"] = PT.mix(q["cor"], c * (.80 + .26 * t_)[:, None], .85 * m_)
            q["h"] = q["h"] + (.5 + .5 * t_) * m_
        # cera pingada, onde a vela passa
        for x0, z0, r in ((9., 1122., 3.4), (17., 1088., 2.6), (24., 1046., 3.0)):
            p_ = np.hypot(la - x0, (X[:, 2] - z0) * np.where(X[:, 2] > z0, .8, .55)) / r
            m_ = liso(1.05, .85, p_) * (o["lado"] > 0)
            PT.pinta(q, "#DFCB95", .92 * m_)
            q["h"], q["rug"] = q["h"] + .9 * m_ * np.sqrt(np.clip(1 - .6 * p_ ** 2, 0, 1)), q["rug"] * (1 - m_) + .38 * m_
    ao = .35 * F.perto + .65 * F.longe
    q["cor"] = PT.mix(q["cor"], v * .55, np.clip(1 - ao, 0, 1) ** 1.15 * .70)
    if nm == "veu_beira":
        q["cor"] = q["cor"] * 1.02
    q["rug"] = np.clip(q["rug"], .36, .97)
    return q


# ==========================================================================
# Lã escura do vestido
# ==========================================================================
# o design (#675F58) sob a luz quente clareava até ao cinza do Soeiro: um tom abaixo e mais quente, para o véu mandar
LA = dict(base="#574E47", vale="#29241F", crista="#71675D", avesso="#332D28", ruco="#7A6C59")


def la(F, f, avesso=False):
    b, v, c = (lin(LA[k]) for k in ("base", "vale", "crista"))
    if avesso:
        b = lin(LA["avesso"])
        v, c = b * .5, b * 1.3
    q = PT.pano(F, b, v, c, 1.8, "sarja", .95, .13, .30, .05, "caban", 274, f, dob=1.05)
    X = F.P.astype(np.float32) @ BURACO
    me = PT.ruido(np.c_[F.u, F.v], 3.0 if not F.leve else 12, 861, 2, (1, 9), F.passo)
    n = PT.ruido(X, 90, 862, 3, texel=F.passo)
    q["cor"] = q["cor"] * (1 + .10 * np.clip(me, -1.2, 1.2) + .05 * n)[:, None]
    q["cor"] = PT.mix(q["cor"], q["cor"].mean(1, keepdims=True) * lin("#6B5844") / lin("#6B5844").mean(), .50 * np.clip(n, 0, 1))      # preto de casca, que o sol puxa para o castanho
    if not F.leve:
        d1, _, val = T.voronoi3(F.P.astype(np.float64), 7.5, 863)                           # borboto
        bo = liso(.17, .07, d1) * (val > .55)
        q["cor"] = PT.mix(q["cor"], c * 1.1, .40 * bo)
        q["h"] = q["h"] + .12 * me + .35 * bo
    return q


def vestido(F, nm):
    x, y, z = F.P.T
    ax = np.abs(x)
    X = F.P.astype(np.float32) @ BURACO
    F.cores = _cores("burel")
    av = "avesso" in nm or "boca" in nm or nm[:4] == "meia"
    f = PT.dobra(F, *F.cores)
    if nm == "vestido_saia":                                  # junto da barra a cor do modelo traz pó pintado: ali conta só a prega
        f0 = PT.dobra(PT.Pontos(**{**F.__dict__, "cv": F.cv0}), *F.cores)
        f = np.where(z < 215, f0 + (f - f0) * liso(195, 215, z), f)
    if nm in ("vestido_corpo", "vestido_cintura"):            # a emenda das duas cascas, a meio do peito, não faz sombra nem risco
        w = np.exp(-((z - 1090) / 16) ** 2)
        F.perto, F.longe = F.perto + (1 - F.perto) * w, F.longe + (np.maximum(F.longe, .9) - F.longe) * w
    if nm == "vestido_corpo" or nm[:6] == "manga_":           # corpo e manga atravessam-se no ombro
        w = liso(1180, 1230, z) * (liso(150, 185, ax) if nm == "vestido_corpo" else liso(290, 240, ax))
        F.perto, F.longe = F.perto + (np.maximum(F.perto, .95) - F.perto) * w, F.longe + (np.maximum(F.longe, .85) - F.longe) * w
    q = la(F, f if not av else np.clip(f, -.6, .2), av)
    if av:
        return q
    r, r2 = PT.ruido(X, 62, 871, 3, texel=F.passo), PT.ruido(X, 16, 872, 3, texel=F.passo)
    ruco = lin(LA["ruco"])
    if nm == "gola":
        PT.pinta(q, "#3A3128", .35 * (.7 + .5 * r2))
        return q
    if nm[:6] == "manga_":
        e = I["junta"]["LeftForeArm"]
        co = np.exp(-(((ax - e[0]) / 44) ** 2 + ((z - e[2] - 5) / 40) ** 2)) * liso(e[1] - 5, e[1] + 25, y)
        q = PT.gasto(q, .50 * co * (.8 + .4 * r2), ruco, .86)
        d = 572 - ax
        PT.pinta(q, "#332A21", .45 * liso(46, 6, d + 8 * r2))                                 # punho encardido, com o fio puído na aresta
        q["cor"] = q["cor"] * (1 - .34 * PT.g_(d, 11, 2.4 if not F.leve else 5))[:, None]
        PT.pinta(q, ruco, .55 * liso(4.5, .5, d + 1.5 * r2))
        return q
    if nm == "vestido_corpo":
        PT.pinta(q, ruco, .16 * liso(.1, .8, r) * (y < CY))
        pe = np.exp(-(x / (1.3 if not F.leve else 3.5)) ** 2) * (y < CY) * liso(1170, 1190, z)      # abertura do peito, cosida
        q["cor"], q["h"] = q["cor"] * (1 - (.42 if not F.leve else .26) * pe)[:, None], q["h"] - .8 * pe
        return q
    if nm == "vestido_cintura":
        return q
    d, a = PT.bainha(F, lambda m: m[:, 2] < 150, (0, CY))
    d = np.minimum(d, 400)
    q = PT.beira(F, q, d, a, 14., "#8B7C67", 1.4, .55)
    # joelhos de quem reza no chão, e a coxa onde limpa as mãos
    jo = np.exp(-(((ax - 105) / 62) ** 2 + ((z - 500) / 80) ** 2)) * liso(CY - 60, CY - 160, y)
    q = PT.gasto(q, .30 * jo * liso(-.7, .6, r + .4 * r2), ruco, .90)
    # pó do caminho: sobe desigual, agarra-se à crista, e na aresta é lama seca
    ln = 105 + 44 * PT.ruido(np.c_[a, 0 * a], 150, 881, 3) + 14 * r2
    k = liso(ln, ln * .12, d) * (.66 + .26 * r + .22 * r2) * (1 + .25 * np.clip(f, -1, 1))
    q["cor"] = PT.mix(q["cor"], lin("#8F7D61"), np.clip(k, 0, .80))
    la_ = liso(26, 5, d + 9 * r2) * liso(-.6, .4, r)
    PT.pinta(q, "#5D4C38", .62 * la_)
    q["h"] = q["h"] + .4 * la_
    q["rug"] = q["rug"] + (.97 - q["rug"]) * np.clip(k, 0, 1)
    return q


# ==========================================================================
# Couro do cinto e dos sapatos
# ==========================================================================
def couro(F, nm):
    p = I["p"]["couro"]
    q = PT.couro(F, p, .60, tira=nm == "cinto" or nm[:4] == "tira")
    x, y, z = F.P.T
    r = PT.ruido(F.P, 24, 891, 3, texel=F.passo)
    if nm == "cinto":
        PT.pinta(q, p["quina"], .35 * liso(ZC - 30, ZC - 110, z) + .22 * liso(.1, .9, r))
        q["rug"] = q["rug"] - .08 * liso(.1, .9, r)
        return q
    if nm[:4] == "tira":
        return q
    y0 = y.min()
    bi = liso(y0 + 62, y0 + 6, y + 8 * r) * (z > 9)           # bico raspado até ao cru
    PT.pinta(q, "#8E6D52", .70 * bi * liso(-.8, .5, r))
    q["rug"] = q["rug"] + .10 * bi
    s = PT.g_(z, 8, 1.6 if not F.leve else 4) * (np.abs(F.N[:, 2]) < .8)
    q["cor"], q["h"] = q["cor"] * (1 - .5 * s)[:, None], q["h"] - .9 * s
    li_ = 30 + 9 * r + 4 * np.sin(y * .06)
    k = liso(li_, li_ * .25, z) * (.70 + .3 * r)
    PT.pinta(q, "#8F7D61", np.clip(k, 0, .78))
    PT.pinta(q, "#A8967A", .40 * np.exp(-((z - li_) / (2.6 if not F.leve else 5)) ** 2) * liso(-.5, .4, r))
    q["rug"] = np.clip(q["rug"] + .3 * np.clip(k, 0, 1), .4, .96)
    return q


# ==========================================================================
# Pele e pelo
# ==========================================================================
ROSTO = dict(olho=(29.5, 1487.), sobr=1502., boca=(24.5, 1425.5), nariz=1455., y_nariz=-172., frente=-95., x_orelha=70., labio=(3.0, 4.2), palpebra=6.2, cilio=4.0, cilio_b=4.6, fecha=.55,
             cor_labio="#93604F", corado="#A66A53", testa="#C6A084", frio="#8F6A5A", sol=.24)
PELE, SOL = "#B88F73", "#9A6E54"


def cabeca(F):
    import pecas as PE
    p = I["p"]["pele"]
    c = I["olho"]["olho_E"][0]
    M = dict(ROSTO, olho=(c[0] + .4, c[2] + .8), base=lin(PELE), queimado=lin(SOL))
    F.longe = .40 + .60 * F.longe                             # a sombra do véu é da luz da cena
    q = PT.rosto(F, M)
    x, y, z = F.P.T
    ax, g = np.abs(x), PT.g_
    n = PT.ruido(F.P, 24, 901, 3, texel=F.passo)
    fr = liso(-95, -122, y)
    xo, zo = M["olho"]
    w = 1. if not F.leve else 2.1
    PT.pinta(q, p["olheira"], .55 * g(z - .10 * (ax - xo), zo - 14, 6.5) * g(ax, xo - 2, 15) * fr)
    PT.manchas_de_idade(F, q, .55 * liso(38, 55, ax) * liso(1430, 1455, z) * liso(0, -40, y), "#8E6248", 15., 905)
    L = .7 * sum(g(z - .03 * ax, zz + 1.2 * np.sin(x * .09 + zz), .85 * w) for zz in (1516, 1524)) * liso(42, 22, ax) * fr
    L = L + .6 * g(ax, 6 + .05 * (z - 1500), .9 * w) * g(z, 1500, 7) * fr
    L = L + .8 * sum(g(z, zo + dz + (ax - xo - 16) * dz * .12, .75 * w) for dz in (-6, -1.5, 3)) * liso(xo + 16, xo + 19, ax) * liso(xo + 33, xo + 24, ax)
    L = L + 1. * g(ax - 18 - .42 * (1454 - z), 0, 1.7 * w) * liso(1412, 1424, z) * liso(1460, 1448, z) * fr
    L = L + .7 * g(ax - 26 - .10 * (1420 - z), 0, 1.5 * w) * liso(1396, 1404, z) * liso(1423, 1416, z) * fr * np.where(x > 0, 1.25, .8)      # canto que cai, mais o esquerdo
    if not F.leve:                                            # boca seca de cantar
        L = L + .4 * sum(g(x, xx, .7) for xx in (-13, -7, -1, 5, 11)) * g(z, 1433, 3.) * liso(-140, -155, y)
    L = np.clip(L, 0, 1.3)
    q["cor"], q["h"] = q["cor"] * (1 - .19 * L)[:, None], q["h"] - .36 * L
    PT.boca_entreaberta(F, q, M, "#8E5A4B")
    u = np.clip((ax - 12.5) / 37.5, 0, 1)
    zs = 1502 + 2.2 * np.sin(np.pi * (.10 + .75 * u)) - 3 * u
    fio = PT.ruido(np.c_[ax - .9 * (z - zs), z + .5 * ax], 1.6 * (2 if F.leve else 1), 906, 1, (1, 4))
    PT.pinta(q, "#55483E", .52 * np.exp(-((z - zs) / 3.6) ** 2) * liso(9, 16, ax) * liso(54, 46, ax) * fr * np.clip(.62 + .6 * fio, 0, 1))
    f = PT.ruido(np.c_[np.where(ax > 55, y + .4 * z, x), z], 2., 12, 2, (1, 5))
    PT.pinta(q, lin(I["p"]["cabelo"]["raiz"]), .85 * liso(-3.5, 3.5, PE.borda_cabelo(F.P.astype(float) / 1000) * 1000 + 3.2 * f))
    return q


def cabelo(F, nm):
    """Risca ao meio; o fio sai dela, cobre a têmpora e corre para trás. Um em três é cinza."""
    p = I["p"]["cabelo"]
    if nm == "sobrancelha":
        q = PT.sobrancelha(F, p)
        q["cor"] = q["cor"] * [.80, .72, .64]
        return q
    x, y, z = F.P.T
    ax = np.abs(x)
    s = z + .55 * np.minimum(ax, 70) - .80 * (y + 100)
    k = 1. if not F.leve else 3.2
    s = s + 1.2 * PT.ruido(np.c_[s, ax - y], 30, 911, 1, (1, 2))
    X = np.c_[s, ax * 1.0 - y]
    f1, f2, f3 = PT.ruido(X, 1.7 * k, 912, 1, (1, 40)), PT.ruido(X, 4.2 * k, 913, 1, (1, 28)), PT.ruido(X, 12, 914, 2, (1, 9))
    f = .45 * f1 + .45 * f2 + .35 * f3
    b, pt, rz = (lin(a) for a in ("#62574D", "#9A8F84", "#352D26"))
    cor = PT.mix(np.broadcast_to(rz, (len(F), 3)), b, liso(-.85, .05, f))
    cor = PT.mix(cor, pt, .75 * liso(.10, .55, PT.ruido(X, 2.4 * k, 915, 1, (1, 60))) * liso(-.8, .3, f))
    ri = np.exp(-((x - 1) / (2.2 if not F.leve else 4)) ** 2) * (y < -85)
    cor = PT.mix(cor, lin("#8E6F5C"), .55 * ri)               # o couro cabeludo na risca
    ao = .45 * F.perto + .55 * F.longe
    cor = PT.mix(cor, rz * .5, np.clip(1 - ao, 0, 1) ** 1.2 * .6)
    return PT.saida(cor, np.clip(.72 - .10 * liso(.1, .9, f), .5, .85), .35 * f1 + .6 * f2 + .6 * f3 - .8 * ri)


def mao(F, nm):
    p = I["p"]["pele"]
    J = I["junta"]
    q = PT.mao(F, J, I["ponta"], lin(PELE), lin(SOL), .26, homem=False, unha="#C4A48E", sujo="#5A4032")
    del p
    P = F.P * np.where(F.x[:, None] < 0, [-1, 1, 1], [1, 1, 1])
    dor = liso(-.1, .4, F.N[:, 2])
    pu = np.array(J["LeftHand"])
    n = PT.ruido(F.P, 9, 921, 2, texel=F.passo)
    # veia nas costas da mão: magra, 48 anos
    for a, b_ in (("Index", "Middle"), ("Ring", "Pinky")):
        fim = (np.array(J[f"LeftHand{a}1"]) + np.array(J[f"LeftHand{b_}1"])) / 2
        ei = fim - pu
        t = np.clip(((P - pu) @ ei) / (ei @ ei), 0, 1)
        d = np.linalg.norm((P - pu - t[:, None] * ei)[:, :2] + np.c_[0 * t, 3.5 * np.sin(t * 8 + len(a))], axis=1)
        ve = np.exp(-(d / (1.8 if not F.leve else 3.5)) ** 2) * dor * liso(.08, .3, t) * liso(.98, .75, t)
        PT.pinta(q, "#7F6A62", .30 * ve)
        q["h"] = q["h"] + .45 * ve
    # pingo de cera nos dedos da mão da vela
    if nm == "mao_E":
        for k_, o, r in (("LeftHandMiddle1", (6, -4, 6), 5.), ("LeftHandRing1", (-12, 2, 8), 4.), ("LeftHandIndex2", (4, 2, 6), 3.2)):
            e = np.linalg.norm((P - np.array(J[k_]) - o) * [1, 1.5, .8], axis=1) / r + .10 * n
            m = liso(1.05, .8, e) * dor
            PT.pinta(q, "#DFCB95", .92 * m)
            q["h"], q["rug"] = q["h"] + .8 * m, q["rug"] * (1 - m) + .38 * m
    return q


# ==========================================================================
def peca(nm, F):
    if nm in VEU:
        return veu(F, nm)
    if nm[:7] == "vestido" or nm[:5] == "manga" or nm in ("gola", "saia_avesso", "meia_E", "meia_D"):
        return vestido(F, nm)
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        c, r = I["olho"][nm]
        q = PT.olho(F, np.array(c) - [0, 0, .5], r, "#5A483A", (-.27, .20))
        q["cor"] = q["cor"] * .80                             # à sombra do véu
        return q
    if nm[:3] == "mao":
        return mao(F, nm)
    if nm in ("cabelo", "sobrancelha"):
        return cabelo(F, nm)
    if nm == "cinto" or nm[:6] == "sapato" or nm[:4] == "tira":
        return couro(F, nm)
    if nm == "forro":
        return forro(F, np.array(F.nomes)[F.sup])
    raise ValueError(f"peça sem material: {nm}")


def forro(F, s):
    """Verso das faces: o mesmo pano, na sombra."""
    q = PT.saida(F.cv * .8, .95)
    for x in np.unique(s):
        k = s == x
        G = F.so(k)
        G.leve = True
        f = np.full(len(G), -.35, np.float32)
        b = x.split("__")[0]
        if b == "burel":
            r = la(G, f, True)
        elif b == "linho":
            r = PT.linho(G, *(lin(LINHO["avesso"]) * a for a in (.95, .5, 1.2)), f)
        else:
            continue
        for a in q:
            q[a][k] = r[a]
    return q


# ==========================================================================
# Vela, prato, tabuinhas e matraca: a pintura é a de Props; aqui entram a sombra do sítio e o que faltava de matéria
# ==========================================================================
SIMPLES = dict(escada=[(-7, 7, 7, 7), (-7, -7, 7, -7)], garfo=[(-6, -9, 6, 9)], roda=[(-3, 0, 3, 0)], riscos=[(-5.5, -9, -5.5, 9), (5.5, -9, 5.5, 9)], casa=[(-7, -8, 0, 8), (7, -8, 0, 8)],
               lua=[(5, 9, -5, 0), (-5, 0, 5, -9)], seta=[(0, -10, 0, 10)], xis=[(-7, -9, 7, 9), (-7, 9, 7, -9)], pente=[(-8, 0, 8, 0)])


def prop(nm, F, c):
    import props as PR
    velha = PR.marca
    if nm == "colar" and F.leve:                              # a tabuinha tem 5 por 10 pontos: cada marca fica em um ou dois traços que cabem neles
        PR.marca = lambda n, x, z: PR._traco(x, z, *SIMPLES[n])
    try:
        cor, rug, met, h = getattr(PR, "pintor_" + nm)(c)
    finally:
        PR.marca = velha
    q = PT.saida(cor, rug, h, met)
    if nm == "chama":                                         # não recebe luz, dá: base preta e a cor na emissão
        q["emi"] = q["cor"].copy()
        q["cor"] = q["cor"] * 0
        q["rug"][:] = 1.
        return q
    ao = .4 * F.perto + .6 * F.longe
    q["cor"] = PT.mix(q["cor"], q["cor"] * .42, np.clip(1 - ao, 0, 1) * .6)
    return q
