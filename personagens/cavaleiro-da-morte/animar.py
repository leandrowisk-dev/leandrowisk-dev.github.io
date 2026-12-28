"""As ações do Cavaleiro da Morte, postura de uma mão.

    python3 personagens/cavaleiro-da-morte/animar.py provar SAIDA.glb [ação ...]   # esqueleto e clipes, para ver em animacoes/previa.js
    ... animar.py medir [ação ...] [--pesado]                                       # chão, pés, punhos, cabeça, espada, malha contra malha
    ... animar.py exportar                                                          # grava acoes/cavaleiro_acoes.glb e .fbx (só esqueleto e clipes)
    ... animar.py juntar [ficheiro.glb ...]                                         # mete as ações dentro dos .glb vestidos e dos .fbx ao lado (sem nomes: a cheia e a leve)
O motor está em `mexer.py`, o que balança em `balanco.py`, as contas em `medir.py`. Quadro q = (q - 1) / 30 s; frente = -Y."""
import argparse
import math
import pathlib
import sys

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import numpy as np  # noqa: E402

import balanco  # noqa: E402
import mexer as X  # noqa: E402
from mexer import A, Acao, suave  # noqa: E402

ORDEM = ("idle-loop", "walk-loop", "run-loop", "attack_1", "attack_2", "attack_3", "dash", "hit", "death",
         "idle_2h-loop", "walk_2h-loop", "run_2h-loop", "attack_1_2h", "attack_2_2h", "attack_3_2h", "spear_1", "spear_2", "dash_2h", "hit_2h", "death_2h")
SAIDA = AQUI / "acoes" / "cavaleiro_acoes.glb"
_feitas = {}


def acao(n):
    if n not in _feitas:
        _feitas[n] = FAZ[n]()
    return _feitas[n]


# ---------------------------------------------------------------- parado
PEGA0, LAM0, COT0 = A(-.51, -.255, 1.10), A(-.72, -.48, .50), A(-.90, .30, -.20)
ESC0, FACE0, COT_E0 = A(.30, -.42, 1.17), A(.30, -.94, .12), A(.75, .35, -.55)  # escudo em guarda: meio, face, cotovelo


def idle():
    """Peso na perna direita, peito aberto, a espada para fora. Um fôlego; o peso cede e volta; a ponta da espada desenha um oito miúdo."""
    n = 97
    a = Acao("idle-loop", n, True)
    o = lambda f, am, h=1: [(q, np.asarray(am, float) * math.sin(2 * math.pi * (h * (q - 1) / (n - 1) - f))) for q in range(1, n - 1, 8)]  # noqa: E731
    s = lambda b, *os: [(k[0], np.asarray(b, float) + sum(x[i][1] for x in os)) for i, k in enumerate(os[0])]  # noqa: E731
    a.poe(bacia=s((-.045, 0, 1.150), o(.0, (.010, .004, 0)), o(.12, (0, 0, .004), 2)), bgiro=s((-3, 5, 9), o(.02, (0, 1.0, .8))),
          coluna=s((2, -9, -12), o(.10, (-1.9, .8, -.9))), cab=s((0, -2.5, 1), o(.24, (.9, .5, 2.4)), o(.05, (.5, 0, .8), 2)),
          ombro_E=s((2, -2), o(.12, (-1.5, 1.6))), ombro_D=s((4, -4), o(.13, (-1.5, 1.5))), dedos_E=[(1, .35), (40, .42), (70, .30)])
    K = []
    for q in (1, 25, 49, 73):
        f = 2 * math.pi * (q - 1) / 96
        K.append((q, dict(pega=PEGA0 + A(.006 * math.cos(f), .006 * math.sin(f), .010 * math.sin(f - .9)), lamina=LAM0 + A(0, .030 * math.cos(f), .045 * math.sin(f - 1.3)), cot=COT0, chapa=(.57, 0, .82))))
    a.braco("Right", K)
    a.braco("Left", [(q, dict(escudo=ESC0 + A(.004 * math.cos(f), .006 * math.sin(f), .010 * math.sin(f - .8)), face=FACE0, cot=COT_E0)) for q in (1, 25, 49, 73) for f in [2 * math.pi * (q - 1) / 96]])
    return balanco.balanca(a.feita())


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
    """Passo de quem não tem pressa: o calcanhar crava, o corpo cai em cima do pé e só depois sobe. Pousam: D no 1, E no 19."""
    a = Acao("walk-loop", 37, True, .60)
    voo = [(.22, .200, .030, 38), (.55, -.03, .065, 16), (.84, -.265, .040, -12)]
    passada(a, "D", 1, 23.5, -.258, .150, voo, ponta=16)
    passada(a, "E", 19, 23.5, -.258, .150, voo, ponta=14)
    a.poe(bacia=_par((1, 19), [(0, (-.004, -.01, 1.130)), (4, (-.030, .0, 1.112), "p"), (11, (-.034, -.012, 1.152), "p")], (-1, 1, 1)),
          bgiro=_par((1, 19), [(0, (0, 0, 7)), (4, (1.2, 4.2, 5)), (10, (-1, 2.5, 0)), (14, (-.5, -.5, -4))], (1, -1, -1)),
          coluna=_par((1, 19), [(0, (1.5, 0, -13), "p"), (4.5, (4.6, -4.4, -10)), (11, (0, -2.4, 0))], (1, -1, -1)),
          cab=_par((1, 19), [(1, (1.5, .4, -1.5)), (6, (4.0, 1.6, -1)), (13, (.5, .6, .8))], (1, -1, -1)),
          ombro_E=[(1, (5, -1)), (6, (4, -4)), (19, (-6, 0)), (24, (-5, -3.5))], ombro_D=[(1, (-3, 0)), (6, (-3, -4)), (19, (6, -1)), (24, (5, -4))], dedos_E=[(4, .6), (22, .6)])
    a.braco("Right", [(2.5, dict(pega=A(-.55, -.17, 1.085), lamina=(-.76, -.42, .49), cot=COT0, chapa=(.57, 0, .82))), (11, dict(pega=A(-.545, -.245, 1.12), lamina=(-.73, -.47, .49), cot=COT0, chapa=(.57, 0, .82))),
                      (20.5, dict(pega=A(-.505, -.335, 1.11), lamina=(-.69, -.54, .48), cot=COT0, chapa=(.57, 0, .82))), (29, dict(pega=A(-.52, -.24, 1.115), lamina=(-.73, -.46, .52), cot=COT0, chapa=(.57, 0, .82)))])
    a.braco("Left", [(2.5, dict(escudo=(.29, -.45, 1.165), face=(.34, -.93, .14), cot=COT_E0)), (12, dict(escudo=(.31, -.42, 1.175), face=(.38, -.92, .08), cot=COT_E0)),
                     (21, dict(escudo=(.33, -.39, 1.15), face=(.34, -.93, .14), cot=COT_E0)), (30, dict(escudo=(.31, -.42, 1.175), face=(.30, -.95, .08), cot=COT_E0))])
    return balanco.balanca(a.feita())


