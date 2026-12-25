"""O véu da Dórdia: um pano só de linho cru, da testa ao joelho, aberto à frente. Medidas em metros.

É cortado na POSE PARADA, por cima do vestido já posto: grade de colunas que nascem na testa, passam pela cabeça e pelos
ombros, pousam no antebraço e caem. As doze pregas são desenhadas; depois o pano pousa (`_sair`) e ganha sobra onde o braço
a pede (`folgar`). No fim volta à T-pose pelo inverso da mistura dos ossos (`despor`): na parada, a pose que o jogo mostra
quase sempre, ele fica como caiu. Coluna u: +1 = beira esquerda, 0 = meio das costas, -1 = beira direita."""
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.spatial import ConvexHull, cKDTree

import pecas as PE
from comum import avental as AE, corpo as C, malha as M, roupa as R
from comum.malha import liso, unit

CY = -.020                                   # eixo do véu
H0 = np.array([0, -.045, 1.480])             # centro da cabeça
Z_PESCOCO = 1.350
FOLGA, ESP = .0075, .0025
Z_F, Z_T = .470, .440                        # barra na frente e atrás
N_PREGAS, FUNDO = 12, .040
LISTAS = (.034, .052)
LARG_LISTA = .009
ALISA = (4.0, 5.0)                          # quanto os pesos se espalham, em linhas e colunas da grade fina
ZC_ALTO = 1.015                             # abaixo disto o véu não pousa em nada: pende


def despor(c, ps, V, W):
    A = np.einsum("nb,bij->nij", W, ps.deltas())
    return np.einsum("nij,nj->ni", np.linalg.inv(A[:, :3, :3]), V - A[:, :3, 3])


def quatro(W):
    """Quatro ossos por ponto, soma 1. Já aqui, para todas as folhas do véu receberem o mesmo corte."""
    W = W.copy()
    np.put_along_axis(W, np.argsort(-W, -1)[..., 4:], 0, -1)
    return W / W.sum(-1, keepdims=True)


def beira(z):
    """Ângulo da beira da frente (graus, 0 = frente) por altura: abre no pescoço, fecha no peito, pousa no antebraço, volta a fechar."""
    return np.interp(z, [.44, .60, .75, .90, 1.00, 1.05, 1.12, 1.20, 1.28, 1.35], [36, 40, 44, 48, 50, 49, 45, 43, 50, 62])


def _fim(a):
    """Raio da barra: 700 de largura, 520 de fundo."""
    s, k = np.sin(a), np.cos(a)
    return 1 / np.sqrt((s / .338) ** 2 + (k / np.where(k > 0, .262, .232)) ** 2)


class Envoltoria:
    """Para cada ângulo, o fio esticado do pescoço à barra por cima do que houver embaixo (casco convexo no plano vertical)."""

    def __init__(self, b, cab, n=72):
        self.th = np.linspace(-np.pi, np.pi, n, endpoint=False)
        self.fios = []
        for a in self.th:
            d = np.array([np.sin(a), -np.cos(a)])
            zb = Z_F + (Z_T - Z_F) * (1 - np.cos(a)) / 2 + .007 * np.sin(2 * a + .7) + .005 * np.sin(5 * a + 2)
            P = []
            for z in np.linspace(zb, 1.29, 64):
                r = M.mais_longe(b, (0, CY, z), (*d, 0), .6)
                if np.isfinite(r):
                    P.append((r + FOLGA + .007 * liso(1.22, 1.08, z), z))
            for r in np.arange(.07, .36, .008):
                h = b.ray_cast(Vector((d[0] * r, CY + d[1] * r, 1.40)), Vector((0, 0, -1)), .40)
                if h[0] is not None:
                    P.append((r, h[0].z + FOLGA))
            rc = np.nanmax([M.mais_longe(cab, (0, CY, Z_PESCOCO + dz), (*d, 0), .3) for dz in (.03, .06, .09, .12)] + [.06])
            topo = (float(np.clip(rc * 1.0, .084, .114)), Z_PESCOCO)      # do lado da cabeça o pano já desce afastado do pescoço
            P = np.array(P + [topo, (float(_fim(a)), zb)])
            P = P[(P[:, 1] >= zb - 1e-6) & (P[:, 1] <= Z_PESCOCO)]
            H = np.vstack([P, [[0, Z_PESCOCO], [0, zb]]])
            v = H[ConvexHull(H).vertices]
            v = v[v[:, 0] > 1e-6]
            v = v[np.argsort(-v[:, 1] + v[:, 0] * 1e-3)]
            v = v[np.r_[True, np.diff(v[:, 0]) > -.2]]
            self.fios.append((v, np.r_[0, np.cumsum(np.linalg.norm(np.diff(v, axis=0), axis=1))]))
        q = np.linspace(0, 1, 60)
        T = np.array([[np.interp(q * s[-1], s, v[:, k]) for k in (0, 1)] for v, s in self.fios])       # [ângulo, (r, z), q]
        self.T = gaussian_filter1d(T, 1.0, axis=0, mode="wrap")
        self.L = np.array([s[-1] for _, s in self.fios])

    def __call__(self, a, q):
        """(r, z) no ângulo a e fração q do fio."""
        a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float))
        n = len(self.th)
        x = ((a + np.pi) / (2 * np.pi) * n) % n
        i, f = np.floor(x).astype(int) % n, x - np.floor(x)
        y = np.clip(q, 0, 1) * 59
        j = np.minimum(np.floor(y).astype(int), 58)
        g = y - j
        out = []
        for k in (0, 1):
            t = self.T[:, k]
            v = lambda ii, jj: t[ii % n, jj]  # noqa: E731, B023
            out.append((v(i, j) * (1 - g) + v(i, j + 1) * g) * (1 - f) + (v(i + 1, j) * (1 - g) + v(i + 1, j + 1) * g) * f)
        return out


