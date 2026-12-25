"""
Versão leve do Venâncio Cardo e dos kits: kits/glb_leve/corpo.glb e kits/glb_leve/<encaixe>_t<nível>.glb.

  python3 kits/leve.py --corpo --nivel 0,1,2,3            tudo (lê só kits/glb/, a versão cheia aprovada, e não a altera)
  python3 kits/leve.py --nivel 2 --encaixes peito          uma peça
O forro do pano é medido nas 10 ações do corpo.glb e nas de acoes/venancio_acoes.glb que estão em acoes/aprovadas.txt
(--acoes burst,order escolhe outras; --acoes nenhuma deixa só as 10).
"""
from __future__ import annotations

import argparse
import hashlib
import os
import pickle
import pathlib
import sys
import tempfile
import time

AQUI = pathlib.Path(__file__).resolve().parent
for _p in (AQUI.parent, AQUI.parents[2] / "estudio", AQUI):
    sys.path.insert(0, str(_p))

import numpy as np  # noqa: E402

import leve_malha as M  # noqa: E402  (traz o bpy)
import leve_textura as X  # noqa: E402

CHEIA, LEVE = AQUI / "glb", AQUI / "glb_leve"
TRAB = pathlib.Path(tempfile.gettempdir()) / "venancio_leve"            # contas demoradas guardadas entre uma rodada e outra
ENCAIXES = ("cabeca", "peito", "bracos", "pernas", "pes", "arma")
NOMES = ["saia", "manga", "capuz", "escapulario", "tunica", "manga_dir", "meias", "corda", "cinto", "franja", "cranio",
         "tinteiro", "livro", "fita", "corrente", "rosario", "rosto", "olhos", "mao_e", "mao_d", "faixa", "pes"]


def aviso(*a):
    print("[leve]", *a, flush=True)


def grupos_do_corpo(g, m):
    """Peça de cada face do corpo, pelo material e pelo lugar da ilha (o .glb não guarda o nome da peça)."""
    mats = [x["name"] for x in g.j["materials"]]
    for k in np.unique(m.mat):
        f = np.flatnonzero(m.mat == k)
        il = m.faces(f).ilhas()
        for i in np.unique(il):
            q = f[il == i]
            P = m.V[m.F[q].ravel()]
            a, b = P.min(0), P.max(0)
            (x, y, z), n = (a + b) / 2, mats[k]
            pecas = {
                "osso__tunica": "saia" if a[2] < 0.5 else "manga",
                "habito__avesso": "saia" if a[2] < 0.5 else "manga",
                "osso__la": "capuz", "cinza_mortalha__avesso": "capuz",
                "tinta_preta": "cranio" if x < -0.25 else "escapulario" if a[2] < 0.5 else "capuz",
                "osso__escapulario": "escapulario",
                "habito": "meias" if a[2] < 0.5 else "manga_dir" if b[0] < 0 else "tunica",
                "cinza_mortalha__corda": "cranio" if x < -0.17 else "franja" if b[2] < 0.5 else "corda",
                "cinza_mortalha": "pes" if b[2] < 0.3 else "faixa",
                "osso__velho": "cranio",
                "osso": "franja" if b[2] < 0.5 else "rosario",
                "osso__correia": "cinto", "ferro__negro": "cinto",
                "cinza_mortalha__couro": "livro" if x > 0 else "tinteiro",
                "osso__pergaminho": "livro", "vermelho_rubrica": "fita",
                "tinta_preta__chifre": "tinteiro", "osso__pena": "tinteiro",
                "ferro": "tinteiro" if x < 0 else "corrente" if x < 0.265 and a[2] > 0.86 else "livro",
                "espectral": "livro" if x > 0.2 else "tinteiro" if z < 1 else "mao_d",
                "pele": "rosto" if a[2] > 1.42 else "pes" if b[2] < 0.3 else "mao_e",
                "olhos": "olhos", "cinza_mortalha__pelo": "rosto",
                "necrose": "mao_d", "tinta_preta__pele": "mao_e" if x > 0 else "mao_d"}
            m.g[q] = NOMES.index(pecas[n])


