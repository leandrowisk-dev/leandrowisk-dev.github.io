"""Capuz do Manto de Finados: a forma aprovada (conceitos/manto_capuz.jpg) e as fotografias da peça feita com ela.

  python3 conceitos/manto_capuz.py --trab <pasta de rascunho> [--forma] [--fotos] [--prova] [--mover] [--montar] [--vistas frente tres ...] [--amostras 24]

--forma e --fotos: o desenho. --prova e --mover: a peça de kits/glb e kits/glb_leve. --montar: conceitos/manto_capuz_final.jpg.
Capuz de pano que assenta na cabeça: oito fatias à mão (CHAVES), seis dobras grandes (DOBRAS) e o pé pousado na romeira. kits/manto.py usa `superficie`,
`o_pano` e `beico`. Medidas em mm, posições em metros, na pose parada; frente = -Y, esquerda dele = +X. A grade é como as de conceitos/manto.py: linhas da
beira para a nuca, colunas da direita dele, pelo alto, para a esquerda.
"""
import argparse
import math
import pathlib
import pickle
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "kits"))
sys.path.insert(0, str(AQUI.parents[2] / "estudio"))

import manto as Q  # noqa: E402  (kits/manto.py)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402

import pano as PA  # noqa: E402  (estudio/pano.py)

K = Q.prancha()
F, V, sd = K.F, K.V, K.sd
CX = -.022                                                                   # o meio da cara, na pose parada
DEBRUM, BEICO = 20, 13
QS = (0, .18, .36, .54, .72, .86, 1)                                         # do alto (0) ao pé (1)
# s, alto (y, z), pé (y, z), quanto a fatia avança a meio, meia largura por QS, altura por QS
CHAVES = (
    (0, -.458, 1.650, -.316, 1.424, .020, (0, .046, .083, .100, .097, .085, .066), (1, .938, .79, .56, .33, .15, 0)),
    (.10, -.412, 1.698, -.296, 1.420, .016, (0, .060, .108, .127, .121, .110, .100), (1, .955, .80, .57, .33, .15, 0)),
    (.30, -.310, 1.743, -.245, 1.432, .006, (0, .068, .116, .135, .132, .144, .162), (1, .965, .83, .60, .34, .14, 0)),
    (.50, -.195, 1.752, -.185, 1.440, 0, (0, .071, .120, .137, .133, .148, .205), (1, .965, .83, .60, .33, .13, 0)),
    (.68, -.088, 1.682, -.130, 1.440, 0, (0, .070, .118, .136, .135, .156, .220), (1, .960, .82, .59, .33, .13, 0)),
    (.80, -.024, 1.600, -.090, 1.442, 0, (0, .068, .115, .138, .150, .180, .226), (1, .950, .80, .57, .32, .13, 0)),
    (.89, -.022, 1.500, -.060, 1.442, 0, (0, .072, .128, .164, .190, .212, .230), (1, .950, .80, .56, .31, .13, 0)),
    (1, .105, 1.420, -.020, 1.444, 0, (0, .082, .150, .196, .222, .231, .234), (1, .950, .80, .55, .30, .13, 0)))


def a_mao(n=76, k=97):
    s = np.linspace(0, 1, n)
    x = np.array([c[0] for c in CHAVES])
    por = lambda v: PchipInterpolator(x, np.array(v))(s)  # noqa: E731
    cy, cz, py, pz, av = (por([c[i] for c in CHAVES])[:, None] for i in range(1, 6))
    q = np.linspace(-1, 1, k)
    a = np.abs(q)
    X = por([PchipInterpolator(QS, c[6])(a) for c in CHAVES]) * np.sign(q)
    h = por([PchipInterpolator(QS, c[7])(a) for c in CHAVES])
    return np.stack([CX + X, py + (cy - py) * h - av * 4 * h * (1 - h), pz + (cz - pz) * h], -1)


