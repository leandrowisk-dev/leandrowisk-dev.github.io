"""As formas finas da imagem aprovada, em descanso e já nas medidas do modelo (m). Vêm do código do conceito, com as correções do design.

Cada função devolve (V, N, F). O modelo do jogo tira daqui a forma; o relevo tira daqui a normal. Nada disto se grava no repositório.
"""
import math

import numpy as np

import esqueleto as E
import base as Ba
import campo as C
import corpo_b as B
import proposta_3 as P3
import proposta_3b as P3b
import roupa as R
from base import A3, Pele, Placa, chapa, forma, gauss, haste, liso, peca, revolto, ruido, smax, smin, unit


def leva(p, avesso=True):
    """Placa (mm do conceito) -> (V, N, F) no modelo. avesso=False tira a face de dentro, que nunca se vê."""
    F = p.F
    if not avesso:
        F = F[~(p.dentro[F] > .5).all(1)]
    us, inv = np.unique(F, return_inverse=True)
    return E.sobe(p.V[us] / 1000.), p.N[us].astype(float), inv.reshape(-1, 3)


def espelha(m):
    V, N, F = m
    return V * [-1, 1, 1], N * [-1, 1, 1], F[:, ::-1]


# --------------------------------------------------------------------------
# Correções do design
# --------------------------------------------------------------------------
@peca
def gola():
    """A gola da proposta 3: sobe quase a prumo e emoldura a cara (0,28 entre pontas); atrás, um vale para a trança sair."""
    c = revolto([(1388, 0, -30, 92, 78, 74), (1420, 0, -33, 85, 73, 68), (1460, 0, -35, 93, 82, 79), (1510, 0, -37, 123, 110, 98), (1580, 0, -36, 147, 135, 120)], passo=2.2)
    tras = lambda q: liso(104, 68, np.abs(q.x)) * (q.y > 0)  # noqa: E731
    topo = lambda q: 1506 + 34 * liso(60, 170, np.abs(q.b)) + 40 * np.exp(-((np.abs(q.b) - 160) / 42.) ** 2) + 5 * ruido(q.P, 26, 153) - 78 * tras(q)  # noqa: E731

    def corte(q):
        abre = np.interp(q.z, [1390, 1430, 1480, 1560], [30, 60, 122, 165])
        return smax(smax(abre - np.abs(q.b), q.z - topo(q), 18), 1398 - q.z, 6)
    f, w = chapa(c, corte, sobe=0, esp=7, rolo=6.5, chanfro=9, cai=2.5, extra=lambda q: 2.4 * np.exp(-((q.z - topo(q) + 17) / 5) ** 2) + 2 * ruido(q.P, 60, 151), sem=52)
    return f, w, (-200, -225, 1385), (200, 125, 1640), 1.9


# x, y, z, meia altura, meia largura (mm; o chão fica em z -20)
PE = [(180, 28, 34, 42, 31), (179, -18, 42, 50, 34), (177, -74, 28, 39, 41), (174, -122, 13, 25, 42), (171, -179, 3, 15, 35)]


@peca
def bota():
    """Bota mole de couro: 0,275 de comprido, biqueira redonda, sola de 0,012 com um pequeno tacão, dobras no tornozelo. As correias são malha à parte."""
    c = Pele(10)

    def pl(P):
        return haste(np.stack([P[:, 0], P[:, 1], 0 * P[:, 2] + 26], 1), [(p[0], p[1], 26, 60, p[4]) for p in PE], ref=(0, 0, 1))

    def corpo_(P):
        z, y = P[:, 2], P[:, 1]
        d = haste(P, PE, ref=(0, 0, 1), quina=2.3)
        d = smin(d, smax(pl(P) + .6, np.abs(z + 4) - 9, 6), 14)        # a gáspea desce a prumo até à sola
        # tornozelo cheio: o couro sobra ali e dobra-se
        g = smax(np.maximum(c.h(P) - 6.5 - 5.5 * gauss(z - 104, 30), 8 - P[:, 0]), smax(44 - z, -70 - y, 20), 30)
        h = smin(g, d, 46)
        t = z + .42 * y + 5 * ruido(P, 46, 97)                        # as dobras descem para a frente
        h = h - 2.6 * gauss(z - 112, 34) * (2 * np.abs(np.cos(t * math.pi / 25.)) ** .7 - 1.1)
        return h - 2.6 * gauss(z - 215, 55) * R.vinca(P + np.stack([0 * z, 0 * z, y * .45], 1), (120, 120, 21), 95) - .8 * ruido(P, 60, 96) + 1.0
    topo = lambda P: 404 + 22 * liso(-10, -70, P[:, 1])  # noqa: E731

    def f(P):
        z, y = P[:, 2], P[:, 1]
        h = corpo_(P)
        d = R.cava(smax(h, z - topo(P), 5), smax(h + 5, 360 - z, 4), 2)
        d = smin(d, np.hypot(h, z - topo(P)) - 4.5, 3)
        d = smax(d, -8 - z, 2)
        baixo = -20 + 7 * liso(4, -8, y) * liso(-66, -40, y)           # o arco entre o tacão e a planta
        cima = -8 + 5 * liso(-60, 10, y)
        return smin(d, smax(pl(P) - 1.2, np.maximum(z - cima, baixo - z), 3), 1.5).astype(np.float32)

    def quina(P):
        return np.zeros(len(P), np.float32), ((corpo_(P) < -4) & (P[:, 2] > 365)).astype(np.float32)
    return f, quina, (80, -250, -24), (270, 120, 450), 1.9


