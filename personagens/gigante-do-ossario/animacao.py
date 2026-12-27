"""As ações da Besta do Ossário.

    python3 personagens/gigante-do-ossario/animacao.py provar SAIDA.glb [ação ...]   # a leve com as ações, para ver; não mexe nos ficheiros
    ... animacao.py medir [ação ...]                                                  # apoios, juntas, emendas, o que pende
    ... animacao.py folgas ação ["range(1,91)"]                                       # o que se toca ou quase, em mm
    ... animacao.py exportar [cheia] [leve]                                           # as ações dentro dos .glb e .fbx; depois de `modelo.py`, correr sempre isto
    ... animacao.py conferir PASTA                                                    # prova contra uma cópia dos quatro ficheiros sem ações
Quadro q = (q - 1) / 30 s. Metros e graus; frente = -Y; esquerda dela = +X."""
from __future__ import annotations

import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parents[1] / "personagens")]

import numpy as np  # noqa: E402

import mexer as X  # noqa: E402
import postura as PO  # noqa: E402

A, lado, euler = PO.A, PO.lado, PO.euler
ORDEM = ("spawn", "idle-loop", "walk-loop", "stomp-loop", "death", "hit")
_feitas = {}


def acao(nome):
    if nome not in _feitas:
        _feitas[nome] = FAZ[nome]()
    return _feitas[nome]


# ---------------------------------------------------------------- golpe
def _soco(l, c, g):
    """Chaves (quadro, centro do punho, giro da mão) -> canais do nó dos dedos."""
    return [(q, X.no_de(l, PO.A(*p) * PO.A(lado(l), 1, 1), euler(*(np.array(r, float) * PO.A(1, lado(l), lado(l))))), *m) for (q, p, *m), (_, r, *_) in zip(c, g)]


# Meio ciclo, contado do acerto (0). Valores para o punho ESQUERDO activo; o direito é o espelho.
def _meio(l):
    v = dict(
        bacia=[(-31, (-.05, .04, -.12)), (-24, (-.10, .18, -.20)), (-18.5, (-.12, .27, -.265)), (-12, (-.12, .275, -.272)), (-6.5, (-.12, .275, -.285), "p"), (-4, (-.08, .14, -.19)), (-2, (-.03, .02, -.08)), (0, (.02, -.07, -.05)), (2.4, (.03, -.09, -.20), "p"), (7, (.01, -.03, -.09)), (10, (0, .00, -.06))],
        peito=[(-31, (2, -4, 1)), (-24, (-11, -10, 7)), (-18.5, (-26, -14, 11)), (-12, (-26.6, -14.5, 11.5)), (-6.5, (-27.6, -15.5, 12.5), "p"), (-4, (-19, -9, 5)), (-2, (-4, -1, -3)), (0, (8, 5, -8)), (2.4, (14, 4, -8), "p"), (7, (6, 1, -3)), (10, (2, 0, 0))],
        cab=[(-30, (4, 0, -8)), (-24, (0, -3, -18)), (-18, (-8, -5, -25)), (-12, (-9, -6, -26)), (-7, (-12, -6, -26), "p"), (-4, (-8, -4, -24)), (-2, (0, 0, -19)), (0, (6, 3, -13)), (2, (11, 4, -9), "p"), (5, (5, 1, -5)), (8, (2, 0, -2)), (10, (3, 0, 0))],
        pesc=[(-30, (3, 0, -3)), (-18, (-2, 0, -9)), (-7, (-4, 0, -10), "p"), (-2, (0, 0, -6)), (2, (3, 0, -2), "p"), (6, (2, 0, 0)), (10, (2, 0, 0))],
        queixo=[(-30, -4), (-22, 2), (-16, 9), (-7, 12), (-3, 16, "p"), (0, -11), (1, -12.4, "p"), (3, -6, "p"), (6, -12, "p"), (10, -8)])
    if l == "E":                                             # o esquerdo é mais torcido e raivoso: gancho de ombro, boca toda aberta, e um segundo empurrão depois de bater
        v["peito"] = [(-31, (2, -5, 2)), (-24, (-11, -11, 8)), (-18.5, (-25, -15.5, 12.5)), (-12, (-25.6, -16, 13)), (-6.5, (-27.5, -17, 14.5), "p"), (-4, (-18, -11, 7)), (-2, (-4, -1, -4)), (0, (8, 7, -11)), (2.4, (13, 6, -12), "p"), (4.4, (10, 4, -8)), (6, (12, 5, -7), "p"), (10, (2, 0, 0))]
        v["bacia"] = v["bacia"][:7] + [(2.4, (.03, -.09, -.18), "p"), (4.4, (.03, -.06, -.13)), (6, (.03, -.08, -.17), "p"), (10, (0, .00, -.06))]
        v["cab"] = [(-30, (6, 0, -8)), (-24, (4, -4, -18)), (-18, (-8, -10, -23)), (-12, (-12, -12, -24)), (-7, (-17, -13, -24), "p"), (-4, (-10, -6, -23)), (-2, (0, 0, -19)), (0, (4, 5, -14)), (2, (9, 7, -11), "p"), (4.4, (4, 4, -8)), (6, (9, 3, -6), "p"), (10, (3, 0, 0))]
        v["queixo"] = [(-30, -6), (-22, 0), (-16, 13), (-7, 17), (-3, 19, "p"), (0, -11), (1, -12.4, "p"), (3, -4, "p"), (6, -12.4, "p"), (10, -8)]
    act = dict(
        esc=[(-34, (0, 0, .0)), (-30, (0, .01, .03)), (-24, (.02, .02, .05)), (-18, (.02, .03, .06)), (-7, (.02, .04, .06), "p"), (-3, (.02, -.02, .04)), (0, (0, -.03, 0)), (2, (0, .02, .06), "p"), (6, (0, .0, .02)), (9, (0, 0, .01))],
        escg=[(-34, (0, 0, 0)), (-24, (-8, 0, 0)), (-18, (-11, 0, 0)), (-7, (-12, 0, 0), "p"), (-3, (0, 0, 0)), (0, (4, 0, 0)), (9, (0, 0, 0))],
        dedos=[(-34, 0), (-30, -14), (-23, -6), (-17, 30), (-7, 40, "p"), (-1, 26), (0, 0, "p"), (9, 0)])
    pil = dict(
        esc=[(-34, (0, 0, .02)), (-28, (-.02, .04, .03)), (-22, (-.05, .10, .0)), (-18, (-.05, .13, -.01)), (-6, (-.05, .14, -.015), "p"), (-2, (-.02, .02, 0)), (0, (0, 0, .01)), (2, (0, 0, .05), "p"), (6, (0, 0, .01)), (9, (0, 0, 0))],
        escg=[(-34, (0, 0, 0)), (9, (0, 0, 0))],
        dedos=[(-34, 0), (9, 0)])
    c = [(-34.6, (.60, -1.20, .40)), (-30.5, (.76, -1.14, .62)), (-27, (1.42, -1.16, 1.26)), (-24, (1.93, -.98, 2.08)), (-21, (2.00, -.42, 2.94)), (-18.3, (1.82, .10, 3.38)), (-12, (1.80, .15, 3.42)), (-6.2, (1.78, .22, 3.45), "p"),
         (-5, (1.80, .15, 3.45)), (-4, (1.86, -.28, 3.38)), (-3, (1.90, -1.08, 3.02)), (-2, (1.74, -1.70, 2.20)), (-1, (1.24, -1.66, 1.24)), (0, (.60, -1.20, .40), "c")]
    g = [(-34.6, (0, 0, 0)), (-30.5, (20, 0, 0)), (-27, (14, 0, 0)), (-24, (-34, 0, 0)), (-21, (-98, 0, 0)), (-18.3, (-120, 0, 0)), (-12, (-123, 0, 0)), (-6.2, (-129, 0, 0), "p"),
         (-5, (-131, 0, 0)), (-4, (-124, 0, 0)), (-3, (-94, 0, 0)), (-2, (-54, 0, 0)), (-1, (-22, 0, 0)), (0, (0, 0, 0), "c")]
    # por onde passa o cotovelo: sai para o lado, fica alto e à frente do punho, e é ele que desce primeiro
    act["cot"] = [(-34.5, (1.04, -.37, 1.05)), (-31, (1.20, -.40, 1.10)), (-28, (1.55, -.42, 1.40)), (-25, (1.80, -.40, 1.85)), (-22, (1.78, -.33, 2.25)), (-18.3, (1.67, -.25, 2.47)), (-6.2, (1.63, -.23, 2.53)),
                  (-4, (1.72, -.55, 2.50)), (-3, (1.74, -.95, 2.25)), (-2, (1.76, -1.10, 1.85)), (-1, (1.62, -.95, 1.35)), (0, (1.30, -.60, .95)), (2, (1.22, -.45, .85)), (9, (1.06, -.38, 1.02))]
    act["guia"] = [(-34.5, 0, "p"), (-31, 1, "p"), (1, 1, "p"), (9, 0, "p")]
    return v, act, pil, c, g


