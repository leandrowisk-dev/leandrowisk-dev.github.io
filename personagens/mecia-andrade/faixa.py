"""A faixa a tiracolo: tira de linho dobrada ao comprido, do ombro direito à anca esquerda, estrangulada em cada molho, com rugas que saem de
cada aperto, o nó na anca e as duas pontas. É assentada na pose parada, por cima do vestido já posto nela, e devolvida à T-pose pelos pesos
do próprio vestido: o que o jogo mostra é o que foi modelado. Medidas em metros."""
from types import SimpleNamespace

import numpy as np
from scipy.ndimage import gaussian_filter1d

import pecas as PE
import props as PR
from comum import avental as AE, corpo as C, malha as M, montar as MO, roupa as R
from comum.corpo import raio_convexo

lin, liso, unit = M.lin, M.liso, M.unit
LARG, APERTO, ESP, FOLGA = .120, .070, .0040, .0040
ALTO, BAIXO = np.array([-.118, 0, 1.325]), np.array([.180, 0, .945])      # o risco: ombro direito, anca esquerda
MOLHOS = (("molho_hipericao", -.075, "f"), ("molho_alecrim", .025, "f"), ("molho_marcela", .112, "f"), ("molho_carqueja", .010, "t"))
# rugas que saem de cada aperto: onde (-1 a 1 na largura), largura, força; quatro para cada lado, nunca iguais
RUGAS = (((-.66, .15, .9), (-.20, .13, 1.), (.26, .14, .8), (.70, .14, 1.)), ((-.74, .13, .8), (-.30, .14, 1.), (.14, .13, .9), (.60, .16, .9)))


class Laco:
    """Secções paralelas do corpo vestido, no plano inclinado do risco. `ponto(f, v)`: f = 0 no ombro, pi/2 à frente, pi na anca, 3pi/2 atrás."""

    def __init__(self, bvh, nf=144, nv=13, ponte=.009):
        self.bvh = bvh
        self.d = unit((BAIXO - ALTO)[None])[0]
        self.n = np.array([-self.d[2], 0, self.d[0]])        # para o lado do pescoço e do coração
        self.O = (ALTO + BAIXO) / 2 + [0, PE.CY, 0]
        self.f, self.v = np.linspace(0, 2 * np.pi, nf, endpoint=False), np.linspace(-.085, .085, nv)
        T = np.zeros((nv, nf))
        for i, v in enumerate(self.v):
            r = np.array([M.mais_longe(bvh, tuple(self.O + self.n * v), tuple(self.dir(a)), .5) for a in self.f])
            ok = np.isfinite(r)
            r = np.interp(self.f, self.f[ok], r[ok], period=2 * np.pi)
            c = raio_convexo(self.f, r)
            T[i] = np.maximum(r, np.minimum(c, r + ponte) - .001)
        for _ in range(2):                                   # o pano não copia cada ruga do vestido
            S = gaussian_filter1d(gaussian_filter1d(T, 1.6, axis=1, mode="wrap"), .9, axis=0, mode="nearest")
            T = np.maximum(S, T * .5 + S * .5)
        self.T = T
        from scipy.interpolate import RectBivariateSpline
        g = np.r_[self.f[-8:] - 2 * np.pi, self.f, self.f[:8] + 2 * np.pi]
        self.r = RectBivariateSpline(self.v, g, np.c_[T[:, -8:], T, T[:, :8]], kx=3, ky=3)

    def dir(self, f):
        f = np.asarray(f, float)
        return -np.cos(f)[..., None] * self.d - np.sin(f)[..., None] * np.array([0, 1., 0])

    def ponto(self, f, v):
        f, v = np.broadcast_arrays(np.asarray(f, float), np.asarray(v, float))
        r = self.r.ev(np.clip(v, self.v[0], self.v[-1]), f % (2 * np.pi))
        return self.O + self.n * v[..., None] + self.dir(f) * r[..., None]

    def normal(self, f, v, e=.004):
        a = self.ponto(f + .02, v) - self.ponto(f - .02, v)
        b = self.ponto(f, np.asarray(v) + e) - self.ponto(f, np.asarray(v) - e)
        n = np.cross(a, b)
        n = unit(n.reshape(-1, 3)).reshape(n.shape)
        return n * np.sign((n * self.dir(f)).sum(-1, keepdims=True))


