"""Encaixe `peito`: peito, costas, costelas, correias, gorjal, nuca de baixo, ombreiras, malha das axilas e manta."""
import math

import numpy as np

import cavaleiro as X
import panos as T
import pecas as P
import sem_cavalo_b as S
from armadura import tronco
from campo import gauss, liso, smax
from chapas import Malha, anel, faixa, limpa, reparte, soma, vara
from comum import A3, Parte, assenta, do_corpo, forro, giro, tira, um, unit, vs
from esqueleto import OMBRO_BAIXO, OMBRO_CIMA
from ferragem import vinco
from forja import chapa, forma, revolto

E1 = "peito"
_Q = S.quilha


# --------------------------------------------------------------------------
# Tronco
# --------------------------------------------------------------------------
def quilha(z):
    """A do conceito, mais funda na boca do estômago."""
    return _Q(z) * (1 + .38 * gauss(z - 1270, 110))


def _barriga(k):
    """`barriga_b` do conceito, com a mesma quilha."""
    a, b = ((1140, 1236), (1082, 1172))[k]
    return chapa(tronco(), lambda q: smax(np.abs(q.b) - 286, np.maximum(a - 30 * np.clip(1 - np.abs(q.b) / 170, 0, 1) - q.z, q.z - b), 14), sobe=(7, vs(1, -4))[k], esp=6, rolo=6.5, chanfro=16, cai=5, extra=lambda q: quilha(q.z) * vinco(q.b, 205, 1.0) ** 1.35, sem=k)


def _peito():
    """`peito_b` do conceito com o decote 60 mm mais baixo e as alças mais curtas, para a queixada passar por cima."""
    c = tronco()
    dec = [(116, 1526), (90, 1504), (48, 1488), (0, 1482), (-48, 1488), (-90, 1504), (-116, 1526)]
    pol = [(-250, 1230), (-120, 1196), (0, 1168), (120, 1196), (250, 1230), (292, 1330), (284, 1392), (228, 1470), (206, 1504), (184, 1534)] + dec + [(-184, 1534), (-206, 1504), (-228, 1470), (-284, 1392), (-292, 1330)]
    return chapa(c, lambda q: forma(q.b, q.z, pol, 12), sobe=14, esp=8, rolo=9, chanfro=24, cai=6, extra=lambda q: quilha(q.z) * vinco(q.b, 205, 1.0) ** 1.35, mossas=[((96, -225, 1455), (62, 60, 46), 7)])


def gorjal_de_baixo():
    """`gorjal(0)` do conceito, mais baixo, sobretudo à frente: a queixada passa-lhe por cima."""
    c = revolto([(1440, 0, -26, 206, 140, 124), (1520, 0, -26, 182, 124, 122), (1536, 0, -26, 172, 118, 120), (1572, 0, -34, 120, 100, 102), (1612, 0, -42, 102, 94, 98)], passo=2.2)
    return chapa(c, lambda q: np.maximum(1478 - 26 * np.clip(1 - np.abs(q.b) / 90, 0, 1) - q.z, q.z - 1580 + 52 * liso(10, -100, q.y) + 10 * liso(-20, 60, q.y)), sobe=4, esp=6, rolo=7, chanfro=16, cai=5, extra=lambda q: vinco(q.b, 100, 13))


def gorjal_de_cima():
    """`gorjal(1)` do conceito, 25 mm mais justo e mais baixo à frente, onde a queixada desce."""
    c = revolto([(1536, 0, -26, 160, 106, 114), (1580, 0, -34, 100, 84, 94), (1624, 0, -42, 81, 76, 88), (1676, 0, -48, 82, 78, 92)], passo=2.2)
    f, q = chapa(c, lambda q: np.maximum(1588 - 26 * np.clip(1 - np.abs(q.b) / 90, 0, 1) - q.z, q.z - 1640 + 22 * liso(30, -110, q.y)), sobe=-4, esp=6, rolo=7, chanfro=16, cai=5, extra=lambda q: vinco(q.b, 100, 13))
    return f, q