def stomp():
    n = 91
    a = X.Acao("stomp-loop", n, True)
    volta = lambda q: (q - 1) % 90 + 1  # noqa: E731
    K = {k: [] for k in ("bacia", "peito", "cab", "pesc", "queixo")}
    K |= {k + l: [] for k in ("esc_", "escg_", "cot_", "guia_", "dedos_", "mao_", "maog_") for l in "ED"}
    esp_t, esp_r = A(-1, 1, 1), A(1, -1, -1)
    for l, q0 in (("D", 22), ("E", 67)):
        v, act, pil, c, g = _meio(l)
        o = "E" if l == "D" else "D"
        d = l == "D"
        for k, ch in v.items():
            f = 1 if k == "queixo" or not d else esp_t if k == "bacia" else esp_r
            K[k] += [(volta(q0 + t), np.asarray(x, float) * f, *m) for t, x, *m in ch]
        for alvo, tab in ((l, act), (o, pil)):
            s = A(lado(alvo), 1, 1)
            for k, ch in tab.items():
                f = 1 if k in ("dedos", "guia") else A(1, lado(alvo), lado(alvo)) if k == "escg" else s
                K[k + "_" + alvo] += [(volta(q0 + t), np.asarray(x, float) * f, *m) for t, x, *m in ch]
        K["mao_" + l] += [(volta(q0 + t), x, *m) for t, x, *m in _soco(l, c, g)]
        K["maog_" + l] += [(volta(q0 + t), np.asarray(x, float) * A(1, lado(l), lado(l)), *m) for t, x, *m in g]
        # no chão de um acerto até à subida seguinte
        fim = q0 - 34.6 + 90
        K["mao_" + l] += [(volta(fim - .4), K["mao_" + l][-1][1])]
        K["maog_" + l] += [(volta(fim - .4), (0, 0, 0))]
        for q in range(q0, int(fim) + 1):
            a.chao["mao_" + l][volta(q) - 1] = True
    a.poe(**K)
    a.chao["pe_E"][:] = a.chao["pe_D"][:] = True
    # os calcanhares levantam-se quando o corpo se atira para a frente e batem depois do punho
    for l, q0 in (("D", 22), ("E", 67)):
        o = "E" if l == "D" else "D"
        for pe, alto in ((l, 16), (o, 9)):
            k = [(volta(q0 + t), (x * alto, 0, 0), *m) for t, x, *m in ((-6, 0, "p"), (-2, .7), (0, 1, "p"), (2, .35), (3, 0, "c"), (9, 0))]
            a.soma(**{"peg_" + pe: k})
            a.c["dpe_" + pe] = -a.c["peg_" + pe][:, :1]
    # força a segurar: um tremor miúdo no aviso, a morrer antes da queda
    for q0 in (4, 49):
        f = X.suave(q0 - 1, q0 + 3, a.q) * (1 - X.suave(q0 + 10, q0 + 13, a.q))
        a.soma(peito=np.stack([f * .35 * np.sin(a.q * 2.3), f * .3 * np.sin(a.q * 1.9 + 1), 0 * f], 1), cab=np.stack([f * .9 * np.sin(a.q * 2.6), f * .8 * np.sin(a.q * 2.1), 0 * f], 1), queixo=f * 1.6 * np.sin(a.q * 2.9))
    _fim_de_ciclo(a)
    a.soma(crista=np.c_[X.mola(a.c["peito"][:, :2] * A(1, .8) + np.c_[a.c["bacia"][:, 2] * -40, np.zeros(n)], 3.4, .22, True, .55), np.zeros(n)])
    a.c["crista"] = np.clip(a.c["crista"], -6, 6)
    X.pendurar(a.rolar().faz())
    return a