class Faixa:
    def __init__(self, laco):
        self.l = laco
        self.fs = np.linspace(0, 2 * np.pi, 721)
        P = laco.ponto(self.fs, 0 * self.fs)
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        self.L = self.s[-1]
        self.P = P
        self.nos = []
        for _, x, lado in MOLHOS:
            k = np.where((np.sin(self.fs) > .5) if lado == "f" else (np.sin(self.fs) < -.5))[0]
            self.nos.append(self.s[k[np.argmin(abs(P[k, 0] - x))]])
        k = np.where(np.cos(self.fs) < -.7)[0]
        self.no = self.s[k[np.argmin(abs(P[k, 1] - (PE.CY - .010)))]]
        self.ombro = 0.

    def f(self, s):
        return np.interp(np.asarray(s) % self.L, self.s, self.fs)

    def dist(self, s, s0):
        d = (np.asarray(s) - s0 + self.L / 2) % self.L - self.L / 2
        return d

    def largura(self, s):
        """120 à vista; 70 em cada molho; mais apertada ainda no nó; no ombro 108, que é o que ele tem."""
        w = np.full(np.shape(s), LARG) - .012 * np.exp(-(self.dist(s, 0) / .10) ** 2)
        for s0 in self.nos:
            d = self.dist(s, s0)
            w = w - (LARG - APERTO) * np.exp(-(abs(d) / .032) ** 1.8)
        d = self.dist(s, self.no)
        return w - (LARG - .058) * np.exp(-(abs(d) / .055) ** 2)

    def desvio(self, s):
        """O fio do meio não é régua: vagueia uns milímetros entre os molhos."""
        return .0035 * np.sin(2 * np.pi * 3 * np.asarray(s) / self.L + .8) + .0025 * np.sin(2 * np.pi * 7 * np.asarray(s) / self.L)

    def altura(self, u, s):
        """Relevo do pano (m, - vale, + crista)."""
        u, s = np.broadcast_arrays(np.asarray(u, float), np.asarray(s, float))
        rg = lambda q: np.exp(-q * q) - .62 * np.exp(-((q - 1.55) / .85) ** 2) - .35 * np.exp(-((q + 1.55) / .85) ** 2)  # noqa: E731
        h = 0 * u
        for i, s0 in enumerate([*self.nos, self.no]):
            d = self.dist(s, s0)
            for lado in (0, 1):
                on = (d > 0) if lado else (d <= 0)
                c = np.exp(-(abs(d) / (.066 if i < 4 else .080)) ** 1.6) * (.55 + .45 * liso(.0, .012, abs(d)))
                for k, (u0, w, f) in enumerate(RUGAS[(i + lado) % 2]):
                    j = .06 * np.sin(3.1 * i + 1.7 * k + 2 * lado)
                    abre = 1 + abs(d) * (2.4 + 1.2 * np.sin(2 * i + k))      # as rugas morrem a alturas diferentes
                    h = h + on * f * c * rg((u - u0 - j) / (w * abre)) * (.78 + .22 * np.sin(5 * k + i))
            h = h + .55 * np.exp(-(d / .016) ** 2) * (1 - u * u)      # no aperto o pano junta-se e engrossa
        lo = np.exp(-(self.dist(s, 0) / .13) ** 2)           # três dobras mansas no ombro
        h = h + .42 * lo * (rg((u + .45) / .20) + rg((u - .10) / .18) + .8 * rg((u - .60) / .17))
        m = np.sin(2 * np.pi * s / self.L * 5 + 3 * u) * np.sin(2 * np.pi * s / self.L * 2 + 1.1)
        return .0080 * h + .0012 * m

    def ponto(self, u, s, fora=FOLGA, relevo=1.):
        u, s = np.broadcast_arrays(np.asarray(u, float), np.asarray(s, float))
        f = self.f(s)
        m = self.dist(s, (self.nos[1] + self.nos[2]) / 2)      # no flanco, entre o alecrim e a marcela, a beira de cima vai mais recolhida: levantava em bico
        w = self.largura(s) / 2 * (1 - .24 * (u > .3) * liso(.3, 1, u) * np.exp(-(m / .045) ** 2))
        v0 = self.desvio(s)
        # a largura mede-se no pano: anda em v até somar w
        v = v0 + u * w
        for _ in range(4):
            n = 7
            q = np.linspace(0, 1, n)
            Q = self.l.ponto(f[..., None], v0[..., None] + (v - v0)[..., None] * q)
            L = np.linalg.norm(np.diff(Q, axis=-2), axis=-1).sum(-1)
            v = v0 + (v - v0) * np.where(L > 1e-6, abs(u) * w / np.maximum(L, 1e-6), 1)
            v = np.clip(v, -.083, .083)
        h = self.altura(u, s) * relevo
        N = self.l.normal(f, v)
        return self.l.ponto(f, v) + N * (fora + np.maximum(h, -.6 * fora))[..., None], N, h


