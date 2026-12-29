"""Mede nos `.glb` entregues os critérios de aceitação de forma: 1, 2, 3, 5, 6, 7, 8 e 10 do design.

    python3 medir.py [cheia leve]

Distâncias em milímetros. Folga > 0 = afastado; < 0 = dentro.
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import modelo as M
import esqueleto as E
import montar
import poses
from esqueleto import A3

CABECA = ("parada", "vira_e", "vira_d", "baixa", "levanta", "tomba_e", "tomba_d", "vira_baixa_e", "vira_baixa_d")


class Pose:
    def __init__(s, partes, e, nome, extra=None):
        e.zera()
        poses.POSES[nome](e)
        if extra:
            extra(e)
        s.e, s.m, s.ps = e, e.matrizes(), partes

    def junta(s, *nomes, sem=()):
        V, F, k = [], [], 0
        for p in s.ps:
            if any(p.nome.startswith(n) for n in nomes) and not any(p.nome.startswith(n) for n in sem):
                V.append(montar.deforma(p, s.m))
                F.append(p.F + k)
                k += len(p.V)
        return np.vstack(V), np.vstack(F)

    def pele(s, onde):
        """A pele inteira do corpo base (fechada) onde for verdade."""
        W = s.e.pesos(s.e.V0, 2, .001) if not hasattr(s.e, "_W") else s.e._W
        s.e._W = W
        X = np.zeros_like(s.e.V0)
        for j, n in enumerate(s.e.nomes):
            X += W[:, j:j + 1] * (s.e.V0 @ s.m[n][:3, :3].T + s.m[n][:3, 3])
        q = onde(s.e.V0)
        return X, s.e.F[q[s.e.F].all(1)]


def amostra(V, F, passo=.006):
    """Pontos na malha, a cada `passo`."""
    out = [V[np.unique(F)]]
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    n = np.ceil(np.max([np.linalg.norm(x, axis=1) for x in (b - a, c - b, a - c)], 0) / passo).astype(int)
    for k in np.unique(n):
        q = n == k
        for i in range(k + 1):
            for j in range(k + 1 - i):
                u, v = i / k, j / k
                out.append(a[q] * (1 - u - v) + b[q] * u + c[q] * v)
    return np.vstack(out)


def folga(P, V, F, perto=.10):
    """(menor distância com sinal, ponto): negativa se P está dentro da malha fechada (V, F)."""
    b = BVHTree.FromPolygons(V.tolist(), F.tolist())
    m, onde = 9.0, None
    for p in P.tolist():
        c, n, _, d = b.find_nearest(p, perto)
        if c is None:
            continue
        s = d if (Vector(p) - c) @ n >= 0 else -d
        if s < 0:                                                     # confirma por contagem de travessias
            k, o = 0, Vector(p)
            for _ in range(20):
                h = b.ray_cast(o, Vector((.123, .456, .881)))
                if h[0] is None:
                    break
                k += 1
                o = h[0] + Vector((.123, .456, .881)) * 1e-5
            s = -d if k % 2 else d
        if s < m:
            m, onde = s, p
    return m * 1000, onde


def distancia(P, V, F):
    b = BVHTree.FromPolygons(V.tolist(), F.tolist())
    return min((b.find_nearest(p)[3] * 1000, tuple(np.round(p, 2))) for p in P.tolist())


def ficheiro(v):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(M.AQUI / f"{M.NOME[v]}.glb"))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    ma = [o for o in bpy.data.objects if o.type == "MESH" and o.find_armature() is arm]
    V = np.array([ma[0].matrix_world @ x.co for x in ma[0].data.vertices])
    inf = max(sum(g.weight > 1e-4 for g in x.groups) for x in ma[0].data.vertices)
    print(f"1  {v}: {len(ma)} malha, {len(ma[0].material_slots)} material ({ma[0].active_material.blend_method}), {len(arm.data.bones)} ossos, {inf} influências, {len(ma[0].data.polygons)} triângulos, altura {V[:, 2].max() - V[:, 2].min():.4f}, z mínimo {V[:, 2].min():.4f}")


def main(v):
    ficheiro(v)
    e = E.Esqueleto()
    ps = M.tudo(v)
    d = Pose(ps, e, "descanso")
    B, _ = d.junta("bota_E")
    y0 = B[:, 1].min()
    F = np.vstack([p.F for p in ps if p.nome == "bota_E"])
    q = amostra(B, F, .003)
    q = q[np.abs(q[:, 1] - y0 - .020) < .0025]
    print(f"2  bota: comprimento {np.ptp(B[:, 1]):.4f} (y {y0:.3f} a {B[:, 1].max():.3f}), largura a 0,020 da ponta {np.ptp(q[:, 0]):.4f}, planta {np.ptp(B[B[:, 2] < .05][:, 0]):.4f}")
    fe = [p for p in ps if p.nome.startswith("fecho")]
    ch = [np.linalg.norm(p.V - p.V.mean(0), axis=1).max() * 2 for p in fe]
    dd = [distancia(amostra(a.V, a.F, .003), b.V, b.F)[0] for a, b in zip(fe[:-1], fe[1:])]
    print(f"3  fechos: {len(fe)}, diagonal {['%.4f' % c for c in ch]}, distância entre vizinhos {['%.1f' % x for x in dd]} mm")
    for nome in ("desenho", "passada", "passada_e"):
        s = Pose(ps, e, nome)
        S = s.junta("saia")
        P = amostra(*S)
        C, G = s.pele(lambda X: (np.abs(X[:, 0]) < .30) & (X[:, 2] < 1.16))
        a = folga(P, C, G)
        b = [folga(P, *s.junta("bota_" + l)) for l in "ED"]
        ch_ = poses.altura_do_pe(e)
        sola = min(s.junta("bota_" + l)[0][:, 2].min() for l in "ED")
        print(f"5  {nome}: pano a {a[0]:.1f} mm da perna em {np.round(a[1], 2) if a[1] else ''}; a {min(x[0] for x in b):.1f} mm da bota; barra a {S[0][:, 2].min() - min(sola, 0):.3f} do chão da T-pose, {S[0][:, 2].min() - sola:.3f} da sola")
        del ch_
    for nome in CABECA:
        s = Pose(ps, e, nome)
        g = amostra(*s.junta("gola"))
        C = s.pele(lambda X: (X[:, 2] > 1.44) & (np.abs(X[:, 0]) < .13))
        a = folga(g[g[:, 2] > 1.505], *C)
        k = distancia(g, *s.junta("cabelo"))
        t = [folga(amostra(*s.junta("tranca", "atilho", "pincel")), *s.junta(x)) for x in ("gola", "casaco", "cinto", "saia")]
        tf = distancia(g, *s.junta("tranca"))
        print(f"6  {nome}: gola-pele {a[0]:.1f} mm {np.round(a[1], 2) if a[1] else ''}, gola-cabelo {k[0]:.1f}, gola-trança {tf[0]:.1f} {tf[1]} | 8 trança-costas {folga(amostra(*s.junta('tranca')), *s.pele(lambda X: (X[:, 2] < 1.52) & (np.abs(X[:, 0]) < .25)))[0]:.1f}")
        del t
    for g in (0, 90, 140):
        s = Pose(ps, e, f"braco_{g}")
        P = amostra(*s.junta("ombreira"))
        a = folga(P, *s.junta("gola"))[0]
        c = folga(P, *s.pele(lambda X: (X[:, 2] > 1.44) & (np.abs(X[:, 0]) < .10)))[0]
        t = folga(P, *s.pele(lambda X: (np.abs(X[:, 0]) < .13) & (X[:, 2] < 1.46) & (X[:, 2] > 1.0)))[0]
        f = min(folga(P, *s.junta(f"fecho_{i}"))[0] for i in range(4))
        print(f"7  braço {g}: ombreira-gola {a:.1f}, ombreira-cara/pescoço {c:.1f}, ombreira-peito {t:.1f}, ombreira-fechos {f:.1f} mm")
    for gs, lado in (((20, 25, 35), 0), ((20, 25, 35), 20), ((20, 25, 35), -20)):
        s = Pose(ps, e, "parada", lambda e: poses.tranca(e, gs, lado))
        P = amostra(*s.junta("tranca", "atilho", "pincel"))
        print(f"8  trança {gs} lado {lado}: gola {folga(P[P[:, 2] > 1.44], *s.junta('gola'))[0]:.1f}, costas {folga(P, *s.pele(lambda X: (X[:, 2] < 1.52) & (np.abs(X[:, 0]) < .25)))[0]:.1f} mm")
    s = Pose(ps, e, "descanso", poses.segura)
    V, F = s.junta("mao_D")
    c = s.e.leva("RightHand", e.h0("RightHand") + PEGA)
    P = amostra(V, F, .003)
    P = P[np.abs(P[:, 1] - c[1]) < .10]
    r = np.hypot(P[:, 0] - c[0], P[:, 2] - c[2]) - .017
    a = np.degrees(np.arctan2(P[:, 2] - c[2], P[:, 0] - c[0]))[r < .004]
    abre = np.diff(np.sort(np.r_[a, a.min() + 360])).max() if len(a) else 360
    print(f"10 mão direita no cilindro de 0,034: entra {-min(r.min(), 0) * 1000:.1f} mm, encosta à volta de {360 - abre:.0f} graus")


PEGA = A3(-.072, 0, -.042)                                            # no descanso, a partir do pulso: palma para baixo, eixo ao longo de y

if __name__ == "__main__":
    for v in sys.argv[1:] or ("cheia", "leve"):
        main(v)
    del math
