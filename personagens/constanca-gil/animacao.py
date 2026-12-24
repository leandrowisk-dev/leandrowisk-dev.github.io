"""Animações da Constança (setor Animador): oito ações a 30 fps, iguais nas duas versões. Código comum em
../camponeses/comum/animacao.py.

    python3 personagens/constanca-gil/animacao.py base TRAB                    # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão
"""
import os
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import modelo as X  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import animacao as A  # noqa: E402
from comum import articulado as AR  # noqa: E402
from comum import pouso  # noqa: E402
from comum.animacao import Canais, P, onda, passada, quat  # noqa: E402


def pega(s):
    """Ponto do eixo do cabo a s mm do fim, no referencial da foice (m). A palma do parado está em 62."""
    s = np.atleast_1d(s).astype(float)
    return np.c_[np.zeros((len(s), 2)), (s - 62) / 1000]


def dedos(d, polegar=(0, 0, 0)):
    """Postura solta da mão: três dobras por dedo e o polegar."""
    return [x for n in A.Corpo.NOMES for x in d[n]] + list(polegar)


ABERTA, AGARRA = dedos(PZ.ABERTA), dedos(PZ.AGARRA, (6, -8, 14))
PUNHO = AGARRA[:12] + [35, 30, 0]                                                # o polegar esquerdo deita sobre os dedos: em pé, lia-se como um sinal de positivo
MEIA = [a * .45 + b * .55 for a, b in zip(ABERTA, AGARRA)]
ESTICADA = dedos({"Index": (-16, 2, 2), "Middle": (-14, 3, 0), "Ring": (-13, 4, 0), "Pinky": (-14, 5, 0)})
APONTA = dedos({"Index": (-6, 6, 3), "Middle": (60, 42, 0), "Ring": (64, 42, 0), "Pinky": (62, 40, 0)}, (6, -8, 14))                    # o indicador no inimigo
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


ANDA = dict(k=dict(amassa=45., toca=120000.))                                 # de pé, o pano tem corpo e não gruda na perna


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
    return c.ciclo(C, vento=np.tile([0, 1.0, 0.], (T, 1)), saia=ANDA)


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
    pano = c.no_pano(C, (.165, -.195, .672), vento, c._com_tetos(tetos, pisos), ANDA)
    c.do_mundo(C, "Left", pano + (.022, -.064, .024), (-.30, -.42, -.86), (-.35, .92, -.20))
    C["mao_deL"] = np.tile(np.array(PUNHO, float) + ([14, 12, 14] * 4 + [0, 0, 0]), (T, 1))
    pa = np.array([-.340, -.015, .772]) + k(1, .06)[:, None] * [.002, .070, 0] + np.c_[z, z, .018 * k(2, .06)]
    a = 9 * k(1, .10)
    M = np.array(PR.matriz_na_pose((0, 0, 0), (-50, -85, -350), (-28, 110, -300)))[:3, :3]
    C["arma_q"], C["arma_p"] = quat(A.eixo_ang((1, 0, 0), a) @ M), pa
    return c.ciclo(C, vento=vento, tetos=tetos, pisos=pisos, estica_livre=True, saia=ANDA)


def _lamina(c, giro=33.0, n=(0, 0, 1)):
    """Deslocamentos palma -> curva e palma -> ponta (mm) com a foice apontada para `c` e o gancho virado à esquerda em torno de `n`."""
    c = np.array(c, float) / np.linalg.norm(c)
    n = np.array(n, float) - c * np.dot(n, c)
    n /= np.linalg.norm(n)
    g = np.radians(giro)
    return tuple(c * 365), tuple((c * np.cos(g) + np.cross(n, c) * np.sin(g)) * 338)


