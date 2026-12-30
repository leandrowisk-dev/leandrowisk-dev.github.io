"""As armas da Bruxa do Fogo em modelo de jogo, cheias e leves, a partir das formas de `conceitos/armas_2.py`.

    LACAIO_CACHE=<pasta> BRUXA_TRAB=<pasta> python3 personagens/bruxa-do-fogo/armas_jogo.py [--so varinha orbe livro cajado] [--versao cheia leve] [--pinta | --registo]

Grava `pecas/arma_<nome>.glb`, `pecas_leve/arma_<nome>.glb` e `armas.json`. Cada malha do jogo é assente nas peças finas do desenho; o
relevo, a matéria e as brasas passam delas por raios, e a tinta é a do corpo (`tinta.py`). As imagens de prova: `provas_armas.py`.

Aqui a arma está como no desenho, em mm, +Z ao comprido. No ficheiro (glTF): varinha e cajado com +Z ao comprido, para o lado do polegar;
orbe e livro direitos, +Y para cima, com a origem no centro da bola e no lombo.
"""
import argparse
import json
import math
import os
import pathlib
import pickle
import sys
import tempfile
import time

AQUI = pathlib.Path(__file__).resolve().parent
for _n, _d in (("LACAIO_CACHE", "cache"), ("BRUXA_TRAB", "trab")):
    os.environ.setdefault(_n, str(pathlib.Path(tempfile.gettempdir()) / "bruxa-do-fogo" / _d))
sys.path.insert(0, str(AQUI))

import modelo as M  # noqa: E402  (primeiro: põe os caminhos do estúdio)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
from mathutils.geometry import tessellate_polygon  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402

sys.path.insert(0, str(AQUI / "conceitos"))                           # há outro `armas.py` no caminho
import armas_2 as D  # noqa: E402  (do conceito)
import exporta as X  # noqa: E402
import planta  # noqa: E402
import relevo  # noqa: E402
import superficie as S  # noqa: E402
import tinta as T  # noqa: E402
from cavalo import unit  # noqa: E402
from campo import curva  # noqa: E402
from parte import Parte, _arv, reduz, solda  # noqa: E402
from tinta import faixa, mix  # noqa: E402

A3 = lambda *p: np.array(p, float)  # noqa: E731
LEVE = [False]
vs = lambda cheia, leve: leve if LEVE[0] else cheia  # noqa: E731
MATS = ("madeira_varinha", "tabua", "carvao_aceso", "cobre", "ferro", "correia", "couro_queimado", "capa_brasa", "folha")
ATRS = ("racha", "carvao", "fenda")
QUADRO = dict(varinha=(1024, 128), orbe=(1024, 512), livro=(1024, 512), cajado=(1024, 512))
planta.QUADRO.update({"arma_" + n: q for n, q in QUADRO.items()})
relevo.IDS += ("arma",)


# --------------------------------------------------------------------------
# A forma fina: peças do desenho, com a matéria e o lume de cada vértice
# --------------------------------------------------------------------------
class Fina:
    def __init__(s, pecas, R=np.eye(3)):
        k = np.r_[0, np.cumsum([len(p.V) for p, _, _ in pecas])]
        s.V = np.vstack([p.V for p, _, _ in pecas]).astype(float) @ R / 1000            # R roda ao contrário: v' = R^T v
        s.N = unit(np.vstack([p.N for p, _, _ in pecas]).astype(float) @ R)
        s.F = np.vstack([p.F + a for (p, _, _), a in zip(pecas, k)])
        s.mat = np.concatenate([np.full(len(p.V), MATS.index("folha" if m == "folha_queimada" else m)) for p, m, _ in pecas])
        s.at = np.stack([np.concatenate([np.broadcast_to(np.asarray(x.get(a, 0), float), (len(p.V),)) for p, _, x in pecas]) for a in ATRS], 1)
        s.par = (s.V, s.N)                                             # sempre os mesmos arrays: as árvores guardam-se por eles
        s.b = BVHTree.FromPolygons(s.V.tolist(), s.F.tolist())

    def raio(s, O, d, longe):
        """Primeiro ponto de O para d (mm): distância ou nan."""
        out = np.full(len(O), np.nan)
        for i, (o, e) in enumerate(zip((O / 1000).tolist(), np.broadcast_to(d, O.shape).tolist())):
            h = s.b.ray_cast(Vector(o), Vector(e), longe / 1000)
            if h[0] is not None:
                out[i] = h[3] * 1000
        return out


# --------------------------------------------------------------------------
# Malhas (mm)
# --------------------------------------------------------------------------
def liga(A, tampa=(True, True)):
    """Liga anéis já feitos (m x k x 3) numa casca fechada."""
    m, k = A.shape[:2]
    F = []
    for i in range(m - 1):
        for j in range(k):
            a, b, c, d = i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j
            F += [(a, b, c), (a, c, d)]
    for q, i in ((0, 0), (1, m - 1)):
        if tampa[q]:
            F += [(i * k, i * k + j + 1, i * k + j)[::1 if q == 0 else -1] for j in range(1, k - 1)]
    return vira(A.reshape(-1, 3).astype(float), np.array(F))


def vira(V, F):
    """Faces para fora, pelo volume (ou pelo eixo, se for aberta nas pontas)."""
    c = V.mean(0)
    v = V[F] - c
    if np.einsum("ij,ij->i", v[:, 0], np.cross(v[:, 1], v[:, 2])).sum() < 0:
        F = F[:, ::-1]
    return V, F


def torno(fi, zs, lados, eixo=None, tampa=(False, False), rmax=75., gira=.5, R=np.eye(3)):
    """Um anel em cada cota, assente na forma fina. eixo(z) = (x, y); R leva +Z do torno para o eixo da peça."""
    zs = np.asarray(zs, float)
    an = (np.arange(lados) + gira) * 2 * math.pi / lados
    u = np.stack([np.cos(an), np.sin(an), 0 * an], 1)
    c = np.stack([np.r_[eixo(z) if eixo else (0, 0), z] for z in zs])
    u_, c_ = u @ R.T, c @ R.T
    r = np.stack([rmax - fi.raio(p + u_ * rmax, -u_, rmax) for p in c_])
    med = np.nanmedian(r, 1)[:, None]
    r = np.where(np.isfinite(r), np.clip(r, med * .8, med * 1.25), med) * (1 + (1 / math.cos(math.pi / lados) - 1) * .55)
    return liga(c_[:, None] + r[..., None] * u_, tampa)