def _solta(m, bvh, folga=.0022, voltas=10, teto=.014):
    """O pano reduzido corta a direito por cima das rugas do vestido: cada face que o toca sobe até ficar por fora."""
    B = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1], [.5, .5, 0, 0], [0, .5, .5, 0], [0, 0, .5, .5], [.5, 0, 0, .5], [.25] * 4, [.4, .4, .1, .1], [.1, .1, .4, .4]])
    F = np.where(m.F >= 0, m.F, m.F[:, 2:3])
    V0 = m.V.copy()
    for _ in range(voltas):
        sobe, dir_ = np.zeros(len(m.V)), np.zeros((len(m.V), 3))
        for f, X_ in zip(F, np.einsum("kj,fjd->fkd", B, m.V[F])):
            for q in X_:
                h = bvh.find_nearest(M.Vector(q), .05)
                if h[0] is None:
                    continue
                s = (M.Vector(q) - h[0]).dot(h[1])
                if s < folga and abs(s) > .6 * h[3]:
                    for i in f:
                        if folga - s > sobe[i]:
                            sobe[i], dir_[i] = folga - s, h[1]
        if sobe.max() < 2e-4:
            break
        m.V = m.V + dir_ * sobe[:, None] * .8
        d = m.V - V0                                         # nunca mais de `teto` longe de onde nasceu
        n = np.linalg.norm(d, axis=1, keepdims=True)
        m.V = V0 + d * np.minimum(1, teto / np.maximum(n, 1e-9))


def _linhas(fx, leve):
    """Cortes ao longo da faixa: cerrados em cada aperto, largos no meio."""
    d = [0, .024, -.024, .058, -.058] if leve else [0, .012, -.012, .025, -.025, .040, -.040, .058, -.058]
    a = [s0 + x for s0 in fx.nos for x in d] + [fx.no + x for x in ([.0, .035, -.035] if leve else [0, .018, -.018, .040, -.040, .066, -.066])]
    a += [0, .034, -.034, .068, -.068] if leve else [0, .022, -.022, .044, -.044]      # a curva do ombro
    a = np.sort(np.unique(np.round(np.array(a) % fx.L, 4)))
    b = [a[0]]
    mi = .016 if leve else .008
    for x in a[1:]:
        if x - b[-1] > mi:
            b.append(x)
    if fx.L - b[-1] + b[0] < mi:
        b.pop()
    teto = .085 if leve else .036
    o = []
    for x, y in zip(b, b[1:] + [b[0] + fx.L]):
        n = int(np.ceil((y - x) / teto))
        o += [x + (y - x) * k / n for k in range(n)]
    return np.array(o)


def _pesos(c, W):
    """Os do vestido por baixo; no ombro, `Spine2` e pouco mais: a faixa não estica com o braço."""
    W = W.copy()
    i = c.i
    for lado in ("Right", "Left"):
        k = W[:, i(lado + "Arm")] + W[:, i(lado + "ForeArm")] + W[:, i(lado + "Hand")]
        W[:, i(lado + "ForeArm")] = W[:, i(lado + "Hand")] = 0
        W[:, i(lado + "Arm")] = .30 * k
        W[:, i(lado + "Shoulder")] += .45 * k
        W[:, i("Spine2")] += .25 * k
        ex = np.maximum(W[:, i(lado + "Shoulder")] - .30, 0)
        W[:, i(lado + "Shoulder")] -= ex
        W[:, i("Spine2")] += ex
    for n in ("Neck", "Head"):
        W[:, i("Spine2")] += W[:, i(n)]
        W[:, i(n)] = 0
    return MO.limitar(W)