def cortar(c):
    """O golpe: foice erguida por cima do ombro direito, investida com o pé esquerdo e corte em diagonal, do ombro à cintura de quem está na frente; a mão esquerda aberta protege o rosto; ela freia o braço e volta à guarda."""
    T = 38
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (-.020, .066, -.046)), (6.5, (-.032, .088, -.056)), (8.3, (-.032, .084, -.058)), (10, (-.006, -.050, -.082)), (12, (.020, -.200, -.118)), (14.5, (.036, -.245, -.152)), (17.5, (.036, -.240, -.148)), (23, (.014, -.120, -.092)), (30, (0, .024, -.044)), (35, None), (38, None))
    C.chaves("quadril_r", (1, None), (4, (0, 0, -9)), (6.5, (-3, 0, -19)), (8.3, (-3, 0, -20)), (10, (4, 0, -7)), (12, (9, 0, 9)), (14.5, (12, 0, 19)), (17.5, (11, 0, 19)), (24, (5, 0, 7)), (31, (0, 0, 0)), (36, None), (38, None))
    for n, g, w in (("sp0", 1.0, .8), ("sp1", 1.0, 1.0), ("sp2", .9, 1.1)):
        C.chaves(n, (1, None), (4, (2 * g, 0, -6 * w)), (6.7, (-3 * g, 0, -11 * w)), (8.5, (-3 * g, 0, -11.5 * w)), (10.2, (4 * g, 0, -4 * w)), (12.2, (10 * g, 0, 6 * w)), (14.8, (12 * g, 0, 11 * w)), (17.8, (11 * g, 0, 11 * w)), (24, (8 * g, 0, 4 * w)), (31, (5 * g, 0, 0)), (36, None), (38, None))
    # os olhos não saem do inimigo: pescoço e cabeça desfazem o giro do corpo
    C.chaves("pesc", (1, None), (4, (4, 0, 9)), (6.5, (6, 0, 21)), (8.3, (6, 0, 22)), (10.4, (0, 0, 8)), (12.4, (-5, 0, -9)), (15, (-6, 0, -20)), (18, (-6, 0, -20)), (24, (2, 0, -8)), (33, None), (38, None))
    C.chaves("cabeca", (1, None), (4, (-9, 0, 10)), (6.5, (-4, 0, 24)), (8.3, (-4, 0, 25)), (10.4, (-12, 0, 8)), (12.4, (-20, 0, -9)), (15, (-24, 0, -21)), (18, (-23, 0, -21)), (24, (-15, 0, -8)), (33, None), (38, None))
    C.chaves("ombL", (1, None), (4, (0, -3, -14)), (8, (0, -5, -20)), (12, (0, -4, -8)), (15, (0, -2, 0)), (19, (0, -2, -2)), (28, (0, 3, -10)), (36, None), (38, None))
    C.chaves("ombR", (1, None), (4, (0, -2, -6)), (6.5, (0, 10, -10)), (8.3, (0, 11, -10)), (10, (0, 8, 6)), (12, (0, 0, 22)), (14.5, (0, -4, 26)), (18, (0, -4, 25)), (27, (0, -5, 10)), (36, None), (38, None))
    # o pé esquerdo entra com o golpe e volta depois dele; o direito empurra na ponta
    C.chaves("peL", (1, None), (6.8, None), (11.2, (.158, -.470)), (22, (.158, -.470)), (28.5, None), (38, None))
    C.chaves("altL", (1, 0), (6.8, 0), (8.9, .058), (11.2, 0), (22, 0), (25.2, .042), (28.5, 0), (38, 0))
    C.chaves("incL", (1, 0), (6.4, 0), (8.2, -14), (10.9, 14), (12.4, 0), (21.5, 0), (24, 12), (27.4, -10), (29.5, 0), (38, 0))
    C.chaves("incR", (1, 0), (7.5, 0), (11, -16), (14.5, -27), (18, -25), (25, 0), (38, 0))
    # esquerda (mundo): aberta entre o rosto dela e o inimigo, fora do caminho da lâmina
    C["segue"] = C.curva((1, 1), (3, 0), (32, 0), (T, 1))[:, None]
    C.chaves("maoL", (1, None), (4, (.180, -.390, 1.170)), (6.5, (.150, -.400, 1.270)), (8.5, (.150, -.420, 1.280)), (12, (.280, -.660, 1.210)), (14.5, (.335, -.720, 1.165)), (18, (.335, -.715, 1.165)), (24, (.240, -.460, 1.090)), (33, None), (38, None))
    C.chaves("dedL", (1, None), (4, (-.15, -.70, .70)), (6.5, (-.12, -.40, .90)), (12, (-.08, -.55, .83)), (18, (-.08, -.60, .80)), (25, (-.15, -.80, .55)), (33, None), (38, None))
    C.chaves("palL", (1, None), (4, (-.60, -.55, -.55)), (6.5, (-.45, -.85, -.35)), (12, (-.45, -.85, -.35)), (18, (-.45, -.85, -.35)), (25, (-.60, -.55, -.55)), (33, None), (38, None))
    g = C.curva((1, 0), (4, -.2), (8, -.3), (13, -.2), (20, -.1), (30, 0), (38, 0))[:, None]
    C["mao_deL"] = np.array(ABERTA) * (1 - g) + np.array(AGARRA) * g
    # direita: sobe por fora do ombro, corta do alto direito ao baixo esquerdo e freia à frente do quadril esquerdo. Quem leva a foice é o cotovelo e o antebraço: a mão fica na linha dele
    L = _lamina
    foice(C, (1, None), (3, (-384, -141, 1017), *L((-.35, -.72, .59), n=(.64, .28, .72))), (4, (-419, -103, 1149), *L((-.27, -.40, .88), n=(.83, .37, .42))), (5, (-457, -31, 1277), *L((-.24, -.03, .97), n=(.91, .34, .24))), (6, (-483, 34, 1374), *L((-.19, .34, .92), n=(.94, .33, .07))),
          (7, (-495, 60, 1413), *L((-.18, .53, .83), n=(.94, .34, -.01))), (8, (-501, 48, 1408), *L((-.21, .57, .79), n=(.93, .36, -.01))), (9, (-483, -64, 1398), *L((-.22, .38, .90), n=(.91, .42, .05))), (10, (-401, -408, 1377), *L((-.14, -.04, .99), n=(.87, .48, .15))),
          (11, (-318, -676, 1258), *L((-.06, -.46, .885), n=(.82, .46, .30))), (12, (-181, -853, 1084), *L((.10, -.70, .71), n=(.73, .53, .43))), (13, (4, -835, 918), *L((.52, -.71, .48), n=(.40, .70, .59))), (14, (143, -749, 784), *L((.79, -.46, .41), n=(.17, .80, .58))),
          (15, (206, -667, 720), *L((.87, -.29, .39), n=(-.02, .79, .61))), (16, (222, -645, 704), *L((.86, -.28, .43), n=(-.07, .75, .65))), (18, (239, -628, 696), *L((.84, -.35, .42), n=(-.07, .70, .71))), (20, (172, -587, 692), *L((.69, -.62, .38), n=(0, .52, .85))),
          (23, (-26, -503, 703), *L((.17, -.97, .17), n=(-.06, .17, .98))), (26, (-137, -419, 748), *L((-.01, -1, .09), n=(-.08, .09, .99))), (29, (-225, -319, 791), *L((-.11, -.99, -.01), n=(-.05, 0, 1))), (34, None), (38, None))
    return c.acao(C, entra=3, sai=5, sai_panos=6, entra_panos=3, humano=4, lat={"Right": (-40, 170)}, torce={"Right": 72}, dobra={"Right": 41}, solto={"Right": np.array([140., 20, 140])}, liso=8, saia=ANDA)


