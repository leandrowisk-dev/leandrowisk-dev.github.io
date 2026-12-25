"""Animações da Sancha (setor Animador): dez ações a 30 fps, iguais nas duas versões. Código comum em
../camponeses/comum/animacao.py.

    python3 personagens/sancha-rodrigues/animacao.py base TRAB                 # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py casca TRAB                                                # malha nova: refaz acerto_casca.json (ver animacao.md, Regerar)
    ... animacao.py bracos TRAB [ação ...]                                     # ombro, cotovelo e punho dentro do alcance humano
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão

A mão esquerda segura o arco: para a biblioteca comum, a "arma" (canais `arma_p`, `arma_q`) é ele, com a origem na pega, +Z na lâmina de
cima e +Y no lado da corda. A direita é livre. `sec_arma` é a flecha e só se decide depois dos braços, em `montado`: quem puxa a corda e
leva a flecha é o gancho dos dedos.
"""
import math
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import modelo as X  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import animacao as A, articulado as AR, pendurado as PD, rendicao as RE  # noqa: E402
from comum.animacao import P, Canais, onda, passada, quat, suave, tr, vez  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

ARCO = ("sec_arco", "sec_arco_cima", "sec_arco_baixo", "sec_corda")
TRANCA = ("sec_tranca1", "sec_tranca2", "sec_tranca3")
SUMIDA = .001                                                                    # escala da flecha escondida


def pega(s):
    """Ponto do eixo da pega a s mm do centro dela, no referencial do arco (m)."""
    s = np.atleast_1d(s).astype(float)
    return np.c_[np.zeros((len(s), 2)), s / 1000]


def dedos(d, polegar=(0, 0, 0)):
    """Postura solta da mão: três dobras por dedo e o polegar."""
    return [x for n in A.Corpo.NOMES for x in d[n]] + list(polegar)


POUSO = dedos({"Index": (8, 14, 8), "Middle": (14, 20, 12), "Ring": (18, 24, 14), "Pinky": (22, 26, 14)}, (0, 10, 6))           # na boca da aljava
GANCHO = dedos({"Index": (6, 62, 46), "Middle": (8, 64, 48), "Ring": (10, 66, 48), "Pinky": (42, 74, 44)}, (-2, -26, 13))           # três dedos na corda
APONTA = dedos({"Index": (0, 3, 2), "Middle": (2, 4, 3), "Ring": (72, 88, 50), "Pinky": (76, 88, 50)}, (8, -35, 5))
ABERTA = dedos({"Index": (2, 8, 4), "Middle": (4, 10, 6), "Ring": (8, 14, 8), "Pinky": (12, 18, 10)}, (0, -8, 4))
SOLTA = dedos({"Index": (14, 22, 12), "Middle": (18, 24, 12), "Ring": (22, 26, 12), "Pinky": (26, 26, 12)}, (4, -4, 6))
PARADO = dict(quadril=(.030, 0, -.010), quadril_r=(0, -3, 0), sp0=(-.35, 3, 0), sp1=(-.35, 0, 0), sp2=(-.30, 0, 0), pesc=(.4, 0, 8), cabeca=(.6, 5, 12),
              peL=(.125, .020), peR=(-.135, -.130), girL=10, girR=16, incR=-22, pegaL=0, pegaR=0, livreR=1, mao_pesoR=1, mao_deR=POUSO,
              puxa=0, fle=0, fle_d=(0, -1, 0), al_r=(0, 0), tr_s=(0, 0, 0, 0, 0, 0))
VEL = {"walk-loop": 1.40, "run-loop": 3.30, "walk_back-loop": -.90}                       # negativa: anda para trás
_M0 = np.array(PR.matriz_arco_na_pose())
PARADO["arma_p"], PARADO["arma_q"] = _M0[:3, 3].copy(), quat(_M0[None, :3, :3])[0]
NOCK = (.022, .052)                                                              # onde a flecha encosta na corda, no referencial do arco: x (ao lado da pega), z (por cima do indicador)


# ==========================================================================
# Arco, corda e flecha
# ==========================================================================
def gancho(c):
    """Onde a corda passa na mão direita (m, no referencial do descanso): na dobra da ponta do indicador e do médio, entre os dois."""
    if not hasattr(c, "_gancho"):
        M = {o: np.eye(4)[None] for o in c.m.ossos}
        c.K.dedos("Right", M, np.array([GANCHO], float))
        ps = []
        for d in ("Index", "Middle"):
            j2, j3 = (A.apl(M[f"{P}RightHand{d}{i}"], c.m.cab[f"{P}RightHand{d}{i}"])[0, 0] for i in (2, 3))
            pt = A.apl(M[f"{P}RightHand{d}3"], c.m.cauda[f"{P}RightHand{d}3"])[0, 0]
            ps.append(j3 + A.nrm((j2 + pt) / 2 - j3) * .0125)
        c._gancho = np.mean(ps, 0)
        print("   gancho da corda, a partir da palma (mm):", ((c._gancho - c.K.palma["Right"]) * 1000).round(1))
    return c._gancho


def _mao(f, n, s):
    """Rotação da mão (descanso -> mundo) com os dedos para f e a palma para n."""
    f = A.nrm(np.asarray(f, float))
    n = A.nrm(n - f * A.ponto(np.asarray(n, float), f))
    return np.stack([s * f, np.cross(-n, s * f), -n], -1)


def palma_do_gancho(c, p, f, n):
    """(T, 3) palma direita que põe o gancho em p, com os dedos para f e a palma para n."""
    p, f, n = (np.atleast_2d(np.asarray(x, float)) for x in (p, f, n))
    return p - vez(_mao(f, n, -1), np.broadcast_to(gancho(c) - c.K.palma["Right"], p.shape))


def montado(c, M, C):
    """Depois dos braços: arco, lâminas, corda e flecha. `puxa` (0 a 1): a corda está nos dedos; `corda_y`: vibração dela solta (m)."""
    R, T = c.m.rest, C.T
    AR.aplicar(c, M, C)
    Ma = M["sec_arma"] @ R["sec_arma"]
    H = A.apl(M[P + "RightHand"], gancho(c))[:, 0]
    iA = np.linalg.inv(Ma)
    loc = vez(iA[:, :3, :3], H) + iA[:, :3, 3]                                    # o gancho visto do arco
    w = C["puxa"]
    solta = np.tile([0, PR.RECUO / 1000, 0.], (T, 1))
    if hasattr(C, "vibra"):
        solta[:, 1] += C.vibra
    meio = solta * (1 - w) + (loc - [0, 0, 0]) * w
    C.medida = dict(puxada=meio[:, 1] * 1000, gancho=loc * 1000, nock=H, arco=Ma)
    iR = np.linalg.inv(R["sec_arco"])
    M["sec_arco"] = Ma @ iR
    g = np.array([PR.dobra(float(y) * 1000) for y in np.hypot(meio[:, 1], 0)])
    for o, s in (("sec_arco_cima", 1), ("sec_arco_baixo", -1)):
        M[o] = Ma @ A.em_volta(A.eixo_ang((1, 0, 0), -s * g), np.array([0, 0, s * PR.PIVO / 1000])) @ iR
    M["sec_corda"] = Ma @ A.afim(np.broadcast_to(np.eye(3), (T, 3, 3)), meio - [0, PR.RECUO / 1000, 0]) @ iR
    # flecha: o entalhe está nos dedos; a ponta vai para `fle_d` e, encaixada, para o apoio em cima da mão do arco
    ap = Ma @ np.array([NOCK[0], 0, NOCK[1], 1.])
    d = A.nrm(A.nrm(C["fle_d"]) * (1 - w) + A.nrm(ap[:, :3] - H) * w)
    x = Ma[:, :3, 2]
    F = A.base(d, x)                                                              # colunas: ponta, corda, resto
    F = np.stack([F[..., 1], np.cross(F[..., 0], F[..., 1]), F[..., 0]], -1)
    e = np.where(C["fle"][:, 0] > .5, 1.0, SUMIDA)
    k = getattr(C, "dispara", 0)
    if k:                                                                        # no quadro em que some ela fica onde estava: é dali que o jogo solta a flecha de verdade
        F[k - 1:], H[k - 1:] = F[k - 2], H[k - 2]
        C.disparo = (H[k - 2].copy(), F[k - 2, :, 2].copy())
    M["sec_arma"] = A.afim(F * e[:, None, None], H) @ np.linalg.inv(R["sec_arma"])
    if k:                                                                        # depois do tiro volta a ir escondida na mão
        N = M[P + "RightHand"] @ A.afim(np.eye(3) * SUMIDA, gancho(c) * (1 - SUMIDA))
        M["sec_arma"][k + 1:] = N[k + 1:]
    esconde = C["fle"][:, 0] < .5
    if not k:
        N = M[P + "RightHand"] @ A.afim(np.eye(3) * SUMIDA, gancho(c) * (1 - SUMIDA))
        M["sec_arma"][esconde] = N[esconde]
    else:
        ini = np.arange(T) < 3
        N = M[P + "RightHand"] @ A.afim(np.eye(3) * SUMIDA, gancho(c) * (1 - SUMIDA))
        M["sec_arma"][ini] = N[ini]


def arco(C, *ks):
    """(quadro, pega mm, lâmina de cima, lado da corda) no mundo. None = parado."""
    qs, ps, ant = [], [], C.padrao["arma_q"]
    for k in ks:
        if k[1] is None:
            q, p = C.padrao["arma_q"], C.padrao["arma_p"]
        else:
            z = A.nrm(np.array(k[2], float))
            y = np.array(k[3], float)
            y = A.nrm(y - z * (y @ z))
            q, p = quat(np.stack([np.cross(y, z), y, z], -1)[None])[0], np.array(k[1], float) / 1000
        ant = -q if q @ ant < 0 else q
        qs.append((k[0], ant)), ps.append((k[0], p))
    C.chaves("arma_q", *qs), C.chaves("arma_p", *ps)


def direita(C, *ks):
    """(quadro, palma mm, para onde vão os dedos, para onde olha a palma) no mundo. None = parado."""
    for i, n in enumerate(("maoR", "dedR", "palR")):
        C.chaves(n, *[(k[0], None if k[1] is None else np.array(k[1 + i], float) / (1000 if i == 0 else 1)) for k in ks])


