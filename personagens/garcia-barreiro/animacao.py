"""Animações do Garcia (setor Animador): sete ações a 30 fps, iguais nas duas versões. Código comum em ../camponeses/comum/animacao.py.

    python3 personagens/garcia-barreiro/animacao.py base TRAB                  # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py bracos TRAB [ação ...]                                     # ombro, cotovelo e punho dentro do alcance humano
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py saltos TRAB [ação ...]                                     # quanto cada junta, o chuço e a barra andam por quadro
    ... animacao.py contorno TRAB [ação ...]                                   # quanto muda o contorno a 42 graus, na leve
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações e a UV do fundilho certa (acerto_uv.py)
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final: de lado e a 42 graus (_alto)
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão

O chuço é a "arma" da biblioteca comum: +Z do pé da haste para o ferro, e as pegas (`pegaR`, `pegaL`) em mm a partir do pé. A barra do gibão
(`sec_barra_*`) só roda na anca: a frente vai com a coxa que avança, as costas com a que recua, e cai com peso quando ela volta (`barra`).
"""
import math
import os
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import acerto_uv  # noqa: E402
import modelo as X  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import animacao as A, articulado as AR, pouso  # noqa: E402
from comum.animacao import P, Canais, onda, passada, quat, suave, tr, vez  # noqa: E402

PROVADAS = ("parada", "passo", "corrida", "recua", "estocada", "dano", "alerta", "sentado", "deitado")


def pega(s):
    """Ponto do eixo da haste a s mm do pé, no referencial do chuço (m)."""
    s = np.atleast_1d(s).astype(float)
    return np.c_[np.zeros((len(s), 2)), (s - PR.ORIGEM_S) / 1000]


def base_extra(c):
    """O chuço na T-pose, as poses provadas pelo Modelador e as pernas inteiras (no modelo, a coxa tapada não existe)."""
    d = {"arma0": np.array(c.arma0)}
    for k in PROVADAS:
        ps, _ = PZ.POSES[k](c)
        d |= {f"P_{k}|{o}": ps.delta(o) for o in ps.n}
    a = X.prova(c)[0]
    return d | {"pernas_V": a.V, "pernas_F": a.tris()[0], "pernas_W": a.W, "pernas_ossos": np.array(c.ossos)}


def dedos(d, polegar=(0, 0, 0)):
    """Postura solta da mão: três dobras por dedo e o polegar."""
    return [float(x) for n in A.Corpo.NOMES for x in d[n]] + [float(x) for x in polegar]


def palma(ded, polegar, lado="Left"):
    """(dedos, normal da palma) a partir das direções dos dedos e do polegar, como em `pose.palma_em`."""
    f, t = A.nrm(np.asarray(ded, float)), np.asarray(polegar, float)
    t = A.nrm(t - f * (t * f).sum(-1, keepdims=True))
    return f, np.cross(f, t) * A.LADOS[lado]


PUNHO = dedos(PZ.PUNHO, (0, 30, -20))
SOLTA = dedos(PZ.SOLTA, (6, -8, 0))
ABERTA = dedos({"Index": (4, 12, 6), "Middle": (6, 14, 8), "Ring": (10, 18, 10), "Pinky": (14, 22, 12)}, (0, -10, 6))
MOLE = dedos({"Index": (9, 16, 9), "Middle": (11, 18, 10), "Ring": (13, 20, 11), "Pinky": (14, 22, 12)}, (2, -4, 6))
PALMA0, D0 = np.array(PZ.PARADA[0]) / 1000, A.nrm(np.array(PZ.PARADA[1], float))
PE_HASTE = PALMA0 - D0 * PR.ORIGEM_S / 1000
MEIO = .240
PARADO = dict(quadril=(0, 0, -.016), sp0=(1.05, 0, 0), sp1=(1.05, 0, 0), sp2=(.9, 0, 0), pesc=(1.05, 0, 0), cabeca=(2.25, 0, 0), peL=(MEIO, -.020), peR=(-MEIO, -.020), girL=14, girR=14,
              pegaR=1060, pegaL=1180, livreL=1, mao_pesoL=1, mao_deL=PUNHO, segue=0)
VEL = {"walk-loop": 1.12, "run-loop": 2.40}
BARRA = {"sec_barra_FE": "Left", "sec_barra_FD": "Right", "sec_barra_TE": "Left", "sec_barra_TD": "Right"}
PERNAS = ["calca_E", "calca_D", "sapato_E", "sapato_D"]
LIVRE = {}
RASCUNHO = "SEM_PANO" in os.environ
TETO_ABRE = 16.                                                                 # graus a mais do que a coxa dá, quando a perna passaria pela barra


# ==========================================================================
# Chuço e mãos
# ==========================================================================
def curto(a, b):
    """Giro mais curto de a para b (3, 3)."""
    a, b = A.nrm(np.asarray(a, float)), A.nrm(np.asarray(b, float))
    v = np.cross(a, b)
    n = np.linalg.norm(v)
    return np.eye(3) if n < 1e-9 else A.eixo_ang((v / n)[None], np.array([math.degrees(math.atan2(n, a @ b))]))[0]


def cravado(d, pe=PE_HASTE, s=1060.):
    """(palma, direção) com o pé da haste em `pe`."""
    d = A.nrm(np.asarray(d, float))
    return tuple(np.asarray(pe, float) + d * s / 1000), tuple(d)


def chuco(C, *ks):
    """(quadro, palma direita no mundo (m), do pé para o ferro). None = parado. Escreva `pegaR` antes: a mão corre na haste por ela."""
    pq, pp = C.padrao["arma_q"], C.padrao["arma_p"]
    R0 = A.de_quat(pq)
    qs, ps, ant = [], [], pq
    for k in ks:
        q = pq if k[1] is None else quat((curto(R0[:, 2], k[2]) @ R0)[None])[0]
        ant = q = -q if q @ ant < 0 else q
        qs.append((k[0], q)), ps.append((k[0], R0 @ pega(1060)[0] + pp if k[1] is None else np.array(k[1], float)))
    C.chaves("arma_q", *qs), C.chaves("arma_p", *ps)
    C["arma_q"] = A.nrm(C["arma_q"])
    C["arma_p"] = C["arma_p"] - vez(A.de_quat(C["arma_q"]), pega(C["pegaR"][:, 0]))


def livre(C, k, *ks):
    """1 = mão fora da haste, na postura de `mao_de`. Chaves (quadro, valor)."""
    C["livre" + k] = C.curva(*ks)[:, None]
    C["mao_peso" + k] = C["livre" + k].copy()


def solta(C, k, *ks):
    C["solta" + k] = C.curva(*ks)[:, None]


def mao(C, k, *ks):
    """Mão livre: (quadro, palma (m), direção dos dedos, direção do polegar). None = parado."""
    l = {"L": "Left", "R": "Right"}[k]
    C.chaves("mao" + k, *[(q[0], None if q[1] is None else q[1]) for q in ks])
    d = [(q[0], (C.padrao["ded" + k], C.padrao["pal" + k]) if q[1] is None else palma(q[2], q[3], l)) for q in ks]
    C.chaves("ded" + k, *[(a, tuple(b[0])) for a, b in d]), C.chaves("pal" + k, *[(a, tuple(b[1])) for a, b in d])


def com_o_peito(c, C, w):
    """A mão esquerda, escrita como se o tronco estivesse parado, vai com o peito (`w` (T,): quanto)."""
    M, _, _ = c.corpo(C)
    D = M[P + "Spine2"] @ np.linalg.inv(c.K.peito0)
    C["maoL"] = C["maoL"] * (1 - w[:, None]) + (vez(D[:, :3, :3], C["maoL"]) + D[:, :3, 3]) * w[:, None]
    for n in ("dedL", "palL"):
        C[n] = A.nrm(C[n] * (1 - w[:, None]) + vez(D[:, :3, :3], C[n]) * w[:, None])


def chega(c, C, ate=.996):
    """O pé no chão manda: onde falta perna, a bacia desce."""
    for _ in range(5):
        r = c.corpo(C)[2]
        f = np.maximum(r["Left"]["perna"], r["Right"]["perna"]) - ate
        if f.max() < 1e-4:
            break
        C["quadril"][:, 2] -= A.envelope(np.maximum(f, 0) * 1.0, 1, 1.0, bool(C.ciclos))
    print("   perna: falta %.1f / %.1f; joelhos até %.0f / %.0f; bacia %.0f a %.0f" % (r["Left"]["falta_pe"].max(), r["Right"]["falta_pe"].max(), r["Left"]["joelho"].max(), r["Right"]["joelho"].max(), C["quadril"][:, 2].min() * 1000, C["quadril"][:, 2].max() * 1000))


# ==========================================================================
# Barra do gibão: quatro folhas que rodam na anca
# ==========================================================================
def _vetor(R):
    """Vetor de rotação (T, 3), em graus."""
    v = np.stack([R[:, 2, 1] - R[:, 1, 2], R[:, 0, 2] - R[:, 2, 0], R[:, 1, 0] - R[:, 0, 1]], -1)
    n = np.linalg.norm(v, axis=1)
    return np.degrees(np.arctan2(n, np.trace(R, axis1=1, axis2=2) - 1))[:, None] * v / np.maximum(n, 1e-9)[:, None]


def _gira(v):
    a = np.linalg.norm(v, axis=-1)
    return A.eixo_ang(np.where(a[..., None] > 1e-9, v, [1., 0, 0]), a)


def _painel(o):
    return A.Painel(o, PZ.EIXOS[o], teto=130, w=10.5, z=.55, lado=2.5)


