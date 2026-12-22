"""Encaixe `cabeca`: meia-máscara dentro do capuz + aro em volta dele, com fecho na nuca. Tudo 100% `Head`, em T-pose.

Cartas: `aro` (a = mm em volta, 0 na testa, + = esquerda dele; b = 0 no meio da faixa, + = para cima),
`nuca` (vista de trás: a = x para a ESQUERDA dele negativo, b = z - 1,660) e `rosto` (a = mm em volta do queixo, b = z - 1,540).
"""
from __future__ import annotations

import math

import numpy as np
from mathutils import Vector

import armadura as ARM
import comum as C
import volume as V
from volume import caixa2, gauss, liso, smin

P = C.P
CHAPA = {1: "couro_gasto", 2: "ferro", 3: "aco", 4: "aco_escurecido", 5: "prata", 6: "metal_preto"}
PENAS = (((.011, .097, 1.728), (.020, .127, 1.664), (.031, .141, 1.606), (.045, .150, 1.546)),       # penas de escrever em leque: bico em cima, pluma embaixo
         ((.027, .090, 1.724), (.047, .119, 1.664), (.071, .130, 1.616), (.100, .134, 1.576)))
GARRAS = (((.007, .146, 1.676), (.050, .143, 1.697), (.105, .100, 1.712), (.158, .012, 1.722)),                              # costelas: cada par nasce num ponto da vértebra e corre paralelo
          ((.007, .146, 1.660), (.050, .143, 1.665), (.110, .095, 1.673), (.166, -.004, 1.672)),
          ((.007, .146, 1.644), (.050, .143, 1.636), (.104, .092, 1.634), (.150, .012, 1.624)))


