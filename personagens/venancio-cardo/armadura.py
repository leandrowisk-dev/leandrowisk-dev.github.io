"""Armadura do Venâncio (v3): osso, ferro negro e couro. Especificação: armadura-v3.md.

Peças: ombreira_esquerda/direita (omoplata + 2 telhas), ombreira_correias (arreio e
colchete), cinto_couro, cinto_argolas e bracadeira. Tudo sai de campo de distância
(estudio/volume.py) desenhado sobre a superfície MEDIDA agora no pano e na pele.

Uso no modelo.py:
  1. depois do cinto de corda e antes dos props: ARMADURA = ARM.montar(m, {...}) devolve
     {peça: objeto} já pesados; ARM.ARGOLAS tem as âncoras do tinteiro, crânio e livro;
  2. depois do ANIM.aplicar: ARM.animar_telhas(arm) e POSE_SEC.update(ARM.pose_telhas(...));
  3. antes do exportar_mixamo: ARM.pesos_mixamo([malha]) (telhas -> Shoulder).

Frente = -Y, esquerda dele = +X. No desenho das cartas, as medidas são em mm.
"""
from __future__ import annotations

import math
import pathlib
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from scipy import ndimage as ndi

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
import humano as H  # noqa: E402
import volume as V  # noqa: E402
from volume import liso, gauss, smin, smax, caixa2  # noqa: E402

P = "mixamorig:"
LADOS = {"Left": ("E", "ombreira_esquerda", 1), "Right": ("D", "ombreira_direita", -1)}
# quanto cada placa acompanha o braço a partir da pose de costura: (quando desce, quando sobe)
FRACAO = ((0.0, 0.0), (0.35, 0.80), (0.50, 0.92))
REF_BRACO: dict = {}               # lado -> direção do braço na pose de costura (montar mede)
ARGOLAS: dict = {}                 # nome -> posição, normal e eixo (preenchido por montar)
RELATORIO: dict = {}
CANTOS: dict = {}
DENSAS: dict = {}                  # peça -> [Densa] (malha densa, se o Materiais quiser assar)

# pose de costura do pano (simular_pano.POSE_COSTURA, quando existe)
POSE_COSTURA = {P + "Spine": (4, 0, 0), P + "Spine1": (4, 0, 0), P + "Spine2": (3, 0, 0),
                P + "Neck": (18, 0, 0), P + "Head": (-27, 0, 0),
                P + "LeftShoulder": (2, 0, -2), P + "LeftArm": (12.7, 33.8, -40), P + "LeftForeArm": (87.6, 0, 4.6),
                P + "RightShoulder": (0, 0, -3), P + "RightArm": (-9, 50.8, 73.5), P + "RightForeArm": (101, -2.9, 14.4)}


def mat(m, chave):
    """Material da paleta ou variante (mesma regra do props.mat). Cor nova: couro."""
    if chave not in m:
        ex = bpy.data.materials.get(chave)
        if ex is None:
            ex = m[chave.split("__")[0]].copy()
            ex.name = chave
        m[chave] = ex
    m[chave].use_backface_culling = False
    return m[chave]


def _tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def _juntar(obs, nome):
    """Join que preserva atributos e normais."""
    obs = [o for o in obs if o is not None]
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = nome
    return o


def _transformar(ob, mt):
    """Transforma a malha e as normais gravadas (rotação rígida)."""
    me = ob.data
    r = mt.to_3x3().inverted().transposed()
    ns = [(r @ c.vector).normalized() for c in me.corner_normals]
    me.transform(mt)
    me.normals_split_custom_set([tuple(n) for n in ns])
    me.update()


# ==========================================================================
# Ombro: junta, telhas e ossos
# ==========================================================================

def _mt_osso(arm, nome):
    return arm.pose.bones[nome].matrix @ arm.data.bones[nome].matrix_local.inverted()


def _dir_braco(arm, lado, posado=True):
    """Direção do braço no referencial de descanso do Shoulder."""
    b, pb = arm.data.bones[P + lado + "Arm"], arm.pose.bones[P + lado + "Arm"]
    if not posado:
        return (b.tail_local - b.head_local).normalized()
    return (_mt_osso(arm, P + lado + "Shoulder").to_3x3().inverted() @ (pb.tail - pb.head)).normalized()


def giro_telha(arm, lado, k, posado=True, fr=None):
    """Rotação da telha k em relação à pose de costura, no descanso do Shoulder: uma
    fração do giro da DIREÇÃO do braço (a torção não conta), maior quando o braço sobe
    (ele empurra a telha) e menor quando desce (a telha só assenta)."""
    d0 = Vector(REF_BRACO[lado])
    d = _dir_braco(arm, lado, posado)
    sobe = float(liso(-0.03, 0.14, d.z - d0.z))
    desce_, sobe_ = FRACAO[k] if fr is None else fr
    return Quaternion().slerp(d0.rotation_difference(d), desce_ + (sobe_ - desce_) * sobe)


def matriz_telha(arm, lado, k, fr=None):
    """Costura (no descanso do Shoulder) -> pose da telha k: Shoulder · giro na junta do braço."""
    J = arm.data.bones[P + lado + "Arm"].head_local
    return (_mt_osso(arm, P + lado + "Shoulder") @ Matrix.Translation(J)
            @ giro_telha(arm, lado, k, fr=fr).to_matrix().to_4x4() @ Matrix.Translation(-J))


def _giro_descanso(arm, lado, k):
    J = arm.data.bones[P + lado + "Arm"].head_local
    return Matrix.Translation(J) @ giro_telha(arm, lado, k, posado=False).to_matrix().to_4x4() @ Matrix.Translation(-J)


def osso_telha(lado, k):
    return f"sec_ombro_{LADOS[lado][0]}{k}"


def criar_ossos(arm):
    """sec_ombro_E1/E2/D1/D2: filhos do Shoulder, cabeça na junta do braço."""
    if osso_telha("Left", 1) in arm.data.bones:
        return
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for lado in LADOS:
        b = arm.data.edit_bones[P + lado + "Arm"]
        for k in (1, 2):
            n = arm.data.edit_bones.new(osso_telha(lado, k))
            n.head, n.tail, n.roll = b.head, b.head + (b.tail - b.head).normalized() * (0.05 + 0.03 * k), b.roll
            n.parent = arm.data.edit_bones[P + lado + "Shoulder"]
            n.use_connect, n.use_deform = False, True
    bpy.ops.object.mode_set(mode="OBJECT")
    for lado in LADOS:
        for k in (1, 2):
            arm.pose.bones[osso_telha(lado, k)].rotation_mode = "XYZ"


def rotacoes_telhas(arm):
    """{osso: Euler XYZ} dos sec_ombro_* para a pose atual do esqueleto."""
    out = {}
    for lado in LADOS:
        for k in (1, 2):
            n = osso_telha(lado, k)
            if n in arm.data.bones:
                B = arm.data.bones[n].matrix_local.to_3x3()
                out[n] = (B.inverted() @ (giro_telha(arm, lado, k) @ giro_telha(arm, lado, k, posado=False).inverted()).to_matrix() @ B).to_euler("XYZ")
    return out


def posar_telhas(arm):
    for n, e in rotacoes_telhas(arm).items():
        arm.pose.bones[n].rotation_euler = e
    bpy.context.view_layer.update()


def pose_telhas(arm, pose):
    """{osso sec_ombro: graus XYZ} para somar a um dicionário de pose do H.posar."""
    H.pose_descanso(arm)
    H.posar(arm, pose)
    bpy.context.view_layer.update()
    out = {n: [math.degrees(x) for x in e] for n, e in rotacoes_telhas(arm).items()}
    H.pose_descanso(arm)
    return out


