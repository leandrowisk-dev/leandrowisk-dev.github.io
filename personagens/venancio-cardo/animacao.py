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
# 1. Ossos secundários (35 extras; a cauda do capuz saiu do design e levou os 2 dela)
# ==========================================================================
# Barra do hábito: 8 colunas x 3 ossos. Ângulo em volta do quadril (0 = frente,
# +90 = esquerda/+X).
COLUNAS = {"F": 0, "FE": 45, "E": 90, "TE": 135, "T": 180, "TD": -135, "D": -90, "FD": -45}
Z_BARRA = (0.96, 0.60, 0.34, 0.06)        # cabeças dos ossos 1..3 e ponta do 3
Y_EIXO_SAIA = -0.02                       # eixo da saia (modelo.py: y_centro)
Z_SEC_SAIA = (0.98, 0.86)                 # acima: pesos_saia; abaixo: só sec_barra. O pano dobra logo
                                          # abaixo do cinto: mais baixo que isso, a coxa sai pela frente
# Alvo da mola da barra: os mesmos PESOS_SAIA do simular_pano.py. A saia segue o quadril
# e só de leve as coxas (cone em A no idle); as cápsulas impedem a perna de atravessar.
PESOS_SAIA = dict(z_topo=0.95, z_solta=0.50, largura=0.20, tras=0.45, y_centro=-0.02,
                  z_joelho=0.50, canela=0.0, canela_tras=0.0, forca=0.28)
# Peças que mudaram de nome: o escapulário faz o papel da estola antiga (abaixo de 0,80 m
# segue os sec_barra). Peça que não existe é ignorada.
PECA_NOVA = {"estola_pontas": "escapulario_frente", "estola_ossos_pontas": "escapulario_costas"}
# Mozeta: só as costas balançam (2 colunas x 2). Os lados ficam com os pesos de
# braço do Modelador (limitar_bracos 20%), senão a ponta da mozeta ficaria
# parada em Spine2 com o braço abaixado e o braço a atravessaria.
CAPA = {"TE": 0.11, "TD": -0.11}
Z_CAPA = (1.38, 1.25, 1.10)         # refeito por pontos_capa a partir da barra real da mozeta
# Âncoras dos pendentes: valores de hoje; aplicar(ancoras=PR.SEC) põe os do build
CORRENTE = [(0.170, -0.065, 0.911), (0.208, -0.075, 0.898), (0.246, -0.085, 0.885)]
LIVRO_CENTRO = (0.295, -0.098, 0.739)
FITA = [(0.314, -0.051, 0.595), (0.324, -0.054, 0.406)]
CAMPAINHA = [(-0.81, -0.684, 1.29), (-0.812, -0.537, 1.289)]     # descanso (T-pose)
CRANIO = [(-0.183, -0.002, 0.911), (-0.264, 0.040, 0.760)]
ROSARIO = [(0.676, -0.035, 1.345), (0.730, -0.172, 1.050)]       # descanso (T-pose)

ORIGINAIS: dict = {}          # pesos antes do Animador, para o _mixamo.fbx


def _ids(ob):
    return {nome: int(i) for i, nome in json.loads(ob["pecas"]).items()}


def _vertices_da_peca(ob, nome):
    ids = _ids(ob)
    nome = nome if nome in ids else PECA_NOVA.get(nome, nome)
    if nome not in ids:
        return []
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
    global Z_CAPA
    bvh = _bvh_peca(roupa, "mozeta")
    costas = [roupa.data.vertices[i].co for i in _vertices_da_peca(roupa, "mozeta")]
    costas = [c.z for c in costas if c.y > 0.05 and abs(c.x) < 0.15]
    if costas:                          # a cadeia vai do ombro até 3 cm abaixo da barra
        fim = min(min(costas) - 0.03, Z_CAPA[0] - 0.08)
        Z_CAPA = (Z_CAPA[0], lerp(Z_CAPA[0], fim, 0.46), fim)
    out = {}
    for col, x in CAPA.items():
        pts = []
        for z in Z_CAPA:
            h = bvh.ray_cast(Vector((x, 0.35, z)), Vector((0, -1, 0)), 1.0)[0]   # de trás para a frente
            pts.append(h if h is not None else Vector((x, 0.15, z)))
        out[col] = pts
    return out


def criar_ossos(arm, roupa):
    """Cria as cadeias sec_ (filhas de ossos Mixamo, que ficam intactos)."""
    barra, capa = pontos_barra(roupa), pontos_capa(roupa)
    cadeias = []          # (pai, [(nome, cabeça, ponta)])
    for col, pts in barra.items():
        cadeias.append((P + "Hips", [(f"sec_barra_{col}{i + 1}", pts[i], pts[i + 1]) for i in range(3)]))
    for col, pts in capa.items():
        cadeias.append((P + "Spine2", [(f"sec_capa_{col}{i + 1}", pts[i], pts[i + 1]) for i in range(2)]))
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
            # sec_livro fica solto: o Blender ignora a posição animada de osso conectado
            b.use_connect = (nome != "sec_livro" and anterior.name.startswith("sec_")
                             and (anterior.tail - cab).length < 1e-5)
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
        b2 = suave(Z_CAPA[1] + 0.04, Z_CAPA[1] - 0.04, co.z)
        sec = {}
        for col, wc in (("TE", te), ("TD", 1 - te)):
            for i, wv in enumerate((1 - b2, b2)):
                if wc * wv > 1e-4:
                    sec[f"sec_capa_{col}{i + 1}"] = wc * wv
        # só a parte do TRONCO balança: o peso do braço das abas laterais fica inteiro
        # (tirá-lo desfazia a pose de costura e abria um degrau na barra, no braço direito)
        braco = {g: w for g, w in atuais[v].items() if g.endswith("Arm")}
        a = sum(braco.values())
        if a < 1e-3:
            novos[v] = _mistura(atuais[v], sec, s)
        else:
            novos[v] = {**{g: w * (1 - s) for g, w in atuais[v].items() if g not in braco}, **braco,
                        **{g: w * s * (1 - a) for g, w in sec.items()}}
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
    fita = {i for p in acessorios.data.polygons for i in p.vertices
            if acessorios.data.materials[p.material_index].name == "vermelho_rubrica"}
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
            p0 = esq.rest[f"sec_capa_{col}1"].translation - n_rest * 0.012
            out.append(("plano", M @ p0, n))
        return out
    for col in CAPA:
        molas.append(Mola([f"sec_capa_{col}1", f"sec_capa_{col}2"], k=170, c=17, pendurar=0.12,
                          colisores=costas, raio=0.01, limite=13))     # a mozeta curta não vira para cima
    molas.append(Mola(["sec_corrente_1", "sec_corrente_2", "sec_livro", "sec_fita_1"], k=60, c=4.5,
                      pendurar=0.6, colisores=colisores_lado("Left", 0.125),
                      raio={"sec_corrente_1": 0.01, "sec_corrente_2": 0.01, "sec_livro": 0.06, "sec_fita_1": 0.01},
                      limite=55))
    molas.append(Mola(["sec_campainha_1"], k=65, c=1.6, pendurar=0.85, raio=0.0, limite=40))
    molas.append(Mola(["sec_cranio_1"], k=52, c=3.0, pendurar=0.7, colisores=colisores_lado("Right", 0.105),
                      raio=0.06, limite=50))
    molas.append(Mola(["sec_rosario_1"], k=36, c=4.2, pendurar=0.8, raio=0.0, limite=60))
    return molas


def terco_pendente(ator, basis_q, ciclo, k=36.0, c=5.5, raio=0.022, vento=None, passos=4, aquecer=45, limite=50.0):
    """O fio do terço: pêndulo de comprimento fixo cuja cabeça anda (do punho para dentro da mão
    fechada, ver `Quadro.terco`). Pende a prumo, atrasa no balanço e não entra no tronco, nas
    coxas nem no chão."""
    esq, o = ator.esq, "sec_rosario_1"
    L, n, dt = esq.comp[o], len(basis_q), 1.0 / A.FPS / passos
    W_q = [esq.mundo(b) for b in basis_q]
    base = [W[o] for W in W_q]                       # cabeça já no lugar, rotação ainda a da mão
    seq = list(range(n)) * 3 if ciclo else [0] * aquecer + list(range(n))
    pende = Vector((0, 0, -1))
    x, v, fim, ant = base[0].translation + pende * L, Vector(), [None] * n, seq[0] if not ciclo else n - 1
    for i in seq:
        W = W_q[i]
        eixo = [W[P + b].translation for b in ("Hips", "Spine1", "Spine2")]
        cols = [("capsula", eixo[0], eixo[1], 0.165), ("capsula", eixo[1], eixo[2], 0.165)]
        cols.append(("capsula", W["sec_livro"].translation, W["sec_livro"] @ Vector((0, esq.comp["sec_livro"], 0)), 0.130))
        cols += [("capsula", W[P + l + "UpLeg"].translation, W[P + l + "Leg"].translation, 0.115) for l in LADOS]
        for sub in range(1, passos + 1):
            cab = base[ant].translation.lerp(base[i].translation, sub / passos)
            ac = (cab + pende * L - x) * k - v * c + (vento(i) if vento else Vector())
            novo = x + (v + ac * dt) * dt
            d = (novo - cab).normalized()
            ang = math.degrees(d.angle(pende))
            if ang > limite:
                d = Matrix.Rotation(math.radians(limite), 3, pende.cross(d).normalized()) @ pende
            novo = A._empurrar(cab + d * L, cab, raio, cols, 0.0, (0.35, 0.7))
            novo = cab + (novo - cab).normalized() * L
            v, x = (novo - x) / dt, novo
        fim[i], ant = x - base[i].translation, i
    for i in range(n):
        R = (A.alinhar(base[i].to_3x3().col[1], fim[i]) @ base[i].to_3x3()).to_4x4()
        R.translation = base[i].translation
        M = base[i].inverted() @ R
        loc = basis_q[i][o].translation
        basis_q[i][o] = Matrix.Translation(loc) @ M
    if ciclo:                                        # emenda
        q0 = basis_q[0][o].to_quaternion()
        for s in range(1, 7):
            M = basis_q[n - s][o]
            R = M.to_quaternion().slerp(q0, ((7 - s) / 7) ** 2).to_matrix().to_4x4()
            R.translation = M.translation
            basis_q[n - s][o] = R
    return basis_q


def ajustar_molas(molas, nome, **kw):
    for m in molas:
        if nome in m.ossos[0]:
            for k, v in kw.items():
                setattr(m, k, v)


# ==========================================================================
# 2b. Pele em numpy e pano da saia (PBD nos sec_barra)
# ==========================================================================
# A mola osso a osso (Mola) não sabe o que o pano faz ENTRE as colunas nem sente o chão.
# Este solver anda com os mesmos 24 ossos, mas colide a PELE deles: a cada iteração ele
# calcula onde ~500 pontos reais da saia estão, tira esses pontos de dentro das pernas e
# do chão e devolve o empurrão às juntas. O resultado são só rotações nos sec_barra.

class Pele:
    """Deformação por ossos (LBS) em numpy, para medir e colidir sem o depsgraph."""

    def __init__(self, esq, obs, so=None):
        import numpy as np
        self.np, self.esq = np, esq
        ind = {n: i for i, n in enumerate(esq.nomes)}
        co, gi, gw, pc = [], [], [], []
        for ob in obs:
            nomes = {g.index: ind.get(g.name) for g in ob.vertex_groups}
            ids = {i: n for n, i in _ids(ob).items()} if "pecas" in ob else {}
            at = ob.data.attributes["peca"].data if "pecas" in ob else None
            for v in ob.data.vertices:
                peca = ids.get(at[v.index].value, ob.name) if at else ob.name
                if so and peca not in so:
                    continue
                ws = sorted(((g.weight, nomes[g.group]) for g in v.groups if nomes[g.group] is not None and g.weight > 0),
                            reverse=True)[:4]
                s = sum(w for w, _ in ws)
                if not s:
                    continue
                ws += [(0.0, 0)] * (4 - len(ws))
                co.append(tuple(ob.matrix_world @ v.co) + (1.0,))
                gi.append([i for _, i in ws])
                gw.append([w / s for w, _ in ws])
                pc.append(peca)
        self.co, self.gi, self.gw = np.array(co), np.array(gi), np.array(gw)
        self.peca = np.array(pc)
        self.inv = np.array([esq.rest[n].inverted() for n in esq.nomes])

    def matrizes(self, W):
        return self.np.array([W[n] for n in self.esq.nomes]) @ self.inv

    def pontos(self, W, sel=None):
        """Posição no mundo dos vértices (ou só de `sel`) na pose W."""
        np = self.np
        M = self.matrizes(W)
        co, gi, gw = (self.co, self.gi, self.gw) if sel is None else (self.co[sel], self.gi[sel], self.gw[sel])
        return np.einsum("vk,vkij,vj->vi", gw, M[gi][:, :, :3, :], co)