def run():
    """Carga: tronco à frente, cabeça levantada, passada comprida e quase sem voo. Pousam: D no 1, E no 13."""
    a = Acao("run-loop", 25, True, 2.40)
    voo = [(.16, .50, .035, 62), (.42, .20, .120, 58), (.68, -.22, .120, 14), (.90, -.43, .040, -12)]
    passada(a, "D", 1, 10.4, -.385, .115, voo, bate=-9, sai=46, descola=.42, ponta=9, joelho=.10)
    passada(a, "E", 13, 10.4, -.385, .115, voo, bate=-9, sai=46, descola=.42, ponta=9, joelho=.10)
    a.poe(bacia=_par((1, 13), [(0, (-.006, -.02, 1.052)), (3.4, (-.022, .0, 1.012), "p"), (9.6, (-.014, -.03, 1.078), "p")], (-1, 1, 1)),
          bgiro=_par((1, 13), [(0, (6, 0, 12)), (3, (8, 4, 7)), (7, (5, 2, -4)), (10, (4, 0, -10))], (1, -1, -1)),
          coluna=_par((1, 13), [(.6, (6, 0, -25), "p"), (4, (9, -4, -15)), (8.5, (4, -1, 4))], (1, -1, -1)),
          cab=_par((1, 13), [(1, (3, 0, -1.5)), (5, (6, 1.4, -1)), (10, (2, .5, 1))], (1, -1, -1)),
          ombro_E=[(1.5, (10, 1)), (7, (2, -3)), (13.5, (-10, 2)), (19, (0, -3))], ombro_D=[(1.5, (-7, 1)), (7, (0, -3)), (13.5, (9, 0)), (19, (2, -3))], dedos_E=1.)
    a.braco("Right", [(2, dict(pega=A(-.54, -.05, 1.10), lamina=(-.80, -.30, .46), cot=(-.7, .7, 0), chapa=(.57, 0, .82))), (8, dict(pega=A(-.51, -.22, 1.13), lamina=(-.78, -.38, .46), cot=(-.8, .5, 0), chapa=(.57, 0, .82))),
                      (14, dict(pega=A(-.46, -.36, 1.17), lamina=(-.74, -.46, .46), cot=(-.85, .35, -.1), chapa=(.57, 0, .82))), (20, dict(pega=A(-.50, -.23, 1.13), lamina=(-.78, -.38, .46), cot=(-.8, .5, 0), chapa=(.57, 0, .82)))])
    a.braco("Left", [(2, dict(escudo=(.27, -.56, 1.15), face=(.22, -.96, .16), cot=COT_E0)), (8, dict(escudo=(.30, -.52, 1.12), face=(.26, -.96, .08), cot=COT_E0)),
                     (14, dict(escudo=(.33, -.48, 1.13), face=(.30, -.94, .16), cot=COT_E0)), (20, dict(escudo=(.30, -.52, 1.12), face=(.26, -.96, .08), cot=COT_E0))])
    return balanco.balanca(a.feita())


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
    """Canais com o valor do parado nas duas pontas; as chaves do meio são SOMADAS a ele (`cab`, `dedos_E` e `vento`: valor absoluto)."""
    p = acao(getattr(a, "base", "idle-loop"))
    for c, K in k.items():
        r = p.v(c, 1)
        ab = c in ("cab", "dedos_E")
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
    """De cima e da direita para baixo à esquerda. O corpo arma e parte primeiro; a espada vem atrás, passa por ele e puxa-o: o pé direito dá um passo para o segurar."""
    a, r = golpe("attack_1", 30)
    ida_e_volta(a, bacia=[(2.6, (-.02, .035, -.04)), (4.8, (-.045, .075, -.055), "p"), (8.5, (.03, -.10, -.075)), (11.5, (.06, -.215, -.125), "p"), (15, (.055, -.21, -.115)), (21, (.02, -.09, -.05)), (26, (-.005, .0, -.012))],
                bgiro=[(2.4, (-1, 1, -15)), (4.4, (-4, 3, -26), "p"), (7.4, (5, 0, 4)), (10, (10, 2, 21)), (12, (11, 3, 25), "p"), (15.5, (9, 2, 21)), (21, (4, 1, 8)), (26, (0, 0, 0))],
                coluna=[(2.8, (-3, 4, -8)), (5.6, (-12, 8, -24), "p"), (8.5, (8, 2, 12)), (11, (19, -2, 31)), (12.6, (22, -3, 35), "p"), (16, (17, -2, 30)), (21, (3, 2, 14)), (26, (-1, 1, 3))],
                cab=[(4, (-3, 0, 1)), (8.5, (4, 0, 4)), (12, (9, 0, 15)), (16.5, (6, 0, 12)), (24, (0, 0, 2))],
                ombro_D=[(2.8, (2, 2)), (6.2, (-12, 17), "p"), (8.5, (10, 6)), (12, (22, -5), "p"), (17, (15, -4)), (24, (2, 1))], ombro_E=[(5, (12, 2)), (10.5, (-10, 4)), (17, (-6, 1))],
                dedos_E=[(4, .6), (22, .6)])
    bracos(a, [(2.6, dict(pega=(-.55, -.20, 1.10), lamina=(-.80, -.44, .38), cot=(-.8, .5, -.4))),
               (4.4, dict(pega=(-.56, -.02, 1.52), lamina=(-.62, .20, .75), cot=(-.75, .35, -.5))),
               (6.3, dict(pega=(-.49, .08, 1.80), lamina=(-.16, .72, .68), cot=(-.9, -.15, -.35)), "p"),
               (7.5, dict(pega=(-.40, -.34, 1.70), lamina=(-.30, -.22, .93), cot=(-.85, -.2, -.5))),
               (8.5, dict(pega=(-.12, -.68, 1.34), lamina=(-.02, -.92, .39), cot=(-.7, .1, -.7), gume=(.35, -.35, -.87)), "m"),
               (9.6, dict(pega=(.14, -.68, 1.03), lamina=(.52, -.80, -.30), cot=(-.7, .2, -.65), gume=(.75, .15, -.65))),
               (11.6, dict(pega=(.24, -.60, .86), lamina=(.84, -.30, -.45), cot=(-.6, .1, -.75), gume=(.45, .75, -.5)), "p"),
               (15, dict(pega=(.21, -.60, .87), lamina=(.80, -.40, -.45), cot=(-.6, .1, -.75))),
               (19.5, dict(pega=(-.15, -.64, 1.02), lamina=(.22, -.93, -.28), cot=(-.7, .2, -.65))),
               (24.5, dict(pega=(-.47, -.42, 1.09), lamina=(-.52, -.82, .16), cot=(-.85, .3, -.4)))],
           [(4.8, dict(escudo=(.24, -.47, 1.24), face=(.15, -.97, .15), cot=(.75, .2, -.6)), "p"), (9.6, dict(escudo=(.47, -.30, 1.17), face=(.68, -.72, .12), cot=(.7, .6, -.4)), "p"),
            (15.5, dict(escudo=(.47, -.34, 1.12), face=(.66, -.74, .12), cot=(.7, .6, -.4))), (22, dict(escudo=(.36, -.44, 1.13), face=(.40, -.90, .12), cot=(.7, .4, -.5)))])
    passos(a, "E", (2.6, 7.6, (.01, -.24)), (20.5, 26.5, (0, 0), .035))
    passos(a, "D", (9.6, 13, (.01, -.16), .025), (15.5, 20.5, (0, 0), .035))
    a.crina_pesada = a.placa_foge = True
    return balanco.balanca(a.feita(acao("idle-loop")), acao("idle-loop"))


