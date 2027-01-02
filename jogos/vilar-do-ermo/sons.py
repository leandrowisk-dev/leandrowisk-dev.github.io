"""
Sons próprios de Vilar do Ermo, sintetizados por código.

Uso:
    python3 jogos/vilar-do-ermo/sons.py          # grava todos em projeto/sons/
    python3 jogos/vilar-do-ermo/sons.py musica   # só a música (precisa do ffmpeg)
    python3 jogos/vilar-do-ermo/sons.py cova pa  # só estes
"""

import importlib.util
import pathlib
import struct
import subprocess
import sys
import tempfile
import wave
import zlib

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


def cortejo():
    """Muitos se erguem: três sinos graves e a terra toda."""
    terra = ruido(1.4, 50, 450) * queda(1.4, 0.35, 0.08)
    return somar(2.2, (0, 0.8 * terra), (0, sino(196, 2.0, 0.6)), (0.12, 0.7 * sino(233, 1.8, 0.5)), (0.24, 0.6 * sino(294, 1.7, 0.5)))


def tenaz():
    """A tenaz fecha: ferro com ferro."""
    return somar(0.4, *[(d, g * sum(a * tom(f, 0.35) * queda(0.35, m) for f, a, m in ((1480, 1, 0.05), (2310, 0.6, 0.035), (3870, 0.4, 0.02))))
                        for d, g in ((0, 0.6), (0.045, 1.0))])


def sino_rebate():
    """O sino da vila, depressa e desafinado."""
    return somar(2.2, *[(0.32 * i, (1 - 0.08 * i) * sino(392 if i % 2 else 370, 0.9, 0.3)) for i in range(5)])


def reza():
    """Voz baixa que chama por um nome."""
    t = tempo(1.4)
    voz = sum(tom(f + 4 * np.sin(2 * np.pi * 5 * t), 1.4) / n for n, f in ((1, 233), (2, 466), (3.5, 700)))
    return 0.6 * voz * np.sin(np.pi * t / 1.4) ** 1.2 + 0.15 * ruido(1.4, 600, 2500) * np.sin(np.pi * t / 1.4) ** 2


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
    fundo = 1.1 * pele(seg, 190, 42, 9, 0.3, 4.0)  # saturado: sem isto só o ouvia quem tem fones
    rasga = 1.9 * ruido(seg, 120, 1800) * queda(seg, 0.09, 0.001) + 0.5 * ruido(seg, 50, 380) * queda(seg, 0.5, 0.02)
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


# --- os sons de todos: ferro, madeira, couro, cera e fogo ---
# Nada aqui usa `sino`, que é da campainha e das covas do Necromante e dos sinos da vila (`sino_rebate`, `vitoria`).
# O alto-falante do celular quase não toca abaixo de 150 Hz: `pele` satura o grave, e os harmónicos dele ouvem-se lá.

def pele(seg, de, ate, cai, meia, satura=3.0):
    """Pancada grave: a altura cai de `de` a `ate` Hz, e quanto mais satura mais se ouve num alto-falante pequeno."""
    t = tempo(seg)
    return np.tanh(satura * tom(ate + (de - ate) * np.exp(-t * cai), seg)) / np.tanh(satura) * queda(seg, meia, 0.0015) * np.clip((seg - t) / (seg * 0.3), 0, 1)


def barra(f, seg, meia):
    """Barra de ferro solta: os modos de uma barra, que não são os de um sino."""
    return sum(g * tom(f * r, seg) * queda(seg, meia / (1 + 0.6 * i), 0.001) for i, (r, g) in enumerate(((1, 1), (2.76, 0.5), (5.4, 0.22))) if f * r < 9000) \
        * np.clip((seg - tempo(seg)) / (seg * 0.3), 0, 1)


def tabua(f, seg=0.12, meia=0.014):
    return tom(f, seg) * queda(seg, meia, 0.001) + 0.45 * tom(f * 2.57, seg) * queda(seg, meia * 0.6, 0.001) + 0.35 * ruido(seg, 300, 2400) * queda(seg, 0.006, 0.0008)


def couro(seg, meia):
    return ruido(seg, 140, 1100) * queda(seg, meia, 0.004)


def fogo(seg, sobe=0.25):
    """Labareda que pega, com três a oito estalidos."""
    t = tempo(seg)
    x = ruido(seg, 180, 1500) * np.minimum(t / (seg * sobe), 1) ** 1.5 * np.clip((seg - t) / (seg * (1 - sobe)), 0, 1) ** 1.8
    n = 3 + int(seg * 4)
    return somar(seg, (0, x), *[(float(d) * seg * 0.75, 0.4 * ruido(0.03, 900, 4200) * queda(0.03, 0.004, 0.0008)) for d in base.acaso.random(n)])


def _golpe(k):
    """Um golpe que pega: pancada curta e grave por baixo, couro e carne no meio, e um nada de ferro. Curto, para caber muitos."""
    seg = 0.27
    return 0.9 * pele(seg, 250 + 25 * k, 58 - 4 * k, 30, 0.038 + 0.004 * k, 4.0) + 1.5 * ruido(seg, 170, 950 + 120 * k) * queda(seg, 0.024 + 0.003 * k, 0.001) \
        + 0.6 * ruido(seg, 1300, 3600) * queda(seg, 0.005, 0.0006) + 0.2 * barra(540 + 70 * k, seg, 0.02)


def golpe_1():
    return _golpe(0)


def golpe_2():
    return _golpe(1)


def golpe_3():
    return _golpe(2)


def golpe_ar():
    """A arma corta o ar, com peso: o vento grave vem um nada antes do agudo."""
    t = tempo(0.3)
    return ruido(0.3, 350, 2100) * np.exp(-((t - 0.1) / 0.045) ** 2) + 0.7 * ruido(0.3, 90, 380) * np.exp(-((t - 0.08) / 0.055) ** 2)


def golpe_grave():
    """Pancada cheia em ferro."""
    return pele(0.45, 190, 44, 22, 0.075, 3.5) + 1.2 * ruido(0.45, 200, 2000) * queda(0.45, 0.032, 0.001) + 0.4 * barra(390, 0.45, 0.055)


def dano():
    """Apanhou ele: baque no peito e o ferro da roupa a bater. Mais escuro e mais comprido que o golpe que dá."""
    return somar(0.42, (0, 1.1 * pele(0.36, 165, 62, 16, 0.07, 5.0)), (0, 1.6 * ruido(0.3, 150, 620) * queda(0.3, 0.045, 0.001)),
                 (0.035, 0.6 * barra(830, 0.3, 0.035)), (0.075, 0.45 * barra(1010, 0.3, 0.03)))


