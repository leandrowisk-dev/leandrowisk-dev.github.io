"""Ferramentas comuns às três propostas da Bruxa do Fogo: superfície do corpo, peças por campo, figura e pano simulado.

As peças nascem em mm no descanso (T-pose) e vão ao lugar com os pesos do corpo (justas) ou presas a um osso (rijas).
"""
import hashlib
import inspect
import math
import time

import numpy as np
from scipy import ndimage as ndi

import corpo_b as B  # põe os caminhos
import campo as C
from campo import cap, curva, el, gauss, haste, liso, ruido, smax, smin, v3  # noqa: F401
from cavalo import unit
from corpo import A3, giro  # noqa: F401
from forja import Carta, Placa, Pontos, chapa, domo, forjar, forma, junta, rebite, revolto, rret, tubo  # noqa: F401

MODULOS = ("base", "roupa", "fole", "fogo", "cabelo", "corpo_b", "comum", "proposta_1", "proposta_2", "proposta_3", "proposta_3b")


def _fontes(fn, visto=None):
    visto = set() if visto is None else visto
    out = [inspect.getsource(fn)]

    def nomes(co):
        yield from co.co_names
        for k in co.co_consts:
            if inspect.iscode(k):
                yield from nomes(k)
    for n in sorted(set(nomes(fn.__code__))):
        v = fn.__globals__.get(n)
        if v is None or n in visto:
            continue
        if n.isupper() and isinstance(v, (list, tuple, dict, float, int)):
            visto.add(n)
            out.append((n, repr(v)))
        elif inspect.isfunction(v) and v.__module__ in MODULOS:
            visto.add(n)
            out.append(_fontes(getattr(v, "crua", v), visto))
    return out


def guarda(fn):
    """Guarda em disco (se houver pasta de cache) o resultado de uma função que devolve matrizes."""
    def faz(*a, **k):
        return C.guardar("bru_" + fn.__name__, lambda: fn(*a, **k), _fontes(fn), a, sorted(k.items()))
    faz.__name__, faz.crua, faz.__module__ = fn.__name__, fn, fn.__module__
    return faz


def peca(fn):
    """A função devolve (f, quina, lo, hi[, vox])."""
    def faz(*a, **k):
        def conta():
            r = fn(*a, **k)
            return forjar(*r[:4], r[4] if len(r) > 4 else 2.2)
        return Placa(*C.guardar("bru_" + fn.__name__, conta, _fontes(fn), a, sorted(k.items()), repr(B.MULHER)))
    faz.__name__, faz.crua, faz.__module__ = fn.__name__, fn, fn.__module__
    return faz


# --------------------------------------------------------------------------
# O corpo como campo
# --------------------------------------------------------------------------
def _grade_corpo(fecha, vox=5.0):
    """Distância ao corpo em descanso (mm), com as covas mais estreitas do que `fecha` tapadas: é onde a roupa assenta."""
    def conta():
        from scipy.spatial import cKDTree
        V0, F, _, _, _, _, _, mi = B.descanso()
        F = F[mi == 0]
        V = V0 * 1000
        a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
        n = unit(np.cross(b - a, c - a))
        P = np.concatenate([a, b, c, (a + b + c) / 3, (a + b) / 2, (b + c) / 2, (a + c) / 2])
        N = np.concatenate([n] * 7)
        t = cKDTree(P)
        lo, hi = np.array([-460, -260, -12.]), np.array([460, 200, 1760.])
        nn = ((hi - lo) / vox).astype(int) + 1
        G = np.stack(np.meshgrid(*[lo[i] + vox * np.arange(nn[i]) for i in range(3)], indexing="ij"), -1).reshape(-1, 3)
        d, i = t.query(G, k=6, workers=C.FIOS)
        s = np.sign(((G[:, None] - P[i]) * N[i]).sum(-1).sum(1))
        D = (d[:, 0] * s).reshape(nn)
        if fecha:
            fora = ndi.distance_transform_edt(D > fecha) * vox           # quanto falta, do lado de dentro, até sair da casca inchada
            fora = np.where(D > fecha, 0, ndi.distance_transform_edt(D <= fecha) * vox)
            E = fecha - fora
            D = np.minimum(D, np.where(D < fecha, E, D))
            D = ndi.gaussian_filter(D, 9 / vox)
        return D.astype(np.float32), lo, np.array([vox])
    return C.guardar("bru_grade", conta, repr(B.MULHER), repr(B.ROSTO) if fecha == 14 else "", fecha, vox, 4)


