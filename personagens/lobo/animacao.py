"""As sete ações do lobo ibérico. O que serve aos outros animais está em ../animais/animacao.py.

    python3 personagens/lobo/animacao.py provar SAIDA.glb [ação ...]     # a leve com as ações, para ver; não mexe nos ficheiros do lobo
    ... animacao.py medir [ação ...]                                     # patas, juntas, saltos e contorno
    ... animacao.py exportar [cheia] [leve]                              # os .glb e .fbx com as sete ações; depois de `modelo.py`, correr sempre isto
    ... animacao.py conferir ANTES                                       # prova que malha, pesos, UV, imagens e ossos são os da pasta ANTES
Quadro q = (q - 1) / 30 s. mm e graus, frente = -Y."""
from __future__ import annotations

import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path[:0] = [str(RAIZ / "estudio"), str(RAIZ / "personagens"), str(RAIZ / "personagens" / "camponeses")]

from animais import animacao as A, canino  # noqa: E402
from lobo import poses  # noqa: E402

ORDEM = ("idle-loop", "walk-loop", "run-loop", "attack", "hit", "death", "alert")
VEL = {"walk-loop": 2.4, "run-loop": 6.5}                                      # m/s
CASA = dict(mao_E=(55., -377.), mao_D=(-55., -311.), pe_E=(60., 331.), pe_D=(-60., 291.))         # onde as patas ficam na pose parada
POSTURA = dict(pescoco_1=22, pescoco_2=16, cabeca=-12, cauda_1=-6, orelha_E=-4, orelha_D=-4)

O = canino.Ossos()
_g = {}


def malha(versao="leve"):
    if versao not in _g:
        _g[versao] = A.Glb(AQUI / ("lobo_leve.glb" if versao == "leve" else "lobo.glb")).malha(O)
    return _g[versao]


def sola(p):
    if p not in _g:
        V, _, W = malha()
        _g[p] = A.Sola(O, V, W, p)
    return _g[p]


def _pisar(a, chao, refs=None, x=None):
    """Aplica os caminhos {pata: (P, graus, no chão)} à ação."""
    a.chao = {}
    for p, (P, G, T) in chao.items():
        a.pata(p, P, G, (x or {}).get(p, 0.), (refs or {}).get(p, a.dobra_no_ar(p, P)))
        a.chao[p] = T
    return a


# ---------------------------------------------------------------- ciclos
def idle_loop():
    """Parado, a farejar: três fôlegos, a cabeça sobe e olha para a esquerda, uma orelha roda para trás, o peso troca de lado, a cabeça passa à direita e cheira."""
    n = 90
    a = _nova("idle-loop", n)
    f = lambda *c: A.curva([(1, 0), *c, (n, 0)], n)[:, 0]  # noqa: E731
    ar = (1 - np.cos(2 * np.pi * 3 * (a.q - 1) / (n - 1))) / 2                                    # 0 = vazio
    lado = f((16, 13), (40, 15), (54, -12), (72, -13))
    a.move(pelvis=[(1, (0, 0, 0))])
    a.empurra("pelvis", x=lado, z=-np.abs(lado) * .35 + ar * 1.5)
    a.soma("pelvis", y=lado * .14, z=lado * .10)
    a.soma("lombo", x=-ar * .9, z=-lado * .16)
    a.soma("peito", x=ar * .7, z=lado * .05)
    a.soma("pescoco_1", x=f((14, -13), (38, -15), (52, 2), (60, -3), (72, 1)), z=f((15, -9), (40, -10), (54, 7), (72, 6)))
    a.soma("pescoco_2", x=f((16, -5), (40, -5), (54, 2), (62, -4), (74, 0)), z=f((17, -8), (41, -8), (55, 6), (73, 5)))
    cheira = np.where((a.q > 56) & (a.q < 74), np.sin((a.q - 56) / 18 * np.pi * 8) * np.sin((a.q - 56) / 18 * np.pi), 0)
    a.soma("cabeca", x=f((13, 5), (18, 9), (40, 9), (53, -1), (58, -9), (72, -8), (80, 0)) + cheira * 1.6, y=f((18, 5), (40, 6), (55, -4), (72, -3)), z=f((14, -9), (19, -11), (41, -11), (55, 8), (73, 6)))
    a.soma("orelha_E", x=f((27, 0), (30, -34), (36, -30), (39, 0), (58, 6), (72, 5)), z=f((27, 0), (30, 20), (36, 16), (39, 0)))
    a.soma("orelha_D", x=f((12, 6), (38, 4), (46, 0), (49, -26), (52, -4), (72, 6)))
    a.soma("cauda_1", x=f((20, 7), (45, 3), (60, 8), (76, 2)), z=f((14, 9), (30, -8), (46, 10), (62, -9), (77, 6)))
    a.soma("cauda_2", x=f((22, 4), (48, 0), (64, 5)), z=f((18, 8), (34, -8), (50, 9), (66, -8), (80, 5)))
    a.soma("cauda_3", z=f((22, 8), (38, -8), (54, 9), (70, -8), (83, 4)))
    C = {p: A.passos(n, sola(p), [dict(de=1, ate=n, em=CASA[p])]) for p in A.PATAS}
    for s, g in (("E", 1), ("D", -1)):
        a.empurra("escapula_" + s, z=ar * 5 + np.clip(lado * g, 0, None) * .5)
    _pisar(a, C)
    a.ciclo = True                                                    # só agora: o quadro 1 tem de ser o mesmo das ações únicas
    return a


