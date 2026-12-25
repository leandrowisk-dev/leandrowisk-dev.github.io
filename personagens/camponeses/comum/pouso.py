"""Quem morre pousa no chão: cabeça, ombros, cotovelos, mãos, joelhos e pés no fim da `death`, sem nada pairando.

MEDIR (do .glb entregue, qualquer personagem, da raiz do repositório):
    python3 personagens/camponeses/comum/pouso.py <slug> [<slug>...] [leve]
MEDIR (do TRAB, sem exportar):  pouso.alturas(modelo, M, quadro)

USAR na `death` (nada aqui muda `animacao.py`; `from comum import pouso` ou como a ficha importar o resto do `comum`):
    1. `pouso.cabeca(c, C, toca=63, corpo=CORPO, de=27, colar=30)` no lugar de `c.assentar(C, CORPO, 27, colar=30)`;
    2. depois de `M, rel = c.acao(...)`: `pouso.braco(c, M, "Right", de=58, toca=63)`, um por lado; mão no peito: `mao=("avental",)`;
    3. confira a linha de comando acima e olhe a 8°, 25° e 52°, com chão e sombra. `toca` da cabeça: 2 a 5 quadros depois das costas. Nada de chave que ainda ande depois do quique;
    4. joelho alto: afaste o tornozelo (`torL/R`) até a perna ficar a uns 99% do comprimento. Esticada demais, a panturrilha toca antes e levanta as costas;
       não gire o joelho muito para fora (`jdL/R`): a coxa leva a barra da roupa junto e abre buraco no quadril;
    4b. quem termina de lado ou de bruços: `pouso.deita(C, de, ate, FIM)` antes de `c.assentar(...)` leva os canais do corpo até uma pose final inteira, já achada apoiada;
       braços por `C.solto` (`articulado.py`), com `cot_em` para o cotovelo pousar;
    5. quem já calcula a mão no peito com `c.corpo(C)` faz isso depois de `pouso.cabeca`, porque o tronco muda.
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

P = "mixamorig:"
LADOS = {"Left": 1, "Right": -1}
DEDOS = tuple(f"Hand{d}{k}" for d in ("Index", "Middle", "Ring", "Pinky", "Thumb") for k in (1, 2, 3, 4))


def partes(V, W, ossos, cab):
    """{parte: índices} no descanso. V (n, 3), W (n, ossos), `cab` = cabeça de cada osso (m). Conta pele, roupa e o que se veste; pendurados `sec_*` ficam de fora."""
    col = lambda *ns: sum((W[:, ossos.index(P + n)] for n in ns if P + n in ossos), np.zeros(len(V)))  # noqa: E731
    perto = lambda o, r: np.linalg.norm(V - np.asarray(cab[P + o]), axis=1) < r  # noqa: E731
    sec = sum((W[:, i] for i, o in enumerate(ossos) if not o.startswith(P)), np.zeros(len(V)))
    r = {"cabeca": col("Head", "HeadTop_End") > .6, "costas": (col("Spine2", "Spine1") > .5) & (V[:, 1] > 0), "bacia": col("Hips") > .5}
    for l in LADOS:
        s = "E" if l == "Left" else "D"
        r["ombro_" + s] = (col(l + "Arm", l + "Shoulder", "Spine2") > .6) & perto(l + "Arm", .11) & (col(l + "Arm", l + "Shoulder") > .2)
        r["cotovelo_" + s] = (col(l + "Arm", l + "ForeArm") > .6) & perto(l + "ForeArm", .075)
        r["mao_" + s] = col(l + "Hand", *(l + d for d in DEDOS)) > .7
        r["joelho_" + s] = (col(l + "UpLeg", l + "Leg") > .6) & perto(l + "Leg", .10)
        r["pe_" + s] = col(l + "Foot", l + "ToeBase") > .6
    return {k: np.nonzero(v & (sec < .2))[0] for k, v in r.items()}


def alturas(m, M, quadro=-1):
    """{parte: altura do ponto mais baixo (mm)} no quadro (0..T-1; -1 = o último). `m`: `animacao.Modelo`; `M`: matrizes da ação."""
    M1 = {o: x[quadro][None] for o, x in M.items()}
    return {k: round(float(m.pele_lote(M1, i)[0, :, 2].min()) * 1000, 1) for k, i in partes(m.V, m.W, m.ossos, m.cab).items() if len(i)}


def do_glb(arq, acao="death"):
    """As mesmas alturas, medidas no .glb entregue: último quadro da ação."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(arq))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    a = next(x for x in bpy.data.actions if x.name.startswith(acao))
    ossos = [b.name for b in arm.data.bones]
    cab = {b.name: np.array(arm.matrix_world @ b.head_local) for b in arm.data.bones}
    obs = [o for o in bpy.data.objects if o.type == "MESH" and any(x.type == "ARMATURE" for x in o.modifiers)]
    V, W = [], []
    for o in obs:
        nomes = {g.index: ossos.index(g.name) for g in o.vertex_groups if g.name in ossos}
        w = np.zeros((len(o.data.vertices), len(ossos)))
        for v in o.data.vertices:
            for g in v.groups:
                if g.group in nomes:
                    w[v.index, nomes[g.group]] = g.weight
        V.append(np.array([o.matrix_world @ v.co for v in o.data.vertices])), W.append(w)
    p = partes(np.concatenate(V), np.concatenate(W), ossos, cab)
    arm.animation_data.action = a
    if getattr(a, "slots", None):
        arm.animation_data.action_slot = a.slots[0]
    bpy.context.scene.frame_set(int(round(a.frame_range[1])))
    dg, Z = bpy.context.evaluated_depsgraph_get(), []
    for o in obs:
        e = o.evaluated_get(dg)
        Z.append(np.array([(e.matrix_world @ v.co).z for v in e.data.vertices]))
    Z = np.concatenate(Z)
    return {k: round(float(Z[i].min()) * 1000, 1) for k, i in p.items() if len(i)}


