"""O cavalo de Mem Cerdeira: crânio, costelas, escápula e mandíbula, esculpidos por campos de distância.

Tudo em mm. Crânio em descanso: focinho para -Y, topo para +Z, esquerda +X; z 0 = borda dos molares; órbita em y 0.
Proporções do crânio equino (referencias.md), alargado de propósito. Reaproveita o método da ossada do gigante e os
campos de `lacaio-do-ermo/campo.py`.
"""
import math
import pathlib
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.sparse import coo_matrix, diags
from scipy.spatial import cKDTree

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lacaio-do-ermo"))

import campo as C  # noqa: E402
from campo import caixa, cap, cava, curva, el, eixos, gauss, haste, liso, nuvem, ruido, smax, smin, tubo, v3  # noqa: E402


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


# --------------------------------------------------------------------------
# Superfície por fatias -> campo com sinal
# --------------------------------------------------------------------------
class Fatias:
    """Fatias (y, meia volta de pontos (x, z) de cima para baixo) -> campo com sinal, por nuvem densa com normais."""

    def __init__(s, fatias, ny=1000, nk=360):
        y = np.array([f[0] for f in fatias], float)
        P = np.array([f[1] for f in fatias], float)                    # n x k x 2
        k = np.linspace(0, 1, P.shape[1])
        yy, kk = np.linspace(y[0], y[-1], ny), np.linspace(0, 1, nk)
        A = PchipInterpolator(y, P, axis=0)(yy)
        # passa a curva pelos pontos com tangente deitada no meio (em cima e em baixo)
        from scipy.interpolate import CubicSpline
        Q = np.concatenate([(A[:, 1:3] * [-1, 1])[:, ::-1], A, (A[:, -3:-1] * [-1, 1])[:, ::-1]], 1)
        dk = k[1]
        B = CubicSpline(np.r_[-2 * dk, -dk, k, 1 + dk, 1 + 2 * dk], Q, axis=1)(kk)
        S = np.stack([B[..., 0], np.repeat(yy[:, None], nk, 1), B[..., 1]], -1)
        dy, dkk = np.gradient(S, axis=0), np.gradient(S, axis=1)
        N = unit(np.cross(dy, dkk))
        c = np.stack([np.zeros(ny), yy, B[..., 1].mean(1)], -1)[:, None]
        if ((S - c) * N).sum(-1).mean() < 0:
            N = -N
        s.S, s.N = S.reshape(-1, 3), N.reshape(-1, 3)
        s.y0, s.y1 = y[0], y[-1]
        s.t = cKDTree(s.S)

    def __call__(s, P):
        q = P.copy()
        q[:, 0] = np.abs(q[:, 0])
        d, i = s.t.query(q, k=4, workers=C.FIOS)
        w = 1 / (d + .3)
        w /= w.sum(1, keepdims=True)
        h = (((q[:, None] - s.S[i]) * s.N[i]).sum(-1) * w).sum(1)
        r = np.where(np.abs(h) > .6 * d[:, 0], h, np.sign(h) * d[:, 0])
        return smax(r, np.maximum(s.y0 - q[:, 1], q[:, 1] - s.y1), 10).astype(np.float32)


def poligono(u, v, pol):
    """Distância com sinal a um polígono 2D (negativo dentro)."""
    A = np.asarray(pol, np.float32)
    B = np.roll(A, -1, 0)
    d = np.full(len(u), 1e9, np.float32)
    dentro = np.zeros(len(u), bool)
    for (x0, y0), (x1, y1) in zip(A, B):
        ex, ey = x1 - x0, y1 - y0
        t = np.clip(((u - x0) * ex + (v - y0) * ey) / (ex * ex + ey * ey), 0, 1)
        d = np.minimum(d, np.hypot(u - x0 - t * ex, v - y0 - t * ey))
        c = (y0 > v) != (y1 > v)
        dentro ^= c & (u < (x1 - x0) * (v - y0) / (y1 - y0 + 1e-9) + x0)
    return np.where(dentro, -d, d)


