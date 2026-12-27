"""Desenho e jogo lado a lado: em cima o desenho e o computador, embaixo o celular deitado, à direita em pé.
  python3 interface/fonte/lado.py mapa=c-mapa.jpg:mapa/4-ja-e-seu ...    (depois de correr o robô nesses roteiros)
Sai em interface/construido/<nome>.jpg. Sem argumentos refaz todas as de `TODAS`; desenho vazio = tela que não tinha desenho."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[4]
AQUI = Path(__file__).resolve().parents[1]
FOTOS = RAIZ / 'estudio-jogos/saida/vilar-do-ermo/fotos'
TODAS = {'mapa': 'c-mapa.jpg:mapa/1-mapa'}


def folha(nome, valor):
    desenho, foto = valor.split(':')
    f = Image.new('RGB', (1600, 700), (34, 34, 38)); r = ImageDraw.Draw(f)
    letra = ImageFont.truetype(str(AQUI.parent / 'projeto/interface/letras/AlegreyaSans-700.ttf'), 18)
    def por(caminho, x, y, larg, legenda):
        if caminho.is_file():
            im = Image.open(caminho).convert('RGB'); im = im.resize((larg, im.height * larg // im.width), Image.LANCZOS)
            f.paste(im, (x, y + 22)); r.text((x + 2, y), legenda, font=letra, fill=(225, 220, 205))
    por(AQUI / 'telas' / desenho if desenho else Path('-'), 0, 0, 635, 'Desenho')
    por(FOTOS / f'computador/{foto}.png', 0 if not desenho else 643, 0, 635, 'Jogo, 1280x720')
    por(FOTOS / f'celular/{foto}.png', 0, 384, 635, 'Jogo, celular deitado')
    por(FOTOS / f'em-pe/{foto}.png', 1286, 0, 314, 'Jogo, em pé')
    (AQUI / 'construido').mkdir(exist_ok=True); f.save(AQUI / 'construido' / f'{nome}.jpg', quality=88)


if __name__ == '__main__':
    for n, v in ([a.split('=') for a in sys.argv[1:]] or TODAS.items()):
        folha(n, v)
