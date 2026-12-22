"""
Pano solto simulado (Cloth do Blender, CPU) para o estúdio.

Método (estudio/guias/metodo-estudio.md §2 e tecnicas-referencia.md §1): o pano
nasce numa grade/tubo de 2–4 cm, preso nas fileiras de cima (pinning), cai por
gravidade colidindo com o corpo e com as camadas de baixo, assenta parado e o
quadro final é aplicado. Depois a grade densa é REAMOSTRADA numa malha leve de
jogo (barra limpa ou recortada, cortes reais em V), os pontos que passaram para
o lado errado são projetados para fora, e a folha ganha espessura (Solidify com
o avesso noutro material e parede na barra).

O resultado é DADO (.npz): o build do personagem (modelo.py) só lê. A simulação
fica num script offline do personagem (ex.: personagens/<slug>/simular_pano.py),
que grava `pano/<peça>.npz` e uma `receita.json` com os parâmetros e o hash das
entradas (ver hash_geometria / hash_arquivos).

Partes:
- TuboPano: grade paramétrica (t = linha, de cima para baixo; s = volta 0..1),
  com cortes pré-abertos (coluna duplicada abaixo de t_topo).
- malha_leve: reamostra a grade simulada numa malha leve, com barra t_corte(s) e
  cortes em V; guarda (s, t) de cada vértice (atributo `pano_st`).
- configurar_pano / colisor / simular / assentar / movimento_final.
- empurrar_fora (projeção para fora), embolo, penetracao, perna_fora.
- espessura (Solidify com avesso e parede) e o atributo de face `pano_folha`
  (0 = folha de fora, 1 = folha de dentro/avesso, 2 = parede da borda).
- gravar / ler (.npz).
"""
from __future__ import annotations

import bisect
import hashlib
import json
import math
import pathlib
import time

import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

FOLHA_FORA, FOLHA_DENTRO, FOLHA_PAREDE = 0, 1, 2


# --------------------------------------------------------------------------
# Malhas e árvores
# --------------------------------------------------------------------------

def malha(nome, verts, faces, mats=None, suave=True):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in (mats or []):
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = suave
    return ob


