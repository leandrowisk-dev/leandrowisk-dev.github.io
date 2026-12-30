"""A versão de horda do Lacaio: as quatro variantes com ~1.600 triângulos cada, para trocar pelo `_variantes_leve`. Ver variantes.md.

    python3 horda.py glb        # lacaio-do-ermo_variantes_horda.glb
    python3 horda.py fbx        # o .fbx, a partir desse .glb
    python3 horda.py medir      # triângulos, ações, chão, contorno em px, forro que fura
    python3 horda.py inspecionar  # o inspetor do estúdio, variante a variante
    python3 horda.py imagem     # horda.jpg: leve e horda lado a lado
    python3 horda.py tudo

Parte só do `lacaio-do-ermo_variantes_leve.glb` (forma, pano, ferramenta, ações) e do `lacaio-do-ermo_variantes.glb` (textura dos ossos).
Cada peça tem o seu tratamento:
  - capa: refeita feixe a feixe com as superfícies de `capa.py` e a mesma UV; frente em tiras lisas, pontas inteiras, avesso grosso;
  - ossos: reduzidos um a um e reassentados na forma da leve; dedos em blocos; cartas de UV novas no lugar das antigas, com a textura refeita;
  - linho, gola e ferramenta: vértices escolhidos entre os da leve, com a UV e os pesos deles.
"""
import io
import json
import math
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [p for p in (str(AQUI), str(AQUI.parents[1] / "estudio")) if p not in sys.path]
import variantes as VR  # noqa: E402

N = VR.N
P, G2B, MALHAS = VR.P, VR.G2B, VR.MALHAS
LEVE, CHEIA = VR.arquivo("leve"), VR.arquivo("cheia")
SAIDA = AQUI / "lacaio-do-ermo_variantes_horda.glb"
LADO = 512

# triângulos por peça (as de dois lados contam duas vezes)
ALVO = dict(cranio=246, pescoco=12, costelas=84, coluna=16, bacia=92, femur=46, canela=50, pe=32, umero=12, antebraco=26,
            mao=30, dedo=8, polegar=8, lamina=78, encaixe=22, cabo=28, volta=40, ponta=18, gola=30)


# ==========================================================================
# 1. Ler a leve e a cheia, por peça
# ==========================================================================
class Malha:
    """Uma malha do .glb, em metros e nos eixos do Blender, com a lista de ilhas."""

    def __init__(self, j, b, nome):
        pr = next(m for m in j["meshes"] if m["name"] == nome)["primitives"][0]
        a = {k: N.vetor(j, b, i) for k, i in pr["attributes"].items()}
        self.F = N.vetor(j, b, pr["indices"]).reshape(-1, 3).astype(int)
        self.X, self.N = (a[k].astype(float) @ G2B.T for k in ("POSITION", "NORMAL"))
        self.uv, self.J, self.W = a["TEXCOORD_0"].astype(float), a["JOINTS_0"].astype(int), a["WEIGHTS_0"].astype(float)
        self.ossos = [j["nodes"][i]["name"] for i in j["skins"][0]["joints"]]
        self.dono = np.array(self.ossos)[self.J[np.arange(len(self.X)), self.W.argmax(1)]]
        self.G = np.unique(np.round(self.X * 1e5).astype(int), axis=0, return_inverse=True)[1].ravel()[self.F]
        self.ilha = componentes(self.G)

    def cantos(self, m):
        F = self.F[m]
        return {"co": self.X[F], "no": self.N[F], "uv": self.uv[F], "J": self.J[F], "W": self.W[F]}


def componentes(F):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = F.max() + 1
    e = np.vstack([F[:, :2], F[:, 1:]])
    return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False)[1][F[:, 0]]


def solda(co):
    """Cantos (F, 3, 3) -> vértices por posição e índices, sem faces repetidas."""
    ch = np.round(co.reshape(-1, 3) * 1e5).astype(int)
    _, um, inv = np.unique(ch, axis=0, return_index=True, return_inverse=True)
    F = inv.reshape(-1, 3)
    ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
    return co.reshape(-1, 3)[um], F[ok]


def _area(V, F):
    return np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) / 2


def _arvore(V, F):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in f) for f in F])


def _bari(p, t):
    """Coordenadas baricêntricas de p (n, 3) nos triângulos t (n, 3, 3)."""
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    v0, v1, v2 = b - a, c - a, p - a
    d00, d01, d11, d20, d21 = ((x * y).sum(1) for x, y in ((v0, v0), (v0, v1), (v1, v1), (v2, v0), (v2, v1)))
    k = d00 * d11 - d01 * d01
    k = np.where(np.abs(k) < 1e-24, 1e-24, k)
    v, w = (d11 * d20 - d01 * d21) / k, (d00 * d21 - d01 * d20) / k
    x = np.clip(np.stack([1 - v - w, v, w], 1), 0, None)
    return x / x.sum(1, keepdims=True)


def _perto(tree, p):
    from mathutils import Vector
    r = [tree.find_nearest(Vector(q)) for q in p]
    return np.array([x[0] for x in r]), np.array([x[2] for x in r]), np.array([x[3] for x in r])


# ==========================================================================
# 2. Ossos: reduzir e reassentar
# ==========================================================================
def reassentar(V, F, Va, Fa, voltas=8, n=2600, freio=.25, folga=3.0):
    """Move os vértices para a superfície nova ficar, em média, em cima da antiga (mínimos quadrados): sem perder corpo nas cordas."""
    from scipy.sparse import coo_matrix, diags, vstack
    from scipy.sparse.linalg import lsqr
    rg = np.random.default_rng(3)
    velha, caixa = _arvore(Va, Fa), (Va.min(0), Va.max(0))
    a = _area(Va, Fa)
    i = rg.choice(len(Fa), n, p=a / a.sum())
    r = np.sort(rg.random((n, 2)), 1)
    pts = np.einsum("nk,nkd->nd", np.c_[r[:, 0], r[:, 1] - r[:, 0], 1 - r[:, 1]], Va[Fa[i]])
    pts = np.vstack([pts, Va])                                 # os vértices antigos são as quinas: contam também
    V0, V = V.copy(), V.copy()
    k = freio * math.sqrt(len(pts) / len(V))
    for _ in range(voltas):
        q, f, _d = _perto(_arvore(V, F), pts)
        w = _bari(q, V[F[f]])
        A = coo_matrix((w.ravel(), (np.repeat(np.arange(len(pts)), 3), F[f].ravel())), (len(pts), len(V)))
        M = vstack([A, diags(np.full(len(V), k))]).tocsr()
        V = np.stack([lsqr(M, np.r_[pts[:, c], k * V0[:, c]], x0=V[:, c])[0] for c in range(3)], 1)
        q, _f, d = _perto(velha, V)                            # nenhum vértice foge mais que `folga` da forma antiga, nem passa dos extremos dela
        V = q + (V - q) * np.minimum(1, folga / np.maximum(d, 1e-9))[:, None]
        V = np.clip(V, caixa[0] - 1.5, caixa[1] + 1.5)
    return V


def desvio(V, F, Va, Fa):
    """Quanto uma superfície se afasta da outra (média quadrática dos dois lados, mm)."""
    a = _perto(_arvore(V, F), pontos(Va[Fa], 900))[2]
    b = _perto(_arvore(Va, Fa), pontos(V[F], 900))[2]
    return math.sqrt((a ** 2).mean() + (b ** 2).mean())


