"""Bocas e emendas de pano: lábio com avesso na ponta de um tubo, tronco em grade emendado na casca dos ombros sem degrau,
anel de pele à vista (tornozelo) e tira que dá voltas no pulso. Medidas em metros."""
from __future__ import annotations

import numpy as np

from . import corpo as C, malha as M
from .malha import liso, unit


def labio(g, colunas, linha=-1, esp=.0025, fundo=.022, sup=None, cor=(.2, .2, .2), afunila=.0, nome="boca", quina=1.1, rolo=.0012):
    """Volta de pano na ponta de um tubo de `grade(fechada=True)`: engrossa `esp` e entra `fundo` por dentro. Usa os
    pesos do anel, então abre e fecha com ele. `afunila`: quanto o avesso fecha no fundo."""
    n = len(g.V) // colunas
    linha = linha % n
    a = np.arange(linha * colunas, (linha + 1) * colunas)
    viz = a + (-colunas if linha == n - 1 else colunas)
    A, B = g.V[a], g.V[viz]
    ce = A.mean(0)
    d = unit((A - B).mean(0)[None])[0]                       # para fora da boca
    ra = unit((A - ce) - ((A - ce) @ d)[:, None] * d)
    P_ = np.array([A, A + d * rolo - ra * esp * .5, A - ra * esp - d * .001, A - ra * (esp + afunila) - d * fundo])
    c = np.array([quina, 1.0, .62, .34])[:, None, None] * np.ones((4, colunas, 1)) * np.asarray(cor)
    o = M.grade(P_, sup or M.SUPS[g.sup[0]], np.clip(c, 0, 1), fechada=True, nome=nome)
    nn = np.cross(o.V[o.F[:, 1]] - o.V[o.F[:, 0]], o.V[o.F[:, 2]] - o.V[o.F[:, 0]])
    k = np.arange(len(o.F)) >= 2 * colunas                   # o avesso olha para o eixo
    if (nn[k] * (ce - o.centros()[k])).sum() < 0:
        o.inverter()
    if g.W is not None:
        o.W = np.tile(g.W[a], (4, 1))
    return o


def emendar(tronco, g, colunas, linha=0, centro=(0., 0.), z=None, normal=None):
    """A borda de baixo da casca (o contorno na altura `z`) vai para cima do anel `linha` da grade, com os pesos e as
    normais dele: duas malhas, um pano só. `normal`: (colunas, 3) ou None = média da grade com a radial."""
    anel = np.arange(linha * colunas, (linha + 1) * colunas)
    A, W = g.V[anel], g.W[anel]
    z = A[:, 2].mean() if z is None else z
    laco = [k for k in M.contornos(tronco) if abs(tronco.V[k][:, 2].mean() - z) < .05 and np.ptp(tronco.V[k][:, 0]) > .15]
    if not laco:
        raise RuntimeError("emendar: a casca não tem borda nessa altura")
    k = np.array(max(laco, key=len))
    ce = np.array(centro, float)
    ang = lambda V: np.arctan2(V[:, 0] - ce[0], -(V[:, 1] - ce[1])) % (2 * np.pi)  # noqa: E731
    ta = ang(A)
    o = np.argsort(ta)
    ta, A, W, N = ta[o], A[o], W[o], (g.normais()[anel] if normal is None else normal)[o]
    ta, A, W, N = np.r_[ta, ta[0] + 2 * np.pi], np.vstack([A, A[:1]]), np.vstack([W, W[:1]]), np.vstack([N, N[:1]])
    t = ang(tronco.V[k])
    t = np.where(t < ta[0], t + 2 * np.pi, t)
    i = np.clip(np.searchsorted(ta, t, "right") - 1, 0, colunas - 1)
    # no segmento, o ponto que tem o mesmo ângulo (corda, não arco)
    a, b = A[i, :2] - ce, A[i + 1, :2] - ce
    d = np.c_[np.sin(t), -np.cos(t)]
    na, nb = a[:, 0] * d[:, 1] - a[:, 1] * d[:, 0], b[:, 0] * d[:, 1] - b[:, 1] * d[:, 0]
    u = np.clip(na / np.where(abs(na - nb) < 1e-9, 1, na - nb), 0, 1)[:, None]
    tronco.V[k], tronco.W[k] = A[i] * (1 - u) + A[i + 1] * u, W[i] * (1 - u) + W[i + 1] * u
    for m in (tronco, g):
        if m.Nc is None:
            m.Nc = np.zeros_like(m.V)
    tronco.Nc[k] = unit(N[i] * (1 - u) + N[i + 1] * u)
    g.Nc[anel] = N[np.argsort(o)] if len(o) == colunas else N[:-1]
    return k


def anel_de_pele(c, lado, z0, z1, tris, cor):
    """Trecho nu da perna (tornozelo) entre z0 e z1, tirado da malha do corpo."""
    a = c.alta
    ce = a.centros()
    m = a.filtra((ce[:, 2] > z0) & (ce[:, 2] < z1) & (ce[:, 0] * C.LADOS[lado] > 0) & (a.sup == 0) & (abs(ce[:, 0]) < .30))
    m = C.ilhas_uv(C._uv_metros(C._componente_maior(m)))
    b = M.reduzir(m, tris, None)
    b = M.desdobrar(b, M.maioria(b, b.centros()[:, 1] > np.median(b.V[:, 1]), 2))
    b.cor[:] = cor
    b.nome = "tornozelo"
    return b


def voltas(centro, eixo, raio, passo, larg, esp, sup, cores, n=2, colunas=16, leve=False, nome="voltas"):
    """Fita que dá `n` voltas em hélice em volta de um eixo (pulso). raio(fi, t) -> m; passo: avanço por volta."""
    d = unit(np.asarray(eixo, float)[None])[0]
    e1 = unit(np.cross(d, [0, 1., 0])[None])[0]
    e2 = np.cross(d, e1)
    k = (9 if leve else colunas) * n + 1
    f = np.linspace(0, 2 * np.pi * n, k)
    s = (f / (2 * np.pi) - n / 2) * passo
    rd = e1 * np.cos(f)[:, None] + e2 * np.sin(f)[:, None]
    Q = np.asarray(centro) + d * s[:, None] + rd * np.array([raio(a, q) for a, q in zip(f, s)])[:, None]
    w = larg / 2
    pf = [(-w, -.0006), (-w * .92, esp), (0, esp * 1.35), (w * .92, esp), (w, -.0006)] if not leve else [(-w, -.0006), (-w * .9, esp), (w * .9, esp), (w, -.0006)]
    g = M.varrer(Q, pf, rd, sup, cores["base"], tampas=False, nome=nome)
    m = len(pf)
    fica = np.arange(len(g.F)) % m != m - 1                  # a face de baixo encosta no punho: não aparece
    g = M.Malha(g.V, g.F[fica], g.UV[fica], g.sup[fica], g.cor, None, g.ilha[fica], nome)
    t = np.array([.62, 1.05, .95, 1.05, .62] if not leve else [.62, 1.05, 1.05, .62])
    g.cor = np.clip(np.asarray(cores["base"]) * np.tile(t, k)[: len(g.V), None], 0, 1)
    return g


_ = liso
