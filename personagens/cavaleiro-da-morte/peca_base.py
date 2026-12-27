"""Peças de base `_t0`: o que se vê quando o encaixe está vazio. Um soldado morto sem armadura: cota de malha por cima do gibão,
manga de malha e luva de couro, calça de lã com perneiras, bota. Nada de pele. Pano (gibão e calça) usa o material `manta`."""
import math

import numpy as np

import ferragem as Fe
import pecas as P
from armadura import tronco
from campo import gauss, liso, ruido
from chapas import Malha, anel, limpa
from comum import A3, Parte, assenta, cinta, do_corpo, dos_dois, reduz_malha, tira, tira_na_chapa, um, unit, vs
from forja import chapa, revolto
from peca_bracos import luvas
from peca_pernas import _cano, _sola, cinto

ALTO = .094                                                           # o descanso do modelo está isto acima do do desenho
BURACO = (-.055, 1.418, .080, .100)                                   # x, z e meias medidas do buraco da brasa


def do_buraco(V, folga=1.0, rasgo=.14):
    """Distância (1 = na beira) ao buraco roído das costas."""
    x, z, a, b = BURACO
    d = np.hypot((V[:, 0] - x) / (a * folga), (V[:, 2] - z) / (b * folga))
    q = np.arctan2(V[:, 2] - z, V[:, 0] - x)
    r = 1 + rasgo * np.sin(5 * q + 1) * np.sin(3 * q + .4) + rasgo * .7 * np.sin(11 * q)
    return np.where(V[:, 1] > 0, d / r, 9.0)


def veste(e, dentro, sai, alvo, enche=None, alisa=6, corta=None, guarda=.35):
    """Tecido por cima do corpo: zona `dentro(V)`, alisada para não marcar músculo, afastada `sai` (m, número ou função), com a
    beirada irregular de `corta(V) > 0`, e só então reduzida. enche(V) = quanto sai a mais."""
    import campo as C
    from cavalo import alisa as _alisa
    V = e.V0
    F = e.F[dentro(V)[e.F].all(1)]
    us, inv = np.unique(F, return_inverse=True)
    F = inv.reshape(-1, 3)
    V = V[us]
    b = _beira(F, len(V))
    L = _alisa(V, F, alisa) if alisa else V
    V = np.where(b[:, None], V, L).astype(float)
    V, F = _fina(V, F)
    N = C.normais(V, F)
    V = V + N * (sai(V) if callable(sai) else np.full(len(V), sai))[:, None]
    if enche is not None:
        V = enche(V, N)
    if corta is not None:
        F = F[(corta(V) > 0)[F].all(1)]
        us, inv = np.unique(F, return_inverse=True)
        V, F = V[us], inv.reshape(-1, 3)
    b = _beira(F, len(V))
    a = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
    u, c = np.unique(a, axis=0, return_counts=True)
    u = u[c == 1]
    for _ in range(5):                                                # tira os dentes de serra do corte
        s, k = np.zeros_like(V), np.zeros(len(V))
        for i, j in ((0, 1), (1, 0)):
            np.add.at(s, u[:, i], V[u[:, j]])
            np.add.at(k, u[:, i], 1)
        V = np.where(b[:, None], .4 * V + .6 * s / np.maximum(k, 1)[:, None], V)
    pr = np.ones(len(V))
    pr[b] = guarda
    M = reduz_malha(V, F, alvo, protege=pr)
    M.S, M.campo = M.V * 1000, ("malha", V * 1000, F)
    return M


def _fina(V, F):
    """Parte cada triângulo em quatro."""
    a = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
    u, i = np.unique(a, axis=0, return_inverse=True)
    i = i.reshape(3, -1).T + len(V)
    F2 = np.concatenate([np.stack([F[:, 0], i[:, 0], i[:, 2]], 1), np.stack([i[:, 0], F[:, 1], i[:, 1]], 1), np.stack([i[:, 2], i[:, 1], F[:, 2]], 1), i])
    return np.vstack([V, (V[u[:, 0]] + V[u[:, 1]]) / 2]), F2


def _beira(F, n):
    a = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
    u, c = np.unique(a, axis=0, return_counts=True)
    b = np.zeros(n, bool)
    b[u[c == 1].ravel()] = True
    return b


def _enche_tronco(funda):
    """Encosta o tecido ao volume do peito de ferro, `funda` mm para dentro: por baixo da cota há gibão acolchoado."""
    def f(V, N):
        c = tronco()
        D = ((V - [0, 0, ALTO]) * 1000).astype(np.float32)
        h = c(D).h
        k = liso(1.60, 1.48, V[:, 2]) * liso(.25, .17, np.abs(V[:, 0]))
        i = c.t.query(D)[1]
        X = D + c.N[i] * (np.maximum(-funda - h, 0) * k)[:, None]
        return cinta(X)[0] / 1000 + [0, 0, ALTO]
    return f


