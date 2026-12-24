"""Animações do Martim (setor Animador): oito ações a 30 fps, iguais nas duas versões. Código comum em
../camponeses/comum/animacao.py.

    python3 personagens/martim-peres/animacao.py base TRAB                     # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py casca TRAB                                                # malha nova: refaz acerto_casca.json (ver animacao.md, Regerar)
    ... animacao.py bracos TRAB [ação ...]                                     # ombro, cotovelo e punho dentro do alcance humano
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão

Forcado: `sec_arma`, com as duas mãos correndo no cabo. Chapéu: `sec_chapeu`, na cabeça até cair na `death` (canais `cha_*`).
Fita do pulso: `sec_fita`, pêndulo no espaço (`comum/pendurado.py`).
"""
import math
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

PARADO = dict(quadril=(0, .010, -.022), sp0=(3.49, .32, -5.24), sp1=(3.44, .64, -5.23), sp2=(2.9, .78, -4.48), ombL=(-1.64, 5.0, -15), ombR=(1.58, -6.0, 5.07), pesc=(4.61, 2.31, 5.96), cabeca=(-12.94, -1.43, 7.63),
              peL=(.170, -.075), peR=(-.170, .075), girL=10, girR=22, pegaL=878, pegaR=440,
              cha_r=(0, 0, 0), cha_w=0, cha_p=(0, 0, 0), cha_q=(1, 0, 0, 0))
VEL = {"walk-loop": .98, "run-loop": 2.35}


def pega(s):
    """Ponto do eixo curvo do cabo a s mm do pé, no referencial do forcado (m)."""
    return np.array([PR.ponto(float(x)) for x in np.atleast_1d(s)]) / 1000


# ==========================================================================
# Forcado, chapéu e fita
# ==========================================================================
def pelas_palmas(D, E, sD, sE, giro=0.):
    """(R, posição da origem) com a palma direita em D (s sD) e a esquerda na linha de E (s sE), em mm; dentes curvos para cima."""
    a, b = np.array(D, float) / 1000, np.array(E, float) / 1000
    pa, pb = pega(sD)[0], pega(sE)[0]
    z = A.nrm(b - a)
    x = A.nrm(np.array([0, 0, 1.]) - z * z[2])
    R = A.eixo_ang(z, giro) @ np.stack([x, np.cross(z, x), z], -1)
    R = R @ PD.giro_minimo(pb - pa, np.array([0, 0, 1.]))
    return R, a - R @ pa


def pelo_ponto(p, s, eixo, cima):
    """(R, origem) com o ponto s mm do cabo em p (mm), os dentes para `eixo` e a curva deles para `cima`."""
    z = A.nrm(np.array(eixo, float))
    x = np.array(cima, float)
    x = A.nrm(x - z * (x @ z))
    R = np.stack([x, np.cross(z, x), z], -1)
    return R, np.array(p, float) / 1000 - R @ pega(s)[0]


def forcado(C, s0, *ks):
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
    """Nos quadros em que `ks` (T,) vale 1, o ponto mais baixo do forcado fica no piso; antes e depois, nunca abaixo dele."""
    Ma = A.afim(A.de_quat(C["arma_q"]), C["arma_p"]) @ np.linalg.inv(c.m.rest["sec_arma"])
    z = np.min([A.apl(Ma, m.V[m.verts("forcado")])[..., 2].min(1) for m in (c.m, c.leve)], 0) - folga
    C["arma_p"] = C["arma_p"] - np.c_[np.zeros((C.T, 2)), np.where(ks > 0, z * ks + np.minimum(z, 0) * (1 - ks), np.minimum(z, 0))]


def montado(c, M, C):
    """Chapéu na cabeça (ou solto no mundo) e as pontas da fita penduradas do pulso."""
    if hasattr(C, "solto"):                                                      # na queda os braços vão pelas juntas
        AR.aplicar(c, M, C)
    H, cab = M[P + "Head"], c.m.cab
    q = cab["sec_chapeu"]
    M["sec_chapeu"] = H @ A.em_volta(A.rot(C["cha_r"]), q)
    if hasattr(C, "pulo"):                                                       # o susto: por um instante ele sai da cabeça
        M["sec_chapeu"][:, 2, 3] += C.pulo
    w = C["cha_w"][:, 0]
    if w.any():
        N = M["sec_chapeu"]
        p0 = A.apl(N, q)[:, 0]
        R, p = A.slerp(N[:, :3, :3], A.de_quat(C["cha_q"]), w), p0 * (1 - w[:, None]) + C["cha_p"] * w[:, None]
        M["sec_chapeu"] = A.afim(R, p - vez(R, q))
    M["sec_fita"] = fita(c, M, C)


def fita(c, M, C, passos=10, freq=13.0, freio=.62, encosta=math.sin(math.radians(17)), alcance=.088):
    """Pontas da fita: caem a prumo, mas o nó fica na face de cima do pulso; elas escorrem pelo lado dele, sem quique, e nunca apontam para dentro do braço."""
    o, F, cab, T = "sec_fita", M[P + "LeftForeArm"], c.m.cab, C.T
    R, k = F[:, :3, :3], cab[o]
    fecha = getattr(C, "fecha", False)
    n, e = vez(R, np.array([0, 0, -1.])), vez(R, np.array([1., 0, 0]))                                # para fora do pulso, no nó; para a mão
    ex = A.apl(F, cab[P + "LeftForeArm"] + [k[0] - cab[P + "LeftForeArm"][0], 0, 0])[:, 0]              # eixo do pulso à altura do nó
    sobe = A.deg(np.arcsin(np.clip(n[:, 2] / np.maximum(np.sqrt(1 - e[:, 2] ** 2), .2), -1, 1)))
    lado = np.sign(np.cross(e, n)[:, 2])                                                            # o lado para onde o nó já descai
    S = A.eixo_ang(e, A.gauss(-lado * np.clip(sobe + 8, 0, 75), 1.2, fecha))                         # as pontas dão a volta ao pulso até onde podem cair
    piv = ex + vez(S, (A.apl(F, k)[:, 0] - ex) * 1.32) + e * .010
    n = vez(S, n)
    x = np.concatenate([piv[-3:-1], piv, piv[1:3]]) if fecha else np.concatenate([[piv[0]] * 2, piv, [piv[-1]] * 2])
    ac = A.gauss((x[2:] - 2 * x[1:-1] + x[:-2]) * 900, .8)[1:-1]
    ac *= np.minimum(1, 5.0 / np.maximum(np.linalg.norm(ac, axis=1, keepdims=True), 1e-9))           # o tecido leve não dá chicotada
    g = np.array([0, 0, -9.8]) - .6 * ac + (C.vento if hasattr(C, "vento") else 0)
    ca = A.apl(M["sec_arma"] @ c.m.rest["sec_arma"], pega([500., 1500.]))                                  # o cabo, que passa ao lado do pulso
    solta = C["livreL"][:, 0]                                                                           # com a mão no cabo as pontas não passam para o lado dela
    I = getattr(c, "fita_idle", None)
    d, v = (A.nrm(np.array([0, 0, -1.]) + n[0]), np.zeros(3)) if fecha or I is None else (I[0][0], I[1][0])

    def encaixa(d, a, b, f):
        N, X = A.nrm(n[a] * (1 - f) + n[b] * f), A.nrm(e[a] * (1 - f) + e[b] * f)
        p0 = piv[a] * (1 - f) + piv[b] * f
        Z, lim = piv[a][2] * (1 - f) + piv[b][2] * f, .10 + .50 * (solta[a] * (1 - f) + solta[b] * f)
        for _ in range(4):
            y = d @ N
            if y < encosta:
                d = A.nrm(d + N * (encosta - y))
            y = d @ X
            d = A.nrm(d - X * (y - min(max(y, .05), lim)))                     # nem para dentro da boca da manga
            _, P0, Q0 = PD._perto(p0, p0 + d * alcance, ca[a][0] * (1 - f) + ca[b][0] * f, ca[a][1] * (1 - f) + ca[b][1] * f)
            y = np.linalg.norm(P0 - Q0)
            if .001 < y < .042:
                d = A.nrm(d + (P0 - Q0) / y * (.042 - y) / alcance)
            y = .004 + .012 * min(max((.10 - Z) / .04, 0), 1)                   # chão; as duas pontas abrem 20 mm para cada lado
            if Z + d[2] * alcance < y:
                d = A.nrm(d * [1, 1, 0] + [0, 0, np.clip((y - Z) / alcance, -1, 1)])
        return d

    out, vel, h = np.zeros((T, 3)), np.zeros((T, 3)), 1 / A.FPS / passos
    d = encaixa(d, 0, 0, 0.) if fecha or I is None else d
    out[0], vel[0] = d, v
    for a in list(range(T - 1)) * (4 if fecha else 1):
        for p in range(1, passos + 1):
            f = p / passos
            G = (g[a] * (1 - f) + g[a + 1] * f) / 9.8 * freq ** 2
            v = v + (G - d * (G @ d) - 2 * freio * freq * v) * h
            x = encaixa(A.nrm(d + v * h), a, a + 1, f)
            v = (x - d) / h
            v *= min(1, 9 / max(np.linalg.norm(v), 1e-9))
            d = x
        out[a + 1], vel[a + 1] = d, v
        if fecha and a == T - 2:
            out[0], vel[0] = d, v
    if getattr(C, "e_idle", False):
        c.fita_idle = (out.copy(), vel.copy())
    elif not fecha and I is not None and getattr(C, "volta", 0):
        w = suave(T - 1 - C.volta, T - 1, np.arange(T))[:, None]
        out = A.nrm(out * (1 - w) + I[0][(np.arange(T) - (T - 1)) % (len(I[0]) - 1)] * w)
    W = PD.giro_minimo(vez(S @ R, A.nrm(c.m.cauda[o] - k)), out) @ S @ R
    return A.afim(W, piv - vez(W, k))


