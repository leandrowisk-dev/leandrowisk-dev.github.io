"""As ações da Bruxa do Fogo com arma: varinha (`wand`), orbe (`orb`), livro (`book`) e cajado (`2h`).

    python3 personagens/bruxa-do-fogo/animar_armas.py provar SAIDA.glb [ação ...]   # esqueleto e clipes, para ver em animacoes/previa.js
    ... animar_armas.py medir [ação ...] [--pesado]                                  # corpo, punhos, mãos na haste, arma contra o corpo, chama à cara
    ... animar_armas.py exportar                                                     # junta-as a acoes/bruxa_acoes.glb e .fbx e a bruxa_efeitos.json; as outras ficam como estão
Depois: `animar.py juntar`.

As oito ações de `animar.py` não mudam. Aqui os ciclos partem dos canais das de lá e trocam o que a arma pede; a pega está em `armas_mao.py`."""
import argparse
import functools
import hashlib
import json
import math
import os
import pathlib
import pickle
import re
import sys

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio")]

import numpy as np  # noqa: E402
from scipy.spatial.transform import Rotation  # noqa: E402

import animar as B  # noqa: E402
import armas_mao as M  # noqa: E402
import mexer as X  # noqa: E402
import solto  # noqa: E402
import varinha as V  # noqa: E402
from animar import mist  # noqa: E402
from armas_mao import AcaoArma, dedos_de  # noqa: E402
from mexer import A, MAO, Curva, giro, unit  # noqa: E402

_feitas = {}


def _guardada(n, faz):
    """Com BRUXA_CACHE=<pasta>, uma ação já feita com o mesmo código não se refaz."""
    pasta = os.environ.get("BRUXA_CACHE")
    if not pasta:
        return faz()
    src = "".join((AQUI / f).read_text() for f in ("mexer.py", "solto.py", "armas_mao.py", "armas.json", "varinha_pega.json", "../../estudio/varinha.py")) + (AQUI / "animar.py").read_text().split("EFEITOS =")[0]
    if n not in B.FAZ:
        eu = pathlib.Path(__file__).read_text().split("\nFAZ = {")[0]
        src += "".join(b for b in eu.split("\n\n\n") if not re.search(r"^def (\w+)\(", b, re.M) or re.search(r"^def (\w+)\(", b, re.M)[1] in (faz.__name__, *USA(n)))
    f = pathlib.Path(pasta) / f"{n}_{hashlib.md5(src.encode()).hexdigest()[:12]}.pkl"
    if f.exists():
        return pickle.loads(f.read_bytes())
    a = faz()
    f.write_bytes(pickle.dumps(a, 4))
    return a


def USA(n):
    """Funções comuns de que a ação depende, e as da guarda dela."""
    g = ["deriva", "golpe", "corpo", "bracos", "passos", "acaba"]
    if "2h" in n or n == "staff_1":
        g += ["idle_2h", "_corpo_c", "_ondas", "_no_peito", "_troca", "_cajado_no_peito", "_queda", "_lugar_na_queda", "_malha_arma", "_ombros"]
    if n.startswith("wand"):
        g += ["idle_wand", "walk_wand", "_vara", "_para_vara", "_de_vara", "_ciclo_da_vara", "_golpe_da_vara"]
    if n.startswith("orb"):
        g += ["_junto", "_meio_da_palma", "_orbe", "_lugar_do_orbe"]
    if "book" in n:
        g += ["idle_book", "_livro", "_ombros", "_ondas"]
    return g


def acao(n):
    if n in B.FAZ:
        if n not in B._feitas:
            B._feitas[n] = _guardada(n, B.FAZ[n])
        return B.acao(n)
    if n not in _feitas:
        _feitas[n] = _guardada(n, FAZ[n])
    return _feitas[n]


# ---------------------------------------------------------------- a partir de outra ação
def deriva(nome, base):
    b = acao(base)
    a = AcaoArma(nome, b.n, b.ciclo, b.vel).de(b)
    return a


def golpe(nome, n, guarda):
    """Ação que nasce do parado com a arma. r(canal) = valor dele no quadro 1."""
    p = acao(guarda)
    a = AcaoArma(nome, n)
    a.atraso = p.atraso
    for k in p.c:
        a.c[k] = Curva([(1, p.v(k, 1))])
    a.guarda = p
    return a, lambda k: p.v(k, 1)


def corpo(a, **k):
    """As chaves do meio somam-se ao parado, menos `cab` e `dedos_*`, que são valores absolutos."""
    for c, K in k.items():
        r = a.guarda.v(c, 1)
        ab = c in ("cab", "dedos_E", "dedos_D")
        a.poe(**{c: [(1, r), *[(q, np.asarray(v, float) + (0 if ab else r), *m) for q, v, *m in K], (a.n, r)]})


def bracos(a, **k):
    p = a.guarda
    for l, K in k.items():
        z = dict(L=(p.v(l + "Arm", 1), p.v(l + "Punho", 1)))
        a.braco(l, [(1, z), *K, (a.n, z)])


def passos(a, L, *ps, alto=.045):
    r = a.guarda.v("pe_" + L, 1)
    pe, al, to = [(1, r, "p")], [(1, 0, "p")], [(.5, 0, "p")]
    de = r
    for q0, q1, d, *h in ps:
        h, ate = h[0] if h else alto, r + np.asarray(d, float)
        frente = ate[1] < de[1]
        pe += [(q0, de, "p"), (q0 + (q1 - q0) * .5, de + (ate - de) * .56), (q1, ate, "p")]
        al += [(q0, 0, "p"), (q0 + (q1 - q0) * .5, h, "p"), (q1, 0, "p")]
        to += [(max(1, q0 - 1), 0, "p"), (q0 + (q1 - q0) * .2, 16 if frente else -4), (q0 + (q1 - q0) * .8, -9 if frente else 14), (q1 + (.7 if frente else 1.6), 0, "p")]
        de = ate
    a.poe(**{"pe_" + L: pe, "alto_" + L: al, "tomba_" + L: to})


def acaba(a, entra=2.5, sai=9, solto_sai=9):
    a.feita(a.guarda, entra=entra, sai=sai)
    if "cajP" in a.c:
        a.agarra(a.guarda)
    return solto.balanca(a, a.guarda, sai=solto_sai)


# ================================================================ VARINHA
GUARDA_V = dict(punho=(-.300, -.345, 1.225), polo=(-.55, .45, -.70), vara=(.02, -.82, .56), dorso=(-.80, .12, .58))
ARMAR_V, CRUZA_V = (-.345, -.03, 1.585), (.030, -.345, 1.245)


@functools.lru_cache(None)
def _vara():
    """(esqueleto, pega) para `estudio/varinha.py`."""
    o = X.oss()
    return V.Corpo(o.nomes, o.pai, o.h, o.B), V.Pega(json.loads((AQUI / "varinha_pega.json").read_text()))


def _para_vara(p):
    return V.Pose(_vara()[0], p.R, p.p)


def _de_vara(p, r):
    for n in p.o.nomes:
        p.L[n] = r.L(n)
    p.bacia = r.p["Hips"].copy()
    p.faz()


