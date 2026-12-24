"""Animações do Pero (setor Animador): oito ações a 30 fps, iguais nas duas versões. Código comum em
../camponeses/comum/animacao.py.

    python3 personagens/pero-anes/animacao.py base TRAB                        # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py casca TRAB                                                # malha nova: refaz acerto_casca.json (ver animacao.md, Regerar)
    ... animacao.py bracos TRAB [ação ...]                                     # ombro, cotovelo e punho dentro do alcance humano
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão

Mangual: o cabo é `sec_arma`; o pau pende dele por `sec_elo` e `sec_pirtigo` e é um pêndulo com peso, chão e corpo (`comum/pendurado.py`).
Pontas da touca: `sec_touca`, outro pêndulo.
"""
import os
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import modelo as X  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import animacao as A, articulado as AR, pouso  # noqa: E402
from comum import pendurado as PD  # noqa: E402
from comum.animacao import P, Canais, onda, passada, quat, suave, vez  # noqa: E402

PARADO = dict(quadril=(0, .060, -.030), quadril_r=(6, 0, 0), sp0=(14, 0, 0), sp1=(18, 0, 0), sp2=(14, 0, 0), ombL=(.34, -2.25, -6.85), ombR=(.34, 2.25, 6.85), pesc=(-18.34, 0, 0), cabeca=(-26.38, 0, 0),
              peL=(.150, .010), peR=(-.150, .010), girL=20, girR=22, joeL=14, joeR=14, pegaL=700, pegaR=330)
VEL = {"walk-loop": .66, "run-loop": 1.55}
PAU, PENDULO = .798, .54                                                         # m: do elo à ponta do pau; comprimento do pêndulo simples que bate com ele


def pega(s):
    """Ponto do eixo curvo do cabo a s mm do pé, no referencial do cabo (m)."""
    return np.array([PR.ponto(float(x)) for x in np.atleast_1d(s)]) / 1000


# ==========================================================================
# Cabo, pau e pontas da touca
# ==========================================================================
def pelas_palmas(D, E, sD, sE, giro=0.):
    """(R, posição da origem) com a palma direita em D (s sD) e a esquerda na linha de E (s sE), em mm."""
    a, b = np.array(D, float) / 1000, np.array(E, float) / 1000
    pa, pb = pega(sD)[0], pega(sE)[0]
    z = A.nrm(b - a)
    x = A.nrm(np.array([0, 0, 1.]) - z * z[2])
    R = A.eixo_ang(z, giro) @ np.stack([x, np.cross(z, x), z], -1)
    R = R @ PD.giro_minimo(pb - pa, np.array([0, 0, 1.]))
    return R, a - R @ pa


def pelo_ponto(p, s, eixo, cima):
    """(R, origem) com o ponto s mm do cabo em p (mm), a ponta para `eixo` e o +X do cabo para `cima`."""
    z = A.nrm(np.array(eixo, float))
    x = np.array(cima, float)
    x = A.nrm(x - z * (x @ z))
    R = np.stack([x, np.cross(z, x), z], -1)
    return R, np.array(p, float) / 1000 - R @ pega(s)[0]


def cabo(C, s0, *ks):
    """(quadro, (R, origem) ou None = parado). O que anda em curva lisa é o ponto do cabo a s0 mm do pé."""
    pq, pp, loc = C.padrao["arma_q"], C.padrao["arma_p"], pega(s0)[0]
    qs, ps, ant = [], [], pq
    for q, k in ks:
        R, o = (A.de_quat(pq), pp) if k is None else k
        x = quat(np.asarray(R)[None])[0]
        ant = -x if x @ ant < 0 else x
        qs.append((q, ant)), ps.append((q, R @ loc + o))
    C.chaves("arma_q", *qs), C.chaves("arma_p", *ps)
    C["arma_p"] = C["arma_p"] - vez(A.de_quat(C["arma_q"]), np.broadcast_to(loc, (C.T, 3)))


def pousa(c, C, ks, folga=0.0):
    """Nos quadros em que `ks` (T,) vale 1, o ponto mais baixo do cabo fica no piso; antes e depois, nunca abaixo dele."""
    Ma = A.afim(A.de_quat(C["arma_q"]), C["arma_p"]) @ np.linalg.inv(c.m.rest["sec_arma"])
    z = np.min([A.apl(Ma, m.V[m.verts("cabo")])[..., 2].min(1) for m in (c.m, c.leve)], 0) - folga
    C["arma_p"] = C["arma_p"] - np.c_[np.zeros((C.T, 2)), np.where(ks > 0, z * ks + np.minimum(z, 0) * (1 - ks), np.minimum(z, 0))]


def montado(c, M, C):
    """O pau pendurado do cabo pelo elo e as pontas da touca."""
    if hasattr(C, "solto"):                                                      # na queda os braços vão pelas juntas
        AR.aplicar(c, M, C)
    T, I = C.T, getattr(c, "pend_idle", None)
    fecha, e_idle, volta = getattr(C, "fecha", False), getattr(C, "e_idle", False), getattr(C, "volta", 0)

    def ini(k):
        return None if fecha or I is None else (I[k][0][0], I[k][1][0])

    def fim(k, d):
        """Os últimos `volta` quadros entram no balanço do idle-loop."""
        if fecha or not volta:
            return d
        w = suave(T - 1 - volta, T - 1, np.arange(T))[:, None]
        return A.nrm(d * (1 - w) + I[k][0][(np.arange(T) - (T - 1)) % (len(I[k][0]) - 1)] * w)

    guarda = {}
    # pau
    A0 = c.m.rest["sec_arma"]
    Ma = M["sec_arma"] @ A0
    piv = A.apl(Ma, np.array([0, 0, PR.PIVO_ELO / 1000]))[:, 0]
    eixo = Ma[:, :3, 2]
    co = [(A.apl(Ma, pega(0)[0])[:, 0], A.apl(Ma, pega(1100)[0])[:, 0], PE.RAIO_CABO)]
    for l in A.LADOS:
        co.append((A.apl(M[P + l + "Leg"], c.m.cab[P + l + "Leg"])[:, 0], A.apl(M[P + l + "Leg"], c.m.cab[P + l + "Foot"])[:, 0], .060))
    d = PD.pendular(piv, PENDULO, fecha, amort=getattr(C, "amort", 1.6), corpo=co, raio=.023, chao=0., raio_chao=getattr(C, "raio_chao", .027), comp=PAU, ini=ini("pau"), puxa=getattr(C, "pau", None), lim=(eixo, 160.), elo=PR.PASSO / 1000, salto=.42)
    guarda["pau"] = (d, PD.pendular.vel.copy())
    d = fim("pau", d)
    E0, P0 = (np.array(x) for x in PR.elos())
    B0 = A0 @ E0
    for o in ("sec_elo", "sec_pirtigo"):
        M[o] = np.zeros((T, 4, 4))
    for t in range(T):
        u = Ma[t, :3, :3].T @ d[t]
        g, r = np.degrees(np.arccos(np.clip(u[2], -1, 1))), np.degrees(np.arctan2(u[1], u[0]))
        E, Q = (np.array(x) for x in PR.elos(g / 2, g / 2, r))
        M["sec_elo"][t] = Ma[t] @ E @ np.linalg.inv(B0)
        M["sec_pirtigo"][t] = Ma[t] @ E @ Q @ np.linalg.inv(B0 @ P0)
    if e_idle:
        c.pend_idle = guarda
    M["sec_touca"] = pontas_da_touca(c, M, C)


