"""Armadura Manto de Finados (`<encaixe>_manto_t1`): cinco peças por cima do corpo de hoje, um visual só.

    python3 kits/manto.py --trab <pasta> --formas            # superfícies, pesos e malhas (guardadas em <pasta>)
    python3 kits/manto.py --trab <pasta> --pintar            # imagens (idem)
    python3 kits/manto.py --trab <pasta> --gravar            # glb/ e glb_leve/
    python3 kits/manto.py --trab <pasta> --folha             # conceitos/manto_2_modelo.png

A forma e a pintura são as da prancha aprovada (`conceitos/manto_1_formas.png`, ideia A): as funções de `conceitos/manto.py` são chamadas
tal e qual e as superfícies que elas fazem ficam guardadas como grades. A prancha foi feita na pose parada; por isso cada ponto recebe aí
os pesos do pano que tem por baixo e volta à T-pose pela conta inversa. Assim, parado, fica igual à prancha.
As duas versões saem da mesma grade, com mais ou menos linhas, e com o mesmo UV.
Medidas em mm, posições em metros, frente = -Y; na grade, linhas de cima para baixo e colunas em volta.
"""
from __future__ import annotations

import argparse
import importlib.util
import pathlib
import pickle
import sys
import time
import types

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

import leve as L  # noqa: E402
import leve_malha as M  # noqa: E402
import leve_textura as X  # noqa: E402

unit = M.unit
ENCAIXES = ("cabeca", "peito", "bracos", "pernas", "pes")
TETO = {"cheia": 26600, "leve": dict(cabeca=1850, peito=4950, bracos=1150, pernas=1050, pes=850)}


def prancha():
    """conceitos/manto.py: tem o mesmo nome deste ficheiro."""
    if "prancha_manto" not in sys.modules:
        e = importlib.util.spec_from_file_location("prancha_manto", AQUI.parent / "conceitos" / "manto.py")
        m = sys.modules["prancha_manto"] = importlib.util.module_from_spec(e)
        e.loader.exec_module(m)
    return sys.modules["prancha_manto"]


def desenho():
    """conceitos/manto_capuz.py: a forma aprovada do capuz."""
    if "manto_capuz" not in sys.modules:
        sys.modules.setdefault("manto", sys.modules[__name__])
        e = importlib.util.spec_from_file_location("manto_capuz", AQUI.parent / "conceitos" / "manto_capuz.py")
        m = sys.modules["manto_capuz"] = importlib.util.module_from_spec(e)
        e.loader.exec_module(m)
    return sys.modules["manto_capuz"]


# ==========================================================================
# Grades
# ==========================================================================
class Grade:
    """Uma superfície: P e N (n, k, 3) na pose parada, atributos da pintura (n, k), e que linhas e colunas ficam em cada versão."""

    def __init__(s, nome, peca, P, N, at, mat):
        s.nome, s.peca, s.P, s.N, s.at, s.mat = nome, peca, P, N, at, mat
        s.uv_de = s.nome                                                     # peças com o mesmo nome aqui dividem o mesmo pedaço de imagem
        s.dens, s.fecha, s.forro, s.W = 1.0, False, None, None
        s.li, s.co = {}, {}
        s.gi = s.gj = s.dr = None                                            # acerto em T-pose, numa grade rala

    def passos(s, linhas, colunas):
        """`linhas` e `colunas`: por versão, um número ou as posições (0 a 1)."""
        for v in ("cheia", "leve"):
            for alvo, x, t in ((s.li, linhas[v], s.P.shape[0]), (s.co, colunas[v], s.P.shape[1])):
                x = np.linspace(0, 1, x) if np.isscalar(x) else np.asarray(x, float)
                alvo[v] = np.unique(np.round(x * (t - 1)).astype(int))
        return s

    def por_colunas(s, J):
        """Volta a tirar as colunas: `J` (n, k2) diz, em cada linha, que coluna antiga se lê."""
        n, k = s.P.shape[:2]
        i = np.clip(np.floor(J).astype(int), 0, k - 2)
        f, r = J - i, np.arange(n)[:, None]
        le = lambda A: A[r, i] * (1 - f if A.ndim == 2 else (1 - f)[..., None]) + A[r, i + 1] * (f if A.ndim == 2 else f[..., None])  # noqa: E731
        s.P, s.N, s.at = le(s.P), unit(le(s.N)), {q: le(a) for q, a in s.at.items()}
        return s


def fase(K, u, z, quantas, sem, vagueia):
    """Em que prega está cada ponto (0 a `quantas`): a mesma conta de `prega`, na prancha."""
    r = np.random.default_rng(sem)
    larg = np.cumsum(np.r_[0, r.uniform(.72, 1.32, quantas)])
    f = K.PchipInterpolator(larg / larg[-1], np.arange(quantas + 1))(np.clip(u, 0, 1))
    return f + vagueia * np.sin(3.1 * z * 2 + 1.7 * f + sem) + .5 * vagueia * np.sin(9 * z + 2.3 * f)


def pelas_pregas(g, f, quantas, por=60):
    """Colunas que seguem o fio das pregas: assim uma malha com poucas colunas não lhes corta a crista."""
    k = g.P.shape[1]
    alvo = np.linspace(0, quantas, quantas * por + 1)
    J = np.stack([np.interp(alvo, np.maximum.accumulate(x) + np.arange(k) * 1e-7, np.arange(k)) for x in f])
    J[:, 0], J[:, -1] = 0, k - 1
    q = np.linspace(0, 1, por + 1)[None]                                      # nas pontas, sem colunas repetidas
    J[:, :por + 1] = np.maximum(J[:, :por + 1], q * J[:, por:por + 1] * .9)
    J[:, -por - 1:] = np.minimum(J[:, -por - 1:], k - 1 - (1 - q) * (k - 1 - J[:, -por - 1:-por]) * .9)
    return g.por_colunas(J)


def abrir_vales(g, eixo, sigma=7.0, vezes=3):
    """Onde duas pregas vizinhas se cruzam, no fundo do vale, abre-o um pouco: cruzadas, aparece um rasgo preto."""
    P0 = g.P.copy()
    for _ in range(vezes):
        a = np.unwrap(np.arctan2(g.P[..., 0] - eixo, -g.P[..., 1]), axis=1)
        d = np.diff(a, axis=1) * np.sign(a[0, -1] - a[0, 0])
        m = np.pad((d <= 1e-4) * 1.0, ((0, 0), (0, 1)))
        m = np.clip(ndi.gaussian_filter(ndi.grey_dilation(m, (9, 7)), (5, 4)) * 1.5, 0, 1)[..., None]
        g.P = g.P * (1 - m) + np.stack([ndi.gaussian_filter1d(g.P[..., i], sigma, axis=1, mode="nearest") for i in range(3)], -1) * m
    n = normais(g.P)
    n *= np.sign((n * g.N).sum(-1).mean())
    k = np.clip(np.linalg.norm(g.P - P0, axis=-1, keepdims=True) / .002, 0, 1)
    g.N = unit(g.N * (1 - k) + n * k)
    print("[manto] vales abertos", g.nome, "mm: média", round(np.linalg.norm(g.P - P0, axis=-1).mean() * 1000, 1), "máximo", round(np.linalg.norm(g.P - P0, axis=-1).max() * 1000, 1), flush=True)


# raio máximo da primeira prega do lado direito, por altura: a andar, a haste do cajado passa por aí a cada passo
CANTO = ((.20, .372), (.30, .364), (.45, .366), (.60, .376), (.75, .376), (.90, .366), (1.05, .370))


def encolher_beira(g, eixo, fim=(1.22, 1.50)):
    """Achata a primeira prega da beira direita, em baixo, até caber em `CANTO`; a segunda, que dá o contorno, fica como está."""
    P0, n = g.P.copy(), g.P.shape[1]
    f = np.linspace(0, 8, n)                                                  # em que prega está cada coluna
    d = g.P - np.array([eixo, 0, 0])
    r = np.hypot(d[..., 0], d[..., 1])
    q = f <= fim[0]
    base, topo = r[:, q].min(1), r[:, q].max(1)
    teto = np.interp(g.P[:, q, 2].mean(1), *zip(*CANTO))
    s = np.where(topo > teto, np.clip((teto - base) / (topo - base), .06, 1), 1.0)
    s = ndi.gaussian_filter1d(s, len(s) * .02)[:, None]
    k = 1 - np.clip((f - fim[0]) / (fim[1] - fim[0]), 0, 1)
    k = (k * k * (3 - 2 * k))[None]
    novo = base[:, None] + (r - base[:, None]) * s
    novo = np.minimum(novo, np.maximum(teto, base)[:, None])
    r2 = r * (1 - k) + np.minimum(r, novo) * k
    g.P[..., :2] = np.array([eixo, 0]) + d[..., :2] * (r2 / r)[..., None]
    m = normais(g.P)
    m *= np.sign((m * g.N).sum(-1).mean())
    v = np.linalg.norm(g.P - P0, axis=-1)
    w = np.clip(v / .003, 0, 1)[..., None]
    g.N = unit(g.N * (1 - w) + m * w)
    print("[manto] beira direita encolhida, mm: máximo", round(v.max() * 1000, 1), flush=True)


def normais(P, fecha=False):
    if fecha:
        Q = np.concatenate([P[:, -4:-1], P, P[:, 1:4]], 1)
        n = np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1))[:, 3:-3]
    else:
        n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    return unit(n)


class Apanha:
    """Chama as funções da prancha e guarda as grades que elas fazem."""

    def __init__(s, K):
        s.K, s.g, s.antes = K, [], (K.pano, K.V.tubo, K.V.malha)
        K.pano, K.V.tubo, K.V.malha = s.pano, s.tubo, s.malha

    def solta(s):
        s.K.pano, s.K.V.tubo, s.K.V.malha = s.antes
        r, s.g = s.g, []
        return r

    def por(s, ob, n, k, fecha, mat):
        me = ob.data
        V_ = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", V_)
        P = V_.reshape(-1, 3)[:n * k].reshape(n, k, 3)
        at = {}
        for a in me.attributes:
            if a.domain == "POINT" and a.data_type == "FLOAT" and not a.name.startswith("."):
                x = np.zeros(len(me.vertices), np.float32)
                a.data.foreach_get("value", x)
                at[a.name] = x[:n * k].reshape(n, k).astype(float)
        if fecha:
            P, at = np.concatenate([P, P[:, :1]], 1), {q: np.concatenate([a, a[:, :1]], 1) for q, a in at.items()}
        g = Grade(ob.name.split(".")[0], None, P, None, at, mat)
        g.fecha = fecha
        s.g.append(g)
        return g

    def pano(s, nome, P, fora, mat, *a, **k):
        ob, topo, N = s.antes[0](nome, P, fora, mat, *a, **k)
        s.g.pop()                                                            # a malha que o pano fez por dentro
        g = s.por(ob, *P.shape[:2], False, mat)
        g.N = normais(g.P)
        g.N *= np.sign((g.N * N).sum(-1).mean())
        return ob, topo, N

    def tubo(s, nome, p, raio, mat, lados=20, *a, **k):
        ob = s.antes[1](nome, p, raio, mat, lados, *a, **k)
        s.g.pop()
        g = s.por(ob, len(p), lados, True, mat)
        g.N = normais(g.P, True)
        g.N *= np.sign((g.N * (g.P - g.P[:, :-1].mean(1, keepdims=True))).sum(-1).mean())
        return ob

    def malha(s, nome, V_, F_, mat, atrib=None, vivo=50):
        ob = s.antes[2](nome, V_, F_, mat, atrib, vivo)
        n, k = np.shape(V_)[:2] if np.ndim(V_) == 3 else (len(V_), 1)
        g = s.por(ob, n, k, False, mat)
        if k > 1:
            g.N = normais(g.P)
        return ob


