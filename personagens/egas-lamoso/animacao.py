"""Animações do Egas (setor Animador): dez ações a 30 fps, iguais nas duas versões. Código comum em ../camponeses/comum/animacao.py.

    python3 personagens/egas-lamoso/animacao.py base TRAB                      # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py casca TRAB                                                 # malha nova: refaz acerto_casca.json (ver animacao.md, Regerar)
    ... animacao.py bracos TRAB [ação ...]                                     # ombro, cotovelo e punho dentro do alcance humano
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
"""
import math
import os
import pathlib
import sys
from collections import Counter

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import modelo as X  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import animacao as A, articulado as AR, pendurado as PD, pouso  # noqa: E402
from comum.animacao import P, Canais, onda, passada, quat, suave, tr, vez  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402


def pega(s):
    """Ponto do eixo da vara a s mm da ponta de ferro, no referencial dela (m)."""
    s = np.atleast_1d(s).astype(float)
    return np.c_[np.zeros((len(s), 2)), (s - PR.ORIGEM_S) / 1000]


def dedos(d, polegar=(0, 0, 0)):
    """Postura solta da mão: três dobras por dedo e o polegar."""
    return [x for n in A.Corpo.NOMES for x in d[n]] + list(polegar)


NA_CORRENTE = dedos(PZ.NA_CORRENTE, (6, -6, 14))
NA_MEDALHA = dedos({"Index": (26, 40, 20), "Middle": (34, 42, 22), "Ring": (52, 54, 28), "Pinky": (56, 56, 30)}, (-8, -14, 22))    # endireita-a com dois dedos
FECHADA = dedos({"Index": (36, 52, 28), "Middle": (42, 54, 30), "Ring": (46, 56, 30), "Pinky": (50, 58, 30)}, (6, -12, 24))
PUNHO = dedos({"Index": (52, 74, 40), "Middle": (58, 76, 40), "Ring": (62, 78, 40), "Pinky": (64, 78, 40)}, (-32, 40, 18))
SOLTA = dedos({"Index": (14, 24, 12), "Middle": (18, 28, 14), "Ring": (22, 30, 16), "Pinky": (26, 30, 16)}, (4, -6, 8))
ABERTA = dedos({"Index": (2, 8, 4), "Middle": (4, 10, 6), "Ring": (8, 14, 8), "Pinky": (12, 18, 10)}, (0, -8, 4))
SAIA_NA_MAO = dedos({k: tuple(1.5 * x for x in v) for k, v in PZ.NA_CORRENTE.items()}, (8, -10, 20))
MOLE = dedos({"Index": (7, 13, 8), "Middle": (9, 14, 8), "Ring": (9, 15, 9), "Pinky": (8, 14, 9)}, (2, -4, 4))
FERRO, D0 = PZ.FERRO, PZ.D_VARA
PARADO = dict(quadril=(0, .004, -.006), sp1=(-1, 0, 0), sp2=(-1, 0, 0), pesc=(1, 0, 0), cabeca=(1, 0, 0), ombL=(0, 3, 0), ombR=(0, -3, 0),
              peL=(.130, -.010), peR=(-.130, .004), girL=12, girR=14, pegaR=1150, pegaL=850, livreL=1, mao_pesoL=1, mao_deL=NA_CORRENTE, segue=0)
VEL = {"walk-loop": .75, "run-loop": 1.77}
ANDA = dict(ar=.945, k=dict(atrito=15., amassa=30., toca=120000., chao=220000., piso=.015, escala_armado=.8))              # lã pesada; a barra vive perto do chão e não pode colar nele
SAIA, PERNAS = ["garnacha_saia"], ["meia_E", "meia_D", "sapato_E", "sapato_D"]
LADO = {"E": "Left", "D": "Right"}
LIVRE = {}
RASCUNHO = "SEM_PANO" in os.environ
A.VISTA = {**A.VISTA, "alto": (20, 42)}                                          # a câmera do jogo está a 42°
A.GIFS = [*A.GIFS, ("hit", "alto")]


# ==========================================================================
# Vara: poses-chave
# ==========================================================================
def eixos_da_vara(d, braco=(0, -1, 0)):
    z = A.nrm(np.asarray(d, float))
    y = np.asarray(braco, float)
    y = A.nrm(y - z * (y @ z))
    return np.stack([np.cross(y, z), y, z], -1)


def no_chao(d, ferro=FERRO, s=1150.):
    """Palma a `s` com o ferro apoiado em `ferro`."""
    d = A.nrm(np.asarray(d, float))
    return tuple(np.asarray(ferro, float) + d * s / 1000), tuple(d)


def vara(C, *ks):
    """(quadro, palma direita (m), da ponta para a cabeça de ferro, para onde vai o braço de ferro). None = parado. Escreva `pegaR` antes: a mão corre na haste por ela."""
    pq, pp = C.padrao["arma_q"], C.padrao["arma_p"]
    R0 = A.de_quat(pq)
    qs, ps, ant = [], [], pq
    for k in ks:
        q = pq if k[1] is None else quat(eixos_da_vara(k[2], k[3] if len(k) > 3 else (0, -1, 0))[None])[0]
        q = -q if q @ ant < 0 else q
        ant = q
        qs.append((k[0], q)), ps.append((k[0], R0 @ pega(1150)[0] + pp if k[1] is None else np.array(k[1], float)))
    C.chaves("arma_q", *qs), C.chaves("arma_p", *ps)
    C["arma_p"] = C["arma_p"] - vez(A.de_quat(C["arma_q"]), pega(C["pegaR"][:, 0]))


def esquerda(C, *ks):
    """1 = mão fora da vara. Chaves (quadro, valor)."""
    C["livreL"] = C.curva(*ks)[:, None]
    C["mao_pesoL"] = C["livreL"].copy()


def troca(C, *ks, k="R"):
    """A mão abre, dá meia-volta em volta da haste e fecha com o polegar para o outro lado. ks: (abre, fora, volta, fecha, sentido novo); a outra mão segura a vara entretanto."""
    q = np.arange(1, C.T + 1)
    w, v = np.zeros(C.T), np.zeros(C.T)
    for a, b, d, e, s in ks:
        w = np.maximum(w, suave(a, b, q) * (1 - suave(d, e, q)))
        v = np.where(q >= math.ceil((b + d) / 2), s, v)
    C["livre" + k], C["vira" + k], C["mao_peso" + k] = w[:, None], v[:, None], .85 * w[:, None]
    C["mao_de" + k] = np.tile(np.array(ABERTA, float), (C.T, 1))


def com_o_peito(c, C, w=None):
    """A mão esquerda, escrita como se o tronco estivesse parado, vai com o peito (`w` (T,): quanto)."""
    w = np.ones(C.T) if w is None else w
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
# Pedra: pêndulo na ponta do braço de ferro
# ==========================================================================
L_PEDRA, R_PEDRA = .235, .097
PIVO1, PIVO2 = np.array(PR.PIVO_1, float) / 1000, PR.PIVO_2 / 1000


def base_extra(c):
    """A vara e a pedra no referencial de quem as fez, na T-pose."""
    return {"arma0": np.array(c.vara0), "pedra1": np.array(c.pedra0[0]), "pedra2": np.array(c.pedra0[1])}


def haste(c):
    """A vara, no descanso do osso, para a saia não a atravessar."""
    a, b = A.apl(c.m.rest["sec_arma"][None], pega((30, 1900)))[0]
    return ("sec_arma", a, b, .030)


def pedra(c, M, C):
    """Corrente e pedra: peso num fio, com a haste, o tronco e a cabeça no caminho. `C.pedra`: dict(ciclo, amort (1/s), puxa, vira (graus em volta da corrente), sai, chao)."""
    k = dict(ciclo=False, amort=2.2, puxa=None, vira=None, sai=10, chao=None, teto=72., fim=None)
    k.update(getattr(C, "pedra", {}))
    T, q, m = C.T, np.arange(C.T), c.m
    Ma = M["sec_arma"] @ m.rest["sec_arma"]
    R = Ma[:, :3, :3]
    piv = A.apl(Ma, PIVO1)[:, 0]
    pt = lambda o, x: A.apl(M[P + o], np.asarray(x, float))[:, 0]  # noqa: E731
    h = lambda s: A.apl(Ma, pega(s)[0])[:, 0]  # noqa: E731
    cab = m.cab
    corpo = [(h(0), h(2050), .026), (pt("Spine1", cab[P + "Spine1"]), pt("Spine2", cab[P + "Neck"] - [0, 0, .12]), .20), (pt("Head", cab[P + "Head"] + [0, -.01, .02]), pt("Head", cab[P + "Head"] + [0, -.01, .14]), .11)]
    if k["ciclo"]:
        ini = None
    else:
        d, v = c.pedra_idle
        ini = (d[0], v[0])
    d = PD.pendular(piv, L_PEDRA, ciclo=k["ciclo"], amort=k["amort"], corpo=corpo, raio=R_PEDRA, comp=.30, ini=ini, puxa=k["puxa"], chao=k["chao"], raio_chao=.09, lim=(np.tile([0, 0, -1.], (T, 1)), k["teto"]))
    vel = PD.pendular.vel
    if k["ciclo"] and not hasattr(c, "pedra_idle"):
        c.pedra_idle, c.pedra_vira = (d, vel), k["vira"]
    elif not k["ciclo"] and k["vira"] is None:                                   # sai do giro que ela tem no parado e volta a ele
        n = len(c.pedra_vira) - 1
        k["vira"] = c.pedra_vira[np.where(q < T / 2, q % n, (q - (T - 1)) % n)]
    if not k["ciclo"] and k["sai"]:
        di = c.pedra_idle[0]
        w = suave(T - 1 - k["sai"], T - 1, q)[:, None]
        d = A.nrm(d * (1 - w) + di[(q - (T - 1)) % (len(di) - 1)] * w)
    d2 = np.stack([np.interp(q - 1.2, q, d[:, i]) for i in range(3)], 1) if not k["ciclo"] else np.stack([np.interp((q - 1.2) % (T - 1), q, d[:, i]) for i in range(3)], 1)
    d2 = A.nrm(d2)
    E = R @ PD.giro_minimo(np.array([0, 0, -1.]), vez(tr(R), d))
    G = PD.giro_minimo(d, d2)
    if k["vira"] is not None:
        G = G @ A.eixo_ang(d, k["vira"])
    if k["fim"]:                                                                 # caída: a corrente deita-se e a pedra fica de lado, com o fundo raspado à vista
        w = suave(*k["fim"], q + 1)
        E1, B = _pedra_no_chao(c, piv[-1])
        E, G, d = A.slerp(E, np.broadcast_to(E1, E.shape), w), None, None
        F2 = A.slerp(PD.giro_minimo(E[:, :, 2], -d2) @ E, np.broadcast_to(B, E.shape), w)
        M["sec_pedra_1"] = A.afim(E, piv) @ np.linalg.inv(c.base["pedra1"])
        M["sec_pedra_2"] = A.afim(F2, piv + E[:, :, 2] * PIVO2) @ np.linalg.inv(c.base["pedra2"])
        _pedra_no_piso(c, M, w)
        return
    M["sec_pedra_1"] = A.afim(E, piv) @ np.linalg.inv(c.base["pedra1"])
    M["sec_pedra_2"] = A.afim(G @ E, piv + d * -PIVO2) @ np.linalg.inv(c.base["pedra2"])
    C.pendura = d


def _pedra_no_chao(c, piv):
    """Eixos da corrente e da pedra em repouso, com o ponto mais baixo da pedra no chão."""
    uni = lambda v: A.nrm(np.asarray(v, float))  # noqa: E731
    f = lambda z: np.stack([uni(np.cross([0, 0, 1.], z)), np.cross(z, uni(np.cross([0, 0, 1.], z))), z], 1)  # noqa: E731
    B = f(uni((.45, .85, -.28)))
    v = [A.apl(np.linalg.inv(c.base["pedra2"])[None], m.V[m.verts("pedra")])[0] for m in (c.m, c.leve)]
    baixo = min((x @ B.T)[:, 2].min() for x in v)
    z = np.clip((piv[2] + baixo - .001) / -PIVO2, .05, .98)                      # quanto a corrente tem de descer para a pedra tocar
    h = uni((.55, .60, 0)) * math.sqrt(1 - z * z)
    return f(np.array([h[0], h[1], z])), B


def _pedra_no_piso(c, M, w):
    """No caminho até o repouso, a pedra que entraria no chão sobe (e a corrente com ela)."""
    z = np.min([m.pele_lote(M, m.verts("pedra", "corrente_curta"))[..., 2].min(1) for m in (c.m, c.leve)], 0)
    sobe = A.envelope(np.maximum(-z, 0), 1, .7)
    for o in ("sec_pedra_1", "sec_pedra_2"):
        M[o][:, 2, 3] += sobe


def montado(c, M, C):
    if hasattr(C, "solto"):                                                      # no fim da queda os braços vão pelas juntas
        AR.aplicar(c, M, C)
    pedra(c, M, C)
    if hasattr(C, "depois"):
        C.depois(c, M, C)
    M["sec_medalha"] = M[P + "Spine2"].copy()
    for e, l in LADO.items():
        M["sec_manga_" + e] = _prumo(c, M, e, np.zeros(C.T), np.zeros(C.T), np.zeros(C.T))