# Dobras grandes: caminho em (s, través -1 a 1), largura, altura em mm. A crista fica de um lado do caminho e o vale por cima dele.
DOBRAS = (
    (((.985, .30), (.86, .10), (.80, -.10), (.70, -.42), (.52, -.66), (.30, -.76), (.10, -.80)), 34, 21),      # a nuca: o pano cai sobre o pescoço e enruga
    (((.76, .30), (.62, .52), (.44, .66), (.24, .72), (.08, .70)), 32, 13),
    (((.70, .10), (.58, -.22), (.42, -.42), (.22, -.52), (.06, -.50)), 40, 9),                                # da fonte para trás
    (((.60, .06), (.48, .28), (.30, .44), (.12, .47)), 38, 8),
    (((.90, -.16), (.80, -.44), (.66, -.70), (.62, -.93)), 30, 11),                                           # da nuca para os ombros
    (((.93, .22), (.82, .50), (.70, .74), (.68, .95)), 30, 11))


def dobrar(P, N):
    from scipy.spatial import cKDTree
    n, k = P.shape[:2]
    soma = np.zeros((n, k))
    for pts, larg, alto in DOBRAS:
        pts = np.array(pts)
        u = np.linspace(0, len(pts) - 1, 400)
        c = PchipInterpolator(np.arange(len(pts)), pts, axis=0)(u)
        ij = np.stack([c[:, 0] * (n - 1), (c[:, 1] + 1) / 2 * (k - 1)])
        C = np.stack([ndi.map_coordinates(P[..., x], ij, order=1) for x in range(3)], 1)
        Cn = np.stack([ndi.map_coordinates(N[..., x], ij, order=1) for x in range(3)], 1)
        lado = np.cross(Cn, V.tangente(C))
        lado = lado * np.sign(lado[:, 2].mean())                              # para cima
        d, q = cKDTree(C).query(P.reshape(-1, 3))
        x = ((P.reshape(-1, 3) - C[q]) * lado[q]).sum(1) * 1000 / larg
        x = np.where(np.abs(x) < d * 1000 / larg * .3, 9, np.sign(x) * d * 1000 / larg)
        t = u[q] / u[-1]
        ponta = sd(0, .22, t) * sd(1, .72, t)
        soma += (ponta * alto * (np.exp(-((x - .62) / .42) ** 2) - .62 * np.exp(-(x / .27) ** 2) + .25 * np.exp(-((x + .62) / .4) ** 2))).reshape(n, k)
    return ndi.gaussian_filter(soma, (2.0, 2.0), mode="nearest")


def assentar(P, chao):
    """O pé do capuz pousa na romeira, em canudos; a copa fica 8 por fora do capuz de base."""
    n, k = P.shape[:2]
    s, q = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, k)[None]
    col = V.Colisor().objeto(chao)
    eixo = np.stack([np.full((n, k), CX), np.clip(P[..., 1], -.24, -.13)], -1)
    P = K.empurra(P, col, eixo, 8, 3)
    pousa = np.maximum(sd(.80, .98, np.abs(q)) * sd(.14, .34, s), sd(.90, .99, s))
    chega = np.full((n, k), np.nan)
    for i in range(0, n, 2):
        for j in range(0, k, 2):
            h, _ = col.raio(P[i, j] * [1, 1, 0] + [0, 0, 1.52], (0, 0, -1), .3)
            if h is not None:
                chega[i:i + 2, j:j + 2] = h[2]
    vz = np.isnan(chega)
    ii = ndi.distance_transform_edt(vz, return_distances=False, return_indices=True)
    chega = ndi.gaussian_filter(chega[ii[0], ii[1]], 2)
    r = np.arctan2(P[..., 0] - CX, P[..., 1] + .16)
    onda = np.clip(np.sin(5.5 * r + .7 + .5 * np.sin(2 * r)), -.3, 1) * 11
    z = chega + (6 + np.maximum(onda, 0) * pousa) / 1000
    z = np.maximum(z, P[..., 2] - .014)                                      # à frente o pé fica solto: sem bico a cair
    P = P.copy()
    P[..., 2] = np.maximum(P[..., 2] * (1 - pousa) + z * pousa, np.where(pousa > 0, chega + .005, -9))
    return P


def fino(P, n, k):
    """A mesma superfície com mais linhas e colunas."""
    for eixo, m in ((0, n), (1, k)):
        P = PchipInterpolator(np.linspace(0, 1, P.shape[eixo]), P, axis=eixo)(np.linspace(0, 1, m))
    return P


