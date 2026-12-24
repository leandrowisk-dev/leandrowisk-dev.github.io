"""A capa do Vicente e o capuz: burel grosso, largo demais, que nasce no pescoço, cobre os ombros e cai a prumo. Medidas em metros.

A capa é uma grade só, da beirada da frente (esquerda dele), pela fenda do braço esquerdo e pelas costas, até a aba direita, que foi jogada para
trás do ombro. Cada coluna desenha o fio do pano esticado por cima do que houver embaixo (envoltória no plano da coluna). O avesso é a mesma
grade, 4 mm para dentro e com os mesmos pesos: numa dobra funda os dois lados andam juntos e nenhum fura o outro."""
import numpy as np
from mathutils import Vector
from scipy.spatial import ConvexHull

from comum import corpo as C, malha as M, roupa as R
from comum.malha import liso, unit

CY = -.030                                   # eixo da capa
ESP = .004
Z_S, Z_PALA = 1.190, .092                    # altura em que o ombro acaba; quanto isso sobe por cima do braço
R_PALA = .246                                # até onde o pano cobre o ombro (na T-pose, por cima do braço)
Z_FENDA = .880                               # fundo da fenda do braço esquerdo, atrás da bolsa
F0, B0 = 60., 116.                           # lábios da fenda, em graus (0 = frente, 90 = esquerda)
Z1, Z2 = 1.010, .640                         # pivôs dos ossos
AC_, BC_ = .325, .230                        # meia largura e meia profundidade da barra


def _dir(g):
    a = np.radians(g)
    return np.array([np.sin(a), -np.cos(a)])


def barra(g):
    """Altura da barra no ângulo g (graus): 340 na frente, 300 atrás, e a bainha que se soltou de um lado, 30 mais baixa."""
    a = np.radians(g)
    z = .340 - .040 * (.5 - .5 * np.cos(a)) + .004 * np.sin(3 * a + 1)
    q = (np.asarray(g) % 360)
    return z - .030 * liso(196, 201, q) * liso(236, 228, q)


def _r_fim(z):
    """Meia elipse que o pano procura quando nada o segura: abre do ombro à barra."""
    t = np.clip((1.20 - z) / .88, 0, 1)
    return .200 + (AC_ - .200) * t ** .9, .125 + (BC_ - .125) * t ** .9


class Perfil:
    """Fio esticado do pescoço à barra num plano vertical: (r, z) por comprimento ou por altura."""

    def __init__(self, tronco, cima, g, n0, folga):
        d = _dir(g)
        o = np.array([0, CY])
        P = []
        for z in np.linspace(.36, n0[1] - .02, 46):
            r = M.mais_longe(tronco, (0, CY, z), (*d, 0), .5)
            if np.isfinite(r):
                P.append((r + folga, z))
        for r in np.arange(n0[0] + .006, R_PALA, .009):
            h = cima.ray_cast(Vector((*(o + d * r), n0[1] + .03)), Vector((0, 0, -1)), .13)
            if h[0] is not None:
                P.append((r + .002, h[0].z + folga))
        zb = float(barra(g))
        a, b = _r_fim(zb)
        s, c = d[0], -d[1]
        P += [n0, (1 / np.sqrt((s / a) ** 2 + (c / b) ** 2), zb)]
        P = np.array(P)
        P = P[P[:, 1] <= n0[1] + 1e-6]
        H = np.vstack([P, [[0, n0[1]], [0, zb]]])
        v = H[ConvexHull(H).vertices]
        v = v[v[:, 0] > 1e-6]
        v = v[np.argsort(-v[:, 1])]
        i = int(np.argmin(np.linalg.norm(v - n0, axis=1)))
        self.L = v[i:]
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.L, axis=0), axis=1))]

    def em_s(self, s):
        return np.array([np.interp(s, self.s, self.L[:, k]) for k in (0, 1)])

    def em_z(self, z):
        return float(np.interp(-z, -self.L[:, 1], self.L[:, 0]))

    def s_de_z(self, z):
        return float(np.interp(-z, -self.L[:, 1], self.s))


