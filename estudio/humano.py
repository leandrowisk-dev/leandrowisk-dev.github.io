"""
Humanos realistas e riggados para o Estúdio de Personagens.

Monta, dentro do Blender (bpy), um corpo humano de malha única a partir da base
do MakeHuman (assets CC0, baixados por `estudio/setup.sh` em estudio/vendor/):
anatomia controlada por "macros" (gênero, idade, músculo, peso, altura,
proporções, ancestralidade) + alvos finos (rosto, nariz, orelhas...), com
esqueleto humanoide de nomes Mixamo (`mixamorig:Hips`, ...) e pesos de pele
prontos. Só os DADOS do MakeHuman/MPFB são lidos; nenhum código deles é executado.

Funciona em Godot 4 (BoneMap reconhece Mixamo), Unity (Humanoid), Mixamo e
three.js. A pose de descanso é T-pose (padrão de rig para Mixamo/Unity).

Fluxo típico em personagens/<slug>/modelo.py:

    from blender_lib import *
    from humano import *

    design = carregar_design(AQUI)
    preparar_cena()
    m = materiais_da_paleta(design["paleta"])
    corpo, arm = criar_humano(design["humano"], m["pele"], olhos=m["olhos"])
    tpose(arm)
    tunica = casca(corpo, "tunica", m["roupa"], zona(corpo, OSSOS_TRONCO), 0.012)
    cajado = cilindro(...); prender(cajado, arm, "mixamorig:LeftHand")
    gerar_saidas_rig(AQUI, design["nome"], arm, pose=design.get("pose_apresentacao"))

Convenções: metros, Z para cima, personagem olhando para -Y, +X = lado esquerdo
do personagem (ossos "Left*").
"""

from __future__ import annotations

import gzip
import json
import math
import pathlib
from functools import lru_cache

import bpy
import numpy as np
from mathutils import Matrix, Vector

RAIZ = pathlib.Path(__file__).resolve().parents[1]
DADOS = RAIZ / "estudio" / "vendor" / "mpfb-data"

__all__ = [
    "criar_humano", "tpose", "zona", "casca", "ocultar_pele", "vestir", "prender", "posar",
    "afastar", "transferir_grupos", "pesos_saia",
    "pose_descanso", "gerar_saidas_rig", "exportar_fbx", "OSSOS_TRONCO",
    "OSSOS_BRACOS", "OSSOS_PERNAS", "OSSOS_CABECA", "OSSOS_MAOS", "OSSOS_ESSENCIAIS",
    "POSE_APRESENTACAO", "POSE_TESTE",
]

P = "mixamorig:"
OSSOS_ESSENCIAIS = [P + n for n in (
    "Hips", "Spine", "Spine1", "Spine2", "Neck", "Head",
    "LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand",
    "RightShoulder", "RightArm", "RightForeArm", "RightHand",
    "LeftUpLeg", "LeftLeg", "LeftFoot", "LeftToeBase",
    "RightUpLeg", "RightLeg", "RightFoot", "RightToeBase")]
OSSOS_TRONCO = [P + n for n in ("Hips", "Spine", "Spine1", "Spine2", "LeftShoulder", "RightShoulder")]
OSSOS_BRACOS = [P + s + n for s in ("Left", "Right") for n in ("Arm", "ForeArm")]
OSSOS_MAOS = [P + s + "Hand" + d for s in ("Left", "Right")
              for d in ["", *[f"{f}{i}" for f in ("Thumb", "Index", "Middle", "Ring", "Pinky") for i in (1, 2, 3)]]]
OSSOS_PERNAS = [P + s + n for s in ("Left", "Right") for n in ("UpLeg", "Leg")]
OSSOS_CABECA = [P + "Neck", P + "Head"]

# Rotações em graus (X, Y, Z) no espaço local de cada osso, a partir da T-pose.
POSE_APRESENTACAO = {
    P + "LeftArm": (0, 0, -62), P + "RightArm": (0, 0, 62),
    P + "LeftForeArm": (0, 0, -12), P + "RightForeArm": (0, 0, 12),
}
POSE_TESTE = {  # pose exagerada para conferir deformação do rig
    P + "LeftArm": (0, 0, 45), P + "RightArm": (0, 0, -20),
    P + "RightForeArm": (0, 0, -95), P + "LeftForeArm": (0, 0, -40),
    P + "LeftUpLeg": (-75, 0, 0), P + "LeftLeg": (95, 0, 0),
    P + "Spine1": (-10, 25, 0), P + "Head": (0, 20, 0),
}


# --------------------------------------------------------------------------
# Leitura dos dados do MakeHuman
# --------------------------------------------------------------------------

def _verifica_dados():
    if not (DADOS / "3dobjs" / "base.obj").exists():
        raise SystemExit("Dados da base humana ausentes. Rode: bash estudio/setup.sh")