def chao_do_pano():
    """O que o capuz novo tem por baixo: o capuz de base e a romeira, parados."""
    dg = bpy.context.evaluated_depsgraph_get()
    Vv, Fv, m = [], [], 0
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name.split(".")[0] not in ("corpo", "peito_manto_t1"):
            continue
        e = o.evaluated_get(dg)
        X = np.array([tuple(e.matrix_world @ v.co) for v in e.data.vertices])
        nomes = [q.name.split(".")[0] for q in o.data.materials]
        f = [tuple(p.vertices) for p in o.data.polygons if (o.name.startswith("peito") or nomes[p.material_index] == "osso__la") and X[list(p.vertices), 2].min() > (1.22 if o.name.startswith("peito") else 1.38)]
        u, t = np.unique(np.array(f), return_inverse=True)
        Vv.append(X[u])
        Fv.append(t.reshape(-1, 3) + m)
        m += len(u)
    ob = PA.malha("chao_pano", np.vstack(Vv), np.vstack(Fv))
    d = ob.modifiers.new("menos", "DECIMATE")
    d.ratio = min(1, 7000 / len(ob.data.polygons))
    PA.aplicar_mod(ob, d)
    print("[capuz] chao", len(ob.data.polygons), "faces", flush=True)
    return ob


def superficie(chao):
    """O pano do capuz, pousado: 150 linhas da beira para a nuca, 181 colunas."""
    P = a_mao(150, 181)
    P = ndi.gaussian_filter(P, (3, 3, 0), mode="nearest")
    N = K.normais(P)
    N = N * np.sign((N * (P - np.array([CX, -.2, 1.55]))).sum(-1).mean())
    P = P + N * (dobrar(P, N) * sd(0, .10, np.linspace(0, 1, 150))[:, None])[..., None] / 1000
    # nenhuma crista sai mais do que isto para os lados: a cabeça nunca passa de 310
    x, alta = P[..., 0], sd(1.47, 1.52, P[..., 2])
    for lado, teto in ((-1, .1635), (1, .124)):
        d = x * lado
        x = np.where(d > teto - .012, lado * (d * (1 - alta) + alta * (teto - .012 * np.exp(-(d - teto + .012) / .012))), x)
    P[..., 0] = x
    P = assentar(P, chao)
    return ndi.gaussian_filter(P, (1.2, 1.2, 0), mode="nearest")


def formar(a):
    vestir(a)
    P = superficie(chao_do_pano())
    pickle.dump(P, open(a.trab / "capuz.pkl", "wb"))
    cab = P[P[..., 2] > 1.50]
    r = P[0]
    print("[capuz] mm: alto z", round(cab[:, 2].max() * 1000 + 5), "largura da cabeça", round(np.ptp(cab[:, 0]) * 1000 + 10), "fundo", round(np.ptp(cab[:, 1]) * 1000 + 10),
          "boca", round(np.ptp(r[:, 0]) * 1000), "x", round(np.ptp(r[:, 2]) * 1000), "z", round(r[:, 2].min() * 1000), "a", round(r[:, 2].max() * 1000), "pé, largura", round(np.ptp(P[..., 0]) * 1000), flush=True)


def beico(P):
    """Beiço preto com a linha de escrita, que se apaga para baixo. Devolve (objeto, beira de dentro, meio)."""
    r = P[0]
    m = np.array([CX, r[:, 1].mean(), 1.545])
    t = V.tangente(r)
    dn = K.B.unit(np.cross(t, [0, 1.0, 0]))
    dn = dn * np.sign(((m - r) * dn).sum(1).mean())
    f = np.linspace(0, 1, 25)[:, None, None]
    B = r + dn * .003 + f * dn[None] * BEICO / 1000 + np.array([0, .007, 0]) * f
    u, v = np.broadcast_to(K.arco(B, 1).mean(0, keepdims=True), B.shape[:2]), np.broadcast_to(f[..., 0] * BEICO, B.shape[:2])
    e = .62                                                                  # a mesma letra, a 62%
    le = sd(.5, -.5, K.NB.escrita(u.ravel() / e, (BEICO - 2 - v).ravel() / e, 1500.0, 9, (BEICO - 4) / e, 3.4)).reshape(u.shape)
    le = le * sd(1.53, 1.64, B[..., 2]) * .6
    return K.pano("beico", B, m + [0, .5, 0], "beico", 1.5, dentro="beico", beiras="", rolo=0, extra=dict(letra=le))[0], B[-1], m


