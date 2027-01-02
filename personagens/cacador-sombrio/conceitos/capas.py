"""Três formatos novos para a capa da proposta 1 (A curta, B estreita e comprida, C em camadas). Só a capa muda; o resto da figura é o da proposta 1.

    LACAIO_CACHE=<pasta> python3 capas.py --trab <pasta> --capa a [--so prova grande jogo prancha] [--escala .5] [--amostras 24]

A capa nasce na beira da frente dos ombros, passa por cima deles e desce pelas costas vestidas. As dobras são modeladas: cada uma nasce na gola,
cresce para baixo e morre onde quer. A folha acaba na própria malha, por isso a bainha não tem serrilha; só ela tem espessura.
"""
import argparse
import hashlib
import math
import pathlib

import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator

import homem as Hm
import base as Ba
import lua_nova as Ca
import palco as P
import cai_pano
import vestes as Ve
from base import Placa, chapa, forma, forjar, gauss, liso, ruido, unit
from forja import Carta
from homem import A3

AZ_C, AZ_Q, AZ_J = 176, 222, 168                                         # costas, três quartos de costas, câmera do jogo


# --------------------------------------------------------------------------
# A queda
# --------------------------------------------------------------------------
class Queda:
    """Superfície de base: s = mm desde a beira de cima, u = -1 (direita dele) a 1 (esquerda). Devolve pontos do mundo em mm."""

    def __init__(k, f, topo, compr, larg, abre=8., entra=100., folga=15., nu=141, ds=10.):
        """topo: (x, y, z) em descanso, da esquerda para a direita; larg: [(s, meia largura em mm)]; entra: ângulo máximo de recolha (90 = a pique)."""
        ps = f.pose
        D, lo, v = Ca.campo_vestido(f)
        k.campo = D, lo, v
        k.h = lambda X: ndi.map_coordinates(D, ((np.asarray(X) / 1000. - lo) / v).T, order=1, mode="nearest") * 1000.
        R = ps.R["Spine2"]
        k.x, k.y = unit(R[:, 0] * [1, 1, 0]), unit(R[:, 1] * [1, 1, 0])
        k.ce = ps.p["Spine2"] * 1000
        k.fundo = k._costas(f)
        T = np.array(sorted(topo), float)
        k.u = np.linspace(-1, 1, nu)
        Q = PchipInterpolator(T[:, 0], T[:, 1:], axis=0)(k.u * T[-1, 0])
        Q = np.column_stack([k.u * T[-1, 0], Q])
        p = ps.veste(Q / 1000., W=ps.pesos(Q / 1000., 24, .05)) * 1000.
        d = unit(k.y + np.tan(np.radians(abre * k.u))[:, None] * k.x)
        for _ in range(14):
            p = p + np.maximum(folga - k.h(p), 0)[:, None] * (A3(0, 0, 1) - .15 * d)
        p = ndi.gaussian_filter1d(p, 2, axis=0, mode="nearest")
        an = np.radians(np.arange(-entra, 66, 3.))
        L, ant = [p], None
        for i in range(1, int(compr / ds) + 2):
            e = lambda a: np.cos(a)[..., None] * d[:, None] + np.sin(a)[..., None] * A3(0, 0, 1)  # noqa: E731
            X = L[-1][:, None] + ds * 1.6 * e(np.repeat(an[None], nu, 0))
            ok = k.h(X.reshape(-1, 3)).reshape(nu, -1) > folga
            j = np.where(ok.any(1), ok.argmax(1), len(an) - 1)
            a = an[j]
            if ant is not None:
                a = np.clip(a, ant - .16, ant + .30)
            a = ndi.gaussian_filter1d(a, 3, mode="nearest")
            ant = a
            L.append(L[-1] + ds * e(a[:, None])[:, 0])
        G = np.array(L)
        k.s = np.arange(len(G)) * ds
        X0 = (G - k.ce) @ k.x
        w = PchipInterpolator(*np.array(larg, float).T)(np.clip(k.s, 0, larg[-1][0]))[:, None]
        t = liso(60, 200, k.s)[:, None]
        meio = X0[:, nu // 2][:, None]
        G = G + ((meio + k.u[None] * w - X0) * t)[..., None] * k.x
        for _ in range(5):
            G = k._atras(k._fora(G, folga, 1.0), folga)
            G = np.stack([ndi.gaussian_filter(G[..., c], (1.6, 2.2), mode="nearest") for c in range(3)], -1)
        k.G, k.w = G, w[:, 0]

    def _costas(k, f, b=8.):
        """Mapa do que há atrás dele: para cada (lado, altura), até onde a roupa sai para trás."""
        V = np.vstack([g[0] for l in f.grupos.values() for g in l]) * 1000
        x, y, z = (V - k.ce) @ k.x, (V - k.ce) @ k.y, V[:, 2]
        m = np.abs(x) < 300
        M = np.full((76, 206), -400.)
        np.maximum.at(M, (((x[m] + 300) / b).astype(int), np.clip(z[m] / b, 0, 205).astype(int)), y[m])
        M = ndi.maximum_filter(M, (5, 5))
        return ndi.gaussian_filter(M, 1.2)

    def _atras(k, G, folga, recolhe=.09):
        """Pousa por fora da roupa e, daí para baixo, pende: só volta a encostar devagar."""
        x, y, z = (G - k.ce) @ k.x, (G - k.ce) @ k.y, G[..., 2]
        s = k.s if len(k.s) == len(G) else np.linspace(0, 999, len(G))
        t = liso(110, 250, s)[:, None]
        q = ndi.map_coordinates(k.fundo, np.stack([(x + 300) / 8 - .5, z / 8 - .5]).reshape(2, -1), order=1, mode="nearest").reshape(x.shape)
        n = np.maximum(y, np.where(q > -200, q + folga, -999.))
        for i in range(1, len(n)):
            n[i] = np.maximum(n[i], n[i - 1] - recolhe * np.maximum(z[i - 1] - z[i], 0))
        return G + ((n - y) * t)[..., None] * k.y

    def fora_da_roupa(k, G, folga):
        x, y, z = (G - k.ce) @ k.x, (G - k.ce) @ k.y, G[..., 2]
        q = ndi.map_coordinates(k.fundo, np.stack([(x + 300) / 8 - .5, z / 8 - .5]).reshape(2, -1), order=1, mode="nearest").reshape(x.shape)
        e = np.where((q > -200) & (z < 1480), np.maximum(q + folga - y, 0), 0)
        return G + ndi.gaussian_filter(ndi.maximum_filter(e, 5), 3)[..., None] * k.y

    def _fora(k, G, folga, q=.8):
        """Afasta do corpo o que ficou lá dentro: para trás nas costas, para cima nos ombros."""
        h = k.h(G.reshape(-1, 3)).reshape(G.shape[:2])
        m = np.maximum(folga - h, 0) * q
        t = liso(40, 200, k.s if len(k.s) == len(G) else np.linspace(0, 999, len(G)))[:, None]
        return G + (m * (.35 + .65 * t))[..., None] * k.y + (m * (1 - t))[..., None] * A3(0, 0, 1)

    def __call__(k, s, u, de=None):
        G = k.G if de is None else de
        c = np.stack([np.asarray(s) / (k.s[1] - k.s[0]), (np.asarray(u) + 1) / 2 * (len(k.u) - 1)])
        return np.stack([ndi.map_coordinates(G[..., i], c, order=3, mode="nearest") for i in range(3)], -1)


def normais(G, para):
    N = unit(np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)))
    return N * np.sign((N @ para).mean())


