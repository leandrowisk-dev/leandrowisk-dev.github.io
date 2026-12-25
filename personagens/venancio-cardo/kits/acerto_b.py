"""Acerto das folhas que uma ação rara fura, no .glb já pronto: mexe só no lugar e nos pesos dos pontos. UV, normais,
imagens, ossos e ações ficam iguais byte a byte (e os índices, menos cerca de cem faces do corpo que só se viam a furar e que encolhem
para um ponto), e por isso as imagens dos níveis continuam a servir.

    python3 kits/acerto_b.py --encaixes pernas,pes,peito [--saida <pasta>]  # depois de familia_b.py e leve_b.py; cheia e leve
    python3 kits/acerto_b.py --encaixes corpo                          # só se o corpo.glb for refeito: o pano que furava a mozeta

Como: em cada quadro procura, visto do jogo (52 graus, 8 lados), o que devia estar tapado e se vê. Afastar a folha
não resolve: onde a saia se dobra, a normal vira e o que está mais longe entra mais fundo. Em vez disso, cada ponto procura os pesos (até 4
ossos) e o lugar que o mantêm uns milímetros por cima do pano em todas as poses.
"""
from __future__ import annotations

import argparse
import pathlib
import tempfile

import bpy  # noqa: F401  (traz o mathutils)
import numpy as np
from mathutils import Vector
from scipy.optimize import minimize, nnls
from scipy.spatial import cKDTree

import familia_b as FB
import glb_b as G
import leve as L
import leve_malha as M
import miudos_b as MI

QPS = 30


def ler(caminho):
    m = M.Glb(caminho).malha()
    m.W = m.W / m.W.sum(1, keepdims=True)
    return m


def lados(n=8, alto=52.0):
    e = np.radians(alto)
    return [np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]) for a in np.arange(n) * 2 * np.pi / n]


def corpo_com_nomes(pasta):
    """O corpo da pasta (cheia ou leve) com a peça de cada face em `g` e o avesso em `av`."""
    gc = M.Glb(L.CHEIA / "corpo.glb")
    c = gc.malha()
    L.grupos_do_corpo(gc, c)
    c.av = np.isin(c.mat, [i for i, x in enumerate(gc.j["materials"]) if "avesso" in x["name"]])
    if pathlib.Path(pasta).resolve() != L.CHEIA.resolve():
        m = ler(pathlib.Path(pasta) / "corpo.glb")
        d, i = cKDTree(c.V[c.F].mean(1)).query(m.V[m.F].mean(1), k=6)
        q = i[np.arange(len(i)), np.argmin(d + (1 - (c.normais()[i] * m.normais()[:, None]).sum(2)) * .01, 1)]
        m.g, m.av = c.g[q], c.av[q]
        return m
    c.W = c.W / c.W.sum(1, keepdims=True)
    return c


def amostra(m, faces, passo):
    f = np.flatnonzero(faces)
    a, r = m.areas()[f], np.random.default_rng(0)
    n = max(int(a.sum() / passo ** 2), 1)
    k, u = r.choice(len(f), n, p=a / a.sum()), r.random((n, 2))
    x = u.sum(1) > 1
    u[x] = 1 - u[x]
    return f[k], np.c_[1 - u.sum(1), u]


def cortes(baixo, zona, cima, B, passo, n=8, altos=(52.0,)):
    """Pontos de `baixo[zona]` que se veem apesar de `cima`: [(ponto, normal na pose)] e a área por lado, cm2."""
    k, w = amostra(baixo, zona, passo)
    P, Q = baixo.posar(B), cima.posar(B)
    arv = M.bvh(np.vstack([P, Q]), np.vstack([baixo.F, cima.F + len(P)]))
    T = P[baixo.F[k]]
    X, nn = np.einsum("nk,nkc->nc", w, T), M.unit(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]))
    r, area = [], []
    for d in (d for alto in altos for d in lados(n, alto)):
        c, s = nn @ d, 0.0
        for i in np.flatnonzero(c > 0):
            h = arv.ray_cast(Vector(X[i] + d * 2), Vector(-d), 2.001)
            if h[2] is not None and abs(2 - h[3]) < 3e-4 and h[2] < len(baixo.F):
                s += c[i] * passo ** 2 * 1e4
                r.append(i)
        area.append(s)
    r = np.unique(np.array(r, int))
    return list(zip(X[r], nn[r])), np.array(area)


