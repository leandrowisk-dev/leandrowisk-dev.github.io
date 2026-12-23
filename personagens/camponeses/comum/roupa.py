"""Peças de roupa com parâmetros. Regra da casa: o pano faz ponte nos vales do corpo, tem folga medida, a
dobra nasce de um aperto e a borda tem beirada virada e espessura. Medidas em metros."""
from __future__ import annotations

import math

import numpy as np

from .malha import (Malha, Ruido, afastar, contornos, desdobrar, grade, juntar, limpar, tampar, lin, liso, mistura, perto, reamostrar,  # noqa: F401
                    recortar, reduzir, subdividir, unit, varrer, volume)
from .corpo import P, deformar, pesos_da_pele, raio_convexo  # noqa: F401


# ==========================================================================
# Justa: sai da pele, faz ponte, recebe dobras
# ==========================================================================
def casca_pano(corpo, dentro, folga, sup, cor, voltas=14, subdiv=1, campo=None, nome="", folga_min=None, sobre=None):
    """Pano justo: a pele onde `dentro(V) > 0`, subdividida, alisada até perder o músculo (ponte) e empurrada
    a `folga` da pele. `campo(V)`: recorte fino da borda (> 0 fica). `sobre`: BVH da camada de baixo."""
    a = corpo.alta
    d = dentro(a.V)
    f = (d[np.maximum(a.F, 0)] > -.03).all(1) & (a.sup == 0 if len(a.sup) else True)
    m = a.filtra(f)
    m.UV[:] = 0
    m = subdividir(m, subdiv)
    m.nome = nome
    base = sobre or corpo.parte("tudo")
    fg = folga(m.V) if callable(folga) else np.full(len(m.V), folga)
    m.V += m.normais(2) * fg[:, None]
    m.alisar(voltas, .5)
    m.V = afastar(m.V, base, fg if folga_min is None else folga_min, 2)
    m.alisar(3, .5)
    m.V = afastar(m.V, base, (fg if folga_min is None else np.full(len(m.V), folga_min)) * .8, 1)
    m = recortar(m, campo(m.V) if campo else dentro(m.V))
    m.sup[:] = _s(sup)
    m.cor[:] = cor
    return m


def _s(n):
    from .malha import sup_id
    return sup_id(n)


def fundo_escuro(m, h, base, vale, alto=None, h0=.004):
    """Cor pela altura da dobra: vale escuro, crista clara. h em metros (+ = crista)."""
    t = np.clip(h / h0, -1, 1)
    c = mistura(np.tile(base, (len(m.V), 1)), np.tile(vale, (len(m.V), 1)), np.clip(-t, 0, 1))
    if alto is not None:
        c = mistura(c, np.tile(alto, (len(m.V), 1)), np.clip(t, 0, 1))
    m.cor = c
    return m


# ==========================================================================
# Saia de pregas (túnica do cinto para baixo, vestido, saia de baixo)
# ==========================================================================
def onda(x, agudo=1.6):
    """Prega de lã: crista larga e redonda, vale estreito. x em voltas; devolve 0 (vale) a 1 (crista)."""
    return 1 - (.5 + .5 * np.cos(2 * np.pi * x)) ** agudo


