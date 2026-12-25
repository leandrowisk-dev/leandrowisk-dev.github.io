"""Prancha de conceito do frasco da poção de vida: duas formas (A, B). Só imagem: nada daqui vai para o jogo.

  python3 conceitos/frasco.py --trab <pasta de rascunho> [--so inteira|corpo|icone|montar] [--formas AB] [--amostras 96] [--escala 1]

A. Frasco de bojo: redondo, assente num ninho de ferro. B. Ampola: comprida, presa em quatro dedos de osso. As duas com rolha lacrada a cera.
Osso, metal, couro, luzes, câmera e pose do braço são os da foice.py e da varinha_grimorio.py. Medidas em mm, z 0 no fundo do vidro.
O vermelho aceso (ENCARNADO) só existe na poção: o verde-água é a magia dele, e os dois não se confundem num botão.
"""
import argparse
import math
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import varinha_grimorio as V  # noqa: E402

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
from scipy.interpolate import CubicSpline, PchipInterpolator  # noqa: E402

F, sd, TAU = V.F, V.sd, V.TAU
ENCARNADO, MIOLO, FUNDO = "#FF1212", "#FF5236", "#520306"
CERA, CORTICA, COURO = "#D8C391", "#8A6238", "#4A352A"
OSSO = "#DCCFAC"                                                              # o osso da paleta, limpo e polido
FERRO, QUINA = "#5A5F66", "#A4A9AF"

# contorno do vidro por fora (raio, z), nível do líquido, e onde fica a argola de pendurar
FORMAS = {
    "A": dict(vidro=((1, 0), (16, .5), (27, 5), (39, 17), (46.5, 34), (48, 48), (45, 64), (36, 80), (23, 92), (17, 100), (15.5, 110), (16, 117), (20, 120), (20.5, 123), (18, 125)),
              nivel=77, colar=(101, 110), alto=146),
    "B": dict(vidro=((1, 0), (6, 1.5), (12, 11), (17.5, 30), (21.5, 60), (22, 88), (19.5, 116), (13.5, 137), (10.5, 150), (10.5, 160), (14, 163), (14.3, 166), (12, 168)),
              nivel=126, colar=(146, 155), alto=190),
}


# ==========================================================================
# Materiais
# ==========================================================================
def mat_liquido():
    """Preparado vermelho, aceso por dentro: miolo alaranjado, borda funda, fios que rodam e bolhas miúdas."""
    m, b, no, nt = F._mat("liquido")
    co = no("ShaderNodeTexCoord").outputs["Object"]
    w = no("ShaderNodeTexNoise", {"Vector": co, "Scale": 30, "Detail": 4, "Distortion": 2.4})
    k = no("ShaderNodeMapRange", {"Value": w.outputs[0], "From Min": .34, "From Max": .66, "To Min": .42, "To Max": 1.15}).outputs[0]
    fc = no("ShaderNodeLayerWeight", {"Blend": .5}).outputs["Facing"]
    dentro = no("ShaderNodeMapRange", {"Value": fc, "From Max": .88, "To Min": 1.25, "To Max": .16}).outputs[0]
    f = no("ShaderNodeMath", {0: k, 1: dentro}, operation="MULTIPLY").outputs[0]
    vo = no("ShaderNodeTexVoronoi", {"Vector": co, "Scale": 105})
    bolha = no("ShaderNodeMapRange", {"Value": vo.outputs["Distance"], "From Min": .16, "From Max": .10}).outputs[0]
    sorte = no("ShaderNodeMath", {0: no("ShaderNodeSeparateColor", {"Color": vo.outputs["Color"]}).outputs[0], 1: .72}, operation="GREATER_THAN").outputs[0]
    bolha = no("ShaderNodeMath", {0: bolha, 1: sorte}, operation="MULTIPLY").outputs[0]
    q = no("ShaderNodeMapRange", {"Value": f, "From Min": .75, "From Max": 1.40, "To Max": .85}).outputs[0]
    cor = no("ShaderNodeMixRGB", {"Fac": q, "Color1": F._rgba(ENCARNADO), "Color2": F._rgba(MIOLO)}).outputs[0]
    cor = no("ShaderNodeMixRGB", {"Fac": no("ShaderNodeMath", {0: bolha, 1: .7}, operation="MULTIPLY").outputs[0], "Color1": cor, "Color2": F._rgba("#FFD9A0")}).outputs[0]
    b.inputs["Base Color"].default_value = F._rgba(FUNDO)
    b.inputs["Roughness"].default_value = .25
    b.inputs["Specular IOR Level"].default_value = .1
    nt.links.new(cor, b.inputs["Emission Color"])
    nt.links.new(no("ShaderNodeMath", {0: f, 1: 1.05}, operation="MULTIPLY").outputs[0], b.inputs["Emission Strength"])
    return m


