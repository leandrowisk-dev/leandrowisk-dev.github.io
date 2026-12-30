"""Prova da varinha modelada (`kits/glb/arma_varinha_t1.glb`), ao lado do desenho A de `varinha_3.jpg`. Grava só `varinha_3_modelo.jpg`.

    LACAIO_CACHE=<pasta> BRUXA_TRAB=<pasta> python3 varinha_3_modelo.py --trab <pasta> [--de <pasta com cheia.glb e leve.glb>] [--que solo mao pega lancar jogo folha]

A varinha entra pelo osso da mão direita, como no jogo: se o encaixe estivesse errado, via-se na mão.
"""
import argparse
import pathlib
import sys

import numpy as np

import varinha_3 as X
from varinha_3 import A3, Q, VEN, Z, bpy

sys.path.append(str(VEN / "kits"))
import varinha as KV  # noqa: E402

GLB = dict(cheia=VEN / "kits/glb" / f"{KV.NOME}.glb", leve=VEN / "kits/glb_leve" / f"{KV.NOME}.glb")
OSSO = KV.OSSO
B3, MEIO = np.array(KV.EIXOS, float).T, np.array(KV.MEIO, float)
_desenho, _empunha = X.varinha, Q.empunha


def empunha(e, *a):
    """A mesma pose, mas a varinha vai para onde o osso a leva, e não para onde a pose a queria."""
    _empunha(e, *a)
    H = e.R["RightHand"] @ e.rest[OSSO][:3, :3]
    return H @ B3, e.p["RightHand"] + H @ MEIO


class Modelo:
    """Faz de `Conjunto`: monta o .glb pronto no lugar pedido."""
    lume = A3(.4, 0, 288)

    def __init__(s, versao):
        s.versao = versao

    def monta(s, R=np.eye(3), t=(0, 0, 0)):
        antes = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(GLB[s.versao]))
        novos = [o for o in bpy.data.objects if o not in antes]
        arm = next(o for o in novos if o.type == "ARMATURE")
        ma = next(o for o in novos if o.type == "MESH" and o.name.startswith(KV.NOME))
        osso, W = np.array(arm.matrix_world) @ np.array(arm.data.bones[OSSO].matrix_local), np.array(ma.matrix_world)
        E, M = np.eye(4), np.eye(4)
        E[:3, :3], E[:3, 3], M[:3, :3], M[:3, 3] = B3, MEIO, R, t
        ma.modifiers.clear()
        ma.parent = None
        ma.matrix_world = Z.Matrix((M @ np.linalg.inv(osso @ E) @ W).tolist())
        ma.name = "fig_varinha"
        for o in novos:
            if o is not ma:
                bpy.data.objects.remove(o, do_unlink=True)


def folha(trab):
    from PIL import Image, ImageDraw

    import folha as Fl
    L, M, G = 1000, 20, 16
    w = (L - 2 * M - G) // 2
    T = Image.new("RGB", (L, 6000), (21, 23, 29))
    d = ImageDraw.Draw(T)
    d.text((M, 18), "Varinha de osso: o modelo do jogo", font=Fl.letra(46), fill=(241, 238, 228))
    for i, t in enumerate(("O desenho", "O modelo")):
        d.text((M + i * (w + G), 90), t, font=Fl.letra(34), fill=(90, 226, 186))
    y = 140

    def fila(nomes, alt, legs):
        nonlocal y
        u = (L - 2 * M - (len(nomes) - 1) * G) // len(nomes)
        for i, (n, l) in enumerate(zip(nomes, legs)):
            T.paste(Fl.recorta(Image.open(trab / f"{n}.png").convert("RGB"), u, alt), (M + i * (u + G), y))
            d.text((M + i * (u + G), y + alt + 5), l, font=Fl.letra(22), fill=(178, 182, 190))
        y += alt + 42
    fila(("solo_A", "solo_cheia"), 600, ("", ""))
    fila(("punho_A", "punho_cheia"), 600, ("Punho", "Punho"))
    fila(("ponta_A", "ponta_cheia"), 600, ("Ponta", "Ponta"))
    fila(("pega_A_60", "pega_cheia_60"), 370, ("Como ele segura", "Como ele segura"))
    fila(("pega_A_12", "pega_cheia_12"), 340, ("Vista de cima", "Vista de cima"))
    fila(("mao_cheia",), 960, ("O modelo na mão dele",))
    fila(("lancar_cheia",), 960, ("Lançando, de braço estendido",))
    fila(("jf_cheia", "jc_cheia", "jf_leve", "jc_leve"), 300, ("No jogo", "De costas", "Versão leve", "Leve, de costas"))
    fila(("punho_leve", "ponta_leve"), 600, ("Versão leve, de perto", "Versão leve, de perto"))
    T = T.crop((0, 0, L, y + 8))
    print("[folha]", T.size)
    Fl.grava(T, X.AQUI / "varinha_3_modelo.jpg", 3.0e6)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--trab", required=True)
    a.add_argument("--de", type=pathlib.Path)
    a.add_argument("--so", nargs="*", default=["A", "cheia", "leve"])
    a.add_argument("--que", nargs="*", default=["solo", "mao", "pega", "lancar", "jogo", "folha"])
    a.add_argument("--k", type=float, default=.55)
    a.add_argument("--am", type=int, default=36)
    a = a.parse_args()
    trab = pathlib.Path(a.trab)
    trab.mkdir(parents=True, exist_ok=True)
    if a.de:
        GLB.update(cheia=a.de / "cheia.glb", leve=a.de / "leve.glb")
    Q.empunha = empunha
    solo = X.solo
    for q in a.so:
        X.varinha = _desenho if q == "A" else Modelo
        if "solo" in a.que:
            solo(q, trab, a.k, a.am)
        X.na_mao(q, trab, a.k, a.am, [x for x in a.que if x in dict(A=("pega",), leve=("jogo",)).get(q, a.que)])
    if "folha" in a.que:
        folha(trab)


if __name__ == "__main__":
    main()