def ceifar(c):
    """`work-loop`, o ofício. Abre o braço para fora e para trás com o peso no pé direito; investe com o esquerdo, a mão esquerda agarra à frente, a foice desce num arco
    grande de fora para dentro e volta puxada até o quadril, com a bacia e o tronco girando juntos; segura o peso, repara, solta e recua."""
    T = 36
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (-.022, .070, -.052)), (6.5, (-.030, .092, -.062)), (9, (.004, -.085, -.110)), (12, (.022, -.215, -.160)), (14, (.012, -.165, -.172)), (15.5, (.004, -.125, -.166)), (18.5, (.002, -.112, -.156)), (23, (.002, -.105, -.140)), (29, (0, -.010, -.080)), (34, None), (36, None))
    C.chaves("quadril_r", (1, None), (4, (-1, 0, -12)), (6.5, (-2, 0, -18)), (9, (5, 0, -4)), (12, (9, 0, 15)), (14, (7, 0, -4)), (15.5, (5, 0, -16)), (18.5, (5, 0, -16)), (23, (4, 0, -12)), (30, (0, 0, -2)), (34, None), (36, None))
    for n, g, w in (("sp0", 1.0, .8), ("sp1", 1.0, 1.0), ("sp2", .9, 1.0)):
        C.chaves(n, (1, None), (4, (1 * g, 0, -8 * w)), (6.8, (0, 0, -12 * w)), (9.3, (8 * g, 0, -3 * w)), (12, (14 * g, 0, 13 * w)), (14 + .3 * w, (12 * g, 0, -3 * w)), (16 + .3 * w, (9 * g, 0, -12 * w)), (19, (9 * g, 0, -11 * w)), (23, (9 * g, 0, -8 * w)), (30, (5 * g, 0, -1 * w)), (35, None), (36, None))
    C.chaves("pesc", (1, None), (4, (2, 0, 8)), (7, (0, 0, 14)), (9.5, (-2, 0, 4)), (12, (0, 0, -10)), (15.5, (3, 0, 10)), (19, (8, -4, 14)), (23, (8, -4, 12)), (31, (6, 0, 0)), (35, None), (36, None))
    C.chaves("cabeca", (1, None), (4, (-8, 0, 10)), (7, (-7, 0, 18)), (9.5, (-14, 0, 5)), (12, (-20, 0, -12)), (15, (-14, 0, 12)), (19, (0, -12, 18)), (23, (1, -12, 15)), (31, (-10, 0, 0)), (35, None), (36, None))
    C.chaves("ombL", (1, None), (4, (0, 2, -16)), (7, (0, 0, -24)), (10, (0, 0, -24)), (14, (0, 2, -16)), (18, (0, 3, -10)), (30, (0, 5, -10)), (35, None), (36, None))
    C.chaves("ombR", (1, None), (4, (0, -10, -10)), (7, (0, -14, -16)), (9.5, (0, -10, 4)), (12, (0, -4, 24)), (13, (0, -4, 22)), (16, (0, -5, -8)), (20, (0, -5, -5)), (30, (0, -5, 3)), (35, None), (36, None))
    # investida curta com o pé esquerdo; o calcanhar direito sobe; no fim o pé volta por cima
    C.chaves("peL", (1, None), (4.5, None), (9, (.158, -.470)), (24, (.158, -.470)), (31, None), (36, None))
    C.chaves("altL", (1, 0), (4.5, 0), (6.5, .058), (9, 0), (24, 0), (27.5, .042), (31, 0), (36, 0))
    C.chaves("incL", (1, 0), (4, 0), (5.5, -16), (8.6, 14), (10.5, 0), (23, 0), (25.5, 12), (29.6, -10), (32, 0), (36, 0))
    C.chaves("incR", (1, 0), (6, 0), (9, -14), (12, -27), (14.5, -17), (18, -14), (23, -13), (28, 0), (36, 0))
    # esquerda (mundo): aponta o alvo, agarra e traz
    C["segue"] = C.curva((1, 1), (4, 0), (T, 0))[:, None]
    C.chaves("maoL", (1, None), (4, (.160, -.400, 1.010)), (6.5, (.150, -.460, 1.090)), (9.5, (.085, -.700, .985)), (12, (.070, -.770, .960)), (14, (.085, -.700, .945)), (16, (.105, -.625, .965)), (19, (.110, -.590, 1.000)), (23, (.110, -.580, 1.005)), (26, (.115, -.520, .985)), (33, None), (36, None))
    C.chaves("dedL", (1, None), (4, (-.20, -.97, .05)), (7, (-.20, -.97, .10)), (10, (-.30, -.95, -.10)), (14, (-.30, -.95, -.05)), (19, (-.35, -.90, .15)), (23, (-.35, -.90, .15)), (33, None), (36, None))
    C.chaves("palL", (1, None), (4, (-.90, .15, -.30)), (7, (-.85, .15, -.45)), (10, (-.95, .28, .05)), (14, (-.95, .28, .05)), (19, (-.85, .30, .35)), (23, (-.85, .30, .35)), (33, None), (36, None))
    g = C.curva((1, 0), (6, 0), (8, -.35), (10.5, 1.12), (12, 1), (23.5, 1), (27, -.25), (32, 0), (36, 0))[:, None]
    C["mao_deL"] = np.array(ABERTA) * (1 - g) + np.array(PUNHO) * g
    # direita: sobe para fora e para trás, desce num arco largo, passa por trás do que a esquerda segura e puxa até o quadril
    L = _lamina
    foice(C, (1, None), (3.5, (-470, 10, 1010), *L((-.62, -.55, .40), n=(.3, .2, 1))), (6, (-600, 130, 1290), *L((-.62, .30, .72), n=(.75, 0, .65))), (7.2, (-605, 120, 1310), *L((-.62, .36, .70), n=(.75, 0, .65))),
          (9, (-625, -190, 1210), *L((-.90, -.25, .36), n=(.35, .05, .95))), (10.5, (-500, -540, 1040), *L((-.62, -.78, .08), n=(.1, .1, 1))), (12, (-180, -790, 900), *L((-.08, -.99, -.10), n=(0, -.1, 1))),
          (13, (-150, -720, 868), *L((.02, -.99, -.12), n=(-.05, -.12, 1))), (14, (-190, -600, 850), *L((.02, -.99, -.13), n=(-.08, -.13, 1))), (15.2, (-305, -350, 845), *L((-.02, -.98, -.18), n=(-.10, -.18, 1))), (16.8, (-368, -235, 850), *L((-.08, -.97, -.22), n=(-.15, -.2, 1))), (20, (-372, -215, 850), *L((-.12, -.96, -.24), n=(-.18, -.2, 1))), (23.5, (-365, -210, 845), *L((-.14, -.96, -.25), n=(-.18, -.2, 1))), (33, None), (36, None))
    return c.acao(C, entra=3, sai=6, sai_panos=7, entra_panos=3, saia=ANDA)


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