def _fim_de_ciclo(a):
    for k in a.c:
        a.c[k][-1] = a.c[k][0]
    for k in a.chao:
        a.chao[k][-1] = a.chao[k][0]


# ---------------------------------------------------------------- andar
def walk():
    """Gorila pesado: pousam pé E 1, punho E 10, pé D 19, punho D 28; cada um fica 23 quadros no chão."""
    n, v, T, dura = 37, 1.6, 36, 22
    a = X.Acao("walk-loop", n, True)
    a.vel = v
    a.poe(pino=1.)
    d = v / 30
    volta = lambda q: (q - 1) % T + 1  # noqa: E731
    cic = lambda *c: X.curva([(volta(q), *r_) for q, *r_ in c], n, True)  # noqa: E731
    for m, l, q0 in (("pe", "E", 1), ("mao", "E", 10), ("pe", "D", 19), ("mao", "D", 28)):
        s = lado(l)
        mao = m == "mao"
        y0, x0 = (-1.74, 1.00 * s) if mao else (.02, .66 * s)
        P, G, D = np.zeros((n, 3)), np.zeros((n, 3)), np.zeros((n, 1))
        y1 = y0 + d * dura
        # no ar: (fração do voo, x, y, z acima do apoio)
        if mao:
            K = X.curva([(1, (x0, y1, .03)), (1 + 14 * .16, (x0 * 1.03, y1 + .05, .13)), (1 + 14 * .48, (x0 * 1.14, y1 * .52 + y0 * .48, .29)), (1 + 14 * .80, (x0 * 1.06, y0 - .03, .24)), (15, (x0, y0, .03), "c")], 15)
            R = X.curva([(1, 32), (3.5, 52), (7, 34), (11.5, -14), (15, -12)], 15)
            F = X.curva([(1, -22), (4, -12), (8, 6), (12, -10), (15, -8)], 15)
            Rc = X.curva([(1, -12), (3, 0, "p"), (13, 2), (18, 11), (23, 32)], 23)
            Fc = X.curva([(1, -8), (3, 0, "p"), (14, -2), (23, -22)], 23)
        else:
            K = X.curva([(1, (x0, y1, .05)), (1 + 14 * .2, (x0 * 1.01, y1 + .03, .15)), (1 + 14 * .55, (x0 * 1.10, y1 * .42 + y0 * .58, .20)), (1 + 14 * .85, (x0 * 1.04, y0 - .02, .15)), (15, (x0, y0, .05), "c")], 15)
            R = X.curva([(1, 34), (4, 46), (8, 18), (12, -9), (15, -7)], 15)
            F = X.curva([(1, -34), (5, -10), (9, 4), (15, 0)], 15)
            Rc = X.curva([(1, -7), (3.5, 0, "p"), (12, 0, "p"), (18, 13), (23, 34)], 23)
            Fc = -np.maximum(Rc, 0)
        for t in range(T + 1):
            i = volta(q0 + t) - 1
            if t <= dura:
                P[i], G[i, 0], D[i] = (x0, y0 + d * t, 0), Rc[t, 0], Fc[t]
                a.chao[f"{m}_{l}"][i] = True
            elif t < T:
                P[i], G[i, 0], D[i] = K[t - dura], R[t - dura, 0], F[t - dura]
        if not mao:
            G[:, 2] = 3 * s
        a.poe(**{f"{m}_{l}": P, ("maog_" if mao else "peg_") + l: G, ("dedos_" if mao else "dpe_") + l: D})
    # o peso cai em cada punho (10 e 28) de repente e sobe devagar; as ancas passam para o pé que pousou, com atraso
    a.poe(bacia=cic((4, (-.05, .02, -.06)), (9, (-.02, -.01, -.075)), (12.5, (.03, -.04, -.15)), (16, (.06, -.02, -.125)), (22, (.05, .02, -.06)), (27, (.02, -.01, -.075)), (30.5, (-.03, -.04, -.15)), (34, (-.06, -.02, -.125))),
          peito=cic((4, (-2.5, -3.5, 1)), (9.6, (0, 1.5, -7)), (12.5, (4, 7.5, -6)), (17, (1.5, 5, 0)), (22, (-2.5, 3.5, -1)), (27.6, (0, -1.5, 7)), (30.5, (4, -7.5, 6)), (35, (1.5, -5, 0))),
          bgiro=cic((3, (1, 2, -7)), (7, (0, 8, -4)), (13, (2, 4, 3)), (21, (1, -2, 7)), (25, (0, -8, 4)), (31, (2, -4, -3))),
          cab=cic((5, (0, -1, 1)), (10, (1, 0, -1.5)), (14, (7, 2.5, -1.5)), (18, (3, 1.5, 0)), (23, (0, 1, -1)), (28, (1, 0, 1.5)), (32, (7, -2.5, 1.5)), (36, (3, -1.5, 0))),
          pesc=cic((13, (0, 0, 2)), (31, (0, 0, -2))),
          queixo=cic((5, -7), (9.5, -4), (12, -11), (14.5, -5), (23, -8), (27.5, -4), (30, -11), (32.5, -5)),
          costelas=cic((4, 1.2), (12, -.6), (22, 1.2), (30, -.6)))
    for l, q0 in (("E", 10), ("D", 28)):                     # a omoplata carregada salta para cima e corre para trás com o braço
        s = lado(l)
        a.poe(**{"esc_" + l: cic((q0 - 2, (0, -.05, -.02)), (q0 + 1, (0, -.05, .01)), (q0 + 3.5, (.01 * s, -.02, .065)), (q0 + 11, (0, .02, .05)), (q0 + 20, (0, .055, .02)), (q0 + 27, (.01 * s, .02, -.02))),
                 "escg_" + l: cic((q0 - 1, (6, 0, 0)), (q0 + 4, (2, 0, 0)), (q0 + 12, (-3, 0, 0)), (q0 + 22, (-7, 0, 0)), (q0 + 29, (-1, 0, 0))),
                 "polo_" + l: A(.42 * s, .75, .05)})
    _fim_de_ciclo(a)
    a.poe(crista=np.c_[np.clip(X.mola(np.c_[a.c["peito"][:, 0] - a.c["bacia"][:, 2] * 45, a.c["peito"][:, 1]], 3.2, .2, True, .6), -5, 5), np.zeros(n)])
    a.rolar()
    for _ in range(3):                                       # a cabeça estabiliza: o pescoço gasta dois terços do sobe e desce do peito, com 1 quadro de atraso
        z = np.array([p.matrizes()["cabeca"][2, 3] for p in a.faz().P])[:-1]
        if _ == 0:
            quer = z.mean() + .36 * (np.roll(z, 1) - z.mean())
        d = np.clip((z - quer) / .0125, -9, 9)
        a.c["pesc"][:-1, 0] += d
        a.c["pesc"][-1] = a.c["pesc"][0]
    X.pendurar(a.faz())
    return a