def cartas(ctx):
    if "cabeca" in ctx.cache:
        return ctx.cache["cabeca"]
    t = ctx.arvore("capuz")
    cy = -.055
    th = np.linspace(-math.pi, math.pi, 260, endpoint=False)
    z = 1.676 + .014 * (.5 + .5 * np.cos(th)) ** 3
    p, N = [], []
    for a, zz in zip(th, z):
        d = Vector((math.sin(a), -math.cos(a), 0))
        r = V.raio_max(t, Vector((0, cy, zz)), d, .3)
        q = Vector((0, cy, zz)) + d * (r or .12)
        n = t.find_nearest(q)[1]
        p.append(q)
        N.append(n if n.dot(d) > 0 else -n)
    from scipy import ndimage as ndi
    p, N = np.array(p), np.array(N)
    p = ndi.gaussian_filter1d(p, 5, axis=0, mode="wrap")
    N = ndi.gaussian_filter1d(N, 8, axis=0, mode="wrap")
    c = C.carta_fita(p, N, np.arange(-27, 28, 1.0), t, circular=True, alisa=2.6)
    c.a -= c.a[len(c.a) // 2, 0]
    if c.S[len(c.a) // 2, -1, 2] < c.S[len(c.a) // 2, 0, 2]:       # b sempre para cima
        c.b = -c.b
    nuca = C.carta_plana(t, (0, .06, 1.660), (-1, 0, 0), (0, 0, 1), (-104, 104), (-66, 92), dentro=.10, alcance=.30, alisa=2.0)
    # sela da testa à nuca, sobre a costura (crista do nível 4)
    g = np.radians(np.linspace(152, -33, 150))
    p, N = [], []
    for x in g:
        d = Vector((0, math.cos(x), math.sin(x)))
        h = t.ray_cast(Vector((0, -.06, 1.66)), d, .3)
        r = V.raio_max(t, Vector((0, -.06, 1.66)), d, .3)
        p.append(Vector((0, -.06, 1.66)) + d * r)
        N.append(h[1] if h[1].dot(d) > 0 else -h[1])
    p, N = np.array(p), np.array(N)
    p, N = ndi.gaussian_filter1d(p, 3, axis=0, mode="nearest"), ndi.gaussian_filter1d(N, 5, axis=0, mode="nearest")
    p[:, 0] = N[:, 0] = 0
    sela = C.carta_fita(p, N, np.arange(-40, 41, 1.0), t, alisa=1.6)
    # rosto: cilindro em volta do queixo
    tr = ctx.arvore("corpo", "barba")
    a, zs = np.radians(np.linspace(-78, 78, 53)), np.arange(1.488, 1.600, .004)
    R = np.full((len(a), len(zs)), np.nan)
    for i, x in enumerate(a):
        for j, zz in enumerate(zs):
            r = V.raio_max(tr, Vector((0, -.068, zz)), Vector((math.sin(x), -math.cos(x), 0)), .16)
            R[i, j] = r if r else np.nan
    R = V.molde(R, subir=4, alisa=1.8)
    I, J = np.meshgrid(np.linspace(0, len(a) - 1, 190), np.linspace(0, len(zs) - 1, 130), indexing="ij")
    Rf = ndi.map_coordinates(R, [I, J], order=3, mode="nearest")
    af, zf = np.interp(I[:, 0], range(len(a)), a), np.interp(J[0], range(len(zs)), zs)
    S = np.stack([Rf * np.sin(af)[:, None], -.068 - Rf * np.cos(af)[:, None], np.repeat(zf[None], len(af), 0)], 2)
    arco = np.concatenate([np.zeros((1, len(zf))), np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=2) * 1000, 0)])
    rosto = V.Carta(S, arco - arco[len(af) // 2], np.repeat((zf[None] - 1.540) * 1000, len(af), 0), fora=(0, -.06, 1.54), alisar_normal=4)
    ctx.cache["cabeca"] = c, nuca, sela, rosto, t
    return ctx.cache["cabeca"]


# ==========================================================================
COST_MASCARA, COST_ARO = (-34, -19, -4, 11), (-42, -26, 26, 42)     # centros dos pontos em X do nível 1 (mm na carta)


def mascara(n, ctx, c):
    a, b = c.a.astype(np.float32), c.b.astype(np.float32)
    u = np.abs(a)
    cima = np.interp(u, [0, 14, 40, 75], [42, 38, 30, 34])            # sob os olhos (z 1,582 no nariz)
    baixo = np.interp(u, [0, 24, 52, 80], [-46, -44, -26, -8])
    d = np.maximum(np.maximum(b - cima, baixo - b), u - 74)
    o, m = [], ctx.mat(CHAPA[n])
    top = np.full(a.shape, 9.0, np.float32)
    corte = None
    if n == 1:
        top = top + 1.6 * gauss(u, 5) + .5 * V.ruido(a.shape, 22, 4)
    elif n == 2:                                                       # cinco fendas em pé
        corte = np.full(a.shape, 99., np.float32)
        for x in (-32, -16, 0, 16, 32):
            corte = np.minimum(corte, np.hypot(a - x, np.maximum(np.abs(b + 6) - 13, 0)) - 3)
        top = top + 1.5 * liso(7, 5, np.abs(d))
    elif n == 3:                                                       # mandíbula: leito raso; os dentes são peças
        v = np.abs(b + 4)
        top = top + 3.4 * liso(-22, -34, b) + 2.0 * liso(20, 27, b) - 2.2 * liso(2, -2, v - 17) * liso(60, 52, u)
        top = top + 2.6 * np.cos(np.pi * a / 11.2 + np.pi / 2) ** 2 * liso(12, 17, v) * liso(31, 20, v) * liso(58, 52, u)        # osso que sobe em volta de cada raiz
    elif n == 6:                                                       # mandíbula: duas filas de dentes e o osso do queixo
        x = (a / 11.5) % 1.0
        vao = np.minimum(x, 1 - x) * 11.5 - 2.4
        faixa = np.abs(b + 4) - 15
        top = top + 3.0 * liso(-16, -30, b) + 1.8 * np.sqrt(np.clip(1 - ((x - .5) / .5) ** 2, 0, 1)) * liso(3, -3, faixa) - 2.2 * gauss(b + 4, 1.6) * liso(3, -3, faixa)
        corte = np.where(u < 52, np.maximum(vao, faixa), 9)
        if n == 6:
            corte = np.minimum(corte, np.where(u < 54, np.abs(b + 4 + 2.0 * np.sin(a / 6)) - 2.0, 9))
    e = d if corte is None else np.maximum(d, -corte)
    o.append(C.folha("mascara", c, e, 5.0, C.furos_x(c, top, [(0, y) for y in COST_MASCARA], 14, 10, 4) if n == 1 else top, m, 560 if n == 1 else 470, boleado=.9, dentro_ate=8))
    if corte is not None and n == 6:
        o.append(C.folha("mascara_luz", c, np.maximum(corte - 1, d + 3), 4.5, 6.8, ctx.mat("luz"), 260, boleado=.4, dentro_ate=2))
    if n in (3, 4, 5):
        x = np.linspace(-72, 72, 80)
        o.append(C.friso("mascara_fio", c, np.stack([x, np.interp(np.abs(x), [0, 14, 40, 75], [42, 38, 30, 34]) - 3], 1), 3.2, 2.6, top, ctx.mat({3: "latao", 4: "ouro", 5: "prata"}[n]),
                         fechada=False, n=22, perfil=[(-1, None), (-.5, 1), (.5, 1), (1, None)]))
    if n == 3:                                                         # 10 dentes à vista, em duas filas que fecham
        ds = []
        for i in range(10):
            x = (i - 4.5) * 11.2
            for s, L, w in ((1, 15.5, 5.3), (-1, 13.0, 4.9)):
                k = (1.0 if i % 9 else .86) * (1 - .05 * abs(i - 4.5) / 4.5)
                pts = [C.no_carta(c, x, -4 + s * y, h)[0] for y, h in ((L * k + 5, 6.0), (L * k * .82, 9.4), (5, 10.8), (.5, 9.0))]
                ds.append(C.varrer(np.array(pts), np.array([[w * .60, 3.4], [w, 4.0], [w * 1.05, 3.8], [w * .86, 2.6]]),
                                   [(1, -1.2), (.66, .92), (-.66, .92), (-1, -1.2)], ref=C.no_carta(c, x, -4, 0)[1], ponta=False))
        o.append(C.solido("mascara_dentes", ds, m, 50))
    if n == 5:
        o.append(C.folha("mascara_runa", c, np.maximum(np.abs(b + 6) - 11, u - 50), top - 1, top + .7, ctx.mat("esmalte"), 120, dentro_ate=2))
        import peito
        o.append(C.folha("mascara_letras", c, peito.runas(a, b + 6, 8, u - 48), top, top + 1.5, ctx.mat("runa"), 220, dentro_ate=2))
    if n == 1:
        o.append(C.cordas("mascara_corda", [x for y in COST_MASCARA for x in C.ponto_x(c, 0, y, 14, 10, top, 4)], ctx.mat("corda")))
    return o


def aro(n, ctx, c):
    a, b = c.a.astype(np.float32), c.b.astype(np.float32)
    L = float(a.max())
    m = ctx.mat(CHAPA[n])
    o = []
    d = np.abs(b) - 20.0
    top = np.full(a.shape, 5.0, np.float32)
    if n == 1:
        d = np.abs(b - 1.8 * np.sin(a / 23) - 1.0 * np.sin(a / 9)) - 18 - 1.6 * np.sin(a / 31 + 1)
        top = top + 1.0 + .7 * V.ruido(a.shape, 11, 2) + 1.2 * liso(5, 0, np.abs(d))
    elif n == 2:
        top = top + .5 * V.ruido(a.shape, 5, 2) + 1.4 * liso(5, 3.5, np.abs(d))
    elif n == 3:
        top = top + 3.2 * np.clip(1 - np.abs(b) / 20, 0, 1)             # aresta viva no meio
    elif n == 6:
        d = d + 3.5 * liso(9, 0, np.abs(np.abs(((a + 500) % 62) - 31))) * 1.0
        frente = np.abs(a - 4.5 * np.sign(np.sin(b / 5.0)) - b * .15) - 4.0   # partido na testa
        d = np.maximum(d, -frente)
        lin = []
        for q, (x0, x1) in enumerate(((22, 118), (-26, -120), (134, L - 24), (-134, -L + 24))):
            lin += C.raio_quebrado((x0, -8 if q % 2 else 9), (x1, 9 if q % 2 else -8), 31 + q, passo=17, ramos=0, meia=4.0)
        tr = C.rachaduras(c, lin)
        top = top + 1.5 * liso(8, 1, np.abs(d)) - 3.2 * liso(3, .2, tr)
    if n in (2, 3, 4, 5):
        alma = {2: [(-20, 6.4), (-16, 6.4), (-15, 5), (15, 5), (16, 6.4), (20, 6.4)], 3: [(-20, 4.6), (-12, 6.7), (-4, 8.1), (4, 8.1), (12, 6.7), (20, 4.6)]}.get(n, [(-20, 5), (0, 5.6), (20, 5)])
        o.append(C.cinta("aro", c, [(-20, .5), *alma, (20, .5)], m))
    else:
        o.append(C.folha("aro", c, d, .8, C.furos_x(c, top, [(x, 0) for x in COST_ARO], 13, 20, 4.6, 1.1) if n == 1 else top, m, {1: 760}.get(n, 460), boleado=2.0 if n == 1 else .8, dentro_ate=3))
    if n == 6:
        o.append(C.folha("aro_luz", c, np.maximum(tr, d + 1.5), 1.2, top + 1.6 * liso(3, .2, tr), ctx.mat("luz"), 220, boleado=.4, dentro_ate=2))
        o.append(C.folha("aro_fenda", c, np.maximum(frente - 1, np.abs(b) - 18), .8, 2.4, ctx.mat("luz"), 60, dentro_ate=2))
    if n == 6:                                                         # fio claro nas duas beiras: é ele que separa o aro do pano à noite
        for s in (-1, 1):
            o.append(C.cinta(f"aro_quina{s}", c, [(s * 20 - 1.6, 4.5), (s * 20, 8.6), (s * 20 + 1.6, 4.5)], ctx.mat("quina"), 48))
    if n in (3, 4, 5):
        w = {3: 5.0, 4: 8.0, 5: 5.5}[n]
        for s in (-1, 1):
            y1, y0 = 21.0, 21.0 - w
            pf = [(y0, 4), (y0 + .8, 8), ((y0 + y1) / 2, 9.4), (y1 - .5, 8), (y1, .5)]
            o.append(C.cinta(f"aro_fio{s}", c, pf if s > 0 else [(-b_, h) for b_, h in pf[::-1]], ctx.mat({3: "latao", 4: "ouro", 5: "prata"}[n])))
    if n == 5:
        o.append(C.cinta("aro_campo", c, [(-14.5, 5), (-14, 6.6), (14, 6.6), (14.5, 5)], ctx.mat("esmalte")))
        o.append(C.cinta("aro_runas", c, [(-4, 6), (-3.4, 7.9), (3.4, 7.9), (4, 6)], ctx.mat("runa")))      # rascunho: faixa acesa contínua
    if n == 2:
        o.append(C.rebites("aro_reb", c, [(x, 0) for x in np.linspace(-L * .84, L * .84, 9)], top, ctx.mat("rebite"), 11))
        ce = np.full(a.shape, 99., np.float32)
        for x, y1, r in ((-30, -12, 6), (-20, -20, 7.5), (-9, -10, 5.5), (34, -19, 6.5), (45, -9, 5)):          # pinga da testa, sem descer na boca
            ce = smin(ce, (np.hypot(a - x, np.maximum(np.abs(b - (y1 + 26) / 2) - (26 - y1) / 2, 0)) - r).astype(np.float32), 6)
        o.append(C.folha("aro_cera", c, np.maximum(ce, b - 25), 1, np.where(b > 20, 4, top) + 3.2, ctx.mat("cera"), 420, boleado=2.4, dentro_ate=2))
    if n == 1:
        for s in (-1, 1):
            o.append(C.folha(f"ilhos{s}", c, np.abs(np.hypot(a - s * L * .50, b) - 8) - 4.5, top - 1, top + 3.6, ctx.mat("bronze"), 170, boleado=2, dentro_ate=2))
        o.append(C.cordas("aro_corda", [x for y in COST_ARO for x in C.ponto_x(c, y, 0, 13, 20, top, 4.6)], ctx.mat("corda")))
    return o


def fecho(n, ctx, c, t):
    """O que fica atrás, no alto da nuca: a primeira coisa que a câmera do jogo vê."""
    a, b = c.a.astype(np.float32), c.b.astype(np.float32)
    o, m = [], ctx.mat(CHAPA[n])
    placa = caixa2(a, b + 4, 30, 34, 9)
    if n == 1:                                                         # nó de couro e duas pontas caídas
        for s, comp, g in ((-1, 62, .30), (1, 56, -.22)):
            x = a - s * 9 - (b - 6) * g
            d = np.maximum(np.abs(x) - 8.5 - .06 * (6 - b), np.maximum(b - 8, -comp - b + .3 * x))
            o.append(C.folha(f"no_ponta{s}", c, d, 1.0, 5 + .8 * V.ruido(a.shape, 14, 6 + s), m, 130, boleado=1.6, dentro_ate=2))
        laco = []
        for s in (-1, 1):
            q = [(s * 25, 8, 6), (s * 17, 17, 13), (s * 3, 8, 18), (-s * 5, -8, 15), (-s * 3, -14, 6)]
            pts = V.curva([C.no_carta(c, *x)[0] for x in q], .005)
            laco.append(C.varrer(pts, np.array([[10.5, 4.2]] * len(pts)), [(1, .3), (.8, 1), (-.8, 1), (-1, .3), (-.8, -.6), (.8, -.6)],
                                 ref=C.no_carta(c, 0, 0, 0)[1], ponta=False))
        o.append(C.solido("no", laco, m, 40))
    elif n == 2:
        o.append(C.folha("fecho", c, placa, 3, 9.5 + 1.8 * liso(6, 4, -placa) + .5 * V.ruido(a.shape, 6, 1), m, 320, boleado=.9, dentro_ate=4))
        o.append(C.rebites("fecho_reb", c, [(x, y) for x in (-21, 21) for y in (-29, 21)], 11.3, ctx.mat("rebite"), 10))
        ce = np.full(a.shape, 99., np.float32)
        for x, y0, y1, r in ((-9, 30, -34, 8), (4, 32, -52, 9.5), (17, 28, -16, 6.5)):
            ce = smin(ce, (np.hypot(a - x - 2 * np.sin(b / 14), np.maximum(np.abs(b - (y0 + y1) / 2) - (y0 - y1) / 2, 0)) - r).astype(np.float32), 8)
        o.append(C.folha("fecho_cera", c, ce, np.where(placa < 2, 9, 1), np.where(placa < 1, 14.5, 7.5), ctx.mat("cera"), 380, boleado=2.6, dentro_ate=2))
    elif n == 3:                                                       # 4 penas de escrever, enfiadas atrás da faixa do escriba
        pen, raq = [], []
        for s in (-1, 1):
            for q, cam in enumerate(PENAS):
                p = V.curva(np.array(cam) * [s, 1, 1], .003)
                y = np.array([t.ray_cast(Vector((v[0], .4, v[2])), Vector((0, -1, 0)))[0].y for v in p[5:]]) + (.009 + .004 * (1 - q))
                p[5:, 1] = np.maximum(p[5:, 1] - .03, np.convolve(np.pad(y, 4, mode="edge"), np.ones(9) / 9, "valid"))      # deita no pano, a 9 e 13 mm
                nn = np.array([s * (.22, .55)[q], 1.0, .10])
                nn /= np.linalg.norm(nn)
                k = int(len(p) * .36)
                pen.append(C.pena(p[k:], (31, 28)[q], nn, alto=5.0, giro=-s * (.30, .42)[q]))
                i = np.linspace(6, len(p) - 7, 7).astype(int)           # cano: grosso na mão, some na ponta da pluma
                raq.append(C.varrer(p[i] + nn * .0012, np.array([3.4, 3.4, 3.2, 3.0, 2.6, 2.0, 1.0]), C.circulo(5), ref=nn, ponta=False))
                raq.append(C.varrer(p[[9, 6, 3, 0]] + nn * .0012 * np.array([[1], [.6], [-.6], [-1.6]]), np.array([[4.2, 4.0], [4.6, 2.8], [3.0, 1.5], [.4, .5]]),
                                    C.circulo(5), ref=nn, ponta=False))      # corte em bisel e bico
        o += [C.solido("penas", pen, ctx.mat("aco"), 24), C.solido("raques", raq, ctx.mat("latao"), 50)]
        f = np.maximum(np.abs(a) * .9 + np.abs(b + 2) * .55 - 24, -99)
        o.append(C.folha("fecho", c, f, 4, 15 - .25 * np.abs(a), m, 160, boleado=.6, dentro_ate=4))
        o.append(C.folha("fecho_fio", c, np.abs(f + 1) - 2.6, 4, 13.5, ctx.mat("latao"), 220, boleado=1.2, dentro_ate=2))
    elif n == 4:
        y = b + 48
        q = C.quatro_lobos(a, y, 31)
        o.append(C.folha("broche", c, np.maximum(q, -(q + 9)), 1, 11 + 1.8 * gauss(q + 4.5, 2), ctx.mat("ouro"), 420, boleado=1.4, dentro_ate=4))
        o.append(C.folha("broche_fundo", c, q + 7, 1, 3, ctx.mat("fundo_janela"), 90, dentro_ate=2))
        bola = np.hypot(a, y) - 9
        o.append(C.folha("broche_miolo", c, bola, 2, 4 + 9 * np.sqrt(np.clip(1 - (np.hypot(a, y) / 9.5) ** 2, 0, 1)), ctx.mat("osso_limpo"), 120, boleado=1, dentro_ate=2))
    elif n == 5:
        og = C.ogiva(a, b + 2, 26, -36, 38)
        o.append(C.folha("fecho", c, og, 3, 9 + 2.4 * liso(8, 5.5, -og), m, 320, boleado=1, dentro_ate=4))
        o.append(C.folha("fecho_campo", c, og + 8, 8, 9.8, ctx.mat("esmalte"), 90, dentro_ate=2))
        s = np.minimum(np.abs(np.hypot(a, b + 6) - 8.5) - 2.0, np.maximum(np.abs(a) - 1.8, np.abs(b + 4) - 20))
        o.append(C.folha("fecho_sinal", c, np.maximum(s, og + 10), 9, 11, ctx.mat("runa"), 240, dentro_ate=2))
    elif n == 6:
        import peito
        d = peito.campo_vertebra2(a, b, 78, 74)
        o.append(C.folha("fecho", c, d, 2, 7 + peito.altura_vertebra(a, b, 78, 74, 16), ctx.mat("osso_negro"), 520, boleado=2, dentro_ate=5))
        lz = np.hypot(a / 46, (b + 2) / 40) - 1 - .10 * np.sin(np.arctan2(b, a) * 9)
        o.append(C.folha("fecho_brasa", c, lz * 40, .6, 6.5 + 2 * (1 - np.hypot(a / 46, b / 40)), ctx.mat("luz"), 150, boleado=1, dentro_ate=2))
        f = np.minimum(np.abs(np.abs(a) - 9) - 2.0, 99)
        o.append(C.folha("fecho_luz", c, np.maximum(f, np.abs(b) - 22), 5, 11.5, ctx.mat("luz"), 120, dentro_ate=2))
    return o


def corpo_do_nivel(n, ctx, ca, nu, se, t):
    o = []
    if n == 4:                                                         # crista de ouro contínua: quilha sobre a costura, com folhas dos lados
        meio = se.a.shape[1] // 2
        L = float(np.interp(-1.640, -se.S[60:, meio, 2], se.a[60:, meio]))   # acaba no alto do broche
        x = np.linspace(0, 1, 46)
        onda = (x * 5 + .15) % 1.0                                       # cinco ondas de folhagem que sobem devagar e caem para trás
        onda = np.where(onda < .74, liso(0, .74, onda), liso(1, .74, onda))
        env = np.interp(x, [0, .06, .22, .50, .80, 1], [.22, .42, .82, 1, .74, .50])
        o.append(C.friso("crista", se, np.stack([4 + x * (L - 8), 0 * x], 1), 8.5, 29 * env * (.70 + .30 * onda), 2.0, ctx.mat("ouro"), fechada=False, n=46,
                         perfil=[(-1, None), (-1, .10), (-.62, .20), (-.30, .62), (-.24, .93), (0, 1), (.24, .93), (.30, .62), (.62, .20), (1, .10), (1, None)]))
        fs = []
        for i in range(6):
            a0 = 12 + i * (L - 66) / 5.0
            for s in (-1, 1):
                q = [(a0, s * 4, 5), (a0 + 13, s * 12, 9), (a0 + 26, s * 19, 10), (a0 + 36, s * 28, 8), (a0 + 36, s * 36, 10), (a0 + 27, s * 38, 14)]
                p = np.array([C.no_carta(se, *k)[0] for k in q])
                fs.append(C.varrer(p, np.array([[3.4, 3.0], [9.5, 4.2], [12.5, 4.6], [9.0, 3.8], [5.0, 3.0], [1.4, 1.2]]), [(1, -.4), (.2, .35), (0, 1), (-.2, .35), (-1, -.4)],
                                   ref=C.no_carta(se, *q[2])[1], ponta=False))
        o.append(C.solido("crista_folhas", fs, ctx.mat("ouro"), 40))
    elif n == 5:
        vs, gar = [], []
        L = float(ca.a.max())
        for s in (-1, 1):
            for alt, dm, g in ((70, 26, 22), (60, 23, 50), (45, 20, 78)):
                p, nn = C.no_carta(ca, s * L * (1 - g / 180), 2, 5)
                h = nn * [1, 1, 0]
                h /= np.linalg.norm(h)
                d = h * math.cos(math.radians(35)) + np.array([0, 0, math.sin(math.radians(35))])
                vs.append(C.cristal(p, d, alt, dm, afunda=4))
                gar.append(C.varrer(np.array([p - d * .007, p + d * .004, p + d * .011]), np.array([1.4, 1.4, 1.12]) * dm / 2, C.HEXA, ref=(0, 1, .1), ponta=False))
        o += [C.solido("cristais", vs, ctx.mat("cristal"), 20), C.solido("garras_prata", gar, ctx.mat("prata"), 30)]
    elif n == 6:
        ossos, luz = [], []
        for cam in GARRAS:
            for s in (-1, 1):
                p = V.curva(np.array(cam) * [s, 1, 1], .017)
                # empurra para fora: a costela passa 22 por fora do pano até a garra, sem tocar
                u = np.linspace(0, 1, len(p))
                for i, q in enumerate(p):
                    lo, nn, _, dd = t.find_nearest(Vector(q))
                    fora = (Vector(q) - Vector((0, -.05, q[2]))).normalized()
                    nn = nn if nn.dot(fora) > 0 else -nn
                    dist = (Vector(q) - lo).dot(nn)
                    alvo = .014 + .010 * min(1, u[i] * 3)
                    if dist < alvo:
                        p[i] = q + np.array(nn) * (alvo - dist)
                fim = p[-1] - p[-2]                                     # a garra abre para fora e para cima
                fim = fim / np.linalg.norm(fim)
                p = np.vstack([p, p[-1] + fim * .016 + np.array([s * .006, 0, .004])])
                from scipy import ndimage as ndi
                p[1:-1] = ndi.gaussian_filter1d(p, 1.0, axis=0, mode="nearest")[1:-1]
                u = np.linspace(0, 1, len(p))
                r = np.interp(u, [0, .12, .28, .5, .78, 1], [7, 10.5, 12.5, 12, 8.5, .5])
                dentro = np.array([(Vector(q) - Vector((0, -.05, q[2] - .02))).normalized() for q in p])
                ossos.append(C.varrer(p, np.stack([r, r * .66], 1), C.OSSO_CHATO, ref=dentro))
                luz.append(C.varrer(p[1:-2] - dentro[1:-2] * r[1:-2, None] * .60e-3, np.stack([r * .72, r * .30], 1)[1:-2], C.LOSANGO, ref=dentro[1:-2]))
        o += [C.solido("costelas_capuz", ossos, ctx.mat("osso_negro"), 30), C.solido("costelas_luz", luz, ctx.mat("luz"))]
    return o


def modelar(n, ctx):
    ctx.posar()
    ca, nu, se, ro, t = cartas(ctx)
    ma = [o for o in mascara(n, ctx, ro) if o]
    V.ao_raios(ma, [ctx.arvore("capuz", "corpo")], n=14)
    fo = [o for o in aro(n, ctx, ca) + fecho(n, ctx, nu, t) + corpo_do_nivel(n, ctx, ca, nu, se, t) if o]
    V.ao_raios(fo, [t], n=14)
    out = []
    g = {}
    for o in ma + fo:
        g.setdefault(o.data.materials[0].name, []).append(o)
    for i, v in enumerate(g.values()):
        out.append(ARM._juntar(v, f"cabeca_{i}"))
    return C.prender_na_pose(out, ctx.arm, P + "Head")