class Saia:
    """Superfície r(theta, z) com pregas que NASCEM no cinto e abrem até a barra. theta 0 = frente, + = lado dele E.

    topo: função theta -> raio no alto; barra: (meia largura, meia profundidade, centro_y); pregas: lista de
    (theta_no_cinto, theta_na_barra, fundo_na_barra, largura relativa); z_barra pode ser função de theta."""

    def __init__(self, z_topo, z_barra, topo, barra, n_pregas, fundo, semente=1, centro=(0, 0), nasce=.02, curva=1.0, perna=None, folga_perna=.015, irregular=.3,
                 calma=None, base_topo=None, expoente=1.0):
        r = np.random.default_rng(semente)
        self.zt, self.zb, self.topo, self.barra, self.c = z_topo, z_barra, topo, barra, np.asarray(centro, float)
        self.n, self.fundo, self.nasce, self.curva, self.exp = n_pregas, fundo, nasce, curva, expoente
        passo = 2 * np.pi / n_pregas
        self.vale0 = np.sort((np.arange(n_pregas) + r.uniform(-.5, .5, n_pregas) * irregular) * passo)
        self.vale1 = self.vale0 + r.uniform(-1, 1, n_pregas) * passo * irregular * .45
        for _ in range(60):                                  # vale nunca passa por cima do vizinho
            for v in (self.vale0, self.vale1):
                f = np.maximum(.42 * passo - (np.r_[v[1:], v[0] + 2 * np.pi] - v), 0) * .5
                v += np.roll(f, 1) - f
        self.amp = 1 + r.uniform(-1, 1, n_pregas) * irregular * 1.1
        self.ini = np.clip(r.uniform(-.1, .28, n_pregas), 0, 1)      # onde cada prega começa a abrir
        self.ru = Ruido(semente + 5, .35)
        self.perna, self.fp, self.calma = perna, folga_perna, calma

    def zbarra(self, th):
        return self.zb(th) if callable(self.zb) else np.full(np.shape(th), float(self.zb))

    def _fase(self, th, t):
        """Fase contínua (inteiro = vale) no ângulo th e altura t (0 topo, 1 barra)."""
        n = self.n
        v = self.vale0 * (1 - t[..., None]) + self.vale1 * t[..., None]
        v = np.concatenate([v[..., -1:] - 2 * np.pi, v, v[..., :1] + 2 * np.pi], -1)
        th = (th + 2 * np.pi) % (2 * np.pi)
        k = (v[..., 1:-1] <= th[..., None]).sum(-1)
        a = np.take_along_axis(v, k[..., None], -1)[..., 0]
        b = np.take_along_axis(v, k[..., None] + 1, -1)[..., 0]
        return (th - a) / (b - a), (k - 1) % n

    def __call__(self, th, t):
        """Pontos (.., 3) e altura da prega (-1 vale .. +1 crista) em theta, t."""
        th, t = np.broadcast_arrays(np.asarray(th, float), np.asarray(t, float))
        fase, k = self._fase(th, t)
        z = self.zt + (self.zbarra(th) - self.zt) * t
        a, b, cy = self.barra
        s, c = np.sin(th), np.cos(th)
        rb = 1 / np.sqrt((s / a) ** 2 + (c / b) ** 2)
        g = t ** self.exp
        r0, r1 = self.topo(th), rb
        r = r0 + (r1 - r0) * g
        k2 = (k + 1) % self.n
        amp = self.amp[k] * (1 - fase) + self.amp[k2] * fase
        abre = liso(0, 1, np.clip((t - self.ini[k]) / (1 - self.ini[k]), 0, 1)) * .8 + .2 * liso(0, .08, t)
        o = onda(fase)
        d = self.fundo * amp * (self.nasce + (1 - self.nasce) * abre)
        vale = .35 * self.fundo * t
        if self.calma is not None:                           # fator por ângulo; o vale inteiro cabe por fora da perna
            d = d * self.calma(th, t)
            vale = np.maximum(vale, .62 * d * liso(.36, .60, t))
        if self.perna is not None:
            r = np.maximum(r, self.perna(th, z) + self.fp + vale)
        r = r + d * (o - .62) + .004 * t * self.ru(np.stack([s * .3, c * .3, z], -1))
        if self.perna is not None:                            # o vale nunca encosta na coxa
            m = self.perna(th, z) + self.fp
            r = np.where(r < m + .008, m + .008 * np.exp(np.clip((r - m - .008) / .008, -8, 0)), r)
        cy_ = self.c[1] + (cy - self.c[1]) * g
        P_ = np.stack([self.c[0] + s * r, cy_ - c * r, z], -1)
        return P_, (o * 2 - 1) * np.clip(d / max(self.fundo, 1e-6), 0, 1.2)

    def colunas(self, por_prega=4):
        """Ângulos alinhados às pregas (no topo e na barra): sempre um vale e as cristas."""
        f = {2: [0, .5], 3: [0, .3, .7], 4: [0, .22, .5, .78], 5: [0, .16, .38, .62, .84], 6: [0, .12, .3, .5, .7, .88]}[por_prega]
        v0, v1 = np.r_[self.vale0, self.vale0[0] + 2 * np.pi], np.r_[self.vale1, self.vale1[0] + 2 * np.pi]
        a = np.concatenate([v0[i] + np.array(f) * (v0[i + 1] - v0[i]) for i in range(self.n)])
        b = np.concatenate([v1[i] + np.array(f) * (v1[i + 1] - v1[i]) for i in range(self.n)])
        return a, b


def beirada_virada(d, virada=.014, altura=.0022):
    """Relevo (m) da bainha: d = distância à barra. Volume da dobra, sulco do pesponto, volta ao pano."""
    return altura * liso(virada + .004, virada - .004, d) + .0012 * np.exp(-((d - .003) / .004) ** 2) - .0014 * np.exp(-((d - virada) / .0025) ** 2)


def malha_saia(s, por_prega, linhas, sup, avesso, cores, virada=.014, dentro=.07, nome="saia", esp=.003, corte=None):
    """Grade alinhada às pregas + bainha com volume + faixa do avesso por dentro da barra.
    cores = dict(base, vale, crista, avesso). `corte(P) -> campo` recorta (ex.: abertura lateral)."""
    a, b = s.colunas(por_prega)
    L = abs(s.zt - float(np.mean(s.zbarra(a))))
    t = np.r_[np.linspace(0, 1 - (virada + .012) / L, linhas), 1 - virada / L, 1 - .45 * virada / L, 1]
    T, J = np.meshgrid(t, np.arange(len(a)), indexing="ij")
    th = a[J] * (1 - T) + b[J] * T
    P_, h = s(th, T)
    d = (1 - T) * L
    n = unit(np.stack([np.sin(th), -np.cos(th), 0 * th], -1))
    P_ = P_ + n * beirada_virada(d, virada)[..., None]
    c = _cor_prega(h, cores)
    c = c * (1 - .30 * np.exp(-((d - virada) / .003) ** 2))[..., None]
    fora = grade(P_, sup, c, fechada=True, nome=nome)
    # parede da barra e avesso
    td = np.array([1, 1 - .006 / L, 1 - dentro / L])
    T2, J2 = np.meshgrid(td, np.arange(len(a)), indexing="ij")
    th2 = a[J2] * (1 - T2) + b[J2] * T2
    Q, h2 = s(th2, T2)
    n2 = unit(np.stack([np.sin(th2), -np.cos(th2), 0 * th2], -1))
    # por dentro das pregas vizinhas também: numa parede íngreme 3 mm para dentro não bastam
    rd = lambda P: np.hypot(P[..., 0] - s.c[0], P[..., 1] - s.c[1])  # noqa: E731
    r0 = rd(Q)
    rm = np.min([rd(s(th2 + k_, T2)[0]) for k_ in (-.17, -.12, -.07, -.035, 0, .035, .07, .12, .17)], 0)
    Q[1] -= n2[1] * (.5 * (r0 - rm)[1] + esp)[..., None]
    Q[2] -= n2[2] * (r0 - rm + esp)[2][..., None]
    Q[0] = P_[-1]
    c2 = np.tile(cores["avesso"], (*Q.shape[:2], 1)) * np.array([1.25, 1.0, .55])[:, None, None]
    den = grade(Q, avesso, c2, fechada=True, nome=nome, ilha=1)
    return fora, den


