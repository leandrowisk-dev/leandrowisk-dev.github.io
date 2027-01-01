"""O ícone do aplicativo: o lacre vermelho das fortalezas na madeira da porta. É de todas as classes.
    python3 jogos/vilar-do-ermo/interface/fonte/icone.py"""
import pathlib
from PIL import Image, ImageChops, ImageDraw, ImageEnhance

AQUI = pathlib.Path(__file__).resolve().parents[1]
SAI = AQUI.parent / "projeto/icone"
lacre = Image.open(AQUI / "pecas/mapa/lacre_por_vencer.png").convert("RGBA")
print("lacre", lacre.size, lacre.getbbox())
madeira = Image.open(AQUI.parent / "projeto/interface/pecas/porta.jpg").convert("RGB")
fundo = ImageEnhance.Brightness(madeira.crop((150, 230, 430, 510)).resize((432, 432), Image.LANCZOS)).enhance(1.25)
r, g = lacre.split()[0], lacre.split()[1]
cera = ImageChops.subtract(r, g).point(lambda v: 255 if v > 45 else 0)  # só a cera: a sombra não é vermelha
x0, y0, x1, y1 = cera.getbbox()
lado = 268  # o Android recorta o desenho num círculo: o que importa cabe nos 66% do meio
e = lado / max(x1 - x0, y1 - y0)
grande = lacre.resize((round(lacre.width * e), round(lacre.height * e)), Image.LANCZOS)
frente = Image.new("RGBA", (432, 432))
frente.paste(grande, (round(216 - (x0 + x1) / 2 * e), round(216 - (y0 + y1) / 2 * e)))
SAI.mkdir(exist_ok=True)
fundo.save(SAI / "fundo.png")
frente.save(SAI / "frente.png")
junto = fundo.convert("RGBA")
junto.alpha_composite(frente)
canto = Image.new("L", (1728, 1728))
ImageDraw.Draw(canto).rounded_rectangle((260, 260, 1467, 1467), 260, fill=255)
junto.putalpha(canto.resize((432, 432), Image.LANCZOS))
junto.crop((65, 65, 367, 367)).resize((192, 192), Image.LANCZOS).save(SAI / "icone.png")