def tronco_de_ferro(e):
    r = um(e, "peito", E1, "ferro", limpa(_peito, n=vs(28, 17), miolo=vs(38, 11), aros=vs(4, 1), quilha=vs(7, 4)), "Spine2")
    r += um(e, "costas", E1, "ferro", limpa(P.costas1, n=vs(18, 11), miolo=vs(16, 5), aros=vs(2, 1), buraco=vs(12, 8)), "Spine2")
    for k, cor, osso in ((0, "ferro", "Spine2"), (1, "ferro_pardo", "Spine1")):
        M = limpa(_barriga, k, n=vs(16, 9), miolo=vs(8, 2), aros=vs(2, 1), quilha=2)
        w = np.interp(M.V[:, 2], ([1105, 1200], [1100, 1172])[k], ([.35, 1], [0, .7])[k])   # a borda de baixo fica com o cinto quando o tronco roda
        r += um(e, f"barriga_{k}", E1, cor, M, osso, W={osso: w, "Hips": 1 - w})
        v = r[-1].V                                                   # sob o cinto a chapa recolhe: ao dobrar o tronco cortava-o junto à fivela
        d = v[:, :2] - [0, -.03]
        v[:, :2] -= d / np.linalg.norm(d, axis=1, keepdims=True) * (.014 * liso(1.285, 1.235, v[:, 2]) * liso(.02, -.06, v[:, 1]))[:, None]
    r += um(e, "gorjal_0", E1, "ferro_pardo", anel(gorjal_de_baixo, colunas=vs(14, 10), linhas=0, aros=vs(2, 1), cima=vs(True, False)), "Spine2")
    r += um(e, "gorjal_1", E1, "ferro", anel(gorjal_de_cima, colunas=vs(14, 10), linhas=0, aros=vs(3, 1)), "Neck")
    for k in (3, 4):
        r += um(e, f"nuca_{k}", E1, "ferro", faixa(P.nuca1, k, colunas=6) if vs(0, 1) else limpa(P.nuca1, k, n=11, miolo=5), "Spine2")
    return r


# --------------------------------------------------------------------------
# Costelas
# --------------------------------------------------------------------------
def linha(k, lado):
    """`costela_linha` do conceito por cima da quilha nova."""
    antes = S.quilha
    S.quilha = quilha_c
    try:
        return S.costela_linha(k, lado)
    finally:
        S.quilha = antes


def quilha_c(z, _f=S.quilha):
    return _f(z) * (1 + .38 * float(gauss(np.asarray(z, float) - 1270, 110)))


def costela(k, lado):
    """Lâmina de osso em loft: quina no costado, face de dentro lisa, garra na ponta."""
    pts = linha(k, lado)
    quebra = (k, lado) == (2, -1)
    t = np.linspace(0, 1, len(pts))
    if quebra:
        larg = np.interp(t, [0, .06, .30, .8, 1], [16, 21, 19, 22, 22])
    else:
        larg = np.interp(t, [0, .06, .30, .62, .84, .95, 1], [16, 21, 19, 24, 20, 12, 2.0]) * (1 - .045 * k)
    gr = np.interp(t, [0, .1, .5, .88, 1], [10, 8, 7, 6, 2])
    rg = np.random.default_rng(10 * k + lado + 1)
    q = np.array([0, .05, .14, .24, .34, .45, .56, .66, .77, .87, .94, 1])
    if quebra:
        q = np.array([0, .06, .17, .30, .43, .56, .69, .80, .88, 1]) if vs(1, 0) else np.array([0, .10, .30, .50, .69, .86, 1])
    elif vs(0, 1):
        q = np.array([0, .10, .26, .42, .58, .72, .87, 1])
    C = reparte(np.c_[pts, larg, gr], q)
    sec = np.array([(-1, -.35), (-.42, .95), (.48, .80), (1, -.35), (0, -1.0)])
    if vs(0, 1):
        sec = np.array([(-1, -.45), (-.15, .95), (1, -.45)])
    G = np.array([sec * [a * (1 + rg.uniform(-.07, .07)), b] - [0, 0] for a, b in C[:, 6:8]])
    M = vara(C[:, :3] + rg.normal(0, .9, (len(C), 3)), C[:, 3:6], G)
    if quebra:                                                       # a ponta partida: farpas desiguais
        tg = unit(C[-1, :3] - C[-2, :3])
        n = len(C)
        p = len(sec)
        M.V[(n - 1) * p:n * p] += tg * np.array([16, -12, 9, -20, 2])[:p, None]
        M.V[-1] -= tg * 22
    return M


