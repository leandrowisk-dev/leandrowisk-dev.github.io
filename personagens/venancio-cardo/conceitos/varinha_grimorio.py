"""Pranchas de conceito da Varinha e do Grimório: as duas formas de cada um (A, B), e os seis níveis da Varinha B, já fora de uso. Só imagem: nada daqui vai para o jogo.

  python3 conceitos/varinha_grimorio.py --trab <pasta de rascunho> [--arma varinha|grimorio] [--so inteira|corpo|niveis|montar]
                                        [--amostras 96] [--escala 1] [--apagada]

Desenho em kits/design-varinha-grimorio.md. Fundo, letras, câmera do jogo e metais são os da foice.py; a tira da pega é a do cajado.py; a escrita e a
trepadeira são as do kits/niveis_b.py. Medidas em mm. Varinha: z 0 no meio da pega, haste para +z. Livro: x para o lado, y para a cabeça, z para cima,
z 0 na palma. `--apagada` tira a luz (só para conferir a silhueta; sai com outro nome e não entra na prancha).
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
from scipy.interpolate import CubicSpline, PchipInterpolator  # noqa: E402

import cajado as CJ  # noqa: E402
import niveis_b as NB  # noqa: E402
import texturas as T  # noqa: E402

sd, L = T.suave_degrau, T.lin_hex
TAU = 2 * math.pi
NOMES = F.NIVEIS
VERDE, ROXO = "#3DFFC4", "#9A4DFF"
APAGADA = False

VARINHA = {
    1: dict(haste="#B8A983", rug=.80, garra="#B8A983", colar="#B7A57C", quina="#D9CDAA", par=("#B8A983", "#6B4E30"), couro="#B58E5E", luz=(VERDE, 1.2)),
    2: dict(haste="#CBBE9C", rug=.70, garra="#5A5F66", garra_rug=.44, colar="#5A5F66", quina="#A4A9AF", par=("#CBBE9C", "#5A5F66"), couro="#5A3B27", luz=(VERDE, 1.2)),
    3: dict(haste="#E0D6BC", rug=.45, garra="#D0D6DD", garra_rug=.20, colar="#C8A050", quina="#F4F7FA", par=("#D0D6DD", "#3E4550"), couro="#3A281D", luz=(VERDE, 1.2)),
    4: dict(haste="#343942", rug=.36, garra="#D2A24C", garra_rug=.28, colar="#D2A24C", quina="#F3D48E", par=("#D2A24C", "#343942"), couro="#17181C", luz=(VERDE, 1.2)),
    5: dict(haste="#C9D2D4", rug=.40, garra="#DDE5EA", garra_rug=.20, colar="#DDE5EA", quina="#FBFDFF", par=("#DDE5EA", "#12363A"), couro="#2B3038", luz=(VERDE, 3.0)),
    6: dict(haste="#342E3B", rug=.50, garra="#1E1A24", garra_rug=.30, colar="#1E1A24", quina="#7A6E8C", par=("#7A6E8C", "#1E1A24"), couro="#1E1A24", luz=(ROXO, 3.5)),
}


# ==========================================================================
# Pintura: cada peça é um tubo de anéis, e a tela sabe onde cada ponto fica
# ==========================================================================
class Tela:
    """Campos por ponto: s (mm ao longo), a (0 a 1 em volta), c (volta em mm), C (posição desenrolada, sem emenda). `por` pinta por cima."""

    def __init__(t, aneis, px=5.0, teto=2600):
        n, k = aneis.shape[:2]
        meio = aneis.mean(1)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(meio, axis=0), axis=1) + 1e-6)]
        volta = np.linalg.norm(np.diff(np.concatenate([aneis, aneis[:, :1]], 1), axis=1), axis=2).sum(1)
        t.s_anel, t.volta = s, volta
        h, w = int(np.clip(s[-1] * px, 64, teto)), int(np.clip(np.median(volta) * px, 64, teto))
        t.forma = (h, w)
        ss, aa = np.meshgrid(np.linspace(0, s[-1], h), (np.arange(w) + .5) / w, indexing="ij")
        t.s, t.a = ss.ravel(), aa.ravel()
        t.c = np.interp(t.s, s, volta)
        rho = t.c / TAU
        t.C = np.stack([rho * np.cos(TAU * t.a), rho * np.sin(TAU * t.a), t.s], 1).astype(np.float32) / 1000
        t._r, m = {}, len(t.s)
        t.cor, t.rug, t.met, t.alto, t.luz = np.zeros((m, 3), np.float32), np.ones(m), np.zeros(m), np.zeros(m), np.zeros(m)

    def r(t, cel, sem, oit=3, estica=1.0):
        ch = (cel, sem, oit, estica)
        if ch not in t._r:
            t._r[ch] = T.ruido3(t.C * np.array([1, 1, estica], np.float32), cel / 1000, 5200 + sem, oit)
        return t._r[ch]

    def por(t, k, hexa, rug, met=0.0, forte=.2, alto=None):
        k = np.clip(np.broadcast_to(k, t.s.shape), 0, 1)
        v = 1 + forte * (1.1 * (t.r(45, 1) - .5) + .8 * (t.r(12, 2) - .5) + .5 * (t.r(2.6, 3, 2) - .5))
        t.cor = t.cor * (1 - k[:, None]) + np.clip(L(hexa)[None] * v[:, None], 0, 1) * k[:, None]
        t.rug = t.rug * (1 - k) + k * np.clip(rug + .18 * (t.r(12, 2) - .5), .06, 1)
        t.met = t.met * (1 - k) + k * met
        if alto is not None:
            t.alto = t.alto * (1 - k) + k * alto

    def sai(t):
        return {k: getattr(t, k).reshape(*t.forma, *getattr(t, k).shape[1:]).astype(np.float32) for k in ("cor", "rug", "met", "alto", "luz")}


def osso(t, hexa, rug, sujo=.6, pontas=None, sem=0, fenda=1.0):
    """Osso velho: grão ao comprido, poros, fendas finas, terra que ficou. `pontas` (0 a 1) = onde o osso é esponjoso."""
    escuro = L(hexa).mean() < .12
    t.por(1, hexa, rug, forte=.30)
    veio = t.r(3.2, 10 + sem, 3, .05)
    t.cor *= (1 + (.55 if not escuro else .5) * (veio - .5))[:, None]
    t.alto += .40 * (veio - .5) + .5 * (t.r(26, 11 + sem, 2) - .5)
    p = np.zeros(len(t.s)) if pontas is None else pontas
    d1, _, ident = T.voronoi3(t.C * np.array([1, 1, .55], np.float32), .0021, 5230 + sem)
    poro = sd(.30, .12, d1) * (ident < .10 + .55 * p)
    terra = {True: "#0B0B0E", False: "#4A3620"}[escuro]
    t.por(.75 * poro, terra, .9, alto=t.alto - .35)
    if fenda:
        q = t.C * np.array([1, 1, .13], np.float32) + .0012 * (t.r(5, 14 + sem, 2)[:, None] - .5)
        d1, d2, _ = T.voronoi3(q, .013, 5231 + sem)
        f = sd(.055, .012, d2 - d1) * sd(.50, .62, t.r(38, 15 + sem, 2))
        t.por(.85 * fenda * f, terra, .9, alto=t.alto - .7)
    mancha = sd(.42, .66, .6 * t.r(30, 16 + sem, 4) + .4 * veio + .22 * p)
    t.cor = t.cor * (1 - sujo * .85 * mancha[:, None] * (1 - L(terra) * 1.4)[None])


def metal(t, hexa, rug, quina_hex, quina, n, claro=1.0):
    """Metal de forja: martelo e carepa no ferro, risco fino no aço, gasto claro na quina (`quina`, 0 a 1)."""
    t.por(1, hexa, rug, 1, forte={2: .55, 6: .4}.get(n, .22))
    if n == 2:
        d1, _, cel = T.voronoi3(t.C, .0085, 5240)
        t.alto += .35 * np.clip(d1 / .6, 0, 1) + .5 * (t.r(3, 24) - .5)
        t.cor *= (.95 + .5 * cel)[:, None]
        t.por(.35 * sd(.52, .60, .6 * t.r(30, 20) + .4 * t.r(8, 21)), "#23262B", .68, .6)
    else:
        t.alto += .10 * (t.r(1.2, 22, 2, .04) - .5)
    t.por(.9 * np.clip(quina * (.55 + .9 * t.r(9, 23)), 0, 1), quina_hex, max(rug - .10, .14), 1, forte=.1)


def corda_pintada(t, k, hexa, passo=7.0, fio=3.2, escuro="#3A2D1E"):
    """Corda enrolada, pintada com relevo: voltas de `passo` mm, fios torcidos. `k` = onde."""
    v = np.mod(t.s + t.a * passo, passo) / passo
    lomba = np.sin(np.pi * v)
    u = np.mod(t.a * t.c / fio + v * 1.1, 1)
    f = np.sin(np.pi * u)
    t.por(k, hexa, .92, forte=.35, alto=1.6 * lomba + .5 * f)
    t.cor = np.where(k[:, None] > .5, t.cor * (.30 + .75 * lomba * (.45 + .55 * f))[:, None], t.cor)


def mat_pintado(nome, e, luz=None, relevo=1.0):
    m, b, no, nt = F._mat(nome)
    tx = {k: no("ShaderNodeTexImage", image=F._imagem(f"{nome}_{k}", v, True), extension="EXTEND") for k, v in e.items() if k != "luz" or luz}
    nt.links.new(tx["cor"].outputs[0], b.inputs["Base Color"])
    nt.links.new(tx["rug"].outputs[0], b.inputs["Roughness"])
    nt.links.new(tx["met"].outputs[0], b.inputs["Metallic"])
    b.inputs["Specular IOR Level"].default_value = .4
    nt.links.new(no("ShaderNodeBump", {"Height": tx["alto"].outputs[0], "Strength": .85, "Distance": .001 * relevo}).outputs[0], b.inputs["Normal"])
    if luz and not APAGADA:
        b.inputs["Emission Color"].default_value = F._rgba(luz[0])
        nt.links.new(no("ShaderNodeMath", {0: tx["luz"].outputs[0], 1: .5 * luz[1]}, operation="MULTIPLY").outputs[0], b.inputs["Emission Strength"])
    return m


def tubo(nome, aneis, mat=None, angulo=None):
    """Anéis (n, k, 3) em mm -> sólido com tampas e UV (volta, comprimento), que casa com a Tela."""
    n, k = aneis.shape[:2]
    fs = [tuple(f) for f in F._grade(n, k, fecha=True)] + [tuple(range(k)), tuple(range((n - 1) * k, n * k))]
    me = bpy.data.meshes.new(nome)
    me.from_pydata((aneis.reshape(-1, 3) / 1000).tolist(), [], fs)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(aneis.mean(1), axis=0), axis=1) + 1e-6)]
    s /= s[-1]
    i, j = np.meshgrid(np.arange(n - 1), np.arange(k), indexing="ij")
    uv = np.stack([np.stack([(j + dj) / k, s[i + di]], -1) for di, dj in ((0, 0), (0, 1), (1, 1), (1, 0))], 2).reshape(-1, 2)
    uv = np.concatenate([uv, np.tile([[.5, 0]], (k, 1)), np.tile([[.5, 1]], (k, 1))])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if mat:
        me.materials.append(mat)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    if angulo:
        me.set_sharp_from_angle(angle=math.radians(angulo))
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def varre(c, seccao, ref=None):
    """Curva c (n, 3) e secção (n, k, 2) em mm -> anéis. O primeiro eixo da secção segue `ref` (n, 3), tirado o que vai ao longo da curva."""
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    e = ref - (ref * t).sum(1, keepdims=True) * t
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    b = np.cross(t, e)
    return c[:, None] + e[:, None] * seccao[..., :1] + b[:, None] * seccao[..., 1:]


def anel_z(r, z):
    """Raio (n, k) e altura (n, 1 ou k) -> anéis em volta de z."""
    a = np.arange(r.shape[1]) * TAU / r.shape[1]
    return np.stack([r * np.cos(a), r * np.sin(a), np.broadcast_to(z, r.shape)], -1)


# ==========================================================================
# Varinha
# ==========================================================================
def mat_vidro(nome, luz, baco=False):
    """Caco de vidro cheio de tinta acesa: miolo claro, borda funda, tinta que se enrola lá dentro."""
    m, b, no, nt = F._mat(nome)
    cor, forca = luz
    co = no("ShaderNodeTexCoord").outputs["Object"]
    w = no("ShaderNodeTexNoise", {"Vector": co, "Scale": 26, "Detail": 4, "Distortion": 2.2})
    fino = no("ShaderNodeTexNoise", {"Vector": co, "Scale": 95, "Detail": 3, "Distortion": 1.0})
    k = no("ShaderNodeMapRange", {"Value": w.outputs[0], "From Min": .36, "From Max": .64, "To Min": .30, "To Max": 1.0}).outputs[0]
    fc = no("ShaderNodeLayerWeight", {"Blend": .5}).outputs["Facing"]
    dentro = no("ShaderNodeMapRange", {"Value": fc, "From Min": .0, "From Max": .80, "To Min": 1.35, "To Max": .16}).outputs[0]
    f = no("ShaderNodeMath", {0: k, 1: dentro}, operation="MULTIPLY").outputs[0]
    f2 = no("ShaderNodeMapRange", {"Value": fino.outputs[0], "From Min": .3, "From Max": .7, "To Min": .75, "To Max": 1.2}).outputs[0]
    f = no("ShaderNodeMath", {0: f, 1: f2}, operation="MULTIPLY").outputs[0]
    fundo = {VERDE: "#0C3B33", ROXO: "#1C0F38"}[cor]
    b.inputs["Base Color"].default_value = F._rgba("#8FA79A" if APAGADA else fundo)
    b.inputs["Roughness"].default_value = .45 if baco else .24
    b.inputs["Specular IOR Level"].default_value = .18
    b.inputs["Coat Weight"].default_value = .04 if baco else .07
    b.inputs["Coat Roughness"].default_value = .12
    if APAGADA:
        return m
    claro = {VERDE: "#B9FFEA", ROXO: "#D9BCFF"}[cor]
    q = no("ShaderNodeMapRange", {"Value": f, "From Min": .60, "From Max": 1.35, "To Max": .85 if forca > 2 else .60}).outputs[0]
    mistura = no("ShaderNodeMixRGB", {"Fac": q, "Color1": F._rgba(cor), "Color2": F._rgba(claro)})
    nt.links.new(mistura.outputs[0], b.inputs["Emission Color"])
    nt.links.new(no("ShaderNodeMath", {0: f, 1: {1.2: .95 if not baco else .75}.get(forca, .48 * forca)}, operation="MULTIPLY").outputs[0], b.inputs["Emission Strength"])
    return m


def pega(n):
    """Tira de couro em hélice, a do cajado, com o cordão nas duas pontas. z -60 a 60."""
    c = VARINHA[n]
    m = F.mat_fibra("couro", c["couro"], .66, 1, 130, .55, .0011, .2)
    obs = CJ.pega({"cinza_mortalha__couro": m}, CJ.PEGA_Z - 60, CJ.PEGA_Z + 60)
    for o in obs:
        if o.name not in bpy.context.scene.collection.all_objects:
            bpy.context.scene.collection.objects.link(o)
    return obs


def helice(t, z0, z1, voltas, larg, a0=0.0):
    """Faixa em espiral numa haste: (u ao longo da faixa, v de 0 a larg de través, dentro)."""
    passo = (z1 - z0) / voltas
    comp = math.hypot(np.median(t.c), passo)
    dz = t.z - z0 - (t.a + a0) * passo
    k = np.round(dz / passo)
    v = (dz - k * passo) * np.median(t.c) / comp + larg / 2
    u = (t.a + a0 + k) * comp + (dz - k * passo) * passo / comp
    return u, v, sd(z0 - 1, z0 + 2, t.z) * sd(z1 + 1, z1 - 2, t.z)


def pinta_haste(t, n):
    """Osso inteiro da B, com o que cada nível lhe faz."""
    c = VARINHA[n]
    pontas = np.clip(sd(-66, -84, t.z) + .8 * sd(205, 250, t.z), 0, 1)
    osso(t, c["haste"], c["rug"], {1: 1.0, 2: .75, 3: .35, 4: .25, 5: .3, 6: .3}[n], pontas, fenda={1: 1, 2: .9}.get(n, .55))
    if n == 1:
        r = abs((t.a - .73) * t.c - 9 * (t.r(26, 41, 4) - .5) - 5 * (t.r(5, 42, 3) - .5) - .05 * (t.z - 160)) - 2.3 * sd(80, 15, abs(t.z - 160))
        k = sd(.8, -.4, r) * sd(84, 94, t.z) * sd(238, 226, t.z)
        t.por(k, "#241A10", .95, alto=-1.6)
        corda_pintada(t, NB.faixa(t.z, 142, 177), "#B7A57C")
    if n == 4:
        meia = np.median(t.c) / 2
        lado = np.floor(t.a * 2)
        v = np.mod(t.a * 2, 1) * meia
        k = NB.trepadeira(t.s + 40 * lado, v, meia, None, 12, passo=25.0) * sd(74, 82, t.z) * sd(240, 232, t.z)
        t.por(k, "#D2A24C", .26, 1, forte=.12, alto=.8)
        t.por(NB.faixa(t.z, 66, 71) + NB.faixa(t.z, 236, 241), "#D2A24C", .26, 1, forte=.1, alto=.6)
    if n in (5, 6):
        u, v, d = helice(t, 80, 235, 1.5, 22, .49)
        e = NB.escrita(u * 1.35, (v - 2.5) * 1.35, 2000, 31, 23, 4.4) / 1.35
        if n == 5:
            t.por(NB.faixa(v, -1, 23) * d, "#12363A", .24, 0, forte=.3, alto=-.2)
            t.por((NB.faixa(v, -3, -1) + NB.faixa(v, 23, 25)) * d, "#FBFDFF", .22, 1, alto=.5)
        else:
            r = np.full(len(t.s), 99.0)
            for a0, z0, o in ((.12, 96, 0), (.47, 170, 2), (.80, 215, 4)):
                r = np.minimum(r, np.hypot(0, (np.mod(t.a - a0 + .5, 1) - .5) * t.c - .5 * (t.z - z0) * np.cos(o) - 5 * np.sin(t.z / 8 + o) - 2 * np.sin(t.z / 2.7)) + .02 * abs(t.z - z0))
            t.por(sd(3.0, 1.6, r), "#050407", .8, alto=-1.0)
            t.por(sd(1.5, .6, r), "#8E4BF0", .5)
        dentro = d * sd(82, 88, t.z) * sd(233, 228, t.z)
        t.por(.75 * sd(3.6, .4, e) * dentro, {5: "#0F7F66", 6: "#3A1C66"}[n], .4)
        t.por(sd(.4, -.4, e) * dentro, VARINHA[n]["luz"][0], .4, alto=-.3)
        t.luz = np.maximum(t.luz, sd(.4, -.4, e) * dentro)


def encosta(t, *onde):
    """Sombra e terra onde uma peça assenta noutra: (altura, alcance) em mm."""
    k = sum(np.exp(-abs(t.z - z) / r) for z, r in onde) * (.6 + .8 * t.r(9, 40))
    t.cor *= (1 - .62 * np.clip(k, 0, 1))[:, None]


def haste_B(n):
    """Canela de boi: dois côndilos em baixo, corpo quase redondo, alarga para o colar."""
    z = np.unique(np.r_[np.linspace(-104, -60, 90), np.linspace(-60, 60, 30), np.linspace(60, 268, 200)])
    r = PchipInterpolator((-104, -102.5, -99, -92, -82, -72, -62, 0, 60, 76, 140, 200, 245, 262, 268), (4, 13, 22, 30, 30, 26, 18, 16, 17.4, 18.6, 16.8, 19.4, 26, 28, 22))(z)[:, None]
    a = np.arange(160) * TAU / 160
    no = sd(-58, -78, z)[:, None]
    r = r * (1 + no * (.13 * np.cos(2 * a) - .20 * np.exp(-(np.cos(a) / .26) ** 2)))                # os dois côndilos e o rego entre eles
    alto = sd(62, 80, z)[:, None]
    r = r * (1 + alto * (.045 * np.cos(2 * a + .4) + .03 * np.cos(3 * a + z[:, None] / 70)))
    r = r - 2.2 * alto * sd(250, 225, z)[:, None] * np.exp(-(np.angle(np.exp(1j * (a - 1.9 - z[:, None] / 260))) / .20) ** 2)     # o sulco comprido da canela
    P = anel_z(r, z[:, None])
    P[..., 2] += 13 * np.exp(-(P[..., 0] / 7) ** 2) * sd(-84, -103, z)[:, None]
    t = Tela(P)
    t.z = np.interp(t.s, t.s_anel, z)
    pinta_haste(t, n)
    encosta(t, (243, 9), (62, 6), (-62, 8))
    return tubo("haste", P, mat_pintado(f"haste{n}", t.sai(), VARINHA[n]["luz"] if n > 4 else None))


def colar(n):
    """Anel com dois cordões torcidos: corda no 1, metal nos outros."""
    c = VARINHA[n]
    if n == 1:
        m = F.mat_fibra("corda", c["colar"], .90, .5, 900, .35, .0005, .25)
    else:
        m = F.mat_metal("colar", c["colar"], {2: .46, 3: .28, 4: .28, 5: .20}.get(n, .32), {3: "#F0D79A"}.get(n, c["quina"]), *((.35, .65) if n == 2 else (.2, .75, .12)))
    obs = []
    zs = [(251, 4.6), (271, 4.6)] if n > 1 else [(249 + 5.9 * i, 3.5) for i in range(5)]
    for i, (z0, r) in enumerate(zs):
        k, b = 420, 28
        a, q = np.arange(k + 1) * TAU / k, np.arange(b) * TAU / b
        rr = r * (1 + .17 * (abs(np.cos(1.5 * (q[None] - a[:, None] * 22 * (1 if i % 2 else -1)))) - .5))
        R = 27.0 + rr * np.cos(q)
        P = np.stack([R * np.cos(a[:, None]), R * np.sin(a[:, None]), z0 + rr * np.sin(q)], -1)
        obs.append(tubo("cordao", P, m))
    if n > 1:
        z = np.array([246.5, 247, 249, 255, 257, 261, 265, 267, 273, 275, 275.5])
        r = np.array([24, 28, 29, 28.6, 28.9, 29.3, 28.9, 28.6, 29, 28, 20.])
        obs.append(tubo("anel", anel_z(np.repeat(r[:, None], 120, 1), z[:, None]), m, 50))
    return obs


GARRA = ((23, 256), (33, 268), (50, 288), (63, 322), (65, 360), (56, 402), (40, 434), (24, 456))


def garras(n):
    """Três garras a 120 graus: dorso em quina, barriga chata, nó na raiz, ponta que fecha sobre o vidro."""
    c = VARINHA[n]
    q = np.array(GARRA, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    k = np.unique(np.r_[np.linspace(0, s[-1], 150), s[-1] - 16 * np.linspace(0, 1, 24) ** 2])
    p, f = CubicSpline(s, q)(k), k / s[-1]
    larg = np.interp(f, (0, .10, .22, .5, .8, .95, 1), (24, 27, 23, 21, 13.5, 6.0, 1.6))
    grosso = np.interp(f, (0, .10, .22, .5, .8, .95, 1), (17, 20, 17.5, 15, 10, 5, 1.4))
    larg, grosso = larg + 3.2 * np.exp(-((f - .36) / .05) ** 2), grosso + 3.4 * np.exp(-((f - .36) / .05) ** 2)
    perfil = np.array([(.62, 0), (.50, .20), (.30, .40), (.04, .50), (-.20, .44), (-.36, .26), (-.40, 0), (-.36, -.26), (-.20, -.44), (.04, -.50), (.30, -.40), (.50, -.20)])
    pp = CubicSpline(np.arange(13), np.vstack([perfil, perfil[:1]]), bc_type="periodic")(np.arange(48) / 4)
    pp[0] = (.64, 0)
    obs = []
    for i in range(3):
        a = math.radians(-90 + 60 + 120 * i) + math.radians(20) * (f ** 1.3) - .10                 # rodam um pouco: garra viva, não grade
        er = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        cc = er * p[:, :1] + np.array([0, 0, 1.0]) * p[:, 1:]
        P = varre(cc, np.stack([pp[None, :, 0] * grosso[:, None], pp[None, :, 1] * larg[:, None]], -1), er)
        t = Tela(P, 7)
        dorso = np.exp(-(np.minimum(t.a, 1 - t.a) * t.c / (3.8 if n in (2, 6) else 2.0)) ** 2)
        if n == 1:
            osso(t, c["garra"], c["rug"], 1.0, sd(40, 5, t.s) + .3, sem=3 + i)
            t.cor *= (1 - .45 * sd(s[-1] * .55, s[-1], t.s))[:, None]
        else:
            metal(t, c["garra"], c["garra_rug"], c["quina"], np.clip(dorso + sd(s[-1] - 24, s[-1] - 4, t.s) * .8, 0, 1), n)
            t.cor *= (1 - .55 * NB.faixa(t.a, .30, .70, .08) * (.5 + .5 * t.r(14, 9)))[:, None]
        obs.append(tubo("garra", P, mat_pintado(f"garra{n}_{i}", t.sai())))
    return obs


def vidro_B(n):
    """Caco grosso de seis faces desiguais, topo rombudo."""
    c = VARINHA[n]
    r = np.random.default_rng(8)
    ang = np.array([22, 78, 141, 196, 258, 318]) * math.pi / 180
    f = np.array([1.0, .92, 1.03, .90, 1.02, .95])
    an = []
    for R, z in ((15, 262), (24, 272), (35, 302), (36, 368), (27, 406), (12, 427)):
        an.append(np.stack([R * f * np.cos(ang), R * f * np.sin(ang), z + (r.uniform(-5, 5, 6) if 280 < z < 420 else r.uniform(-2, 2, 6))], 1))
    ob = tubo("vidro", np.array(an), mat_vidro("vidro", c["luz"], n == 1))
    ob.data.polygons.foreach_set("use_smooth", [False] * len(ob.data.polygons))
    md = ob.modifiers.new("b", "BEVEL")
    md.width, md.segments = .0014, 2
    return ob


EIXO_A = np.array([(60, 11, 24), (150, 11, 23), (235, 11, 22), (265, 26, 22), (300, 46, 22), (335, 53, 20), (370, 47, 18), (405, 30, 14), (435, 14, 10), (456, 14, 4)], float)


def ossos_A(n):
    """Dois ossos de asa enrolados: um claro, outro escuro; em baixo as duas cabeças nodosas, em cima as pontas aparadas como pena."""
    c = VARINHA[n]
    z = np.unique(np.r_[np.linspace(-101, -58, 70), np.linspace(-58, 50, 30), np.linspace(50, 456, 340)])
    zz = np.r_[-101, -96, -84, -72, -58, 0, 54, 64, 84, EIXO_A[1:, 0]]
    raio = PchipInterpolator(zz, np.r_[15, 15, 15, 13, 7.2, 7.2, 7.4, 8.4, 11, EIXO_A[1:, 1]])(z)
    gr = PchipInterpolator(zz, np.r_[6, 20, 28, 24, 16.5, 16.5, 17, 18.6, 23, EIXO_A[1:, 2]])(z)
    gr = gr * (1 + .05 * np.sin(z / 17) * sd(62, 80, z))
    v = PchipInterpolator((-101, -58, 60, 235, 265, 335, 440, 456), (-.30, -.27, 0, 1.25, 1.40, 1.72, 2.25, 2.29))(z)
    obs = []
    for i, hexa in enumerate(c["par"]):
        a = TAU * v + math.pi * i + math.radians(101)
        er = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        cc = er * raio[:, None] + np.array([0, 0, 1.0]) * z[:, None]
        q = np.arange(72) * TAU / 72
        rq = np.broadcast_to(gr[:, None] / 2, (len(z), 72)).copy()
        rq *= 1 + .06 * np.cos(2 * q + i) + .05 * np.cos(3 * q)
        rq *= 1 + sd(-66, -82, z)[:, None] * (.10 * np.cos(2 * q + 1) - .16 * np.exp(-(np.cos(q - .5) / .3) ** 2))
        for j, zj in enumerate(np.arange(84, 236, 25.0)):                                           # os botões onde as penas se prendiam
            rq += 1.9 * np.exp(-((z[:, None] - zj - 9 * i) / 3.6) ** 2 - (np.angle(np.exp(1j * q)) / .42)[None] ** 2)
        P = varre(cc, np.stack([rq * np.cos(q), rq * np.sin(q)], -1), er)
        t = Tela(P, 6)
        t.z = np.interp(t.s, t.s_anel, z)
        if i:
            metal(t, hexa, .48, "#A4A9AF", np.clip(1.4 * sd(.62, .8, t.r(16, 30)) + sd(430, 452, t.z), 0, 1), 2)
        else:
            osso(t, hexa, c["rug"], .7, np.clip(sd(-66, -84, t.z) + sd(425, 455, t.z) * .5, 0, 1), sem=6 + i)
            t.cor *= (1 - .6 * sd(418, 456, t.z))[:, None]                                          # o bico ficou manchado de tinta
        encosta(t, (62, 8), (-62, 8))
        obs.append(tubo(f"osso_{i}", P, mat_pintado(f"osso{n}_{i}", t.sai())))
    return obs


def vidro_A(n):
    c = VARINHA[n]
    esc = VARINHA[n]["par"][1]
    z = np.linspace(238, 312, 40)
    r = np.interp(z, (238, 296, 303, 309, 312), (5, 4.6, 8, 14, 12.5))
    ob = tubo("espigao", anel_z(np.repeat(r[:, None], 40, 1), z[:, None]), F.mat_metal("espigao", esc if n == 2 else c["garra"], .40, c["quina"]))
    R = 29
    z = 335 - R * np.cos(np.linspace(.06, math.pi - .06, 48))
    r = np.sqrt(np.maximum((R + .2) ** 2 - (z - 335) ** 2, 1))
    return [ob, tubo("vidro", anel_z(np.repeat(r[:, None], 64, 1), z[:, None]), mat_vidro("vidro", c["luz"], n == 1))]


def varinha(forma, n):
    """A varinha inteira no referencial da pega (m)."""
    if forma == "A":
        return ossos_A(n) + pega(n) + vidro_A(n)
    return [haste_B(n), *pega(n), *colar(n), *garras(n), vidro_B(n)]


# ==========================================================================
# Cenas
# ==========================================================================
def luzes_da_mesa(alvo, k=1.0):
    """Painel frio à esquerda e à frente, tira quente à direita, dois recortes por trás."""
    p = Vector(alvo)
    F._luz("painel", p + Vector((-.9, -1.3, .9)), p, 13 * k, (.7, 1.3), (1, .96, .90))
    F._luz("frente", p + Vector((.5, -1.9, .1)), p, 6 * k, (1.2, 1.2), (.86, .92, 1))
    F._luz("recorte", p + Vector((1.1, .8, .7)), p, 26 * k, (.4, 1.4), (.72, .84, 1))
    F._luz("recorte2", p + Vector((-1.0, .9, .1)), p, 14 * k, (.3, 1.4), (1, .82, .62))


def fim(nome):
    return nome + ("_apagada" if APAGADA else "")


def ver_varinhas(a):
    for forma in a.formas:
        F.cena(a)
        F._ceu(F.CEU)
        varinha(forma, a.nivel)
        alvo = Vector((0, 0, .176))
        luzes_da_mesa(alvo, 1.25)
        F._camera(alvo + Vector((0, -5, .55)), alvo, escala=.60)
        if a.so != "perto":
            F._render(a, fim(f"varinha_{forma}"), 560, 1640, a.escala)
        alvo = Vector((0, 0, .345))
        az = math.radians(38)
        F._camera(alvo + Vector((math.sin(az) * 2, -math.cos(az) * 2, 1.25)), alvo + Vector((0, 0, -.012)), escala=.270)
        F._render(a, fim(f"varinha_perto_{forma}"), 480, 640, a.escala)


def acao(arm, nome):
    """Põe no corpo uma ação do ficheiro de ações."""
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(F.VEN / "acoes" / "venancio_acoes.glb"))
    for o in set(bpy.data.objects) - antes:
        o.hide_render = True
        if o.animation_data:
            for t in list(o.animation_data.nla_tracks):
                o.animation_data.nla_tracks.remove(t)
            o.animation_data.action = None
    ac = bpy.data.actions[nome]
    arm.animation_data.action = ac
    if ac.slots:
        arm.animation_data.action_slot = ac.slots[0]
    bpy.context.scene.frame_set(int(ac.frame_range[0]))
    bpy.context.view_layer.update()


def chao_e_ceu():
    F._ceu(((0, (.05, .05, .055)), (1, (.34, .37, .43))))
    m, b, no, nt = F._mat("chao")
    b.inputs["Base Color"].default_value = (.030, .031, .035, 1)
    b.inputs["Roughness"].default_value = .95
    b.inputs["Specular IOR Level"].default_value = .1
    lp = no("ShaderNodeLightPath").outputs["Is Glossy Ray"]
    b.inputs["Emission Color"].default_value = (.80, .88, 1, 1)
    nt.links.new(no("ShaderNodeMath", {0: lp, 1: .20}, operation="MULTIPLY").outputs[0], b.inputs["Emission Strength"])
    F._objeto("chao", np.array([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], float), [(0, 1, 2, 3)], m)


def fotos_do_corpo(a, nome, vistas=(("frente", 0), ("costas", 180)), alt_m=2.02, sobe=-.012, tam=(484, 620)):
    """A câmera do jogo a 42 graus, com as luzes das pranchas da Foice: vinheta grande e tamanho do jogo."""
    for vista, az in vistas:
        R = Matrix.Rotation(math.radians(az), 3, "Z")
        luzes = [F._luz("chave", R @ Vector((-3.2, -3.0, 5.2)), (0, 0, 1.3), 330, (1.6, 1.6), (1, .95, .87)),
                 F._luz("frio", R @ Vector((3.4, 2.6, 3.6)), (0, 0, 1.4), 260, (1.2, 2.4), (.70, .82, 1)),
                 F._luz("peca", R @ Vector((1.5, -4.5, 4.0)), (0, 0, 1.4), 120, (2.5, 1.0), (.92, .96, 1))]
        peito, el = Vector((0, 0, .9)), math.radians(42)
        dirc = R @ Vector((0, -math.cos(el), math.sin(el)))
        cam = F._camera(peito + dirc * 14, peito, fov=2 * math.atan(alt_m / 2 / 14))
        cam.data.shift_y = sobe
        if a.so != "jogo":
            F._render(a, fim(f"{nome}_{vista}"), *tam, a.escala)
        px = 210                                                             # 32 graus de campo para 720 pontos de alto, sem ampliar
        cam.data.angle_y = 2 * math.atan(math.tan(math.radians(16)) * px / 720)
        cam.data.shift_y = .02
        F._render(a, fim(f"{nome}_{vista}_jogo"), 164, px)
        bpy.data.objects.remove(cam)
        for o in luzes:
            bpy.data.objects.remove(o)


def corpo_varinha(a):
    for forma in a.formas:
        F.cena(a, "chão")
        arm, malhas = F.vestir(a.kit)
        acao(arm, "idle_light-loop")
        obs = varinha(forma, a.nivel)
        M = F.na_mao(arm, obs)
        print("[varinha]", forma, "pega", [round(x, 3) for x in M.translation], "haste", [round(x, 3) for x in M.to_3x3().col[2]], flush=True)
        chao_e_ceu()
        fotos_do_corpo(a, f"varinha_mao_{forma}", a.vistas)


def niveis_varinha(a):
    for n in a.niveis:
        F.cena(a)
        F._ceu(F.CEU)
        varinha("B", n)
        alvo = Vector((0, 0, .176))
        luzes_da_mesa(alvo, {1: 1.15, 2: 1.35, 4: 1.25, 6: 1.9}.get(n, 1))
        alvo = Vector((0, 0, .255))
        F._camera(alvo + Vector((0, -5, .55)), alvo, escala=.47)
        F._render(a, fim(f"varinha_nivel_{n}"), 640, 1000, a.escala)


# ==========================================================================
# Grimório
# ==========================================================================
LIVRO = {
    "A": dict(L=200, H=280, E=90, tab=15, dobra=(36, 24), beira=(219, 73), pagina=((0, 50), (12, 66), (35, 80), (80, 88), (140, 98), (212, 114)), folha=268,
              coluna=(62, 200), luz=240, perna=60, fora=12, avanco=98, fechos=(0,), elos=3, fita=True, palma=(.36, -.38, 1.08), punho=(.35, -.30, 1.05)),
    "B": dict(L=240, H=340, E=100, tab=16, dobra=(40, 23), beira=(266, 63), pagina=((0, 52), (14, 70), (45, 84), (110, 90), (180, 99), (258, 110)), folha=326,
              coluna=(76, 246), luz=300, perna=76, fora=14, avanco=122, fechos=(-85, 85), elos=5, fita=False, palma=(.40, -.42, 1.08), punho=(.385, -.33, 1.06)),
}
# o visual aprovado na prancha: couro castanho e ferro, o mesmo nas duas formas
GRIMORIO = dict(folha="#CBBE9C", beira="#A3936F", friso="#4C5056", capa="#46301F", metal="#4C5056", quina="#8A8E93", luz=(VERDE, 1.2))
TINTA, RUBRICA = "#1F1E24", "#7A1C18"


class Quadro:
    """Referencial de uma tábua: `a` da lombada para a beira, `y` ao longo da lombada, `t` da face de fora para a de dentro."""

    def __init__(s, o, ea, ey, et):
        s.o, s.M = np.array(o, float), np.array([ea, ey, et], float)

    def __call__(s, p):
        return s.o + np.asarray(p, float) @ s.M


def solido(nome, V, faces, mat, chanfro=0.0, seg=3, liso=True):
    ob = F._objeto(nome, np.asarray(V, float) / 1000, faces, mat, liso=liso)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    if chanfro:
        md = ob.modifiers.new("b", "BEVEL")
        md.width, md.segments, md.limit_method, md.angle_limit = chanfro / 1000, seg, "ANGLE", math.radians(35)
        md.harden_normals = True
    return ob


def bloco(nome, q, a, y, t, mat, chanfro=2.0):
    V = q([(i, j, k) for i in a for j in y for k in t])
    return solido(nome, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, chanfro)


def placa(nome, q, poli, t0, t1, mat, chanfro=1.6):
    n = len(poli)
    V = q([(a, y, t) for t in (t0, t1) for a, y in poli])
    return solido(nome, V, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat, chanfro)


def cravo(q, a, y, t, r, mat, sentido=1):
    f = np.linspace(0, math.pi / 2, 8)
    P = np.stack([np.stack([a + r * np.cos(x) * np.cos(b), y + r * np.cos(x) * np.sin(b), np.full(20, t + sentido * .62 * r * np.sin(x))], -1)
                  for x in f[:-1] for b in [np.arange(20) * TAU / 20]])
    return tubo("cravo", q(P.reshape(-1, 3)).reshape(P.shape), mat)


def fio(nome, pts, r, mat, lados=14, seccao=None, ref=(0, 0, 1.0)):
    p = np.asarray(pts, float)
    if seccao is None:
        b = np.arange(lados) * TAU / lados
        seccao = np.stack([np.cos(b), np.sin(b)], -1) * r
    return tubo(nome, varre(p, np.broadcast_to(seccao, (len(p), *seccao.shape)), np.broadcast_to(np.array(ref, float), p.shape)), mat)


def materiais_livro():
    c = GRIMORIO
    capa = F.mat_fibra("capa", c["capa"], .62, 1, 150, .5, .0010, .2)
    friso = F.mat_metal("friso", c["friso"], .48, c["quina"], .30, .65, .5)
    metal = F.mat_metal("fecho", c["metal"], .34, c["quina"], .3, .7, .25)
    return dict(capa=capa, friso=friso, metal=metal)


def tabua(q, forma, comp, m, fora=False):
    """Tábua forrada, friso nas três beiras e dois cantos. `fora` põe também o que só se vê com o livro fechado."""
    f = LIVRO[forma]
    H, Tb, F_ = f["H"] / 2, f["tab"], f["fora"]
    obs = [bloco("tabua", q, (0, comp), (-H, H), (0, Tb), m["capa"], 3)]
    obs.append(bloco("friso", q, (comp - 6, comp + 8), (-H - 8, H + 8), (-2.5, Tb + 2.5), m["friso"], 2.6))
    for s in (-1, 1):
        obs.append(bloco("friso", q, (2, comp), sorted((s * (H - 6), s * (H + 8))), (-2.5, Tb + 2.5), m["friso"], 2.6))
    def linha(p, r, mat):
        return fio("filete", q(p), r, mat, 10, ref=q.M[2])
    k = np.linspace(-1, 1, 60)[:, None]
    lados = [np.hstack([0 * k + comp + 2.5, k * (H - 40), 0 * k])] + [np.hstack([comp / 2 + k * (comp / 2 - 34), 0 * k + s * (H + 2.5), 0 * k]) for s in (-1, 1)]
    for t in (Tb + 2.5, -2.5):
        for p in lados:
            obs.append(linha(p + np.array([0, 0, t]), 2.0, m["friso"]))      # lombo redondo a meio do friso
    P = f["perna"]
    for s in (-1, 1):
        desenho = [(-F_, -F_ + 5), (-F_ + 5, -F_), (P - 16, -10), (P - 5, -13), (P, -3), (P - 6, 6), (P - 17, 9), (40, 15), (27, 27), (15, 40), (9, P - 17), (6, P - 6), (-3, P), (-13, P - 5), (-10, P - 16)]
        obs.append(placa("canto", q, [(comp - a, s * (H - b)) for a, b in desenho], -5, Tb + 5.5, m["friso"], 1.8))
        for a, b in ((3, 3), (P - 12, -2), (-2, P - 12)):
            for t, sent in ((Tb + 5.5, 1), (-5, -1)):
                obs.append(cravo(q, comp - a, s * (H - b), t, 4.2, m["metal"], sent))
    if fora:                                                                 # filete a frio na capa
        for d in (30, 36):
            x0, x1, y = 16 + d - 30, comp - d, H - d
            for p in (((x0, -y), (x1, -y)), ((x1, -y), (x1, y)), ((x1, y), (x0, y)), ((x0, y), (x0, -y))):
                g = np.linspace(0, 1, 20)[:, None]
                pt = np.array(p[0]) * (1 - g) + np.array(p[1]) * g
                obs.append(linha(np.hstack([pt, 0 * g + .3]), 1.5 if d == 30 else .9, m["capa"]))
    return obs


def mat_beira():
    """O corte das folhas: centenas de riscos quase paralelos, umas para fora e outras para dentro."""
    c = GRIMORIO
    h, w = 420, 900
    x, y = np.meshgrid(np.arange(w) / w, np.arange(h) / h)
    pos = np.stack([x * .28, y * .045, 0 * x], -1).reshape(-1, 3).astype(np.float32)
    onda = T.ruido3(pos * np.array([1, .3, 1], np.float32), .07, 61, 2) - .5
    q = np.stack([pos[:, 0] * .03, pos[:, 1] + .004 * onda, pos[:, 2]], 1).astype(np.float32)
    r1, r2, r3 = T.ruido3(q, .0016, 62, 2), T.ruido3(q, .006, 63, 2), T.ruido3(pos, .05, 64, 4)
    k = .30 + 1.0 * sd(.25, .7, r1) * (.55 + .8 * r2)
    cor = (L(c["beira"])[None] * .35 + L(c["folha"])[None] * .65) * k[:, None] * (1 - .55 * sd(.45, .75, r3))[:, None]
    e = dict(cor=np.clip(cor, 0, 1).reshape(h, w, 3), rug=np.full((h, w), .85), met=np.zeros((h, w)), alto=(1.6 * r1 + r2).reshape(h, w))
    return mat_pintado("beira", {k_: v.astype(np.float32) for k_, v in e.items()})


def folha_perfil(forma, m=90):
    """Linha de cima da folha: (x, z, arco)."""
    p = np.array(LIVRO[forma]["pagina"], float)
    x = p[-1, 0] * np.linspace(0, 1, m) ** 1.25
    z = PchipInterpolator(p[:, 0], p[:, 1])(x)
    return x, z, np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]


def _ossada(u, y, Lp, H):
    """Desenho a pena de uma caixa de costelas com a coluna, no meio da folha: distância aproximada ao traço (mm)."""
    from PIL import Image, ImageDraw, ImageFilter
    k = 6
    im = Image.new("L", (int(Lp * k), int(H * k)), 0)
    dr = ImageDraw.Draw(im)
    cx, cy = (Lp + 14) / 2, H / 2 - 2

    def risco(p, w0, w1=None):
        p = np.asarray(p, float)
        w1 = w0 if w1 is None else w1
        for i, (q0, q1) in enumerate(zip(p[:-1], p[1:])):
            w = 1.7 * (w0 + (w1 - w0) * i / len(p)) * k
            dr.line([*(q0 * k), *(q1 * k)], 255, max(int(w), 1))
            dr.ellipse([q1[0] * k - w / 2, q1[1] * k - w / 2, q1[0] * k + w / 2, q1[1] * k + w / 2], 255)

    def curva(p, m=40):
        p = np.array(p, float)
        return CubicSpline(np.linspace(0, 1, len(p)), p)(np.linspace(0, 1, m))
    for i in range(16):                                                      # coluna
        z, w = cy - 112 + 15 * i, 5.5 + .62 * i - 1.5 * max(i - 12, 0) ** 1.5
        dr.rounded_rectangle([(cx - w) * k, (z - 4.6) * k, (cx + w) * k, (z + 4.6) * k], 3 * k, 0, 255, int(2.6 * k))
        risco([(cx - w * .3, z - 1), (cx + w * .5, z - 1)], 1.3)
    larg = (30, 41, 49, 54, 57, 58, 56, 50, 40)
    for i, w in enumerate(larg):                                             # costelas, duas linhas cada: osso, não arame
        z = cy - 92 + 15 * i
        for s_ in (-1, 1):
            cai = 20 + 2.6 * i
            fim = .16 if i < 6 else .30 + .16 * (i - 6)
            p = [(cx + s_ * 8, z), (cx + s_ * w * .62, z - 7), (cx + s_ * w, z + cai * .35), (cx + s_ * w * .80, z + cai * .86), (cx + s_ * w * fim, z + cai)]
            risco(curva(p), 1.9, 1.5)
            q = curva([(a_ + s_ * (0 if j in (0, 4) else -1.5), b_ + (3.6 if j < 4 else 1.5)) for j, (a_, b_) in enumerate(p)])
            risco(q, 1.2, .9)
    risco(curva([(cx - 3, cy - 72), (cx - 5, cy - 40), (cx - 4, cy + 2), (cx, cy + 18), (cx + 4, cy + 2), (cx + 5, cy - 40), (cx + 3, cy - 72)]), 1.6)
    for s_ in (-1, 1):                                                       # clavículas
        risco(curva([(cx + s_ * 4, cy - 100), (cx + s_ * 24, cy - 109), (cx + s_ * 46, cy - 102), (cx + s_ * 62, cy - 108)]), 3.2, 2.2)
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(k * .22)), np.float32) / 255
    i = np.clip(((H - y) * k).astype(int), 0, m.shape[0] - 1)
    j = np.clip(((Lp - u) * k).astype(int), 0, m.shape[1] - 1)
    return (.5 - m[i, j]) * 1.2


def pintar_folha(forma, lado):
    """Folha aberta: u da dobra para fora, y do pé para a cabeça. Duas colunas de nomes, a margem do livro, dobra acesa."""
    f, c = LIVRO[forma], GRIMORIO
    PXF = 5.0
    Lp, H = folha_perfil(forma)[2][-1], float(f["folha"])
    u, y = np.meshgrid((np.arange(int(Lp * PXF)) + .5) / PXF, (np.arange(int(H * PXF)) + .5) / PXF)
    fm = u.shape
    u, y = u.ravel(), y.ravel()
    pos = np.stack([u * lado + 900 * lado, y, 0 * u], 1).astype(np.float32) / 1000
    r1, r2, r3 = T.ruido3(pos, .070, 71, 4), T.ruido3(pos, .012, 72, 3), T.ruido3(pos * np.array([1, 2.4, 1], np.float32), .0016, 73, 2)
    beira = np.minimum(np.minimum(y, H - y), Lp - u) + 7 * (r2 - .5) + 5 * (r1 - .5)
    cor = L(c["folha"])[None] * (1 + .34 * (r1 - .5) + .20 * (r2 - .5) + .14 * (r3 - .5))[:, None]
    e = dict(cor=cor, rug=.78 + .12 * (r2 - .5), met=np.zeros(len(u)), alto=.30 * r3 + .8 * r2, luz=np.zeros(len(u)))

    def por(k, hexa, rug=None, met=0.0, alto=None):
        k = np.clip(np.broadcast_to(k, u.shape), 0, 1)
        e["cor"] = e["cor"] * (1 - k[:, None]) + (L(hexa)[None] * (1 + .25 * (r2 - .5) + .15 * (r1 - .5))[:, None]) * k[:, None]
        if rug is not None:
            e["rug"] = e["rug"] * (1 - k) + rug * k
        e["met"] = e["met"] * (1 - k) + met * k
        if alto is not None:
            e["alto"] = e["alto"] + k * alto

    por(.50 * sd(13, 0, beira), c["beira"])
    por(.30 * sd(5, -1, beira), "#4A3620")
    # a margem, medida da beira de fora: três lados
    d = np.minimum(np.minimum(y, H - y), Lp - u)
    fecha = sd(20, 24, u)
    larg, alt_c = f["coluna"]
    por(NB.faixa(d, 20, 25) * fecha, "#33363B", .6)                          # um filete preto a toda a volta
    ink = np.full(len(u), 99.0)
    sorte = np.random.default_rng({1: 5, -1: 9}[lado] + ord(forma))
    vao, passo, alt = 13.0, 14.3, 12.5
    fora = Lp - 26 - 12
    topo = (H + alt_c) / 2
    linhas_n = int(alt_c // passo)
    for col in (0, 1):
        u1 = fora - (0 if col else larg + vao)
        u0 = u1 - larg
        x = (u - u0) if lado > 0 else (u1 - u)                               # lê-se sempre da esquerda para a direita
        i = np.floor((topo - y) / passo)
        v = passo - np.mod(topo - y, passo) - 2.0
        primeira = (col == 0) == (lado > 0)
        comp = np.r_[sorte.uniform(.55, 1.0, linhas_n), 0, 0]
        comp[-3 if sorte.random() < .5 else -4] *= .6
        ii = np.clip(i, 0, linhas_n).astype(int)
        recuo = np.where((ii < 2) & primeira, 27.0, 0.0)                    # espaço da letra grande
        k = 22 / alt
        q = NB.escrita((x + 311 * ii + 977 * col) * k, v * k, 9000.0, 40 + col + 7 * lado, 22, 4.0) / k
        q = np.where((i >= 0) & (i < linhas_n) & (x > recuo) & (x < larg * comp[ii]), q, 99)
        ink = np.minimum(ink, q)
        if primeira and not (forma == "B" and lado < 0):                        # capitular: caixa de rubrica com um ramo, não é letra
            bx, by = x, topo - y
            cx = NB.faixa(bx, 0, 24) * NB.faixa(by, 0, 26)
            por(.92 * cx, RUBRICA, .6)
            ramo = NB.trepadeira(by * 1.7 + 8, bx * 1.7, 41, None, 5, passo=15)
            por(.9 * ramo * NB.faixa(bx, 2, 22) * NB.faixa(by, 2, 24), c["folha"], .5)
            por(NB.faixa(bx, -6.0, -3.2) * NB.faixa(by, 0, alt_c * .52), RUBRICA, .6)
    if forma == "B" and lado < 0:                                            # a folha da esquerda da B é um desenho: a caixa dos ossos
        ink = np.where(d > 27, np.minimum(_ossada(u, y, Lp, H), 99), 99)
    por(.93 * sd(.25, -.25, ink + .5 * (r2 - .5)), TINTA, .55)
    # a dobra: sombra funda, linha de luz e o que ela derrama
    e["cor"] *= (1 - .55 * sd(34, 6, u) * (1 - .3 * r2))[:, None]
    meio = sd(f["luz"] / 2 + 6, f["luz"] / 2 - 14, abs(y - H / 2))
    viva = .55 + .9 * T.ruido3(pos * np.array([1.6, .5, 1], np.float32), .030, 75, 3)                      # a tinta acesa junta-se na costura, aos fios
    linha = np.exp(-(np.maximum(u - 1.0, 0) / (2.2 + 4.2 * (viva - .55))) ** 2) * meio
    derrama = .30 * np.exp(-np.maximum(u - 3, 0) / 15) * meio * viva
    por(np.clip(linha, 0, 1), c["luz"][0], .4)
    e["luz"] = np.maximum(e["luz"], np.maximum(linha * viva * 1.3, derrama))
    return {k: v.reshape(*fm, *v.shape[1:]).astype(np.float32) for k, v in e.items()}, (Lp, H)


def grade_uv(nome, P, UV, mat):
    n, k = P.shape[:2]
    return F._objeto(nome, P / 1000, F._grade(n, k), mat, UV)


def folhas(forma):
    """Os dois maços de folhas: a folha pintada em cima, duas soltas por baixo e o corte à volta."""
    f = LIVRO[forma]
    x, z, s = folha_perfil(forma)
    H = f["folha"]
    (dx, dz), (bx, bz) = f["dobra"], f["beira"]
    d = np.array([bx - dx, bz - dz], float)
    d /= np.linalg.norm(d)
    o = np.array([dx, dz]) + f["tab"] * np.array([-d[1], d[0]])              # a face de dentro da tábua
    base = np.where(x > o[0], o[1] + (x - o[0]) * d[1] / d[0], np.interp(x, (0, o[0]), (18, o[1])))
    y = np.linspace(-H / 2, H / 2, 70)
    X, Y = np.meshgrid(x, y, indexing="ij")
    g = (s / s[-1])[:, None]
    corte = mat_beira()
    lisa = mat_pintado("lisa", {k: v[:, :8].repeat(20, 1) if v.ndim == 2 else np.full((*v.shape[:2], 3), L(GRIMORIO["folha"]) * .85, np.float32) for k, v in mat_dados_lisos().items()})
    obs = []
    for lado in (1, -1):
        e, (Lp, Hp) = pintar_folha(forma, lado)
        m = mat_pintado(f"folha_{lado}", e, GRIMORIO["luz"], .6)
        onda = g * (.9 * np.sin(Y / 47 + lado) + .6 * np.sin(Y / 21 + 2 * lado))
        uv = np.stack([np.broadcast_to(g, X.shape), (Y + H / 2) / H], -1)
        canto = np.clip((Y * (1 if lado > 0 else -1) + H / 2) / H, 0, 1)     # uma levanta na cabeça, a outra no pé
        for i, (sobe, mt) in enumerate(((0, lisa), (3.2, lisa), (6.8, m))):
            Z = z[:, None] + onda + .5 * i + sobe * g ** 3.2 * (.45 + .9 * canto ** 2)
            encolhe = 1 - .006 * i * g
            obs.append(grade_uv("folha", np.stack([lado * X * encolhe, Y * (1 - .003 * i), Z], -1), uv, mt))
        topo = z[:, None] + onda
        for j in (0, -1):                                                    # corte do pé e da cabeça
            v = np.linspace(0, 1, 12)[None]
            Zc = base[:, None] * (1 - v) + topo[:, j][:, None] * v
            P = np.stack([np.broadcast_to(lado * x[:, None], Zc.shape), np.full(Zc.shape, y[j]), Zc], -1)
            obs.append(grade_uv("corte", P, np.stack([np.broadcast_to(g, Zc.shape), np.broadcast_to(v, Zc.shape)], -1), corte))
        v = np.linspace(0, 1, 12)[None]                                      # corte da frente
        Zc = base[-1] * (1 - v) + topo[-1][:, None] * v
        P = np.stack([lado * (x[-1] - 1.5 * np.sin(np.pi * v) * np.ones_like(Zc)), np.broadcast_to(y[:, None], Zc.shape), Zc], -1)
        obs.append(grade_uv("corte", P, np.stack([np.broadcast_to(((y + H / 2) / H)[:, None], Zc.shape), np.broadcast_to(v, Zc.shape)], -1), corte))
    return obs


def mat_dados_lisos():
    h = np.zeros((32, 32), np.float32)
    return dict(cor=np.zeros((32, 160, 3), np.float32), rug=h + .8, met=h, alto=h)


def elos(p0, quantos, mat, dirc=(0, 0, -1.0), a=17.0, b=11.0, r=3.2):
    """Corrente que cai a prumo; o último elo está partido."""
    obs, d = [], np.array(dirc, float)
    d /= np.linalg.norm(d)
    lado = np.array([1.0, 0, 0])
    outro = np.cross(d, lado)
    for i in range(quantos):
        c = np.array(p0, float) + d * (a + i * (2 * a - 2.2 * r))
        w = lado if i % 2 else outro
        q = np.linspace(0, TAU, 65) if i < quantos - 1 else np.linspace(.95, TAU - .1, 56) - math.pi / 2
        pt = c + np.outer(np.cos(q) * a, d) + np.outer(np.sin(q) * b * (1 + .12 * np.cos(q) ** 2), w)
        obs.append(fio("elo", pt, r, mat, 14, ref=np.cross(d, w)))
    return obs


def fita(p, mat_hex=RUBRICA, larg=20):
    k = np.linspace(0, 1, 80)
    c = CubicSpline(np.linspace(0, 1, len(p)), np.array(p, float))(k)
    P = np.stack([c + np.array([1.0, 0, 0]) * w * larg / 2 + np.array([0, 1.0, 0]) * (1.6 * np.sin(k * 9)[:, None] * w) for w in np.linspace(-1, 1, 9)], 1)
    P[-10:, :, 2] += (np.abs(np.linspace(-1, 1, 9))[None] - 1) * np.linspace(0, -9, 10)[:, None]     # ponta em rabo de andorinha
    ob = grade_uv("fita", P, np.stack(np.meshgrid(k, np.linspace(0, 1, 9), indexing="ij"), -1), F.mat_fibra("fita", mat_hex, .7, .1, 700, .35, .0004, .4))
    return [ob]


def aberto(forma, tira=False):
    f, m = LIVRO[forma], materiais_livro()
    (dx, dz), (bx, bz) = f["dobra"], f["beira"]
    comp = math.hypot(bx - dx, bz - dz)
    ex, ez = (bx - dx) / comp, (bz - dz) / comp
    obs = []
    for s in (1, -1):
        obs += tabua(Quadro((s * dx, 0, dz), (s * ex, 0, ez), (0, 1, 0), (-s * ez, 0, ex)), forma, comp, m)
    H = f["H"] / 2
    sag = dz                                                                 # lombada: arco de uma dobra à outra, a passar em z 0
    R = (dx ** 2 + sag ** 2) / (2 * sag)
    am = math.asin(min(dx / R, 1)) if sag < R else math.pi - math.asin(dx / R)
    a = np.linspace(-am, am, 40)
    ring = np.concatenate([np.stack([R * np.sin(a), R - R * np.cos(a)], 1), np.stack([(R - 5) * np.sin(a[::-1]), R - (R - 5) * np.cos(a[::-1])], 1)])
    ys = np.linspace(-H, H, 30)
    P = np.stack([np.broadcast_to(ring[None, :, 0], (30, 80)), np.broadcast_to(ys[:, None], (30, 80)), np.broadcast_to(ring[None, :, 1], (30, 80))], -1)
    obs.append(tubo("lombada", P, m["capa"], 40))
    for yy in np.array([-.72, -.25, .25, .72]) * H:
        obs.append(fio("nervo", np.stack([R * np.sin(a), 0 * a + yy, R - R * np.cos(a)], 1), 4, m["capa"], ref=(0, 1.0, 0)))
    obs += folhas(forma)
    for yy in f["fechos"]:                                                   # lingueta solta na beira direita
        k = np.linspace(0, 1, 30)
        x0, z0 = bx + 6 * ex, bz + 7
        c = np.stack([x0 + 34 * np.sin(k * 1.35) / math.sin(1.35), 0 * k + yy, z0 + 3 * k - 26 * k ** 2.2], 1)
        w = np.interp(k, (0, .75, .9, 1), (11, 11, 12.5, 7))
        sec = np.stack([np.stack([np.array([1.6, 1.6, -1.6, -1.6]), np.array([-1, 1, 1, -1.0]) * q], -1) for q in w])
        obs.append(tubo("fecho", varre(c, sec, np.broadcast_to(np.array([0, 0, 1.0]), c.shape)), m["metal"], 40))
        obs.append(fio("dobradica", np.stack([0 * k + x0, yy - 14 + 28 * k, 0 * k + z0], 1), 4.2, m["metal"]))
    obs += elos((0, H + 4, 9), f["elos"], m["metal"], (0, .25, -1))
    if f["fita"]:
        yf = -f["folha"] / 2
        obs += fita([(16, yf + 14, 56), (16, yf - 1, 57), (17, yf - 13, 50), (18, yf - 17, 20), (15, yf - 13, -20), (18, yf - 15, -66)])
    if tira:
        k = np.linspace(-1, 1, 60)
        c = np.stack([62 * k, 0 * k + tira[0], 36 - tira[1] * (1 - abs(k) ** 2.6)], 1)
        sec = np.array([(1.6, -20), (1.6, 20), (-1.6, 20), (-1.6, -20)], float)
        obs.append(tubo("tira", varre(c, np.broadcast_to(sec, (60, 4, 2)), np.broadcast_to(np.array([0, 0, 1.0]), c.shape)), m["capa"], 40))
    return obs


def sinal(q, m_luz):
    """O sinal da capa do livro dele, já aprovado: Ø 74, o mesmo do props.py."""
    R, x0, y0 = 37, 90, 15
    a = np.linspace(0, TAU, 73)
    ls = [(R * np.cos(a), R * np.sin(a)), ((-R, R), (0, 0)), ((0, 0), (-R, R)), ((-21, 0, 21), (24, -26, 24)),
          (18.5 * np.cos(np.radians(np.arange(45, 316, 6))), 18.5 * np.sin(np.radians(np.arange(45, 316, 6))))]
    obs = []
    for u, v in ls:
        u, v = np.array(u, float), np.array(v, float)
        for i in ([slice(None)] if len(u) > 3 else [slice(j, j + 2) for j in range(len(u) - 1)]):
            p = np.stack([x0 + u[i], y0 + v[i], 0 * u[i] - .4], 1)
            if len(p) == 2:
                p = p[0] + (p[1] - p[0]) * np.linspace(0, 1, 8)[:, None]
            obs.append(fio("sinal", q(p), 1.7, m_luz, 8, ref=q.M[2]))
    return obs


def fechado(forma):
    """O mesmo livro fechado, em pé: lombada em -x, capa para -y."""
    f, m = LIVRO[forma], materiais_livro()
    W, H, E = f["L"], f["H"], f["E"]
    x0 = -W / 2 + 10
    comp = W / 2 - x0
    capa = Quadro((x0, -E / 2, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    obs = tabua(capa, forma, comp, m, True) + tabua(Quadro((x0, E / 2, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), forma, comp, m)
    a = np.linspace(math.pi / 2, 3 * math.pi / 2, 40)
    pf = np.concatenate([np.stack([x0 + 1 + 17 * np.cos(a), E / 2 * np.sin(a)], 1), [(x0 + 5, -E / 2), (x0 + 5, E / 2)]])
    zs = np.linspace(-H / 2, H / 2, 24)
    P = np.stack([np.broadcast_to(pf[None, :, 0], (24, 42)), np.broadcast_to(pf[None, :, 1], (24, 42)), np.broadcast_to(zs[:, None], (24, 42))], -1)
    obs.append(tubo("lombada", P, m["capa"], 40))
    for z in np.array([-.36, -.12, .12, .36]) * H:
        obs.append(fio("nervo", np.stack([x0 + 1 + 18 * np.cos(a), E / 2 * np.sin(a), 0 * a + z], 1), 4.5, m["capa"]))
    corte, hz, ym, xf = mat_beira(), f["folha"] / 2, E / 2 - f["tab"], W / 2 - 7
    v = np.linspace(-1, 1, 24)
    fx = xf - 6 * (1 - v ** 2)
    zz = np.linspace(-hz, hz, 30)
    P = np.stack([np.broadcast_to(fx[None], (30, 24)), np.broadcast_to(ym * v[None], (30, 24)), np.broadcast_to(zz[:, None], (30, 24))], -1)
    obs.append(grade_uv("corte", P, np.stack(np.meshgrid(np.linspace(0, 1, 30), (v + 1) / 2, indexing="ij"), -1), corte))
    for s in (-1, 1):
        k = np.linspace(0, 1, 30)
        P = np.stack([x0 + k[:, None] * (fx - x0)[None], np.broadcast_to(ym * v[None], (30, 24)), np.full((30, 24), s * hz)], -1)
        obs.append(grade_uv("corte", P, np.stack(np.meshgrid(k, (v + 1) / 2, indexing="ij"), -1), corte))
    for z in f["fechos"]:
        g, e = W / 2 + 11, E / 2 + 5
        c = CubicSpline(np.linspace(0, 1, 9), [(W / 2 - 44, e, z), (W / 2 - 10, e, z), (g - 4, e - 1, z), (g, e - 10, z), (g + 1, 0, z), (g, -e + 10, z), (g - 4, -e + 1, z), (W / 2 - 10, -e, z), (W / 2 - 44, -e, z)])(np.linspace(0, 1, 90))
        cen = c - np.array([W / 2 - 40, 0, z])
        sec = np.array([(1.8, -11), (1.8, 11), (-1.8, 11), (-1.8, -11)], float)
        obs.append(tubo("fecho", varre(c, np.broadcast_to(sec, (90, 4, 2)), cen), m["metal"], 40))
        obs.append(placa("trinco", capa, [(comp - 36 + a_, z + b_) for a_, b_ in ((-16, -9), (-9, -16), (9, -16), (14, -9), (14, 9), (9, 16), (-9, 16), (-16, 9))], -8.5, -3, m["metal"], 1.5))
        obs.append(cravo(capa, comp - 37, z, -8.5, 6.5, m["metal"], -1))
    if forma == "A":
        luz = GRIMORIO["luz"]
        ml, b, _, _ = F._mat("sinal")
        b.inputs["Base Color"].default_value = F._rgba("#8FA79A" if APAGADA else luz[0], .5)
        if not APAGADA:
            b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = F._rgba(luz[0]), .75
        obs += sinal(capa, ml)
        obs += fita([(40, 0, -hz + 8), (40, -4, -hz - 6), (41, -8, -hz - 34), (39, -6, -hz - 62)])
    else:                                                                    # bossa no meio e quatro pregos: livro de igreja, sem sinal
        r = np.array([44, 44, 41, 36, 33, 31, 26, 18, 9, 1.0])
        t = np.array([1, -3, -5, -4.5, -5, -9, -14, -18, -20, -20.5])
        b = np.arange(72) * TAU / 72
        P = np.stack([comp / 2 + r[:, None] * np.cos(b), r[:, None] * np.sin(b), np.broadcast_to(t[:, None], (10, 72))], -1)
        obs.append(tubo("bossa", capa(P.reshape(-1, 3)).reshape(P.shape), m["friso"], 50))
        for k in range(8):
            obs.append(cravo(capa, comp / 2 + 38.5 * math.cos(k * TAU / 8 + .39), 38.5 * math.sin(k * TAU / 8 + .39), -4.6, 2.6, m["metal"], -1))
    obs += elos((x0 - 24, -8, H / 2 - 2), f["elos"], m["metal"], (-.10, 0, -1))
    return obs


# ==========================================================================
# A pose do Grimório: idle_light com o livro na esquerda e a direita a mandar
# ==========================================================================
P_ = "mixamorig:"


def _gira(pb, R, arm):
    """Roda o osso (e os filhos) por R, em volta da cabeça dele, no espaço da armadura."""
    M = pb.matrix.copy()
    c = M.translation.copy()
    pb.matrix = Matrix.Translation(c) @ R.to_4x4() @ Matrix.Translation(-c) @ M
    bpy.context.view_layer.update()


def _braco(arm, lado, alvo, cotovelo):
    """Dois ossos até ao punho `alvo` (m, no mundo), com o cotovelo para `cotovelo`."""
    W = arm.matrix_world.inverted()
    br, an, mao = (arm.pose.bones[P_ + lado + x] for x in ("Arm", "ForeArm", "Hand"))
    A, C = br.head.copy(), W @ Vector(alvo)
    a, b = (an.head - A).length, (mao.head - an.head).length
    d = (C - A)
    dist = min(d.length, (a + b) * .995)
    d.normalize()
    h = W.to_3x3() @ Vector(cotovelo)
    h = (h - d * h.dot(d)).normalized()
    c = (a * a + dist * dist - b * b) / (2 * a * dist)
    E = A + d * a * c + h * a * math.sqrt(max(1 - c * c, 0))
    _gira(br, (an.head - A).rotation_difference(E - A).to_matrix(), arm)
    _gira(an, (mao.head - an.head).rotation_difference(A + d * dist - an.head).to_matrix(), arm)


def _mao(arm, lado, dedos, palma, parte=.55):
    """Orienta a mão: para onde vão os dedos e para onde olha a palma (mundo). Metade da torção vai no antebraço."""
    W = arm.matrix_world.to_3x3().inverted()
    pb = arm.pose.bones
    mao = pb[P_ + lado + "Hand"]
    f = (pb[P_ + lado + "HandMiddle1"].head - mao.head).normalized()
    t = pb[P_ + lado + "HandIndex1"].head - pb[P_ + lado + "HandPinky1"].head
    n = f.cross(t).normalized() * (1 if lado == "Left" else -1)              # para fora da palma
    f2 = (W @ Vector(dedos)).normalized()
    n2 = W @ Vector(palma)
    n2 = (n2 - f2 * n2.dot(f2)).normalized()
    A = Matrix((f, n, f.cross(n))).transposed()
    B = Matrix((f2, n2, f2.cross(n2))).transposed()
    R = (B @ A.transposed()).to_quaternion()
    an = pb[P_ + lado + "ForeArm"]
    e = (mao.head - an.head).normalized()
    tor = 2 * math.atan2(Vector((R.x, R.y, R.z)).dot(e), R.w)
    tor = (tor + math.pi) % TAU - math.pi
    from mathutils import Quaternion
    _gira(an, Quaternion(e, tor * parte).to_matrix(), arm)
    f = (pb[P_ + lado + "HandMiddle1"].head - mao.head).normalized()
    t = pb[P_ + lado + "HandIndex1"].head - pb[P_ + lado + "HandPinky1"].head
    n = f.cross(t).normalized() * (1 if lado == "Left" else -1)
    A = Matrix((f, n, f.cross(n))).transposed()
    _gira(mao, B @ A.transposed(), arm)
    return math.degrees(tor)


def _dedos(arm, lado, curva, abre):
    """Cada dedo: direito em leque (`abre`, graus) e depois dobrado para a palma (`curva`, graus por falange)."""
    from mathutils import Quaternion
    pb = arm.pose.bones
    mao = pb[P_ + lado + "Hand"]
    f = (pb[P_ + lado + "HandMiddle1"].head - mao.head).normalized()
    t = pb[P_ + lado + "HandIndex1"].head - pb[P_ + lado + "HandPinky1"].head
    n = f.cross(t).normalized() * (1 if lado == "Left" else -1)
    t = (t - f * t.dot(f)).normalized()
    for dedo in ("Index", "Middle", "Ring", "Pinky"):
        ang = math.radians(abre[dedo])
        d = f * math.cos(ang) + t * math.sin(ang)
        eixo = d.cross(n).normalized()
        for i in (1, 2, 3):
            b = pb[P_ + lado + f"Hand{dedo}{i}"]
            alvo = Quaternion(eixo, math.radians(sum(curva[dedo][:i]))) @ d
            prox = arm.pose.bones.get(P_ + lado + f"Hand{dedo}{i + 1}")
            v = (prox.head if prox else b.tail) - b.head
            _gira(b, v.rotation_difference(alvo).to_matrix(), arm)
    return f, t, n


def _polegar(arm, lado, direcoes):
    pb = arm.pose.bones
    W = arm.matrix_world.to_3x3().inverted()
    for i, d in enumerate(direcoes, 1):
        b = pb[P_ + lado + f"HandThumb{i}"]
        prox = pb.get(P_ + lado + f"HandThumb{i + 1}")
        _gira(b, ((prox.head if prox else b.tail) - b.head).rotation_difference(W @ Vector(d)).to_matrix(), arm)


def segurar_livro(arm, forma):
    """Esquerda por baixo da lombada, polegar na dobra; direita aberta, à frente, palma para quem manda. Devolve onde fica o livro."""
    f = LIVRO[forma]
    palma = Vector(f["palma"])
    base = {b.name: b.matrix_basis.copy() for b in arm.pose.bones}           # solta a pose da ação: senão ela volta a cada render
    arm.animation_data.action = None
    for b in arm.pose.bones:
        b.matrix_basis = base[b.name]
    bpy.context.view_layer.update()
    terco = arm.pose.bones["sec_rosario_1"]
    cai = terco.matrix.to_3x3()
    _braco(arm, "Left", f["punho"], (.45, .50, -1))
    _mao(arm, "Left", (-.10, -.97, .20), (0, .2, .98))
    _dedos(arm, "Left", dict(Index=(8, 12, 10), Middle=(4, 10, 10), Ring=(6, 12, 12), Pinky=(10, 16, 14)), dict(Index=16, Middle=4, Ring=-9, Pinky=-22))
    terco.matrix = Matrix.Translation(Vector(f["punho"]) + Vector((0, .012, -.030))) @ cai.to_4x4()      # o terço cai do pulso, a prumo
    bpy.context.view_layer.update()
    _braco(arm, "Right", (-.50, -.42, 1.23), (-.5, .5, -.6))
    _mao(arm, "Right", (-.55, -.80, .22), (.10, -.30, -.95))
    _dedos(arm, "Right", dict(Index=(-6, 8, 8), Middle=(4, 14, 12), Ring=(10, 20, 14), Pinky=(6, 18, 14)), dict(Index=17, Middle=3, Ring=-11, Pinky=-28))
    _polegar(arm, "Right", [(.75, -.62, .10), (.62, -.78, .05), (.45, -.88, -.10)])
    a = math.radians(12)
    return palma, Matrix(((-1, 0, 0), (0, -math.cos(a), math.sin(a)), (0, math.sin(a), math.cos(a)))).to_4x4()


def sem_livro(malhas):
    """Tira do corpo o livro da cintura, a corrente e a fita; ficam as argolas do cinto."""
    import bmesh
    for ob in malhas:
        g = {ob.vertex_groups[n].index for n in ("sec_livro", "sec_corrente_1", "sec_corrente_2", "sec_fita_1") if n in ob.vertex_groups}
        if not g:
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        dl = bm.verts.layers.deform.active
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if any(v[dl].get(i, 0) > .01 for i in g)], context="VERTS")
        bm.to_mesh(ob.data)
        bm.free()


def ver_livros(a):
    for forma in a.formas:
        F.cena(a)
        F._ceu(F.CEU)
        aberto(forma)
        alvo = Vector((0, 0, .060))
        luzes_do_livro(alvo)
        F._camera(alvo + Vector((.55, -2.0, 2.05)), alvo, escala=.655)
        F._render(a, fim(f"livro_{forma}"), 1000, 760, a.escala)
        F.cena(a)
        F._ceu(F.CEU)
        fechado(forma)
        luzes_da_mesa(Vector((0, 0, 0)))
        F._camera(Vector((1.15, -2.0, .75)), Vector((0, 0, 0)), escala=.46)
        F._render(a, fim(f"livro_fechado_{forma}"), 520, 640, a.escala)


def luzes_do_livro(alvo, k=1.0):
    p = Vector(alvo)
    F._luz("janela", p + Vector((-1.4, .7, 1.3)), p, 17 * k, (.8, 1.2), (1, .96, .90))
    F._luz("frente", p + Vector((.5, -1.5, 1.5)), p, 11 * k, (1.2, .8), (.86, .92, 1))
    F._luz("recorte", p + Vector((1.2, 1.1, .7)), p, 16 * k, (.4, 1.2), (.72, .84, 1))


def corpo_grimorio(a):
    for forma in a.formas:
        F.cena(a, "chão")
        arm, malhas = F.vestir(a.kit)
        acao(arm, "idle_light-loop")
        if forma == "A":
            sem_livro(malhas)
        palma, R = segurar_livro(arm, forma)
        obs = aberto(forma, (-LIVRO[forma]["avanco"], 78) if forma == "B" else False)
        M = Matrix.Translation(palma) @ R @ Matrix.Translation((0, LIVRO[forma]["avanco"] / 1000, 0))
        for o in obs:
            o.matrix_world = M @ o.matrix_world
        chao_e_ceu()
        if a.so == "pega":                                                   # de perto, só para conferir a mão
            F._luz("chave", (-2, -3, 4), (.2, -.4, 1.1), 200, (1.6, 1.6))
            for i, d in enumerate(((.5, -1.6, .3), (1.6, .3, .6), (.2, 1.0, 1.6), (-1.5, -1.0, .5))):
                F._camera(palma + Vector(d) * 2, palma, escala=.75)
                F._render(a, f"pega_{forma}_{i}", 500, 440, a.escala)
            F._camera(Vector((-.45, -.4, 1.25)) + Vector((-.3, -2, 1.8)), Vector((-.45, -.4, 1.25)), escala=.75)
            F._render(a, f"pega_{forma}_4", 500, 440, a.escala)
            continue
        fotos_do_corpo(a, f"livro_mao_{forma}", a.vistas)


# ==========================================================================
# Pranchas
# ==========================================================================
CENTRO = 1000


def _texto(d, x, y, t, tam, forte=True, cor=F.CLARO):
    d.text((x, y), t, cor, F._letra(tam, forte), anchor="ma")


def _tracos(tela, linhas, cor, larg=4, fino=.75):
    """Traço leve do efeito do jogo, com um pouco de halo. `linhas` = listas de pontos em pixels da prancha."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    pts = np.concatenate([np.array(q, float) for q in linhas])
    x0, y0 = (pts.min(0) - 50).astype(int)
    x1, y1 = (pts.max(0) + 50).astype(int)
    k = 3
    m = Image.new("L", ((x1 - x0) * k, (y1 - y0) * k), 0)
    d = ImageDraw.Draw(m)
    for q in linhas:
        d.line([((x - x0) * k, (y - y0) * k) for x, y in q], 255, int(larg * k), joint="curve")
    m = m.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    h = m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(int(v * 1.1), 255))
    m = ImageChops.lighter(m.point(lambda v: int(v * fino)), h.point(lambda v: int(v * .6)))
    tela.paste(Image.new("RGB", m.size, cor), (int(x0), int(y0)), m)