def boca(P):
    """O beiço, o funil até ao capuz de base e o pano preto debaixo do queixo (os da peça são `garganta`, em kits/manto.py)."""
    ob, q, m = beico(P)
    obs, r = [ob], P[0]
    an = np.radians(np.linspace(-150, 150, len(q)))
    alvo = np.stack([CX + .082 * np.sin(an), np.interp(np.cos(an), (-1, 1), (-.315, -.385)), 1.515 + .070 * np.cos(an)], 1)
    f = np.linspace(0, 1, 20)[:, None, None]
    obs.append(K.pano("funil", q * (1 - f) + alvo * f + np.array([0, .02, 0]) * np.sin(np.pi * f), m + [0, -.5, 0], "negro", 1, dentro="negro", beiras="", rolo=0)[0])
    f = np.linspace(0, 1, 41)[:, None]
    lado = r[0] * (1 - f) + r[-1] * f + np.array([0, .012, -.010]) * np.sin(np.pi * f) ** .6
    lado2 = np.array([CX - .115, -.205, 1.388]) * (1 - f) + np.array([CX + .115, -.205, 1.388]) * f
    g = np.linspace(0, 1, 15)[:, None, None]
    obs.append(K.pano("queixo", lado * (1 - g) + lado2 * g - np.array([0, 0, .015]) * np.sin(np.pi * g), m + [0, 0, 1.0], "negro", 1.5, dentro="negro", beiras="", rolo=0)[0])
    return obs


def vestir(a):
    poe = Q.vestido(a, K, "cheia")
    poe("idle-loop", 0)
    return poe


def o_pano(P, mat):
    """A folha fina, com a lã irregular e o debrum na beira. Devolve (objeto, pontos)."""
    P = fino(P, 300, 361)
    N = K.normais(P)
    N = N * np.sign((N * (P - np.array([CX, -.2, 1.55]))).sum(-1).mean())
    P = P + N * (V.ruido(P, .06, 11) * 4 + V.ruido(P, .02, 12) * 1.4)[..., None] / 1000 * sd(0, .1, np.linspace(0, 1, 300))[:, None, None]
    return K.pano("capelo", P, (CX, -.2, 1.5), mat, 5, beiras="s")[0], P


def la_do_capuz():
    """"la_c": a lã do manto com o debrum de 20 (o ponto preto do debrum só sai com o nome "la_a")."""
    grande = bpy.data.materials["la_a"]
    grande.name = "la_grande"
    K.mat_la("la_a", "#2A3D4F", "#4C657B", "#0C131B", "#CBBE9C", "#8F8771", DEBRUM)
    bpy.data.materials["la_a"].name = "la_c"
    grande.name = "la_a"


def por_capuz(a):
    """O capuz novo na cena, com os panos da prancha; o de base fica preto, como fica por trás do funil da peça."""
    K.pintar()
    la_do_capuz()
    ob, P = o_pano(pickle.load(open(a.trab / "capuz.pkl", "rb")), "la_c")
    novos = [ob] + boca(P)
    corpo = next(o for o in bpy.data.objects if o.name.startswith("corpo"))
    base = []
    for i, x in enumerate(corpo.data.materials):
        if x.name.split(".")[0] in ("osso__la", "cinza_mortalha__avesso", "tinta_preta"):
            base.append((i, x))
    return novos, corpo, base


VISTAS = (("frente", 0), ("tres", 45), ("lado", 90), ("costas", 180), ("rosto", 10), ("perto", -28), ("perto_l", 90), ("perto_c", 155), ("j_frente", 0), ("j_costas", 180))


def chao_do_jogo():
    m, b, *_ = F._mat("chao")
    b.inputs["Base Color"].default_value = (.030, .031, .035, 1)
    b.inputs["Roughness"].default_value = .95
    b.inputs["Specular IOR Level"].default_value = .1
    return F._objeto("chao", np.array([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], float), [(0, 1, 2, 3)], m)