class PanoSaia:
    """Barra do hábito por posição (PBD): 8 colunas x 3 ossos de comprimento fixo."""

    COLS = list(COLUNAS)
    LADO = 0.50             # seno do maior desvio de lado de um osso da barra

    def __init__(self, esq, roupa, acessorios=None):
        import numpy as np
        self.np, self.esq = np, esq
        self.nomes = [[f"sec_barra_{c}{k}" for c in self.COLS] for k in (1, 2, 3)]      # [nível][coluna]
        self.rest = np.array([[esq.rest[n] for n in ns] for ns in self.nomes])
        self.rinv = np.linalg.inv(self.rest)
        self.rel = np.array([[esq.rel[n] for n in ns] for ns in self.nomes])
        self.L = np.array([[esq.comp[n] for n in ns] for ns in self.nomes])             # (3, 8)
        pele = Pele(esq, [roupa], so=("habito_saia",))
        ind = {n: i for i, n in enumerate(esq.nomes)}
        self.fixos = [P + n for n in ("Hips", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg", "Spine")]
        sec = {ind[n]: (k, c) for k, ns in enumerate(self.nomes) for c, n in enumerate(ns)}
        fix = {ind[n]: j for j, n in enumerate(self.fixos)}
        # amostras: por célula (ângulo x altura), o ponto mais de dentro e o mais de fora
        ang = np.arctan2(pele.co[:, 0], -(pele.co[:, 1] - Y_EIXO_SAIA))
        r = np.hypot(pele.co[:, 0], pele.co[:, 1] - Y_EIXO_SAIA)
        ws = np.where(np.isin(pele.gi, list(sec)), pele.gw, 0).sum(1)
        cel = {}
        for i in np.nonzero(ws > 0.25)[0]:
            k = (int((ang[i] + math.pi) / (2 * math.pi) * 24) % 24, int(pele.co[i, 2] / 0.055))
            a, b = cel.get(k, (i, i))
            cel[k] = (i if r[i] < r[a] else a, i if r[i] > r[b] else b)
        ids = sorted({i for ab in cel.values() for i in ab})
        co = [pele.co[i] for i in ids]
        pes = [(pele.gi[i], pele.gw[i]) for i in ids]
        self.n_pano = len(ids)
        self.massa_extra = 0
        # o que vai preso à saia (escapulário, livro, crânio, tinteiro): os cantos também sentem o chão
        for ob, pecas in ((roupa, ("escapulario_frente", "escapulario_franja")),
                          (acessorios, ("livro_capa", "cranio_cinto", "tinteiro_chifre"))):
            if ob is None:
                continue
            ac = Pele(esq, [ob], so=pecas)
            for nome in pecas:
                sel = np.nonzero((ac.peca == nome) & (np.isin(ac.gi, list(sec)).any(1)))[0]
                if not len(sel):
                    continue
                q = ac.co[sel, :3]
                cantos = set()
                for d in np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]):
                    cantos.add(int(sel[np.argmax(q @ d)]))
                for i in cantos:
                    g = [(j, w) for j, w in zip(ac.gi[i], ac.gw[i]) if j in sec or j in fix]
                    s = sum(w for _, w in g)
                    co.append(ac.co[i])
                    pes.append(([j for j, _ in g] + [0] * (4 - len(g)), [w / s for _, w in g] + [0.0] * (4 - len(g))))
        S = len(co)
        self.co = np.array(co, dtype=float)
        self.wsec, self.wfix = np.zeros((S, 3, 8)), np.zeros((S, len(self.fixos)))
        self.J = np.zeros((S, 3, 8))
        for s, (gi, gw) in enumerate(pes):
            for j, w in zip(gi, gw):
                if w <= 0:
                    continue
                if j in sec:
                    k, c = sec[j]
                    self.wsec[s, k, c] += w
                    a, b = self.rest[k, c, :3, 3], self.rest[k, c, :3, 3] + self.rest[k, c, :3, 1] * self.L[k, c]
                    t = float(np.clip((self.co[s, :3] - a) @ (b - a) / ((b - a) @ (b - a)), 0.0, 1.0))
                    self.J[s, k, c] += w * t
                    if k:
                        self.J[s, k - 1, c] += w * (1 - t)
                elif j in fix:
                    self.wfix[s, fix[j]] += w
        self.J2 = np.maximum((self.J ** 2).sum((1, 2)), 0.12)
        # normal de cada amostra no descanso (para fora, perpendicular à queda do pano)
        rad = np.stack([self.co[:, 0], self.co[:, 1] - Y_EIXO_SAIA, np.zeros(S)], axis=1)
        rad /= np.maximum(np.linalg.norm(rad, axis=1, keepdims=True), 1e-6)
        self.nr = rad * 0.985 + np.array([0, 0, 0.17])
        pts = self.rest[:, :, :3, 3] + self.rest[:, :, :3, 1] * self.L[..., None]        # juntas 1..3 no descanso
        self.anel = np.linalg.norm(pts - np.roll(pts, -1, axis=1), axis=2)
        self.finv = np.array([esq.rest[n].inverted() for n in self.fixos])
        an = np.radians([COLUNAS[c] for c in self.COLS])
        self.fora = np.stack([np.sin(an), -np.cos(an), an * 0], axis=1)          # para fora, por coluna
        self.tang = np.stack([np.cos(an), np.sin(an), an * 0], axis=1)
        self.quadril0 = np.linalg.inv(np.array(esq.rest[P + "Hips"])[:3, :3])

    # colisores: a perna de verdade, em fatias (centro e raio medidos na malha), + a "ponte"
    # entre as duas (o pano não cai no vão). O pé segue como cápsula simples.
    RAIOS = (("UpLeg", "Leg", 0.104, 0.082), ("Leg", "Foot", 0.086, 0.062), ("Foot", "ToeBase", 0.070, 0.062))
    FATIAS = {"UpLeg": (0.10, 0.25, 0.45, 0.65, 0.85, 1.0), "Leg": (0.0, 0.2, 0.4, 0.65, 1.0)}

    def _medir_pernas(self):
        """[(osso, a local, b local, ra, rb)] da pele das pernas no descanso."""
        np, esq = self.np, self.esq
        pele = Pele(esq, [bpy.data.objects[n] for n in ("corpo", "roupa") if n in bpy.data.objects], so=("corpo", "meias"))
        out = []
        for lado in LADOS:
            sx = 1 if lado == "Left" else -1
            v = pele.co[(pele.co[:, 0] * sx > 0.005) & (pele.co[:, 2] < 0.98) & (abs(pele.co[:, 0]) < 0.32), :3]
            for osso, fim, _, _ in self.RAIOS[:2]:
                a = np.array(esq.rest[P + lado + osso].translation)
                b = np.array(esq.rest[P + lado + fim].translation)
                eixo = (b - a) / np.linalg.norm(b - a)
                L = np.linalg.norm(b - a)
                t = (v - a) @ eixo / L
                fat = []
                for f in self.FATIAS[osso]:
                    p = v[abs(t - f) < 0.05]
                    if len(p) < 6:
                        continue
                    q = p - np.outer((p - a) @ eixo, eixo)          # projetada no plano da fatia
                    c = (np.percentile(q, 2, axis=0) + np.percentile(q, 98, axis=0)) / 2
                    r = float(np.percentile(np.linalg.norm(q - c, axis=1), 92))
                    fat.append((c - eixo * (c @ eixo) + eixo * ((a @ eixo) + f * L), min(r, 0.125)))
                inv = np.linalg.inv(np.array(esq.rest[P + lado + osso]))
                loc = [(inv[:3, :3] @ c + inv[:3, 3], r) for c, r in fat]
                out += [(P + lado + osso, c0, c1, r0, r1) for (c0, r0), (c1, r1) in zip(loc, loc[1:])]
        return out

    def _pernas(self, W):
        """Pontas (n, 2, 3) dos colisores num quadro; os raios ficam em self.raios (n, 2)."""
        np = self.np
        if not hasattr(self, "_fatias"):
            self._fatias = self._medir_pernas()
        pts, raios = [], []
        # caído no chão valem as cápsulas gordas: o pano tem de ficar longe da perna, não rente
        for osso, a, b, ra, rb in ([] if self.gordo else self._fatias):
            M = np.array(W[osso])
            pts.append((M[:3, :3] @ a + M[:3, 3], M[:3, :3] @ b + M[:3, 3]))
            raios.append((ra, rb))
        J = {l + n: np.array(W[P + l + n].translation) for l in LADOS for n in ("UpLeg", "Leg", "Foot", "ToeBase")}
        for lado in LADOS:
            for a, b, ra, rb in (self.RAIOS if self.gordo else self.RAIOS[2:]):
                pts.append((J[lado + a], J[lado + b]))
                raios.append((ra, rb))
        for a, b, ra, rb in self.RAIOS[:2]:
            for t in (0.25, 0.55, 0.9):
                pts.append(tuple(J[l + a] * (1 - t) + J[l + b] * t for l in reversed(LADOS)))
                raios.append(((ra + (rb - ra) * t) * 0.80,) * 2)
        self.raios = np.array(raios)
        return np.array(pts)

    def _capsulas(self, pts, folga):
        return pts[:, 0], pts[:, 1], self.raios[:, 0] + folga, self.raios[:, 1] + folga

    def _ossos(self, hips, x):
        """Matrizes de pose (3, 8, 4, 4) para as juntas x (3, 8, 3), com rotação mínima."""
        np = self.np
        W = np.empty((3, 8, 4, 4))
        pai = np.broadcast_to(hips, (8, 4, 4))
        for k in range(3):
            base = pai @ self.rel[k]
            cab = base[:, :3, 3]
            u = base[:, :3, 1]
            d = x[k] - cab
            d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
            v = np.cross(u, d)
            c = (u * d).sum(1)
            K = np.zeros((8, 3, 3))
            K[:, 0, 1], K[:, 0, 2], K[:, 1, 0] = -v[:, 2], v[:, 1], v[:, 2]
            K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -v[:, 0], -v[:, 1], v[:, 0]
            R = np.eye(3) + K + K @ K / np.maximum(1 + c, 1e-4)[:, None, None]
            W[k] = base
            W[k, :, :3, :3] = R @ base[:, :3, :3]
            pai = W[k]
        return W

    def simular(self, W_q, forma=lambda q: 60.0, arrasto=lambda q: 4.0, folga=0.010, passos=8, iters=6,
                aquecer=15, gravidade=15.0, abre=(1.15, 1.35, 1.6), atrito=0.55, chao=0.008, fim_parado=10,
                pendurar=0.2, dobra=(52.0, 65.0, 60.0), junto=0.6, objeto=None,
                vmax=4.5, ciclo=False, ar_vem=(0.0, 0.0, 0.0), voltas=3, maciez=None, alavanca=0.12, lados=None, lado=0.50, gordo=False,
                coxa=(0.84, 0.72)):
        """W_q: matrizes de pose por quadro (dict). forma(q): rigidez que devolve o pano ao
        cone (1/s²); arrasto(q): freio do ar (1/s). Devolve por quadro {osso: basis}.
        ciclo=True: W_q sem o quadro repetido; simula `voltas` voltas e grava a última.
        ar_vem: velocidade do ar (m/s) que passa pelo corpo (ciclos no lugar)."""
        np, esq = self.np, self.esq
        self.gordo = gordo
        # o empurrão da perna some acima da coxa: ali o braço de alavanca é de poucos cm e 1 cm de
        # contato abriria a coluna inteira (a saia "inflava" desde a cintura)
        t_ = np.clip((coxa[0] - self.co[:, 2]) / (coxa[0] - coxa[1]), 0, 1)
        self.aceita = t_ * t_ * (3 - 2 * t_)
        n = len(W_q)
        fol = (lambda i: float(folga(i % n + 1))) if callable(folga) else (lambda i: folga)
        dt = 1.0 / A.FPS / passos
        Hq = [np.array(W[P + "Hips"]) for W in W_q]
        Fq = [np.array([W[f] for f in self.fixos]) @ self.finv for W in W_q]
        Cq = [self._pernas(W) for W in W_q]
        x = self._ossos_retos(Hq[0])
        xa = x.copy()
        X, varas = [], []
        alto = np.full((3, 8), chao)
        R0 = {n: self.esq.rest[n] for n in self.esq.nomes}
        fix0 = np.array([R0[f] for f in self.fixos]) @ self.finv
        x0_ = self.rest[:, :, :3, 3] + self.rest[:, :, :3, 1] * self.L[..., None]
        self.pen0 = None
        self._empurrao(np.array(R0[P + "Hips"]), x0_, np.einsum("sf,fij,sj->si", self.wfix, fix0[:, :3, :], self.co),
                       fix0, self._capsulas(self._pernas(R0), fol(0)), chao, None)
        if gordo:
            self.pen0 = self.pen0 * 0
        self.J2 = np.maximum((self.J ** 2).sum((1, 2)), alavanca)   # quanto menor, mais o pano cede perto do cós
        grav = gravidade if callable(gravidade) else (lambda q: gravidade)
        self.LADO = lado
        cosm = [np.full(8, math.radians(d)) for d in dobra]
        if lados:                                   # colunas de lado e de trás abrem menos que as da frente
            for i_, c_ in enumerate(self.COLS):
                cosm[0][i_] = math.radians(lados.get(c_, dobra[0]))
        ar_vem = np.array(ar_vem)
        if ciclo:
            fim_parado = 0
        for i in range(-(voltas - 1) * n if ciclo else -aquecer, n):
            q0, q1 = ((i - 1) % n, i % n) if ciclo else (max(i - 1, 0), max(i, 0))
            fk, ar = forma(q1 + 1), arrasto(q1 + 1)
            g = np.array([0, 0, -float(grav(q1 + 1))])
            if q1 >= n - fim_parado:
                ar += 40.0 * (q1 - (n - fim_parado) + 1) / fim_parado
            vara = objeto(q1 + 1, W_q[q1]) if objeto else None     # (a, b, raio, modo): o cajado
            vara0 = objeto(q0 + 1, W_q[q0]) if objeto else None
            for s in range(1, passos + 1):
                f = s / passos
                hips = Hq[q0] * (1 - f) + Hq[q1] * f
                fix = Fq[q0] * (1 - f) + Fq[q1] * f
                cap = Cq[q0] * (1 - f) + Cq[q1] * f
                A_, B_, ra, rb = self._capsulas(cap, fol(q1))
                vara_s = vara
                if vara and vara0 and vara0[3] == vara[3]:
                    vara_s = (vara0[0] * (1 - f) + vara[0] * f, vara0[1] * (1 - f) + vara[1] * f, *vara[2:])
                alvo = self._alvo(hips, x, pendurar)
                alto = np.maximum(chao, alto - 0.0015)     # chão de cada junta: sobe se a pele embaixo dela fura
                v = (x - xa) / dt
                xa = x.copy()
                x0 = x.copy()
                vh = (Hq[q1][:3, 3] - Hq[q0][:3, 3]) * A.FPS * junto + ar_vem      # o ar anda junto com o corpo
                v = vh + (v - vh) * math.exp(-ar * dt) + (g + (alvo - x) * fk) * dt
                x = x + v * dt
                corr = np.zeros_like(x)
                Pf = np.einsum("sf,fij,sj->si", self.wfix, fix[:, :3, :], self.co)
                for it in range(iters):
                    # anel: o pano abre as pregas até `abre` x a largura de descanso
                    nx = np.roll(x, -1, axis=1)
                    d = nx - x
                    dist = np.linalg.norm(d, axis=2)
                    ex = np.maximum(dist - self.anel * np.array(abre)[:, None], 0) \
                        - np.maximum(self.anel * 0.30 - dist, 0)
                    c = (d / np.maximum(dist, 1e-6)[..., None]) * (ex * 0.35)[..., None]
                    x = x + c - np.roll(c, 1, axis=1)
                    x = self._dobra(hips, x, cosm, alto)
                    dx = self._empurrao(hips, x, Pf, fix, (A_, B_, ra, rb), chao, vara_s)
                    corr += dx
                    x = x + dx
                    alto = np.where((dx[..., 2] > 2e-4) & (x[..., 2] < 0.14), np.maximum(alto, x[..., 2]), alto)
                    x = self._dobra(hips, x, cosm, alto)
                # nenhuma junta anda mais que `vmax` (m/s), nem empurrada: o pano escorrega, não salta
                dx = x - x0
                m = np.linalg.norm(dx, axis=2, keepdims=True)
                x = self._dobra(hips, x0 + dx * np.minimum(1.0, vmax * dt / np.maximum(m, 1e-9)), cosm, alto)
                # o empurrão da perna não vira velocidade (pano não ricocheteia), e há teto de 4 m/s
                xa = xa + corr * 0.85
                dv = (x - xa) / dt
                vm = np.linalg.norm(dv, axis=2, keepdims=True)
                xa = x - dv * np.minimum(1.0, 4.0 / np.maximum(vm, 1e-9)) * dt
                toca = np.clip((0.035 - x[..., 2]) / 0.02, 0, 1)[..., None] * atrito
                xa = xa + (x - xa) * np.concatenate([toca, toca, toca * 0], axis=2)   # atrito: some a velocidade no plano
            if i >= 0:
                X.append(x.copy())
                varas.append(vara)
        k_ = 3 if ciclo else 1                      # ciclo: três cópias, para a emenda ser lisa também
        margem = min(n, 12)
        faixa = range(n - margem, 2 * n + margem) if ciclo else None
        X = self._amaciar(X * k_, Hq * k_, Fq * k_, Cq * k_, fol, chao, cosm, varas * k_, faixa=faixa, **(maciez or {}))
        saida = []
        for i, x in enumerate(X[n:2 * n] if ciclo else X):
            W = self._ossos(Hq[i], x)
            b = {}
            for k in range(3):
                for c in range(8):
                    pai = Hq[i] if k == 0 else W[k - 1, c]
                    b[self.nomes[k][c]] = Matrix(np.linalg.inv(pai @ self.rel[k, c]) @ W[k, c]).to_quaternion().to_matrix().to_4x4()
            saida.append(b)
        return saida

    def _empurrao(self, hips, x, Pf, fix, cap, chao, vara):
        """Quanto cada junta anda para a pele sair das pernas, do chão e do objeto caído."""
        np = self.np
        A_, B_, ra, rb = cap
        AB = B_ - A_
        ab2 = np.maximum((AB ** 2).sum(1), 1e-9)
        # pele
        M = self._ossos(hips, x) @ self.rinv
        S_ = len(self.co)
        Ms = (self.wsec.reshape(S_, 24) @ M[:, :, :3, :].reshape(24, 12)).reshape(S_, 3, 4)
        p = Pf + (Ms @ self.co[..., None])[..., 0]
        # lado de fora: a perna tem de ficar do avesso do pano. Se a cápsula está na
        # frente da amostra (na direção da normal), o pano anda até passar dela
        Mf = (self.wfix @ fix[:, :3, :3].reshape(len(fix), 9)).reshape(S_, 3, 3)
        N = ((Mf + Ms[:, :, :3]) @ self.nr[..., None])[..., 0]
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
        rel = p[:, None, :] - A_[None]
        t = np.clip((rel * AB[None]).sum(2) / ab2, 0, 1)
        dl = rel - t[..., None] * AB[None]
        dn = (dl * N[:, None, :]).sum(2)
        lat2 = (dl ** 2).sum(2) - dn ** 2
        rr = ra + (rb - ra) * t
        pen = np.where((lat2 < rr ** 2) & (dn > -0.30), np.sqrt(np.maximum(rr ** 2 - lat2, 0)) - dn, 0)
        if self.pen0 is None:                          # no descanso o pano já encosta na coxa: isso não conta
            self.pen0 = np.maximum(pen, 0)
            return None
        if pen.shape == self.pen0.shape:
            pen = pen - self.pen0
        pen[self.n_pano:] = 0                          # objetos só sentem o chão
        emp = N * np.clip(pen.max(axis=1), 0, 0.05)[:, None]
        emp *= self.aceita[:, None]
        baixo = np.maximum(chao - p[:, 2], 0)
        if vara is not None and vara[3] == "cima":     # o pano cai por cima da haste deitada
            a, b, r = vara[:3]
            ab = b - a
            tv = np.clip(((p[:, :2] - a[:2]) @ ab[:2]) / (ab[:2] @ ab[:2]), 0, 1)
            eixo = a + tv[:, None] * ab
            perto = np.linalg.norm(p[:, :2] - eixo[:, :2], axis=1) < 0.045
            baixo = np.where(perto, np.maximum(baixo, np.clip(eixo[:, 2] + r - p[:, 2], 0, 0.03)), baixo)
        elif vara is not None:                         # haste em pé: o pano cede e encosta nela por dentro
            emp[:self.n_pano] += self._encosta(hips, p[:self.n_pano], *vara[:3])
        emp[:, 2] += baixo
        m = np.linalg.norm(emp, axis=1)
        if m.max() <= 1e-5:
            return np.zeros_like(x)
        w = self.J * m[:, None, None]
        num = ((w * self.J).reshape(S_, 24).T @ (emp / self.J2[:, None])).reshape(3, 8, 3)
        return 1.2 * num / np.maximum(w.sum(0), 1e-9)[..., None] * (w.sum(0) > 1e-9)[..., None]

    def _encosta(self, hips, p, a, b, r, cheio=0.05, some=0.13):
        """Quanto cada amostra recua para o lado do quadril para a haste (a ponta, b topo) ficar por
        fora do pano. As amostras são esparsas (15 graus): recua quem está a até `some` m de lado."""
        np = self.np
        ab = b - a
        out = np.zeros_like(p)
        if ab[2] < 0.12 * np.linalg.norm(ab):
            return out
        t = (p[:, 2] - a[2]) / ab[2]
        d = (a + np.clip(t, 0, 1)[:, None] * ab)[:, :2] - hips[:2, 3]        # do quadril à haste, na altura da amostra
        dist = np.maximum(np.linalg.norm(d, axis=1), 1e-6)
        u = d / dist[:, None]
        rel = p[:, :2] - hips[:2, 3]
        longe, lado = (rel * u).sum(1), np.abs(rel[:, 0] * u[:, 1] - rel[:, 1] * u[:, 0])
        pen = longe - (dist - r)
        ok = (t > -0.04) & (t < 1) & (dist > 0.15) & (longe > 0) & (pen < 0.30)
        k = np.clip((some - lado) / (some - cheio), 0, 1)
        out[:, :2] = -u * (np.clip(pen, 0, 0.05) * k * ok * 0.5)[:, None]
        return out

    def _amaciar(self, X, Hq, Fq, Cq, folga, chao, cosm, varas, filtro=4, limite=0.10,
                 estalo=0.07, larga=4, faixa=None):
        """Tira estalo e tremor SEM perder o contato: suaviza as juntas no mundo (mais onde a
        aceleração passa de `limite` m/quadro²) e reprojeta cada quadro em chão, pele e comprimento."""
        np = self.np
        X = np.array(X)
        for volta in range(3):
            for _ in range(10):
                ac = np.zeros(X.shape[:3])
                ac[1:-1] = np.linalg.norm(X[2:] - 2 * X[1:-1] + X[:-2], axis=3)
                w = np.clip(ac / limite - 1, 0, 1)
                for _k in range(2):
                    w[1:-1] = np.maximum(w[1:-1], 0.7 * np.maximum(w[:-2], w[2:]))
                if w.max() <= 0:
                    break
                X[1:-1] += 0.5 * w[1:-1, ..., None] * ((X[2:] + X[:-2]) / 2 - X[1:-1])
            for _ in range(filtro if volta == 0 else 1):
                X[1:-1] = 0.25 * X[:-2] + 0.5 * X[1:-1] + 0.25 * X[2:]
            for i in faixa or range(len(X)):
                x, hips, fix = X[i].copy(), Hq[i], Fq[i]
                cap = self._capsulas(Cq[i], folga(i))
                Pf = np.einsum("sf,fij,sj->si", self.wfix, fix[:, :3, :], self.co)
                alto = np.full((3, 8), chao)
                x = self._dobra(hips, x, cosm, alto)
                for _ in range(16):
                    dx = self._empurrao(hips, x, Pf, fix, cap, chao, varas[i])
                    x = x + dx
                    alto = np.where((dx[..., 2] > 2e-4) & (x[..., 2] < 0.14), np.maximum(alto, x[..., 2]), alto)
                    x = self._dobra(hips, x, cosm, alto)
                X[i] = x
        # última passada: o que ainda vira num quadro só (a barra da frente indo para baixo do corpo)
        # se espalha por ~`larga` quadros; aqui valem só o comprimento e o chão
        livre = [math.pi] * 3
        for _ in range(3):
            for _k in range(60):
                ac = np.zeros(X.shape[:3])
                ac[1:-1] = np.linalg.norm(X[2:] - 2 * X[1:-1] + X[:-2], axis=3)
                ac = ac.max(axis=1, keepdims=True).repeat(3, 1)            # a coluna inteira junto
                w = np.clip(ac / estalo - 1, 0, 1)
                if w.max() <= 0:
                    break
                for _j in range(larga):
                    w[1:-1] = np.maximum(w[1:-1], 0.85 * np.maximum(w[:-2], w[2:]))
                X[1:-1] += 0.5 * w[1:-1, ..., None] * ((X[2:] + X[:-2]) / 2 - X[1:-1])
            for i in faixa or range(len(X)):
                hips, fix = Hq[i], Fq[i]
                A_, B_, ra, rb = self._capsulas(Cq[i], folga(i))
                Pf = np.einsum("sf,fij,sj->si", self.wfix, fix[:, :3, :], self.co)
                alto = np.full((3, 8), chao)
                x = self._dobra(hips, X[i].copy(), livre, alto, setor=False)
                for _k in range(12):
                    dx = self._empurrao(hips, x, Pf, fix, (A_, B_, ra * 0, rb * 0), chao, varas[i])
                    x = x + dx
                    alto = np.where((dx[..., 2] > 2e-4) & (x[..., 2] < 0.14), np.maximum(alto, x[..., 2]), alto)
                    x = self._dobra(hips, x, livre, alto, setor=False)
                X[i] = x
        return X

    def _dobra(self, hips, x, maximo, chao, setor=True):
        """Comprimento fixo + dobra máxima entre um osso e o anterior (o 1º, com o cone do
        quadril): a lã grossa dobra largo e nunca vira do avesso."""
        np = self.np
        base = hips @ self.rel[0]
        p, u = base[:, :3, 3], base[:, :3, 1]
        Rq = hips[:3, :3] @ self.quadril0
        tg, ou = self.tang @ Rq.T, self.fora @ Rq.T
        for k in range(3):
            d = x[k] - p
            d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
            c = (d * u).sum(1)
            lat = d - c[:, None] * u
            lat = lat / np.maximum(np.linalg.norm(lat, axis=1, keepdims=True), 1e-9)
            lim = np.broadcast_to(maximo[k], (8,))
            muito = c < np.cos(lim)
            d = np.where(muito[:, None], u * np.cos(lim)[:, None] + lat * np.sin(lim)[:, None], d)
            # cada coluna fica no seu setor: não cruza a vizinha nem entra por baixo dele
            lado, fora = (d * tg).sum(1), (d * ou).sum(1)
            l2, f2 = np.clip(lado, -self.LADO, self.LADO), np.maximum(fora, -0.20)
            eixo = np.cross(tg, ou)
            z2 = (d * eixo).sum(1)
            falta = np.sqrt(np.maximum(1 - l2 ** 2 - f2 ** 2, 1e-4)) * np.where(z2 < 0, -1, 1)
            mexeu = ((l2 != lado) | (f2 != fora)) & setor
            d = np.where(mexeu[:, None], tg * l2[:, None] + ou * f2[:, None] + eixo * falta[:, None], d)
            # perto do chão a barra deita, não fica em pé como tábua; com o quadril no chão (corpo
            # caído), o pano só desce a partir do cós: a barra não arma balão nas costas
            teto = np.full(8, 0.12 if k else 1.0)
            teto = np.where(p[:, 2] < 0.40, teto, 1.0)
            if hips[2, 3] < 0.45:
                teto = np.minimum(teto, np.interp(hips[2, 3], [0.30, 0.45], [-0.10 if k else 0.02, 1.0]))
                teto = np.where(p[:, 2] < 0.10, np.maximum(teto, 0.12), teto)
            sobe = d[:, 2] > teto
            if sobe.any():
                h = d[:, :2] / np.maximum(np.linalg.norm(d[:, :2], axis=1, keepdims=True), 1e-6)
                plano = np.concatenate([h * np.sqrt(1 - teto ** 2)[:, None], teto[:, None]], axis=1)
                d = np.where(sobe[:, None], plano, d)
            fundo = p[:, 2] + d[:, 2] * self.L[k] < chao[k]       # a junta para no chão, sem encolher o osso
            if fundo.any():
                dz = np.clip((chao[k] - p[:, 2]) / self.L[k], -1, 1)
                h = d[:, :2] / np.maximum(np.linalg.norm(d[:, :2], axis=1, keepdims=True), 1e-6)
                reto = np.concatenate([h * np.sqrt(1 - dz ** 2)[:, None], dz[:, None]], axis=1)
                d = np.where(fundo[:, None], reto, d)
            x[k] = p + d * self.L[k][:, None]
            p, u = x[k], d
        return x

    def _ossos_retos(self, hips):
        np = self.np
        x = np.empty((3, 8, 3))
        pai = np.broadcast_to(hips, (8, 4, 4))
        for k in range(3):
            pai = pai @ self.rel[k]
            x[k] = pai[:, :3, 3] + pai[:, :3, 1] * self.L[k][:, None]
        return x

    def _alvo(self, hips, x, pendurar):
        """Cone do descanso preso ao quadril, misturado com o cone a prumo (gravidade)."""
        np = self.np
        out = np.empty((3, 8, 3))
        p = (hips @ self.rel[0])[:, :3, 3]
        R = hips[:3, :3] @ self.quadril0
        for k in range(3):
            d0 = self.rest[k, :, :3, 1]
            d = (d0 @ R.T) * (1 - pendurar) + d0 * pendurar
            d = d / np.linalg.norm(d, axis=1, keepdims=True)
            out[k] = p + d * self.L[k][:, None]
            p = x[k]
        return out