# ==========================================================================
# O corpo por baixo
# ==========================================================================
class Corpo:
    """O corpo cheio parado, por peças: serve de fonte dos pesos."""

    def __init__(s, caminho=None):
        s.g = M.Glb(caminho or L.CHEIA / "corpo.glb")
        s.m = s.g.malha()
        s.m.W = s.m.W / s.m.W.sum(1, keepdims=True)                          # o corpo leve guarda-os em inteiros
        s.B = s.g.matrizes("idle-loop", 0.0)
        s.X = s.m.posar(s.B)
        if len(s.g.j["materials"]) > 1:
            L.grupos_do_corpo(s.g, s.m)
        s.nomes = [x["name"] for x in s.g.j["materials"]]
        s.arv, s.magro = {}, None

    def pano(s, *pecas):
        """Malha (T-pose) dessas peças, mais o que o corpo leve tem no mesmo sítio: o pano novo tem de cobrir os dois."""
        f = s.faces(*pecas)
        r = [(s.m, f)]
        if s.magro is not None and len(f):
            arv, m = M.bvh(s.X, s.m.F), s.magro
            deles = np.zeros(len(s.m.F), bool)
            deles[f] = True
            perto = [arv.find_nearest(Vector(p), .02)[2] for p in m.X[m.m.F].mean(1)]
            r.append((m.m, np.array([i for i, h in enumerate(perto) if h is not None and deles[h]], int)))
        ms = []
        for m, f in r:
            u, t = np.unique(m.F[f], return_inverse=True)
            ms.append(M.Malha(m.V[u], t.reshape(-1, 3), m.W[u]))
        return M.somar(ms)

    def faces(s, *pecas):
        """`pecas`: nomes de leve.NOMES, ou "material/zmin/zmax"."""
        r = np.zeros(len(s.m.F), bool)
        z = s.X[s.m.F][:, :, 2].mean(1)
        for p in pecas:
            if "/" in p:
                a, b, c = p.split("/")
                r |= (s.m.mat == s.nomes.index(a)) & (z > float(b)) & (z < float(c))
            else:
                r |= s.m.g == L.NOMES.index(p)
        return np.flatnonzero(r)

    def pesos(s, P, *pecas, pose=True):
        """Pesos do ponto do corpo mais perto de cada ponto de `P`."""
        X_ = s.X if pose else s.m.V
        f = s.faces(*pecas)
        chave = (pecas, pose)
        if chave not in s.arv:
            s.arv[chave] = M.bvh(X_, s.m.F[f])
        q = np.asarray(P, float).reshape(-1, 3)
        r = [s.arv[chave].find_nearest(Vector(p)) for p in q]
        t = s.m.F[f[[x[2] for x in r]]]
        w = M.baricentro(np.array([tuple(x[0]) for x in r]), X_[t[:, 0]], X_[t[:, 1]], X_[t[:, 2]])
        return np.einsum("nk,nkj->nj", w, s.m.W[t]).reshape(np.shape(P)[:-1] + (-1,))

    def osso(s, *nomes):
        r = np.zeros(len(s.g.ossos))
        for n in nomes:
            r[s.g.ossos.index(n)] = 1 / len(nomes)
        return r


