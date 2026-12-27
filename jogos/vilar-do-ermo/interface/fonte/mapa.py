"""Pinta o vale do mapa a partir da planta do jogo, para tudo bater com o mundo.
  1. godot --headless --path projeto res://testes/geografia.tscn -- --para=/tmp/vale.json
  2. python3 interface/fonte/mapa.py /tmp/vale.json
As luzes das vilas e os marcos não vão na imagem: mudam com a vitória, e quem os desenha é `folha_do_mapa.gd`.
A imagem cobre mais do que o vale (SOBRA), para encher qualquer formato de tela."""
import json, math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
from relevo import ruido, g, nd, cor, lerp, chanfro, acender

DE = json.load(open(sys.argv[1]))
PARA = Path(__file__).resolve().parents[2] / 'projeto/interface/pecas/vale.jpg'
E, SAI = 4.0, 3.0                       # píxeis por metro, a pintar e no ficheiro
SOBRA = (64, 58, 64, 54)                # metros à esquerda, em cima, à direita, embaixo
LV, AV = DE['tamanho']
W, H = int((LV + SOBRA[0] + SOBRA[2]) * E), int((AV + SOBRA[1] + SOBRA[3]) * E)
r = random.Random(7)


def px(x, z): return (x + SOBRA[0]) * E, (z + AV + SOBRA[1]) * E


