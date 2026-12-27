"""Encaixe `bracos`: do meio do braço à ponta dos dedos."""
import numpy as np

import armadura as A
import ferragem as Fe
from chapas import Malha, anel, faixa, limpa
from comum import A3, Parte, do_corpo, dos_dois, forro, tira_na_chapa, unit, vs


def bracos(e):
    r = []
    b = "bracos"
    r += dos_dois(e, "braco_0", b, "ferro", faixa(Fe.braco_lamina, 0, colunas=6) if vs(0, 1) else limpa(Fe.braco_lamina, 0, n=14, miolo=7), "LeftArm")
    r += dos_dois(e, "braco_1", b, "ferro_pardo", faixa(Fe.braco_lamina, 1, colunas=6) if vs(0, 1) else limpa(Fe.braco_lamina, 1, n=14, miolo=6), "LeftArm")
    r += dos_dois(e, "cotovelo_lamina_0", b, "ferro", limpa(A.cotoveleira_lamina, 0, n=vs(8, 6), miolo=vs(2, 0), aros=vs(2, 0)), "LeftElbow", {"LeftArm": 1})
    r += dos_dois(e, "cotovelo_lamina_1", b, "ferro", limpa(A.cotoveleira_lamina, 1, n=vs(8, 6), miolo=vs(2, 0), aros=vs(2, 0)), "LeftElbow", {"LeftForeArm": 1})
    r += dos_dois(e, "cotovelo_copa", b, "ferro_pardo", limpa(Fe.cotovelo_copa, n=vs(14, 9), miolo=vs(13, 5), aros=vs(3, 1)), "LeftElbow")
    r += dos_dois(e, "cotovelo_asa", b, "ferro", limpa(Fe.cotovelo_asa, n=vs(13, 8), miolo=vs(7, 2), aros=vs(2, 0)), "LeftElbow")
    r += dos_dois(e, "bracal", b, "ferro", limpa(Fe.bracal, True, n=vs(18, 10), miolo=vs(14, 4), aros=vs(3, 1), tol=.5, quilha=vs(3, 2)), "LeftForeArm")
    r += dos_dois(e, "bracal_dentro", b, "ferro", faixa(Fe.bracal, False, colunas=5, linhas=1, baixo=False) if vs(0, 1) else limpa(Fe.bracal, False, n=12, miolo=6), "LeftForeArm")
    for x in (622, 700):
        r += dos_dois(e, f"correia_braco_{x}", b, "couro", tira_na_chapa(Fe.correia_braco, x, n=vs(9, 5), plana=vs(False, True)), "LeftForeArm")
    r += dos_dois(e, "canhao", b, "ferro_pardo", anel(Fe.punho_sino, colunas=vs(12, 8), linhas=vs(1, 0), aros=vs(2, 1), cima=vs(True, False)), "LeftHand")
    r += dos_dois(e, "dorso_da_mao", b, "ferro", limpa(A.dorso, n=vs(11, 7), miolo=vs(8, 2), aros=vs(2, 0)), "LeftHand")
    for l, k in (("Left", 1), ("Right", -1)):
        M = forro(e, lambda V: (V[:, 0] * k > .36) & (V[:, 0] * k < .70), vs(170, 56), .006)
        r.append(Parte("malha_do_braco_" + ("E" if k > 0 else "D"), b, "malha", M, do_corpo(e, M.V, ossos=[l + "Arm", l + "ForeArm"]), quina=80))
    return r + luvas(e)


def luvas(e):
    """Cheia: o corpo humano por baixo do couro. Leve: mão feita à mão. As falanges de ferro do desenho vêm no relevo (`relevo.py`)."""
    if vs(0, 1):
        return _mao_leve(e)
    r = []
    for l, k in (("Left", 1), ("Right", -1)):
        M = forro(e, lambda V: V[:, 0] * k > .795, 455, .0025)
        M.campo = ("luva",)
        r.append(Parte("luva_" + ("E" if k > 0 else "D"), "bracos", "couro", M, do_corpo(e, M.V, k=3), quina=80))
    return r


DEDOS = ("Thumb", "Index", "Middle", "Ring", "Pinky")