def fotografar(a, qual, ch, arma):
    """As vistas da folha, sempre as mesmas. `j_`: a câmera do jogo; "c_42_30" (só a pedido): a cabeça de perto, a 42 graus de altura e 30 de lado."""
    for v, az in VISTAS + tuple((v, float(v.split("_")[2])) for v in a.vistas if v.startswith("c_")):
        if a.vistas and v not in a.vistas:
            continue
        ch.hide_render = not v.startswith("j_")
        arma.hide_render = v.startswith("perto")
        if v.startswith("j_"):
            cam = K.camera_jogo(K.luzes(az, forca=.85), 2.30)
            if a.real:
                cam.data.angle_y = math.radians(32)
                cam.data.shift_y = 0
            F._render(a, f"{qual}_{v}", 726, 870)
        elif v in ("rosto", "perto", "perto_l", "perto_c") or v.startswith("c_"):
            alvo = (-.02, -.20, 1.60) if v != "rosto" else (-.02, -.20, 1.575)
            el = math.radians({"rosto": 4, "perto": 14, "perto_l": 4, "perto_c": 24}.get(v) or float(v.split("_")[1]))
            K.luzes(az, alvo)
            d = K.Matrix.Rotation(math.radians(az), 3, "Z") @ Vector((0, -math.cos(el), math.sin(el)))
            F._camera(Vector(alvo) + d * 4, alvo, escala=.70 if v != "rosto" else .62)
            F._render(a, f"{qual}_{v}", 900, 900)
        else:
            F._camera(K.luzes(az) @ Vector((0, -6, 1.75)), (0, 0, 1.05), escala=2.32)
            F._render(a, f"{qual}_{v}", 1100, 1500)


def fotos(a):
    """O desenho aprovado, antes de ser peça (`depois_`: em conceitos/manto_capuz.jpg era o lado direito; o esquerdo era o arco antigo)."""
    vestir(a)
    novos, corpo, base = por_capuz(a)
    velho = [o for o in bpy.data.objects if o.name.startswith("cabeca_manto")]
    ch = chao_do_jogo()
    arma = next(o for o in bpy.data.objects if o.name.startswith("arma_t0"))
    for o in velho:
        o.hide_render = True
    for i, _ in base:
        corpo.data.materials[i] = bpy.data.materials["negro"]
    fotografar(a, "depois", ch, arma)


def prova(a):
    """A peça gravada (`--saida`: onde estão glb/ e glb_leve/), nas vistas do desenho."""
    for versao in ("cheia", "leve"):
        if a.so and versao != a.so:
            continue
        poe = Q.vestido(a, K, versao)
        poe("idle-loop", 0)
        fotografar(a, versao, chao_do_jogo(), next(o for o in bpy.data.objects if o.name.startswith("arma_t0")))


MOVE = (("drink", .30, 0, "A beber"), ("turn_l", .23, 0, "A virar"), ("run-loop", .367, 45, "A correr"), ("pit", .70, 20, "pit"), ("shroud", .50, 20, "shroud"), ("ult_ossuary", 1.0, 0, "ult_ossuary"))


def mover(a):
    """Seis quadros da peça leve, a 42 graus."""
    poe = Q.vestido(a, K, "leve")
    chao_do_jogo()
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    el = math.radians(42)
    for i, (acao, t, az, _) in enumerate(MOVE):
        if a.vistas and acao not in a.vistas:
            continue
        poe(acao, t)
        c = arm.matrix_world @ arm.pose.bones["mixamorig:Head"].matrix.translation
        alvo = Vector((c.x, c.y, c.z - .12))
        d = K.luzes(az, alvo, .85) @ Vector((0, -math.cos(el), math.sin(el)))
        F._camera(alvo + d * 14, alvo, fov=2 * math.atan(.68 / 14))
        F._render(a, f"move_{i}", 700, 700)