def _volta(c, m, ps):
    """Da pose parada para a T-pose, pelos pesos."""
    m.V = C.desfazer(m.V, m.W, ps.deltas())
    return m


def vestir(c, p, ps, versao):
    """Faixa, nó, pontas e os quatro molhos. `p`: peças já vestidas; `ps`: pose parada."""
    leve = versao == "leve"
    co = PE.cores(c, "linho")
    nod = lin(c.design["cores_pintadas"]["linho"]["nodoa"])
    posta = {k: M.Malha(ps.malha(p[k]), p[k].F, sup="?", W=p[k].W) for k in ("vestido_corpo", "vestido_cintura", "vestido_saia", "cinto", "manga_D")}
    q = posta["manga_D"]
    posta["manga_D"] = q.filtra((q.V[np.maximum(q.F, 0), 2] > 1.215).all(1))
    q = posta["vestido_saia"]
    posta["vestido_saia"] = q.filtra((q.V[np.maximum(q.F, 0), 2] > .70).all(1))
    base = M.juntar(list(posta.values()))
    la = Laco(M.juntar([M.Malha(m.V, m.F, sup="?") for m in posta.values()]).bvh())
    fx = Faixa(la)
    ss = _linhas(fx, leve)
    us = np.array([-1, -.42, .10, .58, 1]) if leve else np.array([-1, -.70, -.45, -.22, .02, .24, .46, .70, 1])
    U, S = np.meshgrid(us, ss, indexing="ij")
    P_, N, h = fx.ponto(U, S, relevo=.75 if leve else 1.)
    # beira: a dobra tem espessura; desce até quase tocar o vestido
    e = ESP * (1.3 if leve else 1.)
    def desce(P0, N0, P1):
        """Até ao vestido, no máximo 16: por baixo da faixa não se vê o vão."""
        D = []
        for q, n in zip(P0, N0):
            h = la.bvh.ray_cast(M.Vector(q), M.Vector(-n), .020)
            D.append(np.clip(h[3] - .0012, e, .016) if h[0] is not None else e)
        D = np.array(D)
        return P0 - N0 * (.5 * D + .25 * (np.roll(D, 1) + np.roll(D, -1)))[:, None] + (P1 - P0) * .03
    bo = [desce(P_[0], N[0], P_[1]), desce(P_[-1], N[-1], P_[-2])]
    G = np.concatenate([bo[0][None], P_, bo[1][None]])
    H = np.concatenate([np.full((1, len(ss)), -1.), np.clip(h / .0055, -1, 1), np.full((1, len(ss)), -1.)])
    n_ = len(G)
    so = 1 - np.exp(-(fx.dist(ss, 0) / .11) ** 4)            # no ombro, não: cortava a direito por dentro dele
    for v in range(0 if leve else 9):                      # as beiras correm sem bico entre um aperto e o outro
        k = np.array([1, 1, .55, .15] + [.08 if v < 3 else 0] * (n_ - 8) + [.15, .55, 1, 1])[:, None, None] * .5 * so[None, :, None]
        G = G * (1 - k) + k * .5 * (np.roll(G, 1, 1) + np.roll(G, -1, 1))
    m = M.grade(G, "linho", R._cor_prega(H, co), fechada=True, nome="faixa")
    n = np.cross(m.V[m.F[:, 1]] - m.V[m.F[:, 0]], m.V[m.F[:, 2]] - m.V[m.F[:, 0]])
    if (n * (m.centros() - la.O)).sum() < 0:
        m.inverter()
    _solta(m, la.bvh, teto=.014 if leve else .024)
    m.angulo = 62.
    m.W = _pesos(c, AE.pesos_de(base, m.V, 10))
    # desenho fino, pela posição na T-pose: a face onde o ponto está dá-lhe (u, s) sem degraus
    nu, ns = len(us) + 2, len(ss)
    U_ = np.repeat(np.r_[-1., us, 1.], ns)
    S_ = np.tile(ss, nu)
    acha = {}

    ru, r2 = M.Ruido(23, .030, 3), M.Ruido(24, .008, 2)

    def tinta(P, _c):
        if not acha:
            from mathutils.bvhtree import BVHTree
            T = m.tris()[0]
            acha["b"], acha["T"] = BVHTree.FromPolygons([tuple(v) for v in m.V], [tuple(int(x) for x in t) for t in T]), T
        T = acha["T"][[acha["b"].find_nearest(M.Vector(q))[2] for q in P]]
        A, B, C_ = (m.V[T[:, k]] for k in range(3))
        n = np.cross(B - A, C_ - A)
        nn = np.maximum((n * n).sum(1), 1e-18)
        w1, w2 = (np.cross(P - A, C_ - A) * n).sum(1) / nn, (np.cross(B - A, P - A) * n).sum(1) / nn
        w = np.clip(np.c_[1 - w1 - w2, w1, w2], 0, 1)
        w /= w.sum(1, keepdims=True)
        u = (U_[T] * w).sum(1)
        s0_ = S_[T[:, 0]]
        s = (s0_ + (((S_[T] - s0_[:, None] + fx.L / 2) % fx.L - fx.L / 2) * w).sum(1)) % fx.L
        g_ = fx.altura(u, s) / .0080
        t = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
        cor = R._cor_prega(np.clip(g_ * 2.0 - .10, -1, 1), co)
        n1, n2 = ru(P), r2(P)
        cor = cor * (1 + .035 * n1 + .03 * n2)[:, None]
        nd = np.zeros(len(P))
        for s0 in fx.nos:                                    # debaixo do molho: sombra e as voltas do cordel que aperta o pano
            d = fx.dist(s, s0)
            cor = M.mistura(cor, t(co["vale"]), .55 * np.exp(-(d / .012) ** 2))
            nd = np.maximum(nd, np.exp(-(d / .0065) ** 4))
        cor = M.mistura(cor, t(co["vale"] * .62), .8 * nd * (np.sin(s / .0032 * 2 * np.pi) < -.2))
        w_ = fx.largura(s) / 2
        ps_ = np.exp(-(((1 - abs(u)) * w_ - .008) / .0012) ** 2)      # beirada virada de 8, com pesponto
        me = np.exp(-(u * w_ / .0012) ** 2)                  # a marca da dobra ao meio
        mancha = liso(.0, .5, .55 - np.hypot(fx.dist(s, (fx.nos[0] + fx.nos[1]) / 2 + .008) / .055, (u - .25) / .60) + .25 * n1)      # a nódoa antiga, clara
        cor = M.mistura(cor, t(nod * .94), .55 * np.clip(mancha, 0, 1))
        cor = cor * (1 - .20 * ps_ - .13 * me)[:, None]
        return np.clip(cor, 0, 1), .0016 * np.clip(g_, -1, 1) + .0004 * n2 - .0007 * ps_ - .0005 * me
    m.tinta = tinta
    o = {"faixa": _volta(c, m, ps)}
    o["faixa_no"], o["faixa_pontas"] = _no_e_pontas(c, fx, base, posta, ps, leve, co)
    o.update(_molhos(c, fx, base, ps, versao))
    if leve:
        _mesma_diagonal(o["faixa"])
    c.laco, c.fx = la, fx
    print("faixa: volta", round(fx.L * 1000), "nós a", [round(float(x) * 1000) for x in fx.nos], "nó", [round(float(x) * 1000) for x in fx.ponto(0., fx.no)[0]], flush=True)
    return o