def _ciclo_da_vara(nome, base, mais=(0, 0, 0), balanco=None):
    """Um ciclo dela com a varinha: muda o braço direito, do ombro à mão, e os dedos. A ponta fica quieta; o que se mexe é o corpo."""
    a = deriva(nome, base).feita()
    P = [_para_vara(p) for p in a.P]
    g = dict(GUARDA_V, punho=A(*GUARDA_V["punho"]) - acao("idle-loop").P[0].p["RightArm"] + A(*mais))
    f0 = V.fase_do_passo(P)
    onda = lambda f, d=0.: math.cos(2 * math.pi * (f - f0 - .05 - d))  # noqa: E731
    for p, r in zip(a.P, V.ciclo(P, _vara()[1], g, balanco and (lambda f: balanco(onda, f)))):
        _de_vara(p, r)
    return solto.balanca(a)


def idle_wand():
    """O parado dela, em guarda: punho fechado à altura do peito, ponta para a frente e para cima, só a respirar. A mão esquerda fica na anca."""
    return _ciclo_da_vara("idle_wand-loop", "idle-loop")


def walk_wand():
    return _ciclo_da_vara("walk_wand-loop", "walk-loop", (0, 0, 0), lambda o, f: ((.006 * o(f), -.020 * o(f), .008 * o(f)), (0, 0, .03 * o(f, .1))))


def run_wand():
    return _ciclo_da_vara("run_wand-loop", "run-loop", (-.01, .02, .015), lambda o, f: ((.010 * o(f), -.040 * o(f), .020 * o(f)), (0, 0, .05 * o(f, .1))))


def _golpe_da_vara(nome):
    """`wand_1` estocada, `wand_2` revés: as poses e os tempos são os de `estudio/varinha.py`, iguais aos do Venâncio; aqui entram as medidas dela e o balanço da saia e da trança."""
    g, (_, pega) = acao("idle_wand-loop"), _vara()
    a, _ = golpe(nome, V.N + 1, "idle_wand-loop")
    base = _para_vara(g.P[0])
    P, _ = V.faz_golpe(nome, base, pega, V.duelo(base, pega, GUARDA_V, ARMAR_V, CRUZA_V, passo=V.rumo_do_passo(base, [_para_vara(p) for p in acao("walk_wand-loop").P])))
    a.q, a.P = np.arange(1, V.N + 2, dtype=float), [X.Pose() for _ in P]
    for p, r in zip(a.P, P):
        _de_vara(p, r)
    return solto.balanca(a, g, sai=8)


def wand_1():
    return _golpe_da_vara("wand_1")


def wand_2():
    return _golpe_da_vara("wand_2")


# ================================================================ CAJADO
CAJ = dedos_de("cajado")
GUARDA_C = dict(P=(-.130, -.370, 1.215), A=(-.56, -.05, .82), D=(-.72, .30, -.55), E=(.80, .25, -.45))


def _ondas(n, base, *os, passo=8):
    return [(q, np.asarray(base, float) + sum(np.asarray(am, float) * math.sin(2 * math.pi * (h * (q - 1) / (n - 1) - f)) for f, am, h in os)) for q in range(1, n - 1, passo)]


def _no_peito():
    """A guarda, medida uma vez no peito do parado."""
    if "guarda" not in _feitas:
        a = _corpo_c()
        T, c0 = a.peito(1)
        _feitas["guarda"] = T.T @ (A(*GUARDA_C["P"]) - c0), T.T @ unit(A(*GUARDA_C["A"])), A(*GUARDA_C["D"]), A(*GUARDA_C["E"])
    return _feitas["guarda"]


def _corpo_c():
    a = deriva("idle_2h-loop", "idle-loop")
    n = a.n
    a.poe(bacia=_ondas(n, (.018, -.004, .936), (0, (.010, .003, 0), 1), (.12, (0, 0, .004), 2)), bgiro=_ondas(n, (4, -2, -6), (.02, (0, -.8, 1.0), 1)),
          coluna=_ondas(n, (4, 2, -6), (.10, (-1.8, .8, -.8), 1), (.05, (.6, 0, 0), 2)), cab=_ondas(n, (-3, 1, 3), (.24, (.9, .6, 3.5), 1)),
          ombro_D=_ondas(n, (8, 0), (.13, (-1, 1.2), 1)), ombro_E=_ondas(n, (10, -1), (.12, (-1, 1.2), 1)))
    a.poe(dedos_D=CAJ, dedos_E=CAJ)
    return a


def idle_2h():
    """Em guarda: joelhos dobrados, peso nas duas pernas, o cajado atravessado à frente do corpo com o lume alto, à direita dela. Respira e a cabeça do cajado roda devagar."""
    a = _corpo_c()
    Pg, Ag, Dg, Eg = _no_peito()
    a.cajado([(q, dict(P=Pg + d, A=Ag + e, D=Dg, E=Eg)) for (q, d), (_, e) in zip(_ondas(a.n, (0, 0, 0), (.15, (.004, .004, .008), 1), (.0, (0, 0, .003), 2), passo=12), _ondas(a.n, (0, 0, 0), (.30, (.05, .03, 0), 1), passo=12))], "peito")
    a.feita().agarra()
    return solto.balanca(a)


def walk_2h():
    """O andar dela com o cajado nas duas mãos; os ombros rodam metade, o lume balança com atraso."""
    a = deriva("walk_2h-loop", "walk-loop")
    a.soma(bacia=(0, 0, -.012))
    _ombros(a, .7, .55)
    a.soma(coluna=(4, 0, 0))
    a.poe(dedos_D=CAJ, dedos_E=CAJ, ombro_D=[(1, (8, 0)), (6, (7, -1)), (19, (10, 0)), (24, (9, -1))], ombro_E=[(1, (11, -1)), (6, (10, -2)), (19, (7, 0)), (24, (8, -2))])
    Pg, Ag, Dg, Eg = _no_peito()
    a.cajado([(q, dict(P=Pg + d, A=Ag + e, D=Dg, E=Eg)) for q, d, e in ((3, (0, .004, -.018), (.05, 0, .02)), (12, (.004, -.004, .006), (-.03, .02, 0)), (21, (0, .004, -.018), (-.07, -.03, -.02)), (30, (-.004, -.004, .006), (.02, 0, 0)))], "peito")
    a.feita().agarra()
    return solto.balanca(a)


def run_2h():
    """Corre com o cajado deitado à frente do peito, o lume para a direita e para trás da cara; os braços bombeiam curto."""
    a = deriva("run_2h-loop", "run-loop")
    _ombros(a, .8, .5)
    a.poe(dedos_D=CAJ, dedos_E=CAJ, ombro_D=[(1.3, (6, 1)), (6, (9, 0)), (11.3, (12, 0)), (16, (9, -1))], ombro_E=[(1.3, (13, 1)), (6, (10, 0)), (11.3, (7, 1)), (16, (10, 0))])
    Pg, Ag, Dg, Eg = _no_peito()
    P0, A0 = Pg + (-.015, .010, .020), unit(A(-.76, .06, .64))
    a.cajado([(q, dict(P=P0 + d, A=A0 + e, D=Dg, E=Eg)) for q, d, e in ((3, (.006, .012, -.022), (.0, -.10, -.03)), (8, (0, -.012, .012), (0, 0, .03)), (13, (-.006, -.022, -.022), (.0, .10, -.03)), (18, (0, 0, .012), (0, 0, .03)))], "peito")
    a.feita().agarra()
    return solto.balanca(a)


