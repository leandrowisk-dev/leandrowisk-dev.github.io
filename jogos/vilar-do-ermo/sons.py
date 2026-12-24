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


def estalo_ossos():
    """Lacaio que estoura: pancada seca e lascas de osso em volta."""
    lascas = [(0.02 + 0.028 * i, (0.9 - 0.06 * i) * tom(1150 + 330 * ((i * 5) % 7), 0.06) * queda(0.06, 0.009)) for i in range(12)]
    return somar(0.7, (0, 1.2 * ruido(0.3, 80, 900) * queda(0.3, 0.05)), (0, tom(70, 0.35) * queda(0.35, 0.08)), *lascas)


def ordem():
    """Avançar: duas batidas de báculo no chão e um sopro grave que sobe."""
    batida = tom(120, 0.2) * queda(0.2, 0.04) + 0.6 * ruido(0.2, 200, 1400) * queda(0.2, 0.012)
    t = tempo(0.5)
    return somar(0.75, (0, batida), (0.13, 1.2 * batida), (0.15, 0.45 * tom(150 + 120 * t, 0.5) * queda(0.5, 0.18, 0.08)))


def cortejo():
    """Muitos se erguem: três sinos graves e a terra toda."""
    terra = ruido(1.4, 50, 450) * queda(1.4, 0.35, 0.08)
    return somar(2.2, (0, 0.8 * terra), (0, sino(196, 2.0, 0.6)), (0.12, 0.7 * sino(233, 1.8, 0.5)), (0.24, 0.6 * sino(294, 1.7, 0.5)))


def tenaz():
    """A tenaz fecha: ferro com ferro."""
    return somar(0.4, *[(d, g * sum(a * tom(f, 0.35) * queda(0.35, m) for f, a, m in ((1480, 1, 0.05), (2310, 0.6, 0.035), (3870, 0.4, 0.02))))
                        for d, g in ((0, 0.6), (0.045, 1.0))])


def pronta():
    """Habilidade de volta: uma nota curta."""
    return somar(0.3, (0, 0.5 * tom(660, 0.12) * queda(0.12, 0.03)), (0.07, 0.6 * tom(990, 0.2) * queda(0.2, 0.05)))


def vitoria():
    return somar(3.4, (0, sino(220, 3.2, 0.9)), (0.5, 0.7 * sino(261.6, 2.7, 0.8)), (1.0, 0.7 * sino(329.6, 2.3, 0.8)), (1.0, 0.5 * sino(110, 2.3, 1.0)))


def derrota():
    t = tempo(2.6)
    return somar(2.7, (0, sino(146.8, 2.5, 0.8)), (0.7, 0.8 * sino(138.6, 1.9, 0.7)), (0, 0.35 * ruido(2.6, 60, 300) * np.sin(np.pi * t / 2.6)))


def sino_rebate():
    """O sino da vila, depressa e desafinado."""
    return somar(2.2, *[(0.32 * i, (1 - 0.08 * i) * sino(392 if i % 2 else 370, 0.9, 0.3)) for i in range(5)])


def reza():
    """Voz baixa que chama por um nome."""
    t = tempo(1.4)
    voz = sum(tom(f + 4 * np.sin(2 * np.pi * 5 * t), 1.4) / n for n, f in ((1, 233), (2, 466), (3.5, 700)))
    return 0.6 * voz * np.sin(np.pi * t / 1.4) ** 1.2 + 0.15 * ruido(1.4, 600, 2500) * np.sin(np.pi * t / 1.4) ** 2


def nivel():
    return somar(1.5, *[(0.11 * i, 0.6 * sino(f, 1.1, 0.3)) for i, f in enumerate((330, 440, 554, 660))])


def peca():
    return somar(0.35, (0, 0.6 * tom(1320, 0.2) * queda(0.2, 0.04)), (0.06, 0.5 * tom(1760, 0.25) * queda(0.25, 0.05)))


def vestir():
    """Couro e fivela."""
    return somar(0.35, (0, 0.8 * ruido(0.12, 300, 1800) * queda(0.12, 0.03)), (0.11, 0.5 * tom(1480, 0.18) * queda(0.18, 0.03)), (0.11, 0.4 * ruido(0.08, 1500, 5000) * queda(0.08, 0.01)))


def voz(seg, f0, f1, formas, sopro=0.2):
    """Grito sem palavra: serra grave filtrada em duas ressonâncias."""
    t = tempo(seg)
    f = f0 + (f1 - f0) * np.sin(np.pi * np.clip(t / seg, 0, 1)) ** 0.7
    fase = 2 * np.pi * np.cumsum(f) / base.TAXA
    s = sum(np.sin(fase * n) * sum(np.exp(-((n * (f0 + f1) / 2 - c) / 170.0) ** 2) for c in formas) for n in range(1, 14))
    return (s + sopro * ruido(seg, 800, 3000)) * np.sin(np.pi * np.clip(t / seg, 0, 1)) ** 0.5


def grito():
    """A mulher que corre para avisar: dois chamados altos."""
    return somar(1.0, (0, voz(0.36, 420, 560, (800, 1300))), (0.42, 1.1 * voz(0.5, 460, 660, (900, 1500))))


def grito_da_linha():
    """O Capataz: um berro curto que arranca o golpe de todos."""
    return somar(0.7, (0, voz(0.24, 170, 210, (500, 900), 0.3)), (0.28, 1.2 * voz(0.36, 190, 280, (600, 1000), 0.3)))


def ferro():
    """Ferro de arado pendurado, batido três vezes."""
    um = sum(a * tom(f, 0.9) * queda(0.9, m) for f, a, m in ((587, 1, 0.22), (1571, 0.7, 0.15), (2890, 0.45, 0.09), (4410, 0.25, 0.05)))
    return somar(1.9, (0, um), (0.33, 0.9 * um), (0.66, 1.1 * um))


