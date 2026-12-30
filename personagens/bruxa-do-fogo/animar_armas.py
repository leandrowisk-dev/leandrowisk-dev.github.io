"""As ações da Bruxa do Fogo com arma: varinha (`wand`), orbe (`orb`), livro (`book`) e cajado (`2h`).

    python3 personagens/bruxa-do-fogo/animar_armas.py provar SAIDA.glb [ação ...]   # esqueleto e clipes, para ver em animacoes/previa.js
    ... animar_armas.py medir [ação ...] [--pesado]                                  # corpo, punhos, mãos na haste, arma contra o corpo, chama à cara
    ... animar_armas.py exportar                                                     # junta-as a acoes/bruxa_acoes.glb e .fbx e a bruxa_efeitos.json; as outras ficam como estão
Depois: `animar.py juntar`.

As oito ações de `animar.py` não mudam. Aqui os ciclos partem dos canais das de lá e trocam o que a arma pede; a pega está em `armas_mao.py`."""
import argparse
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
sys.path.insert(0, str(AQUI))

import numpy as np  # noqa: E402
from scipy.spatial.transform import Rotation  # noqa: E402

import animar as B  # noqa: E402
import armas_mao as M  # noqa: E402
import mexer as X  # noqa: E402
import solto  # noqa: E402
from animar import mist  # noqa: E402
from armas_mao import AcaoArma, dedos_de  # noqa: E402
from mexer import A, MAO, Curva, giro, unit  # noqa: E402

_feitas = {}


def _guardada(n, faz):
    """Com BRUXA_CACHE=<pasta>, uma ação já feita com o mesmo código não se refaz."""
    pasta = os.environ.get("BRUXA_CACHE")
    if not pasta:
        return faz()
    src = "".join((AQUI / f).read_text() for f in ("mexer.py", "solto.py", "armas_mao.py", "armas.json")) + (AQUI / "animar.py").read_text().split("EFEITOS =")[0]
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
        g += ["idle_wand"]
    if n.startswith("orb"):
        g += ["_orbe", "_na_palma", "_lugar_do_orbe"]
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
VARA = dedos_de("varinha")
GUARDA_V = dict(punho=(-.335, -.345, 1.135), cot=(-.55, .48, -.68), rumo=(-.26, -.82, .50), palma=(.93, -.10, -.30))


def idle_wand():
    """O parado dela, com a varinha à frente: a ponta desenha um oito pequeno, sem parar. A mão esquerda fica na anca."""
    a = deriva("idle_wand-loop", "idle-loop")
    a.poe(dedos_D=VARA)
    K = []
    for q in (1, 17, 33, 49, 65, 81):
        f = 2 * math.pi * (q - 1) / 96
        K.append((q, dict(GUARDA_V, punho=A(*GUARDA_V["punho"]) + A(.012 * math.cos(f), .010 * math.sin(f), .012 * math.sin(f - .9)), rumo=A(*GUARDA_V["rumo"]) + A(.13 * math.sin(f), 0, .10 * math.sin(2 * f)))))
    a.braco("Right", K)
    return solto.balanca(a.feita())


def walk_wand():
    """O andar dela; a varinha vai à frente, baixa, e corta o ar devagar com o passo."""
    a = deriva("walk_wand-loop", "walk-loop")
    a.poe(dedos_D=VARA)
    c = dict(cot=(-.55, .62, -.55), palma=(.92, -.10, -.35))
    a.braco("Right", [(2.5, dict(c, punho=(-.395, -.190, 1.020), rumo=(-.42, -.84, .34))), (11.5, dict(c, punho=(-.378, -.245, 1.055), rumo=(-.34, -.86, .38))),
                      (20.5, dict(c, punho=(-.350, -.305, 1.070), rumo=(-.22, -.86, .46))), (29.5, dict(c, punho=(-.378, -.245, 1.050), rumo=(-.32, -.86, .38)))])
    return solto.balanca(a.feita())


def run_wand():
    """O correr dela; a varinha vai para trás e para fora, como quem já traz o próximo golpe armado."""
    a = deriva("run_wand-loop", "run-loop")
    a.poe(dedos_D=VARA)
    c = dict(cot=(-.60, .78, -.10), palma=(.90, -.05, -.40))
    a.braco("Right", [(1.8, dict(c, punho=(-.405, -.095, .985), rumo=(-.62, -.76, .18))), (6.8, dict(c, punho=(-.395, -.215, 1.020), rumo=(-.52, -.82, .24))),
                      (11.8, dict(c, punho=(-.355, -.365, 1.060), rumo=(-.38, -.86, .34))), (16.8, dict(c, punho=(-.395, -.215, 1.020), rumo=(-.52, -.82, .24)))])
    return solto.balanca(a.feita())