def _bm_avaliado(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.transform(ev.matrix_world)
    ev.to_mesh_clear()
    return bm


def arvore(*objs, faces=None, so_fora=True):
    """BVH (mundo, malha avaliada) de um ou mais objetos. `faces`: filtro opcional
    f(objeto, face_bmesh) -> bool. Peças de pano com espessura (atributo
    `pano_folha`) entram só com a folha de fora (`so_fora`): a de dentro tem a
    normal para dentro e inverteria o sinal das distâncias."""
    bm = bmesh.new()
    for o in objs:
        b = _bm_avaliado(o)
        lay = b.faces.layers.int.get("pano_folha")
        if so_fora and lay is not None:
            bmesh.ops.delete(b, geom=[f for f in b.faces if f[lay] != FOLHA_FORA], context="FACES")
        if faces is not None:
            fora = [f for f in b.faces if not faces(o, f)]
            bmesh.ops.delete(b, geom=fora, context="FACES")
        me = bpy.data.meshes.new("_t")
        b.to_mesh(me)
        b.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    bm.normal_update()
    t = BVHTree.FromBMesh(bm)
    bm.free()
    return t


def coords(ob, avaliado=True):
    """Coordenadas dos vértices (mundo) como array (n, 3)."""
    if avaliado:
        dg = bpy.context.evaluated_depsgraph_get()
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        mw = np.array(ev.matrix_world)
        ev.to_mesh_clear()
    else:
        co = np.empty(len(ob.data.vertices) * 3)
        ob.data.vertices.foreach_get("co", co)
        mw = np.array(ob.matrix_world)
    co = co.reshape(-1, 3)
    return co @ mw[:3, :3].T + mw[:3, 3]


def aplicar_mod(ob, mod):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def suave(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# --------------------------------------------------------------------------
# Simulação
# --------------------------------------------------------------------------

def colisor(ob, fora=0.012, dentro=0.02, atrito=5.0, amort=0.6):
    """Liga `ob` como colisor do pano (folga = thickness_outer)."""
    mod = ob.modifiers.get("colisao") or ob.modifiers.new("colisao", "COLLISION")
    c = ob.collision
    c.thickness_outer = fora
    c.thickness_inner = dentro
    c.cloth_friction = atrito
    c.damping = amort
    c.use_culling = False
    return mod


def tirar_colisor(ob):
    for m in [m for m in ob.modifiers if m.type == "COLLISION"]:
        ob.modifiers.remove(m)


def configurar_pano(ob, pin="pin", massa=0.4, tensao=40, compressao=40, cisalh=20, flexao=10.0,
                    amort_flex=2.0, ar=5.0, qualidade=8, dist_col=0.005, auto=False, dist_auto=0.005,
                    fim=120, rigidez_pin=1.0, passos_col=4, gravidade=None, freio=True):
    """Modificador Cloth com os números do guia: estrutural alta, cisalhamento
    médio, dobra ALTA (lã dobra largo e não amassa), amortecimento alto."""
    cl = ob.modifiers.new("pano", "CLOTH")
    s = cl.settings
    s.quality = qualidade
    s.mass = massa
    s.tension_stiffness = tensao
    s.compression_stiffness = compressao
    s.shear_stiffness = cisalh
    s.bending_stiffness = flexao
    s.bending_damping = amort_flex
    s.air_damping = ar
    s.bending_model = "ANGULAR"
    if pin:
        s.vertex_group_mass = pin
        s.pin_stiffness = rigidez_pin
    if gravidade is not None:
        s.effector_weights.gravity = gravidade
    cs = cl.collision_settings
    cs.collision_quality = passos_col
    cs.distance_min = dist_col
    cs.use_self_collision = auto
    cs.self_distance_min = dist_auto
    cs.self_friction = 5
    cl.point_cache.frame_start = 1
    cl.point_cache.frame_end = fim
    if freio:     # assentar: o ar engrossa no último terço (o pano para de balançar, a forma fica)
        q0, q1 = int(fim * 0.62), int(fim * 0.85)
        s.air_damping = ar
        s.keyframe_insert("air_damping", frame=q0)
        s.air_damping = max(ar, 10.0) * 6
        s.keyframe_insert("air_damping", frame=q1)
    return cl


def simular(fim, log=None, cada=40):
    """Avança a cena do quadro 1 ao `fim` (o Cloth assenta). Devolve segundos."""
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, fim
    t0 = time.time()
    for q in range(1, fim + 1):
        sc.frame_set(q)
        if log and cada and q % cada == 0:
            log(f"quadro {q}/{fim}  {time.time() - t0:.1f}s")
    return time.time() - t0


def movimento_final(ob, fim):
    """Maior deslocamento (mm) de um vértice entre os quadros fim-1 e fim."""
    sc = bpy.context.scene
    sc.frame_set(fim - 1)
    b = coords(ob)
    sc.frame_set(fim)
    a = coords(ob)
    d = np.linalg.norm(a - b, axis=1)
    return float(d.max() * 1000)


def assentar(ob):
    """Grava o quadro atual da simulação na malha e tira os modificadores."""
    co = coords(ob)
    inv = np.array(ob.matrix_world.inverted())
    co_l = co @ inv[:3, :3].T + inv[:3, 3]
    for mod in list(ob.modifiers):
        ob.modifiers.remove(mod)
    ob.data.vertices.foreach_set("co", co_l.ravel())
    ob.data.update()
    return co


# --------------------------------------------------------------------------
# Tubo paramétrico, cortes e reamostragem
# --------------------------------------------------------------------------

class TuboPano:
    """Grade densa NR x NC: t = linha (0 em cima, 1 na barra), s = volta (0..1).
    pos0(t, s, lado) -> Vector dá a posição inicial. `rasgos` = [(s0, t_topo)]:
    abaixo de t_topo a coluna s0 vira duas (lado -1 e +1), um corte real que a
    simulação já abre. `fechado=False` faz uma faixa aberta (s de 0 a 1, sem
    emenda), para painéis."""

    def __init__(self, nome, NR, NC, pos0, rasgos=(), fechado=True):
        self.nome, self.NR, self.NC, self.fechado = nome, NR, NC, fechado
        self.ts = np.linspace(0, 1, NR)
        if fechado:
            slots = [(k / NC, 0, k) for k in range(NC)]
        else:
            slots = [(k / (NC - 1), 0, k) for k in range(NC)]
        self.rasgos = []
        for s0, t_topo in rasgos:
            k0 = round(s0 * (NC if fechado else NC - 1)) % NC
            s0 = k0 / (NC if fechado else NC - 1)
            self.rasgos.append((s0, t_topo))
            slots = [x for x in slots if x[2] != k0]
            slots += [(s0, -1, k0), (s0, 1, k0)]
        slots.sort(key=lambda x: (x[0], x[1]))
        self.slots = slots
        self.s_slots = [x[0] for x in slots]
        NS = len(slots)
        idx = np.zeros((NR, NS), dtype=int)
        verts = []
        topo = {s0: tt for s0, tt in self.rasgos}
        for r, t in enumerate(self.ts):
            for j, (s, lado, k) in enumerate(slots):
                if lado == 1 and t <= topo[s] + 1e-9:
                    idx[r, j] = idx[r, j - 1]          # acima do corte: mesmo vértice
                    continue
                idx[r, j] = len(verts)
                verts.append(pos0(t, s, lado))
        faces = []
        for r in range(NR - 1):
            for j in range(NS if fechado else NS - 1):
                j2 = (j + 1) % NS
                if slots[j][0] == slots[j2][0]:          # par do corte: sem face
                    continue
                f = (idx[r, j], idx[r, j2], idx[r + 1, j2], idx[r + 1, j])
                if len(set(f)) == 4:
                    faces.append(f)
        self.idx = idx
        self.ob = malha(nome + "_denso", verts, faces)
        self.D = None

    def grupo(self, nome, peso_t):
        """Grupo de vértices por linha (ex.: pinning das fileiras de cima)."""
        g = self.ob.vertex_groups.get(nome) or self.ob.vertex_groups.new(name=nome)
        for r, t in enumerate(self.ts):
            w = peso_t(t)
            if w > 0:
                g.add(sorted(set(self.idx[r].tolist())), float(w), "REPLACE")
        return g

    def grupo_st(self, nome, peso_st):
        """Grupo por (t, s) de cada vértice."""
        g = self.ob.vertex_groups.get(nome) or self.ob.vertex_groups.new(name=nome)
        for r, t in enumerate(self.ts):
            for j, (s, _l, _k) in enumerate(self.slots):
                w = peso_st(t, s)
                if w > 0:
                    g.add([int(self.idx[r, j])], float(w), "REPLACE")
        return g

    def capturar(self):
        """Posições assentadas (mundo) na grade (NR, NS, 3)."""
        co = coords(self.ob)
        self.D = co[self.idx]
        return self.D

    def carregar(self, D):
        self.D = np.asarray(D)
        co = np.zeros((len(self.ob.data.vertices), 3))
        for r in range(self.NR):
            for j in range(len(self.slots)):
                co[self.idx[r, j]] = self.D[r, j]
        self.ob.data.vertices.foreach_set("co", co.ravel())
        self.ob.data.update()

    def amostra(self, t, s, lado=0):
        """Ponto assentado em (t, s), bilinear na grade; `lado` escolhe a borda do corte."""
        S = self.s_slots
        NS = len(S)
        if self.fechado:
            s = s % 1.0
        else:
            s = min(1.0, max(0.0, s))
        if lado < 0:
            j = bisect.bisect_left(S, s) - 1
        else:
            j = bisect.bisect_right(S, s) - 1
        if self.fechado:
            j %= NS
            j2 = (j + 1) % NS
        else:
            j = min(max(j, 0), NS - 2)
            j2 = j + 1
        sa, sb = S[j], S[j2]
        if sb <= sa and self.fechado:
            sb += 1.0
        ss = s if (s >= sa or not self.fechado) else s + 1.0
        u = 0.0 if sb - sa < 1e-12 else min(1.0, max(0.0, (ss - sa) / (sb - sa)))
        r = min(int(t * (self.NR - 1)), self.NR - 2)
        v = t * (self.NR - 1) - r
        D = self.D
        p = ((1 - u) * (1 - v) * D[r, j] + u * (1 - v) * D[r, j2]
             + (1 - u) * v * D[r + 1, j] + u * v * D[r + 1, j2])
        return Vector(p)

    def comprimento(self):
        """Comprimento mediano (m) de uma coluna, do topo à barra."""
        return float(np.median(np.linalg.norm(np.diff(self.D, axis=0), axis=2).sum(0)))


def abertura(rnd, t_topo, meia_max_s, n=12):
    """g(t) do corte (em s): 0 no topo, cresce até meia_max_s na barra, com borda
    irregular (corte de verdade, nunca dente de serra uniforme)."""
    ru = [rnd.uniform(0.55, 1.35) for _ in range(n + 1)]

    def g(t):
        if t <= t_topo:
            return 0.0
        u = (t - t_topo) / (1 - t_topo)
        k = min(int(u * n), n - 1)
        f = u * n - k
        j = ru[k] * (1 - f) + ru[k + 1] * f
        return meia_max_s * (u ** 0.9) * j
    return g


def linhas_com_borda(n, comp, bordas=(0.016, 0.009, 0.004), inicio=False, fim=True, margem=0.006):
    """Linhas relativas u em [0, 1] para malha_leve: n uniformes no miolo e, em cada
    ponta pedida, linhas às distâncias `bordas` (m) da borda (comp = m por unidade
    de u). São as linhas que o debrum e o sulco de pesponto precisam."""
    db = sorted(bordas)
    m0 = (db[-1] + margem) / comp if inicio else 0.0
    m1 = 1.0 - (db[-1] + margem) / comp if fim else 1.0
    us = list(np.linspace(m0, m1, n))
    if inicio:
        us = [0.0] + [d / comp for d in db] + us
    if fim:
        us = us + [1.0 - d / comp for d in reversed(db)] + [1.0]
    return sorted(set(round(u, 6) for u in us))


def malha_leve(tp, nome, s_cols, u_linhas, t_fim=None, t_ini=None, rasgos_g=None, mats=None, cortes=()):
    """Reamostra o TuboPano assentado numa malha leve.
    s_cols: valores de s das colunas (fechado: em [0, 1)). u_linhas: linhas relativas
    (0..1), levadas a t = t_ini(s) + u (t_fim(s) - t_ini(s)) em cada coluna (barra
    recortada, quinas arredondadas). Nos cortes (tp.rasgos) a coluna vira duas;
    rasgos_g = {s0: (gE(t), gD(t))} abre o V. Grava os atributos de ponto
    `pano_st` (s, t) e `pano_m` (metros ao longo da linha e da coluna) e usa
    `pano_m` como UV0 (UV em metros). `cortes` = [(s0, t_topo)] abertos só aqui,
    na malha final (a simulação correu sem eles: as abas não caem para dentro)."""
    rasgos = list(tp.rasgos) + [tuple(c) for c in cortes]
    t_fim = t_fim or (lambda s: 1.0)
    t_ini = t_ini or (lambda s: 0.0)
    rasgos_g = rasgos_g or {}
    cols = [(float(s), 0) for s in s_cols]
    for s0, _ in rasgos:
        cols = [c for c in cols if abs(c[0] - s0) > 1e-6]
        cols += [(s0, -1), (s0, 1)]
    cols.sort()
    NS, NR = len(cols), len(u_linhas)
    topo = {s0: tt for s0, tt in rasgos}
    passo = [abs(cols[(j + 1) % NS][0] - cols[j][0]) for j in range(NS)]
    W = 1.6 * float(np.median([p for p in passo if p > 1e-9]))
    verts, st, idx = [], [], np.zeros((NR, NS), dtype=int)
    for r, u in enumerate(u_linhas):
        for j, (s, lado) in enumerate(cols):
            t = t_ini(s) + u * (t_fim(s) - t_ini(s))
            if lado == 1 and t <= topo[s] + 1e-9:
                idx[r, j] = idx[r, j - 1]
                continue
            s_w = s
            for s0, tt in rasgos:
                if t <= tt or s0 not in rasgos_g:
                    continue
                gE, gD = rasgos_g[s0]
                d = ((s - s0 + 0.5) % 1.0) - 0.5 if tp.fechado else s - s0
                if lado != 0 and abs(s - s0) < 1e-9:
                    s_w = s0 + (gD(t) if lado > 0 else -gE(t))
                elif 0 < abs(d) < W:
                    g = gD(t) if d > 0 else gE(t)
                    s_w = s + math.copysign(g, d) * (1 - abs(d) / W)
            idx[r, j] = len(verts)
            lado_w = lado if lado != 0 else (1 if s_w >= s else -1)
            verts.append(tp.amostra(t, s_w, lado_w))
            st.append((s_w % 1.0 if tp.fechado else s_w, t))
    faces = []
    for r in range(NR - 1):
        for j in range(NS if tp.fechado else NS - 1):
            j2 = (j + 1) % NS
            if cols[j][0] == cols[j2][0]:
                continue
            f = (idx[r, j], idx[r + 1, j], idx[r + 1, j2], idx[r, j2])
            if len(set(f)) == 4:
                faces.append(f)
            elif len(set(f)) == 3:
                faces.append(tuple(dict.fromkeys(f)))
    # metros: ao longo da linha (u) e da coluna (v), acumulados na grade
    V = np.array([tuple(v) for v in verts])
    um = np.zeros(len(verts))
    vm = np.zeros(len(verts))
    feito_u = np.zeros(len(verts), bool)
    perim = np.zeros(len(verts))
    for r in range(NR):
        acc = 0.0
        for j in range(NS):
            if j > 0:
                acc += float(np.linalg.norm(V[idx[r, j]] - V[idx[r, j - 1]]))
            if not feito_u[idx[r, j]]:
                um[idx[r, j]] = acc
                feito_u[idx[r, j]] = True
        if tp.fechado:
            acc += float(np.linalg.norm(V[idx[r, 0]] - V[idx[r, NS - 1]]))
        perim[idx[r]] = acc
    for j in range(NS):
        acc = 0.0
        for r in range(NR):
            if r > 0:
                acc += float(np.linalg.norm(V[idx[r, j]] - V[idx[r - 1, j]]))
            vm[idx[r, j]] = acc
    ob = malha(nome, verts, faces, mats)
    gravar_st(ob, st)
    gravar_m(ob, np.stack([um, vm], 1))
    if tp.fechado:
        at = ob.data.attributes.new("pano_perim", "FLOAT", "POINT")
        at.data.foreach_set("value", perim)
    usar_m_como_uv(ob)
    ob["grade"] = json.dumps({"NR": NR, "NS": NS})
    return ob


def gravar_m(ob, m2):
    at = ob.data.attributes.get("pano_m") or ob.data.attributes.new("pano_m", "FLOAT2", "POINT")
    at.data.foreach_set("vector", np.asarray(m2, dtype=float).ravel())


def ler_attr(ob, nome, n=1, dominio_n=None):
    at = ob.data.attributes.get(nome)
    if at is None:
        return None
    k = dominio_n if dominio_n is not None else len(ob.data.vertices)
    a = np.empty(k * n)
    at.data.foreach_get("vector" if n > 1 else "value", a)
    return a.reshape(-1, n) if n > 1 else a


def usar_m_como_uv(ob):
    """UV0 = `pano_m` (metros). Num tubo fechado, a face da emenda soma o perímetro
    da linha (`pano_perim`) aos vértices do começo, para não esticar a textura."""
    m2 = ler_attr(ob, "pano_m", 2)
    per = ler_attr(ob, "pano_perim")
    me = ob.data
    lay = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        vs = [me.loops[li].vertex_index for li in p.loop_indices]
        us = [m2[v][0] for v in vs]
        emenda = per is not None and max(us) - min(us) > 0.5 * float(per[vs[0]])
        for li, v in zip(p.loop_indices, vs):
            u, w = m2[v]
            if emenda and u < (max(us) + min(us)) / 2:
                u += float(per[v])
            lay.data[li].uv = (u, -w)


def gravar_st(ob, st):
    at = ob.data.attributes.get("pano_st") or ob.data.attributes.new("pano_st", "FLOAT2", "POINT")
    at.data.foreach_set("vector", np.asarray(st, dtype=float).ravel())


def ler_st(ob):
    at = ob.data.attributes.get("pano_st")
    if at is None:
        return None
    a = np.empty(len(ob.data.vertices) * 2)
    at.data.foreach_get("vector", a)
    return a.reshape(-1, 2)


# --------------------------------------------------------------------------
# Lado forçado, métricas
# --------------------------------------------------------------------------

def alisar(ob, passadas=1, fator=0.5):
    """Laplaciano leve nos vértices de dentro (a borda fica): tira a faceta que a
    reamostragem deixa nas dobras sem derreter a forma (nada de subdivisão)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    vs = [v for v in bm.verts if not v.is_boundary]
    for _ in range(passadas):
        bmesh.ops.smooth_vert(bm, verts=vs, factor=fator, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def empurrar_fora(ob, alvos, folga, filtro=None, passadas=1, alcance=0.03):
    """Projeção para fora (pós-processo do guia): os vértices de `ob` a menos de
    `folga` de um alvo (ou dentro dele, até `alcance`) andam pela normal do alvo
    até `folga`. Pontos mais longe que `alcance` não contam: a face mais perto de
    um ponto distante pode ser uma borda (barra da túnica) e jogaria o pano para
    dentro. `filtro(co) -> bool` restringe os vértices. Devolve quantos se moveram."""
    arvs = [arvore(a) for a in alvos]
    mw, inv = ob.matrix_world, ob.matrix_world.inverted()
    movidos = set()
    for _ in range(passadas):
        for v in ob.data.vertices:
            p = mw @ v.co
            if filtro is not None and not filtro(p):
                continue
            mudou = False
            for t in arvs:
                loc, nor, _, _ = t.find_nearest(p, alcance)
                if loc is None:
                    continue
                s = (p - loc).dot(nor)
                if s < folga:
                    p = p + nor * (folga - s)
                    mudou = True
            if mudou:
                v.co = inv @ p
                movidos.add(v.index)
    ob.data.update()
    return len(movidos)


def embolo(ob):
    """Embolo (guia): % de arestas cujos 2 vértices têm normais opostas (dot < 0).
    Devolve (% dot < 0, % dot < 0,5). Meta: < 8%."""
    me = ob.data
    me.update()
    n = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("normal", n)
    n = n.reshape(-1, 3)
    e = np.empty(len(me.edges) * 2, dtype=int)
    me.edges.foreach_get("vertices", e)
    e = e.reshape(-1, 2)
    if not len(e):
        return 0.0, 0.0
    d = (n[e[:, 0]] * n[e[:, 1]]).sum(1)
    return float(100.0 * (d < 0).mean()), float(100.0 * (d < 0.5).mean())


def penetracao_folha(pontos, alvo, alcance=0.05, margem=0.003):
    """Penetração contra uma PEÇA DE PANO (painel aberto, com espessura): só a
    folha de fora conta, e pontos cujo mais perto cai a menos de `margem` da
    borda da folha não contam (perto da beirada o sinal não tem sentido: o ponto
    está ao lado do pano, não atrás dele). Devolve (pior em mm, nº dentro)."""
    me = alvo.data
    fo = folhas(alvo)
    bm = bmesh.new()
    bm.from_mesh(me)
    if fo is not None:
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if fo[f.index] != FOLHA_FORA], context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.transform(alvo.matrix_world)
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    t = BVHTree.FromBMesh(bm)
    bordas = [(e.verts[0].co.copy(), e.verts[1].co.copy()) for e in bm.edges if e.is_boundary]
    borda_face = {f.index for f in bm.faces if any(e.is_boundary for e in f.edges)}
    pior, dentro = 1e9, 0
    for p in pontos:
        P = Vector(p)
        loc, nor, fi, d = t.find_nearest(P, alcance)
        if loc is None:
            continue
        s_ = (P - loc).dot(nor)
        if s_ < 0 and fi in borda_face:
            f = bm.faces[fi]
            perto = False
            for e in f.edges:
                if e.is_boundary:
                    a_, b_ = e.verts[0].co, e.verts[1].co
                    ab = b_ - a_
                    u = max(0.0, min(1.0, (loc - a_).dot(ab) / max(ab.length_squared, 1e-12)))
                    if (a_ + ab * u - loc).length < margem:
                        perto = True
                        break
            if perto:
                continue
        pior = min(pior, s_)
        dentro += s_ < 0
    bm.free()
    return (round(pior * 1000, 1) if pior < 1e8 else None), int(dentro)


def penetracao(pontos, alvo_bvh, alcance=0.05):
    """Distância com sinal (normais do alvo para fora) de cada ponto à superfície
    do alvo, só perto dela. Devolve (pior em mm, nº de pontos dentro)."""
    pior, dentro = 1e9, 0
    for p in pontos:
        loc, nor, _, d = alvo_bvh.find_nearest(Vector(p), alcance)
        if loc is None:
            continue
        s = (Vector(p) - loc).dot(nor)
        pior = min(pior, s)
        dentro += s < 0
    return (round(pior * 1000, 1) if pior < 1e8 else None), int(dentro)


def perna_fora(pernas, pano_verts, pano_faces, perto=0.03, tol=0.004, ignorar_face=None, eixo=None,
               z_barra=None, lista=None):
    """Conferência da referência (tecnicas-referencia §7): pontos da perna (meia,
    bota) a ≤ `perto` do pano que ficam POR FORA dele. Tolerância zero.

    Com `eixo=(x, y)` (saia, painéis) o teste é por raio: do ponto da perna para
    fora, na horizontal, a partir do eixo vertical; se o raio não acha o pano, a
    perna está exposta (dobras fundas não enganam o teste). `z_barra(x, y)` dá a
    altura da barra nessa direção: pontos abaixo dela + 3 cm não contam (o pé
    passa por baixo). Sem `eixo`, usa a distância com sinal à face mais perto.
    Devolve (nº de pontos, pior em mm)."""
    t = BVHTree.FromPolygons([tuple(v) for v in pano_verts], [tuple(f) for f in pano_faces])
    ruins, pior = 0, 0.0
    for p in pernas:
        P = Vector(p)
        loc, nor, fi, d = t.find_nearest(P, perto)
        if loc is None or (ignorar_face is not None and ignorar_face(fi)):
            continue
        if eixo is not None:
            r = Vector((P.x - eixo[0], P.y - eixo[1], 0))
            if r.length < 1e-6:
                continue
            if z_barra is not None and P.z < z_barra(P.x, P.y) + 0.03:
                continue
            if t.ray_cast(P, r.normalized(), 1.0)[0] is None:
                ruins += 1
                pior = max(pior, d)
                if lista is not None:
                    lista.append((P.x, P.y, P.z, d))
            continue
        s = (P - loc).dot(nor)
        if s > tol:
            ruins += 1
            pior = max(pior, s)
    return ruins, round(pior * 1000, 1)


def orientar_normais(ob, centro_de):
    """Normais da folha apontando para fora de `centro_de(ponto) -> ponto do eixo`."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    voto = sum(f.normal.dot(f.calc_center_median() - centro_de(f.calc_center_median())) for f in bm.faces)
    if voto < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


# --------------------------------------------------------------------------
# Espessura (Solidify com avesso e parede)
# --------------------------------------------------------------------------

def distancia_borda(ob, aceitar=None):
    """Distância (m) de cada vértice à borda mais perto entre as arestas de borda
    aceitas por `aceitar(co_a, co_b, st_a, st_b) -> bool` (ex.: só a barra, não o
    cós escondido nem os cortes crus). Grava o atributo `pano_borda`."""
    me = ob.data
    co = coords(ob, avaliado=False)
    st = ler_st(ob)
    bm = bmesh.new()
    bm.from_mesh(me)
    segs = []
    for e in bm.edges:
        if not e.is_boundary:
            continue
        a, b = e.verts[0].index, e.verts[1].index
        if aceitar is None or aceitar(co[a], co[b], None if st is None else st[a], None if st is None else st[b]):
            segs.append((co[a], co[b]))
    bm.free()
    d = np.full(len(co), 9.0)
    if segs:
        A = np.array([s[0] for s in segs])
        B = np.array([s[1] for s in segs])
        AB = B - A
        L2 = np.maximum((AB * AB).sum(1), 1e-12)
        for i0 in range(0, len(co), 512):
            P = co[i0:i0 + 512, None, :]
            t = np.clip(((P - A) * AB).sum(2) / L2, 0, 1)
            Q = A + t[..., None] * AB
            d[i0:i0 + 512] = np.sqrt(((P - Q) ** 2).sum(2)).min(1)
    at = me.attributes.get("pano_borda") or me.attributes.new("pano_borda", "FLOAT", "POINT")
    at.data.foreach_set("value", d)
    return d


def perfil_debrum(d, altura=0.0045, largura=0.005, sulco=0.001, d_sulco=0.016, l_sulco=0.0035):
    """Beirada virada (debrum) como na chapa da referência: relevo pela normal
    altura·exp(-(d/largura)²) + sulco de pesponto de -sulco em d_sulco."""
    d = np.asarray(d)
    return altura * np.exp(-(d / largura) ** 2) - sulco * np.exp(-((d - d_sulco) / l_sulco) ** 2)


def espessura(ob, esp, mat_dentro_idx=1, relevo=None, offset=-1.0):
    """Pano FINO (2–4 mm): Solidify `esp` para dentro (offset -1: a folha de fora
    fica onde o pano assentou), com parede na borda; a folha de dentro usa o
    material `mat_dentro_idx` (avesso). `relevo` = deslocamento (m) por vértice,
    aplicado DEPOIS só na folha de fora, pela normal da folha (debrum, sulco de
    pesponto, vinco da costura): a parede da borda sobe junto e a beirada fica
    nítida. Grava `pano_folha` (0 fora, 1 dentro, 2 parede) e marca quinas por
    folha (só a beirada é viva) para o sombreamento."""
    me = ob.data
    nv, nf = len(me.vertices), len(me.polygons)
    me.update()
    nrm = np.empty(nv * 3)
    me.vertices.foreach_get("normal", nrm)
    nrm = nrm.reshape(-1, 3)
    # O Solidify (modo simples, Blender 4–5) devolve: faces originais (folha de
    # fora, no lugar), cópias viradas (folha de dentro) e parede; vértices
    # originais primeiro. O deslocamento de material é limitado ao nº de slots,
    # então a folha é decidida pela ordem.
    mod = ob.modifiers.new("esp", "SOLIDIFY")
    mod.thickness = esp
    mod.offset = offset
    mod.use_even_offset = False
    mod.use_quality_normals = True
    mod.use_rim = True
    mod.material_offset = 0
    mod.material_offset_rim = 0
    aplicar_mod(ob, mod)
    me = ob.data
    folha = [FOLHA_FORA if i < nf else (FOLHA_DENTRO if i < 2 * nf else FOLHA_PAREDE)
             for i in range(len(me.polygons))]
    mats_f = [p.material_index for p in me.polygons]
    if mat_dentro_idx is not None:
        for i in range(nf, 2 * nf):
            mats_f[i] = mat_dentro_idx
    me.polygons.foreach_set("material_index", mats_f)
    at = me.attributes.get("pano_folha") or me.attributes.new("pano_folha", "INT", "FACE")
    at.data.foreach_set("value", folha)
    if relevo is not None:
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        co[:nv] += nrm * np.asarray(relevo)[:, None]
        me.vertices.foreach_set("co", co.ravel())
    me.update()
    quinas(ob)
    return ob


def quinas(ob, graus=100.0):
    """Sombreamento suave; quina viva só na beirada (parede × folha, `pano_folha`)
    e onde o pano dobra sobre si (> `graus`). Pano mole não tem quina no meio da
    dobra: com 45° o vale virava um risco facetado."""
    me = ob.data
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(graus))
    fo = folhas(ob)
    if fo is None:
        return
    lados = {}
    for p in me.polygons:
        for k in p.edge_keys:
            lados.setdefault(k, set()).add(fo[p.index] == FOLHA_PAREDE)
    at = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
    v = [False] * len(me.edges)
    at.data.foreach_get("value", v)
    for i, e in enumerate(me.edges):
        if len(lados.get(e.key, ())) == 2:
            v[i] = True
    at.data.foreach_set("value", v)
    me.update()


def folhas(ob):
    at = ob.data.attributes.get("pano_folha")
    if at is None:
        return None
    a = [0] * len(ob.data.polygons)
    at.data.foreach_get("value", a)
    return a


# --------------------------------------------------------------------------
# Dados assentados (.npz) e hash das entradas
# --------------------------------------------------------------------------

def _attrs_pano(me):
    out = {}
    for at in me.attributes:
        if not at.name.startswith("pano_"):
            continue
        n = {"POINT": len(me.vertices), "FACE": len(me.polygons)}.get(at.domain)
        if n is None:
            continue
        if at.data_type == "FLOAT2":
            a = np.empty(n * 2)
            at.data.foreach_get("vector", a)
            a = a.reshape(-1, 2)
        elif at.data_type in ("FLOAT", "INT"):
            a = np.empty(n, dtype=float if at.data_type == "FLOAT" else int)
            at.data.foreach_get("value", a)
        else:
            continue
        out[at.name] = (at.domain, at.data_type, a)
    return out


def gravar(ob, caminho, nomes_mat=None, extra=None):
    """Grava a malha (mundo) num .npz compacto: co, faces, material por face (por
    NOME), uv e os atributos `pano_*` (st, m, borda, folha...). `extra` = arrays a
    mais (ex.: tabela de pesos, âncoras)."""
    me = ob.data
    co = coords(ob, avaliado=False)
    nv = np.array([len(p.vertices) for p in me.polygons])
    idx = np.concatenate([list(p.vertices) for p in me.polygons])
    mi = np.array([p.material_index for p in me.polygons])
    nomes = nomes_mat or [m.name if m else "" for m in me.materials]
    uv = np.zeros((len(me.loops), 2))
    if me.uv_layers:
        a = np.empty(len(me.loops) * 2)
        me.uv_layers[0].data.foreach_get("uv", a)
        uv = a.reshape(-1, 2)
    dados = dict(co=co.astype(np.float32), nv=nv.astype(np.int16), idx=idx.astype(np.int32),
                 mi=mi.astype(np.int8), uv=uv.astype(np.float32), mats=np.array(nomes))
    for nome, (dom, tipo, a) in _attrs_pano(me).items():
        dados["at__" + nome + "__" + dom + "__" + tipo] = a.astype(np.float32 if tipo != "INT" else np.int16)
    for k, v in (extra or {}).items():
        dados[k] = np.asarray(v)
    pathlib.Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(caminho, **dados)
    return caminho


def ler(caminho, nome, mat_por_nome):
    """Recria a peça gravada por `gravar`. mat_por_nome(nome) -> material.
    Devolve (objeto, extras)."""
    d = np.load(caminho, allow_pickle=False)
    co, nv, idx = d["co"].astype(float), d["nv"], d["idx"]
    faces, k = [], 0
    for n in nv:
        faces.append(tuple(int(i) for i in idx[k:k + n]))
        k += int(n)
    me = bpy.data.meshes.new(nome)
    me.from_pydata(co.tolist(), [], faces)
    for nm in d["mats"]:
        me.materials.append(mat_por_nome(str(nm)))
    me.polygons.foreach_set("material_index", d["mi"].astype(int))
    lay = me.uv_layers.new(name="UVMap")
    lay.data.foreach_set("uv", d["uv"].astype(float).ravel())
    extra = {}
    for kk in d.files:
        if kk.startswith("at__"):
            _, nome_at, dom, tipo = kk.split("__")
            at = me.attributes.new(nome_at, tipo, dom)
            a = d[kk]
            if tipo == "FLOAT2":
                at.data.foreach_set("vector", a.astype(float).ravel())
            else:
                at.data.foreach_set("value", a.astype(float if tipo == "FLOAT" else int))
        elif kk not in ("co", "nv", "idx", "mi", "uv", "mats"):
            extra[kk] = d[kk]
    me.update()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    quinas(ob)
    return ob, extra


def hash_geometria(*objs, casas=4):
    """Hash das posições (mundo, arredondadas a 10^-casas m) dos objetos: muda se o
    corpo ou as camadas de baixo mudarem."""
    h = hashlib.sha256()
    for o in objs:
        co = np.round(coords(o, avaliado=False), casas)
        h.update(co.astype(np.float64).tobytes())
        h.update(str(len(o.data.polygons)).encode())
    return h.hexdigest()[:16]


def hash_arquivos(*caminhos):
    h = hashlib.sha256()
    for c in caminhos:
        h.update(pathlib.Path(c).read_bytes())
    return h.hexdigest()[:16]


def hash_dados(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
