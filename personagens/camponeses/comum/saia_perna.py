"""Saia comprida com dois ossos por perna, na frente e atrás (oito `sec_saia_*`): FE, FD, TE, TD (Frente/Trás, Esquerda/Direita),
cada um com 1 (em cima) e 2 (embaixo). Serve à Catarina e à Guiomar; as saias de quatro painéis continuam em `cabeca_pano.pesos_saia`.
Medidas em metros."""
from __future__ import annotations

import numpy as np

from .malha import liso, unit

QUADRO = {"FE": (1, -1), "FD": (-1, -1), "TE": (1, 1), "TD": (-1, 1)}
NOMES = [f"sec_saia_{k}{i}" for k in QUADRO for i in "12"]
# para fora de cada painel (x, y): a frente abre para a frente, com um pouco de lado
EIXOS = {f"sec_saia_{k}{i}": (sx * .42, sy * .907) for k, (sx, sy) in QUADRO.items() for i in "12"}
VOLTA = {f"sec_saia_{k}{i}": {("Left" if k[1] == "E" else "Right") + "UpLeg": .60 if k[0] == "F" else .45, "Hips": .40 if k[0] == "F" else .55} for k in QUADRO for i in "12"}


def ossos(x1, x2, yf, yt, z1, z2, zb):
    """[(nome, pai, cabeça, cauda, None)]. x1, x2: afastamento dos pivôs de cima e de baixo; yf, yt: (cima, baixo, barra) na frente e atrás."""
    L = []
    for k, (sx, sy) in QUADRO.items():
        y = yf if sy < 0 else yt
        a, b, t = (sx * x1, y[0], z1), (sx * x2, y[1], z2), (sx * (x2 + .02), y[2], zb)
        L += [(f"sec_saia_{k}1", "Hips", a, b, None), (f"sec_saia_{k}2", f"sec_saia_{k}1", b, t, None)]
    return L


def pesos(c, V, cy, z1, z2, meio=.140, lado=.160, coxa=.90, lados=.40, centro=None):
    """`meio`: largura da mistura entre as pernas, na linha do meio da frente e das costas; `lado`: a mistura entre frente e costas, nos
    lados. Acima do pivô o pano vai com o quadril e parte da coxa, como nas saias de quatro painéis. `centro`: ver `pesos_centro`."""
    if centro:
        return pesos_centro(c, V, cy, z1, z2, **{"lado": lado, "coxa": coxa, "lados": lados, **centro})
    x, y, z = V.T
    e = (z1 - z2) / .250
    q = lambda d: z1 + d * e  # noqa: E731
    ab = np.abs(np.degrees(np.arctan2(x, -(y - cy))))
    fr, tr = liso(100, 62, ab), liso(105, 145, ab)
    lad = lados + .30 * liso(q(.14), q(.02), z)
    cx0 = lad + (coxa - lad) * fr
    t1 = liso(q(.02), q(-.12), z) * (1 - fr) + liso(q(-.06), q(-.24), z) * fr
    t2 = liso(z2 + .095 * e, z2 - .095 * e, z)
    cx = cx0 * liso(q(.18), q(.02), z) * (1 - .55 * tr)
    k = liso(q(.02), q(-.12), z)
    cx = np.minimum(np.where(z < q(.02), cx * (1 - k) + (1 - t1) * k, cx), 1 - t1)
    m = meio / 2 * np.clip(.35 + .65 * np.abs(y - cy) / .12, .35, 1.)      # no meio da saia (barra por dentro) a troca é mais curta
    ex = liso(-m, m, x)
    ff = liso(lado / 2, -lado / 2, y - cy)
    w = {}
    for n, (sx, sy) in QUADRO.items():
        b = (ex if sx > 0 else 1 - ex) * (ff if sy < 0 else 1 - ff)
        w[f"sec_saia_{n}1"], w[f"sec_saia_{n}2"] = t1 * (1 - t2) * b, t1 * t2 * b
    return c.w(len(V), Hips=1 - t1 - cx, LeftUpLeg=cx * ex, RightUpLeg=cx * (1 - ex), **w)