def reduzir(co, alvo, simetria=False):
    """Dois caminhos: o Decimate, e vértice a vértice (que guarda os anéis das juntas). Fica o que menos se afasta da peça da leve."""
    import baixa as B
    V, F = solda(co)
    z = np.zeros((len(F), 3, 4))
    casos = [B._dec1((V * 1000).astype(np.float32), F.astype(np.int32), alvo, simetria)]
    if alvo < 200:                                             # no crânio, só o simétrico
        v, f = solda(enxugar({"co": V[F], "no": z[..., :3], "uv": z[..., :2], "J": z, "W": z}, alvo, vira=-.2)["co"])
        casos.append((v * 1000, f))
    out = []
    for i, (v, f) in enumerate(casos):
        v, f = B.fechar(v, f)
        if len(f) > alvo * 1.15:
            continue
        for freio in (.25, 1.0):
            x = reassentar(v.astype(float), f, V * 1000, F, freio=freio)
            if simetria and i == 0:
                x = B._simetrico(x)
            out.append((desvio(x, f, V * 1000, F), x / 1000, f))
    return min(out, key=lambda t: t[0])[1:]


def pontos(co, n=1500):
    """Pontos espalhados pela superfície, mais as quinas."""
    rg = np.random.default_rng(5)
    a = np.linalg.norm(np.cross(co[:, 1] - co[:, 0], co[:, 2] - co[:, 0]), axis=1)
    r = np.sort(rg.random((n, 2)), 1)
    w = np.c_[r[:, 0], r[:, 1] - r[:, 0], 1 - r[:, 1]]
    return np.vstack([np.einsum("nk,nkd->nd", w, co[rg.choice(len(co), n, p=a / a.sum())]), co.reshape(-1, 3)])


def bloco(co, alvo):
    """Casca convexa de várias pecinhas (os dedos), com `alvo` faces."""
    import baixa as B
    from scipy.spatial import ConvexHull
    V = np.unique(np.round(co.reshape(-1, 3) * 1e6), axis=0) / 1e6
    h = ConvexHull(V)
    F = h.simplices.copy()
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    vira = (n * h.equations[:, :3]).sum(1) < 0
    F[vira] = F[vira][:, ::-1]
    V, F = solda(V[F])
    v, f = B._dec1((V * 1000).astype(np.float32), F.astype(np.int32), alvo, False)
    v, f = B.fechar(v, f)
    v = reassentar(v.astype(float), f, V * 1000, F, voltas=4) / 1000
    v[:, 2] = np.maximum(v[:, 2], V[:, 2].min())               # nada abaixo da sola
    return v, f


