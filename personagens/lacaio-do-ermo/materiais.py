"""Materiais do Lacaio do Ermo (setor Materiais): 1 malha, 1 material e 1 atlas por versão. Ver materiais.md.

    python3 personagens/lacaio-do-ermo/materiais.py tudo ALTA.blend SAIDA     assa, pinta e exporta as duas versões
    ... materiais.py base | raios | pintar | exportar  VERSAO ALTA.blend SAIDA  uma etapa só (cheia ou leve)
    ... materiais.py imagens SAIDA                                              materiais.png, preview e leitura de cima
    ... materiais.py trocar PASTA ARQ.glb ARQ.fbx ...                           troca só as imagens de arquivos prontos, já animados;
                                                                                PASTA contém mapas_cheia e mapas_leve

ALTA.blend = saída de `modelo.py alta ALTA.blend`. As etapas caras (base, raios) ficam em cache em SAIDA/_mat e só
refazem quando o ALTA.blend ou o modelo mudam; `pintar` e `exportar` refazem sempre.
LACAIO_FIOS = threads (padrão 2). LACAIO_CACHE = o mesmo cache de malhas do modelo.py.

Como funciona: a malha baixa é desenhada no atlas com o dobro da resolução. Para cada ponto, um raio acha a malha
alta (relevo, normal, côncavo ou convexo). A pintura é feita em mm, na POSIÇÃO 3D do ponto, por isso não aparece
emenda entre as ilhas de UV. O que se repete (tiras de junco e corda) é desenhado à parte, em 2D.
"""
import json
import math
import os
import pathlib
import sys
import time

AQUI = pathlib.Path(__file__).resolve().parent
FONTE = pathlib.Path(os.environ.get("LACAIO_FONTE", AQUI)).resolve()      # pasta do modelo.py usado (rodada antiga = outra pasta)
sys.path[:0] = [str(FONTE), str(FONTE.parents[1] / "estudio")]
FIOS = int(os.environ.get("LACAIO_FIOS", "2"))
os.environ.setdefault("OMP_NUM_THREADS", str(FIOS))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import texturas as T  # noqa: E402

NOME = "lacaio-do-ermo"
P = "mixamorig:"
LADO = {"cheia": 1024, "leve": 512}
SOBRE = {"cheia": 2, "leve": 3}                  # superamostra da pintura
ORDEM = ("capa_junco", "linho", "cranio", "pescoco", "costelas", "coluna", "bacia", "femures", "canelas", "pes", "umeros",
         "antebracos", "linha_antebraco", "maos", "rocadoura")
liso = T.suave_degrau


def diz(*a):
    print(time.strftime("[%H:%M:%S]"), *a, flush=True)


# ==========================================================================
# 1. Base: junta as peças, corrige o UV das pontas da capa, assa a oclusão na pose
# ==========================================================================
def _uv_np(me):
    a = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", a)
    return a.reshape(-1, 2)


def pontas_no_lugar(ob):
    """As línguas têm comprimentos diferentes, então o corte caía num lugar diferente da tira. Aqui a
    ponta de TODA língua passa a ler a mesma linha da tira, onde está pintado o corte claro."""
    import uv as U
    me = ob.data
    uv = _uv_np(me)
    px = uv * 1024
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    xc, yc, wc, hc = U.CORTE
    xa, ya, wa, ha = U.AVESSO
    corte = (px[:, 0] >= xc) & (px[:, 0] <= xc + wc) & (px[:, 1] >= yc) & (px[:, 1] <= yc + hc)
    avesso = (px[:, 0] >= xa) & (px[:, 0] <= xa + wa) & (px[:, 1] >= ya) & (px[:, 1] <= ya + ha)
    topo = corte & (px[:, 1] > yc + .91 * hc) & (px[:, 0] > xc + .15 * wc)      # face da ponta (só na cheia)
    n = len(me.vertices)
    tem = lambda m: np.bincount(vi[m], minlength=n) > 0  # noqa: E731
    ponta = tem(topo) if topo.any() else tem(avesso)
    mudou = 0
    for z, (x, y, w, h) in U.TIRAS.items():
        m = (px[:, 0] >= x) & (px[:, 0] <= x + w) & (px[:, 1] >= y) & (px[:, 1] <= y + h)
        s = (px[:, 1] - y - 1) / (h - 2)
        s0, L = (0, 345) if "cima" in z else (200, 265)
        k = m & ponta[vi] & (s0 + s * L > (270 if "cima" in z else 390))
        mudou += int(k.sum())
        px[k, 1] = y + 1 + (h - 2) * (S_PONTA["cima" if "cima" in z else "baixo"] - s0) / L
    me.uv_layers[0].data.foreach_set("uv", (px / 1024).astype(np.float32).ravel())
    return mudou


S_PONTA = {"cima": 338.0, "baixo": 459.0}


def _ao(obs, n, dist, sombra, amostras):
    """Oclusão por raio (Cycles) de `obs`, com `sombra` fazendo sombra. Devolve (n, n), linha 0 = topo."""
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device, s.cycles.samples = "CPU", amostras
    s.render.threads_mode, s.render.threads = "FIXED", FIOS
    w = bpy.data.worlds.new("_ao")
    w.light_settings.distance = dist
    s.world = w
    im = bpy.data.images.new("_ao", n, n, float_buffer=True, is_data=True)
    im.pixels.foreach_set(np.zeros(n * n * 4, np.float32))
    for m in bpy.data.materials:
        if m.node_tree is None:
            continue
        no = m.node_tree.nodes.new("ShaderNodeTexImage")
        no.image, no.name = im, "_ao"
        m.node_tree.nodes.active = no
    for o in s.objects:
        if o.type == "MESH":
            o.hide_render = o not in sombra
    b = s.render.bake
    b.use_selected_to_active, b.use_clear, b.margin, b.target = False, False, 0, "IMAGE_TEXTURES"
    for o in obs:
        bpy.ops.object.select_all(action="DESELECT")
        o.hide_render = False
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type="AO", margin=0, use_clear=False)
        o.hide_render = o not in sombra
    a = np.empty(n * n * 4, np.float32)
    im.pixels.foreach_get(a)
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.nodes.get("_ao"):
            m.node_tree.nodes.remove(m.node_tree.nodes["_ao"])
    bpy.data.images.remove(im)
    for o in s.objects:
        o.hide_render = False
    return a.reshape(n, n, 4)[::-1, :, 0].copy()


