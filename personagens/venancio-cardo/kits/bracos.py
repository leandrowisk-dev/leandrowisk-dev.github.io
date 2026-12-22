"""Encaixe `bracos`: braçadeira com janela no dorso. Modela a direita (à vista) e espelha a esquerda (dentro da manga).
Carta: a = mm em volta (0 no dorso, + = frente), b = mm acima do punho (0 a 118)."""
from __future__ import annotations

import math

import numpy as np
from mathutils import Vector

import armadura as ARM
import comum as C
import volume as V
from volume import caixa2, gauss, liso, smin

P = C.P
B = 118.0


def alargar(obs, ctx, t_pele):
    """O braço esquerdo tem a manga justa da túnica por baixo: a peça espelhada abre, em cada altura, o que a manga
    passa da pele do direito."""
    if "folga_esq" not in ctx.cache:
        t = ctx.arvore("habito_tronco")
        eixo = {}
        for ld in ("Left", "Right"):
            o = ctx.arm.data.bones[P + ld + "ForeArm"]
            p = np.array(o.tail_local)
            d = np.array(o.head_local) - p
            eixo[ld] = p, d / np.linalg.norm(d)
        us, dif = np.arange(.014, .150, .006), []
        for u in us:
            m = 0.0
            for g in np.arange(36) * math.pi / 18:
                r = []
                for ld, arv in (("Left", t), ("Right", t_pele)):
                    p, d = eixo[ld]
                    lado = np.cross(d, [0, 0, 1.0]) * (1 if ld == "Left" else -1)
                    lado /= np.linalg.norm(lado)
                    q = np.cross(lado, d)
                    q = q * np.sign(q[2])
                    r.append(V.raio_max(arv, Vector(p + d * u), Vector(lado * math.cos(g) + q * math.sin(g)), .055))
                if r[0] and r[1]:
                    m = max(m, r[0] - r[1])
            dif.append(m)
        from scipy import ndimage as ndi
        ctx.cache["folga_esq"] = eixo["Left"], us, ndi.maximum_filter1d(dif, 3) + .0006
    (p, d), us, dif = ctx.cache["folga_esq"]
    for o in obs:
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        u = (co - p) @ d
        r = co - p - u[:, None] * d
        r /= np.linalg.norm(r, axis=1, keepdims=True) + 1e-9
        o.data.vertices.foreach_set("co", (co + r * np.interp(u, us, dif)[:, None]).ravel())
        o.data.update()
    return obs