def poses(g, passo=0.2):
    """T-pose e as 10 ações, uma pose a cada `passo` segundos."""
    r = [g.matrizes()]
    for a in g.j["animations"]:
        d = g.duracao(a["name"])
        r += [g.matrizes(a["name"], t) for t in np.arange(0, d, passo)]
    return r


def novas(nomes, passo=0.1):
    """Poses das ações que ficam fora do corpo.glb (coladas nele só num arquivo de rascunho)."""
    if nomes == "aprovadas":
        nomes = (AQUI.parent / "acoes" / "aprovadas.txt").read_text().split()
    else:
        nomes = [] if nomes == "nenhuma" else nomes.split(",")
    if not nomes:
        return []
    from acoes_novas import anexar
    arq = TRAB / "corpo_com_acoes.glb"
    anexar(str(CHEIA / "corpo.glb"), str(AQUI.parent / "acoes" / "venancio_acoes.glb"), str(arq), nomes)
    g = M.Glb(arq)
    return [g.matrizes(n, t) for n in nomes for t in np.arange(0, g.duracao(n), passo)]


CHAVE = (("idle-loop", 0.0), ("walk-loop", 0.0), ("walk-loop", 0.6), ("run-loop", 0.1), ("run-loop", 0.43), ("attack", 0.33),
         ("cast", 0.7), ("summon", 1.3), ("death", 0.9), ("death", 3.2))


def chave_poses(g):
    """As poses que julgam a redução: descanso e os momentos em que o pano mais se mexe."""
    g = g if g.j.get("animations") else M.Glb(CHEIA / "corpo.glb")
    return [g.matrizes()] + [g.matrizes(a, t) for a, t in CHAVE]


def guardado(nome, m, conta):
    """Guarda em TRAB uma conta demorada sobre a malha `m`."""
    TRAB.mkdir(parents=True, exist_ok=True)
    arq = TRAB / f"{nome}_{hashlib.sha1(m.V.tobytes() + m.F.tobytes()).hexdigest()[:12]}.npy"
    if not arq.exists():
        np.save(arq, conta())
    return np.load(arq)


def faces_vistas(g, m, nome, outra=None, passo=0.4):
    """Faces que alguma câmera vê em alguma pose (guardado em TRAB)."""
    TRAB.mkdir(parents=True, exist_ok=True)
    corpo = g if g.j.get("animations") else M.Glb(CHEIA / "corpo.glb")
    chave = hashlib.sha1(m.V.tobytes() + m.F.tobytes() + repr((passo, 2)).encode()).hexdigest()[:12]
    arq = TRAB / f"vistas_{nome}_{chave}.npy"
    if arq.exists():
        return np.load(arq)
    v = M.vistas(m, poses(corpo, passo), outra=outra) >= 2
    np.save(arq, v)
    return v


# ==========================================================================
# Corpo e roupa
# ==========================================================================
# peça: (triângulos, texel relativo); sem contar as contas do terço (16 cada) nem a pena (124)
CORPO = {
    "saia": (1480, 0.95), "manga": (740, 0.95), "capuz": (1790, 1.15), "escapulario": (750, 1.3), "tunica": (420, 0.6),
    "manga_dir": (150, 0.8), "meias": (220, 0.4), "corda": (740, 1.0), "cinto": (820, 1.5), "franja": (330, 1.2),
    "cranio": (420, 1.4), "tinteiro": (280, 1.3), "livro": (610, 1.5), "fita": (30, 1.0), "corrente": (330, 1.0),
    "rosario": (170, 1.2), "rosto": (560, 1.2), "olhos": (80, 3.0), "mao_e": (720, 1.3), "mao_d": (840, 2.3),
    "faixa": (200, 1.0), "pes": (490, 0.8)}
# pano forrado (o forro soma ao número acima)
FORRO = ("saia", "manga", "capuz", "escapulario")
PANO = ("saia", "manga", "capuz", "escapulario", "tunica", "manga_dir", "meias")
SOB_A_MOZETA = ("escapulario", "tunica", "manga", "manga_dir")
AVESSO = ("habito__avesso", "cinza_mortalha__avesso", "tinta_preta")          # texel menor: é quase liso e fica na sombra


