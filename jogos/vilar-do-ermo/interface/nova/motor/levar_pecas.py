"""Das fotografias de r3d.js (pasta dada) para interface/pecas/item (192, a casa) e interface/pecas/grande (320, a que se vê ao tocar).
A lista das fotografias é pecas_de_vestir.py. python3 motor/levar_pecas.py <pasta>"""
from PIL import Image, ImageChops, ImageDraw, ImageFilter; import sys
from pathlib import Path
P = Path(__file__).resolve().parents[2] / "pecas"; (P / "grande").mkdir(exist_ok=True)
for f in sorted((P / "item").glob("*.png")):
    o = Path(sys.argv[1]) / f.name
    if not o.exists():
        if not (P / "grande" / f.name).exists(): Image.open(f).convert("RGBA").resize((320, 320), Image.LANCZOS).save(P / "grande" / f.name)
        continue
    im = Image.open(o).convert("RGBA"); arma = f.stem.startswith("arma")      # a arma é um pormenor: o cabo sai da fotografia
    if not arma: im = im.crop(im.getbbox())
    l = max(im.size); k = l if arma else int(l * 1.08); q = Image.new("RGBA", (k, k)); q.paste(im, ((k - im.width) // 2, (k - im.height) // 2))
    if arma:  # o cabo cortado apaga-se, não acaba a direito
        m = Image.new("L", (k, k)); ImageDraw.Draw(m).rounded_rectangle((k * .07, k * .07, k * .93, k * .93), k * .2, fill=255); q.putalpha(ImageChops.multiply(q.getchannel("A"), m.filter(ImageFilter.GaussianBlur(k * .045))))
    q.resize((192, 192), Image.LANCZOS).save(f, optimize=True); q.resize((320, 320), Image.LANCZOS).save(P / "grande" / f.name, optimize=True)