def walk_loop():
    """Trote de viagem: mão E com pé D, mão D com pé E, um instante no ar entre os pares; dorso parado, cabeça baixa."""
    n, v, d = 17, 2400 / 30, 6.5
    a = A.Acao(O, "walk-loop", n, True)
    g = lambda amp, voltas, fase: A.onda(n, amp, voltas, fase)  # noqa: E731
    a.move(pelvis=[(1, (0, 0, -24))])
    a.empurra("pelvis", x=g(4, 1, 4.2), z=g(-8, 2, 4.4))
    a.gira(pelvis=[(1, 0)], lombo=[(1, 0)], peito=[(1, 0)], pescoco_1=[(1, 25)], pescoco_2=[(1, 16)], cabeca=[(1, -14)], cauda_1=[(1, 22)], cauda_2=[(1, 8)], cauda_3=[(1, 2)], orelha_E=[(1, -4)], orelha_D=[(1, -4)])
    a.soma("pelvis", x=g(1.2, 2, 6.5), y=g(2.2, 1, 4.4), z=g(-4, 1, 1))
    a.soma("lombo", x=g(-1.2, 2, 5.5), y=g(-2, 1, 4.4), z=g(4, 1, 1.5))
    a.soma("peito", y=g(-2, 1, 4.4), z=g(3, 1, 1.5))
    a.firmar_cabeca((.5, .3, .2), 1., .5, 1.)
    a.soma("pescoco_1", x=g(1.6, 2, 5))
    a.soma("cabeca", x=g(-1.2, 2, 6))
    C = {}
    for p, q, s in (("mao_E", 1, 1), ("mao_D", 9, -1)):
        C[p] = A.passos(n, sola(p), [dict(de=q, ate=q + d, em=(42 * s, -318), sai=46, desde=q + 3.6, entra=-6, desce=5)],
                        [(q + 7.8, (44 * s, -40, 118), 80), (q + 10.4, (47 * s, -230, 150), 96), (q + 13.4, (44 * s, -515, 108), 26)], v, True)
    for p, q, s in (("pe_D", 1, -1), ("pe_E", 9, 1)):
        C[p] = A.passos(n, sola(p), [dict(de=q, ate=q + d, em=(40 * s, 318), sai=46, desde=q + 3.6, entra=-6, desce=5)],
                        [(q + 7.9, (42 * s, 575, 102), 66), (q + 10.6, (46 * s, 385, 122), 56), (q + 13.4, (43 * s, 120, 86), 14)], v, True)
    _escapulas(a, C, 12, 12)
    _pisar(a, C)
    A.arrastar(a, ["cauda_1", "cauda_2", "cauda_3"], [2.6, 2.2, 2.0], .5, .7)
    A.arrastar(a, ["orelha_E"], [6.], .5, .5, 10, 60, so_x=True)
    A.arrastar(a, ["orelha_D"], [6.], .5, .5, 10, 60, so_x=True)
    return a


