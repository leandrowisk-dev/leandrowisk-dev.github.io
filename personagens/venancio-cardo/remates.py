"""Remates da roupa do Venâncio, chamados pelo modelo.py depois do pano pronto:
  assentar_cos()   o alto da saia entra sob a corda e fecha na túnica (sem linha em serra acima dela);
  faixa_do_braco() as 2 voltas de linho que cobrem a divisa da manga direita com a necrose, com nó e pontas apoiados.
Tudo em T-pose, metros, +X = esquerda dele."""
from __future__ import annotations

import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _bvh(*obs):
    V, F, b = [], [], 0
    for o in obs:
        V += [tuple(v.co) for v in o.data.vertices]
        F += [tuple(i + b for i in p.vertices) for p in o.data.polygons]
        b = len(V)
    return BVHTree.FromPolygons(V, F)


# ==========================================================================
# Cós da saia
# ==========================================================================
def assentar_cos(saia, tronco, yc, z_corda=1.0, quais=None):
    """Tira as fileiras de cima da saia (z > z_corda + 0,035) e deita a seguinte por dentro da corda, até 4 mm
    dentro da túnica. Acima da corda fica só a túnica, e nenhuma borda aparece. `quais`: índices dos
    vértices da saia (para testar na malha já juntada); padrão, todos."""
    t = _bvh(tronco) if not isinstance(tronco, BVHTree) else tronco
    me = saia.data
    dentro = set(range(len(me.vertices))) if quais is None else set(quais)
    z1, z2 = z_corda + 0.015, z_corda + 0.035
    n = 0
    for i in dentro:
        v = me.vertices[i]
        if not z1 < v.co.z <= z2:
            continue
        d = Vector((v.co.x, v.co.y - yc, 0)).normalized()
        c = Vector((0, yc, z_corda + 0.004))
        hit = t.ray_cast(c + d * 0.4, -d)[0]
        r = ((hit - c).length if hit is not None else (v.co - Vector((0, yc, v.co.z))).length) - 0.004
        v.co = c + d * r
        n += 1
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    sai = [bm.verts[i] for i in dentro if bm.verts[i].co.z > z2]
    bmesh.ops.delete(bm, geom=sai, context="VERTS")
    bm.to_mesh(me)
    bm.free()
    me.update()
    return n, len(sai)


