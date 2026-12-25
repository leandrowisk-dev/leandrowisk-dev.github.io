"""A capinha de duas pontas, o canudo que assenta nela, a correia e a trança. Medidas em metros.

A capinha desenha-se com os braços caídos (a pose em que se vê) e volta à T-pose pelos pesos dela. É uma grade em leque: colunas do pescoço
para fora (graus, 0 = frente, + = esquerda), cada uma um fio esticado por cima do ombro e do braço; sete colunas de cada lado das costas
continuam para baixo e fazem as pontas. O avesso é a mesma grade, para dentro e com os mesmos pesos."""
import numpy as np
from mathutils import Vector
from scipy.spatial import ConvexHull, cKDTree

import pecas as PE
import props as PR
from comum import avental as AE, corpo as C, malha as M, montar as MO, roupa as R
from comum.malha import liso, unit
from comum.pose import Pose

lin = M.lin
CY = -.022                                   # eixo do leque: o do pescoço
ESP = .0032
X_PONTA = (.016, .160)                       # onde a ponta nasce na barra das costas
Z_FIM, X_FIM, LARG_FIM = .548, .096, .035    # fim do pano da ponta; o nó fica logo abaixo
Z_NO = .520


def bracos_caidos(c, fora=15., frente=5., dobra=16.):
    ps = Pose(c)
    X, Y = np.eye(3)[:2]
    for lado, s in C.LADOS.items():
        ps.girar(lado + "Arm", Y, s * (90 - fora)), ps.girar(lado + "Arm", X, -frente)
        D = ps.delta(lado + "Arm")[:3, :3]
        ps.girar(lado + "ForeArm", unit(np.cross(D @ (X * s), [0, -1., 0])[None])[0], dobra)
    return ps


def barra(g):
    """Altura da barra (m) no ângulo g: bico à frente, lados 95 acima do cotovelo, raiz das pontas, V no meio das costas."""
    a = np.abs((np.asarray(g, float) + 180) % 360 - 180)
    return np.interp(a, [0, 10, 22, 36, 55, 75, 95, 112, 124, 150, 170, 180], [.994, 1.012, 1.040, 1.068, 1.088, 1.090, 1.084, 1.086, 1.092, 1.100, 1.112, 1.122])


# dobras: (ângulo no ombro, ângulo na barra, largura, força): três de cada lado, que correm para o bico; atrás, para as pontas
DOBRAS = [(72, 13, 7.5, 1.05), (88, 37, 8., .95), (104, 66, 8.5, .85), (126, 141, 9., 1.), (150, 158, 7., .55), (110, 104, 8., .55),
          (-70, -15, 7.5, .95), (-90, -40, 8., 1.05), (-106, -69, 8.5, .80), (-128, -141, 9., 1.), (-152, -159, 7., .55), (-112, -106, 8., .60)]


def relevo(g, u):
    """-1 (fundo) a 1 (crista) no ângulo g (graus) e na fração u do pescoço à barra."""
    g, u = np.broadcast_arrays(np.asarray(g, float), np.asarray(u, float))
    h = np.zeros(g.shape)
    for a, b, w, f in DOBRAS:
        k = a + (b - a) * liso(.10, 1., u)
        q = ((g - k + 180) % 360 - 180) / (w * (.75 + .45 * u))
        h += f * (np.exp(-q * q) - .62 * np.exp(-((np.abs(q) - 1.75) / .85) ** 2))
    return h * liso(.08, .45, u)


