"""Pano do Venâncio Cardo (OFFLINE). Rodar:

    python3 personagens/venancio-cardo/simular_pano.py               # cadeia inteira
    python3 personagens/venancio-cardo/simular_pano.py escapulario   # só essas peças

Construção DIRETA pelas fórmulas da referência (criarCapuz, saia e capa): raio medido
do que está embaixo + folga, descendo só abre, pregas desenhadas em cosseno e a
sombra da prega guardada em `pano_prega`. Não há mais Cloth: a simulação encolhia a
barra e apagava a prega. Cadeia de dentro para fora: saia -> escapulário -> manga
esquerda -> capuz + mozeta (um pano só, com a cauda saindo do próprio capuz).

Manga, capuz e mozeta são desenhados na POSE_COSTURA (braços da guarda) e levados ao
descanso pela inversa do skinning; os pesos vão gravados no .npz ("pesos").

Monta corpo, túnica, manga direita e meias como o modelo.py (função `base`). Grava
`pano/<peça>.npz` e `pano/receita.json` (parâmetros, medidas, hash das entradas). O
modelo.py só lê; se o hash não bater, ele avisa. Ver modelo.md, "Pano".
"""
from __future__ import annotations

import json
import math
import pathlib
import random
import sys
import time

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
import bpy  # noqa: E402
import bmesh  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import humano as H  # noqa: E402
import pano as PN  # noqa: E402

P = "mixamorig:"
PASTA = AQUI / "pano"
PECAS_PANO = {"habito_saia", "escapulario", "mozeta", "capuz", "manga_esquerda"}
ORDEM = ("habito_saia", "escapulario", "manga_esquerda", "mozeta", "capuz")
FONTES = (pathlib.Path(__file__).resolve(), AQUI.parents[1] / "estudio" / "pano.py")

# ---- camadas justas (casca) — as mesmas no modelo.py ----
TUNICA_AFAST = 0.0045        # design: túnica justa 4–5 mm
MANGA_D_AFAST = 0.0055       # 1 mm por fora da túnica na sobreposição da cava
MEIAS_AFAST = 0.0035
# ---- cinto ----
Z_CINTO, R_CORDA, CINTO_YC, N_CINTO = 1.0, 0.013, -0.035, 72
# ---- espessuras do pano (fino: 2–4 mm, guia + Diretor) ----
ESP = {"habito_saia": 0.0035, "escapulario": 0.003, "mozeta": 0.003, "capuz": 0.003, "manga_esquerda": 0.003}
BORDAS = (0.016, 0.009, 0.004)        # linhas do debrum (4,5 mm·exp(-(d/5 mm)²)) e do sulco (16 mm)
MATS = {"habito_saia": ["habito", "habito__avesso"],
        "escapulario": ["tinta_preta", "tinta_preta"],
        "mozeta": ["cinza_mortalha__la", "cinza_mortalha__avesso"],
        "capuz": ["cinza_mortalha__la", "tinta_preta"],
        "manga_esquerda": ["habito", "habito__avesso"]}


def log(*a):
    print("[pano]", *a, flush=True)


