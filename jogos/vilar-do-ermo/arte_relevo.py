"""
Imagens de relevo do cenário novo (terra, erva, folhas, seixo, rocha, alvenaria, madeira, casca), o ruído que as mistura e os
recortes de erva. Tudo por código: sem download e sem licença de terceiros.

Uso:
    python3 jogos/vilar-do-ermo/arte_relevo.py [telha cal ...]     # grava em projeto/mundo/relevo/ (todas, ou só estas)

Cada camada é um campo de alturas onde se carimbam folhas, seixos, fios de erva... Dele sai uma imagem só:
vermelho e azul = para onde a superfície se inclina, verde = claro e escuro (já com os fundos tapados). A cor é do sombreador.
"""

import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PASTA = pathlib.Path(__file__).resolve().parent / "projeto/mundo/relevo"
N = 768  # desenha a 768 e entrega a 384
LADO = 384
acaso = np.random.default_rng(41)
Y, X = np.mgrid[0:N, 0:N] / N
FX, FY = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N)


def ruido(de: float, ate: float, queda: float = 1.0, estica: tuple = (1.0, 1.0)) -> np.ndarray:
    """Ruído que emenda, com manchas entre `de` e `ate` por imagem; quanto maior a queda, mais liso. Média 0, desvio 1."""
    f = np.hypot(FX * estica[0], FY * estica[1])
    peso = np.where((f >= de) & (f <= ate), 1.0 / np.maximum(f, 1e-6) ** queda, 0.0)
    s = np.fft.ifft2(np.fft.fft2(acaso.standard_normal((N, N))) * peso).real
    return (s - s.mean()) / (s.std() + 1e-9)


def macio(v: np.ndarray, raio: float) -> np.ndarray:
    return np.fft.ifft2(np.fft.fft2(v) * np.exp(-((np.hypot(FX, FY) / N * raio) ** 2) * 8)).real


def liga(a: float, b: float, v: np.ndarray) -> np.ndarray:
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Mesa:
    """Onde se carimba: guarda altura e claro, e a peça mais alta tapa a de baixo. Emenda nas bordas."""

    def __init__(self, altura: np.ndarray, claro: np.ndarray):
        self.h = altura.copy()
        self.c = claro.copy()

    def por(self, cx: float, cy: float, meia: float, giro: float, fazer) -> None:
        r = int(meia) + 2
        ix = np.arange(int(cx) - r, int(cx) + r + 1)
        iy = np.arange(int(cy) - r, int(cy) + r + 1)
        dx, dy = np.meshgrid(ix - cx, iy - cy)
        u = (dx * np.cos(giro) + dy * np.sin(giro)) / meia
        v = (-dx * np.sin(giro) + dy * np.cos(giro)) / meia
        dentro, alto, claro = fazer(u, v)
        w = np.ix_(iy % N, ix % N)
        ganha = dentro & (alto > self.h[w])
        self.h[w] = np.where(ganha, alto, self.h[w])
        self.c[w] = np.where(ganha, claro, self.c[w])


def entregar(nome: str, h: np.ndarray, c: np.ndarray, forca: float, fundo: float = 1.0) -> None:
    """`forca` = quanto o relevo inclina; `fundo` = quanto os buracos escurecem."""
    tapado = np.clip(1.0 + fundo * (h - macio(h, 26)) * 1.3 + fundo * (h - macio(h, 90)) * 0.7, 0.3, 1.25)
    c = np.clip(c * tapado, 0, 1)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * forca * 14
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * forca * 14
    n = np.sqrt(gx * gx + gy * gy + 1)
    f = np.stack([-gx / n * 0.5 + 0.5, c, -gy / n * 0.5 + 0.5], -1)
    f = f.reshape(LADO, 2, LADO, 2, 3).mean((1, 3))
    Image.fromarray((np.clip(f, 0, 1) * 255 + 0.5).astype("uint8")).save(PASTA / f"{nome}.png")


# --- chão ---

def torroes() -> tuple[np.ndarray, np.ndarray]:
    h = 0.32 * ruido(2, 60, 1.5) + 0.1 * ruido(20, 200, 0.9)
    h = 0.35 + 0.16 * h
    c = 0.46 + 0.08 * ruido(3, 40, 1.0) + 0.05 * ruido(60, 300, 0.3)
    m = Mesa(h, c)
    for i in range(1500):
        t = acaso.uniform(0, 1) ** 4
        meia = 4 + 26 * t
        a, b = acaso.uniform(0.55, 1.0), acaso.uniform(0.6, 1.6)
        x, y = acaso.uniform(0, N, 2)
        base = m.h[int(y), int(x)]
        tom = acaso.uniform(0.36, 0.62)
        fase = acaso.uniform(0, 6.3, 2)

        def torrao(u, v):
            r = np.hypot(u, v / a) * (1 + 0.16 * np.sin(3 * np.arctan2(v, u) + fase[0]) + 0.1 * np.sin(5 * np.arctan2(v, u) + fase[1]))
            return r < 1, base - 0.02 + (0.05 + 0.17 * t) * np.sqrt(np.clip(1 - r ** (2 * b), 0, 1)), np.full_like(u, tom)
        m.por(x, y, meia, acaso.uniform(0, 6.3), torrao)
    return m.h, m.c