def _mh_para_blender(arr: np.ndarray) -> np.ndarray:
    """MakeHuman: Y-up, decímetros, frente +Z  ->  Blender: Z-up, metros, frente -Y."""
    return np.stack([arr[:, 0], -arr[:, 2], arr[:, 1]], axis=1) * 0.1


@lru_cache(maxsize=1)
def _base_obj():
    verts, uvs, faces = [], [], []
    grupo = None
    with open(DADOS / "3dobjs" / "base.obj", encoding="utf-8") as f:
        for linha in f:
            if linha.startswith("v "):
                verts.append([float(x) for x in linha.split()[1:4]])
            elif linha.startswith("vt "):
                uvs.append([float(x) for x in linha.split()[1:3]])
            elif linha.startswith("g "):
                grupo = linha.split()[1]
            elif linha.startswith("f "):
                vi, ti = [], []
                for tok in linha.split()[1:]:
                    p = tok.split("/")
                    vi.append(int(p[0]) - 1)
                    ti.append(int(p[1]) - 1 if len(p) > 1 and p[1] else -1)
                faces.append((grupo, vi, ti))
    return _mh_para_blender(np.array(verts, dtype=np.float64)), np.array(uvs), faces


@lru_cache(maxsize=None)
def _alvo(caminho_rel: str) -> tuple[np.ndarray, np.ndarray] | None:
    arq = DADOS / "targets" / (caminho_rel + ".target.gz")
    if not arq.exists():
        return None
    idx, off = [], []
    with gzip.open(arq, "rt", encoding="utf-8") as f:
        for linha in f:
            linha = linha.strip()
            if not linha or linha[0] in "#\"":
                continue
            p = linha.split()
            idx.append(int(p[0]))
            off.append([float(p[1]), float(p[2]), float(p[3])])
    if not idx:
        return np.zeros(0, dtype=int), np.zeros((0, 3))
    return np.array(idx), _mh_para_blender(np.array(off))


@lru_cache(maxsize=1)
def _macro_cfg():
    return json.loads((DADOS / "targets" / "macrodetails" / "macro.json").read_text())["macrotargets"]


def _componentes(nome: str, valor: float) -> list[tuple[str, float]]:
    comps = []
    for parte in _macro_cfg()[nome]["parts"]:
        lo, hi = parte["lowest"], parte["highest"]
        if lo < valor < hi:
            pos = (valor - lo) / (hi - lo)
            if parte["low"]:
                comps.append((parte["low"], 1 - pos))
            if parte["high"]:
                comps.append((parte["high"], pos))
    return comps


def _pilha_macro(macro: dict, corte: float = 0.01) -> list[tuple[str, float]]:
    """Reproduz a combinação de alvos 'macro' do MakeHuman (mesmas regras do MPFB)."""
    v = {"gender": 0.5, "age": 0.5, "muscle": 0.5, "weight": 0.5, "proportions": 0.5,
         "height": 0.5, "cupsize": 0.5, "firmness": 0.5}
    v.update({k: macro[k] for k in v if k in macro})
    raca = macro.get("race", {"african": 1 / 3, "asian": 1 / 3, "caucasian": 1 / 3})
    soma = sum(raca.values()) or 1
    raca = {k: x / soma for k, x in raca.items()}
    c = {k: _componentes(k, v[k]) for k in v}
    pilha = []
    for r, wr in raca.items():
        for g, wg in c["gender"]:
            for a, wa in c["age"]:
                pilha.append((f"macrodetails/{r}-{g}-{a}", wr * wg * wa))
    for g, wg in c["gender"]:
        for a, wa in c["age"]:
            for mu, wm in c["muscle"]:
                for we, ww in c["weight"]:
                    base = wg * wa * wm * ww
                    pilha.append((f"macrodetails/universal-{g}-{a}-{mu}-{we}", base))
                    for h, wh in c["height"]:
                        pilha.append((f"macrodetails/height/{g}-{a}-{mu}-{we}-{h}", base * wh))
                    if a != "baby":
                        for pr, wp in c["proportions"]:
                            pilha.append((f"macrodetails/proportions/{g}-{a}-{mu}-{we}-{pr}", base * wp))
                    if g == "female" and a != "baby":
                        for cu, wc in c["cupsize"]:
                            for fi, wf in c["firmness"]:
                                if f"{cu}-{fi}" != "averagecup-averagefirmness":
                                    pilha.append((f"breast/female-{a}-{mu}-{we}-{cu}-{fi}",
                                                  base * wc * wf))
    return [(n, w) for n, w in pilha if w > corte]


# --------------------------------------------------------------------------
# Corpo + esqueleto
# --------------------------------------------------------------------------

