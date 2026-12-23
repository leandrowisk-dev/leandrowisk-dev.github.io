"""Animações da Constança (setor Animador): sete ações a 30 fps, iguais nas duas versões. Código comum em
../camponeses/comum/animacao.py.

    python3 personagens/constanca-gil/animacao.py base TRAB                    # malha do modelo.py, sem exportar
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
from comum.animacao import Canais, onda, passada, quat  # noqa: E402


def pega(s):
    """Ponto do eixo do cabo a s mm do fim, no referencial da foice (m). A palma do parado está em 62."""
    s = np.atleast_1d(s).astype(float)
    return np.c_[np.zeros((len(s), 2)), (s - 62) / 1000]


def dedos(d, polegar=(0, 0, 0)):
    """Postura solta da mão: três dobras por dedo e o polegar."""
    return [x for n in A.Corpo.NOMES for x in d[n]] + list(polegar)


ABERTA, AGARRA = dedos(PZ.ABERTA), dedos(PZ.AGARRA, (6, -8, 14))
MEIA = [a * .45 + b * .55 for a, b in zip(ABERTA, AGARRA)]
ESTICADA = dedos({"Index": (-16, 2, 2), "Middle": (-14, 3, 0), "Ring": (-13, 4, 0), "Pinky": (-14, 5, 0)})
PARADO = dict(quadril=(0, .035, -.034), sp0=(5, 0, 0), sp1=(5, 0, 0), sp2=(4, 0, 0), pesc=(6, 0, 0), cabeca=(-12, 0, 0), ombL=(0, 5, -10), ombR=(0, -5, 3),
              peL=(.170, -.115), peR=(-.170, .105), girL=12, girR=24, pegaL=62, pegaR=62, livreL=1, mao_pesoL=1, mao_deL=ABERTA)
VEL = {"walk-loop": .90, "run-loop": 2.45}


def foice(C, *ks):
    """Poses-chave da foice: (quadro, palma, palma -> curva, palma -> ponta), em mm no mundo. None = parado."""
    pq, pp = C.padrao["arma_q"], C.padrao["arma_p"]
    qs, ps, ant = [], [], pq
    for k in ks:
        if k[1] is None:
            q, p = pq, pp
        else:
            pa = np.array(k[1], float)
            M = np.array(PR.matriz_na_pose(pa, pa + k[2], pa + k[3]))
            q, p = quat(M[None, :3, :3])[0], M[:3, 3]
        q = -q if q @ ant < 0 else q
        ant = q
        qs.append((k[0], q))
        ps.append((k[0], p))
    C.chaves("arma_q", *qs)
    C.chaves("arma_p", *ps)


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """Balança quase nada, em quatro tempos de cantiga; a esquerda abre e fecha; a cabeça vai de um lado ao outro."""
    T = 101
    C = Canais(T, c.f.parado)
    z, ar = np.zeros(T), onda(T, (2, 1, -.22))
    C.soma("quadril", np.c_[onda(T, (4, .004, 0)), onda(T, (2, .002, .2)), -.002 - .002 * onda(T, (4, 1, .12))])
    C.soma("quadril_r", np.c_[-.3 * ar, onda(T, (4, -.5, .02)), onda(T, (2, .7, .1))])
    C.soma("sp0", np.c_[-.4 * ar, onda(T, (4, .35, -.03)), onda(T, (2, -.4, .05))])
    C.soma("sp1", np.c_[-.8 * onda(T, (2, 1, -.25)), onda(T, (4, .35, -.06)), z])
    C.soma("sp2", np.c_[-.5 * onda(T, (2, 1, -.28)), onda(T, (4, .25, -.09)), z])
    C.soma("ombL", np.c_[z, -.8 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, .8 * onda(T, (2, 1, -.30)), z])
    C.soma("pesc", np.c_[.6 * onda(T, (2, 1, -.32)), onda(T, (4, -.6, -.10)), z])
    olha = C.curva((1, 0), (8, 0), (17, 1), (38, 1), (52, -1), (76, -1), (88, 0), (101, 0))
    C.soma("cabeca", np.c_[.5 * onda(T, (2, 1, -.36)), onda(T, (4, -.5, -.14)), 11 * olha])
    f = C.curva((1, 0), (20, 0), (40, 1), (55, 1), (82, 0), (101, 0))[:, None]                  # a mão treina o molho
    C["mao_deL"] = np.array(ABERTA) * (1 - .55 * f) + np.array(AGARRA) * .55 * f
    C["maoL"] = C["maoL"] + np.c_[onda(T, (2, .004, .1)), onda(T, (2, .005, .3)), onda(T, (2, .005, -.2))]
    return C


def andar(c):
    """Passo curto e firme, quadril baixo e quase sem subir; a mão esquerda abre caminho; a foice vai atrás, ponta para baixo."""
    T = 31
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    passada(C, "R", 0, v, .62, -.015, -.085, .060, 13, -28, -34, fora=9, abre=.012)
    passada(C, "L", .5, v, .62, -.015, .085, .060, 13, -28, -34, fora=9, abre=.012)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.018 * k(1, .30), .002 * k(2, .1), -.062 - .010 * k(2, .13)]
    C["quadril_r"] = np.c_[4 + .9 * k(2, .16), 3.2 * k(1, .27), 7.5 * k(1, .02)]
    C["sp0"] = np.c_[5 + .7 * k(2, .20), -1.7 * k(1, .28), -3.5 * k(1, .05)]
    C["sp1"] = np.c_[5 + .8 * k(2, .24), -1.5 * k(1, .30), -4.0 * k(1, .08)]
    C["sp2"] = np.c_[4 + .8 * k(2, .28), -.8 * k(1, .32), -3.5 * k(1, .11)]
    C["pesc"] = np.c_[5 - .9 * k(2, .30), .8 * k(1, .34), 2.4 * k(1, .13)]
    C["cabeca"] = np.c_[-14 - 1.0 * k(2, .36), .9 * k(1, .38), 2.4 * k(1, .16)]
    C["ombL"] = np.c_[z, 4 + 1.2 * k(2, .30), -10 + 2.0 * k(1, .13)]
    C["ombR"] = np.c_[z, -4 - 1.2 * k(2, .30), 3 + 2.5 * k(1, .13)]
    C["maoL"] = np.c_[.115 + .012 * k(1, .2), -.455 + .022 * k(1, .10), .985 + .012 * k(2, .42)]
    ba = k(1, .06)[:, None]                                                      # o braço da foice balança ao contrário da perna direita
    pa = np.array([-.348, -.02, .775]) + ba * [.004, .095, .000] + np.c_[z, z, .016 * k(2, .06)]
    M = [np.array(PR.matriz_na_pose((0, 0, 0), a, b)) for a, b in (((-95, -330, -170), (80, -310, -215)), ((-85, -230, -290), (75, -200, -330)))]
    q0, q1 = quat(M[0][None, :3, :3])[0], quat(M[1][None, :3, :3])[0]
    w = (.5 + .5 * k(1, .10))[:, None]
    C["arma_q"] = quat(A.slerp(np.broadcast_to(M[0][:3, :3], (T, 3, 3)), np.broadcast_to(M[1][:3, :3], (T, 3, 3)), w[:, 0]))
    C["arma_p"] = pa
    return c.ciclo(C, vento=np.tile([0, 1.0, 0.], (T, 1)))


def correr(c):
    """Corre curto e depressa: a esquerda segura a saia de baixo para livrar o joelho; a foice vai colada à coxa, fio para trás."""
    T = 21
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    passada(C, "R", 0, v, .40, .000, -.080, .115, 6, -32, -54, fora=8, abre=.018)
    passada(C, "L", .5, v, .40, .000, .080, .115, 6, -32, -54, fora=8, abre=.018)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.013 * k(1, .20), .008 * k(2, .1), -.066 - .024 * k(2, .16)]
    C["quadril_r"] = np.c_[8 + 1.6 * k(2, .18), 2.6 * k(1, .18), 9 * k(1, .02)]
    C["sp0"] = np.c_[7 + 1.4 * k(2, .24), -1.5 * k(1, .20), -4.5 * k(1, .05)]
    C["sp1"] = np.c_[7 + 1.6 * k(2, .30), -1.3 * k(1, .23), -5.0 * k(1, .09)]
    C["sp2"] = np.c_[5 + 1.4 * k(2, .36), -.7 * k(1, .26), -4.0 * k(1, .13)]
    C["pesc"] = np.c_[-3 - 1.6 * k(2, .36), .9 * k(1, .3), 3 * k(1, .14)]
    C["cabeca"] = np.c_[-18 - 1.6 * k(2, .42), .9 * k(1, .34), 2.6 * k(1, .18)]
    C["ombL"] = np.c_[z, 4 + 1.8 * k(2, .36), -12 + 2 * k(1, .15)]
    C["ombR"] = np.c_[z, -4 - 1.8 * k(2, .36), 2 + 3 * k(1, .15)]
    pisos, tetos, vento = dict(sec_saia_F1=50, sec_saia_E1=16), dict(sec_saia_F1=80), np.tile([0, 4.0, 0.], (T, 1))
    pano = c.no_pano(C, (.165, -.195, .672), vento, c._com_tetos(tetos, pisos))
    c.do_mundo(C, "Left", pano + (.022, -.064, .024), (-.30, -.42, -.86), (-.35, .92, -.20))
    C["mao_deL"] = np.tile(np.array(AGARRA, float) + ([14, 12, 14] * 4 + [0, 0, 0]), (T, 1))
    pa = np.array([-.340, -.015, .772]) + k(1, .06)[:, None] * [.002, .070, 0] + np.c_[z, z, .018 * k(2, .06)]
    a = 9 * k(1, .10)
    M = np.array(PR.matriz_na_pose((0, 0, 0), (-50, -85, -350), (-28, 110, -300)))[:3, :3]
    C["arma_q"], C["arma_p"] = quat(A.eixo_ang((1, 0, 0), a) @ M), pa
    return c.ciclo(C, vento=vento, tetos=tetos, pisos=pisos, estica_livre=True)


def ceifar(c):
    """A esquerda vai baixa e agarra; a direita entra por fora e por trás e puxa a foice para si, rente; repara, solta e recua."""
    T = 36
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (3, (0, .042, -.050)), (6.5, (.012, -.095, -.088)), (9, (.012, -.110, -.095)), (12, (-.004, -.100, -.088)), (14, (0, -.020, -.078)), (15.5, (0, .016, -.070)), (18, (0, .012, -.066)), (23, (0, .012, -.062)), (30, (0, .030, -.046)), (34, None), (36, None))
    C.chaves("quadril_r", (1, None), (3, (1, 0, 5)), (6.5, (6, 0, -10)), (9, (7, 0, -10)), (12, (7, 0, 4)), (14, (3, 0, -6)), (15.5, (1, 0, -12)), (18, (1, 0, -9)), (23, (1, 0, -7)), (31, (0, 0, 0)), (34, None), (36, None))
    for n, g, w in (("sp0", 1.0, 0), ("sp1", 1.0, .6), ("sp2", .9, .8)):
        C.chaves(n, (1, None), (3.5, (4 * g, 0, 4 * w)), (7, (13 * g, 0, -9 * w)), (9.5, (13 * g, 0, -8 * w)), (12, (13 * g, 0, 12 * w)), (14 + .4 * w, (10 * g, 0, -2 * w)), (16 + .5 * w, (7 * g, 0, -10 * w)), (19, (8 * g, 0, -8 * w)), (23, (8 * g, 0, -7 * w)), (31, (5 * g, 0, 0)), (35, None), (36, None))
    C.chaves("pesc", (1, None), (4, (3, 0, 0)), (8, (-1, 0, 4)), (12, (0, 0, -4)), (15.5, (4, 0, 4)), (18.5, (9, -5, 10)), (23, (9, -5, 10)), (31, (6, 0, 0)), (35, None), (36, None))
    C.chaves("cabeca", (1, None), (4, (-10, 0, -3)), (8, (-18, 0, 6)), (12, (-18, 0, -4)), (15, (-10, 0, 6)), (18.5, (2, -13, 11)), (22, (3, -13, 12)), (24, (3, -13, 11)), (31, (-10, 0, 0)), (35, None), (36, None))
    C.chaves("ombL", (1, None), (6, (0, 0, -22)), (9, (0, 0, -22)), (14, (0, 2, -14)), (18, (0, 3, -10)), (30, (0, 5, -10)), (35, None), (36, None))
    C.chaves("ombR", (1, None), (6, (0, -4, -4)), (11, (0, -4, 22)), (12.5, (0, -4, 22)), (15.5, (0, -4, 2)), (20, (0, -4, 4)), (30, (0, -5, 3)), (35, None), (36, None))
    # um passo com o pé esquerdo, o calcanhar direito sobe com o puxão; no fim o pé volta meio passo
    C.chaves("peL", (1, None), (2, None), (6, (.166, -.262)), (26, (.166, -.262)), (32, None), (36, None))
    C.chaves("altL", (1, 0), (2, 0), (4, .040), (6, 0), (26, 0), (29, .030), (32, 0), (36, 0))
    C.chaves("incL", (1, 0), (2, 0), (3, -14), (5.6, 10), (7.5, 0), (25, 0), (27, 9), (30.5, -9), (33, 0), (36, 0))
    C.chaves("incR", (1, 0), (3, 0), (7, -15), (12, -17), (14.5, -5), (17, 0), (36, 0))
    # esquerda (mundo)
    C["segue"] = C.curva((1, 1), (4, 0), (T, 0))[:, None]
    dm, pm = c.f.parado["dedL"], c.f.parado["palL"]
    C.chaves("maoL", (1, None), (3, (.150, -.360, .900)), (6.5, (.055, -.700, .900)), (9, (.045, -.700, .895)), (12, (.045, -.665, .895)), (14, (.055, -.560, .900)), (16, (.075, -.470, .965)), (19, (.085, -.440, 1.035)), (23, (.085, -.438, 1.040)), (26, (.095, -.450, 1.000)), (33, None), (36, None))
    C.chaves("dedL", (1, None), (4, (-.25, -.95, -.20)), (7, (-.30, -.95, -.10)), (14, (-.30, -.95, -.05)), (19, (-.35, -.88, .22)), (23, (-.35, -.88, .22)), (33, None), (36, None))
    C.chaves("palL", (1, None), (4, (-.93, .20, .25)), (7, (-.95, .28, .05)), (14, (-.95, .28, .05)), (19, (-.80, .30, .45)), (23, (-.80, .30, .45)), (33, None), (36, None))
    g = C.curva((1, 0), (5, 0), (6.5, -.35), (9, 1.12), (10.5, 1), (23.5, 1), (27, -.25), (32, 0), (36, 0))[:, None]
    C["mao_deL"] = np.array(ABERTA) * (1 - g) + np.array(AGARRA) * g
    # direita: sai para o lado, passa por trás do molho e volta rente
    foice(C, (1, None), (4, (-355, -90, 850), (-150, -330, -20), (30, -335, 0)), (7, (-425, -190, 905), (-190, -310, 45), (10, -345, 60)), (9.5, (-400, -430, 890), (-150, -335, 10), (55, -335, 20)), (12, (-240, -655, 875), (-45, -370, -30), (180, -285, -10)),
          (13, (-208, -580, 852), (-30, -373, -35), (195, -270, -15)), (14, (-190, -470, 830), (-20, -375, -40), (205, -265, -20)), (15, (-228, -335, 815), (-30, -372, -50), (195, -265, -35)), (16.5, (-300, -235, 800), (-60, -362, -70), (155, -280, -60)), (19, (-325, -205, 800), (-85, -350, -85), (115, -290, -75)), (23, (-325, -200, 800), (-85, -350, -85), (115, -290, -75)), (32, None), (36, None))
    return c.acao(C, entra=3, sai=6, sai_panos=7, entra_panos=3)


def apanhar(c):
    """O antebraço e os dedais sobem ao rosto, o corpo gira de lado; a saia dá a volta três quadros depois."""
    T = 15
    C = Canais(T, c.f.parado)
    x, y = PARADO["peR"]
    C.chaves("quadril", (1, None), (3, (-.012, .062, -.050)), (6, (-.020, .078, -.070)), (8, (-.018, .070, -.062)), (13.5, None), (15, None))
    C.chaves("quadril_r", (1, None), (3, (-3, -1, -12)), (6, (1, -2, -17)), (8, (1, -1, -14)), (13.5, None), (15, None))
    C.chaves("sp0", (1, None), (3, (2, -1, -4)), (6, (6, -1, -6)), (8.5, (6, 0, -5)), (14, None), (15, None))
    C.chaves("sp1", (1, None), (3, (1, -2, -6)), (6, (7, -2, -8)), (8.5, (7, 0, -6)), (14, None), (15, None))
    C.chaves("sp2", (1, None), (3, (0, -2, -6)), (6.3, (7, -2, -8)), (9, (6, 0, -6)), (14.5, None), (15, None))
    C.chaves("pesc", (1, None), (3, (10, 0, -2)), (6, (11, 0, 6)), (9, (9, 0, 8)), (14.5, None), (15, None))
    C.chaves("cabeca", (1, None), (3, (-2, 0, -6)), (6, (4, -3, 6)), (9, (-6, 0, 12)), (14.5, None), (15, None))
    C.chaves("ombL", (1, None), (3.5, (0, -8, -20)), (8, (0, -6, -18)), (14, None), (15, None))
    C.chaves("peR", (1, None), (2, None), (5.5, (x - .020, y + .085)), (8.5, (x - .020, y + .085)), (12.5, None), (15, None))
    C.chaves("altR", (1, 0), (2, 0), (3.7, .030), (5.5, 0), (8.5, 0), (10.5, .026), (12.5, 0), (15, 0))
    C.chaves("incR", (1, 0), (2, 0), (3.6, -14), (6, -8), (8, -9), (10, -10), (12, 4), (13, 0), (15, 0))
    C["segue"] = C.curva((1, 1), (4, 0), (T, 0))[:, None]
    C.chaves("maoL", (1, None), (3.5, (-.055, -.285, 1.375)), (5, (-.070, -.255, 1.385)), (8, (-.060, -.265, 1.365)), (14, None), (15, None))
    C.chaves("dedL", (1, None), (3.5, (-.80, -.10, .58)), (8, (-.80, -.08, .56)), (14, None), (15, None))
    C.chaves("palL", (1, None), (3.5, (-.05, .97, .20)), (8, (-.05, .97, .20)), (14, None), (15, None))
    g = C.curva((1, 0), (3, .5), (8, .55), (14, 0), (15, 0))[:, None]
    C["mao_deL"] = np.array(ABERTA) * (1 - g) + np.array(AGARRA) * g
    foice(C, (1, None), (4, (-370, -20, 815), (-150, -325, -70), (35, -320, -45)), (8, (-370, -15, 800), (-150, -320, -85), (35, -315, -60)), (14, None), (15, None))
    return c.acao(C, entra=2, sai=4, sai_panos=4, entra_panos=2)


def escutar(c):
    """Para e escuta: a cabeça inclina, a palma pede silêncio, o cabo bate quatro vezes na coxa e ela espera a resposta."""
    T = 75
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (6, (0, .030, -.024)), (12, (0, .030, -.024)), (20, (-.012, .030, -.034)), (58, (-.012, .030, -.034)), (70, None), (75, None))
    C.chaves("quadril_r", (1, None), (20, (0, -1.5, 3)), (58, (0, -1.5, 3)), (70, None), (75, None))
    C.chaves("sp1", (1, None), (6, (2, 0, 0)), (12, (2, 0, 0)), (20, (4, -1.5, 3)), (58, (4, -1.5, 3)), (70, None), (75, None))
    C.chaves("sp2", (1, None), (6, (2, 0, 0)), (12, (2, 0, 0)), (20, (3, -1.5, 4)), (58, (3, -1.5, 4)), (70, None), (75, None))
    C.chaves("pesc", (1, None), (6, (3, 0, 0)), (12, (3, 0, 0)), (19, (5, -5, 5)), (58, (5, -5, 5)), (69, None), (75, None))
    C.chaves("cabeca", (1, None), (5, (-8, 0, 0)), (12, (-8, 0, 0)), (18, (-8, -12, 12)), (47, (-8, -12, 12)), (52, (-8, -13, 14)), (59, (-8, -13, 14)), (68, None), (75, None))
    C.chaves("ombL", (1, None), (13, None), (21, (0, -4, -12)), (57, (0, -4, -12)), (69, None), (75, None))
    C.chaves("maoL", (1, None), (10, None), (20, (.215, -.330, 1.295)), (24, (.215, -.335, 1.285)), (50, (.215, -.335, 1.285)), (58, (.215, -.332, 1.292)), (70, None), (75, None))
    C.chaves("dedL", (1, None), (10, None), (20, (-.05, -.22, .97)), (58, (-.05, -.22, .97)), (70, None), (75, None))
    C.chaves("palL", (1, None), (10, None), (20, (-.12, -.97, -.20)), (58, (-.12, -.97, -.20)), (70, None), (75, None))
    g = C.curva((1, 0), (12, 0), (21, 1), (57, 1), (68, 0), (75, 0))[:, None]
    C["mao_deL"] = np.array(ABERTA) * (1 - g) + np.array(ESTICADA) * g
    # quatro batidas leves, no compasso da cantiga (sete quadros cada)
    fora_, ponta_ = (-92, -342, -92), (100, -290, -80)
    ks = [(1, None), (20, None), (24, (-352, -125, 806), (-110, -338, -85), (80, -297, -72))]
    for i in range(4):
        q = 27 + 7 * i
        ks += [(q, (-321, -118, 800), fora_, ponta_), (q + 1, (-321, -118, 800), fora_, ponta_)]
        ks += [(q + 4, (-346, -124, 806), (-108, -338, -86), (82, -296, -73))] if i < 3 else [(q + 5, (-330, -128, 800), fora_, ponta_), (59, (-330, -128, 800), fora_, ponta_)]
    foice(C, *ks, (70, None), (75, None))
    return c.acao(C, entra=5, sai=8, sai_panos=6)


CORPO = ["cabeca", "lenco", "chapeu", "vestido_corpo", "meia_E", "meia_D", "cinto", "saia_presa"]


def morrer(c):
    """Larga a foice; um joelho cede e depois o outro; senta sobre as pernas com a mão esquerda no chão; o cotovelo dobra e ela se deita de lado."""
    T = 65
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (.004, .062, -.060)), (8, (.006, .030, -.100)), (12, (-.004, -.060, -.190)), (17, (-.020, -.175, -.350)), (19, (-.018, -.185, -.345)), (23, (0, -.225, -.405)), (26, (.002, -.220, -.400)), (32, (.015, -.045, -.545)), (37, (.020, -.030, -.560)), (44, (.050, -.020, -.610)), (50, (.090, -.005, -.685)), (54, (.095, 0, -.700)), (65, (.095, 0, -.700)))
    C.chaves("quadril_r", (1, None), (4, (6, 0, -4)), (8, (8, -1, -4)), (17, (9, -4, -5)), (19, (7, -4, -5)), (23, (5, 0, 0)), (26, (5, 0, 0)), (32, (20, 16, 4)), (37, (22, 24, 5)), (44, (14, 46, 2)), (49.5, (4, 85, -6)), (51.5, (3, 88, -7)), (54, (3, 85, -7)), (58, (3, 88, -7)), (65, (3, 89, -7)))
    for k, a in (("sp0", 1.0), ("sp1", 1.1), ("sp2", 1.0)):
        C.chaves(k, (1, None), (4, (10 * a, 0, 0)), (9, (12 * a, 0, 0)), (17, (8 * a, -1, 0)), (19, (10 * a, -1, 0)), (23, (9 * a, 0, 0)), (26, (11 * a, 0, 0)), (32, (17 * a, 9, 0)), (37, (18 * a, 10, 0)), (44, (16 * a, 6, 0)), (50, (11 * a, 3, 0)), (54, (10 * a, 2, 0)), (65, (11 * a, 3, 0)))
    C.chaves("pesc", (1, None), (4, (12, 0, 0)), (10, (8, 0, 0)), (17, (4, -2, 0)), (20, (12, -2, 0)), (26, (8, 0, 0)), (32, (12, 0, 0)), (37, (16, 0, 0)), (45, (12, -10, 0)), (51, (8, 10, 0)), (55, (9, 6, 0)), (65, (10, 9, 0)))
    C.chaves("cabeca", (1, None), (4, (8, 0, 0)), (10, (-4, 0, 0)), (17, (-6, -2, 0)), (20.5, (10, -2, 0)), (26, (-6, 0, 0)), (32, (4, 0, 0)), (38, (4, 0, 0)), (46, (8, -14, 0)), (52, (8, 6, 0)), (56, (9, 2, 2)), (65, (10, 5, 2)))
    C.chaves("ombL", (1, None), (6, (0, 4, -14)), (24, (0, 4, -12)), (31, (0, -4, -18)), (38, (0, -10, -18)), (46, (0, -4, -14)), (54, (0, 2, -18)), (65, (0, 2, -18)))
    C.chaves("ombR", (1, None), (8, (0, 6, 6)), (24, (0, 6, 8)), (38, (0, 6, 12)), (54, (0, 2, 16)), (65, (0, 2, 16)))
    # pernas: primeiro o joelho direito (pé de trás), depois o esquerdo
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C["pernaL"], C["pernaR"] = C.curva((1, 0), (15, 0), (20, 1), (65, 1))[:, None], C.curva((1, 0), (9, 0), (14, 1), (65, 1))[:, None]
    C.chaves("torR", (1, (xr, yr, .071)), (9, (xr, yr, .071)), (14, (-.160, .150, .115)), (17, (-.150, .180, .125)), (23, (-.140, .150, .125)), (32, (-.125, .150, .105)), (38, (-.130, .150, .100)), (45, (-.250, .130, .105)), (52, (-.460, .010, .125)), (56, (-.480, .000, .120)), (65, (-.485, .000, .118)))
    C.chaves("torL", (1, (xl, yl, .071)), (15, (xl, yl, .071)), (19, (.150, .040, .110)), (23, (.130, .140, .125)), (32, (.110, .165, .105)), (38, (.090, .165, .100)), (45, (-.110, .120, .085)), (52, (-.410, -.030, .070)), (56, (-.430, -.040, .067)), (65, (-.433, -.040, .066)))
    C.chaves("rpeR", (1, (0, 0, -24)), (9, (0, 0, -24)), (14, (38, 0, -14)), (17, (50, 0, -8)), (26, (52, 0, -4)), (32, (66, 0, 0)), (38, (66, 6, 0)), (45, (52, 40, -10)), (51, (40, 72, -16)), (65, (38, 74, -16)))
    C.chaves("rpeL", (1, (0, 0, 12)), (15, (0, 0, 12)), (19, (34, 0, 8)), (23, (52, 0, 4)), (32, (66, 0, 0)), (38, (66, 8, 0)), (45, (52, 48, -10)), (51, (42, 80, -16)), (65, (40, 82, -16)))
    C.chaves("jdR", (1, (-.35, -.94, 0)), (9, (-.35, -.94, 0)), (17, (-.16, -.90, -.4)), (32, (-.22, -.97, 0)), (38, (-.18, -.98, 0)), (51, (-.10, -1, .06)), (65, (-.10, -1, .06)))
    C.chaves("jdL", (1, (.20, -.98, 0)), (15, (.20, -.98, 0)), (23, (.14, -.90, -.4)), (32, (.22, -.97, 0)), (38, (.20, -.98, 0)), (51, (-.05, -1, 0)), (65, (-.05, -1, 0)))
    # a foice escapa da mão e cai de chapa, para fora da saia: queda livre de 750 mm em 12 quadros
    p0 = np.array(c.f.parado["arma_p"]) if "arma_p" in c.f.parado else None  # noqa: F841
    cai = lambda q: 800 - 4900 * ((q - 4.5) / 30) ** 2  # noqa: E731
    foice(C, (1, None), (3, None), (4.5, (-350, -170, 800), (-110, -338, -85), (80, -297, -72)), (8, (-410, -205, cai(8)), (-120, -340, -60), (75, -303, -40)), (11, (-460, -225, cai(11)), (-125, -343, -40), (70, -307, -20)), (14, (-505, -240, cai(14)), (-125, -345, -26), (70, -310, -14)), (16.4, (-540, -250, 30), (-125, -346, -14), (70, -311, -8)),
          (18.4, (-552, -256, 62), (-125, -346, -20), (70, -311, -30)), (20.4, (-562, -260, 20), (-125, -347, -6), (70, -312, -4)), (22, (-564, -261, 20), (-125, -347, -4), (70, -312, -2)), (65, (-564, -261, 20), (-125, -347, -4), (70, -312, -2)))
    c.arma_no_chao(C, 21, "foice")
    C["segue"] = C.curva((1, 1), (4, 0), (T, 0))[:, None]
    C["livreR"] = C.curva((1, 0), (3.5, 0), (7, 1), (65, 1))[:, None]
    C["soltaR"] = C.curva((1, 0), (2.5, 0), (5, 55), (9, 45), (65, 45))[:, None]
    C["mao_pesoR"] = C.curva((1, 0), (4, 0), (10, 1), (65, 1))[:, None]
    rel = np.array(dedos({"Index": (16, 24, 12), "Middle": (24, 26, 0), "Ring": (28, 28, 0), "Pinky": (30, 26, 0)}, (4, -4, 6)))
    C["mao_deR"] = np.tile(rel, (T, 1))
    C.chaves("maoR", (1, (-.325, -.150, .800)), (4, (-.345, -.165, .800)), (9, (-.290, -.300, .820)), (17, (-.300, -.420, .560)), (23, (-.240, -.480, .440)), (26, (-.235, -.480, .445)), (32, (-.150, -.420, .350)), (38, (-.130, -.430, .330)), (45, (.060, -.470, .260)), (50.5, (.290, -.400, .050)), (54, (.300, -.400, .030)), (65, (.300, -.398, .026)))
    C.chaves("dedR", (1, (-.1, -1, -.2)), (9, (.1, -.9, -.4)), (17, (.2, -.9, -.4)), (26, (.25, -.9, -.35)), (38, (.35, -.9, -.25)), (50, (.55, -.83, -.05)), (65, (.55, -.83, 0)))
    C.chaves("palR", (1, (.95, 0, -.2)), (9, (.8, .1, -.5)), (17, (.4, 0, -.9)), (26, (.1, 0, -1)), (50, (0, 0, -1)), (65, (0, 0, -1)))
    # esquerda: ao ventre, depois ao chão; segura o peso e dobra
    C.chaves("maoL", (1, None), (6, (.070, -.300, .960)), (10, (.060, -.330, .880)), (17, (.060, -.460, .690)), (23, (.080, -.520, .600)), (26, (.130, -.560, .480)), (31.5, (.290, -.380, .009)), (38, (.305, -.390, .000)), (45, (.420, -.430, .000)), (51, (.590, -.440, .032)), (65, (.595, -.440, .030)))
    C.chaves("dedL", (1, None), (6, (-.85, -.4, .2)), (23, (-.85, -.4, .1)), (26, (-.4, -.9, -.1)), (30, (.25, -.97, 0)), (38, (.25, -.97, 0)), (45, (.55, -.85, 0)), (51, (.85, -.5, .02)), (65, (.86, -.5, .02)))
    C.chaves("palL", (1, None), (6, (0, 1, -.1)), (23, (0, 1, -.1)), (26, (0, .3, -.95)), (30, (0, 0, -1)), (40, (0, 0, -1)), (46, (-.5, -.3, -.6)), (51, (-.5, -.7, .5)), (65, (-.4, -.6, .7)))
    g, h = C.curva((1, 0), (24, 0), (29, 1), (38, 1), (48, 0), (65, 0))[:, None], C.curva((1, 0), (40, 0), (50, 1), (65, 1))[:, None]
    C["mao_deL"] = np.array(ABERTA) * (1 - g - h) + np.array(ESTICADA) * .6 * g + rel * h
    c.assentar(C, CORPO, 14, colar=50)
    return c.acao(C, entra=3, sai=-1, chao=.040, chao_pano=10, quieto=51, tetos=dict(sec_lenco=20, sec_saia_F1=70, sec_saia_T1=40, sec_saia_E1=40, sec_saia_D1=40),
                  veste=dict(w=C.curva((1, 0), (10, 0), (21, 1), (65, 1)), pano=["saia_de_baixo"], pernas=["meia_E", "meia_D"]), lat=(-60, 90), largo="LR", solto=np.array([110., 14, 80]))


SAIA1 = ["saia_de_baixo"]
FICHA = A.Ficha(
    slug="constanca-gil", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=.0148, minimo=PZ.MINIMO, pega=pega, prona=.5, parado=PARADO, vel=VEL,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": ceifar, "hit": apanhar, "alert": escutar, "death": morrer},
    obst={"Head": ("cabeca", "lenco", "chapeu"), "Spine2": ("vestido_corpo", "vestido_gola"), "Spine1": ("vestido_corpo",), "Hips": ("vestido_corpo", "saia_presa", "cinto")}, obst_alto={"Spine2": ("vestido_corpo",), "Spine1": ("vestido_corpo",)},
    r_alto=.056, r_ante=.044, r_mao=.040,
    op={"Right": dict(torce=60, dobra=36, lat=(10, 60)), "Left": dict(torce=60, dobra=36, lat=(4, 55))},
    grupos=lambda: [
        A.Grupo([A.Painel(f"sec_saia_{k}1", PZ.EIXOS[f"sec_saia_{k}1"], PZ.TETO[f"sec_saia_{k}1"], w=9.5, lado=5, coxa=x, copia=.5, piso=22 if k == "F" else 0) for k, x in (("F", None), ("T", None), ("E", "Left"), ("D", "Right"))], SAIA1, ["meia_E", "meia_D"], .002),
        A.Grupo([A.Painel(f"sec_saia_{k}2", PZ.EIXOS[f"sec_saia_{k}2"], PZ.TETO[f"sec_saia_{k}2"], w=8.5, lado=6, volta=True) for k in "FTED"], SAIA1, ["meia_E", "meia_D"], .008, alav=.06),
        A.Grupo([A.Painel("sec_lenco", (0, 1), 60, w=9.0, z=.28, lado=20)], ["lenco_queda"], ["vestido_corpo", "vestido_gola"], .003, alav=.03, minimo_w=.5)],
    brisa=lambda T: np.c_[onda(T, (1, .5, .1), (3, .3, .4)), onda(T, (1, .4, 0), (2, .3, .2)), np.zeros(T)],
    sem_mao=lambda n, T: {"Left": np.ones(T), "Right": (np.arange(T) >= 2) * 1.0 if n == "death" else np.zeros(T)},
    quadro={"attack": (2.4, (0, -.30, .82)), "death": (2.2, (0, -.2, .62))},
    poses_rig=[("idle-loop", 1), ("walk-loop", 5), ("run-loop", 4), ("attack", 9), ("attack", 14), ("attack", 20), ("hit", 5), ("death", 65)],
    medir=dict(arma=["foice"], pano=["saia_de_baixo", "saia_avesso", "saia_presa", "presa_avesso", "saia_aba", "remendo", "lenco_queda", "cinto", "forro"], mao={"Left": ["mao_E", "dedais"], "Right": ["mao_D"]},
               sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               corpo_todo=["cabeca", "lenco", "lenco_queda", "chapeu", "mao_E", "mao_D", "camisa_E", "camisa_D", "manga_E", "manga_D", "rolo_E", "rolo_D", "punho_E", "punho_D", "vestido_corpo", "vestido_gola", "saia_de_baixo", "saia_presa", "saia_aba", "meia_E", "meia_D", "sapato_E", "sapato_D", "cinto", "dedais"],
               pares={"braco_vestido": (["mao_E", "mao_D", "punho_E", "punho_D"], ["vestido_corpo"]), "braco_saia": (["mao_E", "mao_D"], ["saia_presa"])},
               cobre={"perna_saia": (["meia_E", "meia_D"], ["saia_de_baixo"]), "baixo_presa": (["saia_de_baixo"], ["saia_presa"], .60)}))

if __name__ == "__main__":
    A.principal(FICHA, sys.argv[1:])
