"""
Sons próprios de Vilar do Ermo, sintetizados por código.

Uso:
    python3 jogos/vilar-do-ermo/sons.py          # grava todos em projeto/sons/
    python3 jogos/vilar-do-ermo/sons.py musica   # só a música (precisa do ffmpeg)
    python3 jogos/vilar-do-ermo/sons.py cova pa  # só estes
"""

import importlib.util
import pathlib
import subprocess
import sys
import tempfile
import wave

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


def peca_magica():
    """Dois toques de vidro que sobem."""
    return somar(0.7, (0, 0.55 * sino(988, 0.5, 0.11)), (0.08, 0.6 * sino(1480, 0.6, 0.14)))


def peca_rara():
    """Três toques de sino, com corpo por baixo."""
    return somar(1.3, (0, 0.5 * tom(247, 0.9) * queda(0.9, 0.25, 0.01)), *[(0.09 * i, 0.55 * sino(f, 1.0, 0.24)) for i, f in enumerate((740, 988, 1480))])


def peca_lendaria():
    """Um sino grave só dela, uma quinta que abre e um brilho que fica."""
    brilho = [(0.35 + 0.11 * i, 0.16 * sino(f, 1.2, 0.3)) for i, f in enumerate((1175, 1480, 1760, 2350))]
    return somar(3.0, (0, 0.9 * tom(73, 0.6) * queda(0.6, 0.16, 0.004)), (0, 1.0 * sino(147, 3.0, 0.95)), (0.16, 0.6 * sino(220, 2.6, 0.8)), (0.3, 0.45 * sino(294, 2.4, 0.7)), *brilho)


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


def mato():
    """Mato alto que se abre: folhas que roçam em golfadas, e um galho que parte."""
    golfada = lambda s: ruido(s, 1800, 6500) * np.sin(np.pi * np.clip(tempo(s) / s, 0, 1)) ** 2
    return somar(1.0, (0, 0.6 * golfada(0.26)), (0.2, 0.9 * golfada(0.34)), (0.5, 0.7 * golfada(0.42)), (0.46, 0.8 * ruido(0.05, 500, 3000) * queda(0.05, 0.01)))


def gente():
    """Mais gente que chega a correr: passos pesados atropelados e três vozes por baixo."""
    pe = lambda v: v * (tom(72, 0.12) * queda(0.12, 0.03) + 0.4 * ruido(0.12, 200, 900) * queda(0.12, 0.02))
    pes = [(0.09 * i + 0.03 * (i % 3), pe(0.45 + 0.05 * i)) for i in range(9)]
    return somar(1.1, *pes, (0.22, 0.45 * voz(0.4, 150, 200, (500, 900), 0.3)), (0.34, 0.35 * voz(0.42, 210, 270, (600, 1100), 0.3)), (0.46, 0.4 * voz(0.45, 170, 230, (550, 1000), 0.3)))


def cura():
    """Dois sinos de vidro que sobem: alguém deles ficou de pé."""
    return somar(0.7, (0, 0.6 * sino(660, 0.5, 0.14)), (0.13, 0.7 * sino(990, 0.55, 0.16)))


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


def malho():
    """O malho do Rui na bigorna: uma pancada seca e o ferro a cantar."""
    canto = sum(a * tom(f, 0.8) * queda(0.8, m) for f, a, m in ((1047, 0.8, 0.13), (2637, 0.6, 0.1), (4186, 0.3, 0.05)))
    return somar(0.85, (0, tom(150, 0.12) * queda(0.12, 0.03)), (0, 0.7 * ruido(0.06, 1200, 6000) * queda(0.06, 0.008)), (0, canto))


def moedas():
    """Meia dúzia de moedas de uma mão para a outra."""
    return somar(0.5, *[(d, g * (tom(f, 0.16) + 0.5 * tom(f * 1.51, 0.16)) * queda(0.16, 0.03))
                       for d, f, g in ((0, 2350, 0.6), (0.045, 2790, 0.8), (0.1, 2480, 1.0), (0.14, 3130, 0.7), (0.21, 2640, 0.8), (0.29, 2950, 0.5))])