def _slerp(a, b, t):
    a, b = unit(a), unit(b)
    w = np.arccos(np.clip((a * b).sum(-1), -1, 1))[..., None]
    s = np.maximum(np.sin(w), 1e-6)
    return (np.sin((1 - t) * w) * a + np.sin(t * w) * b) / s


class Veu:
    def __init__(self, c, p, ps, fino=8, nh=20, nb=48):
        self.c, self.ps = c, ps
        posta = lambda *ks: M.juntar([M.Malha(ps.malha(p[k]), p[k].F, sup="?") for k in ks if k in p])  # noqa: E731
        self.solidos = posta("vestido_corpo", "vestido_cintura", "vestido_saia", "gola", "manga_E", "manga_D", "matraca")
        self.roupa = posta("vestido_corpo", "vestido_cintura", "vestido_saia", "gola", "manga_E", "manga_D")
        self.roupa.W = np.vstack([p[k].W for k in ("vestido_corpo", "vestido_cintura", "vestido_saia", "gola", "manga_E", "manga_D")])
        a = c.alta.copia()
        a.V = PE.sob_o_veu(a.V)
        a.W = c.alta.W
        f = (c.peso("Head", "Neck")[np.maximum(a.F, 0)] > .5).all(1) & (a.sup == 0)
        a = a.filtra(f)
        self.cabeca = M.juntar([M.Malha(ps.malha(a), a.F, sup="?"), posta("cabelo")])
        self.tudo = M.juntar([self.solidos, self.cabeca])
        self._desenho(ps, fino, nh, nb)

    def _desenho(self, ps, fino, nh, nb):
        r = np.random.default_rng(5)
        m = N_PREGAS * fino + 1
        env = self.env = Envoltoria(self.solidos.bvh(), self.cabeca.bvh())
        # pregas desiguais: a posição de cada vale em u
        w = 1 + .42 * r.uniform(-1, 1, N_PREGAS) + .55 * np.sin(np.pi * (np.arange(N_PREGAS) + .5) / N_PREGAS) ** 2      # mais largas atrás
        w[[0, -1]] *= .85
        v = np.r_[0, np.cumsum(w)] / w.sum()
        x = np.linspace(0, N_PREGAS, m)
        u = 1 - 2 * np.interp(x, np.arange(N_PREGAS + 1), v)
        self.u, self.fase = u, x
        self.forca = 1 + .30 * r.uniform(-1, 1, N_PREGAS + 1)
        # ---- cabeça ----
        D = ps.delta("Head")
        no = lambda q: q @ D[:3, :3].T + D[:3, 3]  # noqa: E731
        au = np.abs(u)
        S = np.c_[.052 * np.sin(u * np.pi / 2), -.146 + .034 * au ** 2.2, 1.5475 - .009 * au ** 2.4]
        S = no(S)
        h0 = no(H0[None])[0]
        for j in range(m):                                   # a beira da testa pousa no cabelo
            d = unit((S[j] - h0)[None])[0]
            S[j] = h0 + d * (M.mais_longe(self.cabeca.bvh(), h0, d, .3) + .0040)
        self.h0 = h0
        a = np.radians(96) * u
        Cr = np.c_[np.sin(a), .42 - .74 * au ** 1.6, np.cos(a) - .10 * au]
        Cr = Cr @ D[:3, :3].T
        th = np.where(u >= 0, np.pi - au * (np.pi - np.radians(beira(Z_PESCOCO))), -(np.pi - au * (np.pi - np.radians(beira(Z_PESCOCO)))))
        rn, zn = env(th, 0 * th)
        N_ = np.c_[np.sin(th) * rn, CY - np.cos(th) * rn, zn]
        bh = self.cabeca.bvh()
        t = np.linspace(0, 1, nh)
        L = np.zeros((nh, m, 3))
        for i, q in enumerate(t):
            k = .50
            d = _slerp(S - h0, Cr, np.full((m, 1), q / k)) if q <= k else _slerp(Cr, N_ - h0, np.full((m, 1), (q - k) / (1 - k)))
            d = unit(d)
            for j in range(m):
                h = M.mais_longe(bh, h0, d[j], .3)
                rr = (h if np.isfinite(h) else .09) + .0060
                rt = np.linalg.norm(S[j] - h0) * max(1 - q * 4, 0) + np.linalg.norm(N_[j] - h0) * liso(.62, 1, q)
                kk = max(1 - q * 4, 0) + liso(.62, 1, q)
                L[i, j] = h0 + d[j] * (rr * (1 - kk) + rt)
        # ---- dos ombros à barra ----
        s = np.linspace(0, 1, nb + 1)[1:] ** .96
        B = np.zeros((nb, m, 3))
        TH = np.zeros((nb, m))
        for i, q in enumerate(s):
            z = np.full(m, 1.0)
            for _ in range(6):
                b = np.pi - au * (np.pi - np.radians(beira(z)))
                tt = np.where(u >= 0, b, -b)
                rr, z = env(tt, np.full(m, q))
            TH[i] = tt
            B[i] = np.c_[np.sin(tt) * rr, CY - np.cos(tt) * rr, z]
        P = np.vstack([L, B])
        P = gaussian_filter(P, (1.0, 1.4, 0), mode="nearest") * np.r_[0, 0, np.ones(len(P) - 2)][:, None, None] + P * np.r_[1, 1, np.zeros(len(P) - 2)][:, None, None]
        self.nh, self.n, self.m = nh, len(P), m
        # ---- pregas: nascem no ombro e na nuca, redondas na crista, estreitas no vale ----
        N = self._fora(P)
        z = P[..., 2]
        o = R.onda(x)[None] * np.ones((self.n, 1))
        f = np.interp(x, np.arange(N_PREGAS + 1), self.forca)[None]
        cima = liso(1.33, .62, z) ** .85
        amp = FUNDO * f * (.10 * liso(1.42, 1.30, z) + .90 * cima)
        amp = amp * (1 - .55 * liso(.88, 1.0, au))                        # a beira cai lisa
        self.h = (o * 2 - 1) * np.clip(amp / FUNDO, 0, 1.1)
        P = P + N * (amp * o)[..., None]
        # três rugas curtas da têmpora para trás
        for k, (z0, inc) in enumerate(((1.505, .10), (1.478, .02), (1.448, -.10))):
            q = P @ D[:3, :3] - 0
            dd = (q[..., 2] - z0 - inc * (q[..., 1] + .06)) / .0065
            g = np.exp(-dd ** 2) * liso(-.085, -.055, q[..., 1]) * liso(.035, -.005, q[..., 1]) * (np.abs(q[..., 0]) > .05)
            P = P + N * (.0045 * g)[..., None]
            self.h = self.h + .8 * g - .5 * np.exp(-(dd - 1.7) ** 2) * (g > .02)
        # duas rugas na nuca: a sobra que cede quando a cabeça vira
        nu = liso(.55, .25, au)[None] * (np.exp(-((z - 1.405) / .010) ** 2) + np.exp(-((z - 1.365) / .011) ** 2))
        P = P + N * (.009 * nu)[..., None]
        self.P, f = self._sair(P, self.tudo.bvh(), self._fora, .0065)
        print("véu: ainda dentro (mm)", round(f, 1), flush=True)
        self._pesos()
        self._repor()

    def _normal(self, P):
        di, dj = np.gradient(P, axis=0), np.gradient(P, axis=1)
        N = unit(np.cross(dj, di))
        r = P - np.array([0, CY, 1.0]) * [1, 1, 0] - np.stack([0 * P[..., 0], 0 * P[..., 0], np.minimum(P[..., 2], 1.40)], -1)
        return N * np.sign((N * r).sum(-1, keepdims=True).sum())

    # ----------------------------------------------------------------------
    def _fora(self, P):
        """Para onde o pano sai: a normal do corpo do véu; na cabeça, onde as colunas nascem juntas, o raio a partir do centro dela."""
        N = self._normal(P)
        k = liso(self.nh * .95, self.nh * .70, np.arange(self.n))[:, None, None]
        return unit(N * (1 - k) + unit(P - self.h0) * k)

    def _sair(self, P, b, fora, folga, voltas=8, pontos=((0, 0), (.5, 0), (0, .5), (.5, .5)), junta=(1.2, 1.6), alcance=.050, peso=None):
        """O pano só pousa: onde o que está embaixo passa por ele entre dois fios, ele sai, e a vizinhança acompanha. Devolve (P, quanto faltou em mm)."""
        n, m = P.shape[:2]
        for v in range(voltas):
            N = fora(P)
            quer = np.zeros((n, m))
            for a, e in pontos:
                Q = P[:-1, :-1] * (1 - a) * (1 - e) + P[:-1, 1:] * (1 - a) * e + P[1:, :-1] * a * (1 - e) + P[1:, 1:] * a * e
                Nq = unit(N[:-1, :-1] + N[1:, 1:])
                for i in range(n - 1):
                    for j in range(m - 1):
                        if peso is not None and peso[i, j] < .05:
                            continue
                        h = b.ray_cast(Vector(Q[i, j] + Nq[i, j] * alcance), Vector(-Nq[i, j]), alcance + folga)
                        if h[0] is not None:
                            f = alcance + folga - h[3]
                            if 2e-4 < f < alcance * .8:
                                x = quer[i:i + 2, j:j + 2]
                                np.maximum(x, f, out=x)
            if quer.max() < 8e-4:
                break
            k = np.maximum(gaussian_filter(quer, junta, mode="nearest"), quer * .9)
            P = P + N * k[..., None]
        return P, float(quer.max()) * 1000

    def folgar(self, poses, folga=.004, teto=.022):
        """A sobra nos ombros e cotovelos: onde a manga fura o pano noutra pose, o pano ganha ali, já na parada, o que lhe falta."""
        self.poses = poses
        self.obst = [M.juntar([M.Malha(ps.malha(self.c.pecas[k]), self.c.pecas[k].F, sup="?") for k in ("manga_E", "manga_D", "vestido_corpo", "matraca")]).bvh() for ps in poses]
        self.P = self._sobra(self.P, self.W, self._fora(self.P), folga, teto, ((3.6, 5.0), (2.2, 2.2)), .35)
        z = self.P[..., 2]                                   # nas espáduas o pano corre liso: sem covas entre o que foi empurrado e o que não foi
        k = (liso(1.05, 1.15, z) * liso(1.375, 1.33, z))[..., None]
        P = self.P * (1 - k) + gaussian_filter(self.P, (3.0, 3.0, 0), mode="nearest") * k
        self.P, _ = self._sair(P, self.tudo.bvh(), self._fora, .0050, junta=(2.5, 3.0))
        self._repor()

    def _passa(self, P, W3, N0, folga, pontos=((0, 0),), de=None):
        """Quanto (m) a manga passa por cada nó em alguma das `self.poses`. Devolve (n, m) e o resumo por pose."""
        c, (n, m) = self.c, P.shape[:2]
        W = W3.reshape(n * m, -1)
        A0 = np.linalg.inv(np.einsum("nb,bij->nij", W, self.ps.deltas())[:, :3, :3])
        V0 = despor(c, self.ps, P.reshape(-1, 3), W)
        soma, rel = np.zeros((n, m)), []
        for ps, b in zip(self.poses, self.obst):
            D = ps.deltas()
            A = np.einsum("nb,bij->nij", W, D)[:, :3, :3]
            V = C.deformar(V0, W, D).reshape(n, m, 3)
            N = self._normal(V)
            alvo = unit(np.einsum("nij,nj->ni", A @ A0, N0.reshape(-1, 3))).reshape(n, m, 3)      # para onde "fora da parada" aponta agora
            alvo = np.where(((alvo * N).sum(-1) > .3)[..., None], alvo, N)
            quer = np.zeros((n, m))
            for a, e in pontos:
                for i in range(self.nh if de is None else de, n - (a > 0)):
                    for j in range(m - (e > 0)):
                        ij = [((i, j), (1 - a) * (1 - e))] + [((i, j + 1), (1 - a) * e)] * (e > 0) + [((i + 1, j), a * (1 - e))] * (a > 0) + [((i + 1, j + 1), a * e)] * (a > 0 and e > 0)
                        d = unit(sum(alvo[k] * x for k, x in ij)[None])[0]
                        h = b.ray_cast(Vector(sum(V[k] * x for k, x in ij) + d * .075), Vector(-d), .075 + folga)
                        if h[0] is not None and h[1].dot(Vector(d)) > 0:
                            f = .075 + folga - h[3]
                            if f < .070:
                                x = quer[i:i + 1 + (a > 0), j:j + 1 + (e > 0)]
                                np.maximum(x, f, out=x)
            rel.append((round(float(quer.max()) * 1000), int((quer > folga).sum())))
            soma = np.maximum(soma, quer)
        return soma, rel

    def _sobra(self, P0, W3, N0, folga, teto, sg, crua, voltas=3, **kw):
        """P0 com a sobra pedida pelas poses. `sg`: quanto se espalha; `crua`: fração que fica no próprio ponto."""
        P, dado = P0, 0.
        for volta in range(voltas):
            soma, rel = self._passa(P, W3, N0, folga, **kw)
            print("véu: a manga passa (mm, pontos) por pose", rel, "sobra", round(float(np.max(dado)) * 1000, 1), flush=True)
            if volta == voltas - 1:
                break
            soma = np.maximum(gaussian_filter(soma, sg[0], mode="nearest") * 1.8, soma * crua)
            dado = np.minimum(dado + gaussian_filter(soma, sg[1], mode="nearest"), teto)
            P = P0 + N0 * dado[..., None]
        return P

    def _repor(self):
        self.V = despor(self.c, self.ps, self.P.reshape(-1, 3), self.W.reshape(self.n * self.m, -1)).reshape(self.n, self.m, 3)

    def _pesos(self):
        """Onde o pano pousa, os pesos do que está embaixo; daí para baixo passa em 110 mm para o osso que pende: a asa dos lados, o meio nas costas."""
        c, P, n, m = self.c, self.P, self.n, self.m
        V = P.reshape(-1, 3)
        i = c.i
        z = P[..., 2]
        th = np.arctan2(P[..., 0], -(P[..., 1] - CY))
        be = np.degrees(np.pi - np.abs(th))                  # 0 = meio das costas
        ce = self.roupa.centros()
        cima = self.roupa.filtra(ce[:, 2] > ZC_ALTO)
        Wc = AE.pesos_de(cima, V, 14).reshape(n, m, -1)
        d = cKDTree(cima.V).query(V)[0].reshape(n, m)
        passo = np.r_[np.zeros((1, m)), np.linalg.norm(np.diff(P, axis=0), axis=2)]
        s = np.cumsum(passo, 0)
        fim = np.zeros(m)
        for j in range(m):
            k = np.where((d[:, j] < .026) & (z[:, j] > ZC_ALTO))[0]
            fim[j] = s[k[-1], j] if len(k) else s[(z[:, j] > 1.20).sum(), j]
        fim = gaussian_filter1d(fim, 4., mode="nearest")
        H = s - fim[None]
        pende = liso(-.030, .095, H)
        lado = liso(30, 78, be)
        t2 = liso(.88, .68, z)
        t1 = 1 - t2
        E = c.w(n * m).reshape(n, m, -1) * 0
        for nome, x in (("sec_veu_E", lado * (th > 0)), ("sec_veu_D", lado * (th <= 0)), ("sec_veu_T1", (1 - lado) * t1), ("sec_veu_T2", (1 - lado) * t2)):
            E[..., i(nome)] = x
        br = Wc[..., [i("LeftArm"), i("LeftForeArm"), i("LeftHand"), i("RightArm"), i("RightForeArm"), i("RightHand")]].sum(-1)
        Wc[..., i("LeftForeArm")] += Wc[..., i("LeftHand")]
        Wc[..., i("RightForeArm")] += Wc[..., i("RightHand")]
        Wc[..., [i("LeftHand"), i("RightHand")]] = 0
        ant = Wc[..., i("LeftForeArm")] + Wc[..., i("RightForeArm")]
        solto = .06 * liso(.3, .9, br) + .30 * ant           # no antebraço o pano escorrega: parte dele já é do osso que pende
        A = np.zeros_like(Wc)
        A[..., i("sec_veu_E")], A[..., i("sec_veu_D")] = th > 0, th <= 0
        Wc = Wc * (1 - solto[..., None]) + A * solto[..., None]
        W = Wc * (1 - pende[..., None]) + E * pende[..., None]
        lg = gaussian_filter(W, (10., 4.0, 0), mode="nearest")
        kb = liso(.50, .82, np.abs(self.u))[None, :, None]   # junto da beira o pano vai direito do pescoço ao antebraço
        W = gaussian_filter(W, (*ALISA, 0), mode="nearest") * (1 - kb) + lg * kb
        k = liso(1.300, 1.425, z)                            # do ombro à cabeça, com o pescoço no meio
        hd, nk = k, 1.2 * k * (1 - k)
        hd = hd * (1 - .5 * nk)
        W = W * (1 - np.clip(hd + nk * .5, 0, 1))[..., None]
        W[..., i("Head")] += hd
        W[..., i("Neck")] += np.clip(hd + nk * .5, 0, 1) - hd
        W = gaussian_filter(W, (1.2, 1.2, 0), mode="nearest")
        W[: self.nh // 2] = 0
        W[: self.nh // 2, :, i("Head")] = 1
        self.W = quatro(W)
        self.s, self.pende = s, pende

    def esticou(self, ps):
        """Alongamento de cada aresta nesta pose: (pior, 99%, fração acima de 1,6)."""
        V0, n, m = self.V.reshape(-1, 3), self.n, self.m
        V = C.deformar(V0, self.W.reshape(n * m, -1), ps.deltas()).reshape(n, m, 3)
        r = []
        for ax in (0, 1):
            a = np.linalg.norm(np.diff(self.P, axis=ax), axis=-1)
            b = np.linalg.norm(np.diff(V, axis=ax), axis=-1)
            r.append((b / np.maximum(a, 1e-6)).ravel())
        r = np.concatenate(r)
        return dict(pior=round(float(r.max()), 2), p99=round(float(np.percentile(r, 99)), 2), acima=round(float((r > 1.6).mean()), 4), encolhe=round(float(r.min()), 2))

    # ----------------------------------------------------------------------
    def _campos(self):
        """Medidas do pano em cada nó da grade fina: distância à beira, à barra, ao meio das costas, à testa e altura da prega."""
        P = self.P
        dl = np.r_[np.zeros((1, self.m)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]
        dc = np.c_[np.zeros((self.n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)]
        meio = np.abs(self.u).argmin()
        lado = np.minimum(dc, dc[:, -1:] - dc)
        return np.stack([lado, dl[-1:] - dl, dc - dc[:, meio:meio + 1], dl, self.h], -1)

    @staticmethod
    def _campo(g, F_):
        """Leitor dos cinco campos sobre a folha `g` (F_: valor em cada vértice dela): acha o triângulo do ponto e interpola nele."""
        T, _, _ = g.tris()
        b = BVHTree.FromPolygons([tuple(v) for v in g.V], [tuple(int(i) for i in t) for t in T])

        def ler(Q):
            k = np.array([b.find_nearest(Vector(q))[2] for q in Q])
            A, B, C_ = (g.V[T[k, i]] for i in range(3))
            u, v, w = B - A, C_ - A, Q - A
            uu, uv, vv, wu, wv = (u * u).sum(1), (u * v).sum(1), (v * v).sum(1), (w * u).sum(1), (w * v).sum(1)
            d = np.maximum(uu * vv - uv * uv, 1e-18)
            s_, t_ = np.clip((vv * wu - uv * wv) / d, -.2, 1.2), np.clip((uu * wv - uv * wu) / d, -.2, 1.2)
            return F_[T[k, 0]] * (1 - s_ - t_)[:, None] + F_[T[k, 1]] * s_[:, None] + F_[T[k, 2]] * t_[:, None]
        return ler

    def malhas(self, co, li, po, leve):
        """(frente, beira, avesso) no descanso. co: cores do linho; li: da lista; po: pó."""
        c, nh = self.c, self.nh
        cj = np.arange(0, self.m, 4 if leve else 2)
        ca = [0, 3, 6, 10, 14, nh - 1] if leve else [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, nh - 1]
        cb = [3, 7, 12, 18, 26, 36, 47] if leve else [1, 3, 5, 8, 11, 14, 17, 20, 23, 26, 29, 33, 37, 41, 44, 47]
        li_ = np.array(ca + [nh + k for k in cb])
        P, W = self.P[np.ix_(li_, cj)], self.W[np.ix_(li_, cj)]
        n, m = P.shape[:2]
        k = liso(nh * .95, nh * .70, li_)[:, None, None]

        def fora(P):
            return unit(self._normal(P) * (1 - k) + unit(P - self.h0) * k)
        pts = [(a, b) for a in (0, .25, .5, .75) for b in (0, .25, .5, .75)]
        P, f = self._sair(P, self.tudo.bvh(), fora, .0030, 10, pts, (.35, .35))
        if leve:                                             # a grade larga corta por dentro do braço: ganha outra vez a sobra, medida nela
            P = self._sobra(P, W, fora(P), .004, .030, ((.7, .8), (.4, .4)), .7, pontos=((0, 0), (.5, .5), (.5, 0), (0, .5)), de=len(ca))
        print("véu", "leve" if leve else "cheia", "ainda dentro (mm)", round(f, 1), flush=True)
        N = fora(P)
        volta = lambda Q, w: despor(c, self.ps, Q.reshape(-1, 3), w)  # noqa: E731
        # UV em metros do pano: cada quarto é uma ilha, medida a partir da coluna do meio dela
        cortes = [0, m // 2, m - 1] if leve else [0, m // 4, m // 2, 3 * m // 4, m - 1]
        dl = np.r_[np.zeros((1, m)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]
        dc = np.c_[np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)]

        def folha(Q, linhas, sup, cor, vira):
            ms = []
            for q, (a, b) in enumerate(zip(cortes[:-1], cortes[1:])):
                j = np.arange(a, b + 1)
                jm = (a + b) // 2
                U = (dc[:, j] - dc[:, jm:jm + 1] + dc[-1, jm])[linhas] * (-1 if vira else 1)
                X = Q[np.ix_(linhas, j)]
                g = M.grade(X, sup, cor[np.ix_(linhas, j)], uv=(U, -dl[np.ix_(linhas, j)]), nome="veu", ilha=q)
                g.W = W[np.ix_(linhas, j)].reshape(-1, W.shape[-1])
                g.campo = Cp[np.ix_(linhas, j)].reshape(-1, 5)
                g.Nc = (N[np.ix_(linhas, j)] * (-1 if vira else 1)).reshape(-1, 3)
                nn = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
                if (nn * g.Nc[g.F[:, 0]]).sum() < 0:
                    Nc = g.Nc
                    g.inverter()
                    g.Nc = Nc
                ms.append(g)
            o = M.juntar(ms, "veu")
            o.angulo = 180.
            o.campo = np.vstack([g.campo for g in ms])
            return o
        h = self.h[np.ix_(li_, cj)]
        Cp = self._campos()[np.ix_(li_, cj)]
        fr = folha(P, np.arange(n), "linho", R._cor_prega(np.clip(h * 1.1, -1, 1), co), False)
        # avesso: a mesma grade da frente, para nunca passar por ela; começa por dentro da cabeça, onde deixa de se ver
        esp = .0045 if leve else ESP + .0015
        av = folha(P - N * esp, np.arange(1, n), "linho__avesso", np.tile(co["avesso"], (n, m, 1)) * (.92 + .16 * h[..., None]), True)
        # beira: aresta de 14 virada, com a parede do pano
        ct = [(i, 0) for i in range(n - 1, -1, -1)] + [(0, j) for j in range(1, m - 1)] + [(i, m - 1) for i in range(n)] + [(n - 1, j) for j in range(m - 2, 0, -1)]
        I = np.array(ct)
        dentro = np.array([(min(max(i, 1), n - 2), min(max(j, 1), m - 2)) for i, j in ct])
        A, Na, Wa = P[I[:, 0], I[:, 1]], N[I[:, 0], I[:, 1]], W[I[:, 0], I[:, 1]]
        f_ = A - P[dentro[:, 0], dentro[:, 1]]
        tg = unit(np.roll(A, -1, 0) - np.roll(A, 1, 0))
        g_ = unit(np.cross(tg, Na))                          # para fora do pano, em esquadro com a beira: nos cantos não dobra sobre si
        f_ = g_ * np.sign((g_ * f_).sum())
        fil = [A, A + f_ * .0016 + Na * .0010, A + f_ * .0010 - Na * esp * .8, A - Na * (esp + .0004) - f_ * .0040] if not leve else [A, A - Na * (esp + .0004)]
        cc = [1.05, 1.14, .95, .70] if not leve else [1.10, .80]
        be = M.grade(np.array(fil), "linho", np.clip(np.array(cc)[:, None, None] * np.ones((len(fil), len(A), 1)) * co["crista"], 0, 1), fechada=True, nome="veu_beira", ilha=0)
        nn = np.cross(be.V[be.F[:, 1]] - be.V[be.F[:, 0]], be.V[be.F[:, 2]] - be.V[be.F[:, 0]])
        q = np.arange(len(be.F)) // len(A) == (len(fil) - 2)
        if (nn[q] * f_[np.arange(len(be.F))[q] % len(A)]).sum() < 0:
            be.inverter()
        be.ilha = (np.arange(len(be.F)) % len(A)) // (7 if leve else 14)      # tira de 3,9 m: em pedaços, para não mandar na escala do atlas
        be.W = np.tile(Wa, (len(fil), 1))
        be.angulo = 60.
        A_ = np.einsum("nb,bij->nij", fr.W, self.ps.deltas())[:, :3, :3]
        for g in (fr, av):
            A_ = np.einsum("nb,bij->nij", g.W, self.ps.deltas())[:, :3, :3]
            g.Nc = unit(np.einsum("nji,nj->ni", A_, g.Nc))
        for g in (fr, av, be):
            g.parada = g.V.copy()
            g.V = volta(g.V, g.W)

        def tinta(Q, cor, avesso=False):
            """Beirada virada com pesponto, duas listas de tear, vinco do lençol dobrado em quatro, pó na barra."""
            x = ler[avesso](Q)
            la, ba, me, te, h_ = x.T
            d = np.minimum(np.minimum(la, ba), te)
            g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731
            t = lambda k_: np.tile(k_, (len(Q), 1))  # noqa: E731
            if not avesso:
                cor = R._cor_prega(np.clip(h_ * 1.15, -1, 1), co)
            serr = .0006 * np.sin(me * 2100) * np.sin(te * 1900)
            ls = sum(liso(LARG_LISTA / 2 + .0007, LARG_LISTA / 2 - .0007, abs(d - l_ + serr)) for l_ in LISTAS)
            lc = R._cor_prega(np.clip(h_, -1, 1), li)
            cor = M.mistura(cor, lc * (.75 if avesso else 1.), .94 * ls)
            meio = te - .50 * (te + ba)                      # o lençol guardado: uma dobra ao comprido e outra ao meio
            vi = np.maximum(g(me, 0, .0016), g(meio, 0, .0016)) * liso(.06, .09, d)
            cl = np.maximum(g(me, 0, .010), g(meio, 0, .010)) * liso(.06, .09, d)
            cor = M.mistura(cor, t(co["crista"]), .34 * cl)
            pes = g(d, .0145, .0011) * (.55 + .45 * np.sign(np.sin((la * (ba < la) * 0 + np.where(ba < la, me, te)) * 2 * np.pi / .011)))
            sulco = g(d, .0150, .0020)
            cor = cor * (1 - .30 * sulco - .18 * vi - .25 * pes)[:, None]
            su = np.clip(liso(.046, .006, ba + .008 * np.sin(me * 38) * np.sin(me * 91)) * .85, 0, 1)
            cor = M.mistura(cor, t(po) * (.7 if avesso else 1.), .75 * su)
            return cor, .0011 * liso(.0165, .0135, d) - .0012 * sulco + .0010 * vi - .0004 * ls
        ler = {False: self._campo(fr, fr.campo), True: self._campo(av, av.campo)}
        fr.tinta = be.tinta = tinta
        av.tinta = lambda Q, cor: tinta(Q, cor, True)
        return {"veu": fr, "veu_beira": be, "veu_avesso": av}


def afinar_vestido(p, poses, teto=.014, folga=.003):
    """O vestido por baixo do véu perde volume onde ainda o furava nalguma pose: mangas, ombro e espáduas. Debaixo dele não há pele: pode afinar."""
    ks = ("vestido_corpo", "manga_E", "manga_D")
    ini = np.cumsum([0] + [len(p[k].V) for k in ks])
    V0 = np.vstack([p[k].V for k in ks])
    d, j = cKDTree(V0).query(V0, 10)
    par = np.where(d < 2e-4, j, np.arange(len(V0))[:, None]).min(1)      # pontos da mesma costura andam juntos
    une = lambda x: (lambda t: t[par])(_soma(x, par))  # noqa: E731
    s = np.zeros(len(V0))
    for ps in poses:
        b = M.Malha(ps.malha(p["veu"]), p["veu"].F, sup="?").bvh()
        V = np.vstack([ps.malha(p[k]) for k in ks])
        N = unit(une(np.vstack([M.Malha(V[ini[i]:ini[i + 1]], p[k].F, sup="?").normais() for i, k in enumerate(ks)])))
        for i in range(len(V)):
            h = b.ray_cast(Vector(V[i] + N[i] * folga), Vector(-N[i]), .034 + folga)
            if h[0] is not None and h[1].dot(Vector(N[i])) > .3:
                s[i] = max(s[i], h[3])
    antes = s.max()
    g = np.exp(-(d / .030) ** 2)
    s = np.minimum(np.maximum((s[j] * g).sum(1) / g.sum(1), s), teto)
    s = np.maximum((s[j] * g).sum(1) / g.sum(1), s * .8)
    x, y, z = np.abs(V0[:, 0]), V0[:, 1], V0[:, 2]
    boca = x[ini[1]:].max()
    s = s * liso(boca - .005, boca - .04, x) * liso(PE.Z_EM + .004, PE.Z_EM + .05, z) * np.where(x < .2, liso(.105, .135, np.hypot(x, y)), 1)      # punho, cintura e gola não mexem
    m_ = np.zeros(len(V0))
    np.maximum.at(m_, par, s)
    s = m_[par]
    N = unit(une(np.vstack([p[k].normais(2) for k in ks])))
    V0 -= N * s[:, None]
    for i, k in enumerate(ks):
        p[k].V = V0[ini[i]:ini[i + 1]].copy()
    print(f"vestido: furava {antes * 1000:.0f} mm, afina até {s.max() * 1000:.0f} em {int((s > .002).sum())} pontos", flush=True)


def _soma(x, par):
    t = np.zeros_like(x)
    np.add.at(t, par, x)
    return t