def dedos_do_pe(co, ilha):
    """Cada dedo é uma cunha de três faces, da raiz (dentro do pé) à ponta, com a largura do dedo e o chão no lugar."""
    V, F = [], []
    for i in sorted(set(ilha)):
        x = co[ilha == i].reshape(-1, 3)
        y0, y1 = x[:, 1].min(), x[:, 1].max()                  # a frente é -Y
        a, b = x[x[:, 1] > y1 - .3 * (y1 - y0)], x[x[:, 1] < y0 + .3 * (y1 - y0)]
        ma, mb = (a.min(0) + a.max(0)) / 2, (b.min(0) + b.max(0)) / 2
        z0, k = x[:, 2].min(), len(V)
        zp = z0 + .85 * (b[:, 2].max() - z0)                   # a ponta fica na altura do dorso do dedo
        ra, rb = np.ptp(a[:, 0]) * .62, np.ptp(b[:, 0]) * .5
        V += [[ma[0] - ra, y1 + .004, z0], [ma[0] + ra, y1 + .004, z0], [ma[0], y1 + .004, a[:, 2].max() + .003], [mb[0] - rb, y0 - .001, zp], [mb[0] + rb, y0 - .001, zp]]
        F += [[k, k + 3, k + 2], [k + 1, k + 2, k + 4], [k + 2, k + 3, k + 4]]     # a sola não se vê
    V, F = np.array(V), np.array(F)
    c = V.reshape(-1, 5, 3)[F.min(1) // 5].mean(1) - [0, 0, .004]
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    vira = (n * (V[F].mean(1) - c)).sum(1) < 0
    F[vira] = F[vira][:, ::-1]
    return V, F[np.linalg.norm(n, axis=1) > 1e-8]


OSSO_PECA = {"Head": "cranio", "Neck": "pescoco", "Hips": "bacia", "LeftUpLeg": "femur", "LeftLeg": "canela", "LeftFoot": "pe",
             "LeftArm": "umero", "LeftForeArm": "antebraco", "LeftHand": "mao", "Spine": "coluna", "Spine1": "coluna"}


def ossos(leve):
    """[(nome, V, F, osso, ossos de onde vem a textura)]"""
    out = []
    de = lambda *o: np.isin(leve.dono[leve.F[:, 0]], [P + x for x in o])  # noqa: E731

    def par(nome, V, F, osso, fontes):
        d = lambda s: s.replace("Left", "Right")  # noqa: E731
        out.append((nome, V, F, P + osso, [P + x for x in fontes]))
        out.append((nome + "_D", V * [-1, 1, 1], F[:, ::-1], P + d(osso), [P + d(x) for x in fontes]))
    for osso, peca in OSSO_PECA.items():
        m = de(osso)
        co = leve.X[leve.F[m]]
        if peca == "pe":                                       # casca lisa: o vão do arco fica na textura
            x = pontos(co)
            y = x[:, 1] - x[:, 1].min()                        # do dedo para trás; dois blocos, para a curva do peito do pé
            c = np.ptp(x[:, 1])
            (va, fa), (vb, fb) = bloco(x[y < .62 * c], ALVO[peca] // 2), bloco(x[y > .52 * c], ALVO[peca] // 2)
            par(peca, np.vstack([va, vb]), np.vstack([fa, fb + len(va)]), osso, [osso])
        elif peca == "coluna":                                 # o corpo e os processos dos lados num bloco só
            out.append((peca + "_" + osso, *bloco(co, ALVO[peca]), P + osso, [P + osso]))
        elif peca in ("cranio", "bacia"):
            out.append((peca, *reduzir(co, ALVO[peca], True), P + osso, [P + osso]))
        elif not osso.startswith("Left"):
            out.append((peca + "_" + osso, *reduzir(co, ALVO[peca]), P + osso, [P + osso]))
        else:
            par(peca, *reduzir(co, ALVO[peca]), osso, [osso])
    m = de("Spine2")
    for i, peca in zip(sorted(set(leve.ilha[m]), key=lambda i: -(leve.ilha == i).sum()), ("costelas", "coluna")):
        out.append((peca + "_Spine2", *reduzir(leve.X[leve.F[leve.ilha == i]], ALVO[peca], peca == "costelas"), P + "Spine2", [P + "Spine2"]))
    par("dedos_pe", *dedos_do_pe(leve.X[leve.F[de("LeftToeBase")]], leve.ilha[de("LeftToeBase")]), "LeftToeBase", ["LeftToeBase"])
    h = "LeftHand"
    todos = [h + d + str(i) for d in ("Index", "Middle", "Ring", "Pinky") for i in (1, 2, 3)]
    par("dedos_1", *bloco(leve.X[leve.F[de(h + "Middle1", h + "Ring1")]], ALVO["dedo"]), h + "Middle1", todos)
    par("dedos_2", *bloco(leve.X[leve.F[de(h + "Middle2", h + "Ring2", h + "Middle3", h + "Ring3")]], ALVO["dedo"]), h + "Middle2", todos)
    pol = [h + "Thumb" + i for i in "123"]
    par("polegar", *bloco(leve.X[leve.F[de(*pol)]], ALVO["polegar"]), pol[1], pol)
    return out


# ==========================================================================
# 3. Linho, gola e ferramenta: ficam vértices da leve
# ==========================================================================
def enxugar(c, alvo, peso_uv=.35, beira=1.0, vira=.25):
    """Tira vértices um a um (cada um cai em cima de um vizinho) escolhendo o que menos muda a forma e a textura. As emendas de UV só andam
    ao longo delas mesmas. Devolve os cantos do que ficou. mm e px do atlas de 512."""
    n = len(c["co"])
    X = c["co"].reshape(-1, 3) * 1000
    _, um, g = np.unique(np.round(X * 100).astype(int), axis=0, return_index=True, return_inverse=True)
    g = g.ravel()
    X = X[um]
    uv = c["uv"].reshape(-1, 2) * LADO
    # canto (posição + UV): cada um aponta para um exemplar
    _, um2, h = np.unique(np.c_[g, np.round(uv * 8).astype(int)], axis=0, return_index=True, return_inverse=True)
    h = h.ravel()
    pos, T = g[um2], uv[um2]
    F = [tuple(h[3 * i:3 * i + 3]) for i in range(n)]
    F = {i: f for i, f in enumerate(F) if len({pos[k] for k in f}) == 3}
    orig = {i: i for i in F}
    nor = lambda f: np.cross(X[pos[f[1]]] - X[pos[f[0]]], X[pos[f[2]]] - X[pos[f[0]]])  # noqa: E731
    Q = np.zeros((len(X), 4, 4))
    ar = {}
    for i, f in F.items():
        k = nor(f)
        a = np.linalg.norm(k)
        if a < 1e-9:
            continue
        q = np.r_[k / a, -(k / a) @ X[pos[f[0]]]]
        for v in f:
            Q[pos[v]] += np.outer(q, q) * a / 2
        for a_, b_ in zip(f, f[1:] + f[:1]):
            ar.setdefault(frozenset((pos[a_], pos[b_])), []).append(k / a)
    for e, ns in ar.items():                                   # borda aberta e quina viva seguram o contorno
        if len(ns) == 1 or len(ns) == 2 and ns[0] @ ns[1] < .5:
            a, b = tuple(e)
            d = X[b] - X[a]
            for k in ns:
                m = np.cross(d, k)
                m /= np.linalg.norm(m) + 1e-9
                q = np.r_[m, -m @ X[a]]
                for v in e:
                    Q[v] += np.outer(q, q) * (d @ d) * beira

    def tentar(a, b):
        """a cai em b: (custo, faces novas) ou None."""
        fa = [i for i in F if a in [pos[k] for k in F[i]]]
        morre = [i for i in fa if b in [pos[k] for k in F[i]]]
        if not morre or len(morre) > 2:
            return None
        va = {pos[k] for i in fa for k in F[i]} - {a}
        vb = {pos[k] for i in F if b in [pos[q] for q in F[i]] for k in F[i]} - {b}
        if len(va & vb) != len(morre):
            return None
        leva = {}
        for i in morre:
            ka, kb = (next(k for k in F[i] if pos[k] == v) for v in (a, b))
            if leva.setdefault(ka, kb) != kb:
                return None
        novas, custo = {}, 0.0
        for i in fa:
            if i in morre:
                continue
            ka = next(k for k in F[i] if pos[k] == a)
            if ka not in leva:
                return None
            f = tuple(leva[k] if k == ka else k for k in F[i])
            n0, n1 = nor(F[i]), nor(f)
            if n0 @ n1 < vira * np.linalg.norm(n0) * np.linalg.norm(n1) or np.linalg.norm(n1) < 1e-6:
                return None
            novas[i] = f
        if not novas:
            return None
        p = np.r_[X[b], 1]
        custo = p @ Q[a] @ p
        for ka in {k for i in fa for k in F[i] if pos[k] == a}:    # a textura no lugar de onde saiu
            v = [f for i, f in novas.items() if ka in F[i]]
            if not v:
                continue
            t = np.array([[X[pos[k]] for k in f] for f in v])
            w = _bari(np.repeat(X[a][None], len(t), 0), t)
            d = np.linalg.norm((w[..., None] * t).sum(1) - X[a], axis=1)
            k = d.argmin()
            custo += peso_uv * np.sum((w[k] @ T[list(v[k])] - T[ka]) ** 2) * sum(np.linalg.norm(nor(F[i])) for i in fa) / 40
        return custo, novas, morre
    def pares_de(fs):
        e = {(pos[a], pos[b]) for f in fs for a, b in zip(f, f[1:] + f[:1])}
        return e | {(b, a) for a, b in e}
    op = {ab: tentar(*ab) for ab in sorted(pares_de(F.values()))}
    while len(F) > alvo:
        bons = [(r[0], *ab) for ab, r in op.items() if r]
        if not bons:
            break
        _, a, b = min(bons)
        _, novas, morre = op[a, b]
        perto = {pos[k] for i in (*novas, *morre) for k in F[i]}
        F.update(novas)
        for i in morre:
            del F[i]
        Q[b] += Q[a]
        op = {ab: r for ab, r in op.items() if not perto & set(ab)}      # só refaz as contas de quem encosta no que mudou
        op |= {ab: tentar(*ab) for ab in sorted(pares_de(f for f in F.values() if perto & {pos[k] for k in f})) if perto & set(ab)}
    k = um2[np.array(list(F.values()))]
    out = {q: v.reshape(3 * n, -1)[k] for q, v in c.items()}
    co = out["co"]                                             # normal: a da leve, a não ser que brigue com a face nova
    fn = np.cross(co[:, 1] - co[:, 0], co[:, 2] - co[:, 0])
    fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-20
    ruim = (out["no"] * fn[:, None]).sum(-1) < .35
    out["no"] = np.where(ruim[..., None], fn[:, None], out["no"])
    return out


def panos_e_ferramenta(m, qual):
    """As ilhas da variante que não são osso nem folha de capa."""
    out = {}
    d = m.dono[m.F[:, 0]]
    for i in np.unique(m.ilha):
        k = m.ilha == i
        c = m.cantos(k)
        px, x = c["uv"].reshape(-1, 2) * LADO, c["co"].reshape(-1, 3) * 1000
        t = np.ptp(x, 0)
        if "sec_arma" in d[k]:
            nome = "cabo" if t[1] > 800 else "lamina" if t[1] > 250 else "encaixe"
        elif "sec_linho" in d[k]:
            nome = "ponta"
        elif d[k][0].startswith("sec_capa") and px[:, 0].min() > 137 and px[:, 0].max() < 232 and px[:, 1].min() > 119 and px[:, 1].max() < 186:
            nome = "gola"
        elif d[k][0].startswith("sec_capa") and px[:, 0].min() > 233 and px[:, 0].max() < 360 and px[:, 1].max() < 262:
            if k.sum() < 40:                                   # o forro do linho, debaixo da volta: ninguém vê
                continue
            nome = "volta"
        else:
            continue
        out[f"{nome}_{i}"] = enxugar(c, ALVO[nome])
    return out


# ==========================================================================
# 4. Capa: as mesmas superfícies, feixe a feixe
# ==========================================================================
def folha(fs, cam, linhas, dentro, fina=False):
    """Troca de `baixa._folha`. Cada feixe é uma tira lisa na altura média do estufado (o estufado vem do normal map), com as pontas de palha
    iguais às da leve. O avesso é um forro grosso, uma face larga a cada dois feixes. A asa guarda a beira cortada."""
    import baixa as B
    import capa as K
    m = B._Malha()
    s0t, s1t = (0, 345) if cam == "cima" else (200, 465)
    esc = lambda s: (s - s0t) / (s1t - s0t)  # noqa: E731
    linhas = [s for s in linhas if s != 163]
    rel = lambda s: float(K.relevo_feixe(cam, s))  # noqa: E731
    tuv = lambda f, v, s: ((1 - v) if f.vira else v, float(esc(s)))  # noqa: E731

    def front(f, v, s, h, aba=0.0, cor=1.0):
        i = m.v(K.pos(f, v, s, .3 + rel(s) * h, aba), cam, f.a + (f.b - f.a) * v, s, f.painel, cor)
        m.nv[i] = K.normal_feixe(f, v, s)
        return i
    ant = None
    for f in fs:
        z = f"tira_{cam}_{f.tira}"
        vs, aps = K.bordas_feixe(f)
        c0 = ant[0] if ant else [front(f, 0, s, .55) for s in linhas]
        a0 = ant[1] if ant else front(f, 0, aps[0], .2)
        c1 = [front(f, 1, s, .55) for s in linhas]
        ap = [a0] + [front(f, v, s, .2 if v in (0, 1) else 0) for v, s in zip(vs[1:], aps[1:])]
        for r in range(len(linhas) - 1):
            q = [c0[r], c1[r], c1[r + 1], c0[r + 1]]
            t = [tuv(f, v, linhas[k]) for v, k in ((0, r), (1, r), (1, r + 1), (0, r + 1))]
            m.f([q[0], q[2], q[1]], [t[0], t[2], t[1]], z, f)
            m.f([q[0], q[3], q[2]], [t[0], t[3], t[2]], z, f)
        B._zip(m, [c0[-1], c1[-1]], ap, [tuv(f, v, linhas[-1]) for v in (0, 1)], [tuv(f, v, s) for v, s in zip(vs, aps)], z, True, f)
        for k, (sa, sb, ia, ib, aba) in enumerate(f.linguas[1]):
            va, vb = vs[k], vs[k + 1]
            la, lb = va + (vb - va) * ia, vb - (vb - va) * ib
            sA, sB = sa + (sb - sa) * ia, sb - (sb - sa) * ib
            fa, fb = front(f, la, sA, 0, aba, .92), front(f, lb, sB, 0, aba, .92)
            A, C = ap[k], ap[k + 1]
            uA, uB, uf, ug = tuv(f, va, aps[k]), tuv(f, vb, aps[k + 1]), tuv(f, la, sA), tuv(f, lb, sB)
            m.f([A, fb, C], [uA, ug, uB], z, f)
            m.f([A, fa, fb], [uA, uf, ug], z, f)
            if cam == "asa":
                ta, tb = (m.v(K.pos(f, v, s, -float(K.espessura(s, cam)), aba), cam, f.a + (f.b - f.a) * v, s, f.painel, -1) for v, s in ((la, sA), (lb, sB)))
                p = [(.2, .92), (.9, .92), (.9, 1.0), (.2, 1.0)]
                m.f([fa, ta, tb], [p[0], p[3], p[2]], "corte")
                m.f([fa, tb, fb], [p[0], p[2], p[1]], "corte")
        ant = (c1, ap[-1])
    # avesso
    passo = 2 if cam != "asa" else 3
    grupos = [fs[i:i + passo] for i in range(0, len(fs), passo)]
    if len(grupos) > 1 and len(grupos[-1]) < passo:            # nada de tira solta e estreita no fim
        grupos[-2:] = [grupos[-2] + grupos[-1]]
    alto, fundo = float(dentro[0]), min(min(K.bordas_feixe(f)[1]) for f in fs) - 6
    if fundo > alto + 15:
        E = lambda f, v, s: m.v(K.pos(f, v, s, -float(K.espessura(s, cam)) - 1.5), cam, f.a + (f.b - f.a) * v, s, f.painel, -1)  # noqa: E731
        ss = [alto, fundo] if cam == "baixo" or alto > 100 else [alto, 120.0, fundo]
        col = [[E(grupos[0][0], 0, s) for s in ss]] + [[E(g[-1], 1, s) for s in ss] for g in grupos]
        W = lambda v, s: (float(v), float(np.clip(esc(s), 0, 1)))  # noqa: E731
        for a, b in zip(col, col[1:]):
            for r in range(len(ss) - 1):
                t = [W(0, ss[r]), W(1, ss[r]), W(1, ss[r + 1]), W(0, ss[r + 1])]
                m.f([a[r], b[r], b[r + 1]], t[:3], "avesso")
                m.f([a[r], b[r + 1], a[r + 1]], [t[0], t[2], t[3]], "avesso")
        for f in fs:                                           # as costas das pontas: uma cunha por feixe, para o painel erguido não ficar oco
            if f.L > fundo + 20 and cam != "asa":
                m.f([E(f, 0, fundo), E(f, 1, fundo), E(f, .5, f.L - 8)], [W(0, fundo), W(1, fundo), W(.5, f.L)], "avesso")
    return m


def capa(qual, pr):
    """Pelo caminho de `capa_variantes.py`, com a folha acima no lugar da de `baixa.py`."""
    import baixa as B
    velha, B._folha = B._folha, folha
    try:
        return VR.capa_nova(pr, qual)
    finally:
        B._folha = velha


# ==========================================================================
# 5. Textura dos ossos: cartas novas, no lugar das antigas
# ==========================================================================
def _ler_imagens(j, b):
    from PIL import Image
    return {k: np.asarray(Image.open(io.BytesIO(x)).convert("RGB")).astype(float) for k, (_, x) in VR.imagens(j, b).items()}


def _pintar(uv, n, valor=None, folga=0):
    """Rasteriza triângulos de UV (px, y para baixo): devolve índice da face por pixel (-1 = nada)."""
    M = np.full((n, n), -1)
    y, x = np.mgrid[0:n, 0:n] + .5
    for i, t in enumerate(uv):
        a, b = np.floor(t.min(0) - 1 - folga).astype(int).clip(0), np.ceil(t.max(0) + 1 + folga).astype(int).clip(0, n)
        s = np.s_[a[1]:b[1], a[0]:b[0]]
        d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[1, 1] - t[0, 1]) * (t[2, 0] - t[0, 0])
        if abs(d) < 1e-9:
            continue
        X, Y = x[s] - t[0, 0], y[s] - t[0, 1]
        w1 = (X * (t[2, 1] - t[0, 1]) - Y * (t[2, 0] - t[0, 0])) / d
        w2 = (Y * (t[1, 0] - t[0, 0]) - X * (t[1, 1] - t[0, 1])) / d
        e = folga * np.array([np.linalg.norm(t[1] - t[2]), np.linalg.norm(t[2] - t[0]), np.linalg.norm(t[0] - t[1])]) / abs(d)
        ok = (1 - w1 - w2 >= -e[0]) & (w1 >= -e[1]) & (w2 >= -e[2])
        M[s] = np.where(ok & (M[s] < 0), i, M[s])
    return M


def dispor(cartas, livre, escala, margem=2):
    """Encaixa as cartas (lista de (faces, uv em mm)) na área livre: maiores primeiro, em quatro giros. None se não couber."""
    from scipy.ndimage import binary_dilation
    from scipy.signal import fftconvolve
    livre = livre.copy()
    out = {}
    tam = sorted(range(len(cartas)), key=lambda i: -np.prod(np.ptp(cartas[i][1].reshape(-1, 2), 0) + 1))
    for i in tam:
        t = cartas[i][1] * escala
        melhor = None
        for g in range(2):
            u = t if g == 0 else np.stack([-t[..., 1], t[..., 0]], -1)
            u = u - u.reshape(-1, 2).min(0) + margem + .5
            w, h = np.ceil(u.reshape(-1, 2).max(0) + margem + .5).astype(int)
            if max(w, h) > LADO:
                continue
            lado = max(w, h)
            k = binary_dilation(_pintar(u, lado, folga=.7) >= 0, iterations=margem - 1)[:h, :w]
            c = fftconvolve((~livre).astype(np.float32), k[::-1, ::-1].astype(np.float32), "valid")
            y, x = np.nonzero(c < .5)
            if len(y):
                n = (y * 1.0 + x * .02).argmin()
                if melhor is None or y[n] + h < melhor[0]:
                    melhor = (y[n] + h, x[n], y[n], u, k)
        if melhor is None:
            return None
        _, x, y, u, k = melhor
        livre[y:y + k.shape[0], x:x + k.shape[1]] &= ~k
        out[i] = u + [x, y]
    return out


def _quadro(t, uv, nos):
    """Tangente por ponto: a da face pela UV (v para cima), endireitada contra a normal. t, uv: (n, 3, .); nos: (n, 3)."""
    e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    T = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) * np.sign(det)[:, None]
    T = T - nos * (T * nos).sum(1, keepdims=True)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-20
    return T, np.cross(nos, T) * np.sign(det)[:, None]


