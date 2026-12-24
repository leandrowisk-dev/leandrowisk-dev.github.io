"""O ombro direito do Soeiro: capa de couro cru de um lado só, almofada cosida e as duas voltas de corda. Medidas em metros.

Tudo aqui é desenhado na POSE PARADA, por cima da túnica já posta (é assim que o couro foi cortado e é assim que o jogo o mostra quase
sempre), e depois levado à T-pose pelo inverso da mistura dos ossos (`despor`): na parada a corda assenta na capa, a capa na túnica e a
vara na almofada ao milímetro. Ângulos em graus em volta do eixo do pescoço: 0 = frente, + = esquerda dele, -90 = direita."""
import numpy as np
from mathutils import Vector
from scipy.ndimage import gaussian_filter
from scipy.spatial import ConvexHull

import props as PR
from comum import avental as AE, corpo as C, malha as M, montar as MO, roupa as R
from comum.malha import liso, unit

CY = -.026                                   # eixo da capa
ESP, FOLGA = .004, .0085
G_F, G_T = -36., -68.                        # lábios do corte na barra (a manga sai entre os dois)
G_C, Z_CORTE = -54., 1.372                   # onde o corte acaba, por cima
DOBRAS = ((-14., 8., .75), (-92., 11., 1.), (-128., 10., 1.1))      # ângulo, largura, força das três dobras
TETO_BRACO = .55                             # quanto o couro solto segue o braço, por fora dele
CORDA_X, R_CORDA, AFUNDA = -.140, .017, .008


def despor(c, ps, V, W, N=None):
    """Da pose ao descanso: inverso da mistura de matrizes de cada ponto. `N`: normais a virar junto."""
    A = np.einsum("nb,bij->nij", W, ps.deltas())
    I = np.linalg.inv(A[:, :3, :3])
    X = np.einsum("nij,nj->ni", I, V - A[:, :3, 3])
    return X if N is None else (X, unit(np.einsum("nji,nj->ni", A[:, :3, :3], N)))


def _dir(g):
    a = np.radians(g)
    return np.array([np.sin(a), -np.cos(a)])


def barra(g):
    """Altura da barra: 1180 na frente, 1220 do lado, 1120 atrás; recorte irregular de couro cru."""
    a = np.abs(g)
    r = np.radians(np.asarray(g, float))
    return np.interp(a, [0, 40, 75, 100, 140, 180], [1.180, 1.196, 1.220, 1.212, 1.156, 1.120]) + .0045 * np.sin(5.3 * r + .6) + .0030 * np.sin(12.7 * r + 2) + .0016 * np.sin(29 * r)


def _fim(g):
    """Raio que a barra procura quando nada a segura: 400 do lado."""
    s, k = np.sin(np.radians(g)), np.cos(np.radians(g))
    b = .215 if k > 0 else .210
    return 1 / np.sqrt((s / .392) ** 2 + (k / b) ** 2)


class Perfil:
    """Fio do couro no plano vertical do ângulo g: do pescoço à barra, esticado por cima do que houver embaixo."""

    def __init__(self, baixo, g, n0, folga):
        d, o = _dir(g), np.array([0, CY])
        zb = float(barra(g))
        P = []
        for z in np.linspace(zb, n0[1] - .012, 52):
            r = M.mais_longe(baixo, (0, CY, z), (*d, 0), .6)
            if np.isfinite(r):
                P.append((r + folga, z))
        for r in np.arange(n0[0] + .006, .34, .008):
            h = baixo.ray_cast(Vector((*(o + d * r), n0[1] + .06)), Vector((0, 0, -1)), .20)
            if h[0] is not None:
                P.append((r + .001, h[0].z + folga))
        P = np.array(P + [n0, (_fim(g), zb)])
        P = P[P[:, 1] >= zb - 1e-6]
        H = np.vstack([P, [[0, max(P[:, 1].max(), n0[1])], [0, zb]]])
        v = H[ConvexHull(H).vertices]
        v = v[v[:, 0] > 1e-6]
        v = v[np.argsort(np.arctan2(v[:, 1] - zb + .02, v[:, 0]))[::-1]]
        v = v[(v[:, 0] >= n0[0] - 1e-6)]
        self.L = np.vstack([n0, v]) if np.linalg.norm(v[0] - n0) > 1e-4 else v
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.L, axis=0), axis=1))]

    def __call__(self, s):
        return np.array([np.interp(s, self.s, self.L[:, k]) for k in (0, 1)])

    def s_de_z(self, z):
        k = int(np.argmax(self.L[:, 1]))
        return float(np.interp(-z, -self.L[k:, 1], self.s[k:]))