def trevas_acendem():
    """Sete pavios que pegam em fila, e um canto grave de monges por baixo."""
    t = tempo(1.6)
    canto = sum(a * (1 + 0.15 * np.sin(2 * np.pi * 4.7 * t + n)) * tom(f, 1.6) for n, (f, a) in enumerate(((98, 1.0), (147, 0.7), (196, 0.45), (294, 0.2))))
    pavios = [(0.05 * i, 0.55 * ruido(0.16, 900, 4200) * queda(0.16, 0.035, 0.01)) for i in range(7)]
    return somar(1.65, (0, 0.55 * canto * np.sin(np.pi * np.clip(t / 1.6, 0, 1)) ** 0.8), *pavios)


def vela():
    """Uma vela a menos: pancada surda de tampo de coro, e o sopro que a leva."""
    seg = 0.7
    return somar(0.75, (0, tom(105 * np.exp(-tempo(seg) * 7) + 48, seg) * queda(seg, 0.14)), (0, 0.8 * ruido(0.12, 120, 1100) * queda(0.12, 0.02)),
                 (0.03, 0.35 * ruido(0.3, 900, 3600) * queda(0.3, 0.08, 0.03)))


def estrondo():
    """O fim do ofício: todos os livros batem nos bancos ao mesmo tempo, o chão cede, e um sino grande fica."""
    seg = 2.6
    t = tempo(seg)
    acaso = np.random.default_rng(7)
    fundo = 1.5 * tom(95 * np.exp(-t * 4) + 31, seg) * queda(seg, 0.42)
    rasga = 1.3 * ruido(seg, 50, 1800) * queda(seg, 0.11) + 0.5 * ruido(seg, 50, 380) * queda(seg, 0.5, 0.02)
    bancos = [(float(d), float(g) * (tom(150 + 160 * float(h), 0.12) * queda(0.12, 0.025) + 0.9 * ruido(0.12, 300, 2600) * queda(0.12, 0.014)))
              for d, g, h in zip(np.sort(acaso.random(16)) ** 1.6 * 0.42, acaso.uniform(0.35, 0.8, 16), acaso.random(16))]
    return somar(2.7, (0, fundo), (0, rasga), (0.02, 0.5 * sino(98, 2.5, 0.9)), *bancos)


def trevas_prontas():
    """A Ultimate voltou: um sino de igreja, baixo, e o pavio que pega."""
    return somar(1.5, (0, 0.8 * sino(220, 1.45, 0.42)), (0, 0.4 * ruido(0.25, 900, 4000) * queda(0.25, 0.06, 0.02)))


def sopro_frio():
    """Vento gelado que sai da mão: sobe, corre e deixa vidro a tinir."""
    t = tempo(0.95)
    vento = ruido(0.95, 900, 7000) * np.sin(np.pi * np.clip(t / 0.95, 0, 1)) ** 1.3 * queda(0.95, 0.3, 0.06)
    tinir = [(0.12 + 0.06 * i, 0.16 * tom(2100 + 370 * ((i * 5) % 6), 0.25) * queda(0.25, 0.05)) for i in range(8)]
    return somar(1.0, (0, vento), (0, 0.4 * tom(210 - 90 * t, 0.95) * queda(0.95, 0.25, 0.08)), *tinir)


def gelo_fecha():
    """O gelo fecha-se: estalidos que correm e param."""
    return somar(0.4, *[(0.035 * i, (0.35 + 0.08 * i) * tom(1500 + 280 * i, 0.09) * queda(0.09, 0.014)) for i in range(7)], (0.2, 0.5 * ruido(0.12, 1500, 6000) * queda(0.12, 0.02)))


def gelo_parte():
    """O bloco parte: uma pancada seca e cacos de vidro."""
    cacos = [(0.03 + 0.033 * i, (0.7 - 0.04 * i) * tom(2300 + 430 * ((i * 7) % 8), 0.14) * queda(0.14, 0.022)) for i in range(13)]
    return somar(0.8, (0, 1.1 * ruido(0.2, 300, 5200) * queda(0.2, 0.03)), (0, 0.8 * tom(150, 0.2) * queda(0.2, 0.04)), *cacos)


def vela_crava():
    """Vela grossa espetada na terra, e o pavio que pega."""
    return somar(0.7, (0, tom(105, 0.2) * queda(0.2, 0.05) + 0.7 * ruido(0.2, 80, 700) * queda(0.2, 0.03)), (0.14, 0.6 * ruido(0.5, 400, 2600) * queda(0.5, 0.12, 0.08)))


def chama_voa():
    t = tempo(0.3)
    return ruido(0.3, 350, 2400) * np.sin(np.pi * np.clip(t / 0.3, 0, 1)) ** 1.2 * queda(0.3, 0.12)


