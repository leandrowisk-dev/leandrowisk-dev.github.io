"""Props de Venâncio Cardo (setor Props). Usado por modelo.py; ver props.md.

Uma função por prop. Cada uma recebe os materiais da paleta (`m`) e devolve
objetos já nomeados com o nome da peça do design. Cada prop é modelado no
referencial dele mesmo:
  - origem na pega (cajado: centro do punho fechado) ou no ponto de fixação
    (livro: argola da corrente; corrente, tinteiro e crânio do cinto: o ponto
    onde prendem no cinto; campainha: o ponto de suspensão sob o queixo;
    rosário: centro do punho esquerdo; almas: a base da chama);
  - +Z é o comprimento (o cajado sobe em +Z; o que pende desce em -Z);
  - -Y é a frente do prop (a face do crânio, a capa do livro, o lado de fora).

As peças rígidas do mesmo prop e do mesmo osso saem numa malha só, com um
material por face (variantes "<cor>__<superficie>" do design.json; nenhuma cor
nova). O que pende numa cadeia de ossos (campainha, corrente) fica em malha própria.
Os ossos (crânios, vértebras, sacro, falanges) nascem de um campo de distância
em numpy, com a normal do campo em cada canto (`osso_sdf`).

Tudo se assenta por raio/BVH no pano que recebe: nenhuma posição fixa de roupa.
Os pesos vêm do ponto do pano onde a peça encosta (`PESOS`, `pesos_finais`).

Acabamento: chanfro (Bevel com harden normals) nas quinas que pegam luz,
Smooth by Angle (shade_auto_smooth) e Weighted Normal nas peças duras. UV:
cada peça nasce com UV em metros (analítica nos tubos e tornos, Smart UV
Project nas demais); cada prop é empacotado em 0–1 e todos ficam com a MESMA
densidade de texel (a do cajado, o prop maior). `TEXEL` guarda o valor final.

Montagem no Venâncio: `montar(m, ctx)` calcula as posições (pose de
apresentação para o que vai na mão, descanso para o quadril), constrói os
props, iguala a densidade de texel, exporta props/<nome>.glb e prende cada
um no osso com `prender`.
"""
import json
import math
import pathlib
import random

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc

from humano import prender, posar, pose_descanso

P = "mixamorig:"
TEXEL = {"uv_por_m": None}      # preenchido por igualar_texel()
RELATORIO = {}                  # posições e medidas finais (impressas pelo modelo.py)
SEC = {}                        # âncoras dos ossos sec_ dos props (mesmos nomes das constantes do animacao.py)


# ==========================================================================
# Materiais: só a paleta e as variantes "<cor>__<superficie>" do design
# ==========================================================================

def mat(m, chave):
    """Material da paleta ou variante de superfície (mesma cor, outro nome)."""
    if chave not in m:
        existente = bpy.data.materials.get(chave)
        if existente is None:
            base = chave.split("__")[0]
            existente = m[base].copy()          # mesma cor e rugosidade da paleta
            existente.name = chave
        m[chave] = existente
    m[chave].use_backface_culling = False
    return m[chave]


# ==========================================================================
# Utilitários de malha
# ==========================================================================

def _ativo(ob):
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)


def _aplicar_mods(ob):
    _ativo(ob)
    for md in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)


def malha(nome, verts, faces, material, uvs=None, suave=True):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(material)
    for p in me.polygons:
        p.use_smooth = suave
    if uvs is not None:
        lay = me.uv_layers.new(name="UVMap")
        for p, fuv in zip(me.polygons, uvs):
            for li, uv in zip(p.loop_indices, fuv):
                lay.data[li].uv = uv
    return ob


def juntar(objs, nome):
    objs = [o for o in objs if o is not None]
    if len(objs) > 1:
        _ativo(objs[0])
        for o in objs[1:]:
            o.select_set(True)
        bpy.ops.object.join()
    ob = objs[0]
    ob.name = ob.data.name = nome
    return ob


def transformar(ob, mt):
    ob.data.transform(mt)
    ob.data.update()
    return ob


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def matriz_eixos(x, y, z, origem):
    mt = Matrix((x, y, z)).transposed().to_4x4()
    mt.translation = Vector(origem)
    return mt


def _perp(t):
    u = Vector((1, 0, 0)).cross(t)
    if u.length < 1e-6:
        u = Vector((0, 1, 0)).cross(t)
    return u.normalized()


def suavizar_caminho(pts, n=4):
    """Catmull-Rom: passa por todos os pontos, com `n` subdivisões por trecho."""
    pts = [Vector(p) for p in pts]
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (3 * p1 - p0 - 3 * p2 + p3) * t * t * t))
    out.append(pts[-1])
    return out


def circulo(lados, fase=0.0, sx=1.0, sy=1.0):
    return [(sx * math.cos(2 * math.pi * k / lados + fase), sy * math.sin(2 * math.pi * k / lados + fase))
            for k in range(lados)]


def retangulo(espessura, largura):
    """Seção de tira: espessura no eixo `u` (normal), largura no eixo `v`."""
    e, w = espessura / 2, largura / 2
    return [(-e, -w), (e, -w), (e, w), (-e, w)]


def varrer(nome, pts, perfil, material, escala=1.0, ref=(0, 0, 1), normais=None, fechado=False,
           tampas=True, partes_uv=1, suave=True):
    """
    Varre um perfil 2D (u, v) ao longo de uma polilinha. `u` = ref × tangente
    (ou a normal dada por ponto em `normais`), `v` = tangente × u. UV em metros:
    U ao redor do perfil (proporcional à escala de cada anel), V ao longo.
    `partes_uv` corta o UV em ilhas ao longo do comprimento (peças longas).
    """
    pts = [Vector(p) for p in pts]
    n, L = len(pts), len(perfil)
    esc = [escala] * n if isinstance(escala, (int, float)) else list(escala)
    if fechado:
        tang = [(pts[(i + 1) % n] - pts[(i - 1) % n]).normalized() for i in range(n)]
    else:
        tang = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    us = []
    if normais is not None:
        for t, nn in zip(tang, normais):
            nn = Vector(nn)
            u = nn - nn.dot(t) * t
            us.append(u.normalized() if u.length > 1e-8 else (us[-1] if us else _perp(t)))
    else:
        u = Vector(ref).cross(tang[0])
        u = u.normalized() if u.length > 1e-6 else _perp(tang[0])
        for i in range(n):
            if i > 0:
                u = tang[i - 1].rotation_difference(tang[i]) @ u
                u = (u - u.dot(tang[i]) * tang[i]).normalized()
            us.append(u)
    verts = []
    for i in range(n):
        u = us[i]
        v = tang[i].cross(u)
        for a, b in perfil:
            verts.append(pts[i] + (u * a + v * b) * esc[i])
    per = [0.0]
    for k in range(L):
        per.append(per[-1] + (Vector(perfil[(k + 1) % L]) - Vector(perfil[k])).length)
    V = [0.0]
    for i in range(1, n):
        V.append(V[-1] + (pts[i] - pts[i - 1]).length)
    total = V[-1] + ((pts[0] - pts[-1]).length if fechado else 0.0)
    nseg = n if fechado else n - 1
    largura_u = per[-1] * max(esc) + 0.05
    faces, uvs = [], []
    for i in range(nseg):
        j = (i + 1) % n
        vi = V[i]
        vj = V[i] + (pts[j] - pts[i]).length
        parte = min(partes_uv - 1, int((vi + vj) / 2 / max(total, 1e-9) * partes_uv))
        v0 = parte * total / partes_uv
        ou = parte * largura_u
        for k in range(L):
            a, b = i * L + k, i * L + (k + 1) % L
            c, d = j * L + (k + 1) % L, j * L + k
            faces.append((a, b, c, d))
            cu = per[-1] / 2
            uvs.append([(ou + (per[k] - cu) * esc[i], vi - v0), (ou + (per[k + 1] - cu) * esc[i], vi - v0),
                        (ou + (per[k + 1] - cu) * esc[j], vj - v0), (ou + (per[k] - cu) * esc[j], vj - v0)])
    if tampas and not fechado:
        faces.append(tuple(reversed(range(L))))
        uvs.append([(-1 - a * esc[0], b * esc[0]) for a, b in reversed(perfil)])
        faces.append(tuple(range((n - 1) * L, n * L)))
        uvs.append([(-2 + a * esc[-1], b * esc[-1]) for a, b in perfil])
    return malha(nome, verts, faces, material, uvs, suave)


def tubo(nome, pts, raios, material, lados=8, **kw):
    return varrer(nome, pts, circulo(lados), material, escala=raios, **kw)


def toro(nome, R, r, material, seg=10, lados=4, alongar=1.0, mt=None):
    """Anel no plano XY (alongado em X por `alongar`, para elos)."""
    pts = [Vector((R * alongar * math.cos(2 * math.pi * k / seg), R * math.sin(2 * math.pi * k / seg), 0))
           for k in range(seg)]
    ob = varrer(nome, pts, circulo(lados, math.pi / lados), material, escala=r, ref=(0, 0, 1),
                fechado=True, tampas=False)
    if mt is not None:
        transformar(ob, mt)
    return ob


def torno(nome, perfil, material, lados=16, inverter=False):
    """Superfície de revolução em Z a partir de [(raio, z), ...]; raio 0 vira polo. UV em metros.
    A normal sai para fora quando o perfil sobe; perfis que descem pedem `inverter=True`."""
    verts, faces, uvs, idx = [], [], [], []
    for r, z in perfil:
        if r <= 1e-7:
            idx.append([len(verts)] * (lados + 1))
            verts.append((0.0, 0.0, z))
        else:
            ids = []
            for k in range(lados):
                a = 2 * math.pi * k / lados
                ids.append(len(verts))
                verts.append((r * math.cos(a), r * math.sin(a), z))
            idx.append(ids + [ids[0]])
    S = [0.0]
    for i in range(1, len(perfil)):
        S.append(S[-1] + math.hypot(perfil[i][0] - perfil[i - 1][0], perfil[i][1] - perfil[i - 1][1]))
    for i in range(len(perfil) - 1):
        r0, r1 = perfil[i][0], perfil[i + 1][0]
        for k in range(lados):
            u0, u1 = (k / lados - 0.5), ((k + 1) / lados - 0.5)
            q = [idx[i][k], idx[i][k + 1], idx[i + 1][k + 1], idx[i + 1][k]]
            uv = [(u0 * 2 * math.pi * r0, S[i]), (u1 * 2 * math.pi * r0, S[i]),
                  (u1 * 2 * math.pi * r1, S[i + 1]), (u0 * 2 * math.pi * r1, S[i + 1])]
            if r0 <= 1e-7:
                q, uv = q[1:], uv[1:]
            elif r1 <= 1e-7:
                q, uv = q[:3], uv[:3]
            if inverter:
                q, uv = q[::-1], uv[::-1]
            faces.append(tuple(q))
            uvs.append(uv)
    return malha(nome, verts, faces, material, uvs)


def caixa(nome, centro, dims, material, chanfro=0.0, seg=2, mt=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * dims[0], v.co.y * dims[1], v.co.z * dims[2])) + Vector(centro)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(material)
    if chanfro > 0:
        chanfrar(ob, chanfro, seg)
    if mt is not None:
        transformar(ob, mt)
    return ob


def esfera(nome, centro, raios, material, seg=12, aneis=8):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=aneis, radius=1.0)
    if isinstance(raios, (int, float)):
        raios = (raios, raios, raios)
    for v in bm.verts:
        v.co = Vector((v.co.x * raios[0], v.co.y * raios[1], v.co.z * raios[2])) + Vector(centro)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(material)
    for p in me.polygons:
        p.use_smooth = True
    return ob


# ==========================================================================
# Acabamento: chanfro, normais e UV
# ==========================================================================

def chanfrar(ob, largura, seg=2, angulo=30, perfil=0.7):
    """Bevel (guia 5.1): só arestas mais vivas que `angulo`, normais endurecidas."""
    bv = ob.modifiers.new("chanfro", "BEVEL")
    bv.width = largura
    bv.segments = seg
    bv.profile = perfil
    bv.limit_method = "ANGLE"
    bv.angle_limit = math.radians(angulo)
    bv.miter_outer = "MITER_ARC"
    bv.use_clamp_overlap = True
    bv.harden_normals = True
    bv.face_strength_mode = "FSTR_AFFECTED"
    _aplicar_mods(ob)
    return ob


def uv_smart(ob, angulo=66):
    """Smart UV Project e depois escala em metros (1 unidade de UV = 1 m)."""
    _ativo(ob)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angulo), island_margin=0.0, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    a3, a2 = _areas(ob)
    s = math.sqrt(a3 / max(a2, 1e-12))
    for d in ob.data.uv_layers.active.data:
        d.uv = d.uv * s
    return ob


def _areas(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    uv = bm.loops.layers.uv.active
    a3 = sum(f.calc_area() for f in bm.faces)
    a2 = 0.0
    for f in bm.faces:
        p = [lp[uv].uv for lp in f.loops]
        a2 += sum(abs((p[i] - p[0]).cross(p[i + 1] - p[0])) / 2 for i in range(1, len(p) - 1))
    bm.free()
    return a3, a2


def densidade(ob):
    """Unidades de UV por metro (× resolução da textura = px/m)."""
    a3, a2 = _areas(ob)
    return math.sqrt(a2 / max(a3, 1e-12))


def acabar(ob, angulo=35, wn=True):
    """UV (se faltar), Smooth by Angle e Weighted Normal aplicados na malha."""
    if not ob.data.uv_layers:
        uv_smart(ob)
    _ativo(ob)
    for p in ob.data.polygons:
        p.use_smooth = True
    try:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(angulo))
    except Exception:           # sem o asset "Smooth by Angle": arestas duras à mão
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        for e in bm.edges:
            if e.is_manifold and e.calc_face_angle(0) > math.radians(angulo):
                e.smooth = False
        bm.to_mesh(ob.data)
        bm.free()
    if wn:
        w = ob.modifiers.new("normais", "WEIGHTED_NORMAL")
        w.mode = "FACE_AREA"
        w.weight = 50
        w.keep_sharp = True
        w.use_face_influence = True
    _aplicar_mods(ob)
    return ob


def empacotar_uv(ob, escalar=True, margem=0.01):
    """Ilhas sem sobreposição dentro de 0–1 (sem girar: o veio segue V)."""
    _ativo(ob)
    bpy.context.scene.tool_settings.use_uv_select_sync = True
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=False, scale=escalar, margin_method="ADD" if not escalar else "FRACTION",
                            margin=margem, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")


def igualar_texel(objs, referencia):
    """
    A `referencia` (o prop maior) é empacotada enchendo o quadrado 0–1; a
    densidade dela vira a de todos. Os outros são escalados para essa
    densidade e empacotados sem reescalar (cabem com folga).
    """
    empacotar_uv(referencia, True, 0.01)
    fator = 1.0
    for _ in range(6):            # se algum prop não couber em 0–1, todos descem juntos
        alvo = densidade(referencia) * fator
        estourou = False
        for ob in objs:
            k = alvo / densidade(ob)
            for d in ob.data.uv_layers.active.data:
                d.uv = d.uv * k
            if ob is not referencia:
                empacotar_uv(ob, False, 0.008)
            if max(max(d.uv.x, d.uv.y) for d in ob.data.uv_layers.active.data) > 0.995:
                estourou = True
        if not estourou:
            break
        fator = 0.93
    TEXEL["uv_por_m"] = alvo
    return alvo


def exportar_avulso(objs, caminho):
    """props/<nome>.glb: origem na pega, sem esqueleto, mesmos materiais."""
    caminho = pathlib.Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(caminho), export_format="GLB", use_selection=True,
                              export_normals=True, export_apply=True, export_skins=False,
                              export_animations=False, export_cameras=False, export_lights=False,
                              export_yup=True)
    bpy.ops.object.select_all(action="DESELECT")


def posicionar(objs, arm, osso, mt):
    """Leva o prop do referencial dele ao descanso (T-pose) por `mt` e prende no osso."""
    loc, rot, _ = mt.decompose()
    RELATORIO.setdefault("origens_descanso", {})[objs[0].name] = {
        "osso": osso, "pos": tuple(round(c, 4) for c in loc),
        "rot_xyz_graus": tuple(round(math.degrees(c), 2) for c in rot.to_euler("XYZ"))}
    for ob in objs:
        transformar(ob, mt)
        prender(ob, arm, osso)
    return objs


def matriz_osso(arm, osso):
    """Com o esqueleto posado: matriz que leva o descanso ao mundo para o que segue o osso."""
    pb = arm.pose.bones[osso]
    return arm.matrix_world @ pb.matrix @ arm.data.bones[osso].matrix_local.inverted()


# ==========================================================================
# Pesos: cada peça segue a superfície onde assenta
# ==========================================================================
# Cada vértice de acessório leva o atributo inteiro "peso_id" → PESOS[id], uma receita:
#   ("osso", osso)                 100% num osso;
#   ("pano", peças, ponto)         os pesos do pano (ou da pele) naquele ponto, interpolados
#                                  na face: a peça toda recebe os mesmos, então não estica;
#   ("mola", osso, ((sec, w),...)) preso em `osso`; com o Animador, nos ossos sec_;
#   ("mistura", A, B, w)           transição entre duas receitas (tira, cordão).
# `montar` aplica com os ossos Mixamo; `pesos_finais`, depois do Animador, aplica de novo
# com os sec_ (abaixo de 0,80 m o pano segue os sec_barra_*).
PESOS = []
_ID_PESO = {}


def _receita(r):
    if r not in _ID_PESO:
        _ID_PESO[r] = len(PESOS)
        PESOS.append(r)
    return _ID_PESO[r]


def marcar_pesos(ob, f):
    """f(vértice em descanso) -> receita. Grava o id em cada vértice."""
    at = ob.data.attributes.get("peso_id") or ob.data.attributes.new("peso_id", "INT", "POINT")
    at.data.foreach_set("value", [_receita(f(v.co)) for v in ob.data.vertices])