class Folha:
    """Uma folha presa a um pano do corpo: por ponto soldado, o lugar em T-pose (`P`), os pesos (`W`) e o pé dele no pano."""

    def __init__(s, m, faces, pano, Bs, vira=()):
        s.m, s.V0, s.W0, s.G = m, m.V.copy(), m.W.copy(), m.solda()
        s.ids, i = np.unique(s.G[m.F[faces]], return_inverse=True)
        s.F = i.reshape(-1, 3)
        k = np.array([np.flatnonzero(s.G == k)[0] for k in s.ids])
        s.P0, s.Wp0 = s.V0[k], s.W0[k]
        s.P, s.W = s.P0.copy(), s.Wp0.copy()
        g = pano.solda()
        n, arv = _normais(pano, g, pano.V), M.bvh(pano.V, pano.F)
        r = [arv.find_nearest(Vector(p)) for p in s.P0]
        T, q = pano.F[[x[2] for x in r]], np.array([tuple(x[0]) for x in r])
        b = np.stack([M.baricentro(x, *pano.V[t]) for x, t in zip(q, T)])
        s.h = ((s.P0 - q) * M.unit(np.einsum("nk,nkc->nc", b, n[g[T]]))).sum(1)
        X, N = [], []
        for *_, B in Bs:
            V = pano.posar(B)
            X.append(np.einsum("nk,nkc->nc", b, V[T]))
            N.append(M.unit(np.einsum("nk,nkc->nc", b, _normais(pano, g, V)[g[T]])))
        s.X, s.N, s.B = np.array(X), np.array(N), np.array([B[:, :3] for *_, B in Bs])
        s.quer = np.clip(s.h, .0035, .006)                                   # altura pedida na pose
        fora = np.flatnonzero(s.h > .001)                                    # o rebordo de dentro vai com o ponto de fora mais perto
        s.vira = np.array([(a, t) in vira for a, t, _ in Bs])               # poses em que a saia se vira do avesso
        s.peso = np.repeat(np.array([[1.0 if a == "death" else 4.0] for a, *_ in Bs]), len(s.ids), 1)        # o que se joga pesa mais que a queda
        s.par = np.arange(len(s.ids))
        d = np.flatnonzero(s.h <= .001)
        if len(d):
            s.par[d] = fora[cKDTree(s.P0[fora]).query(s.P0[d])[1]]

    def folga(s):
        """Altura (m) de cada ponto por cima do pano, por pose."""
        Y = np.einsum("nj,pjab,nb->pna", s.W, s.B, np.c_[s.P, np.ones(len(s.P))], optimize=True)
        return ((Y - s.X) * s.N).sum(2)

    def assentar(s, sempre=(), menos=.0005, voltas=10, lado=.2):
        """Nos pontos que mergulham no pano, procura pesos (até 4 ossos) e lugar que os ponham `quer` acima dele em todas as poses."""
        ruim = np.union1d(np.flatnonzero((s.folga().min(0) < menos) & (s.h > .001)), sempre).astype(int)
        perto = cKDTree(s.P0)
        for i in ruim:
            J = np.flatnonzero(s.Wp0[perto.query_ball_point(s.P0[i], .10)].max(0) > .02)
            l = np.where(s.vira, .02, lado)[:, None, None] if s.P0[i, 2] > .05 else np.full((len(s.B), 1, 1), .8)        # a bainha não sobe
            Q0 = np.einsum("pa,pb->pab", s.N[:, i], s.N[:, i]) * (1 - l) + np.eye(3) * l          # para o lado pode fugir mais
            v, melhor = s.P0[i], (9e9,)
            f, alto = np.sqrt(s.peso[:, i]), np.full(len(s.B), s.quer[i])
            for _ in range(voltas):                                          # as poses que falham pesam mais na volta seguinte
                Q, Y = Q0 * f[:, None, None], s.X[:, i] + s.N[:, i] * alto[:, None]
                y = np.einsum("pab,pb->pa", Q, Y).ravel()

                def pesos(J):
                    C = np.einsum("pab,pjbc,c->paj", Q, s.B[:, J], np.r_[v, 1], optimize=True).reshape(-1, len(J))
                    return nnls(np.vstack([C, np.full((1, len(J)), 50.), np.eye(len(J)) * .03]), np.r_[y, 50., s.Wp0[i, J] * .03])[0]
                J4 = J[np.argsort(-pesos(J))[:4]]
                w = np.zeros(s.W.shape[1])
                w[J4] = pesos(J4)
                w /= w.sum()
                R = np.einsum("j,pjab->pab", w, s.B)
                C = np.einsum("pab,pbc->pac", Q, R[:, :, :3]).reshape(-1, 3)
                z = np.einsum("pab,pb->pa", Q, Y - R[:, :, 3]).ravel()
                v = np.linalg.lstsq(np.vstack([C, np.eye(3) * 1.5]), np.r_[z, s.P0[i] * 1.5], rcond=None)[0]
                D = np.einsum("pab,b->pa", R, np.r_[v, 1]) - s.X[:, i]
                g = (D * s.N[:, i]).sum(1)
                nota = (np.maximum(.0025 - g, 0) * s.peso[:, i]).sum() + .02 * np.maximum(np.linalg.norm(D[~s.vira], axis=1) - .012, 0).sum()
                if nota < melhor[0]:
                    melhor = nota, v, w
                f = np.where(g < .0025, np.minimum(f * 1.7, 16), f)
                alto = np.clip(g, s.quer[i], .012)
            _, v, w = melhor
            s.P[i], s.W[i] = v, w
        d = np.flatnonzero(s.par != np.arange(len(s.par)))
        s.P[d], s.W[d] = s.P0[d] + (s.P - s.P0)[s.par[d]], np.where((s.W[s.par[d]] != s.Wp0[s.par[d]]).any(1)[:, None], s.W[s.par[d]], s.Wp0[d])
        return len(ruim)

    def malha(s, blocos=()):
        """A peça com a folha no lugar novo; cada bloco (selo) segue inteiro o pedaço de folha em que assenta."""
        V, W, de = s.V0.copy(), s.W0.copy(), np.full(s.G.max() + 1, -1)
        de[s.ids] = np.arange(len(s.ids))
        k = de[s.G]
        V[k >= 0], W[k >= 0] = s.P[k[k >= 0]], s.W[k[k >= 0]]
        cand = np.flatnonzero(s.h > .001)
        arv = cKDTree(s.P0[cand])
        for b in blocos:
            q = cand[arv.query(s.V0[b].mean(0), k=3)[1]]
            if (s.W[q] != s.Wp0[q]).any():
                V[b] += (s.P - s.P0)[q].mean(0)
                w = s.W[q].mean(0)
                w[np.argsort(-w)[4:]] = 0
                W[b] = w / w.sum()
        s.m.V, s.m.W = V, W
        return s.m


