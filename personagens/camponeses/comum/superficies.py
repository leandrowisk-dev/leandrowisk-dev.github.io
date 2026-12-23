"""Desenho PROVISÓRIO das superfícies, por texel, em metros do pano: cor, altura (vira normal), rugosidade e
metal. O setor de Materiais troca estas funções pelas dele; os nomes são os do design (`sup`, `sup__variante`).

Cada função recebe x, y (m; y cresce para cima, o fio cai em -y) e cor (n,3 linear) e devolve
(cor, altura em m, rugosidade, metal)."""
from __future__ import annotations

import numpy as np

from .malha import Ruido, liso, mistura


def _h(i, j, k):
    """Sorteio repetível por célula, 0..1."""
    a = np.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453
    return a - np.floor(a)


def telha(x, y, larg, comp, linha, alt=1.0, onda=.12, fios=5, semente=0):
    """Mechas que se cobrem como telha. Devolve (altura 0..1, posição ao longo 0 raiz..1 ponta, fio 0..1)."""
    melhor, tt, ff = np.full(x.shape, -9.), np.zeros(x.shape), np.zeros(x.shape)
    j0 = np.floor(y / linha)
    n = int(np.ceil(comp * 1.25 / linha))
    for dj in range(-1, n + 1):
        j = j0 + dj
        desl = _h(j, 3, semente) * larg
        i0 = np.floor((x - desl) / larg)
        for di in (-1, 0, 1):
            i = i0 + di
            a, b, c, e = (_h(i, j, semente + k) for k in (1, 2, 5, 8))
            L = comp * (.8 + .45 * a)
            yt = (j + .7 * b) * linha + linha * .4
            t = (yt - y) / L
            w = larg * (.62 + .30 * c) * (1 - .62 * liso(.45, 1.0, t))
            xc = desl + (i + .5 + .45 * (e - .5)) * larg + larg * onda * np.sin(6.3 * a + t * (4 + 3 * c)) * (1.2 * t + .2) * 2 + larg * .7 * (b - .5) * t
            s = (x - xc) / w
            ok = (abs(s) < 1) & (t > 0) & (t < 1)
            h = np.maximum(1 - s * s, 0) ** .6 * liso(1.02, .82, t) * (.55 + .45 * liso(0, .3, t)) + .75 * t + .25 * e
            h = np.where(ok, h, -9)
            m = h > melhor
            f = .5 + .5 * np.sin((s * fios + .5 * np.sin(t * 7 + 6 * c)) * np.pi + 6 * e)
            melhor, tt, ff = np.where(m, h, melhor), np.where(m, t, tt), np.where(m, f, ff)
    vazio = melhor < -8
    return np.where(vazio, 0, melhor / 1.9) * alt, np.where(vazio, 0, tt), np.where(vazio, 0, ff)


def velo(x, y, cor, p):
    from .malha import lin
    r, m, q = (lin(p["velo"][k]) for k in ("raiz", "meio", "ponta"))
    h, t, f = telha(x, y, .027, .078, .021, fios=4.0, onda=.13)
    base = mistura(np.tile(r * .62, (len(x), 1)), np.tile(m, (len(x), 1)), liso(.16, .60, h))
    base = mistura(base, np.tile(q, (len(x), 1)), liso(.55, .92, h) * .9)
    base = base * (1 - .15 * (1 - f) * liso(.05, .4, t))[:, None]
    ref = cor / np.maximum(m, 1e-3)                          # a cor do vértice traz a sombra grande e o gasto
    return base * np.clip(ref, 0, 1.15), h * .0085 + f * .0004, .95, 0


def velo_mecha(x, y, cor, p):
    """Mecha solta do velo: fios grossos ao longo dela, sulco escuro entre eles."""
    n = Ruido(12, .0085, 2, 2)(np.c_[x + .0022 * np.sin(y * 95), y * .09])
    k = liso(-.55, .55, n)
    return cor * (.80 + .34 * k)[:, None], k * .0014, .95, 0


def fio(x, y, cor, larg=.0034, seme=2, esc=.62, alt=.0009, rug=.72):
    """Cabelo: fios ao longo de y."""
    n = Ruido(seme, larg * 2.2, 2, 2)(np.c_[x + .0012 * np.sin(y * 90), y * .06])
    k = .5 + .5 * n
    return cor * (1 - esc * (1 - k))[:, None] * (1 + .25 * liso(.75, 1.0, k))[:, None], k * alt, rug, 0