def _amostra(im, uv):
    from scipy.ndimage import map_coordinates
    n = im.shape[0]
    c = [np.clip(uv[:, 1] * n - .5, 0, n - 1), np.clip(uv[:, 0] * n - .5, 0, n - 1)]
    return np.stack([map_coordinates(im[..., k], c, order=1) for k in range(3)], 1)


def normais_osso(V, F, rot, quina=55):
    """Lisa dentro da carta; entre cartas, só onde a dobra é suave."""
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    a = np.linalg.norm(fn, axis=1, keepdims=True) + 1e-20
    u = fn / a
    no = np.zeros((len(F), 3, 3))
    c = math.cos(math.radians(quina))
    for v in range(len(V)):
        fs, qs = np.nonzero(F == v)
        for f, q in zip(fs, qs):
            ok = (u[fs] @ u[f] > c) | (rot[fs] == rot[f]) & (u[fs] @ u[f] > .2)
            x = fn[fs[ok]].sum(0)
            no[f, q] = x / np.linalg.norm(x)
    return no


def e_forro(uv):
    """Faces que leem o quadrado do avesso no atlas (uv por canto, 0 a 1)."""
    u = uv * 1024
    return (u[..., 0] < 206).all(-1) & (u[..., 1] > 234).all(-1) & (u[..., 1] < 372).all(-1)