def tronco(C, *ks, atraso=.4):
    """Tronco somado ao parado: (quadro, inclina para a frente, para a esquerda, gira para a esquerda), repartido pelas três vértebras."""
    for i, (n, g) in enumerate((("sp0", .35), ("sp1", .35), ("sp2", .30))):
        C.chaves(n, *[(min(max(k[0] + (atraso * i if 1 < k[0] < C.T else 0), 1), C.T), tuple(g * x for x in k[1:4])) for k in ks], mais=True)


def olhar(C, *ks):
    """Pescoço e cabeça somados ao parado: (quadro, abaixa, inclina para a esquerda, vira para a esquerda)."""
    for n, g, d in (("pesc", .42, 0), ("cabeca", .58, .5)):
        C.chaves(n, *[(min(max(k[0] + (d if 1 < k[0] < C.T else 0), 1), C.T), tuple(g * x for x in k[1:4])) for k in ks], mais=True)


PARADO["arma_q"], PARADO["arma_p"] = (lambda R, o: (quat(R[None])[0], o))(*pelas_palmas((-285, -35, 1097), (-44, -386, 986), 440, 878))      # 25 a 35 mais perto do corpo que no design: o cotovelo esquerdo não trava


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """Vara no vento: verga e desverga devagar, para o lado e para a frente; no meio olha para trás, para a porta."""
    T = 113
    C = Canais(T, c.f.parado)
    C.fecha = C.e_idle = True
    z, ar = np.zeros(T), onda(T, (2, 1, -.22))
    C.soma("quadril", np.c_[onda(T, (1, .018, 0)), onda(T, (1, .006, .20)), -.004 - .004 * onda(T, (2, 1, .25))])
    C.soma("quadril_r", np.c_[-.3 * ar, onda(T, (1, -1.3, 0)), onda(T, (1, .8, .1))])
    olha = C.curva((1, 0), (42, 0), (54, 1), (72, 1), (88, 0), (113, 0))
    C.soma("sp0", np.c_[onda(T, (1, .9, -.05)) - .3 * ar, onda(T, (1, .9, -.04)), -2 * olha])
    C.soma("sp1", np.c_[onda(T, (1, 1.0, -.09)) - .8 * onda(T, (2, 1, -.25)), onda(T, (1, 1.1, -.08)), -2.5 * olha])
    C.soma("sp2", np.c_[onda(T, (1, .8, -.13)) - .6 * onda(T, (2, 1, -.28)), onda(T, (1, .8, -.12)), -2.5 * olha])
    C.soma("ombL", np.c_[z, -.8 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, .8 * onda(T, (2, 1, -.30)), z])
    C.soma("pesc", np.c_[.8 * onda(T, (2, 1, -.32)) + 2 * olha, onda(T, (1, -.7, -.16)), -20 * olha])
    C.soma("cabeca", np.c_[.6 * onda(T, (2, 1, -.36)) + 2 * olha, onda(T, (1, -.9, -.20)), -30 * C.curva((1, 0), (43, 0), (55, 1), (72, 1), (89, 0), (113, 0))])
    C.soma("cha_r", np.c_[.5 * onda(T, (2, 1, -.42)), .6 * onda(T, (1, 1, -.30)), z])
    # os dentes pesam: sobem e descem 25, três quadros atrás do peito
    C["segue"][:] = .85
    R0, s = A.de_quat(C.padrao["arma_q"]), pega(440)[0]
    G = A.eixo_ang(np.cross(R0[:, 2], [0, 0, 1.]), .55 * onda(T, (2, 1, -.27))) @ R0
    C["arma_p"] = R0 @ s + C.padrao["arma_p"] - vez(G, np.broadcast_to(s, (T, 3)))
    C["arma_q"] = quat(G)
    C["pegaL"] = C["pegaL"] - 18 * C.curva((1, 0), (16, 0), (26, 1), (92, 1), (104, 0), (113, 0))[:, None]
    C["soltaL"] = 12 * C.curva((1, 0), (13, 0), (18, 1), (24, 1), (29, 0), (89, 0), (94, 1), (100, 1), (106, 0), (113, 0))[:, None]
    return C


def _anda_forcado(C, D, E, f, k, dD, dE):
    """Forcado no ciclo: palmas em D e E com o balanço dD, dE (T, 3) em mm."""
    Rs, os = zip(*[pelas_palmas(np.array(D) + dD[t], np.array(E) + dE[t], 440, 880) for t in range(C.T)])
    C["arma_q"], C["arma_p"] = quat(np.array(Rs)), np.array(os)
    C["pegaR"][:], C["pegaL"][:] = 440, 880


def andar(c):
    """Passo comprido e mole, joelho sempre dobrado, cabeça na mesma altura; o forcado vai apontado para a frente."""
    T = 37
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    C.fecha = True
    passada(C, "R", 0, v, .62, -.010, -.105, .055, 15, -30, -30, fora=11, abre=.016)
    passada(C, "L", .5, v, .62, -.010, .105, .055, 15, -30, -30, fora=9, abre=.016)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               1 = um lado, 2 = cada passo
    C["quadril"] = np.c_[-.024 * k(1, .30), .005 * k(2, .1), -.056 - .012 * k(2, .13)]
    C["quadril_r"] = np.c_[0 + 1.0 * k(2, .16), 3.2 * k(1, .27), 7.0 * k(1, .02)]
    C["sp0"] = np.c_[6.5 + 1.0 * k(2, .20), -1.7 * k(1, .28), -2.0 - 3.6 * k(1, .05)]
    C["sp1"] = np.c_[5 + 1.3 * k(2, .25), -1.5 * k(1, .31), -2.0 - 4.4 * k(1, .09)]
    C["sp2"] = np.c_[3.5 + 1.2 * k(2, .30), -.9 * k(1, .34), -1.5 - 4.0 * k(1, .13)]
    C["pesc"] = np.c_[4 - 1.3 * k(2, .34), .9 * k(1, .36), 2.2 + 3.0 * k(1, .15)]
    C["cabeca"] = np.c_[-13 - 1.5 * k(2, .40), .9 * k(1, .40), 2.8 + 3.0 * k(1, .18)]
    C["ombL"] = np.c_[z - 1.6, 6 + 1.4 * k(2, .32), -7 + 2.4 * k(1, .14)]
    C["ombR"] = np.c_[z + 1.6, -6 - 1.4 * k(2, .32), 7 + 2.4 * k(1, .14)]
    C["cha_r"] = np.c_[1.2 * k(2, .50), .8 * k(1, .45), z]
    C["segue"][:] = .8
    _anda_forcado(C, (-282, -30, 1070), (-88, -392, 985), f, k, np.c_[4 * k(1, .2), 3 * k(2, .10), 9 * k(2, .28)], np.c_[6 * k(1, .22), 3 * k(2, .10), 9 * k(2, .36)])
    C.vento = np.tile([0, 1.0, 0.], (T, 1))
    return c.ciclo(C, vento=C.vento, tetos=TETO)