# ---------------------------------------------------------------- parada
def idle():
    """A pose do desenho a respirar fundo; a cabeça procura, o peso passa de um punho ao outro, o queixo bate no 84."""
    n = 121
    a = X.Acao("idle-loop", n, True)
    for m in a.chao:
        a.chao[m][:] = True
    k = {"E": (1.28, -.42), "D": (-1.34, -.96)}
    for l, (x, y) in k.items():
        s = lado(l)
        a.poe(**{"mao_" + l: A(x - .10 * s, y - .38, .03), "polo_" + l: A(.25, .42, 0) if s > 0 else A(-.32, .44, 0)})
    a.poe(polop_E=A(.13, -.52, .18), polop_D=A(-.10, -.47, .18))
    R = euler(z=-2)
    for l, (x, y) in {"E": (.66, .92), "D": (-.74, 1.18)}.items():
        P = A(x, y, .22) + R @ (X.esp(X.BOLA, l) - X.esp(PO.PE, l))
        a.poe(**{"pe_" + l: A(P[0], P[1], .05), "peg_" + l: A(0, 0, -2)})
    c = lambda *k: X.curva(list(k), n, True)  # noqa: E731
    # fôlego: enche em 26 quadros, segura, despeja em 20 (0 vazio, 1 cheio; no quadro 1 está no meio, a encher)
    ar = c((1, 0), (24, 1), (30, 1), (52, 0), (61, 0), (82, .85), (88, .8), (110, 0), (117, 0))
    pes = c((1, 0), (16, .35), (44, 1), (62, .7), (84, -.7), (104, -.45))          # peso: + para o punho E
    a.poe(bacia=np.c_[pes[:, 0] * .08, -.02 * ar[:, 0], ar[:, 0] * .045 - np.abs(pes[:, 0]) * .02 - .01], peito=np.c_[-ar[:, 0] * 3.4, pes[:, 0] * 3.6, pes[:, 0] * -1.8], bgiro=np.c_[ar[:, 0] * .4, pes[:, 0] * -1.4, pes[:, 0] * 1.4], costelas=ar * 2)
    a.poe(esc_E=np.c_[ar * .0 + .03, .10 - .01 * ar, -.02 + ar * .028 + np.maximum(pes, 0) * .035], esc_D=np.c_[ar * .0 - .01, -.06 - .01 * ar, .02 + ar * .028 + np.maximum(-pes, 0) * .035])
    # procura: olha, pára, volta a olhar mais longe; desce o focinho antes de voltar
    a.poe(cab=c((1, (0, 8, 27)), (12, (1, 8, 26)), (22, (-5, 5, 17)), (31, (-4, 4, 15)), (44, (4, -1, -2)), (56, (3, -4, -10)), (66, (4, -4, -9.5)), (78, (-6, 0, 4)), (83, (-7, 1, 6)), (85.5, (0, 2, 8)), (90, (-3, 3, 10)), (104, (2, 7, 22)), (113, (1, 8.2, 26.6))),
          pesc=c((1, (0, 0, -17)), (22, (-3, 0, -10)), (44, (2, 0, 2)), (58, (3, 0, 6)), (66, (3, 0, 6)), (80, (-4, 0, -3)), (86, (0, 0, -5)), (104, (1, 0, -14)), (113, (0, 0, -16.8))),
          queixo=c((1, 0), (14, -2), (30, 3), (48, -3), (68, 0), (80, 10, "p"), (84, -12.4, "c"), (86, -8, "p"), (88.5, -12, "p"), (98, -4), (114, 0)))
    # o pescoço faz a sua parte da volta: no desenho dobra 17 graus para o lado contrário do que a cabeça ganha
    a.c["pesc"][:, 2] = -17 * a.c["cab"][:, 2] / 27
    _fim_de_ciclo(a)
    a.poe(crista=np.c_[np.clip(X.mola(np.c_[a.c["peito"][:, 0] + a.c["cab"][:, 0] * .25, a.c["peito"][:, 1]], 2.2, .25, True, .9), -4, 4), np.zeros(n)])
    X.pendurar(a.rolar().faz())
    return a