def _mao_leve(e):
    """Palma em anéis de oito e cinco dedos de secção quadrada, um anel por junta. O polegar sai solto da palma."""
    V, F, W = [], [], {}

    def pesa(n, d):
        for q, w in d.items():
            W.setdefault("Left" + q, {})[n] = w
    # palma: medida no corpo, do pulso aos nós dos dedos
    dedo = sum(e.W[:, e.i[f"LeftHand{d}{n}"]] for d in DEDOS for n in "123")
    pal = e.V0[(e.V0[:, 0] > .78) & (dedo < .55)]
    xs = (.797, .846, .892, .930)
    for i, x in enumerate(xs):
        q = pal[np.abs(pal[:, 0] - min(x, .915)) < .012]
        y0, y1, z0, z1 = q[:, 1].min() - .003, q[:, 1].max() + .003, q[:, 2].min() - .003, q[:, 2].max() + .003
        for u, v in ((0, .28), (.22, 0), (.78, 0), (1, .28), (1, .75), (.74, 1), (.26, 1), (0, .75)):
            n = len(V)
            V.append((x - (.012 * abs(u - .5) if i == 3 else 0), y0 + (y1 - y0) * u, z0 + (z1 - z0) * v))
            pesa(n, {"ForeArm": .4, "Hand": .6} if i == 0 else {"Hand": 1})
    for i in range(3):
        for j in range(8):
            a, b, c, d = i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j
            F += [(a, c, b), (a, d, c)]
    F += [(24, 24 + j + 1, 24 + j) for j in range(1, 7)]
    for d in DEDOS:
        p = [e.h0(f"LeftHand{d}{n}") for n in "123"]
        r = {"Thumb": .0145, "Pinky": .0110}.get(d, .0128)
        fim = p[2] + unit(e.tl[e.i[f"LeftHand{d}3"]] - p[2]) * (.031 if d != "Pinky" else .025)
        C = [p[0] - unit(p[1] - p[0]) * (.012 if d != "Thumb" else -.002), p[1], p[2], fim]
        N0 = unit(np.cross(p[1] - p[0], p[2] - p[1])) if d == "Thumb" else A3(0, 1, 0)
        n0 = len(V)
        for i, (c, rr) in enumerate(zip(C, (r * 1.02, r, r * .92, r * .60))):
            T = unit(C[min(i + 1, 3)] - C[max(i - 1, 0)])
            a = unit(N0 - T * (N0 @ T))
            b = np.cross(T, a)
            if b[2] < 0:
                b = -b
            for u, v in ((-.95, -.80), (.95, -.80), (.80, .95), (-.80, .95)):
                n = len(V)
                V.append(c + a * u * rr + b * v * rr)
                o = [f"Hand{d}1", f"Hand{d}2", f"Hand{d}3"]
                pesa(n, {o[0]: 1} if i == 0 else {o[i - 1]: .5, o[i]: .5} if i < 3 else {o[2]: 1})
        for i in range(3):
            for j in range(4):
                a, b, c, q = n0 + i * 4 + j, n0 + i * 4 + (j + 1) % 4, n0 + (i + 1) * 4 + (j + 1) % 4, n0 + (i + 1) * 4 + j
                F += [(a, b, c), (a, c, q)]
        F += [(n0 + 12, n0 + 13, n0 + 14), (n0 + 12, n0 + 14, n0 + 15)]
    V, F = np.array(V), np.array(F)
    # faces para fora, bocado a bocado
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    k = connected_components(coo_matrix((np.ones(len(F) * 3), (F.ravel(), np.roll(F, 1, 1).ravel())), (len(V),) * 2), directed=False)[1][F[:, 0]]
    for q in np.unique(k):
        f = F[k == q]
        cr = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]])
        if (cr * (V[f].mean(1) - V[np.unique(f)].mean(0))).sum() < 0:
            F[k == q] = f[:, ::-1]
    r = []
    for l, M in (("E", Malha(V, F, S=V * 1000, campo=("luva",))), ("D", Malha(V, F, S=V * 1000, campo=("luva",)).espelho())):
        P_ = {}
        for o, w in W.items():
            x = np.zeros(len(V))
            x[list(w)] = list(w.values())
            P_[o if l == "E" else o.replace("Left", "Right")] = x
        r.append(Parte("luva_" + l, "bracos", "couro", M, P_, quina=48))
    return r
