"""O que é fixo na classe: crânio, queixada, elmo, camal, crina, crista, topete e as três brasas. E o encaixe `cabeca`."""
import math

import numpy as np

import campo as C
import cavalo as K
import pecas as P
import sem_cavalo_b as S
from armadura import tronco
from campo import liso, ruido
from chapas import Malha, anel, faixa, limpa, reparte, soma, vara
from comum import A3, Parte, assenta, giro, pedra, reduz_malha, um, unit, vs
from forja import Carta, chapa, forma, revolto

CORPO, CABECA = "corpo", "cabeca"
ESCALA = 1.24                                                         # 1,32 no desenho; teto. Olhos sempre no mesmo sítio
ANGULO = 62                                                           # mm (do crânio) a mais que o ângulo da queixada sobe
ALTA = 54                                                             # mm (do crânio): altura das mechas da crista
DESCE = 19                                                            # graus que o focinho baixa (29 no desenho): dá folga aos dentes
OLHOS = (0, -135, 1858)                                               # mm no descanso do desenho: 7 mm à frente do que estava (com 20 o focinho passava de 0,52)
LIMPO = np.array([1, 1, 1.2])


CURTO = .15                                                           # quanto o focinho encolhe, da órbita para baixo


def encurta(p):
    """Focinho mais curto e a ponta mais fina na mesma proporção; testa, órbitas e largura das faces não mudam."""
    p = np.array(p, float)
    y = p[..., 1]
    d = np.maximum(-44 - y, 0)                                        # para lá da beira da órbita
    e = d * d / (d + 26)                                              # entra devagar
    u = np.clip(d / 360, 0, 1)
    p[..., 0] *= 1 - .14 * u
    p[..., 2] = 12 + (p[..., 2] - 12) * (1 - .16 * u)
    t = np.maximum(y - 100, 0)                                        # a nuca, escondida pela crina, também recua um pouco
    p[..., 1] = y + CURTO * 1.07 * e - .30 * t * t / (t + 20)
    return p


class Cranio:
    """Leva pontos do crânio (mm) para o descanso do modelo (m)."""

    def __init__(s, e):
        R, t, h = e.d.quadro("Head")
        s.M = giro((1, 0, 0), DESCE) * ESCALA
        s.t = (np.asarray(OLHOS) / 1000 - h) @ R.T + t - s.M @ (A3(0, 0, 116) / 1000)

    def __call__(s, p):
        return encurta(np.asarray(p, float)) / 1000 @ s.M.T + s.t

    def malha(s, M):
        return Malha(s(M.V), M.F, de=M)


# --------------------------------------------------------------------------
# Osso e queixada
# --------------------------------------------------------------------------
def cranio(leva, alvo=1800):
    """Do campo do conceito: malha regular, reduzida com a órbita, os dentes e o nariz protegidos, e assente outra vez na forma."""
    o = K.cranio(1.5)
    V = o.V * 1000
    if vs(0, 1):
        return _pinta_orbita(leva, *_cranio_leve(V, o.F))
    q = V.copy()
    q[:, 0] = np.abs(q[:, 0])
    pr = np.full(len(V), .55)                                         # 1 = reduz à vontade
    pr[V[:, 2] < 95] = .75
    d = np.linalg.norm(q - K.ORB * LIMPO, axis=1)
    pr[(d < 62) & (d > 18)] = .30
    pr[(V[:, 1] < -330)] = .35
    pr[(V[:, 2] < 25) & (V[:, 1] < -355)] = .15
    pr[(q[:, 0] < 40) & (V[:, 1] > 60)] = .9                           # nuca: sob a crina
    pr[(V[:, 2] < 40) & (V[:, 1] > -30)] = 1.0                         # base: contra o elmo
    M = reduz_malha(V, o.F, alvo, protege=pr)
    return _pinta_orbita(leva, _na_forma(M.V), M.F)


def _na_forma(X, voltas=3, passo=2):
    """Assenta os pontos na superfície do crânio do conceito."""
    X = X.astype(np.float32)
    for _ in range(voltas):
        v = K._cranio(X)
        g = np.stack([K._cranio(X + C.v3(a)) - K._cranio(X - C.v3(a)) for a in np.eye(3)], 1) / 2
        X = X - (np.clip(v, -passo, passo) / np.maximum((g * g).sum(1), .3))[:, None] * g
    return X