def avistar(c):
    """Avistou o inimigo: leva o susto (ombros sobem, peso atrás), recua o pé direito e aponta para ele com o braço esquerdo esticado, a foice erguida atrás do ombro; segura e volta à guarda."""
    T = 34
    C = Canais(T, c.f.parado)
    x, y = PARADO["peR"]
    C.chaves("quadril", (1, None), (4.5, (-.004, .062, -.026)), (8, (-.018, .098, -.052)), (12, (-.022, .110, -.076)), (14, (-.022, .114, -.072)), (22, (-.022, .114, -.074)), (28, (-.006, .058, -.036)), (32.5, None), (34, None))
    C.chaves("quadril_r", (1, None), (4.5, (-4, 0, -2)), (8, (-2, 0, -13)), (12, (1, 0, -22)), (22, (1, 0, -22)), (28, (0, 0, -8)), (32.5, None), (34, None))
    for n, g, w in (("sp0", .8, .8), ("sp1", 1.0, 1.0), ("sp2", 1.0, 1.1)):
        C.chaves(n, (1, None), (4.5, (-5 * g, 0, -1 * w)), (8, (-1 * g, 0, -7 * w)), (12.3, (3 * g, 0, -10 * w)), (14.5, (2 * g, 0, -10 * w)), (22.3, (2.5 * g, 0, -10 * w)), (28, (3.5 * g, 0, -3 * w)), (32.5, None), (34, None))
    # a cabeça trava no inimigo e não sai mais dele
    C.chaves("pesc", (1, None), (4, (8, 0, 2)), (8, (6, 0, 16)), (12.3, (6, 0, 25)), (22.3, (6, 0, 25)), (28, (6, 0, 9)), (33, None), (34, None))
    C.chaves("cabeca", (1, None), (4, (6, 0, 3)), (8, (-1, 0, 18)), (12.3, (-10, 0, 27)), (22.3, (-10, 0, 27)), (28, (-12, 0, 8)), (33, None), (34, None))
    C.chaves("ombL", (1, None), (4.3, (0, -14, -14)), (8, (0, -6, -20)), (12, (0, -3, -20)), (22, (0, -3, -20)), (28, (0, 2, -13)), (32.5, None), (34, None))
    C.chaves("ombR", (1, None), (4.3, (0, 14, 0)), (8, (0, 10, -8)), (12, (0, 10, -10)), (22, (0, 10, -10)), (28, (0, 2, -4)), (32.5, None), (34, None))
    # o pé direito recua e abre
    C.chaves("peR", (1, None), (4, None), (9.6, (x - .040, y + .170)), (22.6, (x - .040, y + .170)), (28.6, None), (34, None))
    C.chaves("altR", (1, 0), (4, 0), (6.8, .045), (9.6, 0), (22.6, 0), (25.6, .036), (28.6, 0), (34, 0))
    C.chaves("incR", (1, 0), (4, 0), (5.6, -14), (9.2, -10), (11.5, 0), (22, 0), (24, -12), (28, 8), (29.6, 0), (34, 0))
    C.chaves("girR", (1, None), (4, None), (9.6, 34), (22.6, 34), (28.6, None), (34, None))
    # esquerda (mundo): com o susto recolhe ao peito e daí dispara para o inimigo
    C["segue"] = C.curva((1, 1), (4, 0), (31, 0), (T, 1))[:, None]
    C.chaves("maoL", (1, None), (4.5, (.138, -.350, 1.110)), (6.8, (.110, -.400, 1.270)), (9.6, (.055, -.540, 1.385)), (11.8, (.035, -.584, 1.392)), (13.4, (.035, -.575, 1.386)), (17.5, (.034, -.579, 1.390)), (22.3, (.035, -.575, 1.385)), (25.5, (.085, -.505, 1.260)), (28.5, (.118, -.450, 1.080)), (32.5, None), (34, None))
    C.chaves("dedL", (1, None), (4.8, (-.25, -.82, .40)), (7, (-.18, -.92, .30)), (9.5, (-.05, -.99, .06)), (12, (-.02, -1, .02)), (22.3, (-.02, -1, .02)), (27, (-.10, -.98, -.02)), (32.5, None), (34, None))
    C.chaves("palL", (1, None), (4.8, (-.60, -.30, -.68)), (7, (-.55, -.10, -.80)), (10, (-.35, 0, -.93)), (22.3, (-.35, 0, -.93)), (28, (-.45, .10, -.85)), (32.5, None), (34, None))
    g = C.curva((1, 0), (3, 0), (6, 1), (23, 1), (30, 0), (34, 0))[:, None]
    C["mao_deL"] = np.array(ABERTA) * (1 - g) + np.array(APONTA) * g
    L = _lamina
    foice(C, (1, None), (3.4, (-390, -120, 1030), *L((-.33, -.70, .62), n=(.66, .28, .70))), (5.2, (-448, -40, 1200), *L((-.27, -.30, .91), n=(.85, .36, .38))), (7, (-478, 60, 1345), *L((-.20, .10, .97), n=(.92, .35, .18))), (9.5, (-480, 150, 1430), *L((-.12, .50, .86), n=(.94, .32, .02))), (12, (-470, 176, 1452), *L((-.10, .62, .78), n=(.94, .32, 0))),
          (14, (-468, 178, 1444), *L((-.10, .60, .79), n=(.94, .32, 0))), (18, (-468, 176, 1448), *L((-.10, .61, .785), n=(.94, .32, 0))), (22.3, (-468, 176, 1444), *L((-.10, .60, .79), n=(.94, .32, 0))), (25, (-462, 50, 1260), *L((-.18, .02, .98), n=(.88, .36, .20))), (28.4, (-385, -110, 950), *L((-.26, -.76, .50), n=(.40, .10, .90))), (32.5, None), (34, None))
    return c.acao(C, entra=2, sai=6, sai_panos=5, entra_panos=2, humano=4, lat={"Right": (-40, 170), "Left": (-30, 120)}, torce={"Right": 72, "Left": 60}, dobra={"Right": 48, "Left": 40}, solto={"Right": np.array([140., 20, 140]), "Left": np.array([60., 14, 80])}, liso=4, saia=ANDA)


