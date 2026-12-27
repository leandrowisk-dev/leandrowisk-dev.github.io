"""Pose do desenho e as cinco poses de prova. Cada função recebe o esqueleto a zero e deixa-o na pose."""
import numpy as np

from comum import A3, giro, unit

CHAO = .104                                                           # altura do tornozelo com a sola no chão


def manta(e, frente=0, lado=0, abre=0, dobra=0):
    """Graus: frente > 0 leva a manta para trás (afasta-a das pernas); lado > 0 para a esquerda dele."""
    m = e.mexe
    m["sec_crina_1"] = giro((1, 0, 0), max(frente, 0) * .75)            # a crina acompanha o pano, para não o atravessar
    m["sec_crina_2"] = giro((1, 0, 0), max(frente, 0) * .15)
    m["sec_manta_1"] = giro((0, 1, 0), -lado * .25) @ giro((1, 0, 0), frente * .3)
    for L, k in (("E", 1), ("D", -1)):
        m[f"sec_manta_{L}1"] = giro((0, 1, 0), -lado * .5 - k * abre) @ giro((1, 0, 0), frente * .5)
        m[f"sec_manta_{L}2"] = giro((0, 1, 0), -lado * .4 - k * abre * .5) @ giro((1, 0, 0), frente * .4 + dobra)


def descanso(e):
    pass


def desenho(e):
    """`pose_b` do conceito: peso na perna direita, esquerda solta à frente."""
    e.tronco(quadril=(-.045, .0, 0), bacia=(-3, 6, 10))
    pe, pd = A3(.235, -.165, CHAO), A3(-.175, .075, CHAO)
    e.assenta({"Right": pd}, .992)
    e.dorso(coluna=(5, -11, -15), cabeca=(13, 5, 20))
    e.perna("Right", pd, (-.38, -1, 0), 26)
    e.perna("Left", pe, (.34, -1, 0), 20)
    e.ombro("Left", 4, -3)
    e.ombro("Right", 6, -5)
    d = unit((.16, -.80, -.56))
    e.segura("Right", A3(-.50, -.115, 1.01), d, (-.72, .70, 0), raio=.023)
    e.dedos("Right", (66, 78, 46), (34, -6, 34, 40))
    e.braco("Left", (.50, -.06, 1.045), (.66, .75, -.05), None)
    e.poe("LeftHand", e.R["LeftForeArm"] @ giro((0, 1, 0), 8))
    e.dedos("Left", {"Index": (20, 30, 18), "Middle": (30, 38, 24), "Ring": (36, 44, 26), "Pinky": (40, 46, 28)}, (14, 4, 14, 16), 6)
    manta(e, frente=14, lado=26)


def parado(e):
    """O descanso com os braços caídos: a pose de onde se contam os ângulos da cabeça."""
    for l, k in (("Left", 1), ("Right", -1)):
        e.braco(l, e.p[l + "Arm"] + A3(k * .24, -.05, -.50), (k * .6, .8, 0))
        e.dedos(l, (24, 32, 20), (14, 4, 14, 16))


def cabeca(e, baixa=0, vira=0, tomba=0):
    """Graus somados à pose: pescoço 40%, cabeça 60%."""
    for n, f in (("Neck", .4), ("Head", .6)):
        T = e.R["Spine2"]
        e.gira(n, T @ giro((0, 0, 1), vira * f) @ giro((1, 0, 0), baixa * f) @ giro((0, 1, 0), tomba * f) @ T.T)
    if abs(vira) > 25:                                                # a ombreira do lado para onde vira cede até 0,04
        k = min(1, (abs(vira) - 25) / 15)
        L = "E" if vira > 0 else "D"
        e.desliza[f"sec_ombro_{L}1"] = (np.sign(vira) * .036 * k, 0, -.016 * k)


def _maos(e, dir_, esq=None):
    for l, g in (("Right", dir_), ("Left", esq or dir_)):
        e.dedos(l, (66, 78, 46) if g == "fecha" else (24, 32, 20), (34, -6, 34, 40) if g == "fecha" else (14, 4, 14, 16))


def agachar(e):
    """Anca a 90 graus, joelho a 110."""
    e.tronco(quadril=(0, .20, 0), bacia=(14, 0, 0))
    e.p["Hips"] = A3(0, .17, .66)
    e.filhos("Hips")
    e.dorso(coluna=(20, 0, 0), cabeca=(-20, 0, 0))
    e.perna("Left", A3(.23, -.10, CHAO), (.36, -1, .1), 18)
    e.perna("Right", A3(-.23, .02, CHAO), (-.36, -1, .1), 18)
    e.braco("Left", e.p["LeftArm"] + A3(.22, -.36, -.28), (.8, .3, -.3))
    e.braco("Right", e.p["RightArm"] + A3(-.22, -.36, -.28), (-.8, .3, -.3))
    _maos(e, "solta")
    manta(e, frente=-34, abre=8, dobra=44)
    e.mexe["sec_crina_1"] = giro((1, 0, 0), 32)


