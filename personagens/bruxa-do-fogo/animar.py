"""As ações da Bruxa do Fogo, sem arma.

    python3 personagens/bruxa-do-fogo/animar.py provar SAIDA.glb [ação ...]   # esqueleto e clipes, para ver em animacoes/previa.js
    ... animar.py medir [ação ...] [--pesado] [--cheia]                        # chão, pés, punhos, cabeça, pano na perna, gola, trança
    ... animar.py exportar                                                     # grava acoes/bruxa_acoes.glb e .fbx (só esqueleto e clipes) e bruxa_efeitos.json
    ... animar.py juntar [ficheiro.glb ...]                                    # mete as ações nos .glb e .fbx vestidos, cheio e leve
"""
import argparse
import json
import math
import pathlib
import sys

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import numpy as np  # noqa: E402
from scipy.spatial.transform import Rotation  # noqa: E402

from scipy.interpolate import PchipInterpolator  # noqa: E402

import mexer as X  # noqa: E402
import solto  # noqa: E402
from mexer import A, MAO, Acao, suave  # noqa: E402

ORDEM = ("idle-loop", "walk-loop", "run-loop", "attack_1", "cast", "dash", "hit", "death")
SAIDA = AQUI / "acoes" / "bruxa_acoes.glb"
_feitas = {}


def acao(n):
    if n not in _feitas:
        _feitas[n] = FAZ[n]()
    return _feitas[n]


def mist(a, b, f):
    return MAO[a] * (1 - f) + MAO[b] * f


# ---------------------------------------------------------------- parada
PUNHO_D, COT_D = A(-.385, -.270, 1.110), A(-.55, .60, -.58)            # mão da chama: aberta, à frente e ao lado, abaixo do ombro
DED_D, PALMA_D = A(-.40, -.72, .22), A(.02, -.16, .98)
ANCA_E = dict(do="bacia", punho=(.250, -.045, .118), cot=(.80, .60, -.05), ded=(-.55, -.72, -.42), palma=(-.80, .55, -.05))   # as costas dos dedos no cinto


def idle():
    """Peso na anca esquerda, perna direita solta pela racha, queixo alto. A mão direita sustenta a chama e os dedos brincam com ela, um atrás do outro."""
    n = 97
    a = Acao("idle-loop", n, True)
    o = lambda f, am, h=1: [(q, np.asarray(am, float) * math.sin(2 * math.pi * (h * (q - 1) / (n - 1) - f))) for q in range(1, n - 1, 8)]  # noqa: E731
    s = lambda b, *os: [(k[0], np.asarray(b, float) + sum(x[i][1] for x in os)) for i, k in enumerate(os[0])]  # noqa: E731
    onda = []                                                          # os dedos passam a chama do mindinho ao indicador, duas vezes por ciclo
    for q in range(1, n - 1, 6):
        v = MAO["garra"].copy()
        for i in range(4):
            f = math.sin(2 * math.pi * (2 * (q - 1) / (n - 1) + i * .13))
            v[i * 3:i * 3 + 3] += np.array([9, 9, 5]) * f
        v[13] += 5 * math.sin(2 * math.pi * (2 * (q - 1) / (n - 1) - .2))
        onda.append((q, v))
    a.poe(bacia=s((.052, .012, .962), o(.0, (.012, .003, 0)), o(.12, (0, 0, .003), 2)), bgiro=s((1, -6, 10), o(.02, (0, -1.0, 1.2))),
          coluna=s((-3, 8.5, -12), o(.10, (-1.7, 1.0, -1.0))), cab=s((-7, 1.5, 3), o(.24, (.9, .6, 4.0)), o(.05, (.7, 0, .8), 2)),
          ombro_E=s((-4, 1), o(.12, (-1.2, 1.4))), ombro_D=s((3, -1), o(.13, (-1.2, 1.4))), dedos_D=onda, dedos_E=MAO["anca"],
          pe_E=(.085, .085), pe_D=(-.155, -.115), ponta_E=20, ponta_D=24, joelho_E=(.20, -1, 0), joelho_D=(-.34, -1, 0), tomba_D=0)
    K = []
    for q in (1, 25, 49, 73):
        f = 2 * math.pi * (q - 1) / 96
        K.append((q, dict(punho=PUNHO_D + A(.012 * math.cos(f), .010 * math.sin(f), .013 * math.sin(f - .9)), cot=COT_D, ded=DED_D + A(.10 * math.sin(f), 0, .06 * math.cos(f)), palma=PALMA_D + A(.08 * math.sin(f + .6), 0, 0))))
    a.braco("Right", K)
    a.braco("Left", [(q, ANCA_E) for q in (1, 25, 49, 73)])
    return solto.balanca(a.feita())


# ---------------------------------------------------------------- andar e correr
def passada(a, L, q0, dura, y0, x, voo, bate=-14, sai=30, descola=.52, ponta=12, joelho=.16):
    """Um pé: pousa no quadro q0, fica `dura` quadros no chão a recuar à velocidade da ação e volta pelo ar.
    voo: [(fração do voo, y, altura, inclinação da sola)]. O apoio roda do calcanhar para a bola do pé."""
    T, d = a.n - 1, a.vel / X.FPS
    k = 1 if L == "E" else -1
    fim, ar = q0 + dura, T - dura
    v = lambda q: (q - 1) % T + 1  # noqa: E731
    pe, alto, tomba, dedo = [], [], [], []
    for i in range(int(dura) + 1):
        pe.append((v(q0 + i), (k * x, y0 + d * i), "m"))
    if dura % 1:
        pe.append((v(fim), (k * x, y0 + d * dura), "m"))
    pe[0], pe[-1] = (*pe[0][:2], "l"), (*pe[-1][:2], "m")
    alto += [(v(q0), 0, "p"), (v(q0 + dura * .5), 0, "p"), (v(fim), 0, "p")]
    tomba += [(v(q0), bate), (v(q0 + min(4, dura * .22)), 0, "p"), (v(q0 + dura * descola), 0, "p"), (v(fim), sai, "m")]
    dedo += [(v(q0), 1, "p"), (v(fim), 1, "p"), (v(fim + ar * .4), .15, "p")]
    for f, y, z, t in voo:
        q = fim + ar * f
        pe.append((v(q), (k * (x + .015 * math.sin(math.pi * f)), y)))
        alto.append((v(q), z))
        tomba.append((v(q), t))
    a.poe(**{"pe_" + L: pe, "alto_" + L: alto, "tomba_" + L: tomba, "dedao_" + L: dedo, "ponta_" + L: ponta, "joelho_" + L: (k * joelho, -1, 0)})


def _par(q0s, chaves, espelho):
    """Chaves de meia passada, repetidas do outro lado com os sinais de `espelho`."""
    out = []
    for i, q0 in enumerate(q0s):
        for t, v, *m in chaves:
            out.append((q0 + t, np.asarray(v, float) * (np.asarray(espelho, float) if i else 1), *m))
    return out