def pontas_da_touca(c, M, C):
    """As pontas da touca pendem do queixo: pano leve, que o ar trava logo; uma ida e volta e assenta."""
    o, H, T, I = "sec_touca", M[P + "Head"], C.T, getattr(c, "touca_idle", None)
    fecha, volta = getattr(C, "fecha", False), getattr(C, "volta", 0)
    piv = A.apl(H, c.m.cab[o])[:, 0]
    peito = (A.apl(M[P + "Spine2"], np.array([0, -.075, 1.20]))[:, 0], A.apl(M[P + "Spine2"], np.array([0, -.045, 1.31]))[:, 0], .055)
    co = [peito, (*(A.apl(H, np.array(p))[:, 0] for p in ((0, -.010, 1.400), (0, -.055, 1.500))), .066)]                    # peito, queixo e cara
    for l in A.LADOS:                                                            # braço que passa à frente do queixo
        E, W = A.apl(M[P + l + "ForeArm"], c.m.cab[P + l + "ForeArm"])[:, 0], A.apl(M[P + l + "Hand"], c.m.cab[P + l + "Hand"])[:, 0]
        co += [(E, W, .046), (W, A.apl(M[P + l + "Hand"], c.m.cauda[P + l + "Hand"])[:, 0], .040)]
    d = PD.pendular(piv, .06, fecha, amort=15., corpo=co, raio=.006, comp=.085, chao=0., raio_chao=.008, ini=None if fecha or I is None else (I[0][0], I[1][0]), vento=getattr(C, "vento", None), salto=0)
    if getattr(C, "e_idle", False):
        c.touca_idle = (d, PD.pendular.vel.copy())
    elif not fecha and volta:
        w = suave(T - 1 - volta, T - 1, np.arange(T))[:, None]
        d = A.nrm(d * (1 - w) + I[0][(np.arange(T) - (T - 1)) % (len(I[0]) - 1)] * w)
    return PD.apontar(H, c.m.cab[o], c.m.cauda[o] - c.m.cab[o], d)


def tronco(C, *ks, atraso=.4):
    """Tronco somado ao parado: (quadro, inclina para a frente, para a esquerda, gira para a esquerda), repartido pelas três vértebras."""
    for i, (n, g) in enumerate((("sp0", .35), ("sp1", .35), ("sp2", .30))):
        C.chaves(n, *[(min(max(k[0] + (atraso * i if 1 < k[0] < C.T else 0), 1), C.T), tuple(g * x for x in k[1:4])) for k in ks], mais=True)


def olhar(C, *ks):
    """Pescoço e cabeça somados ao parado: (quadro, abaixa, inclina para a esquerda, vira para a esquerda)."""
    for n, g, d in (("pesc", .42, 0), ("cabeca", .58, .5)):
        C.chaves(n, *[(min(max(k[0] + (d if 1 < k[0] < C.T else 0), 1), C.T), tuple(g * x for x in k[1:4])) for k in ks], mais=True)


PARADO["arma_q"], PARADO["arma_p"] = (lambda R, o: (quat(R[None])[0], o))(*pelas_palmas((-250, -190, 850), (-65, -505, 906), 330, 700))


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """Conta os vizinhos: a cabeça vai devagar de um lado ao outro, com um aceno em cada um; as costas respiram; o peso troca de pé; o pau quase não balança."""
    T = 91
    C = Canais(T, c.f.parado)
    C.fecha = C.e_idle = True
    z, ar = np.zeros(T), onda(T, (2, 1, -.20))
    C.soma("quadril", np.c_[onda(T, (1, .020, .05)), z, -.003 - .003 * onda(T, (2, 1, .30))])
    C.soma("quadril_r", np.c_[-.3 * ar, onda(T, (1, -1.2, .05)), onda(T, (1, 1.0, .1))])
    C.soma("sp0", np.c_[-.3 * ar, onda(T, (1, .8, .0)), z])
    C.soma("sp1", np.c_[-1.1 * onda(T, (2, 1, -.23)), onda(T, (1, .8, -.03)), z])
    C.soma("sp2", np.c_[-1.0 * onda(T, (2, 1, -.26)), onda(T, (1, .5, -.06)), z])
    C.soma("ombL", np.c_[z, -1.2 * onda(T, (2, 1, -.28)), z])
    C.soma("ombR", np.c_[z, 1.2 * onda(T, (2, 1, -.28)), z])
    vira = C.curva((1, 0), (12, .55), (20, 1), (29, 1), (40, .25), (48, -.25), (58, -1), (67, -1), (79, -.55), (91, 0))
    aceno = sum(np.exp(-((np.arange(T) - q) / 2.6) ** 2) for q in (22, 43, 61, 82))
    C.soma("pesc", np.c_[1.0 * ar + 1.0 * aceno, 1.5 * vira, 11 * vira])
    C.soma("cabeca", np.c_[.6 * onda(T, (2, 1, -.30)) + 3.2 * aceno, 1.5 * vira, 15 * np.roll(np.r_[vira[:-1]], 1)[np.arange(T) % (T - 1)]])
    C["segue"][:] = .8
    return C


def _no_ciclo(C, D, E, dD, dE, sD=330, sE=700):
    """Cabo no ciclo: palmas em D e E com o balanço dD, dE (T, 3) em mm."""
    Rs, os_ = zip(*[pelas_palmas(np.array(D) + dD[t], np.array(E) + dE[t], sD, sE) for t in range(C.T)])
    C["arma_q"], C["arma_p"] = quat(np.array(Rs)), np.array(os_)
    C["pegaR"][:], C["pegaL"][:] = sD, sE


def andar(c):
    """Passo curto e chato, bamboleio para fora no joelho torto; o tronco quase não sobe e a cabeça fica nivelada."""
    T = 41
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    C.fecha = True
    passada(C, "R", 0, v, .66, .020, -.140, .036, 7, -20, -16, fora=22, abre=.030)
    passada(C, "L", .5, v, .66, .020, .140, .036, 7, -20, -16, fora=20, abre=.030)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               1 = um lado, 2 = cada passo
    C["quadril"] = np.c_[-.036 * k(1, .30), .048 + .005 * k(2, .1), -.057 - .007 * k(2, .13)]
    C["quadril_r"] = np.c_[6 + .8 * k(2, .16), 4.2 * k(1, .27), 5.0 * k(1, .02)]
    C["sp0"] = np.c_[14 + .8 * k(2, .20), -3.0 * k(1, .28), -2.6 * k(1, .05)]
    C["sp1"] = np.c_[18 + 1.0 * k(2, .25), -2.4 * k(1, .31), -3.0 * k(1, .09)]
    C["sp2"] = np.c_[14 + .9 * k(2, .30), -1.2 * k(1, .34), -2.6 * k(1, .13)]
    C["pesc"] = np.c_[-18.3 - 1.0 * k(2, .32), 1.5 * k(1, .34), 1.6 * k(1, .13)]
    C["cabeca"] = np.c_[-26.4 - 1.2 * k(2, .36), 1.8 * k(1, .38), 1.8 * k(1, .16)]
    C["ombL"] = np.c_[z + .3, -2.3 + 1.2 * k(2, .32), -6.9 + 2.0 * k(1, .14)]
    C["ombR"] = np.c_[z + .3, 2.3 - 1.2 * k(2, .32), 6.9 + 2.0 * k(1, .14)]
    C["segue"][:] = .7
    _no_ciclo(C, (-255, -170, 850), (-125, -510, 913), np.c_[4 * k(1, .2), 3 * k(2, .10), 6 * k(2, .28)], np.c_[3 * k(1, .22), 3 * k(2, .10), 8 * k(2, .38)])
    C.amort = 3.2
    C.vento = np.tile([0, .7, 0.], (T, 1))
    return c.ciclo(C, vento=C.vento, tetos=TETO)


