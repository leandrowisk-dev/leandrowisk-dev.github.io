"""Da porta em ferro e da luz branca ($NOVA_TMP/motor, de motor_porta.py) para o jogo: a pintura, a luz e de quem é cada ponto dela.
NOVA_TMP=... python3 levar_porta.py ; depois ../../fonte/folhas.py. A ordem dos caminhos é a de `projeto/interface/lugares_da_arvore.gd`."""
import json, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
T = Path(os.environ["NOVA_TMP"]) / "motor"; P = Path(__file__).resolve().parents[2] / "pecas/porta"; P.mkdir(exist_ok=True)
ORDEM = {"arvore": ["golpe", "estilhaco", "corrente", "erguer", "avancar", "cortejo", "estalar", "cova_antiga", "sopro", "vela_posta", "apagar", "oficio_de_trevas", "ossario_aberto"],
         "ramo": ["meio", "a1", "a1_0", "a1_1", "a2", "a2_0", "a2_1", "t_0", "t_1", "t_2"]}
NOME = {"arvore": "porta", "ramo": "ferragem"}; W, H, S = 1280, 592, 4


def de_quem(curvas, ordem):
    """Vermelho = o caminho mais perto (vezes 16); verde = quanto dele já se andou, da raiz à ponta. A tábua entre dois caminhos fica do mais perto."""
    yy, xx = np.mgrid[0:H // S, 0:W // S].astype("float32"); xx = xx * S + S / 2; yy = yy * S + S / 2; perto = np.full(xx.shape, 1e9, "float32"); quem = np.zeros(xx.shape, "uint8"); anda = np.zeros(xx.shape, "float32")
    for i, nome in enumerate(ordem):
        for c in curvas[nome]:
            c = np.array(c[::2] + [c[-1]], "float32")
            for j, (x, y, r) in enumerate(c): d = np.hypot(xx - x, yy - y) - r; m = d < perto; perto[m] = d[m]; quem[m] = i; anda[m] = j / (len(c) - 1)
    return Image.fromarray(np.dstack([quem * 16 + 8, (anda * 255).astype("uint8"), np.zeros_like(quem)]).astype("uint8")), Image.fromarray(perto)


for v, n in NOME.items():
    f = Image.open(T / f"{v}_ferro.png").convert("RGB").resize((1600, 740), Image.LANCZOS); f.save(P / f"{n}.jpg", quality=86, optimize=True)
    d = np.asarray(Image.open(T / f"{v}_luz.png").convert("L").resize((1600, 740), Image.LANCZOS), "float32") / 255
    fio = Image.fromarray((np.clip(d, 0, 1) * 255).astype("uint8")); brilho = np.asarray(fio.filter(ImageFilter.GaussianBlur(14)), "float32") / 255 * .75 + np.asarray(fio.filter(ImageFilter.GaussianBlur(5)), "float32") / 255 * .35      # o ar à volta do sulco também acende
    quem, perto = de_quem(json.load(open(T / f"{v}_curvas.json")), ORDEM[v]); longe = np.asarray(perto.resize((1600, 740), Image.BICUBIC), "float32")
    fica = np.exp(-np.clip(longe - 4, 0, None) ** 2 / (2 * 26 ** 2))                                     # a luz morre antes de chegar ao caminho do lado: sem isto acabava a direito
    Image.fromarray((np.clip(1 - (1 - d) * (1 - np.clip(brilho, 0, 1)), 0, 1) * fica * 255).astype("uint8")).save(P / f"{n}_luz.jpg", quality=84, optimize=True)
    quem.save(P / f"{n}_quem.png", optimize=True)
print("OK porta")