class Acoes:
    """As poses de todas as ações: as do corpo.glb e as de acoes/venancio_acoes.glb."""

    def __init__(s, corpo, caminho):
        import json
        import struct
        s.corpo, g = corpo.g, object.__new__(M.Glb)
        d = pathlib.Path(caminho).read_bytes()
        n = struct.unpack("<I", d[12:16])[0]
        g.j, g.b = json.loads(d[20:20 + n]), d[28 + n:]
        nos, k = g.j["nodes"], g.j["skins"][0]
        nomes = [nos[i]["name"].replace("mixamorig:", "") for i in k["joints"]]
        o = [nomes.index(x) for x in corpo.g.ossos]
        g.ossos, g.juntas, g.pai = corpo.g.ossos, [k["joints"][i] for i in o], {f: i for i, x in enumerate(nos) for f in x.get("children", [])}
        g.inv = g.acc(k["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)[o]
        s.onde = {a["name"]: x for x in (corpo.g, g) for a in x.j["animations"]}

    def poses(s, passo=.2):
        return [(a, t, g.matrizes(a, t)) for a, g in s.onde.items() for t in np.arange(0, g.duracao(a), passo)]


def aliviar(g, corpo, quanto, onde=None):
    """Troca um pouco da forma parada por uma forma mais lisa em T-pose: sem isto, o pano dobrado debaixo do braço caído vira uma aba em bico
    quando o braço sobe. `quanto`: peso da lisura."""
    from scipy.sparse import coo_array, diags, eye, kron, vstack
    from scipy.sparse.linalg import spsolve
    i, j = g.gi, g.gj
    n, k = len(i), len(j)
    P, W = g.P[np.ix_(i, j)].reshape(-1, 3), peso_em(g, i, j).reshape(n * k, -1)
    G = np.einsum("nj,jab->nab", W, corpo.B)
    a = np.arange(3 * n * k).reshape(-1, 3)
    A = coo_array((G[:, :3, :3].ravel(), (np.repeat(a, 3, 1).ravel(), np.tile(a, (1, 3)).ravel())), (3 * n * k,) * 2).tocsr()
    b = (P - G[:, :3, 3]).ravel()
    ii = np.arange(n * k).reshape(n, k)
    partes = []
    for t in (np.stack([ii[:-2], ii[1:-1], ii[2:]], -1), np.stack([ii[:, :-2], ii[:, 1:-1], ii[:, 2:]], -1)):
        t = t.reshape(-1, 3)
        m = np.repeat(np.arange(len(t)), 3)
        partes.append(coo_array((np.tile([1.0, -2.0, 1.0], len(t)), (m, t.ravel())), (len(t), n * k)))
    D2 = kron(vstack(partes), eye(3)).tocsr()
    x0 = spsolve(A.T @ A + 1e-9 * eye(3 * n * k), A.T @ b)
    w = np.ones(n * k) if onde is None else onde(W)
    H = D2.T @ D2
    Q = diags(np.repeat(w, 3))
    x = spsolve((A.T @ A + quanto * Q @ H @ Q).tocsc(), A.T @ b)
    d = (x - x0).reshape(n, k, 3)
    v = np.linalg.norm(np.einsum("nab,nb->na", G[:, :3, :3], d.reshape(-1, 3)), axis=1)
    print("[manto] aliviar", g.nome, "muda parado, mm: média", round(v.mean() * 1000, 1), "máximo", round(v.max() * 1000, 1), flush=True)
    g.dr = g.dr + d


def por_fora(g, corpo, poses, pecas, folga=.006, voltas=3, outra=None, alcance=.02, teto=.022):
    """Empurra a peça para fora do pano que cobre, em todas as `poses` (deslocamento em T-pose, liso). `outra`: também estas grades."""
    base = corpo.pano(*pecas)
    if outra:
        ms = [base]
        for o in outra:
            q = malha_da(o, "cheia", corpo)
            ms.append(M.Malha(q["D"], q["F"][~q["dentro"]], q["W"]))
        base = M.somar(ms)
    i, j = g.gi, g.gj
    n, k = len(i), len(j)
    P, W = g.P[np.ix_(i, j)].reshape(-1, 3), peso_em(g, i, j).reshape(n * k, -1)
    G = np.einsum("nj,jab->nab", W, corpo.B)
    D = np.einsum("nab,nb->na", np.linalg.inv(G[:, :3, :3]), P - G[:, :3, 3])
    pre = []
    for _, _, B in poses:
        X_ = base.posar(B)
        pre.append((M.bvh(X_, base.F), M.Malha(X_, base.F, base.W).normais(), np.einsum("nj,jab->nab", W, B)))
    for volta in range(voltas):
        d, conta = np.zeros((n * k, 3)), np.zeros(n * k)
        for arv, nf, Gp in pre:
            X_ = np.einsum("nab,nb->na", Gp[:, :3, :3], D + g.dr.reshape(-1, 3)) + Gp[:, :3, 3]
            for q, x in enumerate(X_):
                h = arv.find_nearest(Vector(x), alcance)
                if h[2] is None:
                    continue
                v = x - np.array(h[0])
                s = v @ nf[h[2]]
                if -.014 < s < folga and np.linalg.norm(v - s * nf[h[2]]) < .003:
                    e = min(folga - s, .008)
                    if e > conta[q]:
                        conta[q], d[q] = e, np.linalg.solve(Gp[q, :3, :3], nf[h[2]] * e)
        c = conta.reshape(n, k)
        L_ = ndi.gaussian_filter(d.reshape(n, k, 3), (.8, .8, 0), mode="nearest")
        m = np.linalg.norm(L_, axis=-1)
        g.dr = g.dr + L_ * np.clip(c / np.maximum(m, 1e-6), 1, 1.8)[..., None]
        m = np.linalg.norm(g.dr, axis=-1, keepdims=True)
        g.dr = g.dr * np.minimum(1, teto / np.maximum(m, 1e-9))
        print("[manto] por fora", g.nome, "volta", volta, "pontos a", (conta > .001).sum(), "pior mm", round(conta.max() * 1000, 1), flush=True)


def nas_linhas(g, conta, passo=(9, 9), liso=(1.5, 2.0)):
    """Pesos pela grade fora: `conta(P)` numa grade rala, alisados, e daí para todos os pontos (guardados em 32 bits)."""
    n, k = g.P.shape[:2]
    i = np.unique(np.r_[np.arange(0, n, passo[0]), n - 1])
    j = np.unique(np.r_[np.arange(0, k, passo[1]), k - 1])
    w = conta(g.P[np.ix_(i, j)])
    w = ndi.gaussian_filter(w, (*liso, 0), mode=("nearest", "wrap" if g.fecha else "nearest", "nearest"))
    g.wi, g.wj, g.Wr = i, j, w / w.sum(-1, keepdims=True)
    return g


def rala(g, n, k):
    g.gi, g.gj = (np.unique(np.linspace(0, x - 1, y).round().astype(int)) for x, y in zip(g.P.shape, (n, k)))
    g.dr = np.zeros((len(g.gi), len(g.gj), 3))
    return g


def peso_em(g, i, j):
    """Os pesos da grade rala nas linhas `i` e colunas `j`."""
    w = np.interp(i, g.wi, np.arange(len(g.wi)))
    a = np.clip(w.astype(int), 0, max(len(g.wi) - 2, 0))
    f = (w - a)[:, None, None]
    v = np.interp(j, g.wj, np.arange(len(g.wj)))
    b = np.clip(v.astype(int), 0, max(len(g.wj) - 2, 0))
    h = (v - b)[None, :, None]
    q = lambda x, y: g.Wr[np.ix_(np.minimum(x, len(g.wi) - 1), np.minimum(y, len(g.wj) - 1))]  # noqa: E731
    return (q(a, b) * (1 - h) + q(a, b + 1) * h) * (1 - f) + (q(a + 1, b) * (1 - h) + q(a + 1, b + 1) * h) * f


def rigido(g, w):
    g.wi, g.wj, g.Wr = np.array([0, len(g.P) - 1]), np.array([0, g.P.shape[1] - 1]), np.broadcast_to(w, (2, 2, len(w))).copy()
    return g


# ==========================================================================
# As cinco peças
# ==========================================================================
def formas(a):
    if set(a.pecas) == {"cabeca"}:                                           # só o capuz: as outras peças ficam como estão em <trab>/formas.pkl
        r, ossos = pickle.load(open(a.trab / "formas.pkl", "rb"))
        corpo = Corpo()
        corpo.magro = Corpo(L.LEVE / "corpo.glb")
        r = [g for g in r if g.peca != "cabeca"]
        r += cabeca(a, corpo, Acoes(corpo, a.acoes), next(g for g in r if g.nome == "romeira"))
        pickle.dump((r, ossos), open(a.trab / "formas.pkl", "wb"))
        contar(r, ossos)
        return
    K = prancha()
    V, sd = K.V, K.sd
    K.F.cena(types.SimpleNamespace(amostras=8, trab=a.trab))
    c = V.vestir()
    corpo, magro = Corpo(), Corpo(L.LEVE / "corpo.glb")
    corpo.magro = magro
    # tudo o que o pano novo tem de cobrir, nas duas versões do corpo
    K.preparar(c)
    c["obs"] = []
    fo, Y = c["folhas"], c["X"]
    c["col"].mais(Y, [f for f in fo["osso__escapulario"] if Y[list(f), 1].mean() > .03])
    f = magro.m.F[magro.m.W[magro.m.F][:, :, [i for i, n in enumerate(magro.g.ossos) if "Arm" in n or "Hand" in n]].sum(-1).max(1) < .35]
    c["col"].mais(magro.X, f)
    ap = Apanha(K)
    r = []

    # --- peito: manto e romeira
    for o in K.manto_a(c):
        c["col"].objeto(o)
        c["obs"].append(o)
    g = ap.g[-1]
    n, k = g.P.shape[:2]
    u, t = np.linspace(0, 1, k)[None], np.linspace(0, 1, n)[:, None]
    # a beira direita recua até 45, para o cajado passar
    d = g.P - np.array([K.CX, 0, 0]) * [1, 1, 0]
    d[..., 2] = 0
    g.P = g.P - unit(d) * (.045 * sd(.32, 0, u) * sd(1.28, 1.05, g.P[..., 2]))[..., None]
    barra = .212 + .088 * np.abs(2 * u - 1) ** 2.4
    pelas_pregas(g, fase(K, u, 1.345 + (barra - 1.345) * t, 8, 14, .09), 8)
    abrir_vales(g, K.CX)
    encolher_beira(g, K.CX)
    um = {"cheia": np.array([0, .07, .16, .26, .38, .5, .62, .74, .84, .93]), "leve": np.array([0, .10, .25, .41, .59, .75, .90])}
    g.passos({"cheia": 25, "leve": [0, .05, .11, .18, .26, .35, .44, .53, .62, .71, .80, .89, .96, 1]},
             {v: np.r_[(np.arange(8)[:, None] + x).ravel(), 8] / 8 for v, x in um.items()})
    braco = np.array(["Arm" in n or "Hand" in n for n in corpo.g.ossos])

    def do_manto(P):
        w = corpo.pesos(P, "capuz", "escapulario", "saia", "tunica")
        w[..., braco] *= (.45 * sd(1.05, 1.26, P[..., 2]))[..., None]
        falta = 1 - w.sum(-1)
        return w + falta[..., None] * corpo.osso("Spine2")
    nas_linhas(g, do_manto, (12, 8), (1.6, 2.2))
    g.peca, g.forro = "peito", dict(esp=4.0, colunas=(.27, .73))
    manto = g
    r.append(g)

    ro, _ = K.romeira(c, "la_a", 15, 3, beiras="edb", desce=.050)
    g = ap.g[-1]
    n, k = g.P.shape[:2]
    pelas_pregas(g, fase(K, np.linspace(3, 357, k)[None] / 360, np.full((n, 1), 1.3), 15, 3, .05), 15, 28)
    g.passos({"cheia": 11, "leve": [0, .2, .4, .6, .8, 1]}, {"cheia": 15 * 6 + 1, "leve": np.r_[(np.arange(15)[:, None] + [0, .22, .5, .78]).ravel(), 15] / 15})

    def da_romeira(P):
        """Os da capa de hoje; atrás do braço direito, que parado está caído, a barra segue menos o braço: senão vira-se para trás quando ele sobe."""
        w = corpo.pesos(P, "osso__la/1.0/1.47")
        x, y, z = np.moveaxis(P, -1, 0)
        tira = w * braco * (a.solta * sd(-.12, -.20, x) * sd(-.14, -.05, y) * sd(1.40, 1.30, z))[..., None]
        w = w - tira + tira.sum(-1, keepdims=True) * corpo.osso("Spine2")
        # atrás do ombro esquerdo segue o manto que tem por baixo: senão, de braço levantado, entra nele
        k = (a.junto * sd(.04, .14, x) * sd(-.04, .04, y) * sd(1.42, 1.32, z))[..., None]
        i = arvore.query(P.reshape(-1, 3))[1]
        return w * (1 - k) + dele[i].reshape(w.shape) * k
    li_, co_ = np.arange(0, len(manto.P), 6), np.arange(0, manto.P.shape[1], 4)
    dele, arvore = peso_em(manto, li_, co_).reshape(-1, len(corpo.g.ossos)), cKDTree(manto.P[np.ix_(li_, co_)].reshape(-1, 3))
    nas_linhas(g, da_romeira, (10, 8), (1.4, 2.0))
    g.peca, g.forro = "peito", dict(esp=3.5, colunas=(0, 1), linhas=(.8, 1))
    c["col"].objeto(ro)
    c["obs"].append(ro)
    romeira = g
    r.append(g)
    # por trás da abertura da frente vê-se preto, e não a capa de hoje
    ii = np.linspace(0, 1, 40)
    e, d = (np.stack([np.interp(ii, np.linspace(0, 1, n), g.P[:, q, x]) for x in range(3)], 1) for q in (-14, 14))
    en, dn = (np.stack([np.interp(ii, np.linspace(0, 1, n), g.N[:, q, x]) for x in range(3)], 1) for q in (-14, 14))
    q = np.linspace(0, 1, 9)[None, :, None]
    P = (e - en * .006)[:, None] * (1 - q) + (d - dn * .006)[:, None] * q
    P = P - np.array([0, .004, 0]) * np.sin(np.pi * q)
    g = Grade("tapa", "peito", P, normais(P), {}, "forro")
    g.N *= np.sign(-g.N[..., 1].mean())
    g.passos({"cheia": 5, "leve": 3}, {"cheia": 3, "leve": 2})
    nas_linhas(g, lambda P: corpo.pesos(P, "osso__la/1.0/1.47"), (5, 2), (1.0, 1.0))
    g.dens = .3
    r.append(g)
    tapa = g

    # --- peito: fecho e vértebras
    ap.g.clear()
    K.maos(c, None)
    meio = corpo.pesos(np.array([[K.CX, -.30, 1.31]]), "osso__la/1.0/1.47")[0]
    for i, g in enumerate(ap.g):
        g.peca, g.uv_de, g.dens = "peito", f"mao{i % 8}", 1.5
        dedo = i % 8 < 5
        g.passos({"cheia": 9 if dedo else (7 if g.nome == "ulna" else 17), "leve": 5 if dedo else (3 if g.nome == "ulna" else 9)},
                 {"cheia": 7 if g.nome != "aro_f" else 6, "leve": 5 if dedo else 4})
        rigido(g, meio)
        r.append(g)
    # em movimento, por cima da roupa que cobrem
    poses = Acoes(corpo, a.acoes).poses(.25)
    dir_ = corpo.g.ossos.index("RightArm")
    esq = corpo.g.ossos.index("LeftArm")
    rala(romeira, 12, 76)
    aliviar(romeira, corpo, a.alivio, lambda W: .15 + .85 * np.clip((W[:, dir_] + W[:, esq]) * 3, 0, 1))
    por_fora(romeira, corpo, poses, ("osso__la/1.0/1.47", "tinta_preta/1.1/1.35", "manga", "manga_dir"), .009, 4)
    rala(tapa, 9, 3)
    por_fora(tapa, corpo, poses, ("osso__la/1.0/1.47", "tinta_preta/1.1/1.35"), .004, 2)
    rala(manto, 24, 97)
    por_fora(manto, corpo, poses, ("escapulario", "saia"), .008, teto=.03)
    por_fora(romeira, corpo, poses, ("osso__la/1.0/1.47", "manga"), .008, 4, outra=[manto])
    ossos = vertebras(K, c, corpo, manto)

    # --- braços
    for ld in ("Right", "Left"):
        ap.g.clear()
        K.punho(c, ld, "la_a")
        ante = corpo.osso(ld + "ForeArm")
        for i, g in enumerate(ap.g):
            g.peca, g.uv_de = "bracos", g.nome if i < 1 else "aro"
            if g.nome == "punho":
                g.passos({"cheia": 23, "leve": 11}, {"cheia": 29, "leve": 17})
            else:
                g.passos({"cheia": 25, "leve": 17}, {"cheia": 6, "leve": [0, .2, .6, 1]})
                g.dens = 1.2
            g.nome += ld[0]
            r.append(rigido(g, ante))

    # --- cintura
    ap.g.clear()
    K.abas(c, "la_a")
    for g in ap.g:
        g.peca = "pernas"
        g.nome = g.uv_de = "aba" + ("E" if g.P[..., 0].mean() > 0 else "D")
        g.passos({"cheia": 23, "leve": 15}, {"cheia": 33, "leve": 17})
        nas_linhas(g, lambda P: corpo.pesos(P, "saia"), (10, 10), (1.2, 1.2))
        rala(g, 14, 10)
        por_fora(g, corpo, poses, ("saia", "escapulario"), .006, 2)
        g.forro = dict(esp=3.0, colunas=(0, 1), linhas=(.9, 1))
        r.append(g)
    ap.solta()
    r += botas(K, corpo)
    r += cabeca(a, corpo, Acoes(corpo, a.acoes), romeira)
    pickle.dump((r, ossos), open(a.trab / "formas.pkl", "wb"))
    contar(r, ossos)


def cabeca(a, corpo, acao, romeira):
    """O capuz de conceitos/manto_capuz.py. O chão em que o pé pousa é a romeira já gravada em glb/peito_manto_t1.glb."""
    K, C = prancha(), desenho()
    sd, poses = K.sd, acao.poses(.25)
    C.vestir(a)
    chao = C.chao_do_pano()
    ap = Apanha(K)
    _, P = C.o_pano(C.superficie(chao), "la_c")
    C.beico(P)
    gs = {g.nome: g for g in ap.solta()}
    osso = corpo.osso("Head")
    g = gs["capelo"]
    g.passos({"cheia": np.r_[0, .012, .03, .06, np.linspace(.10, .90, 18), .94, .97, 1], "leve": [0, .025, .07, .13, .20, .27, .34, .41, .48, .55, .62, .69, .76, .83, .89, .95, 1]}, {"cheia": 81, "leve": 41})
    li_, co_ = np.arange(0, len(romeira.P), 4), np.arange(0, romeira.P.shape[1], 4)
    dela, arvore = peso_em(romeira, li_, co_).reshape(-1, len(corpo.g.ossos)), cKDTree(romeira.P[np.ix_(li_, co_)].reshape(-1, 3))

    def do_capelo(P):
        """Rígido na cabeça; o pé segue a romeira que tem por baixo."""
        s, q = np.linspace(0, 1, P.shape[0])[:, None], np.abs(np.linspace(-1, 1, P.shape[1]))[None]
        k = np.maximum(sd(.74, .95, q) * sd(.08, .34, s), sd(.86, .97, s))[..., None]
        i = arvore.query(P.reshape(-1, 3))[1]
        return dela[i].reshape(P.shape[:2] + (-1,)) * k + osso * (1 - k)
    nas_linhas(g, do_capelo, (9, 9), (1.4, 1.6))
    rala(g, 22, 48)
    por_fora(g, corpo, poses, ("osso__la/1.2/1.8",), .006, 4, outra=[romeira], teto=.014)
    g.dr[0] = 0
    be = gs["beico"]
    lado = {"cheia": np.linspace(0, 1, 81), "leve": np.linspace(0, 1, 41)}
    be.passos({"cheia": 2, "leve": 2}, lado)
    be.dens = 1.6
    rigido(be, osso)
    fu, ga = garganta(K, corpo, be.P[-1], romeira, g.P)
    fu.passos({"cheia": [0, .25, .5, .7, .85, .93, 1], "leve": [0, .45, .8, .93, 1]}, {"cheia": 57, "leve": 25})
    tapar_hoje(fu, corpo, poses, teto=.012)
    fu.dens = ga.dens = .1
    rigido(fu, osso)
    ga.passos({"cheia": 5, "leve": 4}, {"cheia": 33, "leve": 17})
    k = len(ga.P)
    li_, co_ = np.arange(0, len(g.P), 4), np.arange(0, g.P.shape[1], 4)
    dele = peso_em(g, li_, co_).reshape(-1, len(osso))
    fim = nas_linhas(Grade("", "", ga.P[-1:], None, {}, ""), lambda P: corpo.pesos(P, "osso__la/1.0/1.47"), (1, 9), (0, 1.0))
    alto = nas_linhas(Grade("", "", ga.P[:1], None, {}, ""), lambda P: dele[cKDTree(g.P[li_, :][:, co_].reshape(-1, 3)).query(P.reshape(-1, 3))[1]].reshape(P.shape[:2] + (-1,)), (1, 9), (0, .5))
    q = np.linspace(0, 1, 5)
    ga.wi, ga.wj = np.round(q * (k - 1)).astype(int), fim.wj
    ga.Wr = alto.Wr * (1 - q)[:, None, None] + fim.Wr * q[:, None, None]
    rala(ga, 5, 13)
    por_fora(ga, corpo, poses, ("osso__la/1.2/1.8", "pele/1.3/1.8"), .003, 3, teto=.008)
    ga.dr[3:] = 0                                                            # já debaixo da romeira
    r = [g, be, fu, ga] + [rigido(b, osso) for b in brasas(K)]
    for g in r:
        g.peca = "cabeca"
    return r


SOMBRA = unit(np.array([0, .35, -1.0]))                                      # o preto da boca olha para baixo e para dentro: nenhuma luz o acende
BRASA = dict(x=-.0235, abre=.0335, y=-.4122, meia=(.0100, .0095))


def brasas(K):
    """Os olhos na câmera do jogo. A 42 graus os do corpo ficam tapados pela aba do capuz de base; por cima dela vai uma prateleira preta, estreita,
    por olho, com uma brasa na face de cima, que se inclina para trás: de frente e de baixo só se vê o canto dela, preto, e os olhos do corpo; acima de uns
    15 graus tapa-se o corpo e abrem-se as brasas. Nunca há quatro."""
    perfil = np.array([(-.396, 1.5660), (-.4015, 1.5672), (-.4250, 1.5723), (-.4252, 1.5717), (-.398, 1.5600)])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(perfil, axis=0), axis=1))]
    t = np.unique(np.r_[np.linspace(0, s[-1], 60), s])
    yz = np.stack([np.interp(t, s, perfil[:, i]) for i in range(2)], 1)
    gs = []
    for lado in (-1, 1):                                                     # duas prateleiras, uma por olho, com a mesma imagem
        x = np.linspace(-.0135, .0135, 61)
        P = np.stack(np.broadcast_arrays(BRASA["x"] + lado * (BRASA["abre"] + x[None]), yz[:, :1] + .010 * ((BRASA["abre"] + x[None]) / .06) ** 2, yz[:, 1:]), -1)
        r = np.hypot(x[None] / BRASA["meia"][0], (yz[:, :1] - BRASA["y"]) / BRASA["meia"][1])
        g = Grade("brasa", "cabeca", P, None, dict(letra=K.sd(1.0, .55, r) * (t[:, None] < s[2]), beira=np.full(r.shape, 999.0)), "brasa")
        g.frente = normais(P)
        g.frente *= np.sign(g.frente[5, 30, 2])
        g.N = np.broadcast_to(SOMBRA, P.shape).copy()
        g.dens, g.folga_uv = 3.0, .86
        gs.append(g.passos({"cheia": s / s[-1], "leve": s / s[-1]}, {"cheia": 7, "leve": 4}))
    return gs