def _braco(g):
    """1 onde a coluna passa por cima do braço."""
    a = abs((g + 180) % 360 - 180)
    return float(liso(F0 + 1, 73, a) * liso(B0 - 1, 103, a))


class Capa:
    def __init__(self, tronco, cima, pescoco, leve, folga=.0095):
        """tronco: BVH do que está por baixo (sem braços); cima: com braços; pescoco(g) -> (r, z) onde o pano começa."""
        self.leve = leve
        cache = {}

        def perfil(g):
            k = round(g * 2) / 2
            if k not in cache:
                cache[k] = Perfil(tronco, cima, k, np.array(pescoco(k)), folga + (.002 if leve else 0))
            return cache[k]
        self.fr = [0, .3, .56, .80] if not leve else [0, .42, .76]     # fileiras até o ombro, por comprimento
        zs = [1.145, 1.090, 1.035, .980, .930, Z_FENDA, .830, .780, .725, .665, .600, .535, .465, .400] if not leve else [1.090, .985, Z_FENDA, .760, .640, .520, .420]
        n1 = len(self.fr)
        self.n1, self.zs = n1, zs
        # colunas: frente (duas dobras), por cima do braço, costas (seis dobras) e a aba jogada para trás
        pf = [0, .22, .5, .78] if not leve else [0, .5]
        nf, nb = (2, 6) if not leve else (1.5, 6)
        cf = np.array([k + q for k in range(int(np.ceil(nf))) for q in pf if k + q < nf - 1e-9] + [nf]) / nf
        cb = np.array([k + q for k in range(nb) for q in pf] + [nb]) / nb
        nm = 3 if not leve else 2
        self.jf, self.jb = len(cf) - 1, len(cf) + nm
        m = len(cf) + nm + len(cb)
        fase = np.r_[cf * nf, np.full(nm, np.nan), cb * nb]
        o = R.onda(fase, 1.35) * 1.75 - 1.                   # -1 no vale, +.75 na crista
        amp = np.array([1.05, .85, 1.15, .8, 1.1, .9, 1.2, .9, 1.])
        kd = np.r_[np.floor(cf * nf - 1e-6), np.zeros(nm), 2 + np.floor(cb * nb - 1e-6)].astype(int)
        o = np.where(np.isnan(fase), 0, o * amp[np.clip(kd, 0, 8)])
        n = n1 + 1 + len(zs) + 2
        G = np.zeros((n, m))                                  # ângulo de cada ponto
        T, H = np.zeros((n, m, 3)), np.zeros((n, m))
        self.fecha = n1 + 1 + zs.index(Z_FENDA)               # linha em que a fenda acaba
        fim = [-7., -38., -66., -88.] if not leve else [-7., -52., -84.]
        for i in range(n):
            u = i / n1 if i <= n1 else None
            for j in range(m):
                for _ in range(3):
                    z = T[i, j, 2] if T[i, j, 2] else (Z_S if i <= n1 else (zs + [0, 0])[i - n1 - 1] or .34)
                    r0 = max(np.hypot(T[i, j, 0], T[i, j, 1] - CY), .08) if T[i, j, 2] else .16
                    xe = np.interp(z, [.34, .70, .95, 1.15, 1.25, 1.31], [.108, .100, .084, .052, .030, .010])
                    ge = np.degrees(np.arcsin(min(xe / r0, .9)))
                    gf = np.interp(z, [.34, .62, Z_FENDA, 1.02, 1.12], [66, 70, 86, 70, F0])
                    gb = np.interp(z, [.34, .62, Z_FENDA, 1.02, 1.12], [106, 104, 92, 106, B0])
                    gr = np.interp(z, [.30, .80, 1.15], [-104, -108, -115]) if i >= n1 else fim[i]
                    if j <= self.jf:
                        g = ge + (gf - ge) * cf[j]
                    elif j < self.jb:
                        g = gf + (gb - gf) * (j - self.jf) / (self.jb - self.jf)
                    else:
                        g = gb + (360 + gr - gb) * cb[j - self.jb]
                    p = perfil(g)
                    if i <= n1:
                        fim_s = p.s_de_z(Z_S + Z_PALA * _braco(g))
                        ga_ = (g + 180) % 360 - 180
                        if ga_ < 0:                          # à direita o pano para no osso do ombro, sob a correia, e cai por trás
                            fim_s = min(fim_s, np.interp(.182, np.maximum.accumulate(p.L[:, 0]), p.s) if ga_ < -45 else 9.)
                        q = p.em_s(fim_s * (self.fr + [1.])[i])
                    else:
                        zb = float(barra(g))
                        z = zs[i - n1 - 1] if i < n - 2 else zb + (.016 if i == n - 2 else 0)
                        z = max(z, zb + .034) if i < n - 2 else z
                        q = np.array([p.em_z(z), z])
                    r = q[0]
                    T[i, j] = [np.sin(np.radians(g)) * r, CY - np.cos(np.radians(g)) * r, q[1]]
                G[i, j] = g
        self.o, self.G = o, G
        self.P0 = T.copy()
        Z = T[..., 2]
        rr = np.hypot(T[..., 0], T[..., 1] - CY)
        ga = (G + 180) % 360 - 180
        # presa na anca pela bolsa e pela correia
        k = liso(28, 58, ga) * liso(146, 118, ga) * liso(.44, .72, Z) * liso(1.03, .93, Z)
        self.preso = k
        alvo = np.zeros_like(rr)
        for i in range(n):
            for j in range(m):
                if k[i, j] > 0:
                    a, z = np.radians(G[i, j]), Z[i, j]
                    v = [M.mais_longe(tronco, (0, CY, z + dz), (np.sin(a + da), -np.cos(a + da), 0), .5) for dz in (-.03, 0, .03) for da in (-.15, 0, .15)]
                    alvo[i, j] = max([x for x in v if np.isfinite(x)], default=.99) + .010
        rr = np.where(k > 0, rr * (1 - k) + np.minimum(rr, alvo) * k, rr)
        # dobras: nascem no ombro, abrem até a barra; o monte da aba jogada para trás
        A = np.interp(Z, [.30, .60, 1.0, 1.20, 1.27], [.0165, .0150, .0110, .0050, .0015]) * (1 - .65 * k)
        lado = np.minimum(np.abs(np.arange(m) - 0), 99)
        A = A * np.where(lado == 0, .35, 1.)[None]
        monte = .030 * np.exp(-((ga + 138) / 17) ** 2) * liso(1.285, 1.18, Z) * (1 - .45 * liso(.95, .45, Z)) + .014 * np.exp(-((ga + 113) / 9) ** 2) * liso(1.27, 1.15, Z)
        rr = rr + A * (o[None] + .55) + monte
        # a beirada solta da frente vira um pouco para fora e volta
        rr = rr + .010 * np.where(np.arange(m) == 0, 1., 0)[None] * liso(1.15, .8, Z)
        self.P = np.stack([np.sin(np.radians(G)) * rr, CY - np.cos(np.radians(G)) * rr, Z], -1)
        self._afastar(cima)
        self.H = np.clip(o[None] * np.interp(Z, [.3, 1.0, 1.2, 1.3], [1.1, .95, .55, .15]) * (1 - .5 * k), -1, 1)
        F = np.ones((n - 1, m - 1), bool)
        F[n1:self.fecha, self.jf:self.jb] = False
        self.F = F
        self.n, self.m = n, m

    def _afastar(self, cima, folga=.0060):
        """Onde a camisa ainda passa pelo pano entre dois fios, o pano sai."""
        n, m = self.P.shape[:2]
        soma = np.zeros((n, m))
        for _ in range(4):
            g = M.grade(self.P, "?")
            N = g.normais(1).reshape(n, m, 3)
            s = np.sign((N * (self.P - [0, CY, 1.05]))[2:].sum())
            N = N * s
            quer = np.zeros((n, m))
            for a, b, c_ in ((0, 0, 1), (.5, 0, 1), (0, .5, 1), (.5, .5, 1), (.25, .25, 1), (.75, .75, 1), (.25, .75, 1), (.75, .25, 1)):
                for i in range(n - 1):
                    for j in range(m - 1):
                        w = np.array([(1 - a) * (1 - b), (1 - a) * b, a * (1 - b), a * b])
                        X = self.P[[i, i, i + 1, i + 1], [j, j + 1, j, j + 1]]
                        p = w @ X
                        if p[2] < 1.04:
                            continue
                        q, nq, _, d = cima.find_nearest(Vector(p), .05)
                        if q is None:
                            continue
                        f = folga - float((p - np.array(q)) @ np.array(nq))
                        if f > 0:
                            for (k, l_), ww in zip(((i, j), (i, j + 1), (i + 1, j), (i + 1, j + 1)), w):
                                if ww > .2 and _braco(self.G[k, l_]) < .3:
                                    quer[k, l_] = max(quer[k, l_], min(f, .02))
            if quer.max() < 5e-4:
                break
            anda = np.minimum(quer * .8, .010 - soma)
            soma = soma + anda
            self.P = self.P + N * anda[..., None]

    def malhas(self, co, pesos):
        """(frente, parede, avesso), tudo com os pesos da grade."""
        P_, n, m = self.P, self.n, self.m
        g0 = M.grade(P_, "burel", R._cor_prega(self.H, co), nome="capa")
        a = np.cross(g0.V[g0.F[:, 1]] - g0.V[g0.F[:, 0]], g0.V[g0.F[:, 2]] - g0.V[g0.F[:, 0]])
        vira = (a * (g0.centros() - [0, CY, 1.0]) * [1, 1, .2]).sum() < 0
        sel = self.F.ravel()
        so = M.Malha(g0.V, g0.F[sel], g0.UV[sel], "burel", g0.cor, None, g0.ilha[sel], "capa")
        if vira:
            so.inverter()
        N = so.normais(1)
        W = pesos(so.V)
        so.W = W
        lab = M.contornos(so)
        us = np.unique(so.F)
        # avesso: mesma grade para dentro, mesmas diagonais; sem as fileiras do ombro, que ninguém vê
        esp = ESP if not self.leve else .0055
        linhas = np.zeros((n - 1, m - 1), bool)
        linhas[(1 if not self.leve else 1):] = True
        iv = self.F & linhas
        av = M.Malha(g0.V - N * esp, g0.F[iv.ravel()], g0.UV[iv.ravel()], "burel__avesso", np.tile(co["avesso"], (len(g0.V), 1)) * (.86 + .16 * (self.H.ravel()[:, None])), None, None, "capa_avesso")
        if not vira:
            av.inverter()
        av.UV[..., 0] *= -1
        av.W = W
        # parede em toda a beirada, menos no pescoço
        ps = []
        for c in lab:
            c = np.array(c)
            alto = c < m                                     # primeira fileira: sob o capuz
            if alto.any():                                   # abre o laço no pescoço
                k = int(np.where(alto)[0][-1])
                c = np.roll(c, -(k + 1))
                c = c[~(c < m)] if True else c
            A = so.V[c]
            q = np.array([A, A - N[c] * (esp + .0004) + unit(_fora(so, c)) * .0010])
            cc = np.array([1.08, .80])[:, None, None] * np.ones((2, len(c), 1)) * co["crista"]
            w = M.grade(q, "burel", np.clip(cc, 0, 1), fechada=not alto.any(), nome="capa_beira", ilha=1)
            nn = np.cross(w.V[w.F[:, 1]] - w.V[w.F[:, 0]], w.V[w.F[:, 2]] - w.V[w.F[:, 0]])
            f = _fora(so, c)[: len(w.F)]
            if (nn * f).sum() < 0:
                w.inverter()
            w.W = np.tile(W[c], (2, 1))
            ps.append(w)
        pa = M.juntar(ps, "capa_beira")
        pa.angulo = 40.
        for x in (so, av):
            x.angulo = 80.
        lim = lambda x: x.filtra(np.ones(len(x.F), bool))  # noqa: E731
        del us
        return lim(so), pa, lim(av)