class Pele:
    """h = distância à superfície do corpo (alisada); a, b = altura e lado, para escrever recortes."""

    def __init__(s, fecha=60):
        s.D, s.lo, v = _grade_corpo(fecha)
        s.v = float(v[0])

    def h(s, P):
        return ndi.map_coordinates(s.D, ((P - s.lo) / s.v).T, order=1, mode="nearest").astype(np.float32)

    def __call__(s, P):
        return Pontos(P, s.h(P), P[:, 2], P[:, 0])

    def assenta(s, p, alto=0.0, voltas=12):
        """Leva pontos para a altura pedida sobre a superfície."""
        p = np.atleast_2d(np.asarray(p, np.float32)).copy()
        for _ in range(voltas):
            g = np.stack([s.h(p + v3(e)) - s.h(p - v3(e)) for e in np.eye(3) * 4], 1) / 8
            p -= ((s.h(p) - alto)[:, None] * g / np.maximum((g * g).sum(1, keepdims=True), .2)).astype(np.float32)
        return p.astype(float), unit(g)

    def anel(s, z, n, alto, cx=0.0, cy=-22.0):
        """n pontos à volta do corpo na altura z (mm), a `alto` da superfície; começa atrás e roda para a esquerda dela."""
        q = np.arange(n) * 2 * math.pi / n
        d = np.stack([np.sin(q), np.cos(q), 0 * q], 1)
        r = np.linspace(20, 330, 200)
        P = v3((cx, cy, z)) + d[:, None] * r[None, :, None]
        h = s.h(P.reshape(-1, 3).astype(np.float32)).reshape(n, -1)
        k = np.argmax(h > alto, 1)
        h0, h1 = h[np.arange(n), k - 1], h[np.arange(n), k]
        R = r[k - 1] + (alto - h0) / (h1 - h0 + 1e-9) * (r[1] - r[0])
        return (cx, cy, z) + d * R[:, None], d


# --------------------------------------------------------------------------
# Figura
# --------------------------------------------------------------------------
class Figura:
    def __init__(s, pose):
        s.pose, s.grupos, s.panos, s.luzes, s.colide = pose, {}, [], [], []
        s.rg = np.random.default_rng(3)

    def justa(s, p, mat, tom=None, colide=True, **extra):
        """Peça que acompanha o corpo: pesos da pele."""
        V, N = s.pose.veste(p.V / 1000., p.N.astype(float))
        s._junta(V, N, p, mat, tom, colide, extra)
        return V

    def presa(s, p, mat, osso, tom=None, colide=True, **extra):
        R, t, h = s.pose.quadro(osso)
        V = (p.V / 1000. - h) @ R.T + t
        s._junta(V, p.N @ R.T, p, mat, tom, colide, extra)
        return V

    def solta(s, p, mat, tom=None, colide=False, **extra):
        """Peça já desenhada no mundo, em mm."""
        s._junta(p.V / 1000., p.N, p, mat, tom, colide, extra)

    def leva(s, osso, x):
        """Ponto(s) em descanso (mm) -> mundo (mm)."""
        R, t, h = s.pose.quadro(osso)
        return ((np.asarray(x, float) / 1000 - h) @ R.T + t) * 1000

    def _junta(s, V, N, p, mat, tom, colide, extra):
        at = dict(quina=p.quina, dentro=p.dentro, loc=p.V / 1000 + s.rg.uniform(-9, 9, 3), tom=np.full(len(V), s.rg.uniform(0, 1) if tom is None else tom))
        at.update(extra)
        s.grupos.setdefault(mat, []).append((V, N, p.F, at))
        if colide:
            s.colide.append(V)

    def monta(s, Z):
        for mat, l in s.grupos.items():
            n = np.r_[0, np.cumsum([len(g[0]) for g in l])]
            ch = sorted({k for g in l for k in g[3]})
            at = {k: np.concatenate([np.asarray(g[3].get(k, np.zeros(len(g[0]))), float) for g in l]) for k in ch}
            o = Z.malha("fig_" + mat, np.vstack([g[0] for g in l]), np.vstack([g[2] + k for g, k in zip(l, n)]), mat, at)
            o.data.normals_split_custom_set_from_vertices(unit(np.vstack([g[1] for g in l])).tolist())
        for nome, V, F, mat, at, sub in s.panos:
            o = Z.malha("fig_" + nome, V, F, mat, at)
            if sub:
                m = o.modifiers.new("s", "SUBSURF")
                m.levels = m.render_levels = sub
        for p, w, r, cor in s.luzes:
            Z.luz("POINT", p, None, w, r, Z.lin(cor), "luz_fogo")


