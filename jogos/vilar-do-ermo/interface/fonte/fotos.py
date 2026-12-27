"""As fotos dos lugares nos cartões do mapa e das missões, tiradas do próprio jogo pelo robô.
  python3 estudio-jogos/testar.py vilar-do-ermo --roteiros mundo-locais,mundo-fotos,mundo-andar,nevoeiro,transbordo
  python3 interface/fonte/fotos.py"""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageEnhance

RAIZ = Path(__file__).resolve().parents[4]
DE = RAIZ / 'estudio-jogos/saida/vilar-do-ermo/fotos/computador'
PARA = RAIZ / 'jogos/vilar-do-ermo/projeto/interface/pecas'
L, A = 520, 252
# nome: (foto, x do meio, y do meio, largura do recorte); o recorte foge dos textos e dos botões
QUAIS = {
    'casal_do_souto': ('mundo-fotos/casal_do_souto-1', 700, 350, 640), 'vilar_do_ermo': ('mundo-fotos/vilar_do_ermo-3', 830, 360, 640),
    'pedralva': ('mundo-fotos/pedralva-2', 700, 370, 660), 'mosteiro': ('mundo-andar/0-saida', 520, 300, 760),
    'anta': ('mundo-locais/anta', 720, 350, 640), 'arraial': ('mundo-locais/arraial', 640, 360, 660), 'carvoaria': ('mundo-locais/carvoaria', 640, 355, 660),
    'cemiterio': ('mundo-locais/cemiterio', 700, 370, 680), 'ermida': ('mundo-locais/ermida', 640, 360, 680), 'moinho': ('mundo-locais/moinho', 640, 370, 680),
    'pedreira': ('mundo-locais/pedreira', 690, 360, 680), 'nevoeiro': ('nevoeiro/1-nevoeiro', 560, 300, 560), 'transbordo': ('transbordo/6-cova', 570, 300, 420)}

folha = Image.new('RGB', (L * 3, A * -(-len(QUAIS) // 3)))
onde = {}
y, x = np.mgrid[0:A, 0:L]
beira = np.clip(np.minimum(np.minimum(x, L - 1 - x), np.minimum(y, A - 1 - y)) / 54, 0, 1)[..., None] * .62 + .38
for i, (n, (f, cx, cy, larg)) in enumerate(QUAIS.items()):
    im = Image.open(DE / f'{f}.png').convert('RGB'); alto = larg * A / L
    im = im.crop((int(cx - larg / 2), int(cy - alto / 2), int(cx + larg / 2), int(cy + alto / 2))).resize((L, A), Image.LANCZOS)
    im = ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(.95)).enhance(.85)
    im = Image.fromarray((np.asarray(im) * beira).astype(np.uint8))
    p = (i % 3 * L, i // 3 * A); folha.paste(im, p); onde[n] = [*p, L, A]
folha.save(PARA / 'fotos.jpg', quality=86)
j = json.loads((PARA / 'folhas.json').read_text()); j['fotos'] = onde
(PARA / 'folhas.json').write_text(json.dumps(j, separators=(',', ':')) + '\n')
print(folha.size, (PARA / 'fotos.jpg').stat().st_size // 1024, 'KB')