def garganta(K, corpo, q, romeira, pe):
    """O preto da boca: da beira do capuz até à boca do de hoje, por dentro dela; e do queixo até debaixo da romeira."""
    hoje = corpo.pano("osso__la/1.0/1.80", "tinta_preta/1.42/1.80")              # o capuz de hoje, o cheio e o leve
    la = M.bvh(hoje.posar(corpo.B), hoje.F)
    f = np.linspace(0, 1, 101)[1:-1, None]
    chao = q[-1] * (1 - f) + q[0] * f + np.array([0, .012, -.020]) * np.sin(np.pi * f) ** .6
    volta = np.concatenate([q, chao, q[:1]])
    # a beira da boca de hoje, vista de frente, a partir do meio dela
    c0 = np.array([-.024, 1.500])
    fora = []
    for a in np.radians(np.arange(0, 360, 3)):
        d = np.array([np.sin(a), np.cos(a)])
        for x in np.arange(.030, .115, .001):
            p = c0 + d * x
            h = la.ray_cast(Vector((p[0], -1, p[1])), Vector((0, 1, 0)))[0]
            if h is not None and h[1] < -.20:
                break
        y = [-.300 if h is None else h[1]]
        for m in np.arange(x, x + .030, .004):                               # a boca de hoje avança mais acima da beira do que nela
            p = c0 + d * m
            h = la.ray_cast(Vector((p[0], -1, p[1])), Vector((0, 1, 0)))[0]
            y.append(0 if h is None else h[1])
        fora.append((x, min(y)))
    fora = ndi.median_filter(np.array(fora), (5, 1), mode="wrap")
    fora = ndi.gaussian_filter1d(fora, 1.5, axis=0, mode="wrap")
    # cada ponto da volta casa com o da boca pelo lado para que olha
    an = np.unwrap(np.arctan2(volta[:, 0] - c0[0], volta[:, 2] - c0[1]))
    g = np.degrees(an) % 360
    ler = lambda k: np.interp(g, np.arange(0, 363, 3), np.r_[fora[:, k], fora[0, k]])  # noqa: E731
    rr, y = ler(0) + .0015, ler(1) - .007
    anel = np.stack([c0[0] + rr * np.sin(an), y, c0[1] + rr * np.cos(an)], 1)
    t = np.linspace(0, 1, 40)[:, None, None]
    meio = volta.mean(0)
    volta = volta + unit((volta - meio) * [1, 0, 1]) * .004 + np.array([0, .003, 0])                 # entra por trás do beiço: sem frestas entre os dois
    P = volta[None] * (1 - t) + anel[None] * t
    P[..., 1] += .012 * np.sin(np.pi * t[..., 0]) ** .8
    for i in range(len(P)):
        for j in range(P.shape[1]):
            h = la.ray_cast(Vector((P[i, j, 0], -1, P[i, j, 2])), Vector((0, 1, 0)))[0]
            if h is not None and i > 3:
                P[i, j, 1] = min(P[i, j, 1], h[1] - .008)
    fundo = np.concatenate([P, (P[-1:] + np.array([0, .035, 0]))])
    P = np.concatenate([P[:-1:3], fundo[-2:]])
    fu = Grade("funil", "cabeca", P, normais(P, True), {}, "negro")
    fu.fecha = True
    fu.frente = fu.N * np.sign(-fu.N[..., 1].mean())
    fu.N = np.broadcast_to(SOMBRA, P.shape).copy()
    # a gola: cobre o capuz de base desde a beira e o pé do capuz novo até debaixo da romeira, sempre entre os dois
    base, ro = hoje.posar(corpo.B), romeira.P[::3, ::3]
    manta = M.bvh(base, hoje.F)
    rq = quadros(range(ro.shape[0]), range(ro.shape[1]))
    rom = M.bvh(ro.reshape(-1, 3), np.concatenate([rq[:, [0, 1, 2]], rq[:, [0, 2, 3]]]))
    lin = np.arange(0, int(.36 * len(pe)), 3)
    a_ = np.concatenate([pe[lin[:0:-1], -1], q[-1:], chao, q[:1], pe[lin[1:], 0]])                    # da esquerda dele, pelo queixo, para a direita
    a_ = a_ + unit(np.array([K.CX, -.15, 1.44]) - a_) * .004
    sobe = np.r_[np.full(len(lin) - 1, 1.0), np.zeros(len(a_) - 2 * len(lin) + 2), np.full(len(lin) - 1, 1.0)]
    a_[:, 2] += .014 * ndi.gaussian_filter1d(sobe, 3) * sobe                 # aos lados entra por trás do pé do capuz
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a_, axis=0), axis=1))]
    a_ = np.stack([ndi.gaussian_filter1d(np.interp(np.linspace(0, s_[-1], 161), s_, a_[:, x]), 1.5, mode="nearest") for x in range(3)], 1)
    c = np.array([K.CX, -.15])
    d = unit(a_[:, :2] - c)
    r0 = np.linalg.norm(a_[:, :2] - c, axis=1)
    alto = np.array([ro[0][np.argmax((unit(ro[0][:, :2] - c) * x).sum(1)), 2] for x in d])            # onde começa a romeira para esse lado
    t = np.linspace(0, 1, 40)
    P = np.zeros((40, 161, 3))
    for j in range(161):
        z = a_[j, 2] + (min(alto[j], a_[j, 2]) - .045 - a_[j, 2]) * t
        for i in range(40):
            o, v = Vector((*c, z[i])), Vector((*d[j], 0))
            h, y = (b.ray_cast(o + v * w, v * x)[0] for b, w, x in ((manta, .5, -1), (rom, 0, 1)))
            r = r0[j] + (.06 - r0[j] if h is None else np.linalg.norm(np.array(h)[:2] - c) + .006 - r0[j]) * K.sd(0, .75, t[i])
            if h is not None and i:
                r = max(r, np.linalg.norm(np.array(h)[:2] - c) + .004)
            if y is not None and i:
                r = min(r, np.linalg.norm(np.array(y)[:2] - c) - .011)
            P[i, j] = [*(c + d[j] * r), z[i]]
    P[1:] = ndi.gaussian_filter(P, (1.0, 1.5, 0), mode="nearest")[1:]
    ga = Grade("gola", "cabeca", P, normais(P), {}, "negro")
    ga.N *= np.sign(-ga.N[..., 1].mean())
    return fu, ga