def criar_humano(spec: dict, mat_pele, olhos=None, nome: str = "corpo",
                 altura_m: float | None = None, rig: str = "mixamo"):
    """
    Cria o corpo (malha única, UV do MakeHuman) e o esqueleto com pesos.

    spec = {
      "gender": 1.0,          # 0 = feminino, 1 = masculino
      "age": 0.69,            # 0 = 1 ano, 0.1875 = 11, 0.5 = 25, 1 = 90 anos
      "muscle": 0.4, "weight": 0.35, "height": 0.5, "proportions": 0.5,
      "race": {"caucasian": 0.8, "african": 0.1, "asian": 0.1},
      "alvos": {"nose/nose-hump-incr": 0.6, "head/head-oval": 0.5}   # opcional
    }
    altura_m: se dada, escala o personagem inteiro para essa altura exata.
    Retorna (corpo, armature).
    """
    _verifica_dados()
    base, uvs, faces = _base_obj()
    co = base.copy()
    for caminho, peso in _pilha_macro(spec) + list((spec.get("alvos") or {}).items()):
        alvo = _alvo(caminho)
        if alvo is None:
            print(f"[humano] aviso: alvo não encontrado: {caminho}")
            continue
        idx, off = alvo
        co[idx] += off * peso

    # Juntas: centro dos cubos auxiliares "joint-*" e médias de vértices
    juntas = {}
    for grupo, vi, _ in faces:
        if grupo and grupo.startswith("joint-"):
            juntas.setdefault(grupo, set()).update(vi)
    centro_junta = {g: co[list(s)].mean(axis=0) for g, s in juntas.items()}

    # Malha: corpo (+ olhos auxiliares, se pedidos)
    manter = {"body"} | ({"helper-l-eye", "helper-r-eye"} if olhos is not None else set())
    sel = [f for f in faces if f[0] in manter]
    usados = sorted({i for _, vi, _ in sel for i in vi})
    novo = {old: n for n, old in enumerate(usados)}
    malha = bpy.data.meshes.new(nome)
    malha.from_pydata(co[usados].tolist(), [], [[novo[i] for i in vi] for _, vi, _ in sel])
    malha.update()
    uv = malha.uv_layers.new(name="UVMap")
    k = 0
    for _, vi, ti in sel:
        for t in ti:
            if t >= 0:
                uv.data[k].uv = uvs[t]
            k += 1
    corpo = bpy.data.objects.new(nome, malha)
    bpy.context.scene.collection.objects.link(corpo)
    malha.materials.append(mat_pele)
    if olhos is not None:
        malha.materials.append(olhos)
        for p, (g, _, _) in zip(malha.polygons, sel):
            p.material_index = 1 if g.startswith("helper-") else 0
    for p in malha.polygons:
        p.use_smooth = True

    # Esqueleto
    defs = json.loads((DADOS / "rigs" / "standard" / f"rig.{rig}.json").read_text())["bones"]

    def ponto(d):
        if d["strategy"] == "CUBE":
            return Vector(centro_junta[d["cube_name"]])
        if d["strategy"] == "MEAN":
            return Vector(co[d["vertex_indices"]].mean(axis=0))
        return Vector(d["default_position"])

    dados_arm = bpy.data.armatures.new("esqueleto")
    arm = bpy.data.objects.new("esqueleto", dados_arm)
    bpy.context.scene.collection.objects.link(arm)
    _ativar(arm)
    bpy.ops.object.mode_set(mode="EDIT")
    for nome_osso, d in defs.items():
        eb = dados_arm.edit_bones.new(nome_osso)
        eb.head, eb.tail = ponto(d["head"]), ponto(d["tail"])
        eb.roll = d.get("roll", 0.0)
    for nome_osso, d in defs.items():
        if d.get("parent"):
            eb = dados_arm.edit_bones[nome_osso]
            eb.parent = dados_arm.edit_bones[d["parent"]]
            eb.use_connect = bool(d.get("use_connect")) and (eb.head - eb.parent.tail).length < 1e-4
    bpy.ops.object.mode_set(mode="OBJECT")

    # Pesos
    pesos = json.loads((DADOS / "rigs" / "standard" / f"weights.{rig}.json").read_text())["weights"]
    for nome_osso, lista in pesos.items():
        vg = corpo.vertex_groups.new(name=nome_osso)
        por_peso: dict[float, list[int]] = {}
        for vi, w in lista:
            if vi in novo:
                por_peso.setdefault(round(w, 4), []).append(novo[vi])
        for w, idxs in por_peso.items():
            vg.add(idxs, w, "REPLACE")
    if olhos is not None:  # globos oculares seguem a cabeça
        vg = corpo.vertex_groups.get(P + "Head") or corpo.vertex_groups.new(name=P + "Head")
        olho_idx = sorted({novo[i] for g, vi, _ in sel if g.startswith("helper-") for i in vi})
        for g in corpo.vertex_groups:
            if g.name != vg.name:
                g.remove(olho_idx)
        vg.add(olho_idx, 1.0, "REPLACE")

    # os pesos do MakeHuman não vêm normalizados (ex.: pés somando 0,4); normaliza
    # para que os limites de `zona` (soma dos pesos > limite) signifiquem o mesmo
    # em todo o corpo. A deformação não muda (o Armature já normalizava).
    _ativar(corpo)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)

    _skin(corpo, arm)

    if altura_m:
        mn, mx = _limites_obj(corpo)
        escala = altura_m / (mx.z - mn.z)
        # escala direto nos dados (transform_apply com pai+filho selecionados
        # aplicava a escala de forma inexata)
        corpo.data.transform(Matrix.Scale(escala, 4))
        arm.data.transform(Matrix.Scale(escala, 4))
        corpo.data.update()

    # Pés em z = 0 (a base do MakeHuman tem a origem no quadril)
    mn, _ = _limites_obj(corpo)
    if abs(mn.z) > 1e-5:
        desloca = Matrix.Translation((0, 0, -mn.z))
        corpo.data.transform(desloca)
        arm.data.transform(desloca)
        corpo.data.update()
    return corpo, arm