# ==========================================================================
# Folhas das mangas e medalha, depois da saia
# ==========================================================================
def _rumo(M):
    """(T,) para que lado o peito está virado (graus)."""
    S = M[P + "Spine2"]
    return np.degrees(np.unwrap(np.arctan2(S[:, 1, 0] - S[:, 0, 1], S[:, 0, 0] + S[:, 1, 1])))


def _prumo(c, M, e, g, t, a):
    """Folha a prumo, virada com o peito: `g` graus a mais em volta da vertical, `t` para trás, `a` para fora."""
    o, l, s = "sec_manga_" + e, LADO[e], 1 if e == "E" else -1
    y = _rumo(M)
    Z = A.eixo_ang((0, 0, 1), y)
    R = A.eixo_ang(vez(Z, np.array([0, -1., 0])), s * a) @ A.eixo_ang(vez(Z, np.array([1., 0, 0])), t) @ A.eixo_ang((0, 0, 1), y + g)
    p = A.apl(M[P + l + "Arm"], c.m.cab[o])[:, 0]
    return A.afim(R, p - vez(R, c.m.cab[o]))


class _Dobra:
    """Quanto a manga vinca (cm de aresta virada sobre si), para muitos giros de uma vez: a conta de pose._dobra."""

    def __init__(self, m, e):
        self.o, l = "sec_manga_" + e, LADO[e]
        f = m.tris("manga_" + e, "garnacha_ombros")
        w = m.W[:, m.ossos.index(self.o)] + m.W[:, m.ossos.index(P + l + "Arm")] > .05
        f = f[w[f].any(1)]
        self.v = np.unique(f)
        mapa = np.zeros(len(m.V), int)
        mapa[self.v] = np.arange(len(self.v))
        self.f, self.m = mapa[f], m
        _, nome = np.unique(np.round(m.V[self.v], 5), axis=0, return_inverse=True)
        nome, ar = nome.ravel(), {}
        for i, t in enumerate(self.f):
            for a, b in zip(t, np.roll(t, -1)):
                ar.setdefault((min(nome[a], nome[b]), max(nome[a], nome[b])), []).append((i, a, b))
        ar = [x for x in ar.values() if len(x) == 2]
        self.ar = np.array([(x[0][0], x[1][0]) for x in ar])
        X_ = m.V[self.v]
        self.L = np.array([np.linalg.norm(X_[x[0][1]] - X_[x[0][2]]) for x in ar])

    def __call__(self, M, G):
        """M: ossos (T, 4, 4), sem a manga; G (T, n, 4, 4): candidatos do osso da manga -> (T, n) cm."""
        m, i = self.m, self.m.ossos.index(self.o)
        W = m.W[self.v].copy()
        wm = W[:, i].copy()
        W[:, i] = 0
        B = m.pele_lote(M, V=m.V[self.v], W=W)
        out = np.zeros(G.shape[:2])
        for n in range(G.shape[1]):
            V = B + wm[None, :, None] * (np.einsum("tij,nj->tni", G[:, n, :3, :3], m.V[self.v]) + G[:, n, None, :3, 3])
            a, b, c = (V[:, self.f[:, k]] for k in range(3))
            N = A.nrm(np.cross(b - a, c - a))
            out[:, n] = (self.L * np.maximum(0, .2 - (N[:, self.ar[:, 0]] * N[:, self.ar[:, 1]]).sum(-1))).sum(1) * 100
        return out


GIROS = np.arange(-64., 65., 8.)


def _giro_da_folha(c, M, e, t, a, ciclo, alvo, puxa=.03):
    """(T,) o giro em volta da vertical que menos vinca a cava, com caminho liso no tempo (programação dinâmica). `alvo`: para onde puxa, e `puxa`: quanto."""
    if not hasattr(c, "_dobra"):
        c._dobra = {(v, e_): _Dobra(m, e_) for v, m in (("cheia", c.m),) for e_ in "ED"}
    T = len(t)
    G = np.stack([_prumo(c, M, e, np.full(T, g), t, a) for g in GIROS], 1)
    J = c._dobra["cheia", e](M, G) + puxa * abs(GIROS[None] - alvo[:, None])
    pulo = ((GIROS[:, None] - GIROS[None]) / 8) ** 2 * 1.2
    if ciclo:
        i = int(J.sum(0).argmin())                                                # num ciclo o braço quase não roda: um giro só
        return np.full(T, GIROS[i])
    tot, de = J[0] + 1e3 * (GIROS != GIROS[abs(GIROS - alvo[0]).argmin()]), []
    for q in range(1, T):
        x = tot[None] + pulo
        i = x.argmin(1)
        de.append(i)
        tot = J[q] + x[np.arange(len(GIROS)), i]
    cam = [int(tot.argmin())]
    for i in de[::-1]:
        cam.append(int(i[cam[-1]]))
    return A.gauss(GIROS[cam[::-1]], 1.6)


def _bvh(m, V, *pecas, cond=None):
    f = m.tris(*pecas)
    if cond is not None:
        f = f[cond[f].all(1)]
    u = np.unique(f)
    mapa = np.zeros(len(m.V), int)
    mapa[u] = np.arange(len(u))
    return BVHTree.FromPolygons(V[u].tolist(), mapa[f].tolist())