def dobras(u, s, lista, nasce=120., cheia=620.):
    """(altura, deslize) de cada ponto. lista: (u, profundidade em baixo, meia largura em mm de molde, onde nasce, desvio até à bainha)."""
    h, t = 0 * u, 0 * u
    for u0, am, la, s0, de in lista:
        g = liso(nasce + s0, cheia + s0, s) ** .8
        x = u * 210 - u0 * 210 - de * (s / 700.) ** 1.3 - 5 * np.sin(s / 130. + 9 * u0)
        l = la * (.75 + .25 * g)
        b = np.exp(-(x / l) ** 2)
        h = h + am * g * (b - .42)
        t = t - .15 * am * g * b * np.tanh(x / l * 1.5)                     # o pano fecha por trás da crista: faz volume, não onda de telha
    return h, t


# --------------------------------------------------------------------------
# Folha: a malha de um pano, com forro, bainha e ponto
# --------------------------------------------------------------------------
def vira(G, N, lado, a0, alto=15.):
    """Dobra a beira para fora: a0[linha] = mm de pano virado. lado 0 = primeira coluna, 1 = última."""
    G = G[:, ::-1] if lado else G.copy()
    N = N[:, ::-1] if lado else N
    R = G.copy()
    for i, a in enumerate(a0):
        if a < 2:
            continue
        ar = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[i], axis=0), axis=1))]
        k = ar < a
        o = 2 * a - ar[k]
        q = np.stack([np.interp(o, ar, G[i][:, c]) for c in range(3)], 1)
        n = np.stack([np.interp(o, ar, N[i][:, c]) for c in range(3)], 1)
        f = (a - ar[k]) / a
        R[i][k] = q + n * (min(alto, a * .45) * np.sin(np.clip(f * 1.5, 0, 1) * math.pi / 2) * (1 + .35 * f))[:, None]
    return R[:, ::-1] if lado else R


