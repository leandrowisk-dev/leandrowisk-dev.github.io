"""Proposta 1: capa de couro em duas pontas, marca virada, lapela, broche, capuz justo e meia máscara.

A capa nasce de um perfil que assenta no corpo já vestido, cai por simulação e só depois vira couro com espessura, quina, costura e forro.
"""
import math
import os

import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

import homem as Hm
import base as Ba
import vestes as Ve
from base import C, Placa, forma, gauss, haste, junta, liso, rebite, ruido, smax, smin, unit, v3
from forja import Pontos, chapa, forjar
from homem import A3, Corpo
from vestes import costurada, pontos, vinca


# --------------------------------------------------------------------------
# Cabeça
# --------------------------------------------------------------------------
BEIRA = ([1560, 1600, 1625, 1660, 1700, 1740, 1775, 1800, 1830], [-170, -146, -124, -106, -99, -108, -140, -190, -260])


CAPUZ = [(1528, 0, -24, 132, 104, 96), (1556, 0, -29, 115, 99, 93), (1585, 0, -34, 104, 98, 91), (1625, 0, -42, 99, 104, 94), (1670, 0, -54, 101, 114, 104), (1715, 0, -58, 104, 116, 108), (1760, 0, -60, 100, 112, 106), (1795, 0, -58, 88, 100, 96), (1822, 0, -56, 69, 80, 80), (1842, 0, -52, 44, 52, 56), (1852, 0, -50, 18, 22, 26), (1854, 0, -50, 3, 3, 4)]


def _pregas(q):
    """Pano mole: cai a direito da orelha ao ombro, com pregas ao alto que abrem para baixo e duas que correm da fonte para a nuca."""
    a = np.arctan2(q.x, -(q.y + 50))                                       # 0 = cara, +-pi = nuca
    k = np.abs(a)
    bx = liso(1705, 1580, q.z)
    al = np.sin(k * 7.3 + 1.1 * np.sin(a) + .012 * (1700 - q.z)) + .45 * np.sin(k * 12.1 + 2 + .6 * np.sign(q.x))
    di = q.z + .62 * q.y + 7 * np.sin(k * 3)
    lg = gauss(di - 1752, 9) + .8 * gauss(di - 1706, 11) + .55 * gauss(di - 1790, 8)
    return 5.2 * bx * al + 5.0 * lg * liso(.75, 1.2, k) * liso(3.1, 2.5, k) * (1 - .6 * bx)


@costurada
def capuz():
    """Justo à cabeça, com folga de 12 a 20; cai a direito para dentro do decote da capa. Beira virada de 18 na linha do cabelo."""
    c = Ba.revolto(CAPUZ, passo=1.8)
    edge = lambda q: np.interp(q.z, *BEIRA).astype(np.float32) + 4 * gauss(q.x - 12, 9) * (q.z > 1760)  # noqa: E731

    def corte(q):
        return smax(-smax(q.y - edge(q), 1610 - q.z - .10 * np.abs(q.x), 26), 1542 + 7 * np.sin(q.x / 24.) - q.z, 4)

    def extra(q):
        g = corte(q)
        e = _pregas(q) + 2.6 * ruido(q.P, (60, 60, 44), 303) + 1.0 * ruido(q.P, 22, 305)
        e = e - 3.6 * gauss(q.x - 14 - .12 * (q.y + 60), 7) * liso(1790, 1835, q.z) + 3.6 * gauss(q.x + 6 - .1 * (q.y + 60), 11) * liso(1790, 1835, q.z)     # uma prega mole no cimo
        return e + (3.6 + 1.6 * ruido(q.P, 30, 304)) * np.sqrt(np.clip(1 - ((g + 10) / 10.5) ** 2, 0, 1))      # beira virada

    def qx(q):
        return .5 * liso(3.0, 7.5, _pregas(q))
    return dict(c=c, corte=corte, extra=extra, quina=qx, sobe=0, esp=4, rolo=3, chanfro=4, cai=1, ponto=21, passo=13, comp=8, fio=1.4, lo=(-150, -215, 1522), hi=(150, 125, 1880), vox=1.7, sem=31, gasta=7)