def walk():
    """Passada segura, de anca: o pé pousa quase na linha do outro, o calcanhar primeiro, e a coxa sai pela racha. Pousam: D no 1, E no 19."""
    a = Acao("walk-loop", 37, True, .60)
    voo = [(.20, .185, .030, 36), (.52, -.02, .062, 18), (.82, -.232, .042, -12)]
    passada(a, "D", 1, 23, -.225, .070, voo, bate=-15, sai=32, ponta=9, joelho=.10)
    passada(a, "E", 19, 23, -.225, .070, voo, bate=-15, sai=32, ponta=9, joelho=.10)
    a.poe(bacia=_par((1, 19), [(0, (.0, -.01, .950)), (4, (-.028, .0, .936), "p"), (11, (-.036, -.008, .966), "p")], (-1, 1, 1)),
          bgiro=_par((1, 19), [(0, (1, 0, 10)), (5, (1.5, 6.5, 6)), (11, (0, 5.0, 0)), (15, (.5, .5, -6))], (1, -1, -1)),
          coluna=_par((1, 19), [(0, (-2, 0, -17), "p"), (5, (0, -7.5, -10)), (11, (-3, -5.5, 0))], (1, -1, -1)),
          cab=_par((1, 19), [(1, (-5, .5, -1.5)), (6, (-3.6, 1.6, -1)), (13, (-6, .6, .8))], (1, -1, -1)),
          ombro_E=[(1, (5, -1)), (6, (4, -2)), (19, (-7, 0)), (24, (-5, -2))], ombro_D=[(1, (-3, 0)), (6, (-2, -2)), (19, (6, 0)), (24, (5, -2))],
          dedos_D=[(2, mist("garra", "concha", .15)), (12, mist("garra", "concha", .4)), (22, mist("garra", "concha", .05)), (30, mist("garra", "concha", .3))], dedos_E=[(5, MAO["solta"]), (22, mist("solta", "concha", .5))])
    c = dict(cot=(-.62, .62, -.48), ded=(-.42, -.80, .22), palma=(.05, -.16, .98))
    a.braco("Right", [(2.5, dict(c, punho=(-.395, -.175, 1.045))), (11.5, dict(c, punho=(-.375, -.235, 1.080))), (20.5, dict(c, punho=(-.345, -.300, 1.090))), (29.5, dict(c, punho=(-.375, -.235, 1.070)))])
    a.braco("Left", [(2.5, dict(punho=(.300, -.255, 1.010), cot=(.75, .60, -.30), ded=(-.05, -.92, -.36), palma=(-.95, .02, -.30))), (11.5, dict(punho=(.355, -.045, .945), cot=(.72, .68, -.10), ded=(.10, -.60, -.80), palma=(-.92, .05, -.30))),
                     (21, dict(punho=(.355, .130, .965), cot=(.62, .78, .05), ded=(.16, -.20, -.96), palma=(-.85, .40, -.25))), (30, dict(punho=(.355, -.030, .950), cot=(.72, .68, -.10), ded=(.10, -.60, -.80), palma=(-.92, .05, -.30)))])
    return solto.balanca(a.feita())


def run():
    """Corre inclinada para o alvo: a chama vai baixa e recolhida ao lado, o braço esquerdo corta o ar dobrado, a saia fica para trás. Pousam: D no 1, E no 11."""
    a = Acao("run-loop", 21, True, 2.40)
    voo = [(.15, .435, .045, 62), (.42, .14, .150, 60), (.68, -.20, .115, 10), (.90, -.335, .035, -8)]
    passada(a, "D", 1, 8.2, -.290, .065, voo, bate=-7, sai=46, descola=.40, ponta=5, joelho=.06)
    passada(a, "E", 11, 8.2, -.290, .065, voo, bate=-7, sai=46, descola=.40, ponta=5, joelho=.06)
    a.poe(bacia=_par((1, 11), [(0, (-.004, -.03, .905)), (2.8, (-.018, .0, .872), "p"), (8, (-.010, -.035, .945), "p")], (-1, 1, 1)),
          bgiro=_par((1, 11), [(0, (12, 0, 12)), (2.5, (14, 5, 7)), (6, (11, 2, -5)), (8.5, (10, 0, -11))], (1, -1, -1)),
          coluna=_par((1, 11), [(.5, (9, 0, -27), "p"), (3.4, (12, -5, -15)), (7, (7, -1, 5))], (1, -1, -1)),
          cab=_par((1, 11), [(1, (6, 0, -1.5)), (4, (8, 1.4, -1)), (8.5, (4, .5, 1))], (1, -1, -1)),
          ombro_E=[(1.3, (14, 2)), (6, (2, 0)), (11.3, (-13, 2)), (16, (0, 0))], ombro_D=[(1.3, (-8, 1)), (6, (0, -1)), (11.3, (12, 0)), (16, (2, -1))],
          dedos_E=mist("solta", "punho", .55), dedos_D=[(1, mist("concha", "garra", .2)), (11, mist("concha", "garra", .5))])
    c = dict(cot=(-.60, .78, -.10), ded=(-.42, -.84, .15), palma=(.12, .02, .98))
    a.braco("Right", [(1.8, dict(c, punho=(-.400, -.085, .990))), (6.8, dict(c, punho=(-.390, -.215, 1.025))), (11.8, dict(c, punho=(-.345, -.375, 1.070))), (16.8, dict(c, punho=(-.390, -.215, 1.025)))])
    a.braco("Left", [(1.8, dict(punho=(.190, -.470, 1.165), cot=(.78, .20, -.60), ded=(-.42, -.62, .66), palma=(-.85, .10, -.45))), (6.8, dict(punho=(.330, -.245, 1.000), cot=(.74, .66, -.20), ded=(-.08, -.98, -.10), palma=(-.97, .05, -.15))),
                     (11.8, dict(punho=(.360, .060, .985), cot=(.52, .84, .25), ded=(.02, -.60, -.80), palma=(-.95, .10, -.20))), (16.8, dict(punho=(.330, -.245, 1.000), cot=(.74, .66, -.20), ded=(-.08, -.98, -.10), palma=(-.97, .05, -.15)))])
    return solto.balanca(a.feita())


# ---------------------------------------------------------------- golpes
def golpe(nome, n):
    """Ação que nasce do parado. Devolve (ação, r): r(canal) = valor dele no quadro 1 do parado."""
    p = acao("idle-loop")
    a = Acao(nome, n)
    r = lambda k: p.v(k, 1)  # noqa: E731
    for k in p.c:
        if k[-3:] != "Arm" and k[-5:] != "Punho":
            a.c[k] = X.Curva([(1, r(k))])
    return a, r


def bracos(a, dir_, esq):
    p = acao("idle-loop")
    for l, K in (("Right", dir_), ("Left", esq)):
        z = dict(L=(p.v(l + "Arm", 1), p.v(l + "Punho", 1)))
        a.braco(l, [(1, z), *K, (a.n, z)])


def ida_e_volta(a, **k):
    """Canais com o valor do parado nas duas pontas; as chaves do meio são SOMADAS a ele (`cab`, `dedos_*`: valor absoluto)."""
    p = acao("idle-loop")
    for c, K in k.items():
        r = p.v(c, 1)
        ab = c in ("cab", "dedos_E", "dedos_D")
        a.poe(**{c: [(1, r), *[(q, np.asarray(v, float) + (0 if ab else r), *m) for q, v, *m in K], (a.n, r)]})