def livro_na_saia(esq, basis_q, pesos=None, chao=0.012,
                  cantos=None, fr=0.34, segue=1.0):
    """O livro pesa 2/3 no pano da saia e 1/3 em sec_livro. Quando ele cai, os dois têm de
    girar juntos, senão a capa encolhe e entra na perna: sec_livro copia o movimento médio
    do pano (corrente idem) e a fita deita no chão. Só rotação e a posição do sec_livro."""
    pl = Pele(esq, [bpy.data.objects["acessorios"]], so=("livro_capa",))
    do_livro = pl.np.where(pl.gi == esq.nomes.index("sec_livro"), pl.gw, 0).sum(1)
    fr = float(do_livro.max())
    capa = pl.np.nonzero(do_livro > 0.2)[0]        # a fita não entra: tem o osso dela
    if pesos is None:                              # os da malha (o props.py copia o pano no ponto de contato)
        soma = {n: float(pl.np.where(pl.gi == i, pl.gw, 0).sum()) / len(pl.co)
                for i, n in enumerate(esq.nomes) if n.startswith("sec_barra")}
        pesos = [(n[10:], w) for n, w in soma.items() if w > 0.02]
    if not pesos:
        return
    nomes = [f"sec_barra_{c}" for c, _ in pesos]
    inv = {n: esq.rest[n].inverted() for n in nomes}
    hinv = esq.rest[P + "Hips"].inverted()
    for iq, b in enumerate(basis_q, 1):
        W = esq.mundo(b)
        S = Matrix(((0,) * 4,) * 4)
        for n, (_, w) in zip(nomes, pesos):
            S = S + (W[n] @ inv[n]) * w
        S = S * (1 / sum(w for _, w in pesos))
        ancora = esq.rest["sec_livro"].translation.lerp(Vector(LIVRO_CENTRO), 0.5)
        R = S.to_quaternion()
        sg = segue(iq) if callable(segue) else segue
        if sg < 1.0:                               # em pé o livro pesa: a mola dele segura parte da inclinação
            Q = (W[P + "Hips"] @ hinv).to_quaternion()
            R = Q.slerp(R, sg)
        R = R.to_matrix().to_4x4()
        R.translation = (S @ ancora) - R.to_3x3() @ ancora
        if cantos is not None:                     # o livro não fura o chão: só o terço dele anda, então 3x
            z = min((S @ c).z * (1 - fr) + (R @ c).z * fr for c in cantos)
            if z < 0.004:
                R.translation = R.translation + Vector((0, 0, (0.004 - z) / fr))
            for _ in range(3):                     # e confere na pele de verdade, vértice a vértice
                W["sec_livro"] = R @ esq.rest["sec_livro"]
                p = pl.pontos(W, capa)[:, 2]
                pior = int(p.argmin())
                if p[pior] > 0.001:
                    break
                R.translation = R.translation + Vector((0, 0, (0.003 - float(p[pior])) / float(do_livro[capa[pior]])))
        alvo = R @ esq.rest["sec_livro"]
        for a, prox in (("sec_corrente_1", None), ("sec_corrente_2", alvo.translation)):
            base = W[esq.pai[a]] @ esq.rel[a]
            fim = prox if prox is not None else (R @ esq.rest["sec_corrente_2"]).translation
            if fim.z < 0.02:                       # caído: a corrente deita no chão
                fim = Vector((fim.x, fim.y, 0.02))
            M = (A.alinhar(base.to_3x3().col[1], fim - base.translation) @ base.to_3x3()).to_4x4()
            M.translation = base.translation
            b[a], W[a] = base.inverted() @ M, M
        b["sec_livro"] = esq.basis_de("sec_livro", W, alvo)
        W["sec_livro"] = alvo
        base = W["sec_livro"] @ esq.rel["sec_fita_1"]
        d = base.to_3x3().col[1].copy()
        L = esq.comp["sec_fita_1"]
        z = base.translation.z + d.z * L
        if z < chao:                               # a fita não fura o chão: deita nele
            dz = max(-1.0, min(1.0, (chao - base.translation.z) / L))
            h = Vector((d.x, d.y, 0))
            h = h.normalized() if h.length > 1e-4 else Vector((1, 0, 0))
            d = h * math.sqrt(1 - dz * dz) + Vector((0, 0, dz))
        M = (A.alinhar(base.to_3x3().col[1], d) @ base.to_3x3()).to_4x4()
        M.translation = base.translation
        b["sec_fita_1"] = base.inverted() @ M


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
        self.pe_fk = {}                    # lado -> (peso 0..1, plantar): pé levado pela canela
        self.mao_d = None                  # Matrix 4x4 (mão direita no mundo)
        self.polo_d = None
        self.mao_e = None
        self.polo_e = None
        self.terco = (0.0, 0.0)            # (terço na mão 0..1, quanto o polegar puxou a conta 0..1)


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

    def cajado_deitado(self, T, a, yaw=0.0, quique=0.0):
        """Como cajado_ponta, mas a MALHA do cajado manda: nada dela passa do chão. Se a
        ponta de cima (cabeça e sino incluídos, de qualquer tamanho) entraria no chão, a
        haste sobe girando na ponteira. `quique` levanta a cabeça mais um tanto (m)."""
        import numpy as np
        if not hasattr(self, "_caj"):
            caj = bpy.data.objects["cajado"]
            fora = set(_vertices_da_peca(caj, "campainha"))
            inv = self.esq.rest[P + "RightHand"].inverted()
            self._caj = np.array([tuple(inv @ v.co) for v in caj.data.vertices if v.index not in fora])
        a, T = Vector(a).normalized(), Vector(T)
        h = Vector((a.x, a.y, 0))
        for _ in range(12):
            H = np.array(self.cajado_ponta(T, a, yaw))
            p = self._caj @ H[:3, :3].T + H[:3, 3]
            d = p - np.array(T)
            along = d @ np.array(a)
            falta = 0.002 - p[:, 2] + quique * np.clip(along / self.Lg, 0, 1.6)
            falta = np.where(quique > 0, np.where(along > 0.25, falta, 0.002 - p[:, 2]), falta) if a.z < 0.35 else -p[:, 2]
            i = int(np.argmax(falta))
            if falta[i] < 5e-4:
                break
            if along[i] < 0.12 or h.length < 1e-6:           # a ponteira: sobe o cajado
                T = T + Vector((0, 0, float(falta[i])))
            else:
                e = math.asin(min(1.0, max(-1.0, a.z))) + float(falta[i]) / max(float(along[i]), 0.12)
                a = h.normalized() * math.cos(e) + Vector((0, 0, math.sin(e)))
        return self.cajado_ponta(T, a, yaw)

    def cajado_cabeca(self, G, a, yaw=0.0, alt=0.0):
        """Pega em G e eixo a; se a cabeça (qualquer arma) passaria do chão, a haste sobe girando
        na pega até o ponto mais baixo da malha ficar a `alt` do chão."""
        import numpy as np
        self.cajado_deitado(self.T0, self.a0)      # garante self._caj
        a = Vector(a).normalized()
        h = Vector((a.x, a.y, 0))
        h = h.normalized() if h.length > 1e-6 else Vector((0, -1, 0))
        for _ in range(14):
            M = self.cajado_pega(G, a, yaw)
            H = np.array(M)
            p = self._caj @ H[:3, :3].T + H[:3, 3]
            along = (p - np.array(G)) @ np.array(a)
            falta = np.where(along > 0.3, 0.003 + alt - p[:, 2], -1.0)
            i = int(np.argmax(falta))
            if falta[i] < 5e-4 or a.z > 0.5:
                break
            e = math.asin(max(-1.0, min(1.0, a.z))) + float(falta[i]) / max(float(along[i]), 0.3)
            a = h * math.cos(e) + Vector((0, 0, math.sin(e)))
        return self.cajado_pega(G, a, yaw)

    def solido(self):
        """Pele do que assenta no chão quando ele cai: tronco, cabeça, capuz e mozeta."""
        if not hasattr(self, "_solido"):
            obs = [bpy.data.objects[n] for n in ("corpo", "roupa", "armadura") if n in bpy.data.objects]
            p = Pele(self.esq, obs)
            np = p.np
            ind = {n: i for i, n in enumerate(self.esq.nomes)}
            ok = [ind[P + n] for n in ("Hips", "Spine", "Spine1", "Spine2", "Neck", "Head", "LeftShoulder", "RightShoulder")]
            ok += [i for n, i in ind.items() if n.startswith("sec_ombro")]
            sel = np.nonzero((np.where(np.isin(p.gi, ok), p.gw, 0).sum(1) > 0.8) & (p.peca != "almas"))[0]
            sel = sel[p.co[sel, 2] > 0.80]
            p.co, p.gi, p.gw, p.peca = p.co[sel], p.gi[sel], p.gw[sel], p.peca[sel]
            self._solido = p
        return self._solido

    def frente(self):
        """Pano da frente do peito (mozeta e túnica), para a mão pousar nele."""
        if not hasattr(self, "_frente"):
            p = Pele(self.esq, [bpy.data.objects["roupa"]], so=("mozeta", "habito_tronco", "escapulario_frente"))
            sel = p.np.nonzero((p.co[:, 1] < 0) & (p.co[:, 2] > 1.0) & (abs(p.co[:, 0]) < 0.2))[0]
            p.co, p.gi, p.gw, p.peca = p.co[sel], p.gi[sel], p.gw[sel], p.peca[sel]
            self._frente = p
        return self._frente

    def sola(self, lado):
        """Pele do pé (panos e dedos), para medir a altura dele."""
        if not hasattr(self, "_sola"):
            self._sola = {}
        if lado not in self._sola:
            p = Pele(self.esq, [bpy.data.objects[n] for n in ("corpo", "roupa")], so=("corpo", "pes_panos"))
            ind = [self.esq.nomes.index(P + lado + n) for n in ("Foot", "ToeBase")]
            sel = p.np.nonzero(p.np.where(p.np.isin(p.gi, ind), p.gw, 0).sum(1) > 0.6)[0]
            p.co, p.gi, p.gw, p.peca = p.co[sel], p.gi[sel], p.gw[sel], p.peca[sel]
            self._sola[lado] = p
        return self._sola[lado]

    def eixo_no_chao(self, G, a, folga=0.0):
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
            k, plantar = c.pe_fk.get(lado, (0.0, 0.0))
            if k > 0:
                Rk = _perna_fk(self, W, lado, plantar)
                Rp = Rp.to_quaternion().slerp(Rk.to_quaternion(), k).to_matrix()
                Rd = Rd.to_quaternion().slerp((Rk @ rot_mundo(-min(plantar * 0.3, 15), 0, 0)).to_quaternion(), k).to_matrix()
                pe_ = P + lado + "Foot"
                Mp = (Rp @ esq.rot_rest(pe_)).to_4x4()
                Mp.translation = W[pe_].translation
                basis[pe_], W[pe_] = esq.basis_de(pe_, W, Mp), Mp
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
        na_mao, puxa = c.terco                       # a mola (terco_pendente) lê daqui a cabeça do fio
        rel = esq.rel["sec_rosario_1"]
        pega = rel.translation.lerp(PEGA_TERCO - Vector((0, 0, 0.009 * puxa)), na_mao)
        basis["sec_rosario_1"] = Matrix.Translation(rel.inverted() @ pega)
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
    """FK dos dedos da esquerda. fecha 0..1 (garra) e até 2 (punho em volta do terço, com o
    polegar deitado sobre o indicador), abre (afasta), esfrega (o polegar passa a conta),
    tremor (graus)."""
    fk = {}
    punho = terco_na_mao(fecha)
    for i, d in enumerate(DEDOS):
        t = tremor * math.sin(q * 1.7 + i * 1.3)
        base = (-12 - 4 * i) * fecha - 4 + t
        fk[P + f"LeftHand{d}1"] = (0, (i - 1.5) * 4 * abre, base)
        fk[P + f"LeftHand{d}2"] = (0, 0, (-20 - 4 * i) * fecha - 6 + t)
        fk[P + f"LeftHand{d}3"] = (0, 0, -15 * fecha - 4)
    fk[P + "LeftHandIndex1"] = (0, -6 * abre, -12 * fecha - 4 - 8 * esfrega)
    fk[P + "LeftHandThumb1"] = (8 * polegar + 6 * esfrega, 0, -6 * polegar + (25 + 5 * esfrega) * punho)
    fk[P + "LeftHandThumb2"] = (0, 0, -10 * polegar - 10 * esfrega - 6 * punho)
    fk[P + "LeftHandThumb3"] = (0, 0, -8 * polegar - 8 * esfrega - 6 * punho)
    return fk


def terco_na_mao(fecha):
    """0 = o fio do terço pende do punho (mão aberta ou ocupada); 1 = passa por dentro da mão
    fechada e pende por baixo dela. Abrir a mão deixa o fio escorrer de volta para o punho."""
    return suave(0.9, 1.7, fecha)