def critico():
    """O golpe que entra fundo: ferro que racha, seco, e um grave por baixo que cai mais."""
    seg = 0.5
    return somar(seg, (0, 1.1 * pele(seg, 300, 40, 26, 0.085, 4.0)), (0, 1.1 * ruido(0.12, 700, 4200) * queda(0.12, 0.012, 0.0006)),
                 (0.004, 0.75 * barra(465, 0.45, 0.06)), (0.0, 0.9 * ruido(0.3, 250, 1300) * queda(0.3, 0.035, 0.002)))


def toque():
    """Nó do dedo em carvalho."""
    return tabua(430, 0.08, 0.011)


def pronta():
    """Uma brasa que pega num fio de ferro: a habilidade voltou, o ponto ficou, a brasa é sua."""
    return somar(0.32, (0, 0.8 * barra(494, 0.3, 0.045)), (0.05, 0.7 * barra(740, 0.26, 0.045)), (0.02, 0.35 * fogo(0.26)))


def aviso():
    """Um papel que se abre e o sinete na cera."""
    return somar(0.5, (0, 0.55 * ruido(0.2, 1100, 4200) * np.sin(np.pi * tempo(0.2) / 0.2) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tempo(0.2)))),
                 (0.2, pele(0.25, 180, 95, 30, 0.03, 2.5)), (0.2, 0.5 * couro(0.25, 0.02)))


def bau():
    """Ferrolho, dobradiça que range, e a tampa que bate atrás."""
    t = tempo(0.5)
    range_ = (0.7 * ruido(0.5, 260, 900) + 0.5 * tom(175 + 60 * t, 0.5)) * (np.sin(2 * np.pi * (19 + 16 * t) * t) > 0.2) * np.sin(np.pi * t / 0.5) ** 0.8
    range_ = np.convolve(range_, np.ones(24) / 24, "same")
    return somar(1.25, (0, 0.8 * barra(620, 0.2, 0.02)), (0, 0.6 * tabua(300)), (0.09, 0.9 * barra(480, 0.25, 0.03)), (0.2, 0.55 * range_),
                 (0.72, 1.2 * pele(0.4, 170, 70, 20, 0.06, 3.0)), (0.72, 0.9 * tabua(210, 0.2, 0.03)), (0.75, 0.3 * barra(710, 0.4, 0.05)))


def build():
    """Troca-se tudo de uma vez: correias, duas fivelas, e a arma que assenta na mão."""
    return somar(0.75, (0, 0.8 * couro(0.18, 0.05)), (0.12, 0.45 * barra(1180, 0.16, 0.018)), (0.2, 0.7 * couro(0.16, 0.04)), (0.3, 0.5 * barra(1320, 0.16, 0.018)),
                 (0.42, pele(0.3, 190, 85, 26, 0.05, 3.0)), (0.42, 0.55 * barra(520, 0.33, 0.06)))


def beber():
    """Rolha e três goles."""
    gole = lambda f: tom(f * (1 + 0.9 * (tempo(0.11) / 0.11) ** 2), 0.11) * np.sin(np.pi * tempo(0.11) / 0.11) ** 1.3
    return somar(0.62, (0, 0.8 * tom(520 * np.exp(-tempo(0.05) * 16), 0.05) * queda(0.05, 0.01)), (0, 0.4 * ruido(0.05, 500, 2600) * queda(0.05, 0.006)),
                 (0.13, gole(190)), (0.28, 0.9 * gole(215)), (0.43, 0.75 * gole(180)))


def acende():
    """Um pavio grosso que pega."""
    return somar(0.6, (0, 0.6 * ruido(0.05, 1200, 4200) * queda(0.05, 0.008)), (0.03, fogo(0.55, 0.2)), (0.03, 0.5 * pele(0.3, 150, 90, 18, 0.05, 2.0)))


def tambor(forca=1.0):
    """Tambor de guerra: pele larga e a madeira do aro."""
    return forca * (1.1 * pele(0.6, 170, 66, 14, 0.09, 4.0) + 1.0 * ruido(0.6, 150, 900) * queda(0.6, 0.035, 0.001) + 0.25 * tabua(330, 0.6, 0.02))


def evento():
    """Batem três vezes num portão: alguma coisa vem aí, para lá da vila."""
    porta = 1.0 * tambor() + 0.7 * ruido(0.6, 70, 420) * queda(0.6, 0.07, 0.003)
    corrente = [(0.06 + 0.035 * i, (0.22 - 0.02 * i) * barra(900 + 170 * ((i * 3) % 5), 0.12, 0.014)) for i in range(8)]
    return somar(2.0, (0, 0.85 * porta), (0.42, 0.9 * porta), (0.98, 1.15 * porta), *[(0.98 + d, x) for d, x in corrente])


def chefe():
    """Quem manda entrou na luta: rufo que cresce, a pancada, e a grade de ferro que cai."""
    rufo = [(0.085 * i, tambor(0.25 + 0.075 * i)) for i in range(8)]
    grade = barra(98, 1.6, 0.3) + 0.6 * barra(139, 1.6, 0.22) + 0.35 * barra(233, 1.6, 0.12)
    return somar(2.5, *rufo, (0.76, 1.5 * tambor()), (0.76, 0.75 * grade), (0.76, 0.5 * ruido(0.5, 250, 3000) * queda(0.5, 0.04, 0.001)), (1.42, 1.1 * tambor()))


def tomado():
    """Um pedaço da vila caiu: dois tambores e a tranca que vai ao chão."""
    return somar(1.7, (0, tambor()), (0.28, 1.2 * tambor()), (0.5, 0.8 * tabua(190, 0.3, 0.04)), (0.62, 0.6 * tabua(240, 0.3, 0.03)), (0.7, 0.35 * barra(330, 0.9, 0.12)), (0.3, 0.35 * fogo(1.2)))


def nivel():
    """Tambor, fogo que sobe, e o ferro quente em três degraus: ré, lá, ré."""
    return somar(1.7, (0, 1.1 * tambor()), (0, 0.6 * fogo(1.3, 0.4)), *[(0.12 + 0.13 * i, (0.45 + 0.1 * i) * barra(f, 1.2, 0.17)) for i, f in enumerate((294, 440, 587))])


def tormento():
    """A barra de ferro cai e a fornalha abre-se atrás dela."""
    seg = 2.0
    bafo = np.tanh(2.5 * (tom(73, seg) + 0.6 * tom(110, seg) + 0.35 * tom(78, seg))) * np.sin(np.pi * tempo(seg) / seg) ** 1.2
    return somar(2.1, (0, 1.2 * tambor()), (0, 0.8 * barra(147, 1.4, 0.2)), (0.02, 0.4 * barra(208, 1.2, 0.15)), (0.08, 0.32 * bafo), (0.1, 0.9 * fogo(1.9, 0.35)))


