"""As peças do Caçador Sombrio, por encaixe. Medidas em metros, no descanso do modelo.

corpo: cara, olhos, máscara, capuz e gola      | peito: gibão com mangas, peitoral, lâminas, fechos, cintos, tira, língua, correia, broche, ombreira
capa: as duas folhas e a marca                 | bracos: luvas, braçal, punho | pernas: calças e coxotes | pes: botas, dobra, correia
"""
import math

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
from scipy import ndimage as ndi

import capa_fina as Cf
import esqueleto as E
import fina as Fi
import lua_nova as Ca
import vestes as Ve
from campo import liso
from cavalo import unit
from esqueleto import A3
from homem import Corpo
from parte import Parte, do_corpo, grade, para_fora, quatro, reduz, vs

LARGO = (160, .11)                                                     # vizinhos e raio (m) com que o ombro reparte os pesos
LADOS = ((1, "E", "Left"), (-1, "D", "Right"))


def rija(osso):
    return {osso: 1.0}


# --------------------------------------------------------------------------
# Ferramentas
# --------------------------------------------------------------------------
def tirada(nome, n, corta=None, lado=1, guarda=None):
    """Forma fina `nome` reduzida a n triângulos; corta(c) diz as faces que ficam."""
    V, N, F, q = Fi.forma_(nome)
    if corta is not None:
        V, N, F, q = Fi._so(V, N, F, q, corta(V[F].mean(1)))
    P, T = reduz(V, F, n, None if guarda is None else guarda(V))
    if lado < 0:
        return P * [-1, 1, 1], T[:, ::-1], (V * [-1, 1, 1], N * [-1, 1, 1], q)
    return P, T, (V, N, q)


def na_altura(x, z, alto):
    """Ponto à frente do peito a `alto` mm do corpo, com x e z do conceito (mm); devolve no modelo (m) com a normal."""
    c = Corpo(70)
    y = np.linspace(-270, 0, 541)
    h = c.h(np.stack([0 * y + x, y, 0 * y + z], 1).astype(np.float32))
    k = int(np.argmax(h < alto))
    p = A3(x, y[k], z)
    g = np.array([c.h((p + d)[None].astype(np.float32))[0] - c.h((p - d)[None].astype(np.float32))[0] for d in np.eye(3) * 8.])
    return E.sobe(p / 1000.), unit(g)


def junta(ms):
    V, F, k = [], [], 0
    for v, f in ms:
        V.append(v)
        F.append(np.asarray(f) + k)
        k += len(v)
    return np.vstack(V), np.vstack(F)


def _tri(f4):
    f4 = np.asarray(f4).reshape(-1, 4)
    return np.concatenate([f4[:, [0, 1, 2]], f4[:, [0, 2, 3]]])


def fita(p, n, larg, esp, fechada=False, pontas=True, perfil=None):
    """Correia: face de fora e as duas beiras. perfil = [(través de -1 a 1, altura em esp)]."""
    p, n = np.asarray(p, float), unit(np.asarray(n, float))
    k = len(p)
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0) if fechada else np.gradient(p, axis=0)
    b = unit(np.cross(unit(t), n))
    pf = np.array(perfil or [(-1, -.2), (-1, 1), (1, 1), (1, -.2)], float)
    V = (p[:, None] + b[:, None] * (pf[:, 0] * larg / 2)[None, :, None] + n[:, None] * (pf[:, 1] * esp)[None, :, None]).reshape(-1, 3)
    m = len(pf)
    i, j = np.meshgrid(np.arange(k if fechada else k - 1), np.arange(m - 1), indexing="ij")
    F = _tri(np.stack([i * m + j, i * m + j + 1, (i + 1) % k * m + j + 1, (i + 1) % k * m + j], -1))
    if pontas and not fechada:
        F = np.vstack([F, [(0, a, a + 1) for a in range(1, m - 1)], [((k - 1) * m, (k - 1) * m + a + 1, (k - 1) * m + a) for a in range(1, m - 1)]])
    return V, para_fora(V, F, np.repeat(p - n * .006, m, 0)[F[:, 0]])


def reamostra(p, n, k):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.linspace(0, s[-1], k)
    f = lambda X: np.stack([np.interp(t, s, X[:, c]) for c in range(3)], 1)  # noqa: E731
    return f(p), unit(f(n))


def aro(p, n, r, lados, chato=1.0):
    """Tubo fechado pelos pontos p, com a normal n (uma só)."""
    k = len(p)
    t = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0))
    b = unit(np.cross(t, n))
    q = np.arange(lados) * 2 * math.pi / lados + math.pi / lados
    V = (p[:, None] + b[:, None] * (np.cos(q) * r)[None, :, None] + np.asarray(n)[None, None] * (np.sin(q) * r * chato)[None, :, None]).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(k), np.arange(lados), indexing="ij")
    f = np.stack([i * lados + j, i * lados + (j + 1) % lados, (i + 1) % k * lados + (j + 1) % lados, (i + 1) % k * lados + j], -1).reshape(-1, 4)
    F = _tri(f)
    return V, para_fora(V, F, np.repeat(p, lados, 0)[np.r_[f[:, 0], f[:, 0]]])


def canto(a, b, r, n):
    out = []
    for cu, cv, a0 in ((a - r, b - r, 0), (r - a, b - r, 90), (r - a, r - b, 180), (a - r, r - b, 270)):
        for g in np.radians(a0 + np.linspace(0, 90, n)) if n > 1 else [math.radians(a0 + 45)]:
            out.append((cu + r * math.cos(g), cv + r * math.sin(g)))
    return np.array(out)


def fivela(c, n, ao_longo, larg, r, grande=False):
    """Moldura de ferro e fuzilhão. larg = medida da moldura de través à correia (m)."""
    n = unit(n)
    x = unit(np.asarray(ao_longo, float) - n * (np.asarray(ao_longo, float) @ n))
    y = np.cross(n, x)
    l, h = larg * .36, larg * .5
    c = np.asarray(c, float) + n * r * .9
    o = canto(l - r, h - r, larg * .13, vs(3 if grande else 2, 1))
    ms = [aro(c + o[:, :1] * x + o[:, 1:] * y, n, r, vs(5 if grande else 4, 3), .9)]
    if vs(1, 0):
        w = r * .8
        P = [c - x * (l - r) + n * r, c + x * (l + r * .6) + n * r * 1.5]
        V = np.vstack([[q - y * w - n * r * .6, q + n * r * .5, q + y * w - n * r * .6] for q in P])
        ms.append((V, np.array([(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4), (3, 4, 5)])))
        ms[-1] = V, para_fora(V, ms[-1][1], c - n * .01)
    return junta(ms)


def cravo(c, n, r, alto, k):
    x = unit(np.cross(n, (1, 0, 0) if abs(n[0]) < .9 else (0, 1, 0)))
    y = np.cross(n, x)
    q = np.arange(k) * 2 * math.pi / k
    d = x[None] * np.cos(q)[:, None] + y[None] * np.sin(q)[:, None]
    V = np.vstack([c + d * r, c + d * r * .62 + n * alto * .8, c + n * alto])
    i = np.arange(k)
    j = (i + 1) % k
    F = np.concatenate([np.stack([i, j, k + j], 1), np.stack([i, k + j, k + i], 1), np.stack([k + i, k + j, 0 * i + 2 * k], 1)])
    return V, para_fora(V, F, c - n * .01)


