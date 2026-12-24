"""Animações do Estêvão (setor Animador): oito ações a 30 fps, iguais nas duas versões. Código comum em
../camponeses/comum/animacao.py.

    python3 personagens/estevao-gil/animacao.py base TRAB                      # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import modelo as X  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import animacao as A  # noqa: E402
from comum.animacao import Canais, onda, passada, quadro_arma, quat  # noqa: E402


def pega(s):
    """Ponto do eixo curvo do cabo a s mm do pé, no referencial do machado (m)."""
    return np.array([PR.ponto(x, PR._flecha(x)) for x in np.atleast_1d(s)]) / 1000


PARADO = dict(quadril=(0, .015, -.020), sp0=(2, 0, 0), sp1=(2, 0, 0), sp2=(2, 0, 0), pesc=(6, 0, 0), cabeca=(-3, 0, 0), ombL=(0, 7, -10), ombR=(0, -7, 0),
              peL=(.262, .015), peR=(-.262, .015), girL=20, girR=20, pegaL=110, pegaR=610)
VEL = {"walk-loop": .92, "run-loop": 2.15}


def machado(C, s0, *ks):
    """Poses-chave do machado: (quadro, onde fica o ponto a s0 mm do pé, direção do cabo, direção do fio). None = parado."""
    pq, pp = C.padrao["arma_q"], C.padrao["arma_p"]
    loc = pega(s0)[0]
    R0 = A.de_quat(pq)
    qs, ps, ant = [], [], pq
    for k in ks:
        R = R0 if k[1] is None else quadro_arma(k[2], k[3])
        q = quat(R[None])[0]
        q = -q if q @ ant < 0 else q
        ant = q
        qs.append((k[0], q))
        ps.append((k[0], R0 @ loc + pp if k[1] is None else np.array(k[1], float)))
    C.chaves("arma_q", *qs)
    C.chaves("arma_p", *ps)
    C["arma_p"] = C["arma_p"] - A.vez(A.de_quat(C["arma_q"]), np.broadcast_to(loc, (C.T, 3)))


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """Respira pela barriga, passa o peso de um pé para o outro e, no meio, reajusta a mão direita no cabo."""
    T = 101
    C = Canais(T, c.f.parado)
    z, ar = np.zeros(T), onda(T, (2, 1, -.22))                                  # duas respirações por volta
    C.soma("quadril", np.c_[onda(T, (1, .016, 0)), onda(T, (1, .004, .25)), -.0035 - .0035 * onda(T, (2, 1, .25)) + .001 * ar])
    C.soma("quadril_r", np.c_[-.3 * ar, onda(T, (1, -1.1, 0)), onda(T, (1, .8, .1))])
    C.soma("sp0", np.c_[-.5 * ar, onda(T, (1, .5, -.03)), onda(T, (1, -.4, .05))])
    C.soma("sp1", np.c_[-.9 * onda(T, (2, 1, -.25)), onda(T, (1, .4, -.06)), z])
    C.soma("sp2", np.c_[-.6 * onda(T, (2, 1, -.28)), onda(T, (1, .3, -.08)), onda(T, (1, -.6, .02))])
    C.soma("ombL", np.c_[z, -.7 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, .7 * onda(T, (2, 1, -.30)), z])
    C.soma("pesc", np.c_[.8 * onda(T, (2, 1, -.32)), z, onda(T, (1, 1.2, -.05))])
    olha = C.curva((1, 0), (28, 0), (38, 1), (56, 1), (68, -.45), (84, -.45), (96, 0), (101, 0))
    C.soma("cabeca", np.c_[.6 * onda(T, (2, 1, -.36)), z, 6 * olha])
    r = C.curva((1, 0), (47, 0), (52, 1), (56, 1), (61, 0), (101, 0))            # abre, corre dois dedos no cabo e fecha
    C["soltaR"] = 26 * r[:, None]
    C["pegaR"] = C["pegaR"] - 22 * C.curva((1, 0), (50, 0), (58, 1), (70, 1), (92, 0), (101, 0))[:, None]
    return C


def andar(c):
    """Passo pesado e aberto; o machado vai baixo, atravessado; os ombros giram contra o quadril."""
    T = 35
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    passada(C, "R", 0, v, .64, -.035, -.170, .075, 15, -30, -36, fora=12, abre=.018)
    passada(C, "L", .5, v, .64, -.035, .170, .075, 15, -30, -36, fora=12, abre=.018)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               1 = um lado, 2 = cada passo
    C["quadril"] = np.c_[-.030 * k(1, .30), .004 * k(2, .1), -.048 - .017 * k(2, .13)]
    C["quadril_r"] = np.c_[3 + 1.2 * k(2, .16), 3.0 * k(1, .27), 6.5 * k(1, .02)]
    C["sp0"] = np.c_[3.5 + 1.0 * k(2, .20), -1.6 * k(1, .28), -3.5 * k(1, .05)]
    C["sp1"] = np.c_[3 + 1.2 * k(2, .24), -1.4 * k(1, .30), -4.5 * k(1, .08)]
    C["sp2"] = np.c_[3 + 1.0 * k(2, .28), -.8 * k(1, .32), -4.0 * k(1, .11)]
    C["pesc"] = np.c_[4 - 1.2 * k(2, .30), .8 * k(1, .34), 3.0 * k(1, .13)]
    C["cabeca"] = np.c_[-7 - 1.6 * k(2, .36), .9 * k(1, .38), 2.8 * k(1, .16)]
    C["ombL"] = np.c_[z, 4 + 1.4 * k(2, .30), -7 + 2.5 * k(1, .13)]
    C["ombR"] = np.c_[z, -4 - 1.4 * k(2, .30), 5 + 2.5 * k(1, .13)]
    C["pegaL"], C["pegaR"] = np.full((T, 1), 130.0), np.full((T, 1), 620.0)
    q = np.c_[-.93 + 0 * f, -.12 + .05 * k(1, .16), .30 + .035 * k(2, .42) + .03 * k(1, .16)]
    C["arma_q"] = quat(quadro_arma(q, np.c_[z - .1, z - .82, z - .55]))
    p = np.c_[.125 + .008 * k(1, .2), -.410 + .008 * k(2, .4), .875 - .012 * k(2, .24)]
    C["arma_p"] = p - A.vez(A.de_quat(C["arma_q"]), np.broadcast_to(pega(130)[0], (T, 3)))
    return c.ciclo(C, vento=np.tile([0, .9, 0.], (T, 1)))


def correr(c):
    """Não é corredor: tronco à frente, passo curto e batido."""
    T = 23
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    passada(C, "R", 0, v, .42, -.02, -.155, .13, 9, -32, -56, fora=14, abre=.03)
    passada(C, "L", .5, v, .42, -.02, .155, .13, 9, -32, -56, fora=14, abre=.03)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.022 * k(1, .20), .010 * k(2, .1), -.070 - .032 * k(2, .16)]
    C["quadril_r"] = np.c_[7 + 2.2 * k(2, .18), 3.0 * k(1, .18), 9 * k(1, .02)]
    C["sp0"] = np.c_[5.5 + 1.8 * k(2, .24), -1.6 * k(1, .20), -5 * k(1, .05)]
    C["sp1"] = np.c_[5 + 2.2 * k(2, .30), -1.4 * k(1, .23), -6 * k(1, .09)]
    C["sp2"] = np.c_[4 + 1.8 * k(2, .36), -.8 * k(1, .26), -5 * k(1, .13)]
    C["pesc"] = np.c_[-4 - 2.0 * k(2, .36), 1.0 * k(1, .3), 4 * k(1, .14)]
    C["cabeca"] = np.c_[-12 - 2.0 * k(2, .42), 1.0 * k(1, .34), 3 * k(1, .18)]
    C["ombL"] = np.c_[z, 3 + 2.4 * k(2, .36), -8 + 3 * k(1, .15)]
    C["ombR"] = np.c_[z, -3 - 2.4 * k(2, .36), 4 + 3 * k(1, .15)]
    C["pegaL"], C["pegaR"] = np.full((T, 1), 130.0), np.full((T, 1), 600.0)
    C["arma_q"] = quat(quadro_arma(np.c_[-.90 + 0 * f, -.12 + .09 * k(1, .18), .42 + .05 * k(2, .46) + .04 * k(1, .18)], np.c_[z - .1, z - .88, z - .42]))
    p = np.c_[.14 + .012 * k(1, .2), -.455 + .012 * k(2, .4), .985 - .022 * k(2, .30)]
    C["arma_p"] = p - A.vez(A.de_quat(C["arma_q"]), np.broadcast_to(pega(130)[0], (T, 3)))
    return c.ciclo(C, vento=np.tile([0, 5.0, 0.], (T, 1)), r_alto=.060)


def golpear(c):
    """O golpe: machado por cima do ombro direito, investida com o pé esquerdo e machadada em diagonal no peito de quem está na frente; o corpo segue o ferro, ele freia embaixo e volta à guarda."""
    T = 42
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (-.016, .034, -.040)), (7, (-.040, .056, -.044)), (9, (-.042, .054, -.046)), (11, (-.012, -.062, -.062)), (13, (.018, -.150, -.092)), (15.5, (.034, -.180, -.122)), (18.5, (.034, -.176, -.118)), (25, (.018, -.090, -.070)), (32, (.004, .004, -.034)), (38, None), (42, None))
    C.chaves("quadril_r", (1, None), (4, (1, 0, -9)), (7, (-3, 0, -20)), (9, (-3, 0, -21)), (11, (4, 0, -7)), (13, (10, 0, 7)), (15.5, (14, 0, 17)), (18.5, (13, 0, 17)), (26, (5, 0, 7)), (34, (1, 0, 0)), (39, None), (42, None))
    for n, g, w in (("sp0", 1.0, .8), ("sp1", 1.1, 1.0), ("sp2", 1.1, 1.1)):
        C.chaves(n, (1, None), (4, (0, 0, -5 * w)), (7.2, (-5 * g, 0, -10 * w)), (9.2, (-6 * g, 0, -10.5 * w)), (11.2, (2 * g, 0, -4 * w)), (13.2, (8 * g, 0, 4 * w)), (15.8, (12 * g, 0, 9 * w)), (18.8, (11 * g, 0, 9 * w)), (26, (5 * g, 0, 3 * w)), (34, (2.5 * g, 0, 0)), (39, None), (42, None))
    # os olhos não saem do inimigo: pescoço e cabeça desfazem o giro do corpo
    C.chaves("pesc", (1, None), (4, (6, 0, 10)), (7, (8, 0, 22)), (9, (8, 0, 23)), (11.5, (2, 0, 8)), (13.5, (-6, 0, -8)), (16, (-9, 0, -18)), (19, (-9, 0, -18)), (26, (0, 0, -7)), (36, None), (42, None))
    C.chaves("cabeca", (1, None), (4, (-2, 0, 11)), (7, (4, 0, 25)), (9, (4, 0, 26)), (11.5, (-4, 0, 8)), (13.5, (-19, 0, -8)), (16, (-31, 0, -19)), (19, (-30, 0, -19)), (26, (-9, 0, -7)), (36, None), (42, None))
    C.chaves("ombL", (1, None), (8, (0, -9, -16)), (10.5, (0, -9, -18)), (13, (0, 1, -16)), (16, (0, 4, -6)), (19, (0, 4, -6)), (28, (0, 5, -10)), (38, None), (42, None))
    C.chaves("ombR", (1, None), (7.5, (0, 14, -8)), (9.2, (0, 14, -8)), (11, (0, 10, 8)), (13.5, (0, -3, 20)), (16, (0, -4, 24)), (19, (0, -4, 24)), (28, (0, -6, 10)), (38, None), (42, None))
    # o pé esquerdo entra com o golpe e volta depois dele; o direito gira na ponta e empurra
    x, y = PARADO["peL"]
    C.chaves("peL", (1, None), (8, None), (12.2, (x - .040, y - .360)), (24, (x - .040, y - .360)), (30.5, None), (42, None))
    C.chaves("altL", (1, 0), (8, 0), (10.2, .060), (12.2, 0), (24, 0), (27.2, .042), (30.5, 0), (42, 0))
    C.chaves("incL", (1, 0), (7.6, 0), (9.6, -12), (12, 14), (13.3, 0), (23.5, 0), (26, 10), (29.6, -8), (31.5, 0), (42, 0))
    C.chaves("incR", (1, 0), (8.5, 0), (12.5, -16), (16, -26), (19.5, -24), (27, 0), (42, 0))
    machado(C, 110, (1, None), (3, (.045, -.425, .930), (-.90, -.02, .44), (-.09, -.94, -.3)), (5.4, (.010, -.400, 1.17), (-.76, .34, .55), (-.30, -.86, .30)), (7.8, (-.055, -.320, 1.460), (-.46, .82, .36), (.05, -.30, .95)),
            (9.3, (-.055, -.325, 1.480), (-.45, .85, .30), (.05, -.20, .98)), (10.8, (-.025, -.440, 1.420), (-.56, .10, .82), (.10, -.98, .15)), (12, (.035, -.540, 1.270), (-.46, -.68, .58), (.40, -.66, -.64)),
            (13, (.095, -.560, 1.120), (-.18, -.95, .25), (.52, -.28, -.80)), (14.2, (.185, -.560, 1.000), (.20, -.95, -.20), (.70, .02, -.70)), (15.8, (.262, -.525, .915), (.56, -.72, -.40), (.66, .12, -.74)), (18.8, (.264, -.520, .908), (.57, -.71, -.41), (.66, .12, -.74)),
            (24, (.165, -.510, .950), (.02, -.99, -.05), (.20, -.10, -.97)), (30, (.070, -.430, .950), (-.70, -.60, .38), (-.05, -.70, -.70)), (37, None), (42, None))
    C.chaves("segue", (1, 1), (5, 0), (34, 0), (42, 1))
    C.chaves("pegaR", (1, None), (3, 595), (6, 490), (8, 430), (9.5, 425), (11, 340), (12.6, 262), (19, 255), (31, 600), (38, None), (42, None))
    C["soltaR"] = C.curva((1, 0), (9, 0), (10.6, 9), (12.6, 0), (20, 0), (23, 14), (29, 14), (32, 0), (42, 0))[:, None]
    return c.acao(C, entra=3, sai=5, sai_panos=6, entra_panos=3, r_alto=.064)


def atacar(c):
    """`work-loop`, o ofício. Sobe por cima do ombro direito e racha reto; a lâmina prende, ele alavanca o cabo e não solta; solta com o pé."""
    T = 50
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (0, .018, -.052)), (9, (-.026, .034, -.034)), (13.5, (-.042, .046, -.010)), (15, (-.040, .040, -.008)), (16, (-.024, .004, -.040)), (18, (.004, -.062, -.186)), (20, (.004, -.058, -.198)), (23, (0, -.018, -.146)),
             (25, (0, -.022, -.145)), (27.5, (.02, .000, -.120)), (30, (.085, -.012, -.092)), (33, (.112, -.070, -.076)), (36, (.112, -.100, -.075)), (39, (.080, .000, -.062)), (43, (.020, .032, -.048)), (47, None), (50, None))
    C.chaves("quadril_r", (1, None), (4, (3, 0, -3)), (10, (-2, 0, -13)), (13.5, (-5, 0, -20)), (15, (-5, 0, -20)), (16, (0, 0, -11)), (18, (14, 0, 5)), (20, (15, 0, 5)), (23, (4, 0, 0)), (25, (7, 0, 1)), (27.5, (2, 0, 0)), (33, (-5, -3, 6)), (36, (-9, -3, 9)), (39, (3, 0, 0)), (44, (2, 0, -2)), (48, None), (50, None))
    C.chaves("sp0", (1, None), (4, (5, 0, -2)), (13.5, (-4, 0, -8)), (15, (-5, 0, -8)), (18, (11, 0, 2)), (20, (10, 0, 2)), (23, (7, 0, 2)), (25, (9, 0, 2)), (27.5, (7, 0, 0)), (34, (6, 0, -5)), (36, (6, 0, -5)), (40, (5, 0, 0)), (47, None), (50, None))
    C.chaves("sp1", (1, None), (4, (5, 0, -2)), (13.5, (-6, 0, -10)), (15.2, (-7, 0, -10)), (18, (10.5, 0, 2)), (20, (11, 0, 3)), (23, (8, 0, 4)), (25, (11, 0, 4)), (27.5, (9, 0, 0)), (34, (6, 0, -9)), (36, (6, 0, -9)), (40, (5, 0, 0)), (47, None), (50, None))
    C.chaves("sp2", (1, None), (4, (4, 0, -2)), (13.5, (-7, 0, -11)), (15.4, (-8, 0, -11)), (18, (11, 0, 2)), (20.5, (11, 0, 3)), (23, (9, 0, 6)), (25, (12, 0, 5)), (27.5, (10, 0, 0)), (34, (6, 0, -10)), (36, (6, 0, -10)), (41, (5, 0, 0)), (47, None), (50, None))
    C.chaves("pesc", (1, None), (4, (6, 0, 2)), (13.5, (8, 0, 19)), (16, (4, 0, 14)), (18.5, (-5, 0, -4)), (21, (0, 0, -4)), (24, (-3, 0, 0)), (28, (-3, 0, 0)), (35, (4, 0, 8)), (41, (4, 0, 0)), (48, None), (50, None))
    C.chaves("cabeca", (1, None), (4, (-4, 0, 1)), (13.5, (6, 0, 20)), (16, (-2, 0, 12)), (18.5, (-15, 0, -4)), (21.5, (-6, 0, -4)), (24, (-12, 0, 0)), (28, (-10, 0, 0)), (35, (0, 0, 8)), (42, (-4, 0, 0)), (48, None), (50, None))
    C.chaves("ombL", (1, None), (14, (0, -9, -16)), (16, (0, -10, -20)), (18, (0, 2, -17)), (22, (0, -5, -12)), (28, (0, -7, -10)), (32, (0, -8, -8)), (38, (0, -6, -8)), (43, (0, 5, -10)), (48, None), (50, None))
    C.chaves("ombR", (1, None), (13.5, (0, 14, -8)), (15, (0, 14, -8)), (16, (0, 12, 10)), (18, (0, -4, 22)), (22, (0, 4, 20)), (28, (0, 4, 24)), (32, (0, 2, 28)), (38, (0, 2, 28)), (43, (0, -5, 8)), (48, None), (50, None))
    x, y = PARADO["peR"]
    C.chaves("girR", (1, None), (50, None))
    # o pé direito: sola na coisa rachada, ao lado do cabo, logo abaixo da cabeça do machado
    C["pernaR"] = C.curva((1, 0), (28, 0), (31, 1), (38, 1), (42, 0), (50, 0))[:, None]
    C.chaves("torR", (1, (x, y, .075)), (28, (x, y, .075)), (31, (-.25, -.28, .24)), (33, (-.215, -.62, .30)), (36, (-.205, -.745, .275)), (37, (-.21, -.69, .28)), (40, (-.25, -.16, .16)), (42, (x, y + .01, .080)), (50, (x, y, .075)))
    C.chaves("rpeR", (1, (0, 0, -20)), (28, (12, 0, -20)), (31, (-18, 0, -14)), (33, (-46, 0, -8)), (36, (-52, 0, -8)), (40, (-12, 0, -16)), (42, (0, 0, -20)), (50, (0, 0, -20)))
    C.chaves("jdR", (1, (-.34, -.94, 0)), (28, (-.34, -.94, 0)), (32, (-.62, -.80, .30)), (37, (-.62, -.75, .30)), (39.5, (-.55, -.85, .1)), (42, (-.34, -.94, 0)), (50, (-.34, -.94, 0)))
    C.chaves("incR", (1, 0), (26, 0), (28, -14), (30, -26), (39, 0), (40, 6), (43, 0), (50, 0))
    C.chaves("altR", (1, 0), (28, 0), (30, .05), (39, .05), (42, 0), (50, 0))
    C.chaves("incL", (1, 0), (9, 0), (13.5, -13), (15, -13), (17, 0), (50, 0))              # sobe na ponta do pé antes de cair
    # machado
    golpe = quadro_arma((-.10, -.925, -.36), (0, -.39, -.92))
    machado(C, 110, (1, None), (4, (.045, -.425, .910), (-.90, -.02, .44), (-.09, -.94, -.3)), (8.5, (.010, -.400, 1.17), (-.76, .34, .55), (-.30, -.86, .30)), (13, (-.055, -.320, 1.478), (-.46, .82, .36), (.05, -.30, .95)),
            (15, (-.055, -.325, 1.505), (-.45, .85, .28), (.05, -.20, .98)), (16, (-.022, -.415, 1.490), (-.30, .28, .91), (-.06, -.95, .28)), (17, (.010, -.520, 1.190), (-.17, -.82, .55), (-.03, -.55, -.83)), (18, (.045, -.475, .740), (-.10, -.925, -.36), (0, -.39, -.92)),
            (36.5, (.045, -.475, .740), (-.10, -.925, -.36), (0, -.39, -.92)), (39, (.03, -.510, .965), (-.16, -.96, -.02), (0, -.02, -.99)), (42, (.04, -.455, 1.0), (-.50, -.78, .36), (-.05, -.50, -.86)), (46, (.045, -.415, .950), (-.86, -.24, .42), (-.09, -.90, -.4)), (50, None))
    # presa: a lâmina não sai do lugar; o cabo sobe e desce em volta dela
    fio = np.array(PR.ponto(797, 118)) / 1000
    B = golpe @ (fio - pega(110)[0]) + np.array([.045, -.475, .740])
    q = np.arange(1, T + 1)
    sobe = C.curva((1, 0), (18, 0), (20, 2.5), (23, -9), (25, -2), (27.5, -12), (29.5, -11), (33, -15), (36, -14.5), (37.5, -16), (50, -16))
    R = A.eixo_ang(golpe[:, 0], -sobe) @ golpe
    w = np.where(q <= 18, 0, 1 - A.suave(36, 39, q))[:, None]
    Ra = A.de_quat(C["arma_q"])
    P0 = C["arma_p"] * (1 - w) + (B - A.vez(R, np.broadcast_to(fio, (T, 3)))) * w
    C["arma_q"], C["arma_p"] = quat(A.slerp(Ra, R, w[:, 0])), P0
    C.chaves("segue", (1, 1), (8, 0), (43, 0), (50, 1))
    C.chaves("pegaR", (1, None), (4, 600), (8.5, 535), (12, 450), (15, 430), (16, 350), (17, 265), (18, 228), (22, 222), (30, 225), (37, 235), (39, 270), (45, 600), (47, None), (50, None))
    C.chaves("pegaL", (1, None), (21, None), (27, 176), (38, 176), (43, None), (50, None))
    C["soltaR"] = C.curva((1, 0), (14, 0), (16, 9), (18, 0), (37, 0), (41, 16), (46, 0), (50, 0))[:, None]
    return c.acao(C, entra=4, sai=7, sai_panos=8, r_alto=.064)


def apanhar(c):
    """Não recua: o ombro direito gira para trás, o ar sai, um pé vai meio passo atrás; ele olha a mão no cabo."""
    T = 16
    C = Canais(T, c.f.parado)
    x, y = PARADO["peR"]
    C.chaves("quadril", (1, None), (3, (-.010, .038, -.045)), (6, (-.022, .052, -.062)), (9, (-.018, .042, -.052)), (14, None), (16, None))
    C.chaves("quadril_r", (1, None), (3, (-2, -2, -7)), (6, (2, -1, -8)), (9, (2, 0, -5)), (14, None), (16, None))
    C.chaves("sp0", (1, None), (3, (0, -1, -4)), (6, (5, 0, -5)), (9, (5, 0, -3)), (14, None), (16, None))
    C.chaves("sp1", (1, None), (3, (-1, -2, -6)), (6, (7, 0, -6)), (10, (6, 0, -3)), (14.5, None), (16, None))
    C.chaves("sp2", (1, None), (3, (-1, -2, -7)), (6.5, (8, 0, -6)), (10, (6, 0, -3)), (15, None), (16, None))
    C.chaves("ombR", (1, None), (3, (0, 6, -10)), (6, (0, 0, -6)), (11, (0, -5, 0)), (16, None))
    C.chaves("ombL", (1, None), (3, (0, 3, -14)), (7, (0, 4, -14)), (13, None), (16, None))
    C.chaves("pesc", (1, None), (3, (10, 2, 6)), (7, (10, 0, -6)), (10, (9, 0, -7)), (15, None), (16, None))
    C.chaves("cabeca", (1, None), (3, (6, 3, 5)), (7, (9, -2, -16)), (10, (7, -2, -16)), (15, None), (16, None))
    C.chaves("peR", (1, None), (2, None), (5.5, (x - .012, y + .135)), (9.5, (x - .012, y + .135)), (13.5, None), (16, None))
    C.chaves("altR", (1, 0), (2, 0), (3.7, .035), (5.5, 0), (9.5, 0), (11.5, .030), (13.5, 0), (16, 0))
    C.chaves("incR", (1, 0), (2, 0), (3.6, -14), (6, -10), (9, -12), (11, -10), (13, 4), (14, 0), (16, 0))
    return c.acao(C, entra=2, sai=4, sai_panos=5, entra_panos=2)


def alertar(c):
    """Prende o ar, abre os pés, bate o cabo duas vezes na palma e olha para a esquerda: o vizinho está lá?"""
    T = 60
    C = Canais(T, c.f.parado)
    # levanta a cabeça e para
    C.chaves("quadril", (1, None), (4, (0, .012, -.018)), (10, (0, .012, -.018)), (15, (.022, .010, -.046)), (18, (0, .010, -.044)), (30, (0, .010, -.040)), (36, (.012, .012, -.036)), (45, (.012, .012, -.036)), (52, (.020, .012, -.040)), (58, None), (60, None))
    C.chaves("quadril_r", (1, None), (10, None), (18, (1, 0, 0)), (29, (1, 0, 0)), (36, (0, 0, 10)), (45, (0, 0, 10)), (54, None), (60, None))
    C.chaves("sp1", (1, None), (4, (-1, 0, 0)), (10, (-1.5, 0, 0)), (15, (3, 0, 0)), (30, (3, 0, 0)), (37, (1, 0, 10)), (45, (1, 0, 10)), (55, None), (60, None))
    C.chaves("sp2", (1, None), (4, (-1, 0, 0)), (10, (-1.5, 0, 0)), (15, (3, 0, 0)), (30, (3, 0, 0)), (37, (1, 0, 10)), (45, (1, 0, 10)), (55, None), (60, None))
    C.chaves("ombL", (1, None), (4, (0, 2, -10)), (10, (0, 2, -10)), (15, None), (60, None))
    C.chaves("ombR", (1, None), (4, (0, -2, 0)), (10, (0, -2, 0)), (15, None), (60, None))
    C.chaves("pesc", (1, None), (4, (0, 0, 0)), (10, (0, 0, 0)), (18, (5, 0, 0)), (28, (4, 0, 0)), (33, (2, 0, 20)), (45, (2, 0, 20)), (53, None), (60, None))
    C.chaves("cabeca", (1, None), (4, (-6, 0, 0)), (10, (-6, 0, 0)), (18, (-2, 0, 0)), (28, (-3, 0, 0)), (32.5, (-3, 0, 32)), (36, (-3, 2, 34)), (44, (-3, 2, 34)), (50, (-3, 0, 6)), (56, None), (60, None))
    # abre os pés, um de cada vez, e volta
    xl, xr, y = .262, -.262, .015
    C.chaves("peL", (1, None), (10, None), (14, (xl + .040, y - .02)), (49, (xl + .040, y - .02)), (54, None), (60, None))
    C.chaves("altL", (1, 0), (10, 0), (12, .022), (14, 0), (49, 0), (51.5, .022), (54, 0), (60, 0))
    C.chaves("peR", (1, None), (14, None), (18, (xr - .040, y)), (45, (xr - .040, y)), (50, None), (60, None))
    C.chaves("altR", (1, 0), (14, 0), (16, .022), (18, 0), (45, 0), (47.5, .022), (50, 0), (60, 0))
    # a esquerda abre a palma debaixo do cabo; a direita bate duas vezes
    pp, z = C.padrao["arma_p"], np.array([-.915, -.045, .400])
    f0 = -A.de_quat(C.padrao["arma_q"])[:, 1]
    pe = A.de_quat(C.padrao["arma_q"]) @ pega(110)[0] + pp
    alto = lambda dz: (pe + np.array([-.005, .0, dz]), z + np.array([0, 0, -dz * .9]), f0)  # noqa: E731
    machado(C, 110, (1, None), (17, None), (20, *alto(.105)), (22, *alto(.012)), (23, *alto(.016)), (26, *alto(.100)), (28, *alto(.012)), (30, *alto(.012)), (34, None), (60, None))
    C["livreL"] = C.curva((1, 0), (17, 0), (19, 1), (30, 1), (34, 0), (60, 0))[:, None]
    C["soltaL"] = C.curva((1, 0), (15, 0), (18, 38), (22, 24), (25, 34), (28, 22), (30, 20), (34, 0), (60, 0))[:, None]
    baixa = C.curva((1, 0), (17, 0), (20, -.018), (22, -.012), (23, -.020), (26, -.018), (28, -.012), (30, -.010), (34, 0), (60, 0))
    C["maoL"] = C["maoL"] + np.c_[np.zeros((T, 2)), baixa]
    return c.acao(C, entra=6, sai=8, sai_panos=6)


def morrer(c):
    """Crava o machado de pé e se apoia; os joelhos cedem, escorrega pelo cabo até sentar e tomba para a direita. O machado cai por último."""
    T = 70
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (3, (.005, .020, -.050)), (8, (0, -.045, -.140)), (15, (0, -.060, -.160)), (17, (0, -.075, -.190)), (20, (0, -.150, -.310)), (23, (.003, -.245, -.445)), (25, (.006, -.270, -.480)), (28, (.010, -.282, -.483)), (31, (.012, -.266, -.490)), (34, (-.030, -.195, -.545)), (37, (-.100, -.125, -.650)), (40, (-.150, -.095, -.715)), (44, (-.165, -.092, -.735)), (47, (-.185, -.098, -.755)), (52, (-.215, -.105, -.790)), (56, (-.22, -.10, -.790)), (70, (-.22, -.10, -.790)))
    C.chaves("quadril_r", (1, None), (3, (5, 0, 0)), (9, (9, 0, 0)), (15, (12, 0, 0)), (19, (13, -1, 0)), (26, (4, -2, 0)), (31, (2, -4, 2)), (37, (-19, -10, 6)), (41, (-24, -14, 7)), (46, (-20, -38, 9)), (51.5, (-8, -80, 10)), (53, (-7, -82, 10)), (55, (-7, -80, 10)), (58, (-7, -83, 10)), (70, (-7, -84, 10)))
    for k, a in (("sp0", 1.0), ("sp1", 1.15), ("sp2", 1.0)):
        C.chaves(k, (1, None), (3, (6 * a, 0, 0)), (8, (11 * a, 0, 0)), (15, (11 * a, 0, 0)), (20, (10 * a, 0, 0)), (27, (13 * a, 0, 0)), (30, (10 * a, -1, 0)), (37, (18 * a, -1, 0)), (41, (19.5 * a, -3, 0)), (47, (15 * a, -8, 0)), (52, (10.5 * a, 0, -1)), (56, (10 * a, 2, -1)), (70, (10.5 * a, 2, -1)))
    C.chaves("pesc", (1, None), (3, (10, 0, 0)), (9, (6, 0, 0)), (15, (9, 0, 0)), (27, (14, 0, 0)), (31, (8, 0, 0)), (37, (16, 0, 0)), (41, (16, -2, 0)), (47, (10, 6, 0)), (53, (6, -10, 0)), (56, (6, -13, 0)), (70, (7, -13, 0)))
    C.chaves("cabeca", (1, None), (3, (10, 0, 0)), (9, (-6, 0, 0)), (15, (0, 0, 0)), (21, (-4, 0, 0)), (28, (14, 0, 0)), (32, (6, 0, 0)), (38, (14, 0, 0)), (41, (14, 0, 0)), (48, (8, 10, 0)), (54, (4, -10, 0)), (57, (4, -14, 2)), (70, (5, -14, 2)))
    C.chaves("ombL", (1, None), (9, (0, -4, -14)), (20, (0, -8, -16)), (37, (0, -10, -14)), (47, (0, -6, -14)), (56, (0, 4, -16)), (70, (0, 5, -16)))
    C.chaves("ombR", (1, None), (9, (0, 4, 14)), (20, (0, 8, 16)), (37, (0, 10, 14)), (47, (0, 6, 10)), (55, (0, 2, 22)), (70, (0, 2, 22)))
    # pernas
    x, y = PARADO["peR"]
    w = C.curva((1, 0), (17, 0), (22, 1), (70, 1))[:, None]
    C["pernaL"] = C["pernaR"] = w
    C.chaves("torR", (1, (x, y, .080)), (17, (x, y, .080)), (22, (-.255, .020, .125)), (26, (-.24, .045, .150)), (31, (-.20, .035, .135)), (38, (.05, -.225, .085)), (41, (.130, -.250, .080)), (45, (.135, -.250, .078)), (49, (.24, -.215, .078)), (55, (.345, -.175, .072)), (70, (.35, -.172, .070)))
    C.chaves("torL", (1, (-x, y, .080)), (17, (-x, y, .080)), (22, (.255, .020, .125)), (26, (.25, .045, .150)), (31, (.28, .035, .135)), (37, (.40, -.130, .090)), (44, (.40, -.130, .090)), (49, (.405, -.16, .105)), (55, (.415, -.180, .125)), (58, (.42, -.180, .115)), (70, (.42, -.180, .113)))
    C.chaves("rpeR", (1, (0, 0, -20)), (17, (0, 0, -20)), (22, (30, 0, -14)), (26, (52, 0, -8)), (31, (48, -8, 0)), (37, (38, -62, 20)), (41, (38, -64, 20)), (52, (32, -82, 14)), (70, (32, -84, 14)))
    C.chaves("rpeL", (1, (0, 0, 20)), (17, (0, 0, 20)), (22, (30, 0, 14)), (26, (52, 0, 8)), (31, (48, -6, 10)), (37, (36, -48, 16)), (41, (36, -50, 16)), (52, (30, -72, 12)), (70, (30, -74, 12)))
    C.chaves("jdR", (1, (-.34, -.94, 0)), (17, (-.34, -.94, 0)), (26, (-.22, -.9, -.35)), (37, (-.25, -.95, -.1)), (53, (-.1, -1, 0)), (70, (-.1, -1, 0)))
    C.chaves("jdL", (1, (.34, -.94, 0)), (17, (.34, -.94, 0)), (26, (.22, -.9, -.35)), (37, (.05, -1, .15)), (53, (0, -1, .1)), (70, (0, -1, .1)))
    # machado: a cabeça desce e crava; o cabo fica de pé, segura o peso e, solto, cai para o lado da mão que o largou
    cab, em_pe = (.02, -.745, .06), (-.02, -.32, -.947)
    machado(C, 797, (1, None), (3, (-.62, -.56, 1.08), (-.85, -.08, .12), (-.1, -.9, -.45)), (6, (-.33, -.76, .50), (-.44, -.14, -.80), (-.2, -.88, -.45)), (9, cab, em_pe, (0, -.98, .2)), (20, cab, (-.02, -.26, -.965), (0, -.965, .26)), (23, cab, (-.01, -.08, -.997), (0, -.997, .08)), (28, cab, (0, -.03, -1), (0, -1, .03)), (32, cab, (0, -.03, -1), (0, -1, .03)), (38, cab, (.02, -.13, -.99), (0, -.99, .13)),
            (43, (.02, -.735, .06), (.10, -.09, -.985), (0, -.99, .09)), (48, (.02, -.715, .06), (.30, -.08, -.95), (0, -.99, .05)), (53, (.02, -.68, .06), (.66, -.05, -.75), (0, -1, .03)), (57, (.02, -.655, .06), (.999, -.02, .018), (0, -1, 0)), (59, (.02, -.655, .06), (.995, -.02, -.06), (0, -1, 0)), (61, (.02, -.655, .06), (.999, -.02, .018), (0, -1, 0)), (70, (.02, -.655, .06), (.999, -.02, .018), (0, -1, 0)))
    c.arma_no_chao(C, 9, "machado")
    C.chaves("segue", (1, 1), (7, 0), (70, 0))
    C.chaves("pegaR", (1, None), (4, 520), (7, 265), (9, 218), (16, 205), (20, 222), (27, 335), (31, 335), (37, 440), (41, 450), (70, 450))
    C.chaves("pegaL", (1, None), (4, 110), (9, 112), (16, 105), (20, 118), (27, 230), (31, 232), (37, 330), (41, 340), (47, 330), (70, 330))
    C["viraL"] = C.curva((1, 0), (3, 0), (8, 1), (70, 1))[:, None]                       # larga o pé do cabo e o pega de novo por cima, polegar para cima
    C["viraR"] = C.curva((1, 0), (6.5, 0), (11.5, 1), (70, 1))[:, None]
    C["livreR"], C["livreL"] = C.curva((1, 0), (41, 0), (47, 1), (70, 1))[:, None], C.curva((1, 0), (48, 0), (53, 1), (70, 1))[:, None]
    C["soltaR"] = C.curva((1, 0), (5, 0), (7, 14), (9, 42), (11, 28), (13, 0), (40, 0), (43, 30), (50, 40), (70, 44))[:, None]
    C["soltaL"] = C.curva((1, 0), (2.5, 0), (5, 46), (7, 40), (9, 0), (45, 6), (50, 50), (57, 62), (70, 66))[:, None]
    C.chaves("maoR", (1, (-.40, -.46, .30)), (43, (-.38, -.60, .34)), (46, (-.50, -.66, .20)), (49, (-.63, -.61, .080)), (53, (-.73, -.52, .032)), (70, (-.735, -.50, .030)))
    C.chaves("dedR", (1, (.1, -1, -.1)), (43, (.1, -1, -.1)), (48, (-.45, -.9, 0)), (53, (-.85, -.5, .02)), (70, (-.87, -.48, .03)))
    C.chaves("palR", (1, (1, .1, 0)), (43, (1, .3, .1)), (48, (.75, -.3, .55)), (53, (.15, -.2, 1)), (70, (.1, -.1, 1)))
    C.chaves("maoL", (1, (-.15, -.55, .45)), (47, (-.18, -.57, .42)), (50, (-.27, -.585, .29)), (53, (-.36, -.51, .16)), (57, (-.38, -.47, .040)), (59, (-.38, -.47, .046)), (61, (-.38, -.47, .036)), (70, (-.38, -.468, .034)))
    C.chaves("dedL", (1, (-.4, -.8, -.4)), (53, (-.5, -.8, -.2)), (58, (-.55, -.83, 0)), (70, (-.55, -.83, 0)))
    C.chaves("palL", (1, (0, -.2, -1)), (57, (0, 0, -1)), (70, (0, 0, -1)))
    c.assentar(C, CORPO, 12, colar=52)
    c.fixar_joelhos(C, {"R": (25, 31, (-.305, -.372, .092), (.10, 1), .218), "L": (25, 31, (.305, -.372, .092), (-.10, 1), .218)}, entra=5, sai=6)
    for k in "RL":
        c.leva_joelho(C, k, 32, 41, k == "R")
    return c.acao(C, entra=3, sai=-1, chao=.045, chao_pano=26, quieto=58, tetos=dict(sec_tunica_E=50, sec_tunica_D=50, sec_tunica_T=22, sec_tunica_F=62), lat=(-60, 90), largo="LR", solto=np.array([110., 14, 80]), saia=dict(mole=A.suave(32, 38, np.arange(T)), k=dict(toca=60000.),
        depois=(A.suave(29, 33, np.arange(T)) * (1 - A.suave(46, 50, np.arange(T))), dict(toca=200000., lim_d=.25, lim_e=(-1.5, .7), desl=40., escala=.03)),
        veste=8 * A.suave(33, 37, np.arange(T)) * (1 - .8 * A.suave(52, 60, np.arange(T)))))


def _solta(n, T):
    """1 nos quadros em que a mão está fora do cabo de propósito: a régua não cobra contato."""
    q = np.arange(1, T + 1)
    d = {"alert": {"Left": (q > 14) & (q < 34)}, "death": {"Left": ((q > 2) & (q < 9)) | (q > 46), "Right": ((q > 6) & (q < 13)) | (q > 40)}}.get(n, {})
    return {l: d.get(l, np.zeros(T)) * 1.0 for l in A.LADOS}


CORPO = ["cabeca", "cabelo", "barba", "velo", "tunica_tronco", "calca_E", "calca_D", "cinto"]
FICHA = A.Ficha(
    slug="estevao-gil", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=.0165, minimo=(24, 36, 18), pega=pega, prona=.56, parado=PARADO, vel=VEL,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": golpear, "hit": apanhar, "alert": alertar, "death": morrer, "work-loop": atacar},
    obst={"Head": ("cabeca", "cabelo", "barba"), "Spine2": ("velo", "mechas", "tunica_tronco"), "Spine1": ("velo", "mechas"), "Hips": ("velo", "mechas", "tunica_saia")}, obst_alto={"Spine2": ("velo",), "Spine1": ("velo",)}, r_alto=.062, r_ante=.050, r_mao=.052,
    op={"Right": dict(torce=60, dobra=34, lat=(12, 66)), "Left": dict(torce=48, dobra=36, lat=(4, 60))},
    grupos=lambda: [
        A.Grupo([A.Painel("sec_tunica_F", (0, -1), 60), A.Painel("sec_tunica_T", (0, 1), 45), A.Painel("sec_tunica_E", (1, 0), 78, lado=4, coxa="Left", copia=1.2), A.Painel("sec_tunica_D", (-1, 0), 78, lado=4, coxa="Right", copia=1.2)], ["tunica_saia"], ["calca_E", "calca_D"], .003),
        A.Grupo([A.Painel("sec_cunha", (-.64, -.77), 40, w=7.2, z=.10, lado=22, prumo=1.0)], ["cunha"], ["velo", "tunica_saia", "calca_E", "calca_D"], .002, alav=.05, minimo_w=.5)],
    brisa=lambda T: np.c_[onda(T, (1, .5, .1), (3, .3, .4)), onda(T, (1, .4, 0), (2, .3, .2)), np.zeros(T)],
    sem_mao=lambda n, T: _solta(n, T),
    poses_rig=[("idle-loop", 1), ("walk-loop", 6), ("run-loop", 5), ("attack", 9), ("attack", 13), ("attack", 16), ("work-loop", 18), ("death", 70)],
    quadro={"attack": (2.9, (-.02, -.40, 1.05)), "work-loop": (2.7, (-.02, -.45, .92)), "death": (2.3, (-.1, -.2, .75))},
    saia=dict(cima=[f"sec_tunica_{k}" for k in "FTED"], baixo=[], pano=["tunica_saia"], pernas=["calca_E", "calca_D"], coxa=.05, joelho=.04, quadril=.08, folga=.018),
    medir=dict(apoios=dict(pe_D=(["bota_D"], ["RightFoot", "RightToeBase"], 1, 17), pe_E=(["bota_E"], ["LeftFoot", "LeftToeBase"], 1, 17), joelho_D=(["calca_D"], ["RightLeg"], 25, 31), quadril_D=(["calca_D"], ["RightUpLeg"], 40, 43), joelho_E=(["calca_E"], ["LeftLeg"], 25, 31)),
               arma=["machado"], pano=["tunica_saia", "tunica_avesso", "velo", "mechas", "cunha"], mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["bota_E"], "Right": ["bota_D"]},
               corpo_todo=["cabeca", "cabelo", "barba", "mao_E", "mao_D", "manga_E", "manga_D", "rolo_E", "rolo_D", "tunica_tronco", "tunica_saia", "calca_E", "calca_D", "bota_E", "bota_D", "velo", "mechas", "cunha", "cinto"],
               pares={"braco_velo": (["mao_E", "mao_D"], ["velo"]), "cunha_velo": (["cunha"], ["velo"])}, cobre={"perna_tunica": (["calca_E", "calca_D"], ["tunica_saia"], .90)}))

if __name__ == "__main__":
    A.principal(FICHA, sys.argv[1:])
