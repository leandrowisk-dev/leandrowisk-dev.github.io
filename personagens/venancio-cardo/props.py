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
nova). O que pende e vai ganhar cadeia de ossos (campainha, corrente) fica em
malha própria para o Animador pesar sem separar faces.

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
import math
import pathlib
import random

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from humano import prender, posar, pose_descanso

P = "mixamorig:"
TEXEL = {"uv_por_m": None}      # preenchido por igualar_texel()
RELATORIO = {}                  # posições e medidas finais (impressas pelo modelo.py)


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
# Crânio (relíquia de osso limpo) e chama (alma)
# ==========================================================================

def cranio(nome, material, escala=1.0, mandibula=True, alvo_tris=1500):
    """
    Crânio humano com a face para -Y e a origem no centro da abóbada (~0,20 m de
    altura com mandíbula na escala 1). Formas unidas por remesh de voxel; órbitas,
    nariz e têmporas cavados por booleano; dentes em blocos; mandíbula 8 mm abaixo
    (boca entreaberta). UV Smart em metros.
    """
    s = escala

    def E(n, c, r):
        return esfera(n, tuple(x * s for x in c), tuple(x * s for x in r), material, 20, 12)
    partes = [
        E("abobada", (0, 0.012, 0.030), (0.066, 0.086, 0.072)),
        E("testa", (0, -0.040, 0.020), (0.058, 0.040, 0.050)),
        E("arcada", (0, -0.060, 0.004), (0.060, 0.020, 0.014)),
        E("face", (0, -0.050, -0.028), (0.040, 0.034, 0.034)),
        E("zigoma_e", (0.046, -0.040, -0.014), (0.020, 0.028, 0.016)),
        E("zigoma_d", (-0.046, -0.040, -0.014), (0.020, 0.028, 0.016)),
        E("arco_e", (0.058, -0.005, -0.012), (0.010, 0.035, 0.010)),
        E("arco_d", (-0.058, -0.005, -0.012), (0.010, 0.035, 0.010)),
        E("maxila", (0, -0.058, -0.050), (0.031, 0.024, 0.017)),
        E("occipital", (0, 0.060, -0.015), (0.048, 0.034, 0.030)),
        E("mastoide_e", (0.050, 0.020, -0.035), (0.012, 0.014, 0.018)),
        E("mastoide_d", (-0.050, 0.020, -0.035), (0.012, 0.014, 0.018)),
    ]
    ob = juntar(partes, nome)
    md = ob.modifiers.new("r", "REMESH")
    md.mode = "VOXEL"
    md.voxel_size = 0.0042 * s
    _aplicar_mods(ob)
    furos = [E("orb_e", (0.029, -0.083, -0.004), (0.021, 0.027, 0.019)),
             E("orb_d", (-0.029, -0.083, -0.004), (0.021, 0.027, 0.019)),
             E("nariz", (0, -0.088, -0.032), (0.011, 0.026, 0.017)),
             E("temp_e", (0.083, -0.010, 0.000), (0.022, 0.030, 0.022)),
             E("temp_d", (-0.083, -0.010, 0.000), (0.022, 0.030, 0.022))]
    for f in furos:
        md = ob.modifiers.new("b", "BOOLEAN")
        md.operation = "DIFFERENCE"
        md.object = f
        md.solver = "EXACT"
        _aplicar_mods(ob)
        bpy.data.objects.remove(f)
    md = ob.modifiers.new("d", "DECIMATE")
    md.ratio = min(1.0, alvo_tris / max(1, tris(ob)))
    _aplicar_mods(ob)
    pecas = [ob]
    for k in range(8):          # dentes de cima, gastos, em arco
        a = math.radians(-52 + 104 * k / 7)
        c = Vector((0.026 * math.sin(a), -0.044 - 0.026 * math.cos(a), -0.066)) * s
        d = caixa("dente", (0, 0, 0), (0.0068 * s, 0.007 * s, 0.012 * s), material)
        pecas.append(transformar(d, Matrix.Translation(c) @ Matrix.Rotation(a, 4, "Z")))
    if mandibula:
        pts = []
        for k in range(13):
            u = -1 + 2 * k / 12
            a = u * math.pi / 2
            pts.append(Vector((0.046 * math.sin(a), -0.064 * math.cos(a) + 0.004, -0.084 + 0.008 * abs(u) ** 3)))
        ramo = [Vector((0.050, 0.010, -0.058)), Vector((0.052, 0.016, -0.036))]
        cam = [Vector((-p.x, p.y, p.z)) for p in reversed(ramo)] + pts + ramo
        mand = varrer("mand", [p * s for p in cam], circulo(8, 0, 1.0, 1.8), material, escala=0.0085 * s)
        pecas.append(transformar(mand, Matrix.Translation((0, 0, -0.008 * s))))
        for k in range(8):
            a = math.radians(-50 + 100 * k / 7)
            c = Vector((0.025 * math.sin(a), -0.043 - 0.025 * math.cos(a), -0.075 - 0.008)) * s
            d = caixa("dente", (0, 0, 0), (0.0065 * s, 0.0065 * s, 0.010 * s), material)
            pecas.append(transformar(d, Matrix.Translation(c) @ Matrix.Rotation(a, 4, "Z")))
    for o in pecas:
        if not o.data.uv_layers:
            uv_smart(o, 45 if o is pecas[0] else 66)     # ângulo menor: ilhas sem dobra no osso
    ob = juntar(pecas, nome)
    return ob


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
    cr = transformar(cranio("cranio_abade", osso, 1.0, True, alvo_tris=1450), M_CR)
    cr = acabar(cr, 70, wn=False)
    orbs = [transformar(esfera("orb", (s * 0.029, -0.063, -0.004), (0.0125, 0.007, 0.0115), luz, 10, 6), M_CR)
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
        loc = [(s * 0.051, 0.012, -0.050 - 0.008), (s * 0.058, 0.004, -0.030), (s * 0.060, -0.004, -0.013)]
        arames.append(tubo("arame_m", [M_CR @ Vector(p) for p in loc], 0.0011, ferro, lados=4))
    arames = [acabar(o, 80, wn=False) for o in arames]
    ob = juntar([haste, pont] + cravos + [cr] + orbs + amarras + arames, "cajado_haste")
    ob["pecas"] = "cajado_haste, cajado_ponteira, cajado_amarras (+arame), cranio_abade, cranio_abade_orbitas"
    RELATORIO["cajado_local"] = {"z_base": z_base, "z_cranio": z_cranio, "r_pega": r_pega}
    return [ob]


def queixo_cajado(z_cranio=0.752):
    """Ponto sob o queixo (mandíbula) no referencial do cajado."""
    M_CR = Matrix.Translation((0, -0.005, z_cranio)) @ Matrix.Rotation(math.radians(10), 4, "X")
    return M_CR @ Vector((0, -0.060, -0.084 - 0.008 - 0.012))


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
ANCORA = Vector((-LW / 2 + 0.035, -LT / 2 + EC / 2, LH / 2 + 0.010))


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
    # argola da corrente (no topo da tábua da frente, junto à lombada) + grampo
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


def _elos_na_curva(curva, R, r, material, partido_no_fim=False):
    compr = sum((curva[i + 1] - curva[i]).length for i in range(len(curva) - 1))
    passo_nom = 2 * R * 1.35 - 2.3 * r
    n = max(2, round(compr / passo_nom))
    passo = compr / n
    al = (passo + 2.3 * r) / (2 * R)
    elos, acum, alvo_s = [], 0.0, passo / 2
    for j in range(len(curva) - 1):
        seg = (curva[j + 1] - curva[j]).length
        while acum + seg >= alvo_s and len(elos) < n:
            u = (alvo_s - acum) / seg
            p = curva[j].lerp(curva[j + 1], u)
            t = (curva[j + 1] - curva[j]).normalized()
            b = t.cross(Vector((0, 0, 1)))
            b = b.normalized() if b.length > 1e-4 else Vector((1, 0, 0))
            if len(elos) % 2:
                b = t.cross(b).normalized()
            ax = t.cross(b).normalized()
            el = toro("elo", R, r, material, seg=10, lados=4, alongar=al)
            if partido_no_fim and len(elos) == n - 1:       # o elo partido: abre um vão
                bm = bmesh.new()
                bm.from_mesh(el.data)
                bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x > R * al * 0.55 and v.co.y > -0.002],
                                 context="VERTS")
                bm.to_mesh(el.data)
                bm.free()
            transformar(el, matriz_eixos(t, b, ax, p))
            elos.append(el)
            alvo_s += passo
        acum += seg
    return elos