def _na_mao(t, d, a, arma, x, y, leg=True):
    """Duas vinhetas a 42 graus de uma forma: frente e costas."""
    for j, (v, nome) in enumerate((("frente", "de frente"), ("costas", "de costas"))):
        F._cola(t, F._abre(a, f"{arma}_{v}", 484, 620, brilho=.55), x + 10 + j * 494, y)
        _texto(d, x + 252 + j * 494, y + 630, nome, 50, False)


def _no_jogo(t, d, a, nome, y):
    _texto(d, CENTRO, y, "No tamanho do jogo", 54)
    for i, forma in enumerate("AB"):
        x = i * 1000
        d.text((x + 215, y + 185), forma, F.CLARO, F._letra(80), anchor="mm")
        for j, v in enumerate(("frente", "costas")):
            F._cola(t, F._abre(a, f"{nome}_{forma}_{v}_jogo", 164, 210), x + 300 + j * 200, y + 80)


def prancha_varinha(a):
    from PIL import ImageDraw
    t = F._fundo(2000, 3130)
    d = ImageDraw.Draw(t)
    for i, (forma, nome, jeito) in enumerate((("A", "A. Osso torcido", "dois ossos em volta de uma luz"), ("B", "B. Garra", "três garras num vidro aceso"))):
        x = i * 1000
        _texto(d, x + 500, 40, nome, 80)
        _texto(d, x + 500, 134, jeito, 62, False, F.CINZA)
        F._cola(t, F._abre(a, f"varinha_{forma}", 560, 1640, brilho=.45), x + 0, 230)
        X, Y = x + 500, 700
        im = F._abre(a, f"varinha_perto_{forma}", 480, 640, brilho=.45)
        F._cola(t, im, X, Y)
        d.rounded_rectangle((X, Y, X + 480, Y + 640), 14, outline=F.LINHA, width=3)
        _texto(d, X + 240, Y + 656, "A ponta, de perto", 46, False, F.CINZA)
        _texto(d, x + 500, 1920, f"{forma} na mão do Venâncio", 54)
        _na_mao(t, d, a, f"varinha_mao_{forma}", x, 2000)
    _no_jogo(t, d, a, "varinha_mao", 2760)
    d.line((1000, 40, 1000, 2720), F.LINHA, 3)
    t.save(AQUI / "varinha_1_formas.png", optimize=True)