def barra(pts, larg, gros, fora, n, folga=.3):
    """A barra chata do desenho em n secções de quatro cantos."""
    c = curva(np.asarray(pts, float), .8)
    s = np.linspace(0, 1, len(c))
    w = np.linspace(0, 1, n)
    L, G = (np.interp(w, np.linspace(0, 1, len(v)), v) / 2 + folga for v in (larg, gros))
    P = np.stack([np.interp(w, s, c[:, k]) for k in range(3)], 1)
    t = unit(np.stack([np.interp(w, s, x) for x in np.gradient(ndi.gaussian_filter1d(c, 8, axis=0, mode="nearest"), axis=0).T], 1))
    N = np.asarray(fora, float) - t * (t @ np.asarray(fora, float))[:, None]
    N = unit(N)
    B = np.cross(t, N)
    return liga(np.stack([P + a * L[:, None] * B + b * G[:, None] * N for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1))


def simplifica(p, n):
    """Contorno fechado com n pontos: saem os que menos área tiram."""
    p = [np.asarray(q, float) for q in p]
    ar = lambda a, b, c: abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))  # noqa: E731
    while len(p) > n:
        w = [ar(p[i - 1], p[i], p[(i + 1) % len(p)]) for i in range(len(p))]
        p.pop(int(np.argmin(w)))
    return np.array(p)


def laje(q, meia):
    """Chapa fechada de contorno q (n x 2), com meia grossura por ponto."""
    n = len(q)
    t = np.array(tessellate_polygon([[Vector((a, b, 0)) for a, b in q]]))
    V = np.vstack([np.c_[q, meia], np.c_[q, -meia]])
    F = [tuple(x) for x in t] + [tuple(x[::-1] + n) for x in t]
    ori = {(int(x[i]), int(x[(i + 1) % 3])) for x in t for i in range(3)}
    for i in range(n):
        a, b = (i, (i + 1) % n) if (i, (i + 1) % n) in ori else ((i + 1) % n, i)
        F += [(b, a, a + n), (b, a + n, b + n)]
    return vira(V, np.array(F))


def parte(nome, VF, fi=None, quina=40, folga=7., atr=None, no=None):
    """Peça do jogo. `folga` = de quanto acima da malha saem os raios (mm); atr = (canais por vértice, matéria) quando não há forma fina."""
    V, F = VF
    p = Parte(nome, "arma", "arma", np.asarray(V) / 1000, F, {"mao": 1.0}, fi.par if fi else None, quina)
    p.fi, p.folga, p.no = fi, folga / 1000, no
    if atr is not None:                                               # `Parte` só deita fora vértices soltos: aqui não os há
        assert len(p.V) == len(V), nome
        p.atr, p.mat = np.asarray(atr[0], float), atr[1]
    return p


def pele_de_fora(fi, centro, rmax, n):
    """O que se vê de fora de peças juntas à volta de um centro, numa só pele de n triângulos."""
    import bmesh
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=6, radius=1.0)
    b.verts.ensure_lookup_table()
    u = np.array([v.co[:] for v in b.verts])
    F = np.array([[v.index for v in f.verts] for f in b.faces])
    b.free()
    r = rmax - fi.raio(centro + u * rmax, -u, rmax)
    r = np.where(np.isfinite(r), r, np.nanmedian(r))
    viz = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
    for _ in range(5):                                                # as frestas estreitas ficam para a pintura
        s, w = r.copy(), np.ones(len(r))
        for a, c in (viz.T, viz.T[::-1]):
            np.add.at(s, a, r[c])
            np.add.at(w, a, 1)
        r = np.maximum(s / w, r - .9)
    V, F = reduz(u * r[:, None] / 1000, F, n)
    return vira(V * 1000 + centro, F)