def tronco(C, *ks, atraso=.4):
    """Tronco somado ao parado: (quadro, inclina para a frente, para a esquerda, gira para a esquerda), repartido pelas três vértebras."""
    for i, (n, g) in enumerate((("sp0", .35), ("sp1", .35), ("sp2", .30))):
        C.chaves(n, *[(min(max(k[0] + (atraso * i if 1 < k[0] < C.T else 0), 1), C.T), tuple(g * x for x in k[1:4])) for k in ks], mais=True)


def olhar(C, *ks):
    """Pescoço e cabeça somados ao parado: (quadro, abaixa, inclina para a esquerda, vira para a esquerda)."""
    for n, g, d in (("pesc", .42, 0), ("cabeca", .58, .5)):
        C.chaves(n, *[(min(max(k[0] + (d if 1 < k[0] < C.T else 0), 1), C.T), tuple(g * x for x in k[1:4])) for k in ks], mais=True)


def posturas(C, *ks):
    """Dedos da direita: (quadro, postura) — None = parado."""
    C.chaves("mao_deR", *[(q, None if v is None else v) for q, v in ks])


# ==========================================================================
# O que pende: trança nas costas e aljava na anca
# ==========================================================================
COSTAS = ["tunica_corpo", "tunica_tras", "cinto"]
R_TRANCA = np.array([.026, .021, .017, .012, .008])                               # meia grossura da trança, do nascer à pena, mais a folga (m)
ALJAVA = A.Painel("sec_aljava", (-1, 0), 18, w=9.0, z=.34, lado=7)


def tranca(c, M, ciclo=False, ini=None, passos=6, chao=None, vento=None, voltas=7, amort=1.6, so=COSTAS, r=R_TRANCA, conduz=None):
    """Corda de três pedaços presa à nuca: peso, atraso e contato com as costas (e o chão). Devolve as direções (T, 3, 3) no mundo e a velocidade.
    Corre quadro a quadro com as costas já na pose; `ini` = (pontos, velocidade) no quadro 1; `conduz` = (peso (T,), pontos (T, 3, 3))."""
    m, T = c.m, len(M[P + "Hips"])
    n0 = np.array([m.cab[o] for o in TRANCA] + [m.cauda[TRANCA[2]], [0, .134, .83]])
    L = np.linalg.norm(np.diff(n0, axis=0), axis=1)
    piv = A.apl(M[P + "Head"], n0[0])[:, 0]
    tris = m.tris(*[p for p in so if p in m.peca])
    ids, F = np.unique(tris, return_inverse=True)
    F = F.reshape(-1, 3).tolist()
    V = np.array([m.pele(M, t, ids) for t in range(T)])
    if ini is None:
        R = M[P + "Spine2"][0, :3, :3]
        x = piv[0] + np.cumsum(np.r_[[np.zeros(3)], (R @ np.diff(n0, axis=0).T).T], 0)
        v = np.zeros_like(x)
    else:
        x, v = ini[0].copy() - ini[0][0] + piv[0], ini[1].copy()
    h = 1 / A.FPS / passos
    X, W = np.zeros((T, 5, 3)), np.zeros((T, 5, 3))
    X[0], W[0] = x, v
    seq = [(t, t + 1) for _ in range(voltas if ciclo else 1) for t in range(T - 1)]
    for a, b in seq:
        for s in range(1, passos + 1):
            f = s / passos
            U = V[a] * (1 - f) + V[b] * f
            arv = BVHTree.FromPolygons(U.tolist(), F)
            ant = x.copy()
            v = v * math.exp(-amort * h) + np.array([0, 0, -9.8]) * h
            if vento is not None:
                v = v + (vento[a] * (1 - f) + vento[b] * f) * h
            x = x + v * h
            x[0] = piv[a] * (1 - f) + piv[b] * f
            for _ in range(5):
                for i in range(4):                                               # comprimentos; a pena é o prolongamento do último pedaço
                    d = x[i + 1] - x[i]
                    k = np.linalg.norm(d)
                    e = d * (1 - L[i] / k)
                    if i == 0:
                        x[1] -= e
                    else:
                        x[i] += e * .5
                        x[i + 1] -= e * .5
                d = A.nrm(x[3] - x[2])
                x[4] = x[4] * .3 + (x[3] + d * L[3]) * .7
                for i in range(2):                                              # não dobra em cotovelo
                    d1, d2 = A.nrm(x[i + 1] - x[i]), A.nrm(x[i + 2] - x[i + 1])
                    cs = d1 @ d2
                    if cs < .64:
                        x[i + 2] += (x[i + 1] + A.nrm(d2 + d1 * (.66 - cs)) * L[i + 1] - x[i + 2]) * .5
                for i in range(4):                                               # contato: pontos e meios
                    for g in ((.5, 1.0) if i else (.6, 1.0)):
                        p, q_ = x[i] * (1 - g) + x[i + 1] * g, r[i] * (1 - g) + r[i + 1] * g
                        q_n = arv.find_nearest(p.tolist(), .12)
                        if q_n[0] is not None:
                            n = np.array(q_n[1])
                            z = (p - np.array(q_n[0])) @ n
                            if z < q_:
                                e = n * (q_ - z)
                                x[i + 1] += e * g
                                if i:
                                    x[i] += e * (1 - g)
                        if chao is not None and p[2] < chao + q_:
                            x[i + 1][2] += (chao + q_ - p[2]) * g
            if conduz is not None:
                k = conduz[0][a] * (1 - f) + conduz[0][b] * f
                if k > 0:
                    x[1:4] = x[1:4] * (1 - k) + (conduz[1][a] * (1 - f) + conduz[1][b] * f) * k
            v = (x - ant) / h
            lim = np.linalg.norm(v, axis=1, keepdims=True)
            v = v * np.minimum(1, 6 / np.maximum(lim, 1e-6))
            if chao is not None:
                v[x[:, 2] < chao + .02] *= .7
        X[b], W[b] = x, v
        if ciclo and b == T - 1:
            ini, (X[0], W[0]) = X[0].copy(), (x, v)
    if ciclo:                                                                    # o resto que não fechou espalha-se pelo ciclo
        X[0] = ini
        X -= (X[-1] - ini) * (np.arange(T) / (T - 1))[:, None, None]
    return X, W


def aponta_tranca(c, M, D):
    """Ossos da trança a partir das direções (T, 3, 3): a chapa dela acompanha as costas."""
    R0, topo = M[P + "Spine2"][:, :3, :3], None
    for i, o in enumerate(TRANCA):
        k = c.m.cab[o]
        topo = A.apl(M[P + "Head"], k)[:, 0] if i == 0 else A.apl(M[TRANCA[i - 1]], k)[:, 0]
        R = PD.giro_minimo(vez(R0, A.nrm(c.m.cauda[o] - k)), D[:, i]) @ R0
        M[o] = A.afim(R, topo - vez(R, np.broadcast_to(k, topo.shape)))
    return M


def fecha(c, M, rel=None, ciclo=False, sai=0, entra=4, vento=None, puxa=None, segura=0.0, **kw):
    """Depois da túnica: a aljava na anca e a trança nas costas. Fora de ciclo saem do idle-loop e, com `sai`, voltam a ele. `segura` (0 a 1): a mão na boca da aljava tira o balanço."""
    T = len(M[P + "Hips"])
    q = np.arange(T)
    w = np.ones(T) if ciclo else suave(0, entra, q) * (1 - suave(T - 1 - sai, T - 1, q) if sai else 1)
    if ciclo and not hasattr(c, "pend"):
        c.pend = {}
    ini = None if ciclo and "tranca" not in c.pend else (c.pend["tranca"][0][0], c.pend["tranca"][1][0])
    X, W = tranca(c, M, ciclo, ini, vento=vento, **kw)
    D = A.nrm(np.diff(X[:, :4], axis=1))
    if ciclo:
        dif = D[-1] - D[0]                                                       # o que sobrar da emenda espalha-se pelo ciclo
        D = A.nrm(D - dif * (q / (T - 1))[:, None, None])
        c.pend.setdefault("tranca", (X, W)), c.pend.setdefault("tranca_d", D)
    else:
        D0 = c.pend["tranca_d"][(q - (T - 1)) % (len(c.pend["tranca_d"]) - 1)]
        D = A.nrm(D * w[:, None, None] + D0 * (1 - w[:, None, None])) if sai else D
    D = np.stack([A.nrm(A.gauss(D[:, i], .6, ciclo)) for i in range(3)], 1)
    if not ciclo:
        D[0] = c.pend["tranca_d"][0]
        if sai:
            D[-1] = c.pend["tranca_d"][0]
    aponta_tranca(c, M, D)
    o, z = "sec_aljava", np.zeros(T)
    ini = None
    if not ciclo:
        a, b = c.pend[o]
        n = len(a) - 1
        ini = (a[0], b[0], (a[1] - a[0]) * 30, (b[1] - b[0]) * 30)
    th, fi = A.pendulo(c.m, M, ALJAVA, z, ciclo, vento, ini=ini)
    k = 1 - np.broadcast_to(segura, (T,))
    th, fi = np.maximum(A.gauss(th, .8, ciclo), 0) * k, A.gauss(fi, .8, ciclo) * k
    if ciclo:
        c.pend.setdefault(o, (th, fi))
    else:
        j = np.where(q < T / 2, q % n, (q - (T - 1)) % n)
        th, fi = th * w + a[j] * (1 - w), fi * w + b[j] * (1 - w)
    M[o] = M[c.m.pai[o]] @ A.em_volta(ALJAVA.giro(th, fi), c.m.cab[o])
    print("   aljava: fora %.1f a %.1f°, lado %.1f°; trança: a prumo até %.0f°" % (th.min(), th.max(), abs(fi).max(), A.deg(np.arccos(np.clip(-D[..., 2], -1, 1))).max()))
    return M, rel


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """Uma ave parada no raso: quase nada, respira; no 30 a cabeça deita para ouvir e só no 44 os olhos vão; volta no 70. Dois dedos correm as penas das flechas."""
    T = 97
    C = Canais(T, c.f.parado)
    z, ar = np.zeros(T), onda(T, (2, 1, -.22))
    C.soma("quadril", np.c_[onda(T, (1, .005, 0)), onda(T, (1, .003, .2)), -.0015 - .0015 * onda(T, (2, 1, .25))])
    C.soma("quadril_r", np.c_[-.2 * ar, onda(T, (1, -.5, 0)), onda(T, (1, .6, .1))])
    C.soma("sp0", np.c_[-.3 * ar, onda(T, (1, .4, -.02)), z])
    C.soma("sp1", np.c_[-.8 * onda(T, (2, 1, -.25)), onda(T, (1, .3, -.05)), z])
    C.soma("sp2", np.c_[-.7 * onda(T, (2, 1, -.28)), z, onda(T, (1, -.4, .05))])
    C.soma("ombL", np.c_[z, -.8 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, .8 * onda(T, (2, 1, -.30)), z])
    deita = C.curva((1, 0), (24, 0), (32, 1), (62, 1), (74, 0), (97, 0))
    olha = C.curva((1, 0), (42, 0), (47, 1), (62, 1), (72, 0), (97, 0))
    C.soma("pesc", np.c_[.5 * onda(T, (2, 1, -.32)) - 2 * deita, 3 * deita, 6 * olha])
    C.soma("cabeca", np.c_[.4 * onda(T, (2, 1, -.36)) - 1 * deita, 8 * deita, 13 * olha])
    R0 = A.de_quat(C.padrao["arma_q"])
    C["arma_q"] = quat(A.eixo_ang(np.cross(R0[:, 2], [0, 0, 1.]), .7 * onda(T, (2, 1, -.27))) @ R0)
    corre = [onda(T, (4, 1, -.1 * i)) * C.curva((1, 0), (6, 1), (26, 1), (32, 0), (72, 0), (80, 1), (90, 1), (97, 0)) for i in range(2)]
    d = C["mao_deR"].copy()
    for i, w in enumerate(corre):                                                 # indicador e médio
        d[:, 3 * i] += 7 * w
        d[:, 3 * i + 1] += 9 * w
    C["mao_deR"] = d
    return C


