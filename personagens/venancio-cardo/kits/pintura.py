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


# letras de malha do rascunho (nível 5) que a textura substitui: saem da malha; a régua delas fica em LETRAS
LETRA = re.compile(r"^(omb_\w+_(luz[12]|sinal)|mascara_letras|fecho_sinal|runas|aro_runas|letra\d+-?\d*|sinais)$")
LETRAS = {}                    # peça de esmalte -> [(eixo a, eixo b, u, v, fora)] em mm, na carta dela


@contextlib.contextmanager
def desenho_na_textura(C):
    """Enquanto o gerador roda: `C.rachaduras` só anota as linhas (a chapa sai lisa, sem o sulco de malha) e a `C.folha`
    da tirinha vira uma fitinha de guia, que anda com a peça até o descanso. `pintar_kit` lê a guia e a apaga.
    O mesmo com as letras: `peito.runas` anota a régua (u ao longo, v na altura) e a peça de letra vira um triângulo que sai."""
    import peito
    velhas, ult = (C.rachaduras, C.folha, C.cinta, peito.runas), {"runas": []}

    def runas(x, y, meia, fora):
        ult["runas"].append(tuple(np.array(np.broadcast_to(q, np.shape(y)), np.float32) for q in (x, y, fora)))
        return velhas[3](x, y, meia, fora)

    def cinta(nome, c, perfil, mat, n=64):
        if nome == "aro_campo":                                         # sobe até onde a faixa acesa do rascunho chegava: o aro furava o esmalte
            perfil = [(b, h + 0.9) for b, h in perfil]
        ob = velhas[2](nome, c, perfil, mat, n)
        if nome in ("aro_campo", "aro"):                                # malha estruturada: a carta sai da ordem dos vértices
            L_ = float(c.a.max() - c.a.min()) * (1 + 1 / len(c.a))
            C.V.marcar_carta(ob, np.repeat(np.minimum(c.a.min() + np.arange(n) * L_ / n, c.a.max()), len(perfil)), np.tile([b for b, _ in perfil], n))
        return ob

    def rachaduras(c, linhas):
        ult["linhas"] = linhas
        return np.full(c.a.shape, 99.0, np.float32)

    def folha(nome, c, d2, baixo, cima, mat, *a, **k):
        if LETRA.match(nome) and "esmalte" in ult:
            alvo, ca = ult["esmalte"]
            if ult["runas"] and ca is c:
                LETRAS[alvo] = [(c.a[:, 0].copy(), c.b[0].copy(), *q) for q in ult["runas"]]
            ult["runas"] = []
            i, j = c.ij([0, 1, 0], [0, 0, 1])
            return C.V.objeto(nome, [(c.mundo(i, j, np.zeros(3)), [(0, 1, 2)])], mat)
        if "esmalte" in mat.name:
            ult["esmalte"] = (nome, c)
            cima = np.asarray(cima) + 0.8                               # a letra subia até 1,9 mm; sem ela, a chapa de baixo furava o esmalte
        if not TIRINHA.match(nome) or "linhas" not in ult:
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
    C.rachaduras, C.folha, C.cinta, peito.runas = rachaduras, folha, cinta, runas
    try:
        yield
    finally:
        C.rachaduras, C.folha, C.cinta, peito.runas = velhas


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
def _amostrar(obs, dens=1.5e-6, rg=np.random.default_rng(3), com_peca=False):
    """Pontos e normais espalhados nas faces (1 a cada `dens` m²). `com_peca`: no lugar da normal, o índice da peça."""
    P, N = [np.zeros((0, 3), np.float32)], [np.zeros((0, 3), np.float32) if not com_peca else np.zeros(0, int)]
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
        N.append(T.attr_np(ob, "kit_peca")[t[k, 0]] if com_peca else (n / np.maximum(a, 1e-12)[:, None])[k])
    return np.vstack(P).astype(np.float32), np.concatenate(N) if com_peca else np.vstack(N).astype(np.float32)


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


# ==========================================================================
# Metal claro, osso, esmalte, cristal, couro, madeira
# ==========================================================================
def _hex(pal, x):
    return L(pal[x]["hex"] if x in pal else x)


def _penugem(g):
    """Barbas da pena gravadas: linhas oblíquas dos dois lados da raque, com falhas. Devolve (sulco 0 a 1, tom por barba, raque)."""
    x, v, tem = np.abs(g["lx"]) * 1000, g["lv"] * 1000, g["local"] & g["pena"]
    d_mm = np.where(g["placa"], 8.5, 4.6)                                # chapa grande: barba larga
    fase = (v - 0.85 * x + 0.8 * np.sin(x / 5)) / d_mm + 0.31 * np.sign(g["lx"])
    i = np.floor(fase)
    acaso = np.modf(np.abs(np.sin(i * 12.9898 + 4.1 * np.sign(g["lx"]) + g["comp"] * 7.7) * 43758.5))[0].astype(np.float32)
    f = np.abs(fase - i - 0.5) * d_mm                                    # mm até o meio da barba
    sulco = sd(d_mm * 0.5 - 1.15, d_mm * 0.5 - 0.10, f) * (0.55 + 0.45 * acaso) + 0.5 * (acaso > 0.90)
    raque = np.exp(-(x / 1.3) ** 2)
    return np.clip(sulco, 0, 1) * tem * (1 - raque), (acaso - 0.5) * tem, raque * tem, np.exp(-((x - 2.6) / 0.9) ** 2) * tem


def metal_nobre(g, p, pal):
    """Metal claro de acabamento fino (prata, aço, latão, ouro): escovado, risco e mossa, pátina escura na fresta e na junta
    com a peça vizinha, aresta polida. `penas` = barbas gravadas."""
    pos, e = g["pos"], g["eixo"]
    m1, m2, m3 = T.ruido3(pos, 0.050, 501, 3), T.ruido3(pos, 0.012, 502, 3), T.ruido3(pos, 0.0026, 503, 2)
    esc = _estica(_fio(pos, e, 0.0021, 504, 1, 0.016, 7))
    ris = (1 - sd(0.0, 0.05, np.abs(T.ruido3(pos @ MAT._giro(33) * np.array([1, 1, 0.05], np.float32), 0.0034, 505, 1) - 0.5))) * sd(0.52, 0.70, m2)
    d1, _, cel = T.voronoi3(pos + 0.004 * (m2[:, None] - 0.5), 0.022, 506)
    mossa = np.exp(-(d1 / 0.20) ** 2) * (cel > 0.45) * p["mossa"]
    falha = sd(0.25, 0.65, 0.55 * m2 + 0.45 * m3)
    sulco, barba, raque, vinco = _penugem(g) if p.get("penas") else (np.zeros(len(pos), np.float32),) * 4
    linha_ = 1.2 * g["telha"]
    fio = np.clip(np.exp(-(g["viva"] / 0.0014) ** 1.5) * (0.4 + 0.8 * falha) + 0.5 * raque, 0, 1)
    junta = np.exp(-(g["junta"] / 0.0016) ** 1.4) * (0.35 + 0.85 * falha)
    fresta = np.clip(0.85 * g["cav"] + 1.20 * sd(0.86, 0.28, g["ao"]) + 0.85 * junta, 0, 1) * (1 - 0.7 * fio)
    nuvem = p["mancha"] * sd(0.52, 0.80, 0.6 * m1 + 0.4 * m2 + 0.25 * (1 - g["ao"]) + 0.22 * np.exp(-g["junta"] / 0.005))
    pat = np.clip(fresta + nuvem * (1 - fio) + 0.72 * linha_ + 0.62 * sulco + 0.45 * vinco, 0, 1)
    k = (p["claro"] + 0.22 * m1 + p["escova"] * (esc - 0.5) + 0.05 * (m3 - 0.5) + 0.22 * barba) * (1 - 0.35 * ris)
    c = _hex(pal, p["cor"])[None] * np.clip(k, 0, 1.05)[:, None]
    c = _mix(c, _hex(pal, p["patina"])[None] * (0.55 + 0.9 * m2)[:, None], 0.86 * pat)
    c = _mix(c, L(p["beira"])[None] * np.ones((len(k), 1), np.float32), 0.80 * fio * (1 - 0.5 * fresta))
    c = c * (0.24 + 0.76 * g["ao"] ** 1.15)[:, None]
    rug = p["rug"] + 0.16 * (m1 - 0.4) + 0.10 * (esc - 0.5) * (p["escova"] > 0.05) + 0.40 * pat + 0.16 * ris - 0.05 * fio
    h = -0.35 * mossa - 0.05 * ris + p.get("fundo_escova", 0.0) * esc - 0.55 * linha_ - 0.30 * sulco + 0.45 * raque - 0.2 * vinco
    r = dict(cor=c, rug=np.clip(rug, 0.10, 0.9), met=1 - 0.75 * sd(0.55, 1.0, pat), h=h)
    if g.get("tinta") is not None and p.get("tinta"):                    # tinta que secou na fenda da pena e escorreu
        t = np.clip(g["tinta"] + 0.55 * (m2 - 0.5) + 0.35 * (m3 - 0.5), 0, 1)
        t = sd(0.42, 0.58, t)
        anel = np.exp(-((t - 0.5) / 0.22) ** 2)
        r["cor"] = _mix(r["cor"], L(p["tinta"])[None] * (0.6 + 0.8 * m3)[:, None], 0.93 * t)
        r["cor"] = r["cor"] * (1 - 0.35 * anel)[:, None]
        r["met"], r["rug"], r["h"] = r["met"] * (1 - 0.9 * t), r["rug"] * (1 - t) + 0.34 * t, r["h"] + 0.12 * t
    return r