def correr(c):
    """Passada larga de perna comprida, tronco à frente, forcado nivelado e junto ao corpo; a aba do chapéu e a fita atrasam."""
    T = 25
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    C.fecha = True
    passada(C, "R", 0, v, .365, -.050, -.085, .16, 8, -34, -62, fora=9, abre=.02)
    passada(C, "L", .5, v, .365, -.050, .085, .16, 8, -34, -62, fora=8, abre=.02)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.016 * k(1, .20), .010 * k(2, .1), -.092 - .034 * k(2, .15)]
    C["quadril_r"] = np.c_[7 + 2.2 * k(2, .18), 3.0 * k(1, .18), 9 * k(1, .02)]
    C["sp0"] = np.c_[5 + 1.8 * k(2, .24), -1.7 * k(1, .20), -1.5 - 4.8 * k(1, .05)]
    C["sp1"] = np.c_[5 + 2.2 * k(2, .30), -1.5 * k(1, .23), -1.5 - 5.6 * k(1, .09)]
    C["sp2"] = np.c_[4 + 1.9 * k(2, .36), -.8 * k(1, .26), -1.5 - 5.0 * k(1, .13)]
    C["pesc"] = np.c_[0 - 2.2 * k(2, .36), 1.0 * k(1, .30), 1.8 + 3.4 * k(1, .15)]
    C["cabeca"] = np.c_[-15 - 2.2 * k(2, .42), 1.0 * k(1, .34), 2.4 + 3.0 * k(1, .18)]
    C["ombL"] = np.c_[z - 1.6, 5 + 2.4 * k(2, .36), -9 + 3 * k(1, .15)]
    C["ombR"] = np.c_[z + 1.6, -5 - 2.4 * k(2, .36), 8 + 3 * k(1, .15)]
    C["cha_r"] = np.c_[-1.5 + 2.6 * k(2, .56), 1.4 * k(1, .45), z]
    C["segue"][:] = .8
    _anda_forcado(C, (-285, -20, 1050), (-100, -412, 1000), f, k, np.c_[6 * k(1, .2), 6 * k(2, .10), 16 * k(2, .32)], np.c_[10 * k(1, .22), 6 * k(2, .10), 18 * k(2, .42)])
    C.vento = np.tile([0, 5.0, 0.], (T, 1))
    return c.ciclo(C, vento=C.vento, tetos=TETO)




def atacar(c):
    """Estocada ao peito de um homem de pé: gira o quadril e os ombros para trás e leva a mão direita ao quadril, com o braço esquerdo quase esticado, à frente, a apontar; investe com a perna esquerda, a direita empurra e o cabo corre na esquerda; arranca e recua para a guarda."""
    T = 44
    C = Canais(T, c.f.parado)
    C.volta = 8
    C.chaves("quadril", (1, None), (3.5, (-.004, .030, -.045)), (7.5, (-.022, .100, -.078)), (9.2, (-.022, .106, -.082)), (11, (-.008, -.080, -.100)), (13, (.004, -.300, -.142)), (15, (.004, -.312, -.150)), (17.5, (0, -.180, -.120)), (21, (-.010, .055, -.080)), (24, (-.012, .062, -.074)), (30, (-.008, .035, -.054)), (38, None), (44, None))
    C.chaves("quadril_r", (1, None), (4, (1, 0, -7)), (7.5, (0, -1, -17)), (9.2, (0, -1, -18)), (13, (7, 0, 10)), (15, (8, 0, 11)), (21, (2, 0, -9)), (25, (1, 0, -9)), (31, (1, 0, -4)), (39, None), (44, None))
    tronco(C, (1, 0, 0, 0), (4, 3, 0, -5), (7.5, 1, -2, -10), (9.2, 1, -2, -11), (11, 6, 0, -5), (13, 11, 0, 17), (15, 13, 0, 18), (18, 6, 0, 0), (21, 4, 0, -8), (25, 5, 0, -8), (31, 3, 0, -4), (39, 0, 0, 0), (44, 0, 0, 0))
    olhar(C, (1, 0, 0, 0), (4, -1, 0, 11), (7.5, 1, 1, 26), (9.2, 1, 1, 28), (11, -4, 0, 15), (13, -13, 0, -25), (15, -15, 0, -27), (18, -6, 0, 0), (21, -3, 0, 17), (25, -4, 0, 17), (31, -2, 0, 8), (39, 0, 0, 0), (44, 0, 0, 0))
    C.chaves("ombL", (1, None), (7.5, (0, 5, -15)), (9.2, (0, 5, -15)), (13, (0, 0, -19)), (15, (0, 0, -20)), (21, (0, 5, -14)), (31, (0, 5, -14)), (39, None), (44, None))
    C.chaves("ombR", (1, None), (7.5, (0, -8, -12)), (9.2, (0, -9, -13)), (13, (0, -8, 22)), (15, (0, -8, 23)), (21, (0, -7, -4)), (31, (0, -6, 2)), (39, None), (44, None))
    (x, y), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C.chaves("peL", (1, None), (8.6, None), (12.8, (x - .030, y - .460)), (16, (x - .030, y - .460)), (20.5, (x + .010, y - .020)), (32, (x + .010, y - .020)), (37, None), (44, None))
    C.chaves("altL", (1, 0), (8.6, 0), (10.6, .085), (12.8, 0), (16, 0), (18.2, .055), (20.5, 0), (32, 0), (34.5, .025), (37, 0), (44, 0))
    C.chaves("incL", (1, 0), (7.8, 0), (9.6, -14), (12.2, 20), (13.8, 0), (15.6, 0), (17.4, 12), (20, -8), (21.5, 0), (44, 0))
    C.chaves("girL", (1, None), (8.6, None), (12.8, 4), (16, 4), (20.5, None), (44, None))
    C.chaves("incR", (1, 0), (8.4, 0), (11, -16), (13, -34), (15, -36), (17.5, -20), (20.5, 0), (44, 0))
    C["segue"] = C.curva((1, 1), (5, 0), (T, 0))[:, None]
    f = pelas_palmas
    forcado(C, 620, (1, None), (4, f((-296, 40, 1086), (-52, -400, 1030), 390, 890)), (7.5, f((-300, 160, 1062), (-52, -400, 1110), 330, 920)), (9.2, f((-300, 172, 1062), (-52, -386, 1114), 330, 920)), (11, f((-268, -130, 1096), (-108, -640, 1160), 330, 860)),
            (13, f((-172, -664, 1108), (-92, -1022, 1196), 330, 705)), (14.6, f((-170, -684, 1112), (-90, -1040, 1204), 330, 705)), (17, f((-206, -340, 1136), (-130, -790, 1186), 330, 800)), (21, f((-302, 76, 1072), (-72, -466, 1088), 330, 920)), (25, f((-302, 76, 1072), (-70, -466, 1080), 332, 920)), (31, f((-298, 20, 1086), (-56, -415, 1020), 390, 895)), (39, None), (44, None))
    C.chaves("pegaR", (1, None), (4, 390), (7.5, 330), (21, 330), (25, 332), (31, 390), (39, None), (44, None))
    C.chaves("pegaL", (1, None), (4, 890), (7.5, 920), (9.2, 920), (11, 860), (13, 705), (14.6, 705), (17, 800), (21, 920), (25, 920), (31, 895), (39, None), (44, None))
    C["soltaR"] = 8 * C.curva((1, 0), (3, 1), (6, 1), (8, 0), (25, 0), (29, 1), (36, 1), (40, 0), (44, 0))[:, None]
    C["soltaL"] = 9 * C.curva((1, 0), (3, 1), (6, 1), (8, 0), (9.5, 0), (10.5, .7), (12, .7), (13, 0), (15, 0), (16.5, .9), (20, .9), (22, 0), (25, 0), (29, 1), (36, 1), (40, 0), (44, 0))[:, None]
    C.chaves("cha_r", (1, None), (8, (1, 0, 0)), (11.5, (-5, 0, 0)), (14, (7, 0, 0)), (17, (-2, 0, 0)), (20.5, (5, 0, 0)), (24, (-2, 0, 0)), (30, None), (44, None))
    return c.acao(C, entra=3, sai=8, sai_panos=9)


