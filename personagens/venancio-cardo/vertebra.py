"""Vértebras do relicário das costas (visual atual e kits), por campo de distância.

Referencial de cada osso, em mm: origem no meio da base que encosta no pano; X = para o lado, Y = para cima (ao longo
da coluna), +Z = para fora do pano. A face encostada no pano não existe (ninguém vê).

  osso(tipo, i, tris, mat)   objeto novo, em metros, já reduzido: `tipo` = cervical | toracica | lombar, `i` = semente
"""
from __future__ import annotations


import numpy as np
from scipy.spatial import cKDTree

import volume as V
from volume import smax, smin

# meia largura do corpo, meia altura do corpo, altura do arco, meia envergadura dos transversos
MEDIDAS = {"cervical": (10.5, 9.0, 8.0, 21.5), "toracica": (12.5, 11.5, 9.0, 27.0), "lombar": (16.5, 12.5, 10.0, 34.5)}


def haste(P, pts, larg, esp, giro=0.0, quina=2.0, ref=(0, 0, 1)):
    """Processo ósseo: seção (larg x esp, meias medidas por ponto) que segue a curva `pts` e torce `giro` graus.
    `quina`: 2 = oval, 1,2 = losango de aresta viva. As pontas afinam sozinhas."""
    p = V.curva(np.asarray(pts, float), .5)
    s = np.linspace(0, 1, len(p))
    k = np.linspace(0, 1, len(larg))
    la, es = np.interp(s, k, larg), np.interp(s, k, esp)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.asarray(ref, float) - t * (t @ np.asarray(ref, float))[:, None]
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    b = np.cross(t, n)
    g = np.radians(np.interp(s, np.linspace(0, 1, np.size(giro)), np.atleast_1d(giro)))[:, None]
    n, b = n * np.cos(g) + b * np.sin(g), b * np.cos(g) - n * np.sin(g)
    q = np.stack([c.ravel() for c in P], 1)
    i = cKDTree(p).query(q)[1]
    d = q - p[i]
    u, v, w = np.abs((d * b[i]).sum(1)) / la[i], np.abs((d * n[i]).sum(1)) / es[i], np.abs((d * t[i]).sum(1)) / np.minimum(la, es)[i]
    r = (u ** quina + v ** quina + w ** quina + 1e-9) ** (1 / quina)
    return ((r - 1) * np.minimum(la, es)[i]).reshape(P[0].shape).astype(np.float32)