def animar_telhas(arm, acoes=None):
    """Grava as telhas em todas as ações (um quadro-chave por quadro)."""
    if osso_telha("Left", 1) not in arm.data.bones:
        return
    ad, sc = arm.animation_data, bpy.context.scene
    antes, f_antes = ad.action, sc.frame_current
    slot_antes = ad.action_slot if antes else None
    mudo = [(t, t.mute) for t in ad.nla_tracks]
    for t, _ in mudo:
        t.mute = True
    for ac in list(bpy.data.actions):
        if acoes and ac.name not in acoes:
            continue
        ad.action = ac
        if ac.slots:
            ad.action_slot = ac.slots[0]
        f0, f1 = (int(round(x)) for x in ac.frame_range)
        ant = {}
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            for n, e in rotacoes_telhas(arm).items():
                if n in ant:
                    e.make_compatible(ant[n])
                ant[n] = e.copy()
                arm.pose.bones[n].rotation_euler = e
                arm.pose.bones[n].keyframe_insert("rotation_euler", frame=f, group=n)
    ad.action = antes
    if antes and slot_antes:
        ad.action_slot = slot_antes
    for t, x in mudo:
        t.mute = x
    sc.frame_set(f_antes)


def pesos_mixamo(objs):
    """FBX Mixamo (sem sec_): telhas a 100% no Shoulder."""
    for ob in objs:
        for lado in LADOS:
            H.transferir_grupos(ob, {osso_telha(lado, k): P + lado + "Shoulder" for k in (1, 2)})


def _prender_telha(ob, arm, lado, k):
    """Leva a telha k da pose atual ao descanso e pesa. Com o osso sec_ombro: rígida.
    Sem ele: mistura Shoulder/Arm (encolhe longe da pose de costura)."""
    sh, br = P + lado + "Shoulder", P + lado + "Arm"
    if k == 0 or osso_telha(lado, k) in arm.data.bones:
        _transformar(ob, (matriz_telha(arm, lado, k) @ _giro_descanso(arm, lado, k).inverted()).inverted())
        H.prender(ob, arm, sh if k == 0 else osso_telha(lado, k))
        return
    f = FRACAO[k][0]
    mt = _mt_osso(arm, sh) * (1 - f) + _mt_osso(arm, br) * f
    _transformar(ob, mt.inverted())
    H.prender(ob, arm, sh)
    ids = [v.index for v in ob.data.vertices]
    ob.vertex_groups[sh].add(ids, 1 - f, "REPLACE")
    ob.vertex_groups.new(name=br).add(ids, f, "REPLACE")


# ==========================================================================
# 1. Ombreiras
# ==========================================================================

def carta_ombro(pano, reserva, J, sg):
    """Superfície do pano sobre o ombro como um cotovelo de cano: do pescoço para
    fora, dobra na quina e desce pelo braço. a > 0 = frente; b = 0 na borda de dentro."""
    fora, cima, frente = Vector((sg, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0))
    B = Vector(J) + fora * -0.050 + cima * -0.060
    rb = 0.045
    us = np.radians(np.arange(-100, 100.1, 2.5))
    cam = [(math.radians(x), 0.0) for x in np.arange(-14, 90.1, 3)] + [(math.pi / 2, s / 1000) for s in range(4, 125, 4)]
    R, cen, dirs = np.full((len(us), len(cam)), np.nan), [], []
    for j, (fi, desce) in enumerate(cam):
        er = fora * math.sin(fi) + cima * math.cos(fi)
        c = B + er * rb - cima * desce
        cen.append(c)
        dirs.append(er)
        for i, u in enumerate(us):
            d = er * math.cos(u) + frente * math.sin(u)
            r = V.raio_max(pano, c, d, 0.24) if pano else None
            if r is None and reserva is not None:
                r = V.raio_max(reserva, c, d, 0.24)
                r = r + 0.012 if r else None
            if r is not None:
                R[i, j] = r
    R = V.molde(R, subir=4, alisa=1.6)
    # grade fina
    nu, nj = 270, 300
    iu, jv = np.linspace(0, len(us) - 1, nu), np.linspace(0, len(cam) - 1, nj)
    I, Jj = np.meshgrid(iu, jv, indexing="ij")
    Rf = ndi.map_coordinates(R, [I, Jj], order=3, mode="nearest")
    uf = np.interp(iu, np.arange(len(us)), us)
    c = np.stack([np.interp(jv, np.arange(len(cam)), [q[k] for q in cen]) for k in range(3)], 1)
    e = np.stack([np.interp(jv, np.arange(len(cam)), [q[k] for q in dirs]) for k in range(3)], 1)
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    S = c[None] + Rf[..., None] * (np.cos(uf)[:, None, None] * e[None] + np.sin(uf)[:, None, None] * np.array(frente)[None, None])
    # colunas de 1 em 1 mm ao longo do meio (a = 0); b = 0 a 40 mm da junta, do lado do pescoço
    meio = S[nu // 2]
    arco = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(meio, axis=0), axis=1))]) * 1000
    x = (meio - np.array(J)) @ np.array(fora) * 1000
    b0 = float(arco[np.argmax(x > -40)])
    bs = np.arange(-6, min(222, arco[-1] - b0 - 2), 1.0)
    jj = np.interp(bs + b0, arco, np.arange(nj))
    S = np.stack([ndi.map_coordinates(S[..., k], np.meshgrid(np.arange(nu), jj, indexing="ij"), order=1) for k in range(3)], 2)
    S = ndi.gaussian_filter(S, (2, 2, 0), mode="nearest")
    di = np.linalg.norm(np.diff(S, axis=0), axis=2) * 1000
    a = np.concatenate([np.zeros((1, S.shape[1])), np.cumsum(di, 0)])
    a -= a[nu // 2]
    return V.Carta(S, a, np.repeat(bs[None], nu, 0), fora=B)


def _lascas(a, lista, semente):
    """Fundo (mm) da borda quebrada em cada posição `a`: lascas largas e tortas, com
    trechos lisos entre elas. lista = [(centro, largura, fundo, torto -1..1)]."""
    out = np.zeros_like(a)
    for c, w, f, t in lista:
        x = (a - c) / (w / 2)
        pico = 0.55 * t
        y = np.where(x < pico, (x + 1) / (1 + pico), (1 - x) / (1 - pico))
        out = np.maximum(out, f * np.clip(y, 0, 1))
    r = V.ruido((len(a),), 5, semente, 2)
    return out + 0.12 * r * (0.4 + (out > 0.3))


def _contorno(topo, baixo, lascas, semente):
    """Contorno fechado: `topo` (aro com moldura, da ponta de trás de baixo à da frente,
    passando por cima) + borda de baixo quebrada. Devolve (polígono, aro)."""
    aro = V.curva(topo, 0.6)
    b = V.curva(baixo, 0.5)
    b = b.copy()
    b[:, 1] -= _lascas(b[:, 0], lascas, semente) * np.sin(np.pi * np.linspace(0.02, 0.98, len(b))) ** 0.25
    return np.vstack([aro, b]), aro


def _placa(c, hs, H_, pol, aro, dentro, espessura, relevo, extra=None, dobra_ferro=None):
    """Osso (campo) + moldura em U (campo) + pontos dos rebites.
    dentro: folga da face de dentro (mm, 2D); relevo: altura somada à face de fora."""
    e = c.contorno(pol)
    d_aro = c.dist(aro)
    sinal = np.where(e < 0, -1.0, 1.0)
    d_baixo = np.where(np.abs(e) < d_aro - 0.5, np.abs(e), 99)          # perto da borda quebrada
    topo = dentro + espessura
    # quebra: a face de fora lasca de viés, com poros
    por = V.ruido(e.shape, 2.2, 5, 2)
    casca = 0.7 * liso(3.5, 0, d_baixo) * (0.6 + 0.6 * por)
    osso = smax(V.lamina(H_, dentro[..., None], (topo + relevo - casca)[..., None]), e[..., None], 0.8)
    if extra is not None:
        osso = extra(osso)
    # moldura: aba de 7 mm em cima, volta por fora e beirada em rolo
    s = sinal * d_aro
    hb = topo + (0 if dobra_ferro is None else dobra_ferro)
    x = s[..., None]
    alma = caixa2(x + 2.4, H_ - (dentro - 1.6 + hb + 2.3)[..., None] / 2, 4.7, ((hb + 2.3 - dentro + 1.6) / 2)[..., None], 1.1)
    rolo = np.hypot(x - 0.6, H_ - (hb + 1.1)[..., None]) - 2.7
    ferro = smin(alma, rolo, 1.6)
    return osso, ferro, e, d_baixo, hb


def _limpar_dentro(densa, c, d_baixo, limite=16, lado=-0.45):
    """Apaga a face de dentro da placa que ninguém vê (longe da borda de baixo)."""
    nf = np.cross(densa.V[densa.F[:, 1]] - densa.V[densa.F[:, 0]], densa.V[densa.F[:, 2]] - densa.V[densa.F[:, 0]])
    nf /= np.linalg.norm(nf, axis=1, keepdims=True) + 1e-12
    q = densa.coord[densa.F].mean(1)
    n = c.normal(q[:, 0], q[:, 1])
    d = ndi.map_coordinates(d_baixo, [q[:, 0], q[:, 1]], order=1, mode="nearest")
    return densa.manter(~(((nf * n).sum(1) < lado) & (d > limite)))


def _marcar(densa, c, mascara, d_baixo, base):
    """Cavidade ganha a fossa (mascara 2D) e a parede da borda quebrada (osso poroso)."""
    i, j, h = densa.coord.T
    am = lambda M: ndi.map_coordinates(np.asarray(M, dtype=float), [i, j], order=1, mode="nearest")  # noqa: E731
    parede = liso(1.6, 0.5, am(d_baixo)) * liso(0.3, -0.6, h - am(base))
    densa.cav = np.clip(np.maximum(np.maximum(densa.cav, am(mascara)), 0.85 * parede), 0, 1)
    return densa


def _no_aro(aro, fr, recuo):
    """Pontos do aro nas frações `fr`, recuados `recuo` mm para dentro."""
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(aro, axis=0), axis=1))])
    out = []
    cen = aro.mean(0)
    for f in fr:
        k = int(np.clip(np.searchsorted(d, f * d[-1]), 2, len(aro) - 3))
        t = aro[k + 2] - aro[k - 2]
        n = np.array([-t[1], t[0]]) / np.linalg.norm(t)
        n = n if n @ (cen - aro[k]) > 0 else -n
        out.append(aro[k] + n * recuo)
    return np.array(out)


