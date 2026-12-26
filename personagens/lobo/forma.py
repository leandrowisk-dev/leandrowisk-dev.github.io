"""O corpo do lobo ibérico, em mm, na pose de descanso do esqueleto canino. Frente = -Y, chão em z 0."""
import numpy as np

from animais.forma import Bola, Corda, Degrau, Forma, Inchaco, Perfil

X, Y, Z = np.eye(3)

# cabeça: s cresce do cachaço para o nariz; h é a altura acima do osso
CAB_O = np.array([0, -520., 722.])
CAB_D = np.array([0, -255., -62.]) / np.hypot(255, 62)
CAB_U = np.array([0, CAB_D[2], -CAB_D[1]])


def cab(s, h, x=0.):
    """Ponto da cabeça em (comprimento, altura, lado) -> mundo."""
    s, h, x = np.broadcast_arrays(np.asarray(s, float), h, x)
    return CAB_O + s[..., None] * CAB_D + h[..., None] * CAB_U + x[..., None] * X


# y, baixo, alto, -meia largura, meia largura, quadradura, altura da parte mais larga
TRONCO = [(y, zb, zt, -w, w, n, c) for y, zt, zb, w, n, c in [
    (-428, 575, 515, 22, 2.0, .5), (-412, 622, 470, 50, 2.0, .5), (-385, 662, 432, 70, 2.1, .5), (-345, 692, 402, 82, 2.1, .5), (-300, 701, 389, 90, 2.1, .5),
    (-240, 697, 385, 95, 2.1, .52), (-160, 688, 390, 95, 2.1, .52), (-80, 682, 404, 91, 2.1, .54), (0, 679, 421, 85, 2.1, .56), (80, 678, 435, 78, 2.1, .58),
    (150, 679, 445, 75, 2.1, .6), (215, 679, 458, 74, 2.1, .6), (270, 670, 476, 70, 2.1, .58), (318, 646, 505, 55, 2.0, .55), (345, 618, 540, 34, 2., .5), (356, 596, 562, 14, 2., .5)]]

# ao longo do pescoço (do peito para a cabeça): baixo, alto, meia largura
PESCOCO = [(t, -b, a, -w, w, 2.1, .5) for t, a, b, w in [(-170, 40, 50, 46), (-110, 82, 112, 76), (-40, 108, 146, 98), (35, 114, 160, 110), (100, 116, 158, 110), (155, 104, 146, 102), (200, 82, 124, 92), (240, 50, 86, 74)]]
PES_D = np.array([0, -165., 122.]) / np.hypot(165, 122)
PES_U = np.array([0, PES_D[2], -PES_D[1]])

CRANIO = [(s, -b, a, -w, w, n, c) for s, a, b, w, n, c in [
    (-40, 34, 44, 50, 2, .5), (-10, 50, 70, 68, 2, .5), (22, 59, 78, 76, 2.2, .46), (50, 60, 78, 76, 2.3, .46), (78, 57, 72, 69, 2.4, .48), (100, 52, 62, 60, 2.4, .52), (118, 45, 54, 49, 2.2, .54), (134, 34, 44, 38, 2.1, .5), (150, 12, 30, 18, 2, .5)]]
FOCINHO = [(s, -b, a, -w, w, n, c) for s, a, b, w, n, c in [
    (70, 32, 56, 48, 2.2, .5), (105, 36, 62, 49, 2.4, .46), (130, 35, 62, 47, 2.7, .44), (155, 32.5, 61, 43.5, 2.9, .43), (185, 31, 58, 41, 3., .43), (210, 30.5, 55, 39.5, 2.9, .44), (228, 30, 51, 37, 2.7, .46), (240, 27, 40, 31, 2.4, .5), (247, 19, 19, 19, 2, .5)]]
# o pelo das faces: leque que sai de baixo da orelha e desce até à garganta; de frente é um losango
FACES = [(s, -b, a, -w, w, n, c) for s, a, b, w, n, c in [
    (-70, -8, 92, 86, 1.9, .5), (-30, 12, 102, 95, 1.75, .5), (8, 20, 100, 97, 1.6, .5), (38, 16, 92, 88, 1.6, .5), (64, 4, 78, 70, 1.7, .5), (88, -8, 64, 50, 1.8, .5), (106, -16, 52, 34, 1.9, .5)]]

