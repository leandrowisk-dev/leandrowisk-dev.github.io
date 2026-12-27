"""As fotografias da prancha: três quartos com o Venâncio, costas, câmera do jogo e silhueta."""
import math
import pathlib

import numpy as np

import campo as C
from corpo import giro

AZ = {1: 28, 2: 26, 3: 24}                                             # azimute da câmera grande
VEN = {1: (-1.34, .60), 2: (-1.42, .60), 3: (-1.22, .60)}              # Venâncio, no quadro da câmera (x, fundo)


def terreiro(Z):
    """Terra batida que se perde no escuro, com pedras miúdas."""
    n = 420
    r = np.linspace(0, 1, n) ** 1.7 * 26
    a = np.linspace(0, 2 * math.pi, 360, endpoint=False)
    P = np.stack([(r[:, None] * np.cos(a)).ravel(), (r[:, None] * np.sin(a)).ravel(), np.zeros(n * 360)], 1)
    q = (P * 1000).astype(np.float32)
    P[:, 2] = -.007 + .010 * C.ruido(q, 900, 1) + .005 * C.ruido(q, 260, 2) + .003 * C.ruido(q, 90, 3)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(360), indexing="ij")
    F = np.stack([i * 360 + j, (i + 1) * 360 + j, (i + 1) * 360 + (j + 1) % 360, i * 360 + (j + 1) % 360], -1).reshape(-1, 4)
    Z.malha("chao", P, F, "chao")
    rg = np.random.default_rng(4)
    V, G, k = [], [], 0
    for _ in range(120):
        an, d = rg.uniform(0, 2 * math.pi), rg.uniform(.7, 6)
        s_ = rg.uniform(.010, .036) * (1.7 if rg.uniform() < .08 else 1)
        u = np.linspace(0, math.pi, 9)
        w = np.linspace(0, 2 * math.pi, 14, endpoint=False)
        B = np.stack([np.sin(u)[:, None] * np.cos(w), np.sin(u)[:, None] * np.sin(w), np.cos(u)[:, None] * np.ones(14)], -1).reshape(-1, 3)
        B = B * (1 + .22 * C.ruido((B * 500 + rg.uniform(0, 9000, 3)).astype(np.float32), 420, 7))[:, None] * rg.uniform(.6, 1.2, 3) * [1, 1, .6] * s_
        B = B @ giro((0, 0, 1), rg.uniform(0, 360)).T + [d * math.cos(an), d * math.sin(an), -.004]
        ii, jj = np.meshgrid(np.arange(8), np.arange(14), indexing="ij")
        V.append(B)
        G.append(np.stack([ii * 14 + jj, (ii + 1) * 14 + jj, (ii + 1) * 14 + (jj + 1) % 14, ii * 14 + (jj + 1) % 14], -1).reshape(-1, 4) + k)
        k += len(B)
    Z.malha("chao_pedras", np.vstack(V), np.vstack(G), "pedra")


def luzes(Z, az, k=1.0, contra=1.0):
    """Principal quente, alta, da esquerda da câmera; duas contraluzes frias; ambiente para o metal ter o que refletir."""
    Z.tirar("luz")
    R = Z.Matrix.Rotation(math.radians(az), 3, "Z")
    p = Z.Vector((0, 0, 1.15))
    Z.luz("AREA", p + R @ Z.Vector((-3.0, -3.4, 3.1)), p + Z.Vector((0, 0, .2)), 330 * k, .9, (1, .915, .79))
    Z.luz("AREA", p + R @ Z.Vector((3.2, 3.0, 2.5)), p + Z.Vector((0, 0, .15)), 620 * k * contra, 1.1, (.64, .78, 1))
    Z.luz("AREA", p + R @ Z.Vector((-3.4, 2.8, 1.9)), p, 330 * k * contra, 1.0, (.68, .80, 1))
    Z.luz("AREA", p + R @ Z.Vector((3.4, -4.2, .5)), p, 46 * k, 2.6, (.75, .85, 1))
    Z.ambiente("#7C89A2", .30, Z.NEVOA, Z.NOITE)


def tudo(a, propostas, frio, aqui):
    import bpy  # noqa: F401
    import cena as Z
    trab = pathlib.Path(a.trab)
    trab.mkdir(parents=True, exist_ok=True)
    if set(a.so) - {"folha"}:
        for n in a.prop:
            Z.limpar()
            Z.materiais()
            f = propostas[n]()
            f.monta(Z, frio(n))
            print("[cavaleiro] montado", n, flush=True)
            uma(Z, n, trab, a.so, a.amostras, a.escala)
            print("[cavaleiro] pronto", n, flush=True)
    if "folha" in a.so:
        import folha
        folha.compor(trab, aqui)


def uma(Z, n, trab, quais, am, k):
    import bpy
    c = Z.Vector((0, 0, 1.08))
    if "silhueta" in quais:
        for q, az, el in (("sil", {1: 60, 2: 12, 3: 20}[n], 5), ("silj", 205, 42)):
            al = c + Z.Vector((math.cos(math.radians(az)), math.sin(math.radians(az)), 0)) * ({1: -.22}.get(n, 0) if q == "sil" else 0)
            Z.camera(al + Z.orbita(az, el, 14), al, escala=2.75)
            Z.silhueta(trab / f"{q}_{n}.png", (640, 640))
    terreiro(Z)
    if "apresenta" in quais:
        az = AZ[n]
        x, y = VEN[n]
        co, se = math.cos(math.radians(az)), math.sin(math.radians(az))
        Z.personagem("venancio-cardo", "idle-loop", .3, (x * co - y * se, x * se + y * co, 0), az + 8)
        luzes(Z, az)
        dx = {1: -.44, 2: -.44, 3: -.42}[n]
        al = Z.Vector((dx * co, dx * se, 1.09))
        Z.camera(al + Z.orbita(az, -1.2, 9.5), al, fov={1: 16.4, 2: 17.2, 3: 15.8}[n])
        Z.render(trab / f"ap_{n}.png", (int(1800 * k), int(1800 * k)), am, .30)
        for o in [o for o in bpy.data.objects if o.name.startswith("escala_")]:
            o.hide_render = True
    if "costas" in quais:
        az = 206
        luzes(Z, az, 1.05)
        Z.camera(c + Z.orbita(az, 9, 9.5), c, fov=15.6)
        Z.render(trab / f"co_{n}.png", (int(1200 * k), int(1350 * k)), am, .30)
    if "jogo" in quais:
        for q, az in (("jc", 200), ("jf", 20)):
            luzes(Z, az, 1.05)
            Z.camera(Z.Vector((0, 0, .95)) + Z.orbita(az, 42, 14), (0, 0, .95), fov=32)
            r = Z.bpy.context.scene.render
            r.use_border, r.use_crop_to_border = True, True
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = .38, .62, .30, .72
            Z.render(trab / f"{q}_{n}.png", (int(2560 * k), int(1440 * k)), am, .15)
            r.use_border = r.use_crop_to_border = False