def trabalhar(c):
    """Junta e vira o feno: espeta baixo e ergue de lado; recua, passo e estocada, os dentes entram por baixo, sobem num arco para a direita e despejam."""
    T = 54
    C = Canais(T, c.f.parado)
    C.volta = 8
    C.chaves("quadril", (1, None), (4, (0, .012, -.040)), (9, (-.020, .075, -.062)), (11, (-.022, .080, -.066)), (12.4, (-.010, -.060, -.105)), (14, (.004, -.278, -.156)), (15.5, (.004, -.284, -.166)), (17.5, (0, -.262, -.172)), (21, (-.014, -.190, -.110)), (26, (-.016, -.132, -.078)), (28, (-.016, -.130, -.074)), (31, (-.014, -.131, -.080)), (36, (-.004, -.090, -.078)), (42, (.004, -.030, -.055)), (48, None), (54, None))
    C.chaves("quadril_r", (1, None), (4, (1, 0, -4)), (9, (-1, -1, -13)), (11, (-1, -1, -14)), (14, (6, 0, 5)), (17.5, (7, 0, 4)), (21, (2, 0, -5)), (26, (-3, 1, -15)), (31, (-3, 1, -15)), (37, (2, 0, -5)), (44, (1, 0, 0)), (50, None), (54, None))
    tronco(C, (1, 0, 0, 0), (4, 2, 0, -5), (9, -4, 0, -16), (11, -5, 0, -17), (13, 7, 0, -4), (14, 14, 0, 1), (15.5, 16, 0, 2), (17.5, 15, 0, 1), (21, 4, 0, -14), (25, -8, 0, -29), (28, -9, 0, -30), (31, -6, 0, -28), (36, 6, 0, -10), (43, 3, 0, 1), (50, 0, 0, 0), (54, 0, 0, 0))
    olhar(C, (1, 0, 0, 0), (4, 2, 0, 5), (9, 8, 0, 24), (11, 9, 0, 25), (14, -2, 0, -4), (17.5, 2, 0, -4), (21, 0, -2, 4), (26, -8, -4, 10), (31, -6, -4, 8), (36, 8, 0, 8), (43, 5, 0, 0), (50, 0, 0, 0), (54, 0, 0, 0))
    C.chaves("ombL", (1, None), (9, (0, 4, -12)), (11, (0, 4, -12)), (14, (0, 2, -24)), (17.5, (0, 2, -23)), (22, (0, -2, -22)), (26, (0, -6, -22)), (31, (0, -5, -22)), (38, (0, 4, -14)), (48, None), (54, None))
    C.chaves("ombR", (1, None), (9, (0, -8, -10)), (11, (0, -8, -12)), (14, (0, -5, 22)), (17.5, (0, -5, 22)), (26, (0, -4, 20)), (31, (0, -4, 18)), (38, (0, -5, 10)), (48, None), (54, None))
    x, y = PARADO["peL"]
    C.chaves("peL", (1, None), (9.5, None), (14, (x - .020, y - .420)), (33, (x - .020, y - .420)), (41, None), (54, None))
    C.chaves("altL", (1, 0), (9.5, 0), (11.8, .070), (14, 0), (33, 0), (37, .055), (41, 0), (54, 0))
    C.chaves("incL", (1, 0), (8.5, 0), (10.5, -16), (13.4, 16), (15, 0), (32, 0), (34.5, 10), (39.5, -10), (42, 0), (54, 0))
    C.chaves("girL", (1, None), (9.5, None), (14, 5), (33, 5), (41, None), (54, None))
    C.chaves("incR", (1, 0), (9, 0), (12, -14), (14, -30), (17, -30), (22, -12), (26, 0), (31, 0), (36, -10), (41, 0), (54, 0))
    C["segue"] = C.curva((1, 1), (6, 0), (T, 0))[:, None]
    f = pelas_palmas
    forcado(C, 700, (1, None), (4.5, f((-306, 50, 1095), (-80, -395, 950), 330, 850)), (9, f((-306, 150, 1070), (-100, -400, 910), 190, 800)), (11, f((-306, 165, 1074), (-100, -388, 914), 180, 800)), (12.6, f((-232, -230, 1048), (-120, -640, 900), 180, 620)), (14, f((-105, -656, 1002), (-82, -850, 900), 180, 400)),
            (15.5, f((-108, -668, 975), (-82, -868, 895), 180, 400)), (17.5, f((-114, -655, 925), (-88, -862, 905), 180, 400)), (20, f((-168, -530, 900), (-165, -745, 985), 180, 420)), (23, f((-172, -462, 925), (-272, -670, 1085), 180, 455)), (26, f((-176, -435, 966), (-362, -568, 1134), 180, 480)), (27, f((-176, -435, 966), (-362, -568, 1134), 180, 480, -6)),
            (30.5, f((-181, -435, 984), (-368, -568, 1127), 180, 480, 80)), (32, f((-188, -438, 986), (-370, -576, 1101), 180, 480, 82)), (37, f((-258, -275, 1020), (-235, -625, 972), 260, 620, 30)), (42, f((-276, -80, 1080), (-94, -400, 962), 370, 750, 3)), (49, None), (54, None))
    C.chaves("pegaR", (1, None), (4.5, 330), (8, 205), (9.5, 180), (32, 180), (37, 260), (42, 370), (48, None), (54, None))
    C.chaves("pegaL", (1, None), (4.5, 850), (9, 800), (11, 800), (12.6, 620), (14, 400), (17.5, 400), (23, 455), (26, 480), (32, 480), (37, 620), (42, 750), (48, None), (54, None))
    C["soltaR"] = 10 * C.curva((1, 0), (3, 1), (8, 1), (9.5, 0), (32, 0), (35, 1), (44, 1), (48, 0), (54, 0))[:, None]
    C["soltaL"] = 10 * C.curva((1, 0), (3, 1), (8, 1), (9.5, .3), (11, .6), (13.5, .6), (15, 0), (18, 0), (21, .6), (25, .6), (26.5, 0), (32, 0), (35, 1), (44, 1), (48, 0), (54, 0))[:, None]
    C.chaves("cha_r", (1, None), (10, (1, 0, 0)), (13, (-3, 0, 0)), (16, (6, 0, 0)), (20, (-1, 1, 0)), (26, (-4, -2, 0)), (30, (1, 2, 0)), (36, None), (54, None))
    return c.acao(C, entra=3, sai=8, sai_panos=9)