def suave(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def grupo_peso(corpo, osso):
    g = corpo.vertex_groups.get(osso)
    w = [0.0] * len(corpo.data.vertices)
    if g is None:
        return w
    for v in corpo.data.vertices:
        for e in v.groups:
            if e.group == g.index:
                w[v.index] = e.weight
    return w


# ==========================================================================
# Base comum (simular_pano.py e modelo.py): olhos, túnica, manga direita e meias
# ==========================================================================

def ajustar_olhos(corpo):
    """Olhos acesos mais visíveis sob o capuz (Diretor, render #6): globos 12%
    maiores e 1,5 mm à frente. Fica aqui porque muda o corpo, e o hash das
    entradas do pano é calculado sobre ele."""
    olhos = {i for p in corpo.data.polygons if p.material_index == 1 for i in p.vertices}
    for sx in (1, -1):
        ids = [i for i in olhos if corpo.data.vertices[i].co.x * sx > 0]
        c = sum((corpo.data.vertices[i].co for i in ids), Vector()) / len(ids)
        for i in ids:
            v = corpo.data.vertices[i]
            v.co = c + (v.co - c) * 1.12 + Vector((0, -0.0015, 0))
    corpo.data.update()


def base(corpo, arm, mat_habito):
    """Cascas justas de baixo (camadas 1 e 3) e as zonas do corpo. Chame logo
    depois de criar_humano + tpose, antes de qualquer outra mudança no corpo."""
    CO = [v.co.copy() for v in corpo.data.vertices]
    W_CAB = grupo_peso(corpo, P + "Head")
    XE_D = arm.data.bones[P + "RightForeArm"].head_local.x
    XE_E = arm.data.bones[P + "LeftForeArm"].head_local.x
    XW_E = arm.data.bones[P + "LeftHand"].head_local.x
    z_cheio = H.zona(corpo, H.OSSOS_TRONCO + [P + "LeftArm", P + "LeftForeArm", P + "RightArm", P + "Neck"],
                     zmin=0.86)
    z_cheio = {i for i in z_cheio if CO[i].z <= 1.49 and W_CAB[i] < 0.3 and CO[i].x > XE_D + 0.04}
    # manga direita: o braço direito da costura do ombro até 4 cm acima do cotovelo
    z_manga_d = H.zona(corpo, [P + "RightArm"], limite=0.5) & z_cheio
    viz = {}
    for e in corpo.data.edges:
        a, b = e.vertices
        viz.setdefault(a, set()).add(b)
        viz.setdefault(b, set()).add(a)
    miolo = {i for i in z_manga_d if viz.get(i, set()) <= z_manga_d}
    z_tronco = z_cheio - miolo                # 1 anel de sobreposição na cava (sem fresta)
    z_pernas = H.zona(corpo, H.OSSOS_PERNAS + [P + "Hips"], zmin=0.075, zmax=0.90)

    meias = H.casca(corpo, "meias", mat_habito, z_pernas, afastamento=MEIAS_AFAST)
    tronco = H.casca(corpo, "habito_tronco", mat_habito, z_tronco, afastamento=TUNICA_AFAST)
    bm = bmesh.new()
    bm.from_mesh(tronco.data)
    vs = [v for v in bm.verts if not v.is_boundary]
    for _ in range(2):                       # lã não marca músculo
        bmesh.ops.smooth_vert(bm, verts=vs, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    for v in bm.verts:                        # antebraço esquerdo: folga sobe contínua até ~7 mm no punho
        if v.co.x > XE_E:
            v.co += v.normal * 0.003 * suave(XE_E, XW_E, v.co.x)
    bm.to_mesh(tronco.data)
    bm.free()
    H.afastar(tronco, [corpo], folga=0.004)

    manga_d = H.casca(corpo, "manga_direita", mat_habito, z_manga_d, afastamento=MANGA_D_AFAST)
    rnd = random.Random(23)
    fases = [rnd.uniform(0, 6.28) for _ in range(3)]
    for v in manga_d.data.vertices:           # borda crua levemente irregular (±6 mm)
        if v.co.x < XE_D + 0.07:
            a = math.atan2(v.co.z - 1.379, v.co.y + 0.016)
            v.co.x += 0.006 * (0.6 * math.sin(3 * a + fases[0]) + 0.4 * math.sin(7 * a + fases[1])) \
                * suave(XE_D + 0.07, XE_D + 0.045, v.co.x)
    manga_d.data.update()
    h = PN.hash_geometria(corpo, tronco, manga_d, meias)
    return dict(tronco=tronco, manga_d=manga_d, meias=meias, z_tronco=z_tronco, z_manga_d=z_manga_d,
                z_pernas=z_pernas, CO=CO, W_CAB=W_CAB, XE_D=XE_D, hash_geo=h)


def hash_entradas(hash_geo):
    return PN.hash_dados({"geo": hash_geo, "fontes": PN.hash_arquivos(*FONTES)})


# ==========================================================================
# Cinto (anel da corda): o mesmo cálculo no modelo.py
# ==========================================================================

def anel_cinto(t):
    """Raio do anel da corda a cada 5° (0 = frente, + = esquerda), por fora de tudo o
    que está em `t` (BVH) na altura do cinto."""
    rs = []
    for k in range(N_CINTO):
        a = 2 * math.pi * k / N_CINTO
        d = Vector((math.sin(a), -math.cos(a), 0))
        r = 0.12
        for z in (Z_CINTO - R_CORDA, Z_CINTO, Z_CINTO + R_CORDA):
            hit = t.ray_cast(Vector((0, CINTO_YC, z)) + d * 0.6, -d)[0]
            if hit is not None:
                r = max(r, Vector((hit.x, hit.y - CINTO_YC, 0)).length)
        rs.append(r + R_CORDA * 0.8)
    return [(rs[k - 1] + 2 * rs[k] + rs[(k + 1) % N_CINTO]) / 4 for k in range(N_CINTO)]


def ponto_anel(rs, a, dr=0.0, z=Z_CINTO):
    k = (a % (2 * math.pi)) / (2 * math.pi) * N_CINTO
    k0 = int(k) % N_CINTO
    f = k - int(k)
    r = rs[k0] * (1 - f) + rs[(k0 + 1) % N_CINTO] * f + dr
    return Vector((r * math.sin(a), CINTO_YC - r * math.cos(a), z))


Z_COURO = (0.933, 0.983)     # faixa do cinto de couro (armadura-v3.md §2), 5 mm de espessura


def couro_costas(t, nome="_couro_col"):
    """Faixa do cinto de couro nas costas: o escapulário de trás passa por cima dela."""
    verts, faces = [], []
    angs = [math.radians(a) for a in range(80, 281, 5)]
    for a in angs:
        d = Vector((math.sin(a), -math.cos(a), 0))
        r = 0.12
        for z in (Z_COURO[0], 0.958, Z_COURO[1]):
            hit = t.ray_cast(Vector((0, CINTO_YC, z)) + d * 0.6, -d)[0]
            if hit is not None:
                r = max(r, Vector((hit.x, hit.y - CINTO_YC, 0)).length)
        for z in Z_COURO:
            verts.append(Vector((0, CINTO_YC, z)) + d * (r + 0.006))
    for i in range(len(angs) - 1):
        faces.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    ob = PN.malha(nome, verts, faces)
    PN.orientar_normais(ob, lambda c: Vector((0, CINTO_YC, c.z)))
    return ob


def corda_costas(rs, nome="_corda_col"):
    """Tubo da corda só nas costas (|a| > 80°): colisor do escapulário de trás, que
    passa POR CIMA dela."""
    verts, faces, lados = [], [], 8
    angs = [math.radians(a) for a in range(80, 281, 5)]
    for a in angs:
        c = ponto_anel(rs, a)
        rad = Vector((math.sin(a), -math.cos(a), 0))
        for k in range(lados):
            b = 2 * math.pi * k / lados
            verts.append(c + (rad * math.cos(b) + Vector((0, 0, 1)) * math.sin(b)) * R_CORDA)
    for i in range(len(angs) - 1):
        for k in range(lados):
            p, q = i * lados + k, i * lados + (k + 1) % lados
            faces.append((p, q, q + lados, p + lados))
    ob = PN.malha(nome, verts, faces)
    PN.orientar_normais(ob, lambda c: ponto_anel(rs, math.atan2(c.x, -(c.y - CINTO_YC))))
    return ob


# ==========================================================================
# Utilitários desta cadeia
# ==========================================================================

def material(m, nome):
    if nome not in m:
        mm = bpy.data.materials.get(nome)
        if mm is None:
            mm = m[nome.split("__")[0]].copy()
            mm.name = nome
        m[nome] = mm
    return m[nome]


def relatorio_folha(ob, abaixo):
    """Embolo da folha e penetração (mm, nº de vértices dentro) contra as camadas de baixo."""
    emb = PN.embolo(ob)
    co = PN.coords(ob, avaliado=False)
    pen = {}
    for nome, alvo in abaixo.items():
        if alvo.name in PECAS_PANO:
            pen[nome] = PN.penetracao_folha(co, alvo, 0.05)
        else:
            pen[nome] = PN.penetracao(co, PN.arvore(alvo), 0.05)
    return {"embolo_pct": round(emb[0], 2), "embolo_dot05_pct": round(emb[1], 1), "penetracao_mm": pen}


def penetracao_interna(ob, abaixo):
    """Penetração da folha de DENTRO (avesso) depois da espessura."""
    me = ob.data
    fo = PN.folhas(ob)
    vs = sorted({i for p, f in zip(me.polygons, fo) if f == PN.FOLHA_DENTRO for i in p.vertices})
    co = PN.coords(ob, avaliado=False)[vs]
    return {nome: (PN.penetracao_folha(co, alvo, 0.05) if alvo.name in PECAS_PANO
                   else PN.penetracao(co, PN.arvore(alvo), 0.05)) for nome, alvo in abaixo.items()}


def relevo_debrum(ob, aceitar, extra=None):
    """Relevo da folha de fora: debrum + sulco de pesponto nas bordas aceitas e,
    opcional, `extra(i, co, st, m) -> m` (vinco da costura das costas)."""
    d = PN.distancia_borda(ob, aceitar)
    r = PN.perfil_debrum(d)
    if extra is not None:
        co = PN.coords(ob, avaliado=False)
        st = PN.ler_st(ob)
        mm = PN.ler_attr(ob, "pano_m", 2)
        per = PN.ler_attr(ob, "pano_perim")
        for i in range(len(r)):
            r[i] += extra(i, co[i], None if st is None else st[i], None if mm is None else mm[i],
                          None if per is None else per[i])
    return r


def borda_barra(ob, tol=1e-4):
    """Aceita só as arestas da última linha de cada coluna (barra/boca)."""
    st = PN.ler_st(ob)
    fim = {}
    for s, t in st:
        k = round(float(s), 5)
        fim[k] = max(fim.get(k, 0.0), float(t))

    def aceitar(a, b, sa, sb):
        return all(abs(float(x[1]) - fim.get(round(float(x[0]), 5), 9)) < tol for x in (sa, sb))
    return aceitar


# ==========================================================================
# 1. Saia em godê
# ==========================================================================

SAIA = dict(NC=168, NR=60, Z0=1.058, Z_CINTA=0.925, Z_FRENTE=0.050, Z_COSTAS=0.032, RX=0.298, RY=0.281, Y_BARRA=0.0,
            N_PREGAS=14, FASE=math.pi, AMP=0.034, folga_cos=0.0035, folga=0.034, franzido=0.0016,
            cortes=[(0.357, 0.16), (0.643, 0.13)])        # (s, comprimento m): atrás, no fundo de uma prega
YC_SAIA = -0.02


def tabela_raios(objs, zs, na=72, yc=YC_SAIA, meia=0.014, xmax=0.33):
    """Alcance (raio) do que está por baixo, por ângulo e altura, com os vales cheios
    (a tabela `raios` da referência). a = 0 na frente, + para a esquerda."""
    co = np.vstack([PN.coords(o, False) for o in objs])
    co = co[np.abs(co[:, 0]) < xmax]
    ang = np.arctan2(co[:, 0], -(co[:, 1] - yc)) % (2 * np.pi)
    rho = np.hypot(co[:, 0], co[:, 1] - yc)
    k = (ang / (2 * np.pi) * na).astype(int) % na
    T = np.zeros((len(zs), na))
    for i, z in enumerate(zs):
        sel = np.abs(co[:, 2] - z) < meia
        np.maximum.at(T[i], k[sel], rho[sel])
        # vales cheios: casco convexo da fatia
        x, y = co[sel][:, 0], co[sel][:, 1] - yc
        if len(x):
            aa = (np.arange(na) + 0.5) / na * 2 * np.pi
            nn = np.stack([np.sin(aa), -np.cos(aa)], 1)
            sup = (np.stack([x, y], 1) @ nn.T).max(0)
            cd = nn @ nn.T
            T[i] = np.where(cd > 1e-3, sup[None] / np.maximum(cd, 1e-3), 9).min(1)
    return T


def folga_radial(ob, alvos, minimo=None, z_max=9.0):
    """Folga horizontal, do eixo da saia para fora, entre o pano e o que está por
    dentro (raio vindo de fora: a normal da pele engana no vão entre as nádegas).
    Com `minimo`, afasta quem estiver mais perto. Devolve (movidos, menor folga em mm)."""
    t = PN.arvore(*alvos)
    n, pior = 0, 9.0
    for v in ob.data.vertices:
        d = Vector((v.co.x, v.co.y - YC_SAIA, 0))
        r = d.length
        if v.co.z > z_max or r < 1e-6:
            continue
        d /= r
        hit = t.ray_cast(Vector((0, YC_SAIA, v.co.z)) + d * 0.6, -d, 0.6)[0]
        if hit is None:
            continue
        rh = Vector((hit.x, hit.y - YC_SAIA, 0)).length
        if abs(hit.x) > 0.34:                       # mão ou braço em T-pose não contam
            continue
        if minimo is not None and r < rh + minimo:
            v.co += d * (rh + minimo - r)
            r = rh + minimo
            n += 1
        pior = min(pior, r - rh)
    ob.data.update()
    return n, round(pior * 1000, 1)


def sim_saia(ctx):
    """Saia em godê com as pregas DESENHADAS (referência: saia do manto e capa).
    Uma cinta justa e franzida (~8 cm, onde ficam o cinto e a corda); dali para
    baixo r = maior(raio medido do que está embaixo + folga, cone do godê), que
    descendo só abre, + AMP·f·(1 + dobra), dobra = cos(N·a). Construção direta: a
    simulação encolhia a barra e não acrescentava nada à prega."""
    c = SAIA
    corpo, tronco, meias = ctx["corpo"], ctx["tronco"], ctx["meias"]
    zs = np.linspace(c["Z0"] + 0.005, 0.03, 70)
    T0 = tabela_raios([corpo, tronco, meias], zs)
    n_a = T0.shape[1]
    i_c = int(np.argmin(np.abs(zs - c["Z_CINTA"])))
    # em cima o pano franzido nasce DE DENTRO da túnica (mesma lã): sem beirada solta acima da corda
    TB = T0 + np.array([c["folga_cos"] - 0.0065 * suave(1.040, c["Z0"], z) for z in zs])[:, None]
    for i in range(i_c + 1, len(zs)):
        f = suave(c["Z_CINTA"] + 0.01, c["Z_CINTA"] - 0.15, zs[i])
        extra = 0.016 * np.maximum(0, np.cos((np.arange(n_a) + 0.5) / n_a * 2 * np.pi)) * math.exp(-((zs[i] - 0.78) / 0.13) ** 2)
        TB[i] = np.maximum(T0[i] + c["folga_cos"] + (c["folga"] - c["folga_cos"] + extra) * f, TB[i - 1] + 0.0008)
    # dali à barra o pano cai em linha reta: casco de cima do perfil (raio por altura) de
    # cada coluna, com o raio do godê na barra; sem isso o quadril marcava uma quina
    ang_a = (np.arange(n_a) + 0.5) / n_a * 2 * np.pi
    TB[-1] = np.maximum(TB[-1], 1 / np.sqrt((np.sin(ang_a) / c["RX"]) ** 2 + (np.cos(ang_a) / c["RY"]) ** 2))
    for k in range(n_a):
        h = _casco_superior([(-float(z_), float(r_)) for z_, r_ in zip(zs[i_c:], TB[i_c:, k])])
        TB[i_c:, k] = np.interp(-zs[i_c:], [q[0] for q in h], [q[1] for q in h])
    for _ in range(8):
        TB = 0.25 * np.roll(TB, 1, 1) + 0.5 * TB + 0.25 * np.roll(TB, -1, 1)
        TB[1:-1] = 0.25 * TB[:-2] + 0.5 * TB[1:-1] + 0.25 * TB[2:]

    def raio_min(a, z):
        x = a % (2 * math.pi) / (2 * math.pi) * n_a - 0.5
        k0 = int(math.floor(x))
        f = x - k0
        i = min(max((zs[0] - z) / (zs[0] - zs[-1]) * (len(zs) - 1), 0), len(zs) - 1.001)
        i0 = int(i)
        g = i - i0
        return ((1 - g) * ((1 - f) * TB[i0, k0 % n_a] + f * TB[i0, (k0 + 1) % n_a])
                + g * ((1 - f) * TB[i0 + 1, k0 % n_a] + f * TB[i0 + 1, (k0 + 1) % n_a]))

    def dobra(z, s):
        """(1 + dobra)/2, peso local da prega (0 na cinta, 1 na barra) e franzido da
        cinta. O escapulário aperta as pregas do meio da frente e das costas."""
        a = 2 * math.pi * s
        cr = float(crista(c["N_PREGAS"] * a + c["FASE"] + 0.10 * math.sin(2 * a), 0.60))
        f = min(1.0, max(0.0, (c["Z_CINTA"] + 0.010 - z) / (c["Z_CINTA"] - 0.05)))
        meio = 1 - 0.40 * math.exp(-(math.sin(a) / 0.40) ** 4) * suave(0.30, 0.62, z)
        franz = suave(c["Z0"], 1.018, z) * suave(c["Z_CINTA"] - 0.05, c["Z_CINTA"], z)
        abre = 0.26 * suave(c["Z_CINTA"] + 0.005, c["Z_CINTA"] - 0.065, z) + 0.74 * f ** 0.9      # nasce no cinto
        return cr, abre * meio, franz, float(crista(4 * c["N_PREGAS"] * a, 1.0))

    def pos0(t, s, lado):
        a = 2 * math.pi * s
        z1 = c["Z_COSTAS"] + (c["Z_FRENTE"] - c["Z_COSTAS"]) * (0.5 + 0.5 * math.cos(a))
        z = c["Z0"] + (z1 - c["Z0"]) * t
        f = min(1.0, max(0.0, (c["Z_CINTA"] - z) / (c["Z_CINTA"] - z1)))
        rm = raio_min(a, z)
        r = rm
        cr, w, fz, cf = dobra(z, s)
        r += c["AMP"] * w * 2 * cr + 2 * c["franzido"] * fz * cf
        return Vector((r * math.sin(a), YC_SAIA + c["Y_BARRA"] * f - r * math.cos(a), z))

    tp = PN.TuboPano("habito_saia", c["NR"], c["NC"], pos0)
    tp.capturar()
    r_ = np.hypot(tp.D[-1, :, 0], tp.D[-1, :, 1] - YC_SAIA)
    n_ = c["NC"] // c["N_PREGAS"]
    amp1 = float(np.median((lambda d: d.max(1) - d.min(1))(r_.reshape(-1, n_))) * 1000)
    # ---- malha leve: barra limpa, 2 cortes reais
    comp = tp.comprimento()
    cortes = [(round(s * 112) / 112, 1 - L / comp) for s, L in c["cortes"]]
    rr = random.Random(1348)
    gs = {s0: (PN.abertura(rr, tt, 0.0012), PN.abertura(rr, tt, 0.0012)) for s0, tt in cortes}
    m = ctx["m"]
    # linhas: 5 na cinta e na saída das pregas, 9 daí à barra, 3 do debrum
    u_z = lambda z: (c["Z0"] - z) / (c["Z0"] - c["Z_FRENTE"])  # noqa: E731
    us = [0.0] + [u_z(z) for z in (1.044, 1.024, 0.985, 0.930, 0.905, 0.880)] \
        + list(np.linspace(u_z(0.840), 1 - 0.030 / comp, 8)) + [1 - d / comp for d in sorted(BORDAS, reverse=True)] + [1.0]
    ob = PN.malha_leve(tp, "habito_saia", [k / 112 for k in range(112)], us,
                       rasgos_g=gs, mats=[material(m, n) for n in MATS["habito_saia"]], cortes=cortes)
    PN.orientar_normais(ob, lambda q: Vector((0, -0.02, q.z)))
    n_proj, _f = folga_radial(ob, [corpo, tronco, meias], ESP["habito_saia"] + 0.0025, z_max=1.018)
    st = PN.ler_st(ob)
    co_ = PN.coords(ob, False)
    gravar_prega(ob, [1 - max(w * (1 - cr), 0.45 * fz * (1 - cf)) for cr, w, fz, cf in
                      (dobra(float(q[2]), float(s)) for (s, _t), q in zip(st, co_))])
    emb = PN.embolo(ob)
    rel = {"embolo_pct": round(emb[0], 2), "embolo_dot05_pct": round(emb[1], 1),
           "folga_radial_mm": {n: folga_radial(ob, [o], None, z_max=1.018)[1] for n, o in
                               (("tunica", tronco), ("meias", meias))}}
    rel.update(projetados=n_proj, pregas=c["N_PREGAS"], prega_da_barra_crista_a_vale_mm=round(amp1, 1))
    rel["perna_fora_tpose"] = perna_fora_peca(ob, meias)

    def vinco(i, co, st, mm, per):           # costura do meio das costas (s = 0,5), abaixo do cós
        if st is None or per is None:
            return 0.0
        dx = abs(float(st[0]) - 0.5) * float(per)
        return -0.0015 * math.exp(-(dx / 0.008) ** 2) * suave(0.06, 0.12, float(st[1]))
    relevo = relevo_debrum(ob, borda_barra(ob), vinco)
    at = ob.data.attributes.new("pano_barra", "FLOAT", "POINT")
    at.data.foreach_set("value", PN.ler_attr(ob, "pano_borda"))
    PN.espessura(ob, ESP["habito_saia"], 1, relevo)
    xs = PN.coords(ob, avaliado=False)
    rel["largura_barra_m"] = round(float(np.ptp(xs[xs[:, 2] < 0.12][:, 0])), 3)
    cz = xs[np.abs(xs[:, 2] - 1.0) < 0.03]
    rel["largura_cinta_m"] = round(float(np.ptp(cz[:, 0])), 3)
    rel["barra_z_frente_tras"] = [round(float(xs[xs[:, 1] < -0.1][:, 2].min()), 3),
                                  round(float(xs[xs[:, 1] > 0.1][:, 2].min()), 3)]
    bpy.data.objects.remove(tp.ob, do_unlink=True)
    return ob, rel, {"comprimento_m": round(comp, 3), "cortes": cortes}


# A saia mantém o cone em A: o cós na pele do cinto, daí para baixo quase tudo no
# quadril (e nos sec_barra do Animador), com a coxa puxando de leve e por igual.
# O mesmo dicionário é o alvo das molas sec_barra (modelo.py passa ao animacao.py).
PESOS_SAIA = dict(z_topo=0.95, z_solta=0.50, largura=0.20, tras=0.45, y_centro=-0.02,
                  z_joelho=0.50, canela=0.0, canela_tras=0.0, forca=0.28)


def pesar_saia(ob, corpo):
    """Cós com os pesos da pele do cinto (z > 0,99), que passam ao Hips/coxas de PESOS_SAIA."""
    H.vestir(ob, corpo)
    cos_ = [{ob.vertex_groups[e.group].name: e.weight for e in v.groups} for v in ob.data.vertices]
    H.pesos_saia(ob, **PESOS_SAIA)
    for v, w0 in zip(ob.data.vertices, cos_):
        k = suave(0.965, 1.005, v.co.z)
        if k <= 0:
            continue
        w1 = {ob.vertex_groups[e.group].name: e.weight for e in v.groups}
        for n in set(w0) | set(w1):
            g = ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)
            g.add([v.index], k * w0.get(n, 0) + (1 - k) * w1.get(n, 0), "REPLACE")
    H._limpa_grupos_vazios(ob)


def perna_fora_peca(ob, meias, eixo=(0.0, -0.01), pernas=None):
    """Perna fora do pano (folha de fora), por raio a partir do eixo vertical;
    abaixo da barra + 3 cm não conta (o pé passa por baixo)."""
    me = ob.data
    co = PN.coords(ob, avaliado=False)
    fo = PN.folhas(ob)
    faces = [tuple(p.vertices) for p in me.polygons if fo is None or fo[p.index] == PN.FOLHA_FORA]
    ang = np.arctan2(co[:, 0] - eixo[0], -(co[:, 1] - eixo[1]))
    zb = np.full(72, 9.0)
    k = ((ang + np.pi) / (2 * np.pi) * 72).astype(int) % 72
    np.minimum.at(zb, k, co[:, 2])

    def z_barra(x, y):
        a = math.atan2(x - eixo[0], -(y - eixo[1]))
        return float(zb[int((a + math.pi) / (2 * math.pi) * 72) % 72])
    pernas = PN.coords(meias) if pernas is None else pernas
    n, pior = PN.perna_fora(pernas, co, faces, perto=0.04, eixo=eixo, z_barra=z_barra)
    return {"pontos": n, "pior_mm": pior}


# ==========================================================================
# 2. Escapulário (frente e costas numa faixa só, com a abertura do pescoço)
# ==========================================================================

ESCAP = dict(LF=0.27, LT=0.225, z_frente=0.45, z_costas=0.235, folga=0.014, NC=25, passo=0.015,
             AMP_F=0.016, AMP_T=0.017, N_F=3.0, N_T=2.5, cinta=0.0925, raio_quina=0.02)


def _casco_superior(pts):
    """Casco convexo superior de pontos (y, z), ordenado em y."""
    pts = sorted(set(pts))
    h = []
    for p in pts:
        while len(h) >= 2 and ((h[-1][0] - h[-2][0]) * (p[1] - h[-2][1])
                               - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0])) >= 0:
            h.pop()
        h.append(p)
    return h