def _normais(m, g, V):
    q = np.cross(V[m.F[:, 1]] - V[m.F[:, 0]], V[m.F[:, 2]] - V[m.F[:, 0]])
    N = np.zeros((g.max() + 1, 3))
    for k in range(3):
        np.add.at(N, g[m.F[:, k]], q)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def gravar(origem, destino, m):
    """Troca POSITION, JOINTS_0 e WEIGHTS_0 no .glb, e encolhe as faces de `m.encolhe`; o resto dos blocos vai igual."""
    j, dados = G.abrir(origem)
    dados, i, f0, some = bytearray(dados), 0, 0, getattr(m, "encolhe", ())

    def por(a, x):
        v = j["bufferViews"][a["bufferView"]]
        o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        assert x.nbytes == v["byteLength"] or "byteOffset" in a or x.nbytes < v["byteLength"]
        dados[o:o + x.nbytes] = x.tobytes()
    for p in j["meshes"][0]["primitives"]:
        A = {k: j["accessors"][x] for k, x in p["attributes"].items()}
        n = A["POSITION"]["count"]
        V, W = m.V[i:i + n], m.W[i:i + n]
        x = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1).astype("<f4")          # Z para cima -> Y para cima
        por(A["POSITION"], x)
        A["POSITION"]["min"], A["POSITION"]["max"] = x.min(0).tolist(), x.max(0).tolist()
        J = np.argsort(-W, 1, kind="stable")[:, :4]
        w = np.take_along_axis(W, J, 1)
        w = w / w.sum(1, keepdims=True)
        J = np.where(w > 0, J, 0)
        if A["WEIGHTS_0"]["componentType"] == 5123:
            q = np.round(w * 65535).astype(int)
            q[:, 0] += 65535 - q.sum(1)
            w = q.astype("<u2")
        por(A["WEIGHTS_0"], w.astype("<f4") if w.dtype.kind == "f" else w)
        por(A["JOINTS_0"], J.astype("u1"))
        i += n
        a = j["accessors"][p["indices"]]
        q = [k - f0 for k in some if f0 <= k < f0 + a["count"] // 3]
        if q:
            v = j["bufferViews"][a["bufferView"]]
            tipo = {5121: "u1", 5123: "<u2", 5125: "<u4"}[a["componentType"]]
            o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
            x = np.frombuffer(bytes(dados[o:o + a["count"] * np.dtype(tipo).itemsize]), tipo).reshape(-1, 3).copy()
            x[q] = x[q][:, :1]
            dados[o:o + x.nbytes] = x.tobytes()
        f0 += a["count"] // 3
    assert i == len(m.V)
    G.gravar(destino, j, bytes(dados))


# ==========================================================================
# Poses
# ==========================================================================
def acoes():
    """{nome: função(t)} com as 26 ações: as do corpo.glb e as de acoes/."""
    L.novas("aprovadas", 9)                                                  # deixa em TRAB o corpo com todas
    g = M.Glb(L.TRAB / "corpo_com_acoes.glb")
    return g, {a["name"]: g.duracao(a["name"]) for a in g.j["animations"]}


def poses(perto, passo=.3):
    """[(nome, quadro, matrizes)]: `perto` = {ação: quadros} em detalhe, o resto de `passo` em `passo` segundos."""
    g, d = acoes()
    r = [("descanso", 0, g.matrizes())]
    for a, t in d.items():
        q = perto.get(a, np.arange(0, t * QPS, passo * QPS).astype(int))
        r += [(a, int(f), g.matrizes(a, f / QPS)) for f in q]
    return r


# ==========================================================================
# Barra: a saia dobra-se na queda e a faixa ia por dentro dela
# ==========================================================================
def zona_da_barra(c, fundo=6.0, baixo=.018):
    """Faces da saia, do lado de fora, que a Barra cobre."""
    d = (FB.topo_da_barra(c.V) - c.V[:, 2]) * 1000
    return (c.g == L.NOMES.index("saia")) & ~c.av & (d[c.F] > fundo).all(1) & (c.V[c.F][..., 2].max(1) > baixo)


def barra(pasta, saida, voltas=12, passo=.008):
    c, m = corpo_com_nomes(pasta), ler(pathlib.Path(pasta) / "pernas_t1b.glb")
    il = m.ilhas()
    q = np.bincount(il, m.areas()).argmax()
    selos = [np.unique(m.F[il == k]) for k in range(il.max() + 1) if k != q]
    pano = c.faces((c.g == L.NOMES.index("saia")) & ~c.av)
    Bs = poses({"death": sorted({*range(30, 90), *range(90, 118, 6)}), "dash": range(0, 24, 3)}, .2)
    jogo = np.array([a != "death" for a, *_ in Bs])
    f = Folha(m, il == q, pano, Bs, [("death", x) for x in range(73, 78)])
    zona, sempre = zona_da_barra(c, baixo=.05), np.zeros(0, int)
    melhor = (9e9,)
    for v in range(voltas):
        mau, S = [], np.zeros(f.peso.shape, bool)
        for p, (a, t, B) in enumerate(Bs):
            r, area = cortes(c, zona, f.malha(selos), B, passo)
            mau.append((round(float(area.max()), 1), a, t))
            if r and area.max() > 2.5:                                       # os pontos da folha mais perto de cada corte pesam mais nesta pose
                Y = np.einsum("nj,jab,nb->na", f.W, B[:, :3], np.c_[f.P, np.ones(len(f.P))])
                k = cKDTree(Y).query(np.array([x for x, _ in r]), k=3, distance_upper_bound=.03)[1]
                S[p, np.unique(k[k < len(f.P)])] = True
        nota = sum(max(x - 3, 0) * (1 if a == "death" else 12) for x, a, _ in mau)
        print(f"[acerto] barra {pathlib.Path(pasta).name} volta {v}: nota {nota:.0f}, piores {sorted(mau)[::-1][:7]}", flush=True)
        if nota < melhor[0]:
            melhor = nota, f.P.copy(), f.W.copy()
        if v < voltas - 1:
            if v:
                f.peso[S] *= 1.8                                             # a queda não pode estragar o que se joga: aí o peso tem teto
                f.peso[S & jogo[:, None]] *= 1.7
                f.peso[~jogo] = np.minimum(f.peso[~jogo], 8)
                sempre = np.union1d(sempre, np.flatnonzero(S.any(0) & (f.h > .001)))
            n = f.assentar(sempre)
            d, g = np.linalg.norm(f.P - f.P0, axis=1) * 1000, f.folga()[:, f.h > .001]
            print(f"[acerto]   {n} de {len(f.P)} pontos; deslocamento 95% {np.percentile(d, 95):.1f}, maior {d.max():.1f} mm; abaixo do pano {(g < 0).mean():.2%}", flush=True)
    _, f.P, f.W = melhor
    gravar(pathlib.Path(pasta) / "pernas_t1b.glb", pathlib.Path(saida) / "pernas_t1b.glb", f.malha(selos))


# ==========================================================================
# Cilício: com o braço direito atirado para a frente, a mozeta saía pela pele nas costas do ombro
# ==========================================================================
OMBRO = {"attack_3": range(0, 27, 2), "attack_2": range(3, 21, 2), "pit": range(3, 36, 3), "shovel_smash": range(9, 27, 2), "order": range(6, 27, 3), "breath": range(15, 28, 3),
         "attack_blade": range(9, 21, 3), "shroud": range(12, 24, 3), "summon": range(33, 46, 3), "turn_l": range(6, 21, 3), "death": sorted({*range(0, 9, 2), *range(42, 66, 3), 90}),
         "burst": range(3, 27, 5), "scythe_spin": range(2, 32, 3), "run-loop": range(0, 20, 4), "dash": range(3, 24, 3), "attack_1": range(0, 24, 3), "snuff": range(6, 13, 3)}


FURAVA = ("attack_3", "attack_2", "pit", "shovel_smash", "order", "death")


def zona_da_gola(c, gola, perto=.04):
    """Faces da folha de fora da mozeta que a pele tapa inteiras em T-pose."""
    arv, N, z = M.bvh(gola.V, gola.F), c.normais(), mozeta(c)[0]
    for i in np.flatnonzero(z):
        V = c.V[c.F[i]]
        z[i] = all(arv.ray_cast(Vector(x - N[i] * .004), Vector(N[i]), perto)[2] is not None for x in (*V, V.mean(0)))
    return z


def _em_conjunto(f, mexe, marg, igual=.01, liso=.1, voltas=250):
    """Lugar e pesos (os ossos que já tem, até 4) dos pontos `mexe`, resolvidos todos ao mesmo tempo. Em mm, soma dos quadrados de: o que falta
    para `marg` (poses, pontos) por cima do pano; o que se afasta do lugar antigo onde já estava bem; e a diferença de desvio entre vizinhos."""
    i = np.flatnonzero(mexe)
    n, onde = len(i), np.full(len(f.P0), -1)
    onde[i] = np.arange(n)
    comum = np.argsort(-f.Wp0[i].mean(0))[:4]
    J = np.array([list(dict.fromkeys([*[k for k in np.argsort(-w)[:4] if w[k] > .004], *comum]))[:4] for w in f.W[i]])          # parte de onde a folha está
    B = f.B[:, J] * np.r_[1, 1, 1, 1000.0]                                   # (poses, pontos, ossos, 3, 4)
    e = np.unique(np.sort(np.vstack([f.F[:, q] for q in ([0, 1], [1, 2], [2, 0])]), 1), axis=0)
    e = e[(onde[e] >= 0).any(1) & (f.h[e] > .001).all(1)]
    a, b = onde[e].T
    da, db = np.maximum(a, 0), np.maximum(b, 0)
    X, N, m, p0 = f.X[:, i] * 1000, f.N[:, i], marg[:, i] * 1000, f.P0[i] * 1000
    w0, q0 = np.take_along_axis(f.W[i], J, 1), (f.P[i] - f.P0[i]) * 1000
    Y0 = np.einsum("nj,pjab,nb->pna", f.Wp0[i], f.B, np.c_[f.P0[i], np.ones(n)], optimize=True) * 1000
    bem = (((Y0 - X) * N).sum(2) > np.minimum(m, 3.0))[..., None] * igual
    peso, npo = f.peso[:, i], len(X)

    def conta(z):
        p, w = z[:3 * n].reshape(n, 3) + p0, np.maximum(z[3 * n:].reshape(n, 4), 0)
        s = w.sum(1, keepdims=True)
        u = w / s
        T = np.einsum("pnjab,nb->pnja", B, np.c_[p, np.ones(n)], optimize=True)
        D = np.einsum("nj,pnja->pna", u, T) - Y0
        g = np.maximum(m - ((D + Y0 - X) * N).sum(2), 0)
        G = -2 * (g * peso)[..., None] * N + 2 * bem * D
        dif = D[:, da] * (a >= 0)[:, None] - D[:, db] * (b >= 0)[:, None]
        E = (g * g * peso).sum() + (bem * D * D).sum() + liso * (dif * dif).sum()
        q = 2 * liso * dif
        for lado_, sinal in ((a, 1), (b, -1)):
            k = lado_ >= 0
            np.add.at(G.transpose(1, 0, 2), lado_[k], sinal * q[:, k].transpose(1, 0, 2))
        gp = np.einsum("pna,nj,pnjac->nc", G, u, B[..., :3], optimize=True)
        gu = np.einsum("pna,pnja->nj", G, T, optimize=True)
        gw = (gu - (gu * u).sum(1, keepdims=True)) / s
        r = .02 * npo                                                        # puxa um nada para os números de origem
        return (E + r * (((p - p0) ** 2).sum() * .02 + ((u - w0) ** 2).sum() * 20),
                np.r_[(gp + r * .04 * (p - p0)).ravel(), (gw + r * 40 * ((u - w0) - ((u - w0) * u).sum(1, keepdims=True)) / s).ravel()])
    z = minimize(conta, np.r_[q0.ravel(), np.maximum(w0, .002).ravel()], jac=True, method="L-BFGS-B",
                 bounds=[(-40, 40)] * (3 * n) + [(0, 1)] * (4 * n), options=dict(maxiter=voltas, maxfun=voltas * 2)).x
    w = z[3 * n:].reshape(n, 4)
    f.P[i], f.W[i] = (z[:3 * n].reshape(n, 3) + p0) / 1000, 0
    f.W[i[:, None], J] = w / w.sum(1, keepdims=True)
    d = np.flatnonzero(f.par != np.arange(len(f.par)))
    d = d[mexe[f.par[d]]]                                                    # o avesso vai com o ponto de fora
    f.P[d], f.W[d] = f.P0[d] + (f.P - f.P0)[f.par[d]], f.W[f.par[d]]


def peito(pasta, saida, passo=.008):
    """A folha da pele no ombro direito segue o pano. Primeiro ponto a ponto (fecha quase tudo, mas deixa bicos), depois em conjunto, que alisa."""
    c, m = corpo_com_nomes(pasta), ler(pathlib.Path(pasta) / "peito_t1b.glb")
    il = m.ilhas()
    q = np.bincount(il, m.areas()).argmax()
    gola = m.faces(il == q)
    arv, selos = M.bvh(gola.V, gola.F), []
    for k in set(range(il.max() + 1)) - {q}:                                 # os tufos da franja, cosidos à beira, vão atrás dela; ossos, cordas e nós não se mexem
        b = np.unique(m.F[il == k])
        d = [arv.find_nearest(Vector(x))[3] for x in m.V[b]]
        if min(d) < .004 and max(d) < .04 and np.ptp(m.V[b], axis=0).max() < .037:
            selos.append(b)
    zona, Bs = zona_da_gola(c, gola), poses(OMBRO, .3)
    f = Folha(m, il == q, c.faces(mozeta(c)[0]), Bs)

    def medir(quando):                                                       # a câmera do jogo é a 42 graus; com a perspectiva vê-o entre uns 26 e 58
        r = {}
        for a, t, B in Bs:
            r[a] = max(r.get(a, 0), round(float(cortes(c, zona, f.malha(selos), B, passo, altos=(30.0, 42.0, 55.0))[1].max()), 1))
        print(f"[acerto] Cilício {pathlib.Path(pasta).name} {quando}, cm² de pano pela pele: {dict(sorted(r.items(), key=lambda x: -x[1]))}", flush=True)
    medir("antes")
    mexe = (f.h > .001) & (f.P0[:, 0] < -.10) & (f.P0[:, 2] < 1.49)          # só o ombro direito: no pescoço e do outro lado não há quase nada a acertar
    f.quer = np.clip(f.h, .0035, .009)
    f.peso[:] = np.array([[1.0 if a == "death" else 3.0] for a, *_ in Bs])
    f.assentar()
    fica = ~mexe[f.par]
    f.P[fica], f.W[fica] = f.P0[fica], f.Wp0[fica]
    f.peso[:] = np.array([[3.0 if a in FURAVA else 2.0] for a, *_ in Bs])
    _em_conjunto(f, mexe, np.full((len(Bs), len(f.P0)), .006))
    medir("depois")
    gravar(pathlib.Path(pasta) / "peito_t1b.glb", pathlib.Path(saida) / "peito_t1b.glb", f.malha(selos))


# ==========================================================================
# Sandálias: na queda o calcanhar da sola saía pelo pano de trás
# ==========================================================================
def pes(pasta, saida, rente=0.0, atras=-.06, sobe=.07):
    """A sola passa 14 mm da bota a toda a volta. Do meio do pé para trás recolhe-se até `rente` mm dela, e a beira de
    baixo do calcanhar fica boleada, como sola gasta. A frente e o UV não mexem."""
    m, bota = ler(pathlib.Path(pasta) / "pes_t1b.glb"), ler(pathlib.Path(pasta) / "pes_t1.glb")
    il, V = m.ilhas(), m.V.copy()
    for lado in (1, -1):
        P = [np.unique(m.F[il == k]) for k in range(il.max() + 1)]
        v = max((p for p in P if (m.V[p, 0] * lado > 0).all()), key=lambda p: np.ptp(m.V[p, 1]))
        b = bota.V[(bota.V[:, 0] * lado > 0) & (bota.V[:, 2] < .030)][:, :2]
        c, cerca = b.mean(0), MI._contorno(b, rente)
        for i in v:
            t = np.clip((V[i, 1] - atras) / sobe, 0, 1)
            x = m.V[i, :2]
            dentro = np.interp(V[i, 2] * 1000, (.6, 3.2, 9), (8, 5, 0)) / 1000
            n = np.roll(cerca, -1, 0) - cerca
            n = M.unit(np.stack([n[:, 1], -n[:, 0]], 1))
            n = n if ((c - cerca[0]) @ n[0]) < 0 else -n
            for _ in range(3):                                               # fora da cerca: volta pela normal do lado mais furado
                d = ((x - cerca) * n).sum(1) + dentro
                k = d.argmax()
                if d[k] <= 0:
                    break
                x = x - n[k] * d[k]
            V[i, 2] += t * t * .004 * np.interp(m.V[i, 2] * 1000, (3, 9), (1, 0))
            V[i, :2] = m.V[i, :2] * (1 - t * t * (3 - 2 * t)) + x * t * t * (3 - 2 * t)
    d = np.linalg.norm(V - m.V, axis=1) * 1000
    m.V = V
    gravar(pathlib.Path(pasta) / "pes_t1b.glb", pathlib.Path(saida) / "pes_t1b.glb", m)
    print(f"[acerto] sandálias {pathlib.Path(pasta).name}: sola recolhida atrás, até {d.max():.1f} mm", flush=True)


# ==========================================================================
# Corpo: a roupa de baixo furava a mozeta no ombro direito e na nuca
# ==========================================================================
SOB = ("manga", "manga_dir", "escapulario", "tunica")
VIGIA = {"attack_3": range(0, 5), "burst": range(12, 25, 3), "death": sorted({*range(0, 116, 6), *range(43, 63, 2)})}

JOGO = {"run-loop": range(0, 20, 2), "walk-loop": range(0, 31, 5), "dash": range(3, 16, 3), "hit": range(4, 12, 3), "attack_1": range(0, 20, 6),
        "attack_2": range(0, 20, 6), "attack_3": range(0, 20, 5)}


def mozeta(c):
    """(faces da folha de fora do capuz, distância em m de cada ponto à bainha dela)."""
    f = (c.g == L.NOMES.index("capuz")) & ~c.av
    s = c.faces(f)
    g = s.solda()
    e, n = np.unique(np.sort(np.vstack([g[s.F][:, q] for q in ([0, 1], [1, 2], [2, 0])]), 1), axis=0, return_counts=True)
    b = np.isin(g, e[n == 1]) & (s.V[:, 2] < 1.45)
    return f, cKDTree(s.V[b]).query(c.V)[0]


def furos(c, B, passo, perto=.02, bainha=.006):
    """O que sai pela frente da mozeta, a menos de 20 mm dela e a mais de 6 da bainha: ({face: quanto recuar, vetor em m}, cm2 no pior lado)."""
    f, orla = c.moz
    k, w = amostra(c, f & (orla[c.F].mean(1) > bainha), passo)
    P = c.posar(B)
    arv, T, r, area = M.bvh(P, c.F), P[c.F[k]], {}, []
    X, nn = np.einsum("nk,nkc->nc", w, T), M.unit(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]))
    for d in lados():
        p, s = nn @ d, 0.0
        for i in np.flatnonzero(p > .05):
            h = arv.ray_cast(Vector(X[i] + d * 2), Vector(-d), 2.0005)
            if h[2] is not None and 4e-4 < 2 - h[3] < perto and c.sob[h[2]]:
                s += p[i] * passo ** 2 * 1e4
                x = -(2 - h[3]) * p[i] * nn[i]                               # ao longo da normal da mozeta, até ficar rente
                if np.linalg.norm(x) > np.linalg.norm(r.get(h[2], (0, 0, 0))):
                    r[h[2]] = x
        area.append(s)
    return r, max(area)