# pernas em fatias horizontais: z, frente, trás, dentro, fora
BRACO = [(z, yf, yb, xi, xo, n) for z, yf, yb, xi, xo, n in [
    (625, -372, -292, 40, 84, 2), (590, -398, -262, 34, 94, 2), (555, -417, -245, 32, 99, 2.1), (520, -426, -236, 32, 102, 2.1), (480, -418, -230, 33, 103, 2.1), (445, -398, -226, 35, 102, 2.1), (415, -372, -224, 38, 99, 2.1),
    (390, -350, -229, 40, 95, 2.1), (365, -335, -240, 41, 92, 2.1), (335, -327, -250, 42, 88, 2.1), (295, -321, -257, 42, 83, 2.1), (245, -315, -262, 42, 77, 2.1), (195, -311, -267, 41, 73, 2.2), (160, -311, -268, 39, 73, 2.3),
    (134, -314, -266, 37, 74, 2.4), (112, -314, -271, 38, 73, 2.3), (84, -318, -280, 38, 72, 2.3), (58, -328, -286, 37, 73, 2.3), (36, -340, -290, 35, 76, 2.2), (14, -340, -292, 38, 74, 2.)]]
PERNA = [(z, yf, yb, xi, xo, n) for z, yf, yb, xi, xo, n in [
    (640, 175, 300, 30, 66, 2), (605, 158, 335, 26, 80, 2.1), (565, 150, 354, 26, 90, 2.1), (525, 146, 361, 28, 95, 2.1), (485, 142, 358, 31, 99, 2.1), (445, 140, 345, 36, 101, 2.1), (405, 143, 324, 43, 101, 2.1),
    (370, 152, 306, 50, 99, 2.1), (338, 166, 298, 53, 95, 2.1), (305, 187, 303, 53, 90, 2.1), (270, 214, 322, 51, 84, 2.1), (237, 243, 347, 48, 79, 2.1), (210, 268, 370, 46, 76, 2.2), (188, 288, 380, 44, 77, 2.3),
    (166, 301, 375, 43, 78, 2.3), (142, 304, 358, 44, 77, 2.3), (112, 302, 344, 44, 75, 2.2), (82, 297, 337, 44, 74, 2.2), (56, 288, 334, 43, 76, 2.2), (36, 278, 330, 41, 79, 2.2), (14, 280, 326, 43, 77, 2)]]


def _engrossa(T, z0, z1, k):
    """Punho e canela: mais grossos entre z1 e z0, sem mexer no resto."""
    out = []
    for z, yf, yb, xi, xo, n in T:
        q = 1 + k * float(np.clip((z0 - z) / 60, 0, 1) * np.clip((z - z1) / 20, 0, 1))
        a, b = (yf + yb) / 2, (xi + xo) / 2
        out.append((z, a + (yf - a) * q, a + (yb - a) * q, b + (xi - b) * q, b + (xo - b) * q, n))
    return out


BRACO, PERNA = _engrossa(BRACO, 330, 20, .13), _engrossa(PERNA, 230, 20, .12)


def pata(cx, y0, comp, larg, alto, fora=5.):
    """Bloco dos dedos: cheio em cima, chato em baixo. Os sulcos entre os dedos são só relevo pintado."""
    a = np.radians(fora)
    d, x = np.array([np.sin(a), -np.cos(a), 0]), np.array([np.cos(a), np.sin(a), 0])
    m, h = larg / 2, alto
    tab = [(-8, 2, h * 1.05, -m * .62, m * .62, 2.3, .4), (comp * .25, 0, h * 1.1, -m * .86, m * .86, 2.4, .36), (comp * .52, 0, h * 1., -m, m, 2.5, .36), (comp * .72, 0, h * .74, -m * .92, m * .92, 2.5, .38),
           (comp * .88, 1, h * .48, -m * .68, m * .68, 2.4, .42), (comp * .94, 4, h * .30, -m * .40, m * .40, 2.2, .5)]
    out = [("pata", Perfil((cx, y0 + comp, 0), d, Z, x, tab), 16)]
    for g, a in DEDOS:                                       # quatro dedos: os do meio mais à frente
        c = np.array([cx, y0 + comp, 0]) + x * larg * g
        out.append(("dedo", Corda([c + d * comp * .52 + Z * alto * .62, c + d * (comp * a - 9) + Z * 12.5], [larg * .125, larg * .122], 1.), 5))
    return out


