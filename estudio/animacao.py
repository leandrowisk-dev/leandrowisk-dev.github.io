"""
Biblioteca do Animador (estudio/guias/rig-tecido-animacao.md): ossos secundários,
solver de pose (FK + IK analítico de 2 ossos), mola dos `sec_*`, gravação das ações
e prévias em GIF. Testado no bpy 5.3.1.

Como funciona uma ação:
1. o script do personagem descreve, quadro a quadro, a pose em termos de
   controles (rotações FK em graus na convenção de `humano.posar`, matriz do
   quadril no mundo, alvos dos tornozelos e das mãos);
2. `Esqueleto.resolver` faz o FK e o IK em Python (sem depsgraph), e devolve a
   matriz `basis` de cada osso;
3. `simular_molas` anima os `sec_*` com uma mola por cadeia (atraso, continuidade,
   colisão com cápsulas), sobre o movimento já resolvido;
4. `gravar_acao` escreve tudo como curvas (um quadro-chave por quadro, Bézier) numa
   ação com slot próprio.

Uso das prévias (fora do modelo.py, para não pesar no build):
    python3 estudio/animacao.py previas personagens/<slug> [acao ...]
    python3 estudio/animacao.py conferir personagens/<slug>
"""
from __future__ import annotations

import json
import math
import pathlib
import struct
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector, Euler

P = "mixamorig:"
FPS = 30
CIMA = Vector((0, 0, 1))


# --------------------------------------------------------------------------
# Utilidades
# --------------------------------------------------------------------------

def suave(a, b, x):
    """smoothstep de a a b (aceita a > b)."""
    if a == b:
        return 1.0 if x >= a else 0.0
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def rot_mundo(rx=0.0, ry=0.0, rz=0.0):
    """Rotação 3x3 no MUNDO a partir de graus (aplicada X, depois Y, depois Z)."""
    return Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_matrix()


def alinhar(de: Vector, para: Vector) -> Matrix:
    """Rotação mínima 3x3 que leva a direção `de` à direção `para`."""
    return de.normalized().rotation_difference(para.normalized()).to_matrix()


# --------------------------------------------------------------------------
# Curvas por poses-chave (equivalente às Bézier AUTO_CLAMPED do Blender)
# --------------------------------------------------------------------------

class Curva:
    """
    Interpola valores (escalares, tuplas ou Vector) entre poses-chave com Hermite
    cúbica. As tangentes seguem a regra do AUTO_CLAMPED: zero nos extremos locais
    e nos holds (duas chaves iguais seguidas), e Catmull-Rom no resto. Assim não
    há overshoot que a gente não pediu, e as poses fortes seguram.
    """

    def __init__(self, chaves):
        chaves = sorted(chaves, key=lambda c: c[0])
        self.q = [float(c[0]) for c in chaves]
        self.v = [self._vet(c[1]) for c in chaves]
        n = len(self.q)
        dim = len(self.v[0])
        self.t = []
        for i in range(n):
            tan = []
            for d in range(dim):
                if i == 0 or i == n - 1:
                    tan.append(0.0)
                    continue
                a, b, c = self.v[i - 1][d], self.v[i][d], self.v[i + 1][d]
                if (b - a) * (c - b) <= 0:          # extremo local ou hold
                    tan.append(0.0)
                    continue
                m = (c - a) / (self.q[i + 1] - self.q[i - 1])
                # clamp: a tangente não pode passar do vizinho (sem overshoot)
                lim = 3 * min(abs(b - a) / (self.q[i] - self.q[i - 1]),
                              abs(c - b) / (self.q[i + 1] - self.q[i]))
                tan.append(math.copysign(min(abs(m), lim), m))
            self.t.append(tan)
        self.escalar = not isinstance(chaves[0][1], (tuple, list, Vector))

    @staticmethod
    def _vet(v):
        if isinstance(v, (tuple, list, Vector)):
            return [float(x) for x in v]
        return [float(v)]

    def __call__(self, q):
        q = float(q)
        if q <= self.q[0]:
            r = self.v[0]
        elif q >= self.q[-1]:
            r = self.v[-1]
        else:
            i = max(k for k in range(len(self.q) - 1) if self.q[k] <= q)
            h = self.q[i + 1] - self.q[i]
            s = (q - self.q[i]) / h
            h00, h10 = 2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s
            h01, h11 = -2 * s ** 3 + 3 * s ** 2, s ** 3 - s ** 2
            r = [h00 * a + h10 * h * ta + h01 * b + h11 * h * tb
                 for a, b, ta, tb in zip(self.v[i], self.v[i + 1], self.t[i], self.t[i + 1])]
        return r[0] if self.escalar else tuple(r)