NA_ALJAVA = np.array(PR.matriz_aljava())
_F5 = np.array(PR.matriz_flecha_na_aljava(5))
_F5[:3, 3] /= 1000
DISPARO = 22


def disparar(c):
    """Tira a flecha a direito da aljava, passa-a por fora do ombro, encaixa no 14, abre os braços num gesto só, aponta e larga no 22; a mão da corda voa para trás."""
    T, S = 50, DISPARO
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1)
    C.chaves("quadril", (1, None), (4, (.036, .010, -.018)), (9, (.044, .050, -.030)), (14, (.056, .024, -.040)), (20, (.080, .023, -.050)), (22, (.080, .023, -.050)), (25, (.080, .032, -.048)), (31, (.052, .024, -.038)), (39, (.034, .008, -.020)), (47, None), (50, None))
    C.chaves("quadril_r", (1, None), (4, (0, -2, -8)), (10, (0, 0, -34)), (15, (0, 0, -52)), (20, (0, 0, -68)), (25, (0, 0, -68)), (31, (0, 0, -42)), (39, (0, -1, -14)), (47, None), (50, None))
    tronco(C, (1, 0, 0, 0), (4, 3, -3, -2), (10, 0, 2, -6), (15, 3, 0, -14), (20, 5, 2, -21), (22, 5, 2, -21), (24, 4, 3, -24), (31, 1, 0, -14), (40, 0, 0, -4), (47, 0, 0, 0), (50, 0, 0, 0))
    olhar(C, (1, 0, 0, 0), (4, 5, -4, -10), (8, 3, -2, 8), (14, 4, 0, 32), (20, 0, 2, 43), (22, 0, 2, 43), (31, 0, 0, 30), (40, 0, 0, 8), (47, 0, 0, 0), (50, 0, 0, 0))
    C.chaves("ombL", (1, None), (14, (0, 0, -8)), (20, (0, 4, -10)), (25, (0, 4, -12)), (36, None), (50, None))
    C.chaves("ombR", (1, None), (4, (0, 3, 6)), (10, (0, 8, 0)), (15, (0, 0, 4)), (20, (0, 4, -26)), (22, (0, 4, -27)), (25, (0, 4, -31)), (33, (0, 0, -8)), (43, None), (50, None))
    # pés: o direito recua, o esquerdo abre meio passo para o alvo; na volta, ao contrário
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C.chaves("peR", (1, None), (2, None), (8.5, (-.100, .240)), (30, (-.100, .240)), (37, None), (50, None))
    C.chaves("altR", (1, 0), (2, 0), (5, .050), (8.5, 0), (30, 0), (33.5, .040), (37, 0), (50, 0))
    C.chaves("incR", (1, None), (5, -20), (8.5, -10), (11, 0), (28.5, 0), (32, -14), (37, None), (50, None))
    C.chaves("girR", (1, None), (8.5, 62), (30, 62), (37, None), (50, None))
    C.chaves("peL", (1, None), (10, None), (15.5, (.070, -.150)), (38, (.070, -.150)), (45, None), (50, None))
    C.chaves("altL", (1, 0), (10, 0), (12.5, .045), (15.5, 0), (38, 0), (41.5, .035), (45, 0), (50, 0))
    C.chaves("incL", (1, 0), (9.5, 0), (11.5, -10), (15, 12), (16.8, 0), (37, 0), (39.5, -10), (44, 6), (46, 0), (50, 0))
    C.chaves("girL", (1, None), (10, None), (15.5, 22), (38, 22), (45, None), (50, None))
    C["segue"] = C.curva((1, 1), (4, 0), (38, 0), (50, 1))[:, None]
    # corda: distância à pega (mm)
    C["puxa"] = ((q >= 14) & (q < S)).astype(float)[:, None]
    pux = C.curva((1, 150), (14, 150), (16, 235), (18.4, 410), (20, CHEIA), (21.5, CHEIA), (T, CHEIA)) / 1000
    # arco: pela posição do entalhe na corda, na mira
    a = math.radians(12)
    R = np.stack([(math.cos(a), 0, math.sin(a)), (0, 1., 0), (-math.sin(a), 0, math.cos(a))], -1)
    mira = (np.array(MIRA) - R @ np.array([NOCK[0], CHEIA / 1000, NOCK[1]])) * 1000
    b = math.radians(34)
    tomba = (-math.sin(b), 0, math.cos(b))
    arco(C, (1, None), (4, (240, -330, 1100), (.36, .16, .92), (.60, .78, -.2)), (8.9, (130, -430, 1200), (-.14, .10, .98), (.70, .71, 0)), (12, (62, -455, 1252), (-.44, .03, .90), (-.46, .88, .1)), (14, (30, -470, 1285), tomba, (-.40, .91, .1)), (16, (4, -510, 1322), (-.44, 0, .90), (-.16, .98, .06)), (20, mira, R[:, 2], (0, 1, 0)), (21.6, mira, R[:, 2], (0, 1, 0)),
         (23, mira + [0, -26, -4], R[:, 2], (-.30, .95, 0)), (25.5, mira + [2, -12, -10], R[:, 2], (-.60, .80, 0)), (28, mira + [20, 40, -60], (-.12, 0, 1), (-.64, .77, 0)), (31.8, (112, -468, 1235), (.07, .06, 1), (-.60, .80, 0)), (35.3, (173, -380, 1125), (.23, .14, .965), (.70, .71, -.1)), (43, None), (50, None))
    C.vibra = C.curva((1, 0), (S, 0), (S + 1, -.012), (S + 2, .009), (S + 3, -.005), (S + 4, 0), (T, 0))
    # entalhe: na aljava até o 10; do 14 ao tiro, na corda; no meio, por cima
    from scipy.interpolate import CubicSpline
    B = c.corpo(C)[0][P + "Hips"] @ NA_ALJAVA @ _F5
    sai = C.curva((1, 0), (4, 0), (7, .13), (10, SAI), (T, SAI)) * 1.0
    no_saco = B[:, :3, 3] - B[:, :3, 2] * sai[:, None]
    Ra, pa = A.de_quat(C["arma_q"]), C["arma_p"]
    na_corda = vez(Ra, np.c_[np.full(T, NOCK[0]), pux, np.full(T, NOCK[1])]) + pa
    k = np.r_[3:10, 13:22]
    via = [(12.0, VIA)]
    xs = np.r_[k + 1.0, [v[0] for v in via]]
    ys = np.r_[no_saco[3:10], na_corda[13:22], np.array([v[1] for v in via]) / 1000]
    o = xs.argsort()
    nock = CubicSpline(xs[o], ys[o])(np.clip(q, 4, S))
    D = -Ra[:, :, 1]                                                              # voo: para o lado de lá da corda
    w1, w2 = suave(9.6, 12.4, q)[:, None], suave(11.6, 14, q)[:, None]
    C["fle_d"] = A.nrm(B[:, :3, 2] * (1 - w1) + (np.array([-.10, -.93, -.34]) * (1 - w2) + D * w2) * w1)
    C["fle"] = ((q >= 4) & (q < S)).astype(float)[:, None]
    C.dispara = S
    # mão direita: dedos ao longo da flecha na aljava, para a frente ao erguê-la, na linha dela na corda
    f = np.stack([C.curva(*[(x[0], x[1][i]) for x in ((1, (.16, -.22, -.96)), (5, (.16, -.22, -.96)), (7.5, (.12, -.75, -.65)), (10, (.12, -.88, -.52)), (T, (.12, -.88, -.52)))]) for i in range(3)], -1)
    fd = vez(A.eixo_ang((0, 0, 1), np.full(T, 9.8)), D)                              # a mão puxa um pouco de lado e rolada, como o cotovelo alto pede
    nd = vez(A.eixo_ang(fd, np.full(T, -ROLA)), np.cross(Ra[:, :, 2], fd))
    f = A.nrm(A.nrm(f) * (1 - w2) + fd * w2)
    n = np.stack([C.curva(*[(x[0], x[1][i]) for x in ((1, (.35, .90, -.20)), (5, (.35, .90, -.20)), (7.5, (.85, .45, -.10)), (10, (.92, .10, -.25)), (T, (.92, .10, -.25)))]) for i in range(3)], -1)
    n = A.nrm(A.nrm(n) * (1 - w2) + nd * w2)
    palma = palma_do_gancho(c, nock, f, n)
    m = suave(1, 4, q)[:, None]
    solta = A.nrm(np.array([-.22, .95, .10]))
    for nome, v, voa in (("maoR", palma, None), ("dedR", f, None), ("palR", n, None)):
        par, w = C.padrao[nome], m if nome == "maoR" else suave(1, 5.5, q)[:, None]
        C[nome] = par * (1 - w) + v * w
    fim = C["maoR"][S - 2].copy()
    voo = [(S - 1, fim), (S, fim + solta * .045), (S + 1.6, fim + solta * .120 + [-.03, 0, -.004]), (S + 5, fim + solta * .150 + [-.06, 0, -.03])]
    ks = [*[(x, tuple(y)) for x, y in voo], (33, (-.330, .060, 1.200)), (41, (-.300, -.060, 1.060)), (47, None), (50, None)]
    V = {}
    for nome, kk in (("maoR", ks), ("dedR", [(S - 1, tuple(C["dedR"][S - 2])), (S + 2, (.10, -.96, .20)), (S + 6, (.25, -.92, .10)), (34, (.15, -.80, -.55)), (43, None), (50, None)]), ("palR", [(S - 1, tuple(C["palR"][S - 2])), (S + 3, (.80, .10, -.30)), (34, (.90, .10, .0)), (43, None), (50, None)])):
        g = C[nome].copy()
        C.chaves(nome, *kk)
        C[nome] = np.where(q[:, None] < S, g, C[nome])
    posturas(C, (1, None), (3.6, GANCHO), (S - .8, GANCHO), (S + .6, ABERTA), (S + 6, ABERTA), (38, SOLTA), (46, None), (50, None))
    ref = {"Right": c.ref["Right"] + np.c_[np.zeros((T, 2)), C.curva((1, 0), (5, 0), (11, 20), (15, COT), (23, COT), (34, 0), (T, 0))], "Left": c.ref["Left"] + C.curva((1, 0), (5, 0), (15, 1), (26, 1), (38, 0), (T, 0))[:, None] * np.array(ESQ, float)}      # cotovelo alto, na linha da flecha
    r = c.acao(C, entra=2, sai=6, sai_panos=8, ref=ref, minimo=-999., **ATIRA)
    print("   entalhe no gancho (mm):", {int(x): C.medida["gancho"][x - 1].round(0).tolist() for x in (13, 14, 16, 18, 20, 21)}, "disparo:", [(1000 * v).round(0).tolist() for v in C.disparo])
    return fecha(c, *r, sai=8, entra=3)


