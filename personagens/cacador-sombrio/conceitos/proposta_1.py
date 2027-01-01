"""Caçador Sombrio, proposta 1: A Capa da Lua Nova. Conceito iluminado, não é o modelo do jogo.

    LACAIO_CACHE=<pasta> python3 proposta_1.py --trab <pasta> [--so previa grande jogo apagada capuz contorno vizinhos prancha] [--escala .5] [--amostras 24]
"""
import argparse
import math
import pathlib

import numpy as np

import homem as Hm
import base as Ba
import lua_nova as Ca
import palco as P
import vestes as Ve
from homem import A3

AZ = 14                                                                  # câmera da frente; a figura de costas é vista por 180 + AZ_C
AZ_C = 168


def figura(capuz=True):
    ps = Hm.pose_1()
    f = Ba.Figura(ps)
    Ve.comum(f)
    Ve.cintos(f)
    Ve.couraca(f)
    a = math.radians(AZ)
    P.cara(f, (P.MIRA * math.sin(a), -P.MIRA * math.cos(a), .9))
    P.sobrancelhas(f)
    if not capuz:
        P.cabelo_e_barba(f)
    pa = Ca.veste_capa(f)
    Ve.ombro_direito(f)
    Ca.broche(f)
    if capuz:
        Ca.capuz_posto(f)
    else:
        Ca.capuz_descido(f)
    for b, z, w in ((0, 1215, .55), (105, 1340, .42), (-90, 1320, .36)):
        i = np.argmin(np.hypot(pa.B - b, pa.S[:, 2] - z) + 500 * (np.abs(pa.B) > 260))
        P.luar_perto(f, pa.S[i] / 1000, pa.N[i], w)
    V, N = ps.veste(A3(Ca.CX, -175, Ca.CZ)[None] / 1000, A3(0, -1, 0)[None])
    P.luar_perto(f, V[0], N[0], .30)
    return f


def previa(trab, am, k):
    f = P.cena(figura)
    del f
    for n, az, el, alvo, fov in (("a", AZ, 5, (-.02, 0, .97), 14.5), ("b", AZ_C, 5, (0, 0, .97), 14.5), ("c", 285, 5, (0, 0, .97), 14.5)):
        P.sozinho(trab / f"p_{n}.png", az, (int(760 * k), int(1100 * k)), am, el, alvo, fov)


def perto(trab, am, k):
    P.cena(figura)
    for n, az, el, alvo, fov in (("1", AZ, 4, (-.03, -.05, 1.52), 5.0), ("2", AZ_C, 20, (0, .1, 1.42), 5.6), ("3", AZ, 4, (0, 0, 1.02), 5.4), ("4", AZ, 6, (0, 0, .34), 5.4)):
        P.sozinho(trab / f"z_{n}.png", az, (int(1000 * k), int(1000 * k)), am, el, alvo, fov)


def prancha(trab):
    """Acaba a imagem grande e monta a folha de prova."""
    import folha
    im = P.halo(trab / "grande.png", trab / "_grande.png")
    folha.grava(im, P.AQUI / "proposta_1.png", 4.8e6)
    V, L = 18, 1010
    P.folha_prova(trab, P.AQUI / "prova_1.jpg", [
        ("jogo.png", "câmera do jogo, 42°, costas", L, 770, V, V),
        ("apagada.png", "luar apagado", L, 770, 2 * V + L, V),
        ("capuz.png", "capuz descido", 640, 800, V, 2 * V + 770),
        (None, "64 px: Venâncio, Caçador, Cavaleiro, Bruxa", 2 * L + V - 640 - V, 800, 2 * V + 640, 2 * V + 770)])


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--trab", required=True)
    a.add_argument("--so", nargs="*", default=["grande", "jogo", "apagada", "capuz", "contorno", "vizinhos", "prancha"])
    a.add_argument("--amostras", type=int, default=40)
    a.add_argument("--escala", type=float, default=1.0)
    a = a.parse_args()
    trab = pathlib.Path(a.trab)
    trab.mkdir(parents=True, exist_ok=True)
    k, am = a.escala, a.amostras
    px = lambda x, y: (int(x * k), int(y * k))  # noqa: E731
    if "previa" in a.so:
        previa(trab, am, k)
    if "perto" in a.so:
        perto(trab, am, k)
    if "jogo" in a.so or "contorno" in a.so:
        P.cena(figura)
        if "jogo" in a.so:
            P.sozinho(trab / "jogo.png", AZ_C, px(1010, 770), am, 42, (0, 0, .86), 8.6, dist=14)
        if "contorno" in a.so:
            P.contorno(trab / "c.png", AZ, 5)
            P.contorno(trab / "cj.png", AZ_C, 42)
    if "apagada" in a.so:
        P.cena(figura, aceso=False)
        P.grande(trab / "apagada.png", AZ, px(1010, 770), am, vira=AZ - AZ_C)
    if "capuz" in a.so:
        P.cena(figura, capuz=False)
        P.sozinho(trab / "capuz.png", 30, px(640, 800), am, 6, (0, 0, 1.36), 7.6)
    if "grande" in a.so:
        P.cena(figura)
        P.grande(trab / "grande.png", AZ, px(2300, 1800), am, vira=AZ - AZ_C)
    if "vizinhos" in a.so:
        P.vizinhos(trab)
    if "prancha" in a.so:
        prancha(trab)


if __name__ == "__main__":
    main()