def wand_1():
    """De baixo para cima (0,12 s): a anca direita empurra, o ombro vem atrás e a mão sobe da coxa num corte curto; a ponta estala no alvo à altura do ombro.
    A mão esquerda larga a anca e abre-se para trás, de contrapeso."""
    a, r = golpe("wand_1", 22, "idle_wand-loop")
    corpo(a, bacia=[(2.6, (-.010, .030, -.030), "p"), (4.6, (-.022, -.045, -.022)), (6.4, (-.026, -.070, -.026), "p"), (10.5, (-.022, -.060, -.024)), (17, (-.004, -.012, -.006))],
          bgiro=[(2.5, (1, 2, -22), "p"), (4.6, (3, 3, 12)), (6.2, (4, 4, 21), "p"), (10.5, (3, 3, 17)), (17, (1, 1, 4))],
          coluna=[(2.8, (7, 4, -13), "p"), (4.8, (2, -3, 12)), (6.6, (-1, -5, 20), "p"), (11, (0, -4, 16)), (17.5, (0, -1, 4))],
          cab=[(3, (-3, 0, 0)), (6.4, (-6, -1, 2)), (11, (-6, 0, 3)), (18, (-7, 1.4, 3))],
          ombro_D=[(2.8, (-10, -4), "p"), (4.8, (10, 2)), (6.6, (15, 3), "p"), (11, (12, 2)), (17, (2, 0))], ombro_E=[(2.8, (8, 0), "p"), (6.6, (-12, 2), "p"), (12, (-9, 1)), (18, (-1, 0))],
          dedos_E=[(3, mist("anca", "solta", .8)), (6, mist("aberta", "solta", .3), "p"), (12, mist("aberta", "solta", .5)), (19, MAO["anca"])])
    bracos(a, Right=[(2.7, dict(punho=(-.375, .020, 1.030), cot=(-.35, .90, -.10), rumo=(-.42, -.62, -.66), palma=(.80, -.30, .30)), "p"),
                     (3.7, dict(punho=(-.370, -.290, 1.075), cot=(-.50, .75, -.45), rumo=(-.30, -.92, -.24), palma=(.80, -.10, -.10))),
                     (4.6, dict(punho=(-.265, -.560, 1.225), cot=(-.60, .45, -.65), rumo=(-.02, -.99, .08), palma=(.75, .05, -.55)), "m"),
                     (6.0, dict(punho=(-.190, -.570, 1.450), cot=(-.75, .20, -.60), rumo=(.08, -.80, .60), palma=(.72, .22, -.55)), "p"),
                     (9.5, dict(punho=(-.205, -.560, 1.420), cot=(-.75, .22, -.60), rumo=(.05, -.84, .54), palma=(.75, .15, -.55))),
                     (14.5, dict(punho=(-.310, -.430, 1.170), cot=(-.58, .48, -.66), rumo=(-.18, -.90, .36), palma=(.80, -.10, -.55)))],
           Left=[(3, dict(B.ANCA_E, punho=(.300, -.090, .140))), (6.4, dict(punho=(.420, .060, 1.060), cot=(.40, .85, -.10), mao=(62, -8, 0)), "p"), (11, dict(punho=(.410, .040, 1.040), cot=(.45, .85, -.10), mao=(62, -4, 0))),
                 (17, dict(B.ANCA_E, punho=(.295, -.070, .125)))])
    a.poe(tomba_D=[(1, 0, "p"), (2.8, 0, "p"), (6.2, 20, "p"), (11, 17), (17, 0, "p")])
    return acaba(a, 1.4, 7, 7)