def _atras(c, M, e, g, t, a, teto=52., folga=.012):
    """Graus a mais para trás até a folha passar por trás do cotovelo e do antebraço (a conta de pose.atras_do_cotovelo), por quadro."""
    m, o, T = c.m, "sec_manga_" + e, len(g)
    solto = m.W[:, m.ossos.index(o)] > .5
    b = m.verts("cota_" + e)
    b = b[abs(m.V[b][:, 0]) > .40]
    b = b[:: max(1, len(b) // 160)]
    v = m.verts("manga_forro_" + e)
    B = m.pele_lote(M, b)
    y = np.radians(_rumo(M))
    mais = np.zeros(T)
    feito = np.zeros(T, bool)
    for volta in range(9):
        N = {**M, o: _prumo(c, M, e, g, t + mais, a)}
        F = m.pele_lote(N, v)
        cab = A.apl(N[o], m.cab[o])[:, 0]
        for q in np.nonzero(~feito)[0]:
            V = np.zeros((len(m.V), 3))
            V[v] = F[q]
            arv = _bvh(m, V, "manga_forro_" + e, cond=solto)
            tras = np.array([-math.sin(y[q]), math.cos(y[q]), 0.])
            falta = 0.
            for x in B[q]:
                h = arv.ray_cast(Vector(x + tras * folga), Vector(-tras), .16)
                if h[0] is not None:
                    falta = max(falta, h[3] / max(.08, cab[q][2] - x[2]))
            if falta < .01 or t[q] + mais[q] >= teto:
                feito[q] = True
            else:
                mais[q] = min(mais[q] + np.degrees(falta) * .7 + .5, teto - t[q])
        if feito.all():
            break
    return mais


def _fora(c, M, e, g, t, a, folga=.006, teto=26.):
    """Graus a mais para fora até a folha sair de dentro da saia, por quadro."""
    m, o, T = c.m, "sec_manga_" + e, len(g)
    solto = m.W[:, m.ossos.index(o)] > .5
    v = m.verts("manga_forro_" + e)
    v = v[solto[v]]
    u = m.verts("garnacha_saia")
    S = m.pele_lote(M, u)
    mais, feito, arv = np.zeros(T), np.zeros(T, bool), {}
    for volta in range(7):
        F = m.pele_lote({**M, o: _prumo(c, M, e, g, t, a + mais)}, v)
        cab = A.apl(M[P + LADO[e] + "Arm"], m.cab[o])[:, 0]
        for q in np.nonzero(~feito)[0]:
            if q not in arv:
                V = np.zeros((len(m.V), 3))
                V[u] = S[q]
                arv[q] = _bvh(m, V, "garnacha_saia")
            falta = 0.
            for x in F[q]:
                h = arv[q].find_nearest(Vector(x), .10)
                if h[0] is not None:
                    d = (Vector(x) - h[0]).dot(h[1])
                    if d < folga and (d > 0 or -d > .6 * h[3]):
                        falta = max(falta, (folga - d) / max(.12, cab[q][2] - x[2]))
            if falta < .006 or mais[q] >= teto:
                feito[q] = True
            else:
                mais[q] = min(mais[q] + np.degrees(falta) * .8 + .3, teto)
        if feito.all():
            break
    return mais


def _da_vara(c, M, e, g, t, a):
    """A vara que passa pelo sítio da folha empurra-a: o menor desvio (para trás ou para fora) que a livra, liso no tempo."""
    m, o, T = c.m, "sec_manga_" + e, len(g)
    v, h = m.verts("manga_" + e, "manga_fita_" + e, "manga_forro_" + e), m.verts("vara")
    H = m.pele_lote(M, h)
    grade = np.array([(x, y) for x in range(-24, 57, 8) for y in range(-16, 9, 8)], float)
    arv = []
    for q in range(T):
        V = np.zeros((len(m.V), 3))
        V[h] = H[q]
        arv.append(_bvh(m, V, "vara"))
    J = .6 * np.abs(grade).sum(1) + np.zeros((T, 1))
    for k, (x, y) in enumerate(grade):
        F = m.pele_lote({**M, o: _prumo(c, M, e, g, t + x, a + y)}, v)
        J[:, k] += 40. * ((t + x < -34) | (a + y > 50))
        for q in range(T):
            if np.linalg.norm(F[q].mean(0) - H[q].mean(0)) < 1.6:
                V = np.zeros((len(m.V), 3))
                V[v] = F[q]
                J[q, k] += 60. * bool(arv[q].overlap(_bvh(m, V, "manga_" + e, "manga_fita_" + e, "manga_forro_" + e)))
    passo = np.abs(grade[:, None] - grade[None]).sum(2)
    passo = 1.0 * passo + .10 * passo ** 2                                        # um caminho só, sem saltar de um lado da vara para o outro
    tot, de = J[0] + 1e3 * (np.abs(grade).sum(1) > 0), []
    for q in range(1, T):
        z = tot[None] + passo
        i = z.argmin(1)
        de.append(i)
        tot = J[q] + z[np.arange(len(grade)), i]
    cam = [int(tot.argmin())]
    for i in de[::-1]:
        cam.append(int(i[cam[-1]]))
    cam = np.array(cam[::-1])
    D = grade[cam]
    if np.abs(D).any():
        print("   vara na folha:", {q + 1: (*D[q].astype(int).tolist(), "corta" if J[q, cam[q]] >= 60 else "") for q in np.nonzero(np.abs(D).sum(1))[0].tolist()})
    D = A.gauss(D, 1.1)
    return t + D[:, 0], a + D[:, 1]


def _medalha(c, M, ciclo, sai, entra):
    """O arco da frente pende a prumo e pousa no peito sem entrar mais que 3 mm: pêndulo curto, com o pano por trás."""
    m, o, T, q = c.m, "sec_medalha", len(M[P + "Hips"]), np.arange(len(M[P + "Hips"]))
    S = M[P + "Spine2"]
    piv = A.apl(S, m.cab[o])[:, 0]
    ini = None if ciclo else c.med_idle[1]
    d = PD.pendular(piv, .16, ciclo=ciclo, amort=5., ini=ini, corpo=())
    vel = PD.pendular.vel
    loc = vez(tr(S[:, :3, :3]), d)
    cai = np.degrees(np.arctan2(-loc[:, 1], -loc[:, 2]))                           # + = para fora do peito
    v = m.verts("corrente_de_oficio")
    v = v[(m.W[v][:, m.ossos.index(o)] > .9) & (m.V[v][:, 2] < 1.45)]
    u = m.verts("garnacha_ombros", "garnacha_saia")
    B = m.pele_lote(M, u)
    pre = np.zeros(T)
    for t in range(T):
        V = np.zeros((len(m.V), 3))
        V[u] = B[t]
        arv = _bvh(m, V, "garnacha_ombros", "garnacha_saia")
        fr = S[t, :3, :3] @ np.array([0, -1., 0])
        g = 0.
        for volta in range(8):
            R = S[t, :3, :3] @ A.eixo_ang((1, 0, 0), np.array([-g]))[0]
            X_ = (m.V[v] - m.cab[o]) @ R.T + piv[t]
            ent, ala = -1., .2
            for x in X_[::3]:
                h = arv.ray_cast(Vector(x + fr * .10), Vector(-fr), .22)
                if h[0] is not None and (np.array(h[0]) - x) @ fr > ent:
                    ent, ala = (np.array(h[0]) - x) @ fr, max(.05, piv[t][2] - x[2])
            passo = np.degrees((ent - .0030) / ala)
            if abs(passo) < .2 or g + passo < -12:
                break
            g += passo * .9
        pre[t] = g
    th = np.maximum(A.gauss(np.minimum(cai, 40.), .7, ciclo), A.envelope(pre, 1, 1.0, ciclo) if ciclo else pre)
    th = np.maximum(A.gauss(th, .7, ciclo), pre)
    if ciclo and not hasattr(c, "med_idle"):
        c.med_idle = (th, (d[0], vel[0]))
    if not ciclo:
        a = c.med_idle[0]
        n = len(a) - 1
        w = suave(0, entra, q) * (1 - suave(T - 1 - sai, T - 1, q) if sai else 1)
        th = th * w + a[np.where(q < T / 2, q % n, (q - (T - 1)) % n)] * (1 - w)
    M[o] = S @ A.em_volta(A.eixo_ang((1, 0, 0), -th), m.cab[o])
    return th


FOLHA_PARADA = {"E": 0., "D": 0.}


def _folha_pousa(c, M, e):
    """No último quadro: que giro, preso ao peito, deixa a folha deitada, o mais baixo que o chão e o corpo deixam. (3, 3) no referencial do peito."""
    from scipy.optimize import minimize
    o, l, dd = "sec_manga_" + e, LADO[e], []
    N = {k: x[-1:] for k, x in M.items()}
    S = N[P + "Spine2"][0, :3, :3]
    piv = A.apl(N[P + l + "Arm"], c.m.cab[o])[0, 0]
    for m in (c.m, c.leve):
        i = m.verts("manga_" + e, "manga_fita_" + e, "manga_forro_" + e)
        w = m.W[i, m.ossos.index(o)]
        i, w = i[w > .05], w[w > .05]
        W = m.W[i].copy()
        W[:, m.ossos.index(o)] = 0
        Z = m.pele_lote(N, np.arange(len(m.V)))[0]
        dd.append((m.pele_lote(N, V=m.V[i], W=W)[0], m.V[i] - c.m.cab[o], w, BVHTree.FromPolygons(Z.tolist(), m.tris("garnacha_ombros", "garnacha_saia", "cota_" + e).tolist())))

    desce, gira = (45, .15) if e == "E" else (20, .6)                             # a de cima escorrega pelas costas até ao chão; a de baixo fica debaixo do braço

    def f(x, tudo=False):
        G = S @ A.rot(np.array([x]) * 20)[0]
        j, pior = 0., [0., 0.]
        for B, X_, w, arv in dd:
            Y = B + w[:, None] * (X_ @ G.T + piv)
            z = Y[:, 2]
            ent = np.array([max(.004 - (Vector(y) - h[0]).dot(h[1]), 0) if h[0] is not None and (Vector(y) - h[0]).dot(h[1]) > -.09 else 0. for y in Y[w > .5].tolist() for h in [arv.find_nearest(Vector(y), .10)]])
            j += (np.maximum(.004 - z, 0) / .004).__pow__(2).mean() * 60 + (ent / .006).__pow__(2).mean() * 6 + (w * z).sum() / w.sum() * desce
            pior = [max(pior[0], .004 - z.min()), max(pior[1], ent.max() if len(ent) else 0)]
        return (j + gira * (np.asarray(x) ** 2).sum() + 5 * (np.maximum(abs(np.asarray(x)) - 3, 0) ** 2).sum()) if not tudo else pior
    r = min((minimize(f, x0, method="Powell", options=dict(maxiter=8, xtol=.02, ftol=1e-3)) for x0 in ((0, 0, 0), (1.2, 0, 0), (-1.2, 0, 0), (0, 1.2, 0), (0, -1.2, 0))), key=lambda r: r.fun)
    print("   folha %s deita: giros %s; no chão %.1f, no corpo %.1f mm" % (e, np.round(r.x * 20).tolist(), *(1000 * v for v in f(r.x, True))))
    return A.rot(np.array([r.x]) * 20)[0]


def fecha(c, M, rel=None, C=None, ciclo=False, sai=0, entra=4, deita=None):
    """Depois da saia: medalha e folhas das mangas. `deita` = {lado: (de, ate)}: na `death`, os quadros em que as folhas deixam de pender do ombro e pousam."""
    if RASCUNHO:
        return M, rel
    T = len(M[P + "Hips"])
    q = np.arange(T)
    med = _medalha(c, M, ciclo, sai, entra)
    novo = ciclo and not hasattr(c, "folha_idle")
    if novo:
        c.folha_idle, c.folha_ini = {}, {}
    vol = {"medalha": (round(float(med.min()), 1), round(float(med.max()), 1))}
    for e, l in LADO.items():
        o, s = "sec_manga_" + e, 1 if e == "E" else -1
        piv = A.apl(M[P + l + "Arm"], c.m.cab[o])[:, 0]
        d = PD.pendular(piv, .34, ciclo=ciclo, amort=4.5, ini=None if ciclo else c.folha_ini[e], vento=getattr(C, "vento", None))
        vel = PD.pendular.vel
        y = np.radians(_rumo(M))
        tras, lat = np.c_[-np.sin(y), np.cos(y), 0 * y], np.c_[np.cos(y), np.sin(y), 0 * y]
        t = np.degrees(np.arctan2((d * tras).sum(1), -d[:, 2]))
        a = np.degrees(np.arctan2((d * lat).sum(1) * s, -d[:, 2]))
        t, a = np.clip(t, -10, 28), np.clip(a, -6, 18)
        t, a = (x * getattr(C, "folha_pesa", {}).get(e, 1.) for x in (t, a))      # quanto do balanço a folha toma: menos onde o braço, para fora, a vincaria na cava
        if not ciclo:                                                            # quando o corpo estaca, o pêndulo inverte num quadro: o pano demora mais
            t, a = (A.gauss(x, 1.4) for x in (t, a))
        alvo, puxa = np.full(T, FOLHA_PARADA[e]), getattr(C, "folha_puxa", {}).get(e, .03)
        g = _giro_da_folha(c, M, e, t, a, ciclo, alvo, puxa)
        for volta in range(2):
            t = t + A.envelope(_atras(c, M, e, g, t, a), 2, 1.2, ciclo)
            a = a + A.envelope(_fora(c, M, e, g, t, a), 2, 1.2, ciclo)
            if ciclo:
                break
            g = _giro_da_folha(c, M, e, t, a, ciclo, alvo, puxa)
        t, a = np.minimum(t, 40.), np.minimum(a, 26.)
        k_ = np.minimum(1, 34. / np.maximum(np.hypot(t, a), 1))
        t, a = t * k_, a * k_                                                    # mais do que isto é bandeira, não é pano
        if e == "D" and not ciclo:
            t, a = _da_vara(c, M, e, g, t, a)
        if novo:
            c.folha_idle[e], c.folha_ini[e] = (g, t, a), (d[0], vel[0])
        if not ciclo:
            n = len(c.folha_idle[e][0]) - 1
            j = np.where(q < T / 2, q % n, (q - (T - 1)) % n)
            w = suave(0, entra, q) * (1 - suave(T - 1 - sai, T - 1, q) if sai else 1)
            g, t, a = (x * w + i[j] * (1 - w) for x, i in zip((g, t, a), c.folha_idle[e]))
        M[o] = _prumo(c, M, e, g, t, a)
        if deita:
            w = suave(*deita[e], q + 1)
            R = A.slerp(M[o][:, :3, :3], M[P + "Spine2"][:, :3, :3] @ _folha_pousa(c, M, e), w)
            M[o] = A.afim(R, piv - vez(R, c.m.cab[o]))
            m = c.m
            i = m.verts("manga_" + e, "manga_fita_" + e, "manga_forro_" + e)
            i = i[m.W[i, m.ossos.index(o)] > .3]
            Xf, wf = m.V[i], m.W[i, m.ossos.index(o)]
            W = m.W[i].copy()
            W[:, m.ossos.index(o)] = 0
            B = m.pele_lote(M, V=Xf, W=W)
            baixo = lambda t, R_: B[t] + wf[:, None] * ((Xf - m.cab[o]) @ R_.T + piv[t])  # noqa: E731
            rumo = (baixo(T - 1, R[-1]) - piv[-1]).mean(0) * [1, 1, 0]                # levanta-se sempre para o lado em que vai ficar
            for volta in range(2):                                               # no caminho, o que tocaria o chão levanta-se dele
                for t_ in np.nonzero(w < 1)[0]:
                    for passo in range(40):
                        Y = baixo(t_, R[t_])
                        k = Y[:, 2].argmin()
                        falta = .002 - Y[k, 2]
                        if falta < .001:
                            break
                        h = A.nrm(rumo) * max(.06, float((Y[k] - piv[t_]) @ A.nrm(rumo)))
                        g_ = min(12., np.degrees(falta / np.linalg.norm(h)) + .3)
                        R[t_] = A.eixo_ang(np.cross(h, [0, 0, 1.])[None] / np.linalg.norm(h), np.array([g_]))[0] @ R[t_]
                if volta == 0:
                    R = A.slerp(R, A.de_quat(A.gauss(quat(R), 1.2)), (w > 0) * (w < 1) * 1.0)
            M[o] = A.afim(R, piv - vez(R, c.m.cab[o]))
        vol["folha " + e] = dict(giro=(round(float(g.min())), round(float(g.max()))), tras=(round(float(t.min())), round(float(t.max()))), fora=(round(float(a.min())), round(float(a.max()))))
    print("   pende:", vol)
    return M, rel


# ==========================================================================
# Ações
# ==========================================================================
def fim(c, C, nome, saia=None, **kw):
    """Remata uma ação que volta ao idle-loop: pernas, mão no peito, braços, saia, medalha e folhas."""
    chega(c, C)
    LIVRE[nome] = {"Left": C["livreL"][:, 0].copy(), "Right": C["livreR"][:, 0].copy()}
    com_o_peito(c, C, getattr(C, "peito", None))
    k = dict(entra=3, sai=5, sai_panos=8, entra_panos=3, humano=4, liso=8, lat=(-60, 90), solto=np.array([110., 12, 70]), dobra=46, largo="LR", saia=saia or ANDA)
    k.update(kw)
    k["saia"] = dict(k["saia"], bastao=haste(c))
    M, rel = c.acao(C, **k)
    return fecha(c, M, rel, C, sai=max(k["sai_panos"], 0), entra=k["entra_panos"] + 1)


def idle(c):
    """Quase imóvel, posto no meio do largo: só o peito enche. Do 50 ao 78 a mão desce da corrente, endireita a medalha com dois dedos e os olhos vão com ela."""
    T = 120
    C = Canais(T, c.f.parado)
    z, ar = np.zeros(T), onda(T, (2, 1, -.22))
    C.soma("quadril", np.c_[onda(T, (1, .005, .05)), onda(T, (1, .003, .2)), -.0012 + .0012 * ar])
    C.soma("quadril_r", np.c_[-.2 * ar, onda(T, (1, -.5, .05)), onda(T, (1, .4, .1))])
    C.soma("sp0", np.c_[-.4 * ar, onda(T, (1, .3, .02)), z])
    C.soma("sp1", np.c_[-1.0 * onda(T, (2, 1, -.25)), onda(T, (1, .2, 0)), z])
    C.soma("sp2", np.c_[-.9 * onda(T, (2, 1, -.28)), z, onda(T, (1, -.4, .05))])
    C.soma("ombL", np.c_[z, -1.0 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, 1.0 * onda(T, (2, 1, -.30)), z])
    olha = C.curva((1, 0), (49, 0), (57, 1), (71, 1), (82, 0), (T, 0))
    C.soma("pesc", np.c_[.8 * onda(T, (2, 1, -.32)) + 9 * olha, z, onda(T, (1, 2.0, .1)) + 1.5 * olha])
    C.soma("cabeca", np.c_[.5 * onda(T, (2, 1, -.36)) + 14 * olha, z, onda(T, (1, 3.0, .08)) + 2 * olha])
    m = C.curva((1, 0), (50, 0), (57, 1), (71, 1), (79, 0), (T, 0))
    ajeita = C.curva((1, 0), (58, 0), (61, 1), (64, -.6), (67, .5), (70, 0), (T, 0))
    C["maoL"] = C["maoL"] + m[:, None] * np.array([-.028, -.022, -.040]) + ajeita[:, None] * np.array([.009, 0, .003]) + np.sin(np.pi * suave(50, 57, np.arange(1, T + 1)))[:, None] * np.array([0, -.014, 0]) + np.sin(np.pi * suave(71, 79, np.arange(1, T + 1)))[:, None] * np.array([0, -.014, 0])
    C["mao_deL"] = C["mao_deL"] * (1 - m[:, None]) + np.array(NA_MEDALHA) * m[:, None]
    com_o_peito(c, C)
    C.pedra = dict(ciclo=True, vira=onda(T, (1, 5., .1)))
    LIVRE["idle-loop"] = {"Left": np.ones(T), "Right": np.zeros(T)}
    return C


def _bacia_do_ciclo(c, C, faixa=(-.030, .012), boa=4., media=-.010):
    """Num ciclo, a altura da bacia de cada quadro: a perna de apoio quase direita, sem nunca esticar de todo, e o sobe e desce liso; nunca abaixo de `faixa`, que a barra vai ao chão."""
    from scipy.optimize import minimize
    T, z0 = C.T, C["quadril"].copy()
    g, J = np.arange(faixa[0], faixa[1] + 1e-6, .003), []
    for h in g:
        C["quadril"] = z0 + [0, 0, h]
        r = c.corpo(C)[2]
        j = 0.
        for l in ("Left", "Right"):
            j = j + (np.maximum(boa - r[l]["joelho"], 0) / 1.5) ** 2 + (r[l]["falta_pe"] / 1.0) ** 2 + (np.maximum(r[l]["perna"] - .996, 0) * 900) ** 2
        J.append(j + ((h - media) / .012) ** 2)
    J, t = np.array(J)[:, :-1], np.arange(T - 1)

    def f(x):
        x = np.clip(x, g[0], g[-1])
        i = np.clip(np.searchsorted(g, x) - 1, 0, len(g) - 2)
        u = (x - g[i]) / (g[i + 1] - g[i])
        y = np.roll(x, -1) - 2 * x + np.roll(x, 1)
        return (J[i, t] * (1 - u) + J[i + 1, t] * u).sum() + 1.5 * ((y / .0012) ** 2).sum()
    x = minimize(f, A.gauss(np.r_[g[J.argmin(0)], g[J.argmin(0)][:1]], 2., True)[:-1], method="L-BFGS-B", options=dict(maxiter=300, maxfun=60000)).x
    x = np.clip(x, g[0], g[-1])
    C["quadril"] = z0 + np.c_[np.zeros((T, 2)), np.r_[x, x[:1]]]
    r = c.corpo(C)[2]
    print("   bacia (mm):", np.round(C["quadril"][:, 2] * 1000).astype(int).tolist(), "falta pé %.1f %.1f" % (r["Left"]["falta_pe"].max(), r["Right"]["falta_pe"].max()), "joelho até %.0f" % r["Left"]["joelho"].max())


def andar(c):
    """Abre caminho: passo medido, cabeça nivelada, os ombros quase não rodam. A vara vai em pé, com o ferro a um palmo do chão, e a pedra vem atrás."""
    T = 36
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    passada(C, "R", 0, v, .62, .004, -.120, .046, 11, -20, -26, fora=9, abre=.008)
    passada(C, "L", .5, v, .62, .004, .120, .046, 11, -20, -26, fora=9, abre=.008)
    f = np.arange(T) / (T - 1)
    z = 0 * f
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               1 = um lado (direita no chão em .0-.6), 2 = cada passo
    C["quadril"] = np.c_[-.018 * k(1, .30), .002 * k(2, .1), z]
    C["quadril_r"] = np.c_[1 + .5 * k(2, .16), 1.8 * k(1, .27), 4.0 * k(1, .02)]
    C["sp0"] = np.c_[.2 + .5 * k(2, .20), -1.0 * k(1, .28), -2.6 * k(1, .05)]
    C["sp1"] = np.c_[-.6 + .7 * k(2, .24), -.9 * k(1, .30), -3.2 * k(1, .08)]
    C["sp2"] = np.c_[-.8 + .7 * k(2, .28), -.3 * k(1, .32), -2.6 * k(1, .11)]
    C["pesc"] = np.c_[.6 - .7 * k(2, .30), .3 * k(1, .34), 2.2 * k(1, .13)]
    C["cabeca"] = np.c_[-1 - .8 * k(2, .36), .3 * k(1, .38), 2.0 * k(1, .16)]
    C["ombR"] = np.c_[z, -4 - 1.0 * k(2, .30), 1.0 * k(1, .13)]
    d = A.nrm(np.c_[z - .08, -.020 - .035 * k(1, .10) + .012 * k(2, .30), z + 1])
    p = np.array(no_chao(D0)[0]) + np.c_[z - .012 + .004 * k(1, .3), .006 + .022 * k(1, .08), .062 + .010 * k(2, .24)]
    R = np.stack([eixos_da_vara(x) for x in d])
    C["arma_q"], C["arma_p"] = quat(R), p
    C["maoL"] = C["maoL"] + np.c_[z, z, .003 * k(2, .30)]
    com_o_peito(c, C)
    _bacia_do_ciclo(c, C)
    C.pedra = dict(ciclo=True, amort=1.4)
    C.vento = np.tile([0, .5, 0.], (T, 1))
    LIVRE["walk-loop"] = {"Left": np.ones(T), "Right": np.zeros(T)}
    M, rel = c.ciclo(C, vento=C.vento, saia=dict(ANDA, bastao=haste(c)), humano=4)
    return fecha(c, M, rel, C, ciclo=True)


def correr(c):
    """Não corre: apressa-se. Tronco a prumo, passo comprido e rente, a vara inclinada para a frente; a esquerda ergue um palmo da garnacha."""
    T = 24
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    passada(C, "R", 0, v, .46, -.004, -.110, .080, 9, -28, -40, fora=7, abre=.010)
    passada(C, "L", .5, v, .46, -.004, .110, .080, 9, -28, -40, fora=7, abre=.010)
    f = np.arange(T) / (T - 1)
    z = 0 * f
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.014 * k(1, .22), -.010 + .006 * k(2, .1), z]
    C["quadril_r"] = np.c_[3 + 1.0 * k(2, .18), 2.0 * k(1, .20), 6 * k(1, .02)]
    C["sp0"] = np.c_[1.6 + 1.0 * k(2, .24), -1.0 * k(1, .20), -3.4 * k(1, .05)]
    C["sp1"] = np.c_[1.4 + 1.2 * k(2, .30), -.9 * k(1, .23), -4.0 * k(1, .09)]
    C["sp2"] = np.c_[1.0 + 1.0 * k(2, .36), -.4 * k(1, .26), -3.2 * k(1, .13)]
    C["pesc"] = np.c_[-2 - 1.2 * k(2, .36), .4 * k(1, .3), 2.6 * k(1, .14)]
    C["cabeca"] = np.c_[-4 - 1.2 * k(2, .42), .4 * k(1, .34), 2.4 * k(1, .18)]
    C["ombR"] = np.c_[z, -4 - 1.6 * k(2, .30), 2.0 * k(1, .13)]
    d = A.nrm(np.c_[z - .05, -.26 - .045 * k(1, .12) + .025 * k(2, .32), z + .964])
    p = np.array([-.510, -.230, 1.178]) + np.c_[z, .035 * k(1, .10), .014 * k(2, .26)]
    C["arma_q"], C["arma_p"] = quat(np.stack([eixos_da_vara(x) for x in d])), p
    C["maoL"] = np.array([.315, -.270, 1.010]) + np.c_[z, -.016 * k(1, .52), .012 * k(2, .28)]
    C["dedL"], C["palL"] = np.tile(A.nrm(np.array([-.10, -.55, -.83])), (T, 1)), np.tile(A.nrm(np.array([-.80, .52, -.25])), (T, 1))
    C["mao_deL"] = np.tile(np.array(SAIA_NA_MAO, float), (T, 1))
    _bacia_do_ciclo(c, C, faixa=(-.034, .016), boa=6, media=-.006)
    C.pedra = dict(ciclo=True, amort=1.6)
    C.vento = np.tile([0, 2.0, 0.], (T, 1))
    LIVRE["run-loop"] = {"Left": np.ones(T), "Right": np.zeros(T)}
    M, rel = c.ciclo(C, vento=C.vento, saia=dict(ANDA, bastao=haste(c)), humano=4)
    return fecha(c, M, rel, C, ciclo=True)


def estocar(c):
    """attack: mede. Ergue o ferro, a vara deita com a ponta para o outro, o corpo abre para a direita, deita-se para trás e senta no pé de trás: é o aviso. A bacia arranca dois quadros
    antes dos braços, o pé esquerdo entra e a estocada vai reta ao peito, com o corpo todo atrás; a pedra, que ficou para trás, chega e empurra-o."""
    T = 44
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (-.010, .045, -.026)), (8, (-.030, .108, -.058)), (13, (-.034, .118, -.064)), (15.6, (-.035, .121, -.067)), (17.4, (-.026, .040, -.050)), (19, (-.008, -.120, -.044)), (20.6, (.004, -.236, -.060)), (22, (.005, -.252, -.068)), (24.5, (.004, -.248, -.066)), (30, (.000, -.170, -.046)), (37, (-.004, -.026, -.018)), (42, None), (T, None))
    C.chaves("quadril_r", (1, None), (4, (-1, 0, -7)), (8, (-4, 0, -17)), (15.6, (-5, 0, -20)), (17.4, (-2, 0, -14)), (19, (4, 0, -3)), (20.6, (9, 0, 1)), (24.5, (9, 0, 2)), (32, (4, 0, 0)), (41, None), (T, None))
    for n, g, w in (("sp0", 1.0, .9), ("sp1", 1.0, 1.0), ("sp2", .9, 1.1)):
        C.chaves(n, (1, None), (4, (-1.2 * g, 0, -3 * w)), (8, (-3.8 * g, 0, -8.0 * w)), (13, (-4.0 * g, 0, -8.8 * w)), (17.2, (-4.3 * g, 0, -9.4 * w)), (19.2, (1.5 * g, 0, -3 * w)), (20.8, (6.4 * g, 0, .4 * w)), (22, (7.1 * g, 0, 1.0 * w)), (24.5, (6.9 * g, 0, 1.0 * w)), (32, (2.6 * g, 0, 0)), (41, None), (T, None))
    C.chaves("pesc", (1, None), (3.6, (3, 0, 3)), (8, (5, 0, 18)), (17, (6, 0, 21)), (19.2, (0, 0, 6)), (20.8, (-7, 0, -2)), (24.5, (-7, 0, -3)), (33, (-2, 0, 0)), (41, None), (T, None))
    C.chaves("cabeca", (1, None), (3.6, (5, 0, 5)), (8, (6, 0, 24)), (17, (6, 0, 27)), (19.2, (-2, 0, 8)), (20.8, (-13, 0, -2)), (24.5, (-13, 0, -4)), (33, (-3, 0, 0)), (41, None), (T, None))
    C.chaves("ombR", (1, None), (8, (0, 2, -14)), (17, (0, 2, -16)), (19, (0, 0, 0)), (20.8, (0, -2, 14)), (24.5, (0, -2, 15)), (33, (0, -2, 4)), (41, None), (T, None))
    C.chaves("ombL", (1, None), (8, (0, 2, -12)), (17, (0, 2, -13)), (20.8, (0, 2, -4)), (24.5, (0, 2, -4)), (33, None), (T, None))
    x, y = PARADO["peR"]
    C.chaves("peR", (1, None), (2.4, None), (6.6, (x - .015, y + .140)), (27.5, (x - .015, y + .140)), (34.5, None), (T, None))
    C.chaves("girR", (1, None), (2.4, None), (6.6, 38), (17, 38), (21, 30), (27.5, 30), (34.5, None), (T, None))
    C.chaves("altR", (1, 0), (2.4, 0), (4.5, .034), (6.6, 0), (27.5, 0), (31, .040), (34.5, 0), (T, 0))
    C.chaves("incR", (1, 0), (2.4, 0), (4, -9), (6.4, 5), (7.4, 0), (17.6, 0), (20.6, -20), (24.5, -22), (27.5, -26), (31, -14), (34, 5), (35.4, 0), (T, 0))
    x, y = PARADO["peL"]
    C.chaves("peL", (1, None), (15.6, None), (19.8, (x - .010, y - .270)), (30.5, (x - .010, y - .270)), (37.5, None), (T, None))
    C.chaves("girL", (1, None), (15.6, None), (19.8, 5), (30.5, 5), (37.5, None), (T, None))
    C.chaves("altL", (1, 0), (15.6, 0), (17.6, .055), (19.8, 0), (30.5, 0), (34, .036), (37.5, 0), (T, 0))
    C.chaves("incL", (1, 0), (15, 0), (16.4, -10), (19, 14), (20.8, 0), (29.8, 0), (32.4, -12), (36.8, 5), (38.4, 0), (T, 0))
    C.chaves("pegaR", (1, None), (3, 1150), (7.4, 960), (9, 940), (29, 940), (36, 1150), (T, None))
    C.chaves("pegaL", (1, 860), (5, 800), (10, 430), (17.5, 430), (20.6, 590), (25, 590), (30, 700), (T, 700))
    f = (-1, 0, -.2)
    vara(C, (1, None), (2.6, (-.505, -.165, 1.185), (-.09, .10, .99)), (5, (-.445, -.070, 1.235), (-.17, .66, .73), (-.6, -.7, .4)), (7.2, (-.365, .120, 1.235), (-.21, .965, .16), f), (9, (-.350, .205, 1.215), (-.205, .976, -.070), f), (13, (-.352, .226, 1.212), (-.200, .976, -.080), f), (17.2, (-.354, .238, 1.210), (-.198, .977, -.084), f),
         (18.6, (-.330, .030, 1.215), (-.185, .977, -.095), f), (20.2, (-.288, -.350, 1.225), (-.070, .992, -.098), f), (21, (-.272, -.430, 1.230), (-.060, .993, -.098), f), (22, (-.268, -.452, 1.228), (-.060, .992, -.110), f), (23, (-.268, -.442, 1.231), (-.060, .993, -.094), f), (24.4, (-.268, -.446, 1.229), (-.060, .993, -.102), f),
         (28, (-.292, -.360, 1.240), (-.150, .985, -.06), f), (31, (-.330, -.230, 1.240), (-.19, .90, .39), (-.75, -.5, .2)), (34, (-.440, -.185, 1.235), (-.14, .40, .905), (-.3, -.9, .3)), (37.4, *no_chao((-.085, .035, .996), FERRO + [0, 0, .012])), (38.6, None), (T, None))
    esquerda(C, (1, 1), (3.4, 1), (7.2, 0), (30.8, 0), (34, 1), (T, 1))
    C.chaves("maoL", (1, None), (4, (-.10, -.36, 1.18)), (7, (-.26, -.34, 1.08)), (30.5, (-.20, -.50, 1.12)), (35, (.00, -.38, 1.22)), (40, None), (T, None))
    C.chaves("mao_deL", (1, None), (4, ABERTA), (36, ABERTA), (41, None), (T, None))
    C["soltaL"] = C.curva((1, 0), (3, 14), (5.6, 24), (7, 0), (30, 0), (31.6, 26), (38, 0), (T, 0))[:, None]
    C["soltaR"] = C.curva((1, 0), (2.6, 0), (4, 8), (8, 8), (9.6, 0), (25.4, 0), (27, 10), (36, 8), (37.4, 0), (T, 0))[:, None]
    C.chaves("maoR", (1, (-.44, .04, 1.23)), (6, (-.440, .05, 1.235)), (7.6, (-.270, .100, 1.340)), (9, (-.240, .185, 1.340)), (11, (-.360, .185, 1.250)), (26, (-.30, -.40, 1.235)), (28, (-.315, -.35, 1.235)), (30, (-.37, -.27, 1.235)), (T, (-.45, -.19, 1.25)))
    C.chaves("dedR", (1, (-.10, -.98, -.10)), (10, (-.10, -.98, -.10)), (20, (.15, -.97, -.10)), (T, (.15, -.97, -.10)))
    C.chaves("palR", (1, (.95, -.10, -.25)), (10, (.95, -.10, -.25)), (20, (.95, .15, -.25)), (T, (.95, .15, -.25)))
    troca(C, (6.4, 8.0, 8.4, 10.0, 1), (26.2, 28, 28.6, 30.4, 0))
    q = np.arange(1, T + 1)
    C.peito = 1 - suave(2, 5, q) * (1 - suave(36, 41, q))
    C.folha_puxa = {"D": .15}                                                    # sem isto a folha direita vira 38° ao recolher e estica-se como um tabuleiro
    return fim(c, C, "attack", lat={"Left": (-20, 34), "Right": (-60, 90)})


