"""
Texturas do mundo aberto (telhado, cal, lousa, lavoura e cantaria), desenhadas por código.

Uso:
    python3 jogos/vilar-do-ermo/arte_mundo.py      # grava em projeto/mundo/texturas/

Mesma regra de arte.py: claras e quase cinza, porque a cor vem do vértice.
"""

import numpy as np

import arte
from arte import N, gravar, ruido

arte.PASTA = arte.PASTA.parent.parent / "mundo/texturas"
arte.acaso = np.random.default_rng(17)
y, x = np.mgrid[0:N, 0:N] / N


def telha() -> None:
    """Telha de canudo: calhas ao longo da água do telhado, em fiadas desencontradas."""
    fiada = np.floor(y * 8)
    tom = arte.acaso.uniform(0.7, 1.0, (8, 12))[fiada.astype(int) % 8, np.floor(x * 12).astype(int) % 12]
    lombo = np.abs(np.sin(np.pi * x * 12)) ** 0.7
    beira = np.clip(((y * 8) % 1) / 0.22, 0, 1)
    gravar("telha", (0.42 + 0.58 * lombo) * tom * (0.62 + 0.38 * beira) * (0.88 + 0.2 * ruido(N, 5)))


def cal() -> None:
    """Parede caiada: manchas de chuva e reboco gasto."""
    gasto = ruido(N, 14)
    escorrido = ruido(N, 40)
    v = 0.93 - 0.1 * escorrido + 0.05 * ruido(N, 3)
    v = np.where(gasto > 0.74, v - 0.2 * np.clip((gasto - 0.74) / 0.08, 0, 1), v)
    gravar("cal", v)


def lousa() -> None:
    """Telhado de lousa: placas irregulares em fiadas."""
    linhas = 9
    v = np.zeros((N, N))
    for i in range(linhas):
        dentro = np.floor(y * linhas) == i
        cortes = np.sort(arte.acaso.uniform(0, 1, 8))
        qual = np.searchsorted(cortes, x) % 8
        perto = np.min(np.abs(x[..., None] - cortes), -1)
        tons = arte.acaso.uniform(0.62, 1.0, 8)
        placa = tons[qual] * np.clip(perto / 0.012, 0.35, 1) * np.clip(((y * linhas) % 1) / 0.16, 0.45, 1)
        v = np.where(dentro, placa, v)
    gravar("lousa", v * (0.86 + 0.2 * ruido(N, 6)))


def lavoura() -> None:
    """Terra lavrada: regos ao longo de v."""
    rego = 0.5 + 0.5 * np.sin(2 * np.pi * (x * 4 + 0.05 * np.sin(2 * np.pi * y)))
    gravar("lavoura", 0.42 + 0.36 * rego ** 0.8 + 0.22 * ruido(N, 4))


def cantaria() -> None:
    """Pedra talhada em fiadas direitas: muralha, igreja e torre."""
    linhas, v = 5, np.zeros((N, N))
    for i in range(linhas):
        dentro = np.floor(y * linhas) == i
        cortes = (np.arange(3) + arte.acaso.uniform(-0.22, 0.22, 3) + (0.5 if i % 2 else 0)) / 3 % 1
        cortes.sort()
        d = np.abs(x[..., None] - cortes)
        perto = np.min(np.minimum(d, 1 - d), -1)
        tons = arte.acaso.uniform(0.74, 0.98, 3)
        qual = np.searchsorted(cortes, x) % 3
        alto = np.minimum((y * linhas) % 1, 1 - (y * linhas) % 1) / linhas
        pedra = tons[qual] * np.clip(np.minimum(perto, alto) / 0.012, 0.5, 1)
        v = np.where(dentro, pedra, v)
    gravar("cantaria", v * (0.84 + 0.22 * ruido(N, 5)))


if __name__ == "__main__":
    arte.PASTA.mkdir(parents=True, exist_ok=True)
    for f in (telha, cal, lousa, lavoura, cantaria):
        f()
    print("[arte] texturas em", arte.PASTA)
