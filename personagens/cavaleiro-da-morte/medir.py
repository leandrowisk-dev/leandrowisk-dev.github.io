"""Contas sobre as poses: chão, pés que escorregam, punhos e cotovelos, cabeça, espada contra o corpo, malha contra malha."""
import math

import numpy as np

import mexer as X
from mexer import A, unit

_g = {}


def malha():
    """(V, F, W, zona) da versão leve vestida. zona = nome curto de cada vértice."""
    if "m" not in _g:
        o = X.oss()
        V, F, W = X.Glb(X.GLBS / "cavaleiro-da-morte_leve.glb").malha([o.glb(n) for n in o.nomes])
        k = W.argmax(1)
        z = np.array([_zona(o.nomes[i]) for i in k], object)
        # a fila presa da manta e o que é do peito não se distinguem pelo osso: a manta é o que está ligado às abas
        manta = np.isin(z, ["manta"])
        M = _ligado(F, manta, len(V))
        z[M] = "manta"
        c = _ligado(F, np.isin(z, ["crina"]), len(V))
        z[c] = "crina"
        _g["m"] = (V, F, W, z)
    return _g["m"]


def _ligado(F, m, n):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    i, j = F[:, [0, 1, 2]].ravel(), F[:, [1, 2, 0]].ravel()
    _, r = connected_components(coo_matrix((np.ones(len(i)), (i, j)), (n, n)), directed=False)
    return np.isin(r, np.unique(r[m]))


def _zona(n):
    if n.startswith("sec_"):
        return n.split("_")[1] if "ombro" not in n else "ombro" + n[-2]
    l = "E" if n.startswith("Left") else "D"
    for a, b in (("Hand", "mao"), ("ForeArm", "antebraco"), ("UpLeg", "coxa"), ("Leg", "canela"), ("Foot", "pe"), ("Toe", "pe"), ("Arm", "braco")):
        if a in n:
            return b + l
    return {"Head": "cabeca", "Neck": "pescoco", "Hips": "anca"}.get(n, "peito")


def pele(p):
    V, F, W, z = malha()
    return np.einsum("vb,bij,vj->vi", W, p.matrizes(), np.c_[V, np.ones(len(V))], optimize=True)


# ---------------------------------------------------------------- espada de prova (medidas de conceitos/armas.py)
def espada(p):
    """(pega, direção da lâmina, normal da chapa, gume) no mundo."""
    H = p.R["RightHand"]
    return p.leva("RightHand", p.o.h["RightHand"] + X.PEGA), H @ A(0, -1, 0), H @ A(0, 0, 1), H @ A(-1, 0, 0)


def espada_pontos(p, passo=.05):
    c, d, n, g = espada(p)
    L = [c + d * t + g * s * w for t in np.arange(.28, .99, passo) for s, w in ((-1, .045), (0, 0), (1, .045))]
    L += [c + d * (.17 + .085 * math.cos(a)) + g * .115 * math.sin(a) for a in np.linspace(.5, 2 * math.pi - .5, 14)]
    return np.array(L), np.array([c - d * t for t in (.09, .115, .138)])


def _arvore(p, fora=()):
    from mathutils.bvhtree import BVHTree
    V, F, W, z = malha()
    Q = pele(p)
    f = F[~np.isin(z[F[:, 0]], fora)]
    return BVHTree.FromPolygons(Q.tolist(), f.tolist()), z[f[:, 0]]


def folga_espada(p):
    """Menor distância da lâmina e guarda ao corpo (sem a mão e o antebraço dela) e a zona: (m, zona)."""
    import bpy  # noqa: F401
    t, z = _arvore(p, ("maoD", "antebracoD"))
    L, B = espada_pontos(p)
    m = (9, "")
    for q in L:
        r = t.find_nearest(q.tolist())
        m = min(m, (r[3], z[r[2]]))
    c, d, n, g = espada(p)                                              # a lâmina atravessa alguma face?
    for s in (-.045, 0, .045):
        a = c + d * .08 + g * s
        r = t.ray_cast(a.tolist(), d.tolist(), .90)
        if r[0] is not None:
            m = min(m, (-(.90 - r[3]), z[r[2]]))
    return m