def attack_2():
    """Revés. O escudo recua e o tronco fecha-se para a esquerda; a anca abre, e a espada deitada varre com o fio à frente até o arrastar para a direita."""
    a, r = golpe("attack_2", 30)
    ida_e_volta(a, bacia=[(2.6, (.025, .03, -.035)), (4.8, (.045, .045, -.055), "p"), (8.5, (-.015, -.12, -.08)), (12, (-.085, -.17, -.115), "p"), (16, (-.07, -.155, -.10)), (22, (-.015, -.04, -.035)), (26, (0, 0, -.01))],
                bgiro=[(2.4, (2, 0, 12)), (4.6, (3, 3, 22), "p"), (7.6, (4, -2, -8)), (10, (3, -3, -30)), (12.2, (2, -4, -37), "p"), (15.5, (2, -3, -33)), (22, (1, -1, -12)), (27, (0, 0, -1))],
                coluna=[(2.8, (4, 0, 15)), (5.8, (8, -3, 34), "p"), (8.5, (6, 4, 8)), (11, (5, 0, -15)), (13, (6, -2, -21), "p"), (17.5, (2, 10, -15)), (22.5, (4, 5, -4)), (27, (1, 0, 0))],
                cab=[(4, (3, 0, 2)), (6, (3, 0, 7)), (8.5, (2, 0, -2)), (12, (1, 0, -9)), (17, (1, 0, -7)), (25, (1, 0, 0))],
                ombro_D=[(5.6, (20, 0), "p"), (8.5, (10, 2)), (12, (-13, -1), "p"), (17, (-9, -3)), (24, (0, -1))], ombro_E=[(5.2, (-12, 2)), (10.5, (8, 3)), (17, (4, 1))],
                dedos_E=[(4, .6), (22, .6)])
    bracos(a, [(2.6, dict(pega=(-.36, -.42, 1.11), lamina=(-.42, -.76, .50), cot=(-.85, .1, -.5))),
               (4.2, dict(pega=(-.06, -.62, 1.15), lamina=(.45, -.72, .52), cot=(-.75, .0, -.65))),
               (6.1, dict(dob=-24, pega=(.16, -.56, 1.24), lamina=(.90, -.28, .33), cot=(-.7, -.15, -.7), gume=(-.3, -.9, 0)), "p"),
               (7.4, dict(tor=78, firme=300, pega=(-.06, -.72, 1.27), lamina=(.93, -.35, .08), cot=(-.75, -.1, -.65), gume=(-.4, -.9, 0))),
               (8.5, dict(tor=78, firme=300, pega=(-.42, -.70, 1.28), lamina=(.52, -.85, .02), cot=(-.6, .4, -.7), gume=(-.85, -.5, 0)), "m"),
               (9.6, dict(dob=-20, tor=78, firme=300, pega=(-.68, -.44, 1.28), lamina=(-.12, -.99, -.04), cot=(-.5, .5, -.7), gume=(-1, .1, 0))),
               (11.6, dict(dob=-20, tor=78, firme=300, pega=(-.74, -.05, 1.24), lamina=(-.62, -.76, -.18), cot=(-.3, .7, -.65), gume=(-.78, .62, 0)), "p"),
               (15.5, dict(dob=-6, tor=78, firme=300, pega=(-.72, -.04, 1.16), lamina=(-.66, -.66, -.36), cot=(-.3, .7, -.65))),
               (20.5, dict(dob=10, tor=78, firme=300, pega=(-.62, -.16, 1.10), lamina=(-.72, -.68, -.12), cot=(-.6, .6, -.45))),
               (25, dict(dob=20, tor=95, firme=300, pega=(-.545, -.25, 1.08), lamina=(-.76, -.53, .32), cot=(-.8, .4, -.3)))],
           [(4.8, dict(escudo=(.52, -.20, 1.12), face=(.90, -.42, .10), cot=(.5, .8, -.3)), "p"), (6.2, dict(escudo=(.52, -.22, 1.12), face=(.88, -.45, .10), cot=(.5, .8, -.3))),
            (11, dict(escudo=(.13, -.72, 1.10), face=(-.10, -.98, .10), cot=(.75, .1, -.6)), "p"), (16.5, dict(escudo=(.16, -.70, 1.08), face=(-.05, -.98, .10), cot=(.75, .1, -.6)))])
    passos(a, "D", (2.6, 7.6, (-.04, -.32)), (18.5, 26, (0, 0), .04))
    a.poe(ponta_D=[(1, 26, "p"), (3, 26, "p"), (7.4, 14, "p"), (18, 14, "p"), (26, 26, "p")], tomba_E=[(1, 0, "p"), (8, 0, "p"), (12, 20, "p"), (16, 17), (21.5, 0, "p")])
    a.crina_pesada = a.placa_foge = True
    return balanco.balanca(a.feita(acao("idle-loop")), acao("idle-loop"))