def apaga(m):
    """Só para conferir a forma: tira a luz ao líquido."""
    e = m["liquido"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for k in list(e.links):
        m["liquido"].node_tree.links.remove(k)
    e.default_value = 0


def mat_casca():
    """Vidro fino: transparente de frente, reflexo que cresce para a borda."""
    m = bpy.data.materials.new("casca")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    fr = nt.nodes.new("ShaderNodeLayerWeight")
    fr.inputs["Blend"].default_value = .30
    fa = nt.nodes.new("ShaderNodeMapRange")
    fa.inputs["To Min"].default_value, fa.inputs["To Max"].default_value = .05, .72
    tr, gl, mx, sa = (nt.nodes.new(x) for x in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    tr.inputs[0].default_value = (.93, .92, .88, 1)
    gl.inputs["Color"].default_value = (.95, .97, 1, 1)
    gl.inputs["Roughness"].default_value = .07
    nt.links.new(fr.outputs["Fresnel"], fa.inputs[0])
    for a, c in ((fa.outputs[0], mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (gl.outputs[0], mx.inputs[2]), (mx.outputs[0], sa.inputs[0])):
        nt.links.new(a, c)
    return m


def mat_cera():
    m, b, no, nt = F._mat("cera")
    co = no("ShaderNodeTexCoord").outputs["Object"]
    r = no("ShaderNodeTexNoise", {"Vector": co, "Scale": 60, "Detail": 5})
    c = no("ShaderNodeMixRGB", {"Fac": r.outputs[0], "Color1": F._rgba(CERA, .55), "Color2": F._rgba(CERA, 1.15)})
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .42
    b.inputs["Subsurface Weight"].default_value = .25
    b.inputs["Subsurface Radius"].default_value = (.006, .003, .0015)
    nt.links.new(no("ShaderNodeBump", {"Height": r.outputs[0], "Strength": .35, "Distance": .0008}).outputs[0], b.inputs["Normal"])
    return m


def materiais():
    return dict(liquido=mat_liquido(), casca=mat_casca(), cera=mat_cera(), cortica=F.mat_fibra("cortica", CORTICA, .85, 1, 240, .7, .0014, .15),
                ferro=F.mat_metal("ferro", FERRO, .44, QUINA, .30, .65, .5), couro=F.mat_fibra("couro", COURO, .62, 1, 200, .45, .0009, .2))


# ==========================================================================
# Formas
# ==========================================================================
def torno(nome, perfil, mat, k=96, angulo=None):
    p = np.array(perfil, float)
    return V.tubo(nome, V.anel_z(np.repeat(p[:, :1], k, 1), p[:, 1:]), mat, angulo)


def contorno(forma, m=110):
    p = np.array(FORMAS[forma]["vidro"], float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return np.stack([PchipInterpolator(s, p[:, i])(np.linspace(0, s[-1], m)) for i in (0, 1)], 1)


def raio_em(forma, z):
    p = contorno(forma)
    return np.interp(z, p[:, 1], p[:, 0])


def argola(centro, R, r, mat, eixo):
    """Aro fechado de centro e eixo dados."""
    e = np.array(eixo, float)
    e /= np.linalg.norm(e)
    x = np.cross(e, [0, 0, 1.0] if abs(e[2]) < .9 else [1.0, 0, 0])
    x /= np.linalg.norm(x)
    y = np.cross(e, x)
    q = np.linspace(0, TAU, 49)
    return V.fio("aro", np.array(centro, float) + R * (np.cos(q)[:, None] * x + np.sin(q)[:, None] * y), r, mat, 12, ref=e)


def lacre(forma, m):
    """Rolha e cera: a rolha vê-se em cima, a cera sela a boca e escorre em pingos desiguais."""
    p = np.array(FORMAS[forma]["vidro"], float)
    zb, rb = p[-1, 1], p[-3, 0]
    rr = p[-1, 0] - 2.5
    alto = FORMAS[forma]["alto"]
    obs = [torno("rolha", [(rr * .9, zb - 16), (rr, zb), (rr * 1.16, alto - 2.4), (rr * 1.08, alto - .4), (rr * .8, alto)], m["cortica"], 48, 40)]
    k = 160
    a = np.arange(k) * TAU / k
    r = np.random.default_rng(3 if forma == "A" else 11)
    cai = 6.5 + 1.2 * np.sin(2 * a + 1) + 0 * a
    for c in np.arange(7) * TAU / 7 + r.uniform(-.25, .25, 7):
        cai = np.maximum(cai, 6.5 + r.uniform(3, 17 if forma == "A" else 13) * np.exp(-(np.angle(np.exp(1j * (a - c))) / (3.4 / rb)) ** 4))
    an = []
    for f, sai in ((0, 0), (.0, 2.2), (.25, 3.2), (.55, 2.9), (.85, 3.0), (.96, 2.3), (1.0, .2)):
        z = zb + 3 - f * (cai + 3)
        vid = np.maximum(raio_em(forma, z), np.where(z > zb - 5, rb, 0)) if f else np.full(k, rb - 3)
        an.append(np.stack([(vid + sai) * np.cos(a), (vid + sai) * np.sin(a), z + (2.0 if f == 0 else 0)], 1))
    an = [np.stack([(rr * 1.05) * np.cos(a), (rr * 1.05) * np.sin(a), 0 * a + zb + 6], 1)] + an
    an = CubicSpline(np.linspace(0, 1, len(an)), np.array(an))(np.linspace(0, 1, 40))
    obs.append(V.tubo("cera", an, m["cera"]))
    return obs


def vidro(forma, m, nivel=None):
    p = contorno(forma)
    niv = nivel or FORMAS[forma]["nivel"]
    d = p[p[:, 1] < niv]
    dentro = np.maximum(d[:, 0] - 2.4, .5)
    z = 2.4 + d[:, 1] * (niv - 2.4) / niv
    topo = dentro[-1]
    liq = [*zip(dentro, z), (topo + .9, niv + .7), (topo - 1.5, niv - .2), (topo * .5, niv - .4), (.5, niv - .4)]
    return [torno("liquido", liq, m["liquido"]), torno("casca", p, m["casca"])]


def colar(forma, m):
    z0, z1 = FORMAS[forma]["colar"]
    r = max(raio_em(forma, np.linspace(z0, z1, 9))) + .6
    obs = [torno("colar", [(r, z0 - 1), (r + 2.2, z0 - .6), (r + 3.4, z0 + 1), (r + 3.0, (z0 + z1) / 2), (r + 3.4, z1 - 1), (r + 2.2, z1 + .6), (r, z1 + 1)], m["ferro"], 96, 50)]
    zm = (z0 + z1) / 2
    obs.append(argola((0, r + 7.6, zm), 5.6, 1.9, m["ferro"], (1, 0, 0)))    # orelha de pendurar, do lado do corpo (+y)
    return obs


def ninho(m):
    """A: taça de ferro com quatro pontas que abraçam o bojo."""
    k = 240
    a = np.arange(k) * TAU / k
    ponta = np.abs(np.cos(2 * a)) ** 9
    sobe = 15 + 30 * ponta
    an = []
    for f, fora in ((0, 1.0), (.0, 3.4), (.35, 3.8), (.75, 3.6), (.95, 3.0), (1, 1.6), (1, .4), (.5, .4)):
        z = 1.5 + f * sobe
        an.append(np.stack([(raio_em("A", z) + fora) * np.cos(a), (raio_em("A", z) + fora) * np.sin(a), z - (2.5 if f == 0 else 0)], 1))
    obs = [V.tubo("ninho", np.array(an), m["ferro"], 50)]
    obs.append(torno("pe", [(14, -7), (23, -7), (25, -5.4), (24, -3.4), (21, -1), (24.5, 3), (31, 9), (30, 10)], m["ferro"], 96, 50))
    for i in range(4):
        b = i * TAU / 4
        z = 33.0
        R = raio_em("A", z) + 3.0
        f = np.linspace(0, math.pi / 2, 7)
        c, n = np.array([R * math.cos(b), R * math.sin(b), z]), np.array([math.cos(b), math.sin(b), -.30])
        n /= np.linalg.norm(n)
        x = np.array([-math.sin(b), math.cos(b), 0])
        y = np.cross(n, x)
        q = np.arange(18) * TAU / 18
        P = np.stack([c + n * 2.2 * math.sin(u) + 3.4 * math.cos(u) * (np.cos(q)[:, None] * x + np.sin(q)[:, None] * y) for u in f[:-1]] + [c + n * 2.2 + .05 * x * np.ones((18, 1))])
        obs.append(V.tubo("cravo", P, m["ferro"]))
    return obs


def garra(m):
    """B: quatro dedos de osso sobem de um coto de punho e fecham-se sobre a ampola. Nós nas juntas, ponta que assenta no vidro."""
    obs = []
    r_ = np.random.default_rng(6)
    for i, topo in enumerate((121, 108, 126, 114)):
        f = np.unique(np.r_[np.linspace(0, 1, 170), 1 - .06 * np.linspace(0, 1, 20) ** 2])
        j1, j2, j3 = .27, .56, .80                                           # as três juntas
        z = -3 + (topo + 3) * PchipInterpolator((0, .12, 1), (0, .07, 1))(f)
        fora = PchipInterpolator((0, .10, j1, .42, j2, .68, j3, .93, 1), (9, 20, 28.6, 28.4, 30.4, 29.2, 29.6, 25.6, 23.2))(f)
        g = PchipInterpolator((0, .10, .20, j1, .34, .42, .50, j2, .62, .69, .75, j3, .86, .94, 1), (13, 10.5, 10.5, 15.2, 10.6, 8.8, 9.8, 13.2, 9.2, 7.6, 8.4, 11.0, 8.0, 5.2, 1.4))(f)
        a = math.radians(45 + 90 * i) + .10 * np.sin(math.pi * f + i) + r_.uniform(-.06, .06)
        er = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        q = np.arange(48) * TAU / 48
        rq = np.broadcast_to(g[:, None] / 2, (len(f), 48)).copy()
        juntas = sum(np.exp(-((f - j) / .035) ** 2) for j in (j1, j2, j3))[:, None]
        rq *= 1 + juntas * (.10 * np.cos(2 * q) - .16 * np.exp(-(np.angle(np.exp(1j * q)) / .45) ** 2)) + .05 * np.cos(3 * q + i)
        P = V.varre(er * fora[:, None] + np.array([0, 0, 1.0]) * z[:, None], np.stack([rq * np.cos(q), rq * np.sin(q)], -1), er)
        t = V.Tela(P, 9)
        fs = np.interp(t.s, t.s_anel, f)
        jt = sum(np.exp(-((fs - j) / .030) ** 2) for j in (j1, j2, j3))
        V.osso(t, OSSO, .55, .4, np.clip(jt * .7, 0, 1), sem=20 + i, fenda=.15)
        t.cor *= (1 - .50 * sum(np.exp(-((fs - j - .045) / .010) ** 2) for j in (j1, j2, j3)))[:, None]         # a linha escura da junta
        t.cor *= (1 - .55 * sd(.90, 1, fs))[:, None]
        obs.append(V.tubo("dedo", P, V.mat_pintado(f"dedo_{i}", t.sai())))
    for i, lado in enumerate((-1, 1)):                                       # o coto: as duas cabeças do antebraço
        z = np.unique(np.r_[np.linspace(-24, 6, 60)])
        g = PchipInterpolator((-24, -22.6, -16, -8, 0, 6), (4, 12, 18, 15.5, 14, 13))(z)
        q = np.arange(48) * TAU / 48
        rq = g[:, None] / 2 * (1 + .08 * np.cos(2 * q + i) + sd(-9, -18, z)[:, None] * -.14 * np.exp(-(np.cos(q - .5) / .3) ** 2))
        c = np.stack([lado * (7.2 + 1.2 * sd(-6, -18, z)), 0 * z, z], 1)
        P = V.varre(c, np.stack([rq * np.cos(q), rq * np.sin(q)], -1), np.broadcast_to([1.0, 0, 0], c.shape))
        t = V.Tela(P, 9)
        V.osso(t, OSSO, .55, .5, .6 * sd(12, 4, t.s), sem=26 + i, fenda=.15)
        obs.append(V.tubo("coto", P, V.mat_pintado(f"coto_{i}", t.sai())))
    obs.append(torno("cinta", [(12, -9), (17.6, -8.6), (18.6, -7), (18.0, -3), (18.6, 1), (17.6, 2.6), (12, 3)], m["ferro"], 96, 50))
    return obs


def penduro(forma, m):
    """Cordão de couro no gargalo com um ossinho atado: o lado de coisa feita à mão."""
    z0 = FORMAS[forma]["colar"][0] - 3.5
    r = raio_em(forma, z0) + 1.6
    q = np.linspace(0, 2 * TAU, 160)
    obs = [V.fio("cordao", np.stack([(r + .3) * np.cos(q), (r + .3) * np.sin(q), z0 - 3.4 * q / q[-1] + 1.2], 1), 1.6, m["couro"], 10)]
    b = math.radians(-62)
    lado = np.array([math.cos(b), math.sin(b), 0])
    z = np.linspace(z0 - 2, z0 - 30, 30)
    p = lado * (raio_em(forma, z) + 3.4)[:, None] + np.array([0, 0, 1.0]) * z[:, None]
    obs.append(V.fio("cordao", p, 1.3, m["couro"], 10, ref=tuple(lado)))
    k = np.linspace(0, 1, 44)
    zz = z0 - 27 - 24 * k
    c = lado * (raio_em(forma, zz) + 6.2)[:, None] + np.array([0, 0, 1.0]) * zz[:, None]
    g = PchipInterpolator((0, .05, .16, .32, .6, .82, .95, 1), (1, 3.8, 4.8, 3.0, 2.5, 4.0, 3.4, 1))(k)
    qq = np.arange(28) * TAU / 28
    P = V.varre(c, np.stack([g[:, None] * np.cos(qq) * .85, g[:, None] * np.sin(qq) * (1 + .15 * np.cos(2 * qq))], -1), np.broadcast_to(lado, c.shape))
    t = V.Tela(P, 12)
    t.z = t.s
    V.osso(t, OSSO, .6, .7, None, sem=30, fenda=.5)
    obs.append(V.tubo("ossinho", P, V.mat_pintado("ossinho", t.sai())))
    return obs


def frasco(forma, nivel=None):
    m = materiais()
    obs = vidro(forma, m, nivel) + lacre(forma, m) + colar(forma, m)
    obs += ninho(m) + penduro(forma, m) if forma == "A" else garra(m)
    return obs, m


# ==========================================================================
# Cenas
# ==========================================================================
def ver_formas(a):
    for forma in a.formas:
        F.cena(a)
        F._ceu(F.CEU)
        m = frasco(forma)[1]
        if a.apagada:
            apaga(m)
        alvo = Vector((0, 0, .076 if forma == "A" else .085))
        V.luzes_da_mesa(alvo, .72)
        az = math.radians(20 if forma == "A" else 0)
        F._camera(alvo + Vector((math.sin(az) * 3, -math.cos(az) * 3, .75)), alvo, escala=.235)
        F._render(a, f"frasco_{forma}" + "_apagado" * a.apagada, 1000, 1080, a.escala)
        if a.so in ("", "icone"):
            # o ícone: o mesmo frasco, tombado e cheio até ao gargalo, a encher o círculo
            F.cena(a)
            F._ceu(F.CEU)
            frasco(forma, 97 if forma == "A" else 143)
            V.luzes_da_mesa(alvo, .72)
            for o in bpy.data.objects:
                if o.type == "MESH":
                    o.matrix_world = Matrix.Translation(alvo) @ Matrix.Rotation(math.radians(20 if forma == "A" else 38), 4, "Y") @ Matrix.Translation(-alvo) @ o.matrix_world
            F._camera(alvo + Vector((0, -3, .35)), alvo, escala=.205 if forma == "A" else .246)
            F._render(a, f"icone_{forma}", 480, 480, a.escala)


def colisor(malhas):
    dg = bpy.context.evaluated_depsgraph_get()
    P, T_, n = [], [], 0
    for o in malhas:
        e = o.evaluated_get(dg)
        P.append(np.array([tuple(e.matrix_world @ v.co) for v in e.data.vertices]))
        T_ += [[i + n for i in p.vertices] for p in e.data.polygons]
        n += len(P[-1])
    P = np.concatenate(P)
    return P, BVHTree.FromPolygons(P.tolist(), T_)


def vizinhos(forma, malhas, arv):
    """Distância do frasco a cada peça solta pendurada no cinto (pedaços ligados da malha, abaixo da cintura e fora do pano)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    dg = bpy.context.evaluated_depsgraph_get()
    for o in malhas:
        e = o.evaluated_get(dg).data
        X = np.array([tuple(o.matrix_world @ v.co) for v in e.vertices])
        # os cortes de UV separam vértices no mesmo sítio: junta-os primeiro
        _, u = np.unique(X.round(5), axis=0, return_inverse=True)
        u = u.ravel()
        A = u[np.array([tuple(x.vertices) for x in e.edges])]
        n, c = connected_components(coo_matrix((np.ones(len(A)), (A[:, 0], A[:, 1])), (u.max() + 1,) * 2), directed=False)
        c = c[u]
        for k in range(n):
            Y = X[c == k]
            if len(Y) < 12 or Y[:, 2].max() > 1.10 or Y[:, 2].min() < .60:
                continue
            d = arv.query(Y)[0].min() * 1000
            if d < 130:
                print(f"[vizinho] {forma} {o.name}: {d:.0f} mm; {len(Y)} vértices, centro {Y.mean(0).round(3)}, de z {Y[:, 2].min():.3f} a {Y[:, 2].max():.3f}")


SITIO = -31.0                                                                # graus no cinto: entre a fivela e o tinteiro, do lado direito dele


def no_cinto(forma, obs, m, malhas):
    """Pendura o frasco a prumo na frente direita do cinto, por uma alça de couro. Mede o que fica à volta."""
    pts, arv = colisor(malhas)
    a = math.radians(SITIO)
    fora = Vector((math.sin(a), -math.cos(a), 0))
    lado = Vector((math.cos(a), math.sin(a), 0))

    def pano(z, de=0.0):
        h = arv.ray_cast(fora * .8 + lado * de + Vector((0, 0, z)), -fora, .8)[0]
        return h.dot(fora) if h is not None else 0.0
    zc = sum(FORMAS[forma]["colar"]) / 2000
    topo = .908                                                              # altura da orelha
    base = topo - zc
    R = max(pano(base + z / 1000, de) + math.sqrt(max((raio_em(forma, z) + (15 if forma == "B" else 4)) ** 2 / 1e6 - de ** 2, 0)) + .003
            for z in np.linspace(0, zc * 1000 + 30, 16) for de in (-.03, -.015, 0, .015, .03) if abs(de) < (raio_em(forma, z) + 4) / 1000)
    M = Matrix.Translation(fora * R + Vector((0, 0, base))) @ Matrix.Rotation(a, 4, "Z")
    for o in obs:
        o.matrix_world = M @ o.matrix_world
    # alça: do cinto (por cima) até à orelha
    orelha = M @ Vector((0, (max(raio_em(forma, np.linspace(*FORMAS[forma]["colar"], 9))) + 8.2) / 1000, zc))
    rc = pano(.957)
    p = [fora * (rc + .003) + Vector((0, 0, .982)), fora * (rc + .006) + Vector((0, 0, .957)), fora * (rc + .007) + Vector((0, 0, .932)), orelha + Vector((0, 0, .004)) - fora * .001, orelha - Vector((0, 0, .0055))]
    c = CubicSpline(np.linspace(0, 1, len(p)), np.array([tuple(x) for x in p]))(np.linspace(0, 1, 60)) * 1000
    sec = np.array([(1.3, -6), (1.3, 6), (-1.3, 6), (-1.3, -6)], float)
    V.tubo("alca", V.varre(c, np.broadcast_to(sec, (60, 4, 2)), np.broadcast_to(np.array(fora), c.shape)), m["couro"], 40)
    from scipy.spatial import cKDTree
    Q = np.concatenate([[tuple(o.matrix_world @ v.co) for v in o.data.vertices] for o in obs])
    d, i = cKDTree(pts).query(Q)
    vizinhos(forma, malhas, cKDTree(Q))
    print(f"[frasco] {forma} no cinto: {d.min() * 1000:.0f} mm do que estiver mais perto; eixo a {R * 1000:.0f} mm; fundo em z {base * 1000:.0f}", flush=True)


def na_mao(forma, obs, arm):
    """A na palma aberta, com os dedos a subir pelo bojo; B fechada na mão, a prumo."""
    base = {b.name: b.matrix_basis.copy() for b in arm.pose.bones}
    arm.animation_data.action = None
    for b in arm.pose.bones:
        b.matrix_basis = base[b.name]
    bpy.context.view_layer.update()
    terco = arm.pose.bones["sec_rosario_1"]
    cai = terco.matrix.to_3x3()
    punho = Vector((.33, -.37, 1.14) if forma == "A" else (.33, -.36, 1.20))
    V._braco(arm, "Left", punho, (.55, .45, -1))
    if forma == "A":
        V._mao(arm, "Left", (-.30, -.93, .10), (-.05, .10, .99))
        V._dedos(arm, "Left", dict(Index=(22, 34, 22), Middle=(24, 36, 24), Ring=(24, 36, 24), Pinky=(24, 34, 22)), dict(Index=20, Middle=5, Ring=-10, Pinky=-26))
        V._polegar(arm, "Left", [(.62, -.35, .55), (.30, -.40, .85), (.02, -.35, .95)])
    else:
        V._mao(arm, "Left", (-.25, -.95, .16), (-.96, .25, .02))
        V._dedos(arm, "Left", dict(Index=(40, 62, 38), Middle=(42, 64, 40), Ring=(44, 66, 42), Pinky=(46, 66, 42)), dict(Index=5, Middle=1, Ring=-3, Pinky=-7))
        V._polegar(arm, "Left", [(-.35, -.75, .55), (-.62, -.72, .22), (-.88, -.40, .05)])
    terco.matrix = Matrix.Translation(punho + Vector((0, .012, -.030))) @ cai.to_4x4()
    bpy.context.view_layer.update()
    pb = arm.pose.bones
    h, md = pb["mixamorig:LeftHand"].head, pb["mixamorig:LeftHandMiddle1"].head
    f = (md - h).normalized()
    if forma == "A":
        onde = h + (md - h) * .92 + Vector((0, 0, .024))
        M = Matrix.Translation(onde) @ Matrix.Rotation(math.radians(-6), 4, "X")
    else:
        n = Vector((-.96, .25, 0)).normalized()
        n = (n - f * n.dot(f)).normalized()
        onde = h + (md - h) * .98 + n * .040
        M = Matrix.Translation(onde) @ Matrix.Rotation(math.radians(6), 4, "X") @ Matrix.Translation((0, 0, -.034))
    for o in obs:
        o.matrix_world = M @ o.matrix_world


def ver_corpo(a):
    for forma in a.formas:
        for onde in a.onde:
            F.cena(a, "chão")
            arm, malhas = F.vestir(a.kit)
            V.acao(arm, "idle_light-loop")
            F.na_mao(arm, V.varinha("A", 2))
            obs, m = frasco(forma)
            if onde == "mao":
                na_mao(forma, obs, arm)
            else:
                no_cinto(forma, obs, m, malhas)
            V.chao_e_ceu()
            if a.so == "pega":
                c = sum((o.matrix_world.translation for o in obs), Vector()) / len(obs) + Vector((0, 0, .06))
                F._luz("chave", (-1.5, -3, 3), c, 120, (1.6, 1.6))
                for i, d in enumerate(((-.3, -1.6, .5), (1.6, -.3, .4), (-1.5, -.6, .9))):
                    F._camera(c + Vector(d) * 2, c, escala=.45)
                    F._render(a, f"pega_{forma}_{onde}_{i}", 480, 440, a.escala)
                continue
            V.fotos_do_corpo(a, f"frasco_{onde}_{forma}", (("frente", 0),), alt_m=1.34 if onde == "mao" else .98, sobe=.10 if onde == "mao" else -.06)


# ==========================================================================
# Prancha
# ==========================================================================
def _icone(a, forma, lado):
    """Botão redondo: fundo escuro, aro de ferro, o frasco dentro."""
    from PIL import Image, ImageChops, ImageDraw
    g = 480
    y, x = np.mgrid[0:g, 0:g].astype(np.float32)
    r = np.hypot(x - g / 2 + .5, y - g / 2 + .5) / (g / 2)
    k = np.exp(-(r / .62) ** 2)[..., None]
    fundo = Image.fromarray(np.clip(np.array([17, 16, 19]) + k * np.array([44, 27, 28]), 0, 255).astype(np.uint8))
    F._cola(fundo, F._abre(a, f"icone_{forma}", g, g, brilho=.9), 0, 0)
    luz = np.clip(.5 - .5 * (y - g / 2) / (g / 2), 0, 1)[..., None]
    aro = Image.fromarray((np.array([58, 61, 67]) + luz * np.array([95, 98, 102])).astype(np.uint8))
    m = Image.fromarray(((r > .915) * 255).astype(np.uint8))
    fundo.paste(aro, (0, 0), m)
    fora = Image.new("L", (g * 2, g * 2), 0)
    ImageDraw.Draw(fora).ellipse((4, 4, 2 * g - 5, 2 * g - 5), 255)
    fundo.putalpha(ImageChops.lighter(fora, fora).resize((g, g), Image.LANCZOS))
    return fundo.resize((lado, lado), Image.LANCZOS)


def prancha(a):
    from PIL import ImageDraw
    t = F._fundo(2000, 2830)
    d = ImageDraw.Draw(t)
    tx = lambda x, y, s, tam, forte=True, cor=F.CLARO: V._texto(d, x, y, s, tam, forte, cor)          # noqa: E731
    for i, (forma, nome, jeito) in enumerate((("A", "A. Frasco de bojo", "redondo, em ninho de ferro"), ("B", "B. Ampola na garra", "comprida, em dedos de osso"))):
        x = i * 1000
        tx(x + 500, 40, nome, 80)
        tx(x + 500, 134, jeito, 62, False, F.CINZA)
        F._cola(t, F._abre(a, f"frasco_{forma}", 1000, 1080, brilho=.8), x, 210)
        for j, (onde, leg) in enumerate((("mao", "na mão"), ("cinto", "no cinto"))):
            F._cola(t, F._abre(a, f"frasco_{onde}_{forma}_frente", 484, 620, brilho=.6), x + 10 + j * 494, 1330)
            tx(x + 252 + j * 494, 1962, leg, 50, False)
        for j, onde in enumerate(("mao", "cinto")):
            F._cola(t, F._abre(a, f"frasco_{onde}_{forma}_frente_jogo", 164, 210), x + 320 + j * 200, 2180)
        d.text((x + 215, 2285), forma, F.CLARO, F._letra(80), anchor="mm")
        for lado, cx in ((240, 400), (96, 660)):
            im = _icone(a, forma, lado)
            t.paste(im, (x + cx - lado // 2, 2650 - lado // 2), im)
        d.text((x + 215, 2650), forma, F.CLARO, F._letra(80), anchor="mm")
    tx(1000, 2090, "No tamanho do jogo", 54)
    tx(1000, 2450, "No botão: ampliado e no tamanho real", 54)
    d.line((1000, 40, 1000, 2050), F.LINHA, 3)
    t.save(AQUI / "frasco_1_formas.png", optimize=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--trab", type=pathlib.Path, required=True)
    ap.add_argument("--so", default="", help="só uma parte: inteira, icone, corpo, pega (de perto, para conferir) ou montar")
    ap.add_argument("--formas", default="AB")
    ap.add_argument("--onde", type=lambda s: s.split(","), default=["mao", "cinto"])
    ap.add_argument("--kit", type=int, default=3)
    ap.add_argument("--amostras", type=int, default=96)
    ap.add_argument("--escala", type=float, default=1.0)
    ap.add_argument("--apagada", action="store_true", help="sem a luz do líquido, com outro nome: só para conferir a forma")
    a_ = ap.parse_args()
    a_.trab = a_.trab.resolve()
    a_.trab.mkdir(parents=True, exist_ok=True)
    if a_.so in ("", "inteira", "icone"):
        ver_formas(a_)
    if a_.so in ("", "corpo", "pega"):
        ver_corpo(a_)
    if a_.so in ("", "montar"):
        prancha(a_)
