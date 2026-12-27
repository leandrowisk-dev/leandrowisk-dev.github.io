"""O que não é osso: corda, ferro, terra, raízes, alma acesa e a mortalha (pano simulado no Blender)."""
import hashlib
import math

import bpy
import numpy as np

import ossada as S  # põe lacaio-do-ermo no caminho
import campo as C
from ossada import unit

FRAC = np.random.default_rng


def tubo(pts, r, n=12, passo=None, chato=1.0):
    """Vareta simples pela curva (m). r = número ou lista de raios."""
    r = np.atleast_1d(np.asarray(r, float))
    c = C.curva(np.asarray(pts, float) * 1000, (passo or max(r.min() * .6, .004)) * 1000) / 1000
    t = np.linspace(0, 1, len(c))
    rr = np.interp(t, np.linspace(0, 1, len(r)), r)
    T = np.gradient(c, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    N = np.empty_like(T)
    u = np.cross(T[0], np.eye(3)[np.abs(T[0]).argmin()])
    for i, x in enumerate(T):
        u = unit(u - x * (u @ x))
        N[i] = u
    B = np.cross(T, N)
    q = np.arange(n) * 2 * math.pi / n
    V = c[:, None] + rr[:, None, None] * (N[:, None] * np.cos(q)[None, :, None] * chato + B[:, None] * np.sin(q)[None, :, None])
    return _pele(V, c)


def _pele(V, c):
    m, n = V.shape[:2]
    i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing="ij")
    a, b, d, e = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j
    F = [np.stack([a, b, d], -1).reshape(-1, 3), np.stack([a, d, e], -1).reshape(-1, 3)]
    k = np.arange(n)
    F += [np.stack([np.full(n, m * n), (k + 1) % n, k], 1), np.stack([np.full(n, m * n + 1), (m - 1) * n + k, (m - 1) * n + (k + 1) % n], 1)]
    return np.vstack([V.reshape(-1, 3), c[:1], c[-1:]]), np.vstack(F)


def junta(*malhas):
    V, F, n = [], [], 0
    for v, f in malhas:
        V.append(v)
        F.append(np.asarray(f) + n)
        n += len(v)
    return np.vstack(V), np.vstack(F)