def correr(c):
    """Trote apressado de velho: passos miúdos, quase sem voo, cotovelos colados; a camisa bate atrás."""
    T = 25
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    C.fecha = True
    passada(C, "R", 0, v, .47, .010, -.120, .075, 6, -26, -34, fora=18, abre=.022)
    passada(C, "L", .5, v, .47, .010, .120, .075, 6, -26, -34, fora=16, abre=.022)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.022 * k(1, .22), .030 + .006 * k(2, .1), -.070 - .018 * k(2, .15)]
    C["quadril_r"] = np.c_[8 + 1.4 * k(2, .18), 3.6 * k(1, .20), 6.5 * k(1, .02)]
    C["sp0"] = np.c_[15 + 1.3 * k(2, .24), -2.4 * k(1, .22), -3.4 * k(1, .05)]
    C["sp1"] = np.c_[19 + 1.6 * k(2, .30), -2.0 * k(1, .25), -4.0 * k(1, .09)]
    C["sp2"] = np.c_[14 + 1.4 * k(2, .36), -1.0 * k(1, .28), -3.4 * k(1, .13)]
    C["pesc"] = np.c_[-19.5 - 1.7 * k(2, .36), 1.3 * k(1, .30), 2.2 * k(1, .13)]
    C["cabeca"] = np.c_[-27.5 - 2.0 * k(2, .42), 1.6 * k(1, .34), 2.2 * k(1, .16)]
    C["ombL"] = np.c_[z + .3, -2.3 + 1.8 * k(2, .36), -7.5 + 2.2 * k(1, .14)]
    C["ombR"] = np.c_[z + .3, 2.3 - 1.8 * k(2, .36), 7.5 + 2.2 * k(1, .14)]
    C["segue"][:] = .7
    _no_ciclo(C, (-255, -170, 860), (-125, -496, 978), np.c_[5 * k(1, .2), 5 * k(2, .10), 10 * k(2, .32)], np.c_[8 * k(1, .22), 5 * k(2, .10), 13 * k(2, .42)])
    C.amort = 2.4
    C.vento = np.tile([0, 3.0, 0.], (T, 1))
    return c.ciclo(C, vento=C.vento, tetos=TETO)


def atacar(c):
    """O pau por cima da cabeça e para baixo, na cabeça ou no ombro de um homem de pé: meio passo, o cabo sobe com o pau atrasado, o pau passa por cima e cai no alvo; o peso puxa o velho um passo adiante, e ele se recompõe."""
    T = 47
    C = Canais(T, c.f.parado)
    C.volta, C.amort = 15, 2.6
    C.chaves("quadril", (1, None), (4, (.008, .070, -.050)), (8, (.006, .045, -.056)), (12, (.010, -.030, -.034)), (14, (.012, -.075, -.032)), (17, (.020, -.185, -.070)), (20, (.018, -.260, -.112)), (23, (.012, -.270, -.108)), (28, (.004, -.110, -.070)), (34, (0, .040, -.050)), (41, None), (47, None))
    C.chaves("quadril_r", (1, None), (4, (6, 0, -6)), (8, (5, 0, -13)), (13, (0, 0, -8)), (17, (9, 0, 4)), (20, (12, 0, 5)), (24, (11, 0, 3)), (30, (7, 0, 0)), (41, None), (47, None))
    tronco(C, (1, 0, 0, 0), (4, 3, 0, -8), (8, -2, 0, -16), (12.5, -19, 0, -9), (14, -17, 0, -5), (17, 5, 0, 5), (20, 17, 0, 6), (23, 17, 0, 4), (29, 6, 0, 0), (35, 0, 0, 0), (41, 0, 0, 0), (47, 0, 0, 0))
    olhar(C, (1, 0, 0, 0), (4, -1, 0, 12), (8, 4, 0, 27), (12.5, 18, 0, 16), (14, 15, 0, 11), (17, -8, 0, -8), (20, -19, 0, -10), (24, -16, 0, -6), (30, -5, 0, 0), (36, 0, 0, 0), (47, 0, 0, 0))
    C.chaves("ombL", (1, None), (8, (.3, 0, -14)), (13, (0, -16, -10)), (17, (0, -10, -16)), (20, (0, 2, -18)), (28, (0, 0, -12)), (39, None), (47, None))
    C.chaves("ombR", (1, None), (8, (.3, 0, 0)), (13, (0, 14, 12)), (17, (0, 8, 14)), (20, (0, -2, 14)), (28, (0, 0, 9)), (39, None), (47, None))
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C.chaves("peL", (1, None), (8.5, None), (13.5, (xl - .010, yl - .300)), (29, (xl - .010, yl - .300)), (34.5, None), (47, None))
    C.chaves("altL", (1, 0), (8.5, 0), (11, .055), (13.5, 0), (29, 0), (31.8, .036), (34.5, 0), (47, 0))
    C.chaves("incL", (1, 0), (8, 0), (9.8, -12), (13, 8), (14.6, 0), (28.6, 0), (30.4, 8), (34, -10), (36, 0), (47, 0))
    C.chaves("peR", (1, None), (17.5, None), (21.5, (xr - .010, yr - .200)), (23, (xr - .010, yr - .200)), (28, None), (47, None))
    C.chaves("altR", (1, 0), (17.5, 0), (19.5, .040), (21.5, 0), (23, 0), (25.5, .040), (28, 0), (47, 0))
    C.chaves("incR", (1, 0), (12, 0), (16, -18), (18.5, -20), (21, 4), (22, 0), (22.8, 0), (24.6, 6), (27.6, -8), (29, 0), (47, 0))
    C["segue"] = C.curva((1, 1), (6, 0), (T, 0))[:, None]
    f = pelas_palmas
    cabo(C, 515, (1, None), (8, f((-262, -120, 840), (-240, -400, 890), 330, 620)), (11, f((-228, -225, 910), (-218, -480, 1100), 330, 660)), (13.3, f((-224, -345, 985), (-174, -570, 1275), 330, 700)), (14.5, f((-218, -382, 992), (-162, -618, 1268), 330, 700)), (17, f((-182, -510, 945), (-130, -826, 1125), 330, 700)),
         (20, f((-198, -575, 850), (-108, -885, 905), 330, 665)), (23, f((-204, -560, 822), (-110, -858, 850), 330, 650)), (28, f((-226, -400, 830), (-112, -690, 862), 330, 660)), (35, f((-246, -215, 846), (-76, -520, 896), 330, 690)), (41, None), (47, None))
    C.chaves("pegaL", (1, None), (8, 620), (11, 660), (13.3, 700), (17, 700), (20, 665), (23, 650), (28, 660), (35, 690), (41, None), (47, None))
    C["soltaL"] = 10 * C.curva((1, 0), (3, 1), (7, 1), (8.5, .4), (10, .8), (13, .3), (17, 0), (22, 0), (26, .8), (36, .8), (40, 0), (47, 0))[:, None]
    # o pau: solto até o 10, conduzido por cima do 11 ao 17; no 17 bate, perde a força e escorrega do alvo até o 25; depois, só o peso
    k = {10: (-.03, -.08, -1), 11: (-.32, .06, -.95), 12: (-.64, .24, -.73), 13: (-.87, .42, -.25), 14: (-.76, .40, .51), 15: (-.40, .02, .92), 16: (-.13, -.70, .70), 17: (.04, -1, -.06), 18: (.04, -.95, -.30), 19: (.03, -.85, -.53), 20: (.02, -.73, -.68), 21: (.01, -.61, -.79), 22: (0, -.49, -.87), 23: (0, -.38, -.92), 24: (0, -.29, -.96), 25: (0, -.21, -.98), 26: (0, -.15, -.99)}
    w, d = np.zeros(T), np.tile([0, 0, -1.], (T, 1))
    for q, x in k.items():
        d[q - 1] = A.nrm(np.array(x, float))
        w[q - 1] = {10: .02, 11: .08, 12: .50, 25: .3, 26: 0}.get(q, 1.0)
    C.pau = (w, d)
    return c.acao(C, entra=3, sai=7, sai_panos=9)