def achado():
    """A fechadura roda duas voltas, cede, e o que há lá dentro brilha pouco."""
    volta = 0.6 * barra(690, 0.12, 0.012) + 0.7 * tabua(360, 0.12)
    return somar(1.4, (0, volta), (0.13, volta), (0.29, 0.9 * pele(0.3, 170, 80, 24, 0.045, 3.0)), *[(0.32 + 0.09 * i, 0.42 * barra(f, 0.95, 0.17)) for i, f in enumerate((294, 440, 523))])


def peca():
    """Coisa miúda que cai: couro e uma fivela."""
    return somar(0.28, (0, 0.8 * couro(0.12, 0.02)), (0, 0.6 * tabua(390, 0.1)), (0.07, 0.35 * barra(980, 0.18, 0.02)))


def peca_magica():
    """Dois toques de ferro que sobem."""
    return somar(0.7, (0, 0.5 * tabua(300)), (0.02, 0.6 * barra(587, 0.5, 0.08)), (0.12, 0.7 * barra(880, 0.55, 0.1)))


def peca_rara():
    """Três toques de ferro, com um tambor por baixo."""
    return somar(1.2, (0, 0.7 * tambor()), *[(0.02 + 0.1 * i, (0.5 + 0.08 * i) * barra(f, 1.0, 0.16)) for i, f in enumerate((440, 587, 880))])


def peca_lendaria():
    """O tambor grande, a barra mais grossa do ferreiro, uma quinta que abre, e fogo que fica."""
    return somar(2.7, (0, 1.4 * tambor()), (0, 0.9 * barra(147, 2.6, 0.55)), (0.16, 0.6 * barra(220, 2.4, 0.5)), (0.3, 0.5 * barra(294, 2.3, 0.45)),
                 (0.44, 0.4 * barra(440, 2.1, 0.35)), (0.58, 0.32 * barra(587, 2.0, 0.3)), (0.1, 0.5 * fogo(2.2, 0.3)))


def cura():
    """A Rezadeira pôs os seus de pé: duas notas de boca fechada."""
    mm = lambda f, s: sum(tom(f * n * (1 + 0.004 * np.sin(2 * np.pi * 5 * tempo(s))), s) / n ** 1.6 for n in (1, 2, 3)) * np.sin(np.pi * tempo(s) / s) ** 0.8
    return somar(0.75, (0, 0.8 * mm(330, 0.36)), (0.27, mm(440, 0.46)))


def estouro():
    """O chão rebenta: fundo, terra e brasas."""
    seg = 1.3
    return somar(seg, (0, 1.4 * pele(seg, 170, 36, 9, 0.2, 3.0)), (0, 1.1 * ruido(seg, 90, 1700) * queda(seg, 0.075, 0.001)), (0.03, 0.7 * fogo(1.2, 0.08)))


def vitoria():
    """A vila é sua: tambores, e o sino dela a tocar devagar."""
    fica = np.clip((3.4 - np.arange(len(tempo(3.4)) + 1) / base.TAXA) / 0.8, 0, 1)
    return fica * somar(3.4, (0, tambor()), (0.33, 0.8 * tambor()), (0.5, 0.9 * tambor()), (0.67, 1.4 * tambor()), (0.67, 0.9 * sino(294, 2.6, 0.6)), (1.34, 0.75 * sino(392, 2.0, 0.5)), (2.0, 0.9 * tambor()),
                 (2.0, 0.85 * sino(440, 1.4, 0.45)))


def derrota():
    """O tambor perde o passo, a arma cai no chão, o fogo apaga-se."""
    apaga = ruido(1.0, 300, 2200) * queda(1.0, 0.22, 0.02)
    return somar(2.7, (0, 1.3 * tambor()), (0.55, 1.0 * tambor()), (1.25, 0.7 * tambor()), (0.3, 0.5 * barra(311, 0.7, 0.1)), (0.42, 0.35 * barra(330, 0.6, 0.08)), (0.5, 0.25 * barra(294, 0.6, 0.08)),
                 (1.5, 0.45 * apaga), (0, 0.3 * tom(73 - 8 * tempo(2.5) / 2.5, 2.5) * np.sin(np.pi * tempo(2.5) / 2.5)))


def batida():
    """Só para `projeto/testes/classe_de_prova`: o tambor de uma classe que não existe."""
    return tambor()


# --- Cisterna de Pedralva: água em pedra, ferro molhado, e o eco da abóbada já gravado em cada som (na web não há eco ao vivo) ---

def borbulhas(seg, quantas, de, ate, forca=1.0):
    """Ar que sobe na água: cada bolha é um assobio curto que sobe. `de` e `ate`: a altura delas no começo e no fim."""
    s = np.zeros(len(tempo(seg)) + 1)
    for onde in np.sort(base.acaso.random(quantas)):
        f = (de + (ate - de) * onde) * 2 ** base.acaso.uniform(-0.7, 0.7)
        b = base.acaso.uniform(0.3, 1.0) * tom(f * (1 + 2.5 * tempo(0.12)), 0.12) * queda(0.12, 7.0 / f, 0.002)
        i = int(onde * (len(s) - len(b)))
        s[i:i + len(b)] += b
    return forca * s / np.abs(s).max()


def na_abobada(x, a_mais=0.5, vol=0.35):
    """O eco curto de uma cisterna, escuro, somado ao som."""
    t = tempo(a_mais)
    r = base.ruido(a_mais, 150, 1500) * 10 ** (-2.6 * t / a_mais) * np.minimum(t / 0.015, 1)
    n = len(x) + len(r)
    cauda = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(r / np.sqrt((r ** 2).sum()), n), n)
    return np.concatenate([x, np.zeros(len(r))]) + vol * cauda


def agua_sobe():
    """O tanque a encher: começa fundo, sobe de altura, e acaba numa onda contra a beira."""
    t = tempo(1.7)
    p = np.clip(t / 1.5, 0, 1)
    corre = (1 - p) * ruido(1.7, 120, 600) + p * ruido(1.7, 350, 2200)
    corpo = corre * p ** 0.7 * np.clip((1.7 - t) / 0.25, 0, 1)
    onda = ruido(0.5, 250, 1600) * np.sin(np.pi * tempo(0.5) / 0.5) ** 2
    return na_abobada(somar(1.95, (0, 0.8 * corpo), (0, 0.8 * borbulhas(1.6, 60, 260, 1100)), (1.42, 0.7 * onda)), 0.35, 0.3)