def afasta(p, cobre, folga=.005, alcance=.016, vezes=3, teto=.016):
    """Encolhe a parte p, pela sua própria normal, para debaixo das peças que a cobrem. cobre = [(V, F)]."""
    bs = [BVHTree.FromPolygons(np.asarray(V).tolist(), np.asarray(F).tolist()) for V, F in cobre]
    V, F = p.V.copy(), p.F
    fn = unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]))
    vn = np.zeros_like(V)
    for k in range(3):
        np.add.at(vn, F[:, k], fn)
    vn = unit(vn)
    ja = np.zeros(len(V))
    for _ in range(vezes):
        for b in bs:
            d = np.zeros(len(V))
            for w in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1 / 3, 1 / 3, 1 / 3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5)):
                w = np.array(w)
                X, N = np.einsum("c,fcx->fx", w, V[F]), unit(np.einsum("c,fcx->fx", w, vn[F]))
                for f, x, n in zip(F, X, N):
                    o = Vector(x + n * folga)                          # daqui para dentro: se bate numa peça virada para fora, estou alto de mais
                    c, m, _, h = b.ray_cast(o, Vector(-n), alcance + folga)
                    if c is None or np.array(m) @ n < .35:
                        continue
                    for k in np.flatnonzero(w > 0):
                        d[f[k]] = max(d[f[k]], h)
            d = np.minimum(d, teto - ja)
            ja += d
            V = V - vn * d[:, None]
    # onde o encolher dobrou a malha, os vértices voltam para o meio dos vizinhos
    for _ in range(12):
        m = (unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])) * fn).sum(1) < .15
        if not m.any():
            break
        so, n = np.zeros_like(V), np.zeros(len(V))
        for a, b in ((0, 1), (1, 2), (2, 0)):
            for x, y in ((F[:, a], F[:, b]), (F[:, b], F[:, a])):
                np.add.at(so, x, V[y])
                np.add.at(n, x, 1)
        k = np.setdiff1d(np.unique(F[m]), np.flatnonzero(ja == 0))     # só mexe no que já tinha encolhido
        V = V.copy()
        V[k] = .4 * V[k] + .6 * so[k] / n[k][:, None]
    p.V = V
    p.normais()
    return p


# --------------------------------------------------------------------------
# Corpo: cara, máscara, capuz
# --------------------------------------------------------------------------
def cara(e):
    V, N, F, q = Fi.forma_("cara")
    Vo, _, Fo, iris = Fi.forma_("olhos")
    ol = Vo[Vo[:, 0] > 0].mean(0)
    c = V[F].mean(1)
    k = (c[:, 1] < -.035) & (c[:, 2] > 1.60) & (c[:, 2] < ol[2] + .075) & (np.abs(c[:, 0]) < .092)
    V, N, F, q = Fi._so(V, N, F, q, k)
    ax, z = np.abs(V[:, 0]), V[:, 2]
    perto = np.exp(-(((ax - ol[0]) / .021) ** 2 + ((z - ol[2]) / .014) ** 2))
    nariz = np.exp(-((V[:, 0] / .016) ** 2 + ((z - ol[2] + .025) / .025) ** 2))
    g = np.clip(.22 + .72 * perto + .45 * nariz - .18 * liso(ol[2] - .050, ol[2] - .070, z), 0, .94)
    P, T = reduz(V, F, vs(2000, 640), g)
    r = [Parte("cara", "corpo", "pele", P, T, do_corpo(e, P, 4, .008, ("Head", "Neck")), (V, N, q), 75)]
    for s, l, _ in LADOS:
        m = (Vo[Fo].mean(1)[:, 0] * s > 0) & (Vo[Fo].mean(1)[:, 1] < np.median(Vo[:, 1]) + .002)
        P, T = reduz(Vo, Fo[m], vs(54, 16))
        r.append(Parte("olho_" + l, "corpo", "olhos", P, T, rija("Head"), None, 80))
    if vs(1, 0):
        r += sobrancelhas(V, F, ol)
    return r


def sobrancelhas(V, F, ol):
    b = BVHTree.FromPolygons(V.tolist(), F.tolist())
    r = []
    for s, l, _ in LADOS:
        L = []
        for u, dz, h in ((-.019, .0135, .0026), (-.009, .0152, .0034), (.004, .0175, .0031), (.016, .0180, .0023), (.027, .0140, .0008)):
            x = ol[0] + u
            for k in (-1, 1):
                p = Vector((s * x, -.25, ol[2] + dz + k * h))
                c, n, *_ = b.ray_cast(p, Vector((0, 1, 0)))
                L.append(np.array(c) - np.array([0, 1, 0]) * .0024)
        X = np.array(L)
        r.append(Parte("sobrancelha_" + l, "corpo", "sobrancelha", X, para_fora(X, _tri(grade(5, 2)), A3(0, .0, ol[2])), rija("Head"), None, 80))
    return r


def GOLA():
    return vs(36, 18), vs(9, 5)                                       # colunas, linhas