def apanhar(c):
    """hit: não recua. A pancada atira-lhe o peito para trás e para a direita, contra a vara, que se inclina com ele sobre o ferro cravado; o punho esquerdo salta da medalha.
    Do 5 em diante o peso cai para a frente e para os joelhos (9), o punho volta ao peito e ele endireita-se. Os pés e o ferro não saem do sítio; a pedra chega atrasada."""
    T = 18
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (2.2, (-.026, .046, -.007)), (3.8, (-.068, .100, -.025)), (4.8, (-.068, .100, -.046)), (8, (-.024, .040, -.062)), (10, (-.020, .032, -.058)), (14, (-.004, .008, -.016)), (16.4, None), (T, None))
    C.chaves("quadril_r", (1, None), (3.8, (0, -2, -6)), (4.8, (-1, -2, -6)), (8, (6, -1, -3)), (10, (5, -1, -3)), (14, (1, 0, -1)), (16.4, None), (T, None))
    for n, w in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (2.1, (-2.8 * w, -2.0 * w, -3 * w)), (3.7, (-6.0 * w, -1.8 * w, -5.0 * w)), (4.7, (-5.4 * w, -1.8 * w, -5.0 * w)), (8.3, (5.4 * w, -1.4 * w, -3.0 * w)), (10, (5.2 * w, -1.0 * w, -1.8 * w)), (14, (1.6 * w, 0, -.5 * w)), (16.4, None), (T, None))
    C.chaves("pesc", (1, None), (2.2, (11, 0, 0)), (3.8, (11, -3, -4)), (5, (7, -4, -4)), (8.2, (6, 0, 2)), (10.5, (2, 0, 3)), (14, None), (T, None))
    C.chaves("cabeca", (1, None), (2.2, (14, 0, -2)), (3.8, (11, -6, -9)), (5, (6, -6, -8)), (8.2, (4, 0, 3)), (10.5, (-4, 0, 5)), (14, (-1, 0, 1)), (16.4, None), (T, None))
    C.chaves("ombL", (1, None), (3.8, (0, -17, 0)), (6, (0, -14, 0)), (10, (0, -5, -5)), (15, None), (T, None))
    C.chaves("ombR", (1, None), (3.8, (0, 0, 12)), (6, (0, -1, 9)), (10, (0, -3, 0)), (15, None), (T, None))
    f = FERRO + [0, 0, .003]
    vara(C, (1, None), (2.3, *no_chao((-.128, .055, .985), f)), (3.9, *no_chao((-.212, .110, .965), f)), (4.9, *no_chao((-.208, .105, .965), f)), (7.8, *no_chao((-.120, .020, .990), f)), (10, *no_chao((-.112, .012, .990), f)), (14, *no_chao((-.080, -.002, .997))), (16, None), (T, None))
    C.chaves("maoL", (1, None), (2.2, (.300, -.300, 1.230)), (3.8, (.560, -.180, 1.180)), (4.9, (.560, -.170, 1.160)), (8.4, PZ.PALMA_E + [.060, -.075, -.050]), (10, PZ.PALMA_E + [.020, -.030, -.020]), (15, None), (T, None))
    C.chaves("dedL", (1, None), (2.4, (-.40, -.90, .10)), (4, (.25, -.85, -.45)), (4.6, (.25, -.85, -.45)), (7, (-.42, -.86, -.02)), (10.5, None), (T, None))
    C.chaves("palL", (1, None), (2.4, (-.80, .55, .15)), (4, (-.92, .05, -.38)), (4.6, (-.92, .05, -.38)), (7, (-.78, .60, .06)), (10.5, None), (T, None))
    C.chaves("mao_deL", (1, None), (3, PUNHO), (6.5, PUNHO), (10, FECHADA), (15.5, None), (T, None))
    C.pedra = dict(amort=3.2, sai=11, teto=50.)
    C.folha_pesa = {"D": .6 * suave(6, 10, np.arange(1, T + 1))}
    C.folha_puxa = {"E": .12, "D": .05}
    M, rel = fim(c, C, "hit", entra=2, sai=8, sai_panos=8, entra_panos=1)
    n, q = len(c.M_idle[P + "Hips"]) - 1, np.arange(T)                           # a pedra segue a corrente com atraso: os últimos quadros levam-na à do parado
    w, I = suave(T - 6, T - 1, q), c.M_idle["sec_pedra_2"][(q - (T - 1)) % n]
    g, h = M["sec_pedra_2"], A.slerp(M["sec_pedra_2"][:, :3, :3], I[:, :3, :3], w)
    o = c.base["pedra2"][:3, 3]
    M["sec_pedra_2"] = A.afim(h, A.apl(g, o)[:, 0] - vez(h, o))
    return M, rel