def costela_fina(k, lado):
    """`costela_b` do conceito por cima da quilha nova: distância (mm) à lâmina de osso, com o veio e a ponta partida."""
    from scipy.spatial import cKDTree
    from campo import ruido, v3
    pts = linha(k, lado)
    quebra = (k, lado) == (2, -1)
    t = np.linspace(0, 1, len(pts))
    larg = np.interp(t, [0, .06, .30, .8, 1], [16, 21, 19, 22, 22]) if quebra else np.interp(t, [0, .06, .30, .62, .84, .95, 1], [16, 21, 19, 24, 20, 12, 3.0]) * (1 - .045 * k)
    gr = np.interp(t, [0, .1, .5, .88, 1], [10, 8, 7, 6, 3])
    Tg = unit(np.gradient(pts[:, :3], axis=0))
    N = unit(pts[:, 3:] - Tg * (Tg * pts[:, 3:]).sum(1, keepdims=True))
    f_ = np.linspace(0, len(pts) - 1, 520)
    cf, Tf, Nf, Bf = (np.stack([np.interp(f_, np.arange(len(pts)), Y[:, q]) for q in range(3)], 1) for Y in (pts[:, :3], Tg, N, np.cross(Tg, N)))
    lf, gf = np.interp(f_, np.arange(len(pts)), larg), np.interp(f_, np.arange(len(pts)), gr)
    arv = cKDTree(cf)

    def f(P_):
        i = arv.query(P_, workers=3)[1]
        d = P_ - cf[i]
        x, y, w = (d * Bf[i]).sum(1), (d * Nf[i]).sum(1), (d * Tf[i]).sum(1)
        q = np.clip(x / lf[i], -1.4, 1.4)
        y = y + 4 * q ** 2 - 2.6 * gauss(q + .4, .28)
        r = (np.abs(x / lf[i]) ** 2.3 + np.abs(y / gf[i]) ** 2.3 + np.abs(w / 10) ** 2.3 + 1e-9) ** (1 / 2.3)
        s = (r - 1) * np.minimum(np.minimum(gf[i], lf[i]), 8)
        if quebra:
            s = smax(s, (P_ - v3(cf[-1])) @ v3(Tf[-1]) + 8 + 12 * ruido(P_, 11, 5), 1.2)
        return (s + .6 * ruido(P_, 46, 3) + .25 * ruido(P_, 12, 6)).astype(np.float32)
    return f


def costelas(e):
    r = []
    for k in range(5):
        for l in (-1, 1):
            r += um(e, f"costela_{k}_{'E' if l > 0 else 'D'}", E1, "osso", costela(k, l).marca("costela", k, l), "Spine2", quina=75)
    return r