def ombreira(m, carta, lado, arm, tris=(1420, 290, 260), tris_ferro=(520, 140, 130)):
    """As 3 placas na pose atual. Devolve [(k, [objetos])]; k = telha."""
    c = carta
    a, b = c.a.astype(np.float32), c.b.astype(np.float32)
    M_O, M_F = mat(m, "osso__placa"), mat(m, "ferro__negro")
    nome = LADOS[lado][1]
    saida, dens = [], []

    # ---------------- placa 1: a omoplata
    H_, hs = c.eixos(3, 58, 0.8)
    topo = [(-88, 148), (-101, 124), (-104, 96), (-98, 62), (-86, 30), (-72, 6), (-46, -2), (-12, 0), (20, 1), (45, 2),
            (64, 7), (79, 28), (90, 56), (97, 90), (93, 116), (84, 128)]
    baixo = [(84, 128), (60, 133), (25, 138), (-10, 141), (-45, 146), (-70, 151), (-88, 148)]
    pol, aro = _contorno(topo, baixo, [(66, 12, 3, 0.6), (31, 27, 8.5, -0.75), (-2, 9, 2.5, 0.4), (-22, 11, 3, -0.6),
                                       (-55, 30, 9, 0.7)], 3)
    e = c.contorno(pol)
    bossa = 21.0 * gauss(b - 78, 40) * gauss(a - 2, 82)                    # ombro cheio: a quina
    # crista: da borda de trás e de dentro até o acrômio, que vira para a frente
    esp = V.curva([(-76, 16), (-50, 34), (-24, 55), (-4, 74), (12, 89)], 0.5)
    dc, tc = c.dist(esp, True)
    corac = c.dist(V.curva([(26, 78), (42, 58), (53, 38), (52, 22)], 0.6), True)
    corac = (3.5 + 4.0 * liso(0.5, 1.0, corac[1])) * gauss(corac[0], 6.0)
    pilar = 5.0 * gauss(c.dist(V.curva([(10, 104), (-20, 114), (-52, 126), (-76, 137)], 0.6)), 8.0) * liso(4, 18, np.abs(e))
    # fossas: a de cima (pequena, na frente) e a de baixo (grande, atrás), cavadas nas duas faces
    funda = 6.5 * liso(-8, -30, e) * liso(3, 22, dc) * liso(134, 112, b)
    dentro = (11.0 + bossa - 0.8 * funda).astype(np.float32)
    fibra = V.ruido(a.shape, (1.8, 24), 11) * 0.30 + V.ruido(a.shape, 9, 12) * 0.35
    relevo = 1.2 * liso(-26, -8, e) - 0.2 * funda + np.maximum(pilar, corac) + fibra * liso(-3, -12, e)
    larg = np.interp(tc, [0, 0.18, 0.55, 0.8, 1], [6.0, 3.0, 3.0, 4.2, 8.0])
    alt = np.interp(tc, [0, 0.15, 0.45, 0.8, 1], [2.5, 7.0, 11.5, 14.5, 14.8])
    g = math.radians(28)                                       # acrômio: laje quadrangular na quina, virada para a frente
    xa, ya = (a - 24) * math.cos(g) + (b - 95) * math.sin(g), -(a - 24) * math.sin(g) + (b - 95) * math.cos(g)
    base = 11.0 + bossa + 4.5

    def espinha(f):
        hh = H_ - (base + alt)[..., None]
        laje = caixa2(dc[..., None], hh - 0.0, (larg)[..., None], 1.8, 1.2)            # beiral: lábio da crista e acrômio
        ha = H_ - (base + 14.6 - 0.0045 * xa ** 2 - 0.012 * np.maximum(ya, 0) ** 2)[..., None]
        acr = smax(caixa2(xa, ya, 20.0, 12.5, 5.0)[..., None], np.abs(ha) - 2.0, 1.4)
        acr = smin(acr, np.hypot(caixa2(xa, ya, 20, 12.5, 5)[..., None] + 1.8, ha - 1.7) - 1.0, 1.0)      # borda engrossada
        alma = np.maximum(dc[..., None] - np.interp(tc, [0, 0.6, 1], [3.5, 2.6, 5.0])[..., None], hh)
        return smin(smin(smin(f, alma, 8.0), laje, 3.0), acr, 3.0)
    osso, ferro, e, dbx, hb = _placa(c, hs, H_, pol, aro, dentro, 4.5, relevo, espinha, dobra_ferro=1.2)
    d = _limpar_dentro(V.malhar(osso, c, hs), c, dbx)
    _marcar(d, c, 0.075 * funda * (0.8 + 0.25 * V.ruido(a.shape, 14, 13)) + 0.25 * liso(16, 4, dc) * liso(2, 6, dc) * liso(-6, -12, e),
            dbx, base)
    dens.append(d)
    o1 = V.reduzir(nome + "_p1", d, tris[0], M_O, carta=c)
    d = V.malhar(ferro, c, hs, alisa=0.5)
    dens.append(d)
    f1 = V.reduzir(nome + "_f1", d, tris_ferro[0], M_F, carta=c)
    pr = _no_aro(aro, (0.035, 0.18, 0.34, 0.5, 0.66, 0.82, 0.965), 3.1)
    saida.append((0, [o1, f1, _rebites(nome + "_r1", c, pr, hb + 1.9, M_F)]))

    # ---------------- placas 2 e 3: telhas
    for k, (b0, b1, lg, dn, es, lsc, sem) in enumerate((
            (124, 175, 88, 5.8, 4.2, [(44, 24, 7, -0.75), (12, 9, 2, 0.4), (-28, 28, 8.5, 0.7), (-55, 9, 2, -0.5)], 7),
            (161, 208, 77, 2.4, 3.4, [(42, 9, 2, 0.55), (13, 29, 8, -0.7), (-41, 15, 4, 0.7)], 9)), 1):
        H_, hs = c.eixos(dn - 5, dn + 14, 0.8)
        arq = lambda x: -10.0 * (x / lg) ** 2                                       # noqa: E731  borda em arco
        topo = [(-lg + 5, b1 + arq(lg - 5)), (-lg, b1 - 14), (-lg + 2, b0 + 12), (-lg + 12, b0 + 1), (-lg * 0.4, b0),
                (lg * 0.4, b0), (lg - 12, b0 + 1), (lg - 2, b0 + 12), (lg, b1 - 14), (lg - 5, b1 + arq(lg - 5))]
        xs = np.linspace(lg - 5, -lg + 5, 9)
        pol, _ = _contorno(topo, [(x, b1 + arq(x)) for x in xs], lsc, sem)
        dentro = np.full(a.shape, dn, np.float32)
        v = np.clip((b - (b0 + 14)) / (b1 - b0 - 14), 0, 1)
        # lâmina de osso: lombo suave, um pouco chata na borda quebrada
        relevo = 1.8 * np.clip(1 - ((v - 0.45) / 0.62) ** 2, 0, 1) + 0.2 * V.ruido(a.shape, (30, 3), 20 + k) * liso(0.0, 0.2, v)
        # moldura só nas laterais visíveis
        lat = [V.curva([(s * (lg - 1), b0 + 11), (s * lg, b1 - 14), (s * (lg - 5), b1 + arq(lg - 5) - 1)], 0.6) for s in (-1, 1)]
        aro2 = np.vstack(lat)
        osso, ferro, e, dbx, hb = _placa(c, hs, H_, pol, aro2, dentro, es, relevo, dobra_ferro=0.6)
        dbx = np.where(b > b0 + 8, dbx, 99)
        d = _limpar_dentro(V.malhar(osso, c, hs), c, dbx, 14)
        _marcar(d, c, 0.35 * liso(b0 + 24, b0 + 14, b), dbx, dentro + es)
        dens.append(d)
        ob = V.reduzir(f"{nome}_p{k + 1}", d, tris[k], M_O, carta=c)
        d = V.malhar(ferro, c, hs, alisa=0.5)
        dens.append(d)
        of = V.reduzir(f"{nome}_f{k + 1}", d, tris_ferro[k], M_F, carta=c)
        pr = np.vstack([_no_aro(q, (0.42, 0.86), 0) * [1, 1] + [-np.sign(q[0, 0]) * 3.1, 0] for q in lat])
        saida.append((k, [ob, of, _rebites(f"{nome}_r{k + 1}", c, pr, hb + 1.9, M_F)]))
    DENSAS[nome] = dens
    return saida


