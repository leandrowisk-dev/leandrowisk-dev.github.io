"""O manto da Catarina: um pano só, dobrado em faixa, que faz X no peito e nas costas e ata nos rins. Medidas em metros.

Cada metade nasce no meio das costas (rins), passa por baixo do braço, cruza no peito, abre por cima do ombro contrário, cruza nas
costas e enfia por baixo do próprio pano, onde o nó a prende. A faixa anda assentada na roupa a partir da linha do meio, para os dois
lados, e onde passa por cima da outra sobe sem degrau."""
import numpy as np
from mathutils import Vector

from comum import avental as AE, malha as M, roupa as R
from comum.malha import liso, unit

# (x, y, z, largura): metade que nasce para a esquerda dela; a outra é o espelho
GUIA = [(.000, .16, .965, .110), (.110, .13, .967, .110), (.200, .02, .982, .110), (.215, -.08, .990, .112), (.150, -.19, 1.016, .120), (.000, -.23, 1.085, .130),
        (-.085, -.19, 1.150, .165), (-.138, -.11, 1.205, .190), (-.150, -.03, 1.230, .204), (-.136, .05, 1.200, .190), (-.080, .12, 1.150, .165), (.000, .14, 1.088, .130), (.055, .15, 1.030, .100), (.050, .16, .985, .075), (.030, .17, .955, .055)]


def _suave(X, voltas, f=.5, eixo=0):
    X = X.copy()
    for _ in range(voltas):
        a = np.take(X, np.r_[0, np.arange(X.shape[eixo] - 1)], eixo)
        b = np.take(X, np.r_[np.arange(1, X.shape[eixo]), X.shape[eixo] - 1], eixo)
        m = .5 * (a + b)
        k = np.full(X.shape[eixo], f)
        k[[0, -1]] = 0
        X = X + (m - X) * k.reshape([-1 if i == eixo else 1 for i in range(X.ndim)])
    return X


class Meia:
    """Uma metade: P[i, j] (linha ao longo, coluna de uma beira à outra), N, u e t."""

    def __init__(self, chao, s, n, cols):
        g = np.array(GUIA) * [s, 1, 1, 1]
        self.s = s
        fino = M.reamostrar(g[:, :3], n=121, fechada=False)
        Q, N = AE.assentar(fino, chao, .004, 121, voltas=10, puxa=.35)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
        self.comp = L[-1]
        # onde a linha assentada passa por cada ponto do guia
        k = [int(np.linalg.norm(Q - p, axis=1).argmin()) for p in g[:, :3]]
        k = np.maximum.accumulate(k)
        tg = L[k] / L[-1]
        t0 = np.linspace(0, 1, n)
        Qi = np.stack([np.interp(t0, L / L[-1], Q[:, i]) for i in range(3)], 1)
        Ni = unit(np.stack([np.interp(t0, L / L[-1], N[:, i]) for i in range(3)], 1))
        Ni = unit(_suave(Ni, 3))
        w = np.interp(t0, tg, g[:, 3])
        T = unit(np.gradient(Qi, axis=0))
        la = unit(np.cross(Ni, T))
        self.t, self.u = t0, np.asarray(cols, float)
        P_, N_ = np.zeros((n, len(cols), 3)), np.zeros((n, len(cols), 3))
        meio = int(np.abs(self.u).argmin())
        for i in range(n):
            for lado in (1, -1):
                p, d, u0 = Qi[i].copy(), la[i] * lado, 0.
                js = range(meio, len(cols)) if lado > 0 else range(meio, -1, -1)
                for j in js:
                    falta = (abs(self.u[j]) - u0) * w[i] / 2
                    m = max(1, int(np.ceil(falta / .012)))
                    for _ in range(m if falta > 1e-9 else 0):
                        q, nn, _d = M.perto(chao, p + d * falta / m)
                        p = q + nn * .004
                        d = unit(d - nn * (d @ nn))
                    P_[i, j], N_[i, j] = p, M.perto(chao, p)[1]
                    u0 = abs(self.u[j])
        self.P, self.N, self.w = _suave(_suave(P_, 4), 2, eixo=1), unit(_suave(_suave(N_, 3), 2, eixo=1)), w
        self.k_frente, self.k_ombro, self.k_costas = tg[5], tg[8], tg[11]
        self.dorso = np.zeros((n, len(cols)))

    def dobra(self, fundo=.013):
        """Duas dobras compridas: fundas e juntas nos cruzamentos e nos rins, mortas em cima do ombro."""
        t, u = self.t[:, None], self.u[None]
        perto = np.maximum.reduce([np.exp(-((t - k) / .13) ** 2) for k in (0., self.k_frente, self.k_costas, 1.)])
        k = .30 + .70 * perto
        f = (u * (1 + .10 * np.sin(9 * t)) + 1) * 1.5            # vales em u = -1/3 e 1/3
        o = R.onda(f, 1.7)
        o = np.where(np.abs(u) > .70, np.maximum(o, .55 + .45 * liso(1., .75, np.abs(u))), o)
        self.H = (o * 2 - 1) * k
        return fundo * o * k

    def sobre(self, bvh, onde, folga=.0035):
        """Sobe por cima do que houver em `bvh` onde `onde(t)` > 0, sem degrau."""
        from scipy.ndimage import gaussian_filter, maximum_filter
        ni, nj = self.P.shape[:2]
        e = np.zeros((ni, nj))
        for i in range(ni):
            if onde(self.t[i]) <= 0:
                continue
            for j in range(nj):                              # o vértice e os meios até os vizinhos: a faixa é reta entre eles
                for di, dj in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1)):
                    a, b = min(max(i + di, 0), ni - 1), min(max(j + dj, 0), nj - 1)
                    p, n = .5 * (self.P[i, j] + self.P[a, b]), unit(self.N[i, j] + self.N[a, b])
                    h = bvh.ray_cast(Vector(p + n * .05), Vector(-n), .09)
                    if h[0] is not None:
                        e[i, j] = max(e[i, j], .05 - h[3] + folga)
        d = max(1, int(round(.018 / (self.comp / len(self.t)))))
        e = np.maximum(gaussian_filter(maximum_filter(e, (2 * d + 1, 3)), (d * .8, .8), mode="nearest"), e)
        self.dorso = np.maximum(self.dorso, e)