def base(versao, alta, saida):
    """Grava _mat/base_<versao>.blend (malha única + esqueleto) e base_<versao>.npz (triângulos, UV, tangentes, AO)."""
    import modelo as MO
    import pose as PO
    import props
    if versao == "cheia":
        bpy.ops.wm.open_mainfile(filepath=str(alta))
        obs = [o for o in bpy.data.collections["baixa"].objects if o.type == "MESH"]
        for c in ("alta", "mestres"):
            for o in list(bpy.data.collections[c].objects):
                bpy.data.objects.remove(o, do_unlink=True)
        arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    else:
        arm, obs, _ = MO.cena("leve")
    for o in [o for o in obs if o.get("so_trabalho")]:
        bpy.data.objects.remove(o, do_unlink=True)
        obs.remove(o)
    por = {o.name: o for o in obs}
    obs = [por[n] for n in ORDEM if n in por]
    assert len(obs) == len(por), f"peça sem lugar na ordem: {set(por) - set(ORDEM)}"
    diz("pontas da capa no lugar:", pontas_no_lugar(por["capa_junco"]), "cantos")
    # --- oclusão, na pose parada -------------------------------------------------
    PO.parado(arm, obs, props)
    pose = {b.name: [list(l) for l in b.matrix_basis] for b in arm.pose.bones}
    (saida / f"pose_{versao}.json").write_text(json.dumps(pose), encoding="utf-8")       # para as imagens, já com 1 malha só
    n = LADO[versao] * SOBRE[versao] // (2 if versao == "cheia" else 1)
    rc = por["rocadoura"]
    corpo = [o for o in obs if o is not rc and o.name != "capa_junco"]
    perto = _ao(corpo, n, .045, obs, 48)
    longe = _ao(corpo, n, .30, [o for o in obs if o is not rc], 48)
    arma = _ao([rc], n, .05, [rc], 48)
    gola = _ao([por["capa_junco"]], n, .05, obs, 32)             # só vale na gola (o resto repete UV)
    PO.zerar(arm)
    diz("oclusão pronta")
    # --- triângulos ------------------------------------------------------------------
    D = {k: [] for k in ("co", "n", "t", "sig", "uv", "peca", "comp", "zona")}
    ncomp = 0
    for i, o in enumerate(obs):
        if any(len(p.vertices) > 3 for p in o.data.polygons):       # a tangente só existe em triângulos
            bpy.context.view_layer.objects.active = o
            m = o.modifiers.new("tri", "TRIANGULATE")
            if hasattr(m, "keep_custom_normals"):
                m.keep_custom_normals = True
            bpy.ops.object.modifier_move_to_index(modifier="tri", index=0)
            bpy.ops.object.modifier_apply(modifier="tri")
        me = o.data
        me.calc_loop_triangles()
        me.calc_tangents(uvmap=me.uv_layers[0].name)
        L = len(me.loops)
        g = lambda c, k, q, tp=np.float32: (lambda a: (c.foreach_get(k, a), a.reshape(-1, q) if q > 1 else a)[1])(np.empty(len(c) * q, tp))  # noqa: E731
        co, vi = g(me.vertices, "co", 3), g(me.loops, "vertex_index", 1, np.int32)
        nn, tt, sg = g(me.corner_normals, "vector", 3), g(me.loops, "tangent", 3), g(me.loops, "bitangent_sign", 1)
        tl, tp = g(me.loop_triangles, "loops", 3, np.int32), g(me.loop_triangles, "polygon_index", 1, np.int32)
        uv = _uv_np(me)
        assert L == len(uv)
        D["co"].append(co[vi[tl]])
        D["n"].append(nn[tl])
        D["t"].append(tt[tl])
        D["sig"].append(sg[tl[:, 0]])
        D["uv"].append(uv[tl])
        D["peca"].append(np.full(len(tl), ORDEM.index(o.name), np.int32))
        at = me.attributes.get("zona")
        D["zona"].append(g(at.data, "value", 1, np.int32)[tp] if at else np.zeros(len(tl), np.int32))
        # ilhas da malha (um osso cada)
        pai = np.arange(len(me.vertices))
        for a, b in g(me.edges, "vertices", 2, np.int32):
            a, b = int(a), int(b)
            while pai[a] != a:
                pai[a] = pai[pai[a]]
                a = int(pai[a])
            while pai[b] != b:
                pai[b] = pai[pai[b]]
                b = int(pai[b])
            pai[a] = b
        r = pai
        for _ in range(40):
            r = r[r]
        u, c = np.unique(r[vi[tl[:, 0]]], return_inverse=True)
        D["comp"].append(c.astype(np.int32) + ncomp)
        ncomp += len(u)
        me.free_tangents()
    D = {k: np.concatenate(v) for k, v in D.items()}
    b = arm.data.bones["sec_arma"]
    np.savez_compressed(saida / f"base_{versao}.npz", **D, ao_perto=perto, ao_longe=longe, ao_arma=arma, ao_gola=gola,
                        arma=np.array((arm.matrix_world @ b.matrix_local).inverted()))
    # --- uma malha só --------------------------------------------------------------------
    mat = bpy.data.materials.new("lacaio")
    mat.use_nodes = True
    tris = 0
    for o in obs:
        me = o.data
        me.materials.clear()
        me.materials.append(mat)
        for a in list(me.color_attributes):
            me.color_attributes.remove(a)
        if me.attributes.get("zona"):
            me.attributes.remove(me.attributes["zona"])
        me.uv_layers[0].name = "UVMap"
        tris += sum(len(p.vertices) - 2 for p in me.polygons)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = ob.data.name = "lacaio"
    me = ob.data
    me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32))
    while len(me.materials) > 1:
        me.materials.pop(index=len(me.materials) - 1)
    for o in [o for o in bpy.data.objects if o not in (ob, arm)]:
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    for o in (arm, ob):
        if o.name not in bpy.context.scene.collection.objects:
            bpy.context.scene.collection.objects.link(o)
    for m in [m for m in bpy.data.materials if m is not mat]:
        bpy.data.materials.remove(m)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(saida / f"base_{versao}.blend"), compress=True)
    diz(f"base {versao}: {tris} triângulos, {len(arm.data.bones)} ossos, {ncomp} ilhas")


