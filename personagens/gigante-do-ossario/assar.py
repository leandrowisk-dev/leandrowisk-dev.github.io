"""UV e mapas provisórios: cada texel da malha limpa procura o seu ponto na peça pesada e leva de lá a normal e os atributos; a cor sai dos
mesmos materiais do desenho (`conceitos/cena.py`), avaliados no plano do atlas. Tudo por código: nenhuma textura vem de fora."""
from __future__ import annotations

import math
import pathlib
import tempfile

import bpy
import numpy as np
from mathutils import Vector

import forma as FO
import limpa as LI

# partes do atlas (%), do design; as peças dos dois lados que se espelham contam uma vez
PARTES = {"cranio": 20, "queixo_e_dentes": 0, "punhos": 18, "costelas": 14, "crista": 7.5, "vertebras": 4.5, "chifres": 8, "umeros": 4, "radios_e_cubitos": 4, "femures": 2, "tibias_fibulas_patelas": 3, "pes": 3,
          "omoplatas": 6, "bacia": 2, "argola_e_corrente": 1.2, "corda": 1.6, "mortalha": 2.2, "terra_e_raizes": .7, "olhos": .25}


def un(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def _area2(U):
    a, b = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]
    return np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum() / 2


def _area3(V, F):
    return np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1).sum() / 2


def _rotulos(p):
    """Reparte as faces por poucas direcções (duas metades nos ossos compridos; seis lados no crânio), sem ilhas miúdas."""
    V, F = p.V, p.F
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    ar = np.linalg.norm(n, axis=1)
    n = n / (ar[:, None] + 1e-15)
    c = V[F].mean(1)
    c = c - (c * ar[:, None]).sum(0) / ar.sum()
    w, E = np.linalg.eigh((c * ar[:, None]).T @ c)             # E[:, 0] = a direcção mais fina da peça
    if p.grupo in ("cranio", "queixo_e_dentes"):
        D = np.vstack([FO.R_CRANIO.T, -FO.R_CRANIO.T])
    elif p.grupo in ("bacia", "vertebras"):
        D = np.vstack([E[:, 0], -E[:, 0], E[:, 1], -E[:, 1]])
    else:
        D = np.vstack([E[:, 0], -E[:, 0]])
    m = len(F)
    e = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
    fa = np.tile(np.arange(m), 3)
    o = np.lexsort(e.T)
    e, fa = e[o], fa[o]
    q = np.where((e[1:] == e[:-1]).all(1))[0]
    A_, B_ = fa[q], fa[q + 1]
    L = np.linalg.norm(V[e[q, 0]] - V[e[q, 1]], axis=1)
    viz = [[] for _ in range(m)]
    for i, j, l in zip(A_, B_, L):
        viz[i].append((j, l))
        viz[j].append((i, l))
    custo = (1 - n @ D.T) * ar[:, None]
    esc = math.sqrt(ar.mean()) * 1.1
    r = custo.argmin(1)
    for _ in range(12):
        ant = r.copy()
        for i in range(m):
            k = custo[i].copy()
            for j, l in viz[i]:
                k += esc * l * (np.arange(len(D)) != r[j])
            r[i] = k.argmin()
        if (ant == r).all():
            break
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    while True:                                               # pedaços pequenos passam para o vizinho com mais beira
        s_ = r[A_] == r[B_]
        _, k = connected_components(coo_matrix((np.ones(s_.sum()), (A_[s_], B_[s_])), (m, m)), directed=False)
        a = np.bincount(k, ar)
        lim = {"cranio": .012, "queixo_e_dentes": .03, "bacia": .05, "vertebras": .08}.get(p.grupo, .12) * ar.sum()
        ordem = [i for i in np.argsort(a) if a[i] < lim]
        for i in ordem:
            q = (k[A_] == i) != (k[B_] == i)
            if q.any():
                z = np.where(k[A_[q]] == i, k[B_[q]], k[A_[q]])
                r[k == i] = r[np.where(k == np.bincount(z, L[q]).argmax())[0][0]]
                break
        else:
            return k