def corrente(m, fim=Vector((0.10, 0.05, -0.06)), meio=None, toco=None):
    """
    Corrente de biblioteca (ferro), da origem (no cinto) até `fim` (a argola do
    livro), em arco caído por `meio` (ponto de controle de uma Bézier quadrática).
    `toco`: [(p0, p1)] trechos curtos pendurados (o pedaço arrancado da estante,
    terminando no elo partido). Tudo no referencial da corrente.
    """
    ferro = m["ferro"]
    p0, p2 = Vector((0, 0, 0)), Vector(fim)
    p1 = Vector(meio) if meio is not None else (p0 + p2) / 2 + Vector((0, 0, -0.06))
    curva = [p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t for t in [i / 120 for i in range(121)]]
    elos = _elos_na_curva(curva, 0.0125, 0.0036, ferro)
    if toco:
        a, b = Vector(toco[0]), Vector(toco[1])
        elos += _elos_na_curva([a.lerp(b, i / 20) for i in range(21)], 0.0125, 0.0036, ferro, partido_no_fim=True)
    elos = [acabar(e, 80, False) for e in elos]
    ob = juntar(elos, "corrente")
    RELATORIO["corrente_elos"] = len(elos)
    return [ob]


# ==========================================================================
# 5. Tinteiro de chifre + luz + pena (Hips)
# ==========================================================================
# Chifre de boi de ~15 cm com a boca para cima (Ø ~6,2 cm), aro de ferro com
# orelha, tira de couro dobrada por cima do cinto. Pena de ganso de ~22 cm.
# Referencial: origem no topo do cinto (onde a tira dobra), -Y = para fora do
# corpo, +Z para cima.