def osso_claro(g, p, pal):
    """Osso limpo ou polido: marfim com o grão ao longo, amarelo desigual, castanho na cavidade e na junta, poro e fenda finos."""
    pos, e = g["pos"], g["eixo"]
    m1, m2, m3 = T.ruido3(pos, 0.028, 521, 3), T.ruido3(pos, 0.0075, 522, 3), T.ruido3(pos, 0.0020, 523, 2)
    veio, larg = _estica(_fio(pos, e, 0.0030, 524)), _estica(_fio(pos, e, 0.0090, 525, 2, 0.014))
    poro = (1 - sd(0.22, 0.36, _fio(pos, e, 0.0017, 526, 1, 0.0030, 3))) * (0.25 + 0.75 * sd(0.40, 0.75, 0.5 * m2 + 0.5 * m1)) * p["poro"]
    fenda = (1 - sd(0.0, 0.035, np.abs(_fio(pos, e, 0.0072, 527, 2, 0.014) - 0.5))) * sd(0.52, 0.66, m1) * p["fenda"]
    gume = np.clip(np.exp(-(g["viva"] / 0.0018) ** 1.3) * 0.7 + 0.7 * sd(0.40, 0.95, g["quina"]), 0, 1) * (0.4 + 0.7 * m2)
    cav = np.clip(0.85 * g["cav"] + 1.15 * sd(0.88, 0.32, g["ao"]) + 0.6 * np.exp(-(g["junta"] / 0.0020) ** 1.3) + 0.45 * np.exp(-(g["junta"] / 0.0060) ** 1.6), 0, 1)
    k = (p["claro"] + 0.26 * (larg - 0.5) + 0.42 * (veio - 0.5) + 0.20 * (m1 - 0.5)) * (1.10 - 0.42 * sd(0.35, -0.85, g["nrm"][:, 2]))   # sombra pintada por baixo
    c = _hex(pal, p["cor"])[None] * k[:, None]
    c = _mix(c, L(p["amarelo"])[None] * (0.6 + 0.5 * veio)[:, None], p["encardido"] * sd(0.45, 0.75, 0.65 * (1 - m1) + 0.35 * larg))
    c = _mix(c, L(p["beira"])[None] * np.ones((len(k), 1), np.float32), 0.65 * gume * (1 - cav))
    c = _mix(c, L(p["sujo"])[None] * (0.5 + 0.9 * m3)[:, None], np.clip(0.86 * cav * (1 - 0.5 * gume) + 0.34 * poro + 0.75 * fenda, 0, 0.93))
    c = c * (0.22 + 0.78 * g["ao"] ** 1.2)[:, None]
    return dict(cor=c, rug=np.clip(p["rug"] + 0.12 * (veio - 0.5) + 0.25 * cav - 0.10 * gume, 0.25, 1), met=np.zeros(len(k), np.float32),
                h=0.08 * veio + 0.16 * larg - 0.22 * poro - 0.26 * fenda)


def esmalte(g, p, pal):
    """Esmalte vidrado: fundo que varia de espessura, craquelado fino, borra escura na beirada, e as letras acesas por cima."""
    pos = g["pos"]
    m1, m2, m3 = T.ruido3(pos, 0.026, 541, 3), T.ruido3(pos, 0.006, 542, 3), T.ruido3(pos, 0.0018, 543, 2)
    d1, d2, _ = T.voronoi3(pos + 0.003 * (m2[:, None] - 0.5), 0.0085, 544)
    craq = (1 - sd(0.02, 0.09, d2 - d1)) * sd(0.45, 0.65, m1)
    beira = np.clip(np.exp(-(np.minimum(g["junta"], g["viva"]) / 0.0022) ** 1.3), 0, 1)
    c = _hex(pal, p["cor"])[None] * (0.45 + 1.0 * m1 + 0.25 * (m2 - 0.5))[:, None]
    c = _mix(c, L(p["sujo"])[None] * np.ones((len(pos), 1), np.float32), np.clip(0.75 * beira + 0.55 * craq, 0, 1))
    c = c * (0.3 + 0.7 * g["ao"])[:, None]
    r = dict(cor=c, rug=np.clip(0.20 + 0.14 * m2 + 0.4 * beira + 0.15 * craq, 0.12, 0.8), met=np.zeros(len(pos), np.float32), h=-0.05 * craq + 0.1 * beira)
    if g.get("letra") is not None:                                       # d (mm) até o traço: < 0 dentro
        d = g["letra"] + 0.35 * (m3 - 0.5)
        lz, nu = _hex(pal, p["luz"]), _hex(pal, p["nucleo"])
        forca = 0.72 + 0.45 * sd(0.3, 0.7, m1)
        dentro = 1 - sd(-0.35, 0.45, d)
        meio = 1 - sd(-1.6, -0.5, d)
        emi = (lz[None] * (1 - 0.65 * meio)[:, None] + nu[None] * (0.65 * meio)[:, None]) * (dentro * forca)[:, None]
        halo = (0.17 * np.exp(-np.maximum(d, 0) / 1.6) + 0.045 * np.exp(-np.maximum(d, 0) / 5.5)) * (1 - dentro) * forca
        r["emi"] = (emi + lz[None] * halo[:, None]).astype(np.float32)
        labio = np.exp(-((d - 0.9) / 0.5) ** 2)
        r["cor"] = r["cor"] * (1 - 0.92 * dentro)[:, None] * (1 - 0.4 * labio)[:, None]
        r["h"] = r["h"] - 0.55 * dentro + 0.12 * labio
        r["rug"] = np.clip(r["rug"] + 0.4 * dentro, 0, 0.9)
    return r


def luz_limpa(g, p, pal):
    """Luz sem crosta (runa, chama, órbita): margem na cor cheia, miolo quase branco, respiração leve ao longo."""
    pos = g["pos"]
    m1, m2 = T.ruido3(pos, 0.018, 561, 3), T.ruido3(pos, 0.0045, 562, 2)
    m = np.clip(g["miolo"] + 0.25 * (m2 - 0.5), 0, 1)
    lz, nu = _hex(pal, p["luz"]), _hex(pal, p["nucleo"])
    k = p["branco"] * sd(0.35, 0.95, m) * (0.45 + 0.9 * m1)
    e = (lz[None] * (0.42 + 0.58 * sd(0.0, 0.45, m))[:, None] * (1 - k)[:, None] + nu[None] * k[:, None]) * (0.80 + 0.3 * m1)[:, None]
    return dict(cor=lz[None] * 0.03 * np.ones((len(m), 1), np.float32), rug=np.full(len(m), 0.6, np.float32), met=np.zeros(len(m), np.float32),
                h=np.zeros(len(m), np.float32), emi=np.clip(e, 0, 1).astype(np.float32))


def cristal_vivo(g, p, pal):
    """Cristal com fundo: fio claro na aresta, faixa escura logo dentro dela, chama clara no miolo, véus e uma faceta diferente da outra."""
    pos, v = g["pos"], g["lt"]
    n = np.round(g["nrm"], 1)
    fac = 0.5 + 0.5 * np.sin(37.0 * n[:, 0] + 51.0 * n[:, 1] + 23.0 * n[:, 2])
    veu = T.ruido3(pos + g["eixo"] * (0.6 * T.ruido3(pos, 0.02, 581, 2)[:, None] * 0.02), 0.0075, 582, 3)
    trinca = (1 - sd(0.0, 0.03, np.abs(T.ruido3(pos, 0.014, 583, 2) - 0.5))) * sd(0.5, 0.65, veu)
    d = g["viva"] * 1000
    fio = np.exp(-(d / 0.75) ** 1.5)
    faixa = np.exp(-((d - 2.0) / 1.9) ** 2)
    miolo = sd(1.8, 5.2, d)
    lz, nu, fu = _hex(pal, p["luz"]), _hex(pal, p["nucleo"]), L(p["fundo"])
    chama = miolo * np.exp(-((v - 0.34) / 0.26) ** 2) * (0.55 + 0.6 * veu)
    corpo = (0.07 + 0.26 * miolo * (0.4 + 1.1 * veu) + 0.26 * fac ** 1.5) * (1.15 - 0.60 * v) * (1 - 0.42 * faixa) + 0.30 * trinca * miolo
    e = lz[None] * corpo[:, None] + nu[None] * (0.60 * chama + 0.26 * fio * (0.5 + 0.7 * fac))[:, None]
    raiz = sd(0.16, 0.0, v)
    e = e * (1 - 0.65 * raiz)[:, None]
    c = _mix(np.broadcast_to(fu, (len(d), 3)), lz[None] * 0.55, 0.35 * fac + 0.35 * fio)
    return dict(cor=(c * (0.4 + 0.6 * g["ao"])[:, None]).astype(np.float32), rug=np.clip(0.07 + 0.10 * veu, 0, 1), met=np.zeros(len(d), np.float32),
                h=-0.25 * trinca, emi=np.clip(e, 0, 1).astype(np.float32))


def couro(g, p, pal):
    """Couro grosso: grão, dobra com lábio claro, corte cru na beirada, brilho de uso no alto e sujeira na fresta."""
    pos = g["pos"]
    m1, m2, m3 = T.ruido3(pos, 0.040, 601, 3), T.ruido3(pos, 0.010, 602, 3), T.ruido3(pos, 0.0024, 603, 2)
    d1, d2, cel = T.voronoi3(pos + 0.0015 * (m3[:, None] - 0.5), 0.0034, 604)
    grao = sd(0.02, 0.30, d2 - d1)
    q = np.abs(T.ruido3(pos + 0.008 * (m2[:, None] - 0.5), 0.024, 605, 2) - 0.5)
    dobra = (1 - sd(0.004, 0.026, q)) * sd(0.42, 0.62, m1)
    labio = np.exp(-((q - 0.040) / 0.014) ** 2) * sd(0.42, 0.62, m1)
    corte = np.clip(np.exp(-(g["viva"] / (p["corte"] * 1e-3)) ** 1.7) * (0.55 + 0.7 * m2), 0, 1)
    if "roce" in g:                                                      # furo encardido: sem isto a beirada de cada furo virava um triângulo claro
        corte = corte * (1 - 0.9 * g["roce"])
    fresta = np.clip(0.45 * g["cav"] + 0.55 * sd(0.40, 0.05, g["ao"]) + 0.8 * np.exp(-(g["junta"] / 0.0022) ** 1.4), 0, 1) * (1 - 0.5 * corte)
    uso = np.clip(sd(0.50, 0.80, 0.65 * m1 + 0.35 * m2) + 0.5 * g["quina"], 0, 1)
    risco = (1 - sd(0.0, 0.035, np.abs(T.ruido3(pos @ MAT._giro(24) * np.array([1, 1, 0.07], np.float32), 0.0050, 606, 1) - 0.5))) * sd(0.55, 0.72, m2)
    nodoa = sd(0.52, 0.74, T.ruido3(pos, 0.060, 607, 3)) * (0.6 + 0.5 * m2)          # suor e gordura: mancha larga, escura
    k = p.get("claro", 0.85) * (0.40 + 0.75 * m1) * (0.76 + 0.32 * grao) * (0.90 + 0.18 * cel) * (1 - 0.42 * nodoa)
    c = _hex(pal, p["cor"])[None] * k[:, None]
    c = _mix(c, L(p["uso"])[None] * (0.6 + 0.4 * grao)[:, None], np.clip(p.get("gasto", 0.45) * uso + 0.35 * labio + 0.45 * risco, 0, 0.9))
    c = _mix(c, L(p["beira"])[None] * (0.6 + 0.6 * m3)[:, None], 0.85 * corte)
    c = _mix(c, L(p["sujo"])[None] * np.ones((len(k), 1), np.float32), np.clip(0.80 * fresta + 0.72 * dobra, 0, 0.92))
    c = c * (0.40 + 0.60 * g["ao"] ** 0.7)[:, None]
    return dict(cor=c, rug=np.clip(p["rug"] + 0.10 * (1 - grao) - 0.16 * uso + 0.15 * fresta + 0.12 * corte, 0.35, 0.97), met=np.zeros(len(k), np.float32),
                h=0.16 * grao - 0.45 * dobra + 0.12 * labio + 0.08 * corte * m3)


