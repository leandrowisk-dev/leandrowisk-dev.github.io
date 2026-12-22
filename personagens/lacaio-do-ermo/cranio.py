"""Crânio com mandíbula do Lacaio (boca fechada), por campo de distância.

Espaço local em mm: x para a esquerda dele, y para trás, z para cima; origem no centro da
abóbada. No corpo, a origem fica em CENTRO. Alto do crânio z +68, queixo z -147.
"""
import math

import numpy as np

from campo import (cap, caixa, cava, curva, el, eixos, gauss, haste, liso, nuvem, ruido, smax, smin, tubo, une)

CENTRO = np.array([0.0, -36.0, 1552.0])
ORBITA = np.array([31.0, -80.0, -37.0])          # centro da boca da órbita esquerda
RISCO_X = 20.0                                  # meia largura acesa
RISCO_TINTA = 8.0


def _esp(P):
    q = P.copy()
    q[:, 0] = np.abs(q[:, 0])
    return q


def arcada(t, larg, frente, fundo):
    """Curva dos dentes: t em -1..1 (molar direito a molar esquerdo), em planta."""
    a = np.asarray(t) * math.radians(88)
    x = larg * np.sign(a) * np.abs(np.sin(a)) ** 0.86
    y = frente + (fundo - frente) * (1 - np.cos(a) ** 0.95)
    return x, y


def _dentes(P, z_gengiva, z_ponta, larg, frente, fundo, larguras, fino, vao=0.35):
    """Coroas lado a lado sobre a arcada: cada uma um bloco boleado com a face um pouco bojuda."""
    ts = np.linspace(0, 1, 400)
    x, y = arcada(ts, larg, frente, fundo)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
    d = np.full(len(P), 50.0, np.float32)
    zm, h = (z_gengiva + z_ponta) / 2, abs(z_gengiva - z_ponta) / 2
    pos = 0.0
    for k, w in enumerate(larguras):
        t = np.interp(pos + w / 2, s, ts)
        pos += w
        cx, cy = arcada(np.array([t]), larg, frente, fundo)
        dx, dy = np.array(arcada(np.array([t + .01]), larg, frente, fundo)) - np.array(arcada(np.array([t - .01]), larg, frente, fundo))
        tx = np.array([dx[0], dy[0], 0.0])
        tx /= np.linalg.norm(tx)
        R = np.stack([tx, np.array([-tx[1], tx[0], 0.0]), [0, 0, 1.0]])
        e = fino if k < 3 else fino * (1.25 if k < 5 else 1.6)
        alt = h * (1.0 if k != 2 else 1.08)
        d = smin(d, caixa(P, (cx[0], cy[0], zm), (w / 2 - vao / 2, e, alt), min(w / 2, e) * .62, R), .5)
    return d


def orbitas(q):
    """Vão da órbita (q espelhado): quadrado boleado de 40 x 34, caído para fora, que afunila para dentro."""
    c, s = math.cos(math.radians(11)), math.sin(math.radians(11))
    prof = np.clip((q[:, 1] - ORBITA[1]) / 44.0, -.6, 1.0)
    cx = ORBITA[0] - 11.0 * np.clip(prof, 0, 1)
    x, z = q[:, 0] - cx, q[:, 2] - (ORBITA[2] + 1.5 * np.clip(prof, 0, 1))
    u, w = x * c - z * s, x * s + z * c
    esc = 1 - .50 * np.clip(prof, 0, 1) ** 1.4 + .16 * np.clip(-prof, 0, 1)
    a, b = 20.0 * esc, 17.0 * esc
    r = ((np.abs(u) / a) ** 3.4 + (np.abs(w) / b) ** 3.4 + 1e-9) ** (1 / 3.4)
    return smax((r - 1) * b, q[:, 1] - (ORBITA[1] + 42.0), 5.0)


def _parede():
    """Parede de fora da órbita (asa do esfenoide): fecha a vista lateral."""
    p, r = [], []
    for u in np.linspace(0, 1, 30):
        for w in np.linspace(-1, 1, 26):
            y = -76 + 48 * u
            p.append((50.0 - 20 * u - 1.5 * w * w, y, -37 + 17 * w * (1 - .25 * u)))
            r.append(3.7)
    return np.array(p), np.array(r)


def nariz(q):
    z = q[:, 2]
    t = np.clip((z + 80.0) / 31.0, 0, 1)                       # 0 no pé, 1 no alto
    larg = 12.6 * np.sqrt(np.clip(1 - t ** 1.7, 0, 1)) * (.72 + .28 * np.clip(1 - 1.4 * t, 0, 1)) + 1.6
    pe = -80.0 + 4.5 * gauss(q[:, 0], 3.2)                     # dois lobos e a espinha no meio
    return smax(smax(q[:, 0] - larg, np.maximum(z + 49.0, pe - z), 1.5), q[:, 1] + 52.0, 4.0)