def _inteira(V, F, vox):
    """Malha refeita em cubos de `vox` m: tapa os túneis que as rachas abrem e que não deixam reduzir."""
    me = bpy.data.meshes.new("_i")
    me.from_pydata((V * 10).tolist(), [], F.tolist())
    o = bpy.data.objects.new("_i", me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size = "VOXEL", vox * 10
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    e.calc_loop_triangles()
    V, F = np.array([v.co[:] for v in e.vertices]) / 10, np.array([t.vertices[:] for t in e.loop_triangles])
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
    return V, F


def reduzida(fi, n, vox=0):
    """A própria forma fina, colapsada até n triângulos e outra vez encostada a ela."""
    V, F = solda(*(_inteira(fi.V, fi.F, vox) if vox else (fi.V, fi.F)), 5)
    b = planta._bocados(F)
    F = F[b == np.bincount(b).argmax()]                               # só a casca de fora: há bolhas por dentro
    v, f = reduz(V, F, n)
    d, i = _arv(fi.V).query(v, k=6)
    alvo = fi.V[i].mean(1)
    return vira((v + np.clip(alvo - v, -.0025, .0025)) * 1000, f)


# --------------------------------------------------------------------------
# 1. Varinha
# --------------------------------------------------------------------------
def varinha():
    fi = Fina(D.varinha().l)
    c = curva(np.array(D.GALHO, float), .7)
    zs = vs([-69.6, -67.5, -62, -56.2, -54.6, -50.3, -48.6, -44, -14, 12, 31, 38.5, 43.2, 45.4, 48.8, 51.6, 56, 62, 118, 180, 240, 280, 295.4], [-69.4, -64, -55, -50, -46, 6, 37, 45, 50, 62, 180, 295])
    ps = [parte("vara", torno(fi, zs, vs(8, 6), lambda z: (np.interp(z, c[:, 2], c[:, 0]), np.interp(z, c[:, 2], c[:, 1])), (True, True), 20), fi, 50, 4)]
    return dict(partes=ps, chama=.294, ponta=.296, fim=-.070)


# --------------------------------------------------------------------------
# 2. Orbe
# --------------------------------------------------------------------------
def orbe():
    l = D.orbe().l
    n = D._centros()
    solta = np.array([D.VIRA @ x @ unit(A3(.62, -.30, .72)) > .80 for x in n])
    fi = Fina([l[0]] + [l[1 + k] for k in range(D.NP) if not solta[k]])
    V, G = pele_de_fora(fi, A3(0, 0, 0), 135, vs(640, 170))
    ps = [parte("bola", (V, G), fi, 75, 22)]
    for j, k in enumerate(np.flatnonzero(solta)):
        g = Fina([l[1 + k]])
        ps.append(parte(f"placa_{j}", reduzida(g, vs(26, 12), .0025), g, 50, 8))
    A1 = D.giro((0, 1, 0), 24) @ D.giro((1, 0, 0), 16)                    # as mesmas voltas do desenho
    A2 = D.giro((0, 1, 0), -58) @ D.giro((1, 0, 0), 30)
    q = 1 + D.NP
    for i in range(4):
        g = Fina([l[q + i]])
        ps.append(parte(f"lasca_{i}", reduzida(g, vs(22, 10), .0018), g, 50, 6, no="lascas"))
    for nome, R, pc, (raio, g0, g1, larg, gros), m in (("aro_1", A1, l[q + 4:q + 10], (143, -210, 62, 26, 6), vs(15, 9)), ("aro_2", A2, l[q + 10:q + 11], (130, 100, 350, 13, 5), vs(13, 8))):
        g = Fina(pc, R)                                               # direito, com o eixo do aro em Z: é à volta dele que roda no jogo
        a = np.radians(np.r_[g0, np.linspace(g0 + 14, g1 - 14, m - 2), g1])
        w = np.r_[.36, np.ones(m - 2), .50] * larg / 2
        e = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        G_ = gros / 2 + .4
        V = np.stack([e * (raio * (1 + (.004 if x > 0 else 0)) + x * G_) + np.outer(w * z, (0, 0, 1)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1)
        ps.append(parte(nome, liga(V), g, 40, 7, no=nome))
    return dict(partes=ps, nos=dict(bola=np.eye(3), aro_1=A1, aro_2=A2, lascas=np.eye(3)), chama=.062, raio=.105)


# --------------------------------------------------------------------------
# 3. Livro
# --------------------------------------------------------------------------
def _folha(graus, sem, larg, enrola, raiz, us, vv, gros, dente):
    """Folha grossa e fechada: mesma curva da do desenho, com a ponta rasgada. Canais: (u, v, fim) em mm."""
    p = D.CA / 2 - 12
    fim = larg * (.80 + .16 * np.sin(vv * p / 47 + sem * 1.7) + .10 * np.sin(vv * p / 21 + sem * 2.9)) * (1 + dente)
    fim[[0, -1]] *= .90
    U, W = np.meshgrid(us, vv * p, indexing="ij")
    U = U * fim[None]
    ang = lambda u, w: np.radians(graus * np.clip(u / 70, 0, 1) ** .7 + enrola * (u / larg) ** 2.2 * (1 + .5 * np.sin(w / 60 + sem)) * (1 if graus >= 0 else -1))  # noqa: E731
    t = np.linspace(0, 1, 60)[:, None, None]
    a = ang(U[None] * t, W[None])
    x, z = np.trapezoid(np.sin(a), axis=0) / 59 * U, np.trapezoid(np.cos(a), axis=0) / 59 * U
    P = np.stack([x + raiz[0] + 2.5 * np.sin(W / 34 + sem) * U / larg, W, z + raiz[1]], -1)
    e = ang(U, W)
    N = np.stack([-np.cos(e), 0 * e, np.sin(e)], -1)
    return P, N, np.stack([U, W, np.broadcast_to(fim, U.shape)], -1), gros * np.interp(U / fim[None], (0, .7, 1), (1, .9, .5))[..., None] / 2


def _pele_dupla(Pa, Pb, C):
    """Fecha duas folhas de pontos iguais (m x n) numa casca."""
    m, n = Pa.shape[:2]
    k = m * n
    F = []
    for i in range(m - 1):
        for j in range(n - 1):
            a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
            q = ((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))
            F += [*q, *[(x + k, z + k, y + k) for x, y, z in q]]
    volta = [j for j in range(n)] + [i * n + n - 1 for i in range(1, m)] + [(m - 1) * n + j for j in range(n - 2, -1, -1)] + [i * n for i in range(m - 2, 0, -1)]
    for a, b in zip(volta, volta[1:] + volta[:1]):
        F += [(b, a, a + k), (b, a + k, b + k)]
    V, F = vira(np.vstack([Pa.reshape(-1, 3), Pb.reshape(-1, 3)]), np.array(F))
    return (V, F), np.c_[np.tile(C.reshape(-1, 3), (2, 1)), np.repeat([0., 1.], k)]


def livro():
    l = D.livro().l
    lado = len(l[:-12]) // 2                                          # por capa: 1 capa, 1 cantoneira, 6 rebites, 3 x (barra + 3), ferrolho, argola, 8 folhas
    assert lado == 30
    ps, copia = [], {}
    g = math.radians(D.ABRE)
    for i, s in enumerate((1, -1)):
        L = l[i * lado:(i + 1) * lado]
        x = A3(s * math.sin(g), 0, math.cos(g))
        R = np.stack([x, A3(0, 1, 0), np.cross(x, A3(0, 1, 0))], 1)
        o = A3(s * 15, 0, 2)
        baixo = -1 if (R @ A3(0, 0, 1))[2] > 0 else 1
        pc = Fina(L[:8] if not LEVE[0] else L[:22])
        f1, f2 = D.capa.crua(-s)[0], D.cantoneira.crua(s)[0]
        f = lambda q: np.minimum(*(h(np.c_[q, 0 * q[:, 0]].astype(np.float32)) for h in (f1, f2)))  # noqa: E731
        an = np.linspace(0, 2 * math.pi, 240, endpoint=False)
        rr = np.arange(20, 190, .5)
        pol = []
        for a in an:                                                  # do meio da capa para fora
            q = A3(CEN, 0) + rr[:, None] * [math.cos(a), math.sin(a)]
            pol.append(q[max(np.argmax(f(q) > 0) - 1, 0)])
        q = simplifica(pol, vs(20, 11))
        canto = (q[:, 0] > D.CL - 84) & (s * q[:, 1] > D.CA / 2 - 90)
        V, F = laje(q, np.where(canto, 8.2, 5.6))
        e = "ED"[i]
        ps.append(parte("capa_" + e, (V @ R.T + o, F), pc, 35, vs(6, 11)))
        if not LEVE[0]:
            for k, (y, c) in enumerate(((92, 172), (8, 142), (-74, 104))):
                u = np.array([-3, c * .55, c * .86, c - .5])
                w = np.interp(u / c, np.linspace(0, 1, 5), (30, 27, 22, 25, 9)) / 2
                W = np.stack([np.c_[u, y + a * w, np.full(4, baixo * h)] for a, h in ((-1, 4.6), (1, 4.6), (1, 12.2), (-1, 12.2))], 1)
                V, F = liga(W)
                ps.append(parte(f"dobradica_{e}{k}", (V @ R.T + o, F), Fina(L[8 + 4 * k:12 + 4 * k]), 35, 6))
            a = np.arange(8) * math.pi / 4
            c = np.stack([D.CL * .74 + 21 * np.cos(a), 22 + 21 * np.sin(a), 0 * a + baixo * 13], 1)
            n = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
            W = np.stack([c + 4.4 * (n * p + A3(0, 0, r)) for p, r in ((1, 0), (0, 1), (-1, 0), (0, -1))], 1)
            V, F = liga(np.vstack([W, W[:1]]), (False, False))
            V, F = vira(V[:32], F % 32)
            ps.append(parte(f"argola_{e}", (V @ R.T + o, F), Fina(L[20:22]), 60, 5))
        us, vv = vs(np.array([0, .30, .66, 1]), np.array([0, .5, 1])), vs(np.array([-1, -.4, .3, 1]), np.array([-1, .1, 1]))
        Pa, _, C, _ = _folha(s * (D.ABRE - 6), 20 + 9 * (s > 0), 190, 2, (s * 12, 9), us, vv, 1, vs(np.array([0, .03, -.05, 0]), 0 * vv))
        Pb, _, _, _ = _folha(s * (D.ABRE - 6 - 2.6 * 7), 20 + 9 * (s > 0), 176, 2, (s * 5, 15), us, vv, 1, vs(np.array([0, .03, -.05, 0]), 0 * vv))
        VF, C = _pele_dupla(Pa, Pb, C)
        ps.append(parte("maco_" + e, VF, None, 40, atr=(C, "folha")))
    if LEVE[0]:
        quais, us, vv, dente, gros = (0, 2, 3, 5, 6, 7), np.array([0, .5, 1]), np.array([-1, .15, 1]), np.array([0, .05, 0]), 4.6
    else:
        quais, us, vv, dente, gros = range(8), np.array([0, .30, .66, 1]), np.array([-1, -.55, 0, .5, 1]), np.array([.0, -.05, .05, -.04, .0]), 3.6
    for j, i in enumerate(quais):
        gr = (-41, -30, -18, -7, 5, 15, 27, 39)[i]
        P, N, C, h = _folha(gr, 3 + i, (176, 200, 186, 210, 196, 214, 182, 190)[i], (16, 26, 12, 20, 16, 24, 14, 24)[i], (gr * vs(.22, .26), 13), us, vv, gros, dente * (-1) ** i)
        VF, C = _pele_dupla(P + N * h, P - N * h, C)
        ps.append(parte(f"folha_{j}", VF, None, 70, atr=(C, "folha")))
        if j >= vs(4, 2):
            copia[f"folha_{j}"] = f"folha_{j % vs(4, 2)}"
    fl = Fina(l[-4:])
    zs = [-125.5, -87.4, -86.6, -61.4, -60.6, -5.4, -4.6, 20.6, 21.4, 78.6, 79.4, 104.6, 105.4, 125.5]
    ps.append(parte("lombo", torno(fl, vs(zs, [-125.5, 125.5]), vs(7, 6), None, (True, True), 40, R=D.giro((1, 0, 0), -90)), fl, 45, 5))
    return dict(partes=ps, copia=copia, chama=.096, largura=.43)


CEN = 98.


# --------------------------------------------------------------------------
# 4. Cajado
# --------------------------------------------------------------------------
def cajado():
    c = D.cajado().l
    nomes = [m for _, m, _ in c]
    k = nomes.index("carvao_aceso")                                   # daí para a frente é a cabeça
    cabo = Fina(c[:k])
    fo, ce, ga, ci = Fina(c[k:k + 1]), Fina(c[k + 1:k + 2]), c[k + 2:k + 6], c[k + 6:k + 9]
    anel = lambda z: [z - 9.4, z - 7, z + 7, z + 9.4]  # noqa: E731
    if LEVE[0]:
        tr = [("pe", [-934, -880, -838, -806]), ("haste_0", [-806, -536, -520]), ("haste_1", [-520, -518, -342, -106]), ("haste_2", [-106, -88, 88, 106]), ("haste_3", [106, 350]), ("alvado", [350, 380, 450, 530, 557])]
    else:
        tr = [("pe", [-936, -888, -871, -838, -806]), ("haste_0", [-806, -660, *anel(-528)]), ("haste_1", [-518.6, -516, -344, *anel(-332), -210, -107.4]),
              ("haste_2", [*anel(-98), -86, 86, *anel(98)]), ("haste_3", [107.4, 230, 351]), ("alvado", [351, 368, 392, 450, 512, 531, 555, 557.6])]
    ps = []
    for i, (n, zs) in enumerate(tr):
        ps.append(parte(n, torno(cabo, zs, vs(8, 6), None, (i == 0, i == len(tr) - 1)), cabo, vs(40, 50), 6))
    ps.append(parte("forquilha", reduzida(fo, vs(560, 210), .005), fo, 60, 9))
    ps.append(parte("cepo", pele_de_fora(ce, (A3(*D.CEPO) - A3(0, 0, 540)) * D.CABECA + A3(0, 0, 540), 130, vs(120, 40)), ce, 50, 14))
    for i, (g, p) in enumerate(zip((62, 118, 242, 298), ga)):
        V, F = barra([(48, 0, 540), (78, 0, 625), (114, 0, 720), (116, 0, 810), (86, 0, 890), (62, 0, 918)], (32, 32, 30, 28, 21, 9), (13, 13, 13, 12, 11, 7), (1, 0, .05), vs(6, 4))
        V = (V @ D.roda(0, 1, g).T + A3(D.CEPO[0], 0, 0)) * D.CABECA + A3(0, 0, 540 * (1 - D.CABECA))
        ps.append(parte(f"garra_{i}", (V, F), Fina([p]), 40, 6))
    if not LEVE[0]:
        for i, (n, j) in enumerate((("alto", 3), ("alto", 5), ("partido", 3))):
            pts, ra = D.BRACOS[n]
            a, d = A3(*pts[j]), unit(A3(*pts[j + 1]) - A3(*pts[j - 1]))
            R = D.para(d)
            g = Fina([(D.Ba.Placa(((ci[i][0].V - A3(0, 0, 540 * (1 - D.CABECA))) / D.CABECA - a) @ R, ci[i][0].N @ R, ci[i][0].F, ci[i][0].quina, ci[i][0].dentro), *ci[i][1:])])
            V, F = torno(g, [-21.4, -15, 15, 21.4], 8, None, (True, True), 80)
            V[(np.abs(V[:, 2]) > 21), :2] *= .90                      # as beiras entram na madeira: sem fresta
            g = Fina([ci[i]])
            ps.append(parte(f"cinta_{i}", ((V @ R.T + a) * D.CABECA + A3(0, 0, 540 * (1 - D.CABECA)), F), g, 40, 6))
    else:                                                             # leve: as cintas são pintadas na madeira
        fo2 = Fina(c[k:k + 1] + ci)
        ps[-6].fi, ps[-6].folga = fo2, .014
    return dict(partes=ps, esquerda=-.430, chama=(540 + 322 * D.CABECA) / 1000, chama_lado=D.CEPO[0] * D.CABECA / 1000, ponta=(540 * (1 - D.CABECA) + 1222 * D.CABECA) / 1000, fim=-.940)


FAZ = dict(varinha=varinha, orbe=orbe, livro=livro, cajado=cajado)


# --------------------------------------------------------------------------
# Do fino para a malha, por raios
# --------------------------------------------------------------------------
def assa(partes, enc, versao):
    w, h = planta.quadro(enc, versao)
    H, W = h * 2, w * 2
    dono, Ba = np.full((H, W), -1, np.int32), np.zeros((H, W, 3), np.float32)
    feitas = [p for p in partes if not getattr(p, "par", None)]
    ini = np.r_[0, np.cumsum([len(p.F) for p in feitas])]
    for p, a in zip(feitas, ini):
        relevo.pinta_triangulos(p.UV, W, H, dono, Ba, a)
    o = dict(normal=np.zeros((H, W, 3), np.float32), n0=np.zeros((H, W, 3), np.float32), P=np.zeros((H, W, 3), np.float32), tela=np.zeros((H, W, 2), np.float32),
             ids=np.zeros((H, W), np.uint8), at=np.zeros((H, W, len(ATRS)), np.float32), cv=np.zeros((H, W, 4), np.float32))
    o["normal"][:] = o["n0"][:] = (0, 0, 1)
    m = bpy.data.materials.new("_t")
    falhou = {}
    for p, a in zip(feitas, ini):
        q = (dono >= a) & (dono < a + len(p.F))
        if not q.any():
            continue
        f, b = dono[q] - a, Ba[q].astype(float)
        P = np.einsum("nk,nkx->nx", b, p.V[p.F][f])
        t_, s_, n_ = relevo.tangentes(p, m)
        n0 = unit(np.einsum("nk,nkx->nx", b, n_[f]))
        t = np.einsum("nk,nkx->nx", b, t_[f])
        n = n0.copy()
        if p.fi is None:
            o["ids"][q] = MATS.index(p.mat)
            o["cv"][q] = np.einsum("nk,nkx->nx", b, p.atr[p.F][f])
        else:
            G, lanca = p.fi, p.fi.b.ray_cast
            fc, lu = np.full(len(P), -1), np.zeros((len(P), 3))
            for i, (x, d) in enumerate(zip((P + n0 * p.folga).tolist(), (-n0).tolist())):
                r = lanca(Vector(x), Vector(d), p.folga * 2.6)
                if r[0] is not None and r[1].dot(Vector(d)) < -.05:
                    fc[i], lu[i] = r[2], r[0]
            ok = fc >= 0
            tri = G.F[fc[ok]]
            A, B, C = (G.V[tri[:, i]] for i in range(3))
            k = np.cross(B - A, C - A)
            d2 = (k * k).sum(1) + 1e-30
            w1, w2 = (np.cross(lu[ok] - A, C - A) * k).sum(1) / d2, (np.cross(B - A, lu[ok] - A) * k).sum(1) / d2
            Bc = np.clip(np.stack([1 - w1 - w2, w1, w2], 1), 0, 1)
            n[ok] = unit(np.einsum("nk,nkx->nx", Bc, G.N[tri]))
            d, j = _arv(G.V).query(P)
            mat, at = G.mat[j], G.at[j]
            mat[ok], at[ok] = G.mat[tri[np.arange(ok.sum()), Bc.argmax(1)]], np.einsum("nk,nkx->nx", Bc, G.at[tri])
            z = ~ok & (d < .010)
            n[z] = unit(n0[z] + G.N[j[z]] * .8)
            o["ids"][q], o["at"][q] = mat, at
            falhou[p.nome] = round(float((~ok).mean()), 2)
            c = np.clip(((n * n0).sum(1, keepdims=True) - .02) / .35, 0, 1)
            n = unit(n * c + n0 * (1 - c))
        t = unit(t - n0 * (t * n0).sum(1, keepdims=True))
        bi = np.cross(n0, t) * s_[f][:, :1]
        o["normal"][q] = unit(np.stack([(n * t).sum(1), (n * bi).sum(1), np.clip((n * n0).sum(1), .2, 1)], -1))
        o["n0"][q], o["P"][q] = n0, P
    bpy.data.materials.remove(m)
    print("  raios sem alvo:", {k: v for k, v in falhou.items() if v > .02}, flush=True)
    cheio = dono >= 0
    i = tuple(ndi.distance_transform_edt(~cheio, return_distances=False, return_indices=True))
    o = {k: v[i] for k, v in o.items()}
    o["normal"] = unit(o["normal"].reshape(h, 2, w, 2, 3).mean((1, 3)))
    return o


# --------------------------------------------------------------------------
# Pintura: cobre e couro são os do corpo; aqui a madeira, o carvão, o ferro e a folha
# --------------------------------------------------------------------------
def madeira(t, tons, k):
    """Veio ao comprido, encerada pela mão; k (0 a 1) = quanto queimou. Emissão pelas fendas (`racha`)."""
    claro, meio, veio, gasto = tons
    e = (1, 1, .12)
    n1, n2, n3 = t.ruido(.026, 401, 5, .6, e), t.ruido(.0075, 402, 4, .7, (1, 1, .08)), t.ruido(.013, 403, 5, .7)
    c = mix(faixa(n1, .36, .64), claro, meio)
    c = mix(faixa(n2, .48, .60) * .85, c, veio)
    g = faixa(np.maximum(faixa(t.fino, 60, 260), faixa(t.quina, .0016, .0003) * .7) + (n3 - .5) * 1.4, .45, 1.0)
    c = mix(g * .60, c, gasto)
    suj = faixa(t.ao + (n3 - .5) * .5, .62, .22)
    c = mix(np.maximum(suj, faixa(-t.fino, 50, 200)) * .75, c, "#120905")
    q = faixa(k + (n1 - .5) * 1.5 + (n3 - .5) * .8, .30, .62)
    c = mix(q * .96, c, mix(faixa(n3, .52, .68), "#14110F", "#4A443F"))
    t.h += .0010 * (n2 - .5) + .0008 * (n3 - .5) * (1 + q)
    return c, np.clip(.56 + (n3 - .5) * .7 + .25 * q + .1 * suj, .44, .92), 0 * n1, q


def carvao(t, racha):
    """Lenha em carvão: escama negra, cinza nas quinas, lume pelas fendas."""
    n1, n2, n3 = t.ruido(.080, 411, 5, .66), t.ruido(.017, 412, 5, .72), t.ruido(.006, 413, 3, .7)
    par, tom, _ = t.celulas(max(.013, t.passo * 4), 414, t.P + .006 * np.stack([t.ruido(.02, 415 + k, 3) - .5 for k in range(3)], 1) * 2)
    c = mix(faixa(n1, .36, .64), "#211D1A", "#110E0D")
    c = c * (.75 + .5 * tom)[:, None]
    g = faixa(faixa(t.fino, 25, 130) + (n2 - .5) * 2.4, .42, 1.0)
    c = mix(g * .72, c, "#7C746D")
    c = mix(faixa(n2, .60, .78) * .5, c, "#4A2E22")                    # chamusco avermelhado, a cor da lã dela
    c = mix(faixa(t.ao + (n2 - .5) * .4, .5, .12) * .7, c, "#080605")
    x = np.clip(racha * 1.05, 0, 1) * faixa(n1 * .5 + n2 * .5, .34, .54, .50, 1.0)
    f = faixa(x, .14, 1.05) * faixa(n3 * .4 + n2 * .6, .36, .62, .42, 1.05)      # manchas: umas brasas já arrefecem
    c = mix(faixa(f, .03, .4) * .85, c, mix(faixa(n3, .45, .6), "#1C0F0A", "#3A2A22"))
    t.h += .0011 * (n2 - .5) * 2 + .0006 * (n3 - .5) - .0010 * faixa(par, .10, .0) - .0008 * f
    return c, np.clip(.84 + (n2 - .5) * .4 - .08 * g, .65, .97), 0 * n1, f


def ferro(t):
    """Ferro de lareira: negro, batido, casca de forja; quina gasta a cinzento quente."""
    n1, n2, n3 = t.ruido(.11, 421, 5, .65), t.ruido(.030, 422, 5, .7), t.ruido(.008, 423, 3, .7)
    par, tom, C = t.celulas(max(.013, t.passo * 3.5), 424)
    cova = ((t.P - C) ** 2).sum(1)
    c = mix(faixa(n1, .36, .64), "#46423F", "#292625")
    c = c * (.82 + .36 * tom)[:, None]
    c = mix(faixa(n2, .52, .70) * .65, c, "#4E2C1C")                   # ferrugem
    g = faixa(np.maximum(faixa(t.fino, 40, 220), faixa(t.quina, .0030, .0005)) + (n2 - .5) * 1.8, .45, 1.0)
    c = mix(g * .75, c, "#A2968A")
    s = faixa(t.ao + (n2 - .5) * .6, .62, .18)
    c = mix(s * .85, c, "#0E0C0B")
    t.h += cova * 9 + .0010 * (n2 - .5) + .0004 * (n3 - .5)
    return c, np.clip(.56 + (n2 - .5) * .6 - .12 * g + .2 * s, .36, .9), np.clip(.82 - .6 * s - .3 * faixa(n2, .55, .7), .1, .9)


def folha(t, cv):
    """Pergaminho tisnado, com escrita que não se lê, a arder pela orla."""
    u, v, fim, alto = cv.T
    UV = np.stack([u, v], 1).astype(np.float32) / 1000 + (t.peca[:, None] * .311).astype(np.float32)
    n1, n2, n3 = t.ruido(.085, 431, 5, .66, P=UV), t.ruido(.022, 432, 5, .7, P=UV), t.ruido(.0075, 433, 4, .7, P=UV)
    d = np.minimum(fim - u, (D.CA / 2 - 12) - np.abs(v)) + (n2 - .5) * 34 + (n3 - .5) * 18
    c = mix(faixa(n1, .34, .66), "#A98A5E", "#7C5F3C")
    c = mix(faixa(n2, .52, .72) * .5, c, "#4E3822")
    pt = .0150 if t.leve else .0125                                   # pauta larga: só se lê como escrita
    li = faixa(np.sin(UV[:, 0] * 2 * math.pi / pt), .10, .60) * faixa(t.ruido(.013, 434, 3, .6, (.25, 1.6), P=UV), .46, .53)
    c = mix(li * faixa(d, 26, 38) * .90, c, "#1E130C")
    c = mix(faixa(d, 58, 22), c, "#3A2213")
    c = mix(faixa(d, 26, 11), c, "#0F0C0B")
    f = faixa(d, 11.5, -1.0) * faixa(n1 * .4 + n2 * .6, .38, .54, .40, 1.0)
    rasto = faixa(np.abs(n2 - .5), .035, .006) * faixa(d, 30, 14) * .28       # veias de lume que entram pela folha
    f = np.maximum(f, rasto)
    borda = t.eh("maco") & (np.minimum(fim - u, D.CA / 2 - 12 - np.abs(v)) < 3) & (alto > .02) & (alto < .98)              # de topo vê-se o monte de folhas
    f = f * faixa(u / fim, .12, .55, .15, 1)                            # junto ao lombo ainda não arde
    if borda.any():
        x = alto * 9 + (n1 - .5) * 3                                  # as folhas do maço, vistas de topo
        l = np.abs(x % 1 - .5) * 2
        g = t.ruido(.040, 435, 3, .6)
        q = faixa(fim - u, 60, 12) * .8 + (g - .5) * 3
        cb = mix(faixa(q, .05, .55), mix(faixa(np.sin(np.floor(x) * 5.1), -.6, .6), "#8A6B45", "#5E442A"), "#17110E") * faixa(l, 1, .62, .30, 1)[:, None]
        c = np.where(borda[:, None], cb, c)
        f = np.where(borda, faixa(l, .55, .95) * faixa(q, .35, .9) * .9, f)
    c = mix(faixa(t.ao, .55, .15) * .6, c, "#140B07")
    t.h += .0014 * (n2 - .5) + .0006 * (n3 - .5)
    return c, np.full(len(c), .90, np.float32) + (n3 - .5) * .1, 0 * n1, f


CASTANHO = ("#6A3F22", "#3E2212", "#22120A", "#A0703F")
TABUA = ("#3E3029", "#241B17", "#100C0A", "#7A5A42")


def pinta(m, o, nome, versao):
    leve = versao == "leve"
    H, W = m["ids"].shape
    cor, orm, h = np.zeros((H, W, 3), np.float32), np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
    emi = np.zeros((H, W, 3), np.float32)
    for k, mat in enumerate(MATS):
        q = (m["ids"] == k) & o["cheio"]
        if not q.any():
            continue
        t = T.Texels(m, o, q, leve)
        ra, ca, fe = m["at"][q].T
        e = None
        if mat == "madeira_varinha":
            c, r, me, _ = madeira(t, CASTANHO, ca)
            e = faixa(ra, .12, .9) * faixa(t.ruido(.012, 441, 4, .7), .32, .52, .55, 1.0)
            c = mix(faixa(e, .02, .4) * .8, c, "#1C0F0A")
        elif mat == "tabua":
            c, r, me, _ = madeira(t, TABUA, .22 + .45 * faixa(t.P[:, 2], .20, .42))
        elif mat == "carvao_aceso":
            c, r, me, e = carvao(t, ra)
        elif mat == "cobre":
            c, r, me = T.cobre(t)
        elif mat == "ferro":
            c, r, me = ferro(t)
        elif mat == "correia":
            c, r, me = T.couro(t, T.CORREIA, .35, .55)
        elif mat == "folha":
            c, r, me, e = folha(t, m["cv"][q])
        else:
            c, r, me = T.couro(t, ("#54392C", "#38261E", "#1C130F", "#9A7048") if mat == "capa_brasa" else T.QUEIMADO, ca, 1.0)
            if mat == "capa_brasa":
                P = t.P + .012 * np.stack([t.ruido(.022, 451 + i, 3) - .5 for i in range(3)], 1) * 2
                p, _, _ = t.celulas(.017, 455, P)
                e = faixa(p * .017, .0030 if not leve else .0044, .0006) * faixa(fe, .15, .7) * .85
        cor[q], orm[q, 0], orm[q, 1], orm[q, 2], h[q] = c * faixa(t.ao, .0, .7, .62, 1)[:, None], t.ao, r, me, t.h
        if e is not None:
            emi[q] = T.brasa(np.clip(e, 0, .82).astype(np.float32)) * .80
    viz = tuple(ndi.distance_transform_edt(~o["cheio"], return_distances=False, return_indices=True))
    media = lambda x: x[viz].reshape(H // 2, 2, W // 2, 2, 3).mean((1, 3))  # noqa: E731
    return dict(cor=T.srgb(media(cor)).astype(np.float32), normal=(T._inclina(m["normal"], h, o) * .5 + .5).astype(np.float32), orm=np.clip(media(orm), 0, 1), emissao=T.srgb(media(emi)).astype(np.float32))


# --------------------------------------------------------------------------
# Ficheiro
# --------------------------------------------------------------------------
AO_COMPRIDO = np.array([(0, -1, 0), (0, 0, -1), (1, 0, 0)], float)      # desenho -> Blender, para sair no glTF com +Z ao comprido
FICHEIRO = dict(varinha=AO_COMPRIDO, cajado=AO_COMPRIDO, orbe=np.eye(3), livro=np.eye(3))


def grava(inf, pint, nome, caminho):
    """Um nó por grupo de peças, todos com o mesmo material."""
    from mathutils import Matrix
    X.limpar()
    R = FICHEIRO[nome]
    nos, n = inf.get("nos", {None: np.eye(3)}), 0
    with tempfile.TemporaryDirectory() as t:
        mat = X.material("arma_" + nome, _imagens(pint, t, nome))
        for no, G in nos.items():
            ps = [p for p in inf["partes"] if (p.no or next(iter(nos))) == no or no is None]
            k = np.r_[0, np.cumsum([len(p.V) for p in ps])]
            nn = "arma_" + nome + (f"_{no}" if no else "")
            me = bpy.data.meshes.new(nn)
            me.from_pydata((np.vstack([p.V for p in ps]) @ R.T).tolist(), [], np.vstack([p.F + a for p, a in zip(ps, k)]).tolist())
            me.materials.append(mat)
            me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
            me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.vstack([p.UV for p in ps]).astype(np.float32).ravel())
            me.normals_split_custom_set((np.vstack([p.N for p in ps]).reshape(-1, 3) @ R.T).tolist())
            o = bpy.data.objects.new(nn, me)
            o.matrix_world = Matrix(np.asarray(G).tolist()).to_4x4()
            bpy.context.scene.collection.objects.link(o)
            n += len(me.polygons)
        X.glb(caminho)
    return n


def _imagens(pint, pasta, nome):
    """JPEG; a leve até uns 120 KB por ficheiro, a cheia até uns 650."""
    out, lim = {}, 90_000 if LEVE[0] else 610_000
    q0 = dict(cor=84, normal=82, orm=74, emissao=80) if LEVE[0] else dict(cor=90, normal=90, orm=84, emissao=88)
    for menos in range(0, 40, 4):
        for k, x in pint.items():
            out[k] = pathlib.Path(pasta) / f"{nome}_{k}.jpg"
            X.Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).save(out[k], quality=q0[k] - menos, subsampling=0 if k == "normal" else 2, optimize=True)
        if sum(c.stat().st_size for c in out.values()) < lim:
            break
    return out


def _maus(p):
    """Uma peça fechada não se abre numa ilha só: o Blender devolve os triângulos soltos. Conta como má, para levar cortes."""
    if p.ilha.max() == 0 and not p.corte and (planta._arestas(p.F)[1][:, 1] >= 0).all():
        return [0]
    return MAUS(p)


MAUS, planta._maus = planta._maus, _maus


def furos(ps):
    """Arestas que não têm exatamente duas faces, com os vértices iguais soldados, peça a peça e no cabo inteiro."""
    from collections import Counter
    V, F = np.vstack([p.V for p in ps]), np.vstack([p.F + a for p, a in zip(ps, np.r_[0, np.cumsum([len(p.V) for p in ps])])])
    _, i = np.unique(np.round(V, 6), axis=0, return_inverse=True)
    F = i.ravel()[F]
    c = Counter(tuple(sorted(e)) for f in F.tolist() for e in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])))
    return sum(v != 2 for v in c.values())


