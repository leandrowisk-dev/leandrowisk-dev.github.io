"""O comum que muda: do ferro novo ($NOVA_TMP/motor, de motor_ferro.py) e das peças velhas que eram verde-água, para interface/pecas.
NOVA_TMP=... python3 levar_ferro.py [ferro] ; sem `ferro` só refaz as que saem de outras peças. Peça que era de luz fica cinza: quem a tinge é o jogo."""
import os, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from levar_classe import sombra
P = Path(__file__).resolve().parents[2] / "pecas"; T = Path(os.environ["NOVA_TMP"]) / "motor"
if "ferro" in sys.argv:
    for n, para, lado in (("suprema", "botao/suprema", 288), ("mapa_aro", "moldura/mapa", 320), ("ponta_haste", "moldura/ponta", 0), ("bolsa", "habilidade/bolsa", 0)):
        im = sombra(Image.open(T / f"{n}.png").convert("RGBA"), 3, 5, .75); (im.resize((lado, lado), Image.LANCZOS) if lado else im).save(P / f"{para}.png", optimize=True)
def px(n): return np.asarray(Image.open(P / f"{n}.png").convert("RGBA"), "float32") / 255
def grava(v, n): Image.fromarray((np.clip(v, 0, 1) * 255).round().astype("uint8")).save(P / f"{n}.png", optimize=True)
def verde(v): return np.clip((v[..., 1] - v[..., 0]) / (v[..., :3].max(2) + .02) * 6, 0, 1)[..., None]          # onde a peça é de luz
def cinza(v, sobe=1.0): m = v[..., :3].max(2, keepdims=True); return np.concatenate([np.repeat(m / m.max() * sobe, 3, 2), v[..., 3:]], 2)
if "sai_de_velho" in sys.argv:
    v = px("laje/viva"); l = v[..., :3].max(2, keepdims=True); ouro = np.array([.886, .722, .40]) * 1.18; w = verde(v); v[..., :3] = v[..., :3] * (1 - w) + l * ouro * w; grava(v, "laje/viva")
    for n in ("arvore/cravo_tem", "arvore/marca_tem", "mapa/mare", "orbe/mana"): grava(cinza(px(n)), n)
    v = px("mapa/lacre_vencida"); m = v[..., :3].mean(2, keepdims=True); w = verde(v); v[..., :3] = v[..., :3] * (1 - w) + m * np.array([1.1, 1., .86]) * w; grava(v, "mapa/lacre_vencida")
    (P / "orbe/mana.png").rename(P / "orbe/recurso.png")
    v = px("botao/sem_mana"); a = v[..., 2:3]; v[..., :3] = np.where(a > .85, 1., np.where(a > .3, .45, .05)); grava(v, "botao/sem_recurso"); (P / "botao/sem_mana.png").unlink()
# símbolos novos: lâminas cruzadas (dificuldade e perigo) e coroa de ferro (quem manda)
s = 8
def simbolo(n, faz): im = Image.new("L", (64 * s,) * 2); faz(ImageDraw.Draw(im)); t = Image.new("RGBA", im.size, "white"); t.putalpha(im); t.resize((64, 64), Image.LANCZOS).save(P / "simbolo" / f"{n}.png", optimize=True)
def laminas(d):
    for e in (1, -1):
        X = lambda x, y: ((32 + e * (x - 32)) * s, y * s)
        def p(pts, cor): d.polygon([X(*q) for q in pts], fill=cor)
        if e < 0: d.line([X(8, 8), X(47, 47)], fill=0, width=15 * s)                       # a de cima abre um vão na de baixo
        p([(4, 4), (15, 7), (49, 41), (41, 49), (7, 15)], 255); p([(52, 33), (57, 38), (38, 57), (33, 52)], 255); d.line([X(48, 48), X(55, 55)], fill=255, width=6 * s); x, y = X(57, 57); d.ellipse((x - 5 * s, y - 5 * s, x + 5 * s, y + 5 * s), fill=255)
def coroa(d):
    P_ = lambda pts: d.polygon([(x * s, y * s) for x, y in pts], fill=255)
    P_([(8, 44), (4, 17), (18, 30), (32, 8), (46, 30), (60, 17), (56, 44)]); P_([(8, 48), (56, 48), (55, 57), (9, 57)])
    for x, y in ((4, 15), (32, 8), (60, 15)): d.ellipse(((x - 4) * s, (y - 4) * s, (x + 4) * s, (y + 4) * s), fill=255)
    for x in (20, 32, 44): d.ellipse(((x - 2.4) * s, 50 * s, (x + 2.4) * s, 54.8 * s), fill=0)
simbolo("laminas", laminas); simbolo("coroa", coroa)
print("OK ferro")