def run_loop():
    """Galope rotatório: pé D, pé E, voo esticado, mão E, mão D, voo encolhido. O lombo é que faz a passada; encolhido, os pés passam por fora das mãos."""
    n, v = 13, 6500 / 30
    a = A.Acao(O, "run-loop", n, True)
    a.move(pelvis=[(1, (0, 0, -26)), (3.5, (0, -4, -46)), (6, (0, 4, -36)), (8.5, (0, 8, -38)), (11.5, (0, 6, -10))])
    a.gira(pelvis=[(1, -14), (3.5, -5), (6, 9), (8.5, 7), (11, -6)], lombo=[(1, 18), (3.5, 3), (6, -14), (8.5, -4), (11, 13)], peito=[(1, 7), (3.5, 1), (6, -6), (9, 0), (11, 5)],
           pescoco_1=[(1, 18)], pescoco_2=[(1, 10)], cabeca=[(1, -14)], cauda_1=[(1, 56)], cauda_2=[(1, 10)], cauda_3=[(1, 4)], orelha_E=[(1, -30)], orelha_D=[(1, -30)])
    a.firmar_cabeca((.55, .25, .2), .9, .6)
    C = {}
    pes = lambda q: dict(apoios=[dict(de=q, ate=q + 2.7, em=(0, 0), sai=44, desde=q + 1., entra=-6, desce=14)])  # noqa: E731
    for p, q, s, dy in (("pe_D", 1, -1, 0), ("pe_E", 2, 1, 14)):
        k = pes(q)
        k["apoios"][0]["em"] = (58 * s, 288 + dy)
        voo = [(q + 4.1, (52 * s, 640 + dy, 160), 78), (q + 6.4, (64 * s, 430 + dy, 215), 80), (q + 8.8, (88 * s, 100 + dy, 180), 45), (q + 10.9, (84 * s, -60 + dy, 85), 4)]
        C[p] = A.passos(n, sola(p), k["apoios"], voo, v, True)
    for p, q, s, dy in (("mao_E", 7, 1, 10), ("mao_D", 8, -1, 14)):
        k = pes(q)
        k["apoios"][0]["em"] = (32 * s, -278 + dy)
        voo = [(q + 4.0, (22 * s, 10 + dy, 135), 84), (q + 6.2, (32 * s, -170 + dy, 235), 104), (q + 8.6, (44 * s, -470 + dy, 250), 60), (q + 10.8, (38 * s, -640 + dy, 125), -4)]
        C[p] = A.passos(n, sola(p), k["apoios"], voo, v, True)
    _escapulas(a, C)
    _pisar(a, C)
    A.arrastar(a, ["cauda_1", "cauda_2", "cauda_3"], [3.2, 2.8, 2.4], .5, .5)
    return a


def _escapulas(a, C, sobe=16, corre=10):
    """A escápula carregada sobe acima do dorso e corre para trás com a mão; a que voa desce e adianta-se."""
    for s in "ED":
        P, _, T = C["mao_" + s]
        y = P[:, 1] - P[:, 1].mean()
        c = T.astype(float)
        c = np.convolve(np.r_[c[-3:-1], c, c[1:3]] if a.ciclo else np.r_[[c[0]] * 2, c, [c[-1]] * 2], [.1, .25, .3, .25, .1], "valid")
        a.empurra("escapula_" + s, y=np.clip(y / 300, -1, 1) * corre, z=c * sobe)


# ---------------------------------------------------------------- ações únicas
def _nova(nome, n):
    a = A.Acao(O, nome, n)
    a.gira(**{b: [(1, v)] for b, v in POSTURA.items()})
    a.move(pelvis=[(1, (0, 0, 0))])
    return a


def _chaves(a, **k):
    """osso=[(quadro, valor)] somado à postura parada, que fica nas pontas."""
    for b, c in k.items():
        c = [(1, np.zeros_like(np.atleast_1d(c[0][1]), float))] + [(q, np.atleast_1d(np.asarray(v, float))) for q, v in c]
        if c[-1][0] < a.n:
            c.append((a.n, c[0][1]))
        g = a._tres(A.curva(c, a.n))
        a.g[b] = a.g.get(b, np.zeros((a.n, 3))) + g
    return a