def avistar(c):
    """alert: vi-te, e já te pesei. A cabeça estala primeiro, com o corpo a recuar; logo o pé direito entra, o braço estende-se e a vara inclina-se para o inimigo com a pedra à altura da cara dele. A esquerda fecha-se na medalha."""
    T = 38
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (.004, .040, -.012)), (6, (.004, .038, -.018)), (12, (-.012, -.100, -.044)), (14.5, (-.012, -.092, -.040)), (24, (-.012, -.094, -.041)), (33, (-.003, -.004, -.012)), (36, None), (T, None))
    C.chaves("quadril_r", (1, None), (4, (-3, 0, 0)), (6, (-2, 0, 2)), (12, (4, 0, 9)), (24, (4, 0, 9)), (34, None), (T, None))
    for n, w in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (4, (-4 * w, 0, 0)), (6.5, (-3 * w, 0, 1.5 * w)), (12.5, (3.4 * w, 0, 5 * w)), (15, (2.8 * w, 0, 5 * w)), (24, (2.8 * w, 0, 5 * w)), (34, None), (T, None))
    C.chaves("pesc", (1, None), (3.8, (-6, 0, -1)), (6.5, (-4, 0, -3)), (12, (-3, 0, -11)), (24, (-3, 0, -11)), (33, None), (T, None))
    C.chaves("cabeca", (1, None), (3.8, (-10, 0, -1)), (6.5, (-6, 0, -4)), (12, (-7, 0, -14)), (24, (-7, 0, -14)), (33, None), (T, None))
    C.chaves("ombR", (1, None), (4, (0, 8, 0)), (7, (0, 6, 4)), (12.5, (0, 0, 16)), (24, (0, 0, 16)), (33, None), (T, None))
    C.chaves("ombL", (1, None), (4, (0, -6, 0)), (7, (0, -4, -2)), (12.5, (0, 2, -4)), (24, (0, 2, -4)), (33, None), (T, None))
    x, y = PARADO["peR"]
    C.chaves("peR", (1, None), (5, None), (10.5, (x, y - .200)), (25.5, (x, y - .200)), (32, None), (T, None))
    C.chaves("girR", (1, None), (5, None), (10.5, 6), (25.5, 6), (32, None), (T, None))
    C.chaves("altR", (1, 0), (5, 0), (7.8, .048), (10.5, 0), (25.5, 0), (28.6, .034), (32, 0), (T, 0))
    C.chaves("incR", (1, 0), (5, 0), (6.6, -10), (9.6, 9), (11.4, 0), (25, 0), (27.4, -10), (31.2, 5), (32.8, 0), (T, 0))
    C.chaves("incL", (1, 0), (9, 0), (12.5, -6), (24, -6), (30, 0), (T, 0))
    C.chaves("pegaR", (1, None), (5, 1150), (11, 1195), (12, 1200), (25, 1200), (32, 1150), (T, None))
    d = (0, -.5, .866)
    vara(C, (1, None), (4, *no_chao((-.080, .035, .996))), (6, (-.505, -.165, 1.200), (-.07, .02, .998)), (9, (-.480, -.360, 1.330), (-.03, -.30, .954)), (12, (-.450, -.505, 1.370), (0, -.54, .842)), (14, (-.450, -.490, 1.362), (0, -.49, .872)), (16, (-.450, -.494, 1.364), d), (24, (-.450, -.492, 1.362), d), (28, (-.480, -.370, 1.305), (-.04, -.28, .96)), (31.6, (-.508, -.195, 1.205), (-.078, -.02, .997)), (34, None), (T, None))
    C.chaves("maoL", (1, None), (5, None), (10, PZ.PALMA_E + [-.022, -.020, -.050]), (25, PZ.PALMA_E + [-.022, -.020, -.050]), (32, None), (T, None))
    C.chaves("mao_deL", (1, None), (5, None), (11, FECHADA), (25, FECHADA), (32, None), (T, None))
    C.pedra = dict(sai=9, amort=1.5)
    return fim(c, C, "alert", entra=2, sai=3, sai_panos=6, entra_panos=2)


def ordenar(c):
    """order: ergue a vara a prumo, bate o ferro uma vez, endireita a medalha sem pressa e a vara deita-se sobre a mão até o ferro apontar o alvo. A ordem vale no 34."""
    T = 58
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (6, (0, .010, .002)), (8, (0, .010, .003)), (10, (-.004, -.004, -.030)), (12.5, (-.002, .002, -.012)), (22, (0, .008, -.008)), (28, (.002, .020, -.014)), (34, (-.008, -.090, -.040)), (36, (-.008, -.084, -.037)), (45, (-.008, -.085, -.038)), (54, None), (T, None))
    C.chaves("quadril_r", (1, None), (8, (-2, 0, 0)), (10.2, (2, 0, 0)), (14, (0, 0, 0)), (28, (-2, 0, -5)), (34, (3, 0, 7)), (45, (3, 0, 7)), (54, None), (T, None))
    for n, w in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (7.5, (-4 * w, -1 * w, -1 * w)), (10.2, (3.4 * w, 0, 0)), (13.5, (0, 0, 0)), (17, (1.5 * w, 0, 0)), (22, (0, 0, 0)), (28.5, (-2.6 * w, 0, -5 * w)), (34.4, (3 * w, 0, 5 * w)), (45, (2.6 * w, 0, 5 * w)), (54, None), (T, None))
    C.chaves("pesc", (1, None), (7, (-3, 0, 0)), (10.4, (1, 0, 0)), (14, (7, 0, 0)), (20, (7, 0, 0)), (24, (-2, 0, 3)), (34, (-3, 0, -10)), (45, (-3, 0, -10)), (54, None), (T, None))
    C.chaves("cabeca", (1, None), (7, (-5, 0, 0)), (10.4, (2, 0, 0)), (14.4, (14, 0, 2)), (20, (14, 0, 2)), (24, (-6, 0, 5)), (34, (-6, 0, -13)), (45, (-6, 0, -13)), (54, None), (T, None))
    C.chaves("ombR", (1, None), (7.5, (0, 14, 0)), (10.2, (0, -2, 0)), (22, None), (28, (0, 4, -2)), (34, (0, 2, 14)), (45, (0, 1, 14)), (54, None), (T, None))
    C.chaves("ombL", (1, None), (7.5, (0, -4, 0)), (12, None), (T, None))
    x, y = PARADO["peR"]
    C.chaves("peR", (1, None), (27, None), (33, (x, y - .180)), (46, (x, y - .180)), (52, None), (T, None))
    C.chaves("altR", (1, 0), (27, 0), (30, .042), (33, 0), (46, 0), (49, .032), (52, 0), (T, 0))
    C.chaves("incR", (1, 0), (27, 0), (28.6, -10), (32.2, 8), (34, 0), (45.6, 0), (47.8, -9), (51.4, 5), (52.8, 0), (T, 0))
    b = (-1, -.25, 0)
    vara(C, (1, None), (4, (-.512, -.185, 1.270), (-.075, -.005, .997)), (7.6, (-.505, -.200, 1.400), (-.070, -.010, .997)), (8.4, (-.505, -.200, 1.398), (-.070, -.010, .997)), (10, *no_chao(D0)), (11, (-.513, -.172, 1.154), (-.082, 0, .997)), (12, *no_chao(D0)), (21.5, *no_chao(D0)),
         (24.5, (-.500, -.240, 1.260), (-.10, .18, .978), (-.35, -.94, 0)), (28, (-.420, -.270, 1.360), (-.10, .62, .775), (-.8, -.6, .1)), (31.4, (-.345, -.420, 1.390), (-.20, .965, .16), b), (34, (-.335, -.560, 1.340), (-.23, .972, -.040), b), (35.6, (-.335, -.550, 1.334), (-.23, .972, -.012), b), (37.5, (-.335, -.552, 1.336), (-.23, .972, -.030), b), (45, (-.335, -.550, 1.334), (-.23, .972, -.024), b),
         (48, (-.350, -.430, 1.370), (-.08, .84, .53), (-.85, -.5, .1)), (51, (-.460, -.260, 1.280), (-.09, .26, .96), (-.35, -.94, 0)), (53, (-.505, -.185, 1.185), (-.082, .03, .996)), (54, *no_chao(D0)), (55, None), (T, None))
    m = C.curva((1, 0), (11, 0), (15, 1), (20, 1), (25, .3), (32, 0), (46, 0), (T, 0))[:, None]
    aj = C.curva((1, 0), (15, 0), (16.6, 1), (18.4, -.6), (20, 0), (T, 0))[:, None]
    C["maoL"] = C["maoL"] + m * np.array([-.028, -.022, -.040]) + aj * np.array([.010, 0, .003]) + np.sin(np.pi * suave(11, 15, np.arange(1, T + 1)))[:, None] * np.array([0, -.014, 0])
    C["mao_deL"] = C["mao_deL"] * (1 - m) + np.array(NA_MEDALHA) * m
    C.pedra = dict(sai=8, amort=1.8)
    return fim(c, C, "order", sai=4, sai_panos=8)