def madeira(g, p, pal):
    """Haste e peças de pau: a pintura do cajado de hoje (veio torcido, nós, 41 talhos), puxada para a cor do nível."""
    c = g["c"]
    if c["lad"] is None:
        c["lad"] = T.ladrilho("madeira", 0.06, 512)
    r = MAT.pinta_madeira(c)
    K = MAT._caj(c)["v"]
    lum = r["cor"] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    alvo = _hex(pal, p["cor"])
    alvo = alvo / max(float(alvo @ np.array([0.2126, 0.7152, 0.0722], np.float32)), 1e-4)
    cor = _mix(r["cor"], alvo[None] * (lum * p["clareia"])[:, None], np.full(len(lum), p["tinge"], np.float32))
    if (K == 40).any():                                                  # ponta, pescoço, pá: veio ao longo do eixo da peça
        s = K == 40
        pos, e = c["pos"][s], g["eixo"][s]
        lam = g["nome"][s] == "lamina"
        if lam.any():                                                    # a lâmina é chata: o veio dela sobe com a haste
            e = e.copy()
            e[lam] = MAT._dir_mundo(pos[lam], MAT._caj(c)["p"][s][lam], np.array([0, 0, 1], np.float32))
        q = pos.copy()                                                   # veio reto: o espaço encolhe 14 vezes no eixo de cada peça
        for x in np.unique(g["nome"][s]):
            m = g["nome"][s] == x
            d = np.linalg.eigh(e[m].T @ e[m])[1][:, -1].astype(np.float32)
            q[m] = pos[m] - (pos[m] @ d)[:, None] * d * 0.93
        v1, v2 = _estica(T.ruido3(q, 0.0055, 621, 3)), _estica(T.ruido3(q, 0.0019, 622, 2))
        ra = (1 - sd(0.0, 0.030, np.abs(T.ruido3(q, 0.0080, 623, 2) - 0.5))) * sd(0.45, 0.6, T.ruido3(pos, 0.03, 624, 2))
        fio = np.exp(-(g["viva"][s] / 0.002) ** 1.3)
        k = 0.55 + 0.80 * (v1 - 0.3) + 0.45 * (v2 - 0.5) - 0.7 * ra + 0.55 * fio
        cor[s] = _hex(pal, p["cor"])[None] * (np.clip(k, 0.06, 2) * (0.25 + 0.75 * g["ao"][s] ** 1.2))[:, None]
        r["rug"][s], r["h"][s] = 0.82, 0.25 * v1 - 0.4 * ra
    r["cor"] = cor
    if p.get("terra"):                                                   # lâmina que cavou: madeira molhada e barro colado no fio
        z = MAT._caj(c)["p"][:, 2]
        q = T.ruido3(c["pos"], 0.022, 625, 3)
        mol = (K == 40) * sd(p["terra"][0], p["terra"][1], z + 90 * (q - 0.5))
        bar = mol * sd(0.56, 0.66, 0.5 * q + 0.5 * T.ruido3(c["pos"], 0.0060, 626, 3) + 0.10 * mol)
        cor = _mix(cor * (1 - 0.55 * mol)[:, None], L("#3A2A1B")[None] * (0.4 + 1.0 * T.ruido3(c["pos"], 0.0022, 627, 2))[:, None], 0.92 * bar)
        r["cor"], r["rug"], r["h"] = cor, r["rug"] * (1 - 0.45 * mol) + 0.42 * bar, r["h"] + 0.5 * bar
    if p.get("talho_aceso"):                                             # nível 5: a luz dele no fundo dos talhos
        cj = MAT._caj(c)
        s = np.flatnonzero(K == 41)
        if len(s):
            import cajado as CJ
            x, y, z = cj["p"][s].T
            tr = CJ.Tronco()
            zc = np.clip(z, 66, 1800)
            A = np.arctan2(y - tr.cy(zc), x - tr.cx(zc))
            s0 = ((A + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) * tr.d(zc) / 2
            t = np.zeros(len(s), np.float32)
            for zt, xm, meia, alt, inc, _ in CJ.talhos_tabela():
                u = (s0 - xm) / meia
                q = np.abs(z - zt - inc * (s0 - xm)) / np.maximum(alt * np.sqrt(np.clip(1 - np.abs(u) ** 2.4, 0, 1)), 0.05)
                t = np.maximum(t, np.where(np.abs(u) < 1, np.clip(1.25 - 0.75 * q, 0, 1), 0) + 0.10 * np.exp(-(np.maximum(np.abs(u) - 1, 0) * 3 + np.maximum(np.abs(z - zt) - alt, 0) / 5)))
            lz, nu = _hex(pal, "runa"), _hex(pal, "chama")
            r["emi"] = np.zeros((len(K), 3), np.float32)
            r["emi"][s] = lz[None] * np.clip(t * 1.1, 0, 1)[:, None] * (1 - 0.6 * sd(0.7, 1, t))[:, None] + nu[None] * (0.6 * sd(0.7, 1, t))[:, None]
    return {k: (v.astype(np.float32) if np.ndim(v) else v) for k, v in r.items()}


def _vide(P=92.0, H=52.0, px=0.2):
    """Ladrilho da trepadeira (mm): distância até o ornamento (< 0 dentro) e nervura. Rinceau: a haste corre em meias
    voltas, uma para cima e outra para baixo, e de cada junção nasce a volta que enrola até a flor. Fecha em P por 2H."""
    if "vide" in _SDF:
        return _SDF["vide"]
    nu, nv = int(round(P / px)), int(round(2 * H / px))
    U, W = np.meshgrid((np.arange(nu) + 0.5) * px, (np.arange(nv) + 0.5) * px, indexing="ij")
    d, nerv = np.full(U.shape, 99.0), np.zeros(U.shape)
    per = lambda x, n: (x + n / 2) % n - n / 2                                                            # noqa: E731

    def traco(pts, larg):
        larg = np.broadcast_to(larg, len(pts))
        for a, b, w0, w1 in zip(pts[:-1], pts[1:], larg[:-1], larg[1:]):
            ab, x, y = b - a, per(U - a[0], P), per(W - a[1], 2 * H)
            t = np.clip((x * ab[0] + y * ab[1]) / max(ab @ ab, 1e-9), 0, 1)
            np.minimum(d, np.hypot(x - t * ab[0], y - t * ab[1]) - (w0 + t * (w1 - w0)), out=d)

    def folha(pts, i, giro, comp, larg):
        g_ = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        an = math.atan2(g_[1], g_[0]) + giro
        x0, y0 = per(U - pts[i][0], P), per(W - pts[i][1], 2 * H)
        x, y = (x0 * math.cos(an) + y0 * math.sin(an)) / comp, -x0 * math.sin(an) + y0 * math.cos(an)
        y = y - 0.16 * comp * np.clip(x, 0, 1) ** 2 * np.sign(giro)
        meia = larg * np.sqrt(np.clip(x, 0, 1)) * np.clip(1 - x, 0, 1) ** 0.8 * 1.85 * (1 - 0.16 * np.abs(np.sin(9 * x)))
        e = np.where((x > 0) & (x < 1), np.abs(y) - meia, np.hypot(np.minimum(np.abs(x), np.abs(x - 1)) * comp, y)) * 0.85
        np.maximum(nerv, np.exp(-(y / 0.55) ** 2) * (x > 0.08) * (x < 0.8) * (e < 0), out=nerv)
        np.minimum(d, e, out=d)
    R = P / 4
    for v0, s0 in ((H / 2, 1), (1.5 * H, -1)):
        for k in (0, 1):
            sg, cx = s0 * (1 - 2 * k), P * (0.25 + 0.5 * k)
            pt = lambda an, r: np.stack([cx + r * np.cos(an), v0 + sg * r * np.sin(an)], -1)               # noqa: E731
            t = np.linspace(math.pi, 0, 33)
            arco = pt(t, R)
            traco(arco, 1.40 + 0.35 * np.abs(np.cos(t)))
            f = np.linspace(0, math.radians(500), 70)
            volta = pt(-f, R * (1 - 0.76 * (f / f[-1]) ** 0.8))
            traco(volta, np.linspace(1.75, 1.05, 70))
            for x, y, r_ in [(0, 0, 2.4)] + [(3.6 * math.cos(q), 3.6 * math.sin(q), 1.9) for q in np.arange(5) * 2 * math.pi / 5]:
                np.minimum(d, np.hypot(per(U - cx - x, P), per(W - v0 - y, 2 * H)) - r_, out=d)
            for i, ab, comp, larg in ((6, .75, 12, 3.5), (13, .8, 12, 3.5), (20, .8, 11, 3.4), (28, .8, 10, 3.1), (36, .8, 8, 2.6), (14, -.7, 14, 3.9), (24, -.75, 10, 3.0), (46, .8, 6.5, 2.2)):
                folha(volta, i, -sg * ab, comp, larg)
            for i, ab, comp, larg in ((3, .75, 14, 3.8), (9, .8, 11, 3.2), (23, .8, 11, 3.2), (27, .62, 16, 4.2), (12, -.8, 9, 2.8), (20, -.8, 9, 2.8)):
                folha(arco, i, sg * ab, comp, larg)
    _SDF["vide"] = d.astype(np.float32), nerv.astype(np.float32), px
    return _SDF["vide"]


def gravado(g, p, pal):
    """Chapa escurecida com a trepadeira dourada em relevo: ouro claro no alto da folha, escuro na margem e na nervura, gasto em manchas."""
    from scipy import ndimage as ndi
    r = metal_nobre(g, p, pal)
    r["cor"] = r["cor"] * np.array([1.0, 0.90, 0.72], np.float32)       # o aço oxidado puxa para o preto quente: azulado, parecia esmalte
    pos, (D, NV, px) = g["pos"], _vide()
    esc = g["vide_esc"]
    ij = [np.mod(g["vu"] / esc, D.shape[0] * px) / px - 0.5, np.mod(g["vv"] / esc, D.shape[1] * px) / px - 0.5]
    d = ndi.map_coordinates(D, ij, order=1, mode="grid-wrap") * esc
    nv = ndi.map_coordinates(NV, ij, order=1, mode="grid-wrap")
    m1, m2, m3 = T.ruido3(pos, 0.030, 641, 3), T.ruido3(pos, 0.008, 642, 3), T.ruido3(pos, 0.0022, 643, 2)
    d = d + 0.25 * (m3 - 0.5)
    den = (1 - sd(-0.30, 0.30, d)) * g["tem_vide"]
    alto = sd(0.0, -1.5, d)
    gasto = den * sd(0.62, 0.80, 0.6 * m1 + 0.4 * m2 + 0.10 * alto)          # onde a mão passa, o ouro some e fica o aço
    ouro = den * (1 - 0.60 * gasto)
    k = 0.62 + 0.52 * alto + 0.18 * (m2 - 0.5) - 0.42 * nv
    c = _hex(pal, "ouro")[None] * np.clip(k, 0.08, 1.05)[:, None]
    c = _mix(c, L("#F6D088")[None] * np.ones((len(k), 1), np.float32), 0.55 * sd(0.55, 1.0, alto) * m1)
    c = c * (0.30 + 0.70 * g["ao"] ** 1.2)[:, None]
    margem = np.exp(-((d - 0.55) / 0.55) ** 2) * g["tem_vide"] * (1 - den)
    r["cor"] = _mix(r["cor"] * (1 - 0.65 * margem)[:, None], c, ouro)
    r["rug"] = r["rug"] * (1 - ouro) + ouro * (0.30 + 0.20 * (1 - alto) + 0.12 * m2) + 0.2 * margem
    r["met"] = r["met"] * (1 - ouro) + ouro
    r["h"] = r["h"] * (1 - den) + den * (0.25 + 0.75 * np.sqrt(alto) - 0.30 * nv) - 0.20 * margem
    return r


def corda(g, p, pal):
    """Corda torcida: fio enviesado no cordão, fundo escuro entre os fios, pelo solto e alto puído."""
    pos, n, e = g["pos"], g["nrm"], g["eixo"]
    v = np.cross(n, e)
    de = 0.70 * e + 0.70 * v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-5)
    fase = 3 * g["corda_a"] / (2 * math.pi) - g["corda_t"] / np.maximum(1.05 * g["corda_d"], 1)       # três cordões enrolados
    f = np.abs(fase - np.floor(fase) - 0.5) * 2                          # 0 no alto do cordão, 1 no vão
    f1, f2 = np.sqrt(np.clip(1 - f ** 2, 0, 1)), _estica(_fio(pos, de, 0.0011, 662, 1, 0.006, 7))
    m1, m2 = T.ruido3(pos, 0.022, 663, 3), T.ruido3(pos, 0.0018, 664, 2)
    vao = np.clip(sd(0.48, 0.95, f) + 0.6 * sd(0.45, 0.05, g["ao"]), 0, 1)
    k = 0.38 + 0.42 * f1 + 0.36 * (f2 - 0.5) + 0.40 * (m1 - 0.5)
    c = _hex(pal, p["cor"])[None] * k[:, None]
    c = _mix(c, L(p["beira"])[None] * np.ones((len(k), 1), np.float32), 0.55 * sd(0.55, 0.9, f1) * (0.3 + 0.8 * m2) * (1 - vao))
    c = _mix(c, L(p["sujo"])[None] * np.ones((len(k), 1), np.float32), 0.72 * vao)
    return dict(cor=(c * (0.55 + 0.45 * g["ao"])[:, None]).astype(np.float32), rug=np.full(len(k), 0.93, np.float32), met=np.zeros(len(k), np.float32),
                h=0.60 * f1 + 0.10 * f2)


