"""Contas sobre as poses: chão, pés que escorregam, punhos e cotovelos, cabeça, espada contra o corpo, malha contra malha."""
import json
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


# ---------------------------------------------------------------- armas do jogo (armas.json, pecas*/arma_*.glb; só leitura)
LANCA = dict(posicao=(-.048, .08, -.55), rotacao=(0, 0, -.573576, .819152))   # a haste desce 0,55 m na mão, para as duas armas terem as mãos no mesmo sítio (ver animacao.md)


def armas():
    """{nome: (osso, giro 3x3, posição, V, F)}: a malha leve de cada arma e o encaixe, nos eixos do glTF."""
    if "a" not in _g:
        _g["a"] = {}
        for n, a in json.loads((X.AQUI / "armas.json").read_text())["armas"].items():
            g = X.Glb(X.AQUI / a[VERSAO]["ficheiro"])
            q = g.j["meshes"][0]["primitives"][0]
            e = a["encaixe"] | LANCA if n == "lanca" else a["encaixe"]
            _g["a"][n] = (e["osso"].replace(X.P, ""), X.mat(e["rotacao"]), np.array(e["posicao"], float), g.ler(q["attributes"]["POSITION"]).astype(float), g.ler(q["indices"]).astype(int).reshape(-1, 3), a)
    return _g["a"]


VERSAO = "leve"


def no_mundo(p, arma, x, direcao=False):
    """Pontos (ou direções) da arma, nos eixos do ficheiro dela, para o mundo."""
    n, R, t, *_ = armas()[arma]
    M = p.R[n] @ p.o.B[n]
    return np.asarray(x, float) @ (M @ R).T + (0 if direcao else p.p[n] + M @ t)


def espada(p, arma="espada"):
    """(pega, direção da haste, normal da chapa, gume) no mundo."""
    return no_mundo(p, arma, (0, 0, 0)), *no_mundo(p, arma, [(0, 0, 1), (1, 0, 0), (0, 1, 0)], True)


def malha_arma(p, arma):
    a = armas()[arma]
    return no_mundo(p, arma, a[3]), a[4]


def arvore_arma(p, arma):
    import bpy  # noqa: F401
    from mathutils.bvhtree import BVHTree
    V, F = malha_arma(p, arma)
    return BVHTree.FromPolygons(V.tolist(), F.tolist())


def _arvore(p, fora=()):
    import bpy  # noqa: F401
    from mathutils.bvhtree import BVHTree
    V, F, W, z = malha()
    Q = pele(p)
    f = F[~np.isin(z[F[:, 0]], fora)]
    return BVHTree.FromPolygons(Q.tolist(), f.tolist()), z[f[:, 0]]


FORA = dict(escudo=("maoE", "antebracoE"))                             # o que veste a arma não conta


def folga_arma(p, arma):
    """(menor distância em m, zona, {zona: faces atravessadas}) entre a arma e o corpo, sem a mão e o antebraço que a levam."""
    t, z = _arvore(p, FORA.get(arma, ("maoD", "antebracoD")))
    V, F = malha_arma(p, arma)
    pts = np.vstack([V, V[F].mean(1), *[(V[F[:, i]] + V[F[:, (i + 1) % 3]]) / 2 for i in range(3)]])
    m = (9, "")
    for q in pts:
        r = t.find_nearest(q.tolist(), m[0])
        if r[0] is not None and r[3] < m[0]:
            m = (r[3], z[r[2]])
    c = {}
    for _, i in arvore_arma(p, arma).overlap(t):
        c[z[i]] = c.get(z[i], 0) + 1
    return (0 if c else m[0], max(c, key=c.get) if c else m[1], c)


def corte(a, q, arma="espada", ao_longo=.95, h=.25):
    """No quadro q: (velocidade do ponto da lâmina em m/s, graus entre o gume e o sentido do corte; 0 = fio, 90 = chapa)."""
    p0, p, p1 = a.pose(q - h), a.pose(q), a.pose(q + h)
    x = [no_mundo(k, arma, (0, 0, ao_longo)) for k in (p0, p1)]
    v = (x[1] - x[0]) / (2 * h) * X.FPS
    _, d, n, g = espada(p, arma)
    w = v - d * (v @ d)
    return np.linalg.norm(v), math.degrees(math.acos(np.clip(abs(unit(w) @ g), 0, 1)))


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
    armas = getattr(a, "armas", ("espada", "maca", "escudo"))
    if "maca" not in armas:
        R["palma_fora_da_haste_mm"] = round(max(max(p.palma.values()) for p, q in zip(a.P, a.q) if p.palma and ("larga_E" not in a.c or a.v("larga_E", q)[0] == 0)) * 1000, 1)
    for w in armas:
        e = [malha_arma(p, w)[0][:, 2].min() for p in a.P]
        R[w + "_chao_mm"] = (round(min(e) * 1000), float(a.q[int(np.argmin(e))]))
    for l in ("Right", "Left"):
        g = np.array([X.angulos_braco(p, l) for p in a.P])
        R[l] = " ".join(f"{n} {g[:, i].min():.0f}..{g[:, i].max():.0f}" for i, n in enumerate(("cotovelo", "torcao", "dobra", "desvio")))
        om = [math.degrees(math.acos(np.clip(-(p.R["Spine2"].T @ unit(p.p[l + "ForeArm"] - p.p[l + "Arm"]))[2], -1, 1))) for p in a.P]
        R[l] += f" braço-alto {min(om):.0f}..{max(om):.0f}"
    c = np.array([p.cab for p in a.P])
    R["cabeca"] = " ".join(f"{n} {c[:, i].min():.0f}..{c[:, i].max():.0f}" for i, n in enumerate(("baixa", "tomba", "vira")))
    if pesado:
        for w in armas:
            f = [(folga_arma(p, w), q) for p, q in zip(a.P, a.q)]
            R[w + "_folga_mm"] = [(round(x[0] * 1000), x[1], int(q)) for x, q in sorted(f, key=lambda t: t[0][0])[:3]]
            c = {}
            for x, q in f:
                for k, n in x[2].items():
                    c.setdefault(k, []).append((int(q), n))
            R[w + "_atravessa"] = c
        if "maca" in armas:
            R["espada_escudo"] = [(int(q), n) for p, q in zip(a.P, a.q) if (n := len(arvore_arma(p, "espada").overlap(arvore_arma(p, "escudo"))))]
        S = {}
        for p, q in zip(a.P, a.q):
            for k, n in cruza(p).items():
                S.setdefault(k, []).append((n, int(q)))
        R["cruza"] = {"-".join(k): f"{len(v)}q, pior {max(v)}" for k, v in S.items()}
    return R
