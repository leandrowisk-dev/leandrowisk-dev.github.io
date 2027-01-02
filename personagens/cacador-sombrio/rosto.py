"""A idade na cara (44 anos), só na testa, nas pálpebras e debaixo dos olhos. Tudo em linhas abertas: nada à volta do olho.

    altura(P) -> metros (negativo = sulco), no descanso do modelo    | sombra(P) -> (sulco 0 a 1, olheira 0 a 1)
"""
import numpy as np

from campo import liso


def _olho():
    import fina as Fi
    V = Fi.forma_("olhos")[0]
    return V[V[:, 0] > 0].mean(0)


def _campos(P):
    o = _olho()
    x, u, z = P[:, 0], np.abs(P[:, 0]) - o[0], P[:, 2] - o[2]
    k = np.sign(x)
    fr = liso(-.045, -.075, P[:, 1])
    g = lambda d, l: np.exp(-(d / l) ** 2)  # noqa: E731
    # testa: três rugas quebradas, diferentes de um lado e do outro
    te = 0 * x
    for h, a, b, f, w in ((.0325, -.030, .036, .4, .8), (.0425, -.040, .030, 1.9, 1.), (.0525, -.026, .040, 3.2, .7)):
        meio = z - h - .0016 * np.sin(x * 95 + f) + 1.3 * x ** 2
        te = np.maximum(te, w * g(meio, .0012) * liso(a - .004, a + .008, x) * liso(b + .004, b - .008, x) * (.75 + .25 * np.sin(x * 160 + 2 * f)))
    # pálpebra de cima: prega funda e a pele a descair por fora
    pr = g(z - .0085 + 14 * u ** 2 + .10 * np.maximum(u, 0), .0010) * liso(.0175, .012, np.abs(u))
    cai = g(z - .0125 + 10 * u ** 2, .0030) * liso(-.006, .006, u) * liso(.022, .014, u)
    # olheira: um arco aberto, do canto de dentro para fora e para baixo, com a bolsa por cima
    arco = z + .0135 - 9 * (u - .003) ** 2 + .0007 * k
    vivo = liso(-.0185, -.012, u) * liso(.014, .004, u)
    ol = g(arco, .0013) * vivo
    bo = g(arco - .0038, .0026) * vivo
    return fr * te, fr * pr, fr * cai, fr * ol, fr * bo, fr * g(arco - .0015, .0055) * liso(-.020, -.012, u) * liso(.019, .004, u)


def altura(P):
    te, pr, cai, ol, bo, _ = _campos(P)
    return -.00055 * te - .00060 * pr + .00070 * cai - .00050 * ol + .00060 * bo


def sombra(P):
    te, pr, cai, ol, bo, larga = _campos(P)
    return np.clip(.55 * te + .75 * pr + .55 * ol, 0, 1), np.clip(larga, 0, 1)


def normal(P, n, passo=.0003):
    """A normal n com o relevo da idade."""
    t = np.cross(n, [0, 0, 1.])
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    b = np.cross(n, t)
    for d in (t, b):
        n = n - d * ((altura(P + d * passo) - altura(P - d * passo)) / (2 * passo))[:, None]
    return n / np.linalg.norm(n, axis=1, keepdims=True)
