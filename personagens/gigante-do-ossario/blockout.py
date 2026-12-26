"""Boneco de volumes do Gigante do Ossário: blocos simples nas medidas do design, já com os 20 ossos.

    python3 blockout.py            # blockout.jpg (folha de prova)
    python3 blockout.py conceito   # conceito.png (uma imagem, com crânios e ossos compridos de verdade)
    python3 blockout.py conceito proposta conceito_proposta.png   # a mesma imagem, com as medidas da proposta
    python3 blockout.py medir      # só os números usados em blockout.md

Frente = -Y, esquerda dele = +X, metros. Cada bloco é rígido num osso só.
Dois jogos de medidas: DESENHO (o design, à letra) e PROPOSTA (o que eu mudaria).
"""
import json
import math
import os
import pathlib
import sys
import tempfile

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
PERSONAGENS = AQUI.parent
sys.path.insert(0, str(PERSONAGENS.parent / "estudio"))
import blender_lib as BL  # noqa: E402

DESIGN = json.loads((AQUI / "design.json").read_text(encoding="utf-8"))
CAMERA, CAMPO, LONGE, MIRA = 42.0, 32.0, 14.0, 0.9            # a câmera do jogo (personagens/fila.md)
CHAO = "#3E3D38"
LINHAS = 4                                                   # processadores do render

DESENHO = dict(
    meia=1.25, meio_z=3.50, ponta_z=3.30, canto=0.25, pende=0.20, frente=0.45, tras=0.45, lombo=False, cobertura=(9, 2),
    cranios=5, topos=[], nicho=(0.24, 0.26), luz_no_chao=False, pilar=0.32, pe_frente=0.0, guarda=False)
PROPOSTA = dict(
    meia=1.32, meio_z=3.60, ponta_z=3.25, canto=0.25, pende=0.0, frente=0.50, tras=0.45, lombo=True, proa=0.30, cobertura=(12, 2),
    cranios=6, topos=[-.2, .22, .62], nicho=(0.24, 0.28), luz_no_chao=True, pilar=0.32, pe_frente=0.18, guarda=True)


# ----------------------------------------------------------------------------------------------- malha
class Malha:
    """Junta blocos: cada um com o seu osso e a sua cor."""

    def __init__(s):
        s.V, s.F, s.M, s.O, s.n = [], [], [], [], 0

    def mais(s, V, F, cor, osso, liso=True):
        s.V.append(np.asarray(V, float))
        s.F += [tuple(i + s.n for i in f) for f in F]
        s.M += [(cor, liso)] * len(F)
        s.O += [osso] * len(V)
        s.n += len(V)

    def objeto(s, nome, arm, mats):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(np.concatenate(s.V).tolist(), [], s.F)
        cores = list(dict.fromkeys(c for c, _ in s.M))
        for c in cores:
            me.materials.append(mats[c])
        me.polygons.foreach_set("material_index", [cores.index(c) for c, _ in s.M])
        me.polygons.foreach_set("use_smooth", [l for _, l in s.M])
        ob = bpy.data.objects.new(nome, me)
        bpy.context.scene.collection.objects.link(ob)
        onde = {}
        for i, o in enumerate(s.O):
            onde.setdefault(o, []).append(i)
        for o, ids in onde.items():
            ob.vertex_groups.new(name=o).add(ids, 1.0, "REPLACE")
        ob.parent = arm
        ob.modifiers.new("esqueleto", "ARMATURE").object = arm
        return ob


