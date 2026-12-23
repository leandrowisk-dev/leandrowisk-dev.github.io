"""Panos que não são tubo nem casca: saia apanhada no cinto (festão com gomo), lenço de cabeça e queda na nuca."""
from __future__ import annotations

import numpy as np

from . import corpo as C, malha as M, roupa as R
from .malha import lin, liso, unit


# ==========================================================================
# Saia apanhada
# ==========================================================================
class Apanhada:
    """Saia comprida puxada e enfiada no cinto em dois pontos. As pregas são catenárias que nascem nos dois
    pontos: leque no ponto, festão no meio. theta 0 = frente, + = esquerda (+X)."""

    def __init__(self, corpo, zc, cy, cinto, base, pinos=(58, -62), beira=(.640, .790, .430), gomo=.055, desce=(0., .030), fundo=.020, pregas=(2.5, 3.5), abre=(.16, .22), semente=3, largo=40, fuga=.030):
        self.zc, self.cy, self.rc, self.base = zc, cy, cinto, base
        self.pin, self.beira, self.gomo, self.desce, self.fundo, self.np, self.ab, self.largo, self.fuga = pinos, beira, gomo, desce, fundo, pregas, abre, largo, fuga
        self.ru = M.Ruido(semente, .16, 2)

    def g(self, th):
        """Peso do gomo e do lado (graus, -180..180)."""
        a = np.degrees((th + np.pi) % (2 * np.pi) - np.pi)
        e, d = np.exp(-(np.maximum(abs(a - self.pin[0] - 17) - 8, 0) / (self.largo * .62)) ** 2), np.exp(-(np.maximum(abs(a - self.pin[1] + 17) - 8, 0) / (self.largo * .62)) ** 2)
        return e, d, a

    def zb(self, th):
        """Altura da beirada: arco na frente, sobe nos lados, desce solta atrás."""
        e, d, a = self.g(th)
        f, l_, t = self.beira
        z = np.interp(abs(a), [0, 12, 28, 45, 60, 80, 100, 116, 132, 150, 166, 180], [f, f + .004, f + .035, f + .105, l_ - .010, l_, l_ - .004, l_ - .060, l_ - .170, t + .080, t + .014, t])
        return z - self.desce[0] * e - self.desce[1] * d + .004 * np.sin(th * 5 + 1)

    def prega(self, th, z):
        """(altura -1..1, distância ao ponto preso em m)."""
        a = np.degrees((th + np.pi) % (2 * np.pi) - np.pi)
        pe, pd = self.pin
        q = np.where(a >= 0, pe, -pd)
        fr = abs(a) <= q
        w = np.where(fr, 1 - (abs(a) / q) ** 2, 1 - ((180 - abs(a)) / (180 - q)) ** 2)
        dz = np.maximum(self.zc + .012 - z, 0)
        D = dz / np.maximum(w, 1e-3)
        lado = np.where(a >= 0, 0., 1.7)
        x = np.stack([np.sin(th) * .4, np.cos(th) * .4 + lado * 0, z], -1)
        n, ab = np.where(fr, self.np[0], self.np[1]), np.where(fr, self.ab[0], self.ab[1])
        p = n * 2 / np.pi * np.arctan(D / ab) + .16 * self.ru(x) * liso(0, .2, dz)
        rho = np.hypot((abs(a) - q) * np.pi / 180 * .17, dz)
        h = (R.onda(p, 1.35) - .55) * 1.9
        tr = liso(95, 130, abs(a))                            # atrás ninguém puxou: cai do cinto na vertical
        q_ = a % 360
        cai = (R.onda(q_ / 27. + .22 * np.sin(q_ * .11) + .10 * np.sin(z * 9), 1.5) - .62) * 1.7 * (.45 + .55 * liso(.02, .30, dz)) * (.75 + .25 * np.sin(q_ * .37))
        h = h * (1 - .80 * tr) + cai * tr
        return np.clip(h, -1, 1), rho

    def raio(self, th, z, t):
        e, d, _ = self.g(th)
        g = np.maximum(e, d)
        k = liso(self.zc, self.zc - .13, z)
        r = self.rc(th) + .004 + (np.maximum(self.base(th, z) + .017, self.rc(th) + .004) - self.rc(th) - .004) * k
        B = np.sin(np.pi * np.clip(t, 0, 1) ** .80 * .93) ** .8                        # enche depressa e fecha embaixo
        r = r + self.gomo * g * B
        h, rho = self.prega(th, z)
        amp = self.fundo * liso(.0, .13, rho) * (1 - .45 * liso(.75, 1, t) * g) * (.75 + .25 * liso(0, .5, t))
        return r + amp * h, h

    def __call__(self, th, t):
        zb = self.zb(th)
        z = self.zc + .006 + (zb - self.zc - .006) * t
        r, h = self.raio(th, z, t)
        return np.stack([np.sin(th) * r, self.cy - np.cos(th) * r, z], -1), h

    def malha(self, tris, sup, avesso, cores, colunas=150, linhas=60, esp=.003, dentro=.05, tris_av=300, nome="saia_presa"):
        th = np.linspace(0, 2 * np.pi, colunas, endpoint=False)
        t = np.linspace(0, 1, linhas)
        T, A = np.meshgrid(t, th, indexing="ij")
        P_, _ = self(A, T)
        n = np.stack([np.sin(A), -np.cos(A), 0 * A], -1)
        comp = np.maximum(self.zc - self.zb(A), .05)
        P_ = P_ + n * (R.beirada_virada((1 - T) * comp, .014) * .8)[..., None]
        alta = M.grade(P_, sup, cores["base"], fechada=True, nome=nome)
        b = liso(.03, .0, alta.V[:, 2] - self.zb(np.arctan2(alta.V[:, 0], -(alta.V[:, 1] - self.cy))))
        baixa = M.reduzir(alta, tris, .30 + .4 * b, uv=False)
        baixa = M.desdobrar(baixa, (baixa.centros()[:, 1] > self.cy + .0).astype(int))
        av = self._avesso(baixa, avesso, cores, esp, dentro)
        for m in (alta, baixa):
            m.tinta = self.tinta(cores)
        return baixa, av, alta

    def _avesso(self, baixa, avesso, cores, esp, dentro):
        """Parede da barra e lado de dentro, a partir do próprio contorno da malha final (sem fresta). No gomo o
        pano vira para dentro, com o fundo redondo."""
        c = min(M.contornos(baixa), key=lambda c: baixa.V[c][:, 2].mean())
        Q = baixa.V[c]
        th = np.arctan2(Q[:, 0], -(Q[:, 1] - self.cy))
        e, d, _ = self.g(th)
        g = np.maximum(e, d)[:, None]
        N = np.stack([np.sin(th), -np.cos(th), 0 * th], -1)
        zb, rq = self.zb(th), np.hypot(Q[:, 0], Q[:, 1] - self.cy)
        L = [Q]
        for sobe, para_dentro in ((.004, .004), (dentro, .006)):
            atras = liso(2.35, 2.75, np.abs((th + np.pi) % (2 * np.pi) - np.pi))      # atrás vê-se mais o avesso, pelo vão do lado
            zz = Q[:, 2] + sobe * (1 - .55 * g[:, 0] * (sobe < .01)) + .050 * atras * (sobe > .01)
            t = np.clip((zz - self.zc - .006) / (zb - self.zc - .006), 0, 1)
            ro = np.min([self.raio(th + k, zz, t)[0] for k in (-.05, -.025, 0, .025, .05)], 0)      # por dentro da dobra vizinha
            rr = np.minimum(ro, rq) - para_dentro - .010 * atras * (sobe > .01) - (.012 if sobe < .01 else self.fuga) * g[:, 0]
            L.append(np.stack([np.sin(th) * rr, self.cy - np.cos(th) * rr, zz], -1))
        cc = np.array([1.25, 1.05, .6])[:, None, None] * np.ones((3, len(Q), 1)) * cores["avesso"]
        av = M.grade(np.array(L), avesso, cc, fechada=True, nome="presa_avesso")
        n = av.normais(1)[len(Q) * 2:]
        if (n * N).sum() > 0:
            av.inverter()
        return M.desdobrar(av, (av.centros()[:, 1] > self.cy).astype(int))

    def tinta(self, cores):
        def f(P, _c):
            x, y, z = P.T
            th = np.arctan2(x, -(y - self.cy))
            h, rho = self.prega(th, z)
            k = liso(.0, .05, rho)
            e, d, _ = self.g(th)
            zb = self.zb(th)
            fr = (R.onda(th * 34 / (2 * np.pi) + .2 * np.sin(5 * th)) - .72) * liso(self.zc - .045, self.zc - .010, z)   # franzido sob o cinto
            cor = R._cor_prega(np.clip(h * k + 1.1 * fr, -1, 1), cores)
            gast = np.maximum(e, d) * liso(self.zc - .15, self.zc - .06, z) * .25
            cor = cor * (1 + gast)[:, None]
            dl = z - zb
            ponto = np.exp(-((dl - .014) / .0016) ** 2)
            fio = ponto * (np.sin(th * 260) > .1)
            cor = cor * (1 - .32 * np.exp(-((dl - .0165) / .0022) ** 2))[:, None]
            cor = M.mistura(cor, np.tile(cores.get("fio", lin("#B9AC8C")), (len(x), 1)), .75 * fio)
            return cor, .0035 * h * k + .004 * fr - .0012 * ponto
        return f

    def aba(self, pino, sup, avesso, cores, larg=(.050, .135), comp=.090, pregas=5, linhas=5, cols=None, torto=0., nome="aba", fora=.012, semente=1):
        """O pano que passou por cima do cinto e tomba, com o avesso à vista: leque curto de pregas."""
        n = cols or pregas * 4 + 1
        u = np.linspace(-1, 1, n)
        r_ = np.random.default_rng(semente)
        fz = r_.uniform(0, 6.28)
        ts = np.r_[-.10, 0, np.linspace(.16, 1, linhas)]
        P_, H = [], []
        for t in ts:
            tt = max(t, 0)
            w = larg[0] + (larg[1] - larg[0]) * tt ** .8
            z = self.zc + .016 - (comp * (1 + .10 * np.sin(u * 4 + fz) - .12 * u * u)) * tt
            if t < 0:
                z = np.full(n, self.zc + .013)
            r0 = self.rc(np.full(1, np.radians(pino)))[0] + fora
            th = np.radians(pino + torto * tt) + u * w / 2 / (r0 + .02)
            tq = np.clip((self.zc + .006 - z) / (self.zc + .006 - self.zb(th)), 0, 1)
            rs = np.max([self.raio(th + k, z, tq)[0] for k in (-.10, -.05, 0, .05, .10)], 0)
            o = R.onda(u * pregas / 2 + .5 + .10 * np.sin(3 * u + fz), 1.2)
            r = np.maximum(rs + .013 * liso(0, .3, tt), r0) + .015 * liso(-.05, .6, t) * o + (0 if t >= 0 else -.010)
            P_.append(np.c_[np.sin(th) * r, self.cy - np.cos(th) * r, z])
            H.append((o * 2 - 1) * liso(-.1, .5, t))
        P_, H = np.array(P_), np.array(H)
        N = unit(np.stack([P_[..., 0], P_[..., 1] - self.cy, 0 * P_[..., 0]], -1))
        c2 = dict(cores, base=cores["avesso"], vale=cores["avesso"] * .45, crista=cores["avesso"] * 1.35)
        cor = R._cor_prega(H, c2)
        cor[-1] *= 1.15
        # borda virada para trás (parede de 3 mm) e o direito do pano por baixo
        P2 = np.concatenate([P_, (P_[-1] - N[-1] * .0035)[None], (P_[-2] * .35 + P_[-1] * .65 - N[-1] * .008)[None]])
        cor2 = np.concatenate([cor, (cores["base"] * 1.0 * np.ones((n, 3)))[None], (cores["vale"] * np.ones((n, 3)))[None]])
        m = M.grade(P2, avesso, cor2, nome=nome)
        if (m.normais()[: n * len(P_)] * N.reshape(-1, 3)).sum() < 0:
            m.inverter()
        rad = lambda P: (np.hypot(P[..., 0], P[..., 1] - self.cy), N[: len(P)])  # noqa: E731
        k = len(P_)
        return M.juntar([m, _costas(P_, rad, avesso, cores["vale"], [1, 1 + (k - 1) // 2, k - 1], max(2, (n - 1) // 4), beira=.0004)], nome)


# ==========================================================================
# Lenço de cabeça
# ==========================================================================
def _costas(P_, fora, sup, cor, linhas, passo, esp=.003, beira=.006, nome=""):
    """Lado de trás de um pano solto, em grade larga, por dentro de todas as pregas. P_[i, j]; fora(P): (altura na
    direção de fora, vetor). Sem ele o pano some visto de dentro (uma face só)."""
    h, n = fora(P_)
    from scipy.ndimage import minimum_filter
    m = minimum_filter(h, (3, 2 * passo + 1), mode="nearest")
    rec = h - m + esp
    rec[:, [0, -1]] = beira                                  # nos lados encosta na própria beirada: fecha sem fresta
    Q = P_ - n * rec[..., None]
    j = np.unique(np.r_[np.arange(0, P_.shape[1], passo), P_.shape[1] - 1])
    Q = Q[np.asarray(linhas)][:, j]
    g = M.grade(Q, sup, cor, nome=nome)
    if (g.normais() * n[np.asarray(linhas)][:, j].reshape(-1, 3)).sum() > 0:
        g.inverter()
    return g


def lenco(corpo, rosto, z_baixo, volume, sup, cor, dobra, tris, tris_borda, z_testa, folga=.005, tinta_extra=None, passo=.018, repuxa=None):
    """Pano justo na cabeça, com abertura do rosto. rosto(V) > 0 dentro da abertura; volume(V): folga extra do
    cabelo preso; z_baixo(V): onde acaba no pescoço. Devolve (baixa, borda, alta, campo)."""
    def campo(V):
        return np.minimum(-rosto(V), V[:, 2] - z_baixo(V))
    a = corpo.alta
    dom = a.W[:, [corpo.i("Head"), corpo.i("Neck")]].sum(1)
    dentro = lambda V: np.where(dom > .02, 1., -1.) if len(V) == len(dom) else np.ones(len(V))  # noqa: E731
    alta = R.casca_pano(corpo, dentro, lambda V: folga + volume(V), sup, cor, voltas=26, subdiv=1, campo=campo, nome="lenco", folga_min=folga * .8)
    alta = C._componente_maior(alta)
    if repuxa is not None:
        alta.alisar(30, .5, repuxa(alta.V), borda=False)
        alta.V += alta.normais(2) * (.0035 * repuxa(alta.V))[:, None]
    b = liso(.03, .0, np.clip(campo(alta.V), 0, None))
    baixa = M.reduzir(alta, tris, .3 + .4 * b, uv=False)
    n = baixa.normais(1)[np.maximum(baixa.F, 0)][:, :3].mean(1)
    C_ = baixa.centros()
    baixa = M.desdobrar(baixa, M.maioria(baixa, (C_[:, 1] > np.median(C_[:, 1])) & (n[:, 1] > -.2), 3))
    bs = []
    bv = alta.bvh()
    for c in M.contornos(alta):
        Q = alta.V[c]
        if np.linalg.norm(np.roll(Q, -1, 0) - Q, axis=1).sum() < .12:
            continue
        Q = M.reamostrar(Q, n=int(tris_borda / 8 * (.62 if Q[:, 1].mean() < -.08 else .38)))
        for _ in range(2):
            Q = .5 * Q + .25 * (np.roll(Q, 1, 0) + np.roll(Q, -1, 0))
        N = np.array([M.perto(bv, q)[1] for q in Q])
        lado = np.cross(unit(N), unit(np.roll(Q, -1, 0) - np.roll(Q, 1, 0)))
        s = 1 if np.median(campo(Q + lado * .006) - campo(Q - lado * .006)) > 0 else -1
        pf = np.array([(.004, -.0062), (-.0022, -.0035), (-.0030, .0012), (.0008, .0032), (.0080, .0016)])
        g = M.varrer(Q, pf * [s, 1], N, sup, cor, fechada=True, nome="lenco_borda")
        g.cor = cor * np.tile([.45, .8, 1.02, 1.08, .92], len(Q))[: len(g.V), None]
        bs.append(g)
    borda = M.juntar(bs, "lenco_borda") if bs else None
    for m in (alta, baixa, borda):
        m.W = C.pesos_da_pele(corpo, m.V, 16)
        m.tinta = tinta_extra if m is not borda else None
    del dobra, z_testa
    return baixa, borda, alta, campo


def queda(chao, z0, z1, larg, pregas, sup, cor, dobra, folga=.008, fundo=.011, linhas=8, por=4, y_alto=None, nome="lenco_queda", solta=.0, torto=.010):
    """Pano que cai pelas costas, da nuca à barra: pregas que nascem juntas no alto e abrem. `chao`: BVH de
    tudo o que está por baixo (raio de trás para a frente)."""
    from mathutils import Vector
    n = pregas * por + 1
    u = np.linspace(-1, 1, n)
    L = []
    for t in np.linspace(0, 1, linhas):
        w = larg[0] + (larg[1] - larg[0]) * liso(0, 1.1, t) ** .8
        x = u * w / 2 + torto * t * t
        z = z0 + (z1 - z0) * t + .010 * u * u * t + .004 * np.sin(u * 5) * t
        y = []
        for a, b in zip(x, z):
            h = chao.ray_cast(Vector((a, .45, b)), Vector((0, -1, 0)), 1.)
            y.append(h[0].y if h[0] is not None else np.nan)
        y = np.array(y)
        y = np.where(np.isfinite(y), y, np.nanmin(y))
        L.append(np.c_[x, y, z])
    P_ = np.array(L)
    # o pano não entra no vão da nuca: por coluna, linha convexa de cima a baixo; e alisa de lado
    for j in range(n):
        P_[:, j, 1] = _teto(P_[:, j, 2], P_[:, j, 1])
    y = P_[..., 1]
    for _ in range(4):
        y = np.maximum(y, .5 * y + .25 * (np.c_[y[:, 1:], y[:, -1:]] + np.c_[y[:, :1], y[:, :-1]]))
    T = np.linspace(0, 1, linhas)[:, None]
    o = R.onda(u * pregas / 2 + .5 + .08 * np.sin(4 * u + 1), 1.2)[None]
    amp = fundo * (.35 + .65 * liso(0, .6, T))
    P_[..., 1] = y + folga * liso(0, .16, T) - .005 * liso(.10, 0, T) + amp * liso(0, .2, T) * o + solta * T ** 2
    H = (o * 2 - 1) * (.45 + .55 * liso(0, .5, T))
    c2 = dict(base=cor, vale=dobra * .72, crista=np.clip(cor * 1.08, 0, 1))
    cc = R._cor_prega(np.broadcast_to(H, P_.shape[:2]), c2)
    # beirada: barra e lados viram para dentro
    cam = P_ * 1.0
    fim = cam[-1] - [0, .003, -.001]
    fim2 = cam[-2] - [0, .004, 0]
    Q = np.concatenate([cam, fim[None], fim2[None]])
    C2 = np.concatenate([cc, cc[-1:] * .8, cc[-1:] * .45])
    e, d = Q[:, :1] + [[[.0015, -.006, 0]]], Q[:, -1:] + [[[-.0015, -.006, 0]]]
    Q, C2 = np.concatenate([e, Q, d], 1), np.concatenate([C2[:, :1] * .5, C2, C2[:, -1:] * .5], 1)
    m = M.grade(Q, sup, C2, nome=nome)
    if m.normais()[: len(Q[0]) * linhas, 1].sum() < 0:
        m.inverter()

    def tinta(P, c):
        d_ = P[:, 2] - z1
        s = np.exp(-((d_ - .012) / .0014) ** 2)
        return c * (1 - .22 * s)[:, None], -.0008 * s
    at = _costas(P_, lambda P: (P[..., 1], np.broadcast_to([0, 1., 0], P.shape)), sup, dobra * .6, np.unique(np.linspace(0, linhas - 1, 4).round().astype(int)), 2, nome=nome)
    at.ilha[:] = 1
    m = M.juntar([m, at], nome)
    m.tinta = tinta
    return m


def _teto(z, y):
    """Envoltória côncava de y(z): o fio esticado por cima dos pontos."""
    o = np.argsort(z)
    pilha = []
    for i in o:
        while len(pilha) > 1:
            a, b = pilha[-2], pilha[-1]
            if (y[b] - y[a]) * (z[i] - z[a]) <= (y[i] - y[a]) * (z[b] - z[a]):
                pilha.pop()
            else:
                break
        pilha.append(i)
    return np.interp(z, z[pilha], y[pilha])