def superficie(a, folga, rel):
    return a.P + a.N * (folga - .004 + rel + a.dorso)[..., None]


def malha(a, folga, sup, co, leve, fundo=.013, chao=None):
    """Grade com a beirada: vira para dentro e desce até a roupa em `chao`, sem deixar fresta."""
    rel = a.dobra(fundo)
    P_ = superficie(a, folga, rel)
    n = len(a.t)
    beira = []
    for j, v in ((0, 1), (-1, -2)):
        d = unit(P_[:, j] - P_[:, v])
        x = P_[:, j] - a.N[:, j] * .0045 + d * .0015
        y = P_[:, j] - a.N[:, j] * .0110 - d * .008
        for i in range(n):
            p = x[i] - d[i] * .006
            h = chao.ray_cast(Vector(p + a.N[i, j] * .003), Vector(-a.N[i, j]), .060)
            if h[0] is not None:
                y[i] = np.array(h[0]) - a.N[i, j] * .0012
                if h[3] < .0075:
                    x[i] = .5 * (P_[i, j] + y[i]) + d[i] * .002
        if leve:
            x = y + d * .008
        beira.append([y, x] if not leve else [x])
    G = np.concatenate([np.stack(beira[0], 1), P_, np.stack(beira[1][::-1], 1)], 1)
    cor = R._cor_prega(np.clip(a.H, -1, 1), co)
    cc = np.tile(co["crista"], (n, 1, 1)).reshape(n, 1, 3)
    b = [cc * .42, cc * .85] if not leve else [cc * .5]
    cor = np.concatenate([*b, cor, *b[::-1]], 1)
    m = M.grade(G, sup, np.clip(cor, 0, 1), nome="manto")
    if (m.normais() * np.concatenate([np.repeat(a.N[:, :1], len(b), 1), a.N, np.repeat(a.N[:, -1:], len(b), 1)], 1).reshape(-1, 3)).sum() < 0:
        m.inverter()
    # o fio do pano corre ao longo da faixa
    m.UV = m.UV[:, :, ::1].copy()
    return m


def cobre(ms, V, margem=.028):
    """True para o ponto V que fica por baixo do manto a mais de `margem` da beira dele (a roupa ali nunca é vista)."""
    b = M.juntar([M.Malha(m.V, m.F, sup="?") for m in ms])
    bv = b.bvh()
    ct = np.vstack([b.V[k] for k in M.contornos(b)]) if False else np.vstack([m._beira for m in ms])
    from scipy.spatial import cKDTree
    d = cKDTree(ct).query(V)[0]
    out = np.zeros(len(V), bool)
    for i, v in enumerate(V):
        if d[i] > margem:
            q, nn, dist = M.perto(bv, v)
            out[i] = (v - q) @ nn < .001 and np.linalg.norm(v - q) < .030
    return out