def chamar(c):
    """call_group: a esquerda agarra a vara, ela sai do chão, deita-se à frente do peito e sobe deitada acima da cabeça, como balança. O chamado vale no 20. A pedra puxa um lado para baixo e ele endireita-a à força."""
    T = 46
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (6, (-.006, .008, -.026)), (12, (0, .004, -.034)), (18.6, (0, .000, .004)), (20, (0, .000, .003)), (32, (0, .000, .002)), (38, (0, .004, -.022)), (43, None), (T, None))
    C.chaves("quadril_r", (1, None), (7, (2, 0, -6)), (12, (1, 0, -3)), (19, (-3, 0, 0)), (25, (-3, -1.5, 0)), (32, (-3, 0, 0)), (38, (1, 0, -3)), (43, None), (T, None))
    for n, w in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (7, (3 * w, 0, -5 * w)), (12, (2.4 * w, 0, -2 * w)), (19, (-3.4 * w, 0, 0)), (23, (-3 * w, -2.0 * w, 0)), (28, (-3.4 * w, .8 * w, 0)), (32, (-3.2 * w, 0, 0)), (38, (2 * w, 0, -2 * w)), (43.5, None), (T, None))
    C.chaves("pesc", (1, None), (7, (3, 0, 5)), (12, (0, 0, 2)), (19, (-5, 0, 0)), (32, (-5, 0, 0)), (38, (0, 0, 2)), (43, None), (T, None))
    C.chaves("cabeca", (1, None), (7, (4, 0, 6)), (12, (-2, 0, 3)), (19, (-7, 0, 0)), (25, (-7, 0, -6)), (32, (-7, 0, 0)), (38, (0, 0, 2)), (43, None), (T, None))
    for k, s in (("ombL", 1), ("ombR", -1)):
        C.chaves(k, (1, None), (7, (0, 1 * s, -10 if s > 0 else 6)), (12, (0, -4 * s, -4 * s)), (18.8, (0, -24 * s, 0)), (32, (0, -24 * s, 0)), (37, (0, -6 * s, -4 * s)), (43, None), (T, None))
    C.chaves("pegaR", (1, None), (3, 1150), (9, 1380), (10.5, 1400), (35, 1400), (41, 1150), (T, None))
    C.chaves("pegaL", (1, 800), (T, 800))
    f = (0, -1, 0)
    vara(C, (1, None), (3, (-.500, -.200, 1.215), (-.10, .02, .995)), (6, (-.430, -.330, 1.290), (-.50, .02, .866), f), (9, (-.360, -.400, 1.300), (-.93, .03, .36), f), (11.5, (-.320, -.390, 1.330), (-1, 0, .03), f), (13, (-.310, -.370, 1.400), (-1, 0, 0), f), (16, (-.305, -.270, 1.720), (-1, 0, 0), f), (18.6, (-.300, -.075, 1.950), (-1, 0, .012), f), (20, (-.300, -.062, 1.950), (-1, 0, 0), f),
         (24, (-.300, -.062, 1.922), (-1, 0, -.100), f), (28.4, (-.300, -.062, 1.958), (-1, 0, .022), f), (32, (-.300, -.062, 1.950), (-1, 0, 0), f), (34.6, (-.305, -.270, 1.700), (-1, 0, .02), f), (36.6, (-.335, -.380, 1.390), (-.98, .02, .20), f), (39, (-.420, -.320, 1.290), (-.60, .02, .80), f), (41.2, (-.495, -.200, 1.200), (-.12, .01, .993)), (43, None), (T, None))
    esquerda(C, (1, 1), (3.4, 1), (7.4, 0), (36.8, 0), (39.8, 1), (T, 1))
    C.chaves("maoL", (1, None), (4, (-.06, -.42, 1.12)), (7, (-.18, -.44, 1.05)), (36, (.16, -.42, 1.26)), (39, (.06, -.40, 1.16)), (43, None), (T, None))
    C.chaves("mao_deL", (1, None), (4, ABERTA), (39, ABERTA), (43, None), (T, None))
    C["soltaL"] = C.curva((1, 0), (3, 14), (5.6, 24), (7, 0), (36, 0), (37.6, 26), (42, 0), (T, 0))[:, None]
    C["soltaR"] = C.curva((1, 0), (2.6, 0), (4, 8), (9, 8), (12, 0), (34.6, 0), (36, 10), (40, 8), (41.6, 0), (T, 0))[:, None]
    C.chaves("maoR", (1, (-.40, -.36, 1.33)), (8, (-.390, -.440, 1.320)), (11, (-.335, -.440, 1.340)), (35, (-.330, -.40, 1.50)), (37.4, (-.375, -.410, 1.36)), (T, (-.40, -.36, 1.33)))
    C.chaves("dedR", (1, (.2, -.6, .77)), (T, (.2, -.6, .77)))
    C.chaves("palR", (1, (.2, .75, .6)), (T, (.2, .75, .6)))
    troca(C, (7.4, 9.0, 9.4, 11.2, 1), (35.4, 36.8, 37.4, 39, 0))
    q = np.arange(1, T + 1)
    C.peito = 1 - suave(2, 5, q) * (1 - suave(38, 43, q))
    C.pedra = dict(sai=8, amort=1.8)
    return fim(c, C, "call_group", sai=4, sai_panos=6, lat=(-60, 180), solto=np.array([160., 14, 90]), gira={"Left": (-28, 336, 0)})


def pesar(c):
    """attack_2: pesa. As mãos correm para perto da pedra, o corpo gira para a direita e senta no pé de trás, com a pedra a subir na corrente: é o aviso. Desenrola bacia, tronco e braços, o pé direito entra, e a pedra
    passa em meia-lua, da direita para a esquerda. Ele não a consegue parar: vai com ela, tropeça e procura o prumo."""
    T = 66
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (5, (-.006, .010, -.022)), (10, (-.030, .060, -.040)), (16, (-.056, .100, -.062)), (22, (-.060, .108, -.068)), (25.6, (-.062, .112, -.072)), (27.4, (-.050, .050, -.056)), (29.4, (-.030, -.100, -.052)), (31, (-.014, -.170, -.066)), (33, (.010, -.185, -.070)), (37, (.050, -.150, -.050)), (42, (.066, -.110, -.044)), (47, (.030, -.070, -.050)), (53, (.004, -.036, -.024)), (61, None), (T, None))
    C.chaves("quadril_r", (1, None), (5, (1, 0, -3)), (10, (-1, 0, -12)), (16, (-3, -2, -22)), (25.6, (-4, -2, -25)), (27.4, (-1, 0, -14)), (29.4, (4, 0, 2)), (31, (7, 0, 12)), (33.5, (6, 2, 22)), (38, (3, 3, 28)), (43, (4, 2, 24)), (52, (2, 0, 8)), (61, None), (T, None))
    for n, g, w in (("sp0", 1.0, .9), ("sp1", 1.0, 1.0), ("sp2", .9, 1.1)):
        C.chaves(n, (1, None), (5, (1 * g, 0, -2 * w)), (10, (-1.0 * g, 0, -7 * w)), (16, (-3.0 * g, -1 * g, -11 * w)), (22, (-3.2 * g, -1.2 * g, -12 * w)), (27, (-3.4 * g, -1.4 * g, -13 * w)), (29.4, (2 * g, 0, -5 * w)), (31, (7.0 * g, 0, 3 * w)), (33.5, (7.6 * g, 0, 9 * w)), (38, (4.6 * g, 2 * g, 12 * w)), (43, (4.4 * g, 2 * g, 9 * w)), (48, (2.4 * g, -1 * g, 4 * w)), (54, (1.4 * g, 0, 1 * w)), (62, None), (T, None))
    C.chaves("pesc", (1, None), (6, (4, 0, 3)), (12, (3, 0, 15)), (17, (3, 0, 25)), (27, (3, 0, 28)), (29.6, (-2, 0, 8)), (31.4, (-6, 0, -8)), (34, (-5, 0, -20)), (38, (-3, -2, -24)), (44, (2, 0, -12)), (52, (2, 0, -4)), (61, None), (T, None))
    C.chaves("cabeca", (1, None), (6, (5, 0, 4)), (12, (4, 0, 20)), (17, (4, 0, 32)), (27, (4, 0, 36)), (29.6, (-4, 0, 10)), (31.4, (-12, 0, -10)), (34, (-9, 0, -24)), (38, (-6, -3, -28)), (44, (5, 0, -10)), (52, (2, 0, -3)), (61, None), (T, None))
    C.chaves("ombR", (1, None), (8, (0, 3, 0)), (16, (0, 4, -12)), (27, (0, 4, -13)), (31, (0, 0, 16)), (40, (0, 0, 16)), (52, (0, -2, 4)), (61, None), (T, None))
    C.chaves("ombL", (1, None), (8, (0, 0, -8)), (16, (0, 0, -15)), (27, (0, 0, -16)), (31, (0, 2, -2)), (40, (0, 2, 8)), (52, None), (T, None))
    x, y = PARADO["peR"]
    # o direito recua no recuo e entra com o golpe; o esquerdo dá o passo de equilíbrio no 39
    C.chaves("peR", (1, None), (7, None), (12.5, (x - .020, y + .130)), (26.2, (x - .020, y + .130)), (30.4, (x + .010, y - .230)), (48, (x + .010, y - .230)), (55, None), (T, None))
    C.chaves("girR", (1, None), (7, None), (12.5, 40), (26.2, 40), (30.4, 4), (48, 4), (55, None), (T, None))
    C.chaves("altR", (1, 0), (7, 0), (9.8, .040), (12.5, 0), (26.2, 0), (28.2, .060), (30.4, 0), (48, 0), (51.6, .040), (55, 0), (T, 0))
    C.chaves("incR", (1, 0), (7, 0), (8.8, -10), (11.8, 6), (13.4, 0), (25, 0), (26.8, -16), (29.6, 12), (31.2, 0), (47.4, 0), (50, -11), (54.2, 6), (56, 0), (T, 0))
    x, y = PARADO["peL"]
    C.chaves("peL", (1, None), (36.5, None), (42, (x + .110, y + .010)), (55.5, (x + .110, y + .010)), (61, None), (T, None))
    C.chaves("girL", (1, None), (27, None), (31, 22), (36.5, 26), (42, 30), (55.5, 30), (61, None), (T, None))
    C.chaves("altL", (1, 0), (36.5, 0), (39.2, .046), (42, 0), (55.5, 0), (58.2, .034), (61, 0), (T, 0))
    C.chaves("incL", (1, 0), (28.4, 0), (31.5, -9), (34, -12), (37, -14), (41.2, 6), (43, 0), (55, 0), (57, -9), (60.4, 5), (61.8, 0), (T, 0))
    C.chaves("pegaR", (1, None), (3, 1150), (9, 1250), (54, 1250), (60, 1150), (T, None))
    C.chaves("pegaL", (1, 940), (9, 940), (13, 850), (39, 850), (43, 1010), (46, 1090), (T, 1090))
    a, b = (-.6, -.6, 0), (-1, .3, 0)
    vara(C, (1, None), (3.4, (-.500, -.185, 1.215), (-.10, .03, .994)), (7, (-.420, -.260, 1.300), (-.28, .18, .94), (-.4, -.9, 0)), (11, (-.375, -.140, 1.350), (-.48, .52, .70), a), (16, (-.345, .000, 1.360), (-.56, .640, .52), a), (20, (-.342, .014, 1.362), (-.565, .660, .49), a), (26.8, (-.342, .024, 1.364), (-.565, .675, .47), a),
         (28.2, (-.330, -.250, 1.300), (-.91, .22, .35), (-.3, -.95, 0)), (29.4, (-.110, -.540, 1.235), (-.88, -.38, .29), (-.2, -.95, .3)), (31, (.150, -.660, 1.160), (-.30, -.905, .300), b), (32.4, (.290, -.690, 1.145), (-.08, -.95, .30), b), (34.6, (.430, -.660, 1.140), (.03, -.95, .30), (-.95, -.2, 0)), (38, (.530, -.560, 1.150), (.08, -.93, .36), (-.95, -.1, 0)), (42.5, (.460, -.570, 1.200), (-.05, -.55, .83), (-.95, -.1, 0)), (45.3, (.340, -.600, 1.270), (-.13, -.28, .95), (-.9, -.4, 0)),
         (48, (.200, -.560, 1.310), (-.05, -.06, .997), (-.7, -.8, 0)), (53, (-.170, -.500, 1.290), (0, -.02, 1), (-.2, -.98, 0)), (57.4, (-.440, -.230, 1.215), (-.07, -.02, .997)), (60.6, *no_chao((-.080, 0, .997), FERRO + [0, 0, .010])), (62, None), (T, None))
    esquerda(C, (1, 1), (4.4, 1), (9.4, 0), (47, 0), (50.6, 1), (T, 1))
    C.chaves("maoL", (1, None), (6, (-.12, -.42, 1.12)), (9.4, (-.22, -.40, 1.08)), (47, (.12, -.50, 1.08)), (54, (.05, -.40, 1.16)), (61, None), (T, None))
    C.chaves("mao_deL", (1, None), (5, ABERTA), (55, ABERTA), (61, None), (T, None))
    C["soltaL"] = C.curva((1, 0), (3, 12), (7.6, 24), (10, 0), (46, 0), (48, 26), (57, 0), (T, 0))[:, None]
    C["soltaR"] = C.curva((1, 0), (2.4, 0), (4, 8), (8, 8), (9.6, 0), (53.6, 0), (55, 8), (59, 8), (60.4, 0), (T, 0))[:, None]
    q = np.arange(1, T + 1)
    C.peito = 1 - suave(2, 6, q) * (1 - suave(55, 61, q))
    C.pedra = dict(sai=9, amort=1.4, teto=88.)
    return fim(c, C, "attack_2", sai=4, sai_panos=8, lat={"Left": (-60, 90), "Right": (0, 80)}, solto=np.array([160., 12, 70]), gira={"Left": (-28, 336, 0)})