def terra() -> None:
    h, c = torroes()
    entregar("terra", h + 0.012 * ruido(80, 330, 0.2), c + 0.03 * ruido(80, 330, 0.2), 1.5, 1.6)


def erva() -> None:
    h0 = 0.12 + 0.05 * ruido(2, 30, 1.2)
    rumo = ruido(1, 5, 0.6) * 1.1
    m = Mesa(h0, np.full((N, N), 0.2))
    for i in range(5200):
        x, y = acaso.uniform(0, N, 2)
        comp = acaso.uniform(20, 52)
        dobra = acaso.uniform(-0.5, 0.5)
        larg = acaso.uniform(0.035, 0.075)
        nivel = 0.14 + 0.62 * i / 5200 * acaso.uniform(0.4, 1.0)
        tom = acaso.uniform(0.3, 0.72) * (0.55 + 0.45 * i / 5200)

        def fio(u, v):
            q = v - dobra * u * u
            l = larg * np.clip(1.05 - np.abs(u) ** 2, 0, 1) * (1 - 0.4 * u)
            return np.abs(q) < l, nivel + 0.06 * u + 0.05 * np.sqrt(np.clip(1 - (q / np.maximum(l, 1e-4)) ** 2, 0, 1)), tom * (0.72 + 0.28 * (u + 1) / 2) * (0.85 + 0.15 * np.sign(q))
        m.por(x, y, comp, rumo[int(y), int(x)] * 1.6 + acaso.normal(0, 0.55) + (3.14 if acaso.random() < 0.5 else 0), fio)
    entregar("erva", m.h, m.c, 1.1, 1.5)


def _folha(m: Mesa, x: float, y: float, meia: float, nivel: float, tom: float) -> None:
    gorda = acaso.uniform(0.34, 0.5)
    dentes = acaso.choice([0.0, 0.09, 0.2])
    enrola = acaso.uniform(-0.11, 0.16)
    torce = acaso.uniform(-0.12, 0.12)
    dobra = acaso.uniform(-0.25, 0.25)

    def folha(u, v):
        v = v - dobra * u * u
        l = gorda * np.sqrt(np.clip(1 - np.abs(u) ** 2.2, 0, 1)) * (1 - 0.35 * u) * (1 + dentes * np.sin(u * 19))
        lado = np.abs(v) / np.maximum(l, 1e-4)
        nervo = np.abs(v) < 0.035 * (1.1 - u)
        veia = np.abs(((np.abs(v) * 1.1 - u) * 6.0) % 1 - 0.5) < 0.07
        h = nivel + enrola * lado ** 2 * 0.5 + torce * u * 0.6 + 0.03 * nervo - 0.012 * veia
        return (lado < 1) | (nervo & (u < 1.0) & (u > -1)), h, tom * (1 - 0.18 * veia + 0.2 * nervo) * (0.86 + 0.14 * lado)
    m.por(x, y, meia, acaso.uniform(0, 6.3), folha)


def folhas() -> None:
    h, c = torroes()
    m = Mesa(h * 0.5, c * 0.42)
    quantas = 560
    for i in range(quantas):
        t = i / quantas
        _folha(m, *acaso.uniform(0, N, 2), acaso.uniform(26, 46), 0.2 + 0.55 * t, acaso.uniform(0.24, 0.95) * (0.5 + 0.5 * t))
    for i in range(26):  # gravetos
        t = acaso.uniform(0.3, 0.7)
        dobra = acaso.uniform(-0.2, 0.2)
        m.por(*acaso.uniform(0, N, 2), acaso.uniform(40, 90), acaso.uniform(0, 6.3),
              lambda u, v: (np.abs(v - dobra * u * u) < 0.022 * (1.3 - u) * (np.abs(u) < 1), 0.8 + 0.05 * np.cos(v * 40), np.full_like(u, t * 0.6)))
    entregar("folhas", m.h, m.c + 0.03 * ruido(60, 300, 0.2), 1.0, 1.1)


def seixo() -> None:
    h, c = torroes()
    m = Mesa(h * 0.45, c * 0.75)
    for i in range(1900):
        t = acaso.uniform(0, 1) ** 3
        _pedra(m, *acaso.uniform(0, N, 2), 7 + 40 * t, 0.12 + 0.16 * acaso.uniform(0, 1), 0.1 + 0.4 * t, acaso.uniform(0.38, 0.84))
    entregar("seixo", m.h, m.c + 0.035 * ruido(40, 300, 0.4), 0.95, 1.2)


def _pedra(m: Mesa, x: float, y: float, meia: float, base: float, alto: float, tom: float) -> None:
    a = acaso.uniform(0.6, 1.0)
    cortes = [(acaso.uniform(0, 6.3), acaso.uniform(0.6, 0.95)) for _ in range(5)]
    cai = acaso.uniform(-0.25, 0.25, 2)

    def pedra(u, v):
        r = np.hypot(u, v / a)
        for g, d in cortes:  # facetas: a pedra é lascada, não uma bola
            r = np.maximum(r, (u * np.cos(g) + v / a * np.sin(g)) / d)
        return r < 1, base + alto * (1 - np.clip(r, 0, 1) ** 3.4) ** 0.8 * (1 + cai[0] * u + cai[1] * v), np.full_like(u, tom)
    m.por(x, y, meia, acaso.uniform(0, 6.3), pedra)


