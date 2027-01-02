"""Folha para telemóvel com os três formatos de capa. Rodar: python3 folha_capas.py <pasta dos desenhos das capas> <jogo.png da capa antiga>"""
import pathlib
import sys
import textwrap

import homem  # noqa: F401  (põe os caminhos)
import folha
from PIL import Image, ImageDraw

AQUI = pathlib.Path(__file__).resolve().parent
FRASES = [("a", "Curta", "Ela assenta nos dois ombros, acaba a meio da coxa e deixa as pernas à vista."),
          ("b", "Estreita e comprida", "Ela deixa os braços livres e desce em duas abas iguais, que balançam quando ele anda."),
          ("c", "Em camadas", "É uma capa curta com três tiras de couro por baixo, pontudas como folhas.")]
L, M = 900, 30


def parte(trab, c, nome, frase):
    g = Image.open(AQUI / f"capa_{c}.png").convert("RGB")
    w, h = g.size
    g = g.crop((int(.14 * w), int(.06 * h), int(.89 * w), int(.97 * h)))
    g = g.resize((L, round(L * g.height / g.width)), Image.LANCZOS)
    q = folha.recorta(Image.open(trab / f"{c}_jogo.png").convert("RGB"), L, 800, .5, .46, 1.12)
    linhas = textwrap.wrap(frase, 40)
    T = Image.new("RGB", (L, 96 + g.height + 60 + 50 * len(linhas) + q.height + 50), folha.FUNDO)
    d = ImageDraw.Draw(T)
    d.text((M, 24), f"{c.upper()}. {nome}", font=folha.letra(48), fill=folha.CLARO)
    T.paste(g, (0, 96))
    y = 96 + g.height + 30
    for li in linhas:
        d.text((M, y), li, font=folha.letra(38), fill=folha.CLARO)
        y += 50
    y += 30
    T.paste(q, (0, y))
    d.text((M, y + 18), "No jogo, de costas", font=folha.letra(30), fill=folha.CLARO)
    return T


def antiga(jogo):
    q = folha.recorta(Image.open(jogo).convert("RGB"), 560, 560, .5, .46, 1.12)
    T = Image.new("RGB", (L, 90 + q.height + 40), folha.FUNDO)
    ImageDraw.Draw(T).text((M, 24), "A capa antiga, para comparar", font=folha.letra(38), fill=folha.CLARO)
    T.paste(q, ((L - q.width) // 2, 90))
    return T


def main():
    partes = [parte(pathlib.Path(sys.argv[1]), *f) for f in FRASES] + [antiga(sys.argv[2])]
    T = Image.new("RGB", (L, sum(p.height for p in partes)), folha.FUNDO)
    y = 0
    for p in partes:
        T.paste(p, (0, y))
        y += p.height
    folha.grava(T, AQUI / "folha_capas.jpg", 2.6e6)


if __name__ == "__main__":
    main()
