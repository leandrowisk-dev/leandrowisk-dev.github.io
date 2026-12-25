"""Segunda família, peças pequenas: Mangas de copista, Sandálias e a carta do bispo. Quem abre a cena, pinta e grava é familia_b.py.

A carta não é do Cilício comum: sai sozinha em `carta.glb` e só a peça única "Carta sem Resposta" a usa, por cima da gola.
Medidas em mm; pontos em metros, em T-pose.
"""
from __future__ import annotations

import math

import numpy as np
from mathutils import Vector
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull, cKDTree

import armadura as ARM
import comum as C
import pano_b as B
import pintura_b as PB
import volume as V
from volume import caixa2, gauss, liso

P = C.P
unit = B.unit

# ==========================================================================
# Mangas de copista
# ==========================================================================
DO_PUNHO, COMPRIDA = 22.0, 168.0                                             # de 22 a 190 acima do punho
JANELA_B = 84.0                                                              # meio da janela, na carta


def _folga_esquerda(ctx, t_pele):
    """O mesmo alargamento de bracos.py, medido até o fim desta manga (que é mais comprida)."""
    t = ctx.arvore("habito_tronco")
    eixo = {}
    for ld in ("Left", "Right"):
        o = ctx.arm.data.bones[P + ld + "ForeArm"]
        p = np.array(o.tail_local)
        d = np.array(o.head_local) - p
        eixo[ld] = p, d / np.linalg.norm(d)
    us, dif = np.arange(.014, .204, .006), []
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
    return eixo["Left"], us, ndi.maximum_filter1d(dif, 3) + .0006


def _altura_da_manga(a, b, v, sem):
    """Franzida nas duas bocas, frouxa no meio, com quatro dobras que dão a volta sem fechar o anel."""
    x = b / COMPRIDA
    corpo = 3.4 + 6.2 * np.maximum(np.sin(np.clip(x, 0, 1) * math.pi), 0) ** .8
    h = corpo.copy()
    for i, (c, forca) in enumerate(((.20, 1.0), (.40, .85), (.60, 1.0), (.80, .9))):
        onde = c * COMPRIDA + 7 * np.sin(v * math.pi * (1 + i % 2) + 1.7 * i + sem) + 4 * np.sin(v * 2 * math.pi * 2 + i)
        larg = 7.5 + 2.0 * np.sin(v * math.pi + 2.1 * i)
        vivo = .55 + .45 * np.sin(v * math.pi * 1.0 + 2.4 * i + sem)
        d = b - onde
        h = h + forca * vivo * (4.6 * np.exp(-(d / larg) ** 2) - 2.6 * np.exp(-((d - larg * 1.55) / (larg * .8)) ** 2))       # crista e o vale depois dela
    boca = np.minimum(b, COMPRIDA - b)
    franze = np.exp(-((boca - 13) / 9) ** 2) * np.sin(v * math.pi * 17 + 1.3 * np.sin(v * 9 + sem))
    h = h + 1.1 * franze + .9 * V.ruido(a.shape, 13, 5 + int(sem))
    h = h - 2.6 * np.exp(-((boca - 12.5) / 2.6) ** 2) + .8 * liso(10.5, 8, boca)                        # o cordão da bainha aperta; a beira abre
    return np.clip(h, 2.9, 14.0).astype(np.float32)