def com_a_coxa(c, M, k=None):
    """(T, 3) por folha: a rotação que a coxa lhe dá, vista da bacia, em graus. `k`: {osso: (T,) quanto acompanha}; sem ele, a regra do Modelador (6° a 20°)."""
    H, out = M[P + "Hips"][:, :3, :3], {}
    for o, l in BARRA.items():
        R = tr(H) @ M[P + l + "UpLeg"][:, :3, :3]
        d = vez(R, np.array([0, 0, -1.]))
        g = np.degrees(np.arctan2(-d[:, 1], -d[:, 2]))
        g = (g + 180) % 360 - 180
        w = suave(6, 20, g) if "_F" in o else suave(-6, -20, g)
        w = w if k is None or o not in k else np.where(np.isnan(k[o]), w, k[o])
        out[o] = _vetor(R) * w[:, None]
    return out


def _pernas(c):
    if not hasattr(c, "pernas"):
        z = c.base
        W = np.zeros((len(z["pernas_V"]), len(c.m.ossos)))
        for i, o in enumerate(z["pernas_ossos"]):
            W[:, c.m.ossos.index(str(o))] = z["pernas_W"][:, i]
        k = np.unique(z["pernas_F"])
        mp = np.zeros(len(W), int)
        mp[k] = np.arange(len(k))
        c.pernas = (z["pernas_V"][k], W[k], mp[z["pernas_F"]].tolist())
        c.panos_barra = []
        for m in (c.m, c.leve):                                                  # pontos do gibão que as folhas movem, nas duas versões
            f = m.tris("gibao_corpo")
            V, W, _ = m.densa(f, 1 if m is c.m else 3)
            io = [m.ossos.index(o) for o in BARRA]
            u = np.unique(np.round(V, 4), axis=0, return_index=True)[1]
            u = u[W[u][:, io].sum(1) > .15]
            r0 = A.nrm(np.c_[V[u][:, :2] - (0, PZ.GB.CY), np.zeros(len(u))])
            c.panos_barra.append((m, V[u], W[u], io, r0, np.stack([r0 @ _painel(o).fora for o in BARRA], 1)))
    return c.pernas


def _abre(c, M, base, th, folga=.010, alav=.10, so=None):
    """Menor abertura a mais (T, 4) que deixa as pernas por dentro da barra: de cada ponto do pano, um raio de fora para dentro."""
    from mathutils.bvhtree import BVHTree
    PV, PW, PF = _pernas(c)
    T, os_ = len(th), list(BARRA)
    eixo = [_painel(o).eixo for o in os_]
    Y, th, sobra = c.m.pele_lote(M, V=PV, W=PW), th.copy(), np.zeros(T)
    H = M[P + "Hips"]
    fixo = [m.pele_lote({**M, **{o: np.zeros((T, 4, 4)) for o in os_}}, V=V, W=W) for m, V, W, *_ in c.panos_barra]
    for t in range(T) if so is None else so:
        arv = BVHTree.FromPolygons(Y[t].tolist(), PF)

        def mede(g):
            falta, pior = np.zeros(4), 0.
            for (m, V, W, io, r0, al), F in zip(c.panos_barra, fixo):
                X_, piv = F[t].copy(), []
                for j, o in enumerate(os_):
                    p = c.m.cab[o]
                    Mo = H[t] @ A.em_volta((_gira(np.array(eixo[j]) * g[j]) @ base[o][t])[None], p)[0]
                    X_ += W[:, io[j], None] * (V @ Mo[:3, :3].T + Mo[:3, 3])
                    piv.append(Mo[:3, :3] @ p + Mo[:3, 3])
                e = r0 @ H[t][:3, :3].T
                br = np.linalg.norm(X_[:, None] - np.array(piv)[None], axis=2)
                for i, (a, b) in enumerate(zip((X_ + e * .22).tolist(), (-e).tolist())):
                    h = arv.ray_cast(a, b, .22 + folga)
                    if h[0] is None:
                        continue
                    f = .22 - h[3] + folga
                    ok = (W[i, io] > .10) & (al[i] > .35) & (br[i] > alav)
                    if ok.any():
                        falta = np.where(ok, np.maximum(falta, f / np.maximum(al[i], .6) / br[i] * np.minimum(1, W[i, io] * 1.3)), falta)
                        pior = max(pior, f)
            return falta, pior
        for _ in range(14):
            falta, pior = mede(th[t])
            passo = np.minimum(np.degrees(falta) * .7, 9)
            passo = np.minimum(passo, np.full(4, TETO_ABRE) - th[t])
            if passo.max() < .15:
                break
            th[t] += np.maximum(passo, 0)
        sobra[t] = pior - folga
    return th, sobra * 1000


def barra(c, M, ciclo=False, fica=False, k=None, vento=None, entra=3, sai=6):
    """Escreve os `sec_barra_*`. A coxa empurra (chão do ângulo); o que passa dela é um pêndulo com peso: a folha sobe com a coxa e cai depois dela.
    `k`: ver `com_a_coxa`. `fica`: a ação não volta ao parado."""
    T, H = len(M[P + "Hips"]), M[P + "Hips"]
    q, os_ = np.arange(T), list(BARRA)
    tgt = com_a_coxa(c, M, k)
    base = {o: _gira(tgt[o]) for o in os_}
    th, fi = np.zeros((T, 4)), np.zeros((T, 4))
    idle = getattr(c, "barra_idle", None)
    for j, o in enumerate(os_):
        p = _painel(o)
        piso = np.maximum(tgt[o] @ p.eixo, 0)
        ini = None
        if idle and not ciclo:
            a = idle[o]
            ini = (a[0], 0., (a[1] - a[0]) * A.FPS, 0.)
        a, f = A.pendulo(c.m, M, p, piso, ciclo, vento, ini=ini)
        th[:, j], fi[:, j] = np.maximum(a, piso) - piso, f
        if ciclo:
            th[:, j], fi[:, j] = A.gauss(th[:, j], .6, True), A.gauss(fi[:, j], .6, True)
    ex = th * .6                                                                 # o pano é grosso: só parte do balanço passa além da coxa
    d = np.zeros((T, 4))
    if not RASCUNHO:
        d, sobra = _abre(c, M, base, ex)
        d = np.stack([A.envelope(np.maximum(d[:, j] - ex[:, j], 0), 1, 1.0, ciclo) for j in range(4)], 1)
        c.sobra_barra = sobra
    ex = ex + d
    if ciclo and idle is None:
        c.barra_idle = idle = {o: ex[:, j] + np.maximum(tgt[o] @ _painel(o).eixo, 0) for j, o in enumerate(os_)}
        c.ex_idle = ex.copy(), fi.copy()
    elif not ciclo:
        E, F = c.ex_idle
        n = len(E) - 1
        w = 1 - suave(0, entra, q)[:, None]
        ex, fi = ex * (1 - w) + E[q % n] * w, fi * (1 - w) + F[q % n] * w
        if not fica:
            w = suave(T - 1 - sai, T - 1, q)[:, None]
            ex, fi = ex * (1 - w) + E[(q - (T - 1)) % n] * w, fi * (1 - w) + F[(q - (T - 1)) % n] * w
    for j, o in enumerate(os_):
        p = _painel(o)
        R = H[:, :3, :3] @ A.eixo_ang(p.fora, fi[:, j]) @ A.eixo_ang(p.eixo, ex[:, j]) @ base[o]
        x = A.apl(H, c.m.cab[o])[:, 0]
        M[o] = A.afim(R, x - vez(R, np.broadcast_to(c.m.cab[o], (T, 3))))
    print("   barra: abre além da coxa até", ex.max(0).round(1).tolist(), "; perna por fora até %.1f mm no %d" % (c.sobra_barra.max(), c.sobra_barra.argmax() + 1) if not RASCUNHO else "")