ESCALA = np.array([1.0, 0.945, 0.985], np.float32)          # acerto final: 185 de fundo x 215 de alto


def base(P, dentes=True):
    """Crânio sem o relevo fino. dentes=False: faixa lisa (molde da malha baixa)."""
    P = P / ESCALA
    q = _esp(P)
    # abóbada
    d = une(30, el(q, (0, 8, 0), (67.5, 84, 68)), el(q, (0, -42, -3), (50, 46, 54)))
    d = smin(d, el(q, (25, 30, 2), (45, 50, 46)), 30)          # bossas parietais: mais larga atrás
    d = smin(d, el(q, (0, 56, -10), (48, 37, 36)), 26)          # occipital
    d = smin(d, el(q, (30, 2, -36), (32, 36, 24)), 16)          # base do temporal
    d = smin(d, el(q, (0, 6, -42), (34, 44, 22)), 14)
    # têmpora achatada; a borda do corte é a linha temporal
    d = cava(d, el(q, (92, -38, -14), (39, 50, 44)), 5)
    d = cava(d, el(q, (112, 14, 6), (46, 74, 44)), 6)
    # face: maxila, corpo da maçã, base do nariz
    face = une(14, el(q, (0, -62, -46), (30, 30, 34)), el(q, (0, -66, -82), (31, 30, 18)))
    face = smin(face, el(q, (24, -72, -70), (17, 16, 16)), 12)
    maca = une(9, el(q, (47, -72, -60), (14, 12, 12)), cap(q, (47, -72, -62), (27, -82, -76), 9, 7))
    face = smin(face, maca, 10)
    d = smin(d, face, 12)
    # vão da têmpora por trás da órbita: solta o arco da bochecha
    d = cava(d, el(q, (67, -34, -48), (21, 28, 40)), 7)
    d = smin(d, nuvem(q, *_parede()), 5)
    # parede de fora da órbita e processo frontal
    d = smin(d, tubo(q, [(46, -77, -13, 5.4), (51.5, -71, -28, 5.0), (52, -69, -44, 5.4), (49, -72, -58, 7.5)]), 5)
    # arco da bochecha, solto
    d = smin(d, haste(q, [(50, -68, -58, 6.4, 3.6), (59.5, -52, -56, 5.4, 2.9), (64.5, -32, -54.5, 4.6, 2.7), (64.5, -12, -53, 4.8, 2.9), (58, 2, -50, 5.6, 4.0)], ref=(0, 0, 1)), 4)
    # sobrancelha e ossos do nariz
    d = smin(d, tubo(q, [(6, -88.5, -18, 7.2), (19, -87.5, -12.5, 7.4), (35, -82, -11.5, 6.2), (47.5, -75.5, -17, 5.0)]), 12)
    d = smin(d, tubo(q, [(0, -86, -20, 7.0), (0, -86.5, -32, 5.2), (0, -91, -44, 4.4), (0, -95, -50, 3.2)]), 7)
    d = smin(d, tubo(q, [(9, -83, -28, 4.0), (12.5, -80, -48, 4.2), (16, -80, -66, 5.0)]), 6)       # processo da maxila
    d = smin(d, tubo(q, [(0, -91, -81, 2.4), (0, -98, -80.5, 1.2)]), 4)                       # espinha nasal
    # mastoide, côndilos da base
    d = smin(d, tubo(q, [(53, 18, -46, 13), (52, 16, -66, 9.5), (50, 13, -78, 5)]), 10)
    d = smin(d, el(q, (13, 2, -62), (8, 13, 7)), 6)
    # rebordo de onde saem os dentes
    ts = np.linspace(-1, 1, 120)
    x, y = arcada(ts, 28.5, -92.0, -44.0)
    d = smin(d, nuvem(P, np.stack([x, y, np.full(120, -91.0)], 1), np.full(120, 6.4)), 6)
    d = smin(d, el(q, (0, -62, -84), (24, 26, 8)), 6)           # céu da boca, cheio
    # fossa do canino
    d = cava(d, el(q, (27, -98, -67), (9, 10, 11)), 7)
    d = cava(d, orbitas(q), 1.8)
    d = cava(d, nariz(q), 1.4)
    d = cava(d, el(q, (64, 5, -45), (7, 3.6, 4.0)), 2)          # ouvido
    # mandíbula: corpo em U, queixo, ângulo, ramo em placa até o arco
    corpo = [(-47.5, -14, -115, 10.5, 4.6), (-43, -36, -122, 12, 5.4), (-30, -66, -127, 13, 5.8), (-13, -82, -130, 14.5, 6.0), (0, -85, -131, 15.0, 6.2),
             (13, -82, -130, 14.5, 6.0), (30, -66, -127, 13, 5.8), (43, -36, -122, 12, 5.4), (47.5, -14, -115, 10.5, 4.6)]
    md = haste(P, corpo, ref=(0, 0, 1), quina=2.5)
    md = smin(md, une(8, el(q, (0, -88, -136), (15, 6.5, 9)), el(q, (14, -84.5, -139), (9, 6.5, 6.5))), 13)
    s_ramo = []
    for u in np.linspace(-1, 1, 36):
        for w in np.linspace(0, 1, 56):
            lg = 17.5 - 3.0 * math.sin(math.pi * w)
            topo = -55 + (-7.0 * (1 - abs(u)) ** .8 if w > .9 else 0)
            z = -115 + w * (topo + 115) + 17 * max(u, 0) ** 2.4 * (1 - w) ** 2
            s_ramo.append((48.5 + 5.0 * w + 1.2 * u * w + 1.5 * (1 - w) ** 2 * max(u, 0), -12 + 9.0 * w + u * lg, z, 2.9 + 1.3 * (1 - w)))
    s_ramo = np.array(s_ramo)
    md = smin(md, nuvem(q, s_ramo[:, :3], s_ramo[:, 3]), 6)
    md = smin(md, el(q, (53, 5, -53), (9, 5, 5)), 5)            # côndilo, sob o ouvido
    x, y = arcada(ts, 27.0, -89.0, -42.0)
    md = smin(md, nuvem(P, np.stack([x, y, np.full(120, -118.0)], 1), np.full(120, 5.8)), 6)
    # dentes fechados
    if dentes:
        sup = _dentes(q, -94, -105.2, 29.5, -95.0, -44.0, (8.6, 6.8, 7.8, 7.2, 7.0, 10.0, 9.6), 3.2)
        inf = _dentes(q, -116, -104.6, 28.4, -92.4, -43.0, (5.6, 6.0, 7.0, 7.2, 7.2, 11.0, 10.4), 3.1)
        dt = np.minimum(sup, inf)
    else:
        x, y = arcada(ts, 29.0, -93.6, -43.5)
        pts = np.concatenate([np.stack([x, y, np.full(120, z)], 1) for z in np.linspace(-115, -96, 10)])
        dt = nuvem(P, pts, np.full(len(pts), 3.0))
    # miolo atrás dos dentes: a boca não tem fundo aberto
    mi = smax(el(q, (0, -52, -104), (25, 42, 16)), q[:, 1] + 34, 5)
    d = une(1.0, smin(d, md, 1.5), dt, mi)
    return d


