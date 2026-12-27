"""O que pende: lã simulada no Blender, rasgos com fio, saia de malha e crina. Metros, frente -Y."""
import hashlib
import math
import time

import bpy
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

import campo as C
from campo import liso, ruido, smin, v3
from cavalo import poligono, unit


# --------------------------------------------------------------------------
# Queda
# --------------------------------------------------------------------------
def colisor(pontos, folga=.010, vox=16, extra=()):
    """Casca grossa à volta do que já está vestido (nuvem de pontos, m) e de cápsulas a mais (a, b, raio)."""
    Pm = np.asarray(pontos, np.float32) * 1000
    t = cKDTree(Pm)
    r = 16 + folga * 1000

    def f(P):
        d = t.query(P, workers=C.FIOS, distance_upper_bound=400)[0]
        d = np.where(np.isfinite(d), d, 400) - r
        for a, b, q in extra:
            d = smin(d, C.cap(P, np.array(a) * 1000, np.array(b) * 1000 + 1e-3, q * 1000), 30)
        return d.astype(np.float32)

    def conta():
        V, F = C.malhar(f, Pm.min(0) - 90, Pm.max(0) + 90, vox)
        return V / 1000, F
    h = hashlib.sha1(np.round(Pm[::11], 0).tobytes() + repr(extra).encode()).hexdigest()[:12]
    return C.guardar("cav_col", conta, h, folga, vox)


def cair(P0, presos, col, quadros=80, massa=.45, dobra=1.6, atrito=6, auto=True, vento=None, gravidade=1.0, tensao=22, folga=.008, fenda=None, ar=1.4):
    """Simula a grade P0 (m x n x 3, m) presa em `presos` sobre o colisor. `fenda` = (coluna, linha): o pano
    não está cosido entre essa coluna e a seguinte dali para baixo."""
    P0 = np.asarray(P0, np.float32)
    m, n = P0.shape[:2]

    def conta():
        s = bpy.context.scene
        me = bpy.data.meshes.new("_pano")
        i, j = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing="ij")
        F = np.stack([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j], -1).reshape(-1, 4)
        if fenda:
            F = F[~((j == fenda[0]) & (i >= fenda[1])).ravel()]
        me.from_pydata(P0.reshape(-1, 3).tolist(), [], F.tolist())
        o = bpy.data.objects.new("_pano", me)
        s.collection.objects.link(o)
        g = o.vertex_groups.new(name="preso")
        g.add([int(k) for k in np.flatnonzero(np.asarray(presos).ravel())], 1.0, "REPLACE")
        cm = bpy.data.meshes.new("_col")
        cm.from_pydata(col[0].tolist(), [], col[1].tolist())
        co = bpy.data.objects.new("_col", cm)
        s.collection.objects.link(co)
        co.modifiers.new("c", "COLLISION")
        co.collision.thickness_outer, co.collision.cloth_friction = folga, atrito
        co.collision.use_culling = False
        md = o.modifiers.new("p", "CLOTH")
        st = md.settings
        st.quality, st.mass, st.air_damping = 6, massa, ar
        st.tension_stiffness = st.compression_stiffness = tensao
        st.shear_stiffness, st.bending_stiffness = tensao / 3, dobra
        st.vertex_group_mass = "preso"
        st.effector_weights.gravity = gravidade
        cc = md.collision_settings
        cc.distance_min, cc.collision_quality = folga, 3
        cc.use_self_collision, cc.self_distance_min = auto, .009
        md.point_cache.frame_start, md.point_cache.frame_end = 1, quadros
        s.gravity = (0, 0, -9.81)
        if vento is not None:
            f = bpy.data.objects.new("_vento", None)
            s.collection.objects.link(f)
            bpy.context.view_layer.objects.active = f
            bpy.ops.object.forcefield_toggle()
            f.field.type, f.field.strength, f.field.noise = "WIND", vento[1], 1.5
            f.rotation_euler = __import__("mathutils").Vector(vento[0]).to_track_quat("Z", "Y").to_euler()
        s.frame_start, s.frame_end = 1, quadros
        t0 = time.time()
        for q in range(1, quadros + 1):
            s.frame_set(q)
            if q % 20 == 0:
                print("[pano]", q, round(time.time() - t0), flush=True)
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        R = np.empty(len(e.data.vertices) * 3, np.float32)
        e.data.vertices.foreach_get("co", R)
        for x in [q for q in bpy.data.objects if q.name.split(".")[0] in ("_pano", "_col", "_vento")]:
            bpy.data.objects.remove(x, do_unlink=True)
        s.frame_set(1)
        return (R.reshape(m, n, 3),)
    h = hashlib.sha1(np.round(P0, 4).tobytes() + np.asarray(presos).tobytes() + np.round(col[0], 2).tobytes()).hexdigest()[:12]
    return C.guardar("cav_queda", conta, h, quadros, massa, dobra, atrito, auto, str(vento), gravidade, tensao, folga, fenda, ar)[0]