# Leve: os pontos que mandam na leitura do crânio, postos à mão (mm do conceito, metade esquerda). Ficam onde estão; a malha
# entre eles é tirada aresta a aresta.
PONTOS = [(0, -402, 4), (0, -385, 26), (18, -402, -8), (34, -384, -2), (30, -384, -24), (0, -384, -26), (38, -360, 10), (30, -350, -14),     # incisivos
          (0, -340, 98), (12, -338, 92), (0, -300, 112), (24, -290, 104), (0, -222, 100), (28, -222, 100), (34, -262, 78), (36, -320, 50), (22, -352, 38),       # osso do nariz e recorte
          (0, -150, 152), (0, -70, 170), (0, 20, 184), (0, 100, 180), (0, 160, 178), (0, 206, 168),                         # linha do meio
          (54, -40, 170), (57, 30, 180), (62, -100, 128), (45, -190, 112),                                                   # testa
          (60, -196, 60), (79, -128, 66), (104, -60, 72), (118, 0, 76), (124, 50, 84), (108, 108, 92), (82, 140, 96), (56, 158, 98),       # crista da face e arco
          (57, -70, -20), (56, -216, -20), (58, -140, -20), (45, -232, -14),                                                   # molares
          (58, 186, 118), (34, 203, 150), (24, 226, 56)]                                                                      # nuca


def _cranio_leve(V, F, alvo=770):
    """Metade esquerda refeita à volta de PONTOS e de dois anéis da órbita, e espelhada."""
    from scipy.spatial import cKDTree
    M = reduz_malha(V, F, 9000)
    X, T = _na_forma(M.V, 2), M.F
    X, T = _metade(X, T)
    # anéis da órbita: a beira e o fundo da parede
    o, d = K.ORB * LIMPO, K.ORD
    a = unit(np.cross(d, (0, 0, 1)))
    b = np.cross(a, d)
    q = np.linspace(0, 2 * math.pi, 9, endpoint=False) + .2
    alvo_ = [np.array(PONTOS, float)]
    for r, f in ((36, 6), (24, -34)):
        alvo_.append(np.array([o + d * f + (a * math.cos(t) + b * math.sin(t) * 1.1) * r for t in q]))
    P_ = np.vstack(alvo_)
    P_[len(PONTOS):] = _na_forma(P_[len(PONTOS):], 6, 5)
    fixo = np.zeros(len(X), bool)
    t = cKDTree(X)
    for i, p in enumerate(P_):
        meio = p[0] == 0
        c = np.flatnonzero(np.abs(X[:, 0]) < .01) if meio else np.flatnonzero(X[:, 0] > 3)
        j = c[np.argmin(np.linalg.norm(X[c] - p, axis=1))]
        fixo[j] = True
    del t
    # o que quase não se vê sai primeiro: a base, contra o elmo, e o fundo da órbita
    ce = X[T].mean(1)
    pe = np.ones(len(T))
    pe[(ce[:, 2] < 48) & (ce[:, 1] > -30) & (ce[:, 0] < 75)] = .12
    pe[(ce[:, 0] < 40) & (ce[:, 2] < 60) & (ce[:, 1] > -340)] = .15
    k = ce - o
    fu = k @ d
    pe[(np.linalg.norm(k - fu[:, None] * d, axis=1) < 34) & (fu < -30)] = .1
    pe[(ce[:, 1] < -200) & (ce[:, 2] > 20)] = 2.2
    X, T = recolhe(X, T, alvo // 2, fixo, pe)
    X[np.abs(X[:, 0]) < .01, 0] = 0
    n = len(X)
    out = np.where(X[:, 0] == 0, np.arange(n), np.arange(n) + n)
    E_ = X * [-1, 1, 1]
    V2, F2 = np.vstack([X, E_]), np.vstack([T, out[T][:, ::-1]])
    us, inv = np.unique(F2, return_inverse=True)
    return V2[us], inv.reshape(-1, 3)


def _metade(X, T):
    """Corta a malha em x = 0 e fica com o lado esquerdo."""
    import bmesh
    import bpy
    me = bpy.data.meshes.new("_m")
    me.from_pydata(X.tolist(), [], T.tolist())
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, 0), plane_no=(-1, 0, 0), clear_outer=True, dist=.4)
    bmesh.ops.triangulate(b, faces=b.faces)
    b.verts.ensure_lookup_table()
    V = np.array([v.co for v in b.verts], float)
    F = np.array([[v.index for v in f.verts] for f in b.faces])
    b.free()
    bpy.data.meshes.remove(me)
    V[np.abs(V[:, 0]) < .5, 0] = 0
    return V, F