def _mesma_diagonal(m, g=(.36, .17, .92)):
    """Os quadrados torcidos das duas peles do pano cortam-se pela mesma diagonal, senão a de trás passa à frente da outra."""
    q = np.where(m.F[:, 3] >= 0)[0]
    A = m.V[m.F[q]]
    r = q[abs((A[:, 3] - A[:, 1]) @ g) > abs((A[:, 2] - A[:, 0]) @ g)]
    m.F[r], m.UV[r] = np.roll(m.F[r], -1, 1), np.roll(m.UV[r], -1, 1)


def _separa(m, d=.0007):
    """Asa de talo feita de duas faces no mesmo lugar: cada lado sai meio milímetro, senão uma faz sombra na outra."""
    ig = np.unique(np.round(m.V, 5), axis=0, return_inverse=True)[1].ravel()
    ch = [tuple(sorted(ig[f[f >= 0]])) for f in m.F]
    from collections import Counter
    n = Counter(ch)
    il = np.unique(m.ilha[[n[k] > 1 for k in ch]]) if max(n.values()) > 1 else []
    V, W, F = [m.V], [m.W], m.F.copy()
    t = len(m.V)
    for i in il:
        fs = np.where(m.ilha == i)[0]
        us = np.unique(F[fs][F[fs] >= 0])
        A = m.V[np.maximum(m.F[fs], 0)]
        nn = unit(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]))
        nv = np.zeros((len(m.V), 3))
        for f, x in zip(m.F[fs], nn):
            nv[f[f >= 0]] += x
        novo = np.full(len(m.V) + 1, -1)
        novo[us] = t + np.arange(len(us))
        F[fs] = novo[F[fs]]
        V.append(m.V[us] + unit(nv[us]) * d), W.append(m.W[us])
        t += len(us)
    q = M.Malha(np.vstack(V), F, m.UV, m.sup, W=np.vstack(W), nome=m.nome)
    q.ilha, q.prop = m.ilha, m.prop
    return q