def barra_cai(c, M, de, solta_, regra, iters=12, peso=.35, goma=150., puxa=None, folga=.007, parado=None):
    """Na queda não há "à frente" nem "atrás": de `de` (quadro) em diante cada folha senta-se com a coxa; de `solta_` em diante roda na anca com o próprio peso, quadro a quadro a partir do anterior, até encostar nas pernas ou no chão, sem esticar o pano.
    `regra`: {osso: rotação (T, 3, 3) vista da bacia} do Modelador; `puxa`: {osso: (T,)}, com que força a folha a segue; `goma`: quanto o pano grosso resiste a mudar de um quadro para o outro. `parado`: quadros (a, b) em que tudo assenta de vez."""
    from mathutils.bvhtree import BVHTree
    os_, T, br, n = list(BARRA), len(M[P + "Hips"]), .25, 12
    H, (PV, PW, PF) = M[P + "Hips"], _pernas(c)
    cab = np.array([c.m.cab[o] for o in os_])
    R = {o: tr(H[:, :3, :3]) @ M[o][:, :3, :3] for o in os_}                     # vistas da bacia
    antes = {o: x.copy() for o, x in R.items()}
    dados = []
    for m in (c.m, c.leve):
        io, ft = [m.ossos.index(o) for o in os_], m.tris("gibao_corpo")
        ft = ft[(m.W[ft][:, :, io].sum(2) > .02).any(1)]
        v = np.unique(ft)
        mp = np.zeros(len(m.V), int)
        mp[v] = np.arange(len(v))
        ar = mp[np.unique(np.sort(np.concatenate([ft[:, [0, 1]], ft[:, [1, 2]], ft[:, [2, 0]]]), 1), axis=0)]
        dv, dw, _ = m.densa(ft, 1 if m is c.m else 3)
        k = np.unique(np.round(dv, 4), axis=0, return_index=True)[1]
        k = k[dw[k][:, io].sum(1) > .25]
        V, W = np.concatenate([m.V[v], dv[k]]), np.concatenate([m.W[v], dw[k]])
        dados.append((m, V, W, W[:, io], ar, np.linalg.norm(V[ar[:, 0]] - V[ar[:, 1]], axis=1), len(v), m.pele_lote({**M, **{o: np.zeros((T, 4, 4)) for o in os_}}, V=V, W=W)))
    Y = c.m.pele_lote(M, V=PV, W=PW)
    pior, est = np.zeros(T), np.zeros(T)
    regra, desce = {o: x.copy() for o, x in regra.items()}, np.zeros((T, 4))
    g_ = np.arange(0, 46, 3.)
    for t in range(de - 1, T):                                                   # pousada: do que a coxa lhe dá, a folha da frente desce na dobradiça até tocar na perna
        arv = BVHTree.FromPolygons(Y[t].tolist(), PF)
        for j, o in enumerate(os_[:2]):
            m, V, W, w, *_, fixo = dados[1]
            i = np.nonzero(w[:, j] > .6)[0]
            f = []
            for g in g_:
                X_ = fixo[t][i] + sum(w[i, a, None] * ((V[i] - cab[a]) @ (H[t][:3, :3] @ (A.eixo_ang(np.array([1., 0, 0]), np.array([g]))[0] if a == j else np.eye(3)) @ regra[os_[a]][t]).T + cab[a] @ H[t][:3, :3].T + H[t][:3, 3]) for a in range(4))
                k = 0
                for y in X_:
                    h = arv.find_nearest(y.tolist(), .10)
                    if h[0] is not None:
                        s = (y - np.array(h[0])) @ np.array(h[1])
                        k += s < folga and abs(s) > .6 * h[3]
                f.append(k / len(i))
            f = np.array(f)
            desce[t, j] = g_[np.nonzero(f <= f[0] + .04)[0].max()] if (f <= f[0] + .04).all() else g_[np.argmax(f > f[0] + .04) - 1]
    print("   folhas da frente descem até à coxa (graus):", desce[:, :2].astype(int).T.tolist())
    for j, o in enumerate(os_[:2]):
        regra[o] = A.eixo_ang(np.array([1., 0, 0]), A.gauss(desce[:, j], 1.5) * suave(14, 21, np.arange(T))) @ regra[o]
    for j, o in enumerate(os_):                                                  # sentado: a regra, com o pano a chegar um nada depois
        x = A.quat(regra[o])
        for t in range(1, T):
            x[t] = -x[t] if x[t] @ x[t - 1] < 0 else x[t]
        for t in range(de, T):
            x[t] = A.nrm(x[t - 1] * .35 + x[t] * .65)
        R[o][de - 1:solta_] = A.de_quat(x[de - 1:solta_])
    for t in range(solta_, T):
        arv = BVHTree.FromPolygons(Y[t].tolist(), PF)
        Hr, piv = H[t][:3, :3], cab @ H[t][:3, :3].T + H[t][:3, 3]
        G0 = [regra[o][t] @ regra[o][t - 1].T @ R[o][t - 1] for o in os_]        # a coxa que anda leva a folha consigo
        G = [g.copy() for g in G0]
        for volta in range(iters if t < T - 1 else 25):
            ea = np.concatenate([Hr @ np.radians(_vetor((G[j] @ G0[j].T)[None])[0]) for j in range(4)]) * br
            eb = np.concatenate([Hr @ np.radians(_vetor((G[j] @ regra[o][t].T)[None])[0]) for j, o in enumerate(os_)]) * br
            px = np.repeat([puxa[o][t] for o in os_], 3)
            AtA, Atb = np.eye(n) * goma + np.diag(px), goma * ea + px * eb
            entra = 0.
            for m, V, W, w, ar, l0, nv, fixo in dados:
                Q, D = fixo[t].copy(), np.zeros((len(V), 3, n))
                for j in range(4):
                    r = (V - cab[j]) @ (Hr @ G[j]).T
                    Q += w[:, j, None] * (r + piv[j])
                    K = np.zeros((len(V), 3, 3))
                    r = r / br
                    K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = r[:, 2], -r[:, 1], -r[:, 2], r[:, 0], r[:, 1], -r[:, 0]
                    D[:, :, j * 3:j * 3 + 3] = w[:, j, None, None] * K
                g = D[:nv, 2].sum(0) * peso / .02 / nv * 1.0
                Atb += g / 2 * math.sqrt(nv) * peso
                d = Q[ar[:, 0]] - Q[ar[:, 1]]
                l = np.linalg.norm(d, axis=1)
                tol = np.where(l > l0, .008, .030) * math.sqrt(len(l0) / 40) * np.where(w[ar].sum(2).min(1) > .85, 1, 5)       # junto à cinta o pano dobra-se, não puxa
                E = np.einsum("ea,ean->en", d / np.maximum(l, 1e-6)[:, None], D[ar[:, 0]] - D[ar[:, 1]]) / tol[:, None]
                AtA += E.T @ E / 2
                Atb += E.T @ ((l - l0) / tol) / 2
                est[t] = max(est[t], np.quantile(l / l0, .98))
                li, ei = [], []
                for i in np.nonzero(w.sum(1) > .45)[0]:
                    y = Q[i]
                    if y[2] < .013:
                        li.append(D[i, 2]), ei.append(y[2] - .013)
                    h = arv.find_nearest(y.tolist(), .10)
                    if h[0] is None:
                        continue
                    nn = np.array(h[1])
                    s = (y - np.array(h[0])) @ nn
                    if s < folga and abs(s) > .6 * h[3]:
                        li.append(nn @ D[i]), ei.append(s - folga)
                if li:
                    k = 1 / .003 / math.sqrt(max(len(li), 30) / 30)
                    li, ei = np.array(li) * k, np.array(ei) * k
                    entra = min(entra, ei.min() / k)
                    AtA += li.T @ li / 2
                    Atb += li.T @ ei / 2
            pior[t] = -entra
            dx = np.linalg.solve(AtA, -Atb)
            dx *= min(1, .035 / max(np.abs(dx).max(), 1e-9))
            for j in range(4):
                G[j] = Hr.T @ _gira(np.degrees(dx[j * 3:j * 3 + 3] / br)[None])[0] @ Hr @ G[j]
        for j, o in enumerate(os_):
            R[o][t] = G[j]
    q = np.arange(1, T + 1)
    w = suave(de, de + 4, q)
    for j, o in enumerate(os_):
        x = A.quat(R[o])
        for t in range(1, T):
            x[t] = -x[t] if x[t] @ x[t - 1] < 0 else x[t]
        x = A.gauss(x, .9)
        if parado:
            k = suave(*parado, q)[:, None]
            x = x * (1 - k) + x[-1:] * k
        r = H[:, :3, :3] @ A.slerp(antes[o], A.de_quat(A.nrm(x)), w)
        M[o] = A.afim(r, A.apl(H, cab[j])[:, 0] - vez(r, np.broadcast_to(cab[j], (T, 3))))
    print("   barra a cair: entra até %.1f mm no %d (fim %.1f); estica até %.0f%% no %d" % ((pior.max() - folga) * 1000, pior.argmax() + 1, (pior[-1] - folga) * 1000, est.max() * 100, est.argmax() + 1))