@costurada
def mascara():
    """Do meio do nariz ao queixo: duas metades cosidas ao centro, com uma nervura por cima da maçã."""
    c = Corpo(26, "cabeca")
    lado = lambda q: np.hypot(q.x, .0 * q.x)  # noqa: E731
    topo = lambda q: np.interp(lado(q), [0, 10, 24, 46, 72, 90], [1707, 1704, 1693, 1691, 1699, 1702])  # noqa: E731
    baixo = lambda q: 1611 + .10 * lado(q)  # noqa: E731

    def corte(q):
        return smax(np.maximum(q.z - topo(q), baixo(q) - q.z), q.y + 50, 8)

    def extra(q):
        nerv = q.z - np.interp(lado(q), [0, 30, 80], [1664, 1660, 1680])
        return 2.6 * gauss(np.abs(q.x) - 5.5, 3.0) - 2.2 * gauss(q.x, 1.8) + 2.0 * gauss(nerv, 3.2) * (lado(q) > 8) + 1.0 * ruido(q.P, 40, 311) + 1.4 * vinca(q.P, (24, 60, 60), 312) * liso(30, 60, lado(q))
    return dict(c=c, corte=corte, extra=extra, quina=lambda q: np.maximum(.6 * gauss(np.abs(q.x) - 6, 3), .5 * gauss(q.z - np.interp(lado(q), [0, 30, 80], [1664, 1660, 1680]), 3)), sobe=7, esp=4, rolo=2.8, chanfro=5, cai=1, ponto=7.5, passo=10.5, comp=6.5, fio=1.2,
                lo=(-105, -215, 1595), hi=(105, -35, 1720), vox=1.35, sem=32, gasta=6)


@Ba.peca
def rolo_capuz():
    """O capuz descido: um rolo mole atrás da nuca."""
    L = [(104, -62, 1566, 16, 20), (112, -6, 1590, 26, 30), (82, 58, 1604, 36, 40), (0, 92, 1606, 42, 46), (-82, 58, 1604, 36, 40), (-112, -6, 1590, 26, 30), (-104, -62, 1566, 16, 20)]

    def f(P):
        t = np.arctan2(P[:, 0], P[:, 1] + 20) * 100
        d = haste(P, L, ref=(0, 0, 1))
        u = P[:, 2] + .5 * np.hypot(P[:, 0], P[:, 1] + 20) + 9 * np.sin(t / 40.)
        d = d - 6.5 * (vinca(np.stack([t, 0 * t, u], 1).astype(np.float32), (90, 50, 22), 321) - .5) - 2.5 * ruido(P, 40, 322)
        return d.astype(np.float32)

    def quina(P):
        t = np.arctan2(P[:, 0], P[:, 1] + 20) * 100
        u = P[:, 2] + .5 * np.hypot(P[:, 0], P[:, 1] + 20) + 9 * np.sin(t / 40.)
        return .8 * liso(.65, 1, vinca(np.stack([t, 0 * t, u], 1).astype(np.float32), (90, 50, 22), 321)), np.zeros(len(P), np.float32)
    return f, quina, (-165, -110, 1530), (165, 150, 1670), 2.0


# --------------------------------------------------------------------------
# A queda
# --------------------------------------------------------------------------
# ponto do decote em descanso, para onde cai (graus: 0 = costas, 90 = esquerda dele), medida de través
DECOTE = [(86, -98, 1540, 101, 455), (97, -52, 1570, 88, 372), (96, -8, 1590, 68, 262), (76, 34, 1600, 42, 150), (38, 58, 1604, 16, 62), (0, 66, 1604, 0, 0), (-38, 58, 1602, -10, -62), (-82, 40, 1594, -18, -132), (-128, 40, 1574, -22, -192), (-172, 48, 1562, -18, -244), (-212, 54, 1552, -8, -292)]
COMPR, NL, NC = 1440, 112, 97
JUNTA = 7                                                                # mm entre linhas de vértices a mais, no corte do meio


def campo_vestido(f, vox=.009):
    """Distância (m) ao personagem vestido, numa grade do mundo."""
    ps = f.pose
    P = np.vstack([g[0] for l in f.grupos.values() for g in l] + [p[1] for p in f.panos])
    P = P[np.unique(np.round(P / .006).astype(np.int32), axis=0, return_index=True)[1]]

    def conta():
        lo, hi = P.min(0) - .12, P.max(0) + .12
        nn = ((hi - lo) / vox).astype(int) + 1
        G = np.stack(np.meshgrid(*[lo[i] + vox * np.arange(nn[i]) for i in range(3)], indexing="ij"), -1).reshape(-1, 3)
        d = cKDTree(P).query(G, workers=C.FIOS)[0]
        F = ps.F[ps.mi == 0]
        V = ps.pele()
        N = C.normais(V, F)
        us = np.unique(F)
        d2, i = cKDTree(V[us]).query(G, k=4, distance_upper_bound=.14, workers=C.FIOS)
        i = np.minimum(i, len(us) - 1)
        h = ((G[:, None] - V[us][i]) * N[us][i]).sum(-1).mean(1)
        d = np.where((h < 0) & np.isfinite(d2).all(1), np.maximum(h, -.05), d)
        return d.reshape(nn).astype(np.float32), lo, np.array([vox])
    D, lo, v = C.guardar("cac_vestido", conta, np.round(P[::37], 3).tobytes(), len(P), vox, 2)
    return D, lo, float(v[0])