def staff_1():
    """Volta larga (0,45 s): recolhe o cajado para trás do ombro direito, com a bacia enrolada; o pé esquerdo entra, a bacia abre, os ombros vêm atrás e só no fim a cabeça do cajado
    varre da direita para a frente. O lume sai quando ela aponta o alvo; o peso leva-a até à esquerda e ela trava-o de joelhos dobrados."""
    a, r = golpe("staff_1", 46, "idle_2h-loop")
    corpo(a, bacia=[(4, (-.025, .035, -.030)), (8, (-.050, .065, -.055), "p"), (11.5, (.0, -.080, -.085)), (14.5, (.035, -.170, -.105)), (19, (.050, -.190, -.115), "p"), (25, (.045, -.175, -.105)), (35, (.010, -.045, -.030)), (42, (0, 0, -.004))],
          bgiro=[(4, (0, 2, -18)), (8, (1, 3, -34), "p"), (11.5, (4, 1, -4)), (14.5, (7, -1, 20)), (18.5, (8, -2, 34), "p"), (24.5, (7, -2, 30)), (35, (2, 0, 6)), (42, (0, 0, 0))],
          coluna=[(4.4, (-3, 3, -14)), (8.6, (-6, 5, -32), "p"), (12, (2, 0, -16)), (14.8, (7, -4, 12)), (19.2, (11, -5, 34), "p"), (25.5, (9, -4, 29)), (35.5, (2, -1, 5)), (42.5, (0, 0, 0))],
          cab=[(5, (-3, 0, 4)), (9, (-2, -1, 4)), (14.5, (2, 0, 2)), (20, (4, 0, 6)), (26, (1, 0, 5)), (38, (-3, 1, 3))],
          ombro_D=[(8.6, (-14, 5), "p"), (12, (-4, 3)), (15, (10, 0)), (19, (14, -1), "p"), (26, (12, 0)), (38, (0, 0))], ombro_E=[(8.6, (10, 2), "p"), (14.5, (0, 0)), (19, (-14, 2), "p"), (26, (-12, 1)), (38, (0, 0))])
    g = a.guarda
    v = dict(V=[g.v("caj" + n, 1) for n in "PADE"])
    # a ponta de baixo dá a volta por fora da anca esquerda: é a mão esquerda que a guia, e a direita que empurra o lume
    a.cajado([(1, v), (4.4, dict(P=(-.210, -.310, 1.270), A=(-.72, .25, .64))),
              (8.8, dict(P=(-.340, -.160, 1.153), A=(-.745, .445, .495), D=(-.72, .40, -.50), E=(.80, .40, -.42)), "p"),
              (10.6, dict(P=(-.250, -.315, 1.137), A=(-.866, .131, .482))),
              (12.6, dict(P=(-.040, -.545, 1.076), A=(-.865, -.386, .320))),
              (14.5, dict(P=(.257, -.575, 1.045), A=(-.320, -.930, .170)), "m"),
              (17, dict(P=(.351, -.525, 1.035), A=(-.010, -.970, .230)), "p"),
              (25, dict(P=(.334, -.535, 1.030), A=(-.075, -.930, .350)), "p"),
              (32, dict(P=(0.107, -0.527, 1.187), A=(-0.436, -0.586, 0.682), D=(-.72, .30, -.55), E=(.80, .35, -.40))),
              (39, dict(P=(-.100, -.395, 1.210), A=(-.54, -.14, .82), D=GUARDA_C["D"], E=GUARDA_C["E"])), (46, v)])
    passos(a, "E", (5.5, 12, (.035, -.34), .055), (27.5, 36, (0, 0), .04))
    a.poe(tomba_D=[(1, 0, "p"), (9, 0, "p"), (14, 26), (19, 36, "p"), (25, 33), (34, 0, "p")], ponta_E=[(1, 20, "p"), (5.5, 20, "p"), (11.5, 6, "p"), (27.5, 6, "p"), (35, 20, "p")])
    return acaba(a, 2.5, 8, 10)


def _troca(nome, base, guarda):
    """Uma ação sem arma refeita para nascer de outro parado: os canais do meio são os dela."""
    a = deriva(nome, base)
    a.guarda = acao(guarda)
    return a


def _cajado_no_peito(a, chaves, volta=True):
    """chaves: (quadro, dP, dA[, modo]) a somar à guarda, nos eixos do peito."""
    g = a.guarda
    P, A0, D, E = (g.v("caj" + n, 1) for n in "PADE")
    K = [(1, dict(P=P, A=A0, D=D, E=E))] + [(q, dict(P=P + dp, A=A0 + da), *m) for q, dp, da, *m in chaves]
    return a.cajado(K + ([(a.n, dict(P=P, A=A0))] if volta else []), "peito")


def hit_2h():
    """A pancada de `hit`, com o cajado puxado contra o peito: serve-lhe de escudo e ela não o larga."""
    a = _troca("hit_2h", "hit", "idle_2h-loop")
    a.poe(dedos_D=CAJ, dedos_E=CAJ)
    _cajado_no_peito(a, [(2.8, (-.020, .030, .030), (-.10, .12, .02), "p"), (6.2, (.015, -.010, -.090), (-.12, -.22, -.18), "p"), (11, (.005, -.005, -.025), (-.03, -.06, -.04))])
    a.feita(a.guarda, entra=1.2, sai=6).agarra(a.guarda)
    return solto.balanca(a, a.guarda, sai=7)


def dash_2h():
    """A investida de `dash`, com o cajado baixo e atravessado, o lume para trás e para fora."""
    a = _troca("dash_2h", "dash", "idle_2h-loop")
    a.poe(dedos_D=CAJ, dedos_E=CAJ)
    g = a.guarda
    v = dict(V=[g.v("caj" + n, 1) for n in "PADE"])
    b = dict(P=(-.360, -.570, .860), A=(-.850, .045, .525), D=(-.80, .45, -.10), E=(.80, .10, -.50))
    a.cajado([(1, v), (5, b, "p"), (12.5, dict(b, P=(-.350, -.580, .845)), "p"), (17, dict(P=(-.230, -.460, 1.020), A=(-.76, .02, .65))), (25, v)])
    a.feita(g, entra=2.2, sai=9).agarra(g)
    return solto.balanca(a, g, sai=8)


SOLTA = 3                                                              # quadro em que o cajado lhe salta das mãos, na morte


