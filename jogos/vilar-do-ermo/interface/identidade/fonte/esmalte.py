"""Fecha o esmalte das medalhas: fundo escuro e fundo de olho, metal intacto. python3 esmalte.py (uma vez, depois de medalhas.py)"""
import os, numpy as np; from PIL import Image; import emblemas as E, colorsys
from scipy.ndimage import gaussian_filter
D = os.environ["NOVA_TMP"] + "/classe/"; f = Image.open(D + "medalhas.png")
for i, q in enumerate(E.CLASSES):
    im = f.crop((620 * (i % 3), 620 * (i // 3), 620 * (i % 3) + 620, 620 * (i // 3) + 620)).convert("RGBA"); a = np.asarray(im, float) / 255; c = np.array([int(E.LUZ[q][k:k + 2], 16) for k in (1, 3, 5)]) / 255
    if q == "cacador": c = np.array([.45, .58, .85])
    y, x = np.mgrid[0:620, 0:620]; r = np.hypot(x - 310, y - 310) / 300; rgb = a[..., :3]; l = rgb.max(-1); cr = rgb - rgb.min(-1, keepdims=True); d = c - c.min(); s = cr.max(-1) / (l + 1e-3); par = (cr @ d) / (np.linalg.norm(cr, axis=-1) * np.linalg.norm(d) + 1e-6); lim = (.10, .22) if q == "cacador" else (.30, .50)
    w = np.clip((s - lim[0]) / (lim[1] - lim[0]), 0, 1) * np.clip((par - .90) / .07, 0, 1) * (r < .80); w = gaussian_filter(w, 1.0)[..., None]; vin = (.80 - .50 * np.clip(r / .8, 0, 1) ** 2)[..., None]
    novo = rgb ** 1.55 * vin; g = novo.mean(-1, keepdims=True); novo = np.clip(g + (novo - g) * 1.25, 0, 1); a = np.dstack([rgb * (1 - w) + novo * w, a[..., 3]]); Image.fromarray((a * 255).astype("uint8")).save(D + f"medalha_{q}.png")
# a Fúria sai azulada do Blender: empurra só o líquido para o roxo
g = Image.open(D + "cavaleiro_globo.png").convert("RGBA"); a = np.array(g); h = np.array(g.convert("RGB").convert("HSV")).astype(int); y, x = np.mgrid[0:264, 0:264]
h[..., 0] += 11 * ((h[..., 0] > 150) & (h[..., 1] > 90) & (np.hypot(x - 132, y - 132) < 92)); a[..., :3] = np.array(Image.fromarray(h.clip(0, 255).astype("uint8"), "HSV").convert("RGB")); Image.fromarray(a).save(D + "cavaleiro_globo.png")