def _cor_prega(h, cores):
    c = mistura(np.broadcast_to(cores["base"], (*h.shape, 3)), np.broadcast_to(cores["vale"], (*h.shape, 3)), np.clip(-h * 1.15, 0, 1))
    return mistura(c, np.broadcast_to(cores["crista"], (*h.shape, 3)), np.clip(h, 0, 1) * .55)


# ==========================================================================
# Tubos em volta de um eixo (perna, manga, rolo)
# ==========================================================================
def tubo(eixo, raio, sup, cor, colunas, nome="", ref=(0, -1, 0), fechada=True):
    """eixo (n,3) de cima para baixo; raio[i, j] ou número; ref = direção da coluna 0. Normal para fora."""
    E = np.asarray(eixo, float)
    t = unit(np.gradient(E, axis=0))
    e1 = unit(np.asarray(ref, float) - (t @ np.asarray(ref, float))[:, None] * t)
    e2 = np.cross(e1, t)                                    # com t descendo e e1 à frente (-Y): e2 = +X
    f = np.linspace(0, 2 * np.pi, colunas, endpoint=False)
    R = np.broadcast_to(raio, (len(E), colunas)) if np.ndim(raio) else np.full((len(E), colunas), raio)
    X = E[:, None] + (e1[:, None] * np.cos(f)[None, :, None] + e2[:, None] * np.sin(f)[None, :, None]) * R[..., None]
    g = grade(X, sup, cor, fechada=True, nome=nome)
    if _para_dentro(g, E):
        g.inverter()
    return g


def _para_dentro(g, E):
    C = g.centros()
    n = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
    i = ((C[:, None] - E[None]) ** 2).sum(-1).argmin(1)
    return float((n * (C - E[i])).sum()) < 0


def lathe_perfil(eixo_c, eixo_d, perfil, colunas, sup, cor, forma=None, nome="", ref=(0, 0, 1)):
    """Anel de perfil livre em volta de um eixo reto (rolo da manga). perfil: [(ao longo, raio)] em volta do
    corte, na ordem; forma(phi, k) soma ao raio. Devolve malha aberta na emenda do perfil."""
    d = unit(np.asarray(eixo_d, float))
    e1 = unit(np.asarray(ref, float) - (np.asarray(ref, float) @ d) * d)
    e2 = np.cross(d, e1)
    f = np.linspace(0, 2 * np.pi, colunas, endpoint=False)
    pf = np.asarray(perfil, float)
    A, R = np.repeat(pf[:, :1], colunas, 1), np.repeat(pf[:, 1:2], colunas, 1)
    if forma is not None:
        da, dr = forma(np.tile(f, (len(pf), 1)), np.arange(len(pf))[:, None])
        A, R = A + da, R + dr
    X = np.asarray(eixo_c, float) + A[..., None] * d + R[..., None] * (e1 * np.cos(f)[None, :, None] + e2 * np.sin(f)[None, :, None])
    return grade(X, sup, cor, fechada=True, nome=nome)


# ==========================================================================
# Manga, rolo, gola
# ==========================================================================
def raios_braco(corpo, lado, xs, nt):
    """Raio (casco convexo) do braço em T-pose em volta do eixo X, por |x|. Coluna 0 = para cima."""
    from .corpo import LADOS
    from .malha import mais_longe
    s = LADOS[lado]
    b = corpo.parte("braco_E" if s > 0 else "braco_D")
    j = corpo.junta[lado + "Arm"]
    th = np.linspace(0, 2 * np.pi, nt, endpoint=False)
    R = np.array([[mais_longe(b, (s * x, j[1], j[2]), (0, math.sin(a), math.cos(a)), .2) for a in th] for x in xs])
    for i in range(len(R)):
        ok = np.isfinite(R[i])
        if ok.sum() > 5:
            R[i] = raio_convexo(th, R[i])
    for j_ in range(nt):                                      # buraco (axila): copia do vizinho mais longe
        ok = np.isfinite(R[:, j_])
        R[:, j_] = np.interp(xs, np.asarray(xs)[ok], R[ok, j_]) if ok.any() else np.nanmedian(R)
    return th, R


