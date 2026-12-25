"""Folgas entre as peças na pose parada e na do gesto (mm). Usado por `modelo.py medir`.

Cada par diz a menor distância entre as superfícies e quantos pares de triângulos se cruzam. `entra` é a
profundidade; 45,0 quer dizer 45 ou mais.
"""
import numpy as np
import bpy  # noqa: F401  (traz o mathutils)
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree

import montagem as MO
import poses as PO

P_ = "mixamorig:"
BRACO = {"Left": "E", "Right": "D"}
# pares e folga pedida pelo design (mm)
PARES = {
    "aldara": [("chapeu", "veu", 0), ("chapeu", "cranio", 2), ("chapeu", "capa", 8), ("veu", "cranio", 0), ("veu", "linho", 0), ("veu", "capa", 0), ("tabuleiro", "corpo", 8), ("tabuleiro", "capa", 8), ("tabuleiro", "linho", 4), ("correia", "capa", 0),
               ("correia", "veu", 0), ("correia", "antebraco E", 8), ("correia", "antebraco D", 8), ("mao E", "tabuleiro", 0), ("mao D", "tabuleiro", 0), ("mao E", "correia", 2), ("mao D", "correia", 2), ("pao", "tabuleiro", 0), ("rolo", "pao", 2), ("novelo", "rolo", 2), ("rolo", "tabuleiro", 0), ("novelo", "tabuleiro", 0), ("antebraco E", "capa", 0), ("antebraco D", "capa", 0)],
    "rui": [("avental_pala", "cranio", 4), ("avental_pala", "linho", 0), ("avental_pala", "corpo", 0), ("avental_pala", "franja", 0), ("avental_pala", "antebraco E", 8), ("avental_pala", "antebraco D", 8), ("avental_pala", "mao E", 12), ("avental_pala", "cabo", 12), ("avental_aba", "avental_pala", 0), ("avental_tiras", "linho", 2),
            ("avental_aba", "corpo", 0), ("avental_aba", "linho", 0), ("avental_aba", "pernas", 8), ("avental_aba", "antebraco E", 15), ("avental_aba", "antebraco D", 15), ("avental_aba", "mao E", 8), ("avental_aba", "mao D", 8), ("avental_aba", "cabo", 12),
            ("avental_cinta", "avental_aba", 0), ("avental_cinta", "corpo", 2), ("avental_cinta", "antebraco E", 8), ("avental_cinta", "antebraco D", 8), ("avental_cinta", "mao E", 8), ("avental_cinta", "cabo", 8), ("avental_cinta", "franja", 4), ("franja", "corpo", 0), ("franja", "antebraco E", 0), ("franja", "antebraco D", 0),
            ("mao E", "cabo", 0), ("mao D", "cabo", 0), ("mao E", "mao D", 0), ("cabo", "pernas", 12), ("ferro", "pernas", 12), ("cabo", "antebraco E", 4), ("cabo", "antebraco D", 4)],
    "telo": [("capuz", "cranio", 0), ("capuz", "linho", 0), ("capuz", "capa", 0), ("bico", "capa", 0), ("bico", "capuz", 0), ("escada", "capa", 12), ("escada", "cranio", 12), ("escada", "capuz", 12), ("escada", "corpo", 12), ("escada", "pernas", 12), ("escada", "antebraco E", 4), ("escada", "antebraco D", 4),
             ("mao E", "escada", 0), ("mao D", "escada", 0), ("mao E", "mao D", 0), ("antebraco E", "linho", 10), ("antebraco E", "capa", 0), ("antebraco D", "capa", 0), ("pontas", "antebraco E", 4), ("remendo", "capa", 12)],
}


def grupos(b, c, fat):
    """{nome: triângulos} da malha inteira: as peças novas pela fatia, o corpo pelo osso que manda."""
    nomes = np.array(b.ossos)
    dono = nomes[np.take_along_axis(c["J"], c["W"].argmax(-1)[..., None], -1)[..., 0]][:, 0]
    s = fat["corpo"]
    no = np.zeros(len(dono), bool)
    no[s] = True
    uv = np.c_[c["uv"][..., 0].mean(1), 1 - c["uv"][..., 1].mean(1)] * 1024
    sec = np.char.startswith(dono, "sec_")
    g = {"cranio": no & (dono == P_ + "Head"), "linho": no & (dono == "sec_capa") & (uv[:, 0] > 466)}
    g["capa"] = no & sec & ~g["linho"] & (dono != "sec_linho")
    for l, k in BRACO.items():
        g[f"mao {k}"] = no & np.char.startswith(dono, P_ + l + "Hand")
        g[f"antebraco {k}"] = no & (dono == P_ + l + "ForeArm")
    g["pernas"] = no & np.array([any(x in d for x in ("Leg", "Foot", "Toe")) for d in dono])
    g["corpo"] = no & np.isin(dono, [P_ + x for x in ("Hips", "Spine", "Spine1", "Spine2", "Neck", "LeftArm", "RightArm", "LeftShoulder", "RightShoulder")])
    g = {k: np.nonzero(v)[0] for k, v in g.items()}
    for n, f in fat.items():
        if n != "corpo":
            g[n] = np.arange(f.start, f.stop)
    return g