def fazer_corpo(a):
    g = M.Glb(CHEIA / "corpo.glb")
    m = g.malha()
    grupos_do_corpo(g, m)
    vis = M.crescer(m, faces_vistas(g, m, "corpo"))
    # a runa, as linhas das páginas e as veias são chapinhas acesas pousadas na peça: viram pintura
    luz = next(i for i, x in enumerate(g.j["materials"]) if x["name"] == "espectral")
    solta = (m.mat == luz) & np.isin(m.g, [NOMES.index("livro"), NOMES.index("mao_d")])
    colados = {k: m.faces(solta & (m.g == k)) for k in np.unique(m.g[solta])}
    alta = m.faces(~solta)
    vis = vis[~solta]
    vis = sem_retalhos(alta, vis)
    pr = chave_poses(g)
    nt = guardado("nota_corpo", alta, lambda: M.nota(alta, pr))
    guarda = g.matrizes("idle-loop", 0.0)
    forro = np.isin(alta.mat, [i for i, x in enumerate(g.j["materials"]) if x["name"] in AVESSO])
    pena = next(i for i, x in enumerate(g.j["materials"]) if x["name"] == "osso__pena")
    partes, dentro, todas = [], [], poses(g) + novas(a.acoes)
    for nome, (n, _) in CORPO.items():
        k = NOMES.index(nome)
        f = (alta.g == k) & vis & ~(forro & (nome in FORRO))
        h, w = alta.faces(f), np.clip(nt[f] * 4, 0.12, 1)
        c = None
        if nome == "rosario":
            c, resto = M.contas(h)
            h, w = h.faces(resto), w[resto]
        if nome == "tinteiro":                                               # a pena é uma lâmina: reduzida, um lado encostaria no outro
            resto = h.mat != pena
            c, h, w = M.Malha(h.V, h.F, h.W).faces(~resto), h.faces(resto), w[resto]
        q = M.reduzir(h, n, pr, peso=w)
        q = M.somar([c, q]) if c else q
        q.g[:] = k
        partes.append(q)
        dentro.append(np.zeros(len(q.F), bool))
        if nome in FORRO:
            f = (alta.g == k) & vis & forro
            q, torta = M.forrar(q, alta.faces(f), guarda, todas)
            partes.append(q)
            dentro.append(np.ones(len(q.F), bool))
        aviso(f"  {nome:12s} {(alta.g == k).sum():6d} -> vistas {((alta.g == k) & vis).sum():6d} -> {sum(len(x.F) for x in partes if x.g[0] == k)}",
              f"(forro {len(q.F)}, sem lado certo {torta})" if nome in FORRO else "")
    b = M.somar(partes)
    dentro = np.concatenate(dentro)
    nt = M.nota(b, pr)
    fora = M.coladas(b, nt - 9 * dentro, guarda)
    cega = dentro & (M.vistas(b, poses(g, 0.4) + novas(a.acoes), so=dentro) == 0)
    aviso(f"  {fora.sum()} faces coladas nas costas de outra; {cega.sum()} de forro que nenhuma câmera vê")
    fura = M.atravessa(b, dentro, todas)
    frente, costas = M.lados(b, todas, fura)
    fura &= costas > frente
    aviso(f"  {fura.sum()} de forro que furariam o pano mais do que aparecem por dentro")
    capuz = (b.g == NOMES.index("capuz")) & ~dentro
    baixo = np.isin(b.g, [NOMES.index(k) for k in SOB_A_MOZETA]) & ~fora
    baixo &= M.vistas(b, todas, so=baixo, incha=capuz) == 0
    aviso(f"  {baixo.sum()} de roupa que só apareceriam furando a mozeta: " +
          ", ".join(f"{NOMES[k]} {(baixo & (b.g == k)).sum()}" for k in np.unique(b.g[baixo])))
    fora |= cega | fura | baixo
    b, dentro, nt = b.faces(~fora), dentro[~fora], nt[~fora]
    b.dentro = dentro
    dens = np.array([CORPO[NOMES[k]][1] for k in b.g]) * np.where(dentro, 0.4, 1.0)
    dens *= np.where(np.isin(b.g, [NOMES.index("olhos"), NOMES.index("rosto")]), 1, np.clip(nt / 0.2, 0.3, 1))
    setor = folhas(b, dentro, g.ossos.index("Head"))
    q = alta.mat == pena                                                     # cada lâmina da pena é lida só nela mesma
    h, t = alta.faces(q), b.g == NOMES.index("tinteiro")
    h.g = 100 + h.ilhas()
    casa = {tuple(p): k for p, k in zip(np.round(h.V[h.F].mean(1), 6).tolist(), h.g)}
    b.g[t] = [casa.get(tuple(p), NOMES.index("tinteiro")) for p in np.round(b.V[b.F[t]].mean(1), 6).tolist()]
    alta.g[q] = h.g
    return terminar(g, alta, b, dens, colados, a.saida / "corpo.glb", "corpo", 1024, setor=setor, lados={"orm": 512},
                    em_pose={NOMES.index(k): guarda for k in ("capuz", "manga")},
                    pano=np.isin(b.g, [NOMES.index(k) for k in PANO]) & ~dentro)