def _parte(p, r, i):
    """Divide a ilha i em duas, pelas normais e pela posição."""
    q = np.where(r == i)[0]
    F = p.F[q]
    n = np.cross(p.V[F[:, 1]] - p.V[F[:, 0]], p.V[F[:, 2]] - p.V[F[:, 0]])
    n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-15)
    c = p.V[F].mean(1)
    X = np.c_[n, (c - c.mean(0)) / (np.ptp(c, axis=0).max() + 1e-9) * 1.6]
    d = np.linalg.eigh(np.cov(X.T))[1][:, -1]
    t = (X - X.mean(0)) @ d > 0
    novo = r.copy()
    novo[q[t]] = r.max() + 1
    # cada bocado ligado é uma ilha
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    m = len(p.F)
    e = np.sort(np.vstack([p.F[:, [0, 1]], p.F[:, [1, 2]], p.F[:, [2, 0]]]), 1)
    fa = np.tile(np.arange(m), 3)
    o = np.lexsort(e.T)
    e, fa = e[o], fa[o]
    k = np.where((e[1:] == e[:-1]).all(1))[0]
    A_, B_ = fa[k], fa[k + 1]
    s_ = novo[A_] == novo[B_]
    return connected_components(coo_matrix((np.ones(s_.sum()), (A_[s_], B_[s_])), (m, m)), directed=False)[1]


def _abre(unicas):
    """UV por canto em metros (n, 3, 2) de cada peça; as ilhas ficam afastadas umas das outras. A ilha que sai dobrada ou esmagada é partida e volta a abrir-se."""
    Q = [p for p in unicas if not isinstance(p.uv, np.ndarray)]
    for p in Q:
        p.rot = _rotulos(p)
        p.uvm = np.zeros((len(p.F), 3, 2))
    falta = Q
    for volta in range(5):
        _abre_uma(falta)
        maus = []
        for p in falta:
            a3 = np.linalg.norm(np.cross(p.V[p.F[:, 1]] - p.V[p.F[:, 0]], p.V[p.F[:, 2]] - p.V[p.F[:, 0]]), axis=1)
            x, y = p.uvm[:, 1] - p.uvm[:, 0], p.uvm[:, 2] - p.uvm[:, 0]
            s = x[:, 0] * y[:, 1] - x[:, 1] * y[:, 0]
            novo, mau = p.rot, False
            for i in range(p.rot.max() + 1):
                q = p.rot == i
                w = np.abs(s[q])
                r = np.sqrt(w / (a3[q] + 1e-15))
                vir = min(w[s[q] > 0].sum(), w[s[q] < 0].sum()) / max(w.sum(), 1e-15)
                esm = a3[q][(r < .30) | (r > 2.6)].sum() / a3[q].sum()
                if q.sum() > 3 and (vir > .012 or esm > .06 or not np.isfinite(r).all() or w.sum() < 1e-12):
                    novo = _parte(p, np.where(p.rot == i, novo.max() + 1, novo), novo.max() + 1)
                    mau = True
                    break
            if mau and volta < 4:
                p.rot = novo
                maus.append(p)
        falta = maus
        if not falta:
            break
    for p in Q:
        p.ilhas = int(p.rot.max() + 1)
    for p in unicas:
        if isinstance(p.uv, np.ndarray):
            p.uvm = p.uv[p.F].astype(float)