CHEIA, SAI = 500., .470
MIRA = (-.045, -.120, 1.462)
VIA = (-200, -370, 1400)
ATIRA = dict(lat=(-10, 130), torce=84, solto=np.array([14., 8, 20]))
ROLA, COT, ESQ = 45., -44., (-41, 49, 52)


def _arco_c(C, p, z, y, passo=None, giro=None):
    """Arco num ciclo: pega média (mm), direções e balanços por quadro; `passo` (T, 3) mm; `giro` (T, 3) graus."""
    T = C.T
    z = A.nrm(np.asarray(z, float))
    y = A.nrm(np.asarray(y, float) - z * (np.asarray(y, float) @ z))
    R = np.stack([np.cross(y, z), y, z], -1)
    C["arma_p"] = np.array(p, float) / 1000 + (0 if passo is None else passo / 1000)
    C["arma_q"] = quat((A.rot(giro) if giro is not None else np.eye(3)) @ np.broadcast_to(R, (T, 3, 3)))


def andar(c):
    """Passada comprida e calada: o tronco quase não mexe, a cabeça escuta, o pé pousa de fora para dentro; o arco vai na diagonal e a direita solta."""
    T = 31
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    C.fecha = True
    passada(C, "R", 0, v, .57, -.012, -.080, .060, 14, -38, -38, fora=8, abre=.018)
    passada(C, "L", .5, v, .57, -.012, .080, .060, 14, -38, -38, fora=8, abre=.018)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               1 = um lado, 2 = cada passo
    C["quadril"] = np.c_[-.018 * k(1, .30), .004 * k(2, .1), -.066 - .012 * k(2, .13)]
    C["quadril_r"] = np.c_[2 + .8 * k(2, .16), 3.0 * k(1, .27), 7.5 * k(1, .02)]
    C["sp0"] = np.c_[.8 + .6 * k(2, .20), -1.5 * k(1, .28), -3.2 * k(1, .05)]
    C["sp1"] = np.c_[.6 + .8 * k(2, .25), -1.3 * k(1, .31), -4.0 * k(1, .09)]
    C["sp2"] = np.c_[.4 + .7 * k(2, .30), -.8 * k(1, .34), -3.6 * k(1, .13)]
    C["pesc"] = np.c_[1.5 - .8 * k(2, .34), .8 * k(1, .36), 1.5 * k(1, .15) + 1]
    C["cabeca"] = np.c_[-3.5 - .9 * k(2, .40), 2 + .8 * k(1, .40), 1.6 * k(1, .18) + 2]
    C["ombL"] = np.c_[z, z + 1.0 * k(2, .32), 2.4 * k(1, .14)]
    C["ombR"] = np.c_[z, z - 1.0 * k(2, .32), 2.4 * k(1, .14)]
    C["segue"][:] = 1.
    # mão do arco: à frente quando o pé direito vai à frente (quadro 1); a ponta de cima arfa um pouco depois
    vai = k(1, .03)
    _arco_c(C, (300, -225, 985), (.31, .36, .88), (.80, .30, -.50), np.c_[6 * k(1, .1), -30 * vai, 9 * k(2, .10)], np.c_[3.0 * k(1, .16), 1.2 * k(2, .20), z])
    b = -vai                                                                     # 1 = mão direita à frente
    C["maoR"] = np.c_[-.352 + .018 * np.maximum(b, 0), -.030 - .165 * b, .905 + .055 * np.maximum(b, 0) ** 2 + .018 * np.maximum(-b, 0) ** 2]
    u = -k(1, .07)                                                               # os dedos atrasam
    C["dedR"] = np.c_[z + .06, -.10 - .34 * u, z - .95]
    C["palR"] = np.c_[z + .90, z + .35, z + .02]
    C["mao_deR"] = np.tile(np.array(SOLTA, float), (T, 1)) + np.outer(3 * k(1, .12), [1, 1, .5] * 4 + [0, 0, 0])
    C.vento = np.tile([0, 1.2, 0.], (T, 1))
    r = c.ciclo(C, vento=C.vento, tetos=TETO)
    return fecha(c, *r, ciclo=True, vento=C.vento)


def recuar(c):
    """`walk_back-loop`: recua de frente para o inimigo, de perfil como no tiro, flecha na corda a meia puxada. Pousa a ponta do pé e só depois o calcanhar; o arco e os olhos não largam o alvo:
    as pernas e a cintura engolem o passo. O esquerdo vai à frente; do 12 ao 22 passa para trás do direito, como numa marcha normal."""
    T = 29
    C, v = Canais(T, c.f.parado), VEL["walk_back-loop"]
    C.fecha = True
    passada(C, "R", 0, v, .62, .085, -.105, .055, -24, 12, -10, fora=42, abre=.012)
    passada(C, "L", .5, v, .62, -.085, .062, .055, -24, 12, -10, fora=6, abre=.012)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               1 = um lado, 2 = cada passo
    C["quadril"] = np.c_[.004 - .014 * k(1, .30), .012 + .006 * k(2, .1), -.082 - .011 * k(2, .13)]
    C["quadril_r"] = np.c_[3 + .8 * k(2, .16), 1.6 * k(1, .27), -34 - 4.5 * k(1, .03)]
    C["sp0"] = np.c_[2.2 + .7 * k(2, .20), .8 - .9 * k(1, .28), -4.5 + 1.8 * k(1, .06)]
    C["sp1"] = np.c_[2.4 + .8 * k(2, .25), .6 - .7 * k(1, .31), -5.0 + 1.6 * k(1, .09)]
    C["sp2"] = np.c_[2.0 + .6 * k(2, .30), .4 - .4 * k(1, .34), -5.0 + 1.1 * k(1, .12)]
    C["pesc"] = np.c_[-2.0 - .8 * k(2, .30), .4 * k(1, .34), 20 + .6 * k(1, .10)]
    C["cabeca"] = np.c_[-3.0 - 1.0 * k(2, .34), 2 + .5 * k(1, .38), 27 + .8 * k(1, .12)]
    C["ombL"] = np.c_[z, z + .6 * k(2, .32), z - 8]
    C["ombR"] = np.c_[z, z - .6 * k(2, .32), z + 2]
    C["segue"][:] = 0.
    # arco e corda parados no mundo, a respirar com o passo; a flecha fica na linha do inimigo
    C["puxa"], C["fle"] = np.ones((T, 1)), np.ones((T, 1))
    _arco_c(C, (-50, -520, 1270), (-.60, .02, .89), (-.02, .975, .07), np.c_[4 * k(1, .32), 5 * k(2, .15), -7 * k(2, .17)], np.c_[.7 * k(2, .24), .6 * k(1, .30), z])
    Ra = A.de_quat(C["arma_q"])
    pux = (232 + 5 * k(2, .30)) / 1000
    nock = vez(Ra, np.c_[np.full(T, NOCK[0]), pux, np.full(T, NOCK[1])]) + C["arma_p"]
    D = -Ra[:, :, 1]
    fd = vez(A.eixo_ang((0, 0, 1), np.full(T, 9.8)), D)
    nd = vez(A.eixo_ang(fd, np.full(T, -ROLA)), np.cross(Ra[:, :, 2], fd))
    C["fle_d"], C["maoR"], C["dedR"], C["palR"] = D, palma_do_gancho(c, nock, fd, nd), fd, nd
    C["mao_deR"] = np.tile(np.array(GANCHO, float), (T, 1))
    C.vento = np.tile([0, -.8, 0.], (T, 1))
    M, rel = c.ciclo(C, vento=C.vento, tetos=TETO)
    por_fora(c, M)
    return fecha(c, M, rel, ciclo=True, vento=C.vento, r=R_TRANCA + .009)