def vela_acende():
    return somar(0.3, (0, 0.35 * ruido(0.1, 900, 3800) * queda(0.1, 0.02)), (0.01, 0.8 * tom(620, 0.28) * queda(0.28, 0.07) + 0.3 * tom(1240, 0.28) * queda(0.28, 0.04)))


def apagar():
    """Muitas chamas puxadas para dentro de uma vez: o ar foge ao contrário e bate."""
    t = tempo(0.55)
    puxa = ruido(0.55, 300, 3800) * np.clip(t / 0.5, 0, 1) ** 2.2 * (t < 0.5)
    return somar(1.0, (0, puxa), (0.48, 1.3 * tom(88, 0.4) * queda(0.4, 0.09)), (0.48, 0.8 * ruido(0.4, 100, 1400) * queda(0.4, 0.05)))


SONS = [sopro_frio, gelo_fecha, gelo_parte, vela_crava, chama_voa, vela_acende, apagar, trevas_acendem, vela, estrondo, trevas_prontas, malho, moedas, campainha, espanto, erguer, colher, recusa, machado_preso, golpe_grave, lenha, queda_corpo, ossos, alerta, vitoria, derrota,
        estalo_ossos, ordem, cortejo, tenaz, pronta, sino_rebate, reza, nivel, peca, peca_magica, peca_rara, peca_lendaria, vestir, grito, grito_da_linha, mato, gente, cura, ferro, trincos, corno,
        cova, sopro, pedra_arrasta, pedrisco, pedra_cai, mo_passa, achado, arco, flecha, pa]


# --- música ---
# Três laços em ré menor, a 90 por minuto. `luta` é uma camada: toca por cima de `calma`. `chefe` toca sozinha.
# Tudo é somado num anel (o que passa do fim volta ao começo, até o eco), por isso a emenda não existe. O ogg tem
# uma entrada de 1 s antes do laço, que é o fim do próprio laço: a volta é sempre o tamanho do arquivo menos o do laço
# (`Som.LACOS`). Sem isso o ogg erra diferente no fim e no começo, e a emenda estala.
# Sem sino agudo nem nada forte entre 800 e 4000 Hz: ali moram a campainha, os avisos e os golpes.

TM = 32000          # a música não tem nada acima de 10 kHz
COMPASSO = 8 / 3    # s
PASSO = COMPASSO / 8
RE = 38             # ré grave (73 Hz), em número de nota MIDI


def hz(nota):
    return 440.0 * 2 ** ((nota - 69) / 12)


class Anel:
    """Uma faixa que dá a volta. `sala` é quanto de cada som vai para o eco."""

    def __init__(self, compassos, semente):
        self.n = round(compassos * COMPASSO * TM)
        self.seco, self.eco = np.zeros((2, self.n)), np.zeros((2, self.n))
        self.acaso = np.random.default_rng(semente)

    def por(self, onde_s, x, vol=1.0, lado=0.0, sala=0.3):
        """`lado`: -1 esquerda, 1 direita."""
        i = (round(onde_s * TM) + np.arange(len(x))) % self.n
        for c, g in enumerate((np.cos((lado + 1) * np.pi / 4), np.sin((lado + 1) * np.pi / 4))):
            np.add.at(self.seco[c], i, x * vol * g * (1 - sala * 0.6))
            np.add.at(self.eco[c], i, x * vol * g * sala)

    def onda(self, voltas):
        """Vaivém de 0 a 1 que fecha certo no anel."""
        return 0.5 + 0.5 * np.sin(2 * np.pi * (voltas * np.arange(self.n) / self.n + self.acaso.random()))

    def chiado(self, grave, agudo):
        f = np.fft.rfftfreq(self.n, 1 / TM)
        r = np.fft.rfft(self.acaso.standard_normal(self.n)) * np.exp(-(np.log2(np.maximum(f, 1) / np.sqrt(grave * agudo)) / np.log2(agudo / grave) * 2) ** 2)
        x = np.fft.irfft(r, self.n)
        return x / x.std() * 0.2

    def fechar(self, eco_s, eco_vol, escuro):
        """Soma o eco de uma igreja de pedra, tira o que está abaixo de 35 Hz e arredonda os picos."""
        t = np.arange(int(eco_s * 1.6 * TM)) / TM
        f = np.fft.rfftfreq(self.n, 1 / TM)
        saida = np.zeros((2, self.n))
        for c in range(2):
            r = self.acaso.standard_normal(len(t)) * 10 ** (-3 * t / eco_s) * np.clip((t - 0.02) / 0.03, 0, 1)
            sala = np.fft.rfft(r / np.sqrt((r ** 2).sum()), self.n) / (1 + (f / escuro) ** 2) * f / (f + 140)
            x = np.fft.rfft(self.seco[c]) + eco_vol * np.fft.rfft(self.eco[c]) * sala
            saida[c] = np.fft.irfft(x * f ** 4 / (f ** 4 + 35.0 ** 4) / (1 + (f / 7000) ** 6), self.n)
        saida /= np.sqrt((saida ** 2).mean())
        return np.tanh(saida / 4.5) * 4.5