def _abre_uma(Q):
    V, F = LI.junta(*[(p.V, p.F) for p in Q])
    d = np.cumsum([0] + [p.rot.max() + 1 for p in Q])
    il = np.concatenate([p.rot + a for p, a in zip(Q, d)])
    me = bpy.data.meshes.new("_uv")
    me.from_pydata(V.tolist(), [], F.tolist())
    ob = bpy.data.objects.new("_uv", me)
    bpy.context.scene.collection.objects.link(ob)
    me.uv_layers.new(name="UVMap")
    fa = {}
    for k, f in zip(il.tolist(), F.tolist()):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            fa.setdefault((min(f[a], f[b]), max(f[a], f[b])), set()).add(k)
    for e in me.edges:
        e.use_seam = len(fa.get(tuple(sorted(e.vertices)), ())) > 1
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", margin=0, iterations=60, fill_holes=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    f = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", f)
    bpy.data.objects.remove(ob, do_unlink=True)
    U = np.nan_to_num(f.reshape(-1, 3, 2).astype(float))
    a = 0
    for p in Q:
        u = U[a:a + len(p.F)].copy()
        a += len(p.F)
        r = p.rot
        for i in range(r.max() + 1):
            q = r == i
            if _area2(u[q]) < 1e-14:                          # o Blender não a abriu: planta na direcção média
                g = p.F[q]
                nn = un(np.cross(p.V[g[:, 1]] - p.V[g[:, 0]], p.V[g[:, 2]] - p.V[g[:, 0]]).sum(0) + [1e-9, 0, 0])
                x_ = un(np.cross(nn, [.3, .9, .2]))
                u[q] = np.stack([p.V[g] @ x_, p.V[g] @ np.cross(nn, x_)], -1)
            z, X = u[q] - u[q].reshape(-1, 2).min(0), p.V[p.F[q]].reshape(-1, 3)
            e = math.sqrt(_area3(p.V, p.F[q]) / max(_area2(z), 1e-18))
            e = min(e, 2.0 * np.linalg.norm(np.ptp(X, axis=0)) / max(np.linalg.norm(z.reshape(-1, 2).max(0)), 1e-12))      # uma lasca sem área não pode esticar até encher o quadro
            u[q] = z * e + [i * 9.0, 0]
        p.uvm = u


def desdobrar(Q, px, margem=1.5):
    """Põe `p.UV` (n, 3, 2) de 0 a 1 em cada peça. Devolve px por metro médio por grupo."""
    unicas = [p for p in Q if p.par is None]
    area = {}
    for p in unicas:
        area[p.grupo] = area.get(p.grupo, 0) + _area3(p.V, p.F)
    area["cranio"] += area.pop("queixo_e_dentes")
    dens = {g: math.sqrt(PARTES[g] / a) for g, a in area.items()}
    dens["queixo_e_dentes"] = dens["cranio"] * .85
    dens["cranio"] *= 1.06
    _abre(unicas)
    U, F, V, n = [], [], [], 0
    for k, p in enumerate(unicas):
        u = p.uvm * dens[p.grupo]
        U.append(u + [0, k * 200.0])
        F.append(p.F + n)
        V.append(p.V)
        n += len(p.V)
    me = bpy.data.meshes.new("_uv")
    me.from_pydata(np.vstack(V).tolist(), [], np.vstack(F).tolist())
    ob = bpy.data.objects.new("_uv", me)
    bpy.context.scene.collection.objects.link(ob)
    U = np.vstack(U)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", U.astype(np.float32).ravel())
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=margem / px, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    f = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", f)
    bpy.data.objects.remove(ob, do_unlink=True)
    f = f.reshape(-1, 3, 2).astype(float)
    a, ppm, da = 0, {}, {}
    for p in unicas:
        p.UV = f[a:a + len(p.F)]
        a += len(p.F)
        ppm.setdefault(p.grupo, []).append((_area2(p.UV) * px * px, _area3(p.V, p.F)))
        da[p.nome] = p
    for p in Q:
        if p.par:
            p.UV = da[p.par].UV[:, ::-1]
    return {g: round(math.sqrt(sum(x for x, _ in v) / sum(y for _, y in v))) for g, v in ppm.items()}