def _ativar(*objs):
    bpy.ops.object.mode_set(mode="OBJECT") if bpy.context.object and bpy.context.object.mode != "OBJECT" else None
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


def _skin(obj, arm):
    for mod in [m for m in obj.modifiers if m.type == "ARMATURE"]:
        obj.modifiers.remove(mod)
    mod = obj.modifiers.new("esqueleto", "ARMATURE")
    mod.object = arm
    obj.parent = arm
    obj.matrix_parent_inverse = arm.matrix_world.inverted()


def _limites_obj(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    pts = [ev.matrix_world @ v.co for v in ev.to_mesh().vertices]
    ev.to_mesh_clear()
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def _malhas_do_rig(arm):
    return [o for o in bpy.context.scene.objects if o.type == "MESH"
            and any(m.type == "ARMATURE" and m.object == arm for m in o.modifiers)]


# --------------------------------------------------------------------------
# Poses
# --------------------------------------------------------------------------

def tpose(arm):
    """
    Converte a pose de descanso do MakeHuman (braços em A) para T-pose e grava
    como pose de descanso (bind pose). Chame logo após criar_humano, antes das roupas.
    """
    _ativar(arm)
    bpy.ops.object.mode_set(mode="POSE")
    pb = arm.pose.bones
    for lado, sinal in (("Left", 1), ("Right", -1)):
        for osso in ("Arm", "ForeArm", "Hand"):
            b = pb[P + lado + osso]
            bpy.context.view_layer.update()
            cabeca, cauda = b.head.copy(), b.tail.copy()
            atual = (cauda - cabeca).normalized()
            q = atual.rotation_difference(Vector((sinal, 0, 0)))
            b.matrix = (Matrix.Translation(cabeca) @ q.to_matrix().to_4x4()
                        @ Matrix.Translation(-cabeca) @ b.matrix)
    bpy.context.view_layer.update()
    bpy.ops.object.mode_set(mode="OBJECT")
    _aplicar_pose_como_descanso(arm)
    _normalizar_rolls(arm)


def _normalizar_rolls(arm):
    """
    Deixa os eixos locais previsíveis (a convenção usada nas poses em graus):
    - braços, clavículas, mãos e dedos (menos polegares): Z local para a frente
      (-Y). Assim Z negativo abaixa o braço/fecha os dedos do lado esquerdo, Z
      positivo os do lado direito, e X positivo no antebraço dobra o cotovelo
      para a frente nos dois lados;
    - coluna, pescoço, cabeça, pernas e pés: X local = +X do mundo. Assim X
      positivo inclina a coluna/cabeça para a frente, X negativo levanta a coxa
      para a frente e X positivo dobra o joelho.
    Só muda o "roll" dos ossos (a malha não se mexe na pose de descanso).
    """
    _ativar(arm)
    bpy.ops.object.mode_set(mode="EDIT")
    for eb in arm.data.edit_bones:
        n = eb.name.replace(P, "")
        if "Thumb" in n:
            continue
        y = (eb.tail - eb.head).normalized()
        if any(k in n for k in ("Shoulder", "Arm", "Hand")):
            alvo = Vector((0, -1, 0))
        else:
            alvo = Vector((1, 0, 0)).cross(y)
        if alvo.length > 1e-4 and abs(alvo.normalized().dot(y)) < 0.98:
            eb.align_roll(alvo)
    bpy.ops.object.mode_set(mode="OBJECT")


def _aplicar_pose_como_descanso(arm):
    for obj in _malhas_do_rig(arm):
        _ativar(obj)
        mod = next(m for m in obj.modifiers if m.type == "ARMATURE")
        bpy.ops.object.modifier_apply(modifier=mod.name)
    _ativar(arm)
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    for obj in [o for o in bpy.context.scene.objects if o.type == "MESH" and o.parent == arm]:
        _skin(obj, arm)


def posar(arm, rotacoes: dict | None):
    """Aplica rotações (graus, XYZ locais) nos ossos, sem mudar a pose de descanso."""
    for b in arm.pose.bones:
        b.rotation_mode = "XYZ"
        b.rotation_euler = (0, 0, 0)
    for nome_osso, (rx, ry, rz) in (rotacoes or {}).items():
        b = arm.pose.bones.get(nome_osso)
        if b is None:
            print(f"[humano] aviso: osso inexistente na pose: {nome_osso}")
            continue
        b.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
    bpy.context.view_layer.update()


def pose_descanso(arm):
    posar(arm, {})


# --------------------------------------------------------------------------
# Roupas e acessórios (todos saem riggados)
# --------------------------------------------------------------------------

def zona(corpo, ossos: list[str], limite: float = 0.5, zmin: float | None = None,
         zmax: float | None = None, fechar: int = 3, abrir: int = 1) -> set[int]:
    """
    Índices dos vértices do corpo cuja soma de pesos nos `ossos` passa de `limite`
    (opcionalmente entre zmin e zmax). `fechar` tapa buracos e serrilhado da borda
    (dilata e depois erode N anéis de vizinhos); `abrir` remove pontas soltas.
    """
    ids = {corpo.vertex_groups[o].index for o in ossos if o in corpo.vertex_groups}
    sel = set()
    for v in corpo.data.vertices:
        if sum(g.weight for g in v.groups if g.group in ids) > limite:
            z = (corpo.matrix_world @ v.co).z
            if (zmin is None or z >= zmin) and (zmax is None or z <= zmax):
                sel.add(v.index)
    viz: dict[int, set[int]] = {}
    for e in corpo.data.edges:
        a, b = e.vertices
        viz.setdefault(a, set()).add(b)
        viz.setdefault(b, set()).add(a)

    def dilata(s):
        return s | {n for i in s for n in viz.get(i, ())}

    def erode(s):
        return {i for i in s if viz.get(i, set()) <= s}

    for _ in range(fechar):
        sel = dilata(sel)
    for _ in range(fechar):
        sel = erode(sel)
    for _ in range(abrir):
        sel = erode(sel)
    for _ in range(abrir):
        sel = dilata(sel)
    if zmin is not None or zmax is not None:
        sel = {i for i in sel if (zmin is None or (corpo.matrix_world @ corpo.data.vertices[i].co).z >= zmin)
               and (zmax is None or (corpo.matrix_world @ corpo.data.vertices[i].co).z <= zmax)}
    return sel


def ocultar_pele(corpo, vertices: set[int], margem: int = 2):
    """
    Apaga do corpo as faces que ficam inteiramente sob uma roupa (técnica padrão
    de jogos: evita a pele atravessar o tecido quando o personagem se mexe).
    `margem` anéis de vértices junto à borda da roupa são preservados.
    """
    import bmesh
    viz: dict[int, set[int]] = {}
    for e in corpo.data.edges:
        a, b = e.vertices
        viz.setdefault(a, set()).add(b)
        viz.setdefault(b, set()).add(a)
    sel = set(vertices)
    for _ in range(margem):
        sel = {i for i in sel if viz.get(i, set()) <= sel}
    bm = bmesh.new()
    bm.from_mesh(corpo.data)
    bm.faces.ensure_lookup_table()
    apagar = [f for f in bm.faces if all(v.index in sel for v in f.verts)]
    bmesh.ops.delete(bm, geom=apagar, context="FACES_ONLY")
    soltos = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=soltos, context="VERTS")
    bm.to_mesh(corpo.data)
    bm.free()
    corpo.data.update()