# --- pedra e madeira ---

def rocha() -> None:
    """Granito velho: lascas, poros, rachas e nódoas de líquen."""
    grande = ruido(1, 12, 1.4)
    h = 0.5 + 0.11 * np.tanh(grande * 1.2) + 0.05 * ruido(8, 60, 1.2)
    lasca = ruido(3, 20, 1.6)
    h += 0.07 * liga(0.2, 0.32, lasca) - 0.05 * liga(-0.6, -0.72, -lasca - 1.4)
    racha = np.abs(ruido(2, 26, 1.7) + 0.05 * ruido(20, 120, 0.8))
    funda = (1 - liga(0.0, 0.045, racha)) * liga(0.1, 0.8, ruido(2, 7, 1))
    poro = liga(1.5, 2.3, ruido(50, 220, 0.4))
    h = h - 0.22 * funda - 0.09 * poro + 0.016 * ruido(90, 330, 0.1)
    c = 0.56 + 0.06 * ruido(2, 20, 1.0) + 0.05 * ruido(120, 340, 0.0) - 0.06 * poro
    liquen = liga(0.75, 1.05, ruido(4, 40, 1.1) + 0.35 * ruido(40, 160, 0.5))
    entregar("rocha", h + 0.02 * liquen, c + 0.17 * liquen - 0.22 * funda, 1.35, 1.3)


def alvenaria() -> None:
    """Pedra seca: fiadas tortas de pedra lascada, com junta funda."""
    m = Mesa(np.full((N, N), 0.02) + 0.02 * ruido(20, 120, 0.8), np.full((N, N), 0.16))
    fiadas = 6
    alturas = np.cumsum([0] + list(acaso.dirichlet(np.full(fiadas, 26.0)))) * N
    onda = 9 * np.sin(2 * np.pi * (X + 0.1))
    for k in range(fiadas):
        y0, y1 = alturas[k], alturas[k + 1]
        n = int(acaso.integers(4, 7))
        xs = (np.cumsum(acaso.dirichlet(np.full(n, 7.0))) + acaso.uniform()) * N
        for i in range(n):
            x0 = xs[i - 1] - (N if i == 0 else 0)
            larg = xs[i] - x0
            cx, cy = (x0 + xs[i]) / 2, (y0 + y1) / 2
            mx, my = larg / 2 - 2.5, (y1 - y0) / 2 - 2.0
            tom, alto = acaso.uniform(0.42, 0.72), acaso.uniform(0.34, 0.6)
            cai = acaso.uniform(-0.12, 0.12, 2)
            cantos = acaso.uniform(0.04, 0.2, 4)
            meia = max(mx, my) + 4
            fases = acaso.uniform(0, 6.3, 3)

            def bloco(u, v):
                px, py = u * meia, v * meia + 2.2 * np.sin(u * 4 + fases[0])
                sx, sy = px / mx, py / my
                borda = np.minimum((1 - np.abs(sx)) * mx, (1 - np.abs(sy)) * my)
                for q, (a, b) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)]):
                    borda = np.minimum(borda, (2 - 2 * cantos[q] - a * sx - b * sy) * min(mx, my) * 0.75)
                borda = borda + 1.8 * np.sin(px * 0.11 + fases[1]) + 1.4 * np.sin(py * 0.15 + fases[2])
                return borda > 0, 0.05 + alto * liga(0, 15, borda) ** 0.6 + cai[0] * sx * 0.5 + cai[1] * sy * 0.5, np.full_like(u, tom)
            m.por(cx, cy, meia, 0.0, bloco)
    h = m.h + 0.035 * ruido(6, 80, 1.1) + 0.012 * ruido(80, 300, 0.2)
    entregar("alvenaria", h, m.c + 0.05 * ruido(4, 60, 0.9) + 0.03 * ruido(100, 340, 0), 0.75, 0.9)


def madeira() -> None:
    """Tábua ao tempo: veio ao comprido (v), fendas e nós."""
    puxa = 0.028 * ruido(1, 4, 1.0, (1, 0.5))
    nos = np.zeros((N, N))
    for x, y in acaso.uniform(0, 1, (5, 2)):
        dx = (X - x + 0.5) % 1 - 0.5
        dy = ((Y - y + 0.5) % 1 - 0.5) * 0.45
        nos += np.exp(-(dx * dx + dy * dy) / 0.0011)
    veio = ruido(6, 330, 0.75, (1.0, 26.0))
    anel = np.sin(2 * np.pi * (X * 13 + puxa * 34 + nos * 1.5))
    fenda = liga(1.55, 2.3, ruido(5, 160, 0.9, (1.0, 22.0)))
    h = 0.5 + 0.055 * veio + 0.03 * anel - 0.3 * fenda + 0.1 * nos
    entregar("madeira", h, 0.54 + 0.07 * veio + 0.05 * anel - 0.28 * fenda - 0.12 * nos + 0.05 * ruido(2, 12, 1), 1.0, 1.2)