def mangas(ctx, _, mats):
    ctx.posar()
    t = ctx.arvore("corpo")
    c = ARM.carta_antebraco(t, ctx.arm, DO_PUNHO / 1000, COMPRIDA / 1000)
    o = ctx.arm.data.bones[P + "RightForeArm"]
    p = np.array(o.tail_local)
    d = np.array(o.head_local) - p
    PB.BRACO.update(punho=p, d=d / np.linalg.norm(d))
    a, b = c.a.astype(np.float32), c.b.astype(np.float32)
    meio = np.minimum(np.abs(a[0]), np.abs(a[-1]))[None]
    v = a / meio
    torta = 1.6 * np.sin(v * math.pi * 2 + .6) + .9 * np.sin(v * math.pi * 5)
    boca = np.abs(b - COMPRIDA / 2 - torta * np.sign(b - COMPRIDA / 2)) - COMPRIDA / 2
    # rasgo: 24 x 84, mais estreito nas pontas, beira roída
    y = b - JANELA_B
    jan = caixa2(a, y, 12 - 4.5 * (np.abs(y) / 42) ** 3 + .8 * np.sin(b / 3.7) + .6 * np.sin(b / 1.9 + 1), 42, 7)
    saida = []
    top = _altura_da_manga(a, b, v, .4)
    top = top - (top - 4.2) * liso(20, 4, jan) * .75 + 1.2 * gauss(jan - 3.5, 2.2)                      # o rasgo assenta e a beira dele enrola
    ab = [(s * 17.5, JANELA_B + y0) for y0 in np.linspace(-34, 34, 6) for s in (-1, 1)]
    top = C.furos(c, top, ab, 5.0, 1.6)
    d_ = C.folha("manga_d", c, np.maximum(boca, -jan), 1.3, top, mats["linho"], 1020, dentro_ate=5, boleado=1.4, vivo=60)
    # cordão cruzado sobre o rasgo: a veia vê-se por baixo
    alto = top + 2.0
    cor = []
    ys = np.linspace(-34, 34, 6)
    for s in (-1, 1):
        q = []
        for i in range(6):
            lado = s * (1 if i % 2 else -1)
            q.append(C.no_carta(c, lado * 17.5, JANELA_B + ys[i], C.no_campo(c, top, lado * 17.5, JANELA_B + ys[i]) - .6)[0])
            if i < 5:
                ym = JANELA_B + (ys[i] + ys[i + 1]) / 2
                for f, (x, h) in zip((-.45, 0, .45), ((lado * 9, 0), (0, 1.3 * s + 1.3), (-lado * 9, 0))):
                    q.append(C.no_carta(c, x, ym + f * (ys[1] - ys[0]) * .8, C.no_campo(c, alto, lado * 15, ym) + h - .8)[0])
        cor.append(C.corda(np.array(q), 4.2, 4, .22))
    for s, fim in ((-1, (-9, 122 + 14)), (1, (11, 122 + 17))):                                         # laço e pontas em cima
        cor.append(C.corda(np.array([C.no_carta(c, x, y_, C.no_campo(c, top, x, y_) + h)[0]
                                     for x, y_, h in ((s * 17.5, JANELA_B + 34, -.5), (s * 5, JANELA_B + 40, 3.4), (-s * 3, JANELA_B + 43, 4.6), (fim[0], fim[1], 2.0))]), 4.2, 4, .22))
    volta = lambda y0, h, n=20, sem=0: np.array([C.no_carta(c, float(meio[0, 40]) * x * .985, y0 + 1.6 * math.sin(5 * x + sem),  # noqa: E731
                                                           C.no_campo(c, top, float(meio[0, 40]) * x * .985, y0) + h)[0] for x in np.linspace(-1, 1, n)])
    nos = []
    for y0, sem in ((12.5, 0), (COMPRIDA - 12.5, 2)):                                                   # a bainha atada em cada boca, com nó no lado de fora
        nos.append(C.corda(volta(y0, .9, 20, sem), 3.8, 4, .25))
        for q in (((38, y0 - 3, 1.5), (43, y0 + 2, 4.6), (39, y0 + 5, 4.4), (36, y0 - 1, 3.2)), ((41, y0, 3.4), (46, y0 + 7, 2.4), (45, y0 + 17, 1.8)), ((40, y0, 3.4), (37, y0 + 8, 2.2), (39, y0 + 14, 1.6))):
            nos.append(C.corda(np.array([C.no_carta(c, x, y_, C.no_campo(c, top, x, y_) + h)[0] for x, y_, h in q]), 3.8, 4, .25))
    corda = C.cordas("atilho_d", cor + nos, mats["corda"])
    (q0, n0), (q1, n1) = (C.no_carta(c, x, y_, C.no_campo(c, top, x, y_) + h) for x, y_, h in ((-30, 133, 2.6), (-22, 152, .4)))
    pino = [C.solido("alfinete", [ _haste(q0 + (q0 - q1) * .06, q1, 1.5, 5), _cabeca(q0 + (q0 - q1) * .06, 3.2) ], mats["bronze"], 60)]
    direita = [d_, corda] + pino
    # a esquerda: sem rasgo, só a bainha atada; vive dentro da manga larga do hábito
    top = np.minimum(_altura_da_manga(a, b, v, 2.6), 11.0)
    e_ = C.folha("manga_e", c, boca, 1.3, top, mats["linho"], 640, dentro_ate=5, boleado=1.4, vivo=60)
    nos = [C.corda(volta(y0, .9, 16, sem), 3.8, 4, .3) for y0, sem in ((12.5, 1), (COMPRIDA - 12.5, 3))]
    esquerda = [e_, C.cordas("atilho_e", nos, mats["corda"])]
    V.ao_raios(direita, [t], n=14)
    V.ao_raios(esquerda, [t], n=14)
    ctx.cache["folga_esq_b"] = _folga_esquerda(ctx, t)
    saida = C.prender_na_pose(direita, ctx.arm, P + "RightForeArm")
    esq = C.espelhar(C.prender_na_pose(esquerda, ctx.arm, P + "RightForeArm"), ctx.arm)
    for x in esquerda:
        B.bpy.data.objects.remove(x, do_unlink=True)
    (p, d), us, dif = ctx.cache["folga_esq_b"]
    for x in esq:
        co = np.empty(len(x.data.vertices) * 3)
        x.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        u = (co - p) @ d
        r = co - p - u[:, None] * d
        r /= np.linalg.norm(r, axis=1, keepdims=True) + 1e-9
        x.data.vertices.foreach_set("co", (co + r * np.interp(u, us, dif)[:, None]).ravel())
        x.data.update()
        x.name = x.name.replace("_esp", "")
    print("[família b] mangas:", {x.name: len(x.data.polygons) for x in saida + esq})
    return saida + esq