def death_2h():
    """A morte de `death`: a pancada abre-lhe as mãos e o cajado salta para a frente, bate de ponta e tomba para longe dela, com o lume a apagar-se no chão."""
    a = _troca("death_2h", "death", "idle_2h-loop")
    b = acao("death")
    for k, q0, q1 in (("dedos_D", 1.8, 4), ("dedos_E", 1.6, 3.8)):
        a.c[k] = M.Passagem(CAJ, b.c[k], q0, q1)
    _cajado_no_peito(a, [(4, (.0, -.05, .03), (.02, -.10, .02)), (8, (.0, -.09, .02), (.04, -.2, .0), "p")], False)
    a.poe(solta=[(1, 0, "p"), (SOLTA, 0, "p"), (7, 1, "p"), (91, 1)])
    a.feita(a.guarda, entra=1.4, sai=0, tempos=B.RELOGIO(np.arange(1, 92))).agarra(a.guarda, volta=False)
    a.q = np.arange(1, 92, dtype=float)
    a.assente_saia = b.assente_saia
    a.queda = _queda(a)
    a.lugar = _lugar_na_queda
    return solto.balanca(a, a.guarda, sai=0)


def _queda(a):
    """[(quadro, posição, giro)] do cajado depois de largado: cai de ponta, roda sobre ela, tomba e ressalta uma vez. Nunca passa do chão."""
    V = _malha_arma("cajado")[0]
    V = V[::3]
    k0 = SOLTA - 1
    R, t = M.lugar(a.P[k0], "cajado")
    R0, t0 = M.lugar(a.P[k0 - 1], "cajado")
    fim = M.ARMAS["cajado"]["fim"]
    pe, vpe = t + R[:, 2] * fim, A(.10, -1.25, .30)                    # a ponta de baixo e a velocidade com que sai
    ax = R[:, 2]
    alvo = unit(A(.16, -.985, 0))                                      # para onde fica apontado o lume
    baixo = lambda Rk: (V @ Rk.T)[:, 2].min()  # noqa: E731
    out, Rk = [(float(SOLTA), t, R)], R
    e0 = math.asin(ax[2])
    az0, az1 = math.atan2(ax[1], ax[0]), math.atan2(alvo[1], alvo[0])
    if az0 > 0:
        az0 -= 2 * math.pi
    Bz = R
    fundo = None
    e, ve, chao = e0, -.6, False
    x = pe.copy()
    dt = 1 / X.FPS / 4
    # altura a que o lume assenta: a haste inclinada que toca nas duas pontas
    metade = V[:, 2] > .3
    def rumo(az, el):
        return A(math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))
    def girado(d):
        return X.entre(ax, d) @ Bz
    lim = min(np.linspace(0, .35, 141), key=lambda el: abs((V[metade] @ girado(rumo(az1, el)).T)[:, 2].min() - (V[~metade] @ girado(rumo(az1, el)).T)[:, 2].min()))
    tt, bate = 0., 0
    for i in range(1, 4 * 40 + 1):
        tt += dt
        f = X.suave(0, .55, tt)
        az = az0 + (az1 - az0) * f
        if fundo is None:
            x = x + vpe * dt
            vpe = vpe - A(0, 0, 9.8) * dt
            ve -= 1.2 * dt
        else:
            x = x + vpe * dt * A(1, 1, 0)
            vpe = vpe * (1 - 7 * dt)
            ve -= 8.2 * math.cos(e) * dt * (1 if bate < 2 else 0)
        e += ve * dt
        if e < lim:
            e, bate = lim, bate + 1
            ve = -ve * .24 if bate == 1 else 0.
        G = girado(rumo(az, e))
        d = G[:, 2]
        o = x - d * fim
        z = baixo(G) + o[2]
        if z < 0 or fundo is not None:
            o = o - A(0, 0, z)
            if fundo is None:
                fundo = tt
            x = o + d * fim
        if i % 4 == 0:
            out.append((SOLTA + i / 4, o, G))
    return out


def _lugar_na_queda(p, q):
    """(giro, origem) do cajado no quadro q da morte."""
    a = _feitas["death_2h"]
    if q < SOLTA:
        return M.lugar(p, "cajado")
    k = min(int(q - SOLTA), len(a.queda) - 1)
    return a.queda[k][2], a.queda[k][1]


# ================================================================ ORBE
ORBE_TIRO, ORBE_ALVO, ORBE_VEL = 10.7, (0., -2.5, 1.08), 13.           # quadro em que a bola sai; onde rebenta na prévia; m/s
FOLGA_ORBE = .172                                                      # do centro do orbe a qualquer junta das mãos: aros (0,145) e 27 mm


def _junto(C, palma, ded, d, **k):
    """Chave de braço: o meio da palma a d metros do ponto C, virado para ele."""
    palma, ded = unit(palma), unit(ded)
    ded = unit(ded - palma * (ded @ palma))
    return dict(punho=C - palma * d - ded * .085, ded=ded, palma=palma, **k)