class Capinha:
    def __init__(self, c, p, gola, leve):
        self.c, self.leve = c, leve
        self.ps0 = bracos_caidos(c)
        posto = lambda ks: M.juntar([M.Malha(self.ps0.malha(p[k]), p[k].F, sup="?") for k in ks])  # noqa: E731
        self.cima = posto(["saia_corpo", "saia_cintura", "manga_E", "manga_D"]).bvh()
        self.tronco = posto(["saia_corpo", "saia_cintura", "cinta", "saia"]).bvh()
        folga = .0125 if leve else .0085
        us = np.array([0, .05, .14, .25, .37, .50, .62, .74, .85, .94, 1.]) if not leve else np.array([0, .09, .22, .40, .60, .80, 1.])
        up = np.linspace(-1, 1, 7) if not leve else np.array([-1., 0, 1.])     # -1 = beira de dentro (junto ao meio das costas)
        r_ = .5 * (X_PONTA[1] - X_PONTA[0])
        xs = .5 * sum(X_PONTA) + r_ * up
        yb = M.mais_longe(self.cima, (0, CY, 1.10), (0, 1, 0), .5) + folga + .012      # as costas são quase planas: o x manda no ângulo
        ang = 180 - np.degrees(np.arctan2(xs, yb))[::-1]     # de fora para dentro
        fr = [8, 16, 24, 33, 42, 52, 62, 72, 82, 92, 102, 111] if not leve else [13, 28, 44, 60, 76, 92, 109]
        g = np.r_[0 if leve else [-1.0, 4.0, 5.2], fr, ang, 180, 360 - ang[::-1], 360 - np.array(fr[::-1], float)]
        if not leve:                                         # os dois panos sobrepostos à frente: um degrau em g 4 a 5
            g = np.r_[g[1:], 359.]
        self.g, self.us = g, us
        n, m = len(us), len(g)
        jE = np.arange(len(fr) + (1 if leve else 2), len(fr) + (1 if leve else 2) + len(up))
        jD = jE[-1] + 2 + np.arange(len(up))
        self.jE, self.jD = jE, jD
        th0, r0 = gola.th, gola._r0
        T = np.zeros((n, m, 3))
        for j, a in enumerate(g):
            t = np.radians(a)
            n0 = np.array([np.interp(t, th0, r0, period=2 * np.pi) + gola.esp * .15, float(gola.base(t)) + .0030])
            L = self._fio(a, n0, folga)
            s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
            q = np.stack([np.interp(us * s[-1], s, L[:, k]) for k in (0, 1)], 1)
            T[:, j] = np.c_[np.sin(t) * q[:, 0], CY - np.cos(t) * q[:, 0], q[:, 1]]
        th = np.radians(g)
        d = np.stack([np.sin(th), -np.cos(th), 0 * th], -1)
        rr = np.hypot(T[..., 0], T[..., 1] - CY)
        ab = np.abs((g + 180) % 360 - 180)                   # mais folga em cima do braço: é aí que ele empurra
        rr[1:] += (.0130 if leve else .0055) * (liso(40, 62, ab) * liso(150, 120, ab))[None] * liso(.05, .4, us)[1:, None]
        for i in range(1, n):                                # faz ponte entre o braço e o peito
            o = np.argsort(g)
            cx = C.raio_convexo(th[o], rr[i][o])
            rr[i][o] += .62 * liso(0, .3, us[i]) * np.maximum(cx - rr[i][o], 0)
        for _ in range(1 if leve else 3):
            v = .5 * (np.roll(rr, 1, 1) + np.roll(rr, -1, 1))
            rr[1:] = np.maximum(rr[1:], rr[1:] + .5 * (v - rr)[1:])
        H = relevo(g[None], us[:, None])
        T = np.stack([d[None, :, 0] * rr, CY + d[None, :, 1] * rr, T[..., 2]], -1)
        N = self._normais(T)
        amp = (.0125 if not leve else .0110) * liso(.05, .55, us)[:, None]
        T = T + N * (amp * (H + .42))[..., None]
        if not leve:                                         # o lado esquerdo monta no direito, 5 mm, até ao bico
            k = np.interp((g + 180) % 360 - 180, [-6, 4.0, 5.1, 30], [.0052, .0052, 0, 0])
            T = T + N * (k * liso(.0, .12, us)[:, None])[..., None] * 1.0
        self.P, self.H, self.n, self.m = T, H, n, m
        self._pontas(p, up)

    def _fio(self, a, n0, folga):
        """Do pescoço à barra, esticado por cima do que houver, e a prumo depois do ponto mais saído: (r, z)."""
        t = np.radians(a)
        d = (np.sin(t), -np.cos(t), 0)
        zb = float(barra(a))
        P = []
        for z in np.linspace(zb + .002, n0[1] - .012, 30):
            r = M.mais_longe(self.cima, (0, CY, z), d, .5)
            if np.isfinite(r):
                P.append((r + folga, z))
        for r in np.arange(n0[0] + .006, .25, .008):
            h = self.cima.ray_cast(Vector((d[0] * r, CY + d[1] * r, n0[1] + .05)), Vector((0, 0, -1)), .25)
            if h[0] is not None and h[0].z > zb:
                P.append((r + folga * .3, h[0].z + folga))
        P = np.array(P)
        P = P[P[:, 1] < n0[1] + .010]
        rm = max(P[:, 0].max(), n0[0] + .02) + .004
        P = np.vstack([P, n0, [rm, zb]])
        V = np.vstack([P, [[0, n0[1]], [0, zb]]])
        v = V[ConvexHull(V).vertices]
        v = v[v[:, 0] > 1e-6]
        v = v[np.argsort(-v[:, 1] + 1e-3 * v[:, 0])]
        i = int(np.argmin(np.linalg.norm(v - n0, axis=1)))
        v = v[i:]                                            # começa sempre na tira da gola, mesmo onde o ombro sobe acima dela
        return np.vstack([n0, v[v[:, 0] > n0[0] + .004]])

    def _normais(self, T):
        a = np.roll(T, -1, 1) - np.roll(T, 1, 1)
        b = np.gradient(T, axis=0)
        N = unit(np.cross(b, a))
        ce = T - np.array([0, CY, 1.10])
        return N * np.sign((N * ce).sum(-1, keepdims=True) + 1e-9)

    def _pontas(self, p, up):
        """Cada ponta: cai a prumo do ponto mais saído das costas e da saia, afina de 144 para 35 e leva uma dobra a todo o comprimento."""
        leve = self.leve
        v = np.array([.07, .16, .27, .39, .52, .65, .77, .89, 1.]) if not leve else np.array([.16, .40, .70, 1.])
        self.pt = {}
        for lado, js in (("E", self.jE), ("D", self.jD)):
            s = 1 if lado == "E" else -1
            # nas duas, a ordem das colunas é a do leque; u: -1 junto ao meio, +1 do lado de fora
            u = np.sort(up)[::-1] if s > 0 else np.sort(up)
            P0 = self.P[-1, js]
            x0, z0 = abs(P0[:, 0]), P0[:, 2]
            Q = np.zeros((len(v), len(js), 3))
            for j in range(len(js)):
                xf = X_FIM + u[j] * LARG_FIM / 2
                x = xf + (x0[j] - xf) * (1 - v ** .72)
                z = z0[j] + (Z_FIM + .006 * u[j] - z0[j]) * v
                y = np.zeros(len(v))
                for i in range(len(v)):
                    h = [self.tronco.ray_cast(Vector((s * (x[i] + dx), .5, z[i] + dz)), Vector((0, -1, 0)), .6)[0] for dx in (-.012, 0, .012) for dz in (-.02, .0, .02)]
                    y[i] = max([q.y for q in h if q is not None], default=-9) + (.0125 if leve else .0095)
                y = np.maximum.accumulate(np.r_[P0[j, 1] - .02, y])[1:]
                Q[:, j] = np.c_[s * x, y, z]
            Y = Q[..., 1]
            Y[:] = np.maximum(Y, .75 * Y.max(1, keepdims=True) + .25 * Y)       # o pano não segue as pregas da saia
            liga = np.r_[P0[None, :, 1], Y]
            for _ in range(4):                               # sem degrau na raiz
                liga[1:-1] = np.maximum(liga[1:-1], .5 * (liga[:-2] + liga[2:]))
            Y[:] = liga[1:]
            tel = np.cos(np.pi * u / 2) ** 1.3               # a dobra ao comprido, como uma telha
            fundo = np.interp(v, [0, .2, .7, 1], [.010, .017, .015, .010])
            Q[..., 1] += fundo[:, None] * tel
            self.pt[lado] = dict(P=Q, H=np.tile(tel * 1.25 - .60, (len(v), 1)), v=v, u=u, js=js)

    # ---- pesos ----------------------------------------------------------------
    def pesos(self, V, g, u):
        """`V` na pose dos braços caídos: os pesos da pele que está por baixo (ombro e braço levam o pano que lhes assenta em cima), alisados na
        grade; o meio das costas, onde o canudo assenta, só `Spine2`."""
        c = self.c
        a = c.alta
        bom = a.W[:, [c.i(k) for k in ("Head", "Hips")] + [c.i(s + k) for s in C.LADOS for k in ("Hand", "UpLeg", "Leg")]].sum(1) < .05
        bom &= a.W.max(1) > 0
        kd = cKDTree(self.ps0.malha(a)[bom])
        d, i = kd.query(V, 70)
        w = np.exp(-((d - d[:, :1]) / .016) ** 2)
        W = np.einsum("nk,nkb->nb", w / w.sum(1, keepdims=True), a.W[bom][i])
        for s in C.LADOS:                                    # o antebraço e a mão não puxam a capinha
            for k in [x for x in range(len(c.ossos)) if c.ossos[x].startswith("mixamorig:" + s + "Hand")] + [c.i(s + "ForeArm")]:
                W[:, c.i(s + "Arm")] += W[:, k]
                W[:, k] = 0
        W /= W.sum(1, keepdims=True)
        n, m = self.n, self.m
        G = W.reshape(n, m, -1)
        for _ in range(1 if self.leve else 5):
            q = np.pad(G, ((1, 1), (0, 0), (0, 0)), mode="edge")
            G = .4 * G + .3 * .5 * (q[2:] + q[:-2]) + .3 * .5 * (np.roll(G, 1, 1) + np.roll(G, -1, 1))
        W = G.reshape(len(V), -1)
        at = np.abs((g + 180) % 360 - 180)
        k = (liso(118, 150, at) * liso(.1, .5, u))[:, None]
        return W * (1 - k) + c.w(len(V), Spine2=1) * k

    def pesos_ponta(self, V, lado, base, canudo):
        """Da raiz (Spine2) ao primeiro osso logo que sai de debaixo do canudo; o segundo pega a meio."""
        c = self.c
        a, b = canudo["eixo"]
        x, z = V[:, 0], V[:, 2]
        ze = a[2] + (x - a[0]) * (b[2] - a[2]) / (b[0] - a[0]) - canudo["R"] / abs(unit(b - a)[0])        # beira de baixo do canudo, a prumo
        z1 = PE.PIVO[f"sec_ponta_{lado}1"][2]
        zt = np.minimum(z1 + .035, ze + .004) if lado == "D" else np.full(len(V), z1 + .035)
        t = liso(zt, zt - .085, z)
        z2 = PE.PIVO[f"sec_ponta_{lado}2"][2]
        t2 = liso(z2 + .060, z2 - .060, z)
        return base * (1 - t)[:, None] + c.w(len(V), **{f"sec_ponta_{lado}1": t * (1 - t2), f"sec_ponta_{lado}2": t * t2})

    # ---- malhas ---------------------------------------------------------------
    def malhas(self, co, canudo, gola):
        """capinha (frente), beirada (parede), avesso; tudo já na T-pose. Guarda a folha para a pintura."""
        c, n, m, leve = self.c, self.n, self.m, self.leve
        nv = len(self.pt["E"]["v"])
        G = np.full((n + nv, m, 3), np.nan)
        H = np.zeros((n + nv, m))
        G[:n], H[:n] = self.P, self.H
        gu = np.tile(self.us[:, None], (1, m))
        W = np.zeros((n + nv, m, len(c.ossos)))
        gg = np.tile(self.g, (n, 1))
        W[:n] = self.pesos(self.P.reshape(-1, 3), gg.ravel(), gu.ravel()).reshape(n, m, -1)
        Gw = PE.peso_gola(c, gola)                           # a raiz anda com a gola
        k = liso(.22, .0, self.us)[:, None, None]
        Wg = np.stack([np.interp(np.radians(self.g), gola.th, w, period=2 * np.pi) for w in Gw.T], 1)
        W[:n] = W[:n] * (1 - k) + Wg[None] * k
        fora = np.zeros((n + nv, m))                         # 0 no pescoço, 1 na barra, 1 a 2 ao longo da ponta
        fora[:n] = gu
        lat = np.zeros((n + nv, m))
        for l_, q in self.pt.items():
            js = q["js"]
            G[n:, js], H[n:, js], fora[n:, js], lat[n:, js] = q["P"], q["H"], 1 + q["v"][:, None], q["u"][None]
            lat[n - 1, js] = q["u"]
            V = q["P"].reshape(-1, 3)
            b = c.w(len(V), Spine2=1)
            W[n:, js] = self.pesos_ponta(V, l_, b, canudo).reshape(nv, len(js), -1)
            H[n - 1, js] = .5 * (H[n - 1, js] + H[n, js])
        F = np.zeros((n + nv - 1, m), bool)
        F[:n - 1] = True
        for q in self.pt.values():
            F[n - 1:, q["js"][:-1]] = True
        W[W.sum(-1) < 1e-6] = c.w(1, Spine2=1)[0]            # os cantos da grade que nenhuma face usa
        Wf = MO.limitar(W.reshape(-1, W.shape[-1]))
        X = np.nan_to_num(G).reshape(-1, 3)
        g0 = M.grade(np.nan_to_num(G), "capinha", R._cor_prega(np.clip(H, -1, 1), co), fechada=True, nome="capinha")
        sel = F.ravel()
        ilha = np.where(np.arange(len(g0.F)) // m >= n - 1, 1 + (np.arange(len(g0.F)) % m >= self.jD[0]), 0)
        so = M.Malha(g0.V, g0.F[sel], g0.UV[sel], "capinha", g0.cor, Wf, ilha[sel], "capinha")
        nn = np.cross(so.V[so.F[:, 1]] - so.V[so.F[:, 0]], so.V[so.F[:, 2]] - so.V[so.F[:, 0]])
        if (nn * (so.centros() - [0, CY, 1.10])).sum() < 0:
            so.inverter()
        N = so.normais()
        D = self.ps0.deltas()
        esp = ESP if not leve else .0050
        # avesso: as pontas inteiras e, na cheia, as fileiras de baixo do leque
        li = np.zeros((n + nv - 1, m), bool)
        li[(n - 1 if leve else n - 5):] = True
        iv = (F & li).ravel()
        av = M.Malha(X - N * esp, g0.F[iv], g0.UV[iv], "capinha__avesso", np.tile(co["avesso"], (len(X), 1)) * (.90 + .16 * np.clip(H, -1, 1).ravel()[:, None]), Wf, ilha[iv], "capinha_avesso")
        if (np.cross(av.V[av.F[:, 1]] - av.V[av.F[:, 0]], av.V[av.F[:, 2]] - av.V[av.F[:, 0]]) * N[av.F[:, 0]]).sum() > 0:
            av.inverter()
        av.UV[..., 0] *= -1
        ps = []
        for k in M.contornos(so):
            k = np.array(k)
            if (k < m).all():
                continue
            fo = self._para_fora(so, k)
            Q = np.array([X[k], X[k] - N[k] * (esp + .0004) + fo * .0008])
            cc = np.array([1.06, .74])[:, None, None] * np.ones((2, len(k), 1)) * co["crista"]
            w = M.grade(Q, "capinha", np.clip(cc, 0, 1), fechada=True, nome="capinha_beira")
            if (np.cross(w.V[w.F[:, 1]] - w.V[w.F[:, 0]], w.V[w.F[:, 2]] - w.V[w.F[:, 0]]) * fo[: len(w.F)]).sum() < 0:
                w.inverter()
            w.W = np.tile(Wf[k], (2, 1))
            ps.append(w)
        be = M.juntar(ps, "capinha_beira")
        self.pose_so = so.copia()                            # na pose dos braços caídos: é aí que o canudo e a correia assentam
        o = {"capinha": so, "capinha_beira": be, "capinha_avesso": av}
        for x in o.values():
            x.V = C.desfazer(x.V, x.W, D)
        us = np.unique(so.F)                                 # sem os vértices que nenhuma face usa
        so_, av_ = so.filtra(np.ones(len(so.F), bool)), av.filtra(np.ones(len(av.F), bool))
        so_.angulo, av_.angulo, be.angulo = 80., 80., 40.
        o["capinha"], o["capinha_avesso"] = so_, av_
        self.kd_V = so.V[us]
        self.kd_c = np.c_[H.ravel(), fora.ravel(), lat.ravel(), np.tile(np.sin(np.radians(self.g)), n + nv), np.tile(np.cos(np.radians(self.g)), n + nv)][us]
        self._densa(so, us, H, fora, lat, n + nv, m)
        so_.tinta = self._tinta(co)
        o.update(self._nos(co, D))
        o["alfinete"] = self._alfinete(gola)
        return o

    def _densa(self, so, us, H, fora, lat, nl, m):
        """Cada face cortada em 6 × 6, com a prega e o lugar no pano: é o que a pintura consulta por texel."""
        F = so.F
        a = np.linspace(0, 1, 7)
        A_, B_ = (x.ravel() for x in np.meshgrid(a, a))
        w = np.stack([(1 - A_) * (1 - B_), A_ * (1 - B_), A_ * B_, (1 - A_) * B_], 1)
        P = np.einsum("kq,fqd->fkd", w, so.V[F]).reshape(-1, 3)
        c = np.c_[H.ravel(), fora.ravel(), lat.ravel(), np.tile(np.sin(np.radians(self.g)), nl), np.tile(np.cos(np.radians(self.g)), nl)]
        self.kd, self.kc = cKDTree(P), np.einsum("kq,fqd->fkd", w, c[F]).reshape(-1, c.shape[1])

    def _para_fora(self, m, c):
        """Direção para fora da beirada, em cada ponto do contorno."""
        s = {int(i): k for k, i in enumerate(c)}
        d, q = np.zeros((len(c), 3)), np.zeros(len(c))
        for f in m.F:
            i_ = [i for i in f if i >= 0]
            ce = m.V[i_].mean(0)
            for i in i_:
                if int(i) in s:
                    d[s[int(i)]] += ce
                    q[s[int(i)]] += 1
        return unit(m.V[c] - d / np.maximum(q, 1)[:, None])

    def lugar(self, P):
        d, i = self.kd.query(P, k=4)
        w = 1 / np.maximum(d, 1e-5) ** 2
        w /= w.sum(1, keepdims=True)
        h, f, l_, s, k = np.einsum("nk,nkd->nd", w, self.kc[i]).T
        return h, f, l_, np.degrees(np.arctan2(s, k))

    def _tinta(self, co):
        pal = self.c.design["cores_pintadas"]["capinha"]
        des, po = lin(pal["desbotado"]), lin(pal["po"])
        r1, r2 = M.Ruido(31, .060, 3), M.Ruido(32, .018, 2)
        leve = self.leve

        def tinta(P, _c):
            h, f, l_, g = self.lugar(P)
            fino = relevo(g, np.minimum(f, 1))
            h = np.where(f < 1, .35 * h + .65 * fino, h)
            t = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
            cor = R._cor_prega(np.clip(h * 1.25, -1, 1), co)
            cor = cor * (1 - .30 * np.clip(-h - .15, 0, 1))[:, None]      # o fundo da dobra bem mais escuro: é o que tira o ar de plástico
            n1, n2 = r1(P), r2(P)
            cor = M.mistura(cor, t(des), np.clip(liso(.50, .22, f) * liso(.04, .14, f) * (.62 + .25 * n1), 0, 1))      # ombros desbotados
            cor = M.mistura(cor, t(po), np.clip(liso(1.15, 1.80, f) * (.50 + .14 * n1 + .08 * n2), 0, .85))      # pó nas pontas
            cor = M.mistura(cor, t(po), np.clip(liso(.86, 1.0, f) * (f <= 1.001) * (.20 + .3 * n1), 0, .4))
            lado = np.abs(g)
            junta = np.exp(-((g - 6.2) / (3.2 - 1.9 * np.minimum(f, 1))) ** 2) * (f < 1.001) * liso(.02, .10, f)      # sombra do pano que monta
            cor = cor * (1 - .42 * junta)[:, None]
            be = np.maximum(np.exp(-((f - .925) / .006) ** 2) * (lado < 122), np.exp(-((np.abs(l_) - .80) / .035) ** 2) * (f > 1.03))
            cor = cor * (1 - .28 * be)[:, None]              # pesponto da beira virada
            cor = M.mistura(cor, t(co["crista"] * 1.06), .35 * liso(.955, .985, f) * (f <= 1.001) * (lado < 122))
            return cor * (1 + .05 * n2)[:, None], .0036 * np.clip(h, -1, 1) * (1.2 if leve else .8) - .0010 * be - .0018 * junta + .0005 * n2
        return tinta

    def _nos(self, co, D):
        """O pano da ponta atado em si: nó de 32 e a sobra em leque. É o peso que a faz voar e voltar."""
        c, leve = self.c, self.leve
        ms = []
        for l_, q in self.pt.items():
            b = q["P"][-1]
            ce = b.mean(0)
            p = np.array([ce[0], ce[1] + .002, Z_NO + .004])
            k = 6 if leve else 8
            a = np.linspace(0, 2 * np.pi, k, endpoint=False)
            pf = [(.026, .0085), (.012, .0155), (-.004, .0165), (-.017, .0085), (-.030, .0110), (-.047, .0150), (-.044, .0002)] if not leve else [(.026, .010), (.004, .0180), (-.017, .0085), (-.046, .0140), (-.043, .0002)]
            on = np.array([[1 + (.10 if z > -.02 else .22) * np.cos(3 * x + z * 90) for x in a] for z, _ in pf])
            G = np.array([np.c_[p[0] + np.cos(a) * r * 1.08 * o, p[1] + np.sin(a) * r * .88 * o, np.full(k, p[2] + z)] for (z, r), o in zip(pf, on)])
            to = np.array([.62, .95, 1.05, .55, .92, 1.05, .5] if not leve else [.62, 1.02, .55, 1., .5])
            g = M.grade(G, "capinha", np.clip(to[:, None, None] * np.ones((len(pf), k, 1)) * (co["base"] * .55 + lin(c.design["cores_pintadas"]["capinha"]["po"]) * .45), 0, 1), fechada=True, nome="capinha_no")
            if (np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]]) * (g.centros() - p) * [1, 1, 0]).sum() < 0:
                g.inverter()
            g.W = c.w(len(g.V), **{f"sec_ponta_{l_}2": 1})
            ms.append(g)
        m = M.juntar(ms, "capinha_nos")
        m.V = C.desfazer(m.V, m.W, D)
        m.angulo = 55.
        return {"capinha_nos": m}

    def _alfinete(self, gola):
        """Alfinete de pau que fecha a capinha no pescoço, de través."""
        i = 2
        j = 0
        p = self.pose_so.V[i * self.m + j]
        n = unit(np.array([[0, -1., .55]]))[0]
        d = unit(np.array([[1., .0, .42]]))[0]
        d = unit((d - n * (d @ n))[None])[0]
        a = np.linspace(0, 2 * np.pi, 4 if self.leve else 5, endpoint=False)
        e1, e2 = n, np.cross(d, n)
        G = np.array([p + n * .0030 + d * s + (e1 * np.cos(a)[:, None] + e2 * np.sin(a)[:, None]) * r for s, r in ((-.0290, .0006), (-.024, .0026), (.020, .0032), (.026, .0048), (.029, .0010))])
        m = M.grade(G, "cana", lin(self.c.design["cores_pintadas"]["cana"]["vale"]), fechada=True, nome="alfinete")
        if M.volume(m) < 0:
            m.inverter()
        m.W = np.tile(self.pose_so.W[i * self.m + j], (len(m.V), 1))
        m.V = C.desfazer(m.V, m.W, self.ps0.deltas())
        return m