def tinteiro(m, boca=Vector((0, -0.034, -0.050)), frente=Vector((0, -1, 0)), dir_pena=Vector((0, 0, 1)),
             tira=None):
    frente_mundo = Vector(frente).normalized()
    """`boca`: centro da boca; `frente`: para onde a ponta curva (além de para fora);
    `dir_pena`: direção da pena; `tira`: pontos da tira de couro (do cinto à orelha do aro)."""
    chifre_m, couro = mat(m, "tinta_preta__chifre"), mat(m, "tinta_preta__couro")
    ferro, luz, pena_m = m["ferro"], m["espectral"], mat(m, "osso__pena")
    boca = Vector(boca)
    fora = Vector((0, -1, 0))
    frente = Vector(frente)
    frente = (frente - frente.dot(fora) * fora)
    frente = frente.normalized() if frente.length > 1e-4 else Vector((1, 0, 0))
    ctrl = [(0, 0, 0), (0.003, 0.002, -0.035), (0.008, 0.008, -0.075), (0.014, 0.020, -0.105),
            (0.018, 0.038, -0.118), (0.020, 0.055, -0.112)]
    cam = suavizar_caminho([boca + fora * o + frente * f + Vector((0, 0, dz)) for o, f, dz in ctrl], 2)
    rs_c = [0.031, 0.028, 0.022, 0.016, 0.010, 0.0035]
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
    cr = cranio("cranio_cinto", osso, s, mandibula=False, alvo_tris=620)
    M = Matrix.Translation(centro) @ giro.to_4x4()
    transformar(cr, M)
    cr = acabar(cr, 70, wn=False)
    t = BVHTree.FromObject(cr, bpy.context.evaluated_depsgraph_get())
    pecas = [cr]

    def no_osso(loc, off=0.0026):
        p = M @ (Vector(loc) * s)
        hit, nor, _, _ = t.find_nearest(p)
        return (hit + nor * off, nor) if hit is not None else (p, Vector((0, 0, 1)))
    # volta do arreio: acima das órbitas, abaixo da calota
    anel = [no_osso((0.074 * math.sin(a), 0.006 + 0.094 * -math.cos(a), 0.032 + 0.010 * math.cos(a)))
            for a in [2 * math.pi * k / 14 for k in range(14)]]
    pecas.append(tubo("arreio", [p for p, _ in anel], 0.0022, corda, lados=4, fechado=True, tampas=False))
    arco = [no_osso((0.0, 0.006 + 0.094 * -math.cos(a), 0.032 + 0.072 * math.sin(a)))
            for a in [math.pi * k / 8 for k in range(1, 8)]]
    pecas.append(tubo("arreio_s", [anel[0][0]] + [p for p, _ in arco] + [anel[7][0]], 0.0022, corda, lados=4))
    no = Vector((0, 0, 0))
    z_c = (M @ Vector((0, 0, 0))).z
    alvo = min([p for p, _ in anel + arco if p.z > z_c], key=lambda q: (q - no).xy.length)   # o mais a prumo
    caminho = cordao(no, alvo) if cordao else [no, alvo]
    pecas.append(tubo("cordao", suavizar_caminho(caminho, 2), 0.0033, corda, lados=5))
    pecas.append(esfera("no", no, (0.008, 0.007, 0.007), corda, 6, 4))
    RELATORIO["cranio_cinto_cordao_local"] = (no, alvo)
    pecas = [pecas[0]] + [acabar(o, 80, False) for o in pecas[1:]]
    ob = juntar(pecas, "cranio_cinto")
    ob["pecas"] = "cranio_cinto (+cordão e arreio)"
    return [ob]