# ==========================================================================
# 5. Ações
# ==========================================================================
GUARDA = {      # pose base de jogo: a curvatura de copista da apresentação
    "Spine": (8, 0, 0), "Spine1": (8, 0, 0), "Spine2": (6, 0, 0), "Neck": (18, 0, 0),
    "Head": (-26, 0, 0), "LeftShoulder": (2, 0, -2), "RightShoulder": (0, 0, -3),
}
QUADRIL_G = Vector((0.001, -0.005, 0.957))         # joelhos quase retos: a perna não pede espaço à saia
PE_G = {"Left": (0.145, -0.045, 0.0, 0.0, 8.0), "Right": (-0.145, 0.030, 0.0, 0.0, -8.0)}
# a esquerda conta o terço à frente do ventre: abaixo da barra da mozeta, acima do cinto
MAO_E_G = (Vector((0.158, -0.328, 1.078)), Vector((-0.82, -0.50, -0.12)), Vector((-0.42, 0.85, 0.10)))
POLO_E_G = (0.92, 0.05, 0.05)                     # cotovelo aberto: a boca da manga cai por fora do cinto
DEDOS_G = 2.0
PEGA_TERCO = Vector((0.020, 0.088, 0.050))         # onde o fio entra no punho (referencial da mão esquerda)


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
    """Parado, vivo: respira fundo e devagar, o peso passa do cajado para as pernas e volta, a
    cabeça chega atrasada e, no meio, o polegar passa três contas do terço. É a pose de onde
    todas as ações saem e aonde todas voltam (ver `costurar`)."""
    out = []
    for q in range(N + 1):
        f = q / N
        resp = _onda(f, (1.0, 1, 0.26), (0.18, 2, 0.20))
        peso = _onda(f, (1.0, 1, 0.55))
        c = quadro_guarda(ator, q, respira=resp, peso=peso,
                          olhar=(_onda(f, (1.8, 1, 0.42)), _onda(f, (3.2, 1, 0.72), (1.2, 2, 0.1))))
        c.fk[P + "Spine"] = tuple(a + b for a, b in zip(c.fk[P + "Spine"], (0.5 * resp, 0.9 * peso, 0.7 * peso)))
        env = suave(0.22, 0.32, f) * (1 - suave(0.60, 0.72, f))
        esf = env * (0.5 - 0.5 * math.cos(2 * math.pi * 3 * (f - 0.22)))       # devagar, conta a conta
        c.fk.update(dedos_esq(DEDOS_G, esfrega=0.9 * esf, q=q))
        c.terco = (1.0, esf)
        pos, dedos, palma = MAO_E_G
        c.mao_e = mao_esq(pos + Vector((0.008 * peso, -0.004 * resp, 0.007 * resp)), dedos, palma)
        c.polo_e = Vector(POLO_E_G)
        c.mao_d = mao_d_guarda(ator, dx=0.006 * peso, dz=0.003 * resp)
        out.append(c)
    return solas_no_chao(ator, out)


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


def solas_no_chao(ator, quadros):
    """Sobe o tornozelo o quanto a sola (medida na malha) passaria do chão."""
    for c in quadros:
        for _ in range(2):
            W = ator.esq.mundo(ator.resolver(c))
            for lado in LADOS:
                falta = 0.001 - float(ator.sola(lado).pontos(W)[:, 2].min())
                if falta > 0:
                    tz, Rp, Rd = c.pes[lado]
                    c.pes[lado] = (tz + Vector((0, 0, falta)), Rp, Rd)
    return quadros


def _onda(f, *harm):
    """Soma de cossenos: (amplitude, frequência por ciclo, fase em que é máximo)."""
    return sum(a * math.cos(2 * math.pi * n * (f - f0)) for a, n, f0 in harm)


def andar(ator, N=36):
    """Homem de 50 anos apoiado no cajado. Os dois passos são diferentes: no direito (f = 0)
    ele cai sobre a perna sem ajuda; no esquerdo (f = 0,5) o cajado planta junto, o corpo se
    apoia nele e a queda é menor. O peso desce logo depois do contato e sobe devagar; o tronco,
    o pescoço e a cabeça chegam atrasados, nessa ordem. A mão esquerda leva o terço à frente do ventre."""
    S = V_ANDAR * N / A.FPS                       # 0,72 m por ciclo
    beta = 0.64
    out = []
    for q in range(N + 1):
        f = (q + 25) / N % 1.0                     # começa com o pé E no chão, à frente, e o cajado plantado
        c = Quadro()
        yaw_q = _onda(f, (5.0, 1, 0.0))
        roll_q = _onda(f, (3.6, 1, 0.22), (0.8, 2, 0.12))
        # altura: mínima logo depois de cada contato (0,07 e 0,57), a do passo direito mais funda
        bob = _onda(f, (-0.012, 2, 0.08), (-0.004, 1, 0.08), (-0.003, 4, 0.06))
        pos = Vector((_onda(f, (-0.024, 1, 0.27)) - 0.008, _onda(f, (0.006, 2, 0.02)), 0.926 + bob))
        c.quadril = (pos, rot_mundo(4 + _onda(f, (1.0, 2, 0.10)), roll_q, yaw_q))
        omb = _onda(f, (-4.5, 1, 0.05))
        tw = omb - yaw_q
        apoio = _onda(f, (1.0, 1, 0.66))           # pendurado no cajado: pende para a direita
        c.fk = _fk(GUARDA, {
            "Spine": (3 + _onda(f, (1.2, 2, 0.12)), tw * 0.3, -roll_q * 0.35 - 0.8 * apoio),
            "Spine1": (3 + _onda(f, (1.2, 2, 0.15)), tw * 0.35, -roll_q * 0.3 - 0.8 * apoio),
            "Spine2": (1 + _onda(f, (0.9, 2, 0.18)), tw * 0.35, -roll_q * 0.2 - 0.6 * apoio),
            "Neck": (1 + _onda(f, (1.6, 2, 0.21)), -omb * 0.5, 0.8 * apoio),
            "Head": (-5 + _onda(f, (2.2, 2, 0.26), (0.8, 1, 0.25)), -omb * 0.5 + _onda(f, (1.2, 1, 0.40)), roll_q * 0.3 + apoio),
            "RightShoulder": (0, 0, -3.5 - 3.5 * apoio),
            "LeftShoulder": (0, 0, _onda(f, (1.5, 2, 0.12))),
        }, ator)
        c.fk.update(dedos_esq(DEDOS_G, q=q))
        c.terco = (1.0, 0.0)
        for lado, contato, sx in (("Right", 0.0, -1), ("Left", 0.5, 1)):
            c.pes[lado] = _passo(f, contato, beta, S, -0.02, 0.125 * sx, 7 * sx, 0.035, -7, 20, arrasta=0.35)
        # mão esquerda: carrega o terço à frente do ventre; balanço curto e atrasado
        bal = _onda(f, (1.0, 1, 0.55))
        g_ = MAO_E_G[0]
        c.mao_e = mao_esq(Vector((g_.x + pos.x * 0.6 - 0.006 * bal, g_.y - 0.034 - 0.012 * bal,
                                  g_.z - 0.071 + bob * 1.4 + _onda(f, (0.006, 2, 0.20)))),
                          MAO_E_G[1] + Vector((0, -0.05 * bal, 0)), MAO_E_G[2])
        c.polo_e = Vector(POLO_E_G)
        # cajado: planta com o pé esquerdo e recua com o chão; na volta passa rente ao chão
        gam = 0.55
        fc = (f - 0.5) % 1.0
        x_t, y_t0 = -0.44, -0.34
        if fc < gam:
            T = Vector((x_t, y_t0 + S * fc, 0.0))
            G = Vector((-0.415 + pos.x * 0.5, lerp(-0.30, -0.17, fc / gam), 0))
        else:
            s_ = (fc - gam) / (1 - gam)
            e = ease(s_)
            T = Vector((x_t - 0.015 * math.sin(math.pi * s_), lerp(y_t0 + S * gam, y_t0, e),
                        0.075 * math.sin(math.pi * s_ ** 0.85)))
            G = Vector((-0.415 + pos.x * 0.5, lerp(-0.17, -0.30, e), 0))
        d = G - T
        hz = math.sqrt(max(ator.Lg ** 2 - d.x ** 2 - d.y ** 2, 0.01))
        G.z = T.z + hz
        c.mao_d = ator.cajado_ponta(T, G - T, yaw=yaw_q * 0.5)
        out.append(c)
    return solas_no_chao(ator, out)


def correr(ator, N=20):
    """Corrida pesada: o cajado vai cruzado diante do corpo, nas duas mãos, e gira com os
    ombros. Passo curto e baixo, queda funda depois de cada contato, voo curto."""
    S = V_CORRER * N / A.FPS                       # 1,6 m por ciclo
    beta = 0.36
    out = []
    for q in range(N + 1):
        f = (q + 13) / N % 1.0                     # mesma fase do andar
        c = Quadro()
        yaw_q = _onda(f, (7.0, 1, 0.0))
        roll_q = _onda(f, (3.2, 1, 0.20))
        bob = _onda(f, (-0.030, 2, 0.13), (-0.006, 4, 0.11))
        pos = Vector((_onda(f, (-0.014, 1, 0.20)), _onda(f, (0.010, 2, 0.05)), 0.908 + bob))
        c.quadril = (pos, rot_mundo(8 + _onda(f, (2.0, 2, 0.16)), roll_q, yaw_q))
        omb = _onda(f, (-7.0, 1, 0.05))
        tw = omb - yaw_q
        c.fk = _fk(GUARDA, {
            "Spine": (3 + _onda(f, (2.0, 2, 0.18)), tw * 0.3, -roll_q * 0.35),
            "Spine1": (3 + _onda(f, (1.8, 2, 0.21)), tw * 0.35, -roll_q * 0.3),
            "Spine2": (1 + _onda(f, (1.2, 2, 0.24)), tw * 0.35, -roll_q * 0.1),
            "Neck": (-4 + _onda(f, (1.5, 2, 0.27)), -omb * 0.5, 0),
            "Head": (-11 + _onda(f, (2.5, 2, 0.32)), -omb * 0.45, roll_q * 0.3),
            "LeftShoulder": (0, 0, 2 + _onda(f, (2.0, 2, 0.18))), "RightShoulder": (0, 0, -2 - _onda(f, (2.0, 2, 0.18))),
        }, ator)
        c.fk.update(dedos_esq(0.95, q=q))
        for lado, contato, sx in (("Right", 0.0, -1), ("Left", 0.5, 1)):
            c.pes[lado] = _passo(f, contato, beta, S, 0.10, 0.115 * sx, 6 * sx, 0.085, -5, 30)
        # cajado cruzado: preso ao peito, um pouco atrasado em relação aos ombros
        atraso = rot_mundo(_onda(f, (3.0, 2, 0.30)), _onda(f, (2.0, 1, 0.30)), _onda(f, (-6.0, 1, 0.10)))
        a = (atraso @ Vector(CRUZADO["eixo"])).normalized()
        cen = Vector((pos.x, 0.0, 0.0))
        G = cen + atraso @ (Vector(CRUZADO["pega"]) - Vector((0, 0, 1.0))) + Vector((0, 0, 1.0 + _onda(f, (-0.024, 2, 0.20))))
        c.mao_d = ator.cajado_pega(G, a, yaw=CRUZADO["yaw"])
        c.polo_d = Vector(CRUZADO["polo_d"])
        c.mao_e = mao_na_haste(G, a, CRUZADO["entre_maos"], CRUZADO["dedos"])
        c.polo_e = Vector((0.8, 0.35, -0.6))
        out.append(c)
    return solas_no_chao(ator, out)


# cajado cruzado (corrida): pega da mão direita, eixo (para a cabeça do cajado) e a esquerda na haste
CRUZADO = dict(pega=(-0.27, -0.37, 1.00), eixo=(0.70, -0.30, 0.66), yaw=0.0, entre_maos=0.38,
               dedos=(-0.60, -0.50, 0.50), polo_d=(-0.7, 0.5, -0.5))


def mao_na_haste(G, a, dist, dedos, raio=0.018):
    """Mão esquerda fechada na haste, a `dist` metros da pega direita: a haste atravessa a palma."""
    a = Vector(a).normalized()
    y = Vector(dedos)
    y = (y - a * y.dot(a)).normalized()
    x = y.cross(a)                                  # palma virada para a haste (e para o corpo)
    if x.y < 0:
        x = -x
    p = Vector(G) + a * dist - y * 0.085 - x * (raio + 0.018)
    return mao_esq(p, y, x)


# ---- ações pose a pose ------------------------------------------------------
FK_CANAIS = ("Spine", "Spine1", "Spine2", "Neck", "Head", "LeftShoulder", "RightShoulder")


def estado_guarda(ator):
    d = {"q": tuple(QUADRIL_G), "qr": (0, 0, 0), "E": PE_G["Left"], "D": PE_G["Right"],
         "T": tuple(ator.T0), "G": tuple(ator.G0), "a": tuple(ator.a0), "modo": 0.0, "cy": 0.0,
         "mE": tuple(MAO_E_G[0]), "mEy": tuple(MAO_E_G[1]), "mEx": tuple(MAO_E_G[2]),
         "dE": (DEDOS_G, 0.0, 0.0, 0.0), "trem": 0.0, "garra": 0.0, "pE": POLO_E_G}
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
        return montar_quadros(self.ator, A.curvas_de_poses(self.poses), N)


def canais(ator, N, **chaves):
    """Ação por canal, cada um com os seus tempos (a sobreposição vem daí). Canal ausente fica
    na guarda; as chaves da guarda no primeiro e no último quadro entram sozinhas."""
    g = estado_guarda(ator)
    cv = {}
    for k, v0 in g.items():
        ks = [(q, tuple(v) if isinstance(v, (tuple, list, Vector)) else v) for q, v in chaves.pop(k, [])]
        if not ks or ks[0][0] > 1:
            ks = [(1, v0)] + ks
        if ks[-1][0] < N + 1:
            ks.append((N + 1, v0))
        cv[k] = Curva(ks)
    for k, ks in chaves.items():
        cv[k] = Curva(ks)
    return montar_quadros(ator, cv, N)


def montar_quadros(ator, cv, N):
    garra_pose = {k: v for k, v in ator.POSE.items() if k.startswith(P + "LeftHand") and k != P + "LeftHand"}
    out = []
    for q in range(1, N + 2):
        v = A.avaliar(cv, q)
        c = Quadro()
        c.fk = _fk(GUARDA, {k: v[k] for k in FK_CANAIS}, ator)
        fe, ab, pol, esf = v["dE"]
        dd = dedos_esq(fe, abre=ab, polegar=pol, esfrega=esf, tremor=v["trem"], q=q)
        g = v["garra"]
        c.terco = (terco_na_mao(fe) * (1 - g), esf)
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
        if "alt" in v:                         # a cabeça do cajado bate no chão: a malha manda
            h1 = ator.cajado_cabeca(G, Vector(v["a"]), v["cy"], v["alt"])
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
        c.polo_e = Vector(v["pE"])
        if "pD" in v:
            c.polo_d = Vector(v["pD"])
        out.append(c)
    return out

    
def _rz(v, ang, centro=(0.001, -0.005)):
    a = math.radians(ang)
    x, y = v[0] - centro[0], v[1] - centro[1]
    return (centro[0] + x * math.cos(a) - y * math.sin(a), centro[1] + x * math.sin(a) + y * math.cos(a), *v[2:])


def _rzv(v, ang):
    return tuple(rot_mundo(0, 0, ang) @ Vector(v))


def atacar(ator, N=36):
    """attack: martelada em diagonal, de trás do ombro direito para o chão à frente. Ele não
    esgrima: ergue um peso e o deixa cair com o corpo inteiro.
    1-8 carrega (peso na perna de trás, quadril e tronco enrolam, a mão esquerda mede a
    distância); 8-11 golpe, na ordem quadril, tronco, braço, cajado, com um passo curto do pé
    esquerdo; 11 IMPACTO (0,33 s); 11-17 segura o peso, a cabeça quica 3 cm; 18-28 arranca o
    cajado do chão, recua o pé e replanta a ponteira (28); 28-37 assenta na respiração do idle.
    Cancelável a partir do 19."""
    g = estado_guarda(ator)
    Q, G0, a0 = QUADRIL_G, Vector(g["G"]), Vector(g["a"])
    d = lambda x, y, z: tuple(Q + Vector((x, y, z)))
    E0, D0 = PE_G["Left"], PE_G["Right"]
    passo = (0.170, -0.340)
    return canais(
        ator, N,
        q=[(3, d(-0.014, 0.020, -0.016)), (6, d(-0.040, 0.058, -0.012)), (8, d(-0.036, 0.055, 0.004)),
           (11, d(0.0, -0.115, -0.085)), (13, d(0.006, -0.145, -0.108)), (17, d(0.004, -0.140, -0.100)),
           (22, d(-0.010, -0.075, -0.045)), (27, d(-0.012, -0.012, 0.002)), (30, d(-0.006, -0.004, -0.010)), (35, d(0, 0, 0))],
        qr=[(3, (1, 0, -3)), (7, (-4, 2.5, -15)), (8, (-3, 2.5, -14)), (10, (4, -1, 6)), (12, (6, -2, 12)), (17, (6, -2, 11)),
            (24, (5, 0, 2)), (30, (1, 0, -1)), (35, (0, 0, 0))],
        Spine=[(3, (1, -1, 0)), (7, (-6, -7, 0)), (8.6, (-6, -8, 0)), (11, (10, 4, 0)), (13, (17, 7, 0)), (17, (16, 6, 0)),
               (24, (5, 2, 0)), (30, (2, 0, 0)), (35, (0, 0, 0))],
        Spine1=[(3.5, (1, -1, 0)), (7.5, (-6, -8, 1)), (9, (-5, -8, 1)), (11.4, (8, 6, 0)), (13.5, (12, 8, 0)), (17.5, (11, 7, 0)),
                (25, (4, 2, 0)), (31, (1.5, 0, 0)), (36, (0, 0, 0))],
        Spine2=[(4, (0, -1, 0)), (8, (-4, -6, 0)), (9.4, (-3, -6, 0)), (11.8, (5, 5, 0)), (14, (7, 6, 0)), (18, (6, 5, 0)),
                (26, (2, 1, 0)), (32, (1, 0, 0)), (36, (0, 0, 0))],
        Neck=[(7, (2, 6, 0)), (11, (-4, -4, 0)), (14, (-2, -5, 0)), (18, (-4, -4, 0)), (27, (0, 0, 0)), (32, (1, 0, 0))],
        Head=[(4, (3, 4, 0)), (8, (4, 16, 0)), (11, (-16, -6, 0)), (13.5, (-10, -9, 0)), (18, (-16, -7, 0)), (26, (-5, -1, 0)),
              (31, (2, 1, 0)), (36, (0, 0, 0))],
        LeftShoulder=[(7, (0, 0, 6)), (11, (0, 0, -2)), (18, (0, 0, -2)), (28, (0, 0, 0))],
        RightShoulder=[(7.5, (0, 0, -12)), (9, (0, 0, -12)), (11.5, (6, 0, 5)), (18, (5, 0, 4)), (27, (0, 0, -3)), (33, (0, 0, 0))],
        E=[(6.5, E0), (8.6, (0.168, -0.200, 0.045, -8, 8)), (10.4, (*passo, 0.0, -7, 7)), (11.6, (*passo, 0.0, 0, 7)),
           (19, (*passo, 0.0, 0, 7)), (21, (*passo, 0.004, 10, 7)), (24, (0.168, -0.205, 0.040, 2, 8)), (27, E0)],
        D=[(3, D0), (8.5, D0), (11, (*D0[:3], 15, D0[4])), (13, (*D0[:3], 20, D0[4])), (18, (*D0[:3], 19, D0[4])), (24, D0)],
        modo=[(1, 1.0), (N + 1, 1.0)],
        G=[(1, G0), (3, G0 + Vector((-0.005, 0.015, 0.035))), (5.5, (-0.445, -0.09, 1.31)), (8, (-0.440, 0.040, 1.49)),
           (9, (-0.450, -0.10, 1.50)), (10, (-0.435, -0.42, 1.28)), (11, (-0.325, -0.60, 0.95)), (13, (-0.315, -0.625, 0.90)),
           (18, (-0.315, -0.615, 0.91)), (22, (-0.365, -0.50, 1.04)), (25.5, G0 + Vector((0.0, -0.03, 0.05))), (28, G0), (N + 1, G0)],
        a=[(1, a0), (3, a0 + Vector((-0.03, 0.05, 0))), (6, (-0.24, 0.48, 0.84)), (7.6, (-0.32, 0.68, 0.66)), (8.4, (-0.20, 0.52, 0.83)),
           (9.1, (0.05, -0.06, 0.99)), (10, (0.12, -0.84, 0.50)), (10.5, (0.20, -0.95, -0.20)), (11, (0.27, -0.78, -0.72)), (18, (0.27, -0.78, -0.72)),
           (21, (0.18, -0.90, -0.12)), (24, (0.03, -0.42, 0.90)), (26, a0 + Vector((0, -0.03, 0))), (28, a0), (N + 1, a0)],
        alt=[(1, 0.0), (11, 0.0), (12.3, 0.032), (14, 0.0), (15, 0.008), (16, 0.0), (N + 1, 0.0)],
        cy=[(8, -8.0), (11, 6.0), (18, 6.0), (27, 0.0)],
        mE=[(4, (0.19, -0.42, 1.12)), (8, (0.24, -0.56, 1.36)), (9, (0.27, -0.55, 1.33)), (11, (0.47, -0.36, 1.20)),
            (13.5, (0.54, -0.18, 1.20)), (18, (0.52, -0.19, 1.18)), (24, (0.33, -0.41, 1.08)), (30, MAO_E_G[0] + Vector((0.004, -0.012, -0.012))), (35, MAO_E_G[0])],
        mEy=[(4, (-0.45, -0.70, 0.50)), (8, (-0.05, -0.93, 0.36)), (11, (0.70, -0.40, -0.40)), (14, (0.78, 0.10, -0.45)), (18, (0.75, 0.05, -0.50)),
             (24, (-0.10, -0.80, 0.10)), (30, MAO_E_G[1])],
        mEx=[(4, (-0.40, 0.30, -0.80)), (8, (-0.10, -0.35, -0.93)), (11, (0.10, 0.40, -0.90)), (18, (0.10, 0.50, -0.85)), (24, (-0.45, 0.30, -0.80)),
             (30, MAO_E_G[2])],
        dE=[(4, (0.40, 0.3, 0, 0)), (8, (0.05, 0.9, 0, 0)), (11, (0.30, 0.8, 0.1, 0)), (18, (0.50, 0.3, 0.1, 0)), (28, (DEDOS_G, 0, 0, 0))],
        pE=[(8, (0.85, 0.30, -0.45)), (12, (0.55, 0.75, -0.35)), (18, (0.55, 0.75, -0.35)), (28, POLO_E_G)],
    )