def perfil(f):
    """Cada coluna desce o mais a pique que o corpo vestido deixa."""
    ps = f.pose
    D, lo, v = campo_vestido(f)
    h = lambda X: ndi.map_coordinates(D, ((X - lo) / v).T, order=1, mode="nearest")  # noqa: E731
    T = np.array(DECOTE, float)
    o = np.argsort(T[:, 4])
    T = T[o]
    u = np.linspace(T[0, 4], T[-1, 4], NC)
    Q = PchipInterpolator(T[:, 4], T[:, :4], axis=0)(u)
    p = ps.veste(Q[:, :3] / 1000, W=ps.pesos(Q[:, :3] / 1000, 24, .05))
    R = ps.R["Spine2"]
    yaw = math.atan2(R[1, 0], R[0, 0])
    az = np.radians(Q[:, 3])
    d = np.stack([np.sin(az) * math.cos(yaw) - np.cos(az) * math.sin(yaw), np.sin(az) * math.sin(yaw) + np.cos(az) * math.cos(yaw), 0 * az], 1)
    for _ in range(12):                                                    # o decote assenta por cima do que lá está
        hh = h(p)
        p = p + np.maximum(.012 - hh, 0)[:, None] * (d * .25 + A3(0, 0, 1))
    p = ndi.gaussian_filter1d(p, 2, axis=0, mode="nearest")
    ds = COMPR / 1000 / (NL - 1)
    an = np.radians(np.arange(-83, 62, 4))
    L = [p]
    ant = np.zeros(NC)
    for i in range(1, NL):
        X = L[-1][:, None] + ds * 1.6 * (np.cos(an)[None, :, None] * d[:, None] + np.sin(an)[None, :, None] * A3(0, 0, 1))
        ok = h(X.reshape(-1, 3)).reshape(NC, -1) > .017
        k = np.where(ok.any(1), ok.argmax(1), len(an) - 1)
        a = np.minimum(an[k], ant + .30) if i > 1 else an[k]
        a = np.maximum(a, ant - .22) if i > 1 else a                       # couro não faz quina viva
        a = np.where(h(L[-1] + ds * (np.cos(a)[:, None] * d + np.sin(a)[:, None] * A3(0, 0, 1))) > .012, a, an[k])
        a = ndi.gaussian_filter1d(a, 1.6, mode="nearest")
        ant = a
        L.append(L[-1] + ds * (np.cos(a)[:, None] * d + np.sin(a)[:, None] * A3(0, 0, 1)))
    G = np.array(L)
    for k in range(3):
        G[1:, :, k] = ndi.gaussian_filter(G[:, :, k], (1.2, 2.2), mode="nearest")[1:]
    return G, u, d, h


def queda(f, vento=((.75, 1.0, .10), 14.0), quadros=20):
    """Pregas fundas a descer de cada ombro, meio liso, pontas viradas para fora; depois a gravidade."""
    from skimage.measure import marching_cubes
    G, u, d, h = perfil(f)
    s = np.linspace(0, COMPR, NL)[:, None]
    des = liso(90, 420, s)
    pr = np.zeros((1, NC))
    for u0, am, la in ((-270, 46, 20), (-212, 82, 25), (-152, 44, 21), (158, 52, 23), (222, 88, 27), (292, 66, 27), (362, 84, 27), (428, 58, 24)):
        pr = pr + am * gauss(u[None] - u0 - 10 * np.sin(s / 260. + u0) * (1 + s / 500.), la)
    pr = pr - 34
    mei = liso(150, 110, np.abs(u))[None]
    pr = pr * (1 - mei * .9) + mei * .9 * (-4)
    fora = unit(d)
    G = G + fora[None] * (des * (.55 + .45 * liso(300, 1200, s)) * pr / 1000)[..., None]
    # as pontas abrem para fora e a esquerda vai atrás do movimento
    t = liso(480, 1440, s) ** 1.2
    lado = np.sign(u)[None] * liso(0, 60, np.abs(u))[None]
    dr = f.pose.R["Spine2"]
    x, y = unit(dr[:, 0] * [1, 1, 0]), unit(dr[:, 1] * [1, 1, 0])
    G = G + (t * lado * .05)[..., None] * x + (t * .08)[..., None] * y
    for _ in range(6):                                                     # nada nasce dentro do corpo
        hh = h(G.reshape(-1, 3)).reshape(NL, NC)
        G = G + (fora[None] * .8 + A3(0, 0, .5)) * np.maximum(.013 - hh, 0)[..., None]
    for k in range(3):
        G[2:, :, k] = ndi.gaussian_filter(G[:, :, k], .7, mode="nearest")[2:]
    D, lo, v = campo_vestido(f)
    Vc, Fc, _, _ = marching_cubes(ndi.gaussian_filter(D, .8)[::2, ::2, ::2], .009)   # colisor grosseiro: um quinto das faces
    Vc, Fc = C.maiores(lo + Vc * v * 2, Fc, .05)
    jc = int(np.argmin(np.abs(u)))
    pe = np.zeros((NL, NC))
    pe[:3] = 1
    pe[3:14] = np.linspace(.5, .05, 11)[:, None]
    pe[3:30, -5:] = np.maximum(pe[3:30, -5:], np.linspace(.9, .25, 27)[:, None])   # a beira da frente está presa ao ombro
    pe[3:16, :4] = np.maximum(pe[3:16, :4], .7)
    X = _simula(G, pe, jc, (Vc, Fc), vento, quadros)
    # o resto da volta que ele deu: as duas pontas ainda vão atrás do movimento
    X = X + (t * lado * np.where(u > 0, .15, .10)[None])[..., None] * x + (t * np.where(u > 0, .15, .07)[None])[..., None] * y
    for _ in range(8):
        hh = h(X.reshape(-1, 3)).reshape(NL, NC)
        X = X + (fora[None] * .7 + A3(0, 0, .6) * (s < 400)[..., None]) * np.maximum(.012 - hh, 0)[..., None]
    return X, u, jc, h