def curvas_de_poses(poses: list[tuple[int, dict]]) -> dict:
    """[(quadro, {canal: valor})] -> {canal: Curva}. Canal ausente numa pose = não
    tem chave ali (a curva passa direto)."""
    canais = {}
    for q, pose in poses:
        for k, v in pose.items():
            canais.setdefault(k, []).append((q, v))
    return {k: Curva(c) for k, c in canais.items()}


def avaliar(curvas: dict, q) -> dict:
    return {k: c(q) for k, c in curvas.items()}


# --------------------------------------------------------------------------
# Esqueleto: FK e IK em Python (o armature fica no mundo com matriz identidade)
# --------------------------------------------------------------------------

class Esqueleto:
    def __init__(self, arm):
        self.arm = arm
        self.nomes = [b.name for b in arm.data.bones]
        self.pai = {b.name: (b.parent.name if b.parent else None) for b in arm.data.bones}
        self.rest = {b.name: b.matrix_local.copy() for b in arm.data.bones}
        self.rel = {}
        for n in self.nomes:
            p = self.pai[n]
            self.rel[n] = (self.rest[p].inverted() @ self.rest[n]) if p else self.rest[n].copy()
        self.comp = {b.name: b.length for b in arm.data.bones}
        # ordem: pais antes dos filhos
        ordem, vistos = [], set()

        def visita(n):
            if n in vistos:
                return
            if self.pai[n]:
                visita(self.pai[n])
            vistos.add(n)
            ordem.append(n)
        for n in self.nomes:
            visita(n)
        self.ordem = ordem
        self.filhos = {n: [m for m in self.nomes if self.pai[m] == n] for n in self.nomes}
        self.alcance = {}       # maior distância/alcance pedida a cada IK (>= 1: não chega)

    # -- FK -------------------------------------------------------------
    def mundo(self, basis: dict, so: list[str] | None = None, W: dict | None = None) -> dict:
        """Matrizes de pose (espaço do armature) a partir das `basis`."""
        W = {} if W is None else W
        I = Matrix.Identity(4)
        for n in (so or self.ordem):
            p = self.pai[n]
            base = W[p] @ self.rel[n] if p else self.rel[n]
            W[n] = base @ basis.get(n, I)
        return W

    def basis_de(self, n: str, W: dict, alvo: Matrix) -> Matrix:
        """basis do osso n para que a matriz de pose dele seja `alvo`."""
        p = self.pai[n]
        base = W[p] @ self.rel[n] if p else self.rel[n]
        return base.inverted() @ alvo

    def cabeca(self, n: str, W: dict) -> Vector:
        """Posição da cabeça do osso n dado o pai já posado em W."""
        p = self.pai[n]
        return (W[p] @ self.rel[n]).translation if p else self.rel[n].translation

    # -- IK analítico de 2 ossos -----------------------------------------
    def ik2(self, sup: str, inf: str, W: dict, basis: dict, alvo: Vector, polo: Vector,
            torcao_inf: float = 0.0, ponta_rot: Matrix | None = None, ponta: str | None = None):
        """
        Posiciona `sup` e `inf` para a cabeça de `ponta` (o filho de `inf`) chegar em
        `alvo`. `polo` é a direção (mundo) para onde a junta do meio aponta. A
        dobradiça vira o eixo X local dos dois ossos (convenção do estúdio: +X dobra
        joelho e cotovelo). `ponta_rot` (3x3 mundo) orienta a ponta; `torcao_inf`
        (0..1) passa essa fração da torção da ponta para o osso de baixo (antebraço).
        """
        H = self.cabeca(sup, W)
        L1 = (self.rest[inf].translation - self.rest[sup].translation).length
        if ponta is None:
            ponta = next(f for f in self.filhos[inf] if not f.startswith("sec_"))
        L2 = (self.rest[ponta].translation - self.rest[inf].translation).length
        d = alvo - H
        dist = d.length
        self.alcance[sup] = max(self.alcance.get(sup, 0.0), dist / (L1 + L2))
        dist = min(max(dist, abs(L1 - L2) + 1e-4), (L1 + L2) * 0.9999)
        u = d.normalized()
        pp = polo - u * polo.dot(u)
        if pp.length < 1e-6:
            pp = Vector((0, -1, 0)) - u * (-u.y)
        pp.normalize()
        a = (L1 * L1 - L2 * L2 + dist * dist) / (2 * dist)
        h = math.sqrt(max(L1 * L1 - a * a, 0.0))
        K = H + u * a + pp * h
        A = H + u * dist
        dob = pp.cross(u).normalized()

        def mat(y, x, orig):
            y = y.normalized()
            x = (x - y * x.dot(y)).normalized()
            z = x.cross(y)
            m = Matrix((x, y, z)).transposed().to_4x4()
            m.translation = orig
            return m
        Ws = mat(K - H, dob, H)
        basis[sup] = self.basis_de(sup, W, Ws)
        W[sup] = Ws
        Wi = mat(A - K, dob, K)
        if ponta_rot is not None and torcao_inf:
            # torção da ponta em volta do eixo do osso de baixo -> parte vai para ele
            y = (A - K).normalized()
            r_ponta = ponta_rot @ self.rest[ponta].to_3x3().inverted() @ self.rest[inf].to_3x3()
            x_alvo = r_ponta.col[0]
            x_alvo = (x_alvo - y * x_alvo.dot(y)).normalized()
            ang = math.atan2(dob.cross(x_alvo).dot(y), dob.dot(x_alvo))
            R = Matrix.Rotation(ang * torcao_inf, 3, y)
            Wi = mat(A - K, R @ dob, K)
        basis[inf] = self.basis_de(inf, W, Wi)
        W[inf] = Wi
        if ponta_rot is not None:
            Wp = ponta_rot.to_4x4()
            Wp.translation = A
            basis[ponta] = self.basis_de(ponta, W, Wp)
            W[ponta] = Wp
        return K, A

    def rot_rest(self, n):
        return self.rest[n].to_3x3()