def peito(e):
    b, r = "peito", []
    osso = ["Hips", "Spine", "Spine1", "Spine2", "Neck", "LeftShoulder", "RightShoulder", "LeftArm", "RightArm"]
    a = lambda V: np.abs(V[:, 0])  # noqa: E731
    onda = lambda V: .007 * np.sin(V[:, 1] * 95 + 1) * np.sin(V[:, 2] * 70)  # noqa: E731
    # cota de malha: manga curta de beira gasta, buraco maior do que o do gibão
    M = veste(e, lambda V: (a(V) < .36) & (V[:, 2] > 1.15) & (V[:, 2] < 1.76), lambda V: .020 + .006 * liso(.22, .31, a(V)) - .010 * liso(1.27, 1.20, V[:, 2]) + .010 * gauss(V[:, 2] - 1.355, .035) + .003 * np.sin(V[:, 0] * 42 + 9 * V[:, 2]), vs(690, 216), _enche_tronco(3),
              10, lambda V: np.minimum(np.minimum(.315 + onda(V) - a(V), V[:, 2] - 1.176), np.minimum(1.725 - V[:, 2], (do_buraco(V, 1.38, .16) - 1) * .1)))
    r.append(Parte("cota_de_malha", b, "malha", M, do_corpo(e, M.V, ossos=osso), quina=70))
    # gibão: aparece no buraco e nas mangas
    M = veste(e, lambda V: (V[:, 1] > -.02) & (a(V) < .25) & (V[:, 2] > 1.20) & (V[:, 2] < 1.62), .012, vs(170, 52), _enche_tronco(13),
              10, lambda V: np.minimum((do_buraco(V, 1.0, .20) - 1), 1.95 - do_buraco(V, 1.0, 0)), .2)
    r.append(Parte("gibao_costas", b, "manta", M, do_corpo(e, M.V, ossos=osso[:4]), quina=70))
    for l, k in (("Left", 1), ("Right", -1)):
        M = veste(e, lambda V: (V[:, 0] * k > .22) & (V[:, 0] * k < .43) & (V[:, 2] > 1.5), .013, vs(120, 38), None, 6, lambda V: np.minimum(V[:, 0] * k - .262, .385 - V[:, 0] * k))
        r.append(Parte("gibao_manga_" + ("E" if k > 0 else "D"), b, "manta", M, do_corpo(e, M.V, ossos=[l + "Shoulder", l + "Arm"]), quina=70))
        # ombro de couro cozido, com a beira virada
        M = veste(e, lambda V: (V[:, 0] * k > .09) & (V[:, 0] * k < .33) & (V[:, 2] > 1.50), vs(.037, .046), vs(110, 44), None, 14,
                  lambda V: np.minimum(np.minimum(V[:, 0] * k - .125, .312 - 5.0 * np.maximum(np.abs(V[:, 1] + .02) - .045, 0) ** 1.5 - V[:, 0] * k), V[:, 2] - 1.590 - .25 * np.maximum(.2 - V[:, 0] * k, 0)))
        r.append(Parte("ombro_de_couro_" + ("E" if k > 0 else "D"), b, "couro", M, do_corpo(e, M.V, ossos=["Spine2", l + "Shoulder", l + "Arm"]), quina=vs(50, 80)))
    # gola acolchoada
    r += um(e, "gola", b, "manta", anel(_gola, colunas=vs(16, 10), linhas=vs(1, 0), aros=vs(3, 1)), "Spine2")
    # correia do peito, por baixo do buraco
    n = vs(25, 13)
    c = tronco()
    q = np.linspace(0, 2 * math.pi, n)
    pts = [c.perto((230 * math.sin(t), -20 - 200 * math.cos(t), 1192 + 10 * math.cos(t))) for t in q]
    M = tira([p + v * 14 for p, v in pts], [v for _, v in pts], 34, 5)
    r += um(e, "correia_do_peito", b, "couro", M, "Spine2")
    return r


def _gola():
    """Gola do gibão: rolo de pano por fora do camal, onde estaria o gorjal."""
    c = revolto([(1470, 0, -26, 186, 128, 118), (1536, 0, -26, 160, 112, 114), (1572, 0, -34, 121, 101, 104), (1604, 0, -40, 106, 96, 100)], passo=2.2)
    return chapa(c, lambda q: np.maximum(1520 - q.z, q.z - 1584 + 40 * liso(10, -100, q.y)), sobe=vs(17, 20), esp=12, rolo=11, chanfro=20, cai=5, martelo=1.6, extra=lambda q: 3.5 * np.cos(q.b / 5.2))