# ==========================================================================
# Faixa de linho do braço direito
# ==========================================================================
def faixa_do_braco(apoios, x_cotovelo, mat, eixo=(-0.0157, 1.3786), larg=0.027, passo=0.016, x0=0.030, esp=0.0026, n=24):
    """Atadura em hélice: 2 voltas de linho de `larg` m, cada uma cobrindo um terço da anterior, de x_cotovelo + x0 para o
    ombro. O raio é medido em `apoios` (manga e pele), por isso assenta nas duas. Nó de linho e 2 pontas deitados nela."""
    t = _bvh(*apoios)
    voltas = 2.0
    X = np.arange(x0 - 0.045, x0 + 0.075, 0.0025) + x_cotovelo
    A = np.arange(72) * 2 * math.pi / 72
    R = np.zeros((len(X), 72))
    for i, x in enumerate(X):
        for j, a in enumerate(A):
            d = Vector((0, math.sin(a), math.cos(a)))                 # a = 0 no alto do braço, 90 graus atrás
            o = Vector((x, *eixo))
            h = t.ray_cast(o + d * 0.12, -d)[0]
            R[i, j] = (h - o).length if h is not None else np.nan
    # pano esticado: ponte sobre o que afunda, sem copiar o degrau da borda da manga
    for i in range(len(X)):
        ok = ~np.isnan(R[i])
        R[i] = np.interp(A, A[ok], R[i][ok], period=2 * math.pi)
    R0 = R.copy()                                                     # a superfície crua: é nela que as beiradas da tira pousam
    for _ in range(4):
        R = np.maximum(R, (np.roll(R, 1, 1) + np.roll(R, -1, 1)) / 2)
        Rp = np.pad(R, ((1, 1), (0, 0)), "edge")
        R = np.maximum(R, (Rp[2:] + Rp[:-2]) / 2)

    def raio(x, a, R=R):
        i = np.clip((x - X[0]) / 0.0025, 0, len(X) - 1.001)
        j = (a % (2 * math.pi)) / (2 * math.pi) * 72
        i0, j0 = int(i), int(j) % 72
        fi, fj = i - i0, j - int(j)
        k = (j0 + 1) % 72
        return (R[i0, j0] * (1 - fj) + R[i0, k] * fj) * (1 - fi) + (R[i0 + 1, j0] * (1 - fj) + R[i0 + 1, k] * fj) * fi

    def ponto(x, a, h, cru=0.0):
        r = raio(x, a) * (1 - cru) + (raio(x, a, R0) * cru if cru else 0) + h
        return Vector((x, eixo[0] + r * math.sin(a), eixo[1] + r * math.cos(a)))

    a_no = math.radians(-15)                                          # nó: para fora e um pouco à frente com o braço baixado
    V_, F_ = [], []

    def tubo_chato(secoes):
        """Liga seções (listas de pontos, fechadas) e tampa as pontas."""
        b, k = len(V_), len(secoes[0])
        for s in secoes:
            V_.extend(tuple(p) for p in s)
        for i in range(len(secoes) - 1):
            for q in range(k):
                w = (q + 1) % k
                F_.append((b + i * k + q, b + i * k + w, b + (i + 1) * k + w, b + (i + 1) * k + q))
        F_.append(tuple(b + q for q in reversed(range(k))))
        F_.append(tuple(b + (len(secoes) - 1) * k + q for q in range(k)))

    m = int(n * voltas)
    perfil = ((-.5, -.5), (-.5, .45), (-.30, 1.0), (.25, .95), (.5, .15), (.5, -.6))
    sec = []
    for i in range(m + 1):
        f = i / n * 2 * math.pi
        xc = x_cotovelo + x0 + passo * i / n
        junta = min(1.0, min(f, voltas * 2 * math.pi - f) / 0.75)
        junta = junta * junta * (3 - 2 * junta)                        # as duas pontas da tira afinam e entram sob o nó
        xc += (x_cotovelo + x0 + passo * 1.1 - xc) * (1 - junta) * 0.8
        onda = 0.0011 * math.sin(f * 2.3 + 1) + 0.0008 * math.sin(f * 5.1)
        w = larg * (1 + 0.06 * math.sin(f * 1.7)) * (0.42 + 0.58 * junta)
        linha = []
        for u, h in perfil:
            x = xc + u * w + onda
            # sobre a volta de baixo: sobe a espessura dela só onde há sobreposição
            sobre = 0.0
            if f > 2 * math.pi - 0.5:
                k = (xc - passo + larg / 2 - x) / 0.006
                sobre = esp * min(1.0, max(0.0, k + 0.3)) * min(1.0, (f - 2 * math.pi + 0.5) / 0.5)
            cru = 0.0 if abs(u) < .5 else 1.0 if u > 0 else 1 - min(1.0, sobre / esp)
            linha.append(ponto(x, a_no + f, 0.0010 + esp * h + sobre, cru))
        sec.append(linha)
    tubo_chato(sec)

    # nó: rolo curto de linho que abraça a faixa no sentido do braço, com um miolo atravessado
    xn = x_cotovelo + x0 + passo * 1.1
    topo = 2 * esp + 0.001

    def no_da_faixa(da, dx, w, h, k=8, m_=7):
        s = []
        for i in range(m_):
            u = i / (m_ - 1) * 2 - 1
            e = math.sqrt(max(0.0, 1 - u * u)) * 0.85 + 0.15
            s.append([ponto(xn + dx * u - da * w * math.cos(q) * e, a_no + (da * u * 0.012 + dx * w * 60 * math.cos(q) * e) / raio(xn, a_no),
                            topo - 0.0015 + h * (0.35 + 0.75 * math.sin(q)) * e) for q in np.arange(k) * 2 * math.pi / k])
        return s
    tubo_chato(no_da_faixa(0.0, 0.0125, 0.0095, 0.0060))              # rolo ao longo do braço
    # pontas: fitas deitadas na faixa e depois na pele, uma para a frente e outra para trás
    for sg, comp, desce in ((-1, 0.050, 0.030), (1, 0.043, 0.024)):
        s = []
        for i in range(8):
            u = i / 7
            a = a_no + sg * (0.004 + comp * u * 0.72) / raio(xn, a_no)
            x = xn - 0.004 - desce * u ** 1.25
            fora = topo * (1 - u) ** 1.5 + 0.0012 + 0.0012 * math.sin(u * 7 + sg)
            lg = 0.0060 + 0.0020 * u
            # largura atravessada ao caminho: a fita desce em diagonal
            ta, tx = sg * comp * 0.72, -desce * 1.25 * max(u, .05) ** .25
            q = math.hypot(ta, tx)
            na, nx = -tx / q, ta / q
            if i == 7:
                lg *= 0.82
            s.append([ponto(x + nx * lg * e, a + na * lg * e / raio(xn, a_no), fora + h) for e, h in ((-1, -.0006), (-.9, .0011), (.9, .0011), (1, -.0006))])
        tubo_chato(s)

    me = bpy.data.meshes.new("faixa_braco")
    me.from_pydata(V_, [], F_)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(62))
    me.materials.append(mat)
    ob = bpy.data.objects.new("faixa_braco", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob
