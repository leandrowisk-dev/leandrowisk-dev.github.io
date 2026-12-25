"""O lenço de ombros da Senhorinha: lã cor de palha, triângulo largo que entra no cinto à frente e cai em ponta nas costas.
Medidas em metros.

É cortado na POSE PARADA, por cima do vestido já posto: grade de colunas que nascem no pescoço, passam pelo ombro e descem, à frente
até o cinto, dos lados até meio do braço, atrás até a ponta solta. As dobras correm pelas colunas, em leque. Depois o pano pousa
(`_sair`), ganha sobra onde o braço a pede (`folgar`) e volta à T-pose pelo inverso da mistura dos ossos (`despor`).
Coluna u: +1 = beira esquerda do V, 0 = meio das costas, -1 = beira direita."""
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.spatial import ConvexHull, cKDTree

import pecas as PE
from comum import avental as AE, corpo as C, malha as M, roupa as R
from comum.malha import liso, unit

CY = PE.CY
ESP, FOLGA = .0040, .0110                    # a folha de fora fica a FOLGA do vestido: 4 de lã e 7 de ar
Z_FIM = PE.ZC - .009                         # as pontas da frente acabam atrás do cinto
A_CINTO = 60.                                # até que ângulo a frente entra no cinto
FUNDO = .024
FRENTE, TRAS = 5, 4                          # dobras de cada lado: no leque da frente; do braço ao meio das costas
FINO, NL = 8, 44
LISTA, LARG_LISTA = .030, .024               # centro da lista, a contar da beira; largura
BRACO = .96                                  # quanto a lã vai com o braço, no máximo


def despor(ps, V, W):
    A = np.einsum("nb,bij->nij", W, ps.deltas())
    return np.einsum("nij,nj->ni", np.linalg.inv(A[:, :3, :3]), V - A[:, :3, 3])


def quatro(W):
    """Quatro ossos por ponto, soma 1. Já aqui, para as duas folhas e a beira receberem o mesmo corte."""
    W = W.copy()
    np.put_along_axis(W, np.argsort(-W, -1)[..., 4:], 0, -1)
    return W / W.sum(-1, keepdims=True)


def abre_v(z, s):
    """Meia largura do V por altura, mais cheio à volta da bolsa, que fica 20 para a esquerda (s = +1)."""
    e = np.interp(z, [1.030, 1.075, 1.110, 1.150, 1.200, 1.260, 1.330, 1.415], [.002, .022, .058, .096, .103, .096, .080, .062])
    d = np.interp(z, [1.030, 1.075, 1.110, 1.150, 1.200, 1.260, 1.330, 1.415], [.002, .014, .036, .062, .074, .078, .072, .062])
    return np.where(s > 0, e, d)


def barra(g):
    """Altura da beira de baixo por ângulo (graus, 0 = frente): cinto, meio do braço, ponta das costas."""
    return np.interp(g, [0, A_CINTO, 68, 76, 84, 98, 110, 125, 140, 155, 168, 180], [Z_FIM, Z_FIM, 1.066, 1.128, 1.170, 1.176, 1.150, 1.075, .995, .915, .855, .818])


class Envoltoria:
    """Para cada ângulo, o fio esticado do pescoço à beira por cima do que houver embaixo (casco convexo no plano vertical)."""

    def __init__(self, b, chao, rcin, n=96):
        self.th = np.linspace(-np.pi, np.pi, n, endpoint=False)
        g = np.abs(np.degrees(self.th))
        rt = np.interp(g, [0, 40, 62, 90, 120, 150, 180], [.092, .092, .094, .094, .100, .110, .114])
        zr = np.interp(g, [0, 40, 62, 90, 130, 180], [1.385, 1.390, 1.400, 1.420, 1.425, 1.425])
        zt = []
        for a, r in zip(self.th, rt):
            h = chao.ray_cast(Vector((np.sin(a) * r, CY - np.cos(a) * r, 1.60)), Vector((0, 0, -1)), .5)[0]
            zt.append(h.z if h is not None else np.nan)
        zt = np.array(zt)
        zt = np.where(zt < zr - .020, zr - .006, zt)          # atrás do pescoço o fio já cai por fora das costas
        ok = np.isfinite(zt)
        zt = np.interp(self.th, self.th[ok], zt[ok], period=2 * np.pi)
        zt = gaussian_filter1d(zt, 2., mode="wrap") + .012 + .020 * liso(110, 160, g)       # a dobra da nuca fica de pé, com 35 de sobra
        self.topo = (rt, zt)
        self.fios = []
        for a, ga, r0, z0 in zip(self.th, g, rt, zt):
            d = np.array([np.sin(a), -np.cos(a)])
            zb = float(barra(ga)) + .004 * np.sin(3 * a + .7)
            P = []
            for z in np.linspace(zb, z0 - .010, 60):
                r = M.mais_longe(b, (0, CY, z), (*d, 0), .6)
                if np.isfinite(r):
                    P.append((r + FOLGA, z))
            for r in np.arange(r0 + .01, .40, .008):
                h = b.ray_cast(Vector((d[0] * r, CY + d[1] * r, 1.50)), Vector((0, 0, -1)), .50)
                if h[0] is not None:
                    P.append((r, h[0].z + FOLGA))
            fim = float(rcin(np.array([a]))[0]) + .0055 if ga < A_CINTO + 4 else max((q[0] for q in P if q[1] < zb + .02), default=.17)
            fim += .050 * float(liso(60, 80, ga) * liso(128, 104, ga))        # lã grossa: do ombro cai a direito, não volta para o braço
            kl = float(liso(66, 80, ga) * liso(116, 100, ga))
            P = np.array(P + [(r0, z0), (fim, zb)] + ([(.312 * kl + .20 * (1 - kl), 1.300)] if kl > .5 else []))      # a dobra grossa em cima do ombro
            P = P[(P[:, 1] >= zb - 1e-6) & (P[:, 1] <= z0 + 1e-6)]
            if ga < A_CINTO + 4:                             # atrás do cinto desce a prumo
                P = np.vstack([P, [[fim + .0015, PE.ZC + .022]]])
                P = P[(P[:, 1] > PE.ZC + .040) | (P[:, 0] <= fim + .0016)]
            H = np.vstack([P, [[0, z0], [0, zb]]])
            v = H[ConvexHull(H).vertices]
            v = v[v[:, 0] > 1e-6]
            v = v[np.argsort(-v[:, 1] + v[:, 0] * 1e-3)]
            self.fios.append((v, np.r_[0, np.cumsum(np.linalg.norm(np.diff(v, axis=0), axis=1))]))
        q = np.linspace(0, 1, 60)
        T = np.array([[np.interp(q * s[-1], s, v[:, k]) for k in (0, 1)] for v, s in self.fios])       # [ângulo, (r, z), q]
        self.T = gaussian_filter1d(T, 1.3, axis=0, mode="wrap")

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


class Lenco:
    def __init__(self, c, p, ps):
        self.c, self.ps = c, ps
        braco = lambda k: p[k].filtra((abs(p[k].V[:, 0]) < .385)[np.maximum(p[k].F, 0)].all(1))  # noqa: E731
        ci = p["_cinto"]
        ce = ci.centros()
        self.pecas = {"corpo": p["vestido_corpo"], "cintura": p["vestido_cintura"], "saia": p["vestido_saia"], "gola": p["gola"], "manga_E": braco("manga_E"), "manga_D": braco("manga_D"),
                      "cinto": ci.filtra(np.degrees(np.abs(np.arctan2(ce[:, 0], -(ce[:, 1] - CY)))) > 90)}
        posta = lambda *ks: M.juntar([M.Malha(ps.malha(self.pecas[k]), self.pecas[k].F, sup="?") for k in ks])  # noqa: E731
        self.solidos = posta("corpo", "cintura", "saia", "manga_E", "manga_D", "cinto")
        self.tudo = posta("corpo", "cintura", "saia", "gola", "manga_E", "manga_D", "cinto")
        ks = ("corpo", "cintura", "manga_E", "manga_D")
        self.roupa = posta(*ks)
        self.roupa.W = np.vstack([self.pecas[k].W for k in ks])
        self._desenho(ps, posta("corpo", "gola").bvh())

    def _desenho(self, ps, chao):
        r = np.random.default_rng(3)
        N = 2 * (FRENTE + TRAS)
        larg = np.r_[np.full(FRENTE, .340 / FRENTE), np.full(TRAS, .660 / TRAS)]
        w = np.r_[larg, larg[::-1]] * (1 + .24 * r.uniform(-1, 1, N))
        w[[FRENTE + TRAS - 1, FRENTE + TRAS]] *= 1.1
        v = np.r_[0, np.cumsum(w)]
        v[:N // 2 + 1] /= v[N // 2]                          # o meio das costas fica no meio
        v[N // 2 + 1:] = 1 + (v[N // 2 + 1:] - np.cumsum(w)[N // 2 - 1]) / w[N // 2:].sum()
        self.m = m = N * FINO + 1
        x = np.linspace(0, N, m)
        u = 1 - np.interp(x, np.arange(N + 1), v)
        self.u = u
        forca = 1 + .28 * r.uniform(-1, 1, N + 1)
        env = self.env = Envoltoria(self.solidos.bvh(), chao, self.c.rcin)
        au, sg = np.abs(u), np.where(u >= 0, 1, -1)
        n = NL + 1
        P = np.zeros((n, m, 3))
        self.TH = np.zeros((n, m))
        leque = np.interp(au, [0, .36, .62, 1], [0, .478, .674, 1])      # em baixo, mais colunas na beira que sobe do cinto ao braço
        for i, q in enumerate(np.linspace(0, 1, n) ** .96):
            k = float(liso(.05, .75, q))
            ab = au * (1 - k) + leque * k
            z, rr = np.full(m, 1.40 - .35 * q), np.full(m, .13)
            for _ in range(14):
                be = np.arcsin(np.clip(abre_v(z, sg) / np.maximum(rr, .06), 0, .96))
                tt = sg * (np.pi - ab * (np.pi - be))
                r2, z2 = env(tt, np.full(m, q))
                rr, z = .5 * rr + .5 * r2, .5 * z + .5 * z2
            self.TH[i] = tt
            P[i] = np.c_[np.sin(tt) * r2, CY - np.cos(tt) * r2, z2]
        Q = gaussian_filter(P, (1.2, 1.6, 0), mode="nearest")
        Q[-1], Q[0] = P[-1], .5 * (P[0] + Q[0])
        P = Q
        # o canto de cima do V é redondo, não uma ponta de lapela
        a = np.minimum(np.cumsum(np.r_[np.zeros((1, n)), np.linalg.norm(np.diff(P, axis=1), axis=2).T], 0).T, np.cumsum(np.r_[np.zeros((1, n)), np.linalg.norm(np.diff(P, axis=1), axis=2)[:, ::-1].T], 0).T[:, ::-1])
        b = np.cumsum(np.r_[np.zeros((1, m)), np.linalg.norm(np.diff(P, axis=0), axis=2)], 0)
        k = np.clip(1 - a / .060, 0, 1) * np.clip(1 - b / .060, 0, 1)
        P = P + (unit(np.gradient(P, axis=1)) * sg[None, :, None] + unit(np.gradient(P, axis=0))) * (k * .022)[..., None]
        # a beira do V desce numa linha só, sem bico
        k = (liso(.80, .97, au)[None] * liso(1.0, .90, np.linspace(0, 1, n))[:, None])[..., None]
        P = P * (1 - k) + gaussian_filter1d(P, 5., axis=0, mode="nearest") * k
        self.n = n
        N_ = self._normal(P)
        z = P[..., 2]
        g = np.degrees(np.abs(self.TH))
        fr = liso(A_CINTO + 22, A_CINTO, g)                  # 1 no pano que entra no cinto
        o = R.onda(x)[None] * np.ones((n, 1))
        f = np.interp(x, np.arange(N + 1), forca)[None]
        desce = np.linspace(0, 1, n)[:, None]
        amp = FUNDO * f * (.04 + .96 * liso(.06, .55, desce)) * (1 - fr * .86 * liso(1.150, 1.035, z)) * (1 - .30 * fr)
        amp = amp * (1 - .60 * liso(.90, 1.0, au))           # a beira do V cai lisa
        amp = amp * (1 - .60 * liso(A_CINTO - 4, A_CINTO + 10, g) * liso(100, 84, g) * liso(1.27, 1.17, z))      # do cinto ao braço corre esticado
        self.h = (o * 2 - 1) * np.clip(amp / FUNDO * 1.15, 0, 1.1)
        P = P + N_ * (amp * (o - .25))[..., None]
        P[-1][g[-1] < A_CINTO] = Q[-1][g[-1] < A_CINTO]
        self.P, f = self._sair(P, self.tudo.bvh(), self._normal, FOLGA * .75)
        print("lenço: ainda dentro (mm)", round(f, 1), flush=True)
        self._pesos()
        self._repor()

    def _normal(self, P):
        di, dj = np.gradient(P, axis=0), np.gradient(P, axis=1)
        N = unit(np.cross(dj, di))
        r = (P - np.array([0, CY, 0])) * [1, 1, 0]
        return N * np.sign((N * r).sum())

    # ----------------------------------------------------------------------
    def _sair(self, P, b, fora, folga, voltas=8, pontos=((0, 0), (.5, 0), (0, .5), (.5, .5)), junta=(1.2, 1.6), alcance=.034, teto=.030):
        """O pano só pousa: onde o que está embaixo passa por ele entre dois fios, ele sai, e a vizinhança acompanha. Devolve (P, quanto faltou em mm).
        O que entra no cinto não mexe."""
        n, m = P.shape[:2]
        livre = liso(PE.ZC + .012, PE.ZC + .045, P[..., 2]) + (np.abs(np.arctan2(P[..., 0], -(P[..., 1] - CY))) > np.radians(A_CINTO + 8))
        livre = np.clip(livre, 0, 1)
        N, dado = unit(gaussian_filter(fora(P), (1., 1., 0), mode="nearest")), np.zeros((n, m))
        for v in range(voltas):
            quer = np.zeros((n, m))
            for a, e in pontos:
                Q = P[:-1, :-1] * (1 - a) * (1 - e) + P[:-1, 1:] * (1 - a) * e + P[1:, :-1] * a * (1 - e) + P[1:, 1:] * a * e
                Nq = unit(N[:-1, :-1] + N[1:, 1:])
                for i in range(n - 1):
                    for j in range(m - 1):
                        if livre[i, j] < .1:
                            continue
                        h = b.ray_cast(Vector(Q[i, j] + Nq[i, j] * alcance), Vector(-Nq[i, j]), alcance + folga)
                        if h[0] is not None and h[1].dot(Vector(Nq[i, j])) > .1:      # o braço que está à frente do pano não conta
                            f = alcance + folga - h[3]
                            if 2e-4 < f < alcance * .8:
                                x = quer[i:i + 2, j:j + 2]
                                np.maximum(x, f, out=x)
            quer = quer * livre
            if quer.max() < 8e-4:
                break
            k = np.minimum(np.maximum(gaussian_filter(quer, junta, mode="nearest") * livre, quer * .9), teto - dado)
            P, dado = P + N * k[..., None], dado + k
        return P, float(quer.max()) * 1000

    def folgar(self, poses, folga=.0050, teto=.012):
        """A sobra no ombro e na axila: onde a manga fura o pano noutra pose, ele ganha ali, já na parada, o que lhe falta."""
        self.poses = poses
        self.obst = [M.juntar([M.Malha(ps.malha(self.pecas[k]), self.pecas[k].F, sup="?") for k in ("manga_E", "manga_D", "corpo")]).bvh() for ps in poses]
        self.P = self._sobra(self.P, self.W, self._normal(self.P), folga, teto, ((3.0, 4.0), (2.0, 2.2)), .40)
        self.P, _ = self._sair(self.P, self.tudo.bvh(), self._normal, FOLGA * .70, junta=(2.0, 2.4))
        self._repor()

    def _passa(self, P, W3, N0, folga, pontos=((0, 0),)):
        """Quanto (m) a manga passa por cada nó em alguma das `self.poses`. Devolve (n, m) e o resumo por pose."""
        n, m = P.shape[:2]
        W = W3.reshape(n * m, -1)
        A0 = np.linalg.inv(np.einsum("nb,bij->nij", W, self.ps.deltas())[:, :3, :3])
        V0 = despor(self.ps, P.reshape(-1, 3), W)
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
                for i in range(1, n - (a > 0)):
                    for j in range(m - (e > 0)):
                        ij = [((i, j), (1 - a) * (1 - e))] + [((i, j + 1), (1 - a) * e)] * (e > 0) + [((i + 1, j), a * (1 - e))] * (a > 0) + [((i + 1, j + 1), a * e)] * (a > 0 and e > 0)
                        d = unit(sum(alvo[k] * x for k, x in ij)[None])[0]
                        h = b.ray_cast(Vector(sum(V[k] * x for k, x in ij) + d * .085), Vector(-d), .085 + folga)
                        if h[0] is not None and h[1].dot(Vector(d)) > 0:
                            f = .085 + folga - h[3]
                            if f < .080:
                                x = quer[i:i + 1 + (a > 0), j:j + 1 + (e > 0)]
                                np.maximum(x, f, out=x)
            rel.append((round(float(quer.max()) * 1000), int((quer > folga).sum())))
            soma = np.maximum(soma, quer)
        return soma * self._pode(P), rel

    def _desenrolar(self, P, voltas=80):
        """Quadrados que ficaram virados sobre si mesmos (cotovelo, à frente do braço): os seus cantos vão para o meio dos vizinhos."""
        P = P.copy()
        n, m = P.shape[:2]
        for v in range(voltas):
            S = gaussian_filter(P, (1.6, 1.6, 0), mode="nearest")
            R_ = self._normal(S)
            A, B, C_, D = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]
            sg = np.sign((np.cross(S[:-1, 1:] - S[:-1, :-1], S[1:, :-1] - S[:-1, :-1]) * R_[:-1, :-1]).sum())
            mau = np.zeros((n, m), bool)
            for (p, q, r), ks in (((A, B, D), ((0, 0), (0, 1), (1, 0))), ((B, C_, A), ((0, 1), (1, 1), (0, 0))), ((C_, D, B), ((1, 1), (1, 0), (0, 1))), ((D, A, C_), ((1, 0), (0, 0), (1, 1)))):
                b = (unit(np.cross(q - p, r - p) * sg) * unit(R_[:-1, :-1] + R_[1:, 1:])).sum(-1) < .20
                for i, j in ks:
                    mau[i:n - 1 + i, j:m - 1 + j] |= b
            mau[0] = False
            mau[-1] &= P[-1, :, 2] > PE.ZC + .015            # o que está no cinto não mexe
            if v == 0:
                n0 = int(mau.sum())
            if not mau.any():
                break
            Q = np.pad(P, ((1, 1), (1, 1), (0, 0)), mode="edge")
            viz = .25 * (Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:])
            viz[-1, 1:-1] = .5 * (P[-1, :-2] + P[-1, 2:])
            viz[1:-1, 0], viz[1:-1, -1] = .5 * (P[:-2, 0] + P[2:, 0]), .5 * (P[:-2, -1] + P[2:, -1])
            P = np.where(mau[..., None], .4 * P + .6 * viz, P)
        print("lenço: cantos virados", n0, "->", int(mau.sum()), "em", v, "voltas", flush=True)
        return P

    def _pode(self, P):
        """Nem o cinto nem a gola dão sobra."""
        return liso(PE.ZC + .02, PE.ZC + .07, P[..., 2]) * liso(0, .10, np.linspace(0, 1, len(P)))[:, None]

    def _sobra(self, P0, W3, N0, folga, teto, sg, crua, voltas=3, **kw):
        """P0 com a sobra pedida pelas poses. `sg`: quanto se espalha; `crua`: fração que fica no próprio ponto."""
        P, dado = P0, 0.
        for volta in range(voltas):
            soma, rel = self._passa(P, W3, N0, folga, **kw)
            print("lenço: a manga passa (mm, pontos) por pose", rel, "sobra", round(float(np.max(dado)) * 1000, 1), flush=True)
            if volta == voltas - 1:
                break
            soma = np.maximum(gaussian_filter(soma, sg[0], mode="nearest") * 1.8, soma * crua)
            dado = np.minimum(dado + gaussian_filter(soma, sg[1], mode="nearest"), teto)
            P = P0 + N0 * dado[..., None]
        return P

    def _repor(self):
        self.V = despor(self.ps, self.P.reshape(-1, 3), self.W.reshape(self.n * self.m, -1)).reshape(self.n, self.m, 3)

    def _pesos(self):
        """Onde pousa, os pesos do que está embaixo, com o braço até `BRACO`; no cinto, os da cintura; a ponta das costas é de `sec_lenco_T`."""
        c, P, n, m = self.c, self.P, self.n, self.m
        i = c.i
        V, z = P.reshape(-1, 3), P[..., 2]
        g = np.degrees(np.abs(self.TH))
        W = AE.pesos_de(self.roupa, V, 14).reshape(n, m, -1)
        for s in ("Left", "Right"):
            W[..., i(s + "Arm")] += W[..., i(s + "ForeArm")] + W[..., i(s + "Hand")]
            W[..., i(s + "ForeArm")] = W[..., i(s + "Hand")] = 0
        W = gaussian_filter(W, (2.6, 3.4, 0), mode="nearest")
        for s in ("Left", "Right"):
            a = W[..., i(s + "Arm")]
            k = np.minimum(a, BRACO)
            W[..., i("Spine2")] += (a - k) * .55
            W[..., i(s + "Shoulder")] += (a - k) * .45
            W[..., i(s + "Arm")] = k
        peito = liso(.80, .95, np.abs(self.u))[None] * liso(0, .12, np.linspace(0, 1, n))[:, None]      # a beira do V assenta no peito: não vai atrás do braço
        for s in ("Left", "Right"):
            x = W[..., i(s + "Arm")] * peito * .92
            W[..., i(s + "Arm")] -= x
            W[..., i("Spine2")] += x * .75
            W[..., i(s + "Shoulder")] += x * .25
        ci = np.zeros(len(c.ossos))
        cin = PE.pesos_tronco(c, np.array([[0, -.16, PE.ZC]]))[0]
        ci[:] = cin
        k = (liso(1.150, 1.045, z) * liso(A_CINTO + 26, A_CINTO + 2, g))[..., None]
        W = W * (1 - k) + ci * k
        k = (liso(1.110, .985, z) * liso(92, 118, g))[..., None]
        T = np.zeros(len(c.ossos))
        T[i("sec_lenco_T")] = 1
        W = W * (1 - k) + T * k
        # entre o cinto e o braço o mais perto ora é a manga ora é o peito: aí o peso corre a direito de um ao outro
        livre = ((g > 34) & (g < 84) & (z < 1.365) & (np.abs(self.u) < .86) & ~((g < A_CINTO + 3) & (z < 1.060)))[..., None]
        for _ in range(900):
            V_ = np.pad(W, ((1, 1), (1, 1), (0, 0)), mode="edge")
            W = np.where(livre, .25 * (V_[:-2, 1:-1] + V_[2:, 1:-1] + V_[1:-1, :-2] + V_[1:-1, 2:]), W)
        W = gaussian_filter(W, (1.6, 1.8, 0), mode="nearest")
        W[-1][g[-1] < A_CINTO] = ci
        self.W = quatro(W)

    def esticou(self, ps):
        """Alongamento de cada aresta nesta pose: (pior, 99%, fração acima de 1,6)."""
        n, m = self.n, self.m
        V = C.deformar(self.V.reshape(-1, 3), self.W.reshape(n * m, -1), ps.deltas()).reshape(n, m, 3)
        r = np.concatenate([(np.linalg.norm(np.diff(V, axis=a), axis=-1) / np.maximum(np.linalg.norm(np.diff(self.P, axis=a), axis=-1), 1e-6)).ravel() for a in (0, 1)])
        return dict(pior=round(float(r.max()), 2), p99=round(float(np.percentile(r, 99)), 2), encolhe=round(float(np.percentile(r, 1)), 2))

    # ----------------------------------------------------------------------
    def _campos(self):
        """Medidas do pano em cada nó da grade fina: distância à beira do V, à beira de baixo, ao meio das costas, ao pescoço e altura da dobra."""
        P = self.P
        dl = np.r_[np.zeros((1, self.m)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]
        dc = np.c_[np.zeros((self.n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)]
        # à beira conta-se em esquadro, não pela fileira: perto do cinto as colunas descem quase paralelas a ela
        D = []
        for L in (P[:, 0], P[:, -1], P[-1]):
            Q = M.reamostrar(L, n=400, fechada=False)
            D.append(cKDTree(Q).query(P.reshape(-1, 3))[0].reshape(self.n, self.m))
        meio = np.abs(self.u).argmin()
        lado = np.minimum(np.where(self.u >= 0, D[0], 9.), np.where(self.u <= 0, D[1], 9.))
        return np.stack([lado, D[2], dc - dc[:, meio:meio + 1], dl, self.h], -1)

    @staticmethod
    def _campo(g, F_):
        """Leitor dos campos sobre a folha `g` (F_: valor em cada vértice dela): acha o triângulo do ponto e interpola nele."""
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

    def malhas(self, co, li, leve):
        """Peças `lenco`, `lenco_beira`, `lenco_avesso` no descanso. co: cores da palha; li: da lista."""
        N_ = 2 * (FRENTE + TRAS)
        por = [(0, 2, 5) if k < FRENTE or k >= N_ - FRENTE else (0, 2, 4, 6) for k in range(N_)] if not leve else [(0, 4) for _ in range(N_)]
        cj = np.array([k * FINO + q for k in range(N_) for q in por[k]] + [self.m - 1])
        li_ = np.array([0, 3, 7, 11, 15, 19, 23, 27, 31, 35, 39, 42, NL] if not leve else [0, 6, 13, 21, 29, 37, NL])
        P, W = self.P[np.ix_(li_, cj)], self.W[np.ix_(li_, cj)]
        n, m = P.shape[:2]
        pts = [(a, b) for a in (0, .25, .5, .75) for b in (0, .25, .5, .75)]
        P, f = self._sair(P, self.tudo.bvh(), self._normal, .0070, 10, pts, (.35, .35))
        if hasattr(self, "poses"):                           # a grade larga corta por dentro do ombro: ganha outra vez a sobra, medida nela
            P = self._sobra(P, W, self._normal(P), .0060, .014 if leve else .008, ((.7, .8), (.4, .4)), .7, pontos=((0, 0), (.5, .5), (.5, 0), (0, .5)))
        P = self._desenrolar(P)
        print("lenço", "leve" if leve else "cheia", "ainda dentro (mm)", round(f, 1), flush=True)
        N = self._normal(P)
        volta = lambda Q, w: despor(self.ps, Q.reshape(-1, 3), w)  # noqa: E731
        q4 = [0, m // 4, m // 2, 3 * m // 4, m - 1] if not leve else [0, m // 2, m - 1]
        dl = np.r_[np.zeros((1, m)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]
        dc = np.c_[np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)]

        def folha(Q, linhas, sup, cor, vira):
            ms = []
            for q, (a, b) in enumerate(zip(q4[:-1], q4[1:])):
                j = np.arange(a, b + 1)
                jm = (a + b) // 2
                U = (dc[:, j] - dc[:, jm:jm + 1] + dc[-1, jm])[linhas] * (-1 if vira else 1)
                g = M.grade(Q[np.ix_(linhas, j)], sup, cor[np.ix_(linhas, j)], uv=(U, -dl[np.ix_(linhas, j)]), nome="lenco", ilha=q)
                g.W = W[np.ix_(linhas, j)].reshape(-1, W.shape[-1])
                g.campo = Cp[np.ix_(linhas, j)].reshape(-1, 5)
                g.Nc = (N[np.ix_(linhas, j)] * (-1 if vira else 1)).reshape(-1, 3)
                nn = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
                if (nn * g.Nc[g.F[:, 0]]).sum() < 0:
                    Nc = g.Nc
                    g.inverter()
                    g.Nc = Nc
                ms.append(g)
            o = M.juntar(ms, "lenco")
            o.angulo = 180.
            o.campo = np.vstack([g.campo for g in ms])
            return o
        h = self.h[np.ix_(li_, cj)]
        Cp = self._campos()[np.ix_(li_, cj)]
        fr = folha(P, np.arange(n), "palha", R._cor_prega(np.clip(h * 1.1, -1, 1), co), False)
        esp = ESP + .001
        av = folha(P - N * esp, np.arange(n), "palha__avesso", np.tile(co["avesso"], (n, m, 1)) * (.90 + .16 * h[..., None]), True)
        # beira: toda a volta, com a parede do pano; na nuca o rolo da dobra é mais gordo
        ct = [(i, 0) for i in range(n - 1, 0, -1)] + [(0, j) for j in range(m)] + [(i, m - 1) for i in range(1, n)] + [(n - 1, j) for j in range(m - 2, 0, -1)]
        I = np.array(ct)
        dentro = np.array([(min(max(i, 1), n - 2), min(max(j, 1), m - 2)) for i, j in ct])
        A, Na, Wa = P[I[:, 0], I[:, 1]], N[I[:, 0], I[:, 1]], W[I[:, 0], I[:, 1]]
        f_ = A - P[dentro[:, 0], dentro[:, 1]]
        tg = unit(np.roll(A, -1, 0) - np.roll(A, 1, 0))
        g_ = unit(np.cross(tg, Na))                          # para fora do pano, em esquadro com a beira
        f_ = g_ * np.sign((g_ * f_).sum())
        go = 1 + 1.2 * ((I[:, 0] == 0) * liso(.95, .55, np.abs(self.u[cj][I[:, 1]])))[:, None]
        fil = [A, A + f_ * .0024 * go + Na * .0004, A + f_ * .0014 * go - Na * esp * .9, A - Na * (esp + .0004) - f_ * .0040] if not leve else [A, A + f_ * .0018 - Na * esp * .5, A - Na * (esp + .0004) - f_ * .003]
        cc = [1., 1.03, .84, .62] if not leve else [1., .95, .66]
        be = M.grade(np.array(fil), "palha", np.clip(np.array(cc)[:, None, None] * np.ones((len(fil), len(A), 1)) * co["base"], 0, 1), fechada=True, nome="lenco_beira", ilha=0)
        nn = np.cross(be.V[be.F[:, 1]] - be.V[be.F[:, 0]], be.V[be.F[:, 2]] - be.V[be.F[:, 0]])
        q = np.arange(len(be.F)) // len(A) == 1
        if (nn[q] * (f_ - Na * .4)[np.arange(len(be.F))[q] % len(A)]).sum() < 0:
            be.inverter()
        be.ilha = (np.arange(len(be.F)) % len(A)) // (8 if leve else 12)      # tira de 3 m: em pedaços, para não mandar na escala do atlas
        be.W = np.tile(Wa, (len(fil), 1))
        be.Nc = np.zeros_like(be.V)
        be.Nc[:len(A)] = Na                                  # a primeira fila continua o pano: nem risco nem quina
        be.angulo = 75.
        be.tom = np.repeat(np.array(cc), len(A))
        for g in (fr, av, be):
            A_ = np.linalg.inv(np.einsum("nb,bij->nij", g.W, self.ps.deltas())[:, :3, :3])
            g.Nc = np.where(np.abs(g.Nc).sum(1, keepdims=True) > 0, unit(np.einsum("nij,nj->ni", A_, g.Nc) + 1e-12), 0)
            g.parada = g.V.copy()
            g.V = volta(g.V, g.W)

        def tinta(Q, cor, avesso=False):
            """Dobra pela altura, lista de tear a 18 da beira em toda a volta, beirada de 12 virada, vinco do lenço guardado, pelo gasto."""
            la, ba, me, te, h_ = ler[avesso](Q).T
            d = np.minimum(np.minimum(la, ba), te)
            g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731
            t = lambda k_: np.tile(k_, (len(Q), 1))  # noqa: E731
            if not avesso:
                cor = R._cor_prega(np.clip(h_ * 1.25, -1, 1), co)
                ombro = liso(.05, .11, te) * liso(.30, .20, te) * liso(.10, .17, abs(me)) * (me < 0)      # o ombro da vara: mais ralo
                cor = M.mistura(cor, t(co["crista"]), .30 * ombro * (.6 + .4 * np.sin(me * 400) * np.sin(te * 330)))
            serr = .0007 * np.sin(me * 1500) * np.sin(te * 1300)
            ls = liso(LARG_LISTA / 2 + .0008, LARG_LISTA / 2 - .0008, abs(d - LISTA + serr))
            cor = M.mistura(cor, R._cor_prega(np.clip(h_, -1, 1), li) * (.70 if avesso else 1.), .96 * ls)
            sulco = g(d, .0125, .0016) + .8 * g(la, .0010, .0012) * 0
            vi = g(me, 0, .0020) * liso(.07, .10, d)
            return cor * (1 - .30 * sulco - .12 * vi)[:, None], .0009 * liso(.0140, .0115, d) - .0010 * sulco + .0008 * vi - .0003 * ls
        ler = {False: self._campo(fr, fr.campo), True: self._campo(av, av.campo)}
        fr.tinta = tinta
        tb = self._campo(be, be.tom[:, None])
        be.tinta = lambda Q, cor: tinta(Q, cor)[0] * tb(Q)
        av.tinta = lambda Q, cor: tinta(Q, cor, True)
        self.folhas = (P, W, N)
        return {"lenco": fr, "lenco_beira": be, "lenco_avesso": av}


def vestir(c, p, ps, leve, poses=None):
    co, li = PE.cores(c, "palha"), PE.cores(c, "azul", "lista")
    le = Lenco(c, p, ps)
    if poses:
        le.folgar(poses)
    c.lenco = le
    r = le.malhas(co, li, leve)
    if poses:
        afinar_vestido({**p, **r}, poses)
    recolher(p["vestido_corpo"], [r[k] for k in ("lenco", "lenco_beira", "lenco_avesso")], [ps, *(poses or [])])
    tirar_debaixo(p, le, ps)
    return r


def recolher(t, tampas, poses, folga=.0030, teto=.030):
    """Os triângulos largos do peito podem passar a direito por cima do que lhes assenta (beira do lenço, bolsa): recolhem-se até ficarem
    por baixo. A costura com o franzido e a gola não mexem."""
    F = t.tris()[0]
    B = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)]) / 6
    tot = np.zeros(len(t.V))
    pode = liso(PE.Z_EM + .002, PE.Z_EM + .020, t.V[:, 2]) * liso(1.38, 1.35, t.V[:, 2])
    N0 = t.normais(2)
    V0 = t.V.copy()
    for ps in poses:
        b = M.juntar([M.Malha(ps.malha(m), m.F, sup="?") for m in tampas]).bvh()
        for _ in range(5):
            V = ps.malha(t)
            N = M.Malha(V, t.F, sup="?").normais(2)
            quer = np.zeros(len(V))
            for f in F:
                for w in B:
                    q, n = w @ V[f], unit((w @ N[f])[None])[0]
                    h = b.ray_cast(Vector(q + n * folga), Vector(-n), teto + folga)
                    if h[0] is not None and h[1].dot(Vector(n)) > .2:
                        quer[f] = np.maximum(quer[f], np.minimum(h[3], .010) * (w > .15))
            quer = np.minimum(quer * pode, teto - tot)
            if quer.max() < 5e-4:
                break
            tot += quer
            t.V = V0 - N0 * tot[:, None]
    print(f"peito recolhido: até {tot.max() * 1000:.0f} mm em {int((tot > 0).sum())} pontos", flush=True)