def da_ilha(alta, b):
    """O `alta.g` da ilha de onde saiu cada face da leve (a redução só usa pontos da cheia)."""
    casa = {tuple(p): k for c in range(3) for p, k in zip(np.round(alta.V[alta.F[:, c]], 7).tolist(), alta.g)}
    return np.array([casa[tuple(p)] for p in np.round(b.V[b.F[:, 0]], 7).tolist()])


def folhas(b, dentro, cabeca):
    """Pano que se abre como folha no UV: a saia em 4 panos, a manga em 2, o escapulário e a mozeta em frente e costas, o capuz em
    dois lados; -1 = o resto. `cabeca`: índice do osso que separa o capuz da mozeta."""
    c = b.V[b.F].mean(1)
    r = np.full(len(b.F), -1)
    s = b.g == NOMES.index("saia")
    r[s] = np.floor((np.degrees(np.arctan2(c[s, 0], -c[s, 1])) + 180) / 90).astype(int) % 4
    s = b.g == NOMES.index("escapulario")
    r[s] = 10 + (c[s, 1] > 0)
    s = b.g == NOMES.index("manga")
    r[s] = 20 + (c[s, 1] > np.median(c[s, 1]))
    s = (b.g == NOMES.index("capuz")) & ~dentro
    alto = b.W[b.F][:, :, cabeca].mean(1) > 0.5
    r[s] = np.where(alto[s], 30 + (c[s, 0] > 0), 32 + (c[s, 1] > 0))
    return np.where(r >= 0, r + 100 * dentro, r)


def sem_retalhos(m, vis, menor=4e-4):
    """Tira os pedacinhos vistos que ficaram soltos no meio de uma área escondida (lixo do sorteio dos raios)."""
    vis, il, A = vis.copy(), m.ilhas(), m.areas()
    f = np.flatnonzero(vis)
    p = m.faces(vis).ilhas()
    area, inteira = np.bincount(p, A[f]), np.bincount(il, A)
    maior = np.zeros(p.max() + 1)
    maior[p] = inteira[il[f]]
    vis[f[(area[p] < menor) & (area[p] < 0.5 * maior[p])]] = False
    return vis


