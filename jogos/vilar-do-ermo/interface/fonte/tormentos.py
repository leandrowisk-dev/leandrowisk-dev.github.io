"""Os três sinais dos Tormentos: uma coroa de espinhos com um, dois ou três golpes de garra. python3 interface/fonte/tormentos.py"""
import math
from pathlib import Path
from PIL import Image, ImageDraw
L, S = 96, 6
PARA = Path(__file__).parents[1] / 'pecas/simbolo'
def p(r, a): return (L / 2 + r * math.cos(a)) * S, (L / 2 + r * math.sin(a)) * S
for n in (1, 2, 3):
    m = Image.new('L', (L * S, L * S)); d = ImageDraw.Draw(m)
    d.ellipse([*(v * S for v in (16, 16, 80, 80))], fill=255); d.ellipse([*(v * S for v in (23, 23, 73, 73))], fill=0)
    for i in range(9):  # espinhos curvos, todos a rodar para o mesmo lado
        a = math.tau * i / 9 - math.pi / 2
        d.polygon([p(30, a - .17), p(38, a - .02), p(47, a + .22), p(37, a + .17), p(30, a + .17)], fill=255)
    for i in range(n):  # os golpes: finos nas pontas, um pouco deitados
        x = L / 2 + (i - (n - 1) / 2) * 14.5
        h = 19 if n < 3 or i == 1 else 15
        g = 8.4 if n > 1 else 11
        d.polygon([(v[0] * S, v[1] * S) for v in ((x + 4, 48 - h), (x + g / 2 + 1, 46), (x - 3, 48 + h), (x - g / 2 - .5, 47))], fill=255)
    im = Image.new('RGBA', m.size, 'white'); im.putalpha(m)
    im.resize((L, L), Image.LANCZOS).save(PARA / f'tormento_{n}.png')