def faz(nome, versao, so_pinta=False):
    t0 = time.time()
    LEVE[0] = versao == "leve"
    X.limpar()
    g = pathlib.Path(os.environ["BRUXA_TRAB"]) / "armas" / f"{versao}_{nome}.pkl"
    if so_pinta and g.exists():
        inf, m, o, med = pickle.loads(g.read_bytes())
    else:
        inf = FAZ[nome]()
        ps = inf["partes"]
        print(f"[{versao}/{nome}]", {p.nome: len(p.F) for p in ps}, "=", sum(len(p.F) for p in ps), "furos", furos(ps), f"{time.time() - t0:.0f} s", flush=True)
        copia = inf.get("copia", {})
        planta.PESO.update({"cepo": 1.2, "pe": .7, "alvado": .85, "lombo": .75, "argola": .6, "maco": .8, "lasca": 1.1, "dobradica": .9, "capa": .9, "garra": .8})
        enc = "arma_" + nome
        med = planta.arruma([p for p in ps if p.nome not in copia], enc, versao, 3.0)
        da = {p.nome: p for p in ps}
        for p in ps:
            p.par = copia.get(p.nome)
            if p.par:
                p.UV = da[p.par].UV
        m = assa(ps, enc, versao)
        velha = S.oclusao
        S.oclusao = lambda P, N, c, todas, passo, raios=32, longe=.26: velha(P, N, c, todas, 4, 32, .10)      # peças pequenas: sombra curta
        o = S._faz(ps, m, enc, versao, ps)
        S.oclusao = velha
        for p in ps:
            p.fi = p.fina = None
        g.parent.mkdir(parents=True, exist_ok=True)
        g.write_bytes(pickle.dumps((inf, m, o, med), 4))
    im = pinta(m, o, nome, versao)
    cam = AQUI / ("pecas_leve" if LEVE[0] else "pecas") / f"arma_{nome}.glb"
    n = grava(inf, im, nome, cam)
    V = np.vstack([p.V for p in inf["partes"]])
    print(f"[{versao}/{nome}] {n} triângulos, {cam.stat().st_size / 1024:.0f} KB, UV cheio {med['cheio']}, {med['ilhas']} ilhas, medida {np.ptp(V, 0).round(3)}, {time.time() - t0:.0f} s", flush=True)
    return dict(triangulos=n, kb=round(cam.stat().st_size / 1024)), inf