def _gola(nc, nl):
    """Gola em linhas certas, do alto à beira, com um lábio para dentro em cada ponta: a beira de cima sai a direito."""
    V, N, F, q = Fi.forma_("gola")
    b = BVHTree.FromPolygons(V.tolist(), F.tolist())
    O = A3(0, -.035, 1.555)
    D = V - O
    te, fi = np.arctan2(D[:, 0], -D[:, 1]), np.arctan2(D[:, 2], np.hypot(D[:, 0], D[:, 1]))
    th = np.linspace(-math.pi, math.pi, nc, endpoint=False)
    lim = np.array([np.quantile(fi[np.abs(np.angle(np.exp(1j * (te - t)))) < math.pi / nc], .003) for t in th])
    topo = Cf.alto_da_gola(th, V[:, 2].max())
    fundo = np.array([V[np.abs(np.angle(np.exp(1j * (te - t)))) < math.pi / nc, 2].min() for t in th])
    cabe = ndi.gaussian_filter1d(np.clip((topo - fundo - .022) / .070, .4, 1), 1, mode="wrap")      # nos ombros o pescoço da gola é mais curto
    desce = vs((0, .012, .026, .040, .055, .070), (0, .026, .054))     # as linhas do pescoço caem na crista e no fundo das dobras
    X = []
    for t, lo, al, ca in zip(th, ndi.gaussian_filter1d(lim, .7, mode="wrap"), topo, cabe):
        d = A3(math.sin(t), -math.cos(t), 0)
        for q_ in desce:
            z = al - q_ * ca
            for _ in range(25):                                       # a beira pode fugir ao raio: desce até acertar
                h = b.ray_cast(Vector(A3(0, O[1], z) + d * .30), Vector(-d), .28)[0]
                if h is not None:
                    break
                z -= .003
            X.append(np.array(h) * [1, 1, 0] + [0, 0, al - q_ * ca])
        hi = math.atan2(X[-1][2] - O[2], math.hypot(X[-1][0], X[-1][1] - O[1]))
        for g in np.linspace(0, 1, nl - len(desce) + 1)[1:]:
            for recuo in range(45):
                f = hi + (lo - hi) * (g - .02 * recuo * g)
                u = d * math.cos(f) + A3(0, 0, math.sin(f))
                h = b.ray_cast(Vector(O + u * .40), Vector(-u), .36)[0]
                if h is not None:
                    break
            X.append(np.array(h))
    X = np.array(X).reshape(nc, nl, 3)
    k = len(desce)                                                    # o tubo do pescoço sem covas de uma coluna só
    dd = np.stack([np.sin(th), -np.cos(th), 0 * th], 1)
    r = np.hypot(X[:, :k, 0], X[:, :k, 1] - O[1])
    r2 = ndi.gaussian_filter1d(r, .8, axis=0, mode="wrap")
    X[:, :k, :2] = dd[:, None, :2] * r2[..., None] + O[:2]
    cima, baixo = X[:, 0] - dd * .007 - [0, 0, .010], X[:, -1] - dd * .008 - [0, 0, .003]
    X = np.concatenate([cima[:, None], X, baixo[:, None]], 1)
    m = nl + 2
    i, j = np.meshgrid(np.arange(nc), np.arange(m - 1), indexing="ij")
    f4 = np.stack([i * m + j, (i + 1) % nc * m + j, (i + 1) % nc * m + j + 1, i * m + j + 1], -1)
    P, T = X.reshape(-1, 3), _tri(f4)
    c = P[T].mean(1)
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    meio = np.tile((j.reshape(-1) > 0) & (j.reshape(-1) < m - 2), 2)
    if ((n * (c - O)).sum(1) * meio).sum() < 0:
        T = T[:, ::-1]
    return P, T, (V, N, q)


def rente(e, P, maximo):
    """Capuz pequeno: nada fica a mais de `maximo` do crânio (a beira da frente, que faz a pala, não conta)."""
    b = BVHTree.FromPolygons(e.V0.tolist(), e.F.tolist())
    out = P.copy()
    for i, p in enumerate(P):
        if p[2] > 1.73 and p[1] > -.09:
            c, _, _, d = b.find_nearest(Vector(p))
            if d > maximo:
                out[i] = np.array(c) + (p - np.array(c)) * maximo / d
    return out


def capuz(e):
    """Casco do capuz, ponta tombada e gola. O capuz vai com a cabeça; a gola fica no tronco; a dobra entre os dois esconde a torção."""
    P, T, f = tirada("capuz", vs(1250, 360), guarda=lambda V: np.clip(.35 + .4 * liso(-.04, -.09, V[:, 1]), 0, 1))
    t = liso(1.625, 1.695, P[:, 2])
    T = T[P[T][:, :, 2].max(1) > 1.694]                                # o que nunca sai de dentro da gola
    k = 1 - .10 * liso(1.700, 1.680, P[:, 2])                          # o que fica dentro da gola recolhe
    P = (P + [0, .035, 0]) * np.c_[k, k, 0 * k + 1] - [0, .035, 0]
    P = rente(e, P, .029)
    r = [Parte("capuz", "corpo", "couro_capuz", P, T, {"Head": t, "Neck": 1 - t}, f, 60)]
    P, T, f = tirada("ponta", vs(190, 60))
    P = rente(e, P, .029)
    t = .9 * liso(1.845, 1.76, P[:, 2])
    r.append(Parte("capuz_ponta", "corpo", "couro_capuz", P, T, {"Head": 1 - t, "sec_capuz": t}, f, 60))
    P, T, f = _gola(*GOLA())
    t = .7 * liso(1.60, 1.69, P[:, 2])
    o = .85 * liso(-.09, -.17, P[:, 0]) * liso(1.625, 1.60, P[:, 2])   # a aba pousada na ombreira sobe com o ombro direito
    h = liso(1.625, 1.680, P[:, 2])                                    # o alto roda com a cabeça: assim nem o queixo nem o capuz o furam
    r.append(Parte("capuz_gola", "corpo", "couro_capuz", P, T, {"Head": h, "Neck": t * (1 - h), "Spine2": (1 - t) * (1 - h) * (1 - o), "RightShoulder": (1 - t) * (1 - h) * o}, f, 60))
    return r


def encosta(P, T, cara_, folga=.0016):
    """A beira de cima da máscara pousa na pele. Devolve a máscara e os pontos dessa beira."""
    from planta import _arestas
    e, f = _arestas(T)
    b = BVHTree.FromPolygons(cara_.V.tolist(), cara_.F.tolist())
    viva = e[f[:, 1] < 0]
    i = np.unique(viva)
    i = i[(P[i, 2] > 1.715) & (P[i, 1] < -.07)]
    P, antes = P.copy(), P.copy()
    for k in i:
        c, n, *_ = b.find_nearest(Vector(P[k]), .03)
        if c is not None:
            P[k] = np.array(c) + np.array(n) * folga
    viz = {}
    for a, c in e.tolist():                                            # a linha a seguir acompanha em parte
        for x, y in ((a, c), (c, a)):
            if y in i and x not in i:
                viz.setdefault(x, []).append(P[y] - antes[y])
    for x, q in viz.items():
        P[x] += np.mean(q, 0) * .45
    V = viva[np.isin(viva, i).all(1)]
    return P, np.vstack([P[V[:, 0]] * (1 - w) + P[V[:, 1]] * w for w in (0, .25, .5, .75, 1)])


def corpo(e):
    P, T, f = tirada("mascara", vs(320, 110), guarda=lambda V: .4 + .4 * np.exp(-(V[:, 0] / .012) ** 2))
    P = P + np.c_[0 * P[:, :1], .016 * liso(1.706, 1.672, P[:, 2]), 0 * P[:, :1]]      # o queixo recolhe por trás da gola
    ca = cara(e)
    c = ca[0]
    V0 = c.V.copy()
    P, beira = encosta(P, T, c)
    afasta(c, [(P, T)], .005, teto=.024)
    b = BVHTree.FromPolygons(P.tolist(), T.tolist())                   # a pele que a máscara tapa sai; a da beira fica, e fecha a fresta
    d = np.min([np.linalg.norm(V0 - q, axis=1) for q in beira], 0)
    tapa = np.array([b.ray_cast(Vector(v + [0, .035, 0]), Vector((0, -1, 0)), .07)[0] is not None for v in c.V])
    c.V[tapa] += [0, .009, 0]                                          # a que fica meio tapada recua: a asa do nariz furava a máscara
    c.V = V0 + (c.V - V0) * liso(.004, .012, d)[:, None]
    c.F = c.F[~(tapa & (d > .013))[c.F].all(1)]
    c.normais()
    return ca + [Parte("mascara", "corpo", "couro_castanho", P, T, rija("Head"), f, 50)] + capuz(e)