# ==========================================================================
# 7. Rosário de ossos (LeftHand)
# ==========================================================================
# Duas voltas de contas (Ø ~1,2 cm; contas redondas e falanges) em volta do punho
# e um fio de ~0,28 m caindo pela gravidade, com vértebras e uma falange maior
# no fim. Referencial: origem no centro do punho, Y ao longo da mão (para os
# dedos), X = lado da palma, Z = X × Y. `baixo` é a gravidade nesse referencial.

def rosario(m, baixo=Vector((0, 0, -1)), comprimento=0.28):
    osso = m["osso"]
    pecas = []
    X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
    voltas = []
    for volta, (dy, ra, rb) in enumerate(((0.0, 0.047, 0.032), (0.014, 0.050, 0.035))):
        n_c = 16
        pts = []
        for k in range(n_c):
            a = 2 * math.pi * (k + 0.5 * volta) / n_c
            p = Y * (dy + 0.006 * math.sin(a)) + Z * ra * math.cos(a) + X * rb * math.sin(a)
            tg = (Z * -ra * math.sin(a) + X * rb * math.cos(a)).normalized()
            pts.append((p, tg))
            if k % 3 == 2:
                pecas.append(tubo("fal", [p - tg * 0.0075, p - tg * 0.006, p - tg * 0.002, p + tg * 0.002, p + tg * 0.006,
                                          p + tg * 0.0075], [0.0026, 0.0042, 0.0031, 0.0031, 0.0042, 0.0026], osso, lados=5))
            else:
                pecas.append(esfera("conta", p, 0.0058, osso, 6, 4))
        voltas.append(pts)
    baixo = Vector(baixo).normalized()
    inicio, _ = max(voltas[1], key=lambda q: q[0].dot(baixo))
    inicio = inicio + baixo * 0.006
    lateral = baixo.cross(Y).normalized()
    fio = [inicio + baixo * (comprimento * u) + lateral * (0.010 * math.sin(math.pi * u)) + Y * (0.006 * math.sin(2 * math.pi * u))
           for u in [i / 19 for i in range(20)]]
    pecas.append(tubo("fio", fio, 0.0012, osso, lados=3))
    for i, p in enumerate(fio[1:-1]):
        d = (fio[i + 2] - fio[i]).normalized()
        if i % 3 == 1:
            pecas.append(tubo("vert", [p - d * 0.0045, p + d * 0.0045], 0.0064, osso, lados=6))
        else:
            pecas.append(esfera("conta", p, 0.0055, osso, 6, 4))
    fim = fio[-1]
    pecas.append(tubo("fal_fim", [fim, fim + baixo * 0.006, fim + baixo * 0.016, fim + baixo * 0.034, fim + baixo * 0.044,
                                  fim + baixo * 0.049], [0.004, 0.0075, 0.0052, 0.0052, 0.0072, 0.004], osso, lados=6))
    pecas = [acabar(o, 80, False) for o in pecas]
    ob = juntar(pecas, "rosario")
    RELATORIO["rosario_fio_m"] = comprimento
    return [ob]


