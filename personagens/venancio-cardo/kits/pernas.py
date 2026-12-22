"""Encaixe `pernas`: Bacia. Duas asas de osso ilíaco nos lados da cintura, por cima da corda e do cinto, 100% `Hips`.
Carta: a = mm em volta (centro a 110 graus da frente, + = para trás), b = z - 0,9975 (mm). Modela a esquerda e espelha.

A forma é a do osso: leque largo em cima com a crista enrolada para fora, cova funda no meio, dois bicos (frente e trás),
recorte dos dois lados e um pé estreito, que uma garra prende no couro do cinto."""
from __future__ import annotations

import math

import numpy as np
from mathutils import Vector
from scipy import ndimage as ndi

import armadura as ARM
import comum as C
import volume as V
from volume import caixa2, gauss, liso, smax

P = C.P
CENTRO = (0.0, -0.035)
CRISTA = [(-104, 8), (-92, 27), (-68, 41), (-36, 50), (0, 54), (36, 54), (66, 47), (86, 33), (95, 13)]
PE = [(94, 3), (86, -4), (72, -6), (54, -14), (42, -27), (40, -42), (34, -52), (6, -54), (-22, -52), (-24, -42), (-25, -27), (-38, -12),
      (-62, -4), (-88, 0), (-104, 3)]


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
    bs = np.arange(-66, 72, 1.0)
    abre = 20 * np.clip((bs + 50) / 100, 0, 1.2) ** 1.4                   # 6 embaixo, 26 na borda de cima
    tf = np.radians(np.linspace(50, 170, 340))
    rr = np.interp(tf, th, r)[:, None] + (6 + abre)[None] / 1000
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
    cr = V.curva(CRISTA, .8)
    pe = V.curva(PE, .8)
    pol = np.vstack([cr, pe])
    if n == 3:                                                          # atrás a chapa acaba antes: as penas fazem a ponta
        pol = np.vstack([cr[cr[:, 0] < 84], V.curva([(84, 36), (78, 16), (70, -4)], .8), pe[pe[:, 0] < 70]])
    e = c.contorno(pol)
    ordem = np.argsort(cr[:, 0])
    arco = np.interp(a, cr[ordem, 0], cr[ordem, 1])                     # borda de cima (crista ilíaca)
    desce = c.dist(cr)                                                  # mm até a crista
    m = {1: "osso_cru", 2: "osso", 3: "aco", 4: "aco_escurecido", 5: "prata", 6: "osso_negro"}[n]
    osso = n in (1, 2, 6)
    # relevo do osso: crista enrolada, cova em leque, coluna que desce da crista ao pé
    cova = np.maximum(gauss(np.hypot((a + 42) / 1.35, b - 14), 21), gauss(np.hypot((a - 46) / 1.35, b - 15), 21))
    crista = np.sqrt(np.clip(1 - ((desce - 6) / 8.5) ** 2, 0, 1))
    pilar = gauss(a - 4 - .10 * b, 15) * liso(48, 20, b)
    k = {1: 1.0, 2: 1.0, 6: 1.0, 3: .55, 4: .60, 5: .60}[n]
    top = (9.0 if osso else 7.0) + k * (6.5 * crista - 5.8 * cova + 4.0 * pilar) + (.5 * V.ruido(a.shape, 9, 5) if osso else 0)
    base = 0.0 + 4.5 * k * crista - .5
    M = ctx.mat
    d, o = e, []
    F = lambda nome, d_, h0, h1, mat, tr, **q: o.append(C.folha(nome, c, d_, h0, h1, mat, tr, **{"dentro_ate": 10, "boleado": 1.0, **q}))  # noqa: E731
    if n == 1:
        furo = np.minimum(np.hypot(a + 44, b - 22), np.hypot(a - 48, b - 24)) - 4.5
        lasca = np.maximum(np.abs(a + 86 + .5 * (b - 14)) - 11 - 2.5 * np.sin(b / 3), 8 - b)
        d = np.maximum(np.maximum(e, -furo), -lasca)
    if n == 4:
        d = np.maximum(e, -C.quatro_lobos(a - 4, b - 14, 23))
    if n == 6:
        fen = np.maximum(np.abs(b - 9 - .10 * a - 5.0 * np.arcsin(np.sin(a / 9)) * 2 / math.pi) - 6.0 * np.clip(1 - np.abs(a) / 66, 0, 1) ** .5, np.abs(a) - 64)
        d = np.maximum(e, -fen)
        top = top + 2.5 * liso(8, 0, fen)
    F("asa", smax(d, e, 2.0), base, top, M(m), {1: 760, 2: 760, 3: 700, 4: 640, 5: 640, 6: 700}[n], boleado=2.4 if osso else .9, vivo=44 if osso else 34)

    def penas(dados, mat):
        """Penas ou garras na borda de trás: (a, b, comprimento, subida)."""
        ps = []
        for x, y, L, dz, w in dados:
            p, nn = C.no_carta(c, x, y, 5)
            p2, _ = C.no_carta(c, x - 12, y, 5)
            tg = (p - p2) / np.linalg.norm(p - p2) + np.array([0, 0, dz]) + nn * .35
            tg /= np.linalg.norm(tg)
            s_ = np.linspace(0, 1, 5)[:, None] * L / 1000
            ps.append(C.pena(p - tg * .022 + tg * s_ + nn * (s_ ** 2) * 2.2, w, nn, alto=4.4))
        o.append(C.solido("penas", ps, M(mat), 24))
    if n == 1:
        larg = 20 + 4 * np.sin(a / 11) + 3 * np.sin(a / 4.3)                                  # capa de couro dobrada na crista
        capa = top + 4.5 + .6 * V.ruido(a.shape, 9, 7)
        pts = [(x, float(np.interp(x, cr[ordem, 0], cr[ordem, 1]))) for x in np.linspace(-52, 70, 5)]
        F("capa", np.maximum(np.maximum(arco - b - larg, b - arco - 5), np.abs(a - 8) - 72), top - 6, C.furos(c, capa, [(x - 4, y - 15) for x, y in pts], 6), M("couro_gasto"), 330,
          boleado=2.2, dentro_ate=4)
        cor = []
        for x, y in pts:                                                                      # sai do furo e dobra na crista
            cor.append(C.corda(np.array([C.no_carta(c, x + dx, y + dy, capa + dh)[0] for dx, dy, dh in
                                         ((-4, -15.6, -6), (-3.8, -14.4, .4), (-2.6, -9, 2.6), (.6, 1.5, 2.2), (2, 6.5, -2), (3, 6, -11))]), 6))
        for dx in (0, 9):                                                                     # corda que dá volta no pé e no cinto
            cor.append(C.corda(np.array([C.no_carta(c, x, y, h)[0] for x, y, h in ((-36, -26 - dx, -4), (-24, -27 - dx, 11), (4, -29 - dx, 15), (32, -27 - dx, 11), (45, -26 - dx, -4))]), 8))
        o.append(C.cordas("cordas", cor, M("corda")))
    elif n == 2:
        F("aro", np.maximum(np.maximum(arco - b - 17, b - arco - 3), np.maximum(-96 - a, a - 96)), top - 7, top + 3.4, M("ferro"), 150, boleado=.8, dentro_ate=4)
        for x0 in (-40, 46):
            F(f"cinta{x0}", np.maximum(np.maximum(np.abs(a - x0) - 11, e - 2), b - arco), top - 7, top + 3.0, M("ferro"), 80, boleado=.8, dentro_ate=4)
        pr = [(x, float(np.interp(x, cr[ordem, 0], cr[ordem, 1])) - 8) for x in (-78, -40, 4, 46, 80)] + [(-40, 4), (46, 0)]
        o.append(C.rebites("reb", c, pr, top + 3.4, M("rebite"), 11, lados=6))
        p, _ = C.no_carta(c, 66, 47, 9)
        ve, bp = C.vela(p, 24, 30, (0, 0, 1), 21, lados=8, afunda=8)
        o += [C.solido("toco", [ve], M("cera"), 50), C.solido("pavio", [C.pavio(bp, 8, 4)], M("pavio"))]
        F("cera", np.minimum(np.hypot(a - 62, np.maximum(np.abs(b - 26) - 18, 0)) - 8, np.hypot(a - 77, np.maximum(np.abs(b - 30) - 10, 0)) - 6), 6, top + 7.0, M("cera"), 60,
          boleado=2.6, dentro_ate=2)
    elif n == 3:
        penas(((78, 30, 74, .30, 34), (80, 14, 80, -.05, 34), (72, -2, 66, -.42, 30)), "aco")
        o.append(C.friso("fio", c, cr[(cr[:, 0] > -100) & (cr[:, 0] < 82)] - [0, 3], 3.4, 2.4, top, M("latao"), fechada=False, n=22, perfil=[(-1, None), (-.6, .9), (.6, .9), (1, None)]))
    elif n == 4:
        o.append(C.friso("friso", c, C.recuar(pol, 4.8), 4.8, 2.6, top, M("ouro"), n=50, saia=5, macio=4, perfil=[(-1, None), (-.55, 1), (.55, 1), (1, None)]))
        o.append(C.friso("aro_j", c, C.linha_quatro_lobos(26, 4, 14), 4.4, 4.6, float(np.percentile(top[np.abs(C.quatro_lobos(a - 4, b - 14, 26)) < 2], 70)), M("ouro"), n=30, saia=6, perfil=[(-1, None), (-.55, 1), (.55, 1), (1, None)]))
        F("fundo", C.quatro_lobos(a - 4, b - 14, 23) - 2, .2, 1.6, M("fundo_janela"), 50, dentro_ate=2)
        import peito
        o.append(peito.osso_da_mao(ctx, "ossinho", c, 4, 14, 32, 1.4, .5))
    elif n == 5:
        import peito
        F("faixa", np.maximum(np.abs(arco - b - 20) - 11, np.maximum(-82 - a, a - 84)), top - 1.5, top + .8, M("esmalte"), 90, dentro_ate=2)
        F("runas", peito.runas(a, arco - b - 20, 8.5, np.maximum(-78 - a, a - 80)), top + .4, top + 1.9, M("runa"), 190, dentro_ate=2)
        o.append(C.friso("friso", c, C.recuar(pol, 3.2), 3.4, 2.2, top, M("prata"), n=42, saia=4, macio=3, perfil=[(-1, None), (-.5, 1), (.5, 1), (1, None)]))
        p, nn = C.no_carta(c, 92, 26, 6)
        dr = nn * .8 + np.array([0, .3, .75])
        dr /= np.linalg.norm(dr)
        o.append(C.solido("cristal", [C.cristal(p, dr, 40, 20)], M("cristal"), 20))
        o.append(C.solido("garra", [C.varrer(np.array([p - dr * .006, p + dr * .003, p + dr * .009]), np.array([1.4, 1.4, 1.12]) * 10, C.HEXA, ref=(0, 1, .1), ponta=False)], M("prata"), 30))
    elif n == 6:
        F("luz", np.maximum(fen - 2, e + 2), .3, 4.0, M("luz"), 160, dentro_ate=2)
        gs = []
        for x, y, L, dz in ((92, 28, 46, .45), (98, 8, 50, -.05), (76, -4, 42, -.60)):         # garras para trás e para fora
            p, nn = C.no_carta(c, x, y, 5)
            p2, _ = C.no_carta(c, x - 12, y, 5)
            tg = (p - p2) / np.linalg.norm(p - p2)
            gs.append(C.espinho(p - tg * .006, tg * .8 + nn * .62 + np.array([0, 0, dz]), L, 27, nn, .30, n=7))
        o.append(C.solido("garras", gs, M("osso_negro"), 28))
    if n != 1:                                                          # presilha: abraça o pé do osso e morde o couro do cinto
        gm = {2: "ferro", 3: "latao", 4: "ouro", 5: "prata", 6: "metal_preto"}[n]
        if n == 6:                                                      # forma fechada para a pintura: não mexer
            F("presilha", caixa2(a - 9, b + 38, 41, 8, 3), -4.0, ndi.gaussian_filter(np.where(e < 4, 13.0, 3.5), 2.5) + 1.8 * liso(3, 5, np.abs(b + 38)), M(gm), 110, boleado=1.0, dentro_ate=8)
        else:                                                           # fita de metal que sobe no pé do osso e volta ao couro
            x = np.linspace(-34, 52, 60)
            sobe = 1.5 + 10.5 * liso(-29, -19, a) * liso(47, 37, a)
            o.append(C.friso("presilha", c, np.stack([x, 0 * x - 38], 1), 8.0, 4.4 * np.clip(np.linspace(0, 6, 15), 0, 1) * np.clip(np.linspace(6, 0, 15), 0, 1), sobe, M(gm),
                             fechada=False, n=15, saia=9, macio=.6, perfil=[(-1, None), (-1, .35), (-.62, .9), (0, 1.1), (.62, .9), (1, .35), (1, None)]))
        o.append(C.rebites("pres_reb", c, [(-27, -38), (45, -38)], 5.0, M({2: "rebite", 3: "aco", 4: "ouro", 5: "prata", 6: "osso_negro"}[n]), 10, lados=6))
    o = [x for x in o if x]
    V.ao_raios(o, [t], n=18)
    g = {}
    for x in o:
        g.setdefault(x.data.materials[0].name, []).append(x)
    out = C.prender_na_pose([ARM._juntar(q, f"bacia_{i}") for i, q in enumerate(g.values())], ctx.arm, P + "Hips")
    return out + C.espelhar(out, ctx.arm, ("Hips", "Hips"))