def passos(a, L, *ps, alto=.045):
    """ps: (levanta, pousa, (dx, dy) contado do parado[, altura]). O pé está quieto fora desses quadros."""
    r = acao("idle-loop").v("pe_" + L, 1)
    pe, al, to = [(1, r, "p")], [(1, 0, "p")], [(.5, 0, "p")]
    de = r
    for q0, q1, d, *h in ps:
        h = h[0] if h else alto
        ate = r + np.asarray(d, float)
        frente = -1 if ate[1] < de[1] else 1
        pe += [(q0, de, "p"), (q0 + (q1 - q0) * .5, de + (ate - de) * .56), (q1, ate, "p")]
        al += [(q0, 0, "p"), (q0 + (q1 - q0) * .5, h, "p"), (q1, 0, "p")]
        to += [(max(1, q0 - 1), 0, "p"), (q0 + (q1 - q0) * .2, 16 if frente < 0 else -4), (q0 + (q1 - q0) * .8, -9 if frente < 0 else 14), (q1 + (.7 if frente < 0 else 1.6), 0, "p")]
        de = ate
    a.poe(**{"pe_" + L: pe, "alto_" + L: al, "tomba_" + L: to})


def attack_1():
    """Arremessa o fogo. Recolhe a chama à anca com a bacia e os ombros a rodar para a direita; o pé direito entra, a bacia abre, o tronco vem atrás dela
    e o braço chicoteia por fora, com a mão a abrir no fim. O braço esquerdo aponta e depois puxa para trás."""
    a, r = golpe("attack_1", 30)
    ida_e_volta(a, bacia=[(2.4, (.004, .035, -.035)), (4.6, (.0, .065, -.070), "p"), (8.5, (-.035, -.17, -.095)), (11.2, (-.03, -.25, -.135), "p"), (15, (-.03, -.24, -.125)), (22, (-.01, -.05, -.03)), (26, (0, 0, -.006))],
                bgiro=[(2.4, (1, 2, -22)), (4.4, (2, 5, -42), "p"), (7, (5, 3, -6)), (9, (8, 4, 18)), (11.4, (9, 5, 28), "p"), (15.5, (8, 4, 24)), (22, (3, 1, 8)), (26, (0, 0, 0))],
                coluna=[(2.8, (2, -2, -10)), (5.2, (1, -6, -26), "p"), (7.4, (3, -8, -8)), (9.2, (13, -13, 24)), (11.8, (17, -14, 34), "p"), (16, (14, -12, 29)), (22, (6, -4, 12)), (26, (0, 0, 2))],
                cab=[(4, (-3, 0, -2)), (8.5, (1, 0, 3)), (12, (5, 0, 5)), (16.5, (3, 0, 4)), (24, (-6, 1, 3))],
                ombro_D=[(2.8, (-4, 0)), (5.6, (-16, 4), "p"), (8.5, (12, 6)), (11, (20, 0), "p"), (17, (14, -1)), (24, (2, 0))], ombro_E=[(4.8, (14, 2), "p"), (10, (-14, 2), "p"), (17, (-8, 1)), (24, (0, 0))],
                dedos_D=[(3, mist("garra", "concha", .7)), (5.4, mist("concha", "punho", .35), "p"), (7.4, mist("concha", "punho", .2)), (8.7, MAO["aberta"], "p"), (15, MAO["aberta"], "p"), (21, MAO["solta"]), (26, mist("garra", "solta", .2))],
                dedos_E=[(4.6, mist("aberta", "solta", .4)), (9.5, mist("punho", "solta", .25)), (17, mist("punho", "solta", .3)), (25, MAO["anca"])])
    bracos(a, [(2.4, dict(punho=(-.385, -.110, 1.040), cot=(-.45, .85, -.25), ded=(-.45, -.80, .05), palma=(.10, -.05, .98))),
               (4.8, dict(punho=(-.235, .200, 1.010), cot=(-.35, .90, .10), ded=(-.55, -.55, -.25), palma=(.45, -.10, .88)), "p"),
               (6.4, dict(punho=(-.460, .150, 1.170), cot=(-.60, .55, -.55), ded=(-.80, .20, .45), palma=(.05, -.70, .70))),
               (7.5, dict(punho=(-.565, -.185, 1.330), cot=(-.65, .30, -.70), ded=(-.70, .05, .70), palma=(.15, -.90, .35))),
               (8.5, dict(punho=(-.260, -.700, 1.370), cot=(-.75, .25, -.60), ded=(-.25, -.55, .78), palma=(.12, -.84, -.50)), "m"),
               (10, dict(punho=(.000, -.860, 1.250), cot=(-.75, .25, -.60), ded=(.10, -.92, .30), palma=(.15, -.30, -.94))),
               (12, dict(punho=(.120, -.870, 1.240), cot=(-.75, .20, -.60), ded=(.42, -.88, -.10), palma=(.0, -.05, -1)), "p"),
               (15.5, dict(punho=(.100, -.850, 1.170), cot=(-.75, .20, -.60), ded=(.40, -.88, -.12), palma=(.0, -.05, -1))),
               (20.5, dict(punho=(-.235, -.490, 1.060), cot=(-.70, .35, -.60), ded=(-.10, -.98, -.08), palma=(.55, .0, -.80))),
               (25, dict(punho=(-.375, -.320, 1.085), cot=(-.60, .55, -.58), ded=(-.36, -.80, .12), palma=(.45, -.10, .88)))],
           [(2.4, dict(punho=(.240, -.330, 1.120), cot=(.80, .35, -.45), ded=(-.30, -.92, .10), palma=(-.60, .10, -.78))),
            (4.8, dict(punho=(.020, -.480, 1.300), cot=(.75, .05, -.65), mao=(8, -16, 4)), "p"),
            (6.4, dict(punho=(.100, -.480, 1.270), cot=(.75, .10, -.65), mao=(14, -10, 4))),
            (9.6, dict(punho=(.330, -.110, 1.075), cot=(.45, .88, .05), mao=(70, 6, 0)), "p"),
            (16, dict(punho=(.330, -.120, 1.065), cot=(.50, .85, .0), mao=(66, 6, 0))),
            (23, dict(ANCA_E, punho=(.285, -.075, .130)))])
    passos(a, "D", (2.2, 7.4, (.02, -.33)), (18.5, 25.5, (0, 0), .035))
    a.poe(tomba_E=[(1, 0, "p"), (6, 0, "p"), (9, 22), (11.5, 34, "p"), (16, 31), (22, 0, "p")], ponta_D=[(1, 24, "p"), (2.4, 24, "p"), (7, 8, "p"), (18.5, 8, "p"), (25, 24, "p")],
          joelho_E=[(1, r("joelho_E"), "p"), (10, (.08, -1, 0), "p"), (17, (.08, -1, 0), "p"), (25, r("joelho_E"), "p")])
    return solto.balanca(a.feita(acao("idle-loop")), acao("idle-loop"))


