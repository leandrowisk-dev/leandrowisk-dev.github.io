"""
Texturas do cenário de Vilar do Ermo, desenhadas por código (sem download, sem licença de terceiros).

Uso:
    python3 jogos/vilar-do-ermo/arte.py      # grava em projeto/arte/texturas/

São claras e quase cinza de propósito: a cor vem do vértice, em arte/cenario_ponte.gd.
"""

import pathlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PASTA = pathlib.Path(__file__).resolve().parent / "projeto/arte/texturas"
N = 256
acaso = np.random.default_rng(5)


def ruido(n: int, passo: float) -> np.ndarray:
    """Ruído que emenda nas bordas; `passo` = tamanho da mancha em pixels. De 0 a 1."""
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n)))
    s = np.fft.ifft2(np.fft.fft2(acaso.standard_normal((n, n))) * np.exp(-((f * passo) ** 2))).real
    return (s - s.min()) / (s.max() - s.min())


def celulas(n: int, quantas: int, achatar: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """Pedras irregulares que emendam: distância até a junta e número de cada pedra."""
    lado = int(quantas ** 0.5)
    gy, gx = np.mgrid[0:lado, 0:lado]
    p = np.stack([(gx + (gy % 2) * 0.5 + acaso.uniform(0.15, 0.85, gx.shape)) / lado,
                  (gy + acaso.uniform(0.2, 0.8, gx.shape)) / lado], -1).reshape(-1, 2) % 1
    y, x = np.mgrid[0:n, 0:n] / n
    d = []
    for px, py in p:
        dx = np.abs(x - px); dy = np.abs(y - py)
        d.append(np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy) * achatar))
    d = np.array(d)
    ordem = np.sort(d, 0)
    return (ordem[1] - ordem[0]) * lado, d.argmin(0)


def gravar(nome: str, v: np.ndarray) -> None:
    Image.fromarray((np.clip(v, 0, 1) * 255).astype("uint8")).save(PASTA / f"{nome}.png")


def terra() -> None:
    v = 0.66 + 0.24 * ruido(N, 26) + 0.16 * ruido(N, 5) - 0.1 * ruido(N, 60)
    pedrinhas = ruido(N, 4) > 0.8
    v = np.where(pedrinhas, v + 0.13, v)
    gravar("terra", v)


def pedras(nome: str, quantas: int, achatar: float, junta: float, contraste: float) -> None:
    borda, qual = celulas(N, quantas, achatar)
    tom = acaso.uniform(0.72, 0.98, quantas * 2)[qual]
    face = np.clip(borda / junta, 0, 1) ** 0.6
    gravar(nome, (1 - contraste + contraste * face) * tom * (0.84 + 0.2 * ruido(N, 6)))


def madeira() -> None:
    y, x = np.mgrid[0:N, 0:N] / N
    tabua = np.floor(x * 4).astype(int) % 4
    tom = np.array([0.82, 0.95, 0.76, 0.88])[tabua]
    veio = 0.5 + 0.5 * np.sin(2 * np.pi * (x * 28 + 1.6 * np.sin(2 * np.pi * (y + tabua * 0.27))) + 5 * ruido(N, 34))
    fresta = np.clip(np.minimum((x * 4) % 1, 1 - (x * 4) % 1) / 0.05, 0.25, 1)
    gravar("madeira", tom * (0.8 + 0.2 * veio) * fresta)


def palha() -> None:
    y, x = np.mgrid[0:N, 0:N] / N
    fio = np.fft.ifft2(np.fft.fft2(acaso.standard_normal((N, N)))
                       * np.exp(-(np.fft.fftfreq(N)[None, :] * 3) ** 2 - (np.fft.fftfreq(N)[:, None] * 60) ** 2)).real
    fio = (fio - fio.min()) / (fio.max() - fio.min())
    camada = (y * 4 + 0.05 * np.sin(2 * np.pi * x * 5)) % 1
    gravar("palha", (0.45 + 0.75 * fio) * (0.62 + 0.42 * camada))


if __name__ == "__main__":
    PASTA.mkdir(parents=True, exist_ok=True)
    terra()
    pedras("calcada", 81, 1.0, 0.16, 0.34)
    pedras("muro", 64, 1.7, 0.2, 0.46)
    madeira()
    palha()
    print("[arte] texturas em", PASTA)
