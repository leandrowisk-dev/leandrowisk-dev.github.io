"""Desenho e jogo lado a lado: em cima o desenho e o computador, embaixo o celular deitado, à direita em pé.
  python3 interface/fonte/lado.py mapa=c-mapa.jpg:mapa/4-ja-e-seu ...    (depois de correr o robô nesses roteiros)
Sai em interface/construido/<nome>.jpg. Sem argumentos refaz todas as de `TODAS`; desenho vazio = tela que não tinha desenho."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[4]
AQUI = Path(__file__).resolve().parents[1]
FOTOS = RAIZ / 'estudio-jogos/saida/vilar-do-ermo/fotos'
TODAS = {
    'luta': 'c-luta.jpg:chefes/2-estevao-golpe', 'heroi': 'c-bolsa.jpg:bolsa/1-comparar-lendario', 'mapa': 'c-mapa.jpg:mapa/1-mapa', 'mapa-vencida': 'c-mapa-viagem.jpg:mapa/4-ja-e-seu',
    'missoes': 'c-missoes.jpg:livro/4-missoes', 'ferreiro': 'c-ferreiro.jpg:patio/16-melhorada', 'mercadora': 'c-mercador.jpg:patio/10-comprar', 'bau': ':patio/24-tirar',
    'premio': 'c-premio.jpg:lendarias/2-premio-marcado', 'queda': 'c-queda.jpg:queda/1-quatro-raridades', 'habilidades': 'c-habilidades.jpg:variacoes/5-osso', 'passivas': ':arvore/10-passivas',
    'inicio': 'c-inicio.jpg:inicio/3-dois-herois', 'inicio-novo': ':inicio/1-primeira-vez', 'codigo': 'c-inicio-codigo.jpg:inicio/4-codigo', 'apagar': ':inicio/5-apagar',
    # as do desenho que serve às seis classes (interface/identidade)
    'id-luta': '../identidade/1a-luta-necromante.jpg:habilidades/3-estalar', 'id-porta': '../identidade/3a-arvore-cavaleiro.jpg:arvore/4c-toda-com-estalar', 'id-pendoes': '../identidade/4-inicio.jpg:inicio/2-lugar-livre',
    'id-heroi': '../identidade/5-heroi.jpg:bolsa/1-comparar-lendario',
    'opcoes': ':livro/5-opcoes', 'pausa-vitoria': ':vitoria/1-vale-tomado', 'carregamento': ':carregando/1-carregando', 'encaixe': ':transbordo/7-encaixe',
    'id-builds': '../identidade/3a-arvore-cavaleiro.jpg:minhas-builds/5-trocada', 'builds-falta': ':minhas-builds/6-falta-uma-peca',
    'tormentos': ':tormento/5-tormento-1-ligado', 'tormento-aviso': ':tormento/3-aviso', 'tormento-opcoes': ':tormento/9-opcoes', 'tormento-missoes': ':tormento/8-missoes-tormento',
    'ondas-entrada': ':tormento/1-entrada-trancado'}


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


def todas_juntas():
    """A folha com todas as telas: vê-se de uma vez se alguma ficou para trás."""
    n = len(TODAS); f = Image.new('RGB', (1600, -(-n // 4) * 250), (34, 34, 38)); r = ImageDraw.Draw(f)
    letra = ImageFont.truetype(str(AQUI.parent / 'projeto/interface/letras/AlegreyaSans-700.ttf'), 18)
    for i, (nome, v) in enumerate(TODAS.items()):
        x, y = i % 4 * 400, i // 4 * 250; c = FOTOS / f"computador/{v.split(':')[1]}.png"
        r.text((x + 6, y + 2), nome, font=letra, fill=(225, 220, 205))
        if c.exists():
            f.paste(Image.open(c).convert('RGB').resize((396, 223), Image.LANCZOS), (x + 2, y + 24))
    f.save(AQUI / 'construido/todas-as-telas.jpg', quality=88)


if __name__ == '__main__':
    for n, v in ([a.split('=') for a in sys.argv[1:]] or TODAS.items()):
        folha(n, v)
    if not sys.argv[1:]:
        todas_juntas()
