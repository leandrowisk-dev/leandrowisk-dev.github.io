"""O gibão acolchoado do Garcia: uma grade só, em canais costurados de cima a baixo, que sobe do quadril, dá a volta ao ombro e desce
pelas costas sem quebrar a risca. Cada canal é volume a sério na malha cheia (vale, crista, crista) e relevo na leve.

A grade fina (`Tronco`) tem 6 pontos por canal; a malha do jogo escolhe um subconjunto dela, por isso a tinta, que lê a grade fina,
acerta sempre com o vale. Medidas em metros."""
import numpy as np
from scipy.spatial import cKDTree

from comum import avental as AE, bocas as BO, corpo as C, malha as M, roupa as R
from comum.malha import liso, unit

CY = -.030                                   # eixo do tronco
NC, KD = 28, 6                               # canais em toda a volta, pontos por canal na grade fina
N, MEIO = NC * KD, NC * KD // 2
Z_A, Z_B, Z_F = 1.300, .640, .900            # base da cava, barra, alto da abertura
X_OM, X_PUNHO = .226, .712                   # costura do ombro e boca da manga
NV, H1 = 24, 4                               # linhas finas da folha de cima; a 4ª encosta na cava
J_CAVA, J_GOLA = 5 * KD, 2 * KD              # canais 0 a 5: folha da frente; 0 a 2 morrem na gola
FI = 130.                                    # a cava pega de -130 a +130 graus por cima; o resto é o sovaco
ALM = .0078                                  # altura da almofada
ESP_B = .015                                 # grossura da barra
NM = 12                                      # canais da manga
LEVE = .5                                    # parte das pregas que a malha leve leva; o resto vai no relevo
# pregas da cintura: altura, azimute do meio (0 = frente, 90 = esquerda), meia abertura, inclinação (m em 60 graus), força
PREGAS = ((1.098, 80, 50, .020, 1.0), (1.020, 118, 34, -.016, .55), (1.070, -100, 54, -.018, 1.0), (1.006, -62, 34, .014, .50))


def almofada(f):
    """Perfil do canal: vale fino na costura, almofada cheia no meio. f em canais."""
    return np.abs(np.sin(np.pi * np.asarray(f))) ** .62


def _eq(P, n):
    """n pontos igualmente espaçados ao longo de P (aberta)."""
    return M.reamostrar(P, n=n, fechada=False)