def orb_1():
    """As mãos fecham-se à volta do orbe, em baixo e atrás, ao lado das costelas direitas: uma por baixo, outra por cima, com a bacia enrolada e os joelhos dobrados. Segura a carga
    de 0,10 a 0,23 s, a afundar; o pé esquerdo entra, a bacia abre e as duas palmas empurram o orbe, que pára um palmo à frente e cospe a bola (0,32 s). Coice nos
    ombros, paragem seca, e o orbe volta à palma direita. Ele nunca sai de perto dela."""
    a, r = golpe("orb_1", 32, "idle-loop")
    corpo(a, bacia=[(2.6, (-.004, .040, -.050)), (4.6, (-.020, .078, -.098)), (7.4, (-.026, .090, -.118), "p"), (9.9, (.0, -.190, -.145)), (11.4, (.005, -.330, -.180), "p"), (13, (.005, -.290, -.160), "p"), (17.4, (.005, -.290, -.162), "p"), (23.5, (.0, -.075, -.050)), (28.5, (0, -.005, -.008))],
          bgiro=[(2.6, (2, 2, -24)), (4.4, (4, 3, -40)), (7, (5, 4, -46), "p"), (9.4, (5, 1, -10)), (10.9, (7, 0, 4), "p"), (17.4, (6, 0, 3)), (23.5, (2, 1, -3)), (28.5, (0, 0, 0))],
          coluna=[(3, (6, 2, -16)), (4.8, (10, 4, -30)), (7.4, (13, 5, -35), "p"), (9.6, (6, 0, -12)), (11.2, (13, 0, 6), "p"), (12.8, (7, 0, 5), "p"), (17.4, (8, 0, 5)), (23.5, (3, 0, 1)), (28.5, (0, 0, 0))],
          cab=[(4, (0, 0, 2)), (7.4, (3, 0, 3)), (10.8, (5, 0, 3)), (13.2, (1, 0, 3)), (18.4, (0, 0, 3)), (27.5, (-6, 1, 3))],
          ombro_D=[(4.6, (-14, 2)), (7.3, (-17, 3), "p"), (11.2, (18, 0), "p"), (13, (8, 5), "p"), (17.4, (10, 3)), (25.5, (0, 0))],
          ombro_E=[(4.6, (18, 3)), (7.3, (20, 3), "p"), (11.2, (18, 0), "p"), (13, (8, 5), "p"), (17.4, (10, 3)), (25.5, (0, 0))],
          dedos_D=[(3.4, mist("aberta", "concha", .45)), (5, mist("garra", "concha", .4)), (7.3, mist("garra", "concha", .15), "p"), (10.5, MAO["chapa"], "p"), (17.4, mist("chapa", "aberta", .3), "p"), (22.5, MAO["solta"]), (27.5, MAO["garra"])],
          dedos_E=[(3.4, mist("aberta", "garra", .3)), (5, mist("garra", "concha", .15)), (7.3, mist("garra", "aberta", .2), "p"), (10.5, MAO["chapa"], "p"), (17.4, mist("chapa", "aberta", .3), "p"), (22.5, MAO["solta"]), (28.5, MAO["anca"])])
    C = A(*CARGA)
    bracos(a, Right=[(2.8, _junto(C + A(-.05, -.07, .05), (.05, -.10, 1), (-.3, -.95, 0), .20, cot=(-.60, .75, -.35))),
                     (4.6, _junto(C, PALMA_D, DED_D, .19, cot=(-.50, .85, -.25))),
                     (7.4, _junto(C + A(.0, .015, -.02), PALMA_D, DED_D, .185, cot=(-.50, .85, -.25)), "p"),
                     (9, dict(punho=(-.235, -.345, 1.110), cot=(-.70, .45, -.55), mao=(66, -26, -8))),
                     (10.7, dict(punho=(-.120, -.860, 1.215), cot=(-.88, .10, -.45), mao=(-6, -56, 4)), "p"),
                     (12.7, dict(punho=(-.120, -.750, 1.245), cot=(-.88, .10, -.45), mao=(-6, -56, 4)), "p"),
                     (17.4, dict(punho=(-.120, -.750, 1.240), cot=(-.88, .10, -.45), mao=(-6, -54, 4)), "p"),
                     (22.5, dict(punho=(-.300, -.450, 1.130), cot=(-.68, .40, -.60), mao=(104, 8, -14))),
                     (27.5, dict(punho=(-.375, -.315, 1.085), cot=(-.58, .58, -.58), ded=(-.42, -.76, .20), palma=(.04, -.16, .98)))],
           Left=[(3.5, _junto(C + A(.04, -.10, .06), (-.25, .15, -.95), (-.95, .10, .0), .21, cot=(.80, .05, -.55))),
                 (5, _junto(C, PALMA_E, DED_E, .20, cot=COT_E)),
                 (7.4, _junto(C + A(.0, .015, -.02), PALMA_E, DED_E, .19, cot=COT_E), "p"),
                 (9, dict(punho=(.010, -.470, 1.225), cot=(.80, .10, -.50), mao=(5, -14, 6))),
                 (10.7, dict(punho=(.120, -.860, 1.215), cot=(.88, .10, -.45), mao=(-6, -56, 4)), "p"),
                 (12.7, dict(punho=(.120, -.750, 1.245), cot=(.88, .10, -.45), mao=(-6, -56, 4)), "p"),
                 (17.4, dict(punho=(.120, -.750, 1.240), cot=(.88, .10, -.45), mao=(-6, -54, 4)), "p"),
                 (22, dict(punho=(.270, -.440, 1.110), cot=(.80, .35, -.50), mao=(34, -8, 6))),
                 (27.5, dict(B.ANCA_E, punho=(.300, -.080, .130)))])
    passos(a, "E", (6, 10.3, (.03, -.68), .055), (18.4, 26, (0, 0), .04))
    a.poe(tomba_D=[(1, 0, "p"), (7.6, 0, "p"), (11.2, 30, "p"), (17.8, 27), (23.5, 0, "p")])
    acaba(a, 2.2, 6, 9)
    a.orbe = _orbe(a)
    a.lugar = _lugar_do_orbe
    return a


CARGA = (-.240, -.160, 1.110)                                          # centro do orbe na carga
PALMA_D, DED_D = (.20, -.50, 1), (0, -1, 0)
PALMA_E, DED_E, COT_E = (-.15, .0, -1), (-.87, .50, 0), (.85, -.20, -.45)


def _meio_da_palma(p, l):
    H = p.R[l + "Hand"]
    return p.p[l + "Hand"] + H[:, 0] * (.085 if l == "Left" else -.085) - H[:, 2] * .02


def _orbe(a):
    """Centro do orbe em cada quadro, no mundo: por cima da palma, entre as mãos, um palmo à frente das palmas, e outra vez por cima da palma."""
    P, frente = [], Curva([(1, (.0, -1.15, 1.30)), (ORBE_TIRO, (.0, -1.17, 1.30), "p"), (12.8, (.0, -1.06, 1.315), "p")])
    for p, q in zip(a.P, a.q):
        g = M.lugar(p, "orbe")[1]
        meio = (_meio_da_palma(p, "Right") + _meio_da_palma(p, "Left")) / 2
        w1, w2, w3 = X.suave(1, 3.8, q), X.suave(7.4, 9.8, q), X.suave(17.8, 25.5, q)
        c = g * (1 - w1) + meio * w1
        f = X.suave(9.8, 11.5, q)
        c = c * (1 - w2) + ((meio + A(0, -.255, .03)) * (1 - f) + frente(q) * f) * w2
        P.append(c * (1 - w3) + g * w3)
    P, juntas = np.array(P), [l + "Hand" + s for l in ("Right", "Left") for s in ("", *(d + j for d in ("Thumb", "Index", "Middle", "Ring", "Pinky") for j in "123"))]
    soma = np.zeros_like(P)
    for _ in range(8):                                                 # não toca nas mãos: elas empurram-no, e o empurrão alisa-se no tempo
        d = np.zeros_like(P)
        for i in range(1, a.n - 1):
            c = P[i] + soma[i]
            for j in juntas * 8:
                v = c - a.P[i].p[j]
                if np.linalg.norm(v) < FOLGA_ORBE:
                    c = a.P[i].p[j] + unit(v) * FOLGA_ORBE
            d[i] = c - P[i] - soma[i]
        if abs(d).max() < .001:
            break
        d[1:-1] = np.where(abs(d[1:-1]) > 0, d[1:-1], .35 * (d[:-2] + d[2:]))
        soma += d
    return P + soma


def _lugar_do_orbe(p, q):
    return np.eye(3), _feitas["orb_1"].orbe[int(q) - 1]


# ================================================================ LIVRO
LIV = dedos_de("livro")
GUARDA_L = dict(punho=(.185, -.310, 1.070), cot=(.70, .50, -.52), ded=(-.25, -.97, .04), palma=(-.04, .08, .99))


def _livro(a, *chaves):
    """A esquerda leva o livro: o punho anda com o peito, a mão fica direita no mundo. chaves: (quadro, d do punho, d da palma)."""
    if "livro" not in _feitas:
        T, c0 = acao("idle-loop").tronco(1), None
        c0 = (T.p["LeftArm"] + T.p["RightArm"]) / 2
        _feitas["livro"] = T.R["Spine2"].T @ (A(*GUARDA_L["punho"]) - c0)
    K = []
    for q, d, e in chaves:
        T, c0 = a.peito(q)
        K.append((q, dict(GUARDA_L, punho=c0 + T @ _feitas["livro"] + d, cot=T @ A(*GUARDA_L["cot"]), palma=A(*GUARDA_L["palma"]) + e)))
    a.poe(dedos_E=LIV)
    a.braco("Left", K)


