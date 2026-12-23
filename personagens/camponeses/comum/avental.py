"""Avental e o que o prende: pano aberto que pende (linho com pregas de peso ou couro que cai a prumo), correias e
alças assentadas na roupa, fitas de pano com espessura, nó de três voltas e laço. Medidas em metros."""
from __future__ import annotations

import math

import numpy as np
from mathutils import Vector

from . import malha as M, panos as N_, roupa as R
from .corpo import raio_convexo
from .malha import liso, unit


# ==========================================================================
# Por cima do que o pano cai
# ==========================================================================
class Anel:
    """Raio horizontal r(theta, z) do que está por baixo (malhas ou BVH), com ponte nos vales. theta 0 = frente, + = esquerda.

    `largo`: o pano faz ponte também entre pregas vizinhas (rad). Encadeie `esticar` (reto entre duas alturas, por
    cima do busto) e `pendurar` (abaixo de z0 não volta para dentro: cai a prumo)."""

    def __init__(self, baixo, z0, z1, cy, nz=56, nt=96, largo=.0, convexo=True, alcance=.6):
        b = baixo if hasattr(baixo, "ray_cast") else M.juntar([M.Malha(m.V, m.F, sup="?") for m in baixo]).bvh()
        self.cy, self.th, self.zs = cy, np.linspace(0, 2 * np.pi, nt, endpoint=False), np.linspace(z0, z1, nz)
        R_ = np.array([[M.mais_longe(b, (0, cy, z), (math.sin(a), -math.cos(a), 0), alcance) for a in self.th] for z in self.zs])
        for j in range(nt):                                  # buraco: copia da altura vizinha
            ok = np.isfinite(R_[:, j])
            R_[:, j] = np.interp(self.zs, self.zs[ok], R_[ok, j]) if ok.any() else np.nanmedian(R_)
        if convexo:
            R_ = np.array([raio_convexo(self.th, r) for r in R_])
        if largo:
            from scipy.ndimage import maximum_filter1d, uniform_filter1d
            k = max(1, int(round(largo / (2 * np.pi / nt)))) * 2 + 1
            R_ = uniform_filter1d(maximum_filter1d(R_, k, axis=1, mode="wrap"), k, axis=1, mode="wrap")
        self.R = R_
        self._fita()

    def _fita(self):
        from scipy.interpolate import RegularGridInterpolator
        self.f = RegularGridInterpolator((self.zs, np.r_[self.th, 2 * np.pi]), np.c_[self.R, self.R[:, :1]], bounds_error=False, fill_value=None)
        return self

    def esticar(self, za, zb, quanto=1.):
        """Entre za e zb o fio vai reto por cima dos pontos mais altos (envoltória)."""
        k = (self.zs >= min(za, zb)) & (self.zs <= max(za, zb))
        for j in range(self.R.shape[1]):
            self.R[k, j] += quanto * (N_._teto(self.zs[k], self.R[k, j]) - self.R[k, j])
        return self._fita()

    def pendurar(self, z0, volta=0.):
        """De z0 para baixo o pano cai do ponto mais saído; `volta`: quanto ele aceita voltar para dentro por metro."""
        k = np.where(self.zs <= z0)[0][::-1]
        for a, b in zip(k[:-1], k[1:]):
            self.R[b] = np.maximum(self.R[b], self.R[a] - volta * (self.zs[a] - self.zs[b]))
        return self._fita()

    def alisar(self, voltas=2):
        from scipy.ndimage import uniform_filter1d
        for _ in range(voltas):
            self.R = np.maximum(self.R, uniform_filter1d(uniform_filter1d(self.R, 5, axis=1, mode="wrap"), 5, axis=0, mode="nearest"))
        return self._fita()

    def __call__(self, th, z):
        th, z = np.broadcast_arrays(np.asarray(th, float) % (2 * np.pi), np.clip(z, self.zs[0], self.zs[-1]))
        return self.f(np.stack([z, th], -1)).reshape(np.shape(th))

    def angulo(self, s, z, fino=181):
        """Ângulo em que o arco medido no pano a partir da frente vale s (m, com sinal), na altura z."""
        s, z = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float))
        out = np.zeros(s.shape)
        a = np.linspace(-np.pi, np.pi, 2 * fino - 1)
        for zz in np.unique(z):
            r = self(a, np.full(len(a), zz))
            P_ = np.c_[np.sin(a) * r, -np.cos(a) * r]
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]
            k = z == zz
            out[k] = np.interp(s[k], L - L[fino - 1], a)
        return out

    def ponto(self, th, z, fora=0.):
        r = self(th, z) + fora
        return np.stack([np.sin(th) * r, self.cy - np.cos(th) * r, np.broadcast_to(z, np.shape(r))], -1)