def manga(corpo, lado, x0, x1, colunas, linhas, folga, dobras, sup, cores, semente=1, nome="manga", boca=None):
    """Tubo do braço de |x| = x0 (costura do ombro) a x1. dobras: [(x, fundo, largura, inclinação, fase)]: a
    ruga aperta de um lado e morre do outro. `boca`: folga extra na ponta de x1."""
    from .corpo import LADOS
    s = LADOS[lado]
    j = corpo.junta[lado + "Arm"]
    xs = np.linspace(x0, x1, linhas) if np.isscalar(linhas) else np.asarray(linhas, float)
    th, R = raios_braco(corpo, lado, xs, colunas)
    X, T = np.meshgrid(xs, th, indexing="ij")
    ru = Ruido(semente, .09, 2)
    h = .10 * ru(np.stack([X, np.cos(T) * .06, np.sin(T) * .06], -1))
    for xk, a, w, inc, fase in dobras:
        xc = xk + inc * np.cos(T - fase)
        m = .25 + .75 * (.5 + .5 * np.cos(T - fase)) ** 1.3
        u = (X - xc) / w
        h = h + a * m * (np.exp(-u * u) - .75 * np.exp(-((u + 1.45) / .8) ** 2))
    fg = folga(X) if callable(folga) else folga
    r = R + fg + h * .010
    if boca:
        r += boca * liso(x1 - .03, x1, X)
    P_ = np.stack([s * X, j[1] + r * np.sin(T), j[2] + r * np.cos(T)], -1)
    g = grade(P_, sup, _cor_prega(np.clip(h * 1.1, -1, 1), cores), fechada=True, nome=nome)
    if _para_dentro(g, np.c_[s * xs, np.full(len(xs), j[1]), np.full(len(xs), j[2])]):
        g.inverter()
    g.W = pesos_da_pele(corpo, g.V, 8)
    g.UV = g.UV[:, :, ::-1].copy() * [1, 1]                   # o fio corre ao longo do braço
    return g


def costurar(tronco, mg, colunas, j, linha=1):
    """Emenda sem degrau (versão leve): a boca do tronco no braço vai para cima do anel `linha` da manga, com os
    pesos e as normais dele. O anel de antes fica por dentro, para não abrir fresta. j: junta do ombro."""
    s = 1 if mg.V[:, 0].mean() > 0 else -1
    anel = np.arange(linha * colunas, (linha + 1) * colunas)
    A = mg.V[anel]
    laco = [k for k in contornos(tronco) if s * tronco.V[k][:, 0].mean() > abs(j[0]) * .85]
    if not laco:
        raise RuntimeError("costurar: o tronco não tem boca de manga")
    k = np.array(max(laco, key=len))
    B = np.roll(A, -1, 0)
    radial = lambda P: unit(np.c_[np.zeros(len(P)), P[:, 1] - j[1], P[:, 2] - j[2]])  # noqa: E731
    for m in (tronco, mg):
        if m.Nc is None:
            m.Nc = np.zeros_like(m.V)
    if tronco.W is None:
        raise RuntimeError("costurar: tronco sem pesos")
    for i in k:
        p = tronco.V[i]
        # mesma direção em volta do braço: ponto do polígono do anel com o ângulo de p
        d = unit(np.array([[p[1] - j[1], p[2] - j[2]]]))[0]
        melhor = None
        for a_, (a, b) in enumerate(zip(A, B)):
            M_ = np.array([[b[1] - a[1], -d[0]], [b[2] - a[2], -d[1]]])
            if abs(np.linalg.det(M_)) < 1e-12:
                continue
            t, r = np.linalg.solve(M_, [j[1] - a[1], j[2] - a[2]])
            if -1e-6 <= t <= 1 + 1e-6 and r > 0:
                melhor = (a_, np.clip(t, 0, 1))
        a_, t = melhor
        b_ = (a_ + 1) % colunas
        tronco.V[i] = A[a_] * (1 - t) + A[b_] * t
        tronco.W[i] = mg.W[anel[a_]] * (1 - t) + mg.W[anel[b_]] * t
    tronco.Nc[k], mg.Nc[anel] = radial(tronco.V[k]), radial(A)
    return k