def _simula(P0, presos, jc, col, vento, quadros):
    import bpy
    import hashlib
    P0 = np.asarray(P0, np.float32)
    m, n = P0.shape[:2]

    def conta():
        s = bpy.context.scene
        # o corte do meio abre abaixo de z 1,00
        fa = Ba.grelha(m, n, False).reshape(m - 1, n - 1, 4)
        zc = P0[:, jc, 2]
        corta = np.zeros((m - 1, n - 1), bool)
        corta[zc[:-1] < 1.03, jc] = True
        fa = fa[~corta]
        me = bpy.data.meshes.new("_pano")
        me.from_pydata(P0.reshape(-1, 3).tolist(), [], fa.tolist())
        o = bpy.data.objects.new("_pano", me)
        s.collection.objects.link(o)
        g = o.vertex_groups.new(name="preso")
        w = np.asarray(presos, float).ravel()
        for k in np.flatnonzero(w):
            g.add([int(k)], float(w[k]), "REPLACE")
        cm = bpy.data.meshes.new("_col")
        cm.from_pydata(np.asarray(col[0]).tolist(), [], np.asarray(col[1]).tolist())
        co = bpy.data.objects.new("_col", cm)
        s.collection.objects.link(co)
        co.modifiers.new("c", "COLLISION")
        co.collision.thickness_outer, co.collision.cloth_friction, co.collision.use_culling = .006, 20, False
        md = o.modifiers.new("p", "CLOTH")
        st = md.settings
        st.quality, st.mass, st.air_damping = 6, 1.1, 1.5
        st.tension_stiffness = st.compression_stiffness = 40
        st.shear_stiffness, st.bending_stiffness = 18, 26
        st.tension_damping = st.compression_damping = 15
        st.vertex_group_mass, st.pin_stiffness = "preso", 1.0
        cc = md.collision_settings
        cc.distance_min, cc.collision_quality = .007, 3
        cc.use_self_collision = False                                       # no decote as colunas estão a 4 mm: a colisão própria rebenta com elas
        md.point_cache.frame_start, md.point_cache.frame_end = 1, quadros
        s.gravity = (0, 0, -9.81)
        if vento:
            f = bpy.data.objects.new("_vento", None)
            s.collection.objects.link(f)
            bpy.context.view_layer.objects.active = f
            bpy.ops.object.forcefield_toggle()
            f.field.type, f.field.strength, f.field.noise = "WIND", vento[1], 1.0
            f.rotation_euler = __import__("mathutils").Vector(vento[0]).to_track_quat("Z", "Y").to_euler()
        s.frame_start, s.frame_end = 1, quadros
        for q in range(1, quadros + 1):
            s.frame_set(q)
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        R = np.empty(len(e.data.vertices) * 3, np.float32)
        e.data.vertices.foreach_get("co", R)
        for x in [q for q in bpy.data.objects if q.name.split(".")[0] in ("_pano", "_col", "_vento")]:
            bpy.data.objects.remove(x, do_unlink=True)
        s.frame_set(1)
        return (R.reshape(m, n, 3),)
    hh = hashlib.sha1(np.round(P0, 4).tobytes() + np.asarray(presos, np.float32).tobytes() + np.round(np.asarray(col[0], float), 3).tobytes()).hexdigest()[:12]
    return C.guardar("cac_queda", conta, hh, str(vento), quadros, Ba._fontes(_simula))[0]