def raster(U, px):
    """Por texel: triângulo e baricêntricas. U = (n, 3, 2) de 0 a 1."""
    dono, B = np.full((px, px), -1, np.int32), np.zeros((px, px, 3), np.float32)
    dup = 0
    for k, (a, b, c) in enumerate(U * px):
        x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)).astype(int), px)
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9 or not X.size:
            continue
        w1 = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / d
        w2 = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / d
        w0 = 1 - w1 - w2
        ok = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        iy, ix = Y[ok].astype(int), X[ok].astype(int)
        dentro = (w0[ok] > .02) & (w1[ok] > .02) & (w2[ok] > .02)
        dup += int(((dono[iy, ix] >= 0) & dentro).sum())
        dono[iy, ix] = k
        B[iy, ix] = np.stack([w0[ok], w1[ok], w2[ok]], -1)
    return dono, B, dup


def procura(V, F, P, N, alto, d):
    """Para cada ponto P (normal N) da limpa: face da pesada e baricêntricas. Raio para fora e para dentro; vence o mais perto que olhe para o mesmo lado."""
    T = LI.arvore(V, F)
    nf = un(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]))
    k, X = np.zeros(len(P), int), np.zeros((len(P), 3))
    cast, near = T.ray_cast, T.find_nearest
    for i, (p, n) in enumerate(zip(P.tolist(), N.tolist())):
        o, v = Vector(p), Vector(n)
        a = cast(o - v * .0015, v, d)
        b = cast(o + v * .0015, -v, d)
        bom = None
        for h in (a, b):
            if h[0] is not None and h[1].dot(v) > .15 and (bom is None or h[3] < bom[3]):
                bom = h
        if bom is None:
            bom = near(o)
        k[i], X[i] = bom[2], bom[0]
    del nf
    return k, np.clip(LI._bari(X, *(V[F[k, j]] for j in range(3))), 0, 1), X


# ==========================================================================
# Materiais do desenho avaliados no atlas
# ==========================================================================
def _imagem(nome, X):
    px = X.shape[0]
    im = bpy.data.images.new(nome, px, px, alpha=False, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    if X.ndim == 2:
        X = np.repeat(X[..., None], 3, -1)
    im.pixels.foreach_set(np.concatenate([X, np.ones((px, px, 1))], -1).astype(np.float32).ravel())
    im.update()
    return im


class Quadro:
    """Um plano com a UV do atlas, visto de cima, um raio por texel."""

    def __init__(s, campos, px):
        import cena as Z
        s.Z, s.px = Z, px
        Z.limpar()
        me = bpy.data.meshes.new("_q")
        me.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)])
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
        s.ob = bpy.data.objects.new("_q", me)
        bpy.context.scene.collection.objects.link(s.ob)
        c = bpy.data.cameras.new("_c")
        c.type, c.ortho_scale = "ORTHO", 1.0
        o = bpy.data.objects.new("_c", c)
        o.location = (.5, .5, 1)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.scene.camera = o
        s.im = {k: _imagem("_" + k, v) for k, v in campos.items()}
        r = bpy.context.scene.render
        r.engine, r.resolution_x, r.resolution_y, r.resolution_percentage = "CYCLES", px, px, 100
        r.threads_mode, r.threads = "FIXED", 3
        y = bpy.context.scene.cycles
        y.device, y.samples, y.use_adaptive_sampling, y.use_denoising, y.pixel_filter_type = "CPU", 1, False, False, "BOX"
        r.filter_size = y.filter_width = .01
        r.image_settings.file_format, r.image_settings.color_depth = "OPEN_EXR", "32"

    def tira(s, mat, saida):
        """saida = nome da entrada do Principled ("Base Color", "Roughness", "Metallic") ou "altura" (a do nó Bump). Devolve (px, px, 3)."""
        t = mat.node_tree
        L = t.links
        mapa = {"loc": "loc", "cav": "cav", "dente": "dente", "tom": "tom", "tela": "tela", "beira": "beira"}
        if not mat.get("_atlas"):
            for n in list(t.nodes):
                alvo = {"ATTRIBUTE": lambda: mapa[n.attribute_name], "NEW_GEOMETRY": lambda: "pos", "AMBIENT_OCCLUSION": lambda: "ao"}.get(n.type)
                if alvo is None or (n.type == "ATTRIBUTE" and n.attribute_name not in mapa):
                    continue
                x = t.nodes.new("ShaderNodeTexImage")
                x.image, x.interpolation = s.im[alvo()], "Closest"
                for so in n.outputs:
                    for l in list(so.links):
                        L.new(x.outputs[0], l.to_socket)
            mat["_atlas"] = 1
            mat["_e"] = t.nodes.new("ShaderNodeEmission").name
        e, sai = t.nodes[mat["_e"]], next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
        p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
        so = next(n for n in t.nodes if n.type == "BUMP").inputs["Height"] if saida == "altura" else p.inputs[saida]
        for l in list(e.inputs[0].links):
            L.remove(l)
        if so.is_linked:
            L.new(so.links[0].from_socket, e.inputs[0])
        else:
            v = so.default_value
            e.inputs[0].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1)
        L.new(e.outputs[0], sai.inputs["Surface"])
        s.ob.data.materials.clear()
        s.ob.data.materials.append(mat)
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / "a.exr"
            bpy.context.scene.render.filepath = str(f)
            bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(str(f))
            im.colorspace_settings.name = "Non-Color"
            a = np.empty(len(im.pixels), np.float32)
            im.pixels.foreach_get(a)
            bpy.data.images.remove(im)
        return a.reshape(s.px, s.px, -1)[..., :3].astype(float)