def _haste(a, b, raio, lados):
    t = np.linspace(0, 1, 4)[:, None]
    q = np.asarray(a) * (1 - t) + np.asarray(b) * t
    e = unit(np.asarray(b) - np.asarray(a))
    u = unit(np.cross(e, np.eye(3)[np.abs(e).argmin()]))
    w = np.cross(e, u)
    g = np.arange(lados) * 2 * math.pi / lados
    r = raio / 1000 * np.array([1, 1, .9, .15])
    Vv = (q[:, None] + r[:, None, None] * (np.cos(g)[:, None] * u + np.sin(g)[:, None] * w)[None]).reshape(-1, 3)
    F = [f for i in range(3) for x in range(lados) for y in [(x + 1) % lados]
         for f in ((i * lados + x, i * lados + y, (i + 1) * lados + y), (i * lados + x, (i + 1) * lados + y, (i + 1) * lados + x))]
    return Vv, np.array(F)


def _cabeca(p, raio):
    """Bolinha de alfinete, 32 triângulos."""
    n = 8
    g = np.arange(n) * 2 * math.pi / n
    Vv = [(0, 0, 1)] + [(s * math.cos(x), s * math.sin(x), z) for z, s in ((.45, .89), (-.45, .89)) for x in g] + [(0, 0, -1)]
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    F += [f for i in range(n) for j in [(i + 1) % n] for f in ((1 + i, 1 + n + i, 1 + n + j), (1 + i, 1 + n + j, 1 + j))]
    F += [(1 + n + i, 1 + 2 * n, 1 + n + (i + 1) % n) for i in range(n)]
    return np.asarray(p) + np.array(Vv) * raio / 1000, np.array(F)


# ==========================================================================
# Sandálias
# ==========================================================================
SOLA_H, SOLA_FORA, CORREIA = 12.0, 14.0, 9.0


def _contorno(v, fora):
    """Casco convexo da pegada, afastado `fora` mm: (eixo s, meia largura, meio) por estação."""
    h = v[ConvexHull(v).vertices]
    g = np.arange(64) * 2 * math.pi / 64
    q = (h[:, None] + fora / 1000 * np.stack([np.cos(g), np.sin(g)], 1)[None]).reshape(-1, 2)
    return q[ConvexHull(q).vertices]


def _corte(pol, y):
    """x mínimo e máximo do polígono na altura y."""
    r = []
    for a, b in zip(pol, np.roll(pol, -1, 0)):
        if (a[1] - y) * (b[1] - y) <= 0 and a[1] != b[1]:
            r.append(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]))
    return min(r), max(r)