def wand_2():
    """Do alto e do outro lado (0,12 s): enrola-se para a esquerda com a mão junto à orelha esquerda e desenrola-se: a anca abre primeiro, o cotovelo passa alto
    e a varinha chicoteia por cima, para a frente. Acaba aberta, de perfil, com a trança a dar a volta."""
    a, r = golpe("wand_2", 24, "idle_wand-loop")
    corpo(a, bacia=[(2.6, (.006, .010, -.040), "p"), (4.6, (-.010, -.050, -.010)), (6.6, (-.018, -.060, .002), "p"), (11, (-.016, -.050, -.002)), (18, (-.002, -.008, -.004))],
          bgiro=[(2.5, (3, -2, 24), "p"), (4.6, (3, 2, 2)), (6.6, (2, 4, -14), "p"), (11, (2, 3, -11)), (18, (0, 1, -2))],
          coluna=[(2.8, (4, -6, 22), "p"), (4.8, (6, 3, 8)), (6.9, (4, 6, -8), "p"), (11.5, (3, 5, -6)), (18.5, (0, 1, -1))],
          cab=[(3, (-3, -1, 0)), (6.6, (-4, 1, 0)), (12, (-5, 1, 1)), (19, (-7, 1.4, 3))],
          ombro_D=[(2.8, (16, 6), "p"), (4.8, (10, 7)), (6.8, (2, 4), "p"), (12, (2, 3)), (19, (0, 0))], ombro_E=[(2.8, (-10, 2), "p"), (6.8, (10, 2), "p"), (13, (7, 1)), (19, (0, 0))],
          dedos_E=[(3, mist("anca", "solta", .6)), (6.5, mist("aberta", "solta", .5)), (13, MAO["solta"]), (20, MAO["anca"])])
    bracos(a, Right=[(2.7, dict(punho=(.020, -.330, 1.400), cot=(-.75, -.45, -.50), rumo=(.72, .10, .68), palma=(-.10, .80, -.30)), "p"),
                     (3.7, dict(punho=(-.140, -.480, 1.440), cot=(-.85, -.10, -.50), rumo=(.40, -.45, .80), palma=(.45, .70, -.20))),
                     (4.6, dict(punho=(-.300, -.560, 1.330), cot=(-.80, .20, -.60), rumo=(-.02, -.99, .10), palma=(.75, .0, -.65)), "m"),
                     (6.2, dict(punho=(-.385, -.430, 1.225), cot=(-.75, .30, -.60), rumo=(-.24, -.96, -.10), palma=(.30, .0, -.95)), "p"),
                     (10, dict(punho=(-.375, -.420, 1.215), cot=(-.75, .30, -.60), rumo=(-.22, -.96, -.02), palma=(.35, .0, -.93))),
                     (15.5, dict(punho=(-.360, -.365, 1.160), cot=(-.62, .45, -.65), rumo=(-.30, -.90, .28), palma=(.65, -.20, -.70)))],
           Left=[(3, dict(punho=(.330, .030, 1.060), cot=(.45, .85, -.10), mao=(62, 0, 0))), (6.6, dict(punho=(.330, -.260, 1.080), cot=(.70, .60, -.35), ded=(-.25, -.92, .15), palma=(-.75, .10, -.60)), "p"),
                 (11, dict(punho=(.335, -.230, 1.060), cot=(.72, .60, -.30), ded=(-.25, -.92, .05), palma=(-.80, .10, -.50))), (18, dict(B.ANCA_E, punho=(.295, -.075, .125)))])
    return acaba(a, 1.4, 8, 8)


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
ORBE_VAI, ORBE_BATE, ORBE_VOLTA = 9, 16, 30