# --------------------------------------------------------------------------
# Pele e cabelo
# --------------------------------------------------------------------------
def _vincos(q):
    """0 a 1 (negativo = papo): do nariz à boca, da boca ao queixo, papos dos olhos. q em mm, descanso do conceito."""
    ax, z = np.abs(q[:, 0]), q[:, 2]
    cara = liso(-70, -95, q[:, 1]) * (z > 1480)

    def fio(pts, larg):
        p = np.array(pts, float)
        d = np.full(len(q), 99.0)
        t = np.zeros(len(q))
        for i in range(len(p) - 1):
            a, b = p[i], p[i + 1]
            u = np.clip(((ax - a[0]) * (b - a)[0] + (z - a[1]) * (b - a)[1]) / ((b - a) @ (b - a)), 0, 1)
            e = np.hypot(ax - a[0] - u * (b - a)[0], z - a[1] - u * (b - a)[1])
            t = np.where(e < d, (i + u) / (len(p) - 1), t)
            d = np.minimum(d, e)
        return np.exp(-(d / larg) ** 2) * np.sin(np.clip(t * .9 + .08, 0, 1) * math.pi) ** .5
    v = 1.0 * fio([(15, 1563), (22, 1553), (28, 1541), (31, 1529)], 2.2) + .7 * fio([(28, 1528), (30, 1518), (29, 1509)], 2.0)
    v = v - .8 * fio([(19, 1572), (27, 1560), (34, 1545)], 6.0)        # a face cai por cima do vinco
    v = v + .7 * fio([(20, 1575), (30, 1571), (43, 1575)], 1.6) - .6 * fio([(20, 1579), (31, 1576), (43, 1580)], 2.6)
    return v * cara


class _Recebe:
    """Faz de `Figura` do conceito e fica com o que ela receberia."""

    def __init__(s):
        s.pose, s.panos = B.Pose(), []


def pele():
    """(pele, olhos): a pele subdividida do conceito, com as rugas; e as contas de medida da cara."""
    def conta():
        import comum as K
        import cena as Z
        Z.limpar()
        f = _Recebe()
        K.corpo_vivo(f, Z, (0, -9.5, 1.55))
        p, o = f.panos
        return p[1], p[2], p[4]["sombra"], p[4]["labio"], p[4]["ruga"], o[1], o[2], o[4]["iris"]
    r = C.guardar("bru_jogo_pele", conta, repr(B.MULHER), repr(B.ROSTO), 2)
    V, F = r[0].astype(float), r[1]
    # idade: vincos mais fundos do que os do conceito, para se verem com a luz do jogo
    V = V - C.normais(V, F) * (_vincos(V * 1000) * .0009 + r[4] * .0009)[:, None]
    return E.sobe(V), C.normais(V, F), F, r[2:5], (E.sobe(r[5]), r[6], r[7])


def _raios(D, centro, pontos, abre=.055):
    """Maior raio dos fios em cada direção (o contorno do penteado)."""
    from scipy.spatial import cKDTree
    v = pontos - centro
    r = np.linalg.norm(v, axis=1)
    t = cKDTree(v / r[:, None])
    d, i = t.query(D, k=60)
    w = np.exp(-(d / abre) ** 2)
    x = r[i]
    m = (x * w).sum(1) / w.sum(1)
    s = np.sqrt((((x - m[:, None]) ** 2) * w).sum(1) / w.sum(1))
    return m + .9 * s