# ---------------------------------------------------------------- nascer
def spawn():
    """Fura a terra com a crista, crava um punho e depois o outro, iça-se em dois arranques, planta os pés, urra e sacode-se."""
    n = 46
    a = X.Acao("spawn", n)
    S = acao("stomp-loop")
    f = {k: v[76] for k, v in S.c.items()}                   # onde acaba: o quadro 77 do golpe
    a.poe(bacia=[(1, (0, .10, -3.80)), (4.5, (0, .06, -2.86)), (7.5, (0, .06, -2.70)), (9, (-.02, .05, -2.52)), (11, (0, .06, -2.54)), (13.2, (.02, .06, -2.20)), (15.5, (0, .10, -2.32)), (20.5, (.02, .10, -1.40)), (23.5, (0, .12, -1.30)), (25, (0, .13, -1.33)), (29.5, (.02, -.06, -.56)), (32, (.03, -.08, -.42)), (34, (.0, -.04, -.22)), (35.5, (-.02, -.04, -.13)), (39, (0, 0, -.05)), (43, (0, -.01, -.075)), (n, f["bacia"])],
          peito=[(1, (4, 0, 0)), (4.5, (-3, -3, 0)), (8, (0, 4, 3)), (10.5, (3, 7, 4)), (14, (4, -7, -4)), (16, (6, -2, 0)), (20.5, (-15, 5, 2)), (24, (-17, -3, -1)), (25.5, (-14, -4, -2)), (30, (-17, 2, 1)), (32.4, (-16.5, 1, 1)), (36, (9, 0, -2)), (38, (8, -5, -5)), (40.5, (3, 5, 5)), (43, (3, -2, -2)), (n, f["peito"])],
          bgiro=[(1, (0, 0, 0)), (14, (-6, 0, 0)), (20.5, (-24, 3, 0)), (25, (-26, -3, 0)), (30, (-12, 3, 2)), (32, (-8, 3, 2)), (36, (4, 0, -1)), (40, (1, 0, 0)), (n, S.c["peito"][76] * .35)],
          cab=[(1, (20, 0, 0)), (10, (18, 0, 0)), (16, (24, 0, 0)), (17.5, (10, 0, 0)), (20.5, (2, 2, 2)), (24, (0, -4, -5)), (26, (6, -4, -4)), (30, (-27, 3, 3)), (32.7, (-29, -2, -2)), (36, (12, -4, -6)), (37.8, (8, -8, -9)), (39.9, (6, 7.5, 8)), (42, (5, -4, -4)), (43.6, (4, 1, 1)), (n, f["cab"])],
          pesc=[(1, (10, 0, 0)), (16, (14, 0, 0)), (21, (8, 0, 0)), (30, (-6, 0, 0)), (32.5, (-7, 0, 0)), (36, (7, 0, 0)), (n, f["pesc"])],
          queixo=[(1, -12.4), (18, -12.4), (21, -6), (24, -11), (26, -12.4), (29.5, 18), (33.5, 20), (36, -10, "p"), (38, 2), (40, -4), (42, -10), (n, f["queixo"])],
          olhos=[(1, .02), (20, .02, "p"), (24, 1.12, "p"), (28, 1), (n, 1)],
          costelas=[(1, 0), (15, 0), (20, 2), (24, 0), (30, 2), (36, -1), (n, 0)])
    fe, fd = f["mao_E"], f["mao_D"]
    a.poe(mao_D=[(1, (-.95, -.90, -2.60)), (4, (-1.05, -1.00, -1.15)), (6.4, (-1.40, -.98, .45)), (8, (-1.62, -1.02, 1.00)), (9, (-1.70, -1.08, .72)), (10, (-1.66, -1.02, .03), "c"), (34.4, (-1.66, -1.02, .03), "p"), (36.2, (-1.30, -1.22, .30)), (37.6, (-.80, -1.36, .26)), (38.6, fd, "c"), (n, fd)],
          maog_D=[(1, (-120, 0, 0)), (6.4, (-140, 0, 0)), (8, (-96, 0, 0)), (9, (-66, 0, 0)), (10, (-32, 0, -14), "c"), (16, (-30, 0, -14), "p"), (23, (-6, 0, -10)), (29, (0, 0, -6), "p"), (34.4, (0, 0, -6), "p"), (36.2, (22, 0, 0)), (38.6, (0, 0, 0), "c"), (n, (0, 0, 0))],
          dedos_D=[(1, 20), (6.4, -30), (9, -10), (10, 0, "c"), (n, 0)],
          mao_E=[(1, (.95, -.90, -2.60)), (7, (1.05, -1.00, -1.15)), (10, (1.40, -.98, .42)), (11.8, (1.62, -.98, 1.08)), (13, (1.72, -1.04, .78)), (14, (1.66, -.96, .03), "c"), (38.6, (1.66, -.96, .03), "p"), (40.6, (1.30, -1.20, .32)), (42, (.80, -1.34, .28)), (43, fe, "c"), (n, fe)],
          maog_E=[(1, (-120, 0, 0)), (10, (-140, 0, 0)), (11.8, (-96, 0, 0)), (13, (-66, 0, 0)), (14, (-32, 0, 14), "c"), (17, (-30, 0, 14), "p"), (23, (-6, 0, 10)), (29, (0, 0, 6), "p"), (38.6, (0, 0, 6), "p"), (40.6, (22, 0, 0)), (43, (0, 0, 0), "c"), (n, (0, 0, 0))],
          dedos_E=[(1, 20), (10, -30), (13, -10), (14, 0, "c"), (n, 0)])
    for l in "ED":
        s = lado(l)
        a.poe(**{"polo_" + l: [(1, (.9 * s, .4, -.2)), (14, (.5 * s, .7, .5)), (26, (.6 * s, .75, .4)), (34, (.6 * s, .75, .15)), (n, f["polo_" + l])]})
        q = 0 if l == "E" else 3
        P = f["pe_" + l]
        a.poe(**{"pe_" + l: [(1, P + A(0, 0, -3.6)), (16, P + A(0, .1, -2.4)), (22, P + A(0, .1, -1.45)), (26 + q, P + A(0, -.05, -.70)), (29.4 + q, P + A(.04 * s, -.16, .34)), (31 + q, P + A(.02 * s, -.05, .26)), (32 + q, P, "c"), (n, P)],
                 "polop_" + l: [(1, (.5 * s, -1, .3)), (31, (.5 * s, -1, .3)), (38, (.12 * s, -1, .55)), (n, (.12 * s, -1, .55))],
                 "peg_" + l: [(1, (30, 0, 0)), (26 + q, (38, 0, 0)), (29.4 + q, (8, 0, 0)), (31 + q, (-8, 0, 0)), (32 + q, (0, 0, 0), "c"), (n, (0, 0, 0))],
                 "esc_" + l: [(1, (0, 0, 0)), (14, (0, 0, .03)), (16, (0, 0, .06)), (20.5, (0, 0, .02)), (24, (0, 0, .05)), (30, (0, 0, .0)), (36, (0, 0, .06)), (40, (0, 0, .0)), (n, f["esc_" + l])]})
        a.chao["pe_" + l][31 + q:] = True
        i, j, k = (13, 38, 42) if l == "E" else (9, 34, 38)
        a.chao["mao_" + l][i:j] = True
        a.chao["mao_" + l][k:] = True
    # esforço: treme enquanto puxa
    t = X.suave(15, 18, a.q) * (1 - X.suave(29, 32, a.q))
    a.soma(peito=np.stack([t * .7 * np.sin(a.q * 2.4), t * .8 * np.sin(a.q * 1.9), 0 * t], 1), cab=np.stack([t * 1.5 * np.sin(a.q * 2.7), t * 1.2 * np.sin(a.q * 2.2), 0 * t], 1))
    # urro: a mandíbula vibra
    t = X.suave(28, 30, a.q) * (1 - X.suave(33, 35, a.q))
    a.soma(queixo=t * -2.5 * (1 + np.sin(a.q * 3.0)))
    a.poe(crista=np.c_[np.clip(X.mola(np.c_[a.c["peito"][:, 0] - a.c["bacia"][:, 2] * 14, a.c["peito"][:, 1]], 3.4, .25, False, .5), -6, 6), np.zeros(n)])
    X.pendurar(a.rolar().faz())
    a.emenda(S, 77, 9)
    return a