def orb_1():
    """Puxa o orbe à volta da anca, com o corpo a enrolar, e empurra-o com a palma, o braço e o ombro todos atrás dela (0,27 s). Fica de braço estendido a guiá-lo; chama-o
    com um puxão curto da mão e recebe-o na palma, cedendo um pouco."""
    a, r = golpe("orb_1", 40, "idle-loop")
    corpo(a, bacia=[(5, (-.030, .045, -.045), "p"), (9, (-.040, -.110, -.055)), (12, (-.040, -.140, -.060), "p"), (20, (-.035, -.115, -.048)), (25, (-.020, -.035, -.020)), (30.5, (-.012, .015, -.030), "p"), (36, (-.003, .003, -.008))],
          bgiro=[(5, (0, 3, -26), "p"), (9, (5, 3, 14)), (11.5, (7, 3, 24), "p"), (20, (6, 3, 20)), (25.5, (2, 1, 2)), (30.5, (-1, 1, -5), "p"), (37, (0, 0, 0))],
          coluna=[(5.3, (5, 4, -22), "p"), (9.2, (4, -4, 14)), (12, (4, -6, 24), "p"), (20, (4, -5, 20)), (26, (0, -1, 2)), (31, (2, 1, -5), "p"), (37, (0, 0, 0))],
          cab=[(5.5, (-1, 0, 0)), (12, (-4, -1, 3)), (21, (-6, 0, 3)), (31, (-3, 1, 0)), (37, (-7, 1.4, 3))],
          ombro_D=[(5.2, (-14, 2), "p"), (9, (10, 1)), (11.5, (17, 1), "p"), (20, (14, 1)), (26, (0, 2)), (31, (-3, 0), "p")], ombro_E=[(5.2, (12, 0), "p"), (11.5, (-12, 2), "p"), (21, (-9, 2)), (30, (2, 0))],
          dedos_D=[(5, mist("garra", "concha", .6)), (8.6, MAO["aberta"], "p"), (16.5, mist("aberta", "garra", .2)), (20.5, mist("garra", "punho", .45), "p"), (24.5, MAO["aberta"]), (30, mist("aberta", "garra", .6)), (32, mist("garra", "concha", .3)), (37, MAO["garra"])],
          dedos_E=[(5, mist("anca", "solta", .8)), (10, mist("aberta", "solta", .4), "p"), (22, mist("aberta", "solta", .6)), (33, MAO["anca"])])
    bracos(a, Right=[(3, dict(punho=(-.460, -.100, 1.070), cot=(-.45, .80, -.40), ded=(-.80, -.35, .10), palma=(-.10, .05, .99))),
                     (5.4, dict(punho=(-.480, .060, 1.085), cot=(-.30, .90, -.20), ded=(-.90, .05, .20), palma=(.15, -.10, .98)), "p"),
                     (7.4, dict(punho=(-.400, -.200, 1.150), cot=(-.60, .75, -.25), mao=(75, -8, 0))),
                     (9, dict(punho=(-.255, -.560, 1.270), cot=(-.75, .40, -.50), ded=(-.25, -.70, .67), palma=(.05, -.70, -.70)), "m"),
                     (11, dict(punho=(-.215, -.650, 1.300), cot=(-.75, .35, -.55), ded=(-.20, -.70, .68), palma=(.05, -.70, -.71)), "p"),
                     (17, dict(punho=(-.215, -.630, 1.300), cot=(-.75, .35, -.55), ded=(-.15, -.78, .60), palma=(.10, -.62, -.78))),
                     (20.5, dict(punho=(-.255, -.540, 1.290), cot=(-.75, .40, -.50), ded=(-.10, -.85, .50), palma=(.30, -.55, -.75)), "p"),
                     (25, dict(punho=(-.350, -.360, 1.170), cot=(-.60, .55, -.55), ded=(-.30, -.80, .45), palma=(.05, -.45, .88))),
                     (30, dict(punho=(-.390, -.290, 1.120), cot=(-.55, .60, -.58), ded=(-.40, -.75, .25), palma=(.02, -.18, .98))),
                     (32.5, dict(punho=(-.400, -.225, 1.055), cot=(-.50, .68, -.54), ded=(-.42, -.74, .24), palma=(.02, -.16, .98)), "p")],
           Left=[(5.4, dict(punho=(.300, -.330, 1.170), cot=(.80, .40, -.40), ded=(-.25, -.92, .25), palma=(-.60, .10, -.75)), "p"), (11.5, dict(punho=(.430, .050, 1.060), cot=(.45, .85, -.10), mao=(62, -6, 0)), "p"), (21, dict(punho=(.415, .030, 1.050), cot=(.45, .85, -.10), mao=(62, -4, 0))),
                 (30, dict(B.ANCA_E, punho=(.300, -.080, .130)))])
    a.poe(tomba_D=[(1, 0, "p"), (6, 0, "p"), (11, 32, "p"), (20, 28), (27, 0, "p")])
    acaba(a, 2.2, 7, 10)
    a.orbe = _orbe(a)
    a.lugar = _lugar_do_orbe
    return a


def _na_palma(p, frente):
    """Centro do orbe preso à mão: por cima da palma; a empurrar, à frente dela. frente = 0..1."""
    H = p.R["RightHand"]
    t = M.lugar(p, "orbe")[1]
    c = M.ARMAS["orbe"]["encaixe"]["flutua"]["acima"]
    cima = A(c[0], -c[2], c[1])
    return t - cima + unit(unit(cima) * (1 - frente) - H[:, 2] * frente) * np.linalg.norm(cima)