def euler_basis(graus) -> Matrix:
    return Euler(tuple(math.radians(g) for g in graus), "XYZ").to_matrix().to_4x4()


# --------------------------------------------------------------------------
# Molas dos sec_* (atraso, continuidade e colisão)
# --------------------------------------------------------------------------

class Mola:
    """
    Uma cadeia de ossos `sec_` simulada como partículas nas pontas (como o
    SpringBone do VRM e o SpringBoneSimulator3D do Godot):
    - `k` puxa a ponta para o alvo (rigidez; frequência natural = sqrt(k) rad/s);
    - `c` freia a velocidade (arrasto do ar e atrito do pano);
    - `pendurar` (0..1) mistura no alvo a direção em que o osso pende na pose de
      referência, fixa no mundo (gravidade): o sino e o livro ficam a prumo;
    - `alvos(q, W)` (opcional) dá a posição-alvo de cada ponta (a saia segue a coxa);
    - `colisores(W)` devolve cápsulas (a, b, r) e planos (p, n) em que a ponta não entra;
    - `raio` é o raio de colisão da ponta (número ou {osso: raio}); `amostras` testa
      também o meio do osso;
    - `vento(q)` é uma aceleração constante (o ar de frente nos ciclos in-place);
    - `limite` é o ângulo máximo (graus) entre o osso e o alvo.
    """

    def __init__(self, ossos, k=120.0, c=10.0, pendurar=0.0, alvos=None, colisores=None,
                 raio=0.02, limite=75.0, amostras=(0.5,), chao=0.0):
        self.ossos, self.k, self.c, self.pendurar = list(ossos), k, c, pendurar
        self.alvos, self.colisores, self.raio, self.limite = alvos, colisores, raio, limite
        self.amostras, self.chao = amostras, chao
        self.pendente = {}      # osso -> direção no mundo na pose de referência