class Mascara:
    def __init__(s): s.im = Image.new('L', (W * 2, H * 2)); s.d = ImageDraw.Draw(s.im)
    def risco(s, pontos, larg):
        p = [(a * 2, b * 2) for a, b in pontos]
        s.d.line(p, fill=255, width=max(1, int(larg * 2)), joint='curve')
        for a, b in (p[0], p[-1]): s.disco(a / 2, b / 2, larg / 2)
    def disco(s, x, y, raio): s.d.ellipse([(x - raio) * 2, (y - raio) * 2, (x + raio) * 2, (y + raio) * 2], fill=255)
    def poli(s, p): s.d.polygon([(a * 2, b * 2) for a, b in p], fill=255)
    def fim(s): return np.asarray(s.im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255


def quadro(cx, cy, mx, my, giro):
    c, s = math.cos(-giro), math.sin(-giro)
    x, y = px(cx, cy)
    return [(x + (a * mx * c - b * my * s) * E, y + (a * mx * s + b * my * c) * E) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


# --- máscaras ---
rio = Mascara(); pr = DE['rio']
pr = [[-SOBRA[0] - 20, pr[0][1] + 4]] + pr + [[LV + SOBRA[2] + 20, pr[-1][1] - 3]]
passos = []
for a, b in zip(pr, pr[1:]):
    n = max(2, int(abs(b[0] - a[0]) / 4))
    passos += [(a[0] + (b[0] - a[0]) * (k / n), a[1] + (b[1] - a[1]) * ((1 - math.cos(math.pi * k / n)) / 2)) for k in range(n)]
for i, (x, z) in enumerate(passos): rio.disco(*px(x, z + math.sin(x * .05) * 1.2), DE['rio_largura'] * E * (.86 + .10 * math.sin(x * .11)))
rio.risco([px(x, z + math.sin(x * .05) * 1.2) for x, z in passos], DE['rio_largura'] * E * 1.6)
est, rua, casa, cume, ponte, arv = (Mascara() for _ in range(6))
for e in DE['estradas']: est.risco([px(*p) for p in e['pontos']], max(3.6, e['larg']) * E * .95)
casas = []
for l in DE['lugares']:
    for q in l['ruas']: rua.risco([px(*p) for p in q['pontos']], max(2.6, q['larg'] * .8) * E)
    rua.disco(*px(*l['praca'][:2]), l['praca'][2] * E)
    for c in l['casas']:
        casas.append(c); casa.poli(quadro(*c))
        x, y, mx, my, gi = c
        cume.poli(quadro(x, y, *((mx, .28) if mx >= my else (.28, my)), gi))
mx, mz = DE['inicio']
for x, z, a, b in ((0, -9, 15, 2.2), (-13, 0, 2.2, 9), (13, 0, 2.2, 9), (0, 8, 15, 2.2), (-15, -13, 4.5, 4.5)): casa.poli(quadro(mx + x, mz + z, a, b, 0))
for x, z, larg in DE['travessias']: ponte.poli(quadro(x, z, max(larg, 5) * .5, DE['rio_largura'] * 1.15, 0))
ocup = [p for t in DE['estradas'] + [q for l in DE['lugares'] for q in l['ruas']] for p in t['pontos']] + passos + [c[:2] for c in casas]
ocup += [l[3:5] for l in DE['locais']]
arvs = []
for cx, cz, sx, sz, n in ((205, -190, 40, 26, 60), (330, -190, 34, 30, 54), (150, -55, 34, 18, 44), (320, -60, 44, 26, 80), (20, -70, 18, 26, 36),
        (235, -45, 24, 12, 24), (375, -70, 24, 30, 34), (20, -215, 20, 20, 26), (130, -20, 26, 10, 20), (40, -120, 20, 10, 16), (-30, -150, 24, 60, 50), (415, -150, 20, 60, 50),
        (100, -262, 90, 16, 60), (300, -262, 90, 16, 60), (60, 20, 70, 14, 40), (300, 20, 80, 14, 50)):
    for _ in range(n):
        x, z = r.gauss(cx, sx * .6), r.gauss(cz, sz * .6)
        if all(math.hypot(x - u, z - v) > 9 for u, v in ocup) and all(math.hypot(x - u, (z - v) * 1.4) > 4 for u, v in arvs) and math.hypot(x - mx, z - mz) > 28: arvs.append((x, z))
for p in sorted(arvs, key=lambda p: p[1]):
    x, y = px(*p); h = r.uniform(20, 30); w = h * .36
    arv.poli([(x, y - h), (x + w * .62, y - h * .5), (x + w * .36, y - h * .5), (x + w, y - h * .08), (x + 2, y - h * .08), (x + 2, y + 3), (x - 2, y + 3), (x - 2, y - h * .08), (x - w, y - h * .08), (x - w * .36, y - h * .5), (x - w * .62, y - h * .5)])
ri, es, ru, ca, cu, ar, po = [m.fim() for m in (rio, est, rua, casa, cume, arv, ponte)]

# --- pedra, água, osso (receita do desenho aprovado, `pecas_c.py`) ---
n1, n2 = ruido(H, W, 6, 4, 21), ruido(H, W, 5, 14, 22); h = n1 * 60 + n2 * 22
vale = g(np.maximum(np.maximum(ri, es), ru), 26); h = h * (1 - .75 * np.clip(vale * 1.6, 0, 1))
h = h - g(ri, 5) * 13 + chanfro(np.clip(es + ru, 0, 1), 6) * 2.2 * (1 - ri) + chanfro(ca, 5) * 7 + chanfro(po, 6) * 12 + chanfro(ar, 5) * 4
pa = acender(h, None, {'c': '#3d464a', 'f': '#0f1416', 'gume': '#b9c6c6', 'esp': .14, 'met': .1, 'asp': .35, 'exp': 14}, seed=9)
agua = lerp(cor('#0a2b30'), cor('#1d5f63'), ruido(H, W, 4, 30, 5, asp=6)[..., None])
pa = lerp(pa, agua * (.8 + .5 * n2[..., None]), (np.clip(ri * 1.2 - po, 0, 1) * .92)[..., None])
mar = np.clip(g(ri, 3) * 4 * (1 - g(ri, 3)), 0, 1) * (1 - po); pa = pa + mar[..., None] * cor('#7fb7ad') * .25
osso = cor('#b9aa84')
pa = lerp(pa, osso * (.62 + .45 * n2[..., None]), (np.clip(np.maximum(es * .86, ru * .7), 0, 1) * (1 - ca) * (1 - ri * (1 - po)))[..., None])
pa = lerp(pa, osso * .85 * (.7 + .4 * n2[..., None]), (po * .9)[..., None])
pa = lerp(pa, pa * .45 + cor('#1c1013') * .9, ca[..., None] * .85) + cu[..., None] * cor('#a5877a') * .45
pa = lerp(pa, pa * .45 + cor('#1a2f2b') * .55, ar[..., None] * .9) + np.clip(ar - nd.shift(ar, (2, 2), order=1), 0, 1)[..., None] * cor('#8fb0a2') * .30
Image.fromarray((np.clip(pa * 1.12, 0, 1) * 255).astype(np.uint8)).resize((int(W * SAI / E), int(H * SAI / E)), Image.LANCZOS).save(PARA, quality=90)
print(PARA.name, (int(W * SAI / E), int(H * SAI / E)), PARA.stat().st_size // 1024, 'KB', len(arvs), 'árvores')
