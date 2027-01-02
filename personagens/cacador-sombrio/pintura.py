"""A pintura do Caçador Sombrio. Mesma função de `cores_simples.py`, chamada pelo `modelo.py --pinta`.

    pinta(partes, mapas do relevo, todas as partes)  -> cor, normal, orm (oclusão, aspereza, metal), emissao; 0 a 1

Tudo é pintado no espaço, pela posição em T-pose, ao dobro do tamanho: não há emendas entre ilhas. As receitas são as do desenho
(`conceitos/couros.py`), passadas para numpy. Nenhuma imagem de fora.
"""
import hashlib
import math
import pickle

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

import relevo
from cavalo import unit
from cores_simples import ACESO
from esqueleto import TRAB

FIOS = 3
VERSAO = 3                                                            # mudar quando mudar o que `superficie` mede
LUAR = dict(miolo="#F5F3FA", corpo="#CBC7DB", passagem="#9F90BC", parede="#5D4E7E")


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def lin(h):
    x = rgb(h) if isinstance(h, str) else np.asarray(h, float)
    return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4).astype(np.float32)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)


def faixa(x, a, b, c=0.0, d=1.0):
    """Degrau suave de c a d, entre a e b."""
    t = np.clip((x - a) / (b - a), 0, 1)
    return (c + (d - c) * t * t * (3 - 2 * t)).astype(np.float32)


def mix(f, a, b):
    f = np.asarray(f, np.float32)
    f = f[..., None] if f.ndim else f
    a, b = (lin(q) if isinstance(q, str) else q for q in (a, b))
    return a * (1 - f) + b * f


# --------------------------------------------------------------------------
# O que se mede na malha
# --------------------------------------------------------------------------
def _curva(V, N, r):
    """Curvatura (1/m) num raio r: > 0 quina ou alto de prega, < 0 fundo."""
    _, i = np.unique(np.round(V / (r / 3)).astype(int), axis=0, return_index=True)
    S, M = V[i], N[i]
    d, j = cKDTree(S).query(V, k=24, distance_upper_bound=1.6 * r, workers=FIOS)
    ok = np.isfinite(d)
    j = np.where(ok, j, 0)
    v = S[j] - V[:, None]
    ok &= (M[j] * N[:, None]).sum(-1) > -.15
    w = ok * np.exp(-(np.where(ok, d, 1) / r) ** 2)
    q = (w * np.where(ok, d, 0) ** 2).sum(1)
    return np.where(q > 1e-12, -2 * (w * (v * N[:, None]).sum(-1)).sum(1) / np.maximum(q, 1e-12), 0).astype(np.float32)


def _beiras(p):
    """(pontos ao longo das arestas vivas, pontos das beiras abertas, comprimento corrido ao longo de cada beira)."""
    V, F = p.V, p.F
    _, s = np.unique(np.round(V, 5), axis=0, return_inverse=True)
    s = s.ravel()
    X = np.zeros((s.max() + 1, 3))
    X[s] = V
    n, ce = unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])), V[F].mean(1)
    lado = {}
    for f, t in enumerate(s[F]):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            lado.setdefault((min(a, b), max(a, b)), []).append(f)
    viva, viz = [], {}
    for (a, b), fs in lado.items():
        if len(fs) == 1:
            viz.setdefault(a, []).append(b)
            viz.setdefault(b, []).append(a)
        elif n[fs[0]] @ n[fs[1]] < math.cos(math.radians(32)) and (ce[fs[1]] - ce[fs[0]]) @ n[fs[0]] < 0:
            viva.append(X[a] + (X[b] - X[a]) * np.linspace(0, 1, max(2, int(np.linalg.norm(X[a] - X[b]) / .001)))[:, None])
    solta, corre, feitas = [], [], set()
    for i0 in viz:
        for i1 in viz[i0]:
            if (min(i0, i1), max(i0, i1)) in feitas:
                continue
            a, b, L = i0, i1, 0.
            while b is not None:
                feitas.add((min(a, b), max(a, b)))
                l_ = np.linalg.norm(X[a] - X[b])
                u = np.linspace(0, 1, max(2, int(l_ / .0008)))
                solta.append(X[a] + (X[b] - X[a]) * u[:, None])
                corre.append(L + l_ * u)
                L += l_
                seg = [c for c in viz[b] if (min(b, c), max(b, c)) not in feitas]
                d0 = X[b] - X[a]
                a, b = b, max(seg, key=lambda c: d0 @ (X[c] - X[b]) / (np.linalg.norm(X[c] - X[b]) + 1e-9)) if seg else None
    z = np.zeros((0, 3))
    return np.vstack(viva) if viva else z, np.vstack(solta) if solta else z, np.concatenate(corre) if corre else np.zeros(0)