def som_cheio(anel, nota, seg, formas, vozes=4, larga=0.10, vibra=0.12, corte=2600.0):
    """Harmônicos somados, várias vozes um nada desafinadas. `formas`: [(centro Hz, largura Hz, força)] ou [] para corda."""
    t = np.arange(int(seg * TM)) / TM
    soma = np.zeros(len(t))
    for _ in range(vozes):
        a = anel.acaso
        desvio = a.uniform(-larga, larga) + vibra * np.sin(2 * np.pi * a.uniform(4.4, 5.6) * t + a.uniform(0, 6)) * np.clip(t / 1.5, 0, 1) \
            + 0.05 * np.sin(2 * np.pi * a.uniform(0.2, 0.6) * t + a.uniform(0, 6))
        f = hz(nota + desvio)
        z = np.exp(1j * (2 * np.pi * np.cumsum(f) / TM + a.uniform(0, 6)))
        w = z.copy()
        for k in range(1, int(corte * 1.6 / hz(nota)) + 1):
            fk = k * hz(nota)
            g = 1 / k / (1 + (fk / corte) ** 4)
            if formas:
                g *= 0.06 + sum(v * np.exp(-((fk - c) / la) ** 2) for c, la, v in formas)
            else:
                g *= 1 + 0.8 * np.exp(-((fk - 280) / 90) ** 2) + 0.6 * np.exp(-((fk - 480) / 120) ** 2)
            soma += g * w.imag
            w *= z
    return soma / vozes


def sobe_desce(seg, sobe, desce):
    t = np.arange(int(seg * TM)) / TM
    return np.sin(np.pi / 2 * np.clip(t / sobe, 0, 1)) ** 2 * np.sin(np.pi / 2 * np.clip((seg - t) / desce, 0, 1)) ** 2


U = [(330, 130, 1.0), (680, 150, 0.35)]
O = [(430, 160, 1.0), (800, 180, 0.5), (2500, 350, 0.08)]


def corda(anel, onde, nota, seg, vol, lado=0.0, sobe=3.0, desce=4.0, corte=900.0, sala=0.5):
    anel.por(onde, som_cheio(anel, nota, seg, [], corte=corte) * sobe_desce(seg, sobe, desce), vol, lado, sala)


def coro(anel, onde, nota, seg, vol, lado=0.0, boca=U, sobe=2.5, desce=3.5):
    anel.por(onde, som_cheio(anel, nota, seg, boca, 5, 0.16, 0.18) * sobe_desce(seg, sobe, desce), vol, lado, 0.8)


def arcada(anel, nota, seg, corte=1100.0):
    """Corda grave curta e seca."""
    t = np.arange(int(seg * TM)) / TM
    x = som_cheio(anel, nota, seg, [], 3, 0.06, 0.0, corte)
    return x * np.clip(t / 0.012, 0, 1) * np.exp(-t * 5.5) * np.clip((seg - t) / 0.03, 0, 1)


def faixa_de_chiado(anel, seg, grave, agudo):
    n = int(seg * TM)
    f = np.fft.rfftfreq(n, 1 / TM)
    x = np.fft.irfft(np.fft.rfft(anel.acaso.standard_normal(n)) / (1 + (grave / np.maximum(f, 1)) ** 4) / (1 + (f / agudo) ** 4), n)
    return x / np.abs(x).max()