# ==========================================================================
# Canudo e correia
# ==========================================================================
def assento_do_canudo(cap, p):
    """Encosta o canudo às costas: o y de cada ponta sai do pano que há por baixo, não do design (que o estimava 70 mais atrás)."""
    xb, xc = np.array(PR.BAIXO) / 1000, np.array(PR.CIMA) / 1000
    R_ = PR.CANA_R / 1000 + .0012
    so = [M.Malha(cap.P.reshape(-1, 3), M.grade(cap.P, "?", fechada=True).F, sup="?")] + [M.grade(np.concatenate([cap.P[-1:, q["js"]], q["P"]]), "?") for q in cap.pt.values()]
    b = M.juntar(so + [M.Malha(p[k].V, p[k].F, sup="?") for k in ("saia_corpo", "saia_cintura", "cinta", "saia")]).bvh()
    ts = np.linspace(.0, .92, 40)
    ys = []
    for t in ts:
        q = xb + (xc - xb) * t
        y = .30
        while y > .02:
            h = b.find_nearest(Vector((q[0], y, q[2])))
            if h[3] < R_:
                break
            y -= max(.001, (h[3] - R_) * .7)
        ys.append(y)
    ys = np.array(ys)
    melhor = None                                            # a reta mais baixa que fica por cima de todos
    for y0 in np.arange(.05, .24, .001):
        k = ts > .02
        y1 = y0 + np.max((ys[k] - y0) / ts[k])
        if y0 < ys[0] - 1e-6:
            continue
        cst = y0 + y1 + 2 * abs(y1 - y0)
        if melhor is None or cst < melhor[0]:
            melhor = (cst, y0, y1)
    _, y0, y1 = melhor
    a, d = np.array([xb[0], y0, xb[2]]), np.array([xc[0], y1, xc[2]])
    print("canudo: y", round(y0 * 1000), "em baixo,", round(y1 * 1000), "em cima", flush=True)
    return dict(eixo=(a, d), R=PR.CANA_R / 1000)