def correias(e):
    out, gr = [], []
    c = tronco()
    for lado in (-1, 1):
        def ci(x, z, s):
            q = c.perto((lado * x, -200, z))
            return q[0] + q[1] * s
        cam = [ci(150, 1500, 26)]
        for k in range(5):
            pts = linha(k, lado)
            j = S._cruza(pts, 148 - 3 * k)
            if j is None:
                continue
            p, n = pts[j, :3], unit(pts[j, 3:])
            cam += [p + n * 13 + [0, 0, 15], p + n * 13 - [0, 0, 15]]
            tg = unit(pts[j + 1, :3] - pts[j - 1, :3])
            if vs(0, 1):
                continue
            cz = np.cross(tg, n)
            C = np.array([p + cz * 25 - n * 8, p + cz * 20 + n * 14, p - cz * 20 + n * 14, p - cz * 25 - n * 8])
            gr.append(vara(C, np.array([cz + n, cz * .2 + n, -cz * .2 + n, -cz + n]), np.repeat([[(-4, -2), (0, 4), (4, -2)]], 4, 0), tampa=(False, False)))
        cam.append(ci(138, 1172, 18))
        ref = unit((lado * .45, -.9, 0))
        cam = np.array(cam)
        if vs(0, 1):                                                    # leve: fita lisa; os grampos ficam para a pintura
            out.append(tira(cam[[0] + list(range(1, len(cam) - 1, 2)) + [len(cam) - 1]] + ref * 3, np.repeat(ref[None], 2 + (len(cam) - 2 + 1) // 2, 0), 24, plana=True))
            continue
        N = np.repeat(ref[None], len(cam), 0)
        out.append(vara(cam, N, np.repeat([[(-11, -2.5), (0, 3.5), (11, -2.5)]], len(cam), 0)))
    return um(e, "correias_das_costelas", E1, "couro", soma(out), "Spine2") + (um(e, "grampos", E1, "ferro_pardo", soma(gr), "Spine2") if gr else [])


# --------------------------------------------------------------------------
# Ombreiras: modeladas como na imagem, giradas para a T-pose
# --------------------------------------------------------------------------
def levanta(e, M, lado, qual):
    """Do desenho (braço caído) para o descanso (braço em T)."""
    k, L = (1, "E") if lado == "Left" else (-1, "D")
    a, b = e.h0(f"sec_ombro_{L}1"), e.h0(f"sec_ombro_{L}2")
    R1, R2 = giro((0, 1, 0), -k * OMBRO_CIMA), giro((0, 1, 0), -k * OMBRO_BAIXO)
    if qual == 1:
        return Malha(a + (M.V - a) @ R1.T, M.F, None if M.N is None else M.N @ R1.T, de=M)
    b0 = a + R1.T @ (b - a)
    return Malha(b + (M.V - b0) @ R2.T, M.F, None if M.N is None else M.N @ R2.T, de=M)


def estreita(M, k=.93):
    """Encolhe a ombreira para dentro: os ombros voltam a 0,90-0,92."""
    M.V[:, 0] = np.where(M.V[:, 0] > 150, 150 + (M.V[:, 0] - 150) * k, M.V[:, 0])
    return M


def _garupa(k):
    """`garupa_b` do conceito com o canto de dentro, à frente, recuado: é por aí que passa o focinho quando ele vira a cabeça."""
    c = S.telhado(*S.GARUPA_B)
    a, b = ((14, 318), (276, 432))[k]
    ab = lambda q: np.abs(q.y + 14)  # noqa: E731
    bx = lambda q: b - .10 * ab(q) + 26 * gauss(ab(q) - 118, 46)  # noqa: E731
    lar = lambda q: np.where(q.y < -14, np.interp(q.a, [0, 60, 140, 250, 440], [58, 92, 168, 222, 208]), np.interp(q.a, [0, 120, 260, 440], [104, 206, 222, 208]))  # noqa: E731
    return chapa(c, lambda q: smax(ab(q) - lar(q), np.maximum(a - q.a, q.a - bx(q)), 26), sobe=(14, 2)[k], esp=8, rolo=10, chanfro=30, cai=8,
                 extra=lambda q: (12 * gauss(q.y + 14, 11) + 9 * gauss(ab(q) - 10 - .42 * q.a, 13) * liso(60, 130, q.a)) * (1 if k == 0 else .6), mossas=[((352, 118, 1590), (74, 70, 66), 16)] if k == 0 else (), sem=k)


def _casco(k):
    """`casco_b` do conceito, com o mesmo recuo."""
    c = S.telhado(*S.CASCO_B)
    a, b = ((14, 158), (112, 246), (200, 330), (284, 420))[k]
    ab = lambda q: np.abs(q.y + 14)  # noqa: E731
    lar = lambda q: np.where(q.y < -14, np.interp(q.a, [0, 60, 140, 220, 420], [54, 84, 146, 178, 122]), np.interp(q.a, [0, 110, 220, 420], [92, 166, 178, 122]))  # noqa: E731
    return chapa(c, lambda q: smax(ab(q) - lar(q), np.maximum(a - q.a, q.a + .24 * ab(q) - b), 20), sobe=(24, 16, 8, 0)[k], esp=7, rolo=8.5, chanfro=24, cai=7, extra=lambda q: 9 * gauss(q.y + 14, 10), sem=k)


def ombreiras(e):
    r = []
    for k in (0, 1):
        M = estreita(limpa(_garupa, k, n=vs((30, 26), (17, 14))[k], miolo=vs((34, 20), (12, 6))[k], aros=vs((4, 3), (2, 1))[k], quilha=vs((6, 4), (4, 3))[k]))
        M = levanta(e, assenta(e, M, "Spine2"), "Left", k + 1)
        r.append(Parte(f"ombreira_esquerda_{k}", E1, ("ferro", "ferro_pardo")[k], M, {f"sec_ombro_E{k + 1}": 1}))
    for k in range(4):
        M = estreita(limpa(_casco, k, n=vs((18, 17, 17, 19), (11, 10, 10, 12))[k], miolo=vs((12, 8, 8, 12), (4, 3, 3, 4))[k], aros=vs(3, 1), quilha=vs((4, 3, 3, 4), (3, 3, 3, 3))[k])).espelho()
        q = 1 if k < 2 else 2
        M = levanta(e, assenta(e, M, "Spine2"), "Right", q)
        r.append(Parte(f"ombreira_direita_{k}", E1, "ferro_pardo" if k == 1 else "ferro", M, {f"sec_ombro_D{q}": 1}))
    return r


def axilas(e):
    r = []
    for l, k in (("Left", 1), ("Right", -1)):
        M = forro(e, lambda V: (V[:, 0] * k > .12) & (V[:, 0] * k < .385) & (V[:, 2] > 1.42), vs(170, 60), .006)
        r.append(Parte("malha_da_axila_" + ("E" if k > 0 else "D"), E1, "malha", M, do_corpo(e, M.V, ossos=["Spine2", l + "Shoulder", l + "Arm"]), quina=80))
    return r


# --------------------------------------------------------------------------
# Manta
# --------------------------------------------------------------------------
def _corte_da_manta(leve=None):
    """corte(u, v) da manta: contorno, buraco e rasgos, em metros de pano. A pintura usa a mesma linha."""
    v = vs if leve is None else (lambda a, b: b if leve else a)
    alto = 1.26
    abre = .50
    w_ = lambda q: .330 * (1 + 1.10 * q / alto)  # noqa: E731
    cont = [(-.336, .060), (-.318, .014), (-.270, -.05), (.270, -.05), (.318, .014), (.336, .060), (w_(.5) * .985, .5), (w_(1.0) * .985, 1.0), (w_(1.1) * .95, 1.15), (.57, 1.10), (.47, 1.22), (.35, 1.13), (.28, 1.21), (.19, 1.22), (.13, 1.12), (.06, 1.19), (0, 1.20),
            (-.05, 1.08), (-.12, 1.20), (-.21, 1.15), (-.27, 1.02), (-.33, 1.17), (-.46, 1.23), (-.56, 1.12), (-w_(1.1) * .96, 1.19), (-w_(1.0) * .985, 1.0), (-w_(.5) * .985, .5)]
    corte = T.recorte(cont, [X.circulo(-.066, .205, .118, 3, .09)], [v([(0, abre - .02, .000), (.003, abre + .16, .011), (.000, .9, .020), (.004, 1.3, .040)], [(0, abre - .02, .000), (0, 1.3, .050)]), *v([[(.30, .58, .001), (.292, .82, .010), (.315, .98, .018), (.305, 1.25, .028)]], []), *v([[(-.36, .90, .001), (-.352, 1.25, .022)]], [])], ruga=.006, sem=1)
    return corte


def beira_da_manta(u, v, leve):
    """Distância (m) de cada ponto do pano à beira mais perto."""
    return np.maximum(_corte_da_manta(leve)(np.asarray(u, float), np.asarray(v, float)), 0)


def manta(e, pontos, n_fora=100, passo=.060, furo=14):
    """Folha simples pendurada das espáduas, em descanso: cai a direito do que mais sai nas costas, com pregas que nascem
    presas em cima e abrem para baixo, em duas abas. O vento e o andar ficam para os ossos `sec_manta_*`."""
    from chapas import _contornos, _area, reduz
    from mathutils.geometry import delaunay_2d_cdt
    from scipy import ndimage as ndi
    R, t, h = e.d.quadro("Spine2")
    m, n, alto = 64, 84, 1.26
    v, s = np.linspace(0, alto, m), np.linspace(-1, 1, n)
    U, G = np.empty((m, n, 2)), np.empty((m, n, 3))
    # o que mais sai nas costas, por fiada e coluna
    X_ = .290 * s
    costas = np.full((m, n), -1.0)
    z0 = (np.array([0, 0, 1.505]) - h) @ R.T + t
    for i, d in enumerate(v):
        z = z0[2] - d
        q = pontos[np.abs(pontos[:, 2] - z) < .022]
        for j in range(n):
            p = q[np.abs(q[:, 0] - X_[j]) < .035]
            costas[i, j] = p[:, 1].max() if len(p) else -1
    sai = np.maximum.accumulate(costas, 0)                            # pano pendurado: não volta para dentro
    sai = np.where(sai < 0, .02, sai)
    sai = ndi.gaussian_filter(np.maximum(sai, sai.max(1, keepdims=True) - .10 * np.abs(s) ** 2.2), (5, 4), mode="nearest")
    rg = np.random.default_rng(2)
    fase = 9.4 * np.pi * (s * .5 + .035 * np.sin(4.3 * s + 1) + .02 * np.sin(11 * s))
    amp = .75 + .45 * np.sin(3.1 * s + .6)
    for i, d in enumerate(v):
        k = d / alto
        aba = np.sign(s) * liso(.45, 1.2, d)
        torto = .35 * k * np.sin(2.2 * s + 3 * k)
        f = np.cos(fase + torto)
        f = np.sign(f) * np.abs(f) ** .8
        G[i, :, 0] = .290 * (1 + .16 * k) * s + .022 * aba + .012 * k * np.sin(fase * 1.0 + 1.2)
        G[i, :, 1] = sai[i] + .016 + .012 * liso(.35, .60, d) + .030 * k + (.011 + .050 * k ** .8) * amp * f + .012 * k * np.sin(7 * k + 2 * s)
        G[i, :, 2] = z0[2] - d + .030 * np.abs(s) ** 3 * liso(.35, 0, d)
        U[i] = np.stack([.330 * (1 + 1.10 * k) * s, np.full(n, d)], 1)
    G[..., 1] += .018 * np.exp(-((v[:, None] - .10) / .10) ** 2) * np.abs(s)[None] ** 3
    del rg
    corte = _corte_da_manta()
    # tudo em coordenadas do pano (u, v), numa grade fina
    g = 6
    ii, jj = np.meshgrid(np.linspace(0, m - 1, (m - 1) * g + 1), np.linspace(0, n - 1, (n - 1) * g + 1), indexing="ij")
    amp = lambda Z: ndi.map_coordinates(Z, [ii, jj], order=1)  # noqa: E731
    u, w = amp(U[..., 0]), amp(U[..., 1])
    D = -corte(u.ravel(), w.ravel()).reshape(u.shape)
    pos = lambda ij: np.stack([ndi.map_coordinates(G[..., k], np.asarray(ij).T / g, order=1, mode="nearest") for k in range(3)], -1)  # noqa: E731
    tela = lambda ij: np.stack([ndi.map_coordinates(U[..., k], np.asarray(ij).T / g, order=1, mode="nearest") for k in range(2)], -1)  # noqa: E731
    cs = _contornos(D * 100)
    ar = np.array([abs(_area(tela(c))) for c in cs])
    P_, lig, k0 = [], [], 0
    for c, a in zip(cs, ar):
        if a < vs(.002, .012):
            continue
        i = reduz(pos(c) * 1000, n_fora if a == ar.max() else furo)
        P_.append(c[i])
        q = len(i)
        lig += [(k0 + x, k0 + (x + 1) % q) for x in range(q)]
        k0 += q
    # miolo: fiadas desencontradas
    uu = tela(np.vstack(P_))
    linhas = np.arange(.04, 1.24, passo)
    am = []
    for a, d in enumerate(linhas):
        for b in np.arange(-.75, .75, passo * .92):
            am.append((b + (a % 2) * passo * .46, d))
    am = np.array(am)
    ij = np.stack([am[:, 1] / alto * (m - 1) * g, (am[:, 0] / (.330 * (1 + 1.10 * am[:, 1] / alto)) + 1) / 2 * (n - 1) * g], 1)
    ok = (ij >= 0).all(1) & (ij[:, 0] <= (m - 1) * g) & (ij[:, 1] <= (n - 1) * g)
    ij, am = ij[ok], am[ok]
    dd = ndi.map_coordinates(D, ij.T, order=1, mode="nearest")
    from scipy.spatial import cKDTree
    ij = ij[(dd < -.015) & (cKDTree(uu).query(am)[0] > passo * .45)]
    T_ij = np.vstack(P_ + [ij])
    UV = tela(T_ij)
    r = delaunay_2d_cdt([tuple(p) for p in UV * 1000], lig, [], 1, 1e-3)
    F = np.array([[r[3][x][0] if r[3][x] else -1 for x in f] for f in r[2]])
    F = F[(F >= 0).all(1)]
    ce = UV[F].mean(1)
    cij = np.stack([ce[:, 1] / alto * (m - 1) * g, (ce[:, 0] / (.330 * (1 + 1.10 * ce[:, 1] / alto)) + 1) / 2 * (n - 1) * g], 1)
    F = F[ndi.map_coordinates(D, cij.T, order=1, mode="nearest") < .002]
    V = pos(T_ij)
    cr = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    F[cr[:, 1] < 0] = F[cr[:, 1] < 0][:, ::-1]                       # avesso para as costas do homem
    z, x = V[:, 2], V[:, 0]
    a = liso(1.60, 1.42, z)                                            # do ombro para sec_manta_1
    q = np.hypot((V[:, 0] + .06) / .15, (z - 1.41) / .16)
    a = np.where(q < 1, np.maximum(a, .0), a)
    lado = (UV[:, 0] > 0) * 1.0
    b, c = liso(1.14, .98, z), liso(.80, .64, z)
    W = {"Spine2": 1 - a, "sec_manta_1": a * (1 - b)}
    for L, k in (("E", lado), ("D", 1 - lado)):
        W[f"sec_manta_{L}1"], W[f"sec_manta_{L}2"] = a * b * (1 - c) * k, a * b * c * k
    # o buraco acompanha a brasa: peso igual à volta
    perto = liso(1.45, 1.0, q)
    med = {o: float(np.average(w, weights=(q > .75) * (q < 1.3) + 1e-9)) for o, w in W.items()}
    W = {o: w * (1 - perto) + med[o] * perto for o, w in W.items()}
    gv, gf = _grade(G)
    return Parte("manta", E1, "manta", Malha(V, F, S=V * 1000, campo=("malha", gv * 1000, gf), T=UV[F] * [1, -1]), W, quina=180)


def _grade(G):
    """Grade m x n -> vértices e triângulos."""
    m, n = G.shape[:2]
    i, j = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing="ij")
    a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
    return G.reshape(-1, 3), np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])