class Tronco:
    def __init__(self, c, gola, faixa=True):
        self.c, self.gola = c, gola
        self.j = c.junta["LeftArm"]
        self._manga()
        self._anel()
        self._folhas()
        self._costas_da_faixa()
        self._altura()

    # ---- manga: raio do braço mais o acolchoado ----
    def _manga(self):
        from scipy.interpolate import RegularGridInterpolator
        self.xs = np.linspace(X_OM - .03, X_PUNHO + .01, 48)
        th, Rr = R.raios_braco(self.c, "Left", self.xs, 48)
        F = np.fft.rfft(Rr, axis=1)
        F[:, 4:] = 0
        Rr = np.fft.irfft(F, 48, axis=1)
        for _ in range(3):
            Rr[1:-1] = .5 * Rr[1:-1] + .25 * (Rr[:-2] + Rr[2:])
        self.rb = RegularGridInterpolator((self.xs, np.r_[th, 2 * np.pi]), np.c_[Rr, Rr[:, :1]], bounds_error=False, fill_value=None)

    def raio_manga(self, x, fi):
        """fi: 0 = para cima, + = para trás (rad)."""
        x, fi = np.broadcast_arrays(np.asarray(x, float), np.asarray(fi, float))
        r = self.rb(np.stack([x, fi % (2 * np.pi)], -1))
        fora = .0205 + .0050 * liso(.27, .36, x) * liso(.50, .42, x) - .0045 * liso(.56, .70, x)
        baixo = (.5 - .5 * np.cos(fi)) ** 2                  # a sobra cai para baixo do braço
        return r + fora + baixo * (.010 * liso(.24, .32, x) * liso(.46, .36, x) + .006 * liso(.47, .53, x) * liso(.66, .58, x))

    def cava(self, fi):
        r = self.raio_manga(np.full(np.shape(fi), X_OM), fi)
        return np.stack([np.full(np.shape(fi), X_OM), self.j[1] + r * np.sin(fi), self.j[2] + r * np.cos(fi)], -1)

    # ---- do sovaco à barra ----
    def _anel(self):
        rb = self.corpo_r = AE.Anel(self.c.parte("tronco_pernas"), .60, 1.32, CY, nz=48, nt=96)
        self.zs = np.linspace(Z_A, Z_B, 67)

        def raio(a, z):
            zz = [.62, .78, .92, 1.07, 1.20, 1.31]
            la = np.interp(z, zz, [.252, .240, .224, .2050, .2010, .2000])
            fr = np.interp(z, zz, [.186, .178, .168, .160, .156, .150])
            tr = np.interp(z, zz, [.186, .176, .160, .130, .130, .138])
            s, k = np.sin(a), np.cos(a)
            b = np.where(k > 0, fr, tr)
            e = (abs(s / la) ** 2.35 + abs(k / b) ** 2.35) ** (-1 / 2.35)      # quase quadrado: "a estaca"
            c_ = rb(a, np.maximum(z, .70)) + .027 - .010 * liso(.95, .80, z)
            d = np.clip((c_ - e) / .02, -1, 1)
            return np.maximum(e, c_) + .005 * (1 - abs(d)) ** 2
        self.raio = raio
        a = np.linspace(0, np.pi, 361)
        self.R = np.zeros((len(self.zs), N, 3))
        for i, z in enumerate(self.zs):
            r = raio(a, z)
            Q = _eq(np.c_[np.sin(a) * r, CY - np.cos(a) * r, np.full(len(a), z)], MEIO + 1)
            self.R[i, :MEIO + 1] = Q
            self.R[i, MEIO + 1:] = (Q[1:-1] * [-1, 1, 1])[::-1]

    # ---- do sovaco à gola, por cima do ombro ----
    def _folhas(self):
        c, g = self.c, self.gola
        dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (Z_A - .10), X_OM + .05 - abs(V[:, 0])), 1.60 - V[:, 2])  # noqa: E731

        def campo(V):
            r = np.hypot(V[:, 0], V[:, 1] - g.cy)
            return np.minimum(dentro(V), np.where(r < .15, g.base(np.arctan2(V[:, 0], -(V[:, 1] - g.cy))) + .020 - V[:, 2], 1.))
        self.alta = R.casca_pano(c, dentro, lambda V: .027 - .008 * liso(1.38, 1.47, V[:, 2]), "gibao", (.5, .5, .5), voltas=34, campo=campo, nome="alta")
        b = self.alta.bvh()
        r0 = g.raio()[1]
        rg = lambda th: np.interp(th, g.th, r0, period=2 * np.pi) + .0175  # noqa: E731
        self.rg = rg
        go = lambda th: np.stack([np.sin(th) * rg(th), g.cy - np.cos(th) * rg(th), g.base(th)], -1)  # noqa: E731
        ng = J_GOLA
        # a crista do ombro: do lado do pescoço ao alto da cava
        cr = go(np.full(1, np.pi / 2))[0] + (self.cava(np.zeros(1))[0] - go(np.full(1, np.pi / 2))[0]) * np.linspace(0, 1, 40)[:, None]
        for _ in range(3):
            for i in range(1, 39):
                k = min(1, min(i, 39 - i) / 5)
                p, _, _ = M.perto(b, cr[i])
                cr[i] = cr[i] * (1 - k) + np.array([cr[i][0], cr[i][1], p[2] if abs(p[0] - cr[i][0]) < .02 else cr[i][2]]) * k
            cr[1:-1] = .5 * cr[1:-1] + .25 * (cr[:-2] + cr[2:])
        cr = _eq(cr, J_CAVA - ng + 1)
        F = np.radians(FI)

        def folha(tras):
            s = -1 if tras else 1
            th = np.linspace(np.pi, np.pi / 2, ng + 1) if tras else np.linspace(0, np.pi / 2, ng + 1)
            topo = np.vstack([go(th), cr[1:]])
            baixo = self.R[0, MEIO - np.arange(J_CAVA + 1)] if tras else self.R[0, :J_CAVA + 1]
            q = np.linspace(0, 1, H1 + 1)[:, None]
            fi = np.linspace(-s * F, 0, NV - H1 + 1)
            dir_ = np.vstack([(baixo[-1] * (1 - q) + self.cava(np.array([-s * F])) * q)[:-1], self.cava(fi)])
            v = np.linspace(0, 1, NV + 1)[:, None]
            esq = baixo[0] * (1 - v) + topo[0] * v
            u = np.linspace(0, 1, J_CAVA + 1)[None, :, None]
            v = v[:, None]
            P = (1 - v) * baixo[None] + v * topo[None] + (1 - u) * esq[:, None] + u * dir_[:, None] - ((1 - u) * (1 - v) * baixo[0] + u * (1 - v) * baixo[-1] + (1 - u) * v * topo[0] + u * v * topo[-1])
            I, J = np.meshgrid(np.arange(NV + 1), np.arange(J_CAVA + 1), indexing="ij")
            beira = np.minimum(np.minimum(I, NV - I), J_CAVA - J)      # o meio (coluna 0) é livre, em x = 0
            k = np.minimum(beira / 3., 1)[..., None]
            for volta in range(16):
                Q = P.copy()
                Q[1:-1, 1:-1] = (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) / 4
                Q[1:-1, 0] = (P[:-2, 0] + P[2:, 0] + 2 * P[1:-1, 1] * [0, 1, 1] + 0) / 4 * [0, 1, 1]
                if volta < 14:
                    for i, j in np.argwhere(beira > 0):
                        h = M.perto(b, Q[i, j])[0]
                        Q[i, j] = Q[i, j] * (1 - k[i, j]) + h * k[i, j]
                Q[:, 0, 0] = 0
                P = Q
            return P
        fr, tr = folha(False), folha(True)
        tr[-1, ng:] = fr[-1, ng:]
        U = np.full((NV + 1, N, 3), np.nan)
        U[:, :J_CAVA + 1] = fr
        U[:, MEIO - np.arange(J_CAVA + 1)] = tr
        fi = np.linspace(-F, -(2 * np.pi - F), MEIO - 2 * J_CAVA + 1)
        q = np.linspace(0, 1, H1 + 1)[:, None, None]
        js = np.arange(J_CAVA, MEIO - J_CAVA + 1)
        U[:H1 + 1, js[1:-1]] = (self.R[0, js] * (1 - q) + self.cava(fi) * q)[:, 1:-1]
        U[:, MEIO + 1:] = (U[:, 1:MEIO] * [-1, 1, 1])[:, ::-1]
        # tudo numa lista: folhas (de cima para baixo) e anéis; por baixo da abertura as duas folhas têm beira própria
        self.idU = np.full((NV + 1, N), -1)
        ok = np.isfinite(U[..., 0])
        self.idU[ok] = np.arange(ok.sum())
        e = np.arange(ng, J_CAVA + 1)
        for a, b_ in ((e, MEIO - e), ((N - e) % N, MEIO + e)):   # frente e costas partilham a crista do ombro
            self.idU[NV, b_] = self.idU[NV, a]
        V = [U[ok]]
        n = ok.sum()
        nr = len(self.zs)
        ab = self.zs < Z_F - 1e-6
        self.ab = ab
        self.idR = np.full((2, nr, MEIO + 1), -1)            # [folha esquerda, direita][linha][0 = frente ... MEIO = costas]
        esq = np.arange(MEIO + 1)
        for i in range(nr):
            if i == 0:
                self.idR[0, 0], self.idR[1, 0] = self.idU[0, esq], self.idU[0, (N - esq) % N]
                continue
            L, D = self.R[i, esq].copy(), self.R[i, (N - esq) % N].copy()
            if ab[i]:
                g_ = .003 + .026 * ((Z_F - self.zs[i]) / (Z_F - Z_B)) ** 1.15
                k = liso(J_CAVA, 0, esq)[:, None] * [1, 0, 0] * g_ + liso(MEIO - J_CAVA, MEIO, esq)[:, None] * [1, 0, 0] * g_ * 1.15
                L, D = L + k, D - k
            V += [L, D]
            self.idR[0, i], self.idR[1, i] = n + np.arange(MEIO + 1), n + MEIO + 1 + np.arange(MEIO + 1)
            if not ab[i]:
                self.idR[1, i, 0], self.idR[1, i, MEIO] = self.idR[0, i, 0], self.idR[0, i, MEIO]
            n += 2 * (MEIO + 1)
        self.V0 = np.vstack(V)
        # canal, altura (ao longo da risca) e folha de cada ponto
        self.can = np.zeros(n)
        self.lado = np.zeros(n)
        for j in range(N):
            i = self.idU[:, j]
            self.can[i[i >= 0]] = (j if j <= MEIO else j - N) / KD
        for f, s in ((0, 1), (1, -1)):
            for j in range(MEIO + 1):
                self.can[self.idR[f, 1:, j]] = s * j / KD
                self.lado[self.idR[f, 1:, j]] = s
        # um pouco de alisamento entre anel e folha
        mf = self.malha_fina()
        w = np.exp(-((self.V0[:, 2] - Z_A) / .05) ** 2)
        us = np.unique(mf.F)
        x = M.Malha(self.V0, mf.F, sup="?")
        x.alisar(10, .5, w)
        self.V0[us] = x.V[us]
        self.n0 = M.Malha(self.V0, mf.F, sup="?").normais(3)
        self.base = M.Malha(self.V0, mf.F, sup="?").bvh()

    def faces(self, lu, lr, js, hem=True):
        """Quadros da malha: `lu` linhas de cima (NV ... 0), `lr` linhas dos anéis (0 ... fim), `js` colunas da metade esquerda."""
        F, ch = [], []
        for f in (0, 1):
            seq = [self.idU[v, js if f == 0 else (N - np.asarray(js)) % N] for v in lu] + [self.idR[f, i, js] for i in lr if i > 0]
            for a, b in zip(seq[:-1], seq[1:]):
                for k in range(len(js) - 1):
                    q = [a[k], b[k], b[k + 1], a[k + 1]] if f == 0 else [a[k], a[k + 1], b[k + 1], b[k]]
                    if min(q) >= 0 and len(set(q)) == 4:
                        F.append(q)
                        ch.append(int(js[k] >= MEIO // 2))
        return np.array(F), np.array(ch)

    def malha_fina(self):
        F, _ = self.faces(range(NV, -1, -1), range(len(self.zs)), np.arange(MEIO + 1))
        return M.Malha(np.zeros((len(self.V0), 3)), F, sup="?")

    # ---- faixa: do ombro direito à anca esquerda e de volta pelas costas ----
    def _costas_da_faixa(self):
        g = np.array([(-.140, .000, 1.49), (-.113, -.080, 1.44), (-.055, -.150, 1.335), (.010, -.190, 1.205), (.090, -.185, 1.085), (.165, -.140, 1.000), (.222, -.055, .962),
                      (.205, .050, .975), (.140, .110, 1.035), (.060, .115, 1.140), (-.010, .125, 1.250), (-.070, .120, 1.360), (-.122, .070, 1.450)])
        Q = M.reamostrar(g, n=160, fechada=True)
        for v in range(40):
            Q = .5 * Q + .25 * (np.roll(Q, 1, 0) + np.roll(Q, -1, 0)) if v < 38 else Q
            if v % 4 == 3 or v > 36:
                Q = np.array([M.perto(self.base, q)[0] for q in Q])
                G = M.reamostrar(g, n=160, fechada=True)     # não deixa a volta escorregar da linha do design
                Q += (G - Q) * [.10, .0, .10]
        Q = M.reamostrar(np.array([M.perto(self.base, q)[0] for q in Q]), n=160, fechada=True)
        self.fx = Q
        self.fxn = np.array([M.perto(self.base, q)[1] for q in Q])
        self.kd_fx = cKDTree(M.reamostrar(Q, passo=.003))

    def larg_faixa(self, P):
        """Meia largura no ponto: 60, menos no ombro e no nó, onde a lã se junta."""
        P = np.atleast_2d(P)
        no = np.exp(-(np.linalg.norm(P - NO, axis=1) / .075) ** 2)
        om = np.exp(-(np.linalg.norm(P - [-.136, 0, 1.485], axis=1) / .10) ** 2)
        return .058 - .013 * om - .022 * no

    # ---- almofadas, dobras, aperto ----
    def _altura(self):
        V, c = self.V0, self.can
        x, y, z = V.T
        self.d_cava = np.minimum(*(cKDTree(self.cava(np.linspace(0, 2 * np.pi, 160)) * [s, 1, 1]).query(V)[0] for s in (1, -1)))
        g = self.gola
        self.d_gola = np.where(z > 1.38, abs(np.hypot(x, y - g.cy) - self.rg(np.arctan2(x, -(y - g.cy)))) + np.maximum(0, .0), 1.)
        d = self.kd_fx.query(V)[0]
        w = self.larg_faixa(V)
        self.sob = liso(w + .012, w - .010, d)
        ru = M.Ruido(3, .13, 2)
        amp = ALM * (1 + .16 * ru(V)) * liso(.004, .034, self.d_cava) * liso(.002, .022, self.d_gola) * (1 - .72 * self.sob) * liso(Z_B - .002, Z_B + .020, z)
        # no alto do ombro e atrás da gola a risca corta o contorno: três pontos por almofada fariam bicos. A malha leva parte, o relevo leva o resto
        cr = M.reamostrar(V[self.idU[NV, J_GOLA:J_CAVA + 1]], passo=.004, fechada=False)
        omb = liso(.075, .020, cKDTree(cr).query(np.c_[abs(x), y, z])[0])
        nuca = liso(.065, .030, self.d_gola) * liso(-.04, .0, y)
        self.cor_amp = amp                                   # a costura pinta-se com a força de sempre
        self.falta = amp * np.maximum(.50 * omb, .70 * nuca)
        amp = amp - self.falta
        # a crista do ombro sem degrau: sobe para a costura da manga e desce para a gola
        self.crista = omb * (.0030 * liso(.045, .012, self.d_cava) * liso(.0, .010, self.d_cava) - .0048 * liso(w + .020, w + .060, d) * liso(.0, .007, self.d_gola) * liso(.042, .018, self.d_gola))
        self.amp = amp
        self.k_dobra = (1 - .85 * liso(w + .045, w - .005, d)) * liso(.0, .03, self.d_cava)
        self.dobra = self.pregas(V)[0] * self.k_dobra
        self.aperta = -.0062 * self.sob + .0018 * np.exp(-((d - w - .018) / .018) ** 2) * (1 - .5 * liso(1.42, 1.50, z))
        self.d_fx, self.w_fx = d, w

    def pregas(self, P):
        """(larga, fina) em metros. A larga é a que a malha leva: onda baixa e comprida, com pelo menos quatro linhas da malha por onda, senão sai em
        degraus. A fina é o vinco no fundo dela, só para o relevo da pintura."""
        x, y, z = P.T
        deg = np.degrees(np.arctan2(x, -(y - CY)))
        rl, rm, rf = M.Ruido(21, .16, 2), M.Ruido(8, .07, 2), M.Ruido(22, .030, 2)
        g_ = lambda q, s: np.exp(-(q / s) ** 2)  # noqa: E731
        larga, fina = np.zeros(len(P)), np.zeros(len(P))
        nl, nm, nf = rl(P * [1, 1, .3]), rm(P * [1, 1, .4]), rf(P * [1, 1, .5])
        for z0, a0, la, inc, f in PREGAS:
            u = (deg - a0 + 180) % 360 - 180
            k = f * g_(u, la) * (1 + .22 * nm)
            q = z - z0 - inc * u / 60 - .009 * nl - .004 * nm
            larga += k * (.0088 * g_(q - .050, .038) - .0056 * g_(q, .034) + .0044 * g_(q + .052, .038))
            quebra = liso(-.45, .25, nf)                     # o vinco falha de almofada para almofada
            fina += k * (.0010 * g_(q - .014, .010) - .0016 * quebra * g_(q - .001, .0065) - .0007 * (1 - quebra) * g_(q + .020 - .2 * inc, .0065))
        for s in (1, -1):                                    # uma dobra que sai do sovaco para o peito, outra para as costas
            for yy, dx in ((-1, .9), (1, 1.)):
                p0 = self.cava(np.array([yy * np.radians(118)]))[0] * [s, 1, 1]
                r = P - p0
                u, v = r @ np.array([-s * .90, 0, -.43 * dx]), r @ np.array([-s * .43, 0, .90])
                k = liso(-.012, .035, u) * liso(.125, .03, u) * liso(.0, .05, yy * (y - CY))
                q = v + .6 * u * u
                larga += k * (.0042 * g_(q - .034, .030) - .0046 * g_(q, .026) + .0028 * g_(q + .036, .030))
                fina += k * (.0007 * g_(q - .012, .008) - .0013 * g_(q, .0058))
        return larga, fina

    def pontos(self, cheia=True):
        """Grade fina já acolchoada. Na leve as riscas ficam na pintura: só dobra, aperto e barra."""
        h = self.dobra * (1 if cheia else LEVE) + self.aperta + self.crista - .0025 * liso(Z_B + .014, Z_B, self.V0[:, 2])
        if cheia:
            h = h + self.amp * (almofada(self.can) - .70)
        V = self.V0 + self.n0 * h[:, None]
        V[:, 2] += .0045 * np.sin(2 * np.arctan2(self.V0[:, 0], -(self.V0[:, 1] - CY)) + .8) * liso(.75, Z_B, self.V0[:, 2])
        return V


NO = np.array([.222, -.050, .962])           # nó da faixa


# ==========================================================================
# Pesos
# ==========================================================================
def pesos_tronco(c, V):
    P = V.copy()
    P[:, 2] = np.maximum(P[:, 2], 1.02)
    return C.so_tronco(c, C.pesos_da_pele(c, P, 70, c.peso("Spine", "Spine1", "Spine2", "Hips") > .6), .0)


def pesos_barra(c, V, lado=None):
    """Abaixo da cintura: bacia, um pouco de coxa dos lados e os quatro `sec_barra_*`. `lado`: +1/-1 por ponto = de que folha é (a
    abertura separa-as por completo); 0 = pela posição."""
    x, y, z = V.T
    lado = np.zeros(len(V)) if lado is None else lado
    t = liso(.985, .775, z)
    la = 1 - liso(.030, .105, abs(y - CY))                   # 1 no meio do lado
    cx = t * .26 * la
    ex = liso(-.045, .045, x)
    dura = liso(.905, .860, z)
    ex = np.where(lado > 0, ex * (1 - dura) + dura, np.where(lado < 0, ex * (1 - dura), ex))
    ff = liso(.085, -.085, y - CY)
    s = t - cx
    return c.w(len(V), Hips=1 - t, LeftUpLeg=cx * ex, RightUpLeg=cx * (1 - ex), sec_barra_FE=s * ff * ex, sec_barra_FD=s * ff * (1 - ex), sec_barra_TE=s * (1 - ff) * ex, sec_barra_TD=s * (1 - ff) * (1 - ex))


def pesos(c, V, lado=None):
    h = liso(1.06, .975, V[:, 2])[:, None]
    k = liso(Z_A + .050, Z_A - .035, V[:, 2])[:, None]
    W = C.pesos_da_pele(c, V, 60) * (1 - k) + pesos_tronco(c, V) * k
    return W * (1 - h) + h * pesos_barra(c, V, lado)


def leque(A, B):
    """Triângulos entre duas filas de índices com números de pontos diferentes, pelo comprimento relativo (as pontas casam)."""
    F, i, j = [], 0, 0
    na, nb = len(A) - 1, len(B) - 1
    while i < na or j < nb:
        if j >= nb or (i < na and (i + 1) / na <= (j + 1) / nb + 1e-9):
            F.append([A[i], B[j], A[i + 1], -1])
            i += 1
        else:
            F.append([A[i], B[j], B[j + 1], -1])
            j += 1
    return F


# ==========================================================================
# Malhas do jogo
# ==========================================================================
def corpo_gibao(t, leve, cores, tinta, avesso):
    """(tronco, parede da barra, verso). A cheia tem 3 colunas por canal, a leve 1."""
    c = t.c
    js = np.arange(0, MEIO + 1, KD if leve else KD // 3)
    lu = [24, 14, 4, 0] if leve else [24, 21, 17, 13, 9, 4, 0]
    zl = [1.20, 1.115, 1.075, 1.02, .955, .90, .815, .73, Z_B] if leve else [1.255, 1.205, 1.160, 1.128, 1.100, 1.076, 1.052, 1.028, .998, .955, .90, .855, .80, .745, .695, .655, Z_B]
    lr = [0] + [int(abs(t.zs - z).argmin()) for z in zl]
    F, ch = t.faces(lu, lr, js)
    V = t.pontos(not leve)
    g = M.Malha(V, F, sup="gibao", cor=cores["base"], nome="gibao_corpo")
    us = np.unique(F)
    novo = -np.ones(len(V), int)
    novo[us] = np.arange(len(us))
    g = g.filtra(np.ones(len(F), bool))
    g.W = pesos(c, g.V, t.lado[us])
    g = M.desdobrar(g, ch)
    g.angulo = 80.
    g.tinta = tinta
    # ---- parede e verso, folha a folha ----
    n = g.normais(1)
    linhas = [i for i in lr if t.zs[i] < Z_F + 1e-6]
    pv, pf, ps, pl = [], [], [], []
    vv, vf, vl = [], [], []
    nv = nf = 0
    for f, s in ((0, 1), (1, -1)):
        desce, sobe = [t.idR[f, i, 0] for i in linhas], [t.idR[f, i, MEIO] for i in linhas[::-1]]
        E = np.array([novo[k] for k in desce + list(t.idR[f, linhas[-1], js[1:-1]]) + sobe])
        P, nn = g.V[E], n[E].copy()
        nn = unit(nn * [1, 1, .3])
        d = unit(np.gradient(P, axis=0))
        fora = unit(np.cross(d, nn))
        ce = P.mean(0)
        if (fora * (P - ce)).sum() < 0:
            fora = -fora
        esp = ESP_B * np.ones(len(E))
        esp[[0, -1]] = .010
        A = [P] + ([P + fora * .0030 - nn * esp[:, None] * .28, P + fora * .0026 - nn * esp[:, None] * .76] if not leve else []) + [P - nn * esp[:, None]]
        A[-1] = A[-1] - fora * .001
        m = len(E)
        pv += A
        for r in range(len(A) - 1):
            for k in range(m - 1):
                q = [nv + r * m + k, nv + r * m + k + 1, nv + (r + 1) * m + k + 1, nv + (r + 1) * m + k]
                pf.append(q)
                ps.append(f)
        pl += [s] * (m * len(A))
        # verso: colunas de dois em dois canais, linhas da abertura e uma acima dela
        dentro = A[-1]
        k = len(linhas)
        jv = js[::(2 if leve else 6)]
        col = np.arange(len(js))[::(2 if leve else 6)]
        ids = {}

        def novo_v(p):
            vv.append(p)
            vl.append(s)
            return len(vv) - 1
        borda = [novo_v(p) for p in dentro]
        nb = len(js)
        baixo = borda[k - 1: k - 1 + nb]
        cima = []
        for r in range(k):                                   # r = 0 no alto da abertura
            fila = [borda[r]] + [None] * (len(jv) - 2) + [borda[len(E) - 1 - r]]
            if r < k - 1:
                for q in range(1, len(jv) - 1):
                    i = novo[t.idR[f, linhas[r], jv[q]]]
                    fila[q] = novo_v(g.V[i] - unit(n[i] * [1, 1, .3]) * (ESP_B + .001))
            cima.append(fila)
        i0 = int(abs(t.zs - .955).argmin())
        alto = [novo_v(g.V[novo[t.idR[f, i0, j]]] - n[novo[t.idR[f, i0, j]]] * (ESP_B - .001)) for j in jv]
        cima = [alto] + cima[:-1]
        for a, b in zip(cima[:-1], cima[1:]):
            for q in range(len(jv) - 1):
                vf.append([a[q], b[q], b[q + 1], a[q + 1]])
        for q in range(len(jv) - 1):
            vf += leque([cima[-1][q], cima[-1][q + 1]], baixo[col[q]: col[q + 1] + 1])
        nv += m * len(A)
        nf = len(vf)
    pa = M.Malha(np.vstack(pv), np.array(pf), sup="gibao", cor=cores["base"], nome="gibao_beira", ilha=np.array(ps))
    pa.W = pesos(c, pa.V, np.array(pl, float))
    ve = M.Malha(np.array(vv), np.array(vf), sup="gibao__avesso", cor=avesso, nome="gibao_avesso")
    ve.W = pesos(c, ve.V, np.array(vl, float))
    del nf
    ce = pa.centros()
    for m_, sinal in ((pa, None), (ve, -1)):                 # a parede olha para fora da folha; o verso, para a perna
        T_ = m_.F
        nn = np.cross(m_.V[T_[:, 1]] - m_.V[T_[:, 0]], m_.V[T_[:, 2]] - m_.V[T_[:, 0]])
        for f, s in ((0, 1), (1, -1)):
            q = (m_.V[T_[:, 0], 0] * s > -.02) & (np.array([pl if m_ is pa else vl][0])[T_[:, 0]] == s)
            cc = m_.centros()
            if m_ is pa:                                     # na barra, a parede olha para baixo
                b = q & (cc[:, 2] < Z_B + .012)
                vira = nn[b][:, 2].sum() > 0
            else:
                vira = (nn[q] * unit((cc[q] - [s * .11, CY, 0]) * [1, 1, 0])).sum() > 0
            if vira:
                _vira(m_, q)
    del ce
    pa = M.desdobrar(pa, pa.ilha)
    ve = M.desdobrar(ve, (ve.V[ve.F[:, 0], 0] > 0).astype(int))
    pa.tinta = tinta
    pa.angulo = 75.
    return g, pa, ve


def _vira(m, q):
    f4 = m.F[:, 3] >= 0
    a, b = q & f4, q & ~f4
    m.F[a], m.UV[a] = m.F[a][:, ::-1], m.UV[a][:, ::-1]
    m.F[b], m.UV[b] = m.F[b][:, [0, 2, 1, 3]], m.UV[b][:, [0, 2, 1, 3]]


E_COT = None


def dobras_manga(e, s):
    """(x, força, largura, inclinação, fase): uma no cotovelo, uma baixa de cada lado dela, uma no alto do braço, uma acima do punho. Fase -90 = frente."""
    F = -np.pi / 2
    return [(e - .004, 1.0, .024, .008, F), (e + .066, .50, .024, -.010, F + .5 * s), (e - .078, .45, .026, .012, F - .4 * s), (.305, .40, .024, .016, F - .9), (.618, .45, .022, -.010, F + 2.2 * s)]


def altura_manga(x, fi, e, s):
    """(larga, fina): a onda baixa que a malha leva e o vinco que vai no relevo."""
    h, v = np.zeros(np.shape(x)), np.zeros(np.shape(x))
    for xk, a, w, inc, fase in dobras_manga(e, s):
        m = a * liso(-.55, .85, np.cos(fi - fase))
        u = (x - xk - inc * np.cos(fi - fase)) / w
        h = h + m * (.0018 * np.exp(-((u - 1.5) / 1.1) ** 2) - .0046 * np.exp(-(u / .95) ** 2) + .0030 * np.exp(-((u + 1.5) / 1.1) ** 2))
        v = v + m * (.0007 * np.exp(-((u - .50) / .36) ** 2) - .0014 * np.exp(-(u / .25) ** 2))
    return h, v


def manga(t, lado, leve, cores, tinta, avesso):
    """Tubo acolchoado ao comprido: 12 canais, da costura do ombro ao punho, com boca grossa."""
    c, s = t.c, C.LADOS[lado]
    e = c.junta["LeftForeArm"][0]
    xs = [X_OM - .006, X_OM, .262, .305, .375, e - .042, e + .002, e + .040, .575, .660, X_PUNHO] if leve else \
         [X_OM - .020, X_OM, .246, .270, .296, .325, .370, e - .064, e - .044, e - .024, e - .004, e + .016, e + .038, e + .060, .560, .592, .612, .640, .680, X_PUNHO - .006, X_PUNHO]
    nm = NM if leve else 2 * NM
    fi = np.linspace(0, 2 * np.pi, nm, endpoint=False)
    X, T = np.meshgrid(np.array(xs), fi, indexing="ij")
    r = t.raio_manga(X, T) + altura_manga(X, T, e, s)[0] * (LEVE if leve else 1)
    if not leve:
        r = r + ALM * .88 * (almofada(T * NM / (2 * np.pi)) - .62) * liso(X_OM + .003, X_OM + .030, X) * (1 - .5 * liso(X_PUNHO - .012, X_PUNHO, X))
    r[-1] -= .0020
    r[0] = r[0] * (.74 if leve else .92)
    P = np.stack([s * X, t.j[1] + r * np.sin(T), t.j[2] + r * np.cos(T)], -1)
    g = M.grade(P, "gibao", cores["base"], fechada=True, nome="manga")
    if R._para_dentro(g, np.c_[s * np.array(xs), np.full(len(xs), t.j[1]), np.full(len(xs), t.j[2])]):
        g.inverter()
    g.W = C.pesos_da_pele(c, g.V, 14)
    k = np.exp(-((abs(g.V[:, 0]) - e) / .075) ** 4)[:, None]        # pano grosso dobra em arco, não em bico: no cotovelo o peso passa mais devagar
    g.W = g.W * (1 - k) + C.pesos_da_pele(c, g.V, 40) * k
    g.UV = g.UV[:, :, ::-1].copy()
    g.angulo = 80.
    g.tinta = tinta
    b = BO.labio(g, nm, -1, .0125, .040, "gibao__avesso", avesso, .002, rolo=.0030)
    return g, nm, b


def gola_em_pe(t, leve, cores, tinta, pesos_g, alto=.043):
    """Gola acolchoada de 45, aberta à frente: sobe da borda do decote, dobra em rolo e desce por dentro até ao linho."""
    g = t.gola
    n = 15 if leve else 33
    ab = np.radians(7)
    th = np.linspace(ab, 2 * np.pi - ab, n)
    r0 = np.interp(th, g.th, g.raio()[1], period=2 * np.pi) + g.esp + .0018
    zb = g.base(th)
    fim = np.minimum(np.arange(n), np.arange(n)[::-1])
    baixa = 1 - .16 * (fim == 0)
    canal = almofada(np.arange(n) / 2) if not leve else .6
    e = .0145 + .0026 * (canal - .6)
    niveis = [(-.010, .85), (.010, 1.10), (.60, 1.12), (.93, .86), (1., .45), (.94, .08), (.45, .0)] if not leve else [(-.010, .9), (.55, 1.15), (1., .6), (.80, .0)]
    P, q = [], []
    for i, (h, k) in enumerate(niveis):
        z = zb + (h if h in (-.010, .010) else alto * h * baixa)
        r = r0 + e * k
        P.append(np.c_[np.sin(th) * r, g.cy - np.cos(th) * r, z])
        q.append(h)
    P = np.array(P)
    m = M.grade(P, "gibao", cores["base"], nome="gibao_gola")
    # as duas pontas da frente fecham com o próprio perfil
    k = len(niveis)
    F = []
    for a in (0, n - 1):
        ids = [i * n + a for i in range(k)]
        for i in range(1, k - 1):
            F.append([ids[0], ids[i], ids[i + 1], -1])
    pt = M.Malha(m.V, np.array(F), None, "gibao", m.cor)
    pt.UV[:, :3] = np.stack([np.hypot(m.V[pt.F[:, :3], 0], m.V[pt.F[:, :3], 1]), m.V[pt.F[:, :3], 2]], -1)
    pt.ilha[:] = 1 + (np.arange(len(F)) >= k - 2)
    nn = np.cross(m.V[m.F[:, 1]] - m.V[m.F[:, 0]], m.V[m.F[:, 2]] - m.V[m.F[:, 0]])
    fo = np.arange(len(m.F)) < (n - 1) * 2
    if (nn[fo] * unit((m.centros()[fo] - [0, g.cy, 0]) * [1, 1, 0])).sum() < 0:
        m.inverter()
    for a, s in ((0, -1), (1, 1)):                           # a ponta de cada lado olha para a abertura
        f = pt.ilha == 1 + a
        T = pt.F[f]
        nn = np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]])
        if nn[:, 0].sum() * s < 0:
            _vira(pt, f)
    o = M.Malha(m.V, np.vstack([m.F, pt.F]), np.concatenate([m.UV, pt.UV]), np.r_[m.sup, pt.sup], m.cor, None, np.r_[m.ilha, pt.ilha], "gibao_gola")
    a = np.arctan2(o.V[:, 0], -(o.V[:, 1] - g.cy))
    o.W = np.stack([np.interp(a, g.th, w, period=2 * np.pi) for w in pesos_g.T], 1)
    o.angulo = 70.
    o.tinta = tinta
    return o