def canudo(c, versao, ca):
    a, b = ca["eixo"]
    return MO.de_prop(PR.canudo(versao), c, "Spine2", np.array(PR.matriz_canudo(tuple(a * 1000), tuple(b * 1000))), PR.pintor_canudo)


def correia(c, versao, cap, p, ca):
    """Fita de 24 do canudo, por cima do ombro esquerdo e do peito, à cintura direita, e de volta ao canudo. Anda com o pano em que assenta."""
    leve = versao == "leve"
    a, b = ca["eixo"]
    ax = lambda t: a + (b - a) * t  # noqa: E731
    # a capinha acaba no ar, à frente da cintura: daí para baixo a correia vai esticada até à cinta, por cima de uma rampa que só serve de assento
    P0 = cap.P[-1]
    th = np.radians(cap.g)
    baixo = M.juntar([M.Malha(cap.ps0.malha(p[k]), p[k].F, sup="?", W=p[k].W) for k in ("saia_corpo", "saia_cintura", "cinta")])
    bb = baixo.bvh()
    zb = np.maximum(P0[:, 2] - .070, PE.ZC + .014)
    rb = np.array([M.mais_longe(bb, (0, CY, z), (np.sin(t), -np.cos(t), 0), .5) for t, z in zip(th, zb)])
    rb = np.where(np.isfinite(rb), rb, np.nanmedian(rb))
    P1 = np.c_[np.sin(th) * rb, CY - np.cos(th) * rb, zb]
    rampa = M.grade(np.array([P0, P0 * .5 + P1 * .5, P1]), "?", fechada=True)
    kb = cKDTree(baixo.V)
    rampa.W = np.tile(cap.pose_so.W.reshape(-1, len(c.ossos))[(cap.n - 1) * cap.m:cap.n * cap.m], (3, 1))
    Wb = baixo.W[kb.query(rampa.V)[1]]
    q = np.repeat([0, .6, 1.], cap.m)[:, None]
    rampa.W = rampa.W * (1 - q) + Wb * q
    nn = np.cross(rampa.V[rampa.F[:, 1]] - rampa.V[rampa.F[:, 0]], rampa.V[rampa.F[:, 2]] - rampa.V[rampa.F[:, 0]])
    if (nn * (rampa.centros() - [0, CY, 1.0]) * [1, 1, 0]).sum() < 0:
        rampa.inverter()
    ce = baixo.centros()
    fora_ = ce[:, 2] < np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - CY)), th if th[-1] <= np.pi else np.where(th > np.pi, th - 2 * np.pi, th), zb, period=2 * np.pi) + .012
    so = cap.pose_so
    leque = so.filtra(so.F.max(1) < cap.n * cap.m)
    pano = M.juntar([M.Malha(m.V, m.F, sup="?", W=m.W) for m in (leque, rampa, baixo.filtra(fora_))])
    bv = pano.bvh()
    ini, fim = ax(.70) + [.004, -.020, .034], ax(.10) + [-.018, -.026, -.020]
    guia = [ini, (.112, .030, 1.330), (.098, -.030, 1.320), (.078, -.090, 1.270), (.046, -.135, 1.190), (.004, -.160, 1.115), (-.050, -.155, 1.055), (-.098, -.110, 1.010), (-.126, -.050, .990), (-.130, .010, .985), fim]
    n = 12 if leve else 27
    # projeta os pontos-guia de fora para dentro, para nenhum nascer dentro do pano
    for i in range(3, len(guia) - 1):
        g_ = np.array(guia[i])
        d = unit(((g_ - [0, CY, g_[2]]) * [1, 1, 0])[None])[0]
        r = M.mais_longe(bv, (0, CY, g_[2]), d, .5)
        if np.isfinite(r):
            guia[i] = np.array([0, CY, g_[2]]) + d * (r + .004)
    Q, N = AE.assentar(guia, bv, .0040 if leve else .0024, n, voltas=9, puxa=.30)
    Q[0], Q[-1] = ini, fim
    kd = cKDTree(Q)
    normal = lambda q: tuple(N[kd.query(np.array(q) / 1000)[1]])  # noqa: E731
    ob = PR.correia(versao, caminho=[tuple(x * 1000) for x in Q], normal=normal)
    m = MO.de_prop(ob, c, None, np.eye(4), PR.pintor_correia, nome="correia")
    ce = m.centros()
    nn = np.cross(m.V[m.F[:, 1]] - m.V[m.F[:, 0]], m.V[m.F[:, 2]] - m.V[m.F[:, 0]])
    topo = m.prop["zona"] == PR.ZONAS["correia"]
    if (nn[topo] * N[kd.query(ce[topo])[1]]).sum() < 0:      # a face sai virada para dentro: vira-se aqui, com os dados do prop
        q4 = (m.F[:, 3] >= 0)
        o4 = np.where(q4[:, None], [[0, 3, 2, 1]], [[0, 2, 1, 3]])
        m.F, m.UV = np.take_along_axis(m.F, o4, 1), np.take_along_axis(m.UV, o4[..., None], 1)
        for k in ("nrm", "Nc", "loc", "rel"):
            m.prop[k] = np.take_along_axis(m.prop[k], o4[..., None], 1)
    livre = kd.query(m.V)[1]
    soltos = (livre >= 1) & (livre <= n - 2)
    V0 = m.V.copy()
    sobra = _por_fora(m, bv, .0026 if leve else .0012, soltos)
    print("correia: ficam", sobra, "mm; subiu até", round(float(np.linalg.norm(m.V - V0, axis=1).max()) * 1000, 1), "mm", flush=True)
    T = pano.tris()[0]
    W = np.zeros((len(m.V), len(c.ossos)))
    for i, v in enumerate(m.V):
        q, _, t, _ = bv.find_nearest(Vector(v))
        W[i] = M._bary(np.array(q), *pano.V[T[t]]) @ pano.W[T[t]]
    s2 = c.w(len(m.V), Spine2=1)
    k = np.maximum(liso(Q[0][1] - .055, Q[0][1] - .010, m.V[:, 1]) * (m.V[:, 0] > 0), liso(.020, .070, m.V[:, 1]) * (m.V[:, 0] < 0))[:, None]
    m.W = MO.limitar(W * (1 - k) + s2 * k)
    m.V = C.desfazer(m.V, m.W, cap.ps0.deltas())
    _normais_do_prop(m)
    c.linha_correia = Q
    return m


