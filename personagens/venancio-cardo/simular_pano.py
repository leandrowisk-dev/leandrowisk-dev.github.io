"""Pano simulado do Venâncio Cardo (OFFLINE). Rodar:

    python3 personagens/venancio-cardo/simular_pano.py               # cadeia inteira
    python3 personagens/venancio-cardo/simular_pano.py capuz cauda   # só essas peças

Monta o corpo, a túnica justa, a manga direita e as meias exatamente como o
modelo.py (função `base`, que o modelo.py também usa) e roda a cadeia de dentro
para fora: saia → escapulário → mozeta → capuz (casca procedural) → cauda →
manga esquerda. Cada peça colide com o corpo e com as camadas de baixo.
As peças não pedidas são lidas do .npz anterior.

Grava `pano/<peça>.npz` (malha assentada, já reamostrada, com espessura, avesso,
debrum e os atributos `pano_*`) e `pano/receita.json` (parâmetros, medidas e o
hash das entradas). O modelo.py só lê; se o hash não bater, ele avisa para rodar
este script de novo. Ver modelo.md, "Pano simulado".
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
PECAS_PANO = {"habito_saia", "escapulario", "mozeta", "capuz", "cauda", "manga_esquerda"}
ORDEM = ("habito_saia", "escapulario", "mozeta", "capuz", "cauda", "manga_esquerda")
FONTES = (pathlib.Path(__file__).resolve(), AQUI.parents[1] / "estudio" / "pano.py")

# ---- camadas justas (casca) — as mesmas no modelo.py ----
TUNICA_AFAST = 0.0045        # design: túnica justa 4–5 mm
MANGA_D_AFAST = 0.0055       # 1 mm por fora da túnica na sobreposição da cava
MEIAS_AFAST = 0.0035
# ---- cinto ----
Z_CINTO, R_CORDA, CINTO_YC, N_CINTO = 1.0, 0.013, -0.035, 72
# ---- espessuras do pano (fino: 2–4 mm, guia + Diretor) ----
ESP = {"habito_saia": 0.0035, "escapulario": 0.003, "mozeta": 0.003, "capuz": 0.003,
       "cauda": 0.0025, "manga_esquerda": 0.003}
BORDAS = (0.016, 0.009, 0.004)        # linhas do debrum (4,5 mm·exp(-(d/5 mm)²)) e do sulco (16 mm)
MATS = {"habito_saia": ["habito", "habito__avesso"],
        "escapulario": ["tinta_preta", "tinta_preta"],
        "mozeta": ["cinza_mortalha__la", "cinza_mortalha__avesso"],
        "capuz": ["cinza_mortalha__la", "tinta_preta"],
        "cauda": ["cinza_mortalha__la", "cinza_mortalha__avesso"],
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


def bvh_pontos(ob):
    return PN.arvore(ob)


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


def mover_ate_sair(ob, arvs, folga, direcao_fn, passo=0.004, max_passos=40, filtro=None):
    """Pré-passe: nenhum ponto começa dentro de um colisor (+ folga)."""
    n = 0
    for v in ob.data.vertices:
        p = v.co.copy()
        if filtro is not None and not filtro(p):
            continue
        d = direcao_fn(p)
        for _ in range(max_passos):
            ok = True
            for t in arvs:
                loc, nor, _i, _d = t.find_nearest(p, folga + 0.02)
                if loc is not None and (p - loc).dot(nor) < folga:
                    ok = False
                    break
            if ok:
                break
            p += d * passo
        if p != v.co:
            n += 1
            v.co = p
    ob.data.update()
    return n


# ==========================================================================
# 1. Saia em godê
# ==========================================================================

SAIA = dict(NC=144, NR=60, FIM=200, Z0=1.02, H=0.925, H_COSTAS=0.04, RB0=0.49, NPREGAS=9, onda=0.012, folga_cos=0.012,
            massa=0.9, tensao=40, compressao=15, flexao=25, ar=5.0, qualidade=8,
            cortes=[(0.31, 0.24), (0.69, 0.19), (0.44, 0.28), (0.57, 0.13)])   # (s, comprimento m): atrás das pernas


def sim_saia(ctx):
    """Godê de verdade: um cone de pano (barra com ~2,5x o perímetro da cintura),
    preso no cós rente à túnica; a gravidade comprime o círculo de baixo e ele
    flamba nas pregas (godê), colidindo com o corpo. Os cortes só abrem na malha
    final (sem abas soltas na simulação)."""
    c = SAIA
    corpo, tronco, meias = ctx["corpo"], ctx["tronco"], ctx["meias"]
    co_t = PN.coords(tronco, False)
    faixa = co_t[np.abs(co_t[:, 2] - c["Z0"]) < 0.012]
    yc0 = float((faixa[:, 1].min() + faixa[:, 1].max()) / 2)
    rx0 = float(np.abs(faixa[:, 0]).max()) + c["folga_cos"]
    ry0 = float((faixa[:, 1].max() - faixa[:, 1].min()) / 2) + c["folga_cos"]
    PN.colisor(corpo, fora=0.022, dentro=0.03)
    PN.colisor(tronco, fora=0.008, dentro=0.02)
    rnd = random.Random(7)
    fases = [rnd.uniform(0, 6.28) for _ in range(3)]

    def pos0(t, s, lado):
        a = 2 * math.pi * s
        aw = a + 0.10 * math.sin(3 * a + fases[0]) + 0.06 * math.sin(5 * a + fases[1])
        z = c["Z0"] - (c["H"] + c["H_COSTAS"] * (0.5 - 0.5 * math.cos(a))) * t
        onda = c["onda"] * suave(0.0, 0.35, t) * math.cos(c["NPREGAS"] * aw + fases[2])
        rx = rx0 + (c["RB0"] - rx0) * t + onda
        ry = ry0 + (c["RB0"] - 0.03 - ry0) * t + onda
        yc = yc0 + 0.02 * t
        return Vector((rx * math.sin(a), yc - ry * math.cos(a), z))

    tp = PN.TuboPano("habito_saia", c["NR"], c["NC"], pos0)
    tp.grupo("pin", lambda t: 1.0 if t <= 0.035 else (0.4 if t <= 0.05 else 0.0))
    PN.configurar_pano(tp.ob, massa=c["massa"], tensao=c["tensao"], compressao=c["compressao"],
                       cisalh=c["tensao"] * 0.4, flexao=c["flexao"], ar=c["ar"], qualidade=c["qualidade"],
                       dist_col=0.005, fim=c["FIM"], passos_col=5)
    ts = PN.simular(c["FIM"], log, 50)
    mov = PN.movimento_final(tp.ob, c["FIM"])
    tp.capturar()
    PN.tirar_colisor(corpo)
    PN.tirar_colisor(tronco)
    if os_env("PANO_DEBUG"):
        np.save(os_env("PANO_DEBUG") + "/saia_D.npy", tp.D)
    bruto = perna_fora_peca(tp.ob, meias)
    co_b = PN.coords(tp.ob, False)
    xb = float(co_b[:, 0].max() - co_b[:, 0].min())
    log("saia bruta: perna fora", bruto, "largura", round(xb, 3), "pen corpo", PN.penetracao(co_b, PN.arvore(corpo), 0.05))
    # ---- malha leve: barra limpa (frente 2 cm mais curta), 4 cortes reais em V ----
    comp = tp.comprimento()
    t_fim = lambda s: 1.0 - 0.012 * (0.5 + 0.5 * math.cos(2 * math.pi * s)) / comp  # noqa: E731
    cortes = [(round(s * 72) / 72, 1 - L / comp) for s, L in c["cortes"]]
    rr = random.Random(1348)
    gs = {s0: (PN.abertura(rr, tt, 0.0022), PN.abertura(rr, tt, 0.0022)) for s0, tt in cortes}
    m = ctx["m"]
    ob = PN.malha_leve(tp, "habito_saia", [k / 72 for k in range(72)], PN.linhas_com_borda(17, comp, BORDAS),
                       t_fim=t_fim, rasgos_g=gs, mats=[material(m, n) for n in MATS["habito_saia"]],
                       cortes=cortes)
    PN.alisar(ob, 1)
    PN.orientar_normais(ob, lambda q: Vector((0, -0.02, q.z)))
    n_proj = PN.empurrar_fora(ob, [meias, tronco], ESP["habito_saia"] + 0.005)
    rel = relatorio_folha(ob, {"corpo": corpo, "tunica": tronco, "meias": meias})
    rel.update(sim_s=round(ts, 1), movimento_ultimo_quadro_mm=round(mov, 2), projetados=n_proj)
    rel["perna_fora_tpose"] = perna_fora_peca(ob, meias)

    def vinco(i, co, st, mm, per):           # costura do meio das costas (s = 0,5), abaixo do cós
        if st is None or per is None:
            return 0.0
        dx = abs(float(st[0]) - 0.5) * float(per)
        return -0.002 * math.exp(-(dx / 0.008) ** 2) * suave(0.06, 0.12, float(st[1]))
    relevo = relevo_debrum(ob, borda_barra(ob), vinco)
    at = ob.data.attributes.new("pano_barra", "FLOAT", "POINT")
    at.data.foreach_set("value", PN.ler_attr(ob, "pano_borda"))
    PN.espessura(ob, ESP["habito_saia"], 1, relevo)
    rel["penetracao_avesso_mm"] = penetracao_interna(ob, {"tunica": tronco, "meias": meias})
    xs = PN.coords(ob, avaliado=False)
    rel["largura_barra_m"] = round(float(xs[:, 0].max() - xs[:, 0].min()), 3)
    rel["largura_cos_m"] = round(float(2 * rx0), 3)
    rel["barra_z_frente_tras"] = [round(float(xs[xs[:, 1] < -0.1][:, 2].min()), 3),
                                  round(float(xs[xs[:, 1] > 0.1][:, 2].min()), 3)]
    bpy.data.objects.remove(tp.ob, do_unlink=True)
    return ob, rel, {"comprimento_m": round(comp, 3), "cortes": cortes}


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

ESCAP = dict(L=0.28, z_frente=0.45, z_costas=0.235, folga=0.016, NC=11, passo=0.025, FIM=200,
             massa=0.55, tensao=40, cisalh=10, flexao=2.5, ar=8.0, qualidade=10, raio_quina=0.02)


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
    c = ESCAP
    corpo, tronco, saia, meias = ctx["corpo"], ctx["tronco"], ctx["habito_saia"], ctx["meias"]
    rs = anel_cinto(PN.arvore(tronco, saia))
    corda = corda_costas(rs)
    arv = PN.arvore(corpo, tronco, saia, corda)
    co_cs = np.vstack([PN.coords(corpo, False), PN.coords(tronco, False)])
    xs = np.linspace(-c["L"] / 2, c["L"] / 2, c["NC"])
    caminhos, t_topo = [], []

    def env(x, z, lado):
        o = Vector((x, -1.0 * lado, z))
        hit = arv.ray_cast(o, Vector((0, lado, 0)), 2.0)[0]
        return None if hit is None else hit.y

    for x in xs:
        # frente: de cima (z 1,25) para baixo, só vai para fora (-y); sob a corda, rente
        y_corda = env(x, Z_CINTO, 1)
        y_corda = (y_corda if y_corda is not None else -0.15) - 0.006
        fr, yprev = [], None
        for z in np.arange(1.25, c["z_frente"] - 0.011, -0.01):
            y = env(x, z, 1)
            y = (y - c["folga"]) if y is not None else yprev      # raio passou ao lado do corpo: segue reto
            if z > Z_CINTO + 0.045:
                yprev = y if yprev is None else min(y, yprev)
            elif z > Z_CINTO - 0.02:            # a corda aperta o painel contra a saia
                w = suave(Z_CINTO + 0.045, Z_CINTO + 0.01, z)
                yprev = (1 - w) * yprev + w * y_corda
            else:
                yprev = min(y, yprev)
            fr.append(Vector((yprev, z)))
        # costas: só vai para fora (+y), por cima da corda e da saia
        ct, yprev = [], None
        for z in np.arange(1.25, c["z_costas"] - 0.011, -0.01):
            y = env(x, z, -1)
            y = (y + c["folga"]) if y is not None else yprev
            yprev = y if yprev is None else max(y, yprev)
            ct.append(Vector((yprev, z)))
        # alto: casco convexo dos ombros nessa fatia + 1,2 cm
        sel = (np.abs(co_cs[:, 0] - x) < 0.015) & (co_cs[:, 2] > 1.20) & (co_cs[:, 2] < 1.50)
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
        arco = [p for p in arco if fr[0].x + 0.005 < p.x < ct[0].x - 0.005 and p.y > 1.25]
        pl = list(reversed(fr)) + arco + ct
        # suaviza o caminho (sem mexer nas pontas)
        for _ in range(6):     # alisa sem deixar o caminho entrar no corpo (quina do ombro)
            pl = [pl[0]] + [(pl[i - 1] + 2 * pl[i] + pl[i + 1]) / 4 for i in range(1, len(pl) - 1)] + [pl[-1]]
            for i, q in enumerate(pl):
                p3 = Vector((x, q.x, q.y))
                loc, nor, _f, _d = arv.find_nearest(p3, 0.1)
                if loc is None:
                    continue
                dd = (p3 - loc).dot(nor)
                fol = 0.012 if q.y > 1.2 else c["folga"]
                if dd < fol:
                    n2 = Vector((nor.y, nor.z))
                    if n2.length > 1e-6:
                        pl[i] = q + n2.normalized() * (fol - dd)
        L = [0.0]
        for i in range(1, len(pl)):
            L.append(L[-1] + (pl[i] - pl[i - 1]).length)
        k_top = max(range(len(pl)), key=lambda i: pl[i].y)
        caminhos.append((pl, L))
        t_topo.append(L[k_top])
    T_TOP = float(np.mean([tt / cm[1][-1] for tt, cm in zip(t_topo, caminhos)]))
    Rq, meia = c["raio_quina"], c["L"] / 2

    def corte(s):                    # quinas levemente arredondadas na barra
        e = abs(2 * s - 1) * meia
        if e <= meia - Rq:
            return 0.0
        q = (e - (meia - Rq)) / Rq
        return Rq * (1 - math.sqrt(max(0.0, 1 - q * q)))

    def ponto(j, arc):
        pl, L = caminhos[j]
        arc = min(max(arc, 0.0), L[-1])
        k = max(1, next((i for i in range(1, len(L)) if L[i] >= arc - 1e-12), len(L) - 1))
        u = (arc - L[k - 1]) / max(1e-12, L[k] - L[k - 1])
        q = pl[k - 1].lerp(pl[k], u)
        return q

    def pos0(t, s, lado):
        j = int(round(s * (c["NC"] - 1)))
        pl, L = caminhos[j]
        tt = t_topo[j]
        cq = corte(s)
        if t <= T_TOP:
            arc = cq + (tt - cq) * (t / T_TOP)
        else:
            arc = tt + (L[-1] - cq - tt) * ((t - T_TOP) / (1 - T_TOP))
        q = ponto(j, arc)
        return Vector((xs[j], q.x, q.y))

    comp = float(np.mean([cm[1][-1] for cm in caminhos]))
    NR = int(comp / c["passo"]) + 1
    tp = PN.TuboPano("escapulario", NR, c["NC"], pos0, fechado=False)
    D0 = PN.coords(tp.ob, False)
    st0 = {}
    for r, t in enumerate(tp.ts):
        for jj, (s, _l, _k) in enumerate(tp.slots):
            st0[int(tp.idx[r, jj])] = (s, t)
    g = tp.ob.vertex_groups.new(name="pin")
    for i, p in enumerate(D0):
        y, z = p[1], p[2]
        # O alto segue o envelope do corpo (preso: no peito o painel cai reto do
        # peitoral até a corda, que o aperta); abaixo da corda (frente) e da
        # cintura (costas) o pano cai solto sobre a saia.
        if y < -0.02:       # frente: a corda passa por cima em z≈1,00
            w = 1.0 if z >= Z_CINTO - 0.015 else (0.5 if z >= Z_CINTO - 0.04 else 0.0)
        else:               # costas: o painel passa por cima da corda
            w = 1.0 if z >= 1.10 else (0.5 if z >= 1.06 else 0.0)
        if w > 0:
            g.add([i], w, "REPLACE")
    for o, f in ((corpo, 0.012), (tronco, 0.007), (saia, 0.007), (corda, 0.005)):
        PN.colisor(o, fora=f, dentro=0.012)
    PN.configurar_pano(tp.ob, massa=c["massa"], tensao=c["tensao"], compressao=c["tensao"], cisalh=c["cisalh"],
                       flexao=c["flexao"], ar=c["ar"], qualidade=c["qualidade"], dist_col=0.005, fim=c["FIM"])
    ts = PN.simular(c["FIM"], log, 80)
    mov = PN.movimento_final(tp.ob, c["FIM"])
    tp.capturar()
    for o in (corpo, tronco, saia, corda):
        PN.tirar_colisor(o)
    # ---- malha leve: colunas e linhas do debrum nas 4 bordas ----
    W = c["L"]
    bord = sorted(BORDAS)
    s_cols = sorted(set([0.0] + [d / W for d in bord] + [1 - d / W for d in bord] + [1.0]
                        + [0.5 + k * 0.11 for k in range(-3, 4)]))
    n_meio = int(comp / 0.04)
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
    n_proj += PN.empurrar_fora(ob, [corda], 0.004)
    rel = relatorio_folha(ob, {"corpo": corpo, "tunica": tronco, "saia": saia, "corda": corda})
    rel.update(sim_s=round(ts, 1), movimento_ultimo_quadro_mm=round(mov, 2), projetados=n_proj)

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
    return ob, rel, {"t_ombro": round(T_TOP, 4), "comprimento_m": round(comp, 3)}


# ==========================================================================
# 3. Mozeta (assenta antes do capuz; o capuz fica por cima)
# ==========================================================================

MOZ = dict(NC=96, NR=20, FIM=420, Z_GOLA=1.475, massa=0.5, flexao=15, ar=25, tensao=40, qualidade=10,
           phil=12, phif=48, rasgos=[(0.40, 0.08), (0.61, 0.06)])


def sim_mozeta(ctx):
    c = MOZ
    corpo, tronco, esc = ctx["corpo"], ctx["tronco"], ctx["escapulario"]
    C = Vector((0, -0.02))
    R0 = 0.085
    pts = []
    for o in (corpo, tronco, esc):
        co = PN.coords(o, False)
        pts.append(co[(co[:, 2] < 1.52) & (co[:, 2] > 1.0)])
    Pp = np.vstack(pts)
    ang = np.arctan2(Pp[:, 0] - C.x, -(Pp[:, 1] - C.y))
    rho = np.hypot(Pp[:, 0] - C.x, Pp[:, 1] - C.y)
    Zg = c["Z_GOLA"]

    def r_inicio(a, larg=math.radians(6)):
        da = np.abs((ang - a + np.pi) % (2 * np.pi) - np.pi)
        sel = (da < larg) & (Pp[:, 2] > Zg - 0.03) & (Pp[:, 2] < Zg + 0.01)
        return max(R0, float(rho[sel].max()) + 0.015) if sel.any() else R0

    R_INI = [r_inicio(2 * math.pi * k / 96) for k in range(96)]
    R_INI = [max(R_INI[(k + j) % 96] for j in range(-4, 5)) for k in range(96)]
    PHI_L, PHI_F = math.radians(c["phil"]), math.radians(c["phif"])

    def comprimento(a):   # frente em ponta redonda (~1,30), lados até o meio do braço, costas ~1,22
        cc = math.cos(a)
        return 0.235 - 0.045 * max(0.0, cc) + 0.035 * max(0.0, cc) ** 6 + 0.04 * max(0.0, -cc) ** 1.5

    def pos0(t, s, lado):
        a = 2 * math.pi * s
        k = s * 96
        k0 = int(k) % 96
        f = k - int(k)
        r0 = R_INI[k0] * (1 - f) + R_INI[(k0 + 1) % 96] * f
        cc = abs(math.cos(a))
        phi = PHI_L + (PHI_F - PHI_L) * cc ** 2
        r_lim = 0.31 + (0.205 - 0.31) * cc ** 2
        sL = t * comprimento(a)
        L1 = (r_lim - r0) / math.cos(phi)
        if sL <= L1:
            r, z = r0 + sL * math.cos(phi), Zg - sL * math.sin(phi)
        else:
            r, z = r_lim, Zg - L1 * math.sin(phi) - (sL - L1)
        return Vector((C.x + r * math.sin(a), C.y - r * math.cos(a), z))

    def comp_s(s):
        return comprimento(2 * math.pi * s)
    rasgos = [(s, 1 - L / comp_s(s)) for s, L in c["rasgos"]]
    tp = PN.TuboPano("mozeta", c["NR"], c["NC"], pos0, rasgos=rasgos)
    arvs = [PN.arvore(o) for o in (corpo, tronco, esc)]
    n_sub = mover_ate_sair(tp.ob, arvs, 0.022,                 # gola: para fora (o queixo está em cima)
                           lambda p: Vector((p.x - C.x, p.y - C.y, 0.0)).normalized(), passo=0.004,
                           filtro=lambda p: p.z > Zg - 0.03)
    n_sub += mover_ate_sair(tp.ob, arvs, 0.022, lambda p: Vector((0, 0, 1)), passo=0.004,
                            filtro=lambda p: p.z <= Zg - 0.03)
    tp.grupo("pin", lambda t: 1.0 if t <= 0.05 else (0.5 if t <= 0.11 else 0.0))
    for o, f in ((corpo, 0.02), (tronco, 0.012), (esc, 0.007)):
        PN.colisor(o, fora=f, dentro=0.012)
    PN.configurar_pano(tp.ob, massa=c["massa"], tensao=c["tensao"], compressao=c["tensao"],
                       cisalh=c["tensao"] / 2, flexao=c["flexao"], ar=c["ar"], qualidade=c["qualidade"],
                       dist_col=0.005, fim=c["FIM"])
    ts = PN.simular(c["FIM"], log, 65)
    mov = PN.movimento_final(tp.ob, c["FIM"])
    tp.capturar()
    for o in (corpo, tronco, esc):
        PN.tirar_colisor(o)
    comp = tp.comprimento()
    rr = random.Random(77)
    gs = {s0: (PN.abertura(rr, tt, 0.010), PN.abertura(rr, tt, 0.010)) for s0, tt in tp.rasgos}
    m = ctx["m"]
    ob = PN.malha_leve(tp, "mozeta", [k / 84 for k in range(84)], PN.linhas_com_borda(12, comp, BORDAS),
                       rasgos_g=gs, mats=[material(m, n) for n in MATS["mozeta"]])
    PN.alisar(ob, 2)
    PN.orientar_normais(ob, lambda q: Vector((0, -0.02, min(q.z, 1.40))))
    n_proj = PN.empurrar_fora(ob, [corpo, tronco, esc], ESP["mozeta"] + 0.005)
    rel = relatorio_folha(ob, {"corpo": corpo, "tunica": tronco, "escapulario": esc})
    rel.update(sim_s=round(ts, 1), movimento_ultimo_quadro_mm=round(mov, 2), projetados=n_proj + n_sub)
    relevo = relevo_debrum(ob, borda_barra(ob))
    PN.espessura(ob, ESP["mozeta"], 1, relevo)
    rel["penetracao_avesso_mm"] = penetracao_interna(ob, {"tunica": tronco, "escapulario": esc})
    co = PN.coords(ob, avaliado=False)
    rel["largura_m"] = round(float(co[:, 0].max() - co[:, 0].min()), 3)
    rel["barra_z_frente_costas"] = [round(float(co[(co[:, 1] < -0.08) & (np.abs(co[:, 0]) < 0.1)][:, 2].min()), 3),
                                    round(float(co[(co[:, 1] > 0.05) & (np.abs(co[:, 0]) < 0.1)][:, 2].min()), 3)]
    bpy.data.objects.remove(tp.ob, do_unlink=True)
    return ob, rel, {}


# ==========================================================================
# 4. Capuz (casca procedural sobre a mozeta assentada: receita do guia)
# ==========================================================================

CAPUZ = dict(C=(0.0, -0.045, 1.615), VOL=0.032, OG=0.018, BICO=0.055, ABA=0.06,
             dir_bico=(0.0, 0.82, 0.57), A_X=0.068, Z0=1.505, Z1=1.650, folga_aba=0.025,
             N_AZ=48, N_EL=17, N_DESC=5, dobras=0.0, R_GOLA=0.118)


def _se(x, z, ax, zc, az):
    n = 3.2 if z > zc else 2.2
    return ((abs(x) / ax) ** n + (abs(z - zc) / az) ** n) ** (1 / n)


def capuz(ctx):
    c = CAPUZ
    corpo, tronco, moz, esc = ctx["corpo"], ctx["tronco"], ctx["mozeta"], ctx["escapulario"]
    CO, W = ctx["CO"], ctx["W_CAB"]
    C = Vector(c["C"])
    # cabeça (pele com peso de Head): alcance em cada direção
    bm = bmesh.new()
    bm.from_mesh(corpo.data)
    bm.verts.ensure_lookup_table()
    fora = [f for f in bm.faces if min(W[v.index] for v in f.verts) < 0.5]
    bmesh.ops.delete(bm, geom=fora, context="FACES")
    t_cab = BVHTree.FromBMesh(bm)
    bm.free()
    dir_b = Vector(c["dir_bico"]).normalized()

    def shell(d):
        d = d.normalized()
        hit = t_cab.ray_cast(C + d * 0.45, -d, 0.45)[0]
        r = (hit - C).length if hit is not None else 0.10
        r += c["VOL"]
        r += c["BICO"] * max(0.0, (d.dot(dir_b) - 0.62) / 0.38) ** 1.6      # gota deitada: bico atrás
        p = C + d * r
        p.z += c["OG"] * math.exp(-(p.x / 0.045) ** 2) * suave(0.55, 0.97, d.z)   # ogiva baixa e redonda
        frente = suave(0.40, 0.85, -d.y)
        p.y -= c["ABA"] * frente * suave(-0.55, -0.15, d.z)                    # túnel do rosto (aba)
        p.z -= 0.012 * frente * suave(0.15, 0.55, d.z)                         # a aba cai sobre a testa
        return p

    N_AZ, N_EL, N_D = c["N_AZ"], c["N_EL"], c["N_DESC"]
    zc_ab, az_ab = (c["Z0"] + c["Z1"]) / 2, (c["Z1"] - c["Z0"]) / 2
    t_sup = PN.arvore(moz, tronco, esc, corpo)
    t_moz = PN.arvore(moz)
    # borda de baixo: um anel liso logo por fora da gola da mozeta (capuz e mozeta
    # são uma peça: o capuz cobre a gola e a costura fica escondida por baixo dele)
    co_m, st_m = PN.coords(moz, False), PN.ler_st(moz)
    gola = co_m[st_m[:, 1] < 1e-4]
    ang_g = np.arctan2(gola[:, 0], -(gola[:, 1] + 0.02))
    rho_g = np.hypot(gola[:, 0], gola[:, 1] + 0.02)
    anel = []
    for k in range(N_AZ):
        ph = 2 * math.pi * k / N_AZ
        da = np.abs((ang_g - ph + np.pi) % (2 * np.pi) - np.pi)
        sel = da < math.radians(14)
        rc = float(rho_g[sel].max()) if sel.any() else 0.11
        anel.append(rc + 0.014)
    for _ in range(4):
        anel = [(anel[k - 1] + 2 * anel[k] + anel[(k + 1) % N_AZ]) / 4 for k in range(N_AZ)]
    zb = []
    for k in range(N_AZ):
        ph = 2 * math.pi * k / N_AZ
        bx, by = anel[k] * math.sin(ph), -0.02 - anel[k] * math.cos(ph)
        hit = t_moz.ray_cast(Vector((bx, by, 2.0)), Vector((0, 0, -1)), 2.0)[0]
        zb.append(hit.z + 0.004 if hit is not None else None)
    zm = float(np.median([z for z in zb if z is not None]))
    zb = [z if z is not None else zm for z in zb]
    for _ in range(4):
        zb = [(zb[k - 1] + 2 * zb[k] + zb[(k + 1) % N_AZ]) / 4 for k in range(N_AZ)]
    colunas = []
    for k in range(N_AZ):
        ph = 2 * math.pi * k / N_AZ                      # 0 = frente, + = esquerda (+X)
        cf = math.cos(ph)
        e_j = math.radians(-24 + 10 * max(0.0, -cf) - 16 * max(0.0, cf) ** 2)  # frente desce sob o queixo
        es = [math.radians(84) + (e_j - math.radians(84)) * i / (N_EL - 1) for i in range(N_EL)]
        col = [shell(Vector((math.cos(e) * math.sin(ph), -math.cos(e) * math.cos(ph), math.sin(e)))) for e in es]
        rad = Vector((math.sin(ph), -math.cos(ph), 0))
        B = Vector((0, -0.02, zb[k])) + rad * anel[k]
        Bi = B - rad * 0.02 + Vector((0, 0, 0.006))
        S, S0 = col[-1], col[-2]
        L = (B - S).length
        T0 = (S - S0).normalized() * L
        T1 = (B - Bi).normalized() * L
        for j in range(1, N_D + 1):
            u = j / N_D
            h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
            col.append(S * h00 + T0 * h10 + B * h01 + T1 * h11)
        colunas.append(col)
    NRc = len(colunas[0])
    verts = [C + Vector((0, 0, 0))]
    topo = shell(Vector((0, 0, 1)))
    verts[0] = topo
    for i in range(NRc):
        for k in range(N_AZ):
            verts.append(colunas[k][i])
    vid = lambda i, k: 1 + i * N_AZ + (k % N_AZ)  # noqa: E731
    faces = [(0, vid(0, k + 1), vid(0, k)) for k in range(N_AZ)]
    for i in range(NRc - 1):
        for k in range(N_AZ):
            faces.append((vid(i, k), vid(i, k + 1), vid(i + 1, k + 1), vid(i + 1, k)))
    casca_cheia = PN.malha("_capuz_cheio", verts, faces)
    PN.orientar_normais(casca_cheia, lambda q: C)
    # descida: casco do apoio + 1,8 cm (afinando para 4 mm na costura da mozeta) e dobras de 7 mm só embaixo
    i0 = N_EL - 1
    me = casca_cheia.data
    for it in range(4):
        for i in range(i0 + 1, NRc - 1):
            u = (i - i0) / (NRc - 1 - i0)
            folga = 0.018 + (0.004 - 0.018) * suave(0.35, 1.0, u)
            for k in range(N_AZ):
                v = me.vertices[vid(i, k)]
                loc, nor, _f, _d = t_sup.find_nearest(v.co, 0.2)
                if loc is not None and (v.co - loc).dot(nor) < folga:
                    v.co = loc + nor * folga
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        vs = [bm.verts[vid(i, k)] for i in range(i0 + 1, NRc - 1) for k in range(N_AZ)]
        bmesh.ops.smooth_vert(bm, verts=vs, factor=0.4, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.to_mesh(me)
        bm.free()
    for i in range(i0 + 1, NRc - 1):
        u = (i - i0) / (NRc - 1 - i0)
        for k in range(N_AZ):
            ph = 2 * math.pi * k / N_AZ
            v = me.vertices[vid(i, k)]
            rad = Vector((v.co.x, v.co.y + 0.02, 0)).normalized()
            v.co += rad * c["dobras"] * math.sin(10 * ph + 0.7) * math.sin(math.pi * u)
    me.update()
    t_casca = PN.arvore(casca_cheia)
    # ---- abertura do rosto: superelipse (topo reto, sem bico) com faixa de beirada ----
    fa = c["folga_aba"]
    obc = casca_cheia.copy()
    obc.data = casca_cheia.data.copy()
    obc.name = "capuz"
    bpy.context.scene.collection.objects.link(obc)
    bm = bmesh.new()
    bm.from_mesh(obc.data)
    apagar = [f for f in bm.faces if (f.calc_center_median() - C).normalized().y < -0.55
              and _se(f.calc_center_median().x, f.calc_center_median().z, c["A_X"] + fa, zc_ab, az_ab + fa) < 1.0]
    bmesh.ops.delete(bm, geom=apagar, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    borda = [v for v in bm.verts if v.is_boundary and (v.co - C).normalized().y < -0.4 and v.co.z > 1.42]

    def proj_y(x, z):
        hit = t_casca.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)), 2.0)[0]
        return hit.y if hit is not None else None
    for v in borda:
        r = _se(v.co.x, v.co.z, c["A_X"] + fa, zc_ab, az_ab + fa)
        v.co.x, v.co.z = v.co.x / r, zc_ab + (v.co.z - zc_ab) / r
        y = proj_y(v.co.x, v.co.z)
        if y is not None:
            v.co.y = y
    # ordena a borda (laço) e cria a faixa da beirada: linhas a 0, 4, 9 e 16 mm da borda
    adj = {}
    for e in bm.edges:
        if e.is_boundary and e.verts[0] in borda and e.verts[1] in borda:
            for a, b in ((e.verts[0], e.verts[1]), (e.verts[1], e.verts[0])):
                adj.setdefault(a, []).append(b)
    laco, ant, cur = [borda[0]], None, borda[0]
    while True:
        prox = [n for n in adj.get(cur, []) if n is not ant and n not in laco]
        if not prox:
            break
        ant, cur = cur, prox[0]
        laco.append(cur)
    dists = [fa - d for d in sorted(BORDAS, reverse=True)] + [fa]     # distância a partir do laço externo
    aneis = [laco]
    for dd in dists:
        anel = []
        for b in laco:
            x, z = b.co.x, b.co.z
            r = _se(x, z, c["A_X"], zc_ab, az_ab)
            Rx, Rz = x / r, zc_ab + (z - zc_ab) / r
            L = math.hypot(x - Rx, z - Rz)
            f = min(1.0, dd / max(L, 1e-6))
            qx, qz = x + (Rx - x) * f, z + (Rz - z) * f
            y = proj_y(qx, qz)
            anel.append(bm.verts.new((qx, y if y is not None else b.co.y, qz)))
        aneis.append(anel)
    for a1, a2 in zip(aneis, aneis[1:]):
        n = len(a1)
        for i in range(n):
            j = (i + 1) % n
            try:
                bm.faces.new((a1[i], a1[j], a2[j], a2[i]))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obc.data)
    bm.free()
    PN.orientar_normais(obc, lambda q: C if q.z > 1.5 else Vector((0, -0.02, q.z)))
    bpy.data.objects.remove(casca_cheia, do_unlink=True)
    obc.data.materials.clear()
    m = ctx["m"]
    for n in MATS["capuz"]:
        obc.data.materials.append(material(m, n))
    n_proj = PN.empurrar_fora(obc, [corpo], 0.018)
    n_proj += PN.empurrar_fora(obc, [moz], ESP["capuz"] + 0.002, filtro=lambda q: q.z < 1.52)
    rel = relatorio_folha(obc, {"corpo": corpo, "mozeta": moz})
    rel["projetados"] = n_proj

    def aceitar(a, b, sa, sb):          # só a abertura do rosto leva o debrum (a de baixo é a costura)
        return a[1] < -0.05 and b[1] < -0.05 and a[2] > 1.44 and b[2] > 1.44
    relevo = relevo_debrum(obc, aceitar)
    relevo = relevo * 1.25                # rolo de beirada da aba (≈ 1,2 cm de largura visível)
    PN.espessura(obc, ESP["capuz"], 1, relevo)
    rel["penetracao_avesso_mm"] = penetracao_interna(obc, {"corpo": corpo, "mozeta": moz})
    co = PN.coords(obc, False)
    rel["apice_z"] = round(float(co[:, 2].max()), 3)
    rel["aba_y_frente"] = round(float(co[:, 1].min()), 3)
    pb = shell(dir_b)
    extra = {"raiz_cauda": np.array(tuple(pb)), "centro": np.array(tuple(C))}
    return obc, rel, extra


# ==========================================================================
# 5. Cauda do capuz (liripipe): faixa simulada presa só na raiz
# ==========================================================================

CAUDA = dict(z_ponta=1.30, w0=0.075, w1=0.028, achatar=0.24, curva=0.22, NS=12, passo=0.012, folga=0.003)


def sim_cauda(ctx):
    """Cauda do capuz (liripipe): tubo de pano costurado e achatado que nasce na
    ponta de trás da ogiva e cai por gravidade numa linha limpa: reta no ar
    enquanto o capuz foge para a nuca, deitada sobre a mozeta quando a encontra
    (envelope monotônico, como o painel das costas do escapulário). Seção em
    meia-lua (as beiradas viram para o corpo), afinando de w0 a w1 até z_ponta.
    Não precisa de simulação: é a mesma regra do assentamento (só cai, nunca
    entra), sem o custo de 1 pano preso por um ponto só."""
    c = CAUDA
    corpo, tronco, moz, cap = ctx["corpo"], ctx["tronco"], ctx["mozeta"], ctx["capuz"]
    raiz = Vector(tuple(ctx["capuz_extra"]["raiz_cauda"]))
    t_env = PN.arvore(cap, moz, tronco, corpo)
    zs = list(np.arange(raiz.z, c["z_ponta"] - 1e-6, -c["passo"]))
    if zs[-1] > c["z_ponta"] + 1e-4:
        zs.append(c["z_ponta"])
    n = len(zs)
    def env(z, w):
        hit = t_env.ray_cast(Vector((0, 1.0, z)), Vector((0, -1, 0)), 2.0)[0]
        return (hit.y if hit is not None else raiz.y) + c["achatar"] * w / 2 + c["folga"]
    # o peso deita a cauda: linha reta da ponta da ogiva até encostar na mozeta
    # na ponta; onde o capuz ou a mozeta estão mais para fora, ela passa por cima
    y_fim = env(zs[-1], c["w1"])
    meio = []
    for i, z in enumerate(zs):
        u = i / (n - 1)
        w = c["w0"] + (c["w1"] - c["w0"]) * u
        y_lin = raiz.y + (y_fim - raiz.y) * u
        meio.append(Vector((0.0, max(env(z, w), y_lin), z)))
    meio[0] = raiz - Vector((0, 0.012, 0.004))     # nasce afundada na ponta da ogiva
    for _ in range(4):
        meio = [meio[0]] + [(meio[k - 1] + 2 * meio[k] + meio[k + 1]) / 4 for k in range(1, n - 1)] + [meio[-1]]
    L = [0.0]
    for k in range(1, n):
        L.append(L[-1] + (meio[k] - meio[k - 1]).length)
    verts, faces, st = [], [], []
    NS = c["NS"]
    for i, P in enumerate(meio):
        u = i / (n - 1)
        T = (meio[min(i + 1, n - 1)] - meio[max(i - 1, 0)]).normalized()
        N = Vector((0, 1, 0))
        N = (N - T * N.dot(T)).normalized()
        B = T.cross(N).normalized()
        w = c["w0"] + (c["w1"] - c["w0"]) * u
        if u > 0.93:                  # ponta arredondada
            w *= math.sqrt(max(0.0, 1 - ((u - 0.93) / 0.07) ** 2)) * 0.9 + 0.1 * (1 - u)
        d = c["achatar"] * w
        for k in range(NS):
            th = 2 * math.pi * k / NS
            ct, sn = math.cos(th), math.sin(th)
            off = B * (w / 2 * ct) + N * (d / 2 * sn - c["curva"] * w / 2 * ct * ct)
            verts.append(P + off)
            st.append((k / NS, u))
    for i in range(n - 1):
        for k in range(NS):
            a_, b_ = i * NS + k, i * NS + (k + 1) % NS
            faces.append((a_, b_, b_ + NS, a_ + NS))
    ponta = len(verts)
    verts.append(meio[-1] + (meio[-1] - meio[-2]).normalized() * 0.004)
    st.append((0.0, 1.0))
    for k in range(NS):
        a_, b_ = (n - 1) * NS + k, (n - 1) * NS + (k + 1) % NS
        faces.append((a_, b_, ponta))
    m = ctx["m"]
    ob = PN.malha("cauda", verts, faces, [material(m, nm) for nm in MATS["cauda"]])
    PN.orientar_normais(ob, lambda q: Vector((0, q.y - 0.001, q.z)))
    # avesso: a metade de baixo (que encosta no corpo) mostra o outro lado do pano
    for fi in range((n - 1) * NS):
        if fi % NS >= NS // 2:
            ob.data.polygons[fi].material_index = 1
    PN.gravar_st(ob, st)
    PN.gravar_m(ob, np.array([(s_ * (c["w0"] * 2.3), L[min(int(round(t_ * (n - 1))), n - 1)]) for s_, t_ in st]))
    PN.usar_m_como_uv(ob)
    at = ob.data.attributes.new("pano_folha", "INT", "FACE")
    at.data.foreach_set("value", [PN.FOLHA_FORA] * len(ob.data.polygons))
    PN.quinas(ob)
    n_proj = PN.empurrar_fora(ob, [moz, tronco], 0.003, filtro=lambda q: q.z < raiz.z - 0.06)
    co = PN.coords(ob, False)
    fora_raiz = co[co[:, 2] < raiz.z - 0.05]          # a raiz entra no capuz de propósito
    rel = {"embolo_pct": "n/a (tubo)",
           "penetracao_mm": {nm: PN.penetracao(fora_raiz, PN.arvore(o), 0.05)
                             for nm, o in (("corpo", corpo), ("mozeta", moz), ("capuz", cap))}}
    rel.update(projetados=n_proj, ponta_z=round(float(co[:, 2].min()), 3),
               raiz=[round(float(x), 3) for x in raiz], comprimento_m=round(L[-1], 3))
    return ob, rel, {}


# ==========================================================================
# 6. Manga pendente esquerda
# ==========================================================================

MANGA = dict(X0=0.32, X1=0.64, R0=0.064, R1=0.12, DROP=0.07, EXTX=0.05, NR=16, NC=48, FIM=160,
             massa=0.4, flexao=10, ar=6, tensao=40, qualidade=10, rasgos=[(0.06, 0.15), (0.92, 0.13)])


def sim_manga(ctx):
    c = MANGA
    corpo, tronco = ctx["corpo"], ctx["tronco"]
    vs = [v.co for v in corpo.data.vertices if abs(v.co.x - 0.55) < 0.02 and v.co.z > 1.2]
    yc = (min(q.y for q in vs) + max(q.y for q in vs)) / 2
    zc = (min(q.z for q in vs) + max(q.z for q in vs)) / 2

    def pos0(t, s, lado):
        a = 2 * math.pi * s                       # 0 = embaixo (-Z)
        baixo = max(0.0, math.cos(a))
        x = c["X0"] + (c["X1"] - c["X0"]) * t + c["EXTX"] * t * baixo ** 4
        r = c["R0"] + (c["R1"] - c["R0"]) * t ** 0.8 + c["DROP"] * t ** 1.3 * baixo ** 2
        return Vector((x, yc - r * math.sin(a), zc - r * math.cos(a)))

    def comp_s(s):
        return (c["X1"] - c["X0"]) + c["DROP"] * max(0.0, math.cos(2 * math.pi * s)) ** 2 + 0.06
    rasgos = [(s, 1 - L / comp_s(s)) for s, L in c["rasgos"]]
    tp = PN.TuboPano("manga_esquerda", c["NR"], c["NC"], pos0, rasgos=rasgos)
    tp.grupo("pin", lambda t: 1.0 if t <= 0.08 else (0.4 if t <= 0.16 else 0.0))
    for o, f in ((corpo, 0.015), (tronco, 0.01)):
        PN.colisor(o, fora=f, dentro=0.02)
    PN.configurar_pano(tp.ob, massa=c["massa"], tensao=c["tensao"], compressao=c["tensao"],
                       cisalh=c["tensao"] / 2, flexao=c["flexao"], ar=c["ar"], qualidade=c["qualidade"],
                       dist_col=0.005, auto=True, dist_auto=0.004, fim=c["FIM"])
    ts = PN.simular(c["FIM"], log, 80)
    mov = PN.movimento_final(tp.ob, c["FIM"])
    tp.capturar()
    for o in (corpo, tronco):
        PN.tirar_colisor(o)
    comp = tp.comprimento()
    rr = random.Random(5)
    gs = {s0: (PN.abertura(rr, tt, 0.018), PN.abertura(rr, tt, 0.018)) for s0, tt in tp.rasgos}
    m = ctx["m"]
    ob = PN.malha_leve(tp, "manga_esquerda", [k / 32 for k in range(32)], PN.linhas_com_borda(8, comp, BORDAS),
                       rasgos_g=gs, mats=[material(m, n) for n in MATS["manga_esquerda"]])
    PN.orientar_normais(ob, lambda q: Vector((q.x, yc, zc)))
    n_proj = PN.empurrar_fora(ob, [corpo, tronco], ESP["manga_esquerda"] + 0.004)
    rel = relatorio_folha(ob, {"corpo": corpo, "tunica": tronco})
    rel.update(sim_s=round(ts, 1), movimento_ultimo_quadro_mm=round(mov, 2), projetados=n_proj)
    relevo = relevo_debrum(ob, borda_barra(ob))
    PN.espessura(ob, ESP["manga_esquerda"], 1, relevo)
    rel["penetracao_avesso_mm"] = penetracao_interna(ob, {"tunica": tronco})
    co = PN.coords(ob, False)
    rel["ponto_mais_baixo_z"] = round(float(co[:, 2].min()), 3)
    rel["antebraco_z"] = round(zc, 3)
    bpy.data.objects.remove(tp.ob, do_unlink=True)
    return ob, rel, {}


SIM = {"habito_saia": sim_saia, "escapulario": sim_escapulario, "mozeta": sim_mozeta, "capuz": capuz,
       "cauda": sim_cauda, "manga_esquerda": sim_manga}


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
    for nome in ORDEM:
        if nome in pedidas:
            log(f"=== {nome} ===")
            t1 = time.time()
            ob, rel, extra = SIM[nome](ctx)
            rel["tempo_s"] = round(time.time() - t1, 1)
            rel["triangulos"] = PN.tris(ob)
            PN.gravar(ob, PASTA / f"{nome}.npz", nomes_mat=MATS[nome], extra=extra)
            rel["npz_kb"] = round((PASTA / f"{nome}.npz").stat().st_size / 1024, 1)
            receita["pecas"][nome] = {"medidas": rel, "extra": {k: (v.tolist() if hasattr(v, "tolist") else v)
                                                                 for k, v in extra.items()}}
            log(nome, json.dumps(rel, ensure_ascii=False))
        elif (PASTA / f"{nome}.npz").exists():
            ob, extra = PN.ler(PASTA / f"{nome}.npz", nome, lambda n: material(m, n))
        else:
            log(f"{nome}: sem .npz; a cadeia para aqui")
            break
        if nome == "capuz":
            ctx["capuz_extra"] = extra
        ctx[nome] = ob
    receita["hash_entradas"] = h
    receita["hash_geometria"] = b["hash_geo"]
    receita["parametros"] = {"saia": SAIA, "escapulario": ESCAP, "mozeta": MOZ, "capuz": CAPUZ, "cauda": CAUDA,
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