def attack_3():
    """O que acaba: o pé direito passa à frente, a espada sai de trás da cabeça, cai com o corpo todo por cima e a ponta bate no chão. Arranca-a de lá com as costas."""
    a, r = golpe("attack_3", 40)
    ida_e_volta(a, bacia=[(3.6, (-.03, .06, -.055)), (8, (-.035, .11, -.045), "p"), (11, (.0, .03, -.01)), (14.5, (.04, -.35, -.15)), (17, (.05, -.46, -.25), "p"), (21.5, (.045, -.45, -.24)), (26.5, (.03, -.30, -.15)), (33, (.0, -.05, -.04))],
                bgiro=[(3.6, (-2, 1, -20)), (7.6, (-7, 2, -32), "p"), (10.8, (-3, -2, -18)), (14.5, (11, 0, 14)), (17, (18, 0, 24), "p"), (21.5, (17, 0, 23)), (27, (6, 0, 11)), (33, (1, 0, 2))],
                coluna=[(4, (-5, 5, -10)), (9.5, (-18, 8, -16), "p"), (11.8, (-14, 5, -9)), (14.5, (10, 0, 14)), (17.2, (24, 0, 25), "p"), (22, (24, 0, 23)), (27, (6, 0, 10)), (33, (-2, 0, 1))],
                cab=[(5, (-3, 0, 0)), (10, (-6, 0, 2)), (14.5, (8, 0, 6)), (17, (14, 0, 14)), (22, (12, 0, 12)), (32, (1, 0, 2))],
                ombro_D=[(4, (4, 2)), (9.5, (-10, 20), "p"), (12, (-4, 20)), (14.5, (14, 6)), (17, (23, -6), "p"), (23, (20, -6)), (30, (3, 0))], ombro_E=[(8.5, (14, 6)), (13, (6, 4)), (17, (-12, 4), "p"), (23, (-8, 2))],
                dedos_E=[(4, .6), (22, .6)])
    bracos(a, [(3, dict(pega=(-.52, -.18, 1.13), lamina=(-.76, -.44, .47), cot=(-.85, .4, -.35))),
               (5.6, dict(pega=(-.56, .02, 1.50), lamina=(-.58, .28, .76), cot=(-.8, .35, -.5))),
               (9.4, dict(pega=(-.41, .12, 1.86), lamina=(.0, .88, .47), cot=(-.92, -.25, -.2)), "p"),
               (11.4, dict(pega=(-.40, .06, 1.88), lamina=(.04, .90, .43), cot=(-.92, -.3, -.2)), "p"),
               (13, dict(pega=(-.33, -.42, 1.86), lamina=(-.14, -.10, .98), cot=(-.85, -.35, -.4))),
               (14.5, dict(pega=(-.12, -.94, 1.24), lamina=(-.02, -.95, .24), cot=(-.75, .1, -.65), gume=(.05, -.3, -.95)), "m"),
               (15.8, dict(pega=(-.02, -.96, .90), lamina=(.08, -.92, -.38), cot=(-.75, .3, -.6), gume=(.1, .3, -.95))),
               (16.8, dict(pega=(.02, -.93, .77), lamina=(.12, -.75, -.665), cot=(-.75, .3, -.6), gume=(.1, .6, -.8)), "c"),
               (18.4, dict(pega=(.02, -.93, .78), lamina=(.12, -.75, -.67), cot=(-.75, .3, -.6)), "p"),
               (22, dict(pega=(.01, -.92, .79), lamina=(.11, -.75, -.67), cot=(-.75, .3, -.6)), "p"),
               (24.5, dict(pega=(-.17, -.95, .93), lamina=(.0, -.90, -.44), cot=(-.75, .3, -.6))),
               (27.2, dict(pega=(-.38, -.82, 1.05), lamina=(-.22, -.94, -.25), cot=(-.8, .3, -.55))),
               (30, dict(pega=(-.50, -.58, 1.05), lamina=(-.42, -.90, .0), cot=(-.85, .3, -.4))),
               (33.5, dict(pega=(-.55, -.40, 1.08), lamina=(-.62, -.72, .28), cot=(-.85, .3, -.4)))],
           [(8.5, dict(escudo=(.20, -.46, 1.30), face=(.05, -.98, .18), cot=(.75, .1, -.65)), "p"), (11, dict(escudo=(.20, -.50, 1.30), face=(.05, -.98, .18), cot=(.75, .1, -.65)), "p"), (16.2, dict(escudo=(.56, -.66, .90), face=(.50, -.85, .15), cot=(.7, .6, -.4)), "p"),
            (22, dict(escudo=(.56, -.66, .90), face=(.48, -.86, .15), cot=(.7, .6, -.4))), (30, dict(escudo=(.36, -.44, 1.12), face=(.38, -.92, .12), cot=(.7, .4, -.5)))])
    passos(a, "D", (5.5, 13.4, (-.03, -.66), .09), (25.5, 35.5, (0, 0), .05))
    passos(a, "E", )
    a.poe(ponta_D=[(1, 26, "p"), (6, 26, "p"), (13, 10, "p"), (25, 10, "p"), (35, 26, "p")], tomba_E=[(1, 0, "p"), (11, 0, "p"), (17, 34, "p"), (23, 31), (31, 0, "p")], joelho_E=[(1, (.34, -1, 0), "p"), (17, (.16, -1, 0), "p"), (31, (.34, -1, 0), "p")])
    a.crina_pesada = a.placa_foge = True
    return balanco.balanca(a.feita(acao("idle-loop"), sai=8), acao("idle-loop"))