def _empurrar(x, cab, raio, colisores, chao, amostras):
    """Tira a ponta x de dentro das cápsulas/planos (e o meio do osso também)."""
    for _ in range(3):
        mexeu = False
        for col in colisores:
            if col[0] == "capsula":
                _, a, b, r = col
                for s in (1.0, *amostras):
                    p = cab.lerp(x, s)
                    ab = b - a
                    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
                    c = a + ab * t
                    dlt = p - c
                    dist = dlt.length
                    rr = r + (raio if s == 1.0 else raio * 0.5)
                    if dist < rr:
                        n = dlt.normalized() if dist > 1e-6 else Vector((0, 1, 0))
                        x = x + n * ((rr - dist) / s)
                        mexeu = True
            else:                                   # plano: (p - ponto)·n >= 0
                _, ponto, n = col
                for s in (1.0, *amostras):
                    p = cab.lerp(x, s)
                    pen = (p - ponto).dot(n) - (raio if s == 1.0 else 0.0)
                    if pen < 0:
                        x = x - n * (pen / s)
                        mexeu = True
        if x.z < chao + raio:
            x = Vector((x.x, x.y, chao + raio))
            mexeu = True
        if not mexeu:
            break
    return x


def simular_molas(esq: Esqueleto, basis_q: list[dict], molas: list[Mola], ciclo: bool,
                  vento=None, passos: int = 4, aquecer: int = 45, mistura_fim: int = 6):
    """
    Anima os ossos das `molas` sobre as poses `basis_q` (lista por quadro, já com os
    ossos Mixamo resolvidos). Escreve as basis dos sec_* em cada dicionário.
    ciclo=True: simula 3 voltas e grava a última, e mistura os últimos quadros em
    direção ao primeiro (emenda sem salto). ciclo=False: assenta `aquecer` quadros
    na pose do quadro 1 antes de começar.
    """
    n = len(basis_q)
    dt = 1.0 / FPS / passos
    estados = {}                 # osso -> [x, v]
    saidas = [dict() for _ in range(n)]
    if ciclo:
        seq = [(i, i) for _ in range(3) for i in range(n)]
        gravar_de = 2 * n
    else:
        seq = [(0, -1)] * aquecer + [(i, i) for i in range(n)]
        gravar_de = aquecer
    Wcache = {}

    def W_de(i):
        if i not in Wcache:
            Wcache[i] = esq.mundo(basis_q[i])
        return Wcache[i]
    for passo_idx, (i, _) in enumerate(seq):
        Wfim = W_de(i)
        Wini = W_de(seq[passo_idx - 1][0]) if passo_idx > 0 else Wfim
        out = {}
        for m in molas:
            for sub in range(1, passos + 1):
                f = sub / passos
                # pais Mixamo interpolados no subpasso (o movimento do quadro é suave)
                Wp = {}
                for nome in m.ossos:
                    p = esq.pai[nome]
                    if p not in Wp and not p.startswith("sec_"):
                        a, b = Wini[p], Wfim[p]
                        qa, qb = a.to_quaternion(), b.to_quaternion()
                        R = qa.slerp(qb, f).to_matrix().to_4x4()
                        R.translation = a.translation.lerp(b.translation, f)
                        Wp[p] = R
                alvos = m.alvos(i, Wfim) if m.alvos else None
                cols = m.colisores(Wfim) if m.colisores else []
                ac = vento(i) if vento else Vector()
                for j, nome in enumerate(m.ossos):
                    p = esq.pai[nome]
                    base = Wp[p] @ esq.rel[nome]
                    cab = base.translation
                    L = esq.comp[nome]
                    rig = base.to_3x3() @ Vector((0, 1, 0))
                    if alvos is not None:
                        d_alvo = (alvos[j] - cab).normalized()
                    else:
                        d_alvo = rig
                    if m.pendurar and nome in m.pendente:
                        d_alvo = d_alvo.lerp(m.pendente[nome], m.pendurar).normalized()
                    alvo = cab + d_alvo * L
                    if nome not in estados:
                        estados[nome] = [alvo.copy(), Vector()]
                    x, v = estados[nome]
                    acc = (alvo - x) * m.k - v * m.c + ac
                    v = v + acc * dt
                    x = x + v * dt
                    x = cab + (x - cab).normalized() * L
                    # limite de ângulo em volta do alvo
                    dx = (x - cab).normalized()
                    ang = math.degrees(dx.angle(d_alvo)) if dx.length > 0 else 0
                    if ang > m.limite:
                        eixo = d_alvo.cross(dx)
                        if eixo.length > 1e-8:
                            dx = Matrix.Rotation(math.radians(m.limite), 3, eixo.normalized()) @ d_alvo
                            x = cab + dx * L
                    r = m.raio.get(nome, 0.0) if isinstance(m.raio, dict) else m.raio
                    x = _empurrar(x, cab, r, cols, m.chao, m.amostras)
                    x = cab + (x - cab).normalized() * L
                    v = (x - estados[nome][0]) / dt
                    estados[nome] = [x, v]
                    # matriz do osso: gira a direção rígida até a ponta simulada
                    R = alinhar(rig, x - cab) @ base.to_3x3()
                    Wb = R.to_4x4()
                    Wb.translation = cab
                    Wp[nome] = Wb
                    if sub == passos:
                        out[nome] = (base, Wb)
        if passo_idx >= gravar_de:
            k = seq[passo_idx][1]
            for nome, (base, Wb) in out.items():
                saidas[k][nome] = base.inverted() @ Wb
    # emenda do ciclo: os últimos quadros convergem para o primeiro
    if ciclo and mistura_fim:
        for nome in saidas[0]:
            q0 = saidas[0][nome].to_quaternion()
            for s in range(1, mistura_fim + 1):
                k = n - s
                w = ((mistura_fim - s + 1) / (mistura_fim + 1)) ** 2
                qk = saidas[k][nome].to_quaternion()
                saidas[k][nome] = qk.slerp(q0, w).to_matrix().to_4x4()
    for i in range(n):
        basis_q[i].update(saidas[i])
    return basis_q


