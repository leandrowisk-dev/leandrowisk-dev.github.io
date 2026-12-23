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


def recorte() -> None:
    """Quatro quadros com fundo vazado: ramo de castanheiro, capim, folhas caídas, moita seca."""
    m = 4
    im = Image.new("RGBA", (N * 2 * m, N * 2 * m), (120, 120, 120, 0))
    d = ImageDraw.Draw(im)
    q = N * m

    def folha(cx, cy, comp, larg, ang, tom):
        t = np.linspace(0, np.pi, 9)
        px = np.concatenate([np.cos(t), np.cos(t[::-1])]) * comp / 2
        py = np.concatenate([np.sin(t), -np.sin(t[::-1])]) * larg / 2
        c, s = np.cos(ang), np.sin(ang)
        d.polygon([(cx + a * c - b * s, cy + a * s + b * c) for a, b in zip(px, py)], fill=(tom, tom, tom, 255))
        d.line([(cx - comp / 2 * c, cy - comp / 2 * s), (cx + comp / 2 * c, cy + comp / 2 * s)],
               fill=(int(tom * 0.72),) * 3 + (255,), width=m * 2)

    for _ in range(105):  # ramo: folhas compridas saindo do meio
        r, a = q * 0.36 * acaso.uniform(0, 1) ** 0.6, acaso.uniform(0, 2 * np.pi)
        folha(q / 2 + r * np.cos(a), q / 2 + r * np.sin(a), q * acaso.uniform(0.15, 0.24), q * 0.062,
              a + acaso.normal(0, 0.6), int(acaso.uniform(130, 250)))
    for _ in range(70):  # capim
        x0 = q + q * acaso.uniform(0.2, 0.8)
        alto, dobra = q * acaso.uniform(0.4, 0.92), q * acaso.normal(0, 0.13)
        tom = int(acaso.uniform(140, 250))
        b = q * 0.013
        d.polygon([(x0 - b, q), (x0 + dobra * 0.4 - b * 0.7, q - alto * 0.6), (x0 + dobra, q - alto),
                   (x0 + dobra * 0.4 + b * 0.7, q - alto * 0.6), (x0 + b, q)], fill=(tom, tom, tom, 255))
    for _ in range(11):  # folhas caídas, soltas
        folha(q * acaso.uniform(0.15, 0.85), q + q * acaso.uniform(0.15, 0.85), q * acaso.uniform(0.14, 0.2),
              q * 0.06, acaso.uniform(0, 6.3), int(acaso.uniform(150, 250)))
    for _ in range(46):  # moita seca
        a, r = acaso.uniform(-2.9, -0.25), q * acaso.uniform(0.3, 0.75)
        x0, y0 = q * 1.5, q * 2 - 2
        tom = int(acaso.uniform(110, 210))
        d.line([(x0, y0), (x0 + r * 0.62 * np.cos(a), y0 + r * np.sin(a))], fill=(tom, tom, tom, 255), width=m * 2)
        folha(x0 + r * 0.62 * np.cos(a), y0 + r * np.sin(a), q * 0.11, q * 0.05, a, min(tom + 40, 255))
    im = im.resize((N * 2, N * 2), Image.LANCZOS)
    # cor das folhas também na parte vazia, para não aparecer contorno escuro
    a = np.asarray(im).astype(float)
    cor = Image.fromarray((a[..., :3] * (a[..., 3:] > 128)).astype("uint8")).filter(ImageFilter.GaussianBlur(5))
    peso = Image.fromarray(((a[..., 3] > 128) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(5))
    cheio = np.asarray(cor) / np.maximum(np.asarray(peso)[..., None] / 255.0, 0.04)
    a[..., :3] = np.where(a[..., 3:] > 128, a[..., :3], np.clip(cheio, 90, 230))
    Image.fromarray(a.astype("uint8")).save(PASTA / "recorte.png")


if __name__ == "__main__":
    PASTA.mkdir(parents=True, exist_ok=True)
    terra()
    pedras("calcada", 81, 1.0, 0.16, 0.34)
    pedras("muro", 64, 1.7, 0.2, 0.46)
    madeira()
    palha()
    recorte()
    print("[arte] texturas em", PASTA)
