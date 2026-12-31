"""Da cena apagada e da acesa ($NOVA_TMP/motor) para o jogo: a pintura, a seiva (a diferença das duas) e de quem é cada ponto dela.
python3 motor/levar_arvore.py ; depois interface/fonte/folhas.py. A ordem dos galhos é a de `projeto/interface/lugares_da_arvore.gd`."""
import json, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
T = Path(os.environ.get("NOVA_TMP", "/tmp/claude-0/s/801518026779/scratchpad/nova")); P = Path(__file__).resolve().parents[2] / "pecas"
ORDEM = {"arvore": ["golpe", "estilhaco", "corrente", "erguer", "avancar", "cortejo", "estalar", "cova_antiga", "sopro", "vela_posta", "apagar", "oficio_de_trevas", "ossario_aberto"],
         "ramo": ["meio", "a1", "a1_0", "a1_1", "a2", "a2_0", "a2_1", "t_0", "t_1", "t_2"]}
W, H, S = 1280, 592, 4
(P / "arvore").mkdir(exist_ok=True)


def de_quem(curvas, ordem):
    """Vermelho = o galho mais perto (vezes 16); verde = quanto do caminho dele, da raiz à ponta."""
    yy, xx = np.mgrid[0:H // S, 0:W // S].astype("float32"); xx = xx * S + S / 2; yy = yy * S + S / 2; perto = np.full(xx.shape, 1e9, "float32"); quem = np.zeros(xx.shape, "uint8"); anda = np.zeros(xx.shape, "float32")
    for i, nome in enumerate(ordem):
        for k, c in enumerate(curvas[nome]):
            c = np.array(c[::2] + [c[-1]], "float32"); n = len(c)
            for j, (x, y, r) in enumerate(c):
                d = np.hypot(xx - x, yy - y) - r * 1.05; m = d < perto; perto[m] = d[m]; quem[m] = i
                anda[m] = j / max(n - 1, 1) if k == 0 else .1 * j / n      # as raízes do tronco acendem logo
    return Image.fromarray(np.dstack([quem * 16 + 8, (anda * 255).astype("uint8"), np.zeros_like(quem)]).astype("uint8"))


for v in ORDEM:
    apag, aces = (Image.open(T / "motor" / f"{v}_{e}.png").convert("RGB") for e in ("apagada", "acesa"))
    apag.resize((1600, 740), Image.LANCZOS).save(P / "arvore" / f"{v}.jpg", quality=88, optimize=True)
    d = np.clip(np.asarray(aces, "float32") - np.asarray(apag, "float32"), 0, 255).max(2); d = d / np.percentile(d[d > 24], 99.2); d = np.clip((d - .02) / .98, 0, 1)
    Image.fromarray((d * 255).astype("uint8")).resize((1600, 740), Image.LANCZOS).save(P / "arvore" / f"{v}_seiva.jpg", quality=84, optimize=True)
    de_quem(json.load(open(T / "motor" / f"{v}_curvas.json")), ORDEM[v]).save(P / "arvore" / f"{v}_quem.png", optimize=True)

# os aros, com a sombra que fazem na casca
im, C = Image.open(T / "motor/pecas.png").convert("RGBA"), json.load(open(T / "motor/arvore_pecas.json"))
for n, (x, y, w, h) in C.items():
    q = im.crop([int(k * 2) for k in (x, y, x + w, y + h)]); lado = {"coroa": 256, "coroa_suprema": 280, "coroa_grande": 392, "no_ajuste": 216, "no_transforma": 300, "grau_no": 84}[n]; q = q.resize((lado, lado), Image.LANCZOS)
    a = ImageChops.offset(q.getchannel("A"), 0, 7).filter(ImageFilter.GaussianBlur(9)).point(lambda k: int(k * .8)); f = Image.new("RGBA", q.size, (0, 0, 0, 255)); f.putalpha(a); f.alpha_composite(q); f.save(P / "arvore" / f"{n}.png", optimize=True)


def forma(lado, faz, s=4):
    m = Image.new("RGBA", (lado * s,) * 2); faz(ImageDraw.Draw(m), s, lado * s / 2); return m.resize((lado, lado), Image.LANCZOS)
def bola(d, c, r, cor): d.ellipse((c - r, c - r, c + r, c + r), fill=cor)
def tem(d, s, c): [bola(d, c, s * (24 - i * .55), (55, 255, 176, 5 + i // 3)) for i in range(20)]; bola(d, c, 13 * s, (4, 18, 12, 255)); bola(d, c, 10.5 * s, (185, 255, 226, 255))
def pode(d, s, c): bola(d, c, 11 * s, (11, 9, 7, 255)); bola(d, c, 9.5 * s, (255, 227, 174, 255)); bola(d, c, 5.5 * s, (11, 9, 7, 255))
def falta(d, s, c): bola(d, c, 9 * s, (12, 11, 11, 255)); bola(d, c, 7.5 * s, (58, 53, 50, 255)); bola(d, c + s, 6 * s, (43, 39, 37, 255))
for n, f, l in (("cravo_tem", tem, 52), ("cravo_pode", pode, 24), ("cravo_falta", falta, 24)): forma(l, f).save(P / "arvore" / f"{n}.png", optimize=True)
# as marcas: tem, pode, falta nível. A forma muda, não só a cor
def marca(nome, fundo, beira, tinta):
    def faz(d, s, c): bola(d, c, 27 * s, (5, 5, 6, 255)); bola(d, c, 25 * s, beira); bola(d, c, 21.5 * s, fundo)
    m = forma(56, faz); q = Image.open(P / "simbolo" / f"{nome}.png").convert("RGBA").resize((30, 30), Image.LANCZOS); t = Image.new("RGBA", (30, 30), tinta); t.putalpha(q.getchannel("A")); m.alpha_composite(t, (13, 13)); return m
for n, a in (("tem", ("certo", (124, 240, 192, 255), (124, 240, 192, 255), (6, 30, 20, 255))), ("pode", ("mais", (24, 18, 10, 255), (255, 227, 174, 255), (255, 227, 174, 255))), ("falta", ("cadeado", (20, 18, 17, 255), (122, 112, 97, 255), (185, 173, 151, 255)))): marca(*a).save(P / "arvore" / f"marca_{n}.png", optimize=True)
print("OK levar_arvore")