# ==========================================================================
# Pontas da faixa: pêndulo de lã, por fora do gibão
# ==========================================================================
def faixa(c, M, ciclo=False, fica=False, freq=9.5, freio=.42, folga=.004, chao=None, entra=3, sai=6):
    """`sec_faixa`: as pontas caem a direito, chegam atrasadas, e nunca entram no gibão, na coxa nem no chão."""
    from mathutils.bvhtree import BVHTree
    o, T = "sec_faixa", len(M[P + "Hips"])
    H, cab = M[P + "Hips"], c.m.cab["sec_faixa"]
    pts, arvs = [], []
    for m in (c.m, c.leve):
        v = m.verts("faixa_ponta_1", "faixa_ponta_2")
        v = v[(m.W[v, m.ossos.index(o)] > .5) & (np.linalg.norm(m.V[v] - cab, axis=1) > .05)]
        pts.append(m.V[v[::max(1, len(v) // 24)]] - cab)
        f = m.tris("gibao_corpo", *(["gibao_beira"] if "gibao_beira" in m.peca else []))
        u = np.unique(f)
        mp = np.zeros(len(m.V), int)
        mp[u] = np.arange(len(u))
        Y = m.pele_lote(M, u)
        arvs.append([BVHTree.FromPolygons(Y[t].tolist(), mp[f].tolist()) for t in range(T)])
    e0 = A.nrm(c.m.cauda[o] - cab)
    L = .20
    piv = A.apl(H, cab)[:, 0]
    fora = vez(H[:, :3, :3], np.array([1., 0, 0]))

    def gira(t, d):
        R = H[t][:3, :3]
        return curto(R @ e0, d) @ R

    def limpa(t, d):
        for _ in range(10):
            R, pior, anda = gira(t, d), 0., np.zeros(3)
            for X_, arv in zip(pts, arvs):
                for x in (X_ @ R.T):
                    y = x + piv[t]
                    r = np.linalg.norm(x)
                    if chao is not None and y[2] < chao and (chao - y[2]) / r > pior:
                        pior, anda = (chao - y[2]) / r, np.array([0, 0, 1.]) * (chao - y[2]) / r
                    h = arv[t].ray_cast((y + fora[t] * .16).tolist(), (-fora[t]).tolist(), .16 + folga)
                    if h[0] is not None and (.16 - h[3] + folga) / r > pior:
                        pior = (.16 - h[3] + folga) / r
                        anda = fora[t] * pior
            if pior < .004:
                break
            d = A.nrm(d + anda * min(1.1, .35 / pior))
        return d
    n = T - 1
    seq = [t for _ in range(4) for t in range(n)] if ciclo else [0] * 20 + list(range(T))
    ini = getattr(c, "faixa_idle", None)
    if ini is not None and not ciclo:
        seq = list(range(T))
    ac = np.zeros((T, 3))
    if ciclo:
        a = (np.roll(piv[:-1], -1, 0) - 2 * piv[:-1] + np.roll(piv[:-1], 1, 0)) * A.FPS ** 2
        ac = A.gauss(np.concatenate([a, a[:1]]), .8, True)
    else:
        ac[1:-1] = (piv[2:] - 2 * piv[1:-1] + piv[:-2]) * A.FPS ** 2
        ac = A.gauss(ac, .8)
    ac = np.clip(ac, -30, 30)
    d = limpa(0, np.array([0, 0, -1.]))
    if ini is not None and not ciclo:
        d = H[0][:3, :3] @ ini[0]
    v, out = np.zeros(3), np.zeros((T, 3))
    for i, t in enumerate(seq):
        if i:
            for _ in range(6):
                g = np.array([0, 0, -freq ** 2]) - ac[t] / L * .6
                v = v + (g - d * (g @ d) - 2 * freio * freq * v) / A.FPS / 6
                v = v - d * (v @ d)
                d = A.nrm(d + v / A.FPS / 6)
            d2 = limpa(t, d)
            v = v + (d2 - d) * 4
            d = d2
        out[t] = d
    if ciclo:
        out[-1] = out[0]
    lo = vez(tr(H[:, :3, :3]), A.gauss(out, .8, ciclo))                          # visto da bacia
    if ciclo and ini is None:
        c.faixa_idle = lo
    if ini is not None and not ciclo:
        q, m_ = np.arange(T), len(ini) - 1
        w = (1 - suave(0, entra, q))[:, None]
        lo = lo * (1 - w) + ini[q % m_] * w
        if not fica:
            w = suave(T - 1 - sai, T - 1, q)[:, None]
            lo = lo * (1 - w) + ini[(q - (T - 1)) % m_] * w
    out = A.nrm(vez(H[:, :3, :3], lo))
    if chao is not None:                                                         # o alisar não a devolve ao chão
        out = np.stack([limpa(t, d) if t >= entra else d for t, d in enumerate(out)])
    R = np.stack([gira(t, out[t]) for t in range(T)])
    M[o] = A.afim(R, piv - vez(R, np.broadcast_to(cab, (T, 3))))


def panos(c, M, **k):
    kf = {x: k.pop(x) for x in ("chao",) if x in k}
    kb = {x: k.pop(x) for x in ("k", "vento") if x in k}
    barra(c, M, **kb, **k)
    if not RASCUNHO:
        faixa(c, M, **kf, **k)


# ==========================================================================
# Fechos
# ==========================================================================
def montado(c, M, C):
    if hasattr(C, "solto"):
        AR.aplicar(c, M, C)


def acerto_idle(c, M):
    panos(c, M, ciclo=True)


def fim(c, C, nome, peito=None, pano=None, **kw):
    """Remata uma ação que não é ciclo. `peito` (T,): quanto a mão esquerda livre vai com o tronco."""
    chega(c, C)
    if peito is not None:
        com_o_peito(c, C, peito)
    LIVRE[nome] = {"Left": C["livreL"][:, 0].copy(), "Right": C["livreR"][:, 0].copy()}
    k = dict(entra=3, sai=4, humano=4, liso=9, lat=(-60, 90), solto=np.array([110., 14, 80]), dobra=46)
    k.update(kw)
    M, rel = c.acao(C, **k)
    haste(c, C, nome)
    panos(c, M, **(pano or {}))
    return M, rel


def fim_ciclo(c, C, nome, **kw):
    LIVRE[nome] = {"Left": C["livreL"][:, 0].copy(), "Right": C["livreR"][:, 0].copy()}
    M, rel = c.ciclo(C, humano=4, estica_livre=True, **kw)
    haste(c, C, nome)
    panos(c, M, ciclo=True)
    return M, rel


def haste(c, C, nome):
    """Distância da haste ao gibão, às pernas e à cabeça (mm), a partir dos canais: diz logo se o caminho serve."""
    from scipy.spatial import cKDTree
    M, Ma, _ = c.corpo(C)
    for n in c.m.ossos:
        if n not in M:
            M[n] = M[c.m.pai[n]]
    s = np.arange(0, 1781, 40.)
    L = A.apl(Ma, pega(s))
    r = {}
    for k, ps in (("gibão", ("gibao_corpo",)), ("pernas", ("calca_E", "calca_D")), ("cabeça", ("cabeca", "gorro", "touca"))):
        V = c.m.pele_lote(M, c.m.verts(*ps))
        d = np.array([cKDTree(V[t]).query(L[t])[0].min() for t in range(C.T)]) * 1000 - 17
        r[k] = "%.0f@%d" % (d.min(), d.argmin() + 1)
    pe, pt = L[:, 0], L[:, -1]
    print("   haste: folga", r, "; pé mais baixo %.0f mm; ponta mais baixa %.0f" % (pe[:, 2].min() * 1000, pt[:, 2].min() * 1000))
    C.pe, C.ponta = pe, A.apl(Ma, pega(1780))[:, 0]


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """Plantado. Respira pelo peito e pelos ombros; no 40 aperta os dedos na haste; no 60 enterra o calcanhar direito. Os pés e o chuço não saem do sítio."""
    T = 90
    C = Canais(T, c.f.parado)
    z, ar = np.zeros(T), onda(T, (1, 1, -.20), (2, .18, .05))
    crava = C.curva((1, 0), (51, 0), (57, 1), (61, 0), (T, 0))
    pisa = C.curva((1, 0), (58, 0), (61.5, 1), (68, .25), (76, 0), (T, 0))
    C.soma("quadril", np.c_[.012 * crava - .010 * pisa, onda(T, (1, .003, .1)), .0025 * ar - .006 * pisa])
    C.soma("quadril_r", np.c_[-.3 * ar, 1.0 * crava - .8 * pisa, z])
    C.soma("sp0", np.c_[-.5 * ar, -.5 * crava + .4 * pisa, z])
    C.soma("sp1", np.c_[-1.5 * ar, -.5 * crava + .4 * pisa, z]), C.soma("sp2", np.c_[-1.4 * ar + .8 * pisa, z, z])
    a2 = onda(T, (1, 1, -.23), (2, .18, .02))
    C.soma("ombL", np.c_[z, -2.4 * a2, z]), C.soma("ombR", np.c_[z, 2.0 * a2, z])
    olha = C.curva((1, 0), (12, 0), (20, 1), (36, 1), (46, 0), (66, 0), (74, -.8), (82, -.8), (T, 0))        # vigia o caminho: pouco, sem largar a frente
    C.soma("pesc", np.c_[1.3 * ar, z, 2.6 * olha]), C.soma("cabeca", np.c_[1.4 * ar + 1.2 * pisa, z, 4.0 * olha])
    solta(C, "R", (1, 0), (34, 0), (38, 16), (40.5, 0), (T, 0))
    C.soma("ombR", np.c_[z, -1.2 * C.curva((1, 0), (37, 0), (41, 1), (47, .3), (56, 0), (T, 0)), z])
    C["incR"] = (-13 * crava)[:, None]
    com_o_peito(c, C, np.ones(T))
    LIVRE["idle-loop"] = {"Left": np.ones(T), "Right": z}
    return C


def _bacia_do_ciclo(c, C, faixa_=(-.070, .010), boa=5., media=-.024, liso=1.):
    """Num ciclo, a altura da bacia de cada quadro: a perna de apoio quase direita, sem nunca esticar de todo, e o sobe e desce liso."""
    from scipy.optimize import minimize
    T, z0 = C.T, C["quadril"].copy()
    g, J = np.arange(faixa_[0], faixa_[1] + 1e-6, .004), []
    for h in g:
        C["quadril"] = z0 + [0, 0, h]
        r = c.corpo(C)[2]
        j = 0.
        for l in ("Left", "Right"):
            j = j + (np.maximum(boa - r[l]["joelho"], 0) / 1.5) ** 2 + (r[l]["falta_pe"] / 1.0) ** 2 + (np.maximum(r[l]["perna"] - .996, 0) * 900) ** 2
        J.append(j + ((h - media) / .014) ** 2)
    J, t = np.array(J)[:, :-1], np.arange(T - 1)

    def f(x):
        x = np.clip(x, g[0], g[-1])
        i = np.clip(np.searchsorted(g, x) - 1, 0, len(g) - 2)
        u = (x - g[i]) / (g[i + 1] - g[i])
        y = np.roll(x, -1) - 2 * x + np.roll(x, 1)
        return (J[i, t] * (1 - u) + J[i + 1, t] * u).sum() + liso * ((y / .0018) ** 2).sum()
    x = minimize(f, A.gauss(np.r_[g[J.argmin(0)], g[J.argmin(0)][:1]], 2., True)[:-1], method="L-BFGS-B", options=dict(maxiter=300, maxfun=60000)).x
    x = np.clip(x, g[0], g[-1])
    C["quadril"] = z0 + np.c_[np.zeros((T, 2)), np.r_[x, x[:1]]]
    r = c.corpo(C)[2]
    print("   bacia (mm):", np.round(C["quadril"][:, 2] * 1000).astype(int).tolist(), "falta pé %.1f %.1f" % (r["Left"]["falta_pe"].max(), r["Right"]["falta_pe"].max()), "joelho até %.0f" % r["Left"]["joelho"].max())


def andar(c):
    """Passo pesado, pés abertos: a bacia cai em cada apoio e o corpo passa por cima dele; o chuço vai a prumo, 60 acima do chão, e salta um nada depois de cada pé."""
    T = 31
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    passada(C, "R", 0, v, .62, .005, -.130, .075, 14, -34, -40, fora=13, abre=.014)
    passada(C, "L", .5, v, .62, .005, .130, .075, 14, -34, -40, fora=13, abre=.014)
    f = np.arange(T) / (T - 1)
    z = 0 * f
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               1 = um lado (direita no chão em 0-.62), 2 = cada passo
    C["quadril"] = np.c_[-.030 * k(1, .30), -.006 + .006 * k(2, .1), z]
    C["quadril_r"] = np.c_[2 + 1.0 * k(2, .14), 2.6 * k(1, .27), 7.0 * k(1, .02)]
    C["sp0"] = np.c_[1.8 + 1.0 * k(2, .18), -1.6 * k(1, .28), -4.2 * k(1, .05)]
    C["sp1"] = np.c_[1.8 + 1.2 * k(2, .22), -1.4 * k(1, .30), -4.8 * k(1, .08)]
    C["sp2"] = np.c_[1.4 + 1.0 * k(2, .26), -.4 * k(1, .32), -3.4 * k(1, .11)]
    C["pesc"] = np.c_[-.6 - 1.2 * k(2, .28), .4 * k(1, .34), 2.6 * k(1, .10)]
    C["cabeca"] = np.c_[-.4 - 1.4 * k(2, .33), .4 * k(1, .38), 2.4 * k(1, .12)]
    C["ombL"] = np.c_[z, -2.2 * k(2, .24), 2.0 * k(1, .12)]
    C["ombR"] = np.c_[z, 2.2 * k(2, .24), 1.4 * k(1, .12)]
    # o chuço: a mão direita vai à frente com o pé esquerdo; a haste inclina-se um nada atrás dela
    y, dz = .045 * k(1, .06), -.009 * k(2, .20)
    C["arma_q"] = quat(A.rot(np.c_[1.6 * k(1, .16), .5 * k(1, .3), z]) @ A.de_quat(C.padrao["arma_q"]))
    p = np.array(PALMA0) + np.c_[-.012 * k(1, .30) - .006, y + .010, .060 + dz]
    C["arma_p"] = p - vez(A.de_quat(C["arma_q"]), np.broadcast_to(pega(1060)[0], (T, 3)))
    a = k(1, .06)[:, None]                                                       # 1 = punho à frente, com o pé direito
    C["maoL"] = np.c_[.320 - .020 * k(1, .06), -.075 - .175 * k(1, .06), .898 + .018 * k(1, .06) + .008 * k(2, .06) - .004 * k(2, .22)]
    C["dedL"], C["palL"] = palma(np.array([.04, -.20, -.97]) + a * [-.05, -.32, .06], np.array([-.22, -.95, .18]) + a * [0, .06, .22])
    _bacia_do_ciclo(c, C)
    return fim_ciclo(c, C, "walk-loop", lat={"Right": (8, 75), "Left": (6, 34)})


def correr(c):
    """Corrida fechada: tronco 12 graus à frente, ombros juntos, o chuço inclinado, ponta à frente e alta, colado ao lado direito; a esquerda serra o ar de punho fechado."""
    T = 21
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    passada(C, "R", 0, v, .40, .035, -.115, .150, 8, -42, -66, fora=9, abre=.012)
    passada(C, "L", .5, v, .40, .035, .115, .150, 8, -42, -66, fora=9, abre=.012)
    f = np.arange(T) / (T - 1)
    z = 0 * f
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.020 * k(1, .22), -.010 + .008 * k(2, .1), z - .020 - .020 * k(2, .14)]
    C["quadril_r"] = np.c_[-2 + 1.4 * k(2, .18), 3.0 * k(1, .20), 10 * k(1, .02)]
    C["sp0"] = np.c_[6.6 + 1.6 * k(2, .24), -1.6 * k(1, .20), -5.4 * k(1, .05)]
    C["sp1"] = np.c_[6.6 + 1.9 * k(2, .30), -1.5 * k(1, .23), -6.2 * k(1, .09)]
    C["sp2"] = np.c_[4.8 + 1.6 * k(2, .36), -.6 * k(1, .26), -4.8 * k(1, .13)]
    C["pesc"] = np.c_[-4 - 1.6 * k(2, .36), .6 * k(1, .3), 3.6 * k(1, .14)]
    C["cabeca"] = np.c_[-7 - 1.8 * k(2, .42), .6 * k(1, .34), 3.2 * k(1, .18)]
    C["ombL"] = np.c_[z, -3 - 2.2 * k(2, .32), -4 + 3.0 * k(1, .13)]
    C["ombR"] = np.c_[z, 2 + 2.2 * k(2, .32), 4 + 2.4 * k(1, .13)]
    R0 = A.de_quat(C.padrao["arma_q"])
    G = A.rot(np.c_[-3.5 * k(1, .14) + 2.2 * k(2, .30), 1.5 * k(1, .2), z])
    C["arma_q"] = quat(G @ curto(R0[:, 2], (.02, -.555, .832)) @ R0)
    p = np.c_[-.350 + .012 * k(1, .10), -.070 + .070 * k(1, .06), 1.005 - .016 * k(2, .28)]
    C["arma_p"] = p - vez(A.de_quat(C["arma_q"]), np.broadcast_to(pega(1060)[0], (T, 3)))
    a = k(1, .04)                                                                # 1 = punho à frente, com o pé direito
    C["maoL"] = np.c_[.285 - .040 * a, -.110 + .185 * -a, 1.050 + .090 * a + .020 * k(2, .3)]
    u = ((a + 1) / 2)[:, None]
    ded, pal = palma(np.array([-.05, -.30, -.95]) * (1 - u) + np.array([-.32, -.93, .08]) * u, np.array([-.20, -.92, .30]) * (1 - u) + np.array([-.20, .10, .97]) * u)
    C["dedL"], C["palL"] = ded, pal
    _bacia_do_ciclo(c, C, faixa_=(-.06, .02), boa=10, media=-.016, liso=.4)
    return fim_ciclo(c, C, "run-loop", lat={"Right": (4, 85), "Left": (4, 48)})


def estocar(c):
    """attack: o pé direito vai atrás, o corpo encolhe-se e torce para a direita, e o chuço deita-se e recua ao longo da anca: é o aviso, seguro 0,3 s a carregar. A bacia arranca primeiro,
    o pé esquerdo bate no mesmo sítio, o tronco destorce e os dois braços empurram a ponta a direito, à barriga. Trava dois quadros; o pé direito vem à frente ter com o esquerdo e o chuço torna a cravar-se."""
    T = 46
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (-.012, .070, -.052)), (8, (-.026, .146, -.094)), (17, (-.030, .176, -.110)), (18.3, (-.024, .124, -.106)), (19.6, (-.008, -.030, -.102)), (21, (.006, -.140, -.122)), (22.4, (.007, -.152, -.130)), (25, (.006, -.142, -.124)), (31, (0, -.055, -.066)), (38, (0, .004, -.026)), (43.5, None), (T, None))
    C.chaves("quadril_r", (1, None), (4, (-3, 0, -14)), (8, (-8, 0, -28)), (17, (-9, 0, -33)), (18.4, (-7, 0, -26)), (19.6, (0, 0, -12)), (21, (10, 0, 0)), (22.4, (10.5, 0, 1)), (25, (10, 0, 0)), (33, (4, 0, -3)), (41, None), (T, None))
    for n, g, w in (("sp0", 1.0, .9), ("sp1", 1.0, 1.0), ("sp2", .9, 1.1)):
        C.chaves(n, (1, None), (4, (3.0 * g, 0, -3.0 * w)), (8, (7.6 * g, 0, -7.0 * w)), (17.3, (9.2 * g, 0, -8.4 * w)), (18.8, (8.4 * g, 0, -7.2 * w)), (20, (6.6 * g, 0, -4.4 * w)), (21.2, (6.0 * g, 0, -1.6 * w)), (22.6, (6.4 * g, 0, -1.2 * w)), (25, (6.0 * g, 0, -1.6 * w)), (33, (2.6 * g, 0, -1.5 * w)), (41, None), (T, None))
    C.chaves("pesc", (1, None), (3.6, (0, 0, 8)), (8, (-4, 0, 20)), (17.4, (-5, 0, 24)), (19.6, (-6, 0, 12)), (21, (-10, 0, 3)), (25, (-10, 0, 3)), (33, (-1, 0, 3)), (41, None), (T, None))
    C.chaves("cabeca", (1, None), (3.6, (0, 0, 10)), (8, (-4, 0, 24)), (17.4, (-6, 0, 30)), (19.6, (-8, 0, 15)), (21, (-14, 0, 4)), (25, (-14, 0, 4)), (33, (-1, 0, 4)), (41, None), (T, None))
    C.chaves("ombR", (1, None), (8, (0, 4, -12)), (17.4, (0, 5, -15)), (19.6, (0, 2, 2)), (21.2, (0, 0, 14)), (25, (0, 0, 14)), (33, (0, 0, 3)), (41, None), (T, None))
    C.chaves("ombL", (1, None), (8, (0, -5, -12)), (17.4, (0, -6, -14)), (21.2, (0, -4, -14)), (25, (0, -4, -14)), (33, (0, -2, -4)), (41, None), (T, None))
    x, y = PARADO["peR"]
    C.chaves("peR", (1, None), (1.8, None), (6.4, (x - .015, y + .310)), (28, (x - .015, y + .310)), (35, None), (T, None))
    C.chaves("girR", (1, None), (1.8, None), (6.4, 34), (28, 34), (35, None), (T, None))
    C.chaves("altR", (1, 0), (1.8, 0), (4.1, .045), (6.4, 0), (28, 0), (31.6, .050), (35, 0), (T, 0))
    C.chaves("incR", (1, 0), (1.8, 0), (3.6, -10), (6.2, 5), (7.2, 0), (17.6, 0), (20.6, -20), (24.5, -22), (28, -26), (31.4, -14), (34.6, 6), (36, 0), (T, 0))
    x, y = PARADO["peL"]
    C.chaves("altL", (1, 0), (16.6, 0), (18.8, .058), (20.8, 0), (T, 0))         # bate com o pé da frente no mesmo sítio
    C.chaves("incL", (1, 0), (16.4, 0), (18.2, -10), (20, 12), (21.6, 0), (T, 0))
    C.chaves("girL", (1, None), (17, None), (20.8, 6), (31, 6), (37, None), (T, None))
    C.chaves("joeL", (1, 0), (T, 0))
    C.chaves("pegaR", (1, 1060), (3.2, 1040), (7.6, 620), (24.5, 620), (30.5, 1060), (T, 1060))
    C.chaves("pegaL", (1, 1360), (18, 1360), (21, 1010), (24, 1010), (28.5, 1200), (T, 1200))      # a haste corre 17 cm pela mão da frente: mais curso, e o braço direito estende
    chuco(C, (1, None), (3, (-.392, -.120, 1.075), (.03, -.24, .97)), (5, (-.376, .080, 1.060), (.08, -.80, .59)), (7, (-.350, .360, 1.030), (.120, -.985, .08)), (8, (-.342, .418, 1.010), (.122, -.990, .005)), (17, (-.340, .462, 1.000), (.124, -.990, -.010)),
          (18.2, (-.338, .410, 1.003), (.135, -.988, .010)), (19.3, (-.324, .165, 1.000), (.180, -.982, .050)), (20.3, (-.300, -.160, 1.000), (.222, -.970, .085)), (21, (-.286, -.300, 1.005), (.236, -.966, .098)), (22.2, (-.284, -.318, 1.005), (.239, -.966, .094)), (23.4, (-.285, -.306, 1.005), (.237, -.966, .102)), (24.6, (-.286, -.300, 1.006), (.236, -.966, .100)),
          (28, (-.330, -.250, 1.010), (.16, -.86, .48)), (31.5, (-.372, -.195, 1.125), (.08, -.50, .86)), (35, (-.392, -.150, 1.105), (.03, -.12, .99)), (37.6, *cravado(D0)), (38.6, *cravado((.016, -.066, .998))), (41, None), (T, None))
    livre(C, "L", (1, 1), (1.6, 1), (7.4, 0), (26.6, 0), (33.4, 1), (T, 1))
    solta(C, "L", (1, 0), (2.4, 0), (4.8, 34), (7, 0), (26.6, 0), (28.6, 30), (32, 0), (T, 0))
    solta(C, "R", (1, 0), (2.2, 0), (3.6, 12), (6.6, 12), (7.8, 0), (24, 0), (25.4, 12), (30, 12), (31.6, 0), (T, 0))
    f, t_ = (-.80, -.55, -.05), (-.45, -.75, .45)
    mao(C, "L", (1, None), (3.4, (.170, -.330, 1.040), (-.30, -.80, -.45), (-.35, -.35, .85)), (6, (-.080, -.330, 1.090), f, t_), (28.5, (-.060, -.480, 1.160), f, t_), (34, (.240, -.330, 1.060), (-.20, -.80, -.55), (-.30, -.45, .80)), (41.5, None), (T, None))
    q = np.arange(1, T + 1)
    return fim(c, C, "attack", peito=(1 - suave(2, 5, q)) + suave(37, 42, q), lat={"Left": (-30, 70), "Right": (-60, 95)}, humano={"Left": 13, "Right": 4}, largo="L")


def apanhar(c):
    """hit: a pancada torce-lhe o ombro esquerdo para trás e encolhe-lhe o queixo; os pés não saem do sítio e o chuço também não. No 5 já olha para quem bateu."""
    T = 12
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (3, (-.018, .045, -.052)), (4.4, (-.018, .048, -.062)), (8, (-.004, .010, -.040)), (11, None), (T, None))
    C.chaves("quadril_r", (1, None), (3, (-2, -2, 8)), (4.6, (-1, -2, 8)), (8, (3, 0, 1)), (11, None), (T, None))
    for n, w in (("sp0", .9), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (3, (3.0 * w, -1.5 * w, 6.0 * w)), (4.6, (4.4 * w, -1.5 * w, 5.4 * w)), (8, (4.0 * w, 0, 0)), (11, None), (T, None))
    C.chaves("pesc", (1, None), (2.6, (12, 2, -4)), (4.6, (-3, 0, -12)), (8, (-2, 0, 0)), (11, None), (T, None))
    C.chaves("cabeca", (1, None), (2.6, (16, 3, -4)), (4.6, (-9, 0, -14)), (8, (-3, 0, 0)), (11, None), (T, None))
    C.chaves("ombL", (1, None), (3, (0, -8, 16)), (4.8, (0, -7, 14)), (8, (0, -3, 2)), (11, None), (T, None))
    C.chaves("ombR", (1, None), (3, (0, 8, 6)), (4.8, (0, 7, 5)), (8, (0, 3, 0)), (11, None), (T, None))
    chuco(C, (1, None), (3.2, *cravado((.030, .010, .999))), (5, *cravado((.026, -.004, .999))), (8, *cravado((.012, -.070, .997))), (11, None), (T, None))
    mao(C, "L", (1, None), (3.4, (.375, -.170, .955), (-.05, -.55, -.83), (-.30, -.80, .50)), (5, (.350, -.215, .985), (-.10, -.62, -.77), (-.30, -.75, .58)), (8, (.320, -.140, .920), (0, -.35, -.94), (-.25, -.90, .30)), (11.4, None), (T, None))
    q = np.arange(1, T + 1)
    return fim(c, C, "hit", peito=np.ones(T) * (q > 0), entra=2, sai=2, pano=dict(entra=2, sai=4), lat={"Left": (0, 80), "Right": (0, 85)})