# --------------------------------------------------------------------------
# Crânio
# --------------------------------------------------------------------------
FATIAS = [
    (-402, [(0, 6), (8, 6), (14, 3), (18, -2), (19, -7), (18, -13), (14, -18), (7, -20), (0, -20)]),
    (-385, [(0, 22), (13, 21), (25, 16), (32, 8), (35, -1), (34, -11), (28, -20), (12, -24), (0, -23)]),
    (-362, [(0, 40), (14, 38), (27, 32), (37, 22), (40, 9), (38, -4), (31, -15), (13, -18), (0, -15)]),
    (-340, [(0, 88), (9, 85), (17, 74), (25, 56), (34, 34), (36, 14), (31, -2), (15, -6), (0, -2)]),
    (-300, [(0, 99), (14, 96), (24, 85), (30, 63), (34, 40), (34, 20), (26, 8), (13, 5), (0, 9)]),
    (-240, [(0, 114), (17, 111), (29, 98), (37, 77), (42, 51), (42, 26), (37, 7), (22, 4), (0, 12)]),
    (-190, [(0, 122), (23, 118), (38, 104), (48, 81), (56, 53), (56, 27), (51, 3), (35, -2), (0, 14)]),
    (-130, [(0, 131), (30, 127), (48, 111), (61, 85), (72, 58), (67, 28), (59, 0), (40, -4), (0, 16)]),
    (-70, [(0, 142), (41, 138), (63, 122), (75, 95), (87, 64), (77, 32), (64, 0), (42, -4), (0, 16)]),
    (-20, [(0, 151), (54, 148), (84, 134), (92, 104), (97, 70), (83, 36), (64, 2), (42, -2), (0, 14)]),
    (30, [(0, 154), (57, 151), (88, 138), (86, 104), (80, 72), (68, 44), (52, 20), (34, 10), (0, 18)]),
    (80, [(0, 151), (36, 144), (54, 124), (58, 98), (56, 72), (49, 48), (36, 34), (20, 28), (0, 28)]),
    (130, [(0, 146), (22, 137), (44, 114), (56, 88), (56, 64), (46, 46), (30, 34), (16, 28), (0, 28)]),
    (175, [(0, 139), (24, 132), (46, 112), (56, 86), (55, 62), (45, 44), (30, 32), (14, 28), (0, 28)]),
    (205, [(0, 132), (36, 122), (52, 100), (53, 78), (46, 58), (36, 42), (24, 32), (12, 28), (0, 28)]),
]
ORB = np.array([93, 0, 97.0])                                             # centro da órbita
ORD = unit([.86, -.42, .29])                                              # para onde olha
_F = {}


def _dentes(q):
    """Molares em bloco comprido, com sulcos rasos; incisivos num arco gasto."""
    d = np.full(len(q), 60.0, np.float32)
    for i in range(6):
        y = -62 - 31 * i
        x = np.interp(y, [-240, -60], [45, 56])
        t = caixa(q, (x - 1, y, -3), (12.0, 16.0, 17 - 1.2 * abs(i - 1.5)), 4.5)
        for dy in (-6, 6):
            t = cava(t, cap(q, (x + 14.5, y + dy, -50), (x + 14.5, y + dy, 20), 3.0), 2.5)
        d = np.minimum(d, t)
    for a, r in ((.24, 9.6), (.74, 9.2), (1.24, 8.4)):
        p = np.array([33 * math.sin(a), -372 - 28 * math.cos(a), -14.0])
        n = np.array([math.sin(a), -math.cos(a), 0])
        R = np.stack([np.cross((0, 0, 1), n), n, (0, 0, 1)])
        d = np.minimum(d, haste(q, [(*(p + [0, 0, 10]), 7, r * .86), (*(p + n * 3 + [0, 0, -10]), 6.4, r), (*(p + n * 4 + [0, 0, -29]), 4.2, r * .98)], ref=n, quina=2.8))
        del R
    return d


FUNDO = 1.20                                                            # o crânio é mais alto do que a primeira esquadria