def corpo_duas(pasta, saida):
    """Primeiro as poses de VIGIA; depois, sobre o resultado, também as que mais se veem no jogo."""
    with tempfile.TemporaryDirectory() as t:
        corpo(pasta, t)
        c, n = corpo_com_nomes(pasta), ler(pathlib.Path(t) / "corpo.glb")
        m = M.Malha(n.V, n.F, n.W)
        m.g, m.av, m.encolhe = c.g, c.av, np.flatnonzero((n.F[:, 0] == n.F[:, 1]) & (n.F[:, 1] == n.F[:, 2]))
        corpo(pasta, saida, {**VIGIA, **JOGO}, 5, m)


def corpo(pasta, saida, vigia=VIGIA, voltas=7, c=None, passo=.006, folga=.002):
    """Cada ponto do pano escondido que fura a mozeta numa pose de VIGIA tem de recuar ali o que passou e mais 2 mm, e ficar onde estava
    nas outras: procura os pesos e o lugar que o fazem. A mozeta não se mexe: as peças assentam nela como antes."""
    c = c or corpo_com_nomes(pasta)
    c.moz = mozeta(c)
    c.sob = np.isin(c.g, [L.NOMES.index(k) for k in SOB]) | ((c.g == L.NOMES.index("capuz")) & c.av)
    x = c.faces(c.moz[0])
    arv = M.bvh(x.V, x.F)
    c.sob[c.sob] = [(arv.find_nearest(Vector(p))[3] or 9) < .04 for p in c.V[c.F[c.sob]].mean(1)]       # só o que ela cobre em T-pose: o punho da manga não
    g, orla = c.solda(), c.moz[1]
    n = g.max() + 1
    um = np.zeros(n, int)
    um[g] = np.arange(len(g))
    V0, W0 = c.V.copy(), c.W.copy()
    preso = np.zeros(n, bool)
    preso[g[c.F[c.moz[0]]]] = True                                           # ponto que também é da folha de fora fica
    Bs = poses(vigia, .25)
    MB = np.array([B[:, :3] for *_, B in Bs])
    alvo = [p for p, q in enumerate(Bs) if q[0] in vigia and q[1] in vigia[q[0]]]
    antes = np.array([furos(c, B, passo)[1] for *_, B in Bs])
    fora = [_tirar(c, Bs, range(len(Bs)), passo) for _ in range(2)]
    print(f"[acerto] corpo {pathlib.Path(pasta).name}: {antes.sum():.0f} cm2 em {len(Bs)} poses; {fora} faces recolhidas a um ponto, porque só se viam a furar", flush=True)
    recuo, melhor = {}, (9e9,)
    for v in range(voltas):
        if v and v % 2 == 0:                                                 # pose que piorou passa a ser vigiada também
            ja = np.array([furos(c, B, passo)[1] for *_, B in Bs])
            alvo = sorted({*alvo, *np.flatnonzero(ja > antes + .5).tolist()})
            nota = ja.sum() + 6 * np.maximum(ja - antes, 0).sum()
            print(f"[acerto]   em todas as poses {ja.sum():.0f} cm2; pioraram {(ja > antes + .5).sum()}, no máximo {(ja - antes).max():.1f}; {len(alvo)} vigiadas", flush=True)
            if nota < melhor[0]:
                melhor = nota, c.V.copy(), c.W.copy()
        novo, mau = {}, []
        for p in alvo:
            r, area = furos(c, Bs[p][2], passo)
            mau.append((round(float(area), 1), *Bs[p][:2]))
            for f, x in r.items():
                for k in g[c.F[f]]:
                    if not preso[k] and orla[um[k]] > .004 and np.linalg.norm(x) > np.linalg.norm(novo.get((k, p), (0, 0, 0))):
                        novo[k, p] = x
        nota = sum(x[0] for x in mau)
        print(f"[acerto] corpo {pathlib.Path(pasta).name} volta {v}: soma {nota:.0f} cm2, piores {sorted(mau)[::-1][:4]},",
              {f"{a} {t}": x for x, a, t in mau if (a, t) in (("attack_3", 0), ("burst", 18), ("death", 49))}, f"{len({k for k, _ in recuo})} pontos", flush=True)
        if v == voltas - 1 or not novo:
            break
        for q, x in novo.items():
            recuo[q] = recuo.get(q, 0) + x * (.8 + folga / np.linalg.norm(x))
        for k in {k for k, _ in recuo}:
            i = um[k]
            Y = np.einsum("j,pjab,b->pa", W0[i], MB, np.r_[V0[i], 1])
            f = np.ones(len(Bs))
            for p in alvo:
                if (k, p) in recuo:
                    Y[p] += recuo[k, p]
                    f[p] = 4
            c.V[g == k], c.W[g == k] = _ajustar(MB, Y, f, V0[i], W0[i], W0[np.linalg.norm(V0 - V0[i], axis=1) < .06].max(0))
    _, c.V, c.W = melhor
    _tirar(c, Bs, alvo, passo)
    print("[acerto]   em todas as ações, antes e depois:", round(antes.sum()), round(sum(furos(c, B, passo)[1] for *_, B in Bs)), "cm2", flush=True)
    x = [np.linalg.norm(_com(c, V0, W0).posar(B) - c.posar(B), axis=1).max() * 1000 for *_, B in Bs]
    print("[acerto]   maior desvio por pose, mm:", sorted([(round(float(y), 1), a, t) for y, (a, t, _) in zip(x, Bs)])[::-1][:8], f"mediana {np.median(x):.1f}", flush=True)
    d = np.linalg.norm(c.V - V0, axis=1) * 1000
    print(f"[acerto]   {len({k for k, _ in recuo})} pontos mexidos, até {d.max():.1f} mm", flush=True)
    gravar(pathlib.Path(pasta) / "corpo.glb", pathlib.Path(saida) / "corpo.glb", c)