def _molhos(c, fx, base, ps, versao):
    """Cada molho rígido, com os pesos do ponto da faixa em que está atado."""
    o = {}
    for (nome, _, _), s0 in zip(MOLHOS, fx.nos):
        P_, N, h = fx.ponto(np.array(0.), np.array(s0))
        d, n = P_, N
        mt = np.array(PR.matriz_molho(nome, tuple((d + n * .0095) * 1000), tuple(n)))
        ob = getattr(PR, nome)(versao)
        falso = SimpleNamespace(name=nome, data=SimpleNamespace(polygons=range(len(ob.data.polygons))))      # o pintor pergunta o nome e conta as faces, e no atlas o objeto já não existe
        m = MO.de_prop(ob, c, "Spine2", mt, lambda k, q=falso: PR.pintor_molho({**k, "ob": q}))
        m = _separa(m)
        w = _pesos(c, AE.pesos_de(base, d[None], 24))
        m.W = np.tile(w, (len(m.V), 1))
        A = np.einsum("nb,bij->nij", w, ps.deltas())[0]
        u, _, v = np.linalg.svd(A[:3, :3])
        m.V = C.desfazer(m.V, m.W, ps.deltas())
        m.prop["Nc"] = m.prop["Nc"] @ (u @ v)                # as normais voltam com ele
        o[nome] = m
    return o


def _no(p, n, leve, co):
    """Nó chato: dois bojos franzidos, um de cada lado, e a volta do pano que os aperta ao meio, a cair de lado."""
    e3 = unit(np.array([[.0, -.30, 1.]]))[0]                 # a volta corre quase ao alto
    e1 = unit(np.cross(e3, n)[None])[0]
    e3 = np.cross(n, e1)
    B = np.stack([e1, n, e3], 1)
    k, h = (8, [-1., -.72, 0, .72, 1.]) if leve else (16, [-1., -.93, -.72, -.42, 0, .42, .72, .93, 1.])
    f = np.linspace(0, 2 * np.pi, k, endpoint=False)
    A, H = [], []
    for x in h:
        r = {0: .72, .42: .88, .72: 1., .93: .74, 1.: .20}[abs(x)] if not leve else {0: .74, .72: 1., 1.: .22}[abs(x)]
        g = np.sin(5 * f + (1.1 if x > 0 else 0)) * (.10 if abs(x) > .3 else 0) * (0 if leve else 1)
        c = (r * (1.08 if x > 0 else .94) + g)[:, None] if np.ndim(g) else np.full((k, 1), r)
        A.append(np.c_[np.full(k, .040 * x), .019 * c[:, 0] * np.cos(f), (.029 if x > 0 else .026) * c[:, 0] * np.sin(f)])
        H.append(np.clip(g * 9 + (abs(x) - .75) * .9 - (.7 if x == 0 else 0), -1, 1))
    g = M.grade(np.array(A) @ B.T + p, "linho", R._cor_prega(np.array(H), co), fechada=True, nome="faixa_no")
    n_ = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
    if (n_ * (g.centros() - p)).sum() < 0:
        g.inverter()
    g = M.tampar(g)
    g.ilha[:] = 0
    f = np.linspace(0, 2 * np.pi, 8 if leve else 12, endpoint=False)
    C_ = np.c_[.006 * np.sin(f) + .001, .0165 * np.cos(f), .0235 * np.sin(f)]
    z = AE.varrer_anel(C_ @ B.T + p, unit(np.c_[0 * f, np.cos(f) / .0165, np.sin(f) / .0235]) @ B.T, .0135, .0060, "linho", co)
    return M.juntar([g, z], "faixa_no")