def agua_desce():
    """O tanque a vazar: abre de uma vez, desce de altura, e o ralo engole o resto aos goles."""
    t = tempo(1.9)
    p = np.clip(t / 1.5, 0, 1)
    corre = (1 - p) * ruido(1.9, 300, 1800) + p * ruido(1.9, 100, 450)
    corpo = corre * np.minimum(t / 0.05, 1) * (1 - 0.75 * p)
    goles = [(1.12 + 0.17 * i, (0.45 - 0.06 * i) * tom(210 - 25 * i + 190 * tempo(0.14), 0.14) * np.sin(np.pi * tempo(0.14) / 0.14)) for i in range(5)]
    return na_abobada(somar(2.0, (0, 0.8 * corpo * np.clip((1.75 - t) / 0.4, 0, 1)), (0, 0.6 * borbulhas(1.5, 45, 900, 220)), *goles), 0.35, 0.3)


def comporta():
    """A roda de ferro cede: quatro dentes, o ferro que geme, e a laje que sobe e para."""
    t = tempo(0.62)
    geme = np.tanh(2.5 * tom(196 - 50 * t + 9 * np.sin(2 * np.pi * 31 * t), 0.62)) * np.sin(np.pi * t / 0.62) ** 1.2
    dentes = [(d, g * (barra(430 + 35 * i, 0.3, 0.035) + tabua(210, 0.3))) for i, (d, g) in enumerate(((0, 0.9), (0.13, 0.7), (0.27, 0.8), (0.42, 0.9)))]
    return na_abobada(somar(1.0, *dentes, (0.05, 0.4 * geme), (0.3, 0.4 * ruido(0.45, 90, 700) * np.sin(np.pi * tempo(0.45) / 0.45)), (0.7, 0.9 * pele(0.3, 170, 62, 20, 0.05))), 0.4, 0.3)


def mare_avisa():
    """A água vem aí, e não foi ele. Três pancadas nos canos e um cano oco que enche: a altura sobe uma oitava, aos borbotões. Mais nada no jogo sobe assim."""
    seg = 0.82
    t = tempo(seg)
    f = 165 * 2 ** (1.15 * (t / seg) ** 1.3)
    cano = sum(a * tom(f * n, seg) for n, a in ((1, 1.0), (3, 0.5), (5, 0.22))) * (0.62 + 0.38 * np.sin(2 * np.pi * (9 * t + 5 * t * t)))
    cano = cano * np.minimum(t / 0.08, 1) * (0.55 + 0.45 * t / seg) * np.clip((seg - t) / 0.06, 0, 1)
    canos = [(0.11 * i, g * (barra(f_, 0.25, 0.03) + 0.7 * tabua(f_ * 0.5, 0.25))) for i, (f_, g) in enumerate(((640, 0.9), (560, 0.9), (480, 1.1)))]
    return na_abobada(somar(1.15, *canos, (0.3, 0.75 * cano), (0.35, 0.3 * borbulhas(0.75, 24, 400, 1000))), 0.35, 0.3)


def braseiro_acende():
    """Uma taça larga de brasas que pega de uma vez."""
    return na_abobada(somar(0.95, (0, 0.8 * pele(0.4, 150, 68, 16, 0.07)), (0, 1.1 * fogo(0.95, 0.1)), (0, 0.6 * ruido(0.3, 250, 1800) * queda(0.3, 0.06, 0.012))), 0.3, 0.25)


def braseiro_apaga():
    """Água em brasa: o estouro de vapor, o chiar que morre, e dois carvões que racham."""
    t = tempo(1.5)
    chia = ruido(1.5, 1400, 6000) * queda(1.5, 0.3, 0.012) * (0.8 + 0.2 * np.sign(np.sin(2 * np.pi * 23 * t + 3 * np.sin(2 * np.pi * 3.1 * t)))) * np.clip((1.5 - t) / 0.4, 0, 1)
    return na_abobada(somar(1.55, (0, chia), (0, 0.5 * pele(0.3, 190, 75, 22, 0.05)), (0, 0.14 * borbulhas(0.9, 26, 700, 350)),
                            (0.24, 0.5 * tabua(880, 0.06, 0.006)), (0.5, 0.35 * tabua(1060, 0.06, 0.006))), 0.35, 0.25)


def _passo_na_agua(k):
    """O pé entra, e a água fecha-se atrás dele."""
    abre = ruido(0.3, 350, 2300 + 300 * k) * queda(0.3, 0.032 + 0.006 * k, 0.006)
    fecha = ruido(0.2, 700, 3200) * np.sin(np.pi * tempo(0.2) / 0.2) ** 2
    return somar(0.34, (0, abre), (0, 0.5 * tom(95 - 6 * k, 0.12) * queda(0.12, 0.022)), (0.03, 0.5 * borbulhas(0.26, 5 + k, 650 + 90 * k, 900)), (0.11 + 0.015 * k, 0.28 * fecha))


def passo_na_agua_1():
    return _passo_na_agua(0)


def passo_na_agua_2():
    return _passo_na_agua(1)


def passo_na_agua_3():
    return _passo_na_agua(2)


def atola():
    """Um homem de ferro enterra-se até ao joelho: a pancada na água, a armadura, e a lama que o agarra."""
    chupa = [(0.38 + 0.15 * i, (0.6 - 0.12 * i) * tom(150 + 260 * tempo(0.12), 0.12) * np.sin(np.pi * tempo(0.12) / 0.12)) for i in range(3)]
    return na_abobada(somar(0.9, (0, pele(0.5, 190, 52, 18, 0.08)), (0, 0.9 * ruido(0.5, 250, 2400) * queda(0.5, 0.07, 0.004)), (0.02, 0.45 * barra(310, 0.5, 0.06)),
                            (0.09, 0.3 * barra(365, 0.4, 0.05)), (0.05, 0.5 * borbulhas(0.7, 22, 500, 250)), *chupa), 0.35, 0.3)


def balanca():
    """O Almotacé arma o golpe: os elos da balança correm um a um, e o prato vem, cada vez mais depressa, até ao acerto (0,72 s)."""
    t = tempo(0.75)
    vem = ruido(0.75, 160, 1100) * (np.clip(t / 0.68, 0, 1) ** 2.5) * np.clip((0.75 - t) / 0.06, 0, 1)
    elos = [(float(d), (0.35 + 0.35 * d / 0.6) * barra(1150 + 170 * ((i * 3) % 5), 0.14, 0.016)) for i, d in enumerate(0.6 * np.linspace(0, 1, 9) ** 0.75)]
    return somar(0.76, (0, 0.9 * vem), (0, 0.5 * tabua(260)), *elos)