def _oclusao(P, N, cheio, todas, passo, raios=32, longe=.20):
    """Luz que chega, com o modelo inteiro a tapar: um texel em cada `passo`, e alisada."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    k = np.r_[0, np.cumsum([len(p.V) for p in todas])]
    t = BVHTree.FromPolygons(np.vstack([p.V for p in todas]).tolist(), np.vstack([p.F + a for p, a in zip(todas, k)]).tolist())
    h, w = cheio.shape
    m = np.zeros_like(cheio)
    m[passo // 2::passo, passo // 2::passo] = True
    y, x = np.nonzero(m & cheio)
    i = np.arange(raios) + .5
    z, fi = np.sqrt(1 - i / raios), 2 * math.pi * i / ((1 + 5 ** .5) / 2)
    D = np.stack([np.cos(fi) * np.sqrt(1 - z * z), np.sin(fi) * np.sqrt(1 - z * z), z], 1)
    p, n = P[y, x].astype(float), N[y, x].astype(float)
    a = unit(np.cross(n, np.where(np.abs(n[:, :1]) < .8, [[1.0, 0, 0]], [[0, 1.0, 0]])))
    b = np.cross(n, a)
    R = D[None, :, :1] * a[:, None] + D[None, :, 1:2] * b[:, None] + D[None, :, 2:] * n[:, None]
    ao, lanca = np.zeros(len(p)), t.ray_cast
    for j, (q, r) in enumerate(zip((p + n * .004).tolist(), R.tolist())):
        q, s = Vector(q), 0.0
        for d in r:
            u = lanca(q, d, longe)[3]
            s += 1.0 if u is None else (u / longe) ** .7
        ao[j] = s / raios
    G, W = np.zeros((h, w)), np.zeros((h, w))
    G[y, x], W[y, x] = ao, 1
    G, W = ndi.gaussian_filter(G, passo * .9), ndi.gaussian_filter(W, passo * .9)
    return np.where(cheio & (W > 1e-6), np.clip(G / np.maximum(W, 1e-6), .05, 1), 1).astype(np.float32)


def superficie(ps, m, todas, leve):
    """Por texel: tamanho, aresta viva, curvatura fina e larga, comprimento corrido ao longo da beira, oclusão."""
    chave = repr([VERSAO, leve, m["zonas"], [(p.nome, float(np.abs(p.V).sum()), float(np.abs(p.UV).sum())) for p in ps], float(sum(np.abs(p.V).sum() for p in todas))])
    arq = TRAB / "cache" / f"pintura_{hashlib.md5(chave.encode()).hexdigest()[:12]}.pkl"
    if arq.exists():
        return pickle.loads(arq.read_bytes())
    H, W = m["ids"].shape
    zona = m["zona"]
    z = lambda x=0.: np.full((H, W), x, np.float32)  # noqa: E731
    o = dict(sx=z(1e-3), sy=z(1e-3), viva=z(9.), corre=z(), fino=z(), largo=z(), peca=zona.astype(np.int16) - 1)
    dono, Ba = np.full((H, W), -1, np.int32), np.zeros((H, W, 3), np.float32)
    feitas = [next(p for p in ps if p.nome == n) for n in m["zonas"]]
    k0 = 0
    for k, p in enumerate(feitas):
        relevo.pinta_triangulos(p.UV, W, H, dono, Ba, k0)
        q = (zona == k + 1) & (dono >= k0)
        f = np.clip(dono[q] - k0, 0, len(p.F) - 1)
        k0 += len(p.F)
        if not q.any():
            continue
        U, X = p.UV, p.V[p.F]
        A = np.stack([U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]], -1) * np.array([[W], [H]])
        J = np.stack([X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]], -1) @ np.linalg.pinv(A)
        s = np.clip(np.linalg.norm(J, axis=1), 1e-4, .02)
        o["sx"][q], o["sy"][q] = s[f, 0], s[f, 1]
        P = m["P"][q].astype(float)
        viva, solta, corre = _beiras(p)
        if len(viva):
            o["viva"][q] = cKDTree(viva).query(P, workers=FIOS)[0]
        if len(solta):
            o["corre"][q] = corre[cKDTree(solta).query(P, workers=FIOS)[1]]
        if p.fina is not None:
            V, N = np.asarray(p.fina[0], float), np.asarray(p.fina[1], float)
            d, i = cKDTree(V).query(P, k=4, workers=FIOS)
            w = np.exp(-(d / (d[:, :1] + .001)) ** 2) * np.clip((N[i] * m["n0"][q][:, None]).sum(-1) - .1, .001, 1)
            w /= w.sum(1, keepdims=True)
            for ch, r in (("fino", .005), ("largo", .016)):
                o[ch][q] = (_curva(V, N, r)[i] * w).sum(1)
    cheio = zona > 0
    o["ao"] = _oclusao(m["P"], m["n0"], cheio, todas, 5 if leve else 8)
    i = ndi.distance_transform_edt(~cheio, return_distances=False, return_indices=True)
    o = {k: v[tuple(i)] for k, v in o.items()}
    o["cheio"] = cheio
    arq.parent.mkdir(exist_ok=True)
    arq.write_bytes(pickle.dumps(o, 4))
    return o


# --------------------------------------------------------------------------
# Ferramentas
# --------------------------------------------------------------------------
TORTO = np.linalg.qr(np.random.default_rng(12).normal(size=(3, 3)))[0].astype(np.float32)
_DADO = np.random.default_rng(5).random((64, 64, 64)).astype(np.float32)


def grao(P, cel, sem):
    """Ruído de uma oitava, 0 a 1, contínuo no espaço."""
    p = P / cel + np.random.default_rng(sem).random(3).astype(np.float32) * 60
    i = np.floor(p)
    f = p - i
    return ndi.map_coordinates(_DADO, (i + f * f * (3 - 2 * f)).T, order=1, mode="grid-wrap", prefilter=False)


class Texels:
    """Os texels de uma matéria. `px` = lado do texel final (m); `h` = relevo miúdo (m), que as matérias vão somando."""

    def __init__(s, m, o, q, leve):
        s.q, s.leve, s.nomes = q, leve, m["zonas"]
        s.P, s.N, s.T = m["P"][q].astype(np.float32), m["n0"][q], m["tela"][q].astype(np.float32)
        s.px = np.maximum(o["sx"][q], o["sy"][q]) * 2
        s.ao, s.viva, s.fino, s.largo, s.corre, s.peca = (o[k][q].copy() for k in ("ao", "viva", "fino", "largo", "corre", "peca"))
        s.beira, s.quina = m["beira"][q].copy(), m["quina"][q].copy()
        s.h = np.zeros(len(s.P), np.float32)
        s.passo = float(np.median(s.px))

    def eh(s, *n):
        return np.isin(s.peca, [i for i, x in enumerate(s.nomes) if x.startswith(n)])

    def ruido(s, cel, sem=0, oit=5, rug=.6, estica=None, P=None):
        """Ruído de média 0,5 e desvio 0,11. As oitavas mais finas do que o texel ficam de fora."""
        P = s.P if P is None else P
        if estica is not None:
            P = P * np.asarray(estica, np.float32)
        if P.shape[1] == 2:
            P = np.pad(P, ((0, 0), (0, 1)))
        P = P @ TORTO
        k = 1 if estica is None else float(np.max(estica))
        out, amp = np.zeros(len(P), np.float32), 1.0
        for o in range(oit):
            f = faixa(cel / 2 ** o / (s.px * k), .8, 2.2)
            if o and f.max() <= 0:
                break
            out += amp * (f if o else np.maximum(f, .15)) * (grao(P, cel / 2 ** o, 100 + sem + 79 * o) - .5)
            amp *= rug
        return .5 + out / (.166 * math.sqrt(sum(rug ** (2 * o) for o in range(oit)))) * .11

    def celulas(s, cel, sem=0, P=None):
        """Voronoi: (distância à parede, em células; número ao acaso de cada célula)."""
        P = s.P if P is None else P
        i = np.floor(P / cel).astype(int)
        lo = i.min(0) - 2
        us = np.unique((i - lo) @ np.array([1, 4096, 4096 ** 2]))
        b = np.stack([us % 4096, us // 4096 % 4096, us // 4096 ** 2], 1) + lo
        viz = np.stack(np.meshgrid(*[(-1, 0, 1)] * 3, indexing="ij"), -1).reshape(-1, 3)
        b = np.unique((b[:, None] + viz).reshape(-1, 3), axis=0)
        rg = lambda k: np.modf(np.abs(np.sin(b @ np.array([127.1, 311.7, 74.7]) + sem * 13.7 + k * 71.3) * 43758.5453))[0]  # noqa: E731
        C = (b + np.stack([rg(0), rg(1), rg(2)], 1)) * cel
        d, j = cKDTree(C).query(P, k=2, workers=FIOS)
        meio = np.linalg.norm(C[j[:, 0]] - C[j[:, 1]], axis=1)
        return ((d[:, 1] ** 2 - d[:, 0] ** 2) / np.maximum(2 * meio, 1e-9) / cel).astype(np.float32), rg(3)[j[:, 0]].astype(np.float32)

    def golpes(s, sem, por_dm2, comp, larg, onde=None):
        """Riscos direitos e curtos, afilados, ao acaso. Devolve 0 a 1."""
        rg = np.random.default_rng(sem)
        out = np.zeros(len(s.P), np.float32)
        cand = np.arange(len(s.P)) if onde is None else np.flatnonzero(onde)
        if not len(cand):
            return out
        arv = cKDTree(s.P)
        for i in rg.choice(cand, max(3, int(len(cand) * (s.passo / 2) ** 2 * 100 * por_dm2))):
            d = rg.normal(size=3)
            d -= s.N[i] * (d @ s.N[i])
            d /= np.linalg.norm(d)
            L = comp * rg.uniform(.35, 1.0) ** 1.5
            q = np.array(arv.query_ball_point(s.P[i], L))
            v = s.P[q] - s.P[i]
            a = v @ d
            w = max(larg * rg.uniform(.6, 1.3), s.passo * .55)
            f = np.clip(1.4 - np.linalg.norm(v - a[:, None] * d, axis=1) / w, 0, 1) * np.sqrt(np.clip(1 - (a / L) ** 2, 0, 1))
            out[q] = np.maximum(out[q], f * rg.uniform(.45, 1) * (s.N[q] @ s.N[i] > .6))
        return out


LINHA, LINHA_ESCURA = ("#A08D76", "#6C5D4D"), ("#4B3D32", "#2F2620")


def pesponto(t, c, r, q, longe, corre, cores=LINHA, comp=.0098, vao=.015, sulco=True):
    """Pontos de linha onde `longe` (m, com sinal) passa por zero, a andar por `corre`; cada um entra de viés no seu furo."""
    i = np.floor(corre / vao)
    lado = np.modf(np.abs(np.sin(i * 12.9898 + 4.1) * 43758.5453))[0]
    u = (corre / vao - i - .5) * vao
    w = np.maximum(.00125, t.px * .62)
    v = longe - u * (.10 + .12 * lado) + (lado - .5) * .0010
    d = np.hypot(v, np.maximum(np.abs(u) - comp / 2 + w * .6, 0))
    li = faixa(d, w * 1.25, w * .70) * q
    fundo = faixa(np.abs(longe), .0042, .0008) * q
    if sulco:
        c = mix(fundo * .42, c, c * .30)
        t.h -= .0007 * fundo
    furo = faixa(np.hypot(longe, np.abs(u) - comp / 2 - .0006), w * 1.5, w * .6) * q
    c = mix(furo * .6, c, "#0B090A")
    gira = .5 + .5 * np.sin((u / .0011 + v / .0010) * 2.2)
    cl = mix(faixa(gira, .2, .8) * .5, *cores) * (.62 + .45 * lado * faixa(t.ao, .1, .7, .7, 1))[:, None]
    c = mix(li * .94, c, cl)
    t.h += .0011 * li
    return c, r * (1 - li) + .9 * li


# --------------------------------------------------------------------------
# Lã e linho
# --------------------------------------------------------------------------
def _pano(t):
    """Coordenadas (m) do fio: à volta e ao comprido de cada peça."""
    x, y, z = t.P.T
    u, v = np.arctan2(x, -(y + .03)) * .15, z.copy()
    q = t.eh("gibao") & (np.abs(x) > .24)
    u[q], v[q] = np.arctan2(z[q] - 1.52, y[q] + .02) * .06, x[q]
    q = t.eh("calca")
    u[q] = np.arctan2(x[q] - .12, -(y[q] + .01)) * .08
    q = t.eh("capa_dentro")
    u[q], v[q] = t.T[q, 0], t.T[q, 1]
    return np.stack([u, v], 1)


def trama(t, UV, fio, sarja=False):
    """(altura, tom do fio): tafetá, ou sarja de linhas em diagonal."""
    n = lambda k: t.ruido(.030, 300 + k, 3) - .5  # noqa: E731
    a, b = UV[:, 0] / fio + n(0) * 2.0, UV[:, 1] / fio + n(1) * 2.0
    i, j = np.floor(a), np.floor(b)
    sa, sb = np.abs(np.sin(math.pi * a)) ** .8, np.abs(np.sin(math.pi * b)) ** .8
    cima = (i + j) % (3 if sarja else 2) == 0
    aca = lambda k, s: np.modf(np.abs(np.sin(k * 12.9898 + s) * 43758.5453))[0]  # noqa: E731
    return np.where(cima, sa * (.45 + .55 * sb), sb * (.45 + .55 * sa)).astype(np.float32), np.where(cima, aca(i, 1.3), aca(j, 4.1)).astype(np.float32)


def la(t, tons, fio, feltro=.5, sarja=False, mancha=1.0):
    """Pano de lã ou linho: feltro com o fio à vista onde se gastou, borboto, alto desbotado, fundo escuro. tons: claro, meio, escuro, fundo, desbotado."""
    claro, meio, escuro, fundo, desbota = tons
    n1, n2, n3 = t.ruido(.17, 1, 5, .62), t.ruido(.040, 2, 5, .68), t.ruido(.011, 3, 4, .7)
    fio = fio * (1.6 if t.leve else 1)
    tr, tom = trama(t, _pano(t), fio, sarja)
    vis = faixa(n2 * .6 + n1 * .4, .40, .58, 1 - feltro, 1.0) * faixa(t.px / fio, .80, .45)
    cr = np.clip(t.largo / 30, -1.2, 1.2) * .7 + np.clip(t.fino / 90, -1, 1) * .5
    c = mix(faixa(n1, .36, .64), claro, meio)
    c = mix(faixa(n2, .48, .70) * .55 * mancha, c, escuro)
    c = mix(faixa(cr + (n3 - .5) * 1.6 + (n2 - .5) * 1.4, .25, 1.05) * .62, c, desbota)
    c = mix(faixa(-cr + (n2 - .5) * 1.0, .10, .95) * .80, c, fundo)
    c = c * (1 + ((tom - .5) * .34 + (tr - .55) * .46) * vis)[:, None] * (1 + (n3 - .5) * .6)[:, None]
    pelo = np.zeros(len(t.P), np.float32)
    for k, e in enumerate(((1, .2, .2), (.2, 1, .2), (.2, .2, 1))):
        pelo = np.maximum(pelo, faixa(t.ruido(max(.0032, t.passo * 1.5), 20 + k, 2, .5, e), .62, .74))
    c = mix(pelo * faixa(n2, .44, .60) * .18, c, desbota)
    c = mix(faixa(t.ao + (n2 - .5) * .5, .55, .10) * .75, c, fundo)
    r = .95 + (n2 - .5) * .22
    t.h += .0010 * tr * vis * (fio / .004) + .0010 * (n3 - .5) + .0022 * (n2 - .5) + .0004 * pelo
    return c, np.clip(r, .85, 1), np.zeros(len(r), np.float32)


def ardosia(t):
    """Gibão de gomos: fundo de cada gomo escuro, alto desbotado; sarja à vista."""
    x, y, z = t.P.T
    c, r, m = la(t, ("#5A585F", "#4D4B52", "#3C3A41", "#1D1C20", "#737078"), .0046, .45, True, .8)
    g = t.eh("gibao")
    c = mix(faixa(t.fino, -16, -70) * .55, c, "#17161A")               # a costura entre gomos
    # cotovelos puídos, sovacos e barra encardidos
    ax = np.abs(x)
    cot = np.exp(-((ax - .455) / .050) ** 2) * faixa(y, -.01, .03) * g
    n = t.ruido(.030, 31, 5, .7)
    c = mix(cot * faixa(n, .40, .56) * .55, c, "#8D8A90")
    c = mix(faixa(z + (n - .5) * .10, .935, .875) * g * (ax < .25) * .45, c, "#302B2A")
    c = mix(faixa(ax + (n - .5) * .08, .68, .76) * .45, c, "#2C2A2E")
    # pespontos: barra e rachas; costura por baixo da manga
    q = g & (ax < .25) & (z < 1.06)
    c, r = pesponto(t, c, r, q, t.beira - .012, t.corre)
    yc = -.022 - .010 * faixa(ax, .3, .7)
    q = g & (ax > .27) & (ax < .735) & (t.N[:, 2] < -.35)
    c = mix(faixa(np.abs(y - yc), .0022, .0006) * q * .7, c, "#141316")
    for d in (-.007, .007):
        c, r = pesponto(t, c, r, q, y - yc - d, x, sulco=False)
    return c, r, m


def calca(t):
    c, r, m = la(t, ("#403D44", "#353338", "#28262B", "#121115", "#57545B"), .0040, .55, True)
    z = t.P[:, 2]
    n = t.ruido(.040, 33, 5, .7)
    jo = np.exp(-((z - .565) / .050) ** 2) * faixa(-t.P[:, 1], .02, .06)
    c = mix(jo * faixa(n, .42, .56) * .45, c, "#716E74")
    return c, r, m


def prata(t):
    """Forro e língua: linho claro, com a barra suja de terra."""
    c, r, m = la(t, ("#97949E", "#85828D", "#6C6974", "#45424D", "#A4A1AB"), .0036, .25, False, .45)
    z = t.P[:, 2]
    n = t.ruido(.050, 35, 5, .7)
    d = t.eh("capa_dentro")
    c = mix(faixa(z + (n - .5) * .45, .56, .33) * d * .62, c, "#57504D")
    c = mix(faixa(t.ruido(.085, 36, 4), .54, .70) * .16, c, "#6C6770")
    c, r = pesponto(t, c, r, d & (z < 1.12) | t.eh("lingua"), t.beira - .012, t.corre, ("#6E6672", "#4E4852"))
    return c, r, m


# --------------------------------------------------------------------------
# Couro
# --------------------------------------------------------------------------
def couro(t, tons, rug=(.52, .78), poro=.0042, gasto_k=1.0, quina=None, liso=0., vinco=1.0):
    """Couro oleado: manchas largas, poro, gretas, riscos, vinco escuro e beira comida até ao cru. tons: claro, meio, escuro, gasto."""
    claro, meio, escuro, gasto = tons
    n1, n2, n3 = t.ruido(.13, 61, 5, .66), t.ruido(.036, 62, 5, .7), t.ruido(.010, 63, 4, .7)
    c = mix(faixa(n1, .36, .64), claro, meio)
    c = mix(faixa(n2, .48, .70) * .65, c, escuro)
    c = mix(faixa(t.ruido(.070, 64, 4), .53, .69) * .20, c, mix(.35, claro, gasto))
    ce, tom = t.celulas(max(poro, t.passo * 2.4), 65)
    c = c * (.88 + .24 * tom * faixa(ce, .0, .12))[:, None]
    torto = np.stack([t.ruido(.018, 67 + k, 3) - .5 for k in range(3)], 1) * .024
    racha, _ = t.celulas(.021, 66, t.P + torto)
    onde = faixa(n1 * .5 + t.ruido(.05, 70, 3) * .5, .48, .57)
    rc = faixa(racha, .020 + 1.1 * t.px / .021, .0) * onde * faixa(t.px, .0045, .0024) * vinco
    c = mix(rc * .55, c, "#0D0A0B")
    c = mix(faixa(racha, .16, .05) * onde * (1 - rc) * .13 * vinco, c, gasto)
    risco = t.golpes(71, 1.0 if t.leve else 2.4, .040, .0006)
    c = mix(risco * .42, c, gasto)
    roi = (t.ruido(.030, 72, 5, .75) - .5) * 2.0 + (n3 - .5) * .8
    al = faixa(np.clip(t.largo / 30, 0, 1.3) + roi * .55, .35, 1.1)    # alto das dobras: só puído
    c = mix(al * .24, c, gasto)
    # beira gasta clara, de 6 a 14 mm, irregular
    k = np.maximum(faixa(t.beira, .0085, .0035), .85 * faixa(t.viva, .004, .001)) if quina is None else quina
    g = faixa(k * 1.10 + roi * .75, .62, 1.10) * (k > .03) * gasto_k
    c = mix(g * .80, c, mix(faixa(n2, .38, .62), mix(.45, gasto, claro), gasto) * (.92 + .5 * (n3 - .5))[:, None])
    suj = faixa(t.ao + (n2 - .5) * .6, .55, .12)
    c = mix(suj * .75, c, "#0D0A0B")
    c = mix(np.maximum(faixa(-t.fino, 22, 90), faixa(-t.largo, 10, 45) * .7) * .62, c, "#0F0C0D")
    r = rug[0] + (rug[1] - rug[0]) * faixa(n2 * .6 + n1 * .4, .36, .64) + (tom - .5) * .08 + .14 * suj + .10 * g - .13 * al * (1 - g) + .10 * rc - liso
    t.h += .00030 * faixa(ce, .0, .22) + .0006 * (n3 - .5) + .0022 * (n2 - .5) - .0008 * rc - .0005 * risco - .0004 * g
    return c, np.clip(r, .34, .95), np.zeros(len(r), np.float32)


NEGRO = ("#343033", "#272427", "#171517", "#857465")
PEITORAL = ("#2B272A", "#201D20", "#131113", "#857465")
CAPUZ = ("#343031", "#272425", "#181617", "#625950")
CAPA = ("#312E36", "#242128", "#121014", "#605D68")
CINTO = ("#50392E", "#392922", "#211815", "#8A705B")
BOTA = ("#47342C", "#33251F", "#1D1512", "#7A6555")
LUVA = ("#46322A", "#34251F", "#1B1412", "#745F50")
MASCARA = ("#43322B", "#30241F", "#1C1513", "#786352")


def couro_negro(t, tons=NEGRO):
    """Peitoral, ombreira, braçal, coxotes: o mais oleado. Os ramos de teixo lavrados ficam pretos no fundo e polidos no alto."""
    c, r, m = couro(t, tons, (.60, .84), .0036)
    dentro = faixa(t.beira, .016, .026) * ~t.eh("coxote", "peitoral_lamina")
    alto, baixo = faixa(t.fino, 25, 130) * dentro, faixa(t.fino, -12, -75) * dentro
    c = mix(baixo * .80, c, "#0A0809")
    n = t.ruido(.022, 74, 5, .72)
    c = mix(alto * (.10 + .32 * faixa(n, .46, .60)), c, "#5E5651")
    r = r - .12 * alto + .12 * baixo
    c, r = pesponto(t, c, r, np.ones(len(r), bool), t.beira - .0125, t.corre)
    return c, r, m


def couro_peitoral(t):
    return couro_negro(t, PEITORAL)


def couro_capuz(t):
    """Couro fino e fosco, de dobras moles."""
    c, r, m = couro(t, CAPUZ, (.70, .90), .0030, .80)
    z = t.P[:, 2]
    c = mix(faixa(z, 1.80, 1.90) * faixa(t.ruido(.06, 75, 5, .7), .42, .60) * .30, c, "#6B625B")      # o alto, queimado do tempo
    q = t.eh("capuz_gola") & (z < 1.60) | (t.eh("capuz") & ~t.eh("capuz_gola", "capuz_ponta") & (t.P[:, 1] < -.06) & (z > 1.69))
    return *pesponto(t, c, r, q, t.beira - .012, t.corre), m


def couro_capa(t):
    """A capa: quase preta, fosca, com o alto das pregas em ardósia; barra com terra seca; reflexo violeta à volta da marca."""
    import capa_fina as Cf
    x, y, z = t.P.T
    fora = t.eh("capa_fora")
    c, r, m = couro(t, CAPA, (.78, .94), .0032, .75, vinco=.6)
    n, n2 = t.ruido(.050, 81, 5, .7), t.ruido(.014, 82, 4, .7)
    cr = np.clip(t.quina, -1, 1) * fora
    c = mix(faixa(cr + (n - .5) * 1.8 + (n2 - .5) * .9, .40, 1.15) * .34, c, "#5A5863")
    c = mix(faixa(-cr + (n - .5) * 1.0, .15, 1.0) * .72, c, "#0E0C10")
    r = r - .07 * faixa(cr, .3, 1.) * faixa(n, .4, .6)
    # terra seca: salpicos em cima, crosta na barra
    lama = faixa(z + (n - .5) * .34 + (n2 - .5) * .16, .47, .345) * fora
    c = mix(lama * .55, c, mix(faixa(n2, .42, .60), "#4B433F", "#736860"))
    r = r + .08 * lama
    t.h += .0009 * lama * (n2 - .3)
    e = np.zeros((len(x), 3), np.float32)
    d = Cf.marca(x.astype(float), z.astype(float)).astype(np.float32)
    # costura ao meio: uma vira de couro castanho e um pesponto de cada lado, com 30 mm livres à volta da marca
    meio = fora & (z > 1.10) & (d > .030) & (t.N[:, 1] > .2)
    c = mix(faixa(np.abs(x), .0036, .0022) * meio * .85, c, "#5B4535")
    c = mix(faixa(np.abs(np.abs(x) - .0042), .0016, .0004) * meio * .8, c, "#0C0A0C")
    t.h += .0010 * faixa(np.abs(x), .0036, .0015) * meio
    for s in (-.0105, .0105):
        c, r = pesponto(t, c, r, meio, x - s, z, sulco=False)
    c, r = pesponto(t, c, r, fora, t.beira - .012, t.corre)
    # reflexo do luar
    refl = faixa(d + (n - .5) * .012, .050, .001) ** 1.3
    c = mix(refl * .24 * ~t.eh("marca_vivo"), c, lin("#5D4E7E") * .7)
    v = t.eh("marca_vivo")                                            # o vivo fica de couro: só a parede do corte é violeta
    e = lin("#5D4E7E") * (.14 * refl * ~v)[:, None]
    c = np.where(v[:, None], mix(faixa(n2, .44, .62) * .10, c * .85, "#3E3552"), c)
    return c, r, m, e


def couro_castanho(t):
    """Cada peça com a sua história: cintos de beira roçada, botas de estrada, luva de arqueiro, máscara de bafo."""
    x, y, z = t.P.T
    c, r, m = np.zeros((len(x), 3), np.float32), np.zeros(len(x), np.float32), np.zeros(len(x), np.float32)
    bota, luva, masc = t.eh("bota_E"), t.eh("luva", "punho"), t.eh("mascara")
    fer = faixa(t.viva, .003, .001)
    k = np.maximum(faixa(t.beira, .0055, .0020), fer * .8)
    k = np.where(bota | t.eh("luva"), 0, np.where(t.eh("carcela"), k * .45, k))
    c, r, m = couro(t, CINTO, (.50, .76), .0034, .9, k)
    for q, tons in ((bota, BOTA), (luva, LUVA), (masc, MASCARA)):     # muda a tinta, fica o desenho
        if q.any():
            c[q] = c[q] * (lin(tons[1]) / lin(CINTO[1]))
    n, n2, n3 = t.ruido(.045, 91, 5, .7), t.ruido(.013, 92, 4, .7), t.ruido(.090, 93, 4)
    c = mix(faixa(n3, .46, .64) * .45, c, c * .45)                    # óleo e suor, em manchas largas
    # cintos e tiras: vincos atravessados de quem dobra, e dois sulcos de ferro
    cin = t.eh("cinto", "correia", "bota_correia")
    if cin.any():
        s = np.stack([t.corre, t.beira * .25, 0 * x], 1).astype(np.float32)
        v = t.ruido(.022, 94, 3, .6, P=s)
        vi = faixa(np.abs(v - .5), .020, .003) * faixa(n, .46, .58) * cin
        c = mix(vi * .55, c, "#120C0A")
        t.h -= .0012 * vi
        larga = t.eh("cinto_largo", "cinto_estreito")
        su = faixa(np.abs(t.beira - .0185), .0016, .0005) * larga
        c = mix(su * .6, c, "#140E0B")
        t.h -= .0007 * su
    cos = t.eh("cinto", "correia_capa", "punho", "mascara")
    c, r = pesponto(t, c, r, cos, t.beira - .0115, t.corre)
    if t.eh("punho").any():
        q = t.eh("punho")
        c = mix(q * faixa(n, .46, .62) * .30, c, "#7C6450")
    if t.eh("luva").any():
        q = t.eh("luva")
        ded = faixa(np.abs(x), .895, .935) * q                        # dedeiras: outro couro, mais escuro, debruado
        c = mix(faixa(t.fino, 30, 130) * faixa(n2, .40, .55) * q * .50, c, "#8B725C")        # nós dos dedos
        c = mix(ded * .45, c, "#1E1715")
        c = mix(faixa(-t.N[:, 2], .1, .7) * faixa(n, .40, .58) * q * .45, c, "#17110F")      # palma escurecida da corda
        r = r - .12 * faixa(-t.N[:, 2], .2, .8) * q
    if masc.any():
        c = mix(masc * faixa(np.abs(x), .030, .006) * faixa(z, 1.735, 1.70) * .35, c, "#17110F")          # húmido do bafo
        g = masc * faixa(np.abs(x), .0042, .0020)
        c = mix(g * faixa(n2, .36, .52) * .55, c, "#7F6752")
        for s_ in (-.0085, .0085):
            c, r = pesponto(t, c, r, masc & (y < -.10) & (t.beira > .016), x - s_, z, sulco=False)
    if bota.any():
        c, r = _bota(t, c, r, bota, n, n2)
    return c, np.clip(r, .36, .96), m


def _bota(t, c, r, bota, n, n2):
    """Vincos no tornozelo e no cano, costura atrás e na gáspea, biqueira raspada, lama seca a subir da sola."""
    x, y, z = t.P.T
    bz = np.clip((z / .02).astype(int), 0, 26)                        # eixo do cano, por altura
    cx, cy = (ndi.gaussian_filter1d(np.interp(np.arange(27), *(lambda b: (b, [np.mean(np.percentile(v[bota & (bz == i)], [2, 98])) for i in b]))(np.unique(bz[bota]))), 1.5) for v in (x, y))
    zi = np.clip(z / .02 - .5, 0, 26)
    X, Y = x - np.interp(zi, np.arange(27), cx), y - np.interp(zi, np.arange(27), cy)
    cano = faixa(z, .105, .150)
    # vincos: linhas deitadas e quebradas, fundas no tornozelo e raras no cano
    for cel, sem, forca in ((.030, 102, 1.0), (.017, 103, .6)):
        v = t.ruido(cel, sem, 3, .5, (.28, .28, 1.5))
        onde = np.exp(-((z - .135) / .042) ** 2) + .38 * faixa(z, .17, .22) * faixa(n, .46, .58) + .45 * np.exp(-((y + .125) / .022) ** 2) * (z < .12)
        vi = faixa(np.abs(v - .5), .026, .003) * np.clip(onde, 0, 1) * bota * forca
        alto = faixa(np.abs(np.abs(v - .5) - .045), .025, .005) * np.clip(onde, 0, 1) * bota * forca
        c = mix(vi * .72, c, "#0F0A08")
        c = mix(alto * faixa(n2, .42, .58) * .38, c, "#8A7159")
        t.h += -.0022 * vi + .0009 * alto
        r = r + .08 * vi - .08 * alto
    # o cano fez pregas moles ao alto
    pr = t.ruido(.050, 104, 3, .5, (1, 1, .22))
    t.h += .0060 * (pr - .5) * cano * bota
    c = c * (1 + (pr - .5) * 1.1 * cano * bota)[:, None]
    # costura de trás
    tr = bota & (z > .030) & (z < .47) & (Y > 0)
    d = X
    c = mix(faixa(np.abs(d), .0020, .0006) * tr * .85, c, "#0C0807")
    t.h -= .0014 * faixa(np.abs(d), .0024, .0006) * tr
    for s in (-.0080, .0080):
        c, r = pesponto(t, c, r, tr, d - s, z, sulco=False)
    k = -.108 - .30 * np.clip(z - .02, 0, .1) - .9 * (x - .175) ** 2  # a gáspea cose-se à biqueira
    bi = bota & (z > .020) & (z < .105)
    c = mix(faixa(np.abs(y - k + .012), .0016, .0004) * bi * .7, c, "#0E0908")
    c, r = pesponto(t, c, r, bi, y - k, x + z * .6)
    # biqueira e calcanhar raspados até ao cru
    bic = np.maximum(faixa(y + (n - .5) * .09, -.165, -.218), .7 * faixa(y, .030, .060) * (z < .07)) * faixa(z, .085, .030)
    c = mix(bic * faixa(n2 * .6 + n * .4, .40, .56) * .50 * bota, c, "#6C594A")
    ri = t.golpes(105, 9 if t.leve else 22, .030, .0007, bota & (z < .09))
    c = mix(ri * .50, c, "#8F7A64")
    t.h -= .0006 * ri + .0006 * bic * (n2 - .4)
    r = r + .16 * bic
    # sola e vira
    so = faixa(z, .0105, .0085) * bota
    c = mix(so * .85, c, "#1C1613")
    c = mix(faixa(np.abs(z - .0115), .0018, .0004) * bota * .8, c, "#070504")
    c, r = pesponto(t, c, r, bota & (t.N[:, 2] > -.5), z - .0165, np.where(np.abs(t.N[:, 0]) > .6, y, x), vao=.011, comp=.0070)
    # lama seca: crosta clara gretada em baixo, salpicos até meia canela
    cro = faixa(z + (n - .5) * .085 + (n2 - .5) * .040, .027, .008) * bota
    _, tom = t.celulas(.013, 106)
    sal = faixa(t.ruido(.0095, 107, 3, .6), .655, .70) * faixa(z, .30, .03) * bota
    cor = mix(faixa(n2, .40, .62), "#403731", "#62574D") * (.86 + .28 * tom)[:, None]
    c = mix(cro * .66, c, cor)
    c = mix(sal * .62, c, "#6E6256")
    c = mix(faixa(z + (n - .5) * .16, .16, .02) * bota * .14, c, "#54483F")                   # pó
    t.h += .0016 * cro * (n2 - .2) + .0008 * sal
    r = np.where(bota, np.maximum(r, .93 * np.maximum(cro, sal)), r)
    c = mix(faixa(z + (n - .5) * .05, .435, .47) * bota * .6, c, "#140E0C")                   # debaixo da dobra
    return c, r


def couro_claro(t):
    """Camurça das dobras: pelo curto penteado, nódoas, beira clara, linha escura."""
    c, r, m = la(t, ("#7E7061", "#6F6254", "#574B40", "#2E2620", "#978974"), .0040, 1.0)
    n, n2 = t.ruido(.040, 111, 5, .7), t.ruido(.010, 112, 4, .7)
    afaga = t.ruido(.030, 113, 4, .6, (1, 1, .5))
    c = c * (1 + (afaga - .5) * 1.3)[:, None]                         # o pelo penteado para um lado e para o outro
    c = mix(faixa(n, .52, .68) * .50, c, "#453A31")
    c = mix(faixa(t.beira + (n2 - .5) * .008, .0065, .0015) * .60, c, "#A59680")
    c = mix(faixa(t.P[:, 2] + (n - .5) * .09, .475, .435) * .40, c, "#4A3F36")
    t.h += .0009 * (n2 - .5)
    c, r = pesponto(t, c, r, np.ones(len(r), bool), t.beira - .012, t.corre, LINHA_ESCURA)
    return c, np.clip(r, .90, 1), m


# --------------------------------------------------------------------------
# Ferro, chifre, luar
# --------------------------------------------------------------------------
def ferro(t):
    """Ferro escovado e sujo: fio claro na aresta, ferrugem parda e gordura nos cantos."""
    n1, n2, n3 = t.ruido(.050, 121, 5, .64), t.ruido(.016, 122, 5, .7), t.ruido(.006, 123, 3, .7)
    c = mix(faixa(n1, .38, .62), "#78767A", "#55535A")
    c = mix(faixa(n2, .48, .68) * .55, c, "#3A3436")
    fu = faixa(t.ao + (n2 - .5) * .8, .62, .22)
    fu = np.maximum(fu, faixa(t.viva + (n3 - .5) * .003, .0035, .0060) * faixa(n2, .44, .60) * .6)
    c = mix(faixa(n2 * .5 + n1 * .5, .53, .64) * .38, c, "#584237")
    c = mix(fu * .85, c, "#171314")
    g = np.where(t.eh("fivela_cravo", "ombreira_cravo"), faixa(n2, .4, .6) * .5, 1) * faixa(t.viva + (n2 - .5) * .0030, .0021, .0006) * (1 - .45 * fu)
    c = mix(g * .90, c, "#C6C3C5")
    ri = t.golpes(124, 30 if not t.leve else 8, .010, .0004)
    c = mix(ri * .45, c, "#A5A2A5")
    r = .48 + (n2 - .5) * .7 + .24 * fu - .10 * g
    t.h += .0008 * (n2 - .5) + .0004 * (n3 - .5) - .0003 * ri
    return c, np.clip(r, .30, .82), np.clip(.92 - .60 * fu, .25, .95)


def chifre(t):
    """Placa de chifre: veio comprido, fundo castanho junto ao aro, riscos finos."""
    v, n = t.ruido(.018, 131, 5, .7, (1.2, 1, .14)), t.ruido(.030, 132, 5, .66)
    c = mix(faixa(v, .36, .64), "#A5937A", "#7F6E5C")
    c = mix(faixa(n, .50, .68) * .5, c, "#6A543F")
    c = mix(faixa(v, .64, .76) * .28, c, "#CDC0AA")
    c = mix(faixa(t.beira + (n - .5) * .008, .0060, .0010) * .75, c, "#32251C")
    ri = t.golpes(133, 25, .016, .0004)
    c = mix(ri * .30, c, "#E2D6C0")
    t.h += .0006 * (v - .5)
    return c, np.clip(.48 + (n - .5) * .6, .38, .64), np.zeros(len(n), np.float32)


def luar(t):
    """O corte: miolo claro, prata, violeta ao chegar à parede. Apagado é couro cru arroxeado."""
    import capa_fina as Cf
    n = t.ruido(.060, 141, 4, .55) - .5
    fi = t.ruido(.0080, 142, 4, .7, (1, 1, .12))
    k, e0 = np.zeros(len(n), np.float32), np.zeros(len(n), np.float32)
    for nome, forca in ACESO.items():
        q = t.eh(nome)
        if not q.any():
            continue
        if nome == "marca_luz":
            d = -Cf.marca(t.P[q, 0].astype(float), t.P[q, 2].astype(float)) / .0195
        else:
            X = t.P[q] - t.P[q].mean(0)
            d = 1 - np.abs(X @ np.linalg.svd(X[::7], full_matrices=False)[2][1]) / .0125
        k[q], e0[q] = np.clip(d + n[q] * .45, 0, 1), forca
    e = mix(faixa(k, .03, .36), LUAR["parede"], mix(faixa(k, .28, .66), LUAR["passagem"], mix(faixa(k, .66, .98), LUAR["corpo"], LUAR["miolo"])))
    e = e * (e0 * faixa(k, .0, .7, .55, 1.0) * faixa(fi, .3, .7, .90, 1.05))[:, None]
    c = mix(faixa(k, .05, .40), "#3E3552", mix(faixa(k, .35, .95), "#5A5068", "#8C8693")) * faixa(fi, .3, .7, .88, 1.06)[:, None]
    t.h += .0005 * (fi - .5)
    return c, np.full(len(n), .80, np.float32), np.zeros(len(n), np.float32), e


# --------------------------------------------------------------------------
# Cara
# --------------------------------------------------------------------------
def _olho(ps):
    return np.mean([(p.V.min(0) + p.V.max(0)) / 2 * [1 if p.V[:, 0].mean() > 0 else -1, 1, 1] for p in ps if p.nome.startswith("olho_")], 0)


def pele(t, ps, mascara):
    """44 anos ao sol e ao vento: testa vincada, olheiras, pés de galinha, nariz e maçãs queimados."""
    import rosto
    x, y, z = t.P.T
    n1, n2, n3 = t.ruido(.050, 151, 5, .64), t.ruido(.012, 152, 4, .7), t.ruido(max(.0032, t.passo * 1.6), 153, 2, .7)
    c = mix(faixa(n1, .36, .66), "#96705C", "#7E5B4A") * (1 + (n2 - .5) * .70)[:, None]
    o = _olho(ps)
    u, w = np.abs(x) - o[0], z - o[2]
    fr = faixa(y, -.060, -.100)
    g = lambda a, b, la_, lb: np.exp(-((u - a) / la_) ** 2 - ((w - b) / lb) ** 2) * fr  # noqa: E731
    sol = np.maximum(np.exp(-(x / .013) ** 2 - ((z - o[2] + .012) / .024) ** 2) * fr * .9, np.maximum(g(.004, -.030, .024, .012) * .8, faixa(w, .030, .055) * .55 * fr))
    c = mix(sol * faixa(n1, .36, .62, .40, .75), c, "#7E4636")
    sd, st = t.celulas(.0060, 154)
    c = mix(faixa(sd, .18, .34) * (st > .78) * faixa(n1, .44, .56) * fr * .30, c, "#5E3A2C")
    su, ol = (q.astype(np.float32) for q in rosto.sombra(t.P.astype(float)))
    c = mix(ol * .48, c, "#6A4647")
    c = mix(su * .62, c, "#4E2F26")
    # pés de galinha: três vincos a abrir do canto de fora
    pg = np.zeros(len(x), np.float32)
    for k, (i, l_) in enumerate(((.42, .017), (.05, .020), (-.36, .016))):
        s = (u - .0185) / l_
        li = w + .001 - np.tan(i) * (u - .0150) - .0009 * np.sin(u * 420 + k * 2 + np.sign(x))
        pg = np.maximum(pg, np.exp(-(li / .0008) ** 2) * faixa(s, .0, .22) * faixa(s, 1.1, .55))
    pg = pg * faixa(y, -.050, -.080)
    c = mix(pg * .55, c, "#53332A")
    t.h += -.0006 * pg + .00022 * (n3 - .5) + .0004 * (n2 - .5)
    # entre as sobrancelhas
    gl = np.exp(-((np.abs(x) - .0062 - .10 * (w - .018)) / .0010) ** 2) * faixa(w, .010, .016) * faixa(w, .034, .024) * fr
    c = mix(gl * .5, c, "#53332A")
    t.h -= .0005 * gl
    # sombra de quem usa máscara: a cor apaga o degrau junto ao nariz
    d = mascara(t.P)
    c = mix(faixa(d + (n2 - .5) * .006, .0190, .0020) * .50, c, "#4A2E25")
    c = mix(faixa(d + (n2 - .5) * .004, .0075, .0010) * .72, c, "#321F19")
    c = mix(faixa(t.ao + (n1 - .5) * .3, .50, .10) * .75, c, "#22140F")
    if t.leve:                                                        # na leve a sobrancelha é pintada
        h = np.interp(u, [-.019, -.009, .004, .016, .027], [.0135, .0152, .0175, .0180, .0140])
        q = faixa(np.abs(w - h) / np.interp(u, [-.021, -.018, .004, .027], [.0005, .0028, .0030, .0010]), 1.6, .6) * fr * (np.abs(u) < .028)
        c = mix(q * .95, c, "#1E1511")
    return c, np.clip(.58 + (n2 - .5) * .6 - .08 * sol, .42, .8), np.zeros(len(x), np.float32)


def sobrancelha(t):
    x, z = np.abs(t.P[:, 0]), t.P[:, 2]
    g = grao(np.stack([(x - .8 * z) / .0011, (z + .3 * x) / .009, 0 * x], 1).astype(np.float32), 1., 161)
    c = mix(faixa(g, .2, .8), "#1E1612", "#3A2D25")
    t.h += .0004 * g
    c = mix(faixa(t.beira + (g - .5) * .0026, .0015, .0002) * .80, c, "#6E5042")                   # a beira desfaz-se na pele
    return mix((g > .90) * .30, c, "#837A72"), np.full(len(x), .8, np.float32), np.zeros(len(x), np.float32)


def olhos(t, ps):
    o = _olho(ps)
    dx, dz = np.abs(t.P[:, 0]) - o[0], t.P[:, 2] - o[2] + .001
    a = np.hypot(dx, dz) / .0066
    c = mix(faixa(t.ruido(.0030, 171, 3), .40, .66), "#BDB2A6", "#9C8275")
    c = mix(faixa(a, 1.1, 2.0) * .45, c, "#7E5A4C")
    ir = mix(faixa(a + np.sin(np.arctan2(dz, dx) * 15) * .06, .45, .85), "#8A6038", "#543A26")
    ir = mix(faixa(a, .80, 1.0), ir, "#1E120B")
    c = mix(faixa(a, 1.06, .96), c, ir)
    c = mix(faixa(a, .46, .38), c, "#030202") * faixa(dz, .0075, .0015, .40, 1)[:, None]
    return c, np.full(len(a), .18, np.float32), np.zeros(len(a), np.float32)


# --------------------------------------------------------------------------
def _inclina(normal, h, o):
    """Soma à normal tangente o declive do relevo miúdo, medido ao dobro do tamanho."""
    H, W = h.shape
    out, i = [], np.where(o["cheio"], o["peca"], -1)
    for ax, s in ((1, o["sx"]), (0, o["sy"])):
        ok = (np.roll(i, -1, ax) == i) & (np.roll(i, 1, ax) == i) & (i >= 0)
        out.append(np.clip(np.where(ok, (np.roll(h, -1, ax) - np.roll(h, 1, ax)) / (2 * s), 0), -.9, .9))
    m = lambda x: x.reshape(H // 2, 2, W // 2, 2).mean((1, 3))  # noqa: E731
    n = normal / np.maximum(normal[..., 2:], .2)
    n = np.stack([n[..., 0] - m(out[0]), n[..., 1] + m(out[1]), np.ones((H // 2, W // 2))], -1)      # linha 0 em cima: v cresce ao contrário
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def pinta(ps, m, todas):
    leve = sum(len(p.F) for p in todas) < 10000
    o = superficie(ps, m, todas, leve)
    H, W = m["ids"].shape
    cor, orm, emi, h = (np.zeros((H, W, k), np.float32) for k in (3, 3, 3, 1))
    h = h[..., 0]
    masc = [p.V[p.F].mean(1) for p in ps if p.nome == "mascara"] + [p.V for p in ps if p.nome == "mascara"]
    arv = cKDTree(np.vstack(masc)) if masc else None
    faz = dict(ardosia=ardosia, calca=calca, prata=prata, couro_capa=couro_capa, couro_capuz=couro_capuz, couro_peitoral=couro_peitoral, couro_negro=couro_negro, couro_castanho=couro_castanho, couro_claro=couro_claro,
               ferro=ferro, chifre=chifre, luar=luar, sobrancelha=sobrancelha, olhos=lambda t: olhos(t, ps), pele=lambda t: pele(t, ps, lambda P: arv.query(P, workers=FIOS)[0].astype(np.float32)))
    for i, nome in enumerate(relevo.IDS):
        q = (m["ids"] == i) & o["cheio"]
        if nome == "vazio" or not q.any():
            continue
        t = Texels(m, o, q, leve)
        c, r, k, *e = faz[nome](t)
        cor[q] = c * faixa(t.ao, .0, .7, .62, 1)[:, None]             # o .fbx não leva a oclusão ligada: parte fica na cor
        orm[q] = np.stack([t.ao, r, k], 1)
        h[q] = t.h
        if e:
            emi[q] = e[0]
    viz = ndi.distance_transform_edt(~o["cheio"], return_distances=False, return_indices=True)
    cor, orm, emi = (x[tuple(viz)] for x in (cor, orm, emi))
    media = lambda x: x.reshape(H // 2, 2, W // 2, 2, 3).mean((1, 3))  # noqa: E731
    return dict(cor=srgb(media(cor)).astype(np.float32), normal=(_inclina(m["normal"], h, o) * .5 + .5).astype(np.float32), orm=np.clip(media(orm), 0, 1).astype(np.float32), emissao=srgb(media(emi)).astype(np.float32))