def apanhar(c):
    """Verga para trás à altura do peito, um pé recua, a cabeça chega depois; o cabo sobe na frente e apara."""
    T = 16
    C = Canais(T, c.f.parado)
    C.volta = 4
    x, y = PARADO["peR"]
    C.chaves("quadril", (1, None), (3, (0, .012, -.045)), (6, (0, .062, -.060)), (9, (0, .050, -.052)), (14, None), (16, None))
    C.chaves("quadril_r", (1, None), (3, (3, 0, -3)), (6, (-3, 0, -5)), (9, (-1, 0, -3)), (14, None), (16, None))
    tronco(C, (1, 0, 0, 0), (2.6, 8, 0, -2), (5.5, -17, -2, -7), (8, -13, -1, -5), (13.5, 0, 0, 0), (16, 0, 0, 0), atraso=.5)
    olhar(C, (1, 0, 0, 0), (3, 6, 0, 0), (5.5, 22, 2, 4), (8, 4, 0, 5), (10, -2, 0, 3), (14, 0, 0, 0), (16, 0, 0, 0))
    C.chaves("ombL", (1, None), (5, (0, 0, -12)), (9, (0, 2, -10)), (14, None), (16, None))
    C.chaves("ombR", (1, None), (5, (0, 0, 6)), (9, (0, -3, 6)), (14, None), (16, None))
    C.chaves("peR", (1, None), (2, None), (5.5, (x - .010, y + .140)), (9.5, (x - .010, y + .140)), (13.5, None), (16, None))
    C.chaves("altR", (1, 0), (2, 0), (3.7, .038), (5.5, 0), (9.5, 0), (11.5, .030), (13.5, 0), (16, 0))
    C.chaves("incR", (1, 0), (2, 0), (3.6, -14), (6, -12), (9, -12), (11, -10), (13, 4), (14, 0), (16, 0))
    C["segue"] = C.curva((1, 1), (3.5, 0), (T, 0))[:, None]
    f = pelas_palmas
    forcado(C, 650, (1, None), (5.5, f((-290, -80, 1125), (-30, -425, 1140), 440, 872)), (8, f((-290, -80, 1120), (-30, -425, 1130), 440, 872)), (14, None), (16, None))
    C.chaves("pegaL", (1, None), (5, 872), (8, 872), (14, None), (16, None))
    C.chaves("cha_r", (1, None), (3, (-3, 0, 0)), (5.5, (8, 1, 0)), (8, (-4, 0, 0)), (11, (2, 0, 0)), (14, None), (16, None))
    return c.acao(C, entra=2, sai=4, sai_panos=5, entra_panos=2)


SOLTA = [16, 24, 12, 24, 26, 10, 28, 28, 10, 30, 26, 10, 4, -4, 6]
MOLE = [7, 13, 8, 9, 14, 8, 9, 15, 9, 8, 14, 9, 2, -4, 4]                       # palma no chão, sem força


def alertar(c):
    """Avistou-o: o susto levanta-lhe os ombros e joga-o para trás (o chapéu pula na cabeça); recua o pé direito, afunda nos joelhos e baixa o forcado para o inimigo, de braço esquerdo esticado."""
    T = 37
    C = Canais(T, c.f.parado)
    C.volta = 8
    C.chaves("quadril", (1, None), (4.6, (.004, .066, -.010)), (8, (-.008, .110, -.080)), (12.5, (-.010, .090, -.150)), (22.5, (-.010, .086, -.146)), (29, (-.004, .040, -.070)), (35, None), (37, None))
    C.chaves("quadril_r", (1, None), (4.6, (-3, 0, -4)), (8.5, (0, -1, -12)), (12.5, (4, -1, -14)), (22.5, (4, -1, -14)), (30, (1, 0, -4)), (36, None), (37, None))
    tronco(C, (1, 0, 0, 0), (4.6, -9, 0, -3), (8.5, 0, -1, -8), (12.5, 13, -2, -7), (22.5, 13, -2, -7), (30, 3, 0, -2), (36, 0, 0, 0), (37, 0, 0, 0))
    olhar(C, (1, 0, 0, 0), (4.4, 7, 0, 7), (8.5, 0, 0, 20), (12.5, -16, 1, 21), (22.5, -16, 1, 21), (30, -4, 0, 6), (36, 0, 0, 0), (37, 0, 0, 0))
    C.chaves("ombL", (1, None), (4.4, (0, -9, -10)), (8, (0, -3, -14)), (12.5, (0, 3, -16)), (22.5, (0, 3, -16)), (32, None), (37, None))
    C.chaves("ombR", (1, None), (4.4, (0, 9, 2)), (8, (0, 1, -6)), (12.5, (0, -6, -12)), (22.5, (0, -6, -12)), (32, None), (37, None))
    # o pé direito recua num pulo curto e volta
    xr, yr = PARADO["peR"]
    C.chaves("peR", (1, None), (4, None), (8.5, (xr - .030, yr + .250)), (24, (xr - .030, yr + .250)), (29.5, None), (37, None))
    C.chaves("altR", (1, 0), (4, 0), (6.2, .060), (8.5, 0), (24, 0), (26.8, .035), (29.5, 0), (37, 0))
    C.chaves("incR", (1, 0), (3.6, 0), (6, 12), (8.8, -9), (12, 0), (23.4, 0), (26, -8), (29, 6), (30.5, 0), (37, 0))
    C["segue"] = C.curva((1, 1), (3, 0), (27, 0), (37, 1))[:, None]
    f = pelas_palmas
    forcado(C, 620, (1, None), (4.6, f((-300, 20, 1210), (-80, -330, 1290), 420, 870)), (8.5, f((-302, 110, 1110), (-80, -400, 1240), 350, 900)), (12.5, f((-282, -20, 1020), (-88, -576, 1100), 330, 905)), (22.5, f((-282, -24, 1024), (-88, -580, 1104), 330, 905)), (29, f((-294, 60, 1080), (-48, -392, 1010), 390, 898)), (35.5, None), (37, None))
    C.chaves("pegaR", (1, None), (4.6, 420), (8.5, 350), (12.5, 330), (22.5, 330), (29, 390), (35.5, None), (37, None))
    C.chaves("pegaL", (1, None), (4.6, 870), (8.5, 900), (12.5, 905), (22.5, 905), (29, 898), (35.5, None), (37, None))
    C["soltaR"] = 8 * C.curva((1, 0), (3, .3), (6, 1), (9, .8), (12, 0), (23, 0), (26, 1), (33, 1), (36, 0), (37, 0))[:, None]
    C["soltaL"] = C["soltaR"] * .9
    # o chapéu fica no ar quando a cabeça desce e volta a assentar
    C.pulo = C.curva((1, 0), (2.6, 0), (5.2, .038), (7.6, 0), (9, .007), (10.4, 0), (T, 0))
    C.chaves("cha_r", (1, None), (3, (2, 0, 0)), (5.4, (-9, 3, 0)), (8, (3, -1, 0)), (10.5, (-1, 0, 0)), (14, None), (37, None))
    return c.acao(C, entra=2, sai=6, sai_panos=8)


CORPO = ["cabeca", "cabelo", "tunica_corpo", "tunica_papo", "cinto", "calca_E", "calca_D"]
CHAO_CHAPEU = np.array([-.52, -.95])                                          # onde o chapéu para
# pose final da `death`, já apoiada: meio de bruços sobre o lado esquerdo, joelho direito dobrado à frente, a face direita à mostra
FIM = dict(quadril=(0.4053, 0.03928, -0.8795), quadril_r=(79.9, 58.52, 39.36), sp0=(8.566, 5.064, 14.33), sp1=(9.518, 5.627, 15.92), sp2=(10.47, 6.189, 17.51), pesc=(-28.84, -16.82, -24.13), cabeca=(-7.199, -13.86, -42.7), ombL=(0, 4, -8), ombR=(0, 0, 8),
           torL=(-0.2043, 0.569, 0.07832), torR=(-0.09682, 0.1411, 0.07475), rpeL=(101.7, 84.42, 20.45), rpeR=(142.4, 64.66, 38.45), jdL=(-0.5951, -0.8022, -0.04749), jdR=(-0.1163, -0.9609, -0.2514))


