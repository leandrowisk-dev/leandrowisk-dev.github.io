"""A tira de pergaminho claro onde o mapa escreve os nomes: python3 interface/fonte/cartela.py. Desenha-se em três fatias (o jogo estica o meio)."""
import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
L, A, S = 300, 52, 3
g = np.random.default_rng(7)
def ruido(w, h, passo, pontas=0):
    im = Image.fromarray((g.random((max(h // passo, 2), max(w // passo, 2))) * 255).astype('uint8')).resize((w, h), Image.BICUBIC)
    return np.asarray(im, float) / 255
w, h = L * S, A * S
fibra = ruido(w, h, 60) * .5 + ruido(w, h, 14) * .3 + ruido(w, h, 3) * .2
y, x = np.mgrid[0:h, 0:w].astype(float)
def beira(n, forca): return np.interp(np.arange(n), np.linspace(0, n, n // 16), g.random(n // 16)) * forca
topo, baixo = 12 + beira(w, 7), 18 + beira(w, 8)
esq, dir_ = 12 + beira(h, 16), 14 + beira(h, 16)
d = np.minimum.reduce([y - topo[None], h - baixo[None] - y, x - esq[:, None], w - dir_[:, None] - x])
a = np.clip(d + .5, 0, 1)
claro = np.array([238, 219, 172.]); escuro = np.array([116, 70, 30.])
t = np.clip(d / 16, 0, 1) ** .6
cor = escuro + (claro - escuro) * t[..., None]
cor *= (.90 + fibra * .16)[..., None]
im = Image.fromarray(np.dstack([np.clip(cor, 0, 255), a * 255]).astype('uint8'), 'RGBA')
s = Image.new('RGBA', (w, h), (12, 5, 2, 0)); s.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .8)))
f = Image.new('RGBA', (w, h), (12, 5, 2, 0)); f.paste(s, (3, 7)); f.alpha_composite(im)
f.resize((L, A), Image.LANCZOS).save(Path(__file__).parents[1] / 'pecas/mapa/cartela.png')