def tenaz_abre():
    """O Cravo abre a tenaz: o eixo range e as pontas soltam-se."""
    t = tempo(0.3)
    range_ = np.tanh(3 * tom(310 + 260 * t + 14 * np.sin(2 * np.pi * 43 * t), 0.3)) * np.sin(np.pi * t / 0.3)
    return somar(0.48, (0, 0.6 * tabua(330)), (0.02, 0.45 * range_), (0.26, 0.8 * barra(980, 0.2, 0.025)), (0.285, 0.5 * barra(1210, 0.18, 0.02)))


def ferro_corre():
    """O Almotacé vai correr: raspa o pé duas vezes, e as correntes do peito batem cada vez mais depressa."""
    passos = [(d, g * (pele(0.16, 210, 80, 30, 0.028) + 0.5 * barra(520 + 30 * i, 0.16, 0.02))) for i, (d, g) in enumerate(((0.3, 0.55), (0.5, 0.7), (0.65, 0.85), (0.77, 1.0)))]
    raspa = ruido(0.2, 250, 1500) * np.sin(np.pi * tempo(0.2) / 0.2) ** 0.8
    return somar(0.94, (0, 0.55 * raspa), (0.2, 0.4 * raspa[: len(raspa) // 2]), *passos)


# --- os mortos do Necromante: osso que rompe, e osso que corre ---

def osso(f, seg=0.09, meia=0.01):
    """Osso contra osso: oco, seco, sem nota que fique."""
    return tom(f, seg) * queda(seg, meia, 0.0008) + 0.6 * tom(f * 1.83, seg) * queda(seg, meia * 0.6, 0.0008) + 0.5 * ruido(seg, 700, 3200) * queda(seg, 0.004, 0.0006)


def caixa_de_ossos():
    """Estalar: o chão racha, quatro pares de costelas rompem em fila e fecham-se com um estalo (0,3 s), e os cacos caem."""
    chao = pele(0.45, 210, 48, 20, 0.07, 4.0) + 1.1 * ruido(0.45, 140, 1300) * queda(0.45, 0.04, 0.001)
    rompem = [(0.022 * i, (0.55 + 0.05 * i) * osso(430 + 45 * i, 0.12, 0.016)) for i in range(8)]
    verga = ruido(0.24, 500, 1900) * (np.sin(2 * np.pi * (26 * tempo(0.24) + 60 * tempo(0.24) ** 2)) > 0.3) * np.sin(np.pi * tempo(0.24) / 0.24)
    fecha = [(0.3 + d, g * osso(f, 0.16, 0.022)) for d, g, f in ((0, 1.0, 360), (0.012, 0.8, 520), (0.03, 0.7, 690))]
    cacos = [(0.46 + 0.045 * i + 0.012 * (i % 3), (0.34 - 0.035 * i) * osso(900 + 210 * ((i * 5) % 7), 0.06, 0.007)) for i in range(8)]
    return somar(0.95, (0, chao), *rompem, (0.08, 0.35 * verga), *fecha, *cacos)


def mortos_correm():
    """Avançar: o báculo bate uma vez, e sete mortos descalços largam a correr, cada vez mais longe e mais depressa, até a terra levantar onde chegam."""
    batida = pele(0.25, 200, 72, 24, 0.045) + 0.7 * tabua(240, 0.25, 0.018)
    passos = []
    for i in range(7):
        for k in range(4):
            la = (k + base.acaso.uniform(0.0, 0.7)) / 4
            passos.append((0.04 + 0.03 * ((i * 5) % 8) + 0.42 * la ** 0.6, base.acaso.uniform(0.22, 0.42) * (pele(0.08, 230, 110, 40, 0.014) + 0.8 * osso(base.acaso.uniform(480, 1150), 0.08, 0.008)
                          + 0.5 * ruido(0.08, 200, 1200) * queda(0.08, 0.014))))
    t = tempo(0.4)
    chega = ruido(0.4, 110, 900) * np.sin(np.pi * t / 0.4) ** 2
    return somar(1.0, (0, batida), *passos, (0.5, 0.55 * chega))


SONS = [golpe_1, golpe_2, golpe_3, golpe_ar, golpe_grave, dano, critico, toque, pronta, aviso, bau, build, beber, acende, evento, chefe, tomado, nivel, tormento, achado, peca, peca_magica, peca_rara, peca_lendaria,
        cura, estouro, vitoria, derrota, gelo_fecha, gelo_parte, malho, moedas, espanto, recusa, machado_preso, lenha, queda_corpo, alerta, tenaz, sino_rebate, reza, vestir, grito, grito_da_linha, mato, gente,
        ferro, trincos, corno, sopro, pedra_arrasta, pedrisco, pedra_cai, mo_passa, arco, flecha, pa,
        agua_sobe, agua_desce, comporta, mare_avisa, braseiro_acende, braseiro_apaga, passo_na_agua_1, passo_na_agua_2, passo_na_agua_3, atola, balanca, tenaz_abre, ferro_corre]
# Os de cada classe vivem na pasta dela, e quem os chama é a ficha dela (`dados/classes/<id>.json`, `sons`).
DA_CLASSE = {"sons/necromante": [campainha, erguer, ossos, estalo_ossos, cova, cortejo, colher, caixa_de_ossos, mortos_correm, sopro_frio, chama_voa, vela_crava, vela_acende, vela, apagar, trevas_acendem, trevas_prontas, estrondo],
             "testes/classe_de_prova": [batida]}


# --- música ---
# O tema é do vale, uma terra em guerra: tambores, viola de arco e o sino da vila. Nada de coro, de sino de finados nem de eco de
# igreja: isso é do Necromante. Ré dórico a 90 por minuto. As três primeiras tocam sozinhas; `ondas` é uma camada de tambores por
# cima da `luta`, do tamanho de uma parte dela, para as duas baterem juntas.
# Tudo é somado num anel (o que passa do fim volta ao começo, até o eco), por isso a emenda não existe. O ogg tem
# uma entrada de 1 s antes do laço, que é o fim do próprio laço: a volta é sempre o tamanho do arquivo menos o do laço
# (`Som.LACOS`). Sem isso o ogg erra diferente no fim e no começo, e a emenda estala.
# Pouco entre 800 e 4000 Hz: ali moram os avisos e os golpes.

TM = 32064          # a música não tem nada acima de 10 kHz; e assim cada laço é um número inteiro de blocos do ogg (1024)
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
        """Soma o eco do vale, tira o que está abaixo de 35 Hz e arredonda os picos."""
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


def som_cheio(anel, nota, seg, vozes=4, larga=0.10, vibra=0.12, corte=2600.0):
    """Harmônicos somados, várias vozes um nada desafinadas. De corda."""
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
            g *= 1 + 0.8 * np.exp(-((fk - 280) / 90) ** 2) + 0.6 * np.exp(-((fk - 480) / 120) ** 2)
            soma += g * w.imag
            w *= z
    return soma / vozes


def sobe_desce(seg, sobe, desce):
    t = np.arange(int(seg * TM)) / TM
    return np.sin(np.pi / 2 * np.clip(t / sobe, 0, 1)) ** 2 * np.sin(np.pi / 2 * np.clip((seg - t) / desce, 0, 1)) ** 2


def corda(anel, onde, nota, seg, vol, lado=0.0, sobe=3.0, desce=4.0, corte=900.0, sala=0.5):
    anel.por(onde, som_cheio(anel, nota, seg, corte=corte) * sobe_desce(seg, sobe, desce), vol, lado, sala)


def arcada(anel, nota, seg, corte=1100.0):
    """Corda grave curta e seca."""
    t = np.arange(int(seg * TM)) / TM
    x = som_cheio(anel, nota, seg, 3, 0.06, 0.0, corte)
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


def sino_da_vila(anel, nota):
    """O sino da torre, inteiro e claro, batido uma vez."""
    t = np.arange(int(5 * TM)) / TM
    return sum(g * np.sin(2 * np.pi * hz(nota) * r * t) * np.exp(-t * q) for r, g, q in ((0.5, 0.45, 0.8), (1, 1, 1.1), (1.2, 0.35, 1.6), (1.5, 0.3, 1.9), (2.0, 0.45, 2.2), (2.67, 0.14, 4.0))) \
        * np.clip(t / 0.003, 0, 1) * np.clip((5 - t) / 0.8, 0, 1)


def ferro_batido(anel, forca=1.0):
    """Escudos e enxadas batidos no chão, ao compasso."""
    t = np.arange(int(0.3 * TM)) / TM
    f = anel.acaso.uniform(480, 520)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 32) + 0.4 * np.sin(2 * np.pi * f * 1.47 * t) * np.exp(-t * 40) + 0.7 * faixa_de_chiado(anel, 0.3, 300, 1800) * np.exp(-t * 60)
    return x * np.clip(t / 0.001, 0, 1) * forca * np.clip((0.3 - t) / 0.05, 0, 1)


BEAT = COMPASSO / 4
# As frases da viola: (graus acima do ré, tempos). Nunca mais do que quatro compassos seguidos, e nunca duas iguais de seguida.
CHAMA = ((0, 2), (7, 1.5), (5, 0.5), (7, 2), (10, 1), (9, 1), (7, 4))
RESPONDE = ((3, 1), (5, 1), (7, 2), (5, 1), (3, 0.5), (2, 0.5), (0, 4))
SOBE = ((7, 1), (10, 1), (12, 2.5), (10, 0.5), (9, 1), (5, 1), (7, 4))
DESCE = ((12, 1.5), (10, 0.5), (9, 1), (7, 1), (5, 1), (2, 1), (-2, 1), (0, 4))


def viola(anel, onde, frase, base_, vol, lado=0.2, passo=1.0, corte=1300.0, sala=0.6, seco=0.0):
    """Viola de arco, uma só: cada nota escorrega da anterior e só depois treme. `passo` estica a frase; `seco` levanta o arco no fim da nota."""
    a, antes = anel.acaso, None
    for grau, tempos in frase:
        seg = tempos * BEAT * passo
        t = np.arange(int((seg + 0.14) * TM)) / TM
        altura = base_ + grau + (0.0 if antes is None else (antes - grau) * np.exp(-t / 0.028)) \
            + 0.14 * np.sin(2 * np.pi * a.uniform(4.9, 5.5) * t + a.uniform(0, 6)) * np.clip((t - 0.22) / 0.6, 0, 1)
        z = np.exp(1j * (2 * np.pi * np.cumsum(hz(altura)) / TM))
        w, x = z.copy(), np.zeros(len(t))
        for k in range(1, int(corte * 2 / hz(base_ + grau)) + 1):
            fk = k * hz(base_ + grau)
            corpo = 0.8 + 1.0 * np.exp(-((fk - 290) / 80) ** 2) + 0.9 * np.exp(-((fk - 480) / 100) ** 2) + 0.5 * np.exp(-((fk - 750) / 150) ** 2)
            x += corpo * w.imag / k / (1 + (fk / corte) ** 4)
            w *= z
        x += 0.05 * faixa_de_chiado(anel, len(t) / TM + 0.001, 900, 2400)[:len(t)]
        fim = seg * (1 - seco) + 0.13
        x *= np.sin(np.pi / 2 * np.clip(t / 0.11, 0, 1)) ** 2 * np.sin(np.pi / 2 * np.clip((fim - t) / (0.14 + 0.25 * seg * (tempos >= 3)), 0, 1)) ** 2 * (0.8 + 0.2 * np.sin(np.pi * np.clip(t / seg, 0, 1)))
        anel.por(onde, x, vol, lado, sala)
        onde += seg
        antes = grau


def musica_calma():
    """O vale entre duas lutas: vento, cordas soltas da viola, uma marcha que passa ao longe e o sino da torre. 160 s até repetir."""
    a = Anel(60, 11)
    for lado in (-0.8, 0.8):
        a.por(0, a.chiado(260, 1100) * (0.15 + 0.85 * a.onda(7) * a.onda(11)), 0.30, lado, 0.4)
    # as cordas soltas, em quintas: compasso, quantos dura, notas acima do ré grave
    for comp, dura, notas in ((0, 9, (0, 7)), (7, 8, (-2, 5)), (13, 9, (0, 7, 12)), (21, 7, (3, 10)), (26, 8, (5, 12)), (32, 9, (0, 7)), (40, 7, (-2, 10)), (45, 7, (5, 9)), (50, 11, (0, 7, 12))):
        for i, n in enumerate(notas):
            corda(a, (comp + 0.3 * i) * COMPASSO, RE + n, dura * COMPASSO, 0.42, (-0.5, 0.4, 0.0)[i], 3.0, 5.0, 800.0)
    for comp, frase, oitava, passo in ((3, CHAMA, 12, 1.5), (14, RESPONDE, 24, 1.5), (23, SOBE, 12, 1.5), (33, CHAMA[3:], 24, 1.5), (42, DESCE, 12, 1.5), (52, RESPONDE[2:], 24, 1.5)):
        viola(a, comp * COMPASSO, frase, RE + oitava, 0.34 if oitava == 12 else 0.24, 0.3 if oitava == 12 else -0.3, passo, 1200.0, 0.8)
    # a marcha: aproxima-se e afasta-se
    for de, quantos in ((8, 6), (26, 8), (46, 6)):
        for i in range(quantos):
            v = 0.28 + 0.34 * np.sin(np.pi * (i + 0.5) / quantos)
            for j, g in enumerate("X...x.x." if i % 2 == 0 else "X...x..."):
                if g != ".":
                    a.por((de + i) * COMPASSO + j * PASSO, bombo(a, 1.0 if g == "X" else 0.6), v, -0.25, 0.8)
            for j, g in enumerate("..o...o...o.o.oo"):
                if g != ".":
                    a.por((de + i) * COMPASSO + j * PASSO / 2, adufe(a, 0.5, False), v * 0.45, 0.3, 0.8)
    for comp, v in ((0, 0.6), (1, 0.5), (20, 0.6), (39, 0.55), (40, 0.45), (41, 0.35)):
        a.por(comp * COMPASSO, sino_da_vila(a, RE + 24), 0.30 * v, -0.4, 0.9)
    return a.fechar(2.2, 0.9, 2000)


def _tocar_tambores(a, comp, golpes, peles, solto=0.006):
    """`golpes` e `peles`: um caráter por meio tempo (golpes) e por quarto de tempo (peles). X forte, x médio, o fraco."""
    forca = {"X": 1.0, "x": 0.7, "o": 0.4}
    for i, g in enumerate(golpes):
        if g in forca:
            a.por(comp * COMPASSO + i * PASSO + a.acaso.uniform(0, solto), bombo(a, forca[g]), 1.5, a.acaso.uniform(-0.12, 0.12), 0.35)
    for i, g in enumerate(peles):
        if g in forca:
            a.por(comp * COMPASSO + i * PASSO / 2 + a.acaso.uniform(0, solto), adufe(a, forca[g] * a.acaso.uniform(0.85, 1.1), g != "o"), 0.8, 0.35 if i % 4 else -0.25, 0.3)


def _baixo(a, comp, notas, vol=0.95, corte=1100.0):
    """A corda grave que não larga: um golpe de arco por meio tempo, com a oitava por cima."""
    for j, n in enumerate(notas):
        if n is not None:
            acento = 1.0 if j in (0, 3, 6) else 0.65
            a.por(comp * COMPASSO + j * PASSO, arcada(a, RE + n, 0.36, corte), vol * acento, -0.25, 0.25)
            a.por(comp * COMPASSO + j * PASSO, arcada(a, RE + 12 + n, 0.32, corte * 1.4), vol * 0.55 * acento, 0.3, 0.3)


def musica_luta():
    """Bombo em 3+3+2, adufe, a corda grave a galope, e a viola que chama duas vezes por parte. Três partes de 8 compassos."""
    a = Anel(24, 23)
    bombos = ("X..x..x.", "X..x..xo")
    peles = ("..o.x.o...o.x.o.", "..o.x.oo..o.x.x.", "x.o.x.o.x.o.x.oo")
    caminho = ((0, 0, -2, -2, 0, 0, 3, 5), (0, 0, 5, 5, 3, 3, -2, -2), (0, 0, 0, 0, 3, 5, 7, 7))  # em que grau anda o baixo, compasso a compasso
    desenho = ((0, 0, None, 0, 0, None, 7, 5), (0, None, 0, 7, None, 5, 0, None), (0, 0, None, 7, 0, None, 5, 7))
    for comp in range(24):
        parte, i = divmod(comp, 8)
        respiro = parte == 2 and i < 4  # só bombo e corda presa
        if i == 7:
            _tocar_tambores(a, comp, "X..x.xxX", "..o.x.o.xoxoxxXX")
        elif respiro:
            _tocar_tambores(a, comp, "X.....o." if i % 2 == 0 else "X..o....", "")
        else:
            _tocar_tambores(a, comp, bombos[i % 2], peles[(i + parte) % 3])
        grau = caminho[parte][i]
        if not respiro:
            _baixo(a, comp, [None if n is None else grau + n for n in desenho[(parte + i % 2) % 3]])
        if i % 2 == 0:
            for k, n in enumerate((0, 7)):
                corda(a, comp * COMPASSO, RE + 12 + grau + n, 2 * COMPASSO, 0.26, (-0.5, 0.5)[k], 1.2, 0.9, 1100.0, 0.35)
    for comp, frase in ((2, SOBE[:3]), (6, ((9, 0.5), (7, 0.5), (5, 1), (7, 2))), (9, CHAMA[:4]), (13, ((12, 1), (10, 1), (9, 0.5), (7, 0.5), (5, 1), (7, 3))), (17, CHAMA), (21, ((10, 1), (12, 1), (14, 2), (12, 3)))):
        viola(a, comp * COMPASSO, frase, RE + 24, 0.30, 0.25, 1.0, 1300.0, 0.45, 0.1)
    return a.fechar(1.4, 0.7, 2200)


def musica_chefe():
    """Quem manda ali: a mesma terra, com tudo. Bombos dobrados, ferro no compasso, violas graves que sobem de meio em meio tom e o sino a rebate."""
    a = Anel(24, 37)
    caminho = (0, 0, 1, 0, 3, 3, 1, -2, 0, 0, 5, 3, 1, 1, -2, -2, 0, 1, 3, 5, 6, 5, 3, 1)
    for comp, grau in enumerate(caminho):
        i = comp % 8
        if i == 7:
            _tocar_tambores(a, comp, "X.xX.xXX", "x.oox.oox.xxXXXX")
        else:
            _tocar_tambores(a, comp, ("X..X..Xo", "X.oX..Xx")[i % 2], ("x.oox.oox.oox.o.", "x.oox.oox.oox.xx")[i % 2])
        for j in (2, 6):
            a.por(comp * COMPASSO + j * PASSO, ferro_batido(a), 0.55, 0.3 if j == 2 else -0.3, 0.35)
        _baixo(a, comp, [grau, grau, grau + 7, grau, grau, grau + 7, grau, grau + (1 if i % 2 else 5)], 1.0, 1200.0)
        for k, n in enumerate((-12, 0, 7) if i % 4 != 2 else (-12, 0, 6)):  # a quinta que se aperta
            if RE + grau + n > 30:
                corda(a, comp * COMPASSO - 0.05, RE + 12 + grau + n, COMPASSO + 0.4, 0.42, (0.0, -0.5, 0.5)[k], 0.25, 0.5, 1200.0, 0.3)
        if i in (0, 4):
            for d, v in ((0, 1.0), (2, 0.7), (3, 0.8)):
                a.por(comp * COMPASSO + d * PASSO, sino_da_vila(a, RE + 24), 0.26 * v, -0.4, 0.5)
    for comp, frase, oitava in ((1, CHAMA, 12), (5, ((8, 1), (7, 1), (3, 1), (1, 1), (0, 3)), 24), (9, SOBE, 12), (13, ((13, 1.5), (12, 0.5), (8, 1), (7, 1), (6, 1), (3, 1), (1, 1)), 12),
                                (17, ((0, 1), (1, 1), (3, 2), (5, 2), (6, 2), (8, 2), (7, 2), (3, 1), (1, 2)), 24)):
        viola(a, comp * COMPASSO, frase, RE + oitava, 0.42 if oitava == 12 else 0.32, 0.2, 1.0, 1400.0, 0.4, 0.1)
    return a.fechar(1.6, 0.8, 2200)


def musica_ondas():
    """Só tambores e ferro, para somar à `luta` nas Ondas: um cerco que não abranda. Uma parte, 8 compassos."""
    a = Anel(8, 53)
    for comp in range(8):
        cheio = "X.xXxXXX" if comp == 7 else ("X.xX.xX.", "X.xX.xXx")[comp % 2]
        _tocar_tambores(a, comp, cheio, "XxxxXxxxXxXxXXXX" if comp == 7 else ("XooxXooxXooxXoxo", "XooxXooxXoxxXoxx")[comp % 2], 0.004)
        for j in (2, 6) if comp % 4 != 3 else (2, 5, 6, 7):
            a.por(comp * COMPASSO + j * PASSO, ferro_batido(a), 0.7, 0.35 if j % 4 == 2 else -0.35, 0.3)
    return a.fechar(1.0, 0.5, 2200)


def ambiente_cisterna():
    """Não é música: uma abóbada com água. Um ar grave que respira, um fio que corre ao longe, e pingos que caem longe uns dos outros. 40 s até repetir."""
    a = Anel(15, 67)
    for c, lado in ((0, 0.9), (1, 0.9)):
        a.seco[c] += a.chiado(70, 260) * (0.5 + 0.5 * a.onda(3)) * lado
        a.seco[c] += 0.16 * a.chiado(500, 1500) * (0.2 + 0.8 * a.onda(2)) * a.onda(5)
    onde = 0.7
    while onde < 15 * COMPASSO - 0.4:
        f = a.acaso.uniform(620, 1500)
        t = np.arange(int(0.16 * TM)) / TM
        pingo = np.sin(2 * np.pi * np.cumsum(f * (1 + 3.0 * t)) / TM) * np.exp(-t * f / 16) * np.clip(t / 0.002, 0, 1)
        forca_, lado = a.acaso.uniform(0.5, 1.5), a.acaso.uniform(-0.9, 0.9)
        a.por(onde, pingo, forca_, lado, 0.85)
        if a.acaso.random() < 0.35:  # o segundo, mais miúdo, do mesmo sítio
            a.por(onde + a.acaso.uniform(0.11, 0.19), pingo, forca_ * 0.45, lado, 0.85)
        onde += a.acaso.uniform(0.9, 3.4)
    return a.fechar(3.2, 1.3, 2400)


# A força (LUFS) e a qualidade do ogg de cada uma. O volume no jogo está em `interface/musica_do_jogo.gd`.
MUSICAS = {musica_calma: (-23.0, 1), musica_luta: (-20.0, 3), musica_chefe: (-19.0, 3), musica_ondas: (-22.0, 2), ambiente_cisterna: (-28.0, 0)}


def forca(caminho):
    """LUFS do arquivo inteiro, medido pelo ffmpeg."""
    saida = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", caminho, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    return float(saida.rsplit("I:", 1)[1].split("LUFS")[0])


def _acertar_relogio(caminho):
    """O corte deixa as páginas do ogg a contar a partir de um ponto antes do primeiro som. A Godot procura por essa conta: volta-se a pô-la no zero."""
    cru = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", caminho, "-f", "s16le", "-ac", "1", "-"], capture_output=True, check=True).stdout
    d, i, paginas = bytearray(caminho.read_bytes()), 0, []
    while i < len(d):
        n = d[i + 26]
        fim = i + 27 + n + sum(d[i + 27:i + 27 + n])
        paginas.append((i, fim))
        i = fim
    conta = lambda i: struct.unpack_from("<q", d, i + 6)[0]
    a_mais = conta(paginas[-1][0]) - len(cru) // 2
    tabela = []
    for b in range(256):
        c = b << 24
        for _ in range(8):
            c = (c << 1 ^ 0x04C11DB7 if c & 0x80000000 else c << 1) & 0xFFFFFFFF
        tabela.append(c)
    for i, fim in paginas:
        if conta(i) > 0:
            struct.pack_into("<q", d, i + 6, conta(i) - a_mais)
        d[i + 22:i + 26] = bytes(4)
        c = 0
        for b in d[i:fim]:
            c = (c << 8 & 0xFFFFFFFF) ^ tabela[c >> 24 ^ b]
        struct.pack_into("<I", d, i + 22, c)
    caminho.write_bytes(d)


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
        # Dá a volta duas vezes e guarda a segunda: na primeira o ogg ainda não acertou o passo dos blocos, e o mesmo som sairia diferente.
        por_no_disco(np.concatenate([sinal, sinal, sinal[:, :2 * TM]], 1))
        subprocess.run([*ffmpeg, cru, "-c:a", "libvorbis", "-q:a", str(qualidade), "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", inteiro], check=True)
        # corta entre dois pacotes, sem comprimir de novo: o último pedaço fica igual ao que há antes do laço
        subprocess.run([*ffmpeg, inteiro, "-ss", str(sinal.shape[1] / TM - 1.0), "-c", "copy", "-t", str(sinal.shape[1] / TM + 1.3), "-fflags", "+bitexact", caminho], check=True)
    _acertar_relogio(caminho)


if __name__ == "__main__":
    pedidos = sys.argv[1:]
    for pasta, lista in {"sons": [*SONS, base.passo], **DA_CLASSE}.items():
        (AQUI / "projeto" / pasta).mkdir(exist_ok=True)
        for f in lista:
            if not pedidos or f.__name__ in pedidos:
                base.acaso = np.random.default_rng(zlib.crc32(f.__name__.encode()))  # pedido sozinho ou com os outros, sai igual
                base.gravar(AQUI / "projeto" / pasta / f"{f.__name__}.wav", f())
                print(f"[sons] {pasta}/{f.__name__}.wav")
    for f, (alvo, qualidade) in MUSICAS.items():
        if not pedidos or "musica" in pedidos or f.__name__ in pedidos:
            arq = AQUI / f"projeto/sons/{f.__name__}.ogg"
            gravar_musica(arq, f(), alvo, qualidade)
            print(f"[sons] {arq.name}: {arq.stat().st_size / 1e6:.2f} MB")