def avistar(c):
    """alert: a cabeça vira de uma vez para o inimigo e os ombros sobem; depois os pés abrem e batem, um de cada vez, e o chuço sobe atravessado à frente do peito, a duas mãos, como a tranca de uma porta. Não passa ninguém."""
    T = 34
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (3.6, (0, .040, -.006)), (6, (.010, .034, -.030)), (9, (-.012, .010, -.050)), (13, (0, -.012, -.078)), (15, (0, -.006, -.070)), (23, (0, -.010, -.074)), (30, None), (T, None))
    C.chaves("quadril_r", (1, None), (3.6, (-3, 0, 0)), (8, (0, 0, -3)), (13, (3, 0, 0)), (23, (3, 0, 0)), (30, None), (T, None))
    for n, w in (("sp0", .9), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (3.6, (-2.4 * w, 0, 0)), (8, (0, 0, -1.5 * w)), (13, (3.0 * w, 0, 0)), (15, (2.2 * w, 0, 0)), (23, (2.6 * w, 0, 0)), (30, None), (T, None))
    C.chaves("pesc", (1, None), (3.4, (-3, 0, 0)), (8, (-1, 0, 1)), (13, (-2, 0, 0)), (23, (-2, 0, 0)), (30, None), (T, None))
    C.chaves("cabeca", (1, None), (3.4, (-10, 0, 0)), (6, (-7, 0, 0)), (13, (-5, 0, 0)), (23, (-5, 0, 0)), (30, None), (T, None))
    C.chaves("ombL", (1, None), (3.8, (0, -10, 0)), (13, (0, -9, -5)), (23, (0, -8, -5)), (30, None), (T, None))
    C.chaves("ombR", (1, None), (3.8, (0, 10, 0)), (13, (0, 9, 5)), (23, (0, 8, 5)), (30, None), (T, None))
    x, y = PARADO["peR"]
    C.chaves("peR", (1, None), (4.6, None), (8.4, (x - .060, y)), (24, (x - .060, y)), (28, None), (T, None))
    C.chaves("altR", (1, 0), (4.6, 0), (6.5, .055), (8.4, 0), (24, 0), (26, .035), (28, 0), (T, 0))
    C.chaves("incR", (1, 0), (4.6, 0), (6, -8), (8, 6), (9.2, 0), (24, 0), (25.4, -8), (27.6, 5), (28.8, 0), (T, 0))
    x, y = PARADO["peL"]
    C.chaves("peL", (1, None), (8.6, None), (12.4, (x + .060, y)), (26, (x + .060, y)), (30, None), (T, None))
    C.chaves("altL", (1, 0), (8.6, 0), (10.5, .055), (12.4, 0), (26, 0), (28, .035), (30, 0), (T, 0))
    C.chaves("incL", (1, 0), (8.6, 0), (10, -8), (12, 6), (13.2, 0), (26, 0), (27.4, -8), (29.6, 5), (30.8, 0), (T, 0))
    C.chaves("girR", (1, None), (4.6, None), (8.4, 20), (24, 20), (28, None), (T, None)), C.chaves("girL", (1, None), (8.6, None), (12.4, 20), (26, 20), (30, None), (T, None))
    C.chaves("pegaR", (1, 1060), (5, 1060), (11.5, 620), (23.5, 620), (28.5, 1060), (T, 1060))
    d = (.980, -.062, .125)
    chuco(C, (1, None), (3.8, (-.392, -.185, 1.110), (.05, -.05, .997)), (6.2, (-.385, -.270, 1.180), (.30, -.10, .95)), (9, (-.350, -.345, 1.225), (.74, -.10, .66)), (11.4, (-.330, -.370, 1.225), (.95, -.07, .26)), (13, (-.330, -.395, 1.205), d), (14.6, (-.330, -.375, 1.205), d), (23, (-.330, -.382, 1.205), d),
          (25.4, (-.340, -.350, 1.190), (.84, -.10, .54)), (28, (-.385, -.225, 1.130), (.30, -.10, .95)), (30, *cravado(D0)), (31, *cravado((.016, -.062, .998))), (32.4, None), (T, None))
    livre(C, "L", (1, 1), (6.5, 1), (12, 0), (22.8, 0), (28, 1), (T, 1))
    solta(C, "L", (1, 0), (5, 0), (9, 36), (12.6, 0), (22.6, 0), (24.4, 30), (28, 0), (T, 0))
    solta(C, "R", (1, 0), (4.6, 0), (6.4, 14), (10.4, 14), (12, 0), (23, 0), (24.4, 12), (28, 12), (29.4, 0), (T, 0))
    meio, alto = ((-.10, -.90, -.35), (-.70, -.25, .60)), ((.05, -.75, .60), (-1, 0, .10))
    mao(C, "L", (1, None), (2.4, None), (7, (.300, -.260, 1.040), *meio), (10, (.240, -.410, 1.210), *alto), (24, (.240, -.410, 1.230), *alto), (27.4, (.290, -.270, 1.060), *meio), (32.6, None), (T, None))
    C["viraL"] = np.ones((T, 1)) * VIRA_ALERTA
    q = np.arange(1, T + 1)
    return fim(c, C, "alert", peito=(1 - suave(3, 7, q)) + suave(27, 31, q), entra=3, sai=3, pano=dict(entra=2), lat={"Left": (-10, 74), "Right": (-30, 90)}, dobra=44)


