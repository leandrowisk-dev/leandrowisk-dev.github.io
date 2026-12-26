"""A forma de um bicho como campo (mm, negativo por dentro): perfis tirados de lado e de frente, soldados uns aos outros.

`Perfil` é um corpo comprido descrito por estações: em cada ponto do eixo diz onde está a borda de cima, a de baixo e as dos lados,
como quem decalca um desenho de anatomia. `Forma` junta perfis, bolas e inchaços. Só o lado esquerdo (+X) se descreve; o direito é espelho."""
from __future__ import annotations

import numpy as np
from scipy.interpolate import PchipInterpolator


def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25


def smax(a, b, k):
    return -smin(-a, -b, k)


def liso(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Perfil:
    """tab: linhas (t, a0, a1, b0, b1[, n[, c]]): ao longo do eixo `d`, a borda vai de a0 a a1 no sentido `a` e de b0 a b1 no `b`.
    n = quadradura (2 elipse); c = onde cai a parte mais larga entre a0 e a1 (0 a 1)."""

    def __init__(self, o, d, a, b, tab):
        self.o, self.R = np.asarray(o, float), np.array([d, a, b], float)
        self.R /= np.linalg.norm(self.R, axis=1, keepdims=True)
        T = np.array([list(l_) + [2., .5][len(l_) - 5:] for l_ in tab], float)
        T = T[np.argsort(T[:, 0])]
        self.t0, self.t1 = T[0, 0], T[-1, 0]
        self.f = PchipInterpolator(T[:, 0], T[:, 1:])

    def __call__(self, P):
        q = (P - self.o) @ self.R.T
        t = np.clip(q[:, 0], self.t0, self.t1)
        a0, a1, b0, b1, n, c = self.f(t).T
        ac, bc = a0 + (a1 - a0) * c, (b0 + b1) / 2
        da, db = q[:, 1] - ac, q[:, 2] - bc
        ha, hb = np.maximum(np.where(da > 0, a1 - ac, ac - a0), .5), np.maximum((b1 - b0) / 2, .5)
        A, B = np.abs(da) / ha + 1e-6, np.abs(db) / hb + 1e-6
        r = (A ** n + B ** n) ** (1 / n)
        g = np.hypot((A / r) ** (n - 1) / ha, (B / r) ** (n - 1) / hb)
        f = (r - 1) / g
        fora = np.abs(q[:, 0] - t)
        return np.where(fora > 0, np.hypot(np.maximum(f, 0), fora) + np.minimum(f, 0) * (fora == 0), f)


class Bola:
    """Elipsoide de raios r nos eixos d, u e no terceiro."""

    def __init__(self, c, r, d=(0, -1, 0), u=(0, 0, 1)):
        d = np.asarray(d, float) / np.linalg.norm(d)
        u = np.asarray(u, float) - d * np.dot(u, d)
        u /= np.linalg.norm(u)
        self.c, self.r, self.R = np.asarray(c, float), np.asarray(r, float), np.array([d, u, np.cross(d, u)])

    def __call__(self, P):
        q = (P - self.c) @ self.R.T
        k0, k1 = np.linalg.norm(q / self.r, axis=1), np.linalg.norm(q / self.r ** 2, axis=1)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


class Corda:
    """Tubo por pontos com raio em cada um (cauda, dedo)."""

    def __init__(self, pts, raios, achata=1., macio=False):
        p, r = np.asarray(pts, float), np.asarray(raios, float)
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        u = np.linspace(0, t[-1], 1 + 4 * (len(p) - 1)) if macio else t
        self.p, self.r, self.x = PchipInterpolator(t, p)(u), PchipInterpolator(t, r)(u), achata

    def __call__(self, P):
        out = np.full(len(P), 9e9)
        P = P * [1 / self.x, 1, 1]
        p = self.p * [1 / self.x, 1, 1]
        for a, b, ra, rb in zip(p[:-1], p[1:], self.r[:-1], self.r[1:]):
            d = b - a
            t = np.clip((P - a) @ d / (d @ d), 0, 1)
            out = np.minimum(out, np.linalg.norm(P - a - t[:, None] * d, axis=1) - (ra + (rb - ra) * t))
        return out


class Inchaco:
    """Músculo ou cova: empurra a superfície `mm` para fora (negativo: para dentro), com raios r em volta de c."""

    def __init__(self, c, r, mm, d=(0, 0, 1), u=(0, -1, 0)):
        b = Bola(c, r, d, u)
        self.c, self.r, self.R, self.mm = b.c, b.r, b.R, mm

    def __call__(self, P):
        q = (P - self.c) @ self.R.T
        return self.mm * np.exp(-((q / self.r) ** 2).sum(1))


class Degrau:
    """Onde o pelo comprido acaba em cima do curto: cresce até à linha a-b (y, z) e cai a pique para trás dela. `rampa` = de quão longe vem a crescer."""

    def __init__(self, a, b, mm, macio=10., rampa=120., pontas=None):
        self.a, self.mm, self.macio, self.rampa, self.pontas = np.asarray(a, float), mm, macio, rampa, pontas
        d = np.asarray(b, float) - a
        self.d, self.L = d / np.linalg.norm(d), np.linalg.norm(d)
        self.n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
        self.n *= np.sign(self.n[0])                         # aponta para trás (+Y)

    def __call__(self, P):
        e = (P[:, 1:] - self.a) @ self.n
        f = self.mm * liso(self.macio, -self.macio, e) * liso(-self.rampa, 0, e)
        if self.pontas:                                      # morre em mm antes de cada ponta da linha
            t = (P[:, 1:] - self.a) @ self.d
            f = f * liso(0, self.pontas, t) * liso(self.L, self.L - self.pontas, t)
        return f


class Forma:
    """partes: [(nome, primitiva, solda em mm)] somadas pela ordem; inchacos: lista. Simétrica em X."""

    def __init__(self, partes, inchacos=()):
        self.partes, self.inch = partes, list(inchacos)

    def campo(self, P, so=None):
        P = np.array(P, float).reshape(-1, 3)
        P[:, 0] = np.abs(P[:, 0])
        f = None
        for nome, p, k in self.partes:
            if so is not None and nome not in so:
                continue
            g = p(P)
            f = g if f is None else smin(f, g, k)
        for i in self.inch:
            f = f - i(P)
        return f

    def grad(self, P, e=1.2, so=None):
        P = np.asarray(P, float)
        D = np.stack([self.campo(P + d, so) - self.campo(P - d, so) for d in np.eye(3) * e], -1)
        return D / np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9)

    def encostar(self, P, voltas=6, so=None, passo=30.):
        """Leva os pontos à superfície, pelo caminho mais curto."""
        P = np.array(P, float)
        for _ in range(voltas):
            P -= np.clip(self.campo(P, so), -passo, passo)[:, None] * self.grad(P, 1.5, so) * .9
        return P

    def raio(self, O, D, ate=260., passo=3., so=None):
        """Primeira saída do corpo a partir de O (dentro) no sentido D."""
        O, D = np.asarray(O, float), np.asarray(D, float)
        t = np.arange(0, ate, passo)
        F = self.campo((O[:, None] + D[:, None] * t[None, :, None]).reshape(-1, 3), so).reshape(len(O), -1)
        k = np.argmax(F > 0, 1)
        k = np.where((F > 0).any(1), np.maximum(k, 1), len(t) - 1)
        a, b = t[k - 1], t[k]
        for _ in range(12):
            m = (a + b) / 2
            f = self.campo(O + D * m[:, None], so) > 0
            a, b = np.where(f, a, m), np.where(f, m, b)
        return O + D * a[:, None]

    def _grade(self, caixa, passo):
        """O campo numa grade: grosso em todo o lado, fino só perto da pele e no lado esquerdo."""
        from scipy.ndimage import zoom
        (x1, y0, y1, z1) = caixa
        eixos = [np.arange(-round(x1 / passo), round(x1 / passo) + 1) * passo, np.arange(y0, y1, passo), np.arange(-passo * 2, z1, passo)]
        G = np.stack(np.meshgrid(*eixos, indexing="ij"), -1)
        g = G[::4, ::4, ::4]
        f = zoom(self.campo(g.reshape(-1, 3)).reshape(g.shape[:3]), [n / m for n, m in zip(G.shape[:3], g.shape[:3])], order=1)
        q = (np.abs(f) < passo * 7) & (G[..., 0] >= -passo)
        f[q] = np.concatenate([self.campo(p) for p in np.array_split(G[q], 12)])
        n = len(eixos[0])
        m = eixos[0] < -passo
        f[m] = f[n - 1 - np.where(m)[0]]
        return f, eixos

    def densa(self, caixa, passo=4.):
        """Cubos marchantes: (V, F) do bicho inteiro, para ver a forma."""
        from skimage.measure import marching_cubes
        f, eixos = self._grade(caixa, passo)
        V, F, _, _ = marching_cubes(f, 0, spacing=(passo,) * 3)
        return V + [e[0] for e in eixos], F

    def rapida(self, caixa=(170, -900, 560, 900), passo=3.5):
        """A mesma forma lida de uma grade: para a pintura, que pergunta milhões de vezes."""
        return Tabela(*self._grade(caixa, passo), passo)


class Tabela(Forma):
    def __init__(self, f, eixos, passo):
        from scipy.ndimage import spline_filter
        self.c, self.o, self.p = spline_filter(f, 3).astype(np.float32), np.array([e[0] for e in eixos]), passo

    def campo(self, P, so=None):
        from scipy.ndimage import map_coordinates
        return map_coordinates(self.c, ((np.asarray(P, float) - self.o) / self.p).T, order=3, prefilter=False, mode="nearest")