def attack():
    """Bote: encolhe em 1-3, armado e quase imóvel até ao 11, salta, morde no 15, fica preso no ar, cai nas mãos no 21, sacode e recua."""
    n = 45
    a = _nova("attack", n)
    a.move(pelvis=[(1, (0, 0, 0)), (2.2, (0, 66, -66)), (3.4, (0, 112, -100)), (11, (0, 126, -112)), (12, (0, 62, -110)), (13, (0, -70, -84)), (14, (0, -205, -52)), (15, (0, -318, -34)), (17, (0, -470, -32)), (19, (0, -560, -56)), (21, (0, -606, -86)), (22.8, (0, -612, -104)),
                   (25.5, (0, -606, -62)), (28.5, (6, -545, -36)), (33.5, (16, -300, -26)), (38.5, (9, -66, -14)), (42, (2, 4, -4)), (n, (0, 0, 0))])
    _chaves(a, pelvis=[(3.4, 3), (11, 3), (13, -10), (14.6, -18), (16, -18), (18, -11), (21, 1), (23, 4), (27, 1), (30, 0)], lombo=[(3.4, 5), (11, 6), (13, 0), (14.5, -7), (17, -5), (21, 5), (23, 7), (28, 2), (31, 0)],
            peito=[(3.4, 0), (11, 0), (14.5, -3), (18, 0), (22, 4), (28, 0)],
            pescoco_1=[(2.2, -26), (3.4, -40), (11, -41), (13, -26), (14, -13), (15, -13), (17, -16), (21, -24), (23, -26), (26, -26), (30, -12), (36, -4)], pescoco_2=[(3.4, -7), (11, -7), (13, -8), (15, -7), (17, -8), (22, 2), (30, 0)],
            cabeca=[(3.4, 19), (11, 19), (13, 14), (14.2, 10), (15, 20), (17, 20), (21, 12), (24, 8), (30, 5), (36, 1)], queixo=[(11, 0), (12.4, 12), (14, 28), (15, 6), (26.4, 6), (28.4, 0)],
            orelha_E=[(2.6, -62), (27, -62), (36, -16)], orelha_D=[(2.6, -62), (27, -62), (36, -16)], cauda_1=[(3.4, 68), (11, 70), (15, 76), (19, 62), (23, 48), (28, 26), (36, 4)], cauda_2=[(3.4, 14), (11, 14), (15, 16), (28, 8), (36, 0)], cauda_3=[(3.4, 8), (11, 8), (15, 4), (36, 0)])
    # sacões: a cabeça puxa a presa de lado
    f = lambda q0, m: A.curva([(q0, 0), (q0 + 1.8, m), (q0 + 4, -m), (q0 + 6, m * .6), (q0 + 7.8, 0)], n)[:, 0]  # noqa: E731
    a.soma("cabeca", y=f(20, -15), z=f(20, 18))
    a.soma("pescoco_2", z=f(19.6, 10))
    a.soma("pescoco_1", z=f(19.2, 8))
    H, C = CASA, {}
    C["mao_E"] = A.passos(n, sola("mao_E"), [dict(de=1, ate=11.3, em=H["mao_E"], sai=24, desde=10.2), dict(de=21, ate=30.5, em=(58, -990), entra=-8), dict(de=34, ate=36.5, em=(68, -620)), dict(de=40, ate=n, em=H["mao_E"])],
                          [(12.6, (52, -450, 210), 60), (15, (46, -930, 610), 30), (18, (50, -1080, 400), 0), (32.2, (65, -770, 95), 34), (38.2, (64, -495, 95), 34)])
    C["mao_D"] = A.passos(n, sola("mao_D"), [dict(de=1, ate=11, em=H["mao_D"], sai=24, desde=9.9), dict(de=21.6, ate=27.5, em=(-58, -920), entra=-8), dict(de=31, ate=33.5, em=(-44, -565)), dict(de=37, ate=n, em=H["mao_D"])],
                          [(12.4, (-52, -385, 200), 66), (15, (-46, -850, 560), 48), (18, (-52, -1010, 390), 8), (29.2, (-50, -710, 95), 34), (35.2, (-47, -435, 95), 34)])
    C["pe_E"] = A.passos(n, sola("pe_E"), [dict(de=1, ate=14.1, em=H["pe_E"], sai=52, desde=11.2), dict(de=22.8, ate=27.5, em=(62, -225), entra=-6), dict(de=31, ate=33.5, em=(74, 60)), dict(de=37, ate=n, em=H["pe_E"])],
                         [(16, (58, 235, 130), 74), (19.4, (56, -40, 150), 50), (29.2, (69, -80, 80), 26), (35.2, (69, 205, 80), 26)])
    C["pe_D"] = A.passos(n, sola("pe_D"), [dict(de=1, ate=13.8, em=H["pe_D"], sai=52, desde=11.), dict(de=22.2, ate=30.5, em=(-62, -265), entra=-6), dict(de=34, ate=36.5, em=(-50, 20)), dict(de=40, ate=n, em=H["pe_D"])],
                         [(15.7, (-58, 205, 130), 74), (19, (-56, -80, 150), 50), (32.2, (-55, -120, 80), 26), (38.2, (-54, 165, 80), 26)])
    e = [(1, (0, 0, 0)), (3.4, (0, 6, 33)), (11, (0, 6, 35)), (14, (0, -14, 0)), (20, (0, -10, 0)), (22.5, (0, 0, 32)), (27, (0, 0, 12)), (36, (0, 0, 6)), (n, (0, 0, 0))]
    a.move(escapula_E=e, escapula_D=e)
    _pisar(a, C, {p: a.dobra_no_ar(p, C[p][0]) * (1 - A.suave(13.5, 16.5, a.q))[:, None] for p in ("mao_E", "mao_D")})
    A.arrastar(a, ["cauda_1", "cauda_2", "cauda_3"], [3., 2.6, 2.3], .6, .35, solto=9)
    return a