# --------------------------------------------------------------------------
# Peito
# --------------------------------------------------------------------------
def pesos_gibao(e, P):
    """Tronco e mangas pelos pesos do corpo, com o cotovelo largo; as abas misturam anca e coxa e as rachas não misturam lados."""
    W = e.pesos(P, 24, .045)
    w = np.exp(-((np.abs(P[:, 0]) - .225) / .085) ** 2)[:, None]       # no ombro a passagem é mais larga: a lã faz curva
    W = W * (1 - w) + e.pesos(P, LARGO[0], LARGO[1]) * w
    i = e.i
    fora = [k for k, n in enumerate(e.nomes) if ("Hand" in n or "Leg" in n or "Foot" in n or "Toe" in n or n == "Head")]
    W[:, fora] = 0
    W += 1e-9 * (np.arange(W.shape[1]) == i["Spine2"])
    W /= W.sum(1, keepdims=True)
    for k, _, L in LADOS:
        x = P[:, 0] * k
        a, b = i[L + "Arm"], i[L + "ForeArm"]
        so = W[:, a] + W[:, b]
        t = liso(.501 - .085, .501 + .085, x)
        W[:, a], W[:, b] = so * (1 - t), so * t
    z = P[:, 2]
    aba = liso(1.045, .885, z) ** 1.1
    cos_ = liso(1.16, 1.06, z)                                         # o cós vai com a bacia
    H = np.zeros_like(W)
    H[:, i["Hips"]] = 1
    W = W * (1 - cos_[:, None]) + H * cos_[:, None]
    frente = liso(-.022, -.046, P[:, 1])
    meio = np.where(P[:, 1] < -.03, -.014, 0.)
    larg = np.where(P[:, 1] < -.03, np.interp(z, [.985, 1.06], [.0005, .05]), .07)
    esq = np.clip(.5 + (P[:, 0] - meio) / (2 * larg), 0, 1)
    c = aba * (.60 * frente + .35 * (1 - frente))
    W *= (1 - c)[:, None]
    W[:, i["LeftUpLeg"]] += c * esq
    W[:, i["RightUpLeg"]] += c * (1 - esq)
    return {n: W[:, j] for j, n in enumerate(e.nomes) if W[:, j].max() > .01}


def pesos_peito(e, P):
    """Couraça: só coluna, nunca o braço."""
    return do_corpo(e, P, 24, .05, ("Spine1", "Spine2"))


def ombro_redondo(V):
    """A lã fazia um bico por cima do ombro esquerdo: com a mão na anca via-se um canto."""
    d = np.array([0, .91, .41])                                        # com a mão na anca o braço roda: é a parte de trás que fica em cima
    w = np.exp(-((V[:, 0] - .268) / .036) ** 2) * liso(.030, .068, (V - [0, -.020, 1.527]) @ d)
    V = V - .018 * w[:, None] * d
    return V


def tronco(e):
    def g(V):
        ax = np.abs(V[:, 0])
        sov = np.exp(-(((ax - .225) / np.where(V[:, 0] > .225, .10, .07)) ** 2 + ((V[:, 2] - 1.50) / .13) ** 4))
        cot = np.exp(-((ax - .501) / .07) ** 2)
        tapado = (np.abs(V[:, 0]) < .15) * (V[:, 1] < -.05) * (V[:, 2] > 1.2) * (V[:, 2] < 1.5)
        return np.clip(.36 + .55 * sov + .22 * cot + .15 * liso(1.0, .9, V[:, 2]) - .35 * tapado, 0, 1)
    P, T, f = tirada("gibao", vs(2850, 800), None, 1, g)
    P, f = ombro_redondo(P), (ombro_redondo(f[0]), *f[1:])
    k = liso(1.600, 1.635, P[:, 2]) * (np.abs(P[:, 0]) < .12)          # o colarinho fica por dentro da gola do capuz
    P = (P + [0, .03, 0]) * np.c_[1 - .12 * k, 1 - .12 * k, 0 * k + 1] - [0, .03, 0]
    P[:, 2] = np.where(P[:, 2] > 1.625, 1.625 + .15 * (P[:, 2] - 1.625), P[:, 2])
    r = [Parte("gibao", "peito", "ardosia", P, T, pesos_gibao(e, P), f, 75)]
    P, T, f = tirada("gola_la", vs(120, 44))
    P[:, 2] = np.where(P[:, 2] > 1.620, 1.620 + .15 * (P[:, 2] - 1.620), P[:, 2])      # não passa do pescoço: a virar a cabeça furava a gola do capuz
    P[:, :2] = (P[:, :2] + [0, .03]) * .90 - [0, .03]
    t = liso(1.60, 1.65, P[:, 2])
    r.append(Parte("gola_la", "peito", "ardosia", P, T, {"Spine2": 1 - t, "Neck": t}, f, 75))
    P, T, f = tirada("carcela", vs(90, 30))
    r.append(Parte("carcela", "peito", "couro_castanho", P, T, pesos_gibao(e, P), f, 50))
    P, T, f = tirada("peitoral", vs(540, 160))
    r.append(Parte("peitoral", "peito", "couro_peitoral", P, T, pesos_peito(e, P), f, 50))
    for k in (0, 1):
        P, T, f = tirada(f"lamina_{k}", vs(180, 60))
        W = pesos_peito(e, P) if k == 0 else do_corpo(e, P, 24, .05, ("Spine", "Hips"))
        r.append(Parte(f"peitoral_lamina_{k}", "peito", "couro_peitoral", P, T, W, f, 50))
    return r


def fechos(e):
    """Três correias rijas do lado direito, cada uma com a sua fivela."""
    pe, r = Corpo(70), []
    for i, z in enumerate((1362, 1296, 1230)):
        P, _ = Ve._volta(pe, z, np.linspace(-38, 46, 12), 30)
        g = np.array([pe.assenta(p, 32)[1][0] for p in P])
        p, n = reamostra(E.sobe(P / 1000.), g, vs(8, 4))
        r.append(Parte(f"correia_lado_{i}", "peito", "couro_castanho", *fita(p, n, .030, .005), rija("Spine1"), None, 50))
        r.append(Parte(f"fivela_lado_{i}", "peito", "ferro", *fivela(E.sobe(P[6] / 1000.) + g[6] * .005, g[6], P[7] - P[5], .048, .0036), rija("Spine1"), None, 50))
    return r