# --------------------------------------------------------------------------
def bracos(e):
    b, r = "bracos", []
    for l, k in (("Left", 1), ("Right", -1)):
        L = "E" if k > 0 else "D"
        M = veste(e, lambda V: (V[:, 0] * k > .33) & (V[:, 0] * k < .74), lambda V: .016 + .012 * gauss(V[:, 0] * k - .50, .07) + .006 * liso(.60, .69, V[:, 0] * k), vs(330, 74), None, 6,
                  lambda V: np.minimum(V[:, 0] * k - .345, .675 + .012 * np.sin(np.arctan2(V[:, 1] + .02, V[:, 2] - 1.635) * 5) - V[:, 0] * k))
        r.append(Parte("manga_de_malha_" + L, b, "malha", M, do_corpo(e, M.V, ossos=[l + "Arm", l + "ForeArm"]), quina=70))
    r += dos_dois(e, "canhao_de_couro", b, "couro", anel(_canhao, colunas=vs(14, 8), linhas=vs(2, 0), aros=vs(2, 1), cima=False), "LeftForeArm", lambda M: _pulso(M))
    r += luvas(e)
    return r


def _pulso(M):
    k = liso(780, 815, M.V[:, 0])
    return {"LeftForeArm": 1 - k + 1e-9, "LeftHand": k}


def _canhao():
    """Cano da luva: couro grosso, aberto em sino sobre a manga."""
    c = revolto([(640, 1541, -20, 72, 68, 68), (700, 1541, -20, 61, 58, 58), (770, 1541, -19, 47, 45, 45), (812, 1541, -19, 42, 44, 40)], "x", frente=0, passo=1.8)
    return chapa(c, lambda q: np.maximum(654 + 10 * np.sin(q.b / 37) - q.x, q.x - 812), esp=4, rolo=4, chanfro=10, cai=2, martelo=1.2)


