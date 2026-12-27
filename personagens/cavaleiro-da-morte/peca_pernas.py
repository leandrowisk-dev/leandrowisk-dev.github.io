"""Encaixes `pernas` (cinto, saiote, escarcelas, saia de malha, coxas, joelhos, canelas) e `pes`."""
import math

import numpy as np

import ferragem as Fe
import pecas as P
from chapas import Malha, anel, apanha, faixa, limpa
from comum import A3, Parte, assenta, cinta, do_corpo, dos_dois, forro, tira_na_chapa, um, unit, vs


def articula(M):
    """As duas lâminas da escarcela dobram como numa armadura: a borda de cima cede com a bacia, o resto vai com a coxa."""
    k = np.interp(M.V[:, 2], [770, 930, 990], [1, 1, .20])
    return {"LeftUpLeg": k, "Hips": 1 - k}


def _escarcela(*a):
    """A do conceito, 12 a 25 mm mais afastada da coxa: a perna avança sem a furar."""
    r = apanha(Fe.escarcela, *a)
    r.sobe += (vs(18, 25), 12)[a[-1]]
    return r


def _asa_do_joelho():
    """A do conceito só com o raio do meio; os dois raios finos ficam para o relevo."""
    r = apanha(Fe.joelho_asa)
    r.extra = lambda q: Fe.vinco(q.z - 546, 62, 15)
    return r


def cinto(e):
    r = um(e, "cinto", "pernas", "couro", anel(P.cinto, 64, 1118, 23, 28, colunas=vs(18, 12), linhas=0, aros=vs(2, 0)), "Hips")
    c = P.quadril()
    p, n = c.perto((0, -170, 1118))
    r += um(e, "fivela", "pernas", "ferro_pardo", _fivela(p + n * 28, n, (1, 0, 0), 25, 37, 5.5), "Hips")
    return r


def cintura(e):
    r = cinto(e)
    for k in range(3):
        r += um(e, f"saiote_{k}", "pernas", ("ferro", "ferro_pardo", "ferro")[k], anel(Fe.saiote, k, colunas=vs(18, 12), linhas=vs(1 if k == 2 else 0, 0), aros=vs(3 if k == 2 else 2, 1), meio=.15, cima=False), "Hips")
    for p in (0, 1):
        for q, (b0, b1, z0, z1) in enumerate(((42, 226, 752, 992), (236, 408, 790, 994))):
            cor = ("ferro_pardo", "ferro")[p] if q == 0 else "ferro"
            r += dos_dois(e, f"escarcela_{q}{p}", "pernas", cor, limpa(_escarcela, b0, b1, z0, z1, p, n=vs(11, 8), miolo=vs(6, 1), aros=vs(3, 1), quilha=vs(0, 2)), "LeftTasset", W=articula)
    r.append(saia(e))
    return r


def _fivela(p, n, x, l, h, g):
    """Aro retangular de secção quadrada e o fuzilhão."""
    n, x = unit(n), unit(x)
    y = np.cross(n, x)
    ct = [(-1, -1), (1, -1), (1, 1), (-1, 1)] if vs(0, 1) else [(-1, -.72), (-.72, -1), (.72, -1), (1, -.72), (1, .72), (.72, 1), (-.72, 1), (-1, .72)]
    V, F = [], []
    for a, b in ct:
        for d, s in ((g, 0), (0, g), (-g, 0)):
            V.append(p + x * a * (l + d) + y * b * (h + d) + n * s)
    m = len(ct)
    for i in range(m):
        for j in range(2):
            a, b, c, d = i * 3 + j, ((i + 1) % m) * 3 + j, ((i + 1) % m) * 3 + j + 1, i * 3 + j + 1
            F += [(a, b, c), (a, c, d)]
    V += [p - x * l + y * 4 + n * 3, p - x * l - y * 4 + n * 3, p + x * (l + 4) + n * 6]
    F.append((3 * m, 3 * m + 1, 3 * m + 2))
    return Malha(V, F)