def recolhe(X, T, alvo, fixo, pe):
    """Recolhe arestas para um dos seus vértices, pela mais barata (erro quadrático), sem mexer nos fixos nem abrir a linha do meio."""
    import heapq
    n = len(X)
    cr = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]])
    ar = np.linalg.norm(cr, axis=1)
    N = cr / (ar[:, None] + 1e-12)
    pl = np.c_[N, -(N * X[T[:, 0]]).sum(1)]
    Q = np.zeros((n, 4, 4))
    qf = np.einsum("ni,nj->nij", pl, pl) * (ar * pe)[:, None, None]
    for k in range(3):
        np.add.at(Q, T[:, k], qf)
    meio = X[:, 0] == 0
    Q[meio] += np.diag([1.0, 0, 0, 0]) * 1e5
    tri = {i: list(t) for i, t in enumerate(T.tolist())}
    de = [set() for _ in range(n)]
    for i, t in tri.items():
        for v in t:
            de[v].add(i)
    viz = lambda v: {w for i in de[v] for w in tri[i]} - {v}  # noqa: E731
    h, sel = [], np.zeros(n, int)

    def poe(a):
        for b in viz(a):
            for s, d in ((a, b), (b, a)):
                if fixo[s] or (meio[s] and not meio[d]):
                    continue
                p = np.r_[X[d], 1]
                c = p @ (Q[s] + Q[d]) @ p + 1e-3 * ((X[s] - X[d]) ** 2).sum() * pe.min()
                heapq.heappush(h, (c, s, d, sel[s], sel[d]))
    for a in range(n):
        poe(a)
    while len(tri) > alvo and h:
        c, s, d, u, v = heapq.heappop(h)
        if u != sel[s] or v != sel[d] or not de[s] or not de[d] or d not in viz(s):
            continue
        comuns = viz(s) & viz(d)
        faces2 = de[s] & de[d]
        if len(comuns) != len(faces2):                                 # fecharia um buraco ou dobrava a malha
            continue
        ruim = False
        for i in de[s] - de[d]:
            t = tri[i]
            p = X[t]
            q = X[[d if w == s else w for w in t]]
            a, b = np.cross(p[1] - p[0], p[2] - p[0]), np.cross(q[1] - q[0], q[2] - q[0])
            la, lb = np.linalg.norm(a), np.linalg.norm(b)
            if lb < 1e-6 or a @ b < .35 * la * lb or lb < .04 * max(((q[0] - q[1]) ** 2).sum(), ((q[1] - q[2]) ** 2).sum(), ((q[2] - q[0]) ** 2).sum()):
                ruim = True
                break
        if ruim:
            continue
        for i in list(faces2):
            for w in tri[i]:
                de[w].discard(i)
            del tri[i]
        for i in list(de[s]):
            tri[i] = [d if w == s else w for w in tri[i]]
            de[d].add(i)
        de[s] = set()
        Q[d] += Q[s]
        sel[d] += 1
        poe(d)
    T = np.array(list(tri.values()))
    us, inv = np.unique(T, return_inverse=True)
    return X[us], inv.reshape(-1, 3)


def _pinta_orbita(leva, X, F):
    """A parede da órbita é escura até à beira."""
    M = Malha(X, F)
    ce = X[M.F].mean(1)
    ce[:, 0] = np.abs(ce[:, 0])
    k = ce - K.ORB * LIMPO
    fu = k @ K.ORD
    ra = np.linalg.norm(k - fu[:, None] * K.ORD, axis=1)
    esc = (ra < 36) & (fu < 7) & (fu > -80)
    return [Parte(n, CORPO, c, leva.malha(_so(X, M.F[q]).marca("cranio")), {"Head": 1}, quina=75) for n, c, q in (("cranio", "osso", ~esc), ("orbitas", "negro", esc))]