def cast():
    """Magia forte. Junta o fogo com as duas mãos ao ventre, ergue-o acima da cabeça em pontas de pés e crava a palma direita no chão: o pé esquerdo entra à frente,
    o joelho direito dobra até ao chão e o corpo cai todo em cima da mão."""
    a, r = golpe("cast", 43)
    ida_e_volta(a, bacia=[(3, (-.015, .02, -.035)), (6, (-.045, .035, -.065), "p"), (11, (-.055, .03, .012), "p"), (13.2, (-.055, .015, .010)), (15.4, (-.045, -.06, -.24)), (17.5, (-.045, -.10, -.572), "c"), (19.5, (-.045, -.105, -.572), "p"), (25.5, (-.045, -.10, -.570), "p"), (31, (-.03, -.04, -.26)), (37, (-.01, .0, -.03))],
                bgiro=[(3.4, (4, 4, -4)), (6.4, (6, 6, -8), "p"), (11.4, (-6, 6, -10), "p"), (13.4, (-5, 6, -10)), (15.4, (16, 4, 0)), (17.5, (18, -14, 8), "c"), (20, (19, -15, 8), "p"), (25.5, (18, -15, 8), "p"), (31, (17, 1, 6)), (37, (2, 1, 0))],
                coluna=[(3.6, (10, -4, 6)), (7, (15, -8, 12), "p"), (12, (-14, -9, 10), "p"), (13.8, (-13, -9, 9)), (15.6, (18, -10, 14)), (17.5, (58, -32, 8), "c"), (20, (54, -33, 7)), (25.5, (52, -33, 7), "p"), (31.5, (16, -8, 14)), (37.5, (1, -1, 3))],
                cab=[(5, (8, 0, 0)), (11, (-24, 0, 0), "p"), (13.4, (-22, 0, 0)), (17.4, (34, 0, 8), "p"), (20.4, (2, 0, 14), "p"), (26, (0, 0, 12), "p"), (33, (2, 0, 2)), (38, (-6, 1, 3))],
                ombro_D=[(6, (10, 0)), (11.4, (2, 18), "p"), (13.6, (2, 18)), (17.4, (16, -18), "p"), (26, (16, -18), "p"), (34, (2, 0))], ombro_E=[(6, (12, 0)), (11.4, (4, 17), "p"), (13.6, (4, 17)), (17.6, (-8, 8), "p"), (26, (-6, 6), "p"), (34, (0, 0))],
                dedos_D=[(5, MAO["concha"]), (12, mist("concha", "aberta", .4)), (15.4, mist("aberta", "chapa", .5)), (17.4, MAO["chapa"], "p"), (26, MAO["chapa"], "p"), (32, MAO["solta"]), (38, mist("garra", "solta", .2))],
                dedos_E=[(5, MAO["concha"]), (12, mist("concha", "aberta", .4)), (17.5, MAO["aberta"], "p"), (25, mist("aberta", "solta", .4)), (34, MAO["solta"]), (39, MAO["anca"])])
    bracos(a, [(3, dict(punho=(-.300, -.330, 1.040), cot=(-.75, .40, -.50), ded=(.10, -.95, .10), palma=(.55, .0, .83))),
               (6.4, dict(punho=(-.150, -.330, 1.020), cot=(-.85, .30, -.40), ded=(.45, -.85, .05), palma=(.45, .10, .88)), "p"),
               (9, dict(punho=(-.180, -.350, 1.420), cot=(-.90, .05, -.40), ded=(.20, -.60, .75), palma=(.75, .35, .30))),
               (11.8, dict(punho=(-.215, -.060, 1.790), cot=(-.95, -.10, .0), ded=(.05, -.10, .99), palma=(.85, -.40, .0)), "p"),
               (13.4, dict(punho=(-.215, -.040, 1.795), cot=(-.95, -.10, .0), ded=(.05, .0, .99), palma=(.75, -.60, .0)), "p"),
               (15.4, dict(punho=(-.250, -.500, 1.400), cot=(-.90, .10, -.30), ded=(.0, -.60, .75), palma=(.10, -.75, -.65))),
               (17.5, dict(punho=(-.200, -.500, .062), cot=(-.80, .55, .25), ded=(-.15, -.99, .0), palma=(0, 0, -1)), "c"),
               (25.5, dict(punho=(-.200, -.500, .062), cot=(-.80, .55, .25), ded=(-.15, -.99, .0), palma=(0, 0, -1)), "p"),
               (31, dict(punho=(-.330, -.480, .640), cot=(-.75, .60, -.10), ded=(-.15, -.80, -.50), palma=(.45, .25, -.80))),
               (37, dict(punho=(-.390, -.310, 1.030), cot=(-.58, .60, -.55), ded=(-.36, -.85, .0), palma=(.55, -.05, .80)))],
           [(3, dict(punho=(.260, -.290, 1.080), cot=(.85, .35, -.40), ded=(-.45, -.85, -.10), palma=(-.65, .15, .55))),
            (6.4, dict(punho=(.120, -.350, 1.050), cot=(.85, .30, -.40), ded=(-.60, -.75, .05), palma=(-.45, .10, .88)), "p"),
            (9, dict(punho=(.150, -.360, 1.430), cot=(.90, .05, -.40), ded=(-.20, -.60, .75), palma=(-.75, .35, .30))),
            (11.8, dict(punho=(.110, -.080, 1.800), cot=(.95, -.10, .0), ded=(-.05, -.10, .99), palma=(-.85, -.40, .0)), "p"),
            (13.4, dict(punho=(.110, -.060, 1.800), cot=(.95, -.10, .0), ded=(-.05, .0, .99), palma=(-.75, -.60, .0)), "p"),
            (15.4, dict(punho=(.330, -.350, 1.440), cot=(.85, .20, -.40), ded=(.35, -.60, .70), palma=(.0, -.75, -.60))),
            (17.6, dict(punho=(.500, -.140, .830), cot=(.60, .70, .30), ded=(.85, -.20, .25), palma=(.10, -.25, -.95)), "p"),
            (25.5, dict(punho=(.480, -.170, .810), cot=(.60, .70, .30), ded=(.85, -.30, .10), palma=(.05, -.20, -.95)), "p"),
            (31.5, dict(punho=(.380, -.170, .900), cot=(.75, .65, -.05), ded=(.10, -.80, -.45), palma=(-.75, .15, -.60))),
            (37.5, dict(ANCA_E, punho=(.290, -.070, .125)))])
    a.poe(fixa_D=[(1, 0, "p"), (15.6, 0, "p"), (17.5, 1, "p"), (25.5, 1, "p"), (28.5, 0, "p"), (43, 0)], fixa_em=(-.200, -.500, .062))
    a.poe(livre=[(1, 0, "p"), (14, 0, "p"), (17, 1, "p"), (26, 1, "p"), (32, 0, "p"), (43, 0)], nuca=[(1, (0, 0, 0)), (17, (-2, 0, 4), "p"), (20.4, (-20, 0, 8), "p"), (26, (-20, 0, 7), "p"), (33, (-12, 0, 4))])   # a mão bate e só depois ela ergue os olhos
    a.pende_tranca = 15.4, 19.8, 26.5, 34, 21                          # com o tronco deitado, a trança escorrega para o lado do pescoço
    a.fixa_mao = (-.15, -.99, .0), (0, 0, -1)
    passos(a, "D", (4.4, 10.4, (.015, .29), .05), (30, 38, (0, 0), .05))
    passos(a, "E", (12.4, 16.6, (.05, -.40), .07), (27.5, 34.5, (0, 0), .05))
    a.poe(tomba_D=[(1, 0, "p"), (4, 0, "p"), (5.5, -5), (9, 24), (12, 34, "p"), (14, 40), (17.5, 68, "p"), (25.5, 68, "p"), (30, 44), (34, -6), (38.6, 0, "p")], dedao_D=[(1, 1, "p"), (43, 1, "p")],
          tomba_E=[(1, 0, "p"), (8, 0, "p"), (11.4, 14, "p"), (12.4, 16), (14.5, -8), (16.8, 0, "p"), (27, 0, "p"), (29, -5), (32.5, 16), (36, 0, "p")],
          ponta_D=[(1, 24, "p"), (10, 10, "p"), (30, 10, "p"), (38, 24, "p")], ponta_E=[(1, 20, "p"), (12.4, 20, "p"), (16.5, 12, "p"), (27.5, 12, "p"), (34, 20, "p")],
          joelho_D=[(1, r("joelho_D"), "p"), (11, (-.10, -1, 0), "p"), (30, (-.10, -1, 0), "p"), (38, r("joelho_D"), "p")], joelho_E=[(1, r("joelho_E"), "p"), (17, (.34, -1, 0), "p"), (27, (.34, -1, 0), "p"), (36, r("joelho_E"), "p")])
    return solto.balanca(a.feita(acao("idle-loop")), acao("idle-loop"))