PARES = [("manta", x) for x in ("bracoD", "bracoE", "antebracoD", "antebracoE", "maoD", "maoE", "coxaD", "coxaE", "canelaD", "canelaE", "peD", "peE", "anca", "peito", "crina")] + \
        [("cabeca", x) for x in ("peito", "ombroE", "ombroD", "bracoE", "bracoD", "antebracoD", "antebracoE", "maoD", "maoE")] + \
        [("crina", x) for x in ("ombroE", "ombroD", "bracoE", "bracoD", "maoD", "antebracoD")] + \
        [(a + l, x) for l in "ED" for a in ("mao", "antebraco") for x in ("peito", "anca", "coxa" + l)] + [("canelaE", "canelaD"), ("coxaE", "coxaD"), ("peE", "peD"), ("canelaE", "peD"), ("peE", "canelaD"), ("coxaE", "anca"), ("coxaD", "anca")]


def cruza(p, pares=PARES):
    """{(a, b): quantas faces se cruzam}."""
    import bpy  # noqa: F401
    from mathutils.bvhtree import BVHTree
    V, F, W, z = malha()
    Q = pele(p).tolist()
    zf = z[F[:, 0]]
    T = {}
    out = {}
    for a, b in pares:
        for k in (a, b):
            if k not in T:
                T[k] = BVHTree.FromPolygons(Q, F[zf == k].tolist())
        n = len(T[a].overlap(T[b]))
        if n:
            out[a, b] = n
    return out


def corpo(a, pesado=False):
    """Uma linha por aviso; devolve o resumo da ação."""
    R = {}
    V, F, W, z = malha()
    pe = {l: np.flatnonzero(np.isin(z, ["pe" + l])) for l in "ED"}
    zs, pes, Qs = [], [], []
    for p in a.P:
        Q = pele(p)
        Qs.append(Q)
        zs.append(Q[:, 2].min())
        pes.append([Q[pe[l], 2].min() for l in "ED"])
    R["chao_min_mm"] = round(min(zs) * 1000, 1)
    R["pe_mais_baixo_mm"] = [round(x * 1000, 1) for x in (np.min(pes), np.max(np.min(pes, 1)))]
    esc = []
    for i in range(1, len(Qs)):                                         # o que toca o chão em dois quadros seguidos não pode andar
        for l in "ED":
            A0, A1 = Qs[i - 1][pe[l]], Qs[i][pe[l]]
            m = (A0[:, 2] < .003) & (A1[:, 2] < .003)
            if m.any():
                d = (A1 - A0)[m, :2] - np.array([0, a.vel * (a.q[i] - a.q[i - 1]) / X.FPS])
                esc.append((round(float(np.linalg.norm(d, axis=1).min()) * 1000, 1), l, float(a.q[i])))
    R["pe_escorrega_mm_por_quadro"] = sorted(esc, reverse=True)[:4]
    R["perna_falta_mm"] = round(max(max(p.falta.values()) for p in a.P) * 1000, 1)
    e = [min(x[:, 2].min() for x in espada_pontos(p)) for p in a.P]
    R["espada_chao_mm"] = (round(min(e) * 1000), float(a.q[int(np.argmin(e))]))
    for l in ("Right", "Left"):
        g = np.array([X.angulos_braco(p, l) for p in a.P])
        R[l] = " ".join(f"{n} {g[:, i].min():.0f}..{g[:, i].max():.0f}" for i, n in enumerate(("cotovelo", "torcao", "dobra", "desvio")))
        om = [math.degrees(math.acos(np.clip(-(p.R["Spine2"].T @ unit(p.p[l + "ForeArm"] - p.p[l + "Arm"]))[2], -1, 1))) for p in a.P]
        R[l] += f" braço-alto {min(om):.0f}..{max(om):.0f}"
    c = np.array([p.cab for p in a.P])
    R["cabeca"] = " ".join(f"{n} {c[:, i].min():.0f}..{c[:, i].max():.0f}" for i, n in enumerate(("baixa", "tomba", "vira")))
    if pesado:
        f = [(folga_espada(p), q) for p, q in zip(a.P, a.q)]
        R["espada_folga"] = [(round(x[0] * 1000), x[1], float(q)) for x, q in sorted(f, key=lambda t: t[0][0])[:4]]
        S = {}
        for p, q in zip(a.P, a.q):
            for k, n in cruza(p).items():
                S.setdefault(k, []).append((n, int(q)))
        R["cruza"] = {"-".join(k): f"{len(v)}q, pior {max(v)}" for k, v in S.items()}
    return R