PATAS = ((60, -386, 106, 91, 40), (63, 251, 95, 80, 37))          # meio, ponta, comprimento, largura, altura: mão e pé
DEDOS = ((-.355, .94), (-.122, 1.09), (.122, 1.10), (.355, .95))


def forma(pelo=True):
    p = [("tronco", Perfil((0, 0, 0), Y, Z, X, TRONCO), 1),
         ("pescoco", Perfil((0, -355, 598), PES_D, PES_U, X, PESCOCO), 50),
         ("cranio", Perfil(CAB_O, CAB_D, CAB_U, X, CRANIO), 30),
         ("focinho", Perfil(CAB_O, CAB_D, CAB_U, X, FOCINHO), 12),
         ("faces", Perfil(CAB_O, CAB_D, CAB_U, X, FACES), 18),
         ("braco", Perfil((0, 0, 0), Z, Y, X, BRACO), 34),
         ("perna", Perfil((0, 0, 0), Z, Y, X, PERNA), 40),
         ("cauda", Corda([(0, 300, 612), (0, 345, 590), (0, 395, 525), (0, 430, 405), (0, 441, 315), (0, 442, 253)], [32, 38, 50, 61, 49, 12], .94, True), 22)]
    p += pata(*PATAS[0])
    p += pata(*PATAS[1])
    I = [
        # cabeça: arcada sobre o olho, cova do olho, maçã do rosto, base da orelha metida no pelo, sulco da testa, nariz
        Inchaco(cab(107, 43, 34), (21, 9, 13), 9, CAB_D + .35 * CAB_U, CAB_U), Inchaco(cab(126, 18, 36), (17, 11, 13), -10, CAB_D, CAB_U), Inchaco(cab(84, 2, 62), (22, 13, 14), 5, CAB_D, CAB_U),
        Inchaco(cab(34, 56, 58), (30, 22, 22), 9, CAB_D, CAB_U), Inchaco(cab(98, 60, 0), (34, 12, 9), -3.5, CAB_D, CAB_U), Inchaco(cab(238, 8, 0), (12, 14, 18), 3.5, CAB_D, CAB_U),
        # ombro: espinha da escápula, tríceps, dobra por trás do ombro, ponta do ombro
        Inchaco((82, -345, 610), (75, 13, 25), 4, (.1, .5, .86), (0, -1, 0)), Inchaco((98, -262, 465), (52, 26, 25), 6, (0, -.45, 1), (0, 1, 0)),
        Inchaco((92, -200, 500), (95, 26, 26), -6, (0, .18, 1), (0, 1, 0)), Inchaco((86, -408, 522), (24, 20, 24), 5),
        Inchaco((97, -318, 520), (60, 12, 24), -3.5, (0, -.55, .8), (0, 1, 0)),
        # antebraço cheio em cima, cova entre tendões em baixo
        Inchaco((92, -300, 335), (40, 18, 16), 3), Inchaco((74, -272, 215), (45, 7, 12), -2.5),
        # flanco cavado à frente da coxa, coxa, nádega, tendão de aquiles
        Inchaco((84, 118, 545), (55, 38, 26), -8, (0, .3, 1), (0, 1, 0)), Inchaco((102, 236, 480), (72, 40, 24), 6, (0, -.15, 1), (0, 1, 0)),
        Inchaco((92, 300, 410), (75, 14, 24), -4, (0, .3, 1), (0, 1, 0)), Inchaco((76, 318, 242), (40, 10, 14), -4, (0, .62, .78), (0, 1, 0)),
        Inchaco((80, 175, 645), (24, 34, 26), 4),
        # a juba acaba em degrau: da cernelha para baixo, por trás do ombro
        Degrau((-222, 720), (-318, 420), 14, 17, 120), Degrau(cab(-34, 50)[1:], cab(-6, -92)[1:], 9, 12, 75, 42),
        # costelas para dentro da barriga
        Inchaco((80, 40, 470), (32, 70, 30), -4)]
    if pelo:
        I += [Inchaco((0, -330, 722), (24, 85, 34), 12), Inchaco((0, -420, 470), (70, 34, 38), 9), Inchaco((0, -285, 375), (40, 115, 27), 32), Inchaco((95, -190, 640), (50, 14, 40), -3, (0, .3, 1), (0, 1, 0))]
    return Forma(p, I)
