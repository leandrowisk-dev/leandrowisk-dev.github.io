"""Acerto de panos do Afonso: só a posição de vértices no descanso (triângulos, UV e pesos ficam como o modelo os fez).

- túnica: a barra não tem osso próprio (pesos da bacia e das coxas) e a coxa erguida da corrida e da queda atravessava-a. A calça recolhe-se para o eixo da coxa,
  até 60 mm, onde a túnica a tapa, e o pano da frente sai até 18 mm;
- correia: nas costas ia até 40 mm longe da capa. Cada secção da fita chega-se inteira (a fita não torce) até ficar a uns 5 mm da prega mais alta por baixo;
- remendo (só na leve): o canto de fora ficava 9 mm no ar; desce até à capa.

`python3 acerto_panos.py <trabalho>` refaz `acerto_panos.json` a partir das ações já resolvidas nessa pasta; `animacao.py base` aplica-o (`aplicar`).
Só é preciso repetir se a malha ou a corrida e a queda mudarem."""
import json
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
TABELA = AQUI / "acerto_panos.json"
CASOS = ([("run-loop", q) for q in range(1, 20)] + [("death", q) for q in range(18, 28)] + [("attack", q) for q in (16, 20, 24, 32, 38)]
         + [("walk-loop", q) for q in (1, 5, 10, 15, 20)] + [("hit", 6), ("alert", 13), ("idle-loop", 1)])
CORREIA = {"cheia": dict(lados=7, peso={16: .35, **{i: 1. for i in range(17, 25)}, 25: .4}, preso=16, passos=5),      # vértices por secção; quanto cada secção acompanha; a do ombro mexe até 5 mm
           "leve": dict(lados=4, peso={i: 1. for i in range(6, 10)}, preso=6, passos=9)}


def aplicar(ob, versao):
    if not TABELA.exists():
        return print("   panos (%s): sem acerto_panos.json, malha como veio" % versao)
    t = json.loads(TABELA.read_text())[versao]
    v = ob.data.vertices
    if len(v) != t["vertices"]:
        raise SystemExit("a malha mudou: apague acerto_panos.json, rode `base` e `resolver`, e refaça-o (ver animacao.md, Regerar)")
    for i, *d in t["mm10"]:
        v[i].co = [a + b / 1e4 for a, b in zip(v[i].co, d)]
    print("   panos (%s): %d vértices, até %.0f mm" % (versao, len(t["mm10"]), max(np.linalg.norm(d[1:]) for d in t["mm10"]) / 10))


def _modelo(A, trab, versao):
    m = A.Modelo(trab, versao)
    if (pathlib.Path(trab) / f"{versao}_antes.npz").exists():
        A.malha_de_antes(m, trab)
    return m