# --------------------------------------------------------------------------
# Registo: como cada arma se segura
# --------------------------------------------------------------------------
YUP = np.array([(1, 0, 0), (0, 0, -1), (0, 1, 0)], float)              # glTF -> Blender
PALMA = A3(-.095, 0, -.045)                                            # a mesma da chama da mão, a contar do punho
FLUTUA = A3(-.012, -.010, .196)                                        # centro do orbe a contar da palma, no mundo
LUZ = dict(varinha=dict(forca=.15, largura=.022, altura=.080, luz=1.2), orbe=dict(forca=.70, largura=.120, altura=.27, luz=9.), livro=dict(forca=.45, largura=.105, altura=.30, luz=6.),
           cajado=dict(forca=1.0, largura=.185, altura=.48, luz=13.))   # as medidas da chama no desenho; luz em watts do desenho, forca a relativa


def h4(R=np.eye(3), t=(0, 0, 0)):
    G = np.eye(4)
    G[:3, :3], G[:3, 3] = R, t
    return G


GUARDA = (A3(-.12, -.36, 1.27), unit(A3(-.60, -.10, .80)))              # cajado: pega da direita e rumo. No desenho a mão esquerda ficava a 7 cm da haste: aqui chega


def guarda(e):
    """Guarda de prova com o cajado, as duas mãos a 0,43 m, sobre a pose do desenho."""
    D.poses.desenho(e)
    a, d = GUARDA
    D.A.pega(e, "Right", a, d, (-.7, .5, -.4), .020)
    D.A.pega(e, "Left", a - d * .43, d, (.8, .45, -.2), .020)
    D.poses.pano(e)
    D.poses.tranca(e, (6, 4, 0))
    D.POSTO["cajado"] = D.para(d, (1, 0, 0)), a
    D.POSTO["e"] = e