# --------------------------------------------------------------------------
# Pano: malha qualquer, com alvos que se movem
# --------------------------------------------------------------------------
def grelha(m, n, volta):
    i, j = np.meshgrid(np.arange(m - 1), np.arange(n if volta else n - 1), indexing="ij")
    k = (j + 1) % n
    return np.stack([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j], -1).reshape(-1, 4)


def simula(P0, volta, presos, alvo, col, anda=30, quadros=90, massa=.4, dobra=1.4, tensao=18, atrito=8, folga=.004, vento=None, ar=1.2, auto=True, molas=0.0):
    """Grade P0 (m x n x 3, m); `presos` (m x n, 0 a 1) seguem até `alvo` nos primeiros `anda` quadros; col = (V, F) triângulos."""
    import bpy
    P0, alvo = np.asarray(P0, np.float32), np.asarray(alvo, np.float32)
    m, n = P0.shape[:2]

    def conta():
        s = bpy.context.scene
        me = bpy.data.meshes.new("_pano")
        me.from_pydata(P0.reshape(-1, 3).tolist(), [], grelha(m, n, volta).tolist())
        o = bpy.data.objects.new("_pano", me)
        s.collection.objects.link(o)
        g = o.vertex_groups.new(name="preso")
        w = np.asarray(presos, float).ravel()
        for k in np.flatnonzero(w):
            g.add([int(k)], float(w[k]), "REPLACE")
        o.shape_key_add(name="a")
        kb = o.shape_key_add(name="b")
        kb.data.foreach_set("co", alvo.reshape(-1))
        kb.value = 0
        kb.keyframe_insert("value", frame=1)
        kb.value = 1
        kb.keyframe_insert("value", frame=1 + anda)
        cm = bpy.data.meshes.new("_col")
        cm.from_pydata(np.asarray(col[0]).tolist(), [], np.asarray(col[1]).tolist())
        co = bpy.data.objects.new("_col", cm)
        s.collection.objects.link(co)
        co.modifiers.new("c", "COLLISION")
        co.collision.thickness_outer, co.collision.cloth_friction, co.collision.use_culling = folga, atrito, False
        md = o.modifiers.new("p", "CLOTH")
        st = md.settings
        st.quality, st.mass, st.air_damping = 7, massa, ar
        st.tension_stiffness = st.compression_stiffness = tensao
        st.shear_stiffness, st.bending_stiffness = tensao / 3, dobra
        st.vertex_group_mass, st.pin_stiffness = "preso", 1.0
        cc = md.collision_settings
        cc.distance_min, cc.collision_quality = folga, 3
        cc.use_self_collision, cc.self_distance_min = auto, .0025
        md.point_cache.frame_start, md.point_cache.frame_end = 1, quadros
        s.gravity = (0, 0, -9.81)
        if vento is not None:
            f = bpy.data.objects.new("_vento", None)
            s.collection.objects.link(f)
            bpy.context.view_layer.objects.active = f
            bpy.ops.object.forcefield_toggle()
            f.field.type, f.field.strength, f.field.noise = "WIND", vento[1], 1.2
            f.rotation_euler = __import__("mathutils").Vector(vento[0]).to_track_quat("Z", "Y").to_euler()
        s.frame_start, s.frame_end = 1, quadros
        t0 = time.time()
        for q in range(1, quadros + 1):
            s.frame_set(q)
            if q % 30 == 0:
                print("[pano]", q, round(time.time() - t0), flush=True)
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        R = np.empty(len(e.data.vertices) * 3, np.float32)
        e.data.vertices.foreach_get("co", R)
        for x in [q for q in bpy.data.objects if q.name.split(".")[0] in ("_pano", "_col", "_vento")]:
            bpy.data.objects.remove(x, do_unlink=True)
        s.frame_set(1)
        return (R.reshape(m, n, 3),)
    h = hashlib.sha1(np.round(P0, 4).tobytes() + np.round(alvo, 4).tobytes() + np.asarray(presos, np.float32).tobytes() + np.round(np.asarray(col[0], float), 3).tobytes()).hexdigest()[:12]
    return C.guardar("bru_queda", conta, h, volta, anda, quadros, massa, dobra, tensao, atrito, folga, str(vento), ar, auto)[0]


