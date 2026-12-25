"""O crânio do lacaio sem o risco aceso: repinta só esse bloco do atlas, com o código e os dados assados do lacaio.

    python3 cranio_sem_risco.py MAT        # MAT = a pasta `_mat` que `lacaio-do-ermo/materiais.py tudo` deixa (base_*.npz e raios_*.npz)

Grava `cranio_sem_risco/<versão>_<mapa>.png`. Só é preciso correr de novo se a pintura do lacaio mudar: `modelo.py` lê os PNG.
Sem o risco, a tinta e a luz ficam em zero: aparecem as suturas, que já estavam pintadas por baixo. As órbitas não mudam.
"""
import os
import pathlib
import sys
import tempfile

import numpy as np
from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent
LACAIO = AQUI.parent / "lacaio-do-ermo"
sys.path[:0] = [str(LACAIO), str(AQUI.parents[1] / "estudio")]
BLOCO = (464, 528, 304, 496)                                  # x, y (do alto), largura, altura em px de 1024: múltiplos de 16


def principal(mat):
    import materiais as MT
    import pintura as PT
    PT.risco_sdf = lambda p, CR: (np.full(len(p), 99.0), np.zeros(len(p)), 1.0)
    MT.QUALI = {"cheia": 100, "leve": 100}
    (AQUI / "cranio_sem_risco").mkdir(exist_ok=True)
    for v in ("cheia", "leve"):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            for f in (f"base_{v}.npz", f"raios_{v}.npz"):
                os.symlink(pathlib.Path(mat).resolve() / f, d / f)
            MT.pintar(v, None, d)
            k = 1024 // MT.LADO[v]
            x, y, w, h = (q // k for q in BLOCO)
            for m in ("cor.jpg", "normal.jpg", "orm.jpg", "emissao.png"):
                a = np.asarray(Image.open(d / f"mapas_{v}" / f"lacaio_{m}").convert("RGB"))[y:y + h, x:x + w]
                Image.fromarray(a).save(AQUI / "cranio_sem_risco" / f"{v}_{m[:-4]}.png", optimize=True)


if __name__ == "__main__":
    principal(sys.argv[1])