def rolo_manga(corpo, lado, x_fim, altura, espessura, sup, cores, linho=None, cor_linho=None, mostra=.008, colunas=14, leve=False, semente=1, justo=.55):
    """Pano dobrado em 3 voltas acima do cotovelo; `linho`: superfície da camisa que aparece por baixo."""
    from .corpo import LADOS
    s = LADOS[lado]
    j = corpo.junta[lado + "Arm"]
    x0 = x_fim - altura
    xs = np.linspace(x0, x_fim + .012, 4)
    _, R = raios_braco(corpo, lado, xs, colunas)
    rb = R.max(0) * justo + R.mean() * (1 - justo) + .004        # justo: quanto o rolo segue a forma do braço
    e, a = espessura, altura
    if leve:
        pf = [(.04 * a, .1 * e), (0, .8 * e), (.45 * a, 1.05 * e), (.97 * a, .95 * e), (a, .1 * e)]
        cor = [.5, .95, 1.05, .95, .4]
    else:
        pf = [(.05 * a, .05 * e), (-.02 * a, .45 * e), (.06 * a, .86 * e), (.20 * a, .98 * e), (.33 * a, .80 * e), (.36 * a, .98 * e), (.52 * a, 1.10 * e), (.67 * a, .86 * e), (.70 * a, 1.02 * e),
              (.90 * a, 1.06 * e), (1.0 * a, .7 * e), (.98 * a, .05 * e)]
        cor = [.45, .8, 1.0, 1.06, .52, .95, 1.10, .50, .95, 1.06, .85, .4]
    r = np.random.default_rng(semente)
    f1, f2 = r.uniform(0, 6.28, 2)

    def forma(f, k):
        q = k / len(pf)
        return .0035 * np.sin(f + f1 + q) + .0012 * np.sin(3 * f + f2), rb[None, :] * 1.0 + .0016 * np.sin(2 * f + f2 + 2 * q) + .0010 * np.sin(5 * f + 4 * q)
    c = np.array(cor)[:, None, None] * np.ones((len(pf), colunas, 1)) * cores["base"]
    c = np.clip(c * np.where(np.array(cor)[:, None, None] < .6, .85, 1.03), 0, 1)
    g = lathe_perfil((s * x0, j[1], j[2]), (s, 0, 0), pf, colunas, sup, c, forma, "rolo")
    if _para_dentro_anel(g, (0, j[1], j[2])):
        g.inverter()
    out = [g]
    if linho:
        m = mostra
        q = [(a * .9, .52 * e), (a + m * .8, .50 * e), (a + m, .30 * e), (a + m * .6, .02 * e)] if not leve else [(a * .9, .55 * e), (a + m, .45 * e), (a + m * .7, .02 * e)]
        cl = np.array([.7, 1, .8, .5][: len(q)])[:, None, None] * np.ones((len(q), colunas, 1)) * cor_linho
        L = lathe_perfil((s * x0, j[1], j[2]), (s, 0, 0), q, colunas, linho, cl, forma, "rolo_linho")
        if _para_dentro_anel(L, (0, j[1], j[2])):
            L.inverter()
        out.append(L)
    for g in out:
        g.UV = g.UV[:, :, ::-1].copy()
        # rolo apertado: gira quase inteiro com o braço, sem amassar na junta do cotovelo
        W = pesos_da_pele(corpo, g.V, 24)
        k, l_ = corpo.i(lado + "ForeArm"), corpo.i(lado + "Arm")
        W[:, l_] += W[:, k] * .8
        W[:, k] *= .2
        g.W = W
    return out


def _para_dentro_anel(g, c):
    """Anel de seção fechada em volta do eixo X: a maior parte da área olha para longe do eixo."""
    C = g.centros()
    n = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
    d = C - np.array(c)
    d[:, 0] = 0
    return float((n * unit(d)).sum()) < 0


def gola(corpo, z_frente, z_tras, altura, folga, esp, sup, cor, colunas=20, y0=None, fenda=0., nome="gola", cy=.0, desce=.026):
    """Tira em pé em volta do pescoço, inclinada (frente mais baixa), com lábio e avesso. fenda: abertura na frente (m)."""
    th = np.linspace(0, 2 * np.pi, colunas, endpoint=False) + np.pi / colunas
    b = corpo.parte("tudo")
    from .malha import mais_longe
    k = .5 - .5 * np.cos(th)                                  # 0 frente, 1 nuca
    z = z_frente + (z_tras - z_frente) * liso(0, 1, k)
    niveis = [(-desce, -.001, .72), (0, .001, .9), (altura - .002, .0, 1.05), (altura, -.0008, 1.1), (altura - .001, -esp * 2, .8), (altura * .3, -esp * 2 - .001, .45)]
    P_ = []
    for dz, dr, _ in niveis:
        lin_ = []
        for a, zz, kk in zip(th, z, k):
            o = (0, cy, zz + min(dz, altura))
            r = mais_longe(b, o, (math.sin(a), -math.cos(a), 0), .16)
            r = r if np.isfinite(r) else .07
            lin_.append(r)
        lin_ = raio_convexo(th, np.minimum(np.array(lin_), np.median(lin_) * 1.35))
        r = lin_ + folga + dr
        P_.append(np.c_[np.sin(th) * r, cy - np.cos(th) * r, z + dz])
    c = np.array([x[2] for x in niveis])[:, None, None] * np.ones((len(niveis), colunas, 1)) * cor
    g = grade(np.array(P_), sup, np.clip(c, 0, 1), fechada=True, nome=nome)
    C = g.centros()
    n = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
    m = len(niveis) - 1
    fora = np.repeat(np.arange(m), colunas) < 2
    if (n[fora] * unit(C[fora] - np.array([0, cy, 0]))[:, :] * [1, 1, 0]).sum() < 0:
        g.inverter()
    if fenda:
        w = fenda * liso(altura * -.2, altura, g.V[:, 2] - np.interp(np.zeros(1), [0, 1], [z_frente, z_tras])) + .0015
        g = recortar(g, np.where(g.V[:, 1] < cy, abs(g.V[:, 0]) - w, 1.))
    g.W = pesos_da_pele(corpo, g.V, 12)
    return g


