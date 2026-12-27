"""Proposta 1, segunda volta (1b): O Cavaleiro sem Cavalo com ferragem de forja, caixa de costelas a sério e crânio-viseira.

    LACAIO_CACHE=<pasta> python3 sem_cavalo_b.py --trab <pasta de trabalho> [--so grande costas jogo closes prancha]

FORJA_VOXEL=1.6 dá um rascunho. Grava `proposta_1b.png` e `proposta_1b_detalhes.jpg`; não toca nas outras imagens.
"""
import math
import pathlib
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import cavalo as K  # noqa: E402
import campo as C  # noqa: E402
import cavaleiro as X  # noqa: E402
import corpo as Q  # noqa: E402
import ferragem as Fe  # noqa: E402
import figura as G  # noqa: E402
import panos as T  # noqa: E402
import pecas as P  # noqa: E402
from armadura import tronco  # noqa: E402
from campo import curva, gauss, haste, liso, ruido, smax, v3  # noqa: E402,F401
from cavalo import unit  # noqa: E402
from corpo import giro  # noqa: E402
from ferragem import vinco  # noqa: E402
from forja import Carta, chapa, fivela, forma, junta, peca, rebite, revolto, tubo  # noqa: E402

A3 = lambda *p: np.array(p, float)  # noqa: E731
ESCALA = 1.32                                                         # crânio, 18% maior do que na primeira volta


# --------------------------------------------------------------------------
# Tronco: peito em quilha, gorjal
# --------------------------------------------------------------------------
QUILHA = [(1080, 12), (1190, 40), (1290, 58), (1400, 52), (1500, 28), (1580, 4)]


def quilha(z):
    return PchipInterpolator([q[0] for q in QUILHA], [q[1] for q in QUILHA])(np.clip(z, 1080, 1580)).astype(np.float32)


@peca
def peito_b():
    """Uma chapa só, em quilha, que sai para a frente na boca do estômago. Sem músculo nenhum."""
    c = tronco()
    pol = [(-250, 1230), (-120, 1196), (0, 1168), (120, 1196), (250, 1230), (292, 1330), (284, 1392), (228, 1470), (198, 1560), (170, 1620)] + [(x, z) for x, z in P.PESCOCO[::-1]] + [(-170, 1620), (-198, 1560), (-228, 1470), (-284, 1392), (-292, 1330)]
    f, q = chapa(c, lambda q: forma(q.b, q.z, pol, 12), sobe=14, esp=8, rolo=9, chanfro=24, cai=6, extra=lambda q: quilha(q.z) * vinco(q.b, 205, 1.0) + 7 * gauss(q.b, 7) * liso(1530, 1470, q.z), mossas=[((96, -225, 1455), (62, 60, 46), 10)])
    return f, q, (-280, -300, 1140), (280, 60, 1645), 2.5


@peca
def barriga_b(k):
    c = tronco()
    a, b = ((1140, 1236), (1082, 1172))[k]
    f, q = chapa(c, lambda q: smax(np.abs(q.b) - 286, np.maximum(a - 30 * np.clip(1 - np.abs(q.b) / 170, 0, 1) - q.z, q.z - b), 14), sobe=(7, 1)[k], esp=6, rolo=6.5, chanfro=16, cai=5, extra=lambda q: quilha(q.z) * vinco(q.b, 205, 1.0), sem=k)
    return f, q, (-280, -280, 1040), (280, 80, 1250), 2.5


@peca
def gorjal(k):
    c = revolto([(1536, 0, -26, 176, 122, 122), (1580, 0, -34, 124, 104, 104), (1624, 0, -42, 106, 98, 100), (1676, 0, -48, 112, 106, 108)], passo=2.2)
    a, b = ((1540, 1604), (1588, 1668))[k]
    f, q = chapa(c, lambda q: np.maximum(a - 26 * np.clip(1 - np.abs(q.b) / 90, 0, 1) - q.z, q.z - b + 14 * liso(-60, 60, q.y)), sobe=(4, -4)[k], esp=6, rolo=7, chanfro=16, cai=5, extra=lambda q: vinco(q.b, 100, 13))
    return f, q, (-210, -190, 1500), (210, 130, 1700), 2.2