def tecido(G, tela, corte, esp=.006, fino=4, ponto=None, geada=None, liso_=1.0, avesso=None):
    """Grade caída -> lã com avesso e espessura. corte(u, v) em m: distância com sinal ao que fica (positivo = pano), já
    com os buracos; `ponto(u, v)` pesponto; `geada(u, v)` 0 a 1. avesso: +1 ou -1 (lado da normal que é o avesso)."""
    if liso_:
        G = np.stack([ndi.gaussian_filter(G[..., k], liso_, mode="nearest") for k in range(3)], -1)
    m, n = G.shape[:2]
    M, N = (m - 1) * fino + 1, (n - 1) * fino + 1
    iy, ix = np.meshgrid(np.linspace(0, m - 1, M), np.linspace(0, n - 1, N), indexing="ij")
    amp = lambda Z, o=3: ndi.map_coordinates(np.asarray(Z, float), [iy, ix], order=o, mode="nearest")  # noqa: E731
    P = np.stack([amp(G[..., k]) for k in range(3)], -1)
    U = np.stack([amp(tela[..., k], 1) for k in range(2)] + [np.zeros((M, N))], -1)
    d = corte(U[..., 0].ravel(), U[..., 1].ravel()).reshape(M, N)
    Nn = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
    e = esp * (.55 + .45 * np.clip(d / .012, 0, 1))[..., None]
    V = np.concatenate([(P + Nn * e / 2).reshape(-1, 3), (P - Nn * e / 2).reshape(-1, 3)])
    i, j = np.meshgrid(np.arange(M - 1), np.arange(N - 1), indexing="ij")
    a = np.stack([i * N + j, i * N + j + 1, (i + 1) * N + j + 1, (i + 1) * N + j], -1).reshape(-1, 4)
    a = a[d.ravel()[a].max(1) > -.012]
    # parede da borda
    K = M * N
    ed = np.concatenate([a[:, [0, 1]], a[:, [1, 2]], a[:, [2, 3]], a[:, [3, 0]]])
    ch = np.sort(ed, 1)
    _, inv, cnt = np.unique(ch[:, 0] * K + ch[:, 1], return_inverse=True, return_counts=True)
    b = ed[cnt[inv] == 1]
    F = np.concatenate([a, a[:, ::-1] + K, np.stack([b[:, 1], b[:, 0], b[:, 0] + K, b[:, 1] + K], 1)])
    dd = d.ravel()
    uv = U.reshape(-1, 3)
    at = dict(tela=np.concatenate([uv] * 2), vivo=np.concatenate([np.clip(dd / .012, -2, 3)] * 2), beira=np.concatenate([np.clip(1 - dd / .016, 0, 1)] * 2))
    p = ponto(uv[:, 0], uv[:, 1]) * (dd > .004) if ponto else np.zeros(K)
    g = geada(uv[:, 0], uv[:, 1]) if geada else np.zeros(K)
    at["ponto"], at["geada"] = np.concatenate([p] * 2), np.concatenate([g] * 2)
    lado = np.zeros(2 * K)
    if avesso:
        lado[(slice(K, None) if avesso < 0 else slice(0, K))] = 1
    at["avesso"] = lado
    return V, F, at, (P, U, d)


def fiapos(info, sem=0, quantos=260, comp=(.02, .09), r=.0011, cai=.75):
    """Fios soltos na beira dos rasgos: nascem onde o pano acaba e pendem."""
    P, U, d = info
    rg = np.random.default_rng(sem)
    gy, gx = np.gradient(d)
    perto = np.argwhere(np.abs(d) < .0022)
    if not len(perto):
        return None
    k = perto[rg.integers(0, len(perto), quantos)]
    V, F, t0, n0 = [], [], [], 0
    dy, dx = np.gradient(P, axis=0), np.gradient(P, axis=1)
    for i, j in k:
        fora = -(dy[i, j] * gy[i, j] + dx[i, j] * gx[i, j])
        fora = unit(fora)
        L = rg.uniform(*comp) * rg.uniform(.4, 1)
        s = np.linspace(0, 1, 9)[:, None]
        c = P[i, j] - fora * .006 + fora * L * s * (1 - .5 * s) + np.array([0, 0, -1]) * L * cai * s ** 1.6 + np.cumsum(rg.normal(0, L * .035, (9, 3)), 0)
        v, f = _fio(c, np.full(9, r) * rg.uniform(.6, 1.3), 4)
        V.append(v)
        F.append(f + n0)
        n0 += len(v)
        t0.append(np.repeat(U[i, j][None], len(v), 0))
    V, F, T = np.vstack(V), np.vstack(F), np.vstack(t0)
    z = np.zeros(len(V))
    return V, F, dict(tela=T, vivo=z + 3, beira=z + .3, ponto=z, geada=z, avesso=z)


