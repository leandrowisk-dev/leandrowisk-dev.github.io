"""Lume pintado por conta (numpy): ruído dobrado sobre si, a subir. Sai como luz (soma-se à imagem). python3 lume.py -> prova"""
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter, spline_filter


_G = {}
def _grade(sem, o):
    if (sem, o) not in _G:
        r = np.random.RandomState(sem)
        for i in range(8): _G[(sem, i)] = spline_filter(r.rand(64, 64), order=3, mode="grid-wrap")
    return _G[(sem, o)]


def ruido(x, y, sem=0, oit=5, ganho=.55):
    x, y = np.asarray(x, float), np.asarray(y, float); f = x.shape; x, y = np.atleast_1d(x), np.atleast_1d(y); s = np.zeros_like(x); a, t = 1., 0.
    for o in range(oit): s += a * map_coordinates(_grade(sem, o), [(y * 2**o) % 64, (x * 2**o) % 64], order=3, mode="grid-wrap", prefilter=False); t += a; a *= ganho
    return (s / t).reshape(f)


RAMPA = [(0, (0, 0, 0)), (.16, (.10, .004, .002)), (.38, (.55, .045, .008)), (.60, (.98, .22, .02)), (.80, (1., .55, .10)), (1., (1., .88, .48))]
def cor(d, rampa=RAMPA): d = np.clip(d, 0, 1); return np.stack([np.interp(d, [p for p, _ in rampa], [c[i] for _, c in rampa]) for i in range(3)], -1)


def lingua(u, v, sem=0, freq=3.2, rasga=1.0):
    """u = 0 na raiz e 1 na ponta; v = -1..1 de lado a lado. Devolve a densidade."""
    wx = ruido(v * 1.3 + 7, u * freq * .7 + 3, sem + 1, 4) - .5; wy = ruido(v * 1.3 + 31, u * freq * .7 + 17, sem + 2, 4) - .5
    n = ruido(v * 2.2 + wx * 2.6 + 11, u * freq + wy * 2.2, sem, 6, .6)
    corpo = np.clip(1 - np.abs(v + wx * .9 * u) ** 1.7, 0, 1) * np.clip(1.15 - np.clip(u, 0, 9) ** 1.25, 0, 1.2) * np.clip(u * 14 + .35, 0, 1)
    return np.where((u >= -.03) & (u < 1.25), np.clip(corpo * 1.5 - (1.0 - n) * (.35 + 1.35 * np.clip(u, 0, 1)) * rasga, 0, 1), 0)


def tela(n): y, x = np.mgrid[0:n, 0:n]; return (x + .5) / n * 2 - 1, 1 - (y + .5) / n * 2
def chama_solta(w, h, sem=0, larg=.80, forca=1.0):
    """Uma chama de pé, com ventre e ponta que lambe."""
    y, x = np.mgrid[0:h, 0:w]; u = 1.02 - (y + .5) / h * 1.04; k = np.clip(u, 0, 1); v = ((x + .5) / w * 2 - 1) + (ruido(k * 1.6 + 5, k * 0 + 5, sem + 9, 3) - .5) * 1.1 * k
    per = np.interp(k, [0, .06, .2, .36, .6, .82, 1], [.30, .62, .86, .80, .46, .20, .02]) * larg; n = ruido(v * 2.4 + 9, u * 1.5 + 3, sem, 5, .55); d = 1 - np.abs(v) / (per + 1e-3)
    d = np.clip(d * 1.25 + (n - .55) * 1.1 * (.35 + k), 0, 1) * np.where((u > 0) & (u < 1), 1, 0); return cor(d ** .8 * np.interp(k, [0, .15, .5, 1], [.72, .92, .84, .55]) * forca)


def soma(a, b): return 1 - (1 - a) * (1 - np.clip(b, 0, 1))
def halo(c, r=(4, 14, 34), w=(.35, .35, .30)): return np.clip(c + sum(gaussian_filter(c, (s, s, 0)) * k for s, k in zip(r, w)), 0, 1)
def fagulhas(n, k, zona, sem=0):
    r = np.random.RandomState(sem); c = np.zeros((n, n, 3))
    for _ in range(k):
        a, b = r.uniform(*zona[0]), r.uniform(*zona[1]); x, y = tela(n); s = r.uniform(.006, .014); an = r.uniform(.9, 2.2); dx, dy = x - a, y - b; p = dx * np.cos(an) + dy * np.sin(an); q = -dx * np.sin(an) + dy * np.cos(an); c += np.exp(-(p / (s * 3)) ** 2 - (q / s) ** 2)[..., None] * np.array([1., .55, .16])
    return np.clip(c, 0, 1)