def e_palha(uv):
    """Faces da frente da capa: leem as tiras de palha."""
    u = uv * 1024
    return (u[..., 0] < 464).all(-1) & (u[..., 1] > 405).all(-1)


def nunca_vistas(malha, partes, passo=5, resto=8):
    """Faces que a câmera do jogo nunca vê: todas as ações (um quadro em `passo`), oito direções que giram a cada quadro, a 42 graus e um
    pouco acima e abaixo. `resto`: também sai a que, somando todas as vistas, não passa de 2 px (8 amostras). O forro da capa fica sempre: é ele que faz a sombra do lado de baixo."""
    c = VR.juntar(*partes)
    b = Boneco(LEVE, malha)
    m, F = b.m, np.arange(len(c["co"]) * 3).reshape(-1, 3)
    m.X, m.J, m.W = c["co"].reshape(-1, 3), c["J"].reshape(-1, 4), c["W"].reshape(-1, 4)
    vistas = np.zeros(len(F), int)
    for k, acao in enumerate(VR.ACOES[:-1] + (acao_de(malha, "death"),)):
        T = len(N.poses_do_glb(LEVE, acao)["sec_arma"])
        for q in list(range(1 + k % passo, T, passo)) + [T]:
            X = b.em(acao, q)
            for i in range(8):
                I, _ = tela(projetar(X, i * 45 + q * 11 % 45, CAMERA["alto"] + (0, 12, -8, 0)[(i + q) % 4]), F)
                vistas += np.bincount(I[I >= 0], minlength=len(F))
    print(f"  {malha}: {(vistas == 0).sum()} nunca, {(vistas <= resto).sum()} até {resto}, {(vistas <= 24).sum()} até 24 amostras", flush=True)
    return (vistas <= resto) & ~e_forro(c["uv"])