def conjurar(ator, N=45):
    """cast: a mão esquerda paira sobre a runa do Livro (8-10), arranca a força dali e a traz ao
    peito com o corpo se fechando em volta dela (17-20, tremendo), e a solta no 22 (0,70 s) para a
    frente e para cima, com um passo curto, enquanto a ponteira bate no chão. Segura até 29; a
    mão desce pesada e volta ao rosário."""
    g = estado_guarda(ator)
    Q, G0, a0 = QUADRIL_G, Vector(g["G"]), Vector(g["a"])
    d = lambda x, y, z: tuple(Q + Vector((x, y, z)))
    E0, D0 = PE_G["Left"], PE_G["Right"]
    passo = (0.160, -0.255)
    return canais(
        ator, N,
        q=[(4, d(0.012, 0.004, -0.010)), (9, d(0.034, 0.010, -0.026)), (15, d(0.004, 0.030, -0.018)), (19, d(-0.008, 0.044, -0.022)),
           (20.5, d(-0.008, 0.042, -0.024)), (23, d(0.006, -0.066, -0.030)), (25.5, d(0.008, -0.080, -0.050)), (30, d(0.006, -0.074, -0.042)),
           (36, d(-0.006, -0.020, -0.010)), (40, d(-0.003, -0.004, -0.008)), (44, d(0, 0, 0))],
        qr=[(8, (1, -3, 5)), (16, (1, 0, -4)), (20, (2, 0, -7)), (23, (1, 0, 5)), (30, (1, 0, 5)), (38, (0, 0, 0))],
        Spine=[(4, (2, 2, 1)), (9, (4, 6, 3)), (15, (3, 0, -2)), (20, (6, -1, -4)), (22.5, (-2, -1, 5)), (25, (2, -1, 7)), (30, (1, -1, 6)),
               (38, (1, 0, 1)), (43, (0, 0, 0))],
        Spine1=[(5, (1, 2, 0)), (9.6, (3, 6, 3)), (16, (4, 0, -2)), (20.4, (6, -1, -4)), (23, (-4, -1, 5)), (26, (0, -1, 7)), (30.5, (0, -1, 6)),
                (39, (1.5, 0, 1)), (44, (0, 0, 0))],
        Spine2=[(10, (1, 2, 2)), (17, (3, 0, -1)), (20.8, (4, 0, -2)), (23.6, (-6, 0, 4)), (27, (-3, 0, 5)), (31, (-3, 0, 5)), (40, (0.8, 0, 0)), (44, (0, 0, 0))],
        Neck=[(9, (2, 2, 6)), (16, (3, 0, 0)), (20.5, (4, 0, 0)), (24, (-5, 0, -3)), (31, (-4, 0, -3)), (40, (1, 0, 0))],
        Head=[(5, (5, 0, 10)), (10, (9, 4, 16)), (16, (9, 0, 4)), (20.8, (12, 0, 2)), (24.4, (-10, 0, -5)), (31, (-8, 0, -5)), (39, (2, 0, 0)), (44, (0, 0, 0))],
        LeftShoulder=[(9, (0, 0, -5)), (16, (2, 0, 2)), (20, (3, 0, 6)), (23, (5, 0, -4)), (30, (4, 0, -3)), (38, (0, 0, 0))],
        E=[(20, E0), (21.6, (0.163, -0.180, 0.030, -8, 7)), (23.2, (*passo, 0.0, 0, 7)), (30.5, (*passo, 0.0, 0, 7)),
           (33.5, (0.166, -0.175, 0.030, 4, 8)), (36.5, E0)],
        D=[(20.5, D0), (24.5, (*D0[:3], 11, D0[4])), (30, (*D0[:3], 11, D0[4])), (35, D0)],
        modo=[(12, 0.0), (14, 1.0), (21.6, 1.0), (22.4, 0.0), (N + 1, 0.0)],
        G=[(12, G0), (16, G0 + Vector((0, 0.0, 0.050))), (20, G0 + Vector((0, 0.012, 0.085))), (22, G0 + Vector((0, -0.01, 0.0))),
           (25, G0 + Vector((0.0, -0.025, -0.012))), (30, G0 + Vector((0, -0.02, -0.01))), (37, G0)],
        cy=[(21, 0.0), (22.5, 6.0), (25, -3.0), (29, 0.0)],
        mE=[(4, (0.275, -0.360, 1.10)), (8, (0.415, -0.385, 1.115)), (10.5, (0.418, -0.378, 1.108)), (14, (0.345, -0.360, 1.12)), (18, (0.155, -0.335, 1.235)),
            (20.5, (0.145, -0.315, 1.225)), (22, (0.215, -0.555, 1.330)), (23.5, (0.255, -0.665, 1.400)), (30, (0.260, -0.650, 1.385)),
            (35, (0.275, -0.460, 1.130)), (40, (0.178, -0.350, 1.064)), (44, MAO_E_G[0])],
        mEy=[(4, (-0.1, -0.8, 0.0)), (8, (0.25, -0.60, -0.70)), (10.5, (0.25, -0.55, -0.75)), (14, (0.05, -0.95, 0.10)), (18, (-0.45, -0.80, 0.35)),
             (20.5, (-0.50, -0.75, 0.40)), (23, (0.10, -0.62, 0.78)), (30, (0.10, -0.66, 0.74)), (35, (-0.15, -0.88, -0.25)), (41, MAO_E_G[1])],
        mEx=[(4, (-0.6, 0.5, -0.5)), (8, (-0.72, 0.25, -0.60)), (10.5, (-0.72, 0.25, -0.60)), (14, (-0.20, 0.30, 0.90)), (18, (0.0, 0.45, 0.90)),
             (20.5, (0.0, 0.45, 0.90)), (23, (0.0, -0.78, -0.62)), (30, (0.0, -0.74, -0.66)), (35, (-0.35, 0.10, -0.92)), (41, MAO_E_G[2])],
        dE=[(5, (0.30, 0.5, 0, 0)), (8, (0.15, 0.7, 0, 0)), (11, (0.75, 0.2, 0.2, 0)), (18, (0.62, 0.2, 0.3, 0)), (20.8, (0.80, 0.1, 0.3, 0)),
            (22.6, (0.0, 1.0, 0.0, 0)), (30, (0.12, 0.8, 0, 0)), (36, (0.50, 0.2, 0, 0)), (42, (DEDOS_G, 0, 0, 0))],
        trem=[(14, 0.0), (18, 4.0), (21, 5.0), (22, 0.0)],
        pE=[(3, POLO_E_G), (7, (0.97, 0.10, 0.10)), (11, (0.97, 0.10, 0.10)), (16, (0.85, 0.15, -0.55)), (23, (0.75, 0.25, -0.65)), (30, (0.75, 0.25, -0.65)), (40, POLO_E_G)],
    )


def chamar(ator, N=90):
    """summon (assinatura): ergue o cajado e o bate UMA vez no chão com o corpo caindo sobre ele
    (13 = 0,40 s; a campainha toca), escuta de cabeça baixa, e chama os mortos: a mão esquerda
    estende-se rente ao chão, fecha-se em garra e puxa duas vezes para cima; a segunda custa
    mais, o corpo inteiro sobe junto e segura (62-68). Solta, cansado, e volta ao rosário."""
    g = estado_guarda(ator)
    Q, G0, a0 = QUADRIL_G, Vector(g["G"]), Vector(g["a"])
    d = lambda x, y, z: tuple(Q + Vector((x, y, z)))
    D0 = PE_G["Right"]
    HE = ator.HE0
    pE, yE, xE = Vector(HE.translation), tuple(HE.to_3x3().col[1]), tuple(HE.to_3x3().col[0])
    m = lambda x, y, z: tuple(pE + Vector((x, y, z)))
    return canais(
        ator, N,
        q=[(3, d(0, 0, -0.012)), (9, d(-0.018, 0.014, 0.012)), (11, d(-0.018, 0.012, 0.012)), (14, d(-0.024, -0.030, -0.052)), (18, d(-0.022, -0.026, -0.040)),
           (28, d(-0.014, -0.010, -0.018)), (38, d(0.012, -0.050, -0.058)), (42, d(0.014, -0.052, -0.062)), (48, d(0.0, -0.014, -0.012)), (54, d(0.010, -0.046, -0.050)),
           (62, d(-0.010, 0.022, 0.006)), (68, d(-0.010, 0.022, 0.004)), (75, d(-0.004, -0.004, -0.026)), (82, d(0, 0, -0.006)), (88, d(0, 0, 0))],
        qr=[(9, (-1, 0, -5)), (13, (4, 0, 2)), (20, (3, 0, 1)), (38, (4, 0, 7)), (48, (0, 0, 2)), (54, (4, 0, 7)), (62, (-2, 0, -2)), (68, (-2, 0, -2)), (78, (0, 0, 0))],
        Spine=[(4, (1, 0, 0)), (10, (-4, -1, -2)), (14, (7, 0, 1)), (18, (6, 0, 1)), (28, (3, 0, 0)), (38, (8, 2, 5)), (42, (8, 2, 5)), (48, (1, 0, 2)),
               (54, (7, 2, 5)), (62, (-3, 0, 0)), (68, (-3, 0, 0)), (76, (4, 0, 0)), (84, (1, 0, 0)), (89, (0, 0, 0))],
        Spine1=[(10.5, (-4, -1, -2)), (14.6, (6, 0, 1)), (19, (5, 0, 1)), (29, (3, 0, 0)), (39, (7, 2, 5)), (43, (7, 2, 5)), (49, (1, 0, 2)),
                (55, (6, 2, 5)), (63, (-4, 0, 0)), (69, (-4, 0, 0)), (77, (4, 0, 0)), (85, (1, 0, 0)), (89, (0, 0, 0))],
        Spine2=[(11, (-3, 0, 0)), (15, (3, 0, 0)), (20, (3, 0, 0)), (40, (4, 0, 3)), (50, (0, 0, 1)), (56, (3, 0, 3)), (64, (-4, 0, 0)), (69.5, (-4, 0, 0)), (78, (2, 0, 0)), (86, (0, 0, 0))],
        Neck=[(10, (-2, 0, 0)), (16, (5, 0, 0)), (26, (4, 0, 0)), (40, (-3, 0, 4)), (50, (-1, 0, 3)), (64, (-4, 0, 0)), (70, (-4, 0, 0)), (79, (4, 0, 0)), (87, (0, 0, 0))],
        Head=[(5, (3, 0, 0)), (11, (-6, 0, 0)), (15.5, (9, 0, 2)), (19, (6, 0, 2)), (27, (9, -5, 7)), (32, (7, -5, 7)), (41, (-10, 0, 8)), (50, (-3, 0, 5)), (57, (-9, 0, 7)),
              (64, (-14, 0, 2)), (70, (-13, 0, 2)), (80, (6, 0, 0)), (88, (0, 0, 0))],
        LeftShoulder=[(30, (0, 0, 0)), (39, (5, 0, 0)), (48, (3, 0, 5)), (54, (5, 0, 0)), (62, (2, 0, 9)), (68, (2, 0, 9)), (78, (0, 0, -2)), (85, (0, 0, 0))],
        D=[(57, D0), (62, (*D0[:3], 5, D0[4])), (68, (*D0[:3], 5, D0[4])), (75, D0)],
        modo=[(3, 0.0), (5, 1.0), (12.4, 1.0), (13, 0.0), (N + 1, 0.0)],
        G=[(3, G0), (9, G0 + Vector((0, -0.01, 0.115))), (11, G0 + Vector((0, -0.01, 0.120))), (13, G0 + Vector((0, -0.01, 0.0))), (18, G0 + Vector((0, -0.01, -0.01))),
           (54, G0 + Vector((0.01, -0.015, -0.01))), (62, G0 + Vector((0, 0.01, 0.0))), (80, G0)],
        a=[(3, a0), (10, (a0 + Vector((0, -0.05, 0))).normalized()), (13, a0)],
        cy=[(11, -4.0), (13, 9.0), (16, -4.0), (20, 1.5), (25, 0.0)],
        mE=[(9, (0.160, -0.332, 1.090)), (13.5, (0.158, -0.395, 0.978)), (18, (0.160, -0.392, 0.985)), (27, (0.195, -0.400, 1.050)), (33, (0.330, -0.460, 1.150)),
            (39, m(0.0, -0.02, -0.03)), (42, m(0, -0.02, -0.035)), (48, m(-0.02, 0.04, 0.09)), (50, m(-0.02, 0.04, 0.085)), (54.5, m(0.01, -0.025, -0.03)),
            (62, m(-0.05, 0.09, 0.22)), (68, m(-0.05, 0.09, 0.215)), (75, (0.300, -0.390, 1.030)), (82, (0.180, -0.350, 1.062)), (88, MAO_E_G[0])],
        mEy=[(27, (-0.45, -0.75, 0.30)), (33, (0.25, -0.90, 0.10)), (39, yE), (56, yE), (62, (0.30, -0.85, 0.38)), (68, (0.30, -0.85, 0.36)), (75, (-0.10, -0.75, -0.55)), (83, MAO_E_G[1])],
        mEx=[(27, (-0.45, 0.45, -0.70)), (33, (-0.20, 0.0, -0.98)), (39, xE), (68, xE), (75, (-0.50, 0.30, -0.75)), (83, MAO_E_G[2])],
        garra=[(30, 0.0), (39, 1.0), (68, 1.0), (75, 0.0)],
        dE=[(12, (DEDOS_G + 0.3, 0, 0, 0)), (24, (DEDOS_G, 0, 0, 0)), (33, (0.15, 0.7, 0, 0)), (40, (0.30, 0.2, 0, 0)), (47, (0.95, 0, 0, 0)), (54.5, (0.35, 0.2, 0, 0)), (61, (1.05, 0, 0, 0)),
            (68, (1.0, 0, 0, 0)), (74, (0.25, 0.4, 0, 0)), (84, (DEDOS_G, 0, 0, 0))],
        trem=[(42, 0.0), (47, 2.5), (54, 1.0), (61, 4.0), (68, 3.0), (72, 0.0)],
        pE=[(33, (0.80, 0.25, -0.55)), (62, (0.80, 0.30, -0.55)), (75, POLO_E_G)],
    )


def dano(ator, N=18):
    """hit: sem antecipação. Leva o golpe no peito no quadro 1; o tronco dobra e recua até o 4, a
    cabeça chicoteia atrasada, a mão esquerda se abre e volta fechada ao ventre, o pé direito dá um
    passo curto atrás e o cajado, que não sai do chão, o segura. Volta em 0,6 s."""
    g = estado_guarda(ator)
    Q, G0 = QUADRIL_G, Vector(g["G"])
    d = lambda x, y, z: tuple(Q + Vector((x, y, z)))
    D0 = PE_G["Right"]
    atras = (D0[0] - 0.015, D0[1] + 0.105, 0.0)
    return canais(
        ator, N,
        q=[(2, d(0.006, 0.040, -0.010)), (4, d(0.010, 0.088, -0.040)), (6, d(0.006, 0.080, -0.052)), (10, d(-0.004, 0.026, -0.018)), (14, d(-0.002, -0.004, -0.008)), (18, d(0, 0, 0))],
        qr=[(3, (-5, 0, 9)), (6, (3, 0, 7)), (11, (1, 0, 0)), (16, (0, 0, 0))],
        Spine=[(2.4, (-5, 2, 5)), (4, (4, 3, 8)), (6.5, (11, 2, 6)), (11, (4, 0, 0)), (17, (0, 0, 0))],
        Spine1=[(2.6, (-7, 2, 5)), (4.6, (4, 3, 7)), (7, (10, 2, 5)), (11.6, (4, 0, 0)), (17.5, (0, 0, 0))],
        Spine2=[(2.8, (-6, 1, 3)), (5, (4, 2, 4)), (7.6, (6, 1, 3)), (12, (2, 0, 0)), (17.5, (0, 0, 0))],
        Neck=[(3, (-9, 0, 4)), (5.4, (4, 0, 3)), (8, (7, 0, 0)), (13, (1, 0, 0)), (18, (0, 0, 0))],
        Head=[(2, (4, -2, 0)), (3.8, (-17, 9, -8)), (6.6, (10, 4, -4)), (9, (8, 0, 0)), (13.5, (-2, 0, 0)), (18, (0, 0, 0))],
        LeftShoulder=[(3, (0, 0, 10)), (7, (3, 0, 5)), (14, (0, 0, 0))],
        RightShoulder=[(3, (0, 0, 7)), (8, (0, 0, 3)), (14, (0, 0, 0))],
        D=[(1.5, D0), (2.8, (D0[0] - 0.008, D0[1] + 0.055, 0.028, 6, D0[4])), (4.2, (*atras, 0, D0[4])), (10, (*atras, 0, D0[4])), (12, (D0[0] - 0.008, D0[1] + 0.05, 0.026, 6, D0[4])), (14, D0)],
        G=[(3, G0 + Vector((0.0, 0.055, 0.0))), (6, G0 + Vector((0.01, 0.035, -0.02))), (13, G0)],
        mE=[(2.6, (0.300, -0.430, 1.140)), (4.4, (0.220, -0.395, 1.110)), (7, (0.160, -0.390, 1.015)), (10, (0.158, -0.360, 1.034)), (17, MAO_E_G[0])],
        mEy=[(2.6, (0.25, -0.85, 0.40)), (4.4, (-0.40, -0.75, 0.30)), (7, (-0.82, -0.42, 0.10)), (10, (-0.82, -0.46, 0.0)), (17, MAO_E_G[1])],
        mEx=[(3, (-0.30, 0.30, -0.80)), (7, MAO_E_G[2])],
        dE=[(2.5, (0.05, 1.0, 0, 0)), (7.5, (DEDOS_G + 0.2, 0, 0, 0)), (17, (DEDOS_G, 0, 0, 0))],
    )