class Tunica:
    """Um grau de liberdade por ponto soldado: a calça anda para o eixo da coxa, o pano para fora. Em cada volta, quem está do lado errado, em qualquer dos quadros, anda um pouco."""

    def __init__(s, A, m, trab, casos, pano=.018, calca=.060):
        from scipy.spatial import cKDTree
        suave = A.suave
        s.m, s.casos, s.V0, s.acoes = m, casos, m.V.copy(), {a: A.ler(trab, a) for a, _ in casos}
        coxas = [m.ossos.index("mixamorig:" + k + "UpLeg") for k in ("Left", "Right")]
        s.f, s.c = m.verts("camisa_fralda"), m.verts("calca_E", "calca_D")
        forro, avesso = m.verts("forro"), m.verts("fralda_avesso")
        forro = forro[m.W[forro][:, coxas].sum(1) > .2]
        s.ids = np.concatenate([s.f, avesso, s.c, forro])
        k = {}
        g = s.g = np.array([k.setdefault(tuple(np.round(s.V0[i] * 1e4).astype(int)), len(k)) for i in s.ids])
        n = s.n = len(k)
        s.pano = np.zeros(n, bool)
        s.pano[g[:len(s.f) + len(avesso)]] = True
        P = np.zeros((n, 3))
        P[g] = s.V0[s.ids]
        s.de = np.full(len(m.V), -1)
        s.de[s.ids] = g
        G = s.de[m.tris("camisa_fralda", "fralda_avesso", "calca_E", "calca_D")]
        E = np.unique(np.sort(np.concatenate([G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]), axis=1), axis=0)
        s.E = E[E[:, 0] != E[:, 1]]
        fora = np.zeros(n, bool)
        fora[s.de[s.f]] = fora[s.de[s.c]] = True
        s.soltos = []                                                            # avesso e forro acompanham a face de fora mais próxima
        for x in (True, False):
            a, b = np.nonzero(fora & (s.pano == x))[0], np.nonzero(~fora & (s.pano == x))[0]
            if len(b):
                d, j = cKDTree(P[a]).query(P[b], 3)
                w = 1 / np.maximum(d, 1e-4)
                s.soltos.append((b, a[j], w / w.sum(1, keepdims=True)))
        s.Fc, s.Ff = m.tris("calca_E", "calca_D"), m.tris("camisa_fralda")
        dc = np.c_[np.sign(P[:, 0]) * .095 - P[:, 0], .012 - P[:, 1], 0 * P[:, 2]]
        dp = np.c_[P[:, 0] * .35, np.minimum(P[:, 1], 0) - .02, 0 * P[:, 2]]
        d = np.where(s.pano[:, None], dp, dc)
        r = np.linalg.norm(d, axis=1)
        s.u, s.a = d / np.maximum(r, 1e-6)[:, None], np.zeros(n)
        s.lim = np.where(s.pano, pano * (1 - suave(.86, .92, P[:, 2])) * (1 - suave(.0, .05, P[:, 1])), np.minimum(calca * suave(.58, .68, P[:, 2]), np.maximum(r - .022, 0)))

    def poe(s):
        X = s.V0.copy()
        X[s.ids] += (s.u * s.a[:, None])[s.g]
        s.m.V = X

    def volta(s, folga=.007, passo=.6, parte=.3, liso=.5):
        from mathutils.bvhtree import BVHTree
        m, N = s.m, np.zeros(s.n)
        s.poe()
        for a, q in s.casos:
            M = s.acoes[a]
            P, R = m.pele(M, q - 1), np.stack([M[o][q - 1][:3, :3] for o in m.ossos])
            bc, bf = BVHTree.FromPolygons(P.tolist(), s.Fc.tolist()), BVHTree.FromPolygons(P.tolist(), s.Ff.tolist())

            def anda(i, v):
                k = s.de[i]
                w, t = np.einsum("j,jkl,l->k", m.W[i], R, s.u[k]), np.linalg.norm(v)
                c = w @ v / max(t, 1e-9)
                if c > .3:
                    N[k] = max(N[k], t * c)
            for ids, b, F, x, sinal in ((s.f, bc, s.Fc, parte, 1), (s.c, bf, s.Ff, 1 - parte, -1)):
                for i in ids:
                    if sinal < 0 and s.lim[s.de[i]] < .001:
                        continue
                    p, n, j, d = b.find_nearest(P[i].tolist(), .08)
                    if p is None:
                        continue
                    n = np.array(n)
                    fura = -sinal * ((P[i] - np.array(p)) @ n)                    # > 0: do lado errado
                    e = folga + d * np.sign(fura)
                    if e > 0 and abs(fura) > (.6 if sinal > 0 else .8) * d and (sinal > 0 or fura > 0):
                        anda(i, sinal * n * e * x)
                        for w in F[j]:
                            anda(w, -sinal * n * e * (1 - x))
        a, soma, c = s.a + passo * N, np.zeros(s.n), np.zeros(s.n)
        for x, y in ((0, 1), (1, 0)):
            np.add.at(soma, s.E[:, x], a[s.E[:, y]])
            np.add.at(c, s.E[:, x], 1)
        k = c > 0
        a[k] = a[k] * (1 - liso) + liso * soma[k] / c[k]
        for b, j, w in s.soltos:
            a[b] = (a[j] * w).sum(1)
        s.a = np.clip(a, 0, s.lim)
        s.poe()