def terminar(g, alta, b, dens, colados, caminho, nome, px, setor=None, em_pose=None, engorda=None, pano=None, **kw):
    t = time.time()
    bp = M.Malha(b.V.copy(), b.F, b.W).junto(b.g)                          # o UV do capuz abre na guarda: na T-pose a aba está esticada
    for k, B in (em_pose or {}).items():
        v = np.unique(b.F[b.g == k])
        bp.V[v] = b.posar(B)[v]
    uv, il, uso = X.abrir_uv(bp, dens, px, setor=setor)
    nc = X.normais_em_pose(b, il, em_pose)
    if pano is not None:
        nc = X.normais_da_cheia(alta, b, nc, pano)
    aviso(f"  {len(b.F)} triângulos, {il.max() + 1} ilhas de UV, {uso:.0%} do atlas,",
          f"{1000 * np.sqrt(b.areas().sum() / uso) / px:.2f} mm por texel em média; {time.time() - t:.0f} s")
    if os.environ.get("LEVE_GUARDA"):                                    # para inspecionar
        pickle.dump((b, uv, il, dens, NOMES), open(TRAB / f"{nome}.pkl", "wb"))
        if os.environ["LEVE_GUARDA"] == "uv":
            return None
    mapas = X.assar(g, alta, b, uv, nc, px, colados, em_pose=em_pose, engorda=engorda)
    r = X.gravar(g, b, uv, nc, mapas, caminho, nome, **kw)
    aviso(nome, r, f"{time.time() - t:.0f} s")
    return r


# ==========================================================================
# Encaixes
# ==========================================================================
# triângulos e lado da textura; com o corpo, a soma de qualquer mistura fica abaixo de 30 000
PECA = {"peito": (4950, 512), "arma": (3950, 512), "cabeca": (1850, 512), "bracos": (1150, 512), "pernas": (1050, 512), "pes": (850, 256)}
# ilhas que a conta geral estragava, pelo número de triângulos na cheia: quanto cada uma guarda (o arco de prata da testa, o aro da coroa)
GUARDA = {"arma_t5": {60: 1.0}, "arma_t4": {512: 0.45}}


def miudezas(m, luz, maior=0.026, altura=0.0042):
    """Rebite, cravo e afins: ilhas pequenas e rasas pousadas noutra peça (dente, que faz contorno, fica em malha). Viram relevo pintado em vez de malha.
    A chapinha acesa (`luz`) fica: ela pode estar no fundo de uma fresta."""
    il = m.ilhas()
    n = il.max() + 1
    cola = np.zeros(len(m.F), bool)
    diag = np.array([np.linalg.norm(np.ptp(m.V[np.unique(m.F[il == i])], axis=0)) for i in range(n)])
    pequena = (diag < maior) & (np.bincount(il, luz, n) == 0)
    grande = ~np.isin(il, np.flatnonzero(diag < maior))
    if not grande.any():
        return cola
    arv = M.bvh(m.V, m.F[grande])
    for i in np.flatnonzero(pequena):
        v = m.V[np.unique(m.F[il == i])]
        if max((arv.find_nearest(M.Vector(p))[3] or 9) for p in v) < altura:
            cola |= il == i
    return cola


def letreiros(m, luz, menor=0.03, rente=0.0025):
    """Por face, quanto a ilha dela deve guardar dos triângulos: ilha quase só de luz e grande o bastante para se ver de cima
    (cristal, anel, faixa de letras; o olho não) guarda 2/3. Rente a outra peça guarda tudo, senão afunda nela; a tira de até 40
    triângulos e a fita fina que corre junto da faixa (debrum da correia), também."""
    il, A, r = m.ilhas(), m.areas(), np.zeros(len(m.F))
    parte = np.bincount(il, A * luz) / np.bincount(il, A)
    for i in np.flatnonzero(parte > 0.5):
        q = il == i
        v = m.V[np.unique(m.F[q])]
        if np.linalg.norm(np.ptp(v, axis=0)) > menor and not q.all():
            arv = M.bvh(m.V, m.F[~q])
            r[q] = 1.0 if q.sum() <= 40 or np.mean([(arv.find_nearest(M.Vector(p))[3] or 9) < rente for p in v]) > 0.6 else 0.67
    if (r == 1).any():
        arv = M.bvh(m.V, m.F[r == 1])
        for i in np.unique(il[r == 0]):
            q = il == i
            v = m.V[np.unique(m.F[q])]
            if q.sum() <= 100 and np.linalg.norm(np.ptp(v, axis=0)) > 0.1 and \
                    np.mean([(arv.find_nearest(M.Vector(p))[3] or 9) < 0.022 for p in v]) > 0.8:
                r[q] = 1.0
    return r