def hit():
    """Golpe de frente: a cabeça é atirada para a esquerda e para cima, a garupa foge para a direita e agacha; máximo no 4-5, volta a ranger."""
    n = 15
    a = _nova("hit", n)
    a.move(pelvis=[(1, (0, 0, 0)), (2.8, (-70, 48, -40)), (4, (-138, 92, -92)), (6, (-140, 88, -96)), (10, (-52, 30, -36)), (n, (0, 0, 0))])
    _chaves(a, pelvis=[(2.8, (-3, 4, 10)), (4, (-6, 9, 20)), (6, (-5, 9, 20)), (10, (-1, 3, 8))], lombo=[(2.8, (2, -3, -10)), (4, (4, -6, -17)), (6, (5, -6, -17)), (10, (2, -2, -6))], peito=[(2.8, (0, -2, -8)), (4, (0, -4, -12)), (6, (0, -4, -12)), (10, (0, -1, -4))],
            pescoco_1=[(2.8, (-26, 0, -14)), (4, (-38, 0, -20)), (6, (-34, 0, -18)), (10, (-12, 0, -4))], pescoco_2=[(2.8, (-12, 6, -14)), (4, (-16, 10, -18)), (6, (-14, 10, -16)), (10, (-4, 2, -2))],
            cabeca=[(2.8, (10, 14, -14)), (4, (16, 24, -12)), (6, (14, 20, -4)), (10, (6, 4, 4))], queixo=[(2.8, 16), (4, 22), (7, 14), (11, 0)],
            orelha_E=[(2.8, -60), (9, -60), (13, -10)], orelha_D=[(2.8, -60), (9, -60), (13, -10)], cauda_1=[(3, (26, 0, 16)), (5, (34, 0, 28)), (8, (10, 0, 10)), (12, (2, 0, -4))], cauda_2=[(4, (14, 0, 14)), (7, (8, 0, 20)), (11, (0, 0, -3))],
            cauda_3=[(5, (8, 0, 12)), (8, (4, 0, 16)), (12, (0, 0, -3))])
    H = CASA
    C = {"mao_E": A.passos(n, sola("mao_E"), [dict(de=1, ate=1.6, em=H["mao_E"]), dict(de=9, ate=n, em=H["mao_E"], entra=-6)], [(3.6, (110, -350, 215), 60), (6, (112, -345, 205), 58), (7.8, (80, -385, 100), 14)]),
         "mao_D": A.passos(n, sola("mao_D"), [dict(de=1, ate=n, em=H["mao_D"])]),
         "pe_E": A.passos(n, sola("pe_E"), [dict(de=1, ate=n, em=H["pe_E"])]),
         "pe_D": A.passos(n, sola("pe_D"), [dict(de=1, ate=1.4, em=H["pe_D"]), dict(de=4, ate=9, em=(-206, 352)), dict(de=12.4, ate=n, em=H["pe_D"])], [(2.7, (-130, 325, 80), 24), (10.7, (-135, 320, 75), 24)])}
    e = [(1, (0, 0, 0)), (4, (0, 4, 24)), (6, (0, 4, 24)), (11, (0, 0, 4)), (n, (0, 0, 0))]
    a.move(escapula_D=e, escapula_E=[(q, (x, y, -z * .4)) for q, (x, y, z) in e])
    _pisar(a, C)
    A.arrastar(a, ["cauda_1", "cauda_2", "cauda_3"], [3., 2.6, 2.3], .6, .3, solto=6)
    return a


def alert():
    """Uivo: a cabeça levanta-se de uma vez para quem viu (1-5), o corpo firma-se, o focinho sobe a 60 graus até ao 13, aguenta até ao 36 com a voz a tremer, e desce."""
    n = 46
    a = _nova("alert", n)
    f = lambda *c: A.curva([(1, 0), *c, (n, 0)], n)[:, 0]  # noqa: E731
    a.move(pelvis=[(1, (0, 0, 0)), (3.5, (0, 22, -16)), (6, (0, 26, -14)), (13, (0, 34, -50)), (24, (0, 36, -56)), (36, (0, 34, -50)), (43, (0, 6, -6)), (n, (0, 0, 0))])
    _chaves(a, pelvis=[(6, -1), (13, -4), (36, -4), (43, 0)], lombo=[(4, -1), (13, -3), (36, -3), (43, 0)], peito=[(4, -1), (13, -1), (36, -1), (43, 0)],
            pescoco_1=[(3.6, -40), (6, -42), (8, -34), (13, -48), (18, -52), (36, -50), (42, -8)], pescoco_2=[(3.6, -14), (6, -14), (8, -10), (13, -38), (18, -40), (36, -39), (42, -6)],
            cabeca=[(3.6, 30), (6, 32), (8, 40), (13, -4), (18, -9), (36, -7), (42, 6)], queixo=[(8, 0), (11, 9), (14, 15), (20, 11), (28, 14), (35, 10), (38, 0)],
            orelha_E=[(3.6, 8), (7, 8), (13, -40), (36, -40), (42, 0)], orelha_D=[(3.6, 8), (7, 8), (13, -40), (36, -40), (42, 0)], cauda_1=[(4, 38), (7, 36), (13, 48), (24, 54), (36, 46), (43, 4)], cauda_2=[(5, 10), (13, 8), (36, 8), (43, 0)])
    voz = A.suave(12, 16, a.q) * (1 - A.suave(32, 37, a.q))
    a.soma("cabeca", x=np.sin((a.q - 13) * 2 * np.pi / 7.5) * 1.8 * voz)
    a.soma("pescoco_1", x=np.sin((a.q - 13) * 2 * np.pi / 23) * 2.2 * voz, z=f((8, 0), (15, -9), (33, 14), (39, 0)))
    a.soma("pescoco_2", z=f((8, 0), (16, -5), (34, 9), (40, 0)))
    a.soma("peito", x=np.sin((a.q - 13) * 2 * np.pi / 23) * -1. * voz)
    C = {p: A.passos(n, sola(p), [dict(de=1, ate=n, em=CASA[p])]) for p in A.PATAS}
    _pisar(a, C)
    A.arrastar(a, ["cauda_1", "cauda_2", "cauda_3"], [3., 2.6, 2.3], .6, .3, solto=9)
    return a


