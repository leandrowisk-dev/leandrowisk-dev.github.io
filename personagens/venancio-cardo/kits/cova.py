"""Armadura Da Cova (`<encaixe>_cova_t1`): cinco peças por cima do corpo de hoje, um visual só.

    python3 kits/cova.py --trab <pasta> --formas             # superfícies, pesos e malhas (guardadas em <pasta>)
    python3 kits/cova.py --trab <pasta> --pintar             # imagens (idem)
    python3 kits/cova.py --trab <pasta> --gravar             # glb/ e glb_leve/
    python3 kits/cova.py --trab <pasta> --folha              # conceitos/cova_2_modelo.png

Mesmo método do `manto.py`, de onde vêm as grades, os pesos e a gravação: as funções da prancha aprovada (`conceitos/cova.py`) são chamadas
tal e qual, na pose parada, e o que elas fazem fica guardado. Cada peça recebe aí os pesos do pano que tem por baixo e volta à T-pose pela
conta inversa. Cheia e leve saem da mesma superfície e leem o mesmo UV; as cordas são cilindros lisos e a torção vai na imagem.
Medidas em mm, posições em metros, frente = -Y, esquerda dele = +X.
"""
from __future__ import annotations

import argparse
import importlib.util
import math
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

import leve as L  # noqa: E402
import leve_malha as M  # noqa: E402
import leve_textura as X  # noqa: E402
import manto as MT  # noqa: E402

unit = M.unit
ENCAIXES = ("cabeca", "peito", "bracos", "pernas", "pes")
VERSOES = ("cheia", "leve")
LADO = {"cheia": dict(cabeca=1024, peito=1024, bracos=1024, pernas=1024, pes=512), "leve": dict(cabeca=512, peito=512, bracos=512, pernas=512, pes=256)}
TETO = {"cheia": dict(cabeca=5000, peito=14000, bracos=3500, pernas=3500, pes=4500), "leve": dict(cabeca=1850, peito=4950, bracos=1150, pernas=1050, pes=850)}
ESPECULAR = dict(cabeca=.3, peito=.35, bracos=.3, pernas=.35, pes=.35)


def prancha():
    """conceitos/cova.py: tem o mesmo nome deste ficheiro."""
    if "prancha_cova" not in sys.modules:
        e = importlib.util.spec_from_file_location("prancha_cova", AQUI.parent / "conceitos" / "cova.py")
        m = sys.modules["prancha_cova"] = importlib.util.module_from_spec(e)
        e.loader.exec_module(m)
    return sys.modules["prancha_cova"]


# ==========================================================================
# O que a prancha faz
# ==========================================================================
class Apanha:
    """Chama uma função da prancha e guarda, por ordem, cada superfície (V, F, atributos, grade) e cada prego (os números dele)."""

    def __init__(s, K):
        s.K, s.r, s.pregos = K, [], []
        s.era = {k: getattr(K, k) for k in ("malha", "fita", "corda", "cravo", "cabeca", "lingote")}
        for k in s.era:
            setattr(K, k, getattr(s, k))

    def larga(s):
        for k, f in s.era.items():
            setattr(s.K, k, f)
        return s.r

    def malha(s, nome, V_, F_, mat, atrib=None, vivo=50):
        ob = s.era["malha"](nome, V_, F_, mat, atrib, vivo)
        V_ = np.asarray(V_, float)
        at = {k: np.asarray(x, float) for k, x in (atrib or {}).items()}
        s.r.append(types.SimpleNamespace(nome=nome, forma=V_.shape[:-1], V=V_.reshape(-1, 3), F=[tuple(map(int, f)) for f in F_], at=at, mat=mat, tipo="malha", pregos=[], diam=0))
        return ob

    def fita(s, nome, *a, **k):
        ob, q = s.era["fita"](nome, *a, **k)
        s.r[-1].tipo, s.r[-1].forma = "fita", q["topo"].shape[:2]
        return ob, q

    def corda(s, nome, p, diam, mat="corda", fecha_pontas=True):
        ob = s.era["corda"](nome, p, diam, mat, fecha_pontas)
        s.r[-1].tipo, s.r[-1].diam = "corda", diam
        return ob

    def cravo(s, p, d, comp=36.0, base=8.0, giro=0.0, torto=(0, 0, 0)):
        s.pregos.append(("cravo", np.array(p, float), np.array(d, float), comp, base, giro, np.array(torto, float)))
        return s.era["cravo"](p, d, comp, base, giro, torto)

    def cabeca(s, p, n, t, meia=8.0, alto=5.0):
        s.pregos.append(("cabeca", np.array(p, float), np.array(n, float), np.array(t, float), meia, alto))
        return s.era["cabeca"](p, n, t, meia, alto)

    def lingote(s, nome, partes, mat, vivo=25):
        ob = s.era["lingote"](nome, partes, mat, vivo)
        s.r[-1].tipo = "lingote"
        q = "cravo" if any(k in nome for k in ("cravo", "farpa", "nos_ferro")) else "cabeca"
        s.r[-1].pregos = [x for x in s.pregos if x[0] == q]
        s.pregos = [x for x in s.pregos if x[0] != q]
        return ob


def capturar(a):
    """As cinco peças da prancha, na pose parada."""
    K = prancha()
    K.F.cena(types.SimpleNamespace(amostras=8, trab=a.trab))
    c = K.vestir()
    r = {}
    for p, f in K.PECAS.items():
        ap = Apanha(K)
        f(c)
        r[p] = ap.larga()
    return K, c, r


