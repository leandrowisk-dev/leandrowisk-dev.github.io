"""Mede a forma contra os critérios da ficha (secção 9).

    python3 medir.py [cheia leve]

Distâncias em milímetros. Folga > 0 = afastado; < 0 = dentro.
"""
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import modelo as M
import esqueleto as E
import montar
import poses

ROUPA = ("gibao", "calca", "bota", "cinto_largo", "cinto_estreito")


def junta(ps, mats, nomes, sem=(), faces=None):
    V, F, k = [], [], 0
    for p in ps:
        if p.nome.startswith(tuple(nomes)) and not (sem and p.nome.startswith(tuple(sem))):
            f = p.F if faces is None else p.F[faces(p.V[p.F])]
            V.append(montar.deforma(p, mats))
            F.append(f + k)
            k += len(p.V)
    return np.vstack(V), np.vstack(F)


def amostra(V, F, passo=.006):
    """Pontos na malha, a cada `passo`."""
    out = [V[np.unique(F)]]
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    n = np.maximum(np.ceil(np.max([np.linalg.norm(x, axis=1) for x in (b - a, c - b, a - c)], 0) / passo).astype(int), 1)
    for k in np.unique(n):
        q = n == k
        for i in range(k + 1):
            for j in range(k + 1 - i):
                u, v = i / k, j / k
                out.append(a[q] * (1 - u - v) + b[q] * u + c[q] * v)
    return np.vstack(out)


def sinal(P, V, F, perto=.10):
    """(distância com sinal de cada ponto a uma roupa aberta): negativa do lado de dentro."""
    b = BVHTree.FromPolygons(V.tolist(), F.tolist())
    return montar.distancia_com_sinal(b, P, perto, V[F]) * 1000


def troca(P0, A0, P1, A1, longe=.03):
    """Quanto (mm) a peça P atravessa A nesta pose: só contam os pontos que mudaram de lado desde o descanso. A mesma amostra nas duas poses."""
    def mede(P, V, F):
        b = BVHTree.FromPolygons(V.tolist(), F.tolist())
        out = np.full(len(P), np.nan)
        for i, p in enumerate(P.tolist()):
            c, n, _, d = b.find_nearest(p, longe)
            if c is not None:
                s = (Vector(p) - c) @ n
                if abs(s) > d * .9:                                   # por cima de uma face, não para lá da beira
                    out[i] = s
        return out
    a, b = mede(P0, *A0), mede(P1, *A1)
    q = (a * b < 0) & (np.abs(a) > .0005)
    return np.abs(b[q]).max() * 1000 if q.any() else 0.


def _costas(t):
    return (np.abs(t[:, :, 0]) < .24).all(1)


def folga_capa(e, ps, diz=False):
    """Menor folga (mm) da capa abaixo de z 1,26 ao gibão, cintos, calças e botas."""
    mats = e.matrizes()
    C = junta(ps, mats, ("capa_fora", "capa_dentro"), faces=lambda t: (t[:, :, 2] < 1.26).all(1))
    P = amostra(*C, .010)
    d = np.full(len(P), 100.)
    for r in ROUPA:
        d = np.minimum(d, sinal(P, *junta(ps, mats, (r,), ("bota_fivela",), _costas if r == "gibao" else None)))
    i = int(d.argmin())
    if diz:
        return d.min(), np.round(P[i], 2), float((d < 0).mean() * 100), P[:, 2].min() * 1000, P[:, 1].max()
    return d.min()


def ficheiro(v):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(E.AQUI / f"{M.NOME[v]}.glb"))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    ma = [o for o in bpy.data.objects if o.type == "MESH" and o.find_armature() is arm]
    V = np.array([ma[0].matrix_world @ x.co for x in ma[0].data.vertices])
    inf = max(sum(g.weight > 1e-4 for g in x.groups) for x in ma[0].data.vertices)
    print(f"1 {v}: {len(ma)} malha, {len(ma[0].material_slots)} material, {len(arm.data.bones)} ossos, {inf} influências, {len(ma[0].data.polygons)} triângulos, altura {np.ptp(V[:, 2]):.4f}, z mínimo {V[:, 2].min():.4f}")


def uv(v):
    """Texels onde caem duas peças ou duas ilhas; os lados D de braços, pernas e pés partilham de propósito o UV do E."""
    import planta
    for q in M.ENCAIXES:
        ps, _, med = M.ler(q + "_assada", v)
        w, h = planta.quadro(q, v)
        w, h = w * 2, h * 2
        n = np.zeros((h, w), np.int32)
        for p in ps:
            if p.par:
                continue
            for a, b, c in p.UV * [w, h]:
                d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                lo, hi = np.floor(np.min([a, b, c], 0)).astype(int), np.ceil(np.max([a, b, c], 0)).astype(int)
                if abs(d) < 1e-9:
                    continue
                x, y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)
                s, t = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / d, ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / d
                k = (s > 1e-4) & (t > 1e-4) & (s + t < 1 - 1e-4)
                n[np.clip(y[k].astype(int), 0, h - 1), np.clip(x[k].astype(int), 0, w - 1)] += 1
        fora = min(p.UV.min() for p in ps), max(p.UV.max() for p in ps)
        ras = [p.nome for p in ps if not p.par and p.nome not in ("capa_fora", "capa_dentro") and planta._rasgos(p).max() > 0]      # a capa tem costura a meio das costas
        print(f"9 {v} {q}: {med['ilhas']} ilhas, rasgadas {ras}, UV sobreposto {(n > 1).sum() / (n > 0).sum() * 100:.2f}%, limites {fora[0]:.3f} a {fora[1]:.3f}, píxeis por metro {med['px_por_metro']}")