def tapar_hoje(g, corpo, poses, folga=.004, teto=.030):
    """As faces largas do funil cortam o capuz de hoje entre linha e linha: avança os pontos até ele ficar todo atrás, a andar também."""
    osso = corpo.g.ossos.index("Head")
    capuz = corpo.pano("osso__la/1.38/1.80", "tinta_preta/1.38/1.80", "habito/1.38/1.80", "osso__escapulario/1.38/1.80", "cinza_mortalha__avesso/1.38/1.80")
    vistas = [M.bvh(capuz.posar(corpo.B), capuz.F)]
    for nome, _, B in poses:
        if nome in ("idle-loop", "walk-loop", "run-loop"):                   # trazidas para a cabeça parada
            G = corpo.B[osso] @ np.linalg.inv(B[osso])
            vistas.append(M.bvh(capuz.posar(B) @ G[:3, :3].T + G[:3, 3], capuz.F))
    u = np.array([(x, y) for x in np.linspace(0, 1, 7) for y in np.linspace(0, 1, 7) if x + y <= 1.001])
    u = np.c_[1 - u.sum(1), u]
    for v in ("leve", "cheia"):
        li, co = g.li[v], g.co[v]
        total = 0
        for _ in range(8):
            V_ = g.P[np.ix_(li, co)].reshape(-1, 3)
            q = quadros(li, co)
            q = q[q.max(1) < len(co) * (len(li) - 1)]                        # sem a última faixa, que entra na boca
            falta = np.zeros(len(V_))
            for f in np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]], q[:, [0, 1, 3]], q[:, [1, 2, 3]]]):
                for w, x in zip(u, u @ V_[f]):
                    y = min((h[0][1] for h in (arv.ray_cast(Vector((x[0], -1, x[2])), Vector((0, 1, 0))) for arv in vistas) if h[0] is not None), default=9)
                    if x[1] > y - folga:
                        falta[f] = np.maximum(falta[f], np.minimum(x[1] - y + folga, .01) * (w > .15))
            falta[:len(co)] = 0                                              # a beira do capuz não mexe
            total = max(total, falta.max())
            if falta.max() < .0005:
                break
            d = np.minimum(falta, teto).reshape(len(li), len(co))
            from scipy.interpolate import RegularGridInterpolator as RG
            onde = np.stack(np.meshgrid(np.arange(g.P.shape[0]), np.arange(g.P.shape[1]), indexing="ij"), -1)
            g.P[..., 1] -= RG((li, co), d)(onde)
        print("[manto] funil", v, "passava, mm:", round(total * 1000, 1), "resta", round(falta.max() * 1000, 1), flush=True)


def vertebras(K, c, corpo, manto):
    """Sete vértebras de hoje, no eixo das costas: uma malha só, repetida, cada uma com um tamanho e uma torção."""
    il = sorted([q for q in K.ilhas(c["malhas"]["coluna"]) if len(q[0]) > 60], key=lambda q: -q[0][:, 2].mean())
    ver = []
    for q in il:
        for v in ver:
            if abs(np.mean([p[0][:, 2].mean() for p in v]) - q[0][:, 2].mean()) < .018:
                v.append(q)
                break
        else:
            ver.append([q])
    v = ver[3]
    V_, F_, n = [], [], 0
    for x, f in v:
        V_.append(x)
        F_ += [[i + n for i in t] for t in f]
        n += len(x)
    m = np.vstack(V_)
    cen = (m.max(0) + m.min(0)) / 2
    m = (m - [cen[0], m[:, 1].min(), cen[2]]) * .092 / np.ptp(m[:, 0])
    col = K.V.Colisor().mais(manto.P.reshape(-1, 3), K.F._grade(*manto.P.shape[:2]))
    rg, lug = np.random.default_rng(7), []
    for i, z in enumerate(np.linspace(1.17, .78, 7)):
        hs = [col.raio((K.CX + x, 1.0, z), (0, -1, 0), 1.0)[0] for x in (-.03, -.015, 0, .015, .03)]
        y = max(h[1] for h in hs if h is not None)
        p, q = (col.raio((K.CX, 1.0, z + dz), (0, -1, 0), 1.0)[0] for dz in (.03, -.03))
        R = np.array(K.Matrix.Rotation(np.arctan2(q[1] - p[1], .06), 3, "X")) @ np.array(K.Matrix.Rotation(rg.uniform(-.07, .07), 3, "Y"))
        lug.append((R * rg.uniform(.94, 1.06), np.array([K.CX + rg.uniform(-.002, .002), y - .004, z])))
    i, j = np.unravel_index([np.argmin(((manto.P - t) ** 2).sum(-1)) for _, t in lug], manto.P.shape[:2])
    w = np.stack([peso_em(manto, np.array([a_]), np.array([b_]))[0, 0] for a_, b_ in zip(i, j)])
    return dict(V=m, F=F_, lugares=lug, W=w)


def botas(K, corpo):
    """Bota lisa de cano curto, na T-pose: em cada altura, o contorno do pé que está por dentro, com folga."""
    from scipy.spatial import ConvexHull
    r = []
    f = corpo.faces("pes")
    q = np.unique(corpo.m.F[f])
    for sx, ld in ((1, "Left"), (-1, "Right")):
        v = corpo.m.V[q]
        v = v[v[:, 0] * sx > 0]
        w = corpo.m.V[np.unique(corpo.m.F[corpo.faces("meias")])]
        w = w[(w[:, 0] * sx > 0) & (w[:, 2] < .30)]
        t = np.vstack([v, w])
        n, k = 120, 181
        an = np.linspace(-np.pi, np.pi, k)                                   # 0 = frente; a costura fica atrás
        d = np.stack([np.sin(an), -np.cos(an)], 1)
        torno = w[(w[:, 2] > .12) & (w[:, 2] < .2)].mean(0) if ((w[:, 2] > .12) & (w[:, 2] < .2)).any() else v[v[:, 2] > .08].mean(0)
        c0 = np.array([torno[0], torno[1] - .015])
        zs = np.r_[np.linspace(.250, .105, 45), np.linspace(.103, .012, 60), np.linspace(.0115, .0005, 15)]
        Rr = np.zeros((n, k))
        for i, z in enumerate(zs):
            s = t[(t[:, 2] > z - .008) & (t[:, 2] < z + .016)][:, :2]
            if z < .02:
                s = t[t[:, 2] < .035][:, :2]
            if len(s) < 8:
                Rr[i] = Rr[i - 1]
                continue
            h = s[ConvexHull(s).vertices] - c0
            a_, b_ = h, np.roll(h, -1, 0)
            e = b_ - a_
            den = d[:, None, 0] * e[None, :, 1] - d[:, None, 1] * e[None, :, 0]
            u = (a_[None, :, 0] * e[None, :, 1] - a_[None, :, 1] * e[None, :, 0]) / np.where(np.abs(den) < 1e-9, 1e-9, den)
            x = (a_[None, :, 0] * d[:, None, 1] - a_[None, :, 1] * d[:, None, 0]) / np.where(np.abs(den) < 1e-9, 1e-9, den)
            u = np.where((x >= -1e-6) & (x <= 1 + 1e-6) & (u > 0), u, 0)
            Rr[i] = u.max(1)
        Rr = ndi.gaussian_filter(Rr, (3, 3), mode=("nearest", "wrap")) + .007
        cano = K.sd(.13, .20, zs)[:, None]
        Rr = Rr * (1 - cano) + np.maximum(Rr, Rr.mean(1, keepdims=True) + .003) * cano
        Rr += .0045 * K.sd(.016, .0115, zs)[:, None] - .003 * K.sd(.004, 0, zs)[:, None]                # sola saliente
        Rr += .0025 * np.sin(zs * 170)[:, None] * K.sd(.09, .13, zs)[:, None] * (1 + np.cos(an * 2))[None] / 2
        Rr += .006 * np.exp(-((zs - .243) / .008) ** 2)[:, None]                       # cano debruado
        Rr[:, -1] = Rr[:, 0]
        P = np.stack([c0[0] + d[None, :, 0] * Rr, c0[1] + d[None, :, 1] * Rr, np.broadcast_to(zs[:, None], Rr.shape)], -1)
        frente = P[..., 1].min()
        at = dict(ferro=K.sd(frente + .052, frente + .046, P[..., 1]) * (P[..., 2] > .011) * (P[..., 2] < .10), sola=(P[..., 2] < .0125) * 1.0,
                  debrum=np.exp(-((P[..., 2] - .243) / .008) ** 2))
        g = Grade("bota" + ld[0], "pes", P, normais(P, True), at, "couro_bota")
        g.N *= np.sign((g.N * (P - np.array([*c0, .1]))).sum(-1).mean())
        g.fecha, g.uv_de, g.descanso = True, "bota", True
        lz = lambda *x: [np.abs(zs - y).argmin() / (n - 1) for y in x]  # noqa: E731
        g.passos({"cheia": lz(.25, .243, .235, .20, .165, .13, .105, .09, .076, .062, .048, .034, .022, .0125, .0105, .0005),
                  "leve": lz(.25, .235, .18, .13, .10, .078, .054, .030, .0125, .0005)}, {"cheia": 33, "leve": 21})
        nas_linhas(g, lambda P: corpo.pesos(P, "pes", "meias", pose=False), (6, 9), (1.0, 1.0))
        r.append(g)
    return r


# ==========================================================================
# Malhas
# ==========================================================================
def quadros(li, co, base=0):
    n, k = len(li), len(co)
    q = (np.arange((n - 1) * k).reshape(n - 1, k)[:, :-1]).ravel() + base
    return np.stack([q, q + k, q + k + 1, q + 1], 1)