# deitado sobre o lado direito, meio de costas: bacia, ombro e cabeça no mesmo chão (procurado com a malha)
FIM = dict(quadril=(-.36, .05, -.8147), quadril_r=(-71.36, -53.36, 81.8), sp0=(-3.44, -10.88, 1.15), sp1=(-4.3, -13.6, 1.44), sp2=(-4.73, -14.96, 1.58), pesc=(6., -18.58, 0.), cabeca=(6., -18.48, 6.), ombL=(0, 2, -4), ombR=(0, 0, 14),
           torL=(.480, .050, .115), rpeL=(-30., -60., 88.), jdL=(.25, -.95, .05), torR=(.545, .150, .060), rpeR=(-23.4, -53.4, 81.8), jdR=(.43, -.85, .10))


def _assenta(c, C, de, colar):
    """O tronco vestido desce até o chão pela bacia, pelo ombro e pela cabeça; a barra da garnacha não conta, que é pano. `colar`: daí em diante fica encostado."""
    q = np.arange(1, C.T + 1)
    pt = [(m, np.unique(np.concatenate([pouso.partes(m.V, m.W, m.ossos, m.cab)[k] for k in ("cabeca", "bacia", "ombro_D", "ombro_E")] + [m.verts("garnacha_ombros", "corrente_de_oficio")]))) for m in (c.m, c.leve)]
    for v in range(3):
        M, _, _ = c.corpo(C)
        for n in c.m.ossos:
            if n not in M:
                M[n] = M[c.m.pai[n]]
        z = np.min([m.pele_lote(M, i)[..., 2].min(1) for m, i in pt], 0)
        for l in ("Left", "Right"):
            w, zp = np.clip(C["perna" + l[0]][:, 0], 0, 1), c.mais_baixo(M, c.f.medir["sola"][l])
            C["tor" + l[0]] = C["tor" + l[0]] + np.c_[np.zeros((C.T, 2)), A.envelope(np.maximum(.001 - zp, 0) * (w > 0), 1, .8)]
        sobe = A.envelope(np.maximum(.001 - z, 0) * (q >= de), 1, .8)
        C["quadril"] = C["quadril"] + np.c_[np.zeros((C.T, 2)), np.where(q >= colar, A.gauss(.001 - z, .5), sobe)]


def tombar(c):
    """death: perde o fiel. O golpe tira-lhe o prumo; agarra-se à vara com as duas mãos e oscila como a agulha, cada vez menos. A vara escapa e cai com a pedra; os joelhos cedem e ele tomba inteiro para a direita, a cabeça por último.
    A mão esquerda ainda procura a medalha, endireita-a e fica."""
    T = 84
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1)
    C.chaves("quadril", (1, None), (3.4, (-.004, .040, -.022)), (8, (-.050, .010, -.040)), (14, (-.010, .006, -.034)), (21, (-.130, .004, -.060)), (27, (-.050, .006, -.060)), (31, (-.090, .010, -.110)), (35.5, (-.150, .020, -.250)), (40, (-.230, .034, -.440)), (T, (-.230, .034, -.440)))
    C.chaves("quadril_r", (1, None), (3.4, (-4, 0, -4)), (8, (3, -1, -14)), (14, (1, 5, -10)), (21, (3, -7, -13)), (27, (2, 3, -10)), (32, (3, -4, -8)), (37, (5, -12, -4)), (T, (5, -16, 0)))
    for n, w in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (3.6, (-4 * w, 0, -2 * w)), (8, (6 * w, -1 * w, -4 * w)), (14, (3 * w, 3.4 * w, -3 * w)), (21, (5 * w, -4 * w, -4 * w)), (27, (4 * w, 2 * w, -3 * w)), (32, (6 * w, -2 * w, -2 * w)), (38, (7 * w, -6 * w, 0)), (T, (7 * w, -6 * w, 0)))
    C.chaves("pesc", (1, None), (3.2, (9, 0, 0)), (8, (6, 0, 6)), (14, (0, -4, 5)), (21, (4, 5, 6)), (27, (3, -3, 4)), (33, (10, 0, 2)), (42, (4, 12, 0)), (T, (4, 12, 0)))
    C.chaves("cabeca", (1, None), (3.2, (11, 0, 0)), (8, (4, 0, 8)), (14, (-3, -5, 6)), (21, (2, 6, 6)), (27, (4, -4, 4)), (33, (13, 0, 0)), (42, (2, 14, 0)), (T, (2, 14, 0)))
    C.chaves("ombR", (1, None), (8, (0, 2, 6)), (27, (0, 6, 8)), (34, (0, 4, 8)), (T, (0, 2, 12)))
    C.chaves("ombL", (1, None), (8, (0, 0, -14)), (27, (0, -2, -15)), (36, (0, 0, -4)), (T, (0, 2, -4)))
    C["pernaL"], C["pernaR"] = C.curva((1, 0), (35, 0), (40, 1), (T, 1))[:, None], C.curva((1, 0), (34, 0), (39, 1), (T, 1))[:, None]
    (xl, yl), (xr, yr), z0 = PARADO["peL"], PARADO["peR"], c.m.cab[P + "LeftFoot"][2]
    # o pé direito procura o prumo no 17 a 22; depois os dois ficam para trás enquanto o corpo cai
    C.chaves("peR", (1, None), (16, None), (21, (xr - .085, yr - .010)), (T, (xr - .085, yr - .010)))
    C.chaves("altR", (1, 0), (16, 0), (18.5, .035), (21, 0), (T, 0))
    C.chaves("torL", (1, (xl, yl, z0)), (36, (xl, yl, z0)), (T, (xl, yl, z0))), C.chaves("torR", (1, (xr - .085, yr - .010, z0)), (T, (xr - .085, yr - .010, z0)))
    C.chaves("rpeL", (1, (0, 0, 12)), (T, (0, 0, 12))), C.chaves("rpeR", (1, (0, 0, -14)), (T, (0, 0, -14)))
    C.chaves("jdL", (1, (.2, -.98, 0)), (T, (.2, -.98, 0))), C.chaves("jdR", (1, (-.2, -.98, 0)), (T, (-.2, -.98, 0)))
    pega_ = lambda d: no_chao(d, s=1220.)  # noqa: E731
    C.chaves("pegaR", (1, None), (4, 1150), (8, 1220), (T, 1220))
    C.chaves("pegaL", (1, 1060), (T, 1060))
    s0 = lambda f, d, z=0.: (tuple(np.array(f) + A.nrm(np.array(d, float)) * 1.220 + [0, 0, z]), d)  # noqa: E731
    fr = (.080, -.730, .024)                                                     # o ferro escorrega por fora da beira da saia
    vara(C, (1, None), (4, *no_chao((-.075, .030, .997))), (8, *pega_((.030, -.030, .999))), (14, *pega_((.060, -.035, .998))), (21, *pega_((-.150, -.030, .988))), (27, *pega_((-.010, -.040, .999))), (30, *pega_((-.080, -.075, .994))), (31.8, *s0((-.455, -.350, .006), (-.155, -.18, .97))), (33.6, *s0((-.375, -.480, .008), (-.24, -.30, .92))), (38, *s0((-.150, -.670, .014), (-.54, -.42, .73), .02)),
         (42, *s0((.020, -.725, .021), (-.83, -.38, .41), .02), (-.2, .2, 1)), (45, *s0(fr, (-.95, -.30, .013)), (0, .1, 1)), (47, *s0(fr, (-.95, -.30, .035)), (0, .1, 1)), (49, *s0(fr, (-.95, -.30, .013)), (0, .1, 1)), (T, *s0(fr, (-.95, -.30, .013)), (0, .1, 1)))     # a cabeça e a ponta de ferro tocam o chão
    c.arma_no_chao(C, 46, "vara")
    esquerda(C, (1, 1), (3.4, 1), (7.6, 0), (27.6, 0), (31, 1), (T, 1))
    C["livreR"] = C.curva((1, 0), (28.6, 0), (32, 1), (T, 1))[:, None]
    C["mao_pesoR"] = C["livreR"].copy()
    m = PZ.PALMA_E
    C.chaves("maoL", (1, None), (4, (.02, -.38, 1.22)), (8, (-.24, -.36, 1.12)), (28, (-.24, -.40, 1.10)), (33, (.10, -.50, 1.22)), (40, (.34, -.44, 1.30)), (47, (.30, -.36, 1.24)), (55, (.16, -.330, 1.27)), (60, m + [-.010, -.030, -.040]), (63, m + [-.026, -.016, -.040]), (65, m + [-.014, -.016, -.036]), (67, m + [-.024, -.016, -.040]), (70, m + [-.018, -.010, -.034]), (T, m + [-.018, -.010, -.034]))
    C.chaves("dedL", (1, None), (8, (-.9, -.3, -.1)), (28, (-.9, -.3, -.1)), (34, (-.3, -.9, .2)), (41, (.1, -.8, .55)), (50, (-.5, -.6, .4)), (60, None), (T, None))
    C.chaves("palL", (1, None), (8, (.1, -.5, -.8)), (28, (.1, -.5, -.8)), (34, (-.2, -.1, -.95)), (41, (-.7, -.4, -.3)), (50, (-.3, .5, -.6)), (60, None), (T, None))
    C.chaves("mao_deL", (1, None), (4, ABERTA), (46, ABERTA), (60, NA_MEDALHA), (70, NA_MEDALHA), (76, NA_CORRENTE), (T, NA_CORRENTE))
    C["mao_deR"] = np.tile(np.array(MOLE, float), (T, 1))
    C["soltaL"] = C.curva((1, 0), (3, 14), (5.6, 24), (8, 0), (27, 0), (29.5, 40), (T, 40))[:, None]
    C["soltaR"] = C.curva((1, 0), (3, 6), (7.4, 6), (8.6, 0), (28, 0), (30.5, 44), (T, 44))[:, None]
    C.chaves("maoR", (1, (-.45, -.25, 1.15)), (28, (-.45, -.25, 1.15)), (34, (-.60, -.42, .98)), (40, (-.80, -.42, .60)), (48, (-.86, -.60, .12)), (T, (-.80, -.66, .04)))
    C.chaves("dedR", (1, (-.3, -.7, -.6)), (T, (-.35, -.93, -.05))), C.chaves("palR", (1, (.7, -.3, -.6)), (40, (.4, 0, -.9)), (T, (.2, 0, -.97)))
    ch = dict(segue=True, vira=1.0, pulso=.030)
    C.solto = {"Right": AR.Solto((29, 33), [(33, dict(U=(-.40, -.62, -.67), dobra=38)), (38, dict(U=(-.62, -.62, -.48), dobra=30)), (43, dict(U=(-.66, -.70, -.25), dobra=34)),
                                            (47, dict(ch, cot=.10, mao=(-.80, -.62, .14), pal=(0, -.2, -1), ded=(-.3, -.95, 0))), (50, dict(ch, cot=.075, mao=(-.84, -.64, .05), pal=(0, 0, -1), ded=(-.3, -.95, 0))),
                                            (54, dict(ch, mao=(-.82, -.66, .046), cot=.060, pal=(.2, 0, -.97), ded=(-.35, -.93, 0))), (T, None)])}
    C.chaves("segue", (1, 0), (T, 0))
    b = {k: FIM[k] for k in ("quadril", "quadril_r")}
    pouso.deita(C, 35, 48, b, forca=1.8)
    pouso.deita(C, 38, 54, {k: FIM[k] for k in ("sp0", "sp1", "sp2", "ombL", "ombR")}, forca=1.6)
    pouso.deita(C, 46, 60, {k: FIM[k] for k in ("pesc", "cabeca")}, cabeca=0, forca=1.8)
    pouso.deita(C, 39, 52, {k: FIM[k] for k in ("torR", "rpeR", "jdR")}, forca=1.3)
    pouso.deita(C, 41, 55, {k: FIM[k] for k in ("torL", "rpeL", "jdL")}, forca=1.3)
    cede = np.interp(q, (1, 46, 47, 48, 49, 50, 51, 52, T), (1, 46, 46.8, 47.35, 47.68, 47.87, 47.96, 48, T))        # bate e ainda cede uns quadros: não para de repente
    for k in ("quadril", "quadril_r"):
        C[k] = np.stack([np.interp(cede, q, x) for x in C[k].T], 1)
    _assenta(c, C, 34, 52)
    chega(c, C)
    LIVRE["death"] = {"Left": (C["livreL"][:, 0] > 0) * 1.0, "Right": (C["livreR"][:, 0] > 0) * 1.0}
    C.peito = 1 - suave(2, 5, q) * (1 - suave(29, 37, q))
    com_o_peito(c, C, C.peito)
    C.pedra = dict(sai=0, amort=1.6, teto=88., chao=.004, fim=(41, 50))
    n = np.arange(T)
    M, rel = c.acao(C, entra=2, entra_panos=2, sai=-1, chao=.030, chao_pano=40, quieto=74, lat=(-60, 95), dobra=56, largo="LR", solto=np.array([110., 14, 80]), humano=3,
                    saia=dict(bastao=haste(c), mole=suave(33, 48, n), freia=62, ar=.92, lado=40, k=dict(ANDA["k"], chao=300000., atrito=30., lim_d=.16, lim_e=(-.9, .4)), depois=(suave(34, 46, n), dict(chao=1200000., desl=8., lim_d=.24, lim_e=(-1.4, .4), piso=.006, prega=30., amassa=10., murcho=2., escala=.05, escala_armado=.2)), veste=4 * suave(36, 44, n) * (1 - .9 * suave(50, 60, n))))
    w = suave(52, 68, q)[:, None, None]
    for o in (*c.f.saia["cima"], *c.f.saia["baixo"]):                             # corpo parado, saia parada
        M[o] = M[o] * (1 - w) + M[o][-1:] * w
    return fecha(c, M, rel, C, entra=3, deita=dict(E=(42, 57), D=(40, 54)))