def trabalhar(c):
    """Malha o cereal: deixa cair e recua: meio passo, o cabo sobe num arco pela direita com o pau atrasado, o pau passa por cima e cai de peso; a ponta bate no chão, salta, e ele recua no compasso, arrastando-o."""
    T = 62
    C = Canais(T, c.f.parado)
    C.volta = 18
    C.chaves("quadril", (1, None), (4, (.010, .050, -.045)), (8, (.010, -.010, -.050)), (12, (.012, -.040, -.030)), (14, (.015, -.060, -.024)), (17, (.025, -.115, -.086)), (18.6, (.025, -.125, -.106)), (21, (.020, -.105, -.082)), (27, (.012, .010, -.060)), (33, (0, .045, -.050)), (38, (0, .060, -.040)), (46, None), (62, None))
    C.chaves("quadril_r", (1, None), (4, (6, 0, -6)), (8, (6, 0, -14)), (13, (2, 0, -10)), (17, (9, 0, -8)), (19, (10, 0, -7)), (26, (7, 0, -4)), (36, (6, 0, -2)), (46, None), (62, None))
    tronco(C, (1, 0, 0, 0), (4, 3, 0, -8), (8, 1, 0, -17), (13, -13, 0, -8), (14.5, -12, 0, -5), (17, 10, 0, 0), (18.8, 14, 0, 1), (21, 8, 0, 0), (28, 5, 0, -3), (38, 2, 0, -2), (48, 0, 0, 0), (62, 0, 0, 0))
    olhar(C, (1, 0, 0, 0), (4, -1, 0, 10), (8, 0, 0, 27), (13, 8, 0, 16), (15, 6, 0, 10), (17, -10, 0, 8), (18.8, -4, 0, 6), (22, -8, 0, 6), (30, -4, 0, 5), (42, 0, 0, 2), (50, 0, 0, 0), (62, 0, 0, 0))
    C.chaves("ombL", (1, None), (8, (.3, 0, -16)), (14, (0, -12, -14)), (17, (0, 2, -20)), (18.8, (0, 6, -20)), (26, (0, 0, -14)), (40, None), (62, None))
    C.chaves("ombR", (1, None), (8, (.3, 0, 0)), (14, (0, 9, 14)), (17, (0, -2, 16)), (18.8, (0, -6, 16)), (26, (0, 0, 10)), (40, None), (62, None))
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C.chaves("peL", (1, None), (3, None), (8, (xl - .010, yl - .220)), (21, (xl - .010, yl - .220)), (27, None), (62, None))
    C.chaves("altL", (1, 0), (3, 0), (5.5, .045), (8, 0), (21, 0), (24, .038), (27, 0), (62, 0))
    C.chaves("incL", (1, 0), (2.6, 0), (4.5, -12), (7.4, 8), (9, 0), (20.5, 0), (22.5, 8), (26, -10), (28.5, 0), (62, 0))
    C.chaves("peR", (1, None), (9, None), (13, (xr, yr - .090)), (29, (xr, yr - .090)), (35, None), (62, None))
    C.chaves("altR", (1, 0), (9, 0), (11, .030), (13, 0), (29, 0), (32, .036), (35, 0), (62, 0))
    C.chaves("incR", (1, 0), (7, 0), (9.5, -14), (13, -4), (17, -14), (19, -14), (24, 0), (28.5, 0), (30.5, 6), (34, -8), (36.5, 0), (62, 0))
    C["segue"] = C.curva((1, 1), (6, 0), (T, 0))[:, None]
    f = pelas_palmas
    cabo(C, 515, (1, None), (8, f((-260, -130, 830), (-245, -417, 859), 330, 620)), (11, f((-228, -240, 850), (-222, -525, 985), 330, 660)), (13.4, f((-222, -395, 895), (-172, -660, 1138), 330, 700)), (14.6, f((-214, -412, 900), (-164, -678, 1152), 330, 700)), (17, f((-200, -430, 790), (-103, -698, 772), 330, 600)), (18.8, f((-202, -430, 765), (-104, -697, 738), 330, 600)),
         (21, f((-204, -418, 785), (-106, -688, 768), 330, 600)), (28, f((-228, -290, 810), (-108, -560, 800), 330, 615)), (36, f((-245, -215, 838), (-88, -515, 868), 330, 660)), (44, f((-250, -192, 850), (-72, -505, 912), 330, 690)), (52, None), (62, None))
    C.chaves("pegaL", (1, None), (8, 620), (11, 660), (13.4, 700), (14.6, 700), (17, 600), (21, 600), (28, 615), (36, 660), (44, 690), (52, None), (62, None))
    C["soltaL"] = 10 * C.curva((1, 0), (3, 1), (7, 1), (8.5, .4), (10, .8), (13, .5), (14.6, .6), (16, .8), (17, 0), (22, 0), (26, .8), (44, .8), (50, 0), (62, 0))[:, None]
    # o pau: solto até o 10, conduzido por cima do 11 ao 17, e de novo só o peso
    k = {10: (-.03, -.06, -1), 11: (-.32, .05, -.95), 12: (-.66, .18, -.73), 13: (-.90, .32, -.30), 14: (-.84, .30, .45), 15: (-.50, .02, .87), 16: (-.18, -.66, .73), 17: (.05, -1, -.02), 18: (.05, -.72, -.70)}
    w, d = np.zeros(T), np.tile([0, 0, -1.], (T, 1))
    for q, x in k.items():
        d[q - 1] = A.nrm(np.array(x, float))
        w[q - 1] = {10: .02, 11: .08, 12: .50, 18: 0}.get(q, 1.0)
    C.pau = (w, d)
    return c.acao(C, entra=3, sai=10, sai_panos=9)


def apanhar(c):
    """A curva aumenta, o joelho esquerdo cede, o pé direito recua; a cabeça baixa e volta a erguer-se, teimosa."""
    T = 22
    C = Canais(T, c.f.parado)
    C.volta = 12
    (x, y) = PARADO["peR"]
    C.chaves("quadril", (1, None), (3, (.010, .068, -.055)), (7, (.018, .100, -.096)), (10, (.015, .096, -.088)), (17, None), (22, None))
    C.chaves("quadril_r", (1, None), (3, (6, 1, 2)), (7, (6, 4, 5)), (10, (6, 3, 4)), (17, None), (22, None))
    tronco(C, (1, 0, 0, 0), (3, 6, 1, 3), (6.5, 11, 3, 6), (9, 9, 2, 5), (16, -2, 0, 0), (19, 0, 0, 0), (22, 0, 0, 0))
    olhar(C, (1, 0, 0, 0), (3.5, 12, 0, 0), (7, 22, 3, -3), (10, 12, 2, -3), (14, -7, 0, 0), (18, -3, 0, 0), (21, 0, 0, 0), (22, 0, 0, 0))
    C.chaves("peR", (1, None), (2, None), (6, (x - .010, y + .120)), (11.5, (x - .010, y + .120)), (16, None), (22, None))
    C.chaves("altR", (1, 0), (2, 0), (4, .030), (6, 0), (11.5, 0), (13.8, .028), (16, 0), (22, 0))
    C.chaves("incR", (1, 0), (2, 0), (4, -8), (6.5, -6), (11, -6), (13, -8), (16.5, 0), (22, 0))
    C.chaves("joeL", (1, None), (3, None), (7, 26), (11, 24), (17, None), (22, None))
    C["segue"] = C.curva((1, 1), (5, .5), (12, .5), (18, 1), (T, 1))[:, None]
    f = pelas_palmas
    cabo(C, 515, (1, None), (6, f((-252, -165, 838), (-68, -468, 938), 330, 690)), (9, f((-252, -168, 840), (-68, -472, 932), 330, 690)), (17, None), (22, None))
    C.chaves("pegaL", (1, None), (6, 690), (9, 690), (17, None), (22, None))
    return c.acao(C, entra=2, sai=5, sai_panos=6, entra_panos=2)


