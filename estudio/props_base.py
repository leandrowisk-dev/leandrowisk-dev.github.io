"""
Base dos props feitos por código (setor Props): malha com UV próprio, zonas, normais, pintura
provisória, exportação e a folha de conferência com régua. Usada por personagens/<slug>/props.py.

Convenções: tudo é escrito em **milímetros** no referencial do prop e gravado em metros.
Cada malha sai com:
  - um material por superfície (o nome é a chave de `superficies` do design.json);
  - UV único de 0 a 1, sem sobreposição e sem ilha espelhada; ob["px_m"] = pixels por metro num
    quadrado de 1024 (multiplique pelo lado em uso / 1024). `no_atlas` leva o quadrado ao atlas;
  - atributos: `zona` (face, inteiro), `loc` (vértice, mm no referencial do prop, não muda ao posicionar)
    e `rel` (canto, 2 números que cada prop documenta: em geral mm ao longo e mm através).
"""
from __future__ import annotations

import math
import pathlib
import tempfile

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image

import texturas as T
from blender_lib import hex_para_linear

ESCONDIDO = 0.3          # densidade de UV das faces que quase nunca aparecem


def dist(a, b):
    return math.dist(a, b)


def mistura(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def interp(x, xs, ys):
    return float(np.interp(x, xs, ys))


def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ==========================================================================
# Malha
# ==========================================================================

class Malha:
    """Vértices soldados por posição dentro de cada `parte`; faces com zona, suavização, ilha e material.
    `loc[parte]` = função(ponto) -> mm no referencial da pintura; `fixas` = partes abertas, cuja face já vem virada."""

    def __init__(self):
        self.pts, self.idx, self.faces, self.loc, self.fixas = [], {}, [], {}, set()

    def v(self, parte, p):
        k = (parte, round(p[0], 3), round(p[1], 3), round(p[2], 3))
        if k not in self.idx:
            self.idx[k] = len(self.pts)
            self.pts.append(tuple(map(float, p)))
        return self.idx[k]

    def f(self, parte, pts, uvs, zona, grupo, ilha, mat, rel=None, dens=1.0):
        """`pts` em mm; `uvs` em mm; `rel` = 2 números por canto (padrão: o próprio UV)."""
        vv, tt, rr = [], [], []
        for p, t, r in zip(pts, uvs, rel or uvs):
            a = self.v(parte, p)
            if a not in vv:
                vv.append(a)
                tt.append(t)
                rr.append(r)
        if len(vv) >= 3:
            self.faces.append((vv, tt, zona, grupo, ilha, mat, rr, dens))

    def faixa(self, parte, P, Q, uv, zona, grupo, ilha, mat, rel=None, dens=1.0, quads=False):
        """Liga duas polilinhas P e Q (mm). `uv`/`rel`: função(ponto, lado, i) -> (a, b)."""
        rel = rel or uv
        if quads:
            seq = [(("P", i), ("P", i + 1), ("Q", i + 1), ("Q", i)) for i in range(len(P) - 1)]
        else:
            seq = ziper(P, Q)
        L = {"P": P, "Q": Q}
        for f in seq:
            self.f(parte, [L[w][i] for w, i in f], [uv(L[w][i], w, i) for w, i in f], zona, grupo, ilha, mat,
                   [rel(L[w][i], w, i) for w, i in f], dens)


def ziper(P, Q):
    """Triângulos entre duas polilinhas com número diferente de pontos, pela diagonal mais curta."""
    i = j = 0
    out = []
    while i < len(P) - 1 or j < len(Q) - 1:
        if j == len(Q) - 1:
            anda_p = True
        elif i == len(P) - 1:
            anda_p = False
        else:
            anda_p = dist(P[i + 1], Q[j]) <= dist(P[i], Q[j + 1])
        if anda_p:
            out.append((("P", i), ("P", i + 1), ("Q", j)))
            i += 1
        else:
            out.append((("P", i), ("Q", j + 1), ("Q", j)))
            j += 1
    return out


def acumulado(pts, fechado=False):
    ac = [0.0]
    seq = list(pts) + ([pts[0]] if fechado else [])
    for a, b in zip(seq, seq[1:]):
        ac.append(ac[-1] + dist(a, b))
    return ac


def loft(M, parte, aneis, zona, grupo, ilha, mat, comp=None, dens=1.0, de=0, larg=None):
    """
    Pele entre anéis fechados com o mesmo número de pontos. A costura do UV fica no ponto `de`.
    `zona`, `grupo`, `ilha`, `mat`: valor fixo ou função(i_anel, j_lado). UV = (perímetro, comprimento).
    """
    n = len(aneis[0])
    g = lambda x, i, j: x(i, j) if callable(x) else x                       # noqa: E731
    P = [acumulado([r[(de + j) % n] for j in range(n)], True) for r in aneis]
    P = [[a - p[-1] / 2 for a in p] for p in P]
    if comp is None:
        cen = [tuple(np.mean(r, axis=0)) for r in aneis]
        comp = acumulado(cen)
    for i in range(len(aneis) - 1):
        for j in range(n):
            a, b = (de + j) % n, (de + j + 1) % n
            M.f(parte, (aneis[i][a], aneis[i][b], aneis[i + 1][b], aneis[i + 1][a]),
                ((P[i][j], comp[i]), (P[i][j + 1], comp[i]), (P[i + 1][j + 1], comp[i + 1]), (P[i + 1][j], comp[i + 1])),
                g(zona, i, j), g(grupo, i, j), g(ilha, i, j), g(mat, i, j), dens=dens)


def tampa(M, parte, anel, zona, grupo, ilha, mat, eixo_u, eixo_v, dens=1.0, centro=None):
    """Fecha um anel; com `centro`, em leque (para a tampa abaulada)."""
    uv = lambda p: (Vector(p).dot(eixo_u), Vector(p).dot(eixo_v))           # noqa: E731
    eixo_u, eixo_v = Vector(eixo_u), Vector(eixo_v)
    if centro is None:
        M.f(parte, anel, [uv(p) for p in anel], zona, grupo, ilha, mat, dens=dens)
        return
    for i in range(len(anel)):
        t = (anel[i], anel[(i + 1) % len(anel)], centro)
        M.f(parte, t, [uv(p) for p in t], zona, grupo, ilha, mat, dens=dens)


def tubo_no_caminho(caminho, raio, lados, chato=1.0, largura_em=None, gira=0.0, fim=(1.0, 1.0)):
    """Anéis de um cordão/tira ao longo de pontos (mm), com transporte paralelo do referencial.
    `chato` achata a seção; `largura_em` é a direção preferida do lado largo; `fim` escala os dois extremos."""
    P = [Vector(p) for p in caminho]
    T_ = [((P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()) for i in range(len(P))]
    ref = Vector(largura_em) if largura_em is not None else (Vector((0, 0, 1)) if abs(T_[0].z) < 0.9 else Vector((1, 0, 0)))
    out, b = [], None
    for i, (p, t) in enumerate(zip(P, T_)):
        base = ref if (b is None or largura_em is not None) else b
        b = (base - base.dot(t) * t).normalized()
        n = t.cross(b)
        e = fim[0] if i == 0 else fim[1] if i == len(P) - 1 else 1.0
        # nas dobras fechadas a seção abre para manter a espessura
        r = raio[i] if hasattr(raio, "__len__") else raio
        anel = []
        for k in range(lados):
            a = 2 * math.pi * (k + 0.5) / lados + gira
            anel.append(tuple(p + b * (math.cos(a) * r * e) + n * (math.sin(a) * r * chato * e)))
        out.append(anel)
    return out


def interp_j(P0, P1, j, t):
    i = int(math.floor(j))
    f = j - i
    a = P0[i] + (P0[min(i + 1, len(P0) - 1)] - P0[i]) * f
    b = P1[i] + (P1[min(i + 1, len(P1) - 1)] - P1[i]) * f
    return a + (b - a) * t


def na_face(R0, R1, a, t, fundo):
    """Ponto na pele do cabo, na coluna `a` (inteira), a `t` entre dois anéis, afundado `fundo` mm."""
    p = Vector(mistura(R0[a], R1[a], t))
    c = Vector(mistura(np.mean(R0, axis=0), np.mean(R1, axis=0), t))
    return tuple(p + (c - p).normalized() * fundo)


def talhos(M, parte, onde, s0, s1, pele, k90, uv, ilha, mat, meia=1.5, fundo=1.7):
    """Três cortes de faca em V, em forma de folha, na coluna `k90`; as vizinhas fecham sem degrau."""
    a0, a1 = k90 - 1, k90 + 1
    dz = (-0.6, 0.5, -0.2)                                  # tortos: a mão, não a régua
    for lado, a in ((0, a0), (1, a1)):
        q = lambda k, s, f=0.0: (pele(k, s, f), uv(k, s))                    # noqa: E731
        borda = [q(a, s0)] + [q(a, s + (d if lado else -d)) for s, d in zip(onde, dz)] + [q(a, s1)]
        for i in range(4):                                  # madeira entre os cortes
            ini = q(k90, s0) if i == 0 else q(k90, onde[i - 1] + meia)
            fim = q(k90, s1) if i == 3 else q(k90, onde[i] - meia)
            c = [borda[i], ini, fim, borda[i + 1]]
            M.f(parte, [p for p, _ in c], [t for _, t in c], "cabo", "cabo", ilha, mat)
        for i, s in enumerate(onde):                        # as duas paredes do V
            for g, sinal in (("ta", -1), ("tb", 1)):
                c = [borda[i + 1], q(k90, s + sinal * meia), (pele(k90, s, fundo), uv(k90, s))]
                M.f(parte, [p for p, _ in c], [t for _, t in c], "talho", g, ilha, mat)
        fora = a0 - 1 if lado == 0 else a1 + 1              # coluna vizinha: polígono com os pontos da borda
        P, Q = [q(fora, s0), q(fora, s1)], borda
        for tri in ziper([p for p, _ in P], [p for p, _ in Q]):
            c = [(P if w == "P" else Q)[i] for w, i in tri]
            M.f(parte, [p for p, _ in c], [t for _, t in c], "cabo", "cabo", ilha, mat)


def tris(M, parte, tris, zona, grupo, ilha, mat):
    """Triângulos soltos, cada um na sua ilha, sem distorção."""
    for i, t in enumerate(tris):
        a, b, c = (Vector(p) for p in t)
        e = (b - a).normalized()
        f = (e.cross(c - a)).cross(e).normalized()
        M.f(parte, t, [((p - a).dot(e), (p - a).dot(f)) for p in (a, b, c)], zona, grupo, f"{ilha}_{i}", mat)


# ==========================================================================
# Do construtor para o Blender: normais, quinas, UV
# ==========================================================================

def montar(M, nome, mats, zonas, forte=(), margem=0.008, ordem=None):
    """
    Cria o objeto. `mats` = {nome do material: material}. `zonas` = {nome: inteiro}. `forte` = zonas
    planas que mandam na normal (a face fica lisa e o brilho mora no chanfro).
    """
    me = bpy.data.meshes.new(nome)
    me.from_pydata([(x / 1000, y / 1000, z / 1000) for x, y, z in M.pts], [], [f[0] for f in M.faces])
    ilhas = {n: i for i, n in enumerate(sorted({str(f[4]) for f in M.faces}))}
    lay = me.uv_layers.new(name="UVMap")
    rel = me.attributes.new("rel", "FLOAT2", "CORNER")
    zona = me.attributes.new("zona", "INT", "FACE")
    loc = me.attributes.new("loc", "FLOAT_VECTOR", "POINT")
    L = list(M.pts)
    for (parte, *_), i in M.idx.items():
        if parte in M.loc:
            L[i] = tuple(M.loc[parte](L[i]))
    loc.data.foreach_set("vector", np.array(L, np.float32).ravel())
    usados = [k for k in (ordem or mats) if any(f[5] == k for f in M.faces)]
    for k in usados:
        me.materials.append(mats[k])
    for p, f in zip(me.polygons, M.faces):
        i = ilhas[str(f[4])]
        p.material_index = usados.index(f[5])
        p.use_smooth = True
        zona.data[p.index].value = zonas[f[2]]
        for li, (a, b), r in zip(p.loop_indices, f[1], f[6]):
            lay.data[li].uv = (a * f[7] / 1000 + 10 * i, b * f[7] / 1000)
            rel.data[li].vector = r
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    _virar_para_fora(me, {i for (p, *_), i in M.idx.items() if p in M.fixas})
    me.update()
    _desespelhar(me, [f[4] for f in M.faces])
    _empacotar(ob, margem)
    _normais(ob, [f[3] for f in M.faces], {zonas[z] for z in forte})
    me.calc_loop_triangles()
    ob["triangulos"] = len(me.loop_triangles)
    return ob


def _pecas(bm):
    vistos, out = set(), []
    for f0 in bm.faces:
        if f0 in vistos:
            continue
        pilha, comp = [f0], []
        vistos.add(f0)
        while pilha:
            f = pilha.pop()
            comp.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in vistos:
                        vistos.add(g)
                        pilha.append(g)
        out.append(comp)
    return out


def _volume(faces):
    c = sum((f.calc_center_median() for f in faces), Vector()) / len(faces)
    v = 0.0
    for f in faces:
        q = [x.co - c for x in f.verts]
        for k in range(1, len(q) - 1):
            v += q[0].dot(q[k].cross(q[k + 1])) / 6
    return v


def _virar_para_fora(me, fixos=()):
    bm = bmesh.new()
    bm.from_mesh(me)
    soltas = [f for f in bm.faces if f.verts[0].index not in fixos]
    bmesh.ops.recalc_face_normals(bm, faces=soltas)
    for comp in _pecas(bm):
        if comp[0].verts[0].index not in fixos and _volume(comp) < 0:
            bmesh.ops.reverse_faces(bm, faces=comp)
    bm.to_mesh(me)
    bm.free()


def _desespelhar(me, ilhas):
    lay = me.uv_layers.active
    area, laces = {}, {}
    for p, i in zip(me.polygons, ilhas):
        q = [lay.data[li].uv.copy() for li in p.loop_indices]
        area[i] = area.get(i, 0) + sum((q[k] - q[0]).cross(q[k + 1] - q[0]) for k in range(1, len(q) - 1))
        laces.setdefault(i, []).extend(p.loop_indices)
    for i, a in area.items():
        if a < 0:
            for li in laces[i]:
                lay.data[li].uv.y *= -1


def _empacotar(ob, margem):
    me = ob.data
    for o in bpy.context.view_layer.objects:
        o.select_set(o == ob)
    bpy.context.view_layer.objects.active = ob
    for p in me.polygons:
        p.select = True
    bpy.context.scene.tool_settings.use_uv_select_sync = True
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", scale=True, margin_method="FRACTION",
                            margin=margem, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.select_set(False)
    ob["px_m"] = round(densidade(ob)[0] * 1024)


def densidade(ob):
    """(mediana, mínimo, máximo) da escala do UV: unidades de UV por metro, por face."""
    me = ob.data
    lay, r = me.uv_layers.active.data, []
    for p in me.polygons:
        q = [lay[li].uv for li in p.loop_indices]
        a = abs(sum((q[k] - q[0]).cross(q[k + 1] - q[0]) for k in range(1, len(q) - 1))) / 2
        if p.area > 1e-8:
            r.append((math.sqrt(a / p.area), p.area))
    v = np.array(r)
    o = np.argsort(v[:, 0])
    ac = np.cumsum(v[o, 1]) / v[:, 1].sum()
    q = lambda x: float(v[o, 0][np.searchsorted(ac, x)])                     # noqa: E731
    return q(0.5), q(0.03), q(0.97)


def _normais(ob, grupos, forte):
    """Quina viva entre grupos; dentro do grupo, normal ponderada por área e ângulo."""
    me = ob.data
    zonas = me.attributes["zona"].data
    soma = {}
    for p, g in zip(me.polygons, grupos):
        vs = [me.vertices[i].co for i in p.vertices]
        n = len(vs)
        k_ = 8 if zonas[p.index].value in forte else 1
        for k, vi in enumerate(p.vertices):
            a, b = vs[k - 1] - vs[k], vs[(k + 1) % n] - vs[k]
            soma[(vi, g)] = soma.get((vi, g), Vector()) + p.normal * (a.angle(b, 0.0) * p.area * k_)
    da_aresta = {}
    for p, g in zip(me.polygons, grupos):
        for ch in p.edge_keys:
            da_aresta.setdefault(ch, set()).add(g)
    for e in me.edges:
        e.use_edge_sharp = len(da_aresta[e.key]) > 1
    me.normals_split_custom_set([tuple(soma[(vi, g)].normalized())
                                 for p, g in zip(me.polygons, grupos) for vi in p.vertices])


def no_atlas(ob, x_px, y_px, lado_px, atlas_px):
    """Leva o quadrado 0–1 do prop para um quadrado de `lado_px` no atlas (canto de baixo à esquerda)."""
    for d in ob.data.uv_layers.active.data:
        d.uv = ((x_px + d.uv[0] * lado_px) / atlas_px, (y_px + d.uv[1] * lado_px) / atlas_px)
    return ob


# ==========================================================================
# No personagem
# ==========================================================================

def prender_no_osso(ob, arm, osso, mt=None):
    """Leva o prop ao lugar no DESCANSO por `mt` (prop -> mundo; padrão: cabeça e eixos do osso) e o
    prende 100% em `osso`."""
    if mt is None:
        mt = arm.matrix_world @ arm.data.bones[osso].matrix_local
    ob.data.transform(mt)
    ob.data.update()
    for g in list(ob.vertex_groups):
        ob.vertex_groups.remove(g)
    ob.vertex_groups.new(name=osso).add(range(len(ob.data.vertices)), 1.0, "REPLACE")
    if not any(md.type == "ARMATURE" for md in ob.modifiers):
        ob.modifiers.new("Armature", "ARMATURE").object = arm
    ob.parent = arm
    ob.matrix_parent_inverse = arm.matrix_world.inverted()
    return ob


def exportar(obs, caminho):
    """props/<nome>.glb: origem na pega, sem esqueleto."""
    caminho = pathlib.Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    obs = list(obs) if hasattr(obs, "__iter__") else [obs]
    for o in bpy.context.view_layer.objects:
        o.select_set(o in obs)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.gltf(filepath=str(caminho), export_format="GLB", use_selection=True, export_normals=True,
                              export_apply=True, export_skins=False, export_animations=False, export_cameras=False,
                              export_lights=False, export_yup=True, export_image_format="AUTO")
    return caminho


# ==========================================================================
# Pintura provisória: um jogo de mapas por prop (cor, ORM, normal), por posição na peça
# ==========================================================================

def campos(ob, n):
    """Por texel coberto: loc (mm, N×3), rel (N×2), zona (N), nrm (N×3), mat (nomes), texel (mm)."""
    me = ob.data
    F = []
    for m in me.materials:
        c = T.campos_por_texel(m, n)
        s = c["obj"] == [o.name for o in c["objs"]].index(ob.name)
        rc = np.array(np.nonzero(c["mask"])).T[s]
        F.append((rc, *(c[k][s] for k in ("nrm", "face", "bar", "tri", "loops")), np.full(s.sum(), m.name, object)))
    rc, nrm, face, bar, tri, lup, mat = (np.concatenate(x) for x in zip(*F))
    loc = np.zeros(len(me.vertices) * 3, np.float32)
    me.attributes["loc"].data.foreach_get("vector", loc)
    rel = np.zeros(len(me.loops) * 2, np.float32)
    me.attributes["rel"].data.foreach_get("vector", rel)
    zona = np.zeros(len(me.polygons), np.int32)
    me.attributes["zona"].data.foreach_get("value", zona)
    return {"rc": rc, "nrm": nrm, "face": face, "mat": mat, "zona": zona[face],
            "loc": np.einsum("ij,ijk->ik", bar, loc.reshape(-1, 3)[tri]),
            "rel": np.einsum("ij,ijk->ik", bar, rel.reshape(-1, 2)[lup]),
            "ob": ob, "texel": 1000.0 / (densidade(ob)[0] * n), "n": n}


def lin(hexa):
    return np.array(hex_para_linear(hexa)[:3], np.float32)


def tinta(base, alvo, k):
    """Mistura linear de cores por texel: k = 0 fica `base`, 1 fica `alvo`."""
    return base + (alvo - base) * np.broadcast_to(np.asarray(k, np.float32), (len(base),))[:, None]


def ruido(loc, celula, seed, oitavas=3, estica=(1, 1, 1)):
    """Ruído 3D em mm, em [-1, 1]; `estica` > 1 alonga no eixo."""
    return T.ruido3((loc / np.array(estica, np.float32)).astype(np.float64), celula, seed, oitavas) * 2 - 1


def veio(loc, seed=3, anel=3.2, longo=26.0):
    """Madeira com veio ao longo de Z. Devolve (tom -1 a 1, altura mm)."""
    w = loc.copy()
    w[:, 0] += 2.2 * ruido(loc, 26, seed, 2, (1, 1, 6)) + 0.45 * ruido(loc, 5, seed + 1, 2, (1, 1, longo))
    fase = (w[:, 0] * 0.83 + w[:, 1] * 0.56) / anel
    a = fase - np.floor(fase)
    tardio = np.exp(-((a - 0.82) / 0.13) ** 2)                 # lenho tardio: linha escura e dura
    fibra = ruido(loc, 1.1, seed + 2, 2, (1, 1, longo))
    poro = suave(0.45, 0.8, ruido(loc, 0.9, seed + 3, 1, (1, 1, 14)))
    return 0.55 * fibra - 0.9 * tardio - 0.6 * poro + 0.25, 0.10 * tardio + 0.07 * fibra - 0.16 * poro


def martelado(loc, marca, fundo, seed=11):
    """
    Batidas rasas de martelo de ~`marca` mm, uma por cima da outra: calotas que se cortam em quina macia,
    umas fundas e outras quase apagadas. Devolve (altura mm, quanto é quina entre batidas 0-1).
    """
    rng = np.random.default_rng(seed)
    tab = rng.random((1 << 14, 5)).astype(np.float32)
    p = (loc + 0.20 * marca * np.stack([ruido(loc, marca * .8, seed + k, 2) for k in range(3)], -1)) / marca
    i = np.floor(p).astype(np.int64)
    v = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i + np.array([dx, dy, dz])
                t = tab[(c[:, 0] * 7349 + c[:, 1] * 9151 + c[:, 2] * 4877) & 0x3FFF]
                d2 = ((c + 0.1 + 0.8 * t[:, :3] - p) ** 2).sum(1)
                v.append(d2 * (0.75 + 0.5 * t[:, 3]) + 0.28 * t[:, 4])       # peso: batida forte cobre a vizinha
    v = np.sort(np.stack(v), 0)[:4]
    k = 0.055
    h = -k * np.log(np.exp(-(v - v[0]) / k).sum(0)) + v[0]                   # mínimo suave: quina arredondada
    gasto = 0.55 + 0.45 * suave(-0.5, 0.4, ruido(loc, marca * 2.6, seed + 9, 2))
    alt = fundo * 1.5 * (h - 0.35) * gasto + 0.10 * fundo * ruido(loc, marca / 3, seed + 7, 3)
    return alt, suave(0.10, 0.0, v[1] - v[0]) * gasto


def couro(L, d):
    """Couro da tira: grão, quina clara e lisa, encardido."""
    d1, d2, _ = T.voronoi3(L.astype(np.float64), 1.1, 61)
    sulco = np.clip((d2 - d1) * 3, 0, 1)
    mancha = ruido(L, 14, 62, 3)
    cor = tinta(np.broadcast_to(lin(d["base"]), (len(L), 3)), lin(d["vinco"]), np.clip(0.35 - 0.5 * mancha - 0.25 * sulco, 0, 1))
    cor = tinta(cor, lin(d["quina"]), np.clip(0.5 * mancha, 0, 1))
    return cor, 0.60 - 0.10 * mancha + 0.06 * (1 - sulco), 0.10 * sulco


def aplicar_pintura(ob, pintor, n=1024, pasta=None, amostra=1.0):
    """
    Pinta o prop inteiro num jogo de mapas (n × n) e liga nos materiais dele. `pintor(c)` recebe `campos` e
    devolve cor (N, 3) linear, rug (N), met (N) e h (N, mm).
    """
    pasta = pathlib.Path(pasta or tempfile.mkdtemp(prefix="props_"))
    pasta.mkdir(parents=True, exist_ok=True)
    c = campos(ob, n)
    cor, rug, met, h = pintor(c)
    r, k = c["rc"].T
    mask = np.zeros((n, n), bool)
    mask[r, k] = True

    def img(v):
        a = np.zeros((n, n) + np.shape(v)[1:], np.float32)
        a[r, k] = v
        return T.dilatar(a, mask, 8)
    u8 = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)          # noqa: E731
    H = img(h.astype(np.float32))
    nrm = T.normal_gl(H, 1.0 / c["texel"])
    mapas = {"cor": u8(T.srgb(img(cor))), "orm": u8(img(np.stack([np.ones_like(rug), rug, met], -1))), "nrm": T._nrm_para_u8(nrm)}
    im = {}
    for ch, a in mapas.items():
        f = pasta / f"{ob.name}_{ch}.jpg"
        Image.fromarray(a, "RGB").save(f, quality=93, subsampling=0)
        im[ch] = bpy.data.images.load(str(f), check_existing=False)
        im[ch].colorspace_settings.name = "sRGB" if ch == "cor" else "Non-Color"
        im[ch].pack()
    for m in ob.data.materials:
        N, L = m.node_tree.nodes, m.node_tree.links
        b = next(x for x in N if x.type == "BSDF_PRINCIPLED")
        t = {ch: N.new("ShaderNodeTexImage") for ch in im}
        for i, ch in enumerate(im):
            t[ch].image, t[ch].location = im[ch], (-700, 300 - 300 * i)
        s, nm = N.new("ShaderNodeSeparateColor"), N.new("ShaderNodeNormalMap")
        L.new(t["cor"].outputs["Color"], b.inputs["Base Color"])
        L.new(t["orm"].outputs["Color"], s.inputs["Color"])
        L.new(s.outputs["Green"], b.inputs["Roughness"])
        L.new(s.outputs["Blue"], b.inputs["Metallic"])
        L.new(t["nrm"].outputs["Color"], nm.inputs["Color"])
        L.new(nm.outputs["Normal"], b.inputs["Normal"])
    return mapas


# ==========================================================================
# Conferência
# ==========================================================================

def conferir(ob):
    """Números da malha: triângulos, faces degeneradas, UV fora/sobreposto, arestas abertas, dimensões."""
    me = ob.data
    me.calc_loop_triangles()
    n = 1024
    cont = np.zeros((n, n), np.int32)
    lay = me.uv_layers.active.data
    uv = np.array([d.uv for d in lay])
    for t in me.loop_triangles:
        q = uv[list(t.loops)] * n - 0.5
        x0, x1 = math.ceil(q[:, 0].min()), math.floor(q[:, 0].max())
        y0, y1 = math.ceil(q[:, 1].min()), math.floor(q[:, 1].max())
        if x1 < x0 or y1 < y0:
            continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
        (ax, ay), (bx, by), (cx, cy) = q
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-9:
            continue
        a = ((by - cy) * (xx - cx) + (cx - bx) * (yy - cy)) / den
        b = ((cy - ay) * (xx - cx) + (ax - cx) * (yy - cy)) / den
        d = (a > 1e-4) & (b > 1e-4) & (1 - a - b > 1e-4)
        cont[yy[d], xx[d]] += 1
    faces_por_aresta = {}
    for p in me.polygons:
        for e in p.edge_keys:
            faces_por_aresta[e] = faces_por_aresta.get(e, 0) + 1
    dm, d0, d1 = densidade(ob)
    co = np.array([v.co for v in me.vertices]) * 1000
    return {"triangulos": len(me.loop_triangles), "area_zero": sum(t.area < 1e-10 for t in me.loop_triangles),
            "uv_min_max": (round(float(uv.min()), 3), round(float(uv.max()), 3)),
            "uv_sobreposto_px": int((cont > 1).sum()), "uv_uso": round(float((cont > 0).mean()), 2),
            "px_m_em_1024": [round(x * 1024) for x in (d0, dm, d1)],
            "arestas_abertas": sum(v == 1 for v in faces_por_aresta.values()),
            "arestas_3_faces": sum(v > 2 for v in faces_por_aresta.values()),
            "min_mm": co.min(0).round(1).tolist(), "max_mm": co.max(0).round(1).tolist()}


# ---- estúdio e folha ------------------------------------------------------

def estudio(centro_mm=(0, 0, 0), gira_luz=(0.0, 1.0)):
    """Painéis claros separados por vãos escuros: é o que faz o metal ler como metal. `gira_luz` = (graus em Z, força)."""
    for o in [o for o in bpy.data.objects if o.name.startswith("painel")]:
        bpy.data.objects.remove(o, do_unlink=True)
    centro, rot, luzes = Vector(centro_mm) / 1000, Matrix.Rotation(math.radians(gira_luz[0]), 3, "Z"), []
    w = bpy.data.worlds.new("estudio")
    w.use_nodes = True
    N, L_ = w.node_tree.nodes, w.node_tree.links              # sala escura, com um degradê fraco: nada reflete preto puro
    g, x, r = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMapRange")
    c = N.new("ShaderNodeMix")
    c.data_type = "RGBA"
    c.inputs[6].default_value, c.inputs[7].default_value = (0.025, 0.024, 0.026, 1), (0.16, 0.18, 0.22, 1)
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.55, -0.75      # o vetor entra na sala
    L_.new(g.outputs["Incoming"], x.inputs[0])
    L_.new(x.outputs["Z"], r.inputs["Value"])
    L_.new(r.outputs["Result"], c.inputs[0])
    L_.new(c.outputs[2], N["Background"].inputs["Color"])
    bpy.context.scene.world = w
    # (azimute, elevação, largura, altura, brilho, cor), a 0,9 m do objeto, virados para ele; az 0 = de frente.
    # Perto assim, uma face plana reflete um degradê, e não uma cor só.
    for az, el, lg, al, e, cor in ((-48, 36, 0.34, 0.80, 8.0, (1, .93, .84)), (40, 16, 0.13, 0.95, 6.0, (.88, .93, 1)),
                                   (2, 74, 0.90, 0.20, 6.0, (1, .98, .95)), (-12, -38, 0.80, 0.09, 3.0, (1, .9, .8)),
                                   (128, 25, 0.26, 0.80, 8.0, (.80, .89, 1)), (-135, 30, 0.20, 0.80, 7.0, (.85, .92, 1)),
                                   (80, 8, 0.07, 0.9, 6.0, (1, 1, 1)), (-88, -4, 0.06, 0.9, 5.0, (1, .97, .92))):
        a, b = math.radians(az), math.radians(el)
        pos = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))) * 0.9
        L = bpy.data.lights.new("painel", "AREA")
        L.shape, L.size, L.size_y = "RECTANGLE", lg, al
        L.energy, L.color = e * lg * al * math.pi * gira_luz[1], cor
        o = bpy.data.objects.new("painel", L)
        o.location, o.rotation_euler = centro + rot @ pos, (rot @ -pos).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(o)
        luzes.append(o)
    return luzes