def casca(corpo, nome: str, mat, vertices: set[int], afastamento: float = 0.01,
          espessura: float = 0.0, ocultar: bool = False):
    """
    Roupa justa: copia a região `vertices` do corpo e a afasta da pele
    `afastamento` metros ao longo das normais. Herda pesos e esqueleto do corpo,
    então já sai riggada. `espessura` > 0 adiciona espessura (Solidify).
    `ocultar=True` apaga a pele coberta (chame as cascas da mais interna para a
    mais externa e só oculte depois de criar todas que usam a mesma região).
    """
    bpy.context.view_layer.update()
    novo = corpo.copy()
    novo.data = corpo.data.copy()
    novo.name = novo.data.name = nome
    bpy.context.scene.collection.objects.link(novo)
    novo.data.materials.clear()
    novo.data.materials.append(mat)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(novo.data)
    bm.verts.ensure_lookup_table()
    fora = [v for v in bm.verts if v.index not in vertices]
    bmesh.ops.delete(bm, geom=fora, context="VERTS")
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * afastamento
    bm.to_mesh(novo.data)
    bm.free()
    for p in novo.data.polygons:
        p.material_index = 0
        p.use_smooth = True
    if espessura > 0:
        mod = novo.modifiers.new("espessura", "SOLIDIFY")
        mod.thickness = espessura
        mod.offset = 1
        _ativar(novo)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    _skin(novo, corpo.parent)
    mat.use_backface_culling = False
    if ocultar:
        ocultar_pele(corpo, vertices)
    return novo


