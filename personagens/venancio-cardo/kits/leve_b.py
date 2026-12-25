"""Versão leve da segunda família: `glb/<peça>_t1b.glb` -> `glb_leve/<peça>_t1b.glb`, um material por peça.

    python3 leve_b.py --campos <pasta> [--encaixes arma,cabeca,peito,bracos,pernas,pes,carta]

`--campos` é a pasta que familia_b.py e arma_b.py gravam: diz de que parte é cada triângulo.
O que é pano que acompanha o pano (barra, gola, touca) nasce outra vez, do **corpo leve**: as faces ficam paralelas às dele e não o furam.
O que se repete (selos, nós, mechas da franja) é refeito com a forma mais simples. O resto reduz-se da cheia, como em leve.py.
"""
from __future__ import annotations

import argparse
import pathlib
import pickle
import types

import numpy as np
from scipy.spatial import cKDTree

import familia_b as FB
import glb_b as G
import leve as L
import leve_malha as M
import leve_textura as X
import pano_b as B

unit, math_tau = M.unit, 2 * np.pi
# triângulos: nunca acima da peça mais pesada da primeira família no mesmo lugar, para a pior mistura não crescer
TETO = {"arma": 3906, "cabeca": 1840, "peito": 4882, "bracos": 1146, "pernas": 1045, "pes": 847, "carta": 80}
LADO = {"arma": 512, "cabeca": 512, "peito": 512, "bracos": 512, "pernas": 512, "pes": 256, "carta": 128}
FOLHA = {"pernas": "faixa", "peito": "gola", "cabeca": "touca"}
NO_RELEVO = {"pernas": ("_cordao", "alfinete"), "peito": (), "cabeca": (), "carta": ()}


def nomes_das_faces(m, campos, nome):
    """O objeto de que veio cada face: o ponto pintado mais perto, por votos da ilha inteira."""
    z = np.load(pathlib.Path(campos) / f"{nome}.npz")
    r = z["g_nome"][cKDTree(z["g_pos"][::2]).query(m.V[m.F].mean(1))[1] * 2]
    il = m.ilhas()
    for k in np.unique(il):
        v, c = np.unique(r[il == k], return_counts=True)
        r[il == k] = v[c.argmax()]
    return r


def partes(m):
    """Os pedaços soltos de uma malha."""
    il = m.ilhas()
    return [m.faces(il == k) for k in np.unique(il)]


def eixos(V):
    """Centro e eixos principais, do mais comprido ao mais curto."""
    c = V.mean(0)
    return c, np.linalg.svd(V - c, full_matrices=False)[2]


def virada(V, F, fora):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    return F if (n @ fora).sum() > 0 else F[:, ::-1]


def selo(q):
    """Bolacha de seis lados: 4 triângulos em cima e 12 em volta."""
    v = np.unique(q.V[np.unique(q.F)], axis=0)
    c, e = eixos(v)
    n = e[2] * np.sign(e[2] @ (c * [1, 1, 0]) + 1e-9)
    h = (v - c) @ n
    r = np.linalg.norm((v - c) - h[:, None] * n, axis=1).max()
    a = np.arange(6) * math_tau / 6 + .3
    P = np.vstack([c + r * (np.cos(a)[:, None] * e[0] + np.sin(a)[:, None] * e[1]) * k + n * z for k, z in ((1, h.min()), (.95, h.max() * .92))])
    F = [f for i in range(6) for j in [(i + 1) % 6] for f in ((i, j, 6 + j), (i, 6 + j, 6 + i))]
    F = np.vstack([virada(P, np.array(F[2 * i:2 * i + 2]), P[F[2 * i][2]] - c) for i in range(6)] + [virada(P, np.array([(6, 7, 8), (6, 8, 9), (6, 9, 11), (9, 10, 11)]), n)])
    return M.Malha(P, F, np.repeat(q.W[q.F].mean((0, 1))[None], len(P), 0))




def no(q, eixo):
    """Nó de corda: dois cones de quatro lados, 8 triângulos."""
    v = q.V[np.unique(q.F)]
    c = (v.max(0) + v.min(0)) / 2
    x = unit(np.cross(eixo, np.eye(3)[np.abs(eixo).argmin()]))
    y = np.cross(eixo, x)
    t = (v - c) @ eixo
    r = np.quantile(np.linalg.norm(v - c - t[:, None] * eixo, axis=1), .9) * 1.12
    P = np.vstack([c + eixo * t.max() * 1.15, c + eixo * t.min() * 1.15] + [c + r * (np.cos(a) * x + np.sin(a) * y) for a in np.arange(4) * np.pi / 2 + np.pi / 4])
    F = np.array([f for i in range(4) for j in [(i + 1) % 4] for f in ((0, 2 + i, 2 + j), (1, 2 + j, 2 + i))])
    d = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    F = np.where(((d * (P[F].mean(1) - c)).sum(1) > 0)[:, None], F, F[:, ::-1])
    return M.Malha(P, F, np.repeat(q.W[q.F].mean((0, 1))[None], len(P), 0))