# ---------------------------------------------------------------- investida, pancada, morte
def dash():
    """Investida: baixa o ombro esquerdo, olha por cima dele e vai rente ao chão. Os pés só tocam o chão antes do 4 e depois do 14."""
    a, r = golpe("dash", 25)
    ida_e_volta(a, bacia=[(3, (.02, -.03, -.13)), (5, (.02, -.12, -.17), "p"), (12, (.02, -.14, -.165), "p"), (15.5, (.03, -.10, -.19), "p"), (20, (.01, -.03, -.07))],
                bgiro=[(3, (6, -2, -20)), (5, (16, -4, -33), "p"), (12.5, (15, -4, -33), "p"), (16, (4, -3, -22)), (20, (0, 0, -6))],
                coluna=[(3, (8, 4, -5)), (5.5, (17, 9, -10), "p"), (12.5, (16, 9, -10), "p"), (16.5, (4, 5, -5)), (21, (0, 1, 0))],
                cab=[(4, (4, 0, 0)), (12, (4, 0, 0)), (17, (3, 0, 0))],
                ombro_E=[(4.5, (13, 7), "p"), (12, (13, 7), "p"), (17, (4, 2))], ombro_D=[(5, (-9, 2), "p"), (12, (-9, 2), "p"), (18, (-3, 0))], dedos_E=[(3, 1), (18, 1)])
    bracos(a, [(3, dict(pega=(-.58, -.13, 1.04), lamina=(-.84, -.20, .42), cot=(-.6, .75, -.1), chapa=(.57, 0, .82))),
               (5.5, dict(pega=(-.62, .17, 1.02), lamina=(-.90, .20, .34), cot=(-.4, .85, .1), chapa=(.45, -.45, .75)), "p"),
               (12, dict(pega=(-.63, .15, 1.04), lamina=(-.90, .18, .36), cot=(-.4, .85, .1), chapa=(.45, -.45, .75)), "p"),
               (17, dict(pega=(-.61, -.08, 1.02), lamina=(-.85, -.12, .46), cot=(-.6, .75, 0), chapa=(.57, 0, .82)))],
           [(3, dict(escudo=(.24, -.60, 1.08), face=(.20, -.97, .12), cot=(.75, .2, -.6))), (5, dict(escudo=(.12, -.87, 1.04), face=(.12, -.98, .16), cot=(.8, .0, -.6)), "p"),
            (12, dict(escudo=(.12, -.88, 1.05), face=(.12, -.98, .16), cot=(.8, .0, -.6)), "p"), (17, dict(escudo=(.26, -.62, 1.02), face=(.25, -.96, .12), cot=(.75, .3, -.6)))])
    e, d = r("pe_E"), r("pe_D")
    a.poe(pe_E=[(1, e, "p"), (2.2, e, "p"), (5, (.20, -.50), "p"), (12, (.20, -.52), "p"), (14, (.215, -.46), "p"), (17.6, (.215, -.46), "p"), (22.6, e, "p")],
          alto_E=[(1, 0, "p"), (2.2, 0, "p"), (4.4, .05, "p"), (11, .025), (14.2, 0, "p"), (17.2, 0, "p"), (18.6, .026), (20.2, .04, "p"), (22.8, 0, "p")],
          tomba_E=[(1, 0, "p"), (2.2, 0, "p"), (4.4, -6), (11, -9), (14, -9), (15.5, 0, "p"), (17.5, 0, "p"), (19.5, 12), (23, 0, "p")],
          pe_D=[(1, d, "p"), (4, d, "p"), (6.6, (-.15, .40), "p"), (10.6, (-.15, .38), "p"), (15, d, "p")],
          alto_D=[(1, 0, "p"), (3.5, 0, "p"), (4.4, .010), (6, .035), (11, .05), (13, .05), (15.1, 0, "p")],
          tomba_D=[(1, 0, "p"), (2, 6), (3.6, 40), (6, 54, "p"), (11, 50), (14, 14), (16, 0, "p")], dedao_D=[(1, 1), (3.6, 1, "p"), (6, .3, "p"), (12, .3, "p"), (15, 1, "p")],
          joelho_E=[(1, r("joelho_E"), "p"), (5, (.10, -1, 0), "p"), (13, (.10, -1, 0), "p"), (22, r("joelho_E"), "p")], joelho_D=[(1, r("joelho_D"), "p"), (5, (-.25, -1, -.2), "p"), (12, (-.25, -1, -.2), "p"), (17, r("joelho_D"), "p")],
          vento=[(1, 0), (3, .5), (5, 4.6, "p"), (13, 4.4, "p"), (16, 0, "p"), (25, 0)])
    return balanco.balanca(a.feita(acao("idle-loop"), entra=2.4), acao("idle-loop"), sai=9)