def correia(m, lados, peso, preso, passos, alvo=4.5):
    """-> (vértices, deslocamento em m) da correia e do seu forro."""
    from mathutils.bvhtree import BVHTree
    from scipy.spatial import cKDTree
    ids = np.sort(m.verts("correia"))
    X = m.V[ids].reshape(-1, lados, 3).copy()
    n, pp = len(X), np.array([peso.get(i, 0.) for i in range(len(X))])
    b = BVHTree.FromPolygons(m.V.tolist(), m.tris("capa", "camisa_corpo", "manga_D", "manga_E", "capuz").tolist())
    D, N = np.zeros((n, 3)), None
    for _ in range(31):
        d, nn = np.full(n, 9.), np.zeros((n, 3))
        for i in range(n - 1):
            for f in np.linspace(0, 1, passos):
                for j in range(lados):
                    p = (X[i, j] + D[i]) * (1 - f) + (X[i + 1, j] + D[i + 1]) * f
                    q, v, _, h = b.find_nearest(p.tolist())
                    h = -h if (p - np.array(q)) @ np.array(v) < -.7 * h and h < .02 else h
                    for a, w in ((i, 1 - f), (i + 1, f)):
                        if w > .24:
                            d[a] = min(d[a], h)
                        if w > .7:
                            nn[a] += v
        if N is None:                                                            # a direção é a do pano por baixo, no descanso; só a distância se refaz
            N = nn / np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]
            continue
        D -= .35 * np.clip((d * 1000 - alvo) * pp, -8, 50)[:, None] * N / 1000
        D[preso] = np.clip(D[preso], -.005, .005)
    T = np.repeat(D, lados, 0)
    forro = np.setdiff1d(m.verts("forro"), ids)
    outras = [p for p in m.peca if p not in ("forro", "correia") and "avesso" not in p]
    d0, _ = cKDTree(m.V[m.verts(*outras)]).query(m.V[forro])
    d1, j = cKDTree(X.reshape(-1, 3)).query(m.V[forro])
    k = (d1 < .012) & (d1 < d0)
    return np.r_[ids, forro[k]], np.r_[T, T[j[k]]]


def remendo(m, folga=.0025):
    """-> (vértices, deslocamento) do remendo da leve: quatro cantos e dois meios num pano de pregas, com um canto 9 mm no ar. Cada ponta desce inteira (a grossura fica) até `folga` da capa."""
    from mathutils.bvhtree import BVHTree
    ids = m.verts("remendo")
    b = BVHTree.FromPolygons(m.V.tolist(), m.tris("capa").tolist())
    X, D = m.V[ids], np.zeros((len(ids), 3))
    perto = [b.find_nearest(p.tolist()) for p in X]
    d, para = np.array([q[3] for q in perto]), np.array([np.array(q[0]) for q in perto]) - X
    for i in range(len(ids)):
        k = np.nonzero(np.linalg.norm(X - X[i], axis=1) < .025)[0]
        j = k[d[k].argmin()]
        D[i] = para[j] / max(d[j], 1e-9) * max(d[j] - folga, 0)
    return ids, D


def fazer(trab):
    from animacao import A
    out = {}
    for versao in ("cheia", "leve"):
        m = _modelo(A, trab, versao)
        ids, D = correia(m, **CORREIA[versao])
        X = np.zeros_like(m.V)
        X[ids] = D
        if versao == "leve":
            ids, D = remendo(m)
            X[ids] = D
        t = Tunica(A, m, trab, CASOS)
        for _ in range(18):
            t.volta()
        X[t.ids] += (t.u * t.a[:, None])[t.g]
        k = np.nonzero(np.linalg.norm(X, axis=1) > 5e-5)[0]
        out[versao] = dict(vertices=len(m.V), mm10=[[int(i), *(int(x) for x in np.round(X[i] * 1e4))] for i in k])
        print(f"{versao}: {len(k)} vértices, até {1000 * np.linalg.norm(X, axis=1).max():.0f} mm", flush=True)
    TABELA.write_text(json.dumps(out, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    fazer(sys.argv[1])