def posar(b, c, M):
    T = np.stack([M[o][0] for o in b.ossos])
    W = c["W"] / c["W"].sum(-1, keepdims=True)
    S = np.einsum("tck,tckij->tcij", W, T[c["J"]])
    return (np.einsum("tcij,tcj->tci", S[..., :3, :3], c["co"]) + S[..., :3, 3]) * 1000


def _arv(X):
    return BVHTree.FromPolygons(X.reshape(-1, 3).tolist(), np.arange(len(X) * 3).reshape(-1, 3).tolist())


def _nuvem(X, passo=6.0):
    """Pontos sobre os triângulos, no máximo a `passo` mm."""
    out = [X.reshape(-1, 3)]
    L = np.linalg.norm(X - np.roll(X, 1, 1), axis=-1).max(1)
    for n in (2, 4, 8, 16, 32, 64):
        k = X[(L > passo * n / 2) & ((L <= passo * n) | (n == 64))]
        if len(k):
            i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1))
            q = np.stack([i[i + j <= n], j[i + j <= n]], 1) / n
            w = np.c_[1 - q.sum(1), q]
            out.append(np.einsum("pk,tkj->tpj", w, k).reshape(-1, 3))
    return np.concatenate(out)


_RAIOS = [Vector(v).normalized() for v in ((1, .1, .2), (-1, .2, -.1), (.1, 1, .15), (-.2, -1, .1), (.1, .2, 1), (.15, -.1, -1), (1, 1, -1))]


def par(X, Y):
    """(folga mm, pares de triângulos que se cruzam, onde)"""
    for _ in range(2):                                        # só o que está perto do outro
        for lado in (0, 1):
            U, V = (X, Y) if lado == 0 else (Y, X)
            a, b = V.min((0, 1)) - 45, V.max((0, 1)) + 45
            k = ((U.min(1) <= b) & (U.max(1) >= a)).all(1)
            if not k.any():
                return 45.0, 0, 0.0, np.zeros(3)
            X, Y = (U[k], Y) if lado == 0 else (X, U[k])
    cruz = _arv(X).overlap(_arv(Y))
    A, B = _nuvem(X), _nuvem(Y)
    d, i = cKDTree(B).query(A)
    a = _arv(Y)
    ks = np.argsort(d)[:40]
    m = min(a.find_nearest(A[k].tolist())[3] for k in ks)
    a = _arv(X)
    e, _ = cKDTree(A).query(B)
    m = min(m, min(a.find_nearest(B[k].tolist())[3] for k in np.argsort(e)[:40]))
    if not cruz:
        return m, 0, 0.0, A[ks[0]]
    # quanto um entra no outro: pontos de cada um que veem o avesso do outro para todos os lados
    fundo, onde = 0.0, X[[p for p, _ in cruz]].reshape(-1, 3)[0]
    for U, V in ((A[d < 14], _arv(Y)), (B[e < 14], _arv(X))):
        for q in U[::max(1, len(U) // 600)]:
            h = V.find_nearest(q.tolist())
            if h[3] > fundo and sum((lambda r_: r_[0] is not None and r_[1].dot(v) > 0)(V.ray_cast(q.tolist(), v)) for v in _RAIOS) >= 6:
                fundo, onde = h[3], q
    return m, len(cruz), fundo, onde


def tabela(quens=MO.NOMES, versoes=MO.VR.VERSOES, poses=("tpose", "parado", "gesto")):
    ruins = 0
    B = {v: MO.Base(v) for v in versoes}
    for q in quens:
        P = PO.Pessoa(q)
        Ms = {p: P.pose(p)[0] for p in poses if p != "tpose"}
        for v in versoes:
            c, fat, _ = MO.montar(q, B[v])
            g = grupos(B[v], c, fat)
            linhas = {}
            for p in poses:
                X = posar(B[v], c, Ms[p]) if p in Ms else c["co"] * 1000
                if p in Ms:
                    z = X[..., 2].min()
                    print(f"{q} {v} {p}: ponto mais baixo {z:+.1f} mm")
                for x, y, pede in PARES[q]:
                    if p == "tpose" and any(k in ("mao E", "mao D", "antebraco E", "antebraco D", "escada", "cabo", "ferro", "remendo") for k in (x, y)):
                        continue
                    if not len(g[x]) or not len(g[y]):
                        continue
                    m, n, f, o = par(X[g[x]], X[g[y]])
                    linhas.setdefault((x, y, pede), []).append(f"{p} {m:5.1f}" + (f" CRUZA {n}, entra {f:.1f}, em {o.round().astype(int).tolist()}" if n else "") + ("" if n or m >= pede else f" curta, em {o.round().astype(int).tolist()}"))
                    ruins += bool(n)
            for (x, y, pede), t in linhas.items():
                print(f"  {q} {v}: {x} x {y} (>= {pede}): " + " | ".join(t))
    print("pares que se cruzam:", ruins)
    return ruins


if __name__ == "__main__":
    import sys
    a = sys.argv[1:]
    tabela([q for q in MO.NOMES if q in a] or list(MO.NOMES), [v for v in MO.VR.VERSOES if v in a] or MO.VR.VERSOES)