def saia(e):
    """Saia de malha, só atrás e dos lados: pregas curtas, barra roída."""
    c = P.quadril("tras")
    m, n = vs(5, 3), vs(23, 15)
    s = np.linspace(-1, 1, n)
    v = np.linspace(0, 1, m)
    G = np.empty((m, n, 3))
    rg = np.random.default_rng(4)
    roi = rg.uniform(-14, 22, n)
    nc = c.g.shape[1]
    for i, k in enumerate(v):
        z = 1040 - 285 * k
        l = int(np.argmin(np.abs(c.g[:, 0, 2] - z)))
        q = np.clip(((s * .335 + .5) * (nc - 1)).astype(int), 0, nc - 1)
        G[i] = c.g[l][q] + c.gN[l][q] * (-6 + 12 * k - 16 * np.abs(s) ** 4 + (3 + 13 * k) * np.where(np.arange(n) % 2, 1, -1))[:, None]
        G[i, :, 2] = z + (roi if i == m - 1 else 0)
    F = []
    for i in range(m - 1):
        for j in range(n - 1):
            a, b, d, f = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
            F += [(a, b, d), (a, d, f)] if j % 2 else [(a, b, f), (b, d, f)]
    M = Malha(G.reshape(-1, 3), np.array(F)[:, ::-1])
    k = np.repeat(v, n)
    x = M.V[:, 0]
    lado = np.clip(np.abs(x) / 90, 0, 1)
    sa = .62 * k ** .8
    esq = np.clip(.5 + x / 120, 0, 1)
    M = assenta(e, M, "Hips")
    return Parte("saia_de_malha", "pernas", "malha", M, {"Hips": 1 - sa, "LeftUpLeg": sa * esq + 0 * lado, "RightUpLeg": sa * (1 - esq)}, quina=70)