# ==========================================================================
# Oclusão e luz derramada, no próprio modelo
# ==========================================================================
def _cena_de(Q):
    """Malha das peças únicas (com UV) e, à parte, as espelhadas, só para taparem luz."""
    import cena as Z
    Z.limpar()
    obs = []
    for quem in (lambda p: p.par is None, lambda p: p.par is not None):
        G = [p for p in Q if quem(p)]
        V, F = LI.junta(*[(p.V, p.F) for p in G])
        o = Z.malha("_a", V, F, None)
        o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", np.vstack([p.UV for p in G]).astype(np.float32).ravel())
        obs.append(o)
    return obs


def luzes_do_modelo(Q, info, px, am):
    """(ao, verde): oclusão a 0,30 m e a luz dos olhos que chega a cada texel."""
    import cena as Z
    o, _ = _cena_de(Q)
    m = bpy.data.materials.new("_b")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1, 1, 1, 1)
    for x in bpy.data.objects:
        x.data.materials.append(m)
    im = bpy.data.images.new("_ao", px, px, alpha=False, float_buffer=True)
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = im
    m.node_tree.nodes.active = t
    s = bpy.context.scene
    s.render.engine, s.cycles.device, s.cycles.samples = "CYCLES", "CPU", am
    s.render.threads_mode, s.render.threads = "FIXED", 3
    s.world = bpy.data.worlds.new("_w")
    s.world.light_settings.distance = .30
    s.render.bake.margin = 0
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    out = []

    def le():
        a = np.empty(px * px * 4, np.float32)
        im.pixels.foreach_get(a)
        return a.reshape(px, px, 4)[..., 0].astype(float)
    bpy.ops.object.bake(type="AO", use_clear=True)
    out.append(le())
    for l in (1, -1):
        f = np.array([l, 1, 1])
        Z.luz("POINT", (info.olho + info.olhar * .075) * f, None, .5, .03, (1, 1, 1), "l")
    Z.luz("POINT", FO.G.solta(FO.R_CRANIO, FO.CRANIO, FO.S_CRANIO, (0, 60, -60)), None, 26, .10, (1, 1, 1), "l")
    s.cycles.samples = max(8, am // 2)
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT"}, use_clear=True)
    out.append(le())
    return out


# ==========================================================================
# Tudo junto
# ==========================================================================
def mapas(Q, pecas, info, TSN, px, am=48, conta=print):
    """Cor, normal, ORM e emissão (px, px, 3), lineares. TSN = tangente, sinal e normal por canto, por peça única."""
    from scipy import ndimage as ndi
    import cena as Z
    import campo as C
    unicas = [p for p in Q if p.par is None]
    D = {p.nome: p for p in pecas}
    U = np.vstack([p.UV for p in unicas])
    qual = np.concatenate([np.full(len(p.F), i) for i, p in enumerate(unicas)])
    inic = np.cumsum([0] + [len(p.F) for p in unicas])
    dono, B, dup = raster(U, px)
    cheio = dono >= 0
    iy, ix = np.where(cheio)
    k, b = dono[cheio], B[cheio].astype(float)
    pc = qual[k]
    n = len(k)
    canto = np.vstack([p.V[p.F] for p in unicas])
    P = np.einsum("nk,nki->ni", b, canto[k])
    Tn, Sg, Nn = (np.concatenate([t[j] for t in TSN]) for j in range(3))
    N = un(np.einsum("nk,nki->ni", b, Nn[k]))
    campos = {q: np.zeros((n, 3)) for q in ("loc", "pos", "tela", "nh")} | {q: np.zeros(n) for q in ("cav", "dente", "tom", "beira")}
    campos["pos"], campos["nh"] = P.copy(), N.copy()
    # a mortalha pesada é a grade simulada, afinada
    from scipy.ndimage import map_coordinates
    m_, n_ = info.vivo.shape
    gy, gx = np.meshgrid(np.linspace(0, m_ - 1, m_ * 3), np.linspace(0, n_ - 1, n_ * 3), indexing="ij")
    fino = lambda A_: map_coordinates(A_, [gy, gx], order=3, mode="nearest")  # noqa: E731
    GP = np.stack([fino(info.pano[..., i]) for i in range(3)], -1)
    GN = un(np.cross(np.gradient(GP, axis=1), np.gradient(GP, axis=0)))
    desvio = {}
    for i, p in enumerate(unicas):
        q = np.where(pc == i)[0]
        if not len(q):
            continue
        if p.mat == "mortalha":
            uv = np.einsum("nk,nki->ni", b[q], p.uv[p.F][k[q] - inic[i]])
            c = [uv[:, 1] / 1.55 * (m_ * 3 - 1), uv[:, 0] / 2.30 * (n_ * 3 - 1)]
            nh = np.stack([map_coordinates(GN[..., j], c, order=1) for j in range(3)], 1)
            campos["nh"][q] = un(nh * np.sign((nh * N[q]).sum(1) + 1e-9)[:, None])
            campos["tela"][q] = np.c_[uv, np.zeros(len(q))]
            viv = map_coordinates(info.vivo, [uv[:, 1] / 1.55 * (m_ - 1), uv[:, 0] / 2.30 * (n_ - 1)], order=1)
            campos["beira"][q] = np.clip(1.15 - viv * 3.2, 0, 1)
            continue
        if not p.alto:
            continue
        A_ = [D[a] for a in p.alto]
        V, F = LI.junta(*[(a.V, a.F) for a in A_])
        f, w, X = procura(V, F, P[q], N[q], None, .05)
        desvio[p.nome] = float(np.percentile(np.linalg.norm(X - P[q], axis=1), 95) * 1000)
        ponto = lambda Y: np.einsum("nk,nk...->n...", w, Y[F[f]])  # noqa: E731
        campos["pos"][q] = X
        Nh = np.vstack([C.normais(a.V, a.F) for a in A_])
        campos["nh"][q] = un(ponto(Nh))
        campos["loc"][q] = ponto(np.vstack([a.loc for a in A_]))
        for c in ("cav", "dente"):
            campos[c][q] = ponto(np.concatenate([getattr(a, c) for a in A_]))
        campos["tom"][q] = ponto(np.concatenate([np.full(len(a.V), a.tom) for a in A_]))
    conta("  texels achados", n, "cobertura", round(n / px ** 2, 3), "sobrepostos", dup)
    ao, verde = luzes_do_modelo(Q, info, px, am)
    ind = ndi.distance_transform_edt(~cheio, return_distances=False, return_indices=True)
    enche = lambda x: x[ind[0], ind[1]]  # noqa: E731

    def plano(x):
        Y = np.zeros((px, px, *x.shape[1:]))
        Y[iy, ix] = x
        return enche(Y)
    # oclusão alisada dentro da ilha, para tirar o grão
    w = ndi.gaussian_filter(cheio.astype(float), 1.2) + 1e-6
    ao = enche(ndi.gaussian_filter(np.where(cheio, ao, 0), 1.2) / w)
    verde = enche(ndi.gaussian_filter(np.where(cheio, verde, 0), 2.0) / (ndi.gaussian_filter(cheio.astype(float), 2.0) + 1e-6))
    qd = Quadro({c: plano(campos[c]) for c in ("loc", "pos", "tela", "cav", "dente", "tom", "beira")} | {"ao": ao}, px)
    Z.materiais()
    cor, rug, met, alt = np.zeros((n, 3)), np.full(n, .8), np.zeros(n), np.zeros((px, px))
    matp = np.array([p.mat for p in unicas])[pc]
    mats = plano(np.searchsorted(sorted(set(matp)), matp).astype(float)).round().astype(int)
    for j, mt in enumerate(sorted(set(matp))):
        if mt == "olho":
            continue
        M = bpy.data.materials[mt]
        q = matp == mt
        cor[q] = qd.tira(M, "Base Color")[iy[q], ix[q]]
        rug[q] = qd.tira(M, "Roughness")[iy[q], ix[q], 0]
        met[q] = qd.tira(M, "Metallic")[iy[q], ix[q], 0]
        bump = next(x for x in M.node_tree.nodes if x.type == "BUMP")
        kk = bump.inputs["Strength"].default_value * bump.inputs["Distance"].default_value
        h = qd.tira(M, "altura")[..., 0]
        alt = np.where(mats == j, ndi.gaussian_filter(h, .7) * kk * {"osso": .8, "chifre": .9}.get(mt, .7), alt)
    conta("  cor pronta")
    cor, rug = _acertos(cor, rug, campos, unicas, pc, P, info, matp, ao[iy, ix])
    # relevo: inclina a normal pesada com a altura do material, com a medida real do texel
    Pp = plano(campos["pos"])
    du, dv = (Pp[:, np.r_[1:px, px - 1]] - Pp[:, np.r_[0, 0:px - 1]]), (Pp[np.r_[1:px, px - 1]] - Pp[np.r_[0, 0:px - 1]])
    hu, hv = (alt[:, np.r_[1:px, px - 1]] - alt[:, np.r_[0, 0:px - 1]]), (alt[np.r_[1:px, px - 1]] - alt[np.r_[0, 0:px - 1]])
    den = ndi.binary_erosion(cheio, iterations=1)
    du, dv, hu, hv, den = (x[iy, ix] for x in (du, dv, hu, hv, den))
    nh = campos["nh"]
    r1, r2 = np.cross(dv, nh), np.cross(nh, du)
    det = (du * r1).sum(1)
    ok = den & (np.abs(det) > 1e-9) & (np.linalg.norm(du, axis=1) < .03) & (np.linalg.norm(dv, axis=1) < .03)
    g = np.where(ok[:, None], (hu[:, None] * r1 + hv[:, None] * r2) / np.where(ok, det, 1)[:, None], 0)
    m = np.linalg.norm(g, axis=1, keepdims=True)
    g *= np.minimum(1, .8 / np.maximum(m, 1e-9))
    nn = un(nh - g)
    t = np.einsum("nk,nki->ni", b, Tn[k])
    t = un(t - N * (t * N).sum(1, keepdims=True))
    bt = np.cross(N, t) * Sg[k][:, :1]
    nt = np.stack([(nn * t).sum(1), (nn * bt).sum(1), np.maximum((nn * N).sum(1), .08)], 1)
    nt = un(nt)
    # emissão: olhos cheios; o resto só onde o design deixa
    em = np.zeros((n, 3))
    lin = lambda h: np.array(Z.lin(h))  # noqa: E731
    luz = lin("#3DFFC4")
    gr = np.array([p.grupo for p in unicas])[pc]
    q = gr == "olhos"
    up = np.zeros(n)
    for i, p in enumerate(unicas):
        if p.grupo == "olhos":
            z = P[pc == i]
            up[pc == i] = np.clip(np.linalg.norm((z - p.V.mean(0)) * [1, 1, .55], axis=1) / .05, 0, 1)
    em[q] = luz * (1 - .25 * up[q][:, None]) + (lin("#D8FFF3") - luz) * (np.clip(1.15 - up[q] * 1.25, 0, 1) * .8)[:, None]
    cor[q], rug[q] = luz * .55, .4
    nt[q] = (0, 0, 1)
    v = verde[iy, ix]
    olhos = np.minimum(*[np.linalg.norm(P - info.olho * [l, 1, 1], axis=1) for l in (1, -1)])
    alma = FO.G.solta(FO.R_CRANIO, FO.CRANIO, FO.S_CRANIO, (0, 60, -60))
    dist = np.linalg.norm(P - alma, axis=1)
    deixa = np.zeros(n)
    deixa[gr == "cranio"] = np.clip(1.25 - olhos[gr == "cranio"] / .17, 0, 1)
    c6 = np.isin(np.array([p.nome for p in unicas])[pc], ["costela_4_E", "costela_5_E", "costela_6_E"])
    deixa[c6] = np.clip(1.6 - dist[c6] / 1.0, 0, 1)
    for s, a in (("omoplatas", .50), ("corda", .14)):
        deixa[gr == s] = a * np.clip(1.7 - dist[gr == s] / .75, 0, 1)
    deixa[gr == "queixo_e_dentes"] = .22
    ref = np.percentile(v[deixa > .1], 97)
    f = np.clip(v / ref, 0, 1) ** .8 * deixa
    em = np.where(q[:, None], em, luz * (.115 * f)[:, None])
    aa = ao[iy, ix]
    orm = np.stack([aa, np.clip(rug, .05, 1), met], 1)
    out = [plano(x) for x in (np.clip(cor, 0, 1), nt * .5 + .5, orm, em)]
    return out, dict(cobertura=round(n / px ** 2, 3), sobrepostos=dup, desvio_p95_mm={k_: round(v_, 1) for k_, v_ in sorted(desvio.items(), key=lambda x: -x[1])[:6]}, texels_por_parte={g_: round(float((gr == g_).mean() * 100), 1) for g_ in sorted(set(gr))})


def _acertos(cor, rug, campos, unicas, pc, P, info, matp, ao):
    """O que o design pede por cima do material do desenho: pé escuro e ponta clara na crista, raiz das costelas, ponta do chifre."""
    import cena as Z
    lin = lambda h: np.array(Z.lin(h))  # noqa: E731
    s = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))  # noqa: E731
    for i, p in enumerate(unicas):
        q = pc == i
        if p.grupo == "crista":
            a, b = info.crista[int(p.nome[-1]) - 1]
            t = (P[q] - a) @ (b - a) / ((b - a) @ (b - a))
            cor[q] *= (.42 + .58 * s(.16, .42, t))[:, None]
            cor[q] = cor[q] + (lin("#F3EBD3") - cor[q]) * (.45 * s(.55, .95, t))[:, None]
        elif p.grupo == "costelas":
            t = np.linalg.norm(P[q] - info.vertebras[FO.COSTELAS[int(p.nome[8]) - 1][0]], axis=1)
            cor[q] *= (.55 + .45 * s(.12, .40, t))[:, None]
        elif p.grupo == "chifres":
            e = info.chifre[-1]
            d = np.linalg.norm(P[q] - e, axis=1)
            c = cor[q] + (lin("#4A3526") - cor[q]) * (.8 * s(.20, .08, d))[:, None]
            cor[q] = np.maximum(c, lin("#4A3526") * .8 * (.5 + .5 * ao[q])[:, None])
    return cor, rug


