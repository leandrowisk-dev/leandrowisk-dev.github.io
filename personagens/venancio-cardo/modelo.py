"""Modelo 3D de Venâncio Cardo. Rodar: python3 personagens/venancio-cardo/modelo.py

Necromante medieval: humano realista (MakeHuman) com esqueleto Mixamo em T-pose,
roupas em casca/vestir e acessórios presos aos ossos. Ver modelo.md.

Saem 5 malhas (rodada de otimização): corpo, roupa, cajado, acessorios e almas, com
um material por face. O atributo de vértice "peca" e a propriedade ob["pecas"]
dizem de que peça do design.json veio cada vértice (ver modelo.md, "Malhas").

Variável de ambiente opcional (só para desenvolvimento):
  VENANCIO_RAPIDO=<pasta>  não exporta nem registra iteração; renderiza um preview
                           rápido e closes (rosto, mão, crânio) nessa pasta.
  VENANCIO_GLB=<arquivo>   só o .glb com a ação idle-loop (sem FBX, renders nem
                           iteração), para comparar em pose na luz do three.js.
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
sys.path.insert(0, str(AQUI))
import props as PR          # setor Props (props.py) e o helper de variantes PR.mat
import simular_pano as SP   # pano simulado (offline): base comum e leitura dos .npz
import pano as PN           # estudio/pano.py: métricas e atributos do pano
import json

P = "mixamorig:"
DEDOS = ("Thumb", "Index", "Middle", "Ring", "Pinky")
RAPIDO = os.environ.get("VENANCIO_RAPIDO")
SO_GLB = os.environ.get("VENANCIO_GLB")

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


def raio(t, origem, direcao):
    loc, nor, _, _ = t.ray_cast(Vector(origem), Vector(direcao).normalized())
    return loc, nor


def suave(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def matriz_osso(nome_osso):
    """Matriz (pose atual) que leva o descanso ao mundo para o que segue o osso."""
    pb = arm.pose.bones[nome_osso]
    return pb.matrix @ arm.data.bones[nome_osso].matrix_local.inverted()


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


# ==========================================================================
# Corpo (malha única MakeHuman + esqueleto Mixamo), T-pose
# ==========================================================================
corpo, arm = criar_humano(design["humano"], m["pele"], olhos=m["olhos"],
                          altura_m=design["altura_m"])
tpose(arm)
# Olhos acesos mais visíveis sob o capuz (Diretor, render #6): globos 12% maiores e
# 1,5 mm à frente (simular_pano.ajustar_olhos, o mesmo do pano: entra no hash). A
# emissão (16) vem do design.json (materiais.olhos.emissao, ratificada pelo Designer)
SP.ajustar_olhos(corpo)
EMISSAO_OLHOS = design["materiais"]["olhos"]["emissao"]
m["olhos"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = EMISSAO_OLHOS
print("[venancio] emissão dos olhos:", EMISSAO_OLHOS)
CO = [v.co.copy() for v in corpo.data.vertices]  # descanso (mundo = identidade)
# Pose do design.json. Pega do cajado (render #13): o design dá as falanges da mão
# direita em Z (indicador 30/40/30, médio 32/45/32, anelar 34/44/25, mínimo 20/25/30) e
# o polegar (Thumb1 [-20,0,0]); o ajuste fino é de até ±5° por falange e ±10° por eixo
# no polegar. Os ajustes abaixo foram medidos (folga mão × haste, pele + cascas, ±7 cm)
# e estão em modelo.md, seção "Pega do cajado". A haste é ancorada no osso RightHand
# (props.PEGA_NO_OSSO): mexer nos dedos não move o cajado.
AJUSTE_PEGA = {"Index": (2, -5, -5), "Middle": (5, 1, -3), "Ring": (-3, -1, 0),
               "Pinky": (-3, -2, -1)}
AJUSTE_POLEGAR = {"Thumb1": (-10, 0, -10), "Thumb2": (0, 0, -10), "Thumb3": (0, 0, -10)}  # XYZ
POSE = {k: list(v) for k, v in design["pose_apresentacao"].items()}
for _dedo, _deltas in AJUSTE_PEGA.items():
    for _k, _dz in enumerate(_deltas, 1):
        assert abs(_dz) <= 5, "acima de ±5° por falange o ajuste volta ao Designer"
        POSE[P + f"RightHand{_dedo}{_k}"][2] += _dz
for _f, _deltas in AJUSTE_POLEGAR.items():
    _alvo = POSE.setdefault(P + f"RightHand{_f}", [0, 0, 0])
    for _i, _d in enumerate(_deltas):
        assert abs(_d) <= 10, "acima de ±10° no polegar o ajuste volta ao Designer"
        _alvo[_i] += _d
print("[venancio] pega, Z final das falanges 1/2/3:",
      {d: [POSE[P + f"RightHand{d}{k}"][2] for k in (1, 2, 3)] for d in AJUSTE_PEGA},
      "polegar XYZ:", {f: POSE[P + f"RightHand{f}"] for f in AJUSTE_POLEGAR})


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
# Túnica justa (4,5 mm, sem o braço direito), manga direita justa até 4 cm acima
# do cotovelo e meias: a MESMA base que o simular_pano.py usou de colisor
# (simular_pano.base). O hash dela confere com o pano/receita.json.
BASE = SP.base(corpo, arm, m["habito"])
habito_tronco, manga_direita, meias = BASE["tronco"], BASE["manga_d"], BASE["meias"]
z_tronco = BASE["z_tronco"] | BASE["z_manga_d"]        # pele coberta pela túnica + manga direita
z_braco_d = zona(corpo, [P + "RightArm", P + "RightForeArm", P + "RightHand"]
                 + [P + f"RightHand{d}{k}" for d in DEDOS for k in (1, 2, 3)])
z_pontas_d = zona(corpo, [P + f"RightHand{d}3" for d in DEDOS])
z_necrose = {i for i in z_braco_d if CO[i].x < XE + 0.06} - z_pontas_d - BASE["z_manga_d"]
z_manchas_e = zona(corpo, [P + f"LeftHand{d}3" for d in ("Thumb", "Index", "Middle")])
z_pernas = BASE["z_pernas"]
z_pes = zona(corpo, [P + s + o for s in ("Left", "Right") for o in ("Foot", "ToeBase", "Leg")],
             limite=0.4, zmax=0.16)
# Pele dos pés: tudo fica dentro de pes_panos. Só um remendo de sola (até 4 mm acima
# do ponto mais baixo) fica, para a altura do corpo continuar medindo do chão.
Z_SOLA = min(CO[i].z for i in z_pes)
z_pes_oc = {i for i in z_pes if CO[i].z > Z_SOLA + 0.004}
Z_BOCA = 1.522
z_barba = {i for i, c in enumerate(CO)
           if W_CABECA[i] > 0.5 and i not in OLHOS and 1.476 <= c.z <= NARIZ.z - 0.016
           and c.y < -0.062 and abs(c.x) < 0.075
           and not (abs(c.x) < 0.032 and 1.503 < c.z < 1.548 and c.y < -0.10)}
# faixa do braço direito: 2 voltas, de 6 a 2 cm acima do cotovelo (a 1ª sobre a
# borda crua da manga, a 2ª na pele)
z_faixa = [{i for i in zona(corpo, [P + "RightArm", P + "RightForeArm"], limite=0.2)
            if XE + a <= CO[i].x <= XE + b} for a, b in ((0.042, 0.060), (0.020, 0.037))]
# ==========================================================================
# Cascas (roupas justas, de dentro para fora) — sem ocultar ainda
# ==========================================================================

def bota_de_pano(nome, mat, vertices, z_topo=0.16, folga=0.006, fechar=0.012, voxel=0.0095, decimar=0.45):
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
    # otimização: o voxel deixa a malha densa e uniforme; o pé é pequeno na tela e
    # "calmo" no design, então metade dos triângulos basta (a forma vem do alisar)
    dec = ob.modifiers.new("dec", "DECIMATE")
    dec.ratio = decimar
    aplicar_mod(ob, dec)
    alisar(ob, 10)
    afastar(ob, [corpo], folga=folga - 0.001)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    for p_ in ob.data.polygons:
        p_.use_smooth = True
    return ob


def faixas_de_pano(base, mat, espessura=0.0055, largura=0.026, folga=0.0012, n=28):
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


# Mão direita necrosada, pontas e manchas de tinta: ZONAS DE MATERIAL no próprio corpo
# (rodada de otimização; antes eram 3 cascas de 1 mm sobre a pele oculta: mesma
# aparência, 3 malhas a menos e sem pele embaixo). As cascas abaixo são temporárias:
# só servem de superfície de referência para a pega do cajado e para as veias.
_tmp_necrose = casca(corpo, "_tmp_necrose", m["necrose"], z_necrose, afastamento=0.001)
_tmp_pontas = casca(corpo, "_tmp_pontas", m["necrose"], z_pontas_d, afastamento=0.0012)


def pintar_zona(ob, vertices, mat, maioria=False):
    """Material `mat` nas faces com todos os vértices na zona (ou a maioria)."""
    nomes = [mm.name if mm else None for mm in ob.data.materials]
    if mat.name not in nomes:
        ob.data.materials.append(mat)
        nomes.append(mat.name)
    idx = nomes.index(mat.name)
    n = 0
    for p in ob.data.polygons:
        if p.material_index == 1:        # olhos
            continue
        dentro = sum(1 for i in p.vertices if i in vertices)
        if dentro == len(p.vertices) or (maioria and dentro * 2 > len(p.vertices)):
            p.material_index = idx
            n += 1
    return n


pintar_zona(corpo, z_necrose, m["necrose"])
pintar_zona(corpo, z_pontas_d, PR.mat(m, "tinta_preta__pele"), maioria=True)
pintar_zona(corpo, z_manchas_e, PR.mat(m, "tinta_preta__pele"))
barba = casca(corpo, "barba", PR.mat(m, "cinza_mortalha__pelo"), z_barba, afastamento=0.002)

# ==========================================================================
# Faixa de mortalha no braço direito (casca, 2 voltas) + nozinho e 2 pontas
# ==========================================================================
M_FAIXA = m["cinza_mortalha"]
_voltas = [casca(corpo, f"_faixa{k}", M_FAIXA, z, afastamento=0.0085) for k, z in enumerate(z_faixa)]
_eixo_bd = lambda x: Vector((x, -0.016, 1.379))  # noqa: E731  (eixo do braço direito em T-pose)
_t_faixa = arvore(*_voltas)
_xn = XE + 0.05
_hit, _nor = raio(_t_faixa, _eixo_bd(_xn) + Vector((0, -0.35, 0.35)), Vector((0, 1, -1)).normalized())
_no_f = (_hit if _hit is not None else _eixo_bd(_xn) + Vector((0, -0.04, 0.04))) + Vector((0, -0.003, 0.003))
_partes_f = [aplicar_transf(esfera("no_faixa", tuple(_no_f), (0.011, 0.009, 0.009), M_FAIXA,
                                   segmentos=8, aneis=6))]
for _k, (_dx, _l) in enumerate(((0.012, 0.055), (-0.004, 0.045))):    # 2 pontas de ~5 cm caindo
    _pts = [_no_f + Vector((_dx * u, -0.010 * u, -_l * u ** 1.2)) for u in [i / 6 for i in range(7)]]
    _partes_f.append(tubo(f"ponta_faixa{_k}", _pts, [0.006 * (1 - 0.4 * i / 6) for i in range(7)],
                          M_FAIXA, lados=6, achatar=0.35, ref=(1, 0, 0)))
_extra_f = juntar(_partes_f, "_faixa_no")
vestir(_extra_f, corpo)
faixa_braco = juntar(_voltas + [_extra_f], "faixa_braco")

# ==========================================================================
# PANO (simular_pano.py, offline): saia, escapulário, manga esquerda e o capuz com
# a mozeta (um pano só, com a cauda nascendo do capuz). Aqui só se LÊ pano/<peça>.npz: malha assentada,
# reamostrada, com espessura fina (3–3,5 mm), avesso, debrum e os atributos
# pano_st (s, t), pano_m (UV em metros), pano_borda (distância à beirada) e
# pano_folha (0 fora, 1 avesso, 2 parede). Ver modelo.md, "Pano simulado".
# ==========================================================================
RECEITA = SP.ler_receita()
_h = SP.hash_entradas(BASE["hash_geo"])
if RECEITA.get("hash_entradas") != _h:
    print("[venancio] AVISO: o corpo, a túnica ou o código do pano mudaram desde a última "
          "simulação (hash", RECEITA.get("hash_entradas"), "->", _h, "). Rode "
          "python3 personagens/venancio-cardo/simular_pano.py para ressimular.")
else:
    print("[venancio] pano simulado: hash das entradas confere", _h)
PANO, PANO_EXTRA = {}, {}
for _n in SP.ORDEM:
    PANO[_n], PANO_EXTRA[_n] = SP.ler_peca(_n, lambda k: PR.mat(m, k) if "__" in k else m[k])
habito_saia, manga_esquerda, mozeta = PANO["habito_saia"], PANO["manga_esquerda"], PANO["mozeta"]
T_OMBRO = RECEITA["pecas"]["escapulario"]["extra"]["t_ombro"]


def separar(ob, manter_em_b, nome_b):
    """Tira de `ob` as faces `manter_em_b(p)` e devolve um objeto novo com elas."""
    ob2 = ob.copy()
    ob2.data = ob.data.copy()
    ob2.name = nome_b
    bpy.context.scene.collection.objects.link(ob2)
    for alvo, fica in ((ob, lambda p: not manter_em_b(p)), (ob2, manter_em_b)):
        bm = bmesh.new()
        bm.from_mesh(alvo.data)
        bm.faces.ensure_lookup_table()
        sai = [f for f in bm.faces if not fica(alvo.data.polygons[f.index])]
        bmesh.ops.delete(bm, geom=sai, context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.to_mesh(alvo.data)
        bm.free()
        alvo.data.update()
    return ob2


def attr_face(ob, nome):
    at = ob.data.attributes.get(nome)
    return [d.value for d in at.data] if at is not None else None


def st_face(ob):
    st = PN.ler_st(ob)
    return [sum(st[i][1] for i in p.vertices) / len(p.vertices) for p in ob.data.polygons]


# escapulário: frente (t até o ombro) e costas, peças do design
_tf = st_face(PANO["escapulario"])
escapulario_frente = PANO["escapulario"]
escapulario_frente.name = "escapulario_frente"
escapulario_costas = separar(escapulario_frente, lambda p: _tf[p.index] > T_OMBRO, "escapulario_costas")
# Os pesos do capuz, da mozeta e da manga vêm gravados com a peça (extra "pesos"):
# são os mesmos que levaram o pano da pose de costura ao descanso.
for _n in ("mozeta", "capuz", "manga_esquerda"):
    SP.aplicar_extra_pesos(PANO[_n], PANO_EXTRA[_n], arm)
# capuz: lã por fora + parede da beirada + cauda (capuz) e o forro preto (capuz_forro)
_fo = attr_face(PANO["capuz"], "pano_folha")
capuz = PANO["capuz"]
capuz_forro = separar(capuz, lambda p: _fo[p.index] == PN.FOLHA_DENTRO, "capuz_forro")


def igualar_folhas(ob):
    """Avesso com os MESMOS pesos da folha de fora (o Solidify põe a cópia i+nv
    atrás do vértice i): as duas folhas nunca se separam na animação."""
    nv = len(ob.data.vertices) // 2
    fo = attr_face(ob, "pano_folha")
    dentro = {i for p in ob.data.polygons if fo[p.index] == PN.FOLHA_DENTRO for i in p.vertices}
    if not dentro or min(dentro) < nv:
        return 0
    gs = {g.index: g for g in ob.vertex_groups}
    pesos = [[(e.group, e.weight) for e in ob.data.vertices[i].groups] for i in range(nv)]
    for g in ob.vertex_groups:
        g.remove(list(range(nv, 2 * nv)))
    for i in range(nv):
        for gi, w in pesos[i]:
            gs[gi].add([i + nv], w, "REPLACE")
    return nv


def pesos_por_altura(ob, fonte, z_a, z_b):
    """Abaixo de z_b os pesos vêm de `fonte` (ex.: a saia), acima de z_a ficam os
    atuais (corpo), com mistura linear entre as duas alturas."""
    tmp = ob.copy()
    tmp.data = ob.data.copy()
    bpy.context.scene.collection.objects.link(tmp)
    for g in list(tmp.vertex_groups):
        tmp.vertex_groups.remove(g)
    vestir(tmp, fonte)
    W1 = [{ob.vertex_groups[e.group].name: e.weight for e in v.groups} for v in ob.data.vertices]
    W2 = [{tmp.vertex_groups[e.group].name: e.weight for e in v.groups} for v in tmp.data.vertices]
    for v, w1, w2 in zip(ob.data.vertices, W1, W2):
        k = suave(z_a, z_b, v.co.z)          # 0 em cima (corpo), 1 embaixo (fonte)
        if k <= 0:
            continue
        mix = {n: (1 - k) * w1.get(n, 0) + k * w2.get(n, 0) for n in set(w1) | set(w2)}
        for n, w in mix.items():
            g = ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)
            if w > 1e-4:
                g.add([v.index], w, "REPLACE")
            elif n in w1:
                g.remove([v.index])
    bpy.data.objects.remove(tmp, do_unlink=True)


# --- pesos (de dentro para fora) ---
SP.pesar_saia(habito_saia, corpo)
igualar_folhas(habito_saia)
for _e in (escapulario_frente, escapulario_costas):
    vestir(_e, corpo)
# frente: abaixo da corda segue a saia; costas: abaixo da cintura segue a saia
pesos_por_altura(escapulario_frente, habito_saia, SP.Z_CINTO + 0.01, SP.Z_CINTO - 0.05)
pesos_por_altura(escapulario_costas, habito_saia, 1.08, 0.98)
for _e in (escapulario_frente, escapulario_costas):
    limitar_bracos(_e, 0.0)
    suavizar_pesos(_e, 3)

# Ombro da túnica sob a mozeta: recolhe para o eixo do braço (16 mm; 32 mm no
# direito, que a guarda torce mais), onde a mozeta (e a
# ombreira) sempre cobrem. Com o braço erguido o pano desce menos que o braço, e era a
# túnica que aparecia por cima dele.
for _ob in (habito_tronco, manga_direita):
    for _v in _ob.data.vertices:
        _x = abs(_v.co.x) - 0.176
        _k = (0.016 if _v.co.x > 0 else 0.032) * suave(-0.035, 0.0, _x) * suave(0.135, 0.085, _x) * suave(1.37, 1.41, _v.co.z)
        if _k > 0:
            _r = Vector((0, _v.co.y + 0.016, _v.co.z - 1.379))
            _v.co -= _r.normalized() * _k
    _ob.data.update()
for _v in habito_tronco.data.vertices:        # e 4 mm para dentro sob a cinta da saia (nunca se vê)
    _k = 0.004 * suave(1.005, 0.975, _v.co.z)
    if _k > 0:
        _r = Vector((_v.co.x, _v.co.y - SP.YC_SAIA, 0))
        _v.co -= _r.normalized() * _k
habito_tronco.data.update()

# --- âncoras para o setor Props (coluna vertebral nas costas, franja na frente) ---
# Só dados: os ossos são do Props. Coluna: 14 vértebras + sacro no meio do painel de
# trás (z 1,20 -> 0,71; sacro 0,68 -> 0,58); franja: 5 falanges na barra da frente,
# a cada 5,5 cm. Cada âncora = ponto na face de fora + normal (para fora).
_t_ec = PN.arvore(escapulario_costas)
_t_ef = PN.arvore(escapulario_frente)
ANCORAS = {"escapulario_coluna": [], "escapulario_franja": []}
for _z in [1.20 - (1.20 - 0.71) * k / 13 for k in range(14)] + [0.65]:
    _hit, _nor = raio(_t_ec, Vector((0, 0.6, _z)), Vector((0, -1, 0)))
    if _hit is not None:
        ANCORAS["escapulario_coluna"].append({"co": [round(c, 4) for c in _hit], "normal": [round(c, 3) for c in _nor],
                                              "tipo": "sacro" if _z < 0.7 else "vertebra"})
_cof = PN.coords(escapulario_frente, False)
_zb = float(_cof[:, 2].min())
for _x in (-0.11, -0.055, 0.0, 0.055, 0.11):
    _hit, _nor = raio(_t_ef, Vector((_x, -0.6, _zb + 0.012)), Vector((0, 1, 0)))
    if _hit is not None:
        _nor = (_nor + 2 * Vector((0, -1, 0))).normalized()      # a falange pende de frente, não de lado na dobra
        ANCORAS["escapulario_franja"].append({"co": [round(c, 4) for c in _hit], "normal": [round(c, 3) for c in _nor],
                                              "pendura_de_z": round(_zb, 4)})
(AQUI / "pano" / "ancoras_props.json").write_text(json.dumps(ANCORAS, ensure_ascii=False, indent=1), encoding="utf-8")
print("[venancio] âncoras para Props:", {k: len(v) for k, v in ANCORAS.items()})

# ==========================================================================
# Pele coberta some (depois de TODAS as zonas, cascas e peças de vestir)
# ==========================================================================
ocultar_pele(corpo, z_tronco | z_pernas | z_pes_oc)

# ==========================================================================
# Cinto de corda torcida (anel em Hips; pontas seguem a saia). Passa POR CIMA do
# escapulário na frente e POR BAIXO dele nas costas (o painel de trás foi
# simulado sobre ela: simular_pano.corda_costas usa o mesmo anel).
# ==========================================================================
Z_CINTO, CINTO_YC, R_CORDA, N_CINTO = SP.Z_CINTO, SP.CINTO_YC, SP.R_CORDA, SP.N_CINTO
_rs_costas = SP.anel_cinto(PN.arvore(habito_tronco, habito_saia))
_rs_frente = SP.anel_cinto(PN.arvore(habito_tronco, habito_saia, escapulario_frente))
rs = []
for _k in range(N_CINTO):           # frente (|a| < 80°): por fora do escapulário
    _a = 2 * math.pi * _k / N_CINTO
    _f = 1 - suave(math.radians(70), math.radians(90), abs(((_a + math.pi) % (2 * math.pi)) - math.pi))
    rs.append(_rs_frente[_k] * _f + _rs_costas[_k] * (1 - _f))


def ponto_anel(a, dr=0.0, z=Z_CINTO):
    return SP.ponto_anel(rs, a, dr, z)


M_CORDA = PR.mat(m, "cinza_mortalha__corda")
fios = []
N_PASSOS = 110
for fase in (0.0, math.pi):
    pts = []
    for i in range(N_PASSOS + 1):
        a = 2 * math.pi * i / N_PASSOS
        c = ponto_anel(a)
        rad = Vector((math.sin(a), -math.cos(a), 0))
        ph = fase + 2 * math.pi * i / N_PASSOS * 26
        pts.append(c + (rad * math.cos(ph) + Vector((0, 0, 1)) * math.sin(ph)) * R_CORDA * 0.45)
    fios.append(tubo("fio", pts, R_CORDA * 0.6, M_CORDA, lados=6, tampas=False))
A_NO = math.radians(-40)      # nó na frente-direita (design v2)
no = ponto_anel(A_NO, 0.012)
fios.append(aplicar_transf(esfera("no", tuple(no), (0.022, 0.016, 0.02), M_CORDA,
                                  segmentos=10, aneis=7)))
t_saia = PN.arvore(habito_saia, escapulario_frente)
_pontas = (
    # longa: cai até z ≈ 0,62 e termina num nó
    [no + Vector((0.006 * u, -0.012 * u, -(no.z - 0.62) * u)) for u in [i / 14 for i in range(15)]],
    # curta (~20 cm): cai entre -36° e -43°, longe do tinteiro (que pende da argola)
    [no + Vector((0.022 * u, -0.006 * u, -0.20 * u ** 1.1)) for u in [i / 10 for i in range(11)]],
)
for j, pts in enumerate(_pontas):
    for i in range(1, len(pts)):        # por fora da saia e do escapulário
        hit, nor = t_saia.find_nearest(pts[i])[:2]
        if hit is not None and (pts[i] - hit).dot(nor) < 0.012:
            pts[i] = hit + nor * 0.012
    for _ in range(12):                 # a corda pesa: linha macia, por cima das cristas das pregas
        q_ = [pts[0]] + [(pts[i - 1] + 2 * pts[i] + pts[i + 1]) / 4 for i in range(1, len(pts) - 1)] + [pts[-1]]
        pts = [a_ if (a_.xy - Vector((0, CINTO_YC))).length >= (b_.xy - Vector((0, CINTO_YC))).length else
               Vector((b_.x, b_.y, a_.z)) for a_, b_ in zip(q_, pts)]
    fios.append(tubo("ponta", pts, 0.0075, M_CORDA, lados=6))
    fios.append(aplicar_transf(esfera("no_p", tuple(pts[-1]), (0.012, 0.012, 0.014), M_CORDA,
                                      segmentos=8, aneis=6)))
cinto_corda = juntar(fios, "cinto_corda")
vestir(cinto_corda, habito_saia)     # anel = 100% Hips (topo da saia); pontas seguem a perna
Y_FRENTE_CINTO = ponto_anel(0).y

# ==========================================================================
# Armadura v3 (setor Props, armadura.py): medida agora no pano e na pele
# ==========================================================================
import armadura as ARM
ARMADURA = ARM.montar(m, {
    "arm": arm, "corpo": corpo, "tronco": habito_tronco, "saia": habito_saia, "mozeta": mozeta, "capuz": capuz,
    "escapulario_frente": escapulario_frente, "escapulario_costas": escapulario_costas,
    "yc_cinto": CINTO_YC, "pose_costura": SP.POSE_COSTURA, "pasta": AQUI})
print("[venancio] armadura:", json.dumps(ARM.RELATORIO, ensure_ascii=False, default=str), ARM.ARGOLAS)

# ==========================================================================
# Props (setor Props, props.py): cajado com o crânio do Abade Ourique e a
# campainha (RightHand), Livro dos Defuntos e corrente, tinteiro de chifre com a
# pena e crânio do peregrino (Hips), rosário (LeftHand) e as 5 almas. Cada prop é
# modelado no referencial dele (origem na pega/fixação) e posto aqui pelas
# medidas do corpo e da roupa atuais (cinto, saia, mão fechada). montar() também
# exporta props/<nome>.glb e prende cada malha no osso. Ver props.md.
# ==========================================================================
t_quadril = PN.arvore(habito_saia)     # só a folha de fora da saia (a beira do escapulário invertia o sinal da folga)
PROPS = PR.montar(m, {
    "arm": arm, "pose": POSE, "ponto_anel": ponto_anel, "Z_CINTO": Z_CINTO, "R_CORDA": R_CORDA,
    "CINTO_YC": CINTO_YC, "t_quadril": t_quadril, "saia": habito_saia,
    "mao": [_tmp_necrose, _tmp_pontas], "pasta": AQUI, "ancoras_escapulario": ANCORAS,
    "ossos_escapulario": True,
    # o Props pendura no fundo da argola, por dentro do arame
    "ancoras_cinto": {n_: {"pos": a_["pos"], "normal": a_["normal"]} for n_, a_ in ARM.ARGOLAS.items()}})
for _k, _v in PR.RELATORIO.items():
    print("[venancio] props:", _k, _v)
topo_h = PR.RELATORIO["topo_h"]

# ==========================================================================
# Veias acesas: antebraço e dorso da mão direitos (sobre a casca de necrose)
# ==========================================================================
t_nec = arvore(_tmp_necrose)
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
# as veias deformam com a pele (pesos do corpo), em vez de rígidas no antebraço e na
# mão: assim acompanham o punho e podem entrar na malha do corpo
for _v in (veias_antebraco, veias_mao):
    vestir(_v, corpo)
for _t in (_tmp_necrose, _tmp_pontas):
    bpy.data.objects.remove(_t, do_unlink=True)

# transformações de objeto aplicadas na malha (tudo com matriz identidade)
for ob in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
    if ob.matrix_world != Matrix.Identity(4) and ob.parent is None:
        aplicar_transf(ob)

TRIS_PECAS = {o.name: tris(o) for o in bpy.context.scene.objects if o.type == "MESH"}

# ==========================================================================
# Otimização: apaga o que nenhuma câmera vê (rodada de otimização)
# ==========================================================================
# Para cada face, raios para ~140 direções de câmera (todos os azimutes, de -35° a
# +90° de elevação; contam as que fazem até 72° com a normal, e a face precisa de 2
# livres), em 5 poses (T-pose, apresentação, rig_teste, andar com braços
# baixos e cabeça virada, braços erguidos com cabeça baixa). Uma face que nenhum raio
# deixa sair em nenhuma pose está coberta por outra peça e é apagada, com 2 anéis de
# margem. Só entram regiões que não balançam com os ossos sec_ do Animador: a pele
# (cabeça sob o capuz, pescoço), o forro e a parede do capuz, o hábito do peito sob a
# mozeta e o capuz (z > 1,33), as meias acima de 0,74 m (a barra só balança abaixo do
# meio da coxa), o lado de dentro do cinto de corda, o escapulário sob a mozeta e o
# avesso da saia acima de 0,82 m.
POSES_VIS = [
    {},
    POSE,
    {**POSE, **POSE_TESTE, P + "RightHand": (0, -60, 0)},
    {P + "LeftArm": (0, 0, -65), P + "RightArm": (0, 0, 65), P + "LeftUpLeg": (-35, 0, 0),
     P + "LeftLeg": (40, 0, 0), P + "RightUpLeg": (25, 0, 0), P + "Spine1": (10, 0, 0),
     P + "Head": (-25, 35, 0)},
    {P + "LeftArm": (0, 0, 60), P + "RightArm": (0, 0, -60), P + "Spine": (15, 0, 0),
     P + "Spine1": (10, -20, 0), P + "Head": (30, -35, 0), P + "RightUpLeg": (-60, 0, 0),
     P + "RightLeg": (80, 0, 0)},
]


def direcoes_camera(n=180, el_min=-35.0):
    out = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        if z < math.sin(math.radians(el_min)):
            continue
        r_ = math.sqrt(1 - z * z)
        a = math.pi * (3 - math.sqrt(5)) * i
        out.append(Vector((r_ * math.cos(a), r_ * math.sin(a), z)))
    return out


def faces_visiveis(alvos, ocluidores, poses, dirs, alcance=4.0):
    vis = {o.name: set() for o in alvos}
    for pose in poses:
        posar(arm, pose)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        bm = bmesh.new()
        dados = {}
        for o in {*ocluidores, *alvos}:
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            me.transform(ev.matrix_world)
            if o in alvos:
                dados[o.name] = [(p.center.copy(), p.normal.copy()) for p in me.polygons]
            bm.from_mesh(me)
            ev.to_mesh_clear()
        t = BVHTree.FromBMesh(bm)
        bm.free()
        for nome, faces in dados.items():
            v_ = vis[nome]
            for fi, (c, n) in enumerate(faces):
                if fi in v_:
                    continue
                o_ = c + n * 0.0006
                livres = 0
                for d in dirs:
                    # raso demais (> 72° da normal) não conta: a face vira uma linha
                    if d.dot(n) > 0.3 and t.ray_cast(o_ + d * 0.0015, d, alcance)[0] is None:
                        livres += 1
                        if livres >= 2:
                            v_.add(fi)
                            break
    pose_descanso(arm)
    return vis


def apagar_invisiveis(ob, visiveis, candidata, margem=2):
    """Apaga as faces `candidata(p)` que não estão em `visiveis` (com `margem` anéis)."""
    me = ob.data
    por_vert = {}
    for p in me.polygons:
        for i in p.vertices:
            por_vert.setdefault(i, []).append(p.index)
    manter = set(visiveis)
    for _ in range(margem):
        manter |= {q for f in list(manter) for i in me.polygons[f].vertices for q in por_vert[i]}
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    apagar = [f for f in bm.faces if f.index not in manter and candidata(me.polygons[f.index])]
    bmesh.ops.delete(bm, geom=apagar, context="FACES_ONLY")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    me.update()
    return len(apagar)


_z_topo_corpo = max(v.co.z for v in corpo.data.vertices)
_fo_saia = attr_face(habito_saia, "pano_folha")
_fo_moz = attr_face(mozeta, "pano_folha")
ALVOS_VIS = {   # objeto: (pode apagar a face?, margem)
    corpo: (lambda p: p.material_index != 1 and p.center.z < _z_topo_corpo - 0.012
            and p.center.z > Z_SOLA + 0.006, 2),
    capuz: (lambda p: True, 2),
    capuz_forro: (lambda p: True, 2),
    habito_tronco: (lambda p: p.center.z > 1.33, 2),
    meias: (lambda p: p.center.z > 0.74, 2),
    cinto_corda: (lambda p: True, 1),
    # sob a mozeta (o escapulário não tem osso sec_ no alto)
    escapulario_frente: (lambda p: p.center.z > 1.30, 2),
    escapulario_costas: (lambda p: p.center.z > 1.24, 2),
    # avesso da saia: longe da barra ninguém o vê (e a folha de fora é vista dos dois lados)
    habito_saia: (lambda p: p.center.z > 0.45 and _fo_saia[p.index] == PN.FOLHA_DENTRO, 2),
    mozeta: (lambda p: _fo_moz[p.index] == PN.FOLHA_DENTRO and p.center.z > 1.34, 2),
}
OCLUSORES = [corpo, barba, meias, pes_panos, habito_tronco, habito_saia, manga_esquerda,
             manga_direita, faixa_braco, mozeta, capuz, capuz_forro, escapulario_frente,
             escapulario_costas, cinto_corda]
_vis = faces_visiveis(list(ALVOS_VIS), OCLUSORES, POSES_VIS, direcoes_camera())
for _ob, (_cand, _mg) in ALVOS_VIS.items():
    _antes = tris(_ob)
    apagar_invisiveis(_ob, _vis[_ob.name], _cand, _mg)
    print(f"[venancio] invisível apagado: {_ob.name:20s} {_antes:6d} -> {tris(_ob):6d}")

# ==========================================================================
# Malhas finais (rodada de otimização): peças que deformam com o mesmo esqueleto
# numa malha só, com um material por face. O atributo de vértice "peca" (INT,
# domínio POINT) guarda de que peça do design.json veio cada vértice; o mapa
# id -> nome fica em ob["pecas"] (JSON). Nenhum vértice é fundido entre peças: os
# elos da corrente, o livro e a campainha continuam ilhas separadas para o
# Animador pesar em cadeias sec_.
# ==========================================================================
import json as _json


def marcar_peca(ob, nome, ids):
    ids.setdefault(nome, len(ids) + 1)
    at = ob.data.attributes.get("peca") or ob.data.attributes.new("peca", "INT", "POINT")
    at.data.foreach_set("value", [ids[nome]] * len(ob.data.vertices))


def montar_malha(nome, pecas):
    """pecas: [(objeto, nome da peça)]. Junta tudo no primeiro objeto."""
    ids = {}
    if any(o.data.attributes.get("pano_prega") for o, _ in pecas):
        for ob, _ in pecas:                 # pano_prega: 1 onde não há prega (o join poria 0 = fundo do vale)
            if ob.data.attributes.get("pano_prega") is None:
                SP.gravar_prega(ob, [1.0] * len(ob.data.vertices))
    for ob, nome_p in pecas:
        marcar_peca(ob, nome_p, ids)
    ob = juntar([o for o, _ in pecas], nome)
    ob["pecas"] = _json.dumps({str(v): k for k, v in ids.items()}, ensure_ascii=False)
    return ob


PROPS_OBJ = {k: v for k, v in PROPS.items()}
corpo_final = montar_malha("corpo", [(corpo, "corpo"), (barba, "barba"),
                                     (veias_antebraco, "veias_antebraco"), (veias_mao, "veias_mao")])
roupa = montar_malha("roupa", [
    (habito_tronco, "habito_tronco"), (meias, "meias"), (pes_panos, "pes_panos"),
    (habito_saia, "habito_saia"), (manga_esquerda, "manga_esquerda"), (manga_direita, "manga_direita"),
    (faixa_braco, "faixa_braco"), (escapulario_frente, "escapulario_frente"),
    (escapulario_costas, "escapulario_costas"), (mozeta, "mozeta"), (capuz, "capuz"),
    (capuz_forro, "capuz_forro"), (cinto_corda, "cinto_corda")])


def costurar(ob, pecas, tol=2e-5):
    """Capuz e mozeta são UM pano: funde os vértices da linha da costura (mesma
    posição, mesmos pesos), para a normal ser uma só e a emenda não aparecer."""
    ids = {n: int(i) for i, n in json.loads(ob["pecas"]).items()}
    alvo = {ids[n] for n in pecas}
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    lay = bm.verts.layers.int["peca"]
    vs = [v for v in bm.verts if v[lay] in alvo and v.is_boundary]
    antes = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=vs, dist=tol)
    n = antes - len(bm.verts)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return n


print("[venancio] costura capuz-mozeta: vértices fundidos", costurar(roupa, ("capuz", "capuz_forro", "mozeta")))
cajado = montar_malha("cajado", [(PROPS_OBJ["cajado_haste"], "cajado_haste"),
                                 (PROPS_OBJ["campainha"], "campainha")])
acessorios = montar_malha("acessorios", [
    (PROPS_OBJ["livro_capa"], "livro_capa"), (PROPS_OBJ["corrente"], "corrente"),
    (PROPS_OBJ["tinteiro_chifre"], "tinteiro_chifre"), (PROPS_OBJ["cranio_cinto"], "cranio_cinto"),
    (PROPS_OBJ["rosario"], "rosario"),
    (PROPS_OBJ["escapulario_coluna"], "escapulario_coluna"),
    (PROPS_OBJ["escapulario_franja"], "escapulario_franja")])
# design v2: só as almas do design.json (alma_cranio e alma_baixa saíram); as que o
# props.py ainda cria são apagadas aqui até o setor Props atualizar a lista
_PECAS_DESIGN = {p_["nome"] for p_ in design["pecas"]}
for _n in [n for n in PR.ALMAS if n not in _PECAS_DESIGN]:
    if PROPS_OBJ.get(_n) is not None:
        bpy.data.objects.remove(PROPS_OBJ.pop(_n), do_unlink=True)
        print("[venancio] alma fora do design v2 apagada:", _n)
almas = montar_malha("almas", [(PROPS_OBJ[n], n) for n in PR.ALMAS if n in PROPS_OBJ])
armadura = montar_malha("armadura", [(o, n) for n, o in ARMADURA.items()])
corpo = corpo_final

# UV dos props: cada prop vinha num quadrado 0–1 próprio (props.py), com a mesma
# densidade. Juntos, as ilhas se sobreporiam: cada malha é reempacotada e todas
# voltam à MESMA densidade (a menor), para um Mapping por material no Godot.
_uv = [cajado, acessorios, almas]
for _o in _uv:
    PR.empacotar_uv(_o, True, 0.01)
TEXEL_PROPS = min(PR.densidade(_o) for _o in _uv)
for _o in _uv:
    _k = TEXEL_PROPS / PR.densidade(_o)
    for _d in _o.data.uv_layers.active.data:
        _d.uv = _d.uv * _k
    PR.empacotar_uv(_o, False, 0.008)
print("[venancio] UV dos props: densidade", round(TEXEL_PROPS * 1024), "px/m em 1024 px",
      {o.name: round(PR.densidade(o) * 1024) for o in _uv})

total = 0
for ob in sorted([o for o in bpy.context.scene.objects if o.type == "MESH"], key=lambda o: -tris(o)):
    total += tris(ob)
    print(f"[venancio] {ob.name:24s} {tris(ob):6d}")
print("[venancio] TOTAL triângulos:", total, "(antes da otimização:", sum(TRIS_PECAS.values()), ")")
for ob in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
    print(f"[venancio] {ob.name}: materiais {[mm.name for mm in ob.data.materials]}")

# ==========================================================================
# Materiais e texturas (setor Materiais, materiais.py): logo antes das saídas
# ==========================================================================
import materiais as MAT
# Avessos do pano (design v2): a mesma textura do direito até o setor Materiais
# definir a sua (só em memória: materiais.py não muda)
MAT.TEXTURAS.setdefault("habito__avesso", MAT.TEXTURAS["habito"])
MAT.TEXTURAS.setdefault("cinza_mortalha__avesso", MAT.TEXTURAS.get("cinza_mortalha__la", MAT.TEXTURAS.get("cinza_mortalha")))
# design v2: barra LIMPA. A textura antiga da barra (lama e vincos no relevo) lia como
# amassado e deixava um retângulo na frente; enquanto o materiais.py ainda a tiver, a
# barra usa a lã do hábito (só em memória).
_tb = MAT.TEXTURAS.get("habito__barra")
if _tb and "lama" in json.dumps(_tb, default=str):
    MAT.TEXTURAS["habito__barra"] = MAT.TEXTURAS["habito"]
_PECAS_PANO = ("habito_saia", "manga_esquerda", "mozeta", "capuz", "capuz_forro",
               "escapulario_frente", "escapulario_costas")


def _uv_pano(ob):
    """UV0 do pano simulado (pano_m, em METROS: s·perímetro, t·comprimento)."""
    ids = {n: int(i) for i, n in json.loads(ob["pecas"]).items()}
    alvo = {ids[n] for n in _PECAS_PANO if n in ids}
    at = ob.data.attributes["peca"].data
    uv = ob.data.uv_layers.active.data
    out = {}
    for p in ob.data.polygons:
        if at[p.vertices[0]].value in alvo:
            for li in p.loop_indices:
                out[li] = tuple(uv[li].uv)
    return out


_UV_PANO = _uv_pano(roupa)
MAT.aplicar_materiais(AQUI)
_uvl = roupa.data.uv_layers.active.data
for _li, _uv in _UV_PANO.items():         # o uv_mundo do materiais.py não serve para pano caído
    _uvl[_li].uv = _uv
print("[venancio] UV em metros do pano simulado restaurado em", len(_UV_PANO), "cantos")

# ==========================================================================
# Saídas (GLB + FBX + renders)
# ==========================================================================
# pose de teste padrão do estúdio + punho direito pronado: com o cotovelo dobrado
# para cima o cajado apontaria o crânio para a frente do rosto e esconderia a
# cabeça na câmera do rig_teste (o punho também entra no teste de deformação)
TESTE = {**POSE_TESTE, P + "RightHand": (0, -60, 0)}


def medir_pernas(arm, roupa, acoes=("walk-loop", "run-loop")):
    """Perna fora do pano (tolerância zero) em T-pose e em TODOS os quadros das
    ações: pontos das meias a até 4 cm da saia (folha de fora) que um raio
    horizontal, do eixo do quadril para fora, não encontra pano; abaixo da barra
    + 3 cm não conta (o pé passa por baixo). Também mede o pior quadro."""
    ids = {n: int(i) for i, n in json.loads(roupa["pecas"]).items()}
    at = [0] * len(roupa.data.vertices)
    roupa.data.attributes["peca"].data.foreach_get("value", at)
    fo = attr_face(roupa, "pano_folha")
    v_meia = [i for i, x in enumerate(at) if x == ids["meias"]]
    f_saia = [tuple(p.vertices) for p in roupa.data.polygons
              if at[p.vertices[0]] == ids["habito_saia"] and fo[p.index] == PN.FOLHA_FORA]
    v_saia = sorted({i for f in f_saia for i in f})
    import numpy as _np
    # vértices das beiradas dos CORTES da saia (borda que não é cós nem barra): a
    # perna vista pela fenda de um corte conta à parte da perna que fura o pano
    st_r = PN.ler_st(roupa)
    cont = {}
    for f in f_saia:
        for a_, b_ in zip(f, f[1:] + f[:1]):
            k_ = (min(a_, b_), max(a_, b_))
            cont[k_] = cont.get(k_, 0) + 1
    t_max = {}
    for i in v_saia:
        k_ = round(float(st_r[i][0]), 4)
        t_max[k_] = max(t_max.get(k_, 0.0), float(st_r[i][1]))
    v_corte = sorted({i for (a_, b_), n_ in cont.items() if n_ == 1 for i in (a_, b_)
                      if 0.08 < float(st_r[i][1]) < t_max.get(round(float(st_r[i][0]), 4), 1.0) - 0.03})

    def um_quadro(lista=None):
        dg = bpy.context.evaluated_depsgraph_get()
        ev = roupa.evaluated_get(dg)
        me = ev.to_mesh()
        co = _np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        ev.to_mesh_clear()
        co = co.reshape(-1, 3) @ _np.array(roupa.matrix_world.to_3x3()).T + _np.array(roupa.matrix_world.translation)
        h = arm.matrix_world @ arm.pose.bones[P + "Hips"].head
        eixo = (h.x, h.y)
        cs = co[v_saia]
        ang = _np.arctan2(cs[:, 0] - eixo[0], -(cs[:, 1] - eixo[1]))
        zb = _np.full(72, 9.0)
        _np.minimum.at(zb, ((ang + _np.pi) / (2 * _np.pi) * 72).astype(int) % 72, cs[:, 2])

        def z_barra(x, y):
            a = math.atan2(x - eixo[0], -(y - eixo[1]))
            return float(zb[int((a + math.pi) / (2 * math.pi) * 72) % 72])
        lst = []
        n, pior = PN.perna_fora(co[v_meia], co, f_saia, perto=0.04, eixo=eixo, z_barra=z_barra, lista=lst)
        cc = co[v_corte] if v_corte else _np.zeros((0, 3))
        pela_fenda = [q for q in lst if len(cc) and _np.min(_np.linalg.norm(cc - _np.array(q[:3]), axis=1)) < 0.05]
        furo = [q for q in lst if q not in pela_fenda]
        if lista is not None:
            lista.extend(furo)
        return len(furo), (round(max(q[3] for q in furo) * 1000, 1) if furo else 0.0), len(pela_fenda)

    out = {}
    pose_descanso(arm)
    bpy.context.view_layer.update()
    _r = um_quadro()
    out["tpose"] = {"pontos": _r[0], "pior_mm": _r[1], "pela_fenda_dos_cortes": _r[2]}
    ad = arm.animation_data
    for nome in acoes:
        act = bpy.data.actions.get(nome)
        if act is None:
            out[nome] = "ação não encontrada"
            continue
        ad.action = act
        if act.slots:
            ad.action_slot = act.slots[0]
        f0, f1 = (int(x) for x in act.frame_range)
        piores, tot, fenda, q_ruins = (0, 0.0, None), 0, 0, 0
        for f in range(f0, f1 + 1):
            bpy.context.scene.frame_set(f)
            n, pior, nf = um_quadro()
            tot += n
            fenda += nf
            q_ruins += n > 0
            if (n, pior) > piores[:2]:
                piores = (n, pior, f)
        out[nome] = {"quadros": f1 - f0 + 1, "quadros_com_perna_fora": q_ruins, "pontos_total": tot,
                     "pior_quadro": piores[2], "pontos_no_pior": piores[0], "pior_mm": piores[1],
                     "vistos_pela_fenda_dos_cortes_total": fenda}
        if piores[2] is not None:          # onde: histograma (lado, altura) no pior quadro
            bpy.context.scene.frame_set(piores[2])
            lst = []
            um_quadro(lst)
            h = arm.matrix_world @ arm.pose.bones[P + "Hips"].head
            hist = {}
            for x, y, z, d in lst:
                a = round(math.degrees(math.atan2(x - h.x, -(y - h.y))) / 30) * 30
                k = f"{a:+d}° z{round(z, 1)}"
                hist[k] = hist.get(k, 0) + 1
            out[nome]["onde_no_pior"] = dict(sorted(hist.items()))
        ad.action = None
    bpy.context.scene.frame_set(1)
    pose_descanso(arm)
    print("[venancio] perna fora da saia:", out)
    return out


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
    roupa.hide_render = True
    close("rosto_nu", cab.head + (cab.tail - cab.head) * 0.5, 0.3, az=10)
    roupa.hide_render = False
    close("cajado", topo_h + Vector((0, 0, 0.05)), 0.5)
    close("cajado_lado", topo_h + Vector((0, 0, 0.0)), 0.55, az=-80)
    close("mao", arm.pose.bones[P + "RightHand"].head, 0.4, az=-30)
    close("mao30", arm.pose.bones[P + "RightHand"].head, 0.4, az=30)
    close("livro", Vector((0.33, -0.05, 0.84)), 0.5, az=50)
    close("livro_frente", Vector((0.30, -0.05, 0.84)), 0.6, az=0)
    close("esq", arm.pose.bones[P + "LeftHand"].head + Vector((0, 0, -0.15)), 0.6, az=60)
    for az_p in (30, -40):
        close(f"pes{az_p}", Vector((0, -0.08, 0.08)), 0.55, az=az_p, el=20)
    for az_c in (-35, -90, 0):
        close(f"cinto_d{az_c}", Vector((-0.24, -0.08, 0.98)), 0.5, az=az_c, el=8)
    bl.renderizar_silhueta(pasta / "rap_silhueta.png", resolucao=400)
    posar(arm, {**POSE, **TESTE})
    bl.renderizar_preview(pasta / "rap_rig.png", resolucao=600, amostras=12, azimute=35)
    pose_descanso(arm)
    bl.renderizar_preview(pasta / "rap_tpose.png", resolucao=600, amostras=12, azimute=20)
else:
    # Animador (animacao.py): ossos sec_, pesos, molas e ações. A pose de
    # apresentação e a de teste ganham os sec_ assentados (a barra segue a coxa).
    import importlib.util as _iu        # pelo caminho: estudio/animacao.py tem o mesmo nome
    _sp = _iu.spec_from_file_location("venancio_animacao", AQUI / "animacao.py")
    ANIM = _iu.module_from_spec(_sp)
    _sp.loader.exec_module(ANIM)
    # design v2: a estola virou escapulário. O animacao.py ainda pede as peças antigas;
    # a frente/costas do escapulário fazem o papel das pontas (abaixo de 0,80 m seguem
    # os sec_barra). Só em memória: animacao.py não muda.
    _vdp = ANIM._vertices_da_peca
    _ALIAS = {"estola_pontas": "escapulario_frente", "estola_ossos_pontas": "escapulario_costas"}

    def _vdp_v2(ob, nome):
        ids = ANIM._ids(ob)
        nome = nome if nome in ids else _ALIAS.get(nome, nome)
        return _vdp(ob, nome) if nome in ids else []
    ANIM._vertices_da_peca = _vdp_v2
    # design do pano v3: a barra segue o quadril e só de leve as coxas (cone em A no
    # idle); as cápsulas das molas continuam impedindo a perna de atravessar.
    ANIM.PESOS_SAIA = dict(SP.PESOS_SAIA)
    # os sec_capa balançam só a parte da mozeta que é do TRONCO: tirar peso do braço das
    # abas laterais desfaz a pose de costura e abria um degrau na barra, no braço direito
    _pesar = ANIM.pesar

    def _pesar_v3(arm_, roupa_, *resto):
        _pesar(arm_, roupa_, *resto)
        antes = ANIM.ORIGINAIS[roupa_.name]
        atuais = ANIM._pesos(roupa_)
        novos = {}
        for v_ in ANIM._vertices_da_peca(roupa_, "mozeta"):
            w0 = antes.get(v_)
            if not w0:
                continue
            braco = {g: w for g, w in w0.items() if g.endswith("Arm")}
            a_ = sum(braco.values())
            sec = {g: w for g, w in atuais[v_].items() if g.startswith("sec_")}
            s_ = sum(sec.values())
            if a_ < 1e-3 or s_ < 1e-3:
                continue
            novos[v_] = {**braco, **{g: w * (1 - a_) for g, w in sec.items()},
                         **{g: w * (1 - s_) for g, w in w0.items() if g not in braco}}
        ANIM._gravar(roupa_, novos)
    ANIM.pesar = _pesar_v3
    vars(ANIM).update(PR.SEC)            # molas dos props (props.py)
    POSE_SEC, TESTE_SEC, _ = ANIM.aplicar(arm, POSE, TESTE, ["idle-loop"] if SO_GLB else None)
    PR.pesos_finais(roupa, corpo, acessorios, ANIM)
    ARM.animar_telhas(arm)
    POSE_SEC.update(ARM.pose_telhas(arm, POSE_SEC))
    TESTE_SEC.update(ARM.pose_telhas(arm, {**POSE_SEC, **TESTE_SEC}))
    MEDIDAS_PERNA = medir_pernas(arm, roupa, ("idle-loop",) if SO_GLB else ("idle-loop", "walk-loop", "run-loop"))
    if SO_GLB:
        import humano as _hum
        _hum._limitar_influencias(arm)
        pose_descanso(arm)
        bpy.context.scene.render.fps, bpy.context.scene.render.fps_base = 30, 1.0
        arm.animation_data.action = None
        if os.environ.get("VENANCIO_PREGA"):      # prévia do sombreado da prega na cor (o definitivo é do Materiais)
            _pp = PN.ler_attr(roupa, "pano_prega")
            _ca = roupa.data.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
            for _i, _x in enumerate(_pp):
                _k = 1 - 0.34 * (1 - _x)
                _ca.data[_i].color = (_k, _k, _k, 1)
            roupa.data.color_attributes.active_color = _ca
        bpy.ops.export_scene.gltf(filepath=SO_GLB, export_format="GLB", export_apply=False, export_skins=True,
                                  export_yup=True, export_influence_nb=4, export_animations=True,
                                  export_vertex_color="ACTIVE" if os.environ.get("VENANCIO_PREGA") else "MATERIAL",
                                  export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_step=1,
                                  export_anim_slide_to_zero=True, export_reset_pose_bones=True)
        if os.environ.get("VENANCIO_BLEND"):
            bpy.ops.wm.save_as_mainfile(filepath=os.environ["VENANCIO_BLEND"])
        sys.exit(0)
    if os.environ.get("VENANCIO_DIAG"):        # desenvolvimento: render dos piores quadros
        _pd = pathlib.Path(os.environ["VENANCIO_DIAG"])
        _mw = bpy.data.worlds.new("diag")
        _mw.use_nodes = True
        _mw.node_tree.nodes["Background"].inputs["Color"].default_value = hex_para_linear("#E9E6E1")
        _mw.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8
        bpy.context.scene.world = _mw
        _luzes = []
        for _rot, _f in (((50, 0, 35), 2.6), ((60, 0, -50), 1.2), ((-60, 0, 160), 2.5)):
            bpy.ops.object.light_add(type="SUN", rotation=tuple(math.radians(r) for r in _rot))
            bpy.context.object.data.energy = _f
            _luzes.append(bpy.context.object)
        for _an in ("walk-loop", "run-loop"):
            _act = bpy.data.actions[_an]
            arm.animation_data.action = _act
            arm.animation_data.action_slot = _act.slots[0]
            bpy.context.scene.frame_set(MEDIDAS_PERNA[_an]["pior_quadro"])
            for _az in (-30, -140, 140, 30):
                _h = arm.matrix_world @ arm.pose.bones[P + "Hips"].head
                cam, mira = bl._camera(Vector((_h.x, _h.y, 0.45)), 4, _az, 8, 1.05)
                bl._render(_pd / f"diag_{_an}_{_az}.png", 500, 12)
                bl._limpa([cam, mira])
            arm.animation_data.action = None
        bl._limpa(_luzes)
        bpy.context.scene.frame_set(1)
        pose_descanso(arm)
    (AQUI / "pano" / "medidas_animacao.json").write_text(json.dumps(MEDIDAS_PERNA, ensure_ascii=False, indent=1),
                                                         encoding="utf-8")
    gerar_saidas_rig(AQUI, design["nome"], arm, pose=POSE_SEC, pose_teste=TESTE_SEC, animacoes=True)
    ARM.pesos_mixamo([armadura])
    ANIM.exportar_mixamo(arm, AQUI, design["nome"])     # por último: apaga os sec_