def _por_fora(m, bvh, folga, livres, voltas=14):
    """Cada face da tira passa por fora do pano, também no meio dela. Devolve o que ainda enterra (mm)."""
    F = np.where(m.F >= 0, m.F, m.F[:, 2:3])[m.prop["zona"] == PR.ZONAS["correia"]]
    B = np.array([[(1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b] for a in (0, .25, .5, .75, 1) for b in (0, .5, 1)])
    _, junto = np.unique(np.round(m.V, 5), axis=0, return_inverse=True)
    junto = junto.ravel()
    pior = 0.
    for _ in range(voltas):
        falta, dire, pior = np.zeros(junto.max() + 1), np.zeros((junto.max() + 1, 3)), 0.
        for f, P in zip(F, m.V[F]):
            for w, x in zip(B, B @ P):
                h, n, d = M.perto(bvh, x)
                if d < folga and np.linalg.norm(x - h) < .030:
                    pior = max(pior, folga - d)
                    for j in range(4):
                        if w[j] > .2 and folga - d > falta[junto[f[j]]]:
                            falta[junto[f[j]]], dire[junto[f[j]]] = folga - d, n
        if pior < .0004:
            break
        m.V += (dire * falta[:, None])[junto] * .8 * livres[:, None]
    return round(max(pior - folga, 0) * 1000, 1)


def _normais_do_prop(m):
    """Refaz a normal de cada canto depois de mexer nos vértices: lisa dentro de cada zona, viva entre zonas."""
    F = np.where(m.F >= 0, m.F, m.F[:, 2:3])
    P = m.V[F]
    n = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1])
    _, junto = np.unique(np.round(m.V, 5), axis=0, return_inverse=True)
    k = junto.ravel()[F] * 100 + m.prop["zona"][:, None]
    _, k = np.unique(k, return_inverse=True)
    k = k.reshape(F.shape)
    S = np.zeros((k.max() + 1, 3))
    for j in range(4):
        np.add.at(S, k[:, j], n)
    N = unit(S)[k]
    ruim = (N * unit(n)[:, None]).sum(-1) < .5
    m.prop["Nc"] = m.prop["nrm"] = np.where(ruim[..., None], unit(n)[:, None], N)


