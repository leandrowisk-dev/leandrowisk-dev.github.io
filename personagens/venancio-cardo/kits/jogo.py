"""
Versão do Venâncio para a câmera do jogo: glb_leve/ -> glb_jogo/, com cerca de metade dos triângulos.

  python3 kits/jogo.py corpo                 corpo.glb (a forma sai da leve; a textura é lida outra vez da cheia)
  python3 kits/jogo.py pecas [nome,nome]     arma_t0 e peito_t1, da cheia, com o orçamento de PECA
  python3 kits/jogo.py medir [ossos|jogo|perto|encaixe]
  python3 kits/jogo.py imagem                provas/jogo.jpg

Não se tiram faces só porque a câmera do jogo não as vê: a mesma malha aparece de frente e de corpo inteiro no ecrã de equipamento. Só saem as que
nada vê de -5 a 90 graus de altura, a toda a volta, em nenhuma ação. Imagem e medidas: uns 50 min num núcleo. glb/ e glb_leve/ são só lidos.
"""
from __future__ import annotations

import argparse
import math
import pathlib
import sys
import tempfile
import types

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parent)]

import acerto_b as AC  # noqa: E402  (traz o bpy)
import leve as L  # noqa: E402
import leve_malha as M  # noqa: E402
import leve_textura as X  # noqa: E402
import numpy as np  # noqa: E402

LEVE, JOGO = L.LEVE, AQUI / "glb_jogo"
unit = M.unit
# triângulos da folha de fora de cada peça do corpo; o forro soma-se (é cópia dela) e as contas do terço levam 8 cada
CORPO = {"saia": 640, "manga": 330, "capuz": 950, "escapulario": 420, "tunica": 250, "manga_dir": 144, "meias": 90, "corda": 340, "cinto": 400,
         "franja": 170, "cranio": 270, "tinteiro": 130, "livro": 600, "fita": 16, "corrente": 160, "rosario": 60, "rosto": 570, "olhos": 69,
         "mao_e": 400, "mao_d": 440, "faixa": 100, "pes": 250}
PECA = {"arma_t0": 2850, "peito_t1": 2750}
L.GUARDA["arma_t0"] = {176: .5}                                              # o miolo da volta do cajado: com poucas faces sai de dentro dos ossos
RECOLHE = ("capuz", "manga", "escapulario", "saia", "tunica", "manga_dir", "pes", "mao_d")   # têm peças de kit pousadas por cima


def camaras(n=96, baixo=-5.0):
    return DE_FABRICA(n, baixo)


DE_FABRICA, M.camaras = M.camaras, camaras


# ==========================================================================
# Corpo
# ==========================================================================
def conta_simples(q):
    """Conta do terço em 8 triângulos: duas pontas e uma roda de quatro."""
    v = q.V[np.unique(q.F)]
    c = (v.min(0) + v.max(0)) / 2
    r = np.linalg.norm(v - c, axis=1)
    e = np.linalg.svd(v - c, full_matrices=False)[2]
    r = np.median(r)
    P = np.vstack([c + s * a * r * k for a, k in zip(e, (1.12, 1.15, 1.15)) for s in (1, -1)])
    F = np.array([(a, b, d) for a in (0, 1) for b in (2, 3) for d in (4, 5)])
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    F = np.where(((n * (P[F].mean(1) - c)).sum(1) > 0)[:, None], F, F[:, ::-1])
    return M.Malha(P, F, np.repeat(q.W[q.F].mean((0, 1))[None], 6, 0))


def assentar(q, base, lado, folga=4e-4, voltas=8, teto=.004):
    """Empurra os pontos de `q` para nenhuma face passar para fora (lado = -1: o pano sob as peças) ou para dentro (1: a peça) da superfície
    `base` de onde foi reduzida. Sem isto a corda de uma face larga fura o que está a 2 ou 3 mm. Devolve o lugar antigo dos pontos."""
    antes, arv, nb = q.V.copy(), M.bvh(base.V, base.F), base.normais()
    w = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)], float) / 6
    G = q.solda()
    for _ in range(voltas):
        N, soma, conta = q.normais(), np.zeros((G.max() + 1, 3)), np.zeros(G.max() + 1)
        for i, f in enumerate(q.F):
            for b in w:
                p = b @ q.V[f]
                h = arv.find_nearest(M.Vector(p), .015)
                if h[2] is None or nb[h[2]] @ N[i] < .5:
                    continue
                s = lado * ((np.array(h[0]) - p) @ nb[h[2]]) - folga * .5
                if s > folga * .5:
                    k = b > .15
                    soma[G[f[k]]] += lado * s * nb[h[2]] * b[k][:, None]
                    conta[G[f[k]]] += b[k]
        d = soma / np.maximum(conta, 1e-9)[:, None]
        novo = q.V + d[G] - antes
        q.V = antes + novo * np.minimum(1, teto / np.maximum(np.linalg.norm(novo, axis=1), 1e-12))[:, None]
    return antes


