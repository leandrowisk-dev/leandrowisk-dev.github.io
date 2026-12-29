"""A pose da imagem aprovada e as poses de prova. Cada função recebe o esqueleto a zero e deixa-o na pose."""
import math

import numpy as np

import corpo_b as B
import fina as Fi
from esqueleto import A3, giro, unit

ROD = giro


def altura_do_pe(e, tomba=0):
    """Altura do tornozelo para o ponto mais baixo da sola tocar no chão."""
    V = Fi.forma_("bota")[0] - e.h0("LeftFoot")
    V = V[V[:, 2] < -.05]
    return float(-(V @ giro((1, 0, 0), tomba).T)[:, 2].min()) + .001


def _frente(e, l):
    """Graus da coxa para a frente (>0) e para o lado de fora, medidos na bacia."""
    H = e.R["Hips"]
    a = H.T @ (e.p[l + "Leg"] - e.p[l + "UpLeg"])
    b = e.h0(l + "Leg") - e.h0(l + "UpLeg")
    g = lambda v: math.degrees(math.atan2(-v[1], -v[2]))  # noqa: E731
    k = 1 if l == "Left" else -1
    f = lambda v: math.degrees(math.atan2(k * v[0], -v[2]))  # noqa: E731
    return g(a) - g(b), f(a) - f(b)


# a saia nasce com a queda da imagem aprovada, a meio de um passo: só o que passa destes ângulos (graus) faz rodar cada pano
JA_CEDE = {"FD": 14, "FE": 0, "TE": 0, "TD": 0}


def pano(e, solta=0.0):
    """Os ossos da saia seguem as coxas: 85% da que sobe à frente, 85% da que recua atrás; os de baixo endireitam a queda."""
    m = e.mexe
    c = {L: _frente(e, l) for L, l in (("E", "Left"), ("D", "Right"))}
    for L in "ED":
        k = 1 if L == "E" else -1
        f, lado = c[L]
        fr = np.clip(max(.85 * (f - JA_CEDE["F" + L]), -5 if f < -5 else 0), -5, 65)
        tr = np.clip(max(.85 * (-f - JA_CEDE["T" + L]), 0), -5, 45)
        ab = np.clip(max(lado - 4, 0) * .6, 0, 12)
        o = c["D" if L == "E" else "E"][0]                             # a outra perna sai pela racha: este lado arreda-se
        m[f"sec_saia_F{L}1"] = giro((0, 1, 0), -k * max(ab, min(18, max(o - 25, 0) * .514))) @ giro((1, 0, 0), -fr)
        m[f"sec_saia_T{L}1"] = giro((0, 1, 0), -k * ab) @ giro((1, 0, 0), tr)
        m[f"sec_saia_F{L}2"] = giro((1, 0, 0), np.clip(.20 * fr + solta, 0, 35))
        n = "Left" if L == "E" else "Right"                            # o joelho dobrado atrás leva a barra consigo
        joelho = math.degrees(math.acos(np.clip(unit(e.p[n + "Leg"] - e.p[n + "UpLeg"]) @ unit(e.p[n + "Foot"] - e.p[n + "Leg"]), -1, 1)))
        m[f"sec_saia_T{L}2"] = giro((1, 0, 0), np.clip(1.4 * (joelho - 20) if f < 0 else 0, 0, 40))


def tranca(e, graus=(0, 0, 0), lado=0):
    """Graus > 0 afastam a trança das costas; lado > 0 para a esquerda dela."""
    for i, g in enumerate(graus, 1):
        e.mexe[f"sec_tranca_{i}"] = giro((0, 1, 0), -lado * i / 3) @ giro((1, 0, 0), g)


def descanso(e):
    pass


def desenho(e):
    """A pose da proposta 3b: passo sem pressa, mão direita em garra, cara para quem olha."""
    e.tronco(quadril=(-.018, .015, 0), bacia=(2, -5, 7))
    pd, pe = A3(-.055, -.23, altura_do_pe(e)), A3(.050, .27, altura_do_pe(e, 24))
    e.assenta({"Right": pd, "Left": pe}, .992)
    e.dorso(coluna=(-2, 6, 0), cabeca=(-9, -4, 25))
    e.perna("Right", pd, (-.06, -1, 0), 5)
    e.perna("Left", pe, (.10, -1, 0), 6, 24)
    e.ombro("Left", -4, 0)
    e.ombro("Right", 4, 0)
    e.braco("Right", A3(-.400, -.300, 1.168), (-.62, .55, -.55), B.quadro_mao((-.30, -.62, .46), (.10, -.42, .90), "Right"))
    e.dedos("Right", {"Index": (2, 26, 18), "Middle": (12, 34, 22), "Ring": (20, 40, 26), "Pinky": (14, 40, 30)}, (-6, 26, 10, 20), 20)
    e.braco("Left", A3(.385, .160, .993), (.75, .62, 0), B.quadro_mao((.36, .16, -.92), (-.55, .60, -.55), "Left"))
    e.dedos("Left", (18, 26, 16), (4, 14, 10, 14), 12)
    pano(e)
    tranca(e, (6, 4, 0))