def bombo(anel, forca=1.0):
    """O bombo da romaria: pele larga, grave, com madeira bastante para se ouvir no alto-falante do celular."""
    t = np.arange(int(1.1 * TM)) / TM
    pele = np.sin(2 * np.pi * np.cumsum(47 + 58 * np.exp(-t * 26)) / TM) * np.exp(-t * 5.5)
    meio = np.sin(2 * np.pi * np.cumsum(150 + 70 * np.exp(-t * 30)) / TM) * np.exp(-t * 17)
    x = pele + 0.45 * meio + 0.30 * forca * faixa_de_chiado(anel, 1.1, 180, 900) * np.exp(-t * 45)
    return x * np.clip(t / 0.002, 0, 1) * forca * np.clip((1.1 - t) / 0.1, 0, 1)


def adufe(anel, forca=1.0, aberto=True):
    """O pandeiro quadrado da Beira: aberto soa, fechado estala."""
    t = np.arange(int(0.45 * TM)) / TM
    f0 = anel.acaso.uniform(176, 186) * (1.0 if aberto else 1.35)
    x = (np.sin(2 * np.pi * f0 * t) + 0.5 * np.sin(2 * np.pi * f0 * 1.59 * t)) * np.exp(-t * (15 if aberto else 38)) \
        + 0.5 * faixa_de_chiado(anel, 0.45, 250, 2800) * np.exp(-t * 55)
    return x * np.clip(t / 0.0015, 0, 1) * forca * np.clip((0.45 - t) / 0.05, 0, 1)


def sino_longe(anel, nota):
    """Sino de finados, grave e abafado: nada a ver com o rebate da vila nem com a campainha dele."""
    t = np.arange(int(7 * TM)) / TM
    return sum(g * np.sin(2 * np.pi * hz(nota) * r * t) * np.exp(-t * q) for r, g, q in ((0.5, 0.6, 0.5), (1, 1, 0.7), (1.19, 0.55, 0.9), (1.5, 0.25, 1.2), (2.0, 0.4, 1.4), (2.6, 0.12, 2.5))) \
        * np.clip(t / 0.006, 0, 1) * np.clip((7 - t) / 0.5, 0, 1)


def ronca(anel, notas, vol):
    """O bordão da gaita de foles, sem parar; cada nota incha no seu tempo."""
    for j, (nota, v) in enumerate(notas):
        for lado, solta in ((-0.5, -0.035), (0.5, 0.04)):
            voltas = round(hz(nota + solta) * anel.n / TM)  # número inteiro de voltas: fecha no anel
            z = np.exp(2j * np.pi * voltas * np.arange(anel.n) / anel.n)
            w, x = z.copy(), np.zeros(anel.n)
            for k in range(1, int(1100 / hz(nota)) + 1):
                x += w.imag / k ** 1.15 / (1 + (k * hz(nota) / 520) ** 3)
                w *= z
            anel.por(0, x * (0.45 + 0.55 * anel.onda(5 + 2 * j) * anel.onda(3 + j)), vol * v, lado, 0.25)


def musica_calma():
    """O vale: bordão, vento e acordes que levam 16 s cada um. 192 s até repetir."""
    a = Anel(72, 11)
    ronca(a, ((RE, 1.0), (RE + 7, 0.45), (RE + 12, 0.4)), 0.30)
    for lado in (-0.8, 0.8):
        a.por(0, a.chiado(260, 1300) * (0.15 + 0.85 * a.onda(7) * a.onda(11)), 0.55, lado, 0.4)
    # cada linha: compasso, notas acima do ré grave, coro acima do ré grave
    for comp, notas, vozes in ((3, (12, 19), ()), (9, (7, 12, 15), ()), (15, (8, 12, 15), (20,)), (21, (5, 8, 12), (17,)),
                               (33, (7, 14, 15), ()), (39, (13, 17), (20,)), (45, (7, 12, 15), (19, 24)),
                               (57, (-4, 8, 12), ()), (62, (-7, 5, 10), (17,)), (67, (-5, 7, 14), ())):
        for i, n in enumerate(notas):
            corda(a, (comp + 0.35 * i) * COMPASSO, RE + n, 20.0 + 1.5 * i, 0.34, (-0.6, 0.1, 0.6)[i], 5.0, 7.0, 650.0 + 90 * i)
        for i, n in enumerate(vozes):
            coro(a, (comp + 1.5) * COMPASSO, RE + n, 14.0, 0.55, (0.35, -0.4)[i], U, 5.0, 6.0)
    # uma rabeca que quase diz qualquer coisa: três vezes em três minutos, nunca igual
    for comp, gesto in ((13, ((19, 3.4), (20, 2.6), (19, 5.0))), (40, ((25, 3.0), (24, 6.0))), (63, ((24, 2.4), (22, 2.6), (20, 5.5)))):
        onde = comp * COMPASSO
        for n, seg in gesto:
            corda(a, onde, RE + n, seg + 1.2, 0.20, 0.25, 0.9, 1.6, 1300.0, 0.8)
            onde += seg
    for comp, v in ((0, 0.5), (28, 0.6), (30, 0.4), (52, 0.55)):
        a.por(comp * COMPASSO, sino_longe(a, RE + 12), 0.45 * v, -0.3, 0.95)
    for comp in (27, 29, 31, 51, 53, 55):  # nos descansos, um pulso que se sente mais do que se ouve
        a.por(comp * COMPASSO, bombo(a, 0.5), 0.5, 0, 0.8)
    return a.fechar(4.5, 1.5, 1500)


