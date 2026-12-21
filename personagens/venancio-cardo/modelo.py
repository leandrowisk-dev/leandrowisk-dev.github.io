"""Modelo 3D de Venâncio Cardo. Rodar: python3 personagens/venancio-cardo/modelo.py

Necromante medieval: humano realista (MakeHuman) com esqueleto Mixamo em T-pose,
roupas em casca/vestir e acessórios presos aos ossos. Ver modelo.md.

Variável de ambiente opcional (só para desenvolvimento):
  VENANCIO_RAPIDO=<pasta>  não exporta nem registra iteração; renderiza um preview
                           rápido e closes (rosto, mão, crânio) nessa pasta.
"""
import sys, pathlib, math, random, os
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
from blender_lib import *
from humano import *
import blender_lib as bl
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

P = "mixamorig:"
DEDOS = ("Thumb", "Index", "Middle", "Ring", "Pinky")
RAPIDO = os.environ.get("VENANCIO_RAPIDO")

design = carregar_design(AQUI)
preparar_cena()
m = materiais_da_paleta(design["paleta"], design.get("materiais"))
rnd = random.Random(1348)


# ==========================================================================
# Utilitários de modelagem (só deste personagem)
# ==========================================================================

def malha(nome, verts, faces, mat, suave=True):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = suave
    return ob


def juntar(objs, nome):
    objs = [o for o in objs if o is not None]
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = ob.data.name = nome
    return ob


def aplicar_transf(ob):
    bpy.context.view_layer.update()
    ob.data.transform(ob.matrix_world)
    ob.matrix_world = Matrix.Identity(4)
    ob.data.update()
    return ob


def aplicar_mod(ob, mod):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)


def solidificar(ob, espessura, offset=1.0):
    mod = ob.modifiers.new("esp", "SOLIDIFY")
    mod.thickness = espessura
    mod.offset = offset
    mod.use_even_offset = False
    aplicar_mod(ob, mod)
    return ob


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def tubo(nome, pts, raios, mat, lados=12, achatar=1.0, ref=(0, 0, 1), tampas=True):
    """Varre um círculo (ou elipse, com `achatar`: fino na direção `ref`) ao longo de uma polilinha."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    if isinstance(raios, (int, float)):
        raios = [raios] * n
    tang = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    u = Vector(ref).cross(tang[0])
    if u.length < 1e-6:
        u = Vector((1, 0, 0)).cross(tang[0])
        if u.length < 1e-6:
            u = Vector((0, 1, 0)).cross(tang[0])
    u.normalize()
    verts, faces = [], []
    for i in range(n):
        if i > 0:
            u = tang[i - 1].rotation_difference(tang[i]) @ u
            u = (u - u.dot(tang[i]) * tang[i]).normalized()
        v = tang[i].cross(u)
        for k in range(lados):
            a = 2 * math.pi * k / lados
            verts.append(pts[i] + raios[i] * (u * math.cos(a) + v * math.sin(a) * achatar))
    for i in range(n - 1):
        for k in range(lados):
            a, b = i * lados + k, i * lados + (k + 1) % lados
            faces.append((a, b, b + lados, a + lados))
    if tampas:
        faces.append(tuple(reversed(range(lados))))
        faces.append(tuple(range((n - 1) * lados, n * lados)))
    return malha(nome, verts, faces, mat)


def osso_longo(nome, a, b, r, mat, lados=6):
    """Falange/conta alongada: tubo com as pontas afinadas."""
    a, b = Vector(a), Vector(b)
    return tubo(nome, [a, a.lerp(b, 0.12), a.lerp(b, 0.3), a.lerp(b, 0.7), a.lerp(b, 0.88), b],
                [r * 0.6, r * 1.0, r * 0.62, r * 0.62, r * 1.0, r * 0.6], mat, lados=lados)


def toro_baixo(nome, local, r_maior, r_menor, mat, seg=12, lados=6, rot=(0, 0, 0)):
    """Toro leve (elos, voltas de couro, argolas) no plano XY, centrado em `local`."""
    verts, faces = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        c, d = Vector((math.cos(a), math.sin(a), 0)) * r_maior, Vector((math.cos(a), math.sin(a), 0))
        for k in range(lados):
            b = 2 * math.pi * k / lados
            verts.append(c + d * r_menor * math.cos(b) + Vector((0, 0, r_menor * math.sin(b))))
    for i in range(seg):
        for k in range(lados):
            a, b = i * lados + k, i * lados + (k + 1) % lados
            a2, b2 = ((i + 1) % seg) * lados + k, ((i + 1) % seg) * lados + (k + 1) % lados
            faces.append((a, a2, b2, b))
    ob = malha(nome, verts, faces, mat)
    ob.data.transform(Matrix.Translation(Vector(local)) @ Matrix.LocRotScale(None, Euler(rot), None))
    ob.data.update()
    return ob


def torno(nome, perfil, mat, lados=32, tampa_baixo=False):
    """Superfície de revolução em torno de Z a partir de [(raio, z), ...]."""
    verts, faces = [], []
    for r, z in perfil:
        for k in range(lados):
            a = 2 * math.pi * k / lados
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(perfil) - 1):
        for k in range(lados):
            a, b = i * lados + k, i * lados + (k + 1) % lados
            faces.append((a, b, b + lados, a + lados))
    if tampa_baixo:
        faces.append(tuple(range(lados)))
    return malha(nome, verts, faces, mat)


def arvore(*objs):
    bm = bmesh.new()
    for o in objs:
        tmp = bmesh.new()
        tmp.from_mesh(o.data)
        tmp.transform(o.matrix_world)
        me = bpy.data.meshes.new("_tmp")
        tmp.to_mesh(me)
        tmp.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    t = BVHTree.FromBMesh(bm)
    bm.free()
    return t


def orientar_fora(ob, centro_de):
    """Deixa as normais apontando para fora de `centro_de(ponto) -> ponto do eixo`."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    voto = sum(f.normal.dot(f.calc_center_median() - centro_de(f.calc_center_median()))
               for f in bm.faces)
    if voto < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return ob


def raio(t, origem, direcao):
    loc, nor, _, _ = t.ray_cast(Vector(origem), Vector(direcao).normalized())
    return loc, nor


