"""Monta proposta_N.png (acabadas) e folha.jpg a partir das fotografias da pasta de trabalho."""
import os
import pathlib
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from cena import acabar

NOMES = {1: "O Cavaleiro sem Cavalo", 2: "A Companhia às Costas", 3: "A Última Guarda"}
FUNDO, CLARO, LARANJA = "#15171D", "#F1EEE4", "#FF6A4A"


def letra(t):
    for p in ("liberation/LiberationSans-Bold.ttf", "dejavu/DejaVuSans-Bold.ttf"):
        q = pathlib.Path("/usr/share/fonts/truetype") / p
        if q.exists():
            return ImageFont.truetype(str(q), t)
    return ImageFont.load_default(t)


def _acaba(orig, dest, **k):
    shutil.copy(orig, dest)
    acabar(dest, **k)
    return Image.open(dest).convert("RGB")


def grava(im, dest, teto=2.95e6, **k):
    """Grava com outro nome e só depois troca. PNG acima do teto: reduz as cores ao necessário."""
    dest = pathlib.Path(dest)
    tmp = dest.with_name("_" + dest.name)
    if dest.suffix == ".jpg":
        q = 93
        while True:
            im.save(tmp, quality=q, subsampling=0, optimize=True)
            if tmp.stat().st_size <= teto or q < 70:
                break
            q -= 3
    else:
        e = 1.0
        while True:
            x = im if e == 1 else im.resize((int(im.width * e), int(im.height * e)), Image.LANCZOS)
            x.save(tmp, optimize=True)
            if tmp.stat().st_size <= teto or e < .7:
                break
            e -= .05
    os.replace(tmp, dest)
    print("[folha]", dest.name, round(dest.stat().st_size / 1e6, 2), "MB", flush=True)


def recorta(im, larg, alt, cx=.5, cy=.5, zoom=1.0):
    w, h = im.size
    r = larg / alt
    lw = min(w, h * r) / zoom
    lh = lw / r
    x, y = np.clip(cx * w - lw / 2, 0, w - lw), np.clip(cy * h - lh / 2, 0, h - lh)
    return im.resize((larg, alt), Image.LANCZOS, box=(x, y, x + lw, y + lh))


def encaixa(im, larg, alt, folga=9):
    """A silhueta inteira, sem cortar armas, centrada no quadro."""
    x0, y0, x1, y1 = im.convert("L").point(lambda v: 255 * (v < 90)).getbbox()
    k = min(.38, (larg - 2 * folga) / (x1 - x0), (alt - 2 * folga) / (y1 - y0))         # teto: as três quase à mesma escala
    w, h = int((x1 - x0) * k), int((y1 - y0) * k)
    T = Image.new("RGB", (larg, alt), im.getpixel((3, 3)))
    T.paste(im.resize((w, h), Image.LANCZOS, box=(x0, y0, x1, y1)), ((larg - w) // 2, (alt - h) // 2))
    return T


def compor(trab, dest):
    trab, dest = pathlib.Path(trab), pathlib.Path(dest)
    LC, M, V = 1000, 36, 20
    A1, A2 = 1000, 900
    T = Image.new("RGB", (3 * LC + 4 * M, 168 + A1 + V + A2 + M))
    T.paste(FUNDO, (0, 0, *T.size))
    d = ImageDraw.Draw(T)
    for n in (1, 2, 3):
        ap = _acaba(trab / f"ap_{n}.png", trab / f"_ap{n}.png")
        grava(ap, dest / f"proposta_{n}.png")
        co = _acaba(trab / f"co_{n}.png", trab / f"_co{n}.png")
        jc, jf = (_acaba(trab / f"{q}_{n}.png", trab / f"_{q}{n}.png", vinheta=0) for q in ("jc", "jf"))
        x = M + (n - 1) * (LC + M)
        d.text((x, 20), str(n), font=letra(122), fill=LARANJA)
        d.text((x + 88, 66), NOMES[n], font=letra(68), fill=CLARO)
        y = 168
        T.paste(recorta(ap, LC, A1), (x, y))
        y += A1 + V
        l1 = 650
        T.paste(recorta(co, l1, A2, .525 if n == 2 else .5), (x, y))
        l2 = LC - l1 - V
        a = (A2 - 2 * V) // 3
        T.paste(recorta(jc, l2, a, .5, .475, 1.26), (x + l1 + V, y))
        T.paste(recorta(jf, l2, a, .5, .475, 1.26), (x + l1 + V, y + a + V))
        l3 = (l2 - V) // 2
        for k, q in enumerate(("sil", "silj")):
            T.paste(encaixa(Image.open(trab / f"{q}_{n}.png").convert("RGB"), l3, a), (x + l1 + V + k * (l3 + V), y + 2 * (a + V)))
    grava(T, dest / "folha.jpg")