def malha_da(g, v, corpo, uv=None):
    """(V parada, F, W, uv por canto, normal por ponto, V em T-pose) de uma grade, na versão `v`."""
    li, co = g.li[v], g.co[v]
    P, N = g.P[np.ix_(li, co)], normal_larga(g, li, co)
    W = M.limitar(peso_em(g, li, co).reshape(-1, len(corpo.g.ossos)))
    U = np.stack(np.meshgrid(g.U[co], g.Vv[li]), -1).reshape(-1, 2) if hasattr(g, "U") else np.zeros((len(W), 2))
    V_, N_ = P.reshape(-1, 3), N.reshape(-1, 3)
    q = quadros(li, co)
    a = np.linalg.norm(V_[q[:, 0]] - V_[q[:, 2]], axis=1) < np.linalg.norm(V_[q[:, 1]] - V_[q[:, 3]], axis=1)
    F_ = np.concatenate([np.where(a[:, None], q[:, [0, 1, 2]], q[:, [0, 1, 3]]), np.where(a[:, None], q[:, [0, 2, 3]], q[:, [1, 2, 3]])])
    t = V_[F_]
    frente = g.frente[np.ix_(li, co)].reshape(-1, 3) if hasattr(g, "frente") else N_       # o lado de fora, se a normal pintada for outra
    if (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * frente[F_[:, 0]]).sum() < 0:
        F_ = F_[:, ::-1]
    dentro = np.zeros(len(F_), bool)
    if g.forro:
        x, y = np.meshgrid(co / (g.P.shape[1] - 1), li / (g.P.shape[0] - 1))
        x, y = x.ravel(), y.ravel()
        cx, cy = x[F_].mean(1), y[F_].mean(1)
        lados, linhas = g.forro["colunas"], g.forro.get("linhas", (0, 1))
        s = ((cx < lados[0]) | (cx > lados[1])) if lados != (0, 1) else np.ones(len(F_), bool)
        s |= cy > .93
        s &= (cy > linhas[0]) & (cy < linhas[1])
        beira = np.minimum.reduce([x, 1 - x, 1 - y]) < 1e-6
        f = F_[s][:, ::-1]
        k, inv = np.unique(f, return_inverse=True)
        V2 = V_[k] - N_[k] * np.where(beira[k], .0004, g.forro["esp"] / 1000)[:, None]
        F_ = np.vstack([F_, inv.reshape(-1, 3) + len(V_)])
        U2 = np.zeros((len(k), 2)) if not hasattr(g, "U") else FORRO_UV + np.c_[x[k], y[k]] * .012
        V_, N_, W, U = np.vstack([V_, V2]), np.vstack([N_, -N_[k]]), np.vstack([W, W[k]]), np.vstack([U, U2])
        dentro = np.r_[dentro, np.ones(len(f), bool)]
    if getattr(g, "descanso", False):
        return dict(V=V_, F=F_, W=W, uv=U, N=N_, D=V_, ND=N_, dentro=dentro)
    G = np.einsum("nj,jab->nab", W, corpo.B)
    I = np.linalg.inv(G[:, :3, :3])
    D, ND = np.einsum("nab,nb->na", I, V_ - G[:, :3, 3]), unit(np.einsum("nab,nb->na", I, N_))
    if g.dr is not None:                                                     # o acerto, e as normais da forma acertada
        from scipy.interpolate import RegularGridInterpolator as RG
        d = RG((g.gi, g.gj), g.dr)(np.stack(np.meshgrid(li, co, indexing="ij"), -1)).reshape(-1, 3)
        n0 = len(d)
        D[:n0] += d
        if g.forro:
            D[n0:] += d[k]
        f = F_[~dentro]
        a, b = (np.zeros((n0, 3)) for _ in range(2))
        for x, y in ((D[:n0] - d, a), (D[:n0], b)):
            t = np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]])
            for q in range(3):
                np.add.at(y, f[:, q], t)
        a, b = unit(a), unit(b)
        v = np.cross(a, b)                                                   # roda a normal desenhada o que a malha rodou
        c = (a * b).sum(1)[:, None]
        R = lambda x: unit(x * c + np.cross(v, x) + v * (v * x).sum(1)[:, None] / (1 + np.maximum(c, -.9)))  # noqa: E731
        nd = R(ND[:n0])
        ND = np.vstack([nd, -nd[k]]) if g.forro else nd
        V_ = np.einsum("nab,nb->na", G[:, :3, :3], D) + G[:, :3, 3]
    return dict(V=V_, F=F_, W=W, uv=U, N=N_, D=D, ND=ND, dentro=dentro)


FORRO_UV = np.array([.984, .984])


def normal_larga(g, li, co):
    """Normal nos pontos que ficam, à escala da malha que fica: o resto vai no mapa de relevo."""
    s = (max(np.median(np.diff(li)) * .30, .6), max(np.median(np.diff(co)) * .30, .6))
    N = ndi.gaussian_filter(g.N, (*s, 0), mode=("nearest", "wrap" if g.fecha else "nearest", "nearest"))
    if g.fecha:
        N[:, -1] = N[:, 0]
    return unit(N)[np.ix_(li, co)]


def malha_ossos(o, v, corpo):
    """As sete vértebras, da redução guardada por `reduz_osso`."""
    V_, F_, uv = o["baixa"][v]
    r = []
    for (R, t), w in zip(o["lugares"], o["W"]):
        r.append((V_ @ R.T + t, F_, np.repeat(M.limitar(w[None]), len(V_), 0), uv))
    return r


def reduz_osso(o):
    """Duas reduções da vértebra: a leve sai da cheia, para as duas lerem a mesma imagem."""
    me = bpy.data.meshes.new("v")
    me.from_pydata(o["V"].tolist(), [], [list(map(int, f)) for f in o["F"]])
    ob = bpy.data.objects.new("v", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    r = {}

    def reduz(n):
        t = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        d = ob.modifiers.new("d", "DECIMATE")
        d.ratio, d.use_collapse_triangulate = min(n / t, 1), True
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
            bpy.ops.object.modifier_apply(modifier="d")

    def tira():
        m = ob.data
        m.calc_loop_triangles()
        V_ = np.array([tuple(x.co) for x in m.vertices])
        F_ = np.array([tuple(p.vertices) for p in m.polygons])
        u = np.zeros(len(m.loops) * 2)
        m.uv_layers[0].data.foreach_get("uv", u)
        return V_, F_, u.reshape(-1, 3, 2)
    reduz(380)
    for x in bpy.data.objects:
        x.select_set(x is ob)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.25, island_margin=.02)
    bpy.ops.object.mode_set(mode="OBJECT")
    r["cheia"] = tira()
    reduz(100)
    r["leve"] = tira()
    bpy.data.objects.remove(ob)
    o["baixa"] = r


def contar(r, ossos):
    reduz_osso(ossos)
    corpo = Corpo()
    for v in ("cheia", "leve"):
        n = {}
        for g in r:
            q = len(malha_da(g, v, corpo)["F"])
            n.setdefault(g.peca, {}).setdefault(g.nome, 0)
            n[g.peca][g.nome] += q
        n["peito"]["vertebras"] = 7 * len(ossos["baixa"][v][1])
        print("[manto]", v, {k: sum(x.values()) for k, x in n.items()}, "soma", sum(sum(x.values()) for x in n.values()), n, flush=True)


# ==========================================================================
# Pintura
# ==========================================================================
LADO = {"cheia": dict(cabeca=1024, peito=2048, bracos=1024, pernas=1024, pes=512), "leve": dict(cabeca=512, peito=512, bracos=256, pernas=256, pes=256)}
# largura e altura de cada pedaço na imagem: o que é muito comprido estica-se, para não encolher o resto
DENS = dict(manto=(1, 1.22), romeira=(1, 1.3), capelo=(1.15, 1), beico=(.80, 1.9), abaD=(1, 1.65), abaE=(1, 1.65))
ESPECULAR = dict(cabeca=.3, peito=.35, bracos=.35, pernas=.3, pes=.5)


def arrumar(caixas, borda):
    """Cada caixa (largura, altura em metros) num quadrado de lado 1, com `borda` à volta: a maior escala que cabe. Devolve (x, y, l, a, deitada)."""
    def tenta(e):
        livres = [(0.0, 0.0, 1.0, .964), (0.0, .964, .964, .036)]                # o canto é o preto do avesso
        fica = {}
        for n in sorted(caixas, key=lambda n: -max(caixas[n]) * 1.0 - min(caixas[n])):
            melhor = None
            for d in (False, True):
                l, a = (caixas[n][::-1] if d else caixas[n])
                l, a = l * e + 2 * borda, a * e + 2 * borda
                for i, (x, y, L_, A_) in enumerate(livres):
                    if l <= L_ + 1e-9 and a <= A_ + 1e-9:
                        nota = (min(L_ - l, A_ - a), y, x)
                        if melhor is None or nota < melhor[0]:
                            melhor = (nota, i, x, y, l, a, d)
            if melhor is None:
                return None
            _, _, x, y, l, a, d = melhor
            novas = []
            for X_, Y_, L_, A_ in livres:                                        # caixas livres máximas
                if x >= X_ + L_ - 1e-9 or x + l <= X_ + 1e-9 or y >= Y_ + A_ - 1e-9 or y + a <= Y_ + 1e-9:
                    novas.append((X_, Y_, L_, A_))
                    continue
                novas += [q for q in ((X_, Y_, x - X_, A_), (x + l, Y_, X_ + L_ - x - l, A_), (X_, Y_, L_, y - Y_), (X_, y + a, L_, Y_ + A_ - y - a))
                          if q[2] > 2 * borda and q[3] > 2 * borda]
            livres = [q for i, q in enumerate(novas) if not any(j != i and r[0] <= q[0] + 1e-9 and r[1] <= q[1] + 1e-9 and r[0] + r[2] >= q[0] + q[2] - 1e-9 and
                                                                r[1] + r[3] >= q[1] + q[3] - 1e-9 and (r != q or j < i) for j, r in enumerate(novas))]
            fica[n] = (x + borda, y + borda, l - 2 * borda, a - 2 * borda, d)
        return fica
    lo, hi = .05, 20.0
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if tenta(m) else (lo, m)
    return tenta(lo), lo


def dar_uv(gs, borda, osso=None):
    """UV direito: colunas em U, linhas em V, à escala do comprimento médio."""
    caixas, dono = {}, {}
    for g in gs:
        if g.uv_de in dono:
            continue
        dono[g.uv_de] = g
        du, dv = np.linalg.norm(np.diff(g.P, axis=1), axis=-1).mean(0), np.linalg.norm(np.diff(g.P, axis=0), axis=-1).mean(1)
        g.mu, g.mv = np.r_[0, np.cumsum(du + 1e-9)], np.r_[0, np.cumsum(dv + 1e-9)]
        q = DENS.get(g.uv_de, (g.dens, g.dens))
        caixas[g.uv_de] = (g.mu[-1] * q[0], g.mv[-1] * q[1])
    if osso:
        caixas["vertebra"] = (osso, osso)
    onde, e = arrumar(caixas, borda)
    for g in gs:
        d = dono[g.uv_de]
        x, y, l, a, deitada = onde[g.uv_de]
        u, v = (np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(m)), m / m[-1]) for n, m in ((g.P.shape[1], d.mu), (g.P.shape[0], d.mv)))
        g.deitada = deitada
        g.U, g.Vv = (y + a * u, x + l * v) if deitada else (x + l * u, y + a * (1 - v))
        g.dono = d is g
        if hasattr(g, "folga_uv"):                                            # preto à volta, para as imagens reduzidas não trazerem a cor do vizinho
            g.U, g.Vv = (q.mean() + (q - q.mean()) * g.folga_uv for q in (g.U, g.Vv))
    return onde, e


def uv_da(g, i, j):
    """(U, V) dos pontos nas linhas `i` e colunas `j`."""
    a, b = np.meshgrid(g.U[j], g.Vv[i])
    return np.stack([b, a] if g.deitada else [a, b], -1)


def objeto_da(nome, P, F_, uv, at, mat):
    me = bpy.data.meshes.new(nome)
    me.from_pydata(P.tolist(), [], np.asarray(F_).tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(F_))
    u = me.uv_layers.new(name="UVMap")
    u.data.foreach_set("uv", uv.astype(np.float32).ravel())
    for n, x in at.items():
        me.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", np.asarray(x, np.float32).ravel())
    me.materials.append(bpy.data.materials[mat])
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def couro_bota(K):
    """Couro preto gasto, com biqueira de ferro, sola e cano debruado."""
    s, rgb = K.Nos("couro_bota"), K.rgb
    g = s.faixa(s.no("ShaderNodeRGBToBW", {0: s.foto(K._foto("fabric_leather_02"), .13)}), .02, .30)
    m1, m2 = s.ruido(18, 5), s.ruido(80, 6)
    base = s.mix(s.faixa(m1, .3, .7), rgb("#17161B", .8), rgb("#2A2830", 1.0))
    base = s.mix(.8, base, s.mix(g, (.5, .5, .5, 1), (1.4, 1.4, 1.4, 1)), "MULTIPLY")
    base = s.mix(s.conta("MULTIPLY", s.faixa(m2, .56, .70), .5), base, rgb("#6E6656", .5))
    base = s.mix(s.conta("MULTIPLY", s.at("debrum"), .8), base, rgb("#8F8771", .55))
    f, so = s.at("ferro"), s.at("sola")
    fe = s.mix(s.faixa(m2, .35, .65), rgb("#4C5056", .75), rgb("#6A7078", 1.1))
    base = s.mix(so, s.mix(f, base, fe), rgb("#0E0D10"))
    s.liga(base, s.b.inputs["Base Color"])
    k = s.conta("MULTIPLY", f, s.conta("SUBTRACT", 1.0, so))
    s.liga(s.conta("MULTIPLY", k, .72), s.b.inputs["Metallic"])
    s.liga(s.no("ShaderNodeMix", {0: k, 2: s.faixa(s.conta("ADD", m2, s.conta("MULTIPLY", g, .3)), .3, .9, .80, .58), 3: s.faixa(m2, .3, .7, .36, .56)}, data_type="FLOAT"),
           s.b.inputs["Roughness"])
    s.liga(s.relevo(s.conta("ADD", g, s.conta("MULTIPLY", k, 1.2)), .0012, .8), s.b.inputs["Normal"])


