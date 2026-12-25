"""Prancha de conceito da linha Da Cova: as cinco peças no corpo do Venâncio, com um visual só. Só imagem: nada daqui vai para o jogo.

  python3 conceitos/cova.py --trab <pasta de rascunho> [--so corpo|jogo|perto|montar] [--vista nome] [--amostras 48] [--escala 1]

Desenho em kits/design-armas-novas.md, secção 5. O corpo vem de kits/glb/corpo.glb, parado no primeiro quadro do idle-loop; as peças são
feitas por cima dele já nessa pose, por isso não têm pesos nem UV. Fundo, letras, luz e câmera do jogo são os da foice.py.
Medidas em mm, posições em metros; frente = -Y, esquerda dele = +X.

O visual: couro cru castanho-claro com beira de lama, corda clara, ferro velho, e luz verde-água só na escrita das tampas de caixão e no nó
das costas. A Do Ossário é castanho-escuro com osso, a Do Claustro é branca e preta: a cor do meio e o X é que separam esta das duas.
"""
import argparse
import math
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import foice as F  # noqa: E402  (põe kits/ e estudio/ no caminho)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402
from scipy.interpolate import CubicSpline  # noqa: E402

import leve_malha as M  # noqa: E402
import niveis_b as NB  # noqa: E402
import pano_b as B  # noqa: E402
import texturas as T  # noqa: E402

KITS = AQUI.parent / "kits" / "glb"
sd, L = T.suave_degrau, T.lin_hex
P_ = "mixamorig:"

COURO, COURO_GASTO, LAMA, LAMA_SECA = "#6B5238", "#9A7C58", "#241B13", "#54432F"
CORDA, CORDA_FUNDO, SOLA, SACO = "#B7A57C", "#4A3B27", "#6A4E34", "#7A654A"
FERRO, FERRO_QUINA, FERRUGEM = "#9A9288", "#D8D2C8", "#6B4630"
LUZ, FORCA = "#3DFFC4", 1.25


# ==========================================================================
# O corpo parado
# ==========================================================================
class Colisor:
    """Tudo o que já está vestido, para a peça seguinte assentar por cima."""

    def __init__(s):
        s.V, s.F, s.n, s.arv = [], [], 0, None

    def mais(s, V_, F_):
        s.V.append(np.asarray(V_, float).reshape(-1, 3))
        s.F.append([[int(i) + s.n for i in f] for f in F_])
        s.n += len(s.V[-1])
        s.arv = None
        return s

    def objeto(s, *obs):
        for o in obs:
            s.mais([tuple(o.matrix_world @ v.co) for v in o.data.vertices], [p.vertices for p in o.data.polygons])
        return s

    def copia(s):
        c = Colisor()
        c.V, c.F, c.n = list(s.V), list(s.F), s.n
        return c

    def raio(s, o, d, ate=.6):
        if s.arv is None:
            s.arv = BVHTree.FromPolygons(np.concatenate(s.V).tolist(), [f for x in s.F for f in x])
        h = s.arv.ray_cast(Vector(o), Vector(d), ate)
        return (None, None) if h[0] is None else (np.array(h[0]), np.array(h[1]))


def vestir(arma="arma_t0"):
    """Corpo cheio parado, com a coluna, os sapatos de pano e o báculo. Devolve (malhas, ossos posados, materiais por peça -> colisor)."""
    arm, malhas = None, {}
    for arq in ("corpo", "peito_t0", "pes_t0", arma):
        antes = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(KITS / f"{arq}.glb"))
        novos = set(bpy.data.objects) - antes
        este = next(o for o in novos if o.type == "ARMATURE")
        arm = arm or este
        for o in novos:
            if o.type != "MESH":
                continue
            md = next((m for m in o.modifiers if m.type == "ARMATURE"), None)
            if md is None:
                bpy.data.objects.remove(o)
                continue
            md.object = arm
            malhas[arq.split("_")[0]] = o
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)
    ac = bpy.data.actions["idle-loop"]
    arm.animation_data.action = ac
    if ac.slots:
        arm.animation_data.action_slot = ac.slots[0]
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
    ossos = {b.name: np.array(arm.matrix_world @ b.matrix) for b in arm.pose.bones}
    # da peça do peito fica só a coluna
    me = malhas["peito"].data
    so = [m.name.split(".")[0] for m in me.materials]
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if so[f.material_index] != "osso"], context="FACES")
    bm.to_mesh(me)
    bm.free()
    malhas["coluna"] = malhas.pop("peito")
    dg = bpy.context.evaluated_depsgraph_get()
    folhas = {}
    o = malhas["corpo"]
    e = o.evaluated_get(dg)
    X = np.array([tuple(e.matrix_world @ v.co) for v in e.data.vertices])
    nomes = [g.name for g in o.vertex_groups]
    braco = np.zeros(len(X))
    mao = {k: np.zeros(len(X)) for k in ("LeftHand", "RightHand")}
    for v in o.data.vertices:
        for g in v.groups:
            n = nomes[g.group]
            if "Arm" in n or "Hand" in n or "manga" in n:
                braco[v.index] += g.weight
            for k in mao:
                if n == P_ + k:
                    mao[k][v.index] += g.weight
    for i, m in enumerate(o.data.materials):
        f = [tuple(p.vertices) for p in o.data.polygons if p.material_index == i]
        folhas[m.name.split(".")[0]] = f
    return dict(arm=arm, malhas=malhas, ossos=ossos, X=X, folhas=folhas, braco=braco, mao=mao)


# ==========================================================================
# Ferramentas de forma
# ==========================================================================
def ruido(P, cel, sem, oit=3):
    P = np.asarray(P, float)
    return T.ruido3(P.reshape(-1, 3).astype(np.float32), cel, sem, oit).reshape(P.shape[:-1]) - .5


def malha(nome, V_, F_, mat, atrib=None, vivo=50):
    me = bpy.data.meshes.new(nome)
    me.from_pydata(np.asarray(V_, float).reshape(-1, 3).tolist(), [], [tuple(map(int, f)) for f in F_])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(vivo))
    for k, x in (atrib or {}).items():
        x = np.asarray(x, np.float32)
        vet = x.ndim > 1 and x.shape[-1] == 3
        a = me.attributes.new(k, "FLOAT_VECTOR" if vet else "FLOAT", "POINT")
        a.data.foreach_set("vector" if vet else "value", x.ravel())
    ob = bpy.data.objects.new(nome, me)
    me.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
    bpy.context.scene.collection.objects.link(ob)
    return ob


def curva(pts, passo):
    """Curva lisa pelos pontos, com passo igual (m)."""
    p = np.asarray(pts, float)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    f = CubicSpline(t, p)(np.linspace(0, t[-1], 900)) if len(p) > 2 else p[0] + (p[1] - p[0]) * np.linspace(0, 1, 900)[:, None]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]
    k = np.linspace(0, s[-1], max(int(s[-1] / passo), 3) + 1)
    return np.stack([np.interp(k, s, f[:, i]) for i in range(3)], 1), k * 1000


def tangente(p):
    t = np.gradient(p, axis=0)
    return t / np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)


def quadro(p, ref=None):
    """Tangente, normal e lado: a normal segue `ref` (n,3) ou anda com a curva."""
    t = tangente(p)
    if ref is not None:
        n = np.broadcast_to(np.asarray(ref, float), t.shape)
        n = n - t * (n * t).sum(1, keepdims=True)
    else:
        n = np.empty_like(t)
        u = np.cross(t[0], np.eye(3)[np.abs(t[0]).argmin()])
        for i, x in enumerate(t):
            u = u - x * (u @ x)
            u = u / np.linalg.norm(u)
            n[i] = u
    n = B.unit(n)
    return t, n, np.cross(t, n)


def tubo(nome, p, raio, mat, lados=20, ref=None, chato=1.0, atrib=None, vivo=60):
    """Vareta redonda pela curva `p` (m); `raio` em mm, um valor ou um por ponto."""
    t, n, b = quadro(p, ref)
    q = np.arange(lados) * 2 * math.pi / lados
    r = np.broadcast_to(np.asarray(raio, float), len(p))[:, None, None] / 1000
    A = p[:, None] + r * (n[:, None] * (np.cos(q) * chato)[None, :, None] + b[:, None] * np.sin(q)[None, :, None])
    k, m = lados, len(p)
    F_ = list(F._grade(m, k, fecha=True)[:, ::-1]) + [np.arange(k), (np.arange(k) + (m - 1) * k)[::-1]]
    return malha(nome, A, F_, mat, atrib, vivo)


def corda(nome, p, diam, mat="corda", fecha_pontas=True):
    """Corda de três pernas torcidas de verdade. `vale` = fundo entre as pernas; `fio` = coordenada para as fibras."""
    r = diam / 2
    p, s = curva(p, r / 5 / 1000)
    t, n, b = quadro(p)
    lados = 30
    q = np.arange(lados) * 2 * math.pi / lados
    fase = q[None] - 2 * math.pi * s[:, None] / (6.4 * r)
    c = np.abs(np.cos(1.5 * fase))
    raio = r * (.80 + .27 * c ** .8 + .10 * ruido(p, .012, 71)[:, None])
    if fecha_pontas:
        k = np.minimum(s, s[-1] - s)
        raio = raio * np.sqrt(np.clip(1 - (1 - np.clip(k / (r * .7), 0, 1)) ** 2, .02, 1))[:, None]
    A = p[:, None] + (n[:, None] * np.cos(q)[None, :, None] + b[:, None] * np.sin(q)[None, :, None]) * raio[..., None] / 1000
    perna = np.floor((1.5 * fase / math.pi + .5)) % 3
    x = (1.5 * fase / math.pi + .5) % 1
    fio = np.stack([np.broadcast_to(s[:, None], x.shape) * .0002, x * r * .0022 + perna * .05, perna * .1], -1)
    m = len(p)
    return malha(nome, A, list(F._grade(m, lados, fecha=True)[:, ::-1]) + [np.arange(lados), (np.arange(lados) + (m - 1) * lados)[::-1]], mat,
                 dict(vale=1 - np.clip(c / .55, 0, 1), fio=fio, perna=perna), 80)


def envolve(h, passo, larg, rijo, cai=.42):
    """Altura do que está por baixo -> a do couro por cima: estica-se de crista em crista, não desce às pregas nem cai a pique num degrau."""
    alto = h.copy()
    for i in range(1, int(120 / passo[0])):
        alto[i:] = np.maximum(alto[i:], h[:-i] - cai * i * passo[0])
        alto[:-i] = np.maximum(alto[:-i], h[i:] - cai * i * passo[0])
    h = alto
    k = max(int(larg / passo[0]), 1) | 1, max(int(larg / passo[1]), 1) | 1
    e = ndi.grey_closing(h, size=k, mode="nearest")
    g = ndi.gaussian_filter(e, (rijo / passo[0], rijo / passo[1]), mode="nearest")
    falta = ndi.gaussian_filter(np.maximum(h - g, 0), (rijo / passo[0] / 2, rijo / passo[1] / 2), mode="nearest")
    return g + falta * 1.5


