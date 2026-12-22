"""Pintores dos kits (ouro, prata, osso tingido, luz, cristal, linho) e réguas de desenho no pano.
Todos seguem o contrato do estudio/texturas.pintar_pecas: recebem os campos por texel e devolvem cor LINEAR final."""
from __future__ import annotations

import contextlib
import json
import math
import pathlib
import re

import bpy
import bmesh  # noqa: I001 (depois do bpy)
import numpy as np
from scipy.spatial import cKDTree

import materiais as MAT
import texturas as T

L, sd, _mix = T.lin_hex, T.suave_degrau, MAT._mix


def metal(claro, fundo, sujo="#2A1C10", escuro=0.42, polido=1.0, rug=0.30, risco=0.25):
    """Metal nobre (ouro velho, prata): corpo cheio e com brilho, sulco escuro atrás da beirada, quina polida.
    `claro` = teto (pal do material), `fundo` = cor da pátina nos vales."""
    def f_(c):
        f, d, s, gasto, cav, ao = MAT._campos_placa(c, (0.35, 1.0))
        pos = c["pos"]
        m1, m2 = T.ruido3(pos, 0.030, 201, 4), T.ruido3(pos, 0.005, 202, 3)
        ris = 1 - sd(0.0, 0.07, np.abs(T.ruido3(pos @ MAT._giro(35) * np.array([1, 1, 0.08], np.float32), 0.0022, 203, 1) - 0.5))
        sulco = np.exp(-((d - 0.0062) / 0.0014) ** 2) * (d < 0.045)
        g = np.clip(gasto * (0.65 + 0.7 * m1), 0, 1)
        vale = np.clip(1.1 * cav + 0.75 * sulco + 0.9 * (1 - ao) ** 1.5, 0, 1) * (1 - g)
        k = (escuro + 0.30 * m1 + 0.10 * m2) * (1 + risco * 0.4 * ris)
        k = k * (1 - g) + polido * g
        cor = _mix(L(claro)[None, :] * k[:, None], L(fundo)[None, :] * (0.7 + 0.6 * m2)[:, None], 0.85 * vale)
        cor = _mix(cor, L(sujo)[None, :] * np.ones((len(k), 1), np.float32), 0.6 * sd(0.72, 1.0, vale))
        cor = cor * (0.30 + 0.70 * ao)[:, None]
        r = rug + 0.12 * (m1 - 0.5) + 0.22 * vale - 0.10 * g
        return dict(cor=cor, rug=np.clip(r, 0.16, 0.8), met=1 - 0.55 * sd(0.6, 1.0, vale),
                    h=0.35 * np.exp(-(d / 0.004) ** 2) - 0.35 * sulco - 0.04 * ris)
    return f_


def tingido(pintor, tom, quina=None, k_quina=0.8):
    """Reaproveita um pintor (osso, placa, madeira...) e troca a matiz: guarda a luz e a sombra dele.
    `tom` = cor no ponto médio do desenho; `quina` = cor da beirada gasta (leitura do osso negro)."""
    def f_(c):
        r = pintor(c)
        lum = r["cor"] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        lum = lum / max(float(np.percentile(lum, 60)), 1e-4)
        cor = L(tom)[None, :] * np.clip(lum, 0, 2.2)[:, None]
        if quina:
            _, d, _, gasto, cav, ao = MAT._campos_placa(c, (0.35, 1.0))
            g = np.clip(np.maximum(gasto, MAT._quina(c, c["mat"], 0.004)) * k_quina, 0, 1) * (1 - cav) * (0.3 + 0.7 * ao)
            cor = _mix(cor, L(quina)[None, :] * np.ones((len(lum), 1), np.float32), g)
        return {**r, "cor": cor}
    return f_


def linho(cor_hex, gasto_hex=None):
    """Faixas e panos de trama aberta (cinza_mortalha do nível 3, aqui pintado)."""
    def f_(c):
        f = MAT._campos_pano(c)
        cor, k, h = MAT._pano(c, f, L(cor_hex), "tafeta", 0.0022, 0.34, prega=0.0, ao_min=0.18)
        m = T.ruido3(c["pos"], 0.035, 211, 3)
        cor = cor * (0.72 + 0.50 * m)[:, None]
        if gasto_hex:
            cor = _mix(cor, L(gasto_hex)[None, :] * k[:, None], np.clip(1.6 * np.clip(f["fino"] - 0.05, 0, 0.4), 0, 1))
        return dict(cor=cor, rug=0.96, h=h)
    return f_


def luz(cor_hex, nucleo_hex, borda=0.004):
    """Superfície que é só luz: núcleo claro no meio e a cor cheia na beirada. Usar com emissao=1,5 a 3."""
    def f_(c):
        d, _ = T.beirada(c, c["mat"])
        k = sd(0.0, borda, d)
        e = _mix(np.broadcast_to(L(cor_hex), (len(d), 3)), L(nucleo_hex)[None, :], 0.75 * k)
        return dict(cor=e * 0.25, rug=0.6, emi=e)
    return f_


def cristal(cor_hex="#DCE7E1", fundo="#6E7F80"):
    """Cristal de rocha lapidado: claro, liso, com facetas e véus dentro."""
    def f_(c):
        pos, n = c["pos"], c["nrm"]
        veu = T.ruido3(pos, 0.012, 221, 4)
        fac = 0.5 + 0.5 * np.abs(n @ np.array([0.5, -0.6, 0.62], np.float32))
        cor = _mix(np.broadcast_to(L(fundo), pos.shape), L(cor_hex)[None, :], np.clip(0.75 * fac + 0.5 * (veu - 0.4), 0, 1))
        return dict(cor=cor * (0.4 + 0.6 * c["ao"])[:, None], rug=np.full(len(pos), 0.08, np.float32), h=None)
    return f_