def montar(a):
    """A peça final ao lado do desenho aprovado (as fotografias `depois_`), e seis quadros a mexer."""
    from PIL import Image, ImageDraw
    L_, m = 560, 14
    linhas = (("frente", "De frente", (150, 40, 900, 1478), 1050), ("tres", "Três quartos", (150, 22, 900, 1460), 1050), ("lado", "De lado", (175, 22, 925, 1460), 1050), ("rosto", "O rosto", (0, 40, 900, 860), 510),
              ("j_frente", "Câmera do jogo, de frente", (40, 100, 686, 860), 655), ("j_costas", "Câmera do jogo, de costas", (40, 100, 686, 860), 655), ("c_42_0", "O mesmo ângulo, de perto", (100, 150, 800, 800), 520))
    t = F._fundo(3 * L_ + 4 * m, 130 + sum(h + 84 + m for *_, h in linhas) + 84 + 2 * (L_ + 60 + m))
    d = ImageDraw.Draw(t)
    X = [m + i * (L_ + m) for i in range(3)]
    for x, n, c in zip(X, ("DESENHO", "PEÇA CHEIA", "PEÇA LEVE"), (F.CINZA, (61, 255, 196), (61, 255, 196))):
        d.text((x + L_ // 2, 30), n, c, F._letra(72), anchor="ma")
    y = 130
    for v, nome, cx, h in linhas:
        d.text((t.size[0] // 2, y + 10), nome, F.CLARO, F._letra(54), anchor="ma")
        y += 84
        for x, q in zip(X, ("depois", "cheia", "leve")):
            im = Image.open(a.trab / f"{q}_{v}.png")
            im = F._abre(a, f"{q}_{v}", *im.size, brilho=.40)
            f = min(L_ / (cx[2] - cx[0]), h / (cx[3] - cx[1]))
            im = V._corta(im, cx, (round((cx[2] - cx[0]) * f), round((cx[3] - cx[1]) * f)))
            F._cola(t, im, x + (L_ - im.size[0]) // 2, y + (h - im.size[1]) // 2)
            d.rectangle((x, y, x + L_ - 1, y + h - 1), outline=F.LINHA, width=3)
        y += h + m
    d.text((t.size[0] // 2, y + 10), "Em movimento (peça leve)", F.CLARO, F._letra(54), anchor="ma")
    y += 84
    for i, (*_, nome) in enumerate(MOVE):
        x, Y = X[i % 3], y + (i // 3) * (L_ + 60 + m)
        F._cola(t, F._abre(a, f"move_{i}", L_, L_, brilho=.40), x, Y)
        d.rectangle((x, Y, x + L_ - 1, Y + L_ - 1), outline=F.LINHA, width=3)
        d.text((x + L_ // 2, Y + L_ + 8), nome, F.CINZA, F._letra(40), anchor="ma")
    t.convert("RGB").save(AQUI / "manto_capuz_final.jpg", quality=88, optimize=True)
    print("[capuz] folha", t.size, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--trab", type=pathlib.Path, required=True)
    p.add_argument("--forma", action="store_true")
    p.add_argument("--fotos", action="store_true")
    p.add_argument("--prova", action="store_true", help="fotografa a peça gravada")
    p.add_argument("--mover", action="store_true")
    p.add_argument("--saida", type=pathlib.Path, default=Q.AQUI)
    p.add_argument("--montar", action="store_true")
    p.add_argument("--real", action="store_true", help="câmera do jogo com o ecrã inteiro (FOV 32)")
    p.add_argument("--so", choices=("depois", "cheia", "leve"))
    p.add_argument("--vistas", nargs="*", default=())
    p.add_argument("--amostras", type=int, default=24)
    a_ = p.parse_args()
    a_.trab = a_.trab.resolve()
    a_.acoes = Q.AQUI.parent / "acoes" / "venancio_acoes.glb"
    if a_.forma:
        formar(a_)
    if a_.fotos:
        fotos(a_)
    if a_.prova:
        prova(a_)
    if a_.mover:
        mover(a_)
    if a_.montar:
        montar(a_)


# Medidas, parado: alto a z 1,756 (era 1,883; em T-pose 1,825, era 1,975); largura da cabeça 301; boca pela beira 206 x 227 (era 352 x 425), com os olhos a meio;
# beira do alto 52 à frente do capuz de base; debrum 20; beiço 13, letra a 62%; pé 467. A peça (pesos, fundo, brasas, gola) está em `cabeca`, em kits/manto.py.