def por_fora(c, M):
    """No ciclo de recuar o joelho sobe contra a túnica e a outra perna estica-se para trás: a frente e a cauda andam com as coxas. Resolve três voltas e fica com a do meio, para a emenda fechar."""
    n = len(M[P + "Hips"]) - 1
    tres = lambda x: np.concatenate([x[:n], x[:n], x])  # noqa: E731
    for pano, ossos in ((["tunica_frente"], ["sec_saia_FE1", "sec_saia_FD1"]), (["tunica_tras"], ["sec_saia_T1"])):
        N = {o: tres(x) for o, x in M.items()}
        print("   túnica por fora da coxa (mm, graus):", c.desencosta(N, pano, PERNAS, ossos, folga=.005, custo=.3, liso=8.))
        for o in ossos:
            M[o] = N[o][n:2 * n + 1].copy()
            M[o][-1] = M[o][0]


def correr(c):
    """Corre como quem fura o mato: tronco 14° à frente, arco deitado ao longo da corrida, a direita tapa a boca da aljava para as flechas não baterem; a trança voa."""
    T = 19
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    C.fecha = True
    passada(C, "R", 0, v, .345, -.050, -.070, .17, 8, -34, -64, fora=6, abre=.02)
    passada(C, "L", .5, v, .345, -.050, .070, .17, 8, -34, -64, fora=6, abre=.02)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.014 * k(1, .20), .008 * k(2, .1), -.090 - .030 * k(2, .15)]
    C["quadril_r"] = np.c_[6 + 2.0 * k(2, .18), 3.0 * k(1, .18), 8 * k(1, .02)]
    C["sp0"] = np.c_[3 + 1.4 * k(2, .24), -1.7 * k(1, .20), -4.2 * k(1, .05)]
    C["sp1"] = np.c_[3 + 1.7 * k(2, .30), -1.5 * k(1, .23), -5.0 * k(1, .09)]
    C["sp2"] = np.c_[2 + 1.4 * k(2, .36), -.8 * k(1, .26), -4.6 * k(1, .13)]
    C["pesc"] = np.c_[-2 - 1.4 * k(2, .36), .9 * k(1, .30), 2.4 * k(1, .15)]
    C["cabeca"] = np.c_[-9 - 1.6 * k(2, .42), .9 * k(1, .34), 2.4 * k(1, .18)]
    C["ombL"] = np.c_[z, z + 1.6 * k(2, .36), 3 * k(1, .15)]
    C["ombR"] = np.c_[z, z - 1.6 * k(2, .36), 2 * k(1, .15)]
    C["segue"][:] = 0.
    vai = k(1, .03)
    _arco_c(C, (338, -140, 905), (.10, -.985, .13), (.80, .12, -.58), np.c_[8 * k(1, .1), -85 * vai, 16 * k(2, .32) + 16 * np.maximum(vai, 0)], np.c_[-7 * k(1, .10) + 2 * k(2, .3), z, 3 * k(1, .08)])
    na_aljava(c, C)
    C.vento = np.tile([0, 5.5, 0.], (T, 1))
    r = c.ciclo(C, vento=C.vento, tetos=TETO)
    return fecha(c, *r, ciclo=True, vento=C.vento, segura=.75)


def na_aljava(c, C, w=None):
    """A mão direita fica na boca da aljava, que vai com a anca: palma e direções presas ao quadril (com `segue` 0)."""
    Z = Canais(1, C.padrao)
    D = c.corpo(C)[0][P + "Hips"] @ np.linalg.inv(c.corpo(Z)[0][P + "Hips"])
    c.idle()
    I = c.C["idle-loop"]
    w = np.ones((C.T, 1)) if w is None else w[:, None]
    for n, ponto in (("maoR", True), ("dedR", False), ("palR", False)):
        x = vez(D[:, :3, :3], np.broadcast_to(I.padrao[n], (C.T, 3))) + (D[:, :3, 3] if ponto else 0)
        C[n] = C[n] * (1 - w) + x * w


def apanhar(c):
    """Encolhe o pescoço, vira o ombro esquerdo à pancada e recolhe o arco ao peito; um passo curto para trás e volta à perna esquerda."""
    T = 16
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (3, (.026, .020, -.030)), (5.5, (.000, .105, -.075)), (8.5, (.004, .092, -.066)), (14, None), (16, None))
    C.chaves("quadril_r", (1, None), (3, (-2, -2, -10)), (5.5, (-5, 0, -18)), (8.5, (-3, -1, -14)), (14, None), (16, None))
    tronco(C, (1, 0, 0, 0), (2.8, 11, -5, -9), (5.5, 23, -9, -18), (8, 16, -6, -13), (13.5, 0, 0, 0), (16, 0, 0, 0), atraso=.5)
    olhar(C, (1, 0, 0, 0), (2.8, 8, 8, 4), (5.5, 14, 11, 10), (8, -2, 5, 10), (11, -5, 0, 3), (14, 0, 0, 0), (16, 0, 0, 0))
    C.chaves("ombL", (1, None), (3, (0, -11, -8)), (5.5, (0, -13, -12)), (9, (0, -6, -8)), (14, None), (16, None))
    C.chaves("ombR", (1, None), (3, (0, 9, 0)), (5.5, (0, 11, 4)), (9, (0, 4, 0)), (14, None), (16, None))
    x, y = PARADO["peR"]
    C.chaves("peR", (1, None), (2, None), (5.5, (x - .005, y + .270)), (9.3, (x - .005, y + .270)), (13.3, None), (16, None))
    C.chaves("altR", (1, 0), (2, 0), (3.7, .045), (5.5, 0), (9.3, 0), (11.3, .032), (13.3, 0), (16, 0))
    C.chaves("incR", (1, None), (3.6, -12), (5.6, -14), (7, -4), (9, -6), (11, -20), (13.3, None), (16, None))
    C["segue"] = C.curva((1, 1), (3.5, 0), (11, 0), (15, 1), (16, 1))[:, None]
    arco(C, (1, None), (5.4, (172, -200, 1150), (.52, .06, .85), (.78, -.35, -.40)), (8.4, (185, -208, 1140), (.50, .08, .86), (.78, -.25, -.45)), (13.6, None), (16, None))
    direita(C, (1, None), (5.2, (-232, -215, 1175), (.55, -.60, .55), (.55, .75, .30)), (8.4, (-245, -205, 1130), (.45, -.70, .30), (.60, .75, .10)), (14, None), (16, None))
    posturas(C, (1, None), (4.6, SOLTA), (9, SOLTA), (14, None), (16, None))
    r = c.acao(C, entra=2, sai=4, sai_panos=5, entra_panos=2)
    return fecha(c, *r, sai=6, entra=2)


def alertar(c):
    """Avistou-o: a cabeça larga a escuta e vira de estalo, o corpo encolhe e recua; o arco sobe direito na esquerda, virado ao inimigo, e a direita aponta-o com dois dedos."""
    T = 37
    C = Canais(T, c.f.parado)
    xr, yr = PARADO["peR"]
    C.chaves("quadril", (1, None), (4.6, (.020, .055, -.012)), (8, (.012, .085, -.055)), (12.5, (.016, .055, -.085)), (22.5, (.016, .052, -.082)), (29, (.026, .020, -.040)), (35, None), (37, None))
    C.chaves("quadril_r", (1, None), (4.6, (-3, -2, -4)), (8.5, (0, 0, -14)), (12.5, (2, 0, -16)), (22.5, (2, 0, -16)), (30, (0, -1, -5)), (36, None), (37, None))
    tronco(C, (1, 0, 0, 0), (4.6, -8, 0, -2), (8.5, 0, 0, -5), (12.5, 9, -1, -3), (22.5, 9, -1, -3), (30, 2, 0, -1), (36, 0, 0, 0), (37, 0, 0, 0))
    olhar(C, (1, 0, 0, 0), (4.4, 7, -6, -14), (8.5, 0, -5, -1), (12.5, -10, -5, -1), (22.5, -10, -5, -1), (30, -2, -1, -6), (36, 0, 0, 0), (37, 0, 0, 0))
    C.chaves("ombL", (1, None), (4.4, (0, -10, -2)), (8, (0, -4, -6)), (12.5, (0, -1, -10)), (22.5, (0, -1, -10)), (32, None), (37, None))
    C.chaves("ombR", (1, None), (4.4, (0, 10, 2)), (8, (0, 4, 8)), (12.5, (0, 0, 16)), (22.5, (0, 0, 16)), (32, None), (37, None))
    C.chaves("peR", (1, None), (4, None), (8.5, (xr + .010, yr + .330)), (24, (xr + .010, yr + .330)), (29.5, None), (37, None))
    C.chaves("altR", (1, 0), (4, 0), (6.2, .055), (8.5, 0), (24, 0), (26.8, .038), (29.5, 0), (37, 0))
    C.chaves("incR", (1, None), (4, -20), (6.2, -8), (8.6, -14), (12, 0), (23, 0), (26, -14), (29.5, None), (37, None))
    C.chaves("girR", (1, None), (8.5, 34), (24, 34), (29.5, None), (37, None))
    C["segue"] = C.curva((1, 1), (3, 0), (27, 0), (36, 1), (37, 1))[:, None]
    arco(C, (1, None), (4.6, (235, -265, 1120), (.36, .20, .91), (.78, .40, -.45)), (8.5, (225, -420, 1230), (.22, .10, .97), (.80, .58, -.10)), (12.5, (268, -540, 1372), (.20, -.04, .98), (.78, .62, 0)), (22.5, (268, -538, 1368), (.20, -.04, .98), (.78, .62, 0)),
         (29, (232, -400, 1160), (.32, .16, .93), (.76, .55, -.30)), (35.5, None), (37, None))
    direita(C, (1, None), (4.4, (-262, -100, 1160), (.25, -.60, -.75), (.60, .75, .10)), (8.5, (-236, -290, 1330), (.10, -.98, .14), (.45, .10, -.88)), (12.4, (-160, -528, 1468), (.10, -.99, .02), (.30, .05, -.95)), (13.6, (-160, -522, 1464), (.10, -.99, .02), (.30, .05, -.95)), (22.5, (-160, -522, 1464), (.10, -.99, .02), (.30, .05, -.95)),
            (28.5, (-262, -330, 1250), (.15, -.85, -.45), (.70, .40, -.50)), (32, (-290, -150, 1120), (.22, -.45, -.85), (.55, .80, -.10)), (36, None), (37, None))
    posturas(C, (1, None), (4.4, SOLTA), (8.5, APONTA), (24, APONTA), (30, SOLTA), (36, None), (37, None))
    r = c.acao(C, entra=2, sai=6, sai_panos=8)
    return fecha(c, *r, sai=8, entra=2)