def corda(pts, r, fios=3, volta=5.0, n=10):
    """Corda torcida: `fios` cordões em hélice."""
    c = C.curva(np.asarray(pts, float) * 1000, r * 450) / 1000
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    T = np.gradient(c, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    N = np.empty_like(T)
    u = np.cross(T[0], np.eye(3)[np.abs(T[0]).argmin()])
    for i, x in enumerate(T):
        u = unit(u - x * (u @ x))
        N[i] = u
    B = np.cross(T, N)
    out = []
    for k in range(fios):
        a = s / (r * volta) * 2 * math.pi / 1.0 + k * 2 * math.pi / fios
        out.append(tubo(c + r * .52 * (N * np.cos(a)[:, None] + B * np.sin(a)[:, None]), r * .56, n, r * .45))
    return junta(*out)


def voltas(a, b, raio, r, n, sem=0, oval=(1.0, 1.0), ref=(0, 0, 1)):
    """Corda enrolada em volta do eixo a-b (m)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    u = unit(np.asarray(ref, float) - d * (np.asarray(ref, float) @ d))
    v = np.cross(d, u)
    rg = FRAC(sem)
    t = np.linspace(0, 1, n * 16)
    f = t * n * 2 * math.pi
    dz = np.interp(t * n, np.arange(n + 2), rg.normal(0, r * .5, n + 2))
    rd = raio + np.interp(t * n * 2, np.arange(2 * n + 3), rg.normal(0, r * .35, 2 * n + 3))
    P = a + (b - a) * t[:, None] + d * dz[:, None] + u * (rd * np.cos(f) * oval[0])[:, None] + v * (rd * np.sin(f) * oval[1])[:, None]
    return corda(P, r)


def corrente(pts, L=.16, r=.018, larg=.42):
    """Elos em fila pela curva; cada um virado 90 graus."""
    c = C.curva(np.asarray(pts, float) * 1000, 5) / 1000
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    passo = L - 2.3 * r
    n = max(1, int(s[-1] / passo))
    out = []
    u = np.array([1.0, .2, 0])
    for i in range(n):
        q = (i + .5) * passo
        p = np.array([np.interp(q, s, c[:, k]) for k in range(3)])
        d = unit(np.array([np.interp(min(q + .02, s[-1]), s, c[:, k]) - np.interp(max(q - .02, 0), s, c[:, k]) for k in range(3)]))
        u = unit(u - d * (u @ d))
        v = np.cross(d, u) if i % 2 else u
        a = np.linspace(0, 2 * math.pi, 28, endpoint=False)
        h = L / 2 - r
        x, y = np.cos(a), np.sin(a)
        e = np.sign(x) * np.abs(x) ** .75 * h
        P = p + d * e[:, None] + v * (np.sign(y) * np.abs(y) ** .8 * h * larg * 1.25)[:, None]
        out.append(anel(P, r))
    return junta(*out)


def anel(P, r, n=10):
    """Tubo fechado pelos pontos P."""
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    k = unit(np.cross(P[0] - P.mean(0), P[len(P) // 4] - P.mean(0)))
    N = np.cross(T, k)
    q = np.arange(n) * 2 * math.pi / n
    r = np.broadcast_to(r, len(P))[:, None, None]
    V = P[:, None] + r * (N[:, None] * np.cos(q)[None, :, None] + k[None, None] * np.sin(q)[None, :, None])
    m = len(P)
    i, j = np.meshgrid(np.arange(m), np.arange(n), indexing="ij")
    a, b, d, e = i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j
    return V.reshape(-1, 3), np.concatenate([np.stack([a, b, d], -1).reshape(-1, 3), np.stack([a, d, e], -1).reshape(-1, 3)])


def algema(c, eixo, R, alto, esp, oval=1.0, ref=(1, 0, 0)):
    """Aro de ferro largo (grilhão) em volta de um osso, com duas orelhas de rebite."""
    d = unit(eixo)
    u = unit(np.asarray(ref, float) - d * (np.asarray(ref, float) @ d))
    v = np.cross(d, u)
    a = np.linspace(0, 2 * math.pi, 64, endpoint=False)
    perfil = [(0, -alto / 2), (esp, -alto / 2 * .96), (esp * 1.25, -alto * .30), (esp, -alto * .18), (esp, alto * .18), (esp * 1.25, alto * .30), (esp, alto / 2 * .96), (0, alto / 2)]
    V = np.array([[c + (u * math.cos(t) * oval + v * math.sin(t)) * (R + e) + d * h for e, h in perfil] for t in a])
    m, n = V.shape[:2]
    i, j = np.meshgrid(np.arange(m), np.arange(n), indexing="ij")
    p, q, s, w = i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j
    out = [(V.reshape(-1, 3), np.concatenate([np.stack([p, q, s], -1).reshape(-1, 3), np.stack([p, s, w], -1).reshape(-1, 3)]))]
    for t in (.35, math.pi + .35):
        k = u * math.cos(t) * oval + v * math.sin(t)
        o = c + k * (R + esp)
        out.append(tubo([o, o + k * esp * 2.4], [alto * .16, alto * .13], 10, .01))
    return junta(*out)


def raiz(a, b, r, sem, solto=.25, ramos=2, n=9):
    """Raiz torta de a até b, com ramos finos."""
    rg = FRAC(sem)
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    t = np.linspace(0, 1, 7)[:, None]
    P = a + (b - a) * t + rg.normal(0, L * solto * .35, (7, 3)) * np.sin(math.pi * t) + np.array([0, 0, -1]) * (L * solto * .3) * np.sin(math.pi * t)
    out = [tubo(P, [r, r * .85, r * .6, r * .15], n, r * .8)]
    for _ in range(ramos):
        i = rg.integers(2, 6)
        q = P[i] + unit(rg.normal(0, 1, 3) + (b - a) / L + [0, 0, -.6]) * L * rg.uniform(.18, .4)
        out.append(tubo([P[i], (P[i] + q) / 2 + rg.normal(0, L * .05, 3), q], [r * .5, r * .35, r * .08], 7, r * .6))
    return junta(*out)


def torrao(bolas, sem=0, vox=16):
    """Terra seca pegada ao osso: bolas (x, y, z, raio) fundidas e roídas."""
    B = np.asarray(bolas, float) * 1000

    def f(P):
        d = np.full(len(P), 500.0, np.float32)
        for x, y, z, r in B:
            d = C.smin(d, np.linalg.norm(P - C.v3((x, y, z)), axis=1) - r, r * .7)
        return d + 26 * C.ruido(P, 150, 3 + sem) + 14 * C.ruido(P, 60, 4 + sem) + 6 * C.ruido(P, 28, 5)
    lo, hi = (B[:, :3] - B[:, 3:4] * 1.4 - 60).min(0), (B[:, :3] + B[:, 3:4] * 1.4 + 60).max(0)
    V, F = C.maiores(*C.malhar(f, lo, hi, vox * max(1, S.GROSSO * .8)), .01)
    return V / 1000, F


def alma(c, r, sem=0, n=11):
    """Chama torta, de miolo cheio, com línguas finas que sobem: o que está preso na jaula."""
    rg = FRAC(sem)
    c, r = np.asarray(c, float), np.asarray(r, float)
    R = r * 1000

    def f(P):
        q = P - C.v3(c * 1000)
        z = np.clip(q[:, 2] / R[2], -1.4, 1.6)
        q = q + 34 * np.stack([C.ruido(P, (230, 230, 420), 11), C.ruido(P, (230, 230, 420), 12), 0 * z], 1)
        q[:, 0] -= 50 * np.sin(z * 2.6)
        q[:, 1] -= 40 * np.cos(z * 2.2)
        larg = .46 * np.sqrt(np.clip(1 - ((z + .35) / .75) ** 2, 0, 1)) * (z < -.35) + (z >= -.35) * .46 * np.clip(1 - (z + .35) / 1.55, 0, 1) ** 1.25
        return ((np.hypot(q[:, 0] / R[0], q[:, 1] / R[1]) - larg) * R.min() * .7 + 10 * C.ruido(P, 90, 13)).astype(np.float32)
    V, F = C.maiores(*C.malhar(f, (c - r * 1.5) * 1000, (c + r * 1.7) * 1000, 11), .02)
    out = [(V / 1000, F)]
    for k in range(n):
        a0, L = rg.uniform(0, 2 * math.pi), rg.uniform(.8, 1.35)
        t = np.linspace(0, 1, 14)
        raio = rg.uniform(.5, .95) * np.sin(math.pi * np.clip(t * .8 + .12, 0, 1)) ** .8
        a = a0 + t * rg.uniform(.8, 2.4)
        P = np.stack([np.cos(a) * raio * r[0], np.sin(a) * raio * r[1], (-.95 + 2 * L * t) * r[2]], 1) + rg.normal(0, .03 * r.min(), (14, 3))
        out.append(tubo(P + c, np.array([.004, .022, .034, .026, .016, .009, .003]) * r.min() * rg.uniform(.6, 1.2), 7, .012))
    return junta(*out)


# ==========================================================================
# Mortalha
# ==========================================================================
def colisor(capsulas, vox=28):
    """Corpo grosso (cápsulas a, b, raio, em m) para o pano assentar."""
    K = [(np.asarray(a, float) * 1000, np.asarray(b, float) * 1000, r * 1000) for a, b, r in capsulas]

    def f(P):
        d = np.full(len(P), 900.0, np.float32)
        for a, b, r in K:
            d = np.minimum(d, C.cap(P, a, b + 1e-3, r))
        return d
    T = np.array([p for a, b, r in K for p in (a - r, a + r, b - r, b + r)])
    V, F = C.malhar(f, T.min(0) - 90, T.max(0) + 90, vox)
    return V / 1000, F


def cair(P0, presos, col, quadros=70, chave="", massa=.35, dobra=.6, atrito=8, auto=True, vento=None, solta_em=None, gravidade=1.0):
    """Simula o pano (grade P0: m x n x 3, m) sobre o colisor. presos = máscara m x n. Devolve a grade caída."""
    P0 = np.asarray(P0, np.float32)
    m, n = P0.shape[:2]

    def conta():
        s = bpy.context.scene
        me = bpy.data.meshes.new("_pano")
        i, j = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing="ij")
        F = np.stack([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j], -1).reshape(-1, 4)
        me.from_pydata(P0.reshape(-1, 3).tolist(), [], F.tolist())
        o = bpy.data.objects.new("_pano", me)
        s.collection.objects.link(o)
        g = o.vertex_groups.new(name="preso")
        g.add([int(k) for k in np.flatnonzero(np.asarray(presos).ravel())], 1.0, "REPLACE")
        cm = bpy.data.meshes.new("_col")
        cm.from_pydata(col[0].tolist(), [], col[1].tolist())
        co = bpy.data.objects.new("_col", cm)
        s.collection.objects.link(co)
        cs = co.modifiers.new("c", "COLLISION")
        co.collision.thickness_outer, co.collision.cloth_friction = .012, atrito
        co.collision.use_culling = False
        md = o.modifiers.new("p", "CLOTH")
        st = md.settings
        st.quality, st.mass, st.air_damping = 7, massa, 1.2
        st.tension_stiffness = st.compression_stiffness = 18
        st.shear_stiffness, st.bending_stiffness = 6, dobra
        st.vertex_group_mass = "preso"
        st.effector_weights.gravity = gravidade
        cc = md.collision_settings
        cc.distance_min, cc.collision_quality = .012, 3
        cc.use_self_collision, cc.self_distance_min = auto, .010
        md.point_cache.frame_start, md.point_cache.frame_end = 1, quadros
        s.gravity = (0, 0, -9.81)
        if vento is not None:
            f = bpy.data.objects.new("_vento", None)
            s.collection.objects.link(f)
            f.field.type if f.field else None
            bpy.context.view_layer.objects.active = f
            bpy.ops.object.forcefield_toggle()
            f.field.type, f.field.strength, f.field.noise = "WIND", vento[1], 2.0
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
    h = hashlib.sha1(P0.tobytes() + np.asarray(presos).tobytes() + np.round(col[0], 3).tobytes()).hexdigest()[:12]
    return C.guardar("gig_pano", conta, h, quadros, massa, dobra, atrito, auto, str(vento), gravidade)[0]


def tecido(G, tela, vivo, esp=.012, fino=2):
    """Grade caída -> pano com avesso: refina, engrossa e leva `tela` (m), `vivo` (corte) e `beira`."""
    from scipy import ndimage as ndi
    m, n = G.shape[:2]
    M, N = (m - 1) * fino + 1, (n - 1) * fino + 1
    iy, ix = np.meshgrid(np.linspace(0, m - 1, M), np.linspace(0, n - 1, N), indexing="ij")
    amp = lambda Z, o=3: ndi.map_coordinates(np.asarray(Z, float), [iy, ix], order=o, mode="nearest")  # noqa: E731
    P = np.stack([amp(G[..., k]) for k in range(3)], -1)
    U = np.stack([amp(tela[..., k], 1) for k in range(2)] + [np.zeros((M, N))], -1)
    v = amp(vivo, 1)
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
    Nn = np.cross(du, dv)
    Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True) + 1e-9
    V = np.concatenate([(P + Nn * esp / 2).reshape(-1, 3), (P - Nn * esp / 2).reshape(-1, 3)])
    i, j = np.meshgrid(np.arange(M - 1), np.arange(N - 1), indexing="ij")
    a = np.stack([i * N + j, i * N + j + 1, (i + 1) * N + j + 1, (i + 1) * N + j], -1).reshape(-1, 4)
    ok = v.ravel()[a].max(1) > -.6                                       # tira o que já morreu
    a = a[ok]
    F = np.concatenate([a, a[:, ::-1] + M * N])
    at = dict(tela=np.concatenate([U.reshape(-1, 3)] * 2), vivo=np.concatenate([v.ravel()] * 2), beira=np.clip(1.15 - np.concatenate([v.ravel()] * 2) * 1.6, 0, 1))
    return V, F, at


def barra(u, sem, fundo=.35, dentes=9, rasgos=4, larg=.012):
    """Beira de baixo rasgada: quanto falta (0 a fundo) em cada u de 0 a 1."""
    rg = FRAC(sem)
    x = np.linspace(0, 1, dentes)
    f = np.interp(u, x, rg.uniform(0, 1, dentes)) * .6 + np.interp(u, np.linspace(0, 1, dentes * 4), rg.uniform(0, 1, dentes * 4)) * .4
    f = f * fundo
    for c in rg.uniform(.08, .92, rasgos):
        f = np.maximum(f, fundo * rg.uniform(1.1, 2.2) * np.clip(1 - np.abs(u - c) / (larg * rg.uniform(.8, 1.8)), 0, 1))
    return f
