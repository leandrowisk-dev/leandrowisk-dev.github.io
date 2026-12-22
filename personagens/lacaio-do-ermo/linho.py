"""Tira de linho cinza que fecha a capa: volta na gola, nó na frente e duas pontas (mm)."""
import math

import numpy as np

from campo import cap, cava, curva, el, gauss, haste, liso, nuvem, quadro, smax, smin, tubo
from capa import GOLA

NO = np.array([0.0, -113.0, 1349.0])


def _volta(th):
    """Linha do meio da faixa em volta da gola: baixa na frente, onde entra no nó."""
    si, co = np.sin(th), np.cos(th)
    f = np.clip(co, 0, 1)
    r = 80.0 + 3.0 * np.sin(2 * th + .8) + 11 * f ** 3
    z = 1403 - 40 * f ** 1.6 + 2.5 * np.sin(3 * th + .5)
    return np.stack([r * si, -r * co, z], -1)


def _faixa(alta):
    """Faixa de 45 de altura, dobrada em três pregas que correm para o nó."""
    n, m = 420, 40
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    c = _volta(th)
    ra = np.stack([np.sin(th), -np.cos(th), 0 * th], 1)
    junto = np.maximum(gauss(th, .42), gauss(th - 2 * math.pi, .42))        # franze perto do nó
    P, R = [], []
    for w in np.linspace(-1, 1, m):
        alto = (22.5 if w > 0 else 12.0) * w * (1 - .36 * junto)
        # deita sobre a capa embaixo, sobe junto do pescoço em cima
        fora = np.where(w < 0, 16.0 * w * w, -7.0 * w * w)
        dobra = np.zeros(n)
        if alta:
            fase = w * 4.6 + .55 * np.sin(2 * th + 1) + .3 * np.sin(5 * th)
            dobra = 2.3 * np.abs(np.sin(fase * math.pi / 2)) - 1.2 + junto * 1.4 * np.sin(w * 11 + th * 2)
        P.append(c + ra * (fora + dobra)[:, None] + np.c_[0 * th, 0 * th, alto])
        R.append(np.full(n, 4.3 if not alta else 3.2))
    return np.concatenate(P), np.concatenate(R)


def _trilha(k):
    """Ponta k (0 = esquerda dele, 420; 1 = direita, 370): linha do meio, do nó para baixo.
    Sai do nó por cima da quebra da capa e cai a prumo dentro do V."""
    s = 1 if k == 0 else -1
    fim = 1337 - (420 if k == 0 else 370) + 14
    pts = [(s * 5, -116, 1338), (s * 8, -148, 1319), (s * 9, -171, 1294), (s * 11, -180, 1255), (s * 15, -175, 1180), (s * 21, -163, 1080), (s * 25, -152, fim)]
    return np.array(pts, float)


LARG = 35.0


def _ponta(k, alta):
    c = curva(_trilha(k), 2.2)
    a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    L = a[-1]
    t, nn, bb = quadro(c, (0, -1, .001))
    larg = np.interp(a / L, [0, .10, .30, .62, 1], [12, 13, 16, 26, LARG])
    s = 1 if k == 0 else -1
    P, R = [], []
    for w in np.linspace(-1, 1, 53):
        x = larg * w
        # pregas nascem no nó e morrem para baixo; a borda vira um pouco
        pr = 5.6 * np.cos(w * 2.6 * math.pi + .8 * s) * liso(.75, .06, a / L) + 6.0 * np.cos(w * 1.3 * math.pi + s * .9 + a / 95) * liso(.05, .45, a / L)
        if alta:
            pr = pr + 1.0 * np.cos(w * 5.2 * math.pi + a / 60) * liso(.5, .02, a / L)
        esp = np.full(len(a), 2.9)
        if alta:                                                  # bainha dobrada nas beiras e na barra
            esp = esp + .9 * (abs(w) > .86) + .9 * (a > L - 12) - .5 * ((abs(w) > .80) & (abs(w) < .85))
        atras = -6.0 * (k == 1) * liso(.02, .10, a / L) * liso(.8, .4, a / L)  # a direita passa por baixo
        inclina = s * w * 9.0
        P.append(c + bb * x[:, None] + nn * (pr + atras + inclina)[:, None])
        R.append(esp)
    P = np.concatenate(P)
    # barra cortada levemente enviesada
    return P, np.concatenate(R)


_M = {}


def _pts(chave, f):
    if chave not in _M:
        _M[chave] = f()
    return _M[chave]


def volta(P, alta=False):
    d = nuvem(P, *_pts(("v", alta), lambda: _faixa(alta)), k=6)
    return smin(d, no(P, alta), 4)


def no(P, alta=False):
    """Nó cuidado de 55 x 45 x 30: laço que passa por cima, com a faixa entrando dos dois lados."""
    q = P - NO.astype(np.float32)
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    d = el(q, (0, 2, 0), (27, 14.0, 20.0))
    # orelhas: a faixa que entra
    for s in (-1, 1):
        d = smin(d, haste(q, [(s * 50, 25, 9, 16, 6), (s * 34, 12, 5, 15, 7), (s * 18, 3, 2, 14, 9)], ref=(0, 0, 1)), 6)
    # volta que abraça por cima, em diagonal
    e = np.linspace(0, 2 * math.pi, 160)
    cx = np.stack([3 + 6.0 * np.sin(e), -2.0 - 15.0 * np.cos(e), 0 + 21.5 * np.sin(e)], 1)
    for u in np.linspace(-1, 1, 15):
        desl = np.array([12.0 * u, 0, -4.0 * u])
        ab = np.cos(u * 1.2) * 2.2
        esc = np.array([1, 1 - .10 * u * u, 1 - .07 * u * u])
        pr = 1.5 * np.sin(u * 7.5) if alta else 0
        dd = nuvem(q, cx * esc + desl, np.full(160, 2.4 + ab + pr), k=2)
        d = smin(d, dd, 1.2 if alta else 3)
    if alta:
        d = d + .8 * np.sin((x * .35 + z) * .62) * liso(27, 20, np.abs(x)) * liso(6, 14, np.abs(x - 6))
    return d


def ponta(k):
    def f(P, alta=False):
        return nuvem(P, *_pts((k, alta), lambda: _ponta(k, alta)), k=6)
    return f


CAIXA_VOLTA = ((-112, -146, 1304), (112, 108, 1432))
CAIXA_PONTA = ((-80, -210, 900), (80, -92, 1356))
