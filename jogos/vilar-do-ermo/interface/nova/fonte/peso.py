"""Quanto pesa cada peça se for para o jogo: WebP com perda, no tamanho em que seria usada."""
import io, os, sys
from PIL import Image
T = os.environ.get("NOVA_TMP", "/tmp/claude-0/s/801518026779/scratchpad/nova")
def kb(im, q=82): b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6, alpha_quality=85); return len(b.getvalue()) / 1024
tot = mem = 0
for n, cx, esc in (("luta_peca", 1, .75), ("topo", 1, .75), ("cripta", 0, .625), ("arvore_cena", 0, .625), ("ramo_cena", 0, .625), ("mapa_cena", 0, .75), ("bolsa", 1, .75), ("botao", 1, .75), ("placa", 1, .75)):
    im = Image.open(f"{T}/{n}.png"); im = im.convert("RGBA" if cx else "RGB")
    if n == "luta_peca": im = im.crop((720, 330, 2560, 1184))
    im = im.resize((int(im.width * esc), int(im.height * esc)), Image.LANCZOS); k = kb(im); m = im.width * im.height * 4 / 1048576; tot += k; mem += m; print(f"{n:12} {im.size} {k:6.0f} KB  {m:5.1f} MB de vídeo sem compressão")
k = sum(kb(Image.open(f"{T}/ic/{f}").convert("RGB").resize((160, 160), Image.LANCZOS)) for f in os.listdir(T + "/ic") if f.endswith(".png")); print(f"14 desenhos de 160 px {k:.0f} KB"); tot += k
A = os.path.dirname(os.path.abspath(__file__)) + "/letras/"; k = sum(os.path.getsize(A + f) for f in os.listdir(A) if f.endswith("ttf")) / 1024; print(f"letras {k:.0f} KB"); tot += k; print(f"total {tot/1024:.2f} MB")