def separar(c):
    """Forro (folha de dentro) das quatro peças que o têm: ilhas grandes que não são a maior."""
    forro = np.zeros(len(c.F), bool)
    for nome in L.FORRO:
        q = np.flatnonzero(c.g == L.NOMES.index(nome))
        il = c.faces(q).ilhas()
        n = np.bincount(il)
        forro[q] = (n[il] > 60) & (il != n.argmax())
    return forro


def fazer_corpo(a):
    g = M.Glb(L.CHEIA / "corpo.glb")
    m = g.malha()
    L.grupos_do_corpo(g, m)
    luz = next(i for i, x in enumerate(g.j["materials"]) if x["name"] == "espectral")
    solta = (m.mat == luz) & np.isin(m.g, [L.NOMES.index("livro"), L.NOMES.index("mao_d")])
    colados = {k: m.faces(solta & (m.g == k)) for k in np.unique(m.g[solta])}
    alta = m.faces(~solta)

    c = AC.corpo_com_nomes(LEVE)
    c.mat = c.N = c.U = None
    il = c.ilhas()                                                           # cada ilha é de uma peça só: vale a maioria
    for i in np.unique(il):
        c.g[il == i] = np.bincount(c.g[il == i]).argmax()
    forro = separar(c)
    vivo = c.areas() > 2e-9
    il = c.ilhas()
    vivo &= np.bincount(il, vivo)[il] > 2
    c, forro = c.faces(vivo), forro[vivo]
    pr = L.chave_poses(g)
    nt = L.guardado("nota_jogo", c, lambda: M.nota(c, pr))
    guarda, todas = g.matrizes("idle-loop", 0.0), L.poses(g) + L.novas("aprovadas")
    penas = alta.mat == next(i for i, x in enumerate(g.j["materials"]) if x["name"] == "osso__pena")
    pena_c = np.round(alta.V[alta.F[penas]].mean(1), 5)
    from scipy.spatial import cKDTree
    e_pena = cKDTree(pena_c).query(c.V[c.F].mean(1))[0] < 3e-5
    partes, dentro, novo_v, era_v = [], [], [], []
    for nome, n in CORPO.items():
        k = L.NOMES.index(nome)
        f = (c.g == k) & ~forro
        h, w, fixo = c.faces(f), np.clip(nt[f] * 4, .15, 1), []
        if nome == "rosario":
            i = h.ilhas()
            conta = np.bincount(i)[i] == 16
            fixo = [conta_simples(h.faces(i == x)) for x in np.unique(i[conta])]
            h, w = h.faces(~conta), w[~conta]
        if nome == "tinteiro":
            p = e_pena[f]
            fixo, h, w = [h.faces(p)], h.faces(~p), w[~p]
        i = h.ilhas()                                                        # o retalho de poucas faces fica como está
        mi = np.bincount(i)[i] < 14
        fixo += [h.faces(mi)] if mi.any() else []
        h, w, n = h.faces(~mi), w[~mi], n - mi.sum()
        for x in fixo:
            x.mat = x.N = x.U = None
        q = M.reduzir(h, n, pr, peso=w, minimo=6)
        q = M.somar([*fixo, q])
        if nome in RECOLHE:
            a_era = assentar(q, c.faces(f), -1)
            novo_v.append(q.V.copy())
            era_v.append(a_era)
        q.g[:] = k
        partes.append(q)
        dentro.append(np.zeros(len(q.F), bool))
        nf = 0
        if nome in L.FORRO:
            f_ = c.faces((c.g == k) & forro)
            z, torta = M.forrar(q, f_, guarda, todas)
            z.g[:] = k
            partes.append(z)
            dentro.append(np.ones(len(z.F), bool))
            nf = len(z.F)
        L.aviso(f"  {nome:12s} {(c.g == k).sum():5d} -> {len(q.F)} + forro {nf}")
    b, dentro = M.somar(partes), np.concatenate(dentro)
    nt = M.nota(b, pr)
    fora = M.coladas(b, nt - 9 * dentro, guarda)
    cega = dentro & (M.vistas(b, L.poses(g, .4) + L.novas("aprovadas"), so=dentro) == 0)
    fura = M.atravessa(b, dentro, todas)
    frente, costas = M.lados(b, todas, fura)
    fura &= costas > frente
    capuz = (b.g == L.NOMES.index("capuz")) & ~dentro
    baixo = np.isin(b.g, [L.NOMES.index(k) for k in L.SOB_A_MOZETA]) & ~fora
    baixo &= M.vistas(b, todas, so=baixo, incha=capuz) == 0
    L.aviso(f"  saem: {fora.sum()} coladas, {cega.sum()} de forro que nada vê, {fura.sum()} de forro que furariam, {baixo.sum()} de roupa sob a mozeta")
    fora |= cega | fura | baixo | (b.areas() < 2e-9)
    b, dentro, nt = b.faces(~fora), dentro[~fora], nt[~fora]
    b.dentro = dentro
    dens = np.array([L.CORPO[L.NOMES[k]][1] for k in b.g]) * np.where(dentro, .4, 1.0)
    dens *= np.where(np.isin(b.g, [L.NOMES.index("olhos"), L.NOMES.index("rosto")]), 1, np.clip(nt / .2, .3, 1))
    setor = L.folhas(b, dentro, g.ossos.index("Head"))
    h, t = alta.faces(penas), np.flatnonzero(b.g == L.NOMES.index("tinteiro"))
    lam = 100 + h.ilhas()                                                    # cada lâmina da pena é lida só nela mesma
    d, i = cKDTree(h.V[h.F].mean(1)).query(b.V[b.F[t]].mean(1))
    b.g[t[d < 3e-5]] = lam[i[d < 3e-5]]
    alta.g[penas] = lam
    casa, era, fabrica = cKDTree(np.concatenate(novo_v)), np.concatenate(era_v), X.normais_da_cheia

    def da_cheia(alta, b, nc, faces):                                        # a normal procura-se pelo lugar de antes de assentar
        d, i = casa.query(b.V)
        return fabrica(alta, M.Malha(np.where((d < 1e-6)[:, None], era[i], b.V), b.F, b.W).junto(b.g), nc, faces)
    X.normais_da_cheia = da_cheia
    return L.terminar(g, alta, b, dens, colados, a.saida / "corpo.glb", "corpo", 1024, setor=setor, lados={"orm": 512},
                      em_pose={L.NOMES.index(k): guarda for k in ("capuz", "manga")},
                      pano=np.isin(b.g, [L.NOMES.index(k) for k in L.PANO]) & ~dentro)