# --------------------------------------------------------------------------
# O couro sobre a queda
# --------------------------------------------------------------------------
class Pano:
    """Carta da capa no mundo (mm): a = altura (z), b = medida de través a partir do meio, u = coluna do molde, s = ao comprido."""

    def __init__(s, G, u, jc, h=None, fino=4):
        from base import _amplia
        G = np.asarray(G, float) * 1000
        G = np.stack([ndi.gaussian_filter(G[..., k], .9, mode="nearest") for k in range(3)], -1)
        # a zona da marca fica lisa: é painel dobrado, não pano
        z = G[:, jc, 2][:, None]
        w = liso(215, 120, np.abs(u))[None] * liso(1020, 1110, z) * liso(1520, 1450, z)
        M = np.stack([ndi.gaussian_filter(G[..., k], (7, 9), mode="nearest") for k in range(3)], -1)
        m = len(G)
        G = G * (1 - w[..., None]) + M * w[..., None]
        no = unit(np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)))
        no = no * np.sign((no * (G - np.array([0, -60., 1300.]))).sum(-1).mean())
        G = G + no * 8 * ndi.gaussian_filter(w, 3)[..., None]
        for _ in range(3 if h is not None else 0):                          # o gibão não pode furar o fundo da marca
            falta = np.maximum(36 - h((G / 1000).reshape(-1, 3)).reshape(m, -1) * 1000, 0) * (w > .02)
            G = G + no * ndi.gaussian_filter(ndi.maximum_filter(falta, 9), 5)[..., None]
        S, N, TA, TB, BB, UU, SS, EE = [], [], [], [], [], [], [], []
        m, n = G.shape[:2]
        st = np.linspace(0, COMPR, m)
        for lado, (a, b) in ((0, (0, jc + 1)), (1, (jc, n))):
            g = np.stack([_amplia(G[:, a:b, k], False, fino, 3) for k in range(3)], -1)
            uu = _amplia(np.repeat(u[None, a:b], m, 0), False, fino, 1)
            ss = _amplia(np.repeat(st[:, None], b - a, 1), False, fino, 1)
            da, db = np.gradient(g, axis=0), np.gradient(g, axis=1)
            no = unit(np.cross(da, db))
            bb = np.concatenate([np.zeros((len(g), 1)), np.cumsum(np.linalg.norm(np.diff(g, axis=1), axis=-1), 1)], 1)
            bb = bb - bb[:, -1:] if lado == 0 else bb
            if lado == 0:                                                 # a coluna do meio não se repete
                g, uu, ss, da, db, no, bb = (q[:, :-1] for q in (g, uu, ss, da, db, no, bb))
            ta, tb = unit(da), unit(db)
            tb = unit(tb - ta * (ta * tb).sum(-1, keepdims=True))
            es = np.linalg.norm(db, axis=-1) / (np.abs(np.gradient(uu, axis=1)) + 1e-6)
            es = np.clip(ndi.gaussian_filter(es, (9, 7), mode="nearest"), .35, 4)
            for l, q in ((S, g), (N, no), (TA, ta), (TB, tb), (BB, bb), (UU, uu), (SS, ss), (EE, es)):
                l.append(q.reshape(-1, *q.shape[2:]).astype(np.float32))
        s.S, s.N, s.ta, s.tb, s.B, s.U, s.L, s.E = (np.concatenate(q) for q in (S, N, TA, TB, BB, UU, SS, EE))
        mid = np.array([0, -60., 1300.])                                    # a normal olha para fora
        if ((s.S - mid) * s.N).sum(-1).mean() < 0:
            s.N = -s.N
        s.t = cKDTree(s.S)
        s.chave = (len(s.S), np.round(s.S[::53], 1).tobytes())

    def __call__(s, P):
        d, i = s.t.query(P, k=4, workers=C.FIOS)
        w = 1 / (d ** 2 + .5)
        w /= w.sum(1, keepdims=True)
        v = P[:, None] - s.S[i]
        h = ((v * s.N[i]).sum(-1) * w).sum(1)
        h = np.where(d[:, 0] > 16, np.sign(h) * d[:, 0], h)
        j = i[:, 0]
        v0 = v[:, 0]
        q = Pontos(P, h.astype(np.float32), P[:, 2], s.B[j] + (v0 * s.tb[j]).sum(1))
        q.e = (s.E[i] * w).sum(1)                                           # mm de pano por mm de molde
        q.u = (s.U[i] * w).sum(1) + ((v * s.tb[i]).sum(-1) * w).sum(1) / q.e
        q.s = s.L[j] + (v0 * s.ta[j]).sum(1)
        return q


MARCA = [(0, 1120), (112, 1284), (206, 1456), (92, 1372), (0, 1258), (-74, 1334), (-170, 1392), (-94, 1268)]
RACHA, PONTA_E, PONTA_D = 1000, 330, 520


def marca(q):
    """Distância ao entalhe (negativo = dentro): seta de braços desiguais, a apontar para baixo."""
    return forma(q.b, q.a, MARCA, 2.0) + .7 * ruido(q.P, 18, 401)