# ==========================================================================
# 2. Raios: para cada ponto do atlas, onde ele cai na malha alta
# ==========================================================================
def desenhar(uv, n):
    """Rasteriza os triângulos (uv 0..1) em n x n. Devolve (linha, coluna, triângulo, baricêntricas); linha 0 = topo."""
    tri = np.full((n, n), -1, np.int32)
    bar = np.zeros((n, n, 3), np.float32)
    q = uv.astype(np.float64) * n - .5
    q[..., 1] = (n - 1) - q[..., 1]
    for i, ((x0, y0), (x1, y1), (x2, y2)) in enumerate(q):
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-9:
            continue
        c0, c1 = max(int(math.ceil(min(x0, x1, x2) - .01)), 0), min(int(math.floor(max(x0, x1, x2) + .01)), n - 1)
        r0, r1 = max(int(math.ceil(min(y0, y1, y2) - .01)), 0), min(int(math.floor(max(y0, y1, y2) + .01)), n - 1)
        if c1 < c0 or r1 < r0:
            continue
        yy, xx = np.mgrid[r0:r1 + 1, c0:c1 + 1]
        a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den
        b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den
        c = 1 - a - b
        m = (a >= -1e-5) & (b >= -1e-5) & (c >= -1e-5)
        tri[yy[m], xx[m]] = i
        bar[yy[m], xx[m]] = np.stack([a[m], b[m], c[m]], 1)
    r, c = np.nonzero(tri >= 0)
    return r, c, tri[r, c], bar[r, c]


def _relevo_da_alta(ob):
    """Por vértice da malha alta: normal e quanto ele sai (+) ou afunda (-) da superfície alisada a ~1,5, ~5 e ~14 mm."""
    from scipy.sparse import coo_matrix, diags
    me = ob.data
    V = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3) * 1000
    F = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", F)
    F = F.reshape(-1, 3)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N = np.zeros_like(V)
    for k in range(3):
        for j in range(3):
            N[:, j] += np.bincount(F[:, k], fn[:, j], len(V))
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    A = coo_matrix((np.ones(len(e) * 2, np.float32), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(V),) * 2).tocsr()
    A.data[:] = 1
    A = (diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A).astype(np.float32).tocsr()
    pas = float(np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1).mean())
    out, Q, feito = [], V.copy(), 0
    for s in (1.5, 5.0, 14.0):
        k = int(min(700, max(1, round(2 * (s / pas) ** 2))))
        for _ in range(k - feito):
            Q = A @ Q
        feito = max(k, feito)
        out.append(((V - Q) * N).sum(1))
    return F, N, np.stack(out, 1).astype(np.float32)


EXT = {"linho": (7.0, 30.0), "capa_junco": (5.0, 14.0), "maos": (3.0, 9.0), "coluna": (6.0, 22.0), "pescoco": (5.0, 16.0)}         # (sai, alcança) em mm; o resto é 4 e 12