# ==========================================================================
# 8. Almas (chamas emissivas)
# ==========================================================================
ALMAS = {   # nome: (altura, seed, eixo, rastro, línguas)
    "alma_chamada": (0.14, 1, (0, 0, 1), 0.08, 2),
    "alma_ombro": (0.09, 2, (0.25, 0.1, 1), 0.06, 2),
    "alma_cranio": (0.07, 3, (-0.2, 0, 1), 0.05, 1),
    "alma_chao": (0.10, 4, (0, 0, 1), 0.06, 2),
    "alma_baixa": (0.08, 5, (0, 0, 1), 0.05, 2),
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
    palma = pe.head + y_m * 0.06 + x_m * 0.02
    pos_chamada = palma + Vector((0, -0.02, -0.27)) + Vector((y_m.x, y_m.y, 0)).normalized() * 0.04
    R["alma_chamada_pose"] = tuple(round(c, 3) for c in pos_chamada)
    poses_almas = {"alma_chamada": (pos_chamada, mt_lh, P + "LeftHand"),
                   "alma_ombro": (Vector((0.38, 0.15, 1.58)), matriz_osso(arm, P + "Spine2"), P + "Spine2"),
                   "alma_cranio": (Vector((-0.22, -0.05, 1.95)), matriz_osso(arm, P + "Head"), P + "Head")}
    pose_descanso(arm)
    bpy.context.view_layer.update()

    # ---------------- quadril (descanso = pose: Hips não gira na pose) ----------------
    # Livro: +72° em Z, -8° em X; centro afastado da saia até 7 mm
    rot_l = Matrix.Rotation(math.radians(72), 4, "Z") @ Matrix.Rotation(math.radians(-8), 4, "X")
    centro_l = Vector((0.23, -0.01, 0.78))
    n_q = Matrix.Rotation(math.radians(72), 3, "Z") @ Vector((0, 1, 0))      # recua na horizontal (z fixo)
    saia = ctx["saia"]
    for _ in range(6):
        M_inv = (Matrix.Translation(centro_l) @ rot_l).inverted()
        menor = 1.0
        for v in saia.data.vertices:
            q = M_inv @ (saia.matrix_world @ v.co)
            if abs(q.x) < LW / 2 + 0.01 and abs(q.z) < LH / 2 + 0.01:
                menor = min(menor, q.y)
        falta = (LT / 2 + 0.007) - menor
        if abs(falta) < 0.0005:
            break
        centro_l -= n_q * falta
    M_livro_c = Matrix.Translation(centro_l) @ rot_l
    M_livro = M_livro_c @ Matrix.Translation(ANCORA)
    baixo_livro = rot_l.inverted().to_3x3() @ Vector((0, 0, -1))
    R["livro_centro"] = tuple(round(c, 3) for c in centro_l)
    # Corrente: do cinto (52° no anel, lado esquerdo-frente) à argola do livro
    p0 = ponto_anel(math.radians(52), 0.006, Z_C - 0.014)
    p2 = M_livro_c @ (ANCORA + Vector((0, 0, 0.007)))
    p1 = (p0 + p2) / 2 + Vector((0, -0.04, 0))
    p1.z = 2 * 0.89 - (p0.z + p2.z) / 2
    for _ in range(20):       # a corrente não entra na saia/estola
        curva = [p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t for t in [i / 40 for i in range(41)]]
        if _menor_folga(curva[4:-4], t_q) >= 0.016:
            break
        p1 += Vector((p1.x - 0.0, p1.y - YC, 0)).normalized() * 0.006
    toco_a = M_livro_c @ (ANCORA + Vector((0.0, -0.007, -0.006)))
    toco_b = toco_a + Vector((0, 0, -0.052)) + (rot_l.to_3x3() @ Vector((0, -1, 0))) * 0.004
    M_cor = Matrix.Translation(p0)
    R["corrente"] = {"cinto": tuple(round(c, 3) for c in p0), "livro": tuple(round(c, 3) for c in p2),
                     "ponto_mais_baixo_z": round(min(c.z for c in curva), 3)}
    # Tinteiro: boca na frente-direita do cinto, empurrada para fora até 6 mm da saia/estola
    B0 = Vector((-0.195, -0.138, 0.962))
    A_t = math.atan2(B0.x, -(B0.y - YC))
    fora_t = Vector((math.sin(A_t), -math.cos(A_t), 0))
    F = ponto_anel(A_t, 0.0, Z_C + R_C * 0.95)
    rot_t = Matrix.Rotation(A_t, 4, "Z")
    M_tin = Matrix.Translation(F) @ rot_t
    frente_loc = rot_t.inverted().to_3x3() @ Vector((0, -1, 0))
    d_pena_w = Vector((-math.sin(math.radians(15)), -math.sin(math.radians(10)), 1.0)).normalized()
    d_pena = rot_t.inverted().to_3x3() @ d_pena_w
    boca_l = M_tin.inverted() @ B0
    boca_l.x = 0.0
    for _ in range(30):
        amostra = []
        ctrl = [(0, 0, 0), (0.003, 0.002, -0.035), (0.008, 0.008, -0.075), (0.014, 0.020, -0.105)]
        fr = (frente_loc - frente_loc.dot(Vector((0, -1, 0))) * Vector((0, -1, 0))).normalized()
        for (o, f, dz), r in zip(ctrl, (0.034, 0.029, 0.023, 0.017)):
            c = boca_l + Vector((0, -1, 0)) * o + fr * f + Vector((0, 0, dz))
            for k in range(12):
                a = 2 * math.pi * k / 12
                amostra.append(M_tin @ (c + Vector((math.cos(a), math.sin(a), 0)) * r))
        folga = _menor_folga(amostra, t_q)
        if folga >= 0.006:
            break
        boca_l += Vector((0, -1, 0)) * (0.006 - folga + 0.001)
    orelha_l = boca_l + Vector((0, 0.0345, -0.010))
    tira_l = [Vector((0, 0.011, -0.006)), Vector((0, 0.0, 0.0045)), Vector((0, -0.013, -0.002)),
              Vector((0, -0.016, -0.016)), (Vector((0, -0.016, -0.016)) + orelha_l) / 2 + Vector((0, -0.002, 0)),
              orelha_l + Vector((0, 0.0, 0.0065))]
    R["tinteiro_boca"] = tuple(round(c, 3) for c in (M_tin @ boca_l))
    R["tinteiro_fixacao"] = {"ponto": tuple(round(c, 3) for c in F), "angulo_no_cinto": round(math.degrees(A_t), 1)}
    # Crânio do peregrino: lateral do quadril direito, face para fora e ~45° para a frente
    # (meio de lado: encosta a têmpora no quadril, mais rente que de frente para fora)
    A_c = math.radians(-86)
    fora_c = Vector((math.sin(A_c), -math.cos(A_c), 0))
    face = (Matrix.Rotation(math.radians(45), 3, "Z") @ fora_c).normalized()   # gira a face para a frente
    if face.y > fora_c.y:
        face = (Matrix.Rotation(math.radians(-45), 3, "Z") @ fora_c).normalized()
    giro_w = (Vector((0, -1, 0)).rotation_difference(face).to_matrix()
              @ Matrix.Rotation(math.radians(6), 3, "X"))
    s_cp = 0.60
    cr_tmp = cranio("_cp_tmp", m["osso"], s_cp, mandibula=False, alvo_tris=620)
    vs_cp = [v.co.copy() for v in cr_tmp.data.vertices]
    bpy.data.objects.remove(cr_tmp)
    centro_cp = Vector((0.0, YC, 0.820)) + fora_c * 0.25
    for _ in range(60):
        pts = [centro_cp + giro_w @ v for v in vs_cp[::3]]
        folga = _menor_folga(pts, t_q)
        if 0.005 <= folga <= 0.008:
            break
        centro_cp += fora_c * (0.0065 - folga)
    # nó no cinto (lado de fora da corda) na direção do crânio; cordão rente à saia
    A_k = math.atan2(centro_cp.x, -(centro_cp.y - YC))
    K = ponto_anel(A_k, R_C * 0.9, Z_C - 0.006)
    rot_c = Matrix.Rotation(A_c, 4, "Z")
    M_cp = Matrix.Translation(K) @ rot_c
    M_cp_inv = M_cp.inverted()

    def caminho_cordao(no_l, alvo_l):
        a, b = M_cp @ no_l, M_cp @ alvo_l
        out = []
        for k in range(8):
            q = a.lerp(b, k / 7)
            hit, nor, _, _ = t_q.find_nearest(q)
            if 0 < k < 7 and hit is not None and (q - hit).dot(nor) < 0.0055:
                q = hit + nor * 0.0055
            out.append(M_cp_inv @ q)
        return out
    R["cranio_cinto_centro"] = tuple(round(c, 3) for c in centro_cp)

    # ---------------- construção (referencial de cada prop) ----------------
    objs = {}
    objs["cajado_haste"] = cajado(m, z_base=z_base, z_cranio=z_cr, r_pega=r_pega)[0]
    R["pega"].update(folgas_pega(pontos_mao, objs["cajado_haste"]))
    objs["campainha"] = campainha(m, recuo=recuo_local)[0]
    objs["livro_capa"] = livro(m, baixo=baixo_livro)[0]
    objs["corrente"] = corrente(m, fim=p2 - p0, meio=p1 - p0, toco=(toco_a - p0, toco_b - p0))[0]
    objs["tinteiro_chifre"] = tinteiro(m, boca=boca_l, frente=frente_loc, dir_pena=d_pena, tira=tira_l)[0]
    objs["cranio_cinto"] = cranio_cinto(m, centro=M_cp_inv @ centro_cp, giro=rot_c.inverted().to_3x3() @ giro_w,
                                        cordao=caminho_cordao, escala=s_cp)[0]
    _no, _alvo = R.pop("cranio_cinto_cordao_local")
    _no, _alvo = M_cp @ _no, M_cp @ _alvo
    R["cranio_cinto_cordao"] = {"no": tuple(round(c, 3) for c in _no), "queda": round(_no.z - _alvo.z, 3),
                                "desvio_horizontal": round((_no - _alvo).xy.length, 3),
                                "angulo_da_vertical": round(math.degrees(math.atan2((_no - _alvo).xy.length, _no.z - _alvo.z)), 1)}
    objs["rosario"] = rosario(m, baixo=baixo_ros)[0]
    for nome in ALMAS:
        objs[nome] = alma(m, nome)[0]

    # ---------------- UV com a mesma densidade em todos ----------------
    igualar_texel(list(objs.values()), objs["cajado_haste"])

    # ---------------- .glb avulsos (origem na pega / fixação) ----------------
    avulsos = {"cajado": ["cajado_haste", "campainha"], "campainha": ["campainha"],
               "livro": ["livro_capa"], "corrente": ["corrente"], "tinteiro": ["tinteiro_chifre"],
               "cranio_cinto": ["cranio_cinto"], "rosario": ["rosario"],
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
    posicionar([objs["alma_chao"]], arm, P + "Hips", Matrix.Translation((0.30, -0.45, 0.17)))
    posicionar([objs["alma_baixa"]], arm, P + "Hips", Matrix.Translation((-0.30, 0.25, 0.46)))
    posicionar([objs["livro_capa"]], arm, P + "Hips", M_livro)
    posicionar([objs["corrente"]], arm, P + "Hips", M_cor)
    posicionar([objs["tinteiro_chifre"]], arm, P + "Hips", M_tin)
    posicionar([objs["cranio_cinto"]], arm, P + "Hips", M_cp)
    R["folgas_m"] = {
        "sino_x_cajado": R.pop("_folga_sino"),
        "fio_rosario_x_alma_chamada": folga_entre(objs["rosario"], objs["alma_chamada"]),
        "tinteiro_x_cranio_cinto": folga_entre(objs["tinteiro_chifre"], objs["cranio_cinto"]),
        "livro_x_saia": round(_menor_folga(_pontos(objs["livro_capa"]), t_q, 0.04), 4),
        "tinteiro_x_saia": round(_menor_folga(_pontos(objs["tinteiro_chifre"])[::2], t_q, 0.04), 4),
        "cranio_cinto_x_saia": round(_menor_folga(_pontos(objs["cranio_cinto"])[::2], t_q, 0.04), 4),
    }
    R["texel_px_m_1024"] = round(TEXEL["uv_por_m"] * 1024)
    R["texel_por_prop_px_m"] = {n: round(densidade(o) * 1024) for n, o in objs.items()}
    R["uv_limites"] = {n: [round(min(d.uv[i] for d in o.data.uv_layers.active.data), 3) for i in (0, 1)]
                       + [round(max(d.uv[i] for d in o.data.uv_layers.active.data), 3) for i in (0, 1)]
                       for n, o in objs.items()}
    R["tris"] = {n: tris(o) for n, o in objs.items()}
    R["tris_total"] = sum(R["tris"].values())
    return objs