_pose = D.pose
D.pose = lambda nome: guarda if nome == "cajado" else _pose(nome)       # as provas usam a mesma


def posta(nome):
    """Pose e lugar da arma nela: (esqueleto, R, t)."""
    import esqueleto as E
    e = E.Esqueleto()
    D.pose(nome)(e)
    R, t = D.POSTO[nome]
    return e, np.asarray(R, float), np.asarray(t, float)


def descanso(versao="cheia"):
    import mexer
    return {n.replace("mixamorig:", ""): m for n, (_, m) in mexer.Glb(AQUI / f"{M.NOME[versao]}.glb").ossos().items()}


def _local(osso, G):
    """Lugar no mundo em descanso -> posição e quaternião locais ao osso, nos eixos do glTF."""
    from scipy.spatial.transform import Rotation
    L = np.linalg.inv(descanso()[osso]) @ G @ h4(YUP)
    return dict(osso="mixamorig:" + osso, posicao=[round(float(x), 4) for x in L[:3, 3]], rotacao=[round(float(x), 6) for x in Rotation.from_matrix(L[:3, :3]).as_quat()])


def regista_encaixes():
    arq = AQUI / "armas.json"
    j = json.loads(arq.read_text())
    for n, a in j["armas"].items():
        e, R, t = posta(n)
        l = "Left" if n == "livro" else "Right"
        mats = e.matrizes()
        if n == "livro":                                               # as dobradiças entravam 11 mm nos dedos
            t = t + R[:, 2] * .008
        G = h4(R @ FICHEIRO[n].T, t)
        if n == "orbe":
            a["encaixe"] = dict(_local("RightHand", h4(t=e.h0("RightHand") + PALMA)), flutua=dict(acima=[round(FLUTUA[0], 3), round(FLUTUA[2], 3), round(-FLUTUA[1], 3)]))
            del a["encaixe"]["rotacao"]
        else:
            a["encaixe"] = _local(l + "Hand", np.linalg.inv(mats[l + "Hand"]) @ G)
        if n == "varinha":                                             # a pega de punho fechado, medida por estudio/pega_varinha.py
            import mexer
            sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
            import varinha as V
            o = mexer.oss()
            t, R = V.Pega(json.loads((AQUI / "varinha_pega.json").read_text())).encaixe(o.B["RightHand"])
            a["encaixe"] = dict(osso="mixamorig:RightHand", posicao=[round(float(x), 4) for x in t], rotacao=[round(float(x), 6) for x in V.Ro.from_matrix(R).as_quat()])
            a["dedos"] = "os de varinha_pega.json; no jogo, os do quadro 1 de idle_wand-loop"
        if n == "cajado":
            q = np.linalg.inv(mats["LeftHand"]) @ np.r_[t - R[:, 2] * .43, 1]       # o ponto da haste que a palma esquerda agarra
            a["encaixe_da_mao_esquerda"] = {k: v for k, v in _local("LeftHand", h4(t=q[:3])).items() if k != "rotacao"}
    arq.write_text(_texto(j))