def _fora(m, c):
    """Direção para fora da beirada, no plano do pano, em cada ponto do contorno c."""
    d = np.zeros((len(m.V), 3))
    n = np.zeros(len(m.V))
    s = set(c.tolist())
    for f in m.F:
        q = [i for i in f if i >= 0]
        ce = m.V[q].mean(0)
        for i in q:
            if i in s:
                d[i] += ce
                n[i] += 1
    return unit(m.V[c] - d[c] / np.maximum(n[c], 1)[:, None])


def pesos(c, V, k=40):
    """Ombro com a pele (sobre o braço o pano anda com a manga; nos lábios da fenda, até 60%); do peito para baixo `Spine2`;
    de z 1060 a 940 passa para `sec_capa_*1`, de 720 a 560 para os `2`. A aba esquerda é E; costas, lado direito e aba jogada, T."""
    x, y, z = V.T
    W = C.pesos_da_pele(c, V, k)
    out = np.zeros_like(W)
    a_ = abs(np.degrees(np.arctan2(x, -(y - CY))))
    lim = .60 + .38 * liso(38, 56, a_) * liso(136, 116, a_)  # por cima do braço o pano anda com a manga
    s2 = c.i("Spine2")
    for s in ("Left", "Right"):
        sg = 1 if s == "Left" else -1
        br = W[:, c.i(s + "Arm")] + W[:, c.i(s + "ForeArm")]
        br = np.minimum(br, lim) * liso(.095, .165, sg * x)
        om = np.minimum(W[:, c.i(s + "Shoulder")], .35)
        out[:, c.i(s + "Arm")], out[:, c.i(s + "Shoulder")] = br, om
    top = liso(1.115, 1.225, z)[:, None]                     # abaixo disto o braço não puxa
    out *= top
    out[:, s2] = np.maximum(1 - out.sum(1), 0)
    out /= out.sum(1, keepdims=True)
    g = np.degrees(np.arctan2(x, -(y - CY)))
    e = liso(112, 84, g) * (g > -40)
    t = liso(1.060, .940, z)
    t2 = liso(.720, .560, z)
    return out * (1 - t)[:, None] + c.w(len(V), sec_capa_E1=t * (1 - t2) * e, sec_capa_E2=t * t2 * e, sec_capa_T1=t * (1 - t2) * (1 - e), sec_capa_T2=t * t2 * (1 - e))


