"""Onde fica cada coisa na luta, em unidades de 1280 x 592. O Blender e a montagem leem daqui.
O raio é o do vão do aro; o toque vai até a beira de fora do aro (mais 6): 84 nas habilidades."""
import math
A = (1160, 486); RA = 62          # Atacar
R = 148
def no(ang, r=R): a = math.radians(ang); return (A[0] + r * math.cos(a), A[1] - r * math.sin(a))
ESQUIVA = no(202); H1, H2, H3, H4 = no(166.6), no(131.2), no(95.8), no(60.4)
RH = 36; RE = 36
SUPREMA = (1220, 254); RS = 44
VIDA = (490, 536); MANA = (790, 536); RV = 48
POCAO = (890, 541); RP = 34
CORPOS = [(558 + i * 27.4, 547) for i in range(7)]
MINI = (1206, 76); RM = 58
LIVRO = (1098, 50)