def casca() -> None:
    """Casca de árvore morta: placas compridas, fundas, torcidas."""
    puxa = 0.05 * ruido(1, 6, 1.1)
    f = ruido(5, 60, 1.0, (1.0, 5.0)) + 0.6 * np.sin(2 * np.pi * (X * 7 + puxa * 9 + Y))
    h = 0.5 + 0.24 * np.tanh(f * 1.5) + 0.03 * ruido(40, 300, 0.5, (1.0, 6.0))
    entregar("casca", h, 0.5 + 0.09 * f + 0.05 * ruido(60, 300, 0.2), 0.8, 1.0)


def misturas() -> None:
    """Três ruídos numa imagem de 256: manchas largas, médias e miúdas. É ela que decide onde há erva, folha ou terra."""
    f = np.stack([0.5 + 0.2 * ruido(2, 9, 0.8), 0.5 + 0.19 * ruido(5, 40, 1.1), 0.5 + 0.19 * ruido(14, 90, 0.7)], -1)
    f = f.reshape(256, 3, 256, 3, 3).mean((1, 3))
    Image.fromarray((np.clip(f, 0, 1) * 255).astype("uint8")).save(PASTA / "misturas.png")


# --- povoações: chão e parede de gente ---

def celulas(n: int, solto: float) -> tuple[np.ndarray, np.ndarray]:
    """Pedras encostadas (n x n por imagem, a emendar): distância à junta e número de cada pedra."""
    pts = acaso.uniform(-solto, solto, (n, n, 2)) + 0.5
    pts[1::2, :, 0] += 0.5
    d1, d2 = np.full((N, N), 9.0), np.full((N, N), 9.0)
    qual = np.zeros((N, N), int)
    for j in range(-1, n + 1):
        for i in range(-2, n + 2):
            q = pts[j % n, i % n]
            d = np.hypot((i + q[0]) - X * n, (j + q[1]) - Y * n)
            perto = d < d1
            d2 = np.where(perto, d1, np.minimum(d2, d))
            qual = np.where(perto, (j % n) * n + i % n, qual)
            d1 = np.minimum(d1, d)
    return d2 - d1, qual


def calcada() -> None:
    """Calçada de seixo rolado, gasta ao meio, com terra e erva miúda nas juntas."""
    junta, qual = celulas(9, 0.3)
    tons = acaso.uniform(0.4, 0.74, 81)[qual]
    altos = acaso.uniform(0.34, 0.56, 81)[qual]
    junta = junta + 0.03 * ruido(10, 60, 1)
    h = 0.08 + altos * liga(0.02, 0.5, junta) ** 0.55 + 0.02 * ruido(20, 200, 0.7)
    fundo = 1 - liga(0.03, 0.12, junta)
    entregar("calcada", h, tons * (1 - 0.6 * fundo) + 0.05 * ruido(4, 60, 0.9) + 0.03 * ruido(90, 330, 0), 0.62, 1.0)


def _fiadas(fiadas: int, por_fiada: tuple, junta: float, bisel: float, alto: tuple, tons: tuple, igual: float) -> tuple[np.ndarray, np.ndarray]:
    """Pedra talhada em fiadas. `igual` alto = medidas certas; baixo = cada uma como calhou."""
    h, c = np.zeros((N, N)), np.zeros((N, N))
    ys = np.cumsum([0] + list(acaso.dirichlet(np.full(fiadas, igual)))) * N
    for k in range(fiadas):
        n = int(acaso.integers(*por_fiada))
        xs = np.cumsum([0] + list(acaso.dirichlet(np.full(n, igual * 0.6)))) * N
        corre = acaso.uniform() * N
        px = (X * N - corre) % N
        faixa = (Y * N >= ys[k]) & (Y * N < ys[k + 1])
        for i in range(n):
            borda = np.minimum(np.minimum(px - xs[i], xs[i + 1] - px), np.minimum(Y * N - ys[k], ys[k + 1] - Y * N))
            cai = acaso.uniform(-0.05, 0.05, 2)
            dentro = faixa & (px >= xs[i]) & (px < xs[i + 1])
            a = acaso.uniform(*alto) * liga(junta, junta + bisel, borda + 1.3 * TREME) + cai[0] * (px - xs[i]) / 100 + cai[1] * (Y * N - ys[k]) / 100
            h = np.where(dentro, a, h)
            c = np.where(dentro, acaso.uniform(*tons) * (0.45 + 0.55 * liga(junta * 0.5, junta + 3, borda + 1.3 * TREME)), c)
    return h, c


def laje() -> None:
    """Lajeado de adro: pedras grandes, lisas dos pés, algumas rachadas."""
    h, c = _fiadas(4, (2, 5), 3.0, 9, (0.34, 0.44), (0.48, 0.7), 14.0)
    racha = (1 - liga(0.0, 0.04, np.abs(ruido(2, 26, 1.7)))) * liga(0.5, 0.9, ruido(2, 6, 1))
    h += 0.018 * ruido(3, 40, 1.2) - 0.14 * racha
    entregar("laje", h, c + 0.05 * ruido(2, 30, 1.0) + 0.03 * ruido(100, 330, 0) - 0.2 * racha, 0.75, 1.1)


