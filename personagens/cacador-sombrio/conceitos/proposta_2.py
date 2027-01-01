"""Caçador Sombrio, proposta 2: A Galhada. Conceito iluminado, não é o modelo do jogo.

    LACAIO_CACHE=<pasta> python3 proposta_2.py --trab <pasta> [--so previa perto grande jogo apagada retrato contorno vizinhos prancha] [--escala .5] [--amostras 24]
"""
import math

import homem as Hm
import base as Ba
import galhada as G
import palco as P
import vestes as Ve

AZ, AZ_C = 16, 166


def figura():
    ps = Hm.pose_2()
    f = Ba.Figura(ps)
    Ve.pernas(f, coxa=False, dobra=False)
    for l in ("Left", "Right"):
        Ve.par(f, Ve.ligaduras(), "couro_negro", l, l + "Leg", tom=.6)
    G.veste(f)
    Ve.maos(f, dois=True)
    a = math.radians(AZ)
    P.cara(f, (-2.2, -P.MIRA * math.cos(a), 2.1))
    P.sobrancelhas(f)
    cortes = G.ombro_da_haste(f)
    G.pele_de_lobo(f, livre=G.onde_rodela(f))
    G.veste_rodela(f)
    P.cabelo_e_barba(f)
    for (c, n), w in zip(cortes, (.9, .7, .7, .7)):
        P.luar_perto(f, c, n, w)
    return f


if __name__ == "__main__":
    P.programa(2, figura, AZ, AZ_C, alvo=(.02, 0, .98), retrato=(20, 5, (.06, -.02, 1.58), 6.6), perto=(
        ("1", AZ, 4, (.02, -.05, 1.50), 5.6), ("2", AZ_C, 14, (.02, .1, 1.45), 6.4), ("3", AZ, 4, (0, 0, 1.02), 5.4), ("4", 60, 12, (.3, .1, 1.72), 4.2)))