# ==========================================================================
# Cinto
# ==========================================================================
def cinto(raio, z, largura, esp, sup, cor, colunas=40, centro=(0, 0), nome="cinto", ondula=.002, th0=0., th1=2 * np.pi, dr=0., quina=1.25, leve=False, tomba=None):
    """Correia por cima da roupa: raio(theta, z). Volta inteira, ou de th0 a th1 (ponta solta por cima)."""
    volta = abs(th1 - th0 - 2 * np.pi) < 1e-6
    th = np.linspace(th0, th1, colunas, endpoint=not volta)
    zc = z + ondula * np.sin(2 * th + .7) + (0 if tomba is None else tomba(th))
    b = largura / 2
    r = np.maximum(np.maximum(raio(th, zc - b * .8), raio(th, zc + b * .8)), raio(th, zc)) + .001 + dr
    C = np.stack([centro[0] + np.sin(th) * r, centro[1] - np.cos(th) * r, zc], -1)
    N = np.stack([np.sin(th), -np.cos(th), 0 * th], -1)
    q = esp * .35
    pf = [(-b, 0), (-b, esp - q), (-b + q, esp), (b - q, esp), (b, esp - q), (b, 0)] if not leve else [(-b, 0), (-b * .96, esp), (b * .96, esp), (b, 0)]
    g = varrer(C, pf, N, sup, cor, fechada=volta, nome=nome)
    k = len(pf)
    m = np.array([.55, quina, .95, .95, quina, .55] if not leve else [.7, 1.05, 1.05, .7])
    if not volta or len(g.V) == k * colunas:
        pass
    # sombra na quina de dentro e quina gasta mais clara
    h = np.linalg.norm(g.V - _perto(g.V, C), axis=1)
    lado = abs(g.V[:, 2] - np.interp(_ang(g.V, centro), *_ord(th, zc)))
    g.cor = np.asarray(cor) * np.where(lado > b * .93, 1.18, .97)[:, None]
    del h, m
    return g


def _ang(V, c):
    return np.arctan2(V[:, 0] - c[0], -(V[:, 1] - c[1])) % (2 * np.pi)


def _ord(th, z):
    t = th % (2 * np.pi)
    o = np.argsort(t)
    return t[o], z[o]


def _perto(V, C):
    from scipy.spatial import cKDTree
    return C[cKDTree(C).query(V)[1]]


# ==========================================================================
# Calça
# ==========================================================================
def calca(corpo, lado, z_alto, z_baixo, colunas, zs, folga, sup, cores, dobras, semente=1, nome="calca", joelho=.0, some=None):
    """Perna: anéis horizontais em volta do eixo do osso. dobras: [(z, fundo m, largura m, inclinação m, fase)]
    com fase 0 = frente, pi = atrás; o vale fica do lado da fase."""
    from .malha import mais_longe
    q, k, t = corpo.junta[lado + "UpLeg"], corpo.junta[lado + "Leg"], corpo.junta[lado + "Foot"]
    zs = np.asarray(zs, float)
    eixo = np.array([[np.interp(z, [t[2], k[2], q[2]], [t[i], k[i], q[i]]) for i in (0, 1)] + [z] for z in zs])
    s = 1 if lado == "Left" else -1
    b = corpo.parte("perna_E" if s > 0 else "perna_D")
    th = np.linspace(0, 2 * np.pi, colunas, endpoint=False)
    R = np.array([[mais_longe(b, e, (math.sin(a) * s, -math.cos(a), 0), .25) for a in th] for e in eixo])
    R = np.where(np.isfinite(R), R, np.nanmedian(R))
    R = np.array([raio_convexo(th, r) for r in R])
    lim = np.array([e[0] * s - .003 for e in eixo])           # não passa do meio do corpo
    Z, T = np.meshgrid(zs, th, indexing="ij")
    ru = Ruido(semente, .16, 2)

    def rugas(Z, T):
        h = 0 * Z
        for zk, a, w, inc, fase in dobras:
            zz = zk + inc * np.cos(T - fase)
            m = .12 + .88 * (.5 + .5 * np.cos(T - fase)) ** 1.5
            u = (Z - zz) / w
            h = h + a / .01 * m * (1.0 * np.exp(-((u - 1) / .75) ** 2) - np.exp(-(u / .55) ** 2) + .8 * np.exp(-((u + 1) / .75) ** 2))
        return h
    h = .12 * ru(np.stack([np.sin(T) * .1, np.cos(T) * .1, Z], -1)) + rugas(Z, T)
    fg = folga(Z) if callable(folga) else folga
    r = R + fg + joelho * np.exp(-((Z - k[2]) / .09) ** 2) + .010 * h
    if some:                                                 # sob a saia a perna afina: (z onde começa, z do máximo, quanto)
        r = r - some[2] * liso(some[0], some[1], Z)
    dentro = np.sin(T) < -.2
    r = np.where(dentro, np.minimum(r, lim[:, None] / np.maximum(-np.sin(T), 1e-3)), r)
    P_ = np.stack([eixo[:, None, 0] + s * np.sin(T) * r, eixo[:, None, 1] - np.cos(T) * r, Z], -1)
    g = grade(P_, sup, _cor_prega(np.clip(h * .9, -1, 1), cores), fechada=True, nome=nome)
    if _para_dentro(g, eixo):
        g.inverter()
    zo = np.argsort(eixo[:, 2])

    def tinta(P, _c):                                        # a ruga desenhada fina, por cima da que a malha já tem
        cx, cy = (np.interp(P[:, 2], eixo[zo, 2], eixo[zo, k_]) for k_ in (0, 1))
        k_ = rugas(P[:, 2], np.arctan2((P[:, 0] - cx) * s, -(P[:, 1] - cy)))
        return _cor_prega(np.clip(k_ * .95, -1, 1), cores), .0030 * np.clip(k_, -1.6, 1.6)
    g.tinta = tinta
    g.W = pesos_da_pele(corpo, g.V, 10)
    return g