def _fio(c, r, n=4):
    T = unit(np.gradient(c, axis=0))
    u = np.cross(T, (0.3, .9, .3))
    u = unit(u)
    w = np.cross(T, u)
    q = np.arange(n) * 2 * math.pi / n
    V = c[:, None] + r[:, None, None] * (u[:, None] * np.cos(q)[None, :, None] + w[:, None] * np.sin(q)[None, :, None])
    i, j = np.meshgrid(np.arange(len(c) - 1), np.arange(n), indexing="ij")
    F = np.stack([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j], -1).reshape(-1, 4)
    return V.reshape(-1, 3), F


def recorte(contorno, buracos=(), rasgos=(), ruga=.004, sem=0):
    """corte(u, v): polígono de fora, buracos (polígonos) e rasgos (linhas com meia largura: [(u, v, w), ...]), em m."""
    def f(u, v):
        d = -poligono(u, v, contorno)
        for b in buracos:
            d = np.minimum(d, poligono(u, v, b))
        for r in rasgos:
            r = np.asarray(r, float)
            for p, q in zip(r[:-1], r[1:]):
                e = q[:2] - p[:2]
                t = np.clip(((u - p[0]) * e[0] + (v - p[1]) * e[1]) / (e @ e + 1e-12), 0, 1)
                d = np.minimum(d, np.hypot(u - p[0] - t * e[0], v - p[1] - t * e[1]) - (p[2] + (q[2] - p[2]) * t))
        P = np.stack([u * 1000, v * 1000, np.full(len(u), 13.0 * sem)], 1).astype(np.float32)
        return d + ruga * ruido(P, 34, 31) + ruga * .5 * ruido(P, 11, 32)
    return f


# --------------------------------------------------------------------------
# Crina
# --------------------------------------------------------------------------
def crina(mechas, fios=170, r=.0009, sem=0, n=26):
    """mechas: (pontos (k x 3, m), raio na raiz, raio a meio, raio na ponta[, torce]). Fios soltos que se juntam na ponta."""
    rg = np.random.default_rng(sem)
    V, F, al, tm, n0 = [], [], [], [], 0
    for me in mechas:
        pts, r0, r1, r2 = me[:4]
        torce = me[4] if len(me) > 4 else .8
        c = C.curva(np.asarray(pts, float) * 1000, 8) / 1000
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        t = np.linspace(0, 1, n)
        c = np.stack([np.interp(t * s[-1], s, c[:, k]) for k in range(3)], 1)
        T = unit(np.gradient(c, axis=0))
        N = np.empty_like(T)
        u = np.cross(T[0], (0, 1, 0))
        for i, x in enumerate(T):
            u = unit(u - x * (u @ x))
            N[i] = u
        B = np.cross(T, N)
        R = np.interp(t, [0, .35, .8, 1], [r0, r1, (r1 + r2) * .5, r2])
        tufo = rg.normal(0, 1, (9, 2)) * .55
        for q in range(fios):
            k = rg.integers(0, 9)
            a = rg.normal(0, .42, 2)
            p = tufo[k] * np.linspace(.6, 1.0, n)[:, None] + a * np.linspace(1.2, .35, n)[:, None]
            an = torce * t * 2 + rg.normal(0, .15)
            x = p[:, 0] * np.cos(an) - p[:, 1] * np.sin(an)
            y = p[:, 0] * np.sin(an) + p[:, 1] * np.cos(an)
            fim = rg.uniform(.62, 1.0) if rg.uniform() < .75 else 1.0
            onda = np.cumsum(rg.normal(0, .00055, (n, 3)), 0) + .003 * np.sin(t * rg.uniform(4, 9) + rg.uniform(0, 6))[:, None] * rg.normal(0, 1, 3)
            P = c + N * (x * R)[:, None] + B * (y * R * .75)[:, None] + onda * t[:, None]
            P = np.stack([np.interp(t * fim, t, P[:, i]) for i in range(3)], 1)
            v, f = _fio(P, r * rg.uniform(.7, 1.4) * np.interp(t, [0, .7, 1], [1, .9, .25]), 4)
            V.append(v)
            F.append(f + n0)
            n0 += len(v)
            al.append(np.repeat(t * fim, 4))
            tm.append(np.full(len(v), rg.uniform(0, 1)))
    return np.vstack(V), np.vstack(F), dict(ao_longo=np.concatenate(al), tom=np.concatenate(tm))