def _cranio(P):
    P = P * np.array([1, 1, 1 / FUNDO], np.float32)
    if "f" not in _F:
        _F["f"] = Fatias(FATIAS)
    q = P.copy()
    q[:, 0] = np.abs(q[:, 0])
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    d = _F["f"](P)
    # covas largas da face: entre a crista e o nariz, e atrás da órbita
    d = cava(d, el(q, (84, -150, 104), (30, 88, 28), eixos((.75, .1, .66), (0, 1, 0))[[1, 0, 2]]), 26)
    # órbita: osso cheio à volta, aro completo e barra de trás larga (é o que diz "cavalo")
    R = eixos(ORD, (0, 0, 1))
    d = smin(d, el(q, ORB - 26 * ORD, (40, 44, 40)), 18)
    tt = np.linspace(0, 2 * math.pi, 60, endpoint=False)
    aro = ORB + 2 * ORD + 38 * (np.cos(tt)[:, None] * R[0] * .98 + np.sin(tt)[:, None] * R[1] * 1.04)
    d = smin(d, nuvem(q, aro, 7.5 + 7.5 * np.clip(np.cos(tt + .35), 0, 1) ** 1.3, k=3), 11)
    d = smin(d, haste(q, [(58, 6, 148, 8, 26), (84, 26, 136, 8, 20), (103, 40, 112, 8, 13), (110, 40, 82, 8, 12), (109, 30, 62, 8, 13)], ref=(.7, .2, .7)), 12)
    # fossa da têmpora: vão a sério entre o arco e a caixa do miolo
    d = cava(d, el(q, (84, 84, 96), (30, 38, 70)), 9)
    # crista facial e arco da bochecha: uma quina só, comprida, do meio da maxila até à têmpora
    d = smin(d, haste(q, [(60, -196, 52, 3, 3), (69, -168, 54, 6, 6), (79, -128, 56, 10, 9), (90, -78, 58, 13, 10), (103, -30, 60, 15, 10), (113, 22, 65, 14, 9), (116, 66, 72, 13, 8), (106, 108, 78, 13, 9), (80, 140, 80, 12, 14), (54, 158, 80, 10, 14)], ref=(0, 0, 1), quina=2.3), 13)
    # cristas do alto e da nuca
    d = smin(d, haste(q, [(3, 196, 138, 9, 8), (8, 150, 147, 7, 5), (22, 100, 150, 6, 5), (46, 52, 152, 6, 8)], ref=(0, 0, 1)), 12)
    d = smin(d, haste(P, [(-58, 186, 98, 10, 9), (-34, 202, 128, 12, 10), (0, 206, 140, 12, 11), (34, 202, 128, 12, 10), (58, 186, 98, 10, 9)], ref=(0, .3, 1)), 12)
    d = smin(d, el(q, (24, 212, 46), (17, 18, 22)), 9)
    # nariz: recorte fundo entre o osso do nariz e o incisivo
    rec = poligono(y, z, [(-460, 27), (-398, 25), (-352, 37), (-300, 55), (-256, 74), (-222, 94), (-214, 102), (-222, 106), (-262, 99), (-318, 82), (-336, 77), (-340, 200), (-460, 200)])
    d = smax(d, -rec, 7)
    larg = np.interp(y, [-344, -328, -280, -214, -200], [1, 7, 21, 36, 60])
    d = smax(d, np.where((z > 78) & (y < -198), (x - larg) * .9, -50).astype(np.float32), 5)
    d = cava(d, haste(P, [(0, -352, 34, 16, 14), (0, -300, 52, 22, 17), (0, -240, 64, 28, 23), (0, -170, 72, 32, 30), (0, -110, 74, 30, 30)], ref=(0, 0, 1)), 5)
    d = smin(d, haste(P, [(0, -330, 10, 9, 3), (0, -250, 40, 26, 2.4), (0, -150, 56, 42, 2.4)], ref=(0, 0, 1)), 4)            # septo, no fundo
    # palato fundo entre as filas de dentes
    d = cava(d, haste(P, [(0, -350, -28, 12, 13), (0, -290, -10, 13, 14), (0, -200, -14, 22, 30), (0, -60, -16, 26, 36), (0, 10, -14, 26, 34)], ref=(0, 0, 1)), 8)
    d = smin(d, _dentes(q), 1.6)
    # vão do olho, com beirada viva, e o fundo
    k = q - v3(ORB)
    u = k @ R[:2].T.astype(np.float32)
    f = k @ v3(ORD)
    d = cava(d, smax(np.hypot(u[:, 0], u[:, 1] / 1.06) - 32 + .10 * np.clip(-f, 0, 60), -f - 62, 10), 3.5)
    # furos e suturas
    d = cava(d, el(q, (63, -168, 78), (12, 11, 6.5), eixos((.0, -.5, .9))), 4)
    d += 1.7 * gauss(x, 1.5) * liso(-340, -322, y) * liso(40, -10, y) * (z > 80)                                              # sutura do nariz
    for a, b in (((0, -26, 158), (46, -70, 140)), ((46, -70, 140), (76, -52, 112))):
        d += 1.3 * gauss(cap(q, a, b, .1) + 1.4 * ruido(P, 16, 6), 1.5)
    # duas fissuras e as lascas
    for pts, e in (([(18, -44, 150), (30, -92, 140), (26, -140, 130), (38, -176, 118)], 1.7), ([(-60, 30, 156), (-34, 0, 158), (-40, -40, 150), (-22, -66, 146)], 1.5)):
        c = curva(pts, 2.0)
        dd = cKDTree(c).query(P + (3.2 * ruido(P, 15, 5))[:, None], workers=C.FIOS)[0]
        d += 3.4 * gauss(dd, e)
    d = smax(d, -(el(P, (13, -344, 80), (14, 24, 20)) + 2.5 * ruido(P, 10, 8)), 1.5)                                        # ponta do nariz partida
    d = smax(d, -(el(P, (-128, 62, 76), (19, 20, 13)) + 3.0 * ruido(P, 11, 9)), 1.5)                                        # arco da direita lascado
    d += .7 * ruido(P, 34, 2) + .35 * ruido(P, (9, 34, 9), 3)
    return d.astype(np.float32)