def _tirar(c, Bs, alvo, passo):
    """As faces que ainda furam em VIGIA e que, de resto, se veem em duas poses ou menos encolhem para um dos cantos (o índice e o UV
    ficam). Devolve quantas."""
    F = c.F.copy()
    f = np.unique([f for p in alvo for f in furos(c, Bs[p][2], passo)[0]]).astype(int)
    f = f[c.moz[1][c.F[f]].min(1) > .02] if len(f) else f                    # junto da bainha fica tudo
    if not len(f):
        return 0
    w = np.array([(i, j, 4 - i - j) for i in range(5) for j in range(5 - i)], float) / 4 * .9 + 1 / 30
    w /= w.sum(1, keepdims=True)
    bom = np.zeros(len(f))
    for *_, B in Bs:
        P = c.posar(B)
        arv, T = M.bvh(P, F), P[F[f]]
        X = np.einsum("wk,nkc->nwc", w, T)
        ar = np.full(len(f), 1 / len(w))                                     # fração da face
        visto = np.zeros(len(f))
        for d in lados() + lados(8, 15):
            for a in range(len(f)):
                n = 0
                for x in X[a]:
                    h = arv.ray_cast(Vector(x + d * 2), Vector(-d), 2.0004)
                    if h[2] == f[a]:
                        h = arv.ray_cast(Vector(x - d * 4e-4), Vector(-d), .02)
                        n += h[2] is None or not c.moz[0][h[2]]
                visto[a] = max(visto[a], n * ar[a])
        bom += visto > .1
    fora = f[bom <= 2]
    c.F[fora] = c.F[fora][:, :1]
    c.encolhe = np.union1d(getattr(c, "encolhe", ()), fora).astype(int)
    return len(fora)