def ossos_com_textura(leve, cheia, jl, bl, jc, bc, malhas):
    """Cantos dos ossos (iguais nas quatro) e as quatro imagens de 512."""
    import bpy
    import uv as U
    from scipy.ndimage import distance_transform_edt
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pecas = ossos(leve)
    # --- a área que os ossos da leve usavam, menos tudo o que continua em uso
    usa = np.zeros((LADO, LADO), bool)
    for c in malhas:
        usa |= _pintar(c["uv"] * LADO, LADO, folga=1.5) >= 0
    bloco_ = np.zeros_like(usa)
    for x, y, w, h in U.GRUPOS["ossos"] + U.GRUPOS["cranio"]:
        bloco_[(1024 - y - h) // 2 + 1:(1024 - y) // 2 - 1, x // 2 + 1:(x + w) // 2 - 1] = True
    livre_o, livre_c = (bloco_ & ~usa).copy(), (bloco_ & ~usa).copy()
    x, y, w, h = U.GRUPOS["cranio"][0]
    cx = np.s_[(1024 - y - h) // 2:(1024 - y) // 2, x // 2:(x + w) // 2]
    livre_o[cx] = False
    so = np.zeros_like(usa)
    so[cx] = True
    livre_c &= so
    # --- cartas
    cartas = {"cranio": [], "ossos": []}
    for ip, (nome, V, F, osso, _) in enumerate(pecas):
        for fs, t in U.ilhas_uv(V * 1000, F, 74):
            if not np.isfinite(t).all():                       # o Blender não abriu: projeção no plano da face maior
                x = V[F[fs]] * 1000
                fn = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0])
                e = x[np.linalg.norm(fn, axis=1).argmax()]
                e = np.linalg.qr(np.stack([e[1] - e[0], e[2] - e[0]], 1))[0]
                t = x @ e
                print("  carta projetada:", nome, len(fs), np.linalg.norm(fn, axis=1).round(2))
            cartas["cranio" if nome == "cranio" else "ossos"].append((ip, np.asarray(fs), np.asarray(t, float)))
    uvs, rots = [np.zeros((len(p[2]), 3, 2)) for p in pecas], [np.zeros(len(p[2]), int) for p in pecas]
    for g, livre in (("cranio", livre_c), ("ossos", livre_o)):
        cs = [(fs, t) for _, fs, t in cartas[g]]
        a, b, certo = .05, 1.5, None                           # a maior escala que cabe (px por mm)
        while b - a > .01:
            e = (a + b) / 2
            r = dispor(cs, livre, e)
            if r is None:
                b = e
            else:
                a, certo = e, r
        print(f"  {g}: {len(cs)} cartas a {a:.2f} px por mm")
        for i, u in certo.items():
            ip, fs, _ = cartas[g][i]
            uvs[ip][fs], rots[ip][fs] = u, i
    # --- textura
    im, alta = _ler_imagens(jl, bl), _ler_imagens(jc, bc)
    novo = {k: v.copy() for k, v in im.items()}
    pintou = np.zeros((LADO, LADO), bool)
    out = []
    dc = cheia.dono[cheia.F[:, 0]]
    for (nome, V, F, osso, fontes), uv, rot in zip(pecas, uvs, rots):
        no = normais_osso(V, F, rot)
        out.append({"co": V[F], "no": no, "uv": uv / LADO, "J": np.tile([leve.ossos.index(osso), 0, 0, 0], (len(F), 3, 1)), "W": np.tile([1., 0, 0, 0], (len(F), 3, 1))})
        k = np.nonzero(np.isin(dc, fontes))[0]
        if nome.startswith("costelas"):
            k = k[np.isin(cheia.ilha[k], [i for i in np.unique(cheia.ilha[k]) if np.ptp(cheia.X[cheia.F[cheia.ilha == i]].reshape(-1, 3)[:, 0]) > .08])]
        Fc = cheia.F[k]
        arv = _arvore(cheia.X, Fc)
        S = 3                                                  # nove amostras por pixel
        M = _pintar(uv * S, LADO * S, folga=.8 * S)
        y, x = np.nonzero(M >= 0)
        f = M[y, x]
        p2 = (np.c_[x, y] + .5) / S
        h = lambda q: np.c_[q, np.zeros(len(q))]  # noqa: E731
        w = _bari(h(p2), np.concatenate([uv[f], np.zeros((len(f), 3, 1))], -1))
        X = np.einsum("nk,nkd->nd", w, V[F[f]])
        n0 = np.einsum("nk,nkd->nd", w, no[f])
        n0 /= np.linalg.norm(n0, axis=1, keepdims=True)
        q, fc, d = _perto(arv, X)
        tc, uc = cheia.X[Fc[fc]], cheia.uv[Fc[fc]]
        wc = _bari(q, tc)
        ua = np.einsum("nk,nkd->nd", wc, uc)
        nc = np.einsum("nk,nkd->nd", wc, cheia.N[Fc[fc]])
        nc /= np.linalg.norm(nc, axis=1, keepdims=True) + 1e-20
        cima = lambda t: t * [1, -1]  # noqa: E731
        T, B_ = _quadro(tc, cima(uc), nc)
        a = _amostra(alta["normal"], ua) / 127.5 - 1
        mundo = T * a[:, :1] + B_ * a[:, 1:2] + nc * a[:, 2:]
        T, B_ = _quadro(V[F[f]], cima(uv[f]), n0)
        loc = np.stack([(mundo * v).sum(1) for v in (T, B_, n0)], 1)
        loc[:, 2] = np.maximum(loc[:, 2], .25)
        loc /= np.linalg.norm(loc, axis=1, keepdims=True)
        vao = 1 - .5 * np.clip((d * 1000 - 2.5) / 7, 0, 1) if nome.startswith(("dedos_1", "dedos_2", "polegar", "pe", "coluna")) and nome[:3] != "pes" else np.ones(len(d))      # onde o bloco tapa um vão, a textura escurece
        val = {"normal": (loc + 1) * 127.5, **{c: _amostra(alta[c], ua) for c in ("cor", "orm", "emissao")}}
        val["cor"] = val["cor"] * vao[:, None]
        celula = (y // S) * LADO + x // S
        cont = np.bincount(celula, minlength=LADO * LADO)
        ok = (cont > 0).reshape(LADO, LADO)
        for c, v in val.items():
            s = np.stack([np.bincount(celula, v[:, i], LADO * LADO) for i in range(3)], 1) / np.maximum(cont, 1)[:, None]
            novo[c][ok] = s.reshape(LADO, LADO, 3)[ok]
        pintou |= ok
    # sangria: o resto da área dos ossos repete o pixel pintado mais próximo
    for livre in (livre_c, livre_o):
        i = distance_transform_edt(~(pintou & livre), return_distances=False, return_indices=True)
        for v in novo.values():
            v[livre & ~pintou] = v[i[0], i[1]][livre & ~pintou]
    mudou = livre_c | livre_o
    return VR.juntar(*out), {k: np.where(mudou[..., None], v, im[k]) for k, v in novo.items()}, {p[0]: len(p[2]) for p in pecas}


def _gravar_imagens(novo, jl, bl):
    """JPEG com a maior qualidade que não passa do peso da imagem da leve."""
    from PIL import Image
    out = {}
    for k, (i, x) in VR.imagens(jl, bl).items():
        im = Image.fromarray(np.round(novo[k]).clip(0, 255).astype(np.uint8))
        for q in range(95, 60, -1):
            f = io.BytesIO()
            if k == "emissao":
                im.save(f, "PNG", optimize=True)
                break
            im.save(f, "JPEG", quality=q, optimize=True, subsampling=0 if k == "normal" else 2)
            if len(f.getvalue()) <= len(x):
                break
        print(f"  {k}: {len(f.getvalue()) / 1024:.0f} KB (leve {len(x) / 1024:.0f})" + ("" if k == "emissao" else f", qualidade {q}"))
        out[i] = f.getvalue()
    return out


# ==========================================================================
# 6. Montar e gravar
# ==========================================================================
def fazer_glb(aparar=True):
    jl, bl = N.ler_glb(LEVE)
    jc, bc = N.ler_glb(CHEIA)
    pr = VR.Pronto("leve")
    leve = {n: Malha(jl, bl, n) for n in MALHAS}
    partes = {}
    for n in MALHAS:
        p = panos_e_ferramenta(leve[n], n)
        partes[n] = {"capa": capa(n, pr), **p}
        print(n, {k: len(v["co"]) for k, v in partes[n].items()})
    corpo, novo, conta = ossos_com_textura(leve["comum"], Malha(jc, bc, "comum"), jl, bl, jc, bc, [c for p in partes.values() for c in p.values()])
    print("ossos", len(corpo["co"]), conta)
    imgs = _gravar_imagens(novo, jl, bl)
    # --- o mesmo arquivo da leve, com outras malhas e outras imagens; o que é das ações e do esqueleto passa byte a byte
    j = json.loads(json.dumps(jl))
    a = VR.Arquivo()
    vistas, aces = {}, {}

    def leva(i):
        if i not in aces:
            x = dict(jl["accessors"][i])
            k = x["bufferView"]
            if k not in vistas:
                v = jl["bufferViews"][k]
                o = v.get("byteOffset", 0)
                vistas[k] = a.vista(bl[o:o + v["byteLength"]], v.get("target"), v.get("byteStride"))
            a.aces.append({**x, "bufferView": vistas[k]})
            aces[i] = len(a.aces) - 1
        return aces[i]
    ms = []
    for n in MALHAS:
        c = VR.juntar(corpo, *partes[n].values())
        some = nunca_vistas(n, [c]) if aparar else np.zeros(len(c["co"]), bool)
        print(f"{n}: {some.sum()} faces que não se veem saem, de {len(some)}")
        v, F = VR.soldar({k: x[~some] for k, x in c.items()})
        at = {k: a.acessor((v[k] @ G2B).astype("<f4"), "VEC3", alvo=34962, limites=k == "POSITION") for k in ("POSITION", "NORMAL")}
        at["TEXCOORD_0"] = a.acessor(np.round(v["TEXCOORD_0"].clip(0, 1) * 65535).astype("<u2"), "VEC2", alvo=34962, norma=True)
        at["JOINTS_0"] = a.acessor(v["JOINTS_0"].astype("u1"), "VEC4", alvo=34962)
        at["WEIGHTS_0"] = a.acessor(v["WEIGHTS_0"].astype("u1"), "VEC4", alvo=34962, norma=True)
        ms.append({"name": n, "primitives": [{"attributes": at, "indices": a.acessor(F.ravel().astype("<u2"), "SCALAR", alvo=34963), "material": 0}]})
        print(f"{n}: {len(F)} triângulos, {len(v['POSITION'])} vértices")
    assert [m["name"] for m in jl["meshes"]] == [m["name"] for m in ms]
    j["meshes"] = ms
    j["asset"]["generator"] = "horda.py"
    j["skins"][0]["inverseBindMatrices"] = leva(jl["skins"][0]["inverseBindMatrices"])
    for an in j["animations"]:
        for s in an["samplers"]:
            s["input"], s["output"] = leva(s["input"]), leva(s["output"])
    for i, x in imgs.items():
        j["images"][i]["bufferView"] = a.vista(x)
    j["accessors"], j["bufferViews"] = a.aces, a.vistas
    N.gravar_glb(SAIDA, j, a.blob)
    print(f"{SAIDA.name}: {SAIDA.stat().st_size / 1024:.0f} KB (leve {LEVE.stat().st_size / 1024:.0f})")



# ==========================================================================
# 7. FBX
# ==========================================================================
def fazer_fbx():
    velha = VR.arquivo
    VR.arquivo = lambda versao, ext=".glb": SAIDA.with_suffix(ext)
    try:
        VR.fazer_fbx("leve")
    finally:
        VR.arquivo = velha
    print(f"{SAIDA.stem}.fbx: {SAIDA.with_suffix('.fbx').stat().st_size / 1024:.0f} KB (leve {LEVE.with_suffix('.fbx').stat().st_size / 1024:.0f})")


# ==========================================================================
# 8. Câmera do jogo: 42 graus de altura, lente de 32 (vertical), 14 m, tela de 1080 linhas
# ==========================================================================
CAMERA = dict(alto=42.0, lente=32.0, longe=14.0, linhas=1080, mira=(0, 0, .8))
POSES = (("parado", "idle-loop", 1), ("ataque", "attack", 20), ("morte", "death", 86))


def acao_de(malha, acao):
    return "death_elite" if acao == "death" and malha == "elite" else acao


def _eixos(az, alto=None):
    a, e = math.radians(az), math.radians(CAMERA["alto"] if alto is None else alto)
    d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    x = np.array([math.cos(a), math.sin(a), 0])
    return x, np.cross(d, x), d


def projetar(X, az, alto=None):
    """Metros -> px da tela do jogo (a partir da mira) e distância."""
    x, y, d = _eixos(az, alto)
    q = X - np.array(CAMERA["mira"])
    z = CAMERA["longe"] - q @ d
    f = CAMERA["linhas"] / 2 / math.tan(math.radians(CAMERA["lente"] / 2))
    return np.stack([q @ x * f / z, -(q @ y) * f / z, z], 1)


def tela(Q, F, meia=150, k=2):
    """Quem se vê em cada pixel (k amostras por px do jogo): índice da face, -1 = fundo. Só a face da frente conta, como no material."""
    n = 2 * meia * k
    I, Z = np.full((n, n), -1), np.full((n, n), 1e9)
    T = np.concatenate([(Q[:, :2] + meia) * k, Q[:, 2:]], 1)[F]
    d = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])
    a = np.ceil(T[..., :2].min(1) - .5).astype(int).clip(0, n)
    b = np.floor(T[..., :2].max(1) - .5).astype(int).clip(-1, n - 1) + 1
    for i in np.nonzero((d < -1e-9) & (b > a).all(1))[0]:
        t = T[i]
        s = np.s_[a[i, 1]:b[i, 1], a[i, 0]:b[i, 0]]
        y, x = np.ogrid[s]
        X, Y = x + .5 - t[0, 0], y + .5 - t[0, 1]
        w1 = (X * (t[2, 1] - t[0, 1]) - Y * (t[2, 0] - t[0, 0])) / d[i]
        w2 = (Y * (t[1, 0] - t[0, 0]) - X * (t[1, 1] - t[0, 1])) / d[i]
        z = t[0, 2] + w1 * (t[1, 2] - t[0, 2]) + w2 * (t[2, 2] - t[0, 2])
        ok = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1) & (z < Z[s])
        Z[s][ok] = z[ok]
        I[s][ok] = i
    return I, Z