def ao_alto(e):
    """Braços a 140 graus, clavícula 20, tronco arqueado 15, cotovelos dobrados."""
    e.tronco(quadril=(0, 0, 0), bacia=(-4, 0, 0))
    e.assenta({"Left": A3(.20, -.14, CHAO), "Right": A3(-.22, .16, CHAO)}, .975)
    e.dorso(coluna=(-15, 0, 0), cabeca=(6, 0, 0))
    e.perna("Left", A3(.20, -.14, CHAO), (.22, -1, 0), 14)
    e.perna("Right", A3(-.22, .16, CHAO), (-.30, -1, 0), 24)
    for l, k in (("Left", 1), ("Right", -1)):
        e.ombro(l, 0, 20)
        a = e.p[l + "Arm"]
        T = e.R["Spine2"]
        e.braco(l, a + T @ A3(k * .10, -.12, .40), T @ A3(k * 1, .35, .1))
        for n in ("1", "2"):
            e.desliza[f"sec_ombro_{'E' if k > 0 else 'D'}{n}"] = (k * .025, 0, -.02 if n == "1" else -.01)
    _maos(e, "fecha")
    manta(e, frente=50, dobra=-8)


HASTE = {}


def duas_maos(e):
    """Golpe a duas mãos, a meio: a haste cruza à frente do peito, por baixo dos dentes."""
    e.tronco(quadril=(.03, -.06, 0), bacia=(4, 0, -14))
    pe, pd = A3(.24, -.36, CHAO), A3(-.22, .26, CHAO)
    e.assenta({"Left": pe, "Right": pd}, .965)
    e.dorso(coluna=(10, 0, -14), cabeca=(-4, 0, 22))
    e.perna("Left", pe, (.20, -1, 0), 10)
    e.perna("Right", pd, (-.45, -1, 0), 34)
    e.ombro("Left", 14, 0)
    e.ombro("Right", 16, 0)
    c = A3(-.02, -.60, 1.16)
    d = unit((.86, -.34, .20))
    e.segura("Right", c - d * .20, d, (-.8, .4, -.4), raio=.020)
    e.segura("Left", c + d * .22, d, (.8, .4, -.5), raio=.020)
    HASTE["duas_maos"] = (c - d * .55, c + d * 1.05)
    _maos(e, "fecha")
    manta(e, frente=26, lado=-10, abre=4)


def corrida(e):
    e.tronco(quadril=(0, 0, 0), bacia=(6, 0, -8))
    pd = A3(-.12, -.30, CHAO)
    e.assenta({"Right": pd}, .955)
    e.dorso(coluna=(6, 0, 16), cabeca=(-10, 0, -8))
    e.perna("Right", pd, (-.12, -1, 0), 8)
    e.perna("Left", e.p["LeftUpLeg"] + A3(.04, .62, -.60), (.10, -1, -.35), 6, 48)
    e.braco("Left", e.p["LeftArm"] + A3(.10, -.34, -.24), (.45, .5, -.8))
    e.braco("Right", e.p["RightArm"] + A3(-.20, .26, -.36), (-.35, .9, .1))
    _maos(e, "fecha")
    manta(e, frente=52, abre=4, dobra=10)


def queda(e, rola=26, deita=-76):
    """Fim da `death`: de joelhos, tombado sobre o ombro direito; o crânio pousa de lado."""
    e.tronco(bacia=(0, 0, 0))
    e.dorso(coluna=(18, -42, -6), cabeca=(8, -12, -20))
    h = e.p["LeftUpLeg"]
    e.perna("Left", h + A3(-.10, -.12, -.66), (-.05, -1, -.2), 4, 40)
    h = e.p["RightUpLeg"]
    e.perna("Right", h + A3(.02, .30, -.56), (-.02, -1, -.3), 4, 55)
    a = e.p["RightArm"]
    e.braco("Right", a + A3(.10, -.36, -.36), (-.5, .3, -.8))
    e.braco("Left", e.p["LeftArm"] + A3(-.06, -.34, -.34), (.7, .5, 0))
    _maos(e, "solta")
    manta(e, frente=0, lado=-72, dobra=6)
    T = giro((0, 1, 0), deita) @ giro((0, 0, 1), -rola)                # tomba para a direita dele, um pouco para a frente
    p0 = e.p["Hips"].copy()
    for n in e.nomes:
        e.R[n] = T @ e.R[n]
        e.p[n] = T @ (e.p[n] - p0) + p0


POSES = {"descanso": descanso, "desenho": desenho, "parado": parado, "agachar": agachar, "ao_alto": ao_alto, "duas_maos": duas_maos, "corrida": corrida, "queda": queda}