def death():
    """As mãos cedem (1-9), o peito bate e desliza (9-17) com a garupa ainda no ar, as pernas dobram e o corpo cai para a esquerda (17-28), a cabeça pousa por último (34). Quieto desde o 40."""
    n = 50
    D = poses.deitado(O)
    d = lambda b: tuple(D.g.get(b, np.zeros(3)))  # noqa: E731
    a = A.Acao(O, "death", n)
    fim = (170, -205, -504)
    a.move(pelvis=[(1, (0, 0, 0)), (3, (0, 26, -26)), (9, (0, -46, -172)), (14, (4, -150, -226)), (17.5, (30, -186, -276)), (22, (112, -204, -402)), (26, (162, -207, -500)), (28, (170, -206, -494)), (30.5, fim), (n, fim)])
    a.gira(pelvis=[(1, (0, 0, 0)), (3, (-3, 0, 0)), (9, (13, -2, 0)), (14, (11, -7, 2)), (17.5, (7, -22, 5)), (22, (3, -62, 5)), (26, (0, -92, 1)), (28.3, (0, -86, 0)), (31, (0, -90, 0)), (n, (0, -90, 0))],
           lombo=[(1, (0, 0, 0)), (3, (-3, 0, 0)), (9, (6, 0, 0)), (14, (4, 3, 0)), (18, (6, 10, -3)), (22, (8, 18, -6)), (27, (6, 4, -7)), (31, d("lombo")), (n, d("lombo"))],
           peito=[(1, (0, 0, 0)), (3, (-2, 0, 0)), (9, (4, 0, 0)), (14, (0, 3, 0)), (18, (0, 8, -2)), (22, (2, 14, -4)), (27, (4, 3, -5)), (31, d("peito")), (n, d("peito"))],
           pescoco_1=[(1, (22, 0, 0)), (3, (4, 0, 4)), (9, (-14, 0, 8)), (12, (6, 0, 8)), (17, (-14, 0, 2)), (22, (-4, 0, 8)), (28, (4, -4, 9)), (34, d("pescoco_1")), (n, d("pescoco_1"))],
           pescoco_2=[(1, (16, 0, 0)), (3, (6, 0, 4)), (9, (0, 0, 6)), (12, (8, 0, 6)), (17, (-4, 0, 2)), (22, (0, 0, 7)), (28, (4, -4, 8)), (34, d("pescoco_2")), (n, d("pescoco_2"))],
           cabeca=[(1, (-12, 0, 0)), (3, (6, 0, 4)), (9, (-12, 6, 4)), (12, (-4, 8, 4)), (17, (-6, 6, 0)), (22, (2, 4, 5)), (28, (0, -4, 6)), (34, d("cabeca")), (n, d("cabeca"))],
           queixo=[(1, (0, 0, 0)), (4, (18, 0, 0)), (10, (8, 0, 0)), (17, (12, 0, 0)), (30, (7, 0, 0)), (36, d("queixo")), (n, d("queixo"))],
           orelha_E=[(1, (-4, 0, 0)), (4, (-55, 0, 0)), (18, (-40, 0, 0)), (28, d("orelha_E")), (n, d("orelha_E"))], orelha_D=[(1, (-4, 0, 0)), (4, (-55, 0, 0)), (18, (-34, 0, 0)), (33, (-30, 0, 0)), (36, d("orelha_D")), (n, d("orelha_D"))],
           cauda_1=[(1, (-6, 0, 0)), (5, (26, 0, 6)), (11, (26, 0, 6)), (18, (30, 0, 10)), (24, (24, 0, 10)), (31, d("cauda_1")), (n, d("cauda_1"))], cauda_2=[(1, (0, 0, 0)), (6, (12, 0, 4)), (13, (10, 0, 4)), (20, (10, 0, 6)), (27, (14, 0, 12)), (34, d("cauda_2")), (n, d("cauda_2"))],
           cauda_3=[(1, (0, 0, 0)), (8, (8, 0, 0)), (20, (2, 0, -10)), (29, (6, 0, 12)), (37, d("cauda_3")), (n, d("cauda_3"))])
    for s in "ED":
        a.move(**{"escapula_" + s: [(1, (0, 0, 0)), (4, (0, 0, 8)), (9, (0, 0, 34)), (18, (0, 0, 32)), (26, (0, 0, 0)), (n, (0, 0, 0))]})
    F = A.Acao(O, "_fim", 1)                                                                            # onde as patas acabam
    F.g = {b: np.array([v]) for b, v in D.g.items()}
    F.t = {"pelvis": np.array([fim], float)}
    M = F.mundo()
    onde = {p: M["dedos_" + p][0, :3, 3] for p in A.PATAS}
    H, C = CASA, {}
    rota = dict(mao_E=[(5, (62, -400, 32), 0), (9, (74, -640, 36), 0), (14, (70, -790, 34), 0), (18, (40, -805, 40), 6), (21, (-70, -800, 44), 14), (25, (-390, -650, 56), 30)], mao_D=[(4, (-58, -330, 32), 0), (9, (-80, -560, 36), 0), (14, (-88, -700, 34), 0), (18, (-130, -730, 44), 8), (21, (-240, -745, 64), 20), (25, (-450, -690, 100), 34)],
                pe_E=[(9, (*H["pe_E"], 32), 0), (14, (60, 318, 40), 12), (18, (30, 280, 50), 30), (22, (-40, 250, 50), 40)], pe_D=[(9, (*H["pe_D"], 32), 0), (14, (-62, 288, 34), 4), (18, (-100, 262, 40), 16), (22, (-190, 235, 90), 36)])
    for p, k in rota.items():
        K = [(1, (*H[p], 32., 0.))] + [(q, (*P, g)) for q, P, g in k] + [(29 if p[0] == "p" else 30, (*onde[p], 40.)), (n, (*onde[p], 40.))]
        c = A.curva(K, n)
        z = sola(p)(c[:, 3])[1]
        c[:, 2] = np.where(a.q < 18, np.maximum(c[:, 2], z), c[:, 2])
        a.pata(p, c[:, :3], c[:, 3], refe=None, alisar=4)
        C[p] = (a.q <= (4 if p == "mao_D" else 5 if p == "mao_E" else 9))
    a.chao = C
    # das pernas postas no chão às pernas caídas: a partir daqui a perna larga o chão e vai de junta em junta
    from scipy.spatial.transform import Rotation, Slerp
    for p in A.PATAS:
        parte, s = p.split("_")
        q0, q1 = dict(pe_E=(16, 29), pe_D=(15, 26)).get(p, (22, 30))
        f = A.suave(q0, q1, a.q)
        for b in A.CADEIA[parte]:
            b += "_" + s
            R0, R1 = a.local(b).copy(), A.giro(np.array([D.g.get(b, np.zeros(3))]))[0]
            if parte == "pe":
                R0[q0 + 1:] = R0[q0 + 1]
            a.R[b] = np.stack([Slerp([0, 1], Rotation.from_matrix(np.stack([R0[i], R1])))(f[i]).as_matrix() for i in range(n)])
    V, _, W = malha()
    A.assentar(a, V, W, [(["pelvis", "lombo", "peito", "escapula_E", "escapula_D"], None)], -12)
    A.assentar(a, V, W, [(["pescoco_1", "pescoco_2", "cabeca", "queixo"], "pescoco_1")], -10, 1, 0, -1, 19)
    A.assentar(a, V, W, [(["pescoco_1", "pescoco_2", "cabeca", "queixo"], "pescoco_1")], -12, 20, 2, 1)
    for s, g in (("E", -1), ("D", 1)):                              # de peito no chão os cotovelos abrem para fora
        A.assentar(a, V, W, [([b + "_" + s for b in A.PO.BRACO[1:]], "umero_" + s)], -8, 6, 2, g, 17)
    for s in "ED":
        A.alisar_giros(a, [b + "_" + s for b in A.PO.BRACO[1:]], 18, 30, 1.6)
        A.assentar(a, V, W, [([b + "_" + s for b in A.PO.BRACO[1:]], "umero_" + s)], -12, 18, 2, 1)
        A.assentar(a, V, W, [([b + "_" + s for b in A.PO.PERNA], "femur_" + s)], -12, 16, 2, 1)
    A.assentar(a, V, W, [(["cauda_1", "cauda_2", "cauda_3"], "cauda_1")], -10, 12, 0, 1)
    return a


