"""
Folhas de quadros e marcas dos efeitos: chama, fumo, rebentamento, corpo em chamas, geada, rachas. Tudo por código (um fluido
simulado em numpy): sem download e sem licença de terceiros.

Uso:
    python3 jogos/vilar-do-ermo/arte_efeitos.py [fogo marcas]     # grava em projeto/arte/folhas/ (as duas, ou só esta)

fogo.png    8 x 4 quadros de 128 x 256 (r) e 8 x 8 de 128 x 128 (g, b)
    r = chama que arde sem fim (calor)    g = rolo de fumo, do nascer ao desfazer (espessura)    b = rebentamento (calor)
marcas.png  r = 8 x 4 de 128 x 256: chama agarrada a um corpo, sem fim (calor)
    g = 2 x 2 de 512: geada que sai do centro, rachas, chão queimado, veios de brasa    b = o mesmo quadro: névoa que emenda em toda a folha
"""

import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

PASTA = pathlib.Path(__file__).resolve().parent / "projeto/arte/folhas"
acaso = np.random.default_rng(7)


def liga(a: float, b: float, v: np.ndarray) -> np.ndarray:
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Fluido:
    """Ar quente numa caixa que emenda nas bordas: sobe onde há calor, enrola-se e arrefece. Linha 0 = em cima."""

    def __init__(self, alto: int, largo: int):
        self.f = (alto, largo)
        self.u = np.zeros(self.f)  # para a direita
        self.v = np.zeros(self.f)  # para baixo
        self.t = np.zeros(self.f)  # calor
        self.y, self.x = np.mgrid[0:alto, 0:largo].astype(float)
        ky = np.fft.fftfreq(alto)[:, None] * 2 * np.pi
        kx = np.fft.rfftfreq(largo)[None, :] * 2 * np.pi
        self.ky, self.kx = ky, kx
        self.k2 = kx**2 + ky**2
        self.k2[0, 0] = 1

    def leva(self, q: np.ndarray, dt: float, ordem: int = 1) -> np.ndarray:
        return map_coordinates(q, [self.y - self.v * dt, self.x - self.u * dt], order=ordem, mode="grid-wrap")

    def passo(self, dt: float, sobe: float, enrola: float, arrefece, atrito: float = 0.0) -> None:
        self.v -= dt * sobe * self.t
        w = np.gradient(self.v, axis=1) - np.gradient(self.u, axis=0)
        gy, gx = np.gradient(np.abs(gaussian_filter(w, 1.0)))
        n = np.hypot(gx, gy) + 1e-5
        self.u += dt * enrola * gy / n * w
        self.v -= dt * enrola * gx / n * w
        a, b = np.fft.rfft2(self.u), np.fft.rfft2(self.v)
        d = (self.kx * a + self.ky * b) / self.k2
        self.u = np.fft.irfft2(a - self.kx * d, self.f)
        self.v = np.fft.irfft2(b - self.ky * d, self.f)
        u, v = self.leva(self.u, dt), self.leva(self.v, dt)
        self.t = np.clip(self.leva(self.t, dt, 3), 0, 1.6)
        self.u, self.v = u * (1 - atrito * dt), v * (1 - atrito * dt)
        self.t = arrefece(self.t, dt)


def sem_fim(quadros: list, n: int) -> list:
    """Os últimos n quadros fundem-se nos primeiros: a volta não se nota."""
    saida = []
    for i in range(n):
        k = i / n
        s = liga(0, 1, np.array(k))
        saida.append(quadros[i + n] * (1 - s) + quadros[i] * s if len(quadros) >= 2 * n else quadros[i])
    # a emenda anda: o quadro 0 vem depois do último
    return saida


