"""Caçador Sombrio, proposta 3: A Casca de Teixo. Conceito iluminado, não é o modelo do jogo.

    LACAIO_CACHE=<pasta> python3 proposta_3.py --trab <pasta> [--so previa perto grande jogo apagada retrato contorno vizinhos prancha] [--escala .5] [--amostras 24]
"""
import math

import homem as Hm
import base as Ba
import casca as T
import palco as P
import vestes as Ve

AZ, AZ_C = 22, 160


def figura():
    ps = Hm.pose_3()
    f = Ba.Figura(ps)
    Ve.pernas(f, coxa=True, dobra=False)
    T.veste(f)
    Ve.maos(f, dois=True)
    a = math.radians(AZ)
    P.cara(f, (P.MIRA * math.sin(a) * .5, -P.MIRA * math.cos(a), 1.3))
    P.sobrancelhas(f)
    for p, n, w in T.veste_casca(f):
        P.luar_perto(f, p, n, .30 * w)
    P.cabelo_e_barba(f)
    return f


if __name__ == "__main__":
    P.programa(3, figura, AZ, AZ_C, retrato=(AZ, 5, (.02, -.06, 1.46), 6.6), perto=(
        ("1", AZ, 4, (0, -.05, 1.48), 5.6), ("2", AZ_C, 10, (0, .05, 1.28), 6.0), ("3", AZ, 4, (0, 0, 1.02), 5.4), ("4", AZ, 6, (0, 0, .34), 6.4)))