VIRA_ALERTA = 1


def _sem_mao(n, T):
    return LIVRE[n]


def pernas_de(c, quadril, quadril_r, **g):
    """Canais das pernas com a bacia em (`quadril`, `quadril_r`): L ou R = (dobra da coxa, para que lado (graus em Z da bacia; + = esquerda dele), joelho, pé)."""
    cab, H = c.m.cab, A.rot(np.array([quadril_r], float))[0]
    o = cab[P + "Hips"] + np.array(quadril, float)
    r = {}
    for k, (coxa, lado, joelho, pe) in g.items():
        l = {"L": "Left", "R": "Right"}[k]
        a, b, f = (cab[P + l + n] for n in ("UpLeg", "Leg", "Foot"))
        R = H @ A.rot(np.array([[-coxa, 0, lado]], float))[0]
        x = o + H @ (a - cab[P + "Hips"])
        K = x + R @ (b - a)
        R = R @ A.rot(np.array([[joelho, 0, 0]], float))[0]
        F = K + R @ (f - b)
        R = R @ A.rot(np.array([[pe, 0, 0]], float))[0]
        r |= {"tor" + k: tuple(F), "rpe" + k: tuple(np.degrees(np.array(A.Matrix(R.tolist()).to_euler("XYZ")))), "jd" + k: tuple(A.nrm(K - (x + F) / 2))}
    return r