def _lasca(cx, cy, w, h, giro):
    """Caco de vidro em traço: contorno e uma aresta."""
    p = np.array([(-.2, -1), (.55, -.45), (.5, .35), (.05, 1), (-.5, .4), (-.6, -.4), (-.2, -1)]) * (w / 2, h / 2)
    q = np.array([(-.2, -1), (.02, -.1), (.05, 1)]) * (w / 2, h / 2)
    c, s = math.cos(giro), math.sin(giro)
    R = np.array([(c, s), (-s, c)])
    return [(p @ R + (cx, cy)).tolist(), (q @ R + (cx, cy)).tolist()]


def prancha_niveis_varinha(a):
    from PIL import ImageDraw
    cel, larg = 1150, 666
    t = F._fundo(2000, 2 * cel + 200)
    d = ImageDraw.Draw(t)
    for n, nome in NOMES.items():
        i, j = (n - 1) % 3, (n - 1) // 3
        x, y = int(i * larg), 40 + j * (cel + 140)
        F._cola(t, F._abre(a, f"varinha_nivel_{n}", 640, 1000, brilho=1 if n > 4 else .45), x + 13, y)
        cx, px = x + 13 + 320, 1000 / 470                                    # pixels por mm
        cy = lambda z: y + 500 - (z - 255) * px * .994                       # noqa: E731
        if n == 5:
            _tracos(t, _lasca(cx + 4, cy(492), 40, 62, .25), VERDE, 4)
        if n == 6:
            _tracos(t, _lasca(cx - 205, cy(395), 42, 66, -.35) + _lasca(cx + 208, cy(350), 42, 66, .3) + _lasca(cx + 95, cy(478), 38, 58, .7), ROXO, 4)
            k = np.linspace(0, 1, 40)
            _tracos(t, [np.stack([cx + 205 * np.cos(q0 + k * dq), cy(368) + 62 * np.sin(q0 + k * dq)], 1).tolist() for q0, dq in ((.18, .52), (math.pi - .70, .52))], ROXO, 2.5, .55)
        if n > 4:
            _texto(d, x + 333, y - 124, "efeito do jogo", 46, False, F.CINZA)
        _texto(d, x + 333, y + 1016, f"{n}. {nome}", 76)
    d.line((40, 26 + cel, 1960, 26 + cel), F.LINHA, 3)
    for i in (1, 2):
        d.line((i * larg, 40, i * larg, 170 + 2 * cel), F.LINHA, 3)
    t.save(AQUI / "varinha_2_niveis.png", optimize=True)