def _anel(nome, zq, meia_, n, perfil):
    """Cinto: anel de n lados que assenta por fora da forma fina."""
    V, N, F, q = Fi.forma_(nome)
    b = BVHTree.FromPolygons(V.tolist(), F.tolist())
    an = np.linspace(0, 2 * math.pi, n, endpoint=False) + math.pi / n
    raio = np.full((len(perfil), n), np.nan)
    for j, a in enumerate(an):
        x = math.sin(a) * .17
        for i, (dz, _) in enumerate(perfil):
            for _ in range(5):
                z = zq(x) + np.clip(dz, -.85, .85) * meia_
                h = [b.ray_cast(Vector(A3(0, -.030, z) + A3(math.sin(a + o), math.cos(a + o), 0) * .36), Vector(-A3(math.sin(a + o), math.cos(a + o), 0)))[3] for o in (-.07, 0, .07)]
                h = [.36 - y for y in h if y is not None and y < .30]
                if h:
                    raio[i, j] = max(h[len(h) // 2], np.mean(h)) + .0008
                    x = math.sin(a) * raio[i, j]
    X = np.zeros((len(perfil), n, 3))
    for i, (dz, alto) in enumerate(perfil):
        v = np.isfinite(raio[i])
        k = np.flatnonzero(v)
        r = np.interp(np.arange(n), np.r_[k - n, k, k + n], np.tile(raio[i][v], 3))      # onde outra peça o tapa, segue a volta
        r = np.maximum(r, np.median([np.roll(r, 1), r, np.roll(r, -1)], 0))
        for j, a in enumerate(an):
            d = A3(math.sin(a), math.cos(a), 0)
            X[i, j] = A3(0, -.030, zq(d[0] * r[j]) + dz * meia_) + d * (r[j] + alto)
    X = X.reshape(-1, 3)
    return X, para_fora(X, _tri(grade(len(perfil), n, True)), A3(0, -.03, 1.09)), (V, N, q)


def cintos(e):
    pf0 = vs([(-1, -.007), (-1, 0), (-.5, .001), (.5, .001), (1, 0), (1, -.007)], [(-1, -.004), (-1, 0), (1, 0)])
    pf1 = vs([(-1, -.007), (-1, 0), (1, 0), (1, -.007)], [(-1, -.003), (-1, 0), (1, 0)])
    X, F, f = _anel("cinto_0", lambda x: 1.143 + .03 * x, .040, vs(26, 14), pf0)
    r = [Parte("cinto_largo", "peito", "couro_castanho", X, F, rija("Hips"), f, 60)]
    zq = lambda x: float(E.sobe(A3(0, 0, 1.030 + .26 * x - .2 * x * x))[2])  # noqa: E731
    X, F, f = _anel("cinto_1", zq, .0225, vs(26, 14), pf1)
    r.append(Parte("cinto_estreito", "peito", "couro_castanho", X, F, rija("Hips"), f, 60))
    for nome, (x, y, z, al), ao, la, gr in (("fivela_0", (-8, -200, 1100, 38), (1, 0, 0), .112, .0062), ("fivela_1", (-96, -170, 1003, 44), (.95, 0, .28), .066, .0046)):
        p, n = Corpo(70).assenta((x, y, z), al)
        r.append(Parte(nome, "peito", "ferro", *fivela(E.sobe(p[0] / 1000.), n[0], ao, la, gr, True), rija("Hips"), None, 50))
    if vs(1, 0):
        for i, x in enumerate((52, 74, 96)):
            p, n = Corpo(70).assenta((x, -190, 1103), 38)
            r.append(Parte(f"fivela_cravo_{i}", "peito", "ferro", *cravo(E.sobe(p[0] / 1000.), n[0], .006, .004, 5), rija("Hips"), None, 50))
    a, n = Corpo(70).assenta([(-112, -165, 998), (-128, -150, 985), (-138, -148, 950), (-142, -146, 900), (-150, -142, 840)], 46)
    a = a + np.array([0, 0, 6, 14, 22])[:, None] * n
    p, n = reamostra(E.sobe(a / 1000.), n, vs(9, 4))
    r.append(Parte("cinto_tira", "peito", "couro_castanho", *fita(p, n, .042, .006), rija("sec_tira"), None, 50))
    return r


def broche(e):
    r = []
    P, T, f = tirada("lingua", vs(150, 52))
    r.append(Parte("lingua", "peito", "prata", P, T, pesos_gibao(e, P), f, 60))      # como a manga que tem por baixo
    a, n = Corpo(70).assenta([(6, -165, 1432), (-40, -150, 1458), (-96, -128, 1494), (-140, -90, 1528), (-170, -30, 1548), (-186, 30, 1552)], 39)
    p, m = reamostra(E.sobe(a / 1000.), n, vs(9, 5))
    V, F = fita(p, m, .040, .006)
    r.append(Parte("correia_capa", "peito", "couro_castanho", V, F, pesos_peito(e, V), None, 50))
    b, m = Corpo(70).assenta([(-64, -140, 1472)], 43)
    V, F = fivela(E.sobe(b[0] / 1000.), m[0], a[2] - a[1], .052, .0040)
    r.append(Parte("fivela_capa", "peito", "ferro", V, F, {o: float(w[0]) for o, w in pesos_peito(e, b / 1000. + [0, 0, .043]).items()}, None, 50))
    # broche: aro de sete lados, placa de chifre com o corte, fundo de luar
    from forja import _recua
    g = math.radians(Ca.GR)
    R = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]])
    ch = np.array(Ca.CHAPA, float)
    den = np.array(_recua(Ca.CHAPA, 15.), float)
    co = Fi._clipa(np.array(Ca.CORTE, float) @ R.T, np.array(_recua(Ca.CHAPA, 18.), float))
    em = lambda q, al: np.array([na_altura(Ca.CX + x, Ca.CZ + z, al)[0] for x, z in q])  # noqa: E731
    k = len(ch)
    pr = np.array(_recua(Ca.CHAPA, 5.), float)
    an = vs([(ch, 38), (ch, 54), (pr, 58), (den, 57), (den, 52)], [(ch, 42), (ch, 54), (pr, 58), (den, 52)])
    V = np.vstack([em(q, al) for q, al in an])
    i = np.arange(k)
    F = np.vstack([_tri(np.stack([a_ * k + i, a_ * k + (i + 1) % k, (a_ + 1) * k + (i + 1) % k, (a_ + 1) * k + i], 1)) for a_ in range(len(an) - 1)])
    c0 = na_altura(Ca.CX, Ca.CZ, 20)[0]
    F = para_fora(V, F, c0)
    r.append(Parte("broche_aro", "peito", "ferro", V, F, rija("Spine2"), None, 35))
    V2 = np.vstack([em(den, 53), em(co, 54), em(co, 48)])
    tr = tessellate_polygon([[Vector((x, z, 0)) for x, z in den], [Vector((x, z, 0)) for x, z in co]])
    m = len(co)
    j = np.arange(m)
    F2 = np.vstack([np.array(tr), _tri(np.stack([k + j, k + (j + 1) % m, k + m + (j + 1) % m, k + m + j], 1))])
    F2[:len(tr)] = para_fora(V2, F2[:len(tr)], c0)
    w = F2[len(tr):]
    nn = np.cross(V2[w[:, 1]] - V2[w[:, 0]], V2[w[:, 2]] - V2[w[:, 0]])
    F2[len(tr):] = np.where(((nn * (V2[w].mean(1) - V2[k:k + m].mean(0))).sum(1) > 0)[:, None], w[:, ::-1], w)      # paredes do corte olham para dentro
    r.append(Parte("broche_placa", "peito", "chifre", V2, F2, rija("Spine2"), None, 30))
    V3 = em(co, 48.2)
    F3 = para_fora(V3, np.array(tessellate_polygon([[Vector((x, z, 0)) for x, z in co]])), c0)
    r.append(Parte("broche_luz", "peito", "luar", V3, F3, rija("Spine2"), None, 60))
    return r