# ---------------------------------------------------------------- investida, pancada, morte
def dash():
    """Investida: cai para a frente, baixa e comprida, e desliza numa rajada de fogo. O ombro esquerdo abre caminho; a chama vai atrás, rente ao chão. Os pés só tocam o chão antes do 4 e depois do 14."""
    a, r = golpe("dash", 25)
    ida_e_volta(a, bacia=[(2.8, (-.02, -.02, -.13)), (5, (-.04, -.12, -.215), "p"), (12, (-.04, -.15, -.21), "p"), (15.5, (-.05, -.10, -.20), "p"), (20, (-.01, -.03, -.06))],
                bgiro=[(2.8, (8, 4, -18)), (5, (13, 5, -34), "p"), (12.5, (12, 5, -33), "p"), (16, (6, 4, -22)), (21, (1, 0, -4))],
                coluna=[(3, (12, -3, -4)), (5.4, (35, -4, -10), "p"), (12.5, (33, -4, -10), "p"), (16.5, (9, -2, -6)), (21.5, (1, 0, 0))],
                cab=[(4, (8, 0, -2)), (12, (7, 0, -2)), (17, (0, 0, 0)), (22, (-6, 1, 3))],
                ombro_E=[(4.5, (16, 4), "p"), (12, (16, 4), "p"), (17, (5, 2))], ombro_D=[(5, (-14, 0), "p"), (12, (-14, 0), "p"), (18, (-4, 0))],
                dedos_D=[(4, mist("concha", "garra", .5)), (13, mist("concha", "garra", .3)), (20, MAO["garra"])], dedos_E=[(4, mist("aberta", "solta", .3)), (13, mist("aberta", "solta", .3)), (18, MAO["solta"]), (23, MAO["anca"])])
    bracos(a, [(2.8, dict(punho=(-.420, .020, 1.000), cot=(-.50, .80, -.20), ded=(-.55, -.60, -.35), palma=(-.10, -.40, .90))),
               (5.2, dict(punho=(-.470, .085, .900), cot=(-.60, .55, .55), mao=(105, 10, 0)), "p"),
               (12, dict(punho=(-.475, .065, .885), cot=(-.60, .55, .55), mao=(105, 10, 0)), "p"),
               (16.5, dict(punho=(-.510, -.030, .910), cot=(-.55, .75, .0), ded=(-.70, -.35, -.35), palma=(-.10, -.30, .92))),
               (21, dict(punho=(-.420, -.250, 1.050), cot=(-.55, .65, -.50), ded=(-.45, -.75, .10), palma=(.05, -.20, .97)))],
           [(2.8, dict(punho=(.200, -.390, 1.050), cot=(.85, .30, -.35), ded=(-.45, -.85, .10), palma=(-.40, -.20, -.88))),
            (5, dict(punho=(-.020, -.735, .960), cot=(.80, -.10, -.55), mao=(5, -22, 5)), "p"),
            (12, dict(punho=(-.030, -.750, .950), cot=(.80, -.10, -.55), mao=(5, -22, 5)), "p"),
            (16.5, dict(punho=(.200, -.450, .930), cot=(.80, .30, -.45), ded=(-.30, -.90, .0), palma=(-.60, .0, -.75))), (21.5, dict(ANCA_E, punho=(.290, -.080, .125)))])
    e, d = r("pe_E"), r("pe_D")
    a.poe(pe_D=[(1, d, "p"), (1.8, d, "p"), (4.8, (-.13, -.47), "p"), (12, (-.13, -.49), "p"), (14, (-.135, -.43), "p"), (17.6, (-.135, -.43), "p"), (22.6, d, "p")],
          alto_D=[(1, 0, "p"), (1.8, 0, "p"), (4.2, .05, "p"), (11, .025), (14.2, 0, "p"), (17.4, 0, "p"), (18.6, .026), (20.2, .04, "p"), (22.8, 0, "p")],
          tomba_D=[(1, 0, "p"), (1.8, 0, "p"), (4.4, -6), (11, -10), (14, -10), (15.6, 0, "p"), (17.4, 0, "p"), (19.5, 12), (23, 0, "p")],
          pe_E=[(1, e, "p"), (4, e, "p"), (6.4, (.10, .40), "p"), (10.6, (.10, .39), "p"), (15, e, "p")],
          alto_E=[(1, 0, "p"), (3.7, 0, "p"), (4.5, .010), (6, .035), (11, .05), (13, .05), (15.1, 0, "p")],
          tomba_E=[(1, 0, "p"), (2, 8), (3.7, 42), (6, 58, "p"), (11, 54), (14, 14), (16, 0, "p")], dedao_E=[(1, 1), (3.7, 1, "p"), (6, .3, "p"), (12, .3, "p"), (15, 1, "p")],
          joelho_D=[(1, r("joelho_D"), "p"), (5, (-.10, -1, 0), "p"), (13, (-.10, -1, 0), "p"), (22, r("joelho_D"), "p")], joelho_E=[(1, r("joelho_E"), "p"), (5, (.14, -1, -.2), "p"), (12, (.14, -1, -.2), "p"), (17, r("joelho_E"), "p")],
          vento=[(1, 0), (3, .5), (5, 5, "p"), (13, 4.6, "p"), (16, 0, "p"), (25, 0)])
    return solto.balanca(a.feita(acao("idle-loop"), entra=2.2), acao("idle-loop"), sai=8)