CORPO = ["cabeca", "lenco", "chapeu", "vestido_corpo", "meia_E", "meia_D", "cinto", "saia_presa"]


# pose final da `death`, já apoiada: três quartos de costas, joelhos dobrados caídos para a esquerda dela; a aba de trás do chapéu fica no chão, como travesseiro
FIM = dict(quadril=(0.3558, 0.04431, -0.6934), quadril_r=(80.71, 150.1, 73.34), sp0=(0.04497, 0.9723, -1.735), sp1=(0.04997, 1.08, -1.928), sp2=(0.05497, 1.188, -2.121), pesc=(16.7, -1.141, 5.829), cabeca=(9.535, -1.777, 14.37), ombL=(0, 3.604, -9.232), ombR=(0, 0, 4),
           torL=(-0.2491, 0.04738, 0.07044), torR=(-0.3729, 0.1447, 0.06565), rpeL=(121, 80.97, 45.36), rpeR=(-11.03, 64.32, -68.93), jdL=(-0.1487, -0.9722, -0.1809), jdR=(-0.123, -0.9172, 0.3789))


# `death`, depois da simulação: o que falta para a saia de baixo cobrir o joelho, não abrir atrás e, no fim, cair entre as pernas até o chão. Por quadro e osso:
# giro (graus) e deslocamento (mm) no referencial da bacia; {} = nada. Vale igual para as duas versões
SAIA_CAI = {
    11: {},
    15: dict(F1=(7, 4, 4, -13, -15, 0), F2=(-6, 9, -5, 4, 1, 1), E1=(2, 8, 9, -5, 0, 7), E2=(-13, 9, 7, -2, -13, -8), D2=(0, 5, -4, 5, 3, 6)),
    19: dict(T1=(8, 2, 0, 2, 10, 0), T2=(7, 6, -10, -3, 5, -4), E2=(-2, 2, 8, -2, 6, 0), D2=(-12, 7, -1, 7, -3, 3)),
    22: {},
    25: dict(T1=(6, 1, -8, -2, 12, 12), T2=(-10, 3, 4, 7, -20, 6), E2=(2, -3, 6, -10, 6, -1), D2=(1, 6, 1, 10, -7, -7)),
    31: {},
    37: {},
    42: dict(F1=(2, -4, 0, 0, -3, -10), F2=(3, 0, 0, -9, 6, 6), T2=(-11, 7, -26, -8, 4, 8), E2=(-8, -19, 26, -3, -8, 2), D2=(-1, 11, -19, 3, 2, 3), E1=(2, 4, -5, -4, 0, -5)),
    46: dict(F2=(2, -1, 1, 5, -10, 4), T1=(-22, 11, -4, -2, -5, -7), T2=(-21, -10, 14, 4, -20, 4), E2=(-3, 4, 5, -16, -22, 0), D2=(10, 6, -19, -1, -5, 3), D1=(28, 18, 9, -4, 7, -21)),
    50: {},
    57: dict(F1=(4, -2, 3, 1, -4, -16), F2=(-4, -11, -3, 20, 2, -15), E2=(0, -2, 0, -4, 2, 10), D2=(8, 8, 3, 13, -3, -1), E1=(-2, 4, -3, -12, 8, -11)),
    65: dict(F1=(4, -2, 3, 1, -4, -16), F2=(-4, -11, -3, 20, 2, -15), E2=(0, -2, 0, -4, 2, 10), D2=(8, 8, 3, 13, -3, -1), E1=(-2, 4, -3, -12, 8, -11)),
}


def saia_cai(c, M, C):
    """Soma `SAIA_CAI` aos ossos da saia, cada um em volta do próprio pivô; o de baixo vai com o de cima."""
    T, H = C.T, M[P + "Hips"][:, :3, :3]
    zero_ = (0.,) * 6
    antes, qs = {}, sorted(SAIA_CAI)
    for o in [f"sec_saia_{k}{n}" for n in "12" for k in "FTED"]:
        x = np.stack([C.curva(*[(q, SAIA_CAI[q].get(o[9:], zero_)[j]) for q in qs]) for j in range(6)], -1)
        pai, N = c.m.pai[o], M[o]
        antes[o] = N.copy()
        if pai in antes:
            N = M[pai] @ np.linalg.inv(antes[pai]) @ N
        a, p = np.linalg.norm(x[:, :3], axis=1), A.apl(N, c.m.cab[o])[:, 0]
        R = H @ A.eixo_ang(x[:, :3] / np.maximum(a, 1e-6)[:, None], a) @ A.tr(H)
        M[o] = A.afim(R, p + A.vez(H, x[:, 3:]) / 1000 - A.vez(R, p)) @ N


def lenco_deita(c, M, k):
    """`death`: curvada para a frente, a ponta do lenço deita nas costas em vez de ficar em pé atrás da nuca; k por quadro (1 = segue o peito)."""
    N, S, p = M["sec_lenco"], M[P + "Spine2"][:, :3, :3], A.apl(M["sec_lenco"], c.m.cab["sec_lenco"])[:, 0]
    L = N[:, :3, :3]
    D = S @ A.tr(L)
    a = np.arccos(np.clip((np.trace(D, axis1=1, axis2=2) - 1) / 2, -1, 1))
    e = np.stack([D[:, 2, 1] - D[:, 1, 2], D[:, 0, 2] - D[:, 2, 0], D[:, 1, 0] - D[:, 0, 1]], -1)
    R = A.eixo_ang(e / np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None], np.degrees(a) * k)
    M["sec_lenco"] = A.afim(R, p - A.vez(R, p)) @ N