def coxas(e):
    r = []
    for k in range(3):
        r += dos_dois(e, f"coxa_{k}", "pernas", ("ferro", "ferro", "ferro_pardo")[k], faixa(Fe.coxa_lamina, k, colunas=8, cima=k == 0) if vs(0, 1) else limpa(Fe.coxa_lamina, k, n=18, miolo=13, aros=2), "LeftUpLeg")
    r += dos_dois(e, "correia_coxa", "pernas", "couro", tira_na_chapa(Fe.correia, 664, coxa=True, n=vs(7, 4), plana=vs(False, True)), "LeftUpLeg")
    # malha: da anca à barriga da perna, por baixo de tudo
    M = forro(e, lambda V: (V[:, 2] > .43) & (V[:, 2] < 1.215) & (np.abs(V[:, 0]) < .30), vs(470, 104), .006)
    M.V = cinta((M.V - [0, 0, .094]) * 1000)[0] / 1000 + [0, 0, .094]     # acompanha a cintura apertada
    r.append(Parte("malha_das_pernas", "pernas", "malha", M, do_corpo(e, M.V, ossos=["Hips", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg"]), quina=80))
    return r


def joelhos(e):
    r = dos_dois(e, "joelho_lamina_0", "pernas", "ferro", faixa(Fe.joelho_lamina, 0, colunas=6) if vs(0, 1) else limpa(Fe.joelho_lamina, 0, n=12, miolo=4), "LeftKnee", {"LeftUpLeg": 1})
    r += dos_dois(e, "joelho_lamina_1", "pernas", "ferro", faixa(Fe.joelho_lamina, 1, colunas=6) if vs(0, 1) else limpa(Fe.joelho_lamina, 1, n=12, miolo=4), "LeftKnee", {"LeftLeg": 1})
    r += dos_dois(e, "joelho_copa", "pernas", "ferro_pardo", limpa(Fe.joelho_copa, n=vs(16, 10), miolo=vs(16, 7), aros=vs(3, 1)), "LeftKnee")
    r += dos_dois(e, "joelho_asa", "pernas", "ferro", limpa(_asa_do_joelho, n=vs(14, 7), miolo=vs(5, 0), aros=vs(2, 0), quilha=vs(4, 2)), "LeftKnee")
    return r


def canelas(e):
    r = dos_dois(e, "canela", "pernas", "ferro", anel(Fe.canela, colunas=vs(12, 8), linhas=4, pos=vs((.12, .3, .52, .78), (.30, .62)), aros=vs(2, 0), cima=True), "LeftLeg")
    r += dos_dois(e, "canela_escudo", "pernas", "ferro_pardo", limpa(Fe.canela_reforco, n=vs(11, 8), miolo=vs(6, 1), aros=vs(2, 1), quilha=vs(0, 3)), "LeftLeg")
    for z in (392, 210):
        r += dos_dois(e, f"correia_canela_{z}", "pernas", "couro", tira_na_chapa(Fe.correia, z, n=vs(7, 4), plana=vs(False, True)), "LeftLeg")
    return r


def pes(e):
    r = []
    dobra = {"LeftFoot": .5, "LeftToeBase": .5}
    for k in range(5):
        r += dos_dois(e, f"pe_{k}", "pes", "ferro_pardo" if k in (1, 4) else "ferro", faixa(Fe.sabatao, k, colunas=6, linhas=0) if vs(0, 1) and 0 < k < 4 else limpa(Fe.sabatao, k, n=vs((10, 9, 9, 9, 12), (8, 7, 7, 7, 9))[k], miolo=vs((5, 3, 3, 3, 8), (1, 0, 0, 0, 3))[k], aros=vs(2, 1)), "LeftFoot",
                      {"LeftFoot": 1} if k < 2 else dobra if k == 2 else {"LeftToeBase": 1})
    r += dos_dois(e, "calcanhar", "pes", "ferro", faixa(Fe.calcanhar, colunas=6, baixo=False) if vs(0, 1) else limpa(Fe.calcanhar, n=11, miolo=4), "LeftFoot")
    S = _sola()
    w = np.clip((-150 - S.V[:, 1]) / 30 + .5, 0, 1)
    r += dos_dois(e, "sola", "pes", "couro", S, "LeftFoot", {"LeftFoot": 1 - w, "LeftToeBase": w + 1e-6})
    T = _cano()
    k = np.clip((T.V[:, 2] - 70) / 80, 0, 1)
    r += dos_dois(e, "cano", "pes", "couro", T, "LeftFoot", {"LeftFoot": 1 - .6 * k, "LeftLeg": .6 * k + 1e-9}, quina=80)
    return r


def _cano(folga=0):
    """O couro do tornozelo, entre a sola e a canela. folga (mm): o da bota de base é mais largo."""
    A = [(14, -4, 37, 56), (62, 0, 35, 48), (108, 0, 32, 38), (158, -7, 30, 33)]
    if vs(0, 1):
        A = A[1:]
    p = vs(9, 7)
    q = np.linspace(0, 2 * math.pi, p, endpoint=False)
    G = np.array([[(204 + (rx + folga) * math.cos(a), cy + (ry + folga) * math.sin(a), z) for a in q] for z, cy, rx, ry in A])
    F = []
    for i in range(len(A) - 1):
        for j in range(p):
            a, b, c, d = i * p + j, i * p + (j + 1) % p, (i + 1) * p + (j + 1) % p, (i + 1) * p + j
            F += [(a, b, c), (a, c, d)]
    return Malha(G.reshape(-1, 3), F)


def _sola():
    """Sola com salto e o couro que se vê aos lados do pé."""
    y = np.array(vs([-256, -226, -180, -120, -50, 4, 6, 40, 59], [-256, -210, -100, 59]))
    cx, w, tz = Fe._pe(y)
    G = []
    for i, q in enumerate(y):
        zb = -25.5 if q >= 6 else -19.5
        a = w[i] + (0 if i in (0, len(y) - 1) else 1)
        t = min(34, tz[i] * .7)
        G.append([(cx[i] - a + 5, q, t), (cx[i] - a, q, -8), (cx[i] - a, q, zb), (cx[i] + a, q, zb), (cx[i] + a, q, -8), (cx[i] + a - 5, q, t)])
    G = np.array(G)
    m, F = 6, []
    for i in range(len(y) - 1):
        for j in range(5):
            a, b, c, d = i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j
            F += [(a, b, c), (a, c, d)]
    for i, s in ((0, 1), (len(y) - 1, -1)):
        q = [i * m + j for j in range(6)]
        F += [t[::s] for t in ((q[0], q[1], q[5]), (q[1], q[4], q[5]), (q[1], q[2], q[4]), (q[2], q[3], q[4]))]
    M = Malha(G.reshape(-1, 3), F)
    cr = np.cross(M.V[M.F[:, 1]] - M.V[M.F[:, 0]], M.V[M.F[:, 2]] - M.V[M.F[:, 0]])
    if (cr * (M.V[M.F].mean(1) - A3(200, -100, 5))).sum() < 0:
        M.F = M.F[:, ::-1]
    return M


def pernas(e):
    return cintura(e) + coxas(e) + joelhos(e) + canelas(e)