# --------------------------------------------------------------------------
# Costelas de cavalo: lâminas compridas que abraçam o tronco
# --------------------------------------------------------------------------
FIM = {(0, 1): 165, (1, 1): 167, (2, 1): 167, (3, 1): 162, (4, 1): 148, (0, -1): 165, (1, -1): 168, (2, -1): 133, (3, -1): 163, (4, -1): 146}


def costela_linha(k, lado):
    """Pontos e normais: nasce no alto das costas, desce pelo lado e fecha à frente em garra, afastada da chapa."""
    z = 1512 - 61 * k
    ct, cf = tronco("tras", 3.2), tronco("frente", 3.2)
    fim = FIM[k, lado]
    g = np.linspace(12, fim, 90)
    cai = PchipInterpolator([0, 30, 80, 120, 150, 170], np.array([0, 4, 40, 84, 112, 138]) * (1 - .07 * k))(g)
    vao = PchipInterpolator([0, 30, 80, 125, 150, 170], [20, 24, 28, 36, 34, 19])(g)
    pts = []
    for a, h, s in zip(g, z - cai, vao):
        ang = math.pi / 2 - lado * math.radians(a)
        cc = ct if a < 90 else cf
        i = np.argmin(np.abs(cc.g[:, 0, 2] - h))
        lin, nn = cc.g[i], cc.gN[i]
        u = unit((lin - [0, -25, h])[:, :2])
        j = np.argmax(u @ A3(math.cos(ang), math.sin(ang)))
        b = 0 if a < 90 else quilha(h) * float(vinco(abs(cc.gB[i, j]), 205, 1.0)) + 14 * float(liso(90, 110, a))
        pts.append(np.r_[lin[j] + nn[j] * (s + b), nn[j]])
    return gaussian_filter1d(np.array(pts), 3.0, axis=0, mode="nearest")


def costela_b(k, lado):
    pts = costela_linha(k, lado)
    quebra = (k, lado) == (2, -1)
    t = np.linspace(0, 1, len(pts))
    larg = np.interp(t, [0, .06, .30, .62, .84, .95, 1], [16, 21, 19, 24, 20, 12, 3.0]) * (1 - .045 * k)
    if quebra:
        larg = np.interp(t, [0, .06, .30, .8, 1], [16, 21, 19, 22, 22])
    grosso = np.interp(t, [0, .1, .5, .88, 1], [10, 8, 7, 6, 3])

    def f(P_):
        cc = pts[:, :3]
        Tg = unit(np.gradient(cc, axis=0))
        N = unit(pts[:, 3:] - Tg * (Tg * pts[:, 3:]).sum(1, keepdims=True))
        B = np.cross(Tg, N)
        fino = np.linspace(0, len(cc) - 1, 520)
        I = lambda Y: np.stack([np.interp(fino, np.arange(len(cc)), Y[:, q]) for q in range(Y.shape[1])], 1)  # noqa: E731
        cf, Tf, Nf, Bf = I(cc), I(Tg), I(N), I(B)
        lf, gf = np.interp(fino, np.arange(len(cc)), larg), np.interp(fino, np.arange(len(cc)), grosso)
        i = cKDTree(cf).query(P_, workers=C.FIOS)[1]
        d = P_ - cf[i]
        x, y, w = (d * Bf[i]).sum(1), (d * Nf[i]).sum(1), (d * Tf[i]).sum(1)
        q = np.clip(x / lf[i], -1.4, 1.4)
        y = y + 4 * q ** 2 - 2.6 * gauss(q + .4, .28)                                  # lâmina abaulada, com a quina do costado
        r = (np.abs(x / lf[i]) ** 2.3 + np.abs(y / gf[i]) ** 2.3 + np.abs(w / 10) ** 2.3 + 1e-9) ** (1 / 2.3)
        s = (r - 1) * np.minimum(np.minimum(gf[i], lf[i]), 8)
        if quebra:
            s = smax(s, (P_ - v3(cf[-1])) @ v3(Tf[-1]) + 8 + 12 * ruido(P_, 11, 5), 1.2)
        return (s + .6 * ruido(P_, 46, 3) + .25 * ruido(P_, 12, 6)).astype(np.float32)
    V, F = C.guardar(f"cavb_costela{k}{lado}", lambda: C.maiores(*C.malhar(f, pts[:, :3].min(0) - 30, pts[:, :3].max(0) + 30, 1.8), .05), np.round(pts, 1).tobytes().hex(), f.__code__.co_code.hex(),
                     repr([c for c in f.__code__.co_consts if not hasattr(c, "co_code")]), np.round(np.r_[larg, grosso], 2).tolist())
    return V, F, pts