def _perna_fk(ator, W, lado, plantar):
    """Rotação do pé a partir da canela (joelho no chão): plantar 0 = pé a 90° com a
    canela (dedos no chão, sola para trás); 65 = peito do pé deitado no chão."""
    esq = ator.esq
    canela = W[P + lado + "Leg"].to_3x3() @ esq.rot_rest(P + lado + "Leg").inverted()
    return canela @ rot_mundo(plantar, 0, 0)


def perna_no_chao(esq, Hq, lado, joelho, tornozelo):
    """(joelho, tornozelo) de quem está ajoelhado ou caído: o joelho fica a uma coxa da
    junta do quadril, na direção pedida e apoiado na altura joelho.z; idem a canela. As
    medidas dos ossos mandam, então a perna nunca estica nem fura o chão."""
    def passo(de, para, L):
        h = Vector((para.x - de.x, para.y - de.y, 0))
        h = h.normalized() if h.length > 1e-5 else Vector((0, -1, 0))
        s = max(-1.0, min(1.0, (de.z - para.z) / L))
        return de + h * (L * math.sqrt(1 - s * s)) - Vector((0, 0, s * L))
    coxa, canela, pe_ = (P + lado + n for n in ("UpLeg", "Leg", "Foot"))
    H = (Hq @ esq.rel[coxa]).translation
    J = passo(H, joelho, (esq.rest[canela].translation - esq.rest[coxa].translation).length * 0.9995)
    return J, passo(J, tornozelo, (esq.rest[pe_].translation - esq.rest[canela].translation).length * 0.9995)


class Pose3D:
    """Curvas por canal, cada uma com os seus tempos (é daí que vem a sobreposição)."""

    def __init__(self, **canais):
        self.c = {k: Curva(v) for k, v in canais.items()}

    def __call__(self, canal, q):
        v = self.c[canal](q)
        return Vector(v) if isinstance(v, tuple) else v


def morte(ator, N=100):
    """death: o cajado é o que o mantém de pé. Golpe no peito (1-4), crava o cajado e se
    segura (11-30), os joelhos cedem e ele desce pendurado na haste até ajoelhar (31-45),
    pausa de joelhos com a mão esquerda abrindo no vazio (46-64), o cajado escapa para a
    direita (64-76) e ele tomba para a frente e sobre o ombro esquerdo (68-83); o pano, o
    livro e a mão assentam depois (83-101). Nunca de costas e com as pernas sob a saia."""
    c0 = PE_G
    q0 = QUADRIL_G

    def pt(g, a):                          # ponteira no chão com a pega sobre o ponto g (x, y)
        a = Vector(a).normalized()
        return (g[0] - ator.Lg * a.x, g[1] - ator.Lg * a.y, 0.0)
    pD0 = tuple(ator.W_pose[P + "Spine2"].to_3x3() @ ator.polo_d_local)
    coxa = (ator.esq.rest[P + "LeftLeg"].translation - ator.esq.rest[P + "LeftUpLeg"].translation).length * 0.9995
    cv = Pose3D(
        # ---- quadril: posição e rotação (pitch à frente, tombo para a esquerda, giro)
        q=[(1, q0), (4, (0.0, 0.075, 0.925)), (8, (-0.01, 0.090, 0.905)), (13, (-0.025, 0.010, 0.905)),
           (17, (-0.03, -0.005, 0.918)), (24, (-0.025, 0.005, 0.928)), (30, (-0.02, 0.005, 0.916)),
           (36, (-0.03, -0.03, 0.77)), (41, (-0.03, -0.08, 0.565)), (44, (-0.02, -0.10, 0.52)), (74, (0.02, -0.10, 0.50)),
           (79, (0.05, -0.32, 0.36)), (83, (0.07, -0.42, 0.22)), (101, (0.075, -0.42, 0.22))],
        # de joelhos o quadril gira sobre os joelhos: `flex` é o ângulo coxa-pelve (pequeno, senão
        # a coxa sai pela frente da saia), e a posição sai dele. deJ = peso desse cálculo
        flex=[(41, 14), (44, 10), (47, 17), (52, 7), (62, 9), (68, 5), (74, 8), (79, 14), (84, 24)],
        deJ=[(40, 0.0), (45, 1.0), (77, 1.0), (84, 0.0)],
        qr=[(1, (0, 0, 0)), (4, (-7, 0, 5)), (8, (-2, 0, 6)), (13, (12, -3, -4)), (24, (9, -2, -3)), (30, (10, -2, -3)),
            (37, (6, 4, -6)), (44, (-9, 2, -3)), (47, (-4, 1, -2)), (52, (-9, 1, -2)), (62, (-7, 1, -2)),
            (68, (-10, 0, -3)), (74, (15, 4, 0)), (79, (50, 18, 5)), (83, (80, 46, 12)), (86, (79, 55, 13)),
            (91, (80, 59, 13)), (101, (80, 59, 13))],
        # ---- tronco (somado à curvatura da guarda)
        Spine=[(1, (0, 0, 0)), (4, (13, 0, 0)), (8, (10, 0, 0)), (14, (4, -3, 0)), (24, (-1, -3, 0)), (31, (2, -3, 0)),
               (39, (0, -3, 0)), (46, (14, 0, 0)), (51, (9, 0, 0)), (60, (12, 0, 0)), (68, (8, 0, 0)), (76, (9, 4, 0)),
               (83, (-7, 4, 4)), (87, (-4, 4, 6)), (91, (-5.6, 4, 5.6)), (101, (-5.6, 4, 5.6))],
        Spine1=[(1, (0, 0, 0)), (5, (15, 0, 0)), (9, (12, 0, 0)), (15, (4, -4, 0)), (25, (-3, -4, 0)), (32, (2, -4, 0)),
                (40, (-2, -4, 0)), (47, (17, -1, 0)), (52, (10, 0, 0)), (61, (14, 0, 0)), (69, (9, 0, 0)), (77, (10, 5, 0)),
                (84, (-3, 5, 4)), (88, (1, 5, 6)), (92, (-0.3, 5, 5.6)), (101, (-0.3, 5, 5.6))],
        Spine2=[(1, (0, 0, 0)), (5, (12, 0, 0)), (10, (9, 0, 0)), (16, (2, -4, 0)), (26, (-3, -4, 0)), (33, (2, -4, 0)),
                (41, (0, -4, 0)), (48, (13, -1, 0)), (53, (8, 0, 0)), (62, (11, 0, 0)), (70, (7, 0, 0)), (78, (9, 4, 0)),
                (85, (4, 4, 0)), (89, (8.5, 4, 0)), (93, (7.7, 4, 0)), (101, (7.7, 4, 0))],
        Neck=[(1, (0, 0, 0)), (3, (-6, 0, 0)), (7, (10, 0, 0)), (12, (12, 0, 0)), (20, (-4, 0, 0)), (28, (-6, 0, 0)),
              (36, (4, 0, 0)), (42, (-6, 0, 0)), (49, (14, 0, 0)), (54, (8, 0, 0)), (64, (12, 0, 0)), (72, (6, 0, 0)),
              (79, (-10, 0, -3)), (83, (-8, 0, -4)), (86, (6, 0, -10)), (89, (3, 0, -7)), (93, (5, 0, -8)), (101, (5, 0, -8))],
        Head=[(1, (0, 0, 0)), (3, (-8, 0, 0)), (7, (16, 0, 0)), (13, (18, 2, 0)), (21, (-6, 6, 0)), (28, (-8, 6, 0)),
              (37, (6, 4, 0)), (43, (-6, 2, 0)), (50, (30, 0, 0)), (55, (22, 0, 0)), (66, (27, 0, 0)), (73, (16, 0, 0)),
              (80, (-8, 8, -5)), (83, (-4, 12, -8)), (87, (12, 17, -16)), (90, (8, 16, -12)), (94, (10.7, 17.2, -13.8)), (101, (10.7, 17.2, -13.8))],
        LeftShoulder=[(1, (0, 0, 0)), (5, (6, 0, 0)), (14, (2, 0, 0)), (46, (0, 0, -4)), (62, (4, 0, 4)), (83, (0, 0, 14)), (101, (0, 0, 12))],
        RightShoulder=[(1, (0, 0, 0)), (6, (0, 0, 2)), (16, (4, 0, -6)), (30, (4, 0, -8)), (45, (4, 0, -16)), (62, (4, 0, -14)),
                       (78, (4, 0, -4)), (101, (4, 0, 0))],
        # ---- pés: em pé (x, y do chão, altura, pitch) e de joelhos (tornozelo, joelho, plantar)
        eE=[(1, (*c0["Left"][:2], 0, 0)), (4, (*c0["Left"][:2], 0, -5)), (8, (*c0["Left"][:2], 0, 0)), (31, (*c0["Left"][:2], 0, 0)), (40, (0.16, 0.0, 0.0, 45))],
        eD=[(1, (*c0["Right"][:2], 0, 0)), (4, (-0.167, 0.07, 0.03, 8)), (8, (-0.17, 0.15, 0, 0)), (30, (-0.17, 0.15, 0, 0)), (38, (-0.16, 0.16, 0, 45))],
        aE=[(31, (0.150, 0.215, 0.12)), (46, (0.150, 0.215, 0.078)), (72, (0.150, 0.215, 0.078)), (77, (0.17, 0.13, 0.078)), (81, (0.21, 0.07, 0.076)), (87, (0.25, 0.10, 0.075)), (101, (0.25, 0.10, 0.075))],
        aD=[(30, (-0.150, 0.265, 0.12)), (46, (-0.150, 0.265, 0.078)), (72, (-0.150, 0.265, 0.078)), (77, (-0.08, 0.15, 0.085)), (81, (0.02, 0.07, 0.095)), (88, (0.10, 0.03, 0.105)), (101, (0.10, 0.03, 0.105))],
        jE=[(31, (0.13, -0.215, 0.085)), (68, (0.13, -0.215, 0.085)), (84, (-0.10, -0.10, 0.09)), (101, (-0.10, -0.10, 0.09))],
        jD=[(30, (-0.13, -0.165, 0.085)), (68, (-0.13, -0.165, 0.085)), (86, (-0.32, -0.18, 0.115)), (101, (-0.32, -0.18, 0.115))],
        kE=[(31, 0.0), (43, 1.0)], kD=[(30, 0.0), (41, 1.0)],
        pl=[(30, 5.0), (40, 25.0), (47, 62.0), (72, 62.0), (86, 55.0), (101, 58.0)],
        # ---- cajado: ponta no chão, eixo (para cima) e giro em volta dele
        # planta longe e inclinado para ele: ajoelhado, a saia abre em roda e a ponteira fica fora dela;
        # na queda a ponteira escorrega por fora da barra
        T=[(1, ator.T0), (5, tuple(ator.T0)), (8, (-0.5, -0.50, 0.055)), (11, (-0.5, -0.78, 0.0)), (64, (-0.5, -0.78, 0.0)),
           (68, pt((-0.37, -0.45), (0.23, 0.10, 1.0))), (72, pt((-0.42, -0.60), (0.4, -0.2, 0.89))),
           (75, pt((-0.42, -0.76), (0.55, -0.58, 0.6))), (78, pt((-0.39, -0.95), (0.6, -0.8, 0.05))),
           (84, pt((-0.375, -1.00), (0.5, -0.866, 0.0))), (101, pt((-0.375, -1.00), (0.5, -0.866, 0.0)))],
        a=[(1, ator.a0), (5, (0.03, 0.09, 1.0)), (9, (0.05, 0.22, 1.0)), (13, (0.027, 0.272, 1.0)), (16, (0.034, 0.281, 1.0)),
           (30, (0.027, 0.272, 1.0)), (43, (0.143, 0.409, 1.0)), (47, (0.142, 0.398, 1.0)), (62, (0.142, 0.387, 1.0)), (68, (0.23, 0.10, 1.0)),
           (72, (0.4, -0.2, 0.89)), (75, (0.55, -0.58, 0.6)), (78, (0.6, -0.8, 0.05)), (84, (0.5, -0.866, 0.0)), (101, (0.5, -0.866, 0.0))],
        cy=[(1, 0.0), (64, 0.0), (78, 8.0), (101, 8.0)],
        quique=[(77.5, 0.0), (78.0, 0.0), (80, 0.05), (82, 0.0), (83.5, 0.014), (85, 0.0), (101, 0.0)],
        solta=[(64, 0.0), (74, 0.25), (84, 0.7), (101, 0.75)],
        # ---- mão esquerda
        mE=[(1, MAO_E_G[0]), (3, (0.21, -0.38, 1.03)), (7, (0.180, -0.20, 1.02)), (13, (0.170, -0.255, 0.99)), (24, (0.165, -0.245, 1.08)),
            (31, (0.165, -0.25, 1.03)), (41, (0.165, -0.275, 0.72)), (45, (0.170, -0.285, 0.60)), (50, (0.175, -0.285, 0.59)),
            (55, (0.20, -0.34, 0.68)), (61, (0.40, -0.34, 0.62)), (68, (0.42, -0.34, 0.60)), (75, (0.45, -0.62, 0.51)),
            (77.5, (0.46, -0.86, 0.32)), (81, (0.41, -1.00, 0.115)), (84, (0.38, -1.02, 0.095)), (88, (0.38, -1.025, 0.085)), (101, (0.38, -1.025, 0.085))],
        peito=[(3, 0.0), (7, 1.0), (50, 1.0), (55, 0.0)],
        mEy=[(1, MAO_E_G[1]), (7, (-0.80, -0.10, 0.55)), (50, (-0.80, -0.15, 0.50)), (56, (0.0, -0.90, 0.0)), (62, (0.55, -0.75, -0.25)),
             (68, (0.55, -0.75, -0.30)), (76, (0.35, -0.85, -0.35)), (84, (-0.40, -0.75, -0.45)), (90, (-0.45, -0.70, -0.56)), (101, (-0.45, -0.70, -0.56))],
        mEx=[(1, MAO_E_G[2]), (7, (-0.25, 0.95, 0.10)), (50, (-0.25, 0.95, 0.10)), (56, (-0.6, 0.2, 0.75)), (62, (-0.10, -0.25, 0.95)),
             (76, (-0.2, -0.2, 0.95)), (84, (0.2, -0.2, 0.95)), (101, (0.21, -0.19, 0.95))],
        pE=[(1, POLO_E_G), (7, (0.75, 0.1, -0.65)), (50, (0.75, 0.1, -0.65)), (62, (0.5, 0.5, -0.7)), (76, (0.9, 0.2, 0.2)), (84, (0.62, 0.75, 0.25)), (101, (0.62, 0.75, 0.25))],
        pD=[(1, pD0), (30, pD0), (37, (-0.80, 0.15, -0.55)), (64, (-0.80, 0.15, -0.55)), (75, (-0.70, 0.55, 0.0)),
            (84, (-0.45, 0.75, 0.25)), (101, (-0.45, 0.75, 0.25))],
        dE=[(1, (0.35, 0, 0, 0)), (3, (0.1, 1.0, 0, 0)), (7, (0.75, 0.2, 0.2, 0)), (50, (0.75, 0.2, 0.2, 0)), (60, (0.10, 0.7, 0, 0)),
            (68, (0.15, 0.6, 0, 0)), (80, (0.1, 0.7, 0, 0)), (86, (0.35, 0.3, 0.1, 0)), (101, (0.5, 0.2, 0.2, 0))],
        trem=[(1, 0.0), (15, 0.0), (22, 1.2), (30, 1.6), (36, 0.0), (101, 0.0)],
        # ---- assentar no chão pelo ponto mais baixo do tronco, com um quique pequeno
        chao=[(74, 0.0), (83, 1.0), (101, 1.0)],
        pulo=[(83, 0.0), (86, 0.016), (89, 0.0), (101, 0.0)],
    )
    braco = (ator.esq.rest[P + "RightHand"].translation - ator.esq.rest[P + "RightArm"].translation).length
    dedos_d = {k: tuple(v) for k, v in ator.POSE.items() if k.startswith(P + "RightHand") and k != P + "RightHand"}
    solido = ator.solido()
    out = []
    for q in range(1, N + 2):
        c = Quadro()
        tr = cv("trem", q)
        t1, t2 = tr * math.sin(q * 2.1), tr * math.sin(q * 1.3 + 1)
        fk = {k: cv(k, q) for k in FK_CANAIS}
        fk["Spine1"] = fk["Spine1"] + Vector((0.5 * t1, 0.4 * t2, 0))
        fk["Head"] = fk["Head"] + Vector((0.7 * t2, 0.5 * t1, 0))
        c.fk = _fk(GUARDA, fk)
        sol = cv("solta", q)
        for k, v in dedos_d.items():
            f = 1 - sol * (0.75 if "Thumb" not in k else 0.5)
            c.fk[k] = tuple(x * f for x in v)
        c.fk.update(dedos_esq(*cv("dE", q), q=q))
        c.terco = (terco_na_mao(cv.c["dE"](q)[0]), 0.0)
        pos, rot = cv("q", q) + Vector((0, 0, 0.0012 * t1)), rot_mundo(*cv("qr", q))
        ke, kd = cv("kE", q), cv("kD", q)
        pe_em = {"Left": pe(*cv.c["eE"](q)[:3], cv.c["eE"](q)[3], c0["Left"][4]),
                 "Right": pe(*cv.c["eD"](q)[:3], cv.c["eD"](q)[3], c0["Right"][4])}
        # cajado
        T, a = cv("T", q), cv("a", q).normalized()
        c.mao_d = ator.cajado_deitado(T, a, cv("cy", q), cv("quique", q))
        c.mao_e = mao_esq(cv("mE", q), cv("mEy", q), cv("mEx", q))
        c.polo_e, c.polo_d = cv("pE", q), cv("pD", q)
        w, pulo = cv("chao", q), cv("pulo", q)
        dj = cv("deJ", q)
        if dj > 0:                         # quadril a partir dos joelhos (ver `flex`)
            f = math.radians(cv("qr", q).x - cv("flex", q))
            meio = (cv("jE", q) + cv("jD", q)) / 2
            junta = Vector((pos.x, meio.y - coxa * math.sin(f), meio.z + coxa * math.cos(f)))
            rel = (ator.esq.rel[P + "LeftUpLeg"].translation + ator.esq.rel[P + "RightUpLeg"].translation) / 2
            pos = pos.lerp(junta - (rot @ ator.esq.rot_rest(P + "Hips")) @ rel, dj)
        sobe = {"Left": 0.0, "Right": 0.0}
        base = pos.copy()
        for _ in range(4):
            c.quadril = (pos, rot)
            Hq = (rot @ ator.esq.rot_rest(P + "Hips")).to_4x4()
            Hq.translation = pos
            for lado, k, a_, j_ in (("Left", ke, "aE", "jE"), ("Right", kd, "aD", "jD")):
                tz, Rp, Rd = pe_em[lado]
                Hj = (Hq @ ator.esq.rel[P + lado + "UpLeg"]).translation
                J1, A1 = perna_no_chao(ator.esq, Hq, lado, cv(j_, q), cv(a_, q))
                c.pes[lado] = (tz.lerp(A1, k) + Vector((0, 0, sobe[lado])), Rp, Rd)
                polo = (J1 - (A1 + Hj) / 2).normalized()
                c.polo_pe[lado] = (Rp @ Vector((0, -1, 0))).lerp(polo, k)
                c.pe_fk[lado] = (k, cv("pl", q))
            W = ator.esq.mundo(ator.resolver(c))
            baixo = float(solido.pontos(W)[:, 2].min()) - 0.006
            # o braço não estica: se a pega ficou longe do ombro, o cajado vem junto
            d = c.mao_d.translation - W[P + "RightArm"].translation
            falta = d.length - 0.985 * braco
            if falta > 0:
                T = T - Vector((d.x, d.y, 0)) * (falta / d.length * 1.3)
                c.mao_d = ator.cajado_deitado(T, a, cv("cy", q), cv("quique", q))
            np_ = cv("peito", q)
            if np_ > 0:                            # a mão pousa por cima da mozeta, não dentro dela
                alvo, p_ = c.mao_e.translation, ator.frente().pontos(W)
                perto = (abs(p_[:, 0] - alvo.x + 0.05) < 0.06) & (p_[:, 2] > alvo.z - 0.04) & (p_[:, 2] < alvo.z + 0.20)
                if perto.any():
                    y = min(cv("mE", q).y, float(p_[perto, 1].min()) - 0.072)
                    c.mao_e.translation = Vector((alvo.x, lerp(cv("mE", q).y, y, np_), alvo.z))
            for lado in LADOS:                     # o pé que dobra não fura o chão
                sobe[lado] += max(0.0, 0.002 - float(ator.sola(lado).pontos(W)[:, 2].min()))
            dz = -baixo if baixo < 0 else -baixo * w
            pos = pos + Vector((0, 0, dz))
        c.quadril = (pos + Vector((0, 0, pulo)), rot)
        out.append(c)
    return out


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

    sobe = Vector((0, -0.015, 0.035 if s < 0 else 0.0))      # o livro balança para a frente: a manga passa por cima
    mE = lambda ang, w: _rz(tuple(Vector(g["mE"]) + sobe * w), ang)
    r.chave(5, Head=(0, 22 * s, 0), Neck=(0, 6 * s, 0))
    r.chave(9, Head=(0, 30 * s, 0), Neck=(0, 8 * s, 0), Spine1=(0, 8 * s, 0), Spine2=(0, 9 * s, 0), qr=(0, 0, 10 * s))
    r.chave(12, **{pe1: pe_rot(pe1, 25 * s, 0.035)}, qr=(0, 0, 30 * s),
            T=tuple(Vector(_rz(g["T"], 25 * s)) + Vector((0, 0, 0.04))), G=_rz(g["G"], 28 * s), cy=28 * s,
            mE=mE(30 * s, 0.6), mEy=_rzv(g["mEy"], 30 * s), mEx=_rzv(g["mEx"], 30 * s), pE=_rzv(g["pE"], 30 * s),
            Spine1=(0, 6 * s, 0), Spine2=(0, 6 * s, 0), Head=(0, 24 * s, 0))
    r.chave(15, **{pe1: pe_rot(pe1, 50 * s)}, qr=(0, 0, 52 * s), T=_rz(g["T"], 50 * s), G=_rz(g["G"], 52 * s),
            cy=52 * s, mE=mE(52 * s, 1.0), mEy=_rzv(g["mEy"], 52 * s), mEx=_rzv(g["mEx"], 52 * s), pE=_rzv(g["pE"], 52 * s),
            Spine1=(0, 5 * s, 0), Spine2=(0, 5 * s, 0), Head=(0, 16 * s, 0), Neck=(0, 4 * s, 0))
    r.chave(18, **{pe2: pe_rot(pe2, 70 * s, 0.035)}, qr=(0, 0, 74 * s))
    r.chave(21, **{pe2: pe_rot(pe2, 90 * s)}, qr=(0, 0, 88 * s), T=_rz(g["T"], 90 * s), G=_rz(g["G"], 90 * s),
            cy=90 * s, mE=mE(90 * s, 1.0), mEy=_rzv(g["mEy"], 90 * s), mEx=_rzv(g["mEx"], 90 * s), pE=_rzv(g["pE"], 90 * s),
            Spine1=(0, 1 * s, 0), Spine2=(0, 1 * s, 0), Head=(0, 4 * s, 0), Neck=(0, 1 * s, 0))
    r.chave(24, **{pe1: pe_rot(pe1, 90 * s, 0.02)}, qr=(0, 0, 92 * s), Head=(0, -2 * s, 0), Neck=(0, 0, 0),
            Spine1=(0, -1 * s, 0), Spine2=(0, -1 * s, 0))
    r.chave(27, **{pe1: pe_rot(pe1, 90 * s)}, qr=(0, 0, 90 * s), Head=(0, 0, 0), Spine1=(0, 0, 0), Spine2=(0, 0, 0),
            mE=mE(90 * s, 0.0))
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
MOLAS_ACAO = {"death": {"sec_corrente": {"limite": 180, "colisores": None}, "sec_campainha": {"raio": 0.055, "limite": 100}}}
# ações em que a barra é simulada pelo PanoSaia (o resto usa a Mola por coluna)
# em pé, a forma de descanso JÁ é a lã assentada pelo peso: gravidade 0 (senão conta duas vezes e o cone
# murcha) e o alvo é esse cone, 60% a prumo. Ele só abre onde a perna empurra.
EM_PE = dict(gravidade=0.0, pendurar=0.6)
PANO_ACAO = {"death": dict(coxa=(0.90, 0.80), gravidade=Curva([(1, 0.0), (24, 0.0), (42, 15.0), (101, 15.0)]), forma=Curva([(1, 130.0), (28, 120.0), (44, 25.0), (66, 18.0), (80, 4.0), (101, 2.0)]),
                           arrasto=Curva([(1, 5.0), (70, 4.0), (101, 5.0)]), caido=79, maciez=dict(filtro=3),
                           folga=Curva([(1, 0.012), (66, 0.012), (73, 0.045), (82, 0.045), (92, 0.012), (101, 0.012)])),
             "walk-loop": dict(EM_PE, forma=lambda q: 70.0, arrasto=lambda q: 5.0, ar_vem=(0, 0.35, 0), folga=0.014, lado=0.75, lados=dict(E=12, D=12, FE=44, FD=44, TE=22, TD=22, T=24), alavanca=0.04,
                              maciez=dict(filtro=2, limite=0.14, estalo=0.14)),
             "run-loop": dict(EM_PE, coxa=(0.90, 0.80), forma=lambda q: 60.0, arrasto=lambda q: 5.0, ar_vem=(0, 1.2, 0), folga=0.014, alavanca=0.04,
                             maciez=dict(filtro=1, limite=0.22, estalo=0.22), dobra=(70.0, 65.0, 60.0), vmax=7.0, lado=0.75, lados=dict(E=18, D=18, TE=30, TD=30, T=34))}