def _tris(ob, fx, *pecas):
    F = [tuple(ob.data.polygons[i].vertices) for p in pecas if p in fx for i in range(*map(int, fx[p]))]
    return [(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)]


def acerto_malha(ob, versao, fx):
    """Os dois elos de cada lado que ficam debaixo da clavícula andam em parte com a lã em que pousam: com os braços erguidos ela subia e tapava-os. Cada elo continua rígido."""
    me = ob.data
    t = _tris(ob, fx, "garnacha_ombros")
    arv = BVHTree.FromPolygons([v.co for v in me.vertices], t)
    W = np.zeros((len(me.vertices), len(ob.vertex_groups)))
    for v in me.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    elo = sorted({i for f in _tris(ob, fx, "corrente_de_oficio") for i in f})
    n = 0
    for s in (1, -1):
        for a, b, k in ((1.472, 1.512, .9), (1.438, 1.472, .5)):
            i = [j for j in elo if a < me.vertices[j].co.z < b and me.vertices[j].co.x * s > .10 and me.vertices[j].co.y < 0 and W[j].argmax() == ob.vertex_groups["sec_medalha"].index]
            if not i:
                continue
            q = arv.find_nearest(sum((me.vertices[j].co for j in i), Vector()) / len(i))
            w = W[i].mean(0) * (1 - k) + k * W[list(t[q[2]])].mean(0)
            w[np.argsort(w)[:-4]] = 0
            w /= w.sum()
            for g in range(len(w)):
                if w[g] > 0:
                    ob.vertex_groups[g].add(i, float(w[g]), "REPLACE")
                else:
                    ob.vertex_groups[g].remove(i)
            for j in i:
                me.vertices[j].co += q[1] * .009
            n += len(i)
    print(f"[egas-lamoso] {versao}: {n} vértices de elo presos à lã")


REMENDO = {"cheia": (.437, .044, 1.390)}                                            # centro, na T-pose (m)


def _tira_remendo(ob, versao, fx):
    """Um retalho solto do forro (uma face de quatro lados), por fora da folha esquerda da cheia e virado para dentro, saía menos de 1 mm da lã: de costas via-se um triângulo escuro. Sai ele, e só ele."""
    import bmesh
    if versao not in REMENDO:
        return
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    f = min((bm.faces[i] for i in range(*map(int, fx["forro"]))), key=lambda f: (f.calc_center_median() - Vector(REMENDO[versao])).length)
    assert (f.calc_center_median() - Vector(REMENDO[versao])).length < .004 and len(f.verts) == 4 and all(len(v.link_faces) == 1 for v in f.verts), "o remendo da folha esquerda mudou de sítio: veja de costas e acerte REMENDO"
    bmesh.ops.delete(bm, geom=list(f.verts), context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    print(f"[egas-lamoso] {versao}: remendo da folha esquerda tirado")


def acerto_depois(ob, versao, fx):
    """O forro vermelho que coincide com o forro da manga recolhe 7 mm: um triângulo dele aparecia por cima do creme."""
    me, n = ob.data, 0
    for e in "ED":
        arv = BVHTree.FromPolygons([v.co for v in me.vertices], _tris(ob, fx, "manga_forro_" + e))
        N = {}
        for f in _tris(ob, fx, "forro"):
            a, b, c = (me.vertices[i].co for i in f)
            d = [arv.find_nearest(x, .02)[3] for x in (a, b, c, (a + b + c) / 3)]
            if all(x is not None and x < .008 for x in d):
                for i in f:
                    N[i] = N.get(i, Vector()) + (b - a).cross(c - a).normalized()
        for i, v in N.items():
            me.vertices[i].co -= v.normalized() * .007
        n += len(N)
    j = 0
    for e in "ED":                                                               # entre o forro da folha e a fita havia uma fenda de 8 mm: a borda do forro encosta
        F = _tris(ob, fx, "manga_forro_" + e)
        arv = BVHTree.FromPolygons([v.co for v in me.vertices], _tris(ob, fx, "manga_fita_" + e))
        lados = Counter(tuple(sorted(x)) for a, b, c in F for x in ((a, b), (b, c), (c, a)))
        for i in {i for x, n_ in lados.items() if n_ == 1 for i in x}:
            v = me.vertices[i]
            x, _, _, d = arv.find_nearest(v.co, .018)
            if x is not None and d > .001:
                v.co, j = x + (x - v.co).normalized() * .001, j + 1
    k = 0
    for e in "ED":                                                               # o começo da mão, dentro do punho da cota, era tão largo como ela: com o pulso dobrado saía um bico de pele
        for i in {i for f in _tris(ob, fx, "mao_" + e) for i in f}:
            v = me.vertices[i].co
            if abs(v.x) < .765:
                v.y, v.z, k = -.015 + (v.y + .015) * .74, 1.541 + (v.z - 1.541) * .74, k + 1
    print(f"[egas-lamoso] {versao}: {n} vértices de forro e {k} de punho recolhidos, {j} de forro encostados à fita")
    _tira_remendo(ob, versao, fx)                                                # por último: o forro é a última peça e as faixas de `fx` das outras não mudam


def grupos():
    E = PZ.EIXOS
    p = lambda n, w=9.0, **k: A.Painel(PE.G_ + n, E[PE.G_ + n], PZ.TETO[PE.G_ + n], w=w, lado=k.pop("lado", 5), **k)  # noqa: E731
    return [A.Grupo([p("FE", coxa="Left", copia=.5), p("FD", coxa="Right", copia=.5), p("F", lado=4), p("T", lado=4)], SAIA, PERNAS, .003),
            A.Grupo([p("FF", 8.0, volta=True), p("TT", 8.0, volta=True)], SAIA, PERNAS, .006, alav=.06)]


TRONCO = ("garnacha_ombros", "garnacha_saia", "corrente_de_oficio")
FICHA = A.Ficha(
    slug="egas-lamoso", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=PZ.RAIO, minimo=PZ.MINIMO, pega=pega, prona=.5, parado=PARADO, vel=VEL,
    acerto_malha=acerto_malha, acerto_depois=acerto_depois, dedos_leve=.2, props=("sec_arma", "sec_pedra_1", "sec_pedra_2", "sec_medalha", "sec_manga_E", "sec_manga_D"), montado=montado, base_extra=base_extra,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": estocar, "attack_2": pesar, "hit": apanhar, "alert": avistar, "order": ordenar, "call_group": chamar, "death": tombar},
    obst={"Head": ("cabeca", "cabelo", "barba"), "Spine2": TRONCO, "Spine1": TRONCO, "Hips": ("garnacha_saia",)}, obst_alto={"Spine2": ("garnacha_ombros",), "Spine1": ("garnacha_saia",)}, r_alto=.060, r_ante=.046, r_mao=.040,
    polegares={"Right": "abraca", "Left": "abraca"},
    op={"Right": dict(torce=60, dobra=38, lat=(4, 66), humano=4), "Left": dict(torce=60, dobra=54, lat=(4, 66), solto=np.array([18., 8, 50]), humano=4)},
    grupos=grupos, brisa=lambda T: np.c_[onda(T, (1, .25, .1), (3, .15, .4)), onda(T, (1, .25, 0), (2, .15, .2)), np.zeros(T)],
    acerto_idle=lambda c, M: fecha(c, M, ciclo=True), sem_mao=lambda n, T: LIVRE[n],
    quadro={n: (2.75, (-.05, -.10, 1.10)) for n in ("idle-loop", "walk-loop", "run-loop", "hit")} | {"attack": (3.3, (-.05, -.40, 1.05)), "attack_2": (3.4, (0, -.30, 1.10)), "alert": (3.0, (-.10, -.40, 1.15)), "order": (3.2, (-.10, -.45, 1.15)), "call_group": (3.1, (0, -.10, 1.15)), "death": (3.3, (-.78, -.3, .94)), "attack_alto": (3.0, (-.25, .10, .95)), "death_alto": (3.3, (-.75, -.09, .4))},
    poses_rig=[("idle-loop", 64), ("walk-loop", 6), ("run-loop", 5), ("attack", 13), ("attack", 21), ("attack_2", 22), ("attack_2", 31), ("alert", 14), ("order", 36), ("call_group", 22), ("hit", 6), ("death", 84)],
    saia=dict(cima=[PE.G_ + n for n in ("FE", "FD", "F", "T")], baixo=[PE.G_ + n for n in ("FF", "TT")], pano=["garnacha_saia", "garnacha_fita", "saia_avesso"], toca=SAIA, pernas=PERNAS, coxa=.095, joelho=.066, quadril=.125, folga=.012),
    medir=dict(apoios={}, arma=["vara", "corrente_curta", "pedra"], pano=["garnacha_saia", "garnacha_fita", "saia_avesso", "manga_E", "manga_D", "manga_fita_E", "manga_fita_D", "manga_forro_E", "manga_forro_D", "forro"],
               mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               corpo_todo=["cabeca", "cabelo", "barba", "mao_E", "mao_D", "cota_E", "cota_D", "garnacha_ombros", "garnacha_saia", "corrente_de_oficio", "manga_E", "manga_D", "sapato_E", "sapato_D"],
               pares={"braco_garnacha": (["mao_E", "mao_D", "cota_E", "cota_D"], ["garnacha_ombros", "garnacha_saia"]), "folha_saia": (["manga_forro_E", "manga_forro_D"], ["garnacha_saia"]), "medalha_peito": (["corrente_de_oficio"], ["garnacha_ombros", "garnacha_saia"])},
               cobre={"perna_saia": (["meia_E", "meia_D", "sapato_E", "sapato_D"], SAIA)}))

if __name__ == "__main__":
    A.principal(FICHA, sys.argv[1:])