def foice_deita(c, M, k):
    """`death`: na queda ela ficava de pé na dobra da espiga; ao parar, tomba 5 graus e assenta no cabo e na lâmina; k por quadro."""
    g = np.array([5., -.4, 0])
    v = c.m.verts("foice")
    X_ = c.m.pele_lote(M, v)
    o = X_.mean(1)
    R = A.eixo_ang(g / np.linalg.norm(g), np.linalg.norm(g) * k)
    z = (A.vez(R[:, None], X_ - o[:, None]) + o[:, None])[..., 2].min(1)
    dz = np.where(k > 0, X_[..., 2].min(1) - z, 0)                                  # mantém a altura que já tinha: no chão, zero
    M["sec_arma"] = A.afim(R, o - A.vez(R, o) + dz[:, None] * [0, 0, 1]) @ M["sec_arma"]


def montado(c, M, C):
    if hasattr(C, "solto"):                                                      # no fim da queda os braços vão pelas juntas
        AR.aplicar(c, M, C)


def morrer(c):
    """Larga a foice; um joelho cede e depois o outro; senta sobre as pernas com a mão esquerda no chão; o cotovelo dobra, a mão escorrega e ela rola sobre o ombro esquerdo até ficar quase de costas, a cabeça no chapéu."""
    T = 65
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (.004, .062, -.060)), (8, (.006, .030, -.100)), (10, (.004, -.020, -.165)), (13, (-.010, -.105, -.340)), (15, (-.020, -.140, -.390)), (17, (-.022, -.170, -.393)), (19, (-.022, -.190, -.392)), (23, (-.020, -.222, -.397)), (26, (-.020, -.218, -.397)), (32, (-.010, -.030, -.452)), (38, (.020, .084, -.534)), (43, (.110, .120, -.590)), (47, (.170, .100, -.650)), (50, (.200, .078, -.685)), (54, (.220, .070, -.700)), (65, (.220, .070, -.700)))
    C.chaves("quadril_r", (1, None), (4, (6, 0, -4)), (8, (8, -1, -4)), (13, (9, -4, -5)), (18, (7.5, 0, -4)), (23, (5, 0, 0)), (26, (5, 0, 0)), (32, (20, 3, 2)), (38, (22, 14, 3)), (44, (14, 40, 2)), (49.5, (4, 85, -6)), (51.5, (3, 88, -7)), (54, (3, 85, -7)), (58, (3, 88, -7)), (65, (3, 89, -7)))
    for k, a in (("sp0", 1.0), ("sp1", 1.1), ("sp2", 1.0)):
        C.chaves(k, (1, None), (4, (10 * a, 0, 0)), (9, (12 * a, 0, 0)), (17, (8 * a, -1, 0)), (19, (10 * a, -1, 0)), (23, (9 * a, 0, 0)), (26, (11 * a, 0, 0)), (31, (22 * a, 11, 0)), (37, (22 * a, 11, 0)), (44, (17 * a, 6, 0)), (50, (11 * a, 3, 0)), (54, (10 * a, 2, 0)), (65, (11 * a, 3, 0)))
    C.chaves("pesc", (1, None), (4, (12, 0, 0)), (10, (8, 0, 0)), (17, (4, -2, 0)), (20, (12, -2, 0)), (26, (8, 0, 0)), (32, (12, 0, 0)), (37, (16, 0, 0)), (45, (12, -10, 0)), (51, (8, 10, 0)), (55, (9, 6, 0)), (65, (10, 9, 0)))
    C.chaves("cabeca", (1, None), (4, (8, 0, 0)), (10, (-4, 0, 0)), (17, (-6, -2, 0)), (20.5, (10, -2, 0)), (26, (-6, 0, 0)), (32, (4, 0, 0)), (38, (4, 0, 0)), (46, (8, -14, 0)), (52, (8, 6, 0)), (56, (9, 2, 2)), (65, (10, 5, 2)))
    C.chaves("ombL", (1, None), (6, (0, 4, -14)), (24, (0, 4, -12)), (31, (0, -4, -18)), (38, (0, -10, -18)), (46, (0, -4, -14)), (54, (0, 2, -18)), (65, (0, 2, -18)))
    C.chaves("ombR", (1, None), (8, (0, 6, 6)), (24, (0, 6, 8)), (38, (0, 6, 12)), (54, (0, 2, 16)), (65, (0, 2, 16)))
    # pernas: primeiro o joelho direito (pé de trás), depois o esquerdo
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C["pernaL"], C["pernaR"] = C.curva((1, 0), (15, 0), (20, 1), (65, 1))[:, None], C.curva((1, 0), (9, 0), (14, 1), (65, 1))[:, None]
    C.chaves("torR", (1, (xr, yr, .071)), (9, (xr, yr, .071)), (14, (-.160, .150, .115)), (17, (-.150, .180, .125)), (23, (-.140, .150, .125)), (32, (-.125, .150, .105)), (38, (-.130, .150, .100)), (43, (-.170, .160, .112)), (51, (-.310, .140, .120)), (60, (-.415, .165, .118)), (65, (-.418, .165, .116)))
    C.chaves("torL", (1, (xl, yl, .071)), (15, (xl, yl, .071)), (19, (.150, .040, .110)), (23, (.130, .140, .125)), (32, (.110, .165, .105)), (38, (.090, .165, .100)), (43, (.090, .165, .112)), (48, (-.030, .140, .090)), (60, (-.355, .085, .067)), (65, (-.360, .084, .066)))
    C.chaves("rpeR", (1, (0, 0, -24)), (9, (0, 0, -24)), (14, (62, 0, -14)), (17, (106, 0, -8)), (20, (122, 0, 0)), (32, (122, 0, 0)), (38, (112, 6, 0)), (45, (72, 40, -10)), (52, (46, 72, -16)), (65, (44, 74, -16)))
    C.chaves("rpeL", (1, (0, 0, 12)), (15, (0, 0, 12)), (19, (54, 0, 8)), (22, (104, 0, 4)), (25.5, (122, 0, 0)), (32, (122, 0, 0)), (39, (112, 8, 0)), (46, (72, 48, -10)), (53, (48, 80, -16)), (65, (46, 82, -16)))
    C.chaves("jdR", (1, (-.35, -.94, 0)), (9, (-.35, -.94, 0)), (17, (-.16, -.90, -.4)), (32, (-.22, -.97, 0)), (38, (-.18, -.98, 0)), (51, (-.10, -1, -.12)), (65, (-.10, -1, -.12)))
    C.chaves("jdL", (1, (.20, -.98, 0)), (15, (.20, -.98, 0)), (23, (.14, -.90, -.4)), (32, (.22, -.97, 0)), (38, (.20, -.98, 0)), (48, (-.05, -1, -.1)), (65, (-.05, -1, -.1)))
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
    C.chaves("maoR", (1, (-.325, -.150, .800)), (4, (-.345, -.165, .800)), (9, (-.290, -.300, .820)), (17, (-.300, -.420, .560)), (23, (-.240, -.480, .440)), (26, (-.235, -.480, .445)), (32, (-.150, -.420, .350)), (38, (-.060, -.440, .330)), (45, (.130, -.380, .340)), (48, (.240, -.400, .230)), (52, (.400, -.350, .050)), (55, (.410, -.350, .030)), (65, (.410, -.348, .026)))
    C.chaves("dedR", (1, (-.1, -1, -.2)), (9, (.1, -.9, -.4)), (17, (.2, -.9, -.4)), (26, (.25, -.9, -.35)), (38, (.35, -.9, -.25)), (50, (.55, -.83, -.05)), (65, (.55, -.83, 0)))
    C.chaves("palR", (1, (.95, 0, -.2)), (9, (.8, .1, -.5)), (17, (.4, 0, -.9)), (26, (.1, 0, -1)), (50, (0, 0, -1)), (65, (0, 0, -1)))
    # esquerda: ao ventre, depois ao chão; segura o peso e dobra
    C.chaves("maoL", (1, None), (6, (.070, -.300, .960)), (10, (.060, -.345, .875)), (13, (.060, -.415, .775)), (17, (.060, -.465, .690)), (23, (.080, -.520, .600)), (26, (.130, -.560, .480)), (29.5, (.300, -.450, .125)), (31, (.314, -.428, .036)), (32, (.320, -.420, .006)), (41, (.320, -.420, .006)), (46, (.500, -.440, .004)), (51, (.700, -.410, .032)), (65, (.705, -.410, .030)))
    C.chaves("dedL", (1, None), (6, (-.85, -.4, .2)), (20, (-.85, -.4, .1)), (26, (-.4, -.9, -.1)), (30, (.25, -.97, 0)), (38, (.25, -.97, 0)), (45, (.55, -.85, 0)), (51, (.85, -.5, .02)), (65, (.86, -.5, .02)))
    C.chaves("palL", (1, None), (6, (0, 1, -.1)), (20, (0, 1, -.1)), (26.5, (0, .3, -.95)), (30, (0, 0, -1)), (40, (0, 0, -1)), (46, (-.5, -.3, -.6)), (51, (-.5, -.7, .5)), (65, (-.4, -.6, .7)))
    g, h = C.curva((1, 0), (24, 0), (29, 1), (38, 1), (48, 0), (65, 0))[:, None], C.curva((1, 0), (40, 0), (50, 1), (65, 1))[:, None]
    C["mao_deL"] = np.array(ABERTA) * (1 - g - h) + np.array(ESTICADA) * .6 * g + rel * h
    c.assentar(C, CORPO, 14, colar=50)
    c.fixar_joelhos(C, {"R": (15, 29, (-.150, -.215, .062), (.03, 1), .118), "L": (21, 43, (.115, -.225, .062), (0, 1), .118)}, entra=5, sai=14)
    pouso.deita(C, 40, 55, FIM, cabeca=3, pernas=2)
    q, pe = np.arange(T), {k: C[k].copy() for k in ("torL", "torR")}
    c.assentar(C, CORPO, 41, colar=56)
    for k, v in pe.items():
        C[k] = np.where(q[:, None] < 40, v, C[k])
    chao = dict(pal=(0, 0, 1), vira=3, pulso=.028)
    C.solto = {
        "Left": AR.Solto((43, 49), [                                             # a mão de apoio escorrega para fora, o ombro passa por cima do braço e ele fica aberto
            (48, dict(U=(.75, -.60, -.05), dobra=60, prona=-10)),
            (52, dict(U=(.70, -.65, .10), dobra=50, mao=(.99, -.60, .080), cot_em=(.79, -.42, .085), ded=(.85, -.50, 0), pal=(-.3, 0, .9), vira=2, pulso=.045)),
            (55, dict(U=(.6, -.7, .2), dobra=45, mao=(1.00, -.585, .050), cot_em=(.79, -.425, .062), ded=(.85, -.50, 0), **chao)),
            (59, dict(U=(.6, -.7, .2), dobra=45, mao=(1.00, -.585, .046), cot_em=(.79, -.425, .057), ded=(.85, -.50, 0), **chao)), (65, None)]),
        "Right": AR.Solto((42, 48), [                                            # vai com o corpo; quando o peito abre, cai para trás
            (47, dict(U=(-.30, -.55, -.75), dobra=75, prona=0)),
            (51, dict(U=(-.65, -.25, -.65), dobra=70, prona=-20)),
            (56, dict(U=(-.8, .3, -.3), dobra=35, mao=(.648, .488, .080), cot_em=(.788, .298, .100), ded=(-.5, .85, .1), **chao)),
            (59, dict(U=(-.8, .3, -.3), dobra=35, mao=(.648, .488, .050), cot_em=(.788, .298, .074), ded=(-.5, .85, 0), **chao)),
            (62, dict(U=(-.8, .3, -.3), dobra=35, mao=(.648, .488, .046), cot_em=(.788, .298, .072), ded=(-.5, .85, 0), **chao)), (65, None)])}
    M, rel = c.acao(C, entra=3, sai=-1, chao=.040, chao_pano=10, quieto=60, tetos=dict(sec_lenco=20, sec_saia_F1=70, sec_saia_T1=40, sec_saia_E1=40, sec_saia_D1=40), lat=(-60, 90), largo="LR", solto=np.array([110., 14, 80]), saia=dict(
        mole=A.suave(43, 55, q), lado=36, freia=58, k=dict(toca=100000., chao=160000., lim_d=.20, lim_e=(-1., .6), desl=50., escala_armado=.5),
        veste=(8 * A.suave(8, 12, q) * (1 - .75 * A.suave(18, 24, q)) + 16 * A.suave(33, 38, q) * (1 - .7 * A.suave(45, 50, q))) * (1 - .75 * A.suave(56, 63, q))))
    foice_deita(c, M, A.suave(16, 21, q))
    if "SEM_PANO" not in os.environ:
        saia_cai(c, M, C)
    lenco_deita(c, M, C.curva((1, 0), (22, 0), (29, .85), (43, .85), (48, .75), (55, .9), (65, .9)))
    return M, rel