def cera(g, p, pal):
    """Cera de vela: onde é fina (beirada, gota) a luz atravessa e ela fica clara e alaranjada; no grosso, creme frio. Fuligem perto do pavio."""
    pos = g["pos"]
    m1, m2, m3 = T.ruido3(pos, 0.020, 681, 3), T.ruido3(pos, 0.006, 682, 3), T.ruido3(pos, 0.0016, 683, 2)
    esc = _estica(_fio(pos, np.broadcast_to(np.array([0, 0, 1], np.float32), pos.shape), 0.0050, 684, 2, 0.030, 9))
    fino = np.clip(0.8 * np.exp(-(g["viva"] / 0.0045) ** 1.2) + 0.7 * g["quina"], 0, 1)
    baixo = np.clip(-g["nrm"][:, 2], 0, 1)
    cav = np.clip(0.8 * g["cav"] + 1.0 * sd(0.84, 0.30, g["ao"]) + 0.55 * np.exp(-(g["junta"] / 0.0022) ** 1.4), 0, 1)
    k = 0.54 + 0.24 * m1 + 0.24 * (esc - 0.5)
    c = _hex(pal, p["cor"])[None] * k[:, None]
    c = _mix(c, L(p["dentro"])[None] * (0.7 + 0.4 * m1)[:, None], 0.50 * (1 - g["ao"]) + 0.34 * baixo + 0.25 * cav + 0.22 * sd(0.55, 0.85, m2))        # luz que volta por dentro: quente
    c = _mix(c, L(p["beira"])[None] * np.ones((len(k), 1), np.float32), 0.52 * fino * (1 - 0.6 * cav))
    c = _mix(c, L(p["sujo"])[None] * np.ones((len(k), 1), np.float32), 0.72 * cav * (0.5 + m2 * 0.7))
    ful = np.clip(1.3 * np.exp(-(g["pavio"] / 0.0120) ** 1.5) + 0.7 * np.exp(-g["pavio"] / 0.024) * sd(0.45, 0.7, 0.5 * esc + 0.5 * m2), 0, 1) * (0.6 + 0.6 * m3)
    c = _mix(c, L("#17130F")[None] * np.ones((len(k), 1), np.float32), np.clip(0.92 * ful, 0, 0.95))
    c = c * (0.45 + 0.55 * g["ao"])[:, None]
    return dict(cor=c, rug=np.clip(0.36 + 0.22 * m2 + 0.25 * cav + 0.35 * ful, 0.25, 0.95), met=np.zeros(len(k), np.float32), h=0.12 * esc + 0.06 * m2)


def ferro_batido(g, p, pal):
    """Ferro batido: a chapa de forja mais a carepa que descasca (cinza-azul, fosca) e a ferrugem só na fresta e em volta do rebite."""
    r = chapa_forjada(g, p, pal)
    pos = g["pos"]
    m1, m2, m3 = T.ruido3(pos, 0.034, 701, 3), T.ruido3(pos, 0.0085, 702, 3), T.ruido3(pos, 0.0020, 703, 2)
    x = 0.55 * m1 + 0.45 * m2 + 0.10 * (m3 - 0.5)
    casca = sd(0.500, 0.530, x) * (1 - np.exp(-(g["viva"] / 0.003) ** 1.5))
    labio = np.exp(-((x - 0.505) / 0.012) ** 2)
    r["cor"] = _mix(r["cor"], _hex(pal, p["cor"])[None] * np.array([0.42, 0.46, 0.54], np.float32)[None] * (0.7 + 0.6 * m3)[:, None] * g["ao"][:, None], 0.62 * casca)
    r["cor"] = _mix(r["cor"], L(p["beira"])[None] * np.ones((len(x), 1), np.float32), 0.22 * labio)
    r["rug"], r["h"] = r["rug"] + 0.20 * casca, r["h"] + 0.16 * casca
    perto = np.exp(-(g["junta"] / 0.0026) ** 1.5)
    fer = np.clip(0.55 * g["cav"] + 0.55 * sd(0.45, 0.10, g["ao"]) + 1.0 * perto, 0, 1) * sd(0.36, 0.62, 0.55 * m2 + 0.45 * m3 + 0.12 * perto)
    cf = MAT._rampa(m3 + 0.4 * (m2 - 0.5), (0.15, "#24130B"), (0.52, "#5A3018"), (0.88, "#8C4E24"))
    r["cor"] = _mix(r["cor"], cf * (0.35 + 0.65 * g["ao"])[:, None], p["ferrugem"] * fer)
    r["rug"] = np.clip(r["rug"] * (1 - fer) + 0.92 * fer, 0.2, 0.96)
    r["met"], r["h"] = r["met"] * (1 - 0.95 * p["ferrugem"] * fer), r["h"] + 0.10 * fer * m3
    return r


def fosco(g, p, pal):
    """Superfície escura sem brilho (fundo da janela, pavio): poeira fina e sombra."""
    m1, m3 = T.ruido3(g["pos"], 0.010, 721, 3), T.ruido3(g["pos"], 0.0018, 722, 2)
    c = _hex(pal, p["cor"])[None] * ((0.45 + 0.6 * m1 + 0.3 * (m3 - 0.5)) * (0.2 + 0.8 * g["ao"]))[:, None]
    return dict(cor=c.astype(np.float32), rug=np.full(len(m1), 0.92, np.float32), met=np.zeros(len(m1), np.float32), h=0.15 * m3)


# ==========================================================================
# Letras: uncial fina, uma encostada na outra, com cruz entre as palavras
# ==========================================================================
def _arco(cx, cy, rx, ry, a0, a1, n=14):
    t = np.radians(np.linspace(a0, a1, n))
    return np.stack([cx + rx * np.cos(t), cy + ry * np.sin(t)], 1)


#   letra: largura e traços (linha, grossura: 1 = haste cheia, 0.5 = fio); altura 0 a 1
GLIFOS = {
    "+": (0.52, [([(.26, -.06), (.26, 1.06)], .75), ([(.02, .66), (.50, .66)], .55), ([(.17, 1.04), (.35, 1.04)], .5), ([(.17, -.04), (.35, -.04)], .5), ([(.02, .57), (.02, .75)], .5), ([(.50, .57), (.50, .75)], .5)]),
    "R": (0.62, [([(.10, 0), (.10, 1)], 1), (_arco(.16, .75, .34, .25, 90, -90), .8), ([(.24, .50), (.58, .0)], .9)]),
    "E": (0.58, [(_arco(.42, .5, .36, .5, 62, 298), 1), ([(.08, .52), (.54, .52)], .55)]),
    "Q": (0.72, [(_arco(.34, .5, .29, .5, 0, 360, 24), .9), ([(.36, .26), (.70, -.10)], .8)]),
    "V": (0.62, [([(.04, 1), (.30, .02)], 1), ([(.30, .02), (.58, 1)], .6)]),
    "I": (0.22, [([(.11, 0), (.11, 1)], 1)]),
    "M": (0.86, [([(.43, .02), (.43, .98)], .9), (_arco(.43, .52, .36, .48, 90, 235), .9), (_arco(.43, .52, .36, .48, 90, -55), .9)]),
    "A": (0.66, [([(.04, 0), (.34, 1)], .6), ([(.34, 1), (.62, 0)], 1), ([(.14, .34), (.52, .34)], .5), ([(.10, 1), (.44, 1)], .5)]),
    "T": (0.60, [(_arco(.36, .44, .27, .44, 100, 290), 1), ([(.02, .98), (.58, .98)], .7)]),
    "N": (0.66, [([(.09, 0), (.09, 1)], 1), ([(.09, .98), (.57, .02)], .8), ([(.57, 0), (.57, 1)], .7)]),
    "D": (0.66, [(_arco(.33, .36, .27, .36, 0, 360, 24), .9), ([(.58, .40), (.40, .82), (.10, 1.0)], .8)]),
    "O": (0.66, [(_arco(.33, .5, .28, .5, 0, 360, 24), .9), ([(.33, .12), (.33, .88)], .4)]),
    "S": (0.54, [(_arco(.27, .74, .21, .25, 30, 270), .8), (_arco(.27, .25, .21, .25, 90, -150), .8)]),
}
FRASE = "+REQVIEM+AETERNAM+DONA+EIS"
_SDF = {}