def marcar_ilhas(ob, f):
    """f(centro da ilha, [pontos]) -> receita, uma por peça solta."""
    at = ob.data.attributes.get("peso_id") or ob.data.attributes.new("peso_id", "INT", "POINT")
    for ilha in ilhas(ob):
        pts = [ob.data.vertices[i].co for i in ilha]
        r = _receita(f(sum(pts, Vector()) / len(pts), pts))
        for i in ilha:
            at.data[i].value = r


def ilhas(ob):
    n = len(ob.data.vertices)
    pai = list(range(n))

    def raiz(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]
            i = pai[i]
        return i
    for e in ob.data.edges:
        a, b = raiz(e.vertices[0]), raiz(e.vertices[1])
        if a != b:
            pai[a] = b
    out = {}
    for i in range(n):
        out.setdefault(raiz(i), []).append(i)
    return list(out.values())


def r_pano(pecas, p):
    return ("pano", tuple(pecas), tuple(round(c, 5) for c in p))


def _so_fora(ob):
    """Faces da folha de fora do pano (ou todas, se a peça não tem espessura)."""
    at = ob.data.attributes.get("pano_folha")
    return [p for p in ob.data.polygons if at is None or at.data[p.index].value == 0]


def bvh_fora(*obs):
    vs, fs = [], []
    for ob in obs:
        if ob is None:
            continue
        b = len(vs)
        vs += [ob.matrix_world @ v.co for v in ob.data.vertices]
        fs += [tuple(b + i for i in p.vertices) for p in _so_fora(ob)]
    return BVHTree.FromPolygons(vs, fs)


class _Fonte:
    """Pesos do pano num ponto: peças soltas (antes do Animador) ou dentro da malha `roupa`."""

    def __init__(self, juntas=None):
        self.juntas, self.cache = juntas, {}

    def _dados(self, peca):
        if peca not in self.cache:
            ob = bpy.data.objects.get(peca)
            faces = None
            if self.juntas is not None:
                for j in self.juntas:
                    ids = {n: int(i) for i, n in json.loads(j["pecas"]).items()}
                    if peca in ids:
                        at = j.data.attributes["peca"].data
                        ob, faces = j, [p for p in j.data.polygons if at[p.vertices[0]].value == ids[peca]]
                        break
            faces = faces if faces is not None else list(ob.data.polygons)
            fs = [tuple(p.vertices) for p in faces]
            vs = [v.co.copy() for v in ob.data.vertices]
            nomes = {g.index: g.name for g in ob.vertex_groups}
            self.cache[peca] = (ob, fs, vs, nomes, BVHTree.FromPolygons(vs, fs))
        return self.cache[peca]

    def em(self, pecas, p):
        p = Vector(p)
        melhor = None
        for peca in pecas:
            d = self._dados(peca)
            hit, _, i, dist = d[4].find_nearest(p)
            if hit is not None and (melhor is None or dist < melhor[0]):
                melhor = (dist, hit, i, d)
        _, hit, i, (ob, fs, vs, nomes, _t) = melhor
        cantos = [vs[k] for k in fs[i]]
        out = {}
        for k, w in zip(fs[i], poly_3d_calc(cantos, hit)):
            for g in ob.data.vertices[k].groups:
                out[nomes[g.group]] = out.get(nomes[g.group], 0.0) + g.weight * w
        return out


def _resolver(r, fonte, com_sec):
    if r[0] == "osso":
        return {r[1]: 1.0}
    if r[0] == "pano":
        return fonte.em(r[1], r[2])
    if r[0] == "mola":
        return dict(r[2]) if com_sec else {r[1]: 1.0}
    a, b, w = _resolver(r[1], fonte, com_sec), _resolver(r[2], fonte, com_sec), r[3]
    return {n: a.get(n, 0) * (1 - w) + b.get(n, 0) * w for n in set(a) | set(b)}


def _gravar_receitas(ob, fonte, com_sec):
    at = ob.data.attributes["peso_id"].data
    por_id = {}
    for v in ob.data.vertices:
        por_id.setdefault(at[v.index].value, []).append(v.index)
    for g in ob.vertex_groups:
        g.remove([v.index for v in ob.data.vertices])
    for i, vs in por_id.items():
        ws = sorted(((w, n) for n, w in _resolver(PESOS[i], fonte, com_sec).items() if w > 1e-3), reverse=True)[:4]
        s = sum(w for w, _ in ws)
        for w, n in ws:
            (ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add(vs, w / s, "REPLACE")


def pesos_finais(roupa, corpo, acessorios, anim=None):
    """Depois de `animacao.aplicar`: os acessórios recebem os pesos finais (com os sec_) do
    ponto do pano onde assentam. `anim` (módulo animacao): guarda antes os pesos sem sec_,
    para o FBX do Mixamo."""
    fonte = _Fonte([roupa, corpo])
    if anim is not None:
        antes = anim._pesos(acessorios)
        anim._guardar(acessorios, antes.keys(), antes)
    _gravar_receitas(acessorios, fonte, True)
    # alma do chamado: no osso do fio do rosário, que pende a prumo da mão (ALMA_CHAMADA)
    almas = bpy.data.objects.get("almas")
    if almas is not None and "sec_rosario_1" in {b.name for b in almas.parent.data.bones}:
        ids = {n: int(i) for i, n in json.loads(almas["pecas"]).items()}
        at = almas.data.attributes["peca"].data
        vs = [v.index for v in almas.data.vertices if at[v.index].value == ids["alma_chamada"]]
        if anim is not None:
            antes = anim._pesos(almas)
            anim._guardar(almas, vs, antes)
        for g in almas.vertex_groups:
            g.remove(vs)
        (almas.vertex_groups.get("sec_rosario_1") or almas.vertex_groups.new(name="sec_rosario_1")).add(vs, 1.0, "REPLACE")


# ==========================================================================
# Osso por volume: campo de distância (SDF) em numpy → malha → redução → volta à
# superfície do campo. A normal de cada canto vem do gradiente do campo: poucos
# triângulos, com quina viva na órbita e superfície lisa no resto.
# (tecnicas-referencia.md, seção 2)
# ==========================================================================

def _v3(p):
    return np.asarray(p, dtype=np.float64)


def s_elipsoide(p, c, r):
    q = p - _v3(c)
    r = _v3(r)
    k0 = np.linalg.norm(q / r, axis=-1)
    k1 = np.linalg.norm(q / (r * r), axis=-1)
    return np.where(k1 > 1e-9, k0 * (k0 - 1.0) / np.maximum(k1, 1e-9), -float(min(r)))


def s_capsula(p, a, b, ra, rb=None):
    a, b = _v3(a), _v3(b)
    rb = ra if rb is None else rb
    ab = b - a
    t = np.clip(((p - a) @ ab) / float(ab @ ab), 0.0, 1.0)
    return np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)


def s_caixa(p, c, h, r=0.0):
    q = np.abs(p - _v3(c)) - (_v3(h) - r)
    return np.linalg.norm(np.maximum(q, 0.0), axis=-1) + np.minimum(np.max(q, axis=-1), 0.0) - r


def s_une(*campos, k=0.0):
    """União suave (smin polinomial); k = raio da fusão."""
    d = campos[0]
    for e in campos[1:]:
        if k <= 0:
            d = np.minimum(d, e)
        else:
            h = np.maximum(k - np.abs(d - e), 0.0) / k
            d = np.minimum(d, e) - h * h * k * 0.25
    return d


def s_cava(d, furo, k=0.0):
    """Tira `furo` de `d`; k pequeno = borda viva."""
    return -s_une(-d, furo, k=k)


def s_espelho(p):
    """Metade direita e esquerda iguais: x → |x|."""
    q = p.copy()
    q[..., 0] = np.abs(q[..., 0])
    return q


def _gradiente(f, p, e):
    g = np.zeros_like(p)
    for i in range(3):
        d = np.zeros(3)
        d[i] = e
        g[:, i] = f(p + d) - f(p - d)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12)


def _redes(f, lo, hi, passo):
    """Surface nets: um vértice por célula cruzada, um quad por aresta cruzada."""
    ns = [int(math.ceil((b - a) / passo)) + 1 for a, b in zip(lo, hi)]
    eixos = [a + passo * np.arange(n) for a, n in zip(lo, ns)]
    F = f(np.stack(np.meshgrid(*eixos, indexing="ij"), axis=-1))
    dentro = F < 0
    soma = np.zeros([n - 1 for n in ns] + [3])
    cont = np.zeros([n - 1 for n in ns])
    for ax in range(3):
        a = [slice(None)] * 3
        b = [slice(None)] * 3
        a[ax], b[ax] = slice(0, -1), slice(1, None)
        cruza = dentro[tuple(a)] != dentro[tuple(b)]
        t = np.where(cruza, F[tuple(a)] / np.where(cruza, F[tuple(a)] - F[tuple(b)], 1.0), 0.0)
        o1, o2 = [i for i in range(3) if i != ax]
        for d1 in (0, 1):
            for d2 in (0, 1):
                s = [slice(None)] * 3
                s[o1] = slice(0, -1) if d1 == 0 else slice(1, None)
                s[o2] = slice(0, -1) if d2 == 0 else slice(1, None)
                c, tt = cruza[tuple(s)], t[tuple(s)]
                cont += c
                soma[..., ax] += np.where(c, tt, 0.0)
                soma[..., o1] += c * d1
                soma[..., o2] += c * d2
    tem = cont > 0
    idx = np.full(tem.shape, -1, dtype=np.int64)
    idx[tem] = np.arange(int(tem.sum()))
    verts = (np.argwhere(tem) + soma[tem] / cont[tem][:, None]) * passo + _v3(lo)
    faces = []
    for ax in range(3):
        o1, o2 = [(1, 2), (2, 0), (0, 1)][ax]
        a = [slice(None)] * 3
        b = [slice(None)] * 3
        a[ax], b[ax] = slice(0, -1), slice(1, None)
        da, db = dentro[tuple(a)], dentro[tuple(b)]
        pos = np.argwhere(da != db)
        ok = (pos[:, o1] > 0) & (pos[:, o2] > 0) & (pos[:, o1] < ns[o1] - 1) & (pos[:, o2] < ns[o2] - 1)
        pos = pos[ok]
        sai = da[tuple(pos.T)]                     # de dentro para fora em +eixo
        e1, e2 = np.zeros(3, int), np.zeros(3, int)
        e1[o1] = e2[o2] = 1
        q = np.stack([idx[tuple((pos - e1 - e2).T)], idx[tuple((pos - e2).T)], idx[tuple(pos.T)],
                      idx[tuple((pos - e1).T)]], axis=1)
        q[~sai] = q[~sai][:, ::-1]
        faces.append(q)
    return verts, np.concatenate(faces)


def osso_sdf(nome, f, lo, hi, passo, alvo_tris, material, sem_base=None, canto=0.30,
             simetrico=True):
    """
    Malha reduzida a `alvo_tris` do campo `f`. `sem_base(centros, normais)` marca as faces
    que nunca aparecem (viradas para o pano). Devolve o objeto, já com as normais do campo.
    """
    vs, fs = _redes(f, lo, hi, passo)
    ob = malha(nome, vs, fs.tolist(), material)
    if sem_base is not None:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.normal_update()
        fora = [fc for fc in bm.faces if sem_base(fc.calc_center_median(), fc.normal)]
        bmesh.ops.delete(bm, geom=fora, context="FACES")
        bm.to_mesh(ob.data)
        bm.free()
    md = ob.modifiers.new("d", "DECIMATE")
    md.ratio = min(1.0, alvo_tris / max(1, tris(ob)))
    md.use_collapse_triangulate = True
    md.use_symmetry = simetrico
    md.symmetry_axis = "X"
    _aplicar_mods(ob)
    me = ob.data
    p = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", p)
    p = p.reshape(-1, 3)
    for _ in range(4):                             # devolve os pontos à superfície
        p -= _gradiente(f, p, passo * 0.25) * np.clip(f(p), -passo, passo)[:, None] * 0.8
    me.vertices.foreach_set("co", p.ravel())
    me.update()
    normais_do_campo(ob, f, passo * 0.2, canto)
    return ob


def normais_do_campo(ob, f, e, canto=0.30):
    """Normal de cada canto = gradiente do campo num ponto puxado para o centro da face:
    na borda viva cada lado fica com a sua normal."""
    me = ob.data
    n = len(me.loops)
    vi = np.empty(n, dtype=np.int64)
    me.loops.foreach_get("vertex_index", vi)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    cen = np.empty((n, 3))
    nf = np.empty((n, 3))
    for pl in me.polygons:
        cen[pl.loop_start:pl.loop_start + pl.loop_total] = pl.center
        nf[pl.loop_start:pl.loop_start + pl.loop_total] = pl.normal
    g = _gradiente(f, co[vi] * (1 - canto) + cen * canto, e)
    ruim = np.einsum("ij,ij->i", g, nf) < 0.15
    g[ruim] = nf[ruim]
    me.normals_split_custom_set([tuple(x) for x in g])
    me.update()


def uv_plana(ob, eixo_u=0, eixo_v=1):
    """UV em metros por projeção plana (peças em relevo vistas de um lado só)."""
    lay = ob.data.uv_layers.new(name="UVMap") if not ob.data.uv_layers else ob.data.uv_layers.active
    for lp, d in zip(ob.data.loops, lay.data):
        c = ob.data.vertices[lp.vertex_index].co
        d.uv = (c[eixo_u], c[eixo_v])
    return ob


# ==========================================================================
# Crânio (relíquia de osso limpo) e chama (alma)
# ==========================================================================

def _furos_cranio(q):
    """Campos das órbitas e da abertura nasal (q já espelhado)."""
    c, s = math.cos(math.radians(13)), math.sin(math.radians(13))
    x, z = q[..., 0] - 0.0265, q[..., 2] + 0.006
    u, w = x * c - z * s, x * s + z * c
    fundo = np.clip((q[..., 1] + 0.080) / 0.045, 0.0, 1.0)            # 0 na borda, 1 no fundo
    a = 0.0195 * (1 - 0.55 * fundo)
    b = 0.0170 * (1 - 0.55 * fundo)
    orb = ((np.abs(u) / a) ** 3 + (np.abs(w) / b) ** 3) ** (1 / 3) - 1.0
    orb = np.maximum(orb * b, q[..., 1] + 0.036)
    zz = q[..., 2]
    t = np.clip((zz + 0.047) / 0.034, 0.0, 1.0)                       # 0 embaixo, 1 no alto
    larg = 0.0132 * np.sqrt(np.clip(1 - t, 0, 1)) * (0.62 + 0.38 * np.clip(1 - t * 1.2, 0, 1)) + 0.0022
    nar = np.maximum(np.maximum(q[..., 0] - larg, np.maximum(zz + 0.013, -0.047 - zz + 0.004 * np.exp(-(q[..., 0] / 0.003) ** 2))),
                     q[..., 1] + 0.050)
    return orb, nar


def _campo_cranio(p, furado=True):
    """Crânio humano, face para -Y, origem no centro da abóbada (m, escala 1)."""
    q = s_espelho(p)
    d = s_une(s_elipsoide(q, (0, 0.014, 0.030), (0.071, 0.088, 0.070)),
              s_elipsoide(q, (0, -0.036, 0.022), (0.054, 0.044, 0.050)), k=0.030)
    d = s_une(d, s_elipsoide(q, (0, 0.056, -0.012), (0.046, 0.038, 0.032)), k=0.020)      # occipital
    face = s_une(s_elipsoide(q, (0, -0.048, -0.022), (0.036, 0.036, 0.036)),
                 s_elipsoide(q, (0, -0.052, -0.050), (0.029, 0.029, 0.017)), k=0.014)     # face e maxila
    # maçã do rosto e arco zigomático solto da têmpora
    maca = s_une(s_elipsoide(q, (0.044, -0.056, -0.024), (0.016, 0.017, 0.013)),
                 s_capsula(q, (0.046, -0.062, -0.022), (0.026, -0.070, -0.044), 0.008, 0.006),
                 s_capsula(q, (0.050, -0.058, -0.016), (0.053, -0.058, 0.010), 0.0075, 0.006), k=0.010)
    face = s_une(face, maca, k=0.012)
    d = s_une(d, face, k=0.014)
    # fossa temporal: funda atrás da órbita (é ela que solta o arco)
    d = s_cava(d, s_elipsoide(q, (0.078, -0.030, 0.000), (0.023, 0.030, 0.034)), k=0.010)
    arco = s_une(s_capsula(q, (0.052, -0.050, -0.021), (0.067, -0.024, -0.021), 0.0068, 0.0055),
                 s_capsula(q, (0.067, -0.024, -0.021), (0.066, 0.006, -0.018), 0.0055, 0.0060), k=0.006)
    d = s_une(d, arco, k=0.006)
    # arcada: a sobrancelha avança sobre a órbita
    d = s_une(d, s_capsula(q, (0.010, -0.082, 0.014), (0.047, -0.066, 0.015), 0.0085, 0.0075), k=0.012)
    d = s_une(d, s_capsula(q, (0, -0.084, 0.008), (0, -0.090, -0.010), 0.0065, 0.0050), k=0.008)   # ossos do nariz
    d = s_une(d, s_capsula(q, (0.052, 0.022, -0.026), (0.049, 0.018, -0.044), 0.0115, 0.0070), k=0.010)  # mastoide
    # rebordo alveolar (de onde saem os dentes)
    d = s_une(d, s_elipsoide(q, (0, -0.052, -0.059), (0.030, 0.029, 0.009)), k=0.006)
    # órbita: quadrada de cantos redondos, caída para fora, borda VIVA, funda e afunilada
    if not furado:
        return d
    orb, nar = _furos_cranio(q)
    d = s_cava(d, orb, k=0.0015)
    # abertura nasal em pera: estreita em cima, dois lobos embaixo, borda viva
    d = s_cava(d, nar, k=0.0012)
    return d