def torno(perfil, n=28):
    """Sólido de giro em Z: perfil = [(raio, z)] de baixo para cima."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    V = [(r * math.cos(t), r * math.sin(t), z) for r, z in perfil for t in a]
    F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(perfil) - 1) for k in range(n)]
    F += [tuple(range(n))[::-1], tuple(range((len(perfil) - 1) * n, len(perfil) * n))]
    return np.array(V), F


def bola(rx, ry, rz, n=12, m=8):
    V, F = torno([(math.sin(math.pi * (i + .5) / m), -math.cos(math.pi * (i + .5) / m)) for i in range(m)], n)
    return V * (rx, ry, rz), F


def bloco(dx, dy, dz, q=.02):
    """Caixa de quina cortada."""
    x, y, z = dx / 2, dy / 2, dz / 2
    an = lambda a, b, h: [(-a + q, -b, h), (a - q, -b, h), (a, -b + q, h), (a, b - q, h), (a - q, b, h), (-a + q, b, h), (-a, b - q, h), (-a, -b + q, h)]  # noqa: E731
    V = an(x - q, y - q, -z) + an(x, y, -z + q) + an(x, y, z - q) + an(x - q, y - q, z)
    F = [(i * 8 + k, i * 8 + (k + 1) % 8, (i + 1) * 8 + (k + 1) % 8, (i + 1) * 8 + k) for i in range(3) for k in range(8)]
    return np.array(V), F + [tuple(range(8))[::-1], tuple(range(24, 32))]


def osso_simples(comp, r=.026):
    """Osso comprido de brinquedo, deitado em Y: haste e duas pontas grossas."""
    h = comp / 2
    V, F = torno([(r * 1.2, -h), (r * 1.9, -h + .02), (r * 1.7, -h + .06), (r, -h + .12), (r, h - .12), (r * 1.7, h - .06), (r * 1.9, h - .02), (r * 1.2, h)], 8)
    return V[:, [0, 2, 1]] * (1, 1, -1), F


def por(V, em=(0, 0, 0), giro=(0, 0, 0)):
    """Gira (graus, X depois Y depois Z) e leva para o lugar."""
    R = np.array(Matrix.Rotation(math.radians(giro[2]), 3, "Z") @ Matrix.Rotation(math.radians(giro[1]), 3, "Y") @ Matrix.Rotation(math.radians(giro[0]), 3, "X"))
    return np.asarray(V) @ R.T + np.asarray(em, float)


def ossos_de_verdade():
    """Crânio (sem mandíbula) e fêmur do Lacaio, do próprio estúdio, em malha leve. Em metros, frente = -Y; fêmur deitado em Y."""
    sys.path.insert(0, str(PERSONAGENS / "lacaio-do-ermo"))
    import cranio as K
    import ossos as OS
    from skimage.measure import marching_cubes

    def malhar(f, mn, mx, vox, tris):
        ex = [np.arange(a, b, vox) for a, b in zip(mn, mx)]
        P = np.stack(np.meshgrid(*ex, indexing="ij"), -1).reshape(-1, 3).astype(np.float32)
        d = np.concatenate([f(p) for p in np.array_split(P, 12)]).reshape([len(e) for e in ex])
        V, F, *_ = marching_cubes(d, 0)
        me = bpy.data.meshes.new("_t")
        me.from_pydata((V * vox + mn).tolist(), [], F[:, ::-1].tolist())
        o = bpy.data.objects.new("_t", me)
        bpy.context.scene.collection.objects.link(o)
        md = o.modifiers.new("d", "DECIMATE")
        md.ratio = min(1, tris / len(F))
        m2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        R = np.array([v.co for v in m2.vertices]), [tuple(p.vertices) for p in m2.polygons]
        bpy.data.objects.remove(o)
        return R

    V, F = malhar(lambda P: np.maximum(K.base(P), -(P[:, 2] + 103)), (-80, -112, -112), (80, 105, 80), 2.6, 5200)
    cr = ((V - (0, -5, -22)) / 1000, F)
    V, F = malhar(OS.femur, (75, -75, 440), (205, 60, 900), 3.4, 1500)
    V = V - (V.max(0) + V.min(0)) / 2
    fe = (V[:, [0, 2, 1]] * (1, 1, -1) / 1000, F)
    pontas = []
    for lado in (-1, 1):                                             # as duas pontas do fêmur, viradas para a frente, com a face em y = 0
        W = fe[0] if lado > 0 else fe[0] * (-1, -1, 1)
        y0 = W[:, 1].min()
        fica = W[:, 1] < y0 + .062
        nv = np.cumsum(fica) - 1
        Q = W[fica] - (*((W[fica].max(0) + W[fica].min(0)) / 2)[:1], y0 + .02, ((W[fica].max(0) + W[fica].min(0)) / 2)[2])
        T = [tuple(int(nv[i]) for i in f) for f in fe[1] if all(fica[i] for i in f)]
        pontas.append((Q, T))
    return cr, fe, pontas


# ----------------------------------------------------------------------------------------------- o gigante
def esqueleto():
    ad = bpy.data.armatures.new("esqueleto")
    arm = bpy.data.objects.new("gigante", ad)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for o in DESIGN["esqueleto"]["ossos"]:
        b = ad.edit_bones.new(o["nome"])
        b.head = o["cabeca_m"]
        b.tail = Vector(o["cabeca_m"]) + Vector((0, 0, .15))
        if o["pai"]:
            b.parent = ad.edit_bones[o["pai"]]
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


def alto(x, p):
    """Altura do cimo da verga em x: mais alta no meio, canto direito por acabar."""
    z = p["ponta_z"] + (p["meio_z"] - p["ponta_z"]) * math.cos(min(1, abs(x) / p["meia"]) * math.pi / 2) ** .8
    if x < -.62:
        z -= p["canto"] * min(1, (-.62 - x) / .22)
    return z


def perfil(x, p):
    """Corte da verga em x: (contorno do miolo [(y, z)], linha do telhado [frente, cume, costas], centro da fiada (y, z), quanto ela olha para cima)."""
    b, t, f, k = 2.70 if abs(x) >= .609 else 2.50, alto(x, p) - .05, -p["frente"] + .05, p["tras"] - .05
    if p["lombo"]:                                                   # corcunda: testa inclinada para cima, cume no meio, costas a cair
        e = (t - 2.5) / (p["meio_z"] - 2.55)
        z = lambda v: max(2.5 + v * e, b + .03)  # noqa: E731
        c = [(f, b), (f - .10, z(.28)), (f + .23, z(.75)), (.08, max(t, z(.80))), (k, z(.70)), (k, b)]
        q = -p["proa"] * max(0, math.cos(min(1, abs(x) / .85) * math.pi / 2)) ** 1.2      # o meio avança como uma testa
        c = [(y + q * g, h) for (y, h), g in zip(c, (.8, 1, 1, .7, .3, .3))]
        f, k = f + q, k + .3 * q
        return c, [(f + .12, z(.62) + .05), (.08 + .7 * q, max(t, z(.80)) + .03), (k + .04, z(.70) + .03)], ((c[1][0] + c[2][0]) / 2, (c[1][1] + c[2][1]) / 2), 33
    s = lambda z: -p["pende"] * (z - 2.5)  # noqa: E731
    c = [(f + s(b), b), (f + s(t - .07), t - .07), (f + .07 + s(t), t), (k - .07 + s(t), t), (k + s(t - .07), t - .07), (k + s(b), b)]
    h = t + .03
    return c, [(-p["frente"] + s(h), h), (s(h), h), (p["tras"] + s(h), h)], (f + s(2.95), 2.95), 0


def parte(x):
    return "pelvis" if abs(x) < .42 else ("verga_E" if x > 0 else "verga_D")


def construir(p, arm, mats, reais=None, nome="gigante_malha"):
    m, rg = Malha(), np.random.default_rng(7)
    osso = (lambda c: (reais[1][0] * (1, c / .44, 1), reais[1][1])) if reais else osso_simples
    meia, fr, tr = p["meia"], p["frente"], p["tras"]
    nl, na = p["nicho"]

    def varrer(xs, corte, cor, o):
        A = [corte(x) for x in xs]
        n = len(A[0])
        V = [(x, y, z) for x, c in zip(xs, A) for y, z in c]
        F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(xs) - 1) for j in range(n)]
        m.mais(V, F + [tuple(range(n))[::-1], tuple(range((len(xs) - 1) * n, len(xs) * n))], cor, o, False)

    def cava(x, fundo=.16, luz=False):
        """O corte com o nicho: uma caixa de `fundo` para dentro da face da fiada."""
        c, _, (y, z), _ = perfil(x, p)
        a, b = (1, 2) if p["lombo"] else (0, 1)
        d = Vector(c[b]) - Vector(c[a])
        d.normalize()
        dentro = Vector((d.y, -d.x)) if d.y > 0 else Vector((-d.y, d.x))
        q0, q1 = Vector((y, z)) - d * na / 2, Vector((y, z)) + d * na / 2
        if luz:
            e = .012
            chao = [q0 + d * e, q0 + dentro * fundo + d * e] if p["luz_no_chao"] else []
            fio = [tuple(q) for q in chao[:1] + [q0 + dentro * (fundo - e) + d * e, q1 + dentro * (fundo - e)]]
            volta = [tuple(q) for q in ([q1 + dentro * (fundo - .002), q0 + dentro * (fundo - .002) + d * .002] + ([q0 + d * .002] if chao else []))]
            return fio + volta
        return c[:a + 1] + [tuple(q0), tuple(q0 + dentro * fundo), tuple(q1 + dentro * fundo), tuple(q1)] + c[b:]

    # miolo da verga: três blocos; oca por baixo, por cima das coxas; cantos do vão redondos; nicho cavado de verdade
    for a, b, o in ((-meia, -.42, "verga_D"), (-.42, -nl / 2, "pelvis"), (nl / 2, .42, "pelvis"), (.42, meia, "verga_E")):
        corte = lambda x: perfil(x, p)[0]  # noqa: E731
        for u, v in ([(a, b)] if o == "pelvis" else ([(a, -.61), (-.608, b)] if a < 0 else [(a, .608), (.61, b)])):
            varrer(np.linspace(u, v, 7), corte, "miolo", o)
        if o != "pelvis":                                                                 # a beira que esconde a anca, à frente e atrás
            s = 1 if a > 0 else -1
            for y in (-fr + .07, tr - .07):
                V, F = bloco(meia - .53, .045, .24)
                m.mais(por(V, (s * (.53 + meia) / 2, y, 2.60)), F, "miolo", o, False)
            c = [(s * (.23 + .30 * math.sin(t)), 2.20 + .30 * math.cos(t)) for t in np.linspace(0, math.pi / 2, 7)] + [(s * .60, 2.20), (s * .60, 2.56), (s * .23, 2.56)]
            V = np.array([(x, y, z) for y in ((-fr + .05, tr - .05) if not p["lombo"] else (-fr + .16, tr - .10)) for x, z in c])
            n = len(c)
            m.mais(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], "miolo" if reais else "osso_velho", o, False)
    varrer(np.linspace(-nl / 2, nl / 2, 3), cava, "miolo", "pelvis")
    varrer(np.linspace(-nl / 2 + .004, nl / 2 - .004, 3), lambda x: cava(x, luz=True), "luz_dos_mortos", "pelvis")

    if p["lombo"]:                                                   # moldura de alto redondo: o lugar de um crânio, não uma janela
        _, _, (yc, zc), cima = perfil(0, p)
        an = np.linspace(-math.pi / 2, 1.5 * math.pi, 33)
        rx, rz = nl * .43, na * .46
        dentro = np.array([(rx * np.sign(math.cos(t)) * abs(math.cos(t)) ** (1 if math.sin(t) > 0 else .45), rz * np.sign(math.sin(t)) * abs(math.sin(t)) ** (1 if math.sin(t) > 0 else .45)) for t in an])
        fora = np.array([(math.cos(t), math.sin(t)) for t in an])
        fora = fora / np.abs(fora).max(1, keepdims=True) * (nl / 2 + .015, na / 2 + .015)
        V = np.array([(a, y, b) for y in (-.012, .03) for q in (dentro, fora) for a, b in q])
        n = len(an)
        F = [(i + u, i + 1 + u, i + 1 + v, i + v) for u, v in ((n, 0), (2 * n, 3 * n), (0, 2 * n), (3 * n, n)) for i in range(n - 1)]
        m.mais(por(V, (0, yc, zc), (-cima, 0, 0)), F, "miolo", "pelvis", False)

    # fiada de crânios: frente e topos laterais
    def cranio(em, giro, o):
        if reais:
            m.mais(por(reais[0][0], em, giro), reais[0][1], "osso_claro", o)
            return
        V, F = bola(.0725, .0925, .080)
        m.mais(por(V, em, giro), F, "osso_claro", o)
        for s in (-1, 1):
            V, F = bola(.021, .014, .023, 8, 5)
            m.mais(por(V + (s * .030, -.084, -.012), em, giro), F, "miolo", o)
    a, b, n = nl / 2 + .02, meia - .01, p["cranios"]
    for i in range(n):
        for s in (-1, 1):
            x = s * (a + (b - a) * (i + .5) / n)
            _, _, (y, z), cima = perfil(x, p)
            if z + .05 < alto(x, p):
                g = math.radians(cima)
                cranio((x, y - .03 * math.cos(g), z + .03 * math.sin(g) + rg.uniform(-.01, .01)), (rg.uniform(-6, 6) - cima, rg.uniform(-7, 7), rg.uniform(-14, 14) + (22 * math.sin(max(-1, min(1, x / .85)) * math.pi / 2) if p["lombo"] else 0)), parte(x))
    for s in (-1, 1):
        for y in (-.27, 0, .27):
            z = min(2.92, alto(s * meia, p) - .14)
            cranio((s * (meia - .02), y - p["pende"] * (z - 2.5), z), (4, rg.uniform(-6, 6), s * 90 + rg.uniform(-12, 12)), "verga_E" if s > 0 else "verga_D")

    # topos de fêmur: costas (16); na proposta, duas fiadas por baixo dos crânios; no conceito, a face toda
    def topo(x, y, z, para, o, cor="osso_velho", cima=0):
        """Ponta de osso virada para `para` (graus em Z: 0 = frente)."""
        if reais:
            V, F = reais[2][int(rg.integers(2))]
            x, y = x + .03 * math.sin(math.radians(para)), y - .03 * math.cos(math.radians(para))
            m.mais(por(por(V * rg.uniform(.92, 1.06), (0, 0, 0), (0, rg.uniform(-16, 16), 0)), (x, y, z), (rg.uniform(-5, 5) - cima, 0, para + rg.uniform(-5, 5))), F, cor, o)
        else:
            V, F = bola(.042, .035, .042, 8, 5)
            m.mais(por(V, (x, y, z), (0, 0, para)), F, cor, o)
    for j, z in enumerate((2.78, 2.98) if not reais else (2.56, 2.63, 2.70, 2.77, 2.84, 2.91, 2.98, 3.05)):
        for i, x in enumerate(np.linspace(-meia + .10, meia - .16, 8 if not reais else 28)):
            c = perfil(x, p)[0]
            if z < c[-2][1] - .02:
                topo(x + (.06 if j % 2 else 0), c[-1][0] - p["pende"] * max(0, z - c[-1][1]) + .01, z, 180, parte(x))
    if p["topos"] or reais:
        for j, z in enumerate([2.5 + .28 * v for v in p["topos"]] if not reais else (2.52, 2.59, 2.66, 2.73) + (() if p["lombo"] else (2.82, 3.09, 3.16, 3.23, 3.30))):
            for x in np.arange(-meia + .05 + .044 * (j % 2), meia - .03, .088):
                c = perfil(x, p)[0]
                (y0, z0), (y1, z1) = c[0], c[1]
                if z < z1 - .01 and (abs(x) > nl / 2 + .04 or not 2.79 < z < 3.12) and (z > 2.5 or abs(x) > .6):
                    topo(x, y0 + (y1 - y0) * max(0, z - z0) / (z1 - z0) + (.0 if z > z0 else .01), z + rg.uniform(-.006, .006), 0, parte(x))

    if reais and p["lombo"]:                                         # conceito: a testa também é de topos, por baixo e por cima dos crânios
        for j, v in enumerate((.04, .17, .83, .96)):
            for x in np.arange(-meia + .05 + .044 * (j % 2), meia - .03, .088):
                c = perfil(x, p)[0]
                topo(x, c[1][0] + (c[2][0] - c[1][0]) * v, c[1][1] + (c[2][1] - c[1][1]) * v, 0, parte(x), cima=33)

    # cobertura: ossos compridos deitados da frente para trás, em duas camadas
    n, cam = p["cobertura"] if not reais else (22, 2)                  # no conceito, a esteira cheia que o design descreve
    for c in range(cam):
        for i in range(n):
            x0 = -meia + 2 * meia * (i + .5 + .5 * (c % 2) - .25) / n
            for lado in ((0, 1, 2) if p["lombo"] else (0, 1)):
                comp = rg.uniform(.42, .48)
                x = float(np.clip(x0 + rg.uniform(-.03, .03), -meia + .03, meia - .03))
                A, B, C = [Vector(q) for q in perfil(x, p)[1]]
                fora, d = (A + (B - A).normalized() * .24 * (lado == 2), (B - A).normalized()) if lado != 1 else (C, (B - C).normalized())
                if lado == 1 and p["lombo"]:                              # as de trás passam o cume, como crina
                    fora = B - d * comp
                q = fora + d * (comp / 2 - rg.uniform(.02, .06))
                g = math.degrees(math.atan2(d.y, d.x)) if lado != 1 else math.degrees(math.atan2(-d.y, -d.x))
                incl = math.degrees(math.atan((alto(x + .05, p) - alto(x - .05, p)) / .1))
                V, F = osso(comp)
                V = por(V, (0, 0, 0), (0, rg.uniform(0, 360) if reais else 0, 180 * int(rg.integers(2))))
                m.mais(por(V, (x, q.x, q.y + .055 * c + (.04 if lado == 2 else 0) + rg.uniform(-.012, .02)), (g + rg.uniform(-3, 3), -max(-30, min(30, incl)), rg.uniform(-9, 9))), F, "osso_claro", parte(x))
    if reais:                                                        # conceito: ossos também na rampa do canto e topos nas duas pontas da verga
        for i in range(10):
            x = -.64 - .022 * i
            A, B, C = [Vector(q) for q in perfil(x, p)[1]]
            q = A + (C - A) * (.26 if i % 2 else .74)
            V, F = osso(.46)
            m.mais(por(V, (x, q.x, max(q.y, B.y if p["lombo"] else 0) + .02), (rg.uniform(-4, 4), -42, rg.uniform(-10, 10))), F, "osso_claro", "verga_D")
        for s in (-1, 1):
            c, x = perfil(s * meia, p)[0], s * (meia - .01)
            zc = min(2.92, alto(s * meia, p) - .14)
            for j, z in enumerate(np.arange(2.74, c[3][1] - .05, .072)):
                fr_, tr_ = np.interp(z, [c[0][1], c[1][1], c[2][1]], [c[0][0], c[1][0], c[2][0]]), np.interp(z, [c[5][1], c[4][1], c[3][1]], [c[5][0], c[4][0], c[3][0]])
                for y in np.arange(fr_ + .05 + .04 * (j % 2), tr_ - .04, .085):
                    if abs(z - zc) > .085 or min(abs(y + p["pende"] * (zc - 2.5) - k) for k in (-.27, 0, .27)) > .085:
                        topo(x, y, z, 90 * s, parte(s))

    # ossos soltos: três molhos deitados e o canto por acabar, com quatro fêmures espetados
    for o, x, quantos in (("solto_1", .80, 2), ("solto_2", .25, 3), ("solto_3", -.35, 2)):
        for i in range(quantos):
            T = perfil(x, p)[1]
            q = T[1] if not p["lombo"] else ((T[1][0] + T[2][0]) / 2, (T[1][1] + T[2][1]) / 2 + .03)
            V, F = osso(.44)
            m.mais(por(V, (x + .08 * i - .06, q[0], q[1] + .085 + .02 * i), (rg.uniform(-8, 8), 0, rg.uniform(-32, 32))), F, "osso_claro", o)
    for x, y, gx, gy, c in ((-.80, -.20, 12, -10, .46), (-.93, .20, -10, -24, .42), (-1.06, -.10, 18, -36, .48), (-1.16, .12, -6, -52, .44)):
        V, F = osso(c)
        m.mais(por(por(V, (0, 0, 0), (90, 0, 0)), (x, y - p["pende"] * .6, alto(x, p) + .08), (gx, gy, 0)), F, "osso_claro", "solto_4")

    # pilares, joelhos, pés e batentes
    R = p["pilar"]
    for s, L in ((1, "E"), (-1, "D")):
        c = (s * .93, 0, 0)
        faixa = lambda perfil, cor, o, c=c: m.mais(por(torno(perfil)[0], c), torno(perfil)[1], cor, o)  # noqa: E731
        velho, terra = ("miolo", "miolo") if reais else ("osso_velho", "terra")
        faixa([(R - .03, 1.85), (R, 1.87), (R, 2.48), (R - .02, 2.50)], velho, "coxa_" + L)
        faixa([(R - .015, 2.50), (R - .015, 2.525)], "luz_dos_mortos", "coxa_" + L)
        faixa([(R - .07, 2.525), (R - .10, 2.56)], "miolo", "coxa_" + L)
        faixa([(.17, 1.06), (R - .01, 1.21), (R, 1.24), (R, 1.83), (R - .03, 1.85)], velho, "fiada_" + L)
        faixa([(.175, 1.04), (.175, 1.06)], "luz_dos_mortos", "canela_" + L)
        faixa([(.31, .69), (.29, .89), (.26, .94), (.17, 1.04)], velho, "canela_" + L)
        faixa([(.25, .32), (.30, .44), (.312, .55), (.311, .69)], terra, "canela_" + L)
        c2 = (s * 1.01, -p["pe_frente"] / 2, 0)
        est = 1 + p["pe_frente"] / .95
        V, F = torno([(.33, 0), (.355, .05), (.31, .14), (.25, .26), (.23, .36)])
        m.mais(por(V * (1, est, 1), c2), F, "terra", "pe_" + L)
        for i in range(9):
            t = 2 * math.pi * (i + .5) / 9 - math.pi / 2
            V, F = osso(.38)
            q = por(V, (0, 0, 0), (42, 0, 0)) + (0, -.335, .195)
            q = por(q, (0, 0, 0), (0, 0, math.degrees(t) + 90))
            m.mais(por(q * (1, est, 1), c2), F, "osso_claro", "pe_" + L)
        for i in range(4):
            t = 90 * i + 45
            V, F = bloco(.24, .22, .035, .015)
            m.mais(por(por(V, (0, -.255, .275), (46, 0, 0)), c2, (0, 0, t)), F, "terra", "pe_" + L, False)
        if reais:                                                                          # conceito: os topos de osso, em fiadas, à volta dos pilares
            for j, z in enumerate(np.concatenate([np.arange(.40, 1.0, .072), np.arange(1.16, 2.47, .072)])):
                r = (.285 if z < 1 else R - .02) - (.02 if .85 < z < .93 else .07 if .92 < z < 1 else .04 if 1 < z < 1.2 else 0)
                for i in range(23):
                    t = 360 * (i + .5 * (j % 2)) / 23
                    topo(c[0] + r * math.sin(math.radians(t)), -r * math.cos(math.radians(t)), z, t, ("canela_" if z < 1 else "fiada_" if z < 1.85 else "coxa_") + L)
        # batentes, dobrados na face de dentro
        for j, ob in enumerate((f"batente_{L}1", f"batente_{L}2")):
            for z in (1.15, 1.45, 1.75):
                V, F = osso(.54)
                m.mais(por(V, (s * (.615 + .025 * j), .01 * s, z + .08 * j)), F, "osso_claro", ob)
    return m.objeto(nome, arm, mats)


# ----------------------------------------------------------------------------------------------- poses
def rot(x=0, y=0, z=0):
    return (Matrix.Rotation(math.radians(z), 4, "Z") @ Matrix.Rotation(math.radians(y), 4, "Y") @ Matrix.Rotation(math.radians(x), 4, "X"))


def posar(arm, giros=None, no_mundo=None, apoio=None, soltos=None):
    """giros: {osso: (x, y, z)} em graus, somados ao pai. no_mundo: idem, mas contados do chão.
    apoio: (osso, ponto parado, onde fica): leva o corpo todo para que esse ponto fique ali.
    soltos: {osso: (centro do bloco, onde fica, giros no mundo)}: bloco largado (death)."""
    giros, no_mundo, soltos = giros or {}, no_mundo or {}, soltos or {}
    G, ordem = {}, []
    for b in arm.data.bones:
        ordem.append(b.name)
        P = G[b.parent.name] if b.parent else Matrix.Identity(4)
        h = b.head_local.copy()
        if b.name in soltos:
            c, onde, g = soltos[b.name]
            G[b.name] = Matrix.Translation(Vector(onde)) @ rot(*g) @ Matrix.Translation(-Vector(c))
            continue
        g = Matrix.Translation(h) @ rot(*giros.get(b.name, (0, 0, 0))) @ Matrix.Translation(-h)
        G[b.name] = P @ g
        if b.name in no_mundo:
            q = G[b.name] @ h
            G[b.name] = Matrix.Translation(q) @ rot(*no_mundo[b.name]) @ Matrix.Translation(-h)
    if apoio:
        o, a, onde = apoio
        T = Matrix.Translation(Vector(onde) - G[o] @ Vector(a))
        G = {k: T @ v for k, v in G.items()}
    for b in arm.data.bones:
        rp = (b.parent.matrix_local.inverted() @ b.matrix_local) if b.parent else b.matrix_local
        pp = (G[b.parent.name] @ b.parent.matrix_local) if b.parent else Matrix.Identity(4)
        arm.pose.bones[b.name].matrix_basis = rp.inverted() @ pp.inverted() @ G[b.name] @ b.matrix_local
    bpy.context.view_layer.update()
    return G


CHATO = {"pe_E": (0, 0, 0), "pe_D": (0, 0, 0)}
SOLA = {"E": (.93, 0, 0), "D": (-.93, 0, 0)}


def pose_parada(arm, p):
    if not p["guarda"]:
        return posar(arm)
    # proposta: pernas abertas em A, um pé à frente, joelhos quebrados, a verga baixa como cabeça de touro
    return posar(arm, {"coxa_E": (-15, -6, 0), "coxa_D": (4, 6, 0), "canela_E": (16, 0, 0), "canela_D": (11, 0, 0), "pelvis": (4, -0.51, 0)}, CHATO, ("pe_D", (-.93, 0, 0), (-1.12, .25, 0)))


def pose_pisar(arm, p):
    """Pé direito plantado, esquerdo no alto: 0,26 do balanço da verga e 0,14 da coxa a 25 graus."""
    g = {"pelvis": (0, -8, 0), "coxa_E": (-25, 8, 0), "canela_E": (25, 0, 0), "coxa_D": (0, 3, 0), "canela_D": (0, 0, 0)}
    return posar(arm, g, CHATO, ("pe_D", SOLA["D"], SOLA["D"]))


def pose_passo(arm, p):
    """Fim do passo, à beira do baque: pés 1,05 m um à frente do outro, o da frente a 40 mm do chão."""
    g = {"pelvis": (0, -1.2, 0), "coxa_E": (-13.4, 1.2, 0), "coxa_D": (13.4, 1.2, 0)}
    return posar(arm, g, CHATO, ("pe_D", SOLA["D"], (-.93, .525, 0)))


def pose_nascer(arm, p):
    """Meio do spawn (0,80 s): a verga já fora da terra, um lado primeiro, os pilares ainda enterrados."""
    return posar(arm, {"pelvis": (-9, 11, 6), "coxa_E": (0, -4, 0), "coxa_D": (0, -6, 0), "solto_1": (0, 8, 0), "solto_4": (0, -8, 0)}, apoio=("pelvis", (0, 0, 2.95), (0, 0, 1.45)))


def pose_monte(arm, p, afunda=0.0):
    """Fim da queda (1,60 s): blocos largados. Tamanho livre, para medir o que cabe."""
    a = -afunda
    s = {"pelvis": ((0, -.05, 3.0), (.05, -.25, .47 + a), (82, 6, 8)),
         "verga_E": ((.84, -.05, 2.98), (.92, -.12, .40 + a), (64, 18, -24)), "verga_D": ((-.84, -.05, 2.9), (-.84, -.30, .36 + a), (100, -14, 20)),
         "coxa_E": ((.93, 0, 2.18), (1.02, .55, .32 + a), (90, 0, 62)), "coxa_D": ((-.93, 0, 2.18), (-1.05, .52, .32 + a), (90, 0, -70)),
         "fiada_E": ((.93, 0, 1.45), (.30, .62, .32 + a), (90, 0, 80)), "fiada_D": ((-.93, 0, 1.45), (-.42, .70, .32 + a), (90, 0, -96)),
         "canela_E": ((.93, 0, .7), (1.30, .10, .30 + a), (90, 0, 30)), "canela_D": ((-.93, 0, .7), (-1.32, .10, .30 + a), (90, 0, -22)),
         "pe_E": ((1.01, 0, .18), (1.42, -.32, .20 + a), (14, 10, 0)), "pe_D": ((-1.01, 0, .18), (-1.42, -.40, .20 + a), (18, -8, 0)),
         "batente_E1": ((.615, 0, 1.45), (.55, -.62, .10), (0, 90, 40)), "batente_E2": ((.64, 0, 1.53), (.95, -.68, .08), (0, 90, 100)),
         "batente_D1": ((-.615, 0, 1.45), (-.45, -.76, .10), (0, 90, -30)), "batente_D2": ((-.64, 0, 1.53), (-.90, -.72, .08), (0, 90, -70)),
         "solto_1": ((.8, 0, 3.4), (.60, .05, .74 + a), (20, 0, 50)), "solto_2": ((.25, -.2, 3.55), (.05, -.80, .14), (0, 0, 70)),
         "solto_3": ((-.35, .1, 3.5), (-.35, .25, .72 + a), (-15, 0, -40)), "solto_4": ((-1.0, -.1, 3.2), (-.62, -.05, .72 + a), (70, 0, 20))}
    return posar(arm, soltos=s)


# ----------------------------------------------------------------------------------------------- cena, câmera e fotos
def acompanhantes():
    """Venâncio (kit do nível 1) e um lacaio, das versões leves, parados. Devolve [(raiz, malhas)]."""
    V = PERSONAGENS / "venancio-cardo/kits/glb_leve"
    grupos = [[V / f"{n}.glb" for n in ("corpo", "cabeca_t1", "peito_t1", "bracos_t1", "pernas_t1", "pes_t1", "arma_t1")], [PERSONAGENS / "lacaio-do-ermo/lacaio-do-ermo_leve.glb"]]
    sai = []
    for arqs in grupos:
        arm, malhas, acao = None, [], None
        for f in arqs:
            antes, ant_ac = set(bpy.data.objects), set(bpy.data.actions)
            bpy.ops.import_scene.gltf(filepath=str(f))
            novos = set(bpy.data.objects) - antes
            este = next(o for o in novos if o.type == "ARMATURE")
            if arm is None:
                arm = este
                acao = next(a for a in set(bpy.data.actions) - ant_ac if a.name.startswith("idle-loop"))
            for o in novos:
                md = next((x for x in o.modifiers if x.type == "ARMATURE"), None) if o.type == "MESH" else None
                if md:
                    o.parent = arm
                    md.object = arm
                    malhas.append(o)
                elif o.type == "MESH":
                    o.hide_render = True
        for t in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(t)
        arm.animation_data.action = acao
        if acao.slots:
            arm.animation_data.action_slot = acao.slots[0]
        raiz = bpy.data.objects.new("raiz", None)
        bpy.context.scene.collection.objects.link(raiz)
        cima = arm
        while cima.parent:
            cima = cima.parent
        cima.parent = raiz
        sai.append((raiz, malhas))
    bpy.context.scene.frame_set(0)
    return sai


def cena():
    BL.preparar_cena()
    m = {}
    for c, h in DESIGN["paleta"].items():
        a = DESIGN["materiais"][c]
        m[c] = BL.material(c, h, a["rugosidade"], 0, min(.95, a.get("emissao", 0)))
    s = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=80)
    chao = bpy.context.object
    chao.name = "chao"
    chao.data.materials.append(BL.material("chao", CHAO, .95))
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.42, .50, .62, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .55
    for nome, forca, cor, giro in (("chave", 2.6, (1, .93, .82), (42, -32, 0)), ("contra", 1.2, (.6, .78, 1), (-50, 35, 0))):
        l = bpy.data.lights.new(nome, "SUN")
        l.energy, l.color, l.angle = forca, cor, .08
        o = bpy.data.objects.new(nome, l)
        o.rotation_euler = [math.radians(g) for g in giro]
        s.collection.objects.link(o)
    r = s.render
    r.engine, r.threads_mode, r.threads = "CYCLES", "FIXED", LINHAS
    s.cycles.device, s.cycles.use_denoising, s.cycles.max_bounces = "CPU", True, 4
    s.view_settings.view_transform, s.view_settings.look = "Standard", "None"
    r.image_settings.file_format = "PNG"
    r.use_persistent_data = True
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(c)
    s.camera = c
    return m, chao


def foto(caixa, escala=2.0, am=16, cam=CAMERA, longe=LONGE, mira=(0, 0, MIRA), az=0, contorno=False, tela=(1280, 720), campo=CAMPO):
    """Foto com a câmera do jogo. caixa = (x0, y0, x1, y1) em pixels da tela de 1280 x 720; escala = quantas vezes maior."""
    s, r = bpy.context.scene, bpy.context.scene.render
    o = s.camera
    o.data.sensor_fit, o.data.angle, o.data.clip_end = "VERTICAL", math.radians(campo), 200
    e, a = math.radians(cam), math.radians(az)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    o.location, o.rotation_euler = Vector(mira) + d * longe, d.to_track_quat("Z", "Y").to_euler()
    r.resolution_x, r.resolution_y, r.resolution_percentage = round(tela[0] * escala), round(tela[1] * escala), 100
    r.use_border, r.use_crop_to_border = True, True
    x0, y0, x1, y1 = caixa
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / tela[0], x1 / tela[0], 1 - y1 / tela[1], 1 - y0 / tela[1]
    vl = s.view_layers[0]
    chao = bpy.data.objects["chao"]
    r.film_transparent = contorno
    vl.material_override = None
    chao.hide_render = contorno
    s.cycles.samples = 8 if contorno else am
    with tempfile.TemporaryDirectory() as t:
        r.filepath = os.path.join(t, "a.png")
        r.image_settings.color_mode = "RGBA" if contorno else "RGB"
        bpy.ops.render.render(write_still=True)
        im = Image.open(r.filepath)
        if contorno:
            f = Image.new("RGB", im.size, "#E9E6DE")
            f.paste(Image.new("RGB", im.size, "#0B0B0B"), (0, 0), im.split()[3])
            im = f
        im = im.convert("RGB")
        im.load()
    return im


def fonte(tam):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",):
        if pathlib.Path(f).exists():
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default(tam)


def escrever(im, t, tam=20, cor="#ECEAE2"):
    ImageDraw.Draw(im).text((12, 8), t, fill=cor, font=fonte(tam), stroke_width=2, stroke_fill="#15171D")
    return im


CAIXA = (415, 76, 865, 540)                                    # 450 x 464 pixels do jogo, à volta do gigante
DIRECOES = [(0, "frente"), (45, "45"), (90, "lado"), (135, "135"), (180, "costas"), (225, "225"), (270, "lado"), (315, "315")]


LARG = 8 * (CAIXA[2] - CAIXA[0])


class Prova:
    """O gigante de um jogo de medidas, com o Venâncio e um lacaio."""

    def __init__(s, mats, gente, arm=None):
        s.m, s.gente = mats, gente
        s.g = {}
        for n, p in (("DESENHO", DESENHO), ("PROPOSTA", PROPOSTA)):
            a = esqueleto()
            s.g[n] = (a, construir(p, a, mats, nome="malha_" + n), p)

    def usar(s, n, pose=pose_parada, az=0, com=((-1.95, .25), (1.98, .35)), frente=(18, -18)):
        for k, (a, o, p) in s.g.items():
            o.hide_render = k != n
        a, o, p = s.g[n]
        pose(a, p)
        a.rotation_euler = (0, 0, math.radians(az))
        for (raiz, malhas), onde, gi in zip(s.gente, com or (None, None), frente):
            for q in malhas:
                q.hide_render = onde is None
            if onde:
                raiz.location, raiz.rotation_euler = (*onde, 0), (0, 0, math.radians(gi))
        bpy.context.view_layer.update()
        return a, o


def folha():
    mats, _ = cena()
    P = Prova(mats, acompanhantes())
    L, H = 900, 928
    linhas = []
    I = {}
    for n in ("DESENHO", "PROPOSTA"):
        for az, t in DIRECOES:
            P.usar(n, az=az)
            I[n, az] = foto(CAIXA)
    faixa = lambda t, w=LARG: escrever(Image.new("RGB", (w, 46), "#15171D"), t, 24)  # noqa: E731

    def linha(ims):
        T = Image.new("RGB", (sum(i.width for i in ims), ims[0].height))
        x = 0
        for i in ims:
            T.paste(i, (x, 0))
            x += i.width
        return T
    linhas += [faixa("1. O desenho, à letra. Câmera do jogo (42 graus, 14 m), duas vezes maior do que na tela. O ângulo é quanto ele está virado.")]
    r = [escrever(I["DESENHO", a].copy(), t, 26) for a, t in DIRECOES]
    linhas += [linha(r[:4]), linha(r[4:]), faixa("2. O mesmo, no tamanho do jogo (1280 x 720)")]
    linhas += [linha([I["DESENHO", a].resize((L // 2, H // 2), Image.LANCZOS) for a, _ in DIRECOES])]
    r = []
    for t, f, az in (("stomp: pé no alto (0,40 m)", pose_pisar, 25), ("walk: fim do passo (1,05 m)", pose_passo, 25), ("spawn: a meio (0,80 s)", pose_nascer, 25), ("death: monte, sem afundar", pose_monte, 25)):
        P.usar("DESENHO", f, az)
        r.append(escrever(foto(CAIXA), t, 26))
    linhas += [faixa("3. Poses difíceis, virado 25 graus"), linha(r)]
    r = []
    for t, az, com in (("passam pelo vão", 0, ((0, -.1), (-2.0, .5))), ("atrás, a 1,5 m", 0, ((-.93, 1.5), (0, 1.5))), ("atrás, a 2,2 m: somem quase inteiros", 0, ((-.6, 2.2), (.5, 2.2))), ("de lado, atrás a 1,2 m", 90, ((0, 1.2), (1.5, .3)))):
        P.usar("DESENHO", az=az, com=com)
        r.append(escrever(foto(CAIXA), t, 26))
    linhas += [faixa("4. Quem passa por baixo e quem fica atrás"), linha(r)]
    def contornos(n):
        """Contorno a 64 px por homem (a tela do jogo reduzida a 0,52); em cima, o mesmo ampliado."""
        r, k, w = [], .52, LARG // 12
        for f, az, t in [(pose_parada, a, t) for a, t in DIRECOES] + [(pose_pisar, 25, "stomp"), (pose_passo, 25, "walk"), (pose_nascer, 25, "spawn"), (pose_monte, 25, "death")]:
            P.usar(n, f, az)
            c = foto(CAIXA, k, contorno=True)
            c2 = foto(CAIXA, .92, contorno=True)
            T = Image.new("RGB", (w, c2.height + c.height + 34), "#E9E6DE")
            T.paste(c2.crop(((c2.width - w + 6) // 2, 0, (c2.width + w - 6) // 2, c2.height)), (3, 34))
            T.paste(c, ((w - c.width) // 2, c2.height + 34))
            ImageDraw.Draw(T).text((8, 6), t, fill="#222", font=fonte(20))
            r.append(T)
        return linha(r)
    linhas += [faixa("5. Contorno preto do desenho. Em cima ampliado; em baixo, no tamanho real da prova dura: 64 px por homem"), contornos("DESENHO")]
    r = [escrever(I["PROPOSTA", a].copy(), t, 26) for a, t in DIRECOES]
    linhas += [faixa("6. PROPOSTA do Modelador: pernas em A, um pé à frente, testa inclinada para a câmera, verga corcunda e mais ossos por cima (medidas em blockout.md)"), linha(r[:4]), linha(r[4:])]
    linhas += [faixa("7. A proposta no tamanho do jogo e em contorno"), linha([I["PROPOSTA", a].resize((L // 2, H // 2), Image.LANCZOS) for a, _ in DIRECOES]), contornos("PROPOSTA")]
    T = Image.new("RGB", (LARG, sum(i.height for i in linhas)), "#15171D")
    y = 0
    for i in linhas:
        T.paste(i, (0, y))
        y += i.height
    T.convert("RGB").save(AQUI / "blockout.jpg", quality=88, optimize=True)


def mapa(P):
    """Um raio por pixel do jogo: o que se vê em cada um. 0 chão, 1.. as cores do gigante, 9 os outros."""
    s = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    e = math.radians(CAMERA)
    d = Vector((0, -math.cos(e), math.sin(e)))
    o = Vector((0, 0, MIRA)) + d * LONGE
    R = d.to_track_quat("Z", "Y").to_matrix()
    f = 360 / math.tan(math.radians(CAMPO / 2))
    x0, y0, x1, y1 = CAIXA
    M = np.zeros((y1 - y0, x1 - x0), int)
    nomes = list(DESIGN["paleta"])
    for j in range(y0, y1):
        for i in range(x0, x1):
            r = R @ Vector((i + .5 - 640, 360 - j - .5, -f))
            ok, _, _, k, ob, _ = s.ray_cast(dg, o, r)
            if ok and ob.name.startswith("malha_"):
                pol = ob.data.polygons[k]
                cor = ob.data.materials[pol.material_index].name
                v = ob.data.vertices[pol.vertices[0]]
                M[j - y0, i - x0] = 6 if cor == "luz_dos_mortos" and ob.vertex_groups[v.groups[0].group].name == "pelvis" else 1 + nomes.index(cor)
            elif ok and ob.name != "chao":
                M[j - y0, i - x0] = 9
    return M


def medir():
    mats, _ = cena()
    P = Prova(mats, [])
    nomes = list(DESIGN["paleta"])
    for n in ("DESENHO", "PROPOSTA"):
        for k, (a, o, _) in P.g.items():
            o.hide_viewport = k != n
        print(n)
        for az in range(0, 360, 15):
            P.usar(n, az=az)
            M = mapa(P)
            B = (M > 0) & (M < 9)
            ys, xs = np.nonzero(B)
            vao = [0]
            for l in B:
                q = np.nonzero(l)[0]
                if len(q):
                    vao.append((~l[q[0]:q[-1] + 1]).sum())
            vao = np.array(vao)
            c = {k: int((M == 1 + i).sum()) for i, k in enumerate(nomes + ["nicho"])}
            print(f"  {az:3d} graus: {np.ptp(xs) + 1} x {np.ptp(ys) + 1} px; vão {vao.sum()} px2, largura {int(np.percentile(vao[vao > 3], 60)) if (vao > 3).any() else 0}, linhas {(vao > 8).sum()};", c)
        # quem fica atrás: um homem de 1,75 (pontos num cilindro de 0,45), grelha de 0,25 m
        P.usar(n)
        dg, s = bpy.context.evaluated_depsgraph_get(), bpy.context.scene
        e = math.radians(CAMERA)
        o = Vector((0, 0, MIRA)) + Vector((0, -math.cos(e), math.sin(e))) * LONGE
        for y in (.75, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0):
            l = []
            for x in (0, .5, .93, 1.3):
                h = t = 0
                for z in np.linspace(.1, 1.75, 12):
                    for w in np.linspace(-.22, .22, 5):
                        q = Vector((x + w, y, z)) - o
                        t += 1
                        r = s.ray_cast(dg, o, q, distance=q.length)
                        h += r[0]
                l.append(f"x {x}: {100 * h / t:.0f}%")
            print(f"  tapado a {y} m atrás:", "; ".join(l))
    # coxa a girar em X debaixo da verga oca: até onde chega para a frente dentro da altura da beira, e para cima
    a = np.linspace(0, 2 * math.pi, 180)
    for r in (.32, .29):
        for g in (13.4, 25, 30):
            t = math.radians(g)
            Y = np.concatenate([r * np.cos(a)] * 40)
            Z = np.repeat(np.linspace(1.9, 2.5, 40), 180) - 2.62
            y, z = Y * math.cos(t) - Z * math.sin(t), 2.62 + Y * math.sin(t) + Z * math.cos(t)
            print(f"coxa de raio {r}, {g} graus: sobe a z {z.max():.3f}; na altura da beira (z > 2,48) chega a y {np.abs(y[z > 2.48]).max():.3f}")
    for fundo in (.06, .148):
        print(f"rebaixo de {fundo * 1000:.0f} mm num pilar redondo de 0,64: largura da face plana {2 * math.sqrt(.32 ** 2 - (.32 - fundo) ** 2):.3f} m")
    for k, (a, o, _) in P.g.items():
        o.hide_viewport = False
    P.usar("DESENHO", pose_monte)
    ob = P.g["DESENHO"][1].evaluated_get(bpy.context.evaluated_depsgraph_get())
    V = np.array([ob.matrix_world @ v.co for v in ob.data.vertices])
    print("monte da death:", np.ptp(V, 0).round(2), "de z", V[:, 2].min().round(2))


def materiais_conceito(m):
    """Osso com mancha, grão e sombra nas frestas; terra a subir pelas canelas. Tudo procedural."""
    for nome in ("osso_claro", "osso_velho", "terra"):
        nt = m[nome].node_tree
        N, L = nt.nodes, nt.links
        b = N["Principled BSDF"]
        cor = BL.hex_para_linear(DESIGN["paleta"][nome])
        geo, pos = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeTexCoord")
        r1, r2 = N.new("ShaderNodeTexNoise"), N.new("ShaderNodeTexNoise")
        r1.inputs["Scale"].default_value, r2.inputs["Scale"].default_value = 9, 95
        r1.inputs["Detail"].default_value = 5
        for r in (r1, r2):
            L.new(pos.outputs["Object"], r.inputs["Vector"])

        def conta(op, x, y):
            c = N.new("ShaderNodeMath")
            c.operation = op
            for i, v in enumerate((x, y)):
                if isinstance(v, (int, float)):
                    c.inputs[i].default_value = v
                else:
                    L.new(v, c.inputs[i])
            return c.outputs[0]

        def mistura(f, x, y):
            c = N.new("ShaderNodeMix")
            c.data_type = "RGBA"
            L.new(f, c.inputs["Factor"])
            for i, v in ((6, x), (7, y)):
                if isinstance(v, tuple):
                    c.inputs[i].default_value = v
                else:
                    L.new(v, c.inputs[i])
            return c.outputs[2]

        def faixa(v, a, b_):
            c = N.new("ShaderNodeMapRange")
            c.inputs[1].default_value, c.inputs[2].default_value = a, b_
            L.new(v, c.inputs[0])
            return c.outputs[0]
        escuro, claro = tuple(v * .50 for v in cor[:3]) + (1,), tuple(min(1, v * 1.18) for v in cor[:3]) + (1,)
        t = conta("ADD", conta("MULTIPLY", geo.outputs["Random Per Island"], .55), conta("MULTIPLY", r1.outputs[0], .6))
        c = mistura(faixa(t, .25, .95), escuro, claro)
        if nome == "osso_velho":                                      # terra até z 0,70, a rarear
            sep = N.new("ShaderNodeSeparateXYZ")
            L.new(pos.outputs["Object"], sep.inputs[0])
            z = conta("ADD", sep.outputs[2], conta("MULTIPLY", r1.outputs[0], .5))
            c = mistura(faixa(z, .75, 1.35), BL.hex_para_linear(DESIGN["paleta"]["terra"]), c)
        ao = N.new("ShaderNodeAmbientOcclusion")
        ao.inputs["Distance"].default_value, ao.samples = .07, 6
        c = mistura(faixa(ao.outputs["AO"], .15, .85), BL.hex_para_linear(DESIGN["paleta"]["miolo"]), c)
        L.new(c, b.inputs["Base Color"])
        bp = N.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .35, .004
        L.new(r2.outputs[0], bp.inputs["Height"])
        L.new(bp.outputs[0], b.inputs["Normal"])


def conceito(qual, saida, larg=1600, am=96):
    mats, chao = cena()
    gente = acompanhantes()
    p = {"desenho": DESENHO, "proposta": PROPOSTA}[qual]
    reais = ossos_de_verdade()
    arm = esqueleto()
    construir(p, arm, mats, reais, "malha_conceito")
    materiais_conceito(mats)
    mats["luz_dos_mortos"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.0
    pose_parada(arm, p)
    az = 32
    arm.rotation_euler = (0, 0, math.radians(az))
    for (raiz, _), onde, g in zip(gente, ((-1.95, -.75), (1.85 if qual == "desenho" else 2.12, -.05)), (24, -22)):
        raiz.location, raiz.rotation_euler = (*onde, 0), (0, 0, math.radians(g))
    s = bpy.context.scene
    ch = BL.material("chao", "#55565A", .9).node_tree                  # fundo neutro: claro no meio, escuro nas beiras
    co, gr, mr = ch.nodes.new("ShaderNodeTexCoord"), ch.nodes.new("ShaderNodeVectorMath"), ch.nodes.new("ShaderNodeMapRange")
    gr.operation = "LENGTH"
    ch.links.new(co.outputs["Object"], gr.inputs[0])
    ch.links.new(gr.outputs["Value"], mr.inputs[0])
    for i, v in ((1, 1.5), (2, 9), (3, .12), (4, .018)):
        mr.inputs[i].default_value = v
    ch.links.new(mr.outputs[0], ch.nodes["Principled BSDF"].inputs["Base Color"])
    w = s.world.node_tree.nodes["Background"]
    w.inputs[1].default_value = .30
    bpy.data.objects["chave"].rotation_euler = [math.radians(g) for g in (48, -38, 0)]
    bpy.data.lights["chave"].energy = 3.6
    bpy.data.lights["contra"].energy = 2.0
    bpy.data.objects["contra"].rotation_euler = [math.radians(g) for g in (-58, 30, 0)]
    y, z = perfil(0, p)[2]
    l = bpy.data.lights.new("nicho", "POINT")
    l.energy, l.color, l.shadow_soft_size = 14, BL.hex_para_linear(DESIGN["paleta"]["luz_dos_mortos"])[:3], .06
    o = bpy.data.objects.new("nicho", l)
    s.collection.objects.link(o)
    bpy.context.view_layer.update()
    o.location = arm.matrix_world @ arm.pose.bones["pelvis"].matrix @ arm.data.bones["pelvis"].matrix_local.inverted() @ Vector((0, y - .16, z + .05))
    s.cycles.max_bounces = 6
    im = foto((0, 0, 1600, 1200), larg / 1600, am, cam=27, longe=15, mira=(.0, 0, 1.58), tela=(1600, 1200), campo=17)
    im.save(saida, optimize=True)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "folha"
    if modo == "conceito":
        conceito(sys.argv[2] if len(sys.argv) > 2 else "desenho", sys.argv[3] if len(sys.argv) > 3 else AQUI / "conceito.png", *[int(v) for v in sys.argv[4:]])
    elif modo == "medir":
        medir()
    elif modo == "teste":
        mats, _ = cena()
        P = Prova(mats, acompanhantes())
        fora = pathlib.Path(sys.argv[2])
        for i, (n, f, az) in enumerate((("DESENHO", pose_parada, 45), ("PROPOSTA", pose_pisar, 25), ("PROPOSTA", pose_parada, 315), ("PROPOSTA", pose_parada, 0), ("PROPOSTA", pose_parada, 45), ("PROPOSTA", pose_parada, 90))):
            P.usar(n, f, az)
            foto(CAIXA, am=12).save(fora / f"t{i}.png")
    elif modo == "folha":
        folha()