# ==========================================================================
# Capuz
# ==========================================================================
C0 = np.array([0, -.022, 1.462])             # centro da cabeça
Z_BASE = 1.312


class Capuz:
    """Arcos da beirada do rosto (linha 0) à costura de trás (última). v = -1 e +1 são os lados do pescoço, v = 0 o alto."""

    def __init__(self, cabeca, capa, leve):
        nv, nt = (13, 6) if leve else (27, 11)
        v = np.linspace(-1, 1, nv)
        vs = .52
        t = np.linspace(0, 1, nt)
        t = t if leve else np.r_[0, .045, np.linspace(.14, 1, nt - 2)]
        q = np.clip((abs(v) - vs) / (1 - vs), 0, 1)
        phi = np.radians(np.where(abs(v) < vs, abs(v) / vs * 100, 100 - 10 * q)) * np.sign(v)
        cen = C0 + np.c_[0 * v, -.006 * q, (Z_BASE - C0[2]) * q ** 1.05]
        arco = np.c_[np.sin(phi), 0 * v, np.cos(phi)]
        a0 = np.interp(abs(v), [0, .2, .40, .56, .70, .85, 1], [-22, -25, -31, -36, -47, -66, -84])
        P_, N0 = np.zeros((nt, nv, 3)), np.zeros((nt, nv, 3))
        Rr = np.zeros((nt, nv))
        for i in range(nt):
            for j in range(nv):
                a = np.radians(a0[j] + (90 - a0[j]) * t[i])
                d = arco[j] * np.cos(a) + np.array([0, np.sin(a), 0])
                h = M.mais_longe(cabeca, cen[j], d, .22)
                N0[i, j] = d
                Rr[i, j] = h if np.isfinite(h) else np.nan
        for j in range(nv):
            ok = np.isfinite(Rr[:, j])
            Rr[:, j] = np.interp(t, t[ok], Rr[ok, j]) if ok.any() else .07
        top = np.clip(N0[..., 2], 0, 1)
        tr = np.clip(N0[..., 1], 0, 1)
        fg = .018 + .008 * top + .006 * tr
        X = Rr + fg
        # do maxilar ao ombro o pano cai esticado: não entra no pescoço
        jo = int(np.argmin(abs(abs(v[: nv // 2 + 1]) - .56)))
        je = nv - 1 - jo
        base = .088 + .010 * tr[:, 0]
        for lado, jr in ((range(0, jo + 1), jo), (range(je, nv), je)):
            for j in lado:
                u = q[j] / 1.
                X[:, j] = np.maximum(X[:, j] * (1 - .6 * u) + .6 * u * base, X[:, jr] * (1 - u) + base * u)
        from scipy.ndimage import gaussian_filter
        Y = gaussian_filter(X, (.8, 1.1) if not leve else (.4, .5), mode="nearest")
        X = np.maximum(Y, Rr + fg * .72)
        X[-1, abs(v) < vs] = X[-1, abs(v) < vs].mean()
        # duas rugas na nuca: a sobra que cede quando a cabeça vira
        rg = np.cos(2 * np.pi * (q * 2.3 + .15)) * liso(.05, .25, q) * liso(1.02, .85, q)
        X = X + (.0060 if not leve else .004) * rg[None] * liso(.35, .75, t)[:, None]
        P_ = cen[None] + N0 * X[..., None]
        # bico curto e mole, tombado para trás
        al = np.array([0, .74, .67])
        k = np.exp(-(np.degrees(np.arccos(np.clip(N0 @ al, -1, 1))) / 25.) ** 2) * (abs(v) < vs + .1)
        P_ = P_ + k[..., None] * np.array([0, .046, -.004])
        # a beirada do rosto: arredonda para fora
        if not leve:
            P_[0] += (N0[0] * -.0015)
            P_[1] += (N0[1] * .0030)
        # a saia do capuz deita na capa e esconde a emenda: 40 de pano, cantos da frente arredondados, os dois lados fecham atrás
        cv = capa.bvh()
        chao = lambda p: (lambda h: h[0].z if h[0] is not None else -9.)(cv.ray_cast(Vector((p[0], p[1], 1.40)), Vector((0, 0, -1)), .3))  # noqa: E731
        for i in range(nt):                                  # no ombro a base do capuz fica por cima da capa, não dentro dela
            for j in range(nv):
                h = chao(P_[i, j]) + .0100
                if q[j] > .35 and h - .060 < P_[i, j, 2] < h:
                    P_[i, j, 2] = h
        abas = []
        for dr, sobe in ((.034, .0080),) if leve else ((.016, .0095), (.036, .0065)):
            for j, lado in ((0, 0), (nv - 1, 1)):
                b_ = P_[:, j]
                d = b_ - [0, CY, 0]
                u, r0 = unit(d * [1, 1, 0]), np.linalg.norm(d[:, :2], axis=1)
                quer = dr * np.interp(t, [0, .10, .25, 1], [.35, .75, 1, 1.1])
                Q = b_.copy()
                for i in range(nt):
                    for f in (1.25, 1., .8, .6, .4, .2):
                        p = np.array([0, CY, 0]) + u[i] * (r0[i] + quer[i] * f)
                        z = max(chao(p + np.array([dx, dy, 0])) for dx in (-.007, 0, .007) for dy in (-.007, 0, .007))
                        if np.hypot(quer[i] * f, b_[i, 2] - z - sobe) < quer[i] * 1.45:
                            break
                    Q[i] = [p[0], p[1], min(max(z + sobe, b_[i, 2] - quer[i] * 1.4), b_[i, 2] - .002)]
                for _ in range(3):
                    Q[1:-1] += .5 * ((Q[:-2] + Q[2:]) / 2 - Q[1:-1]) * [0, 0, 1]
                abas.append([lado, Q])
            m_ = (abas[-1][1][-1] + abas[-2][1][-1]) / 2 * [0, 1, 1]
            abas[-1][1][-1] = abas[-2][1][-1] = m_
        L = [Q for lado, Q in abas if lado == 0][::-1] + [P_[:, j] for j in range(nv)] + [Q for lado, Q in abas if lado == 1]
        self.P = np.stack(L, 1)
        na = len(abas) // 2
        self.q = np.r_[np.full(na, 1.3), q, np.full(na, 1.3)]
        self.t, self.v, self.leve, self.na = t, np.r_[np.full(na, -1.), v, np.full(na, 1.)], leve, na
        self.H = np.concatenate([np.zeros((nt, na)), rg[None] * liso(.35, .75, t)[:, None], np.zeros((nt, na))], 1)

    def malhas(self, c, co, pesos_base):
        P_ = self.P
        nt, nv = P_.shape[:2]
        cor = R._cor_prega(np.clip(self.H * .9, -1, 1), co)
        g = M.grade(P_, "burel", cor, nome="capuz")
        n = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
        if (n * (g.centros() - C0)).sum() < 0:
            g.inverter()
        w = M.limpar(g, 1e-5)
        N = w.normais(1)
        esp = ESP if not self.leve else .0050
        av = M.Malha(w.V - N * esp, w.F.copy(), w.UV.copy(), "burel__avesso", np.tile(co["avesso"], (len(w.V), 1)), None, w.ilha.copy(), "capuz_avesso")
        av.inverter()
        av.UV[..., 0] *= -1
        # parede só na boca do capuz
        c0 = [int(np.linalg.norm(w.V - p, axis=1).argmin()) for p in P_[0]]
        A = w.V[c0]
        pa = M.grade(np.array([A, A - N[c0] * (esp + .0003) + [0, -.0010, 0]]), "burel", np.array([1.08, .80])[:, None, None] * np.ones((2, len(c0), 1)) * co["crista"], nome="capuz_beira")
        if pa.normais()[:, 1].sum() > 0:
            pa.inverter()
        pa.angulo = 50.

        def wq(V):
            """Da cabeça à capa: `sec_capuz` até o maxilar, `Neck` no meio, a capa na saia."""
            q = np.clip((C0[2] - V[:, 2]) / (C0[2] - Z_BASE), 0, 1.5)
            from scipy.spatial import cKDTree
            d, i = cKDTree(P_.reshape(-1, 3)).query(V)
            q = np.where(d < .008, np.tile(self.q, nt)[i], q)
            k = liso(.42, .98, q)
            b = pesos_base(V)
            nk = .55 * liso(1.25, .8, q)
            W = c.w(len(V), sec_capuz=1 - k, Neck=k * nk) + b * (k * (1 - nk))[:, None]
            return W / W.sum(1, keepdims=True)
        w.W = wq(w.V)
        av.W = w.W.copy()
        pa.W = np.tile(w.W[c0], (2, 1))
        for x in (w, av):
            x.angulo = 85.
        return w, pa, av