def vestir(obj, corpo, arm=None, mistura: str = "POLYINTERP_NEAREST"):
    """
    Rigga uma peça modelada à parte (saia, capuz, manto...): copia os pesos do
    vértice/face mais próximo do corpo e liga ao esqueleto.
    """
    arm = arm or corpo.parent
    for g in corpo.vertex_groups:
        if g.name not in obj.vertex_groups:
            obj.vertex_groups.new(name=g.name)
    mod = obj.modifiers.new("pesos", "DATA_TRANSFER")
    mod.object = corpo
    mod.use_vert_data = True
    mod.data_types_verts = {"VGROUP_WEIGHTS"}
    mod.vert_mapping = mistura
    mod.layers_vgroup_select_src = "ALL"
    mod.layers_vgroup_select_dst = "NAME"
    _ativar(obj)
    # o corpo deve estar na pose de descanso para a transferência
    arm_mods = [m for m in corpo.modifiers if m.type == "ARMATURE"]
    for m in arm_mods:
        m.show_viewport = False
    bpy.ops.object.datalayout_transfer(modifier=mod.name)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    for m in arm_mods:
        m.show_viewport = True
    _limpa_grupos_vazios(obj)
    _skin(obj, arm)
    for m in obj.data.materials:
        if m:
            m.use_backface_culling = False
    return obj


def prender(obj, arm, osso: str):
    """Acessório rígido (cajado, livro, campainha...): 100% preso a um osso."""
    obj.vertex_groups.clear()
    vg = obj.vertex_groups.new(name=osso)
    vg.add([v.index for v in obj.data.vertices], 1.0, "REPLACE")
    _skin(obj, arm)
    return obj


def afastar(obj, alvos, folga: float = 0.01) -> int:
    """
    Empurra para fora os vértices de `obj` que estão dentro de alguma malha de
    `alvos`, ou a menos de `folga` metros dela (pose de descanso; as normais dos
    alvos precisam apontar para fora, como as do corpo). Útil para peças
    modeladas à parte (capuz, saia, capa) não atravessarem o corpo/roupa.
    Retorna quantos vértices foram movidos. Chame antes de `vestir`/`prender`.
    """
    import bmesh
    from mathutils.bvhtree import BVHTree
    if not isinstance(alvos, (list, tuple)):
        alvos = [alvos]
    arvores = []
    for a in alvos:
        bm = bmesh.new()
        bm.from_mesh(a.data)
        bm.transform(a.matrix_world)
        bm.normal_update()
        arvores.append(BVHTree.FromBMesh(bm))
        bm.free()
    mw = obj.matrix_world
    inv = mw.inverted()
    movidos = 0
    for v in obj.data.vertices:
        p = mw @ v.co
        mudou = False
        for t in arvores:
            loc, nor, _, _ = t.find_nearest(p)
            if loc is None:
                continue
            s = (p - loc).dot(nor)
            if s < folga:
                p = p + nor * (folga - s)
                mudou = True
        if mudou:
            v.co = inv @ p
            movidos += 1
    obj.data.update()
    return movidos


def transferir_grupos(obj, mapa: dict[str, str]):
    """
    Soma os pesos dos grupos `origem` no grupo `destino` e apaga a origem
    (ex.: {"mixamorig:LeftHand": "mixamorig:LeftForeArm"} para a boca de uma
    manga larga não torcer com o punho).
    """
    for origem, destino in mapa.items():
        g_o = obj.vertex_groups.get(origem)
        if g_o is None:
            continue
        g_d = obj.vertex_groups.get(destino) or obj.vertex_groups.new(name=destino)
        for v in obj.data.vertices:
            w = next((g.weight for g in v.groups if g.group == g_o.index), 0.0)
            if w > 0:
                atual = next((g.weight for g in v.groups if g.group == g_d.index), 0.0)
                g_d.add([v.index], min(1.0, atual + w), "REPLACE")
        obj.vertex_groups.remove(g_o)