def _so(V, F):
    us, inv = np.unique(F, return_inverse=True)
    return Malha(V[us], inv.reshape(-1, 3))


def _queixada():
    """`queixada_b` do conceito, com a beira de baixo 0,03 mais alta atrás."""
    y, v = np.linspace(-352, 74, 170), np.linspace(0, 1, 80)
    kt = [-352, -300, -200, -80, 0, 40, 74]
    x = np.interp(y, kt, [22, 31, 46, 66, 80, 86, 88])
    zt = np.interp(y, kt, [-58, -52, -46, -42, -34, 6, 40])
    zb = np.interp(y, kt, [-80, -82, -84, -90, -144 + ANGULO, -142 + ANGULO, -112 + ANGULO * .5])
    k = 13 * (1 - np.abs(v - .52) / .52)
    G = np.stack([x[:, None] + k[None] - 9 * v[None], np.repeat(y[:, None], 80, 1), zt[:, None] + (zb - zt)[:, None] * v[None]], -1)
    c = Carta(G, np.stack([0 * y, y, (zt + zb) / 2], -1)[:, None], 40)
    pol = [(-348, -60), (-300, -54), (-200, -49), (-90, -45), (-14, -42), (18, -12), (34, 28), (66, 30), (66, -50 + ANGULO * .5), (54, -104 + ANGULO * .8), (16, -137 + ANGULO), (-34, -127 + ANGULO), (-110, -86), (-200, -81), (-300, -80), (-348, -76)]
    return chapa(c, lambda q: forma(q.y, q.z, pol, 7), esp=6, rolo=5, chanfro=11, cai=4, martelo=.3)


def queixada(leva):
    M = limpa(_queixada, n=vs(20, 11), miolo=vs(10, 3), aros=vs(2, 1))
    r = [Parte(f"queixada_{l}", CORPO, "ferro", leva.malha(q), {"Head": 1}) for l, q in (("E", M), ("D", M.espelho()))]
    ce = np.array([(0, 66, -48), (0, -40, -68), (0, -160, -66), (0, -262, -64)], float)
    sec = [[(a * math.cos(q), b * math.sin(q)) for q in np.linspace(0, 2 * math.pi, vs(6, 4), endpoint=False)] for a, b in ((66, 40), (56, 32), (38, 20), (24, 11))]
    r.append(Parte("goela", CORPO, "negro", leva.malha(vara(ce, np.repeat([[0, 0, 1.0]], 4, 0), sec)), {"Head": 1}, quina=80))
    return r


def brasas(e, leva):
    """Brasa funda nas órbitas, atrás e em baixo; sob os dentes; e nas costas, dentro de uma cova escura."""
    r = []
    for s, l in ((1, "E"), (-1, "D")):
        o = K.ORB * [s, 1, 1.2]
        d = unit(K.ORD * [s, 1, 1])
        c = o - d * 14 + A3(6 * s, 8, -24)                              # pousada no fundo da órbita, junto à beira de baixo: é o que se vê de frente e do alto
        r.append(Parte("brasa_olho_" + l, CORPO, "brasa", leva.malha(pedra(c, (22, 24, 18), 4, 1)), {"Head": 1}, quina=80))
    r.append(Parte("brasa_dentes", CORPO, "brasa", leva.malha(pedra((0, -124, -40), (35, 112, 11), 4, vs(1, 0))), {"Head": 1}, quina=20))
    p, n = tronco("tras").perto((-P.COVA1[0], 130, P.COVA1[1]))
    r += um(e, "brasa_costas", CORPO, "brasa", pedra(p - n * 30, (62, 20, 80), 5, vs(1, 0)), "Spine2", quina=20)
    x = unit(np.cross((0, 0, 1), n))
    q = np.linspace(0, 2 * math.pi, 10, endpoint=False)
    aro = [p + x * 100 * math.cos(a) + A3(0, 0, 118) * math.sin(a) - n * 4 for a in q]
    V = np.array(aro + [p - n * 62])
    F = [(i, (i + 1) % 10, 10) for i in range(10)]
    r += um(e, "cova_costas", CORPO, "negro", Malha(V, F), "Spine2")
    return r