def pesos_centro(c, V, cy, z1, z2, pre="sec_saia_", largura=.090, troca=.060, atras=None, lado=.160, coxa=.90, lados=.40, coxa_lado=.50, coxa_atras=.40):
    """Saia com uma coluna no meio: `<pre>FE` e `FD` seguem as coxas; `<pre>F` (meio da frente) e `<pre>T` (costas) só obedecem ao peso,
    e o pano cai entre as pernas em vez de armar em arco. `<pre>FF` e `<pre>TT`, se existirem, levam o meio abaixo de `z2`.
    `largura`: faixa toda do osso do meio; `troca`: a passagem de cada lado dela; `atras`: (largura, troca) das costas, se forem outras.
    `coxa_lado`, `coxa_atras`: quanto a `UpLeg` leva abaixo do pivô, nos lados e atrás de cada perna."""
    x, y, z = V.T
    e = (z1 - (z1 - .250 if z2 is None else z2)) / .250
    q = lambda d: z1 + d * e  # noqa: E731
    ax, ab = np.abs(x), np.abs(np.degrees(np.arctan2(x, -(y - cy))))
    faixa = lambda l_, t_: liso(l_ / 2 + t_, l_ / 2, ax)  # noqa: E731
    ff = liso(lado / 2, -lado / 2, y - cy)                   # 1 na frente, 0 atrás
    mf, mt = faixa(largura, troca) * ff, faixa(*(atras or (largura, troca))) * (1 - ff)
    fr, tr = liso(100, 62, ab), liso(105, 145, ab)
    la = np.clip(1 - fr - tr, 0, 1)
    ex = liso(-.045, .045, x)
    # quanto a coxa leva: acima do pivô como nas outras saias; abaixo, só nos lados e atrás; no meio, nada
    lad = lados + .30 * liso(q(.14), q(.02), z)
    cima = (lad + (coxa - lad) * fr) * (1 - .55 * tr) * liso(q(.18), q(.02), z) * (1 - .80 * (mf + mt))
    baixo = (coxa_lado * la + coxa_atras * tr) * (1 - mt) * (1 - mf)
    t1 = liso(q(.02), q(-.12), z) * (1 - fr) + liso(q(-.06), q(-.24), z) * fr
    t1 = t1 * (1 - mf) + liso(q(.04), q(-.14), z) * mf
    k = liso(q(.02), q(-.20), z)
    cx = np.minimum(np.where(z < q(.02), cima * (1 - k) + (baixo + (1 - t1) * (1 - mf - mt)) * k, cima), 1)
    s = np.minimum(t1, 1 - cx)
    t2 = 0 * z if z2 is None else liso(z2 + .095 * e, z2 - .095 * e, z)
    tem = lambda n: pre + n in c.ossos  # noqa: E731
    lf = ff * (1 - mf / np.maximum(ff, 1e-6))                # frente fora da faixa do meio
    w = {pre + "FE": s * lf * (x > 0), pre + "FD": s * lf * (x <= 0)}
    for n, m in (("F", s * mf), ("T", s * (1 - ff))):
        b = t2 if tem(n * 2) else 0
        w[pre + n] = m * (1 - b)
        if tem(n * 2):
            w[pre + n * 2] = m * b
    return c.w(len(V), Hips=1 - s - cx, LeftUpLeg=cx * ex, RightUpLeg=cx * (1 - ex), **w)


def colunas(vales, cristas, n):
    """n ângulos crescentes, um em cada vale e em cada crista; os que sobram ficam no meio dos vãos maiores."""
    a = np.sort(np.r_[vales, cristas])
    while len(a) < n:
        d = np.diff(np.r_[a, a[0] + 2 * np.pi])
        i = int(d.argmax())
        a = np.sort(np.r_[a, a[i] + d[i] / 2])
    return a[:n]


def alinhar(a, b):
    """Roda `b` (cíclico) até casar com `a`: a coluna k do alto desce para a coluna k da barra sem torcer."""
    n = len(a)
    b2 = np.r_[b, b + 2 * np.pi]
    k = min(range(n), key=lambda i: min(np.abs(b2[i:i + n] - a + s).sum() for s in (0, -2 * np.pi, 2 * np.pi)))
    r = b2[k:k + n]
    s = min((0, -2 * np.pi, 2 * np.pi), key=lambda s: np.abs(r + s - a).sum())
    return r + s