def fazer_peca(a, encaixe, nivel):
    nome = f"{encaixe}_t{nivel}"
    if not (CHEIA / f"{nome}.glb").exists():
        return None                                                      # no nível 0 não há peça na cabeça nem na perna
    g, gc = M.Glb(CHEIA / f"{nome}.glb"), M.Glb(CHEIA / "corpo.glb")
    m, corpo = g.malha(), gc.malha()
    assert g.ossos == gc.ossos
    vis = M.crescer(m, faces_vistas(g, m, nome, outra=corpo, passo=0.8))
    cola = miudezas(m, X.acesas(g, m))
    alta = m.faces(~cola)
    vis = sem_retalhos(alta, vis[~cola])
    pr = chave_poses(gc)
    nt = guardado(f"nota_{nome}", alta, lambda: M.nota(alta, pr[::2], outra=corpo))
    n, px = PECA[encaixe]
    luz = X.acesas(g, alta)
    guarda = letreiros(alta, luz)
    for quantos, x in GUARDA.get(nome, {}).items():
        i = alta.ilhas()
        guarda = np.where(np.bincount(i)[i] == quantos, x, guarda)
    tapa, il = M.tapadas(alta, (guarda == 1) & luz), alta.ilhas()
    vis &= ~tapa
    leva = np.isin(il, il[tapa]) & (guarda == 0)                             # a garra que leva a tira acesa guarda a curva, senão a cobre
    if (guarda[vis].sum() + 0.45 * (leva & vis).sum()) < 0.4 * n:              # sem tirar demais do resto da peça
        guarda[leva] = 0.45
    aviso(f"  guardadas para a luz: {(guarda == 1).sum()} inteiras, {((guarda > 0) & (guarda < 1)).sum()} em parte")
    b = M.reduzir(alta.faces(vis), n, pr[:4], guarda=guarda[vis], peso=np.clip(nt[vis] * 4, 0.12, 1) * np.where(luz[vis], 5, 1))
    nb = M.nota(b, pr[::2], outra=corpo)
    fora = M.coladas(b, nb)
    b, nb = b.faces(~fora), nb[~fora]
    aviso(f"{nome}: {len(m.F)}, miudezas {cola.sum()}, vistas {vis.sum()} -> {len(b.F)} ({fora.sum()} coladas nas costas)")
    dens = np.clip(nb / 0.2, 0.3, 1)
    f, _ = X._acertar(M.bvh(alta.V, alta.F), alta.normais(), b.V[b.F].mean(1), b.normais(), 0.012)
    dens = np.where(luz[f], 1.7, dens)
    # cada ilha é lida só na ilha dela: a pena fina não pega o escuro da pena vizinha
    alta.g = alta.ilhas()
    b.g = da_ilha(alta, b)
    A = m.areas()
    esp = [x.get("extensions", {}).get("KHR_materials_specular", {}).get("specularFactor", 1.0) for x in g.j["materials"]]
    return terminar(g, alta, b, dens, {k: m.faces(cola) for k in np.unique(b.g)} if cola.any() else None, a.saida / f"{nome}.glb", nome, px,
                    especular=round(float(np.average(np.array(esp)[m.mat], weights=A)), 2), q=(87, 82, 80, 86))


def principal():
    global TRAB
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpo", action="store_true")
    ap.add_argument("--nivel", default="", help="0,1,2,3")
    ap.add_argument("--encaixes", default=",".join(ENCAIXES))
    ap.add_argument("--acoes", default="aprovadas", help="ações de acoes/venancio_acoes.glb que o forro do corpo também respeita")
    ap.add_argument("--saida", type=pathlib.Path, default=LEVE)
    ap.add_argument("--trab", type=pathlib.Path, default=TRAB)
    a = ap.parse_args()
    TRAB = a.trab
    if a.corpo:
        fazer_corpo(a)
    for n in [int(x) for x in a.nivel.split(",") if x]:
        for e in a.encaixes.split(","):
            fazer_peca(a, e, n)


if __name__ == "__main__":
    principal()
