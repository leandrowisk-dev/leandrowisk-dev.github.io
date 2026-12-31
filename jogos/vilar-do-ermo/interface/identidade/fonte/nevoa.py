"""Acaba a capa: névoa pela distância, lume e fumo sobre a vila, brilho. python3 nevoa.py [r] -> $NOVA_TMP/capa.png"""
import sys, os, json; import numpy as np; from PIL import Image, ImageFilter; from scipy.ndimage import gaussian_filter, zoom
import lume
T = os.environ["NOVA_TMP"]; r = "r" in sys.argv; a = np.asarray(Image.open(T + ("/capa_r.png" if r else "/capa_cena.png")).convert("RGB"), float) / 255; H, W = a.shape[:2]; y, x = np.mgrid[0:H, 0:W]; X, Y = x / W * 1280, y / H * 592
z = np.asarray(Image.open(T + "/capa_longe.png").convert("I;16") if Image.open(T + "/capa_longe.png").mode.startswith("I") else Image.open(T + "/capa_longe.png").convert("L"), float); z = z / z.max() if z.max() > 1 else z; z = np.asarray(Image.fromarray(z.astype("float32")).resize((W, H), 1)) * 1600; ceu = z > 1300
n = lume.ruido(X / 170 + 5, Y / 46 + 5, 3, 6, .6)
f = np.clip((1 - np.exp(-np.clip(z - 26, 0, 9e9) / 430)) * (.62 + .85 * n), 0, .93); baixo = np.exp(-((Y - 392) / 46) ** 2) * np.clip((z - 40) / 90, 0, 1) * (z < 330) * np.clip(n * 1.6 - .35, 0, 1) * .85; f = np.where(ceu, 0, 1 - (1 - f) * (1 - baixo)); f = gaussian_filter(f, .8)
quente = np.exp(-(((X - 672) / 330) ** 2 + ((Y - 352) / 120) ** 2))[..., None]; cor = np.array([.150, .125, .150]) * (1 - quente) + np.array([.50, .235, .115]) * quente
a = a * (1 - f[..., None]) + cor * f[..., None]
F = json.load(open(T + "/capa_fogos.json")); luz = np.zeros_like(a); s = W / 1280; rs = np.random.RandomState(4)
def cola(dst, im, cx, by, modo):
    h, w = im.shape[:2]; x0, y0 = int(cx - w / 2), int(by - h); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    p = im[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; q = dst[Y0:Y1, X0:X1]; q[:] = 1 - (1 - q) * (1 - p) if modo == "luz" else q * (1 - p[..., 3:]) + p[..., :3] * p[..., 3:]
# fumo da vila, a inclinar-se com o vento
for i, (fx, fy, t, d) in enumerate([q for q in F if 180 < q[3] and q[2] > 20]):
    h, w = int(250 * s * (t / 60) ** .4), int(210 * s); v, u = np.mgrid[0:h, 0:w]; v = 1 - v / h; u = u / w; m = .28 + .42 * v ** 1.3; la = .06 + .19 * v; q = lume.ruido(u * 5 + i * 7 - v * 2, v * 4 + 3, 60 + i, 6, .62); al = np.exp(-((u - m - (q - .5) * .22) / la) ** 2) * np.clip(q * 2.6 - .50, 0, 1) * np.clip(1 - v, 0, 1) ** .5 * np.clip(v * 14, 0, 1) * .95; q2 = np.exp(-v * 5)[..., None]; c = np.array([.055, .044, .050]) * (1 - q2) + np.array([.62, .22, .06]) * q2; cola(a, np.dstack([c, al * (z[min(H - 1, int(fy * s)), min(W - 1, int(fx * s))] > 100)]), fx * s + (.5 - .28) * w, fy * s + 3, "fumo")
for i, (fx, fy, t, d) in enumerate(F):
    if not (-40 < fx < 1320): continue
    m = np.zeros_like(a); livre = (z > d * .93)[..., None]
    if d > 180 and t > 20: h = int(t * s * 1.9); w = int(h * 1.7); cola(m, lume.labareda(w, h, 40 + i), fx * s, fy * s + h * .16, "luz")
    elif d > 30: h = int(max(7, t * 1.5) * s); cola(m, lume.labareda(h, h, 40 + i), fx * s, fy * s + 2, "luz")
    else: h = int(t * 1.30 * s); w = int(t * .74 * s); cola(m, lume.labareda(w, h, 90 + i), fx * s, fy * s + h * .13, "luz"); livre = 1.0
    luz = 1 - (1 - luz) * (1 - m * livre)
brilho = sum(gaussian_filter(luz, (k * s, k * s, 0)) * w for k, w in ((3, .55), (12, .65), (40, .75))); al = luz.max(-1, keepdims=True); a = a * (1 - al * .85) + luz; a = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(brilho, 0, 1))
for _ in range(120): fx, fy = rs.uniform(0, 1280), rs.uniform(150, 580); g = rs.uniform(.5, 1.15); k = int(5 * s); yy, xx = np.mgrid[-k:k, -k:k]; d = np.exp(-((xx + yy * .4) / (g * s)) ** 2 - (yy / (g * s * 1.9)) ** 2)[..., None] * np.array([1., .50, .14]) * rs.uniform(.3, .9) * (abs(fx - 640) > 150 or rs.rand() < .35); cola(a, d, fx * s, fy * s, "luz")
a = np.clip(a, 0, 1); a = a * (1 - .42 * np.clip(np.hypot((X - 640) / 760, (Y - 320) / 400) - .62, 0, 1)[..., None] * 1.6); Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).save(T + "/capa" + ("_n" if r else "") + ".png")
