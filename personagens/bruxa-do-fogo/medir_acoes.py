"""Contas sobre as poses das ações: chão, pés que escorregam, punhos e cotovelos, cabeça, pano na perna, gola, trança."""
import math

import numpy as np

import mexer as X
from mexer import unit

_g = {}
VERSAO = "leve"


def malha(versao=None):
    """(V, F, W, zona) da personagem vestida. zona = nome curto da peça a que cada vértice pertence."""
    versao = versao or VERSAO
    if versao not in _g:
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        o = X.oss()
        V, F, W = X.Glb(X.GLBS / ("bruxa-do-fogo_leve.glb" if versao == "leve" else "bruxa-do-fogo.glb")).malha([o.glb(n) for n in o.nomes])
        i, j = F[:, [0, 1, 2]].ravel(), F[:, [1, 2, 0]].ravel()
        _, r = connected_components(coo_matrix((np.ones(len(i)), (i, j)), (len(V), len(V))), directed=False)
        z = np.array([_osso(o.nomes[k]) for k in W.argmax(1)], object)
        sec = np.array([n.split("_")[1] if n.startswith("sec_") else "" for n in o.nomes], object)
        for c in range(r.max() + 1):
            m = r == c
            lo, hi, p = V[m].min(0), V[m].max(0), W[m].sum(0)
            if p[sec == "saia"].sum() > .3 * p.sum():
                z[m] = "saia"
            elif p[sec == "tranca"].sum() > .15 * p.sum():
                z[m] = "tranca"
            elif p[sec == "ombro"].sum() > .5 * p.sum():
                z[m] = "ombreira"
            elif lo[2] > 1.42 and .15 < hi[2] - lo[2] < .22 and hi[0] - lo[0] > .25:
                z[m] = "gola"
            elif hi[2] < .90 and lo[2] > .39:                          # calças: só pernas, também na costura do meio
                z[m] = ("coxa" if W[m].argmax(1)[0] >= 0 else "") + ("E" if lo[0] > 0 else "D")
        _g[versao] = V, F, W, z
    return _g[versao]


def _osso(n):
    l = "E" if n.startswith("Left") else "D"
    for a, b in (("Hand", "mao"), ("ForeArm", "antebraco"), ("UpLeg", "coxa"), ("Leg", "canela"), ("Foot", "pe"), ("Toe", "pe"), ("Arm", "braco")):
        if a in n:
            return b + l
    return {"Head": "cabeca", "Neck": "pescoco", "Hips": "anca"}.get(n, "peito")


def pele(p, versao=None):
    V, F, W, z = malha(versao)
    return np.einsum("vb,bij,vj->vi", W, p.matrizes(), np.c_[V, np.ones(len(V))], optimize=True)


def _dentro(P, V, F, perto=.12):
    """Quanto cada ponto de P está dentro da malha (V, F), em m (0 = fora). Paridade confirma o lado da normal."""
    import bpy  # noqa: F401
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    b = BVHTree.FromPolygons(V.tolist(), F.tolist())
    out = np.zeros(len(P))
    for i, p in enumerate(P.tolist()):
        c, n, _, d = b.find_nearest(p, perto)
        if c is None or (Vector(p) - c) @ n >= 0:
            continue
        k = 0
        for r in ((.123, .456, .881), (-.71, .23, .66), (.35, -.80, .48)):
            q, o = 0, Vector(p)
            for _ in range(16):
                h = b.ray_cast(o, Vector(r))
                if h[0] is None:
                    break
                q += 1
                o = h[0] + Vector(r) * 1e-5
            k += q % 2
        if k >= 2:
            out[i] = d
    return out


def _amostra(V, F):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    return np.vstack([V[np.unique(F)], (a + b) / 2, (b + c) / 2, (a + c) / 2, (a + b + c) / 3])


PARES = [("saia", ("coxaE", "coxaD", "canelaE", "canelaD", "peE", "peD")), ("tranca", ("peito", "anca")), ("tranca", ("gola",)), ("gola", ("cabeca", "pescoco")),
         ("maoD", ("coxaD", "coxaE", "saia", "peito", "anca", "cabeca", "maoE")), ("antebracoD", ("peito", "anca", "saia")), ("maoE", ("peito", "anca", "saia", "coxaE", "cabeca")), ("antebracoE", ("peito", "anca", "saia")),
         ("canelaE", ("canelaD", "peD")), ("coxaE", ("coxaD",)), ("ombreira", ("gola", "cabeca"))]


def dentro(p, pares=PARES, versao=None):
    """{(a, b): mm que a entra em b}."""
    V, F, W, z = malha(versao)
    Q = pele(p, versao)
    zf = z[F[:, 0]]
    out = {}
    for a, bs in pares:
        f = F[zf == a]
        if a == "gola":                                                # a raiz da gola está enterrada na roupa de nascença
            f = f[(V[f][:, :, 2] > 1.505).all(1)]
        d = _dentro(_amostra(Q, f), Q, F[np.isin(zf, bs)])
        if d.max(initial=0) > .0005:
            out[a, bs[0] if len(bs) == 1 else "+".join(bs)[:22]] = round(float(d.max()) * 1000, 1)
    return out


def corpo(a, pesado=False, versao=None):
    R = {}
    V, F, W, z = malha(versao)
    pe = {l: np.flatnonzero(np.isin(z, ["pe" + l])) for l in "ED"}
    zs, onde, pes, Qs = [], [], [], []
    for p in a.P:
        Q = pele(p, versao)
        Qs.append(Q)
        i = Q[:, 2].argmin()
        zs.append(Q[i, 2])
        onde.append(z[i])
        pes.append([Q[pe[l], 2].min() for l in "ED"])
    i = int(np.argmin(zs))
    R["chao_min_mm"] = (round(zs[i] * 1000, 1), onde[i], float(a.q[i]))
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
    for l in ("Right", "Left"):
        g = np.array([X.angulos_braco(p, l) for p in a.P])
        R[l] = " ".join(f"{n} {g[:, i].min():.0f}..{g[:, i].max():.0f}" for i, n in enumerate(("cotovelo", "torcao", "dobra", "desvio")))
        om = [math.degrees(math.acos(np.clip(-(p.R["Spine2"].T @ unit(p.p[l + "ForeArm"] - p.p[l + "Arm"]))[2], -1, 1))) for p in a.P]
        R[l] += f" braço-alto {min(om):.0f}..{max(om):.0f}"
    c = np.array([p.cab for p in a.P])
    R["cabeca"] = " ".join(f"{n} {c[:, i].min():.0f}..{c[:, i].max():.0f}" for i, n in enumerate(("baixa", "tomba", "vira")))
    R["salto_max_graus"] = max((round(X.angulo(p.L[n].T @ r.L[n])), n, int(q)) for p, r, q in zip(a.P[:-1], a.P[1:], a.q[1:]) for n in p.L if "Hand" not in n or n[-4:] == "Hand")
    if pesado:
        S = {}
        for p, q in list(zip(a.P, a.q)):
            for k, n in dentro(p, versao=versao).items():
                S.setdefault(k, []).append((n, int(q)))
        R["dentro_mm"] = {"-".join(k): f"{len(v)}q, pior {max(v)}" for k, v in S.items()}
    return R