def idle_book():
    """O parado dela com o livro aberto na esquerda, à altura do peito; a direita continua a levar a chama. De vez em quando os olhos descem à página."""
    a = deriva("idle_book-loop", "idle-loop")
    n = a.n
    a.poe(cab=[(1, (-3, 0, 6)), (30, (-2, .5, 7)), (46, (9, -1, 10)), (62, (9, -1, 9)), (80, (-3, 0, 5))], ombro_E=_ondas(n, (6, 0), (.12, (-1, 1), 1)))
    _livro(a, *[(q, A(.004 * math.sin(f), 0, .008 * math.sin(f - .6)), (.03 * math.sin(f), 0, 0)) for q, f in ((q, 2 * math.pi * (q - 1) / 96) for q in range(1, 97, 12))])
    return solto.balanca(a.feita())


def _ombros(a, x, z):
    """Encolhe o balanço do tronco: quem leva um livro aberto não roda os ombros tanto."""
    c = a.c["coluna"] = pickle.loads(pickle.dumps(a.c["coluna"]))
    for k in "Yef":
        setattr(c, k, getattr(c, k) * (1, x, z))


def walk_book():
    """O andar dela; o livro vai direito, só sobe e desce com o passo."""
    a = deriva("walk_book-loop", "walk-loop")
    _ombros(a, .8, .6)
    a.poe(ombro_E=[(1, (6, 0)), (19, (4, 0))])
    _livro(a, *[(q, (0, 0, dz), (0, 0, 0)) for q, dz in ((3, -.006), (12, .005), (21, -.006), (30, .005))])
    return solto.balanca(a.feita())


def run_book():
    """O correr dela, com o livro apertado mais perto do corpo."""
    a = deriva("run_book-loop", "run-loop")
    _ombros(a, .7, .45)
    a.poe(ombro_E=[(1, (8, 1)), (11, (5, 1))])
    _livro(a, *[(q, (.015, -.03, dz + .075), (0, -.20, 0)) for q, dz in ((3, -.014), (8, .008), (13, -.014), (18, .008))])
    return solto.balanca(a.feita())


def book_1():
    """A direita passa por cima das páginas, da lombada para fora, como quem lhes arranca as brasas; o corpo afunda com ela e depois abre e cresce: a palma vira-se para cima,
    o braço ergue-se e o fogo rebenta do chão, à frente (0,43 s). O livro não sai do sítio."""
    a, r = golpe("book_1", 40, "idle_book-loop")
    corpo(a, bacia=[(6, (.012, -.015, -.045), "p"), (9.5, (.0, -.030, -.055), "p"), (14, (-.012, -.050, .008), "p"), (22, (-.010, -.042, .004)), (32, (-.002, -.006, -.004))],
          bgiro=[(5.5, (5, -2, 14), "p"), (10, (4, 1, 2)), (14, (-1, 2, -10), "p"), (22, (0, 2, -8)), (32, (0, 0, -1))],
          coluna=[(5.8, (11, -4, 16), "p"), (10, (10, 1, 3)), (14.5, (-7, 5, -9), "p"), (22, (-5, 4, -7)), (32.5, (0, 0, -1))],
          cab=[(6, (12, -2, 6), "p"), (10, (5, 0, 4)), (14, (-7, 0, 3), "p"), (24, (-6, 0, 4)), (36, (-3, 0, 6))],
          ombro_D=[(5.5, (12, 0), "p"), (10, (4, 2)), (14.5, (8, -9), "p"), (23, (6, -7)), (33, (0, 0))],
          dedos_D=[(5.5, mist("aberta", "solta", .3)), (9.5, mist("aberta", "garra", .4)), (12, mist("garra", "punho", .3)), (14.6, MAO["aberta"], "p"), (23, mist("aberta", "garra", .3)), (34, MAO["garra"])])
    _livro(a, (1, (0, 0, 0), (0, 0, 0)), (6, (.0, -.02, .060), (0, -.18, 0)), (10, (.0, -.01, .035), (0, -.12, 0)), (14.5, (.005, 0, .012), (0, .05, 0)), (23, (.004, 0, .008), (0, .03, 0)), (40, (0, 0, 0), (0, 0, 0)))
    bracos(a, Right=[(3, dict(punho=(-.260, -.380, 1.230), cot=(-.75, .25, -.55), ded=(.25, -.92, .10), palma=(.10, -.10, -.95))),
                     (5.8, dict(punho=(.020, -.345, 1.290), cot=(-.85, -.15, -.25), ded=(.74, -.62, -.12), palma=(.0, -.12, -.99)), "p"),
                     (8.4, dict(punho=(-.190, -.400, 1.255), cot=(-.85, .05, -.35), ded=(.25, -.95, -.05), palma=(.05, -.05, -.99))),
                     (10.4, dict(punho=(-.390, -.400, 1.240), cot=(-.70, .35, -.60), ded=(-.30, -.92, .05), palma=(.70, .10, -.70))),
                     (12.2, dict(punho=(-.430, -.400, 1.330), cot=(-.60, .45, -.65), ded=(-.35, -.80, .45), palma=(.60, .55, .55))),
                     (14.4, dict(punho=(-.385, -.365, 1.490), cot=(-.60, .40, -.68), ded=(-.45, -.62, .62), palma=(.20, .55, .80)), "p"),
                     (22, dict(punho=(-.390, -.360, 1.465), cot=(-.60, .42, -.68), ded=(-.45, -.66, .58), palma=(.15, .50, .84))),
                     (31, dict(punho=(-.400, -.300, 1.200), cot=(-.55, .55, -.62), ded=(-.42, -.72, .32), palma=(.05, .0, .98)))])
    return acaba(a, 2.2, 8, 9)


FAZ = {"idle_wand-loop": idle_wand, "walk_wand-loop": walk_wand, "run_wand-loop": run_wand, "wand_1": wand_1, "wand_2": wand_2,
       "idle_2h-loop": idle_2h, "walk_2h-loop": walk_2h, "run_2h-loop": run_2h, "staff_1": staff_1, "hit_2h": hit_2h, "dash_2h": dash_2h, "death_2h": death_2h,
       "orb_1": orb_1, "idle_book-loop": idle_book, "walk_book-loop": walk_book, "run_book-loop": run_book, "book_1": book_1}


# ---------------------------------------------------------------- efeitos, em segundos
S = B.S
T_VARA = {n: 1 + 30 * t for n, t in V.EFEITO.items()}                  # quadro do tiro da varinha
T_LUME, T_FOGO = 14.5, 14                                              # da bola do cajado e da coluna do livro


def _ponta(n, q, arma):
    """Onde está a chama da arma num quadro qualquer, no mundo."""
    a, i = acao(n), int(q) - 1
    f = q - int(q)
    p = [M.chama(a.P[k], arma) for k in (i, min(i + 1, a.n - 1))]
    return [round(float(v), 3) for v in p[0] * (1 - f) + p[1] * f]