LIVRO_MORTE = Curva([(1, 0.15), (30, 0.15), (44, 0.4), (66, 0.5), (80, 1.0), (101, 1.0)])
PANO_PADRAO = dict(EM_PE, forma=lambda q: 70.0, arrasto=lambda q: 5.0, folga=0.014, alavanca=0.04, lado=0.75,
                   lados=dict(E=12, D=12, FE=44, FD=44, TE=22, TD=22, T=30),
                   maciez=dict(filtro=2, limite=0.14, estalo=0.14))
ACOES = {
    "idle-loop": (idle, True, 0.0),
    "walk-loop": (andar, True, V_ANDAR),
    "run-loop": (correr, True, V_CORRER),
    "attack": (atacar, False, 0.0),
    "cast": (conjurar, False, 0.0),
    "summon": (chamar, False, 0.0),
    "hit": (dano, False, 0.0),
    "death": (morte, False, 0.0),
    "turn_l": (virar_e, False, 0.0),
    "turn_r": (virar_d, False, 0.0),
}


# ação -> (quadros para sair do idle, quadros para voltar a ele, giro final do corpo em graus)
COSTURA = {"attack": (5, 10, 0), "cast": (6, 12, 0), "summon": (8, 16, 0), "hit": (1, 7, 0), "death": (1, 0, 0),
           "turn_l": (6, 10, 90), "turn_r": (6, 10, -90)}


def costurar(ator, basis_q, idle_q, entra, sai, giro=0.0):
    """Emenda com o idle em TODOS os ossos (os sec_ também). Os primeiros quadros saem dos
    primeiros do idle e os últimos se fundem com os ÚLTIMOS do idle (que emendam no quadro 1
    dele). O peso chega a 1 com derivada zero: pose e velocidade do fim são as do idle."""
    n, m = len(basis_q), len(idle_q) - 1           # idle_q[m] == idle_q[0]
    I = Matrix.Identity(4)
    hips = P + "Hips"
    Rz = Matrix.Translation(Vector((0.001, -0.005, 0))) @ Matrix.Rotation(math.radians(giro), 4, "Z") \
        @ Matrix.Translation(Vector((-0.001, 0.005, 0)))
    H0 = ator.esq.rest[hips]
    girado = lambda M: H0.inverted() @ Rz @ H0 @ M

    def funde(b, alvo, w, gira):
        for o in set(b) | set(alvo):
            A_, B_ = b.get(o, I), alvo.get(o, I)
            if gira and o == hips:
                B_ = girado(B_)
            R = A_.to_quaternion().slerp(B_.to_quaternion(), w).to_matrix().to_4x4()
            R.translation = A_.translation.lerp(B_.translation, w)
            b[o] = R
    macio = lambda t: t * t * t * (t * (6 * t - 15) + 10)      # derivadas 1 e 2 nulas nas pontas
    for i in range(min(entra, n)):
        funde(basis_q[i], idle_q[i], 1 - macio(i / entra), False)
    for k in range(sai):
        funde(basis_q[n - 1 - k], idle_q[m - k], 1 - macio(k / sai), bool(giro))
    return basis_q


def medir_emenda(ator, basis_q, idle_q, giro=0.0):
    """Diferença máxima, por osso, entre o fim da ação e o quadro 1 do idle: posição (mm),
    rotação (graus) e as mesmas duas em velocidade (por quadro)."""
    esq = ator.esq
    c = Matrix.Translation(Vector((0.001, -0.005, 0)))
    Rz = c @ Matrix.Rotation(math.radians(-giro), 4, "Z") @ c.inverted()
    W = lambda b: {o: Rz @ M for o, M in esq.mundo(b).items()}
    f1, f0 = W(basis_q[-1]), W(basis_q[-2])
    i0, i1 = esq.mundo(idle_q[0]), esq.mundo(idle_q[1])
    ang = lambda A_, B_: math.degrees(2 * math.acos(min(1.0, abs(A_.to_quaternion().dot(B_.to_quaternion())))))
    pior = lambda f: max(((round(f(o), 3), o) for o in f1), key=lambda t: t[0])
    return {"pos_mm": pior(lambda o: (f1[o].translation - i0[o].translation).length * 1000),
            "rot_graus": pior(lambda o: ang(f1[o], i0[o])),
            "vel_mm_quadro": pior(lambda o: ((f1[o].translation - f0[o].translation) - (i1[o].translation - i0[o].translation)).length * 1000),
            "vel_graus_quadro": pior(lambda o: ang(f0[o].inverted() @ f1[o], i0[o].inverted() @ i1[o]))}


def idle_pronto(ator):
    """O idle já resolvido com pano e molas (uma vez por processo; VENANCIO_CACHE=<arquivo>
    guarda entre processos durante a iteração)."""
    if not hasattr(ator, "_idle"):
        import hashlib
        import os
        import pickle
        arq = os.environ.get("VENANCIO_CACHE")
        chave = None
        if arq:                                    # só na iteração: o texto do que decide o idle
            t = pathlib.Path(__file__).read_text(encoding="utf-8")
            corta = lambda a, b: t[t.index(a):t.index(b, t.index(a) + 5)]
            partes = [corta("\nclass PanoSaia", "\ndef livro_na_saia"), corta("\ndef livro_na_saia", "\nclass Quadro"),
                      corta("\nGUARDA = ", "\ndef _passo("), corta("\nEM_PE = ", "\nACOES = {")]
            chave = hashlib.sha1(("".join(partes) + bpy.data.filepath).encode()).hexdigest()
        if arq and os.path.exists(arq):
            k, d = pickle.load(open(arq, "rb"))
            if k == chave:
                ator._idle = [{o: Matrix(M) for o, M in b.items()} for b in d]
                return ator._idle
        ator._idle = resolver_acao(ator, "idle-loop")
        if arq:
            pickle.dump((chave, [{o: [list(r) for r in M] for o, M in b.items()} for b in ator._idle]), open(arq, "wb"))
    return ator._idle


PANO_ACAO["attack"] = dict(PANO_PADRAO, lados=dict(E=14, D=14, FE=62, FD=62, TE=22, TD=22, T=30), coxa=(0.90, 0.80))
PANO_ACAO["turn_l"] = PANO_ACAO["turn_r"] = dict(PANO_PADRAO, coxa=(0.90, 0.80))
PANO_ACAO["idle-loop"] = dict(PANO_PADRAO, voltas=2, passos=5)      # quase parado: basta
for _n in ACOES:
    PANO_ACAO.setdefault(_n, PANO_PADRAO)


RAIO_HASTE = 0.03          # raio da haste (18 mm, nós incluídos) + a folga do pano


def cajado_no_pano(ator, caido=None):
    """O cajado como obstáculo da saia. Em pé, o pano encosta por dentro; a partir do quadro
    `caido` ele está no chão e o pano pousa por cima."""
    import numpy as np

    def f(q, W):
        pt, _, tp = ator.cajado_pontas(W[P + "RightHand"])
        deitado = caido is not None and q >= caido
        return np.array(pt), np.array(tp), 0.028 if deitado else RAIO_HASTE, "cima" if deitado else "lado"
    return f