def alto(P):
    """Com relevo: suturas, sulco dos dentes, poro fino, irregularidade larga."""
    d = base(P, True)
    P = P / ESCALA
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    ax = np.abs(x)
    fora = liso(-34, -20, z)
    zz = 1.7 * np.sin(x / 1.9) + 1.1 * np.sin(x / .83 + 1)
    cor = np.abs(y + 22 - .22 * ax + zz) + 60 * (z < 4)
    zs = 1.6 * np.sin(y / 1.8) + 1.0 * np.sin(y / .8 + 2)
    sag = np.abs(x + zs) + 60 * ((y < -20) | (y > 66))
    lam = np.abs((z - 38) + .92 * ax + 1.9 * np.sin(ax / 1.9) + 1.1 * np.sin(ax / .8)) / 1.36 + 60 * ((y < 40) | (z < -30))
    esc = np.abs(np.hypot(y - 6, z + 40) - 47 + .8 * np.sin(y / 1.7)) + 60 * ((ax < 50) | (z < -30) | (y < -28))
    s = np.minimum(np.minimum(cor, sag), np.minimum(lam, esc))
    d = d + .85 * gauss(s, .85) * fora - .28 * gauss(s - 2.6, 1.8) * fora
    osso = 1 - liso(-94, -97, z) * liso(-118, -114, z)
    d = d + osso * (.22 * ruido(P, 17, 1) + .10 * ruido(P, 5.5, 2) + .05 * ruido(P, 2.2, 3))
    # furinhos: acima da órbita, embaixo da órbita e do queixo
    q = _esp(P)
    for c, r in (((31, -84, -61), 1.7), ((27, -72, -127), 1.5)):
        d = cava(d, el(q, c, (r, 7, r)), .6)
    return d


LO, HI = (-78, -106, -152), (78, 100, 74)


def risco_dist(P):
    """Distância com sinal (mm, na superfície, aprox.) à borda acesa do risco; negativa dentro."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    ang = np.degrees(np.arctan2(z - 2, y - 2))                      # 0 atrás, 90 no alto, 180 na frente
    ang = np.where(ang < -90, ang + 360, ang)
    return x, ang