def pendentes(esq: Esqueleto, basis_ref: dict, molas: list[Mola]):
    """Guarda, para cada osso das molas, a direção (mundo) em que ele pende na pose de
    referência (normalmente a de apresentação), com os sec_* em zero."""
    W = esq.mundo(basis_ref)
    for m in molas:
        for nome in m.ossos:
            m.pendente[nome] = (W[nome].to_3x3() @ Vector((0, 1, 0))).normalized()


# --------------------------------------------------------------------------
# Gravação das ações
# --------------------------------------------------------------------------

def _euler_continuo(M: Matrix, ant: Euler | None) -> Euler:
    q = M.to_quaternion()
    return q.to_euler("XYZ", ant) if ant is not None else q.to_euler("XYZ")


def gravar_acao(arm, nome: str, basis_q: list[dict], ciclo: bool, ossos: list[str] | None = None):
    """
    Grava a ação `nome` com uma chave por quadro (quadros 1..len). Nos ciclos, a
    lista já deve trazer o quadro N+1 igual ao 1. Rotação em Euler XYZ (o modo dos
    pose bones do estúdio) e location só onde há translação (Hips).
    """
    from bpy_extras import anim_utils
    act = bpy.data.actions.get(nome)
    if act:
        bpy.data.actions.remove(act)
    act = bpy.data.actions.new(nome)
    act.use_fake_user = True
    slot = act.slots.new(id_type="OBJECT", name=arm.name)
    cb = anim_utils.action_ensure_channelbag_for_slot(act, slot)
    ossos = ossos or [b.name for b in arm.data.bones]
    n = len(basis_q)
    I = Matrix.Identity(4)
    for osso in ossos:
        rots, locs, ant = [], [], None
        for q in range(n):
            M = basis_q[q].get(osso, I)
            e = _euler_continuo(M, ant)
            ant = e
            rots.append(e)
            locs.append(M.translation.copy())
        dp = f'pose.bones["{osso}"]'
        canais = [("rotation_euler", [[r[i] for r in rots] for i in range(3)])]
        if any(l.length > 1e-6 for l in locs):
            canais.append(("location", [[l[i] for l in locs] for i in range(3)]))
        for prop, eixos in canais:
            for i, vals in enumerate(eixos):
                fc = cb.fcurves.new(f"{dp}.{prop}", index=i, group_name=osso)
                fc.keyframe_points.add(n)
                fc.keyframe_points.foreach_set("co", [c for q in range(n) for c in (q + 1, vals[q])])
                for k in fc.keyframe_points:
                    k.interpolation = "BEZIER"
                    k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
                fc.update()
    act.frame_range = (1, n)
    act.use_frame_range = True
    act.use_cyclic = ciclo
    act["ciclo"] = ciclo
    return act


