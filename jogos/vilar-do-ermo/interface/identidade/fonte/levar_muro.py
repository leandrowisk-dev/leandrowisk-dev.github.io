"""Do muro renderizado ($NOVA_TMP/motor/muro_<classe>.png, de motor_heroi.py) para o jogo: o muro de todos, com o arco às escuras, e o que
se vê dentro do arco de cada classe, com a beira esfumada. Quem os junta é `ficha_do_heroi.gd`, que desenha o arco em JANELA.
python3 levar_muro.py            -> pecas/fundo/muro.jpg, pecas/fundo/arco_necromante.png e, só para os testes, pecas/classe/cavaleiro/arco_cavaleiro.png"""
import os; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw, ImageFilter
T = Path(os.environ["NOVA_TMP"]) / "motor"; P = Path(__file__).resolve().parents[2] / "pecas"
CX, CY, RAIO, FUNDO = 632, 270, 128, 538          # o vão do arco, nas contas da tela de 1280 x 720
JANELA = (482, 130, 782, 545)


def vao(tam, folga, macio):
    k = tam[0] / 1280 * 2; m = Image.new("L", (tam[0] * 2, tam[1] * 2), 0); d = ImageDraw.Draw(m); r = RAIO + folga
    d.ellipse([(CX - r) * k, (CY - r) * k, (CX + r) * k, (CY + r) * k], fill=255); d.rectangle([(CX - r) * k, CY * k, (CX + r) * k, FUNDO * k], fill=255)
    return m.resize(tam, Image.LANCZOS).filter(ImageFilter.GaussianBlur(macio * tam[0] / 1280))


def arco(slug, para):
    im = Image.open(T / f"muro_{slug}.png").convert("RGB"); k = im.width / 1280
    if slug == "necromante":      # a luz de trás acaba a direito no alto do vão: continua-se para cima, a morrer
        a = np.asarray(im, np.float32).copy(); x0, x1 = int((CX - 120) * k), int((CX + 120) * k); faixa = a[:, x0:x1].mean((1, 2)); de = int(180 * k); borda = de + int(np.argmax(np.diff(faixa[de:int(210 * k)]))) + 2
        tom = a[borda + 4:borda + 22, x0:x1].mean((0, 1)); escuro = a[int(150 * k):borda - 4, x0:x1] @ np.float32((.3, .59, .11)); alto = np.arange(borda)[:, None, None]; cai = np.clip((alto - 128 * k) / (borda - 128 * k), 0, 1) ** 1.3
        a[:borda] = np.minimum((a[:borda] @ np.float32((.3, .59, .11)))[..., None] / max(escuro.mean(), 1), 1.35) * tom * cai; im = Image.fromarray(np.uint8(np.clip(a, 0, 255)))
    im.putalpha(vao(im.size, 0, 2.2)); im.crop([round(v * k) for v in JANELA]).save(para, optimize=True); print(para.name, para.stat().st_size)


if __name__ == "__main__":
    im = Image.open(T / "muro_necromante.png").convert("RGB"); a = np.asarray(im, np.float32); h, w, _ = a.shape; k = w / 1280
    # a luz dele escorre para as pedras: no muro de todos fica só o claro, sem cor (a cor volta com a luz da classe, no jogo)
    y, x = np.mgrid[:h, :w] / k; perto = np.clip(1.6 - np.hypot((x - CX) / 190, (y - 340) / 260), 0, 1)[..., None]; lum = a @ (.3, .59, .11); verde = np.clip((np.minimum(a[..., 1], a[..., 2]) - a[..., 0]) / 14, 0, 1)[..., None]
    a = a * (1 - perto * verde) + (lum[..., None] * (1.04, 1.0, .95)) * perto * verde
    dentro = np.asarray(vao(im.size, 0, 2.2), np.float32)[..., None] / 255; a = a * (1 - dentro) + np.float32((5, 4, 4)) * dentro
    Image.fromarray(np.uint8(np.clip(a, 0, 255))).save(P / "fundo/muro.jpg", quality=87, optimize=True); print("muro.jpg", (P / "fundo/muro.jpg").stat().st_size)
    arco("necromante", P / "fundo/arco_necromante.png")
    if (T / "muro_cavaleiro.png").exists(): arco("cavaleiro", P / "classe/cavaleiro/arco_cavaleiro.png")