def folha(quadros: list, colunas: int, alto: int, largo: int) -> np.ndarray:
    linhas = len(quadros) // colunas
    f = np.zeros((linhas * alto, colunas * largo))
    for i, q in enumerate(quadros):
        z = zoom(q, (alto / q.shape[0], largo / q.shape[1]), order=1) if q.shape != (alto, largo) else q
        f[i // colunas * alto : (i // colunas + 1) * alto, i % colunas * largo : (i % colunas + 1) * largo] = z
    return np.clip(f, 0, 1)


def beira(alto: int, largo: int, m: float = 0.06, pe: bool = False) -> np.ndarray:
    """Nada toca na borda do quadro: a folha não pinga para o vizinho."""
    x = np.linspace(0, 1, largo)[None, :]
    y = np.linspace(0, 1, alto)[:, None]
    b = liga(0, m, x) * liga(0, m, 1 - x) * liga(0, m, y)
    return b * (liga(0, 0.02, 1 - y) if pe else liga(0, m, 1 - y))


def _lume(casca, alto_do_pe: float, vento: float, sobe: float, arrefece: float, enrola: float, anda: float, A: int = 384, L: int = 256) -> list:
    """Corre o fluido com uma corrente de ar a subir: sem ela, o fumo enrola-se em cogumelos em vez de se esticar em línguas."""
    f = Fluido(A, L)
    quadros = []
    for i in range(250 + 64 * 3):
        s = i * 0.09
        f.t = np.maximum(f.t, casca(f, s))
        mexe = np.exp(-(((f.x - L / 2) / 60) ** 2))
        f.u += 0.22 * np.sin(f.y * 0.035 + s * 2.6) * np.sin(s * 0.9 + f.y * 0.011) * mexe
        f.v -= vento * mexe
        f.passo(1.0, sobe, enrola, lambda t, dt: t - dt * (arrefece * (1.35 - 0.6 * np.clip(t, 0, 1)) + 0.05 * liga(40, 0, f.y)), 0.02)
        f.v += vento * mexe
        f.u *= 1 - 0.25 * liga(40, 0, f.y)
        f.v *= 1 - 0.25 * liga(40, 0, f.y)
        if i >= 250 and i % 3 == 0:
            quadros.append(f.t[A - 40 - 312 : A - 40, L // 2 - 78 : L // 2 + 78] / 1.5)
    b = beira(256, 128, 0.1, True)
    return [zoom(gaussian_filter(q, 0.8), (256 / 312, 128 / 156), order=1) * b for q in sem_fim(quadros, 32)]


def chama() -> list:
    """Fogueira estreita: o pé larga calor aos sopros, e as línguas soltam-se em cima."""
    def casca(f, s):
        x = f.x - 128
        onda = 0.55 + 0.45 * np.sin(x * 0.12 + 2.2 * np.sin(s * 1.3)) * np.sin(x * 0.05 - s * 2.9 + 1)
        return 1.5 * liga(38, 16, np.abs(x)) * liga(15, 4, np.abs(f.y - 335)) * (0.35 + onda)
    return _lume(casca, 0, 3.4, 0.05, 0.0125, 0.10, 1)


def corpo() -> list:
    """O lume agarra-se a um vulto de pé: nasce dos lados e dos ombros, e deixa o meio quase limpo."""
    chao, alto = 340, 185
    def casca(f, s):
        meia = 25 + 17 * liga(chao - alto, chao, f.y)  # a saia abre em baixo
        x = f.x - 128
        d = np.abs(x) - meia
        dentro = liga(chao - alto - 6, chao - alto + 14, f.y) * liga(chao + 2, chao - 8, f.y)
        c = np.exp(-((d / 7.0) ** 2)) * dentro
        c = np.maximum(c, 0.6 * np.exp(-(((f.y - (chao - 14 - 5 * np.sin(x * 0.09 + s))) / 8) ** 2)) * liga(6, -14, d))
        c = c * liga(chao + 4, chao - 26, f.y)
        lado = np.sign(x)
        manchas = np.sin(f.y * 0.052 + s * 2.4 + lado * 1.7) * np.sin(f.y * 0.027 - s * 1.1 + lado * 2.3) + 0.35 * np.sin(x * 0.13 + s * 3)
        return 1.35 * c * liga(-0.15, 0.55, manchas)
    return _lume(casca, 0, 2.6, 0.045, 0.024, 0.10, 1)


def _grao(n: int):
    """Ruído que come o fumo: sobe devagar e entorta-se."""
    a, b, c = (gaussian_filter(acaso.standard_normal((n, n)), s, mode="wrap") for s in (2.6, 7, 7))
    a, b, c = a / a.std(), b / b.std(), c / c.std()
    a = a + 0.8 * b
    y, x = np.mgrid[0:n, 0:n].astype(float)
    return lambda t: np.clip(0.5 + 0.3 * map_coordinates(a, [y + t + 3 * b, x + 3 * c], order=1, mode="grid-wrap"), 0, 1)


class Bolas:
    """Fumo e rebentamento: centenas de rolos num espaço de três lados, levados por um vento que se enrola; pinta-se de trás para a frente."""

    def __init__(self, n: int, lado: int, semente: int):
        r = np.random.default_rng(semente)
        self.r, self.n, self.lado = r, n, lado
        d = r.standard_normal((n, 3))
        self.rumo = d / np.linalg.norm(d, axis=1)[:, None]
        self.p = np.zeros((n, 3))
        self.fases = r.uniform(0, 6.28, (6, 3))
        self.sorte = r.uniform(0, 1, n)
        self.y, self.x = np.mgrid[0:lado, 0:lado] / lado * 2 - 1

    def vento(self, forca: float, miudo: float) -> np.ndarray:
        p = self.p * miudo
        q = self.fases
        return forca * np.stack([np.sin(p[:, 1] * 2.1 + q[0, 0]) + 0.6 * np.sin(p[:, 2] * 4.3 + q[1, 0]), np.sin(p[:, 2] * 2.3 + q[0, 1]) + 0.6 * np.sin(p[:, 0] * 3.9 + q[1, 1]), np.sin(p[:, 0] * 1.9 + q[0, 2]) + 0.6 * np.sin(p[:, 1] * 4.1 + q[1, 2])], 1)

    def pinta(self, raio: np.ndarray, valor: np.ndarray, cobre: np.ndarray, luz: float) -> np.ndarray:
        """Cada rolo é uma bola: com `luz`, a cara de cima é clara e a de baixo escura."""
        cor = np.zeros((self.lado, self.lado))
        tapa = np.zeros((self.lado, self.lado))
        for i in np.argsort(self.p[:, 2]):
            if cobre[i] <= 0.004:
                continue
            dx, dy = (self.x - self.p[i, 0]) / raio[i], (self.y - self.p[i, 1]) / raio[i]
            d2 = dx * dx + dy * dy
            a = cobre[i] * np.clip(1 - d2, 0, 1) ** 1.3
            claro = valor[i] * (1 - luz * 0.5 * (dy * 0.8 + dx * 0.45 + 0.5))
            cor = cor * (1 - a) + claro * a
            tapa = tapa * (1 - a) + a
        return cor, tapa


def fumo() -> list:
    """Cinzento guardado já com luz: 0 = nada, e daí até 1 o claro do rolo vezes o que tapa."""
    b = Bolas(150, 128, 5)
    b.p = b.rumo * (b.sorte[:, None] ** 0.5) * [0.3, 0.26, 0.3] + [0, 0.4, 0]
    tam = 0.07 + 0.15 * b.r.uniform(0, 1, b.n) ** 2
    grao = _grao(128)
    quadros = []
    borda = beira(128, 128, 0.1)
    for i in range(64):
        k = i / 63
        b.p += b.vento(0.0062, 2.6) + [0, -0.0125 * (1 - 0.5 * k), 0] + b.rumo * 0.0062 * (1 - k)
        cobre = 0.5 * liga(-0.1, 0.12, k) * np.clip(1.15 - k * (0.8 + 0.7 * b.sorte), 0, 1) ** 1.2
        cor, tapa = b.pinta(tam * (0.75 + 0.95 * k), np.ones(b.n) * 0.98, cobre, 1.0)
        quadros.append(np.clip(cor * (1 - 0.92 * liga(0.5, 1.25, grao(i * 0.55) + 0.7 * k - 0.45 * tapa)), 0, 1) * borda)
    return quadros


def rebenta() -> list:
    """Bola de fogo vista de lado: abre depressa, enrola-se e apaga-se por buracos."""
    b = Bolas(230, 128, 9)
    vel = (0.35 + 0.65 * b.sorte) * np.where(np.arange(b.n) % 9 == 0, 1.25, 1.0)
    tam = 0.10 + 0.13 * b.r.uniform(0, 1, b.n)
    b.p = b.rumo * 0.03 + [0, 0.12, 0]
    grao = _grao(128)
    quadros = []
    borda = beira(128, 128, 0.08)
    for i in range(64):
        k = i / 63
        b.p += b.rumo * vel[:, None] * 0.11 * np.exp(-i / 6.5) + b.vento(0.0035, 2.6) * liga(0.02, 0.3, k) + [0, -0.0035, 0]
        calor = np.clip(1.12 - k * (0.75 + 1.1 * b.sorte) - 0.12 * vel, 0, 1)
        raio = tam * (0.6 + 1.1 * (1 - np.exp(-i / 9)) - 0.55 * k)
        cor, tapa = b.pinta(np.maximum(raio, 0.02), calor, np.clip(calor * 3.0, 0, 0.8), 0.55)
        cor = np.clip(cor * 1.1 - (0.3 + 0.55 * k) * grao(i * 0.4), 0, 1)
        quadros.append(np.clip(gaussian_filter(cor, 0.5), 0, 1) * borda)
    return quadros


def ramos(n: int, granulado: float, corte: float, semente: int, cristal: float = 0.0, lado: int = 512, traco: float = 5.0) -> np.ndarray:
    """Do centro a cada ponto pelo caminho mais fácil: os caminhos juntam-se e fazem ramos, como a geada e as rachas."""
    r = np.random.default_rng(semente)
    custo = np.exp(granulado * r.standard_normal((n, n)))
    ids = np.arange(n * n).reshape(n, n)
    de, para, w = [], [], []
    for dy, dx in [(0, 1), (1, 0), (1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1)]:
        a = ids[: n - dy, max(0, -dx) : n - max(0, dx)]
        b = ids[dy:, max(0, dx) : n + min(0, dx) if dx < 0 else n]
        c = (custo.ravel()[a] + custo.ravel()[b]) * np.hypot(dx, dy) / 2
        if cristal:  # a geada prefere certos rumos: fica com ar de feto
            ang = np.arctan2(dy, dx)
            c = c * (1 + cristal * np.sin(3 * ang) ** 2)
        de.append(a.ravel()), para.append(b.ravel()), w.append(c.ravel())
    g = coo_matrix((np.concatenate(w), (np.concatenate(de), np.concatenate(para))), (n * n, n * n)).tocsr()
    dist, antes = dijkstra(g, directed=False, indices=n // 2 * n + n // 2, return_predecessors=True)
    fluxo = np.ones(n * n)
    for i in np.argsort(-dist):
        if antes[i] >= 0:
            fluxo[antes[i]] += fluxo[i]
    forca = liga(corte, corte + 0.42, np.log(fluxo) / np.log(n * n))
    grande = 3 * lado
    im = Image.new("L", (grande, grande))
    d = ImageDraw.Draw(im)
    treme = r.uniform(-0.45, 0.45, (n * n, 2))  # sem isto os ramos seguem a quadrícula
    em = (np.stack([np.arange(n * n) % n, np.arange(n * n) // n], 1) + 0.5 + treme) * grande / n
    for i in np.argsort(forca):
        if forca[i] > 0.02 and antes[i] >= 0:
            d.line([tuple(em[antes[i]]), tuple(em[i])], fill=int(70 + 185 * forca[i]), width=max(1, round(traco * 3 * forca[i])))
    return np.asarray(im.resize((lado, lado), Image.LANCZOS)) / 255.0


def marcas() -> np.ndarray:
    n = 512
    y, x = (np.mgrid[0:n, 0:n] - n / 2) / (n / 2)
    r = np.hypot(x, y)
    fora = liga(1.0, 0.86, r)
    ruido = lambda s: (lambda q: (q - q.mean()) / q.std())(gaussian_filter(acaso.standard_normal((n, n)), s, mode="wrap"))
    # ramos grossos que se veem de longe, e finos entre eles
    fino = np.maximum(0.85 * ramos(120, 0.75, 0.10, 3, 0.7, n, 3.0), 0.55 * ramos(300, 0.75, 0.12, 4, 0.7, n, 2.0))
    geada = np.maximum(gaussian_filter(fino, 0.6), 0.35 * gaussian_filter(fino, 4.0))
    geada = np.clip(geada * 1.25 + 0.05 * ruido(1.0) * liga(0.0, 0.4, gaussian_filter(fino, 6)), 0, 1) * fora
    racha = ramos(150, 1.0, 0.36, 11, 0.0, n, 7.0)
    racha = np.clip(gaussian_filter(racha, 0.7) * 1.2, 0, 1) * fora
    m = 0.5 + 0.22 * ruido(3) + 0.2 * ruido(12)
    queimado = np.clip(liga(1.0, 0.45, r + 0.16 * ruido(9) + 0.07 * ruido(3)) * (0.62 + 0.38 * np.clip(m, 0, 1)), 0, 1) * fora
    v1, v2 = ruido(11), ruido(5)
    veio = np.clip(liga(0.16, 0.0, np.abs(v1)) * liga(-0.6, 0.8, v2) + 0.8 * liga(0.12, 0.0, np.abs(v2)) * liga(0.2, 1.2, v1), 0, 1)
    return np.block([[geada, racha], [queimado, veio]])


def nevoa() -> np.ndarray:
    """Névoa que emenda: manchas moles com fiapos."""
    n = 1024
    k = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None, :]) * n
    def r(de, ate, q):
        s = np.fft.ifft2(np.fft.fft2(acaso.standard_normal((n, n))) * np.where((k >= de) & (k <= ate), 1 / np.maximum(k, 1) ** q, 0)).real
        return s / s.std()
    a, b, c = r(3, 160, 1.7), r(3, 24, 1.5), r(3, 24, 1.5)
    y, x = np.mgrid[0:n, 0:n].astype(float)
    a = map_coordinates(a, [y + b * 26, x + c * 26], order=1, mode="grid-wrap")
    return liga(-1.7, 2.1, a)


def grava(nome: str, canais: list) -> None:
    PASTA.mkdir(parents=True, exist_ok=True)
    im = Image.fromarray((np.clip(np.dstack(canais), 0, 1) * 255 + 0.5).astype(np.uint8))
    im.save(PASTA / (nome + ".png"), optimize=True)
    print(nome, im.size, (PASTA / (nome + ".png")).stat().st_size // 1024, "KB")


if __name__ == "__main__":
    quais = sys.argv[1:] or ["fogo", "marcas"]
    if "fogo" in quais:
        grava("fogo", [folha(chama(), 8, 256, 128), folha(fumo(), 8, 128, 128), folha(rebenta(), 8, 128, 128)])
    if "marcas" in quais:
        grava("marcas", [folha(corpo(), 8, 256, 128), marcas(), nevoa()])