def foto(caminho, alvo_mm, az, el, largura_mm, px=(500, 500), gira=0.0, amostras=96, foco=None):
    """Câmera ortográfica: `largura_mm` = largura do quadro. Fundo transparente. Devolve px por mm."""
    cena = bpy.context.scene
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    cena.collection.objects.link(cam)
    q = (-d).to_track_quat("-Z", "Y") @ Matrix.Rotation(math.radians(gira), 3, "Z").to_quaternion()
    cam.location, cam.rotation_euler = Vector(alvo_mm) / 1000 + d * 1.5, q.to_euler()
    cd.type, cd.clip_start, cd.clip_end = "ORTHO", 0.01, 10
    cd.ortho_scale = largura_mm / 1000 * max(1.0, px[1] / px[0])
    cena.camera = cam
    r, c = cena.render, cena.cycles
    r.engine, c.device, c.samples = "CYCLES", "CPU", amostras
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    r.threads_mode, r.threads = "FIXED", 2
    r.film_transparent = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = px[0], px[1], 100
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    cena.view_settings.view_transform, cena.view_settings.look = "Standard", "None"
    r.filepath = str(caminho)
    for m in ("filename", "date", "time", "render_time", "camera", "scene", "frame", "hostname", "memory"):
        if hasattr(r, "use_stamp_" + m):
            setattr(r, "use_stamp_" + m, False)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    return px[0] / largura_mm