def recorte(q):
    """O contorno da capa, medido no molde: duas lâminas desiguais, abertas ao meio."""
    r = 2.4 * ruido(q.P, 34, 402) + 1.2 * ruido(q.P, 11, 403)
    e = q.e
    g = np.maximum(8 - q.s, np.maximum(q.u - 448, -286 - q.u) * e)
    z, u = q.a, q.u
    te, td = np.clip((RACHA - z) / (RACHA - PONTA_E), 0, 1.3), np.clip((RACHA - z) / (RACHA - PONTA_D), 0, 1.3)
    be, bd = np.clip((1120 - z) / (1120 - PONTA_E), 0, 1.3), np.clip((1000 - z) / (1000 - PONTA_D), 0, 1.3)
    den_e, fora_e = 10 + 300 * te ** 1.35, 452 - 142 * be ** 1.7
    den_d, fora_d = 7 + 198 * td ** 1.45, 290 - 85 * bd ** 2.0
    ge = np.maximum((den_e - u) * .84 * e, (u - fora_e) * .84 * e)
    gd = np.maximum((den_d + u) * .84 * e, (-u - fora_d) * .84 * e)
    lam = np.where(u > 0, np.maximum(ge, (PONTA_E - z) * .9), np.maximum(gd, (PONTA_D - z) * .9))
    g = np.where(z < RACHA, np.maximum(g, lam), np.maximum(g, np.where(u > 0, (u - fora_e) * .84 * e, -999.)))
    return g + r * liso(-20, 0, g)


RASCUNHO = float(os.environ.get("RASCUNHO", "1"))                       # 2 = voxel dobrado, só para provas rápidas


def _solida(nome, pano, conta_f, lo, hi, vox, *dep):
    """Forja uma peça sobre a capa e guarda-a."""
    vox = vox * RASCUNHO
    return Placa(*C.guardar("cac_" + nome, lambda: forjar(*conta_f(), lo, hi, vox), pano.chave, Ba._fontes(conta_f), Ba._fontes(recorte), Ba._fontes(marca), MARCA, vox, dep, 2))


def caixa(pano, folga=40):
    return pano.S.min(0) - folga, pano.S.max(0) + folga


def _ondas(q):
    """O couro nunca é liso: o mesmo relevo largo vai na capa e no forro, para um não furar o outro."""
    return 1.8 * ruido(q.P, 90, 411) + 1.5 * vinca(q.P, (60, 60, 190), 412) + 1.2 * ruido(q.P, 34, 413)


def couro_capa(pano):
    """Folha de couro de 4 a 5 mm com beira grossa, vala da costura, dobras puídas e o buraco da marca."""
    def faz():
        def corte(q):
            return smax(recorte(q), -(marca(q) - 8), 2)

        def extra(q):
            g = recorte(q)
            x = _ondas(q)
            return x + 1.6 * liso(-26, -18, g) - 2.2 * gauss(g + 13, 2.6) - 1.8 * gauss(np.abs(q.u - 92) - 0, 2.2) * (q.a < 1060) * (q.b > 0)
        f, w = chapa(pano, corte, sobe=3, esp=5, rolo=3.6, chanfro=6, cai=1.2, extra=extra, martelo=0)

        def quina(P):
            q = pano(P)
            a = liso(-14, -3, recorte(q) + 3 * ruido(P, 26, 414))
            return np.clip(a, 0, 1), w(P)[1]
        return f, quina
    lo, hi = caixa(pano)
    return _solida("couro_capa", pano, faz, lo, hi, 2.4)


def forro(pano):
    """Lã de prata por dentro, recuada 7 mm da beira."""
    def faz():
        f, w = chapa(pano, lambda q: np.maximum(recorte(q) + 7, 14 - marca(q)), sobe=-4.5, esp=5, rolo=2.4, chanfro=5, cai=-1.0, extra=lambda q: _ondas(q) - 1.4 * np.abs(ruido(q.P, 40, 422)), martelo=0)
        return f, lambda P: (.3 * liso(-12, 0, recorte(pano(P)) + 7), np.zeros(len(P), np.float32))
    lo, hi = caixa(pano)
    return _solida("forro", pano, faz, lo, hi, 2.7)


def moldura(pano):
    """O couro grosso à volta da marca: 15 mm de parede a direito e uma aba que morre na capa."""
    def faz():
        def fora(q):
            m = marca(q)
            return m - 36

        def corte(q):
            return smax(fora(q), -marca(q), 1.0)

        def extra(q):
            m = marca(q)
            return 8.5 * liso(37, 14, m) - 1.9 * gauss(m - 26, 2.4) + 1.0 * ruido(q.P, 40, 432) - 1.5 * liso(7, 0, m) * (.5 + .8 * np.clip(ruido(q.P, 26, 433), -1, 1))
        f, w = chapa(pano, corte, sobe=7, esp=17, rolo=0, chanfro=0, cai=0, extra=extra, martelo=0)

        def quina(P):
            m = marca(pano(P))
            return np.clip(np.maximum(liso(28, 36, m), .95 * liso(7, 0, m)), 0, 1), np.zeros(len(P), np.float32)
        return f, quina
    lo, hi = _caixa_marca(pano)
    return _solida("moldura", pano, faz, lo, hi, 1.7)


def fundo_marca(pano):
    def faz():
        f, w = chapa(pano, lambda q: marca(q) - 5, sobe=-6, esp=9, rolo=0, chanfro=0, martelo=0)
        return f, w
    lo, hi = _caixa_marca(pano)
    p = _solida("fundo_marca", pano, faz, lo, hi, 2.2)
    return p, -marca(pano(p.V))