def hit():
    """Pancada seca no peito: o tronco cede e fecha-se, a chama encolhe na mão, e ela endireita-se logo."""
    a, r = golpe("hit", 16)
    ida_e_volta(a, bacia=[(2.5, (-.01, .085, -.035)), (4.6, (-.015, .115, -.075), "p"), (9.5, (-.005, .05, -.03))],
                bgiro=[(2.5, (-7, 2, -10), "p"), (5.4, (6, 1, -8)), (10, (1, 0, -1))],
                coluna=[(2.6, (-13, 2, -12), "p"), (5.8, (17, -5, -6), "p"), (11, (3, 0, -1))],
                cab=[(2.8, (-13, 3, -6), "p"), (5.6, (12, 0, -4), "p"), (10, (0, 1, 2))],
                ombro_E=[(2.7, (-6, 5), "p"), (6, (14, 2), "p"), (12, (1, 0))], ombro_D=[(2.8, (-8, 6), "p"), (6, (10, 2), "p"), (12, (1, 0))],
                dedos_D=[(2.8, mist("aberta", "garra", .3)), (6, mist("concha", "punho", .3)), (11, MAO["garra"])], dedos_E=[(2.8, MAO["aberta"]), (6, mist("solta", "punho", .4)), (12, MAO["anca"])])
    bracos(a, [(3, dict(punho=(-.385, -.130, 1.130), cot=(-.65, .60, -.45), ded=(-.60, -.55, .45), palma=(.0, -.40, .90)), "p"), (6.4, dict(punho=(-.300, -.300, 1.050), cot=(-.70, .55, -.45), ded=(-.10, -.90, .20), palma=(.35, .0, .92)), "p"),
               (11, dict(punho=(-.370, -.290, 1.085), cot=(-.58, .60, -.56), ded=(-.36, -.76, .20), palma=(.10, -.12, .98)))],
           [(3, dict(punho=(.330, -.170, 1.080), cot=(.75, .60, -.25), ded=(-.10, -.92, .30), palma=(-.80, .10, -.50)), "p"), (6.2, dict(punho=(.150, -.275, 1.110), cot=(.85, .35, -.40), ded=(-.70, -.62, .15), palma=(-.55, .70, -.30)), "p"),
            (11.5, dict(ANCA_E, punho=(.285, -.085, .125)))])
    passos(a, "E", (1.2, 4.2, (.01, .17), .03), (7.6, 13, (0, 0), .035))
    return solto.balanca(a.feita(acao("idle-loop"), entra=1.2, sai=6), acao("idle-loop"), sai=7)


# Deitada sobre o ombro direito, a mão que ardia aberta diante do rosto. Pose achada por procura: anca, coxas, braço, cabeça e mãos no chão, sem se cruzarem.
_g = lambda *p: X.quat(np.linalg.multi_dot([X.giro(e, v) for e, v in p]) if len(p) > 1 else X.giro(*p[0]))  # noqa: E731
_x, _y, _z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
DEITADA = json.loads((AQUI / "deitada.json").read_text())
ANCA_NO_CHAO = 59.
# as chaves da `death` contam-se num relógio próprio, com mais 5 quadros a olhar para a mão do que o clipe: (quadro do clipe, quadro das chaves)
RELOGIO = PchipInterpolator((1, 12, 22, 25.5, 30.5, 34, 91), (1, 12, 22, 27, 35.5, 39, 96))


def _deitada():
    v = {k: float(x) for k, x in DEITADA.items()}
    j = lambda *n: A(*[v[k] for k in n])  # noqa: E731
    return dict(bgiro=j("bx", "by", "yaw"), coluna=j("c1", "c2", "c3"), nuca=j("n1", "n2", "n3"), pfk_E=j("Ef", "Ea", "Er", "Ej", "Ep"), pfk_D=j("Df", "Da", "Dr", "Dj", "Dp"), ombro_E=j("oE1", "oE2"), ombro_D=j("oD1", "oD2"),
                Right=dict(L=(_g((_y, v["Ry"]), (_z, v["Rz"]), (_x, v["Rx"])), j("Rc", "Rt", "Rd", "Rv"))), Left=dict(L=(_g((_z, v["Lz"]), (_y, v["Ly"]), (_x, v["Lx"])), A(v["Lc"], v["Lt"], v["Ld"], 0))))