def _com(c, V, W):
    x = M.Malha(V, c.F, W)
    x.g, x.av, x.moz, x.sob = c.g, c.av, c.moz, c.sob
    return x


def _ajustar(MB, Y, f, v0, w0, vizinhos, voltas=4):
    """Pesos (até 4 ossos) e lugar em T-pose de um ponto que o levam a `Y` em cada pose (peso `f`)."""
    J = np.flatnonzero(vizinhos > .02)
    v, y = v0, (Y * f[:, None]).ravel()
    for _ in range(voltas):
        def pesos(J):
            C = (np.einsum("pjbc,c->pbj", MB[:, J], np.r_[v, 1]) * f[:, None, None]).reshape(-1, len(J))
            return nnls(np.vstack([C, np.full((1, len(J)), 50.), np.eye(len(J)) * .03]), np.r_[y, 50., w0[J] * .03])[0]
        J4 = J[np.argsort(-pesos(J))[:4]]
        w = np.zeros(len(w0))
        w[J4] = pesos(J4)
        w /= w.sum()
        R = np.einsum("j,pjab->pab", w, MB)
        v = np.linalg.lstsq(np.vstack([(R[:, :, :3] * f[:, None, None]).reshape(-1, 3), np.eye(3)]),
                            np.r_[((Y - R[:, :, 3]) * f[:, None]).ravel(), v0], rcond=None)[0]
    return v, w


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--encaixes", default="pernas,pes,peito")
    ap.add_argument("--saida", type=pathlib.Path, help="pasta com glb/ e glb_leve/ (sem isto, por cima dos do repositório)")
    ap.add_argument("--versoes", default="leve,cheia")
    ap.add_argument("--trab", type=pathlib.Path, default=L.TRAB)
    a_ = ap.parse_args()
    L.TRAB = a_.trab
    for v_ in a_.versoes.split(","):
        de = L.LEVE if v_ == "leve" else L.CHEIA
        para = a_.saida / de.name if a_.saida else de
        para.mkdir(parents=True, exist_ok=True)
        for e_ in a_.encaixes.split(","):
            dict(pernas=barra, pes=pes, peito=peito, corpo=corpo_duas)[e_](de, para)