# --------------------------------------------------------------------------
# Malhas com desgaste
# --------------------------------------------------------------------------
def alisa(V, F, n, w=.6):
    m = len(V)
    i = np.concatenate([F[:, 0], F[:, 1], F[:, 2]])
    j = np.concatenate([F[:, 1], F[:, 2], F[:, 0]])
    A = coo_matrix((np.ones(len(i)), (i, j)), (m, m)).tocsr()
    A = ((A + A.T) > 0).astype(np.float32)
    L = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    X = V.astype(np.float32)
    for _ in range(n):
        X = X * (1 - w) + w * (L @ X)
    return X


def cavidade(V, F, N):
    c = np.zeros(len(V))
    for n, p in ((4, .5), (24, .5)):
        d = ((alisa(V, F, n) - V) * N).sum(1)
        c += p * d / (np.percentile(np.abs(d), 96) + 1e-9)
    return np.clip(c, -1.5, 1.5)


class Osso:
    """V no mundo (m), loc = posição de descanso (m) para o veio; dente 0 a 1."""

    def __init__(s, V, F, loc=None, dente=None, tom=.3):
        s.V, s.F = np.asarray(V, float), np.asarray(F)
        s.loc = s.V.copy() if loc is None else loc
        s.dente = np.zeros(len(s.V)) if dente is None else dente
        s.tom = tom
        s.cav = cavidade(s.V, s.F, C.normais(s.V, s.F))

    def levado(s, M):
        """M: 4x4 (m). Devolve o osso no lugar."""
        o = object.__new__(Osso)
        o.__dict__.update(s.__dict__)
        M = np.asarray(M)
        o.V = s.V @ M[:3, :3].T + M[:3, 3]
        if np.linalg.det(M[:3, :3]) < 0:
            o.F = s.F[:, ::-1]
        return o


def cranio(vox=1.5):
    """Crânio de descanso, em metros."""
    V, F = C.guardar("cav_cranio", lambda: C.maiores(*C.malhar(_cranio, (-135, -425, -70), (135, 250, 215), vox), .02), vox, _assinatura())
    q = V.copy()
    q[:, 0] = np.abs(q[:, 0])
    q[:, 2] /= FUNDO
    dn = liso(2.5, .3, _dentes(q))
    return Osso(V / 1000, F, V[:, [0, 2, 1]] / 1000, dn, .2)


def _assinatura():
    import hashlib
    return hashlib.sha1(pathlib.Path(__file__).read_text().split("# Malhas com desgaste")[0].encode()).hexdigest()