def folha(quadros, caminho, largura, altura, titulo, fundo=((74, 80, 90), (44, 48, 56))):
    """Monta a folha. Cada quadro: dict(img, x, y, rotulo, px_mm, regua (mm; 0 = sem))."""
    from PIL import ImageDraw, ImageFont
    g = np.linspace(0, 1, altura)[:, None, None]
    base = (np.array(fundo[0]) * (1 - g) + np.array(fundo[1]) * g) * np.ones((1, largura, 1))
    F = Image.fromarray(base.astype(np.uint8), "RGB")
    d = ImageDraw.Draw(F)
    try:
        ft = ImageFont.truetype("DejaVuSans.ttf", 17)
        fg = ImageFont.truetype("DejaVuSans-Bold.ttf", 24)
    except OSError:
        ft = ImageFont.load_default(17)
        fg = ImageFont.load_default(24)
    d.text((24, 16), titulo, font=fg, fill=(238, 238, 234))
    for q in quadros:
        im = Image.open(q["img"]).convert("RGBA")
        F.paste(im, (q["x"], q["y"]), im)
        d.text((q["x"] + 6, q["y"] - 22), q["rotulo"], font=ft, fill=(222, 224, 226))
        if q.get("regua"):
            w = q["regua"] * q["px_mm"]
            x0, y0 = q["x"] + 8, q["y"] + im.height + 8
            div = 10 if q["regua"] >= 50 else 4
            for i in range(div):
                cx = (245, 245, 240) if i % 2 == 0 else (30, 32, 36)
                d.rectangle([x0 + w * i / div, y0, x0 + w * (i + 1) / div, y0 + 7], fill=cx)
            d.rectangle([x0, y0, x0 + w, y0 + 7], outline=(245, 245, 240))
            d.text((x0 + w + 8, y0 - 8), f"{q['regua'] / 10:g} cm", font=ft, fill=(245, 245, 240))
    F.save(caminho, optimize=True)
    return caminho