def death():
    """Leva a pancada e recua; dobra-se sobre a barriga. Traz a mão à frente da cara e tenta reacendê-la: pega à primeira, mal pega à segunda, e fica a vê-la minguar.
    Os joelhos cedem, um e depois o outro. Tomba para a anca direita (`apaga`), o tronco vai atrás, a cabeça é a última a chegar; a mão fica aberta no chão, diante do rosto."""
    a, r = golpe("death", 91)
    D = _deitada()
    z = lambda k, t0, t1, *mais: [(t0, D[k], "c"), *mais, (t1, D[k], "p"), (91, D[k])]  # noqa: E731
    fim = A(-.40, -.12, .2)
    # tomba de lado, à volta do joelho direito: devagar a sair do prumo, depressa a chegar; a anca bate, depois o ombro, e só então rola para o que é a pose final
    LADO = A(-6, -66, 14)
    QUEDA = ((50, 0), (53, .04), (56, .14), (58.5, .31), (61, .62), (63, .92))
    rola = lambda f: Rotation.from_matrix(X.euler(LADO) @ X.parcial(X.euler(LADO).T @ X.euler(D["bgiro"]), f)).as_euler("xyz", degrees=True)  # noqa: E731
    a.poe(bacia=[(1, r("bacia")), (3.4, (.045, .105, .930)), (6, (.03, .15, .895)), (10, (.015, .17, .850), "p"), (16, (.010, .175, .900)), (20, (.005, .170, .915), "p"), (27, (.0, .160, .905)), (33, (-.005, .135, .880)), (37, (-.02, .06, .800)), (41, (-.045, -.07, .640)),
                 (45, (-.035, -.20, .500), "c"), (49, (-.030, -.215, .505), "p"), (53, (-.050, -.215, .50)), (56, (-.095, -.21, .48)), (59, (-.19, -.20, .40)), (61.5, (-.30, -.185, .27)), (63.5, (-.365, -.17, .18)), (70, fim, "p"), (91, fim)],
          bgiro=[(1, r("bgiro")), (3.4, (-8, -3, 2)), (9, (9, -2, 4), "p"), (20, (3, -2, 2), "p"), (33, (6, -1, 1)), (41, (10, 6, -4)), (45, (4, 2, -2)), *[(q, LADO * f) for q, f in QUEDA], (64.5, rola(.10)), (67, rola(.45)), (70, rola(.84)), (74, rola(.96)), (83, D["bgiro"], "p"), (96, D["bgiro"])],
          coluna=[(1, r("coluna")), (3.6, (-17, 1, -16), "p"), (9.5, (27, -4, -6), "p"), (16, (15, -5, -6)), (20, (7, -5, -5), "p"), (24, (12, -5, -6)), (28, (9, -5, -6), "p"), (35, (18, -5, -7)), (41, (22, -8, -2)), (45.5, (29, -4, -4)), (49.5, (20, -3, -5), "p"), (54, (24, 2, -2)), (59, (20, 14, 0)), (62, (14, 14, 4)), (65, (8, 14, 14)), (69, (6, 4, 34)), (73, (5, -20, 52)), (78, D["coluna"], "p"), (96, D["coluna"])],
          cab=[(1, r("cab")), (3.2, (-22, 3, -2)), (8, (24, 0, 0), "p"), (15, (20, -2, -6)), (20, (10, -4, -8), "p"), (28, (15, -4, -9)), (36, (27, -4, -11)), (45.5, (34, -4, -8)), (52, (30, -5, -10)), (57, (24, -12, -10)), (91, (24, -12, -10))],
          livre=[(1, 0, "p"), (52, 0, "p"), (62, 1, "p"), (91, 1)], nuca=[(1, (9, 0, 0)), (55, (9, 3, 0)), (61, (6, 9, 6)), (65, (4, 2, 0)), (68, (7, -8, -6)), (74, A(*D["nuca"]) + (0, 2, 3)), (86, D["nuca"], "p"), (96, D["nuca"])],
          ombro_E=[(1, r("ombro_E")), (3.4, (-8, 6)), (9, (16, 0)), (45, (14, -3)), (56, (10, 0)), (70, D["ombro_E"], "p"), (91, D["ombro_E"])], ombro_D=[(1, r("ombro_D")), (3.4, (-10, 6)), (12, (8, 0)), (20, (12, 2)), (45, (10, -4)), (57, (12, -2)), (64, D["ombro_D"], "p"), (91, D["ombro_D"])],
          dedos_D=[(1, r("dedos_D")), (3.2, MAO["aberta"]), (9, mist("concha", "punho", .3)), (15.5, MAO["concha"]), (18, mist("concha", "punho", .6), "p"), (19.6, mist("aberta", "garra", .3), "p"), (23, MAO["garra"]), (25.4, mist("concha", "punho", .5), "p"), (27, mist("aberta", "garra", .4), "p"), (33, mist("garra", "concha", .4)), (45, MAO["concha"]), (52, mist("concha", "solta", .5)), (62, MAO["solta"]), (72, mist("solta", "morta", .5)), (86, MAO["morta"], "p"), (96, MAO["morta"])],
          dedos_E=[(1, r("dedos_E")), (3.2, MAO["aberta"]), (9, mist("solta", "concha", .5)), (50, mist("solta", "concha", .3)), (68, MAO["morta"], "p"), (91, MAO["morta"])],
          fk=[(1, 0, "p"), (45, 0, "p"), (50, 1, "p"), (91, 1)], assenta=[(1, 0, "p"), (43, 0, "p"), (46, 1, "p"), (91, 1)],
          pfk_E=[(1, (18, 7, 6, 122, -30), "p"), (51, (18, 7, 6, 122, -30), "p"), (55, (22, 6, 6, 132, 0)), (60, (32, 2, 6, 110, 34)), (63.5, (38, -2, 6, 102, 24)), (69.5, (44, -10, 0, 82, 20)), (76, D["pfk_E"], "p"), (91, D["pfk_E"])],
          pfk_D=[(1, (18, 6, 8, 122, -30), "p"), (51, (18, 6, 8, 122, -30), "p"), (55, (22, 0, 6, 134, 0)), (59.5, (27, -14, 5, 120, 30)), (63.5, (34, -27, 2, 104, 30)), (72, D["pfk_D"], "p"), (91, D["pfk_D"])])
    passos(a, "E", (1.4, 5, (.0, .20), .035))                          # dois passos atrás; as pontas dos pés ficam lá até os joelhos baterem
    passos(a, "D", (5, 10, (.02, .30), .04))
    a.poe(tomba_E=[(1, 0, "p"), (2.4, 14), (5, 14), (7, 0, "p"), (33, 0, "p"), (38, 24), (42, 56), (45, 74, "p"), (91, 74)], tomba_D=[(1, 0, "p"), (5, 0, "p"), (6.5, 12), (10, 12), (12, 0, "p"), (30, 0, "p"), (36, 26), (40, 56), (43.5, 74, "p"), (91, 74)],
          dedao_E=[(1, 1, "p"), (38, 1, "p"), (45, .7, "p"), (91, .7)], dedao_D=[(1, 1, "p"), (36, 1, "p"), (43, .7, "p"), (91, .7)], ponta_E=[(1, 20, "p"), (40, 14), (45, 8, "p"), (91, 8)], ponta_D=[(1, 24, "p"), (10, 14, "p"), (45, 6, "p"), (91, 6)],
          joelho_D=[(1, r("joelho_D"), "p"), (12, (-.20, -1, 0), "p"), (44, (-.10, -1, 0), "p"), (91, (-.10, -1, 0))], joelho_E=[(1, r("joelho_E"), "p"), (44, (.12, -1, 0), "p"), (91, (.12, -1, 0))])
    ver = dict(cot=(-.62, .25, -.75), ded=(.30, -.62, .55), palma=(.12, .45, .88))   # a palma virada para a cara
    ventre = dict(do="bacia", punho=(.115, -.205, .150), cot=(.80, .10, -.60), ded=(-.92, -.36, .02), palma=(-.30, .93, .0))
    solta = dict(do="peito", cot=(.75, .55, -.35), mao=(25, 0, -5))     # larga a barriga e abre-se por fora do corpo
    K = {"Right": [(3.2, dict(punho=(-.430, -.060, 1.190), cot=(-.65, .60, -.40), ded=(-.60, -.50, .50), palma=(.0, -.40, .90))), (9, dict(punho=(-.300, -.200, .900), cot=(-.65, .60, -.45), ded=(-.05, -.90, -.10), palma=(.45, .0, .88))),
                   (15.5, dict(ver, punho=(-.185, -.265, 1.115))), (19.6, dict(ver, punho=(-.180, -.315, 1.195)), "p"), (25.4, dict(ver, punho=(-.175, -.285, 1.140))), (27.2, dict(ver, punho=(-.175, -.310, 1.175)), "p"), (35, dict(ver, punho=(-.170, -.300, 1.060))),
                   (41, dict(ver, punho=(-.200, -.420, .830))), (45.4, dict(ver, punho=(-.180, -.540, .625))), (49.5, dict(ver, punho=(-.170, -.555, .670)), "p"), (54, dict(ver, punho=(-.190, -.560, .600))),
                   (66, D["Right"], "p"), (91, D["Right"])],
         "Left": [(3.2, dict(punho=(.400, -.080, 1.120), cot=(.70, .60, -.25), ded=(.10, -.92, .30), palma=(-.80, .10, -.50))), (8, ventre, "p"), (30, ventre), (45, ventre), (54, ventre, "p"), (58.5, dict(solta, punho=(.300, -.330, -.330))), (62.5, dict(solta, punho=(.430, -.200, -.300))), (67, dict(solta, punho=(.440, -.030, -.310))), (74, D["Left"], "p"), (91, D["Left"])]}
    p = acao("idle-loop")
    for l in ("Left", "Right", "Left", "Right"):                       # duas vezes: o corpo só sabe a que altura pousa depois de ter braços
        a.braco(l, [(1, dict(L=(p.v(l + "Arm", 1), p.v(l + "Punho", 1)))), *K[l]])
    a.contas = a.contas[len(a.contas) // 2:]
    a.feita(p, entra=1.4, sai=0, tempos=RELOGIO(np.arange(1, 92)))
    a.q = np.arange(1, 92, dtype=float)
    a.assente_saia = (57, 69, [[DEITADA[f"S{k}{i}"] for i in range(3)] for k in solto.PANOS])
    return solto.balanca(a, p, sai=0)


FAZ = {"idle-loop": idle, "walk-loop": walk, "run-loop": run, "attack_1": attack_1, "cast": cast, "dash": dash, "hit": hit, "death": death}


# ---------------------------------------------------------------- efeitos, em segundos (secções 7 e 8 do design)
S = lambda q: round((q - 1) / X.FPS, 4)  # noqa: E731
EFEITOS = {"idle-loop": dict(mao=[[0, 1], [.8, .9], [1.6, 1], [2.4, .92], [3.2, 1]], pes=[[0, .45]]),
           "walk-loop": dict(vel=.60, mao=[[0, .85], [.6, .95], [1.2, .85]], pes=[[0, 1]], passos=[[S(1), "D"], [S(19), "E"]]),
           "run-loop": dict(vel=2.40, mao=[[0, .6]], pes=[[0, 1.15]], passos=[[S(1), "D"], [S(11), "E"]]),
           "attack_1": dict(mao=[[0, 1], [S(4.8), .55], [S(7.5), .8], [S(8.5), 1], [S(8.7), 0], [S(20), 0], [S(27.5), 1]], pes=[[0, .45], [S(4), 1], [S(16), .9], [S(27), .45]], bolas=[dict(t=S(8.5), dir=[.0, -1, 0], vel=12)]),
           "cast": dict(mao=[[0, 1], [S(6), .7], [S(12), 1.35], [S(17.5), 1.1], [S(18), 0], [S(33), 0], [S(40.5), 1]], pes=[[0, .45], [S(5), .8], [S(17.5), 1.2], [S(28), .8], [S(40), .45]], onda=[dict(t=S(17.5), dura=.7, em=[-.2, -.5], raio=1.6, alto=.55)]),
           "dash": dict(mao=[[0, 1], [S(4), .6], [S(14), .6], [S(23), 1]], pes=[[0, .45], [S(3), 1.2], [S(5), 1.6], [S(13), 1.5], [S(20), .45]], passos=[[S(3.7), "E"], [S(14.2), "D"]]),
           "hit": dict(mao=[[0, 1], [S(3), .3], [S(6), .4], [S(13.5), 1]], pes=[[0, .45]]),
           "death": dict(apaga=S(ANCA_NO_CHAO), mao=[[0, 1], [S(3), .3], [S(9), .18], [S(18.6), .14], [S(20), .75], [S(23), .30], [S(24.9), .2], [S(25.8), .42], [S(29), .22], [S(40), .15], [S(ANCA_NO_CHAO), .12], [S(ANCA_NO_CHAO + 9), 0]],
                         pes=[[0, .45], [S(4), .7], [S(20), .5], [S(ANCA_NO_CHAO + 12), .5], [S(ANCA_NO_CHAO + 24), 0]], emissao=[[0, 1], [S(ANCA_NO_CHAO + 24), 1], [S(ANCA_NO_CHAO + 54), 0]])}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("que", choices=["provar", "medir", "exportar", "juntar"])
    p.add_argument("nomes", nargs="*")
    p.add_argument("--pesado", action="store_true")
    p.add_argument("--cheia", action="store_true")
    a = p.parse_args()
    ordem = [n for n in ORDEM if n in FAZ]
    if a.que == "medir":
        import medir_acoes as medir
        for n in a.nomes or ordem:
            x = acao(n)
            print(f"== {n}", "" if not x.ciclo else f"fecho dos soltos {x.fecho:.2f} graus")
            for l, q, c in x.contas:
                if c["erro"] > 12 or c["falta"] > .004:
                    print(f"   {l[0]} q{q}: mão a {c['erro']:.0f} graus do pedido, faltam {c['falta'] * 1000:.0f} mm; tor {c['tor']:.0f} dob {c['dobra']:.0f} dev {c['desvio']:.0f}")
            for k, v in medir.corpo(x, a.pesado, "cheia" if a.cheia else None).items():
                print("  ", k, v)
    elif a.que == "provar":
        grava(a.nomes[0], a.nomes[1:] or ordem)
        efeitos(pathlib.Path(a.nomes[0]).with_suffix(".json"))
    elif a.que == "exportar":
        SAIDA.parent.mkdir(exist_ok=True)
        X.Glb(X.GLBS / "bruxa-do-fogo_leve.glb").so_esqueleto().com_acoes(_clipes(ordem) + [c for c in clipes_de(SAIDA) if c[0] not in ordem]).grava(SAIDA)   # as com arma são de animar_armas.py
        efeitos(SAIDA.with_name("bruxa_efeitos.json"))
        import para_fbx
        para_fbx.grava(AQUI / "bruxa-do-fogo_leve.fbx", SAIDA.with_suffix(".fbx"), SAIDA, malha=False)
    else:
        juntar(a.nomes or [AQUI / "bruxa-do-fogo.glb", AQUI / "bruxa-do-fogo_leve.glb"])


def efeitos(arq):
    outras = {n: e for n, e in json.loads(arq.read_text())["acoes"].items() if n not in ORDEM} if arq.exists() else {}
    arq.write_text(json.dumps(dict(unidade="segundos desde o início da ação; força de 0 a 1; pontos em metros, frente = -Y, z para cima", acoes={n: EFEITOS[n] for n in ORDEM if n in EFEITOS} | outras), ensure_ascii=False, indent=1) + "\n")


def _clipes(nomes):
    return [(n, (acao(n).q - 1) / X.FPS, *X.locais(acao(n).P)) for n in nomes]


def grava(arq, nomes):
    """Só esqueleto e clipes."""
    X.Glb(X.GLBS / "bruxa-do-fogo_leve.glb").so_esqueleto().com_acoes(_clipes(nomes)).grava(arq)


def clipes_de(de):
    """As ações de um .glb, no formato de `Glb.com_acoes`."""
    if not pathlib.Path(de).exists():
        return []
    g = X.Glb(de)
    nos = [x["name"] for x in g.j["nodes"]]
    C = []
    for an in g.j["animations"]:
        T, R, t = {}, {}, None
        for c in an["channels"]:
            s = an["samplers"][c["sampler"]]
            q, v = g.ler(s["input"]), g.ler(s["output"])
            t = q if t is None or len(q) > len(t) else t
            (T if c["target"]["path"] == "translation" else R)[nos[c["target"]["node"]]] = v
        for D in (T, R):
            for k, v in D.items():
                if len(v) == 2:
                    D[k] = np.repeat(v[:1], len(t), 0)
        C.append((an["name"], t, T, R))
    return C


def juntar(ficheiros, de=SAIDA):
    """Copia as ações do ficheiro separado para dentro de .glb com o mesmo esqueleto, e do .fbx do mesmo nome ao lado. Malha, pesos e imagens ficam como estavam;
    correr outra vez troca as ações antigas."""
    C = clipes_de(de)
    import para_fbx
    for f in map(pathlib.Path, ficheiros):
        X.Glb(f).com_acoes(C).grava(f)
        if f.with_suffix(".fbx").exists():
            para_fbx.grava(f.with_suffix(".fbx"), f.with_suffix(".fbx"), de)


if __name__ == "__main__":
    main()
