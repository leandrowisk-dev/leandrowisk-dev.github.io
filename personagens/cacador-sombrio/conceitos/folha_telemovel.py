"""Folha para telemóvel com as três propostas do Caçador. Rodar: python3 folha_telemovel.py <pasta com as subpastas 1, 2 e 3 das fotografias>"""
import pathlib
import sys
import textwrap

import homem  # noqa: F401  (põe os caminhos)
import folha
from PIL import Image, ImageDraw

AQUI = pathlib.Path(__file__).resolve().parent
FRASES = [("1", "A Capa da Lua Nova", "Ele usa uma capa de couro com uma marca de luar aberta nas costas."),
          ("2", "A Galhada", "Ele leva no ombro um chifre de cervo com as pontas acesas de luar."),
          ("3", "A Casca de Teixo", "Ele veste uma armadura feita da casca das árvores que marcou.")]
L, M = 900, 30


def parte(raiz, n, nome, frase):
    g = Image.open(AQUI / f"proposta_{n}.png").convert("RGB")
    g = g.resize((L, round(L * g.height / g.width)), Image.LANCZOS)
    quadros = [(folha.recorta(Image.open(raiz / n / "jogo.png").convert("RGB"), L, 800, .5, .46, 1.12), "No jogo, de costas")]
    if n == "1":
        quadros.append((folha.recorta(Image.open(raiz / n / "capuz.png").convert("RGB"), 560, 620, .5, .35), "Com o capuz abaixado"))
    linhas = textwrap.wrap(frase, 40)
    T = Image.new("RGB", (L, 96 + g.height + 60 + 50 * len(linhas) + sum(q.height + 24 for q, _ in quadros) + 26), folha.FUNDO)
    d = ImageDraw.Draw(T)
    d.text((M, 24), f"{n}. {nome}", font=folha.letra(48), fill=folha.CLARO)
    T.paste(g, (0, 96))
    y = 96 + g.height + 30
    for li in linhas:
        d.text((M, y), li, font=folha.letra(38), fill=folha.CLARO)
        y += 50
    y += 30
    for q, leg in quadros:
        T.paste(q, ((L - q.width) // 2, y))
        d.text(((L - q.width) // 2 + M, y + 18), leg, font=folha.letra(30), fill=folha.CLARO)
        y += q.height + 24
    return T


def main():
    partes = [parte(pathlib.Path(sys.argv[1]), *f) for f in FRASES]
    T = Image.new("RGB", (L, sum(p.height for p in partes)), folha.FUNDO)
    y = 0
    for p in partes:
        T.paste(p, (0, y))
        y += p.height
    folha.grava(T, AQUI / "folha.jpg", 2.6e6)


if __name__ == "__main__":
    main()
