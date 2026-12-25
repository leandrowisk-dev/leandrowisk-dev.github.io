"""Segunda família do Venâncio, linha Do Claustro (design-familia-2.md): as peças de vestir. A vara está em arma_b.py.

  python3 kits/familia_b.py --base <base.blend> [--encaixes pernas,peito,cabeca,bracos,pes,carta] [--saida pasta] [--sem-pintura]

Sai kits/glb/<encaixe>_t1b.glb, uma malha e um material por peça, no mesmo esqueleto. Barra, gola e touca são o pano do `corpo.glb`
recortado e empurrado (pano_b.py); o resto é modelado por cima, com os pesos do pano que está por baixo.
Medidas em mm; z e x em metros, em T-pose; frente = -Y, esquerda dele = +X.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
for _p in (AQUI.parent, AQUI.parents[2] / "estudio", AQUI):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import bpy  # noqa: E402,F401
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

import comum as C  # noqa: E402
import miudos_b as MB  # noqa: E402
import pano_b as B  # noqa: E402
import pintura_b as PB  # noqa: E402
import texturas as T  # noqa: E402
import volume as V  # noqa: E402
from volume import gauss, liso  # noqa: E402

CORPO = AQUI / "glb" / "corpo.glb"
unit = B.unit


def aviso(*a):
    print("[família b]", *a, flush=True)


def paleta():
    return json.loads((AQUI / "design-familia-2.json").read_text(encoding="utf-8"))["paleta"]


def ruido(P, celula, semente, oitavas=3):
    """Ruído do espaço, -0,5 a 0,5: igual nas duas malhas (cheia e leve)."""
    return T.ruido3(np.asarray(P, np.float32), celula, semente, oitavas) - 0.5


def onda(x, passo, semente):
    """Ruído de uma volta fechada (x em radianos), -1 a 1."""
    r = np.random.default_rng(semente)
    n = max(int(round(2 * math.pi / passo)), 3)
    k = np.asarray(x) / (2 * math.pi) * n
    v = r.uniform(-1, 1, n)
    i = np.floor(k).astype(int)
    f = k - i
    f = f * f * (3 - 2 * f)
    return v[i % n] * (1 - f) + v[(i + 1) % n] * f


# ==========================================================================
# Barra pesada: pele de carneiro em volta da barra da saia
# ==========================================================================
TOPO = 0.195
SELO_Z, SELO_R = 0.085, 18.0


def topo_da_barra(P):
    a = np.arctan2(P[:, 0], -P[:, 1])
    return TOPO + (4.5 * onda(a, 0.11, 21) + 3.5 * onda(a, 0.035, 22)) / 1000


def cristas(p, z=SELO_Z, quantas=14):
    """As 14 cristas das pregas na altura z: ângulo (rad) e ponto."""
    a = np.radians(np.arange(-180, 180, 1.0))
    arv, r, q = p.arvore(), [], []
    for x in a:
        d = Vector((math.sin(x), -math.cos(x), 0))
        h = arv.ray_cast(Vector((0, 0, z)) + d * .8, -d, .8)
        r.append(.8 - h[3] if h[0] is not None else 0)
        q.append(h[0] if h[0] is not None else (0, 0, 0))
    r = np.array(r)
    s = np.convolve(np.r_[r[-3:], r, r[:3]], np.ones(7) / 7, "valid")
    pico = [i for i in range(360) if s[i] >= max(s[(i + k) % 360] for k in range(-7, 8))]
    pico = sorted(sorted(pico, key=lambda i: -(s[i] - min(s[(i + k) % 360] for k in range(-14, 15))))[:quantas])
    return a[pico], np.array([tuple(q[i]) for i in pico])


TODAS = ("attack", "cast", "death", "death", "hit", "idle-loop", "run-loop", "summon", "turn_l", "turn_r", "walk-loop", "attack_2", "attack_3", "burst", "dash", "ult_tenebrae",
         "shovel_smash", "scythe_spin", "harvest", "order", "pit")


def malha_da_barra(saia, leve=False):
    """(V, F, W, mm abaixo da borda de cima, anel). `leve`: as faces da própria saia leve, sem partir nem reduzir: ficam paralelas às dela."""
    d = (saia.V[:, 2] - topo_da_barra(saia.V)) * 1000
    p = saia.faces((d[saia.F] < 25).any(1))
    if not leve:
        p = B.refinar(p, lambda c: np.where(c[:, 2] > TOPO - .025, .016, .030), 3)
    d = (p.V[:, 2] - topo_da_barra(p.V)) * 1000
    p = B.sem_migalhas(B.cortar(p, d))
    d = (topo_da_barra(p.V) - p.V[:, 2]) * 1000                              # mm abaixo da borda de cima
    alto = V.liso(TOPO, .06, p.V[:, 2])
    h = 6.0 + 4.0 * alto + 3.6 * ruido(p.V, .017, 31, 2) + 2.0 * ruido(p.V, .05, 32, 2)
    h = 2.6 + (h - 2.6) * np.sqrt(np.clip(1 - (1 - np.clip(d / 13, 0, 1)) ** 2, 0, 1))                       # a lã arredonda na beira

    def aneis(q):                                                           # em cima entra na lã; em baixo a bainha da saia já dá a volta para dentro
        cima = q[:, 2] > .125
        f = lambda x, y: np.where(cima, x, y)                               # noqa: E731
        g = 1.6 * ruido(q, .013, 33, 1)
        return [(f(2.8 + g, np.nan), f(0.5, 0.0)), (f(-1.5, -.5), f(-1.0, -2.0))]
    Vv, F, W, orig, anel = B.fechar(p, h, aneis, alisa=0 if leve else 2, minimo=3.0, Bs=B.poses(TODAS, 5))
    if not leve:
        Vv, F, W, k = B.enxugar(Vv, F, W, 2440)
        anel, orig = anel[k], orig[k]
    return B.por_cima(Vv, F, W, anel, saia, B.poses(TODAS, 4)), F, W, np.maximum(d[orig], 0), anel


def barra(ctx, saia, mats):
    n = saia.V.shape[0]
    Vv, F, W, desce, _ = malha_da_barra(saia)
    out = [B.objeto("faixa", Vv, F, W, saia.ossos, mats["pelego"], 70, dict(fb_v=desce / 200))]
    # ---- selos de chumbo, um por crista, cada um com o peso de um ponto só
    ang, q = cristas(saia)
    arv = V.arvore(out[0])
    r = np.random.default_rng(5)
    for i, (a, x) in enumerate(zip(ang, q)):
        f = np.array([math.sin(a), -math.cos(a), 0])
        hit = arv.ray_cast(Vector(x + f * .08), Vector(-f), .12)
        c = np.array(hit[0]) if hit[0] is not None else x + f * .009
        _, nn, w = saia.em(x[None] + 0)
        nn = unit(nn[0] * [1, 1, .6] + f * .8)
        out += selo(f"chumbo{i:02d}", c - nn * .0012, nn, w, saia.ossos, mats, r)
    out += alfinete_da_barra(saia, arv, mats)
    aviso("barra:", {o.name: len(o.data.polygons) for o in out[:2]}, "total", sum(len(o.data.polygons) for o in out), "de", n, "pontos")
    return out


def selo(nome, c, n, w, ossos, mats, r):
    """Bula de chumbo: bolacha torta, lábio em volta do cunho e a orelha por onde passa o cordão."""
    cima = unit(np.array([0, 0, 1.0]) - n * n[2])
    lado = np.cross(cima, n)
    k = 11
    a = np.arange(k) * 2 * math.pi / k + r.uniform(0, 1)
    fora = SELO_R * (1 + .05 * np.sin(2 * a + r.uniform(0, 6)) + .035 * np.sin(3 * a + r.uniform(0, 6)))
    giro = r.uniform(-.12, .12)
    an = [(fora, -1.0), (fora * .95, 6.0), (fora * .72, 4.8)]
    P = [c + ((np.cos(a + giro) * R)[:, None] * lado + (np.sin(a + giro) * R)[:, None] * cima + np.full(k, h)[:, None] * n) / 1000 for R, h in an]
    P.append((c + n * 5.4 / 1000)[None])
    F = []
    for i in range(len(an) - 1):
        for j in range(k):
            q = (j + 1) % k
            F += [(i * k + j, i * k + q, (i + 1) * k + q), (i * k + j, (i + 1) * k + q, (i + 1) * k + j)]
    m = (len(an) - 1) * k
    F += [(m + j, m + (j + 1) % k, m + k) for j in range(k)]
    P, F = np.vstack(P), np.array(F)
    if np.cross(P[F[-1][1]] - P[F[-1][0]], P[F[-1][2]] - P[F[-1][0]]) @ n < 0:
        F = F[:, ::-1]
    o = [B.objeto(nome, P, F, w, ossos, mats["chumbo"], 50)]
    q = [c + (cima * u + lado * v + n * h) / 1000 for u, v, h in ((SELO_R * .72, -2.5, 4.6), (SELO_R + 3, -1.6, 7.5), (SELO_R + 21, .8, -2.5))]
    Vc, Fc = C.corda(np.array(q), 5.0, 3, .6)
    o.append(B.objeto(nome + "_cordao", Vc, Fc, w, ossos, mats["corda"], 120))
    return o


def alfinete(nome, a, b, n, w, ossos, mat, diam=3.0, cabeca=7.0, some=.30):
    """Alfinete que entra e sai do pano: haste em arco (o trecho do meio fica por baixo) e cabeça redonda."""
    a, b, n = (np.asarray(x, float) for x in (a, b, n))
    s = np.array([-.02, .16, .32, .68, .84, 1.0])
    h = np.array([2.6, 2.4, -2.4, -2.4, 2.2, 1.6])
    p = a + (b - a) * s[:, None] + n * h[:, None] / 1000
    haste = C.varrer(p, np.array([1, 1, 1, 1, .9, .25]) * diam / 2, C.circulo(5), ref=n)
    d = unit(a - b)
    x, y = n, np.cross(d, n)
    k, an = 6, [(0, -.5), (.75, -.35), (1, 0), (.75, .35), (0, .5)]
    P = [p[0] + (d * z + (x * math.cos(t) + y * math.sin(t)) * rr / 2) * cabeca / 1000 for rr, z in an[1:-1] for t in np.arange(k) * 2 * math.pi / k]
    P += [p[0] + d * z * cabeca / 1000 for z in (-.5, .5)]
    F = [f for i in range(2) for j in range(k) for q in [(j + 1) % k] for f in ((i * k + j, i * k + q, (i + 1) * k + q), (i * k + j, (i + 1) * k + q, (i + 1) * k + j))]
    F += [f for j in range(k) for q in [(j + 1) % k] for f in ((3 * k, q, j), (3 * k + 1, 2 * k + j, 2 * k + q))]
    P, F = np.array(P), np.array(F)
    if np.cross(P[F[0][1]] - P[F[0][0]], P[F[0][2]] - P[F[0][0]]) @ (P[F[0]].mean(0) - p[0]) < 0:
        F = F[:, ::-1]
    Vv, Ff = np.vstack([haste[0], P]), np.vstack([haste[1], F + len(haste[0])])
    return [B.objeto(nome, Vv, Ff, w, ossos, mat, 50)]


def alfinete_da_barra(saia, arv, mats):
    x = Vector((.030, .6, .150))
    p = arv.ray_cast(x, Vector((0, -1, 0)), .6)[0]
    q = arv.ray_cast(x - Vector((.052, 0, .012)), Vector((0, -1, 0)), .6)[0]
    if p is None or q is None:
        return []
    _, n, w = saia.em(np.array([(p + q) / 2]))
    return alfinete("alfinete", p, q, n[0], w, saia.ossos, mats["bronze"], 3.4, 9.0)


# ==========================================================================
# Cilício: gola de crina, coluna e as cordas dos 41 nós
# ==========================================================================
COLO = ((-180, 1.458), (-150, 1.470), (-120, 1.496), (-90, 1.522), (-60, 1.518), (-40, 1.508), (-20, 1.492), (0, 1.484))    # por onde o capuz desce
EIXO = -.045
DO_COLO, DA_BARRA, MECHA = 15.0, 79.0, (15.0, 25.0)
CORTE = 60.0


def _ang(P):
    return np.degrees(np.arctan2(P[:, 0], -(P[:, 1] - EIXO)))


def curva_do_colo(la):
    from scipy.interpolate import CubicSpline
    a, z = np.array([x for x in COLO] + [(-x, y) for x, y in COLO[::-1][1:]]).T
    f = CubicSpline(a, z, bc_type="periodic")
    arv, pts = la.arvore(), []
    for x in np.arange(-180, 180, 1.0):
        d = Vector((math.sin(math.radians(x)), -math.cos(math.radians(x)), 0))
        h = arv.ray_cast(Vector((0, EIXO, float(f(x)))) + d * .5, -d, .5)
        pts.append(h[0])
    return f, np.array([tuple(q) for q in pts])


def campos_da_gola(P, f, colo, barra_):
    """(mm do colo para baixo, mm até a barra da mozeta)."""
    s = B.distancia(colo, P) * np.where(P[:, 2] <= f(_ang(P)), 1, -1)
    return s, barra_(P) if callable(barra_) else barra_


def campo_da_gola(P, f, colo, barra_):
    s, e = campos_da_gola(P, f, colo, barra_)
    a = np.radians(_ang(P))
    d = np.maximum(DO_COLO + 1.5 * onda(a, .12, 41) - s, DA_BARRA + 3.0 * onda(a, .16, 42) + 2.0 * onda(a, .05, 43) - e)
    t = np.clip((s - DO_COLO) / CORTE, 0, 1)
    fenda = 12.5 * (1 - t) ** .75 - np.abs(P[:, 0]) * 1000
    fenda = np.where((P[:, 1] < -.1) & (s < DO_COLO + CORTE), fenda, -99)
    return np.maximum(d, fenda)


def altura_da_gola(P, d):
    """5 na nuca, 12 nos ombros, 9 à frente; a beira cai redonda."""
    x = np.abs(P[:, 0])
    h = np.where(P[:, 1] > 0, 5 + 7 * V.liso(.105, .175, x), 9 + 3 * V.liso(.08, .17, x))
    k = V.liso(-.05, .03, P[:, 1])
    frente, tras = 9 + 3 * V.liso(.08, .17, x), 5 + 7 * V.liso(.105, .175, x)
    h = frente * (1 - k) + tras * k
    h = h - np.where(h > 6, 1.6, .3) * (ruido(P, .022, 44, 2) + .5) * 1.6
    b = np.clip(-d / 11, 0, 1)
    return 1.6 + (h - 1.6) * np.sqrt(1 - (1 - b) ** 2)


def malha_da_gola(la, leve=None):
    """(V, F, W, atributos, e tudo o que a franja usa). `leve`: a mozeta cheia, quando `la` é a leve; o recorte segue a medida da cheia,
    senão a beira não calha com a franja."""
    dona = leve or la
    f, colo = curva_do_colo(dona)
    borda = dona.borda()
    baixo = np.isin(borda, B.volta(borda)[0]).all(1)                        # a volta mais comprida é a barra da mozeta
    hem = B.adensar(dona.V, borda[baixo])
    ate = B.Andada(dona, hem, B.guarda())
    campo = lambda P: campo_da_gola(P, f, colo, ate)                          # noqa: E731
    usa = lambda x: x.faces(((campo(x.V) < 20) | (ate(x.V) < DA_BARRA))[x.F].any(1))              # com a barra inteira: é dela que se mede  # noqa: E731
    p = B.refinar(usa(dona), lambda c: np.where(np.abs(campo(c)) < 14, .0135, .027), 3)
    e = ate.nos(p)                                                          # exato, na malha; vai pelo corte numa coluna a mais dos pesos
    if leve:
        q = B.refinar(usa(la),
                      lambda c: np.where((np.abs(c[:, 0]) < .034) & (c[:, 1] < -.1), .017, np.where(np.abs(campo(c)) < 14, .032, 9)), 2)
        p, e = q, p.levar(e, q.V)
    p.W = np.c_[p.W, e / 1000]
    p = B.sem_migalhas(B.cortar(p, campo_da_gola(p.V, f, colo, e)))
    e, p.W = p.W[:, -1] * 1000, p.W[:, :-1]
    d = campo_da_gola(p.V, f, colo, e)
    h = altura_da_gola(p.V, d)
    s, e = campos_da_gola(p.V, f, colo, e)
    Vv, F, W, orig, anel = B.fechar(p, h, [(1.8, .4), (-1.5, -.8)], alisa=0 if leve else 1, minimo=1.5)
    Vv = B.por_cima(Vv, F, W, anel, la, B.poses((), 1), teto=9.0, voltas=2,
                    so=(e[orig] < 130) & (p.V[orig][:, 0] < -.1) & (p.V[orig][:, 1] > -.02))        # a prega do ombro direito, só na guarda
    return Vv, F, W, dict(fb_v=s[orig] / 400, fb_e=np.clip(-d[orig], 0, 60) / 60), e, hem, p, colo


def cilicio(ctx, la, mats):
    Vv, F, W, at, e, hem, p, colo = malha_da_gola(la)
    out = [B.objeto("gola", Vv, F, W, la.ossos, mats["crina"], 75, at)]
    arv = la.arvore()
    out += [franja(la, arv, e, hem, p, mats)]
    out += atilhos(la, arv, mats, colo)
    V.ao_raios(out, [V.arvore(out[0])], n=14)
    ctx.posar()
    out += costas(ctx, mats)
    aviso("cilício:", {o.name: len(o.data.polygons) for o in out})
    return out


def franja(la, arv, e, hem, p, mats):
    """22 tufos de crina que passam da beira, cada um em três pontas; assentam no pano, com o peso do ponto de baixo."""
    b = p.borda()
    fora = b[e[b].mean(1) < DA_BARRA + 9]                            # só a volta de fora
    pts = p.V[B.volta(fora)[0]]
    x = B.M.Malha(p.V, p.F, p.W).posar(B.guarda())[B.volta(fora)[0]]          # reparte pela medida na guarda: na prega do ombro não amontoa
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(x, axis=0), axis=1))]
    r = np.random.default_rng(46)
    arvh = cKDTree(hem)
    Ps, Fs, Ws, n = [], [], [], 0
    N = 22
    for i in range(N):
        s0 = (i + .5 + r.uniform(-.28, .28)) / N * s[-1]
        tomba = r.uniform(-.45, .45)
        L_ = r.uniform(*MECHA)
        for dx, kl, kw in ((0, 1.0, 1.0), (-11, .78, .9), (12, .70, .9), (-22, .50, .8), (23, .58, .8)):
            q = np.array([np.interp(s0 + (dx + r.uniform(-3, 3)) / 1000, s, pts[:, k]) for k in range(3)])
            _, k = arvh.query(q)
            par = hem[k] - q
            _, nn, _ = la.em(q[None], arv)
            nn = nn[0]
            par = unit(par - nn * (par @ nn))
            lado = np.cross(nn, par)
            dr = unit(par + lado * (tomba + r.uniform(-.35, .35) + dx * .014))
            c = L_ * kl
            t = np.array([-13.0, c * .30, c])
            curva = q + dr * t[:, None] / 1000 + lado * (r.uniform(-3, 3) * (np.maximum(t, 0) / c) ** 2)[:, None] / 1000
            Q, NN, WW = la.em(curva, arv)
            alto = np.array([4.6, 3.6, 1.2])
            meia = np.array([[7.0 * kw, 2.2], [5.6 * kw, 2.3], [.6, .6]])
            cen = Q + NN * alto[:, None] / 1000
            v, f = C.varrer(cen, meia, [(1, -.6), (0, 1), (-1, -.6)], ref=nn, ponta=False)
            quem = cKDTree(cen).query(v)[1]
            Ps.append(v)
            Fs.append(f + n)
            Ws.append(WW[quem])
            n += len(v)
    return B.objeto("franja", np.vstack(Ps), np.vstack(Fs), np.vstack(Ws), la.ossos, mats["crina"], 100)


def no_pano(la, arv, pts, alt):
    """Linha (x, z) à frente da mozeta, com altura mm por ponto: (pontos, normais, pesos)."""
    P = []
    for x, z in pts:
        h = arv.ray_cast(Vector((x / 1000, -.6, z)), Vector((0, 1, 0)), .6)
        P.append(np.array(h[0]))
    Q, N, W = la.em(np.array(P), arv)
    return Q + N * np.asarray(alt, float)[:, None] / 1000, N, W


def cordao(nome, la, arv, pts, alt, diam, mat, lados=5):
    """Cordão que corre pelo pano, com o peso do ponto de baixo em cada anel."""
    c, _, W = no_pano(la, arv, pts, alt)
    v, f = C.corda(c, diam, lados, .22)
    w = 1 / (cKDTree(c).query(v, k=2)[0] + 1e-4)
    k = cKDTree(c).query(v, k=2)[1]
    return B.objeto(nome, v, f, np.einsum("nk,nkj->nj", w / w.sum(1, keepdims=True), W[k]), la.ossos, mat, 120)


def atilhos(la, arv, mats, colo):
    """Dois cordões que atam o corte da frente, cada um com o nó e as pontas caídas."""
    z0 = colo[np.abs(_ang(colo)) < 1][:, 2].mean() - DO_COLO / 1000
    out = []
    for i, (dz, meia) in enumerate(((.013, 17), (.034, 13))):
        z = z0 - dz
        k = 1 if i else -1
        out.append(cordao(f"atilho{i}", la, arv, [(-meia - 4, z), (-meia, z + .001), (-meia * .4, z + .001 * k), (0, z), (meia * .4, z - .001 * k), (meia, z + .001), (meia + 4, z)],
                          [-1, 11, 11.5, 11.5, 11.5, 11, -1], 4.4, mats["corda"]))
        out.append(cordao(f"atilho{i}_no", la, arv, [(-5, z + .004), (4, z - .005), (5, z + .004), (-4, z - .006)], [11, 15.5, 15, 11], 5.0, mats["corda"]))
        for s in (-1, 1):
            out.append(cordao(f"atilho{i}_{s}", la, arv, [(s * 2, z), (s * 5, z - .010), (s * (7 + 2 * i), z - .024), (s * (6 + 3 * i) + 2, z - .036 - .004 * s)],
                              [14, 13.5, 12, 11.5], 4.2, mats["corda"], 4))
    return out


def costas(ctx, mats):
    """Coluna de 14 vértebras e sacro, em osso cru, sem trilho, e uma corda de nós de cada lado: 21 à esquerda, 20 à direita."""
    import armadura as ARM
    import peito
    import props as PR
    zs = peito.lugares_da_coluna()
    pano = ctx.solta("escapulario_costas")
    t = V.arvore(pano)
    info, _ = PR.coluna({"osso": mats["osso_cru"], "tinta_preta": mats["osso_cru"]}, t, zs[0], zs[-1], zs[-1] - .076, tris=peito.TRIS_OSSO, costura=False)
    o = ARM._juntar([x for q in info for x in q["objs"]], "coluna_ossos")
    for lay in list(o.data.uv_layers):
        o.data.uv_layers.remove(lay)
    peito._pesos_da(o, ctx.solta("escapulario_coluna"))
    out = [o]
    esc = B.ler(CORPO, "osso__escapulario", "escapulario")
    esc = esc.faces(esc.V[esc.F].mean(1)[:, 1] > 0)
    arv = esc.arvore()
    r = np.random.default_rng(47)
    for lado, quantos in ((1, 21), (-1, 20)):
        z = np.linspace(1.236, .628 if lado > 0 else .640, 40)
        x = lado * (32 + 1.6 * np.sin(z * 23 + lado) + 1.0 * np.sin(z * 61)) / 1000
        P = np.array([tuple(arv.ray_cast(Vector((a, .7, c)), Vector((0, -1, 0)), .8)[0]) for a, c in zip(x, z)])
        Q, N, W = esc.em(P, arv)
        c = Q + N * 4.2 / 1000
        v, f = C.corda(c, 8, 5, .10)
        i = cKDTree(c).query(v)[1]
        nome = "disciplina_e" if lado > 0 else "disciplina_d"
        out.append(B.objeto(nome, v, f, W[i], esc.ossos, mats["corda"], 120))
        comp = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        onde = np.linspace(.030, comp[-1] - .012, quantos) + r.uniform(-.002, .002, quantos)
        Ps, Fs, Ws, n = [], [], [], 0
        for s in onde:                                                      # nó: três voltas apertadas, a do meio mais gorda
            p0 = np.array([np.interp(s, comp, c[:, k]) for k in range(3)])
            tg = unit(np.array([np.interp(s + .004, comp, c[:, k]) - np.interp(s - .004, comp, c[:, k]) for k in range(3)]))
            k = int(np.argmin(np.abs(comp - s)))
            u = unit(N[k] - tg * (N[k] @ tg))
            w = np.cross(tg, u)
            g = r.uniform(0, 6)
            fase = np.linspace(0, 2.2 * 2 * math.pi, 10)
            R = 4.4 + 1.0 * np.sin(np.linspace(0, math.pi, 10))
            q = p0 + (tg * np.linspace(-4.6, 4.6, 10)[:, None] + (np.cos(fase + g) * R)[:, None] * u + (np.sin(fase + g) * R)[:, None] * w) / 1000
            v, f = _tubo(q, 2.6, 3)
            Ps.append(v)
            Fs.append(f + n)
            Ws.append(np.repeat(W[k][None], len(v), 0))
            n += len(v)
        out.append(B.objeto(nome + "_nos", np.vstack(Ps), np.vstack(Fs), np.vstack(Ws), esc.ossos, mats["corda"], 120))
    V.ao_raios(out, [t], n=14)
    C.H._skin(o, ctx.arm)
    return out


def _tubo(q, raio, lados):
    t = np.gradient(q, axis=0)
    t = unit(t)
    u = np.cross(t, unit(q - q.mean(0)))
    u = unit(np.cross(u, t))
    w = np.cross(t, u)
    a = np.arange(lados) * 2 * math.pi / lados
    P = (q[:, None] + raio / 1000 * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None])).reshape(-1, 3)
    F = [f for i in range(len(q) - 1) for x in range(lados) for y in [(x + 1) % lados]
         for f in ((i * lados + x, i * lados + y, (i + 1) * lados + y), (i * lados + x, (i + 1) * lados + y, (i + 1) * lados + x))]
    return P, np.array(F)


# ==========================================================================
# Coifa: touca de linho por cima do capuz, nó na nuca e a boca atada
# ==========================================================================
def campo_da_touca(P, boca):
    a = np.abs(np.degrees(np.arctan2(P[:, 0], P[:, 1] + .055)))                # 0 = nuca, 90 = lados
    z = 1.642 + .028 * V.liso(28, 88, a) + .0012 * np.sin(np.radians(a) * 9)
    return np.maximum((z - P[:, 2]) * 1000, 25 - B.distancia(boca, P))


def malha_da_touca(la, leve=False):
    borda = la.borda()
    m = la.V[borda].mean(1)
    boca = B.adensar(la.V, borda[(m[:, 2] > 1.50) & (np.abs(m[:, 0]) < .08) & (m[:, 1] < -.1)])
    campo = lambda P: campo_da_touca(P, boca)                                 # noqa: E731
    d = campo(la.V)
    p = la.faces((d[la.F] < 20).any(1) & (la.V[la.F][:, :, 2].min(1) > 1.60))
    if not leve:
        p = B.refinar(p, lambda c: np.where((np.abs(PB.ate_a_costura(c)) < 9) | (np.abs(campo(c)) < 13), .0125, .020), 3)
    else:
        p = B.refinar(p, lambda c: np.where(np.abs(campo(c)) < 13, .024, .040), 1)
    p = B.sem_migalhas(B.cortar(p, campo(p.V)))
    d = campo(p.V)
    cost = PB.ate_a_costura(p.V)
    g = np.abs(((PB.gomo(p.V) + 26) % 52) - 26) / 26                              # 0 na costura, 1 no meio do gomo
    h = 4.6 + 1.8 * np.sin(np.clip(g, 0, 1) * math.pi / 2) + 2.6 * gauss(cost, 3.6) - 1.0 * gauss(np.abs(cost) - 9, 3.5)
    h = h * (.80 + .20 * liso(4, 40, -d)) + .9 * liso(13.5, 11, -d) + 1.8 * ruido(p.V, .030, 61, 2)                # a beira virada fica mais alta
    h = np.maximum(h, 3.4)
    Vv, F, W, orig, _ = B.fechar(p, h, [(3.0, .8), (2.0, -.6), (-1.2, -.2)], alisa=0)
    if not leve:
        Vv, F, W, k = B.enxugar(Vv, F, W, 3050)
        orig = orig[k]
    return Vv, F, W, dict(fb_e=np.clip(-d[orig], 0, 60) / 60)


def coifa(ctx, la, mats):
    Vv, F, W, at = malha_da_touca(la)
    out = [B.objeto("touca", Vv, F, W, la.ossos, mats["linho"], 55, at)]
    out += no_da_nuca(la, mats)
    V.ao_raios(out, [], n=14)
    out += boca_atada(ctx, mats)
    aviso("coifa:", {o.name: len(o.data.polygons) for o in out})
    return out


def fita(la, arv, pts, alt, larg, esp, mat, nome, giro=None):
    """Tira de pano sobre a nuca: pontos (x mm, z m) vistos de trás, altura e largura em mm por ponto."""
    P = np.array([tuple(arv.ray_cast(Vector((x / 1000, .6, z)), Vector((0, -1, 0)), .7)[0]) for x, z in pts])
    Q, N, W = la.em(P, arv)
    c = Q + N * np.asarray(alt, float)[:, None] / 1000
    n = unit(N.mean(0))
    s = np.linspace(0, len(c) - 1, 2 * len(c) - 1)
    k = np.arange(len(c))
    c2 = np.stack([np.interp(s, k, c[:, j]) for j in range(3)], 1)
    c2[1:-1] = .25 * c2[:-2] + .5 * c2[1:-1] + .25 * c2[2:]
    me = np.stack([np.interp(s, k, np.broadcast_to(larg, len(c))) / 2, np.interp(s, k, np.broadcast_to(esp, len(c))) / 2], 1)
    v, f = C.varrer(c2, me, [(1, 0), (.75, 1), (.25, .55), (-.3, 1), (-.8, .7), (-1, 0), (0, -.8)], ref=n, ponta=False,
                    giro=None if giro is None else np.interp(s, k, giro))
    return B.objeto(nome, v, f, W[cKDTree(c).query(v)[1]], la.ossos, mat, 60)


def no_da_nuca(la, mats):
    arv = la.arvore()
    M_ = mats["linho"]
    z = 1.650
    o = [fita(la, arv, [(-30, z + .003), (-15, z + .001), (0, z)], [6, 7, 8], [12, 17, 20], [5, 7, 9], M_, "no_e"),
         fita(la, arv, [(30, z + .002), (15, z + .001), (0, z)], [6, 7, 8], [12, 17, 20], [5, 7, 9], M_, "no_d"),
         fita(la, arv, [(-9, z + .013), (-6, z + .005), (4, z - .005), (8, z - .014)], [5, 11, 11, 5], [18, 22, 22, 18], [5, 8, 8, 5], M_, "no_volta"),
         fita(la, arv, [(4, z - .006), (13, z - .022), (18, z - .042), (22, z - .062)], [6.5, 6, 5, 4.5], [15, 20, 23, 25], [4.5, 3.6, 3.4, 3], M_, "ponta_e", [0, .1, .05, -.1]),
         fita(la, arv, [(-3, z - .006), (-10, z - .020), (-12, z - .038), (-9, z - .055)], [6.5, 6.5, 5.5, 4.5], [15, 19, 22, 24], [4.5, 3.6, 3.4, 3], M_, "ponta_d", [0, -.1, 0, .12])]
    a, b = (tuple(arv.ray_cast(Vector((x / 1000, .6, q)), Vector((0, -1, 0)), .7)[0]) for x, q in ((-15, z + .010), (13, z + .001)))
    _, n, w = la.em(np.array([a]), arv)
    n = n[0]
    return o + alfinete("alfinete", np.array(a) + n * .0085, np.array(b) + n * .0085, n, w, la.ossos, mats["bronze"], 2.6, 6.5)


def boca_atada(ctx, mats):
    """Tira de linho de 36 sobre a boca, por dentro do capuz, apertada: franze no meio e nos lados."""
    import cabeca as CB
    c = CB.cartas(ctx)[3]
    a, b = c.a.astype(np.float32), c.b.astype(np.float32)
    u = np.abs(a)
    meio = 4 - 2.0 * (u / 70) ** 2 + 1.2 * np.sin(a / 19 + .6)
    meia = 18.0 - 2.2 * gauss(a - 4, 14) + 1.0 * np.sin(a / 13)
    d = np.maximum(np.abs(b - meio) - meia, u - 108)
    x = b - meio
    dobra = np.sin(x / 2.9 + a / 26 + 1.2 * np.sin(a / 21)) * .9 + np.sin(x / 1.75 - a / 34 + 2) * .4
    top = 8.2 + dobra + 1.0 * V.ruido(a.shape, 16, 6) - 1.3 * gauss(b - meio + 1, 2.4) * liso(30, 14, u)
    top = top - 1.6 * liso(4, 0, -d) * 1.0
    o = C.folha("boca", c, d, 5.0, top, mats["linho"], 450, boleado=1.2, dentro_ate=6)
    V.ao_raios([o], [ctx.cache["cabeca"][4]], n=16)
    return C.prender_na_pose([o], ctx.arm, C.P + "Head")


# ==========================================================================
# Saída
# ==========================================================================
PECAS = {"pernas": barra, "peito": cilicio, "cabeca": coifa, "bracos": MB.mangas, "pes": MB.sandalias, "carta": MB.carta}
NOMES = {"pernas": "Barra pesada", "peito": "Cilício", "cabeca": "Coifa", "bracos": "Mangas de copista", "pes": "Sandálias", "carta": "Carta do bispo"}
PANO = {"pernas": ("osso__tunica", "saia"), "peito": ("osso__la", "capuz"), "cabeca": ("osso__la", "capuz"),
        "bracos": ("osso__la", "capuz"), "pes": ("cinza_mortalha", "pes"), "carta": ("osso__la", "capuz")}
TETO = {"pernas": 3500, "peito": 14000, "cabeca": 4500, "bracos": 3500, "pes": 4500, "carta": 400}


def cena(base):
    import kits as K
    bpy.ops.wm.open_mainfile(filepath=base)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    if arm.animation_data:
        arm.animation_data.action = None
    K.H.pose_descanso(arm)
    bpy.context.view_layer.update()
    return K, C.Contexto(arm, K.separar(), {"niveis": [{"paleta": paleta()}]}, 1)


def gerar(base, encaixes, saida=None, pinta=True, campos=None):
    K, ctx = cena(base)
    mats = {k: ctx.mat(k) for k in ctx.paleta if k not in ("risco_aceso", "carvao")}
    pasta = pathlib.Path(saida).resolve() if saida else AQUI / "glb"
    import armadura as ARM
    import pintura as PT
    ARM._juntar = PT.marcando(ARM._juntar)
    for e in encaixes:
        ctx.posar()
        obs = [o for o in PECAS[e](ctx, B.ler(CORPO, *PANO[e]), mats) if o]
        ctx.posar()
        for o in obs:
            if not any(m.type == "ARMATURE" for m in o.modifiers):
                C.H._skin(o, ctx.arm)
            if not o.data.attributes.get("ao"):
                V.ao_raios([o], [], n=8)
        C.acabar(obs, 1)
        nome = e if e == "carta" else f"{e}_t1b"
        if pinta:
            obs = PB.pintar(PT, e, obs, paleta())
            PB.gravar(nome, pasta, campos)
        ob = K.juntar(obs, nome)
        ob.data.validate(verbose=False)
        n = K.tris(ob)
        kb = K.exportar([ob], ctx.arm, pasta / f"{nome}.glb", cor=not pinta) // 1024
        aviso(NOMES[e], n, "triângulos", f"(teto {TETO[e]})" + (" ACIMA" if n > TETO[e] else ""), kb, "kB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=os.environ.get("VENANCIO_BLEND"), required="VENANCIO_BLEND" not in os.environ)
    ap.add_argument("--encaixes", default=",".join(PECAS))
    ap.add_argument("--saida")
    ap.add_argument("--campos", help="pasta onde guardar os campos por texel, para niveis_b.py")
    ap.add_argument("--sem-pintura", action="store_true")
    a_ = ap.parse_args()
    gerar(a_.base, a_.encaixes.split(","), a_.saida, not a_.sem_pintura, a_.campos)