NUCA = A3(0, 50, 1524)


def fios():
    def conta():
        import cabelo as H
        return (H.penteado(NUCA)[0].astype(np.float32),)
    return C.guardar("bru_jogo_fios", conta, 1)[0]


# --------------------------------------------------------------------------
# Pano
# --------------------------------------------------------------------------
# racha: ângulo, comprimento de pano até onde abre, meia largura na barra. Rasgões: ângulo, comprimento onde abrem, meia largura. q: 0 atrás, pi/2 = esquerda dela
RACHA = (math.pi * 1.13, .20, .070)
RASGOES = ((math.pi * .110, .505, .056), (math.pi * 1.72, .47, .050), (math.pi * .42, .46, .024))
COS = 1.062


def comprimento(q):
    """Pano (m) do cós à barra, já mordida pelo lume."""
    c = 628 + 62 * np.cos(q) + 20 * np.sin(q * 2 + 1) + 12 * np.sin(q * 5)
    return c / 1000 - .008 - R._roido(np.stack([np.cos(q) * 220, np.sin(q) * 220, 0 * q], 1), 3)


def pano_da_imagem():
    """A queda da saia na imagem aprovada, tal e qual: (m x n x 3) no mundo do conceito, e a posição da anca."""
    def conta():
        ps = B.pose_3b(P3b.altura_do_pe, P3b.Y_DIR, P3b.Y_ESQ)
        col = R.colisor(ps, ["Hips", "Spine", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg"], .008, 18)
        comp = lambda q: 628 + 62 * np.cos(q) + 20 * np.sin(q * 2 + 1) + 12 * np.sin(q * 5)  # noqa: E731
        G = R.roda(ps, col, 1014, comp, abre=(.24, .16), preg=(10, .004, .052), fendas=(RACHA, (math.pi * .42, .46, .024), (math.pi * 1.72, .44, .026)), folga=13, sob=0, queima=.34, sem=3, dobra=15, vento=((.05, 1.0, .12), 190.0))[1]
        return G, ps.p["Hips"]
    return C.guardar("bru_jogo_imagem", conta, 1)


def comp_inteiro(q):
    return (628 + 62 * np.cos(q) + 20 * np.sin(q * 2 + 1) + 12 * np.sin(q * 5)) / 1000


def _contorno():
    """Raio do corpo vestido à volta do eixo da saia, por ângulo e altura (as pernas contam pelo invólucro)."""
    def conta():
        from scipy import ndimage as ndi
        from scipy.spatial import ConvexHull
        e = E.Esqueleto()
        V = np.vstack([e.V0, forma_("calca")[0], forma_("calca")[0] * [-1, 1, 1]])
        V = V[np.abs(V[:, 0]) < .30]
        zs, qs = np.linspace(.40, 1.07, 34), np.linspace(0, 2 * math.pi, 180, endpoint=False)
        R = np.zeros((34, 180))
        for i, z in enumerate(zs):
            P = V[np.abs(V[:, 2] - z) < .018][:, :2] - EIXO
            H = P[ConvexHull(P).vertices]
            w = np.roll(H, -1, 0) - H
            for j, q in enumerate(qs):
                d = np.array([math.sin(q), math.cos(q)])
                det = d[0] * -w[:, 1] + d[1] * w[:, 0]
                t = (H[:, 0] * -w[:, 1] + H[:, 1] * w[:, 0]) / det
                u = (d[0] * H[:, 1] - d[1] * H[:, 0]) / det
                R[i, j] = t[(t > 0) & (u >= -1e-6) & (u <= 1 + 1e-6)].max()
        return zs, ndi.gaussian_filter(R, (1.0, 2.0), mode=("nearest", "wrap"))
    return C.guardar("bru_jogo_contorno", conta, 6)


EIXO = np.array([0, -.005])


class Pano:
    """A queda da imagem trazida para o descanso: (q, L em m de pano) -> ponto."""

    def __init__(s, volta):
        """volta(G, Q, L): leva os pontos da pose da imagem ao descanso do modelo."""
        from scipy import ndimage as ndi
        from scipy.interpolate import RegularGridInterpolator
        G, h = pano_da_imagem()
        m, n = G.shape[:2]
        q = np.arange(n) * 2 * math.pi / n
        s.q, s.L = q, np.linspace(0, 1, m)[:, None] * comp_inteiro(q)[None]
        Q = np.repeat(q[None], m, 0)
        X = volta(G - h, Q, s.L)
        X[..., 2] += .016 * liso(.10, .0, s.L)                        # o franzido entra por baixo do cinto
        # as pernas direitas do descanso ficam dentro: empurra o pano liso e devolve-lhe as dobras
        v = X[..., :2] - EIXO
        r, u = np.linalg.norm(v, axis=-1), unit(v)
        zs, R = _contorno()
        ang = np.arctan2(u[..., 0], u[..., 1]) % (2 * math.pi)
        c = RegularGridInterpolator((zs, np.arange(181) * math.pi / 90), np.c_[R, R[:, 0]])(np.stack([np.clip(X[..., 2], zs[0], zs[-1]), ang], -1))
        falta = np.maximum(c + .012 + .008 * liso(1.03, .95, X[..., 2]) - r, 0) * liso(.012, .05, s.L)
        f2 = ndi.gaussian_filter(ndi.maximum_filter(falta, (5, 7), mode=("nearest", "wrap")), (2.5, 4), mode=("nearest", "wrap"))
        r = r + np.maximum(f2, falta)
        w = liso(1.024, 1.050, X[..., 2])                             # o cinto aperta: por baixo dele o franzido fica justo, logo a seguir incha
        r = r * (1 - w) + w * (c + .004) + .010 * np.exp(-((X[..., 2] - 1.000) / .026) ** 2)
        X[..., :2] = EIXO + u * r[..., None]
        def macia(*g):
            return np.stack([ndi.gaussian_filter(X[..., k], g, mode=("nearest", "wrap")) for k in range(3)], -1)
        # o relevo vem da queda com todas as dobras; a malha, da mesma queda sem as que ela não consegue seguir
        A, B_, s.G = macia(1.0, 1.35), macia(1.6, 3.2), macia(1.2, 1.9)
        k = liso(.20, .10, s.L)[..., None]
        s.G = s.G * (1 - k) + B_ * k
        N = np.cross(np.roll(A, -1, 1) - np.roll(A, 1, 1), np.gradient(A, axis=0))
        N = unit(N)
        s.N = (N if (N * A)[..., :2].sum() > 0 else -N).astype(np.float32)

    def __call__(s, Q, L):
        from scipy import ndimage as ndi
        m, n = s.G.shape[:2]
        Q = Q % (2 * math.pi)
        i = L / comp_inteiro(Q) * (m - 1)
        j = Q / (2 * math.pi) * n
        X = np.concatenate([s.G[:, -4:], s.G, s.G[:, :4]], 1)
        return np.stack([ndi.map_coordinates(X[..., k], [i, j + 4], order=3, mode="nearest") for k in range(3)], -1)


def manga():
    def conta():
        return R.manga(B.Pose(), "Left")[:2]
    V, F = C.guardar("bru_jogo_manga", conta, 1)
    F = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
    n = len(V) // 2
    F = F[(F < n).all(1)]                                             # só a face de fora
    V = V[:n].astype(float)
    return E.sobe(V), C.normais(V, F), F


TIPO = dict(casaco=lambda: leva(R.corpete(3), False), gola=lambda: leva(gola()), painel=lambda: leva(P3b.painel(), False), folha_0=lambda: leva(P3b.remate(0)), folha_1=lambda: leva(P3b.remate(1)),
            cabeca_manga=lambda: leva(P3b.cabeca_direita()), canhao=lambda: leva(P3.canhao(0)), bota=lambda: leva(bota()), calca=lambda: leva(R.calca(), False), manga=manga, cinto=lambda: leva(R.faixa(1056, 50, 24, 2), False))
_ja = {}


def forma_(nome):
    if nome not in _ja:
        _ja[nome] = TIPO[nome]()
    return _ja[nome]


def sobrancelhas():
    """Pontos (m) dos pelos das sobrancelhas e das pestanas."""
    def conta():
        import cabelo as H
        X = H.pelos_da_cara(None)
        X = X[0] if isinstance(X, tuple) else X
        return (E.sobe(np.concatenate([np.asarray(x) for x in X]) / 1000).astype(np.float32),)
    return C.guardar("bru_jogo_pelos", conta, 1)[0]