CORPO = ["cabeca", "cabelo", "tunica_corpo", "cinto", "calca_E", "calca_D"]


def deita_bacia(C, *ks):
    """Quadril por poses do mundo: (quadro, centro (m, a partir do descanso), para onde vai a espinha, para onde olha a barriga). None = parado."""
    ant, qs, ps = None, [], []
    for k in ks:
        if k[1] is None:
            R, p = A.rot(C.padrao["quadril_r"][None])[0], C.padrao["quadril"]
        else:
            u = A.nrm(np.array(k[2], float))
            b = -np.array(k[3], float)
            b = A.nrm(b - u * (b @ u))
            R, p = np.stack([np.cross(b, u), b, u], -1), np.array(k[1], float)
        x = quat(R[None])[0]
        ant = -x if ant is not None and x @ ant < 0 else x
        qs.append((k[0], tuple(ant))), ps.append((k[0], tuple(p)))
    C.padrao["_bacia"] = np.array([1., 0, 0, 0])
    C.chaves("_bacia", *qs), C.chaves("quadril", *ps)
    R = A.de_quat(C.pop("_bacia"))
    C.padrao.pop("_bacia")
    e = np.stack([np.arctan2(R[:, 2, 1], R[:, 2, 2]), np.arcsin(np.clip(-R[:, 2, 0], -1, 1)), np.arctan2(R[:, 1, 0], R[:, 0, 0])], -1)
    C["quadril_r"] = A.deg(np.unwrap(e, axis=0))


def arco_no_chao(c, C, de, bate):
    """O arco largado nunca entra no piso; a partir de `bate` fica pousado nele."""
    q = np.arange(1, C.T + 1)
    V = [m.V[m.verts("arco", "corda")] for m in (c.m, c.leve)]
    iR = np.linalg.inv(c.m.rest["sec_arco"])
    for _ in range(2):
        z = np.min([A.apl(A.afim(A.de_quat(C["arma_q"]), C["arma_p"]) @ iR, v)[..., 2].min(1) for v in V], 0) - .001
        C["arma_p"] = C["arma_p"] - np.c_[np.zeros((C.T, 2)), np.where(q >= bate, z, np.minimum(z, 0) * (q >= de))]


def morrer(c):
    """O golpe empurra-a, recua o passo de sempre e fica numa perna só; a mão abre e o arco cai. Aguenta-se um instante direita, o joelho esquerdo cede: anca, mão e costas batem por ordem. A mão esquerda ainda acha a trança."""
    T = 76
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1)
    deita_bacia(C, (1, None), (3.5, (.034, .035, -.040), (.02, .02, 1), (.02, -1, 0)), (8, (.060, .085, -.050), (.02, .07, 1), (-.12, -1, 0)), (12, (.098, .058, -.022), (.03, .02, 1), (-.10, -1, 0)), (15, (.112, .050, -.036), (.07, .02, 1), (-.08, -1, 0)),
                (18, (.150, .035, -.170), (.16, -.02, 1), (-.05, -1, 0)), (21, (.225, .030, -.480), (.32, -.02, .95), (0, -1, .05)), (24, (.300, .040, -.800), (.56, .02, .83), (.02, -.98, .16)), (26, (.325, .045, -.820), (.74, .04, .67), (.03, -.90, .40)),
                (29, (.340, .055, -.830), (.93, .07, .36), (.04, -.74, .67)), (32, (.350, .060, -.840), (.995, .08, .05), (.02, -.60, .80)), (36, (.352, .062, -.840), (1, .08, 0), (.0, -.62, .78)), (44, (.352, .062, -.840), (1, .08, 0), (.0, -.64, .77)), (76, (.352, .062, -.840), (1, .08, 0), (.0, -.64, .77)))
    tronco(C, (1, 0, 0, 0), (3, 9, 4, -4), (8, 5, -2, -2), (13, -4, 0, 0), (16, -1, -5, 0), (21, 14, -20, 2), (24, 18, -26, 0), (27, 14, -16, -12), (30, 6, -4, -26), (33, -3, 2, -38), (36, 0, 2, -36), (44, 0, 2, -36), (76, 0, 2, -36), atraso=.5)
    olhar(C, (1, 0, 0, 0), (3, 12, 6, -10), (8, 4, 2, -16), (13, -6, -2, -18), (16, 4, -6, -16), (21, 16, -18, -6), (25, 22, -24, -4), (30, 24, -12, 0), (34, -4, 0, 4), (36.5, 5, 0, 5), (39, 0, 0, 6), (48, 8, 0, 14), (56, 9, 0, 16), (61, 4, 0, 24), (65, -2, 4, 52), (68, -2, 4, 50), (76, -2, 4, 50))
    C.chaves("ombL", (1, None), (3, (0, -8, -6)), (12, (0, 2, 0)), (22, (0, -6, -6)), (26, (0, -14, -6)), (34, (0, -4, 0)), (50, (0, 0, -12)), (76, (0, 2, -12)))
    C.chaves("ombR", (1, None), (3, (0, 7, 4)), (12, (0, 0, 0)), (24, (0, 6, 4)), (32, (0, 18, -4)), (38, (0, 20, -6)), (76, (0, 20, -6)))
    # pernas: recua o direito, fica no esquerdo; cede, e as duas deitam-se dobradas para a esquerda dela
    (xl, yl), (xr, yr), z0 = PARADO["peL"], PARADO["peR"], c.m.cab[P + "LeftFoot"][2]
    C.chaves("peR", (1, None), (2, None), (7.5, (-.110, .230)), (76, (-.110, .230)))
    C.chaves("altR", (1, 0), (2, 0), (4.7, .055), (7.5, 0), (76, 0))
    C.chaves("incR", (1, None), (4.7, -14), (7.6, -16), (10, -10), (14, -26), (76, -26))
    C.chaves("girR", (1, None), (7.5, 26), (76, 26))
    C["pernaL"], C["pernaR"] = C.curva((1, 0), (16.5, 0), (20, 1), (76, 1))[:, None], C.curva((1, 0), (13, 0), (17, 1), (76, 1))[:, None]
    C.chaves("torL", (1, (xl, yl, z0)), (17, (xl, yl, z0)), (21, (.120, .030, z0)), (24, (.060, .020, .082)), (29, (-.060, .020, .075)), (36, (-.090, .110, .072)), (44, (-.100, .125, .070)), (76, (-.100, .125, .070)))
    C.chaves("torR", (1, (-.110, .270, .130)), (14, (-.110, .270, .130)), (19, (-.075, .235, .120)), (24, (-.100, .200, .130)), (29, (-.180, .140, .230)), (34, (-.190, .080, .200)), (40, (-.205, .010, .150)), (46, (-.210, 0, .145)), (76, (-.210, 0, .145)))
    C.chaves("rpeL", (1, (0, 0, 10)), (17, (0, 0, 10)), (21, (10, 18, 10)), (25, (26, 50, 6)), (30, (44, 74, 0)), (38, (58, 82, 0)), (76, (60, 82, 0)))
    C.chaves("rpeR", (1, (26, 0, -26)), (14, (26, 0, -26)), (20, (34, 14, -16)), (25, (36, 46, -6)), (30, (44, 72, 0)), (40, (54, 80, 0)), (76, (56, 80, 0)))
    C.chaves("jdL", (1, (.17, -.98, 0)), (17, (.17, -.98, 0)), (22, (.30, -.95, .10)), (26, (.12, -.98, .10)), (34, (-.05, -1, .02)), (76, (-.05, -1, .02)))
    C.chaves("jdR", (1, (-.35, -.94, 0)), (14, (-.35, -.94, 0)), (20, (-.05, -1, .10)), (25, (-.02, -.90, .45)), (31, (-.05, -.88, .50)), (40, (-.10, -.98, .22)), (76, (-.10, -.98, .20)))
    c.assentar(C, CORPO, 21, colar=30)
    # arco: a mão abre no 10; cai a prumo, bate de ponta no 20, tomba para o lado dela, salta e para
    C["segue"] = C.curva((1, 1), (3.5, 0), (T, 0))[:, None]
    z = lambda t: 1040 - 4900 * ((t - 10) / 30) ** 2  # noqa: E731
    arco(C, (1, None), (4, (225, -300, 1085), (.38, .20, .90), (.76, .30, -.50)), (8, (236, -345, 1050), (.30, .12, .95), (.70, .30, -.45)), (10, (240, -350, 1040), (.27, .10, .96), (.66, .32, -.45)), (13, (246, -372, z(13)), (.24, .04, .97), (.55, -.50, -.30)), (16, (252, -400, z(16)), (.26, 0, .97), (.35, -.85, 0)),
         (18.8, (258, -425, z(18.8)), (.32, -.01, .95), (.22, -.95, 0)), (20, (268, -438, 610), (.40, -.01, .92), (.18, -.97, 0)), (22, (330, -470, 520), (.62, 0, .78), (.10, -.99, 0)), (24.5, (430, -510, 300), (.90, 0, .42), (0, -1, .05)), (26.5, (470, -530, 30), (1, 0, .02), (0, -1, .10)), (28.4, (480, -545, 60), (1, .01, -.05), (0, -1, .02)), (30.4, (488, -552, 12), (1, .02, 0), (0, -1, 0)), (34, (490, -554, 12), (1, .02, 0), (0, -1, 0)), (76, (490, -554, 12), (1, .02, 0), (0, -1, 0)))
    salto = C.curva((1, 0), (26.5, 0), (28.4, .055), (30.4, 0), (31.4, .010), (32.4, 0), (T, 0))
    arco_no_chao(c, C, 18, 27)
    C["arma_p"][:, 2] += salto
    # mão esquerda: abre, vai atrás do arco, espeta-se no chão, acha a trança
    C["livreL"] = C.curva((1, 0), (9.6, 0), (12, 1), (T, 1))[:, None]
    C["soltaL"] = C.curva((1, 0), (8.5, 0), (10.5, 24), (T, 24))[:, None]
    C["mao_pesoL"] = C.curva((1, 0), (9.5, 0), (13, 1), (T, 1))[:, None]
    C["mao_deL"] = np.tile(np.array(SOLTA, float), (T, 1))
    C.chaves("mao_deL", (1, ABERTA), (30, ABERTA), (46, SOLTA), (55, SOLTA), (60, FECHA_PENA), (76, FECHA_PENA))
    G = AR.Solto
    C.solto = {
        "Left": G((9, 13), [
            (14, dict(U=(.30, -.60, -.74), dobra=32, roda=5, prona=20)),                                       # a mão aberta ainda vai atrás do arco
            (19, dict(U=(.62, -.45, -.64), dobra=34, roda=0, prona=35)),
            (24, dict(U=(.70, -.50, -.50), dobra=38, mao=(.735, -.330, .050), pal=(0, 0, -1), ded=(.6, -.8, 0))),
            (26, dict(U=(.72, -.48, -.50), dobra=48, mao=(.750, -.345, .026), pal=(0, 0, -1), ded=(.6, -.8, 0))),
            (29, dict(U=(.74, -.36, -.52), dobra=50, mao=(.785, -.375, .034), pal=(0, 0, -1), ded=(.7, -.7, 0), cot=.062)),
            (32, dict(U=(.75, -.30, -.55), dobra=50, mao=(.800, -.390, .034), pal=(0, 0, -1), ded=(.7, -.7, 0), cot=.066)),
            (38, dict(U=(.72, -.10, -.66), dobra=50, mao=(.800, -.390, .040), pal=(0, .3, -.9), ded=(.6, -.8, 0), cot=.072)),
            (45, dict(U=(.66, -.10, -.74), dobra=85, roda=20, prona=30, flete=12, mao=(.690, -.330, .230), cot=.078)),
            (52, dict(U=(.60, .0, -.80), dobra=112, roda=50, prona=45, flete=10, peito=True, mao=(.060, -.215, 1.215), pal=(0, 1, 0))),
            (57, dict(U=(.60, .0, -.80), dobra=112, roda=50, prona=45, flete=16, peito=True, mao=(.050, -.200, 1.195), pal=(0, 1, 0))),
            (76, None)]),
        "Right": G((1, 5), [
            (4, dict(U=(-.55, .10, -.83), dobra=70, roda=10, prona=10)),
            (9, dict(U=(-.74, -.10, -.66), dobra=52, prona=20)),                                               # abre-se para achar o equilíbrio
            (14, dict(U=(-.80, -.20, -.56), dobra=44, prona=35)),
            (20, dict(U=(-.90, -.35, -.10), dobra=50, roda=-20, prona=25)),
            (25, dict(U=(-.82, -.40, .40), dobra=62, roda=-40, prona=0, flete=-10)),
            (30, dict(U=(-.62, -.35, .70), dobra=52, roda=-40, prona=-20)),
            (34.6, dict(U=(-.62, -.10, .78), dobra=32, prona=-40, mao=(1.205, .540, .085), pal=(0, 0, 1), ded=(.80, .60, 0), cot=.055)),
            (39, dict(U=(-.62, -.10, .78), dobra=32, prona=-40, mao=(1.215, .550, .036), pal=(0, 0, 1), ded=(.80, .60, 0), cot=.055)),
            (76, None)])}
    posturas(C, (1, None), (4, SOLTA), (28, ABERTA), (40, SOLTA), (76, SOLTA))
    M, rel = c.acao(C, entra=2, entra_panos=1, sai=-1, chao=.045, chao_pano=22, quieto=68, lat=(-60, 95), largo="LR", solto=np.array([110., 14, 80]))
    # pano de trás: abre com a queda, ela senta-se nele, e volta para debaixo dela ao rolar
    H, k = M[P + "Hips"], c.m.cab["sec_saia_T1"]
    g = C.curva((1, 0), (15, 2), (19, 16), (22.5, 58), (25, 62), (29, 26), (34, -4), (42, -11), (76, -11))
    w = suave(13, 17, q)
    v = A.slerp(tr(H[:, :3, :3]) @ M["sec_saia_T1"][:, :3, :3], A.eixo_ang((1, 0, 0), g), w)
    M["sec_saia_T1"] = H @ A.afim(v, k - vez(v, np.broadcast_to(k, (T, 3))))
    # trança: por cima do ombro esquerdo, atravessada no peito, presa na mão
    # o tronco trava no chão e ela segue: por trás, à esquerda, por fora do ombro, pela frente, e cai no peito
    volta = ((24, ((-.030, .190, 1.420), (-.080, .240, 1.260), (-.130, .260, 1.090))), (27, ((.085, .170, 1.500), (.190, .210, 1.400), (.310, .200, 1.300))), (29, ((.120, .060, 1.560), (.250, .030, 1.600), (.390, -.030, 1.570))),
             (31, ((.120, -.050, 1.530), (.200, -.180, 1.480), (.240, -.320, 1.380))), (33, ((.100, -.050, 1.490), (.120, -.195, 1.400), (.090, -.290, 1.240))), (35.5, ((.092, -.030, 1.465), (.075, -.158, 1.330), (.020, -.190, 1.140))), (T, ((.092, -.030, 1.465), (.075, -.158, 1.330), (.020, -.190, 1.140))))
    pts = np.stack([np.stack([C.curva((1, volta[0][1][i][j]), *[(k, p[i][j]) for k, p in volta]) for j in range(3)], -1) for i in range(3)], 1)
    S = M[P + "Spine2"]
    conduz = (C.curva((1, 0), (18, 0), (26, 1), (T, 1)), np.einsum("tij,tkj->tki", S[:, :3, :3], pts) + S[:, None, :3, 3])
    fecha(c, M, rel, entra=2, chao=.0, so=["tunica_corpo", "tunica_frente", "tunica_tras", "cinto", "manga_E"], conduz=conduz, segura=suave(20, 26, q), amort=4.)
    aljava_escorrega(c, M, suave(33, 46, q))
    return M, rel