def cozer(ob, px, tipo, img, amostras=1, de=None):
    """Um cozimento do Cycles para dentro de `img` (sem margem: o vazio enche-se depois)."""
    sc = bpy.context.scene
    sc.cycles.samples = amostras
    for m in {m for o in [ob] + ([de] if de else []) for m in o.data.materials}:
        nt = m.node_tree
        n = nt.nodes.get("cozer") or nt.nodes.new("ShaderNodeTexImage")
        n.name, n.image = "cozer", img
        nt.nodes.active = n
    for o in bpy.data.objects:
        o.select_set(o is ob or o is de)
    bpy.context.view_layer.objects.active = ob
    k = dict(use_selected_to_active=True, cage_extrusion=.006, max_ray_distance=.014) if de else {}
    bpy.ops.object.bake(type=tipo, margin=0, use_clear=False, **({"normal_space": "OBJECT"} if tipo == "NORMAL" else {}), **k)


def so_emite(mat, canal):
    """Liga o canal do Principled direto a uma emissão; devolve como desligar."""
    nt = mat.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    sai = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    antes = sai.inputs[0].links[0].from_socket
    e = nt.nodes.new("ShaderNodeEmission")

    def passa(x, y):
        if x.is_linked:
            nt.links.new(x.links[0].from_socket, y)
        else:
            v = x.default_value
            y.default_value = v if not hasattr(y.default_value, "__len__") or hasattr(v, "__len__") else (v, v, v, 1)
    if canal == "emi":
        passa(b.inputs["Emission Color"], e.inputs[0])
        passa(b.inputs["Emission Strength"], e.inputs[1])
    else:
        passa(b.inputs[{"cor": "Base Color", "rug": "Roughness", "met": "Metallic"}[canal]], e.inputs[0])
    nt.links.new(e.outputs[0], sai.inputs[0])

    def volta():
        nt.links.new(antes, sai.inputs[0])
        nt.nodes.remove(e)
    return volta


def ler(img):
    x = np.zeros(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(x)
    return x.reshape(img.size[1], img.size[0], 4)


def grades(a):
    r, ossos = pickle.load(open(a.trab / "formas.pkl", "rb"))
    reduz_osso(ossos)
    escala = {}
    for p in ENCAIXES:
        gs = [g for g in r if g.peca == p]
        escala[p] = dar_uv(gs, .0035 if LADO["leve"][p] == 512 else .006, .16 if p == "peito" else None)
    return r, ossos, escala


def pintar(a):
    K = prancha()
    K.F.cena(types.SimpleNamespace(amostras=8, trab=a.trab))
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    K.pintar()
    desenho().la_do_capuz()
    s = K.Nos("brasa")
    s.b.inputs["Base Color"].default_value, s.b.inputs["Roughness"].default_value = (.0015, .0015, .002, 1), 1
    s.b.inputs["Emission Color"].default_value = K.rgb(K.LUZ)
    s.liga(s.conta("MULTIPLY", s.at("letra"), 1.5), s.b.inputs["Emission Strength"])
    couro_bota(K)
    r, ossos, escala = grades(a)
    corpo = Corpo()
    sc = bpy.context.scene
    sc.render.engine, sc.cycles.device = "CYCLES", "CPU"
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.light_settings.distance = .22
    # a sombra entre peças: o corpo e tudo o que ele veste, na pose parada
    f = np.linalg.norm(np.cross(corpo.X[corpo.m.F[:, 1]] - corpo.X[corpo.m.F[:, 0]], corpo.X[corpo.m.F[:, 2]] - corpo.X[corpo.m.F[:, 0]]), axis=1) > 1e-10
    objeto_da("corpo", corpo.X, corpo.m.F[f], np.zeros((f.sum(), 3, 2)), {}, "forro")
    obs = {}
    for i, g in enumerate(r):
        n, k = g.P.shape[:2]
        nq = np.cross(g.P[1:, :-1] - g.P[:-1, :-1], g.P[:-1, 1:] - g.P[:-1, :-1])
        if (nq * g.N[:-1, :-1]).sum() < 0:
            q = quadros(range(n), range(k))[:, ::-1]
        else:
            q = quadros(range(n), range(k))
        uv = uv_da(g, np.arange(n), np.arange(k)).reshape(-1, 2)[q]
        obs[i] = objeto_da(f"g{i}", g.P.reshape(-1, 3), q, uv, g.at, g.mat)
    # a vértebra do meio: da inteira para a cheia
    R, t = ossos["lugares"][3]
    T_ = np.array([[f[0], f[i], f[i + 1]] for f in ossos["F"] for i in range(1, len(f) - 1)])
    alta = objeto_da("v_alta", ossos["V"] @ R.T + t, T_, np.zeros((len(T_), 3, 2)), {}, "osso_n")
    V_, F_, uv = ossos["baixa"]["cheia"]
    x, y, l, h, _ = escala["peito"][0]["vertebra"]
    baixa = objeto_da("v_baixa", V_ @ R.T + t, F_, uv * [l, h] + [x, y], {}, "osso_n")
    baixa.hide_render = True
    for p in a.pecas:
        px = max(LADO["cheia"][p], 1024)
        t0 = time.time()
        ims = {c: bpy.data.images.new(f"{p}_{c}", px, px, alpha=True, float_buffer=True) for c in ("cor", "rug", "met", "emi", "nrm")}
        ims["ao"] = bpy.data.images.new(f"{p}_ao", px // 2, px // 2, alpha=True, float_buffer=True)
        for im in ims.values():
            im.colorspace_settings.name = "Non-Color"
            im.pixels.foreach_set(np.zeros(len(im.pixels), np.float32))
        alvos = [(obs[i], None) for i, g in enumerate(r) if g.peca == p and g.dono]
        if p == "peito":
            alvos.append((baixa, alta))
        for ob, de in alvos:
            m = ob.data.materials[0]
            for o in bpy.data.objects:
                o.hide_render = o is not ob and o is not de
            for c in ("cor", "rug", "met") + (("emi",) if m.name in ("beico", "brasa") else ()):
                volta = so_emite(m, c)
                cozer(ob, px, "EMIT", ims[c], 2, de)
                volta()
            cozer(ob, px, "NORMAL", ims["nrm"], 1, de)
            for o in bpy.data.objects:
                o.hide_render = o is baixa and ob is not baixa
            cozer(ob, px, "AO", ims["ao"], 16, de)
            print("[manto]", p, ob.name, round(time.time() - t0), "s", flush=True)
        d = {c: ler(im) for c, im in ims.items()}
        d["ao"] = d["ao"].repeat(2, 0).repeat(2, 1)
        ok = d["cor"][..., 3] > .5
        perto = ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True)
        ao = d["ao"][..., 0]
        ao = ndi.gaussian_filter(np.where(ok, ao, 0), 2.0) / np.maximum(ndi.gaussian_filter(ok * 1.0, 2.0), 1e-3)          # poucas amostras
        d["ao"] = np.repeat(ao[..., None], 3, -1)
        d = {c: x[..., :3][perto[0], perto[1]] for c, x in d.items()}
        d["emi"][~(ok | (ndi.distance_transform_edt(~ok) < 6))] = 0
        d["ok"] = ok
        n = px - int(.0335 * px)                                             # o preto do avesso
        rg = np.random.default_rng(1).random((px - n, px - n, 1)) * .4 + .8
        for c, v in (("cor", np.array([.0022, .0022, .0030]) * rg), ("rug", .96), ("met", 0), ("emi", 0), ("ao", .55)):
            d[c][n:, n:] = v
        d["avesso"] = n
        np.savez(a.trab / f"imagem_{p}.npz", **{k: (v.astype(np.float32) if isinstance(v, np.ndarray) and v.dtype != bool else v) for k, v in d.items()})
        for im in ims.values():
            bpy.data.images.remove(im)
        print("[manto] pintura", p, "cheio", round(ok.mean() * 100), "%", flush=True)


# ==========================================================================
# Gravação
# ==========================================================================
def juntar(r, ossos, escala, corpo, p, v):
    """Tudo o que é da peça `p`: T-pose, parada, normais e UV por canto."""
    partes = []
    for g in r:
        if g.peca != p:
            continue
        q = malha_da(g, v, corpo)
        n0 = len(g.li[v]) * len(g.co[v])
        uv = np.zeros((len(q["V"]), 2))
        uv[:n0] = uv_da(g, g.li[v], g.co[v]).reshape(-1, 2)
        uv[n0:] = q["uv"][n0:]
        partes.append((q["D"], q["V"], q["ND"], q["N"], q["F"], q["W"], uv[q["F"]], np.where(q["dentro"], 1, 2 * (g.nome in ("funil", "brasa")))))
    if p == "peito":
        x, y, l, h, _ = escala["peito"][0]["vertebra"]
        for V_, F_, W, uv in malha_ossos(ossos, v, corpo):
            N = alisa_normais(V_, F_)
            I = np.linalg.inv(np.einsum("nj,jab->nab", W, corpo.B))
            D = np.einsum("nab,nb->na", I[:, :3, :3], V_) + I[:, :3, 3]
            partes.append((D, V_, unit(np.einsum("nab,nb->na", I[:, :3, :3], N)), N, F_, W, uv * [l, h] + [x, y], np.zeros(len(F_), int)))
    n = np.cumsum([0] + [len(x[0]) for x in partes])
    D, V_, ND, N, W = (np.concatenate([x[k] for x in partes]) for k in (0, 1, 2, 3, 5))
    F_ = np.concatenate([x[4] + b for x, b in zip(partes, n)])
    uv, dentro = np.concatenate([x[6] for x in partes]), np.concatenate([x[7] for x in partes])
    t = np.linalg.norm(np.cross(D[F_[:, 1]] - D[F_[:, 0]], D[F_[:, 2]] - D[F_[:, 0]]), axis=1) > 1e-11
    return D, V_, ND[F_][t], N[F_][t], F_[t], W, uv[t], dentro[t]


def alisa_normais(V_, F_):
    t = np.cross(V_[F_[:, 1]] - V_[F_[:, 0]], V_[F_[:, 2]] - V_[F_[:, 0]])
    chave = np.unique(np.round(V_, 5), axis=0, return_inverse=True)[1].ravel()
    n = np.zeros((chave.max() + 1, 3))
    for q in range(3):
        np.add.at(n, chave[F_[:, q]], t)
    return unit(n)[chave]


def reduz_img(x, px):
    f = x.shape[0] // px
    return x if f == 1 else x.reshape(px, f, px, f, -1).mean((1, 3))


# Medido na folha, lado a lado: o cozimento lê a trama inteira, que na prancha a câmara já via esbatida, e perde a penugem da lã (sheen), que
# o glTF não leva. Sem isto a lã fica mais azul e mais áspera do que a aprovada.
TRAMA, FIO, AZUL, LINHO = .12, .5, (.83, .735, .67), (.90, .88, .88)


def como_na_prancha(d, gs):
    px = len(d["cor"])
    m = np.zeros((px, px))
    for g in gs:
        x, y = (g.Vv, g.U) if g.deitada else (g.U, g.Vv)
        m[int(y.min() * px):int(np.ceil(y.max() * px)) + 1, int(x.min() * px):int(np.ceil(x.max() * px)) + 1] = 1
    m = m[..., None]
    c = d["cor"]
    azul = np.clip((c[..., 2:] / np.maximum(c[..., :1], 1e-5) - 1.0) / .5, 0, 1)
    so = azul * m                                                             # o fio claro e escuro, só dentro do azul
    esb = np.stack([ndi.gaussian_filter(c[..., i] * so[..., 0], px / 1024 * 1.6) for i in range(3)], -1) / np.maximum(ndi.gaussian_filter(so, (px / 1024 * 1.6,) * 2 + (0,)), 1e-3)
    c = c + so * (esb - c) * (1 - FIO)
    d["cor"] = c * (1 - m) + m * c * (azul * np.array(AZUL) + (1 - azul) * np.array(LINHO))
    n = d["nrm"] * 2 - 1
    s = px / 1024 * 3.6
    largo = np.stack([ndi.gaussian_filter(n[..., i], s) for i in range(3)], -1)
    d["nrm"] = (unit(largo + (n - largo) * (1 - m + m * TRAMA)) + 1) / 2
    return d


def gravar(a):
    r, ossos, escala = grades(a)
    corpo = Corpo()
    doador = M.Glb(L.CHEIA / "cabeca_t1.glb")
    for p in a.pecas:
        d = como_na_prancha(dict(np.load(a.trab / f"imagem_{p}.npz")), [g for g in r if g.peca == p and g.dono and g.mat in ("la_a", "la_c")])
        for v, pasta in (("cheia", a.saida / "glb"), ("leve", a.saida / "glb_leve")):
            px = LADO[v][p]
            D, V_, nd, n, F_, W, uv, dentro = juntar(r, ossos, escala, corpo, p, v)
            escuro, dentro = dentro == 2, dentro > 0
            m = M.Malha(D, F_, W)
            t, s = X.tangentes(M.Malha(V_, F_, W), uv, n)                    # na pose em que a prancha foi desenhada
            H = unit(reduz_img(d["nrm"] * 2 - 1, px))
            nrm = np.tile(np.array([0, 0, 1.0]), (px, px, 1))
            fc, ba = X._raster(uv[~dentro], px)
            fc = np.where(fc >= 0, np.flatnonzero(~dentro)[fc], -1)
            y, x = np.nonzero(fc >= 0)
            f, b = fc[y, x], ba[y, x]
            N_, T_ = (np.einsum("nk,nkj->nj", b, k[f]) for k in (n, t))      # sem normalizar: é o que as placas fazem
            B_ = np.cross(N_, T_) * s[f, 0][:, None]
            h = H[y, x]
            A = np.stack([T_, B_, N_], -1)
            z = unit(np.linalg.solve(A + 1e-9 * np.eye(3), h[..., None])[..., 0])
            z[:, 2] = np.maximum(z[:, 2], .2)
            nrm[y, x] = unit(z)
            vz = fc < 0
            i = ndi.distance_transform_edt(vz, return_distances=True, return_indices=True)
            nrm = np.where((i[0] < 10)[..., None], nrm[i[1][0], i[1][1]], np.array([0, 0, 1.0]))
            if escuro.any():                                                 # sem relevo, para a normal da malha mandar
                nrm[X._raster(uv[escuro], px)[0] >= 0] = [0, 0, 1]
            k = int(d["avesso"]) * px // len(d["nrm"])
            nrm[k:, k:] = [0, 0, 1]
            orm = np.concatenate([reduz_img(d[c][..., :1], px) for c in ("ao", "rug", "met")], -1)
            orm[..., 0] = .25 + .75 * np.clip(orm[..., 0], 0, 1)
            mapas = dict(cor=reduz_img(d["cor"], px), nrm=nrm, orm=orm, emi=reduz_img(d["emi"], px))
            lados = dict(orm=px // 2) if v == "cheia" and px == 2048 else dict(orm=max(px // 2, 256)) if v == "leve" else {}
            x = X.gravar(doador, m, uv, nd, mapas, pasta / f"{p}_manto_t1.glb", f"{p}_manto_t1", ESPECULAR[p], True, lados, (88 if p != "cabeca" else 82, 80, 84, 88) if v == "cheia" else (84, 80, 78, 84))
            print("[manto]", v, p, x, flush=True)


# ==========================================================================
# Folha das peças prontas, com as luzes da prancha
# ==========================================================================
def vestido(a, K, versao, arma="arma_t0"):
    """Corpo, as cinco peças e a arma, com as ações todas, numa cena nova."""
    K.F.cena(a)
    K.F._ceu(K.V.CEU)
    pasta = a.saida / ("glb" if versao == "cheia" else "glb_leve")
    dela = L.CHEIA if versao == "cheia" else L.LEVE
    arm = None
    for c in [dela / "corpo.glb", dela / f"{arma}.glb", *(pasta / f"{e}_manto_t1.glb" for e in ENCAIXES), pathlib.Path(a.acoes)]:
        antes = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(c))
        novos = set(bpy.data.objects) - antes
        arm = arm or next(o for o in novos if o.type == "ARMATURE")
        for o in novos:
            md = next((m for m in o.modifiers if m.type == "ARMATURE"), None) if o.type == "MESH" else None
            if md is None:
                if o is not arm:
                    o.hide_render = True
            elif c == pathlib.Path(a.acoes):
                bpy.data.objects.remove(o)
            else:
                md.object = arm
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)

    def poe(acao, t):
        ac = bpy.data.actions[acao]
        arm.animation_data.action = ac
        if ac.slots:
            arm.animation_data.action_slot = ac.slots[0]
        f = t * bpy.context.scene.render.fps
        bpy.context.scene.frame_set(int(f), subframe=f % 1)
        bpy.context.view_layer.update()
    return poe