def fazer_pecas(a, nomes):
    fabrica = L.da_ilha

    def da_ilha(alta, b):
        r = fabrica(alta, b)
        if e != "arma":                                                       # só o que pousa no pano; o cajado engordaria
            assentar(b, alta, 1)
        return r
    L.da_ilha = da_ilha
    reduz, B = M.reduzir, M.Glb(L.CHEIA / "corpo.glb").matrizes("idle-loop", 0.0)

    def reduzir(h, n, poses, peso=None, **k):                                # a volta do cajado: a corda de uma face larga fecharia o vão
        z = h.posar(B[:h.W.shape[1]])[h.F].mean(1)[:, 2]
        return reduz(h, n, poses, peso=peso * np.where(z > z.max() - .27, 6, 1) if z.max() > 1.9 else peso, **k)
    M.reduzir = reduzir
    for nome in nomes:
        e, n = nome.split("_t")
        L.PECA[e] = PECA[nome], 512
        L.fazer_peca(types.SimpleNamespace(saida=a.saida), e, n)


# ==========================================================================
# Régua
# ==========================================================================
F_ = 540 / math.tan(math.radians(16))                                          # px: 1080 linhas, lente de 32 graus na vertical
ECRAS = {"jogo": dict(alto=42.0, longe=14.0, mira=(0, 0, .8), meia=210, k=2),
         "perto": dict(alto=2.0, longe=3.6, mira=(0, 0, 1.05), meia=560, k=1)}