# ==========================================================================
# Cabeça
# ==========================================================================
def _suave(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _corpo(c, C, nomes=None):
    """Tronco posado, com braços e panos indo com o osso-pai."""
    M = c.K.tronco(C)
    for n in c.m.ossos:
        if n not in M:
            M[n] = M[c.m.pai[n]]
    return M


LIMITE = dict(sp0=(-8, 30), sp1=(-10, 30), sp2=(-12, 30), pesc=(-32, 40), cabeca=(-26, 30))                     # graus no canal x: até onde a pessoa estica para trás
FOLEGO = dict(quadril_r=10., sp0=5., sp1=8., sp2=10., pesc=16., cabeca=16.)                                 # quanto cada parte cede antes de pesar: a dobra se espalha


def cabeca(c, C, toca, corpo, de, colar, cai=9, folga=.005, quique=.010, volta=5, limite=None):
    """A cabeça, com o que ela veste, desce até o chão no fim da `death` e fica: use NO LUGAR de `c.assentar(C, CORPO, de, colar=colar)`.
    `toca`: quadro em que ela encosta, 2 a 5 depois de as costas pousarem (a cabeça é a última). `cai`: quantos quadros antes ela começa a ceder.
    A dobra se divide entre bacia, coluna, pescoço e cabeça, dentro de `LIMITE`; o giro para o lado que você animou fica como está.
    `quique`: altura (m) do único quique, que dura `volta` quadros; depois ela para a `folga` (m) do chão.
    Chame antes de calcular mão que vai ao peito (o tronco muda) e confira com `pouso.alturas(c.m, M)` ou pela linha de comando.
    Só mexe nos canais `quadril`, `quadril_r`, `sp0..2`, `pesc` e `cabeca` de `C`. Devolve C."""
    from scipy.optimize import minimize
    lim, q = LIMITE | (limite or {}), np.arange(1, C.T + 1)
    ms = [(m, partes(m.V, m.W, m.ossos, m.cab)["cabeca"]) for m in (c.m, c.leve)]
    ms = [(m, i, np.setdiff1d(m.verts(*[p for p in corpo if p in m.peca]), i)) for m, i in ms]
    tron = [(m, t[(sum(m.W[t, m.ossos.index(P + n)] for n in ("Hips", "Spine", "Spine1", "Spine2")) > .9)]) for m, _, t in ms]
    hips, spine2 = ([(m, u) for m, t in tron for u in [t[m.W[t, m.ossos.index(P + o)] > .5]] if len(u)] for o in ("Hips", "Spine2"))     # saia que cobre a bacia toda: sem ponto dela, vale o das costas
    alto = lambda M: np.min([m.pele_lote(M, i)[..., 2].min(1) for m, i, _ in ms], 0)  # noqa: E731
    # 1. a pose final: quanto cada junta cede para nuca, costas e bacia ficarem no mesmo chão
    fim = type(C)(1, C.padrao)
    for k in C:
        fim[k] = C[k][-1:].copy()
    ks = list(FOLEGO)
    x0 = np.array([C[k][-1, 0] for k in ks])

    def pose(x):
        for k, v in zip(ks, x):
            fim[k][0, 0] = v
        M = _corpo(c, fim)
        z = np.min([m.pele_lote(M, t)[..., 2].min() for m, t in tron])
        b = np.min([m.pele_lote(M, u)[..., 2].min() for m, u in hips] or [z])
        o = np.min([m.pele_lote(M, u)[..., 2].min() for m, u in spine2] or [z])
        return alto(M)[0] - z, b - z, o - z

    def f(x):
        h, b, o = pose(x)
        e = ((h - folga) / .003) ** 2 + (b / .02) ** 2 + (o / .02) ** 2
        for k, v, v0 in zip(ks, x, x0):
            e += ((v - v0) / FOLEGO[k]) ** 2
            if k in lim:
                e += (max(lim[k][0] - v, 0, v - lim[k][1]) / .5) ** 2
        return e
    x = minimize(f, x0 - [0, 2, 3, 4, 12, 12], method="Powell", options=dict(maxiter=12, xtol=.05, ftol=1e-3)).x
    w = np.clip((q - (toca - cai)) / cai, 0, 1) ** 1.7                                    # cede cada vez mais depressa, como peso
    wb = _suave(toca - cai - 4, toca - 2, q)                                              # bacia e coluna baixa chegam antes
    for k, v, v0 in zip(ks, x, x0):
        C[k] = C[k] + ((v - v0) * (wb if k in ("quadril_r", "sp0", "sp1") else w))[:, None] * np.eye(C[k].shape[1])[0]
    # 2. o corpo assenta sem contar a cabeça, e ela fecha o que falta no pescoço
    cab = [p for p in corpo if p in c.m.peca and np.isin(c.m.verts(p), ms[0][1]).mean() > .5]
    c.assentar(C, [p for p in corpo if p not in cab], de, colar=colar)
    a = np.where(q < toca, np.nan, folga + quique * np.clip(1 - ((q - toca) / (volta / 2) - 1) ** 2, 0, 1))
    h, u = alto(_corpo(c, C)), np.clip((q - (toca - 4)) / 4, 0, 1)
    cai_ = np.where((q > toca - 4) & (q < toca), h[toca - 5] * (1 - u) ** 1.3 + folga, np.nan)              # do tombo das costas até encostar, sem parar no caminho
    a = np.where(np.isnan(a), cai_, a)
    for _ in range(6):
        h = alto(_corpo(c, C))
        pesc = np.linalg.norm(np.asarray(c.m.cab[P + "Neck"]) - np.asarray(c.m.V[ms[0][1]].mean(0))) + .06
        g = np.degrees(np.where(~np.isnan(a), h - np.nan_to_num(a), np.minimum(h - folga, 0) * (q >= de)) / pesc)
        if np.abs(g).max() < .1:
            break
        for k, p in (("pesc", .5), ("cabeca", .5)):
            C[k][:, 0] -= g * p
    print("   cabeça no chão: bacia, coluna, pescoço, cabeça (graus para trás):", np.round(x0 - x, 1), "altura no fim (mm): %.1f" % (alto(_corpo(c, C))[-1] * 1000))
    return C


GIROS = ("quadril_r", "sp0", "sp1", "sp2", "pesc", "cabeca", "ombL", "ombR", "rpeL", "rpeR")


def deita(C, de, ate, fim, cabeca=2, pernas=0, forca=1.6):
    """Leva os canais do corpo, do quadro `de` ao `ate`, até a pose `fim` {canal: valor} e fica nela: a queda animada vai morrendo e o corpo cede cada vez mais depressa,
    como peso (`forca`: expoente da entrada). Giros vão pelo caminho mais curto (quaternion), sem dar a volta nos graus. Pescoço e cabeça chegam `cabeca` quadros
    depois; as pernas, `pernas`. Use antes de `c.assentar(...)`, que cuida do chão no caminho. Devolve C."""
    from mathutils import Euler
    from . import animacao as A
    q = np.arange(1, C.T + 1)
    for k, v in fim.items():
        d = cabeca if k in ("pesc", "cabeca") else pernas if k[:-1] in ("tor", "rpe", "jd") else 0
        u = np.clip((q - de - d * .5) / (ate + d - de - d * .5), 0, 1)
        w = np.where(u < 1, u ** forca * (1 + forca * (1 - u) * .55), 1.)                 # acelera e encosta sem parar antes
        w = np.clip(w, 0, 1)
        v = np.array(v, float)
        if k not in GIROS:
            C[k] = C[k] * (1 - w[:, None]) + v * w[:, None]
            continue
        R = A.slerp(A.rot(C[k]), np.broadcast_to(A.rot(v[None]), (C.T, 3, 3)), w)
        g = C[k].copy()
        for t in np.nonzero(w > 0)[0]:
            g[t] = np.degrees(A.Matrix(R[t].tolist()).to_euler("XYZ", Euler(np.radians(g[t - 1] if t else g[0]), "XYZ")))
        C[k] = g
    return C


# ==========================================================================
# Braços
# ==========================================================================
def braco(c, M, lado, de, toca, mao="chao", cotovelo="chao", corpo=(), folga=.002, junto=.03, pesa=1.0, fica=1.0, giros=None):
    """O braço que ficou no ar pousa: use depois de `c.acao(...)`, um por lado ("Left"/"Right"). Muda só ombro, cotovelo e punho desse lado em `M`.
    `mao="chao"`: a mão vai ao chão; `mao=("avental", ...)`: a palma encosta nessas peças (a direita que aperta o peito, a barriga); `mao=None`: fica como está.
    `cotovelo="chao"`: o cotovelo desce até o chão se der; `None`: solto. `corpo`: peças que o braço não pode atravessar (padrão: as de `mao` e o tronco).
    `pesa`: quanto vale o cotovelo no chão; `fica`: quanto vale a mão não sair de onde foi animada (mão na barriga que escorrega para o lado: desça `pesa` a .7 ou .5 antes de subir `fica`).
    `giros`: os 7 graus já achados (a lista impressa em "giros"), para a pose aprovada não mudar quando a roupa muda.
    O ajuste entra do quadro `de` ao `toca` e fica até o fim; quem já está no lugar não se mexe. Confira com `pouso.alturas(c.m, M)` e de perto.
    Só vale com o corpo quieto depois de `toca`: ponha `toca` onde o tronco já parou. Devolve {medida: mm}."""
    from mathutils.bvhtree import BVHTree
    from scipy.optimize import minimize
    from . import animacao as A
    m, s, T = c.m, LADOS[lado], len(M[P + "Hips"])
    col = lambda *ns: sum(m.W[:, m.ossos.index(P + n)] for n in ns if P + n in m.ossos)  # noqa: E731
    filhos = [o for o in m.ossos if o.startswith(P + lado) and any(o == P + lado + n for n in ("Arm", "ForeArm", "Hand", *DEDOS))]
    peso = col(lado + "Arm", lado + "ForeArm", lado + "Hand", *(lado + d for d in DEDOS))
    sec = sum(m.W[:, i] for i, o in enumerate(m.ossos) if not o.startswith(P))
    br = np.nonzero((peso > .9) & (sec < .1))[0]
    pt = partes(m.V, m.W, m.ossos, m.cab)
    e = "E" if lado == "Left" else "D"
    i_c, i_m = pt["cotovelo_" + e], pt["mao_" + e]
    cot, pul, omb = (np.asarray(m.cab[P + lado + n]) for n in ("ForeArm", "Hand", "Arm"))
    palma = i_m[(m.V[i_m][:, 2] < pul[2] - .004) & (np.abs(m.V[i_m][:, 0] - pul[0]) < .17)]              # em T a palma olha para o chão
    peles = np.unique(np.r_[br[::max(1, len(br) // 260)], i_c, i_m])
    F = {o: M[o][-1] for o in m.ossos}
    alvo = None if mao in ("chao", None) else [t for p in mao if p in m.peca for t in m.tris(p)]
    fora = [t for p in (corpo or (*(() if alvo is None else mao), "camisa_corpo", "vestido_corpo", "tunica_corpo")) if p in m.peca for t in m.tris(p)]
    V1 = m.pele_lote({o: x[None] for o, x in F.items()}, np.arange(len(m.V)))[0]
    arv = [BVHTree.FromPolygons(V1.tolist(), [list(map(int, t)) for t in ts]) if ts else None for ts in (alvo, fora)]

    def dist(b, X):
        """Distância até a superfície; negativa só para quem está logo por baixo da face (até 6 cm): roupa é malha aberta."""
        o = np.empty(len(X))
        for k, y in enumerate(X.tolist()):
            h, n, _, d = b.find_nearest(y)
            lado_ = (np.array(y) - h) @ np.array(n)
            o[k] = -d if lado_ < -.7 * d and d < .06 else d
        return o
    livres = peles[np.linalg.norm(m.V[peles] - omb, axis=1) > .16]                                     # perto do ombro a manga sempre toca o tronco

    def gira(x, F0):
        """Ombro (3), cotovelo (1), antebraço (1) e punho (2), em graus, no mundo."""
        G = dict(F0)
        em = lambda R, p: A.em_volta(R[None], p)[0]  # noqa: E731
        ap = lambda o, p: F0[P + lado + o][:3, :3] @ p + F0[P + lado + o][:3, 3]  # noqa: E731
        S, E, W = ap("Arm", omb), ap("ForeArm", cot), ap("Hand", pul)
        r = np.asarray(x[:3], float)
        a = np.linalg.norm(r)
        R1 = em(A.eixo_ang((r / a if a > 1e-9 else np.array([1., 0, 0]))[None], np.array([a]))[0], S)
        u, v = A.nrm(E - S), A.nrm(W - E)
        h = np.cross(u, v)
        h = h / np.linalg.norm(h) if np.linalg.norm(h) > .05 else F0[P + lado + "ForeArm"][:3, 2] * s
        R2 = em(A.eixo_ang(h[None], np.array([x[3]]))[0], E)
        R3 = em(A.eixo_ang(v[None], np.array([x[4]]))[0], E)
        t1, t2 = A.nrm(np.cross(v, [0, 0, 1.]) + 1e-9), None
        t2 = np.cross(v, t1)
        R4 = em(A.eixo_ang(t1[None], np.array([x[5]]))[0] @ A.eixo_ang(t2[None], np.array([x[6]]))[0], W)
        for o in filhos:
            n = o[len(P + lado):]
            G[o] = R1 @ (F0[o] if n == "Arm" else R2 @ R3 @ F0[o] if n == "ForeArm" else R2 @ R3 @ R4 @ F0[o])
        return G

    def mede(G, idx):
        return m.pele_lote({o: x[None] for o, x in G.items()}, idx)[0]
    n_c, n_p, n_l = (np.searchsorted(peles, np.intersect1d(peles, i)) for i in (i_c, palma, livres))
    n_m = np.searchsorted(peles, i_m)
    onde = mede(F, i_m).mean(0)                                                # a mão no corpo não escorrega para longe de onde foi animada

    def partes_do_custo(x):
        X = mede(gira(x, F), peles)
        r = {"chao": max(.001 - X[:, 2].min(), 0), "cotovelo": max(X[n_c, 2].min() - folga, 0) if cotovelo == "chao" else 0.}
        if mao == "chao":
            r["mao"] = max(X[n_m, 2].min() - folga, 0)
            r["chata"] = max(np.percentile(X[n_m, 2], 30) - .03, 0)
        elif alvo is not None:
            d = np.sort(dist(arv[0], X[n_p]))
            r["mao"], r["chata"] = abs(d[:4].mean() - folga), max(np.percentile(d, 40) - junto * .5, 0)
            r["longe"] = max(np.linalg.norm((X[n_m].mean(0) - onde)[:2]) - .03, 0)
        if arv[1] is not None:
            r["entra"] = max(-np.sort(dist(arv[1], X[n_l]))[:6].mean() - .003, 0)
        return r

    def f(x):
        r = partes_do_custo(x)
        g = np.asarray(x) / [45, 45, 45, 40, 45, 25, 16]
        return (r["chao"] / .002) ** 2 + (r["cotovelo"] / .010) ** 2 * pesa + (r.get("mao", 0) / .003) ** 2 + (r.get("chata", 0) / .01) ** 2 + (r.get("entra", 0) / .003) ** 2 + fica * (r.get("longe", 0) / .02) ** 2 + .6 * (g @ g)
    melhor = None
    if giros is None and f(np.zeros(7)) > 1:                                                     # já pousado: não procura outro lugar
        for x0 in ([0] * 7, [0, 25 * s, 0, 0, 0, 0, 0], [0, 0, 20 * s, 15, 0, 0, 0], [30, 20 * s, 0, 10, 0, 0, 0], [30, 20 * s, 0, 0, 20, 10, 0], [30, 30 * s, 0, 15, -20, -10, 0]):
            r = minimize(f, np.array(x0, float), method="Powell", options=dict(maxiter=5, xtol=.2, ftol=2e-3))
            melhor = r if melhor is None or r.fun < melhor.fun else melhor
        melhor = minimize(f, melhor.x, method="Powell", options=dict(maxiter=10, xtol=.1, ftol=1e-3))
    x = np.asarray(giros, float) if giros is not None else np.zeros(7) if melhor is None else melhor.x
    w = _suave(de - 1, toca - 1, np.arange(T))
    N = {o: M[o].copy() for o in filhos}
    for t in np.nonzero(w > 0)[0]:
        F0 = {o: M[o][t] for o in m.ossos}
        k = float(w[t])
        G = gira(x * k, F0)
        z = mede(G, peles)[:, 2].min()
        if k < 1 and z < 0:                                                    # no caminho, o que entraria no chão sobe girando no ombro
            for g in np.arange(1, 40):
                S, H = F0[P + lado + "Arm"][:3, :3] @ omb + F0[P + lado + "Arm"][:3, 3], G[P + lado + "Hand"][:3, :3] @ pul + G[P + lado + "Hand"][:3, 3]
                ax = A.nrm(np.cross(H - S, [0, 0, 1.]))
                R = A.em_volta(A.eixo_ang(ax[None], np.array([float(g)])), S)[0]
                G2 = {**G, **{o: R @ G[o] for o in filhos}}
                if mede(G2, peles)[:, 2].min() >= 0:
                    G = G2
                    break
        for o in filhos:
            N[o][t] = G[o]
    M.update(N)
    r = {k: round(v * 1000, 1) for k, v in partes_do_custo(x).items()}
    print(f"   braço {lado} pousa: ombro {np.round(x[:3])}, cotovelo {x[3]:.0f}, antebraço {x[4]:.0f}, punho {np.round(x[5:])} graus; giros {np.round(x, 2).tolist()}; falta (mm) {r}")
    return r


if __name__ == "__main__":
    nomes = [x for x in sys.argv[1:] if x != "leve"]
    raiz = pathlib.Path(__file__).resolve().parents[2]
    for s_ in nomes:
        r_ = do_glb(raiz / s_ / f"{s_}{'_leve' if 'leve' in sys.argv else ''}.glb")
        print(f"POUSO {s_}{' leve' if 'leve' in sys.argv else ''} (mm, ponto mais baixo no último quadro da death): " + "  ".join(f"{k} {v:.0f}" for k, v in r_.items()))
