"""
Sons sintetizados por código: sem download e sem licença de terceiros.

Uso:
    python3 estudio-jogos/sons.py <jogo>            # grava o conjunto básico em projeto/sons/
    python3 estudio-jogos/sons.py <jogo> toque      # só um

Som novo: escreva uma função que devolve o sinal (-1 a 1) e registre em SONS. Sons próprios
de um jogo ficam em jogos/<jogo>/sons.py, importando as peças daqui.
"""

from __future__ import annotations

import sys
import wave

import numpy as np

from comum import projeto

TAXA = 44100
acaso = np.random.default_rng(7)


def tempo(seg: float) -> np.ndarray:
    return np.arange(int(TAXA * seg)) / TAXA


def tom(freq, seg: float) -> np.ndarray:
    """Seno; `freq` pode ser número ou curva do mesmo tamanho."""
    t = tempo(seg)
    return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(freq, t.shape)) / TAXA)


def queda(seg: float, meia: float, ataque: float = 0.004) -> np.ndarray:
    """Envelope: sobe em `ataque` e cai pela metade a cada `meia` segundos."""
    t = tempo(seg)
    return np.minimum(t / ataque, 1) * 0.5 ** (t / meia)


def ruido(seg: float, grave: float, agudo: float) -> np.ndarray:
    """Chiado só entre as frequências grave e agudo (Hz)."""
    n = len(tempo(seg))
    f = np.fft.rfftfreq(n, 1 / TAXA)
    r = np.fft.rfft(acaso.standard_normal(n)) * np.exp(-np.maximum(np.maximum(grave - f, f - agudo), 0) / 400)
    s = np.fft.irfft(r, n)
    return s / np.abs(s).max()


def golpe_ar() -> np.ndarray:
    t = tempo(0.28)
    return ruido(0.28, 500, 2600) * np.exp(-((t - 0.11) / 0.05) ** 2) * 0.7


def golpe_acerto() -> np.ndarray:
    baque = tom(150 * np.exp(-tempo(0.3) * 14) + 48, 0.3) * queda(0.3, 0.05)
    return baque + 0.55 * ruido(0.3, 200, 3200) * queda(0.3, 0.018)


def passo() -> np.ndarray:
    return 0.6 * ruido(0.13, 90, 900) * queda(0.13, 0.02) + 0.5 * tom(75, 0.13) * queda(0.13, 0.025)


def toque() -> np.ndarray:
    return tom(620, 0.09) * queda(0.09, 0.015) * 0.6


SONS = {f.__name__: f for f in (golpe_ar, golpe_acerto, passo, toque)}


def gravar(caminho, sinal: np.ndarray) -> None:
    fim = min(len(sinal), int(TAXA * 0.005))
    sinal = sinal.copy()
    sinal[-fim:] *= np.linspace(1, 0, fim)  # sem estalo no corte
    sinal = sinal / max(np.abs(sinal).max(), 1e-9) * 0.8
    with wave.open(str(caminho), "wb") as w:
        w.setparams((1, 2, TAXA, 0, "NONE", ""))
        w.writeframes((sinal * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    pasta = projeto(sys.argv[1]) / "sons"
    pasta.mkdir(exist_ok=True)
    for nome in sys.argv[2:] or SONS:
        gravar(pasta / f"{nome}.wav", SONS[nome]())
        print(f"[sons] {nome}.wav")