def fita(nome, col, pts, nor, meia, esp, mat="couro", passo=1.0, rijo=9.0, folga=.8, perfil=None, contorno=None, sobe=.12, atrib=None, solta=0.0, mexe=None):
    """Tira ou placa de couro que assenta no `col`: `pts` a linha do meio, `nor` para fora (por ponto), `meia` a meia largura em mm (número
    ou função de s, L -> (esquerda, direita)), `esp` a espessura. Devolve (objeto, quadro para pôr ferragem em cima)."""
    p, s = curva(pts, passo / 1000)
    t0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.asarray(pts, float), axis=0), axis=1))]
    n = np.stack([np.interp(np.linspace(0, 1, len(p)), t0 / t0[-1], np.asarray(nor, float)[:, i]) for i in range(3)], 1)
    t, n, lado = quadro(p, n)
    me = meia(s, s[-1]) if callable(meia) else (np.full(len(s), -float(meia)), np.full(len(s), float(meia)))
    larg = max(np.max(me[1] - me[0]), 1)
    k = max(int(larg / passo), 8) + 1
    x = np.linspace(0, 1, k)[None]
    v = me[0][:, None] * (1 - x) + me[1][:, None] * x
    base = p[:, None] + lado[:, None] * v[..., None] / 1000
    pu = max(int(3 / passo), 1)                                               # raios de 3 em 3 mm: o resto é interpolado
    iu, iv = np.unique(np.r_[np.arange(0, len(p), pu), len(p) - 1]), np.unique(np.r_[np.arange(0, k, pu), k - 1])
    H = np.full((len(iu), len(iv)), np.nan)
    for a, i in enumerate(iu):
        for c, j in enumerate(iv):
            q, _ = col.raio(base[i, j] + n[i] * sobe, -n[i], sobe * 2)
            if q is not None:
                H[a, c] = (q - base[i, j]) @ n[i] * 1000
    if np.isnan(H).all():
        raise ValueError(nome)
    if np.isnan(H).any():
        ok = ~np.isnan(H)
        ind = ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True)
        H = H[tuple(ind)]
    H = envolve(H, (pu * passo, pu * passo), 34, rijo)
    from scipy.interpolate import RegularGridInterpolator
    G = RegularGridInterpolator((iu, iv), H)(np.stack(np.meshgrid(np.arange(len(p)), np.arange(k), indexing="ij"), -1))
    y0 = np.minimum(v - me[0][:, None], me[1][:, None] - v)
    beira = y0 if contorno is None else contorno(np.broadcast_to(s[:, None], v.shape), v, s[-1])
    if contorno is None:
        beira = np.minimum(beira, np.minimum(s, s[-1] - s)[:, None] + (0 if solta >= 0 else 99))
    e = esp * (.72 + .28 * np.sqrt(np.clip(1 - (1 - np.clip(beira / 3, 0, 1)) ** 2, 0, 1)))
    if perfil is not None:
        e = e + perfil(beira, np.broadcast_to(s[:, None], v.shape), v, s[-1])
    pos0 = base + n[:, None] * G[..., None] / 1000
    e = e + .8 * ruido(pos0, .022, 5) + .5 * ruido(pos0, .007, 6, 2)
    if mexe is not None:
        e = e + mexe(s[:, None], v)
    topo = pos0 + n[:, None] * (e + folga)[..., None] / 1000
    baixo = pos0 + n[:, None] * (folga - 1.0) / 1000 if False else pos0 + n[:, None] * np.full(G.shape, folga - 1.5)[..., None] / 1000
    m = len(p)
    # volta da beira
    r = np.r_[np.arange(k), np.arange(1, m) * k + k - 1, (m - 1) * k + np.arange(k - 2, -1, -1), np.arange(m - 2, 0, -1) * k]
    V_ = np.vstack([topo.reshape(-1, 3), topo.reshape(-1, 3)[r], baixo.reshape(-1, 3)[r]])
    nr, b0 = len(r), m * k
    a, b_ = np.arange(nr), (np.arange(nr) + 1) % nr
    F_ = np.vstack([F._grade(m, k), np.stack([b0 + b_, b0 + a, b0 + nr + a, b0 + nr + b_], 1)])
    at = dict(beira=beira, corre=np.broadcast_to(s[:, None], v.shape), atrav=v)
    for q, f in (atrib or {}).items():
        at[q] = f(beira, at["corre"], v, s[-1])
    at = {q: np.r_[np.asarray(w, float).ravel(), np.asarray(w, float).ravel()[r], np.asarray(w, float).ravel()[r]] for q, w in at.items()}
    at["corte"] = np.r_[np.zeros(m * k), np.ones(2 * nr)]
    ob = malha(nome, V_, F_, mat, at, 50)
    return ob, dict(s=s, topo=topo, n=n, t=t, lado=lado, v=v)


def sobre(q, s, v):
    """Ponto e quadro (t, n, lado) em cima de uma fita, em mm ao longo e de través."""
    i = int(np.clip(np.searchsorted(q["s"], s), 0, len(q["s"]) - 1))
    j = int(np.abs(q["v"][i] - v).argmin())
    a, b = max(i - 6, 0), min(i + 6, len(q["s"]) - 1)
    c, d = max(j - 6, 0), min(j + 6, q["v"].shape[1] - 1)
    t = B.unit(q["topo"][b, j] - q["topo"][a, j])
    l_ = B.unit(q["topo"][i, d] - q["topo"][i, c])
    n = B.unit(np.cross(l_, t))
    n = n * np.sign(n @ q["n"][i])
    return q["topo"][i, j], t, n, np.cross(t, n)


def lingote(nome, partes, mat, vivo=25):
    """Junta sólidos (V, F) numa malha só."""
    V_, F_, n = [], [], 0
    for a, f in partes:
        V_.append(np.asarray(a))
        F_ += [[int(i) + n for i in g] for g in f]
        n += len(a)
    return malha(nome, np.vstack(V_), F_, mat, None, vivo)


def _aneis(an):
    n, k = len(an), len(an[0])
    return np.concatenate(an), list(F._grade(n, k, fecha=True)[:, ::-1]) + [np.arange(k), (np.arange(k) + (n - 1) * k)[::-1]]


def cravo(p, d, comp=36.0, base=8.0, giro=0.0, torto=(0, 0, 0)):
    """Prego de caixão de ponta para fora: arruela martelada, haste de quatro faces, ponta torta."""
    d = B.unit(np.asarray(d, float))
    u = B.unit(np.cross(d, np.eye(3)[np.abs(d).argmin()]))
    w = np.cross(d, u)
    u, w = u * math.cos(giro) + w * math.sin(giro), w * math.cos(giro) - u * math.sin(giro)
    a = np.arange(4) * math.pi / 2 + math.pi / 4
    q = np.array([.86, 1.0, .86, 1.0, .86, 1, .86, 1])
    e = np.arange(8) * math.pi / 4
    arruela = _aneis([p + (d * h + (u * np.cos(e)[:, None] + w * np.sin(e)[:, None]) * (r * q)[:, None]) / 1000 for h, r in ((-3, base * 1.25), (1.2, base * 1.25), (3.2, base * .95))])
    torto = np.asarray(torto, float)
    haste = _aneis([p + (d * h * comp + torto * h ** 2 * comp + (u * np.cos(a)[:, None] + w * np.sin(a)[:, None]) * base * r) / 1000
                    for h, r in ((0, .72), (.12, .66), (.55, .44), (.85, .24), (1, .03))])
    return [arruela, haste]


def cabeca(p, n, t, meia=8.0, alto=5.0):
    """Cabeça de prego forjada: quatro facetas."""
    l_ = np.cross(t, n)
    an = []
    for h, r in ((-2, 1), (alto * .35, 1), (alto, .30)):
        an.append(np.array([p + (n * h + (t * a + l_ * b) * meia * r) / 1000 for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]))
    V_, F_ = _aneis(an)
    return V_, [f[::-1] for f in F_]


def argola(nome, c, n, u, R, r, col=None, mat="metal", oval=1.0):
    """Aro de ferro forjado, deitado no plano de normal `n`."""
    w = np.cross(n, u)
    a = np.linspace(0, 2 * math.pi, 97)[:-1]
    b = np.arange(14) * 2 * math.pi / 14
    q = c + (u * np.cos(a)[:, None] * oval + w * np.sin(a)[:, None]) * R / 1000
    fora = u * np.cos(a)[:, None] + w * np.sin(a)[:, None]
    rr = r * (1 + .10 * np.sin(5 * a + 1) * np.sin(3 * a))
    V_ = q[:, None] + (fora[:, None] * np.cos(b)[None, :, None] + n * np.sin(b)[None, :, None]) * rr[:, None, None] / 1000
    F_ = [f for i in range(96) for j in range(14) for f in [((i * 14 + j), ((i + 1) % 96) * 14 + j, ((i + 1) % 96) * 14 + (j + 1) % 14, i * 14 + (j + 1) % 14)]]
    return malha(nome, V_, F_, mat, None, 60)


def gancho(nome, p, baixo, frente, tam=100.0, r=5.0, mat="metal"):
    """Gancho de arrasto: olhal, haste, volta e ponta com farpa. `p` é o olhal; `frente` o plano onde a volta abre."""
    baixo = B.unit(np.asarray(baixo, float))
    u = B.unit(np.asarray(frente, float) - baixo * (np.asarray(frente, float) @ baixo))
    k = tam / 100
    q = np.array([(0, 9), (0, 20), (0, 42), (-1, 58), (3, 76), (17, 89), (35, 84), (43, 66), (41, 46)], float) * k
    c = p + (u * q[:, :1] + baixo * q[:, 1:]) / 1000
    c, s = curva(c, .0015)
    f = s / s[-1]
    raio = np.interp(f, [0, .1, .6, .8, 1], [r * .9, r, r * 1.15, r * .85, .3])
    obs = [tubo(nome, c, raio, mat, 12)]
    n = np.cross(u, baixo)
    obs.append(argola(nome + "_olhal", p, n, u, 10 * k, r * .72, mat=mat))
    tip = c[int(len(c) * .93)]
    t = tangente(c)[int(len(c) * .93)]
    obs.append(lingote(nome + "_farpa", cravo(tip, B.unit(-t * .85 + u * -.75), 17 * k, 3.4 * k)[1:], mat))
    return obs