def _rebites(nome, c, ab, altura, material, raio=3.5, alto=2.5, lados=8):
    i, j = c.ij(ab[:, 0], ab[:, 1])
    h = ndi.map_coordinates(np.broadcast_to(altura, c.a.shape).astype(float), [i, j], order=1)
    p, n = c.mundo(i, j, h), c.normal(i, j)
    return V.objeto(nome, [V.rebite(x, y, raio, alto, lados) for x, y in zip(p, n)], material, quina=0.75)


# ==========================================================================
# 2. Cinto
# ==========================================================================
Z_CINTO = 0.958          # centro da faixa (0,933 a 0,983)
MEIA = 25.0              # meia largura do couro
POS_ARGOLAS = {"tinteiro": -160, "cranio": -265, "livro_1": 160, "livro_2": 250}


def carta_cinto(tr, yc):
    """Faixa cônica esticada (casco convexo da cintura) em volta de tudo o que ela aperta.
    a = mm de arco a partir da frente (+ = esquerda dele); b = altura; h = para fora."""
    nt = 360
    th = np.linspace(-math.pi, math.pi, nt + 1)
    bordas = []
    for zs in ((Z_CINTO - 0.025, Z_CINTO - 0.013), (Z_CINTO + 0.013, Z_CINTO + 0.025)):
        P_ = []
        for t in th[:-1]:
            d = Vector((math.sin(t), -math.cos(t), 0))
            rs = [h[0] for h in (tr.ray_cast(Vector((0, yc, z)) + d * 0.6, -d) for z in zs) if h[0] is not None]
            if rs:
                q = max(rs, key=lambda p: (p.xy - Vector((0, yc))).length)
                P_.append((q.x, q.y))
        P_ = np.array(P_)
        # raio do casco convexo em cada direção: menor corte entre as retas de apoio
        fi = np.linspace(-math.pi, math.pi, 720, endpoint=False)
        D = np.stack([np.sin(fi), -np.cos(fi)], 1)
        sup = ((P_ - [0, yc]) @ D.T).max(0)
        E = np.stack([np.sin(th), -np.cos(th)], 1)
        cosd = E @ D.T
        r = np.where(cosd > 0.05, sup[None] / np.maximum(cosd, 0.05), 9).min(1)
        bordas.append(ndi.gaussian_filter1d(r[:-1], 3, mode="wrap"))
    r0, r1 = (np.append(r, r[0]) for r in bordas)
    bs = np.arange(-64, 37, 1.0)
    f = (bs / (2 * 19.0) + 0.5)[None]                      # as medidas valem em b = ±19
    R = r0[:, None] * (1 - f) + r1[:, None] * f
    # casa fina: 1 mm de arco
    n2 = 1000
    tt = np.linspace(-math.pi, math.pi, n2)
    R = np.stack([np.interp(tt, th, R[:, j]) for j in range(R.shape[1])], 1)
    S = np.stack([R * np.sin(tt)[:, None], yc - R * np.cos(tt)[:, None], np.repeat((Z_CINTO + bs / 1000)[None], n2, 0)], 2)
    m = S[:, len(bs) * 64 // 100]
    a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))]) * 1000
    a -= np.interp(0, tt, a)
    return V.Carta(S, np.repeat(a[:, None], len(bs), 1), np.repeat(bs[None], n2, 0), fora=(0, yc, Z_CINTO), alisar_normal=4)


