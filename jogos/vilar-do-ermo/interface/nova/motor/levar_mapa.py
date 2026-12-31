"""Da mesa fotografada ($NOVA_TMP/motor/mapa_*.png) para o jogo: os dois fundos e as marcas soltas.
python3 motor/levar_mapa.py ; depois interface/fonte/folhas.py."""
import os
from pathlib import Path
from PIL import Image
T = Path(os.environ["NOVA_TMP"]) / "motor"; P = Path(__file__).resolve().parents[2] / "pecas/mapa"
for de, para in (("fundo", "mapa"), ("missoes", "missoes")):
    Image.open(T / f"mapa_{de}.png").convert("RGB").resize((1600, 1200), Image.LANCZOS).save(P / f"{para}.jpg", quality=88, optimize=True)
im = Image.open(T / "mapa_pecas.png").convert("RGBA")
# centro na fotografia (metade dos píxeis), lado do recorte e quanto ele foge para a direita, por causa da sombra
for n, x, lado, foge in (("lacre_por_vencer", 80, 176, 18), ("lacre_vencida", 230, 176, 18), ("lacre_mosteiro", 380, 176, 18), ("prego", 500, 76, 4), ("prego_feito", 570, 76, 4), ("mare", 690, 150, 0)):
    c = x + foge; q = im.crop([int(k * 2) for k in (c - lado / 2, 90 - lado / 2, c + lado / 2, 90 + lado / 2)]); k = 1 if lado < 100 else .8
    q.resize((int(lado * 2 * k),) * 2, Image.LANCZOS).save(P / f"{n}.png", optimize=True)
print("OK levar_mapa")