def trincos():
    """Todas as portas da rua destravam: estalos secos e madeira que range."""
    estalo = tom(240, 0.1) * queda(0.1, 0.02) + 0.9 * ruido(0.1, 700, 4200) * queda(0.1, 0.008)
    ranger = ruido(0.5, 250, 800) * (0.5 + 0.5 * np.sin(2 * np.pi * 31 * tempo(0.5))) * np.sin(np.pi * tempo(0.5) / 0.5)
    return somar(0.95, *[(d, g * estalo) for d, g in ((0, 1), (0.07, 0.8), (0.17, 1), (0.22, 0.7), (0.34, 0.9))], (0.3, 0.6 * ranger))


def corno():
    """Corno de guerra ao longe, dois toques, e tambor de marcha por baixo: ninguém confunde com o sino da vila."""
    def toque(seg, f):
        t = tempo(seg)
        sobe = f * (0.94 + 0.06 * np.clip(t / 0.14, 0, 1)) * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t))
        fase = 2 * np.pi * np.cumsum(sobe) / base.TAXA
        corpo = sum(np.sin(fase * n) * a for n, a in ((1, 1.0), (2, 0.75), (3, 0.6), (4, 0.34), (5, 0.2), (6, 0.1)))
        return corpo * np.clip(t / 0.09, 0, 1) * np.clip((seg - t) / 0.22, 0, 1)
    couro = tom(84, 0.3) * queda(0.3, 0.07) + 0.4 * ruido(0.3, 90, 700) * queda(0.3, 0.03)
    return somar(3.4, (0, 0.5 * toque(0.7, 174.6)), (0.8, 0.62 * toque(1.7, 233.1)),
                 *[(d, 1.5 * couro) for d in (0.0, 0.8, 1.2, 1.6, 2.4, 2.8, 3.0)])


def cova():
    """Uma cova acende: sino de barro, curto e baixo."""
    return sino(494, 0.7, 0.16)


def sopro():
    """Vela apagada de um sopro."""
    t = tempo(0.45)
    return ruido(0.45, 700, 4200) * np.sin(np.pi * np.clip(t / 0.45, 0, 1)) ** 1.6 * queda(0.45, 0.14)


def pedra_arrasta():
    """Laje de pedra que raspa e assenta."""
    t = tempo(1.0)
    raspa = ruido(1.0, 70, 650) * (0.65 + 0.35 * np.sin(2 * np.pi * 17 * t)) * np.sin(np.pi * np.clip(t / 0.95, 0, 1)) ** 0.6
    return somar(1.25, (0, 0.8 * raspa), (0.85, tom(58, 0.4) * queda(0.4, 0.08) + 0.5 * ruido(0.4, 60, 500) * queda(0.4, 0.05)))


def pedrisco():
    """Pedra miúda que rola antes da grande."""
    return somar(0.7, *[(0.05 * i + 0.013 * (i % 4), (0.9 - 0.05 * i) * ruido(0.05, 900, 4800) * queda(0.05, 0.007)) for i in range(11)])


def pedra_cai():
    return tom(80 * np.exp(-tempo(0.8) * 5) + 34, 0.8) * queda(0.8, 0.13) + 0.8 * ruido(0.8, 60, 1500) * queda(0.8, 0.07)


def mo_passa():
    """A marca da mó passa no batente: um toque seco de madeira."""
    return tom(520, 0.12) * queda(0.12, 0.018) + 0.5 * ruido(0.12, 600, 2600) * queda(0.12, 0.008)


def achado():
    """O prêmio de um lugar: três sinos que sobem."""
    return somar(1.7, *[(0.14 * i, 0.6 * sino(f, 1.2, 0.34)) for i, f in enumerate((392, 523, 784))])


def arco():
    """A corda estica: madeira que range e sobe."""
    t = tempo(0.7)
    return (0.6 * ruido(0.7, 300, 1400) * (np.sin(2 * np.pi * (14 + 16 * t) * t) > 0.55) + 0.25 * tom(150 + 130 * t, 0.7)) * np.sin(np.pi * np.clip(t / 0.75, 0, 1)) ** 0.8


def flecha():
    """A corda estala e o ar abre."""
    t = tempo(0.45)
    return somar(0.5, (0, tom(190 * np.exp(-t * 7) + 80, 0.45) * queda(0.45, 0.05)), (0, 0.6 * ruido(0.05, 900, 5000) * queda(0.05, 0.008)),
                 (0.02, 0.55 * ruido(0.4, 1400, 5200) * queda(0.4, 0.09, 0.03)))


def pa():
    """Ferro largo que varre o ar e raspa a terra."""
    t = tempo(0.55)
    return 0.9 * ruido(0.55, 120, 900) * np.sin(np.pi * np.clip(t / 0.5, 0, 1)) ** 2 + 0.35 * ruido(0.55, 1200, 4200) * queda(0.55, 0.12, 0.12)


SONS = [campainha, espanto, erguer, colher, recusa, machado_preso, golpe_grave, lenha, queda_corpo, ossos, alerta, vitoria, derrota,
        estalo_ossos, ordem, cortejo, tenaz, pronta, sino_rebate, reza, nivel, peca, vestir, grito, grito_da_linha, ferro, trincos, corno,
        cova, sopro, pedra_arrasta, pedrisco, pedra_cai, mo_passa, achado, arco, flecha, pa]

if __name__ == "__main__":
    for f in SONS:
        base.gravar(AQUI / f"projeto/sons/{f.__name__}.wav", f())
    print(f"[sons] {len(SONS)} sons gravados")
