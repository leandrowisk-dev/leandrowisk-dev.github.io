"""
Sons próprios de Vilar do Ermo, sintetizados por código.

Uso:
    python3 jogos/vilar-do-ermo/sons.py          # grava todos em projeto/sons/
"""

import importlib.util
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
ESTUDIO = AQUI.parents[1] / "estudio-jogos"
sys.path.insert(0, str(ESTUDIO))
spec = importlib.util.spec_from_file_location("sons_do_estudio", ESTUDIO / "sons.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
tempo, tom, queda, ruido = base.tempo, base.tom, base.queda, base.ruido


def somar(seg, *partes):
    """Junta sinais começando em instantes diferentes: (início em s, sinal)."""
    s = np.zeros(len(tempo(seg)) + 1)
    for ini, x in partes:
        i = int(ini * base.TAXA)
        x = x[: len(s) - i]
        s[i:i + len(x)] += x
    return s


def sino(f, seg, meia):
    return sum(g * tom(f * r, seg) * queda(seg, meia / (1 + r * 0.45), 0.002)
               for r, g in ((0.5, 0.35), (1, 1), (1.19, 0.5), (2.02, 0.45), (2.74, 0.3), (4.07, 0.16)))


def campainha():
    return sino(880, 1.6, 0.35)


def espanto():
    t = tempo(0.9)
    sopro = ruido(0.9, 250, 1300) * np.sin(np.pi * np.clip(t / 0.9, 0, 1)) ** 2
    return 0.8 * sopro + 0.5 * tom(130 - 45 * t, 0.9) * queda(0.9, 0.3, 0.15)


def erguer():
    terra = ruido(0.8, 60, 500) * queda(0.8, 0.16, 0.03)
    estalos = [(0.05 + 0.09 * i, ruido(0.05, 900, 3500) * queda(0.05, 0.006) * 0.5) for i in range(6)]
    return somar(0.85, (0, terra), *estalos)


def colher():
    t = tempo(0.7)
    brilho = sum(tom(f * (1 + 0.5 * t / 0.7), 0.7) for f in (220, 331, 442)) / 3
    return brilho * np.sin(np.pi * t / 0.7) ** 1.5 + 0.3 * ruido(0.7, 1500, 5000) * np.sin(np.pi * t / 0.7) ** 3


def recusa():
    return somar(0.2, (0, ruido(0.06, 150, 900) * queda(0.06, 0.012)), (0.08, 0.7 * ruido(0.06, 120, 700) * queda(0.06, 0.012)))


def machado_preso():
    return tom(95 * np.exp(-tempo(0.35) * 6) + 45, 0.35) * queda(0.35, 0.07) + 0.7 * ruido(0.35, 150, 1500) * queda(0.35, 0.02)


def golpe_grave():
    return tom(110 * np.exp(-tempo(0.45) * 9) + 36, 0.45) * queda(0.45, 0.09) + 0.5 * ruido(0.45, 400, 4000) * queda(0.45, 0.03) \
        + 0.25 * sino(420, 0.45, 0.08)


def lenha():
    return somar(1.0, *[(0.07 * i + 0.02 * (i % 3), (0.9 - 0.07 * i) * (tom(170 + 35 * (i % 4), 0.14) * queda(0.14, 0.03)
                 + 0.6 * ruido(0.14, 300, 2200) * queda(0.14, 0.015))) for i in range(9)])


def queda_corpo():
    return ruido(0.5, 50, 420) * queda(0.5, 0.08, 0.01) + 0.6 * tom(62, 0.5) * queda(0.5, 0.07)


def ossos():
    return somar(0.6, *[(0.06 * i + 0.01 * (i % 2), (1 - 0.08 * i) * tom(900 + 260 * ((i * 7) % 5), 0.05) * queda(0.05, 0.01)) for i in range(8)])


def alerta():
    return somar(0.6, (0, tom(330, 0.2) * queda(0.2, 0.05) + 0.4 * ruido(0.2, 500, 1800) * queda(0.2, 0.02)),
                 (0.2, tom(330, 0.2) * queda(0.2, 0.05) + 0.4 * ruido(0.2, 500, 1800) * queda(0.2, 0.02)))


def vitoria():
    return somar(3.4, (0, sino(220, 3.2, 0.9)), (0.5, 0.7 * sino(261.6, 2.7, 0.8)), (1.0, 0.7 * sino(329.6, 2.3, 0.8)), (1.0, 0.5 * sino(110, 2.3, 1.0)))


def derrota():
    t = tempo(2.6)
    return somar(2.7, (0, sino(146.8, 2.5, 0.8)), (0.7, 0.8 * sino(138.6, 1.9, 0.7)), (0, 0.35 * ruido(2.6, 60, 300) * np.sin(np.pi * t / 2.6)))


SONS = [campainha, espanto, erguer, colher, recusa, machado_preso, golpe_grave, lenha, queda_corpo, ossos, alerta, vitoria, derrota]

if __name__ == "__main__":
    for f in SONS:
        base.gravar(AQUI / f"projeto/sons/{f.__name__}.wav", f())
    print(f"[sons] {len(SONS)} sons gravados")
