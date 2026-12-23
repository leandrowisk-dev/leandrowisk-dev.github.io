"""Avental e o que o prende: pano aberto que pende (linho com pregas de peso ou couro que cai a prumo), correias e
alças assentadas na roupa, fitas de pano com espessura, nó de três voltas e laço. Medidas em metros."""
from __future__ import annotations

import math

import numpy as np
from mathutils import Vector

from . import malha as M, panos as N_, roupa as R
from .corpo import raio_convexo
from .malha import liso, unit


# ==========================================================================
# Por cima do que o pano cai
# ==========================================================================
class Anel:
    """Raio horizontal r(theta, z) do que está por baixo (malhas ou BVH), com ponte nos vales. theta 0 = frente, + = esquerda.

    `largo`: o pano faz ponte também entre pregas vizinhas (rad). Encadeie `esticar` (reto entre duas alturas, por
    cima do busto) e `pendurar` (abaixo de z0 não volta para dentro: cai a prumo)."""

    def __init__(self, baixo, z0, z1, cy, nz=56, nt=96, largo=.0, convexo=True, alcance=.6):
        b = baixo if hasattr(baixo, "ray_cast") else M.juntar([M.Malha(m.V, m.F, sup="?") for m in baixo]).bvh()
        self.cy, self.th, self.zs = cy, np.linspace(0, 2 * np.pi, nt, endpoint=False), np.linspace(z0, z1, nz)
        R_ = np.array([[M.mais_longe(b, (0, cy, z), (math.sin(a), -math.cos(a), 0), alcance) for a in self.th] for z in self.zs])
        for j in range(nt):                                  # buraco: copia da altura vizinha
            ok = np.isfinite(R_[:, j])
            R_[:, j] = np.interp(self.zs, self.zs[ok], R_[ok, j]) if ok.any() else np.nanmedian(R_)
        if convexo:
            R_ = np.array([raio_convexo(self.th, r) for r in R_])
        if largo:
            from scipy.ndimage import maximum_filter1d, uniform_filter1d
            k = max(1, int(round(largo / (2 * np.pi / nt)))) * 2 + 1
            R_ = uniform_filter1d(maximum_filter1d(R_, k, axis=1, mode="wrap"), k, axis=1, mode="wrap")
        self.R = R_
        self._fita()

    def _fita(self):
        from scipy.interpolate import RegularGridInterpolator
        self.f = RegularGridInterpolator((self.zs, np.r_[self.th, 2 * np.pi]), np.c_[self.R, self.R[:, :1]], bounds_error=False, fill_value=None)
        return self

    def esticar(self, za, zb, quanto=1.):
        """Entre za e zb o fio vai reto por cima dos pontos mais altos (envoltória)."""
        k = (self.zs >= min(za, zb)) & (self.zs <= max(za, zb))
        for j in range(self.R.shape[1]):
            self.R[k, j] += quanto * (N_._teto(self.zs[k], self.R[k, j]) - self.R[k, j])
        return self._fita()

    def pendurar(self, z0, volta=0.):
        """De z0 para baixo o pano cai do ponto mais saído; `volta`: quanto ele aceita voltar para dentro por metro."""
        k = np.where(self.zs <= z0)[0][::-1]
        for a, b in zip(k[:-1], k[1:]):
            self.R[b] = np.maximum(self.R[b], self.R[a] - volta * (self.zs[a] - self.zs[b]))
        return self._fita()

    def alisar(self, voltas=2):
        from scipy.ndimage import uniform_filter1d
        for _ in range(voltas):
            self.R = np.maximum(self.R, uniform_filter1d(uniform_filter1d(self.R, 5, axis=1, mode="wrap"), 5, axis=0, mode="nearest"))
        return self._fita()

    def __call__(self, th, z):
        th, z = np.broadcast_arrays(np.asarray(th, float) % (2 * np.pi), np.clip(z, self.zs[0], self.zs[-1]))
        return self.f(np.stack([z, th], -1)).reshape(np.shape(th))

    def angulo(self, s, z, fino=181):
        """Ângulo em que o arco medido no pano a partir da frente vale s (m, com sinal), na altura z."""
        s, z = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float))
        out = np.zeros(s.shape)
        a = np.linspace(-np.pi, np.pi, 2 * fino - 1)
        for zz in np.unique(z):
            r = self(a, np.full(len(a), zz))
            P_ = np.c_[np.sin(a) * r, -np.cos(a) * r]
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]
            k = z == zz
            out[k] = np.interp(s[k], L - L[fino - 1], a)
        return out

    def ponto(self, th, z, fora=0.):
        r = self(th, z) + fora
        return np.stack([np.sin(th) * r, self.cy - np.cos(th) * r, np.broadcast_to(z, np.shape(r))], -1)