def labareda(w, h, sem=0):
    """Fogo largo, de telhado ou fogueira: frente rasgada, línguas de altura desigual."""
    y, x = np.mgrid[0:h, 0:w]; k = 1 - (y + .5) / h; u = (x + .5) / w; dx = (ruido(u * 3 + 5, k * 2.6 + 5, sem, 5, .6) - .5) * .42 * k; v = u + dx; env = np.clip(1 - (2 * np.abs(v - .5)) ** 2.4, 0, 1); H = env * (.22 + 1.05 * ruido(v * w / h * 2.1 + 9, k * .35 + 4, sem + 1, 3, .7) ** 1.5 * 1.5)
    n = ruido(v * w / h * 4 + 3, k * 2.4 + 3, sem + 2, 5, .6); d = np.clip((H - k) / (H + .06) * 1.15 + (n - .5) * 1.25 * (.25 + k), 0, 1) * np.clip(env * 6, 0, 1) * np.clip((1 - k) * 8, 0, 1); b = .16 * (2 * np.abs(u - .5)) ** 2 + .05 * ruido(u * 9 + 3, u * 0 + 3, sem + 3, 3); d *= np.clip((k - b) / .07, 0, 1); return cor(d * np.interp(k, [0, .2, 1], [.92, .88, .66]))


def coroa_de_sol(n, r0=.50, sem=4):
    """O sol tapado: labaredas a sair de trás do disco."""
    x, y = tela(n); r = np.hypot(x, y); a = np.arctan2(y, x); k = np.clip((r - r0) / .52, 0, 1.2); cx, cy = np.cos(a), np.sin(a)
    f = ruido(cx * 2.6 + 9 - cy * k * .5, cy * 2.6 + 9 + cx * k * .5, sem, 6, .62); g = ruido(cx * 7 + 9 + k * 1.5, cy * 7 + 9 - k * 1.3, sem + 1, 5, .6)
    d = np.clip(1.45 * np.exp(-k * 3.0) + (f - .5) * 2.0 * np.sqrt(k) + (g - .5) * .9 * k ** .3 - k * .55, 0, 1) * (r > r0); b = np.exp(-((r - r0 - .008) / .014) ** 2); return np.clip(cor(d) + b[..., None] * np.array([1, .72, .34]), 0, 1)


def fumo(n, sem=2):
    """Nuvem de zimbro: fumo iluminado por cima, com brasa por baixo. Devolve (cor, alfa)."""
    x, y = tela(n); d = np.zeros((n, n)); r = np.random.RandomState(sem)
    wx = (ruido(x * 1.6 + 8, y * 1.6 + 8, 21, 6, .6) - .5) * .55; wy = (ruido(x * 1.6 + 28, y * 1.6 + 18, 22, 6, .6) - .5) * .55; luz_ = np.zeros((n, n)); X, Y = x + wx, y + wy
    for cx, cy, ra in [(0, .30, .42), (-.42, .10, .38), (.44, .12, .40), (-.18, -.22, .42), (.24, -.24, .40), (-.62, -.24, .26), (.66, -.26, .26), (.12, .56, .26)]:
        h = np.sqrt(np.clip(1 - ((X - cx) ** 2 + (Y - cy) ** 2) / ra ** 2, 0, 1)); frente = h * ra + .1 * cx; nx, ny = (X - cx) / ra, (Y - cy) / ra; l = np.clip(-.55 * nx + .70 * ny + .45 * h, 0, 1); m = frente > d; luz_ = np.where(m & (h > 0), l, luz_); d = np.maximum(d, frente)
    al = np.clip(d * 5.5, 0, 1); det = ruido(x * 5 + 3, y * 5 + 3, 30, 5, .6); luz_ = gaussian_filter(luz_, n / 90) * (.62 + .75 * det); br = np.exp(-((x / .75) ** 2 + ((y + .30) / .34) ** 2)) * np.clip((ruido(x * 3 + 4, y * 3 + 4, 33, 6, .65) - .36) * 3, 0, 1)
    return np.clip(luz_[..., None] * np.array([.66, .56, .50]) + .025 + br[..., None] * np.array([1.0, .22, .03]), 0, 1), al * np.clip(.80 + det * .4, 0, 1)