def tirar_debaixo(p, le, ps, margem=.055, alcance=.10):
    """O vestido que o lenço tapa sai, menos uma orla de `margem` a contar de cada beira: o que não existe não fura o pano."""
    P = le.P
    b = M.grade(P, "?", np.ones(3)).bvh()
    beira = cKDTree(np.vstack([M.reamostrar(L, n=500, fechada=False) for L in (P[0], P[-1], P[:, 0], P[:, -1])]))
    for k in ("vestido_corpo", "manga_E", "manga_D"):
        q = M.Malha(ps.malha(p[k]), p[k].F, sup="?")
        N = q.normais()
        tapa = np.zeros(len(q.V) + 1, bool)
        for i, (v, n) in enumerate(zip(q.V, N)):
            for d in (n, unit((n + [0, 0, .7])[None])[0]):
                h = b.ray_cast(Vector(v - d * .012), Vector(d), alcance if v[1] < CY else .18)
                if h[0] is not None and beira.query(h[0])[0] > margem:
                    tapa[i] = True
        if k != "vestido_corpo":
            tapa[:-1] &= np.abs(p[k].V[:, 0]) < .400         # só a manga de cima; o antebraço também passa por trás do pano, mas vê-se
        tapa[-1] = True
        n0 = p[k].n_tris()
        vis = getattr(p[k], "vistas", None)
        p[k] = p[k].filtra(~tapa[p[k].F].all(1))
        if vis is not None:
            p[k].vistas = vis
        print(f"debaixo do lenço: {k} perde {n0 - p[k].n_tris()} de {n0}", flush=True)