def cantaria() -> None:
    """Pedra aparelhada, com a marca do pico e as quinas comidas."""
    h, c = _fiadas(5, (3, 5), 2.0, 7, (0.4, 0.5), (0.47, 0.66), 40.0)
    pico = ruido(60, 200, 0.4, (1.0, 2.4))
    poro = liga(1.6, 2.4, ruido(40, 160, 0.4))
    entregar("cantaria", h + 0.012 * pico + 0.03 * ruido(3, 30, 1.2) - 0.07 * poro, c + 0.025 * pico + 0.06 * ruido(2, 24, 1.0) - 0.1 * poro, 0.9, 1.1)


def sulcos() -> None:
    """Terra lavrada: regos ao comprido de u, desfeitos em torrões."""
    h, c = torroes()
    onda = np.sin(2 * np.pi * (Y * 5 + 0.03 * ruido(1, 8, 1.2)))
    entregar("sulcos", h * 0.7 + 0.2 * onda, c * (0.86 + 0.24 * onda), 1.1, 0.9)


def telha() -> None:
    """Telha de canudo: a coberta redonda, a calha funda, cada fiada a montar na de baixo. v cresce para a beira do telhado."""
    colunas, fiadas = 8, 6
    u = X * colunas + 0.02 * ruido(2, 20, 1)
    col = np.floor(u).astype(int) % colunas
    salto = acaso.uniform(-0.12, 0.12, colunas)[col]
    v = (Y * fiadas + salto) % fiadas
    fia = np.floor(v).astype(int)
    f = v - fia
    n = fia * colunas + col
    torta = acaso.uniform(-0.05, 0.05, colunas * fiadas)[n]
    x = (u % 1 - 0.5 + torta * (f - 0.5)) * 2
    capa = np.abs(x) < 0.66
    h = np.where(capa, 0.26 + 0.44 * np.sqrt(np.clip(1 - (x / 0.68) ** 2, 0, 1)), 0.05 + 0.3 * np.clip(np.abs(x) - 0.66, 0, 1)) + 0.17 * f
    tons = np.where(acaso.uniform(0, 1, colunas * fiadas) < 0.14, 0.3, acaso.uniform(0.46, 0.76, colunas * fiadas))[n]
    c = np.where(capa, tons, tons * 0.5) * (0.62 + 0.38 * liga(0.0, 0.3, f)) * (1 + 0.1 * liga(0.9, 1.0, f))
    entregar("telha", h + 0.012 * ruido(30, 200, 0.6), c + 0.05 * ruido(3, 60, 0.9) + 0.03 * ruido(100, 330, 0), 0.5, 0.55)


def lousa() -> None:
    """Ardósia: escamas de largura incerta, gastas na ponta, umas partidas."""
    fiadas = 8
    h, c = np.zeros((N, N)), np.zeros((N, N))
    for k in range(fiadas):
        n = int(acaso.integers(6, 10))
        xs = np.cumsum([0] + list(acaso.dirichlet(np.full(n, 9.0)))) * N
        corre = acaso.uniform() * N
        px = (X * N - corre) % N
        for i in range(n):
            desce = acaso.uniform(-0.16, 0.12)
            f = (Y * fiadas - k - desce - 0.02 * TREME) % fiadas
            borda = np.minimum(px - xs[i], xs[i + 1] - px)
            dentro = (f < 1.12) & (borda > 1.2 + 1.0 * TREME)
            a = 0.12 + 0.36 * f + acaso.uniform(-0.05, 0.05) + acaso.uniform(-0.05, 0.05) * (px - xs[i]) / 60
            ganha = dentro & (a > h)
            tom = acaso.uniform(0.4, 0.7) * (0.6 + 0.4 * liga(0.0, 0.3, f)) * (1 + 0.16 * liga(1.02, 1.1, f))
            h, c = np.where(ganha, a, h), np.where(ganha, tom, c)
    entregar("lousa", h + 0.02 * ruido(4, 60, 1.0) + 0.008 * ruido(90, 300, 0.2), c + 0.05 * ruido(3, 40, 1), 0.75, 0.9)


def colmo() -> None:
    """Colmo velho: palha penteada para a beira, em camadas, com falhas escuras."""
    fio = ruido(20, 340, 0.45, (1.0, 14.0))
    onda = 0.05 * ruido(2, 14, 1.0)
    f = (Y * 4 + onda * 3 + 0.05 * fio) % 1
    falha = liga(0.9, 1.6, ruido(3, 16, 1.0))
    h = 0.36 + 0.07 * fio + 0.2 * f + 0.05 * ruido(2, 14, 1.1) - 0.1 * falha
    entregar("colmo", h, 0.54 + 0.09 * fio + 0.07 * ruido(2, 30, 0.9, (1.0, 3.0)) - 0.16 * falha - 0.16 * (1 - liga(0, 0.16, f)), 0.85, 1.0)


