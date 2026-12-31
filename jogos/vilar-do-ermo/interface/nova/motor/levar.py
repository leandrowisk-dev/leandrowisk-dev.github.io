"""Leva os renders ($NOVA_TMP/motor e $NOVA_TMP/ic) para interface/pecas, donde folhas.py faz as folhas do jogo: python3 motor/levar.py"""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance
T = Path(os.environ.get("NOVA_TMP", "/tmp/claude-0/s/801518026779/scratchpad/nova")); P = Path(__file__).resolve().parents[2] / "pecas"
def ler(n): return Image.open(T / "motor" / f"{n}.png").convert("RGBA")
def sombra(im, desce=3, raio=5, forca=.75):
    """A peça pousa: sombra curta, já cozida."""
    a = ImageChops.offset(im.getchannel("A"), 0, desce).filter(ImageFilter.GaussianBlur(raio)).point(lambda v: int(v * forca))
    f = Image.new("RGBA", im.size, (0, 0, 0, 255)); f.putalpha(a); f.alpha_composite(im); return f
def guarda(im, n):
    (P / n).parent.mkdir(parents=True, exist_ok=True); im.save(P / f"{n}.png", optimize=True)
def disco(lado, r=1.0, mole=0.0):
    m = Image.new("L", (lado * 4,) * 2); k = lado * 2 * (1 - r); ImageDraw.Draw(m).ellipse((k, k, lado * 4 - k - 1, lado * 4 - k - 1), fill=255); m = m.resize((lado,) * 2, Image.LANCZOS)
    return m.filter(ImageFilter.GaussianBlur(mole)) if mole else m
for n, para, lado in (("atacar", "botao/atacar", 300), ("redondo", "botao/redondo", 200), ("suprema", "botao/suprema", 288), ("conta", "botao/conta", 72), ("aviso", "botao/aviso", 72),
                      ("orbe_aro", "orbe/aro", 264), ("mapa_aro", "moldura/mapa", 320), ("haste", "moldura/haste", 0), ("elo", "moldura/elo", 0), ("ponta_haste", "moldura/ponta", 0), ("nicho", "moldura/nicho", 0),
                      ("chefe", "moldura/chefe", 0), ("ic_livro", "habilidade/livro", 0)):
    im = sombra(ler(n)); im = Image.merge("RGBA", (*ImageEnhance.Brightness(im.convert("RGB")).enhance(.72).split(), im.getchannel("A"))) if n == "aviso" else im; guarda(im.resize((lado, lado), Image.LANCZOS) if lado else im, para)
guarda(ler("chefe_vida"), "moldura/chefe_vida")
im = ler("cranio"); guarda(sombra(im.crop(im.getbbox()).resize((76, round(76 * im.crop(im.getbbox()).height / im.crop(im.getbbox()).width))), 2, 3), "moldura/cranio")
for n in ("vida", "mana"):
    im = ler("orbe_" + n).resize((224, 224), Image.LANCZOS); im.putalpha(disco(224, .985)); escuro = Image.new("RGBA", im.size, (0, 0, 0, 255)); escuro.putalpha(ImageChops.subtract(disco(224), disco(224, .80, 16)).point(lambda v: int(v * .75))); a = im.getchannel("A"); im.alpha_composite(escuro); im.putalpha(a); guarda(im, "orbe/" + n)
# os desenhos das habilidades: redondos, a escurecer para a beira, que fica por baixo da sombra do aro
for f in sorted((T / "ic").glob("*.png")):
    n = {"golpe": "atacar", "erguer": "ergue", "vela_posta": "vela"}.get(f.stem, f.stem); lado = 236 if n in ("atacar", "varinha") else (184 if n in ("trevas", "ossario") else 148)
    if n == "varinha_grande": continue
    im = Image.open(f).convert("RGB"); w = im.width; c = {"atacar": .11, "trevas": .02, "ossario": .055}.get(n, .05) * w; im = im.crop((c, c, w - c, w - c)).resize((lado, lado), Image.LANCZOS); im = ImageEnhance.Brightness(im).enhance(1.35 if n in ("atacar", "varinha") else 1.12)
    beira = disco(lado, .86, lado * .055); im = Image.composite(im, Image.new("RGB", im.size, (3, 3, 4)), beira).convert("RGBA"); im.putalpha(disco(lado, .985)); guarda(im, "habilidade/" + n)
# sem mana e sem corpo: formas chapadas, para se lerem num relance
def forma(d, lado=88, s=4):
    im = Image.new("RGBA", (lado * s,) * 2); d(ImageDraw.Draw(im), s); return im.resize((lado, lado), Image.LANCZOS)
import math
def gota(d, s):
    for f, cor in ((1.0, (6, 10, 22, 255)), (.92, (121, 170, 255, 255)), (.80, (28, 66, 165, 255))):
        r = 27 * f; cx, cy = 44, 54; pts = [(cx, cy - 27 - 21 * f - 2)] + [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(-32, 213, 4)]; d.polygon([(x * s, y * s) for x, y in pts], fill=cor)
guarda(forma(gota), "botao/sem_mana")
im = Image.open(P / "simbolo/cranio.png").convert("RGBA").resize((66, 66), Image.LANCZOS); c = Image.new("RGBA", (88, 88)); c.paste((205, 190, 160, 255), (11, 11), im.getchannel("A")); r = forma(lambda d, s: (d.line((14 * s, 74 * s, 74 * s, 14 * s), fill=(10, 8, 8, 255), width=13 * s), d.line((15 * s, 73 * s, 73 * s, 15 * s), fill=(255, 140, 118, 255), width=6 * s))); c.alpha_composite(r); guarda(c, "botao/sem_corpo")
im = ler("laje"); guarda(sombra(im), "moldura/placa")
print("OK levar")
# a varinha solta: a casa da bolsa e a ficha
im = Image.open(T / "ic/varinha_grande.png").convert("RGBA"); im = im.crop(im.getbbox()); im = Image.merge("RGBA", (*ImageEnhance.Brightness(im.convert("RGB")).enhance(1.35).split(), im.getchannel("A"))); k = int(max(im.size) * 1.08); q = Image.new("RGBA", (k, k)); q.paste(im, ((k - im.width) // 2, (k - im.height) // 2))
for pasta, lado in (("item", 192), ("grande", 320)): guarda(q.resize((lado, lado), Image.LANCZOS), pasta + "/arma_varinha_t1")