KITS = {"t0": ("peito_t0", "bracos_t0", "pes_t0", "arma_t0"), "t1": tuple(f"{e}_t1" for e in L.ENCAIXES),
        "t1b": tuple(f"{e}_t1b" for e in L.ENCAIXES), "manto": tuple(f"{e}_manto_t1" for e in L.ENCAIXES[:5]) + ("arma_t0",),
        "cova": tuple(f"{e}_cova_t1" for e in L.ENCAIXES[:5]) + ("arma_gadanha_t1",)} | {
        f"t{n}": tuple(f"{e}_t{n}" for e in L.ENCAIXES) for n in (2, 3, 4, 5, 6)}


def eixos(az, alto):
    a, e = math.radians(az), math.radians(alto)
    d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    x = np.array([math.cos(a), math.sin(a), 0])
    return x, np.cross(d, x), d


def tela(P, F, az, alto, longe, mira, meia, k):
    """(face em cada pixel, -1 = fundo; distância). As faces têm dois lados, como no material."""
    x, y, d = eixos(az, alto)
    q = P - np.array(mira)
    z = longe - q @ d
    Q = np.stack([(q @ x * F_ / z + meia) * k, (-(q @ y) * F_ / z + meia) * k, z], 1)
    n = 2 * meia * k
    I, Z = np.full((n, n), -1), np.full((n, n), 1e9)
    T = Q[F]
    den = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])
    a = np.ceil(T[..., :2].min(1) - .5).astype(int).clip(0, n)
    b = np.floor(T[..., :2].max(1) - .5).astype(int).clip(-1, n - 1) + 1
    for i in np.nonzero((np.abs(den) > 1e-9) & (b > a).all(1))[0]:
        t = T[i]
        s = np.s_[a[i, 1]:b[i, 1], a[i, 0]:b[i, 0]]
        v, u = np.ogrid[s]
        U, V = u + .5 - t[0, 0], v + .5 - t[0, 1]
        w1 = (U * (t[2, 1] - t[0, 1]) - V * (t[2, 0] - t[0, 0])) / den[i]
        w2 = (V * (t[1, 0] - t[0, 0]) - U * (t[1, 1] - t[0, 1])) / den[i]
        zz = t[0, 2] + w1 * (t[1, 2] - t[0, 2]) + w2 * (t[2, 2] - t[0, 2])
        ok = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1) & (zz < Z[s])
        Z[s][ok] = zz[ok]
        I[s][ok] = i
    return I, Z


def ler(pasta, nome):
    p = pasta / f"{nome}.glb"
    m = AC.ler(p if p.exists() else LEVE / f"{nome}.glb")
    m.mat = m.N = m.U = None
    return m


def acoes():
    import manto
    return manto.Acoes(types.SimpleNamespace(g=M.Glb(L.CHEIA / "corpo.glb")), AQUI.parent / "acoes" / "venancio_acoes.glb").onde


def quadros(passo):
    ap = (AQUI.parent / "acoes" / "aprovadas.txt").read_text().split()
    do_corpo = [a["name"] for a in M.Glb(L.CHEIA / "corpo.glb").j["animations"]]
    onde = acoes()
    for n in do_corpo + ap:
        d = onde[n].duracao(n)
        for t in np.unique(np.r_[np.arange(0, d, passo), d]):
            yield n, float(t), onde[n].matrizes(n, t)


def desvio(A, B, k):
    from scipy.ndimage import distance_transform_edt as edt
    return max(edt(~B)[A].max(), edt(~A)[B].max()) / k