def _reamostrar(pl, n):
    L = [0.0]
    for i in range(1, len(pl)):
        L.append(L[-1] + (pl[i] - pl[i - 1]).length)
    out = []
    for i in range(n):
        s = L[-1] * i / (n - 1)
        j = max(1, next((k for k in range(1, len(L)) if L[k] >= s - 1e-12), len(L) - 1))
        u = (s - L[j - 1]) / max(1e-12, L[j] - L[j - 1])
        out.append(pl[j - 1].lerp(pl[j], u))
    return out, L[-1]


def sim_escapulario(ctx):
    """Frente e costas numa faixa só. Cada altura vê o que está por baixo (túnica,
    saia pregueada, corda) e o painel passa ESTICADO por cima (casco na horizontal:
    não copia a prega da saia); por cima disso vêm as dobras desenhadas: 2 a 3
    compridas abaixo da cinta e um franzido curto onde a corda aperta."""
    c = ESCAP
    corpo, tronco, saia, meias = ctx["corpo"], ctx["tronco"], ctx["habito_saia"], ctx["meias"]
    rs = anel_cinto(PN.arvore(tronco, saia))
    corda = corda_costas(rs)
    couro = couro_costas(PN.arvore(tronco, saia))
    arv = PN.arvore(corpo, tronco, saia, corda, couro)
    arv_f = PN.arvore(corpo, tronco, saia)
    co_cs = np.vstack([PN.coords(corpo, False), PN.coords(tronco, False)])
    NC = c["NC"]
    ss = np.linspace(-1, 1, NC)                    # -1 = lado direito (-x), +1 = esquerdo

    def meia_larg(z, lado):
        L = c["LF"] if lado > 0 else c["LT"]
        alto = suave(1.30, 1.44, z)                  # no ombro as duas têm a mesma largura
        L = L + (c["LF"] - L) * alto
        aperto = (suave(1.09, 1.01, z) * suave(0.853, 0.933, z) if lado > 0 else 0.0)      # corda e cinto
        return L / 2 * (1 - c["cinta"] * aperto)

    def esticado(z, lado):
        """y do painel em cada coluna: casco (na horizontal) do que está por baixo."""
        X = ss * meia_larg(z, lado)
        xs_ = np.linspace(-meia_larg(z, lado) - 0.01, meia_larg(z, lado) + 0.01, 41)
        ys = []
        for x in xs_:
            v = []
            for dz in (-0.012, 0.0, 0.012):
                hit = (arv_f if lado > 0 else arv).ray_cast(Vector((x, -1.0 * lado, z + dz)), Vector((0, lado, 0)), 2.0)[0]
                if hit is not None:
                    v.append(-hit.y * lado)           # para fora = maior
            ys.append(max(v) if v else None)
        if all(y is None for y in ys):
            return X, None
        pts = [(float(a), b) for a, b in zip(xs_, ys) if b is not None]
        h = _casco_superior(pts)
        return X, np.interp(X, [q[0] for q in h], [q[1] for q in h])

    def dobras(s, z, lado):
        """(deslocamento para fora, prega 0..1)."""
        if lado > 0:
            am = c["AMP_F"] * suave(Z_COURO[0], 0.66, z)
            cr = float(crista(math.pi * c["N_F"] * s, 0.65))
            fr = 0.0035 * suave(1.075, 1.01, z) * suave(0.86, 0.94, z)
            pf_ = 0.0
        else:
            am = c["AMP_T"] * suave(1.02, 0.55, z)
            cr = float(crista(math.pi * c["N_T"] * s - 0.9, 0.7))
            fr = 0.0025 * math.exp(-((z - 1.02) / 0.08) ** 2)
            pf_ = 1.0
        # o meio das costas fica mais liso (a coluna de vértebras assenta ali)
        am *= 1 - 0.35 * pf_ * math.exp(-(s / 0.35) ** 2)
        cf = float(crista(math.pi * 5.5 * s + 0.3, 0.8))
        kf, km = fr / 0.0035, am / max(c["AMP_F"], c["AMP_T"])
        return 2 * am * cr + 2 * fr * cf, 1 - max(km * (1 - cr), 0.8 * kf * (1 - cf))

    lados = {}
    for lado, z_fim in ((1, c["z_frente"]), (-1, c["z_costas"])):
        zs = np.arange(1.25, z_fim - 0.011, -0.01)
        X, Y = [], []
        for z in zs:
            x, y = esticado(z, lado)
            X.append(x)
            Y.append(y if y is not None else Y[-1])
        X, Y = np.array(X), np.array(Y) + c["folga"]
        # descendo só vai para fora; na frente a corda aperta e o painel recomeça dali
        i_c = int(np.argmin(np.abs(zs - (Z_CINTO + 0.01))))
        for i in range(1, len(zs)):
            if lado > 0 and Z_COURO[0] - 0.004 <= zs[i] <= Z_CINTO + 0.016:
                Y[i] = Y[i] - c["folga"] + 0.0075
                continue
            if lado > 0 and i > i_c:
                Y[i] = np.maximum(Y[i], Y[i - 1])
            elif not (lado > 0 and zs[i] < Z_CINTO + 0.05):
                Y[i] = np.maximum(Y[i], Y[i - 1])
        if lado > 0:                                  # entre o peito e a corda: reta
            i_p = int(np.argmin(np.abs(zs - (Z_CINTO + 0.07))))
            for i in range(i_p, i_c):
                f = (i - i_p) / (i_c - i_p)
                Y[i] = np.maximum(Y[i_p] * (1 - f) + Y[i_c] * f, Y[i] - c["folga"] + 0.008)
        base_ = Y.copy()
        for _ in range(8):                            # macio ao longo, sem entrar no que está embaixo
            Y[1:-1] = np.maximum(0.25 * Y[:-2] + 0.5 * Y[1:-1] + 0.25 * Y[2:], base_[1:-1] - 0.003)
        for i, z in enumerate(zs):
            for j, s in enumerate(ss):
                Y[i, j] += dobras(s, z, lado)[0]
        lados[lado] = (zs, X, Y)
    caminhos, t_topo = [], []
    for j in range(NC):
        zs, X, Y = lados[1]
        fr = [Vector((X[i, j], -Y[i, j], zs[i])) for i in range(len(zs))]
        zs, X, Y = lados[-1]
        ct = [Vector((X[i, j], Y[i, j], zs[i])) for i in range(len(zs))]
        x0 = fr[0].x
        # alto: casco convexo dos ombros nessa fatia + 1,2 cm
        sel = (np.abs(co_cs[:, 0] - x0) < 0.015) & (co_cs[:, 2] > 1.20) & (co_cs[:, 2] < 1.50)
        h = _casco_superior([(round(float(a), 3), round(float(b), 3)) for a, b in co_cs[sel][:, 1:]])
        h = [Vector(p) for p in h]
        arco = []
        for i, p in enumerate(h):
            a, b = h[max(i - 1, 0)], h[min(i + 1, len(h) - 1)]
            tg = (b - a).normalized()
            n = Vector((-tg.y, tg.x))
            if n.y < 0:
                n = -n
            arco.append(p + n * 0.012)
        arco = [Vector((0.0, p.x, p.y)) for p in arco if fr[0].y + 0.005 < p.x < ct[0].y - 0.005 and p.y > 1.25]
        for i, p in enumerate(arco):
            u = (i + 1) / (len(arco) + 1)
            half = max(meia_larg(p.z, 1 if u < 0.5 else -1), 0)
            p.x = ss[j] * half
        pl = list(reversed(fr)) + arco + ct
        for _ in range(6):     # alisa sem deixar o caminho entrar no corpo (quina do ombro)
            pl = [pl[0]] + [(pl[i - 1] + 2 * pl[i] + pl[i + 1]) / 4 if pl[i].z > 1.10 else pl[i]
                            for i in range(1, len(pl) - 1)] + [pl[-1]]
            for i, q in enumerate(pl):
                if q.z < 1.20:
                    continue
                loc, nor, _f, _d = arv.find_nearest(q, 0.1)
                if loc is not None and (q - loc).dot(nor) < 0.012:
                    pl[i] = q + nor * (0.012 - (q - loc).dot(nor))
        L = [0.0]
        for i in range(1, len(pl)):
            L.append(L[-1] + (pl[i] - pl[i - 1]).length)
        k_top = max(range(len(pl)), key=lambda i: pl[i].z)
        caminhos.append((pl, L))
        t_topo.append(L[k_top])
    T_TOP = float(np.mean([tt / cm[1][-1] for tt, cm in zip(t_topo, caminhos)]))
    Rq, meia = c["raio_quina"], c["LF"] / 2

    def corte(s):                    # quinas levemente arredondadas na barra
        e = abs(2 * s - 1) * meia
        if e <= meia - Rq:
            return 0.0
        q = (e - (meia - Rq)) / Rq
        return Rq * (1 - math.sqrt(max(0.0, 1 - q * q)))

    def pos0(t, s, lado):
        j = int(round(s * (NC - 1)))
        pl, L = caminhos[j]
        tt = t_topo[j]
        arc = tt * (t / T_TOP) if t <= T_TOP else tt + (L[-1] - tt) * ((t - T_TOP) / (1 - T_TOP))
        arc = min(max(arc, 0.0), L[-1])
        k = max(1, next((i for i in range(1, len(L)) if L[i] >= arc - 1e-12), len(L) - 1))
        u = (arc - L[k - 1]) / max(1e-12, L[k] - L[k - 1])
        return pl[k - 1].lerp(pl[k], u)

    comp = float(np.mean([cm[1][-1] for cm in caminhos]))
    NR = int(comp / c["passo"]) + 1
    tp = PN.TuboPano("escapulario", NR, NC, pos0, fechado=False)
    tp.capturar()
    # ---- malha leve: colunas e linhas do debrum nas 4 bordas ----
    W = c["LF"]
    bord = sorted(BORDAS)
    s_cols = sorted(set([0.0] + [d / W for d in bord] + [1 - d / W for d in bord] + [1.0]
                        + [0.5 + k * 0.0655 for k in range(-6, 7)]))
    n_meio = int(comp / 0.055)
    us = PN.linhas_com_borda(n_meio, comp, BORDAS, inicio=True, fim=True)
    us = sorted(set(us + [T_TOP]))
    t_ini = lambda s: corte(s) / comp  # noqa: E731
    t_fim = lambda s: 1.0 - corte(s) / comp  # noqa: E731
    m = ctx["m"]
    ob = PN.malha_leve(tp, "escapulario", s_cols, us, t_fim=t_fim, t_ini=t_ini,
                       mats=[material(m, MATS["escapulario"][0])])
    # abertura do pescoço (escondida sob o capuz e a mozeta)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    apagar = [f for f in bm.faces if abs(f.calc_center_median().x) < 0.08 and f.calc_center_median().z > 1.41]
    bmesh.ops.delete(bm, geom=apagar, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    PN.orientar_normais(ob, lambda q: Vector((0, -0.02, min(q.z, 1.30))))
    n_proj = PN.empurrar_fora(ob, [corpo, tronco, saia], ESP["escapulario"] + 0.006)
    co_ = PN.coords(ob, False)
    gravar_prega(ob, [dobras(2 * float(s_) - 1, float(q[2]), 1 if float(t_) < T_TOP else -1)[1]
                      for (s_, t_), q in zip(PN.ler_st(ob), co_)])
    n_proj += PN.empurrar_fora(ob, [corda], 0.004)
    rel = relatorio_folha(ob, {"corpo": corpo, "tunica": tronco, "saia": saia, "corda": corda})
    rel["projetados"] = n_proj

    def aceitar(a, b, sa, sb):          # todas as bordas, menos a do pescoço
        return a[2] < 1.40 and b[2] < 1.40

    def vinco(i, co, st, mm, per):      # costura do meio das costas (painel de trás)
        if st is None or float(st[1]) <= T_TOP or co[2] > 1.22:
            return 0.0
        return -0.002 * math.exp(-((abs(float(st[0]) - 0.5) * W) / 0.006) ** 2)
    relevo = relevo_debrum(ob, aceitar, vinco)
    PN.espessura(ob, ESP["escapulario"], None, relevo)
    rel["penetracao_avesso_mm"] = penetracao_interna(ob, {"tunica": tronco, "saia": saia})
    xs_ = PN.coords(ob, avaliado=False)
    rel["barra_z_frente_costas"] = [round(float(xs_[xs_[:, 1] < -0.05][:, 2].min()), 3),
                                    round(float(xs_[xs_[:, 1] > 0.0][:, 2].min()), 3)]
    bpy.data.objects.remove(tp.ob, do_unlink=True)
    bpy.data.objects.remove(corda, do_unlink=True)
    bpy.data.objects.remove(couro, do_unlink=True)
    return ob, rel, {"t_ombro": round(T_TOP, 4), "comprimento_m": round(comp, 3)}


# ==========================================================================
# Pose de costura: pano que cai sobre braços e cabeça é desenhado NA POSE em que
# o personagem vive (guarda/idle) e levado ao descanso pela inversa do skinning.
# Desenhado em T-pose ele vira prateleira sobre o braço e asa no idle.
# ==========================================================================
# tronco com metade da curvatura da guarda; pescoço, cabeça e braços da guarda
POSE_COSTURA = {P + "Spine": (4, 0, 0), P + "Spine1": (4, 0, 0), P + "Spine2": (3, 0, 0),
                P + "Neck": (18, 0, 0), P + "Head": (-27, 0, 0),
                P + "LeftShoulder": (2, 0, -2), P + "LeftArm": (12.7, 33.8, -40), P + "LeftForeArm": (87.6, 0, 4.6),
                P + "RightShoulder": (0, 0, -3), P + "RightArm": (-9, 50.8, 73.5), P + "RightForeArm": (101, -2.9, 14.4)}


def matrizes_osso(arm, nomes):
    """{osso: matriz 4x4 (numpy) que leva o descanso à pose atual}."""
    return {n: np.array(arm.pose.bones[n].matrix @ arm.data.bones[n].matrix_local.inverted()) for n in nomes}


def para_repouso(co, pesos, mats):
    """Inversa do skinning linear: co (n, 3) na pose, pesos {osso: (n,)} -> descanso."""
    M = sum(pesos[n][:, None, None] * mats[n][None] for n in pesos)
    h = np.concatenate([co, np.ones((len(co), 1))], 1)
    return np.linalg.solve(M, h[:, :, None])[:, :3, 0]


def gravar_pesos(ob, pesos):
    for g in list(ob.vertex_groups):
        ob.vertex_groups.remove(g)
    for n, w in pesos.items():
        g = ob.vertex_groups.new(name=n)
        for i in np.nonzero(w > 1e-4)[0]:
            g.add([int(i)], float(w[i]), "REPLACE")


def extra_pesos(pesos):
    nomes = sorted(pesos)
    return {"pesos_ossos": np.array(nomes), "pesos": np.stack([pesos[n] for n in nomes], 1).astype(np.float32)}


def aplicar_extra_pesos(ob, extra, arm):
    """Pesos gravados junto com a peça (os mesmos usados para voltar da pose de costura)."""
    W = extra["pesos"]
    gravar_pesos(ob, {str(n): W[:, k] for k, n in enumerate(extra["pesos_ossos"])})
    H._skin(ob, arm)


def lisa(a, b, x):
    """smoothstep que aceita arrays e a > b (o `lisa`/`liso` da referência)."""
    t = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def crista(x, k=0.8):
    """(1 + dobra)/2 com a crista larga e o vale mais fechado (lã): 0 no fundo, 1 na crista."""
    return ((1 + np.cos(x)) / 2) ** k


def gravar_prega(ob, v):
    at = ob.data.attributes.get("pano_prega") or ob.data.attributes.new("pano_prega", "FLOAT", "POINT")
    at.data.foreach_set("value", np.clip(np.asarray(v, dtype=float), 0, 1))


# ==========================================================================
# 3 e 4. Capuz + mozeta: UM pano só (receita criarCapuz da referência)
# ==========================================================================
# Casca em coordenadas esféricas em volta da cabeça (th = 0 no alto, ph = 0 na
# frente): alcance da cabeça (casco, sem calombo de orelha) + volume + bico;
# abertura em superelipse; aba que avança e cai; de TH para baixo a descida pelo
# casco convexo do apoio (pescoço, ombros, braços), que aqui continua até a barra
# da mozeta com as pregas radiais. Tudo desenhado na POSE_COSTURA.
Z_OMBRO = 1.365        # na pose de costura
CAPELO = dict(NF=58, NT=25, TH=2.3, TH_ABRE=1.02, ABMAX=0.74, VOL=0.028, FOLGA=0.0075, NB=15,
              N_PREGAS=8, FASE=2.3, X_LADO=0.298, AMP=0.026, Z_FRENTE=1.215, Z_LADO=1.255, Z_COSTAS=1.150, ARCO_COSTURA=0.075,
              CAUDA=dict(th=(0.78, 1.32), dph=0.36, comp=0.33, w0=0.092, w1=0.021, n=11))


def _casco(q):
    """Casco convexo de cima de pontos (raio, z), começando no primeiro."""
    h = []
    for t in q:
        while len(h) >= 2 and ((h[-1][0] - h[-2][0]) * (t[1] - h[-2][1])
                               - (h[-1][1] - h[-2][1]) * (t[0] - h[-2][0])) >= 0:
            h.pop()
        h.append(t)
    return h


def sim_capelo(ctx):
    c = CAPELO
    corpo, tronco, manga_d, esc, arm = ctx["corpo"], ctx["tronco"], ctx["manga_d"], ctx["escapulario"], ctx["arm"]
    H.posar(arm, POSE_COSTURA)
    CO = PN.coords(corpo)
    W_CAB = np.array(ctx["W_CAB"])
    cab = CO[W_CAB > 0.6]
    C = cab.mean(0) + np.array([0, 0.010, 0.0])
    C[0] = 0.0
    yH = arm.pose.bones[P + "Head"].head.z
    alc = lambda d: float((( cab - C) @ d).max())  # noqa: E731
    TH, tA, NF, NT, NB = c["TH"], c["TH_ABRE"], c["NF"], c["NT"], c["NB"]
    thT, thC = tA - 0.06, tA + 0.38

    def arco(th):          # superelipse: topo reto, cantos redondos
        if th <= thT:
            return 0.0
        if th >= thC:
            return 1.0
        return (1 - ((thC - th) / (thC - thT)) ** 2.7) ** (1 / 2.7)

    def direcao(th, ph):   # x = esquerda, -y = frente, z = cima
        return np.array([math.sin(th) * math.sin(ph), -math.sin(th) * math.cos(ph), math.cos(th)])
    ls = lambda a, b, x: float(lisa(a, b, x))  # noqa: E731

    def meia_abertura(th):       # e embaixo a abertura fecha em U sob o queixo, dentro da própria casca
        return c["ABMAX"] * arco(th) * math.sqrt(max(0.0, 1 - ls(TH - 0.42, TH - 0.02, th) ** 2))
    beira = np.array([(t, a) for t in np.linspace(thT, TH, 120) for a in ([meia_abertura(t)] if t > thT + 0.004 else
                                                                          np.linspace(0, meia_abertura(thT + 0.004), 14))])

    TH_C = sum(c["CAUDA"]["th"]) / 2            # raiz da cauda (atrás, no alto)

    def dobras_capuz(th, ph):
        """Pano que sobra: arcos que descem do alto para trás (têmpora -> nuca), a
        nuca frouxa e as pregas que convergem para a raiz da cauda. Devolve
        (deslocamento m, prega 0..1)."""
        fi = abs(ph - math.pi)                               # 0 = nuca, pi = rosto
        q = th + 0.62 * (1 - math.cos(fi)) + 0.05 * math.sin(ph)     # linha do arco: na nuca é baixa, na têmpora sobe
        cr = float(crista(2 * math.pi * (q - 1.90) / 0.52, 0.7))
        jan = ls(1.15, 1.55, q) * ls(0.55, 1.0, th) * ls(2.55, 1.75, fi)
        a1 = (0.012 + 0.004 * ls(1.2, 0.4, fi)) * jan
        # convergem para a cauda
        du, dv = math.sin(th) * (ph - math.pi), th - TH_C
        dist = math.hypot(du, dv)
        chi = math.atan2(du, dv)                             # 0 = para baixo da raiz
        cr2 = float(crista(5 * chi + 0.6, 0.7))
        j2 = ls(0.15, 0.40, dist) * ls(1.15, 0.45, dist) * (1 - 0.7 * jan)
        a2 = 0.0075 * j2
        return a1 * cr + a2 * cr2, (1 - jan * (1 - cr)) * (1 - 0.7 * j2 * (1 - cr2))

    pesc = CO[np.array(grupo_peso(corpo, P + "Neck")) > 0.5]
    z_g = yH - 0.030
    pesc = pesc[np.abs(pesc[:, 2] - z_g) < 0.02]
    y_g = float((pesc[:, 1].min() + pesc[:, 1].max()) / 2)

    def garganta(ph):
        d = np.array([math.sin(ph), -math.cos(ph)])
        r = float(((pesc[:, :2] - [0, y_g]) @ d).max()) + 0.024
        return np.array([d[0] * r, y_g + d[1] * r, z_g])

    def casca_p(th, ph, ab):
        d = direcao(th, ph)
        atras, frente = max(0.0, -math.cos(ph)), max(0.0, math.cos(ph))
        vol = c["VOL"] + 0.012 * ls(1.2, 0.2, th) + 0.010 * atras * ls(0.3, 1.2, th)
        bico = 0.030 * math.exp(-(((th - 0.95) / 0.40) ** 2)) * atras ** 2
        dob, pr = dobras_capuz(th, ph)
        p = C + d * (alc(d) + vol + bico + dob)
        pf = abs((ph + math.pi) % (2 * math.pi) - math.pi)
        # o pano cai: dos lados e atrás ele não volta para dentro abaixo da parte mais larga
        if th > 1.45:
            d0 = direcao(1.45, ph)
            rh0 = (alc(d0) + c["VOL"] + 0.010 * atras) * math.sin(1.45)
            rh = math.hypot(p[0] - C[0], p[1] - C[1])
            alvo_r = rh0 * (1 - 0.06 * ls(1.45, TH, th)) + dob
            if rh < alvo_r:
                k_ = 1 + (alvo_r / max(rh, 1e-6) - 1) * ls(0.9, 1.5, pf)
                p[0], p[1] = C[0] + (p[0] - C[0]) * k_, C[1] + (p[1] - C[1]) * k_
        # na frente, embaixo do queixo, recolhe para a garganta (senão pende como babador)
        g = ls(TH - 0.60, TH, th) * ls(1.9, 0.5, pf)
        if g > 0:
            p = (1 - g) * p + g * garganta(ph)
        p[1] -= 0.030 * frente * ls(0.45, tA, th) * (1 - 0.5 * ls(tA + 0.3, TH, th))      # avança sobre a testa
        # aba que pende: distância (m) à beirada da abertura, por cima e pelos lados
        dist = 0.15 * float(np.sqrt((beira[:, 0] - th) ** 2 + ((beira[:, 1] - pf) * math.sin(th)) ** 2).min())
        aba = ls(0.045, 0.0, dist) * (1 - 0.6 * ls(tA + 0.1, TH, th)) * ls(TH, TH - 0.4, th)
        p[1] -= 0.012 * aba
        p[2] -= 0.010 * aba
        return p, pr

    # ---- apoio da descida: pele e túnica (sem antebraço nem mão)
    pts = []
    for o in (corpo, tronco, manga_d):
        w = np.zeros(len(o.data.vertices))
        for g in o.vertex_groups:
            if any(k in g.name for k in ("ForeArm", "Hand")):
                w += np.array(grupo_peso(o, g.name))
        co = PN.coords(o)
        pts.append(co[(w < 0.2) & (co[:, 2] < yH) & (co[:, 2] > 1.02)])
    if ctx.get("manga_esquerda") is not None:          # a manga pendente nasce por baixo da mozeta
        co = PN.coords(ctx["manga_esquerda"])
        pts.append(co[co[:, 2] > 1.19])
    if esc is not None:
        e2 = esc.copy()
        bpy.context.scene.collection.objects.link(e2)
        e2.data = esc.data.copy()
        pesar_escapulario_alto(e2, corpo)
        bpy.context.view_layer.update()
        co = PN.coords(e2)
        pts.append(co[co[:, 2] > 1.02])
        bpy.data.objects.remove(e2, do_unlink=True)
    AP = np.vstack(pts)
    # ---- colunas: faixa do debrum junto da abertura e o resto uniforme
    bord = [0.0] + [d / 0.56 for d in sorted(BORDAS)]
    us = bord + list(np.linspace(bord[-1] + 0.012, 1 - bord[-1] - 0.012, NF)) + [1 - b for b in reversed(bord)]
    NC = len(us)
    ths = sorted(set([round(TH * j / NT, 4) for j in range(1, NT + 1)] + [round(thT + d, 4) for d in (-0.05, 0.0, 0.012, 0.04, 0.08, 0.13)]))
    fixas = {round(thT + d, 4) for d in (0.0, 0.012, 0.04)}
    ths = [t for i, t in enumerate(ths) if t in fixas or not any(abs(t - f) < 0.03 for f in fixas | set(ths[max(0, i - 1):i]))]
    z_barra = lambda ph: (c["Z_LADO"] + (c["Z_FRENTE"] - c["Z_LADO"]) * max(0, math.cos(ph)) ** 2  # noqa: E731
                          + (c["Z_COSTAS"] - c["Z_LADO"]) * max(0, -math.cos(ph)) ** 2)

    def perfil(ph):
        """Polilinha (avanço, z) da coluna no plano vertical que sai do fim da casca
        da cabeça na direção ph: casco convexo do apoio + folga. O pano vai em linha
        reta do pescoço à quina do ombro e cai (copiar o apoio dá prateleira + parede)."""
        p0, _ = casca_p(TH, ph, 0.0)
        d2, t2 = np.array([math.sin(ph), -math.cos(ph)]), np.array([math.cos(ph), math.sin(ph)])
        rel = AP[:, :2] - p0[:2]
        s_, lat = rel @ d2, np.abs(rel @ t2)
        zb = z_barra(ph)
        sel = (lat < 0.03) & (AP[:, 2] < p0[2] + 0.02) & (AP[:, 2] > zb - 0.02) & (s_ + c["FOLGA"] > 0.0)
        q = [(0.0, float(p0[2]))] + sorted([(float(a) + c["FOLGA"], min(float(b) + 0.6 * c["FOLGA"], float(p0[2]) - 0.1 * float(a) - 0.002))
                                            for a, b in zip(s_[sel], AP[sel][:, 2])], key=lambda t: (t[0], -t[1]))
        h = [t for i, t in enumerate(_casco(q)) if i == 0 or t[1] >= zb]
        if h[-1][1] > zb:
            h.append((h[-1][0] + 0.10 * (h[-1][1] - zb), zb))
        # do lado para no meio do braço (X_LADO): mais longa, vira asa sobre o cotovelo
        s_max = (c["X_LADO"] - p0[0] * math.copysign(1, d2[0])) / max(abs(d2[0]), 1e-6)
        if h[-1][0] > s_max:
            i = next(k for k, t in enumerate(h) if t[0] > s_max)
            (r_a, z_a), (r_b, z_b) = h[i - 1], h[i]
            h = h[:i] + [(s_max, z_a + (z_b - z_a) * (s_max - r_a) / max(r_b - r_a, 1e-6))]
        return h
    k_lin = list(np.linspace(0, 1, NB + 1)[1:-1] ** 0.9)      # linhas da descida: fração do arco

    def coluna_arco(ph):
        h = perfil(ph)
        h = [Vector((a, b, 0)) for a, b in h]
        # quina do ombro macia (lã não faz canto): reamostra e alisa o perfil
        pl, L = _reamostrar(h, 40)
        for _ in range(10):
            pl = [pl[0]] + [(pl[i - 1] + 2 * pl[i] + pl[i + 1]) / 4 for i in range(1, 39)] + [pl[-1]]
        acc = [0.0]
        for i in range(1, 40):
            acc.append(acc[-1] + (pl[i] - pl[i - 1]).length)
        return pl, acc
    N_A = 144
    grade = [coluna_arco(2 * math.pi * k / N_A) for k in range(N_A)]
    nK = 60
    R = np.zeros((nK, N_A))
    Z = np.zeros((nK, N_A))
    COMP = np.array([g[1][-1] for g in grade])
    P0 = np.array([casca_p(TH, 2 * math.pi * a / N_A, 0.0)[0][:2] for a in range(N_A)])
    for a, (pl, acc) in enumerate(grade):
        x = np.linspace(0, acc[-1], nK)
        R[:, a] = np.interp(x, acc, [q.x for q in pl])
        Z[:, a] = np.interp(x, acc, [q.y for q in pl])
    for i in range(1, nK):                   # alisa entre colunas (cada uma sozinha dava degraus)
        n_it = int(4 + 20 * i / nK)
        r_, z_ = R[i].copy(), Z[i].copy()
        for _ in range(n_it):
            r_ = np.maximum(r_, 0.25 * np.roll(r_, 1) + 0.5 * r_ + 0.25 * np.roll(r_, -1)) if _ < 6 else \
                0.25 * np.roll(r_, 1) + 0.5 * r_ + 0.25 * np.roll(r_, -1)
            z_ = 0.25 * np.roll(z_, 1) + 0.5 * z_ + 0.25 * np.roll(z_, -1)
        R[i], Z[i] = r_, z_
    comp_m = float(np.median(COMP))
    # base sem reentrância na horizontal: o pano esticado entre a garganta e os ombros
    # não entra (sem isso a frente pende como um babador)
    angs = 2 * math.pi * np.arange(N_A) / N_A
    BX = np.zeros((nK, N_A, 2))
    for i in range(nK):
        xy = P0 + R[i][:, None] * np.stack([np.sin(angs), -np.cos(angs)], 1)
        o = (xy.max(0) + xy.min(0)) / 2
        rel = xy - o
        # raio do casco convexo na direção de cada ponto
        dirs = rel / np.linalg.norm(rel, axis=1)[:, None]
        nn = np.stack([np.cos(np.linspace(0, 2 * np.pi, 361)), np.sin(np.linspace(0, 2 * np.pi, 361))], 1)
        sup = (rel @ nn.T).max(0)[:-1]
        nuc = np.exp(-(np.arange(-60, 61) / 34.0) ** 2)            # casco com as quinas arredondadas (lã não faz canto)
        sup = np.convolve(np.concatenate([sup[-60:], sup, sup[:60]]), nuc / nuc.sum(), "valid")
        sup = np.append(sup, sup[0])
        cosd = dirs @ nn.T
        rc = np.where(cosd > 1e-3, sup[None] / np.maximum(cosd, 1e-3), 9).min(1)
        r0 = np.linalg.norm(rel, axis=1)
        w = float(lisa(0.0, 0.42, i / (nK - 1)))
        BX[i] = o + dirs * (r0 + (rc - r0) * w)[:, None]
    for i in range(1, nK):
        for _ in range(4):
            BX[i] = 0.25 * np.roll(BX[i], 1, 0) + 0.5 * BX[i] + 0.25 * np.roll(BX[i], -1, 0)

    # as pregas se repartem pelo comprimento da barra (não pelo ângulo: na frente a
    # garganta é estreita e elas se amontoavam) e as colunas ficam no meio-termo
    pb = np.vstack([BX[-1], BX[-1][:1]])
    f_arco = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pb, axis=0), axis=1))])
    f_arco /= f_arco[-1]
    f_ang = np.arange(N_A + 1) / N_A
    fase_pr = 0.25 * f_ang + 0.75 * f_arco
    us = [float(np.interp(u, 0.45 * f_ang + 0.55 * f_arco, f_ang)) if bord[-1] < u < 1 - bord[-1] else u for u in us]

    def descida(k, ph):
        x = (ph % (2 * math.pi)) / (2 * math.pi) * N_A
        a0 = int(x) % N_A
        f = x - int(x)
        i = min(int(k * (nK - 1)), nK - 2)
        g = k * (nK - 1) - i
        def pt3(i_, a_):
            return np.array([BX[i_, a_ % N_A, 0], BX[i_, a_ % N_A, 1], Z[i_, a_ % N_A]])

        def am(ii, aa, ff, gg):
            return (1 - gg) * ((1 - ff) * pt3(ii, aa) + ff * pt3(ii, aa + 1)) + gg * ((1 - ff) * pt3(ii + 1, aa) + ff * pt3(ii + 1, aa + 1))
        q = am(i, a0, f, g)
        ta = am(i, a0 + 3, f, g) - am(i, a0 - 3, f, g)           # tangentes na volta e na descida
        i2, i1 = min(i + 2, nK - 2), max(i - 2, 0)
        tk = am(i2, a0, f, g) - am(i1, a0, f, g)
        n = np.cross(tk, ta)
        n = n / (np.linalg.norm(n) or 1.0)
        if n @ np.array([math.sin(ph), -math.cos(ph), 0.35]) < 0:
            n = -n
        # prega radial: a altura acompanha a largura dela (~1/5), no máximo AMP (crista a vale: 2·AMP)
        larg = np.linalg.norm(ta) / 6 * N_A / c["N_PREGAS"]
        # lisa e assentada no alto do ombro (a ombreira apoia ali); a prega nasce abaixo da linha do ombro
        z_n = Z_OMBRO - 0.065 * ls(0.13, 0.19, abs(q[0]))           # de lado, só abaixo da 3ª placa
        nasce = max(0.05, ls(z_n, z_n - 0.13, q[2]) ** 0.7)
        nasce = max(nasce, 0.55 * ls(0.05, 0.5, k) * ls(0.15, 0.08, abs(q[0])))
        amp = min(c["AMP"], 0.15 * larg) * nasce
        cr = float(crista(2 * math.pi * c["N_PREGAS"] * float(np.interp((ph / (2 * math.pi)) % 1.0, f_ang, fase_pr))
                          + c["FASE"] + 0.25 * math.sin(2 * ph + 1.0), 0.65))
        return q + n * amp * 2 * cr, 1 - min(1.0, 1.15 * nasce) * (1 - cr)
    # ---- linhas
    linhas = [("casca", t) for t in ths]
    db = sorted(BORDAS)
    ks = [k for k in k_lin if k * comp_m < comp_m - db[-1] - 0.006]
    ks += [1 - d / comp_m for d in reversed(db)] + [1.0]
    linhas += [("desce", k) for k in ks]
    verts, prega, st, idx = [], [], [], np.zeros((len(linhas) + 1, NC), dtype=int)
    topo_p, _ = casca_p(1e-3, 0.0, 0)
    verts.append(topo_p)
    prega.append(1.0)
    st.append((0.5, 0.0))
    idx[0, :] = 0
    k_cost = c["ARCO_COSTURA"] / comp_m
    for li, (tipo, val) in enumerate(linhas, 1):
        if tipo == "casca":
            ab = meia_abertura(val)
        else:
            ab = 0.0
        ab = ab if ab > 0.01 else 0.0
        for j, u in enumerate(us):
            if ab == 0.0 and j == NC - 1:
                idx[li, j] = idx[li, 0]          # fechado: a 1ª e a última coluna são o mesmo vértice (sem divisão)
                continue
            ph = ab + (2 * math.pi - 2 * ab) * u
            if tipo == "casca":
                p, pr = casca_p(val, ph, ab)
            else:
                p, pr = descida(val, ph)
            idx[li, j] = len(verts)
            verts.append(p)
            prega.append(pr)
            st.append((u, (val / TH) * 0.5 if tipo == "casca" else 0.5 + 0.5 * val))
    i_cost = next(li for li, (t, v) in enumerate(linhas, 1) if t == "desce" and v >= k_cost)
    # ---- cauda: o miolo da nuca vira a cauda (os anéis nascem do contorno do próprio capuz)
    cd = c["CAUDA"]
    lin_c = [li for li, (t, v) in enumerate(linhas, 1) if t == "casca" and cd["th"][0] <= v <= cd["th"][1]]
    col_c = [j for j, u in enumerate(us) if abs(2 * math.pi * u - math.pi) <= cd["dph"]]
    l0, l1, c0, c1 = lin_c[0], lin_c[-1], col_c[0], col_c[-1]
    fora = {(li, j) for li in range(l0, l1) for j in range(c0, c1)}
    # face (linha li, coluna j) = entre as linhas li e li+1 da grade idx
    faces2, parte2, cantos = [], [], {}
    for li in range(len(linhas)):
        for j in range(NC - 1):
            if (li, j) in fora:
                continue
            f = tuple(dict.fromkeys(int(x) for x in (idx[li, j], idx[li + 1, j], idx[li + 1, j + 1], idx[li, j + 1])))
            if len(f) >= 3:
                for a_, b_ in ((li, j), (li + 1, j), (li + 1, j + 1), (li, j + 1)):
                    cantos.setdefault((len(faces2), int(idx[a_, b_])), (a_, b_))
                faces2.append(f)
                parte2.append(0 if li < i_cost else 1)
    jm = (c0 + c1) // 2
    laco = [idx[l0, j] for j in range(jm, c1)] + [idx[l, c1] for l in range(l0, l1)] \
        + [idx[l1, j] for j in range(c1, c0, -1)] + [idx[l, c0] for l in range(l1, l0, -1)] \
        + [idx[l0, j] for j in range(c0, jm)]
    laco = [int(i) for i in laco]
    LV = np.array([verts[i] for i in laco])
    seg = np.linalg.norm(np.roll(LV, -1, 0) - LV, axis=1)
    th_k = 2 * math.pi * np.concatenate([[0], np.cumsum(seg)[:-1]]) / seg.sum()      # 0 = em cima/fora, + = lado do c1
    sx = 1.0 if LV[len(LV) // 4][0] > LV[3 * len(LV) // 4][0] else -1.0
    A0 = LV.mean(0)
    t_sup = BVHTree.FromPolygons([tuple(v) for v in verts], faces2)

    def env(z):
        hit = t_sup.ray_cast(Vector((0, 1.0, z)), Vector((0, -1, 0)), 2.0)[0]
        return hit.y if hit is not None else -9.0
    n_an, ds = cd["n"], cd["comp"] / cd["n"]
    eixo_c, pt = [A0.copy()], A0.copy()
    for i in range(1, n_an + 1):
        s_ = i / n_an
        ang = math.radians(-12 - 78 * ls(0.0, 0.42, s_))              # sai para trás e o peso deita
        pt = pt + ds * np.array([0, math.cos(ang), math.sin(ang)])
        w = cd["w0"] + (cd["w1"] - cd["w0"]) * s_
        if s_ > 0.3:
            pt[1] = max(pt[1] - 0.25 * ds * ls(0.45, 1.0, s_), env(pt[2]) + 0.15 * w + 0.007)
        eixo_c.append(pt.copy())
    eixo_c = np.array(eixo_c)
    for _ in range(3):
        eixo_c[1:-1] = 0.25 * eixo_c[:-2] + 0.5 * eixo_c[1:-1] + 0.25 * eixo_c[2:]
    ant = laco
    n_l = len(laco)
    for i in range(1, n_an + 1):
        s_ = i / n_an
        T = eixo_c[min(i + 1, n_an)] - eixo_c[i - 1]
        T = T / np.linalg.norm(T)
        Bx = np.array([1.0, 0, 0])
        N = np.cross(T, Bx)
        N = N if N[1] + N[2] > 0 else -N
        gira = math.radians(16) * ls(0.35, 1.0, s_)                    # torção leve
        B_, N_ = Bx * math.cos(gira) + N * math.sin(gira), N * math.cos(gira) - Bx * math.sin(gira)
        w = cd["w0"] + (cd["w1"] - cd["w0"]) * s_ ** 0.85
        e = w * (0.62 + (0.24 - 0.62) * ls(0.1, 0.5, s_))
        b = ls(0.0, 0.42, s_)
        o = eixo_c[i] + np.array([0.007 * math.sin(3.0 * s_), 0, 0])
        novo = []
        for k in range(n_l):
            ct, sn = math.cos(th_k[k]), sx * math.sin(th_k[k])
            # vincos ao comprido (2 por fora) e a beirada mais fina que o meio
            v1 = math.exp(-(((th_k[k] - 0.75) / 0.28) ** 2)) + 0.7 * math.exp(-(((th_k[k] - 2 * math.pi + 0.95) / 0.28) ** 2))
            f_v = 1 - 0.42 * v1 * ls(0.05, 0.4, s_) * ls(1.05, 0.6, s_)
            Q = o + B_ * (w / 2 * math.copysign(abs(sn) ** 0.85, sn)) + N_ * (e / 2 * ct * f_v)
            fun = A0 + (LV[k] - A0) * (1 - 0.55 * ls(0, 0.42, s_)) + (o - A0)
            novo.append(len(verts))
            verts.append((1 - b) * fun + b * Q)
            prega.append(1 - 0.8 * min(1.0, v1) * ls(0.05, 0.4, s_))
            st.append((th_k[k] / (2 * math.pi), s_))
        for k in range(n_l):
            k2 = (k + 1) % n_l
            faces2.append((ant[k], novo[k], novo[k2], ant[k2]))
            parte2.append(2)
        ant = novo
    ponta = len(verts)
    verts.append(eixo_c[-1] + (eixo_c[-1] - eixo_c[-2]) * 0.25)
    prega.append(1.0)
    st.append((0.5, 1.0))
    for k in range(n_l):
        faces2.append((ant[k], ponta, ant[(k + 1) % n_l]))
        parte2.append(2)
    V = np.array(verts)
    # raiz macia: alisa os primeiros anéis e o entorno no capuz
    viz = {}
    for f in faces2:
        for a_, b_ in zip(f, f[1:] + f[:1]):
            viz.setdefault(a_, set()).add(b_)
            viz.setdefault(b_, set()).add(a_)
    peso = np.zeros(len(V))
    for i in range(len(V)):
        if i > max(laco) and st[i][1] < 0.40 and i > len(V) - 1 - n_l * n_an - 1:
            peso[i] = 1
    frente_ = set(laco)
    for w_ in (1.0, 0.8, 0.5, 0.25):
        for i in frente_:
            peso[i] = max(peso[i], w_)
        frente_ = {n for i in frente_ for n in viz[i] if peso[n] == 0}
    # e o canto de cima da abertura: a grade se abre de uma linha para a outra e marcava um vinco
    livre = {i for i in range(len(V)) if len(viz.get(i, ())) >= 3}
    beirada = {i for (a_, b_), n_ in _arestas(faces2).items() if n_ == 1 for i in (a_, b_)}
    for li, (t, v) in enumerate(linhas, 1):
        if t == "casca" and thT - 0.16 < v < thT + 0.22:
            for j in range(NC):
                if idx[li, j] in livre and idx[li, j] not in beirada:
                    peso[idx[li, j]] = max(peso[idx[li, j]], 0.6)
    alvo = [i for i in range(len(V)) if peso[i] > 0 and i in viz]
    for _ in range(5):
        V2 = V.copy()
        for i in alvo:
            V2[i] = V[i] + 0.5 * peso[i] * (V[list(viz[i])].mean(0) - V[i])
        V = V2
    # ---- assentar: nada a menos de 1,1 cm da pele e da túnica (nem do escapulário e da
    # manga pendente). Empurra pela normal do PRÓPRIO pano (de fora para dentro, por
    # raio): pela normal do que está embaixo a dobra da axila puxava o pano para dentro.
    w_ante = {o.name: sum(np.array(grupo_peso(o, g.name)) for g in o.vertex_groups
                          if any(k in g.name for k in ("ForeArm", "Hand", "Head"))) for o in (corpo, tronco, manga_d)}

    def sem_antebraco(o, f):
        return all(w_ante[o.name][v.index] < 0.3 for v in f.verts)
    alvos = [PN.arvore(o, faces=sem_antebraco) for o in (corpo, tronco, manga_d)]
    esc2 = None
    if esc is not None:
        esc2 = esc.copy()
        esc2.data = esc.data.copy()
        bpy.context.scene.collection.objects.link(esc2)
        pesar_escapulario_alto(esc2, corpo)
        bpy.context.view_layer.update()
        alvos.append(PN.arvore(esc2))
    if ctx.get("manga_esquerda") is not None:         # a manga pendente nasce por baixo da mozeta
        alvos.append(PN.arvore(ctx["manga_esquerda"], faces=lambda o, f: f.calc_center_median().z > 1.20))
    n_proj = 0
    ordem_v = [i for i in viz if st[i][1] >= 0 and V[i][2] < z_g + 0.06
               and not (i > max(laco) and i >= len(V) - 1 - n_l * n_an and st[i][1] > 0.3)]
    for rodada in range(3):
        nrm = np.zeros_like(V)
        for f in faces2:
            p = V[list(f)]
            nf_ = np.cross(p[1] - p[0], p[2] - p[0]) if len(f) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
            nrm[list(f)] += nf_
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1), 1e-12)[:, None]
        hem = [i for i in ordem_v if V[i][2] < 1.40]
        if np.sum(nrm[hem] * (V[hem] - V[hem].mean(0))) < 0:
            nrm = -nrm
        falta = np.zeros(len(V))
        for i in ordem_v:
            n_ = Vector(nrm[i])
            o_ = Vector(V[i]) + n_ * 0.030
            for t in alvos:
                hit, _n, _f, d_ = t.ray_cast(o_, -n_, 0.030 + 0.0065)
                if hit is not None:
                    falta[i] = max(falta[i], 0.030 + 0.0065 - d_)
        n_proj += int((falta > 1e-4).sum())
        if not (falta > 1e-4).any():
            break
        for _ in range(6):                    # o empurrão se espalha: sem calombo
            f2 = falta.copy()
            for i in ordem_v:
                f2[i] = max(falta[i], 0.82 * float(np.mean(falta[list(viz[i])])))
            falta = f2
        V = V + nrm * falta[:, None]
        for _ in range((8, 4, 0)[rodada]):     # e o pano assenta: tira o serrilhado do empurrão
            V2 = V.copy()
            for i in ordem_v:
                if st[i][1] > 0.52:
                    vz = [k for k in viz[i] if k in beirada] if i in beirada else list(viz[i])
                    V2[i] = V[i] + 0.5 * min(1.0, falta[i] / 0.005) * (V[vz].mean(0) - V[i])
            V = V2
    # ---- pesos: cabeça -> pescoço -> tronco pela altura; no lado, por fora da junta do
    # ombro, o braço leva o pano que está deitado nele; a cauda passa de Head a Spine2
    zB = arm.pose.bones[P + "Neck"].head.z - 0.055
    i_cauda0 = len(V) - 1 - n_l * n_an
    t_cauda = np.array([st[i][1] if i >= i_cauda0 else -1.0 for i in range(len(V))])
    z = V[:, 2]
    wH = lisa(yH - 0.05, yH + 0.03, z)
    wT = 1 - lisa(zB, zB + 0.10, z)
    cau = t_cauda >= 0
    wH = np.where(cau, 1 - lisa(0.05, 0.60, t_cauda), wH)
    wT = np.where(cau, lisa(0.45, 1.0, t_cauda), wT)
    wN = np.maximum(0, 1 - wH - wT)
    soma = wH + wN + wT
    pesos = {P + "Head": wH / soma, P + "Neck": wN / soma, P + "Spine2": wT / soma}
    for lado, sg in (("Left", 1), ("Right", -1)):
        pb_ = arm.pose.bones[P + lado + "Arm"]
        J = np.array(pb_.head)
        ax = np.array((pb_.tail - pb_.head).normalized())
        eixo_d = np.linalg.norm((V - J) - ((V - J) @ ax)[:, None] * ax, axis=1)       # longe do braço (abas) o tronco manda
        w = 0.92 * lisa(0.125, 0.20, V[:, 0] * sg) * lisa(-0.03, 0.10, (V - J) @ ax) * lisa(0.17, 0.09, eixo_d) * (~cau)
        # no alto do ombro o pano segue a clavícula, como a placa da ombreira que o cobre
        o_ = lisa(0.09, 0.155, V[:, 0] * sg) * lisa(1.27, 1.33, z) * (~cau)
        base_ = pesos[P + "Spine2"]
        pesos[P + lado + "Arm"] = w * base_
        pesos[P + lado + "Shoulder"] = (1 - w) * o_ * base_
        pesos[P + "Spine2"] = (1 - w) * (1 - o_) * base_
    mats_o = matrizes_osso(arm, pesos)
    Vr = para_repouso(V, pesos, mats_o)
    # ---- uma malha só: espessura, avesso e debrum; depois separa capuz e mozeta na costura
    usados = sorted({i for f in faces2 for i in f})
    novo_i = {a: b for b, a in enumerate(usados)}
    faces3 = [tuple(novo_i[i] for i in f) for f in faces2]
    m = ctx["m"]
    ob = PN.malha("capelo", Vr[usados], faces3, [material(m, n) for n in
                                                ("cinza_mortalha__la", "tinta_preta", "cinza_mortalha__avesso")])
    PN.gravar_st(ob, np.array(st)[usados])
    gravar_prega(ob, np.array(prega)[usados])
    uv_c = {}
    uv_grade(verts, idx, linhas, NC, uv_c)
    lay = ob.data.uv_layers.new(name="UVMap")
    L_cau = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(eixo_c, axis=0), axis=1))])
    v0_c = uv_c[(l0, jm)][1]
    for pi, p_ in enumerate(ob.data.polygons):
        for li_, vi in zip(p_.loop_indices, faces2[pi]):
            uvs = cantos.get((pi, vi))
            if uvs is not None:
                lay.data[li_].uv = (uv_c[uvs][0], -uv_c[uvs][1])
            else:
                kk_ = (vi - i_cauda0) % n_l if vi >= i_cauda0 else (laco.index(vi) if vi in laco else 0)
                kf = kk_ if not (kk_ == 0 and any((v_ - i_cauda0) % n_l > n_l / 2 for v_ in faces2[pi] if v_ >= i_cauda0)) else n_l
                s_ = st[vi][1] if vi >= i_cauda0 else 0.0
                lay.data[li_].uv = (kf / n_l * 0.20, -(v0_c + s_ * L_cau[-1]))
    relevo = PN.perfil_debrum(PN.distancia_borda(ob)) * np.where(Vr[usados][:, 2] > 1.42, 1.15, 1.0)
    nf, nv = len(faces3), len(usados)
    # orienta para fora antes da espessura
    PN.orientar_normais(ob, lambda q: Vector((0, -0.02, min(q.z, 1.60))))
    me = ob.data
    lay = me.uv_layers[0]            # a malha foi reescrita: a referência antiga não vale
    mm = np.zeros((nv, 2))
    for p_ in me.polygons:
        for li_ in p_.loop_indices:
            mm[me.loops[li_].vertex_index] = lay.data[li_].uv
    mm[:, 1] *= -1
    PN.gravar_m(ob, mm)
    PN.espessura(ob, ESP["mozeta"], None, relevo)
    me = ob.data
    zc = [p_.center.z for p_ in me.polygons]
    parte_f = [int(parte2[k]) if k < nf else (int(parte2[k - nf]) if k < 2 * nf else (0 if zc[k] > 1.42 else 1))
               for k in range(len(me.polygons))]
    fo = PN.folhas(ob)
    me.polygons.foreach_set("material_index", [
        (1 if parte_f[k] != 1 else 2) if fo[k] == PN.FOLHA_DENTRO else 0 for k in range(len(me.polygons))])
    W1 = {n: np.concatenate([w[usados], w[usados]]) for n, w in pesos.items()}
    assert len(me.vertices) == 2 * nv
    out = {}
    H.pose_descanso(arm)
    for nome, quais in (("mozeta", (1,)), ("capuz", (0, 2))):
        fica = [k for k in range(len(me.polygons)) if parte_f[k] in quais
                and not (parte_f[k] == 2 and fo[k] == PN.FOLHA_DENTRO)]
        o2, vs = recortar(ob, fica, nome, MATS[nome])
        out[nome] = (o2, extra_pesos({n: w[vs] for n, w in W1.items()}))
    if esc2 is not None:
        bpy.data.objects.remove(esc2, do_unlink=True)
    bpy.data.objects.remove(ob, do_unlink=True)
    pregas = c["N_PREGAS"]
    co = PN.coords(out["mozeta"][0], False)
    rel = {"projetados": n_proj, "largura_na_pose_m": round(float(np.ptp(V[usados][:, 0])), 3),
           "barra_z_na_pose": [round(float(z[usados].min()), 3)], "apice_z_descanso": round(float(Vr[usados][:, 2].max()), 3),
           "comprimento_mediano_m": round(comp_m, 3), "pregas": pregas,
           "prega_crista_a_vale_max_mm": round(2000 * c["AMP"], 1), "cauda_m": round(float(L_cau[-1]), 3),
           "cauda_ponta_z_pose": round(float(eixo_c[-1][2]), 3),
           "largura_descanso_m": round(float(np.ptp(co[:, 0])), 3)}
    return out, rel