def espessa(G, volta, tela, vivo, esp=.0045, fino=3, alisa=.8, **canais):
    """Grade caída -> lã com avesso, espessura e parede na barra. tela (m x n x 2, m), vivo (m x n, m até a beira; negativo = fora)."""
    m, n = G.shape[:2]
    modo = ("nearest", "wrap" if volta else "nearest")
    f = lambda X, o=3: _amplia(X, volta, fino, o)  # noqa: E731
    if alisa:
        G = np.stack([ndi.gaussian_filter(G[..., k], alisa, mode=modo) for k in range(3)], -1)
    P = np.stack([f(G[..., k]) for k in range(3)], -1)
    U = np.stack([f(tela[..., 0], 1), f(tela[..., 1], 1), 0 * P[..., 0]], -1)
    if volta:                                                             # a volta fecha: o U não pode recuar na última coluna
        e = tela[:, 1:2, 0] - tela[:, 0:1, 0]
        c = np.arange(n * fino) / fino
        U[..., 0] = _amplia(np.repeat(tela[:, :1, 0], 2, 1), False, fino, 1)[:, :1] + c[None] * _amplia(np.repeat(e, 2, 1), False, fino, 1)[:, :1]
    M, N = P.shape[:2]
    if volta:
        du = np.roll(P, -1, 1) - np.roll(P, 1, 1)
    else:
        du = np.gradient(P, axis=1)
    Nn = unit(np.cross(du, np.gradient(P, axis=0)))
    # crista (+) e vale (-): quanto o pano sobressai da sua própria média, para gastar umas e escurecer outros
    S_ = np.stack([ndi.gaussian_filter(P[..., k], 5 * fino / 3, mode=modo) for k in range(3)], -1)
    cri = np.clip(((P - S_) * Nn).sum(-1) / .0035, -1, 1)
    d = f(vivo, 1)
    e = esp * (.6 + .4 * np.clip(d / .010, 0, 1))[..., None]
    V = np.concatenate([(P + Nn * e / 2).reshape(-1, 3), (P - Nn * e / 2).reshape(-1, 3)])
    a = grelha(M, N, volta)
    a = a[d.ravel()[a].max(1) > -.010]
    K = M * N
    ed = np.concatenate([a[:, [0, 1]], a[:, [1, 2]], a[:, [2, 3]], a[:, [3, 0]]])
    ch = np.sort(ed, 1)
    _, inv, cnt = np.unique(ch[:, 0].astype(np.int64) * K + ch[:, 1], return_inverse=True, return_counts=True)
    b = ed[cnt[inv] == 1]
    F = np.concatenate([a, a[:, ::-1] + K, np.stack([b[:, 1], b[:, 0], b[:, 0] + K, b[:, 1] + K], 1)])
    at = dict(tela=np.concatenate([U.reshape(-1, 3)] * 2), vivo=np.concatenate([np.clip(d.ravel() / .010, -2, 3)] * 2), beira=np.concatenate([np.clip(1 - d.ravel() / .014, 0, 1)] * 2),
              avesso=np.r_[np.zeros(K), np.ones(K)])
    at['crista'] = np.concatenate([cri.ravel()] * 2)
    for k, x in canais.items():
        at[k] = np.concatenate([f(x, 1).ravel()] * 2)
    return V, F, at


def _amplia(X, volta, fino, o):
    m, n = X.shape
    if volta:
        X = np.concatenate([X[:, -4:], X, X[:, :4]], 1)
        jx = 4 + np.arange(n * fino) / fino
    else:
        jx = np.linspace(0, n - 1, (n - 1) * fino + 1)
    iy, ix = np.meshgrid(np.linspace(0, m - 1, (m - 1) * fino + 1), jx, indexing="ij")
    return ndi.map_coordinates(np.asarray(X, float), [iy, ix], order=o, mode="nearest")