def _sdf(texto, traco=1.55, alto=15.0, px=0.12, folga=6.0):
    """Mapa de distância (mm, < 0 dentro) da linha de texto com letras de `alto` mm; a largura fecha em ciclo."""
    if (texto, traco) in _SDF:
        return _SDF[texto, traco]
    x, seg = 0.0, []
    for ch in texto:
        w, tr = GLIFOS[ch]
        seg += [((np.array(q, float) + [x, 0]) * alto, traco * (0.45 + 0.55 * g_)) for q, g_ in tr]
        x += w + (0.05 if ch != "+" else 0.10)
    P_ = x * alto
    U, V_ = np.meshgrid(np.arange(0, P_, px), np.arange(-folga, alto + folga, px), indexing="ij")
    d = np.full(U.shape, 99.0, np.float32)
    for q, w in seg:
        for a, b in zip(q[:-1], q[1:]):
            i0, i1 = np.searchsorted(U[:, 0], [min(a[0], b[0]) - 7, max(a[0], b[0]) + 7])
            u, v = U[i0:i1], V_[i0:i1]
            ab = b - a
            t = np.clip(((u - a[0]) * ab[0] + (v - a[1]) * ab[1]) / max(ab @ ab, 1e-9), 0, 1)
            d[i0:i1] = np.minimum(d[i0:i1], np.hypot(u - a[0] - t * ab[0], v - a[1] - t * ab[1]) - w)
    _SDF[texto, traco] = d, px, folga, P_, alto
    return _SDF[texto, traco]


def _escrever(u, v, altura, texto=FRASE):
    """Distância (mm) de (u ao longo, v a partir do meio da faixa) às letras de `altura` mm, em fila sem fim."""
    from scipy import ndimage as ndi
    d, px, folga, P_, alto = _sdf(texto)
    k = altura / alto
    x, y = np.mod(u / k, P_) / px, (v / k + alto / 2 + folga) / px
    r = ndi.map_coordinates(d, [x, np.clip(y, 0, d.shape[1] - 1)], order=1, mode="grid-wrap")
    return (r * k).astype(np.float32)


def _sinal(x, y, R):
    """Sinal do livro: roda, haste em cruz fina com pés, e quatro pontos."""
    r = np.hypot(x, y)
    d = np.abs(r - R) - 0.105 * R
    cruz = np.minimum(np.maximum(np.abs(x) - 0.075 * R, np.abs(y) - 1.55 * R), np.maximum(np.abs(y - 0.25 * R) - 0.065 * R, np.abs(x) - 0.86 * R))
    pes = np.minimum(np.maximum(np.abs(np.abs(y) - 1.50 * R) - 0.07 * R, np.abs(x) - 0.26 * R), np.maximum(np.abs(np.abs(x) - 0.62 * R) - 0.055 * R, np.abs(y - 0.25 * R) - 0.20 * R))
    pt = np.hypot(np.abs(x) - 0.40 * R, y + 0.42 * R) - 0.10 * R
    return np.minimum(np.minimum(d, cruz), np.minimum(pes, pt)).astype(np.float32)


def _letras_no_texel(c, g, cfg):
    """Campo `letra` (mm até o traço) nas peças de esmalte, pela régua que o gerador anotou em LETRAS e pela carta da peça."""
    from scipy import ndimage as ndi
    ob, nome, pos = c["objs"][0], g["nome"], g["pos"]
    d = np.full(len(pos), 99.0, np.float32)
    va = T.no_texel(c, {ob.name: np.stack([T.attr_np(ob, k) if T.attr_np(ob, k) is not None else np.zeros(len(ob.data.vertices), np.float32) for k in ("carta_a", "carta_b")], 1)})

    def lado(i, u, v):
        """A régua pode estar virada ou de ponta-cabeça (peça espelhada): os sinais de u e v que põem a letra de pé e legível."""
        s_ = np.random.default_rng(0).choice(len(i), min(len(i), 4000), replace=False)
        x, u, v = pos[i][s_], u[s_], v[s_]
        k = cKDTree(x).query(x, k=8)[1][:, 1:]
        du, dv, dp = u[k] - u[:, None], v[k] - v[:, None], x[k] - x[:, None]
        ok = np.abs(du).max(1) + np.abs(dv).max(1) < 12
        M = np.stack([np.stack([(du * du).sum(1), (du * dv).sum(1)], 1), np.stack([(du * dv).sum(1), (dv * dv).sum(1)], 1)], 1) + 1e-6 * np.eye(2)
        J = np.linalg.solve(M, np.stack([(du[..., None] * dp).sum(1), (dv[..., None] * dp).sum(1)], 1))
        giro = np.sign(np.median((np.cross(J[ok, 0], J[ok, 1]) * g["nrm"][i][s_][ok]).sum(1)))
        jv = np.median(J[ok, 1], 0)
        cima = -1 if jv[2] - 0.8 * np.sign(x[:, 0].mean()) * jv[0] < -0.02 * np.linalg.norm(jv) else 1      # no ombro (T-pose, deitado), o alto é o lado do pescoço
        return cima * giro, cima

    for q in np.unique(nome[g["sup"] == "esmalte"]):
        for sx in (-1, 1):
            m = np.flatnonzero((nome == q) & (g["sup"] == "esmalte") & ((pos[:, 0] * sx > 0) if (abs(pos[nome == q][:, 0]).min() > 0.03) else (sx > 0)))
            if len(m) < 20:
                continue
            a, b = va[m].T
            regra = next((v for k, v in cfg["letras"].items() if re.match(k, q)), None)
            if regra is None:
                continue
            tipo, *x = regra
            if tipo == "faixa" and np.ptp(a) < 1:                      # faixa da torre: régua do desenho da arma
                x_, y_, z_ = MAT._caj(c)["p"][m].T
                P_ = _sdf(FRASE)[3] * x[0] / _sdf(FRASE)[4]
                volta = 2 * math.pi * 127.2
                d[m] = _escrever(np.arctan2(x_, -y_) * 127.2 * round(volta / P_) * P_ / volta, z_ - 2075, x[0])
                continue
            if np.ptp(a) < 1:
                continue
            ou, ov = lado(m, a, b)
            if tipo == "sinal":
                d[m] = _sinal((a - x[0]) * ou, (b - x[1]) * ov, x[2])
            elif tipo == "volta":                                        # faixa em volta do capuz
                vv = T.attr_np(ob, "carta_a")[c["tri"][m]]
                P_, volta = _sdf(FRASE)[3] * x[0] / _sdf(FRASE)[4], x[1]
                if volta is None:                                        # o anel fecha entre o último vértice e o primeiro
                    z_ = np.unique(np.round(vv, 2))
                    volta = np.ptp(z_) + np.median(np.diff(z_[np.r_[True, np.diff(z_) > 1]]))
                vv = np.where(np.ptp(vv, axis=1)[:, None] > volta / 2, np.where(vv < vv.mean(1, keepdims=True), vv + volta, vv), vv)
                a = (vv * c["bar"][m]).sum(1)
                d[m] = _escrever(a * ou * max(round(volta / P_), 1) * P_ / volta, b * ov, x[0])
            elif tipo == "trilho":                                       # uma letra de cada lado da medula
                yb = (b - (b.min() + b.max()) / 2) * ov
                i = int(re.sub(r"\D", "", q) or 0)
                for s_ in (-1, 1):
                    ch = "REQVIEMAETERNAMDONAEISNOMEN"[(2 * i + (s_ > 0)) % 26]
                    w = GLIFOS[ch][0] * x[0]
                    uu = a * ou - s_ * x[1] + w / 2
                    e = np.where((uu > -2) & (uu < w + 2), _escrever(np.clip(uu, 0, w), yb, x[0], ch) + np.maximum(-uu, 0) + np.maximum(uu - w, 0), 99)
                    d[m] = np.minimum(d[m], e)
            elif q in LETRAS:
                for ax, bx, u, v, fora in LETRAS[q]:
                    ij = [np.interp(a, ax, np.arange(len(ax))), np.interp(b, bx, np.arange(len(bx)))]
                    fo = ndi.map_coordinates(fora, ij, order=1, mode="nearest")
                    v_ = ndi.map_coordinates(v, ij, order=1, mode="nearest")
                    u_ = ndi.map_coordinates(u, ij, order=0 if tipo == "janela" else 1, mode="nearest")
                    d_ = fo < 0
                    ou, ov = lado(m[d_], u_[d_], v_[d_])
                    v_ = v_ * ov
                    if tipo == "janela":                                 # uma letra por arco
                        k = np.floor(u_ / 17).astype(int)
                        for kk in np.unique(k[fo < 0]):
                            ch = "RQAM+DE"[kk % 7]
                            w, z = GLIFOS[ch][0] * x[0], (k == kk) & (fo < 2)
                            d[m[z]] = np.minimum(d[m[z]], _escrever(np.clip((u_[z] - 17 * kk - 8.5) * ou + w / 2, 0, w), v_[z] / 0.75, x[0], ch))
                    else:
                        d[m] = np.minimum(d[m], np.maximum(_escrever(u_ * ou, v_, x[0]), fo + 1.0))
    return d