def ombreira(e):
    r = []
    for k, (o, n) in enumerate((("sec_ombro_D", vs(330, 120)), ("sec_ombro_D", vs(280, 96)), ("RightArm", vs(240, 90)))):
        P, T, f = tirada(f"ombro_{k}", n, None, -1)
        W = rija(o)
        if k == 0:                                                    # a ponta que entra na gola fica com a clavícula: rija, subia 40 mm e furava a gola
            t = liso(-.175, -.265, P[:, 0])
            W = {o: t, "RightShoulder": 1 - t}
        r.append(Parte(f"ombreira_{k}", "peito", "couro_negro", P, T, W, f, 50))
        if k == 0:
            afasta(r[-1], [_gola(*GOLA())[:2]], .010, .020, teto=.020)      # folga para a gola do jogo, que passa por cima
    if vs(1, 0):
        p = Ve.rebites_ombreira()
        for i in range(4):                                            # os dois de dentro ficam debaixo da gola
            V = p.V[i * 120:(i + 1) * 120] * [-1, 1, 1] / 1000.
            N = p.N[i * 120:(i + 1) * 120] * [-1, 1, 1]
            c = E.sobe(V.mean(0))
            t = float(liso(-.175, -.265, c[0])) if i < 2 else 1.
            r.append(Parte(f"ombreira_cravo_{i}", "peito", "ferro", *cravo(c - unit(N.mean(0)) * .002, unit(N.mean(0)), .0085, .006, 6), {"sec_ombro_D": t, "RightShoulder": 1 - t}, None, 50))
    q = np.linspace(-2.5, 2.5, vs(12, 7))
    c = E.sobe(A3(-.288, -.020, 1.486))
    n = np.stack([0 * q, np.sin(q + math.pi), np.cos(q + math.pi)], 1)
    V, F = fita(c + n * .064, n, .030, .005, pontas=False)
    r.append(Parte("correia_ombreira", "peito", "couro_castanho", V, F, rija("RightArm"), None, 50))
    return r


def peito(e):
    r = tronco(e) + fechos(e) + cintos(e) + broche(e) + ombreira(e)
    de = lambda *ns: [(p.V, p.F) for p in r if p.nome.startswith(ns)]  # noqa: E731
    g = next(p for p in r if p.nome == "gibao")
    afasta(g, de("peitoral", "cinto_largo", "cinto_estreito", "ombreira_2", "lingua", "correia_capa"), .005)
    for k in (1, 0):                                                  # cada lâmina passa por baixo da de cima
        la = next(p for p in r if p.nome == f"peitoral_lamina_{k}")
        afasta(la, [(p.V, p.F) for p in r if p.nome in ("peitoral", "cinto_largo", *(("peitoral_lamina_0",) if k else ()))], .003)
    afasta(g, de("peitoral_lamina"), .004)
    return r


# --------------------------------------------------------------------------
# Capa
# --------------------------------------------------------------------------
def pesos_capa(x, z, lado):
    """100% `Spine2` de z 1,26 para cima; daí para baixo M, 1, 2 e 3. Abaixo da racha, cada aba só tem os ossos do seu lado."""
    a = liso(1.265, 1.185, z)
    b = liso(1.145, 1.045, z)
    c = liso(.890, .790, z)
    d = liso(.630, .530, z)
    dir_ = np.clip(.5 + x / .10, 0, 1)
    j = np.where(z < 1.10, (lado > 0) * 1.0, dir_)                     # 1 = esquerda
    t = liso(1.10, 1.16, z)
    j = np.where(z < 1.10, j, j * t + (1 - t) * np.clip(.5 + x / .012, 0, 1))
    out = {"Spine2": 1 - a, "sec_capa_M": a * (1 - b)}
    for L, w in (("E", j), ("D", 1 - j)):
        out[f"sec_capa_{L}1"] = a * b * (1 - c) * w
        out[f"sec_capa_{L}2"] = a * b * c * (1 - d) * w
        out[f"sec_capa_{L}3"] = a * b * c * d * w
    return out