def _arestas(faces):
    n = {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (min(a, b), max(a, b))
            n[k] = n.get(k, 0) + 1
    return n


def uv_grade(verts, idx, linhas, NC, out):
    """(linha, coluna) -> (u, v) em metros: u a partir da coluna do meio das costas
    (a emenda cai na abertura do rosto), v do alto do capuz até a barra."""
    V = np.array(verts)[idx]
    jm = NC // 2
    seg = np.linalg.norm(np.diff(V, axis=1), axis=2)
    acc = np.concatenate([np.zeros((len(V), 1)), np.cumsum(seg, 1)], 1)
    u = acc - acc[:, [jm]]
    v = np.concatenate([np.zeros((1, V.shape[1])), np.cumsum(np.linalg.norm(np.diff(V, axis=0), axis=2), 0)], 0)
    v = np.broadcast_to(np.median(v, 1)[:, None], v.shape)
    for i in range(V.shape[0]):
        for j in range(V.shape[1]):
            out[(i, j)] = (float(u[i, j]), float(v[i, j]))


def recortar(ob, faces, nome, mats):
    """Objeto novo só com as `faces` de `ob` (atributos e UV juntos). Devolve (objeto, índices)."""
    o2 = ob.copy()
    o2.data = ob.data.copy()
    o2.name = o2.data.name = nome
    bpy.context.scene.collection.objects.link(o2)
    at = o2.data.attributes.new("_orig", "INT", "POINT")
    at.data.foreach_set("value", list(range(len(o2.data.vertices))))
    fica = set(faces)
    bm = bmesh.new()
    bm.from_mesh(o2.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in fica], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(o2.data)
    bm.free()
    a = [0] * len(o2.data.vertices)
    o2.data.attributes["_orig"].data.foreach_get("value", a)
    o2.data.attributes.remove(o2.data.attributes["_orig"])
    # materiais só os da peça, por nome
    nomes = [mm.name for mm in o2.data.materials]
    mi = [nomes[p.material_index] for p in o2.data.polygons]
    mats_o = {mm.name: mm for mm in o2.data.materials}
    o2.data.materials.clear()
    for n in mats:
        o2.data.materials.append(mats_o[n])
    o2.data.polygons.foreach_set("material_index", [mats.index(n) for n in mi])
    o2.data.update()
    PN.quinas(o2)
    return o2, a


def pesar_escapulario_alto(ob, corpo):
    """Pesos do escapulário acima da cintura: o tronco (os braços não o puxam)."""
    H.vestir(ob, corpo)
    H.transferir_grupos(ob, {P + l + n: P + l + "Shoulder" for l in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand")})


# ==========================================================================
# 6. Manga pendente esquerda
# ==========================================================================

MANGA = dict(INI=0.150, FIM_=0.030, R0=0.056, RE=0.074, R1=0.105, QUEDA=0.125, GIRO=24, R_CURVA=0.070,
             N_DOBRAS=4, AMP=0.0085, PASSO_DOBRA=0.052, cortes=[(0.94, 0.09)])


def sim_manga(ctx):
    """Desenhada na pose de costura (cotovelo dobrado da guarda): tubo macio em volta
    da linha ombro-cotovelo-punho, com as dobras do cotovelo saindo do lado de
    dentro da dobra e a boca que pende. Volta ao descanso pela inversa do skinning,
    então no idle a dobra é a desenhada, e não um tubo reto amassado pelos ossos."""
    c = MANGA
    corpo, tronco, arm = ctx["corpo"], ctx["tronco"], ctx["arm"]
    H.posar(arm, POSE_COSTURA)
    pb = arm.pose.bones
    S, E, W = (np.array(pb[P + n].head) for n in ("LeftArm", "LeftForeArm", "LeftHand"))
    L1, L2 = np.linalg.norm(E - S), np.linalg.norm(W - E)
    comp = L1 + L2 - c["INI"] - c["FIM_"]
    n_c = 121
    arc = c["INI"] + np.linspace(0, comp, n_c)
    ext = np.concatenate([[arc[0] - 0.05 * k for k in range(4, 0, -1)], arc, [arc[-1] + 0.05 * k for k in range(1, 5)]])

    def reta(a):
        return S + (E - S) * a / L1 if a <= L1 else E + (W - E) * (a - L1) / L2
    fino = np.linspace(ext[0], ext[-1], 400)
    CL = np.array([reta(a) for a in fino])
    passo = fino[1] - fino[0]
    for _ in range(int((c["R_CURVA"] * 0.62 / passo) ** 2)):          # cotovelo em arco
        CL[1:-1] = 0.25 * CL[:-2] + 0.5 * CL[1:-1] + 0.25 * CL[2:]
    fora_c = E - (S + W) / 2
    fora_c /= np.linalg.norm(fora_c)                                    # lado de fora da dobra
    Tg = np.gradient(CL, axis=0)
    Tg /= np.linalg.norm(Tg, axis=1)[:, None]
    K = np.linalg.norm(np.gradient(Tg, axis=0), axis=1) / passo          # curvatura
    # referência da queda: a gravidade no antebraço, girada GIRO° para o lado da pose de chamado
    a_f = Tg[-1]
    g = np.array([0, 0, -1.0])
    D = g - a_f * (g @ a_f)
    D /= np.linalg.norm(D)
    ang = math.radians(c["GIRO"])
    Mf = np.array(pb[P + "LeftForeArm"].matrix)[:3, :3]
    lx, lz = Mf[:, 0], Mf[:, 2]
    psi = math.atan2(D @ lz, D @ lx) + ang
    D = lx * math.cos(psi) + lz * math.sin(psi)
    quadro = [None] * len(CL)
    u_ = D - a_f * (D @ a_f)
    for i in range(len(CL) - 1, -1, -1):             # transporte paralelo da boca para o ombro
        u_ = u_ - Tg[i] * (u_ @ Tg[i])
        u_ /= np.linalg.norm(u_)
        quadro[i] = u_.copy()
    quadro = np.array(quadro)
    tE = (L1 - c["INI"]) / comp

    def dobras(t, s):
        """(deslocamento, prega 0..1): dobras do cotovelo + pregas compridas da boca."""
        i = int(np.clip((c["INI"] + t * comp - fino[0]) / passo, 0, len(fino) - 1))
        a = 2 * math.pi * s
        n = quadro[i] * math.cos(a) + np.cross(Tg[i], quadro[i]) * math.sin(a)
        dentro = 0.5 - 0.5 * float(n @ (fora_c - Tg[i] * (fora_c @ Tg[i])))        # 1 = lado de dentro da dobra
        d = (t - tE) * comp
        x = d / c["PASSO_DOBRA"] * (1 + 0.25 * (1 - dentro)) + 0.18 * math.sin(a + 0.6)
        cr = float(crista(2 * math.pi * x, 0.65))
        jan = math.exp(-(d / (c["N_DOBRAS"] * c["PASSO_DOBRA"] * 0.42)) ** 4) * (0.30 + 0.70 * suave(0.25, 0.8, dentro))
        cr2 = float(crista(4 * a + 0.8, 0.8))
        j2 = suave(tE + 0.18, 1.0, t)
        return 2 * c["AMP"] * jan * cr + 2 * 0.0075 * j2 * cr2, (1 - jan * (1 - cr)) * (1 - j2 * (1 - cr2)), i, n, dentro

    def pos0(t, s, lado):
        desl, _pr, i, n, dentro = dobras(t, s)
        a = 2 * math.pi * s                                   # 0 = para onde a boca pende
        r = c["R0"] + (c["RE"] - c["R0"]) * suave(0.0, tE, t) + (c["R1"] - c["RE"]) * suave(tE, 1.0, t)
        # a boca pende: embaixo cai, em cima o pano deita no braço
        cai = suave(tE + 0.05, 1.0, t)
        cb = math.cos(a)
        r *= 1 - 0.40 * cai * max(0.0, -cb) ** 1.5
        rk = 1.0 / max(K[i], 1e-3)
        r = min(r, r + (0.80 * rk - r) * suave(0.55, 0.95, dentro)) if 0.80 * rk < r else r
        p = CL[i] + n * (r + desl) + quadro[i] * c["QUEDA"] * cai ** 1.4 * max(0.0, cb) ** 1.6
        p = p + Tg[i] * 0.030 * cai * max(0.0, cb) ** 3         # a ponta de baixo é mais longa
        return Vector(p)
    tp = PN.TuboPano("manga_esquerda", 61, 64, pos0)
    tp.capturar()
    m = ctx["m"]
    # linhas: densas no cotovelo (5 por dobra), folgadas no resto
    dens = lambda t: 1 + 1.6 * math.exp(-((t - tE) * comp / 0.10) ** 4)  # noqa: E731
    tt = np.linspace(0, 1, 400)
    ac = np.concatenate([[0], np.cumsum([dens(x) for x in tt[1:]])])
    us = list(np.interp(np.linspace(0, ac[-1], 26), ac, tt))
    comp_b = tp.comprimento()
    us = [u for u in us if u < 1 - (max(BORDAS) + 0.006) / comp_b] + [1 - d / comp_b for d in sorted(BORDAS, reverse=True)] + [1.0]
    cortes = [(round(s * 32) / 32, 1 - L / comp_b) for s, L in c["cortes"]]
    rr = random.Random(5)
    gs = {s0: (PN.abertura(rr, tt_, 0.010), PN.abertura(rr, tt_, 0.010)) for s0, tt_ in cortes}
    ob = PN.malha_leve(tp, "manga_esquerda", [k / 32 for k in range(32)], us, rasgos_g=gs, cortes=cortes,
                       mats=[material(m, n) for n in MATS["manga_esquerda"]])
    eixo_pts = CL[::8]
    PN.orientar_normais(ob, lambda q: Vector(eixo_pts[np.linalg.norm(eixo_pts - np.array(q), axis=1).argmin()]))
    # por fora do braço, do tronco e da saia
    saia = ctx.get("habito_saia")
    n_proj = 0
    alvos = [PN.arvore(corpo), PN.arvore(tronco)] + ([PN.arvore(saia)] if saia is not None else [])
    for _ in range(3):
        for v in ob.data.vertices:
            for t in alvos:
                loc, nor, _f, _d = t.find_nearest(v.co, 0.045)
                if loc is None:
                    continue
                d_ = (v.co - loc).dot(nor)
                if d_ < 0.009:
                    v.co = v.co + nor * (0.009 - d_)
                    n_proj += 1
        PN.alisar(ob, 1, 0.25)
    st = PN.ler_st(ob)
    gravar_prega(ob, [dobras(float(t), float(s_))[1] for s_, t in st])
    emb = PN.embolo(ob)
    co_f = PN.coords(ob, False)
    rel = {"embolo_pct": round(emb[0], 2), "embolo_dot05_pct": round(emb[1], 1),
           "penetracao_na_pose_mm": {n: PN.penetracao(co_f, PN.arvore(o), 0.05) for n, o in (("corpo", corpo), ("tunica", tronco))},
           "projetados": n_proj, "dobras_cotovelo": c["N_DOBRAS"],
           "boca_z_na_pose": round(float(co_f[:, 2].min()), 3)}
    relevo = relevo_debrum(ob, borda_barra(ob))
    PN.espessura(ob, ESP["manga_esquerda"], 1, relevo)
    t_ = PN.ler_st(ob)[:, 1]
    wf = lisa(tE - 0.17, tE + 0.17, t_)
    pesos = {P + "LeftArm": 1 - wf, P + "LeftForeArm": wf}
    Vr = para_repouso(PN.coords(ob, False), pesos, matrizes_osso(arm, pesos))
    ob.data.vertices.foreach_set("co", Vr.ravel())
    ob.data.update()
    H.pose_descanso(arm)
    bpy.data.objects.remove(tp.ob, do_unlink=True)
    return ob, rel, extra_pesos(pesos)


SIM = {"habito_saia": sim_saia, "escapulario": sim_escapulario, "manga_esquerda": sim_manga}


# ==========================================================================
# Leitura (modelo.py) e execução
# ==========================================================================

def ler_receita():
    f = PASTA / "receita.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def ler_peca(nome, mat_por_nome):
    return PN.ler(PASTA / f"{nome}.npz", nome, mat_por_nome)


def principal(pecas):
    from blender_lib import carregar_design, preparar_cena, materiais_da_paleta
    t0 = time.time()
    design = carregar_design(AQUI)
    preparar_cena()
    bpy.context.scene.render.fps = 24
    m = materiais_da_paleta(design["paleta"], design.get("materiais"))
    corpo, arm = H.criar_humano(design["humano"], m["pele"], olhos=m["olhos"], altura_m=design["altura_m"])
    H.tpose(arm)
    ajustar_olhos(corpo)
    b = base(corpo, arm, m["habito"])
    h = hash_entradas(b["hash_geo"])
    ctx = dict(corpo=corpo, arm=arm, m=m, **b)
    receita = ler_receita()
    receita.setdefault("pecas", {})
    pedidas = set(pecas or ORDEM)
    if pedidas & {"mozeta", "capuz"}:            # um pano só: as duas saem juntas
        pedidas |= {"mozeta", "capuz"}

    def guardar(nome, ob, rel, extra, t1):
        rel["tempo_s"] = round(time.time() - t1, 1)
        rel["triangulos"] = PN.tris(ob)
        PN.gravar(ob, PASTA / f"{nome}.npz", nomes_mat=MATS[nome], extra=extra)
        rel["npz_kb"] = round((PASTA / f"{nome}.npz").stat().st_size / 1024, 1)
        receita["pecas"][nome] = {"medidas": rel, "extra": {k: (v.tolist() if hasattr(v, "tolist") else v)
                                                             for k, v in extra.items() if not k.startswith("pesos")}}
        log(nome, json.dumps(rel, ensure_ascii=False))
        ctx[nome] = ob
        if "pesos" in extra:
            aplicar_extra_pesos(ob, extra, arm)
    receita["pecas"] = {k: v for k, v in receita["pecas"].items() if k in ORDEM}
    for nome in ORDEM:
        t1 = time.time()
        if nome == "mozeta" and nome in pedidas:
            log("=== capuz + mozeta ===")
            pecas_c, rel = sim_capelo(ctx)
            for n2, (ob, extra) in pecas_c.items():
                guardar(n2, ob, dict(rel), extra, t1)
        elif nome in ctx:
            continue
        elif nome in pedidas:
            log(f"=== {nome} ===")
            ob, rel, extra = SIM[nome](ctx)
            guardar(nome, ob, rel, extra, t1)
        elif (PASTA / f"{nome}.npz").exists():
            ctx[nome], ex_ = PN.ler(PASTA / f"{nome}.npz", nome, lambda n: material(m, n))
            if "pesos" in ex_:
                aplicar_extra_pesos(ctx[nome], ex_, arm)
        else:
            log(f"{nome}: sem .npz; a cadeia para aqui")
            break
    receita["hash_entradas"] = h
    receita["hash_geometria"] = b["hash_geo"]
    receita["parametros"] = {"saia": SAIA, "escapulario": ESCAP, "capelo": CAPELO,
                             "manga_esquerda": MANGA, "espessura_m": ESP, "linhas_debrum_m": BORDAS,
                             "tunica_m": TUNICA_AFAST, "manga_direita_m": MANGA_D_AFAST, "meias_m": MEIAS_AFAST}
    receita["tempo_total_s"] = round(time.time() - t0, 1)
    receita["tamanho_total_kb"] = round(sum((PASTA / f"{n}.npz").stat().st_size for n in ORDEM
                                           if (PASTA / f"{n}.npz").exists()) / 1024, 1)
    (PASTA / "receita.json").write_text(json.dumps(receita, ensure_ascii=False, indent=1), encoding="utf-8")
    log("pronto em", receita["tempo_total_s"], "s; hash", h, "; .npz", receita["tamanho_total_kb"], "kB")
    if os_env("PANO_SALVAR"):
        bpy.ops.wm.save_as_mainfile(filepath=os_env("PANO_SALVAR"))


def os_env(k):
    import os
    return os.environ.get(k)


if __name__ == "__main__":
    principal([a for a in sys.argv[1:] if not a.startswith("-")])