FECHA_PENA = dedos({"Index": (38, 62, 34), "Middle": (44, 66, 36), "Ring": (48, 66, 36), "Pinky": (52, 66, 34)}, (6, -22, 14))


# ==========================================================================
# A rendição
# ==========================================================================
CAIDO = (960, -300, 12), (1, .02, 0), (0, 1, 0)                                  # o arco no chão: pega (mm), lâmina de cima, lado da corda
MAO_ABERTA = dedos({"Index": (-2, 4, 2), "Middle": (0, 6, 3), "Ring": (2, 9, 5), "Pinky": (4, 11, 6)}, (-10, 12, 2))
RENDE = dict(quadril=(.036, 0, -.008), sp1=(-1.5, 0, 0), sp2=(-2, 0, 0), pesc=(-3, 0, -2), cabeca=(1, 1, 2), ombL=(0, 5, -4), ombR=(0, -5, 4), livreL=1, livreR=1, mao_pesoL=1, mao_pesoR=1, mao_deL=MAO_ABERTA, mao_deR=MAO_ABERTA,
             maoL=(.480, -.300, 1.170), maoR=(-.480, -.280, 1.210), dedL=(.50, -.72, .48), dedR=(-.50, -.70, .50), palL=(-.12, -.48, .86), palR=(.12, -.48, .86))


def rendida(c):
    """`yield-loop`: em pé, o peso todo na perna esquerda, mãos abertas e afastadas do corpo, pescoço esticado. Ainda escuta: a cabeça deita um pouco, e só depois os olhos medem a distância até a borda, de um lado e do outro. 6 s."""
    T = 181
    c.idle()
    C = Canais(T, c.f.parado | RENDE)
    z, ar = np.zeros(T), onda(T, (2, 1, -.25))
    C.soma("quadril", np.c_[onda(T, (1, .004, 0)), onda(T, (1, .003, .2)), -.001 + .0012 * ar])
    C.soma("quadril_r", np.c_[-.2 * ar, onda(T, (1, -.4, 0)), onda(T, (1, .6, .1))])
    C.soma("sp1", np.c_[-.6 * ar, onda(T, (1, .3, -.05)), z])
    C.soma("sp2", np.c_[-.5 * onda(T, (2, 1, -.28)), z, onda(T, (1, -.3, .05))])
    C.soma("ombL", np.c_[z, -.7 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, .7 * onda(T, (2, 1, -.30)), z])
    deita = C.curva((1, 0), (30, 0), (40, 1), (74, 1), (88, 0), (T, 0))
    mede = C.curva((1, 0), (52, 0), (58, -1), (78, -1), (86, 0), (118, 0), (124, .8), (138, .8), (147, 0), (T, 0))
    C.soma("pesc", np.c_[-1 * abs(mede), 2.5 * deita, 9 * mede])
    C.soma("cabeca", np.c_[1 * abs(mede), 6 * deita, 21 * mede])
    for k, s, f in (("L", 1, .0), ("R", -1, .06)):
        C.soma("mao" + k, np.c_[s * .003 * onda(T, (2, 1, -.2 + f)), z, .005 * onda(T, (2, 1, -.33 + f)) + .002 * onda(T, (3, 1, f))])
    arco(C, (1, *CAIDO), (T, *CAIDO))
    arco_no_chao(c, C, 1, 1)
    RE.maos_no_peito(c, C)
    M, rel = c.ciclo(C, vento=c.f.brisa(T), estica_livre=False)
    fecha(c, M, rel, ciclo=True)
    RE.guarda(c, C, M)
    return M, rel