def capa(e):
    c = Cf.capa()
    s, fe = c["s"], c["fenda"]
    U = np.array(vs(np.linspace(0, 1, 13), [0, .25, .5, .583, .667, .75, .833, 1.]))
    nc = len(U)
    n1, n2 = vs(11, 6), vs(18, 9)
    L = np.r_[np.linspace(s[0], s[fe], n1, endpoint=False), s[fe] + (s[-1] - s[fe]) * (1 - (1 - np.linspace(0, 1, n2 + 1)) ** 1.3)]      # mais linhas na ponta, que enrola
    nr = len(L)
    metades, finas = {}, {}
    for k, G in ((-1, c["E"]), (1, c["W"])):
        N = Cf._normal(G)
        z = G[..., 2]
        ub = np.linspace(0, 1, G.shape[1]) if k > 0 else np.linspace(1, 0, G.shape[1])
        corta = np.array([np.interp(-Cf.barra(ub[j], k), -np.minimum.accumulate(z[:, j]), s) for j in range(G.shape[1])])
        corta = ndi.gaussian_filter1d(corta, 2, mode="nearest")
        u = np.linspace(0, 1, G.shape[1]) if k > 0 else np.linspace(1, 0, G.shape[1])
        lis = np.stack([ndi.gaussian_filter(G[..., q], (2.0, vs(1.2, 2.4)), mode="nearest") for q in range(3)], -1)
        lis[:, [0, -1]] = G[:, [0, -1]]                                # as beiras ficam onde estão

        def em(A, uu, li, u=u):
            o = np.argsort(u)
            j = np.interp(uu, u[o], np.arange(len(u))[o])
            i = li / (s[1] - s[0])
            return np.stack([ndi.map_coordinates(A[..., q], [i, j], order=1, mode="nearest") for q in range(3)], -1)
        # a malha corta as curvas da forma fina: na cintura afasta-se um pouco, mais na leve; a marca não mexe
        lis[..., 1] += vs(.003, .011) * liso(.90, 1.02, z) * liso(1.27, 1.17, z)
        LL, UU = np.meshgrid(L, U, indexing="ij")
        # uma coluna segue o vinco da beira virada
        kc = vs(3, 1)
        a0, uc = (np.interp(L, s, x)[:, None] for x in c["vinco"][k])
        w = liso(.008, .026, a0)
        uc = U[kc] * (1 - w) + uc * w
        UU = np.where(UU <= U[kc], UU / U[kc] * uc, uc + (UU - U[kc]) / (1 - U[kc]) * (1 - uc))
        fim = np.interp(UU, *(lambda o: (u[o], corta[o]))(np.argsort(u)))
        LL = np.where(LL > s[fe], s[fe] + (LL - s[fe]) * (fim - s[fe]) / (s[-1] - s[fe]), LL)
        metades[k] = em(lis, UU.ravel(), LL.ravel()).reshape(nr, nc, 3), em(N, UU.ravel(), LL.ravel()).reshape(nr, nc, 3), UU, LL
        D = np.stack([ndi.zoom(G[..., q], (4, 2), order=3, mode="nearest", grid_mode=False) for q in range(3)], -1)
        finas[k] = D.reshape(-1, 3), Cf._normal(D).reshape(-1, 3), crista(D, k)
    fina = np.vstack([finas[k][0] for k in (-1, 1)]), np.vstack([finas[k][1] for k in (-1, 1)])
    fina = (*fina, np.concatenate([finas[k][2] for k in (-1, 1)]))
    r = []
    larg = Cf.meia(metades[1][0][..., 2].mean(1))[:, None]
    for nome, cor, i0, sinal in (("capa_fora", "couro_capa", 0, 1), ("capa_dentro", "prata", n1 - 1, -1)):
        V, F, W, T = [], [], {}, []
        for k in (-1, 1):
            X, N, UU, LL = metades[k]
            x = X if sinal > 0 else X - N * .004
            f = _tri(grade(nr - i0, nc)) + len(V) * (nr - i0) * nc
            V.append(x[i0:].reshape(-1, 3))
            F.append(f)
            w = pesos_capa(X[i0:, :, 0].ravel(), X[i0:, :, 2].ravel(), k)
            for o, q in w.items():
                W.setdefault(o, []).append(q)
            T.append(np.stack([k * (UU * larg * 1.25 + (.02 if sinal else 0)), -LL], -1)[i0:].reshape(-1, 2))
        V, F, T = np.vstack(V), np.vstack(F), np.vstack(T)
        W = {o: np.concatenate(q) for o, q in W.items()}
        n_ = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])[:, 1]
        h = len(F) // 2
        for a in (slice(0, h), slice(h, None)):
            if n_[a].sum() * sinal < 0:
                F[a] = F[a][:, ::-1]
        plan = T[F]
        # acima da racha as duas metades são uma só
        m = (nr - i0) * nc
        g = np.arange(len(V))
        for i in range(n1 - i0 + 1):
            g[m + i * nc] = i * nc
        F = g[F]
        if sinal < 0:
            plan = plan * [-1, 1]
        r.append(Parte(nome, "capa", cor, V, F, W, fina if sinal > 0 else (fina[0], -fina[1], np.where(fina[2] > 1.5, 2., -fina[2])), 80, plan))
    # a espessura: uma tira à volta da parte que tem forro
    V, F, W = [], [], {}
    i0 = n1 - 1
    for k in (-1, 1):
        X, N, *_ = metades[k]
        cam = [(i, nc - 1) for i in range(i0, nr)] + [(nr - 1, j) for j in range(nc - 2, -1, -1)] + [(i, 0) for i in range(nr - 2, n1 - 1, -1)]
        a = np.array([X[i, j] for i, j in cam])
        b = np.array([X[i, j] - N[i, j] * .004 for i, j in cam])
        v = np.stack([a, b], 1).reshape(-1, 3)
        f = _tri(grade(len(cam), 2))
        F.append(para_fora(v, f, X[i0:].reshape(-1, 3).mean(0)) + sum(map(len, V)))
        V.append(v)
        w = pesos_capa(np.repeat(a[:, 0], 2), np.repeat(a[:, 2], 2), k)
        for o, q in w.items():
            W.setdefault(o, []).append(q)
    r.append(Parte("capa_beira", "capa", "couro_castanho", np.vstack(V), np.vstack(F), {o: np.concatenate(q) for o, q in W.items()}, None, 40))
    return r + marca(r[0])


def crista(G, k):
    """Onde o pano sai para fora (+), o fundo da prega (-) e a beira gasta (2)."""
    M = np.stack([ndi.gaussian_filter(G[..., k], (28, 14), mode="nearest") for k in range(3)], -1)
    c = np.clip(((G - M) * Cf._normal(G)).sum(-1) / .006, -1, 1)
    l = np.cumsum(np.linalg.norm(np.diff(G, axis=1, prepend=G[:, :1]), axis=-1), 1)
    beira = np.minimum(l, l[:, -1:] - l)
    beira = np.where((G[..., 2] > 1.10) & (np.abs(G[..., 0]) < .09), 1., beira)
    u = np.linspace(0, 1, G.shape[1])
    beira = np.minimum(beira, G[..., 2] - Cf.barra(u if k > 0 else 1 - u, k))
    return np.where(beira < .0065, 2., c).ravel()


def marca(fora):
    """Vivo de couro saliente 6 mm e fundo de luar. Chapa rija, pousada na capa."""
    from forja import _recua
    b = BVHTree.FromPolygons(fora.V.tolist(), fora.F.tolist())
    div = vs(2, 1)
    dens = lambda P: np.concatenate([P[i] + (P[(i + 1) % len(P)] - P[i]) * np.linspace(0, 1, div, endpoint=False)[:, None] for i in range(len(P))])  # noqa: E731
    k = Cf.TAM / 1000.
    mundo = lambda P: np.stack([(P[:, 0] - 18) * k, (P[:, 1] - 1120) * k + Cf.PONTA], 1)  # noqa: E731

    def toca(Q):
        return np.array([b.ray_cast(Vector((x, .40, z)), Vector((0, -1, 0)))[0][1] for x, z in Q])
    # chapa lisa por cima do mais saliente que a malha da capa tem debaixo dela
    mi = np.stack(np.meshgrid(np.arange(-.13, .1301, .004), np.arange(1.28, 1.51, .004)), -1).reshape(-1, 2)
    mi = mi[Cf.marca(mi[:, 0], mi[:, 1]) < .010]
    ba = lambda Q: np.stack([np.ones(len(Q)), Q[:, 0], Q[:, 1], Q[:, 0] ** 2, Q[:, 1] ** 2, Q[:, 0] * Q[:, 1]], 1)  # noqa: E731
    ym = toca(mi)
    co = np.linalg.lstsq(ba(mi), ym, rcond=None)[0]
    acima = np.quantile((ym - ba(mi) @ co)[Cf.marca(mi[:, 0], mi[:, 1]) < .001], .995) + .0006

    def poe(Q, h):
        y = ba(Q) @ co + acima + h
        return np.stack([Q[:, 0], np.minimum(y, toca(Q) - .002) if h < 0 else y, Q[:, 1]], 1)
    an = vs([(-.0095, -.0015), (-.0075, .0068), (-.0010, .0068), (0, .0012)], [(-.0095, -.001), (0, .0030)])
    R = [poe(mundo(dens(np.array(_recua(Ca.MARCA, d / k), float))), h) for d, h in an]
    V = np.vstack(R)
    m = len(R[0])
    i = np.arange(m)
    F = np.vstack([_tri(np.stack([a * m + i, a * m + (i + 1) % m, (a + 1) * m + (i + 1) % m, (a + 1) * m + i], 1)) for a in range(len(R) - 1)])
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    F = np.where(((n[:, 1] < 0) & (np.abs(n[:, 1]) > .3 * np.linalg.norm(n, axis=1)))[:, None], F[:, ::-1], F)
    r = [Parte("marca_vivo", "capa", "couro_capa", V, F, rija("Spine2"), None, 35)]
    Q = mundo(dens(np.array(_recua(Ca.MARCA, .0006 / k), float)))
    X = R[-1].copy()
    T = np.array(tessellate_polygon([[Vector((x, z, 0)) for x, z in Q]]))
    X[:, 1] += .0002
    T = para_fora(X, T, X.mean(0) - [0, .2, 0])
    r.append(Parte("marca_luz", "capa", "luar", X, T, rija("Spine2"), None, 60))
    return r