class Boneco:
    """Uma malha de um dos arquivos, que se deixa pôr em qualquer quadro."""

    def __init__(self, arq, malha):
        self.arq, self.nome = arq, malha
        self.m = Malha(*N.ler_glb(arq), malha)
        self.F, self.poses = self.m.F, {}

    def em(self, acao, q, M=None):
        M = M or self.poses.setdefault(acao, None) or N.poses_do_glb(self.arq, acao)
        self.poses[acao] = M
        G = np.stack([M[o][q - 1] for o in self.m.ossos])
        Vh = np.c_[self.m.X, np.ones(len(self.m.X))]
        return np.einsum("nk,nkij,nj->ni", self.m.W, G[self.m.J], Vh)[:, :3]


# ==========================================================================
# 9. Régua
# ==========================================================================
def _acoes_iguais():
    """Maior diferença entre as curvas dos dois arquivos, e se a lista de canais, os nós e as juntas são os mesmos."""
    (a, ba), (b, bb) = N.ler_glb(LEVE), N.ler_glb(SAIDA)
    d = 0.0
    assert a["nodes"] == b["nodes"] and a["skins"][0]["joints"] == b["skins"][0]["joints"] and a["materials"] == b["materials"]
    assert np.array_equal(N.vetor(a, ba, a["skins"][0]["inverseBindMatrices"]), N.vetor(b, bb, b["skins"][0]["inverseBindMatrices"]))
    assert [x["name"] for x in a["animations"]] == [x["name"] for x in b["animations"]]
    for x, y in zip(a["animations"], b["animations"]):
        assert [c["target"] for c in x["channels"]] == [c["target"] for c in y["channels"]]
        for s, t in zip(x["samplers"], y["samplers"]):
            for k in ("input", "output"):
                d = max(d, float(np.abs(N.vetor(a, ba, s[k]) - N.vetor(b, bb, t[k])).max()))
    return d


def medir(passo=9):
    from scipy.ndimage import distance_transform_edt
    print("diferença nas ações:", _acoes_iguais())
    k = 2
    print("| Malha | Triângulos | Altura no descanso, leve / horda (mm) | Contorno: pior px (onde) | 95% dos quadros até | Área trocada | Forro onde a leve mostra palha, px | Mais fundo no chão, leve / horda (mm) | Maior esticão de aresta, leve / horda |")
    print("|---|---|---|---|---|---|---|---|---|")
    for n in MALHAS:
        a, b = Boneco(LEVE, n), Boneco(SAIDA, n)
        fa, fb = e_palha(a.m.uv[a.F]), e_forro(b.m.uv[b.F])
        pior, todas, area, forro, chao, puxa = (0, ""), [], [], (0, ""), [9e9, 9e9], [1.0, 1.0]
        arestas = []
        for o in (a, b):
            e = np.unique(np.sort(np.vstack([o.F[:, [0, 1]], o.F[:, [1, 2]], o.F[:, [2, 0]]]), 1), axis=0)
            L = np.linalg.norm(o.m.X[e[:, 0]] - o.m.X[e[:, 1]], axis=1)
            arestas.append((e[L > .015], L[L > .015]))
        for acao in VR.ACOES[:-1] + (acao_de(n, "death"),):
            T = len(N.poses_do_glb(LEVE, acao)["sec_arma"])
            for q in sorted({1, T, *range(1, T, passo), *([20] if acao == "attack" else [])}):
                X, Y = a.em(acao, q), b.em(acao, q)
                for i, (o, x) in enumerate(((a, X), (b, Y))):
                    e, L = arestas[i]
                    puxa[i] = max(puxa[i], float((np.linalg.norm(x[e[:, 0]] - x[e[:, 1]], axis=1) / L).max()))
                    if acao != "spawn":
                        chao[i] = min(chao[i], x[np.unique(o.F)][:, 2].min() * 1000)
                for i in range(4):
                    az = i * 90 + q * 17 % 90
                    (I, _), (J, _) = tela(projetar(X, az), a.F, k=k), tela(projetar(Y, az), b.F, k=k)
                    A, B = I >= 0, J >= 0
                    if not A.any():
                        continue
                    d = max(distance_transform_edt(~B)[A].max() if B.any() else 0, distance_transform_edt(~A)[B].max()) / k
                    todas.append(d)
                    area.append((A ^ B).sum() / A.sum())
                    pior = max(pior, (d, f"{acao} {q}, {az} graus"))
                    f = (fb[J] & B & A & fa[I]).sum() / k ** 2
                    forro = max(forro, (f, f"{acao} {q}, {az} graus"))
        h = [np.ptp(o.m.X[np.unique(o.F)][:, 2]) * 1000 for o in (a, b)]
        print(f"| `{n}` | {len(b.F)} | {h[0]:.0f} / {h[1]:.0f} | {pior[0]:.1f} ({pior[1]}) | {np.percentile(todas, 95):.1f} | {np.mean(area) * 100:.1f}% | {forro[0]:.1f} ({forro[1]}) | "
              f"{chao[0]:.1f} / {chao[1]:.1f} | {puxa[0]:.2f} / {puxa[1]:.2f} |", flush=True)