def _campo_mandibula(p):
    """Corpo em U com queixo e ramo em placa até sob o arco zigomático (já 8 mm aberta)."""
    q = s_espelho(p)
    pts = [(0.0, -0.0755, -0.1030), (0.020, -0.0700, -0.1025), (0.037, -0.0480, -0.1000), (0.049, -0.0150, -0.0960)]
    esc = np.array([1.0, 1.0, 0.62])                       # seção alta: 9 mm de espessura × ~25 mm
    qe = q * esc
    d = s_une(*[s_capsula(qe, _v3(a) * esc, _v3(b) * esc, 0.0072) for a, b in zip(pts, pts[1:])], k=0.006)
    d = s_une(d, s_elipsoide(q, (0, -0.0800, -0.1130), (0.017, 0.007, 0.009)), k=0.010)          # queixo
    esc2 = np.array([1.0, 0.42, 1.0])                      # ramo: placa de ~28 mm
    ramo = s_capsula(q * esc2, _v3((0.051, 0.000, -0.0970)) * esc2, _v3((0.057, 0.010, -0.0360)) * esc2, 0.0062, 0.0052)
    d = s_une(d, ramo, k=0.008)
    return d * 0.8


def _dente(m_dente, larg, alt, prof, quebrado=False):
    """Coroa: cunha de 10 triângulos, sem a face da raiz."""
    w, h, e = larg / 2, alt, prof / 2
    k = 0.82
    z1 = -h * (0.45 if quebrado else 1.0)
    z2 = -h * (0.75 if quebrado else 1.0)
    vs = [(-w * k, -e, 0), (w * k, -e, 0), (w * k, e, 0), (-w * k, e, 0),
          (-w, -e * 0.75, z1), (w, -e * 0.75, z2), (w, e * 0.5, z2), (-w, e * 0.5, z1)]
    fs = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
    ob = malha("dente", vs, fs, m_dente, suave=False)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.dot(f.calc_center_median() - Vector((0, 0, -h / 2))) for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def cranio(nome, material, escala=1.0, mandibula=True, alvo_tris=1500, vazio=None):
    """
    Crânio humano com a face para -Y e a origem no centro da abóbada (~0,20 m de
    altura com mandíbula na escala 1). Volume por campo (`_campo_cranio`): órbitas e
    abertura nasal (em pera) de borda viva, arco zigomático solto da têmpora, dentes
    separados (um falta e um quebrou); mandíbula 8 mm abaixo (boca entreaberta).
    `vazio`: material do fundo das órbitas e do nariz (só as faces a > 5 mm da borda).
    """
    s = escala

    def campo(p):
        return _campo_cranio(p / s) * s
    lo, hi = (-0.080 * s, -0.106 * s, -0.076 * s), (0.080 * s, 0.110 * s, 0.110 * s)
    ob = osso_sdf(nome, campo, lo, hi, 0.0024 * s if s > 0.8 else 0.0030 * s, alvo_tris, material, canto=0.14)
    uv_smart(ob, 60)
    if vazio is not None:
        ob.data.materials.append(vazio)
        c = np.array([tuple(pl.center) for pl in ob.data.polygons]) / s
        q = s_espelho(c)
        orb, nar = _furos_cranio(q)
        dentro = (np.minimum(np.abs(orb), np.abs(nar)) < 0.0022) & (_campo_cranio(c, False) < -0.0016)
        for pl, v in zip(ob.data.polygons, dentro):
            pl.material_index = int(v)
    pecas = [ob]
    n_d = 10
    for k in range(n_d):          # dentes de cima, separados, em arco
        if k == 7:
            continue              # falta um
        a = math.radians(-66 + 132 * k / (n_d - 1))
        c = Vector((0.0265 * math.sin(a), -0.050 - 0.0285 * math.cos(a), -0.0630)) * s
        d = _dente(material, 0.0060 * s, 0.0120 * s, 0.0070 * s, quebrado=(k == 3))
        pecas.append(transformar(d, Matrix.Translation(c) @ Matrix.Rotation(a, 4, "Z")))
    if mandibula:
        mand = osso_sdf("mand", lambda p: _campo_mandibula(p / s) * s, (-0.070 * s, -0.092 * s, -0.128 * s),
                        (0.070 * s, 0.040 * s, -0.012 * s), 0.0026 * s, 250, material)
        pecas.append(mand)
        n_i = 8
        for k in range(n_i):
            if k == 2:
                continue
            a = math.radians(-54 + 108 * k / (n_i - 1))
            c = Vector((0.0265 * math.sin(a), -0.0465 - 0.0265 * math.cos(a), -0.0890)) * s
            d = _dente(material, 0.0054 * s, 0.0110 * s, 0.0064 * s)
            pecas.append(transformar(d, Matrix.Translation(c) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.pi, 4, "Y")))
    for o in pecas:
        if not o.data.uv_layers:
            uv_smart(o, 66)
    return juntar(pecas, nome)


def chama(nome, altura, material, seed=0, eixo=(0, 0, 1), rastro=0.08, linguas=2):
    """Alma: gota com línguas e rastro torcido embaixo (sem figura). Base na origem."""
    r = random.Random(seed)
    eixo = Vector(eixo).normalized()
    R = altura * 0.30
    pecas = []

    def gota(n, h, raio_max, torcao, inclina, lados, aneis):
        verts, faces = [Vector((0, 0, 0))], []
        for i in range(1, aneis):
            u = i / aneis
            rr = raio_max * math.sin(math.pi * u ** 0.7)
            for k in range(lados):
                a = 2 * math.pi * k / lados + torcao * u
                verts.append(Vector((rr * math.cos(a) + inclina * h * u * u, rr * math.sin(a), h * u)))
        verts.append(Vector((inclina * h, 0, h)))
        top = len(verts) - 1
        for k in range(lados):
            faces.append((0, 1 + (k + 1) % lados, 1 + k))
        for i in range(aneis - 2):
            for k in range(lados):
                a, b = 1 + i * lados + k, 1 + i * lados + (k + 1) % lados
                faces.append((a, b, b + lados, a + lados))
        last = 1 + (aneis - 2) * lados
        for k in range(lados):
            faces.append((last + k, last + (k + 1) % lados, top))
        return malha(n, verts, faces, material)
    pecas.append(gota(nome + "_c", altura, R, 1.2, 0.0, 8, 7))
    for j in range(linguas):
        ang = (j - (linguas - 1) / 2) * 1.1 + r.uniform(-0.2, 0.2)
        g = gota(nome + "_l", altura * r.uniform(0.45, 0.6), R * 0.45, 0.8, 0.35, 6, 5)
        transformar(g, Matrix.Translation((0, 0, altura * 0.38)) @ Matrix.Rotation(r.uniform(0, 2 * math.pi), 4, "Z")
                    @ Matrix.Rotation(ang * 0.5, 4, "Y"))
        pecas.append(g)
    if rastro > 0:
        pts, rs = [], []
        for i in range(11):
            u = i / 10
            a = 2.6 * math.pi * u + r.uniform(0, 0.3)
            pts.append(Vector((R * 0.45 * u * math.cos(a), R * 0.45 * u * math.sin(a), altura * 0.12 - rastro * u)))
            rs.append(R * 0.38 * (1 - u) + 0.0012)
        pecas.append(tubo(nome + "_r", pts, rs, material, lados=5))
    for o in pecas:
        if not o.data.uv_layers:
            uv_smart(o)
    ob = juntar(pecas, nome)
    transformar(ob, Vector((0, 0, 1)).rotation_difference(eixo).to_matrix().to_4x4())
    return acabar(ob, 80, wn=False)


# ==========================================================================
# Coluna das costas e franja da frente (relicário dos irmãos)
# ==========================================================================
# Referencial de cada osso: origem no meio da base que encosta no pano; X = para o lado,
# Y = para cima (ao longo da coluna), +Z = para fora do pano (ponta do processo espinhoso).

def _campo_vertebra(tipo):
    """Vértebra vista por trás. Medidas em mm (de ponta a ponta dos transversos:
    cervical 44, torácica 56, lombar 70); devolve (campo em m, meia largura, meia altura, altura)."""
    def f(pm):
        p = s_espelho(pm * 1000.0)
        if tipo == "cervical":
            d = s_une(s_elipsoide(p, (0, 0, 3), (12.5, 10, 7)), s_elipsoide(p, (0, 1, 8), (9, 9.5, 5)), k=5)
            d = s_une(d, s_capsula(p, (9, 2, 5), (19, 1, 5), 5.2, 4.6), k=5)
            d = s_une(d, s_capsula(p, (0, 0, 10), (0, -13, 15), 4.6, 4.0), k=4)
        elif tipo == "toracica":
            d = s_une(s_elipsoide(p, (0, 0, 3), (15.5, 13, 8)), s_elipsoide(p, (0, 2, 9), (11, 12, 6)), k=6)
            d = s_une(d, s_capsula(p, (10, 5, 8), (22.5, 10, 9), 5.6, 5.2), k=5)
            d = s_une(d, s_capsula(p, (0, 3, 13), (0, -20, 20), 5.0, 3.8), k=4)         # espinhoso longo, caído
        else:
            d = s_une(s_elipsoide(p, (0, 0, 4), (21, 15, 9)), s_elipsoide(p, (0, 1, 10), (14.5, 14, 6.5)), k=7)
            d = s_une(d, s_capsula(p, (15, 4, 8), (29.5, 7, 7.5), 6.0, 5.4), k=6)
            d = s_une(d, s_caixa(p, (0, -5, 16), (4.4, 10.5, 9), 3.4), k=4)             # espinhoso em machadinha
        return np.maximum(d, -p[..., 2]) / 1000.0                                       # base plana em z = 0
    lim = {"cervical": (0.026, 0.018, 0.020), "toracica": (0.032, 0.027, 0.025), "lombar": (0.038, 0.024, 0.027)}[tipo]
    return f, lim


FORAMES_SACRO = ((22, 19.0), (3, 15.0), (-15, 11.0))


def _campo_sacro(pm):
    """Sacro por trás: 9 × 10 cm, asas largas em cima, crista no meio, 3 pares de forames, ponta."""
    p = s_espelho(pm * 1000.0)
    t = np.clip((48 - p[..., 1]) / 98.0, 0, 1)                    # 0 em cima, 1 na ponta
    larg = 44 * (1 - t) ** 0.72 + 5
    alt = 11 + 3 * np.sin(np.pi * t)
    corpo = np.maximum(np.abs(p[..., 1]) - 49, 0)
    lateral = p[..., 0] - larg
    cima = p[..., 2] - alt * np.sqrt(np.clip(1 - (p[..., 0] / (larg + 3)) ** 2, 0.05, 1))
    d = s_une(-s_une(-lateral, -cima, k=5), corpo * 0 - 60, k=0)
    d = -s_une(-lateral * 0.85, -cima, k=6)
    d = np.maximum(d, np.abs(p[..., 1]) - 49)
    d = s_une(d, s_elipsoide(p, (31, 38, 6), (15, 11, 9)), k=8)                            # asas
    d = s_une(d, s_capsula(p, (12, 44, 11), (13, 52, 12), 4.6, 3.8), k=4)                  # articulares
    for y in (26, 4, -16):                                                                 # crista: 3 calombos
        d = s_une(d, s_elipsoide(p, (0, y, 13), (4.6, 9.0, 6.6)), k=4)
    for y, x in FORAMES_SACRO:                                                             # forames de borda viva
        d = s_cava(d, s_capsula(p, (x, y, 7), (x, y, 40), 4.6 if y > 0 else 3.8), k=0.4)
    d = s_cava(d, s_elipsoide(p, (0, 56, 8), (9, 9, 9)), k=2)                              # entrada do canal
    return np.maximum(d, -p[..., 2]) / 1000.0


def _campo_falange(pm):
    """Falange proximal de 45 mm pendendo em -Z: base larga em cima, dois côndilos embaixo."""
    p = pm * 1000.0
    q = s_espelho(p)
    d = s_capsula(p, (0, 0, -7), (0, 0, -39), 3.5, 2.8)
    d = s_une(d, s_elipsoide(p, (0, 0, -5), (7.4, 5.6, 5.0)), k=5)
    d = s_une(d, s_elipsoide(q, (3.0, 0, -41), (3.4, 4.4, 4.2)), k=2)
    return d / 1000.0


_MODELOS_OSSO = {}


def _modelo_osso(tipo, material, alvo, vazio=None):
    """Malha-base (uma por tipo) dos ossos do relicário; copiada para cada peça."""
    if tipo not in _MODELOS_OSSO:
        if tipo == "falange":
            ob = osso_sdf("_falange", _campo_falange, (-.010, -.008, -.048), (.010, .008, .003), 0.0009, alvo, material,
                          canto=0.08)
        else:
            f, (a, b, c) = (_campo_sacro, (0.050, 0.058, 0.024)) if tipo == "sacro" else _campo_vertebra(tipo)
            ob = osso_sdf("_" + tipo, f, (-a, -b, -0.002), (a, b, c), 0.0013 if tipo == "sacro" else 0.0011, alvo,
                          material, sem_base=lambda cen, n: cen.z < 0.0006 and n.z < -0.5,
                          canto=0.22 if tipo == "sacro" else 0.08)
        if tipo == "sacro" and vazio is not None:
            ob.data.materials.append(vazio)
            for pl in ob.data.polygons:
                cx, cy, cz = abs(pl.center.x) * 1000, pl.center.y * 1000, pl.center.z * 1000
                if any(math.hypot(cx - x, cy - y) < (4.0 if y > 0 else 3.2) for y, x in FORAMES_SACRO) and pl.normal.z > 0.3 and cz < 9.5:
                    pl.material_index = 1
        uv_smart(ob, 80) if tipo == "falange" else uv_plana(ob)
        _MODELOS_OSSO[tipo] = ob.data
        bpy.data.objects.remove(ob)
    return _MODELOS_OSSO[tipo]


COLUNA = (["cervical"] * 4 + ["toracica"] * 6 + ["lombar"] * 4)
PASSO_COLUNA = {"cervical": 3.4, "toracica": 3.8, "lombar": 4.2}
ESCALA_COLUNA = [1.00, 1.06, 1.12, 1.18, 1.02, 1.06, 1.10, 1.14, 1.18, 1.22, 1.08, 1.12, 1.16, 1.20]
TRIS_OSSO = {"cervical": 94, "toracica": 104, "lombar": 114, "sacro": 230, "falange": 62}


def _raio_no_pano(t, p, d, alcance=0.3):
    hit, nor, _, _ = t.ray_cast(Vector(p) - Vector(d).normalized() * alcance, Vector(d).normalized(), 2 * alcance)
    return (hit, nor) if hit is not None else (None, None)


def _fita_teto(nome, pts, normais, larg, alt, material):
    """Cordão assentado: só as duas faces de cima (a de baixo encosta e não aparece)."""
    vs, fs, uvs, v = [], [], [], 0.0
    for i, (p, n) in enumerate(zip(pts, normais)):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        lado = t.cross(n).normalized()
        vs += [p - lado * larg / 2, p + n * alt, p + lado * larg / 2]
        if i:
            a = 3 * (i - 1)
            v2 = v + (pts[i] - pts[i - 1]).length
            for k in (0, 1):
                fs.append((a + k, a + 3 + k, a + 4 + k, a + 1 + k))
                u = k * larg / 2
                uvs.append([(u, v), (u, v2), (u + larg / 2, v2), (u + larg / 2, v)])
            v = v2
    ob = malha(nome, vs, fs, material, uvs)
    me = ob.data
    if sum(p.normal.dot(sum(normais, Vector())) for p in me.polygons) < 0:
        me.flip_normals()
    return ob


def coluna(m, pano, z_topo, z_ultima, z_sacro, giro=1.0):
    """
    14 vértebras + sacro costuradas no painel das costas. Cada osso acha o seu lugar por raio
    na superfície do pano (`pano`, BVH da folha de fora), toma a inclinação dela e tem a base
    moldada na dobra (nada flutua, nada afunda). Devolve (objeto no mundo, lista de ossos).
    """
    osso, corda, preto = m["osso"], mat(m, "cinza_mortalha__corda"), m["tinta_preta"]
    r = random.Random(1348)
    fora = Vector((0, -1, 0))                    # sentido do raio: de trás para o corpo
    passos = [(PASSO_COLUNA[a] + PASSO_COLUNA[b]) / 2 for a, b in zip(COLUNA, COLUNA[1:])]
    k = (z_topo - z_ultima) / sum(passos)
    zs = [z_topo]
    for p in passos:
        zs.append(zs[-1] - p * k)
    lista = [(tipo, z, e) for tipo, z, e in zip(COLUNA, zs, ESCALA_COLUNA)] + [("sacro", z_sacro, 1.0)]
    pecas, info = [], []
    for i, (tipo, z, e) in enumerate(lista):
        me = _modelo_osso(tipo, osso, TRIS_OSSO[tipo], preto).copy()
        ob = bpy.data.objects.new(f"{tipo}_{i + 1}", me)
        bpy.context.scene.collection.objects.link(ob)
        meia_x = max(v.co.x for v in me.vertices) * e
        meia_y = max(v.co.y for v in me.vertices) * e
        # plano do pano sob o osso: 3 × 3 raios
        am = {}
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                hit, _ = _raio_no_pano(pano, (a * meia_x * 0.8, 0.12, z + b * meia_y * 0.8), fora)
                if hit is not None:
                    am[a, b] = hit
        def media(f):
            v = [q for c, q in am.items() if f(*c)]
            return sum(v, Vector()) / len(v)
        X = (media(lambda a, b: a < 0) - media(lambda a, b: a > 0)).normalized()
        Y = media(lambda a, b: b > 0) - media(lambda a, b: b < 0)
        Zn = X.cross(Y).normalized()
        gira = Matrix.Rotation(math.radians(r.uniform(-2.2, 2.2) * giro if tipo != "sacro" else 0), 3, Zn)
        X = gira @ X
        Y = Zn.cross(X).normalized()
        o = media(lambda a, b: True)
        o = o + Zn * ((am[0, 0] - o).dot(Zn))
        T = matriz_eixos(X, Y, Zn, o)
        alt = max(v.co.z for v in me.vertices) * e
        for v in me.vertices:                    # molda na dobra: a base inteira, a ponta menos
            c = v.co * e
            w = T @ Vector((c.x, c.y, 0))
            hit, _ = _raio_no_pano(pano, w, -Zn, 0.05)
            s = max(-0.012, min(0.012, (hit - w).dot(Zn))) if hit is not None else 0.0
            v.co = T @ Vector((c.x, c.y, c.z + 0.0004 + s * (1 - 0.4 * min(1.0, c.z / alt))))
        me.update()
        t_o = BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get(), deform=False)
        partes = [ob]
        # pontos de costura: um cordão curto por cima de cada transverso (e de cada asa do sacro)
        for lado in (-1, 1):
            xs = lado * meia_x * (0.60 if tipo != "sacro" else 0.62)
            alvo_y = {"cervical": 0.001, "toracica": 0.008, "lombar": 0.006, "sacro": 0.033}[tipo] * e
            meio = 0.0115 * e if tipo != "sacro" else 0.014
            pts, nn = [], []
            for dy, no_osso in ((meio, False), (meio * 0.40, True), (-meio * 0.40, True), (-meio, False)):
                w = T @ Vector((xs + lado * dy * 0.25, alvo_y + dy, 0))
                hit = None
                if no_osso:
                    hit, _, _, _ = t_o.ray_cast(w + Zn * 0.06, -Zn, 0.075)
                if hit is None:
                    hit, _ = _raio_no_pano(pano, w, -Zn, 0.05)
                pts.append((hit if hit is not None else w) + Zn * (0.0002 if no_osso else -0.0006))
                nn.append(Zn)
            partes.append(_fita_teto("ponto", pts, nn, 0.0042, 0.0022, corda))
        for q in partes:
            if q.type == "MESH" and not q.data.uv_layers:
                uv_smart(q)
        info.append({"tipo": tipo, "centro": o.copy(), "normal": Zn.copy(), "objs": partes, "meia_y": meia_y})
        pecas += partes
    # cordão da medula: aparece nos vãos entre um osso e outro
    for a, b in zip(info, info[1:]):
        pa, pb = a["centro"] - Vector((0, 0, a["meia_y"] * 0.45)), b["centro"] + Vector((0, 0, b["meia_y"] * 0.45))
        pts = []
        for p in (pa, pb):
            hit, _ = _raio_no_pano(pano, (p.x, 0.12, p.z), fora)
            pts.append((hit if hit is not None else p) + a["normal"] * 0.0012)
        c = _fita_teto("medula", pts, [a["normal"], b["normal"]], 0.0060, 0.0034, corda)
        a["objs"].append(c)
        pecas.append(c)
    return info, pecas