# ---------------------------------------------------------------- morte
# osso: (quadro em que se solta, em que toca o chão ou None = o que a gravidade der, velocidade de saída em z ou None = a que trazia)
SOLTA = {
    "cabeca": (6, 20, None), "pescoco_2": (9, None, None), "pescoco_1": (11, None, None),
    "escapula_D": (13, None, .6), "umero_D": (15, None, None), "radio_D": (16, None, None), "cubito_D": (15, None, .5), "mao_D": (15, None, .9),
    "escapula_E": (16, None, .4), "umero_E": (18, None, None), "radio_E": (18, None, .4), "cubito_E": (19, None, None), "mao_E": (18, None, 1.1),
    "queixo": (20, None, 1.9), "sec_argola": (20, None, 2.2), "sec_corrente_1": (21, None, 2.4), "sec_corrente_2": (21, None, 2.0),
    "tibia_D": (22, None, .8), "femur_D": (24, None, None), "pe_D": (23, None, 1.0), "tibia_E": (25, None, .6), "femur_E": (26, None, None), "pe_E": (26, None, 1.2),
    "crista_2": (28, None, 1.6), "crista_1": (29, None, 1.7), "costelas_E": (28, None, 1.5), "costelas_D": (29, None, 1.5)}
DESVIO = {"cabeca": (-.12, -.50)}                        # cai pela frente dos braços, para os chifres não os cortarem
SALTA = {"cabeca": .13, "mao_E": .06, "mao_D": .06, "crista_1": .10, "crista_2": .08, "costelas_E": .05, "costelas_D": .05}


def death():
    """Um instante imóvel; a cabeça solta-se e cai; os braços cedem e o peito vem abaixo; a bacia senta-se; costelas e crista saltam com a pancada. Acaba no monte."""
    n = 67
    S = acao("stomp-loop")
    f = {k: v[31] for k, v in S.c.items()}                   # o quadro 32 do golpe
    a = X.Acao("death", n)
    a.poe(**f)
    fim = PO.OSS.cab["pelvis"]
    b1 = A(.51, 1.0, .05) - fim
    b0, bg = f["bacia"], S.c["peito"][31] * .35
    a.poe(bacia=[(1, b0), (9, b0, "p"), (16, b0 + A(.03, -.02, -.10)), (22, b0 + A(.12, -.05, -.32)), (28, b0 + A(.27, -.10, -.60)), (34, b1, "c"), (36, b1 + A(0, 0, .06), "p"), (38, b1, "c"), (n, b1)],
          peito=[(1, f["peito"]), (8, f["peito"], "p"), (15, (9, 4, -3)), (22, (22, 9, -11)), (28, (33, 14, -23), "c"), (30, (28, 17, -28)), (34, (13, 24, -40)), (36.5, (7, 26, -43)), (40, (10, 24, -42), "p"), (n, (10, 24, -42))],
          bgiro=[(1, bg), (11, bg, "p"), (22, (12, 2, -7)), (28, (28, 4, -20)), (34, (61, 6, -39), "c"), (36.5, (67, 6, -43)), (40, (64, 6, -42), "p"), (n, (64, 6, -42))],
          lombo=[(1, (.5, .5, .5)), (22, (.45, .4, .5)), (34, (1 / 3, -1 / 9, 0)), (n, (1 / 3, -1 / 9, 0))],
          cab=[(1, f["cab"]), (3, f["cab"], "p"), (6, f["cab"] + A(6, 1, 1)), (n, f["cab"] + A(8, 1, 1))],
          olhos=[(1, 1), (2, .95), (3, .6), (4, .75), (5, .45), (6, .3), (8, .02, "p"), (n, .02)])
    for l in "ED":
        a.chao["mao_" + l][:18] = True
        a.chao["pe_" + l][:26] = True
    a.c["crista"][:] = f["crista"]
    X.pendurar(a.faz())
    a.emenda_inicio(S, 32, 6)
    # cada osso por sua conta
    M, F = a.mundos(), PO.monte().matrizes()
    L0 = {b: np.linalg.inv(M[PO.OSS.pai[b]]) @ M[b] for b in X.NOMES if PO.OSS.pai[b]}
    toca = {}
    for k, (b, (sai, bate, v)) in enumerate(SOLTA.items()):
        X.solto.osso = b
        # até se soltar vai agarrado ao pai, que pode já ter caído
        p = PO.OSS.pai[b]
        M[b] = M[p] @ L0[b]
        M[b], toca[b] = X.solto(n, M[b], sai, F[b], v, bate, salta=SALTA.get(b, .07), semente=k + 3, desvio=DESVIO.get(b, (0, 0)))
    a.toca = {b: round(t) for b, t in toca.items()}
    # o que vai com o pai e muda de jeito pelo caminho: dedos, olhos, cordas e pano
    q = a.q
    for b, (i, j) in {"olhos": (6, 20), "dedos_mao_E": (18, 26), "dedos_mao_D": (15, 23), "dedos_pe_E": (26, 32), "dedos_pe_D": (23, 30), "sec_corda_1": (11, 27), "sec_corda_2": (11, 25), "sec_mortalha_1": (20, 41), "sec_mortalha_E": (18, 44), "sec_mortalha_D": (16, 39)}.items():
        p = PO.OSS.pai[b]
        G = np.linalg.inv(F[p]) @ F[b]
        s = X.suave(i, j, q)
        for t in range(n):
            m = L0[b][t].copy()
            m[:3, :3] = PO.parte(G[:3, :3] @ m[:3, :3].T, s[t]) @ m[:3, :3]
            m[:3, 3] += (G[:3, 3] - m[:3, 3]) * s[t]
            M[b][t] = M[p][t] @ m
    for t, p in enumerate(a.P):
        if t:
            p.poe_mundo({b: M[b][t] for b in X.NOMES})
    for m in a.chao:
        a.chao[m][:] = False
    return a