def prega_de_peso(d, sigma):
    """Crista larga com um vale raso de cada lado; d = distância ao fio da prega (m)."""
    return np.exp(-(d / sigma) ** 2) - .42 * np.exp(-((d - 1.75 * sigma) / sigma) ** 2) - .42 * np.exp(-((d + 1.75 * sigma) / sigma) ** 2)


# ==========================================================================
# Folha: pano aberto com espessura, parede na beirada e avesso
# ==========================================================================
def folha(P_, cy, sup, cores, avesso, cor_avesso, esp=.002, H=None, beira=None, lados="ebd", labio=.010, linhas=None, salto=2, nome="avental", sobra=0.):
    """P_[i, j]: grade do pano (i desce, j da esquerda de quem veste, +X, para a direita ou o contrário). `beira`: (superfície,
    cor) da parede; `lados`: quais beiradas têm parede: e (j=0), d (j final), b (barra), a (alto). `linhas`: linhas da
    grade que o avesso usa (None = sem avesso). Devolve [frente, parede, avesso]."""
    P_ = np.asarray(P_, float)
    n, m = P_.shape[:2]
    ra = unit(np.stack([P_[..., 0], P_[..., 1] - cy, 0 * P_[..., 0]], -1))
    di, dj = np.gradient(P_, axis=0), np.gradient(P_, axis=1)
    N = unit(np.cross(dj, di))
    N = N * np.sign((N * ra).sum(-1, keepdims=True) + 1e-9)
    H = np.zeros((n, m)) if H is None else H
    fr = M.grade(P_, sup, R._cor_prega(H, cores), nome=nome)
    if (fr.normais() * N.reshape(-1, 3)).sum() < 0:
        fr.inverter()
    out = [fr]
    bs, bc = beira or (sup, cores["crista"])
    # a volta da beirada, numa linha só
    idx = []
    if "a" in lados:
        idx += [(0, j, 1, 0) for j in range(m - 1, 0, -1)] if "e" in lados else [(0, j, 1, 0) for j in range(m)]
    if "e" in lados:
        idx += [(i, 0, 0, 1) for i in range(n - (1 if "b" in lados else 0))]
    if "b" in lados:
        idx += [(n - 1, j, -1, 0) for j in range(m)]
    if "d" in lados:
        k = [(i, m - 1, 0, -1) for i in range(n - 1, -1, -1)]
        idx += k[1:] if "b" in lados else k
    if idx:
        I = np.array(idx)
        a, dn = P_[I[:, 0], I[:, 1]], N[I[:, 0], I[:, 1]]
        ii, jj = I[:, 0] + I[:, 2], I[:, 1] + I[:, 3]
        den = P_[np.clip(ii, 0, n - 1), np.clip(jj, 0, m - 1)] - a
        for q in (0, -1):                                    # canto: para dentro nos dois sentidos
            del q
        den = unit(den - dn * (den * dn).sum(-1, keepdims=True))
        A = np.array([a, a - dn * esp - den * 0, a + den * labio - dn * (esp + .0006)])
        c = np.array([1.12, .92, .60])[:, None, None] * np.ones((3, len(a), 1)) * np.asarray(bc)
        pa = M.grade(A, bs, np.clip(c, 0, 1), nome=nome, ilha=1)
        T, _, _ = pa.tris()
        nn = np.cross(pa.V[T[:, 1]] - pa.V[T[:, 0]], pa.V[T[:, 2]] - pa.V[T[:, 0]])
        k = len(a) - 1
        sel = T.max(1) < 2 * len(a)
        if (nn[sel] * -den[np.minimum(T[sel, 0] % len(a), k)]).sum() < 0:
            pa.inverter()
        pa.angulo = 40.
        out.append(pa)
    if linhas is not None:
        rad = lambda P: (np.hypot(P[..., 0], P[..., 1] - cy), ra[: len(P)])  # noqa: E731
        av = N_._costas(P_, rad, avesso, cor_avesso, linhas, salto, esp=esp + sobra, beira=esp, nome=nome)
        av.ilha[:] = 2
        out.append(av)
    return out


