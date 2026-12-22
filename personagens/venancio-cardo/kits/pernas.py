"""Encaixe `pernas`: Bacia. Duas asas de osso ilíaco nos lados da cintura, por cima da corda e do cinto, 100% `Hips`.
Carta: a = mm em volta (centro a 110 graus da frente, + = para trás), b = z - 0,9975 (mm). Modela a esquerda e espelha."""
from __future__ import annotations

import math

import numpy as np
from mathutils import Vector
from scipy import ndimage as ndi

import armadura as ARM
import comum as C
import volume as V
from volume import gauss, liso, smax

P = C.P
CENTRO = (0.0, -0.035)
ILIACO = [(-98, -2), (-101, 10), (-92, 23), (-70, 33), (-38, 42), (0, 49), (38, 52), (70, 50), (90, 40), (99, 24), (97, 6), (86, -9),
          (90, -22), (80, -34), (60, -36), (40, -30), (22, -36), (4, -49), (-18, -52), (-38, -47), (-50, -33), (-64, -24), (-82, -17)]


def carta(ctx):
    if "bacia" in ctx.cache:
        return ctx.cache["bacia"]
    t = ctx.arvore("cinto_corda", "cinto_couro", "cinto_argolas", "habito_tronco", "habito_saia")
    th = np.radians(np.arange(40, 176, 2.0))
    zs = np.arange(.940, 1.062, .006)
    R = np.zeros((len(th), len(zs)))
    for i, x in enumerate(th):
        for j, z in enumerate(zs):
            for s in (-1, 1):                                             # o maior dos dois lados: as asas são espelhadas
                d = Vector((s * math.sin(x), -math.cos(x), 0))
                h = t.ray_cast(Vector((*CENTRO, z)) + d * .5, -d)
                if h[0] is not None:
                    R[i, j] = max(R[i, j], (h[0].xy - Vector(CENTRO)).length)
    r = ndi.maximum_filter1d(R.max(1), 5)                                 # casco: a mesma parede de cima a baixo
    r = ndi.gaussian_filter1d(r, 4, mode="nearest")
    bs = np.arange(-66, 68, 1.0)
    abre = 20 * np.clip((bs + 50) / 100, 0, 1.2) ** 1.4                   # 6 embaixo, 26 na borda de cima
    tf = np.radians(np.linspace(52, 168, 330))
    rr = np.interp(tf, th, r)[:, None] + (6 + abre)[None] / 1000 - .0
    S = np.stack([rr * np.sin(tf)[:, None], CENTRO[1] - rr * np.cos(tf)[:, None], np.repeat((.9975 + bs / 1000)[None], len(tf), 0)], 2)
    j = len(bs) // 2
    arco = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S[:, j], axis=0), axis=1))]) * 1000
    arco -= np.interp(math.radians(110), tf, arco)
    ctx.cache["bacia"] = V.Carta(S, np.repeat(arco[:, None], len(bs), 1), np.repeat(bs[None], len(tf), 0), fora=(0, CENTRO[1], .99), alisar_normal=3), t
    return ctx.cache["bacia"]