CORPO_CHAO = ["cabeca", "gorro", "touca", "gibao_tronco", "gibao_gola", "faixa", "fundilho", "calca_E", "calca_D"]


def sem_barra(m):
    """Peça "gibao_tronco": o gibão sem as folhas da barra. Sentado, a folha dobra-se debaixo dele; contada como rija, erguia o corpo 23 cm do chão."""
    f = m.peca["gibao_corpo"]
    m.peca["gibao_tronco"] = f[(m.W[m.F[f]][:, :, [m.ossos.index(o) for o in BARRA]].sum(2) < .3).all(1)]


def tomba(T, larga, chega_, t0, rumo, bate=(.045, .012)):
    """Inclinação (graus) do chuço que tomba pelo pé: `t0` graus em `larga`, já a andar, deitado em `chega_`, e dois saltos cada vez menores (altura da ponta, m)."""
    from scipy.optimize import brentq
    n, sub = chega_ - larga, 20

    def corre(w):
        a, r = math.radians(t0), [t0]
        for i in range(n * sub):
            w += 8.27 * math.sin(a) / 30 / sub                                   # vara de 1,78 m a rodar no pé: 3g/2L
            a += w / 30 / sub
            if (i + 1) % sub == 0:
                r.append(math.degrees(a))
        return r
    w = brentq(lambda x: corre(x)[-1] - 89.5, -1, 6)
    g = np.full(T, 89.5)
    g[larga - 1:chega_] = corre(w)
    q = chega_
    for h in bate:
        d = 2 * math.sqrt(2 * h / 6.5) * 30 * .82                                # quadros no ar
        x = np.arange(T) + 1 - q
        g -= np.degrees(h / 1.78) * np.clip(1 - (2 * x / d - 1) ** 2, 0, None) * (x > 0) * (x < d)
        q += d
    print("   chuço larga a %.1f rad/s, bate no %d e para no %.1f" % (w, chega_, q))
    return g, w


def morrer(c):
    """death: dobra-se sobre a haste e não recua; os joelhos cedem e senta-se atrás dos próprios pés, a direita a escorregar pela haste e a esquerda a amparar-se no chão; o tronco vai para trás e o gorro bate no fim.
    O chuço tomba para fora; a perna esquerda escorrega, o joelho direito cai para dentro. O pé direito não saiu do sítio."""
    T = 64
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1)
    C.fica = True
    sem_barra(c.m), sem_barra(c.leve)
    zq, z0 = c.m.cab[P + "Hips"][2], c.m.cab[P + "LeftFoot"][2]
    C.chaves("quadril", (1, None), (3, (0, .020, -.055)), (5.5, (-.012, .012, -.105)), (9, (-.020, .030, -.140)), (T, (-.020, .060, -.160)))
    C.chaves("quadril_r", (1, None), (3, (6, 0, -2)), (6, (11, 0, -4)), (T, (12, 0, -4)))
    for n, w in (("sp0", .9), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (3.4, (9 * w, 0, -1)), (6.4, (13 * w, 0, -2)), (T, (12 * w, 0, -2)))
    C.chaves("pesc", (1, None), (3, (13, 0, 0)), (7, (10, 0, -3)), (T, (10, 0, -3))), C.chaves("cabeca", (1, None), (3.2, (17, 0, 0)), (7.4, (12, 0, -5)), (T, (12, 0, -5)))
    C.chaves("ombL", (1, None), (4, (0, -7, -10)), (T, (0, -6, -8))), C.chaves("ombR", (1, None), (4, (0, 8, 6)), (T, (0, 6, 4)))
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    w = C.curva((1, 0), (8, 0), (12, 1), (T, 1))[:, None]
    C["pernaL"], C["pernaR"] = w, w.copy()
    JOELHO = {"L": .36, "R": .10}                                                # sentado: o joelho direito não abre contra o braço da haste
    for k, s in (("L", 1), ("R", -1)):
        x, y = PARADO["pe" + k]
        C.chaves("tor" + k, (1, (x, y, z0)), (T, (x, y, z0))), C.chaves("rpe" + k, (1, (0, 0, 14 * s)), (T, (0, 0, 14 * s)))
        C.chaves("jd" + k, (1, (.26 * s, -.96, .05)), (12, (.26 * s, -.96, .05)), (17, (JOELHO[k] * s, -.60, .72)), (T, (JOELHO[k] * s, -.60, .72)))
    S = dict(quadril=(-.010, .385, .152 - zq), quadril_r=(-14, 0, -2), sp0=(13, 0, 0), sp1=(13, 0, -1), sp2=(10, 0, -1), pesc=(14, 0, 0), cabeca=(12, 0, -4), ombL=(0, -2, -8), ombR=(0, 4, 8))
    D = dict(quadril=(0, .500, .144 - zq), quadril_r=(-90, 0, 0), sp0=(1, 0, 0), sp1=(1, 0, 0), sp2=(1, 0, 0), pesc=(8, 0, 4), cabeca=(8, 0, 8), ombL=(0, -2, 0), ombR=(0, 2, 0))
    pouso.deita(C, 7, 23, S, cabeca=1, forca=1.7)
    bate = np.interp(q, (1, 23, 25, 27.5, 30, T), (0, 0, 1, -.2, 0, 0))
    for n in ("sp0", "sp1", "sp2"):
        C[n][:, 0] += 2.6 * bate
    C["cabeca"][:, 0] += 8 * np.interp(q, (1, 23, 25.6, 29, 32, T), (0, 0, 1, -.4, 0, 0))
    pouso.deita(C, 25.5, 35, D, cabeca=2, forca=1.7)
    # as pernas morrem por último: a esquerda escorrega pelo calcanhar, o joelho direito cai para dentro
    L = pernas_de(c, D["quadril"], D["quadril_r"], L=(3, 9, 5, 24))
    L["torL"] = tuple(np.array(L["torL"]) - [0, 0, .046])                         # o calcanhar no chão
    pouso.deita(C, 34, 47, L, forca=1.2)
    C.chaves("jdR", (1, (-.26, -.96, .05)), (12, (-.26, -.96, .05)), (17, (-.10, -.60, .72)), (34, (-.14, -.45, .84)), (38, (-.04, -.42, .90)), (46, (.72, -.30, .57)), (T, (.72, -.30, .57)))
    C.chaves("rpeR", (1, (0, 0, -14)), (37, (0, 0, -14)), (46.5, (4, 34, -8)), (T, (4, 34, -8)))
    pouso.cabeca(c, C, toca=39, corpo=CORPO_CHAO, de=20, colar=24)
    C["quadril"][:, 2] += .018 * suave(20, 24, q) * (1 - suave(32, 37, q))         # a barra de trás, dobrada debaixo dele, tem espessura
    # o chuço: cravado enquanto a mão se segura nele; puxado para trás na queda, tomba pelo pé
    rumo = A.nrm(np.array([-.86, .51, 0]))
    g, _ = tomba(T, 28, 42, 24., rumo)
    d0 = np.degrees(np.arccos(D0[2]))
    g[:28] = np.stack([C.curva((1, d0), (5, d0 + 1), (12, 3.5), (20, 7), (25, 14.5), (28, 24), (T, 24))], 1)[:28, 0]
    r = np.clip((q - 1) / 11, 0, 1)
    r = (r * r * (3 - 2 * r))[:, None]
    lado = A.nrm(A.nrm(np.array([D0[0], D0[1], 0])) * (1 - r) + rumo * r + 1e-9)
    d = lado * np.sin(np.radians(g))[:, None] + np.array([0, 0, 1.]) * np.cos(np.radians(g))[:, None]
    R0 = A.de_quat(C.padrao["arma_q"])
    pe = PE_HASTE + [0, 0, .001] + np.array([0, 0, PZ.RAIO + .001]) * np.sin(np.radians(g))[:, None] + rumo * (-.05 * suave(40, 47, q))[:, None]                    # ao bater, o pé da haste escorrega um pouco
    C.chaves("pegaR", (1, 1060), (6, 1050), (12, 850), (18, 610), (21, 530), (23, 510), (27, 500), (T, 500))
    C["arma_q"] = A.nrm(np.stack([quat((curto(R0[:, 2], x) @ R0)[None])[0] for x in d]))
    for t in range(1, T):
        if C["arma_q"][t] @ C["arma_q"][t - 1] < 0:
            C["arma_q"][t] *= -1
    C["arma_p"] = pe - vez(A.de_quat(C["arma_q"]), np.broadcast_to(pega(0)[0], (T, 3)))
    c.arma_no_chao(C, 43, "chuco")
    livre(C, "R", (1, 0), (24.5, 0), (27.5, 1), (T, 1)), livre(C, "L", (1, 1), (T, 1))
    solta(C, "R", (1, 0), (23.6, 0), (26, 34), (T, 34))
    C.chaves("mao_deL", (1, PUNHO), (6, ABERTA), (24, ABERTA), (32, SOLTA), (44, MOLE), (T, MOLE)), C.chaves("mao_deR", (1, None), (26, SOLTA), (32, ABERTA), (44, MOLE), (T, MOLE))
    C["mao_pesoR"] = C.curva((1, 0), (26, 0), (30, 1), (T, 1))[:, None]
    y = D["quadril"][1]
    chao = dict(pal=(0, 0, -1), vira=1.2)
    apoio = dict(chao, dobra=25, mao=(.525, .430, .050), ded=(.75, -.66, 0))      # ampara-se com a esquerda ao cair sentado
    C.solto = {
        "Left": AR.Solto((2, 6), [(6, dict(U=(.45, -.25, -.86), dobra=95, peito=True, mao=(.045, -.225, 1.290), ded=(-.95, -.10, .28), pal=(0, 1, 0), vira=1.0)), (8, None), (11.5, dict(U=(.74, -.30, -.60), dobra=84, prona=10)), (15.5, dict(U=(.76, -.10, -.64), dobra=50, prona=30)),
                                    *[(t, dict(apoio, U=(.74, .30, -.60))) for t in range(22, 31)], *[(t, dict(chao, U=(.74, .25, -.62), dobra=30, mao=(x, v, .030), ded=(.62, -.78, 0), cot=.080)) for t, x, v in ((32, .54, .46), (33, .56, .49), (34, .585, .53), (35, .61, .57), (36, .63, .60), (37, .65, .63))], (38.5, dict(chao, U=(.66, .10, -.74), dobra=30, mao=(.660, y + .150, .024), ded=(.55, -.83, 0), cot=.068)), (T, None)]),
        "Right": AR.Solto((24, 27), [(25, None), (29, dict(U=(-.45, -.52, -.72), dobra=44)), (32, dict(U=(-.60, -.42, -.68), dobra=40)), (35, dict(U=(-.66, -.20, -.70), dobra=48)), (38.5, dict(chao, U=(-.55, .10, -.82), dobra=30, mao=(-.560, y + .060, .024), ded=(-.45, -.88, 0), cot=.068)), (T, None)])}
    LIVRE["death"] = {"Left": C["livreL"][:, 0].copy(), "Right": C["livreR"][:, 0].copy()}
    n = np.arange(T)
    M, rel = c.acao(C, entra=2, sai=-1, chao=None, lat=(-60, 95), dobra=56, largo="R", solto=np.array([110., 14, 80]), humano=12)
    haste(c, C, "death")
    k = C.curva((1, 0), (8, 0), (14, .25), (22, .9), (28, .9), (38, .8), (T, .8))
    k = {"sec_barra_TE": k, "sec_barra_TD": k}
    barra(c, M, fica=True, k=k)
    if not RASCUNHO:
        barra_cai(c, M, 7, 41, {o: _gira(v) for o, v in com_a_coxa(c, M, k).items()}, puxa={o: C.curva(*(((1, 1500), (41, 1500), (47, 10), (T, 10)) if "_F" in o else ((1, 900), (41, 900), (47, 10), (T, 10)))) for o in BARRA}, parado=(50, 58))
        faixa(c, M, fica=True, chao=.004)
    return M, rel