def _efeitos_do_orbe():
    """O orbe acende enquanto ela o segura, cospe a bola e apaga-se; a bola rebenta numa explosão só."""
    C, t = acao("orb_1").orbe, S(ORBE_TIRO)
    em = [float(np.interp(ORBE_TIRO, np.arange(1, len(C) + 1), C[:, k])) for k in range(3)]
    d = np.array(ORBE_ALVO) - em
    return dict(arma=[[0, 1], [S(4), 1.3], [S(8), 2], [t, 2.2], [S(13), .4], [S(18), .5], [S(28), 1]], mao=[[0, 0]], pes=[[0, .45], [S(7), .9], [t, 1.2], [S(19), .7], [S(30), .45]], passos=[[S(10.3), "E"], [S(26), "E"]],
                orbe=dict(centro=[[S(k + 1), *(round(float(v), 3) for v in c)] for k, c in enumerate(C)], brilho=[[0, 0], [S(3), .15], [S(5), .45], [S(8), 1.1], [t, 1.5], [S(14), .25], [S(20), 0]]),
                tiros=[dict(t=t, em=[round(v, 3) for v in em], dir=[round(float(v), 3) for v in unit(d)], vel=ORBE_VEL, tamanho=.6)],
                explosao=[dict(t=round(t + float(np.linalg.norm(d)) / ORBE_VEL, 4), em=list(ORBE_ALVO), raio=.85, dura=.36)])


def efeitos(nomes):
    tiro = lambda n: dict(t=V.EFEITO[n], dir=[0, -1, 0], vel=16, em=_ponta(n, T_VARA[n], "varinha"), tamanho=.13)  # noqa: E731
    pes = lambda n: B.EFEITOS[n]["pes"]  # noqa: E731
    so = lambda n, *k: {x: B.EFEITOS[n][x] for x in ("vel", "pes", "passos", "emissao") if x in B.EFEITOS[n]}  # noqa: E731
    apagada = [[0, 0]]
    F = {
        "idle_wand-loop": lambda: dict(arma=[[0, 1], [.8, .85], [1.6, 1], [2.4, .88], [3.2, 1]], mao=apagada, **so("idle-loop")),
        "walk_wand-loop": lambda: dict(arma=[[0, .9]], mao=apagada, **so("walk-loop")),
        "run_wand-loop": lambda: dict(arma=[[0, .7]], mao=apagada, **so("run-loop")),
        "wand_1": lambda: dict(arma=[[0, 1], [.09, 1.6], [.155, 3], [.17, .2], [.30, .3], [.55, 1]], mao=apagada, pes=[[0, .45], [S(4), .9], [S(11), .8], [S(19), .45]], tiros=[tiro("wand_1")], encadeia=[V.CANCELA, "wand_2"]),
        "wand_2": lambda: dict(arma=[[0, 1], [.08, 1.6], [.135, 3], [.15, .2], [.28, .3], [.55, 1]], mao=apagada, pes=[[0, .45], [S(4), .9], [S(12), .8], [S(20), .45]], tiros=[tiro("wand_2")], encadeia=[V.CANCELA, "wand_1"]),
        "orb_1": _efeitos_do_orbe,
        "idle_book-loop": lambda: dict(arma=[[0, .7], [1.4, .7], [1.9, 1], [2.4, .7], [3.2, .7]], mao=B.EFEITOS["idle-loop"]["mao"], **so("idle-loop")),
        "walk_book-loop": lambda: dict(arma=[[0, .65]], mao=B.EFEITOS["walk-loop"]["mao"], **so("walk-loop")),
        "run_book-loop": lambda: dict(arma=[[0, .5]], mao=B.EFEITOS["run-loop"]["mao"], **so("run-loop")),
        "book_1": lambda: dict(arma=[[0, .7], [S(5), .6], [S(10), .8], [S(14), 1.3], [S(26), .5], [S(38), .7]], mao=[[0, 1], [S(4), .3], [S(9), .5], [S(T_FOGO), 1.4], [S(24), .8], [S(38), 1]], pes=[[0, .45], [S(8), .9], [S(T_FOGO), 1.2], [S(26), .7], [S(38), .45]],
                               coluna=[dict(t=S(T_FOGO), dura=.8, em=[0, -2.5], raio=.55, alto=2.2)]),
        "idle_2h-loop": lambda: dict(arma=[[0, 1], [.8, .9], [1.6, 1], [2.4, .92], [3.2, 1]], mao=apagada, **so("idle-loop")),
        "walk_2h-loop": lambda: dict(arma=[[0, .9]], mao=apagada, **so("walk-loop")),
        "run_2h-loop": lambda: dict(arma=[[0, .7]], mao=apagada, **so("run-loop")),
        "staff_1": lambda: dict(arma=[[0, 1], [S(5), .8], [S(9), 1.2], [S(14), 1.5], [S(15), .2], [S(24), .25], [S(38), 1]], mao=apagada, pes=[[0, .45], [S(8), .8], [S(14), 1.4], [S(24), .9], [S(40), .45]], passos=[[S(12), "E"], [S(36), "E"]],
                                tiros=[dict(t=S(T_LUME), dir=[0, -1, 0], vel=13, em=_ponta("staff_1", T_LUME, "cajado"), tamanho=.42)]),
        "hit_2h": lambda: dict(arma=[[0, 1], [S(3), .4], [S(6), .5], [S(13.5), 1]], mao=apagada, pes=pes("hit")),
        "dash_2h": lambda: dict(arma=[[0, 1], [S(4), .6], [S(14), .6], [S(23), 1]], mao=apagada, **so("dash")),
        "death_2h": lambda: dict(apaga=B.EFEITOS["death"]["apaga"], arma=[[0, 1], [S(3), .5], [S(12), .7], [S(22), .35], [S(50), 0]], **{k: v for k, v in B.EFEITOS["death"].items() if k in ("pes", "emissao")}, mao=[[0, 0], [S(18.6), 0], *[x for x in B.EFEITOS["death"]["mao"] if x[0] > S(19)]],
                                 larga=dict(arma="cajado", curva=[[S(q), *(round(float(v), 4) for v in t), *(round(float(v), 5) for v in _quat_gl(R))] for q, t, R in acao("death_2h").queda]))}
    return {n: F[n]() for n in nomes}


def _quat_gl(R):
    """Giro da arma no mundo do glTF (Y para cima), xyzw."""
    return Rotation.from_matrix(M.YUP.T @ R).as_quat()


def arma_de(n):
    return "cajado" if "2h" in n or n == "staff_1" else "livro" if "book" in n else "orbe" if "orb" in n else "varinha"


# ---------------------------------------------------------------- contas da arma
def _malha_arma(arma):
    g = X.Glb(AQUI / "pecas_leve" / f"arma_{arma}.glb")
    V, F, n = [], [], 0
    for x in g.j["nodes"]:
        if "mesh" not in x:
            continue
        for p in g.j["meshes"][x["mesh"]]["primitives"]:
            v = g.ler(p["attributes"]["POSITION"]).astype(float) + A(*x.get("translation", (0, 0, 0)))
            V.append(v @ M.eixos(arma))
            F.append(g.ler(p["indices"]).astype(int).reshape(-1, 3) + n)
            n += len(v)
    return np.vstack(V), np.vstack(F)