ABERTA = [2, 6, 4, 4, 8, 4, 6, 10, 6, 8, 14, 8, 2, -8, 4]                                    # mão espalmada: para aí
SOLTA = [16, 24, 12, 24, 26, 10, 28, 28, 10, 30, 26, 10, 4, -4, 6]


def alertar(c):
    """Avistou-o: o susto endireita-lhe as costas; dá um passo de lado, ergue o mangual na direita e abre o braço esquerdo, barrando a passagem. O pau balança pendurado, ao lado da cabeça."""
    T = 39
    C = Canais(T, c.f.parado)
    C.volta, C.amort = 10, 3.0
    C.chaves("quadril", (1, None), (4.6, (0, .100, -.012)), (8.5, (.026, .094, -.048)), (12.5, (.040, .084, -.066)), (23, (.040, .082, -.064)), (30, (.014, .070, -.046)), (36, None), (39, None))
    C.chaves("quadril_r", (1, None), (4.6, (1, 0, 0)), (12.5, (3, 0, -4)), (23, (3, 0, -4)), (33, None), (39, None))
    tronco(C, (1, 0, 0, 0), (4.6, -15, 0, 0), (8.5, -15, 0, 0), (12.5, -11, 1, 2), (23, -11, 1, 2), (30, -3, 0, 0), (37, 0, 0, 0), (39, 0, 0, 0))
    olhar(C, (1, 0, 0, 0), (4.4, 12, 0, 0), (8.5, 10, 0, 2), (12.5, 5, 0, 2), (23, 5, 0, 2), (30, 1, 0, 0), (37, 0, 0, 0), (39, 0, 0, 0))
    C.chaves("ombL", (1, None), (4.4, (0, -13, -4)), (8.5, (0, -9, 2)), (12.5, (0, -5, 6)), (23, (0, -5, 6)), (33, None), (39, None))
    C.chaves("ombR", (1, None), (4.4, (0, 13, 4)), (8.5, (0, 9, 6)), (12.5, (0, 7, 6)), (23, (0, 7, 6)), (33, None), (39, None))
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C.chaves("peL", (1, None), (5, None), (9.5, (xl + .110, yl)), (25, (xl + .110, yl)), (30, None), (39, None))
    C.chaves("altL", (1, 0), (5, 0), (7.2, .045), (9.5, 0), (25, 0), (27.5, .032), (30, 0), (39, 0))
    C["segue"] = C.curva((1, 1), (4, 0), (28, 0), (38, 1), (39, 1))[:, None]
    f = pelas_palmas
    cabo(C, 420, (1, None), (4.6, f((-262, -215, 960), (-120, -470, 1080), 350, 700)), (8.5, f((-310, -245, 1085), (-300, -400, 1470), 420, 830)), (12.5, f((-335, -262, 1140), (-405, -350, 1535), 440, 850)), (23, f((-335, -262, 1136), (-405, -352, 1531), 440, 850)), (28, f((-300, -235, 1010), (-235, -480, 1255), 390, 760)), (33, f((-256, -196, 866), (-78, -505, 935), 335, 700)), (36.5, None), (39, None))
    C.chaves("pegaR", (1, None), (4.6, 350), (8.5, 420), (12.5, 440), (23, 440), (28, 390), (33, 335), (36.5, None), (39, None))
    C["livreL"] = C.curva((1, 0), (3.4, 0), (8, 1), (25.5, 1), (33.5, 0), (39, 0))[:, None]
    C["soltaL"] = 35 * C.curva((1, 0), (2.5, 0), (4.5, 1), (30, 1), (34, 0), (39, 0))[:, None]
    C["mao_deL"], C["mao_pesoL"] = np.tile(np.array(ABERTA, float), (T, 1)), C.curva((1, 0), (4, 0), (10, 1), (25, 1), (31, 0), (39, 0))[:, None]
    # o pau: conduzido do 3 ao 24, para não dar a volta por cima; atrasa na subida, balança para fora e pende
    k = {3: (.02, -.10, -1), 6: (.20, -.30, -.93), 9: (.34, -.22, -.90), 12: (-.06, -.02, -1), 14.5: (-.30, .06, -.95), 18: (-.04, 0, -1), 21: (.08, -.03, -1), 25: (0, -.02, -1), 28: (-.12, .10, -1)}
    C.pau = (C.curva((1, 0), (2, 0), (4, 1), (24, 1), (28, 0), (T, 0)), A.nrm(np.stack([C.curva((1, x0), *[(q, x[i]) for q, x in k.items()], (T, x0)) for i, x0 in enumerate((0, -.08, -1))], 1)))
    # o braço esquerdo varre de dentro para fora e para de lado, a palma para o inimigo
    ini = A.apl(A.afim(A.de_quat(C["arma_q"]), C["arma_p"]), pega(700)[0])[:, 0]
    vai = C.curva((1, 0), (3.4, 0), (12.5, 1), (24, 1), (33.5, 0), (39, 0))[:, None]
    C["maoL"] = ini * (1 - vai) + np.array([.620, -.290, 1.110]) * vai + np.array([.06, -.17, -.07]) * np.sin(np.pi * vai) ** 2
    C["dedL"] = A.nrm(np.array([-.8, -.55, -.1]) * (1 - vai) + np.array([.72, -.22, .66]) * vai)
    C["palL"] = A.nrm(np.array([-.3, .3, -.9]) * (1 - vai) + np.array([.22, -.94, -.10]) * vai)
    return c.acao(C, entra=2, sai=5, sai_panos=8)


CORPO = ["cabeca", "touca", "touca_barra", "camisa_corpo", "calca_E", "calca_D", "sapato_E", "sapato_D"]
# pose final da `death`, já apoiada: as pernas caídas para a esquerda, o peito aberto para cima, os dois ombros, a nuca e os braços no chão
FIM = dict(quadril=(0.3291, 0.3198, -0.705), quadril_r=(92.51, 118.1, 70.21), sp0=(-5.098, 3.006, -12.59), sp1=(-5.664, 3.34, -13.99), sp2=(-6.231, 3.674, -15.39), pesc=(4.058, -1.537, 7.968), cabeca=(2.372, -2.39, 24), ombL=(0, 0, -8), ombR=(0, 0, 8),
           torL=(-0.318, 0.5537, 0.07004), torR=(-0.1609, 0.2717, 0.09854), rpeL=(-10.34, 85.18, -75.49), rpeR=(129.5, 55.74, 73.47), jdL=(-0.4083, -0.9116, 0.04808), jdR=(0.3759, -0.8077, -0.4543))
# a perna direita na pose final: o joelho desce para os pés, a coxa sai da frente da barriga e a barra da camisa vê-se inteira
PERNA_D = dict(torR=(-.246, .305, .09854), jdR=(.2825, -.831, -.479))