def _caixa_marca(pano):
    k = (np.abs(pano.B) < 270) & (pano.S[:, 2] > 1060) & (pano.S[:, 2] < 1510)
    return pano.S[k].min(0) - 30, pano.S[k].max(0) + 30


def lapela(pano, G):
    """A beira da frente virada para fora: tira de lã de prata, com rolo na dobra, duas pregas e bico no cotovelo."""
    from forja import Carta
    G = np.asarray(G, float) * 1000
    m = int(.46 * len(G))
    lin = []
    for r in G[:m, ::-1]:                                                  # da beira para dentro, em mm de pano
        s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(r, axis=0), axis=1))]
        lin.append(np.stack([np.interp(np.linspace(-6, 130, 46), s_, r[:, k]) for k in range(3)], 1))
    S = np.array(lin)
    S = np.stack([ndi.zoom(ndi.gaussian_filter(S[..., k], (3.0, 3.5), mode="nearest"), (5, 1), order=1) for k in range(3)], -1)
    c = Carta(S, S.mean((0, 1)) - 400 * pano.N[pano.t.query(S.mean((0, 1)))[1]], 2)

    def faz():
        def corte(q):
            lar = np.interp(q.a, [0, 50, 190, 340, 470, 560], [62, 84, 104, 78, 30, -6])
            return smax(np.maximum(q.b - lar - 3 * np.sin(q.a / 31.), -4 - q.b), np.maximum(6 - q.a, q.a - 545), 4)

        def extra(q):
            t = q.a + .9 * q.b
            dob = 5.5 * np.clip(np.sin(t / 27. + .8 * np.sin(q.a / 90.)), 0, 1) ** 1.5 * liso(0, 40, q.b)
            return 9 * np.sqrt(np.clip(1 - ((q.b - 9) / 15) ** 2, 0, 1)) + dob + 1.6 * ruido(q.P, 46, 441) - 2.0 * gauss(corte(q) + 11, 2.4)
        f, w = chapa(c, corte, sobe=17, esp=8, rolo=3.6, chanfro=6, cai=2, extra=extra, martelo=0)
        return f, lambda P: (.85 * liso(-8, -2, corte(c(P))), np.zeros(len(P), np.float32))
    p = _solida("lapela", pano, faz, S.reshape(-1, 3).min(0) - 40, S.reshape(-1, 3).max(0) + 40, 1.9)
    return p


def costuras(pano, p, g, recuo, sobe, **k):
    """Pontos na face de fora de uma peça já no mundo."""
    def conta():
        q = pano(p.V)
        F = p.F[(q.h[p.F] > sobe).all(1) & ((p.N * pano.N[pano.t.query(p.V)[1]]).sum(1)[p.F] > .2).all(1)]
        r = pontos(p.V.astype(float), p.N.astype(float), F, np.asarray(g(q), float), recuo, **k)
        return r.V, r.N, r.F, r.quina, r.dentro
    return Placa(*C.guardar("cac_costura", conta, pano.chave, len(p.V), recuo, sobe, sorted(k.items()), Ba._fontes(pontos), Ba._fontes(recorte), Ba._fontes(marca), MARCA, Ba._fontes(g), 3))


def veste_capa(f, so_luz=False):
    """Queda + couro + forro + marca + lapela. Devolve a carta da capa."""
    G, u, jc, h = queda(f)
    pa = Pano(G, u, jc, h)
    lu = lambda V, a=60, b=0: liso(a, b, marca(pa(V))) * (np.abs(pa(V).b) < 300)  # noqa: E731
    p = couro_capa(pa)
    f.solta(p, "couro_negro", tom=.35, lume=.14 * lu(p.V) ** 2, crista=_crista(pa, p))
    f.solta(costuras(pa, p, recorte, 13, .5, passo=17., comp=11., r=2.1), "linha", tom=.5)
    f.solta(forro(pa), "prata", tom=.5)
    p = moldura(pa)
    m = marca(pa(p.V))
    f.solta(p, "couro_negro", tom=.15, lume=np.maximum(.9 * liso(2.5, .3, m), .16 * liso(34, 2, m)))
    f.solta(costuras(pa, p, marca, -26, 2, passo=17., comp=11., r=2.1), "linha", tom=.5)
    p, fu = fundo_marca(pa)
    f.solta(p, "luar", tom=.5, fundo=fu)
    p = lapela(pa, G)
    f.solta(p, "prata", tom=.9)
    return pa


def _crista(pa, p):
    """Onde a capa dobra para fora (+): puído; para dentro (−): fundo."""
    S = pa.S
    viz = pa.t.query(S[::5], k=160, distance_upper_bound=46)[1]
    viz = np.minimum(viz, len(S) - 1)
    c = ((S[::5] - S[viz].mean(1)) * pa.N[::5]).sum(1)
    c = np.clip(c / 4.0, -1, 1)
    d, k = cKDTree(S[::5]).query(p.V, k=14, workers=C.FIOS)
    w = np.exp(-(d / 14) ** 2) + 1e-6
    return (c[k] * w).sum(1) / w.sum(1)