# ==========================================================================
# Réguas do desenho no pano
# ==========================================================================
def linha(dist, meia, macio=0.0008):
    """1 no traço de meia largura `meia` (m) em volta de dist = 0."""
    return 1 - sd(meia - macio, meia + macio, np.abs(dist))


def painel(c, f, s):
    """Régua do escapulário para os texels `s`: x (m, 0 = eixo), y (m desde a barra), d (m até a beirada), W (largura)."""
    st, z, d = f["st"][s], c["pos"][s][:, 2], f["borda"][s]
    i_b = np.argsort(z)[: max(20, len(z) // 200)]
    y = MAT._barra_pano(f, s, bool(np.median(st[i_b, 1]) > np.median(st[:, 1])), False)
    perto = (y > 0.03) & (y < 0.09) & (f["folha"][s] == MAT.FORA)
    n = 48
    col = np.clip((st[:, 0] * n).astype(int), 0, n - 1)
    tem = [k for k in range(n) if (perto & (col == k)).sum() > 5]
    meio = np.array([c["pos"][s][perto & (col == k)].mean(0) for k in tem])
    arco = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(meio, axis=0), axis=1))])
    sc = (np.array(tem) + 0.5) / n
    arco = arco / (sc[-1] - sc[0])
    W = float(arco[-1])
    x = np.interp(st[:, 0], sc, arco) + (st[:, 0] - np.clip(st[:, 0], sc[0], sc[-1])) * W
    return x - np.interp(0.5, sc, arco), y, d, W


def barra(c, f, peca="habito_saia"):
    """Régua da barra da saia ou da manga: (máscara, d até a barra, u ao longo da barra em m, t 0 a 1 em volta)."""
    s = (f["peca"] == peca) & (f["folha"] != MAT.AVESSO)
    if not s.any():
        return s, None, None, None
    return s, MAT._barra_pano(f, s), MAT._ao_longo(f, s), f["st"][s, 0]


def curva(x, y, pts, fechada=False):
    """Distância (m) de cada texel a uma linha quebrada (use muitos pontos para a curva sair lisa)."""
    p = np.asarray(pts, np.float32)
    if fechada:
        p = np.vstack([p, p[:1]])
    d = np.full(len(x), 9.0, np.float32)
    for a, b in zip(p[:-1], p[1:]):
        v = b - a
        t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / max(float(v @ v), 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(x - a[0] - t * v[0], y - a[1] - t * v[1]))
    return d


def bordar(cor, k, m, tom, torcido=None):
    """Põe o desenho `m` (0 a 1) na cor `tom`, com fio torcido e a sombra do pano por baixo."""
    t = 1.0 if torcido is None else 0.84 + 0.16 * np.sin(torcido * 2 * np.pi / 0.0032)
    return _mix(cor, L(tom)[None, :] * ((0.55 + 0.45 * k) * t)[:, None], m)


# ==========================================================================
# Kit: nome de cada pedaço (sobrevive ao join)
# ==========================================================================
def _lista():
    return json.loads(bpy.context.scene.get("kit_nomes", "[]"))


def marcar(ob):
    """Grava em cada vértice o nome da peça de origem (`kit_peca`, índice na lista da cena). Não refaz o que já tem."""
    if ob.data.attributes.get("kit_peca"):
        return ob
    li, nome = _lista(), ob.name.split(".")[0]
    if nome not in li:
        li.append(nome)
        bpy.context.scene["kit_nomes"] = json.dumps(li)
    a = ob.data.attributes.new("kit_peca", "INT", "POINT")
    a.data.foreach_set("value", np.full(len(ob.data.vertices), li.index(nome), np.int32))
    return ob


def marcando(juntar):
    """Embrulha uma função de join (obs, nome) para marcar os pedaços antes."""
    def f_(obs, *a, **k):
        for o in obs:
            if o is not None:
                marcar(o)
        return juntar(obs, *a, **k)
    return f_


def nomes(ob):
    """Nomes das peças dentro da malha."""
    li = _lista()
    return [li[i] for i in np.unique(T.attr_np(ob, "kit_peca"))]


# ==========================================================================
# Rachadura: a linha vem do desenho (peito, cabeça, arma) e vira pintura
# ==========================================================================
# tirinhas acesas do rascunho que a textura substitui (casadas por nome; saem da malha)
TIRINHA = re.compile(r"^(omb_\w+_luz\d|mestra_luz|aro_luz|rachadura)$")