def morrer(c):
    """Senta-se, como em fim de malha, e deita: tenta o passo atrás e o pé não responde; o cabo vira bengala; desce agarrado a ele e senta; larga; a mão vai ao alecrim, o queixo desce; escorrega para a esquerda e fica."""
    T = 80
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1)
    C.amort = 2.0
    C.chaves("quadril", (1, None), (3, (0, .040, -.055)), (7, (-.006, .085, -.070)), (12, (-.010, .080, -.080)), (15, (-.010, .090, -.110)), (22, (-.010, .200, -.400)), (28, (-.005, .310, -.640)), (32, (0, .345, -.760)), (34, (0, .345, -.755)), (48, (0, .345, -.755)), (52, (.030, .345, -.750)), (57, (.150, .335, -.745)), (62, (.300, .320, -.760)), (66, (.335, .320, -.770)), (80, (.335, .320, -.770)))
    C.chaves("quadril_r", (1, None), (3, (10, 0, 2)), (8, (7, 0, 0)), (15, (10, 0, 0)), (22, (22, 0, 0)), (28, (8, 0, 0)), (32, (-14, 0, 0)), (36, (-12, 0, 0)), (48, (-14, 0, 0)), (52, (-12, 10, 2)), (57, (-4, 42, 4)), (62, (4, 78, 4)), (66, (6, 85, 4)), (80, (6, 85, 4)))
    tronco(C, (1, 0, 0, 0), (3, 9, 0, 3), (8, 2, 0, -4), (15, -4, 0, -8), (22, 2, 0, -6), (30, 8, 0, -4), (33, 22, 0, -4), (37, 14, 0, -2), (46, 20, 0, 0), (50, 22, 2, 0), (54, 18, 14, 2), (58, 12, 18, 4), (62, 8, 6, 6), (66, 6, 2, 6), (80, 6, 2, 6), atraso=.6)
    olhar(C, (1, 0, 0, 0), (3.5, 14, 0, 0), (8, 6, 0, -8), (15, 4, 0, -10), (24, 10, 0, -6), (32, 14, 0, 0), (34.5, 28, 0, 0), (38, 22, 0, 4), (47, 46, 2, 6), (51, 48, 4, 6), (56, 40, -10, 4), (61, 26, -12, 2), (65, 30, 10, 0), (80, 30, 10, 0))
    C.chaves("ombL", (1, None), (15, (0, -6, -16)), (32, (0, -10, -14)), (42, (0, -6, -12)), (58, (0, -12, -18)), (80, (0, -12, -18)))
    C.chaves("ombR", (1, None), (15, (0, 6, 14)), (32, (0, 10, 12)), (44, (0, 2, 6)), (62, (0, 2, 16)), (80, (0, 2, 18)))
    # pés: o direito tenta recuar e só arrasta; sentado, os calcanhares escorregam; no tombo, as pernas vão atrás
    (xl, yl), (xr, yr), z0 = PARADO["peL"], PARADO["peR"], c.m.cab[P + "LeftFoot"][2]
    C.chaves("peR", (1, None), (4, None), (8, (xr - .010, yr + .050)), (80, (xr - .010, yr + .050)))
    C.chaves("incR", (1, 0), (3, 0), (6, -14), (9, 0), (80, 0))
    C.chaves("joeL", (1, None), (15, None), (32, 30), (80, 30)), C.chaves("joeR", (1, None), (15, None), (32, 30), (80, 30))
    C["pernaL"] = C["pernaR"] = C.curva((1, 0), (30, 0), (36, 1), (80, 1))[:, None]
    C.chaves("torL", (1, (xl, yl, z0)), (34, (xl, yl, z0)), (47, (.240, -.330, .062)), (56, (.200, -.290, .062)), (62, (-.020, -.190, .062)), (69, (-.110, .010, .062)), (80, (-.112, .012, .062)))
    C.chaves("torR", (1, (xr - .01, yr + .05, z0)), (34, (xr - .01, yr + .05, z0)), (48, (-.185, -.345, .062)), (58, (-.160, -.300, .075)), (64, (-.170, -.200, .170)), (70, (-.060, -.060, .180)), (80, (-.060, -.058, .177)))
    C.chaves("rpeL", (1, (0, 0, 20)), (34, (0, 0, 20)), (47, (-14, 6, 34)), (55, (-8, 24, 30)), (63, (16, 78, 6)), (69, (34, 86, 0)), (80, (34, 86, 0)))
    C.chaves("rpeR", (1, (0, 0, -22)), (34, (0, 0, -22)), (48, (-14, -6, -34)), (57, (-4, 10, -26)), (65, (20, 70, -4)), (70, (32, 78, 0)), (80, (32, 78, 0)))
    C.chaves("jdL", (1, (.42, -.9, .1)), (34, (.42, -.7, .6)), (47, (.45, -.2, .87)), (55, (.55, -.4, .7)), (63, (.0, -.98, .05)), (80, (0, -1, 0)))
    C.chaves("jdR", (1, (-.42, -.9, .1)), (34, (-.42, -.7, .6)), (48, (-.45, -.2, .87)), (57, (-.1, -.5, .86)), (65, (.05, -.98, .15)), (80, (.05, -.99, .08)))
    pouso.deita(C, 53, 66, FIM, cabeca=3, pernas=2)
    c.assentar(C, CORPO, 24, colar=33)
    C["quadril"] = C["quadril"] - np.c_[np.zeros((T, 2)), .012 * suave(60, 68, np.arange(1, T + 1))]    # a camisa e a carne cedem: sem isto ele fica 1 cm no ar
    u = suave(56, 70, q)[:, None]                                            # depois de assentar: o resto do corpo não se mexe
    for n, x in PERNA_D.items():
        C[n] = C[n] * (1 - u) + np.array(x) * u
    # cabo: vira bengala à direita dele; depois cai para a frente, ao lado da perna
    b, b2, L, back = (-255, -350, 14), (-350, -360, 14), pelo_ponto, (0, 1, 0)          # ao cair, o pé do cabo salta para fora
    C["segue"] = C.curva((1, 1), (5, 0), (T, 0))[:, None]
    cabo(C, 900, (1, None), (4, pelas_palmas((-262, -190, 845), (-100, -480, 950), 330, 675)), (8.5, L((-385, -340, 240), 0, (.22, -.36, .90), (0, .8, .5))), (13, L(b, 0, (.01, -.03, .99), back)), (15, L(b, 0, (.02, .02, .99), back)), (22, L(b, 0, (.08, .24, .97), back)), (28, L(b, 0, (.09, .40, .91), back)), (32, L(b, 0, (.10, .44, .89), back)), (35, L(b, 0, (.08, .32, .95), back)),
         (39, L(b, 0, (-.02, -.18, .98), (0, .98, .18))), (43, L(b2, 0, (-.10, -.75, .66), (0, .66, .75))), (46, L(b2, 0, (-.13, -1, .006), (0, 0, 1))), (47.5, L(b2, 0, (-.13, -1, .045), (0, 0, 1))), (49, L(b2, 0, (-.13, -1, .006), (0, 0, 1))), (54, L(b2, 0, (-.13, -1, .003), (.3, 0, .95))), (80, L(b2, 0, (-.13, -1, .003), (.3, 0, .95))))
    # o pau volta por fora e encosta no cabo no 15; na queda, cai de lado e assenta no 51
    w, d = np.zeros(T), np.tile([0, 0, -1.], (T, 1))
    for i, x, g in ((5, (.43, -.14, -.89), 0), (6, (.30, -.22, -.93), .15), (7, (.06, -.30, -.95), .6), (8, (-.20, -.34, -.92), 1), (9, (-.42, -.30, -.85), 1), (10, (-.52, -.26, -.80), 1), (11, (-.55, -.18, -.80), 1), (12, (-.50, -.08, -.86), 1), (13, (-.40, .02, -.92), 1), (14, (-.28, .06, -.96), 1), (15, (-.18, .08, -.98), .4), (16, (-.18, .08, -.98), 0),
                    (34, (.26, .48, -.84), 0), (35, (.24, .52, -.82), .03), (36, (.20, .44, -.87), .3), (37, (.17, .35, -.92), .8), (38, (.16, .30, -.94), 1), (39, (.18, .31, -.93), 1), (40, (.24, .36, -.90), 1), (41, (.33, .42, -.84), 1), (42, (.43, .47, -.77), 1), (43, (.53, .51, -.67), 1),
                    (44, (.64, .53, -.55), 1), (45, (.74, .53, -.41), 1), (46, (.81, .52, -.25), 1), (47, (.85, .51, -.08), 1), (48, (.86, .50, .05), 1), (49, (.86, .50, .06), 1), (50, (.86, .50, .03), 1), (51, (.86, .50, -.01), .5), (52, (.86, .50, -.02), 0)):
        w[i - 1], d[i - 1] = g, A.nrm(np.array(x, float))
    C.pau = (w, d)
    pousa(c, C, C.curva((1, 0), (10, 0), (13, 1), (80, 1)))
    C.chaves("pegaR", (1, None), (6, 520), (12, 860), (15, 880), (19, 770), (25, 590), (32, 500), (80, 500))
    C.chaves("pegaL", (1, None), (6, 800), (12, 975), (15, 990), (20, 855), (26, 685), (32, 610), (80, 610))
    C["soltaR"] = C.curva((1, 0), (3, 12), (12, 12), (14, 0), (17, 9), (30, 9), (32, 6), (35, 40), (80, 40))[:, None]
    C["soltaL"] = C.curva((1, 0), (3, 12), (12, 12), (14, 0), (17, 9), (27, 9), (28, 6), (31, 40), (80, 40))[:, None]
    C["livreR"], C["livreL"] = C.curva((1, 0), (32.5, 0), (39, 1), (80, 1))[:, None], C.curva((1, 0), (28, 0), (34, 1), (80, 1))[:, None]
    for l in "LR":
        C["mao_de" + l], C["mao_peso" + l] = np.tile(np.array(SOLTA, float), (T, 1)), C.curva((1, 0), (33, 0), (40, 1), (80, 1))[:, None]
    M, _, _ = c.corpo(C)
    for n in c.m.ossos:
        if n not in M:
            M[n] = M[c.m.pai[n]]
    al = c.m.pele_lote(M, c.m.verts("alecrim")).mean(1)
    C.chaves("maoL", (1, (-.28, -.42, .66)), (28, (-.24, -.26, .64)), (32, (-.12, -.18, .58)), (36, (-.02, -.12, .52)), (42, (.03, -.05, .44)), (56, (.60, -.10, .14)), (68, (.740, -.235, .034)), (80, (.742, -.240, .033)))
    C.chaves("dedL", (1, (-.4, -.8, .2)), (32, (-.4, -.8, .2)), (42, (.2, .4, .9)), (56, (.5, -.8, .1)), (68, (.35, -.94, 0)), (80, (.35, -.94, 0)))
    C.chaves("palL", (1, (-.8, .3, -.2)), (32, (-.8, .3, -.2)), (42, (-.05, .9, -.4)), (56, (-.3, .3, .9)), (68, (-.25, 0, .97)), (80, (-.25, 0, .97)))
    # a mão fica no alecrim, levada pelo peito, até ele estar deitado; aí escorrega e abre
    no, R = C.curva((1, 0), (35, 0), (42, 1), (60, 1), (68, 0), (80, 0))[:, None], M[P + "Spine2"][:, :3, :3]
    R = R @ R[44].T
    for n, v in (("maoL", al + vez(R, np.broadcast_to([-.008, -.060, -.066], (T, 3)))), ("dedL", vez(R, np.broadcast_to([.2, .4, .9], (T, 3)))), ("palL", vez(R, np.broadcast_to([-.05, .9, -.4], (T, 3))))):
        C[n] = C[n] * (1 - no) + v * no
    C.chaves("maoR", (1, (-.29, -.42, .53)), (33, (-.29, -.42, .53)), (38, (-.34, -.20, .30)), (43, (-.30, .02, .15)), (52, (-.28, .02, .14)), (57, (-.05, -.08, .26)), (62, (.28, -.10, .24)), (67, (.44, -.16, .040)), (80, (.45, -.16, .036)))
    C.chaves("dedR", (1, (.4, -.8, .2)), (33, (.4, -.8, .2)), (42, (-.1, -.95, -.3)), (52, (-.1, -.95, -.3)), (62, (.4, -.8, -.4)), (68, (.35, -.93, 0)), (80, (.35, -.93, 0)))
    C.chaves("palR", (1, (.8, .3, -.2)), (33, (.8, .3, -.2)), (42, (.2, 0, -1)), (52, (.2, 0, -1)), (62, (.1, .3, -.9)), (68, (0, 0, -1)), (80, (0, 0, -1)))
    chao = dict(pal=(0, 0, 1), vira=3, pulso=.030)
    C.solto = {
        "Left": AR.Solto((55, 62), [                                             # a mão escorrega do alecrim, abre e cai de costas
            (61, dict(U=(.55, -.70, .10), dobra=70, prona=-20)),
            (65, dict(U=(.75, -.45, .10), dobra=50, mao=(.92, -.22, .085), cot_em=(.69, -.14, .070), ded=(.93, -.35, .1), **chao)),
            (68, dict(U=(.8, -.3, .1), dobra=50, mao=(.93, -.24, .055), cot_em=(.70, -.13, .068), ded=(.93, -.35, 0), **chao)),
            (72, dict(U=(.8, -.3, .1), dobra=50, mao=(.93, -.24, .052), cot_em=(.70, -.13, .066), ded=(.93, -.35, 0), **chao)), (80, None)]),
        "Right": AR.Solto((52, 58), [                                            # vai com o corpo para o lado; quando o peito abre, cai para trás
            (57, dict(U=(-.15, -.60, -.80), dobra=85, prona=0)),
            (61.5, dict(U=(-.45, -.45, -.75), dobra=88, prona=-10)),
            (67, dict(U=(-.85, .15, -.35), dobra=40, mao=(.54, .70, .075), cot_em=(.68, .47, .075), ded=(-.6, .8, .1), **chao)),
            (70, dict(U=(-.8, .3, -.3), dobra=35, mao=(.53, .72, .048), cot_em=(.68, .48, .072), ded=(-.6, .8, 0), **chao)),
            (73, dict(U=(-.8, .3, -.3), dobra=35, mao=(.53, .72, .046), cot_em=(.68, .48, .070), ded=(-.6, .8, 0), **chao)), (80, None)])}
    M, rel = c.acao(C, entra=2, entra_panos=1, sai=-1, chao=.045, chao_pano=20, quieto=75, lat=(-60, 95), largo="LR", solto=np.array([110., 14, 80]))
    if "SEM_PANO" not in os.environ:
        assenta(c, M, q, 40)
        w = suave(54, 62, q)                                                    # deitado de lado, a aba da frente cai sobre a coxa em vez de ficar em pé
        PD.com_a_perna(M, c.m.rest, c.m.cab, {"sec_camisa_FE": P + "LeftUpLeg", "sec_camisa_FD": P + "RightUpLeg"}, w)
        PD.com_a_perna(M, c.m.rest, c.m.cab, {"sec_camisa_TD": P + "RightUpLeg"}, .4 * w)
        camisa_nas_coxas(c, M, q)
        camisa_na_cintura(c, M, q)
    return M, rel