def _ogiva(a, b, a0, a1, mb, raio=1.0):
    """Contorno (distância com sinal) de um arco de claustro deitado: reto em a0,
    bico em a1, meia altura mb."""
    # arcos de centro no eixo oposto: |b| <= mb até o ombro do arco, depois dois círculos
    ombro = a0 + (a1 - a0) * 0.30
    L = a1 - ombro
    Rr = (L * L + mb * mb) / (2 * mb)
    d_arco = np.hypot(np.maximum(a - ombro, 0), np.abs(b) + Rr - mb) - Rr
    return smax(smax(d_arco, np.abs(b) - mb, 0.5), a0 - a, 3.0 * raio)


def cinto(m, ctx, arm):
    M_C, M_F = mat(m, "couro"), mat(m, "ferro__negro")
    yc = ctx.get("yc_cinto", -0.035)
    apoio = [ctx[n] for n in ("tronco", "saia", "escapulario_frente") if ctx.get(n)] or [ctx["corpo"]]
    tr = V.arvore(*apoio)
    c = carta_cinto(tr, yc)
    a_min, a_max = float(c.a[:, 0].min()), float(c.a[:, 0].max())
    RELATORIO["cinto_perimetro_mm"] = round(a_max - a_min)
    couro, ferro = [], []

    # faixa: borda boleada e lábio (o sulco duplo e os furos vão na textura: carta_a, carta_b)
    pf = [(-25, 1.0, .5), (-25, 4.0, 1.0), (-22.8, 5.4, .8), (0, 5.2, .1), (22.8, 5.4, .8), (25, 4.0, 1.0), (25, 1.0, .5)]
    n = 60
    aa = np.linspace(a_min, a_max, n, endpoint=False)
    faixa = V.tira("cinto_faixa", c, aa, pf, M_C, fechada=True)
    # a face de dentro e o trecho sob o painel das costas ninguém vê
    te = V.arvore(ctx["escapulario_costas"]) if ctx.get("escapulario_costas") else None
    _apagar_faces(faixa, lambda p, nn: nn.dot(Vector((p.x, p.y - yc, 0)).normalized()) < -0.6)
    if te:
        _apagar_faces(faixa, lambda p, nn: all(te.ray_cast(p + Vector((dx, 0, 0)), Vector((0, 1, 0)), 0.08)[0] is not None
                                               for dx in (-0.03, 0, 0.03)) and p.y > yc)
    couro.append(faixa)

    # ponta: justa por cima, do meio da fivela até +118, com biqueira em ogiva até +125
    ponta = V.tira("cinto_ponta", c, np.linspace(-24, 112, 10),
                   [(-22, 5.0, .4), (-22, 8.4, 1), (-20.4, 9.4, .8), (20.4, 9.4, .8), (22, 8.4, 1), (22, 5.0, .4)], M_C)
    couro.append(ponta)
    dens = []

    def ferragem(nome, a0, a1, b0, b1, h0, h1, campo, tris, material=M_F, passo=0.7, alisa=0.6, **kw):
        k = c.recorte(a0, a1, b0, b1, passo)
        H_, hs = k.eixos(h0, h1, passo)
        d = V.malhar(campo(k.a[..., None].astype(np.float32), k.b[..., None].astype(np.float32), H_), k, hs, alisa)
        dens.append(d)
        o = V.reduzir(nome, d, tris, material, carta=k, **kw)
        (couro if material is M_C else ferro).append(o)
        return o

    # fivela: arco de claustro deitado, moldura em toro com filete e dois cúspides por dentro
    def fivela(a, b, h):
        fo = _ogiva(a, b, -33, 36, 31, 1.5)
        den = _ogiva(a, b, -25, 25.5, 23, 1.5)
        for s in (-1, 1):                                    # cúspides do trifólio
            den = smax(den, -(np.hypot(a - 5.5, b - s * 26.0) - 7.0), 1.5)
        anel = np.maximum(fo, -den)
        toro = smax(anel, V.lamina(h, 5.2, 11.5 + 0.9 * np.clip(-anel, 0, 4)), 3.2)
        filete = np.hypot(fo + 2.0, h - 13.2) - 1.3
        return smin(toro, filete, 1.4)
    ferragem("fivela", -40, 42, -37, 37, 2, 19, fivela, 580)

    def chapa(a, b, h):                                      # chapa da fivela, com cauda em ogiva dupla e dobra na barra
        x = smax(caixa2(a + 52, b, 18.5, 22, 2.5), -(np.hypot(a + 73.5, b) - 7.5), 1.0)
        base = smax(x, V.lamina(h, 5.2, 8.2), 1.4)
        nerv = np.hypot(x + 3.6, h - 8.2) - 0.8
        dobra = np.maximum(np.hypot(a + 32, h - 9) - 5.4, np.abs(b) - 13)
        return smin(smin(base, nerv, 0.8), dobra, 1.5)
    ferragem("chapa_fivela", -76, -22, -26, 26, 3, 17, chapa, 230)
    ferro.append(_rebites("reb_chapa", c, np.array([(-40, 14.5), (-40, -14.5), (-61, 14.5), (-61, -14.5)]), 8.1, M_F))

    # pino: da barra até o bico do arco, assentado no couro
    ps = np.linspace(-32, 37, 9)
    i, j = c.ij(ps, np.zeros(9))
    vv = V.tubo(c.mundo(i, j, np.array([14.6, 14.4, 13.6, 13.0, 12.8, 13.2, 14.2, 15.3, 15.0])), np.linspace(3.2, 2.1, 9), 6)
    pino = V.objeto("pino", [vv], M_F, quina=0.7)
    ferro.append(pino)

    # biqueira
    def biqueira(a, b, h):
        x = np.maximum(_ogiva(a, b, 80, 128, 23.4, 0.5), 103 - a)
        rec = np.hypot(a - 101, b) - 7.0                     # recorte redondo na boca
        x = smax(x, -rec, 0.8)
        base = smax(x, V.lamina(h, 5.0, 11.2), 1.6)
        return smin(base, np.hypot(x + 2.6, h - 11.2) - 0.8, 0.8)
    ferragem("biqueira", 98, 131, -26, 26, 3, 14, biqueira, 170)
    ferro.append(_rebites("reb_biq", c, np.array([(111, 11.0), (111, -11.0)]), 11.0, M_F, 2.4, 1.8, 7))

    # passadores: couro em +52, ferro em +80
    def passador(centro, meia, h1, bomb, nome, material, tris):
        def f(a, b, h):
            fora = caixa2(b, h - (h1 / 2), 27.6, h1 / 2, 2.6)
            oco = caixa2(b, h - (h1 / 2 - 1.3), 25.2, h1 / 2 - 1.2, 1.5)
            x = np.abs(a - centro) - meia
            return smax(np.maximum(fora - bomb * (1 - ((a - centro) / meia) ** 2), -oco), x, 1.4)
        return ferragem(nome, centro - meia - 3, centro + meia + 3, -31, 31, -1, h1 + 4, f, tris, material)
    passador(54, 7, 12.2, 0.0, "passador_couro", M_C, 80)
    passador(82, 5, 12.4, 1.2, "passador_ferro", M_F, 100)

    # ---------------- argolas em D nas presilhas de couro
    corr = []
    ARGOLAS.clear()
    for nome, pos in POS_ARGOLAS.items():
        def presilha(a, b, h, pos=pos):
            larg = 10.0 + 1.5 * liso(-8, 10, b)
            ponta_ = smax(np.abs(a - pos) - larg, np.hypot((a - pos) * 0.9, b - 1.0) - 14.0, 1.0)
            x = np.where(b > 1.0, ponta_, np.abs(a - pos) - larg)
            frente = np.maximum(V.lamina(h, 5.0, 8.4), -(b + 30))
            volta = np.maximum(np.abs(np.hypot(b + 30.5, h - 3.4) - 3.9) - 1.5, b + 26)
            return smax(smin(frente, volta, 1.5), x, 1.0)
        k = c.recorte(pos - 16, pos + 16, -39, 18, 0.8)
        H_, hs = k.eixos(-4, 13, 0.8)
        d = V.malhar(presilha(k.a[..., None], k.b[..., None], H_), k, hs)
        dens.append(d)
        corr.append(V.reduzir(f"presilha_{nome}", d, 120, M_C, carta=k))
        corr.append(_rebites(f"reb_{nome}", c, np.array([(pos, 6.0), (pos, -15.0)]), 8.2, M_F, 3.5, 2.4, 8))
        # D: barra dentro da presilha, arco embaixo; cai na vertical e encosta na saia
        t = np.linspace(0, math.pi, 9)
        arc = [(pos + 14.5 * math.cos(x), -32.5 - 15.5 * math.sin(x) ** 0.75) for x in t]
        pts = np.array([(pos - 14.5, -30.5), (pos - 5, -30.5), (pos + 5, -30.5), (pos + 14.5, -30.5)] + arc)
        i, j = c.ij(pts[:, 0], pts[:, 1])
        w = c.mundo(i, j, np.full(len(pts), 3.4))
        nn = c.normal(i, j)
        cima = c.mundo(*c.ij([pos], [-30.5]), np.array([3.4]))[0]
        for q in range(len(w)):                              # por fora da saia, 3 mm de ar
            rad = Vector((nn[q][0], nn[q][1], 0)).normalized()
            hit = tr.ray_cast(Vector(w[q]) + rad * 0.15, -rad, 0.3)
            if hit[0] is not None:
                falta = 0.0055 - (Vector(w[q]) - hit[0]).dot(rad)
                if falta > 0 and pts[q][1] < -33:
                    w[q] += np.array(rad) * falta
        corr.append(V.objeto(f"argola_{nome}", [V.tubo(w, 2.5, 5, fechado=True)], M_F, quina=0.55))
        fundo = w[4 + 4]
        ng = Vector(nn[4 + 4]).normalized()
        ARGOLAS[nome] = {"pos": tuple(round(float(x), 5) for x in fundo), "normal": tuple(round(x, 4) for x in ng),
                         "eixo": tuple(round(float(x), 4) for x in cima), "arco_mm": pos, "raio_arame_mm": 2.5,
                         "vao_mm": 24.0, "osso": P + "Hips"}
    DENSAS["cinto_couro"] = dens
    out = {}
    todos = couro + ferro + corr
    V.ao_raios(todos, [tr])
    for n_, obs in (("cinto_couro", couro + ferro), ("cinto_argolas", corr)):
        o = _juntar(obs, n_)
        H.prender(o, arm, P + "Hips")
        out[n_] = o
    return out


