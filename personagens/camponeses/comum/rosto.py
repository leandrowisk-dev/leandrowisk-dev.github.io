"""Rosto simples pintado por texel a partir de poucas alturas medidas na cabeça: pálpebra, cílio, olheira, sulcos, lábio,
barba por fazer. Serve a rostos irmãos (Martim e Pero). Medidas em metros."""
from __future__ import annotations

import numpy as np

from . import malha as M
from .malha import lin, liso


def pintar(base, queimado, vale, claro=None, z_olho=1.732, z_boca=1.664, z_queixo=1.620, x_olho=.0290, barba=None, forca_barba=.45, velho=.5, chapeu=None, mancha=None, semente=4, x_boca=.0225, lado_fundo=0):
    """Devolve tinta(P, cor). `velho`: 0..1, força das rugas; `chapeu`: altura acima da qual a pele é `claro`; `barba`: cor;
    `lado_fundo`: +1/-1 = bochecha de sulco mais fundo."""
    ru, rm = M.Ruido(semente, .006, 2), M.Ruido(semente + 3, .017, 2)
    zn = z_boca + .32 * (z_olho - z_boca)                    # ponta do nariz

    def tinta(P, _c):
        x, y, z = P.T
        n = len(x)
        t = lambda c_: np.tile(c_, (n, 1))  # noqa: E731
        g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731
        fr = liso(-.075, -.105, y)
        ax = abs(x)
        nariz = g(z, zn + .012, .022) * liso(-.146, -.160, y)
        maca = g(z, zn + .010, .020) * g(ax, .046, .020) * fr
        cor = M.mistura(t(base), t(queimado), np.clip(.80 * nariz + .60 * maca + .35 * liso(z_olho + .01, z_olho - .02, z) * fr, 0, 1))
        if chapeu is not None:
            cor = M.mistura(cor, t(claro), .75 * liso(chapeu - .006, chapeu + .006, z))
        if mancha is not None:
            cor = M.mistura(cor, t(mancha), .55 * liso(.55, .95, rm(P) + .25) * (z > z_queixo - .01))
        if barba is not None:
            linha = z_boca + .012 + .9 * np.maximum(ax - .028, 0)       # sobe para a costeleta
            ba = liso(linha + .006, linha - .008, z) * liso(z_queixo - .055, z_queixo - .025, z) * liso(-.030, -.062, y)
            ba = np.maximum(ba, g(z, z_boca + .0125, .0055) * g(x, 0, .024) * liso(-.12, -.135, y))
            ba = ba * (1 - .95 * g(x, 0, .0190) * g(z, z_boca, .0058))
            cor = M.mistura(cor, t(barba), np.clip(ba * (forca_barba + .30 * ru(P)), 0, 1))
        olho = g(z, z_olho, .0130) * g(ax, x_olho + .002, .018) * fr
        linha = g(z, z_olho + .0085, .0020) * g(ax, x_olho + .003, .015) * fr
        cilio = g(z - .06 * (ax - x_olho), z_olho + .0044, .0016) * g(ax, x_olho + .001, .0135) * fr
        olheira = g(z - .12 * (ax - x_olho), z_olho - .0135, .0032) * g(ax, x_olho, .013) * fr
        cor = cor * (1 - .30 * olho - .26 * linha - .60 * cilio - (.10 + .22 * velho) * olheira)[:, None]
        riso = g(ax - .0200 - .40 * (z_boca + .028 - z), 0, .0024) * liso(z_boca - .012, z_boca, z) * liso(z_boca + .033, z_boca + .020, z) * fr
        fundo = g(ax - .045 - .20 * (z_olho - .03 - z), 0, .0060) * liso(z_boca - .02, z_boca + .01, z) * liso(z_olho - .015, z_olho - .035, z) * fr      # bochecha funda
        k = 1 + .5 * (np.sign(x) == lado_fundo) * (lado_fundo != 0)
        testa = sum(g(z - .05 * ax + .0012 * np.sin(ax * 150), z_olho + dz, .0012) for dz in (.036, .047, .057)) * g(x, 0, .036) * fr
        franze = g(ax, .0075, .0014) * g(z, z_olho + .017, .007) * fr
        pe = sum(g(z - z_olho - s_ * (ax - .046), 0, .0011) for s_ in (-.45, .05, .55)) * liso(.046, .050, ax) * liso(.066, .056, ax) * fr
        cor = cor * (1 - velho * (.42 * riso * k + .20 * fundo * k + .26 * testa + .26 * franze + .24 * pe))[:, None]
        lab = g(z, z_boca, .0058) * g(x, 0, x_boca * .92) * liso(-.118, -.130, y)
        cor = M.mistura(cor, t(lin("#8A5243")), .42 * lab)
        cor = cor * (1 - .60 * g(z + .10 * np.maximum(ax - .010, 0), z_boca, .0012) * g(x, 0, x_boca) * liso(-.110, -.124, y))[:, None]
        cor = cor * (1 - .20 * g(z, z_boca - .0135, .0040) * g(x, 0, .014) * fr)[:, None]
        cor = M.mistura(cor, t(vale), .30 * liso(z_queixo - .005, z_queixo - .04, z) * liso(.0, -.05, y))
        return M.mistura(cor, t(queimado), .40 * liso(.070, .080, ax) * liso(z_boca, z_boca + .03, z))
    return tinta