def suave(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def matriz_eixos(x, y, z, origem):
    """Matriz 4x4 com colunas x, y, z (eixos locais) e translação `origem`."""
    mt = Matrix((x, y, z)).transposed().to_4x4()
    mt.translation = Vector(origem)
    return mt


def matriz_osso(nome_osso):
    """Matriz (pose atual) que leva o descanso ao mundo para o que segue o osso."""
    pb = arm.pose.bones[nome_osso]
    return pb.matrix @ arm.data.bones[nome_osso].matrix_local.inverted()


def para_descanso(objs, nome_osso, mt=None):
    """Peças modeladas no mundo NA POSE: leva ao descanso pela inversa do osso e prende."""
    mt = mt or matriz_osso(nome_osso)
    inv = mt.inverted()
    for ob in objs:
        aplicar_transf(ob)
        ob.data.transform(inv)
        ob.data.update()
    return mt


def limitar_bracos(ob, maximo):
    """Limita a influência de Arm/ForeArm/Hand e passa o excesso para a clavícula."""
    for lado in ("Left", "Right"):
        gs = [ob.vertex_groups.get(P + lado + n) for n in ("Arm", "ForeArm", "Hand")]
        idx = {g.index for g in gs if g is not None}
        if not idx:
            continue
        dest = ob.vertex_groups.get(P + lado + "Shoulder") or ob.vertex_groups.new(name=P + lado + "Shoulder")
        for v in ob.data.vertices:
            tot = sum(g.weight for g in v.groups if g.group in idx)
            if tot > maximo:
                k = maximo / tot
                for g in v.groups:
                    if g.group in idx:
                        g.weight *= k
                atual = next((g.weight for g in v.groups if g.group == dest.index), 0.0)
                dest.add([v.index], min(1.0, atual + tot - maximo), "REPLACE")


def suavizar_pesos(ob, repeticoes=6, fator=0.5):
    """Suaviza (laplaciano) os pesos de todos os grupos pelas arestas e normaliza."""
    import numpy as np
    n, g = len(ob.data.vertices), len(ob.vertex_groups)
    if g == 0:
        return
    W = np.zeros((n, g))
    for v in ob.data.vertices:
        for e in v.groups:
            W[v.index, e.group] = e.weight
    a = np.array([e.vertices[0] for e in ob.data.edges])
    b = np.array([e.vertices[1] for e in ob.data.edges])
    grau = np.bincount(a, minlength=n) + np.bincount(b, minlength=n)
    for _ in range(repeticoes):
        soma = np.zeros_like(W)
        np.add.at(soma, a, W[b])
        np.add.at(soma, b, W[a])
        media = np.where(grau[:, None] > 0, soma / np.maximum(grau, 1)[:, None], W)
        W = (1 - fator) * W + fator * media
    W[W < 1e-3] = 0
    W /= np.maximum(W.sum(axis=1, keepdims=True), 1e-9)
    for gi, grupo in enumerate(ob.vertex_groups):
        col = W[:, gi]
        grupo.remove(list(range(n)))
        for vi in np.nonzero(col)[0]:
            grupo.add([int(vi)], float(col[vi]), "REPLACE")


def alisar(ob, iteracoes, fator=0.5, so_miolo=True):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    vs = [v for v in bm.verts if not (so_miolo and v.is_boundary)]
    for _ in range(iteracoes):
        bmesh.ops.smooth_vert(bm, verts=vs, factor=fator, use_axis_x=True, use_axis_y=True,
                              use_axis_z=True)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def deslocar_normal(ob, f):
    """Desloca cada vértice ao longo da normal por f(co) metros."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * f(v.co)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def cranio(nome, mat, escala=1.0, mandibula=True, alvo_tris=1700):
    """
    Crânio humano (face para -Y), origem no centro da abóbada; ~0,20 m de altura
    com mandíbula (escala 1). Formas unidas por remesh de voxel; órbitas, nariz e
    têmporas cavados por booleano; dentes em blocos. Retorna (objeto, mandibula|None).
    """
    s = escala

    def E(n, c, r):
        return aplicar_transf(esfera(n, tuple(x * s for x in c), tuple(x * s for x in r), mat,
                                     segmentos=20, aneis=12))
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
    mod = ob.modifiers.new("r", "REMESH")
    mod.mode = "VOXEL"
    mod.voxel_size = 0.0042 * s
    aplicar_mod(ob, mod)
    furos = [E("orb_e", (0.029, -0.083, -0.004), (0.021, 0.027, 0.019)),
             E("orb_d", (-0.029, -0.083, -0.004), (0.021, 0.027, 0.019)),
             E("nariz", (0, -0.088, -0.032), (0.011, 0.026, 0.017)),
             E("temp_e", (0.083, -0.010, 0.000), (0.022, 0.030, 0.022)),
             E("temp_d", (-0.083, -0.010, 0.000), (0.022, 0.030, 0.022))]
    for f in furos:
        mod = ob.modifiers.new("b", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.object = f
        mod.solver = "EXACT"
        aplicar_mod(ob, mod)
        bpy.data.objects.remove(f)
    mod = ob.modifiers.new("d", "DECIMATE")
    mod.ratio = min(1.0, alvo_tris / max(1, tris(ob)))
    aplicar_mod(ob, mod)
    # dentes de cima: 8 blocos em arco
    dentes = []
    for k in range(8):
        a = math.radians(-52 + 104 * k / 7)
        c = Vector((0.026 * math.sin(a), -0.044 - 0.026 * math.cos(a), -0.066)) * s
        d = caixa("dente", tuple(c), (0.0068 * s, 0.007 * s, 0.012 * s), mat, rot=(0, 0, a))
        dentes.append(aplicar_transf(d))
    ob = juntar([ob] + dentes, nome)
    for p in ob.data.polygons:
        p.use_smooth = True
    mand = None
    if mandibula:
        pts = []
        for k in range(13):
            u = -1 + 2 * k / 12
            a = u * math.pi / 2
            pts.append(Vector((0.046 * math.sin(a), -0.064 * math.cos(a) + 0.004,
                               -0.084 + 0.008 * abs(u) ** 3)))
        ramo = [Vector((0.050, 0.010, -0.058)), Vector((0.052, 0.016, -0.036))]
        cam = [Vector((-p.x, p.y, p.z)) for p in reversed(ramo)] + pts + ramo
        md = tubo("mand", [p * s for p in cam], 0.0085 * s, mat, lados=8, achatar=1.8,
                  ref=(0, 0, 1))
        dentes = []
        for k in range(8):
            a = math.radians(-50 + 100 * k / 7)
            c = Vector((0.025 * math.sin(a), -0.043 - 0.025 * math.cos(a), -0.075)) * s
            dentes.append(aplicar_transf(caixa("dente", tuple(c), (0.0065 * s, 0.0065 * s, 0.010 * s),
                                               mat, rot=(0, 0, a))))
        mand = juntar([md] + dentes, nome + "_mandibula")
        mand.data.transform(Matrix.Translation((0, 0, -0.008 * s)))   # boca entreaberta
    return ob, mand


def chama(nome, base, altura, mat, seed=0, eixo=(0, 0, 1), rastro=0.08, linguas=2):
    """Alma em forma de chama: gota com línguas e rastro torcido embaixo (sem figura humana)."""
    r = random.Random(seed)
    eixo = Vector(eixo).normalized()
    R = altura * 0.30
    pecas = []

    def gota(n, c0, h, raio_max, torcao, inclina):
        perfil = []
        lados, aneis = 10, 9
        verts, faces = [], []
        verts.append(Vector((0, 0, 0)))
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
        ob = malha(n, verts, faces, mat)
        ob.data.transform(Matrix.Translation(c0))
        return ob
    pecas.append(gota(nome + "_c", Vector((0, 0, 0)), altura, R, 1.2, 0.0))
    for j in range(linguas):
        ang = (j - (linguas - 1) / 2) * 1.1 + r.uniform(-0.2, 0.2)
        g = gota(nome + "_l", Vector((0, 0, 0)), altura * r.uniform(0.45, 0.6), R * 0.45, 0.8, 0.35)
        g.data.transform(Matrix.Rotation(ang * 0.5, 4, "Y"))
        g.data.transform(Matrix.Rotation(r.uniform(0, 2 * math.pi), 4, "Z"))
        g.data.transform(Matrix.Translation((0, 0, altura * 0.38)))
        pecas.append(g)
    if rastro > 0:
        pts, rs = [], []
        for i in range(14):
            u = i / 13
            a = 2.6 * math.pi * u + r.uniform(0, 0.3)
            pts.append(Vector((R * 0.45 * u * math.cos(a), R * 0.45 * u * math.sin(a),
                               altura * 0.12 - rastro * u)))
            rs.append(R * 0.38 * (1 - u) + 0.0012)
        pecas.append(tubo(nome + "_r", pts, rs, mat, lados=6))
    ob = juntar(pecas, nome)
    rot = Vector((0, 0, 1)).rotation_difference(eixo).to_matrix().to_4x4()
    ob.data.transform(Matrix.Translation(Vector(base)) @ rot)
    ob.data.update()
    return ob


# ==========================================================================
# Corpo (malha única MakeHuman + esqueleto Mixamo), T-pose
# ==========================================================================
corpo, arm = criar_humano(design["humano"], m["pele"], olhos=m["olhos"],
                          altura_m=design["altura_m"])
tpose(arm)
# Olhos acesos mais visíveis sob o capuz (Diretor, render #6): globos 12% maiores e
# 1,5 mm à frente (mostram mais da esfera entre as pálpebras). A emissão (16) vem do
# design.json (materiais.olhos.emissao, ratificada pelo Designer)
_olhos = {i for p in corpo.data.polygons if p.material_index == 1 for i in p.vertices}
for _s in (1, -1):
    _ids = [i for i in _olhos if corpo.data.vertices[i].co.x * _s > 0]
    _c = sum((corpo.data.vertices[i].co for i in _ids), Vector()) / len(_ids)
    for i in _ids:
        v = corpo.data.vertices[i]
        v.co = _c + (v.co - _c) * 1.12 + Vector((0, -0.0015, 0))
corpo.data.update()
EMISSAO_OLHOS = design["materiais"]["olhos"]["emissao"]
m["olhos"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = EMISSAO_OLHOS
print("[venancio] emissão dos olhos:", EMISSAO_OLHOS)
CO = [v.co.copy() for v in corpo.data.vertices]  # descanso (mundo = identidade)
POSE = design["pose_apresentacao"]


def grupo_peso(nome_osso):
    g = corpo.vertex_groups.get(nome_osso)
    pesos = [0.0] * len(CO)
    if g is None:
        return pesos
    for v in corpo.data.vertices:
        for e in v.groups:
            if e.group == g.index:
                pesos[v.index] = e.weight
    return pesos


W_CABECA = grupo_peso(P + "Head")
XE = arm.data.bones[P + "RightForeArm"].head_local.x     # cotovelo direito (x < 0)
OLHOS = {i for p in corpo.data.polygons if p.material_index == 1 for i in p.vertices}
NARIZ = min((c for c in CO if c.z > 1.45), key=lambda c: c.y)

# ==========================================================================
# Zonas do corpo (TODAS antes de ocultar a pele: os índices mudam depois)
# ==========================================================================
z_tronco = zona(corpo, OSSOS_TRONCO + [P + "LeftArm", P + "LeftForeArm", P + "RightArm", P + "Neck"],
                zmin=0.86)
z_tronco = {i for i in z_tronco if CO[i].z <= 1.49 and W_CABECA[i] < 0.3 and CO[i].x > XE + 0.045}
z_braco_d = zona(corpo, [P + "RightArm", P + "RightForeArm", P + "RightHand"]
                 + [P + f"RightHand{d}{k}" for d in DEDOS for k in (1, 2, 3)])
z_pontas_d = zona(corpo, [P + f"RightHand{d}3" for d in DEDOS])
z_necrose = {i for i in z_braco_d if CO[i].x < XE + 0.06} - z_pontas_d
z_manchas_e = zona(corpo, [P + f"LeftHand{d}3" for d in ("Thumb", "Index", "Middle")])
z_pernas = zona(corpo, OSSOS_PERNAS + [P + "Hips"], zmin=0.075, zmax=0.90)
z_pes = zona(corpo, [P + s + o for s in ("Left", "Right") for o in ("Foot", "ToeBase", "Leg")],
             limite=0.4, zmax=0.16)
z_pes_oc = {i for i in z_pes if CO[i].z > 0.025}         # preserva sola e calcanhar (altura)
Z_BOCA = 1.522
z_barba = {i for i, c in enumerate(CO)
           if W_CABECA[i] > 0.5 and i not in OLHOS and 1.476 <= c.z <= NARIZ.z - 0.016
           and c.y < -0.062 and abs(c.x) < 0.075
           and not (abs(c.x) < 0.032 and 1.503 < c.z < 1.548 and c.y < -0.10)}

# ==========================================================================
# Cascas (roupas justas, de dentro para fora) — sem ocultar ainda
# ==========================================================================
meias = casca(corpo, "meias", m["habito"], z_pernas, afastamento=0.005)

def bota_de_pano(nome, mat, vertices, z_topo=0.16, folga=0.006, fechar=0.012, voxel=0.0095):
    """Panos de mortalha enrolados nos pés, em forma de "bota de pano". A pele dos pés
    (`vertices`) é fechada em cima, inflada `fechar`, remalhada em voxels e desinflada
    de volta até `folga`: é um fechamento morfológico, que enche os vãos entre os dedos
    e apaga as unhas, mas mantém o peito do pé e o tornozelo. Depois é alisada e
    afastada da pele. Os pesos vêm do corpo (vestir)."""
    bm = bmesh.new()
    bm.from_mesh(corpo.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in vertices], context="VERTS")
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * fechar
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new("r", "REMESH")
    mod.mode = "VOXEL"
    mod.voxel_size = voxel
    aplicar_mod(ob, mod)
    deslocar_normal(ob, lambda c: folga - fechar)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > z_topo], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    alisar(ob, 10)
    afastar(ob, [corpo], folga=folga - 0.001)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    for p_ in ob.data.polygons:
        p_.use_smooth = True
    return ob


def faixas_de_pano(base, mat, espessura=0.0055, largura=0.026, folga=0.0012, n=40):
    """Tiras de mortalha enroladas sobre a bota (anéis inclinados que se cruzam no peito
    do pé, como uma atadura em oito). Cada tira acompanha a superfície da bota por raios
    e tem ~5,5 mm de espessura e bordas retas, para ler como pano enrolado."""
    t = arvore(base)
    tiras = []
    for s_ in (1, -1):
        xc = 0.19 * s_
        aneis = [  # (centro, eixo do anel, largura)
            ((xc, 0.012, 0.148), (0.0, -0.10, 1.0), largura),
            ((xc, 0.008, 0.118), (0.0, 0.22, 1.0), largura),
            ((xc, -0.010, 0.085), (0.0, -0.55, 0.85), largura),
            ((xc, -0.060, 0.045), (0.10 * s_, -0.85, 0.55), largura),
            ((xc + 0.004 * s_, -0.110, 0.035), (-0.12 * s_, -0.90, 0.38), largura),
            ((xc + 0.006 * s_, -0.160, 0.028), (0.08 * s_, -0.95, 0.30), largura * 0.9),
        ]
        for k, (c, eixo, w) in enumerate(aneis):
            c, eixo = Vector(c), Vector(eixo).normalized()
            u = eixo.orthogonal().normalized()
            v = eixo.cross(u)
            linhas = []
            for i in range(n):
                a = 2 * math.pi * i / n
                d = u * math.cos(a) + v * math.sin(a)
                lin = []
                for off in (-w / 2, w / 2):
                    o = c + eixo * off
                    hit, nor = raio(t, o + d * 0.3, -d)
                    if hit is None:
                        lin = None
                        break
                    lin.append((hit, nor))
                linhas.append(lin)
            bm = bmesh.new()
            anel = []
            for lin in linhas:
                if lin is None:
                    anel.append(None)
                    continue
                (h0, n0), (h1, n1) = lin
                anel.append([bm.verts.new(h0 + n0 * folga), bm.verts.new(h0 + n0 * (folga + espessura)),
                             bm.verts.new(h1 + n1 * (folga + espessura)), bm.verts.new(h1 + n1 * folga)])
            for i in range(n):
                a_, b_ = anel[i], anel[(i + 1) % n]
                if a_ is None or b_ is None:
                    continue
                for j in range(3):
                    bm.faces.new((a_[j], b_[j], b_[j + 1], a_[j + 1]))
            me = bpy.data.meshes.new("tira")
            bm.to_mesh(me)
            bm.free()
            ob = bpy.data.objects.new("tira", me)
            bpy.context.scene.collection.objects.link(ob)
            ob.data.materials.append(mat)
            for p_ in ob.data.polygons:
                p_.use_smooth = True
            tiras.append(ob)
    return tiras


pes_panos = bota_de_pano("pes_panos", m["cinza_mortalha"], z_pes)
pes_panos = juntar([pes_panos] + faixas_de_pano(pes_panos, m["cinza_mortalha"]), "pes_panos")
for v in pes_panos.data.vertices:      # sola rente ao chão
    v.co.z = max(v.co.z, 0.0)
pes_panos.data.update()
vestir(pes_panos, corpo)               # pesos de Foot, ToeBase e Leg do corpo

habito_tronco = casca(corpo, "habito_tronco", m["habito"], z_tronco, afastamento=0.015)
alisar(habito_tronco, 8)            # lã grossa não marca músculo
afastar(habito_tronco, [corpo], folga=0.013)

mao_direita_necrose = casca(corpo, "mao_direita_necrose", m["necrose"], z_necrose, afastamento=0.001)
mao_direita_pontas = casca(corpo, "mao_direita_pontas", m["tinta_preta"], z_pontas_d, afastamento=0.0012)
mao_esquerda_manchas = casca(corpo, "mao_esquerda_manchas", m["tinta_preta"], z_manchas_e,
                             afastamento=0.001)
barba = casca(corpo, "barba", m["cinza_mortalha"], z_barba, afastamento=0.002)

# ==========================================================================
# Hábito: saia aberta do quadril até a barra em tiras (vestir + pesos de saia)
# ==========================================================================
Z_SAIA_TOPO, Z_QUADRIL = 1.02, 0.90
N_SAIA, LINHAS_SAIA = 96, 22


def _secao_saia(z):
    if z >= Z_QUADRIL:
        t = (Z_SAIA_TOPO - z) / (Z_SAIA_TOPO - Z_QUADRIL)
        a, b = (0.178, 0.132, -0.035), (0.205, 0.150, -0.018)
    else:
        t = (Z_QUADRIL - z) / (Z_QUADRIL - 0.06)
        a, b = (0.205, 0.150, -0.018), (0.32, 0.29, -0.01)
    return tuple(a[k] + (b[k] - a[k]) * t for k in range(3))


# barra: 16 tiras (dentes) de larguras irregulares + 3 rasgos (laterais e atrás)
larg = [rnd.randint(4, 8) for _ in range(16)]
while sum(larg) != N_SAIA:
    i = rnd.randrange(16)
    larg[i] += 1 if sum(larg) < N_SAIA else (-1 if larg[i] > 4 else 0)
barra = []
for w in larg:
    ponta = rnd.uniform(0.04, 0.14)
    entalhe = ponta + rnd.uniform(0.06, 0.16)
    for j in range(w):
        t = (j + 0.5) / w
        barra.append(entalhe + (ponta - entalhe) * (1 - abs(2 * t - 1)))
for ang_r in (math.pi / 2, -math.pi / 2, math.pi * 0.93):      # rasgos verticais
    k = round(((ang_r) % (2 * math.pi)) / (2 * math.pi) * N_SAIA) % N_SAIA
    barra[k] = max(barra[k], 0.0) + rnd.uniform(0.08, 0.15)
barra = [max(0.035, b) for b in barra]
verts, faces = [], []
for i in range(LINHAS_SAIA):
    u = i / (LINHAS_SAIA - 1)
    for k in range(N_SAIA):
        a = 2 * math.pi * k / N_SAIA
        # mais anéis perto do quadril (onde a forma muda)
        z = Z_SAIA_TOPO - (Z_SAIA_TOPO - barra[k]) * (u ** 1.15)
        rx, ry, yc = _secao_saia(z)
        verts.append(Vector((rx * math.sin(a), yc - ry * math.cos(a), z)))
for i in range(LINHAS_SAIA - 1):
    for k in range(N_SAIA):
        a, b = i * N_SAIA + k, i * N_SAIA + (k + 1) % N_SAIA
        faces.append((a, a + N_SAIA, b + N_SAIA, b))
habito_saia = malha("habito_saia", verts, faces, m["habito"])
orientar_fora(habito_saia, lambda c: Vector((0, -0.02, c.z)))
afastar(habito_saia, [corpo], folga=0.028)
afastar(habito_saia, [habito_tronco], folga=0.008)
solidificar(habito_saia, 0.004)
vestir(habito_saia, corpo)
pesos_saia(habito_saia, z_topo=0.97, z_solta=0.62, largura=0.07, tras=0.9, y_centro=-0.02,
           z_joelho=0.50, canela=0.8, canela_tras=0.7)

# ==========================================================================
# Mangas: esquerda longa em farrapos, direita rasgada acima do cotovelo
# ==========================================================================


def secao_braco(x):
    sec = [c for c in CO if abs(c.x - x) < 0.02 and c.z > 1.2]
    return ((min(c.y for c in sec) + max(c.y for c in sec)) / 2,
            (min(c.z for c in sec) + max(c.z for c in sec)) / 2)


def farrapos(nome, ancoras, mat):
    """Tiras de pano: lista de (ponto, direção, comprimento, largura, direção da largura)."""
    pecas = []
    for j, (p0, d, comp, lg, w) in enumerate(ancoras):
        d = Vector(d).normalized()
        w = Vector(w)
        w = (w - w.dot(d) * d).normalized()
        vs, fs = [], []
        for i in range(4):
            u = i / 3
            c = Vector(p0) + d * comp * u
            meia = lg * (1 - 0.75 * u) / 2
            vs += [c - w * meia, c + w * meia]
        for i in range(3):
            fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        pecas.append(malha(f"{nome}_{j}", vs, fs, mat))
    return pecas


lados_manga = 28
# esquerda: do meio do antebraço até além do punho, boca larga (r ~0,10)
xs = [0.52, 0.57, 0.62, 0.66, 0.69]
rs = [0.058, 0.064, 0.074, 0.088, 0.100]
yc, zc = secao_braco(0.60)
pts_m = [Vector((x, yc, zc)) for x in xs]
manga_esquerda = tubo("manga_esquerda", pts_m, rs, m["habito"], lados=lados_manga, tampas=False)
bm = bmesh.new()
bm.from_mesh(manga_esquerda.data)
for v in bm.verts:   # boca irregular
    if v.co.x > 0.68:
        v.co.x += rnd.uniform(-0.012, 0.012)
bm.to_mesh(manga_esquerda.data)
bm.free()
anc = []
for j in range(7):
    a = math.radians(-75 + 150 * j / 6 + rnd.uniform(-8, 8))    # 0 = embaixo
    p0 = Vector((0.672 + rnd.uniform(-0.01, 0.01), yc - math.sin(a) * 0.094, zc - math.cos(a) * 0.094))
    anc.append((p0, (rnd.uniform(0.0, 0.25), -math.sin(a) * 0.25, -1), rnd.uniform(0.05, 0.14),
                rnd.uniform(0.03, 0.045), (0, -math.cos(a), math.sin(a))))
manga_esquerda = juntar([manga_esquerda] + farrapos("farr_e", anc, m["habito"]), "manga_esquerda")
orientar_fora(manga_esquerda, lambda c: Vector((c.x, yc, zc)))
afastar(manga_esquerda, [corpo, habito_tronco], folga=0.012)
solidificar(manga_esquerda, 0.004)
vestir(manga_esquerda, corpo)
transferir_grupos(manga_esquerda, {g.name: P + "LeftForeArm"
                                   for g in list(manga_esquerda.vertex_groups) if "LeftHand" in g.name})

# direita: curta, termina ~4 cm acima do cotovelo, com farrapos pendendo sobre ele
X_BOCA_D = XE + 0.04
xs = [-0.29, -0.33, -0.36, X_BOCA_D]
rs = [0.066, 0.072, 0.082, 0.090]
yc, zc = secao_braco(-0.34)
manga_direita = tubo("manga_direita", [Vector((x, yc, zc)) for x in xs], rs, m["habito"],
                     lados=lados_manga, tampas=False)
bm = bmesh.new()
bm.from_mesh(manga_direita.data)
for v in bm.verts:
    if v.co.x < X_BOCA_D + 0.005:
        v.co.x += rnd.uniform(-0.01, 0.01)
bm.to_mesh(manga_direita.data)
bm.free()
anc = []
for j, a_g in enumerate((-150, -95, -40, 15, 70, 130)):
    a = math.radians(a_g + rnd.uniform(-10, 10))     # 0 = embaixo
    off = Vector((0, -math.sin(a) * 0.086, -math.cos(a) * 0.086))
    p0 = Vector((X_BOCA_D + 0.01, yc, zc)) + off
    anc.append((p0, (-1, off.y * 2.0, off.z * 2.0 - 0.35), rnd.uniform(0.04, 0.10),
                rnd.uniform(0.03, 0.045), (0, -math.cos(a), math.sin(a))))
manga_direita = juntar([manga_direita] + farrapos("farr_d", anc, m["habito"]), "manga_direita")
orientar_fora(manga_direita, lambda c: Vector((c.x, yc, zc)))
afastar(manga_direita, [corpo, habito_tronco], folga=0.012)
solidificar(manga_direita, 0.004)
vestir(manga_direita, corpo)
transferir_grupos(manga_direita, {g.name: P + "RightArm" for g in list(manga_direita.vertex_groups)
                                  if "RightForeArm" in g.name or "RightHand" in g.name})

# ==========================================================================
# Mozeta esfarrapada (capa curta em sino) — forma tirada do corpo, afastada
# ==========================================================================


def _barra_moz(x):
    return 1.215 + (1.368 - 1.215) * suave(0.12, 0.20, abs(x))


def _topo_moz(y):
    return 1.47 + 0.05 * suave(-0.06, 0.04, y)


z_moz = {i for i, c in enumerate(CO)
         if abs(c.x) <= 0.30 and _barra_moz(c.x) - 0.01 <= c.z <= _topo_moz(c.y) and W_CABECA[i] < 0.3}
mozeta = casca(corpo, "mozeta", m["cinza_mortalha"], z_moz, afastamento=0.03)
alisar(mozeta, 14, 0.6)
# sino: abre para fora conforme desce (só no tronco; no braço fica rente)
deslocar_normal(mozeta, lambda c: 0.04 * suave(1.42, 1.22, c.z) * (1 - suave(0.15, 0.21, abs(c.x))))
alisar(mozeta, 4, 0.5)
# barra em 15 pontas esfarrapadas (6–15 cm) prolongando a borda de baixo
bm = bmesh.new()
bm.from_mesh(mozeta.data)
bm.verts.ensure_lookup_table()
adj = {}
for e in bm.edges:
    if e.is_boundary:
        a, b = e.verts
        adj.setdefault(a.index, []).append(b.index)
        adj.setdefault(b.index, []).append(a.index)
visto, lacos = set(), []
for s0 in adj:
    if s0 in visto:
        continue
    laco, ant, cur = [s0], None, s0
    visto.add(s0)
    while True:
        prox = [n for n in adj[cur] if n != ant and n not in visto]
        if not prox:
            break
        ant, cur = cur, prox[0]
        laco.append(cur)
        visto.add(cur)
    lacos.append(laco)
lacos = [l for l in lacos if sum(bm.verts[i].co.z for i in l) / len(l) < 1.42]
laco = max(lacos, key=len)
pos = [bm.verts[i].co.copy() for i in laco]
seg = [(pos[(i + 1) % len(pos)] - pos[i]).length for i in range(len(pos))]
total = sum(seg)
s_acum = [0.0]
for d in seg[:-1]:
    s_acum.append(s_acum[-1] + d)
N_PONTAS = 15
cortes = sorted(rnd.uniform(0, 1) for _ in range(N_PONTAS - 1))
cortes = [0.0] + [0.6 * c + 0.4 * (i + 1) / N_PONTAS for i, c in enumerate(cortes)] + [1.0]
comp_ponta = [rnd.uniform(0.06, 0.15) for _ in range(N_PONTAS)]
for k in rnd.sample(range(N_PONTAS), 3):          # 3 rasgos: pontas longas e finas
    comp_ponta[k] = rnd.uniform(0.13, 0.16)


def _ponta(s):
    for k in range(N_PONTAS):
        if cortes[k] <= s <= cortes[k + 1]:
            t = (s - cortes[k]) / max(1e-6, cortes[k + 1] - cortes[k])
            return 0.012 + (comp_ponta[k] - 0.012) * (1 - abs(2 * t - 1)) ** 1.3
    return 0.012


colunas = []
verts_laco = [bm.verts[i] for i in laco]
for j, v in enumerate(verts_laco):
    dentro = [e.other_vert(v).co for e in v.link_edges if not e.other_vert(v).is_boundary]
    cont = (v.co - sum(dentro, Vector()) / len(dentro)).normalized() if dentro else Vector((0, 0, -1))
    fora = Vector((v.co.x, v.co.y + 0.02, 0))
    fora = fora.normalized() if fora.length > 1e-6 else Vector()
    d = (cont * 0.45 + Vector((0, 0, -1)) * 0.55 + fora * 0.12).normalized()
    L = _ponta(s_acum[j] / total)
    col = [v]
    for r in range(1, 4):
        col.append(bm.verts.new(v.co + d * L * r / 3))
    colunas.append(col)
for j in range(len(colunas)):
    a, b = colunas[j], colunas[(j + 1) % len(colunas)]
    for r in range(3):
        bm.faces.new((a[r], b[r], b[r + 1], a[r + 1]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(mozeta.data)
bm.free()
orientar_fora(mozeta, lambda c: Vector((0, 0.0, c.z)) if abs(c.x) < 0.17 else Vector((c.x, -0.016, 1.379)))
afastar(mozeta, [corpo, habito_tronco], folga=0.02)
solidificar(mozeta, 0.005)
for p in mozeta.data.polygons:
    p.use_smooth = True
mozeta.modifiers.clear()
vestir(mozeta, corpo)
limitar_bracos(mozeta, 0.20)
suavizar_pesos(mozeta, 6)

# ==========================================================================
# Capuz pontudo e fundo + forro preto
# ==========================================================================
YC, ZC, RX, RY_T, RY_F, RZ = -0.045, 1.625, 0.140, 0.150, 0.250, 0.158
Z_CAPUZ_BAIXO = 1.425
N_CAP = 64
aneis = []
for i in range(1, 21):  # cúpula
    t = math.pi / 2 * i / 20
    aneis.append((ZC + RZ * math.cos(t), math.sin(t), YC, 1.0))
for j in range(1, 13):  # parte de baixo: desce até os ombros
    u = j / 12
    aneis.append((ZC - (ZC - Z_CAPUZ_BAIXO) * u, 1.0 + 0.30 * u * u,
                  YC + (-0.005 - YC) * suave(0.0, 1.0, u), 1.0 - 0.25 * suave(0, 1, u)))
verts = [(0.0, YC, ZC + RZ)]
for z, s, yc_, ky in aneis:
    for k in range(N_CAP):
        a = 2 * math.pi * k / N_CAP
        ry = (RY_F if math.cos(a) > 0 else RY_T) * ky
        verts.append((RX * s * math.sin(a), yc_ - ry * s * math.cos(a), z))
faces = [(0, 1 + (k + 1) % N_CAP, 1 + k) for k in range(N_CAP)]
for i in range(len(aneis) - 1):
    for k in range(N_CAP):
        a, b = 1 + i * N_CAP + k, 1 + i * N_CAP + (k + 1) % N_CAP
        faces.append((a, b, b + N_CAP, a + N_CAP))
# ponta: ~14 cm acima do crânio, inclinada ~20° para trás
DIR_PONTA = Vector((0, math.sin(math.radians(24)), math.cos(math.radians(24))))
for idx in range(len(verts)):
    p = Vector(verts[idx])
    d = Vector((p.x / RX, (p.y - YC) / RY_T, (p.z - ZC) / RZ))
    if d.length > 1e-6:
        w = max(0.0, (d.normalized().dot(DIR_PONTA) - 0.45) / 0.55) ** 1.7
        verts[idx] = tuple(p + DIR_PONTA * 0.11 * w)
capuz = malha("capuz", verts, faces, m["habito"])
orientar_fora(capuz, lambda c: Vector((0, YC, ZC)))
# abertura do rosto (oval) na frente: aba 7–9 cm à frente do nariz
A_X, A_Z0, A_Z1 = 0.100, 1.445, 1.680
zc_ab, az = (A_Z0 + A_Z1) / 2, (A_Z1 - A_Z0) / 2
bm = bmesh.new()
bm.from_mesh(capuz.data)
apagar = [f for f in bm.faces if f.calc_center_median().y < YC - 0.02
          and (f.calc_center_median().x / A_X) ** 2 + ((f.calc_center_median().z - zc_ab) / az) ** 2 < 1.0]
bmesh.ops.delete(bm, geom=apagar, context="FACES")
borda = [v for v in bm.verts if v.is_boundary and v.co.y < YC - 0.02]
for v in borda:
    r = math.sqrt((v.co.x / A_X) ** 2 + ((v.co.z - zc_ab) / az) ** 2)
    v.co.x, v.co.z = v.co.x / r, zc_ab + (v.co.z - zc_ab) / r
viz = {w for v in borda for e in v.link_edges for w in e.verts} - set(borda)
for _ in range(3):
    bmesh.ops.smooth_vert(bm, verts=list(viz), factor=0.5, use_axis_x=True, use_axis_y=True,
                          use_axis_z=True)
bmesh.ops.dissolve_degenerate(bm, dist=0.002, edges=bm.edges)
bm.to_mesh(capuz.data)
bm.free()
afastar(capuz, [corpo], folga=0.03)
afastar(capuz, [mozeta, habito_tronco], folga=0.006)
capuz_forro = capuz.copy()
capuz_forro.data = capuz.data.copy()
capuz_forro.name = capuz_forro.data.name = "capuz_forro"
bpy.context.scene.collection.objects.link(capuz_forro)
capuz_forro.data.materials.clear()
capuz_forro.data.materials.append(m["tinta_preta"])
deslocar_normal(capuz_forro, lambda c: -0.004)
solidificar(capuz, 0.016)
for ob in (capuz, capuz_forro):
    vestir(ob, corpo)
    transferir_grupos(ob, {P + "LeftArm": P + "LeftShoulder", P + "RightArm": P + "RightShoulder"})
    suavizar_pesos(ob, 3)

# ==========================================================================
# Estola (tiras pretas do pescoço ao cinto, e pontas até o joelho) + ossos
# ==========================================================================
t_sup = arvore(capuz, mozeta, habito_tronco)
X_EST, L_EST, E_EST = 0.082, 0.10, 0.008


def caminho_estola(s):
    """Linha central da estola de um lado (s=+1 esquerda), da nuca ao cinto: [(p, n)]."""
    pts = []
    # canga: por cima do capuz/mozeta, em volta do pescoço (de trás para a frente)
    for k in range(9):
        th = math.radians(150 * k / 8)
        d = Vector((s * math.sin(th) * 1.0, math.cos(th), 0))
        alvo = Vector((0, -0.02, 1.40)) + Vector((d.x * 0.155, d.y * 0.13, 0))
        orig = alvo + d * 0.35 + Vector((0, 0, 0.25))
        hit, nor = raio(t_sup, orig, alvo - orig)
        if hit is None:
            continue
        pts.append((hit, nor))
    # tira da frente: cai reta a partir do ponto mais saliente e volta ao corpo no cinto
    ultimo = None
    zs = [1.40 - (1.40 - 0.99) * i / 22 for i in range(23)]
    for z in zs:
        hit, nor = raio(t_sup, (s * X_EST, -0.8, z), (0, 1, 0))
        y = hit.y if hit else ultimo
        yd = y if ultimo is None else min(y, ultimo)
        ultimo = yd
        w = suave(1.12, 1.01, z)
        pts.append((Vector((s * X_EST, yd + (y - yd) * w, z)), Vector((0, -1, 0))))
    return pts


def fita_caminho(nome, pts, largura, mat, desloc=0.004, alisar_n=3):
    cs = [p for p, _ in pts]
    ns = [n.normalized() for _, n in pts]
    for _ in range(alisar_n):   # suaviza o caminho e as normais
        cs = [cs[0]] + [(cs[i - 1] + cs[i] * 2 + cs[i + 1]) / 4 for i in range(1, len(cs) - 1)] + [cs[-1]]
        ns = [ns[0]] + [((ns[i - 1] + ns[i] * 2 + ns[i + 1]) / 4).normalized()
                        for i in range(1, len(ns) - 1)] + [ns[-1]]
    verts, faces, quadros = [], [], []
    for i, (c, n) in enumerate(zip(cs, ns)):
        t = (cs[min(i + 1, len(cs) - 1)] - cs[max(i - 1, 0)]).normalized()
        w = t.cross(n).normalized()
        n2 = w.cross(t).normalized()
        c2 = c + n2 * desloc
        verts += [c2 - w * largura / 2, c2 + w * largura / 2]
        quadros.append((c2, t, w, n2))
    for i in range(len(cs) - 1):
        faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    return malha(nome, verts, faces, mat), quadros


pts_e = caminho_estola(1)
pts_d = caminho_estola(-1)
pts_estola = list(reversed(pts_d)) + pts_e[1:]
estola, quadros = fita_caminho("estola", pts_estola, L_EST, m["tinta_preta"])
orientar_fora(estola, lambda c: Vector((0, -0.02, c.z)))
solidificar(estola, E_EST)
vestir(estola, corpo)
suavizar_pesos(estola, 4)

# pontas da estola: do cinto até o joelho, sobre a saia, cortadas em V
t_saia = arvore(habito_saia)
pontas = []
for s in (1, -1):
    vs, fs = [], []
    zs = [1.01 - (1.01 - 0.53) * i / 16 for i in range(17)]
    for z in zs:
        for c in (-1, 0, 1):
            x = s * X_EST + c * L_EST / 2
            hit, _ = raio(t_saia, (x, -0.8, z), (0, 1, 0))
            y = (hit.y if hit else -0.2) - 0.012
            vs.append(Vector((x, y, z)))
    for i in range(len(zs) - 1):
        for c in range(2):
            a = i * 3 + c
            fs.append((a, a + 1, a + 4, a + 3))
    base = len(zs) - 1
    vs.append(Vector((s * X_EST, vs[base * 3 + 1].y - 0.003, 0.475)))   # bico do V
    fs.append((base * 3, base * 3 + 1, len(vs) - 1))
    fs.append((base * 3 + 1, base * 3 + 2, len(vs) - 1))
    pontas.append(malha("estola_p", vs, fs, m["tinta_preta"]))
estola_pontas = juntar(pontas, "estola_pontas")
orientar_fora(estola_pontas, lambda c: Vector((0, 0.0, c.z)))
solidificar(estola_pontas, E_EST)
vestir(estola_pontas, habito_saia)       # pesos da SAIA: segue as pernas sem rasgar


def vertebra(nome, c, t, w, n, esc, mat):
    c = Vector(c) + n * 0.006 * esc
    corpo_v = tubo(nome, [c - n * 0.005 * esc, c + n * 0.005 * esc], 0.0115 * esc, mat, lados=10)
    asas = [tubo(nome + "_a", [c + w * k * 0.009 * esc, c + w * k * 0.022 * esc],
                 [0.0045 * esc, 0.0025 * esc], mat, lados=6) for k in (1, -1)]
    espinho = tubo(nome + "_e", [c - t * 0.008 * esc + n * 0.002, c - t * 0.019 * esc + n * 0.003],
                   [0.004 * esc, 0.002 * esc], mat, lados=6)
    return [corpo_v, *asas, espinho]


def falanges_v(nome, c, t, w, n, mat, esc=1.0):
    """Par de falanges atravessadas na tira (arrumação de ossário)."""
    out = []
    for k in (0.65, -0.65):
        base = Vector(c) + t * k * 0.011 * esc + n * 0.006
        out.append(osso_longo(nome, base - w * 0.019 * esc, base + w * 0.019 * esc, 0.0058 * esc, mat))
    return out


def amostrar(quadros, ds, inicio=0.0):
    """Quadros (c, t, w, n) a cada `ds` metros de arco a partir de `inicio`."""
    out, acum, alvo = [], 0.0, inicio
    for i in range(len(quadros) - 1):
        a, b = quadros[i], quadros[i + 1]
        seg = (b[0] - a[0]).length
        while acum + seg >= alvo and seg > 0:
            u = (alvo - acum) / seg
            out.append(tuple(x.lerp(y, u) if j == 0 else x.lerp(y, u).normalized()
                             for j, (x, y) in enumerate(zip(a, b))))
            alvo += ds
        acum += seg
    return out


ossos = []
meio = len(pts_d) - 1   # quadro da nuca (centro de trás)
c, t, w, n = quadros[meio]
ossos += vertebra("vert_nuca", c + n * E_EST, t, w, n, 1.6, m["osso"])
for lado in (1, -1):
    qs = quadros[meio:] if lado == 1 else list(reversed(quadros[:meio + 1]))
    qs = [(c, t if lado == 1 else -t, w if lado == 1 else -w, n) for c, t, w, n in qs]
    pecas_tira = [q for q in amostrar(qs, 0.05, inicio=0.33) if q[0].z > 1.04]
    for j, (c, t, w, n) in enumerate(pecas_tira[:9]):
        tt = -t   # aponta para cima ao longo da tira
        if j % 2 == 0:
            ossos += vertebra(f"vert_{lado}_{j}", c + n * E_EST, tt, w, n, 1.0, m["osso"])
        else:
            ossos += falanges_v(f"fal_{lado}_{j}", c + n * E_EST, tt, w, n, m["osso"])
estola_ossos = juntar(ossos, "estola_ossos")
vestir(estola_ossos, estola)

ossos = []
for s in (1, -1):
    for j, z in enumerate((0.93, 0.83, 0.73, 0.63)):
        hit, _ = raio(t_saia, (s * X_EST, -0.8, z), (0, 1, 0))
        c = Vector((s * X_EST, hit.y - 0.012 - E_EST, z))
        t, w, n = Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, -1, 0))
        if j % 2 == 0:
            ossos += vertebra(f"vp_{s}_{j}", c, t, w, n, 0.9, m["osso"])
        else:
            ossos += falanges_v(f"fp_{s}_{j}", c, t, w, n, m["osso"], 0.9)
    hit, _ = raio(t_saia, (s * X_EST, -0.8, 0.50), (0, 1, 0))
    bico = Vector((s * X_EST, (hit.y if hit else -0.3) - 0.025, 0.478))
    ossos.append(tubo("cordao_p", [bico + Vector((0, 0.004, 0.01)), bico - Vector((0, 0, 0.012))], 0.0015,
                      m["osso"], lados=5))
    ossos.append(osso_longo("fal_pend", bico - Vector((0, 0, 0.012)), bico - Vector((0, 0.004, 0.05)),
                            0.0065, m["osso"]))
estola_ossos_pontas = juntar(ossos, "estola_ossos_pontas")
vestir(estola_ossos_pontas, estola_pontas)

# ==========================================================================
# Pele coberta some (depois de TODAS as zonas, cascas e peças de vestir)
# ==========================================================================
ocultar_pele(corpo, z_tronco | z_pernas | z_necrose | z_pontas_d | z_manchas_e | z_pes_oc)

# ==========================================================================
# Cinto de corda torcida (anel em Hips; pontas seguem a saia)
# ==========================================================================
t_cintura = arvore(habito_tronco, habito_saia, estola, estola_pontas)
Z_CINTO, CINTO_YC, R_CORDA = 1.0, -0.035, 0.013
N_CINTO = 72
rs = []
for k in range(N_CINTO):
    a = 2 * math.pi * k / N_CINTO
    d = Vector((math.sin(a), -math.cos(a), 0))
    r = 0.12
    for z in (Z_CINTO - R_CORDA, Z_CINTO, Z_CINTO + R_CORDA):
        hit, _ = raio(t_cintura, Vector((0, CINTO_YC, z)) + d * 0.6, -d)
        if hit:
            r = max(r, (Vector((hit.x, hit.y - CINTO_YC, 0))).length)
    rs.append(r + R_CORDA * 0.8)
rs = [(rs[k - 1] + 2 * rs[k] + rs[(k + 1) % N_CINTO]) / 4 for k in range(N_CINTO)]


def ponto_anel(a, dr=0.0, z=Z_CINTO):
    k = (a % (2 * math.pi)) / (2 * math.pi) * N_CINTO
    k0 = int(k) % N_CINTO
    f = k - int(k)
    r = rs[k0] * (1 - f) + rs[(k0 + 1) % N_CINTO] * f + dr
    return Vector((r * math.sin(a), CINTO_YC - r * math.cos(a), z))


fios = []
N_PASSOS = 150
for fase in (0.0, math.pi):
    pts = []
    for i in range(N_PASSOS + 1):
        a = 2 * math.pi * i / N_PASSOS
        c = ponto_anel(a)
        rad = Vector((math.sin(a), -math.cos(a), 0))
        ph = fase + 2 * math.pi * i / N_PASSOS * 26
        pts.append(c + (rad * math.cos(ph) + Vector((0, 0, 1)) * math.sin(ph)) * R_CORDA * 0.45)
    fios.append(tubo("fio", pts, R_CORDA * 0.6, m["cinza_mortalha"], lados=6, tampas=False))
A_NO = math.radians(38)       # nó do lado esquerdo-frente
no = ponto_anel(A_NO, 0.012)
fios.append(aplicar_transf(esfera("no", tuple(no), (0.022, 0.016, 0.02), m["cinza_mortalha"],
                                  segmentos=10, aneis=7)))
for j, (dx, comp) in enumerate(((0.012, 0.25), (-0.010, 0.21))):
    p0 = no + Vector((dx, -0.004, -0.012))
    pts = [p0 + Vector((dx * 0.6 * u + 0.01 * math.sin(3 * u), -0.012 * u, -comp * u)) for u in
           [i / 10 for i in range(11)]]
    for i in range(1, len(pts)):        # por fora da saia
        hit, nor = t_saia.find_nearest(pts[i])[:2]
        if hit is not None and (pts[i] - hit).dot(nor) < 0.014:
            pts[i] = hit + nor * 0.014
    fios.append(tubo("ponta", pts, 0.008, m["cinza_mortalha"], lados=6))
    fios.append(aplicar_transf(esfera("no_p", tuple(pts[-1]), (0.012, 0.012, 0.014), m["cinza_mortalha"],
                                      segmentos=8, aneis=6)))
cinto_corda = juntar(fios, "cinto_corda")
vestir(cinto_corda, habito_saia)     # anel = 100% Hips (topo da saia); pontas seguem a perna
Y_FRENTE_CINTO = ponto_anel(0).y

# ==========================================================================
# Crânio pequeno anônimo (lado direito do cinto, Hips) com cordão
# design.json (cranio_cinto): pendurado por um cordão de ~8 cm que CAI NA VERTICAL do
# cinto, crânio encostado na lateral do quadril direito ~(-0,22, -0,03, 0,84), face
# para fora e um pouco para a frente. (O Artista de props refaz o objeto em props.py;
# aqui só a posição.)
# ==========================================================================
t_quadril = arvore(habito_saia, estola_pontas)
cp, _ = cranio("cranio_cinto", m["osso"], escala=0.65, mandibula=False, alvo_tris=900)
cp.data.transform(Matrix.Rotation(math.radians(-70), 4, "Z") @ Matrix.Rotation(math.radians(4), 4, "X"))
centro_cp = Vector((-0.22, -0.03, 0.84))
fora_cp = Vector((centro_cp.x, centro_cp.y - CINTO_YC, 0)).normalized()
for _ in range(40):       # sai na horizontal até encostar na saia com ~6 mm de folga
    pior = min(((Vector(v.co) + centro_cp - hit).dot(nor)
                for v in cp.data.vertices for hit, nor, _, _ in [t_quadril.find_nearest(Vector(v.co) + centro_cp)]
                if hit is not None), default=1)
    if 0.006 <= pior <= 0.009:
        break
    centro_cp += fora_cp * (0.0075 - pior)
cp.data.transform(Matrix.Translation(centro_cp))
cp.data.update()
print("[venancio] crânio do cinto em", tuple(round(c, 3) for c in centro_cp))
# o cordão prende na metade de cima do crânio, no lado que encosta no quadril, e cai
# rente à saia (que só abre ~2 cm entre o cinto e o crânio): fica quase vertical
z_topo_cp = max(v.co.z for v in cp.data.vertices)
topo_cp = min((Vector(v.co) for v in cp.data.vertices if v.co.z > centro_cp.z + 0.025),
              key=lambda q: Vector((q.x, q.y - CINTO_YC)).length)
amarra = ponto_anel(math.atan2(topo_cp.x, -(topo_cp.y - CINTO_YC)), 0.004, Z_CINTO - 0.012)
pts_cordao = []
for k in range(7):
    q = amarra.lerp(topo_cp, k / 6)
    hit, nor = t_quadril.find_nearest(q)[:2]
    if 0 < k < 6 and hit is not None and (q - hit).dot(nor) < 0.005:
        q = hit + nor * 0.005
    pts_cordao.append(q)
cordao = tubo("cordao", pts_cordao, 0.0035, m["cinza_mortalha"], lados=6)
print("[venancio] cordão do crânio: queda", round(amarra.z - topo_cp.z, 3), "m, desvio horizontal",
      round(Vector((amarra.x - topo_cp.x, amarra.y - topo_cp.y)).length, 3), "m")
cranio_cinto = juntar([cp, cordao], "cranio_cinto")
prender(cranio_cinto, arm, P + "Hips")

# ==========================================================================
# Livro dos Defuntos (quadril esquerdo, Hips): capa, miolo, ferragens, runa, luz,
# fita e corrente
# ==========================================================================
# design.json (livro_capa, ratificado): 0,20 x 0,28 x 0,09 m (largura x altura x espessura),
# girado +72° em Z, inclinado ~8° em X, centro ~(+0,23, -0,01, 0,78), a ~7 mm da saia
LW, LT, LH = 0.20, 0.09, 0.28
KL = LW / 0.28      # escala da runa (desenhada para a capa de 0,28 m da 1ª versão)
ROT_LIVRO = math.radians(72)     # capa olhando para fora e para a frente (+X, -Y)
INCL_LIVRO = math.radians(-8)
centro_livro = Vector((0.23, -0.01, 0.78))
n_quadril = Matrix.Rotation(ROT_LIVRO, 3, "Z") @ Vector((0, 1, 0))
for _ in range(4):
    M_inv = (Matrix.Translation(centro_livro) @ Matrix.Rotation(ROT_LIVRO, 4, "Z")
             @ Matrix.Rotation(INCL_LIVRO, 4, "X")).inverted()
    menor = 1.0
    for ob_ in (habito_saia,):
        for v in ob_.data.vertices:
            q = M_inv @ v.co
            if abs(q.x) < LW / 2 + 0.01 and abs(q.z) < LH / 2 + 0.01:
                menor = min(menor, q.y)
    falta = (LT / 2 + 0.007) - menor
    if abs(falta) > 0.001:
        centro_livro -= n_quadril * falta
M_LIVRO = (Matrix.Translation(centro_livro) @ Matrix.Rotation(ROT_LIVRO, 4, "Z")
           @ Matrix.Rotation(INCL_LIVRO, 4, "X"))
print("[venancio] centro do livro:", tuple(round(c, 3) for c in centro_livro))


def no_livro(ob):
    aplicar_transf(ob)
    ob.data.transform(M_LIVRO)
    ob.data.update()
    return ob


def peca_livro(nome, centro, dims, mat, chanfro=0.0):
    return no_livro(caixa(nome, centro, dims, mat, chanfro=chanfro))


EC = 0.015
livro_capa = juntar([
    peca_livro("capa_f", (0.004, -LT / 2 + EC / 2, 0), (LW + 0.008, EC, LH + 0.01), m["tinta_preta"], 0.004),
    peca_livro("capa_t", (0.004, LT / 2 - EC / 2, 0), (LW + 0.008, EC, LH + 0.01), m["tinta_preta"], 0.004),
    no_livro(cilindro("lombada", (-LW / 2 + 0.006, 0, 0), LT / 2, LH + 0.01, m["tinta_preta"], vertices=16)),
], "livro_capa")
livro_miolo = peca_livro("livro_miolo", (0.0, 0, 0), (LW - 0.012, LT - 2 * EC, LH - 0.016), m["osso"])
# ferragens: 4 cantoneiras (frente), 2 tiras na lombada, fecho
cant = []
yf0, yf1 = -LT / 2 - 0.0035, -LT / 2 + 0.002
for sx in (-1, 1):
    for sz in (-1, 1):
        c = (0.004 + sx * (LW / 2 + 0.006), sz * (LH / 2 + 0.007))
        tri = [c, (c[0] - sx * 0.045, c[1]), (c[0], c[1] - sz * 0.045)]
        vs = [(x, yf0, z) for x, z in tri] + [(x, yf1, z) for x, z in tri]
        fs = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
        cant.append(no_livro(malha("cantoneira", vs, fs, m["ferro"], suave=False)))
for zt in (-LH / 2 + 0.05, LH / 2 - 0.05):
    an = torno("tira", [(LT / 2 + 0.002, -0.012), (LT / 2 + 0.004, 0), (LT / 2 + 0.002, 0.012)],
               m["ferro"], lados=16)
    an.data.transform(Matrix.Translation((-LW / 2 + 0.006, 0, zt)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
                      @ Matrix.Rotation(math.pi / 2, 4, "X"))
    # só a meia-volta de fora (lado da lombada)
    bm = bmesh.new()
    bm.from_mesh(an.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x > -LW / 2 + 0.008], context="VERTS")
    bm.to_mesh(an.data)
    bm.free()
    cant.append(no_livro(an))
cant.append(peca_livro("fecho", (LW / 2 + 0.008, 0, 0), (0.012, LT + 0.010, 0.035), m["ferro"], 0.002))
livro_cantoneiras = juntar(cant, "livro_cantoneiras")

# runa: círculo + cruz de braços iguais + V e C latinos entrelaçados (relevo ~1,5 mm)
yr = -LT / 2 - 0.0015
NRM = Vector((0, -1, 0))
cx, cz = 0.010, 0.015
runa = []
runa.append(tubo("r_circ", [Vector((cx + (0.052 * KL) * math.cos(2 * math.pi * k / 40), yr,
                                    cz + (0.052 * KL) * math.sin(2 * math.pi * k / 40))) for k in range(41)],
                 0.0032, m["espectral"], lados=6, achatar=0.45, ref=NRM, tampas=False))
for a, b in (((-(0.052 * KL), 0), ((0.052 * KL), 0)), ((0, -(0.052 * KL)), (0, (0.052 * KL)))):
    runa.append(tubo("r_cruz", [Vector((cx + a[0], yr, cz + a[1])), Vector((cx + b[0], yr, cz + b[1]))],
                     0.0026, m["espectral"], lados=6, achatar=0.45, ref=NRM))
runa.append(tubo("r_v", [Vector((cx - (0.030 * KL), yr, cz + (0.034 * KL))), Vector((cx, yr, cz - (0.036 * KL))),
                         Vector((cx + (0.030 * KL), yr, cz + (0.034 * KL)))], 0.0026, m["espectral"], lados=6,
                 achatar=0.45, ref=NRM))
runa.append(tubo("r_c", [Vector((cx + (0.026 * KL) * math.cos(math.radians(a)), yr, cz + (0.026 * KL) * math.sin(math.radians(a))))
                         for a in range(45, 316, 15)], 0.0026, m["espectral"], lados=6, achatar=0.45, ref=NRM))
livro_runa = juntar([no_livro(o) for o in runa], "livro_runa")

# luz entre as folhas: 3 linhas na borda da frente
x_borda = (LW - 0.012) / 2
livro_luz_folhas = juntar([peca_livro("luz", (x_borda + 0.0008, y, 0), (0.003, 0.0035, LH - 0.07),
                                      m["espectral"]) for y in (-0.026, 0.0, 0.025)], "livro_luz_folhas")

# fita marcadora: pende da borda de baixo, levemente para fora
a_fita = M_LIVRO @ Vector((0.05, 0.0, -LH / 2 + 0.005))
b_fita = a_fita + Vector((0.03, -0.02, -0.19))
livro_fita = fita("livro_fita", tuple(a_fita), tuple(b_fita), 0.025, 0.004, (0.94, -0.34, 0),
                  m["vermelho_rubrica"])
aplicar_transf(livro_fita)

# corrente: elos alternados em arco caído do cinto ao canto de cima do livro + elo partido


def elos_curva(curva, n_elos, r_maior=0.018, r_menor=0.005):
    compr = sum((curva[i + 1] - curva[i]).length for i in range(len(curva) - 1))
    passo = compr / n_elos
    elos, acum, alvo_s = [], 0.0, passo / 2
    for j in range(len(curva) - 1):
        seg = (curva[j + 1] - curva[j]).length
        while acum + seg >= alvo_s and len(elos) < n_elos:
            u = (alvo_s - acum) / seg
            p = curva[j].lerp(curva[j + 1], u)
            t = (curva[j + 1] - curva[j]).normalized()
            b = t.cross(Vector((0, 0, 1)))
            if b.length < 1e-4:
                b = Vector((1, 0, 0))
            b.normalize()
            if len(elos) % 2:
                b = t.cross(b).normalized()
            ax = t.cross(b).normalized()
            el = toro_baixo("elo", (0, 0, 0), r_maior, r_menor, m["ferro"])
            el.data.transform(Matrix.Diagonal((max(1.0, (passo + 0.012) / (2 * r_maior)), 1.0, 1.0, 1.0)))
            el.data.transform(matriz_eixos(t, b, ax, p))
            elos.append(el)
            alvo_s += passo
        acum += seg
    return elos


p0 = ponto_anel(math.radians(52), 0.006, Z_CINTO - 0.014)
p2 = M_LIVRO @ Vector((-LW / 2 + 0.03, -LT / 2 - 0.004, LH / 2 - 0.01))
p1 = (p0 + p2) / 2 + Vector((0, -0.04, 0))
p1.z = 2 * 0.89 - (p0.z + p2.z) / 2
curva = [p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t for t in [i / 200 for i in range(201)]]
elos = elos_curva(curva, 11)
ce = M_LIVRO @ Vector((LW / 2 + 0.012, -0.01, -0.02))
partido = toro_baixo("elo_partido", (0, 0, 0), 0.018, 0.005, m["ferro"], seg=14)
bm = bmesh.new()
bm.from_mesh(partido.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x > 0.012 and abs(v.co.y) < 0.008], context="VERTS")
bm.to_mesh(partido.data)
bm.free()
partido.data.transform(matriz_eixos(Vector((0, 0, -1)), Vector((0.5, -0.87, 0)), Vector((0.87, 0.5, 0)), ce))
corrente = juntar(elos + [partido], "corrente")

for ob in (livro_capa, livro_miolo, livro_cantoneiras, livro_runa, livro_luz_folhas, livro_fita, corrente):
    prender(ob, arm, P + "Hips")

# ==========================================================================
# Tinteiro de chifre (frente-direita do cinto) + luz + pena
# design.json (tinteiro_chifre): boca em ~(-0,16, -0,12, 0,96), ~-50° no anel do cinto,
# ponta descendo e curvando para a frente e para fora (nunca para trás, onde fica o
# crânio). Só a posição: o Artista de props refaz o objeto em props.py.
# ==========================================================================
boca = Vector((-0.16, -0.12, 0.96))
A_TINT = math.atan2(boca.x, -(boca.y - CINTO_YC))
fora_t = Vector((math.sin(A_TINT), -math.cos(A_TINT), 0))
frente_t = Vector((0, -1, 0))
curva_chifre = [boca + fora_t * o + frente_t * f + Vector((0, 0, dz)) for o, f, dz in
                ((0, 0, 0), (0.003, 0.002, -0.035), (0.008, 0.008, -0.075), (0.014, 0.020, -0.105),
                 (0.018, 0.038, -0.118), (0.020, 0.055, -0.112))]
chifre = tubo("chifre", curva_chifre, [0.031, 0.028, 0.022, 0.016, 0.010, 0.004], m["tinta_preta"],
              lados=14, tampas=True)
aro = toro_baixo("aro", tuple(boca), 0.032, 0.004, m["ferro"], seg=20)
topo_tira = ponto_anel(A_TINT, 0.004, Z_CINTO)
tira = aplicar_transf(fita("tira", tuple(topo_tira), tuple(boca - fora_t * 0.026), 0.012, 0.003,
                           tuple(fora_t), m["tinta_preta"]))
tinteiro_luz = aplicar_transf(esfera("tinteiro_luz", tuple(boca + Vector((0, 0, 0.002))), (0.027, 0.027, 0.008),
                                     m["espectral"], segmentos=16, aneis=8))
base_pena = boca + Vector((0.0, 0.0, -0.03))
# quase vertical, ~15° para fora (-X) e ~10° para a frente
dir_pena = Vector((-math.sin(math.radians(15)), -math.sin(math.radians(10)), 1.0)).normalized()
calamo = tubo("pena_c", [base_pena, base_pena + dir_pena * 0.08], [0.003, 0.0025], m["osso"], lados=6)
vex = [base_pena + dir_pena * (0.07 + 0.15 * k / 8) for k in range(9)]
lg = [0.005, 0.014, 0.018, 0.019, 0.019, 0.018, 0.015, 0.010, 0.002]
vexilo = tubo("pena_v", vex, lg, m["osso"], lados=8, achatar=0.15, ref=Vector((0, 0, 1)).cross(dir_pena))
pena = juntar([calamo, vexilo], "pena")
tinteiro_chifre = juntar([chifre, aro, tira], "tinteiro_chifre")
tinteiro = [tinteiro_chifre, tinteiro_luz, pena]
for _ in range(30):        # o conjunto sai para fora até ter folga da saia e da estola
    pior = min(((v.co - hit).dot(nor) for v in tinteiro_chifre.data.vertices
                for hit, nor, _, _ in [t_quadril.find_nearest(v.co)] if hit is not None), default=1)
    if pior >= 0.006:
        break
    for ob in tinteiro:
        ob.data.transform(Matrix.Translation(fora_t * (0.006 - pior + 0.001)))
        ob.data.update()
_c_t = sum((v.co for v in tinteiro_luz.data.vertices), Vector()) / len(tinteiro_luz.data.vertices)
_folga_cr = min((v.co - w.co).length for v in tinteiro_chifre.data.vertices for w in list(cranio_cinto.data.vertices)[::3])
print("[venancio] boca do tinteiro em", tuple(round(c, 3) for c in _c_t), "| folga até o crânio:",
      round(_folga_cr, 3), "m")
for ob in tinteiro:
    prender(ob, arm, P + "Hips")

# ==========================================================================
# Cajado reto com o crânio do Abade Ourique e a campainha (RightHand):
# modelado no lugar certo NA POSE e levado ao descanso pela inversa do osso
# ==========================================================================
posar(arm, POSE)
pb_mao = arm.pose.bones[P + "RightHand"]
eixo = (pb_mao.matrix.to_3x3() @ Vector((0, 0, 1))).normalized()
if eixo.z < 0:
    eixo = -eixo


def _circ(a, b, c):
    ab, ac = b - a, c - a
    n = ab.cross(ac)
    return a + (n.cross(ab) * ac.length_squared + ac.cross(n) * ab.length_squared) / (2 * n.length_squared)


pts_dedo = [arm.pose.bones[P + "RightHandMiddle1"].head, arm.pose.bones[P + "RightHandMiddle2"].head,
            arm.pose.bones[P + "RightHandMiddle3"].tail]
punho = _circ(*[p.copy() for p in pts_dedo])
punho = punho - eixo * (punho - pts_dedo[0]).dot(eixo)
print("[venancio] punho:", tuple(round(c, 3) for c in punho), "eixo:", tuple(round(c, 3) for c in eixo))
Z_TOPO_HASTE = 1.82
base_c = punho + eixo * ((0.0 - punho.z) / eixo.z)
topo_h = punho + eixo * ((Z_TOPO_HASTE - punho.z) / eixo.z)
n_pts = 36
pts_h = [base_c.lerp(topo_h, i / (n_pts - 1)) for i in range(n_pts)]
r_h = []
for i, p in enumerate(pts_h):
    r = 0.022 + 0.0015 * math.sin(i * 1.7)
    for zn in (0.55, 1.25, 1.55):        # nós da madeira
        r += 0.006 * math.exp(-((p.z - zn) / 0.025) ** 2)
    r_h.append(r)
cajado_haste = tubo("cajado_haste", pts_h, r_h, m["tinta_preta"], lados=12)
cajado_ponteira = tubo("cajado_ponteira", [base_c, base_c + eixo * 0.06], [0.026, 0.026], m["ferro"], lados=12)
# crânio: base apoiada no topo da haste, face para a frente e ~10° para baixo
frente = Vector((0, -1, 0))
frente = (frente - frente.dot(eixo) * eixo).normalized()
lado_x = frente.cross(eixo).normalized() * -1
M_CR = (matriz_eixos(lado_x, -frente, eixo, topo_h + eixo * 0.088 + frente * 0.005)
        @ Matrix.Rotation(math.radians(10), 4, "X"))
cr, mand = cranio("cranio_abade", m["osso"], 1.0, True, alvo_tris=1700)
cranio_abade = juntar([cr, mand], "cranio_abade")
cranio_abade.data.transform(M_CR)
orb = [aplicar_transf(esfera("orb", (s * 0.029, -0.063, -0.004), (0.0125, 0.007, 0.0115), m["espectral"],
                             segmentos=12, aneis=8)) for s in (1, -1)]
cranio_abade_orbitas = juntar(orb, "cranio_abade_orbitas")
cranio_abade_orbitas.data.transform(M_CR)
# amarras: voltas de couro no topo da haste e tiras subindo pelas têmporas
t_cr = arvore(cranio_abade)
am = []
for k in range(5):
    zt = topo_h - eixo * (0.012 + 0.018 * k)
    an = toro_baixo("amarra", (0, 0, 0), 0.025, 0.0045, m["tinta_preta"], seg=16)
    an.data.transform(Matrix.Diagonal((1, 1, 0.7, 1)))
    an.data.transform(matriz_eixos(lado_x, -frente, eixo, zt) @ Matrix.Rotation(math.radians(8 * (k % 2) - 4), 4, "X"))
    am.append(an)
for s in (1, -1):
    pts = []
    for loc in ((s * 0.012, 0.010, -0.092), (s * 0.045, 0.004, -0.062), (s * 0.068, -0.004, -0.020),
                (s * 0.072, 0.000, 0.020), (s * 0.060, 0.004, 0.065), (s * 0.030, 0.008, 0.098),
                (0.0, 0.010, 0.106)):
        p = M_CR @ Vector(loc)
        hit, nor, _, _ = t_cr.find_nearest(p)
        pts.append(hit + nor * 0.004 if hit is not None else p)
    pts.insert(0, topo_h + lado_x * s * 0.02 - eixo * 0.01)
    am.append(tubo("tira_couro", pts, 0.0042, m["tinta_preta"], lados=6, achatar=0.5, ref=(0, 0, 1)))
cajado_amarras = juntar(am, "cajado_amarras")
# campainha de ferro: 3 elos sob o queixo, argola, sino e badalo
queixo = M_CR @ Vector((0, -0.060, -0.100))
curva = [queixo + Vector((0, 0, -0.07 * i / 20)) for i in range(21)]
el_c = elos_curva(curva, 3, 0.012, 0.0032)
topo_sino = queixo + Vector((0, 0, -0.085))
argola = toro_baixo("argola", tuple(topo_sino + Vector((0, 0, 0.011))), 0.010, 0.003, m["ferro"],
                    rot=(math.pi / 2, 0, 0))
sino = torno("sino", [(0.0, 0.0), (0.017, -0.002), (0.028, -0.011), (0.031, -0.028), (0.034, -0.055),
                      (0.042, -0.075), (0.050, -0.086), (0.052, -0.091), (0.046, -0.093), (0.043, -0.087)],
             m["ferro"], lados=24)
sino.data.transform(Matrix.Translation(topo_sino))
badalo = aplicar_transf(esfera("badalo", tuple(topo_sino + Vector((0, 0, -0.084))), 0.011, m["ferro"],
                               segmentos=10, aneis=6))
haste_b = tubo("haste_b", [topo_sino + Vector((0, 0, -0.005)), topo_sino + Vector((0, 0, -0.075))], 0.0025,
               m["ferro"], lados=6)
campainha = juntar(el_c + [argola, sino, badalo, haste_b], "campainha")
pecas_cajado = [cajado_haste, cajado_ponteira, cranio_abade, cranio_abade_orbitas, cajado_amarras, campainha]
print("[venancio] topo do crânio do abade:", round(max((M_CR @ Vector((0, 0, 0.102))).z, 0), 3))

# ==========================================================================
# Rosário de ossos (punho esquerdo; o fio pende na pose) e almas
# ==========================================================================
M_ME = matriz_osso(P + "LeftHand")
pb_me = arm.pose.bones[P + "LeftHand"]
y_mao = (pb_me.tail - pb_me.head).normalized()
x_mao = (pb_me.matrix.to_3x3() @ Vector((1, 0, 0))).normalized()     # lado da palma
z_mao = y_mao.cross(x_mao).normalized()
contas = []
centro_punho = pb_me.head + y_mao * 0.018
for volta, (dy, ra, rb) in enumerate(((0.0, 0.047, 0.032), (0.014, 0.050, 0.035))):
    n_c = 17
    for k in range(n_c):
        a = 2 * math.pi * (k + 0.5 * volta) / n_c
        p = centro_punho + y_mao * (dy + 0.006 * math.sin(a)) + z_mao * ra * math.cos(a) + x_mao * rb * math.sin(a)
        if k % 3 == 2:
            contas.append(osso_longo("fal_r", p - (z_mao * -math.sin(a) + x_mao * math.cos(a)) * 0.006,
                                     p + (z_mao * -math.sin(a) + x_mao * math.cos(a)) * 0.006, 0.0042, m["osso"]))
        else:
            contas.append(aplicar_transf(esfera("conta", tuple(p), 0.0058, m["osso"], segmentos=8, aneis=5)))
inicio = centro_punho + y_mao * 0.008 + x_mao * 0.035 + z_mao * 0.01
pts_fio = [inicio + Vector((0.035 * u, 0.025 * u * u, -0.28 * u)) for u in [i / 20 for i in range(21)]]
for i, p in enumerate(pts_fio[1:-1]):
    if i % 3 == 1:
        d = (pts_fio[i + 2] - pts_fio[i]).normalized()
        contas.append(tubo("vert_r", [p - d * 0.004, p + d * 0.004], 0.0062, m["osso"], lados=8))
    else:
        contas.append(aplicar_transf(esfera("conta", tuple(p), 0.0055, m["osso"], segmentos=8, aneis=5)))
fim = pts_fio[-1]
contas.append(osso_longo("fal_fim", fim, fim + Vector((0.004, 0.0, -0.045)), 0.0075, m["osso"]))
rosario = juntar(contas, "rosario")

# alma do chamado: ~22 cm abaixo da palma, subindo para ela
palma = pb_me.head + y_mao * 0.06 + x_mao * 0.02
alma_chamada = chama("alma_chamada", palma + Vector((0, -0.02, -0.20 - 0.07)), 0.14, m["espectral"], seed=1)
alma_ombro = chama("alma_ombro", Vector((0.38, 0.15, 1.58)), 0.09, m["espectral"], seed=2,
                   eixo=(0.25, 0.1, 1), rastro=0.06)
alma_cranio = chama("alma_cranio", Vector((-0.22, -0.05, 1.95)), 0.07, m["espectral"], seed=3,
                    eixo=(-0.2, 0, 1), rastro=0.05, linguas=1)
M_SP2 = matriz_osso(P + "Spine2")
M_HEAD = matriz_osso(P + "Head")
M_MD = matriz_osso(P + "RightHand")
pose_descanso(arm)
for ob, mt in ((alma_ombro, M_SP2), (alma_cranio, M_HEAD)):
    para_descanso([ob], None, mt)
para_descanso([rosario, alma_chamada], None, M_ME)
para_descanso(pecas_cajado, None, M_MD)
for ob in pecas_cajado:
    prender(ob, arm, P + "RightHand")
prender(rosario, arm, P + "LeftHand")
prender(alma_chamada, arm, P + "LeftHand")
prender(alma_ombro, arm, P + "Spine2")
prender(alma_cranio, arm, P + "Head")
alma_chao = chama("alma_chao", Vector((0.30, -0.45, 0.17)), 0.10, m["espectral"], seed=4, rastro=0.06)
alma_baixa = chama("alma_baixa", Vector((-0.30, 0.25, 0.46)), 0.08, m["espectral"], seed=5, rastro=0.05)
prender(alma_chao, arm, P + "Hips")
prender(alma_baixa, arm, P + "Hips")

# ==========================================================================
# Veias acesas: antebraço e dorso da mão direitos (sobre a casca de necrose)
# ==========================================================================
t_nec = arvore(mao_direita_necrose)
EIXO_Y, EIXO_Z = -0.016, 1.379
XW = arm.data.bones[P + "RightHand"].head_local.x


def veia(x0, x1, ang0, deriva, raio0, n=16, semente=0):
    r = random.Random(semente)
    pts, rs_ = [], []
    fase = r.uniform(0, 6)
    for i in range(n):
        u = i / (n - 1)
        x = x0 + (x1 - x0) * u
        a = math.radians(ang0 + deriva * u + 9 * math.sin(fase + u * 7))
        d = Vector((0, -math.sin(a), math.cos(a)))       # 0° = em cima, 90° = frente
        c = Vector((x, EIXO_Y, EIXO_Z))
        hit, nor = raio(t_nec, c + d * 0.2, -d)
        if hit is None:
            continue
        pts.append(hit + nor * (0.001 + raio0 * 0.6))
        rs_.append(raio0 * (1 - 0.55 * u))
    return pts, rs_


partes_v = []
X_FIM = XW + (XE - XW) * 0.75
for j, (ang, der) in enumerate(((15, -20), (70, 15), (-35, 10))):
    pts, rs_ = veia(XW - 0.005, X_FIM, ang, der, 0.0015, semente=j)
    partes_v.append(tubo(f"veia{j}", pts, rs_, m["espectral"], lados=6))
    for b in range(2 if j == 0 else 1):
        i0 = len(pts) // 3 + b * len(pts) // 3
        xb = pts[i0].x
        a0 = ang + der * ((xb - XW) / (X_FIM - XW)) + (25 if b == 0 else -28)
        pb_, rb_ = veia(xb, xb + (XE - XW) * 0.18, a0 - (25 if b == 0 else -28), (40 if b == 0 else -45),
                        0.0011, n=8, semente=10 + j * 3 + b)
        partes_v.append(tubo(f"ramo{j}{b}", pb_, rb_, m["espectral"], lados=6))
veias_antebraco = juntar(partes_v, "veias_antebraco")
prender(veias_antebraco, arm, P + "RightForeArm")

partes_v = []
for j, dy in enumerate((-0.018, 0.0, 0.017)):
    pts = []
    for i in range(9):
        u = i / 8
        x = XW - 0.004 - 0.06 * u
        y = EIXO_Y + dy + 0.006 * math.sin(u * 5 + j)
        hit, nor = raio(t_nec, (x, y, EIXO_Z + 0.2), (0, 0, -1))
        if hit is not None:
            pts.append(hit + nor * 0.0018)
    partes_v.append(tubo(f"vm{j}", pts, [0.0013 * (1 - 0.5 * i / max(1, len(pts) - 1)) for i in range(len(pts))],
                         m["espectral"], lados=6))
veias_mao = juntar(partes_v, "veias_mao")
prender(veias_mao, arm, P + "RightHand")

# transformações de objeto aplicadas na malha (tudo com matriz identidade)
for ob in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
    if ob.matrix_world != Matrix.Identity(4) and ob.parent is None:
        aplicar_transf(ob)

total = 0
for ob in sorted([o for o in bpy.context.scene.objects if o.type == "MESH"], key=lambda o: -tris(o)):
    total += tris(ob)
    print(f"[venancio] {ob.name:24s} {tris(ob):6d}")
print("[venancio] TOTAL triângulos:", total)

# ==========================================================================
# Saídas (GLB + FBX + renders)
# ==========================================================================
# pose de teste padrão do estúdio + punho direito pronado: com o cotovelo dobrado
# para cima o cajado apontaria o crânio para a frente do rosto e esconderia a
# cabeça na câmera do rig_teste (o punho também entra no teste de deformação)
TESTE = {**POSE_TESTE, P + "RightHand": (0, -60, 0)}
if RAPIDO:
    pasta = pathlib.Path(RAPIDO)
    posar(arm, POSE)
    bl.renderizar_preview(pasta / "rap_preview.png", resolucao=700, amostras=16)

    def close(nome, alvo, tam, az=30, el=12):
        cam, mira = bl._camera(Vector(alvo), 4, az, el, tam)
        mundo = bpy.data.worlds.new("m")
        mundo.use_nodes = True
        mundo.node_tree.nodes["Background"].inputs["Color"].default_value = hex_para_linear("#E9E6E1")
        mundo.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8
        bpy.context.scene.world = mundo
        luzes = []
        for rot, forca in (((50, 0, 35), 2.6), ((60, 0, -50), 1.2), ((-60, 0, 160), 2.5)):
            bpy.ops.object.light_add(type="SUN", rotation=tuple(math.radians(r) for r in rot))
            bpy.context.object.data.energy = forca
            luzes.append(bpy.context.object)
        bl._render(pasta / f"rap_{nome}.png", 500, 16)
        bl._limpa([cam, mira, *luzes])
    cab = arm.pose.bones[P + "Head"]
    dg = bpy.context.evaluated_depsgraph_get()
    ev = corpo.evaluated_get(dg)
    me_ev = ev.to_mesh()
    idx_o = {i for p_ in corpo.data.polygons if p_.material_index == 1 for i in p_.vertices}
    print("[olho] vertices de olho:", len(idx_o), len(me_ev.vertices), len(corpo.data.vertices))
    for s_ in (1, -1):
        pts_o = [me_ev.vertices[i].co.copy() for i in idx_o if me_ev.vertices[i].co.x * s_ > 0]
        c_o = sum(pts_o, Vector()) / len(pts_o)
        frente_o = min(pts_o, key=lambda q: q.y)
        for az_, el_ in ((0, 0), (0, 12), (30, 12), (10, 12)):
            a_, e_ = math.radians(az_), math.radians(el_)
            d_ = Vector((math.sin(a_) * math.cos(e_), -math.cos(a_) * math.cos(e_), math.sin(e_)))
            ok, loc_, nor_, idx_, ob_, _ = bpy.context.scene.ray_cast(dg, frente_o + d_ * 0.004, d_)
            print(f"[olho {s_}] az {az_} el {el_}: ", ob_.name if ok else "VISIVEL", tuple(round(c, 3) for c in frente_o))
    ev.to_mesh_clear()
    close("rosto", cab.head + (cab.tail - cab.head) * 0.5, 0.45, az=10)
    close("rosto30", cab.head + (cab.tail - cab.head) * 0.5, 0.35, az=30)
    for o in (capuz, capuz_forro):
        o.hide_render = True
    close("rosto_nu", cab.head + (cab.tail - cab.head) * 0.5, 0.3, az=10)
    for o in (capuz, capuz_forro):
        o.hide_render = False
    close("cajado", topo_h + Vector((0, 0, 0.05)), 0.5)
    close("mao", arm.pose.bones[P + "RightHand"].head, 0.4, az=-30)
    close("esq", arm.pose.bones[P + "LeftHand"].head + Vector((0, 0, -0.15)), 0.6, az=60)
    for az_p in (30, -40):
        close(f"pes{az_p}", Vector((0, -0.08, 0.08)), 0.55, az=az_p, el=20)
    for az_c in (-35, -90, 0):
        close(f"cinto_d{az_c}", Vector((-0.24, -0.08, 0.98)), 0.5, az=az_c, el=8)
    dg = bpy.context.evaluated_depsgraph_get()

    def _pts(o):
        e_ = o.evaluated_get(dg)
        me_ = e_.to_mesh()
        r_ = [e_.matrix_world @ v.co for v in me_.vertices]
        e_.to_mesh_clear()
        return r_
    _pp = _pts(pena)
    _ant = [q for o in (corpo, manga_direita, mao_direita_necrose) for q in _pts(o)]
    print("[venancio] pena x braço direito (pose): menor distância",
          round(min(min((a - b).length for b in _ant[::4]) for a in _pp[::2]), 3), "m")
    bl.renderizar_silhueta(pasta / "rap_silhueta.png", resolucao=400)
    posar(arm, {**POSE, **TESTE})
    bl.renderizar_preview(pasta / "rap_rig.png", resolucao=600, amostras=12, azimute=35)
    pose_descanso(arm)
    bl.renderizar_preview(pasta / "rap_tpose.png", resolucao=600, amostras=12, azimute=20)
else:
    gerar_saidas_rig(AQUI, design["nome"], arm, pose=POSE, pose_teste=TESTE)