def folgas(a, arma, lugar=None):
    """Por quadro: a menor folga da arma a cada parte do corpo (mm, 0 = atravessa), ao chão, e da chama à cara."""
    import bpy  # noqa: F401
    from mathutils.bvhtree import BVHTree
    import medir_acoes as medir
    V, F, W, z = medir.malha("leve")
    zf = z[F[:, 0]]
    Va, Fa = _malha_arma(arma)
    segura = {"cajado": ("maoD", "maoE"), "livro": ("maoE",), "orbe": ()}.get(arma, ("maoD",))
    grupos = {g: F[np.isin(zf, zs)] for g, zs in dict(cabeca=("cabeca", "pescoco"), gola=("gola", "ombreira"), tronco=("peito", "anca"), saia=("saia",), pernas=("coxaE", "coxaD", "canelaE", "canelaD", "peE", "peD"), trança=("tranca",),
                                                      bracos=("bracoE", "bracoD", "antebracoE", "antebracoD"), maos=tuple({"maoE", "maoD"} - set(segura))).items()}
    r = {}
    for p, q in zip(a.P, a.q):
        Q = medir.pele(p, "leve")
        R, t = (lugar or (lambda p, q: M.lugar(p, arma)))(p, q)
        if R is None:
            continue
        Pa = Va @ R.T + t
        T = BVHTree.FromPolygons(Pa.tolist(), Fa.tolist())
        lo, hi = Pa.min(0) - .12, Pa.max(0) + .12
        for g, f in grupos.items():
            f = f[((Q[f] > lo) & (Q[f] < hi)).all((1, 2))] if len(f) else f
            if not len(f):
                continue
            C = BVHTree.FromPolygons(Q.tolist(), f.tolist())
            d = 0. if T.overlap(C) else min(min(T.find_nearest(x)[3] for x in Q[np.unique(f)].tolist()), min(C.find_nearest(x)[3] for x in Pa.tolist()))
            if d * 1000 < r.get(g, (99,))[0]:
                r[g] = round(d * 1000), float(q)
            if d == 0:
                r.setdefault("ATRAVESSA " + g, []).append(int(q))
        if Pa[:, 2].min() * 1000 < r.get("chao", (999,))[0]:
            r["chao"] = round(Pa[:, 2].min() * 1000), float(q)
        c = R @ A(0, 0, M.ARMAS[arma]["chama"]["metros"]) + t
        for h in (0, .5, 1):                                           # a chama sobe: mede-se à raiz, a meio e à ponta
            d = np.linalg.norm(Q[z == "cabeca"] - c - A(0, 0, h * M.ARMAS[arma]["chama"]["altura"]), axis=1).min()
            if d * 1000 < r.get("chama_cara", (9e9,))[0]:
                r["chama_cara"] = round(d * 1000), float(q)
    return r


def medir_arma(n, a, pesado):
    arma = arma_de(n)
    R = {}
    if arma == "cajado" and "cajP" in a.c:
        for l in ("Right", "Left"):
            g = np.array(a.punhos[l])
            R["punho " + l] = " ".join(f"{k} {g[:, i].min():.0f}..{g[:, i].max():.0f}" for i, k in enumerate(("torcao", "dobra", "desvio"))) + f" falta {g[:, 3].max() * 1000:.1f} mm cotovelo {g[:, 4].min():.0f}..{g[:, 4].max():.0f}"
        e = 0
        for p in a.P:
            if p.caj[4] == 0:
                Rw, t = M.lugar(p, arma)
                e = max(e, np.linalg.norm(p.p["LeftHand"] + p.R["LeftHand"] @ M._maos()["Left"][1] - (t - Rw[:, 2] * M.VAO)))
        R["mao esquerda na haste, erro mm"] = round(e * 1000, 2)
    if pesado:
        R["folga mm"] = folgas(a, arma, getattr(a, "lugar", None))
    return R


def main():
    p = argparse.ArgumentParser()
    p.add_argument("que", choices=["provar", "medir", "exportar"])
    p.add_argument("nomes", nargs="*")
    p.add_argument("--pesado", action="store_true")
    p.add_argument("--rapido", action="store_true", help="sem o balanço da saia e da trança, para acertar poses")
    a = p.parse_args()
    if a.rapido:
        os.environ.pop("BRUXA_CACHE", None)

        def so_regra(x, *_, **__):
            x.fecho = 0.
            for q in x.P:
                solto.ombreira(q)
                solto.poe_saia(q, solto.regra(q))
                q.faz()
            return x
        solto.balanca = so_regra
    if a.que == "medir":
        import medir_acoes as medir
        for n in a.nomes or FAZ:
            x = acao(n)
            if a.rapido:
                m = {l: [[], [], []] for l in ("Right", "Left")}
                for p_ in x.P:
                    for l in m:
                        for c, v in zip(m[l], X.punho_de(l, p_.R[l + "ForeArm"], p_.R[l + "Hand"])[1:]):
                            c.append(v)
                pior = {l: [(round(float(max(v, key=abs))), int(np.argmax(np.abs(v))) + 1) for v in c[:2]] for l, c in m.items()}
                print("   punhos, pior dobra e desvio (graus, quadro)", pior)
            print(f"== {n}", f"fecho dos soltos {x.fecho:.2f} graus" if x.ciclo else "")
            for l, q, c in x.contas:
                if c["erro"] > 12 or c["falta"] > .004:
                    print(f"   {l[0]} q{q}: mão a {c['erro']:.0f} graus do pedido, faltam {c['falta'] * 1000:.0f} mm; tor {c['tor']:.0f} dob {c['dobra']:.0f} dev {c['desvio']:.0f}")
            for k, v in {**medir.corpo(x, a.pesado and not a.rapido), **medir_arma(n, x, a.pesado)}.items():
                print("  ", k, v)
    elif a.que == "provar":
        nomes = a.nomes[1:] or list(FAZ)
        X.Glb(X.GLBS / "bruxa-do-fogo_leve.glb").so_esqueleto().com_acoes(_clipes(nomes)).grava(a.nomes[0])
        pathlib.Path(a.nomes[0]).with_suffix(".json").write_text(json.dumps(dict(acoes=B.EFEITOS | efeitos([n for n in nomes if n in FAZ]))))
    else:
        nomes = a.nomes or list(FAZ)
        X.Glb(X.GLBS / "bruxa-do-fogo_leve.glb").so_esqueleto().com_acoes([c for c in B.clipes_de(B.SAIDA) if c[0] not in nomes] + _clipes(nomes)).grava(B.SAIDA)
        f = B.SAIDA.with_name("bruxa_efeitos.json")
        e = json.loads(f.read_text())
        e["acoes"].update(json.loads(json.dumps(efeitos(nomes))))
        f.write_text(json.dumps(e, ensure_ascii=False, indent=1) + "\n")
        import para_fbx
        para_fbx.grava(AQUI / "bruxa-do-fogo_leve.fbx", B.SAIDA.with_suffix(".fbx"), B.SAIDA, malha=False)


def _clipes(nomes):
    return [(n, (acao(n).q - 1) / X.FPS, *X.locais(acao(n).P)) for n in nomes]


if __name__ == "__main__":
    main()