def hit():
    """Leva a pancada no peito e recua meio passo. O tronco cede, a cabeça quase não."""
    a, r = golpe("hit", 16)
    ida_e_volta(a, bacia=[(2.6, (-.02, .10, -.045)), (5, (-.03, .135, -.085), "p"), (9.5, (-.01, .06, -.04))],
                bgiro=[(2.6, (-9, 2, -12), "p"), (5.5, (5, 0, -7)), (10, (1, 0, -1))],
                coluna=[(2.7, (-17, 5, -15), "p"), (6, (13, 0, -6), "p"), (11, (3, 0, -1))],
                cab=[(3, (-3, 1.5, -3), "p"), (6, (4, 0, 0), "p"), (11, (2, 0, 1))],
                ombro_E=[(2.8, (-8, 6), "p"), (6.5, (6, 0), "p"), (12, (1, 0))], ombro_D=[(3, (-9, 6), "p"), (6.5, (5, 0), "p"), (12, (1, 0))], dedos_E=[(3, .1), (6, .9)])
    bracos(a, [(3.4, dict(pega=(-.565, -.08, 1.19), lamina=(-.78, -.34, .53), cot=(-.7, .6, -.1), chapa=(.57, 0, .82)), "p"), (7, dict(pega=(-.54, -.21, 1.05), lamina=(-.74, -.52, .42), cot=COT0, chapa=(.57, 0, .82)), "p"), (12, dict(pega=(-.53, -.24, 1.085), lamina=(-.73, -.49, .48), cot=COT0, chapa=(.57, 0, .82)))],
           [(3, dict(escudo=(.38, -.22, 1.16), face=(.52, -.85, .05), cot=(.7, .6, -.3)), "p"), (6.6, dict(escudo=(.24, -.46, 1.17), face=(.14, -.98, .16), cot=(.75, .2, -.6)), "p"), (12, dict(escudo=(.29, -.42, 1.16), face=(.27, -.95, .13), cot=COT_E0))])
    passos(a, "D", (1.2, 4.4, (-.03, .24), .03), (8, 13.4, (0, 0), .035))
    return balanco.balanca(a.feita(acao("idle-loop"), entra=1.2, sai=6), acao("idle-loop"), sai=8)


# Deitado sobre o ombro direito. Pose achada por procura: ombro, anca, coxa, pé, face do crânio, mão e espada no chão, sem se cruzarem.
_g = lambda *p: X.quat(np.linalg.multi_dot([X.giro(e, v) for e, v in p]) if len(p) > 1 else X.giro(*p[0]))  # noqa: E731
_x, _y, _z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
CAI = -.28
DEITADO = dict(bacia=(-.50, .20, .288), bgiro=(-38.2, -74, 49.9), coluna=(-16.3, -37.1, 57.8), nuca=(-29.2, 13.5, -57.2), pfk_E=(35.4, -14.8, 27.1, 92.3, 8.4), pfk_D=(49.2, -11.2, 2, 82.9, 12.2),
               ombro_E=(-41, -20.9), ombro_D=(26.6, -2.1),
               Right=dict(L=(_g((_y, -42.9), (_z, -32.3), (_x, -98)), A(41, -1.8, 23.7, -3.7))),
               Left=dict(L=(_g((_z, 23.5), (_y, 13.9), (_x, 96.9)), A(64.4, -9.9, 3.5, -5.7))))

# Pano e crina no fim: a manta passa por cima do braço esquerdo e do escudo, uma aba de cada lado. (de que quadro, a que quadro, giro)
ASSENTE = {"sec_manta_1": (60, 69, (-17.3, -44.7, -2.8)), "sec_manta_E1": (60, 71, (75.5, -38.3, 16.9)), "sec_manta_E2": (62, 75, (-22.8, 5.7, 7.8)),
           "sec_manta_D1": (60, 70, (70.0, 8.4, -7.1)), "sec_manta_D2": (62, 74, (20.7, 5.8, 8.5)),
           "sec_crina_1": (67, 72, (8.3, 35.2, 48.7)), "sec_crina_2": (68, 74.5, (-4.4, 0.9, -0.6))}