@contextlib.contextmanager
def rachadura_na_textura(C):
    """Enquanto o gerador roda: `C.rachaduras` só anota as linhas (a chapa sai lisa, sem o sulco de malha) e a `C.folha`
    da tirinha vira uma fitinha de guia, que anda com a peça até o descanso. `pintar_kit` lê a guia e a apaga."""
    velhas, ult = (C.rachaduras, C.folha), {}

    def rachaduras(c, linhas):
        ult["linhas"] = linhas
        return np.full(c.a.shape, 99.0, np.float32)

    def folha(nome, c, d2, baixo, cima, mat, *a, **k):
        if not TIRINHA.match(nome):
            return velhas[1](nome, c, d2, baixo, cima, mat, *a, **k)
        cima, partes = np.broadcast_to(np.asarray(cima, float), c.a.shape), []
        for pts, meia in ult["linhas"]:
            p = np.asarray(pts, float)[::3]
            n, t = len(p), np.linspace(0, 1, len(p))
            g = np.gradient(p, axis=0)
            g = np.stack([-g[:, 1], g[:, 0]], 1) / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)
            w = meia * (np.interp(t, [0, .06, .8, 1], [.45, 1, .85, .25]) if meia < 2 else np.interp(t, [0, .08, .9, 1], [.7, 1, 1, .5]))
            q = np.stack([p + g * w[:, None], p - g * w[:, None]], 1).reshape(-1, 2)
            i, j = c.ij(q[:, 0], q[:, 1])
            h = C.ndi.map_coordinates(cima, [i, j], order=1, mode="nearest")
            f = [t_ for k in range(n - 1) for t_ in ((2 * k, 2 * k + 1, 2 * k + 3), (2 * k, 2 * k + 3, 2 * k + 2))]
            v = c.mundo(i, j, h)
            # a face olha para fora da peça
            nf = np.cross(v[f[0][1]] - v[f[0][0]], v[f[0][2]] - v[f[0][0]])
            partes.append((v, f if nf @ c.normal(i[:1], j[:1])[0] > 0 else [x[::-1] for x in f]))
        ob = C.V.objeto(nome, partes, mat)
        ob.data.normals_split_custom_set([tuple(x.vector) for x in ob.data.corner_normals])
        return ob
    C.rachaduras, C.folha = rachaduras, folha
    try:
        yield
    finally:
        C.rachaduras, C.folha = velhas