# --------------------------------------------------------------------------
# Elmo e camal
# --------------------------------------------------------------------------
def elmo(e):
    r = um(e, "elmo", CORPO, "ferro", anel(S.elmo_b, colunas=vs(12, 8), linhas=4, pos=vs((.25, .5, .72, .87), (.4, .8)), aros=vs(2, 1), cima=False), "Head")
    c = revolto([(1676, 0, -46, 76, 70, 70), (1640, 0, -42, 73, 67, 72), (1606, 0, -34, 77, 70, 78), (1580, 0, -30, 92, 78, 88), (1556, 0, -27, 138, 92, 100), (1536, 0, -26, 168, 100, 104)][::-1], passo=2.2)
    m, n = c.g.shape[:2]
    li, co = np.linspace(0, m - 1, vs(6, 4)).astype(int), np.linspace(0, n - 1, vs(14, 10), endpoint=False).astype(int)
    G = c.g[li][:, co]
    F = []
    p = len(co)
    for i in range(len(li) - 1):
        for j in range(p):
            a, b, d, f = i * p + j, i * p + (j + 1) % p, (i + 1) * p + (j + 1) % p, (i + 1) * p + j
            F += [(a, b, d), (a, d, f)] if (i + j) % 2 else [(a, b, f), (b, d, f)]
    M = Malha(G.reshape(-1, 3), F)
    cr = np.cross(M.V[M.F[:, 1]] - M.V[M.F[:, 0]], M.V[M.F[:, 2]] - M.V[M.F[:, 0]])
    if (cr * (M.V[M.F].mean(1) - [0, -35, 1600])).sum() < 0:
        M.F = M.F[:, ::-1]
    M = assenta(e, M, "Neck")
    z = M.V[:, 2]
    h, s = liso(1.725, 1.765, z), liso(1.695, 1.645, z)
    r.append(Parte("camal", CORPO, "malha", M, {"Head": h, "Neck": (1 - h) * (1 - s), "Spine2": s}, quina=80))
    return r


# --------------------------------------------------------------------------
# Crina: mechas de fita grossa, com aresta e ponta
# --------------------------------------------------------------------------
def mecha(pts, raios, linhas=7, achata=.42, torce=0.0, ref=(0, 1, 0), sem=0, lados=3, racha=1):
    """pts (k x 3, m); raios na raiz, a meio e na ponta. racha: em quantas fiadas do fim a mecha se abre em duas pontas desiguais. Secção em lâmina: duas faces por fora com aresta, uma por dentro (na leve
    não há a de dentro: o material é de duas faces)."""
    rg = np.random.default_rng(sem)
    c = C.curva(np.asarray(pts, float) * 1000, 6) / 1000
    t = np.linspace(0, 1, linhas) ** .92
    c = reparte(c, t)
    R = np.interp(t, [0, .22, .50, .78, .93, 1], [raios[0], raios[1], raios[1] * .80, raios[1] * .42, raios[1] * .17, raios[2]])
    R = R * (1 + rg.uniform(-.08, .08, linhas))
    T = unit(np.gradient(c, axis=0))
    N = unit(np.asarray(ref, float) - T * (T @ np.asarray(ref, float))[:, None])
    B = np.cross(T, N)
    an = torce * t + rg.uniform(-.25, .25)
    N = N * np.cos(an)[:, None] + B * np.sin(an)[:, None]
    f = rg.uniform(-.35, .35)
    if lados == 3:
        sec = np.array([(-1, -.25), (f, 1), (1, -.25)])
    else:
        sec = np.array([(-1, -.2), (-.35, .8), (.4, 1), (1, -.2)])
    M = vara(c, N, np.array([sec * [q, q * achata] for q in R]), tampa=(False, True), aberta=bool(vs(0, 1)))
    t = np.repeat(t, len(sec)).tolist() + [1.0]
    return (M, t) if lados != 3 or not racha else _abre_ponta(M, t, linhas, racha, unit(np.cross(T, N)), T, rg)


