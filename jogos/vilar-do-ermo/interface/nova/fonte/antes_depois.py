"""Cada tela nova ao lado da de hoje, no tamanho em que se vê no celular."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); V = sys.argv[1]
P = [("vale-luta/vilar-1.png", "1-luta.jpg", "Luta"), ("bolsa/1-comparar-lendario.png", "2-inventario.jpg", "Herói"), ("arvore/4-pira-aberta.png", "3-arvore.jpg", "Árvore"), ("mapa/1-mapa.png", "4-mapa.jpg", "Mapa")]
L, H, M = 844, 390, 16; im = Image.new("RGB", (2 * L + 3 * M, 40 + len(P) * (H + M)), (14, 12, 11)); d = ImageDraw.Draw(im); f = ImageFont.truetype(A + "/letras/AlegreyaSans-800.ttf", 26)
d.text((M, 6), "Hoje", font=f, fill=(185, 173, 151)); d.text((2 * M + L, 6), "Proposta", font=f, fill=(237, 227, 204))
for i, (a, b, _) in enumerate(P):
    for j, q in enumerate((V + "/" + a, A + "/../" + b)): im.paste(Image.open(q).convert("RGB").resize((L, H), Image.LANCZOS), (M + j * (L + M), 40 + i * (H + M)))
im.save(A + "/../antes-depois.jpg", quality=88)