def malha_da_cintura(e):
    """Tubo de malha entre a barriga de ferro e o cinto: fecha o vão quando o tronco dobra."""
    c = tronco()
    n = c.g.shape[1]
    p, fi = vs(14, 10), vs((0, 1, 2, 3), (0, 2, 3))
    co = np.linspace(0, n - 1, p, endpoint=False).astype(int)
    G = np.array([c.g[int(np.argmin(np.abs(c.g[:, 0, 2] - z)))][co] + c.gN[int(np.argmin(np.abs(c.g[:, 0, 2] - z)))][co] * f for z, f in [((1085, -2), (1150, -4), (1215, -6), (1290, -10))[x] for x in fi]])
    F = []
    for i in range(len(fi) - 1):
        for j in range(p):
            a, b, d, f = i * p + j, i * p + (j + 1) % p, (i + 1) * p + (j + 1) % p, (i + 1) * p + j
            F += [(a, b, d), (a, d, f)] if (i + j) % 2 else [(a, b, f), (b, d, f)]
    M = Malha(G.reshape(-1, 3), F)
    cr = np.cross(M.V[M.F[:, 1]] - M.V[M.F[:, 0]], M.V[M.F[:, 2]] - M.V[M.F[:, 0]])
    if (cr * (M.V[M.F].mean(1) - [0, -20, 1180])).sum() < 0:
        M.F = M.F[:, ::-1]
    M = assenta(e, M, "Spine1")
    k = np.repeat(fi, p)
    W = {"Hips": np.array([1, .5, 0, 0])[k], "Spine1": np.array([0, .5, .8, .2])[k], "Spine2": np.array([0, 0, .2, .8])[k]}
    return [Parte("malha_da_cintura", E1, "malha", M, W, quina=80)]


def peito(e):
    return malha_da_cintura(e) + tronco_de_ferro(e) + costelas(e) + correias(e) + ombreiras(e) + axilas(e)