# --------------------------------------------------------------------------
def pernas(e):
    b = "pernas"
    r = cinto(e)
    r.append(_saiote_de_malha(e))
    M = veste(e, lambda V: (V[:, 2] > .40) & (V[:, 2] < 1.215) & (np.abs(V[:, 0]) < .30), lambda V: .017 + .014 * gauss(V[:, 2] - .59, .08) + .003 * np.sin(V[:, 2] * 70 + V[:, 1] * 30) - .013 * liso(.53, .46, V[:, 2]), vs(560, 170), None, 10,
              lambda V: np.minimum(V[:, 2] - .440, 1.0 - V[:, 2]))
    r.append(Parte("calca", b, "manta", M, do_corpo(e, M.V, ossos=["Hips", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg"]), quina=70))
    r += dos_dois(e, "perneira", b, "couro", anel(_perneira, colunas=vs(14, 8), linhas=vs(3, 1), aros=vs(2, 1), baixo=False), "LeftLeg")
    for z in (366, 262, 158)[:vs(3, 2)]:
        r += dos_dois(e, f"correia_perneira_{z}", b, "couro", _cinta_da_perna(z, vs(14, 7)), "LeftLeg")
    return r


def _perneira():
    """Couro enrolado do tornozelo ao joelho, com a boca frouxa."""
    c = revolto(Fe.CANELA_B, frente=math.radians(-86))
    return chapa(c, lambda q: np.maximum(58 - q.z, q.z - 430 - 14 * np.sin(q.b / 33)), sobe=-7, esp=5, rolo=5, chanfro=12, cai=2, martelo=1.6, extra=lambda q: 16 * liso(372, 432, q.z) + 2.4 * np.sin(q.z / 13 + 1.6 * np.sin(q.b / 40)))


def _cinta_da_perna(z, n):
    c = revolto(Fe.CANELA_B, frente=math.pi / 2)
    G, N = c.g, c.gN
    m = G.shape[1]
    js = np.linspace(0, m - 1, n).astype(int)
    i = [int(np.argmin(np.abs(G[:, j, 2] - z - 12 * math.sin(2 * math.pi * j / m)))) for j in js]
    return tira(G[i, js] + N[i, js] * 1.5, N[i, js], 26, 5)


def _saiote_de_malha(e):
    """A fralda da cota: da cinta a meia coxa, aberta à frente e atrás para andar, barra roída."""
    c = P.quadril("tras")
    m, n = vs(6, 4), vs(37, 19)
    s, v = np.linspace(-1, 1, n), np.linspace(0, 1, m)
    G = np.empty((m, n, 3))
    rg = np.random.default_rng(9)
    roi = rg.uniform(-26, 18, n)
    nc = c.g.shape[1]
    for i, k in enumerate(v):
        z = 1128 - 330 * k
        l = int(np.argmin(np.abs(c.g[:, 0, 2] - z)))
        u = s * (.5 - .012 * k ** 2)
        q = np.clip(((u + .5) * (nc - 1)).astype(int), 0, nc - 1)
        G[i] = c.g[l][q] + c.gN[l][q] * (-4 + 8 * k + (1 + 11 * k) * np.where(np.arange(n) % 2, 1, -1))[:, None]
        G[i, :, 2] = z + (roi if i == m - 1 else 0)
    F = []
    for i in range(m - 1):
        for j in range(n - 1):
            a, b, d, f = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
            F += [(a, b, d), (a, d, f)] if j % 2 else [(a, b, f), (b, d, f)]
    M = assenta(e, Malha(G.reshape(-1, 3), np.array(F)[:, ::-1]), "Hips")
    k = np.repeat(v, n)
    x, y = M.V[:, 0], M.V[:, 1]
    sa = np.interp(k, [0, .25, .6, 1], [0, .35, .8, .92]) * np.where(y < 0, 1, .75)
    esq = liso(-.05, .05, x)
    return Parte("fralda_de_malha", "pernas", "malha", M, {"Hips": 1 - sa, "LeftUpLeg": sa * esq, "RightUpLeg": sa * (1 - esq)}, quina=70)


# --------------------------------------------------------------------------
def pes(e):
    b, r = "pes", []
    M = _gaspea()
    w = np.clip((-150 - M.V[:, 1]) / 30 + .5, 0, 1)
    r += dos_dois(e, "gaspea", b, "couro", M, "LeftFoot", {"LeftFoot": 1 - w, "LeftToeBase": w + 1e-6}, quina=60)
    M = _sola()
    w = np.clip((-150 - M.V[:, 1]) / 30 + .5, 0, 1)
    r += dos_dois(e, "sola_da_bota", b, "couro", M, "LeftFoot", {"LeftFoot": 1 - w, "LeftToeBase": w + 1e-6})
    M = _cano(6)
    k = np.clip((M.V[:, 2] - 70) / 80, 0, 1)
    r += dos_dois(e, "cano_da_bota", b, "couro", M, "LeftFoot", {"LeftFoot": 1 - .6 * k, "LeftLeg": .6 * k + 1e-9}, quina=80)
    t = np.linspace(0, 2 * math.pi, vs(11, 7))
    c = np.stack([204 + 39 * np.cos(t), -2 + 45 * np.sin(t), 98 + 8 * np.sin(t)], 1)
    if vs(1, 0):
        r += dos_dois(e, "correia_da_bota", b, "couro", tira(c, np.stack([np.cos(t), np.sin(t), 0 * t], 1), 22, 4), "LeftFoot")
    return r


def _gaspea():
    """O couro do pé: arcos do bico ao calcanhar, com o vinco onde dobra."""
    y = np.array(vs([-258, -244, -212, -172, -146, -118, -78, -36, 10, 46, 60], [-256, -226, -150, -60, 20, 59]), float)
    k = vs(9, 6)
    q = np.linspace(-1, 1, k) * math.pi / 2
    G = []
    for t in y:
        cx, w, tz = Fe._pe(t)
        tz = min(tz, 96) - (3.5 if t in (-146,) else 0)
        G.append([(cx + (w + 5) * math.copysign(abs(math.sin(a)) ** .75, a), t, -9 + (tz + 11) * max(math.cos(a), 0) ** .62) for a in q])
    G = np.array(G)
    F = []
    for i in range(len(y) - 1):
        for j in range(k - 1):
            a, b, c, d = i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j
            F += [(a, b, c), (a, c, d)] if (j < k // 2) else [(a, b, d), (b, c, d)]
    V = G.reshape(-1, 3)
    for i, s in ((0, 1), (len(y) - 1, -1)):
        F += [(i * k, i * k + j, i * k + j + 1)[::s] for j in range(1, k - 1)]
    M = Malha(V, F)
    cr = np.cross(M.V[M.F[:, 1]] - M.V[M.F[:, 0]], M.V[M.F[:, 2]] - M.V[M.F[:, 0]])
    if (cr * (M.V[M.F].mean(1) - A3(200, -100, 10))).sum() < 0:
        M.F = M.F[:, ::-1]
    return M