FAZ = {"idle-loop": idle_loop, "walk-loop": walk_loop, "run-loop": run_loop, "attack": attack, "hit": hit, "death": death, "alert": alert}


# ---------------------------------------------------------------- ficheiros
def fazer(nomes=()):
    return [FAZ[x]() for x in (nomes or ORDEM) if x in FAZ]


def medir(acoes, contorno=()):
    V, F, W = malha()
    for a in acoes:
        r = A.medir(a, V, W, a.chao, VEL.get(a.nome, 0) * 1000 / A.FPS)
        print(f"[{a.nome}] {a.n} quadros")
        for k, v in r.items():
            print("  ", k, v)
        if a.nome in contorno:
            X = A.pele(a, V, W)
            for nome, az in (("frente", 0), ("lado E", 90), ("lado D", -90), ("costas", 180), ("diagonal", 45)):
                k = A.muda_contorno(X, F, 1, az)
                print(f"   contorno {nome}: {k.max():.0f}% no {k.argmax() + 1}", k.round().astype(int).tolist())
            h = a.ponta("cabeca", a.mundo())
            print("   nariz (mm)", np.linalg.norm(h - h[0], axis=1).round().astype(int).tolist())


def exportar(versoes):
    """O .glb recebe as ações no fim, sem se reescrever nada do modelo. O .fbx sai do Blender, com a mesma cena do modelo.py."""
    import json

    import blender_lib as bl
    import humano as H
    from lobo import modelo
    ac = fazer()
    d = json.loads((AQUI / "design.json").read_text(encoding="utf-8"))
    for v in versoes:
        nome = "lobo" if v == "cheia" else "lobo_leve"
        A.Glb(AQUI / f"{nome}.glb").com_acoes(ac, AQUI / f"{nome}.glb")
        bl.preparar_cena()
        _, arm, _, _ = modelo.gerar(v, d)
        A.acoes_no_blender(arm, ac)
        H.exportar_fbx(AQUI / f"{nome}.fbx", animacoes=True)
        print(v, *(f"{x}: {(AQUI / (nome + x)).stat().st_size / 1e3:.0f} KB" for x in (".glb", ".fbx")))