# ==========================================================================
# 3. Braçadeira (antebraço direito, em T-pose)
# ==========================================================================

def carta_antebraco(t, arm, inicio=0.022, comp=0.100):
    """a = 0 no dorso (+ = frente), b = 0 na borda do punho, subindo para o cotovelo."""
    b = arm.data.bones[P + "RightForeArm"]
    punho, d = b.tail_local.copy(), (b.head_local - b.tail_local).normalized()
    dorso = Vector((0, 0, 1))
    dorso = (dorso - d * dorso.dot(d)).normalized()
    lado = d.cross(dorso).normalized()
    lado = lado if lado.y < 0 else -lado
    us = np.linspace(-math.pi, math.pi, 73)
    bs = np.arange(-12, comp * 1000 + 13, 4.0)
    R = np.full((len(us), len(bs)), np.nan)
    for j, x in enumerate(bs):
        c = punho + d * (inicio + x / 1000)
        for i, u in enumerate(us):
            q = dorso * math.cos(u) + lado * math.sin(u)
            h = t.ray_cast(c + q * 0.12, -q, 0.12)
            if h[0] is not None:
                R[i, j] = (h[0] - c).dot(q)
    R[:-1] = V.molde(R[:-1], subir=4, alisa=3.2, circular=True)
    R[-1] = R[0]
    nu, nb = 260, 160
    I, Jj = np.meshgrid(np.linspace(0, len(us) - 1, nu), np.linspace(0, len(bs) - 1, nb), indexing="ij")
    Rf = ndi.map_coordinates(R, [I, Jj], order=3, mode="nearest")
    uf, bf = np.linspace(-math.pi, math.pi, nu), np.linspace(bs[0], bs[-1], nb)
    cen = np.array(punho)[None] + np.array(d)[None] * (inicio + bf / 1000)[:, None]
    S = cen[None] + Rf[..., None] * (np.cos(uf)[:, None, None] * np.array(dorso) + np.sin(uf)[:, None, None] * np.array(lado))
    di = np.linalg.norm(np.diff(S, axis=0), axis=2) * 1000
    a = np.concatenate([np.zeros((1, nb)), np.cumsum(di, 0)])
    meio = (a[nu // 2] + a[nu // 2 - 1]) / 2
    return V.Carta(S, a - meio, np.repeat(bf[None], nu, 0), fora=tuple(cen.mean(0)))


def bracadeira(m, ctx, arm):
    M_C, M_F = mat(m, "couro"), mat(m, "ferro__negro")
    t = V.arvore(ctx["corpo"])
    c = carta_antebraco(t, arm)
    a, b = c.a.astype(np.float32), c.b.astype(np.float32)
    meio = np.minimum(np.abs(a[0]), np.abs(a[-1]))[None]               # meia volta em cada altura
    H_, hs = c.eixos(-1, 12, 0.7)
    abre = np.abs(a) - (meio - 6.0)                                    # abertura do cordão (lado de dentro)
    boca = np.abs(b - 50) - 50
    janela = caixa2(a, b - 50, 12, 42, 9)
    borda = np.maximum(np.maximum(boca, abre), -janela)
    pele = 0.2 * V.ruido(a.shape, 14, 51)                             # couro não é tubo de plástico
    osso_ = smax(V.lamina(H_, 1.2, (4.7 + pele)[..., None]), borda[..., None], 1.0)
    rolo = np.maximum(np.hypot(boca[..., None] + 1.4, H_ - 4.4) - 2.3, abre[..., None])
    vira = np.hypot(np.maximum(-janela, abre)[..., None] + 1.8, H_ - 4.6) - 1.5
    vira = np.maximum(vira, boca[..., None])
    couro = smin(smin(osso_, rolo, 1.2), vira, 1.0)
    dens = [V.malhar(couro, c, hs)]
    nf = dens[0]
    d_borda = -borda
    dens[0] = _limpar_dentro(nf, c, d_borda, 7)
    pecas = [V.reduzir("bracadeira_couro", dens[0], 640, M_C, carta=c)]
    # grade: 3 tiras rebitadas, com ponta em folha e nervura, em ponte sobre a janela
    ferro = np.full(H_.shape[:0] + a.shape + (len(hs),), 9.0, np.float32)
    reb = []
    for bk in (20.0, 50.0, 80.0):
        L = float(np.interp(bk, b[0], meio[0])) * 0.42                 # ~150 graus de volta
        x = np.abs(b - bk)
        folha = smax(x - 5.5 - 1.6 * gauss(np.abs(a) - (L - 7), 5.5), np.hypot(np.maximum(np.abs(a) - (L - 7), 0), x) - 7.1, 1.0)
        folha = np.maximum(folha, np.abs(a) - L)
        arco = 1.5 * liso(30, 0, np.abs(a))
        f = smax(V.lamina(H_, (4.4 + arco)[..., None], (7.3 + arco + 0.7 * gauss(x, 1.8))[..., None]), folha[..., None], 1.2)
        ferro = np.minimum(ferro, f)
        reb += [(L - 7, bk), (-L + 7, bk)]
    d = V.malhar(ferro, c, hs, alisa=0.5)
    dens.append(d)
    pecas.append(V.reduzir("bracadeira_grade", d, 450, M_F, carta=c))
    pecas.append(_rebites("reb_brac", c, np.array(reb), 7.4, M_F, 3.25, 2.2, 8))
    # cordão cruzado: 5 cruzamentos entre as duas bordas da abertura
    fios = []
    bk = np.linspace(9, 91, 6)
    for fase in (0, 1):
        pts = []
        for k, y in enumerate(bk):
            s = 1 if (k + fase) % 2 else -1
            x = s * (float(np.interp(y, b[0], meio[0])) - 9.5)
            i, j = c.ij([x], [y])
            pts.append(c.mundo(i, j, np.array([5.6]))[0])
        cen = np.array(pts).mean(0)
        fino = [pts[0]]
        for p, q in zip(pts, pts[1:]):
            i, j = c.ij([0], [50])
            fora = (p + q) / 2 - (np.array(c.S[c.a.shape[0] // 2].mean(0)) + cen) / 2
            fino += [(p + q) / 2 + fora / np.linalg.norm(fora) * (0.0012 + 0.0016 * fase), q]
        fios.append(V.tubo(np.array(fino), 1.4, 5))
    pecas.append(V.objeto("cordao", fios, M_C, quina=0.45))
    DENSAS["bracadeira"] = dens
    V.ao_raios(pecas, [t])
    o = _juntar(pecas, "bracadeira")
    H.prender(o, arm, P + "RightForeArm")
    return {"bracadeira": o}


# ==========================================================================
# 1b. Correias e colchete (pose de costura, sobre a mozeta)
# ==========================================================================

def _carta_faixa(t, eixo, meia=14, voltas=14):
    """Tira de pano sob uma correia. eixo = pontos 3D (m) perto do pano; a tira é medida
    ao longo da normal do pano, de dentro para fora (a cauda do capuz fica por cima)."""
    cen = np.array([0.0, -0.045, 1.25])

    def no_pano(x):                                            # do eixo do tronco para fora
        c0 = Vector((x[0] * 0.55, cen[1], x[2] - 0.05))
        d = (Vector(x) - c0).normalized()
        r = V.raio_max(t, c0, d, 0.4)
        return np.array(c0 + d * r) if r else np.array(x)
    p = V.curva(eixo, 0.004)
    p = np.array([no_pano(x) for x in p])
    ini, fim = p[0].copy(), p[-1].copy()
    for _ in range(voltas):                                    # couro puxado: a linha mais curta sobre o pano
        p = ndi.gaussian_filter1d(p, 4, axis=0, mode="nearest")
        k = np.linspace(0, 1, len(p))[:, None]
        p += (ini - p[0]) * (1 - k) ** 6 + (fim - p[-1]) * k ** 6
        p = np.array([no_pano(x) for x in p])
    p = V.curva(p[:: max(1, len(p) // 10)] if len(p) > 24 else p, 0.004)
    N = np.array([np.array(t.find_nearest(Vector(x))[1]) for x in p])
    N *= np.sign(((p - cen) * N).sum(1, keepdims=True))
    N = ndi.gaussian_filter1d(N, 4, axis=0, mode="nearest")
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    T = np.gradient(p, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    B = np.cross(N, T)
    B /= np.linalg.norm(B, axis=1, keepdims=True)
    bs = np.arange(-meia, meia + 1, 2.0)
    base = p[:, None] + B[:, None] * (bs / 1000)[None, :, None] - N[:, None] * 0.030
    R = np.full(base.shape[:2], np.nan)
    for i in range(len(p)):
        for j in range(len(bs)):
            r = V.raio_max(t, base[i, j], N[i], 0.055)
            if r is not None:
                R[i, j] = r
    R = V.molde(R, subir=3, alisa=1.4)                         # couro esticado: não entra nas pregas
    S = base + N[:, None] * R[..., None]
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]) * 1000
    return V.Carta(S, np.repeat(s[:, None], len(bs), 1), np.repeat(bs[None], len(p), 0), fora=cen, alisar_normal=1.5)


def correias(m, ctx, arm, cantos):
    """Arreio: 2 correias na frente até o colchete, 1 nas costas sob a cauda."""
    if not ctx.get("mozeta"):
        return {}
    M_C, M_F = mat(m, "couro"), mat(m, "ferro__negro")
    t = V.arvore(ctx["mozeta"])                                # pano da frente e das costas (a cauda é do capuz)
    if ctx.get("capuz"):                                       # e a descida do capuz acima da costura, sem a cauda
        t = V.arvore(ctx["mozeta"], ctx["capuz"], filtro_face=lambda me, f: f.center.z < 1.46 and not (f.center.y > 0 and abs(f.center.x) < 0.075))
    pf = [(-11, 0.3, .5), (-11, 2.4, 1), (-9.6, 3.3, .9), (9.6, 3.3, .9), (11, 2.4, 1), (11, 0.3, .5)]
    pecas = []
    zc = 1.330
    for lado, (_, _, sg) in LADOS.items():
        p = cantos[lado]["frente"]
        fim = (sg * 0.013, -0.2, zc)
        m1 = (p[0] * 0.55 + fim[0] * 0.45, p[1] * 0.4 - 0.2 * 0.6, p[2] * 0.45 + zc * 0.55)
        c = _carta_faixa(t, [p, m1, fim])
        L = c.a[-1, 0]
        pecas.append(V.tira(f"correia_{lado}", c, np.linspace(0, L, 11), pf, M_C, base=False))
        pecas += _chapinha(c, 12, M_F, f"chapinha_f{lado}")
    e, d = cantos["Left"]["tras"], cantos["Right"]["tras"]
    zt = 1.36
    c = _carta_faixa(t, [e, (e[0] * 0.55, 0.06, (e[2] + zt) / 2 - 0.006), (0, 0.10, zt), (d[0] * 0.55, 0.06, (d[2] + zt) / 2 - 0.006), d])
    L = c.a[-1, 0]
    pecas.append(V.tira("correia_costas", c, np.linspace(0, L, 18), pf, M_C, base=False))
    pecas += _chapinha(c, 12, M_F, "chapinha_tE") + _chapinha(c, L - 12, M_F, "chapinha_tD")

    # colchete de capa: duas folhas, olhal e gancho
    k = _carta_faixa(t, [(-0.034, -0.2, zc), (0, -0.2, zc), (0.034, -0.2, zc)], 16, 0).recorte(2, 66, -14, 14, 0.6)
    a, b = k.a[..., None] - 34, k.b[..., None]
    H_, hs = k.eixos(1, 15, 0.6)
    s = np.abs(a)
    folha = smin(np.hypot(s - 12.5, b) - 7.6, np.hypot(np.maximum(s - 12.5, 0) * 0.62, b * 1.15) - 6.2, 2.5)
    folha = smin(folha, np.hypot(s - 11, np.abs(b) - 6.2) - 3.6, 1.5)
    f = smax(V.lamina(H_, 2.6, 6.8 - 0.05 * b ** 2), folha, 1.4)
    f = smin(f, np.hypot(np.abs(folha + 2.4), H_ - 6.9) - 0.8, 0.8)
    oh = np.hypot(np.hypot(a + 2.0, b) - 4.3, H_ - 6.0) - 1.5                        # olhal
    gx = np.hypot(b, H_ - 8.8 + 0.10 * np.minimum(a - 2, 0) ** 2) - 1.7              # gancho por dentro do olhal
    gancho = np.maximum(gx, np.abs(a - 2.5) - 6.5)
    f = np.minimum(np.minimum(f, oh), smin(gancho, f, 1.0))
    dd = V.malhar(f, k, hs, 0.5)
    DENSAS["ombreira_correias"] = [dd]
    pecas.append(V.reduzir("colchete", dd, 300, M_F, carta=k))
    V.ao_raios(pecas, [t])
    o = _juntar(pecas, "ombreira_correias")
    pontas = [(P + ld + "Shoulder", Vector(q)) for ld in LADOS for q in cantos[ld].values()]

    def ancora(co):                                            # a ponta anda com a placa; em 60 mm passa ao pano
        return [(n, float(liso(0.070, 0.015, (co - q).length))) for n, q in pontas if (co - q).length < 0.070]
    V.vestir_na_pose(o, ctx["mozeta"], arm, {P + ld + b: P + ld + "Shoulder" for ld in LADOS for b in ("Arm", "ForeArm")}, ancora)
    return {"ombreira_correias": o}


def _chapinha(c, pos, material, nome):
    """Chapa de 24 x 18 mm com 1 rebite na ponta da correia."""
    o = V.tira(nome, c, [pos - 12, pos - 11, pos + 11, pos + 12], [(-9, 3.0, 1), (-9, 4.8, 1), (-8, 5.5, .9), (8, 5.5, .9), (9, 4.8, 1), (9, 3.0, 1)],
               material)
    return [o, _rebites(nome + "_r", c, np.array([(pos, 0.0)]), 5.4, material)]


def _apagar_faces(ob, cond):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if cond(f.calc_center_median(), f.normal)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()


# ==========================================================================
# Montagem
# ==========================================================================

def montar(m, ctx):
    """ctx: arm, corpo, tronco, saia, mozeta, capuz, escapulario_frente, escapulario_costas
    (objetos já pesados; o que faltar cai para a pele + folga), yc_cinto, pose_costura,
    pasta (exporta props/*.glb), ossos=True (cria sec_ombro_*; False = mistura Shoulder/Arm),
    fazer=(ombreiras, cinto, bracadeira). Devolve {peça: objeto} em T-pose, pesados."""
    arm = ctx["arm"]
    fazer = ctx.get("fazer") or ("ombreiras", "cinto", "bracadeira")
    pose = ctx.get("pose_costura") or POSE_COSTURA
    out = {}
    if ctx.get("ossos", True):
        criar_ossos(arm)
    H.pose_descanso(arm)
    H.posar(arm, pose)
    bpy.context.view_layer.update()
    REF_BRACO.update({lado: tuple(_dir_braco(arm, lado)) for lado in LADOS})
    if "ombreiras" in fazer:
        out.update(_ombreiras(m, ctx, arm))
        out.update(correias(m, ctx, arm, CANTOS))
    H.pose_descanso(arm)
    bpy.context.view_layer.update()
    if "bracadeira" in fazer:
        out.update(bracadeira(m, ctx, arm))
    if "cinto" in fazer:
        out.update(cinto(m, ctx, arm))
    bpy.context.view_layer.update()
    for o in out.values():
        _uv(o)
    if ctx.get("pasta"):
        exportar(out, ctx["pasta"], arm)
    for n, o in out.items():
        RELATORIO.setdefault("triangulos", {})[n] = _tris(o)
    return out


def _uv(ob):
    """UVMap em metros (1 unidade = 1 m), como os props; carta_a/carta_b guardam o desenho em mm."""
    ns = [tuple(c.vector) for c in ob.data.corner_normals]
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    if not ob.data.uv_layers:
        ob.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.003, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    me = ob.data
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    t = uv.reshape(-1, 3, 2)
    a2 = np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0])).sum() / 2
    a3 = sum(p.area for p in me.polygons)
    me.uv_layers.active.data.foreach_set("uv", (uv * math.sqrt(a3 / max(a2, 1e-12))).astype(np.float32))
    me.normals_split_custom_set(ns)


def exportar(pecas, pasta, arm):
    """props/<peça>.glb avulsos: sem esqueleto, no descanso, origem no ponto de fixação."""
    pasta = pathlib.Path(pasta) / "props"
    pasta.mkdir(parents=True, exist_ok=True)
    junta = {n: arm.data.bones[P + ld + "Arm"].head_local.copy() for ld, (_, n, _) in LADOS.items()}
    origem = {**junta, "bracadeira": arm.data.bones[P + "RightForeArm"].tail_local.copy(),
              "cinto_couro": Vector((0, 0, Z_CINTO)), "cinto_argolas": Vector((0, 0, Z_CINTO)),
              "ombreira_correias": Vector((0, 0, 1.33))}
    for n, o in pecas.items():
        k = o.copy()
        k.data = o.data.copy()
        k.modifiers.clear()
        k.parent = None
        k.matrix_world = Matrix.Identity(4)
        k.vertex_groups.clear()
        bpy.context.scene.collection.objects.link(k)
        _transformar(k, Matrix.Translation(-origem[n]))
        bpy.ops.object.select_all(action="DESELECT")
        k.select_set(True)
        nome_, o.name = o.name, o.name + "__"
        k.name = nome_
        bpy.ops.export_scene.gltf(filepath=str(pasta / f"{n}.glb"), export_format="GLB", use_selection=True,
                                  export_normals=True, export_skins=False, export_animations=False, export_yup=True)
        bpy.data.objects.remove(k, do_unlink=True)
        o.name = nome_


def _ombreiras(m, ctx, arm):
    pano = [ctx[n] for n in ("mozeta", "capuz") if ctx.get(n)]
    t_pano = V.arvore(*pano) if pano else None
    t_res = V.arvore(*[ctx[n] for n in ("tronco", "corpo") if ctx.get(n)])
    out, telhas, largura = {}, {}, []
    for lado, (_, nome, sg) in LADOS.items():
        J = np.array(arm.pose.bones[P + lado + "Arm"].head)
        c = carta_ombro(t_pano, t_res, J, sg)
        telhas[lado] = ombreira(m, c, lado, arm)
        # cantos onde as correias entram sob a moldura (na pose de costura)
        i, j = c.ij([72, -84], [20, 24])
        q = c.mundo(i, j, np.array([4.0, 4.0]))
        CANTOS[lado] = {n: tuple(float(y) for y in x) for n, x in zip(("frente", "tras"), q)}
        largura.append(max(abs((o.matrix_world @ v.co).x) for o in telhas[lado][0][1] for v in o.data.vertices))
    todos = [o for t in telhas.values() for _, obs in t for o in obs]
    V.ao_raios(todos, [t for t in (t_pano,) if t])
    for lado, t in telhas.items():
        for k, obs in t:
            for o in obs:
                _prender_telha(o, arm, lado, k)
        out[LADOS[lado][1]] = _juntar([o for _, obs in t for o in obs], LADOS[lado][1])
    RELATORIO["largura_entre_ombreiras_m"] = round(sum(largura), 3)
    return out