def cal() -> None:
    """Reboco caiado: ondas da mão, rachas finas, e onde caiu vê-se a pedra."""
    base = np.asarray(Image.open(PASTA / "alvenaria.png").resize((N, N), Image.BICUBIC)).astype(float)[..., 1] / 255
    cai = ruido(1, 6, 1.0) + 0.16 * ruido(20, 90, 0.9)
    solto = liga(1.75, 1.84, cai)
    racha = (1 - liga(0.0, 0.03, np.abs(ruido(2, 30, 1.6)))) * liga(0.3, 0.9, ruido(2, 7, 1))
    liso = 0.5 + 0.022 * ruido(3, 30, 1.1) + 0.006 * ruido(80, 330, 0.1) - 0.06 * racha
    h = liso * (1 - solto) + (0.2 + 0.22 * base) * solto
    c = (0.63 + 0.035 * ruido(2, 20, 1.0) + 0.05 * ruido(4, 60, 0.7, (3.0, 1.0)) - 0.22 * racha) * (1 - solto) + base * 0.5 * solto
    entregar("cal", h, c, 1.3, 0.8)


def pano() -> None:
    """Lona e linho grosso: trama, vincos que caem e nódoas."""
    vinco = ruido(2, 12, 1.0, (1.0, 6.0))
    trama = np.sin(2 * np.pi * X * 96) * np.sin(2 * np.pi * Y * 96)
    entregar("pano", 0.5 + 0.09 * vinco + 0.012 * trama + 0.02 * ruido(20, 120, 0.8), 0.58 + 0.05 * vinco + 0.04 * trama + 0.06 * ruido(2, 18, 1.1), 0.9, 0.8)


# --- recortes ---