# ==========================================================================
# As três espécies de superfície
# ==========================================================================
class Grade(MT.Grade):
    """Grade com, à parte, a superfície inteira que se pinta (`alta`)."""
    capa = None                                                              # superfície lisa por fora de tudo, para a leve

    def __init__(s, nome, peca, P, N, at, mat, uv_de=None):
        super().__init__(nome, peca, P, N, at, mat)
        s.uv_de, s.alta, s.eixo, s.fontes, s.largo, s.dobra = uv_de or nome, None, None, None, (1.0, 1.0), 1

    def cortes(s):
        return np.round(np.linspace(0, len(s.P) - 1, s.dobra + 1)).astype(int)

    def passos(s, linhas, colunas):
        super().passos(linhas, colunas)
        s.li = {v: np.unique(np.r_[x, s.cortes()]) for v, x in s.li.items()}
        return s

    def malha(s, v, corpo):
        li, co = s.li[v], s.co[v]
        P, N = (s.P if s.capa is None or v == "cheia" else s.capa)[np.ix_(li, co)], MT.normal_larga(s, li, co)
        if s.eixo is not None:                                               # poucos lados encolhem o tubo: engrossa-o até à mesma área
            k = len(co) - 1
            P = s.eixo[li][:, None] + (P - s.eixo[li][:, None]) * math.sqrt(2 * math.pi / (k * math.sin(2 * math.pi / k)))
        W = M.limitar(MT.peso_em(s, li, co).reshape(-1, len(corpo.g.ossos)))
        V_, N_ = P.reshape(-1, 3), N.reshape(-1, 3)
        q = MT.quadros(li, co)
        a = np.linalg.norm(V_[q[:, 0]] - V_[q[:, 2]], axis=1) < np.linalg.norm(V_[q[:, 1]] - V_[q[:, 3]], axis=1)
        F_ = np.concatenate([np.where(a[:, None], q[:, [0, 1, 2]], q[:, [0, 1, 3]]), np.where(a[:, None], q[:, [0, 2, 3]], q[:, [1, 2, 3]])])
        t = V_[F_]
        if (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * N_[F_].mean(1)).sum() < 0:
            F_ = F_[:, ::-1]
        uv = s.uv(li, co, F_, np.tile(np.arange(len(q)) // (len(co) - 1), 2)) if hasattr(s, "caixa") else np.zeros((len(F_), 3, 2))
        d = None
        if s.dr is not None:
            from scipy.interpolate import RegularGridInterpolator as RG
            i, j = np.meshgrid(np.clip(li, s.gi[0], s.gi[-1]), np.clip(co, s.gj[0], s.gj[-1]), indexing="ij")
            d = RG((s.gi, s.gj), s.dr)(np.stack([i, j], -1)).reshape(-1, 3)
        return dict(V=V_, F=F_, W=W, uv=uv, N=N_[F_], d=d)

    def medida(s):
        """Comprimentos médios, para o UV; devolve a caixa (largura, altura) em metros."""
        du, dv = np.linalg.norm(np.diff(s.P, axis=1), axis=-1).mean(0), np.linalg.norm(np.diff(s.P, axis=0), axis=-1).mean(1)
        s.mu, s.mv = np.r_[0, np.cumsum(du + 1e-9)], np.r_[0, np.cumsum(dv + 1e-9)]
        c = np.interp(s.cortes() / (len(s.P) - 1), np.linspace(0, 1, len(s.mv)), s.mv)
        return {f"{s.uv_de}#{i}": (s.mu[-1] * s.largo[0], (c[i + 1] - c[i]) * s.largo[1]) for i in range(s.dobra)}

    def uv(s, li, co, F_, fila):
        """UV por canto; `fila`: a linha de quadrados de cada face, que diz em que bocado da tira ela está."""
        d = s.dono
        n, k = s.P.shape[:2]
        no = lambda x, m, t: np.interp(np.asarray(x) / (t - 1), np.linspace(0, 1, len(m)), m / m[-1])  # noqa: E731
        u, v, c = no(co, d.mu, k), no(li, d.mv, n), no(s.cortes(), d.mv, n)
        b = np.clip(np.searchsorted(s.cortes(), np.asarray(li)[fila], "right") - 1, 0, s.dobra - 1)
        k = len(co)
        r = np.zeros(F_.shape + (2,))
        for i in range(s.dobra):
            f = b == i
            r[f] = no_atlas(s.caixa[f"{s.uv_de}#{i}"], u[F_[f] % k], (v[F_[f] // k] - c[i]) / (c[i + 1] - c[i]))
        return r

    def objeto(s):
        """A superfície inteira, já com o UV, para pintar."""
        P = s.P if s.alta is None else s.alta
        n, k = P.shape[:2]
        q = MT.quadros(range(n), range(k))
        nq = np.cross(P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1]).reshape(-1, 3)
        if (nq * s.N[:-1, :-1].reshape(-1, 3)).sum() < 0:
            q = q[:, ::-1]
        return objeto(s.nome, P.reshape(-1, 3), q, s.uv(np.arange(n), np.arange(k), q, np.arange(len(q)) // (k - 1)), s.at, s.mat)


class Disco:
    """Carta: meio capuz visto do lado `s`, de um ponto no meio da cabeça."""
    dens = 1.0

    def __init__(s, meio, lado):
        s.m, s.s = meio, lado

    def uv(s, P):
        d = unit(P - s.m)
        return 2 * np.sin(np.arccos(np.clip(d[:, 0] * s.s, -1, 1)) / 2)[:, None] * .140 * unit(np.stack([d[:, 1] * s.s, d[:, 2]], -1))

    def quais(s, cen, margem):
        return (cen[:, 0] - s.m[0]) * s.s > -.020 * margem + (1e-9 if s.s < 0 else 0)


class Volta:
    """Carta: desenrolada à volta de um eixo `z`; `x` e `y` com as meias medidas dentro. A emenda fica do lado -y."""

    def __init__(s, meio, x, y, z, raio, dens=1.0):
        s.m, s.x, s.y, s.z, s.r, s.dens = meio, x, y, z, raio, dens

    def uv(s, P):
        t = np.arctan2((P - s.m) @ s.x, (P - s.m) @ s.y).reshape(-1, 3)
        t = np.where(np.abs(t - t[:, :1]) > math.pi, t - 2 * math.pi * np.sign(t - t[:, :1]), t)
        return np.c_[t.ravel() * s.r, (P - s.m) @ s.z]

    def quais(s, cen, margem):
        return np.ones(len(cen), bool)


class Plano:
    """Carta: vista de frente, no plano x z."""
    dens = 1.0

    def uv(s, P):
        return np.c_[P[:, 0], P[:, 2]]

    def quais(s, cen, margem):
        return np.ones(len(cen), bool)


class Casco:
    """Superfície solta (capuz, luva): o UV é uma conta sobre o lugar do ponto, por isso serve à inteira e às reduzidas."""

    def __init__(s, nome, peca, V_, F_, at, mat, cartas, pesos):
        s.nome, s.peca, s.V, s.F, s.at, s.mat, s.cartas, s.pesos = nome, peca, V_, F_, at, mat, cartas, pesos
        s.baixa, s.fontes, s.uv_de, s.Wb = {}, None, nome, {}

    def reduzir(s, alvo):
        V_, F_ = s.V, s.F
        for v in VERSOES:
            V_, F_ = reduz(V_, F_, alvo[v])
            s.baixa[v], s.Wb[v] = (V_, F_), M.limitar(s.pesos(V_))
        s.pesos = None
        return s

    def medida(s):
        r = {}
        for i, c in enumerate(s.cartas):
            q = c.uv(s.V[s.F[c.quais(s.V[s.F].mean(1), 1)]].reshape(-1, 3))
            c.a, c.b = q.min(0) - .002, q.max(0) + .002
            r[f"{s.nome}{i}"] = tuple((c.b - c.a) * c.dens)
        return r

    def uv(s, V_, F_, margem=0):
        """[(faces, uv por canto)] por carta."""
        cen, r = V_[F_].mean(1), []
        for i, c in enumerate(s.cartas):
            f = np.flatnonzero(c.quais(cen, margem))
            q = np.clip((c.uv(V_[F_[f]].reshape(-1, 3)) - c.a) / (c.b - c.a), -.02, 1.02)
            r.append((f, no_atlas(s.caixa[f"{s.nome}{i}"], q[:, 0], q[:, 1]).reshape(-1, 3, 2)))
        return r

    def malha(s, v, corpo):
        V_, F_ = s.baixa[v]
        N = MT.alisa_normais(V_, F_)
        uv = np.zeros((len(F_), 3, 2))
        if hasattr(s, "caixa"):
            for f, q in s.uv(V_, F_):
                uv[f] = q
        return dict(V=V_, F=F_, W=s.Wb[v], uv=uv, N=N[F_], d=None)

    def objeto(s):
        V0, F0, at = s.V, s.F, s.at
        if s.fontes and len(F0) > 20000:                                     # a cor vem das peças da prancha: aqui basta o lugar
            (V0, F0), at = reduz(V0, F0, 12000), {}
        p = s.uv(V0, F0, 1)
        F_, uv = np.concatenate([F0[f] for f, _ in p]), np.concatenate([q for _, q in p])
        k = np.concatenate([np.full(len(f), i) for i, (f, _) in enumerate(p)])   # as cartas sobrepõem-se um pouco: cada uma com os seus pontos
        u, inv = np.unique(np.c_[F_.ravel(), np.repeat(k, 3)], axis=0, return_inverse=True)
        return objeto(s.nome, V0[u[:, 0]], inv.reshape(-1, 3), uv, {x: y[u[:, 0]] for x, y in at.items()}, s.mat)


class Duro:
    """Ferragem pequena de faces planas: `faz(v)` -> (V, F, uv 0 a 1 por canto); vai rígida, com o peso do sítio onde está pregada."""

    def __init__(s, nome, peca, faz, ponto, caixa_de, tam):
        s.nome, s.peca, s.faz, s.ponto, s.uv_de, s.tam, s.w, s.dd = nome, peca, {v: faz(v) for v in VERSOES}, np.asarray(ponto, float), caixa_de, tam, None, None
        s.mat, s.fontes = "metal", None

    def medida(s):
        return {s.uv_de: s.tam}

    def malha(s, v, corpo):
        V_, F_, uv = s.faz[v]
        if not len(F_):
            return None
        n = unit(np.cross(V_[F_[:, 1]] - V_[F_[:, 0]], V_[F_[:, 2]] - V_[F_[:, 0]]))
        uv = no_atlas(s.caixa[s.uv_de], uv[..., 0], uv[..., 1]) if hasattr(s, "caixa") else uv
        return dict(V=V_, F=F_, W=np.repeat(M.limitar(s.w[None]), len(V_), 0), uv=uv, N=np.repeat(n[:, None], 3, 1), d=None if s.dd is None else np.repeat(s.dd[None], len(V_), 0))

    def objeto(s):
        """Uma chapinha com a cor do ferro: as faces todas leem dela."""
        l, a = s.tam
        g = np.stack(np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 9)), -1)
        P = np.concatenate([g * [l, a], np.zeros((9, 9, 1))], -1) + np.array([2.0, 1, 3])
        q = MT.quadros(range(9), range(9))
        return objeto(s.nome, P.reshape(-1, 3), q, no_atlas(s.caixa[s.uv_de], g[..., 0], g[..., 1]).reshape(-1, 2)[q], {}, s.mat)


def no_atlas(cx, u, v):
    x, y, l, a, deitada = cx
    return np.stack([x + l * v, y + a * u] if deitada else [x + l * u, y + a * (1 - v)], -1)


def objeto(nome, P, F_, uv, at, mat):
    """Como `manto.objeto_da`, mas aceita atributos vetoriais (o fio da corda)."""
    vet = {k: x for k, x in at.items() if np.asarray(x).ndim and np.asarray(x).size == 3 * len(P)}
    ob = MT.objeto_da(nome, P, F_, uv, {k: x for k, x in at.items() if k not in vet}, mat)
    for k, x in vet.items():
        ob.data.attributes.new(k, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(x, np.float32).ravel())
    return ob


def reduz(V_, F_, alvo):
    me = bpy.data.meshes.new("r")
    me.from_pydata(V_.tolist(), [], F_.tolist())
    ob = bpy.data.objects.new("r", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    d = ob.modifiers.new("d", "DECIMATE")
    d.ratio, d.use_collapse_triangulate = min(alvo / len(F_), 1), True
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier="d")
    V2, F2 = np.array([tuple(v.co) for v in ob.data.vertices]), np.array([tuple(p.vertices) for p in ob.data.polygons])
    bpy.data.objects.remove(ob)
    return V2, F2


# ==========================================================================
# Da prancha para as superfícies
# ==========================================================================
def de_fita(x, peca, uv_de=None):
    """Tira de couro: o cimo da prancha com as beiras viradas para baixo a toda a volta."""
    m, k = x.forma
    T = x.V[:m * k].reshape(m, k, 3)
    r = np.r_[np.arange(k), np.arange(1, m) * k + k - 1, (m - 1) * k + np.arange(k - 2, -1, -1), np.arange(m - 2, 0, -1) * k]
    B = np.zeros((m * k, 3))
    B[r] = x.V[m * k + len(r):]
    B = B.reshape(m, k, 3)
    pad = lambda A: np.pad(A, ((1, 1), (1, 1)) + ((0, 0),) * (A.ndim - 2), mode="edge")  # noqa: E731
    P, Q = pad(T), pad(B)
    for i in (0, -1):
        P[i], P[:, i] = Q[i], Q[:, i]
    at = {q: pad(y[:m * k].reshape(m, k)) for q, y in x.at.items()}
    g = Grade(x.nome, peca, P, MT.normais(P), at, x.mat, uv_de)
    n = MT.normais(T)
    g.N *= np.sign((n * (T - B.reshape(-1, 3)[r].mean(0))).sum(-1).mean() or 1)
    return g


def para_fora(g, d):
    g.N = g.N * np.sign((g.N * d).sum(-1).mean())
    return g


def de_tubo(x, peca, uv_de=None):
    """Tubo ou corda: na malha é um cilindro liso; a corda verdadeira fica para pintar."""
    n, k = x.forma
    A = x.V[:n * k].reshape(n, k, 3)
    c = A.mean(1)
    fe = lambda q: np.concatenate([q, q[:, :1]], 1)  # noqa: E731
    at = {q: fe(y[:n * k].reshape((n, k) + y.shape[1:] if y.shape[0] == n * k else (n, k, -1))) for q, y in x.at.items()}
    raio = np.linalg.norm(A - c[:, None], axis=-1)
    if x.tipo == "corda":
        P = c[:, None] + (A - c[:, None]) / raio[..., None] * (raio.mean(1) * 1.03)[:, None, None]
    else:
        P = A
    g = Grade(x.nome, peca, fe(P), None, at, x.mat, uv_de)
    g.alta, g.eixo, g.fecha = fe(A), c, True
    g.N = MT.normais(g.P, True)
    para_fora(g, g.P - c[:, None])
    return g


def de_malha(x, peca, uv_de=None, fecha=False):
    n, k = x.forma
    P = x.V.reshape(n, k, 3)
    at = {q: y.reshape(n, k) for q, y in x.at.items() if y.size == n * k}
    if fecha:
        P, at = np.concatenate([P, P[:, :1]], 1), {q: np.concatenate([y, y[:, :1]], 1) for q, y in at.items()}
    g = Grade(x.nome, peca, P, MT.normais(P, fecha), at, x.mat, uv_de)
    g.fecha = fecha
    return g


def prego(x, peca):
    """Prego de caixão ou cabeça de prego, dos números que a prancha usou."""
    if x[0] == "cravo":
        _, p, d, comp, base, giro, _ = x
        d = unit(d)
        u = unit(np.cross(d, np.eye(3)[np.abs(d).argmin()]))
        w = np.cross(d, u)
        u, w = u * math.cos(giro) + w * math.sin(giro), w * math.cos(giro) - u * math.sin(giro)

        def faz(v, chapa=True):
            V_, F_, uv = [], [], []
            an = np.arange(4) * math.pi / 2 + math.pi / 4
            niveis = ((-.06, .72), (.45, .50), (1, 0)) if v == "cheia" else ((-.10, .74), (1, 0))
            for (h0, r0), (h1, r1) in zip(niveis, niveis[1:]):
                for i in range(4):
                    e = [u * math.cos(b) + w * math.sin(b) for b in (an[i], an[(i + 1) % 4])]
                    q = [p + (d * h0 * comp + e[0] * r0 * base) / 1000, p + (d * h0 * comp + e[1] * r0 * base) / 1000, p + (d * h1 * comp + e[1] * r1 * base) / 1000,
                         p + (d * h1 * comp + e[0] * r1 * base) / 1000]
                    t = [(.5 - r0 * .6, 1 - max(h0, 0)), (.5 + r0 * .6, 1 - max(h0, 0)), (.5 + r1 * .6, 1 - h1), (.5 - r1 * .6, 1 - h1)]
                    n = len(V_)
                    V_ += q
                    fs = [(0, 1, 2)] + ([(0, 2, 3)] if r1 else [])
                    F_ += [[n + z for z in f] for f in fs]
                    uv += [[t[z] for z in f] for f in fs]
            if v == "cheia" and comp > 20:
                e = np.arange(6) * math.pi / 3
                for (h0, r0), (h1, r1) in zip(((-3, 1.3), (3, .95)), ((3, .95), (3, 0))):
                    for i in range(6):
                        a_, b_ = e[i], e[(i + 1) % 6]
                        pt = lambda h, r, b: p + (d * h + (u * math.cos(b) + w * math.sin(b)) * r * base) / 1000  # noqa: E731
                        n = len(V_)
                        V_ += [pt(h0, r0, a_), pt(h0, r0, b_), pt(h1, r1, b_), pt(h1, r1, a_)]
                        fs = [(0, 1, 2)] + ([(0, 2, 3)] if r1 else [])
                        F_ += [[n + z for z in f] for f in fs]
                        uv += [[((.1, .95), (.9, .95), (.8, .8), (.2, .8))[z] for z in f] for f in fs]
            return np.array(V_), np.array(F_), np.array(uv)
        return Duro("cravo", peca, faz, p, "cravo", (.018, .040))
    _, p, n, t, meia, alto = x
    l_ = np.cross(t, n)

    def faz(v):
        if v == "leve":
            return np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros((0, 3, 2))
        b = np.array([p + (n * -1.5 + (t * i + l_ * j) * meia) / 1000 for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
        c = np.array([p + (n * alto + (t * i + l_ * j) * meia * .34) / 1000 for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
        V_, F_, uv = [], [], []
        q0 = ((0, 1), (1, 1), (.67, .6), (.33, .6))
        for i in range(4):
            j, k = (i + 1) % 4, len(V_)
            V_ += [b[i], b[j], c[j], c[i]]
            F_ += [[k, k + 1, k + 2], [k, k + 2, k + 3]]
            uv += [[q0[0], q0[1], q0[2]], [q0[0], q0[2], q0[3]]]
        k = len(V_)
        V_ += list(c)
        F_ += [[k, k + 1, k + 2], [k, k + 2, k + 3]]
        s_ = ((.35, .55), (.65, .55), (.65, .3), (.35, .3))
        uv += [[s_[0], s_[1], s_[2]], [s_[0], s_[2], s_[3]]]
        V_, F_ = np.array(V_), np.array(F_)
        nf = np.cross(V_[F_[:, 1]] - V_[F_[:, 0]], V_[F_[:, 2]] - V_[F_[:, 0]])
        vira = (nf * (V_[F_].mean(1) - p + n * .004)).sum(1) < 0
        uv = np.array(uv, float)
        F_[vira], uv[vira] = F_[vira][:, ::-1], uv[vira][:, ::-1]
        return V_, F_, uv
    return Duro("cabeca", peca, faz, p, "cravo", (.018, .040))


def ponto(x, larg, meio):
    """Ponto de costura: uma crista de duas águas. Só na cheia; na leve é pintura."""
    n, k = x.forma
    c = x.V[:n * k].reshape(n, k, 3).mean(1)
    fora, t = unit(c.mean(0) - meio), unit(c[-1] - c[0])
    lado = np.cross(t, fora)

    def faz(v):
        if v == "leve":
            return np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros((0, 3, 2))
        V_ = np.array([p + (lado * b * larg + fora * h) / 1000 for p in c[[int(n * .08), n // 2, int(n * .92)]] for b, h in ((-1, -1.2), (0, larg * .9), (1, -1.2))])
        F_ = np.array([q for i in (0, 3) for j in (0, 1) for q in ((i + j, i + j + 1, i + j + 4), (i + j, i + j + 4, i + j + 3))])
        if (np.cross(V_[F_[:, 1]] - V_[F_[:, 0]], V_[F_[:, 2]] - V_[F_[:, 0]]) @ fora).sum() < 0:
            F_ = F_[:, ::-1]
        uv = np.array([(b, a) for a in (0, .5, 1) for b in (0, .5, 1)])
        return V_, F_, uv[F_]
    q = Duro("ponto", "cabeca", faz, c.mean(0), x.mat, (.012, .012))
    q.mat = x.mat
    return q


def emendar(g, sobra=.008, parte=.08):
    """O fim de uma volta entra pelo começo dela: na prancha ficava uma fresta."""
    a, b = (0, len(g.P) - 1) if g.fecha else (1, len(g.P) - 2)
    meio = lambda i: g.P[i, 1:-1].mean(0)  # noqa: E731
    d = meio(a) - meio(b) + unit(meio(a + 4) - meio(a)) * sobra
    k = np.clip((np.linspace(0, 1, len(g.P)) - 1 + parte) / parte, 0, 1)
    k = (k * k * (3 - 2 * k))[:, None, None] * d
    g.P = g.P + k
    if g.alta is not None:
        g.alta, g.eixo = g.alta + k, g.eixo + k[:, 0]
    return g


def linhas_de(g, n, pontas=0.0):
    """`n` posições a passo igual ao longo da grade, mais uma rente a cada ponta."""
    q = np.linspace(0, 1, n)
    return np.unique(np.r_[q, pontas, 1 - pontas]) if pontas else q


def so_miolo(g, n, k):
    """Grade rala para os acertos, sem as beiras viradas."""
    a, b = g.P.shape[:2]
    m = 1 if not g.fecha else 0
    g.gi = np.unique(np.linspace(m, a - 1 - m, n).round().astype(int))
    g.gj = np.unique(np.linspace(m, b - 1 - m, k).round().astype(int))
    g.dr = np.zeros((len(g.gi), len(g.gj), 3))
    return g


# ==========================================================================
# Pesos
# ==========================================================================
CAPUZ = ("osso__la/1.42/1.80",)
OMBROS = ("osso__la/1.0/1.47", "tinta_preta/1.1/1.40", "escapulario", "tunica")
ROUPA = ("osso__la/1.0/1.47", "escapulario", "tunica")                       # o que as peças do peito têm de cobrir em movimento


class Hospede:
    """Pesos e acerto do ponto mais perto de umas grades já pesadas: é o que leva o que está pregado nelas."""

    def __init__(s, *gs):
        from scipy.spatial import cKDTree
        P, W, d = [], [], []
        for g in gs:
            i, j = np.unique(np.linspace(1, g.P.shape[0] - 2, 90).astype(int)), np.unique(np.linspace(1, g.P.shape[1] - 2, 15).astype(int))
            P.append(g.P[np.ix_(i, j)].reshape(-1, 3))
            W.append(MT.peso_em(g, i, j).reshape(len(P[-1]), -1))
            if g.dr is None:
                d.append(np.zeros((len(P[-1]), 3)))
            else:
                from scipy.interpolate import RegularGridInterpolator as RG
                q = np.stack(np.meshgrid(np.clip(i, g.gi[0], g.gi[-1]), np.clip(j, g.gj[0], g.gj[-1]), indexing="ij"), -1)
                d.append(RG((g.gi, g.gj), g.dr)(q).reshape(-1, 3))
        s.a, s.W, s.d = cKDTree(np.concatenate(P)), np.concatenate(W), np.concatenate(d)

    def __call__(s, P, quantos=4):
        r, i = s.a.query(np.asarray(P, float).reshape(-1, 3), k=quantos)
        w = 1 / (r + 1e-4) ** 2
        w /= w.sum(1, keepdims=True)
        return np.einsum("nk,nkj->nj", w, s.W[i]).reshape(np.shape(P)[:-1] + (-1,)), np.einsum("nk,nkj->nj", w, s.d[i]).reshape(np.shape(P))

    def grade(s, g, passo=(9, 5), liso=(1.0, 1.0)):
        MT.nas_linhas(g, lambda P: s(P)[0], passo, liso)
        so_miolo(g, min(12, len(g.P)), min(7, g.P.shape[1]))
        g.dr = s(g.P[np.ix_(g.gi, g.gj)])[1]
        return g

    def rigido(s, p, *gs):
        """Tudo com o peso do ponto `p`."""
        w, d = s(np.asarray(p, float)[None])
        for g in gs:
            if isinstance(g, Duro):
                g.w, g.dd = w[0], d[0]
            else:
                MT.rigido(g, w[0])
                so_miolo(g, 2, 2)
                g.dr[:] = d[0]
        return s


def por_linha(g, conta, passo=6, liso=1.5):
    """O mesmo peso na volta toda de cada linha (um anel continua um anel)."""
    i = np.unique(np.r_[np.arange(0, len(g.P), passo), len(g.P) - 1])
    j = np.linspace(0, g.P.shape[1] - 1, 12).astype(int)
    w = ndi.gaussian_filter1d(conta(g.P[np.ix_(i, j)]).mean(1), liso, axis=0, mode="nearest")
    w = np.repeat((w / w.sum(-1, keepdims=True))[:, None], 2, 1)
    g.wi, g.wj, g.Wr = i, np.array([0, g.P.shape[1] - 1]), w
    return g


def dobrar(g, n):
    """O UV de uma tira muito comprida parte-se em `n` bocados lado a lado."""
    g.dobra = n
    return g


# ==========================================================================
# As cinco peças
# ==========================================================================
def formas(a):
    K, c, tudo = capturar(a)
    a.tudo = tudo
    corpo = MT.Corpo()
    corpo.magro = MT.Corpo(L.LEVE / "corpo.glb")
    poses = MT.Acoes(corpo, a.acoes).poses(.25)
    a.finas = MT.Acoes(corpo, a.acoes).poses(.1)
    velho = pathlib.Path(a.trab / "formas.pkl")
    r = pickle.load(open(velho, "rb")) if velho.exists() and set(a.pecas) != set(ENCAIXES) else {}
    for p in a.pecas:
        t = time.time()
        r[p] = globals()["fazer_" + p](K, c, tudo[p], corpo, poses, a)
        print("[cova] forma", p, round(time.time() - t), "s", flush=True)
    pickle.dump(r, open(velho, "wb"))
    contar(r, corpo)


def achar(xs, nome):
    return [x for x in xs if x.nome.split(".")[0] == nome]


def fazer_cabeca(K, c, xs, corpo, poses, a):
    r = []
    do_capuz = lambda P: corpo.pesos(P, *CAPUZ)  # noqa: E731
    ca = np.array(c["ossos"][K.P_ + "Head"][:3, 3]) + np.array([0, -.02, .10])
    x = achar(xs, "casca")[0]
    F_ = np.array(x.F)
    n0 = int(F_.max()) + 1
    V_ = x.V

    casca = Casco("casca", "cabeca", V_[:n0], F_, x.at, "couro", [Disco(ca, 1), Disco(ca, -1)], do_capuz)
    casca.fontes = ("casca", "ponto_g", "cravos_c")
    casca.reduzir(dict(cheia=2100, leve=960))
    r.append(casca)
    g = de_tubo(achar(xs, "beira")[0], "cabeca")
    emendar(g, .004, .03)
    MT.nas_linhas(g, do_capuz, (14, 6), (1.2, .8))
    g.passos(dict(cheia=73, leve=41), dict(cheia=7, leve=5))
    r.append(dobrar(g, 2))
    for x in achar(xs, "laco"):
        g = de_tubo(x, "cabeca", "laco")
        MT.nas_linhas(g, do_capuz, (12, 10), (1.0, 1.0))
        r.append(g.passos(dict(cheia=linhas_de(g, 8, .03), leve=[.02, .28, .5, .72, .98]), dict(cheia=6, leve=4)))
    for x in achar(xs, "ponta_c"):
        g = de_tubo(x, "cabeca", "laco")
        d = np.clip(1 - np.linspace(0, 1, len(g.P)) / .12, 0, 1)[:, None] * .008 * unit(ca - g.eixo)       # nasce de dentro do couro
        g.P, g.alta, g.eixo = g.P + d[:, None], g.alta + d[:, None], g.eixo + d
        MT.nas_linhas(g, do_capuz, (12, 10), (1.0, 1.0))
        r.append(g.passos(dict(cheia=linhas_de(g, 8, .03), leve=[0, .25, .6, .97, 1]), dict(cheia=6, leve=5)))
    for x in achar(xs, "cravos_c")[0].pregos:
        q = prego(x, "cabeca")
        q.w = do_capuz(q.ponto[None])[0]
        r.append(q)
    for nome, larg in (("ponto_g", 2.9), ("ponto_boca", 1.7)):
        for x in achar(xs, nome):
            q = ponto(x, larg, ca)
            q.w = do_capuz(q.ponto[None])[0] if nome == "ponto_g" else corpo.osso("Head")
            r.append(q)
    g = de_fita(achar(xs, "saco")[0], "cabeca")
    g.fontes = ("saco", "ponto_boca")
    MT.rigido(g, corpo.osso("Head"))
    q = corpo.pano("rosto")
    cara = [M.bvh(q.posar(corpo.B), q.F)]
    h = np.zeros(g.P.shape[:2])
    for i in range(0, g.P.shape[0], 4):                                      # o nariz fica por baixo
        for j in range(0, g.P.shape[1], 4):
            for q in cara:
                x = q.ray_cast(Vector(g.P[i, j] + [0, -.045, 0]), Vector((0, 1, 0)), .08)[0]
                if x is not None and abs(g.P[i, j, 0]) < .05:
                    h[i, j] = max(h[i, j], g.P[i, j, 1] - x[1] + .0035)
    h = np.maximum(ndi.gaussian_filter(ndi.maximum_filter(h, 25), 6), 0)
    g.P[..., 1] -= h
    print("[cova] saco avança mm", round(h.max() * 1000, 1))
    r.append(g.passos(dict(cheia=[0, .01, .2, .4, .6, .8, .99, 1], leve=[.01, .2, .4, .7, .99]), dict(cheia=11, leve=9)))
    return r


def vertebras(K, c, corpo):
    """As da coluna de hoje: uma vértebra só, repetida em cada lugar com o tamanho que lá está; o sacro à parte."""
    o = c["malhas"]["coluna"]
    g = M.Glb(L.CHEIA / "peito_t0.glb")
    m = g.malha()
    m.W = m.W / m.W.sum(1, keepdims=True)
    m = m.faces(m.mat == [x["name"] for x in g.j["materials"]].index("osso"))
    il, cs = m.ilhas(), []
    del o
    for i in np.unique(il):
        q = m.faces(il == i)
        cs.append((q.V.mean(0), q))
    grandes = sorted([x for x in cs if len(x[1].F) > 200], key=lambda x: -x[0][2])
    lug = [dict(ms=[q], c=(q.V.min(0) + q.V.max(0)) / 2, t=np.ptp(q.V, 0)) for _, q in grandes]
    for cen, q in cs:
        if len(q.F) <= 200:
            d = [np.linalg.norm(cen - x["c"]) for x in lug]
            lug[int(np.argmin(d))]["ms"].append(q)
    r = []
    sacro, lug = lug[-1], lug[:-1]
    base = lug[8]                                                            # a do meio serve a todas
    junta = lambda x: M.somar(x["ms"])  # noqa: E731
    for nome, x, onde, alvo in (("vertebra", base, lug, dict(cheia=250, leve=100)), ("sacro", sacro, [sacro], dict(cheia=200, leve=60))):
        q = junta(x)
        q = q.faces(np.flatnonzero(q.normais()[:, 1] > -.12))                # o lado encostado ao pano nunca se vê
        sol = q.solda()                                                      # o .glb parte os pontos nas costuras: junta-os
        p1 = np.unique(sol, return_index=True)[1]
        fs = sol[q.F]
        q = M.Malha(q.V[p1], fs[(fs[:, 0] != fs[:, 1]) & (fs[:, 1] != fs[:, 2]) & (fs[:, 2] != fs[:, 0])], q.W[p1])
        eixo = x["c"]
        cartas = [Plano()]
        for i, y in enumerate(onde):
            w = junta(y).W.mean(0)
            w = w / w.sum()
            k = np.array([y["t"][0] / x["t"][0]] * 2 + [min(y["t"][0] / x["t"][0], y["t"][2] / x["t"][2] * 1.05)])
            z = Osso(nome, "peito", q.V, q.F, eixo, y["c"], k, w, cartas, dono=y is x)
            r.append(z)
        d = r[-len(onde)]
        for v in VERSOES:
            b = (q.V, q.F) if v == "cheia" else d.baixa["cheia"]
            b = reduz(*b, alvo[v])
            for z in r[-len(onde):]:
                z.baixa[v] = b
    return r


class Osso(Casco):
    """Vértebra na T-pose: a mesma malha, posta em cada lugar."""

    def __init__(s, nome, peca, V_, F_, eixo, lugar, escala, w, cartas, dono):
        super().__init__(nome, peca, V_, F_, {}, "osso", cartas, None)
        s.eixo_o, s.lugar, s.escala, s.w, s.fontes = eixo, lugar, escala, w, ("coluna",)
        s.dono_ = dono

    def por(s, V_):
        return (V_ - s.eixo_o) * s.escala + s.lugar

    def malha(s, v, corpo):
        V_, F_ = s.baixa[v]
        N = MT.alisa_normais(V_ * s.escala, F_)
        uv = np.zeros((len(F_), 3, 2))
        if hasattr(s, "caixa"):
            for f, q in s.uv(V_, F_):
                uv[f] = q
        W = np.repeat(M.limitar(s.w[None]), len(V_), 0)
        G = np.einsum("j,jab->ab", W[0], corpo.B)
        D = s.por(V_)
        return dict(V=D @ G[:3, :3].T + G[:3, 3], F=F_, W=W, uv=uv, N=unit(N[F_] @ np.linalg.inv(G[:3, :3])), d=None)

    def objeto(s, corpo):
        """A inteira, posta no lugar dela na pose parada."""
        G = np.einsum("j,jab->ab", s.w, corpo.B)
        ob = super().objeto()
        for q in ob.data.vertices:
            q.co = Vector(G[:3, :3] @ s.por(np.array(q.co)) + G[:3, 3])
        return ob


def fazer_peito(K, c, xs, corpo, poses, a):
    r = []
    o_ = corpo.g.ossos

    def do_pano(P, braco=1.0):
        """Pesos da mozeta sem a cabeça: a gola dela sobe com o capuz, o couro não. `braco`: que parte do braço fica."""
        w = corpo.pesos(P, *OMBROS).copy()
        k = np.ones(len(o_))
        k[o_.index("Head")], k[o_.index("Neck")] = 0, .35
        for ld in ("Left", "Right"):
            k[o_.index(ld + "Arm")] = braco
        v = w * k
        v[..., o_.index("Spine2")] += (w - v).sum(-1)
        return v
    x = achar(a.tudo["cabeca"], "casca")[0]
    capuz = M.bvh(x.V, np.array(x.F))
    tiras = []
    for x in achar(xs, "tira0") + achar(xs, "tira1"):
        g = emendar(de_fita(x, "peito", "tira"), .014)
        MT.nas_linhas(g, lambda P: do_pano(P, .2), (24, 11), (1.6, 1.4))
        so_miolo(g, 40, 5)
        MT.por_fora(g, corpo, poses, ROUPA, .003, 3, teto=.012)
        for i, j in np.ndindex(g.dr.shape[:2]):                              # debaixo do capuz não se empurra: a tira sairia por ele
            p, n = g.P[g.gi[i], g.gj[j]], g.N[g.gi[i], g.gj[len(g.gj) // 2]]
            h = capuz.find_nearest(Vector(p))[3]
            g.dr[i, j] *= .05 if capuz.ray_cast(Vector(p), Vector(n), .07)[0] is not None else np.clip((h - .015) / .035, .05, 1)
        g.dr = ndi.gaussian_filter(g.dr, (.7, .7, 0), mode="nearest")
        if x.nome.startswith("tira1"):                                       # junto ao pescoço a beira de cima ficava em pé quando a cabeça sobe: estreita
            n_ = len(g.P)
            for a_, i in enumerate(g.gi):
                k = .50 * np.clip(min((i / n_ - .47) / .08, (.80 - i / n_) / .10), 0, 1)
                meio = g.P[i, g.P.shape[1] // 2]
                G = np.einsum("nj,jab->nab", MT.peso_em(g, [i], g.gj)[0], corpo.B)[:, :3, :3]
                for b_, j in enumerate(g.gj):
                    p = g.P[i, j] + 0.0
                    if j < g.P.shape[1] // 2 and k > 0:
                        g.dr[a_, b_] += np.linalg.inv(G[b_]) @ ((meio - p) * k)
        g.fontes = (x.nome, "cabecas")
        dobrar(g, 3).passos(dict(cheia=49, leve=28), dict(cheia=[0, .016, .17, .5, .83, .984, 1], leve=[0, .016, .5, .984, 1]))
        tiras.append(g)
    r += tiras
    na_tira = Hospede(*tiras)
    # argola, passadores e gancho da frente
    x = achar(xs, "argola")[0]
    g = de_malha(x, "peito", fecha=True)
    fecha_volta(g)
    centro = g.P[:-1, :-1].mean((0, 1))
    g.passos(dict(cheia=29, leve=17), dict(cheia=7, leve=5))
    na_tira.rigido(centro, g)
    r.append(g)
    for x in achar(xs, "passador"):
        g = de_fita(x, "peito", "passador")
        na_tira.grade(g)
        g.fontes = ("passador", "cabecas")
        r.append(g.passos(dict(cheia=[0, .02, .25, .5, .75, .98, 1], leve=[.02, .5, .98]), dict(cheia=[0, .03, .5, .97, 1], leve=[0, .03, .97, 1])))
    ganchos(xs, "gancho_f", r, lambda *g: na_tira.rigido(centro, *g))
    for nome, li in (("fivela", dict(cheia=29, leve=np.array([0, 1, 2, 3, 4, 5, 6, 7, 8]) / 8)), ("fuzilhao", dict(cheia=4, leve=[0, .5, 1]))):
        for i, x in enumerate(achar(xs, nome)):
            g = de_tubo(x, "peito", nome)
            if nome == "fivela":                                             # as quinas arredondadas ficam nas linhas que sobram
                s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g.eixo, axis=0), axis=1))]
                z = np.linalg.norm(g.eixo - g.eixo[:-1].mean(0), axis=1)
                from scipy.signal import argrelmax
                q = np.unique(np.clip(np.concatenate([argrelmax(z, order=6, mode="wrap")[0] + d for d in (-3, 3)]), 0, len(z) - 1))
                li = dict(cheia=29, leve=np.unique(np.r_[0, q, len(z) - 1]) / (len(z) - 1))
                del s
            na_tira.rigido(g.eixo.mean(0), g)
            r.append(g.passos(li, dict(cheia=6, leve=5 if nome == "fivela" else 4)))
    # ombro direito
    telhas = []
    for i in range(3):
        x = achar(xs, f"telha{i}")[0]
        g = de_fita(x, "peito", "telha")
        MT.nas_linhas(g, do_pano, (16, 14), (1.6, 1.6))
        so_miolo(g, 14, 7)
        MT.por_fora(g, corpo, poses, ROUPA, .004, 3, teto=.014)
        g.fontes = (x.nome, "cabecas", "cravo")
        g.passos(dict(cheia=[0, .01, .06, .14, .23, .32, .41, .5, .59, .68, .77, .86, .94, .99, 1], leve=[0, .012, .10, .22, .36, .5, .64, .78, .90, .988, 1]),
                 dict(cheia=[0, .014, .12, .31, .5, .69, .88, .986, 1], leve=[0, .014, .14, .5, .86, .986, 1]))
        telhas.append(g)
    r += telhas
    for x in achar(xs, "cravo"):
        for y in x.pregos:
            q = prego(y, "peito")
            Hospede(*telhas).rigido(q.ponto, q)
            r.append(q)
    na_peca = Hospede(*tiras, *telhas)
    for y in achar(xs, "cabecas")[0].pregos:
        q = prego(y, "peito")
        na_peca.rigido(q.ponto, q)
        r.append(q)
    # ombro esquerdo: a meada segue a capa, toda junta
    meadas = []
    for i in range(5):
        g = de_tubo(achar(xs, f"meada{i}")[0], "peito", "meada")
        por_cima_da_capa(g, corpo, meadas)
        por_linha(g, lambda P: corpo.pesos(P, "osso__la/1.0/1.47", "tinta_preta/1.1/1.40"), 8, 2.0)
        meadas.append(g)
    com = pesos_da_meada(meadas, corpo, a.finas)
    for g, w in zip(meadas, com):
        g.wi, g.Wr = np.linspace(0, len(g.P) - 1, 40).round().astype(int), np.repeat((w / w.sum(-1, keepdims=True))[:, None], 2, 1)
        so_miolo(g, 16, 7)
        MT.por_fora(g, corpo, poses, ROUPA[:1], -.003, 3, teto=.014)
        g.dr = np.repeat(g.dr.mean(1, keepdims=True), g.dr.shape[1], 1)      # a corda anda inteira
        g.passos(dict(cheia=linhas_de(g, 32, .015), leve=linhas_de(g, 17, .02)), dict(cheia=9, leve=6))
    r += meadas
    na_meada = Hospede(*meadas)
    for x in achar(xs, "atadura"):
        g = dobrar(de_tubo(x, "peito", "atadura"), 3)
        na_meada.rigido(g.eixo.mean(0), g)
        r.append(g.passos(dict(cheia=61, leve=33), dict(cheia=6, leve=4)))
    # costas
    x = achar(xs, "no")[0]
    no = de_tubo(x, "peito")
    na_tira.rigido(no.eixo.mean(0) - [0, .02, 0], no)
    r.append(no.passos(dict(cheia=61, leve=33), dict(cheia=9, leve=6)))
    for i, x in enumerate(achar(xs, "ponta")):
        g = de_tubo(x, "peito", "ponta")
        W0 = no.Wr[0, 0]
        por_linha(g, lambda P: corpo.pesos(P, *OMBROS), 8, 2.5)
        q = MT.sd(0, .18, g.wi / g.wi[-1])[:, None, None] if hasattr(MT, "sd") else np.clip(g.wi / g.wi[-1] / .18, 0, 1)[:, None, None]
        g.Wr = W0 * (1 - q) + g.Wr * q
        so_miolo(g, 12, 7)
        MT.por_fora(g, corpo, poses, ROUPA, .001, 3, teto=.02)
        g.dr = np.repeat(g.dr.mean(1, keepdims=True), g.dr.shape[1], 1) + no.dr[0, 0] * (1 - np.clip(g.gi / g.gi[-1] / .18, 0, 1))[:, None, None]
        r.append(g.passos(dict(cheia=linhas_de(g, 19, .03), leve=linhas_de(g, 11, .04)), dict(cheia=8, leve=5)))
        fim = types.SimpleNamespace(w=g.Wr[-1, 0], d=g.dr[-1, 0])

        def liga(*gs, fim=fim):
            for z in gs:
                if isinstance(z, Duro):
                    z.w, z.dd = fim.w, fim.d
                else:
                    so_miolo(MT.rigido(z, fim.w), 2, 2).dr[:] = fim.d
        ganchos(xs, "gancho_c", r, liga, i)
    return r + vertebras(K, c, corpo)


def pesos_da_meada(gs, corpo, acoes, n=40, meio=(.08, -.03, 1.20)):
    """Quando o braço esquerdo sobe, a mozeta dobra-se e engole a corda. Em cada ponto escolhem-se, entre os pesos do pano à volta, os que em
    todas as ações a deixam pousada (5 a 18 mm acima do pano), e misturam-se para não haver saltos."""
    pecas = ("osso__la/1.0/1.47", "tinta_preta/1.1/1.40")
    pano = corpo.pano(*pecas)
    E = [g.eixo[np.linspace(0, len(g.eixo) - 1, n).round().astype(int)] for g in gs]
    cand = np.stack([[corpo.pesos(e + np.array(d) / 1000, *pecas) for e in E] for d in
                     ((0, 0, 0), (-20, 0, 10), (-40, 0, 20), (-60, 0, 30), (20, 0, -10), (0, 30, 0), (0, -30, 0), (-30, 30, 0), (-30, -30, 0), (30, 30, 0), (30, -30, 0), (0, 60, 0), (0, -60, 0))])
    cand = cand.reshape(-1, cand.shape[-1])                                  # candidato x corda x linha
    P = np.tile(np.concatenate(E), (len(cand) // (len(gs) * n), 1))
    G = np.einsum("nj,jab->nab", cand, corpo.B)
    D, N = np.linalg.solve(G[:, :3, :3], (P - G[:, :3, 3])[..., None])[..., 0], np.linalg.solve(G[:, :3, :3], unit(P - np.array(meio))[..., None])[..., 0]
    custo = np.zeros((2, len(P)))
    for _, _, B in acoes:
        arv = M.bvh(pano.posar(B), pano.F)
        G = np.einsum("nj,jab->nab", cand, B)
        X, d = np.einsum("nab,nb->na", G[:, :3, :3], D) + G[:, :3, 3], unit(np.einsum("nab,nb->na", G[:, :3, :3], N))
        h = [arv.ray_cast(Vector(x + y * .06), Vector(-y), .12)[3] for x, y in zip(X, d)]
        h = np.array([60 if q is None else q * 1000 - 60 for q in h])
        q = np.where(h < 6, (6 - h.clip(-25)) * 2, 0) + np.where(h > 18, (h.clip(0, 50) - 18) * .6, 0)
        custo = np.array([custo[0] + q / len(acoes), np.maximum(custo[1], q)])
    c = (custo[0] + .06 * custo[1]).reshape(-1, len(gs), n)
    q = np.exp(-(c - c.min(0)))
    q = ndi.gaussian_filter(q, (0, .5, 1.0), mode="nearest")
    w = np.einsum("kci,kcij->cij", q / q.sum(0), cand.reshape(len(c), len(gs), n, -1))
    print("[cova] meada: custo", c[0].mean().round(2), "->", c.min(0).mean().round(2), flush=True)
    return ndi.gaussian_filter(w, (.5, .8, 0), mode="nearest")


def por_cima_da_capa(g, corpo, antes, meio=(.08, -.03, 1.20), alto=.0085):
    """A prancha não via a barra preta da capa junto ao braço e as últimas cordas passavam por dentro dela: aqui assentam por cima, a par
    da corda anterior."""
    f = corpo.faces("osso__la/1.0/1.47", "tinta_preta/1.1/1.5")
    arvs = [M.bvh(corpo.X, corpo.m.F[f]), M.bvh(corpo.magro.X, corpo.magro.m.F)]
    c, u = g.eixo.copy(), np.linspace(0, 1, len(g.eixo))
    if len(antes) >= 3:                                                      # as duas de baixo: o mesmo desenho da anterior, um passo abaixo
        p, q = (np.stack([np.interp(u, np.linspace(0, 1, len(z.eixo)), z.eixo[:, k]) for k in range(3)], 1) for z in antes[-1:-3:-1])
        passo = ndi.gaussian_filter1d(p - q, len(u) * .08, axis=0, mode="nearest")
        k = np.clip(np.minimum(u, 1 - u) / .14, 0, 1)[:, None]
        c = c * (1 - k) + k * (p + passo * .025 / np.maximum(np.linalg.norm(passo, axis=1, keepdims=True), .012))
    n = unit(c - np.array(meio))
    falta = np.zeros(len(n))
    for i, (p, d) in enumerate(zip(c, n)):
        for arv in arvs:
            h = arv.ray_cast(Vector(p + d * .06), Vector(-d), .12)[0]
            if h is not None:
                falta[i] = max(falta[i], alto - (p - np.array(h)) @ d)
    falta = np.clip(ndi.gaussian_filter1d(ndi.maximum_filter1d(falta, 21), 8, mode="nearest"), 0, .05)
    print("[cova]", g.nome, "sobe mm", round(falta.max() * 1000, 1), flush=True)
    c = ndi.gaussian_filter1d(c + n * falta[:, None], 3, axis=0, mode="nearest") if falta.max() > .003 else c + n * falta[:, None]
    a, b = unit(np.gradient(g.eixo, axis=0)), unit(np.gradient(c, axis=0))   # cada anel roda com a corda, para ela não se espalmar
    v, k = np.cross(a, b), (a * b).sum(1)
    X = np.zeros((len(a), 3, 3))
    X[:, 0, 1], X[:, 0, 2], X[:, 1, 0], X[:, 1, 2], X[:, 2, 0], X[:, 2, 1] = -v[:, 2], v[:, 1], v[:, 2], -v[:, 0], -v[:, 1], v[:, 0]
    R = np.eye(3) + X + X @ X / (1 + np.maximum(k, -.9))[:, None, None]
    g.P, g.alta = (np.einsum("iab,ijb->ija", R, q - g.eixo[:, None]) + c[:, None] for q in (g.P, g.alta))
    g.eixo, g.N = c, np.einsum("iab,ijb->ija", R, g.N)


def fecha_volta(g):
    """Aro: a última linha volta à primeira."""
    g.P, g.N = (np.concatenate([q, q[:1]]) for q in (g.P, g.N))
    g.at = {k: np.concatenate([q, q[:1]]) for k, q in g.at.items()}
    c = g.P[:, :-1].mean(1)
    Q = np.concatenate([g.P[-4:-1], g.P, g.P[1:4]])
    g.N = MT.normais(Q, True)[3:-3]
    para_fora(g, g.P - c[:, None])
    g.eixo = c
    return g


def ganchos(xs, nome, r, liga, i=0):
    """Haste e volta, olhal e farpa."""
    g = de_tubo(achar(xs, nome)[i], "peito", "gancho")
    g.passos(dict(cheia=25, leve=np.array([0, .16, .33, .46, .56, .65, .74, .83, .92, 1])), dict(cheia=8, leve=5))
    o = fecha_volta(de_malha(achar(xs, nome + "_olhal")[i], "peito", "olhal", True))
    o.passos(dict(cheia=17, leve=9), dict(cheia=6, leve=4))
    f = prego(achar(xs, nome + "_farpa")[i].pregos[0], "peito")
    liga(g, o, f)
    r += [g, o, f]


def amaciar(V_, forma, fica=.35):
    """Corda com o relevo dos três fios reduzido a `fica`: enrolada no braço, por inteiro, lê-se como malha de lã."""
    n, k = forma
    A = V_[:n * k].reshape(n, k, 3)
    e = A - A.mean(1, keepdims=True)
    r = np.linalg.norm(e, axis=-1, keepdims=True)
    V_ = V_.copy()
    V_[:n * k] = (A.mean(1, keepdims=True) + e / r * (r.mean(1, keepdims=True) * 1.02 * (1 - fica) + r * fica)).reshape(-1, 3)
    return V_


def manga_de_corda(K, c, xs, ld, corpo, pele, ini):
    """As nove voltas de corda numa só manga: as linhas correm com a corda, para as cristas ficarem inteiras."""
    P_ = K.P_
    cot, pun = c["ossos"][P_ + ld + "ForeArm"][:3, 3], c["ossos"][P_ + ld + "Hand"][:3, 3]
    d = unit(cot - pun)
    u = unit(np.cross(d, [0, 0, 1.0]))
    w = np.cross(d, u)
    x = achar(xs, "voltas_" + ld)[0]
    x.V = amaciar(x.V, x.forma)
    arv = M.bvh(x.V, np.array([[f[0], f[j], f[j + 1]] for f in x.F for j in range(1, len(f) - 1)]))
    D, voltas = 13.0 * .97, 9
    n, k = int((voltas - .5 - ini) * 24) + 2, 97
    y = np.linspace(0, 2 * math.pi, k)
    P = np.zeros((n, k, 3))
    R = np.full((n, k), np.nan)
    e = u * np.cos(y)[:, None] + w * np.sin(y)[:, None]
    for i, t in enumerate(np.linspace(ini, voltas - .5, n)):
        o = pun + d * (6.0 + D * (t + y / (2 * math.pi)))[:, None] / 1000
        P[i] = o
        for j in range(k):
            h = arv.ray_cast(Vector(o[j] + e[j] * .11), Vector(-e[j]), .11)[0]
            if h is not None:
                R[i, j] = (np.array(h) - o[j]) @ e[j]
    ok = ~np.isnan(R)
    R = R[tuple(ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True))]
    R = ndi.gaussian_filter(R, (1.0, 1.5), mode="nearest")
    R = np.maximum(R, ndi.grey_closing(R, (31, 1)) - .0050)                     # o vão entre voltas não precisa de ir ao fundo
    sk = M.bvh(corpo.X, corpo.m.F[corpo.faces(*pele)])
    for i, z in ((0, .0), (-1, .0)):                                         # nas duas bocas a corda fecha contra a pele
        for j in range(k):
            h = sk.ray_cast(Vector(P[i, j] + e[j] * .06), Vector(-e[j]), .06)[0]
            R[i, j] = z + (.024 if h is None else (np.array(h) - P[i, j]) @ e[j])
    R2 = R.copy()
    R2[1:-1] = ndi.gaussian_filter(ndi.maximum_filter(R[1:-1], (25, 5)), (10, 5), mode="nearest") - .0012
    capa = P + e[None] * R2[..., None]
    P += e[None] * R[..., None]
    g = Grade("voltas_" + ld, "bracos", P, MT.normais(P), {}, "corda", "voltas")
    para_fora(g, np.broadcast_to(e[None], P.shape))
    g.fontes, g.capa, g.forma_fonte = ("voltas_" + ld,), capa, x.forma
    return g


def fazer_bracos(K, c, xs, corpo, poses, a):
    from scipy.spatial import cKDTree
    r = []
    aro = achar(xs, "boca_luva")
    for i, ld in enumerate(("Right", "Left")):
        pele = ("mao_d",) if ld == "Right" else ("mao_e",)
        na_pele = lambda P, q=pele: corpo.pesos(P, *q)  # noqa: E731
        P_ = K.P_
        # à esquerda, o terço dá três voltas ao pulso: a corda começa acima delas e a luva acaba antes
        g = manga_de_corda(K, c, xs, ld, corpo, pele, -.5 if ld == "Right" else 1.75)
        por_linha(g, na_pele, 24, 1.5)
        ponta = 1 / (len(g.P) - 1)
        r.append(g.passos(dict(cheia=np.r_[0, np.linspace(ponta, 1 - ponta, 26), 1], leve=np.r_[0, np.linspace(ponta * 4, 1 - ponta * 4, 9), 1]), dict(cheia=15, leve=11)))
        x = achar(xs, "atravessa_" + ld)[0]
        pun, cot = (c["ossos"][P_ + ld + q][:3, 3] for q in ("Hand", "ForeArm"))
        if ld == "Left":
            q = (x.V - pun) @ unit(cot - pun)
            x.V = x.V + np.clip((.100 - q) / .080, 0, 1)[:, None] * .012 * unit(cot - pun)
        g = de_tubo(x, "bracos", "atravessa")
        u, e = np.linspace(0, 1, len(g.P)), unit(cot - pun)
        d = pun - g.eixo
        d = unit(d - (d @ e)[:, None] * e) * (np.clip(1 - np.minimum(u, 1 - u) / .07, 0, 1) * .011)[:, None]      # as pontas metem-se por baixo
        g.P, g.alta, g.eixo = g.P + d[:, None], g.alta + d[:, None], g.eixo + d
        Hospede(r[-1]).grade(g, (20, 10))
        r.append(g.passos(dict(cheia=29, leve=15), dict(cheia=6, leve=4)))
        g = de_malha(aro[i], "bracos", "boca_luva")
        por_linha(para_fora(g, g.P - g.P.mean((0, 1))), na_pele, 9, .3)
        g.Wr[:] = g.Wr.mean(0, keepdims=True)
        r.append(g.passos(dict(cheia=15, leve=11), dict(cheia=7, leve=[1 / 6, .5, 5 / 6])))
        # a luva: na palma fica fina, para a mão fechar no cabo
        x = achar(xs, "luva_" + ld)[0]
        V_, F_ = x.V.copy(), np.array(x.F)
        H = c["ossos"][P_ + ld + "Hand"]
        s = -1 if ld == "Right" else 1
        eixo_p, eixo_d = H[:3, :3] @ np.array([s * .034, .089, .012]) + H[:3, 3], unit(H[:3, 2])
        f = corpo.faces(*pele)
        arv = M.bvh(corpo.X, corpo.m.F[f])
        nf = M.Malha(corpo.X, corpo.m.F[f], corpo.m.W).normais()
        q = [arv.find_nearest(Vector(p)) for p in V_]
        base, nb = np.array([tuple(z[0]) for z in q]), nf[[z[2] for z in q]]
        v = eixo_p + ((base - eixo_p) @ eixo_d)[:, None] * eixo_d - base
        dist = np.linalg.norm(v, axis=1)
        palma = np.clip(((nb * unit(v)).sum(1) - .05) / .35, 0, 1) * np.clip((.062 - dist) / .012, 0, 1)
        off = V_ - base
        esp = np.linalg.norm(off, axis=1)
        alvo = np.minimum(esp, np.clip(dist - .0195, .0014, None))
        V2 = base + off * (1 - palma + palma * alvo / np.maximum(esp, 1e-6))[:, None]
        print("[cova] luva", ld, "palma: pontos", int((palma > .5).sum()), "altura mm antes", round(esp[palma > .5].mean() * 1000, 1), "depois", round(np.linalg.norm(V2 - base, axis=1)[palma > .5].mean() * 1000, 1))
        if ld == "Left":
            cot = c["ossos"][P_ + "LeftForeArm"][:3, 3]
            conta = cKDTree(corpo.X[np.unique(corpo.m.F[corpo.faces("rosario")])])
            livre = np.minimum(-.030 - (V2 - H[:3, 3]) @ unit(cot - H[:3, 3]), conta.query(V2)[0] - .0045) * 1000
            F_ = F_[(livre[F_] > 0).all(1)]
            usa, F_ = np.unique(F_, return_inverse=True)
            F_, V2 = F_.reshape(-1, 3), V2[usa]
            x.at = {k: y[usa] for k, y in x.at.items()}
            x.at["beira"] = np.minimum(x.at["beira"], np.maximum(livre[usa], 0) * 1.6)
            il = M.Malha(V2, F_, V2).ilhas()
            F_ = F_[il == np.bincount(il).argmax()]
        dm = unit(c["ossos"][P_ + ld + "HandMiddle1"][:3, 3] - H[:3, 3])
        lat = unit(np.cross(H[:3, 2], dm))
        cen = V2.mean(0)
        larg = unit(np.cross(dm, lat))
        a_, b_ = np.ptp((V2 - cen) @ larg) / 2, np.ptp((V2 - cen) @ lat) / 2
        print("[cova] luva", ld, "meias medidas", a_, b_)

        lu = Casco("luva_" + ld, "bracos", V2, F_, x.at, "couro", [Volta(cen, larg / a_, lat * s / b_, dm, (a_ + b_) / 2)], na_pele)
        r.append(lu.reduzir(dict(cheia=420, leve=190)))
        for y in achar(xs, "nos_ferro_" + ld)[0].pregos:
            q = prego(y, "bracos")
            q.w = na_pele(q.ponto[None])[0]
            r.append(q)
    return r


def fazer_pernas(K, c, xs, corpo, poses, a):
    r, hosp = [], []
    for i, x in enumerate(achar(xs, "tampa")):
        x.nome = f"tampa{i}"
        g = de_fita(x, "pernas", "tampa")
        g.passos(dict(cheia=[0, .0025, .03, .06, .10, .28, .46, .64, .82, .915, .95, .9975, 1], leve=[0, .0025, .035, .085, .28, .46, .64, .82, .915, .965, .9975, 1]),
                 dict(cheia=[0, .006, .095, .22, .36, .5, .64, .78, .905, .994, 1], leve=[0, .006, .095, .24, .5, .76, .905, .994, 1]))
        rija(g, corpo, a.finas)
        g.fontes = ("tampa" + (".001" if i else ""), "cabecas_j")
        r.append(g)
    na_tampa = Hospede(*r)
    for i, x in enumerate(achar(xs, "tirante")):
        g = de_tubo(x, "pernas", "tirante")
        por_linha(g, lambda P: corpo.pesos(P, "saia", "escapulario", "cinto", "corda"), 10, 1.5)
        s = g.wi / g.wi[-1]
        q = np.clip((s - .12) / .35, 0, 1)[:, None, None]
        w, d = na_tampa(g.eixo[:12].mean(0)[None])
        g.Wr = w[0] * (1 - q) + g.Wr * q
        so_miolo(g, 12, 7)
        MT.por_fora(g, corpo, poses, ("saia", "escapulario"), .002, 3, teto=.03)
        g.dr = np.repeat(g.dr.mean(1, keepdims=True), g.dr.shape[1], 1) * np.clip(g.gi / g.gi[-1] / .15, 0, 1)[:, None, None]
        g.dr += d[0] * (1 - np.clip((g.gi / g.gi[-1] - .12) / .35, 0, 1))[:, None, None]
        r.append(g.passos(dict(cheia=linhas_de(g, 14, .02), leve=linhas_de(g, 9, .03)), dict(cheia=7, leve=5)))
    for y in achar(xs, "cabecas_j")[0].pregos:
        q = prego(y, "pernas")
        na_tampa.rigido(q.ponto, q)
        r.append(q)
    return r


def procrustes(P, Q):
    """O movimento rígido que melhor leva `P` a `Q`: os pontos levados e a rotação (linha @ R)."""
    p, q = P.mean(0), Q.mean(0)
    u, _, v = np.linalg.svd((P - p).T @ (Q - q))
    R = u @ np.diag([1, 1, np.sign(np.linalg.det(u @ v))]) @ v
    return (P - p) @ R + q, R


def rija(g, corpo, acoes, folga=1.0, fora=6.0):
    """A tampa é uma tábua, mas não tem osso só dela. Em cada pose acha-se onde uma tábua a sério pousaria na saia; depois, os pesos que
    melhor lá a levam, com poucos números (três alturas, dois lados), para não ganhar vincos. `folga`: que parte da grossura pode afundar, mm;
    `fora`: quanto se afasta do pano, mm."""
    from scipy.optimize import linprog, nnls
    ii, jj = np.linspace(1, g.P.shape[0] - 2, 11).astype(int), np.linspace(1, g.P.shape[1] - 2, 5).astype(int)
    P = g.P[np.ix_(ii, jj)]
    n = unit(np.cross(P[-1, 2] - P[0, 2], P[5, -1] - P[5, 0]))
    n = n * np.sign(-n[1])
    P0, W = P.reshape(-1, 3), corpo.pesos(P, "saia", "escapulario").reshape(55, -1)
    s, v = (x.ravel() for x in np.meshgrid(np.linspace(0, 1, 11), np.linspace(-1, 1, 5), indexing="ij"))
    A = np.c_[np.ones(55), s, v]
    tpose = lambda w: np.einsum("nab,nb->na", np.linalg.inv(np.einsum("nj,jab->nab", w, corpo.B)[:, :3, :3]), P0 - np.einsum("nj,jab->nab", w, corpo.B)[:, :3, 3])  # noqa: E731
    pano, T_, alvo, peso = corpo.pano("saia", "escapulario"), tpose(W), [], []
    for a, _, B in acoes:
        arv = M.bvh(pano.posar(B), pano.F)
        G = np.einsum("nj,jab->nab", W, B)
        Z, R = procrustes(P0, np.einsum("nab,nb->na", G[:, :3, :3], T_) + G[:, :3, 3])
        for _ in range(3):                                                   # assenta: a menor subida que a põe por cima do pano
            m, alto = n @ R, np.zeros(55)
            for k, x in enumerate(Z - m * .012):
                h = arv.ray_cast(Vector(x + m * .20), Vector(-m), .45)[0]
                alto[k] = -99 if h is None else min((np.array(h) - x) @ m * 1000, 30 if a == "death" else 90)
            r = linprog(np.r_[A.mean(0), .15, .6], A_ub=np.r_[np.c_[-A, np.zeros((55, 2))], [[0, 1, 0, -1, 0], [0, -1, 0, -1, 0], [0, 0, 1, 0, -1], [0, 0, -1, 0, -1]]],
                        b_ub=np.r_[folga - alto, 0, 0, 0, 0], bounds=[(None, None)] * 3 + [(0, None)] * 2)
            Z, R = procrustes(P0, Z + (A @ r.x[:3])[:, None] * m / 1000)
        alvo.append(Z)
        peso.append(.4 if a == "death" else 2.2 if a == "dash" else 1.0)
    alvo, peso = np.array(alvo), np.array(peso)
    cand = [k for k in range(W.shape[1]) if W[:, k].max() > .01]
    y = (v + 1) / 2
    base = np.stack([f * h for f in ((1 - s) ** 2, 2 * s * (1 - s), s ** 2) for h in (1 - y, y)], -1)
    BB, w = np.array([B for _, _, B in acoes])[:, cand], W
    for _ in range(6):
        pos = np.einsum("qjab,pb->qpja", BB[..., :3, :], np.c_[tpose(w), np.ones(55)])
        Q = (np.einsum("qpja,pk->qpajk", pos, base).reshape(len(BB), 165, -1) * peso[:, None, None]).reshape(-1, len(cand) * 6)
        b = (alvo.reshape(len(BB), -1) * peso[:, None]).ravel()
        um = np.tile(np.eye(6), len(cand))
        Lc = np.linalg.cholesky(Q.T @ Q + 3e4 * um.T @ um + 1e-3 * np.eye(Q.shape[1]))
        C = nnls(Lc.T, np.linalg.solve(Lc, Q.T @ b + 3e4 * um.T @ np.ones(6)), maxiter=5000)[0].reshape(len(cand), 6)
        C /= C.sum(0)
        w = np.zeros_like(W)
        w[:, cand] = base @ C.T
        w = M.limitar(w)
    print("[cova]", g.nome, "pesos", {corpo.g.ossos[k]: c.round(2).tolist() for k, c in zip(cand, C) if c.max() > .05}, flush=True)
    g.wi, g.wj, g.Wr = ii, jj, w.reshape(11, 5, -1)
    so_miolo(g, 9, 5)
    q = np.einsum("nj,jab->nab", MT.peso_em(g, g.gi, g.gj).reshape(45, -1), corpo.B)[:, :3, :3]
    g.dr = np.einsum("nab,b->na", np.linalg.inv(q), n * fora / 1000).reshape(g.dr.shape)
    return g


def fazer_pes(K, c, xs, corpo, poses, a):
    r = []
    so = np.array([n in ("LeftFoot", "LeftToeBase", "RightFoot", "RightToeBase") for n in corpo.g.ossos])

    def do_pe(P):
        w = corpo.pesos(P, "pes", "meias") * so
        return w / np.maximum(w.sum(-1, keepdims=True), 1e-6)
    for i in range(2):
        ps = []
        for nome in ("sola", "peito_pe", "bico"):
            x = achar(xs, nome)[i]
            g = de_malha(x, "pes", nome, fecha=nome == "sola")
            c0 = g.P.mean((0, 1)) if nome == "sola" else g.P.mean((0, 1)) - [0, 0, .06]
            para_fora(g, g.P - c0)
            por_linha(g, do_pe, 8, 1.5)
            ps.append(g)
        so_, pe, bi = ps
        so_.fontes = ("sola", "aro")
        pe.fontes = ("peito_pe", "pregos_t")
        lc = lambda *q: [z / 12 for z in q]  # noqa: E731
        so_.passos(dict(cheia=[0, .02, .05, .10, .18, .27, .31, .38, .45, .53, .62, .70, .78, .85, .91, .96, 1], leve=[0, .03, .10, .27, .40, .53, .66, .78, .90, 1]),
                   dict(cheia=lc(0, 1, 3, 4, 5, 6, 7, 9, 10, 12), leve=lc(0, 4, 6, 10)))
        pe.passos(dict(cheia=15, leve=8), dict(cheia=15, leve=9))
        bi.passos(dict(cheia=[0, .12, .25, .4, .55, .7, .82, .92, .975, 1], leve=[0, .25, .5, .72, .9, 1]), dict(cheia=13, leve=9))
        r += ps
        for y in achar(xs, "pregos_t")[i].pregos:
            q = prego(y, "pes")
            q.w = do_pe(q.ponto[None])[0]
            r.append(q)
    r += correias(K, c, corpo, r)
    return r


def correias(K, c, corpo, r):
    """As tiras de pano do tornozelo, as de hoje: só o que o couro não tapa."""
    g = M.Glb(L.CHEIA / "pes_t0.glb")
    m = g.malha()
    m.W = m.W / m.W.sum(1, keepdims=True)
    X_ = m.posar(corpo.B)
    s = []
    for i, z in enumerate((1, -1)):
        pe = r[1 + [k for k, q in enumerate(r) if getattr(q, "nome", "") == "peito_pe"][i] - 1]
        y0 = pe.P[0, 30]
        f = unit((pe.P[-1, 30] - y0) * [1, 1, 0])
        cen = X_[m.F].mean(1)
        fica = (m.V[m.F].mean(1)[:, 0] * z > 0) & (((cen - y0) @ f < .012)) & (cen[:, 2] > .036)
        il = m.ilhas()
        for k in np.unique(il):
            if fica[il == k].sum() < 30:
                fica[il == k] = False
        q = m.faces(np.flatnonzero(fica))
        X2, V2 = q.posar(corpo.B), q.V
        u, inv = np.unique(np.round(X2, 5), axis=0, return_index=True, return_inverse=True)[1:]
        X2, F2 = X2[u], inv.ravel()[q.F]
        F2 = F2[(F2[:, 0] != F2[:, 1]) & (F2[:, 1] != F2[:, 2]) & (F2[:, 2] != F2[:, 0])]
        c0 = X2.mean(0)

        from scipy.spatial import cKDTree
        arv, W = cKDTree(X2), q.W[u]
        co = Casco(f"correia{i}", "pes", X2, F2, {}, "pano_t0", [Volta(c0, np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0]), .045, .7)], lambda P, arv=arv, W=W: W[arv.query(P)[1]])
        co.fontes = ("pes_t0",)
        print("[cova] correia", i, len(F2), "faces")
        s.append(co.reduzir(dict(cheia=min(300, len(F2)), leve=110)))
        del V2
    return s


def contar(r, corpo):
    for v in VERSOES:
        for p in r:
            n = {}
            for g in r[p]:
                q = g.malha(v, corpo)
                n[g.uv_de] = n.get(g.uv_de, 0) + (len(q["F"]) if q else 0)
            print("[cova]", v, p, sum(n.values()), "de", TETO[v][p], n, flush=True)


# ==========================================================================
# Pintura
# ==========================================================================
def arrumar_uv(gs, px):
    """Um lugar na imagem para cada superfície; as que têm o mesmo `uv_de` leem do mesmo."""
    caixas, dono = {}, {}
    for g in gs:
        if g.uv_de not in dono and getattr(g, "dono_", True):
            dono[g.uv_de] = g
            caixas.update(g.medida())
    onde, e = MT.arrumar(caixas, 2.2 / px)
    for g in gs:
        g.caixa, g.dono, g.por_m = onde, dono[g.uv_de], e
        if isinstance(g, Osso):
            g.cartas = g.dono.cartas
    print("[cova] atlas: 1 m vale", round(e, 2), "da imagem;", {k: tuple(np.round(x[2:4], 3)) for k, x in onde.items()}, flush=True)


def carregar(a):
    r = pickle.load(open(a.trab / "formas.pkl", "rb"))
    for p in r:
        arrumar_uv(r[p], LADO["leve"][p])
    return r


def cozer(ob, tipo, img, amostras, fontes):
    bpy.context.scene.cycles.samples = amostras
    for m in {m for o in [ob, *fontes] for m in o.data.materials if m}:
        nt = m.node_tree
        n = nt.nodes.get("cozer") or nt.nodes.new("ShaderNodeTexImage")
        n.name, n.image = "cozer", img
        nt.nodes.active = n
    for o in bpy.data.objects:
        o.select_set(o is ob or o in fontes)
    bpy.context.view_layer.objects.active = ob
    k = dict(use_selected_to_active=True, cage_extrusion=.012, max_ray_distance=.026) if fontes else {}
    bpy.ops.object.bake(type=tipo, margin=0, use_clear=False, **({"normal_space": "OBJECT"} if tipo == "NORMAL" else {}), **k)


def esbater(n, sigma, fica, m):
    """Relevo (0 a 1, no espaço do objeto) com o miúdo reduzido a `fica`, só na máscara."""
    v = n * 2 - 1
    w = np.maximum(ndi.gaussian_filter(m * 1.0, sigma), 1e-3)[..., None]
    largo = np.stack([ndi.gaussian_filter(v[..., i] * m, sigma) for i in range(3)], -1) / w
    return np.where(m[..., None], (unit(largo + (v - largo) * fica) + 1) / 2, n)


# relevo miúdo que fica (a câmara da prancha já o via esbatido), escala dele em mm, e quanto a cor escurece ou clareia
ACERTO = dict(corda=(.22, 1.1, 1.0), corda_luz=(.22, 1.1, 1.0), couro=(.55, .9, 1.0), beira=(.6, .9, 1.0), saco=(.12, 1.2, .85), madeira=(.25, 1.2, 1.15), tampa=(.6, .9, 1.0), osso=(.8, .8, 1.1))


def acertar(d, gs, px):
    """Medido na folha, lado a lado com a prancha."""
    ferro = d["met"][..., 0] > .4
    for g in gs:
        if g.dono is not g or isinstance(g, Duro):
            continue
        for k, (x, y, l, h, _) in g.caixa.items():
            if k.split("#")[0] != g.uv_de and k[:-1] != g.uv_de:
                continue
            m = np.zeros((px, px), bool)
            m[max(int(y * px) - 2, 0):int((y + h) * px) + 3, max(int(x * px) - 2, 0):int((x + l) * px) + 3] = True
            fica, mm, cor = ACERTO.get(g.mat, (1, 1, 1))
            if fica < 1:
                d["nrm"] = esbater(d["nrm"], mm / 1000 * px * g.por_m, fica, m)
            d["cor"][m] *= cor
            if g.mat == "madeira":                                           # o veio, a esta distância, é só um tom
                d["cor"][m & ~ferro] = d["cor"][m & ~ferro].mean(0) * .6 + d["cor"][m & ~ferro] * .4
            if g.uv_de in ("fivela", "fuzilhao"):
                d["cor"][m] *= .34
            if g.uv_de in ("tira", "telha", "passador"):
                d["cor"][m & ferro] *= 2.6                                   # cabeças de prego: na leve são só pintura
            if g.uv_de == "saco":
                d["cor"][m] *= (.35 + .65 * np.clip(d["ao"][m], 0, 1) ** 1.2)


def pintar(a):
    K, c, _ = capturar(a)
    K.pintar()
    K.mat_simples("ponto", "#8C6E4C", "#8C6E4C", 300, .80, .0008)            # na leve o ponto é só pintura: mais claro, para se ler
    r = carregar(a)
    corpo = MT.Corpo()
    sc = bpy.context.scene
    sc.render.engine, sc.cycles.device = "CYCLES", "CPU"
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.light_settings.distance = .22
    c["malhas"]["arma"].hide_render = True
    c["malhas"]["coluna"].name, c["malhas"]["pes"].name = "coluna", "pes_t0"
    for n in {g.mat for gs in r.values() for g in gs} - {m.name for m in bpy.data.materials}:
        bpy.data.materials.new(n)
    velhos = [o for o in bpy.data.objects if o.type == "MESH" and o is not c["malhas"]["arma"]]
    for p in a.pecas:
        px, t0 = 1024, time.time()
        ims = {k: bpy.data.images.new(f"{p}_{k}", px, px, alpha=True, float_buffer=True) for k in ("cor", "rug", "met", "emi", "nrm")}
        ims["ao"] = bpy.data.images.new(f"{p}_ao", px // 2, px // 2, alpha=True, float_buffer=True)
        for im in ims.values():
            im.colorspace_settings.name = "Non-Color"
            im.pixels.foreach_set(np.zeros(len(im.pixels), np.float32))
        for g in r[p]:
            if g.dono is not g:
                continue
            ob = g.objeto(corpo) if isinstance(g, Osso) else g.objeto()
            fontes = [o for o in velhos if g.fontes and o.name.split(".")[0] in {f.split(".")[0] for f in g.fontes}]
            if getattr(g, "forma_fonte", None):
                for o in fontes:
                    q = amaciar(np.array([tuple(z.co) for z in o.data.vertices]), g.forma_fonte)
                    o.data.vertices.foreach_set("co", q.ravel())
                    o.data.update()
            mats = {m for o in ([ob] if not fontes else fontes) for m in o.data.materials if m}
            if fontes and ob.data.materials[0].node_tree is None:
                ob.data.materials[0].use_nodes = True
            for o in velhos:
                o.hide_render = o not in fontes
            for k in ("cor", "rug", "met") + (("emi",) if {m.name for m in mats} & {"tampa", "corda_luz"} else ()):
                volta = [MT.so_emite(m, k) for m in mats]
                cozer(ob, "EMIT", ims[k], 2, fontes)
                for f in volta:
                    f()
            cozer(ob, "NORMAL", ims["nrm"], 1, fontes)
            for o in velhos:
                o.hide_render = not fontes and o.name == g.nome
            if not isinstance(g, Duro):
                cozer(ob, "AO", ims["ao"], 16, fontes)
            bpy.data.objects.remove(ob)
            print("[cova]", p, g.nome, round(time.time() - t0), "s", flush=True)
        d = {k: MT.ler(im) for k, im in ims.items()}
        d["ao"] = d["ao"].repeat(2, 0).repeat(2, 1)
        ok, oa = d["cor"][..., 3] > .5, d["ao"][..., 3] > .5
        perto = ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True)
        ao = np.where(oa, d["ao"][..., 0], 0)
        ao = ndi.gaussian_filter(ao, 2.0) / np.maximum(ndi.gaussian_filter(oa * 1.0, 2.0), 1e-3)
        d["ao"] = np.repeat(np.where(ndi.binary_dilation(oa, iterations=6), ao, 1)[..., None], 3, -1)
        d = {k: x[..., :3][perto[0], perto[1]] for k, x in d.items()}
        d["emi"][~(ok | (ndi.distance_transform_edt(~ok) < 6))] = 0
        acertar(d, r[p], px)
        cx = r[p][0].caixa.get("cravo")
        if cx:                                                               # a chapinha dos pregos: base escura, arestas gastas
            y, x = np.mgrid[:px, :px]
            u, v = ((y + .5) / px, (x + .5) / px) if cx[4] else ((x + .5) / px, (y + .5) / px)
            u, v = ((u - cx[1]) / cx[3], (v - cx[0]) / cx[2]) if cx[4] else ((u - cx[0]) / cx[2], 1 - (v - cx[1]) / cx[3])
            m = (u > -.05) & (u < 1.05) & (v > -.05) & (v < 1.05)
            meia = .44 * np.clip(v, .02, 1)
            q = np.clip((np.abs(u - .5) / meia - .62) / .38, 0, 1) ** 2 * .75 + .55 * np.clip(1 - v / .3, 0, 1)
            f = .30 + .18 * np.clip((1 - v) / .5, 0, 1)
            f = d["cor"].mean(-1) * f * (1 + 1.0 * np.clip(q, 0, 1))
            d["cor"][m] = (f[..., None] * [1.0, .985, .96])[m]
            d["nrm"][m] = [.5, .5, 1.0]
        d["ok"] = ok
        np.savez(a.trab / f"imagem_{p}.npz", **{k: (v if v.dtype == bool else v.astype(np.float32)) for k, v in d.items()})
        for im in ims.values():
            bpy.data.images.remove(im)
        print("[cova] pintura", p, "cheio", round(ok.mean() * 100), "%", flush=True)


# ==========================================================================
# Gravação
# ==========================================================================
def juntar(gs, v, corpo):
    """Tudo o que é de uma peça: T-pose e pose parada, pesos, UV e normais por canto; `dono`: faces donas do pedaço de imagem."""
    r = dict(D=[], V=[], F=[], W=[], uv=[], ND=[], N=[], dono=[], plana=[], de=[])
    n = 0
    for k, g in enumerate(gs):
        q = g.malha(v, corpo)
        if q is None:
            continue
        G = np.einsum("nj,jab->nab", q["W"], corpo.B)
        I = np.linalg.inv(G[:, :3, :3])
        D = np.einsum("nab,nb->na", I, q["V"] - G[:, :3, 3])
        if q["d"] is not None:
            D = D + q["d"]
        V_ = np.einsum("nab,nb->na", G[:, :3, :3], D) + G[:, :3, 3]
        F_ = q["F"]
        t = np.linalg.norm(np.cross(D[F_[:, 1]] - D[F_[:, 0]], D[F_[:, 2]] - D[F_[:, 0]]), axis=1) > 1e-10
        for x, y in (("D", D), ("V", V_), ("F", F_[t] + n), ("W", q["W"]), ("uv", q["uv"][t]), ("ND", unit(np.einsum("mkab,mkb->mka", I[F_], q["N"]))[t]), ("N", q["N"][t]),
                     ("dono", np.full(t.sum(), g.dono is g)), ("plana", np.full(t.sum(), isinstance(g, Duro))), ("de", np.full(t.sum(), k))):
            r[x].append(y)
        n += len(D)
    return types.SimpleNamespace(**{k: np.concatenate(x) for k, x in r.items()})


def gravar(a):
    r = carregar(a)
    corpo = MT.Corpo()
    doador = M.Glb(L.CHEIA / "cabeca_t1.glb")
    soma = {}
    for p in a.pecas:
        d = dict(np.load(a.trab / f"imagem_{p}.npz"))
        for v, pasta in (("cheia", a.saida / "glb"), ("leve", a.saida / "glb_leve")):
            px = LADO[v][p]
            j = juntar(r[p], v, corpo)
            m = M.Malha(j.D, j.F, j.W)
            t, s = X.tangentes(M.Malha(j.V, j.F, j.W), j.uv, j.N)            # na pose em que a prancha foi desenhada
            H = unit(MT.reduz_img(d["nrm"] * 2 - 1, px))
            nrm = np.tile(np.array([0, 0, 1.0]), (px, px, 1))
            quais = np.flatnonzero(j.dono & ~j.plana)
            fc, ba = X._raster(j.uv[quais], px)
            y, x = np.nonzero(fc >= 0)
            f, b = quais[fc[y, x]], ba[y, x]
            N_, T_ = (np.einsum("nk,nkj->nj", b, k[f]) for k in (j.N, t))
            B_ = np.cross(N_, T_) * s[f, 0][:, None]
            z = unit(np.linalg.solve(np.stack([T_, B_, N_], -1) + 1e-9 * np.eye(3), H[y, x][..., None])[..., 0])
            z[:, 2] = np.maximum(z[:, 2], .2)
            nrm[y, x] = unit(z)
            i = ndi.distance_transform_edt(fc < 0, return_distances=True, return_indices=True)
            nrm = np.where((i[0] < 8)[..., None], nrm[i[1][0], i[1][1]], np.array([0, 0, 1.0]))
            orm = np.concatenate([MT.reduz_img(d[c][..., :1], px) for c in ("ao", "rug", "met")], -1)
            orm[..., 0] = .25 + .75 * np.clip(orm[..., 0], 0, 1)
            mapas = dict(cor=MT.reduz_img(d["cor"], px), nrm=nrm, orm=orm, emi=MT.reduz_img(d["emi"], px))
            x = X.gravar(doador, m, j.uv, j.ND, mapas, pasta / f"{p}_cova_t1.glb", f"{p}_cova_t1", ESPECULAR[p], True, dict(orm=max(px // 2, 256), emi=max(px // 2, 256)) if v == "leve" else {},
                         (88, 80, 84, 88) if v == "cheia" else (84, 80, 78, 84))
            soma[v] = [q + w for q, w in zip(soma.get(v, (0, 0)), (x["tris"], x["kB"]))]
            print("[cova]", v, p, x, flush=True)
    print("[cova] soma (triângulos, KB)", soma, flush=True)


# ==========================================================================
# Folha: a prancha aprovada (moldura clara) ao lado das peças prontas, com as mesmas luzes e câmeras
# ==========================================================================
CORPO = (("frente", 0), ("lado", -38), ("costas", 180))
JOGO = (("j_frente", 0, "idle-loop", 0), ("j_costas", 180, "idle-loop", 0), ("j_corre", 40, "run-loop", .2), ("j_golpe", 35, "attack_3", .35))


def vestido(a, K, versao, arma="arma_t0"):
    """Corpo, as cinco peças e a arma, com as ações todas, numa cena nova. Devolve quem põe a pose e os objetos por peça."""
    K.F.cena(a)
    K.F._ceu(K.CEU)
    pasta, dela = (a.saida / "glb", L.CHEIA) if versao == "cheia" else (a.saida / "glb_leve", L.LEVE)
    arm, obs = None, {}
    for c in [dela / "corpo.glb", dela / f"{arma}.glb", *(pasta / f"{e}_cova_t1.glb" for e in ENCAIXES), pathlib.Path(a.acoes)]:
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
                obs[c.stem.split("_")[0]] = o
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
    return poe, obs


def folha(a):
    from PIL import Image, ImageDraw
    K = prancha()
    F = K.F
    quer = lambda v: not a.vistas or v in a.vistas  # noqa: E731
    if not a.montar and any(quer(v) for v in [x[0] for x in CORPO] + list(K.PERTO)):
        poe, obs = vestido(a, K, "cheia")
        poe("idle-loop", 0)
        for v, az in CORPO:
            if quer(v):
                R = K.luzes(az)
                F._camera(R @ Vector((0, -6, 1.75)), (0, 0, 1.05), escala=2.32)
                F._render(a, f"folha_{v}", 1000, 1500)
        for k, (alvo, az, el, larg, (x, y)) in K.PERTO.items():
            if not quer(k):
                continue
            for q, o in obs.items():
                o.hide_render = (k == "pes" and q != "pes") or (q == "arma" and k[:6] == "cabeca")
            K.luzes(az, alvo)
            e = math.radians(el)
            d = K.Matrix.Rotation(math.radians(az), 3, "Z") @ Vector((0, -math.cos(e), math.sin(e)))
            F._camera(Vector(alvo) + d * 4, alvo, escala=larg)
            F._render(a, f"folha_{k}", x, y)
        for o in obs.values():
            o.hide_render = False
    if not a.montar and any(quer(v[0]) for v in JOGO):
        poe, _ = vestido(a, K, "leve")
        m, b, *_ = F._mat("chao")
        b.inputs["Base Color"].default_value = (.030, .031, .035, 1)
        b.inputs["Roughness"].default_value = .95
        b.inputs["Specular IOR Level"].default_value = .1
        F._objeto("chao", np.array([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], float), [(0, 1, 2, 3)], m)
        for v, az, ac, t in JOGO:
            if not quer(v):
                continue
            poe(ac, t)
            R = K.luzes(az, forca=.85)
            alvo, el = Vector((0, 0, .9)), math.radians(42)
            cam = F._camera(alvo + R @ Vector((0, -math.cos(el), math.sin(el))) * 14, alvo, fov=2 * math.atan(2.2 / 2 / 14))
            cam.data.shift_y = .08
            F._render(a, f"folha_{v}", 980, 1120)
            cam.data.angle_y = 2 * math.atan(math.tan(math.radians(16)) * 236 / 720)
            F._render(a, f"folha_real_{v}", 206, 236)
            bpy.data.objects.remove(cam)
    velha = Image.open(AQUI.parent / "conceitos" / "cova_1_conjunto.png").convert("RGB")
    m, W_ = 14, 2400
    t = F._fundo(W_, 5000)
    d = ImageDraw.Draw(t)

    def cola(im, x, y, l, h, prancha_=False):
        if isinstance(im, str):
            i = F._abre(a, f"folha_{im}", *Image.open(a.trab / f"folha_{im}.png").size, brilho=.5)
            cx = CORTE.get(im, (0, 0, *i.size))
            f = max(l / (cx[2] - cx[0]), h / (cx[3] - cx[1]))
            L_, A_ = l / f, h / f
            x0, y0 = (cx[0] + cx[2] - L_) / 2, (cx[1] + cx[3] - A_) / 2
            F._cola(t, K._corta(i, (round(x0), round(y0), round(x0 + L_), round(y0 + A_)), (l, h)), x, y)
            return
        f = max(l / im.size[0], h / im.size[1])
        im = im.resize((math.ceil(im.size[0] * f), math.ceil(im.size[1] * f)), Image.LANCZOS)
        i, j = (im.size[0] - l) // 2, (im.size[1] - h) // 2
        F._cola(t, im.crop((i, j, i + l, j + h)).convert("RGBA"), x, y)
        if prancha_:
            d.rectangle((x, y, x + l - 1, y + h - 1), outline=(214, 202, 168), width=5)

    def fila(y, h, pares, sobra=0):
        """Pares prancha | modelo, todos com a mesma altura."""
        soma = sum(2 * p[2] for p in pares)
        x, f = m, (W_ - m * (2 * len(pares) + 1)) / soma
        for caixa, nome, larg in pares:
            l = int(larg * f)
            cola(velha.crop(caixa), x, y, l, h, True)
            cola(nome, x + l + m, y, l, h)
            x += 2 * (l + m)
        return y + h + m
    y = fila(m, 822, [(PR[k], k, 1.0) for k, _ in CORPO])
    y = fila(y, 585, [(PR["cabeca"], "cabeca", 1), (PR["cabeca_c"], "cabeca_c", 1)])
    y = fila(y, 350, [(PR["peito"], "peito", 1), (PR["peito_c"], "peito_c", 1)])
    y = fila(y, 330, [(PR[k], k, 1) for k in ("pernas", "bracos", "pes")])
    x0, l, h = m, 386, 546
    cola(velha.crop(PR["j_frente"]), x0, y, l, h, True)
    cola("j_frente", x0 + l + m, y, l, h)
    cola(velha.crop(PR["j_costas"]), x0 + 2 * (l + m), y, l, h, True)
    cola("j_costas", x0 + 3 * (l + m), y, l, h)
    cola("j_corre", x0 + 4 * (l + m), y, l, h)
    cola("j_golpe", x0 + 5 * (l + m), y, l, h)
    y += h + m
    x = m
    for v in JOGO:                                                           # no tamanho do jogo, sem ampliar
        F._cola(t, Image.open(a.trab / f"folha_real_{v[0]}.png").convert("RGBA"), x, y)
        x += 206 + m
    y += 236 + m
    t.crop((0, 0, W_, y)).convert("RGB").save(AQUI.parent / "conceitos" / "cova_2_modelo.png" if a.saida == AQUI else a.trab / "cova_2_modelo.png", optimize=True)
    print("[cova] folha", W_, y, flush=True)


# onde está cada fotografia na prancha aprovada
PR = dict(frente=(11, 160, 656, 1506), lado=(677, 160, 1322, 1506), costas=(1343, 160, 1988, 1506), cabeca=(24, 2414, 556, 2946), cabeca_c=(584, 2414, 1116, 2946), peito=(24, 2974, 986, 3538),
          peito_c=(1014, 2974, 1976, 3538), pernas=(24, 3814, 656, 4344), bracos=(684, 3814, 1316, 4344), pes=(1344, 3814, 1976, 4344), j_frente=(20, 1622, 536, 2352), j_costas=(546, 1622, 1062, 2352))
# o mesmo corte nas fotografias daqui
CORTE = dict(frente=(80, 15, 770, 1455), lado=(160, 15, 850, 1455), costas=(235, 15, 925, 1455), j_frente=(85, 45, 827, 1095), j_costas=(165, 45, 907, 1095), j_corre=(120, 45, 862, 1095),
             j_golpe=(120, 45, 862, 1095))


if __name__ == "__main__":
    ap_ = argparse.ArgumentParser()
    ap_.add_argument("--trab", type=pathlib.Path, required=True)
    ap_.add_argument("--acoes", default=AQUI.parent / "acoes" / "venancio_acoes.glb")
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