def medir_ossos(nomes):
    for n in nomes:
        a, b = M.Glb(LEVE / f"{n}.glb"), M.Glb(JOGO / f"{n}.glb")
        sk = lambda g: g.j["skins"][0]  # noqa: E731
        assert a.j["nodes"] == b.j["nodes"] and sk(a)["joints"] == sk(b)["joints"] and a.j["scenes"] == b.j["scenes"], n
        assert np.array_equal(a.acc(sk(a)["inverseBindMatrices"]), b.acc(sk(b)["inverseBindMatrices"])), n
        assert [m["name"] for m in a.j["materials"]] == [m["name"] for m in b.j["materials"]] and len(b.j["meshes"][0]["primitives"]) == 1, n
        d, an = 0.0, a.j.get("animations", [])
        assert [x["name"] for x in an] == [x["name"] for x in b.j.get("animations", [])]
        for x, y in zip(an, b.j.get("animations", [])):
            assert [c["target"] for c in x["channels"]] == [c["target"] for c in y["channels"]]
            for c, e in zip(x["channels"], y["channels"]):
                s, t = x["samplers"][c["sampler"]], y["samplers"][e["sampler"]]
                assert s.get("interpolation") == t.get("interpolation")
                d = max([d] + [float(np.abs(a.acc(s[k]) - b.acc(t[k])).max()) for k in ("input", "output")])
        t = [g.acc(g.j["meshes"][0]["primitives"][0]["indices"]).size // 3 for g in (a, b)]
        v = [g.j["accessors"][g.j["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]["count"] for g in (a, b)]
        kb = [(p / f"{n}.glb").stat().st_size // 1024 for p in (LEVE, JOGO)]
        print(f"{n}: triângulos {t[0]} -> {t[1]}, vértices {v[0]} -> {v[1]}, KB {kb[0]} -> {kb[1]}, {len(an)} ações com diferença {d}", flush=True)


def medir_jogo(passo=.35):
    """Contorno na câmera do jogo, todas as ações: corpo sozinho e com a arma e o peito, duas direções por quadro."""
    casos = {"corpo": ("corpo",), "kit t1 com o cajado": ("corpo", "arma_t0", "peito_t1")}
    r = {k: [] for k in casos}
    for i, (n, t, B) in enumerate(quadros(passo)):
        for nome, pecas in casos.items():
            for az in ((i * 67) % 360, (i * 67 + 180) % 360):
                I = []
                for p in (LEVE, JOGO):
                    m = PEGA(p, pecas)
                    I.append(tela(m.posar(B), m.F, az, **ECRAS["jogo"])[0] >= 0)
                r[nome].append((desvio(*I, 2), (I[0] ^ I[1]).sum() / I[0].sum(), n, round(t, 2), az))
    for nome, x in r.items():
        x.sort(reverse=True)
        print(f"{nome}: {len(x)} vistas; pior", [(f"{a:.1f} px", *z) for a, _, *z in x[:6]],
              f"; 95% até {np.percentile([y[0] for y in x], 95):.1f} px; área trocada {100 * np.mean([y[1] for y in x]):.1f}%", flush=True)


GUARDADAS = {}


def PEGA(pasta, pecas):
    if (pasta, pecas) not in GUARDADAS:
        ms = [ler(pasta, p) for p in pecas]
        for i, m in enumerate(ms):
            m.g = np.full(len(m.F), i)
            m.W = m.W[:, :91]
        GUARDADAS[pasta, pecas] = M.somar(ms)
    return GUARDADAS[pasta, pecas]


def medir_perto():
    """Buracos: onde a leve mostra pano e a nova mostra fundo, ou algo mais de 40 mm atrás. De 0 a 54 graus, a toda a volta."""
    from scipy.ndimage import binary_opening
    onde = acoes()
    v = dict(ECRAS["perto"], k=1)
    for n, t in (("idle-loop", 0.0), ("attack", .6), ("cast", .7), ("run-loop", .3), ("death", 3.2), ("ult_tenebrae", 1.0)):
        if n not in onde:
            continue
        B, pior = onde[n].matrizes(n, t)[:91], []
        for alto in (0, 18, 36, 54):
            for az in range(0, 360, 45):
                v["alto"] = alto
                (I, Z), (J, Y) = (tela((m := PEGA(p, ("corpo",))).posar(B), m.F, az, **v) for p in (LEVE, JOGO))
                fundo = binary_opening((I >= 0) & ((J < 0) | (Y > Z + .04)), np.ones((7, 7)))       # mais fino que isso é o contorno que andou
                pior.append((int(fundo.sum()), round(float(desvio(I >= 0, J >= 0, 1)), 1), alto, az))
        print(n, t, "buraco (px a ~1,7 mm) pior", sorted(pior, reverse=True)[:3], "contorno pior", max(p[1] for p in pior), "px", flush=True)


def medir_encaixe(passo=.6):
    """Corpo novo por baixo das peças leves: px do jogo em que passa a ver-se o corpo onde antes se via a peça, e ao contrário."""
    Q = list(quadros(passo))
    for kit, pecas in KITS.items():
        fura, some = [], []
        for i, (n, t, B) in enumerate(Q):
            if ("book" in n or "wand" in n or "light" in n) and i % 3:
                continue
            az = (i * 67) % 360
            r = []
            for p in (LEVE, JOGO):
                m = PEGA(p, ("corpo",) + pecas)
                I, Z = tela(m.posar(B[:91]), m.F, az, **ECRAS["jogo"])
                r.append((np.where(I >= 0, m.g[I], -1), Z))
            (a, za), (b, zb) = r
            perto = np.abs(za - zb) < .03
            fura.append((((a > 0) & (b == 0) & perto).sum() / 4, n, round(t, 2), az))
            some.append((((a == 0) & (b > 0) & perto).sum() / 4, n, round(t, 2), az))
        print(f"{kit}: corpo a mais por cima da peça, média {np.mean([x[0] for x in fura]):.1f} px (ao contrário {np.mean([x[0] for x in some]):.1f});"
              f" pior {sorted(fura, reverse=True)[:3]}", flush=True)


# ==========================================================================
# Folha de comparação
# ==========================================================================
def cena():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.30, .34, .40, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .9
    s.world = w
    for ang, forca, cor in (((48, 0, 35), 3.6, (1, .95, .87)), ((60, 0, -140), 1.2, (.75, .85, 1))):
        l = bpy.data.lights.new("sol", "SUN")
        l.energy, l.color, l.angle = forca, cor, .05
        o = bpy.data.objects.new("sol", l)
        o.rotation_euler = [math.radians(x) for x in ang]
        s.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=60)
    p = bpy.context.object
    x = bpy.data.materials.new("chao")
    x.use_nodes = True
    x.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.16, .15, .14, 1)
    x.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
    p.data.materials.append(x)
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(c)
    s.camera, s.render.engine = c, "CYCLES"
    s.render.threads_mode, s.render.threads = "FIXED", 3
    s.cycles.device, s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = "CPU", 40, False, 3
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "PNG"
    return s, c


def trazer(pasta, nome):
    """(objeto do .glb, malha para posar): a pose é posta ponto a ponto, com a normal."""
    import bpy
    p = pasta / f"{nome}.glb"
    p = p if p.exists() else LEVE / f"{nome}.glb"
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(p))
    novos = [o for o in bpy.data.objects if o not in antes]
    ob = next(o for o in novos if o.type == "MESH" and o.name.split(".")[0] == nome)
    ob.parent = None
    ob.modifiers.clear()
    ob.matrix_world.identity()
    for o in novos:
        if o != ob:
            bpy.data.objects.remove(o, do_unlink=True)
    m = AC.ler(p)
    assert len(ob.data.vertices) == len(m.V), nome
    ob.hide_render = True
    return ob, m


def posar(par, B):
    ob, m = par
    ob.data.vertices.foreach_set("co", m.posar(B).ravel())
    ob.data.normals_split_custom_set_from_vertices(unit(np.einsum("nab,nb->na", m.giro(B)[:, :3, :3], m.N)).tolist())
    ob.data.update()


def foto(s, c, arq, az, larg, alt, zoom, alto, longe, mira):
    import bpy
    from mathutils import Matrix
    from PIL import Image
    x, y, d = eixos(az, alto)
    W = np.eye(4)
    W[:3, :3], W[:3, 3] = np.stack([x, y, d], 1), np.array(mira) + d * longe
    c.matrix_world = Matrix(W)
    c.data.sensor_fit, c.data.angle = "VERTICAL" if alt > larg else "HORIZONTAL", 2 * math.atan(math.tan(math.radians(16)) * max(larg, alt) / 1080)
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage, s.render.filepath = larg * zoom, alt * zoom, 100, str(arq)
    bpy.ops.render.render(write_still=True)
    return Image.open(arq).convert("RGB")


def fazer_imagem(a):
    from PIL import Image, ImageDraw
    s, c = cena()
    kits = {"kit t1 com o cajado": KITS["t1"][:5] + ("arma_t0",), "Manto de Finados com o cajado": KITS["manto"]}
    nomes = sorted({p for k in kits.values() for p in k} | {"corpo"})
    pares = {(v, n): trazer(v, n) for v in (LEVE, JOGO) for n in nomes}
    onde, arq = acoes(), L.TRAB / "q.png"
    L.TRAB.mkdir(parents=True, exist_ok=True)

    def ver(v, pecas, acao, t, *r, **k):
        B = onde[acao].matrizes(acao, t)[:91]
        for (w, n), par in pares.items():
            par[0].hide_render = not (w == v and n in ("corpo",) + tuple(pecas))
            if not par[0].hide_render:
                par[1].W = par[1].W[:, :91]
                posar(par, B)
        return foto(s, c, arq, *r, **k)
    lado, cab = 230, 26
    larg = 2 * 6 * lado
    folha = Image.new("RGB", (larg, 1000 + 5 * (2 * lado + cab) + 2 * cab), (24, 24, 26))
    d = ImageDraw.Draw(folha)
    t1 = kits["kit t1 com o cajado"]
    for i, (az, v) in enumerate(((0, LEVE), (0, JOGO), (180, LEVE), (180, JOGO))):
        im = ver(v, t1, "idle-loop", 0.0, az, 680, 1000, 1, alto=2.0, longe=4.55, mira=(0, 0, 1.04))
        folha.paste(im, (i * 690, cab))
        d.text((i * 690 + 8, 6), f"{'frente' if az == 0 else 'costas'}, {'LEVE' if v == LEVE else 'JOGO'} (kit t1 com o cajado, camera a 1,2 m, 2 graus)", fill="white")
    y0 = 1000 + 2 * cab
    for j, (nome, acao, t, az) in enumerate((("parado", "idle-loop", 0.0, 20), ("costas", "idle-loop", 0.0, 200), ("andar", "walk-loop", .3, 60),
                                            ("ataque", "attack", .6, 330), ("morte", "death", 99.0, 40))):
        y = y0 + j * (2 * lado + cab)
        for i, (k, pecas) in enumerate(kits.items()):
            x = i * 6 * lado
            for q, v in enumerate((LEVE, JOGO)):
                tt = min(t, onde[acao].duracao(acao))
                um, dois = (ver(v, pecas, acao, tt, az, lado, lado, z, alto=42.0, longe=14.0, mira=(0, 0, 1.0) if nome != "morte" else (.15, -.35, .3)) for z in (1, 2))
                folha.paste(um, (x + q * lado, y + cab + lado // 2))
                folha.paste(dois, (x + 2 * lado + q * 2 * lado, y + cab))
            d.text((x + 8, y + 6), f"{nome}, {k}: tamanho real LEVE | JOGO, 2x LEVE | JOGO", fill="white")
    (AQUI / "provas").mkdir(exist_ok=True)
    folha.save(AQUI / "provas" / "jogo.jpg", quality=88)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("que", choices=("corpo", "pecas", "medir", "imagem"))
    ap.add_argument("quais", nargs="?", default="")
    ap.add_argument("--saida", type=pathlib.Path, default=JOGO)
    ap.add_argument("--trab", type=pathlib.Path, default=pathlib.Path(tempfile.gettempdir()) / "venancio_jogo")
    a_ = ap.parse_args()
    L.TRAB, JOGO = a_.trab, a_.saida
    if a_.que == "corpo":
        fazer_corpo(a_)
    elif a_.que == "pecas":
        fazer_pecas(a_, a_.quais.split(",") if a_.quais else list(PECA))
    elif a_.que == "medir":
        for k in a_.quais.split(",") if a_.quais else ("ossos", "jogo", "perto", "encaixe"):
            medir_ossos(sorted(p.stem for p in JOGO.glob("*.glb"))) if k == "ossos" else dict(jogo=medir_jogo, perto=medir_perto, encaixe=medir_encaixe)[k]()
    else:
        fazer_imagem(a_)