def inspecionar():
    """`estudio/inspecionar_glb.py` em cada variante, sozinha num arquivo provisório (ele espera uma malha por arquivo), com o teto de 1700."""
    import shutil
    import tempfile
    import inspecionar_glb as IG
    design = json.loads((AQUI / "design.json").read_text(encoding="utf-8"))
    design["versoes"]["horda"] = {"limite_triangulos": 1700, "atlas_px": LADO}
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "design.json").write_text(json.dumps(design), encoding="utf-8")
        shutil.copy(SAIDA.with_suffix(".fbx"), d / f"{VR.NOME}_horda.fbx")
        for n in MALHAS:
            j, b = N.ler_glb(SAIDA)
            k = next(i for i, m in enumerate(j["meshes"]) if m["name"] == n)
            fora = [i for i, x in enumerate(j["nodes"]) if x.get("mesh", k) != k]
            for x in j["nodes"] + j["scenes"]:
                for c in ("children", "nodes"):
                    if c in x:
                        x[c] = [i for i in x[c] if i not in fora]
            for i in fora:
                j["nodes"][i] = {"name": j["nodes"][i]["name"]}
            N.gravar_glb(d / f"{VR.NOME}_horda.glb", j, b)
            r = IG.inspecionar(d, "horda")
            print(n, {c: r[c] for c in ("triangulos", "altura_m", "rig", "problemas")}, flush=True)


# ==========================================================================
# 10. A folha de comparação
# ==========================================================================
def _foto(arq, az, zoom, corte, am, cy):
    """Um recorte da tela do jogo, com a lente dele; `zoom` só aumenta o número de pixels."""
    import bpy
    from mathutils import Matrix
    s, r = bpy.context.scene, bpy.context.scene.render
    c = bpy.data.objects.get("_jogo") or bpy.data.objects.new("_jogo", bpy.data.cameras.new("_jogo"))
    if c.name not in s.collection.objects:
        s.collection.objects.link(c)
    x, y, d = _eixos(az)
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = np.stack([x, y, d], 1), np.array(CAMERA["mira"]) + d * CAMERA["longe"]
    c.matrix_world = Matrix(M)
    w, h = corte
    c.data.sensor_fit, c.data.angle, c.data.clip_end = "VERTICAL", 2 * math.atan(math.tan(math.radians(CAMERA["lente"] / 2)) * h / CAMERA["linhas"]), 60
    c.data.shift_y = -cy / h
    s.camera, r.engine = c, "CYCLES"
    r.threads_mode, r.threads = "FIXED", 3
    s.cycles.device, s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = "CPU", am, False, 4
    r.resolution_x, r.resolution_y, r.resolution_percentage = round(w * zoom), round(h * zoom), 100
    r.image_settings.file_format = "PNG"
    s.view_settings.view_transform, s.view_settings.look = "Standard", "None"
    r.use_stamp = False
    r.filepath = str(arq)
    bpy.ops.render.render(write_still=True)


def fotos(pasta, qual, casos, corte=(240, 220), am=48, cy=0):
    """{(malha, pose, az, zoom): imagem}, do arquivo `leve` ou `horda`."""
    import bpy
    from PIL import Image
    A = N.A
    nome, A.NOME = A.NOME, VR.NOME + "_variantes" + ("_horda" if qual == "horda" else "")
    try:
        arm = A._abrir_glb(AQUI, "leve" if qual == "leve" else "cheia")
    finally:
        A.NOME = nome
    out = {}
    for caso in casos:
        malha, pose, az, zoom = caso
        _, acao, q = next(p for p in POSES if p[0] == pose)
        for k in MALHAS:
            bpy.data.objects[k].hide_render = k != malha
        A._acao(arm, acao_de(malha, acao))
        bpy.context.scene.frame_set(q)
        A._brilho(0 if pose == "morte" else 1)
        _foto(pathlib.Path(pasta) / "q.png", az, zoom, corte, am, cy)
        out[caso] = Image.open(pathlib.Path(pasta) / "q.png").convert("RGB")
    return out


def fazer_imagem(am=48):
    import tempfile
    from PIL import Image, ImageDraw, ImageFont
    casos = [(m, p, 30, z) for z in (1, 2) for p, _, _ in POSES for m in MALHAS] + [(m, "parado", 205, z) for z in (1, 2) for m in MALHAS]
    with tempfile.TemporaryDirectory() as d:
        im = {q: fotos(d, q, casos, am=am) for q in ("leve", "horda")}
    larg, faixa = 240 * 8, 30
    linhas = [([im[q][m, p, az, 1] for m in MALHAS for q in ("leve", "horda")], f"{t}, tamanho real no jogo (1080 linhas): em cada par, primeiro a leve, depois a horda") for p, az, t in
              (("parado", 30, "Parado"), ("parado", 205, "Parado, costas"), ("ataque", 30, "Ataque"), ("morte", 30, "Morte"))]
    linhas += [([im[q][m, p, az, 2] for m in MALHAS], f"{t}, ampliado 2x: {q.upper()}") for p, az, t in
               (("parado", 30, "Parado"), ("parado", 205, "Parado, costas"), ("ataque", 30, "Ataque"), ("morte", 30, "Morte")) for q in ("leve", "horda")]
    O = Image.new("RGB", (larg, sum(l[0].height + faixa for l, _ in linhas)), (30, 32, 40))
    d, y = ImageDraw.Draw(O), 0
    fonte = ImageFont.load_default(16)
    for l, t in linhas:
        d.text((8, y + 6), t, fill=(240, 236, 215), font=fonte)
        for i, x in enumerate(l):
            O.paste(x, (i * x.width, y + faixa))
        for i, m in enumerate(MALHAS):
            d.text((i * 480 + 8, y + faixa + 4), m, fill=(240, 236, 215), font=fonte)
            d.line([(i * 480, y + faixa), (i * 480, y + faixa + l[0].height)], fill=(30, 32, 40), width=2)
        y += l[0].height + faixa
    O.save(AQUI / "horda.jpg", quality=88, optimize=True)
    print(f"horda.jpg: {O.size}")


if __name__ == "__main__":
    quer = sys.argv[1:] or [""]
    if quer[0] not in ("glb", "fbx", "medir", "inspecionar", "imagem", "tudo"):
        raise SystemExit(__doc__)
    for nome, f in (("glb", fazer_glb), ("fbx", fazer_fbx), ("medir", medir), ("inspecionar", inspecionar), ("imagem", fazer_imagem)):
        if quer[0] in (nome, "tudo"):
            f()