SAIA1 = ["saia_de_baixo"]
FICHA = A.Ficha(
    slug="constanca-gil", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=.0148, minimo=PZ.MINIMO, pega=pega, prona=.5, parado=PARADO, vel=VEL,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": cortar, "hit": apanhar, "alert": avistar, "death": morrer, "work-loop": ceifar},
    saia=dict(cima=[f"sec_saia_{k}1" for k in "FTED"], baixo=[f"sec_saia_{k}2" for k in "FTED"], pano=["saia_de_baixo", "saia_presa"], pernas=["meia_E", "meia_D", "sapato_E", "sapato_D"], coxa=.080, joelho=.058, quadril=.10, folga=.014),
    obst={"Head": ("cabeca", "lenco", "chapeu"), "Spine2": ("vestido_corpo", "vestido_gola"), "Spine1": ("vestido_corpo",), "Hips": ("vestido_corpo", "saia_presa", "cinto")}, obst_alto={"Spine2": ("vestido_corpo",), "Spine1": ("vestido_corpo",)},
    r_alto=.056, r_ante=.044, r_mao=.040, montado=montado, polegares={"Right": (-40, -60, 45)},
    op={"Right": dict(torce=60, dobra=36, lat=(10, 60)), "Left": dict(torce=60, dobra=36, lat=(4, 55))},
    grupos=lambda: [
        A.Grupo([A.Painel(f"sec_saia_{k}1", PZ.EIXOS[f"sec_saia_{k}1"], PZ.TETO[f"sec_saia_{k}1"], w=9.5, lado=5, coxa=x, copia=.5, piso=22 if k == "F" else 0) for k, x in (("F", None), ("T", None), ("E", "Left"), ("D", "Right"))], SAIA1, ["meia_E", "meia_D"], .002),
        A.Grupo([A.Painel(f"sec_saia_{k}2", PZ.EIXOS[f"sec_saia_{k}2"], PZ.TETO[f"sec_saia_{k}2"], w=8.5, lado=6, volta=True) for k in "FTED"], SAIA1, ["meia_E", "meia_D"], .008, alav=.06),
        A.Grupo([A.Painel("sec_lenco", (0, 1), 60, w=9.0, z=.28, lado=20)], ["lenco_queda"], ["vestido_corpo", "vestido_gola"], .003, alav=.03, minimo_w=.5)],
    brisa=lambda T: np.c_[onda(T, (1, .5, .1), (3, .3, .4)), onda(T, (1, .4, 0), (2, .3, .2)), np.zeros(T)],
    sem_mao=lambda n, T: {"Left": np.ones(T), "Right": (np.arange(T) >= 2) * 1.0 if n == "death" else np.zeros(T)},
    quadro={"attack": (2.5, (0, -.35, .92)), "work-loop": (2.4, (0, -.30, .82)), "alert": (2.4, (0, -.20, .95)), "death": (2.4, (.12, -.05, .62))},
    poses_rig=[("idle-loop", 1), ("walk-loop", 5), ("run-loop", 4), ("attack", 8), ("attack", 12), ("attack", 16), ("alert", 12), ("death", 65)],
    medir=dict(apoios=dict(pe_D=(["sapato_D"], ["RightFoot", "RightToeBase"], 1, 9), pe_E=(["sapato_E"], ["LeftFoot", "LeftToeBase"], 1, 15), joelho_D=(["meia_D"], ["RightLeg"], 15, 29), joelho_E=(["meia_E"], ["LeftLeg"], 21, 39), mao_E=(["mao_E"], ["LeftHand"], 32, 40)),
               arma=["foice"], pano=["saia_de_baixo", "saia_avesso", "saia_presa", "presa_avesso", "saia_aba", "remendo", "lenco_queda", "cinto", "forro"], mao={"Left": ["mao_E", "dedais"], "Right": ["mao_D"]},
               sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               corpo_todo=["cabeca", "lenco", "lenco_queda", "chapeu", "mao_E", "mao_D", "camisa_E", "camisa_D", "manga_E", "manga_D", "rolo_E", "rolo_D", "punho_E", "punho_D", "vestido_corpo", "vestido_gola", "saia_de_baixo", "saia_presa", "saia_aba", "meia_E", "meia_D", "sapato_E", "sapato_D", "cinto", "dedais"],
               pares={"braco_vestido": (["mao_E", "mao_D", "punho_E", "punho_D"], ["vestido_corpo"]), "braco_saia": (["mao_E", "mao_D"], ["saia_presa"])},
               cobre={"perna_saia": (["meia_E", "meia_D"], ["saia_de_baixo"]), "baixo_presa": (["saia_de_baixo"], ["saia_presa"], .60)}))

if __name__ == "__main__":
    A.principal(FICHA, sys.argv[1:])