# ==========================================================================
# Poses de prova
# ==========================================================================
def soltar(ps, saias, pernas, teto, folga=.002, folga2=.010, desfaz=.8, alav2=.06):
    """O painel de cima abre só o que a coxa empurra; o de baixo volta à vertical (peso do pano) e abre se a canela pedir."""
    from . import pose as PO
    e1, e2 = ({k: v for k, v in EIXOS.items() if k[-1] == i} for i in "12")
    so, r = {}, {}
    r["barra"] = PO.soltar_saia(ps, saias, pernas, e1, soma_=so, voltas=40, teto=teto, folga=folga)
    Rq = ps.delta("Hips")[:3, :3]
    for o, e in e2.items():
        ps.girar(o, Rq @ np.cross([0, 0, -1.], np.array([*e, 0.])), -desfaz * so[o[:-1] + "1"])
    r["barra2"] = PO.soltar_saia(ps, saias, pernas, e2, voltas=40, alav=alav2, teto=teto, folga=folga2)
    return r


def no_chao(ps, graus, z_barra, piso=.012, amontoa=.45, minimo=.25):
    """Prova grosseira da saia pousada: gira os painéis e amontoa no chão o que sobra (na animação quem faz é comum/saia.py).
    graus: {"F": (cima, baixo), "T": (cima, baixo)} ou por painel ("FE")."""
    for k in QUADRO:
        a, b = graus.get(k) or graus[k[0]]
        o1, o2 = f"sec_saia_{k}1", f"sec_saia_{k}2"
        e = np.array([*EIXOS[o1], 0.])
        ps.girar(o1, np.cross([0, 0, -1.], e), a), ps.girar(o2, np.cross([0, 0, -1.], e), b)
        p = ps.cabeca(o2).copy()
        L = ps.rest[o2][2, 3] - z_barra
        n = max(minimo, min(1., (p[2] - piso) / (L * np.cos(np.radians(a + b)))))
        S = np.eye(4)
        S[:3, :3] = np.diag([1, 1, n]) + (1 - n) * amontoa * np.outer(e, [0, 0, -1.])
        S[:3, 3] = p - S[:3, :3] @ p
        ps.matriz(o2, S @ ps.M[o2])


def pousar(ps, saia, piso=.004, amontoa=.35, minimo=.5, voltas=4):
    """Saia que arrasta, com o quadril mais baixo: encurta cada painel de baixo ao longo da queda até a barra pousar em `piso` e abre
    para fora o que sobrou. Prova grosseira, como `no_chao`; na animação quem faz é comum/saia.py. Devolve a escala por painel."""
    c = ps.c
    r = {}
    z0 = saia.V[:, 2].min()
    for k in QUADRO:
        o = f"sec_saia_{k}2"
        w = saia.W[:, c.i(o)]
        q = saia.filtra(((w > .45) & (saia.V[:, 2] < z0 + .03))[np.maximum(saia.F, 0)].any(1))
        n = 1.
        for _ in range(voltas):
            falta = piso - ps.malha(q)[:, 2].min()
            if falta < .001:
                break
            p = ps.cabeca(o).copy()
            d = unit(ps.delta(o)[:3, :3] @ np.array([0, 0, -1.]))
            L = max((p[2] - piso + falta) / max(-d[2], .2), .05)
            f = max(1 - falta / max(-d[2], .2) / L, minimo / n)
            n *= f
            e = ps.delta("Hips")[:3, :3] @ np.array([*EIXOS[o], 0.])
            S = np.eye(4)
            S[:3, :3] = np.eye(3) - (1 - f) * np.outer(d, d) + (1 - f) * amontoa * np.outer(e, d)
            S[:3, 3] = p - S[:3, :3] @ p
            ps.matriz(o, S @ ps.M[ps.nome(o)])
        r[k] = round(n, 2)
    return r