def colunas(n, marcas=(), junto=.4):
    """n colunas de -1 a 1; as marcas (pregas, mordidas) puxam a coluna mais perto para cima delas."""
    u = np.linspace(-1, 1, n)
    passo = u[1] - u[0]
    preso = {0, n - 1}
    for x in sorted(marcas, key=abs):
        o = [k for k in np.argsort(abs(u - x)) if k not in preso]
        if o and abs(u[o[0]] - x) < passo * 1.2:
            u[o[0]] = x
            preso.add(o[0])
    p = np.array(sorted(preso))
    livre = np.array([k for k in range(n) if k not in preso])
    for _ in range(40):
        for k in livre:
            u[k] = .5 * (u[k - 1] + u[k + 1])
    del p, junto
    return np.sort(u)


# ==========================================================================
# Correias, alças, fitas e nó
# ==========================================================================
def assentar(guia, bvh, folga, n, voltas=8, puxa=.5, fechada=False, normal=None):
    """Linha que passa pelos pontos `guia` e assenta na roupa a `folga`. Devolve (pontos, normais)."""
    Q = M.reamostrar(np.asarray(guia, float), n=n, fechada=fechada)
    for v in range(voltas):
        if v < voltas - 1:
            m = .5 * (np.roll(Q, 1, 0) + np.roll(Q, -1, 0))
            k = np.ones(len(Q)) * puxa
            if not fechada:
                k[[0, -1]] = 0
            Q = Q + (m - Q) * k[:, None]
        for i, q in enumerate(Q):
            p, nn, d = M.perto(bvh, q)
            if d < folga or v == voltas - 1 and d < folga * 3:
                Q[i] = p + nn * folga if d >= 0 or np.linalg.norm(q - p) < .10 else q
    N = np.array([M.perto(bvh, q)[1] for q in Q])
    for _ in range(3):
        N = unit(N + .5 * (np.roll(N, 1, 0) + np.roll(N, -1, 0)) if fechada else N + .5 * np.vstack([N[1:], N[-1:]]) + .5 * np.vstack([N[:1], N[:-1]]))
    if normal is not None:
        N = normal(Q, N)
    return Q, N


def correia(Q, N, larg, esp, sup, cor, leve=False, tampas=True, nome="correia", quina=1.22):
    """Tira chata com quina sobre a linha Q. larg: número ou por ponto."""
    w = np.broadcast_to(np.asarray(larg, float) / 2, len(Q))
    q = esp * .35
    p = [[(-b, -.001), (-b, esp - q), (-b + q, esp), (b - q, esp), (b, esp - q), (b, -.001)] if not leve else [(-b, -.001), (-b * .96, esp), (b * .96, esp), (b, -.001)] for b in w]
    g = M.varrer(Q, np.array(p), N, sup, cor, tampas=tampas, nome=nome)
    k = np.array([.5, quina, .98, .98, quina, .5] if not leve else [.6, 1.05, 1.05, .6])
    g.cor = np.clip(np.asarray(cor) * np.tile(k, len(Q))[: len(g.V), None], 0, 1)
    return g


def fita_pano(Q, N, larg, sup, cores, esp=.002, pregas=1, fundo=.006, giro=None, nome="ponta", leve=False, torce=0.):
    """Ponta de pano solta, com as duas faces e uma prega no meio. larg(t); fundo(t) ou número; giro final em rad."""
    t = np.linspace(0, 1, len(Q))
    w = np.array([larg(x) for x in t]) / 2
    f = np.array([fundo(x) for x in t]) if callable(fundo) else np.full(len(t), fundo)
    m = (2 * pregas + 1) if not leve else 3
    u = np.linspace(-1, 1, m)
    o = np.cos(np.pi * u * pregas) if m > 3 or pregas == 1 else np.array([0, 1, 0.])
    cima = np.stack([w[:, None] * u, f[:, None] * (.5 + .5 * o) + esp / 2], -1)
    baixo = np.stack([w[:, None] * u, f[:, None] * (.5 + .5 * o) - esp / 2], -1)[:, ::-1]
    pf = np.concatenate([cima, baixo], 1)
    if torce:
        T = unit(np.gradient(Q, axis=0))
        L = np.cross(N, T)
        a = torce * t ** 1.5
        N = unit(N * np.cos(a)[:, None] + L * np.sin(a)[:, None])
    g = M.varrer(Q, pf, N, sup, cores["base"], tampas=True, nome=nome)
    k = np.r_[.82 + .24 * (.5 + .5 * o), (.62 + .10 * (.5 + .5 * o))[::-1]]
    g.cor = np.clip(np.asarray(cores["base"]) * np.tile(k, len(Q))[: len(g.V), None], 0, 1)
    del giro
    return g