def prega_de_peso(d, sigma):
    """Crista larga com um vale raso de cada lado; d = distância ao fio da prega (m)."""
    return np.exp(-(d / sigma) ** 2) - .42 * np.exp(-((d - 1.75 * sigma) / sigma) ** 2) - .42 * np.exp(-((d + 1.75 * sigma) / sigma) ** 2)


# ==========================================================================
# Folha: pano aberto com espessura, parede na beirada e avesso
# ==========================================================================
def folha(P_, cy, sup, cores, avesso, cor_avesso, esp=.002, H=None, beira=None, lados="ebd", labio=.010, linhas=None, salto=2, nome="avental", sobra=0., desde=None):
    """P_[i, j]: grade do pano (i desce, j da esquerda de quem veste, +X, para a direita ou o contrário). `beira`: (superfície,
    cor) da parede; `lados`: quais beiradas têm parede: e (j=0), d (j final), b (barra), a (alto). `linhas`: linhas da
    grade que o avesso usa (None = sem avesso). `desde`: {lado: linha} onde a parede começa (fenda). Devolve [frente, parede, avesso]."""
    P_ = np.asarray(P_, float)
    n, m = P_.shape[:2]
    ra = unit(np.stack([P_[..., 0], P_[..., 1] - cy, 0 * P_[..., 0]], -1))
    di, dj = np.gradient(P_, axis=0), np.gradient(P_, axis=1)
    N = unit(np.cross(dj, di))
    N = N * np.sign((N * ra).sum(-1, keepdims=True) + 1e-9)
    H = np.zeros((n, m)) if H is None else H
    fr = M.grade(P_, sup, R._cor_prega(H, cores), nome=nome)
    if (fr.normais() * N.reshape(-1, 3)).sum() < 0:
        fr.inverter()
    out = [fr]
    bs, bc = beira or (sup, cores["crista"])
    # a volta da beirada, numa linha só
    idx = []
    if "a" in lados:
        idx += [(0, j, 1, 0) for j in range(m - 1, 0, -1)] if "e" in lados else [(0, j, 1, 0) for j in range(m)]
    if "e" in lados:
        idx += [(i, 0, 0, 1) for i in range((desde or {}).get("e", 0), n - (1 if "b" in lados else 0))]
    if "b" in lados:
        idx += [(n - 1, j, -1, 0) for j in range(m)]
    if "d" in lados:
        k = [(i, m - 1, 0, -1) for i in range(n - 1, (desde or {}).get("d", 0) - 1, -1)]
        idx += k[1:] if "b" in lados else k
    trechos, atual = [], []
    for k in idx:                                            # onde a parede para (acima da fenda) o trecho se parte
        if atual and max(abs(k[0] - atual[-1][0]), abs(k[1] - atual[-1][1])) > 1:
            trechos.append(atual)
            atual = []
        atual.append(k)
    trechos = [t for t in trechos + [atual] if len(t) > 1]
    paredes = []
    for q, t in enumerate(trechos):
        I = np.array(t)
        a, dn = P_[I[:, 0], I[:, 1]], N[I[:, 0], I[:, 1]]
        ii, jj = I[:, 0] + I[:, 2], I[:, 1] + I[:, 3]
        den = P_[np.clip(ii, 0, n - 1), np.clip(jj, 0, m - 1)] - a
        den = unit(den - dn * (den * dn).sum(-1, keepdims=True))
        A = np.array([a, a - dn * esp, a + den * labio - dn * (esp + .0006)])
        c = np.array([1.12, .92, .60])[:, None, None] * np.ones((3, len(a), 1)) * np.asarray(bc)
        pa = M.grade(A, bs, np.clip(c, 0, 1), nome=nome, ilha=1 + 10 * q)
        T, _, _ = pa.tris()
        nn = np.cross(pa.V[T[:, 1]] - pa.V[T[:, 0]], pa.V[T[:, 2]] - pa.V[T[:, 0]])
        sel = T.max(1) < 2 * len(a)
        if (nn[sel] * -den[T[sel, 0] % len(a)]).sum() < 0:
            pa.inverter()
        paredes.append(pa)
    if paredes:
        pa = M.juntar(paredes, nome)
        pa.angulo = 40.
        pa.beira = np.vstack([w.V[: len(w.V) // 3] for w in paredes])        # a quina de fora, para pintar o desgaste
        out.append(pa)
    if linhas is not None:
        av = _avesso(P_, ra, linhas, salto, esp + sobra, avesso, cor_avesso, nome, labio * .7, lados, N, desde)
        av.ilha[:] = 2
        out.append(av)
    return out


def _avesso(P_, ra, linhas, salto, esp, sup, cor, nome, recolhe=0., lados="", N=None, desde=None):
    """Verso do pano em grade larga, que recua para dentro até ficar atrás de todos os pontos da frente (dobra, onda e quina)."""
    n, m = P_.shape[:2]
    li = np.unique(np.asarray(linhas))
    co = np.unique(np.r_[np.arange(0, m, salto), m - 1])
    h = (P_ * ra).sum(-1)                                    # altura na direção de fora
    q = h[np.ix_(li, co)] - esp
    I, J = np.meshgrid(np.arange(li[0], li[-1] + 1), np.arange(m), indexing="ij")
    a, b = np.clip(np.searchsorted(li, I, "right") - 1, 0, len(li) - 2), np.clip(np.searchsorted(co, J, "right") - 1, 0, len(co) - 2)
    u, v = (I - li[a]) / (li[a + 1] - li[a]), (J - co[b]) / (co[b + 1] - co[b])
    # a grade larga corta caminho por dentro da curva: mede no espaço, não no índice
    R_ = ra[np.ix_(li, co)]
    B = P_[np.ix_(li, co)]
    for _ in range(25):
        Q = B - R_ * (h[np.ix_(li, co)] - q)[..., None]
        q00, q01, q10, q11 = Q[a, b], Q[a, b + 1], Q[a + 1, b], Q[a + 1, b + 1]
        u_, v_, w_ = u[..., None], v[..., None], 1 - u[..., None] - v[..., None]
        d1 = np.where(u_ > v_, q00 * (1 - u_) + q11 * v_ + q10 * (u_ - v_), q00 * (1 - v_) + q11 * u_ + q01 * (v_ - u_))      # as duas diagonais possíveis
        d2 = np.where(w_ > 0, q00 * w_ + q10 * u_ + q01 * v_, q11 * -w_ + q10 * (1 - v_) + q01 * (1 - u_))
        s = np.maximum((d1 * ra[li[0]: li[-1] + 1]).sum(-1), (d2 * ra[li[0]: li[-1] + 1]).sum(-1))
        e = s - (h[li[0]: li[-1] + 1] - esp * .8)
        if e.max() < 2e-4:
            break
        d = np.zeros_like(q)
        for da in (0, 1):
            for db in (0, 1):
                np.maximum.at(d, (a + da, b + db), np.maximum(e, 0))
        q = q - .7 * d
    Q = B - R_ * (h[np.ix_(li, co)] - q)[..., None]
    # acaba por baixo do lábio da parede, recuado pela normal do pano: na quina virada o recuo radial o jogava para o lado de fora
    for lado, a_, b_ in (("e", (li, 0), (li, 1)), ("d", (li, m - 1), (li, m - 2)), ("b", (n - 1, co), (n - 2, co))):
        if lado in lados and N is not None and (lado != "b" or li[-1] == n - 1):
            nb = N[a_]
            d = P_[b_] - P_[a_]
            d = unit(d - nb * (d * nb).sum(-1, keepdims=True))
            X = P_[a_] + d * recolhe - nb * (esp + .0004)
            if lado == "b":                                  # na barra o verso ainda precisa passar por trás do vale das pregas
                X = X - R_[-1] * np.maximum(h[a_] - q[-1] - esp, 0)[:, None]
            onde = {"e": np.s_[:, 0], "d": np.s_[:, -1], "b": np.s_[-1]}[lado]
            Q[onde] = np.where((li >= (desde or {}).get(lado, 0))[:, None], X, Q[onde]) if lado != "b" else X
    g = M.grade(Q, sup, cor, nome=nome)
    if (g.normais() * R_.reshape(-1, 3)).sum() > 0:
        g.inverter()
    return g


def colunas(n, marcas=(), junto=.4):
    """n colunas de -1 a 1; as marcas (pregas, mordidas) puxam a coluna mais perto para cima delas."""
    u = np.linspace(-1, 1, n)
    passo = u[1] - u[0]
    preso = {0, n - 1}
    for x in sorted(marcas, key=abs):
        o = [k for k in np.argsort(abs(u - x)) if k not in preso]
        if o and abs(u[o[0]] - x) < passo * 1.2:
            u[o[0]] = x
            preso.add(o[0])
    p = np.array(sorted(preso))
    livre = np.array([k for k in range(n) if k not in preso])
    for _ in range(40):
        for k in livre:
            u[k] = .5 * (u[k - 1] + u[k + 1])
    del p, junto
    return np.sort(u)


# ==========================================================================
# Correias, alças, fitas e nó
# ==========================================================================
def assentar(guia, bvh, folga, n, voltas=8, puxa=.5, fechada=False, normal=None):
    """Linha que passa pelos pontos `guia` e assenta na roupa a `folga`. Devolve (pontos, normais)."""
    Q = M.reamostrar(np.asarray(guia, float), n=n, fechada=fechada)
    for v in range(voltas):
        if v < voltas - 1:
            m = .5 * (np.roll(Q, 1, 0) + np.roll(Q, -1, 0))
            k = np.ones(len(Q)) * puxa
            if not fechada:
                k[[0, -1]] = 0
            Q = Q + (m - Q) * k[:, None]
        for i, q in enumerate(Q):
            p, nn, d = M.perto(bvh, q)
            if d < folga or v == voltas - 1 and d < folga * 3:
                Q[i] = p + nn * folga if d >= 0 or np.linalg.norm(q - p) < .10 else q
    N = np.array([M.perto(bvh, q)[1] for q in Q])
    for _ in range(3):
        N = unit(N + .5 * (np.roll(N, 1, 0) + np.roll(N, -1, 0)) if fechada else N + .5 * np.vstack([N[1:], N[-1:]]) + .5 * np.vstack([N[:1], N[:-1]]))
    if normal is not None:
        N = normal(Q, N)
    return Q, N


def correia(Q, N, larg, esp, sup, cor, leve=False, tampas=True, nome="correia", quina=1.22, sobre=None, folga=.0012, fundo=False):
    """Tira chata com quina sobre a linha Q. larg: número ou por ponto. `sobre`: BVH da roupa; a tira larga se curva em cima dela
    (cada beira e o meio sobem o que faltar para ficar a `folga`), em vez de enterrar um lado na curva do ombro. `fundo`:
    guarda a face de baixo (tira estreita e erguida, vista por trás)."""
    w = np.broadcast_to(np.asarray(larg, float) / 2, len(Q))
    q = esp * .35
    if leve:
        y0 = -.005 if fundo else -.001
        p = np.array([[(-b, y0), (-b * .96, esp), (b * .96, esp), (b, y0)] for b in w])
        k = np.array([.6, 1.05, 1.05, .6])
    elif sobre is None:
        p = np.array([[(-b, -.001), (-b, esp - q), (-b + q, esp), (b - q, esp), (b, esp - q), (b, -.001)] for b in w])
        k = np.array([.5, quina, .98, .98, quina, .5])
    else:
        p = np.array([[(-b, -.001), (-b, esp - q), (-b + q, esp), (0, esp), (b - q, esp), (b, esp - q), (b, -.001)] for b in w])
        k = np.array([.5, quina, .98, .98, .98, quina, .5])
    if sobre is not None:
        from mathutils import Vector
        t = unit(np.gradient(Q, axis=0))
        lado = unit(np.cross(unit(N), t))
        nn = unit(np.cross(t, lado))
        bs = np.linspace(-1, 1, 7)
        L = np.zeros((len(Q), 7))
        for i in range(len(Q)):
            for a, b in enumerate(bs):
                x = Q[i] + lado[i] * b * w[i]
                h = sobre.ray_cast(Vector(x + nn[i] * .05), Vector(-nn[i]), .08)
                L[i, a] = np.clip(.05 - h[3] + folga + .001, 0, .022) if h[0] is not None else 0
        L = np.maximum(L, .5 * (np.vstack([L[1:], L[-1:]]) + np.vstack([L[:1], L[:-1]])))       # entre um corte e outro também
        e, m_, d = np.maximum(L[:, 0], L[:, 1]), L[:, 3], np.maximum(L[:, 6], L[:, 5])
        if leve:                                             # sem ponto no meio: o par de cima sobe junto até cobrir
            f = np.maximum(m_ - .5 * (e + d), 0)
            e, d = e + f, d + f
        m_ = np.maximum(m_, np.maximum(2 * L[:, 2] - e, 2 * L[:, 4] - d))
        x = p[:, :, 0] / w[:, None]
        p[:, :, 1] += np.where(x < 0, m_[:, None] * (1 + x) - e[:, None] * x, m_[:, None] * (1 - x) + d[:, None] * x)
    g = M.varrer(Q, p, N, sup, cor, tampas=tampas, nome=nome)
    if sobre is not None and not fundo:                      # a face de baixo nunca é vista, e com a tira curvada furaria a de cima
        z = p.shape[1]
        fica = np.ones(len(g.F), bool)
        fica[: (len(Q) - 1) * z] = np.arange((len(Q) - 1) * z) % z != z - 1
        g = M.Malha(g.V, g.F[fica], g.UV[fica], g.sup[fica], g.cor, None, g.ilha[fica], nome)
    g.cor = np.clip(np.asarray(cor) * np.tile(k, len(Q))[: len(g.V), None], 0, 1)
    return g


def fita_pano(Q, N, larg, sup, cores, esp=.002, pregas=1, fundo=.006, giro=None, nome="ponta", leve=False, torce=0.):
    """Ponta de pano solta, com as duas faces e uma prega no meio. larg(t); fundo(t) ou número; giro final em rad."""
    t = np.linspace(0, 1, len(Q))
    w = np.array([larg(x) for x in t]) / 2
    f = np.array([fundo(x) for x in t]) if callable(fundo) else np.full(len(t), fundo)
    m = (2 * pregas + 1) if not leve else 3
    u = np.linspace(-1, 1, m)
    o = np.cos(np.pi * u * pregas) if m > 3 or pregas == 1 else np.array([0, 1, 0.])
    cima = np.stack([w[:, None] * u, f[:, None] * (.5 + .5 * o) + esp / 2], -1)
    baixo = np.stack([w[:, None] * u, f[:, None] * (.5 + .5 * o) - esp / 2], -1)[:, ::-1]
    pf = np.concatenate([cima, baixo], 1)
    if torce:
        T = unit(np.gradient(Q, axis=0))
        L = np.cross(N, T)
        a = torce * t ** 1.5
        N = unit(N * np.cos(a)[:, None] + L * np.sin(a)[:, None])
    g = M.varrer(Q, pf, N, sup, cores["base"], tampas=True, nome=nome)
    k = np.r_[.82 + .24 * (.5 + .5 * o), (.62 + .10 * (.5 + .5 * o))[::-1]]
    g.cor = np.clip(np.asarray(cores["base"]) * np.tile(k, len(Q))[: len(g.V), None], 0, 1)
    del giro
    return g


def no_pano(p, n, cima, tam, sup, cores, voltas=3, leve=False, nome="no"):
    """Nó de lenço: miolo e `voltas` tiras chatas que o abraçam em inclinações diferentes. tam = (largura, altura, saliência)."""
    n, cima = unit(np.asarray(n, float)), unit(np.asarray(cima, float))
    e1 = unit(np.cross(cima, n))
    e3 = np.cross(n, e1)
    a, b, c = np.asarray(tam, float) / 2
    B = np.stack([e1, n, e3], 1)
    k, l_ = (8, 5) if not leve else (6, 4)
    f = np.linspace(0, 2 * np.pi, k, endpoint=False)
    h = np.linspace(-.92, .92, l_)
    s = .80 if not leve else 1.
    A = np.array([np.c_[a * s * z * np.ones(k), c * s * np.sqrt(1 - z * z * .8) * np.cos(f), b * s * np.sqrt(1 - z * z * .8) * np.sin(f)] for z in h])
    g = M.grade(A @ B.T + p, sup, cores["base"] * .80, fechada=True, nome=nome)
    V0 = g.centros() - p
    nn = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
    if (nn * V0).sum() < 0:
        g.inverter()
    g = M.tampar(g)                                          # as pontas do miolo: sem elas o nó é um anel oco visto de lado
    g.ilha[:] = 0
    ms = [g]
    if not leve:
        for q, (inc, x0, w) in enumerate([(.10, -.50, .44), (-.32, .08, .50), (.30, .56, .42)][:voltas]):
            f = np.linspace(0, 2 * np.pi, 10, endpoint=False)
            x = x0 + inc * np.sin(f)
            r = np.sqrt(np.clip(1 - (x * .82) ** 2, .1, 1))
            C = np.c_[a * x, c * r * np.cos(f), b * r * np.sin(f)]
            nm = np.c_[.35 * x, np.cos(f) / c * a, np.sin(f) / b * a]
            z = varrer_anel(C @ B.T + p, unit(nm) @ B.T, a * w, .0045 + .001 * q, sup, cores)
            ms.append(z)
    return M.juntar(ms, nome)


def varrer_anel(C, N, w, h, sup, cores):
    g = M.varrer(C, [(-w, -.004), (-w * .72, h * .7), (0, h), (w * .72, h * .7), (w, -.004)], N, sup, cores["base"], fechada=True)
    # cor pela altura: vale escuro entre as voltas
    d = np.min(np.linalg.norm(g.V[:, None] - C[None], axis=2), 1)
    g.cor = np.clip(M.mistura(np.tile(cores["crista"], (len(g.V), 1)), np.tile(cores["vale"], (len(g.V), 1)), liso(w * .45, w * .98, d)), 0, 1)
    return g


def queda_de_ponta(p0, chao, comp, desvio, folga=.004, n=8, solta=.0, y_fora=(0, 1., 0)):
    """Linha de uma ponta solta que nasce em p0 e cai encostada no que houver por baixo. desvio: x final - x inicial."""
    e = np.asarray(y_fora, float)
    P_ = []
    for t in np.linspace(0, 1, n):
        x = np.array([p0[0] + desvio * t ** 1.2, 0, p0[2] - comp * t])
        o = x * [1, 0, 1] + e * .45
        h = chao.ray_cast(Vector(o), Vector(-e), .9)
        d = float(np.array(h[0]) @ e) if h[0] is not None else -9
        P_.append((x, d))
    d0 = float(np.asarray(p0) @ e)
    ds = np.maximum.accumulate([d0] + [-9] * (n - 1))
    s = np.array([d for _, d in P_])
    z = np.array([x[2] for x, _ in P_])
    al = np.maximum(s + folga, -9)
    al[0] = d0
    al = N_._teto(z, al)
    del ds
    return np.array([x * [1, 0, 1] + e * (a + solta * t) for (x, _), a, t in zip(P_, al, np.linspace(0, 1, n))])


def pesos_de(m, V, k=6):
    """Pesos da roupa `m` nos pontos V: a alça e a correia andam com o pano em que se apoiam, não com a pele."""
    from scipy.spatial import cKDTree
    d, i = cKDTree(m.V).query(V, k)
    w = 1 / np.maximum(d, 1e-4) ** 2
    return np.einsum("nk,nkb->nb", w / w.sum(1, keepdims=True), m.W[i])


def recuar_camadas(c, p, poses, pares, margem=.0015, voltas=6):
    """Camada de dentro que aparece na frente da de fora em alguma pose: recua a de dentro, no descanso, até sumir.
    `poses`: lista de Pose já montadas (None = descanso); `pares`: [(de fora, de dentro, eixo y, recuo máximo: número ou f(V) por vértice)]. Devolve o que sobrou, em mm."""
    from mathutils.bvhtree import BVHTree
    r = np.random.default_rng(3)
    B = np.vstack([np.eye(3), np.eye(3)[[1, 2, 0]] * .5 + np.eye(3)[[0, 1, 2]] * .5, r.dirichlet((1, 1, 1), 9)])
    sobra = {}
    for fora, dentro, cy, teto in pares:
        if fora not in p or dentro not in p:
            continue
        f, d = p[fora], p[dentro]
        Tf, Td = f.tris()[0], d.tris()[0]
        A = f.V[Tf]                                          # só a frente do pano conta: parede e lábio da beirada olham para dentro
        nf, me = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), A.mean(1) - [0, cy, 0]
        Tf = Tf[(unit(nf) * unit(me * [1, 1, 0])).sum(1) > .25]
        bv = []
        for ps in poses:
            Vf = f.V if ps is None else ps.malha(f)
            bv.append(BVHTree.FromPolygons([tuple(v) for v in Vf], [tuple(int(i) for i in t) for t in Tf]))
        # pontos repetidos no lugar andam juntos (costura de UV)
        _, igual = np.unique(np.round(d.V, 5), axis=0, return_inverse=True)
        igual = igual.ravel()
        V0 = d.V.copy()
        lim = teto(V0) if callable(teto) else np.full(len(V0), teto)
        if "avesso" in dentro:                               # a beira do verso fica debaixo do lábio: se recuar, abre um rasgo escuro
            ar = np.sort(np.vstack([igual[Td[:, [0, 1]]], igual[Td[:, [1, 2]]], igual[Td[:, [2, 0]]]]), 1)
            u_, n_ = np.unique(ar, axis=0, return_counts=True)
            lim = np.where(np.isin(igual, u_[n_ == 1].ravel()), np.minimum(lim, .004), lim)
        ra = unit(np.c_[d.V[:, 0], d.V[:, 1] - cy, 0 * d.V[:, 0]])
        ativos = [range(len(Td))] * len(poses)               # recuar só melhora: triângulo que está atrás não volta a ser medido
        for _ in range(voltas):
            falta = np.zeros(igual.max() + 1)
            pior = 0.
            for ip, (ps, b) in enumerate(zip(poses, bv)):
                furam = []
                Vd = d.V if ps is None else ps.malha(d)
                X = np.einsum("kj,tjd->tkd", B, Vd[Td])
                for t in ativos[ip]:
                    fura = False
                    for k in range(len(B)):
                        q, n, _, dist = b.find_nearest(X[t, k], .045)
                        if q is None:
                            continue
                        o = X[t, k] - np.array(q)
                        s = float(o @ np.array(n))
                        if s + margem <= 0 or dist > abs(s) + .0015:            # atrás, ou fora da beirada
                            continue
                        fura = True
                        for j in range(3):
                            if B[k, j] > .15:
                                falta[igual[Td[t, j]]] = max(falta[igual[Td[t, j]]], s + margem)
                        pior = max(pior, s)
                    if fura:
                        furam.append(t)
                ativos[ip] = furam
            if falta.max() < 3e-4:
                break
            novo = d.V - ra * falta[igual][:, None] * 1.05
            anda = ((V0 - novo) * ra).sum(1)
            d.V = V0 - ra * np.clip(anda, 0, lim)[:, None]
        sobra[dentro] = round(pior * 1000, 1)
    return sobra