def campo(tipo, i, X, Y, Z):
    r = np.random.default_rng(700 + i)
    W, H, D, T = MEDIDAS[tipo]
    W, H, T = W * r.uniform(.96, 1.04), H * r.uniform(.96, 1.04), T * r.uniform(.965, 1.0)
    ax = np.abs(X)
    # corpo: carretel de cintura funda e lábio saliente em cima e embaixo
    y = Y / H
    c = .70 + .30 * np.clip(np.abs(y), 0, 1.1) ** 2.6
    d = (np.sqrt((X / W) ** 2 + ((Z - 1.5) / (D * .92)) ** 2) - c) * min(W, D) * .9
    d = smax(d, np.abs(Y) - H, 1.2)
    # lâminas: telhado que sobe dos lados até a raiz do espinhoso, mais estreito embaixo
    te = np.maximum(.55 * ax + .83 * (Z - D) - 4.6 + .02 * Y ** 2, np.maximum(ax - W * (.80 + .16 * y), 1.5 - Z))
    te = smax(te, np.maximum(Y - H * .62, -Y - H * .86), 2.2)
    d = smin(d, te, 2.0)
    for s in (-1, 1):
        P = (X * s, Y, Z)
        j = lambda a: r.uniform(-a, a)                                                  # noqa: E731
        # facetas articulares: as de cima em orelha, as de baixo curtas, montadas na vértebra seguinte
        d = smin(d, haste(P, [(W * .46, H * .35, D + 1), (W * .56, H * .90, D + 2.6), (W * .62, H * 1.26 + j(.8), D + 1.6)], [4.0, 3.8, 2.4], [3.0, 2.4, 1.5], -24, 2.4), 1.8)
        d = smin(d, haste(P, [(W * .40, -H * .45, D + 1), (W * .50, -H * .95, D + 1.4), (W * .52, -H * 1.22 + j(.8), D - .4)], [3.8, 3.4, 2.0], [2.8, 2.4, 1.6], 18, 2.4), 1.8)
        # transversos: nascem altos, afinam na garganta, torcem e acabam em cabeça pequena
        dy, dz = j(1.8), j(.8)
        if tipo == "cervical":
            a = [(W * .55, 2.0, D - 1), (T * .72, 1.0 + dy * .4, D - 1.5), (T, -2.5 + dy, D - 3 + dz)]
            d = smin(d, haste(P, a, [5.0, 3.0, 3.1, 3.0], [3.8, 2.4, 2.4, 2.4], [0, 35], 1.8), 2.6)
        elif tipo == "toracica":
            a = [(W * .55, 3.0, D), (T * .66, 6.6 + dy * .4, D + 1.6), (T, 9.5 + dy, D - .4 + dz)]
            d = smin(d, haste(P, a, [6.0, 3.4, 3.2, 4.4, 4.0], [4.2, 2.7, 2.6, 3.4, 3.0], [0, 50], 1.8), 2.8)
        else:
            a = [(W * .60, 2.0, D), (T * .66, 3.6 + dy * .4, D + .6), (T, 6.6 + dy, D - 2.4 + dz)]
            d = smin(d, haste(P, a, [6.4, 4.4, 4.6, 5.0, 3.8], [4.2, 2.4, 2.2, 2.4, 2.2], [0, 28], 1.7), 2.8)
        # chanfro do forame: sombra entre o corpo e o arco, por baixo do transverso
        d = smax(d, -haste(P, [(W * .62, -H * .36, D * .52), (W * 1.5, -H * .52, D * .40)], [3.2, 4.4], [2.3, 3.0]), .8)
    # espinhoso: lâmina de aresta viva que sai do telhado e cai em gancho
    x = r.uniform(-1.6, 1.6)
    P = (X, Y, Z)
    if tipo == "cervical":                                                              # curto, ponta em forquilha
        d = smin(d, haste(P, [(0, 2, D + 2), (x * .4, -4, D + 7), (x, -12.5, D + 8.6)], [3.6, 2.6, 2.3], [4.6, 3.8, 2.4], 0, 1.35), 2.2)
        for s in (-1, 1):
            d = smin(d, haste(P, [(x, -11, D + 8.4), (x + s * 3.4, -15.5, D + 8.2)], [2.1, 1.3], [2.1, 1.2]), 1.0)
    elif tipo == "toracica":                                                            # longo, telhando a de baixo
        q = r.uniform(-1.5, 1.5)
        d = smin(d, haste(P, [(0, 5, D + 2), (x * .3, -4, D + 9.5), (x * .8, -14, D + 12.4), (x, -23.5 + q, D + 10.6)], [4.2, 2.8, 2.4, 2.7, 2.2], [6.0, 5.0, 3.8, 3.2, 2.4], 0, 1.35), 2.4)
    else:                                                                               # machadinha: funda e reta, gume grosso
        d = smin(d, haste(P, [(0, 1, D + 1), (x * .5, -3, D + 7.5), (x, -7.5, D + 13)], [9.0, 8.4, 8.8, 7.0], [3.9, 2.3, 2.4, 2.9], [90, 90], 1.8, ref=(0, 1, 0)), 2.4)
    if r.random() < .3:                                                                 # lasca na ponta
        d = smax(d, (Z * .5 - Y * .8) - (D * .5 + 12.4 * .5 + {"cervical": 10.6, "toracica": 17.6, "lombar": 11}[tipo] * .8) + .8 * np.sin(X * 1.7), .3)
    return d + .22 * V.ruido(X.shape, 6, i)


def osso(tipo, i, tris, mat, nome=None):
    W, H, D, T = MEDIDAS[tipo]
    C = V.Caixa((-T - 5, -28 if tipo == "toracica" else -22, -2), (T + 5, H * 1.3 + 6, D + 18), .8)
    dz = V.malhar(campo(tipo, i, C.X, C.Y, C.Z), C, alisa=.55, escala_quina=1.8)
    z = dz.V[dz.F][:, :, 2]
    dz = dz.manter(z.max(1) > .0002)                                                    # sem a face do pano
    return V.reduzir(nome or f"vertebra_{i}", dz, tris, mat, angulo_vivo=46)