def afundar(cap, tira, malhas, folga=.0012):
    """O pano que ainda espreita através da correia entra para debaixo dela (na T-pose, vértice a vértice)."""
    F = np.where(tira.F >= 0, tira.F, tira.F[:, 2:3])[tira.prop["zona"] == PR.ZONAS["correia"]]
    b = M.Malha(tira.V, F, sup="?").bvh()
    n_ = 0
    for m in malhas:
        for i, v in enumerate(m.V):
            h, n, d = M.perto(b, v)
            if -.006 < d + folga < .012 and np.linalg.norm(v - h - n * d) < .002:
                m.V[i] = v - n * (d + folga)
                n_ += 1
    return n_


# ==========================================================================
# Trança
# ==========================================================================
def tranca(c, leve, cap, ca, cabelo):
    """Três madeixas da nuca (z 1350) a z 900, 44 a 24 de largo, por cima da capinha e do canudo; daí para baixo cai a prumo. Na leve, um tubo ondulado."""
    p = c.paleta["cabelo"]
    b, pt, ra = (lin(p[k]) for k in ("base", "ponta", "raiz"))
    a_, b_ = ca["eixo"]
    G = M.grade(cap.P, "?", fechada=True)
    tubo = R.tubo(np.array([a_ + (b_ - a_) * t for t in np.linspace(1, 0, 8)]), ca["R"] + .003, "?", (0, 0, 0), 12)
    cv = M.juntar([M.Malha(G.V, G.F, sup="?"), M.Malha(tubo.V, tubo.F, sup="?")]).bvh()
    n = 12 if leve else 37
    t = np.linspace(0, 1, n)
    zr, zf = 1.412, .930
    z = zr + (zf - zr) * t
    larg = np.interp(t, [0, .09, .16, .9, 1], [.040, .046, .044, .029, .025]) * (1.08 if leve else 1)
    esp = larg * .38
    h0 = cabelo.bvh().ray_cast(Vector((0, .30, zr)), Vector((0, -1, 0)), .5)[0]
    y0 = (h0.y if h0 is not None else .030) - .009
    y = np.full(n, y0)
    for i in range(n):
        h = [cv.ray_cast(Vector((x, .40, z[i] + dz)), Vector((0, -1, 0)), .6)[0] for x in (-.018, 0, .018) for dz in (-.008, .008)]
        h = [q.y for q in h if q is not None]
        y[i] = max(h) + esp[i] * (1.05 if leve else 1.) + .0045 if h and z[i] < 1.335 else y0
    y = np.maximum.accumulate(y)
    for _ in range(3):
        y[2:-1] = np.maximum(y[2:-1], (y[1:-2] + y[3:]) / 2)
    eixo = np.c_[.004 * np.sin(5 * t), y, z]
    li = lin(c.paleta["linho"]["base"])
    if leve:
        T = unit(np.gradient(eixo, axis=0))
        N = np.cross(T, [1., 0, 0])
        N = unit(N * np.sign(N[:, 1:2]))
        eixo[1:-1, 0] += .006 * (-1.) ** np.arange(n - 2)
        a = np.linspace(0, 2 * np.pi, 5, endpoint=False) + .3
        P_ = eixo[:, None] + np.array([1., 0, 0])[None, None] * (np.cos(a)[None] * larg[:, None] * .50)[..., None] + N[:, None] * (np.sin(a)[None] * esp[:, None] * .95)[..., None]
        ms = [M.grade(P_, "cabelo", b, fechada=True, nome="tranca")]
        if (np.cross(ms[0].V[ms[0].F[:, 1]] - ms[0].V[ms[0].F[:, 0]], ms[0].V[ms[0].F[:, 2]] - ms[0].V[ms[0].F[:, 0]]) * (ms[0].centros() - np.repeat(eixo[:-1], 5, 0))).sum() < 0:
            ms[0].inverter()
    else:
        ms = []
        for q in range(3):
            f = 2 * np.pi * (10 / 3 * t + q / 3)
            Q = eixo + np.c_[np.cos(f) * larg * .27, np.sin(2 * f) * esp * .55, 0 * t]
            T = unit(np.gradient(Q, axis=0))
            N = np.cross(T, [1., 0, 0])
            N = unit(N * np.sign(N[:, 1:2]))
            a = np.linspace(0, 2 * np.pi, 5, endpoint=False) + np.pi / 2
            L = np.cross(N, T)
            P_ = Q[:, None] + L[:, None] * (np.cos(a)[None] * larg[:, None] * .29)[..., None] + N[:, None] * (np.sin(a)[None] * esp[:, None] * .62)[..., None]
            g = M.grade(P_, "cabelo", b, fechada=True, nome="tranca")
            if (np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]]) * (g.centros() - np.repeat(Q[:-1], 5, 0))).sum() < 0:
                g.inverter()
            ms.append(g)
    k = 5 if leve else 7
    x = np.linspace(0, 2 * np.pi, k, endpoint=False)
    tufo = M.grade(np.array([[eixo[-1] + [np.cos(q) * r_, np.sin(q) * r_ * .7, dz] for q in x] for r_, dz in ((.0095, .006), (.0125, -.010), (.0085, -.028), (.0008, -.044))]), "cabelo", pt * .85, fechada=True, nome="tranca")
    if (tufo.normais() * (tufo.V - eixo[-1]) * [1, 1, 0]).sum() < 0:
        tufo.inverter()
    # o fio claro que ata a ponta: 30 de voltas. Superfície só dele, para o jogo o tingir
    pf = [(.030, .0126), (.026, .0142), (.015, .0136), (.004, .0142), (0, .0122)] if not leve else [(.031, .0135), (.015, .0165), (-.001, .0130)]
    G_ = np.array([np.c_[eixo[-1][0] + np.cos(x) * r, np.interp(-(eixo[-1][2] + dz), -eixo[:, 2], eixo[:, 1]) + np.sin(x) * r * .82, np.full(k, eixo[-1][2] + dz)] for dz, r in pf])
    fio = M.grade(G_, "linho__fio", li, fechada=True, nome="tranca_fio")
    if (fio.normais() * (fio.V - [eixo[-1][0], eixo[-1][1], 0]) * [1, 1, 0]).sum() < 0:
        fio.inverter()
    f3 = 2 * np.pi * 10 / 3

    def tinta(P, _c):
        """As madeixas em espinha, a sombra onde se cruzam e os fios ao longo de cada uma."""
        z_ = P[:, 2]
        u = np.interp(-z_, -eixo[:, 2], t)
        w = np.interp(u, t, larg)
        s = (P[:, 0] - np.interp(u, t, eixo[:, 0] * (0 if leve else 1))) / w
        fi = np.sin(s * 34 + z_ * 210 * np.sign(s + 1e-9))
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(pt, (len(P), 1)), .55 * u)
        e = np.cos(f3 * 1.5 * u * 2 + np.abs(s) * 5.2)       # espinha
        cor = cor * (1 - (.50 if leve else .30) * liso(.1, .95, e))[:, None]
        cor = M.mistura(cor, np.tile(ra, (len(P), 1)), .38 * (.5 - .5 * fi))
        return M.mistura(cor, np.tile(pt, (len(P), 1)), .28 * (fi > .75)), .0006 * fi - (.0022 if leve else .0008) * liso(.1, .95, e)

    def tinta_f(P, _c):
        q = .5 + .5 * np.sin(P[:, 2] / .0042 * 2 * np.pi + P[:, 0] * 90)
        return np.tile(li, (len(P), 1)) * (.62 + .42 * q)[:, None], .0010 * q
    o = {"tranca": M.juntar(ms + [tufo], "tranca"), "tranca_fio": fio}
    o["tranca"].tinta, fio.tinta = tinta, tinta_f
    z1, z2 = PE.PIVO["sec_tranca_1"][2], PE.PIVO["sec_tranca_2"][2]
    for m in o.values():
        he, k2 = liso(z1 - .022, z1 + .012, m.V[:, 2]), liso(z2 + .055, z2 - .055, m.V[:, 2])
        m.W = c.w(len(m.V), Head=he, sec_tranca_1=(1 - he) * (1 - k2), sec_tranca_2=(1 - he) * k2)
        m.angulo = 75.
    c.eixo_tranca = eixo
    return o

