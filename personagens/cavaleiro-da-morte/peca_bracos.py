"""Encaixe `bracos`: do meio do braço à ponta dos dedos."""
import numpy as np

import armadura as A
import ferragem as Fe
from chapas import anel, limpa
from comum import Parte, do_corpo, dos_dois, forro, tira_na_chapa


def bracos(e):
    r = []
    b = "bracos"
    r += dos_dois(e, "braco_0", b, "ferro", limpa(Fe.braco_lamina, 0, n=14, miolo=7), "LeftArm")
    r += dos_dois(e, "braco_1", b, "ferro_pardo", limpa(Fe.braco_lamina, 1, n=14, miolo=6), "LeftArm")
    r += dos_dois(e, "cotovelo_lamina_0", b, "ferro", limpa(A.cotoveleira_lamina, 0, n=8, miolo=2), "LeftElbow", {"LeftArm": 1})
    r += dos_dois(e, "cotovelo_lamina_1", b, "ferro", limpa(A.cotoveleira_lamina, 1, n=8, miolo=2), "LeftElbow", {"LeftForeArm": 1})
    r += dos_dois(e, "cotovelo_copa", b, "ferro_pardo", limpa(Fe.cotovelo_copa, n=14, miolo=13, aros=3), "LeftElbow")
    r += dos_dois(e, "cotovelo_asa", b, "ferro", limpa(Fe.cotovelo_asa, n=13, miolo=7), "LeftElbow")
    r += dos_dois(e, "bracal", b, "ferro", limpa(Fe.bracal, True, n=18, miolo=14, aros=3, tol=.5, quilha=3), "LeftForeArm")
    r += dos_dois(e, "bracal_dentro", b, "ferro", limpa(Fe.bracal, False, n=12, miolo=6), "LeftForeArm")
    for x in (622, 700):
        r += dos_dois(e, f"correia_braco_{x}", b, "couro", tira_na_chapa(Fe.correia_braco, x, n=9), "LeftForeArm")
    r += dos_dois(e, "canhao", b, "ferro_pardo", anel(Fe.punho_sino, colunas=12, linhas=1), "LeftHand")
    r += dos_dois(e, "dorso_da_mao", b, "ferro", limpa(A.dorso, n=11, miolo=8), "LeftHand")
    for l, k in (("Left", 1), ("Right", -1)):
        M = forro(e, lambda V: (V[:, 0] * k > .36) & (V[:, 0] * k < .70), 170, .006)
        r.append(Parte("malha_do_braco_" + ("E" if k > 0 else "D"), b, "malha", M, do_corpo(e, M.V, ossos=[l + "Arm", l + "ForeArm"]), quina=80))
        M = forro(e, lambda V: V[:, 0] * k > .795, 500, .0025)
        r.append(Parte("luva_" + ("E" if k > 0 else "D"), b, "couro", M, do_corpo(e, M.V, k=3), quina=80))
    return r