def mato() -> None:
    """Seis recortes (3 x 2), já com cor: erva alta, erva rala, folhas de chão, hera, graveto e funcho seco."""
    q = 160
    S = 6
    folha = Image.new("RGBA", (q * 3, q * 2))

    def pintar(col, lin, fazer):
        g = Image.new("RGBA", (q * S, q * S))
        fazer(ImageDraw.Draw(g), q * S)
        g = g.resize((q, q), Image.LANCZOS)
        # a cor alastra por baixo do vazio, para a beira não ficar preta
        fundo = g.copy()
        for r in (2, 4, 8, 16):
            b = g.filter(ImageFilter.GaussianBlur(r))
            a = np.asarray(b).astype(float)
            a[..., :3] = a[..., :3] / np.maximum(a[..., 3:], 1) * 255
            a[..., 3] = 255
            f = np.asarray(fundo).astype(float)
            t = np.asarray(g)[..., 3:].astype(float) / 255 if r == 2 else t
            f[..., :3] = np.where(np.asarray(b)[..., 3:] > 8, f[..., :3] * t + a[..., :3] * (1 - t), f[..., :3])
            t = np.maximum(t, (np.asarray(b)[..., 3:] > 8).astype(float))
            fundo = Image.fromarray(np.clip(f, 0, 255).astype("uint8"))
        fundo.putalpha(g.getchannel("A"))
        folha.paste(fundo, (col * q, lin * q))

    def fio(d, T, x, alto, cai, larg, cor, pe=0.99):
        pts_e, pts_d = [], []
        for k in range(13):
            t = k / 12
            px, py = x + cai * t * t, pe - alto * t * (1 - 0.18 * abs(cai) * t)
            l = larg * (1 - t) ** 0.7
            pts_e.append(((px - l) * T, py * T)); pts_d.append(((px + l) * T, py * T))
        for k in range(12):
            t = k / 12
            c = tuple(int(v * (0.34 + 0.66 * t ** 0.7)) for v in cor)
            d.polygon([pts_e[k], pts_d[k], pts_d[k + 1], pts_e[k + 1]], fill=c + (255,))
            escuro = tuple(int(v * 0.78) for v in c)
            meio = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            d.polygon([meio(pts_e[k], pts_d[k]), pts_d[k], pts_d[k + 1], meio(pts_e[k + 1], pts_d[k + 1])], fill=escuro + (255,))

    tons = [(196, 178, 112), (168, 160, 92), (138, 142, 78), (212, 188, 128), (112, 124, 70), (180, 150, 96)]

    def tom(c, de, ate):  # o mesmo tanto nos três canais: claro ou escuro, sem mudar de cor
        f = acaso.uniform(de, ate)
        return tuple(min(int(v * f), 255) for v in c)

    cor = lambda: tom(tons[acaso.integers(len(tons))], 0.75, 1.08)

    def alta(d, T):
        for i in range(58):
            x = 0.5 + acaso.normal(0, 0.13)
            fio(d, T, x, acaso.uniform(0.45, 0.95), (x - 0.5) * 1.1 + acaso.normal(0, 0.12), acaso.uniform(0.007, 0.014), cor())

    def rala(d, T):
        for i in range(44):
            x = acaso.uniform(0.12, 0.88)
            fio(d, T, x, acaso.uniform(0.2, 0.62), acaso.normal(0, 0.13), acaso.uniform(0.008, 0.015), cor())

    ocres = [(150, 84, 38), (172, 112, 48), (118, 62, 34), (188, 142, 70), (98, 66, 44), (140, 96, 52)]

    def uma_folha(d, T, cx, cy, r, g, c):
        borda = []
        for k in range(28):
            a = k / 28 * 2 * np.pi
            u = np.cos(a)
            v = np.sin(a) * 0.42 * (1 - 0.3 * u) * (1 + 0.14 * (k % 2))
            borda.append(((cx + (u * np.cos(g) - v * np.sin(g)) * r) * T, (cy + (u * np.sin(g) + v * np.cos(g)) * r) * T))
        d.polygon(borda, fill=c + (255,))
        d.polygon(borda[14:] + borda[:1], fill=tuple(int(v * 0.72) for v in c) + (255,))
        d.line([(cx - np.cos(g) * r * 1.25) * T, (cy - np.sin(g) * r * 1.25) * T, (cx + np.cos(g) * r * 0.9) * T, (cy + np.sin(g) * r * 0.9) * T], fill=tuple(int(v * 0.5) for v in c) + (255,), width=int(T * 0.008))

    def caidas(d, T):
        for i in range(26):
            a, r = acaso.uniform(0, 6.3), 0.4 * acaso.uniform(0, 1) ** 0.6
            c = ocres[acaso.integers(len(ocres))]
            uma_folha(d, T, 0.5 + r * np.cos(a), 0.5 + r * np.sin(a), acaso.uniform(0.055, 0.085), acaso.uniform(0, 6.3), tom(c, 0.7, 1.1))

    def hera(d, T):
        verdes = [(74, 88, 52), (92, 104, 60), (58, 74, 48), (112, 112, 62), (120, 86, 48)]
        for i in range(120):
            t = acaso.uniform(0, 1)
            x = 0.5 + 0.34 * np.sin(t * 5 + (i % 3) * 2) * (0.4 + 0.6 * t) + acaso.normal(0, 0.05)
            y = 0.96 - 0.9 * t + acaso.normal(0, 0.03)
            c = verdes[acaso.integers(len(verdes))]
            uma_folha(d, T, np.clip(x, 0.07, 0.93), np.clip(y, 0.07, 0.95), acaso.uniform(0.032, 0.055), acaso.uniform(0, 6.3), tom(c, 0.7, 1.15))

    def galho(d, T, x, y, g, comp, larg, c):
        if comp < 0.05:
            return
        x2, y2 = x + np.cos(g) * comp, y - np.sin(g) * comp
        d.line([x * T, y * T, x2 * T, y2 * T], fill=c + (255,), width=max(int(larg * T), 5))
        for s in (-1, 1):
            galho(d, T, x2, y2, g + s * acaso.uniform(0.2, 0.75), comp * acaso.uniform(0.55, 0.8), larg * 0.66, tuple(min(int(v * 1.08), 255) for v in c))

    def graveto(d, T):
        for g in (1.1, 1.6, 2.1):
            galho(d, T, 0.5, 0.98, g, 0.27, 0.02, (92, 80, 70))

    def funcho(d, T):
        for i in range(9):
            x = 0.5 + acaso.normal(0, 0.12)
            alto, cai = acaso.uniform(0.6, 0.86), acaso.normal(0, 0.12)
            fio(d, T, x, alto, cai, 0.007, (150, 128, 84))
            for k in range(26):
                a, r = acaso.uniform(-0.2, 3.3), acaso.uniform(0.01, 0.075)
                px, py = x + cai + r * np.cos(a), 0.99 - alto - r * np.sin(a) * 0.5
                d.ellipse([(px - 0.008) * T, (py - 0.008) * T, (px + 0.008) * T, (py + 0.008) * T], fill=tom((172, 146, 98), 0.7, 1.1) + (255,))
        for i in range(16):
            fio(d, T, 0.5 + acaso.normal(0, 0.14), acaso.uniform(0.15, 0.4), acaso.normal(0, 0.14), 0.01, cor())

    for i, fazer in enumerate([alta, rala, caidas, hera, graveto, funcho]):
        pintar(i % 3, i // 3, fazer)
    folha.save(PASTA / "mato.png")


def recorte() -> None:
    """Folhas de copa e de moita (2 x 2), quase cinzentas para a peça lhes dar cor: ramo cerrado, capim, folhas caídas, urze."""
    q, S = 256, 4
    T = q * S
    im = Image.new("RGBA", (T * 2, T * 2), (110, 110, 110, 0))
    d = ImageDraw.Draw(im)

    def tinta(claro, quente):  # quente: puxa a ferrugem; senão, a verde
        return tuple(int(np.clip(claro * f, 0, 255)) for f in ((1.1, 0.96, 0.82) if quente > 0.6 else (0.98, 1.03, 0.9) if quente < 0.25 else (1.03, 1.0, 0.9))) + (255,)

    def folha(cx, cy, comp, larg, g, claro, quente):
        borda = []
        for k in range(22):
            a = k / 22 * 2 * np.pi
            u, v = np.cos(a), np.sin(a) * (1 - 0.35 * np.cos(a)) * (1 + 0.13 * (k % 2))
            x, y = u * comp / 2, v * larg / 2
            borda.append((cx + x * np.cos(g) - y * np.sin(g), cy + x * np.sin(g) + y * np.cos(g)))
        d.polygon(borda, fill=tinta(claro, quente))
        d.polygon(borda[11:] + borda[:1], fill=tinta(claro * 0.76, quente))

    # ramo: raminhos que saem do meio, com folhas miúdas; as de baixo escuras, as de cima claras
    for camada, claro in enumerate((60, 105, 165, 225)):
        for k in range(17):
            a = acaso.uniform(0, 2 * np.pi)
            fim = acaso.uniform(0.2, 0.46 - 0.035 * camada)
            for t in np.linspace(0.15, 1, 7):
                r = T * fim * t
                cx, cy = T / 2 + r * np.cos(a), T / 2 + r * np.sin(a)
                folha(cx + acaso.normal(0, T * 0.012), cy + acaso.normal(0, T * 0.012), T * acaso.uniform(0.06, 0.098), T * acaso.uniform(0.028, 0.042), a + acaso.choice([-0.9, 0.9, 0.1]) + acaso.normal(0, 0.3), claro * acaso.uniform(0.75, 1.12), acaso.uniform(0, 1))
    # capim: fio fino, pé escuro
    for i in range(120):
        x0 = T + T * (0.5 + 0.3 * acaso.uniform(-1, 1))
        alto, cai, b, c = T * acaso.uniform(0.35, 0.94), T * acaso.normal(0, 0.13), T * 0.0085, acaso.uniform(0.6, 1.0)
        antes = None
        for t in np.linspace(0, 1, 8):
            x, y, l = x0 + cai * t * t, T - alto * t, b * (1 - t) ** 0.7
            if antes:
                d.polygon([(antes[0] - antes[2], antes[1]), (antes[0] + antes[2], antes[1]), (x + l, y), (x - l, y)], fill=tinta(245 * c * (0.3 + 0.7 * t), 0.4))
            antes = (x, y, l)
        if i % 5 == 0:  # espiga
            folha(x0 + cai, T - alto, T * 0.07, T * 0.018, -np.pi / 2 + 0.4, 235, 0.8)
    for i in range(20):  # folhas caídas
        folha(T * acaso.uniform(0.1, 0.9), T + T * acaso.uniform(0.1, 0.9), T * acaso.uniform(0.07, 0.12), T * 0.045, acaso.uniform(0, 6.3), acaso.uniform(120, 235), acaso.uniform(0, 1))
    for i in range(64):  # urze: hastes em leque, com flor miúda em cima
        g, comp = np.pi / 2 + acaso.normal(0, 0.5), T * acaso.uniform(0.4, 0.88)
        claro = acaso.uniform(0.55, 1.0)
        x0 = T * 1.5 + acaso.normal(0, T * 0.04)
        d.line([x0, T * 2, x0 + np.cos(g) * comp, T * 2 - np.sin(g) * comp], fill=tinta(105 * claro, 0.8), width=int(T * 0.006))
        for t in np.linspace(0.35, 1, 17):
            r = T * 0.012 * (1.25 - 0.5 * t)
            x, y = x0 + np.cos(g) * comp * t + acaso.normal(0, T * 0.009), T * 2 - np.sin(g) * comp * t
            d.ellipse([x - r, y - r, x + r, y + r], fill=tinta(claro * (95 + 150 * t) * acaso.uniform(0.75, 1.05), 0.7 if t > 0.6 else 0.1))
    im = im.resize((q * 2, q * 2), Image.LANCZOS)
    # a cor alastra por baixo do vazio, para a beira não ficar clara nem preta
    a = np.asarray(im).astype(float)
    cheio, peso = a[..., :3] * a[..., 3:], a[..., 3:]
    for r in (3, 9, 27):
        f = np.exp(-2 * (np.pi * r) ** 2 * (np.fft.fftfreq(q * 2)[:, None] ** 2 + np.fft.fftfreq(q * 2)[None] ** 2))
        b = lambda v: np.fft.ifft2(np.fft.fft2(v) * f).real
        p = b(peso[..., 0])[..., None]
        c = np.stack([b(cheio[..., k]) for k in range(3)], -1) / np.maximum(p, 1e-3)
        a[..., :3] = np.where((a[..., 3:] < 128) & (p > 0.5) & (peso < 1), c, a[..., :3])
        peso = np.where(p > 0.5, 255.0, peso)
        cheio = a[..., :3] * peso
    Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(PASTA.parents[1] / "arte/texturas/recorte.png")


if __name__ == "__main__":
    PASTA.mkdir(parents=True, exist_ok=True)
    pedidas = sys.argv[1:]
    for f in (terra, erva, folhas, seixo, rocha, alvenaria, madeira, casca, misturas, mato):
        if not pedidas or f.__name__ in pedidas:
            f()
            print(f.__name__)
    for i, f in enumerate((calcada, laje, cantaria, sulcos, telha, lousa, colmo, cal, pano, recorte)):  # cada uma com o seu acaso: refaz-se só ela
        if pedidas and f.__name__ not in pedidas:
            continue
        acaso = np.random.default_rng(700 + i)
        TREME = ruido(8, 50, 1.0)
        f()
        print(f.__name__)