def _sola(nome, bota, sg, arm, lado, mats):
    """Tábua de freixo talhada à volta do pé: beira redonda, um pouco cavada em cima, partida na dobra dos dedos pelos pesos."""
    v = bota.V[(bota.V[:, 0] * sg > 0) & (bota.V[:, 2] < .030)][:, :2]
    pol = _contorno(v, SOLA_FORA)
    y0, y1 = pol[:, 1].min() + .0006, pol[:, 1].max() - .0006
    tb = arm.data.bones[P + lado + "ToeBase"].head_local
    u = np.unique(np.r_[(1 - np.cos(np.linspace(0, math.pi, 17))) / 2, (np.array([-.012, 0, .012]) + tb.y - y0) / (y1 - y0)])
    ys = y0 + (y1 - y0) * u
    perfil = [(1.0, 0.6, -1.6), (1.0, 3.2, 0), (1.0, SOLA_H - 2.6, 0), (1.0, SOLA_H, -2.4), (0.0, SOLA_H - 1.2, 0), (-1.0, SOLA_H, -2.4), (-1.0, SOLA_H - 2.6, 0), (-1.0, 3.2, 0), (-1.0, 0.6, -1.6)]
    Vv, k = [], len(perfil)
    r = np.random.default_rng(5 if sg > 0 else 6)
    for i, y in enumerate(ys):
        a, b = _corte(pol, y)
        m, w = (a + b) / 2, (b - a) / 2 + r.uniform(-.7, .7) / 1000
        fim = min(i, len(ys) - 1 - i)
        for s, z, rec in perfil:
            Vv.append((m + s * max(w + rec / 1000, .001), y, z / 1000 + (.0008 * math.sin(i * 1.3) if z > 5 else 0) - (.0016 if fim == 0 and z > 5 else 0)))
    F = []
    for i in range(len(ys) - 1):
        for x in range(k):
            q = (x + 1) % k
            F += [(i * k + x, (i + 1) * k + x, (i + 1) * k + q), (i * k + x, (i + 1) * k + q, i * k + q)]
    n = (len(ys) - 1) * k
    F += [(0, x, x + 1) for x in range(1, k - 1)] + [(n, n + x + 1, n + x) for x in range(1, k - 1)]
    Vv, F = np.array(Vv), np.array(F)
    c = Vv.mean(0)
    nn = np.cross(Vv[F[:, 1]] - Vv[F[:, 0]], Vv[F[:, 2]] - Vv[F[:, 0]])
    if (nn * (Vv[F].mean(1) - c)).sum() < 0:
        F = F[:, ::-1]
    W = np.zeros((len(Vv), len(bota.ossos)))
    dedo = liso(tb.y + .010, tb.y - .010, Vv[:, 1])
    W[:, bota.ossos.index(lado + "ToeBase")] = dedo
    W[:, bota.ossos.index(lado + "Foot")] = 1 - dedo
    return B.objeto(nome, Vv, F, W, bota.ossos, mats["sola"], 50)


def _no_pe(bota, arv, sg, pts):
    """Pontos por cima da bota: (y, ângulo em graus em volta do eixo do pé, altura mm). 0 = peito do pé, + = para fora."""
    out, N = [], []
    for y, g, h in pts:
        q = bota.V[(bota.V[:, 0] * sg > 0) & (np.abs(bota.V[:, 1] - y) < .016)]
        cx, topo = (q[:, 0].min() + q[:, 0].max()) / 2, q[:, 2].max()
        c = np.array([cx, y, min(.35 * topo, .030)])
        d = np.array([math.sin(math.radians(g)) * sg, 0, math.cos(math.radians(g))])
        x = arv.ray_cast(Vector(c + d * .16), Vector(-d), .16)
        p = np.array(x[0]) if x[0] is not None else c + d * .03
        out.append(p + d * h / 1000)
        N.append(d)
    out = np.array(out)
    out[:, 2] = np.maximum(out[:, 2], (SOLA_H - 1.0) / 1000)
    return out


def _liso(q, voltas=2):
    q = q.copy()
    for _ in range(voltas):
        q[1:-1] = .25 * q[:-2] + .5 * q[1:-1] + .25 * q[2:]
    return q


