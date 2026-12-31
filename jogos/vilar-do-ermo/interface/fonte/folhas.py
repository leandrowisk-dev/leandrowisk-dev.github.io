"""Leva as peças do Relicário para o jogo: python3 interface/fonte/folhas.py (de qualquer pasta).
Três folhas, para a tela sair em poucos desenhos: `luta` (sempre na memória), `telas` e `itens` (só com uma tela aberta).
O que é de tela inteira vai solto. Onde está cada peça: folhas.json, [x, y, largura, altura] em píxeis da folha."""
import json, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont

JOGO = Path(__file__).resolve().parents[2]
DE, PARA = JOGO / 'interface/pecas', JOGO / 'projeto/interface/pecas'
VAO = 6


def ler(nome): return Image.open(DE / f'{nome}.png').convert('RGBA')


def cinza(im):
    """Botão que não pode agora: sem cor e mais escuro. Já vai pronto, para não gastar um sombreador."""
    a = im.getchannel('A')
    l = im.convert('L')
    m = Image.merge('RGB', [Image.blend(c, l, .85).point(lambda v: int(v * .62)) for c in im.convert('RGB').split()])
    m.putalpha(a)
    return m


def juntar(pecas, lado):
    """Prateleiras, das mais altas para as mais baixas."""
    onde, x, y, alto = {}, VAO, VAO, 0
    for nome, im in sorted(pecas.items(), key=lambda p: (-p[1].height, -p[1].width, p[0])):
        if x + im.width + VAO > lado:
            x, y, alto = VAO, y + alto + VAO, 0
        onde[nome] = (x, y)
        x, alto = x + im.width + VAO, max(alto, im.height)
    folha = Image.new('RGBA', (lado, -(-(y + alto + VAO) // 4) * 4))
    for nome, im in pecas.items():
        folha.paste(im, onde[nome])
    return folha, {n: [*onde[n], *pecas[n].size] for n in sorted(pecas)}


def luta():
    p = {'laje': ler('moldura/placa')}
    for n in ('atacar', 'redondo', 'suprema', 'conta', 'sem_recurso', 'aviso'):
        p[n] = ler('botao/' + n)
    for f in sorted((DE / 'habilidade').glob('*.png')):
        p['ic_' + f.stem] = ler('habilidade/' + f.stem)
        if f.stem != 'bolsa':
            c = cinza(p['ic_' + f.stem])  # escuro e com um sinal por cima: chega em dois terços
            p['ic_%s_cinza' % f.stem] = c.resize((c.width * 2 // 3, c.height * 2 // 3), Image.LANCZOS)
    for n in ('vazio', 'vida', 'recurso', 'vidro', 'aro'):
        p['orbe_' + n] = ler('orbe/' + n)
    p['chefe'], p['halo'] = ler('moldura/chefe'), ler('queda/halo')
    p |= {'chefe_vida': ler('moldura/chefe_vida'), 'mapa_aro': ler('moldura/mapa'), 'haste': ler('moldura/haste'), 'elo': ler('moldura/elo'), 'ponta_haste': ler('moldura/ponta'), 'nicho': ler('moldura/nicho')}
    for f in sorted((DE / 'simbolo').glob('*.png')):
        p['s_' + f.stem] = ler('simbolo/' + f.stem)
    s = 4
    for nome, pontos in (('seta', ((32, 2), (60, 58), (32, 44), (4, 58))), ('ponta', ((32, 60), (4, 14), (60, 14)))):
        im = Image.new('RGBA', (64 * s, 64 * s))
        ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in pontos], fill='white')
        p[nome] = im.resize((64, 64), Image.LANCZOS)
    im = Image.new('RGBA', (128 * s, 128 * s))
    ImageDraw.Draw(im).ellipse((2 * s, 2 * s, 126 * s, 126 * s), outline='white', width=9 * s)
    p['argola'] = im.resize((128, 128), Image.LANCZOS)
    im = Image.new('RGBA', (176 * s, 176 * s))
    ImageDraw.Draw(im).ellipse((2 * s, 2 * s, 174 * s, 174 * s), outline='white', width=5 * s)
    p['fio_aceso'] = im.resize((176, 176), Image.LANCZOS)
    p['branco'] = Image.new('RGBA', (16, 16), 'white')
    return p


def telas():
    p = {'laje_' + n: ler('laje/' + n) for n in ('normal', 'tocada', 'fechada', 'viva', 'escolhida')}
    p |= {'osso_' + n: ler('botao/principal_' + n) for n in ('normal', 'tocada', 'fechada')}
    p |= {'moldura_' + n: ler('moldura/' + n) for n in ('grossa', 'fina', 'fio')}
    p |= {'casa_' + f.stem: ler('casa/' + f.stem) for f in sorted((DE / 'casa').glob('*.png')) if f.stem not in ('cantos', 'vazia', 'grau', 'grau_peca', 'grau_vazio')}
    p['halo'], p['divisor'], p['losango'] = ler('queda/halo'), ler('moldura/fio_divisor'), ler('simbolo/losango')
    p['cadeado'], p['sobe'], p['branco'] = ler('simbolo/cadeado'), ler('simbolo/sobe'), Image.new('RGBA', (16, 16), 'white')
    p |= {f.stem: Image.open(f).convert('RGBA') for f in sorted((DE / 'mapa').glob('*.png'))}
    p |= {f.stem: Image.open(f).convert('RGBA') for f in sorted((DE / 'arvore').glob('*.png'))}
    p['desce'], p['cantos'] = ler('simbolo/desce'), ler('casa/cantos')
    return p


def classe(slug):
    """O que é só de uma classe: a ponta do ferro, a coroa da Suprema, o emblema e as contas da peça do meio."""
    return {f.stem: Image.open(f).convert('RGBA') for f in sorted((DE / 'classe' / slug).glob('*.png'))}


def itens():
    return {f.stem: Image.open(f).convert('RGBA').resize((160, 160), Image.LANCZOS) for f in sorted((DE / 'item').glob('*.png'))}


def letras():
    """IM Fell Double Pica SC sem algarismos: número nunca se escreve nela, e o que falta vem da Alegreya Sans 800.
    Mudada, chama-se outra coisa."""
    de, para = JOGO / 'interface/letras', JOGO / 'projeto/interface/letras'
    para.mkdir(parents=True, exist_ok=True)
    for n in ('AlegreyaSans-700.ttf', 'AlegreyaSans-800.ttf', 'OFL-im-fell.txt', 'OFL-alegreya-sans.txt'):
        shutil.copy(de / n, para / n)
    fica = sorted(c for c in TTFont(de / 'IMFellDPSC.ttf').getBestCmap() if (0x20 <= c <= 0x17F or 0x2010 <= c <= 0x2026) and not 0x30 <= c <= 0x39)
    subprocess.run([sys.executable, '-m', 'fontTools.subset', str(de / 'IMFellDPSC.ttf'), '--unicodes=' + ','.join('%X' % c for c in fica),
                    '--layout-features=kern', '--output-file=' + str(para / 'relicario-titulo.ttf')], check=True)
    f = TTFont(para / 'relicario-titulo.ttf')
    for r in f['name'].names:
        if r.nameID in (1, 3, 4, 6, 16):
            r.string = 'RelicarioTitulo' if r.nameID == 6 else 'Relicario Titulo'
    f.save(para / 'relicario-titulo.ttf')


if __name__ == '__main__':
    PARA.mkdir(parents=True, exist_ok=True)
    mapa = {}
    for nome, pecas, lado in (('luta', luta(), 1536), ('telas', telas(), 1240), ('itens', itens(), 166 * 8 + 6)):
        im, mapa[nome] = juntar(pecas, lado)
        im.save(PARA / f'{nome}.png', optimize=True)
        print(nome, im.size, len(pecas))
    (PARA / 'folhas.json').write_text(json.dumps(mapa, separators=(',', ':')) + '\n')
    # uma folha por classe, com o seu próprio índice ao lado. A do Cavaleiro é só para os testes: não vai no jogo
    for slug, pasta in (('necromante', PARA), ('cavaleiro', JOGO / 'projeto/testes/classe_de_prova')):
        pasta.mkdir(exist_ok=True)
        im, onde = juntar(classe(slug), 760)
        im.save(pasta / f'classe_{slug}.png', optimize=True)
        (pasta / f'classe_{slug}.json').write_text(json.dumps(onde, separators=(',', ':')) + '\n')
        print('classe', slug, im.size)
    shutil.copy(DE / 'classe/cavaleiro/arco_cavaleiro.png', JOGO / 'projeto/testes/classe_de_prova/arco_cavaleiro.png')
    for f in ('fundo/veludo.jpg', 'fundo/chapa.jpg', 'fundo/muro.jpg', 'fundo/arco_necromante.png', 'fundo/pendoes.jpg', 'fundo/bolsa_6x4.png', 'fundo/bolsa_8x3.png', 'moldura/amendoa.png', 'retrato/rui.png', 'retrato/aldara.png',
              'mapa/mapa.jpg', 'mapa/missoes.jpg', 'mapa/baus.jpg', 'mapa/baus_abertos.jpg', *(f'porta/{v}{x}' for v in ('porta', 'ferragem') for x in ('.jpg', '_luz.jpg', '_quem.png'))):
        shutil.copy(DE / f, PARA / Path(f).name)
    # a luz da peça no chão, numa folha só: feixe, aro, halo e branco (as frações estão em `jogo/peca_no_chao.gd`)
    luz = Image.new('RGBA', (512, 512), (255, 255, 255, 0))
    luz.paste(ler('queda/feixe'), (0, 0)); luz.paste(ler('queda/aro'), (80, 0)); luz.paste(ler('queda/halo'), (80, 200))
    luz.save(PARA / 'queda.png', optimize=True)
    # a peça tocada, grande: uma imagem por peça, lida só quando se toca nela
    (PARA / 'grande').mkdir(exist_ok=True)
    for f in sorted((DE / 'grande').glob('*.png')):
        shutil.copy(f, PARA / 'grande' / f.name)
    letras()
