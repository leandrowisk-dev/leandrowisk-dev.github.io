"""Leva os renders de telas.py, cripta.py e pecas.py para interface/pecas: python3 motor/levar_telas.py"""
from levar import *
import numpy as np
S = Image.open
def cor(im, k, tinta=(1, 1, 1)):
    a = im.getchannel("A"); m = np.asarray(im.convert("RGB")).astype(float) * k * np.array(tinta); o = Image.fromarray(np.clip(m, 0, 255).astype("uint8")).convert("RGBA"); o.putalpha(a); return o
def lume(im, tom, forca, larg):
    """Luz por dentro, a partir da beira."""
    a = im.getchannel("A"); d = ImageChops.subtract(a, a.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(larg))).point(lambda v: int(v * forca)); c = Image.new("RGBA", im.size, tom + (255,)); c.putalpha(ImageChops.multiply(d, a)); o = im.copy(); o.alpha_composite(c); o.putalpha(a); return o
# ferro dos botões
c = ler("chapa"); arr = np.asarray(c.convert("RGB")).astype(float); H, W = arr.shape[:2]; y, x = np.mgrid[0:H, 0:W]
meio = np.clip(1 - np.maximum(np.abs(x / W * 2 - 1) ** 6, np.abs(y / H * 2 - 1) ** 5), 0, 1)[..., None]; escuro = Image.fromarray(np.clip(arr * (1 - .52 * meio), 0, 255).astype("uint8")).convert("RGBA"); escuro.putalpha(c.getchannel("A"))
for n, im in (("normal", cor(escuro, 1.15)), ("tocada", cor(escuro, 1.9)), ("fechada", cor(escuro, .55)), ("viva", lume(cor(escuro, 1.1, (.75, 1.1, 1.0)), (70, 235, 180), .75, 14)), ("escolhida", lume(cor(escuro, 1.25), (255, 205, 140), .95, 9))):
    guarda(sombra(im, 2, 3).resize((300, 180), Image.LANCZOS), "laje/" + n)
for n, l in (("grossa", 320), ("fina", 240), ("fio", 160)): guarda(sombra(cor(ler("moldura_" + n), 1.5), 0, 3, .6).resize((l * 3 // 4,) * 2, Image.LANCZOS), "moldura/" + n)
# lacre
b = S(T / "botao.png").convert("RGBA"); f = S(T / "botao_fechado.png").convert("RGBA")
for n, im in (("normal", cor(b, 1.0)), ("tocada", cor(b, 1.35)), ("fechada", cor(f, 1.0))): guarda(sombra(im, 4, 6).resize((600, 174), Image.LANCZOS), "botao/principal_" + n)
# bolsos
guarda(ler("bolso"), "casa/fundo"); lado = 200
def quadro(tom, beira, forca):
    im = Image.new("RGBA", (lado * 2,) * 2); d = ImageDraw.Draw(im); d.rounded_rectangle((18, 18, lado * 2 - 19, lado * 2 - 19), 26, outline=tom + (255,), width=beira); g = im.filter(ImageFilter.GaussianBlur(16)); g.putalpha(g.getchannel("A").point(lambda v: min(255, int(v * forca)))); g.alpha_composite(im); m = Image.new("L", im.size); ImageDraw.Draw(m).rounded_rectangle((10, 10, lado * 2 - 11, lado * 2 - 11), 30, fill=255); g.putalpha(ImageChops.multiply(g.getchannel("A"), m)); return g.resize((lado, lado), Image.LANCZOS)
for n, tom, b_, fo in (("comum", (150, 145, 135), 2, .5), ("magico", (111, 168, 255), 4, 1.6), ("raro", (255, 216, 74), 4, 1.6), ("lendario", (255, 138, 42), 5, 2.0)): guarda(quadro(tom, b_, fo), "casa/" + n)
guarda(Image.new("RGBA", (lado, lado)), "casa/vazia")
def escolhida(cantos):
    im = Image.new("RGBA", (480, 480)); d = ImageDraw.Draw(im); t = (255, 222, 168, 255)
    if cantos:
        for x in (0, 1):
            for y in (0, 1):
                a, b_ = (44 if x == 0 else 436), (44 if y == 0 else 436); s, u = (1 if x == 0 else -1), (1 if y == 0 else -1)
                d.line((a, b_ + u * 100, a, b_, a + s * 100, b_), fill=t, width=16, joint="curve"); d.ellipse((a - 8, b_ - 8, a + 8, b_ + 8), fill=t)
    else: d.rounded_rectangle((34, 34, 446, 446), 50, outline=t, width=13)
    g = im.filter(ImageFilter.GaussianBlur(14)); g = cor(g, 1.0, (1, .72, .35)); g.putalpha(g.getchannel("A").point(lambda v: min(255, int(v * 1.7)))); g.alpha_composite(im); return g.resize((240, 240), Image.LANCZOS)
guarda(escolhida(False), "casa/escolhida"); guarda(escolhida(True), "casa/cantos")
im = Image.new("RGBA", (640, 8)); d = ImageDraw.Draw(im); [d.point((x, y), (190, 160, 105, int(230 * (1 - abs(x / 320 - 1)) ** .8))) for x in range(640) for y in (3, 4)]; guarda(im, "moldura/fio_divisor")
im = Image.new("RGBA", (256, 256)); d = ImageDraw.Draw(im); [d.rounded_rectangle((30, 52 + i * 58, 30 + l, 76 + i * 58), 11, fill="white") for i, l in enumerate((196, 144, 92))]; guarda(im.resize((64, 64), Image.LANCZOS), "simbolo/ordenar")
# fundos
def jpg(im, n, q=84): im.convert("RGB").save(P / "fundo" / f"{n}.jpg", quality=q, optimize=True)
jpg(S(T / "cripta_vazia.png").resize((1600, 900), Image.LANCZOS), "cripta", 86)
p = S(T / "motor/parede.png").convert("RGB").resize((1280, 720), Image.LANCZOS); jpg(ImageEnhance.Brightness(p).enhance(float(os.environ.get("PAREDE", .6))), "veludo", 80)
r = np.random.default_rng(3); n = np.asarray(Image.fromarray((r.random((98, 60)) * 255).astype("uint8")).resize((480, 780), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5))).astype(float) / 255; g = r.random((780, 480)); c = np.stack([(12 + 9 * n + 4 * g) * k for k in (1.05, .98, .92)], -1); jpg(Image.fromarray(c.astype("uint8")), "chapa", 80)
for n in ("bolsa_6x4", "bolsa_8x3"): guarda(cor(ler(n), 1.5), "fundo/" + n)
guarda(sombra(cor(ler("ogiva"), 1.5), 3, 6), "moldura/amendoa")
print("OK telas")
