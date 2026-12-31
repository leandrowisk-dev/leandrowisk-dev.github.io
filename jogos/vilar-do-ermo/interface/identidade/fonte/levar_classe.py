"""O que é de cada classe, dos renders para interface/pecas/classe/<classe>, donde fonte/folhas.py faz classe_<classe>.png.
NOVA_TMP=... python3 levar_classe.py [classe ...]   (os renders são de pecas_de_classe.py e medalhas.py)"""
import os, shutil, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter
T = Path(os.environ["NOVA_TMP"]) / "classe"; P = Path(__file__).resolve().parents[2] / "pecas"
def sombra(im, desce=3, raio=5, forca=.7):
    a = ImageChops.offset(im.getchannel("A"), 0, desce).filter(ImageFilter.GaussianBlur(raio)).point(lambda v: int(v * forca)); f = Image.new("RGBA", im.size, (0, 0, 0, 255)); f.putalpha(a); f.alpha_composite(im); return f
for q in () if __name__ != "__main__" else sys.argv[1:] or ("necromante", "cavaleiro"):
    D = P / "classe" / q; D.mkdir(parents=True, exist_ok=True); ler = lambda n: Image.open(T / f"{n}.png").convert("RGBA"); guarda = lambda im, n: im.save(D / f"{n}.png", optimize=True)
    guarda(sombra(ler(q + "_remate")), "ponta"); guarda(sombra(ler(q + "_coroa")), "coroa"); guarda(sombra(ler("medalha_" + q), 8, 12, .8).resize((216, 216), Image.LANCZOS), "emblema")
    if q == "necromante":                      # o lacaio: a caveira com a moicana, e a riscada de quem não tem corpo no chão
        for de, para in (("moldura/cranio", "conta"), ("botao/sem_corpo", "falta")):
            if (P / f"{de}.png").exists(): shutil.move(P / f"{de}.png", D / f"{para}.png")
    for a, b in ((f"{q}_conta", "conta"), (f"{q}_conta_vaga", "conta_vaga"), *((("tambor", "tambor"), ("tambor_bate", "tambor_bate")) if q == "cavaleiro" else ())):
        if (T / f"{a}.png").exists(): guarda(sombra(ler(a), 2, 3), b)
if __name__ == "__main__": print("OK classe")