def icones(pasta):
    """Os cinco ícones da Bruxa do Fogo que são só lume; o da varinha leva a chama por cima do render."""
    from PIL import Image; n = 512; x, y = tela(n); f = np.exp(-(np.hypot(x, y) / .62) ** 2)[..., None] * np.array([.30, .040, .012]) * (.5 + ruido(x * 1.5 + 5, y * 1.5 + 5, 50)[..., None]); V = {}
    r = np.hypot(x + 1.0, y + 1.0); a = np.degrees(np.arctan2(y + 1.0, x + 1.0)); V["fogo_lingua"] = soma(soma(f, halo(cor(lingua(r / 2.55, (a - 45) / 40, 3, 4.6, .82) * 1.22), (6, 22, 60))), fagulhas(n, 26, ((-.1, .9), (-.1, .9)), 1))
    c = coroa_de_sol(n); V["fogo_sem_sol"] = soma(f * (np.hypot(x, y) > .5)[..., None], halo(c, (6, 22, 60), (.3, .3, .35)))
    s, al = fumo(n); V["fogo_nuvem"] = soma(f * (1 - al[..., None]) + s * al[..., None], fagulhas(n, 16, ((-.6, .6), (-.6, .3)), 5) * .8)
    # cerca: um círculo de labaredas, as de trás primeiro
    im = f.copy() * .6; el = np.exp(-(((x / .82) ** 2 + ((y + .42) / .34) ** 2 - .8) / .55) ** 2)[..., None]; im = soma(im, el * np.array([.42, .07, .012]))
    for k, g in enumerate(sorted(np.linspace(0, 2 * np.pi, 14)[:-1], key=lambda g: -np.sin(g))):
        px, py = .76 * np.cos(g), -.42 + .30 * np.sin(g); h = int(n * (.40 - .08 * np.sin(g)) * (.85 + .3 * np.random.RandomState(k).rand())); w = int(h * .52); ch = chama_solta(w, h, k); X0 = int((px + 1) / 2 * n - w / 2); Y0 = int((1 - py) / 2 * n - h); sx, sy = max(0, -X0), max(0, -Y0); al = ch.max(-1, keepdims=True)[sy:, sx:]
        z = im[Y0 + sy:Y0 + h, X0 + sx:X0 + w]; al, ch = al[:z.shape[0], :z.shape[1]], ch[sy:, sx:][:z.shape[0], :z.shape[1]]; z[:] = z * (1 - al) + ch
    V["fogo_cerca"] = soma(im, (halo(im) - im) * .8)
    for k, v in V.items(): Image.fromarray((np.clip(v, 0, 1) * 255).astype("uint8")).resize((256, 256), 1).save(f"{pasta}/{k}.png")
    for j in range(6): c = chama_solta(120, 200, 20 + j); a = c.max(-1); Image.fromarray((np.dstack([c / (a[..., None] + 1e-4), a]).clip(0, 1) * 255).astype("uint8"), "RGBA").save(f"{pasta}/../classe/lume{j}.png")


def ponta_acesa(arq, x, y, alt, gira):
    """Põe uma chama na ponta da varinha já renderizada."""
    from PIL import Image; b = Image.open(arq).convert("RGB"); w = int(alt * .60); c = Image.fromarray((chama_solta(w * 4, alt * 4, 31).clip(0, 1) * 255).astype("uint8")).rotate(gira, expand=True, resample=3).resize((int(w * 1.9), int(alt * 1.25)), 1)
    t = Image.new("RGB", b.size); t.paste(c, (x - c.width // 2, y - c.height + 14)); a, l = np.asarray(b, float) / 255, np.asarray(t, float) / 255; al = l.max(-1, keepdims=True); Image.fromarray((soma(a * (1 - al * .8) + l * .95, (halo(l) - l) * .9).clip(0, 1) * 255).astype("uint8")).save(arq)


if __name__ == "__main__": import sys; icones(sys.argv[1])