# a barra em relação à bacia, ao tombar (60) e na pose final: giro (graus, vetor), escala nos eixos do osso e onde fica o pivô (m, no descanso da bacia)
AO_TOMBAR = dict(sec_camisa_FE=((-50.14, -24.56, -8.12), (1.034, 1.034, 1.029), (0.0625, -0.1618, 0.9479)),
                 sec_camisa_FD=((-33.5, 15.51, 25.29), (1.044, 1.039, 1.03), (-0.0596, -0.2576, 0.9267)),
                 sec_camisa_TE=((-100.48, -21.08, -30.35), (0.939, 1.14, 0.531), (0.1202, 0.2331, 0.7147)),
                 sec_camisa_TD=((-108.06, -27.09, 2.07), (0.985, 0.872, 0.926), (-0.151, 0.1173, 0.7009)))
NA_CINTURA = dict(sec_camisa_FE=((49.48, -28.43, 94.09), (1.0, 1.0, 1.0), (0.0521, 0.2014, 1.109)),
                  sec_camisa_FD=((49.82, -24.09, -1.93), (1.0, 1.0, 1.0), (-0.0237, -0.2633, 0.9109)),
                  sec_camisa_TE=((-20.56, -3.11, -36.6), (1.162, 0.966, 1.034), (0.0839, 0.138, 0.895)),
                  sec_camisa_TD=((-85.75, -73.03, -32.72), (0.835, 0.577, 1.433), (-0.0826, 0.1318, 0.6933)))