# --------------------------------------------------------------------------
# Broche e correia
# --------------------------------------------------------------------------
CX, CZ, GR = 60, 1408, 38


def _bro(q):
    a = math.radians(GR)
    x, z = q.x - CX, q.z - CZ
    return x, z, x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)


CHAPA = [(-48, 50), (30, 55), (65, 18), (58, -32), (18, -55), (-44, -46), (-65, -6)]
CORTE = [(-51, -10), (40, -15), (52, 4), (44, 15), (-40, 14)]


@costurada
def aro_broche():
    c = Corpo(70)

    def corte(q):
        x, z, _, _ = _bro(q)
        g = forma(x, z, CHAPA, 9)
        return smax(g, -(g + 15), 2)
    return dict(c=c, corte=corte, sobe=57, esp=17, rolo=2, chanfro=6, cai=2.5, ponto=0, extra=lambda q: 1.0 * ruido(q.P, 16, 451), lo=(-25, -260, 1330), hi=(145, -100, 1485), vox=1.3, sem=41, martelo=.8)


@costurada
def placa_broche():
    c = Corpo(70)

    def corte(q):
        x, z, u, v = _bro(q)
        return smax(forma(x, z, CHAPA, 9) + 12, -forma(u, v, CORTE, 2), 1)
    return dict(c=c, corte=corte, sobe=56, esp=13, rolo=0, chanfro=7, cai=2.0, ponto=0, extra=lambda q: -5.0 * liso(20, 55, np.hypot(_bro(q)[0], _bro(q)[1])) + .9 * ruido(q.P, (30, 30, 9), 452), lo=(-25, -260, 1330), hi=(145, -100, 1485), vox=1.3, sem=42, martelo=.3, gasta=5)


@costurada
def fundo_broche():
    c = Corpo(70)
    return dict(c=c, corte=lambda q: forma(_bro(q)[2], _bro(q)[3], CORTE, 2) - 3, sobe=47, esp=6, rolo=0, chanfro=0, ponto=0, lo=(-25, -260, 1330), hi=(145, -100, 1485), vox=1.5, sem=43)


@costurada
def lingua():
    """A ponta da capa que vem do ombro esquerdo ao broche: couro por baixo, prata virada por cima."""
    c = Corpo(70)
    pol = [(22, 1374), (104, 1398), (190, 1500), (186, 1560), (78, 1560), (62, 1500)]
    return dict(c=c, corte=lambda q: smax(forma(q.x, q.z, pol, 12), q.y - 10, 6), sobe=40, esp=6, extra=lambda q: 2.0 * ruido(q.P, 50, 461) + 3.0 * vinca(q.P + np.stack([.7 * q.z, 0 * q.z, 0 * q.z], 1), (26, 90, 90), 462),
                lo=(0, -260, 1350), hi=(215, 30, 1600), vox=1.8, sem=44, gasta=6)


def broche(f):
    par = Ve.tronco
    par(f, lingua(), "prata", tom=.9)
    par(f, aro_broche(), "ferro", tom=.5)
    p = placa_broche()
    c = Corpo(70)
    d = forma(*_bro(c(p[0].V))[2:], CORTE, 2)
    par(f, p[0], "chifre", tom=.5, lume=.9 * liso(4, 0, d))
    p = fundo_broche()[0]
    par(f, p, "luar", tom=.5, fundo=-forma(*_bro(c(p.V))[2:], CORTE, 2) * 1.5)
    # correia que fecha a capa por baixo da ombreira direita
    a, n = c.assenta([(6, -165, 1432), (-40, -150, 1458), (-96, -128, 1494), (-140, -90, 1528), (-170, -30, 1548), (-186, 30, 1552)], 39)
    par(f, Ve.R_fita(a, n, 40, 6), "couro_castanho", tom=.4)
    b, m = c.assenta([(-64, -140, 1472)], 42)
    par(f, junta(Ve.fivela(b[0], m[0], a[2] - a[1], 52, 4.2)), "ferro", tom=.5)


def capuz_posto(f):
    Ve.par(f, capuz(), "couro_fino", tom=.3)
    Ve.par(f, mascara(), "couro_castanho", tom=.6)


def capuz_descido(f):
    """Rolo na nuca e máscara caída no pescoço."""
    f.justa(rolo_capuz(), "couro_fino", tom=.3)
    p, t = mascara()
    for q, mat in ((p, "couro_castanho"), (t, "linha")):
        V = (q.V - v3((0, -60, 1660))) * v3((1.02, .92, .62)) + v3((0, -28, 1590))
        f.justa(Placa(V.astype(np.float32), q.N, q.F, q.quina, q.dentro), mat, tom=.6)