def _tocar_tambores(a, comp, golpes, peles, solto=0.006):
    """`golpes` e `peles`: um caráter por meio tempo (golpes) e por quarto de tempo (peles). X forte, x médio, o fraco."""
    forca = {"X": 1.0, "x": 0.7, "o": 0.4}
    for i, g in enumerate(golpes):
        if g in forca:
            a.por(comp * COMPASSO + i * PASSO + a.acaso.uniform(0, solto), bombo(a, forca[g]), 1.5, a.acaso.uniform(-0.12, 0.12), 0.35)
    for i, g in enumerate(peles):
        if g in forca:
            a.por(comp * COMPASSO + i * PASSO / 2 + a.acaso.uniform(0, solto), adufe(a, forca[g] * a.acaso.uniform(0.85, 1.1), g != "o"), 0.8, 0.35 if i % 4 else -0.25, 0.3)


def musica_luta():
    """Camada por cima da calma: bombo em 3+3+2, adufe e uma corda grave que não larga o ré. Três partes de 8 compassos."""
    a = Anel(24, 23)
    bombos = ("X..x..x.", "X..x..xo")
    peles = ("..o.x.o...o.x.o.", "..o.x.oo..o.x.x.", "x.o.x.o.x.o.x.oo")
    for comp in range(24):
        parte, i = divmod(comp, 8)
        if i == 7:
            _tocar_tambores(a, comp, "X..x.xxX", "..o.x.o.xoxoxxXX")
        elif parte == 2 and i < 4:  # respiro: só bombo e corda presa
            _tocar_tambores(a, comp, "X.....o." if i % 2 == 0 else "X..o....", "")
        else:
            _tocar_tambores(a, comp, bombos[i % 2], peles[(i + parte) % 3])
        notas = {0: (0, 0, None, 0, 0, None, 0, 1 if i % 2 else None), 1: (0, None, 0, 3, None, 1, 0, None), 2: (0, 0, None, 0, 0, None, 1, 0)}[parte]
        if not (parte == 2 and i < 4):
            for j, n in enumerate(notas):
                if n is not None:
                    acento = 1.0 if j in (0, 3, 6) else 0.65
                    a.por(comp * COMPASSO + j * PASSO, arcada(a, RE + n, 0.36), 0.95 * acento, -0.25, 0.25)
                    a.por(comp * COMPASSO + j * PASSO, arcada(a, RE + 12 + n, 0.32, 1500.0), 0.5 * acento, 0.3, 0.3)
    for comp, notas in ((2, (12, 13)), (6, (12, 15)), (10, (12, 13, 19)), (14, (12, 20)), (16, (0, 7, 12)), (18, (1, 8, 13)), (22, (12, 13, 19))):
        for i, n in enumerate(notas):  # incha e corta: a gente a juntar-se
            corda(a, comp * COMPASSO, RE + n, 2 * COMPASSO, 0.34, (-0.5, 0.5, 0.0)[i], 4.2, 0.9, 1400.0, 0.4)
    return a.fechar(1.8, 0.8, 2200)