# ==========================================================================
# Remendo com ponto de cruz
# ==========================================================================
def remendo(superficie, centro, u, v, larg, alt, sup, cor, cor_linha, n=(5, 4), relevo=.0022, pontos=5, tam=.012, nome="remendo", torto=.04, linha="linho"):
    """Retalho assentado na malha `superficie` a partir do ponto `centro`, com lados u, v; ponto em cruz em volta."""
    b = superficie.bvh()
    u, v = unit(np.asarray(u, float)), unit(np.asarray(v, float))
    r = np.random.default_rng(5)

    def cai(p):
        q, nn, _ = perto(b, p)
        return q, nn
    a = np.linspace(-1, 1, n[0])
    c = np.linspace(1, -1, n[1])
    P_ = np.zeros((n[1] + 2, n[0] + 2, 3))
    for i, y in enumerate(np.r_[c[0], c, c[-1]]):
        for j, x in enumerate(np.r_[a[0], a, a[-1]]):
            o = 0 < i < n[1] + 1 and 0 < j < n[0] + 1
            q, nn = cai(np.asarray(centro) + u * x * larg / 2 * (1 + torto * y) + v * y * alt / 2 * (1 - torto * x))
            P_[i, j] = q + nn * (relevo if o else -.0008)
    cc = np.ones((*P_.shape[:2], 1)) * np.asarray(cor)
    cc[[0, -1]] *= .45
    cc[:, [0, -1]] *= .45
    g = grade(P_, sup, cc, nome=nome)
    n0 = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]]).sum(0)
    if n0 @ cai(np.asarray(centro))[1] < 0:
        g.inverter()
    ps = []
    if pontos:
        for k in range(4):
            for t in (np.arange(pontos if k % 2 == 0 else max(2, pontos - 1)) + .5) / (pontos if k % 2 == 0 else max(2, pontos - 1)) * 2 - 1:
                x, y = [(t, .93), (.93, t), (t, -.93), (-.93, t)][k]
                o = np.asarray(centro) + u * x * larg / 2 + v * y * alt / 2
                for s in (1, -1):
                    d = unit(u * s + v) * tam / 2 * r.uniform(.85, 1.15)
                    w = np.cross(cai(o)[1], unit(d)) * .0011
                    q = []
                    for e, dw in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        z, nn = cai(o + d * e)
                        q.append(z + nn * (relevo + .0012 if s > 0 else relevo + .0008) + w * dw)
                    f = Malha(np.array(q), [[0, 1, 2, 3]], None, linha, cor_linha)
                    if np.cross(q[1] - q[0], q[2] - q[0]) @ nn < 0:
                        f.inverter()
                    f.UV[0] = [(0, 0), (.0022, 0), (.0022, tam), (0, tam)]
                    ps.append(f)
    return g, (juntar(ps, nome + "_ponto") if ps else None)