# ==========================================================================
# Tinta: a costura escurece na cor, com o ponto à vista
# ==========================================================================
class Tinta:
    """`tronco(P, cor)`, `manga(lado)`, `gola`: costura, almofada, encardido, barro, remendos. Na leve junta o relevo do canal."""

    def __init__(self, t, cores, co, leve):
        self.t, self.k, self.co, self.leve = t, cores, co, leve
        V = t.pontos(not leve)
        F, _ = t.faces(range(NV, -1, -1), range(len(t.zs)), np.arange(MEIO + 1))
        us = np.unique(F)
        self.V, self.can, self.sob = V[us], t.can[us], t.sob[us]
        self.amp, self.falta, self.kdo, self.dc, self.dg = t.cor_amp[us], t.falta[us], t.k_dobra[us], t.d_cava[us], t.d_gola[us]
        self.kd = cKDTree(self.V)
        # derivada do canal ao longo da superfície: tangente da coluna
        G, L = np.zeros((len(V), 3)), np.zeros(len(V))
        for ids, sg in ((t.idU, 1), (t.idR[0], 1), (t.idR[1], -1)):
            for d in (-1, 1):
                a, b = (ids[:, :-1], ids[:, 1:])
                if d < 0:
                    a, b = b, a
                q = (a >= 0) & (b >= 0)
                v = V[b[q]] - V[a[q]]
                np.add.at(G, a[q], v * d * sg)
                np.add.at(L, a[q], 1)
        self.G = (G / np.maximum(L, 1)[:, None])[us]         # metros por passo da grade fina
        self.pin = M.Ruido(12, .10, 3), M.Ruido(13, .018, 3), M.Ruido(14, .006, 2)

    def _pano(self, P, dist, larg, corre, meio, suj, bar):
        """dist: m até à costura; larg: largura do canal; corre: m ao longo dela."""
        k = self.k
        n = len(P)
        t_ = lambda v: np.tile(v, (n, 1))  # noqa: E731
        ra, rb, rc = (r(P) for r in self.pin)
        f = np.clip(dist / np.maximum(larg / 2, 1e-4), 0, 1)
        cor = M.mistura(t_(k["base"]), t_(k["crista"]), np.clip(.70 * liso(.35, .95, f) + .20 * ra, 0, 1) * meio)
        cor = M.mistura(cor, t_(k["vale"]), np.clip(.86 * np.exp(-(dist / .0046) ** 2) + .24 * np.exp(-(dist / .011) ** 2), 0, .92) * (.45 + .55 * meio))
        ponto = np.exp(-(dist / .0013) ** 2) * liso(-.25, .25, np.sin(2 * np.pi * corre / .0085))      # fio à vista, no fundo da costura
        if not self.leve:
            cor = M.mistura(cor, t_(k["crista"]), .55 * ponto * meio)
        cor = M.mistura(cor, t_(self.co["encardido"]), np.clip(suj + .16 * (ra + .5 * rb) * (suj + .35), 0, .85))
        cor = M.mistura(cor, t_(self.co["barro"]), np.clip(bar * (.62 + .55 * rb + .25 * rc), 0, .9))
        cor = cor * (1 + .035 * rb + .03 * rc)[:, None]
        if self.leve:
            rel = .0062 * (np.sin(np.pi * np.clip(f, 0, 1) / 2) ** .7) * meio
        else:
            rel = -.0016 * np.exp(-(dist / .0021) ** 2) * meio + .0006 * ponto + .0005 * rb * liso(0, .4, f)
        return cor, rel

    def tronco(self, P, _c=None):
        t = self.t
        i = self.kd.query(P)[1]
        g = self.G[i]
        L = np.linalg.norm(g, axis=1)
        c = self.can[i] + ((P - self.V[i]) * g).sum(1) / np.maximum(L, 1e-6) ** 2 / KD
        larg = L * KD
        d = np.abs(c - np.round(c)) * larg
        x, y, z = P.T
        meio = np.clip(self.amp[i] / ALM, .0, 1.)
        dc = self.dc[i]
        suj = .62 * liso(.050, .004, self.dg[i]) + .34 * liso(.10, .02, dc) * liso(1.44, 1.36, z) + .22 * self.sob[i]
        bar = .95 * liso(Z_B + .125, Z_B + .025, z + .030 * self.pin[0](P * 1.7))
        cor, rel = self._pano(P, d, larg, z, .25 + .75 * meio, suj, bar)
        do, fina = (h * self.kdo[i] for h in t.pregas(P))
        rel = rel + fina + (do * (1 - LEVE) if self.leve else self.falta[i] * almofada(c))
        do = np.clip(do / .009 + fina / .007, -1, 1)
        n = len(P)
        cor = M.mistura(cor, np.tile(self.k["vale"], (n, 1)), .55 * np.clip(-do, 0, 1))
        cor = M.mistura(cor, np.tile(self.k["crista"], (n, 1)), .22 * np.clip(do, 0, 1))
        # abertura da frente, do decote à barra: sombra funda e debrum
        fr = (y < CY) * liso(.010, .0, abs(x)) * (z > Z_F - .01)
        cor = cor * (1 - .72 * np.exp(-(x / .0030) ** 2) * fr)[:, None]
        cor = cor * (1 - .34 * np.exp(-((dc - .0015) / .0022) ** 2) * (z > 1.33))[:, None]      # costura da cava
        cor = cor * (1 - .30 * np.exp(-((z - Z_B - .016) / .0018) ** 2))[:, None]               # pesponto da barra
        rel = rel - .0012 * np.exp(-((z - Z_B - .016) / .0018) ** 2)
        if self.leve:                                        # na leve os laços são tinta
            for zl in LACOS:
                q = np.maximum(abs(x) / .016, abs(z - zl) / .0050)
                k = liso(1.1, .8, q) * (y < CY)
                cor = M.mistura(cor, np.tile(self.co["linho"], (n, 1)), .85 * k)
        fre = (y < CY + .04).astype(float)
        cor, rel = self._remendo(P, cor, rel, (x - .100) * 1., z - 1.165, .035, .0425, fre, .10)
        return cor, rel

    def _remendo(self, P, cor, rel, u, v, a, b, onde, torto=0.):
        """Retalho de burel com ponto claro à volta. u, v: m a partir do centro."""
        n = len(P)
        u, v = u + torto * v, v - torto * .6 * u
        u = u + .0016 * self.pin[1](P)
        q = np.maximum(abs(u) / a, abs(v) / b)
        k = liso(1.012, .985, q) * onde
        bu = self.co["burel"]
        sj = .5 + .5 * np.sin(2 * np.pi * (u + v) / .0042)
        pano = M.mistura(np.tile(bu["base"], (n, 1)), np.tile(bu["crista"], (n, 1)), np.clip(.35 * sj + .35 * self.pin[1](P), 0, 1)) * 1.18
        cor = M.mistura(cor, pano, k)
        sai = np.minimum(a - abs(u), b - abs(v))
        som = np.exp(-((sai + .0018) / .0020) ** 2) * onde
        cor = cor * (1 - .55 * som * (sai < .0015))[:, None]
        corre = np.where(a - abs(u) < b - abs(v), v, u)
        pt = liso(.0042, .0030, abs(sai - .0010)) * liso(.15, .45, np.sin(2 * np.pi * corre / .0105)) * onde
        cor = M.mistura(cor, np.tile(self.co["linho"], (n, 1)), .85 * pt * (0 if self.leve else 1))
        if self.leve:
            cor = M.mistura(cor, np.tile(self.co["linho"], (n, 1)), .35 * np.exp(-(sai / .003) ** 2) * onde)
        return cor, rel * (1 - .75 * k) + .0010 * k + .0005 * pt

    def manga(self, lado):
        t, s = self.t, C.LADOS[lado]
        e = t.c.junta["LeftForeArm"][0]

        def f(P, _c):
            x = abs(P[:, 0])
            fi = np.arctan2(P[:, 1] - t.j[1], P[:, 2] - t.j[2])
            r = np.hypot(P[:, 1] - t.j[1], P[:, 2] - t.j[2])
            q = fi * NM / (2 * np.pi)
            larg = r * 2 * np.pi / NM
            d = abs(q - np.round(q)) * larg
            suj = .60 * liso(X_PUNHO - .075, X_PUNHO - .010, x) + .30 * liso(.31, .235, x) * liso(-.2, -.8, np.cos(fi)) + .26 * np.exp(-((x - e) / .045) ** 2) * liso(-.1, .6, np.sin(fi))
            cor, rel = self._pano(P, d, larg, x, .25 + .75 * liso(X_OM + .002, X_OM + .028, x), suj, 0 * x)
            do, fina = altura_manga(x, fi, e, s)
            rel = rel + fina + (do * (1 - LEVE) if self.leve else 0)
            do = np.clip(do / .009 + fina / .007, -1, 1)
            n = len(P)
            cor = M.mistura(cor, np.tile(self.k["vale"], (n, 1)), .60 * np.clip(-do, 0, 1))
            cor = M.mistura(cor, np.tile(self.k["crista"], (n, 1)), .22 * np.clip(do, 0, 1))
            cor = cor * (1 - .34 * np.exp(-((x - X_OM - .001) / .0022) ** 2) - .30 * np.exp(-((x - X_PUNHO + .014) / .0018) ** 2))[:, None]
            if lado == "Right":                              # remendo no cotovelo direito, por trás e por fora
                v = (np.angle(np.exp(1j * (fi - np.radians(100))))) * r
                cor, rel = self._remendo(P, cor, rel, x - e - .004, v, .045, .035, (np.sin(fi) > .1).astype(float), .06)
            return cor, rel
        return f

    def gola(self, P, _c):
        g = self.t.gola
        th = np.arctan2(P[:, 0], -(P[:, 1] - g.cy)) % (2 * np.pi)
        ab = np.radians(7)
        r = np.hypot(P[:, 0], P[:, 1] - g.cy)
        n = 16
        q = (th - ab) / (2 * np.pi - 2 * ab) * n
        larg = r * (2 * np.pi - 2 * ab) / n
        h = P[:, 2] - g.base(th)
        d = abs(q - np.round(q)) * larg
        return self._pano(P, d, larg, h, .3 + .6 * liso(.045, .030, h) * liso(-.004, .008, h), .55 + .20 * liso(.02, .045, h), 0 * h)


LACOS = (1.425, 1.345, 1.265, 1.110, 1.030, .950)
