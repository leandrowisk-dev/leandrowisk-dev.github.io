"""Ferro e couro por campo de distância: chapa com espessura, chanfro largo, beirada virada, mossa e rebite.

Cada peça nasce em mm no espaço de descanso do corpo (T-pose, `corpo.py`) e vai ao lugar presa a um osso.
Uma `Carta` é a superfície onde a peça assenta: devolve, para cada ponto do espaço, a altura h sobre ela e as medidas
(a = ao longo, b = de través, em mm reais). O recorte da chapa é escrito nessas medidas; a normal sai do próprio campo,
por isso o reflexo corre liso.
"""
import hashlib
import inspect
import math
import os
import pathlib

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

import cavalo as K
import campo as C
from campo import cap, cava, curva, el, gauss, haste, liso, ruido, smax, smin, v3  # noqa: F401
from cavalo import poligono, unit

GROSSO = float(os.environ.get("FORJA_VOXEL", "1"))
AQUI = pathlib.Path(__file__).resolve().parent


# --------------------------------------------------------------------------
# Carta
# --------------------------------------------------------------------------
class Pontos:
    """Resultado de uma consulta: h, a, b e as coordenadas x, y, z."""

    def __init__(s, P, h, a, b):
        s.P, s.h, s.a, s.b = P, h, a, b
        s.x, s.y, s.z = P[:, 0], P[:, 1], P[:, 2]


class Carta:
    def __init__(s, S, fora, b0=0, fechada=False):
        """S: m linhas (a) x n colunas (b) x 3, mm. fora: ponto(s) de dentro, para virar a normal. b0: coluna onde b = 0."""
        S = np.asarray(S, float)
        da = np.gradient(S, axis=0)
        db = np.gradient(S, axis=1)
        if fechada:
            e = np.concatenate([S[:, -2:-1], S, S[:, 1:2]], 1)
            db = (e[:, 2:] - e[:, :-2]) / 2
        N = unit(np.cross(da, db))
        if ((S - np.asarray(fora, float)) * N).sum(-1).mean() < 0:
            N = -N
        A = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=-1).mean(1))][:, None].repeat(S.shape[1], 1)
        B = np.concatenate([np.zeros((len(S), 1)), np.cumsum(np.linalg.norm(np.diff(S, axis=1), axis=-1), 1)], 1)
        B = B - B[:, b0:b0 + 1]
        s.g, s.gN, s.gA, s.gB = S, N, A, B
        s.S, s.N, s.A, s.B = (q.reshape(-1, *q.shape[2:]).astype(np.float32) for q in (S, N, A, B))
        ta, tb = unit(da), unit(db)
        tb = unit(tb - ta * (ta * tb).sum(-1, keepdims=True))
        s.ta, s.tb = ta.reshape(-1, 3).astype(np.float32), tb.reshape(-1, 3).astype(np.float32)
        s.t = cKDTree(s.S)

    def __call__(s, P):
        d, i = s.t.query(P, k=4, workers=C.FIOS)
        w = 1 / (d ** 2 + .5)
        w /= w.sum(1, keepdims=True)
        v = P[:, None] - s.S[i]
        h = ((v * s.N[i]).sum(-1) * w).sum(1)
        fora = d[:, 0] > 14
        h = np.where(fora, np.sign(h) * d[:, 0], h)
        j = i[:, 0]
        v0 = v[:, 0]
        return Pontos(P, h.astype(np.float32), s.A[j] + (v0 * s.ta[j]).sum(1), s.B[j] + (v0 * s.tb[j]).sum(1))

    def em(s, lin, col):
        """Ponto e normal na linha e coluna (0 a 1)."""
        m, n = s.g.shape[:2]
        i, j = int(round(lin * (m - 1))), int(round(col * (n - 1)))
        return s.g[i, j], s.gN[i, j]

    def perto(s, p):
        """Projeção de um ponto na superfície."""
        j = s.t.query(np.asarray(p, np.float32))[1]
        return s.S[j].astype(float), s.N[j].astype(float)

    def ab(s, a, b):
        j = np.argmin((s.A - a) ** 2 + (s.B - b) ** 2)
        return s.S[j].astype(float), s.N[j].astype(float)