# ==========================================================================
# As peças
# ==========================================================================
def proxy(P, c=(0, -.045, 1.13), r=(.27, .19, .40)):
    """Para fora do tronco, liso: a normal de um ovo do tamanho dele."""
    P = np.asarray(P, float)
    return B.unit((P - c) / np.square(r))


def assenta(col, pts, sobe=.25, c=None):
    """Pontos aproximados -> pontos em cima do que já está vestido, e o "para fora" liso."""
    pts = np.asarray(pts, float)
    n = proxy(pts) if c is None else B.unit(pts - np.asarray(c))
    r = []
    for p, d in zip(pts, n):
        q, _ = col.raio(p + d * sobe, -d, sobe * 2.5)
        r.append(p if q is None else q)
    return np.array(r), n


def rebordo(alto=1.8, onde=10.0):
    return lambda b, s, v, L_: alto * sd(onde, onde - 1.6, b) - .7 * np.exp(-((b - onde - 1.4) / 1.1) ** 2)


def arreio(c):
    """Duas tiras em X à frente e atrás, argola e gancho; ombreira de couro à direita; meada de corda à esquerda; nó e ganchos nas costas."""
    X, fo, br = c["X"], c["folhas"], c["braco"]
    col = Colisor()
    for k in ("osso__la", "tinta_preta", "osso__tunica", "habito", "osso__escapulario"):
        col.mais(X, [f for f in fo[k] if k == "osso__la" or br[list(f)].max() < .35])
    c["col"] = col
    obs, cab = [], []
    # ---- as duas tiras: ombro, cruz da frente, flanco do outro lado, costas, cruz de trás
    FZ, TZ = 1.335, 1.375
    meio = {}
    for i, l_ in enumerate((1, -1)):
        guia = [(l_ * .135, .055, 1.455), (l_ * .140, -.035, 1.462), (l_ * .118, -.12, 1.425), (l_ * .060, -.19, 1.378), (0, -.21, FZ), (-l_ * .070, -.20, 1.292), (-l_ * .150, -.17, 1.235),
                (-l_ * .190, -.07, 1.17), (-l_ * .185, .04, 1.17), (-l_ * .135, .13, 1.245), (-l_ * .065, .17, 1.315), (0, .17, TZ), (l_ * .062, .14, 1.42), (l_ * .118, .085, 1.452)]
        guia = guia[7:] + guia[:8]                                              # a emenda fica debaixo do braço
        p, n = assenta(col, guia)
        o, q = fita(f"tira{i}", col, p, n, 32, 6.5, perfil=rebordo(), solta=-1)
        col.objeto(o)
        obs.append(o)
        meio[l_] = q
        s_cruz = [q["s"][np.abs(np.linalg.norm(q["topo"][:, q["v"].shape[1] // 2] - p[k], axis=1)).argmin()] for k in (11, 4)]
        for s in np.arange(30, q["s"][-1] - 20, 58):
            if min(abs(s - k) for k in s_cruz) > 62:
                P, t, nn, _ = sobre(q, s, 0)
                cab.append(cabeca(P, nn, t, 7.5, 5.5))
    # ---- argola à frente, presa por quatro passadores de couro
    ce, n = assenta(col, [(0, -.21, FZ)])
    n = B.unit(n[0] + [0, 0, .12])
    ce = ce[0] + n * .007
    u = np.array([1.0, 0, 0])
    obs.append(argola("argola", ce, n, u, 52, 8.5))
    col.objeto(obs[-1])
    w = np.cross(n, u)
    for a in (38, 142, 218, 322):
        d = u * math.cos(math.radians(a)) + w * math.sin(math.radians(a)) * (1 if (np.cross(n, u) @ [0, 0, 1]) > 0 else -1)
        pp = [ce + d * r / 1000 for r in (30, 52, 74, 94)]
        o, q = fita("passador", col, pp, [n] * 4, 18, 4.5, rijo=6, perfil=rebordo(.8, 4))
        obs.append(o)
        P, t, nn, _ = sobre(q, q["s"][-1] - 11, 0)
        cab.append(cabeca(P, nn, t, 6, 5))
    base = ce - np.array([0, 0, .052]) + n * .002
    obs += gancho("gancho_f", base + np.array([0, -.004, -.012]), (0, -.06, -1), (-1, 0, 0), 140, 7.0)
    # ---- fivelas à frente, uma em cada ponta de baixo do X
    for l_, q in meio.items():
        i = np.abs(np.linalg.norm(q["topo"][:, q["v"].shape[1] // 2] - np.array([-l_ * .115, -.19, 1.262]), axis=1)).argmin()
        P, t, nn, la = sobre(q, q["s"][i], 0)
        an = np.linspace(0, 2 * math.pi, 73)
        x, y = np.sign(np.cos(an)) * np.abs(np.cos(an)) ** .35 * 24, np.sign(np.sin(an)) * np.abs(np.sin(an)) ** .35 * 40
        obs.append(tubo("fivela", P + (t * x[:, None] + la * y[:, None] + nn * 4.0) / 1000, 4.6, "metal", 10, ref=nn))
        obs.append(tubo("fuzilhao", np.array([P + (t * a + nn * h) / 1000 for a, h in ((-27, 5), (-12, 8), (10, 8), (30, 6))]), [4, 3.8, 3.4, 2.6], "metal", 8, ref=nn))
    # ---- ombro direito: três lâminas de couro, como telhas, com cravos
    for i, (x, z, meia) in enumerate(((.268, 1.345, 40), (.222, 1.405, 42), (.172, 1.442, 40))):
        g = [(-x * .84, -.172 + .012 * i, z - .088), (-x * .97, -.120, z - .034), (-x * 1.06, -.045, z), (-x * 1.05, .005, z - .002), (-x * 1.00, .055, z - .030), (-x * .95, .090, z - .066)]
        p, n = assenta(col, g, c=(-.08, -.03, 1.22))
        o, q = fita(f"telha{i}", col, p, n, lambda s, L_, m=meia: (-m * np.sin(np.pi * np.clip(s / L_, .02, .98)) ** .30, m * np.sin(np.pi * np.clip(s / L_, .02, .98)) ** .30), 8.5,
                    rijo=20, perfil=rebordo(2.2), atrib=dict(gasto=lambda b, s, v, L_: sd(8, 26, b) * np.sin(np.pi * s / L_)), solta=-1)
        col.objeto(o)
        obs.append(o)
        for f in ((.30, .5, .70) if i < 2 else (.36, .64)):
            P, t, nn, la = sobre(q, q["s"][-1] * f, 8 if i == 0 else 4)
            obs.append(lingote("cravo", cravo(P, nn + np.array([-.35, 0, .25]), 44 - 5 * i, 10.5, .4), "metal"))
        for f in (.10, .90):
            P, t, nn, la = sobre(q, q["s"][-1] * f, 0)
            cab.append(cabeca(P, nn, t, 6.5, 5))
    # ---- ombro esquerdo: a meada
    linhas = []
    for i in range(5):
        x = .176 + .0225 * i
        z = 1.452 - .024 * i - .004 * i * i
        g = [(.112 + .022 * i, -.20, 1.286 + .004 * i), (.140 + .010 * i, -.19, 1.338), (x * .93, -.150, z - .068), (x * 1.02, -.095, z - .024), (x * 1.03, -.040, z), (x * 1.03, .015, z - .004),
             (x * 1.0, .060, z - .034), (.142 + .012 * i, .100, 1.345), (.118 + .022 * i, .115, 1.285)]
        p, n = assenta(col, g, c=(.08, -.03, 1.20))
        q, _ = curva(p, .004)
        m = np.stack([np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(n)), n[:, k]) for k in range(3)], 1)
        q2 = []
        for a, d in zip(q, m):
            h, _ = col.raio(a + d * .1, -d, .2)
            q2.append(a if h is None else h)
        k = np.linspace(0, 1, len(q))
        monte = (i % 2) * (np.exp(-((k - .15) / .10) ** 2) + np.exp(-((k - .85) / .10) ** 2)) * .013
        q2 = ndi.gaussian_filter1d(np.array(q2), 4, axis=0, mode="nearest") + m * (.0095 + monte)[:, None] + np.sin(np.linspace(0, 9 + i, len(q)))[:, None] * [.0012, 0, 0]
        linhas.append(q2)
        obs.append(corda(f"meada{i}", q2, 21))
    A = np.array([[np.array([np.interp(f, np.linspace(0, 1, len(q)), q[:, k]) for k in range(3)]) for f in (.15, .85)] for q in linhas])
    for k in (0, 1):                                                         # atada à frente e atrás
        meio_ = A[2, k]
        la = B.unit(A[4, k] - A[0, k])
        n = B.unit(meio_ - np.array([.10, -.03, 1.30]))
        n = B.unit(n - la * (n @ la))
        t = np.cross(la, n)
        W_ = np.linalg.norm(A[4, k] - A[0, k]) * 500 + 15
        a = np.linspace(0, 4 * 2 * math.pi, 400)
        pp = np.mean(A[:, k], 0) + (la * (np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .7 * W_)[:, None] + n * (np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .8 * 24)[:, None] + t * (-15 + 30 * a / a[-1])[:, None]) / 1000
        obs.append(corda("atadura", pp + n * .008, 9.5))
    # ---- costas: o nó, e duas pontas com gancho
    ce, n = assenta(col, [(0, .17, TZ)])
    ce, n = ce[0], B.unit(n[0] * [0, 1, .4])
    u, w = np.array([1.0, 0, 0]), None
    w = B.unit(np.cross(u, n))
    w = w * np.sign(w[2])
    a = np.linspace(0, 2 * math.pi, 241)
    pp = ce + (u * ((np.sin(a) + 2 * np.sin(2 * a)) * 17)[:, None] + w * ((np.cos(a) - 2 * np.cos(2 * a)) * 15)[:, None] + n * (14 - 8 * np.sin(3 * a))[:, None]) / 1000
    obs.append(corda("no", pp, 19, "corda_luz", fecha_pontas=False))
    for l_, comp in ((1, .205), (-1, .165)):
        z0 = TZ - .035
        g = [(l_ * .012, .19, z0 + .02), (l_ * .040, .19, z0 - .02)] + [(l_ * (.066 + .010 * k), .20, z0 - .06 - (comp - .02) * k) for k in (0, .33, .66, 1)]
        p, m = assenta(col, g)
        q, _ = curva(p, .004)
        d = np.stack([np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(m)), m[:, k]) for k in range(3)], 1)
        q2 = [col.raio(x + y * .1, -y, .2)[0] for x, y in zip(q, d)]
        q = ndi.gaussian_filter1d(np.array([x if y is None else y for x, y in zip(q, q2)]), 5, axis=0, mode="nearest")
        q = q + d * np.interp(np.linspace(0, 1, len(q)), [0, .2, 1], [.012, .0075, .009])[:, None]
        q[:, 1] = np.maximum.accumulate(q[:, 1] * 0 + q[:, 1])                   # pende: não volta a entrar no pano
        obs.append(corda("ponta", q, 13))
        obs += gancho("gancho_c", q[-1] + np.array([0, .002, -.010]), (0, .05, -1), (l_, 0, 0), 120, 6.0)
    obs.append(lingote("cabecas", cab, "metal"))
    return obs


COSTURAS = (("u", -31, -70, 128), ("u", 31, -70, 128), ("f", 58, 31, 88), ("f", 34, -88, -31), ("f", -14, 31, 88))    # ao comprido e, de cada lado, remendos


def capuz(c):
    """Capuz pregado: gomos de couro cosidos por cima do capuz, pala curta na testa, dobras na nuca, duas fiadas de cravos com a corda a ziguezaguear entre elas; saco cosido na boca."""
    la = B.ler(KITS / "corpo.glb", "osso__la", "capuz")
    borda = la.borda()
    m = la.V[borda].mean(1)
    boca = B.adensar(la.V, borda[(m[:, 2] > 1.50) & (np.abs(m[:, 0]) < .08) & (m[:, 1] < -.1)])

    def campo(P):
        a = np.abs(np.degrees(np.arctan2(P[:, 0], P[:, 1] + .055)))
        z = 1.480 + .052 * sd(45, 105, a) + .004 * np.sin(np.radians(a) * 7)
        return np.maximum((z - P[:, 2]) * 1000, 3 + 13 * sd(1.60, 1.65, P[:, 2]) - B.distancia(boca, P))
    d = campo(la.V)
    p = la.faces((d[la.F] < 20).any(1) & (la.V[la.F][:, :, 2].min(1) > 1.42))
    p = B.refinar(p, lambda q: np.full(len(q), .0042), 7)
    p = B.sem_migalhas(B.cortar(p, campo(p.V)))
    d = -campo(p.V)
    # gomos: `u` graus para o lado, `f` graus da testa (-) à nuca (+), medidos do meio da cabeça na pose
    ca = np.array(c["ossos"][P_ + "Head"][:3, 3]) + np.array([0, -.02, .10])
    rel = M.Malha(p.V, p.F, p.W).posar(B.guarda()) - ca
    raio = np.linalg.norm(rel, axis=1)
    u, f = np.degrees(np.arcsin(rel[:, 0] / raio)), np.degrees(np.arctan2(rel[:, 1], rel[:, 2]))
    mm = raio * 1000 * math.pi / 180
    dc, tom = np.full(len(u), 99.0), np.full(len(u), 1.0)
    for tipo, q, a0, a1 in COSTURAS:
        x, y, k = (u, f, mm) if tipo == "u" else (f, u, mm * np.cos(np.radians(u)) if tipo == "f" else mm)
        dc = np.where((y > a0) & (y < a1), np.minimum(dc, np.abs(x - q) * k), dc)
    dc = np.minimum(dc, np.abs(u) * mm)
    gomo = np.digitize(u, [-31, 0, 31]) * 9 + np.where(u > 31, (f > 58) * 3 + (f > -14) * 1, np.where(u < -31, (f > 34) * 3, 0))
    tom = np.random.default_rng(8).uniform(.72, 1.12, 60)[gomo]
    # cada gomo é gordo, a costura afunda; na nuca o couro sobra e dobra
    h = 6 + 7.0 * (1 - np.exp(-dc / 15)) - 3.0 * np.exp(-(dc / 3.2) ** 2) + 13 * ruido(p.V, .095, 63, 2) + 2.6 * ruido(p.V, .040, 61) + 1.4 * ruido(p.V, .013, 62)
    nuca = sd(62, 92, f) * np.cos(np.radians(np.clip(u * 1.1, -90, 90)))
    h = h + nuca * (9 * np.sin(np.radians((f - 62) * 9 + 14 * np.sin(np.radians(u * 5)))) + 6)
    az = np.arctan2(p.V[:, 0], p.V[:, 1] + .055)
    h = h + sd(1.615, 1.560, p.V[:, 2]) * 4.5 * np.sin(az * 8 + 1.2 * np.sin(az * 3) + (p.V[:, 2] - 1.5) * 25)      # franzido no pescoço
    h = np.maximum(h, 2.5)
    Vv, Ff, W, orig, _ = B.fechar(p, h, [(5.5, .2), (1.0, 0)], alisa=0, minimo=2.5)
    pos = M.Malha(Vv, Ff, W).posar(B.guarda())
    pele = p.V[orig]
    topo = pos.copy()
    da = d[orig]
    ang = np.arctan2(pele[:, 0], -(pele[:, 1] + .02))
    k = np.exp(-(ang / .34) ** 2) * np.exp(-(da / 34)) * (pele[:, 2] > 1.62)      # a testa faz uma pala curta
    topo += k[:, None] * np.array([0, -.024, .006])
    k = np.exp(-((f - 64) / 21) ** 2 - (u / 30) ** 2)[orig]                      # atrás, um fole curto e mole, sem ponta
    topo += k[:, None] * np.array([0, .026, -.006])
    a = np.arctan2(pele[:, 0], pele[:, 1] + .055)
    s = a * 125
    at = dict(beira=da, corre=s, atrav=da, gasto=sd(1.70, 1.765, pele[:, 2]) * .6, lama=np.maximum(.9 * np.exp(-(pele[:, 0] / .030) ** 2), .8 * sd(75, 15, da)), corte=np.zeros(len(topo)),
              costura=np.exp(-(dc[orig] / 3.4) ** 2), tom=tom[orig])
    casca = malha("casca", topo, Ff, "couro", at, 60)
    obs = [casca]
    col = Colisor().objeto(casca)
    # beira enrolada: um cordão de couro em volta de tudo
    volta = max(B.volta(p.borda()), key=len)
    dono = {}
    for i, o in enumerate(orig):
        dono.setdefault(int(o), i)
    b = topo[[dono[i] for i in volta]]
    b = b[np.r_[True, np.linalg.norm(np.diff(b, axis=0), axis=1) > 1e-5]]
    for _ in range(3):
        b = np.vstack([b[-6:], b, b[:6]])
        b = ndi.gaussian_filter1d(b, 1.6, axis=0)[6:-6]
    q, s = curva(b, .002)
    r = 11.5 + 2.4 * ruido(q, .03, 66) + .9 * np.sin(s / 9)
    obs.append(tubo("beira", q, r, "beira", 16))
    # eixo da crista na pose: por onde a costura anda, da testa à nuca
    fi = np.radians(np.linspace(-58, 128, 13))                                  # 0 = topo; negativo = testa
    cravos, corda_p = [], []
    linha = {}
    for lado in (-1, 1):
        linha[lado] = []
        for f in fi:
            dd = np.array([lado * .16, math.sin(f), math.cos(f)])
            dd = B.unit(dd)
            h, nn = col.raio(ca + dd * .35, -dd, .5)
            if h is not None:
                linha[lado].append((h, B.unit(dd + np.array([lado * .16, 0, 0]))))
    n = min(len(linha[1]), len(linha[-1]))
    for i in range(n):
        for lado in (-1, 1):
            h, dd = linha[lado][i]
            if i % 2 == 0:
                f = i / max(n - 1, 1)
                cravos += cravo(h, dd, 36 + 26 * math.sin(math.pi * min(f * 1.10 + .12, 1)), 12, .3)
    for i in range(n):
        for lado in ((-1, 1) if i % 2 else (1, -1)):
            h, dd = linha[lado][i]
            corda_p.append(h + dd * .0065 + np.array([-lado * .002, 0, 0]))
    obs.append(lingote("cravos_c", cravos, "metal"))
    for i in range(0, n, 2):                                                   # a corda laça os cravos dois a dois, em X
        for j, l0 in ((i + 2, -1), (i + 2, 1)):
            if j < n:
                a0, d0 = linha[l0][i]
                a1, d1 = linha[-l0][j]
                me = (a0 + a1) / 2
                dm = B.unit(d0 + d1)
                h, _ = col.raio(me + dm * .1, -dm, .2)
                me = h if h is not None else me
                obs.append(corda("laco", np.array([a0 + d0 * .005 + (a0 - a1) * .10, a0 + d0 * .0075, me + dm * (.0065 if l0 < 0 else .0135), a1 + d1 * .0075, a1 + d1 * .005 + (a1 - a0) * .10]), 9.5))
    for l0 in (-1, 1):                                                          # duas pontas na nuca
        a0, d0 = linha[l0][n - 1]
        pp = [a0 + d0 * .006]
        for k in range(1, 5):
            g = a0 + np.array([l0 * .010 * k, .01, -.022 * k])
            dd = B.unit(np.array([0, 1, .1]))
            h, _ = col.raio(g + dd * .1, -dd, .2)
            pp.append((h if h is not None else pp[-1] + [0, 0, -.02]) + dd * .006)
        obs.append(corda("ponta_c", np.array(pp), 10))
    # pontos de tira de couro atravessados nas costuras dos gomos
    for tipo, q, a0, a1 in COSTURAS:
        for y in np.arange(a0 + 4, a1 - 2, 12.5):
            y, pp, torto = y + 2 * math.sin(7 * y), [], 2.4 * math.sin(5 * y + q)
            for lado, alto in ((-1, -.002), (-.8, .0022), (0, .0048), (.8, .0022), (1, -.002)):
                uu, ff = (q + 3.9 * lado, y + torto * lado) if tipo == "u" else (y + torto * lado, q + 3.9 * lado)
                uu, ff = math.radians(uu), math.radians(ff)
                dd = np.array([math.sin(uu), math.cos(uu) * math.sin(ff), math.cos(uu) * math.cos(ff)])
                hh, _ = col.raio(ca + dd * .35, -dd, .5)
                if hh is None or col.raio(ca + dd * .35, -dd, .5)[0][2] < b[:, 2].min():
                    break
                pp.append(hh + dd * alto)
            if len(pp) == 5:
                obs.append(tubo("ponto_g", curva(np.array(pp), .001)[0], 2.8, "ponto", 10))
    # ---- saco na boca, cosido
    X, fo = c["X"], c["folhas"]
    rosto = Colisor().mais(X, fo["pele"])
    olho = np.mean([X[list(f)].mean(0) for f in fo["olhos"]], 0)
    g = [olho + np.array([0, -.03, z]) for z in (-.026, -.05, -.075, -.10, -.125)]
    n = [np.array([0, -1.0, 0])] * 5
    o, q = fita("saco", rosto, g, n, lambda s, L_: (-(62 - 16 * (s / L_) ** 2), 62 - 16 * (s / L_) ** 2), 3.0, "saco", rijo=5, solta=-1,
                mexe=lambda s, v: 1.6 * np.sin(v / 6 + 2 * np.sin(s / 17)) * np.exp(-((s - 36) / 16) ** 2))
    obs.append(o)
    for x in np.linspace(-26, 26, 5):
        for a, b_ in ((-7, 7), (7, -7)):
            p0, p1, pm = (sobre(q, 36 + s_, x + v_) for s_, v_ in ((-9, a * .6), (9, b_ * .6), (0, 0)))
            obs.append(corda("ponto_boca", np.array([p0[0] - p0[2] * .002, p0[0] + p0[2] * .002, pm[0] + pm[2] * .0035, p1[0] + p1[2] * .002, p1[0] - p1[2] * .002]), 4.2))
    return obs


def luvas(c):
    """Corda enrolada no antebraço e punho; meia-luva de couro com ferro nos nós dos dedos."""
    X, fo = c["X"], c["folhas"]
    # as veias acesas são tirinhas à flor da pele: debaixo da luva e da corda saem, senão furam o couro
    H = c["ossos"][P_ + "RightHand"][:3, 3]
    d = B.unit(c["ossos"][P_ + "RightForeArm"][:3, 3] - H)
    some = {tuple(f) for f in fo["espectral"] if np.linalg.norm(X[list(f)] - H, axis=1).max() < .16 and ((X[list(f)] - H) @ d).max() < .125}
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(c["malhas"]["corpo"].data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if tuple(v.index for v in f.verts) in some], context="FACES_ONLY")
    bm.to_mesh(c["malhas"]["corpo"].data)
    bm.free()
    obs = []
    for ld in ("Right", "Left"):
        FA, HA = c["ossos"][P_ + ld + "ForeArm"], c["ossos"][P_ + ld + "Hand"]
        cot, pun = FA[:3, 3], HA[:3, 3]
        d = B.unit(cot - pun)
        fs = [f for k in (("necrose", "tinta_preta__pele", "habito", "cinza_mortalha", "espectral") if ld == "Right" else ("pele", "tinta_preta__pele")) for f in fo[k]]
        col = Colisor().mais(X, fs)
        u = B.unit(np.cross(d, [0, 0, 1.0]))
        w = np.cross(d, u)

        def volta(x, y, rr, extra=0.0):
            """Pontos em volta do braço: x mm acima do punho, ângulo y."""
            o = pun + d * x / 1000
            e = u * math.cos(y) + w * math.sin(y)
            h, _ = col.raio(o + e * .075, -e, .075)
            r = .030 if h is None else (h - o) @ e
            return o, e, r * 1000 + rr + extra
        voltas, D = (9, 13.0)
        ini = 6.0
        a = np.linspace(0, voltas * 2 * math.pi, voltas * 40)
        q, raio = [], []
        for y in a:
            x = ini + (D * .97) * y / (2 * math.pi) + 2.2 * math.sin(y * 1.0 + 1) * math.sin(y / 7)
            o, e, R = volta(x, y, D / 2 - .5)
            q.append((o, e))
            raio.append(R)
        raio = np.array(raio)
        raio = np.maximum(ndi.gaussian_filter1d(raio, 5), raio)
        raio = ndi.gaussian_filter1d(raio, 3) + 1.5 * np.sin(a / 5.3)
        obs.append(corda("voltas_" + ld, np.array([o + e * R / 1000 for (o, e), R in zip(q, raio)]), D))
        # uma volta atravessada por cima, e a ponta solta
        a = np.linspace(0, 1.7 * 2 * math.pi, 120)
        q = []
        for y in a:
            o, e, R = volta(ini + 14 + 78 * (.5 - .5 * math.cos(y / 1.7)), y + 2.2, D + D * .42)
            q.append((o, e, R))
        R = ndi.gaussian_filter1d([x[2] for x in q], 6)
        obs.append(corda("atravessa_" + ld, np.array([o + e * k / 1000 for (o, e, _), k in zip(q, R)]), D * .8))
        # punho de couro virado, nas duas bocas
        for x0, larg in ((ini + voltas * D + 9, 15),):
            y = np.linspace(0, 2 * math.pi, 90)
            pts = [volta(x0, k, 0) for k in y]
            R = ndi.gaussian_filter1d([k[2] for k in pts], 3, mode="wrap")
            pf = [(-larg, 1), (-larg, 6), (-larg * .6, 8.5), (0, 7.5), (larg * .7, 9.5), (larg, 7.5), (larg, 1)]
            V_ = np.array([[o + (e * (k + h + .8 * math.sin(3 * yy)) + d * b_) / 1000 for b_, h in pf] for (o, e, _), k, yy in zip(pts, R, y)])
            m, kk = V_.shape[:2]
            be = np.tile([0, 2, 8, 15, 8, 2, 0], (m, 1)).astype(float)
            obs.append(malha("boca_luva", V_, F._grade(m, kk), "couro", dict(beira=be, corte=be * 0), 50))
        # meia-luva
        peso = c["mao"][ld + "Hand"]
        dm = B.unit(c["ossos"][P_ + ld + "HandMiddle1"][:3, 3] - pun)
        comp = np.linalg.norm(c["ossos"][P_ + ld + "HandMiddle1"][:3, 3] - pun) * 1000
        aolongo = ((X - pun) @ dm) * 1000
        perto_ = np.linalg.norm(X - pun, axis=1) < .13
        fm = [f for f in fs if f not in fo["espectral"] and perto_[list(f)].all() and (peso[list(f)].max() > .2) and aolongo[list(f)].max() > -16]
        idx = sorted({i for f in fm for i in f})
        no = {i: k for k, i in enumerate(idx)}
        V_, F_ = X[idx], np.array([[no[f[0]], no[f[i]], no[f[i + 1]]] for f in fm for i in range(1, len(f) - 1)])
        _, i, k = np.unique((V_ * 2e5).round().astype(int), axis=0, return_index=True, return_inverse=True)
        F_ = k.ravel()[F_]
        F_ = F_[(F_[:, 0] != F_[:, 1]) & (F_[:, 1] != F_[:, 2]) & (F_[:, 2] != F_[:, 0])]
        V_ = V_[i]
        N = np.zeros_like(V_)
        cr = np.cross(V_[F_[:, 1]] - V_[F_[:, 0]], V_[F_[:, 2]] - V_[F_[:, 0]])
        for k in range(3):
            np.add.at(N, F_[:, k], cr)
        pn = B.sem_migalhas(B.Pano(V_, B.unit(N), peso[idx][i][:, None], F_, ["x"]), 60)
        pn = B.refinar(pn, lambda q: np.full(len(q), .0035), 4)
        al_ = ((pn.V - pun) @ dm) * 1000
        fim = pn.misturar((.55 - pn.W[:, 0]) * 40, 5)                              # onde a mão acaba e o dedo começa
        pn = B.sem_migalhas(B.cortar(pn, np.maximum(np.maximum(-10 - al_, al_ - comp - 2), (fim + 9) * sd(4, 34, al_) - 9)), 60)
        bo = B.adensar(pn.V, pn.borda())
        be = B.distancia(bo, pn.V)
        Vv, Ff, W, orig, _ = B.fechar(pn, 6.2 + .8 * ruido(pn.V, .014, 81), [(5.4, 0), (0, 0)], alisa=3, minimo=5.0)
        obs.append(malha("luva_" + ld, Vv, Ff, "couro", dict(beira=be[orig] * 1.6, corre=be[orig], atrav=be[orig], corte=np.zeros(len(Vv)), gasto=.5 * np.ones(len(Vv))), 60))
        # ferro nos nós dos dedos
        cl = Colisor().objeto(obs[-1])
        fer = []
        for dedo in ("Index", "Middle", "Ring", "Pinky"):
            b = c["ossos"].get(P_ + ld + "Hand" + dedo + "1")
            if b is None:
                continue
            j = b[:3, 3]
            palma = c["ossos"].get(P_ + ld + "Hand" + dedo + "2")[:3, 3]
            t = B.unit(palma - j)
            fora = B.unit(B.unit(j - pun) - t * .9)                              # dobra do nó: para fora do punho fechado
            h, _ = cl.raio(j + fora * .05, -fora, .06)
            h = j + fora * .012 if h is None else h
            fer += cravo(h - fora * .001, fora, 21, 7.5, .3)
        obs.append(lingote("nos_ferro_" + ld, fer, "metal"))
    return obs


def _poli(P, Q):
    """Distância (mm, + dentro) de pontos (…,2) ao polígono Q."""
    d, dentro = np.full(P.shape[:-1], 1e9), np.zeros(P.shape[:-1], bool)
    for a, b in zip(Q, np.roll(Q, -1, 0)):
        e = b - a
        k = np.clip(((P - a) @ e) / (e @ e), 0, 1)
        d = np.minimum(d, np.linalg.norm(P - a - k[..., None] * e, axis=-1))
        x = (a[1] > P[..., 1]) != (b[1] > P[..., 1])
        dentro ^= x & (P[..., 0] < (b[0] - a[0]) * (P[..., 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return np.where(dentro, d, -d)


CAIXAO = dict(alto=400.0, topo=50.0, ombro=86.0, onde=112.0, pe=50.0)


def joelheiras(c):
    """Duas tampas de caixão em couro cozido, presas ao cinto por corda: do meio da coxa até abaixo do joelho."""
    X, fo, br = c["X"], c["folhas"], c["braco"]
    col = Colisor()
    for k in ("osso__tunica", "osso__escapulario"):
        col.mais(X, [f for f in fo[k] if br[list(f)].max() < .35])
    q = CAIXAO
    obs, cab = [], []
    escreve = lambda s, v: NB.escrita(s.ravel(), (v + 19).ravel(), 640.0, 12, 38, 6.0).reshape(s.shape)      # noqa: E731
    Q = np.array([(-q["topo"], 0), (q["topo"], 0), (q["ombro"], q["onde"]), (q["pe"], q["alto"]), (-q["pe"], q["alto"]), (-q["ombro"], q["onde"])], float)
    meia = lambda s: np.interp(s, [0, q["onde"], q["alto"]], [q["topo"], q["ombro"], q["pe"]])     # noqa: E731
    for lado in (-1, 1):
        a = math.radians(41 * lado)
        r = np.array([math.sin(a), -math.cos(a), 0])
        pts = []
        for z in (.735, .665, .60, .53, .46, .39, .335):
            h, _ = col.raio(np.array([0, -.01, z]) + r * .7, -r, .7)
            pts.append(h)
        pts = np.array(pts)
        ab = np.polyfit(pts[:, 2], pts @ r, 1)                                 # a tampa é direita: segue a inclinação da saia
        pts = np.array([[*(r[:2] * (np.polyval(ab, z))), z] for z in np.linspace(.735, .335, 7)])
        t = B.unit(pts[-1] - pts[0])
        n = B.unit(r - t * (r @ t))
        ct = lambda s, v, L_: _poli(np.stack([v, s], -1), Q)                     # noqa: E731
        pf = lambda b, s, v, L_: 2.0 * sd(11, 9.4, b) - .8 * np.exp(-((b - 11.4) / 1.1) ** 2) + 13 * sd(16, 34, b)   # noqa: E731
        o, g = fita("tampa", col, pts, [n] * 7, lambda s, L_: (-meia(s * q["alto"] / L_), meia(s * q["alto"] / L_)), 8, "tampa", rijo=40, folga=2, perfil=pf, contorno=ct, solta=-1,
                    atrib=dict(gasto=lambda b, s, v, L_: np.exp(-((s - 205) / 75) ** 2) * sd(24, 40, b), lama=lambda b, s, v, L_: sd(250, 400, s),
                               letra=lambda b, s, v, L_: sd(.5, -.5, escreve(s, v)) * sd(35, 39, b) * sd(352, 348, s), queima=lambda b, s, v, L_: .8 * sd(8, 1, escreve(s, v)) * sd(33, 39, b) * sd(358, 348, s)))
        obs.append(o)
        for s, v in ((12, -38), (12, 38), (112, -74), (112, 74), (388, -39), (388, 39), (250, -58), (250, 58)):
            P, tt, nn, _ = sobre(g, s, v)
            cab.append(cabeca(P + nn * .0005, nn, tt, 7.5, 6))
        # cordas até ao cinto
        for v in (-30, 30):
            P, tt, nn, la = sobre(g, 26, v)
            cima = []
            for f, z in ((.33, .80), (.66, .87), (1, .935)):
                aa = a + (v / 330) * (1 - .1 * f) * -np.sign(la @ np.array([math.cos(a), math.sin(a), 0])) * -1
                rr = np.array([math.sin(aa), -math.cos(aa), 0])
                h, _ = col.raio(np.array([0, -.01, z]) + rr * .7, -rr, .7)
                cima.append(h + rr * (.007 if f < 1 else .016))
            obs.append(corda("tirante", np.array([P - nn * .003, P + nn * .005 - tt * .008, P + nn * .002 - tt * .03, *cima]), 9.5))
    obs.append(lingote("cabecas_j", cab, "metal"))
    return obs


def tamancos(c):
    """Sola de pau alta com aro de ferro, bico de ferro virado para cima, peito do pé em couro pregado à sola."""
    dg = bpy.context.evaluated_depsgraph_get()
    e = c["malhas"]["pes"].evaluated_get(dg)
    X = np.array([tuple(e.matrix_world @ v.co) for v in e.data.vertices])
    obs = []
    for ld in ("Left", "Right"):
        x0, outro = (c["ossos"][P_ + k + "Foot"][:3, 3] for k in (ld, "Right" if ld == "Left" else "Left"))
        pe = X[np.linalg.norm(X[:, :2] - x0[:2], axis=1) < np.minimum(.24, np.linalg.norm(X[:, :2] - outro[:2], axis=1))]
        f = B.unit((c["ossos"][P_ + ld + "ToeBase"][:3, 3] - x0) * [1, 1, 0])
        l_ = np.cross([0, 0, 1.0], f)
        cen = pe.mean(0) * [1, 1, 0]
        q = np.stack([(pe - cen) @ f, (pe - cen) @ l_, pe[:, 2]], 1) * 1000
        a0, a1 = q[:, 0].min(), q[:, 0].max()
        nb = 150
        ys = np.linspace(a0 - 12, a1 + 52, nb)
        med = []
        for y in ys:
            s = q[np.abs(q[:, 0] - np.clip(y, a0 + 14, a1 - 26)) < 14]
            med.append((s[:, 1].max(), s[:, 1].min(), s[:, 2].max()))
        esq, dir_, alto = (ndi.gaussian_filter1d(k, 8) for k in np.array(med, float).T)
        t = (ys - ys[0]) / (ys[-1] - ys[0])
        fecha = np.sqrt(np.clip(1 - (1 - np.clip(t / .12, 0, 1)) ** 2, 0, 1)) * CubicSpline([0, .30, .55, .68, .80, .91, 1], [1, .90, 1, .90, .62, .29, .02])(t)
        me, half = (esq + dir_) / 2, np.maximum(((esq - dir_) / 2 + 11) * fecha, 1.2)
        sobe = 44 * np.clip((t - .66) / .34, 0, 1) ** 1.9                          # o bico levanta; mais que isto fura a barra da saia
        baixo = sobe * .92 + 15 * sd(.27, .31, t) * sd(.53, .46, t)                # e entre o salto e a planta há um vão
        topo_s = np.interp(t, [0, .66, 1], [38, 36, 14]) + sobe
        P = lambda y, x, z: cen + (f * np.asarray(y)[..., None] + l_ * np.asarray(x)[..., None]) / 1000 + np.array([0, 0, 1.0]) * np.asarray(z)[..., None] / 1000   # noqa: E731

        def volta(perfil, nome, mat, mais=0.0):
            r = np.stack([P(ys, me + (half + mais) * a, baixo * (1 - b) + topo_s * b) for a, b in perfil], 1)
            k = len(perfil)
            fio = np.stack([np.stack([ys * .00010, (me + half * a) * .0009, np.full(nb, b * .034)], -1) for a, b in perfil], 1)
            return malha(nome, r, list(F._grade(nb, k, fecha=True)) + [np.arange(k)[::-1], np.arange(k) + (nb - 1) * k], mat, dict(fio=fio, alto=np.tile([b for _, b in perfil], nb)), 40)
        obs.append(volta([(-.90, 0), (-.98, .08), (-1, .30), (-1, .86), (-.95, 1), (0, 1), (.95, 1), (1, .86), (1, .30), (.98, .08), (.90, 0), (0, 0)], "sola", "madeira"))
        obs.append(volta([(-1, .05), (-1, .26), (-.9, .27), (.9, .27), (1, .26), (1, .05), (.9, .04), (-.9, .04)], "aro", "metal", 2.2))
        # peito do pé: abóbada de couro, da ponta até ao meio; por cima da ponta, o bico de ferro
        i0, i1 = int(nb * .40), int(nb * .735)
        cresce = lambda i, m: (np.maximum(alto[i] + 12 - topo_s[i], 8) * np.interp(t[i], [.40, .60, .78, .90, 1], [1.05, 1, .62, .30, .05]) + m)   # noqa: E731

        def abobada(ii, an, mais, corte=0.0):
            r = []
            for i in ii:
                x = me[i] + (half[i] * .97 + mais) * np.sign(np.cos(an)) * np.abs(np.cos(an)) ** .85
                z = np.where(np.sin(an) >= 0, topo_s[i] - 1 + cresce(i, 4 + mais) * np.abs(np.sin(an)) ** .85, topo_s[i] + np.sin(an) * 40)
                r.append(P(ys[i] - corte * (1 - (i - ii[0]) / len(ii)) * np.exp(-((an - math.pi / 2) / .42) ** 2), x, np.maximum(z, baixo[i] + 3)))
            return np.array(r)
        an = np.linspace(0, math.pi, 61)
        V_ = abobada(range(i0, nb), an, 0, -14)
        be = np.stack([np.minimum(ys[i] - ys[i0], np.minimum(an, math.pi - an) * 42) for i in range(i0, nb)])
        obs.append(malha("peito_pe", V_, F._grade(len(V_), 61)[:, ::-1], "couro",
                         dict(beira=be, corre=be * 0, atrav=be, corte=be * 0, gasto=sd(20, 40, be), lama=sd(26, 0, be)), 60))
        md = obs[-1].modifiers.new("e", "SOLIDIFY")
        md.thickness, md.offset = .005, 0
        cu = Colisor().objeto(obs[-1])
        an = np.linspace(-.45, math.pi + .45, 61)
        V_ = abobada(range(i1, nb), an, 2.8, 26)
        V_ = np.vstack([V_, (V_[-1].mean(0) + f * .012 + np.array([0, 0, .010]))[None, None].repeat(61, 1)])
        obs.append(malha("bico", V_, F._grade(len(V_), 61)[:, ::-1], "metal", None, 60))
        md = obs[-1].modifiers.new("e", "SOLIDIFY")
        md.thickness, md.offset = .003, 1
        pr = []
        for i in np.linspace(i0 + 5, i1 - 5, 7).astype(int):
            for s_ in (-1, 1):
                n = B.unit(l_ * s_ + np.array([0, 0, .25]))
                p = P(ys[i], me[i] + s_ * half[i], topo_s[i] + 6)
                h, _ = cu.raio(p + n * .05, -n, .1)
                pr.append(cabeca((p if h is None else h) + n * .002, n, f, 5.5, 5))
        obs.append(lingote("pregos_t", pr, "metal"))
    return obs


PECAS = dict(cabeca=capuz, peito=arreio, bracos=luvas, pernas=joelheiras, pes=tamancos)


# ==========================================================================
# Materiais: uma malha só, seis pinturas
# ==========================================================================
class Nos:
    def __init__(s, nome):
        s.m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
        s.m.use_nodes = True
        s.nt = s.m.node_tree
        for n in list(s.nt.nodes):
            if n.type not in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL"):
                s.nt.nodes.remove(n)
        s.b = next(n for n in s.nt.nodes if n.type == "BSDF_PRINCIPLED")

    def no(s, tipo, entradas=None, sai=0, **p):
        x = s.nt.nodes.new(tipo)
        for k, v in p.items():
            setattr(x, k, v)
        for k, v in (entradas or {}).items():
            s.liga(v, x.inputs[k])
        return x.outputs[sai]

    def liga(s, v, e):
        if isinstance(v, bpy.types.NodeSocket):
            s.nt.links.new(v, e)
        else:
            e.default_value = v

    def at(s, nome, vetor=False):
        return s.no("ShaderNodeAttribute", sai=1 if vetor else 2, attribute_name=nome)

    def conta(s, op, a, b=0.0, c=0.0):
        return s.no("ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op)

    def faixa(s, v, a, b, c=0.0, d=1.0):
        return s.no("ShaderNodeMapRange", {"Value": v, "From Min": a, "From Max": b, "To Min": c, "To Max": d}, interpolation_type="SMOOTHSTEP")

    def mix(s, f, a, b, modo="MIX"):
        return s.no("ShaderNodeMixRGB", {"Fac": f, "Color1": a, "Color2": b}, blend_type=modo)

    def ruido(s, esc, det=4, onde=None, **k):
        return s.no("ShaderNodeTexNoise", {"Vector": onde if onde is not None else s.obj(), "Scale": esc, "Detail": det, **k})

    def obj(s):
        return s.no("ShaderNodeNewGeometry", sai=0)

    def relevo(s, h, dist, forca=1.0, normal=None):
        e = {"Height": h, "Strength": forca, "Distance": dist}
        if normal is not None:
            e["Normal"] = normal
        return s.no("ShaderNodeBump", e)

    def foto(s, cam, metros, dados=True):
        im = bpy.data.images.load(str(cam), check_existing=True)
        if dados:
            im.colorspace_settings.name = "Non-Color"
        mp = s.no("ShaderNodeMapping", {"Vector": s.obj(), "Scale": (1 / metros,) * 3})
        return s.no("ShaderNodeTexImage", {"Vector": mp}, image=im, projection="BOX", projection_blend=.3)


rgb = F._rgba


def _couro_foto():
    r = T.baixar("polyhaven", "fabric_leather_02")
    return None if r is None else r[0]["cor"]


def mat_couro(nome, tampa=False):
    """Couro cru: grão de fotografia, rugas onde dobra, raspões, manchas, beira de lama. `tampa`: aro de ferro e escrita acesa."""
    s = Nos(nome)
    foto = _couro_foto()
    grao = s.foto(foto, .16) if foto else s.ruido(600)
    grao = s.faixa(s.no("ShaderNodeRGBToBW", {0: grao}), .02, .30)
    m1, m2, m3 = s.ruido(9, 5), s.ruido(42, 6), s.ruido(230, 5)
    tor = s.no("ShaderNodeVectorMath", {0: s.obj(), 1: s.no("ShaderNodeVectorMath", {0: s.ruido(18, 3), "Scale": .05}, operation="SCALE")}, operation="ADD")
    ris = s.conta("ABSOLUTE", s.conta("SUBTRACT", s.ruido(34, 5, s.no("ShaderNodeMapping", {"Vector": tor, "Scale": (1, 1, .32)}), Roughness=.62), .5))
    vinco = s.conta("MULTIPLY", s.faixa(ris, .060, .0), s.faixa(m1, .42, .62))          # rugas onde o couro dobra, não por igual
    raspa = s.faixa(s.ruido(130, 3, s.no("ShaderNodeMapping", {"Vector": tor, "Scale": (.25, .25, 1.6)})), .62, .72)
    base = s.mix(s.faixa(m1, .30, .70), rgb(COURO, .55), rgb(COURO, 1.22))
    base = s.mix(s.conta("MULTIPLY", s.faixa(m2, .42, .66), .55), base, rgb(COURO, 1.5))
    base = s.mix(s.conta("MULTIPLY", vinco, .34), base, rgb(COURO, .35))
    base = s.mix(s.conta("MULTIPLY", raspa, .45), base, rgb(COURO_GASTO, 1.1))
    base = s.mix(.75, base, s.mix(grao, (.50, .50, .50, 1), (1.25, 1.25, 1.25, 1)), "MULTIPLY")
    base = s.mix(s.conta("MULTIPLY", s.conta("MULTIPLY", s.at("gasto"), s.faixa(m2, .30, .62)), .75), base, rgb(COURO_GASTO))
    tm = s.at("tom")                                                         # o capuz é feito de retalhos, mais escuros que as tiras
    escuro = s.mix(1.0, base, s.no("ShaderNodeCombineColor", {k: s.conta("MULTIPLY", tm, .46) for k in (0, 1, 2)}), "MULTIPLY")
    base = s.mix(s.conta("GREATER_THAN", tm, .01), base, escuro)
    base = s.mix(s.conta("MULTIPLY", s.at("costura"), .85), base, rgb(COURO, .10))
    b = s.at("beira")
    rug = s.faixa(s.conta("ADD", m2, s.conta("MULTIPLY", grao, .25)), .35, .85, .98, .74)
    alt = s.conta("ADD", s.conta("MULTIPLY", grao, .9), s.conta("ADD", s.conta("MULTIPLY", vinco, -.9), s.conta("MULTIPLY", m3, .5)))
    ond = s.conta("ADD", s.conta("SUBTRACT", b, 11.0) if tampa else b, s.conta("MULTIPLY", s.conta("SUBTRACT", m2, .5), 26.0))
    k = s.conta("MAXIMUM", s.faixa(ond, 13, 5), s.conta("MULTIPLY", s.at("lama"), s.faixa(m2, .42, .52)))
    base = s.mix(s.conta("MULTIPLY", k, .92), base, s.mix(s.faixa(m3, .35, .62), rgb(LAMA), rgb(LAMA_SECA)))
    rug = s.no("ShaderNodeMix", {0: k, 2: rug, 3: s.faixa(m2, .4, .6, .55, .95)}, data_type="FLOAT")
    alt = s.conta("ADD", alt, s.conta("MULTIPLY", k, s.conta("MULTIPLY", m3, 1.6)))
    base = s.mix(s.conta("MULTIPLY", s.at("corte"), .55), base, rgb(COURO, .45))
    if tampa:
        k = s.faixa(b, 10.6, 9.8)
        fe = s.mix(s.faixa(m2, .35, .65), rgb(FERRO, .55), rgb(FERRO, 1.1))
        fe = s.mix(s.conta("MULTIPLY", s.faixa(s.ruido(38, 6), .50, .62), .6), fe, rgb(FERRUGEM))
        base = s.mix(k, base, fe)
        rug = s.no("ShaderNodeMix", {0: k, 2: rug, 3: s.faixa(m2, .3, .7, .60, .40)}, data_type="FLOAT")
        s.liga(s.conta("MULTIPLY", k, .8), s.b.inputs["Metallic"])
        v = s.at("letra")
        base = s.mix(s.at("queima"), base, rgb("#0B0806"))                       # couro queimado em volta da escrita
        base = s.mix(v, base, rgb(LUZ))
        s.b.inputs["Emission Color"].default_value = rgb(LUZ)
        s.liga(s.conta("MULTIPLY", v, FORCA), s.b.inputs["Emission Strength"])
    s.liga(base, s.b.inputs["Base Color"])
    s.liga(rug, s.b.inputs["Roughness"])
    s.b.inputs["Specular IOR Level"].default_value = .28
    s.liga(s.relevo(alt, .0011, .9), s.b.inputs["Normal"])


def mat_simples(nome, hexa, claro, escala, rug, dist):
    """Couro grosso sem desenho: a beira enrolada do capuz e o tento dos gomos."""
    s = Nos(nome)
    m2, m3 = s.ruido(escala, 6), s.ruido(300, 5)
    s.liga(s.mix(s.faixa(m2, .35, .62), rgb(hexa, .55), rgb(claro, 1.1)), s.b.inputs["Base Color"])
    s.liga(s.faixa(m3, .3, .7, rug, .95), s.b.inputs["Roughness"])
    s.b.inputs["Specular IOR Level"].default_value = .3
    s.liga(s.relevo(s.conta("ADD", m2, s.conta("MULTIPLY", m3, .5)), dist), s.b.inputs["Normal"])


def mat_corda(nome, acesa=False):
    s = Nos(nome)
    v = s.at("vale")
    f = s.ruido(9000, 3, s.at("fio", True), Roughness=.7)
    m = s.ruido(26, 5)
    c = s.mix(s.faixa(f, .32, .68), rgb(CORDA, .50), rgb(CORDA, 1.22))
    c = s.mix(s.conta("MULTIPLY", s.faixa(m, .35, .65), .45), c, rgb(CORDA, .52))
    c = s.mix(s.faixa(v, .25, .95), c, rgb(CORDA_FUNDO))
    s.liga(c, s.b.inputs["Base Color"])
    s.b.inputs["Roughness"].default_value = .92
    s.b.inputs["Specular IOR Level"].default_value = .25
    s.liga(s.relevo(f, .0009, .8), s.b.inputs["Normal"])
    if acesa:
        s.b.inputs["Emission Color"].default_value = rgb(LUZ)
        s.liga(s.conta("MULTIPLY", s.faixa(v, .30, .80), FORCA), s.b.inputs["Emission Strength"])


def mat_metal():
    """Ferro de forja: manchado, com ferrugem, gasto claro na quina, escuro na cova."""
    s = Nos("metal")
    r1, r2 = s.ruido(70, 6), s.ruido(420, 3)
    base = s.mix(s.faixa(r1, .35, .65), rgb(FERRO, .65), rgb(FERRO, 1.1))
    base = s.mix(s.conta("MULTIPLY", s.faixa(s.ruido(38, 6), .50, .62), .45), base, rgb(FERRUGEM))
    p = s.no("ShaderNodeNewGeometry", sai=7)
    base = s.mix(s.faixa(p, .51, .58), base, rgb(FERRO_QUINA))
    base = s.mix(s.faixa(p, .485, .42), base, rgb(FERRO, .2))
    s.liga(base, s.b.inputs["Base Color"])
    s.liga(s.faixa(r1, .3, .7, .40, .62), s.b.inputs["Roughness"])
    s.b.inputs["Metallic"].default_value = .8                                   # sem isto, o prego contra o fundo escuro some
    s.liga(s.relevo(s.conta("ADD", r1, r2), .0009, .4), s.b.inputs["Normal"])


def mat_madeira():
    s = Nos("madeira")
    f = s.ruido(900, 7, s.at("fio", True), Roughness=.65)
    m = s.ruido(30, 5)
    base = s.mix(s.faixa(f, .33, .66), rgb(SOLA, .45), rgb(SOLA, 1.35))
    base = s.mix(s.conta("MULTIPLY", s.faixa(m, .45, .7), .5), base, rgb(SOLA, .4))
    k = s.faixa(s.conta("ADD", s.at("alto"), s.conta("SUBTRACT", m, .5)), .62, .38)
    base = s.mix(s.conta("MULTIPLY", k, .85), base, rgb("#3A2F25"))
    s.liga(base, s.b.inputs["Base Color"])
    s.b.inputs["Roughness"].default_value = .78
    s.b.inputs["Specular IOR Level"].default_value = .3
    s.liga(s.relevo(f, .0016), s.b.inputs["Normal"])


def mat_saco():
    s = Nos("saco")
    r = T.baixar("polyhaven", "hessian_230")
    t = s.no("ShaderNodeRGBToBW", {0: s.foto(r[0]["cor"], .10)}) if r else s.ruido(500)
    s.liga(s.mix(s.faixa(t, .05, .45), rgb(SACO, .35), rgb(SACO, 1.3)), s.b.inputs["Base Color"])
    s.b.inputs["Roughness"].default_value = .95
    s.liga(s.relevo(t, .0015), s.b.inputs["Normal"])


def pintar():
    mat_couro("couro")
    mat_couro("tampa", True)
    mat_simples("beira", "#231A12", "#4A3828", 60, .62, .0022)
    mat_simples("ponto", "#5E4830", "#5E4830", 300, .80, .0008)
    mat_corda("corda")
    mat_corda("corda_luz", True)
    mat_metal()
    mat_madeira()
    mat_saco()


# ==========================================================================
# Fotografias
# ==========================================================================
CEU = ((0, (.05, .05, .055)), (1, (.30, .33, .39)), (.50, (.06, .065, .08)), (.62, (.34, .36, .40)), (.78, (.10, .11, .13)))


def montar_cena(a, pecas=PECAS):
    F.cena(a)
    c = vestir()
    c["pecas"] = {k: PECAS[k](c) for k in pecas}
    for k, v in c["pecas"].items():
        print("[cova]", k, sum(len(o.data.polygons) for o in v), "faces", flush=True)
    F._ceu(CEU)
    pintar()
    return c


def luzes(az, alvo=(0, 0, 1.1), forca=1.0):
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    R = Matrix.Rotation(math.radians(az), 3, "Z")
    p = Vector(alvo)
    F._luz("chave", p + R @ Vector((-3.0, -3.0, 2.9)), p, 330 * forca, (1.1, 1.1), (1, .94, .85))
    F._luz("frio", p + R @ Vector((3.2, 2.6, 2.0)), p, 330 * forca, (1.0, 2.4), (.66, .80, 1))
    F._luz("frio2", p + R @ Vector((-2.8, 2.8, 1.6)), p, 130 * forca, (.8, 2.2), (.72, .84, 1))
    F._luz("frente", p + R @ Vector((1.6, -4.2, .8)), p, 60 * forca, (2.2, 2.2), (.90, .95, 1))
    return R


def ver_corpo(a):
    for v, az in (("frente", 0), ("lado", -38), ("costas", 180)):
        if a.vista and v != a.vista:
            continue
        R = luzes(az)
        F._camera(R @ Vector((0, -6, 1.75)), (0, 0, 1.05), escala=2.32)
        F._render(a, f"corpo_{v}", 1000, 1500, a.escala)


def ver_jogo(a):
    m, b, no, nt = F._mat("chao")
    b.inputs["Base Color"].default_value = (.030, .031, .035, 1)
    b.inputs["Roughness"].default_value = .95
    b.inputs["Specular IOR Level"].default_value = .1
    ch = F._objeto("chao", np.array([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], float), [(0, 1, 2, 3)], m)
    s = bpy.context.scene
    for v, az in (("frente", 0), ("costas", 180)):
        if a.vista and v != a.vista:
            continue
        R = luzes(az, forca=.85)
        peito, el = Vector((0, 0, .9)), math.radians(42)
        d = R @ Vector((0, -math.cos(el), math.sin(el)))
        cam = F._camera(peito + d * 14, peito, fov=2 * math.atan(2.2 / 2 / 14))
        cam.data.shift_y = .08
        F._render(a, f"jogo_{v}", 980, 1120, a.escala)
        px = 236                                                             # 32 graus de campo para 720 pontos de alto, sem ampliar
        cam.data.angle_y = 2 * math.atan(math.tan(math.radians(16)) * px / 720)
        F._render(a, f"real_{v}", 206, px)
        bpy.data.objects.remove(cam)
    bpy.data.objects.remove(ch)
    s.camera = None


PERTO = {                                                                    # alvo, de onde (azimute, altura), largura em m, tamanho
    "cabeca": ((0, -.075, 1.625), -26, 8, .47, (560, 560)),
    "cabeca_c": ((0, -.03, 1.645), 150, 26, .47, (560, 560)),
    "peito": ((0, -.10, 1.325), -10, 12, .74, (980, 580)),
    "peito_c": ((0, .06, 1.275), 168, 12, .74, (980, 580)),
    "bracos": ((-.385, -.18, 1.15), -122, 20, .40, (640, 540)),
    "pernas": ((-.01, -.25, .545), -8, 14, .66, (640, 540)),
    "pes": ((-.015, -.115, .06), -52, 26, .60, (640, 540)),
}


def ver_perto(a, c):
    for k, (alvo, az, el, larg, (x, y)) in PERTO.items():
        if a.vista and k != a.vista:
            continue
        so_pe = k == "pes"
        for q, v in c["pecas"].items():
            for o in v:
                o.hide_render = so_pe and q != "pes"
        for q in ("corpo", "coluna", "arma"):
            c["malhas"][q].hide_render = so_pe or (q == "arma" and k[:6] == "cabeca")
        luzes(az, alvo)
        e = math.radians(el)
        d = Matrix.Rotation(math.radians(az), 3, "Z") @ Vector((0, -math.cos(e), math.sin(e)))
        F._camera(Vector(alvo) + d * 4, alvo, escala=larg * max(1, y / x) if x >= y else larg * y / x)
        F._render(a, f"perto_{k}", x, y, a.escala)
    for v in c["pecas"].values():
        for o in v:
            o.hide_render = False
    for q in ("corpo", "coluna", "arma"):
        c["malhas"][q].hide_render = False


# ==========================================================================
# Prancha
# ==========================================================================
TEXTO = {
    "cabeca": ("Capuz pregado", "Capuz de couro remendado, fechado com corda e pregos de caixão. A boca vai coberta e costurada."),
    "peito": ("Arreio", "Tiras de couro cruzadas no peito e nas costas, com argola, corda no ombro, ombreira de pregos e ganchos de arrastar os mortos."),
    "pernas": ("Joelheiras", "Duas tampas de caixão com escrita acesa."),
    "bracos": ("Luvas de corda", "Corda no braço, couro na mão, pregos nos dedos."),
    "pes": ("Tamancos", "Sola de madeira com bico de ferro."),
}


def _bloco(d, x, y, larg, chave, tam=52):
    """Nome e uma linha curta, quebrada à largura; devolve onde acaba."""
    nome, frase = TEXTO[chave]
    d.text((x, y), nome, F.CLARO, F._letra(80))
    y += 98
    le, linha = F._letra(tam, False), ""
    for p in frase.split() + [None]:
        if p is None or d.textlength(f"{linha} {p}".strip(), le) > larg:
            d.text((x, y), linha, (204, 205, 208), le)
            y, linha = y + round(tam * 1.24), p or ""
        else:
            linha = f"{linha} {p}".strip()
    return y


def _corta(im, caixa, tam):
    """Recorta e reduz a imagem com o halo do que acende."""
    from PIL import Image
    h = im.info.get("halo")
    im = im.crop(caixa).resize(tam, Image.LANCZOS)
    if h is not None:
        h = Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)).crop(caixa).resize(tam)
        im.info["halo"] = np.asarray(h).astype(np.float32) / 255
    return im


def _quadro(t, d, a, nome, larg, alt, x, y):
    F._cola(t, F._abre(a, nome, larg, alt, brilho=.5), x, y)
    d.rounded_rectangle((x, y, x + larg, y + alt), 14, outline=F.LINHA, width=3)


def prancha_conjunto(a):
    from PIL import Image, ImageDraw
    t = F._fundo(2000, 4700)
    d = ImageDraw.Draw(t)
    d.text((1000, 26), "Linha Da Cova", F.CLARO, F._letra(120), anchor="ma")
    for i, (v, leg, x0) in enumerate((("frente", "de frente", 80), ("lado", "de lado", 160), ("costas", "de costas", 235))):
        im = F._abre(a, f"corpo_{v}", 1000, 1500, brilho=.6)
        F._cola(t, _corta(im, (x0, 15, x0 + 690, 1455), (645, 1346)), 11 + i * 666, 160)
        d.text((i * 666 + 334, 1506), leg, F.CLARO, F._letra(62), anchor="ma")
    y = 1592
    d.line((40, y, 1960, y), F.LINHA, 3)
    y += 30
    for i, (v, x0) in enumerate((("frente", 85), ("costas", 165))):
        im = F._abre(a, f"jogo_{v}", 980, 1120).convert("RGB").crop((x0, 45, x0 + 742, 1095))
        t.paste(im.resize((516, 730), Image.LANCZOS), (20 + i * 526, y))
        F._cola(t, F._abre(a, f"real_{v}", 206, 236), 1216 + i * 250, y + 486)
    d.multiline_text((1200, y + 30), "Como se vê\nno jogo", F.CLARO, F._letra(92), spacing=16)
    d.multiline_text((1200, y + 330), "No tamanho real\nda tela do jogo", (204, 205, 208), F._letra(60, False), spacing=14)
    y += 758
    d.line((40, y, 1960, y), F.LINHA, 3)
    y += 30
    _quadro(t, d, a, "perto_cabeca", 540, 540, 20, y)
    _quadro(t, d, a, "perto_cabeca_c", 540, 540, 580, y)
    _bloco(d, 1160, y + 60, 810, "cabeca", 58)
    y += 558
    _quadro(t, d, a, "perto_peito", 970, 574, 20, y)
    _quadro(t, d, a, "perto_peito_c", 970, 574, 1010, y)
    y = _bloco(d, 40, y + 580, 1920, "peito", 56) + 24
    fim = 0
    for i, k in enumerate(("pernas", "bracos", "pes")):
        _quadro(t, d, a, f"perto_{k}", 640, 540, 20 + i * 660, y)
        fim = max(fim, _bloco(d, 32 + i * 660, y + 548, 625, k))
    y = fim + 30
    print("[cova] altura", y, flush=True)
    t.crop((0, 0, 2000, y)).save(AQUI / "cova_1_conjunto.png", optimize=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--trab", type=pathlib.Path, required=True)
    ap.add_argument("--so", default="", help="só uma parte: corpo, jogo, perto ou montar")
    ap.add_argument("--vista", default="")
    ap.add_argument("--amostras", type=int, default=48)
    ap.add_argument("--escala", type=float, default=1.0)
    a_ = ap.parse_args()
    a_.trab = a_.trab.resolve()
    a_.trab.mkdir(parents=True, exist_ok=True)
    if a_.so != "montar":
        c_ = montar_cena(a_)
        if a_.so in ("", "corpo"):
            ver_corpo(a_)
        if a_.so in ("", "jogo"):
            ver_jogo(a_)
        if a_.so in ("", "perto"):
            ver_perto(a_, c_)
    if a_.so in ("", "montar"):
        prancha_conjunto(a_)