def _ler_guia(ob, quais, passo=0.0006, salto=0.022):
    """Linha de centro das fitinhas de `ob` (vértices `quais`, aos pares esquerda/direita): pontos (m), normal para fora e
    meia largura. Na arma a tirinha é de quadrados soltos (4 vértices cada): os pares são (0, 1) e (3, 2)."""
    me = ob.data
    co = np.zeros(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co, nv = co.reshape(-1, 3), np.zeros((len(me.vertices), 3), np.float32)
    for p in me.polygons:
        for i in p.vertices:
            nv[i] += p.normal
    q, n = co[quais], nv[quais]
    if len(quais) == 4 * len([1 for p in me.polygons if len(p.vertices) == 4 and quais[0] <= p.vertices[0] <= quais[-1]]):
        q, n = (x.reshape(-1, 4, 3)[:, [0, 1, 3, 2]].reshape(-1, 3) for x in (q, n))
        liga = np.tile([True, False], len(q) // 4)[: len(q) // 2 - 1]
    else:
        liga = None
    m, w = (q[::2] + q[1::2]) / 2, np.linalg.norm(q[::2] - q[1::2], axis=1) / 2
    n = n[::2] + n[1::2]
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    P, N, W = [], [], []
    for k in range(len(m) - 1):
        c = np.linalg.norm(m[k + 1] - m[k])
        if (liga is not None and not liga[k]) or c > salto:
            continue
        t = np.linspace(0, 1, max(2, int(c / passo) + 1))[:, None]
        P.append(m[k] + (m[k + 1] - m[k]) * t)
        W.append((w[k] + (w[k + 1] - w[k]) * t)[:, 0])
        N.append(np.repeat(n[k][None], len(t), 0))
    return np.vstack(P).astype(np.float32), np.vstack(N).astype(np.float32), np.concatenate(W).astype(np.float32)


def _tirar(ob, ids):
    """Apaga da malha os pedaços cujo índice de nome está em `ids`."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    lay = bm.verts.layers.int["kit_peca"]
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[lay] in ids], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()


# ==========================================================================
# Campos da peça e pintores de superfície
# ==========================================================================
def _amostrar(obs, dens=1.5e-6, rg=np.random.default_rng(3)):
    """Pontos e normais espalhados nas faces (1 a cada `dens` m²)."""
    P, N = [np.zeros((0, 3), np.float32)], [np.zeros((0, 3), np.float32)]
    for ob in obs:
        me = ob.data
        me.calc_loop_triangles()
        co = np.array([v.co for v in me.vertices], np.float32)
        t = np.array([x.vertices[:] for x in me.loop_triangles])
        A, B, C_ = co[t[:, 0]], co[t[:, 1]], co[t[:, 2]]
        n = np.cross(B - A, C_ - A)
        a = np.linalg.norm(n, axis=1)
        k = np.repeat(np.arange(len(t)), np.clip(a / 2 / dens, 1, 3000).astype(int))
        u, v = rg.random((2, len(k), 1)).astype(np.float32)
        f = u + v > 1
        u, v = np.where(f, 1 - u, u), np.where(f, 1 - v, v)
        P.append(A[k] + (B[k] - A[k]) * u + (C_[k] - A[k]) * v)
        N.append((n / np.maximum(a, 1e-12)[:, None])[k])
    return np.vstack(P).astype(np.float32), np.vstack(N).astype(np.float32)


def _ao_longo_do_osso(P, pos, raio=0.013, grade=0.004):
    """Direção de cada texel ao longo do osso: o eixo maior dos pontos da superfície em volta (costela, garra, vértebra)."""
    ch, inv = np.unique(np.round(pos / grade).astype(np.int32), axis=0, return_inverse=True)
    q = ch.astype(np.float32) * grade
    t = cKDTree(P)
    _, i = t.query(q, k=60, distance_upper_bound=raio)
    ok = i < len(P)
    V_ = np.where(ok[..., None], P[np.minimum(i, len(P) - 1)], 0)
    n = np.maximum(ok.sum(1), 1)[:, None]
    d = np.where(ok[..., None], V_ - (V_.sum(1) / n)[:, None], 0)
    _, v = np.linalg.eigh(np.einsum("nki,nkj->nij", d, d))
    return v[:, :, 2][inv.ravel()].astype(np.float32)


def _fio(pos, e, celula, semente, oitavas=2, comp=0.007, n=5):
    """Ruído esticado na direção `e`: o grão do osso, as estrias da forja."""
    return sum(T.ruido3(pos + e * x, celula, semente, oitavas) for x in np.linspace(-comp, comp, n, dtype=np.float32)) / n


def _estica(x, a=2, b=98):
    lo, hi = np.percentile(x, [a, b])
    return np.clip((x - lo) / max(hi - lo, 1e-6), 0, 1)


def chapa_forjada(g, p, pal):
    """Metal preto de forja: pancadas rasas e largas, tom que varia devagar, beirada gasta fria, fuligem fosca na fresta."""
    pos, cor = g["pos"], L(pal[p["cor"]]["hex"])
    m1, m2, m3 = T.ruido3(pos, 0.045, 401, 3), T.ruido3(pos, 0.011, 402, 3), T.ruido3(pos, 0.0022, 403, 2)
    ent = pos + 0.006 * (np.stack([m1, m2, m3], 1) - 0.5)
    d1, _, cel = T.voronoi3(ent, p["martelo"], 404)
    ris = 1 - sd(0.0, 0.05, np.abs(T.ruido3(pos @ MAT._giro(28) * np.array([1, 1, 0.06], np.float32), 0.0026, 405, 1) - 0.5))
    ris = ris * sd(0.50, 0.68, m2)
    # beirada: fio estreito na aresta viva, falhado, e o esfregão mais largo por trás dele
    falha = sd(0.30, 0.62, 0.6 * m2 + 0.4 * m3)
    fio = np.where(np.isin(g["nome"], p.get("sem_fio", ())), 0.25, 1) * np.clip(np.exp(-(g["viva"] / 0.0011) ** 1.6) * (0.25 + 0.95 * falha) + 0.5 * sd(0.75, 1.0, g["quina"]) * np.exp(-g["viva"] / 0.0025) * falha, 0, 1)
    esf = np.clip(np.exp(-(g["viva"] / 0.0060) ** 1.2) * 0.40, 0, 1) * (0.2 + 0.9 * m3)
    fresta = np.clip(0.9 * g["cav"] + 1.25 * sd(0.80, 0.25, g["ao"]), 0, 1) * (1 - 0.8 * fio)
    k = (0.30 + 0.95 * m1) * (0.80 + 0.40 * cel) * (0.90 + 0.25 * (m2 - 0.5)) * (1 + 0.9 * ris)
    frio = np.stack([1 - p["azul"] * 0.5 * m1, np.ones_like(m1), 1 + p["azul"] * (m1 - 0.2)], 1)
    c = cor[None] * k[:, None] * frio
    c = _mix(c, L(p["beira"])[None] * (0.55 + 0.6 * m3)[:, None], 0.20 * esf)
    c = _mix(c, L(p["beira"])[None] * (0.65 + 0.5 * m3)[:, None], 0.90 * fio)
    c = _mix(c, L(p["sujo"])[None] * (0.6 + 0.9 * m3)[:, None], 0.88 * fresta)
    c = c * (0.16 + 0.84 * g["ao"] ** 1.3)[:, None]
    rug = p["rug"] + 0.20 * (m1 - 0.5) + 0.14 * (cel - 0.5) * 0.6 + 0.10 * (m3 - 0.5) + 0.42 * fresta - 0.10 * fio + 0.08 * ris
    h = -p["fundo"] * np.exp(-(d1 / 0.46) ** 2) - 0.03 * ris + 0.035 * (m3 - 0.5)
    return dict(cor=c, rug=np.clip(rug, 0.20, 0.95), met=1 - 0.9 * sd(0.45, 0.9, fresta), h=h)


def osso_poroso(g, p, pal):
    """Osso negro: fosco e seco, grão ao longo da peça, poros furados, fendas finas, quina roída cor de cinza."""
    pos, e = g["pos"], g["eixo"]
    m1, m2 = T.ruido3(pos, 0.030, 421, 3), T.ruido3(pos, 0.008, 422, 3)
    veio = _estica(_fio(pos, e, 0.0030, 424))
    larg = _estica(_fio(pos, e, 0.0085, 425, 2, 0.014))
    poro = (1 - sd(0.24, 0.36, _fio(pos, e, 0.0017, 426, 1, 0.0011, 3))) * sd(0.35, 0.65, 0.5 * m2 + 0.5 * m1)
    fenda = (1 - sd(0.0, 0.045, np.abs(_fio(pos, e, 0.0062, 427, 2, 0.012) - 0.5))) * sd(0.50, 0.64, m1)
    gume = np.clip(np.exp(-(g["viva"] / 0.0016) ** 1.3) * 0.85 + 0.65 * sd(0.45, 0.95, g["quina"]), 0, 1) * sd(0.18, 0.62, 0.5 * m2 + 0.5 * veio)
    cav = np.clip(0.9 * g["cav"] + 1.2 * sd(0.85, 0.30, g["ao"]), 0, 1)
    k = (0.32 + 0.48 * larg + 0.36 * veio) * (0.62 + 0.70 * m1)
    c = L(pal[p["cor"]]["hex"])[None] * k[:, None]
    c = _mix(c, L(p["beira"])[None] * (0.55 + 0.55 * veio)[:, None], 0.72 * gume)
    c = _mix(c, L(p["sujo"])[None], np.clip(0.80 * cav * (1 - 0.6 * gume) + 0.48 * poro + 0.85 * fenda, 0, 0.94))
    c = c * (0.14 + 0.86 * g["ao"] ** 1.3)[:, None]
    rug = p["rug"] + 0.10 * (veio - 0.5) + 0.12 * cav - 0.16 * gume
    h = 0.10 * veio + 0.22 * larg - 0.26 * poro - 0.30 * fenda
    return dict(cor=c, rug=np.clip(rug, 0.45, 1), met=np.zeros(len(k), np.float32), h=h)


def _brasa(t, pal, p):
    """t = 0 na crosta, 1 no núcleo quase branco: crosta preta, brasa escura, cor cheia, núcleo."""
    lz, nu = L(pal[p["luz"]]["hex"]), L(pal[p["nucleo"]]["hex"])
    lz = lz / lz.max()
    e = np.zeros((len(t), 3), np.float32)
    e = _mix(e, (lz * [0.9, 0.55, 0.42])[None].astype(np.float32) * 0.42, sd(0.06, 0.30, t))
    e = _mix(e, lz[None].astype(np.float32), sd(0.28, 0.60, t))
    return _mix(e, nu[None], sd(0.66, 0.98, t))


def luz_viva(g, p, pal):
    """Fresta acesa: a luz é um rio no meio, com crosta escura que avança das margens; nunca uma cor chapada."""
    pos, e = g["pos"], g["eixo"]
    m1, m2, m3 = T.ruido3(pos, 0.024, 441, 3), T.ruido3(pos, 0.0075, 442, 3), T.ruido3(pos, 0.0022, 443, 2)
    f1 = _fio(pos + 0.004 * (m2[:, None] - 0.5), e, 0.0072, 444, 2, 0.010)
    rio = 1 - np.clip(np.abs(f1 - 0.5) / 0.085, 0, 1)                                     # veios do núcleo, ao longo da peça
    m = np.clip(g["miolo"] + 0.20 * (m2 - 0.5), 0, 1)
    casca = sd(0.55, 0.72, _estica(0.6 * _fio(pos, e, 0.0070, 445, 2, 0.008) + 0.4 * m2)) * p["crosta"] * (1 - m)
    forte = np.isin(g["nome"], p["forte"])                                                 # as que têm de ler de longe
    casca = casca * (1 - 0.7 * forte)
    t = p["base"] + 0.20 * forte + (0.26 + 0.22 * m1) * m ** 1.4 + 0.34 * sd(0.62, 0.98, m) * (0.35 + 1.1 * m1) + 0.16 * rio * m - 0.35 * casca
    t = np.clip(t, 0.02, 1)
    em = _brasa(t, pal, p) * p["forca"]
    crosta = 1 - sd(0.08, 0.34, t)
    c = L(p["sujo"])[None] * (0.5 + 1.5 * m3)[:, None] * crosta[:, None]
    return dict(cor=c.astype(np.float32), rug=0.85 * np.ones(len(t), np.float32), met=np.zeros(len(t), np.float32), h=0.5 * crosta, emi=em)


def rachar(g, r, p, pal):
    """Rachadura acesa por cima do que já está pintado: núcleo quase branco, cor, beirada em brasa, lábio queimado que
    levanta, luz que lambe a chapa em volta e fendas mortas que saem dela."""
    if g["racha"] is None:
        return
    d, w, face = g["racha"], g["racha_w"] * p["largura"], g["racha_face"]
    pos = g["pos"]
    m1, m2, m3 = T.ruido3(pos, 0.026, 461, 2), T.ruido3(pos, 0.0050, 462, 2), T.ruido3(pos, 0.0018, 463, 2)
    d = np.maximum(d + 0.0016 * (m2 - 0.5) + 0.0006 * (m3 - 0.5), 0)                       # beirada dentada
    w = w * (0.25 + 1.25 * sd(0.22, 0.80, m1))
    vivo = (0.55 + 0.9 * sd(0.25, 0.7, m1)) * face                                          # trechos que quase apagam
    x = d / np.maximum(w, 3e-4)
    t = np.clip(1.12 - 0.80 * x, 0, 1) * np.clip(vivo, 0, 1)
    dentro = (x < 1.35) & (face > 0.5)
    e = _brasa(np.where(dentro, t, 0), pal, p) * p["forca"]
    lz = L(pal[p["luz"]]["hex"])
    # fendas mortas: quebram a chapa a partir do tronco, sem luz
    a = np.abs(T.ruido3(pos + 0.004 * (m2[:, None] - 0.5), 0.017, 464, 2) - 0.5)
    morta = (1 - sd(0.006, 0.020, a)) * np.exp(-(np.maximum(d - w, 0) / 0.0095) ** 2) * face
    labio = np.exp(-((d - 1.45 * w) / 0.0011) ** 2) * face
    queima = np.exp(-(np.maximum(d - w, 0) / 0.0042) ** 1.3) * face
    halo = (0.10 * np.exp(-np.maximum(d - w, 0) / 0.0030) + 0.012 * np.exp(-np.maximum(d - w, 0) / 0.0110)) * face * np.clip(vivo, 0, 1) * (0.6 + 0.8 * m2)
    esc = np.clip(0.80 * queima + 0.90 * morta, 0, 0.95)
    r["cor"] = r["cor"] * (1 - esc)[:, None] + L(p["sujo"])[None] * esc[:, None]
    r["cor"] = _mix(r["cor"], L(p["beira"])[None] * 0.40, 0.55 * labio * sd(0.35, 0.7, m2))
    r["cor"] = r["cor"] * np.where(dentro, 0.15, 1.0)[:, None]
    r["emi"] = np.maximum(r["emi"], e) + lz[None] * (halo * ~dentro)[:, None]
    r["rug"] = np.clip(r["rug"] + 0.40 * queima, 0, 0.95)
    r["met"] = r["met"] * (1 - 0.8 * np.maximum(queima, dentro))
    r["h"] = r["h"] - 1.3 * sd(1.25, 0.55, x) * face + 0.35 * labio - 0.30 * morta


# o que muda de nível para nível: superfície -> (pintor, parâmetros). As cores de `kits.json` entram pelo nome.
FORTES = ("mascara_luz", *(f"medula{i}" for i in range(14)), "vao", "fundo_da_boca", "fecho_brasa")
NIVEIS = {
    6: dict(
        superficie={
            "metal_preto": (chapa_forjada, dict(cor="metal_preto", beira="#A9A6D2", sujo="#0A090C", rug=0.40, martelo=0.017, fundo=0.60, azul=0.55, sem_fio=("tira",))),
            "quina": (chapa_forjada, dict(cor="metal_preto", beira="#A9A6D2", sujo="#0A090C", rug=0.38, martelo=0.010, fundo=0.25, azul=0.4)),
            "osso_negro": (osso_poroso, dict(cor="osso_negro", beira="#8C859C", sujo="#08070A", rug=0.80)),
            "luz": (luz_viva, dict(cor="luz", luz="luz", nucleo="nucleo", sujo="#0A080D", base=0.22, crosta=1.0, forte=FORTES, forca=1.0)),
            "nucleo": (luz_viva, dict(cor="nucleo", luz="luz", nucleo="nucleo", sujo="#0A080D", base=0.50, crosta=0.5, forte=(), forca=1.0)),
        },
        racha=dict(luz="luz", nucleo="nucleo", sujo="#050407", beira="#A9A6D2", largura=0.64, forca=1.0),
        # peças sem linha no desenho: plano que corta a peça (nome, normal, posição 0 a 1, meia largura mm, semente)
        rachas_soltas=(("biqueira_", (1, .15, .1), .36, 2.2, 0), ("biqueira_", (.2, 1, .5), .55, 1.7, 1), ("asa", (.3, .4, 1), .42, 2.4, 2),
                       ("cano", (.2, .3, 1), .5, 1.8, 3), ("esterno", (.25, 0, 1), .24, 2.0, 4), ("esterno", (-.3, 0, 1), .72, 2.0, 5),
                       ("sacro_aro", (.1, 0, 1), .5, 1.6, 6), ("cranio", (1, .2, .3), .66, 1.8, 7)),
        derrama=dict(luz="luz", forca=0.30, alcance=0.010),
        teto="#B4B1DA",
    ),
}


def _campos(c, cfg, guia, luzes, solidos, sup):
    """Os campos por texel que os pintores usam (peça inteira, uma vez só)."""
    vals = lambda n: np.clip(T.no_texel(c, {o.name: T.attr_np(o, n) for o in c["objs"]}), 0, 1)            # noqa: E731
    pos, n = c["pos"], c["nrm"]
    ao = np.minimum(np.clip(c["ao"] / 0.95, 0, 1), vals("ao") ** 0.8)
    pts = np.array([q for o in c["objs"] for q in T.arestas_vivas(o, range(len(o.data.polygons)), 32.0, 0.0008)], np.float32)
    viva = cKDTree(pts).query(pos, distance_upper_bound=0.05)[0].clip(0, 0.05).astype(np.float32)
    g = dict(pos=pos, nrm=n, ao=ao, quina=vals("quina"), cav=vals("cavidade"), viva=viva, racha=None)
    P, N = _amostrar(solidos)
    osso = sup == "osso_negro"
    g["eixo"] = np.zeros_like(pos)
    aceso = np.isin(sup, ("luz", "nucleo"))
    for m_ in (osso, aceso):
        if m_.any():
            g["eixo"][m_] = _ao_longo_do_osso(P[::2], pos[m_])
    g["miolo"] = np.zeros(len(pos), np.float32)
    if aceso.any():                                                    # quão longe da margem: 0 a 1 em cada fresta
        d = cKDTree(P).query(pos[aceso])[0]
        ch = np.unique(np.round(pos[aceso] / 0.030).astype(int), axis=0, return_inverse=True)[1].ravel()
        teto = np.zeros(ch.max() + 1)
        np.maximum.at(teto, ch, d)
        g["miolo"][aceso] = np.clip(d / np.maximum(teto[ch], 0.0015), 0, 1)
    fontes = [_amostrar(luzes, 6e-6)[0]] if luzes else []
    if guia:
        gp, gn, gw = (np.concatenate(x) for x in zip(*guia))
        # a linha do desenho é um zigue-zague de régua: o espaço entorta (igual nas duas placas vizinhas, então ela continua)
        torto = lambda x: np.stack([0.013 * (T.ruido3(x, 0.024, 470 + k, 2) - 0.5) + 0.006 * (T.ruido3(x, 0.0075, 480 + k, 2) - 0.5) for k in range(3)], 1)  # noqa: E731
        q_ = pos + torto(pos)
        i = cKDTree(gp).query(q_)[1]
        v = q_ - gp[i]
        alt = (v * gn[i]).sum(1)
        g["racha"] = np.linalg.norm(v - gn[i] * alt[:, None], axis=1)
        g["racha_w"] = gw[i]
        g["racha_face"] = sd(0.05, 0.35, (n * gn[i]).sum(1)) * (np.abs(alt) < 0.012)
    peca = g["nome"] = np.array(_lista())[T.attr_np(c["objs"][0], "kit_peca")[c["tri"][:, 0]]]
    for padrao, normal, onde, meia, sem in cfg.get("rachas_soltas", ()):
        for q in [x for x in np.unique(peca) if re.match(padrao, x)]:
            m = np.flatnonzero(peca == q)
            for lado in ((-1, 1) if (pos[m][:, 0].min() < 0 < pos[m][:, 0].max()) else (0,)):       # par espelhado: cada lado o seu
                k = m[np.sign(pos[m][:, 0]) == lado] if lado else m
                x, nn = pos[k], np.array(normal, np.float32) * ([lado, 1, 1] if lado else 1)
                nn = nn / np.linalg.norm(nn)
                s_ = x @ nn
                f = s_ - (s_.min() + onde * np.ptp(s_)) + 0.024 * (T.ruido3(x, 0.024, 490 + sem, 2) - 0.5) + 0.006 * (T.ruido3(x, 0.006, 491 + sem, 2) - 0.5)
                w = meia * 1e-3 * sd(0.34, 0.60, T.ruido3(x, 0.055, 492 + sem, 2))
                if g["racha"] is None:
                    g["racha"], g["racha_w"], g["racha_face"] = np.full(len(pos), 9.0, np.float32), np.full(len(pos), 1e-3, np.float32), np.zeros(len(pos), np.float32)
                troca = np.abs(f) - w < g["racha"][k] - g["racha_w"][k]
                k = k[troca]
                g["racha"][k], g["racha_w"][k] = np.abs(f)[troca], np.maximum(w[troca], 1e-4)
                g["racha_face"][k] = sd(0.0002, 0.0008, w[troca])
    g["derrama"] = np.zeros(len(pos), np.float32)
    if fontes:
        F = np.vstack(fontes)
        dd, i = cKDTree(F).query(pos, k=4)
        q = cfg["derrama"]
        v = F[i] - pos[:, None]
        v /= np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6)
        x = np.clip((np.einsum("nki,ni->nk", v, n) + 0.20) / 1.2, 0, 1) * np.exp(-dd / q["alcance"])
        g["derrama"] = x.mean(1).astype(np.float32)
    return g


def abrir_uv(ob, cone=72.0, vinco=88.0, escondido=0.4):
    """Abre a malha em poucas ilhas grandes (faces vizinhas dentro de um cone de normais) e reduz as que ninguém vê (AO baixo).
    O smart_project picava costela e vértebra em centenas de ilhas, e o atlas ficava com 22% de uso."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    nf = np.array([f.normal for f in bm.faces])
    ar = np.array([f.calc_area() for f in bm.faces])
    viz = [[] for _ in nf]
    for e in bm.edges:
        if len(e.link_faces) == 2:
            a, b = (f.index for f in e.link_faces)
            if e.calc_face_angle(0) < math.radians(vinco):
                viz[a].append((b, e.calc_length()))
                viz[b].append((a, e.calc_length()))
    ilha, cc, k = np.full(len(nf), -1), math.cos(math.radians(cone)), 0
    for ini in np.argsort(-ar):
        if ilha[ini] >= 0:
            continue
        soma, fila = nf[ini] * ar[ini], [ini]
        ilha[ini] = k
        for f in fila:
            for g, _ in viz[f]:
                if ilha[g] < 0 and nf[g] @ soma > cc * np.linalg.norm(soma):
                    ilha[g] = k
                    soma = soma + nf[g] * ar[g]
                    fila.append(g)
        k += 1
    for _ in range(4):                                                  # farelo entra na ilha vizinha
        t = np.bincount(ilha, ar, k)
        med = np.stack([np.bincount(ilha, nf[:, x] * ar, k) for x in range(3)], 1)
        med /= np.linalg.norm(med, axis=1, keepdims=True) + 1e-12
        for f in np.flatnonzero(t[ilha] < 5e-4):
            q = [(c, ilha[g]) for g, c in viz[f] if t[ilha[g]] > t[ilha[f]] and nf[f] @ med[ilha[g]] > -0.1]
            if q:
                ilha[f] = max(q)[1]
    for e in bm.edges:
        e.seam = bool(len(e.link_faces) != 2 or ilha[e.link_faces[0].index] != ilha[e.link_faces[1].index])
    bm.to_mesh(ob.data)
    bm.free()
    if not ob.data.uv_layers:
        ob.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="CONFORMAL", fill_holes=False, margin=0.0)
    bpy.ops.object.mode_set(mode="OBJECT")
    T.uv_metros(ob)
    ao = T.attr_np(ob, "ao")
    lv, lf = np.zeros(len(ob.data.loops), int), np.repeat(np.arange(len(nf)), [p.loop_total for p in ob.data.polygons])
    ob.data.loops.foreach_get("vertex_index", lv)
    m = np.bincount(ilha[lf], ao[lv], k) / np.maximum(np.bincount(ilha[lf], minlength=k), 1)
    esc = np.where(m < 0.42, escondido, 1.0)
    a = np.zeros(len(lv) * 2, np.float32)
    ob.data.uv_layers.active.data.foreach_get("uv", a)
    ob.data.uv_layers.active.data.foreach_set("uv", (a.reshape(-1, 2) * esc[ilha[lf]][:, None]).astype(np.float32).ravel())
    print("[pintura] ilhas de UV:", len(np.unique(ilha)), "| reduzidas:", int((esc[np.unique(ilha)] < 1).sum()))


# lado da textura por encaixe: o texel fica entre 0,7 e 1,3 mm em todos
LADO = {"peito": 1024, "arma": 1024, "cabeca": 1024, "bracos": 512, "pernas": 512, "pes": 512}


def pintar_kit(encaixe, nivel, obs, n=None):
    """Troca a cor de vértice por UMA textura do encaixe (cor, ORM, normal, emissão). Devolve [malha única]."""
    cfg, n = NIVEIS[nivel], n or LADO[encaixe]
    pal = json.loads((pathlib.Path(__file__).parent.parent / "kits.json").read_text(encoding="utf-8"))["niveis"][nivel - 1]["paleta"]
    for o in obs:
        marcar(o)
    guia, fica = [], []
    for o in obs:
        peca, li = T.attr_np(o, "kit_peca"), _lista()
        ids = [i for i in np.unique(peca) if TIRINHA.match(li[i])]
        guia += [_ler_guia(o, np.flatnonzero(peca == i)) for i in ids]
        if len(ids) == len(np.unique(peca)):
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        if ids:
            _tirar(o, ids)
        fica.append(o)
    sups = sorted({o.data.materials[0]["kit"] for o in fica})
    nome = f"kit{nivel}_{encaixe}"
    mat = bpy.data.materials.new(nome)
    mat.use_nodes = True
    b = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = [*L(cfg["teto"]), 1.0]
    b.inputs["Specular IOR Level"].default_value = 0.22
    b.inputs["Emission Strength"].default_value = 1.0
    b.inputs["Metallic"].default_value = 1.0
    luzes = [o for o in fica if o.data.materials[0]["kit"] in ("luz", "nucleo")]
    solidos = [o for o in fica if o not in luzes]
    copias = []
    for grupo in (luzes, solidos):                                     # as fontes de luz são lidas das malhas soltas
        copias.append([(lambda k: (setattr(k, "data", o.data.copy()), k)[1])(o.copy()) for o in grupo])
    for o in fica:
        a = o.data.attributes.new("kit_sup", "INT", "POINT")
        a.data.foreach_set("value", np.full(len(o.data.vertices), sups.index(o.data.materials[0]["kit"]), np.int32))
        for lay in list(o.data.uv_layers):
            o.data.uv_layers.remove(lay)
        for at in ("Cor",):
            if o.data.color_attributes.get(at):
                o.data.color_attributes.remove(o.data.color_attributes[at])
        o.data.materials.clear()
        o.data.materials.append(mat)
    bpy.ops.object.select_all(action="DESELECT")
    for o in fica:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = fica[0]
    if len(fica) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    abrir_uv(ob)
    T.guardar_uv_metros(ob)

    def pintor(c):
        s = T.attr_np(ob, "kit_sup")[c["tri"][:, 0]]
        sup = np.array(sups)[s]
        g = _campos(c, cfg, guia, copias[0], copias[1], sup)
        N = len(sup)
        r = dict(cor=np.zeros((N, 3), np.float32), emi=np.zeros((N, 3), np.float32), rug=np.zeros(N, np.float32),
                 met=np.zeros(N, np.float32), h=np.zeros(N, np.float32))
        for q in sups:
            f, p = cfg["superficie"][q]
            m = sup == q
            x = f({k: v[m] for k, v in g.items() if v is not None}, p, pal)
            for k, v in x.items():
                r[k][m] = v
        solido = ~np.isin(sup, ("luz", "nucleo"))
        rachar({**g, "racha_face": g["racha_face"] * solido} if g["racha"] is not None else g, r, cfg["racha"], pal)
        q = cfg["derrama"]
        r["emi"] += L(pal[q["luz"]]["hex"])[None] * (q["forca"] * g["derrama"] * solido * (0.45 + 0.55 * g["ao"]))[:, None]
        return r
    fora = tuple(o.name for o in bpy.context.scene.objects if o.type == "MESH" and o is not ob)
    T.pintar_pecas([dict(mat=nome, n=n, n_nrm=n, pintor=pintor, uso=f"kit nível {nivel}, {encaixe}", tipo="kit_pintado")], ao_dist=0.05, ao_amostras=32, ocultar_ao=fora, margem_px=1.5)
    for k in (k for g_ in copias for k in g_):
        bpy.data.objects.remove(k, do_unlink=True)
    ob.data.uv_layers.remove(ob.data.uv_layers[T.UV_M])
    return [ob]