def pesos_saia(obj, z_topo: float, z_solta: float, largura: float = 0.07,
               tras: float = 0.55, y_centro: float = 0.0, z_joelho: float | None = None,
               canela: float = 0.0, canela_tras: float = 0.0, forca: float = 1.0):
    """
    Pesos de saia/hábito longo sem ossos extras (já ligada ao esqueleto com
    `vestir`): perto da cintura (z >= z_topo) 100% Hips; descendo até z_solta
    passa a seguir a coxa do seu lado (LeftUpLeg em +X, RightUpLeg em -X), com
    transição suave de largura `largura` no meio, para frente e costas não
    rasgarem entre as pernas. Joelho e canela não puxam a saia (a barra não
    dobra para trás). `tras` (0..1) é quanto a parte de trás segue a coxa:
    menos de 1 evita a canela atravessar a saia quando a coxa sobe.
    `canela` (0..1, com `z_joelho`): quanto a FRENTE da saia abaixo do joelho
    segue a canela, para o pano cair sobre o joelho dobrado em vez de virar
    uma tábua para a frente. `canela_tras` faz o mesmo na parte de trás (a
    saia vira uma "calça larga" abaixo do joelho e a canela não a atravessa).
    `forca` (0..1) é o teto do que segue a perna: com 0,2–0,4 a saia em godê
    mantém o cone em A em vez de afunilar nas pernas (o resto é Hips).
    """
    def suave(a, b, x):
        t = min(1.0, max(0.0, (x - a) / (b - a)))
        return t * t * (3 - 2 * t)

    nomes = (P + "Hips", P + "LeftUpLeg", P + "RightUpLeg", P + "LeftLeg", P + "RightLeg")
    for g in list(obj.vertex_groups):
        obj.vertex_groups.remove(g)
    grupos = [obj.vertex_groups.new(name=n) for n in nomes]
    mw = obj.matrix_world
    for v in obj.data.vertices:
        p = mw @ v.co
        f = suave(z_topo, z_solta, p.z) if z_solta < z_topo else 1.0
        tr = suave(y_centro - 0.04, y_centro + 0.10, p.y)
        f *= forca * (1.0 - (1.0 - tras) * tr)
        lado = suave(-largura, largura, p.x)
        k = 0.0
        if z_joelho is not None and canela > 0:
            k = suave(z_joelho + 0.02, z_joelho - 0.14, p.z) * (canela * (1.0 - tr) + canela_tras * tr)
        ws = (1.0 - f, f * lado * (1 - k), f * (1.0 - lado) * (1 - k), f * lado * k,
              f * (1.0 - lado) * k)
        for g, w in zip(grupos, ws):
            if w > 1e-4:
                g.add([v.index], w, "REPLACE")
    return obj


def _limpa_grupos_vazios(obj):
    usados = {g.group for v in obj.data.vertices for g in v.groups if g.weight > 1e-4}
    # decide pelos NOMES antes de apagar: remover um grupo renumera os seguintes
    vazios = [g.name for g in obj.vertex_groups if g.index not in usados]
    for nome in vazios:
        obj.vertex_groups.remove(obj.vertex_groups[nome])


# --------------------------------------------------------------------------
# Exportação e renders
# --------------------------------------------------------------------------

def _limitar_influencias(arm, maximo: int = 4):
    for obj in _malhas_do_rig(arm):
        _ativar(obj)
        bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=maximo)
        bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)


# (antes, depois): chamados em volta do export FBX. O estudio/texturas.py registra aqui
# o "assar" da cor e da rugosidade, porque o exportador FBX só leva imagens ligadas
# direto no Principled (ver estudio/guias/materiais-pbr.md, seção 4).
GANCHOS_FBX: list = []


def exportar_fbx(caminho, animacoes: bool = False):
    """FBX para Unity/Mixamo. Com animacoes=True, cada ação do Blender vira um take
    `<armadura>|<ação>` (guia rig-tecido-animacao.md, seção 4)."""
    if animacoes:
        anim = dict(bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False,
                    bake_anim_use_all_bones=True, bake_anim_force_startend_keying=True,
                    bake_anim_simplify_factor=0.0, bake_anim_step=1.0)
    else:
        anim = dict(bake_anim=False)
    estados = [(depois, antes()) for antes, depois in GANCHOS_FBX]
    try:
        bpy.ops.export_scene.fbx(
            filepath=str(caminho), use_selection=False, object_types={"ARMATURE", "MESH"},
            add_leaf_bones=False, use_armature_deform_only=True,
            apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
            mesh_smooth_type="FACE", path_mode="COPY", embed_textures=True, **anim)
    finally:
        for depois, estado in reversed(estados):
            depois(estado)
    _sem_caminhos_da_maquina(caminho)
    return pathlib.Path(caminho)