def folha(a):
    import math
    from PIL import Image
    K = prancha()
    F = K.F
    quer = lambda v: not a.vistas or v in a.vistas  # noqa: E731
    if not a.montar and any(quer(v) for v in ("frente", "tres", "lado", "costas", "perto", "perto_f")):
        poe = vestido(a, K, "cheia")
        poe("idle-loop", 0)
        for v, az in (("frente", 0), ("tres", 45), ("lado", 90), ("costas", 180)):
            if not quer(v):
                continue
            R = K.luzes(az)
            F._camera(R @ Vector((0, -6, 1.75)), (0, 0, 1.05), escala=2.32)
            F._render(a, f"folha_{v}", 1100, 1500)
        alvo = (-.02, -.20, 1.575)
        for v, az, el in (("perto", -28, 14), ("perto_f", 8, 6)):
            if not quer(v):
                continue
            K.luzes(az, alvo)
            e = math.radians(el)
            d = K.Matrix.Rotation(math.radians(az), 3, "Z") @ Vector((0, -math.cos(e), math.sin(e)))
            F._camera(Vector(alvo) + d * 4, alvo, escala=.70)
            F._render(a, f"folha_{v}", 960, 750)
    if not a.montar and (not a.vistas or any(v.startswith("j_") for v in a.vistas)):
        poe = vestido(a, K, "leve")
        m, b, *_ = F._mat("chao")
        b.inputs["Base Color"].default_value = (.030, .031, .035, 1)
        b.inputs["Roughness"].default_value = .95
        b.inputs["Specular IOR Level"].default_value = .1
        F._objeto("chao", np.array([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], float), [(0, 1, 2, 3)], m)
        for v, az, ac, t in (("j_frente", 0, "idle-loop", 0), ("j_costas", 180, "idle-loop", 0), ("j_corre", 40, "run-loop", .2), ("j_golpe", 35, "attack_3", .35)):
            if not quer(v):
                continue
            poe(ac, t)
            R = K.luzes(az, forca=.85)
            cam = K.camera_jogo(R, 2.30)
            F._render(a, f"folha_{v}", 726, 870)
            bpy.data.objects.remove(cam)
    T_, m = 610, 14
    t = F._fundo(4 * T_ + 5 * m, 1168 + 730 + 740 + 5 * m)
    X_ = [m + i * (T_ + m) for i in range(4)]
    y = m
    for x, v, cx in zip(X_, ("frente", "tres", "lado", "costas"), ((150, 44, 900, 1478), (150, 22, 900, 1456), (175, 22, 925, 1456), (205, 22, 955, 1456))):
        F._cola(t, K.V._corta(F._abre(a, f"folha_{v}", 1100, 1500, brilho=.45), cx, (T_, 1168)), x, y)      # as de corpo inteiro trazem o halo da luz

    def cola(im, x, y, l, h):
        f = max(l / im.size[0], h / im.size[1])
        im = im.resize((math.ceil(im.size[0] * f), math.ceil(im.size[1] * f)), Image.LANCZOS)
        i, j = (im.size[0] - l) // 2, (im.size[1] - h) // 2
        F._cola(t, im.crop((i, j, i + l, j + h)).convert("RGBA"), x, y)
    y += 1168 + m
    for x, v in ((X_[0], "perto"), (X_[2], "perto_f")):
        cola(Image.open(a.trab / f"folha_{v}.png"), x, y, 2 * T_ + m, 730)
    y += 730 + m
    for x, v in zip(X_, ("j_frente", "j_costas", "j_corre", "j_golpe")):
        cola(Image.open(a.trab / f"folha_{v}.png").crop((6, 90, 720, 870)), x, y, T_, 666)
    y += 666 + m
    t.crop((0, 0, t.size[0], y)).convert("RGB").save(AQUI.parent / "conceitos" / "manto_2_modelo.png", optimize=True)
    print("[manto] folha", t.size[0], y, flush=True)


if __name__ == "__main__":
    ap_ = argparse.ArgumentParser()
    ap_.add_argument("--trab", type=pathlib.Path, required=True)
    ap_.add_argument("--acoes", default=AQUI.parent / "acoes" / "venancio_acoes.glb")
    ap_.add_argument("--alivio", type=float, default=.008)
    ap_.add_argument("--junto", type=float, default=1.0)
    ap_.add_argument("--solta", type=float, default=.6)
    ap_.add_argument("--formas", action="store_true")
    ap_.add_argument("--pintar", action="store_true")
    ap_.add_argument("--gravar", action="store_true")
    ap_.add_argument("--folha", action="store_true")
    ap_.add_argument("--amostras", type=int, default=24)
    ap_.add_argument("--vistas", nargs="*", default=(), help="com --folha: só estas fotografias")
    ap_.add_argument("--montar", action="store_true", help="com --folha: só junta as fotografias já feitas")
    ap_.add_argument("--saida", type=pathlib.Path, default=AQUI)
    ap_.add_argument("--pecas", nargs="*", default=ENCAIXES)
    a_ = ap_.parse_args()
    a_.trab = a_.trab.resolve()
    a_.trab.mkdir(parents=True, exist_ok=True)
    if a_.formas:
        formas(a_)
    if a_.pintar:
        pintar(a_)
    if a_.gravar:
        gravar(a_)
    if a_.folha:
        folha(a_)