def morrer(c):
    """Leva a mão à barriga, dobra-se e não cabe na dobra: ajoelha apoiado no forcado, o cabo foge, o chapéu cai; dobra-se sobre as coxas, aguenta um instante e tomba para a esquerda."""
    T = 80
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1)
    C.chaves("quadril", (1, None), (3, (-.012, .020, -.050)), (7, (-.020, -.030, -.108)), (9.5, (-.022, -.070, -.150)), (11, (-.024, -.110, -.222)), (12.2, (-.026, -.145, -.305)), (13.2, (-.027, -.175, -.375)), (14.3, (-.028, -.198, -.420)), (17, (-.026, -.232, -.428)), (19, (-.018, -.245, -.428)), (22, (0, -.260, -.425)), (25, (0, -.240, -.425)), (29, (0, -.130, -.460)), (34, (0, .060, -.690)), (38, (0, .105, -.735)), (44, (0, .110, -.745)), (49, (.010, .108, -.745)),
             (51.5, (.055, .098, -.722)), (54, (.150, .080, -.738)), (57, (.300, .040, -.850)), (61, (.390, .015, -.885)), (69, (.405, .020, -.885)), (80, (.405, .020, -.885)))
    C.chaves("quadril_r", (1, None), (3, (3, 7, -2)), (8, (6, 5, -4)), (15, (9, 1, 0)), (18, (8, 0, 0)), (22, (6, 0, 0)), (29, (18, 0, 0)), (36, (48, 0, 0)), (41, (56, 0, 0)), (44, (58, 0, 0)), (49, (58, 3, 0)), (53, (57, 24, 0)), (57, (50, 74, 0)), (59, (48, 84, 0)), (61, (46, 82, 0)), (69, (42, 84, 0)), (80, (42, 84, 0)))
    tronco(C, (1, 0, 0, 0), (3, 6, 14, 0), (8, 14, 6, -2), (15, 16, 0, 2), (18, 20, 0, 4), (22, 18, 0, 6), (29, 28, 0, 12), (33, 36, 0, 15), (36, 40, 0, 15), (39, 36, 0, 15), (44, 44, 0, 15), (49, 45, 0, 15), (54, 44, -4, 15), (58, 36, -10, 14), (61, 30, -4, 12), (69, 22, -3, 12), (80, 22, -3, 12), atraso=.6)
    olhar(C, (1, 0, 0, 0), (3, 12, 8, 2), (8, 10, 4, -6), (15, 6, 0, -10), (18, 24, 0, -14), (22, 14, 0, -14), (25, 28, 0, -14), (31, 34, 0, -14), (37, 24, 0, -14), (44, 26, 0, -14), (49, 27, 0, -14), (56, 24, 6, -14), (59, 10, -16, -14), (62, 12, -8, -14), (69, 14, -9, -14), (80, 14, -9, -14))
    C.chaves("ombL", (1, None), (8, (0, 0, -14)), (30, (0, -4, -16)), (44, (0, -8, -18)), (60, (0, 4, -20)), (80, (0, 4, -20)))
    C.chaves("ombR", (1, None), (8, (0, 2, 14)), (24, (0, 2, 14)), (34, (0, -2, 8)), (60, (0, 0, 20)), (80, (0, 0, 22)))
    # pernas: ajoelha com a de trás (direita), depois a esquerda; senta nos calcanhares; as canelas escorregam no tombo
    (xl, yl), (xr, yr), z0 = PARADO["peL"], PARADO["peR"], c.m.cab[P + "LeftFoot"][2]
    C["pernaR"], C["pernaL"] = C.curva((1, 0), (10, 0), (15, 1), (80, 1))[:, None], C.curva((1, 0), (15, 0), (20, 1), (80, 1))[:, None]
    C.chaves("torR", (1, (xr, yr, z0)), (10, (xr, yr, z0)), (14, (-.168, .115, .165)), (17, (-.162, .124, .226)), (24, (-.162, .124, .228)), (34, (-.150, .150, .085)), (49, (-.145, .150, .080)), (54, (-.080, .140, .110)), (58, (-.060, .080, .240)), (62, (-.150, .070, .230)), (69, (-.225, .010, .200)), (80, (-.230, .008, .196)))
    C.chaves("torL", (1, (xl, yl, z0)), (15, (xl, yl, z0)), (18.5, (.165, .030, .135)), (22, (.160, .098, .226)), (25, (.160, .098, .228)), (34, (.140, .130, .085)), (49, (.135, .130, .080)), (54, (.090, .110, .080)), (58, (.000, .040, .075)), (62, (-.130, -.030, .070)), (69, (-.250, -.090, .066)), (80, (-.255, -.092, .065)))
    C.chaves("rpeR", (1, (0, 0, -22)), (10, (0, 0, -22)), (14, (44, 0, -12)), (17, (62, 0, -6)), (24, (64, 0, -6)), (32, (118, 0, -4)), (49, (126, 0, -4)), (54, (116, 16, -4)), (59, (84, 66, 0)), (69, (66, 80, 0)), (80, (66, 80, 0)))
    C.chaves("rpeL", (1, (0, 0, 10)), (15, (0, 0, 10)), (18.5, (38, 0, 6)), (22, (62, 0, 4)), (25, (64, 0, 4)), (32, (118, 0, 4)), (49, (126, 0, 4)), (54, (112, 26, 2)), (58, (88, 80, 0)), (69, (72, 86, 0)), (80, (72, 86, 0)))
    C.chaves("jdR", (1, (-.35, -.94, 0)), (10, (-.35, -.94, 0)), (17, (-.10, -.95, -.30)), (24, (-.10, -.95, -.30)), (34, (-.12, -.98, .10)), (49, (-.12, -.98, .10)), (57, (-.45, -.85, .28)), (69, (-.60, -.80, .06)), (80, (-.60, -.80, .06)))
    C.chaves("jdL", (1, (.17, -.98, 0)), (15, (.17, -.98, 0)), (22, (.10, -.95, -.30)), (25, (.10, -.95, -.30)), (34, (.12, -.98, .10)), (49, (.12, -.98, .10)), (57, (-.30, -.95, 0)), (69, (-.60, -.80, -.02)), (80, (-.60, -.80, -.02)))
    pouso.deita(C, 52, 62, FIM, pernas=2)
    c.assentar(C, CORPO, 12, colar=60)
    c.fixar_joelhos(C, {"R": (17, 48, (-.160, -.285, .078), (0, 1), .125), "L": (22, 48, (.160, -.310, .078), (0, 1), .125)}, entra=6, sai=6)
    # forcado: planta-o de pé à direita e desce por ele com a mão direita, a esquerda na barriga; largado no 24, o cabo tomba para fora e bate
    b, L = (-235, -1030, 60), pelo_ponto
    C["segue"] = C.curva((1, 1), (4, 0), (T, 0))[:, None]
    forcado(C, 1600, (1, None), (3, pelas_palmas((-350, -290, 1130), (-215, -590, 960), 440, 870)), (6.2, L((-205, -1070, 300), 1600, (.18, -.42, -.89), (0, -.89, .42))), (9.5, L(b, 1600, (.13, -.24, -.96), (0, -.96, .24))), (17, L(b, 1600, (.11, -.17, -.98), (0, -.98, .17))), (24, L(b, 1600, (.12, -.14, -.98), (0, -.98, .14))),
            *((q, L(b, 1600, (.71 * math.sin(math.radians(g)), -.70 * math.sin(math.radians(g)), -math.cos(math.radians(g))), (0, -math.cos(math.radians(g * .6)), math.sin(math.radians(g * .6))))) for q, g in ((28, 16), (31, 27), (34, 44), (37, 68), (39, 89), (40.5, 86.5), (42, 89), (80, 89))))
    pousa(c, C, C.curva((1, 0), (7.5, 0), (9.5, 1), (80, 1)))
    C.chaves("pegaR", (1, None), (6, 540), (9.5, 570), (14, 640), (18, 800), (23, 810), (29, 830), (80, 830))
    C.chaves("pegaL", (1, None), (5, 740), (80, 740))
    C["soltaR"], C["soltaL"] = C.curva((1, 0), (9, 0), (12, 7), (22, 5), (25, 40), (80, 40))[:, None], C.curva((1, 0), (3, 30), (80, 40))[:, None]
    C["livreR"], C["livreL"] = C.curva((1, 0), (24, 0), (30, 1), (80, 1))[:, None], C.curva((1, 0), (2.5, .06), (8.5, 1), (80, 1))[:, None]
    for l in "LR":
        C["mao_de" + l], C["mao_peso" + l] = np.tile(np.array(SOLTA, float), (T, 1)), C.curva((1, 0), (24, 0), (32, 1), (80, 1))[:, None]
    C.chaves("maoL", (1, (.02, -.56, .62)), (23, (.02, -.56, .62)), (28, (.05, -.56, .50)), (33, (.10, -.66, .22)), (37, (.10, -.74, .036)), (49, (.10, -.74, .030)), (54, (.38, -.84, .034)), (59, (.85, -.78, .034)), (69, (1.10, -.60, .032)), (80, (1.10, -.60, .032)))
    C.chaves("dedL", (1, (-.5, -.8, -.3)), (23, (-.5, -.8, -.3)), (31, (-.5, -.75, -.4)), (37, (-.45, -.89, 0)), (49, (-.45, -.89, 0)), (58, (.5, -.85, 0)), (80, (.6, -.8, 0)))
    C.chaves("palL", (1, (0, .3, -1)), (23, (0, .3, -1)), (37, (0, 0, -1)), (80, (0, 0, -1)))
    C.chaves("maoR", (1, (-.16, -.44, .70)), (24, (-.16, -.44, .66)), (30, (-.30, -.42, .50)), (37, (-.34, -.62, .12)), (41, (-.30, -.70, .036)), (49, (-.30, -.70, .034)), (54, (-.10, -.76, .16)), (59, (.40, -.80, .30)), (64, (.56, -.82, .040)), (80, (.56, -.82, .036)))
    C.chaves("dedR", (1, (.4, -.8, -.4)), (24, (.4, -.8, -.4)), (37, (.35, -.9, -.2)), (49, (.35, -.94, 0)), (60, (.45, -.85, -.2)), (66, (.5, -.86, 0)), (80, (.5, -.86, 0)))
    C.chaves("palR", (1, (.6, .1, -.7)), (24, (.6, .1, -.7)), (40, (0, 0, -1)), (54, (0, 0, -1)), (66, (0, 0, -1)), (80, (0, 0, -1)))
    C["mao_pesoL"] = C.curva((1, 0), (2, 0), (6, 1), (80, 1))[:, None]
    chao, d = dict(pal=(0, 0, -1), vira=5, pulso=.022), (.76, -.60, .10)
    C.solto = {
        "Left": AR.Solto((49, 54), [                                             # apara o tombo, a mão corre no chão e o braço fica estendido para lá da cabeça
            (54, dict(U=(.3, -.8, .5), roda=0, dobra=60, prona=40, manso=.4, mao=(.52, -.84, .080), pal=(0, 0, -1), ded=(.2, -.97, 0), vira=.8)),
            (57, dict(U=(.1, -.3, .95), roda=30, dobra=30, prona=40, manso=.6, mao=(.96, -.76, .075), pal=(0, 0, -1), ded=(.6, -.8, .1), vira=.8)),
            (62, dict(U=(-.1, .3, .93), roda=38, dobra=8, prona=26, flete=-15, manso=.5, mao=(1.17, -.57, .055), cot_em=(.99, -.30, .075), pal=(0, 0, -1), ded=(.6, -.8, 0), vira=1.5, pulso=.022)),
            (67, dict(segue=True, manso=.5, mao=(1.18, -.57, .047), cot_em=(1.0, -.30, .056), pal=(0, 0, -1), ded=(.6, -.8, 0), vira=1.5, pulso=.022)), (80, None)]),
        "Right": AR.Solto((51, 56), [                                            # vem por cima, atrasada, e cai ao lado do rosto
            (55, dict(U=(-.20, -.95, -.10), dobra=45, mao=(.20, -.86, .20), pal=(0, 0, -1), ded=(.5, -.8, -.1), vira=3)),
            (59, dict(U=(-.45, -.85, .10), dobra=60, mao=(.60, -.86, .15), pal=(0, 0, -1), ded=(.65, -.7, 0), vira=4)),
            (62, dict(U=(-.75, -.40, .05), dobra=75, mao=(.71, -.82, .052), cot_em=(.47, -.59, .11), ded=d, **chao)),
            (66, dict(U=(-.9, -.1, -.1), dobra=80, mao=(.72, -.80, .045), cot_em=(.47, -.57, .055), ded=d, **chao)),
            (70, dict(U=(-.9, -.1, -.1), dobra=80, mao=(.72, -.80, .045), cot_em=(.47, -.57, .055), ded=d, **chao)), (80, None)])}
    for l in "LR":                                                               # no chão a mão fica mole: as pontas dos dedos pousam
        C["mao_de" + l] = C["mao_de" + l] + (np.array(MOLE) - np.array(SOLTA)) * suave(53, 61, q)[:, None]
    barriga(c, C, C.curva((1, 1), (23, 1), (30, 0), (80, 0)))
    chapeu_cai(c, C, 23)
    M, rel = c.acao(C, entra=2, entra_panos=1, sai=-1, chao=.045, chao_pano=20, quieto=71, lat=(-60, 95), largo="LR", solto=np.array([110., 14, 80]),
                    saia=dict(mole=suave(28, 38, q), entra=1, freia=64, k=dict(toca=120000., chao=120000.), depois=(suave(24, 30, q) * (1 - suave(62, 68, q)), dict(lim_d=.20, lim_e=(-1.4, .6), desl=50.)),
                              veste=10 * suave(26, 32, q) * (1 - .7 * suave(62, 70, q))))
    if "SEM_PANO" not in os.environ:                                            # dobrado sobre as coxas, a frente da túnica fica deitada nelas; antes a ponta saía pelo flanco
        PD.com_a_perna(M, c.m.rest, c.m.cab, {"sec_tunica_FE": P + "LeftUpLeg", "sec_tunica_FD": P + "RightUpLeg"}, suave(29, 35, q))
    return M, rel