def modelar(n, ctx):
    ctx.posar()
    if "braco" not in ctx.cache:
        t = ctx.arvore("corpo")
        ctx.cache["braco"] = ARM.carta_antebraco(t, ctx.arm, .022, B / 1000), t
    c, t = ctx.cache["braco"]
    a, b = c.a.astype(np.float32), c.b.astype(np.float32)
    meio = np.minimum(np.abs(a[0]), np.abs(a[-1]))[None]
    v = a / meio                                                     # -1 a 1 na volta
    boca = np.abs(b - B / 2) - B / 2
    jan = caixa2(a, b - B / 2, 12, 42, 8)
    M = lambda q: ctx.mat(q)                                         # noqa: E731
    o = []
    casca = lambda nome, d, h0, h1, mat, tr, **k: o.append(C.folha(nome, c, d, h0, h1, mat, tr, **{"dentro_ate": 5, "boleado": 1.0, **k}))  # noqa: E731
    vazado = np.maximum(boca, -jan)
    if n == 1:
        s = (b + 9 * v) / 42                                         # três voltas em espiral: degrau onde uma cobre a outra
        k = s % 1.0
        top = 3.6 + 3.4 * k + .5 * V.ruido(a.shape, 13, 3)
        casca("couro", np.maximum(vazado + .8 * np.sin(a / 6), -99), 1.5, top, M("couro_gasto"), 560, boleado=1.8)
        x = np.linspace(8, B - 8, 7)
        cor = []
        for f in (0, 1):
            pts = [C.no_carta(c, float(meio[0, 60]) * (.80 if (i + f) % 2 else -.80) , y, 8.5)[0] for i, y in enumerate(x)]
            # por fora do lado de baixo: os cruzamentos passam pela emenda da carta
            q = []
            for i in range(len(pts) - 1):
                q += [pts[i], C.no_carta(c, float(meio[0, 60]) * .995 * (1 if (i + f) % 2 else -1), (x[i] + x[i + 1]) / 2, 9.5)[0]]
            cor.append(C.corda(np.array(q + [pts[-1]]), 6))
        o.append(C.cordas("corda", cor, M("corda")))
        y = 96
        d = np.minimum(np.abs(caixa2(a - 34, b - y, 13, 16, 4) + 2.8) - 2.8, np.maximum(np.abs(b - y) - 2.2, np.abs(a - 34) - 13))
        casca("fivela", d, 6, 11.5, M("bronze"), 220, boleado=1.8, dentro_ate=2)
    elif n == 2:
        casca("couro", vazado, 1.5, 4.8 + .4 * V.ruido(a.shape, 13, 3), M("couro_marrom"), 520)
        for y in (17, 59, 101):
            d = np.maximum(np.maximum(np.abs(b - y) - 13, -(jan - 2) if y != 59 else -99), np.abs(v) - .93)
            casca(f"cinta{y}", d, 4, 8.4 + .5 * V.ruido(a.shape, 5, y) + 1.2 * liso(4.5, 3, np.abs(np.abs(b - y) - 13)), M("ferro"), 240, boleado=.8)
        o.append(C.rebites("reb", c, [(x, y) for y in (17, 59, 101) for x in (-34, 24, 44)], 9, M("rebite"), 9))
        d = smin((np.hypot(a - 34, np.maximum(np.abs(b - 82) - 26, 0)) - 6.5).astype(np.float32), (np.hypot(a - 45, np.maximum(np.abs(b - 92) - 14, 0)) - 5).astype(np.float32), 6)
        casca("cera", d, 5, 11.6, M("cera"), 200, boleado=2.6, dentro_ate=2)
    elif n == 3:
        casca("cano", np.maximum(vazado, boca), 1.5, 4.4, M("aco"), 420)
        for i, x0 in enumerate((-31, 0, 31)):
            x = a - x0
            u = np.clip((b - 4) / (B + 4), 0, 1)
            meia = 17 * np.interp(u, [0, .1, .5, .8, 1], [.55, .8, 1, .68, .03])
            d = np.maximum((np.abs(x) - meia) * .95, np.maximum(4 - b, b - B - 7))
            d = np.maximum(d, -(np.abs(x) - 3.2 * np.clip((b - B + 14) / 21, -1, 1)))          # só a ponta abre em V
            if i == 1:
                d = np.maximum(d, -(jan - 1))
            casca(f"pena{i}", d, 2.0, 7 + 1.2 * (i != 1) + 1.7 * gauss(x, 2) + 2.4 * (1 - np.abs(x) / 17), M("aco"), 260, boleado=.5)
        for y in (6, B - 22):
            casca(f"anel{y}", np.abs(b - y) - 4.5, 2, 10.6 - .10 * (b - y) ** 2, M("latao"), 260, boleado=1.4, dentro_ate=2)
    elif n == 4:
        casca("cano", vazado, 1.5, 5.6, M("aco_escurecido"), 480)
        for y in (7, B - 7):
            casca(f"anel{y}", np.abs(b - y) - 7, 2, 9.4 + 1.4 * gauss(np.abs(b - y) - 5, 1.4), M("ouro"), 340, boleado=1.2, dentro_ate=2)
        lob = np.minimum(jan, np.minimum(*[np.hypot(np.abs(a) - 9, b - B / 2 - s * 21) - 8 for s in (-1, 1)]))
        casca("moldura", np.abs(lob - 3.5) - 4, 3, 9 + gauss(lob - 3.5, 2), M("ouro"), 460, boleado=1.4, dentro_ate=2)
    elif n == 5:
        arcos = np.full(a.shape, 99., np.float32)
        sin = np.full(a.shape, 99., np.float32)
        W = float(meio.mean()) * 2 / 5
        import peito
        for i in range(-2, 3):
            x = a - i * W
            if i:
                arcos = np.minimum(arcos, C.ogiva(x, b, W / 2 - 5, 22, 102))
                sin = np.minimum(sin, peito.runas(np.where(np.abs(x) < W / 2, x + 8.5 + 17 * (i % 4), 0), (b - 56) * .75, 11, np.abs(x) - 7.5))
        janela = C.ogiva(a, b, 12, 17, 102)
        casca("campo", np.maximum(boca + 4, -janela), 1.5, 3.6, M("esmalte"), 320)
        casca("arcada", np.maximum(np.maximum(boca, -arcos), -janela), 1.6, 7.4 + 1.6 * liso(5, 3, np.abs(boca + 0)), M("prata"), 820, boleado=1.2)
        casca("runas", sin, 3.2, 5.0, M("runa"), 420, dentro_ate=2)
    elif n == 6:
        casca("cano", vazado, 1.5, 5.4 + 1.2 * liso(6, 1, np.abs(boca)), M("metal_preto"), 480)
        ossos, luz = [], []
        for i, (y0, y1, x1) in enumerate(((104, 84, .97), (84, 62, .97), (62, 41, .97), (42, 20, .97))):       # quatro dedos que saem de baixo e fecham no dorso
            u = np.linspace(0, 1, 12)
            x = float(meio[0, 60]) * (-x1 + u * (x1 - (.30 if i in (0, 3) else .34)))
            y = y0 + (y1 - y0) * u ** 1.4 - 3
            nos = 1 + .32 * np.exp(-((u - .30) / .07) ** 2) + .28 * np.exp(-((u - .66) / .06) ** 2)
            r = np.interp(u, [0, .75, 1], [7.4, 5.8, .8]) * np.where(u < .97, nos, 1)
            pts = np.array([C.no_carta(c, q, w, h)[0] for q, w, h in zip(x, y, 7 + 4.4 * np.sin(u * math.pi))])
            nn = np.array([C.no_carta(c, q, w, 0)[1] for q, w in zip(x, y)])
            ossos.append(C.varrer(pts, np.stack([r, r * .8], 1), C.OSSO_CHATO, ref=nn))
            if i < 3:
                luz.append(C.varrer(np.array([C.no_carta(c, q, w - 10.5, 6.0)[0] for q, w in zip(x[:9], y[:9])]), np.array([[2.8, 1.4]] * 9), C.LOSANGO, ref=nn[:9]))
        u = np.linspace(0, 1, 9)                                       # polegar, pela frente
        x, y = float(meio[0, 60]) * (.97 - .52 * u), 48 + 34 * u
        r = np.interp(u, [0, .7, 1], [8, 6.6, .8]) * (1 + .3 * np.exp(-((u - .45) / .08) ** 2))
        ossos.append(C.varrer(np.array([C.no_carta(c, q, w, 11)[0] for q, w in zip(x, y)]), np.stack([r, r * .8], 1), C.OSSO_CHATO,
                              ref=np.array([C.no_carta(c, q, w, 0)[1] for q, w in zip(x, y)])))
        d = np.array(ctx.arm.data.bones[P + "RightForeArm"].head_local - ctx.arm.data.bones[P + "RightForeArm"].tail_local)
        d /= np.linalg.norm(d)
        for y in (30, 62, 94):
            p, nn = C.no_carta(c, 27, y, 6)
            ossos.append(C.espinho(p, nn * .62 + d, 27, 15, nn, .1))
        o += [C.solido("mao", ossos, M("osso_negro"), 30), C.solido("mao_luz", luz, M("luz"))]
    o = [x for x in o if x]
    V.ao_raios(o, [t], n=14)
    g = {}
    for x in o:
        g.setdefault(x.data.materials[0].name, []).append(x)
    out = C.prender_na_pose([ARM._juntar(q, f"brac_{i}") for i, q in enumerate(g.values())], ctx.arm, P + "RightForeArm")
    return out + alargar(C.espelhar(out, ctx.arm), ctx, t)