def preparar_nla(arm, acoes: list):
    """Nenhuma ação ativa (o descanso continua em T-pose) e uma faixa NLA muda por
    ação: é o que os exportadores glTF (modo ACTIONS) e FBX leem."""
    arm.animation_data_create()
    arm.animation_data.action = None
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)
    for act in acoes:
        t = arm.animation_data.nla_tracks.new()
        t.name = act.name
        s = t.strips.new(act.name, int(act.frame_range[0]), act)
        if act.slots and s.action_slot is None:
            s.action_slot = act.slots[0]
        t.mute = True


def acoes_do_glb(glb) -> list[tuple[str, int, float]]:
    """(nome, canais, duração em s) de cada animação de um .glb (leitura do JSON)."""
    d = pathlib.Path(glb).read_bytes()
    n = struct.unpack("<I", d[12:16])[0]
    g = json.loads(d[20:20 + n])
    out = []
    for a in g.get("animations", []):
        t = max(g["accessors"][s["input"]]["max"][0] for s in a["samplers"])
        out.append((a["name"], len(a["channels"]), round(t, 4)))
    return out


# --------------------------------------------------------------------------
# Prévias em GIF a partir do .glb (num Blender limpo)
# --------------------------------------------------------------------------

def _cena_previa(alvo_z=0.95, raio_chao=6.0):
    cena = bpy.context.scene
    cena.render.engine = "CYCLES"
    cena.cycles.device = "CPU"
    mundo = bpy.data.worlds.new("previa")
    mundo.use_nodes = True
    fundo = mundo.node_tree.nodes["Background"]
    fundo.inputs["Color"].default_value = (0.80, 0.78, 0.75, 1)
    fundo.inputs["Strength"].default_value = 0.7
    cena.world = mundo
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=raio_chao, fill_type="NGON", location=(0, 0, 0))
    chao = bpy.context.object
    chao.name = "_chao"
    mat = bpy.data.materials.new("_chao")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    nos, ln = mat.node_tree.nodes, mat.node_tree.links
    chk = nos.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 12.0
    chk.inputs["Color1"].default_value = (0.42, 0.40, 0.37, 1)
    chk.inputs["Color2"].default_value = (0.36, 0.34, 0.31, 1)
    ln.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    chao.data.materials.append(mat)
    luzes = []
    for rot, forca in (((50, 0, 35), 2.8), ((60, 0, -50), 1.0), ((-60, 0, 160), 2.2)):
        bpy.ops.object.light_add(type="SUN", rotation=tuple(math.radians(r) for r in rot))
        bpy.context.object.data.energy = forca
        bpy.context.object.data.angle = math.radians(8)
        luzes.append(bpy.context.object)
    return chao


def _camera_fixa(centro: Vector, alcance: float, azimute=40.0, elevacao=14.0):
    a, e = math.radians(azimute), math.radians(elevacao)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    bpy.ops.object.camera_add(location=centro + d * alcance * 3.2)
    cam = bpy.context.object
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = alcance
    olhar = (centro - cam.location).normalized()
    cam.rotation_euler = olhar.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    return cam


