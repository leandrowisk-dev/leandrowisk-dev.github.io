"""
Animador: ossos secundários, pesos, molas e ações do Venâncio Cardo.

Chamado pelo modelo.py antes das saídas (`aplicar`). Usa a biblioteca
estudio/animacao.py (FK/IK, mola dos sec_*, gravação das ações). Ver animacao.md.

Convenções (as de humano.posar / _normalizar_rolls): +X = esquerda do
personagem, -Y = frente, Z = cima. Rotações FK em graus (X+ inclina a coluna para
a frente, X- levanta a coxa, X+ dobra o joelho e o cotovelo, Z- abaixa o braço
esquerdo e Z+ o direito; Z+ fecha os dedos da direita e Z- os da esquerda).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
# a biblioteca tem o mesmo nome deste arquivo: carrega pelo caminho
if "estudio_animacao" not in sys.modules:
    import importlib.util
    _spec = importlib.util.spec_from_file_location("estudio_animacao", AQUI.parents[1] / "estudio" / "animacao.py")
    sys.modules["estudio_animacao"] = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(sys.modules["estudio_animacao"])
A = sys.modules["estudio_animacao"]
Curva, Mola, suave, ease, lerp, rot_mundo, euler_basis = (
    A.Curva, A.Mola, A.suave, A.ease, A.lerp, A.rot_mundo, A.euler_basis)

P = "mixamorig:"

# ==========================================================================
# 1. Ossos secundários (37 extras = orçamento do guia, seção 2)
# ==========================================================================
# Barra do hábito: 8 colunas x 3 ossos. Ângulo em volta do quadril (0 = frente,
# +90 = esquerda/+X).
COLUNAS = {"F": 0, "FE": 45, "E": 90, "TE": 135, "T": 180, "TD": -135, "D": -90, "FD": -45}
Z_BARRA = (0.86, 0.60, 0.34, 0.06)        # cabeças dos ossos 1..3 e ponta do 3
Y_EIXO_SAIA = -0.02                       # eixo da saia (modelo.py: y_centro)
Z_SEC_SAIA = (0.80, 0.70)                 # acima: pesos_saia; abaixo: só sec_barra
# Pesos da saia do modelo.py (pesos_saia), usados como "alvo" da mola: a barra
# segue a coxa como antes, agora com atraso, inércia e colisão.
PESOS_SAIA = dict(z_topo=0.97, z_solta=0.62, largura=0.07, tras=0.9, y_centro=-0.02,
                  z_joelho=0.50, canela=0.8, canela_tras=0.7)
# Mozeta: só as costas balançam (2 colunas x 2). Os lados ficam com os pesos de
# braço do Modelador (limitar_bracos 20%), senão a ponta da mozeta ficaria
# parada em Spine2 com o braço abaixado e o braço a atravessaria.
CAPA = {"TE": 0.11, "TD": -0.11}
Z_CAPA = (1.38, 1.25, 1.10)
CAPUZ = [(0.0, -0.02, 1.75), (0.0, 0.008, 1.82), (0.0, 0.043, 1.89)]
CORRENTE = [(0.148, -0.151, 0.986), (0.232, -0.146, 0.887), (0.309, -0.104, 0.934)]
LIVRO_CENTRO = (0.316, -0.038, 0.79)
FITA = [(0.344, 0.016, 0.652), (0.353, 0.010, 0.447)]
CAMPAINHA = [(-0.81, -0.684, 1.29), (-0.812, -0.537, 1.289)]     # descanso (T-pose)
CRANIO = [(-0.21, -0.05, 0.992), (-0.295, -0.058, 0.822)]
ROSARIO = [(0.708, -0.05, 1.338), (0.757, -0.173, 1.06)]         # descanso (T-pose)

ORIGINAIS: dict = {}          # pesos antes do Animador, para o _mixamo.fbx


def _ids(ob):
    return {nome: int(i) for i, nome in json.loads(ob["pecas"]).items()}


def _vertices_da_peca(ob, nome):
    ids = _ids(ob)
    at = ob.data.attributes["peca"].data
    return [v.index for v in ob.data.vertices if at[v.index].value == ids[nome]]


def _ilhas(ob, indices):
    sel = set(indices)
    adj = {i: [] for i in sel}
    for e in ob.data.edges:
        a, b = e.vertices
        if a in sel and b in sel:
            adj[a].append(b)
            adj[b].append(a)
    vistos, out = set(), []
    for s in sel:
        if s in vistos:
            continue
        pilha, comp = [s], []
        vistos.add(s)
        while pilha:
            x = pilha.pop()
            comp.append(x)
            for y in adj[x]:
                if y not in vistos:
                    vistos.add(y)
                    pilha.append(y)
        out.append(comp)
    return out


def _centro(ob, comp):
    return sum((ob.data.vertices[i].co for i in comp), Vector()) / len(comp)


def _bvh_peca(ob, nome):
    ids = _ids(ob)
    at = ob.data.attributes["peca"].data
    vs = [v.co.copy() for v in ob.data.vertices]
    fs = [tuple(p.vertices) for p in ob.data.polygons if all(at[i].value == ids[nome] for i in p.vertices)]
    return BVHTree.FromPolygons(vs, fs)


def _ponto_saia(bvh, ang, z):
    a = math.radians(ang)
    d = Vector((math.sin(a), -math.cos(a), 0))
    o = Vector((0, Y_EIXO_SAIA, z))
    hit = bvh.ray_cast(o, d, 1.0)[0]
    return hit


def pontos_barra(roupa):
    """Cabeças/pontas das cadeias da barra, sobre o pano (descanso)."""
    bvh = _bvh_peca(roupa, "habito_saia")
    out = {}
    for col, ang in COLUNAS.items():
        pts = []
        for z in Z_BARRA:
            h = _ponto_saia(bvh, ang, z)
            if h is None:                 # entalhe da barra: estende a reta de cima
                h = pts[-1] + (pts[-1] - pts[-2]) * ((pts[-1].z - z) / (pts[-2].z - pts[-1].z))
            pts.append(h)
        out[col] = pts
    return out


def pontos_capa(roupa):
    ids = _ids(roupa)
    at = roupa.data.attributes["peca"].data
    vs = [v.co.copy() for v in roupa.data.vertices]
    fs = [tuple(p.vertices) for p in roupa.data.polygons
          if all(at[i].value == ids["mozeta"] for i in p.vertices)]
    bvh = BVHTree.FromPolygons(vs, fs)
    out = {}
    for col, x in CAPA.items():
        pts = []
        for z in Z_CAPA:
            h = bvh.ray_cast(Vector((x, 0.35, z)), Vector((0, -1, 0)), 1.0)[0]   # de trás para a frente
            pts.append(h if h is not None else Vector((x, 0.15, z)))
        out[col] = pts
    return out


def criar_ossos(arm, roupa):
    """Cria as 37 cadeias sec_ (filhas de ossos Mixamo, que ficam intactos)."""
    barra, capa = pontos_barra(roupa), pontos_capa(roupa)
    cadeias = []          # (pai, [(nome, cabeça, ponta)])
    for col, pts in barra.items():
        cadeias.append((P + "Hips", [(f"sec_barra_{col}{i + 1}", pts[i], pts[i + 1]) for i in range(3)]))
    for col, pts in capa.items():
        cadeias.append((P + "Spine2", [(f"sec_capa_{col}{i + 1}", pts[i], pts[i + 1]) for i in range(2)]))
    cadeias.append((P + "Head", [(f"sec_capuz_{i + 1}", Vector(CAPUZ[i]), Vector(CAPUZ[i + 1])) for i in range(2)]))
    c = [Vector(p) for p in CORRENTE]
    cadeias.append((P + "Hips", [("sec_corrente_1", c[0], c[1]), ("sec_corrente_2", c[1], c[2]),
                                 ("sec_livro", c[2], Vector(LIVRO_CENTRO)),
                                 ("sec_fita_1", Vector(FITA[0]), Vector(FITA[1]))]))
    cadeias.append((P + "RightHand", [("sec_campainha_1", Vector(CAMPAINHA[0]), Vector(CAMPAINHA[1]))]))
    cadeias.append((P + "Hips", [("sec_cranio_1", Vector(CRANIO[0]), Vector(CRANIO[1]))]))
    cadeias.append((P + "LeftHand", [("sec_rosario_1", Vector(ROSARIO[0]), Vector(ROSARIO[1]))]))

    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    for pai, ossos in cadeias:
        anterior = eb[pai]
        for nome, cab, ponta in ossos:
            b = eb.new(nome)
            b.head, b.tail = cab, ponta
            y = (ponta - cab).normalized()
            ref = Vector((1, 0, 0)).cross(y)
            if ref.length < 1e-3:
                ref = Vector((0, -1, 0))
            b.align_roll(ref)
            b.parent = anterior
            b.use_connect = (anterior.name.startswith("sec_") and (anterior.tail - cab).length < 1e-5)
            b.use_deform = True
            anterior = b
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.rotation_mode = "XYZ"
    return [n for _, ossos in cadeias for n, _, _ in ossos]


# ---- pesos ----------------------------------------------------------------

def _pesos(ob):
    """{vértice: {grupo: peso}}"""
    nomes = {g.index: g.name for g in ob.vertex_groups}
    return {v.index: {nomes[g.group]: g.weight for g in v.groups if g.weight > 0}
            for v in ob.data.vertices}


def _gravar(ob, novos: dict, maximo=4):
    """Escreve {v: {grupo: peso}} (só esses vértices), com no máximo 4 influências
    e normalizado."""
    for v, ws in novos.items():
        top = sorted(((w, g) for g, w in ws.items() if w > 1e-4), reverse=True)[:maximo]
        s = sum(w for w, _ in top) or 1.0
        for g in ob.vertex_groups:
            g.remove([v])
        for w, g in top:
            grupo = ob.vertex_groups.get(g) or ob.vertex_groups.new(name=g)
            grupo.add([v], w / s, "REPLACE")


def _guardar(ob, indices, atuais):
    d = ORIGINAIS.setdefault(ob.name, {})
    for v in indices:
        d.setdefault(v, dict(atuais[v]))


def _mistura(orig: dict, sec: dict, s: float):
    out = {g: w * (1 - s) for g, w in orig.items()}
    for g, w in sec.items():
        out[g] = out.get(g, 0.0) + w * s
    return out


def pesar(arm, roupa, cajado, acessorios):
    """Pesos dos sec_: macios no pano (sem rasgar na transição) e rígidos nos objetos
    (corrente por elo, livro, sino, crânio, contas)."""
    # --- barra (saia + pontas da estola + pontas do cinto, que já seguiam a saia)
    atuais = _pesos(roupa)
    idx = []
    for nome in ("habito_saia", "estola_pontas", "estola_ossos_pontas", "cinto_corda"):
        idx += _vertices_da_peca(roupa, nome)
    novos = {}
    cols = list(COLUNAS.items())
    for v in idx:
        co = roupa.data.vertices[v].co
        s = suave(Z_SEC_SAIA[0], Z_SEC_SAIA[1], co.z)
        if s <= 0:
            continue
        ang = math.degrees(math.atan2(co.x, -(co.y - Y_EIXO_SAIA)))
        k = math.floor(ang / 45.0)
        t = ang / 45.0 - k
        nomes_col = {round(a / 45) % 8: c for c, a in cols}
        ca, cb = nomes_col[k % 8], nomes_col[(k + 1) % 8]
        v1 = 1 - suave(0.67, 0.53, co.z)
        v3 = suave(0.41, 0.27, co.z)
        v2 = 1 - v1 - v3
        sec = {}
        for col, wc in ((ca, 1 - t), (cb, t)):
            for i, wv in enumerate((v1, v2, v3)):
                if wc * wv > 1e-4:
                    sec[f"sec_barra_{col}{i + 1}"] = sec.get(f"sec_barra_{col}{i + 1}", 0) + wc * wv
        novos[v] = _mistura(atuais[v], sec, s)
    # --- mozeta (costas)
    for v in _vertices_da_peca(roupa, "mozeta"):
        co = roupa.data.vertices[v].co
        s = suave(1.36, 1.30, co.z) * suave(0.02, 0.07, co.y) * (1 - suave(0.19, 0.26, abs(co.x)))
        if s <= 0:
            continue
        te = suave(-0.07, 0.07, co.x)
        b2 = suave(1.29, 1.21, co.z)
        sec = {}
        for col, wc in (("TE", te), ("TD", 1 - te)):
            for i, wv in enumerate((1 - b2, b2)):
                if wc * wv > 1e-4:
                    sec[f"sec_capa_{col}{i + 1}"] = wc * wv
        novos[v] = _mistura(atuais[v], sec, s)
    # --- ponta do capuz
    for v in _vertices_da_peca(roupa, "capuz"):
        co = roupa.data.vertices[v].co
        s = suave(1.735, 1.79, co.z) * suave(-0.16, -0.08, co.y)
        if s <= 0:
            continue
        b2 = suave(1.80, 1.845, co.z)
        novos[v] = _mistura(atuais[v], {"sec_capuz_1": 1 - b2, "sec_capuz_2": b2}, s)
    _guardar(roupa, novos.keys(), atuais)
    _gravar(roupa, novos)

    # --- acessórios: corrente por elo, livro, fita, crânio e rosário (rígidos)
    atuais = _pesos(acessorios)
    novos = {}
    elos = sorted(_ilhas(acessorios, _vertices_da_peca(acessorios, "corrente")),
                  key=lambda c: (Vector(CORRENTE[0]) - _centro(acessorios, c)).length)
    for i, comp in enumerate(elos):          # 9 elos do arco + toco de 2 na argola
        osso = "sec_corrente_1" if i < 5 else ("sec_corrente_2" if i < 9 else "sec_livro")
        for v in comp:
            novos[v] = {osso: 1.0}
    mi = [m.name for m in acessorios.data.materials].index("vermelho_rubrica")
    fita = {i for p in acessorios.data.polygons if p.material_index == mi for i in p.vertices}
    for v in _vertices_da_peca(acessorios, "livro_capa"):
        if v in fita:
            w = suave(0.64, 0.60, acessorios.data.vertices[v].co.z)
            novos[v] = {"sec_livro": 1 - w, "sec_fita_1": w}
        else:
            novos[v] = {"sec_livro": 1.0}
    no = Vector(CRANIO[0])
    for comp in _ilhas(acessorios, _vertices_da_peca(acessorios, "cranio_cinto")):
        c = _centro(acessorios, comp)
        if (c - no).length < 0.02:                     # nó no cinto: fica no quadril
            continue
        zs = [acessorios.data.vertices[v].co.z for v in comp]
        if max(zs) > 0.95:                             # cordão: dobra perto do nó
            for v in comp:
                w = suave(0.005, 0.045, (acessorios.data.vertices[v].co - no).length)
                novos[v] = {P + "Hips": 1 - w, "sec_cranio_1": w}
        else:
            for v in comp:
                novos[v] = {"sec_cranio_1": 1.0}
    for comp in _ilhas(acessorios, _vertices_da_peca(acessorios, "rosario")):
        c = _centro(acessorios, comp)
        if c.z > ROSARIO[0][2] + 0.002 or c.x < 0.70:   # voltas no punho
            continue
        for v in comp:
            z = acessorios.data.vertices[v].co.z if len(comp) > 40 else c.z
            w = suave(ROSARIO[0][2] + 0.002, ROSARIO[0][2] - 0.035, z)
            novos[v] = {P + "LeftHand": 1 - w, "sec_rosario_1": w}
    _guardar(acessorios, novos.keys(), atuais)
    _gravar(acessorios, novos)

    # --- campainha: tudo menos o arame preso ao crânio
    atuais = _pesos(cajado)
    novos = {}
    for comp in _ilhas(cajado, _vertices_da_peca(cajado, "campainha")):
        c = _centro(cajado, comp)
        if c.y < CAMPAINHA[0][1] + 0.002 and abs(c.x - CAMPAINHA[0][0]) > 0.006:
            continue                                     # arame sob o queixo
        for v in comp:
            novos[v] = {"sec_campainha_1": 1.0}
    _guardar(cajado, novos.keys(), atuais)
    _gravar(cajado, novos)


def devolver_pesos():
    """Volta os pesos de antes do Animador (para o FBX do Mixamo)."""
    for nome, d in ORIGINAIS.items():
        ob = bpy.data.objects[nome]
        _gravar(ob, d)
        for g in list(ob.vertex_groups):
            if g.name.startswith("sec_"):
                ob.vertex_groups.remove(g)


# ==========================================================================
# 2. Molas (as mesmas cadeias que o animacao.md configura na engine)
# ==========================================================================

class Saia:
    """Alvo da barra: o ponto de descanso de cada junta levado pelos pesos_saia
    (Hips, coxa e canela), como a saia andava antes, + colisão com as pernas."""

    def __init__(self, esq, roupa):
        import humano
        self.esq = esq
        self.pts = {}
        for col in COLUNAS:
            self.pts[col] = [esq.rest[f"sec_barra_{col}{i + 1}"].translation.copy() for i in range(3)]
            self.pts[col].append((esq.rest[f"sec_barra_{col}3"] @ Vector((0, esq.comp[f"sec_barra_{col}3"], 0))))
        me = bpy.data.meshes.new("_alvos_saia")
        todos = [p for col in COLUNAS for p in self.pts[col]]
        me.from_pydata([tuple(p) for p in todos], [], [])
        ob = bpy.data.objects.new("_alvos_saia", me)
        bpy.context.scene.collection.objects.link(ob)
        humano.pesos_saia(ob, **PESOS_SAIA)
        nomes = {g.index: g.name for g in ob.vertex_groups}
        pesos = [{nomes[g.group]: g.weight for g in v.groups} for v in me.vertices]
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(me)
        self.pesos = {}
        k = 0
        for col in COLUNAS:
            self.pesos[col] = pesos[k:k + 4]
            k += 4

    def alvos(self, col):
        esq = self.esq
        inv = {n: esq.rest[n].inverted() for n in
               (P + "Hips", P + "LeftUpLeg", P + "RightUpLeg", P + "LeftLeg", P + "RightLeg")}

        def f(q, W):
            out = []
            for j in (1, 2, 3):
                p0 = self.pts[col][j]
                p = Vector()
                for osso, w in self.pesos[col][j].items():
                    p += (W[osso] @ inv[osso] @ p0) * w
                out.append(p)
            return out
        return f


def colisores_pernas(raio_coxa=0.10, raio_canela=0.078, raio_pe=0.06):
    def f(W):
        cols = []
        for lado in ("Left", "Right"):
            cols.append(("capsula", W[P + lado + "UpLeg"].translation, W[P + lado + "Leg"].translation, raio_coxa))
            cols.append(("capsula", W[P + lado + "Leg"].translation, W[P + lado + "Foot"].translation, raio_canela))
            cols.append(("capsula", W[P + lado + "Foot"].translation, W[P + lado + "ToeBase"].translation, raio_pe))
        return cols
    return f


def colisores_lado(lado, raio):
    def f(W):
        return [("capsula", W[P + lado + "UpLeg"].translation, W[P + lado + "Leg"].translation, raio),
                ("capsula", W[P + lado + "Leg"].translation, W[P + lado + "Foot"].translation, raio * 0.75)]
    return f


def montar_molas(esq, roupa):
    saia = Saia(esq, roupa)
    molas = []
    pernas = colisores_pernas()
    for col in COLUNAS:
        molas.append(Mola([f"sec_barra_{col}{i}" for i in (1, 2, 3)], k=170, c=15, pendurar=0.2,
                          alvos=saia.alvos(col), colisores=pernas, raio=0.012,
                          limite=50, amostras=(0.33, 0.66), chao=0.0))
    # costas da mozeta: plano 1,5 cm para dentro do pano, preso em Spine2
    s2 = esq.rest[P + "Spine2"]
    n_rest = Vector((0, 1, 0))                      # costas (+Y) no descanso

    def costas(W):
        M = W[P + "Spine2"] @ s2.inverted()
        n = (M.to_3x3() @ n_rest).normalized()
        out = []
        for col in CAPA:
            p0 = esq.rest[f"sec_capa_{col}1"].translation - n_rest * 0.035
            out.append(("plano", M @ p0, n))
        return out
    for col in CAPA:
        molas.append(Mola([f"sec_capa_{col}1", f"sec_capa_{col}2"], k=110, c=10, pendurar=0.25,
                          colisores=costas, raio=0.01, limite=40))
    molas.append(Mola(["sec_capuz_1", "sec_capuz_2"], k=140, c=11, pendurar=0.15, raio=0.0, limite=22))
    molas.append(Mola(["sec_corrente_1", "sec_corrente_2", "sec_livro", "sec_fita_1"], k=60, c=4.5,
                      pendurar=0.6, colisores=colisores_lado("Left", 0.125),
                      raio={"sec_corrente_1": 0.01, "sec_corrente_2": 0.01, "sec_livro": 0.06, "sec_fita_1": 0.01},
                      limite=55))
    molas.append(Mola(["sec_campainha_1"], k=65, c=1.6, pendurar=0.85, raio=0.0, limite=40))
    molas.append(Mola(["sec_cranio_1"], k=52, c=3.0, pendurar=0.7, colisores=colisores_lado("Right", 0.105),
                      raio=0.06, limite=50))
    molas.append(Mola(["sec_rosario_1"], k=36, c=2.4, pendurar=0.8, raio=0.0, limite=60))
    return molas


def ajustar_molas(molas, nome, **kw):
    for m in molas:
        if nome in m.ossos[0]:
            for k, v in kw.items():
                setattr(m, k, v)


# ==========================================================================
# 3. Pose estática com os sec_ (apresentação e rig_teste)
# ==========================================================================

def basis_de_pose(pose: dict) -> dict:
    return {n: euler_basis(v) for n, v in pose.items()}


def completar_pose(esq, molas, pose: dict, quadros=60) -> dict:
    """Assenta as molas na pose (como a física faria parada) e devolve a pose com
    os sec_* em graus, no formato de humano.posar."""
    seq = [basis_de_pose(pose) for _ in range(quadros)]
    A.simular_molas(esq, seq, molas, ciclo=False, aquecer=0, mistura_fim=0)
    out = dict(pose)
    for nome, M in seq[-1].items():
        if nome.startswith("sec_"):
            e = M.to_quaternion().to_euler("XYZ")
            out[nome] = tuple(round(math.degrees(a), 3) for a in e)
    return out


# ==========================================================================
# 4. Controles: o que cada quadro descreve (resolvido por FK + IK)
# ==========================================================================
LADOS = ("Left", "Right")
TORNOZELO = 0.07            # altura do tornozelo com o pé chato (sola em z = 0)
BOLA = Vector((0, -0.144, -0.07))     # do tornozelo ao apoio da bola do pé
CALC = Vector((0, 0.05, -0.07))       # do tornozelo ao apoio do calcanhar


class Quadro:
    """Controles de um quadro."""

    def __init__(self):
        self.fk = {}                       # osso -> (rx, ry, rz) graus
        self.quadril = (Vector((0, 0, 1)), Matrix.Identity(3))
        self.pes = {}                      # lado -> (tornozelo, R pé, R dedos)
        self.polo_pe = {}
        self.mao_d = None                  # Matrix 4x4 (mão direita no mundo)
        self.polo_d = None
        self.mao_e = None
        self.polo_e = None


def pe(x, y, lift=0.0, pitch=0.0, yaw=0.0, contato=None):
    """Tornozelo e rotações do pé a partir do ponto do chão sob o tornozelo (pé
    chato), da altura extra, do pitch (+ = calcanhar sobe girando na bola do pé;
    - = ponta sobe girando no calcanhar) e do yaw (+ = ponta para +X)."""
    Rz = rot_mundo(0, 0, yaw)
    Rx = rot_mundo(pitch, 0, 0)
    plano = Vector((x, y, TORNOZELO))
    piv = BOLA if pitch >= 0 else CALC
    apoio = plano + Rz @ piv
    tz = apoio - Rz @ Rx @ piv
    tz.z += lift
    if contato is None:
        contato = 1.0 - suave(0.0, 0.025, lift)
    Rp = Rz @ Rx
    Rd = Rz @ rot_mundo(max(pitch, 0.0) * (1 - contato) + min(pitch, 0.0), 0, 0)
    return tz, Rp, Rd


class Ator:
    """Resolve controles em basis, com o cajado e as molas do Venâncio."""

    def __init__(self, arm, esq, molas, POSE):
        self.arm, self.esq, self.molas, self.POSE = arm, esq, molas, POSE
        bp = basis_de_pose(POSE)
        W = esq.mundo(bp)
        self.W_pose = W
        H0 = W[P + "RightHand"].copy()
        self.H0 = H0
        # cajado: pontas da haste no espaço do osso da mão
        caj = bpy.data.objects["cajado"]
        idx = _vertices_da_peca(caj, "cajado_haste")
        rest_h = esq.rest[P + "RightHand"]
        L = W[P + "RightHand"] @ rest_h.inverted()
        pts = [L @ caj.data.vertices[i].co for i in idx]
        self.T0 = min(pts, key=lambda p: p.z).copy()
        self.Topo0 = max(pts, key=lambda p: p.z).copy()
        self.a0 = (self.Topo0 - self.T0).normalized()
        h = H0.translation
        self.G0 = self.T0 + self.a0 * (h - self.T0).dot(self.a0)   # pega no eixo
        self.Lg = (self.G0 - self.T0).length
        self.Lt = (self.Topo0 - self.G0).length
        Sh, El = W[P + "RightArm"].translation, W[P + "RightForeArm"].translation
        u = (h - Sh).normalized()
        pp = (El - Sh) - u * (El - Sh).dot(u)
        self.polo_d_local = W[P + "Spine2"].to_3x3().inverted() @ pp.normalized()
        # mão esquerda da apresentação (chamado)
        self.HE0 = W[P + "LeftHand"].copy()
        Sh, El = W[P + "LeftArm"].translation, W[P + "LeftForeArm"].translation
        u = (self.HE0.translation - Sh).normalized()
        pp = (El - Sh) - u * (El - Sh).dot(u)
        self.polo_e_local = W[P + "Spine2"].to_3x3().inverted() @ pp.normalized()

    # -- cajado -----------------------------------------------------------
    def _giro(self, a, yaw):
        Rz = rot_mundo(0, 0, yaw)
        a_y = Rz @ self.a0
        return A.alinhar(a_y, a) @ Rz

    def cajado_ponta(self, T, a, yaw=0.0):
        """Mão direita para o cajado com a ponta em T e o eixo a (para cima)."""
        a = Vector(a).normalized()
        R = self._giro(a, yaw)
        S = Matrix.Translation(Vector(T)) @ R.to_4x4() @ Matrix.Translation(-self.T0)
        return S @ self.H0

    def cajado_pega(self, G, a, yaw=0.0):
        a = Vector(a).normalized()
        R = self._giro(a, yaw)
        S = Matrix.Translation(Vector(G)) @ R.to_4x4() @ Matrix.Translation(-self.G0)
        return S @ self.H0

    def eixo_no_chao(self, G, a, folga=0.025):
        """Inclina o eixo (em volta da pega) até a ponta e o topo ficarem acima do chão."""
        a = Vector(a).normalized()
        zmax = (G.z - folga) / self.Lg
        zmin = -(G.z - folga) / self.Lt
        z = min(max(a.z, zmin), zmax)
        if abs(z - a.z) < 1e-6:
            return a
        h = Vector((a.x, a.y, 0))
        h = h.normalized() if h.length > 1e-6 else Vector((0, -1, 0))
        return (h * math.sqrt(max(1 - z * z, 0)) + Vector((0, 0, z))).normalized()

    def cajado_pontas(self, Hmao):
        """(ponta, pega, topo) do cajado para a mão em Hmao."""
        S = Hmao @ self.H0.inverted()
        return S @ self.T0, S @ self.G0, S @ self.Topo0

    # -- resolver ---------------------------------------------------------
    def resolver(self, c: Quadro) -> dict:
        esq = self.esq
        basis = {n: euler_basis(v) for n, v in c.fk.items()}
        pos, rot = c.quadril
        Hm = (rot @ esq.rot_rest(P + "Hips")).to_4x4()
        Hm.translation = pos
        basis[P + "Hips"] = esq.basis_de(P + "Hips", {}, Hm)
        W = esq.mundo(basis)
        for lado in LADOS:
            if lado not in c.pes:
                continue
            tz, Rp, Rd = c.pes[lado]
            polo = c.polo_pe.get(lado) or (Rp @ Vector((0, -1, 0)))
            esq.ik2(P + lado + "UpLeg", P + lado + "Leg", W, basis, tz, polo,
                    ponta_rot=Rp @ esq.rot_rest(P + lado + "Foot"))
            toe = P + lado + "ToeBase"
            Mt = (Rd @ esq.rot_rest(toe)).to_4x4()
            Mt.translation = (W[P + lado + "Foot"] @ esq.rel[toe]).translation
            basis[toe] = esq.basis_de(toe, W, Mt)
            W[toe] = Mt
        if c.mao_d is not None:
            polo = c.polo_d or (W[P + "Spine2"].to_3x3() @ self.polo_d_local)
            esq.ik2(P + "RightArm", P + "RightForeArm", W, basis, c.mao_d.translation, polo,
                    ponta_rot=c.mao_d.to_3x3(), torcao_inf=0.5)
        if c.mao_e is not None:
            polo = c.polo_e or (W[P + "Spine2"].to_3x3() @ self.polo_e_local)
            esq.ik2(P + "LeftArm", P + "LeftForeArm", W, basis, c.mao_e.translation, polo,
                    ponta_rot=c.mao_e.to_3x3(), torcao_inf=0.5)
        return basis


def mao_esq(pos, dedos, palma):
    """Matriz da mão esquerda: Y = direção dos dedos, X = normal da palma (para
    onde a palma olha)."""
    y = Vector(dedos).normalized()
    x = Vector(palma)
    x = (x - y * x.dot(y)).normalized()
    z = x.cross(y)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(pos)
    return m


DEDOS = ("Index", "Middle", "Ring", "Pinky")


def dedos_esq(fecha=0.3, abre=0.0, polegar=0.0, esfrega=0.0, tremor=0.0, q=0):
    """FK dos dedos da esquerda. fecha 0..1 (garra), abre (afasta), esfrega (o
    polegar desliza no indicador: a mania do copista), tremor (graus)."""
    fk = {}
    for i, d in enumerate(DEDOS):
        t = tremor * math.sin(q * 1.7 + i * 1.3)
        base = (-12 - 4 * i) * fecha - 4 + t
        fk[P + f"LeftHand{d}1"] = (0, (i - 1.5) * 4 * abre, base)
        fk[P + f"LeftHand{d}2"] = (0, 0, (-20 - 4 * i) * fecha - 6 + t)
        fk[P + f"LeftHand{d}3"] = (0, 0, -15 * fecha - 4)
    fk[P + "LeftHandIndex1"] = (0, -6 * abre, -12 * fecha - 4 - 8 * esfrega)
    fk[P + "LeftHandThumb1"] = (8 * polegar + 6 * esfrega, 0, -6 * polegar)
    fk[P + "LeftHandThumb2"] = (0, 0, -10 * polegar - 10 * esfrega)
    fk[P + "LeftHandThumb3"] = (0, 0, -8 * polegar - 8 * esfrega)
    return fk


# ==========================================================================
# 5. Ações
# ==========================================================================
GUARDA = {      # pose base de jogo: a curvatura de copista da apresentação
    "Spine": (8, 0, 0), "Spine1": (8, 0, 0), "Spine2": (6, 0, 0), "Neck": (18, 0, 0),
    "Head": (-26, 0, 0), "LeftShoulder": (2, 0, -2), "RightShoulder": (0, 0, -3),
}
QUADRIL_G = Vector((0.001, -0.005, 0.946))
PE_G = {"Left": (0.165, -0.075, 0.0, 0.0, 8.0), "Right": (-0.165, 0.045, 0.0, 0.0, -8.0)}
MAO_E_G = (Vector((0.205, -0.235, 1.005)), Vector((-0.55, -0.35, -0.75)), Vector((-0.25, 0.85, -0.3)))


def _fk(base: dict, extra: dict | None = None, ator=None) -> dict:
    out = {P + k: tuple(v) for k, v in base.items()}
    for k, v in (extra or {}).items():
        kk = k if k.startswith(P) else P + k
        b = out.get(kk, (0, 0, 0))
        out[kk] = tuple(b[i] + v[i] for i in range(3))
    if ator is not None:            # dedos da mão do cajado: os da apresentação
        for k, v in ator.POSE.items():
            if k.startswith(P + "RightHand") and k != P + "RightHand":
                out[k] = tuple(v)
    return out


def quadro_guarda(ator, q=0, respira=0.0, peso=0.0, olhar=(0.0, 0.0)):
    c = Quadro()
    c.fk = _fk(GUARDA, {"Spine1": (-1.2 * respira, 0, 0), "Spine2": (-1.0 * respira, 0, 0),
                        "Neck": (0.6 * respira, 0, 0), "Head": (olhar[0], olhar[1], 0),
                        "LeftShoulder": (0, 0, 1.0 * respira), "RightShoulder": (0, 0, -1.0 * respira)}, ator)
    c.fk.update(dedos_esq(0.35, q=q))
    c.quadril = (QUADRIL_G + Vector((0.012 * peso, 0, 0.002 * respira)), rot_mundo(0, 1.2 * peso, 0))
    for lado in LADOS:
        x, y, l, pt, yw = PE_G[lado]
        c.pes[lado] = pe(x, y, l, pt, yw)
    return c


def mao_d_guarda(ator, dx=0.0, dy=0.0, dz=0.0, T=None):
    """Cajado plantado na ponta da guarda, com a pega deslocada (dx, dy, dz)."""
    T = Vector(T) if T is not None else ator.T0.copy()
    G = ator.G0 + Vector((dx, dy, dz))
    a = (G - T)
    # a pega fica sobre a esfera de raio Lg em volta da ponta
    hz = math.sqrt(max(ator.Lg ** 2 - a.x ** 2 - a.y ** 2, 0.01))
    G = Vector((G.x, G.y, T.z + hz))
    return ator.cajado_ponta(T, G - T)


def idle(ator, N=96):
    out = []
    for q in range(N + 1):
        f = q / N
        resp = math.sin(2 * math.pi * f)
        peso = math.sin(2 * math.pi * f + 0.6)
        c = quadro_guarda(ator, q, respira=resp, peso=peso,
                          olhar=(1.5 * math.sin(2 * math.pi * (f - 0.1)), 3 * math.sin(2 * math.pi * (f - 0.08))))
        # mania: esfrega polegar e indicador (só no meio do ciclo, 6 vezes)
        env = suave(0.2, 0.32, f) * (1 - suave(0.68, 0.8, f))
        esf = env * (0.5 + 0.5 * math.sin(2 * math.pi * 6 * f))
        c.fk.update(dedos_esq(0.35 + 0.1 * env, polegar=0.5 * env, esfrega=esf, q=q))
        pos, dedos, palma = MAO_E_G
        c.mao_e = mao_esq(pos + Vector((0.006 * peso, 0, 0.004 * resp + 0.01 * env)), dedos, palma)
        c.mao_d = mao_d_guarda(ator, dx=0.006 * peso, dz=0.003 * resp)
        out.append(c)
    return out



def _passo(f, contato, beta, S, y_meio, x, yaw, lift, p_hs, p_to, arrasta=0.0):
    """Pé num ciclo in-place. f = fase do ciclo (0..1), contato = fase do toque do
    calcanhar, beta = fração de apoio, S = passada (m por ciclo). No apoio o ponto
    do chão recua a velocidade constante (S por ciclo): o pé não escorrega."""
    fp = (f - contato) % 1.0
    curso = beta * S
    y_c = y_meio - curso / 2
    if fp < beta:                                   # apoio
        y = y_c + curso * fp / beta
        if fp < 0.10:                               # calcanhar -> pé chato
            pit = p_hs * (1 - ease(fp / 0.10))
        elif fp > beta - 0.17:                      # calcanhar sobe, gira na bola
            pit = p_to * ease((fp - (beta - 0.17)) / 0.17)
        else:
            pit = 0.0
        return pe(x, y, 0.0, pit, yaw)
    s = (fp - beta) / (1 - beta)                    # balanço
    tz0, _, _ = pe(x, y_c + curso, 0.0, p_to, yaw)
    tz1, _, _ = pe(x, y_c + S, 0.0, p_hs, yaw)      # o próximo toque (S à frente)
    tz1.y -= S
    e = ease(s)
    tz = tz0.lerp(tz1, e)
    tz.z += lift * math.sin(math.pi * min(1.0, s * 1.15)) ** 1.5 * (1 - arrasta * s)
    pit = lerp(p_to, p_hs, ease(min(1.0, s * 1.3))) + 6 * math.sin(math.pi * s) * (1 - arrasta)
    Rz, Rx = rot_mundo(0, 0, yaw), rot_mundo(pit, 0, 0)
    return tz, Rz @ Rx, Rz @ rot_mundo(pit * 0.4, 0, 0)


V_ANDAR, V_CORRER = 0.60, 2.40          # m/s (o in-place não sai do lugar; ver animacao.md)


def andar(ator, N=36):
    """Andar pesado e arrastado: passo curto, quadril que sobe pouco e cai de lado,
    tronco curvado, braço esquerdo quase parado e o cajado plantado a cada passo
    do pé esquerdo, como apoio."""
    S = V_ANDAR * N / A.FPS                       # 0,72 m por ciclo
    beta = 0.64
    out = []
    for q in range(N + 1):
        f = q / N
        c = Quadro()
        yaw_q = 5.0 * math.cos(2 * math.pi * f)
        roll_q = 4.0 * math.sin(2 * math.pi * f)
        bob = -0.010 * math.cos(4 * math.pi * (f - 0.08))
        pos = Vector((-0.022 * math.cos(2 * math.pi * (f - 0.25)), 0.0, 0.906 + bob))
        c.quadril = (pos, rot_mundo(3, roll_q, yaw_q))
        omb = -4.0 * math.cos(2 * math.pi * (f - 0.05))
        tw = omb - yaw_q
        c.fk = _fk(GUARDA, {
            "Spine": (2 + 0.8 * math.cos(4 * math.pi * (f - 0.1)), tw * 0.3, -roll_q * 0.35),
            "Spine1": (2, tw * 0.35, -roll_q * 0.3),
            "Spine2": (0, tw * 0.35, -roll_q * 0.2),
            "Neck": (-1, -omb * 0.5, 0),
            "Head": (-2 - 1.5 * math.cos(4 * math.pi * (f - 0.14)), -omb * 0.5 + 1.0 * math.sin(2 * math.pi * (f - 0.15)),
                     roll_q * 0.3),
        }, ator)
        c.fk.update(dedos_esq(0.35, q=q))
        for lado, contato, sx in (("Right", 0.0, -1), ("Left", 0.5, 1)):
            c.pes[lado] = _passo(f, contato, beta, S, -0.02, 0.13 * sx, 6 * sx, 0.035, -6, 18, arrasta=0.35)
        # braço esquerdo: segura a frente do cinto, balanço curto e atrasado
        bal = -0.035 * math.cos(2 * math.pi * (f - 0.07))
        p0, dd, pl = MAO_E_G
        c.mao_e = mao_esq(p0 + Vector((-0.01, bal, 0.006 * math.sin(4 * math.pi * f))), dd, pl)
        # cajado: planta com o pé esquerdo (f = 0,5) e recua com o chão
        gam = 0.55
        fc = (f - 0.5) % 1.0
        x_t = -0.44
        y_t0 = -0.30
        if fc < gam:
            T = Vector((x_t, y_t0 + S * fc, 0.0))
            G = Vector((-0.415 + pos.x * 0.5, lerp(-0.27, -0.17, fc / gam), 0))
        else:
            s = (fc - gam) / (1 - gam)
            e = ease(s)
            T = Vector((x_t, lerp(y_t0 + S * gam, y_t0, e), 0.07 * math.sin(math.pi * s)))
            G = Vector((-0.415 + pos.x * 0.5, lerp(-0.17, -0.27, e), 0))
        d = G - T
        hz = math.sqrt(max(ator.Lg ** 2 - d.x ** 2 - d.y ** 2, 0.01))
        G.z = T.z + hz
        c.mao_d = ator.cajado_ponta(T, G - T, yaw=yaw_q * 0.5)
        out.append(c)
    return out


def correr(ator, N=20):
    """Corrida curta e encurvada (fuga apressada), com fase de voo e o cajado levado
    na diagonal, sem tocar o chão."""
    S = V_CORRER * N / A.FPS                       # 1,6 m por ciclo
    beta = 0.36
    out = []
    for q in range(N + 1):
        f = q / N
        c = Quadro()
        yaw_q = 8.0 * math.cos(2 * math.pi * f)
        roll_q = 3.0 * math.sin(2 * math.pi * f)
        bob = -0.028 * math.cos(4 * math.pi * (f - 0.15))
        pos = Vector((-0.012 * math.cos(2 * math.pi * (f - 0.2)), 0.02, 0.88 + bob))
        c.quadril = (pos, rot_mundo(10, roll_q, yaw_q))
        omb = -9.0 * math.cos(2 * math.pi * (f - 0.04))
        tw = omb - yaw_q
        c.fk = _fk(GUARDA, {
            "Spine": (3 + 1.5 * math.cos(4 * math.pi * (f - 0.2)), tw * 0.3, -roll_q * 0.3),
            "Spine1": (2, tw * 0.35, -roll_q * 0.3),
            "Spine2": (1, tw * 0.35, 0),
            "Neck": (-4, -omb * 0.5, 0),
            "Head": (-10 - 2 * math.cos(4 * math.pi * (f - 0.25)), -omb * 0.45, roll_q * 0.3),
        }, ator)
        c.fk.update(dedos_esq(0.55, q=q))
        for lado, contato, sx in (("Right", 0.0, -1), ("Left", 0.5, 1)):
            c.pes[lado] = _passo(f, contato, beta, S, 0.05, 0.11 * sx, 5 * sx, 0.16, -4, 30)
        # braço esquerdo bombeando (cotovelo ~90°)
        bal = math.cos(2 * math.pi * (f - 0.06))
        c.mao_e = mao_esq(Vector((0.21, -0.20 - 0.13 * bal, 1.06 + 0.05 * bal)), (-0.35, -0.75, 0.25),
                          (-0.8, 0.0, -0.4))
        c.polo_e = Vector((0.4, 0.9, -0.3))
        # cajado na diagonal (topo à frente), balançando com o passo
        a = Vector((-0.12, -0.62 - 0.05 * bal, 0.78)).normalized()
        G = Vector((-0.40, -0.16 + 0.06 * bal, 1.02 + 0.03 * math.cos(4 * math.pi * (f - 0.2))))
        c.mao_d = ator.cajado_pega(G, a, yaw=0)
        out.append(c)
    return out



# ---- ações pose a pose ------------------------------------------------------
FK_CANAIS = ("Spine", "Spine1", "Spine2", "Neck", "Head", "LeftShoulder", "RightShoulder")


def estado_guarda(ator):
    d = {"q": tuple(QUADRIL_G), "qr": (0, 0, 0), "E": PE_G["Left"], "D": PE_G["Right"],
         "T": tuple(ator.T0), "G": tuple(ator.G0), "a": tuple(ator.a0), "modo": 0.0, "cy": 0.0,
         "mE": tuple(MAO_E_G[0]), "mEy": tuple(MAO_E_G[1]), "mEx": tuple(MAO_E_G[2]),
         "dE": (0.35, 0.0, 0.0, 0.0), "trem": 0.0, "garra": 0.0}
    for k in FK_CANAIS:
        d[k] = (0.0, 0.0, 0.0)
    return d


class Roteiro:
    """Poses-chave acumuladas: cada chave diz só o que muda; o resto segura."""

    def __init__(self, ator):
        self.ator = ator
        self.atual = estado_guarda(ator)
        self.poses = [(1, dict(self.atual))]

    def chave(self, quadro, /, **mud):
        for k, v in mud.items():
            self.atual[k] = tuple(v) if isinstance(v, (tuple, list, Vector)) else v
        self.poses.append((quadro, dict(self.atual)))
        return self

    def guarda(self, q):
        self.atual = estado_guarda(self.ator)
        self.poses.append((q, dict(self.atual)))
        return self

    def quadros(self, N):
        ator = self.ator
        cv = A.curvas_de_poses(self.poses)
        garra_pose = {k: v for k, v in ator.POSE.items() if k.startswith(P + "LeftHand") and k != P + "LeftHand"}
        out = []
        for q in range(1, N + 2):
            v = A.avaliar(cv, q)
            c = Quadro()
            c.fk = _fk(GUARDA, {k: v[k] for k in FK_CANAIS}, ator)
            fe, ab, pol, esf = v["dE"]
            dd = dedos_esq(fe, abre=ab, polegar=pol, esfrega=esf, tremor=v["trem"], q=q)
            g = v["garra"]
            for k, val in garra_pose.items():
                b = dd.get(k, (0, 0, 0))
                dd[k] = tuple(lerp(b[i], val[i], g) for i in range(3))
            c.fk.update(dd)
            c.quadril = (Vector(v["q"]), rot_mundo(*v["qr"]))
            c.pes["Left"] = pe(*v["E"])
            c.pes["Right"] = pe(*v["D"])
            # cajado: modo 0 = ponta T no chão e pega puxada para G; 1 = pega G e eixo a
            T, G = Vector(v["T"]), Vector(v["G"])
            d = G - T
            hz = math.sqrt(max(ator.Lg ** 2 - d.x ** 2 - d.y ** 2, 0.01))
            h0 = ator.cajado_ponta(T, Vector((d.x, d.y, hz)), yaw=v["cy"])
            h1 = ator.cajado_pega(G, ator.eixo_no_chao(G, Vector(v["a"])), yaw=v["cy"])
            m = min(1.0, max(0.0, v["modo"]))
            if m <= 0:
                c.mao_d = h0
            elif m >= 1:
                c.mao_d = h1
            else:
                R = h0.to_quaternion().slerp(h1.to_quaternion(), m).to_matrix().to_4x4()
                R.translation = h0.translation.lerp(h1.translation, m)
                c.mao_d = R
            pt, _, tp = ator.cajado_pontas(c.mao_d)          # nada abaixo do chão
            baixo = min(pt.z, tp.z)
            if baixo < -0.001:
                c.mao_d = Matrix.Translation(Vector((0, 0, -baixo))) @ c.mao_d
            c.mao_e = mao_esq(v["mE"], v["mEy"], v["mEx"])
            if "pE" in v:
                c.polo_e = Vector(v["pE"])
            out.append(c)
        return out


def _rz(v, ang, centro=(0.001, -0.005)):
    a = math.radians(ang)
    x, y = v[0] - centro[0], v[1] - centro[1]
    return (centro[0] + x * math.cos(a) - y * math.sin(a), centro[1] + x * math.sin(a) + y * math.cos(a), *v[2:])


def _rzv(v, ang):
    return tuple(rot_mundo(0, 0, ang) @ Vector(v))


def ataque_cajado(ator, N=36):
    """attack_1: golpe de cima para baixo com o crânio do cajado, no plano do lado
    direito (x ~ -0,45), para a haste nunca cruzar o capuz nem o tronco.
    Antecipação 4-12 (segura 10-12), golpe 13-15, impacto 15, overshoot e hold
    15-19, volta à guarda 20-37 (cancelável a partir do 24)."""
    r = Roteiro(ator)
    g = r.atual
    T0, G0, a0 = Vector(g["T"]), Vector(g["G"]), Vector(g["a"])
    r.chave(4, modo=0.0, G=tuple(G0 + Vector((0, 0, 0.01))))
    r.chave(7, modo=1.0, G=(-0.46, -0.10, 1.30), a=(-0.10, 0.30, 0.95),
            Spine=(-2, -4, 0), Spine1=(-2, -4, 0), Head=(0, 6, 0), qr=(0, 0, -4),
            q=tuple(QUADRIL_G + Vector((-0.01, 0.02, 0.005))))
    r.chave(10, G=(-0.47, 0.03, 1.47), a=(-0.12, 0.62, 0.78),
            Spine=(-4, -6, 0), Spine1=(-4, -6, 2), Spine2=(-2, -3, 0), Head=(4, 12, 0),
            qr=(-2, 0, -7), q=tuple(QUADRIL_G + Vector((-0.02, 0.04, 0.012))),
            E=(0.165, -0.075, 0.0, 10, 8), mE=(0.34, -0.30, 1.22), mEy=(0.3, -0.9, 0.1),
            mEx=(0.1, 0.1, -1), dE=(0.5, 0.4, 0.0, 0.0))
    r.chave(12, G=(-0.47, 0.05, 1.49), a=(-0.12, 0.66, 0.74), E=(0.165, -0.11, 0.03, 0, 8))
    r.chave(13, G=(-0.46, -0.18, 1.42), a=(-0.06, -0.15, 0.99), E=(0.168, -0.22, 0.04, -4, 8),
            Spine=(2, 0, 0), Spine1=(2, 0, 0))
    r.chave(15, G=(-0.45, -0.46, 1.10), a=(0.0, -0.94, -0.34),
            Spine=(10, 5, 0), Spine1=(8, 6, 0), Spine2=(4, 3, 0), Neck=(-2, 0, 0), Head=(-12, -6, 0),
            qr=(8, 0, 8), q=tuple(QUADRIL_G + Vector((0.0, -0.10, -0.06))),
            E=(0.17, -0.34, 0.0, 0, 8), D=(-0.165, 0.045, 0.0, 14, -8),
            mE=(0.36, 0.06, 1.04), mEy=(0.4, 0.5, -0.75), mEx=(0.2, 0.8, 0.3), dE=(0.2, 1.0, 0, 0))
    r.chave(17, G=(-0.45, -0.50, 1.04), a=(0.0, -0.89, -0.46), Spine=(12, 6, 0), q=tuple(QUADRIL_G + Vector((0.0, -0.11, -0.07))))
    r.chave(19, G=(-0.45, -0.49, 1.05), a=(0.0, -0.90, -0.44))
    r.chave(24, G=(-0.44, -0.33, 1.12), a=(-0.02, -0.30, 0.95), Spine=(5, 3, 0), Spine1=(4, 3, 0),
            Spine2=(2, 1, 0), Head=(-5, -3, 0), qr=(4, 0, 4), q=tuple(QUADRIL_G + Vector((0.0, -0.07, -0.035))),
            D=PE_G["Right"], mE=tuple(MAO_E_G[0] + Vector((0.04, 0.02, 0.05))), dE=(0.35, 0.3, 0, 0))
    r.chave(28, E=(0.168, -0.22, 0.035, -2, 8), q=tuple(QUADRIL_G + Vector((0.0, -0.04, -0.015))))
    r.chave(31, E=PE_G["Left"], G=tuple(G0 + Vector((0, -0.02, 0.03))), a=tuple(a0), modo=1.0, T=tuple(T0))
    r.chave(33, modo=0.0, G=tuple(G0))
    r.guarda(37)
    return r.quadros(N)


def rajada(ator, N=36):
    """attack_2: rajada espectral pela mão esquerda (a viva). Puxa a mão ao ombro
    (garra, tronco enrolado) 4-12, empurra em 2 quadros (13-15), solta no 15, coice
    da mão 15-20 e volta. O cajado fica plantado."""
    r = Roteiro(ator)
    G0 = Vector(r.atual["G"])
    r.chave(5, mE=(0.22, -0.20, 1.12), mEy=(-0.2, -0.5, 0.85), mEx=(0.1, -0.9, -0.3), dE=(0.6, 0.2, 0.2, 0))
    r.chave(10, mE=(0.25, -0.06, 1.31), mEy=(-0.15, -0.2, 0.97), mEx=(-0.4, -0.9, 0.1), dE=(0.85, 0.5, 0.4, 0),
            Spine=(-1, 4, 0), Spine1=(-1, 5, 0), Spine2=(0, 4, 0), Head=(2, -11, 0), qr=(0, 0, 5),
            q=tuple(QUADRIL_G + Vector((0.01, 0.025, 0.005))), G=tuple(G0 + Vector((0.0, 0.03, 0))),
            D=(-0.165, 0.045, 0.0, 0, -8))
    r.chave(12, mE=(0.26, -0.04, 1.33), trem=3.5)
    r.chave(13, trem=0.0, mE=(0.22, -0.32, 1.33), Spine=(2, 0, 0), Spine1=(2, 0, 0))
    r.chave(15, mE=(0.17, -0.67, 1.33), mEy=(0.1, -0.25, 0.96), mEx=(0.0, -1.0, 0.25), dE=(0.0, 1.0, 0.0, 0),
            Spine=(4, -3, 0), Spine1=(5, -4, 0), Spine2=(2, -4, 0), Head=(-6, 9, 0), qr=(2, 0, -6),
            q=tuple(QUADRIL_G + Vector((0.0, -0.05, -0.02))), D=(-0.165, 0.045, 0.0, 10, -8),
            G=tuple(G0 + Vector((0.0, -0.03, 0))))
    r.chave(17, mE=(0.18, -0.64, 1.42), mEx=(0.0, -0.8, 0.6), Spine1=(1, -4, 0), Spine2=(-2, -4, 0))
    r.chave(20, mE=(0.18, -0.62, 1.40))
    r.chave(26, mE=(0.22, -0.42, 1.13), mEy=(-0.3, -0.6, -0.5), mEx=(-0.3, 0.3, -0.9), dE=(0.4, 0.3, 0, 0),
            Spine=(1, -1, 0), Spine1=(1, -1, 0), Spine2=(0, -1, 0), Head=(-2, 3, 0), qr=(0, 0, -2),
            q=tuple(QUADRIL_G + Vector((0.0, -0.02, -0.008))), D=PE_G["Right"], G=tuple(G0))
    r.guarda(37)
    return r.quadros(N)


def conjurar(ator, N=45):
    """cast: a mão esquerda busca a força no Livro dos Defuntos (toca a runa, 3-11),
    sobe com ela até o peito, palma para cima e tremendo (12-21), e solta no 22
    para a frente e para cima, enquanto o cajado bate no chão. Follow-through até 28."""
    r = Roteiro(ator)
    T0, G0, a0 = (Vector(r.atual[k]) for k in ("T", "G", "a"))
    r.chave(4, mE=(0.30, -0.16, 0.98), mEy=(0.2, -0.5, -0.85), mEx=(-0.9, -0.1, 0.2), Head=(6, 0, 0))
    r.chave(9, mE=(0.425, -0.08, 0.90), mEy=(-0.05, -0.35, -0.95), mEx=(-1.0, 0.1, 0.0), dE=(0.15, 0.6, 0, 0),
            Spine=(5, 5, -9), Spine1=(4, 3, -9), Spine2=(2, 0, -4), Head=(12, 6, 8), Neck=(2, 0, 0),
            LeftShoulder=(0, 0, -6),
            q=tuple(QUADRIL_G + Vector((0.045, 0.0, -0.03))), qr=(0, -4, 0), G=tuple(G0 + Vector((0.02, 0, -0.01))))
    r.chave(11, mE=(0.425, -0.08, 0.895))
    r.chave(15, mE=(0.31, -0.26, 1.04), mEy=(0.2, -0.95, 0.15), mEx=(0.0, 0.1, 1.0), dE=(0.4, 0.3, 0.2, 0),
            Spine=(0, 1, -1), Spine1=(0, 1, -1), Spine2=(0, 0, 0), Head=(10, 3, 0), Neck=(0, 0, 0),
            LeftShoulder=(0, 0, 0), q=tuple(QUADRIL_G + Vector((0.01, 0.0, 0.0))), qr=(0, 0, 0))
    r.chave(19, mE=(0.17, -0.37, 1.25), mEy=(0.1, -0.95, 0.25), dE=(0.6, 0.2, 0.3, 0), trem=4.0,
            Spine1=(-2, 0, 0), Spine2=(-2, 0, 0), Head=(6, 0, 0), q=tuple(QUADRIL_G + Vector((0.0, 0.0, 0.012))),
            modo=1.0, G=tuple(G0 + Vector((0, -0.02, 0.07))), a=tuple(a0))
    r.chave(21, mE=(0.17, -0.38, 1.27), trem=5.0)
    r.chave(22, mE=(0.20, -0.57, 1.37), mEy=(0.1, -0.5, 0.86), mEx=(0.0, -0.75, 0.66), dE=(0.0, 1.0, 0.0, 0),
            trem=0.0, Spine=(2, -2, 0), Spine1=(1, -2, 0), Spine2=(-5, -2, 0), Head=(-8, 2, 0),
            modo=0.0, G=tuple(G0 + Vector((0, -0.04, 0))), q=tuple(QUADRIL_G + Vector((0.0, -0.01, -0.005))))
    r.chave(24, q=tuple(QUADRIL_G + Vector((0.0, -0.015, -0.022))), Spine=(4, -2, 0))
    r.chave(28, mE=(0.21, -0.59, 1.39), Spine2=(-4, -2, 0))
    r.chave(34, mE=(0.24, -0.45, 1.16), mEy=(-0.2, -0.6, -0.6), mEx=(-0.3, 0.3, -0.9), dE=(0.4, 0.3, 0, 0),
            Spine=(1, -1, 0), Spine1=(0, -1, 0), Spine2=(-1, -1, 0), Head=(-2, 1, 0), G=tuple(G0),
            q=tuple(QUADRIL_G + Vector((0.0, -0.005, -0.006))))
    r.guarda(46)
    return r.quadros(N)


def chamar(ator, N=90):
    """summon (assinatura): ergue o cajado e o bate UMA vez no chão (a campainha
    toca no 11), escuta, e chama os mortos com a mão esquerda estendida, palma para
    baixo, em garra que puxa do chão duas vezes (pose da apresentação)."""
    r = Roteiro(ator)
    T0, G0, a0 = (Vector(r.atual[k]) for k in ("T", "G", "a"))
    HE = ator.HE0
    pE, yE, xE = tuple(HE.translation), tuple(HE.to_3x3().col[1]), tuple(HE.to_3x3().col[0])
    r.chave(6, modo=1.0, G=tuple(G0 + Vector((0, -0.015, 0.075))), a=tuple((a0 + Vector((0, -0.06, 0))).normalized()),
            Head=(6, 0, 0), Spine2=(-1, 0, 0))
    r.chave(9, G=tuple(G0 + Vector((0, -0.01, 0.085))))
    r.chave(11, modo=0.0, G=tuple(G0), cy=9.0, Head=(8, 0, 2))
    r.chave(14, cy=-3.0)
    r.chave(17, cy=0.0)
    r.chave(26, Head=(10, -4, 6), Neck=(2, 0, 0))
    r.chave(30, mE=(0.32, -0.30, 1.10), mEy=(0.4, -0.85, -0.2), mEx=(0.1, -0.2, -1.0), dE=(0.3, 0.6, 0, 0))
    r.chave(40, mE=pE, mEy=yE, mEx=xE, garra=1.0, dE=(0.35, 0, 0, 0),
            Spine=(3, 0, 0), Spine1=(3, 0, 0), Spine2=(1, 0, 0), Head=(-8, 0, 0), Neck=(0, 0, 0),
            LeftShoulder=(4, 0, 2), q=tuple(QUADRIL_G + Vector((0.0, -0.01, -0.01))))
    pE2 = Vector(pE)
    r.chave(46, mE=tuple(pE2 + Vector((0, 0.01, 0.05))), garra=1.0, dE=(0.9, 0, 0, 0), trem=2.5)
    r.chave(50, mE=tuple(pE2 + Vector((0, 0.0, 0.0))), dE=(0.4, 0, 0, 0), trem=1.0)
    r.chave(58, mE=tuple(pE2 + Vector((0, 0.015, 0.07))), dE=(1.0, 0, 0, 0), trem=3.5, Head=(-10, 0, 0))
    r.chave(66, mE=tuple(pE2 + Vector((0, 0.01, 0.06))), trem=2.0)
    r.chave(74, mE=(0.32, -0.32, 1.10), mEy=(0.4, -0.85, -0.2), mEx=(0.1, -0.2, -1.0), garra=0.3,
            dE=(0.35, 0.2, 0, 0), trem=0.0, Spine=(1, 0, 0), Spine1=(1, 0, 0), Spine2=(0, 0, 0), Head=(-2, 0, 0))
    r.guarda(91)
    return r.quadros(N)


def dano(ator, N=15):
    """hit: sem antecipação. Deslocamento máximo no 3 (tronco e cabeça para trás,
    braço esquerdo solto), assentamento com overshoot 3-8 e guarda no 16."""
    r = Roteiro(ator)
    G0 = Vector(r.atual["G"])
    r.chave(3, Spine=(-6, 2, 0), Spine1=(-7, 3, 0), Spine2=(-5, 2, 0), Neck=(-4, 0, 0), Head=(-9, 7, -4),
            q=tuple(QUADRIL_G + Vector((0.0, 0.06, 0.006))), qr=(-4, 0, 3),
            mE=(0.33, -0.10, 1.14), mEy=(0.6, -0.5, -0.6), mEx=(0.3, -0.3, -0.9), dE=(0.1, 1.0, 0, 0),
            G=tuple(G0 + Vector((0.0, 0.05, 0.0))), E=(0.165, -0.075, 0.0, -6, 8))
    r.chave(6, Spine=(2, -1, 0), Spine1=(2, -1, 0), Spine2=(1, 0, 0), Neck=(1, 0, 0), Head=(3, -2, 1),
            q=tuple(QUADRIL_G + Vector((0.0, 0.015, -0.012))), qr=(1, 0, -1), E=PE_G["Left"],
            mE=(0.25, -0.22, 1.05), G=tuple(G0 + Vector((0.0, -0.01, 0.0))))
    r.chave(9, Spine=(-0.5, 0, 0), Spine1=(-0.5, 0, 0), Head=(-1, 1, 0), q=tuple(QUADRIL_G + Vector((0, 0.004, 0.0))))
    r.guarda(16)
    return r.quadros(N)


def morte(ator, N=66):
    """death: reação 1-4, cambaleia para trás 4-9, joelhos cedem 9-16, senta no 22,
    tomba de costas 22-33 (impacto no 33), quique pequeno 33-37 e acomoda até o 67.
    O cajado cai para o lado direito e fica no chão, ao longo do corpo. Root motion:
    o quadril termina ~0,38 m para trás."""
    r = Roteiro(ator)
    G0 = Vector(r.atual["G"])
    r.chave(4, Spine=(-7, 3, 0), Spine1=(-8, 3, 0), Spine2=(-5, 2, 0), Neck=(-4, 0, 0), Head=(-12, 8, -4),
            q=tuple(QUADRIL_G + Vector((0.0, 0.06, 0.008))), qr=(-5, 0, 3),
            mE=(0.36, -0.06, 1.16), mEy=(0.6, -0.4, -0.6), mEx=(0.3, -0.3, -0.9), dE=(0.1, 1.0, 0, 0),
            G=tuple(G0 + Vector((0.0, 0.06, 0.0))))
    r.chave(6, D=(-0.17, 0.12, 0.05, -5, -10))
    r.chave(9, D=(-0.18, 0.24, 0.0, 0, -12), q=tuple(QUADRIL_G + Vector((0.0, 0.13, -0.04))), qr=(-4, 0, 2),
            Spine=(2, 2, 0), Spine1=(1, 2, 0), Spine2=(0, 0, 0), Head=(4, 4, 0), modo=1.0,
            G=(-0.47, 0.10, 1.02), a=(-0.05, -0.30, 0.95))
    r.chave(16, q=(0.0, 0.20, 0.60), qr=(-12, 0, 0), D=(-0.18, 0.24, 0.0, 0, -12),
            Spine=(8, 0, 0), Spine1=(5, 0, 0), Head=(10, 0, 0), G=(-0.52, 0.16, 0.74), a=(-0.10, -0.75, 0.65),
            mE=(0.36, 0.02, 0.95), mEy=(0.3, 0.2, -0.95), mEx=(0.6, 0.0, 0.2), dE=(0.3, 0.3, 0, 0))
    r.chave(22, q=(0.0, 0.30, 0.20), qr=(-28, 0, 0), D=(-0.18, 0.24, 0.0, 0, -12),
            Spine=(4, 0, 0), Spine1=(0, 0, 0), Spine2=(-2, 0, 0), Head=(14, 0, 0),
            G=(-0.58, 0.30, 0.42), a=(-0.05, -0.92, 0.38),
            mE=(0.40, 0.22, 0.52), mEy=(0.4, 0.2, -0.9), mEx=(0.8, 0.0, 0.1))
    r.chave(30, q=(0.0, 0.37, 0.14), qr=(-80, 0, 0), E=(0.20, -0.30, 0.0, -12, 15), D=(-0.20, -0.25, 0.0, -12, -15),
            Spine=(-8, 0, 0), Spine1=(-8, 0, 0), Spine2=(-6, 0, 0), Neck=(-18, 0, 0), Head=(30, 20, 0),
            G=(-0.62, 0.62, 0.10), a=(0.0, -1.0, 0.05),
            mE=(0.52, 0.45, 0.20), mEy=(0.8, 0.4, -0.3), mEx=(0.2, 0.0, 1.0), dE=(0.2, 0.5, 0, 0))
    r.chave(33, q=(0.0, 0.38, 0.125), qr=(-89, 0, 0), Head=(30, 26, 0), G=(-0.62, 0.70, 0.035), a=(0.0, -1.0, 0.0),
            mE=(0.56, 0.55, 0.06))
    r.chave(36, q=(0.0, 0.38, 0.14), qr=(-86, 0, 0), Head=(24, 24, 0), Spine2=(-4, 0, 0))
    r.chave(40, q=(0.0, 0.38, 0.13), qr=(-88.5, 0, 0), Head=(30, 30, 0), Spine2=(-6, 0, 0),
            G=(-0.62, 0.70, 0.035))
    r.chave(52, E=(0.22, -0.44, 0.0, -45, 24), D=(-0.24, -0.40, 0.0, -45, -26), Head=(30, 36, -4),
            mE=(0.58, 0.58, 0.05), dE=(0.35, 0.6, 0.2, 0))
    r.chave(67, Head=(30, 37, -5))
    return r.quadros(N)


def virar(ator, sinal=1, N=30):
    """turn_l (sinal +1) / turn_r (-1): 90° em cascata (olhar 1-6, peito 4-10,
    quadril 8-24, dois passos curtos 10-21, acomodação até 31). Root motion: o
    quadril termina girado 90°."""
    r = Roteiro(ator)
    g = estado_guarda(ator)
    s = sinal
    pe1, pe2 = ("E", "D") if s > 0 else ("D", "E")

    def pe_rot(k, ang, lift=0.0):
        x, y, l, pt, yw = g[k]
        nx, ny = _rz((x, y), ang)[:2]
        return (nx, ny, lift, pt, yw + ang)

    def rot_estado(ang):
        return dict(q=_rz(g["q"], ang) if False else g["q"], qr=(0, 0, ang),
                    T=_rz(g["T"], ang), G=_rz(g["G"], ang), cy=ang,
                    mE=_rz(g["mE"], ang), mEy=_rzv(g["mEy"], ang), mEx=_rzv(g["mEx"], ang))
    r.chave(5, Head=(0, 22 * s, 0), Neck=(0, 6 * s, 0))
    r.chave(9, Head=(0, 30 * s, 0), Neck=(0, 8 * s, 0), Spine1=(0, 8 * s, 0), Spine2=(0, 9 * s, 0), qr=(0, 0, 10 * s))
    r.chave(12, **{pe1: pe_rot(pe1, 25 * s, 0.035)}, qr=(0, 0, 30 * s),
            T=tuple(Vector(_rz(g["T"], 20 * s)) + Vector((0, 0, 0.05))), G=_rz(g["G"], 28 * s), cy=28 * s,
            mE=_rz(g["mE"], 30 * s), mEy=_rzv(g["mEy"], 30 * s), mEx=_rzv(g["mEx"], 30 * s),
            Spine1=(0, 6 * s, 0), Spine2=(0, 6 * s, 0), Head=(0, 24 * s, 0))
    r.chave(15, **{pe1: pe_rot(pe1, 50 * s)}, qr=(0, 0, 52 * s), T=_rz(g["T"], 50 * s), G=_rz(g["G"], 52 * s),
            cy=52 * s, mE=_rz(g["mE"], 52 * s), mEy=_rzv(g["mEy"], 52 * s), mEx=_rzv(g["mEx"], 52 * s),
            Spine1=(0, 5 * s, 0), Spine2=(0, 5 * s, 0), Head=(0, 16 * s, 0), Neck=(0, 4 * s, 0))
    r.chave(18, **{pe2: pe_rot(pe2, 70 * s, 0.035)}, qr=(0, 0, 74 * s))
    r.chave(21, **{pe2: pe_rot(pe2, 90 * s)}, qr=(0, 0, 88 * s), T=_rz(g["T"], 90 * s), G=_rz(g["G"], 90 * s),
            cy=90 * s, mE=_rz(g["mE"], 90 * s), mEy=_rzv(g["mEy"], 90 * s), mEx=_rzv(g["mEx"], 90 * s),
            Spine1=(0, 1 * s, 0), Spine2=(0, 1 * s, 0), Head=(0, 4 * s, 0), Neck=(0, 1 * s, 0))
    r.chave(24, **{pe1: pe_rot(pe1, 90 * s, 0.02)}, qr=(0, 0, 92 * s), Head=(0, -2 * s, 0), Neck=(0, 0, 0),
            Spine1=(0, -1 * s, 0), Spine2=(0, -1 * s, 0))
    r.chave(27, **{pe1: pe_rot(pe1, 90 * s)}, qr=(0, 0, 90 * s), Head=(0, 0, 0), Spine1=(0, 0, 0), Spine2=(0, 0, 0))
    r.chave(31)
    return r.quadros(N)


def virar_e(ator):
    return virar(ator, 1)


def virar_d(ator):
    return virar(ator, -1)


# ==========================================================================
# 6. Montagem: ossos, pesos, ações e poses estáticas (chamado pelo modelo.py)
# ==========================================================================
# nome: (função, ciclo?, velocidade de jogo m/s para o vento da mola)
MOLAS_ACAO = {"death": {"sec_barra": {"pendurar": 0.65}}}   # deitado, o pano cai sobre as pernas
ACOES = {
    "idle-loop": (idle, True, 0.0),
    "walk-loop": (andar, True, V_ANDAR),
    "run-loop": (correr, True, V_CORRER),
    "attack_1": (ataque_cajado, False, 0.0),
    "attack_2": (rajada, False, 0.0),
    "cast": (conjurar, False, 0.0),
    "summon": (chamar, False, 0.0),
    "hit": (dano, False, 0.0),
    "death": (morte, False, 0.0),
    "turn_l": (virar_e, False, 0.0),
    "turn_r": (virar_d, False, 0.0),
}


def gerar_acoes(ator, nomes=None):
    acoes = []
    for nome, (fn, ciclo, vel) in ACOES.items():
        if nomes and nome not in nomes:
            continue
        quadros = fn(ator)
        basis_q = [ator.resolver(c) for c in quadros]
        antes = [(m, m.pendurar, m.k, m.c) for m in ator.molas]
        for prefixo, kw in MOLAS_ACAO.get(nome, {}).items():
            ajustar_molas(ator.molas, prefixo, **kw)
        vento = (lambda i, v=vel: Vector((0, 3.0 * v, 0))) if vel else None
        if ciclo:
            corpo = basis_q[:-1]
            A.simular_molas(ator.esq, corpo, ator.molas, ciclo=True, vento=vento)
            ultimo = dict(basis_q[-1])
            ultimo.update({k: v for k, v in corpo[0].items() if k.startswith("sec_")})
            basis_q = corpo + [ultimo]
        else:
            A.simular_molas(ator.esq, basis_q, ator.molas, ciclo=False, vento=vento)
        for m, pe_, k_, c_ in antes:
            m.pendurar, m.k, m.c = pe_, k_, c_
        acoes.append(A.gravar_acao(ator.arm, nome, basis_q, ciclo))
        print(f"[animador] {nome}: {len(basis_q)} quadros ({(len(basis_q) - 1) / A.FPS:.2f} s)")
    return acoes


def aplicar(arm, POSE: dict, TESTE: dict, nomes=None):
    """Cria os sec_, pesa, grava as ações e devolve (pose, pose_teste) com os sec_
    assentados, para o preview e o rig_teste."""
    bpy.context.scene.render.fps = A.FPS
    bpy.context.scene.render.fps_base = 1.0
    roupa, cajado, acessorios = (bpy.data.objects[n] for n in ("roupa", "cajado", "acessorios"))
    criar_ossos(arm, roupa)
    pesar(arm, roupa, cajado, acessorios)
    esq = A.Esqueleto(arm)
    molas = montar_molas(esq, roupa)
    A.pendentes(esq, basis_de_pose(POSE), molas)
    ator = Ator(arm, esq, molas, POSE)
    acoes = gerar_acoes(ator, nomes)
    A.preparar_nla(arm, acoes)
    pose = completar_pose(esq, molas, POSE)
    teste = completar_pose(esq, molas, {**POSE, **TESTE})
    teste = {k: v for k, v in teste.items() if k not in POSE or k.startswith("sec_") or k in TESTE}
    return pose, teste, ator


def exportar_mixamo(arm, pasta, nome):
    """<nome>_mixamo.fbx: só os 52 ossos Mixamo, com os pesos dos sec_ devolvidos
    aos pais de antes (barra -> pesos_saia, mozeta e capuz -> pesos do Modelador,
    livro, corrente e crânio -> Hips, campainha -> RightHand, rosário -> LeftHand).
    Destrutivo (apaga os sec_): chame por último no modelo.py."""
    import humano
    devolver_pesos()
    if arm.animation_data:
        arm.animation_data.action = None
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for eb in [b for b in arm.data.edit_bones if b.name.startswith("sec_")]:
        arm.data.edit_bones.remove(eb)
    bpy.ops.object.mode_set(mode="OBJECT")
    humano.pose_descanso(arm)
    humano._limitar_influencias(arm)
    caminho = pathlib.Path(pasta) / f"{nome}_mixamo.fbx"
    humano.exportar_fbx(caminho, animacoes=False)
    print(f"[animador] {caminho.name}: {len(arm.data.bones)} ossos")
    return caminho