def no_pano(p, n, cima, tam, sup, cores, voltas=3, leve=False, nome="no"):
    """Nó de lenço: miolo e `voltas` tiras chatas que o abraçam em inclinações diferentes. tam = (largura, altura, saliência)."""
    n, cima = unit(np.asarray(n, float)), unit(np.asarray(cima, float))
    e1 = unit(np.cross(cima, n))
    e3 = np.cross(n, e1)
    a, b, c = np.asarray(tam, float) / 2
    B = np.stack([e1, n, e3], 1)
    k, l_ = (8, 5) if not leve else (6, 4)
    f = np.linspace(0, 2 * np.pi, k, endpoint=False)
    h = np.linspace(-.92, .92, l_)
    s = .80 if not leve else 1.
    A = np.array([np.c_[a * s * z * np.ones(k), c * s * np.sqrt(1 - z * z * .8) * np.cos(f), b * s * np.sqrt(1 - z * z * .8) * np.sin(f)] for z in h])
    g = M.grade(A @ B.T + p, sup, cores["base"] * .80, fechada=True, nome=nome)
    V0 = g.centros() - p
    nn = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
    if (nn * V0).sum() < 0:
        g.inverter()
    g = M.tampar(g)                                          # as pontas do miolo: sem elas o nó é um anel oco visto de lado
    g.ilha[:] = 0
    ms = [g]
    if not leve:
        for q, (inc, x0, w) in enumerate([(.10, -.50, .44), (-.32, .08, .50), (.30, .56, .42)][:voltas]):
            f = np.linspace(0, 2 * np.pi, 10, endpoint=False)
            x = x0 + inc * np.sin(f)
            r = np.sqrt(np.clip(1 - (x * .82) ** 2, .1, 1))
            C = np.c_[a * x, c * r * np.cos(f), b * r * np.sin(f)]
            nm = np.c_[.35 * x, np.cos(f) / c * a, np.sin(f) / b * a]
            z = varrer_anel(C @ B.T + p, unit(nm) @ B.T, a * w, .0045 + .001 * q, sup, cores)
            ms.append(z)
    return M.juntar(ms, nome)


def varrer_anel(C, N, w, h, sup, cores):
    g = M.varrer(C, [(-w, -.004), (-w * .72, h * .7), (0, h), (w * .72, h * .7), (w, -.004)], N, sup, cores["base"], fechada=True)
    # cor pela altura: vale escuro entre as voltas
    d = np.min(np.linalg.norm(g.V[:, None] - C[None], axis=2), 1)
    g.cor = np.clip(M.mistura(np.tile(cores["crista"], (len(g.V), 1)), np.tile(cores["vale"], (len(g.V), 1)), liso(w * .45, w * .98, d)), 0, 1)
    return g


def queda_de_ponta(p0, chao, comp, desvio, folga=.004, n=8, solta=.0, y_fora=(0, 1., 0)):
    """Linha de uma ponta solta que nasce em p0 e cai encostada no que houver por baixo. desvio: x final - x inicial."""
    e = np.asarray(y_fora, float)
    P_ = []
    for t in np.linspace(0, 1, n):
        x = np.array([p0[0] + desvio * t ** 1.2, 0, p0[2] - comp * t])
        o = x * [1, 0, 1] + e * .45
        h = chao.ray_cast(Vector(o), Vector(-e), .9)
        d = float(np.array(h[0]) @ e) if h[0] is not None else -9
        P_.append((x, d))
    d0 = float(np.asarray(p0) @ e)
    ds = np.maximum.accumulate([d0] + [-9] * (n - 1))
    s = np.array([d for _, d in P_])
    z = np.array([x[2] for x, _ in P_])
    al = np.maximum(s + folga, -9)
    al[0] = d0
    al = N_._teto(z, al)
    del ds
    return np.array([x * [1, 0, 1] + e * (a + solta * t) for (x, _), a, t in zip(P_, al, np.linspace(0, 1, n))])


def pesos_de(m, V, k=6):
    """Pesos da roupa `m` nos pontos V: a alça e a correia andam com o pano em que se apoiam, não com a pele."""
    from scipy.spatial import cKDTree
    d, i = cKDTree(m.V).query(V, k)
    w = 1 / np.maximum(d, 1e-4) ** 2
    return np.einsum("nk,nkb->nb", w / w.sum(1, keepdims=True), m.W[i])