def main(v):
    ficheiro(v)
    uv(v)
    e = E.Esqueleto()
    ps, cheia = M.tudo(v), M.tudo("cheia")

    def em(n):
        e.zera()
        e.roupa = cheia
        poses.POSES[n](e)
        return e.matrizes()
    m = em("descanso")
    V, F = junta(ps, m, ("capuz",), ("capuz_gola",))
    pele = BVHTree.FromPolygons(e.V0.tolist(), e.F.tolist())
    A = V[(V[:, 2] > 1.74) & (V[:, 1] > -.088)]
    d = np.array([pele.find_nearest(p)[3] for p in A.tolist()]) * 1000
    print(f"2 capuz: largura {np.ptp(V[:, 0]):.3f}, folga ao crânio mediana {np.median(d):.0f} mm, máxima {d.max():.0f} mm")
    C = amostra(*junta(ps, m, ("capa_fora",)), .006)
    L = [np.ptp(C[np.abs(C[:, 2] - z) < .006][:, 0]) for z in (1.60, 1.45, 1.14, .55, .34)]
    print("3 capa: largura a z 1,60 1,45 1,14 0,55 0,34 =", np.round(L, 3), "barra", round(C[:, 2].min(), 3))
    b = junta(ps, m, ("bota_E",))[0]
    print(f"  bota {np.ptp(b[:, 1]):.3f}; cano até {junta(ps, m, ('bota_dobra',))[0][:, 2].max():.3f}")
    for n in ("descanso", "desenho", "corrida_e", "corrida_d", "impulso", "agachado", "rola_60", "rola_150", "rola_240"):
        em(n)
        k = folga_capa(e, ps, True)
        print(f"6 {n}: folga mínima da capa {k[0]:.1f} mm em {k[1]}, {k[2]:.1f}% da área por dentro, ponto mais baixo {k[3]:.0f} mm, y máximo {k[4]:.2f}")
    m0 = em("descanso")
    alvo = (("gola", ("capuz_gola",), None), ("capa", ("capa_fora",), None), ("cara e máscara", ("cara", "mascara"), None), ("peitoral", ("peitoral",), None))

    def pontos(m):                                                    # os mesmos pontos em todas as poses
        V, F = junta(ps, m, ("ombreira",), ("ombreira_cravo",))
        return np.vstack([V[F].transpose(1, 0, 2)[k] for k in range(3)] + [V[F].mean(1)] + [(V[F[:, k]] + V[F[:, (k + 1) % 3]]) / 2 for k in range(3)])
    P0, A0 = pontos(m0), {q: junta(ps, m0, k) for q, k, _ in alvo}
    for n in ("braco_d_0", "braco_d_90", "braco_d_140", "arco"):
        m = em(n)
        P = pontos(m)
        print(f"7 {n}: ombreira atravessa", ", ".join(f"{q} {troca(P0, A0[q], P, junta(ps, m, k)):.1f}" for q, k, _ in alvo), "mm")
    import provas
    def ate(C, X):                                                    # caixa: eixos pelos cantos
        o, ax = X[0], np.array([X[4] - X[0], X[2] - X[0], X[1] - X[0]])
        l = np.linalg.norm(ax, axis=1)
        q = (C - o) @ (ax / l[:, None]).T
        return np.linalg.norm(np.maximum(np.maximum(-q, q - l), 0), axis=1).min() * 1000
    for n in ("desenho", "parada", "corrida_e", "corrida_d"):
        m = em(n)
        C = amostra(*junta(ps, m, ("capa_",)), .012)
        G, Fg = junta(ps, m, ("gibao", "luva", "punho", "bracal"), faces=lambda t: (np.abs(t[:, :, 0]) > .36).all(1))
        G = amostra(G, Fg, .012)
        for conj in provas.CAIXAS:
            X = provas.caixa_da_arma(conj, e)
            print(f"8b {n}, {conj}: arma a {min(ate(C, x) for x in X):.0f} mm da capa, {min(ate(G, x) for x in X):.0f} mm dos braços")
    m = em("punhos")
    for l, s in (("Left", "E"), ("Right", "D")):
        H, K_ = junta(ps, m, ("luva_" + s,))
        k = 1 if s == "E" else -1
        melhor = None
        h = e.leva(l + "Hand", e.h0(l + "Hand"))
        for x in np.arange(.070, .105, .003):
            for z in np.arange(-.050, -.018, .002):
                c = h + [k * x, 0, z]
                q = H[(np.abs(H[:, 0] - h[0]) > .045)]
                f = np.hypot(q[:, 0] - c[0], q[:, 2] - c[2])[(np.abs(q[:, 1] - h[1]) < .045)].min() - .015
                if melhor is None or f > melhor[0]:
                    melhor = f, x, z
        print(f"8 mão {l}: entra {max(0, -melhor[0] * 1000):.1f} mm num cilindro de 30 mm a {melhor[1]:.3f} do punho, {-melhor[2]:.3f} abaixo")


if __name__ == "__main__":
    for q in sys.argv[1:] or ("cheia", "leve"):
        main(q)