def raios(versao, alta, saida):
    from mathutils.bvhtree import BVHTree
    D = dict(np.load(saida / f"base_{versao}.npz"))
    n = LADO[versao] * SOBRE[versao]
    r, c, tri, bar = desenhar(D["uv"], n)
    B = bar[..., None]
    pos = (D["co"][tri] * B).sum(1) * 1000
    nb = (D["n"][tri] * B).sum(1)                                  # sem normalizar, como o motor faz (MikkTSpace)
    tb = (D["t"][tri] * B).sum(1)
    nu = nb / (np.linalg.norm(nb, axis=1, keepdims=True) + 1e-9)
    peca, comp = D["peca"][tri], D["comp"][tri]
    bpy.ops.wm.open_mainfile(filepath=str(alta))
    altos = [o for o in bpy.data.collections["alta"].objects if o.name != "alta_capa_junco"]
    dg = bpy.context.evaluated_depsgraph_get()
    pos_a, nor_a = pos.copy(), nu.copy()
    rel = np.zeros((len(pos), 3), np.float32)
    achou = np.zeros(len(pos), np.float32) + 1e9
    # que malhas altas servem a cada ilha baixa
    caixas = {o.name: (np.array(o.bound_box).min(0) * 1000, np.array(o.bound_box).max(0) * 1000) for o in altos}
    junco, roc, linha = ORDEM.index("capa_junco"), ORDEM.index("rocadoura"), ORDEM.index("linha_antebraco")
    grupo = {}
    for k in np.unique(D["comp"]):
        ts = np.nonzero(D["comp"] == k)[0]
        pc = D["peca"][ts[0]]
        if pc == roc:
            continue
        v = D["co"][ts].reshape(-1, 3) * 1000
        lo, hi = v.min(0), v.max(0)
        for o in altos:
            a, b = caixas[o.name]
            quer = {junco: "alta_capa_gola", linha: "alta_linha"}.get(pc)
            if quer is not None and o.name != quer or quer is None and o.name in ("alta_capa_gola", "alta_linha"):
                continue
            if (ORDEM[pc] == "linho") != o.name.startswith("alta_linho"):
                continue
            inter = np.minimum(hi, b) - np.maximum(lo, a)
            if (inter < -3).any():
                continue
            vol = np.prod(np.maximum(inter, .1)) / max(min(np.prod(hi - lo), np.prod(b - a)), 1)
            if vol > (.35 if quer is None else .05):
                grupo.setdefault(o.name, set()).add(int(k))
    # ilha x alta: fica só quem está mesmo em cima (meio dos triângulos a menos de 4 mm)
    t0 = time.time()
    for o in altos:
        ks = grupo.get(o.name)
        if not ks:
            diz("alta sem par:", o.name)
            continue
        arv = BVHTree.FromObject(o, dg)
        bons = []
        for k in ks:
            ts = np.nonzero(D["comp"] == k)[0]
            m = D["co"][ts].mean(1)
            d = np.array([(arv.find_nearest(Vector(p)) or (0, 0, 0, 9))[3] for p in m[:: max(1, len(m) // 60)]]) * 1000
            if np.mean(d < 5) > (.55 if o.name.startswith(("alta_dedo_", "alta_mao")) and versao == "cheia" else .22):
                bons.append(k)
        idx = np.nonzero(np.isin(comp, bons))[0]
        if not len(idx):
            continue
        F, N, R = _relevo_da_alta(o)
        va = np.empty(len(o.data.vertices) * 3, np.float32)
        o.data.vertices.foreach_get("co", va)
        va = va.reshape(-1, 3)
        ini = pos[idx] / 1000
        hit = np.zeros((len(idx), 3))
        qual = np.full(len(idx), -1, np.int64)
        for j, (p, d, pc) in enumerate(zip(ini.tolist(), nu[idx].tolist(), peca[idx].tolist())):
            sai, alc = EXT.get(ORDEM[pc], (4.0, 12.0))
            if versao == "leve":                                  # a leve fica mais longe da alta
                sai, alc = sai * 1.5, alc * 2
            v, dv = Vector(p), Vector(d)
            h = arv.ray_cast(v + dv * (sai / 1000), -dv, (sai + alc) / 1000)
            if h[0] is None:
                h = arv.find_nearest(v, alc / 1000)
                if h[0] is None:
                    continue
            hit[j], qual[j] = h[0], h[2]
        ok = qual >= 0
        t = F[qual[ok]]
        a, b, q = va[t[:, 0]].astype(float), va[t[:, 1]].astype(float), va[t[:, 2]].astype(float)
        nn = np.cross(b - a, q - a)
        ar = (nn * nn).sum(1) + 1e-30
        h = hit[ok]
        w0 = (np.cross(b - h, q - h) * nn).sum(1) / ar
        w1 = (np.cross(q - h, a - h) * nn).sum(1) / ar
        w = np.clip(np.stack([w0, w1, 1 - w0 - w1], 1), 0, 1)
        w /= w.sum(1, keepdims=True)
        w = w[..., None]
        d = np.linalg.norm(h * 1000 - pos[idx[ok]], axis=1)
        nov = (N[t] * w).sum(1)
        olha = (nov * nu[idx[ok]]).sum(1) > .1                    # não pega a face de trás de um osso fino
        d = np.where(olha, d, d + 1e3)
        mel = d < achou[idx[ok]]
        alvo = idx[ok][mel]
        achou[alvo] = d[mel]
        usa = olha[mel]
        pos_a[alvo[usa]] = h[mel][usa] * 1000
        nor_a[alvo[usa]] = nov[mel][usa]
        rel[alvo] = (R[t] * w).sum(1)[mel]
        diz(f"{versao} {o.name}: {len(idx)} pontos, {int(ok.sum())} acertos, {time.time() - t0:.0f} s")
    nor_a /= np.linalg.norm(nor_a, axis=1, keepdims=True) + 1e-9
    # normal da alta no espaço da tangente (inversa de x T + y B + z N, como no motor)
    bb = np.cross(nb, tb) * D["sig"][tri][:, None]
    M = np.stack([tb, bb, nb], 2).astype(np.float64)
    det = np.abs(np.linalg.det(M))
    nt = np.tile([0, 0, 1.0], (len(pos), 1))
    g = det > 1e-4
    nt[g] = np.linalg.solve(M[g], nor_a[g][..., None])[..., 0]
    nt[:, 2] = np.maximum(nt[:, 2], .15)
    nt /= np.linalg.norm(nt, axis=1, keepdims=True)
    np.savez_compressed(saida / f"raios_{versao}.npz", r=r.astype(np.int16), c=c.astype(np.int16), tri=tri, pos=pos.astype(np.float32), pos_a=pos_a.astype(np.float32),
                        n=nu.astype(np.float32), n_a=nor_a.astype(np.float32), nt=nt.astype(np.float32), rel=rel, achou=np.minimum(achou, 999).astype(np.float32),
                        peca=peca.astype(np.int8), comp=comp.astype(np.int16), zona=D["zona"][tri].astype(np.int8), t=tb.astype(np.float32), sig=D["sig"][tri].astype(np.int8))
    diz(f"raios {versao}: {len(pos)} pontos; sem par {int((achou > 900).sum())}")
    for q in np.unique(peca):
        m = peca == q
        if q not in (roc,):
            diz("   ", ORDEM[q], int(m.sum()), "sem par:", round(float((achou[m] > 900).mean()), 3), "distância média mm:", round(float(np.median(achou[m])), 2),
                "relevo p5/p95:", np.round(np.percentile(rel[m], [5, 95], axis=0).T.ravel(), 2).tolist())


# ==========================================================================
# 3. Pintura: monta os quatro mapas
# ==========================================================================
def _reduz(a, k):
    n = a.shape[0] // k
    return a.reshape(n, k, n, k, *a.shape[2:]).mean((1, 3))


def _caixa(a, w, h):
    """Redimensiona por média de área (float) para h x w."""
    from PIL import Image
    f = lambda q: np.asarray(Image.fromarray(q.astype(np.float32), "F").resize((w, h), Image.BOX), np.float32)  # noqa: E731
    return f(a) if a.ndim == 2 else np.stack([f(a[..., i]) for i in range(a.shape[2])], -1)


def _normal_de(H, mm_px_x, mm_px_y, teto=1.35):
    """Normal de tangente (OpenGL) de um campo de altura em mm; linha 0 = topo da imagem."""
    gx = np.gradient(H, axis=1) / mm_px_x
    gy = np.gradient(H, axis=0) / mm_px_y
    k = np.minimum(1, teto / np.maximum(np.hypot(gx, gy), 1e-6))
    return np.stack([-gx * k, gy * k, np.ones_like(H)], -1)


def _enterrados(B, a, b, tri, bar, m0):
    """Pontos cobertos pela outra face da mesma peça (malha baixa que se atravessa): do lado de fora, o raio entra e não sai.
    O jogo os mostra, porque a face de cima está de costas e não é desenhada; a oclusão assada neles é preta e não vale."""
    from mathutils.bvhtree import BVHTree
    m = np.zeros((m0, m0), bool)
    pec, baixo = B["peca"][tri], np.clip(B["ao_perto"], 0, 1)[a, b] < .5
    for k in np.unique(pec):
        if ORDEM[k] in ("capa_junco", "rocadoura"):
            continue
        q = B["co"][B["peca"] == k].astype(np.float64)
        arv = BVHTree.FromPolygons(q.reshape(-1, 3).tolist(), np.arange(len(q) * 3).reshape(-1, 3).tolist())
        i = np.nonzero((pec == k) & baixo)[0]
        P_ = np.einsum("ij,ijk->ik", bar[i], B["co"][tri[i]])
        f = B["co"][tri[i]]
        N_ = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])
        N_ /= np.maximum(np.linalg.norm(N_, axis=1), 1e-12)[:, None]
        for j, o, d in zip(i, P_, N_):
            o, d, soma = Vector(o), Vector(d), 0
            o = o + d * 2e-5
            for _ in range(24):
                h, nf, _t, _d = arv.ray_cast(o, d, .03)
                if h is None:
                    break
                soma += 1 if nf.dot(d) < 0 else -1
                o = h + d * 2e-5
            if soma > 0:
                m[a[j], b[j]] = True
    return m


def pintar(versao, alta, saida):
    from PIL import Image
    from scipy.ndimage import binary_dilation, distance_transform_edt, map_coordinates
    import capa as K
    import ossos as O
    import pintura as PT
    import uv as U
    t0 = time.time()
    n0, ss = LADO[versao], SOBRE[versao]
    n = n0 * ss
    B, R = dict(np.load(saida / f"base_{versao}.npz")), dict(np.load(saida / f"raios_{versao}.npz"))
    r, c = R["r"].astype(int), R["c"].astype(int)
    # oclusão levada aos pontos do atlas
    m0 = B["ao_perto"].shape[0]
    a, b, tri0, bar0 = desenhar(B["uv"], m0)
    mk = np.zeros((m0, m0), bool)
    mk[a, b] = True
    if versao == "leve":                                            # só ela se atravessa
        ent = _enterrados(B, a, b, tri0, bar0, m0)
        ent = binary_dilation(ent, iterations=2) & mk
        y, x = distance_transform_edt(~(mk & ~ent), return_distances=False, return_indices=True)
        for k in ("ao_perto", "ao_longe"):
            B[k] = np.where(ent, B[k][y, x], B[k])
        diz("pontos enterrados corrigidos:", int(ent.sum()), "de", int(mk.sum()))
    le = lambda k: map_coordinates(T.dilatar(np.clip(B[k], 0, 1), mk, 4), [(r + .5) * m0 / n - .5, (c + .5) * m0 / n - .5], order=1, mode="nearest").astype(np.float32)  # noqa: E731
    perto, longe, arma, gola = le("ao_perto"), le("ao_longe"), le("ao_arma"), le("ao_gola")
    # px de atlas por mm em cada triângulo (para o relevo fino)
    e = lambda q, i: q[:, i] - q[:, 0]  # noqa: E731
    A3 = np.linalg.norm(np.cross(e(B["co"], 1), e(B["co"], 2)), axis=1) * 1e6
    q1, q2 = e(B["uv"], 1) * n, e(B["uv"], 2) * n
    dens = np.sqrt(np.abs(q1[:, 0] * q2[:, 1] - q1[:, 1] * q2[:, 0]) / np.maximum(A3, 1e-3))[R["tri"]]
    cor, emi = np.zeros((n, n, 3), np.float32), np.zeros((n, n, 3), np.float32)
    rug, met, oc, alt, den = (np.zeros((n, n), np.float32) for _ in range(5))
    nrm = np.zeros((n, n, 3), np.float32)
    nrm[..., 2] = 1
    mask = np.zeros((n, n), bool)
    achou = R["achou"] < 900
    for k in np.unique(R["peca"]):
        nome = ORDEM[k]
        i = np.nonzero(R["peca"] == k)[0]
        if nome == "capa_junco":                                   # só a gola é pintada aqui; o resto é tira
            x, y, w, h = U.GRUPOS["gola"][0]
            i = i[(c[i] >= x * n / 1024) & (r[i] >= n - (y + h) * n / 1024) & (r[i] < n - y * n / 1024) & (c[i] < (x + w) * n / 1024)]
        F = dict(pos=np.where(achou[i, None], R["pos_a"][i], R["pos"][i]).astype(np.float64), baixa=R["pos"][i], n=R["n_a"][i], rel=R["rel"][i], perto=perto[i], longe=longe[i], arma=arma[i], gola=gola[i],
                 comp=R["comp"][i], zona=R["zona"][i])
        if nome == "capa_junco":
            q = PT.gola(F)
        elif nome == "linho":
            q = PT.linho(F, versao)
        elif nome == "cranio":
            q = PT.cranio(F, versao)
        elif nome == "linha_antebraco":
            q = PT.linha(F)
        elif nome == "rocadoura":
            q = PT.rocadoura(F, B["arma"], versao)
        else:
            q = PT.osso(F, nome)
            if nome == "antebracos" and versao == "leve":
                q = PT.linha_pintada(F, q, O)
        rr, cc = r[i], c[i]
        cor[rr, cc], rug[rr, cc], met[rr, cc], alt[rr, cc] = q["cor"], q["rug"], q["met"], q["alt"]
        if "emi" in q:
            emi[rr, cc] = q["emi"]
        oc[rr, cc] = arma[i] if nome == "rocadoura" else gola[i] if nome == "capa_junco" else np.clip(.35 * perto[i] + .65 * longe[i], 0, 1)
        if nome == "cranio":
            oc[rr, cc] = np.maximum(oc[rr, cc], q["risco"])
        nrm[rr, cc] = R["nt"][i]
        den[rr, cc] = dens[i]
        mask[rr, cc] = True
        diz(f"{versao} {nome}: cor média {np.round(q['cor'].mean(0), 3).tolist()}")
    # relevo fino pintado, somado à normal da malha alta
    d = np.where(mask, alt, 0)
    dif = lambda ax: np.where(np.roll(mask, 1, ax) & np.roll(mask, -1, ax) & mask, (np.roll(d, -1, ax) - np.roll(d, 1, ax)) / 2, 0) * den  # noqa: E731
    gx, gy = dif(1), dif(0)
    g = np.minimum(1, .9 / np.maximum(np.hypot(gx, gy), 1e-6))
    nrm[..., 0] -= gx * g
    nrm[..., 1] += gy * g
    # tiras, corda, avesso e corte
    def cola(q, reg, forca=1.0, vira=True):
        x, y, w, h = [v * n // 1024 for v in (reg[0] + 1, reg[1] + 1, reg[2] - 2, reg[3] - 2)]
        f = lambda a: _caixa(a, w, h)[::-1] if vira else _caixa(a, w, h)  # noqa: E731
        s = (slice(n - y - h, n - y), slice(x, x + w))
        H = f(q["H"])
        cor[s], rug[s], oc[s], met[s], emi[s] = f(q["cor"]), f(q["rug"]), f(q["oc"]), 0, 0
        v = _normal_de(H * forca, q["mm"][0] / w, q["mm"][1] / h)
        nrm[s] = v
        mask[s] = True
    for z, reg in U.TIRAS.items():
        cam = "cima" if "cima" in z else "baixo"
        cola(PT.tira(cam, int(z[-1]), versao, K.AMARRA, S_PONTA[cam]), reg, .85)
    H, A, Kk = PT.corda2d(7 * 67.0, 14.0, 14, 4.0, 14.0)
    cola(dict(cor=A, rug=.90 - .08 * Kk, H=H, oc=.5 + .5 * Kk, mm=(469.0, 14.0)), (U.CORDA[0] - 1, U.CORDA[1] - 1, U.CORDA[2] + 2, U.CORDA[3] + 2))
    cola(PT.avesso(), U.AVESSO, .8)
    cola(PT.corte(), U.CORTE)
    # --- margens, redução e arquivos ------------------------------------------------------
    k = 6 * ss
    cor, rug, met, oc, emi, nrm = (T.dilatar(x_, mask, k) for x_ in (cor, rug, met, oc, emi, nrm))
    emi[~binary_dilation(mask, iterations=k)] = 0
    cor, rug, met, oc, emi, nrm = (_reduz(np.clip(x_, 0, 1) if x_ is not nrm else x_, ss) for x_ in (cor, rug, met, oc, emi, nrm))
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True) + 1e-9
    u8 = lambda x_: (np.clip(x_, 0, 1) * 255 + .5).astype(np.uint8)  # noqa: E731
    out = saida / f"mapas_{versao}"
    out.mkdir(exist_ok=True)
    jpg = dict(quality=QUALI[versao], subsampling=0, optimize=True)
    Image.fromarray(u8(T.srgb(cor))).save(out / "lacaio_cor.jpg", **jpg)
    Image.fromarray(u8(nrm * .5 + .5)).save(out / "lacaio_normal.jpg", **jpg)
    Image.fromarray(u8(np.stack([oc, rug, met], -1))).save(out / "lacaio_orm.jpg", **jpg)
    Image.fromarray(u8(T.srgb(emi))).save(out / "lacaio_emissao.png", optimize=True)
    # o FBX não lê o ORM: rugosidade e metal em separado (metal com suavidade no alfa, formato da Unity)
    Image.fromarray(u8(rug)).save(out / "lacaio_fbx_rugosidade.jpg", quality=88)
    Image.fromarray(u8(np.stack([met, met, met, 1 - rug], -1))).save(out / "lacaio_fbx_metal.png", optimize=True)
    diz(f"pintura {versao}: {time.time() - t0:.0f} s;", {f.name: f"{f.stat().st_size / 1024:.0f} KB" for f in sorted(out.iterdir())})


QUALI = {"cheia": 92, "leve": 90}
FORCA_LUZ = 1.0                                  # força da emissão no arquivo: acima de ~1,3 o verde estoura e vira ciano


# ==========================================================================
# 4. Material e exportação
# ==========================================================================
def ligar(mat, mapas, fbx=False):
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    sai, b = N.new("ShaderNodeOutputMaterial"), N.new("ShaderNodeBsdfPrincipled")
    sai.location = (400, 0)
    L.new(b.outputs[0], sai.inputs["Surface"])
    b.inputs["Specular IOR Level"].default_value = .3              # junco, linho e osso secos; no metal não age
    b.inputs["Emission Strength"].default_value = FORCA_LUZ
    mat.use_backface_culling = True                                # uma face só: a malha é fechada e a capa tem avesso

    def img(arq, cor, y):
        i = N.new("ShaderNodeTexImage")
        i.image = bpy.data.images.load(str(mapas / arq), check_existing=True)
        i.image.colorspace_settings.name = "sRGB" if cor else "Non-Color"
        i.location = (-700, y)
        return i.outputs["Color"]
    L.new(img("lacaio_cor.jpg", True, 400), b.inputs["Base Color"])
    L.new(img("lacaio_emissao.png", True, -500), b.inputs["Emission Color"])
    nm = N.new("ShaderNodeNormalMap")
    nm.location = (-300, -200)
    L.new(img("lacaio_normal.jpg", False, -200), nm.inputs["Color"])
    L.new(nm.outputs[0], b.inputs["Normal"])
    if fbx:
        L.new(img("lacaio_fbx_rugosidade.jpg", False, 100), b.inputs["Roughness"])
        L.new(img("lacaio_fbx_metal.png", False, -800), b.inputs["Metallic"])
    else:
        sp = N.new("ShaderNodeSeparateColor")
        sp.location = (-300, 100)
        L.new(img("lacaio_orm.jpg", False, 100), sp.inputs[0])
        L.new(sp.outputs[1], b.inputs["Roughness"])
        L.new(sp.outputs[2], b.inputs["Metallic"])
        g = N.new("ShaderNodeGroup")
        g.node_tree, g.location = T._grupo_ao(), (0, -500)
        L.new(sp.outputs[0], g.inputs[0])


def exportar(versao, alta, saida, destino=None):
    import humano as H
    import pose as PO
    destino = pathlib.Path(destino or saida.parent)
    nome = NOME if versao == "cheia" else f"{NOME}_leve"
    bpy.ops.wm.open_mainfile(filepath=str(saida / f"base_{versao}.blend"))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    ob = next(o for o in bpy.data.objects if o.type == "MESH")
    mat, mapas = ob.data.materials[0], saida / f"mapas_{versao}"
    H._limitar_influencias(arm)
    PO.zerar(arm)
    ligar(mat, mapas, fbx=True)
    H.exportar_fbx(mapas / f"{nome}.fbx")                          # ao lado das imagens: o caminho gravado some inteiro
    (mapas / f"{nome}.fbx").replace(destino / f"{nome}.fbx")
    ligar(mat, mapas)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.export_scene.gltf(filepath=str(destino / f"{nome}.glb"), export_format="GLB", export_apply=False, export_skins=True, export_cameras=False, export_lights=False,
                              export_yup=True, export_influence_nb=4, export_animations=False, export_image_format="AUTO", export_vertex_color="NONE")
    for i in bpy.data.images:
        i.pack()
        i.filepath = i.filepath_raw = "//" + i.name
        for q in i.packed_files:
            q.filepath = "//" + i.name
    bpy.ops.wm.save_as_mainfile(filepath=str(destino / ("lacaio_final.blend" if versao == "cheia" else "lacaio_final_leve.blend")), compress=True)
    for arq in (f"{nome}.glb", f"{nome}.fbx"):
        dados = (destino / arq).read_bytes()
        sujo = [x for x in (b"/home/", b"/tmp/", b"/root/", b"/usr/") if x in dados]
        diz(f"{arq}: {len(dados) / 1024:.0f} KB", f"CAMINHO DE MÁQUINA: {sujo}" if sujo else "sem caminho de máquina")


# ==========================================================================
# 5. Trocar as imagens dentro de um arquivo pronto (malha, ossos e animações ficam byte a byte)
# ==========================================================================
def _trocar_glb(dados, nova):
    """`nova(papel, bytes antigos)` devolve os bytes novos; papel = cor, normal, orm ou emissao, pelo lugar no material."""
    import struct
    n = struct.unpack("<I", dados[12:16])[0]
    j, bin_ = json.loads(dados[20:20 + n]), dados[28 + n:]
    papel = {}
    for m in j["materials"]:
        p = m.get("pbrMetallicRoughness", {})
        for k, t in (("cor", p.get("baseColorTexture")), ("orm", p.get("metallicRoughnessTexture")), ("normal", m.get("normalTexture")), ("emissao", m.get("emissiveTexture"))):
            if t:
                papel[j["images"][j["textures"][t["index"]]["source"]]["bufferView"]] = k
    assert sorted(papel.values()) == ["cor", "emissao", "normal", "orm"], f"esperava um material com quatro imagens, achei {papel}"
    out, vs = bytearray(), j["bufferViews"]
    for i in sorted(range(len(vs)), key=lambda i: vs[i].get("byteOffset", 0)):
        a = vs[i].get("byteOffset", 0)
        b = bin_[a:a + vs[i]["byteLength"]]
        if i in papel:
            b = nova(papel[i], b)
        out += b"\0" * (-len(out) % 4)
        vs[i]["byteOffset"], vs[i]["byteLength"] = len(out), len(b)
        out += b
    j["buffers"][0]["byteLength"] = len(out)
    out += b"\0" * (-len(out) % 4)
    t = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
    t += b" " * (-len(t) % 4)
    return struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(out)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(out), b"BIN\0") + bytes(out)


def _trocar_fbx(dados, nova):
    """FBX binário: só o campo Content de cada Video muda; os endereços dos blocos seguintes são recalculados."""
    import struct
    versao = struct.unpack("<I", dados[23:27])[0]
    fmt, tam = ("<QQQB", 25) if versao >= 7500 else ("<IIIB", 13)
    achadas = []

    def texto(p):                                                   # primeira propriedade, se for texto
        return dados[p + 5:p + 5 + struct.unpack("<I", dados[p + 1:p + 5])[0]] if dados[p:p + 1] == b"S" else b""

    def no(pos, base, dono):
        """Lê o nó em `pos` e o reescreve para começar em `base`. Devolve (bytes, posição do próximo)."""
        fim, nprop, lprop, ln = struct.unpack(fmt, dados[pos:pos + tam])
        if fim == 0:
            return dados[pos:pos + tam], pos + tam
        nome = dados[pos + tam:pos + tam + ln]
        p0 = pos + tam + ln
        prop, q = dados[p0:p0 + lprop], p0 + lprop
        if nome == b"Video":
            dono = {"nome": b""}
            k = q                                                   # o nome do arquivo está num nó irmão do Content
            while k < fim:
                f2, _, _, l2 = struct.unpack(fmt, dados[k:k + tam])
                if f2 == 0:
                    break
                if dados[k + tam:k + tam + l2] in (b"RelativeFilename", b"Filename"):
                    dono["nome"] = texto(k + tam + l2) or dono["nome"]
                k = f2
        elif nome == b"Content" and dono and prop[:1] == b"R" and lprop > 5:
            arq = dono["nome"].decode("utf-8", "replace").lower()
            papel = next((r for ch, r in (("rugosidade", "fbx_rugosidade"), ("metal", "fbx_metal"), ("normal", "normal"), ("emissao", "emissao"), ("cor", "cor")) if ch in arq.replace("\\", "/").split("/")[-1]), None)
            assert papel, f"imagem desconhecida no FBX: {arq}"
            b = nova(papel, prop[5:])
            achadas.append(papel)
            prop = b"R" + struct.pack("<I", len(b)) + b
        corpo = bytearray()
        ini = base + tam + ln + len(prop)
        while q < fim:
            b, q = no(q, ini + len(corpo), dono)
            corpo += b
        novo = ini + len(corpo)
        return struct.pack(fmt, novo, nprop, len(prop), ln) + nome + prop + bytes(corpo), fim

    out, pos = bytearray(dados[:27]), 27
    while True:
        nulo = struct.unpack(fmt, dados[pos:pos + tam])[0] == 0
        b, pos = no(pos, len(out), None)
        out += b
        if nulo:
            break
    # rodapé: 16 bytes de marca, 4 zeros, zeros até múltiplo de 16 (1 a 16), versão, 120 zeros e marca final
    out += dados[pos:pos + 20]
    out += b"\0" * (16 - len(out) % 16) + dados[-140:]
    assert sorted(achadas) == ["cor", "emissao", "fbx_metal", "fbx_rugosidade", "normal"], f"imagens achadas: {achadas}"
    return bytes(out)


def trocar(pasta, arquivos):
    """Põe os mapas de PASTA/mapas_cheia ou PASTA/mapas_leve (escolhe pelo tamanho da imagem) em cada .glb ou .fbx, no lugar."""
    import io

    from PIL import Image
    pasta = pathlib.Path(pasta)
    lado = lambda b: Image.open(io.BytesIO(b)).size[0]  # noqa: E731

    def nova(papel, velho):
        v = next(k for k, n in LADO.items() if n == lado(velho))
        f = next((pasta / f"mapas_{v}").glob(f"lacaio_{papel}.*"))
        b = f.read_bytes()
        assert b[:4] == velho[:4] or b[:2] == velho[:2], f"{f.name}: formato diferente do que está no arquivo"
        return b
    for a in map(pathlib.Path, arquivos):
        dados = a.read_bytes()
        f = {".glb": _trocar_glb, ".fbx": _trocar_fbx}[a.suffix.lower()]
        assert f(dados, lambda _p, b: b) == dados or a.suffix.lower() == ".glb", f"{a.name}: FBX com formato inesperado; nada foi mudado"
        novo = f(dados, nova)
        tmp = a.with_name(a.name + ".tmp")
        tmp.write_bytes(novo)
        tmp.replace(a)
        diz(f"{a.name}: {len(dados) / 1024:.0f} -> {len(novo) / 1024:.0f} KB, só as imagens")


def principal(arg):
    if not arg or arg[0] not in ("tudo", "base", "raios", "pintar", "exportar", "imagens", "trocar"):
        raise SystemExit(__doc__)
    if arg[0] == "trocar":
        return trocar(arg[1], arg[2:])
    if arg[0] == "imagens":
        import vitrine
        return vitrine.imagens(pathlib.Path(arg[1]).resolve())
    versoes = ("cheia", "leve") if arg[0] == "tudo" else (arg[1],)
    alta, destino = (pathlib.Path(x).resolve() for x in (arg[1:3] if arg[0] == "tudo" else arg[2:4]))
    saida = destino / "_mat"
    saida.mkdir(parents=True, exist_ok=True)
    if arg[0] != "tudo":
        return globals()[arg[0]](arg[1], alta, saida)
    import hashlib
    h = hashlib.sha1(b"".join((FONTE / f"{m}.py").read_bytes() for m in ("modelo", "baixa", "capa", "uv", "linho", "ossos", "cranio", "pose", "props")))
    h.update(f"{alta.stat().st_size} {alta.stat().st_mtime_ns}".encode() + pathlib.Path(__file__).read_text(encoding="utf-8").split("# 3. Pintura")[0].encode())
    marca = saida / "entrada.txt"
    novo = not marca.exists() or marca.read_text() != h.hexdigest()
    for v in versoes:
        for et in ("base", "raios"):
            if novo or not (saida / f"{et}_{v}.npz").exists():
                globals()[et](v, alta, saida)
        pintar(v, alta, saida)
        exportar(v, alta, saida, destino)
    marca.write_text(h.hexdigest())


if __name__ == "__main__":
    principal(sys.argv[1:])
