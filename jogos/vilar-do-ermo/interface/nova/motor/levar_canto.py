"""Põe o canto refeito da mesa ($NOVA_TMP/motor/mapa_canto.png, de `mapa.py canto`) no fundo do mapa que já está em interface/pecas."""
import os; from pathlib import Path; from PIL import Image, ImageFilter
P = Path(__file__).resolve().parents[2] / "pecas/mapa/mapa.jpg"
novo = Image.open(Path(os.environ["NOVA_TMP"]) / "motor/mapa_canto.png").convert("RGB"); velho = Image.open(P).convert("RGB").resize(novo.size)
w, h = novo.size; m = Image.new("L", novo.size, 0); m.paste(255, (0, int(h * 0.68), int(w * 0.145), int(h * 0.935))); m = m.filter(ImageFilter.GaussianBlur(8)); m.paste(255, (0, int(h * 0.70), int(w * 0.13), int(h * 0.92)))
velho.paste(novo, (0, 0), m.filter(ImageFilter.GaussianBlur(3))); velho.save(P, quality=90, optimize=True); print("mapa.jpg", P.stat().st_size)