def folha(f, G, fora, mat="couro_capa", avesso="prata_suja", esp=3.2, costura=True, viras=(), carta=None, ponta=False, lume_de=None):
    """G (m x n x 3, mm do mundo): a beira da malha é a beira do pano. viras: (lado, a0 por linha)."""
    m, n = G.shape[:2]
    dl = np.linalg.norm(np.diff(G, axis=1), axis=-1)
    dc = np.linalg.norm(np.diff(G, axis=0), axis=-1)
    e = np.c_[np.zeros(m), np.cumsum(dl, 1)]
    b = np.r_[np.zeros((1, n)), np.cumsum(dc, 0)]
    beira = np.minimum(np.minimum(e, e[:, -1:] - e), b[-1:] - b)
    N = normais(G, fora)
    # crista: onde o pano sai para fora, medido antes de virar a beira
    M = np.stack([ndi.gaussian_filter(G[..., k], 7, mode="nearest") for k in range(3)], -1)
    cr = np.clip(((G - M) * N).sum(-1) / 5., -1, 1)
    for lado, a0 in viras:
        G = vira(G, N, lado, a0)
        N2 = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))
        s = np.sign((np.cross(np.gradient(M, axis=0), np.gradient(M, axis=1)) @ fora).mean())
        N = unit(np.stack([ndi.gaussian_filter((unit(N2) * s)[..., k], .8, mode="nearest") for k in range(3)], -1))
    i = np.arange(m * n).reshape(m, n)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    F = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    V, Nv = G.reshape(-1, 3), N.reshape(-1, 3)
    if (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * Nv[F[:, 0]]).sum(1).mean() < 0:
        F = F[:, ::-1]
    bv = beira.ravel()
    lume = np.zeros(len(V)) if lume_de is None else lume_de(V)
    z = np.zeros(len(V), np.float32)
    gasto = liso(15, 2, bv + 4 * ruido(V.astype(np.float32), 30, 903))
    f.solta(Placa(V, Nv, F, gasto.astype(np.float32), z), mat, tom=.35, crista=np.where(cr > 0, .85, 1.).ravel() * cr.ravel(), lume=lume)
    f.solta(Placa(V - Nv * esp, -Nv, F[:, ::-1], (.3 * gasto).astype(np.float32), z), avesso, tom=.6, crista=-cr.ravel())
    # a bainha: um cordão chato à volta, só aqui há espessura
    c = G - N * esp / 2
    p = np.vstack([c[:, 0], c[-1, 1:], c[-2::-1, -1]]) if not ponta else np.vstack([c[:, 0], c[::-1, -1]])
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) + 1e-6)]
    t = np.linspace(0, l[-1], int(l[-1] / 7))
    p = np.stack([ndi.gaussian_filter1d(np.interp(t, l, p[:, k]), .8, mode="nearest") for k in range(3)], 1)
    f.solta(Ve.tubo(p, np.full(len(p), 3.3) + .5 * np.sin(t / 37.), 10, 4.0, quina=.85), "couro_castanho", tom=.3)
    top = c[0]
    f.solta(Ve.tubo(top[:: max(1, n // 60)], np.full(len(top[:: max(1, n // 60)]), 3.0), 8, 4.0, quina=.6), mat, tom=.3)
    if costura:
        pt = Ve.pontos(V, Nv, F, -bv.astype(float), 12, passo=15., comp=9., r=1.45)
        if pt is not None:
            f.solta(pt, "linha", tom=.5)
    return V, Nv


# --------------------------------------------------------------------------
# A marca
# --------------------------------------------------------------------------
class Marca:
    """O entalhe numa carta da base já dobrada. s0 = onde começa, k = escala."""

    def __init__(m, Q, D, s0, k, larg=250):
        ls, lu = np.arange(s0 - 40, s0 + 336 * k + 60, 4.), None
        w = float(np.interp(s0 + 120, Q.s, Q.w))
        lu = np.linspace(-larg * k / w, larg * k / w, 2 * int(larg * k / 4) + 1)
        S, U = np.meshgrid(ls, lu, indexing="ij")
        G = Q(S, U, D)
        m.c = Carta(G, G.mean((0, 1)) - 300 * Q.y, len(lu) // 2)
        m.sinal = np.sign(((m.c.g[len(ls) // 2, -1] - m.c.g[len(ls) // 2, 0]) @ Q.x))
        m.k, m.S = k, G
        cx = -18 * k
        m.pol = [((x + 0) * k + cx, 40 + (1456 - z) * k) for x, z in Ca.MARCA]
        m.chave = hashlib.sha1(np.round(G, 1).tobytes()).hexdigest()[:12]

    def d(m, q):
        return forma(q.b * m.sinal, q.a, m.pol, 1.6)

    def lume(m, V):
        out = np.zeros(len(V))
        i = np.flatnonzero((V > m.S.min((0, 1)) - 30).all(1) & (V < m.S.max((0, 1)) + 30).all(1))
        q = m.c(V[i].astype(np.float32))
        out[i] = .22 * liso(52, 6, m.d(q)) * (np.abs(q.h) < 12)
        return out

    def veste(m, f):
        """Um vivo fino à volta (14 mm) e o luar por dentro, 6 mm abaixo dele."""
        from base import C
        from base import smax
        lo, hi = m.S.min((0, 1)) - 20, m.S.max((0, 1)) + 20

        def vivo():
            fn, w = chapa(m.c, lambda q: smax(m.d(q) - 15, -m.d(q), .8), sobe=9, esp=13, rolo=0, chanfro=0, extra=lambda q: -5.5 * liso(3, 15, m.d(q)) + .7 * ruido(q.P, 26, 911), martelo=0)
            return fn, lambda P_: (np.clip(.95 * liso(5, 0, m.d(m.c(P_))) + .7 * liso(11, 15, m.d(m.c(P_))), 0, 1), np.zeros(len(P_), np.float32))

        def fundo():
            return chapa(m.c, lambda q: m.d(q) - 3, sobe=3, esp=6, rolo=0, chanfro=0, martelo=0)
        p = Placa(*C.guardar("cap_vivo", lambda: forjar(*vivo(), lo, hi, 1.5), m.chave, m.pol, 2))
        f.solta(p, "couro_capa", tom=.1, lume=.9 * liso(2.2, .2, m.d(m.c(p.V))))
        p = Placa(*C.guardar("cap_fundo", lambda: forjar(*fundo(), lo, hi, 1.8), m.chave, m.pol, 2))
        f.solta(p, "luar", tom=.5, fundo=-m.d(m.c(p.V)) * 1.05 / m.k)


# --------------------------------------------------------------------------
# Os três formatos
# --------------------------------------------------------------------------
NUCA = [(0, 64, 1602), (60, 50, 1602), (92, 8, 1592), (126, -22, 1572)]


def _topo(ate, y, z):
    T = NUCA + [(ate, y, z)]
    return T + [(-x, b, c) for x, b, c in T[1:]]


def _pregueia(Q, lista, calmo=None, **k):
    """Dobra a base inteira (em grade larga) e devolve a grade dobrada. calmo: (u, s0, s1, quanto) da zona da marca."""
    S, U = np.meshgrid(Q.s, Q.u, indexing="ij")
    h, t = dobras(U, S, lista, **k)
    if calmo:
        uu, s0, s1, qt = calmo
        w = liso(uu * 1.35, uu * .8, np.abs(U)) * liso(s0 - 110, s0 + 10, S) * liso(s1 + 190, s1 + 20, S)
        h, t = h * (1 - qt * w) + 6 * w, t * (1 - qt * w)
    h = np.maximum(h - ndi.minimum_filter1d(h, 61, axis=1), 0)                # só para fora: o fundo da prega encosta na roupa
    N = normais(Q.G, Q.y)
    N = np.stack([ndi.gaussian_filter(N[..., c], (5, 9), mode="nearest") for c in range(3)], -1)
    return Q.G + unit(N) * h[..., None] + Q.x * t[..., None]


def _igual(D):
    """Reparte cada linha em passos iguais de pano, para o tecido não nascer amarrotado."""
    R = D.copy()
    for i, g in enumerate(D):
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=1))]
        R[i] = np.stack([np.interp(np.linspace(0, l[-1], len(g)), l, g[:, c]) for c in range(3)], 1)
    return R


def _cai(Q, D, mov=1., folga=13., fenda=None, **k):
    """Larga o pano já pregueado e deixa-o pender. fenda: s a partir do qual o meio está cortado (devolve as duas metades)."""
    D = _igual(D)[:, ::2]                                                  # uma malha de 1 cm chega: o resto é alisado
    D = D + 25 * liso(90, 420, Q.s)[:, None, None] * Q.y
    fl = int(np.searchsorted(Q.s, fenda)) if fenda else None
    S = cai_pano.cai(D, Q.campo, puxa=Q.y * 1.1 * mov, folga=folga, fenda=fl, **k)

    def lisa(X):
        X = np.stack([ndi.gaussian_filter(X[..., a], .6, mode="nearest") for a in range(3)], -1)
        return ndi.zoom(X, (1, (2 * X.shape[1] - 1) / X.shape[1], 1), order=3, mode="nearest", grid_mode=False)
    S = [lisa(X) for X in S]
    return S if fenda else S[0]


def _barra(z, s, alvo, ate):
    """Corta a direito pelo chão: o s de cada coluna onde o pano chega à altura alvo."""
    c = np.array([s[np.argmax(z[:, j] < a)] if (z[:, j] < a).any() else ate for j, a in enumerate(alvo)])
    return ndi.gaussian_filter1d(np.minimum(c, ate), 3, mode="nearest")


def _calma(Q, D, uu, s0, s1, q=.85):
    """À volta da marca o couro é mais duro: as dobras amansam para ela se ler."""
    S, U = np.meshgrid(Q.s, Q.u, indexing="ij")
    w = q * liso(uu * 1.45, uu * .85, np.abs(U)) * liso(s0 - 100, s0, S) * liso(s1 + 130, s1 + 10, S)
    M = np.stack([ndi.gaussian_filter(D[..., k], (5, 15), mode="nearest") for k in range(3)], -1) + 5 * Q.y
    return Q.fora_da_roupa(D + w[..., None] * (M - D), 9)


def _gola(Q, D, alto, lista, ate=600.):
    """Pregas que saem da gola e descem pelos lados da marca até se perderem nas que o peso fez (à direita, só abaixo da ombreira)."""
    S, U = np.meshgrid(Q.s, Q.u, indexing="ij")
    h = 0 * S
    for u0, a, la, de, fim in lista:
        x = U - u0 - de * S / 1000. - .012 * np.sin(S / 90. + 7 * u0)
        la = la * (.7 + .5 * liso(60, 500, S))
        h = np.maximum(h, a * np.exp(-np.abs(x / la) ** 1.7) * (liso(130, 270, S) if u0 < -.4 else liso(-40, 90, S)) * liso(ate * fim, ate * fim * .45, S))
    N = normais(D, Q.y)
    N = unit(np.stack([ndi.gaussian_filter(N[..., c], (4, 8), mode="nearest") for c in range(3)], -1))
    return D + (alto * h)[..., None] * N


def _malha(Q, D, s, u):
    return Q(s, u, D)


def capa_a(f, mov=1.):
    """Curta: dos dois ombros a meio da coxa; dobras fundas da gola à barra, barra quase direita e sem fenda."""
    Q = Queda(f, _topo(204, -36, 1546), 1000, [(0, 204), (150, 220), (330, 212), (520, 206), (700, 222), (960, 250)], abre=8, entra=99)
    L = [(-.97, 30, 20, 0, -8), (-.76, 46, 24, 0, -14), (-.48, 22, 21, 0, 0), (-.27, 36, 22, 190, -8), (-.04, 30, 21, 240, 4), (.20, 38, 23, 180, 4), (.45, 42, 21, 0, 10), (.70, 52, 24, 0, 6), (.95, 30, 20, 0, 12)]
    D = _pregueia(Q, L, nasce=-170., cheia=260.)
    D = _calma(Q, _cai(Q, D, mov, vinco=.3, fecha=.70, atrito=.6), .50, 195, 375, .55)
    D = _gola(Q, D, 19., [(-.86, .8, .050, .02, 1.), (-.66, 1., .055, -.05, 1.15), (-.10, .5, .05, .05, .5), (.13, .5, .05, 0, .45), (.62, 1., .055, .06, 1.1), (.82, .9, .050, 0, 1.2)])
    ma = Marca(Q, D, 180, .70)
    u = np.linspace(-1, 1, 231)
    alvo = 742 + 7 * np.sin(Q.u * 5 + .7) + 4 * np.sin(Q.u * 13)
    hem = np.interp(u, Q.u, _barra(D[..., 2], Q.s, alvo, 985.))
    t = np.linspace(0, 1, 216)[:, None]
    G = _malha(Q, D, t * hem[None], np.repeat(u[None], 216, 0))
    a0 = 86 * liso(.60, 1, t[:, 0]) ** .9
    folha(f, G, Q.y, viras=((1, a0),), lume_de=ma.lume)
    ma.veste(f)
    return Q, ma


def capa_b(f, mov=1.):
    """Estreita e comprida: afunila na cintura e desce em duas abas iguais até meio da canela."""
    Q = Queda(f, _topo(158, -26, 1562), 1460, [(0, 158), (150, 166), (330, 142), (500, 112), (700, 132), (1000, 158), (1420, 176)], abre=3, entra=100)
    L = [(-.95, 22, 17, 0, -4), (-.66, 34, 20, 60, -6), (-.36, 30, 20, 260, 0), (-.10, 22, 16, 420, 2), (.12, 22, 16, 420, -2), (.38, 32, 20, 240, 2), (.68, 34, 20, 40, 6), (.96, 22, 17, 0, 4)]
    D = _pregueia(Q, L, nasce=-130., cheia=380.)
    E, W = _cai(Q, D, 1.5 * mov, fenda=540.)
    D = _calma(Q, np.concatenate([E, W[:, 1:]], 1), .74, 172, 350)
    c = len(Q.u) // 2
    jun = liso(560, 500, Q.s)[:, None, None]
    E, W = E + jun * (D[:, :c + 1] - E), W + jun * (D[:, c:] - W)
    ma = Marca(Q, D, 172, .62)
    m, n = 320, 92
    t = np.linspace(0, 1, m)[:, None]
    v = np.linspace(0, 1, n)[None]
    for lado in (-1, 1):
        g = E[:, ::-1] if lado < 0 else W
        hem = np.interp(v[0], np.linspace(0, 1, g.shape[1]), _barra(g[..., 2], Q.s, 318 + 8 * np.sin(np.linspace(0, 5, g.shape[1]) + lado) + 34 * np.linspace(1, 0, g.shape[1]) ** 2, 1440.))
        s = t * hem[None]
        fe = liso(540, 1300, s)
        v2 = .16 * fe + (1 - .16 * fe) * v
        c = np.stack([s / 10., v2 * (g.shape[1] - 1)])
        G = np.stack([ndi.map_coordinates(g[..., i], c, order=3, mode="nearest") for i in range(3)], -1)
        if lado < 0:
            G = G[:, ::-1]
        a0 = (70 if lado > 0 else 44) * liso(.52, .92, t[:, 0]) ** .8
        folha(f, G, Q.y, viras=(((0 if lado > 0 else 1), a0),), lume_de=ma.lume)
    ma.veste(f)
    return Q, ma


TIRAS = [(-.70, 1000, 66, .8, -26), (.68, 915, 64, -.6, 28), (-.02, 1120, 70, .25, 0)]


def capa_c(f, mov=1.):
    """Em camadas: mantelete curto com a marca, sobre três tiras pontudas como folhas de teixo."""
    Q0 = Queda(f, _topo(150, -20, 1564), 1160, [(0, 150), (200, 176), (450, 160), (620, 168), (1160, 190)], abre=3, entra=100, folga=9)
    D0 = Q0.G + (70 * mov * liso(260, 1160, Q0.s[:, None]) ** 1.25)[..., None] * Q0.y
    m, n = 250, 61
    t, v = np.linspace(0, 1, m)[:, None], np.linspace(-1, 1, n)[None]
    for i, (u0, comp, larg, tor, dx) in enumerate(TIRAS):
        s0 = 385.
        s = s0 + t * (comp - s0)
        hw = larg * np.interp(t, [0, .25, .5, .72, .88, .97, 1], [.92, 1.0, .96, .78, .45, .14, .012]) * (1 + .03 * np.sin(t * 23 + i))
        w = np.interp(s, Q0.s, Q0.w)
        G = Q0(s + 0 * v, u0 + 0 * (s + v), D0)
        g = liso(.15, 1, t) ** 1.2
        a = tor * g * .75 + .10 * np.sin(t * 6 + i)
        x = hw * v
        oco = 20 * (1 - v ** 2) * (.4 + .6 * g) + 9 * gauss(v, .10) * liso(0, .2, t) * liso(1, .8, t)       # goteira da folha, nervura ao meio
        on = 7 * np.sin(s / 62. + 2.5 * v + i * 2) * np.abs(v) * g
        G = G + (x * np.cos(a) + dx * g)[..., None] * Q0.x + (x * np.sin(a) + oco + on + 30 * mov * g * (.6 + .4 * math.cos(i * 2.1)) + (10 if i == 2 else 0))[..., None] * Q0.y
        G = Q0.fora_da_roupa(G, 8)
        del w
        folha(f, G, Q0.y, ponta=True, viras=((1, 40 * liso(.35, .6, t[:, 0]) * liso(.97, .8, t[:, 0])),) if i == 0 else ())
    Q = Queda(f, _topo(204, -36, 1546), 640, [(0, 204), (150, 218), (330, 216), (640, 240)], abre=8, entra=96, folga=17)
    L = [(-.95, 30, 19, -60, -10), (-.74, 42, 22, -60, -10), (-.44, 20, 20, 0, 0), (-.16, 16, 18, 130, 0), (.14, 18, 18, 120, 0), (.42, 36, 20, 0, 4), (.68, 48, 22, -60, 8), (.95, 30, 19, -60, 10)]
    D = _pregueia(Q, L, nasce=-150., cheia=240.)
    D = _calma(Q, _cai(Q, D, mov, vinco=.3, fecha=.74, atrito=.6, folga=12 + 22 * liso(150, 330, Q.s)), .55, 190, 380, .72)
    D = _gola(Q, D, 17., [(-.84, .8, .050, .02, 1.3), (-.68, 1., .055, -.04, 1.1), (.67, 1., .055, .05, 1.3), (.84, .8, .050, 0, 1.2)])
    ma = Marca(Q, D, 168, .74)
    u = np.linspace(-1, 1, 221)
    alvo = 1120 - 46 * (1 - np.abs(Q.u)) ** 1.3 + 6 * np.sin(Q.u * 11)
    hem = np.interp(u, Q.u, _barra(D[..., 2], Q.s, alvo, 630.))
    t = np.linspace(0, 1, 130)[:, None]
    G = Q(t * hem[None], np.repeat(u[None], 130, 0), D)
    folha(f, G, Q.y, viras=((1, 50 * liso(.55, 1, t[:, 0])),), lume_de=ma.lume)
    ma.veste(f)
    return Q, ma


CAPAS = {"a": capa_a, "b": capa_b, "c": capa_c}


def figura(qual="a", anda=False):
    ps = Hm.pose_3() if anda else Hm.pose_1()
    f = Ba.Figura(ps)
    Ve.comum(f)
    Ve.cintos(f)
    Ve.couraca(f)
    P.cara(f, (2., -P.MIRA, .9))
    P.sobrancelhas(f)
    Q, ma = CAPAS[qual](f, 1.6 if anda else 1.)
    Ve.ombro_direito(f)
    Ca.broche(f)
    Ca.capuz_posto(f)
    for b, a, w in ((0, .80, .40), (.28, .25, .30), (-.26, .30, .26)):
        g, n = ma.c.g, ma.c.gN
        i, j = int(a * (len(g) - 1)), int((.5 + b * .8 * ma.sinal) * (g.shape[1] - 1))
        P.luar_perto(f, g[i, j] / 1000, n[i, j], w)
    V, N = ps.veste(A3(Ca.CX, -175, Ca.CZ)[None] / 1000, A3(0, -1, 0)[None])
    P.luar_perto(f, V[0], N[0], .30)
    return f


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--trab", required=True)
    a.add_argument("--capa", default="a", choices=list(CAPAS))
    a.add_argument("--so", nargs="*", default=["grande", "jogo", "prancha"])
    a.add_argument("--amostras", type=int, default=40)
    a.add_argument("--escala", type=float, default=1.0)
    a = a.parse_args()
    trab, c = pathlib.Path(a.trab), a.capa
    trab.mkdir(parents=True, exist_ok=True)
    px = lambda x, y: (int(x * a.escala), int(y * a.escala))  # noqa: E731
    if "prova" in a.so:
        P.cena(figura, qual=c)
        for n, az in (("c", AZ_C), ("q", AZ_Q), ("e", 128), ("f", 14)):
            P.sozinho(trab / f"{c}_{n}.png", az, px(760, 1100), a.amostras, 5, (0, .05, .97), 14.5)
    if "jogo" in a.so:
        P.cena(figura, qual=c, anda=True)
        P.sozinho(trab / f"{c}_jogo.png", AZ_J, px(1010, 900), a.amostras, 42, (0, .05, .86), 9.4, dist=14)
    if "grande" in a.so:
        P.cena(figura, qual=c)
        P.grande(trab / f"{c}_grande.png", AZ_Q, px(2300, 1800), a.amostras, vira=AZ_Q - AZ_C)
    if "prancha" in a.so:
        import folha as Fo
        Fo.grava(P.halo(trab / f"{c}_grande.png", trab / f"_{c}_grande.png"), P.AQUI / f"capa_{c}.png", 4.8e6)


if __name__ == "__main__":
    main()