def _cruza(pts, x):
    """Índice onde a costela cruza a correia (|x| = x, na metade da frente)."""
    fr = np.flatnonzero(pts[:, 1] < -60)
    j = fr[np.argmin(np.abs(np.abs(pts[fr, 0]) - x))]
    return j if abs(abs(pts[j, 0]) - x) < 14 and j < len(pts) - 6 else None


def correias_costelas(f):
    """Tira de couro que cose as costelas por fora, com grampo de ferro em cada uma."""
    for lado in (-1, 1):
        cam, gr = [], []
        c = tronco()
        ci = lambda x, z, s: (lambda q: q[0] + q[1] * s)(c.perto((lado * x, -200, z)))  # noqa: E731
        cam.append(ci(150, 1500, 24))
        for k in range(5):
            pts = costela_linha(k, lado)
            j = _cruza(pts, 148 - 3 * k)
            if j is None:
                continue
            p, n = pts[j, :3], unit(pts[j, 3:])
            cam += [p + n * 12 + [0, 0, 15], p + n * 13, p + n * 12 - [0, 0, 15]]
            tg = unit(pts[j + 1, :3] - pts[j - 1, :3])
            cz = np.cross(tg, n)
            gr.append(tubo([p + cz * 24 - n * 14, p + cz * 21 + n * 11, p + n * 17, p - cz * 21 + n * 11, p - cz * 24 - n * 14], 4.2, 10, 2.0, quina=.6))
        cam.append(ci(138, 1172, 16))
        ref = unit((lado * .45, -.9, 0))
        f.poe(tubo(cam, 11, 14, 4.0, chato=.26, ref=ref, quina=.3), "couro", "Spine2")
        if gr:
            f.poe(junta(gr), "ferro2", "Spine2")
        f.poe(junta([rebite(q + ref * 4, ref, 9) for q in (cam[0], cam[-1])]), "ferro2", "Spine2")