def leva_a_barra(c, M, w, pose):
    """Leva os quatro ossos da barra, com o peso `w` de cada quadro, à `pose` dada em relação à bacia."""
    H, T = M[P + "Hips"], len(w)
    for o, (g, e, p) in pose.items():
        L, k, g = c.m.rest[o][:3, :3], c.m.cab[o], np.array(g, float)
        J = M[o][:, :3, :3] @ L
        e0 = np.linalg.norm(J, axis=1)
        R = A.slerp(J / e0[:, None] @ L.T, H[:, :3, :3] @ A.eixo_ang(g / np.linalg.norm(g), np.linalg.norm(g)), w)
        R = R @ (L * (e0 * (1 - w[:, None]) + np.array(e, float) * w[:, None])[:, None]) @ L.T
        t = A.apl(M[o], k)[:, 0] * (1 - w[:, None]) + A.apl(H, np.array(p))[:, 0] * w[:, None]
        M[o] = A.afim(R, t - vez(R, np.broadcast_to(k, (T, 3))))


def camisa_na_cintura(c, M, q):
    """Ao tombar para o lado, a camisa arregaça: a barra pousa nas duas coxas (60) e sobe inteira para a cintura (66). Seguindo as pernas, uma dobrada e a outra
    estendida, a frente atravessava a coxa direita e um pedaço da barra ficava solto ao pé do joelho."""
    leva_a_barra(c, M, suave(56.5, 60, q), AO_TOMBAR)
    leva_a_barra(c, M, suave(59.5, 66, q), NA_CINTURA)


def camisa_nas_coxas(c, M, q):
    """Ao agachar, as abas da frente sobem só o que falta para pousar nas coxas, em vez de as deixar furar o pano. Levá-las com a perna vira-as do avesso."""
    r = c.desencosta(M, ["camisa_frente", "camisa_beira_frente"], ["calca_E", "calca_D", "remendo_joelho"], ["sec_camisa_FE", "sec_camisa_FD"], folga=.004, custo=.4, liso=10., alcance=.09, fundo=.06,
                     peso=suave(13, 17, q) * (1 - suave(32, 38, q)))
    print("   camisa por cima das coxas (mm, graus):", r)


def assenta(c, M, q, de):
    """A camisa na `death`: os painéis o levam sentado até o quadro `de` (ao sentar, a física virava a barra de trás do avesso); daí em
    diante a simulação de `comum/saia.py`, partindo da pose deles, cai com ele para o lado e assenta no corpo e no chão."""
    a, abas = de - 1, c.f.saia["cima"]
    fim = {o: x[a:].copy() for o, x in M.items()}
    k = q[a:]
    c.saia_solta(fim, mole=suave(de, de + 6, k), entra=1, k=dict(toca=120000., chao=120000.),
                 depois=(np.ones(len(k)), dict(lim_d=.20, lim_e=(-1.4, .6), desl=50.)), veste=10 * suave(de, de + 6, k))
    s, H = 70 - a, fim[P + "Hips"]                                               # no 70 o pano já parou: dali em diante fica como está (o repouso da simulação virava a aba de trás do avesso)
    for o in abas:
        fim[o][s:] = H[s:] @ np.linalg.inv(H[s]) @ fim[o][s]
    w = suave(de, de + 4, k)[:, None, None]
    for o in abas:
        M[o][a:] = M[o][a:] * (1 - w) + fim[o] * w


def _solta(n, T):
    """1 nos quadros em que a mão está fora do cabo de propósito: a régua não cobra contato."""
    q = np.arange(1, T + 1)
    d = {"alert": {"Left": (q > 2) & (q < 35)}, "death": {"Left": q > 27, "Right": q > 32}}.get(n, {})
    return {l: d.get(l, np.zeros(T)) * 1.0 for l in A.LADOS}


BARRA = ["camisa_frente", "camisa_costas"]
ABAS = [f"sec_camisa_{k}" for k in ("FE", "FD", "TE", "TD")]
TETO = {k: 40 for k in ABAS}
FICHA = A.Ficha(
    slug="pero-anes", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=PE.RAIO_CABO, minimo=PZ.MINIMO, pega=pega, prona=.52, parado=PARADO, vel=VEL,
    props=("sec_arma", "sec_elo", "sec_pirtigo", "sec_touca"), montado=montado,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": atacar, "hit": apanhar, "alert": alertar, "death": morrer, "work-loop": trabalhar},
    saia=dict(cima=ABAS, baixo=[], pano=BARRA, pernas=["calca_E", "calca_D"], coxa=.060, joelho=.045, quadril=.085, folga=.012),
    obst={"Head": ("cabeca", "touca"), "Spine2": ("camisa_corpo",), "Spine1": ("camisa_corpo",), "Hips": tuple(BARRA)}, obst_alto={"Spine2": ("camisa_corpo",), "Spine1": ("camisa_corpo",)},
    r_alto=.045, r_ante=.040, r_mao=.036,
    op={"Right": dict(torce=60, dobra=40, lat=(4, 64), humano=4, liso=8), "Left": dict(torce=60, dobra=38, lat=(-8, 56), humano=4, liso=8)},
    grupos=lambda: [A.Grupo([A.Painel(o, PZ.EIXOS[o], 60, w=9.0 if "_F" in o else 8.5, z=.40, lado=5, prumo=1.0) for o in ABAS], BARRA, ["calca_E", "calca_D"], .004, alav=.06)],
    brisa=lambda T: np.c_[onda(T, (1, .4, .1), (3, .3, .4)), onda(T, (1, .4, 0), (2, .3, .2)), np.zeros(T)],
    sem_mao=_solta,
    poses_rig=[("idle-loop", 1), ("walk-loop", 6), ("run-loop", 5), ("attack", 14), ("attack", 17), ("alert", 13), ("death", 80), ("work-loop", 17)],
    quadro={"attack": (3.7, (-.10, -.85, 1.15)), "work-loop": (3.6, (-.10, -.75, 1.0)), "death": (2.7, (.10, -.35, .70)), "alert": (3.0, (.05, -.30, 1.05))},
    medir=dict(apoios=dict(pe_D=(["sapato_D"], ["RightFoot", "RightToeBase"], 10, 32), pe_E=(["sapato_E"], ["LeftFoot", "LeftToeBase"], 1, 32)),
               arma=["cabo", "elo", "pirtigo"], pano=[*BARRA, "camisa_beira_frente", "camisa_beira_costas", "camisa_avesso_frente", "camisa_avesso_costas", "forro", "touca_pontas"], mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               corpo_todo=["cabeca", "touca", "touca_barra", "mao_E", "mao_D", "manga_E", "manga_D", "camisa_corpo", *BARRA, "calca_E", "calca_D", "tornozelo_E", "tornozelo_D", "sapato_E", "sapato_D"],
               pares={"braco_camisa": (["mao_E", "mao_D"], ["camisa_corpo", "alecrim"])},
               cobre={"perna_camisa": (["calca_E", "calca_D"], BARRA, .84)}))

if __name__ == "__main__":
    A.principal(FICHA, sys.argv[1:])
