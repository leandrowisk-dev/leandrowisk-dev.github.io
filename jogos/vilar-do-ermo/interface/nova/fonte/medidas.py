"""Onde fica cada coisa na luta, em unidades de 1280 x 592. O Blender e a montagem leem daqui."""
import math
A = (1156, 478); RA = 78          # Atacar
R = 176
def no(ang, r=R): a = math.radians(ang); return (A[0] + r * math.cos(a), A[1] - r * math.sin(a))
ESQUIVA = no(196); H1, H2, H3, H4 = no(163.5), no(131), no(98.5), no(66)
RH = 44; RE = 46
SUPREMA = (1214, 200); RS = 54
VIDA = (446, 532); MANA = (776, 532); RV = 54
POCAO = (890, 536); RP = 42
CORPOS = [(520 + i * 30.3, 547) for i in range(7)]
MINI = (92, 92); RM = 70