def _sem_caminhos_da_maquina(caminho) -> None:
    """O exportador grava o caminho absoluto das texturas (já embutidas) no .fbx. Troca a
    pasta por um relativo do MESMO tamanho ("./././"), que não desloca o binário."""
    caminho = pathlib.Path(caminho)
    dados = caminho.read_bytes()
    pastas = {str(caminho.parent), str(caminho.parent.resolve())}
    if bpy.data.filepath:
        pastas.add(str(pathlib.Path(bpy.data.filepath).parent))
    for pasta in pastas:
        b = (pasta.rstrip("/") + "/").encode()
        dados = dados.replace(b, b"./" * (len(b) // 2) + b"/" * (len(b) % 2))
    caminho.write_bytes(dados)


def _entrar_na_acao(arm, nome: str) -> None:
    """Põe o esqueleto no 1º quadro da ação `nome`."""
    pose_descanso(arm)
    ac = bpy.data.actions[nome]
    ad = arm.animation_data or arm.animation_data_create()
    ad.action = ac
    if ad.action_slot is None and ac.slots:
        ad.action_slot = ac.slots[0]
    bpy.context.scene.frame_set(int(ac.frame_range[0]))
    bpy.context.view_layer.update()


def gerar_saidas_rig(pasta, nome: str, arm, pose: dict | None = None,
                     pose_teste: dict | None = None, fbx: bool = True,
                     animacoes: bool = False, acao_preview: str | None = None,
                     camera_preview: dict | None = None) -> dict:
    """
    Exporta <nome>.glb (+ <nome>.fbx para Mixamo/Unity) com esqueleto e pesos,
    e renderiza: tpose.png (descanso), preview.png e silhueta.png (pose de
    apresentação) e rig_teste.png (pose exagerada para conferir deformação).
    animacoes=True (personagem com animacao.py): exporta todas as ações do Blender
    (uma faixa NLA muda por ação, nenhuma ativa) no .glb e no .fbx, a 30 fps, com o
    descanso em T-pose. Sem ações, o padrão continua igual (Janaína).
    acao_preview="idle-loop": preview.png e silhueta.png saem do 1º quadro dessa ação
    (a pose que o jogo mostra), em vez da pose de apresentação.
    camera_preview: azimute/elevacao do preview.png (ex.: câmera baixa, para o rosto
    aparecer sob um capuz).
    """
    import blender_lib as bl
    pasta = pathlib.Path(pasta)
    arm.name = nome
    arm.data.name = nome + "_esqueleto"
    _limitar_influencias(arm)
    pose_descanso(arm)
    bpy.ops.object.select_all(action="DESELECT")
    anim = dict(export_animations=False)
    acoes = []
    if animacoes:
        bpy.context.scene.render.fps, bpy.context.scene.render.fps_base = 30, 1.0
        if arm.animation_data:
            arm.animation_data.action = None          # o descanso fica em T-pose
            acoes = [t.name for t in arm.animation_data.nla_tracks]
        anim = dict(export_animations=True, export_animation_mode="ACTIONS",
                    export_force_sampling=True, export_frame_step=1,
                    export_anim_slide_to_zero=True, export_reset_pose_bones=True)
    bpy.ops.export_scene.gltf(
        filepath=str(pasta / f"{nome}.glb"), export_format="GLB", export_apply=False,
        export_skins=True, export_cameras=False,
        export_lights=False, export_yup=True, export_influence_nb=4, **anim)
    if fbx:
        exportar_fbx(pasta / f"{nome}.fbx", animacoes=animacoes)

    malhas = _malhas_do_rig(arm)
    mn, mx = bl.limites()
    saidas = {
        "glb": str(pasta / f"{nome}.glb"),
        "altura_m": round(mx.z - mn.z, 3),
        "ossos": len(arm.data.bones),
        "malhas": len(malhas),
        "triangulos": sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in malhas),
    }
    if acoes:
        saidas["acoes"] = acoes
    bl.renderizar_preview(pasta / "tpose.png", azimute=20)
    posar(arm, POSE_APRESENTACAO if pose is None else pose)
    if acao_preview:
        _entrar_na_acao(arm, acao_preview)
    bl.renderizar_preview(pasta / "preview.png", **(camera_preview or {}))
    bl.renderizar_silhueta(pasta / "silhueta.png")
    if acao_preview:
        arm.animation_data.action = None
    bl._registrar_iteracao(pasta, saidas)
    posar(arm, {**(POSE_APRESENTACAO if pose is None else pose), **(pose_teste or POSE_TESTE)})
    bl.renderizar_preview(pasta / "rig_teste.png", azimute=35)
    pose_descanso(arm)
    print("[estudio] " + json.dumps(saidas, ensure_ascii=False))
    return saidas