def revolto(linhas, eixo="z", n=None, passo=2.2, frente=-math.pi / 2, volta=360, pot=2.0):
    """Superfície por fatias. linhas: (t, cx, cy, rx, ry_frente, ry_tras[, pot]) com t ao longo do eixo.
    Para eixo z: x lateral, y fundo. Para eixo x (braço): "x" da fatia = z do mundo e "y" = y do mundo.
    A coluna do meio fica virada para `frente`."""
    L = np.array([tuple(l) + ((pot,) if len(l) == 6 else ()) for l in linhas], float)
    comp = np.linalg.norm(np.diff(L[:, :3], axis=0), axis=1).sum()
    m = max(12, int(comp / passo))
    t = np.linspace(L[0, 0], L[-1, 0], m) if L[-1, 0] > L[0, 0] else np.linspace(L[-1, 0], L[0, 0], m)
    o = np.argsort(L[:, 0])
    T = PchipInterpolator(L[o, 0], L[o], axis=0)(t)
    per = 2 * math.pi * L[:, 3:6].max() * volta / 360
    n = n or max(24, int(per / passo))
    n += 1 - n % 2
    q = frente + np.linspace(-math.radians(volta) / 2, math.radians(volta) / 2, n)
    c, s = np.cos(q), np.sin(q)
    e = 2 / T[:, 6:7]
    X = T[:, 1:2] + T[:, 3:4] * np.sign(c) * np.abs(c) ** e
    Y = T[:, 2:3] + np.where(s < 0, T[:, 4:5], T[:, 5:6]) * np.sign(s) * np.abs(s) ** e
    Z = np.repeat(t[:, None], n, 1)
    if eixo == "z":
        S, ce = np.stack([X, Y, Z], -1), np.stack([T[:, 1], T[:, 2], t], -1)[:, None]
    else:
        S, ce = np.stack([Z, Y, X], -1), np.stack([t, T[:, 2], T[:, 1]], -1)[:, None]
    return Carta(S, ce, n // 2, volta == 360)


def domo(c, r, eixo=(0, 0, 1), frente=(0, -1, 0), abre=100, passo=2.2, pot=2.0, bico=0.0):
    """Calota de elipsoide: polo em `eixo`, a = distância ao polo, b = volta. Sem costura à vista (fica atrás de `frente`)."""
    c, r = np.asarray(c, float), np.asarray(r, float)
    z = unit(eixo)
    x = np.asarray(frente, float)
    x = unit(x - z * (x @ z))
    y = np.cross(z, x)
    m = int(math.radians(abre) * r.max() / passo)
    n = int(2 * math.pi * r.max() / passo)
    n += 1 - n % 2
    u = np.linspace(.004, math.radians(abre), m)[:, None]
    q = np.linspace(-math.pi, math.pi, n)[None]
    d = np.sin(u)[..., None] * (np.cos(q)[..., None] * x + np.sin(q)[..., None] * y) + np.cos(u)[..., None] * z
    if pot != 2.0:
        d = d / (np.abs(d) ** pot).sum(-1, keepdims=True) ** (1 / pot)
    S = c + d * r
    if bico:
        S = S + z * (bico * np.exp(-(u / .22)))[..., None]
    k = Carta(S, c, n // 2, True)
    return k


# --------------------------------------------------------------------------
# Chapa
# --------------------------------------------------------------------------
class Placa:
    """Malha pronta em descanso (mm): V, N, F e, por vértice, quina (0 a 1), dentro (0 ou 1)."""

    def __init__(s, V, N, F, quina, dentro):
        s.V, s.N, s.F, s.quina, s.dentro = V, N, F, quina, dentro

    def espelho(s):
        m = np.array([-1.0, 1, 1], np.float32)
        return Placa(s.V * m, s.N * m, s.F[:, ::-1], s.quina, s.dentro)


def chapa(c, corte, sobe=0.0, esp=6.0, rolo=6.0, chanfro=26.0, cai=7.0, mossas=(), extra=None, martelo=.45, sem=0, sulco=()):
    """Devolve (f, quina). corte(q) = distância com sinal ao recorte (negativo dentro). extra(q) soma altura à chapa."""
    def partes(P):
        q = c(P)
        g = corte(q)
        h = q.h - sobe
        if extra is not None:
            h = h - extra(q)
        if chanfro:
            t = np.clip(1 + g / chanfro, 0, 1.0)
            h = h + cai * (np.sqrt(t * t + .004) - .063)
        for p, r, fundo in mossas:
            d = np.linalg.norm((P - v3(p)) / np.asarray(r, np.float32), axis=1)
            h = h + fundo * liso(1.0, .25, d) + fundo * .10 * gauss(d - 1.02, .16) * -1
        if martelo:
            h = h + martelo * ruido(P, 62, 20 + sem) + martelo * .35 * ruido(P, 26, 21 + sem)
        return q, g, h

    def f(P):
        q, g, h = partes(P)
        d = smax(np.abs(h + esp / 2) - esp / 2, g, 2.0)
        if rolo:
            d = smin(d, np.hypot(h + esp / 2, g) - rolo, 3.0)
        return d.astype(np.float32)

    def quina(P):
        q, g, h = partes(P)
        w = .5 * gauss(g + chanfro, 5.5) if chanfro else 0
        w = np.maximum(w, liso(-13, -3, g))
        for p, r, fundo in mossas:
            d = np.linalg.norm((P - v3(p)) / np.asarray(r, np.float32), axis=1)
            w = np.maximum(w, .45 * gauss(d - 1.0, .10))
        return np.clip(w, 0, 1), (h < -esp * .72).astype(np.float32) * (g < -rolo * 1.2)
    return f, quina


def forjar(f, quina, lo, hi, vox=2.2, minimo=.03):
    V, F = C.malhar(f, lo, hi, vox * GROSSO)
    V, F = C.maiores(V, F, minimo)
    e = .7
    for _ in range(2):                                            # assenta os vértices no campo
        v = f(V)
        g = np.stack([f(V + v3(d)) - f(V - v3(d)) for d in (np.eye(3) * e)], 1) / (2 * e)
        V = (V - (np.clip(v, -1.5, 1.5) / np.maximum((g * g).sum(1), .3))[:, None] * g).astype(np.float32)
    e = 1.1
    g = np.stack([f(V + v3(d)) - f(V - v3(d)) for d in (np.eye(3) * e)], 1)
    N = unit(g).astype(np.float32)
    w, dn = quina(V)
    return V, N, F, w.astype(np.float32), dn.astype(np.float32)


_LIB = None


def _lib():
    global _LIB
    if _LIB is None:
        t = pathlib.Path(__file__).read_text().split("# Miudezas")[0] + (AQUI / "cavalo.py").read_text().split("# Crânio")[0]
        _LIB = hashlib.sha1(t.encode()).hexdigest()
    return _LIB


def _depende(fn, visto=None):
    """Constantes e funções soltas que a peça usa: se mudam, a peça refaz-se."""
    visto = set() if visto is None else visto
    out = []

    def nomes(co):
        for n in co.co_names:
            yield n
        for k in co.co_consts:
            if inspect.iscode(k):
                yield from nomes(k)
    for n in sorted(set(nomes(fn.__code__))):
        v = fn.__globals__.get(n)
        if v is None or n in visto:
            continue
        if n.isupper() and isinstance(v, (list, tuple, dict, float, int, np.ndarray)) and n not in ("_T", "_F"):
            visto.add(n)
            out.append((n, repr(v)))
        elif inspect.isfunction(v) and v.__module__ in ("armadura", "pecas", "ferragem", "sem_cavalo_b") and not hasattr(v, "peca"):
            visto.add(n)
            out += [(n, inspect.getsource(v))] + _depende(v, visto)
    return out


def peca(fn):
    """Decorador: a função devolve (f, quina, lo, hi[, vox]); a malha fica guardada pelo texto da função e argumentos."""
    def faz(*a, **k):
        dep = [inspect.getsource(fn), a, sorted(k.items()), GROSSO, _lib()]
        dep += _depende(fn)

        def conta():
            r = fn(*a, **k)
            f, q, lo, hi = r[:4]
            return forjar(f, q, lo, hi, r[4] if len(r) > 4 else 2.2)
        return Placa(*C.guardar("cav_" + fn.__name__, conta, *dep))
    faz.__name__, faz.peca = fn.__name__, True
    return faz


# --------------------------------------------------------------------------
# Miudezas
# --------------------------------------------------------------------------
def rebite(p, n, r=8.0, alto=5.0, lados=20):
    """Cabeça de rebite batida: calota achatada (mm)."""
    n = unit(n)
    u = unit(np.cross(n, (1, 0, 0) if abs(n[0]) < .9 else (0, 1, 0)))
    v = np.cross(n, u)
    pf = [(1.0, -2.0), (1.0, .8), (.93, 2.2), (.75, 3.9), (.45, 4.9), (.0, 5.1)]
    q = np.arange(lados) * 2 * math.pi / lados
    V, N = [], []
    for k, (a, h) in enumerate(pf):
        V.append(p + r * a * (np.cos(q)[:, None] * u + np.sin(q)[:, None] * v) + n * h * alto / 5)
        b = pf[min(k + 1, len(pf) - 1)]
        c = pf[max(k - 1, 0)]
        t = np.array([(b[0] - c[0]) * r, (b[1] - c[1]) * alto / 5])
        nn = unit(np.array([t[1], -t[0]]))
        N.append(nn[0] * (np.cos(q)[:, None] * u + np.sin(q)[:, None] * v) + n * nn[1])
    m = len(pf)
    i, j = np.meshgrid(np.arange(m - 1), np.arange(lados), indexing="ij")
    a, b, c, d = i * lados + j, i * lados + (j + 1) % lados, (i + 1) * lados + (j + 1) % lados, (i + 1) * lados + j
    F = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
    V = np.vstack(V)
    z = np.repeat([.25, .3, .75, .7, .55, .5], lados)
    return Placa(V.astype(np.float32), np.vstack(N).astype(np.float32), F, z.astype(np.float32), np.zeros(len(V), np.float32))


def tubo(pts, r, n=12, passo=None, chato=1.0, ref=None, quina=.35, fechado=False):
    """Vareta redonda (ou achatada) pela curva, em mm."""
    r = np.atleast_1d(np.asarray(r, float))
    p = np.asarray(pts, float)
    c = curva(p, passo or max(r.min() * .7, 1.5), fechado)
    t = np.linspace(0, 1, len(c))
    rr = np.interp(t, np.linspace(0, 1, len(r)), r)
    if fechado:
        T = np.roll(c, -1, 0) - np.roll(c, 1, 0)
    else:
        T = np.gradient(c, axis=0)
    T = unit(T)
    N = np.empty_like(T)
    if ref is not None:
        N = unit(np.broadcast_to(ref, T.shape) - T * (T * ref).sum(1, keepdims=True))
    else:
        u = np.cross(T[0], np.eye(3)[np.abs(T[0]).argmin()])
        for i, x in enumerate(T):
            u = unit(u - x * (u @ x))
            N[i] = u
    B = np.cross(T, N)
    q = np.arange(n) * 2 * math.pi / n
    dN = N[:, None] * np.cos(q)[None, :, None] * chato + B[:, None] * np.sin(q)[None, :, None]
    V = c[:, None] + rr[:, None, None] * dN
    Nn = unit(N[:, None] * np.cos(q)[None, :, None] + B[:, None] * np.sin(q)[None, :, None] * chato)
    m = len(c)
    i, j = np.meshgrid(np.arange(m if fechado else m - 1), np.arange(n), indexing="ij")
    k = (i + 1) % m
    a, b, d, e = i * n + j, i * n + (j + 1) % n, k * n + (j + 1) % n, k * n + j
    F = [np.stack([a, b, d], -1).reshape(-1, 3), np.stack([a, d, e], -1).reshape(-1, 3)]
    V, Nn = V.reshape(-1, 3), Nn.reshape(-1, 3)
    if not fechado:
        q = np.arange(n)
        F += [np.stack([np.full(n, m * n), (q + 1) % n, q], 1), np.stack([np.full(n, m * n + 1), (m - 1) * n + q, (m - 1) * n + (q + 1) % n], 1)]
        V, Nn = np.vstack([V, c[:1], c[-1:]]), np.vstack([Nn, -T[:1], T[-1:]])
    return Placa(V.astype(np.float32), Nn.astype(np.float32), np.vstack(F), np.full(len(V), quina, np.float32), np.zeros(len(V), np.float32))


def fivela(p, n, ao_longo, larg=40, r=3.6):
    """Fivela lisa: aro retangular de cantos redondos e o fuzilhão. `ao_longo` = direção da correia."""
    n = unit(n)
    x = unit(np.asarray(ao_longo, float) - n * (np.asarray(ao_longo, float) @ n))
    y = np.cross(n, x)
    p = np.asarray(p, float) + n * 5
    h, l = larg * .62, larg * .40
    q = np.linspace(0, 2 * math.pi, 14, endpoint=False)
    c = [p + x * l * np.sign(math.cos(a)) * abs(math.cos(a)) ** .45 + y * h * np.sign(math.sin(a)) * abs(math.sin(a)) ** .45 for a in q]
    return [tubo(c, r, 10, 2.0, fechado=True, quina=.6), tubo([p - x * l, p + n * 2.5, p + x * (l + 3) + n * 2], r * .75, 8, 2.0, quina=.5)]


def junta(*ps):
    """Junta placas numa só."""
    ps = [q for p in ps for q in (p if isinstance(p, (list, tuple)) else [p])]
    n = np.r_[0, np.cumsum([len(p.V) for p in ps])]
    return Placa(np.vstack([p.V for p in ps]), np.vstack([p.N for p in ps]), np.vstack([p.F + k for p, k in zip(ps, n)]),
                 np.concatenate([p.quina for p in ps]), np.concatenate([p.dentro for p in ps]))


# recortes -----------------------------------------------------------------
def rret(u, v, u0, u1, v0, v1, r=14.0):
    """Retângulo de cantos redondos: distância com sinal."""
    r = np.asarray(r, np.float32)
    qx, qy = np.abs(u - (u0 + u1) / 2) - (u1 - u0) / 2 + r, np.abs(v - (v0 + v1) / 2) - (v1 - v0) / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def forma(u, v, pol, r=10.0):
    """Polígono de cantos redondos."""
    return poligono(u, v, _recua(pol, r)) - r


def _recua(pol, r):
    P = np.asarray(pol, float)
    a = np.roll(P, 1, 0)
    b = np.roll(P, -1, 0)
    s = np.sign((P[:, 0] * b[:, 1] - P[:, 1] * b[:, 0]).sum())
    e0, e1 = unit(P - a), unit(b - P)
    n0, n1 = np.stack([-e0[:, 1], e0[:, 0]], 1) * s, np.stack([-e1[:, 1], e1[:, 0]], 1) * s
    k = 1 + (n0 * n1).sum(1, keepdims=True)
    return P + r * (n0 + n1) / np.maximum(k, .35)


def linha(u, v, pts):
    """Distância a uma linha quebrada em 2D."""
    A = np.asarray(pts, np.float32)
    d = np.full(len(u), 1e9, np.float32)
    for (x0, y0), (x1, y1) in zip(A[:-1], A[1:]):
        ex, ey = x1 - x0, y1 - y0
        t = np.clip(((u - x0) * ex + (v - y0) * ey) / (ex * ex + ey * ey + 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(u - x0 - t * ex, v - y0 - t * ey))
    return d