def sandalias(ctx, bota, mats):
    ctx.posar()
    out = []
    arv = bota.arvore()
    for lado, sg in (("Left", 1), ("Right", -1)):
        sola = _sola(f"sola_{lado}", bota, sg, ctx.arm, lado, mats)
        out.append(sola)
        partes, cent = [], []

        def por(q, lados=5, diam=CORREIA):
            v, f = C.corda(q, diam, lados, .16)
            partes.append((v, f))
            cent.append(q)
        ya, yb = -.128, -.052                                                # à frente, antes da dobra dos dedos; atrás, no peito do pé
        for s, sobe in ((1, 0), (-1, CORREIA * .8)):
            g = np.linspace(-112, 112, 15) * s
            y = np.interp(np.linspace(0, 1, 15), [0, .2, .8, 1], [ya, ya + .008, yb - .008, yb])
            h = 3.6 + sobe * gauss(np.linspace(-1, 1, 15), .30)
            por(_liso(_no_pe(bota, arv, sg, list(zip(y, g, h))), 1))
        # volta do tornozelo: um anel um pouco caído para a frente, com nó do lado de fora
        x = bota.V[(bota.V[:, 0] * sg > 0) & (np.abs(bota.V[:, 2] - .100) < .012)]
        c = np.array([(x[:, 0].min() + x[:, 0].max()) / 2, (x[:, 1].min() + x[:, 1].max()) / 2, .100])
        g = np.radians(np.linspace(0, 360, 25))
        anel = []
        for q in g:
            d = np.array([math.sin(q) * sg, math.cos(q), 0])
            z = np.array([0, 0, -.010 * -math.cos(q) - .004])
            t = arv.ray_cast(Vector(c + z + d * .12), Vector(-d), .12)
            anel.append((np.array(t[0]) if t[0] is not None else c + z + d * .036) + d * .0036)
        anel = np.array(anel)
        anel[:-1] = np.stack([ndi.gaussian_filter1d(anel[:-1, k], 1.0, mode="wrap") for k in range(3)], 1)
        anel[-1] = anel[0]
        por(anel)
        for s in (-1, 1):                                                    # do X ao tornozelo, por trás
            a, b = _no_pe(bota, arv, sg, [(yb, 112 * s, 3.6), (yb + .030, 100 * s, 4.0)]), anel[(6 if s > 0 else 18)]
            por(_liso(np.array([a[0], a[1], (a[1] + b) / 2 + [s * sg * .003, 0, 0], b]), 0), 4, 8.0)
        p = anel[7]
        d = unit(p - [c[0], c[1], p[2]])
        t = np.array([0, 0, 1.0])
        w = np.cross(d, t)
        por(np.array([p - w * .009 + d * .001, p - w * .004 + d * .007 + t * .005, p + w * .005 + d * .008 - t * .003, p + w * .004 + d * .003 - t * .007, p - w * .005 + d * .006 - t * .003, p - w * .002 + d * .008 + t * .006]), 4, 8.0)
        for s, comp in ((-1, .026), (1, .033)):
            por(np.array([p + d * .006, p + d * .008 + w * s * .006 - t * .008, p + d * .005 + w * s * .010 - t * comp]), 4, 6.5)
        v, f, n = [], [], 0
        for a, b in partes:
            v.append(a)
            f.append(b + n)
            n += len(a)
        v = np.vstack(v)
        # pesos da bota por baixo; o que toca a sola vai com a sola
        _, _, W = bota.em(v, arv)
        k = np.zeros_like(W)
        k[:, bota.ossos.index(lado + "Foot")] = 1
        r = liso(.030, .014, v[:, 2])[:, None]
        out.append(B.objeto(f"correia_{lado}", v, np.vstack(f), W * (1 - r) + k * r, bota.ossos, mats["corda"], 120))
        # tacha de bronze onde a corda entra na sola
        ta = [C.solido(f"tacha_{lado}", [_cabeca(_na_beira(sola, sg, y), 4.0) for y in (ya, yb)], mats["bronze"], 60)]
        C.H.prender(ta[0], ctx.arm, P + lado + "Foot")
        out += ta
    V.ao_raios(out, [V.arvore(ctx.solta("pes_panos"))], n=12)
    print("[família b] sandálias:", {x.name: len(x.data.polygons) for x in out})
    return out


def _na_beira(sola, sg, y):
    v = np.array([q.co for q in sola.data.vertices])
    q = v[(np.abs(v[:, 1] - y) < .02) & (np.abs(v[:, 2] - .0032) < .002)]
    x = q[(q[:, 0] * sg).argmax()]
    return np.array([x[0], y, .0066])