# ---------------------------------------------------------------- pancada, para somar por cima
def hit():
    """Somada: o quadro 1 e o último são o descanso, sem mexer nada. Cabeça e peito recuam; as omoplatas desfazem o giro do peito, para os punhos ficarem no chão."""
    n = 13
    a = X.Acao("hit", n)
    f = X.curva([(1, 0), (3, 1, "p"), (4.4, .82), (6, .9), (n, 0, "p")], n)[:, 0]
    c = X.curva([(1, 0), (3.4, 1, "p"), (6, .55), (8.5, -.18), (n, 0, "p")], n)[:, 0]
    M0 = PO.descanso()
    a.P = []
    for i in range(n):
        p = X.Pose()
        p.gira(peito=(-5 * f[i], 2 * f[i], 0), pescoco_1=(-3 * f[i], 0, 2 * f[i]), pescoco_2=(-4 * c[i], 0, 4 * c[i]), cabeca=(-8 * c[i], 6 * c[i], 6 * c[i]), queixo=(12 * f[i], 0, 0), crista_1=(5 * c[i], 0, 0), crista_2=(6 * c[i], 0, 0),
               sec_argola=(-10 * c[max(i - 1, 0)], 0, 0), sec_corrente_1=(-16 * c[max(i - 2, 0)], 0, 0), sec_corrente_2=(-14 * c[max(i - 3, 0)], 0, 0), costelas_E=(0, -1.5 * f[i], 0), costelas_D=(0, 1.5 * f[i], 0))
        Mp = p.matrizes()["peito"]
        for l in "ED":
            e = "escapula_" + l
            x = np.linalg.inv(Mp @ p.rel[e]) @ M0[e]
            p.R[e], p.tl[e] = x[:3, :3], x[:3, 3]
        a.P.append(p)
    return a


FAZ = {"hit": hit, "death": death, "spawn": spawn, "idle-loop": idle, "walk-loop": walk, "stomp-loop": stomp}


def fazer(nomes=()):
    return [acao(x) for x in (nomes or ORDEM) if x in FAZ]


def medir(acoes):
    for a in acoes:
        print(f"[{a.nome}] {a.n} quadros, {(a.n - 1) / 30:.2f} s")
        for k, v in X.medir(a).items():
            print("  ", k, v)
        for k, v in X.balanco(a).items():
            print("  ", k, v)


# ---------------------------------------------------------------- ficheiros
NOME = "gigante-do-ossario"


def _imagens(dados, trocar):
    """{papel: bytes} das imagens de um .fbx."""
    import struct
    L, i = [], dados.find(b"\x07ContentR")
    while i >= 0:
        n = struct.unpack("<I", dados[i + 9:i + 13])[0]
        L.append(dados[i + 13:i + 13 + n])
        i = dados.find(b"\x07ContentR", i + 13 + n)
    d = {}
    trocar(dados, lambda papel: d.setdefault(papel, L[len(d)]))
    return d


def exportar(versoes):
    """O .glb recebe as ações no fim, sem se reescrever nada do modelo. O .fbx sai do Blender: a malha é a que já lá está, com os ossos de `modelo.py`."""
    import bpy

    import materiais
    import modelo
    ac = fazer()
    for v in versoes:
        nome = NOME if v == "cheia" else NOME + "_leve"
        X.Glb(AQUI / f"{nome}.glb").com_acoes(ac, AQUI / f"{nome}.glb")
        fbx = AQUI / f"{nome}.fbx"
        I = _imagens(fbx.read_bytes(), materiais._trocar_fbx)
        modelo.limpar()
        bpy.ops.import_scene.fbx(filepath=str(AQUI / f"{nome}.fbx"), use_anim=False)
        ob = next(o for o in bpy.data.objects if o.type == "MESH")
        velho = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        N = np.empty(len(ob.data.loops) * 3, np.float32)
        ob.data.corner_normals.foreach_get("vector", N)
        M = np.array(ob.matrix_world)
        ob.parent = None
        ob.data.transform(ob.matrix_world)
        ob.matrix_world.identity()
        N = N.reshape(-1, 3) @ M[:3, :3].T
        ob.data.normals_split_custom_set((N / np.linalg.norm(N, axis=1, keepdims=True)).tolist())
        for m in list(ob.modifiers):
            ob.modifiers.remove(m)
        bpy.data.objects.remove(velho, do_unlink=True)
        for x in list(bpy.data.actions):
            bpy.data.actions.remove(x)
        ob.name = ob.data.name = "corpo"
        ob.data.materials[0].name = "besta"
        for x in list(bpy.data.images):                      # as imagens voltam a entrar com o nome limpo
            bpy.data.images.remove(x)
        arm = modelo.armadura()
        ob.parent = arm
        ob.modifiers.new("esqueleto", "ARMATURE").object = arm
        X.no_blender(arm, ac)
        modelo.exportar_fbx(nome, animacoes=True)
        fbx.write_bytes(materiais._trocar_fbx(fbx.read_bytes(), I.get)[0])       # as mesmas imagens, sem as voltar a comprimir
        print(v, *(f"{x}: {(AQUI / (nome + x)).stat().st_size / 1e3:.0f} KB" for x in (".glb", ".fbx")))


