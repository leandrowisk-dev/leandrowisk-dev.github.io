"""Monta proposta_N.png (acabadas) e folha.png a partir das fotos de rascunho."""
import pathlib
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from cena import acabar

NOMES = {1: "Colosso de Costelas", 2: "Besta de Ossos", 3: "Rei dos Mortos"}
FUNDO, CLARO, FRACO, BEGE = "#15171D", "#F1EEE4", "#8C909B", "#E9E6DE"


def letra(t, forte=True):
    for p in ("liberation/LiberationSans-" + ("Bold" if forte else "Regular") + ".ttf", "dejavu/DejaVuSans" + ("-Bold" if forte else "") + ".ttf"):
        q = pathlib.Path("/usr/share/fonts/truetype") / p
        if q.exists():
            return ImageFont.truetype(str(q), t)
    return ImageFont.load_default(t)


def _acaba(orig, dest, **k):
    shutil.copy(orig, dest)
    acabar(dest, **k)
    return Image.open(dest).convert("RGB")


def grava(im, base, teto=2.95e6):
    """PNG se couber no teto; senão, JPG."""
    p = base.with_suffix(".png")
    im.save(p, optimize=True)
    if p.stat().st_size <= teto:
        base.with_suffix(".jpg").unlink(missing_ok=True)
        return p
    p.unlink()
    q = base.with_suffix(".jpg")
    for qual in (94, 91, 88, 85):
        im.save(q, quality=qual, subsampling=0, optimize=True)
        if q.stat().st_size <= teto:
            break
    return q


def recorta(im, larg, alt, cx=.5, cy=.5, zoom=1.0):
    w, h = im.size
    r = larg / alt
    lw = min(w, h * r) / zoom
    lh = lw / r
    x = np.clip(cx * w - lw / 2, 0, w - lw)
    y = np.clip(cy * h - lh / 2, 0, h - lh)
    return im.resize((larg, alt), Image.LANCZOS, box=(x, y, x + lw, y + lh))


def compor(trab, dest):
    trab, dest = pathlib.Path(trab), pathlib.Path(dest)
    LC, M = 1000, 36
    A_ap, A_v, A_s = 866, 488, 400
    H = 170 + A_ap + 24 + A_v + 24 + A_s + M
    T = Image.new("RGB", (3 * LC + 4 * M, H), FUNDO)
    d = ImageDraw.Draw(T)
    for n in (1, 2, 3):
        ap = _acaba(trab / f"ap_{n}.png", trab / f"_ap{n}.png")
        print("[folha]", grava(ap, dest / f"proposta_{n}").name)
        fr = _acaba(trab / f"fr_{n}.png", trab / f"_fr{n}.png", brilho=.45)
        jo = _acaba(trab / f"jo_{n}.png", trab / f"_jo{n}.png", brilho=.45, vinheta=0)
        x = M + (n - 1) * (LC + M)
        f1, f2 = letra(120), letra(66)
        d.text((x, 22), str(n), font=f1, fill="#5CFFD2")
        d.text((x + 92, 66), NOMES[n], font=f2, fill=CLARO)
        y = 170
        T.paste(recorta(ap, LC, A_ap, .5, 1.0), (x, y))
        y += A_ap + 24
        l2 = (LC - 24) // 2
        T.paste(recorta(fr, l2, A_v, .5, .5, 1.04), (x, y))
        T.paste(recorta(jo, l2, A_v, .5, .44, 1.32), (x + l2 + 24, y))
        y += A_v + 24
        for k, q in enumerate(("silf", "sil")):
            T.paste(recorta(Image.open(trab / f"{q}_{n}.png").convert("RGB"), l2, A_s, .5, .5, 1.0), (x + k * (l2 + 24), y))
    print("[folha]", grava(T, dest / "folha").name, T.size)