def mecha(q, fora):
    """Mecha da franja: a face de cima, em 3 triângulos, com os pontos da cheia (raiz, meio e ponta)."""
    i = np.unique(q.F)
    v, w = q.V[i], q.W[i]
    c, e = eixos(v)
    t = (v - c) @ e[0]
    larg = [np.ptp(((v - c) @ e[1])[s]) if s.any() else 0 for s in (t < np.quantile(t, .2), t > np.quantile(t, .8))]
    if larg[1] > larg[0]:                                                    # a ponta é o lado fino
        e[0], t = -e[0], -t
    x = (v - c) @ e[1]
    fim, ini = t.argmax(), t < np.quantile(t, .34)
    meio = ~ini & (t < t[fim] - .25 * np.ptp(t))
    if not meio.any():
        meio = ini
    k = [np.flatnonzero(s)[f(x[s])] for s in (ini, meio) for f in (np.argmin, np.argmax)] + [fim]
    F = np.array([(0, 1, 3), (0, 3, 2), (2, 3, 4)])
    return M.Malha(v[k], virada(v[k], F, fora), w[k])


def simples(m, nm, e):
    """O que se refaz com a forma mais simples: ([malhas], faces da cheia que elas dispensam)."""
    out, usa = [], np.zeros(len(m.F), bool)
    if e == "pernas":
        for k in np.unique(nm):
            if k.startswith("chumbo") and not k.endswith("_cordao"):
                out.append(selo(m.faces(nm == k)))
                usa |= nm == k
    if e == "peito":
        for lado in ("disciplina_e", "disciplina_d"):
            q = nm == lado + "_nos"
            for x in partes(m.faces(q)):
                out.append(no(x, np.array([0, 0, 1.0])))
            usa |= q
        q = nm == "franja"
        il = m.ilhas()
        for i in np.unique(il[q]):
            f = q & (il == i)
            c = m.V[m.F[f]].mean((0, 1))
            out.append(mecha(m.faces(f), unit(c - np.array([0, -.03, c[2] - .05]))))
        usa |= q
    return out, usa


def folha(e, leve, cheia):
    r = FB.malha_da_gola(leve, cheia) if e == "peito" else {"pernas": FB.malha_da_barra, "cabeca": FB.malha_da_touca}[e](leve, True)
    V, F, W = r[:3]
    if e == "pernas":                                                        # em baixo a bainha da saia já esconde a beirada
        F = F[~((r[4][F].max(1) >= 1) & (V[F][:, :, 2].mean(1) < .1))]
    u, i = np.unique(F, return_inverse=True)
    return M.Malha(V[u], i.reshape(-1, 3), M.limitar(W[u]))


def setores(e, b, q):
    """Pano que se abre em folhas no UV; -1 = o resto."""
    c, r = b.V[b.F].mean(1), np.full(len(b.F), -1)
    a = np.degrees(np.arctan2(c[:, 0], -c[:, 1]))
    r[q] = {"pernas": np.floor((a + 180) / 90) % 4, "peito": np.floor((a + 225) / 90) % 4, "cabeca": (c[:, 0] > 0) * 1.0}[e][q]
    return r