def resolver_acao(ator, nome):
    """Corpo (poses), pano da saia e molas de uma ação: lista de basis por quadro."""
    fn, ciclo, vel = ACOES[nome]
    quadros = fn(ator)
    basis_q = [ator.resolver(c) for c in quadros]
    antes = [(m, dict(vars(m))) for m in ator.molas]
    for prefixo, kw in MOLAS_ACAO.get(nome, {}).items():
        ajustar_molas(ator.molas, prefixo, **kw)
    vento = (lambda i, v=vel: Vector((0, 3.0 * v, 0))) if vel else None
    if ciclo:
        corpo = basis_q[:-1]
        pano = nome in PANO_ACAO
        if pano:
            saia_ = PanoSaia(ator.esq, bpy.data.objects["roupa"], bpy.data.objects.get("acessorios"))
            W_q = [ator.esq.mundo(b) for b in corpo]
            for b, s in zip(corpo, saia_.simular(W_q, ciclo=True, objeto=cajado_no_pano(ator), **PANO_ACAO[nome])):
                b.update(s)
        A.simular_molas(ator.esq, corpo, [m for m in ator.molas if not (pano and "sec_barra" in m.ossos[0])
                                          and "sec_rosario" not in m.ossos[0]], ciclo=True, vento=vento)
        terco_pendente(ator, corpo, True, vento=vento)
        if pano:
            livro_na_saia(ator.esq, corpo, segue=0.15)
        ultimo = dict(basis_q[-1])
        ultimo.update({k: v for k, v in corpo[0].items() if k.startswith("sec_")})
        basis_q = corpo + [ultimo]
    else:
        pano = nome in PANO_ACAO
        if pano:
            saia_ = PanoSaia(ator.esq, bpy.data.objects["roupa"], bpy.data.objects.get("acessorios"))
            W_q = [ator.esq.mundo(b) for b in basis_q]
            kw = dict(PANO_ACAO[nome])
            kw["objeto"] = cajado_no_pano(ator, kw.pop("caido", None))
            for b, s in zip(basis_q, saia_.simular(W_q, **kw)):
                b.update(s)
        A.simular_molas(ator.esq, basis_q, [m for m in ator.molas if not (pano and "sec_barra" in m.ossos[0])
                                            and "sec_rosario" not in m.ossos[0]], ciclo=False, vento=vento)
        terco_pendente(ator, basis_q, False, vento=vento)
        if pano:
            ac = Pele(ator.esq, [bpy.data.objects["acessorios"]], so=("livro_capa",))
            q_ = ac.co[ac.co[:, 2] > 0.60, :3]
            cantos = [Vector(q_[int((q_ @ ac.np.array((x, y, z))).argmax())])
                      for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
            livro_na_saia(ator.esq, basis_q, cantos=cantos, segue=LIVRO_MORTE if nome == "death" else 0.15)
    for m, d in antes:
        vars(m).update(d)
    return basis_q


def gerar_acoes(ator, nomes=None):
    acoes = []
    for nome, (fn, ciclo, vel) in ACOES.items():
        if nomes and nome not in nomes:
            continue
        basis_q = [dict(b) for b in idle_pronto(ator)] if nome == "idle-loop" else resolver_acao(ator, nome)
        if nome in COSTURA:
            entra, sai, giro = COSTURA[nome]
            costurar(ator, basis_q, idle_pronto(ator), entra, sai, giro)
            if sai:
                print(f"[emenda] {nome} -> idle-loop: {medir_emenda(ator, basis_q, idle_pronto(ator), giro)}")
        acoes.append(A.gravar_acao(ator.arm, nome, basis_q, ciclo))
        print(f"[animador] {nome}: {len(basis_q)} quadros ({(len(basis_q) - 1) / A.FPS:.2f} s)")
    return acoes




from mathutils.kdtree import KDTree  # noqa: E402


class ReguaMao:
    """A mão esquerda INTEIRA (vértices, polegar incluído) e o terço contra o pano do tronco:
    profundidade sob a peça (0 = nunca entra) e a menor folga, por quadro."""
    PANOS = ("mozeta", "escapulario_frente", "habito_tronco", "habito_saia", "cinto_couro", "cinto_corda", "ombreira_correias",
             "livro_capa")

    def __init__(self, esq, pele, faces):
        np = self.np = pele.np
        self.esq, self.pele = esq, pele
        Li = np.array(esq.rest[P + "LeftHand"].inverted())
        loc = pele.co @ Li.T
        self.mao = np.nonzero((pele.peca == "corpo") & (pele.co[:, 0] > 0.60) & (loc[:, 1] > 0.0))[0]
        w = np.where(pele.gi == esq.nomes.index("sec_rosario_1"), pele.gw, 0).sum(1)
        self.terco = np.nonzero((pele.peca == "rosario") & (w > 0.5))[0]
        self.manga = np.nonzero(pele.peca == "manga_esquerda")[0][::3]
        self.panos = {}
        for n in self.PANOS:
            # a manga (parte do tronco presa ao braço) não conta: a mão mora nela
            fs = [f for f in faces if pele.peca[f[0]] == n and abs(pele.co[f[0], 0]) < (0.24 if n.startswith("habito") else 9)]
            if not fs:
                continue
            self.panos[n] = fs

    def _um(self, p, ids, arvore, eixo):
        """Raio do eixo do tronco para fora, a partir de cada vértice: se ele encontra o pano, a
        mão está por baixo dele, àquela profundidade."""
        fundo, folga, n = 0.0, 9.0, 0
        for i in ids:
            o = Vector(p[i])
            perto = min((a + (b - a) * max(0.0, min(1.0, (o - a).dot(b - a) / (b - a).length_squared)) for a, b in eixo),
                        key=lambda c: (o - c).length)
            fora = (o - perto).normalized()
            _, _, _, d = arvore.ray_cast(o, fora, 0.20)
            if d is not None and d > 0.0005:
                fundo, n = max(fundo, d), n + 1
                continue
            _, _, _, d = arvore.find_nearest(o, 0.25)
            if d is not None:
                folga = min(folga, d)
        return fundo * 1000, n, folga * 1000

    def __call__(self, p, W):
        """{(quem, peça): (profundidade mm, vértices, folga mm)}"""
        out = {}
        nos = [Vector(W[P + b].translation) for b in ("Hips", "Spine1", "Spine2", "Neck")]
        eixo = list(zip(nos, nos[1:]))
        for n, fs in self.panos.items():
            t = BVHTree.FromPolygons(p.tolist(), fs)
            grupos = [("mao", self.mao), ("terco", self.terco)]
            if n.startswith(("cinto", "livro", "habito_saia", "escapulario")):
                grupos.append(("manga", self.manga))
            for quem, ids in grupos:
                out[quem, n] = self._um(p, ids, t, eixo)
        return out


def medir_mao(arm, esq, act, passo=1):
    """A régua da mão em todos os quadros: {"mao": {...}, "terco": {...}} com o pior quadro
    (`fundo_mm`: [mm, quadro, peça]), os quadros que entram no pano e a menor folga."""
    obs = [o for o in bpy.data.objects if o.type == "MESH" and o.parent == arm and o.name in ("corpo", "roupa", "acessorios", "armadura")]
    pele = Pele(esq, obs)
    faces, ini = [], 0
    for ob in obs:
        faces += [tuple(v + ini for v in f.vertices) for f in ob.data.polygons]
        ini += len(ob.data.vertices)
    regua = ReguaMao(esq, pele, faces)
    ad = arm.animation_data
    ad.action, ad.action_slot = act, act.slots[0]
    f0, f1 = (int(x) for x in act.frame_range)
    out = {q: {"fundo_mm": [0, 0, ""], "entra": {}, "folga_mm": [999, 0, ""]} for q in ("mao", "terco", "manga")}
    for q in range(f0, f1 + 1, passo):
        bpy.context.scene.frame_set(q)
        W = {pb.name: pb.matrix for pb in arm.pose.bones}
        for (quem, n), (fundo, _, folga) in regua(pele.pontos(W), W).items():
            o = out[quem]
            if fundo >= 0.5:
                o["entra"][q] = max(o["entra"].get(q, 0), round(fundo))
            if fundo > o["fundo_mm"][0]:
                o["fundo_mm"] = [round(fundo, 1), q, n]
            if folga < o["folga_mm"][0]:
                o["folga_mm"] = [round(folga), q, n]
    return out


GIRO_MAX = 1.5            # graus por quadro: acima disso, só gesto de propósito


def medir_haste(arm, esq, act, passo=1):
    """A haste do cajado contra a saia, na malha, e o giro dela de um quadro a outro.
    haste_saia_mm: quanto a haste entra. Em pé, do vértice até o pano, na horizontal, para longe do
    quadril; ajoelhado ou caído (o pano deitado), a distância do vértice ao pano que está por cima.
    cruza: pares de triângulos haste x saia por quadro. giro: ângulo do eixo entre quadros."""
    import numpy as np
    pele, ini = Pele(esq, [bpy.data.objects[n] for n in ("roupa", "cajado")]), 0
    faces = {"habito_saia": [], "cajado_haste": []}
    for n in ("roupa", "cajado"):
        for f in bpy.data.objects[n].data.polygons:
            peca = pele.peca[f.vertices[0] + ini]
            if peca in faces:
                faces[peca].append(tuple(v + ini for v in f.vertices))
        ini += len(bpy.data.objects[n].data.vertices)
    hv = np.nonzero(pele.peca == "cajado_haste")[0]
    y = pele.co[hv, 1]
    eixo = [hv[y < y.min() + 0.03], hv[y > y.max() - 0.03]]
    ad = arm.animation_data
    ad.action, ad.action_slot = act, act.slots[0]
    f0, f1 = (int(x) for x in act.frame_range)
    fundo, cruza, dirs = {}, {}, []
    for q in range(f0, f1 + 1, passo):
        bpy.context.scene.frame_set(q)
        W = {pb.name: pb.matrix.copy() for pb in arm.pose.bones}
        p = pele.pontos(W)
        dirs.append((q, Vector(p[eixo[1]].mean(0) - p[eixo[0]].mean(0)).normalized()))
        ts = BVHTree.FromPolygons(p.tolist(), faces["habito_saia"])
        n = len(ts.overlap(BVHTree.FromPolygons(p.tolist(), faces["cajado_haste"])))
        if n:
            cruza[q] = n
        H = W[P + "Hips"].translation
        m = 0.0
        for i in hv[::2] if n or H.z > 0.70 else []:     # caído, o pano por cima da haste é o certo
            o = Vector(p[i])
            if H.z > 0.70:
                f = Vector((o.x - H.x, o.y - H.y, 0))
                d = ts.ray_cast(o, f.normalized(), 0.30)[3] if f.length > 1e-4 else None
            else:
                d = ts.ray_cast(o, Vector((0, 0, 1)), 0.30)[3]
                d = min(d, ts.find_nearest(o)[3]) if d else None
            if d and d > 0.001:
                m = max(m, d)
        if m:
            fundo[q] = round(m * 1000)
    giro = {b[0]: round(math.degrees(a[1].angle(b[1])), 1) for a, b in zip(dirs, dirs[1:])}
    pior = lambda d: [max(d.values()), max(d, key=d.get)] if d else [0, 0]
    return {"haste_saia_mm": {"pior": pior(fundo), "quadros": fundo}, "cruza": {"pior": pior(cruza), "quadros": cruza},
            "giro_graus": {"pior": pior(giro), "acima": {q: g for q, g in giro.items() if g > GIRO_MAX}}}


def medir_acao(arm, esq, act, passo=1, vistas=True):
    """Mede uma ação quadro a quadro, na malha deformada: pernas e pés à vista (raios de 16
    câmeras: 45° e 15° de altura), forro ou cabeça furando o alto do capuz, o que passa do
    chão e a folga do cajado ao corpo."""
    import numpy as np
    obs = [o for o in bpy.data.objects if o.type == "MESH" and o.parent == arm and o.name != "almas"]
    pele = Pele(esq, obs)
    faces, ini = [], 0
    for ob in obs:
        assert len(ob.data.vertices) == sum(1 for v in ob.data.vertices if v.groups), ob.name
        for p in ob.data.polygons:
            faces.append(tuple(v + ini for v in p.vertices))
        ini += len(ob.data.vertices)
    peca = pele.peca
    sel = lambda *n: np.nonzero(np.isin(peca, n))[0]
    meia, pes_ = sel("meias"), sel("pes_panos")
    pele_perna = np.nonzero((peca == "corpo") & (pele.co[:, 2] < 0.85) & (abs(pele.co[:, 0]) < 0.3))[0]
    pele_pe = pele_perna[pele.co[pele_perna, 2] < 0.13]
    pele_perna = pele_perna[pele.co[pele_perna, 2] >= 0.13]
    alto = np.nonzero((np.isin(peca, ("capuz_forro", "corpo"))) & (pele.co[:, 2] > 1.70) & (pele.co[:, 1] > -0.06))[0]
    perna = np.concatenate([meia[pele.co[meia, 2] > 0.13], pele_perna])[::2]
    pe_ = np.concatenate([pes_[::4], pele_pe[::4]])
    tronco = np.nonzero(np.isin(peca, ("corpo", "habito_tronco", "capuz", "mozeta")) & (pele.co[:, 2] > 0.9)
                        & (pele.co[:, 0] > -0.30) & (pele.co[:, 0] < 0.30))[0]
    haste = sel("cajado_haste")
    capuz_v = sel("capuz")[::3]
    caj_v = np.nonzero([n_.startswith(("cajado", "campainha")) for n_ in peca])[0]
    cab_caj = caj_v[abs(pele.co[caj_v, 1] - np.median(pele.co[haste, 1])) > 0.62][::4] if len(haste) else caj_v[:0]
    cc = {}
    cams = [Vector((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)))
            for e in (math.radians(45), math.radians(15)) for a in (i * math.pi / 4 for i in range(8))]
    ad = arm.animation_data
    ad.action, ad.action_slot = act, act.slots[0]
    f0, f1 = (int(x) for x in act.frame_range)
    out = {"perna_vista_%": {}, "pe_visto_%": {}, "alto_do_capuz_furado": {}, "chao_mm": {}, "cajado_tronco_mm": {}, "fura_saia_mm": {},
           "cruza": {}}
    f_np = [np.array([f[:3] for f in faces]), np.array([peca[f[0]] for f in faces])]
    saia_f = [i for i in range(len(faces)) if f_np[1][i] == "habito_saia"]
    tri_s = [faces[i] for i in saia_f]
    c0 = np.array([pele.co[list(f), :3].mean(0) for f in tri_s])
    n0 = np.array([(Vector(pele.co[f[1], :3]) - Vector(pele.co[f[0], :3])).cross(Vector(pele.co[f[2], :3]) - Vector(pele.co[f[0], :3]))
                   for f in tri_s])
    fora = np.sign(n0[:, 0] * c0[:, 0] + n0[:, 1] * (c0[:, 1] - Y_EIXO_SAIA))
    alto_saia = float(pele.co[peca == "habito_saia", 2].max()) - 0.10
    leg_v = np.nonzero(np.isin(peca, ("meias", "corpo")) & (pele.co[:, 2] > 0.13) & (pele.co[:, 2] < alto_saia) & (abs(pele.co[:, 0]) < 0.3))[0]
    grupos_x = {n: [f for f in faces if peca[f[0]] == n] for n in
                ("livro_capa", "tinteiro_chifre", "cranio_cinto", "manga_esquerda", "habito_saia")}
    grupos_x["mao_e"] = [f for f in faces if peca[f[0]] == "corpo" and pele.co[f[0], 0] > 0.60]
    grupos_x["perna"] = [f for f in faces if peca[f[0]] in ("meias", "corpo") and pele.co[f[0], 2] < 0.9]
    pares = (("livro_capa", "manga_esquerda"), ("livro_capa", "mao_e"), ("livro_capa", "perna"), ("livro_capa", "habito_saia"),
             ("tinteiro_chifre", "habito_saia"), ("tinteiro_chifre", "perna"), ("cranio_cinto", "habito_saia"),
             ("manga_esquerda", "habito_saia"), ("mao_e", "habito_saia"))
    for q in range(f0, f1 + 1, passo):
        bpy.context.scene.frame_set(q)
        W = {pb.name: pb.matrix for pb in arm.pose.bones}
        p = pele.pontos(W)
        t = BVHTree.FromPolygons(p.tolist(), faces)

        def vista(ids):
            n = 0
            for i in ids:
                o = Vector(p[i])
                for d in cams:
                    if t.ray_cast(o + d * 0.004, d, 5.0)[0] is None:
                        n += 1
            return n / max(len(ids) * len(cams), 1) * 100
        v = round(vista(perna), 1) if vistas else 0
        if v:
            out["perna_vista_%"][q] = v
        out["pe_visto_%"][q] = round(vista(pe_), 1) if vistas else 0
        n = sum(1 for i in alto if any(t.ray_cast(Vector(p[i]) + d * 0.0005, d, 5.0)[0] is None for d in cams[:8]))
        if n:
            out["alto_do_capuz_furado"][q] = n
        for n_ in set(peca):
            z = float(p[peca == n_, 2].min())
            if z < -0.004:
                k_ = out["chao_mm"].setdefault(str(n_), [0, 0, 0])
                k_[2] += 1
                if z * 1000 < k_[0]:
                    k_[:2] = [round(z * 1000), q]
        ts = BVHTree.FromPolygons(p.tolist(), tri_s)
        ruim = [0.0, 0]
        for i in leg_v:
            o = Vector(p[i])
            loc, nn, k_, _d = ts.find_nearest(o, 0.10)
            if loc is None:
                continue
            f_ = tri_s[k_]
            a_ = Vector(p[f_[0]])
            nn = (Vector(p[f_[1]]) - a_).cross(Vector(p[f_[2]]) - a_).normalized() * float(fora[k_])
            e = (o - loc).dot(nn)
            if e > 0.002 and _d < e * 1.3:
                ruim = [max(ruim[0], e), ruim[1] + 1]
        if ruim[1]:
            out["fura_saia_mm"][q] = [round(ruim[0] * 1000), ruim[1]]
        tx = {n: BVHTree.FromPolygons(p.tolist(), g) for n, g in grupos_x.items() if g}
        for a_, b_ in pares:
            if a_ in tx and b_ in tx:
                out["cruza"].setdefault(f"{a_}/{b_}", []).append(len(tx[a_].overlap(tx[b_])))
        if len(cab_caj) and len(capuz_v):
            t_ = KDTree(len(capuz_v))
            for i, j in enumerate(capuz_v):
                t_.insert(p[j], i)
            t_.balance()
            cc[q] = round(min(t_.find(p[i])[2] for i in cab_caj) * 1000)
        if len(haste):
            h = p[haste]
            c_ = pele.co[haste]
            a_, b_ = h[np.argmin(c_[:, 1])], h[np.argmax(c_[:, 1])]
            ab = b_ - a_
            r = p[tronco] - a_
            k = np.clip(r @ ab / (ab @ ab), 0, 1)
            out["cajado_tronco_mm"][q] = round(float(np.linalg.norm(r - k[:, None] * ab, axis=1).min()) * 1000)
    ad.action = None
    out["cruza"] = {k: [min(v), max(v)] for k, v in out["cruza"].items() if max(v)}
    out["cabeca_capuz_mm"] = {"min": min(cc.values()), "quadro": min(cc, key=cc.get)} if cc else None
    c = out["cajado_tronco_mm"]
    out["cajado_tronco_mm"] = {"min": min(c.values()), "quadro": min(c, key=c.get)} if c else None
    pv = out["pe_visto_%"]
    out["pe_visto_%"] = {"max": max(pv.values()), "quadro": max(pv, key=pv.get), "fim": list(pv.values())[-1]}
    out["mao_e_no_pano"] = medir_mao(arm, esq, act, passo)
    out["haste"] = medir_haste(arm, esq, act, passo)
    return out


def pose_apresentacao():
    """A POSE do modelo.py (design.json + AJUSTE_PEGA + AJUSTE_POLEGAR), sem rodar o build."""
    import ast
    pose = {k: list(v) for k, v in json.loads((AQUI / "design.json").read_text(encoding="utf-8"))["pose_apresentacao"].items()}
    aj = {n.targets[0].id: ast.literal_eval(n.value)
          for n in ast.parse((AQUI / "modelo.py").read_text(encoding="utf-8")).body
          if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("AJUSTE_PEGA", "AJUSTE_POLEGAR")}
    for dedo, deltas in aj["AJUSTE_PEGA"].items():
        for k, dz in enumerate(deltas, 1):
            pose[P + f"RightHand{dedo}{k}"][2] += dz
    for f, deltas in aj["AJUSTE_POLEGAR"].items():
        alvo = pose.setdefault(P + f"RightHand{f}", [0, 0, 0])
        for i, d in enumerate(deltas):
            alvo[i] += d
    return pose


def montar_ator(arm, POSE):
    """Esqueleto, molas e Ator para uma cena que já tem os sec_ e os pesos."""
    esq = A.Esqueleto(arm)
    molas = montar_molas(esq, bpy.data.objects["roupa"])
    A.pendentes(esq, basis_de_pose(POSE), molas)
    return Ator(arm, esq, molas, POSE), molas


def aplicar(arm, POSE: dict, TESTE: dict, nomes=None, ancoras: dict | None = None, antes_das_acoes=None):
    """Cria os sec_, pesa, grava as ações e devolve (pose, pose_teste) com os sec_
    assentados, para o preview e o rig_teste. `ancoras` (props.SEC): pontos de giro dos
    pendentes calculados no build, com os nomes das constantes da seção 1. `antes_das_acoes`:
    função chamada com os pesos dos sec_ prontos e antes de gerar as ações (os pesos finais dos
    acessórios: o livro lê deles quanto segue o pano)."""
    globals().update(ancoras or {})
    bpy.context.scene.render.fps = A.FPS
    bpy.context.scene.render.fps_base = 1.0
    roupa, cajado, acessorios = (bpy.data.objects[n] for n in ("roupa", "cajado", "acessorios"))
    criar_ossos(arm, roupa)
    pesar(arm, roupa, cajado, acessorios)
    if antes_das_acoes:
        antes_das_acoes()
    ator, molas = montar_ator(arm, POSE)
    esq = ator.esq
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