def death():
    """Leva o golpe, os joelhos cedem um a um, endireita-se para ficar em forma, a brasa apaga (1,6 s) e tomba para o ombro direito."""
    a, r = golpe("death", 91)
    a.crina_pesada = a.placa_foge = True
    D = DEITADO
    z = lambda k, t0, t1, *mais: [(t0, D[k], "c"), *mais, (t1, D[k], "p"), (91, D[k])]  # noqa: E731
    cai = lambda K: [(q, A(*v) + (0, CAI * float(suave(8, 24, q)), 0), *m) for q, v, *m in K]  # noqa: E731   os joelhos caem à frente dos pés, que não recuam
    a.poe(bacia=cai([(1, r("bacia")), (4, (-.05, .08, 1.11)), (9, (-.04, .04, 1.05)), (16, (-.05, -.02, .845)), (22, (-.06, -.04, .63), "c"), (29, (-.04, -.06, .64), "p"), (44, (-.03, -.04, .70), "p"), (54, (-.04, -.05, .69)), (61, (-.21, -.02, .60)), (64.5, (-.41, -.03, .45)), (68, D["bacia"], "p"), (91, D["bacia"])]),
          bgiro=[(1, r("bgiro")), (4, (-9, 2, 2)), (9, (2, 3, 4)), (16, (8, -4, 6)), (22, (12, -6, 2)), (30, (6, 0, 0), "p"), (44, (-3, 0, 0), "p"), (53, (1, -4, -2)), (60, (0, -17, 11)), (64, (-14, -42, 31)), *z("bgiro", 67.6, 75, (71, A(*D["bgiro"]) + (0, 1.2, 0), "p"))],
          coluna=[(1, r("coluna")), (4.5, (-17, -3, -20), "p"), (10, (14, -6, -8)), (17, (20, -8, -4)), (24, (30, -6, 0), "p"), (32, (22, -2, 0)), (44, (-7, 0, 2), "p"), (50, (-5, -1, 1)), (57, (12, -8, 2)), (61, (10, -16, 14)), (65, (-5, -27, 37)), *z("coluna", 69.2, 76, (72.2, A(*D["coluna"]) + (0, 1.5, 0), "p"))],
          cab=[(1, r("cab")), (5, (-6, 0, -4)), (12, (10, 0, 0)), (24, (30, -4, 2), "p"), (33, (18, 0, 0)), (44, (-8, 0, 0), "p"), (50, (-5, 0, 0)), (56, (16, -6, -2)), (91, (16, -6, -2))],
          livre=[(1, 0, "p"), (54, 0, "p"), (66, 1, "p"), (91, 1)], nuca=[(1, (0, 0, 0)), (54, (4, -4, 0)), (62, (2, 8, -14)), (66.5, (-14, 12, -38)), *z("nuca", 70.4, 77, (72.8, A(*D["nuca"]) + (0, 5, 1), "p"))],
          ombro_E=[(1, r("ombro_E")), (5, (-8, 6)), (22, (4, -6)), (44, (-8, 0), "p"), (60, (6, 0)), (70, D["ombro_E"], "p"), (91, D["ombro_E"])], ombro_D=[(1, r("ombro_D")), (5, (-8, 6)), (22, (6, -8)), (44, (-6, -2), "p"), (60, (8, 4)), (68, D["ombro_D"], "p"), (91, D["ombro_D"])],
          dedos_E=[(1, r("dedos_E")), (5, -.3), (20, .5), (40, 1), (52, .9), (66, .1), (91, .1)], placa_E=[(1, 1, "p"), (57, 1, "p"), (67, 2, "p"), (91, 2)],
          fk=[(1, 0, "p"), (22, 0, "p"), (28, 1, "p"), (91, 1)], assenta=[(1, 0, "p"), (20, 0, "p"), (24, 1, "p"), (91, 1)], deitar=[(1, 0, "p"), (56, 0, "p"), (68, 1, "p"), (91, 1)],
          pfk_E=[(1, (12, 7, 6, 110.5, -29), "p"), (28, (12, 7, 6, 110.5, -29)), (44, (5, 7, 6, 114.5, -29), "p"), (54, (9, 7, 6, 114.5, -29)), (62, (24, -2, 6, 117, -13)), (64, (26.5, -1.5, 4.5, 109, -13)), (66, (28, -4, 5, 94, -1)), (68.6, D["pfk_E"], "p"), (91, D["pfk_E"])],
          pfk_D=[(1, (12, 6, 8, 110.5, -29), "p"), (28, (12, 6, 8, 110.5, -29)), (44, (5, 6, 8, 114.5, -29), "p"), (54, (8, 6, 8, 114.5, -29)), (58, (9, 4, 9, 117, -28)), (62, (9, -8, 9, 119, -21)), (64, (5, -9, 12, 116.5, -6)), (65.4, (9, -8, 12, 113, 0)), (67.8, D["pfk_D"], "p"), (91, D["pfk_D"])])
    passos(a, "D", (1.5, 5.5, (-.01, .24), .03))                       # dois passos atrás, e as pontas dos pés ficam onde estão até os joelhos baterem
    passos(a, "E", (5.5, 11, (0, .42), .045))
    a.poe(tomba_D=[(1, 0, "p"), (7, 0, "p"), (13, 26), (18, 60), (22, 78, "p"), (91, 78)], tomba_E=[(1, 0, "p"), (5.5, 0, "p"), (7, 12), (10, 16), (13, 30), (18, 58), (24, 78, "p"), (91, 78)],
          dedao_D=[(1, 1, "p"), (14, 1, "p"), (22, .7, "p"), (91, .7)], dedao_E=[(1, 1, "p"), (14, 1, "p"), (24, .7, "p"), (91, .7)],
          joelho_D=[(1, r("joelho_D"), "p"), (20, (-.12, -1, 0), "p"), (91, (-.12, -1, 0))], joelho_E=[(1, r("joelho_E"), "p"), (20, (.14, -1, 0), "p"), (91, (.14, -1, 0))])
    p = acao("idle-loop")
    cede = lambda g, x=0: dict(L=(_g((_z, 23.5), (_y, 13.9 - g), (_x, 96.9 - x)), D["Left"]["L"][1]))  # noqa: E731   o braço esquerdo ainda g graus acima de onde pousa
    K = {"Right": [(4.5, dict(pega=(-.62, -.18, 1.22), lamina=(-.80, -.30, .52), cot=(-.7, .5, -.2))), (12, dict(pega=(-.56, -.29, .94), lamina=(-.62, -.74, .22), cot=(-.8, .5, 0))),
                   (22, dict(pega=(-.48, -.37, .56), lamina=(-.50, -.84, -.02), cot=(-.8, .5, 0))), (30, dict(pega=(-.50, -.32, .56), lamina=(-.58, -.80, .02), cot=(-.8, .5, 0))),
                   (44, dict(pega=(-.47, -.20, .74), lamina=(-.68, -.66, .28), cot=(-.8, .5, 0)), "p"), (54, dict(pega=(-.47, -.26, .64), lamina=(-.66, -.70, .20), cot=(-.8, .5, 0))), (62, dict(pega=(-.60, -.33, .50), lamina=(-.86, -.46, .20), cot=(-.8, .4, .3))), (65.5, dict(pega=(-.52, -.50, .25), lamina=(-.72, -.66, .15), cot=(-.7, .4, .5))), (69.2, D["Right"], "p"), (91, D["Right"])],
         "Left": [(4.5, dict(escudo=(.42, -.20, 1.17), face=(.65, -.76, .0), cot=(.7, .6, -.3))), (13, dict(escudo=(.30, -.46, 1.00), face=(.30, -.95, .0), cot=(.75, .3, -.6))), (23, dict(escudo=(.28, -.40, .55), face=(.20, -.97, .10), cot=(.8, .3, -.5))),
                  (32, dict(escudo=(.32, -.44, .56), face=(.25, -.96, .10), cot=(.8, .3, -.5))), (44, dict(escudo=(.35, -.28, .72), face=(.30, -.94, .14), cot=(.75, .4, -.5)), "p"), (54, dict(escudo=(.33, -.38, .68), face=(.28, -.95, .05), cot=(.75, .4, -.5))), (66.5, cede(14)), (69, cede(9, 8)), (72, cede(3.4, 2)), (76, D["Left"], "p"), (91, D["Left"])]}
    for l, c in (("Right", "pega"), ("Left", "escudo")):
        K[l] = [(q, k | ({c: cai([(q, k[c])])[0][1]} if c in k else {}), *m) for q, k, *m in K[l]]
    for l in ("Left", "Right", "Left", "Right"):                       # duas vezes: o corpo só sabe a que altura pousa depois de ter braços
        a.braco(l, [(1, dict(L=(p.v(l + "Arm", 1), p.v(l + "Punho", 1)))), *K[l]])
    a.contas = a.contas[len(a.contas) // 2:]
    a.assente = ASSENTE
    return balanco.balanca(a.feita(acao("idle-loop"), entra=1.6, sai=0), acao("idle-loop"), sai=0)


import duas_maos  # noqa: E402

FAZ = {**duas_maos.FAZ, "dash": dash, "hit": hit, "death": death, "idle-loop": idle, "walk-loop": walk, "run-loop": run, "attack_1": attack_1, "attack_2": attack_2, "attack_3": attack_3}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("que", choices=["provar", "medir", "exportar", "juntar"])
    p.add_argument("nomes", nargs="*")
    p.add_argument("--pesado", action="store_true")
    a = p.parse_args()
    if a.que == "medir":
        import medir
        for n in a.nomes or ORDEM:
            x = acao(n)
            print(f"== {n}", "" if not x.ciclo else f"fecho dos soltos {x.fecho:.2f} graus")
            for l, q, c in x.contas:
                if l == "2":                                           # duas mãos: quanto a arma cedeu à chave pedida
                    if a.pesado or c["custo"] > 2:
                        print(f"   chave q{q}: haste cedeu {c['haste']:.0f}, gume {c['gume']:.0f}, pega {c['pega'] * 1000:.0f} mm")
                    continue
                if a.pesado or c["lamina"] > 6 or c["falta"] > .004 or c["custo"] > 3:
                    print(f"   chave {l} q{q}: lâmina cedeu {c['lamina']:.0f}, falta {c['falta'] * 1000:.0f} mm, torção {c['tor']:.0f}, dobra {c['dobra']:.0f}, desvio {c['desvio']:.0f}")
            for k, v in medir.corpo(x, a.pesado).items():
                print("  ", k, v)
        return
    if a.que == "provar":
        grava(a.nomes[0], a.nomes[1:] or ORDEM)
    elif a.que == "exportar":
        SAIDA.parent.mkdir(exist_ok=True)
        grava(SAIDA, ORDEM)
        import para_fbx
        para_fbx.grava(X.GLBS / "cavaleiro-da-morte_leve.fbx", SAIDA.with_suffix(".fbx"), SAIDA, malha=False)
    else:
        juntar(a.nomes or [AQUI / "cavaleiro-da-morte.glb", AQUI / "cavaleiro-da-morte_leve.glb"])


def _clipes(nomes):
    return [(n, (acao(n).q - 1) / X.FPS, *X.locais(acao(n).P)) for n in nomes]


def grava(arq, nomes):
    """Só esqueleto e clipes."""
    X.Glb(X.GLBS / "cavaleiro-da-morte_leve.glb").so_esqueleto().com_acoes(_clipes(nomes)).grava(arq)


def juntar(ficheiros, de=SAIDA):
    """Copia as ações do ficheiro separado para dentro de .glb com o mesmo esqueleto, e do .fbx do mesmo nome ao lado. Malha, pesos e imagens ficam como estavam;
    correr outra vez troca as ações antigas."""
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
    import para_fbx
    for f in map(pathlib.Path, ficheiros):
        X.Glb(f).com_acoes(C).grava(f)
        if f.with_suffix(".fbx").exists():
            para_fbx.grava(f.with_suffix(".fbx"), f.with_suffix(".fbx"), de)


if __name__ == "__main__":
    main()
