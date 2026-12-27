"""Capuz novo do Manto de Finados (só forma e imagem): capuz de pano que assenta na cabeça, no lugar do arco de porta.

  python3 conceitos/manto_capuz.py --trab <pasta de rascunho> [--forma] [--fotos] [--vistas frente tres ...] [--montar] [--medir] [--amostras 24]

O corpo, as outras quatro peças e o báculo são os de kits/glb, parados; só o capuz é feito aqui, já nessa pose.
Forma: seis fatias à mão (CHAVES), depois seis dobras grandes (DOBRAS) e o pé pousado na romeira.
Medidas em mm, posições em metros; frente = -Y, esquerda dele = +X. A grade é como as de conceitos/manto.py: linhas da beira para a nuca,
colunas da direita dele, pelo alto, para a esquerda.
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


def formar(a):
    vestir(a)
    chao = chao_do_pano()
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
    P = ndi.gaussian_filter(P, (1.2, 1.2, 0), mode="nearest")
    pickle.dump(P, open(a.trab / "capuz.pkl", "wb"))
    cab = P[P[..., 2] > 1.50]
    r = P[0]
    print("[capuz] mm: alto z", round(cab[:, 2].max() * 1000 + 5), "largura da cabeça", round(np.ptp(cab[:, 0]) * 1000 + 10), "fundo", round(np.ptp(cab[:, 1]) * 1000 + 10),
          "boca", round(np.ptp(r[:, 0]) * 1000), "x", round(np.ptp(r[:, 2]) * 1000), "z", round(r[:, 2].min() * 1000), "a", round(r[:, 2].max() * 1000), "pé, largura", round(np.ptp(P[..., 0]) * 1000), flush=True)


def boca(P):
    """Beiço preto com a linha de escrita, que se apaga para baixo; funil até ao capuz de base; pano preto debaixo do queixo."""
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
    obs = [K.pano("beico", B, m + [0, .5, 0], "beico", 1.5, dentro="beico", beiras="", rolo=0, extra=dict(letra=le))[0]]
    q = B[-1]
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


def por_capuz(a):
    """O capuz novo na cena, com os panos da prancha; o de base fica preto, como fica por trás do funil da peça."""
    K.pintar()
    K.mat_la("la_a", "#2A3D4F", "#4C657B", "#0C131B", "#CBBE9C", "#8F8771", DEBRUM)
    P = fino(pickle.load(open(a.trab / "capuz.pkl", "rb")), 300, 361)
    N = K.normais(P)
    N = N * np.sign((N * (P - np.array([CX, -.2, 1.55]))).sum(-1).mean())
    P = P + N * (V.ruido(P, .06, 11) * 4 + V.ruido(P, .02, 12) * 1.4)[..., None] / 1000 * sd(0, .1, np.linspace(0, 1, 300))[:, None, None]
    ob, _, _ = K.pano("capelo", P, (CX, -.2, 1.5), "la_a", 5, beiras="s")
    novos = [ob] + boca(P)
    corpo = next(o for o in bpy.data.objects if o.name.startswith("corpo"))
    base = []
    for i, x in enumerate(corpo.data.materials):
        if x.name.split(".")[0] in ("osso__la", "cinza_mortalha__avesso", "tinta_preta"):
            base.append((i, x))
    return novos, corpo, base


def fotos(a):
    vestir(a)
    novos, corpo, base = por_capuz(a)
    velho = [o for o in bpy.data.objects if o.name.startswith("cabeca_manto")]
    m, b, *_ = F._mat("chao")
    b.inputs["Base Color"].default_value = (.030, .031, .035, 1)
    b.inputs["Roughness"].default_value = .95
    b.inputs["Specular IOR Level"].default_value = .1
    ch = F._objeto("chao", np.array([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], float), [(0, 1, 2, 3)], m)
    arma = next(o for o in bpy.data.objects if o.name.startswith("arma_t0"))
    for qual in ("antes", "depois"):
        if a.so and qual != a.so:
            continue
        for o in novos:
            o.hide_render = qual == "antes"
        for o in velho:
            o.hide_render = qual == "depois"
        for i, x in base:
            corpo.data.materials[i] = x if qual == "antes" else bpy.data.materials["negro"]
        for v, az in (("frente", 0), ("tres", 45), ("lado", 90), ("costas", 180), ("rosto", 10), ("perto", -28), ("perto_l", 90), ("perto_c", 155), ("j_frente", 0), ("j_costas", 180)):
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
            elif v in ("rosto", "perto", "perto_l", "perto_c"):
                alvo = (-.02, -.20, 1.60) if v != "rosto" else (-.02, -.20, 1.575)
                el = math.radians({"rosto": 4, "perto": 14, "perto_l": 4, "perto_c": 24}[v])
                K.luzes(az, alvo)
                d = K.Matrix.Rotation(math.radians(az), 3, "Z") @ Vector((0, -math.cos(el), math.sin(el)))
                F._camera(Vector(alvo) + d * 4, alvo, escala=.70 if v != "rosto" else .62)
                F._render(a, f"{qual}_{v}", 900, 900)
            else:
                F._camera(K.luzes(az) @ Vector((0, -6, 1.75)), (0, 0, 1.05), escala=2.32)
                F._render(a, f"{qual}_{v}", 1100, 1500)


def medir(a):
    """Folga entre o báculo e o capuz, hoje e com o novo, em todas as ações (pesos como em kits/manto.py)."""
    vestir(a)
    dg = bpy.context.evaluated_depsgraph_get()
    e = next(o for o in bpy.data.objects if o.name.startswith("cabeca_manto")).evaluated_get(dg)
    velho = np.array([tuple(e.matrix_world @ v.co) for v in e.data.vertices])
    r = np.abs(velho[:, 2] - 1.62) < .30
    velho = velho[r]
    corpo = Q.Corpo()
    g = Q.M.Glb(Q.L.CHEIA / "arma_t0.glb")
    pau = g.malha()
    pau.W = pau.W / pau.W.sum(1, keepdims=True)
    troca = [g.ossos.index(o) for o in corpo.g.ossos]
    cabeca = corpo.g.ossos.index("Head")
    from scipy.spatial import cKDTree
    novo = pickle.load(open(a.trab / "capuz.pkl", "rb")).reshape(-1, 3)
    poses = Q.Acoes(corpo, a.acoes).poses(.1)
    poses = [p for p in poses if not any(x in p[0] for x in ("book", "blade", "scythe", "wand", "death")) and round(p[1] * 10) % 2 == 0]
    for nome, P in (("hoje", velho), ("novo", novo)):
        P = P[P[:, 2] > 1.50]                                                # a parte que segue só a cabeça
        pior = {}
        for ac, t, B in poses:
            G = B[cabeca] @ np.linalg.inv(corpo.B[cabeca])
            X = pau.posar(B) if troca == list(range(len(troca))) else M_posar(pau, B, troca)
            d = cKDTree(X).query(P @ G[:3, :3].T + G[:3, 3])[0].min() * 1000
            if d < pior.get(ac, (1e9, 0))[0]:
                pior[ac] = (d, t)
        print("[capuz] folga ao báculo, mm,", nome, sorted((round(d), k, round(float(t), 1)) for k, (d, t) in pior.items())[:14], flush=True)


def M_posar(m, B, troca):
    W = m.W[:, troca]
    G = np.einsum("nj,jab->nab", W, B)
    return np.einsum("nab,nb->na", G[:, :3, :3], m.V) + G[:, :3, 3]


def montar(a):
    from PIL import Image, ImageDraw
    L_, m = 590, 14
    linhas = (("frente", "De frente", (150, 40, 900, 1478), 1100), ("tres", "Três quartos", (150, 22, 900, 1460), 1100), ("lado", "De lado", (175, 22, 925, 1460), 1100), ("rosto", "O rosto", (0, 40, 900, 860), 540),
              ("j_frente", "No jogo, de frente", (40, 100, 686, 860), 690), ("j_costas", "No jogo, de costas", (40, 100, 686, 860), 690))
    alt = 130 + sum(h + 84 + m for *_, h in linhas)
    t = F._fundo(2 * L_ + 3 * m, alt)
    d = ImageDraw.Draw(t)
    for x, n, c in ((0, "ANTES", F.CINZA), (1, "DEPOIS", (61, 255, 196))):
        d.text((m + x * (L_ + m) + L_ // 2, 26), n, c, F._letra(84), anchor="ma")
    y = 130
    for v, nome, cx, h in linhas:
        d.text((t.size[0] // 2, y + 10), nome, F.CLARO, F._letra(54), anchor="ma")
        y += 84
        for i, q in enumerate(("antes", "depois")):
            im = Image.open(a.trab / f"{q}_{v}.png")
            im = F._abre(a, f"{q}_{v}", *im.size, brilho=.40)
            f = min(L_ / (cx[2] - cx[0]), h / (cx[3] - cx[1]))
            im = V._corta(im, cx, (round((cx[2] - cx[0]) * f), round((cx[3] - cx[1]) * f)))
            x = m + i * (L_ + m)
            F._cola(t, im, x + (L_ - im.size[0]) // 2, y + (h - im.size[1]) // 2)
            d.rectangle((x, y, x + L_ - 1, y + h - 1), outline=F.LINHA, width=3)
        y += h + m
    t.convert("RGB").save(AQUI / "manto_capuz.jpg", quality=88, optimize=True)
    print("[capuz] folha", t.size, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--trab", type=pathlib.Path, required=True)
    p.add_argument("--forma", action="store_true")
    p.add_argument("--fotos", action="store_true")
    p.add_argument("--montar", action="store_true")
    p.add_argument("--medir", action="store_true")
    p.add_argument("--real", action="store_true", help="câmera do jogo com o ecrã inteiro (FOV 32)")
    p.add_argument("--so", choices=("antes", "depois"))
    p.add_argument("--vistas", nargs="*", default=())
    p.add_argument("--amostras", type=int, default=24)
    a_ = p.parse_args()
    a_.trab = a_.trab.resolve()
    a_.saida, a_.acoes = Q.AQUI, Q.AQUI.parent / "acoes" / "venancio_acoes.glb"
    if a_.forma:
        formar(a_)
    if a_.medir:
        medir(a_)
    if a_.fotos:
        fotos(a_)
    if a_.montar:
        montar(a_)

# ==========================================================================
# Medidas (parado; em T-pose some uns 50 à altura) e o que muda em kits/manto.py se a imagem for aprovada
# ==========================================================================
# Alto: z 1,756 (era 1,883); em T-pose, cerca de 1,81. Largura da cabeça: 301 (o arco tinha 352 a 380). Romeira: 612, a cabeça é 0,49 dela.
# Boca, pela beira: 206 x 227 (era 352 x 425); olhos a z 1,535, o meio da boca é 1,540. Beira do alto 52 à frente do capuz de base.
# Debrum 20 (era 34). Beiço 13 (era 30), letra a 62%, emissão 0,6 (era 1,5), acesa só acima de z 1,53. Sem armação de ferro. Pé: 467 de largo.
#
# - CAPELO e K.capelo: passam a CHAVES, dobrar e assentar daqui, com a romeira da própria peça por chão. A "armacao" sai.
# - la_a com debrum de 20 só no capuz (o resto do manto fica com 34); os pontos e a linha escura do debrum acompanham.
# - do_capelo: a mudança de Head para Neck/Spine2 sobe com a nuca (hoje z 1,62 a 1,44; aqui 1,54 a 1,45) e o pé segue a romeira que tem por baixo.
# - garganta: a boca nova está a 15 a 50 da de base, em vez de 160: funil curto, por isso `t` e a barriga de 90 descem para uns 20.
#   Gola: refazer com a beira nova; aqui o preto debaixo do queixo é provisório.
# - tapar_hoje: a folga entre a beira e o capuz de base é pequena; baixar o teto de 30 para 10 e conferir a andar e a correr.
# - por_fora: o pé do capuz contra a romeira em todas as ações, a cabeça a virar sobretudo.
# - Báculo: mais folga em quase todas as ações, mas a correr (0,3 a 0,4 s) e no começo de drink_run a haste ainda roça a beira esquerda (hoje também: 3 a 4).