def _abre_ponta(M, t, linhas, racha, B, T, rg):
    """Abre a mecha em duas pontas pela aresta do meio: uma fica mais curta e afasta-se. A face de dentro sai desse troço, por isso não custa triângulos."""
    V, F, T_ = M.V.copy(), M.F.copy(), M.T
    m = linhas - 1 - racha                                            # última fiada inteira
    fim = 3 * linhas
    col = np.where(F == fim, -1, F % 3)
    solta = (F // 3 > m).any(1)
    fica = ~(solta & (col == 0).any(1) & (col == 2).any(1))
    F, T_, col, solta = F[fica], T_[fica], col[fica], solta[fica]
    dir_ = solta & (col == 2).any(1)
    velhos = [3 * i + 1 for i in range(m + 1, linhas)] + [fim]
    novo = {v: len(V) + k for k, v in enumerate(velhos)}
    V, t = np.vstack([V, V[velhos]]), t + [t[v] for v in velhos]
    F[dir_] = np.vectorize(lambda v: novo.get(v, v))(F[dir_])
    larg = np.linalg.norm(V[3 * m + 2] - V[3 * m])
    curta, abre = rg.integers(2), rg.uniform(.25, .55, 2) * larg
    comp = np.linalg.norm(V[fim] - V[3 * m + 1]) * rg.uniform(.22, .40)
    for i in list(range(m + 1, linhas)) + [linhas]:
        k = (min(i, linhas - 1) - m + (i == linhas) * .0) / racha
        j = min(i, linhas - 1)
        for l in (0, 1):
            vs_ = ([fim] if l == 0 else [novo[fim]]) if i == linhas else ([3 * i, 3 * i + 1] if l == 0 else [novo[3 * i + 1], 3 * i + 2])
            V[vs_] += (l * 2 - 1) * B[j] * abre[l] * k - (l == curta) * T[j] * comp * k
    return Malha(V, F, T=T_), t




def alto_do_cranio(y):
    return 1.2 * np.interp(y, [f[0] for f in K.FATIAS], [f[1][0][1] for f in K.FATIAS])


def crista(leva):
    """Crina curta em pé no alto do crânio, em leque desigual: cinco fiadas de mechas que se cobrem, as do meio mais altas.
    Cheia mas contida: 0,12 de largo e até 0,045 acima da nuca."""
    rg = np.random.default_rng(11)
    out = []
    filas = ((0, 1.0, 5, 8), (1, .95, 5, 12), (-1, .95, 5, 12)) if vs(0, 1) else ((0, 1.0, 9, 9), (1, .95, 8, 10), (-1, .95, 8, 10), (1, .62, 6, 18), (-1, .62, 6, 18))      # lado, altura, mechas, x da raiz
    for fi, (l, k, n, raiz) in enumerate(filas):
        for i, y in enumerate(np.linspace(4, 186, n) + (0, 9, 14, 4, 17)[fi]):
            u = i / (n - 1)
            alt = k * ALTA * (.66 + .34 * math.sin(math.pi * (.20 + .60 * u))) * rg.uniform(.76, 1.10)
            z = lambda q: float(alto_do_cranio(min(y + q, 205))) - max(0, y + q - 200) * 1.9  # noqa: E731
            x, a = l * raiz, l * rg.uniform(12, 22) + rg.uniform(-9, 9) * (1 if fi == 0 else .4)
            pe = max(0, 1 - 1.7 * u) * rg.uniform(.35, .9) * (1 if fi < 3 else .4)   # as da frente ficam em pé, com a ponta para cima; as outras deitam-se
            cai = rg.uniform(.9, 1.5) * (1 - .42 * u)
            baixa = 0 if fi < 3 else 10                                     # as de fora caem para os lados do crânio
            deita = [(x * .8, y - 8, z(-8) - 12), (x + a * .3, y + 4, z(4) + alt * .55), (x + a * .7, y + 24 * cai, z(24 * cai) + alt * .98 - baixa * .3), (x + a, y + 58 * cai, z(58 * cai) + alt * .88 - baixa), (x + a * 1.15, y + 104 * cai, z(104 * cai) + alt * .42 - baixa * 1.6)]
            ergue = [(x * .8, y - 8, z(-8) - 12), (x + a * .3, y - 12, z(-8) + alt * .30), (x + a * .7, y - 6, z(0) + alt * .62), (x + a * 1.1, y + 8, z(8) + alt * .92), (x + a * 1.3, y + 32, z(30) + alt * 1.02)]
            pts = [leva(A3(*p) * (1 - pe) + A3(*q) * pe) for p, q in zip(deita, ergue)]
            out.append(mecha(pts, vs((.015, rg.uniform(.0105, .0195), .0005), (.020, rg.uniform(.021, .028), .0005)), vs(5 if fi < 3 else 4, 4), .30, rg.uniform(-.25, .25), ref=(l * 1.0 + .35 * (i % 2 - .5), -.5 * pe, .7), sem=i + 20 * fi, racha=2)[0])
    return [Parte("crista", CORPO, "crina", soma(out), {"Head": 1}, quina=100)]


def topete(leva):
    """Seis mechas desiguais, caídas entre as órbitas sem as tapar."""
    out, w = [], []
    fios = ((-26, 92, .0100, -9, .5), (-15, 158, .0140, 5, -.6), (-3, 112, .0085, -10, .9), (5, 176, .0130, 9, -.3), (17, 128, .0145, 4, .7), (27, 80, .0085, 12, -.8))
    if vs(0, 1):
        fios = ((-20, 110, .0170, -9, .4), (-6, 158, .0150, 3, -.4), (8, 176, .0150, 9, -.3), (21, 104, .0170, 9, .5))
    for i, (x, comp, r, ent, tor) in enumerate(fios):
        y = 58 - (i % 2) * 10
        pts = [(x * .7, y, 172), (x * .95, y - 26, 194 - (i % 3) * 4), (x + ent * .4, y - 26 - comp * .34, 190), (x + ent, y - 26 - comp * .68, 180 - .02 * comp), (x + ent * 1.9, y - 26 - comp, 172 - .05 * comp)]
        M, t = mecha([leva(p) for p in pts], (r * .9, r * 1.1, .0006), vs(6, 4), .42, tor, ref=(0, -.3, 1), sem=40 + i, racha=vs(2, 1))
        out.append(M)
        w += t
    w = np.clip((np.array(w) - .22) / .5, 0, 1)
    return [Parte("topete", CORPO, "crina", soma(out), {"Head": 1 - w, "sec_topete": w + 1e-9}, quina=100)]


def crina(e, leva):
    """Da nuca às espáduas, em cascata; cai para a esquerda dele e deixa a brasa à vista. Mechas compridas que acabam em fio,
    de larguras desiguais: as largas por baixo, as médias a cobrir as juntas, os fios por cima."""
    rg = np.random.default_rng(8)
    b = lambda x, y, z: assenta(e, Malha([(x, y, z)], [(0, 0, 0)]), "Spine2").V[0]  # noqa: E731
    n0, n1 = leva((0, 208, 122)), b(0, 116, 1560)
    out, t_, u_ = [], [], []

    def poe(u, x, comp, raio, fora, raiz=.40, sem=0, linhas=7, gira=.35):
        lado = np.sign(x) or 1
        a = n0 * (1 - u) + n1 * u + A3(0, .030, 0) * math.sin(math.pi * u) + A3(.012 * lado, fora * .3, 0)
        k = comp * .80 / .5
        dx = rg.uniform(-.014, .020) * lado
        v = .022 * liso(.55, .95, u)                                    # as de baixo passam por fora da manta
        pts = [a, a + A3(x * .34, .036 + fora + v, -.024 * k), a + A3(x * .80, .066 + fora + v, -.15 * k), a + A3(x * 1.16, .084 + fora + v + .010 * (1 - u), -.34 * k),
               a + A3(x * 1.20 + dx * .4, .102 + fora + v + .008 * (1 - u), -.58 * k), a + A3(x * 1.16 + dx, .124 + fora + v, -.84 * k)]
        M, t = mecha(pts, (raio * raiz, raio, .0005), linhas, .34, rg.uniform(-gira, gira), ref=(.30 * lado, 1, .1), sem=sem)
        out.append(M)
        t_.extend(t)
        u_.extend([u] * len(t))
    abre = lambda u: (.036 + .136 * (1 - u) ** .8 * min(1, .45 + 4 * u))  # noqa: E731
    n = vs(12, 9)
    for i in range(n):                                                # fundo: largas
        u = i / (n - 1)
        d = i % 4 == 2
        poe(u, -.42 * abre(u) if d else abre(u) * rg.uniform(.45, 1.05), rg.uniform(.42, .54) * (1 - .30 * u) * (.60 if d else 1), vs(1, 1.35) * rg.uniform(.030, .040), 0, sem=70 + i, linhas=vs(7, 5))
    n = vs(16, 8)
    for i in range(n):                                                # meio: a cobrir as juntas
        u = (i + .5) / n
        d = i % 5 == 3
        poe(u, -.36 * abre(u) if d else abre(u) * rg.uniform(.10, 1.12), rg.uniform(.38, .60) * (1 - .32 * u) * (.62 if d else 1), vs(1, 1.3) * rg.uniform(.016, .029), .010, sem=100 + i, linhas=vs(7, 5))
    for i in range(vs(3, 2)):                                         # a tapar a nuca
        x = (-24, 22, 0)[i]
        z = float(alto_do_cranio(188))
        a = leva((x, 178, z - 6 - abs(x) * .3))
        M, t = mecha([a, leva((x * 1.1, 200, z + 16 - abs(x) * .3)), leva((x * 1.2, 226, z - 6 - abs(x) * .5)), n0 + A3(x * .0010, .050, -.05), n0 + A3(x * .0013 + .02, .066, -.17), n0 + A3(x * .0014 + .04, .078, -.30)],
                     (.018, vs(.029, .042), .0005), vs(7, 6), .34, rg.uniform(-.2, .2), ref=(x * .01, 1, .5), sem=130 + i)
        out.append(M)
        t_.extend(t)
        u_.extend([0] * len(t))
    for i in range(vs(7, 3)):                                         # fios soltos: deitados na massa, sem saírem dela
        u = rg.uniform(.0, .85)
        d = i % 5 == 1
        poe(u, -.40 * abre(u) if d else abre(u) * rg.uniform(.0, .92), rg.uniform(.42, .66) * (1 - .32 * u) * (.6 if d else 1), vs(1, 1.6) * rg.uniform(.009, .014), .012, sem=170 + i, linhas=vs(8, 5), gira=.25)
    t, u = np.array(t_), np.array(u_)
    solto = liso(.42, .86, t)
    ponta = liso(.66, 1.0, t)
    he, sp = liso(.42, .10, u), liso(.52, .88, u)
    ne = 1 - he - sp
    raiz = {"Head": he, "Neck": ne, "Spine2": sp}
    # quatro influências: a raiz mistura duas, a ponta outras duas
    W = {o: w * (1 - solto) for o, w in raiz.items()}
    W["sec_crina_1"], W["sec_crina_2"] = solto * (1 - ponta), solto * ponta
    return [Parte("crina", CORPO, "crina", soma(out), W, quina=100)]


# --------------------------------------------------------------------------
# Encaixe `cabeca`
# --------------------------------------------------------------------------
def testeira(leva):
    M = limpa(S.testeira, n=vs(20, 13), miolo=vs(6, 3), aros=vs(2, 1), tol=.6)
    return [Parte("testeira", CABECA, "ferro", leva.malha(M), {"Head": 1})]


def nuca(e):
    r = []
    for k, o in enumerate(("Head", "Head", "Neck")):
        r += um(e, f"nuca_{k}", CABECA, "ferro_pardo" if k == 2 else "ferro", faixa(P.nuca1, k, colunas=8, linhas=1) if vs(0, 1) else limpa(P.nuca1, k, n=13, miolo=8, aros=3), o)
    return r


def corpo(e):
    leva = Cranio(e)
    return cranio(leva) + queixada(leva) + elmo(e) + brasas(e, leva) + crista(leva) + topete(leva) + crina(e, leva)


def cabeca(e):
    return testeira(Cranio(e)) + nuca(e)