def parada(e):
    """Braços caídos: de onde se contam os ângulos da cabeça."""
    for l, k in (("Left", 1), ("Right", -1)):
        e.braco(l, e.p[l + "Arm"] + A3(k * .22, -.03, -.46), (k * .6, .8, 0))
        e.dedos(l, (18, 26, 16), (4, 14, 10, 14))


def cabeca(e, baixa=0, vira=0, tomba=0):
    """Graus somados: pescoço 40%, cabeça 60%. A trança compensa para ficar por fora da gola e das costas."""
    for n, f in (("Neck", .4), ("Head", .6)):
        T = e.R["Spine2"]
        e.gira(n, T @ giro((0, 0, 1), vira * f) @ giro((1, 0, 0), baixa * f) @ giro((0, 1, 0), tomba * f) @ T.T)
    R = e.R["Spine2"].T @ e.R["Head"]                                 # o primeiro osso da trança desfaz o giro da cabeça e abre um pouco para trás
    e.mexe["sec_tranca_1"] = R.T @ giro((1, 0, 0), min(20, 6 + .30 * abs(vira) + max(-baixa, 0) * .5 + max(baixa, 0) * .6))


def passada(e, frente="Right"):
    """Passada larga: coxa da frente a 60 graus, a de trás a 30."""
    tras = "Left" if frente == "Right" else "Right"
    e.tronco(quadril=(0, 0, 0), bacia=(4, 0, 0))
    e.dorso(coluna=(6, 0, 0), cabeca=(-6, 0, 0))
    H = e.R["Hips"]
    for l, g, j in ((frente, 60, 70), (tras, -30, 40)):
        k = 1 if l == "Left" else -1
        a, b = np.linalg.norm(e.h0(l + "Leg") - e.h0(l + "UpLeg")), np.linalg.norm(e.h0(l + "Foot") - e.h0(l + "Leg"))
        d = lambda x: np.array([k * .05, -math.sin(math.radians(x)), -math.cos(math.radians(x))])  # noqa: E731
        p = e.p[l + "UpLeg"] + H @ (unit(d(g)) * a + unit(d(g - j)) * b)
        e.perna(l, p, H @ A3(k * .05, -1, .25 if g > 0 else -.3), 6, 0 if g > 0 else 45)
    e.braco("Left", e.p["LeftArm"] + A3(.26, -.18, -.38), (.6, .8, 0))
    e.braco("Right", e.p["RightArm"] + A3(-.26, .16, -.40), (-.6, .8, 0))
    for l in ("Left", "Right"):
        e.dedos(l, (18, 26, 16), (4, 14, 10, 14))
    pano(e)
    tranca(e, (6, 6, 4))


def braco_esq(e, graus):
    """Braço esquerdo levantado de lado: 0 caído, 90 em T, 140 acima do ombro (a clavícula ajuda)."""
    a = math.radians(graus)
    e.ombro("Left", max(0, graus - 60) * .07, 0)
    d = A3(math.sin(a), -.02, -math.cos(a))
    e.braco("Left", e.p["LeftArm"] + unit(d + A3(.08 if graus < 10 else 0, 0, 0)) * .478, (.3, .8, -.2))
    e.braco("Right", e.p["RightArm"] + A3(-.22, -.03, -.46), (-.6, .8, 0))


PUNHO = {"Index": (72, 75, 20), "Middle": (80, 84, 20), "Ring": (66, 84, 34), "Pinky": (58, 66, 39)}


def segura(e, lado="Right", raio=.017, abre=0):
    """Mão fechada num cilindro ao longo do eixo da pega."""
    e.dedos(lado, PUNHO, (50, 54, 16, 27), 3)


POSES = {"descanso": descanso, "desenho": desenho, "parada": parada, "passada": passada, "passada_e": lambda e: passada(e, "Left"),
         "braco_0": lambda e: braco_esq(e, 0), "braco_90": lambda e: braco_esq(e, 90), "braco_140": lambda e: braco_esq(e, 140)}
for _n, _k in (("vira_e", dict(vira=30)), ("vira_d", dict(vira=-30)), ("baixa", dict(baixa=10)), ("levanta", dict(baixa=-20)), ("tomba_e", dict(tomba=10)), ("tomba_d", dict(tomba=-10)),
               ("vira_baixa_e", dict(vira=30, baixa=10)), ("vira_baixa_d", dict(vira=-30, baixa=10))):
    POSES[_n] = lambda e, k=_k: (parada(e), cabeca(e, **k))