def barriga(c, C, w):
    """A mão esquerda aperta o golpe, abaixo das costelas: acompanha o tronco enquanto `w` (T,) vale 1."""
    B = c.corpo(C)[0][P + "Spine"]
    w = w[:, None]
    for n, v in (("maoL", A.apl(B, np.array([-.035, -.192, 1.125]))[:, 0]), ("dedL", vez(B[:, :3, :3], np.broadcast_to([-.94, .10, -.30], (C.T, 3)))), ("palL", vez(B[:, :3, :3], np.broadcast_to([.05, .98, .10], (C.T, 3))))):
        C[n] = C[n] * (1 - w) + v * w


def chapeu_cai(c, C, q0):
    """O chapéu sai da cabeça no tranco do segundo joelho, cai por gravidade, bate de borda, bambeia como moeda e deita."""
    T, q = C.T, np.arange(1, C.T + 1)
    M, _, _ = c.corpo(C)
    H, cab = M[P + "Head"], c.m.cab["sec_chapeu"]
    p0 = A.apl(H, cab)[q0 - 1, 0]
    R0 = H[q0 - 1, :3, :3]
    v0 = np.array([-.30, -1.65, .6])
    t = np.maximum(q - q0, 0) / 30.
    p = p0 + v0 * t[:, None] - np.array([0, 0, 4.9]) * t[:, None] ** 2
    V = c.m.V[c.m.verts("chapeu")] - cab
    deita = A.rot(np.array([[6., 0, 30]]))[0]                                       # desfaz os 6 graus com que ele assenta na cabeça
    n = next(i for i in range(q0, T) if (p[i] + V @ (A.eixo_ang((1, .3, 0), 26.) @ deita).T)[:, 2].min() < 0)       # quadro do baque
    u = np.clip((q - 1 - n) / 15., 0, 1)
    az, tb = 2.2 + 9.0 * u ** 1.5, 26 * (1 - u) ** 1.4
    W = A.eixo_ang(np.c_[np.cos(az), np.sin(az), 0 * az], tb) @ deita
    w = suave(0, n + 1 - q0, q - q0)
    R = A.slerp(np.broadcast_to(R0, W.shape), W, w)
    d = suave(n, n + 13, q - 1)[:, None]
    p[n:, :2] = p[n, :2] + v0[:2] * .16 * d[n:]
    z = -(np.einsum("tij,nj->tni", R, V)[..., 2].min(1))
    p[:, 2] = np.where(q - 1 >= n, z + .0005, np.maximum(p[:, 2], z))
    C["cha_w"] = suave(q0 - 1, q0 + 1, q)[:, None]
    C["cha_p"], C["cha_q"] = p, quat(R)
    print(f"   chapéu: sai no {q0}, bate no {n + 1}, para no {n + 16} em", p[-1].round(2).tolist())