def _orbe(a):
    """Centro do orbe em cada quadro da ação, no mundo."""
    from scipy.interpolate import CubicHermiteSpline
    N = a.n
    mao = np.array([_na_palma(p, X.suave(5, 7.5, q) * (1 - X.suave(12, 20, q))) for p, q in zip(a.P, a.q)])
    i, j = ORBE_VAI - 1, ORBE_VOLTA - 1
    v0, v1 = mao[i] - mao[i - 1], mao[j + 1] - mao[j]
    q = [ORBE_VAI, ORBE_BATE, 18.5, 21.5, 25.5, ORBE_VOLTA]
    Y = np.array([mao[i], (-.10, -3.0, 1.15), (.32, -2.98, 1.22), (.42, -2.35, 1.40), (.02, -1.30, 1.48), mao[j]])
    D = np.array([unit(Y[1] - Y[0]) * max(.22, np.linalg.norm(v0)), (.05, -.30, 0), (.17, .08, .05), (-.02, .24, .05), (-.11, .24, -.02), v1 + (-.05, .10, -.05)])
    k = CubicHermiteSpline(q, Y, D)
    return np.array([k(x) if ORBE_VAI < x < ORBE_VOLTA else mao[n] for n, x in enumerate(range(1, N + 1))])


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
T_VARA, T_LUME, T_FOGO = 4.6, 14.5, 14                                 # quadro do tiro da varinha, da bola do cajado e da coluna do livro


def _ponta(n, q, arma):
    """Onde está a chama da arma num quadro qualquer, no mundo."""
    a, i = acao(n), int(q) - 1
    f = q - int(q)
    p = [M.chama(a.P[k], arma) for k in (i, min(i + 1, a.n - 1))]
    return [round(float(v), 3) for v in p[0] * (1 - f) + p[1] * f]


def efeitos(nomes):
    V = lambda n: dict(t=S(T_VARA), dir=[0, -1, 0], vel=16, em=_ponta(n, T_VARA, "varinha"), tamanho=.13)  # noqa: E731
    pes = lambda n: B.EFEITOS[n]["pes"]  # noqa: E731
    so = lambda n, *k: {x: B.EFEITOS[n][x] for x in ("vel", "pes", "passos", "emissao") if x in B.EFEITOS[n]}  # noqa: E731
    apagada = [[0, 0]]
    F = {
        "idle_wand-loop": lambda: dict(arma=[[0, 1], [.8, .85], [1.6, 1], [2.4, .88], [3.2, 1]], mao=apagada, **so("idle-loop")),
        "walk_wand-loop": lambda: dict(arma=[[0, .9]], mao=apagada, **so("walk-loop")),
        "run_wand-loop": lambda: dict(arma=[[0, .7]], mao=apagada, **so("run-loop")),
        "wand_1": lambda: dict(arma=[[0, 1], [S(3), 1.6], [S(4.5), 3], [S(4.8), .2], [S(9), .3], [S(17), 1]], mao=apagada, pes=[[0, .45], [S(4), .9], [S(11), .8], [S(19), .45]], tiros=[V("wand_1")], encadeia=[S(11.5), "wand_2"]),
        "wand_2": lambda: dict(arma=[[0, 1], [S(3), 1.6], [S(4.5), 3], [S(4.8), .2], [S(9), .3], [S(18), 1]], mao=apagada, pes=[[0, .45], [S(4), .9], [S(12), .8], [S(20), .45]], tiros=[V("wand_2")], encadeia=[S(12.5), "wand_1"]),
        "orb_1": lambda: dict(arma=[[0, 1], [S(5), .8], [S(9), 1.3], [S(ORBE_BATE), 1.6], [S(18), .9], [S(30), .9], [S(34), 1]], mao=apagada, pes=[[0, .45], [S(6), .8], [S(9), 1.2], [S(20), .8], [S(34), .45]],
                              orbe=dict(solta=S(ORBE_VAI), impacto=S(ORBE_BATE), apanha=S(ORBE_VOLTA), voltas=5, centro=[[S(k + 1), *(round(float(v), 3) for v in c)] for k, c in enumerate(acao("orb_1").orbe)]),
                              aro=[dict(t=S(ORBE_BATE), dura=.45, em=[-.10, -3.0], raio=.9, alto=.35)]),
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