def _glb_contra(g, ac):
    """Refaz a pose só com o que está no .glb e mede a maior distância (mm) às cabeças dos ossos que se animaram."""
    from scipy.spatial.transform import Rotation
    x = next(k for k in g.j["animations"] if k["name"] == ac.nome)
    T = {(c["target"]["node"], c["target"]["path"]): g.ler(x["samplers"][c["sampler"]]["output"]) for c in x["channels"]}
    no = {n["name"]: i for i, n in enumerate(g.j["nodes"])}
    M, pior = ac.mundos(), 0
    for q in range(ac.n):
        W = {}
        for b in X.NOMES:
            t, r = (v[min(q, len(v) - 1)] for v in (T[no[b], "translation"], T[no[b], "rotation"]))
            m = np.eye(4)
            m[:3, :3], m[:3, 3] = Rotation.from_quat(r).as_matrix(), t
            p = PO.OSS.pai[b]
            W[b] = W[p] @ m if p else m
            y = W[b][:3, 3]
            pior = max(pior, np.linalg.norm(A(y[0], -y[2], y[1]) - M[b][q, :3, 3]) * 1000)
    return pior


def conferir(antes):
    """Compara com os ficheiros sem ações da pasta `antes`: bloco do .glb byte a byte; malha, normais, UV, pesos, ossos e imagens do .fbx depois de importado."""
    import hashlib

    import bpy
    for nome in (NOME, NOME + "_leve"):
        a, b = X.Glb(pathlib.Path(antes) / f"{nome}.glb"), X.Glb(AQUI / f"{nome}.glb")
        n = len(a.bin)
        j = dict(b.j)
        mudou = [k for k in a.j if k not in ("accessors", "bufferViews", "buffers") and a.j[k] != j.get(k)] + [k for k in ("accessors", "bufferViews") if a.j[k] != j[k][:len(a.j[k])]]
        print(nome, ".glb: malha, UV, pesos, ossos e imagens", "iguais byte a byte" if b.bin[:n] == a.bin else "MUDARAM", "| resto:", mudou or "igual", "| ações:", [(x["name"], round(float(b.ler(x["samplers"][0]["input"])[-1]), 3)) for x in b.j["animations"]])
        print(nome, ".glb: ossos a", f"{max(_glb_contra(b, ac) for ac in fazer()):.3f} mm do que se animou")
        R = []
        for p in (pathlib.Path(antes), AQUI):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.context.scene.render.fps = 30
            bpy.ops.import_scene.fbx(filepath=str(p / f"{nome}.fbx"), automatic_bone_orientation=False)
            ob = next(o for o in bpy.data.objects if o.type == "MESH")
            arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
            me = ob.data
            f = lambda c, k, n: (lambda x: (c.foreach_get(k, x), x)[1])(np.empty(len(c) * n, np.float32))  # noqa: E731
            W = np.zeros((len(me.vertices), len(X.NOMES)))
            for i, x in enumerate(me.vertices):
                for g in x.groups:
                    W[i, X.NOMES.index(ob.vertex_groups[g.group].name)] = g.weight
            E = np.array(ob.matrix_world)
            R.append(dict(vertices=f(me.vertices, "co", 3).reshape(-1, 3) @ E[:3, :3].T, normais=X.un(f(me.corner_normals, "vector", 3).reshape(-1, 3) @ E[:3, :3].T), cantos=f(me.loops, "vertex_index", 1), uv=f(me.uv_layers[0].data, "uv", 2), pesos=W,
                          ossos=np.concatenate([(np.array(arm.matrix_world) @ np.array(b.matrix_local)).ravel() for b in sorted(arm.data.bones, key=lambda b: b.name)]),
                          imagens=sorted((i.name, tuple(i.size), hashlib.md5(np.array(i.pixels[:], np.float32).tobytes()).hexdigest()) for i in bpy.data.images if i.size[0]), acoes=sorted((x.name, tuple(x.frame_range)) for x in bpy.data.actions)))
            if p == AQUI:
                # o importador do Blender cola ossos encostados, e osso colado não se desloca: só aqui, para a conta, soltam-se
                bpy.context.view_layer.objects.active = arm
                bpy.ops.object.mode_set(mode="EDIT")
                for b in arm.data.edit_bones:
                    b.use_connect = False
                bpy.ops.object.mode_set(mode="OBJECT")
                # a pose que chega é a que se fez?
                pior = 0
                for ac in fazer():
                    x = next(k for k in bpy.data.actions if k.name.split("|")[-1] == ac.nome)
                    arm.animation_data.action = x
                    if x.slots:
                        arm.animation_data.action_slot = x.slots[0]
                    M = ac.mundos()
                    for q in range(1, ac.n + 1, 7):
                        bpy.context.scene.frame_set(int(x.frame_range[0]) + q - 1)
                        for b in X.NOMES:
                            pior = max(pior, float(np.abs(np.array(arm.matrix_world @ arm.pose.bones[b].head) - M[b][q - 1, :3, 3]).max()))
                print(nome, ".fbx: ossos a", f"{pior * 1000:.2f} mm do que se animou")
        x, y = R
        print(nome, ".fbx:", {k: y[k] if k == "acoes" else ("igual" if x[k] == y[k] else "MUDOU") if isinstance(x[k], list) else (f"{np.abs(x[k] - y[k]).max():.1e}" if x[k].shape == y[k].shape else "MUDOU") for k in x})


if __name__ == "__main__":
    modo, *r = sys.argv[1:]
    if modo == "provar":
        ac = fazer(r[1:])
        medir(ac)
        X.Glb(AQUI / "gigante-do-ossario_leve.glb").com_acoes(ac, r[0])
    elif modo == "medir":
        medir(fazer(r))
    elif modo == "exportar":
        exportar([v for v in ("cheia", "leve") if v in r] or ["cheia", "leve"])
    elif modo == "conferir":
        conferir(r[0])
    elif modo == "folgas":
        for a in fazer(r[:1]):
            for par, d in sorted(X.folgas(a, eval(r[1]) if r[1:] else None).items(), key=lambda x: min(x[1].values())):
                print(f"{par}: {min(d.values())} mm |", " ".join(f"{q}:{x}" for q, x in d.items()))