# ==========================================================================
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
    5: dict(
        superficie={
            "prata": (metal_nobre, dict(cor="prata", patina="#2B3438", beira="#FBFDFF", rug=0.27, claro=0.76, escova=0.09, mossa=0.6, mancha=0.65)),
            "esmalte": (esmalte, dict(cor="esmalte", sujo="#04100F", luz="runa", nucleo="chama")),
            "runa": (luz_limpa, dict(luz="runa", nucleo="chama", branco=0.75)),
            "chama": (luz_limpa, dict(luz="runa", nucleo="chama", branco=1.0)),
            "cristal": (cristal_vivo, dict(luz="cristal", nucleo="chama", fundo="#08312B")),
            "osso_prateado": (osso_claro, dict(cor="osso_prateado", claro=0.62, amarelo="#9A9078", encardido=1.0, beira="#F2F8F9", sujo="#1E211E", rug=0.66, poro=0.35, fenda=1.0)),
            "osso_cranio": (osso_claro, dict(cor="osso_cranio", claro=0.72, amarelo="#9A7B48", encardido=0.55, beira="#EFE3C4", sujo="#2E2113", rug=0.62, poro=1.0, fenda=1.0)),
            "osso_femur": (osso_claro, dict(cor="osso_femur", claro=0.70, amarelo="#5F7780", encardido=0.55, beira="#C9D8DC", sujo="#1D2B31", rug=0.74, poro=1.2, fenda=1.0)),
            "madeira": (madeira, dict(cor="madeira", clareia=1.0, tinge=0.55, talho_aceso=True)),
        },
        letras={r"omb_\w+_campo": ("sinal", 0, 66, 17), "fecho_campo": ("sinal", 0, -6, 8.5), "aro_campo": ("volta", 14.0, None), r"trilho\d+": ("trilho", 15.0, 20.0),
                r"omb_\w+_faixa\d|mascara_runa|faixa$": ("faixa", 14.0), "campo": ("janela", 21.0)},
        cristais=r"crista(l|is)|lant_\w+_cristal|omb_\w+_cristais", nitido=("esmalte",), telha="telhado", derrama=dict(luz="runa", forca=0.42, alcance=0.014), teto="#FFFFFF", especular=0.40,
    ),
    3: dict(
        superficie={
            "aco": (metal_nobre, dict(cor="aco", patina="#20252D", beira="#F6F9FC", rug=0.20, claro=0.64, escova=0.26, fundo_escova=0.04, mossa=0.30, mancha=0.14, penas=True, tinta="#0B0D14")),
            "latao": (metal_nobre, dict(cor="latao", patina="#33230E", beira="#F3D596", rug=0.30, claro=0.62, escova=0.08, mossa=0.4, mancha=0.40)),
            "sulco": (metal_nobre, dict(cor="sulco", patina="#0B0D14", beira="#5A6370", rug=0.5, claro=0.4, escova=0.0, mossa=0.0, mancha=0.8)),
            "couro_escuro": (couro, dict(cor="couro_escuro", uso="#6A4A34", beira="#7E5C40", sujo="#0F0906", rug=0.62, corte=2.0, claro=0.85, gasto=0.32)),
            "osso_polido": (osso_claro, dict(cor="osso_polido", claro=0.76, amarelo="#B4935C", encardido=0.50, beira="#F6EEDB", sujo="#33240F", rug=0.44, poro=0.6, fenda=0.9)),
            "madeira": (madeira, dict(cor="madeira", clareia=1.0, tinge=0.45)),
            "luz_dele": (luz_limpa, dict(luz="luz_dele", nucleo="#D9FFF4", branco=0.85)),
        },
        penas=r"omb_\w+_penas\d|pena-?\d+(-?1)?$|penas$", placas=r"asa$|omb_\w+_p\d$", tinta={r"bico_(peito|costas)$": (0.0, 2.0)},
        derrama=dict(luz="luz_dele", forca=0.35, alcance=0.012), teto="#FFFFFF", especular=0.40,
    ),
    4: dict(
        superficie={
            "aco_escurecido": (gravado, dict(cor="aco_escurecido", patina="#0B0C0F", beira="#7C8592", rug=0.34, claro=0.62, escova=0.10, mossa=0.4, mancha=0.40)),
            "ouro": (metal_nobre, dict(cor="ouro", patina="#2E1D0A", beira="#FBE3AC", rug=0.32, claro=0.88, escova=0.06, mossa=0.5, mancha=0.22)),
            "fundo_janela": (fosco, dict(cor="fundo_janela")),
            "osso_limpo": (osso_claro, dict(cor="osso_limpo", claro=0.74, amarelo="#A07F4C", encardido=0.55, beira="#EFE5C6", sujo="#2C1F10", rug=0.62, poro=1.0, fenda=1.0)),
            "pergaminho": (osso_claro, dict(cor="pergaminho", claro=0.72, amarelo="#94774A", encardido=0.6, beira="#E0D5B4", sujo="#3A2B18", rug=0.82, poro=0.0, fenda=0.6)),
            "madeira": (madeira, dict(cor="madeira", clareia=1.0, tinge=0.5)),
            "luz_dele": (luz_limpa, dict(luz="luz_dele", nucleo="#D9FFF4", branco=0.85)),
        },
        vide={"aro$": 0.44, "mascara$": 0.62, r"omb_\w+_p0": 0.92, r"omb_\w+_p\d": 0.62, "arreio": 0.36, r"trilho\d+": 0.44, "cano": 0.72, "asa": 0.78, "biqueira": 0.6, "solado|ponteira|virola|tira|gancho": 0, "no$": 0.5},
        nitido=("aco_escurecido",), derrama=dict(luz="luz_dele", forca=0.35, alcance=0.012), teto="#FFFFFF", especular=0.40,
    ),
    1: dict(
        superficie={
            "couro_gasto": (couro, dict(cor="couro_gasto", uso="#87592F", beira="#B0875A", sujo="#1C1009", rug=0.78, corte=2.6, claro=0.60, gasto=0.26)),
            "bronze": (metal_nobre, dict(cor="bronze", patina="#2F3427", beira="#C09A5E", rug=0.56, claro=0.60, escova=0.06, mossa=1.2, mancha=0.75)),
            "corda": (corda, dict(cor="corda", beira="#C9B98F", sujo="#2A2114")),
            "osso_cru": (osso_claro, dict(cor="osso_cru", claro=0.66, amarelo="#7D6238", encardido=0.75, beira="#D8CBA6", sujo="#2B1E10", rug=0.82, poro=0.7, fenda=1.0)),
            "madeira": (madeira, dict(cor="madeira", clareia=1.25, tinge=0.6, terra=(1975, 2060))),
        },
        derrama=None, teto="#FFFFFF", especular=0.30,
    ),
    2: dict(
        superficie={
            "ferro": (ferro_batido, dict(cor="ferro", beira="#AEB6BF", sujo="#0F0E0E", rug=0.44, martelo=0.016, fundo=0.75, azul=0.12, ferrugem=0.85)),
            "rebite": (metal_nobre, dict(cor="rebite", patina="#2A1A10", beira="#D3D8DD", rug=0.38, claro=0.62, escova=0.0, mossa=1.0, mancha=0.45)),
            "couro_marrom": (couro, dict(cor="couro_marrom", uso="#80583A", beira="#94683F", sujo="#140C07", rug=0.62, corte=2.0, claro=0.72, gasto=0.25)),
            "cera": (cera, dict(cor="cera", dentro="#C98E48", beira="#FBF3DA", sujo="#6E5630")),
            "pavio": (fosco, dict(cor="pavio")),
            "osso": (osso_claro, dict(cor="osso", claro=0.70, amarelo="#8C6E42", encardido=0.65, beira="#E6DBBC", sujo="#2A1C0F", rug=0.72, poro=1.2, fenda=1.1)),
            "madeira": (madeira, dict(cor="madeira", clareia=1.1, tinge=0.5)),
        },
        derrama=None, teto="#FFFFFF", especular=0.35,
    ),
}


def _moldura(c, g, onde):
    """Medida própria de cada pedaço solto (pena, cristal): lx = m para o lado, lv = m ao longo a partir da raiz, lt = 0 a 1.
    A raiz é a ponta mais larga."""
    pos, ob = g["pos"], c["objs"][0]
    g["lx"], g["lv"], g["lt"] = (np.zeros(len(pos), np.float32) for _ in range(3))
    g["comp"], g["local"] = np.zeros(len(pos), np.float32), np.asarray(onde).copy()
    if not onde.any():
        return
    de, _ = T.componentes(ob, sorted(set(c["face"][onde].tolist())))
    k = np.array([de[f] for f in c["face"][onde]])
    ix = np.flatnonzero(onde)
    for q in np.unique(k):
        i = ix[k == q]
        if len(i) < 12:                                                  # um texel perdido não tem direção
            g["local"][i] = False
            continue
        p = pos[i] - pos[i].mean(0)
        e = np.linalg.svd(p[:: max(1, len(p) // 1500)], full_matrices=False)[2]
        v, x = p @ e[0], p @ e[1]
        a, b = v < np.percentile(v, 20), v > np.percentile(v, 80)
        if np.ptp(x[a]) < np.ptp(x[b]):
            v = -v
        v = v - v.min()
        g["lx"][i], g["lv"][i], g["lt"][i], g["comp"][i] = x, v, v / max(v.max(), 1e-5), q


def _luz_dos_vizinhos(pos, n, y, raio=0.010):
    """Média do AO dos texels vizinhos virados para o mesmo lado, puxada para o mais aberto. No crânio reduzido as lâminas se cruzam sob o aro,
    e a metade enterrada de um triângulo grande deixava uma faixa preta de borda reta na testa."""
    i = np.random.default_rng(5).choice(len(pos), min(len(pos), 40000), replace=False)
    d, k = cKDTree(pos[i]).query(pos, k=64, distance_upper_bound=raio)
    ok = k < len(i)
    k = i[np.minimum(k, len(i) - 1)]
    w = ok * np.exp(-(np.where(ok, d, 1) / (0.55 * raio)) ** 2) * np.clip((np.einsum("ij,ikj->ik", n, n[k]) - 0.2) / 0.8, 0, 1) * (0.02 + y[k] ** 2)
    s = w.sum(1)
    return np.where(s > 1e-4, (w * y[k]).sum(1) / np.maximum(s, 1e-6), y).astype(np.float32)


def _regua_da_corda(c, g, onde):
    """Régua de cada cordão (tubo solto): `corda_t` = mm ao longo do eixo, `corda_a` = ângulo em volta (rad), `corda_d` = diâmetro (mm),
    e o `eixo` do próprio cordão. Os anéis de vértices saem andando pela malha a partir de uma ponta."""
    ob, pos = c["objs"][0], g["pos"]
    me = ob.data
    co = np.zeros(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) @ np.array(ob.matrix_world.to_3x3(), np.float32).T + np.array(ob.matrix_world.translation, np.float32)
    _, un = np.unique(np.round(co, 6), axis=0, return_inverse=True)      # vértice partido (vinco) conta como um só
    un = un.ravel()
    pt = np.zeros((un.max() + 1, 3), np.float32)
    pt[un] = co
    faces = sorted(set(c["face"][onde].tolist()))
    mat_ = T.attr_np(ob, "kit_sup")
    alvo = mat_[me.polygons[faces[0]].vertices[0]]
    viz, uso = {}, {}
    for f in me.polygons:
        if mat_[f.vertices[0]] != alvo:
            continue
        v = [int(un[i]) for i in f.vertices]
        for a, b in zip(v, v[1:] + v[:1]):
            viz.setdefault(a, set()).add(b)
            viz.setdefault(b, set()).add(a)
            uso[min(a, b), max(a, b)] = uso.get((min(a, b), max(a, b)), 0) + 1
    borda = {v for k, n_ in uso.items() if n_ == 1 for v in k}
    tubo, tubos = {}, []
    for ini in viz:
        if ini in tubo:
            continue
        fila = [ini]
        tubo[ini] = len(tubos)
        for a in fila:
            for b in viz[a]:
                if b not in tubo:
                    tubo[b] = len(tubos)
                    fila.append(b)
        tubos.append(fila)
    g["corda_t"], g["corda_a"], g["corda_d"] = (np.zeros(len(pos), np.float32) for _ in range(3))
    ix = np.flatnonzero(onde)
    de = np.array([tubo[int(un[i])] for i in c["tri"][ix][:, 0]])
    for k in np.unique(de):
        vs, i = tubos[k], ix[de == k]
        pta = [v for v in vs if v in borda]
        if pta:                                                         # um anel aberto: a ponta por onde se começa
            anel, fila = {pta[0]}, [pta[0]]
            for a in fila:
                for b in viz[a]:
                    if b in borda and b not in anel and uso.get((min(a, b), max(a, b))) == 1:
                        anel.add(b)
                        fila.append(b)
        else:                                                           # tampado: o vértice mais longe do meio
            anel = {vs[int(np.argmax(np.linalg.norm(pt[vs] - pt[vs].mean(0), axis=1)))]}
        nivel, atual, visto = [], sorted(anel), set(anel)
        while atual:
            nivel.append(atual)
            atual = sorted({b for a in atual for b in viz[a]} - visto)
            visto |= set(atual)
        m = np.array([pt[x].mean(0) for x in nivel])
        if len(m) < 2:
            continue
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))]
        fino = np.linspace(0, s[-1], max(int(s[-1] / 0.0008), 4))
        eixo = np.stack([np.interp(fino, s, m[:, j]) for j in range(3)], 1)
        tg = np.gradient(eixo, axis=0)
        tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-12
        u = np.zeros_like(eixo)
        q = np.cross(tg[0], np.eye(3)[np.abs(tg[0]).argmin()])
        for j, t in enumerate(tg):                                      # quadro que anda com a curva, sem torcer
            q = q - t * (q @ t)
            q /= np.linalg.norm(q) + 1e-12
            u[j] = q
        j = cKDTree(eixo).query(pos[i])[1]
        d = pos[i] - eixo[j]
        g["corda_t"][i] = (fino[j] + (d * tg[j]).sum(1)) * 1000
        g["corda_a"][i] = np.arctan2((d * np.cross(tg[j], u[j])).sum(1), (d * u[j]).sum(1))
        g["corda_d"][i] = 2000 * np.median(np.linalg.norm(d, axis=1))
        g["eixo"][i] = tg[j]