# --------------------------------------------------------------------------
# Ombros: garupa de barda à esquerda, casco em lâminas à direita
# --------------------------------------------------------------------------
def telhado(perfil, meia, cume, y0=-14, passo=2.8):
    """Superfície em telhado: cumeeira pelo perfil (x, z), duas águas que caem para a frente e para trás."""
    p = curva([(x, 0, z) for x, z in perfil], passo)
    s = np.linspace(0, 1, len(p))
    W = PchipInterpolator(np.linspace(0, 1, len(meia)), meia)(s)
    D = np.interp(s, np.linspace(0, 1, len(cume)), cume)
    tg = unit(np.gradient(p, axis=0))
    n = np.stack([-tg[:, 2], 0 * s, tg[:, 0]], 1)
    n = n * np.sign((n * (p - A3(200, 0, 1400))).sum(1))[:, None]
    u = np.linspace(-1, 1, int(2 * W.max() / passo) | 1)
    q = .62 * (np.sqrt(u * u + .002) - .044) + .38 * np.abs(u) ** 2.4
    S = p[:, None] - n[:, None] * (D[:, None] * q[None])[..., None]
    S[..., 1] = y0 + W[:, None] * u[None]
    return Carta(S, (200, y0, 1400), len(u) // 2)


GARUPA_B = ([(136, 1602), (196, 1650), (274, 1676), (360, 1652), (424, 1584), (456, 1490), (480, 1398), (512, 1326)], (134, 196, 236, 252, 252, 248, 240, 236), (50, 84, 104, 110, 104, 92, 80, 74))
CASCO_B = ([(140, 1596), (200, 1638), (278, 1652), (350, 1618), (400, 1550), (426, 1462), (438, 1374), (446, 1292)], (122, 176, 206, 214, 206, 190, 172, 152), (56, 92, 116, 122, 116, 106, 96, 86))


@peca
def garupa_b(k):
    """Esquerda: anca de barda. Uma chapa grande com a linha do dorso, e uma aba que abre em baixo."""
    c = telhado(*GARUPA_B)
    a, b = ((8, 318), (276, 432))[k]
    ab = lambda q: np.abs(q.y + 14)  # noqa: E731
    bx = lambda q: b - .10 * ab(q) + 26 * gauss(ab(q) - 118, 46)  # noqa: E731
    lar = lambda q: np.interp(q.a, [0, 120, 260, 440], [104, 206, 222, 208])  # noqa: E731
    f, q = chapa(c, lambda q: smax(ab(q) - lar(q), np.maximum(a - q.a, q.a - bx(q)), 26), sobe=(14, 2)[k], esp=8, rolo=10, chanfro=30, cai=8,
                 extra=lambda q: (12 * gauss(q.y + 14, 11) + 9 * gauss(ab(q) - 10 - .42 * q.a, 13) * liso(60, 130, q.a)) * (1 if k == 0 else .6), mossas=[((352, 118, 1590), (74, 70, 66), 16)] if k == 0 else (), sem=k)
    return f, q, (110, -290, 1240), (570, 270, 1740), 2.6


@peca
def casco_b(k):
    """Direita (desenhada à esquerda): casco de ferro em quatro lâminas, bico ao meio."""
    c = telhado(*CASCO_B)
    a, b = ((8, 158), (112, 246), (200, 330), (284, 420))[k]
    ab = lambda q: np.abs(q.y + 14)  # noqa: E731
    lar = lambda q: np.interp(q.a, [0, 110, 220, 420], [92, 166, 178, 122])  # noqa: E731
    f, q = chapa(c, lambda q: smax(ab(q) - lar(q), np.maximum(a - q.a, q.a + .24 * ab(q) - b), 20), sobe=(24, 16, 8, 0)[k], esp=7, rolo=8.5, chanfro=24, cai=7, extra=lambda q: 9 * gauss(q.y + 14, 10), sem=k)
    return f, q, (110, -260, 1220), (510, 230, 1720), 2.6


# --------------------------------------------------------------------------
# Cabeça: tudo no espaço do crânio (mm), menos o elmo escuro por dentro
# --------------------------------------------------------------------------
ELMO_B = [(1630, 0, -40, 92, 84, 74), (1700, 0, -44, 98, 90, 76), (1780, 0, -48, 100, 92, 78), (1850, 0, -50, 92, 84, 74), (1892, 0, -50, 60, 56, 52), (1904, 0, -50, 8, 8, 8)]


@peca
def elmo_b():
    c = revolto(ELMO_B, passo=2.2, pot=2.1)
    f, q = chapa(c, lambda q: 1636 - q.z, chanfro=14, cai=4, extra=lambda q: 8 * gauss(np.abs(q.b) - 150, 8))
    return f, q, (-125, -165, 1615), (125, 75, 1925), 2.2


@peca
def queixada_b():
    """Placa da queixada: ângulo grande atrás, corpo que afina para a frente, quina ao comprido. Espelha-se."""
    y, v = np.linspace(-352, 74, 170), np.linspace(0, 1, 80)
    kt = [-352, -300, -200, -80, 0, 40, 74]
    x = np.interp(y, kt, [22, 31, 46, 66, 80, 86, 88])
    zt = np.interp(y, kt, [-58, -52, -46, -42, -34, 6, 40])
    zb = np.interp(y, kt, [-84, -92, -104, -128, -166, -164, -132])
    k = 13 * (1 - np.abs(v - .52) / .52)
    S = np.stack([x[:, None] + k[None] - 9 * v[None], np.repeat(y[:, None], 80, 1), zt[:, None] + (zb - zt)[:, None] * v[None]], -1)
    c = Carta(S, np.stack([0 * y, y, (zt + zb) / 2], -1)[:, None], 40)
    pol = [(-348, -60), (-300, -54), (-200, -49), (-90, -45), (-14, -42), (18, -12), (34, 28), (66, 30), (66, -60), (54, -128), (16, -160), (-34, -148), (-110, -118), (-200, -102), (-300, -90), (-348, -80)]
    f, q = chapa(c, lambda q: forma(q.y, q.z, pol, 7), esp=6, rolo=5, chanfro=11, cai=4, martelo=.3)
    return f, q, (0, -370, -185), (125, 90, 60), 1.8


@peca
def goela():
    """O escuro entre os dentes e a queixada: para não se ver através."""
    f = lambda P_: haste(P_, [(0, 70, -60, 46, 70), (0, -40, -76, 38, 60), (0, -160, -70, 22, 40), (0, -260, -66, 12, 26)], ref=(0, 0, 1))  # noqa: E731
    return f, lambda P_: (np.zeros(len(P_)), np.ones(len(P_))), (-90, -320, -160), (90, 160, 40), 3.0


@peca
def testeira():
    """Cinta de ferro atrás das órbitas: prende o crânio ao elmo."""
    q = np.linspace(-1.9, 1.9, 150)
    y = np.linspace(66, 104, 24)
    S = np.stack([np.repeat((92 * np.sign(np.sin(q)) * np.abs(np.sin(q)) ** .8)[None], 24, 0), np.repeat(y[:, None], 150, 1), 92 + 98 * np.repeat(np.cos(q)[None], 24, 0) + 0], -1)
    c = Carta(S, (0, 85, 80), 75)
    f, w = chapa(c, lambda q: np.abs(q.y - 85) - 14, esp=5, rolo=4, chanfro=6, cai=2, martelo=.3)
    return f, w, (-120, 50, 30), (120, 120, 215), 1.8


def cabeca_b(f, desce, assenta=(0, -128, 1858)):
    leva, M = X.cranio_na_cabeca(f, desce, ESCALA, assenta, (0, 0, 116))
    R, t = M[:3, :3], M[:3, 3]
    f.poe(elmo_b(), "ferro", "Head", tom=.6)
    for s in (-1, 1):
        c = K.ORB * [s, 1, 1.2] - unit(K.ORD * [s, 1, 1]) * 30
        f.solta(P.brasa_bola((0, 0, 0), (27, 27, 25), 2 + s), "brasa_olho", R, leva(c))
        f.luzes.append((leva(K.ORB * [s, 1, 1.2] + unit(K.ORD * [s, 1, 1]) * 4), .10, .012))
        q = queixada_b()
        f.solta(q if s > 0 else q.espelho(), "ferro", R, t, tom=.4)
        f.solta(junta([rebite((s * 91, 46, 6), (s, 0, 0), 11, 6)]), "ferro2", R, t, tom=.2)
    f.solta(goela(), "negro", R, t)
    f.solta(P.brasa_bola((0, -112, -40), (37, 118, 11), 4), "brasa", R, t)
    f.luzes.append((leva((0, -150, -44)), .35, .02))
    return leva, M


def crina_b(f, leva):
    """Crista em pé no crânio e, da nuca às espáduas, a linha do pescoço do cavalo: crina farta que tomba para a esquerda."""
    R2, t2, h2 = f.pose.quadro("Spine2")
    b = lambda x, y, z: (A3(x, y, z) / 1000 - h2) @ R2.T + t2  # noqa: E731
    rg = np.random.default_rng(5)
    M = []
    for i, y in enumerate(np.linspace(24, 204, 13)):                     # crista baixa e farta, que tomba para trás e para os lados
        alt = 30 + 26 * math.sin(math.pi * min(1, (i + 3) / 12))
        a, l = leva((0, y, 170)), (1 if i % 2 else -.5)
        M.append(([a, leva((l * 5, y + 10, 178 + alt * .7)), leva((l * 22 + rg.uniform(-6, 6), y + 38, 178 + alt)), leva((l * 50 + rg.uniform(-9, 9), y + 78, 168 + alt * .62)), leva((l * 74 + rg.uniform(-12, 12), y + 118, 138 + alt * .2))], .024, .028, .007, .3))
    # do alto da nuca até às espáduas
    n0, n1 = leva((0, 210, 128)), b(0, 118, 1560)
    n = 18
    for i in range(n):
        u = i / (n - 1)
        a = n0 * (1 - u) + n1 * u + (b(0, 1, 0) - b(0, 0, 0)) * 34 * math.sin(math.pi * u)
        lado = -.62 if i % 3 == 2 else 1                                 # uma em cada três cai para a direita, mais curta: a brasa fica à vista
        comp = rg.uniform(.30, .42) * (1 - .30 * u) * (.66 if lado < 0 else 1)
        for_ = b(lado, 0, 0) - b(0, 0, 0)
        tr = b(0, 1, 0) - b(0, 0, 0)
        x = (52 + 104 * (1 - u) + rg.uniform(-30, 30))
        m1 = a + tr * (44 + 16 * u) + for_ * x * .35 + A3(0, 0, .030)
        m2 = a + tr * (78 + 16 * u) + for_ * x * .95 - A3(0, 0, .12 * comp / .5)
        m3 = a + tr * (84 + 40 * (1 - u)) + for_ * x * 1.25 - A3(0, 0, .34 * comp / .5)
        m4 = m3 + for_ * rg.uniform(-14, 22) + tr * rg.uniform(-6, 14) - A3(0, 0, .26 * comp / .5)
        M.append(([a, m1, m2, m3, m4], .028, .038, .006))
    V, F, at = T.crina(M, 260, .0011, 2)
    f.soltos.append(("crina", V, F, "crina", at))
    M = [([leva((x, 62, 178)), leva((x * 1.6, 30, 212)), leva((x * 2.6 + 6, -22, 204)), leva((x * 3.4 + 8, -70, 176))], .017, .018, .004) for x in (-10, 0, 9)]
    V, F, at = T.crina(M, 130, .0010, 9)
    f.soltos.append(("topete", V, F, "crina", at))


# --------------------------------------------------------------------------
# A figura
# --------------------------------------------------------------------------
def pose_b():
    """Peso todo na perna direita, esquerda solta à frente; bacia e ombros contrariados; cabeça baixa, a olhar de cima."""
    ps = Q.Pose()
    ps.tronco(quadril=(-.045, .0, 0), bacia=(-3, 6, 10))
    pe, pd = A3(.235, -.165, X.CHAO), A3(-.175, .075, X.CHAO)
    ps.assenta({"Right": pd}, .992)
    ps.dorso(coluna=(5, -11, -15), cabeca=(2, 5, 20))
    ps.perna("Right", pd, (-.38, -1, 0), 26)
    ps.perna("Left", pe, (.34, -1, 0), 20)
    ps.ombro("Left", 4, -3)
    ps.ombro("Right", 6, -5)
    d = unit((.16, -.80, -.56))
    pega = A3(-.50, -.115, 1.01)
    ps.segura("Right", pega, d, (-.72, .70, 0), raio=.023)
    ps.dedos("Right", (66, 78, 46), (34, -6, 34, 40))
    ps.braco("Left", (.50, -.06, 1.045), (.66, .75, -.05), None)
    ps.poe("LeftHand", ps.R["LeftForeArm"] @ giro((0, 1, 0), 8))
    ps.dedos("Left", {"Index": (20, 30, 18), "Middle": (30, 38, 24), "Ring": (36, 44, 26), "Pinky": (40, 46, 28)}, (14, 4, 14, 16), 6)
    return ps, d, pega


def figura_b(solto=True):
    """solto=False: só o que é rígido (para ver a forma depressa)."""
    ps, d, pega = pose_b()
    f = G.Figura(ps)
    Fe.vestir(f)
    Fe.cintura(f)
    f.poe(P.cinto(64, 1118, 24, 14), "couro", "Hips")
    p, n = P.quadril().perto((0, -170, 1118))
    f.poe(junta(fivela(p + n * 21, n, (1, 0, 0), 58, 5)), "ferro2", "Hips")
    # tronco
    f.poe(P.costas1(), "ferro", "Spine2")
    f.poe(barriga_b(1), "ferro2", "Spine1")
    f.poe(barriga_b(0), "ferro", "Spine2")
    f.poe(peito_b(), "ferro", "Spine2", tom=.3)
    f.poe(gorjal(0), "ferro2", "Spine2")
    f.poe(gorjal(1), "ferro", "Neck")
    R, t, h = ps.quadro("Spine2")
    p, n = tronco("tras").perto((-P.COVA1[0], 130, P.COVA1[1]))
    f.poe(P.brasa_bola(p - n * 34, (66, 20, 84), 5), "brasa", "Spine2")
    f.luzes.append((((p + n * 6) / 1000 - h) @ R.T + t, .8, .03))
    for k in range(5):
        for l in (-1, 1):
            V, F, pts = costela_b(k, l)
            f.ossos.append(K.Osso((V / 1000 - h) @ R.T + t, F, V[:, [0, 2, 1]] / 1000, tom=.10 + .08 * k))
    correias_costelas(f)
    # cabeça
    leva, M = cabeca_b(f, 29)
    for k, o in enumerate(("Head", "Head", "Neck", "Spine2", "Spine2")):
        f.poe(P.nuca1(k), "ferro2" if k == 2 else "ferro", o)
    # lança
    Rl = X.eixo_haste(d, (1, 0, .2))
    base = pega - d * .86
    f.solta(P.lanca(2350), "ferro2", Rl, base, tom=.1)
    f.solta(P.haste_pau(2350 - 420, 23, 60), "madeira", Rl, base)
    if solto:
        X.argolas(f, cols=T.colisor(f.pontos(5), vox=22), margem=.27)
        X.manta1(f, T.colisor(f.pontos(5), vox=24), ((.62, .72, .08), 1.9))
    # ombros, por cima da manta
    for k in (1, 0):
        f.poe(garupa_b(k), ("ferro", "ferro2")[k], "Spine2" if k == 0 else "LeftOmbro", tom=.3)
    for k in (3, 2, 1, 0):
        f.poe(casco_b(k), "ferro2" if k == 1 else "ferro", "Spine2" if k < 2 else "LeftOmbro", True, tom=.3)
    c = telhado(*GARUPA_B)
    f.poe(junta([rebite(q + n * 14, n, 11, 6) for q, n in (c.perto((x, y, z)) for x, y, z in ((300, -120, 1660), (300, 92, 1660), (410, -120, 1580), (410, 92, 1580)))]), "ferro2", "Spine2", tom=.2)
    if solto:
        crina_b(f, leva)
    return f


# --------------------------------------------------------------------------
# Fotografias
# --------------------------------------------------------------------------
def luzes_b(Z, az, k=1.0, frente=1.0):
    """As luzes da prancha e mais uma, larga e baixa, para a quilha do peito não se perder na sombra do focinho."""
    import fotos
    fotos.luzes(Z, az, k)
    Rz = Z.Matrix.Rotation(math.radians(az), 3, "Z")
    al = Z.Vector((0, 0, 1.25))
    Z.luz("AREA", al + Rz @ Z.Vector((-1.6, -4.6, .1)), al, 95 * frente, 1.6, (.92, .93, 1))


def fotografa(Z, trab, quais, am, k):
    import bpy
    import fotos
    az = 28
    c = Z.Vector((0, 0, 1.08))
    closes = {"cranio": ((26, 0, 5), (.04, -.22, 1.775), 10.4), "peito": ((24, 1, 5), (0, -.12, 1.33), 9.8)}
    if "closes" in quais:
        fotos.terreiro(Z)
        for q, ((a, e, d), al, fov) in closes.items():
            luzes_b(Z, a, 1.0, 1.2)
            Z.camera(Z.Vector(al) + Z.orbita(a, e, d), al, fov=fov)
            Z.render(trab / f"1b_{q}.png", (int(1030 * k), int(1100 * k)), am, .3)
    elif set(quais) & {"grande", "costas", "jogo"}:
        fotos.terreiro(Z)
    if "costas" in quais:
        luzes_b(Z, 206, 1.12)
        Z.camera(c + Z.orbita(206, 9, 9.5), c, fov=14.8)
        Z.render(trab / "1b_costas.png", (int(1030 * k), int(1500 * k)), am, .3)
    if "jogo" in quais:
        rd = bpy.context.scene.render
        for q, a in (("jc", 200), ("jf", 20)):
            luzes_b(Z, a, 1.12)
            Z.camera(Z.Vector((0, 0, .95)) + Z.orbita(a, 42, 14), (0, 0, .95), fov=32)
            rd.use_border, rd.use_crop_to_border = True, True
            rd.border_min_x, rd.border_max_x, rd.border_min_y, rd.border_max_y = .385, .625, .335, .66
            Z.render(trab / f"1b_{q}.png", (int(4320 * k), int(2430 * k)), am, .15)
            rd.use_border = rd.use_crop_to_border = False
    if "grande" in quais:
        x, y = -1.36, .60
        co, se = math.cos(math.radians(az)), math.sin(math.radians(az))
        Z.personagem("venancio-cardo", "idle-loop", .3, (x * co - y * se, x * se + y * co, 0), az + 8)
        luzes_b(Z, az)
        al = Z.Vector((-.49 * co, -.49 * se, 1.09))
        Z.camera(al + Z.orbita(az, -1.2, 9.5), al, fov=16.9)
        Z.render(trab / "1b_grande.png", (int(1800 * k), int(1800 * k)), am, .3)


def prancha(trab, dest):
    """`proposta_1b.png` e `proposta_1b_detalhes.jpg`: crânio, peito, costas e câmera do jogo."""
    import folha
    from PIL import Image
    ac = lambda q, **o: folha._acaba(trab / f"1b_{q}.png", trab / f"_1b_{q}.png", **o)  # noqa: E731
    folha.grava(ac("grande"), dest / "proposta_1b.png")
    L, V = 1030, 16
    im = Image.new("RGB", (2 * L + 3 * V, 1100 + 1500 + 3 * V), folha.FUNDO)
    for q, (x, y, w, h) in {"cranio": (0, 0, L, 1100), "peito": (1, 0, L, 1100), "costas": (0, 1, L, 1500), "jc": (1, 1, L, 742), "jf": (1, 2, L, 742)}.items():
        p = folha.recorta(ac(q, **({"vinheta": 0} if q[0] == "j" else {})), w, h, .5, .47 if q[0] == "j" else .5)
        im.paste(p, (V + x * (L + V), V if y == 0 else 1100 + 2 * V + (y - 1) * (742 + V)))
    folha.grava(im, dest / "proposta_1b_detalhes.jpg")


def main():
    import argparse
    a = argparse.ArgumentParser()
    a.add_argument("--trab", required=True)
    a.add_argument("--so", nargs="*", default=["closes", "costas", "jogo", "grande", "prancha"])
    a.add_argument("--amostras", type=int, default=48)
    a.add_argument("--escala", type=float, default=1.0)
    a = a.parse_args()
    trab = pathlib.Path(a.trab)
    trab.mkdir(parents=True, exist_ok=True)
    if set(a.so) - {"prancha"}:
        import cena as Z
        Z.limpar()
        Z.materiais()
        Fe.materiais(Z)
        f = figura_b()
        f.monta(Z, X.frio(1))
        fotografa(Z, trab, a.so, a.amostras, a.escala)
    if "prancha" in a.so:
        prancha(trab, AQUI)


if __name__ == "__main__":
    main()
