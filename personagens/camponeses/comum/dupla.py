"""Folha com os camponeses lado a lado, na mesma escala, de frente e a 52 graus. Usa as fotos que o `gerar.rodar` de
cada um deixou na pasta temporária (rode o modelo.py deles antes).

    python3 personagens/camponeses/comum/dupla.py constanca-gil estevao-gil [saida.png]"""
import pathlib
import sys
import tempfile

from PIL import Image


def folha(slugs, saida, versao="cheia"):
    t = pathlib.Path(tempfile.gettempdir()) / "camponeses"
    L = []
    for v in ("frente", "cima"):
        for s in slugs:
            im = Image.open(t / s / f"dupla_{v}_{versao}.png").convert("RGB")
            w, h = im.size
            L.append(im.crop((int(w * .04), int(h * (.0 if v == "frente" else .10)), int(w * .96), int(h * (1. if v == "frente" else .96)))))
    n = len(slugs)
    h1, h2 = L[0].height, L[n].height
    T = Image.new("RGB", (sum(i.width for i in L[:n]), h1 + h2))
    for k, im in enumerate(L):
        T.paste(im, (sum(i.width for i in L[:k % n]), 0 if k < n else h1))
    T.save(saida)


if __name__ == "__main__":
    a = sys.argv[1:]
    sd = a.pop() if a and a[-1].endswith(".png") else pathlib.Path(__file__).resolve().parents[1] / "dupla.png"
    folha(a or ["constanca-gil", "estevao-gil"], sd)