# ==========================================================================
# A carta do bispo (peça solta)
# ==========================================================================
def carta(ctx, la, mats, gola=None):
    """Pergaminho dobrado em três, 44 x 70, por cima da gola de crina, com o peso de um ponto só; um alfinete segura-o."""
    arv = la.arvore()
    (x0, z0), giro = PB.CARTA, math.radians(-5)
    h = arv.ray_cast(Vector((x0, -.6, z0)), Vector((0, 1, 0)), .6)
    o, n, w = la.em(np.array([h[0]]), arv)
    # plano: a média das normais por baixo dela
    G = [arv.ray_cast(Vector((x0 + a, -.6, z0 + b)), Vector((0, 1, 0)), .6)[0] for a in (-.02, 0, .02) for b in (-.033, -.012, 0, .012, .033)]
    G = np.array([tuple(q) for q in G if q is not None])                     # em baixo pode já não haver mozeta
    nn = unit(np.linalg.svd(G - G.mean(0))[2][2])
    nn = nn if nn[1] < 0 else -nn
    X = unit(np.cross([0, 0, 1.0], nn))
    X = X if X[0] > 0 else -X
    Y = unit(np.cross(nn, X))
    Y = Y if Y[2] > 0 else -Y
    X, Y = X * math.cos(giro) + Y * math.sin(giro), Y * math.cos(giro) - X * math.sin(giro)
    gola_h = 13.5
    base = np.array(h[0])
    folga = max(float(((g - base) @ nn)) for g in G) * 1000
    partes = []

    def folha(xs, ys, alto, esp):
        """Folha com as duas faces: alto(x, y) mm acima da gola."""
        nx, ny = len(xs), len(ys)
        Vv, F = [], []
        for s in (0, 1):
            for y in ys:
                for x in xs:
                    Vv.append(base + (X * x + Y * y + nn * (gola_h + folga + alto(x, y) - s * esp)) / 1000)
        i = lambda s, a, b: s * nx * ny + b * nx + a                         # noqa: E731
        for a in range(nx - 1):
            for b in range(ny - 1):
                F += [(i(0, a, b), i(0, a + 1, b), i(0, a + 1, b + 1)), (i(0, a, b), i(0, a + 1, b + 1), i(0, a, b + 1))]
                F += [(i(1, a, b), i(1, a + 1, b + 1), i(1, a + 1, b)), (i(1, a, b), i(1, a, b + 1), i(1, a + 1, b + 1))]
        roda = [(a, 0) for a in range(nx - 1)] + [(nx - 1, b) for b in range(ny - 1)] + [(a, ny - 1) for a in range(nx - 1, 0, -1)] + [(0, b) for b in range(ny - 1, 0, -1)]
        for k, (a, b) in enumerate(roda):
            c, d = roda[(k + 1) % len(roda)]
            F += [(i(0, a, b), i(1, a, b), i(1, c, d)), (i(0, a, b), i(1, c, d), i(0, c, d))]
        return np.array(Vv), np.array(F)
    curva = lambda x, y: .9 * math.sin(y / 17) + 1.1 * (x / 22) ** 2 * (1 if y < 0 else .3)          # noqa: E731
    xs = np.array([-22, -15, 0, 14, 22.0])
    partes.append(folha(xs, np.linspace(-35, 35, 6), lambda x, y: curva(x, y), 2.2))
    partes.append(folha(xs * .985, np.array([-34, -22, -8, 4.0]), lambda x, y: curva(x, y) + 1.4 + 2.6 * max(0, (y + 30) / 34) ** 2 * (1 + .25 * x / 22), .9))      # dobra de baixo, que abriu um pouco
    partes.append(folha(xs * .97, np.array([1, 12, 24, 34.0]), lambda x, y: curva(x, y) + 1.3 + 2.0 * max(0, (30 - y) / 29) ** 2 * (1 - .3 * x / 22) + 1.4 * (y < 8), .9))      # dobra de cima
    obs = [C.solido("carta", partes, mats["pergaminho"], 45)]
    a = base + (X * -12 + Y * 26 + nn * (gola_h + folga + 4.6)) / 1000
    b = base + (X * 9 + Y * 20 + nn * (gola_h + folga + 3.4)) / 1000
    obs.append(C.solido("alfinete", [_haste(a, b, 1.5, 6), _cabeca(a, 3.3)], mats["bronze"], 60))
    k = np.argsort(-w[0])[:4]
    for q in obs:
        q.vertex_groups.clear()
        for j in k:
            if w[0, j] > 1e-3:
                q.vertex_groups.new(name=B.nome_do_osso(la.ossos[j])).add(range(len(q.data.vertices)), float(w[0, j] / w[0, k].sum()), "REPLACE")
        C.H._skin(q, ctx.arm)
    V.ao_raios(obs, [], n=14)
    print("[família b] carta:", {x.name: len(x.data.polygons) for x in obs})
    return obs


__all__ = ["mangas", "sandalias", "carta", "cKDTree"]