# ==========================================================================
# Ficha
# ==========================================================================
TRONCO = ("gibao_corpo", "faixa")
FICHA = A.Ficha(
    slug="garcia-barreiro", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=PZ.RAIO, minimo=PZ.MINIMO, pega=pega, prona=.5, parado=PARADO, vel=VEL, base_extra=base_extra, montado=montado, acerto_idle=acerto_idle,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": estocar, "hit": apanhar, "death": morrer, "alert": avistar},
    obst={"Head": ("cabeca", "gorro", "touca"), "Spine2": TRONCO, "Spine1": TRONCO, "Hips": ("gibao_corpo", "faixa_no")}, obst_alto={"Spine2": ("gibao_corpo",), "Spine1": ("gibao_corpo",)}, r_alto=.066, r_ante=.056, r_mao=.042,
    polegares={"Right": "abraca", "Left": "abraca"},
    op={"Right": dict(torce=58, dobra=42, lat=(4, 80), humano=4), "Left": dict(torce=58, dobra=46, lat=(4, 80), humano=4)},
    grupos=lambda: [], brisa=lambda T: np.zeros((T, 3)), sem_mao=_sem_mao, dedos_leve=.2,
    quadro={n: (2.3, (-.05, -.08, .95)) for n in ("idle-loop", "walk-loop", "run-loop", "hit")} | {"attack": (3.2, (-.05, -.25, .85)), "alert": (2.6, (-.03, -.08, 1.0)), "death": (2.9, (0, .20, .70))},
    poses_rig=[("idle-loop", 1), ("idle-loop", 58), ("walk-loop", 5), ("run-loop", 4), ("attack", 15), ("attack", 21), ("hit", 4), ("alert", 15), ("death", 24), ("death", 64)],
    medir=dict(apoios={}, arma=["chuco"], pano=["gibao_corpo", "gibao_beira", "gibao_avesso", "faixa", "faixa_no", "faixa_ponta_1", "faixa_ponta_2", "forro"], mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               corpo_todo=["cabeca", "touca", "gorro", "mao_E", "mao_D", "manga_E", "manga_D", "manga_boca_E", "manga_boca_D", "gibao_corpo", "gibao_beira", "gibao_gola", "faixa", "faixa_no", "faixa_ponta_1", "faixa_ponta_2", "calca_E", "calca_D", "sapato_E", "sapato_D"],
               pares={"braco_gibao": (["mao_E", "mao_D"], ["gibao_corpo"]), "faixa_gibao": (["faixa_ponta_1", "faixa_ponta_2"], ["gibao_corpo"])}, cobre={"perna_barra": (["calca_E", "calca_D"], ["gibao_corpo"])}))


def saltos(trab, nomes):
    """Quanto anda cada junta, a ponta do chuço, a barra e a faixa de um quadro para o outro (mm), na malha leve."""
    m = A.Modelo(trab, "leve")
    J = {"bacia": "Hips", "cabeça": "Head", "joelho E": "LeftLeg", "joelho D": "RightLeg", "pé E": "LeftFoot", "pé D": "RightFoot", "cotovelo E": "LeftForeArm", "cotovelo D": "RightForeArm", "mão E": "LeftHand", "mão D": "RightHand"}
    for n in nomes or A.ordem(FICHA):
        M = A.ler(trab, n)
        t = []
        for k, o in J.items():
            d = np.linalg.norm(np.diff(A.apl(M[P + o], m.cab[P + o])[:, 0], axis=0), axis=1) * 1000
            t.append(f"{k} {d.max():.0f}@{d.argmax() + 1}")
        for k in ("chuco", "gibao_corpo", "faixa_ponta_1"):
            d = np.linalg.norm(np.diff(m.pele_lote(M, m.verts(k)), axis=0), axis=2).max(1) * 1000
            t.append(f"{k} {d.max():.0f}@{d.argmax() + 1}")
        e = max(np.abs(M[o][0] - M[o][-1]).max() for o in M)
        print(f"[{n}] " + "  ".join(t) + f"  volta {e * 1000:.3f}")


def contorno(trab, nomes, escala=100):
    """Quanto muda o contorno contra o quadro 1 (diferença sobre a área do quadro 1), visto a 42 graus, na malha leve, e quanto anda a cabeça."""
    from PIL import Image, ImageDraw
    m = A.Modelo(trab, "leve")
    for n in nomes or ("hit",):
        M = A.ler(trab, n)
        V = [m.pele(M, q) for q in range(len(M[P + "Hips"]))]
        print(f"[{n}]")
        for az in range(0, 360, 45):
            a, e = np.radians(az), np.radians(42)
            r = np.array([np.cos(a), np.sin(a), 0])
            u = np.cross(np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]), r)
            k = []
            for v in V:
                xy = np.stack([v @ r * escala + 250, 300 - v @ u * escala], 1)
                im = Image.new("1", (500, 500))
                d = ImageDraw.Draw(im)
                for t in m.F:
                    d.polygon([tuple(xy[i]) for i in t], fill=1)
                k.append(np.array(im))
            y = [int(round((k[0] ^ z).sum() / k[0].sum() * 100)) for z in k]
            print(f"   {az}: {max(y)}% no {int(np.argmax(y)) + 1}", y)
        h = A.apl(M[P + "Head"], m.cab[P + "Head"])[:, 0]
        print("   cabeça (mm)", np.round(np.linalg.norm(h - h[0], axis=1) * 1000).astype(int).tolist())


A.GIFS = [(n, v) for n in FICHA.acoes for v in ("34", "alto")]
A.VISTA["34"] = (-60, 8)                                                        # aqui o GIF sem sufixo é visto do lado direito dele, o do chuço
A.VISTA["alto"] = (20, 42)                                                      # a câmera do jogo: 42 graus abaixo da horizontal

if __name__ == "__main__":
    if sys.argv[1:2] == ["saltos"]:
        saltos(sys.argv[2], sys.argv[3:])
    elif sys.argv[1:2] == ["contorno"]:
        contorno(sys.argv[2], sys.argv[3:])
    else:
        A.principal(FICHA, sys.argv[1:])
        if sys.argv[1:2] == ["exportar"] and len(sys.argv) == 6:                # um processo por versão: é ele que grava os arquivos
            acerto_uv.acertar(sys.argv[4], sys.argv[5])