def _no_e_pontas(c, fx, base, posta, ps, leve, co):
    """Nó chato de 80 x 60 x 40 na anca esquerda; uma ponta de 360 que acaba em bico com fita, outra de 300 a direito."""
    p0, n0, _ = fx.ponto(np.array(0.), np.array(fx.no))
    n0 = unit((n0 * [1, 1, .25])[None])[0]
    pn = p0 + n0 * .010
    no = _no(pn, unit((n0 + [.0, -.45, 0])[None])[0], leve, co)
    no.W = np.tile(_pesos(c, AE.pesos_de(base, p0[None], 24)), (len(no.V), 1))
    CY = PE.CY
    an = AE.Anel([M.Malha(ps.malha(c.pecas["vestido_saia"]), c.pecas["vestido_saia"].F, sup="?")], .50, .97, CY, nz=40, nt=120, convexo=False, largo=.10).pendurar(.95)
    a0 = np.arctan2(pn[0], -(pn[1] - CY))
    r0 = np.hypot(pn[0], pn[1] - CY)
    ms = []
    for L, da, abre, la, bico, torce in ((.360, -.13, -.15, .074, True, -.20), (.300, .11, .20, .080, False, .25)):
        n = 5 if leve else 11
        t = np.linspace(0, 1, n)
        z = pn[2] - .012 - L * t
        a = a0 + da * liso(0, .25, t) + abre * t
        r = np.maximum.accumulate(an(a, np.clip(z, .50, .97))) + .010 + .004 * np.sin(np.pi * t)
        r[0] = r0 - .002
        if n > 5:
            r[1] = max(r[1], .5 * (r[0] + r[2]))
        D = np.c_[np.sin(a), -np.cos(a), 0 * a]
        Q = np.array([0, CY, 0]) + D * r[:, None] + np.c_[0 * z, 0 * z, z]
        lg = (lambda x, la=la: .034 + (la - .034) * float(liso(0, .40, x)) - (la - .012) * float(liso(.74, 1., x))) if bico else (lambda x, la=la: .036 + (la + .010 - .036) * float(liso(0, .55, x)))
        g = AE.fita_pano(Q, D, lg, "linho", co, esp=.0052 if leve else .0036, pregas=1 if leve or bico else 2, fundo=lambda x: .013 - .008 * x, leve=leve, torce=torce, nome="faixa_ponta")
        k = 6 if leve or bico else 10                        # as duas tampas em ilhas próprias: caíam por cima do pano
        tampa = np.array([(f >= k * n).any() or len(set(f // k)) == 1 for f in (f[f >= 0] for f in g.F)])
        fim = np.linalg.norm(g.centros() - Q[-1], axis=1) < np.linalg.norm(g.centros() - Q[0], axis=1)
        for q in (tampa & fim, tampa & ~fim):
            g.ilha[q] = g.ilha.max() + 1
        if not leve:                                         # a tampa é curva: aberta num só leque dobrava-se sobre si
            g.ilha[tampa] = g.ilha.max() + 1 + np.arange(tampa.sum())
        ms.append(g)
        if bico and not leve:                                # a fita estreita cosida ao bico
            f = np.linspace(0, 1, 4)
            Qf = Q[-1] + np.c_[.006 * np.sin(2.6 * f), 0 * f, -.052 * f + .004] + D[-1] * (.0015 * np.sin(3 * f))[:, None]
            ms.append(M.varrer(Qf, [(-.0035, -.0008), (-.0035, .0010), (.0035, .0010), (.0035, -.0008)], np.tile(D[-1], (4, 1)), "linho", co["base"] * .92))
    pt = M.juntar(ms, "faixa_pontas")
    _mesma_diagonal(pt)
    k = liso(pn[2] - .015, pn[2] - .060, pt.V[:, 2])[:, None]
    pt.W = no.W[:1] * (1 - k) + k * c.w(len(pt.V), sec_faixa=1)
    pt.angulo = 70.
    zb = pt.V[:, 2].min()
    print("pontas da faixa até z", round(zb * 1000), flush=True)
    return _volta(c, no, ps), _volta(c, pt, ps)