ACESAS = ("luz", "nucleo", "runa", "chama", "luz_dele", "cristal")


def _campos(c, cfg, guia, luzes, solidos, sup):
    """Os campos por texel que os pintores usam (peça inteira, uma vez só)."""
    vals = lambda n: np.clip(T.no_texel(c, {o.name: T.attr_np(o, n) for o in c["objs"]}), 0, 1)            # noqa: E731
    pos, n = c["pos"], c["nrm"]
    ao = np.clip(c["ao"] / 0.95, 0, 1)
    if not cfg.get("sem_ao_de_vertice"):                                # o do vértice conhece o pano por baixo; na arma não há pano, e no crânio ele manchava faces inteiras
        ao = np.minimum(ao, vals("ao") ** 0.8)
    pts = np.array([q for o in c["objs"] for q in T.arestas_vivas(o, range(len(o.data.polygons)), 32.0, 0.0008)], np.float32)
    viva = cKDTree(pts).query(pos, distance_upper_bound=0.05)[0].clip(0, 0.05).astype(np.float32)
    g = dict(pos=pos, nrm=n, ao=ao, quina=vals("quina"), cav=vals("cavidade"), viva=viva, racha=None)
    P, N = _amostrar(solidos)
    ip = T.attr_np(c["objs"][0], "kit_peca")[c["tri"][:, 0]]
    peca = g["nome"] = np.array(_lista())[ip]
    g["sup"] = sup
    aceso = np.isin(sup, ACESAS)
    comprida = np.array([bool(re.match(r"pena|raque|omb_\w+_penas|arco", x)) for x in peca]) | np.char.startswith(sup, "osso") | (sup == "madeira")
    # escovado: cai do pescoço para fora e para baixo, deitado na superfície; peça comprida segue o próprio eixo
    e = np.stack([0.7 * np.sign(pos[:, 0]), np.full(len(pos), 0.15), np.full(len(pos), -0.7)], 1).astype(np.float32)
    e = e - n * (e * n).sum(1, keepdims=True)
    g["eixo"] = e / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-5)
    m_ = comprida | aceso
    if m_.any():
        g["eixo"][m_] = _ao_longo_do_osso(P[::2], pos[m_])
    m_ = np.char.startswith(peca, "cranio_abade")
    if m_.any():
        de, partes = T.componentes(c["objs"][0], np.unique(c["face"][m_]).tolist())
        m_[m_] = np.array([len(partes[de[f]]) > 12 for f in c["face"][m_].tolist()])       # dente solto fica com a sombra dele
        g["ao"][m_] = np.maximum(ao[m_], _luz_dos_vizinhos(pos[m_], n[m_], ao[m_]))
    if (sup == "corda").any():
        _regua_da_corda(c, g, sup == "corda")
        d_ = cKDTree(pos[sup == "corda"]).query(pos, distance_upper_bound=0.02)[0].clip(0, 0.02)
        g["roce"] = np.where(sup == "corda", 0, sd(0.013, 0.004, d_)).astype(np.float32)       # couro que a corda roça em volta do furo
    # junta: distância à peça vizinha (até ~4 mm), para a sujeira e a sombra de contato
    Q, qi = _amostrar(luzes + solidos, 2e-6, com_peca=True)
    dq, iq = cKDTree(Q).query(pos, k=24, distance_upper_bound=0.008)
    outra = (iq < len(Q)) & (qi[np.minimum(iq, len(Q) - 1)] != ip[:, None])
    g["junta"] = np.where(outra, dq, 0.02).min(1).astype(np.float32)
    casa = lambda pad: np.array([bool(pad and re.match(pad, x)) for x in np.unique(peca)])[np.unique(peca, return_inverse=True)[1]]  # noqa: E731
    g["pena"] = casa(cfg.get("penas"))
    g["placa"] = casa(cfg.get("placas"))
    g["pena"] = g["pena"] | g["placa"]
    _moldura(c, g, g["pena"] | casa(cfg.get("cristais")))
    pav = [o for o in solidos if o.data.materials[0]["kit"] == "pavio"]
    g["pavio"] = cKDTree(_amostrar(pav)[0]).query(pos)[0].astype(np.float32) if pav else np.full(len(pos), 9.0, np.float32)
    g["tinta"] = np.zeros(len(pos), np.float32)
    ab = {q: np.nan_to_num(T.no_texel(c, {o.name: T.attr_np(o, q) for o in c["objs"]})) for q in ("carta_a", "carta_b")}
    for pad, (x0, y0) in cfg.get("tinta", {}).items():
        a_, b_ = np.abs(ab["carta_a"] - x0), ab["carta_b"] - y0
        g["tinta"] = np.where(casa(pad), np.maximum(np.clip(1.15 - a_ / 6.0, 0, 1) * sd(9, 0, b_), np.clip(1.5 - np.hypot(a_, b_) / 9.0, 0, 1)), g["tinta"])
    if cfg.get("tinta") and (peca == "ponteira").any():
        x, y, z = MAT._caj(c)["p"].T
        g["tinta"] = np.where((peca == "ponteira") & (y < 0), np.clip(1.15 - np.abs(x) / 6.0, 0, 1) * sd(96, 82, z), g["tinta"])
    if (sup == "aco_escurecido").any():                                  # trepadeira: na carta da peça; sem carta, no eixo dela
        g["vu"], g["vv"], g["vide_esc"], g["tem_vide"] = ab["carta_a"].copy(), ab["carta_b"].copy(), np.ones(len(pos), np.float32), np.ones(len(pos), np.float32)
        for q in np.unique(peca[sup == "aco_escurecido"]):
            m = np.flatnonzero(peca == q)
            k = next((v for pad, v in cfg["vide"].items() if re.match(pad, q)), 0.8)
            if k == 0:
                g["tem_vide"][m] = 0
            if np.ptp(g["vu"][m]) < 1:
                x = pos[m] - pos[m].mean(0)
                e = np.linalg.svd(x[:: max(1, len(x) // 1500)], full_matrices=False)[2]
                g["vu"][m], g["vv"][m] = x @ e[0] * 1000, x @ e[1] * 1000
            g["vide_esc"][m] = max(k, 0.1)
            meio = (np.percentile(g["vv"][m], 5) + np.percentile(g["vv"][m], 95)) / 2
            g["vv"][m] += 26 * max(k, 0.1) - meio                       # a volta fica no meio da peça
    g["telha"] = np.zeros(len(pos), np.float32)
    if cfg.get("telha") and (peca == cfg["telha"]).any():                # telhas de escama gravadas no telhado da torre
        x, y, z = MAT._caj(c)["p"].T
        raio, volta = np.hypot(x, y), np.arctan2(y, x) / (2 * math.pi) * 30
        fila = np.floor(raio / 17)
        u = np.mod(volta + 0.5 * np.mod(fila, 2), 1) - 0.5
        f = raio / 17 - fila
        borda = np.abs(f - (0.95 - 1.5 * u * u)) * 17
        g["telha"] = np.exp(-(borda / 1.1) ** 2) * (peca == cfg["telha"]) * (raio > 14)
    if cfg.get("letras") and (sup == "esmalte").any():
        g["letra"] = _letras_no_texel(c, g, cfg)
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


def _area_uv(uv, lf, m):
    """Área no UV das faces `m` (leque de triângulos por face)."""
    a = 0.0
    ini = np.searchsorted(lf, m)
    fim = np.searchsorted(lf, m, side="right")
    for i, f in zip(ini, fim):
        p = uv[i:f]
        x, y = p[1:-1] - p[0], p[2:] - p[0]
        a += float(np.abs((x[:, 0] * y[:, 1] - x[:, 1] * y[:, 0]).sum())) / 2
    return a


def _ilhas_dobradas(me, uv, ilha, passo=0.0006):
    """Ilhas que o desdobramento deitou sobre si mesmas ou espremeu: duas faces no mesmo texel mostram a tinta uma da outra, com borda reta."""
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    tl, tp, ta = np.zeros(nt * 3, np.int64), np.zeros(nt, np.int64), np.zeros(nt, np.float32)
    me.loop_triangles.foreach_get("loops", tl)
    me.loop_triangles.foreach_get("polygon_index", tp)
    me.loop_triangles.foreach_get("area", ta)
    q = uv[tl.reshape(-1, 3)].astype(np.float64)
    a = 0.5 * ((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0]))
    ti, ruins = ilha[tp], []
    for i in np.unique(ti):
        m = np.flatnonzero(ti == i)
        if len(m) < 2:
            continue
        esc2 = ta[m].sum() / max(np.abs(a[m]).sum(), 1e-12)             # m² por unidade de UV²
        magro = np.abs(a[m]) * esc2 < 0.16 * ta[m]
        virado = a[m] * np.sign(a[m].sum()) < 0
        x = (q[m] - q[m].reshape(-1, 2).min(0)) * math.sqrt(esc2) / passo
        lado = np.ceil(x.reshape(-1, 2).max(0)).astype(int) + 2
        dobra = 0
        if lado.max() < 6000:
            conta = np.zeros(lado, np.int16)
            for t in x:
                p0, p1 = np.floor(t.min(0)).astype(int), np.ceil(t.max(0)).astype(int) + 1
                X, Y = np.mgrid[p0[0]:p1[0], p0[1]:p1[1]] + 0.5
                den = (t[1, 1] - t[2, 1]) * (t[0, 0] - t[2, 0]) + (t[2, 0] - t[1, 0]) * (t[0, 1] - t[2, 1])
                if abs(den) < 1e-9:
                    continue
                l0 = ((t[1, 1] - t[2, 1]) * (X - t[2, 0]) + (t[2, 0] - t[1, 0]) * (Y - t[2, 1])) / den
                l1 = ((t[2, 1] - t[0, 1]) * (X - t[2, 0]) + (t[0, 0] - t[2, 0]) * (Y - t[2, 1])) / den
                conta[p0[0]:p1[0], p0[1]:p1[1]] += (l0 > 0.02) & (l1 > 0.02) & (l0 + l1 < 0.98)
            dobra = int((conta > 1).sum()) * passo ** 2
        if dobra > 2e-6 or ta[m][magro | virado].sum() > max(1.2e-5, 0.03 * ta[m].sum()):
            ruins.append(int(i))
    return ruins


def abrir_uv(ob, cone=72.0, vinco=88.0, escondido=0.4, maior=None, fino=None):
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
    ilha = np.full(len(nf), -1)

    def crescer(k, graus):
        cc = math.cos(math.radians(graus))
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
        return k
    k = crescer(0, cone)
    for _ in range(4):                                                  # farelo entra na ilha vizinha
        t = np.bincount(ilha, ar, k)
        med = np.stack([np.bincount(ilha, nf[:, x] * ar, k) for x in range(3)], 1)
        med /= np.linalg.norm(med, axis=1, keepdims=True) + 1e-12
        for f in np.flatnonzero(t[ilha] < 5e-4):
            q = [(c, ilha[g]) for g, c in viz[f] if t[ilha[g]] > t[ilha[f]] and nf[f] @ med[ilha[g]] > -0.1]
            if q:
                ilha[f] = max(q)[1]
    ctr = np.array([f.calc_center_median() for f in bm.faces])
    if not ob.data.uv_layers:
        ob.data.uv_layers.new(name="UVMap")
    lf = np.repeat(np.arange(len(nf)), [len(f.verts) for f in bm.faces])
    cones, partidas = [52.0, 38.0, 26.0], 0
    for volta in range(2 + len(cones)):
        for e in bm.edges:
            e.seam = bool(len(e.link_faces) != 2 or ilha[e.link_faces[0].index] != ilha[e.link_faces[1].index])
        bm.to_mesh(ob.data)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.unwrap(method="CONFORMAL", fill_holes=False, margin=0.0)
        bpy.ops.object.mode_set(mode="OBJECT")
        uv = np.zeros(len(lf) * 2, np.float32)
        ob.data.uv_layers.active.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        if volta:                                                       # a ilha que dobrou cresce de novo num cone mais fechado
            ruins = _ilhas_dobradas(ob.data, uv, ilha) if volta <= len(cones) else []
            if not ruins:
                break
            partidas += len(ruins)
            ilha[np.isin(ilha, ruins)] = -1
            k = crescer(k, cones[volta - 1])
            continue
        # anel e tira em arco enchem mal o atlas (o arco abraça um vazio): cortados em trechos quase retos
        for q in np.unique(ilha):
            m, x = np.flatnonzero(ilha == q), uv[ilha[lf] == q]
            if len(m) < 8 or len(x) < 3:
                continue
            x = x - x.mean(0)
            t = np.ptp(x @ np.linalg.eigh(x.T @ x)[1], axis=0)
            c_ = ctr[m]
            comp = np.linalg.norm(np.ptp(c_, axis=0))
            esc = math.sqrt(ar[m].sum() / max(_area_uv(uv, lf, m), 1e-12))
            if ar[m].sum() / max(t[0] * t[1] * esc * esc, 1e-9) > 0.38 or comp < 0.09:
                continue
            n_ = min(int(math.ceil(comp / 0.07)), 8)
            k0 = c_[np.argmax(np.linalg.norm(c_ - c_.mean(0), axis=1))][None]
            while len(k0) < n_:
                k0 = np.vstack([k0, c_[np.argmax(cKDTree(k0).query(c_)[0])]])
            for _ in range(6):
                w = cKDTree(k0).query(c_)[1]
                k0 = np.array([c_[w == j].mean(0) if (w == j).any() else k0[j] for j in range(n_)])
            ilha[m] = np.where(w == 0, ilha[m], k + w)
            k += n_
    bm.free()
    T.uv_metros(ob)
    ao = T.attr_np(ob, "ao")
    lv, lf = np.zeros(len(ob.data.loops), int), np.repeat(np.arange(len(nf)), [p.loop_total for p in ob.data.polygons])
    ob.data.loops.foreach_get("vertex_index", lv)
    m = np.bincount(ilha[lf], ao[lv], k) / np.maximum(np.bincount(ilha[lf], minlength=k), 1)
    esc = np.where(m < 0.42, escondido, 1.0)
    if fino is not None:                                                # cordão: fica no fundo do furo, mas o fio enviesado some com texel grande
        esc = np.where(np.bincount(ilha, ar * fino, k) / np.maximum(np.bincount(ilha, ar, k), 1e-12) > 0.5, 1.7, esc)
    if maior is not None:                                               # faces com letra ou desenho fino pedem mais texel
        esc = esc * (1 + 0.6 * (np.bincount(ilha, ar * maior, k) / np.maximum(np.bincount(ilha, ar, k), 1e-12) > 0.5))
    a = np.zeros(len(lv) * 2, np.float32)
    ob.data.uv_layers.active.data.foreach_get("uv", a)
    ob.data.uv_layers.active.data.foreach_set("uv", (a.reshape(-1, 2) * esc[ilha[lf]][:, None]).astype(np.float32).ravel())
    print("[pintura] ilhas de UV:", len(np.unique(ilha)), "| reduzidas:", int((esc[np.unique(ilha)] < 1).sum()), "| dobradas e partidas:", partidas)


# lado da textura por encaixe: o texel fica entre 0,7 e 1,3 mm em todos
LADO = {"peito": 1024, "arma": 1024, "cabeca": 1024, "bracos": 512, "pernas": 512, "pes": 512}


def pintar_kit(encaixe, nivel, obs, n=None):
    """Troca a cor de vértice por UMA textura do encaixe (cor, ORM, normal, emissão). Devolve [malha única]."""
    cfg, n = dict(NIVEIS[nivel], sem_ao_de_vertice=encaixe == "arma"), n or LADO[encaixe]
    pal = json.loads((pathlib.Path(__file__).parent.parent / "kits.json").read_text(encoding="utf-8"))["niveis"][nivel - 1]["paleta"]
    for o in obs:
        marcar(o)
    guia, fica = [], []
    for o in obs:
        peca, li = T.attr_np(o, "kit_peca"), _lista()
        tiras = [i for i in np.unique(peca) if cfg.get("racha") and TIRINHA.match(li[i])]
        guia += [_ler_guia(o, np.flatnonzero(peca == i)) for i in tiras]
        ids = tiras + [i for i in np.unique(peca) if cfg.get("letras") and LETRA.match(li[i])]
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
    b.inputs["Specular IOR Level"].default_value = cfg.get("especular", 0.22)
    b.inputs["Emission Strength"].default_value = 1.0
    b.inputs["Metallic"].default_value = 1.0
    luzes = [o for o in fica if o.data.materials[0]["kit"] in ACESAS]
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
    fino = [sups.index(q) for q in cfg.get("nitido", ()) if q in sups]
    de_face = T.attr_np(ob, "kit_sup")[[p.vertices[0] for p in ob.data.polygons]]
    abrir_uv(ob, maior=np.isin(de_face, fino) * 1.0, fino=(de_face == sups.index("corda")) * 1.0 if "corda" in sups else None)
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
            gm = {k: v[m] for k, v in g.items() if v is not None}
            if f is madeira:                                             # usa o pintor do cajado, que lê os campos crus
                gm["c"] = {k: (v[m] if isinstance(v, np.ndarray) and len(v) == N and k != "mask" else v) for k, v in c.items()}
            x = f(gm, p, pal)
            for k, v in x.items():
                r[k][m] = v
        solido = ~np.isin(sup, ACESAS)
        if cfg.get("racha"):
            rachar({**g, "racha_face": g["racha_face"] * solido} if g["racha"] is not None else g, r, cfg["racha"], pal)
        b.inputs["Specular IOR Level"].default_value = cfg.get("especular", 0.22)
        q = cfg["derrama"]
        if q and copias[0]:
            r["emi"] += L(pal[q["luz"]]["hex"])[None] * (q["forca"] * g["derrama"] * solido * (0.45 + 0.55 * g["ao"]))[:, None]
        return r
    fora = tuple(o.name for o in bpy.context.scene.objects if o.type == "MESH" and o is not ob)
    T.pintar_pecas([dict(mat=nome, n=n, n_nrm=n, pintor=pintor, uso=f"kit nível {nivel}, {encaixe}", tipo="kit_pintado")], ao_dist=0.05, ao_amostras=32, ocultar_ao=fora, margem_px=1.5)
    for k in (k for g_ in copias for k in g_):
        bpy.data.objects.remove(k, do_unlink=True)
    ob.data.uv_layers.remove(ob.data.uv_layers[T.UV_M])
    return [ob]