def _medir_coluna(info, t):
    """Folga (mm, + = por fora) dos vértices da base de cada osso até o pano."""
    out = []
    for o in info:
        d = []
        for v in o["objs"][0].data.vertices:
            hit, nor, _, dist = t.find_nearest(v.co)
            d.append(dist if (v.co - hit).dot(nor) >= 0 else -dist)
        base = sorted(d)[:max(6, len(d) // 5)]
        out.append((o["tipo"][:4], round(o["centro"].z, 3), round(1000 * base[0], 1), round(1000 * base[-1], 1)))
    return out


def franja(m, pontos):
    """5 falanges a prumo, cada uma no seu cordão. `pontos`: [(entrada no pano, beirada, topo
    da falange, ângulo)] no mundo."""
    osso, corda = m["osso"], mat(m, "cinza_mortalha__corda")
    out = []
    for i, (entrada, beira, topo, ang) in enumerate(pontos):
        me = _modelo_osso("falange", osso, TRIS_OSSO["falange"]).copy()
        ob = bpy.data.objects.new(f"falange_{i + 1}", me)
        bpy.context.scene.collection.objects.link(ob)
        e = (1.00, 1.08, 1.16, 1.10, 1.02)[i % 5]
        transformar(ob, Matrix.Translation(topo) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Scale(e, 4))
        c = tubo("cordao", [entrada, beira, topo + Vector((0, 0, 0.003)), topo - Vector((0, 0, 0.004))],
                 [0.0026, 0.0015, 0.0015, 0.0030], corda, lados=4, tampas=False)
        out.append([ob, c])
    return out


# ==========================================================================
# 1. Cajado de freixo com o crânio do Abade Ourique (RightHand)
# ==========================================================================
# Referencial: origem no centro do punho fechado, +Z ao longo da haste (para
# cima), -Y = frente (para onde olha o crânio). Medidas: haste de freixo de
# ~1,85 m (Ø 38–42 mm; na pega, o diâmetro que a mão fecha), crânio adulto de
# 0,20 × 0,14 × 0,18 m, ponteira de ferro de 6,5 cm.
NOS_HASTE = ((-0.60, 0.4), (0.15, 2.3), (0.40, 4.1))     # (z local, ângulo): nós do freixo


def _raio_haste(z, z_base, z_topo, r_pega):
    t = (z - z_base) / (z_topo - z_base)
    r = 0.0186 + 0.0022 * t                        # freixo mais grosso em cima
    w = math.exp(-(z / 0.075) ** 4)                # zona da pega (gasta, do diâmetro da mão)
    return r * (1 - w) + r_pega * w


def cajado(m, z_base=-1.156, z_cranio=0.752, r_pega=0.0205):
    """Haste + ponteira + amarras de couro + arame + crânio com mandíbula + órbitas acesas.
    Uma malha (`cajado_haste`) com 5 materiais. Devolve [cajado_haste]."""
    madeira, couro = mat(m, "tinta_preta__madeira"), mat(m, "tinta_preta__couro")
    ferro, osso, luz = m["ferro"], m["osso"], m["espectral"]
    rnd = random.Random(1348)
    z_topo = z_cranio - 0.030                      # a haste entra no forame magno (escondida)
    # --- haste: anéis densos só onde a forma muda (nós, pega, pontas) ---
    zs = {z_base + 0.050, z_base + 0.066}
    z = z_base + 0.066
    while z < z_topo:
        zs.add(round(z, 4))
        z += 0.13
    zs.add(z_topo)
    for zn, _ in NOS_HASTE:
        for d in (-0.045, -0.022, 0.0, 0.022, 0.045):
            zs.add(zn + d)
    for d in (-0.11, -0.075, -0.04, 0.04, 0.075, 0.11):
        zs.add(d)
    zs = sorted(z for z in zs if z_base + 0.05 <= z <= z_topo)
    lados = 12
    verts, faces, uvs = [], [], []
    perim = 2 * math.pi * 0.021
    partes = 3
    for i, z in enumerate(zs):
        r0 = _raio_haste(z, z_base, z_topo, r_pega)
        for k in range(lados):
            a = 2 * math.pi * k / lados
            r = r0 * (1 + 0.025 * math.sin(3 * a + z * 7.0) * (1 - math.exp(-(z / 0.08) ** 4)))
            for zn, an in NOS_HASTE:     # nó: calombo de um lado só
                r += 0.0065 * math.exp(-((z - zn) / 0.024) ** 2) * max(0.0, math.cos(a - an)) ** 3
            verts.append((r * math.cos(a), r * math.sin(a), z))
    total = zs[-1] - zs[0]
    for i in range(len(zs) - 1):
        parte = min(partes - 1, int(((zs[i] + zs[i + 1]) / 2 - zs[0]) / total * partes))
        v0 = zs[0] + parte * total / partes
        for k in range(lados):
            a, b = i * lados + k, i * lados + (k + 1) % lados
            faces.append((a, b, b + lados, a + lados))
            u0, u1 = k / lados * perim + parte * (perim + 0.05), (k + 1) / lados * perim + parte * (perim + 0.05)
            uvs.append([(u0, zs[i] - v0), (u1, zs[i] - v0), (u1, zs[i + 1] - v0), (u0, zs[i + 1] - v0)])
    haste = acabar(malha("haste", verts, faces, madeira, uvs), 50, wn=False)
    # --- ponteira de ferro (forma de torno com lábio) + 2 cravos ---
    rb = _raio_haste(z_base + 0.06, z_base, z_topo, r_pega)
    zb = z_base
    pont = torno("ponteira", [(0.0, zb), (0.014, zb), (rb + 0.001, zb + 0.003), (rb + 0.0035, zb + 0.009),
                              (rb + 0.0035, zb + 0.052), (rb + 0.0055, zb + 0.055), (rb + 0.0055, zb + 0.062),
                              (rb + 0.0035, zb + 0.065), (rb - 0.0005, zb + 0.066)], ferro, lados=12)
    pont = acabar(pont, 35)
    cravos = []
    for a in (0.3, 0.3 + math.pi):
        c = Vector((math.cos(a), math.sin(a), 0)) * (rb + 0.0035) + Vector((0, 0, zb + 0.030))
        cr = torno("cravo", [(0.0035, -0.0005), (0.003, 0.0012), (0.0, 0.0022)], ferro, lados=6)
        transformar(cr, Matrix.Translation(c) @ Vector((0, 0, 1)).rotation_difference(c.xy.to_3d().normalized())
                    .to_matrix().to_4x4())
        cravos.append(acabar(cr, 50, wn=False))
    # --- crânio do abade (osso) + órbitas (espectral) ---
    M_CR = Matrix.Translation((0, -0.005, z_cranio)) @ Matrix.Rotation(math.radians(10), 4, "X")
    cr = transformar(cranio("cranio_abade", osso, 1.0, True, alvo_tris=1400, vazio=m["tinta_preta"]), M_CR)
    orbs = [transformar(esfera("orb", (s * 0.0262, -0.052, -0.007), (0.0108, 0.007, 0.0098), luz, 10, 6), M_CR)
            for s in (1, -1)]
    orbs = [acabar(o, 80, wn=False) for o in orbs]
    t_cr = BVHTree.FromObject(cr, bpy.context.evaluated_depsgraph_get())
    # --- amarras de couro: uma tira em hélice (5 voltas) sob o crânio ---
    z1, z0 = z_cranio - 0.072, z_cranio - 0.160
    pts, nrm = [], []
    n_h = 5 * 12
    for i in range(n_h + 1):
        u = i / n_h
        a = 2 * math.pi * 5 * u + 0.4
        z = z1 + (z0 - z1) * u
        rr = _raio_haste(z, z_base, z_topo, r_pega) + 0.0018 + 0.0006 * math.sin(a * 0.5)
        d = Vector((math.cos(a), math.sin(a), 0))
        pts.append(d * rr + Vector((0, 0, z - 0.0025 * math.sin(a))))   # volta levemente torta
        nrm.append(d)
    helice = varrer("amarra", pts, retangulo(0.0028, 0.0145), couro, normais=nrm)
    # ponta solta da tira, presa por baixo da última volta
    a_f = 2 * math.pi * 5 + 0.4
    d_f = Vector((math.cos(a_f), math.sin(a_f), 0))
    t_f = Vector((-math.sin(a_f), math.cos(a_f), 0))
    rr = _raio_haste(z0, z_base, z_topo, r_pega) + 0.0035
    ponta = varrer("amarra_p", [d_f * rr + Vector((0, 0, z0)), d_f * (rr + 0.002) + t_f * 0.012 + Vector((0, 0, z0 - 0.018)),
                                d_f * (rr + 0.006) + t_f * 0.016 + Vector((0, 0, z0 - 0.040))],
                   retangulo(0.0028, 0.013), couro, normais=[d_f] * 3)
    # 2 tiras subindo pelas têmporas (nunca pelas órbitas) até a calota
    tiras = []
    for s in (1, -1):
        loc = [(s * 0.013, 0.012, -0.092), (s * 0.045, 0.006, -0.062), (s * 0.068, -0.002, -0.020),
               (s * 0.072, 0.002, 0.020), (s * 0.060, 0.006, 0.065), (s * 0.032, 0.010, 0.098), (0.0, 0.012, 0.107)]
        caminho = suavizar_caminho([M_CR @ Vector(p) for p in loc], 2)
        pp, nn = [], []
        for p in caminho:
            hit, nor, _, _ = t_cr.find_nearest(p)
            pp.append(hit + nor * 0.0022 if hit is not None else p)
            nn.append(nor if hit is not None else Vector((s, 0, 0)))
        topo_tira = Vector((s * 0.021, 0.004, z1 + 0.004))
        pp.insert(0, topo_tira)
        nn.insert(0, Vector((s, 0, 0)))
        tiras.append(varrer("tira", pp, retangulo(0.0026, 0.012), couro, normais=nn))
    amarras = [acabar(o, 40, wn=True) for o in [helice, ponta] + tiras]
    # --- arame de ferro: 3 voltas sob o couro + amarrilhos da mandíbula ---
    arames = []
    pts = []
    for i in range(37):
        u = i / 36
        a = 2 * math.pi * 3 * u
        z = z0 - 0.006 - 0.018 * u
        rr = _raio_haste(z, z_base, z_topo, r_pega) + 0.0013
        pts.append(Vector((rr * math.cos(a), rr * math.sin(a), z)))
    arames.append(tubo("arame", pts, 0.0013, ferro, lados=4))
    for s in (1, -1):        # do ramo da mandíbula ao arco zigomático
        loc = [(s * 0.062, 0.006, -0.050), (s * 0.067, 0.001, -0.033), (s * 0.071, -0.004, -0.018)]
        arames.append(tubo("arame_m", [M_CR @ Vector(p) for p in loc], 0.0011, ferro, lados=4))
    arames = [acabar(o, 80, wn=False) for o in arames]
    ob = juntar([haste, pont] + cravos + [cr] + orbs + amarras + arames, "cajado_haste")
    ob["pecas"] = "cajado_haste, cajado_ponteira, cajado_amarras (+arame), cranio_abade, cranio_abade_orbitas"
    RELATORIO["cajado_local"] = {"z_base": z_base, "z_cranio": z_cranio, "r_pega": r_pega}
    return [ob]


def queixo_cajado(z_cranio=0.752):
    """Ponto sob o queixo (mandíbula) no referencial do cajado."""
    M_CR = Matrix.Translation((0, -0.005, z_cranio)) @ Matrix.Rotation(math.radians(10), 4, "X")
    return M_CR @ Vector((0, -0.078, -0.121))


# ==========================================================================
# 2. Campainha de finados (ferro), pendurada sob o queixo (RightHand)
# ==========================================================================
# Referencial: origem no ponto de suspensão (argola de arame sob o queixo),
# pende em -Z. Sino de mão de museu: ~12 cm de altura e Ø ~9,4 cm (V&A
# O127696); aqui 9,2 cm de corpo e Ø 9,2 cm na boca, lábio grosso.

def campainha(m, recuo=Vector((0, 0.0, 0)), n_elos=2):
    """Argola sob o queixo (com o arame até a mandíbula), elos, sino, asa e badalo. `recuo` é o
    vetor (referencial da campainha) da argola de suspensão até o queixo (o arame vai até lá)."""
    ferro = m["ferro"]
    pecas = []
    # argola de arame (pendurada no queixo) e o arame que a liga à mandíbula
    R_a, r_a = 0.009, 0.0018
    pecas.append(toro("argola", R_a, r_a, ferro, seg=10, lados=4,
                      mt=Matrix.Translation((0, 0, R_a)) @ Matrix.Rotation(math.pi / 2, 4, "X")))
    topo_arg = Vector((0, 0, 2 * R_a))
    if recuo.length > 0.004:
        pecas.append(tubo("arame_q", [topo_arg, topo_arg + Vector(recuo) * 0.5 + Vector((0, 0, 0.004)),
                                      topo_arg + Vector(recuo)], 0.0012, ferro, lados=4))
    # elos alternados a 90°
    R, r, al = 0.0085, 0.0021, 1.45
    passo = 2 * R * al - 2.3 * r
    z = -(R * al - r)
    for k in range(n_elos):
        rot = Matrix.Rotation(math.pi / 2, 4, "Y") @ (Matrix.Rotation(math.pi / 2, 4, "X") if k % 2 == 0 else Matrix())
        pecas.append(toro("elo", R, r, ferro, seg=10, lados=4, alongar=al, mt=Matrix.Translation((0, 0, z)) @ rot))
        z -= passo
    # asa (coroa) do sino
    z_asa = z + passo - (R * al - r) - 0.007
    pecas.append(toro("asa", 0.0075, 0.0026, ferro, seg=10, lados=4,
                      mt=Matrix.Translation((0, 0, z_asa)) @ Matrix.Rotation(math.pi / 2, 4, "X")))
    zt = z_asa - 0.0075
    perfil = [(0.0, 0.0), (0.012, -0.001), (0.022, -0.004), (0.028, -0.010), (0.0305, -0.020), (0.031, -0.036),
              (0.034, -0.056), (0.040, -0.073), (0.0455, -0.085), (0.0465, -0.0905), (0.0445, -0.0925),
              (0.040, -0.089), (0.035, -0.078), (0.027, -0.050), (0.022, -0.020), (0.0, -0.008)]
    sino = torno("sino", [(r_, zt + z_) for r_, z_ in perfil], ferro, lados=16, inverter=True)
    pecas.append(sino)
    pecas.append(tubo("badalo_h", [Vector((0, 0, zt - 0.008)), Vector((0, 0, zt - 0.072))], 0.0022, ferro, lados=4))
    pecas.append(esfera("badalo", (0, 0, zt - 0.079), (0.0095, 0.0095, 0.011), ferro, 8, 5))
    pecas = [acabar(o, 40 if o.name.startswith("sino") else 80, wn=o.name.startswith("sino")) for o in pecas]
    ob = juntar(pecas, "campainha")
    RELATORIO["campainha_altura"] = round(-(zt - 0.0925), 3)
    return [ob]


# ==========================================================================
# 3. Livro dos Defuntos (Hips) e 4. corrente
# ==========================================================================
# Códice de 0,20 × 0,28 × 0,09 m (ratificado no design): tábuas de madeira
# forradas de couro (1,5 cm), lombada arredondada com 2 nervos e 2 tiras de
# ferro, bloco de pergaminho com a frente côncava, 4 cantoneiras com cravos,
# fecho de ferro na borda das folhas, argola da corrente no topo junto à lombada.
# Referencial interno do livro: X = largura (lombada em -X), Y = espessura (capa
# da frente em -Y), Z = altura. Origem do prop = ANCORA (argola da corrente).
LW, LT, LH, EC = 0.20, 0.09, 0.28, 0.015
# A argola fica no MEIO do topo da tábua de trás (a que encosta na saia): o centro de massa
# fica debaixo dela, então o livro pende a prumo e rente ao corpo.
ANCORA = Vector((0.0, LT / 2 - EC / 2, LH / 2 + 0.010))


def _x_frente_folhas(y):
    """Borda da frente do miolo (côncava, como nos códices de lombada redonda)."""
    return LW / 2 - 0.007 - 0.0035 * (1 - (2 * y / (LT - 2 * EC)) ** 2)


def livro(m, baixo=Vector((0, 0, -1))):
    """Capa, miolo, cantoneiras, fecho, runa, luz das folhas e fita numa malha (`livro_capa`).
    `baixo` = direção da gravidade no referencial do livro (a fita cai por ela)."""
    couro, perg = mat(m, "tinta_preta__couro"), mat(m, "osso__pergaminho")
    ferro, luz, rubrica = m["ferro"], m["espectral"], m["vermelho_rubrica"]
    pecas = []
    x0 = -LW / 2 + 0.010                                  # onde as tábuas encontram a lombada
    # tábuas forradas de couro
    for s in (-1, 1):
        pecas.append(caixa("tabua", ((x0 + LW / 2) / 2, s * (LT / 2 - EC / 2), 0), (LW / 2 - x0, EC, LH), couro,
                           chanfro=0.0035, seg=2))
    # lombada arredondada (meia elipse) com 2 nervos
    perf = []
    for k in range(9):
        a = math.pi / 2 + math.pi * k / 8                 # de trás (+Y) pela lombada (-X) até a frente (-Y)
        perf.append((x0 - 0.002 + 0.014 * math.cos(a), (LT / 2) * math.sin(a)))
    perf.append((x0 + 0.004, -LT / 2 + 0.001))
    perf.append((x0 + 0.004, LT / 2 - 0.001))
    zs = [-LH / 2, -0.045, -0.038, -0.032, 0.032, 0.038, 0.045, LH / 2]
    nervo = {2: 0.0028, 5: 0.0028}
    verts, faces = [], []
    for i, z in enumerate(zs):
        for x, y in perf:
            d = nervo.get(i, 0.0)
            cx = x0 - 0.002
            if x < x0:
                vx, vy = x - cx, y
                nrm = Vector((vx / 0.014 ** 2, vy / (LT / 2) ** 2, 0)).normalized()
                verts.append((x + nrm.x * d, y + nrm.y * d, z))
            else:
                verts.append((x, y, z))
    L = len(perf)
    for i in range(len(zs) - 1):
        for k in range(L):
            a, b = i * L + k, i * L + (k + 1) % L
            faces.append((b, a, a + L, b + L))
    faces.append(tuple(range(L)))
    faces.append(tuple(reversed(range((len(zs) - 1) * L, len(zs) * L))))
    lomb = malha("lombada", verts, faces, couro)
    bm = bmesh.new()
    bm.from_mesh(lomb.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(lomb.data)
    bm.free()
    pecas.append(lomb)
    # miolo de pergaminho: frente côncava, levemente ondulado
    ym = LT / 2 - EC - 0.0005
    secao = [(x0 + 0.002, -ym)] + [(_x_frente_folhas(y), y) for y in (-ym, -ym / 2, 0.0, ym / 2, ym)] + [(x0 + 0.002, ym)]
    hz = LH / 2 - 0.006
    verts = []
    for z, inch in ((-hz, 0.0), (0.0, 0.0012), (hz, 0.0)):
        for x, y in secao:
            verts.append((x + (inch if x > 0 else 0), y, z))
    n_s = len(secao)
    faces = []
    for i in range(2):
        for k in range(n_s):
            a, b = i * n_s + k, i * n_s + (k + 1) % n_s
            faces.append((a, b, b + n_s, a + n_s))
    faces.append(tuple(reversed(range(n_s))))
    faces.append(tuple(range(2 * n_s, 3 * n_s)))
    miolo = malha("miolo", verts, faces, perg)
    bm = bmesh.new()
    bm.from_mesh(miolo.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(miolo.data)
    bm.free()
    pecas.append(miolo)
    # tiras de ferro na lombada (passam para as duas capas)
    for zt in (-0.105, 0.105):
        cam = [Vector((x0 + 0.026, LT / 2 + 0.0012, zt)), Vector((x0 + 0.004, LT / 2 + 0.0012, zt))]
        for k in range(1, 8):
            a = math.pi / 2 + math.pi * k / 8
            cam.append(Vector((x0 - 0.002 + 0.0165 * math.cos(a), (LT / 2 + 0.0012) * math.sin(a), zt)))
        cam += [Vector((x0 + 0.004, -LT / 2 - 0.0012, zt)), Vector((x0 + 0.026, -LT / 2 - 0.0012, zt))]
        nn = []
        for i, p in enumerate(cam):
            nn.append(Vector((0, 1 if p.y > 0 else -1, 0)) if p.x > x0 else Vector(((p.x - x0 + 0.002) / 0.0165 ** 2, p.y / (LT / 2) ** 2, 0)).normalized())
        pecas.append(varrer("tira_ferro", cam, retangulo(0.0022, 0.016), ferro, normais=nn))
    # cantoneiras (frente) com dobra nas bordas e 3 cravos
    yf = -LT / 2 - 0.0011
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx = (LW / 2 + 0.0008) if sx > 0 else (x0 + 0.0)
            cz = sz * (LH / 2 + 0.0008)
            leg = 0.048
            tri_pts = [(cx, cz), (cx - sx * leg, cz), (cx, cz - sz * leg)]
            if sx < 0:      # junto da lombada: cantoneira em L (a lombada ocupa o canto)
                tri_pts = [(cx + 0.004, cz), (cx + 0.004 + leg, cz), (cx + 0.004, cz - sz * leg)]
            vs = [(x, yf - 0.0011, z) for x, z in tri_pts] + [(x, yf + 0.0011, z) for x, z in tri_pts]
            fs = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
            c = malha("cantoneira", vs, fs, ferro, suave=False)
            bm = bmesh.new()
            bm.from_mesh(c.data)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(c.data)
            bm.free()
            chanfrar(c, 0.0009, 2)
            pecas.append(c)
            # dobra pela espessura da tábua (borda de cima/baixo)
            xa = min(p[0] for p in tri_pts)
            xb = max(p[0] for p in tri_pts)
            pecas.append(caixa("dobra", ((xa + xb) / 2 - sx * 0.004, -LT / 2 + EC / 2 - 0.0005, cz + sz * 0.0008),
                               (xb - xa - 0.010, EC + 0.003, 0.0022), ferro, chanfro=0.0007, seg=1))
            if sx > 0:
                pecas.append(caixa("dobra", (cx + 0.0008, -LT / 2 + EC / 2 - 0.0005, cz - sz * (leg / 2 - 0.004)),
                                   (0.0022, EC + 0.003, leg - 0.010), ferro, chanfro=0.0007, seg=1))
            for (fx, fz) in ((0.78, 0.12), (0.12, 0.78), (0.22, 0.22)):
                px = tri_pts[0][0] + (tri_pts[1][0] - tri_pts[0][0]) * fx * 0.9
                pz = tri_pts[0][1] + (tri_pts[2][1] - tri_pts[0][1]) * fz * 0.9
                cv = torno("cravo", [(0.0028, 0.0), (0.0024, -0.0012), (0.0, -0.0018)], ferro, lados=6, inverter=True)
                pecas.append(transformar(cv, Matrix.Translation((px, yf - 0.001, pz)) @ Matrix.Rotation(-math.pi / 2, 4, "X")))
    # fecho: chapa em U pela borda das folhas + trinco na capa da frente
    zf = 0.0
    cam = [Vector((LW / 2 - 0.040, LT / 2 + 0.0012, zf)), Vector((LW / 2 - 0.004, LT / 2 + 0.0012, zf)),
           Vector((LW / 2 + 0.003, LT / 2 - 0.004, zf)), Vector((LW / 2 + 0.0045, 0.0, zf)),
           Vector((LW / 2 + 0.003, -LT / 2 + 0.004, zf)), Vector((LW / 2 - 0.004, -LT / 2 - 0.0012, zf)),
           Vector((LW / 2 - 0.030, -LT / 2 - 0.0012, zf))]
    nn = [Vector((0, 1, 0)), Vector((0.3, 1, 0)), Vector((1, 1, 0)), Vector((1, 0, 0)), Vector((1, -1, 0)),
          Vector((0.3, -1, 0)), Vector((0, -1, 0))]
    pecas.append(varrer("fecho", cam, retangulo(0.0022, 0.022), ferro, normais=[n.normalized() for n in nn]))
    pecas.append(caixa("trinco", (LW / 2 - 0.038, -LT / 2 - 0.0025, zf), (0.020, 0.0035, 0.030), ferro, chanfro=0.0012))
    pino = torno("pino", [(0.0035, 0.0), (0.0035, -0.004), (0.0045, -0.0045), (0.0, -0.006)], ferro, lados=8,
                 inverter=True)
    pecas.append(transformar(pino, Matrix.Translation((LW / 2 - 0.038, -LT / 2 - 0.0035, zf)) @ Matrix.Rotation(-math.pi / 2, 4, "X")))
    # argola da corrente (no meio do topo da tábua de trás) + grampo
    pecas.append(caixa("grampo", (ANCORA.x, ANCORA.y, LH / 2 + 0.002), (0.014, 0.006, 0.006), ferro, chanfro=0.0012))
    pecas.append(toro("argola", 0.0085, 0.0022, ferro, seg=10, lados=4,
                      mt=Matrix.Translation(ANCORA) @ Matrix.Rotation(math.pi / 2, 4, "Y")))
    # runa: círculo + cruz de braços iguais + V e C latinos entrelaçados (relevo de ~1,5 mm)
    yr = -LT / 2 - 0.0002
    cx, cz, R = 0.010, 0.015, 0.037
    sec = circulo(4, math.pi / 4, 1.0, 0.55)      # u = largura do traço, v = relevo
    runa = []
    runa.append(varrer("r_circ", [Vector((cx + R * math.cos(2 * math.pi * k / 36), yr, cz + R * math.sin(2 * math.pi * k / 36)))
                                  for k in range(36)], sec, luz, escala=0.0034, ref=(0, -1, 0), fechado=True))
    for a, b in (((-R, 0), (R, 0)), ((0, -R), (0, R))):
        runa.append(varrer("r_cruz", [Vector((cx + a[0], yr, cz + a[1])), Vector((cx + b[0], yr, cz + b[1]))], sec, luz,
                           escala=0.0028, ref=(0, -1, 0)))
    runa.append(varrer("r_v", [Vector((cx - 0.021, yr, cz + 0.024)), Vector((cx, yr, cz - 0.026)),
                               Vector((cx + 0.021, yr, cz + 0.024))], sec, luz, escala=0.0028, ref=(0, -1, 0)))
    runa.append(varrer("r_c", [Vector((cx + 0.0185 * math.cos(math.radians(a)), yr, cz + 0.0185 * math.sin(math.radians(a))))
                               for a in range(45, 316, 18)], sec, luz, escala=0.0028, ref=(0, -1, 0)))
    pecas += runa
    # luz entre as folhas: 3 linhas na borda da frente (acompanham a concavidade)
    for yl in (-0.019, 0.0, 0.018):
        pecas.append(caixa("luz", (_x_frente_folhas(yl) + 0.0006, yl, 0), (0.002, 0.0028, LH - 0.08), luz))
    # fita marcadora: sai do miolo pela borda de baixo e cai pela gravidade
    baixo = Vector(baixo).normalized()
    p0 = Vector((0.050, 0.006, -LH / 2 + 0.012))
    p1 = Vector((0.050, 0.006, -LH / 2 - 0.004))
    fora = Vector((0, -1, 0))
    cam = [p0, p1]
    for k in range(1, 7):
        u = k / 6
        cam.append(p1 + baixo * (0.19 * u) + fora * (0.010 * math.sin(u * math.pi * 0.5)) + Vector((0.004 * math.sin(u * 4), 0, 0)))
    nn = [Vector((0, -1, 0))] * len(cam)
    fita = varrer("fita", cam, retangulo(0.0015, 0.020), rubrica, normais=nn)
    pecas.append(fita)
    acab = []
    for o in pecas:
        if o.name.startswith(("tabua", "cantoneira", "dobra", "trinco", "grampo")):
            acab.append(acabar(o, 35, True))
        elif o.name.startswith(("lombada", "miolo", "tira_ferro", "fecho", "fita")):
            acab.append(acabar(o, 40, True))
        else:
            acab.append(acabar(o, 80, False))
    ob = juntar(acab, "livro_capa")
    transformar(ob, Matrix.Translation(-ANCORA))
    ob["pecas"] = "livro_capa, livro_miolo, livro_cantoneiras (+fecho, tiras, argola), livro_runa, livro_luz_folhas, livro_fita"
    return [ob]


ELO_R, ELO_r = 0.0125, 0.0036            # elo de ~4,0 × 3,2 cm, arame de Ø 7,2 mm
PASSO_ELO = 2 * ELO_R * 1.35 - 2.3 * ELO_r


def _elos_na_curva(curva, material, partido_no_fim=False, n=None):
    """Elos alternados a 90° ao longo da polilinha (n: quantos; sem ele, pelo comprimento)."""
    R, r = ELO_R, ELO_r
    compr = sum((curva[i + 1] - curva[i]).length for i in range(len(curva) - 1))
    n = n or max(1, round(compr / PASSO_ELO))
    passo = compr / n
    al = (passo + 2.3 * r) / (2 * R)
    elos, acum, alvo_s = [], 0.0, passo / 2
    for j in range(len(curva) - 1):
        seg = (curva[j + 1] - curva[j]).length
        while acum + seg >= alvo_s and len(elos) < n:
            p = curva[j].lerp(curva[j + 1], (alvo_s - acum) / seg)
            t = (curva[j + 1] - curva[j]).normalized()
            b = t.cross(Vector((0, 0, 1)))
            b = b.normalized() if b.length > 1e-2 else Vector((1, 0, 0)).cross(t).normalized()
            if len(elos) % 2:
                b = t.cross(b).normalized()
            el = toro("elo", R, r, material, seg=10, lados=4, alongar=al)
            if partido_no_fim and len(elos) == n - 1:          # o elo partido: abre um vão
                bm = bmesh.new()
                bm.from_mesh(el.data)
                bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x > R * al * 0.55 and v.co.y > -0.002],
                                 context="VERTS")
                bm.to_mesh(el.data)
                bm.free()
            elos.append(transformar(el, matriz_eixos(t, b, t.cross(b).normalized(), p)))
            alvo_s += passo
        acum += seg
    return elos


def corrente(m, lados=None, toco=None):
    """
    Corrente de biblioteca (ferro) em V raso: dois `lados` (polilinhas), cada um de uma argola
    do cinto até a argola do livro, e o `toco`: a ponta arrancada da estante, que sobra na
    argola da frente e termina no elo partido. Referencial: origem na argola do livro.
    """
    ferro = m["ferro"]
    if lados is None:
        lados = [[Vector((s * 0.045, 0, 0.027)), Vector((0, 0, 0))] for s in (-1, 1)]
    partes = []
    for lado in lados:
        partes += _elos_na_curva(lado, ferro)
    n_l = len(partes)
    if toco:
        partes += _elos_na_curva(toco, ferro, partido_no_fim=True, n=2)
    RELATORIO["corrente_elos"] = {"V": n_l, "toco": len(partes) - n_l}
    return [juntar([acabar(e, 80, False) for e in partes], "corrente")]


def argola_provisoria(m, topo, fundo, fora):
    """Argola em D numa presilha de couro que abraça a corda. Só existe enquanto o cinto de
    couro (armadura.py) não entrega as argolas dele em ctx["ancoras_cinto"]."""
    ferro, couro = m["ferro"], mat(m, "tinta_preta__couro")
    lado = Vector((0, 0, 1)).cross(fora).normalized()
    pts = [fundo + Vector((0, 0, 0.0025)) + lado * (0.0145 * math.sin(a)) + Vector((0, 0, 0.0145 * (1 - math.cos(a))))
           for a in [2 * math.pi * k / 10 for k in range(10)]]
    anel = tubo("argola", pts, 0.0025, ferro, lados=4, fechado=True, tampas=False)
    cam = [topo - fora * 0.012, topo + Vector((0, 0, 0.016)), topo + fora * 0.017, fundo + fora * 0.004 + Vector((0, 0, 0.055)),
           fundo + fora * 0.0035 + Vector((0, 0, 0.027))]
    tira = varrer("presilha", cam, retangulo(0.003, 0.020), couro,
                  normais=[-fora, Vector((0, 0, 1)), fora, fora, fora])
    return [acabar(anel, 80, False), acabar(tira, 40, True)]


# ==========================================================================
# 5. Tinteiro de chifre + luz + pena (Hips)
# ==========================================================================
# Chifre de boi de ~15 cm com a boca para cima (Ø ~6,2 cm), aro de ferro com
# orelha, tira de couro dobrada por cima do cinto. Pena de ganso de ~22 cm.
# Referencial: origem no topo do cinto (onde a tira dobra), -Y = para fora do
# corpo, +Z para cima.

CURVA_CHIFRE = ((0, 0), (0.002, -0.035), (0.008, -0.075), (0.020, -0.105), (0.038, -0.118), (0.055, -0.112))
RAIOS_CHIFRE = (0.031, 0.028, 0.022, 0.016, 0.010, 0.0035)


def tinteiro(m, boca=Vector((0, -0.034, -0.050)), frente=Vector((0, -1, 0)), dir_pena=Vector((0, 0, 1)),
             tira=None, inclina=(0, 0.003, 0.008, 0.014, 0.018, 0.020)):
    frente_mundo = Vector(frente).normalized()
    """`boca`: centro da boca; `frente`: para onde a ponta curva (além de para fora);
    `dir_pena`: direção da pena; `tira`: pontos da tira de couro (do cinto à orelha do aro);
    `inclina`: quanto cada trecho do chifre sai para fora (negativo = encosta no corpo)."""
    chifre_m, couro = mat(m, "tinta_preta__chifre"), mat(m, "tinta_preta__couro")
    ferro, luz, pena_m = m["ferro"], m["espectral"], mat(m, "osso__pena")
    boca = Vector(boca)
    fora = Vector((0, -1, 0))
    frente = Vector(frente)
    frente = (frente - frente.dot(fora) * fora)
    frente = frente.normalized() if frente.length > 1e-4 else Vector((1, 0, 0))
    ctrl = [(o, f, z) for o, (f, z) in zip(inclina, CURVA_CHIFRE)]
    cam = suavizar_caminho([boca + fora * o + frente * f + Vector((0, 0, dz)) for o, f, dz in ctrl], 2)
    rs_c = RAIOS_CHIFRE
    rs = []
    for i in range(len(cam)):
        x = i / 2
        k = min(int(x), len(rs_c) - 2)
        f = x - k
        r = rs_c[k] * (1 - f) + rs_c[k + 1] * f
        if 1 <= i <= 4:
            r += 0.0009 * (i % 2)          # anéis de crescimento perto da boca
        rs.append(r)
    pecas = []
    ch = tubo("chifre", cam, rs, chifre_m, lados=12, ref=(0, 0, 1), tampas=False)
    bm = bmesh.new()           # fecha a ponta com um vértice
    bm.from_mesh(ch.data)
    bm.verts.ensure_lookup_table()
    ult = [bm.verts[i] for i in range(len(bm.verts) - 12, len(bm.verts))]
    ponta = bm.verts.new(cam[-1] + (cam[-1] - cam[-2]).normalized() * 0.004)
    for k in range(12):
        bm.faces.new((ult[k], ult[(k + 1) % 12], ponta))
    bm.to_mesh(ch.data)
    bm.free()
    if ch.data.uv_layers:
        ch.data.uv_layers.remove(ch.data.uv_layers[0])
    pecas.append(ch)
    # borda e parede interna da boca
    borda = torno("borda", [(0.0245, -0.014), (0.0258, -0.002), (0.028, 0.0008), (0.0305, 0.0006), (0.031, -0.002)],
                  chifre_m, lados=12, inverter=True)
    pecas.append(transformar(borda, Matrix.Translation(boca)))
    # aro de ferro com orelha (lado do corpo, +Y)
    aro = torno("aro", [(0.0300, -0.023), (0.0326, -0.0215), (0.0330, -0.004), (0.0312, -0.0015)], ferro, lados=12)
    pecas.append(transformar(aro, Matrix.Translation(boca)))
    orelha = boca + Vector((0, 0.0345, -0.010))
    pecas.append(toro("orelha", 0.0055, 0.0017, ferro, seg=8, lados=4,
                      mt=Matrix.Translation(orelha) @ Matrix.Rotation(math.pi / 2, 4, "Y")))
    # luz: tinta de cinza acesa, abaulada acima da borda
    lz = torno("luz", [(0.0, 0.006), (0.012, 0.0048), (0.021, 0.0012), (0.0255, -0.004)], luz, lados=12,
               inverter=True)
    pecas.append(transformar(lz, Matrix.Translation(boca)))
    # tira de couro: do cinto à orelha do aro
    if tira is None:
        tira = [Vector((0, 0.010, -0.004)), Vector((0, 0, 0.004)), Vector((0, -0.012, -0.002)),
                Vector((0, -0.010, -0.020)), orelha + Vector((0, 0.001, 0.008))]
    tira = suavizar_caminho(tira, 3)
    nn = []
    for i, p in enumerate(tira):
        t = (tira[min(i + 1, len(tira) - 1)] - tira[max(i - 1, 0)]).normalized()
        lado = Vector((1, 0, 0))
        nn.append(t.cross(lado).normalized())
    pecas.append(varrer("tira", tira, retangulo(0.0024, 0.013), couro, normais=nn))
    # pena de ganso: cálamo + ráquis + vexilo com barbas desgrenhadas
    d = Vector(dir_pena).normalized()
    base = boca + Vector((0, 0, -0.030))
    lado = d.cross(frente_mundo)            # o vexilo fica de face para a frente do personagem
    lado = (lado if lado.length > 1e-3 else Vector((1, 0, 0))).normalized()
    if lado.dot(Vector((0, -1, 0))) < 0:
        lado = -lado
    rq = [base + d * (0.22 * i / 8) + lado * (0.006 * math.sin(math.pi * i / 8) * (i / 8)) for i in range(9)]
    pecas.append(tubo("calamo", rq, [0.0028, 0.0026, 0.0023, 0.0019, 0.0015, 0.0012, 0.0009, 0.0006, 0.0003],
                      pena_m, lados=5))
    normal_vane = d.cross(lado).normalized()
    vs, fs = [], []
    for side, larg in ((1, 0.0135), (-1, 0.0065)):
        i0 = len(vs)
        n_v = 10
        for i in range(n_v + 1):
            u = i / n_v
            p = base + d * (0.075 + 0.145 * u) + lado * (0.006 * math.sin(math.pi * (0.34 + 0.66 * u)) * (0.34 + 0.66 * u))
            w = larg * math.sin(math.pi * min(1.0, u * 1.08)) ** 0.6
            if i in (3, 6) and side > 0:
                w *= 0.45                                   # barbas separadas (desgrenhada)
            if i == 5 and side < 0:
                w *= 0.5
            q = p + lado * side * w - d * w * 0.55 + normal_vane * (0.002 * side * u)
            vs += [p, q]
        for i in range(n_v):
            a = i0 + 2 * i
            fs.append((a, a + 2, a + 3, a + 1) if side > 0 else (a, a + 1, a + 3, a + 2))
    vex = malha("vexilo", vs, fs, pena_m)
    bm = bmesh.new()
    bm.from_mesh(vex.data)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
    bm.to_mesh(vex.data)
    bm.free()
    pecas.append(vex)
    out = []
    for o in pecas:
        if o.name.startswith(("aro", "orelha", "tira")):
            out.append(acabar(o, 35, True))
        else:
            out.append(acabar(o, 60, False))
    ob = juntar(out, "tinteiro_chifre")
    ob["pecas"] = "tinteiro_chifre (+aro, tira), tinteiro_luz, pena"
    return [ob]


# ==========================================================================
# 6. Crânio do peregrino no cinto + cordão (Hips)
# ==========================================================================
# Crânio pequeno (escala 0,60: ~0,12 × 0,085 × 0,11 m sem mandíbula), com um
# arreio de cordão (volta na altura da testa + arco sagital) e o cordão que
# sobe ao cinto. Referencial: origem no nó do cinto, -Y = para fora.

def cranio_cinto(m, centro=Vector((0, -0.05, -0.16)), giro=Matrix(), cordao=None, escala=0.60):
    """`centro`/`giro`: posição e rotação do crânio. O cordão sai do nó (origem) e prende no
    ponto do arreio mais perto dele (lado de dentro, de cima). `cordao(no, ponto)` -> pontos
    do caminho (para contornar a roupa); sem ele, vai reto."""
    osso, corda = m["osso"], mat(m, "cinza_mortalha__corda")
    s = escala
    cr = cranio("cranio_cinto", osso, s, mandibula=False, alvo_tris=640, vazio=m["tinta_preta"])
    M = Matrix.Translation(centro) @ giro.to_4x4()
    transformar(cr, M)
    t = BVHTree.FromObject(cr, bpy.context.evaluated_depsgraph_get())
    pecas = [cr]

    def no_osso(loc, off=0.0026):
        p = M @ (Vector(loc) * s)
        hit, nor, _, _ = t.find_nearest(p)
        return (hit + nor * off, nor) if hit is not None else (p, Vector((0, 0, 1)))
    # volta do arreio: acima das órbitas, abaixo da calota
    anel = [no_osso((0.074 * math.sin(a), 0.006 + 0.094 * -math.cos(a), 0.032 + 0.010 * math.cos(a)))
            for a in [2 * math.pi * k / 12 for k in range(12)]]
    pecas.append(tubo("arreio", [p for p, _ in anel], 0.0022, corda, lados=4, fechado=True, tampas=False))
    arco = [no_osso((0.0, 0.006 + 0.094 * -math.cos(a), 0.032 + 0.072 * math.sin(a)))
            for a in [math.pi * k / 6 for k in range(1, 6)]]
    pecas.append(tubo("arreio_s", [anel[0][0]] + [p for p, _ in arco] + [anel[6][0]], 0.0022, corda, lados=4))
    no = Vector((0, 0, 0))
    z_c = (M @ Vector((0, 0, 0))).z
    alvo = min([p for p, _ in anel + arco if p.z > z_c], key=lambda q: (q - no).xy.length)   # o mais a prumo
    caminho = cordao(no, alvo) if cordao else [no, alvo]
    pecas.append(tubo("cordao", suavizar_caminho(caminho, 2), 0.0033, corda, lados=5))
    RELATORIO["cranio_cinto_cordao_local"] = (no, alvo)
    pecas = [pecas[0]] + [acabar(o, 80, False) for o in pecas[1:]]
    ob = juntar(pecas, "cranio_cinto")
    ob["pecas"] = "cranio_cinto (+cordão e arreio)"
    return [ob]


# ==========================================================================
# 7. Rosário de ossos (LeftHand)
# ==========================================================================
# Três voltas de contas (Ø 13 mm; redondas e, a cada quatro, uma vértebra pequena) assentadas
# na pele e na manga justa do punho, e um fio de ~0,28 m caindo pela gravidade, com uma
# falange maior no fim. Referencial: origem no centro do punho, Y ao longo da mão (para os
# dedos), X = lado da palma, Z = X × Y. `baixo` é a gravidade nesse referencial.
VOLTAS_ROSARIO = (-0.028, -0.0155, -0.003)
R_CONTA = 0.0066


def rosario(m, baixo=Vector((0, 0, -1)), comprimento=0.28, raio=None):
    """`raio(dy, ângulo)`: distância do eixo do punho até a superfície (pele ou manga)."""
    osso = m["osso"]
    pecas = []
    X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
    if raio is None:
        def raio(dy, a):
            return math.hypot(0.040 * math.cos(a), 0.026 * math.sin(a))
    N = 48
    voltas = []
    for volta, dy in enumerate(VOLTAS_ROSARIO):
        ang = [2 * math.pi * k / N for k in range(N)]
        rs = [raio(dy + 0.004 * math.sin(a + volta), a) + R_CONTA * 0.92 for a in ang]
        rs = [max(rs[k], (rs[k - 1] + rs[(k + 1) % N]) / 2) for k in range(N)]    # o fio não entra em vales
        rs = [(rs[k - 1] + 2 * rs[k] + rs[(k + 1) % N]) / 4 for k in range(N)]
        curva = [Y * (dy + 0.004 * math.sin(a + volta)) + (Z * math.cos(a) + X * math.sin(a)) * r for a, r in zip(ang, rs)]
        compr = [0.0]
        for k in range(N):
            compr.append(compr[-1] + (curva[(k + 1) % N] - curva[k]).length)
        n_c = int(compr[-1] / (2 * R_CONTA * 1.0))
        pts = []
        for i in range(n_c):
            alvo = (i + 0.5 * (volta % 2)) / n_c * compr[-1]
            k = max(j for j in range(N) if compr[j] <= alvo + 1e-9)
            a, b = curva[k], curva[(k + 1) % N]
            p, tg = a.lerp(b, (alvo - compr[k]) / (compr[k + 1] - compr[k])), (b - a).normalized()
            pts.append(p)
            if i % 4 == 2:
                pecas.append(tubo("vert", [p - tg * 0.0058, p - tg * 0.0035, p + tg * 0.0035, p + tg * 0.0058],
                                  [0.0044, 0.0070, 0.0070, 0.0044], osso, lados=5))
            else:
                pecas.append(esfera("conta", p, R_CONTA, osso, 5, 4))
        voltas.append(pts)
    baixo = Vector(baixo).normalized()
    inicio = max(voltas[1], key=lambda q: q.dot(baixo)) + baixo * 0.006
    lateral = baixo.cross(Y).normalized()
    fio = [inicio + baixo * (comprimento * u) + lateral * (0.010 * math.sin(math.pi * u)) + Y * (0.006 * math.sin(2 * math.pi * u))
           for u in [i / 17 for i in range(18)]]
    pecas.append(tubo("fio", fio[::2] + [fio[-1]], 0.0012, osso, lados=3))
    for i, p in enumerate(fio[1:-1]):
        d = (fio[i + 2] - fio[i]).normalized()
        if i % 4 == 2:
            pecas.append(tubo("vert", [p - d * 0.0055, p - d * 0.0032, p + d * 0.0032, p + d * 0.0055],
                              [0.0044, 0.0070, 0.0070, 0.0044], osso, lados=5))
        else:
            pecas.append(esfera("conta", p, 0.0060, osso, 5, 4))
    fim = fio[-1]
    pecas.append(tubo("fal_fim", [fim, fim + baixo * 0.006, fim + baixo * 0.016, fim + baixo * 0.034, fim + baixo * 0.044,
                                  fim + baixo * 0.049], [0.004, 0.0075, 0.0052, 0.0052, 0.0072, 0.004], osso, lados=6))
    pecas = [acabar(o, 80, False) for o in pecas]
    ob = juntar(pecas, "rosario")
    RELATORIO["rosario"] = {"fio_m": comprimento, "contas_por_volta": [len(v) for v in voltas],
                            "raio_mm": [[round(1000 * f(q.length for q in v)) for f in (min, max)] for v in voltas]}
    RELATORIO["_rosario_fio"] = (inicio, fim + baixo * 0.049)
    return [ob]


# ==========================================================================
# 8. Almas (chamas emissivas)
# ==========================================================================
# A alma do chamado flutua na vertical do fio do rosário: o osso do fio (sec_rosario_1) pende
# sempre a prumo da mão, então "para cima" e "para a frente" valem em qualquer pose. Presa à mão
# ela girava com o punho e entrava na barriga no idle.
ALMA_CHAMADA = {"frente": 0.17, "acima": 0.19}      # m, do alto do fio até a base da chama
ALMAS = {   # nome: (altura, seed, eixo, rastro, línguas)
    "alma_chamada": (0.095, 1, (0, 0, 1), 0.08, 2),
    "alma_ombro": (0.09, 2, (0.25, 0.1, 1), 0.06, 2),
    "alma_chao": (0.10, 4, (0, 0, 1), 0.06, 2),
}


def alma(m, nome):
    h, seed, eixo, rastro, ling = ALMAS[nome]
    return [chama(nome, h, m["espectral"], seed=seed, eixo=eixo, rastro=rastro, linguas=ling)]


# ==========================================================================
# Montagem no Venâncio (posições, texel, .glb avulsos e prender)
# ==========================================================================

def _menor_folga(pontos, arvore, alcance=1.0):
    """Menor distância com sinal (+ = por fora) dos pontos até a superfície, só perto dela."""
    pior = 1.0
    for p in pontos:
        hit, nor, _, dist = arvore.find_nearest(p, alcance)
        if hit is not None:
            pior = min(pior, (p - hit).dot(nor))
    return pior


def _pontos(ob, mt=Matrix()):
    return [mt @ v.co for v in ob.data.vertices]


def folga_entre(a, b):
    """Menor distância entre os vértices de `a` e a superfície de `b` (mesmo referencial)."""
    t = BVHTree.FromObject(b, bpy.context.evaluated_depsgraph_get(), deform=False)
    mw_a, inv_b = a.matrix_world, b.matrix_world.inverted()
    return round(min((t.find_nearest(inv_b @ (mw_a @ v.co))[3] or 9) for v in a.data.vertices), 4)


# --------------------------------------------------------------------------
# Pega do cajado (render #13, design "PEGA DO CAJADO")
# --------------------------------------------------------------------------
# Centro do punho no espaço do pose bone RightHand (m; X local = dorso da mão, -X = normal
# da palma; Y = ao longo da mão; Z = eixo da haste). É a pega do #12 (círculo pelas juntas
# do médio com os dedos do #12), fixada no osso, e recuada 5,7 mm em -X (para longe da
# palma) até a folga da palma ficar em +0,5 mm (alvo 0 a +1 mm). Fixa: os dedos não a movem.
PEGA_NO_OSSO = Vector((-0.0339, 0.0890, 0.0116))
R_PEGA = 0.0185          # Ø 37 mm na pega (guia: 25–40 mm). Plano B do design: 0.017 (Ø 34)
ALCANCE_PEGA = 0.07      # trecho medido: ±7 cm do punho ao longo da haste


def _pontos_mao(obs, mt_inv, alcance=ALCANCE_PEGA):
    """Vértices da mão direita na pose (avaliados), no referencial do cajado, com o osso
    dominante de cada um (palma = RightHand; dedos = RightHand<Dedo><n>)."""
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for ob in obs:
        nomes = {vg.index: vg.name for vg in ob.vertex_groups}
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        for v, v0 in zip(me.vertices, ob.data.vertices):
            if not v0.groups:
                continue
            n = nomes[max(v0.groups, key=lambda e: e.weight).group]
            if not n.startswith(P + "RightHand"):
                continue
            q = mt_inv @ (ev.matrix_world @ v.co)
            if abs(q.z) <= alcance:
                out.append((n[len(P + "RightHand"):] or "palma", ob.name == "corpo", q))
        ev.to_mesh_clear()
    return out


def folgas_pega(pontos, haste):
    """Menor folga (mm, negativo = dentro da madeira) por região da mão, contra a malha
    real da haste: 'folgas_mm' = pele + cascas (critério do design) e 'folgas_pele_mm'."""
    t = BVHTree.FromObject(haste, bpy.context.evaluated_depsgraph_get())
    tudo, pele = {}, {}
    for reg, e_pele, q in pontos:
        hit, nor, _, d = t.find_nearest(q)
        f = d if (q - hit).dot(nor) >= 0 else -d
        tudo[reg] = min(tudo.get(reg, 1e9), f)
        if e_pele:
            pele[reg] = min(pele.get(reg, 1e9), f)
    ordem = ["palma"] + [f"{d}{k}" for d in ("Thumb", "Index", "Middle", "Ring", "Pinky") for k in (1, 2, 3)]
    return {"folgas_mm": {k: round(tudo[k] * 1000, 1) for k in ordem if k in tudo},
            "folgas_pele_mm": {k: round(pele[k] * 1000, 1) for k in ordem if k in pele}}


def montar(m, ctx):
    """
    ctx: arm, pose, ponto_anel(a, dr, z), Z_CINTO, R_CORDA, CINTO_YC, t_quadril
    (BVH da saia + pontas da estola, descanso), saia (objeto), mao (cascas da mão
    direita), pasta (personagens/<slug>). Devolve {nome: objeto}.
    """
    arm, pose = ctx["arm"], ctx["pose"]
    ponto_anel, Z_C, R_C, YC = ctx["ponto_anel"], ctx["Z_CINTO"], ctx["R_CORDA"], ctx["CINTO_YC"]
    t_q = ctx["t_quadril"]
    pasta = pathlib.Path(ctx["pasta"])
    R = RELATORIO

    # ---------------- pose de apresentação: cajado, campainha, rosário, almas ----------------
    posar(arm, pose)
    bpy.context.view_layer.update()
    pb = arm.pose.bones[P + "RightHand"]
    eixo = (pb.matrix.to_3x3() @ Vector((0, 0, 1))).normalized()
    if eixo.z < 0:
        eixo = -eixo

    # pega ANCORADA no osso RightHand (render #13): ponto fixo no espaço do osso, então
    # mexer nos dedos não move o cajado. Ver PEGA_NO_OSSO e props.md, "Pega".
    punho = arm.matrix_world @ pb.matrix @ PEGA_NO_OSSO
    frente = Vector((0, -1, 0))
    frente = (frente - frente.dot(eixo) * eixo).normalized()
    lado_x = (-frente).cross(eixo).normalized()
    M_caj = matriz_eixos(lado_x, -frente, eixo, punho)
    # mão na pose (pele + cascas), guardada no referencial do cajado para medir as folgas
    # depois que a haste existir (folgas_pega)
    pontos_mao = _pontos_mao([o for o in [bpy.data.objects.get("corpo")] + list(ctx["mao"]) if o],
                             M_caj.inverted())
    r_pega = R_PEGA
    R["pega"] = {"punho": tuple(round(c, 4) for c in punho), "eixo": tuple(round(c, 4) for c in eixo),
                 "no_osso_RightHand": tuple(round(c, 4) for c in PEGA_NO_OSSO), "raio_pega": r_pega}
    Z_CRANIO_W = 1.908                     # centro do crânio do abade (design: ~1,91 m)
    z_base = (0.0 - punho.z) / eixo.z
    z_cr = (Z_CRANIO_W - punho.z) / eixo.z
    mt_rh = matriz_osso(arm, P + "RightHand")
    R["topo_h"] = M_caj @ Vector((0, 0, z_cr - 0.088))
    # campainha: suspensão à frente do queixo, longe o bastante da haste para o sino não tocá-la
    qx_l = queixo_cajado(z_cr)              # no referencial do cajado (Z = eixo da haste)
    qx = M_caj @ qx_l
    frente_h = Vector((frente.x, frente.y, 0)).normalized()
    precisa = 0.0465 + 0.023 + 0.006        # raio do sino + haste com arame + folga
    susp = M_caj @ (qx_l + Vector((0, -1, 0)) * max(0.0, precisa + qx_l.y) + Vector((0, 0, -0.004)))
    M_camp = matriz_eixos(frente_h.cross(Vector((0, 0, 1))) * -1, -frente_h, Vector((0, 0, 1)), susp)
    recuo_local = M_camp.inverted().to_3x3() @ (qx - susp)
    R["campainha_suspensao"] = tuple(round(c, 3) for c in susp)
    # rosário: referencial do punho esquerdo
    pe = arm.pose.bones[P + "LeftHand"]
    y_m = (pe.tail - pe.head).normalized()
    x_m = (pe.matrix.to_3x3() @ Vector((1, 0, 0)))
    x_m = (x_m - x_m.dot(y_m) * y_m).normalized()
    z_m = x_m.cross(y_m).normalized()
    centro_punho = pe.head + y_m * 0.018
    M_ros = matriz_eixos(x_m, y_m, z_m, centro_punho)
    baixo_ros = M_ros.inverted().to_3x3() @ Vector((0, 0, -1))
    mt_lh = matriz_osso(arm, P + "LeftHand")
    poses_almas = {"alma_ombro": (Vector((0.38, 0.15, 1.58)), matriz_osso(arm, P + "Spine2"), P + "Spine2")}
    pose_descanso(arm)
    bpy.context.view_layer.update()

    # ---------------- superfícies: folha de fora do pano, corda e pele (descanso) ----------------
    ob_de = lambda n: ctx.get(n) or bpy.data.objects.get(n)      # noqa: E731
    saia, esc_f, esc_c = ctx["saia"], ob_de("escapulario_frente"), ob_de("escapulario_costas")
    corda_ob, manga_ob, corpo_ob = ob_de("cinto_corda"), ob_de("habito_tronco"), ob_de("corpo")
    t_pano = bvh_fora(saia, esc_f)                # contra o que os props do quadril encostam
    t_apoio = bvh_fora(saia, esc_f, corda_ob)     # o mesmo, mais a corda e as pontas dela

    def radial(graus):
        a = math.radians(graus)
        return Vector((math.sin(a), -math.cos(a), 0))
    eixo_q = Vector((0, YC, 0))

    # ---------------- argolas do cinto (onde tudo pendura) ----------------
    # Posição em mm de arco sobre o cinto, do centro da frente (+ = esquerda dele).
    ARCO = {"tinteiro": -160, "cranio": -265, "livro_frente": 160, "livro_tras": 250}
    Z_CINTO_COURO, Z_ARGOLA = 0.958, 0.912
    t_saia = bvh_fora(saia)

    def raio_pano(graus, z, t=t_pano):
        d = radial(graus)
        hit = t.ray_cast(eixo_q + Vector((0, 0, z)) + d * 0.6, -d, 0.6)[0]
        return (hit - eixo_q).dot(d) if hit is not None else 0.0

    def argola_no_arco(mm):
        """Ponto do fundo da argola: anda `mm` sobre a face de fora do cinto."""
        passo, a, s = math.copysign(1.0, mm), 0.0, 0.0
        r_c = lambda g: max(raio_pano(g, z) for z in (0.935, Z_CINTO_COURO, 0.981)) + 0.005     # noqa: E731
        p = radial(0) * r_c(0)
        while s < abs(mm) / 1000 and abs(a) < 180:
            a += passo
            q = radial(a) * r_c(a)
            s += (q - p).length
            p = q
        r = max(raio_pano(a, 0.935) + 0.006, raio_pano(a, Z_ARGOLA) + 0.009)
        return eixo_q + Vector((0, 0, Z_ARGOLA)) + radial(a) * r, radial(a)
    ARG, provisorias = {}, {}
    dadas = {k.lower(): v for k, v in (ctx.get("ancoras_cinto") or {}).items()}
    dos_livro = sorted((k for k in dadas if "livro" in k or "corrente" in k),
                       key=lambda k: math.atan2(dadas[k]["pos"][0], -(dadas[k]["pos"][1] - YC)))
    for nome, mm in ARCO.items():
        if nome.startswith("livro"):
            chave = dos_livro[0 if nome == "livro_frente" else -1] if len(dos_livro) >= 2 else None
        else:
            chave = next((k for k in dadas if nome in k), None)
        if chave:
            p = Vector(dadas[chave]["pos"])
            if p.z > 0.922:                       # deram o centro ou a presilha: desce ao fundo da argola
                p.z = Z_ARGOLA
            n = Vector(dadas[chave]["normal"])
            ARG[nome] = (p, Vector((n.x, n.y, 0)).normalized())
        else:
            ARG[nome] = argola_no_arco(mm)
            a = math.atan2(ARG[nome][1].x, -ARG[nome][1].y)
            provisorias[nome] = (ponto_anel(a, 0.0, Z_C), *ARG[nome])
    graus = lambda n: math.degrees(math.atan2(n.x, -n.y))         # noqa: E731

    def por_fora(q, folga_min):
        """Empurra o ponto para fora do pano (na direção do eixo do quadril para fora)."""
        d = Vector((q.x, q.y - YC, 0))
        falta = raio_pano(graus(d), q.z) + folga_min - d.length
        return q + d.normalized() * max(0.0, falta)

    R["argolas"] = {k: (tuple(round(c, 3) for c in p), round(graus(n), 1)) for k, (p, n) in ARG.items()}
    R["argolas_origem"] = "provisórias (sem ctx['ancoras_cinto'])" if provisorias else "ctx['ancoras_cinto']"
    z_solto = Z_ARGOLA + 0.012                     # acima disto só há argola provisória

    # ---------------- lado esquerdo: corrente em V raso e livro ----------------
    p_f, p_t = ARG["livro_frente"][0], ARG["livro_tras"][0]
    n_l = (ARG["livro_frente"][1] + ARG["livro_tras"][1]).normalized()
    A_L = graus(n_l)
    Z_LIVRO = 0.885                                # argola do livro → centro do livro em z ≈ 0,735
    # encosta na saia com a tábua de trás; topo até 5° para dentro, porque a saia abre embaixo
    r_alto, r_baixo = (max(raio_pano(A_L + g, z) for g in (-14, -7, 0, 7, 14)) for z in (0.86, 0.62))
    TOMBO_L = -min(5.0, max(0.0, math.degrees(math.atan2(r_baixo - r_alto, 0.24))))
    GIRO_L = A_L
    rot_l = Matrix.Rotation(math.radians(GIRO_L), 4, "Z") @ Matrix.Rotation(math.radians(TOMBO_L), 4, "X")
    n_fora = rot_l.to_3x3() @ Vector((0, -1, 0))
    meio_a = (p_f + p_t) / 2
    argola = Vector((meio_a.x, meio_a.y, Z_LIVRO))
    pts_saia = [ob.matrix_world @ ob.data.vertices[i].co for ob in (saia, esc_f)
                for i in {i for p in _so_fora(ob) for i in p.vertices}]
    for _ in range(10):
        M_livro_c = Matrix.Translation(argola) @ rot_l @ Matrix.Translation(-ANCORA)
        inv = M_livro_c.inverted()
        menor = 1.0                                # da tábua de trás ao pano, nos dois sentidos
        for ix in range(-4, 5):
            for iz in range(-5, 6):
                q = M_livro_c @ Vector((ix / 4 * LW / 2, LT / 2, iz / 5 * LH / 2))
                hit, _, _, _ = t_pano.ray_cast(q + n_fora * 0.15, -n_fora, 0.5)
                if hit is not None:
                    menor = min(menor, (q - hit).dot(n_fora))
        for q in pts_saia:
            c = inv @ q
            if abs(c.x) < LW / 2 and abs(c.z) < LH / 2 and abs(c.y) < 0.12:
                menor = min(menor, LT / 2 * -1 + c.y)
        if abs(menor - 0.004) < 0.0004:
            break
        argola += n_l * (0.004 - menor) / max(0.5, n_fora.dot(n_l))
    M_livro_c = Matrix.Translation(argola) @ rot_l @ Matrix.Translation(-ANCORA)
    M_livro = Matrix.Translation(argola) @ rot_l
    baixo_livro = rot_l.inverted().to_3x3() @ Vector((0, 0, -1))
    centro_l = M_livro_c.translation
    no_livro = argola + Vector((0, 0, 0.0085 - ELO_r))
    lados_w = [[p.lerp(no_livro, i / 20) + Vector((0, 0, -0.004 * math.sin(math.pi * i / 20))) for i in range(21)]
               for p in (p_f, p_t)]
    # a corrente passa por cima das cristas das pregas (o elo tem 16 mm de meia largura)
    lados_w = [[por_fora(q, 0.012 + 0.006 * min(1.0, i / 5)) for i, q in enumerate(v)] for v in lados_w]
    # a ponta arrancada da estante: 2 elos a prumo na argola da frente, o último partido
    toco_w = []
    for i in range(9):
        toco_w.append(por_fora(p_f + Vector((0, 0, -0.002 - i / 8 * 2 * PASSO_ELO)), 0.012 + 0.006 * min(1.0, i / 3)))
    M_cor = Matrix.Translation(argola)
    R["livro"] = {"centro": tuple(round(c, 3) for c in centro_l), "giro_tombo_graus": (round(GIRO_L, 1), round(TOMBO_L, 1)),
                  "argola": tuple(round(c, 3) for c in argola), "argola_a_frente_do_cinto_mm": round(
                      1000 * (argola - meio_a).dot(n_l))}

    # ---------------- lado direito: tinteiro e crânio, cada um na sua argola ----------------
    p_tin, n_tin = ARG["tinteiro"]
    rot_t = Matrix.Rotation(math.radians(graus(n_tin)), 4, "Z")       # -Y local = para fora do corpo
    M_tin = Matrix.Translation(p_tin) @ rot_t
    frente_loc = rot_t.inverted().to_3x3() @ Vector((0, -1, 0))
    d_pena_w = Vector((-math.sin(math.radians(9)), -math.sin(math.radians(12)), 1.0)).normalized()
    d_pena = rot_t.inverted().to_3x3() @ d_pena_w
    INCLINA = (0.0, -0.004, -0.009, -0.012, -0.011, -0.007)    # o chifre se deita contra a saia
    fr = (frente_loc - frente_loc.dot(Vector((0, -1, 0))) * Vector((0, -1, 0))).normalized()
    boca_l = Vector((0, -0.010, 0.885 - p_tin.z))
    for _ in range(60):
        folga = 1.0
        for o, (f, dz), rr in zip(INCLINA, CURVA_CHIFRE, (0.0335,) + RAIOS_CHIFRE[1:]):
            c = boca_l + Vector((0, -o, dz)) + fr * f
            for k in range(12):
                a = 2 * math.pi * k / 12
                q = M_tin @ (c + Vector((math.cos(a), math.sin(a), 0)) * rr)
                d = Vector((q.x, q.y - YC, 0))
                folga = min(folga, d.length - raio_pano(graus(d), q.z))
        if folga >= 0.006:
            break
        boca_l.y -= max(0.0006, 0.006 - folga)
    orelha_l = boca_l + Vector((0, 0.0345, -0.010))
    # a tira passa por dentro da argola: sobe por trás, dobra no arame e desce até a orelha
    tira_l = [Vector((0, orelha_l.y + 0.004, orelha_l.z + 0.004)), Vector((0, 0.0045, -0.004)), Vector((0, 0.002, 0.0062)),
              Vector((0, -0.0035, 0.0052)), Vector((0, -0.0055, -0.006)),
              Vector((0, orelha_l.y - 0.003, orelha_l.z + 0.0062))]
    tira_l = [M_tin.inverted() @ por_fora(M_tin @ q, 0.0025) for q in tira_l]
    R["tinteiro"] = {"boca": tuple(round(c, 3) for c in M_tin @ boca_l), "folga_mm": round(folga * 1000, 1)}
    # crânio do peregrino: a prumo da argola, encostado na saia, face para fora e para a frente
    K, fora_c = ARG["cranio"][0].copy(), ARG["cranio"][1]
    A_c = math.radians(graus(fora_c))
    face = Matrix.Rotation(math.radians(45), 3, "Z") @ fora_c
    face = face if face.y < fora_c.y else Matrix.Rotation(math.radians(-45), 3, "Z") @ fora_c
    giro_w = (Vector((0, -1, 0)).rotation_difference(face).to_matrix() @ Matrix.Rotation(math.radians(8), 3, "X"))
    s_cp, Z_CP = 0.60, 0.760
    cr_tmp = cranio("_cp_tmp", m["osso"], s_cp, mandibula=False, alvo_tris=640)
    vs_cp = [v.co.copy() for v in cr_tmp.data.vertices]
    bpy.data.objects.remove(cr_tmp)

    def empurra_cp(base):                           # quanto sair para nenhum vértice tocar o pano
        e = -1.0
        for v in vs_cp:
            q = base + giro_w @ v
            h, _, _, _ = t_pano.ray_cast(q + fora_c * 0.4, -fora_c, 0.6)
            if h is not None:
                e = max(e, (h - q).dot(fora_c))
        return e
    # peso solto escorrega para o vale entre duas pregas: procura até 3 cm para cada lado da prumada
    lado_c = Vector((0, 0, 1)).cross(fora_c)
    opcoes = [(empurra_cp(b) + abs(d) * 0.3, b) for d in (0, 0.01, -0.01, 0.02, -0.02, 0.03, -0.03)
              for b in [Vector((K.x, K.y, Z_CP)) + lado_c * d]]
    _, base_cp = min(opcoes, key=lambda o: o[0])
    centro_cp = base_cp + fora_c * (empurra_cp(base_cp) + 0.003)
    rot_c = Matrix.Rotation(A_c, 4, "Z")
    M_cp = Matrix.Translation(K) @ rot_c
    M_cp_inv = M_cp.inverted()

    def caminho_cordao(no_l, alvo_l):
        """Laço curto no arame da argola e queda até o arreio, por fora do pano."""
        a, b = M_cp @ no_l, M_cp @ alvo_l
        out = [a - fora_c * 0.004 + Vector((0, 0, -0.006)), a + Vector((0, 0, 0.0065)), a + fora_c * 0.0055 + Vector((0, 0, -0.004))]
        for k in range(1, 5):
            q = (a + fora_c * 0.003).lerp(b, k / 4)
            hit, nor, _, _ = t_pano.find_nearest(q)
            if k < 4 and (q - hit).dot(nor) < 0.005:
                q = hit + nor * 0.005
            out.append(q)
        return [M_cp_inv @ por_fora(q, 0.0045) for q in out]
    R["cranio_cinto"] = {"centro": tuple(round(c, 3) for c in centro_cp), "afastado_da_argola_mm": round(1000 * (centro_cp - K).dot(fora_c))}

    # ---------------- rosário: raio da superfície do punho (pele + manga justa), no descanso ----------------
    M_ros_d = mt_lh.inverted() @ M_ros
    t_punho = bvh_fora(corpo_ob, manga_ob)
    centro_d = M_ros_d.translation
    eixo_y = (M_ros_d.to_3x3() @ Vector((0, 1, 0))).normalized()

    def raio_punho(dy, a):
        d = (M_ros_d.to_3x3() @ Vector((math.sin(a), 0, math.cos(a)))).normalized()
        o = centro_d + eixo_y * dy
        hit = t_punho.ray_cast(o + d * 0.075, -d, 0.075)[0]
        return (hit - o).length if hit is not None else 0.034

    # ---------------- construção (referencial de cada prop) ----------------
    objs = {}
    objs["cajado_haste"] = cajado(m, z_base=z_base, z_cranio=z_cr, r_pega=r_pega)[0]
    R["pega"].update(folgas_pega(pontos_mao, objs["cajado_haste"]))
    objs["campainha"] = campainha(m, recuo=recuo_local)[0]
    objs["livro_capa"] = livro(m, baixo=baixo_livro)[0]

    objs["corrente"] = corrente(m, [[p - argola for p in v] for v in lados_w], [p - argola for p in toco_w])[0]
    objs["tinteiro_chifre"] = tinteiro(m, boca=boca_l, frente=frente_loc, dir_pena=d_pena, tira=tira_l,
                                       inclina=INCLINA)[0]
    objs["cranio_cinto"] = cranio_cinto(m, centro=M_cp_inv @ centro_cp, giro=rot_c.inverted().to_3x3() @ giro_w,
                                        cordao=caminho_cordao, escala=s_cp)[0]
    if provisorias:
        for nome, alvo, mt in (("tinteiro", "tinteiro_chifre", M_tin), ("cranio", "cranio_cinto", M_cp),
                               ("livro_frente", "corrente", M_cor), ("livro_tras", "corrente", M_cor)):
            extra = [transformar(o, mt.inverted()) for o in argola_provisoria(m, *provisorias[nome])]
            objs[alvo] = juntar([objs[alvo]] + extra, alvo)
    _no, _alvo = R.pop("cranio_cinto_cordao_local")
    R["cranio_cinto"]["cordao"] = {"queda": round(_no.z - _alvo.z, 3), "angulo_da_vertical": round(
        math.degrees(math.atan2((_no - _alvo).xy.length, _no.z - _alvo.z)), 1)}
    objs["rosario"] = rosario(m, baixo=baixo_ros, raio=raio_punho)[0]
    fio_d = [M_ros_d @ p for p in R.pop("_rosario_fio")]
    for nome in ALMAS:
        objs[nome] = alma(m, nome)[0]
    # relicário do escapulário: âncoras do Modelador → superfície do pano de agora
    anc = ctx.get("ancoras_escapulario") or json.loads((pasta / "pano" / "ancoras_props.json").read_text(encoding="utf-8"))
    vert = [a["co"] for a in anc["escapulario_coluna"] if a["tipo"] == "vertebra"]
    t_costas, t_frente = bvh_fora(esc_c), bvh_fora(esc_f)
    ossos_col, pecas_col = coluna(m, t_costas, max(c[2] for c in vert), min(c[2] for c in vert),
                                  min(c[2] for c in vert) - 0.076)
    pontos_fr = []
    for i, a in enumerate(sorted(anc["escapulario_franja"], key=lambda a: a["co"][0])):
        x, zb = a["co"][0], a["co"][2]
        while _raio_no_pano(t_frente, (x, -0.2, zb - 0.002), (0, 1, 0))[0] is not None:
            zb -= 0.002                            # acha a beirada de verdade neste x
        ent, nor = _raio_no_pano(t_frente, (x, -0.2, zb + 0.013), (0, 1, 0))
        bei, _ = _raio_no_pano(t_frente, (x, -0.2, zb + 0.0005), (0, 1, 0))
        y = min(ent.y, bei.y) - 0.0022
        for dz in (0.02, 0.04, 0.06):              # a falange inteira por fora da saia
            for dx in (-0.007, 0, 0.007):
                h, _ = _raio_no_pano(t_pano, (x + dx, -0.2, zb - dz), (0, 1, 0))
                if h is not None:
                    y = min(y, h.y - 0.0065 - 0.004)
        topo = Vector((x, y, zb - 0.015 - 0.004 * (i % 2)))
        pontos_fr.append((ent + Vector((0, -0.001, 0)), Vector((x, min(y, bei.y - 0.002), zb - 0.001)), topo,
                          math.radians((12, -20, 8, 25, -10)[i % 5])))
    ossos_fr = franja(m, pontos_fr)
    # pesos: cada vértice da coluna com os do ponto do pano embaixo dele (a base acompanha a
    # dobra em qualquer pose); cada falange inteira com os da beirada onde o cordão nasce
    for o in ossos_col:
        for ob in o["objs"]:
            marcar_pesos(ob, lambda co, n=o["normal"]: r_pano(
                ("escapulario_costas",), _raio_no_pano(t_costas, co, -n, 0.06)[0] or co))
    for (ent, bei, topo, _), par in zip(pontos_fr, ossos_fr):
        for ob in par:
            marcar_pesos(ob, lambda co, c=r_pano(("escapulario_frente",), bei): c)
    R["coluna"] = _medir_coluna(ossos_col, t_costas)
    R["franja_folga_saia_mm"] = [round(1000 * min((v.co - t_pano.find_nearest(v.co)[0]).length for v in par[0].data.vertices), 1)
                                 for par in ossos_fr]
    objs["escapulario_coluna"] = juntar(pecas_col, "escapulario_coluna")
    objs["escapulario_franja"] = juntar([o for par in ossos_fr for o in par], "escapulario_franja")

    # ---------------- UV com a mesma densidade em todos ----------------
    igualar_texel(list(objs.values()), objs["cajado_haste"])

    # ---------------- .glb avulsos (origem na pega / fixação) ----------------
    avulsos = {"cajado": ["cajado_haste", "campainha"], "campainha": ["campainha"],
               "livro": ["livro_capa"], "corrente": ["corrente"], "tinteiro": ["tinteiro_chifre"],
               "cranio_cinto": ["cranio_cinto"], "rosario": ["rosario"],
               "ossos_escapulario": ["escapulario_coluna", "escapulario_franja"],
               "almas": list(ALMAS)}
    # o cajado avulso leva a campainha pendurada no lugar dela
    M_camp_no_caj = M_caj.inverted() @ M_camp
    _t = BVHTree.FromObject(objs["cajado_haste"], bpy.context.evaluated_depsgraph_get(), deform=False)
    R["_folga_sino"] = round(min(_t.find_nearest(M_camp_no_caj @ v.co)[3] for v in objs["campainha"].data.vertices
                                 if v.co.z < -0.075), 4)
    transformar(objs["campainha"], M_camp_no_caj)
    exportar_avulso([objs[n] for n in avulsos["cajado"]], pasta / "props" / "cajado.glb")
    transformar(objs["campainha"], M_camp_no_caj.inverted())
    for i, n in enumerate(ALMAS):            # no almas.glb ficam lado a lado, 15 cm entre si
        transformar(objs[n], Matrix.Translation((0.15 * i, 0, 0)))
    for nome, lista in avulsos.items():
        if nome != "cajado":
            exportar_avulso([objs[n] for n in lista], pasta / "props" / f"{nome}.glb")
    for i, n in enumerate(ALMAS):
        transformar(objs[n], Matrix.Translation((-0.15 * i, 0, 0)))

    # ---------------- prender nos ossos (descanso) ----------------
    posicionar([objs["cajado_haste"]], arm, P + "RightHand", mt_rh.inverted() @ M_caj)
    posicionar([objs["campainha"]], arm, P + "RightHand", mt_rh.inverted() @ M_camp)
    posicionar([objs["rosario"]], arm, P + "LeftHand", mt_lh.inverted() @ M_ros)
    for nome, (pos, mt, osso) in poses_almas.items():
        posicionar([objs[nome]], arm, osso, mt.inverted() @ Matrix.Translation(pos))
    # mesmo referencial do osso sec_rosario_1 (animacao.criar_ossos): Y desce pelo fio, X é a frente
    y_f = (fio_d[1] - fio_d[0]).normalized()
    z_f = Vector((1, 0, 0)).cross(y_f).normalized()
    x_f = y_f.cross(z_f)
    base_alma = fio_d[0] + x_f * ALMA_CHAMADA["frente"] - y_f * ALMA_CHAMADA["acima"]
    posicionar([objs["alma_chamada"]], arm, P + "LeftHand", matriz_eixos(x_f, (-y_f).cross(x_f), -y_f, base_alma))
    R["alma_chamada_descanso"] = tuple(round(c, 3) for c in base_alma)
    posicionar([objs["alma_chao"]], arm, P + "Hips", Matrix.Translation((0.30, -0.45, 0.17)))
    posicionar([objs["livro_capa"]], arm, P + "Hips", M_livro)
    posicionar([objs["corrente"]], arm, P + "Hips", M_cor)
    posicionar([objs["tinteiro_chifre"]], arm, P + "Hips", M_tin)
    posicionar([objs["cranio_cinto"]], arm, P + "Hips", M_cp)
    for n in ("escapulario_coluna", "escapulario_franja"):      # já nascem no lugar
        posicionar([objs[n]], arm, P + "Spine", Matrix())

    # ---------------- pesos: cada peça segue a superfície onde assenta ----------------
    H, LH_ = P + "Hips", P + "LeftHand"
    fita_z1 = (M_livro @ (Vector((0.050, 0.006, -LH / 2 - 0.004)) - ANCORA))
    fita_p2 = fita_z1 + Vector((0, 0, -0.19)) + n_fora * 0.010
    topo_v = (ARG["livro_frente"][0] + ARG["livro_tras"][0]) / 2
    meio_q = topo_v.lerp(argola, 0.5)
    SEC.clear()
    SEC.update(CORRENTE=[tuple(topo_v), tuple(meio_q), tuple(argola)], LIVRO_CENTRO=tuple(centro_l),
               FITA=[tuple(fita_z1), tuple(fita_p2)], CRANIO=[tuple(K), tuple(centro_cp)],
               ROSARIO=[tuple(fio_d[0]), tuple(fio_d[1])])
    hips = ("osso", H)
    # livro: encostado na saia, anda com ela no ponto de apoio; a mola entra só com MOLA_LIVRO,
    # para balançar sem se afastar do corpo
    MOLA_LIVRO = 0.30
    r_apoio = r_pano(("habito_saia",), t_saia.find_nearest(M_livro_c @ Vector((0, LT / 2, -LH / 4)))[0])
    # corrente: o elo da argola do cinto divide o movimento, o do livro vai com o livro; toco no quadril
    def r_elo(c, pts):
        if min((c - w).length for w in toco_w) < 0.008 or c.z > z_solto:
            return hips
        u = min((c - argola).length / max(1e-6, (v[0] - argola).length) for v in lados_w if (c - v[0]).length < 0.2)
        if u > 0.5:
            return ("mola", H, ((H, 0.5), ("sec_corrente_1", 0.5)))
        return ("mistura", r_apoio, ("mola", H, (("sec_corrente_2", 1.0),)), MOLA_LIVRO)
    marcar_ilhas(objs["corrente"], r_elo)
    vermelhos = {i for p in objs["livro_capa"].data.polygons
                 if objs["livro_capa"].data.materials[p.material_index].name == "vermelho_rubrica" for i in p.vertices}
    co_fita = {tuple(round(c, 6) for c in objs["livro_capa"].data.vertices[i].co) for i in vermelhos}

    def r_livro(co):
        if tuple(round(c, 6) for c in co) in co_fita:
            w = round(min(1.0, max(0.0, (fita_z1.z + 0.004 - co.z) / 0.04)), 2)
            return ("mistura", r_apoio, ("mola", H, (("sec_livro", 1 - w), ("sec_fita_1", w))), MOLA_LIVRO)
        return ("mistura", r_apoio, ("mola", H, (("sec_livro", 1.0),)), MOLA_LIVRO)
    marcar_pesos(objs["livro_capa"], r_livro)
    # tinteiro e crânio: andam com a saia no ponto em que encostam; a tira e o cordão fazem a
    # passagem da argola (cinto, 100% Hips) até eles; a argola provisória fica no cinto
    def r_pendente(raiz_z, base_z, ponto):
        r_b = r_pano(("habito_saia",), t_saia.find_nearest(ponto)[0])
        return lambda z: ("mistura", hips, r_b, round(min(1.0, max(0.0, (raiz_z - z) / (raiz_z - base_z))), 1))
    z_a = ARG["tinteiro"][0].z
    f_t = r_pendente(z_a - 0.004, (M_tin @ boca_l).z - 0.004, M_tin @ (boca_l + fr * 0.030 + Vector((0, 0, -0.105))))
    ob_t = objs["tinteiro_chifre"]
    at = ob_t.data.attributes.new("peso_id", "INT", "POINT")
    for ilha in ilhas(ob_t):
        zs = [ob_t.data.vertices[i].co.z for i in ilha]
        tira_ou_argola = max(zs) < Z_C + 0.03 and min(zs) > (M_tin @ orelha_l).z - 0.001 and max(zs) > z_a
        pena = max(zs) > z_a + 0.05 and min(zs) < z_a - 0.02 or max(zs) > Z_C + 0.03
        for i, z in zip(ilha, zs):
            at.data[i].value = _receita(f_t(z) if tira_ou_argola and not pena else f_t(-1.0))
    f_c = r_pendente(K.z - 0.004, centro_cp.z + 0.062, centro_cp)
    ob_c = objs["cranio_cinto"]
    at = ob_c.data.attributes.new("peso_id", "INT", "POINT")
    for ilha in ilhas(ob_c):
        zs = [ob_c.data.vertices[i].co.z for i in ilha]
        for i, z in zip(ilha, zs):
            at.data[i].value = _receita(f_c(z) if max(zs) > centro_cp.z + 0.068 else f_c(-1.0))
    # rosário: cada conta das voltas com a pele embaixo dela; o fio na mola
    topo_f, fim_f = fio_d
    eixo_f = (fim_f - topo_f)
    comp_f = eixo_f.length
    eixo_f = eixo_f / comp_f

    def r_conta(c, pts):
        t = (c - topo_f).dot(eixo_f)
        rad = ((c - topo_f) - eixo_f * t).length
        if t > 0.004 and rad < 0.016:
            return None
        return r_pano(("corpo",), c)
    ob_r = objs["rosario"]
    at_r = ob_r.data.attributes.get("peso_id") or ob_r.data.attributes.new("peso_id", "INT", "POINT")
    for ilha in ilhas(ob_r):
        pts = [ob_r.data.vertices[i].co for i in ilha]
        c = sum(pts, Vector()) / len(pts)
        rr = r_conta(c, pts)
        for i, p in zip(ilha, pts):
            if rr is not None:
                at_r.data[i].value = _receita(rr)
            else:
                t = (p if len(ilha) > 24 and len(ilha) < 40 and (max((q - c).length for q in pts) > 0.05) else c)
                w = round(min(1.0, max(0.0, ((t - topo_f).dot(eixo_f)) / 0.035)), 2)
                at_r.data[i].value = _receita(("mola", LH_, ((LH_, 1 - w), ("sec_rosario_1", w))))
    fonte = _Fonte()
    for n in ("corrente", "livro_capa", "tinteiro_chifre", "cranio_cinto", "rosario", "escapulario_coluna",
              "escapulario_franja"):
        _gravar_receitas(objs[n], fonte, False)

    def folga_radial(ob):
        """Menor distância (mm, + = por fora) dos vértices ao pano, medida do eixo do quadril para fora."""
        pior = 1.0
        for v in ob.data.vertices:
            d = Vector((v.co.x, v.co.y - YC, 0))
            pior = min(pior, d.length - raio_pano(graus(d), v.co.z))
        return round(pior * 1000, 1)

    def folga_mm(ob, t):
        pior = 1.0
        for v in ob.data.vertices:
            hit, nor, _, d = t.find_nearest(v.co, 0.05)
            if hit is not None:
                pior = min(pior, d if (v.co - hit).dot(nor) >= 0 else -d)
        return round(pior * 1000, 1)
    t_livro = bvh_fora(objs["livro_capa"])
    R["folgas_mm"] = {
        "sino_x_cajado": round(R.pop("_folga_sino") * 1000, 1),
        "fio_rosario_x_alma_chamada": round(folga_entre(objs["rosario"], objs["alma_chamada"]) * 1000, 1),
        "tinteiro_x_cranio_cinto": round(folga_entre(objs["tinteiro_chifre"], objs["cranio_cinto"]) * 1000, 1),
        "livro_x_saia": round(menor * 1000, 1),
        "corrente_x_livro": folga_mm(objs["corrente"], t_livro),
        "tinteiro_x_corda": (round(folga_entre(objs["tinteiro_chifre"], corda_ob) * 1000, 1) if corda_ob else None),
        "tinteiro_x_pano": folga_radial(objs["tinteiro_chifre"]),
        "cranio_cinto_x_pano": folga_radial(objs["cranio_cinto"]),
    }
    if not ctx.get("ossos_escapulario"):
        # modelo.py sem o gancho 2 (props.md): a coluna e a franja viajam na malha do tinteiro,
        # que o Animador não repesa, para o modelo continuar saindo inteiro
        print("[props] AVISO: modelo.py sem o gancho 'ossos_escapulario'; coluna e franja juntas ao tinteiro")
        objs["tinteiro_chifre"] = juntar([objs["tinteiro_chifre"], objs.pop("escapulario_coluna"),
                                          objs.pop("escapulario_franja")], "tinteiro_chifre")
    R["texel_px_m_1024"] = round(TEXEL["uv_por_m"] * 1024)
    R["texel_por_prop_px_m"] = {n: round(densidade(o) * 1024) for n, o in objs.items()}
    R["uv_limites"] = {n: [round(min(d.uv[i] for d in o.data.uv_layers.active.data), 3) for i in (0, 1)]
                       + [round(max(d.uv[i] for d in o.data.uv_layers.active.data), 3) for i in (0, 1)]
                       for n, o in objs.items()}
    R["tris"] = {n: tris(o) for n, o in objs.items()}
    R["tris_total"] = sum(R["tris"].values())
    return objs
