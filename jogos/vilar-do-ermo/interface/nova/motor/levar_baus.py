"""Da mesa fotografada ($NOVA_TMP/motor/baus_*.png) para o jogo. Depois, interface/fonte/folhas.py (ou a cópia das duas imagens).
A 1280 de largo, a medida da tela, para a tela dos baús caber na memória de vídeo. Dos abertos só vai a parte com baús: o recorte é
`TelaDasOndas.ABERTOS`."""
import os
from pathlib import Path
from PIL import Image
T = Path(os.environ["NOVA_TMP"]) / "motor"; P = Path(__file__).resolve().parents[2] / "pecas/mapa"
for de, para, corte in (("fechados", "baus", None), ("abertos", "baus_abertos", (44, 230, 884, 766))):
    im = Image.open(T / f"baus_{de}.png").convert("RGB").resize((1280, 960), Image.LANCZOS)
    (im.crop(corte) if corte else im).save(P / f"{para}.jpg", quality=92, optimize=True)
print("OK levar_baus")