def _posta(ps, m, sel=None):
    q = M.Malha(ps.malha(m), m.F, sup="?", W=m.W)
    return q if sel is None else M.Malha(q.V, q.F[sel], sup="?", W=m.W)


class Capa:
    def __init__(self, c, p, ps, gola, leve):
        self.c, self.ps, self.leve = c, ps, leve
        tr = [_posta(ps, p[k]) for k in ("tunica_corpo", "tunica_cintura", "tunica_barra_F", "tunica_barra_T")]
        mg = p["manga_D"]
        x = abs(mg.centros()[:, 0])
        cot = c.junta["LeftForeArm"][0]
        cima = _posta(ps, mg, x < cot - .055)
        braco = _posta(ps, mg, x < cot + .110)
        self.baixo, self.tunica = M.juntar(tr + [_posta(ps, mg)]), M.juntar(tr)
        F_, T_ = M.juntar(tr + [cima]).bvh(), M.juntar(tr + [braco]).bvh()
        # ---- colunas: frente até o corte, por cima do braço e costas ----
        nf, nt = (6, 11) if leve else (13, 25)
        qf, qt = np.linspace(0, 1, nf), np.linspace(0, 1, nt)
        n1, n2 = (3, 3) if leve else (7, 6)                  # fileiras até o corte; do corte à barra
        self.n1 = n1
        fr = np.r_[np.linspace(0, 1, n1 + 1) ** .92, 1 + np.linspace(0, 1, n2 + 1)[1:] ** .9]
        n, m = len(fr), nf + nt
        self.nf, self.fr = nf, fr
        Q, G = np.zeros((n, m, 2)), np.zeros((n, m))
        Dg = ps.delta("Spine2")
        pesc = lambda g: self._pescoco(gola, g, Dg)  # noqa: E731
        cache = {}

        def perfil(g, lado):
            k = (round(g * 2) / 2, lado)
            if k not in cache:
                cache[k] = Perfil(F_ if lado == "F" else T_, k[0], pesc(k[0]), FOLGA + (.002 if leve else 0))
            return cache[k]
        for i, u in enumerate(fr):
            baixa = max(u - 1, 0)
            for j in range(m):
                lado = "F" if j < nf else "T"
                r = .14
                for _ in range(4):
                    if lado == "F":
                        a0 = np.degrees(np.arcsin(min(.030 / max(r, .06), .9)))
                        g = a0 + (G_C + 2.5 + (G_F - G_C - 2.5) * baixa ** 1.1 - a0) * qf[j]
                    else:
                        g = (G_C - 2.5 + (G_T - G_C + 2.5) * baixa ** 1.1) * (1 - qt[j - nf]) - 180. * qt[j - nf]
                    pf = perfil(g, lado)
                    sc, st = pf.s_de_z(Z_CORTE - .030 * liso(60, 140, abs(g))), pf.s[-1]
                    q = pf(sc * min(u, 1) + (st - sc) * baixa)
                    r = q[0]
                Q[i, j], G[i, j] = q, g
        # alisa de lado a lado sem entrar no que está embaixo; o corte não mistura as duas abas
        for a, b in ((0, nf), (nf, m)):
            f_ = gaussian_filter(Q[:, a:b], (.5 if leve else .8, .7 if leve else 1.4, 0), mode="nearest")
            k = np.ones(b - a)
            k[[0, -1]] = 0
            Q[1:-1, a:b] = Q[1:-1, a:b] * (1 - k[None, :, None]) + np.maximum(f_, Q[:, a:b] - [.004, .004])[1:-1] * k[None, :, None]
        # três dobras largas e duras que nascem na almofada
        U = np.clip((fr[:, None] - .55) / 1.45, 0, 1)
        h = np.zeros((n, m))
        for gk, w, f in DOBRAS:
            d = (G - gk - 5 * np.sin(2.4 * U)) / w
            h += f * (np.exp(-np.abs(d) ** 1.5) - .55 * np.exp(-((np.abs(d) - 1.9) / .75) ** 2))
        h *= U ** 1.15
        self.h = h
        amp = .031 if not leve else .026
        r = Q[..., 0] + amp * (h + .16 * U)
        # os lábios do corte e as beiradas soltas: o couro duro levanta um pouco e a pele vira na ponta
        lb = np.zeros((n, m))
        bx = np.clip(fr - 1, 0, 1)[:, None]
        lb[:, nf] = .012
        lb[:, nf + 1] = .005
        lb[:, 0] = .006
        lb[:, -1] = .006
        r = r + lb * bx
        a = np.radians(G)
        self.P = np.stack([np.sin(a) * r, CY - np.cos(a) * r, Q[..., 1]], -1)
        self.G, self.Q = G, Q
        self.F = np.ones((n - 1, m - 1), bool)
        self.F[n1:, nf - 1] = False
        self.n, self.m = n, m
        self._afastar()
        self.W = self._pesos()

    @staticmethod
    def _pescoco(gola, g, D):
        """Onde o couro começa: por fora da gola, a 12."""
        th = np.radians(g)
        r = float(np.interp(th % (2 * np.pi), gola.th, gola._r0, period=2 * np.pi)) + gola.esp + .012
        z = float(gola.base(th)) + .007
        p = (D @ np.array([np.sin(th) * r, gola.cy - np.cos(th) * r, z, 1]))[:3]
        d = _dir(g)
        return np.array([max((p[:2] - [0, CY]) @ d, .06), p[2]])

    def _afastar(self):
        """Onde a túnica ainda passa pelo couro entre dois fios, o couro sai."""
        b = self.baixo.bvh()
        n, m = self.P.shape[:2]
        mg = (self.fr[:, None] > 1.0) & (np.arange(m)[None] < self.nf)
        for _ in range(5):
            g = M.grade(self.P, "?")
            N = g.normais(1).reshape(n, m, 3)
            N *= np.sign((N * (self.P - [-.12, CY, 1.25])).sum())
            quer = np.zeros((n, m))
            for u, v in ((0, 0), (.5, 0), (0, .5), (.5, .5), (.25, .75), (.75, .25), (.25, .25), (.75, .75)):
                w = np.array([(1 - u) * (1 - v), (1 - u) * v, u * (1 - v), u * v])
                for i in range(n - 1):
                    for j in range(m - 1):
                        if not self.F[i, j]:
                            continue
                        q = w @ self.P[[i, i, i + 1, i + 1], [j, j + 1, j, j + 1]]
                        a, nn, _, d = b.find_nearest(Vector(q), .045)
                        if a is None:
                            continue
                        f = (.0095 if j < self.nf else .0060 if self.fr[i] < .8 else .0150) - float((q - np.array(a)) @ np.array(nn))
                        if f > 0:
                            for (k, l_), ww in zip(((i, j), (i, j + 1), (i + 1, j), (i + 1, j + 1)), w):
                                if ww > .2 and not mg[k, l_]:
                                    quer[k, l_] = max(quer[k, l_], min(f, .03))
            if quer.max() < 5e-4:
                break
            self.P = self.P + N * quer[..., None] * .8

    def _pesos(self):
        """Em cima, o ombro anda com a túnica; por fora do braço, com a manga; na frente e atrás `Spine2`; abaixo da corda, as abas."""
        c, P_ = self.c, self.P.reshape(-1, 3)
        g, u = self.G.ravel(), np.repeat(self.fr, self.m)
        Wt = AE.pesos_de(self.baixo, P_, 12)
        i = lambda o: c.i(o)  # noqa: E731
        lado = liso(-40, -62, g) * liso(-154, -116, g)
        br = np.minimum(Wt[:, i("RightArm")] + Wt[:, i("RightForeArm")], 1)
        br = np.maximum(br * lado, lado * (.98 - .20 * liso(1.1, 2., u) * liso(-84, -104, g)) * liso(.60, 1.05, u))
        br = br * (1 - (1 - TETO_BRACO) * liso(.55, 1.0, u))
        cl = np.minimum(Wt[:, i("RightShoulder")], 1 - br) * .9 * liso(1.36, 1.46, P_[:, 2])
        z = P_[:, 2]
        zc = np.interp(P_[:, 0], [-.14, .17], [1.48, 1.13])  # por onde a corda passa: a aba só começa 40 abaixo dela
        t = liso(np.minimum(1.350, zc - .070), np.minimum(1.230, zc - .150), z) * .85
        f = liso(-60, -40, g)
        ab = t * (1 - .55 * lado)
        resto = np.maximum(1 - br - cl, 0)
        W = c.w(len(P_), RightArm=br * (1 - ab), RightShoulder=cl * (1 - ab), Spine2=resto * (1 - ab), sec_capa_F=ab * f, sec_capa_T=ab * (1 - f))
        W = W.reshape(self.n, self.m, -1)
        for a, b in ((0, self.nf), (self.nf, self.m)):
            W[:, a:b] = gaussian_filter(W[:, a:b], (.7, 1.0, 0), mode="nearest")
        k = self.nf
        W[: self.n1 + 1, k - 1] = W[: self.n1 + 1, k] = (W[: self.n1 + 1, k - 1] + W[: self.n1 + 1, k]) / 2
        return W / W.sum(-1, keepdims=True)

    # ----------------------------------------------------------------------
    def malhas(self, co, calha):
        """(frente, beira, avesso, almofada) no descanso. `calha(V)`: 0 a 1, por onde a corda passa."""
        c, ps, n, m = self.c, self.ps, self.n, self.m
        W = self.W.reshape(n * m, -1)
        g0 = M.grade(self.P, "couro_cru", R._cor_prega(np.clip(self.h, -1, 1), co), nome="capa")
        sel = self.F.ravel()
        so = M.Malha(g0.V, g0.F[sel], g0.UV[sel], "couro_cru", g0.cor, W, g0.ilha[sel], "capa")
        a = np.cross(so.V[so.F[:, 1]] - so.V[so.F[:, 0]], so.V[so.F[:, 2]] - so.V[so.F[:, 0]])
        vira = (a * (so.centros() - [-.12, CY, 1.25])).sum() < 0
        if vira:
            so.inverter()
        N = so.normais(1)
        k = calha(so.V)
        kk = calha(so.V, .046, .034)
        if kk.any():                                         # a corda esticada encosta o couro na túnica e marca nele a calha
            b = self.tunica.bvh()
            d = np.array([max(M.perto(b, q)[2] - .0055, 0) if a_ > 0 else 0 for q, a_ in zip(so.V, kk)])
            so.V = so.V - N * (np.minimum(d, .045) * kk)[:, None]
        so.V = so.V - N * (.003 * k)[:, None]
        if self.leve:                                        # com poucas faces, o meio de cada uma ainda deixava a túnica passar
            b = self.tunica.bvh()
            T = so.tris()[0]
            for _ in range(4):
                sai = np.zeros(len(so.V))
                for w in ((1, 1, 1), (3, 1, 1), (1, 3, 1), (1, 1, 3), (1, 1, 0), (1, 0, 1), (0, 1, 1)):
                    w = np.array(w) / sum(w)
                    for t in T:
                        a_, nn, _, d_ = b.find_nearest(Vector(w @ so.V[t]), .06)
                        if a_ is not None:
                            f_ = .0035 - float((w @ so.V[t] - np.array(a_)) @ np.array(nn))
                            if f_ > 0:
                                sai[t] = np.maximum(sai[t], min(f_, .02) * (w > .1))
                if sai.max() < 3e-4:
                    break
                so.V = so.V + N * (sai * liso(-.185, -.150, so.V[:, 0]))[:, None]      # no ombro a almofada já afasta
        esp = ESP if not self.leve else .0055
        iv = self.F.copy()
        iv[: max(1, self.n1 - (2 if not self.leve else 1))] = False      # ninguém vê o avesso em cima do ombro
        av = M.Malha(so.V - N * esp, g0.F[iv.ravel()], g0.UV[iv.ravel()], "couro_cru__avesso", np.tile(co["avesso"], (n * m, 1)) * (.86 + .16 * self.h.ravel()[:, None]), W, None, "capa_avesso")
        if not vira:
            av.inverter()
        av.UV[..., 0] *= -1
        ps_ = []
        for ct in M.contornos(so):
            ct = np.array(ct)
            alto = ct < m                                    # no pescoço não há aresta à vista
            if alto.any():
                q = int(np.where(alto)[0][-1])
                ct = np.roll(ct, -(q + 1))
                ct = ct[~(ct < m)]
            A = so.V[ct]
            f = _fora(so, ct)
            ro = .0030 if not self.leve else .0016           # 6 de beirada virada para cima
            fil = [A, A + f * .0014 + N[ct] * ro, A + f * .0030 - N[ct] * esp * .3, A - N[ct] * (esp + .0004) + f * .0006]
            cc = [1., 1.16, 1.02, .72]
            if self.leve:
                fil, cc = [fil[0], fil[3]], [1.10, .85]
            w = M.grade(np.array(fil), "couro_cru", np.clip(np.array(cc)[:, None, None] * np.ones((len(fil), len(ct), 1)) * co["crista"], 0, 1), fechada=not alto.any(), nome="capa_beira", ilha=1)
            nn = np.cross(w.V[w.F[:, 1]] - w.V[w.F[:, 0]], w.V[w.F[:, 2]] - w.V[w.F[:, 0]])
            c0 = np.arange(len(w.F)) % (len(w.F) // (len(fil) - 1))
            if (nn * f[c0]).sum() < 0:
                w.inverter()
            w.W = np.tile(W[ct], (len(fil), 1))
            ps_.append(w)
        be = M.juntar(ps_, "capa_beira")
        be.angulo = 70.
        be.beira = so.V[np.unique(np.concatenate([np.array(x) for x in M.contornos(so)]))]
        self.so = so.copia()                                 # na pose, para assentar a almofada e a corda
        return so, be, av


def _fora(m, c):
    """Direção para fora da beirada, no plano do couro, em cada ponto do contorno c."""
    d, n, s = np.zeros((len(m.V), 3)), np.zeros(len(m.V)), set(c.tolist())
    for f in m.F:
        q = [i for i in f if i >= 0]
        ce = m.V[q].mean(0)
        for i in q:
            if i in s:
                d[i] += ce
                n[i] += 1
    return unit(m.V[c] - d[c] / np.maximum(n[c], 1)[:, None])


# ==========================================================================
# Almofada
# ==========================================================================
def almofada(capa, co, vara, calha, leve):
    """Oval de 230 x 170 e 28 de alto cosido na capa, no alto do ombro. `vara`: (ponto, direção, raio) do eixo, que abre a calha de 40 x 10."""
    b = capa.so.bvh()
    cen = np.array([-.205, -.018])
    m = 14 if leve else 28
    an = [(1.0, -.0010), (.985, .0050), (.93, .0130), (.80, .0215), (.56, .0268), (.28, .0282)] if not leve else [(1.0, -.0010), (.93, .0130), (.60, .0262)]
    a = np.linspace(0, 2 * np.pi, m, endpoint=False)
    u, w = np.cos(a), np.sin(a)
    sq = (np.abs(u) ** 2.3 + np.abs(w) ** 2.3) ** (-1 / 2.3)
    # caminha pelo couro a partir do centro, para o oval não encurtar na queda do ombro
    h = b.ray_cast(Vector((*cen, 1.80)), Vector((0, 0, -1)), .6)
    p0, n0 = np.array(h[0]), np.array(h[1])
    ex = unit((np.array([1., 0, 0]) - n0 * n0[0])[None])[0]
    ey = np.cross(n0, ex)

    def cai(x, y, passos=7):
        p, n = p0.copy(), n0.copy()
        d = ex * x + ey * y
        L = np.linalg.norm(d)
        d = d / max(L, 1e-9)
        for _ in range(passos):
            d = d - n * (d @ n)
            d /= max(np.linalg.norm(d), 1e-9)
            q, nn, _ = M.perto(b, p + d * L / passos)
            p, n = q, unit((n * .4 + nn * .6)[None])[0]
        return p, n
    P_, Nn = np.zeros((len(an), m, 3)), np.zeros((len(an), m, 3))
    for i, (f, alt) in enumerate(an):
        for j in range(m):
            q, n = cai(u[j] * sq[j] * .115 * f, w[j] * sq[j] * .085 * f)
            P_[i, j], Nn[i, j] = q + n * alt, n
    topo = p0 + n0 * .0282
    P_ = np.concatenate([P_, np.tile(topo, (1, m, 1))])
    Nn = np.concatenate([Nn, np.tile(n0, (1, m, 1))])
    # calhas: a da vara e a da corda
    v0, vd, vr = vara
    X = P_ - v0
    s = (X * vd).sum(-1, keepdims=True)
    lat = X - s * vd
    d = np.linalg.norm(lat, axis=-1)
    fura = np.maximum(vr - d, 0) * (d > 1e-6)
    dentro = np.maximum((Nn * lat).sum(-1), -1)
    alvo = np.where(fura > 0, vr - np.sqrt(np.maximum(vr ** 2 - np.maximum(vr ** 2 - fura ** 2, 0), 0)), 0)
    del alvo, dentro
    P_ = P_ - Nn * np.minimum(fura, .012)[..., None]
    P_[1:] -= Nn[1:] * (.0075 * calha(P_[1:].reshape(-1, 3)).reshape(P_[1:].shape[:2]))[..., None]
    g = M.grade(P_, "couro_cru__almofada", co["base"], fechada=True, nome="almofada")
    nn = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
    if (nn * Nn[:-1].reshape(-1, 3)).sum() < 0:
        g.inverter()
    # UV plano, pelo oval
    fr = np.r_[[f for f, _ in an], 0]
    uv = np.stack([u[None] * sq[None] * .115 * fr[:, None], w[None] * sq[None] * .085 * fr[:, None]], -1).reshape(-1, 2)
    g.UV = uv[np.maximum(g.F, 0)].copy()
    g.W = AE.pesos_de(capa.so, g.V, 10)
    g.W[:] = g.W * .45 + g.W.mean(0) * .55                   # acolchoada e dura: quase não dobra
    k = np.repeat(np.arange(len(fr)), m)
    g.W[k == 0] = AE.pesos_de(capa.so, g.V[k == 0], 4)
    g.W[k == 1] = .6 * g.W[k == 1] + .4 * AE.pesos_de(capa.so, g.V[k == 1], 4)
    g.angulo = 70.
    g.oval = (uv, fr)
    return g


# ==========================================================================
# Corda
# ==========================================================================
def caminho(capa, tronco, leve):
    """Duas voltas lado a lado, do ombro direito ao flanco esquerdo em z 1130, assentes no que houver embaixo. Na pose, em metros."""
    b = tronco
    guia = np.array([(-.140, -.030, 1.62), (-.122, -.115, 1.52), (-.060, -.185, 1.40), (.030, -.215, 1.285), (.115, -.215, 1.190), (.185, -.150, 1.135), (.215, -.040, 1.128), (.185, .070, 1.150), (.105, .130, 1.225), (.010, .140, 1.330), (-.075, .125, 1.440), (-.130, .055, 1.560)])
    n = 120
    Q = M.reamostrar(guia, n=n, fechada=True)
    ce = Q.mean(0)
    for v in range(26):                                      # puxada: encurta até encostar
        Q = Q + .5 * (.5 * (np.roll(Q, 1, 0) + np.roll(Q, -1, 0)) - Q)
        for i, q in enumerate(Q):
            p, nn, d = M.perto(b, q)
            if d < .010:
                Q[i] = p + nn * .010
        if v % 6 == 5:
            Q = M.reamostrar(Q, n=n, fechada=True)
        z = np.argmin(np.linalg.norm(Q - guia[0], axis=1))   # não escorrega do ombro nem do flanco
        Q[:, 0] += (CORDA_X - Q[z, 0]) * np.exp(-((Q[:, 2] - Q[z, 2]) / .06) ** 2) * .8
        zb = Q[:, 2].min()
        Q[:, 2] += (1.130 - zb) * liso(.10, .0, Q[:, 2] - zb) * .8
    T = unit(np.roll(Q, -1, 0) - np.roll(Q, 1, 0))
    N = np.array([M.perto(b, q)[1] for q in Q])
    for _ in range(6):
        N = unit(N + .5 * (np.roll(N, 1, 0) + np.roll(N, -1, 0)))
    B = unit(np.cross(T, N))
    N = unit(np.cross(B, T))
    if (N * (Q - ce)).sum() < 0:
        N, B = -N, -B
    V = []
    for s in (1, -1):
        X = Q + B * s * .0178
        for _ in range(3):
            for i in range(n):
                o = X[i] + N[i] * .07
                h = b.ray_cast(Vector(o), Vector(-N[i]), .16)
                alt = float((np.array(h[0]) - X[i]) @ N[i]) if h[0] is not None else -.02
                X[i] = X[i] + N[i] * (alt + R_CORDA - AFUNDA)
            X = X * .5 + .25 * (np.roll(X, 1, 0) + np.roll(X, -1, 0))
        V.append(X)
    return Q, N, V


def calha(Q, larg=.036, borda=.006):
    """Campo 0 a 1: debaixo da faixa das duas voltas, com 6 de borda macia."""
    from scipy.spatial import cKDTree
    kd = cKDTree(M.reamostrar(Q, n=400, fechada=True))
    return lambda V, larg=larg, borda=borda: liso(larg + borda, larg - borda, kd.query(V)[0])


def corda(c, ps, V, base, versao):
    """O objeto do setor Props no caminho medido, com os pesos do pano em que assenta."""
    mm = [[tuple(1000 * x) for x in v] for v in V]
    k = int(np.argmin(np.linalg.norm(V[0] - np.array([.080, -.215, 1.232]), axis=1)))
    ob = PR.corda(versao, caminhos=mm, no_em=k / len(V[0]), aneis=(26 if versao == "cheia" else 11))
    m = MO.de_prop(ob, c, "Spine2", np.eye(4), PR.pintor_corda)
    m.W = AE.pesos_de(base, m.V, 24)
    from scipy.spatial import cKDTree
    ct = np.vstack(V)                                        # todo o anel da corda com o mesmo peso: não espreme
    d, i = cKDTree(ct).query(m.V)
    Wc = AE.pesos_de(base, ct, 24)
    m.W = Wc[i]
    m.V, _ = despor(c, ps, m.V, m.W, np.zeros_like(m.V) + [0, 0, 1])
    A = np.einsum("nb,bij->nij", m.W, ps.deltas())[:, :3, :3]
    F = np.maximum(m.F, 0)
    for k_ in ("Nc", "nrm"):
        m.prop[k_] = unit(np.einsum("fkji,fkj->fki", A[F], m.prop[k_])) if k_ == "Nc" else m.prop[k_]
    return m


# ==========================================================================
def ombro(c, p, ps, gola, versao, vara):
    """Tudo junto. `vara`: matriz da vara na pose parada. Devolve as peças no descanso e guarda as medidas em c.ombro."""
    leve = versao == "leve"
    d = c.design["cores_pintadas"]["couro_cru"]
    lin = M.lin
    co = dict(base=lin(d["base"]), crista=lin(d["crista"]), vale=lin(d["vale"]), avesso=lin(d["avesso"]))
    al = dict(base=lin(d["almofada"]), crista=lin(d["almofada_crista"]), vale=lin(d["almofada_vale"]))
    capa = Capa(c, p, ps, gola, leve)
    sem = lambda V, *_: np.zeros(len(V))  # noqa: E731
    capa.malhas(co, sem)
    Pv = lambda s: (vara @ np.r_[np.array(PR.pega(s)), 1])[:3]  # noqa: E731
    s_ap = 1000.
    eixo = (Pv(s_ap), unit((Pv(s_ap + 40) - Pv(s_ap - 40))[None])[0], float(PR.raio(s_ap)) / 1000)
    al0 = almofada(capa, al, eixo, sem, leve)
    tun = [_posta(ps, p[k]) for k in ("tunica_corpo", "tunica_cintura")]
    Q, N, _ = caminho(capa, M.juntar(tun + [capa.so, al0]).bvh(), leve)
    ca = calha(Q)
    so, be, av = capa.malhas(co, ca)
    am = almofada(capa, al, eixo, ca, leve)
    for k in ("tunica_corpo", "tunica_cintura"):             # a túnica também afunda debaixo da corda
        q = p[k]
        X = ps.malha(q)
        nn = _posta(ps, q)
        nn = M.Malha(X, q.F, sup="?").normais(2)
        X = X - nn * (AFUNDA * .8 * ca(X))[:, None]
        q.V = despor(c, ps, X, q.W)
        tun[("tunica_corpo", "tunica_cintura").index(k)] = _posta(ps, q)
    base = M.juntar([M.Malha(x.V, x.F, sup="?", W=x.W) for x in tun + [capa.so, am]])
    Q, N, V = caminho(capa, base.bvh(), leve)
    co_ = corda(c, ps, V, base, versao)
    c.ombro = dict(eixo=eixo, Q=Q, N=N, voltas=V, capa=capa, almofada_na_pose=am.copia())
    from comum.pose import unit as _u  # noqa: F401
    b = am.bvh()
    lin_ = [float(M.perto(b, Pv(s))[2]) * 1000 - float(PR.raio(s)) for s in range(850, 1160, 10)]
    c.ombro["vara_almofada_mm"] = (round(min(lin_), 1), 850 + 10 * int(np.argmin(lin_)))
    out = {"capa": so, "capa_beira": be, "capa_avesso": av, "almofada": am}
    _tintas(capa, out, co, al, ca, eixo)
    for m in out.values():
        m.V = despor(c, ps, m.V, m.W)
    out["corda"] = co_
    return out


def _tintas(capa, o, co, al, ca, eixo):
    """Desenho por texel. As funções recebem o ponto em T-pose; o mapa volta à pose pelo vizinho mais perto."""
    from scipy.spatial import cKDTree
    c, ps = capa.c, capa.ps
    ru, rg, rp = M.Ruido(41, .055, 3), M.Ruido(42, .012, 3), M.Ruido(43, .0040, 2)

    def volta(m):
        """T-pose -> pose, para qualquer ponto da peça."""
        R0, W = despor(c, ps, m.V, m.W), m.W
        kd = cKDTree(R0)
        D = ps.deltas()

        def f(P):
            d, i = kd.query(P, 4)
            w = 1 / np.maximum(d, 1e-5) ** 2
            Wp = np.einsum("nk,nkb->nb", w / w.sum(1, keepdims=True), W[i])
            return C.deformar(P, Wp, D)
        return f
    vf = volta(o["capa"])
    be = cKDTree(o["capa_beira"].beira)
    ov = o["almofada"]
    am = cKDTree(ov.V[: len(ov.oval[0]) // len(ov.oval[1])])   # contorno do oval

    def tinta(P, _c):
        X = vf(P)
        g = np.degrees(np.arctan2(X[:, 0], -(X[:, 1] - CY)))
        g = np.where(g > 60, g - 360, g)
        z = X[:, 2]
        U = np.clip((1.56 - z) / .36, 0, 1)
        h = np.zeros(len(X))
        for gk, w, f in DOBRAS:
            d = (g - gk - 5 * np.sin(2.4 * U)) / w
            h += f * (np.exp(-np.abs(d) ** 1.5) - .75 * np.exp(-((np.abs(d) - 1.7) / .65) ** 2))
        h *= U ** .8
        cor = R._cor_prega(np.clip(h * 1.1, -1, 1), co)
        man = ru(X) + .5 * rg(X)                             # manchas de tom da pele, ±8%
        cor = cor * (1 + .09 * np.clip(man, -1, 1))[:, None]
        cor = M.mistura(cor, np.tile(co["vale"], (len(X), 1)), .30 * liso(.45, .95, ru(X * 1.7 + 3)))
        db = be.query(X)[0]
        cor = M.mistura(cor, np.tile(co["crista"], (len(X), 1)), .70 * liso(.012, .002, db))
        cor = cor * (1 - .22 * np.exp(-((db - .0145) / .0035) ** 2))[:, None]
        k = ca(X)
        cor = M.mistura(cor, np.tile(co["vale"], (len(X), 1)), .42 * k)
        so = liso(.016, .002, am.query(X)[0])
        cor = cor * (1 - .38 * so)[:, None]
        ri = np.exp(-(h - .72) ** 2 / .012) * (h > 0)        # risco claro no fio da dobra
        cor = M.mistura(cor, np.tile(co["crista"] * 1.08, (len(X), 1)), .35 * ri)
        return cor * (1 + .05 * rp(X))[:, None], .0006 * rp(X) + .0010 * np.clip(h, -1, 1)
    o["capa"].tinta = tinta
    R0 = despor(c, ps, ov.V, ov.W)
    kd = cKDTree(R0)
    uv, fr = ov.oval
    va = volta(ov)

    def tinta_a(P, _c):
        d, i = kd.query(P, 3)
        w = 1 / np.maximum(d, 1e-5) ** 2
        q = ((w / w.sum(1, keepdims=True))[..., None] * uv[i]).sum(1)
        a = np.arctan2(q[:, 1] / .085, q[:, 0] / .115)
        r = (np.abs(q[:, 0] / .115) ** 2.3 + np.abs(q[:, 1] / .085) ** 2.3) ** (1 / 2.3)
        X = va(P)
        cor = np.tile(al["base"], (len(P), 1)) * (1 + .08 * ru(X * 1.3))[:, None]
        cor = M.mistura(cor, np.tile(al["crista"], (len(P), 1)), .55 * liso(.75, .20, r))
        cor = M.mistura(cor, np.tile(al["vale"], (len(P), 1)), .75 * liso(.93, 1.0, r))
        ponto = np.exp(-((r - .885) / .020) ** 2) * (np.sin(a * 45) > -.25)      # pesponto de 9 a cada 14
        sulco = np.exp(-((r - .885) / .045) ** 2)
        cor = cor * (1 - .34 * sulco)[:, None]
        cor = M.mistura(cor, np.tile(co["crista"] * 1.1, (len(P), 1)), .85 * ponto)
        gomo = np.exp(-(q[:, 1] / .0030) ** 2) * (r < .86) + np.exp(-(q[:, 0] / .0030) ** 2) * (r < .86)
        cor = cor * (1 - .22 * np.clip(gomo, 0, 1))[:, None]
        s = (X - eixo[0]) @ eixo[1]
        dv = np.linalg.norm(X - eixo[0] - s[:, None] * eixo[1], axis=1)
        pol = liso(eixo[2] + .012, eixo[2] - .002, dv)
        cor = M.mistura(cor, np.tile(al["crista"] * .92, (len(P), 1)), .6 * pol)
        cor = M.mistura(cor, np.tile(al["vale"], (len(P), 1)), .45 * ca(X) + .30 * np.exp(-((dv - eixo[2] - .010) / .004) ** 2))
        return cor, -.0016 * sulco + .0010 * ponto - .0010 * np.clip(gomo, 0, 1)
    ov.tinta = tinta_a
    eb = o["capa_beira"]
    c0 = eb.cor.copy()
    ke = cKDTree(despor(c, ps, eb.V, eb.W))

    def tinta_b(P, cor):
        return c0[ke.query(P)[1]] * (1 + .08 * rg(P))[:, None]
    eb.tinta = tinta_b