# ==========================================================================
# Calçado virado: pé fechado em volume (sem dedo), sola e boca
# ==========================================================================
def calcado(corpo, lado, cano, folga, sola, sup, cor, tris, tris_sola=90, nome="bota", bico=.004, vincos=(), boca=None, larg_sola=.0015):
    """Bota ou sapato: o pé do corpo é refeito em volume (voxel), alisado, cortado em `cano` e assentado na sola."""
    import bpy
    from .malha import de_bpy
    from .corpo import LADOS
    s = LADOS[lado]
    a = corpo.alta
    c = a.centros()
    m = a.filtra((c[:, 2] < cano + .06) & (c[:, 0] * s > 0) & (a.sup == 0))
    m.W = None
    m.UV[:] = 0
    # o vão entre os dedos fecha: infla, refaz em voxel, desinfla
    from .corpo import _componente_maior
    m = tampar(_componente_maior(m))
    m.V += m.normais(1) * .007
    ob = m.para_bpy("pe")
    md = ob.modifiers.new("r", "REMESH")
    md.mode, md.voxel_size = "VOXEL", .0045
    g = de_bpy(ob, m)
    bpy.data.objects.remove(ob, do_unlink=True)
    g = _componente_maior(g)
    z = g.V[:, 2]
    g.alisar(10, .5, liso(.075, .045, z) * .9 + .1, borda=False)
    g.V += g.normais(2) * (folga - .007 + .003)
    # bico redondo e sola plana
    y = g.V[:, 1]
    yb = y.min()
    g.V[:, 2] = np.maximum(g.V[:, 2] + bico * liso(yb + .05, yb, y), sola)
    zt = g.V[:, 2]
    g.V[:, 2] = np.where(zt < sola + .012, sola + (zt - sola) * .4 + .000, zt)
    cor_v = np.tile(np.asarray(cor, float), (len(g.V), 1))
    n = g.normais(1)
    for (p, d, larg, fundo, ext) in vincos:                   # vinco: linha por p, direção normal d (no plano YZ)
        d = unit(np.asarray(d, float))
        q = (g.V - np.asarray(p)) @ d
        lat = np.exp(-(((g.V - np.asarray(p))[:, 0]) / ext) ** 2)
        onde = lat * (n[:, 2] > -.1) * (np.linalg.norm(g.V - np.asarray(p), axis=1) < ext * 1.6)
        g.V += n * (fundo * (np.exp(-((q - larg) / (larg * .8)) ** 2) + np.exp(-((q + larg) / (larg * .8)) ** 2) - 1.5 * np.exp(-(q / (larg * .5)) ** 2)) * onde)[:, None]
        cor_v *= (1 - .45 * np.exp(-(q / (larg * .5)) ** 2) * onde)[:, None]
    g.cor = cor_v * (1 - .35 * liso(sola + .02, sola, g.V[:, 2]))[:, None]
    corte = np.full(len(g.V), cano) if boca is None else boca(g.V)
    g.sup[:] = _s(sup)
    # contorno da sola (raio em volta do meio do pé) antes do corte
    bx = g.V[g.V[:, 2] < sola + .02]
    ce = np.array([(bx[:, 0].min() + bx[:, 0].max()) / 2, (bx[:, 1].min() + bx[:, 1].max()) / 2])
    g = recortar(g, corte - g.V[:, 2])
    g = recortar(g, g.V[:, 2] - sola * .6)
    b = reduzir(g, tris, uv=False)
    b = desdobrar(b, (b.centros()[:, 0] * s > ce[0] * s).astype(int))
    b.nome = nome
    nt = 20 if tris_sola >= 80 else 10
    from scipy.spatial import ConvexHull
    hp = bx[ConvexHull(bx[:, :2]).vertices][:, :2]            # contorno do pé no chão, por fora
    ct = reamostrar(np.c_[hp, 0 * hp[:, 0]], n=nt)[:, :2]
    if ((ct - np.roll(ct, 1, 0)) @ np.array([[0, 1], [-1, 0]]) * (ct - ce)).sum() < 0:
        ct = ct[::-1]
    d = np.roll(ct, -1, 0) - np.roll(ct, 1, 0)
    nl = unit(np.c_[d[:, 1], -d[:, 0]])
    nl = np.where(((nl * (ct - ce)).sum(1) < 0)[:, None], -nl, nl)
    P_ = [np.c_[ct + nl * (larg_sola + f), np.full(nt, zz)] for f, zz in ((-.0075, sola + .0042), (-.0005, sola + .0030), (.0005, sola * .55), (-.0010, .0))]
    kc = np.array([.7, 1.15, .7, .45])[:, None, None] * np.ones((4, nt, 1)) * cor
    so = grade(np.array(P_), sup, np.clip(kc, 0, 1), fechada=True, nome=nome + "_sola")
    if _para_dentro(so, np.c_[np.tile(ce, (4, 1)), np.linspace(sola, 0, 4)]):
        so.inverter()
    i0 = 3 * nt
    fu = Malha(so.V[i0: i0 + nt], [[0, k + 1, k, -1] for k in range(1, nt - 1)], None, sup, np.asarray(cor) * .85)
    if np.cross(fu.V[fu.F[0, 1]] - fu.V[0], fu.V[fu.F[0, 2]] - fu.V[0])[2] > 0:
        fu.inverter()
    fu.UV[:, :3] = fu.V[fu.F[:, :3]][:, :, :2]
    fu.ilha[:] = 1
    m = juntar([b, so, fu], nome)
    m.W = pesos_da_pele(corpo, m.V, 16, corpo.alta.V[:, 0] * s > 0)
    return m, g


def no(p, n, r, sup, cor):
    """Nó de couro ou cordão: bolota achatada de 24 triângulos."""
    n = unit(np.asarray(n, float))
    e1 = unit(np.cross(n, [0, 0, 1.] if abs(n[2]) < .9 else [1., 0, 0]))
    e2 = np.cross(n, e1)
    a = np.linspace(0, 2 * np.pi, 6, endpoint=False)
    A = [p + n * r * h + (e1 * np.cos(a)[:, None] * 1.25 + e2 * np.sin(a)[:, None]) * r * w for h, w in ((-.5, .5), (.05, 1.), (.6, .55))]
    g = grade(np.array(A), sup, np.array([[cor * .6] * 6, [cor * .9] * 6, [cor * 1.25] * 6]), fechada=True)
    t = Malha(A[-1], [[0, k, k + 1, -1] for k in range(1, 5)], None, sup, cor * 1.25)
    t.UV[:, :3] = np.stack([(t.V[t.F[:, :3]] - p) @ e1, (t.V[t.F[:, :3]] - p) @ e2], -1)
    m = juntar([g, t])
    m = limpar(m)
    # cada face olha para fora do miolo do nó (a tampa e os anéis nascem com voltas diferentes)
    ce, q = m.centros(), m.F[:, 3] >= 0
    A_, B_, C_ = m.V[m.F[:, 0]], m.V[m.F[:, 1]], m.V[m.F[:, 2]]
    vira = np.einsum("ij,ij->i", np.cross(B_ - A_, C_ - A_), ce - (p - n * r * .3)) < 0
    for k, idx in ((3, [2, 1, 0, 3]), (4, [3, 2, 1, 0])):
        f = vira & (q if k == 4 else ~q)
        m.F[f], m.UV[f] = m.F[f][:, idx], m.UV[f][:, idx]
    return m