def modelar(n, ctx):
    ctx.posar()
    c, t = carta(ctx)
    a, b = c.a.astype(np.float32), c.b.astype(np.float32)
    pol = V.curva(ILIACO, .8, fechada=True)
    if n == 3:                                                          # borda de trás em 3 pontas de pena
        pol = np.array([p for p in pol if not (p[0] > 62 and p[1] < 47)])
        pol = np.vstack([V.curva([(-101, 10), (-92, 23), (-70, 33), (-38, 42), (0, 49), (38, 52), (66, 51)], .8),
                         V.curva([(66, 51), (92, 43), (118, 27), (92, 22), (74, 20), (100, 12), (122, -5), (92, -7), (72, -7), (92, -15), (108, -32), (78, -32), (56, -34)], .8, macia=False),
                         V.curva([(56, -34), (40, -30), (22, -36), (4, -49), (-18, -52), (-38, -47), (-50, -33), (-64, -24), (-82, -17), (-98, -2)], .8)])
    e = c.contorno(pol)
    m = {1: "osso_cru", 2: "osso", 3: "aco", 4: "aco_escurecido", 5: "prata", 6: "osso_negro"}[n]
    arco = np.interp(a, [-100, -70, -38, 0, 38, 70, 99], [12, 33, 42, 49, 52, 50, 24])      # borda de cima (crista ilíaca)
    osso = n in (1, 2, 6)
    fossa = gauss(a + 10, 48) * gauss(b - 6, 26)
    crista = liso(13, 3, np.abs(arco - b)) * liso(-104, -88, a)
    top = 7.0 + (3.4 * crista - 3.6 * fossa + .5 * V.ruido(a.shape, 9, 5) + 2.6 * gauss(np.hypot(a - 40, b + 14), 14) if osso else
                 1.6 * liso(6, 3, np.abs(e)) - 1.2 * fossa)
    base = np.where(osso, 0.0 - 0 * a, 0.0)
    d, furo = e, None
    o = []
    M = ctx.mat
    F = lambda nome, d_, h0, h1, mat, tr, **k: o.append(C.folha(nome, c, d_, h0, h1, mat, tr, **{"dentro_ate": 12, "boleado": 1.0, **k}))  # noqa: E731
    if n == 1:
        furo = np.minimum(np.hypot(a + 40, b - 18), np.hypot(a - 44, b - 26)) - 4.5
        lasca = np.maximum(np.abs(a + 78 + .5 * (b - 14)) - 11 - 2.5 * np.sin(b / 3), 4 - b)
        d = np.maximum(np.maximum(e, -furo), -lasca)
    if n == 4:
        jan = C.quatro_lobos(a - 4, b - 2, 24)
        d = np.maximum(e, -jan)
    if n == 6:
        fen = np.maximum(np.abs(b - 4 - .16 * a - 3.0 * np.sign(np.sin(a / 6.5))) - 5.2 * np.clip(1 - np.abs(a + 8) / 44, .0, 1) ** .6, np.abs(a + 8) - 42)
        tr_ = C.rachaduras(c, C.raio_quebrado((30, 10), (72, 34), 3, passo=13, ramos=1, comp_ramo=(10, 16)) + C.raio_quebrado((-48, -4), (-84, 10), 6, passo=12, ramos=1, comp_ramo=(8, 14)))
        d = np.maximum(e, -fen)
        top = top + 2.0 * liso(8, 0, fen) - 3.0 * liso(3, .2, tr_)
    F("asa", smax(d, e, 2.0), base, top, M(m), 760 if osso else 560, boleado=2.6 if osso else .9, vivo=44 if osso else 34)
    if n == 1:
        larg = 24 + 4 * np.sin(a / 11) + 3 * np.sin(a / 4.3)                                  # capa de couro dobrada na crista
        cp = np.maximum(np.maximum(arco - b - larg, b - arco - 5), np.abs(a - 6) - 74)
        F("capa", cp, top - 6, top + 5 + .6 * V.ruido(a.shape, 9, 7), M("couro_gasto"), 420, boleado=2.2, dentro_ate=4)
        cor = []
        for x in np.linspace(-58, 70, 7):
            y = float(np.interp(x, [-100, -70, -38, 0, 38, 70, 99], [12, 33, 42, 49, 52, 50, 24]))
            cor.append(C.corda(np.array([C.no_carta(c, x + dx, y + dy, h)[0] for dx, dy, h in ((-4, -17, 9), (-3, -13, 15), (0, 0, 16), (3, 7, 7), (3, 6, -2))]), 6.5))
        for x, y in ((-40, 18), (44, 26)):                                                    # corda pelos furos, até o cinto
            cor.append(C.corda(np.array([C.no_carta(c, x + dx, y + dy, h)[0] for dx, dy, h in ((-3, 2, -5), (-2, 0, 6), (0, -12, 11.5), (1, -34, 11), (2, -58, 3), (2, -62, -4))]), 8))
            cor.append(C.corda(np.array([C.no_carta(c, x + dx, y + dy, h)[0] for dx, dy, h in ((5, 1, -5), (6, 0, 6), (8, -12, 11), (8, -34, 11), (6, -58, 3), (6, -62, -4))]), 8))
        o.append(C.solido("cordas", cor, M("corda")))
    elif n == 2:
        F("aro", np.maximum(np.maximum(arco - b - 19, b - arco - 3), np.maximum(-96 - a, a - 90)), top - 7, top + 3.6 + .5 * V.ruido(a.shape, 5, 1), M("ferro"), 420, boleado=.8, dentro_ate=4)
        for x0 in (-34, 40):
            F(f"cinta{x0}", np.maximum(np.maximum(np.abs(a - x0) - 14, e - 3), b - arco), top - 7, top + 3.2 + .4 * V.ruido(a.shape, 5, 2), M("ferro"), 220, boleado=.8, dentro_ate=4)
        pr = [(x, float(np.interp(x, [-100, -70, -38, 0, 38, 70, 99], [12, 33, 42, 49, 52, 50, 24])) - 8) for x in (-78, -34, 3, 40, 76)] + [(-34, -20), (40, -12)]
        o.append(C.rebites("reb", c, pr, top + 3.6, M("rebite"), 10))
        p, _ = C.no_carta(c, 66, 52, 5)
        ve, bp = C.vela(p, 18, 28, (0, 0, 1), 21, lados=12, afunda=8)
        o += [C.solido("toco", [ve], M("cera"), 50), C.solido("pavio", [C.pavio(bp, 8, 4)], M("pavio"))] if ctx.tem("pavio") else []
        ce = np.minimum(np.hypot(a - 62, np.maximum(np.abs(b - 30) - 18, 0)) - 8, np.hypot(a - 76, np.maximum(np.abs(b - 34) - 11, 0)) - 6)
        F("cera", ce, 6, top + 7.2, M("cera"), 200, boleado=2.6, dentro_ate=2)
    elif n == 3:
        for y0, x1, y1 in ((36, 116, 27), (10, 120, -5), (-18, 106, -32)):                     # raque de cada pena
            x0 = 34
            g = math.atan2(y1 - y0, x1 - x0)
            u, v = (a - x0) * math.cos(g) + (b - y0) * math.sin(g), -(a - x0) * math.sin(g) + (b - y0) * math.cos(g)
            F(f"raque{y0}", np.maximum(np.abs(v) - 2.6 * np.clip(1.15 - u / 90, .15, 1), np.maximum(-u, e + 1.5)), top - 1, top + 1.8, M("aco"), 80, boleado=1.2, dentro_ate=2)
        F("fio", np.maximum(np.abs(arco - b - 3) - 3.6, np.maximum(-94 - a, a - 66)), top - 5, top + 2.2, M("latao"), 260, boleado=1.4, dentro_ate=2)
    elif n == 4:
        F("friso", np.abs(e + 5.5) - 5.5, top - 5, top + 2.0 + gauss(e + 5.5, 2.4), M("ouro"), 760, boleado=1.2, dentro_ate=4)
        F("aro_j", np.abs(jan - 3) - 4, top - 4, top + 3.6 + gauss(jan - 3, 2), M("ouro"), 340, boleado=1.4, dentro_ate=3)
        F("fundo", jan - 3, .4, 2.0, M("fundo_janela"), 80, dentro_ate=2)
        import peito
        o.append(peito.osso_da_mao(ctx, "ossinho", c, 4, 2, 34, 1.6, .5))
    elif n == 5:
        fx = np.maximum(np.abs(arco - b - 21) - 14, np.maximum(-84 - a, a - 86))
        F("faixa", np.maximum(fx, e + 4), top - 1, top + .9, M("esmalte"), 240, dentro_ate=2)
        import peito
        F("runas", peito.runas(a, arco - b - 21, 9.5, np.maximum(np.maximum(-78 - a, a - 80), e + 6)), top + .5, top + 2.0, M("runa"), 700, dentro_ate=2)
        F("fio", np.maximum(np.abs(arco - b - 37) - 2.2, np.maximum(-84 - a, np.maximum(a - 86, e + 2))), top - 1, top + 2.6, M("prata"), 200, boleado=1.2, dentro_ate=2)
        p, nn = C.no_carta(c, 88, 28, 4)
        dr = nn * .8 + np.array([0, .3, .75])
        dr /= np.linalg.norm(dr)
        o.append(C.solido("cristal", [C.cristal(p, dr, 40, 20)], M("cristal"), 20))
        o.append(C.solido("garra", [C.varrer(np.array([p - dr * .006, p + dr * .003, p + dr * .009]), np.array([1.4, 1.4, 1.12]) * 10, C.HEXA, ref=(0, 1, .1), ponta=False)], M("prata"), 30))
    elif n == 6:
        F("luz", np.maximum(fen - 2, e + 2), .3, 3.0, M("luz"), 160, dentro_ate=2)
        F("racha", np.maximum(tr_, e + 2), 1.5, top + 1.4 * liso(3, .2, tr_), M("luz"), 170, boleado=.4, dentro_ate=2)
        gs = []
        for x, y, L, dz in ((84, 42, 40, .45), (97, 14, 42, -.05), (82, -30, 36, -.55)):       # garras para trás e para fora
            p, nn = C.no_carta(c, x, y, 5)
            p2, _ = C.no_carta(c, x - 12, y, 5)
            tg = (p - p2) / np.linalg.norm(p - p2)
            gs.append(C.espinho(p - tg * .006, tg * .8 + nn * .62 + np.array([0, 0, dz]), L, 25, nn, .30, n=7))
        o.append(C.solido("garras", gs, M("osso_negro"), 28))
        F("aro", np.maximum(np.maximum(np.abs(arco - b - 2) - 6, a - 70), -86 - a), top - 7, top + 2.6, M("metal_preto"), 260, boleado=1.0, dentro_ate=3)
    if n != 1:                                                          # dois grampos que mordem o cinto
        gm = {2: "ferro", 3: "aco", 4: "aco_escurecido", 5: "prata", 6: "metal_preto"}[n]
        for x in (-30, 36):
            F(f"grampo{x}", np.maximum(np.abs(a - x) - 8 + .10 * (b + 56), np.abs(b + 44) - 16), -5.5, 3.5 + 1.5 * gauss(a - x, 4), M(gm), 90, boleado=1.4, dentro_ate=None)
    o = [x for x in o if x]
    V.ao_raios(o, [t], n=14)
    g = {}
    for x in o:
        g.setdefault(x.data.materials[0].name, []).append(x)
    out = C.prender_na_pose([ARM._juntar(q, f"bacia_{i}") for i, q in enumerate(g.values())], ctx.arm, P + "Hips")
    return out + C.espelhar(out, ctx.arm, ("Hips", "Hips"))