def prancha_grimorio(a):
    from PIL import ImageDraw
    t = F._fundo(2000, 2820)
    d = ImageDraw.Draw(t)
    for i, (forma, nome, jeito) in enumerate((("A", "A. Livro dos nomes", "o da cintura, aberto na mão"), ("B", "B. Livro proibido", "um segundo livro, maior"))):
        x = i * 1000
        _texto(d, x + 500, 40, nome, 80)
        _texto(d, x + 500, 134, jeito, 62, False, F.CINZA)
        F._cola(t, F._abre(a, f"livro_{forma}", 1000, 760, brilho=.45), x, 210)
        F._cola(t, F._abre(a, f"livro_fechado_{forma}", 480, 590, brilho=.3), x + 110, 930)
        d.text((x + 610, 1215), "fechado", F.CINZA, F._letra(54, False), anchor="lm")
        _texto(d, x + 500, 1580, f"{forma} na mão do Venâncio", 54)
        _na_mao(t, d, a, f"livro_mao_{forma}", x, 1660)
    _no_jogo(t, d, a, "livro_mao", 2420)
    d.line((1000, 40, 1000, 2380), F.LINHA, 3)
    t.save(AQUI / "grimorio_1_formas.png", optimize=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--trab", type=pathlib.Path, required=True)
    ap.add_argument("--arma", default="", help="varinha ou grimorio; vazio faz as duas")
    ap.add_argument("--so", default="", help="só uma parte: inteira, corpo, jogo, niveis ou montar")
    ap.add_argument("--formas", default="AB")
    ap.add_argument("--nivel", type=int, default=2, help="nível das formas grandes")
    ap.add_argument("--niveis", type=lambda s: [int(x) for x in s], default=[1, 2, 3, 4, 5, 6])
    ap.add_argument("--kit", type=int, default=3)
    ap.add_argument("--vistas", type=lambda s: [(f"v{x}" if x not in ("0", "180") else {"0": "frente", "180": "costas"}[x], float(x)) for x in s.split(",")],
                    default=[("frente", 0), ("costas", 180)])
    ap.add_argument("--amostras", type=int, default=96)
    ap.add_argument("--escala", type=float, default=1.0)
    ap.add_argument("--apagada", action="store_true")
    a_ = ap.parse_args()
    APAGADA = a_.apagada
    a_.trab = a_.trab.resolve()
    a_.trab.mkdir(parents=True, exist_ok=True)
    if a_.arma in ("", "varinha"):
        if a_.so in ("", "inteira", "perto"):
            ver_varinhas(a_)
        if a_.so in ("", "corpo", "jogo"):
            corpo_varinha(a_)
        if a_.so in ("", "niveis"):
            niveis_varinha(a_)
        if a_.so in ("", "montar") and not APAGADA:
            prancha_varinha(a_)
            prancha_niveis_varinha(a_)
    if a_.arma in ("", "grimorio"):
        if a_.so in ("", "inteira"):
            ver_livros(a_)
        if a_.so in ("", "corpo", "jogo", "pega"):
            corpo_grimorio(a_)
        if a_.so in ("", "montar") and not APAGADA:
            prancha_grimorio(a_)