def render(c):
    """`yield`: estende o arco para o lado, abre os dedos da esquerda e deixa-o cair (a ponta bate no 27, o arco inteiro no 37). A direita larga as penas, afasta-se da aljava e abre-se bem. Os olhos já estão nele."""
    T = 66
    c.idle()
    C = Canais(T, c.f.parado)
    fim = {k: v[0] for k, v in RE.laco(c)[0].items()}
    F = lambda k: tuple(fim[k])  # noqa: E731
    C.chaves("quadril", (1, None), (6, (.034, .010, -.016)), (15, (.046, .006, -.020)), (22, (.046, .004, -.018)), (36, (.040, 0, -.012)), (50, F("quadril")), (T, F("quadril")))
    C.chaves("quadril_r", (1, None), (6, (-1, -2, 2)), (15, (0, -4, 7)), (22, (0, -4, 7)), (38, (0, -3, 2)), (52, F("quadril_r")), (T, F("quadril_r")))
    for n, g in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.0)):
        C.chaves(n, (1, None), (6, (-1.5 * g, 1, 1)), (15, (0, 3 * g, 4 * g)), (22, (.5 * g, 3 * g, 4 * g)), (38, (-.5 * g, 1 * g, 1 * g)), (54, F(n)), (T, F(n)))
    # os olhos largam a escuta e ficam nele; só um relance ao arco que cai
    C.chaves("pesc", (1, None), (7, (-2, -1, -6)), (18, (-2, -1, -9)), (24, (0, 0, -8)), (30, (2, 1, 0)), (37, (2, 1, 0)), (47, F("pesc")), (T, F("pesc")))
    C.chaves("cabeca", (1, None), (7, (-1, -3, -9)), (18, (-1, -2, -11)), (24, (0, -1, -10)), (30, (7, 2, 6)), (37, (7, 2, 6)), (47, F("cabeca")), (T, F("cabeca")))
    C.chaves("ombL", (1, None), (8, (0, -2, 0)), (16, (0, -5, 4)), (24, (0, -3, 3)), (46, F("ombL")), (T, F("ombL")))
    C.chaves("ombR", (1, None), (10, (0, 4, 0)), (24, (0, 1, 2)), (46, F("ombR")), (T, F("ombR")))
    C.chaves("segue", (1, 1), (4, 0), (T, 0))
    # o arco: sai da frente do corpo para o lado, quase em pé; solto no 18, cai a prumo, bate de ponta no 27, tomba para fora, quica e para no 43
    z = lambda q: 1205 - 4900 * ((q - 18) / 30) ** 2  # noqa: E731
    (g, za, ya) = CAIDO
    arco(C, (1, None), (6, (330, -270, 1090), (.36, .16, .92), (.76, .45, -.40)), (12, (560, -250, 1185), (.20, .06, .98), (.60, .79, -.10)), (15.5, (640, -232, 1207), (.11, .02, .99), (.45, .89, 0)), (18, (642, -230, 1205), (.10, .02, .99), (.45, .89, 0)), (22, (650, -235, z(22)), (.13, .01, .99), (.45, .89, 0)),
         (26.4, (662, -242, z(26.4)), (.17, 0, .98), (.40, .91, 0)), (30, (720, -260, 660), (.48, .01, .88), (.10, .99, 0)), (33.5, (840, -285, 440), (.80, .02, .60), (-.02, 1, .02)), (37, (930, -297, 30), (1, .02, .0), (0, 1, 0)), (43, g, za, (0, 1, 0)), (T, g, za, (0, 1, 0)))
    arco_no_chao(c, C, 22, 38)
    C["arma_p"][:, 2] += C.curva((1, 0), (37, 0), (39, .042), (41.2, 0), (42.2, .008), (43.4, 0), (T, 0))
    C["livreL"] = C.curva((1, 0), (18, 0), (21, 1), (T, 1))[:, None]
    C["soltaL"] = C.curva((1, 0), (16, 0), (18.6, 40), (T, 40))[:, None]
    C["mao_pesoL"] = C.curva((1, 0), (17, 0), (20, 1), (T, 1))[:, None]
    C["mao_deL"] = np.tile(np.array(MAO_ABERTA, float), (T, 1))
    C.chaves("maoL", (1, (.60, -.24, 1.20)), (18, (.640, -.235, 1.205)), (22, (.628, -.245, 1.235)), (29, (.605, -.255, 1.225)), (44, F("maoL")), (T, F("maoL")))
    C.chaves("dedL", (1, (.80, -.55, 0)), (18, (.80, -.55, 0)), (23, (.86, -.48, .12)), (44, F("dedL")), (T, F("dedL")))
    C.chaves("palL", (1, (.3, .4, .85)), (18, (.0, -.2, .95)), (44, F("palL")), (T, F("palL")))
    direita(C, (1, None), (6, None), (12, (-345, -140, 1195), (.05, -.60, -.75), (.60, .75, -.10)), (19, (-455, -215, 1240), (-.25, -.90, .10), (.35, .10, -.6)), (30, (-520, -260, 1235), (-.55, -.70, .40), (.15, -.45, .85)))
    for k in ("maoR", "dedR", "palR"):
        w = suave(30, 46, np.arange(1, T + 1))[:, None]
        C[k] = C[k] * (1 - w) + fim[k] * w
    posturas(C, (1, None), (6, None), (13, SOLTA), (24, MAO_ABERTA), (T, MAO_ABERTA))
    RE.chega(c, C)
    M, rel = c.acao(C, entra=2, entra_panos=1, sai=-1, chao_pano=T, lat=(-10, 95))
    fecha(c, M, rel, entra=2)
    RE.funde(c, M, fixos=ARCO)
    return M, rel


def aljava_escorrega(c, M, w, passo=2.0):
    """Deitada, a aljava roda no cinto para as costas dela até pousar no chão; antes disso só fica fora do piso."""
    H, B, k = M[P + "Hips"], M["sec_aljava"].copy(), c.m.cab[P + "Hips"]
    ids = [(m, m.verts("aljava")) for m in (c.m, c.leve)]
    g = np.arange(0, 91, passo)
    T, th = len(H), np.zeros(len(H))
    G = A.em_volta(A.eixo_ang((0, 0, 1), -g), k)
    for t in range(18, T):
        X = H[t] @ G @ np.linalg.inv(H[t]) @ B[t]
        z = np.min([A.apl(X, m.V[i])[..., 2].min(1) for m, i in ids], 0)
        bom = np.nonzero(z >= .001)[0]
        th[t] = g[bom[-1]] if len(bom) else g[z.argmax()]                         # o mais que ela desce sem entrar no piso
    th = A.gauss(th, 1.2) * w
    M["sec_aljava"] = H @ A.em_volta(A.eixo_ang((0, 0, 1), -th), k) @ np.linalg.inv(H) @ B
    print("   aljava roda no cinto até %.0f°" % th.max())


def _livre(n, T):
    """1 nos quadros em que a mão está fora do arco: a régua não cobra contato."""
    q = np.arange(1, T + 1)
    return {"Left": (q > {"death": 9, "yield": 18}.get(n, 0 if n == "yield-loop" else T)) * 1.0, "Right": np.ones(T)}


PANOS = ["tunica_frente", "tunica_tras"]
TETO = {"sec_saia_FE1": 45, "sec_saia_FD1": 45, "sec_saia_T1": 35}
PERNAS = ["calca_E", "calca_D"]
FICHA = A.Ficha(
    slug="sancha-rodrigues", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=PE.RAIO_PEGA, minimo=PZ.MINIMO, pega=pega, prona=.5, parado=PARADO, vel=VEL,
    props=("sec_arma", *ARCO, "sec_aljava", *TRANCA), montado=montado,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": disparar, "hit": apanhar, "alert": alertar, "death": morrer, "walk_back-loop": recuar, "yield": render, "yield-loop": rendida},
    obst={"Head": ("cabeca",), "Spine2": ("tunica_corpo",), "Spine1": ("tunica_corpo",), "Hips": ("tunica_corpo", "tunica_frente", "tunica_tras", "cinto", "aljava")}, obst_alto={"Spine2": ("tunica_corpo",), "Spine1": ("tunica_corpo",)},
    polegares={"Left": "fecha"},
    r_alto=.050, r_ante=.042, r_mao=.030,
    op={"Right": dict(torce=60, dobra=48, lat=(6, 80), humano=4, liso=12, solto=np.array([18., 8, 60])), "Left": dict(torce=60, dobra=40, lat=(-10, 70), humano=4, liso=12)},
    grupos=lambda: [A.Grupo([A.Painel("sec_saia_FE1", PZ.EIXOS["sec_saia_FE1"], 60, w=9.0, z=.42, lado=4, coxa="Left", copia=.3), A.Painel("sec_saia_FD1", PZ.EIXOS["sec_saia_FD1"], 60, w=9.0, z=.42, lado=4, coxa="Right", copia=.3),
                             A.Painel("sec_saia_T1", PZ.EIXOS["sec_saia_T1"], 50, w=8.5, z=.40, lado=6)], PANOS, PERNAS, .004, alav=.06)],
    brisa=lambda T: np.c_[onda(T, (1, .4, .1), (3, .3, .4)), onda(T, (1, .4, 0), (2, .3, .2)), np.zeros(T)],
    acerto_idle=lambda c, M: fecha(c, M, ciclo=True),
    sem_mao=_livre, casca_fora=("sec_arma",),
    quadro={"attack": (2.4, (0, -.30, .92)), "alert": (2.3, (0, -.25, .92)), "death": (3.1, (.40, -.10, .55)), "yield": (2.7, (.35, -.20, .85)), "yield-loop": (2.7, (.35, -.20, .85))},
    poses_rig=[("idle-loop", 1), ("walk-loop", 5), ("run-loop", 5), ("attack", 9), ("attack", 21), ("hit", 5), ("alert", 13), ("death", 76)],
    medir=dict(arma=["arco", "corda"], pano=[*PANOS, "tunica_frente_beira", "tunica_frente_avesso", "tunica_tras_beira", "tunica_tras_avesso", "tunica_fresta", "camisa_nesga", "forro", "cinto", "aljava", "tranca", "pena"],
               mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               apoios=dict(pe_E=(["sapato_E"], ["LeftFoot", "LeftToeBase"], 1, 17), pe_D=(["sapato_D"], ["RightFoot", "RightToeBase"], 8, 13)),
               corpo_todo=["cabeca", "cabelo", "mao_E", "mao_D", "punho_E", "punho_D", "manga_E", "manga_D", "tunica_corpo", *PANOS, "cinto", "calca_E", "calca_D", "sapato_E", "sapato_D"],
               pares={"braco_tunica": (["mao_E", "mao_D", "punho_E", "punho_D"], ["tunica_corpo"]), "tranca_costas": (["tranca", "pena"], ["tunica_corpo", "tunica_tras"]), "arco_corpo": (["arco"], ["tunica_corpo", "tunica_frente", "tunica_tras", "calca_E", "calca_D", "cabeca"]),
                      "flecha_corpo": (["flecha"], ["tunica_corpo", "cabeca"]), "corda_cara": (["corda"], ["cabeca", "tunica_corpo"])},
               cobre={"perna_tunica": (PERNAS, PANOS, .95)}))


if __name__ == "__main__":
    A.principal(FICHA, sys.argv[1:])