def conferir(antes):
    """Compara, byte a byte, o bloco do modelo dos .glb de agora com os de antes; nos .fbx, compara a malha importada."""
    import bpy
    for nome in ("lobo", "lobo_leve"):
        a, b = A.Glb(pathlib.Path(antes) / f"{nome}.glb"), A.Glb(AQUI / f"{nome}.glb")
        print(nome, ".glb: bloco binário", "igual" if a.bin == b.bin else "MUDOU", "| nós, malha, pele, materiais, imagens", "iguais" if a.j == b.j else "MUDARAM: " + str([k for k in a.j if a.j[k] != b.j.get(k)]))
        R = []
        for p in (pathlib.Path(antes), AQUI):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.import_scene.fbx(filepath=str(p / f"{nome}.fbx"), use_anim=False)
            ob = next(o for o in bpy.data.objects if o.type == "MESH")
            arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
            me = ob.data
            f = lambda c, k, n: (lambda x: (c.foreach_get(k, x), x)[1])(np.empty(len(c) * n, np.float32))  # noqa: E731
            W = np.zeros((len(me.vertices), len(ob.vertex_groups)))
            for i, x in enumerate(me.vertices):
                for g in x.groups:
                    W[i, g.group] = g.weight
            R.append(dict(vertices=f(me.vertices, "co", 3), cantos=f(me.loops, "vertex_index", 1), uv=f(me.uv_layers[0].data, "uv", 2), pesos=W, ossos=np.concatenate([np.array(b.matrix_local).ravel() for b in arm.data.bones]),
                          nomes=[b.name for b in arm.data.bones] + [g.name for g in ob.vertex_groups], imagens=sorted((i.name, tuple(i.size), hash(np.array(i.pixels[:]).tobytes())) for i in bpy.data.images if i.size[0])))
        x, y = R
        print(nome, ".fbx:", {k: ("igual" if x[k] == y[k] else "MUDOU") if isinstance(x[k], list) else (f"{np.abs(x[k] - y[k]).max():.1e}" if x[k].shape == y[k].shape else "MUDOU") for k in x})


if __name__ == "__main__":
    modo, *r = sys.argv[1:]
    if modo == "provar":
        ac = fazer(r[1:])
        medir(ac)
        A.Glb(AQUI / "lobo_leve.glb").com_acoes(ac, r[0])
    elif modo == "medir":
        medir(fazer(r), ("hit", "alert", "attack"))
    elif modo == "exportar":
        exportar([v for v in ("cheia", "leve") if v in r] or ["cheia", "leve"])
    elif modo == "conferir":
        conferir(r[0])