# --------------------------------------------------------------------------
# Braços, pernas, pés
# --------------------------------------------------------------------------
def bracos(e):
    r = []
    for k, l, L in LADOS:
        V, N, F, q = Fi.forma_("luva")
        g = np.clip(.30 + .45 * liso(.84, .90, V[:, 0]), 0, 1)
        P, T, f = tirada("luva", vs(1150, 450), None, k, lambda V, g=g: g)
        r.append(Parte("luva_" + l, "bracos", "couro_castanho", P, T, do_corpo(e, P, 4, .006), f, 75))
    P, T, f = tirada("punho", vs(180, 70), None, -1)
    r.append(Parte("punho", "bracos", "couro_castanho", P, T, rija("RightForeArm"), f, 60))
    P, T, f = tirada("bracal", vs(300, 100))
    r.append(Parte("bracal", "bracos", "couro_negro", P, T, rija("LeftForeArm"), f, 60))
    for i, (x, ra) in enumerate(((560, 73), (640, 68), (720, 58))):
        q = np.linspace(0, 2 * math.pi, vs(13, 8), endpoint=False)
        n = np.stack([0 * q, np.cos(q), np.sin(q)], 1)
        p = E.sobe(np.stack([x + 0 * q, -21 + ra * np.cos(q) * 1.02, 1484 + ra * np.sin(q)], 1) / 1000.) - n * .0005
        V, F = fita(p, n, .020, .0045, True, perfil=vs([(-1, 0), (0, 1), (1, 0)], [(-1, 0), (1, .6)]))
        r.append(Parte(f"correia_bracal_{i}", "bracos", "couro_castanho", V, F, rija("LeftForeArm"), None, 60))
        if vs(1, 0):
            a = 1.0
            n0 = A3(0, math.cos(a), math.sin(a))
            r.append(Parte(f"fivela_bracal_{i}", "bracos", "ferro", *fivela(E.sobe((A3(x, -21, 1484) + n0 * ra) / 1000.) + n0 * .0035, n0, (0, -math.sin(a), math.cos(a)), .030, .0028), rija("LeftForeArm"), None, 50))
    return r


def pernas(e):
    r = []
    for k, l, L in LADOS:
        so = ("Hips", L + "UpLeg", L + "Leg")
        P, T, f = tirada("calca", vs(330, 150), None, k, lambda V: np.clip(.35 + .35 * np.exp(-((V[:, 2] - .56) / .07) ** 2), 0, 1))
        r.append(Parte("calca_" + l, "pernas", "calca", P, T, rija("Hips"), f, 75))
        P, T, f = tirada("coxote", vs(200, 60), None, k)
        r.append(Parte("coxote_" + l, "pernas", "couro_negro", P, T, rija("Hips"), f, 55))
        V, _, F, _ = Fi.forma_("gibao")
        q = (V[F][:, :, 2] < 1.10).all(1)
        for p in r[-2:]:
            afasta(p, [(V, F[q])], .009, .020)
            a = do_corpo(e, p.V, 12, .035, so)
            # debaixo da aba acompanha a aba, para não a furar quando a coxa sobe
            b, t = pesos_gibao(e, p.V), liso(.865, .935, p.V[:, 2])
            p.W = quatro({o: a.get(o, 0 * t) * (1 - t) + b.get(o, 0 * t) * t for o in sorted({*a, *b})})
    return r


def _pesos_bota(V, L):
    t = liso(.085, .155, V[:, 2])
    b = liso(-.125, -.165, V[:, 1]) * (1 - t)
    return {L + "Leg": t, L + "Foot": (1 - t) - b, L + "ToeBase": b}


def pes(e):
    r = []
    for k, l, L in LADOS:
        P, T, f = tirada("bota", vs(470, 140), None, k)
        r.append(Parte("bota_" + l, "pes", "couro_castanho", P, T, _pesos_bota(P, L), f, 50))
        P, T, f = tirada("dobra", vs(150, 54), None, k)
        r.append(Parte("bota_dobra_" + l, "pes", "couro_claro", P, T, rija(L + "Leg"), f, 60))
        # correia do tornozelo: desce do peito do pé para o calcanhar
        V, _, F, _ = Fi.forma_("bota")
        b = BVHTree.FromPolygons(V.tolist(), F.tolist())
        n = vs(13, 8)
        an = np.linspace(0, 2 * math.pi, n, endpoint=False)
        c, tomba, h = A3(.199, -.016, .128), -.27, .015
        X = []
        for a in an:
            li = []
            for dz in (-h, h):
                d = unit(A3(math.cos(a), math.sin(a), tomba * math.sin(a)))
                q = b.ray_cast(Vector(c + [0, 0, dz] + d * .2), Vector(-d))[3]
                li.append(c + [0, 0, dz] + d * (.2 - q))
            X.append(li)
        X = np.array(X)
        d = unit(X.mean(1) - c)
        pf = vs([(0, .0005), (0, .0060), (1, .0060), (1, .0005)], [(0, .0045), (1, .0045)])
        Y = np.stack([X[:, i] + d * a for i, a in pf], 1).reshape(-1, 3)
        m = len(pf)
        i, j = np.meshgrid(np.arange(n), np.arange(m - 1), indexing="ij")
        f = _tri(np.stack([i * m + j, i * m + j + 1, (i + 1) % n * m + j + 1, (i + 1) % n * m + j], -1))
        f = para_fora(Y, f, np.repeat(c[None], len(f), 0) * [1, 1, 0] + Y[f].mean(1) * [0, 0, 1])
        Y, f = (Y * [k, 1, 1], f if k > 0 else f[:, ::-1])
        afasta(r[-2], [(Y, f)], .002, .008)
        r.append(Parte("bota_correia_" + l, "pes", "couro_castanho", Y, f, _pesos_bota(Y, L), None, 50))
        if vs(1, 0):
            o = X[0].mean(0) + A3(1, 0, 0) * .0063
            V, f = fivela(o, A3(1, 0, 0), (0, 1, tomba), .038, .0032)
            V, f = V * [k, 1, 1], f if k > 0 else f[:, ::-1]
            w = {o_: float(x[0]) for o_, x in _pesos_bota(V.mean(0)[None], L).items()}
            r.append(Parte("bota_fivela_" + l, "pes", "ferro", V, f, w, None, 50))
    return r


TODAS = dict(corpo=corpo, peito=peito, capa=capa, bracos=bracos, pernas=pernas, pes=pes)