def calca_sob_a_tunica(ob, versao, fx, recua=.065):
    """A frente alta da calça, sempre coberta pela túnica, entra até 65 mm: com a coxa dobrada ela subia por cima da dobra do pano e aparecia
    a 52 graus. Só posição de vértice; contagem, UV e pesos não mudam."""
    me = ob.data
    pontos = lambda *ps: {i for p in ps for f in range(*map(int, fx[p])) for i in me.polygons[f].vertices}  # noqa: E731
    nomes = {g.index: g.name for g in ob.vertex_groups}
    peso = lambda i, t: sum(g.weight for g in me.vertices[i].groups if t in nomes[g.group])  # noqa: E731
    vs, n = pontos("calca_E", "calca_D"), 0
    vs |= {i for i in pontos("forro") if peso(i, "UpLeg") > .2 and not peso(i, "sec_")}        # o verso da calça vai junto: ficava para trás e furava a túnica na corrida
    for i in vs:
        v = me.vertices[i].co
        k = min(max((v.z - .74) / .20, 0), 1) * min(max((.01 - v.y) / .08, 0), 1)
        if k > 0:
            v.y += recua * k
            n += 1
    me.update()
    print(f"[martim-peres] frente da calça sob a túnica: {n} vértices")


class Aba(A.Painel):
    """Painel da frente que, parado, gira `fecha` graus para o meio: é o que fecha a fenda."""

    def __init__(self, *a, fecha=0., **k):
        super().__init__(*a, **k)
        self.fecha = fecha

    def da_coxa(self, M):
        return super().da_coxa(M) + self.fecha


def _solta(n, T):
    """1 nos quadros em que a mão está fora do cabo de propósito: a régua não cobra contato."""
    q = np.arange(1, T + 1)
    d = {"death": {"Left": q > 2, "Right": q > 23}}.get(n, {})
    return {l: d.get(l, np.zeros(T)) * 1.0 for l in A.LADOS}


BARRA = ["tunica_barra_E", "tunica_barra_D"]
ABAS = [f"sec_tunica_{k}" for k in ("FE", "FD", "TE", "TD")]
TETO = {k: 18 for k in ABAS}                                                     # em pé, a coxa já leva o pano: o painel só completa, sem levantar voo
FICHA = A.Ficha(
    slug="martim-peres", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=PE.RAIO_CABO, minimo=PZ.MINIMO, pega=pega, prona=.52, parado=PARADO, vel=VEL,
    props=("sec_arma", "sec_chapeu", "sec_fita"), montado=montado,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": atacar, "hit": apanhar, "alert": alertar, "death": morrer, "work-loop": trabalhar},
    saia=dict(cima=[f"sec_tunica_{k}" for k in ("FE", "FD", "TE", "TD")], baixo=[], pano=BARRA, pernas=["calca_E", "calca_D"], coxa=.060, joelho=.045, quadril=.085, folga=.012),
    obst={"Head": ("cabeca",), "Spine2": ("tunica_corpo", "tunica_papo"), "Spine1": ("tunica_corpo", "tunica_papo"), "Hips": ("tunica_papo", *BARRA, "cinto")}, obst_alto={"Spine2": ("tunica_corpo",), "Spine1": ("tunica_corpo",)},
    r_alto=.050, r_ante=.044, r_mao=.040,
    op={"Right": dict(torce=60, dobra=40, lat=(4, 66), humano=4, liso=12), "Left": dict(torce=60, dobra=38, lat=(0, 60), humano=4, liso=12, solto=np.array([25., 10, 50]))},
    polegares={"Left": {-8: (-50, 10, 40), 0: (-46, 17, 37), 8: (-32, 11, 22), 20: (-40, 20, 30), 25: (-40, 20, 50)}},      # fecha por cima do cabo: a mão segura, não carrega
    grupos=lambda: [A.Grupo([Aba("sec_tunica_FE", PZ.EIXOS["sec_tunica_FE"], 80, w=9.5, z=.42, lado=5, fecha=-7.), Aba("sec_tunica_FD", PZ.EIXOS["sec_tunica_FD"], 80, w=9.5, z=.42, lado=5, fecha=7.),
                             A.Painel("sec_tunica_TE", PZ.EIXOS["sec_tunica_TE"], 50, w=9.0, z=.40, lado=5), A.Painel("sec_tunica_TD", PZ.EIXOS["sec_tunica_TD"], 50, w=9.0, z=.40, lado=5)], BARRA, ["calca_E", "calca_D"], .004, alav=.06)],
    brisa=lambda T: np.c_[onda(T, (1, .5, .1), (3, .3, .4)), onda(T, (1, .4, 0), (2, .3, .2)), np.zeros(T)],
    sem_mao=_solta, acerto_malha=calca_sob_a_tunica,
    poses_rig=[("idle-loop", 1), ("walk-loop", 6), ("run-loop", 5), ("attack", 9), ("attack", 13), ("alert", 13), ("death", 80), ("work-loop", 26)],
    quadro={"attack": (3.0, (-.10, -.75, .95)), "work-loop": (3.0, (-.25, -.65, .90)), "death": (3.3, (0, -.55, .60)), "alert": (2.3, (0, -.25, .92))},
    medir=dict(apoios=dict(pe_D=(["sapato_D"], ["RightFoot", "RightToeBase"], 1, 10), pe_E=(["sapato_E"], ["LeftFoot", "LeftToeBase"], 1, 15), joelho_D=(["calca_D"], ["RightLeg"], 17, 28), joelho_E=(["calca_E"], ["LeftLeg"], 22, 28)),
               arma=["forcado"], pano=[*BARRA, "tunica_avesso_E", "tunica_avesso_D", "tunica_beira_E", "tunica_beira_D", "tunica_papo", "forro", "cinto", "fita_pontas"], mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               corpo_todo=["cabeca", "cabelo", "mao_E", "mao_D", "punho_E", "punho_D", "manga_E", "manga_D", "tunica_corpo", "tunica_papo", *BARRA, "cinto", "calca_E", "calca_D", "tornozelo_E", "tornozelo_D", "sapato_E", "sapato_D", "chapeu"],
               pares={"braco_tunica": (["mao_E", "mao_D", "punho_E", "punho_D"], ["tunica_corpo", "tunica_papo"]), "chapeu_tunica": (["chapeu"], ["tunica_corpo"])},
               cobre={"perna_tunica": (["calca_E", "calca_D"], BARRA, .95)}))

if __name__ == "__main__":
    A.principal(FICHA, sys.argv[1:])