def musica_chefe():
    """Quem manda ali: coro, sino de finados, dois bombos. Toca sozinha."""
    a = Anel(24, 37)
    acordes = ((0, (12, 19, 24)), (0, (12, 20, 24)), (1, (13, 20, 25)), (0, (12, 19, 27)), (-4, (12, 20, 24)), (-7, (10, 17, 22)), (-5, (14, 19, 26)), (-5, (13, 19, 22)),
               (0, (15, 19, 24)), (1, (13, 17, 25)), (-7, (10, 17, 26)), (-5, (14, 19, 25)))
    ronca(a, ((RE, 0.7), (RE + 12, 0.4)), 0.16)
    for k, (baixo, vozes) in enumerate(acordes):
        onde = 2 * k * COMPASSO
        for i, n in enumerate(vozes):
            coro(a, onde - 0.25, RE + n, 2 * COMPASSO + 1.1, 1.0, (-0.5, 0.0, 0.5)[i], O, 0.7, 1.2)
        corda(a, onde - 0.1, RE + baixo, 2 * COMPASSO + 0.7, 0.55, 0.0, 0.4, 0.9, 1100.0, 0.3)
        corda(a, onde - 0.1, RE + 12 + baixo, 2 * COMPASSO + 0.7, 0.35, 0.4, 0.5, 0.9, 1300.0, 0.3)
        for c in range(2):
            comp = 2 * k + c
            if comp % 8 == 7:
                _tocar_tambores(a, comp, "X.xX.xXX", "x.oox.oox.xxXXXX")
            else:
                _tocar_tambores(a, comp, ("X..X..X.", "X.oX..Xx")[c], ("x.oox.oox.oox.o.", "x.oox.oox.oox.xx")[c])
            for j in range(8):
                acento = 1.0 if j in (0, 3, 6) else 0.6
                a.por(comp * COMPASSO + j * PASSO, arcada(a, RE + baixo + (1 if j == 7 and c else 0), 0.32), 0.9 * acento, -0.3, 0.2)
                a.por(comp * COMPASSO + j * PASSO, arcada(a, RE + 12 + baixo, 0.3, 1600.0), 0.5 * acento, 0.35, 0.25)
        if k % 2 == 0:
            a.por(onde, sino_longe(a, RE + 12), 0.75, 0.15, 0.7)
    return a.fechar(2.6, 1.0, 2200)


# A força (LUFS) e a qualidade do ogg de cada uma. O volume no jogo está em `interface/musica_do_jogo.gd`.
MUSICAS = {musica_calma: (-23.0, 1), musica_luta: (-20.0, 3), musica_chefe: (-19.0, 3)}


def forca(caminho):
    """LUFS do arquivo inteiro, medido pelo ffmpeg."""
    saida = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", caminho, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    return float(saida.rsplit("I:", 1)[1].split("LUFS")[0])


def gravar_musica(caminho, sinal, alvo, qualidade):
    ffmpeg = ["ffmpeg", "-y", "-loglevel", "error", "-i"]
    with tempfile.TemporaryDirectory() as pasta:
        cru, inteiro = pathlib.Path(pasta) / "cru.wav", pathlib.Path(pasta) / "inteiro.ogg"

        def por_no_disco(x):
            with wave.open(str(cru), "wb") as w:
                w.setparams((2, 2, TM, 0, "NONE", ""))
                w.writeframes((x.T * 32767).round().astype("<i2").tobytes())

        sinal = sinal / np.abs(sinal).max() * 0.8
        por_no_disco(sinal)
        sinal = sinal * 10 ** ((alvo - forca(cru)) / 20)
        assert np.abs(sinal).max() < 0.85, f"{caminho.name}: pico {np.abs(sinal).max():.2f}, baixe o alvo"
        por_no_disco(np.concatenate([sinal[:, -TM:], sinal, sinal[:, :TM]], 1))
        subprocess.run([*ffmpeg, cru, "-c:a", "libvorbis", "-q:a", str(qualidade), "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", inteiro], check=True)
        # corta entre dois pacotes, sem comprimir de novo: o último pedaço fica igual ao que há antes do laço
        subprocess.run([*ffmpeg, inteiro, "-c", "copy", "-t", str(sinal.shape[1] / TM + 1.3), "-fflags", "+bitexact", caminho], check=True)


if __name__ == "__main__":
    pedidos = sys.argv[1:]
    for f in SONS:
        if not pedidos or f.__name__ in pedidos:
            base.gravar(AQUI / f"projeto/sons/{f.__name__}.wav", f())
            print(f"[sons] {f.__name__}.wav")
    for f, (alvo, qualidade) in MUSICAS.items():
        if not pedidos or "musica" in pedidos or f.__name__ in pedidos:
            arq = AQUI / f"projeto/sons/{f.__name__}.ogg"
            gravar_musica(arq, f(), alvo, qualidade)
            print(f"[sons] {arq.name}: {arq.stat().st_size / 1e6:.2f} MB")