def _texto(j):
    """JSON com as listas de números numa linha."""
    import re
    return re.sub(r"\[[^\[\]{}\"]*\]", lambda m: re.sub(r"\s+", " ", m[0]).replace("[ ", "[").replace(" ]", "]"), json.dumps(j, ensure_ascii=False, indent=1)) + "\n"


LEIA = ("A arma é filha do osso. posicao (m) e rotacao (quaternião x, y, z, w) são locais ao osso, nos eixos do glTF, e servem às duas versões. No ficheiro: varinha e cajado com a origem na pega da "
        "direita e +Z ao comprido, para o lado do polegar; orbe com a origem no centro da bola e livro no lombo, os dois com +Y para cima. pega_*, ponta e fim: metros ao longo de +Z. "
        "orbe: posicao é a palma; o centro vai a palma + flutua.acima, em metros no mundo (não roda com a mão). chama: eixo e metros a contar da origem; forca 1 = a do cajado; largura e altura da "
        "chama em metros. dedos: graus das três falanges de cada dedo e do polegar (oposição, abertura, 2.ª, 3.ª), como em conceitos/armas_2.py. conjuntos: modo = família de ações a usar; golpes por definir.")


def regista(nome, versao, med, inf):
    arq = AQUI / "armas.json"
    j = json.loads(arq.read_text()) if arq.exists() else {}
    j = dict(leia=LEIA, armas=j.get("armas", {}), conjuntos=[dict(nome=t, armas=[n], modo=m) for t, n, m in (("Varinha", "varinha", "wand"), ("Orbe", "orbe", "orb"), ("Livro", "livro", "book"), ("Cajado", "cajado", "2h"))])
    a = j["armas"].setdefault(nome, {})
    a["mao"] = dict(varinha="direita", orbe="direita, a flutuar", livro="esquerda", cajado="as duas")[nome]
    a["maos"] = 2 if nome == "cajado" else 1
    if nome in ("varinha", "cajado"):
        a["pega_direita"] = 0
        if "esquerda" in inf:
            a["pega_esquerda"] = inf["esquerda"]
        a["ponta"], a["fim"] = round(inf["ponta"], 3), inf["fim"]
    eixo = "+Z" if nome in ("varinha", "cajado") else "+Y"
    a["chama"] = dict(eixo=eixo, metros=round(inf["chama"], 3), **({"x": 0, "y": round(inf["chama_lado"], 3)} if "chama_lado" in inf else {}), **LUZ[nome])
    p = D.PEGA
    ga = lambda x: [round(v, 1) for v in x]  # noqa: E731
    F = D.A.FECHA
    a["dedos"] = dict(varinha=dict(indicador=ga(p[5:8]), medio=ga(p[8:11]), anelar=ga(p[11:14]), mindinho=ga(p[14:17]), polegar=ga(p[17:21])),
                      livro=dict(indicador=[6, 14, 10], medio=[6, 14, 10], anelar=[6, 14, 10], mindinho=[6, 14, 10], polegar=[10, 14, 10, 14], abre=10),
                      cajado=dict(indicador=list(F["Index"]), medio=list(F["Middle"]), anelar=list(F["Ring"]), mindinho=list(F["Pinky"]), polegar=[40, -8, 34, 36])).get(nome)
    if a["dedos"] is None:
        a["dedos"] = "os da mão com a chama"
    if nome == "orbe":
        a["nos"] = dict(bola="arma_orbe_bola", rodam=dict(arma_orbe_aro_1="à volta do próprio eixo Y", arma_orbe_aro_2="à volta do próprio eixo Y, ao contrário", arma_orbe_lascas="à volta de Y"))
    a[versao] = dict(ficheiro=("pecas/" if versao == "cheia" else "pecas_leve/") + f"arma_{nome}.glb", **med)
    j["armas"] = {n: j["armas"][n] for n in FAZ if n in j["armas"]}
    arq.write_text(_texto(j))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--so", nargs="*", default=list(FAZ))
    a.add_argument("--versao", nargs="*", default=["cheia", "leve"])
    a.add_argument("--pinta", action="store_true", help="aproveita o relevo já feito, se a malha não mudou")
    a.add_argument("--registo", action="store_true", help="só refaz os encaixes em armas.json")
    a = a.parse_args()
    for n in a.so:
        for v in a.versao:
            if not a.registo:
                regista(n, v, *faz(n, v, a.pinta))
    regista_encaixes()


if __name__ == "__main__":
    main()