def afinar_vestido(p, poses, teto=.036, folga=.004):
    """O vestido por baixo do lenço perde volume onde ainda o furava nalguma pose: cabeça da manga, ombro e espáduas. Debaixo dele não há
    pele: pode afinar. O que se vê no V, na cintura e abaixo do cotovelo não mexe."""
    ks = ("vestido_corpo", "manga_E", "manga_D")
    ini = np.cumsum([0] + [len(p[k].V) for k in ks])
    V0 = np.vstack([p[k].V for k in ks])
    d, j = cKDTree(V0).query(V0, 10)
    par = np.where(d < 2e-4, j, np.arange(len(V0))[:, None]).min(1)      # pontos da mesma costura andam juntos
    une = lambda x: (lambda t: t[par])(_soma(x, par))  # noqa: E731
    s = np.zeros(len(V0))
    for ps in poses:
        b = M.Malha(ps.malha(p["lenco"]), p["lenco"].F, sup="?").bvh()
        V = np.vstack([ps.malha(p[k]) for k in ks])
        N = unit(une(np.vstack([M.Malha(V[ini[i]:ini[i + 1]], p[k].F, sup="?").normais() for i, k in enumerate(ks)])))
        for i in range(len(V)):
            h = b.ray_cast(Vector(V[i] + N[i] * folga), Vector(-N[i]), .055 + folga)
            if h[0] is not None and h[1].dot(Vector(N[i])) > .3:
                s[i] = max(s[i], h[3])
    antes = s.max()
    g = np.exp(-(d / .030) ** 2)
    s = np.minimum(np.maximum((s[j] * g).sum(1) / g.sum(1), s), teto)
    s = np.maximum((s[j] * g).sum(1) / g.sum(1), s * .8)
    x, y, z = np.abs(V0[:, 0]), V0[:, 1], V0[:, 2]
    s = s * liso(.430, .385, x) * liso(PE.Z_EM + .02, PE.Z_EM + .08, z) * np.where(x < .2, liso(.110, .140, np.hypot(x, y + .036)), 1)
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