def previas(pasta, acoes: list[str] | None = None, quadros: int = 12, resolucao: int = 320,
            amostras: int = 12, azimute: float = 40.0):
    """Importa o <slug>.glb num Blender limpo e gera animacoes/<acao>.gif por ação.
    Devolve {acao: (quadros da ação, duração s)} lido do próprio .glb."""
    from PIL import Image
    pasta = pathlib.Path(pasta)
    design = json.loads((pasta / "design.json").read_text(encoding="utf-8"))
    glb = pasta / f"{design['nome']}.glb"
    saida = pasta / "animacoes"
    saida.mkdir(exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS             # o importador converte segundos em quadros
    bpy.context.scene.render.fps_base = 1.0
    bpy.ops.import_scene.gltf(filepath=str(glb))
    for o in list(bpy.context.scene.objects):          # esfera de desenho dos ossos
        if o.type == "MESH" and o.name.startswith("Icosphere"):
            bpy.data.objects.remove(o, do_unlink=True)
    cena = bpy.context.scene
    cena.render.fps = FPS
    arm = next(o for o in cena.objects if o.type == "ARMATURE")
    arm.animation_data_create()
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)
    todas = {a.name: a for a in bpy.data.actions}
    _cena_previa()
    cena.render.resolution_x = cena.render.resolution_y = resolucao
    cena.render.film_transparent = False
    cena.cycles.samples = amostras
    cena.cycles.use_denoising = True
    cena.cycles.max_bounces = 3
    cena.render.image_settings.file_format = "PNG"
    import shutil
    import tempfile
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="previas_"))   # quadros soltos fora do repositório
    info = {}
    nomes = acoes or sorted(todas)
    for nome in nomes:
        act = todas.get(nome)
        if act is None:
            print(f"[animacao] ação {nome} não está no .glb")
            continue
        arm.animation_data.action = act
        if arm.animation_data.action_slot is None and act.slots:
            arm.animation_data.action_slot = act.slots[0]
        ini, fim = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
        # enquadramento: caixa dos ossos ao longo da ação (com folga para o cajado)
        pts = []
        for q in range(ini, fim + 1, 2):
            cena.frame_set(q)
            pts += [arm.matrix_world @ pb.head for pb in arm.pose.bones]
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), 0.0))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        centro = (mn + mx) / 2
        centro.z = max(0.95, (mx.z + 0.3) / 2)
        alcance = max(2.4, (mx - mn).length * 1.05 + 0.6)
        cam = _camera_fixa(centro, alcance, azimute)
        lista = sorted({round(ini + (fim - ini) * k / (quadros - 1)) for k in range(quadros)})
        if act.get("ciclo", nome.endswith("loop")):    # ciclo: não repete o N+1 = 1
            lista = sorted({round(ini + (fim - ini) * k / quadros) for k in range(quadros)})
        imgs = []
        for q in lista:
            cena.frame_set(q)
            arq = tmp / f"{nome}_{q:03d}.png"
            cena.render.filepath = str(arq)
            bpy.ops.render.render(write_still=True)
            imgs.append(Image.open(arq).convert("RGB"))
        passo_ms = int(1000 * (fim - ini) / max(1, len(lista)) / FPS)
        pal = [im.convert("P", palette=Image.ADAPTIVE, colors=128) for im in imgs]
        pal[0].save(saida / f"{nome}.gif", save_all=True, append_images=pal[1:],
                    duration=max(60, passo_ms), loop=0)
        bpy.data.objects.remove(cam, do_unlink=True)
        info[nome] = (fim - ini, round((fim - ini) / FPS, 3), lista)
        print(f"[animacao] {nome}: {len(lista)} quadros -> {saida / (nome + '.gif')}")
    shutil.rmtree(tmp, ignore_errors=True)
    return info


if __name__ == "__main__":
    cmd, pasta = sys.argv[1], pathlib.Path(sys.argv[2])
    if cmd == "previas":
        r = previas(pasta, sys.argv[3:] or None)
        print(json.dumps(r, ensure_ascii=False))
    elif cmd == "conferir":
        design = json.loads((pasta / "design.json").read_text(encoding="utf-8"))
        for nome, canais, dur in acoes_do_glb(pasta / f"{design['nome']}.glb"):
            print(f"{nome:12s} {canais:4d} canais  {dur:6.3f} s  {round(dur * FPS)} quadros")