def fazer_pano(a, e):
    nome = f"{e}_t1b"
    g, gc = M.Glb(L.CHEIA / f"{nome}.glb"), M.Glb(L.CHEIA / "corpo.glb")
    m, corpo = g.malha(), gc.malha()
    nm = nomes_das_faces(m, a.campos, nome)
    cheia = B.ler(L.CHEIA / "corpo.glb", *FB.PANO[e])
    F0 = folha(e, B.ler_leve(a.saida / "corpo.glb", cheia, furos=e != "cabeca"), cheia)
    novas, usa = simples(m, nm, e)
    cola = np.array([any(k in x for k in NO_RELEVO[e]) for x in nm])
    resto = (nm != FOLHA[e]) & ~usa & ~cola
    falta = TETO[e] - len(F0.F) - sum(len(x.F) for x in novas)
    L.aviso(f"{nome}: folha {len(F0.F)}, refeitas {len(novas)} em {sum(len(x.F) for x in novas)}, sobram {falta} para {resto.sum()}:",
            {k: int((nm == k).sum()) for k in np.unique(nm[resto])})
    pr = L.chave_poses(gc)
    juntas = [F0] + novas
    if resto.any():
        r = m.faces(resto)
        corda = np.array([k.startswith(("atilho", "disciplina")) for k in nm]) & resto & (e == "peito")
        if len(r.F) > falta and corda.any():                                 # a corda já vem no osso: reduzida, vira fita
            juntas.append(m.faces(corda))
            r, falta = m.faces(resto & ~corda), falta - corda.sum()
        if len(r.F) > falta:
            r = M.reduzir(r, falta - 4, pr[:4], peso=np.clip(M.nota(r, pr[::2], outra=corpo) * 4, .12, 1))
        juntas.append(r)
    juntas = [x.faces(x.areas() > 2e-8) for x in juntas]                    # face sem área prende o abridor de UV
    na_ = len(juntas[0].F)
    b = M.somar(juntas)
    na = np.zeros(len(b.F), bool)
    na[:na_] = True
    # de que pedaço da cheia lê cada face: a folha lê a folha, o resto lê a ilha mais perto do mesmo tipo
    alta = m.faces(~cola)
    alta.g = alta.ilhas() + 1
    alta.g[nm[~cola] == FOLHA[e]] = 0
    q = alta.g > 0
    c = np.repeat(np.arange(q.sum()), 3)
    perto = cKDTree(alta.V[alta.F[q]].reshape(-1, 3))
    b.g = np.zeros(len(b.F), int)
    if (~na).any():
        b.g[~na] = alta.g[q][c[perto.query(b.V[b.F[~na]].mean(1))[1]]]
        casa = {tuple(p): k for p, k in zip(np.round(alta.V[alta.F[q]].reshape(-1, 3), 7).tolist(), np.repeat(alta.g[q], 3))}
        for k in np.flatnonzero(~na):                                        # o que veio inteiro da cheia sabe de que pedaço é
            g_ = [casa.get(tuple(p)) for p in np.round(b.V[b.F[k]], 7).tolist()]
            if g_[0] and g_[0] == g_[1] == g_[2]:
                b.g[k] = g_[0]
        il = b.ilhas()                                                       # a ilha inteira lê o mesmo pedaço
        for k in np.unique(il[~na]):
            v, n = np.unique(b.g[il == k], return_counts=True)
            b.g[il == k] = v[n.argmax()]
    nb = M.nota(b, pr[::2], outra=corpo)
    dens = np.clip(nb / .2, .3, 1)
    colados = None
    if cola.any():
        alvo = [0] if e == "pernas" else np.unique(b.g)
        colados = {k: m.faces(cola) for k in alvo}
    esp = g.j["materials"][0].get("extensions", {}).get("KHR_materials_specular", {}).get("specularFactor", 1.0)
    r = L.terminar(g, alta, b, dens, colados, a.saida / f"{nome}.glb", nome, LADO[e], setor=setores(e, b, na), pano=na, especular=round(esp, 2), q=(87, 82, 80, 86))
    if e == "pernas":
        G.piso_da_sombra(a.saida / f"{nome}.glb", .55)
    return r


def fazer_carta(a):
    g = M.Glb(L.CHEIA / "carta.glb")
    m = g.malha()
    pr = L.chave_poses(M.Glb(L.CHEIA / "corpo.glb"))[:1]
    b = M.reduzir(m, TETO["carta"] - 4, pr)
    m.g, b.g = np.zeros(len(m.F), int), np.zeros(len(b.F), int)
    return L.terminar(g, m, b, np.ones(len(b.F)), None, a.saida / "carta.glb", "carta", LADO["carta"], especular=.3, q=(87, 82, 80, 86))


def guardar_receita(pasta):
    """Guarda o que a assadura usou (malhas, UV, normais): niveis_b.py assa os outros níveis por cima do mesmo UV."""
    antes = X.assar

    def assar(g, alta, baixa, uv, nc, px, *r, **k):
        pasta.mkdir(parents=True, exist_ok=True)
        with open(pasta / f"{ATUAL[0]}.pkl", "wb") as f:
            pickle.dump((alta, baixa, uv, nc, px, r, k), f)
        return antes(g, alta, baixa, uv, nc, px, *r, **k)
    X.assar = assar


ATUAL = [""]


def fazer(a, e):
    if e == "carta":
        return fazer_carta(a)
    if e in FOLHA:
        return fazer_pano(a, e)
    L.PECA[e] = TETO[e] - 6, LADO[e]
    r = L.fazer_peca(types.SimpleNamespace(saida=a.saida), e, "1b")
    if e == "arma":
        j, dados = G.abrir(L.CHEIA / "arma_t1b.glb")
        x = j["materials"][0]
        cor, forca = x["emissiveFactor"], x["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"]
        G.descolorir(a.saida / "arma_t1b.glb", cor, forca)
    return r


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--campos", required=True)
    ap.add_argument("--encaixes", default=",".join(TETO))
    ap.add_argument("--saida", type=pathlib.Path, default=L.LEVE)
    ap.add_argument("--trab", type=pathlib.Path, default=L.TRAB)
    ap.add_argument("--receitas", type=pathlib.Path, help="pasta para niveis_b.py")
    a_ = ap.parse_args()
    L.TRAB = a_.trab
    if a_.receitas:
        guardar_receita(a_.receitas)
    for e_ in a_.encaixes.split(","):
        ATUAL[0] = e_
        fazer(a_, e_)
