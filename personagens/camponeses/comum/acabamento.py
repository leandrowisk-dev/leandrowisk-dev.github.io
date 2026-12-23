"""Acabamentos da quarta dupla: rosto de mulher por cima do rosto comum, fresta tapada entre duas camadas e avesso da manga curta."""
from __future__ import annotations

import numpy as np

from . import malha as M
from .malha import liso


def mulher(tinta, labio, zb, x_boca, corado, z_olho, x_olho, forca=.75, cilio=.55):
    """Por cima do rosto comum: lábio cheio na cor dela, maçã corada e cílio no canto de fora."""
    g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731

    def f(P, c):
        cor = tinta(P, c)
        x, y, z = P.T
        n, ax = len(x), abs(x)
        fr = liso(-.075, -.105, y)
        w = np.clip(1 - (ax / x_boca) ** 2, 0, 1) ** .6
        lab = liso(1.15, .75, abs(z - zb + .0012) / np.maximum(.0098 * w, 1e-4)) * liso(-.118, -.130, y)
        cor = M.mistura(cor, np.tile(labio * [.95, .78, .76], (n, 1)), forca * lab)
        cor = cor * (1 - .62 * g(z + .10 * np.maximum(ax - .012, 0), zb, .0012) * g(x, 0, x_boca * .95) * liso(-.110, -.124, y))[:, None]
        cor = M.mistura(cor, np.tile(corado, (n, 1)), .28 * g(z, z_olho - .030, .015) * g(ax, .046, .016) * fr)
        cor = cor * (1 - cilio * g(z - .10 * (ax - x_olho), z_olho + .0056, .0019) * liso(x_olho - .012, x_olho + .004, ax) * liso(x_olho + .021, x_olho + .015, ax) * fr)[:, None]
        return cor
    return f


def tapa_fresta(A, B, sup, cor, eixo, nome):
    """Tira fechada entre dois anéis de pontos casados (A na borda do pano, B na camada de dentro): por ali não se vê o avesso.
    A face olha para fora e para baixo, a favor de quem espia a borda."""
    G = np.array([A, B])
    m = M.grade(G, sup, np.array([.9, .55])[:, None, None] * np.ones((2, len(A), 1)) * cor, fechada=True, nome=nome)
    d = np.asarray(eixo, float)
    n = np.cross(m.V[m.F[:, 1]] - m.V[m.F[:, 0]], m.V[m.F[:, 2]] - m.V[m.F[:, 0]])
    if (n @ d).sum() < 0:
        m.inverter()
    return m


def avesso_manga(g, nm, sup, cor, leve):
    """O lado de dentro vai anel por anel, até onde o olho alcança."""
    n = len(g.V) // nm
    N = g.normais()
    if (N[-nm:] * (g.V[-nm:] - g.V[-nm:].mean(0))).sum() < 0:
        N = -N
    ls = [n - 1, n - 1, *range(n - 2, max(n - (4 if leve else 10), 0), -1)]
    G = np.array([g.V[i * nm:(i + 1) * nm] - N[i * nm:(i + 1) * nm] * ((0, .0060, .0095)[min(k, 2)] if leve else .0030 * (k > 0)) for k, i in enumerate(ls)])
    q = np.interp(np.arange(len(ls)), [0, 1, 2, len(ls) - 1], [1.1, 1., .75, .35])
    o = M.grade(G, sup, np.clip(q[:, None, None] * np.ones((len(ls), nm, 1)) * cor * 1.3, 0, 1), fechada=True, nome="manga_boca")
    F = o.F[nm * 2:]
    nn = np.cross(o.V[F[:, 1]] - o.V[F[:, 0]], o.V[F[:, 2]] - o.V[F[:, 0]])
    if (nn * (o.centros()[nm * 2:] - np.repeat(G[2:].mean(1), nm, 0)[:len(F)])).sum() > 0:
        o.inverter()
    o.W = np.vstack([g.W[i * nm:(i + 1) * nm] for i in ls])
    return o


def costura(tronco, mg, nm, j):
    """`roupa.costurar`, e cada quina do anel da manga ganha um ponto do tronco: sem isso a corda abre um risco."""
    from .roupa import costurar
    k = costurar(tronco, mg, nm, j)
    for i in range(nm, 2 * nm):
        q = k[np.linalg.norm(tronco.V[k] - mg.V[i], axis=1).argmin()]
        tronco.V[q], tronco.W[q], tronco.Nc[q] = mg.V[i], mg.W[i], mg.Nc[i]
    return k


def tabela_da_prega(sa, z0, z1):
    """Altura da prega (-1 a 1) lida numa tabela (ângulo, z): serve à pintura por texel."""
    from scipy.interpolate import RegularGridInterpolator
    a, zs = np.linspace(-np.pi, np.pi, 361), np.linspace(z0, z1, 60)
    A, Z = np.meshgrid(a, zs, indexing="ij")
    t = np.clip((sa.zt - Z) / (sa.zt - sa.zbarra(A)), 0, 1)
    f = RegularGridInterpolator((a, zs), sa(A, t)[1], bounds_error=False, fill_value=None)
    return lambda x, z: f(np.stack([x, np.clip(z, z0, z1)], -1))


def olho_ao_canto(o, lado=.0048, alto=.0022, fundo=.0045):
    """A borda da calota do olho vai para fora e para trás, por baixo das pálpebras: sem isso o canto mostra o escuro da cabeça."""
    b = np.unique(np.concatenate([np.asarray(k) for k in M.contornos(o)]))
    d = o.V[b] - o.V.mean(0)
    d[:, 1] = 0
    d /= np.linalg.norm(d, axis=1)[:, None]
    fora = d[:, 0] * np.sign(o.V[:, 0].mean())
    k = np.where(fora > 0, 1., .80)                          # no canto do nariz a pálpebra é rasa: menos
    o.V[b] += np.c_[d[:, 0] * lado * k, fundo * np.maximum(fora, 0), d[:, 2] * alto]
    return o
