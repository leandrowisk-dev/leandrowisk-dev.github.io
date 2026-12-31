"""A luz das peças da luta: uma só fonte quente, de cima à esquerda, e um recorte frio."""
from base import *
def luzes(c=(0, 0, 0)):
    mundo(0.5, "sepulchral_chapel_basement.hdr", gira=2.0)
    luz("AREA", (-9, 7, 9), (2, -1, 0), 9000, (1.0, 0.82, 0.60), 1.6); luz("AREA", (9, 5, 5), (3, -1, 0), 1100, (0.45, 0.65, 1.0), 2)