def sarja(x, y, cor, passo=.0026, forca=.10, rug=.96, manchas=.05):
    """Lã em diagonal: fio fino, a 30%, com variação larga de tom."""
    d = .5 + .5 * np.sin((x + y) / passo * 2 * np.pi) * (.7 + .3 * np.sin((x - y) / passo * 2 * np.pi))
    n = Ruido(21, .05, 3, 2)(np.c_[x, y])
    f = Ruido(22, .006, 2, 2)(np.c_[x, y])
    return cor * (1 - forca * (1 - d) + manchas * n + .035 * f)[:, None], d * .00022 + .00015 * f, rug, 0


def trama(x, y, cor, passo=.0024, forca=.13, rug=.95):
    """Pano aberto: fio na vertical e na horizontal."""
    a, b = np.sin(x / passo * 2 * np.pi), np.sin(y / passo * 2 * np.pi)
    d = np.where(np.sign(np.sin(x / passo * np.pi) * np.sin(y / passo * np.pi)) > 0, abs(a), abs(b))
    n = Ruido(31, .045, 3, 2)(np.c_[x, y])
    f = Ruido(32, .004, 2, 2)(np.c_[x * 3, y])
    return cor * (1 - forca * (1 - d) + .05 * n + .05 * f)[:, None], d * .0003, rug, 0


def couro(x, y, cor, rug=.6):
    n, f = Ruido(41, .030, 3, 2)(np.c_[x, y]), Ruido(42, .0030, 2, 2)(np.c_[x, y])
    return cor * (1 + .13 * n + .06 * f)[:, None], .00012 * f + .0002 * n, rug + .05 * n, 0


def pele(x, y, cor, rug=.6):
    n, f = Ruido(51, .022, 3, 2)(np.c_[x, y]), Ruido(52, .0028, 2, 2)(np.c_[x, y])
    return cor * np.c_[1 + .05 * n + .02 * f, 1 + .07 * n + .03 * f, 1 + .07 * n + .03 * f], .00006 * f, rug + .04 * n, 0


def madeira(x, y, cor, rug=.7):
    n = Ruido(61, .006, 3, 2)(np.c_[x, y * .07])
    return cor * (1 + .22 * n)[:, None], .0002 * n, rug, 0


def palha(x, y, cor, rug=.7):
    """Trança: o relevo grande vem da malha; aqui só o cruzado da fibra."""
    a = .5 + .5 * np.sin((x + 2.2 * abs(((y / .012) % 1) - .5) * .012) / .0052 * 2 * np.pi)
    f = Ruido(71, .003, 2, 2)(np.c_[x, y * 2])
    return cor * (.80 + .22 * a + .06 * f)[:, None], a * .0006, rug, 0


def ferro(x, y, cor, rug=.32, metal=1.0, martelo=.016):
    n, f = Ruido(81, martelo * 1.6, 1, 2)(np.c_[x, y]), Ruido(82, .05, 2, 2)(np.c_[x, y])
    return cor * (1 + .08 * f + .04 * n)[:, None], n * .00022, rug + .06 * f, metal


def fosco(x, y, cor, rug=.8):
    return cor, 0 * x, rug, 0


def tabela(paleta):
    """nome da superfície -> função(x, y, cor)."""
    t = {"velo": lambda x, y, c: velo(x, y, c, paleta), "velo__mecha": lambda x, y, c: velo_mecha(x, y, c, paleta), "cabelo": fio, "ruivo": sarja, "castanho": lambda x, y, c: trama(x, y, c, .0032, .16, .96), "aveia": lambda x, y, c: trama(x, y, c, .0030, .15),
         "linho": lambda x, y, c: trama(x, y, c, .0019, .12, .92), "couro": couro, "couro__camurca": lambda x, y, c: couro(x, y, c, .85), "pele": pele, "madeira": madeira, "palha": palha,
         "farinha": lambda x, y, c: trama(x, y, c, .0026, .10, .93), "codea": lambda x, y, c: sarja(x, y, c, .0036), "fuligem": lambda x, y, c: trama(x, y, c, .0034, .06, .94), "couro__chamuscado": lambda x, y, c: couro(x, y, c, .88),
         "palha__cana": lambda x, y, c: (madeira(x, y, c, .42)[0] ** 1.0, 0 * x, .42, 0), "olhos": lambda x, y, c: fosco(x, y, c, .15), "ferro": ferro,
         "ferro__fio": lambda x, y, c: ferro(x, y, c, .17, 1.0, .1), "ferro__aco": lambda x, y, c: ferro(x, y, c, .26, 1.0, .05), "ferro__olho": lambda x, y, c: ferro(x, y, c, .48, .92, .018)}

    def acha(nome):
        return t.get(nome) or t.get(nome.split("__")[0]) or fosco
    return acha
