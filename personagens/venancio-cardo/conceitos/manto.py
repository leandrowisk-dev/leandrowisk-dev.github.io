"""Prancha de conceito da armadura de manto comprido e capuz alto: A (Manto de Finados) e B (Manto do Cardo). Só imagem: nada vai para o jogo.

  python3 conceitos/manto.py --trab <pasta de rascunho> [--so corpo|jogo|perto|contorno|montar] [--formas AB] [--vista nome] [--amostras 24] [--escala 1]

Desenho em kits/design-manto.md. O corpo é o de kits/glb/corpo.glb, parado, com o báculo; as peças são feitas por cima dele já nessa pose,
sem pesos nem UV. O capuz antigo fica por dentro, pintado de preto (caminho 1 do desenho): os olhos que se veem são os que se veriam assim.
Medidas em mm, posições em metros; frente = -Y, esquerda dele = +X; ângulo 0 = frente, 180 = costas.
"""
import argparse
import math
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import cova as V  # noqa: E402  (põe kits/ e estudio/ no caminho)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402
from scipy.interpolate import PchipInterpolator  # noqa: E402

F, T, NB, B = V.F, V.T, V.NB, V.B
sd, rgb, Nos, P_ = V.sd, V.rgb, V.Nos, V.P_
LUZ = "#3DFFC4"
CX = -.012                                                                   # o eixo do corpo na pose


def tab(x, *linhas):
    """Tabela lisa: linhas (x, a, b, ...) por x crescente -> uma lista de valores por coluna."""
    q = np.array(linhas, float)
    return [PchipInterpolator(q[:, 0], q[:, i])(np.clip(x, q[0, 0], q[-1, 0])) for i in range(1, q.shape[1])]


# ==========================================================================
# Pano
# ==========================================================================
def normais(P):
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)


def arco(P, eixo):
    d = np.linalg.norm(np.diff(P, axis=eixo), axis=-1)
    z = np.zeros_like(np.take(d, [0], eixo))
    return np.concatenate([z, np.cumsum(d, axis=eixo)], axis=eixo) * 1000


def pano(nome, P, fora, mat, esp=5.0, dentro="forro", beiras="esbd", rolo=2.0, masc=None, extra=None, vivo=70):
    """Folha de pano (n linhas de cima para baixo, k colunas) com espessura e avesso. `fora`: ponto de dentro, para virar as normais.
    `beiras`: que lados levam debrum (e = coluna 0, d = última, b = baixo, s = cima). `masc`: contorno próprio, mm para dentro."""
    n, k = P.shape[:2]
    N = normais(P)
    if (N * (P - np.asarray(fora))).sum(-1).mean() < 0:
        N = -N
    u, w = arco(P, 1), arco(P, 0)
    lados = dict(e=u, d=u[:, -1:] - u, s=w, b=w[-1:] - w)
    be = np.full((n, k), 999.0)
    for q in beiras:
        be = np.minimum(be, lados[q])
    if masc is not None:
        be = masc
    fim = np.minimum.reduce(list(lados.values()))
    L_ = ndi.gaussian_filter(P, (10, 10, 0), mode="nearest")
    fundo = ((L_ - P) * N).sum(-1) * 1000                                     # + no vale, - na crista
    e = esp * (.35 + .65 * np.sqrt(np.clip(1 - (1 - np.clip(fim / 4, 0, 1)) ** 2, 0, 1))) + rolo * sd(36, 32, be) * sd(0, 3, be)
    topo, baixo = P + N * e[..., None] / 1000, P
    r = np.r_[np.arange(k), np.arange(1, n) * k + k - 1, (n - 1) * k + np.arange(k - 2, -1, -1), np.arange(n - 2, 0, -1) * k]
    Vv = np.vstack([topo.reshape(-1, 3), baixo.reshape(-1, 3)])
    g = F._grade(n, k)
    a, b = r, np.roll(r, -1)
    m = n * k
    Fs = [g, g[:, ::-1] + m, np.stack([b, a, a + m, b + m], 1)]
    at = dict(beira=be, vale=fundo, corre=w, atrav=u, avesso=np.zeros((n, k)))
    at.update(extra or {})
    at = {q: np.r_[np.asarray(x, float).ravel(), np.asarray(x, float).ravel()] for q, x in at.items()}
    ob = V.malha(nome, Vv, np.vstack(Fs), mat, at, vivo)
    ob.data.materials.append(bpy.data.materials.get(dentro) or bpy.data.materials.new(dentro))
    ob.data.polygons.foreach_set("material_index", np.r_[np.zeros(len(g), int), np.ones(len(g), int), np.zeros(len(r), int)])
    ob["_grade"] = [n, k]
    return ob, topo, N


def empurra(P, col, eixo, folga, alisa=4):
    """Afasta o pano do que está por baixo, na horizontal a partir do `eixo` (x, y por ponto)."""
    c = np.concatenate([np.broadcast_to(eixo, P.shape[:-1] + (2,)), P[..., 2:]], -1)
    d = P - c
    r = np.linalg.norm(d, axis=-1)
    d = d / np.maximum(r, 1e-6)[..., None]
    falta = np.zeros(r.shape)
    for i in range(0, P.shape[0], 3):
        for j in range(0, P.shape[1], 3):
            h, _ = col.raio(c[i, j] + d[i, j] * .75, -d[i, j], .75)
            if h is not None:
                falta[i:i + 3, j:j + 3] = max((h - c[i, j]) @ d[i, j] + folga / 1000 - r[i, j], 0)
    falta = np.maximum(ndi.gaussian_filter(ndi.maximum_filter(falta, 9), alisa), 0)
    return P + d * falta[..., None]


def prega(u, z, quantas, sem, vagueia=.10):
    """Pregas em canudo: (altura -1..1, desvio de lado -1..1). `u` 0..1 de través; larguras e força desiguais; a crista é redonda, o vale aperta."""
    r = np.random.default_rng(sem)
    larg = np.cumsum(np.r_[0, r.uniform(.72, 1.32, quantas)])
    larg = larg / larg[-1]
    f = PchipInterpolator(larg, np.arange(quantas + 1))(np.clip(u, 0, 1))
    f = f + vagueia * np.sin(3.1 * z * 2 + 1.7 * f + sem) + .5 * vagueia * np.sin(9 * z + 2.3 * f)
    i = np.clip(np.floor(f).astype(int), 0, quantas - 1)
    forca = r.uniform(.70, 1.15, quantas + 2)
    x = f - i
    fo = forca[i] * (1 - x) + forca[i + 1] * x
    c = .5 - .5 * np.cos(2 * np.pi * f)                                       # 0 no vale, 1 na crista
    return (2 * c ** .62 - 1) * fo, -np.sin(2 * np.pi * f) * fo


# ==========================================================================
# As duas armaduras
# ==========================================================================
def preparar(c):
    """Tira a mozeta, o escapulário das costas e a coluna; pinta de preto o capuz que fica por dentro."""
    import bmesh
    X, o = c["X"], c["malhas"]["corpo"]
    nomes = [m.name.split(".")[0] for m in o.data.materials]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    fora = []
    for f in bm.faces:
        n = nomes[f.material_index]
        p = np.mean([X[v.index] for v in f.verts], 0)
        if (n in ("osso__la", "cinza_mortalha__avesso") and p[2] < 1.42) or (n in ("osso__escapulario", "tinta_preta") and p[1] > .03 and p[2] < 1.45):
            fora.append(f)
    bmesh.ops.delete(bm, geom=fora, context="FACES_ONLY")
    bm.to_mesh(o.data)
    bm.free()
    pt = bpy.data.materials.get("negro") or bpy.data.materials.new("negro")
    for i, n in enumerate(nomes):
        if n in ("osso__la", "cinza_mortalha__avesso"):
            o.data.materials[i] = pt
    c["malhas"]["coluna"].hide_render = True
    c["folhas"]["osso__la"] = [f for f in c["folhas"]["osso__la"]]
    col = V.Colisor()
    br = c["braco"]
    for k in ("osso__la", "osso__tunica", "habito", "cinza_mortalha__corda", "osso__correia", "osso__velho", "ferro__negro"):
        col.mais(X, [f for f in c["folhas"][k] if k == "osso__la" or br[list(f)].max() < .35])
    c["col"] = col
    braco = V.Colisor()
    for k in ("osso__la", "habito", "osso__tunica"):
        braco.mais(X, c["folhas"][k])
    c["col_braco"] = braco


def romeira(c, mat, pregas, sem, barra=1.235, beiras="ed", desce=0.0):
    """Capa curta por cima da mozeta, aberta à frente. `desce`: quanto a barra baixa mais à frente (kits/manto.py)."""
    n, k = 120, 420
    t, a = np.linspace(0, 1, n)[:, None], np.linspace(3, 357, k)[None]
    z, A, bf, bt, cy = tab(t, (0, 1.455, .150, .120, .110, -.140), (.22, 1.435, .205, .165, .155, -.110), (.50, 1.375, .272, .215, .205, -.075),
                           (.78, 1.300, .298, .245, .238, -.050), (1, barra, .306, .255, .262, -.045))
    g = np.radians(a)
    z = z - .080 * sd(.2, .9, np.cos(g)) * (1 - t) ** 1.5 - desce * sd(-.3, .6, np.cos(g)) * t ** 2
    h, l_ = prega(a / 360, 1.3 + 0 * t, pregas, sem, .05)
    am = tab(t, (0, 3), (.4, 9), (1, 19))[0] / 1000 * (.45 + .55 * sd(-.2, .5, -np.cos(g)))
    s, co = np.sin(g + l_ * am * 1.4), np.cos(g + l_ * am * 1.4)
    b = np.where(co > 0, bf, bt)
    P = np.stack([CX + A * s + 0 * z, cy - b * co, z + 0 * a], -1)
    P = empurra(P, c["col"], np.stack([np.full(P.shape[:2], CX), np.broadcast_to(cy, P.shape[:2])], -1), 6, 5)
    P = empurra(P, c["col_braco"], np.stack([np.full(P.shape[:2], CX), np.broadcast_to(cy, P.shape[:2])], -1), 9, 5)
    d = B.unit(P - np.stack([np.full(P.shape[:2], CX), np.broadcast_to(cy, P.shape[:2]), P[..., 2]], -1))
    P = P + d * (h * am)[..., None]
    P[..., 2] += (.006 * np.sin(g * 5 + 1) + .004 * h) * t ** 3
    ob, topo, _ = pano("romeira", P, (CX, -.05, 1.2), mat, 5, beiras=beiras)
    c["col"].objeto(ob)
    return ob, topo


def corte(s, C, Bx, w, amax=112, k=221, xc=-.020, px=.90, py=.92, m=.42):
    """Fatias do capuz: crista `C`, pé `Bx` e meia largura por `s`; cada fatia é um arco de porta, mais largo às orelhas."""
    a = np.radians(np.linspace(-amax, amax, k))[None]
    M = Bx + (C - Bx) * m
    up, x = np.cos(a), np.sin(a)
    f = np.sign(up) * np.abs(up) ** py
    L_ = np.where(up[..., None] > 0, (C - M)[:, None], (M - Bx)[:, None] / abs(math.cos(math.radians(amax))) ** py)
    yz = M[:, None] + L_ * f[..., None]
    return np.stack([xc + w[:, None] * np.sign(x) * np.abs(x) ** px, yz[..., 0], yz[..., 1]], -1), np.degrees(a)


def _capuz(s, tabela):
    cy, cz, by, bz, w = tab(s, *tabela)
    return np.stack([cy, cz], -1), np.stack([by, bz], -1), w


CAPELO = ((0, -.440, 1.865, -.392, 1.440, .186), (.10, -.390, 1.876, -.350, 1.430, .190), (.28, -.285, 1.862, -.270, 1.415, .186), (.50, -.160, 1.785, -.180, 1.400, .180),
          (.72, -.048, 1.650, -.110, 1.385, .182), (.88, .025, 1.515, -.075, 1.370, .200), (1, .085, 1.400, -.055, 1.355, .226))
CARDO = ((0, -.432, 1.742, -.390, 1.440, .138), (.12, -.385, 1.764, -.350, 1.430, .148), (.32, -.275, 1.778, -.270, 1.410, .152), (.54, -.140, 1.748, -.180, 1.400, .152),
         (.74, -.022, 1.640, -.110, 1.385, .152), (.89, .015, 1.520, -.075, 1.370, .158), (1, .050, 1.400, -.055, 1.355, .170))


def boca(tabela, larg, mat, fundo=(-.022, -.398, 1.530, .070, .082), rx=1.0):
    """Beiço virado para a frente e funil preto até à boca do capuz antigo."""
    C, Bx, w = _capuz(np.array([0.0, .001]), tabela)
    R, a = corte(None, C, Bx, w, k=1201)
    r = R[0]
    m = np.array([r[:, 0].mean(), r[:, 1].mean(), (r[:, 2].max() + r[:, 2].min()) / 2])
    t = V.tangente(r)
    dn = B.unit(np.cross(t, [0, 1.0, 0]))
    dn = dn * np.sign(((m - r) * dn).sum(1).mean())
    fila = np.linspace(0, 1, 31)[:, None, None]
    dentro = r + dn * .004
    P = dentro + fila * dn[None] * larg / 1000 + np.array([0, .010, 0]) * fila
    u, v = np.broadcast_to(arco(P, 1).mean(0, keepdims=True), P.shape[:2]), np.broadcast_to(fila[..., 0] * larg, P.shape[:2])
    le = sd(.6, -.6, NB.escrita(u.ravel(), (larg - 3 - v).ravel(), 1500.0, 9, larg - 6, 5.0)).reshape(u.shape)
    ob, _, _ = pano("beico", P, m + [0, .5, 0], mat, 2, dentro=mat, beiras="", rolo=0, extra=dict(letra=le))
    obs = [ob]
    q = P[-1]
    x0, y0, z0, ax, az = fundo
    an = np.radians(np.linspace(-150, 150, len(q)))
    alvo = np.stack([x0 + ax * np.sin(an), np.full(len(q), y0), z0 + az * np.cos(an)], 1)
    f = np.linspace(0, 1, 30)[:, None, None]
    P = q * (1 - f) + alvo * f + np.array([0, .05, 0]) * np.sin(np.pi * f)
    obs.append(pano("funil", P, m + [0, -.5, 0], "negro", 1.5, dentro="negro", beiras="", rolo=0)[0])
    # por baixo do queixo, o pano preto cai da boca para dentro da gola
    f = np.linspace(0, 1, 41)[:, None]
    g = np.linspace(0, 1, 20)[:, None, None]
    lado = r[0] * (1 - f) + r[-1] * f + np.array([0, .012, -.016]) * np.sin(np.pi * f) ** .6
    lado2 = np.array([CX - .115, -.225, 1.432]) * (1 - f) + np.array([CX + .115, -.225, 1.432]) * f
    P = lado * (1 - g) + lado2 * g - np.array([0, 0, .022]) * np.sin(np.pi * g)
    obs.append(pano("queixo", P, m + [0, 0, 1.0], "negro", 1.5, dentro="negro", beiras="", rolo=0)[0])
    return obs, r


def capelo(c):
    """A: capuz alto armado em arco de porta, que desce para trás numa curva só."""
    n = 190
    s = np.linspace(0, 1, n)
    C, Bx, w = _capuz(s, CAPELO)
    P, a = corte(s, C, Bx, w)
    N = normais(P)
    N = N * np.sign((N * (P - np.array([CX, -.2, 1.55]))).sum(-1).mean())
    S = s[:, None]
    # pano esticado na armação e franzido na nuca: pregas compridas da beira para trás, a abrir
    h, l_ = prega((a + 112) / 224, S * 1.1, 6, 5, .14)
    am = tab(S, (0, 0), (.25, 1), (.5, 5), (.75, 14), (1, 22))[0]
    P = P + N * ((h * am - am * .3) / 1000)[..., None]
    P = P + N * (V.ruido(P, .07, 11) * 9 * sd(0, .15, S) + V.ruido(P, .022, 12) * 2.6)[..., None] / 1000
    ob, topo, _ = pano("capelo", P, (CX, -.2, 1.5), "la_a", 5, beiras="s")
    c["col"].objeto(ob)
    obs = [ob]
    b, r = boca(CAPELO, 30, "beico")
    obs += b
    q, _ = V.curva(r[::20], .003)
    obs.append(V.tubo("armacao", q + np.array([0, -.004, 0]), 5.5, "ferro", 14))
    return obs


def manto_a(c):
    """O sino: das costas até ±115 graus, oito pregas em canudo que nascem na nuca."""
    n, k = 420, 900
    u = np.linspace(0, 1, k)[None]
    lado = 2 * u - 1
    t = np.linspace(0, 1, n)[:, None]
    barra = .212 + .088 * np.abs(lado) ** 2.4
    z = 1.345 + (barra - 1.345) * t
    W, bt, cy, ab = tab(z, (.20, .452, .450, .030, 115), (.45, .425, .400, .012, 115), (.75, .388, .318, 0, 115), (1.0, .345, .235, .005, 114), (1.24, .285, .190, .010, 111), (1.345, .235, .150, .010, 108))
    a = np.radians(180 - lado * ab)                                           # coluna 0 = +ab (esquerda dele)
    A = W / np.sin(np.radians(ab))
    h, l_ = prega(u, z, 8, 14, .09)
    h2, l2 = prega(u, z * 1.4 + 2, 19, 23, .20)
    am = tab(z, (.20, 66), (.45, 54), (.75, 39), (1.0, 27), (1.24, 17), (1.345, 12))[0] / 1000
    fim = sd(0, .035, u) * sd(1, .965, u)
    lam = am * .55
    aa = a - l_ * lam / np.maximum(A, .1) * fim - l2 * lam * .12 / np.maximum(A, .1) * fim
    P = np.stack([CX + A * np.sin(aa), cy - bt * np.cos(aa), z + 0 * aa], -1)
    d = B.unit(np.stack([np.sin(aa) / A, -np.cos(aa) / bt, 0 * aa], -1))
    solto = sd(1.1, .5, z)
    P = P + d * ((h * am - .35 * am) * (.35 + .65 * fim) + h2 * .0115 * solto * (.4 + .6 * sd(.4, -.6, h)) + V.ruido(P, .13, 31) * .022 * solto + V.ruido(P, .035, 32) * .0045)[..., None]
    P = P - d * (.030 * sd(.035, 0, np.minimum(u, 1 - u)) * sd(1.2, .6, z))[..., None]                # a beira da frente vira um pouco para dentro
    P[..., 2] += (.010 * h * sd(.45, 0, 1 - t) + .008 * np.sin(u * 17)) * t ** 4
    eixo = np.array([CX, 0.0])
    P = empurra(P, c["col"], eixo, 6, 6)
    ob, topo, N = pano("manto", P, (CX, 0, .8), "la_a", 5.5, beiras="edb")
    c["manto"] = (topo, N, z + 0 * u)
    return [ob]


def ilhas(o):
    """Peças soltas de uma malha já posada: lista de (V, F)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    X = np.array([tuple(e.matrix_world @ v.co) for v in e.data.vertices])
    _, i, inv = np.unique((X * 1e5).round().astype(int), axis=0, return_index=True, return_inverse=True)
    X, inv = X[i], inv.ravel()
    fs = [[inv[v] for v in p.vertices] for p in e.data.polygons]
    ar = np.array([(f[j], f[j - 1]) for f in fs for j in range(len(f))])
    l_ = connected_components(coo_matrix((np.ones(len(ar)), ar.T), (len(X), len(X))), directed=False)[1]
    r = []
    for q in np.unique(l_):
        idx = np.flatnonzero(l_ == q)
        no = {a: b for b, a in enumerate(idx)}
        r.append((X[idx], [[no[v] for v in f] for f in fs if l_[f[0]] == q and len(set(f)) == len(f)]))
    return r


def coluna(c, zs, sobe=6.0, tam=1.0, mat="osso_n"):
    """Sete vértebras das de hoje, no eixo das costas, assentes no pano que há."""
    il = sorted([q for q in ilhas(c["malhas"]["coluna"]) if len(q[0]) > 60], key=lambda q: -q[0][:, 2].mean())
    alt = {}
    for q in il:                                                             # cada vértebra pode ter mais de uma peça
        alt.setdefault(round(q[0][:, 2].mean() / .02), []).append(q)
    ver = []
    for q in il:
        for v in ver:
            if abs(np.mean([p[0][:, 2].mean() for p in v]) - q[0][:, 2].mean()) < .018:
                v.append(q)
                break
        else:
            ver.append([q])
    col = V.Colisor().objeto(*[o for o in c["obs"] if o.name.split(".")[0] in ("manto", "romeira", "folha_m")])
    obs = []
    for i, z in enumerate(zs):
        v = ver[min(i + 1, len(ver) - 2)]
        m = np.vstack([p[0] for p in v])
        cen = (m.max(0) + m.min(0)) / 2
        w = m[:, 0].max() - m[:, 0].min()
        k = tam * .092 / w
        hs = [col.raio((CX + x, 1.0, z), (0, -1, 0), 1.0)[0] for x in (-.03, -.015, 0, .015, .03)]
        y = max(h[1] for h in hs if h is not None)
        p, q = (col.raio((CX, 1.0, z + dz), (0, -1, 0), 1.0)[0] for dz in (.03, -.03))
        ang = math.atan2(q[1] - p[1], .06)
        R = np.array(Matrix.Rotation(ang, 3, "X"))
        y0 = m[:, 1].min()
        for a, f in v:
            s = (a - [cen[0], y0, cen[2]]) * k
            obs.append(V.malha("vertebra", (s @ R.T) + [CX, y - .004 + sobe / 1000 * 0, z], f, mat, None, 60))
    return obs


def maos(c, topo):
    """Fecho da A: duas mãos de ossos, de ferro, que se agarram."""
    h, _ = c["col"].raio((CX, -.8, 1.318), (0, 1, 0), .8)
    o = h + np.array([0, -.010, 0])
    X, Z, Y = np.array([1.0, 0, 0]), np.array([0, -.25, 1.0]) / 1.03, np.array([0, -1.0, -.25]) / 1.03
    obs = []
    for l_ in (-1, 1):
        q = lambda x, z, y: o + (X * l_ * x + Z * z + Y * y) * 1.45 / 1000     # noqa: E731
        frente = 9 if l_ > 0 else 0
        for i, z in enumerate((17, 6, -5, -16)):
            z = z * (.9 if l_ > 0 else 1.05) + (3 if l_ > 0 else -2)
            pts = [q(44, z * .55, 6 + frente * .4), q(20, z, 11 + frente), q(4, z * 1.05, 14 + frente), q(-13, z * 1.05, 12 + frente), q(-25, z, 5 + frente * .5)]
            p, s = V.curva(pts, .0012)
            f = s / s[-1]
            no = sum(np.exp(-((f - x) / .055) ** 2) for x in (.32, .62, .86))
            obs.append(V.tubo("dedo", p, 5.0 + 2.3 * no - 1.6 * f, "ferro", 12))
        p, s = V.curva([q(18, 24, 5), q(6, 33, 9), q(-8, 30, 9)], .0012)
        obs.append(V.tubo("dedo", p, 6.0, "ferro", 12))
        for z in (-6, 6):                                                      # os dois ossos do antebraço, com a cabeça gorda
            p, s = V.curva([q(42, z * .9, 6), q(58, z * .8, 8), q(76, z, 8)], .0015)
            f = s / s[-1]
            obs.append(V.tubo("ulna", p, 5.6 + 4.0 * np.exp(-(f / .12) ** 2) + 2.6 * np.exp(-((1 - f) / .12) ** 2), "ferro", 12))
        a = np.linspace(0, 2 * math.pi, 60)
        obs.append(V.tubo("aro_f", q(76, 0, 8) + (Z * np.cos(a)[:, None] * 16 + Y * np.sin(a)[:, None] * 9) * 1.45 / 1000, 4.6, "ferro", 10))
    return obs


def punho(c, ld, mat, folhas=False):
    """Pano enrolado no antebraço com dois aros (A), ou três anéis de folhas curtas (B)."""
    X, fo = c["X"], c["folhas"]
    cot, pun = c["ossos"][P_ + ld + "ForeArm"][:3, 3], c["ossos"][P_ + ld + "Hand"][:3, 3]
    d = B.unit(cot - pun)
    ks = ("necrose", "tinta_preta__pele", "habito", "cinza_mortalha") if ld == "Right" else ("pele", "habito")
    col = V.Colisor().mais(X, [f for k in ks for f in fo[k]])
    u = B.unit(np.cross(d, [0, 0, 1.0]))
    w = np.cross(d, u)

    def raio(x, y):
        o = pun + d * x / 1000
        e = u * math.cos(y) + w * math.sin(y)
        h, _ = col.raio(o + e * .085, -e, .085)
        return 30.0 if h is None else (h - o) @ e * 1000
    xs, ys = np.linspace(22, 140, 40), np.linspace(0, 2 * math.pi, 73)
    R = np.array([[raio(x, y) for y in ys] for x in xs])
    R[:, -1] = R[:, 0]
    R = ndi.gaussian_filter(np.minimum(ndi.maximum_filter(R, (5, 5)), 62), (2, 3), mode=("nearest", "wrap"))
    from scipy.interpolate import RegularGridInterpolator
    G = RegularGridInterpolator((xs, ys), R)
    obs = []

    def pt(x, y, h):
        x, y, h = np.broadcast_arrays(np.asarray(x, float), y, h)
        r = G(np.stack([np.clip(x, 22, 140), np.mod(y, 2 * math.pi)], -1)) + h
        return pun + (d * x[..., None] + (u * np.cos(y)[..., None] + w * np.sin(y)[..., None]) * np.asarray(r).reshape(x.shape)[..., None]) / 1000
    if not folhas:
        t, y = np.linspace(0, 1, 110)[:, None], np.linspace(0, 2 * math.pi, 160)[None]
        volta = 1 - np.mod(t * 4 + y / (2 * math.pi), 1)                          # quatro voltas de pano, cada uma por cima da outra
        P = pt(22 + 118 * t, y, 5 + 7 * volta ** .7 + 1.5 * np.sin(y * 9 + t * 20))
        obs.append(pano("punho", P, pun + d * .08, mat, 3, beiras="")[0])
        for x in (34, 128):
            a = np.linspace(0, 2 * math.pi, 90)
            p = pt(x, a, 13)
            t_ = np.repeat(d[None], 90, 0)
            A = np.stack([p + (t_ * b + B.unit(p - (pun + d * x / 1000)) * q) / 1000 for b, q in ((-7, -4), (-7, 1), (-5, 3), (5, 3), (7, 1), (7, -4))], 1)
            obs.append(V.malha("aro", A, F._grade(90, 6), "ferro", None, 40))
        return obs
    r = np.random.default_rng(4)
    for i, x in enumerate((112, 76, 40)):
        for j in range(7):
            y = (j + .5 * (i % 2)) * 2 * math.pi / 7 + r.uniform(-.06, .06)
            base, ponta = pt(x - 22, y, 5), pt(x + 34, y, 15)
            fo_ = B.unit(base - (pun + d * (x - 22) / 1000))
            obs.append(folha("folha_p", base, ponta - base, fo_, 40, 1.0, 3.5, 8))
    return obs


def abas(c, mat):
    """Duas tiras da mesma lã, do cinto à canela, para levar o azul à frente."""
    col = V.Colisor()
    for k in ("osso__tunica",):
        col.mais(c["X"], [f for f in c["folhas"][k] if c["braco"][list(f)].max() < .35])
    obs = []
    for l_ in (-1, 1):
        n, k = 260, 130
        t, x = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, k)[None]
        z = .925 + (.165 - .925) * t
        meia = tab(z, (.16, .118), (.40, .088), (.54, .070), (.95, .050))[0]
        a0 = math.radians(50 * l_)
        r0 = np.array([math.sin(a0), -math.cos(a0)])
        la = np.array([math.cos(a0), math.sin(a0)])
        H = np.zeros((n, k))
        for i in range(0, n, 5):
            for j in range(0, k, 6):
                o = np.array([*(la * (x[0, j] * meia[i, 0])), z[i, 0]])
                h, _ = col.raio(o + np.array([*r0, 0]) * .7, -np.array([*r0, 0]), .7)
                H[i:i + 5, j:j + 6] = -1 if h is None else (h - o)[:2] @ r0
        H = ndi.grey_closing(H, (1, 61))
        H = np.maximum.accumulate(np.maximum(H, .17), 0)
        H = ndi.gaussian_filter(H, (14, 12), mode="nearest")
        h, _ = prega((x + 1) / 2, z, 4, 40 + l_, .12)
        am = tab(z, (.16, 15), (.5, 8), (.95, 3))[0] / 1000
        r = H + .010 + (h + 1) * am + .004 * np.sin(z * 30 + x * 2)
        P = np.stack([la[0] * x * meia + r0[0] * r, la[1] * x * meia + r0[1] * r, z + .012 * t * np.sin(3 * x)], -1)
        obs.append(pano("aba", P, (0, 0, .5), mat, 4, beiras="db" if l_ > 0 else "eb")[0])
    return obs


def folha(nome, base, comp, fora, larg, dobra=1.0, esp=6.0, vira=40.0, sem=0, mat="folha", torce=0.0, bico=.10):
    """Folha dura de cardo: lanceolada, ponta romba, nervura ao meio, beira ondulada; `vira` mm de ponta caídos para fora."""
    r = np.random.default_rng(int(abs(base).sum() * 1e5) + sem)
    comp = np.asarray(comp, float)
    L_ = np.linalg.norm(comp) * 1000
    t_ = comp / np.linalg.norm(comp)
    n_ = B.unit(np.asarray(fora, float) - t_ * (np.asarray(fora, float) @ t_))
    l_ = np.cross(t_, n_)
    n, k = max(int(L_ / 3), 26), max(int(larg / 3), 14) | 1
    t, x = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, k)[None]
    q = t + .0
    m = tab(q, (0, .62), (.18, .86), (.42, 1), (.68, .80), (.86, .47), (.955, .24), (1, bico))[0] * larg / 2
    f0, f1 = r.uniform(0, 6, 2)
    dente = 1 + .050 * np.abs(x) ** 3 * np.sin(t * (L_ / 26) * math.pi + f0) * sd(.98, .8, t)            # recorte brando da beira
    X_ = x * m * dente
    alto = -.0016 * dobra * X_ ** 2 * (60 / larg) * 1.6                                                   # em telha
    alto = alto + 5.5 * esp / 6 * np.exp(-(X_ / (larg * .045)) ** 2) * sd(1.0, .8, t)                       # nervura
    alto = alto + 1.3 * esp / 6 * np.sin((np.abs(X_) * .9 - t * L_ * .55) / (larg * .032) / 2) * np.exp(-((np.abs(x) - .5) / .35) ** 2)   # nervuras de lado
    ca = vira * np.clip((t - .52) / .48, 0, 1) ** 2.1
    alto = alto + ca + 2.5 * np.sin(t * 7 + f1) * x * larg / 130
    y = t * L_ - ca * .35 * t
    g = torce * t
    P = base + (t_ * y[..., None] + l_ * (X_ * np.cos(g))[..., None] + n_ * (alto + X_ * np.sin(g))[..., None]) / 1000
    N = normais(P)
    N = N * np.sign((N @ n_).mean())
    lados = np.minimum((1 - np.abs(x)) * m, (1 - t) * L_)
    e = esp * (.25 + .75 * np.sqrt(np.clip(1 - (1 - np.clip(lados / 5, 0, 1)) ** 2, 0, 1)))
    topo, baixo = P + N * e[..., None] / 2000, P - N * e[..., None] / 2000
    rr = np.r_[np.arange(k), np.arange(1, n) * k + k - 1, (n - 1) * k + np.arange(k - 2, -1, -1), np.arange(n - 2, 0, -1) * k]
    gd = F._grade(n, k)
    M_ = n * k
    Fs = np.vstack([gd, gd[:, ::-1] + M_, np.stack([np.roll(rr, -1), rr, rr + M_, np.roll(rr, -1) + M_], 1)])
    at = dict(beira=lados + 0 * X_, raiz=t + 0 * X_, nervo=np.exp(-(X_ / (larg * .035)) ** 2) + 0 * t, tomf=np.full((n, k), r.uniform(.68, 1.12)))
    return V.malha(nome, np.vstack([topo.reshape(-1, 3), baixo.reshape(-1, 3)]), Fs, mat, {q_: np.r_[z_.ravel(), z_.ravel()] for q_, z_ in at.items()}, 50)


def capuz_b(c):
    """B: capuz redondo de seis gomos."""
    n = 190
    s = np.linspace(0, 1, n)
    C, Bx, w = _capuz(s, CARDO)
    P, a = corte(s, C, Bx, w, px=1.0, py=1.0)
    N = normais(P)
    N = N * np.sign((N * (P - np.array([CX, -.2, 1.55]))).sum(-1).mean())
    S = s[:, None]
    cost = np.min([np.abs(a - q) for q in (-74, -37, 0, 37, 74)], 0) * 2.6         # mm até à costura
    alt = 9 * (1 - np.exp(-cost / 16)) - 3.5 * np.exp(-(cost / 3) ** 2)
    alt = alt * sd(0, .06, S) + V.ruido(P, .06, 21) * 9 + V.ruido(P, .02, 22) * 3
    P = P + N * alt[..., None] / 1000
    pt = np.exp(-(cost / 6.5) ** 2) * NB.faixa(np.abs(np.mod(s * 640, 15) - 7.5), -1, 3.4)[:, None]
    ob, _, _ = pano("capuz_b", P, (CX, -.2, 1.5), "la_b", 5, beiras="s", extra=dict(ponto=pt, costura=np.exp(-(cost / 4) ** 2) + 0 * S))
    c["col"].objeto(ob)
    return [ob] + boca(CARDO, 12, "forro")[0]


def coroa(c):
    """Treze folhas em duas filas à volta do capuz, abertas à frente, e o anel aceso no fundo."""
    r = np.random.default_rng(12)
    obs = []
    cen = np.array([CX, -.085])
    for fila, (q, R0, R1, mais) in enumerate(((7, .188, .285, 0), (6, .205, .262, -.02))):
        an = np.linspace(125, -125, 7)
        an = an if q == 7 else (an[1:] + an[:-1]) / 2
        for i, g in enumerate(an):
            g = math.radians(g) + r.uniform(-.05, .05)                          # 0 = costas
            e = np.array([math.sin(g), math.cos(g), 0])
            f = abs(math.degrees(g)) / 125
            z0, z1 = 1.415 - .030 * f, 1.725 - .150 * f ** 1.6 + mais
            b = np.array([cen[0] + e[0] * R0, cen[1] + e[1] * R0, z0])
            to = np.array([cen[0] + e[0] * R1, cen[1] + e[1] * R1, z1])
            to[:2] -= e[:2] * .040 * f ** 2
            co = (to - b) * r.uniform(.88, 1.16)
            obs.append(folha("folha_c", b, co, e, 116 * r.uniform(.88, 1.12), 1.0, 6, r.uniform(34, 58) * (1 - .55 * f ** 2), i, torce=r.uniform(-.16, .16)))
    a = np.radians(np.linspace(-128, 128, 140))
    p = np.stack([cen[0] + .186 * np.sin(a), cen[1] + .186 * np.cos(a), 1.512 - .05 * np.abs(a) / 2.2], 1)
    obs.append(V.tubo("anel", p, 6.5, "luz_b", 12))
    return obs


def ombros_b(c):
    obs = []
    r = np.random.default_rng(8)
    chao = V.Colisor().objeto(*[o for o in c["obs"] if o.name.split(".")[0] in ("romeira", "folha_m")])
    for l_ in (-1, 1):
        for i, (g, z, x, L_) in enumerate(((118, 1.395, .165, 215), (90, 1.402, .175, 225), (62, 1.385, .165, 205))):
            a = math.radians(g * l_)
            e = np.array([math.sin(a), -math.cos(a), 0])
            b = np.array([CX, -.055, z]) + e * x
            h, _ = chao.raio(b + [0, 0, .2], (0, 0, -1), .3)
            b = b if h is None else h + [0, 0, .004]
            d = B.unit(e * 1.0 + np.array([0, 0, -.72 - .06 * i]))
            n = B.unit(np.array([0, 0, 1.0]) + e * .5)
            sobe = 0
            for q in np.linspace(0, .9, 10):
                for y in (-.045, 0, .045):
                    p = b + d * L_ / 1000 * q + np.array([-e[1], e[0], 0]) * y
                    h, _ = chao.raio(p + [0, 0, .25], (0, 0, -1), .4)
                    if h is not None:
                        sobe = max(sobe, h[2] - p[2])
            b = b + [0, 0, min(sobe, .11) + .004]
            obs.append(folha("folha_o", b, d * L_ / 1000 * r.uniform(.94, 1.08), n, 135 * r.uniform(.92, 1.08), 1.3, 6, 30, i, torce=r.uniform(-.12, .12)))
    return obs


def manto_b(c):
    """Cinco folhas de pano, cosidas até à coxa e soltas daí para baixo; cintura fina."""
    obs = []
    pontas = (.42, .30, .21, .30, .42)
    for i in (0, 4, 1, 3, 2):
        n, k = 330, 170
        t, x = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, k)[None]
        z = 1.345 + (pontas[i] - 1.345) * t
        W, bt, cy = tab(z, (.20, .500, .490, .020), (.45, .430, .385, .010), (.75, .325, .262, 0), (.92, .240, .200, .008), (1.02, .222, .176, .012), (1.24, .262, .185, .010), (1.345, .235, .150, .010))
        cen = (2 - i) * 46.0
        mei = 24.5 + 0 * z
        # largura: inteira até à coxa; depois alarga e fecha em ponta romba
        f = np.clip((.80 - z) / (.80 - pontas[i]), 0, 1)
        fech = np.where(z > .80, 1.0, (1 + .10 * np.sin(np.pi * np.clip(f / .6, 0, 1))) * np.sqrt(np.clip(1 - np.clip((f - .30) / .70, 0, 1) ** 2.1, .012, 1)))
        a = np.radians(180 - cen + 0 * z - x * mei * fech)
        P = np.stack([CX + W * np.sin(a), cy - bt * np.cos(a), z + 0 * a], -1)
        d = B.unit(np.stack([np.sin(a) / W, -np.cos(a) / bt, 0 * a], -1))
        gordo = tab(z, (.20, 36), (.6, 24), (1.0, 11), (1.345, 6))[0]
        h, _ = prega((x + 1) / 2, z, 3, 50 + i, .10)
        alt = gordo * (1 - x ** 2) ** .8 + h * gordo * .22 + 7 * np.exp(-(x / .05) ** 2) * sd(1.3, 1.1, z) + (6 if i == 2 else 3 if i in (1, 3) else 0)
        alt = alt + 46 * f ** 3 + V.ruido(P, .10, 60 + i) * 14 * f + V.ruido(P, .03, 61) * 4
        P = P + d * alt[..., None] / 1000
        P = empurra(P, c["col"], np.array([CX, 0.0]), 5, 6)
        m = np.linalg.norm(np.gradient(P, axis=1), axis=-1).sum(1, keepdims=True) * 500
        be = np.minimum((1 - np.abs(x)) * m, (1 - t) * (1.345 - pontas[i]) * 1000)
        ob, _, _ = pano("folha_m", P, (CX, 0, .8), "la_b", 5.5, masc=be, rolo=2.0)
        obs.append(ob)
    return obs


def cinta(c):
    """Três folhas curtas por lado, da anca para trás, à altura do cinto."""
    obs = []
    col = V.Colisor().mais(c["X"], [f for k in ("osso__tunica", "osso__correia", "ferro__negro", "cinza_mortalha__corda", "habito") for f in c["folhas"][k] if c["braco"][list(f)].max() < .35])
    for l_ in (-1, 1):
        for i, g in enumerate((143, 112, 82)):
            a = math.radians(g * l_)
            e = np.array([math.sin(a), -math.cos(a), 0])
            h, _ = col.raio(np.array([CX, -.01, 1.03]) + e * .5, -e, .5)
            b = h + e * .006
            obs.append(folha("folha_x", b, np.array([*(e[:2] * .055), -.125]), e, 108, 1.0, 5, 16, i + 7))
    return obs


def botao(c):
    """Fecho da B: um botão de cardo em ferro, escamas em cinco voltas e um tufo de pontas curtas."""
    h, _ = c["col"].raio((CX, -.8, 1.325), (0, 1, 0), .8)
    o = h + np.array([0, -.006, 0])
    n = B.unit(np.array([0, -1.0, .10]))
    X, Z = np.array([1.0, 0, 0]), np.cross(np.array([1.0, 0, 0]), n) * -1
    Z = Z * np.sign(Z[2])
    obs = []
    for j, (r, y, inc, q, tam) in enumerate(((31, 2, .15, 14, 17), (25, 9, .45, 12, 17), (18, 15, .8, 10, 16), (11, 19, 1.3, 8, 15), (4, 21, 2.6, 5, 15))):
        for i in range(q):
            a = (i + .5 * (j % 2)) * 2 * math.pi / q
            e = X * math.cos(a) + Z * math.sin(a)
            b = o + (e * (r - 5) + n * y) / 1000
            obs.append(folha("escama", b, (e + n * inc) / math.sqrt(1 + inc ** 2) * tam / 1000, n + e * .2, 13, 1.0, 2.6, 2, i, "ferro"))
    a = np.linspace(0, 2 * math.pi, 80)
    obs.append(V.tubo("aro_b", o + (X * np.cos(a)[:, None] + Z * np.sin(a)[:, None]) * .034, 4.0, "ferro", 10))
    return obs


def vestir_forma(c, forma):
    """Tudo o que a forma leva; devolve os objetos."""
    c["obs"] = obs = []
    mat = "la_a" if forma == "A" else "la_b"
    obs += manto_a(c) if forma == "A" else manto_b(c)
    for o in obs:
        c["col"].objeto(o)
    obs.append(romeira(c, mat, 15 if forma == "A" else 11, 3, beiras="edb" if forma == "A" else "ed")[0])
    if forma == "A":
        obs += capelo(c) + maos(c, None) + abas(c, mat)
    else:
        obs += capuz_b(c) + coroa(c) + ombros_b(c) + cinta(c) + botao(c)
    obs += coluna(c, np.linspace(1.17, .78, 7))
    for ld in ("Right", "Left"):
        obs += punho(c, ld, mat, forma == "B")
    return obs


# ==========================================================================
# Materiais
# ==========================================================================
def _foto(asset):
    r = T.baixar("polyhaven", asset)
    return r[0]["cor"] if r else None


def mat_la(nome, cor, crista, vale, debrum, sujo, larg=34.0, trama=("poly_wool_herringbone", .34, .39, .53)):
    """Lã grossa: trama de fotografia, crista clara, vale escuro, pelo gasto, pó na barra; debrum de linho com ponto preto."""
    s = Nos(nome)
    t = s.no("ShaderNodeRGBToBW", {0: s.foto(_foto(trama[0]), trama[1])})
    t = s.faixa(t, trama[2], trama[3])
    lin = s.faixa(s.no("ShaderNodeRGBToBW", {0: s.foto(_foto("hessian_230"), .10)}), .32, .62)
    m1, m2, m3 = s.ruido(5, 5), s.ruido(28, 6), s.ruido(260, 4)
    v = s.at("vale")
    base = s.mix(s.faixa(m1, .30, .70), rgb(cor, .88), rgb(cor, 1.08))
    base = s.mix(s.conta("MULTIPLY", s.faixa(v, -1.0, -8), .60), base, rgb(crista))
    base = s.mix(s.conta("MULTIPLY", s.faixa(v, .8, 9), .88), base, rgb(vale))
    base = s.mix(s.conta("MULTIPLY", s.faixa(m2, .55, .74), .14), base, rgb(crista))
    base = s.mix(.85, base, s.mix(t, (.32, .32, .32, 1), (1.6, 1.6, 1.6, 1)), "MULTIPLY")
    z = s.no("ShaderNodeSeparateXYZ", {0: s.obj()}, sai=2)
    po = s.conta("MULTIPLY", s.faixa(s.conta("ADD", z, s.conta("MULTIPLY", s.conta("SUBTRACT", m2, .5), .35)), .46, .20), .40)
    base = s.mix(po, base, rgb("#6E6656"))                                        # pó da estrada
    base = s.mix(s.at("costura"), base, rgb(vale, .5))
    b = s.at("beira")
    k = s.faixa(b, larg + .6, larg - .6)
    k = s.conta("MULTIPLY", k, s.conta("GREATER_THAN", b, -1.0))
    li = s.mix(s.faixa(m2, .32, .66), rgb(sujo), rgb(debrum, 1.04))
    li = s.mix(.8, li, s.mix(lin, (.5, .5, .5, 1), (1.3, 1.3, 1.3, 1)), "MULTIPLY")
    li = s.mix(s.conta("MULTIPLY", po, 1.3), li, rgb("#5E5644"))
    li = s.mix(s.conta("MULTIPLY", s.faixa(v, 1.5, 9), .6), li, rgb(sujo, .35))
    base = s.mix(s.conta("MULTIPLY", s.faixa(s.conta("ABSOLUTE", s.conta("SUBTRACT", b, larg + 2)), 3.4, .4), .75), base, rgb(vale, .5))
    base = s.mix(k, base, li)
    soma = s.conta("ADD", s.at("corre"), s.at("atrav"))
    pt = s.conta("LESS_THAN", s.conta("PINGPONG", soma, 8.0), 4.6)
    pt = s.conta("MULTIPLY", pt, s.faixa(s.conta("ABSOLUTE", s.conta("SUBTRACT", b, larg - 7)), 2.0, 1.2))
    pt = s.conta("MAXIMUM", s.conta("MULTIPLY", pt, .9), s.at("ponto"))
    base = s.mix(pt, base, rgb("#15131A") if nome == "la_a" else rgb(debrum, .8))
    s.liga(base, s.b.inputs["Base Color"])
    s.b.inputs["Roughness"].default_value = .95
    s.b.inputs["Specular IOR Level"].default_value = .18
    s.b.inputs["Sheen Weight"].default_value = .06
    s.b.inputs["Sheen Roughness"].default_value = .5
    h = s.no("ShaderNodeMix", {0: k, 2: t, 3: lin}, data_type="FLOAT")
    h = s.conta("ADD", h, s.conta("ADD", s.conta("MULTIPLY", m3, .5), s.conta("MULTIPLY", pt, -.8)))
    s.liga(s.relevo(h, .0024, 1.0), s.b.inputs["Normal"])


def mat_forro():
    s = Nos("forro")
    s.liga(s.mix(s.faixa(s.ruido(400, 4), .3, .7), rgb("#1F1E24", .22), rgb("#1F1E24", .5)), s.b.inputs["Base Color"])
    s.b.inputs["Roughness"].default_value = .96
    s.b.inputs["Specular IOR Level"].default_value = .08


def mat_negro():
    """O fundo do capuz: preto que não devolve luz."""
    s = Nos("negro")
    s.b.inputs["Base Color"].default_value = (.0015, .0015, .002, 1)
    s.b.inputs["Roughness"].default_value = 1
    s.b.inputs["Specular IOR Level"].default_value = 0


def mat_beico():
    """Beiço preto com a linha de nomes acesa."""
    s = Nos("beico")
    s.b.inputs["Base Color"].default_value = rgb("#0C0B10")
    s.b.inputs["Roughness"].default_value = .9
    s.b.inputs["Specular IOR Level"].default_value = .1
    v = s.at("letra")
    s.b.inputs["Emission Color"].default_value = rgb(LUZ)
    s.liga(s.conta("MULTIPLY", v, 1.5), s.b.inputs["Emission Strength"])


def mat_ferro():
    s = Nos("ferro")
    r1 = s.ruido(90, 6)
    base = s.mix(s.faixa(r1, .35, .65), rgb("#4C5056", .65), rgb("#6A7078", 1.1))
    p = s.no("ShaderNodeNewGeometry", sai=7)
    base = s.mix(s.faixa(p, .505, .57), base, rgb("#A4A9AF"))
    base = s.mix(s.faixa(p, .485, .42), base, rgb("#17181B"))
    s.liga(base, s.b.inputs["Base Color"])
    s.liga(s.faixa(r1, .3, .7, .36, .56), s.b.inputs["Roughness"])
    s.b.inputs["Metallic"].default_value = .75
    s.liga(s.relevo(r1, .0008, .4), s.b.inputs["Normal"])


def mat_osso():
    s = Nos("osso_n")
    r1, r2 = s.ruido(60, 6), s.ruido(500, 3)
    p = s.no("ShaderNodeNewGeometry", sai=7)
    base = s.mix(s.faixa(r1, .35, .65), rgb("#A89A78"), rgb("#D6CAA8"))
    base = s.mix(s.faixa(p, .49, .42), base, rgb("#4A4030"))
    s.liga(base, s.b.inputs["Base Color"])
    s.b.inputs["Roughness"].default_value = .70
    s.liga(s.relevo(r2, .0006), s.b.inputs["Normal"])


def mat_folha():
    """Couro cozido e raspado, cor de chifre: raiz escura, nervura clara, beira queimada, sem brilho."""
    s = Nos("folha")
    g = s.faixa(s.no("ShaderNodeRGBToBW", {0: s.foto(V._couro_foto(), .11)}), .02, .30)
    m1, m2, m3 = s.ruido(16, 5), s.ruido(70, 6), s.ruido(300, 4)
    r = s.conta("ADD", s.at("raiz"), s.conta("MULTIPLY", s.conta("SUBTRACT", m1, .5), .5))
    base = s.mix(s.faixa(m2, .3, .7), rgb("#BDB394", .66), rgb("#BDB394", 1.04))
    base = s.mix(s.faixa(r, .62, .02), base, rgb("#5E4A3E", .75))
    base = s.mix(s.conta("MULTIPLY", s.at("nervo"), .55), base, rgb("#D8CFB2"))
    be = s.conta("ADD", s.at("beira"), s.conta("MULTIPLY", s.conta("SUBTRACT", m2, .5), 10.0))
    base = s.mix(s.conta("MULTIPLY", s.faixa(be, 7, 1), .75), base, rgb("#4A3A2E"))
    base = s.mix(.8, base, s.mix(g, (.55, .55, .55, 1), (1.25, 1.25, 1.25, 1)), "MULTIPLY")
    tm = s.at("tomf")
    base = s.mix(1.0, base, s.no("ShaderNodeCombineColor", {0: tm, 1: tm, 2: tm}), "MULTIPLY")
    s.liga(base, s.b.inputs["Base Color"])
    s.liga(s.faixa(m2, .3, .7, .74, .58), s.b.inputs["Roughness"])
    s.b.inputs["Specular IOR Level"].default_value = .3
    s.liga(s.relevo(s.conta("ADD", g, s.conta("MULTIPLY", m3, .6)), .0011), s.b.inputs["Normal"])


def mat_luz(nome, forca):
    s = Nos(nome)
    s.b.inputs["Base Color"].default_value = rgb("#0F3B30")
    s.b.inputs["Emission Color"].default_value = rgb(LUZ)
    s.b.inputs["Emission Strength"].default_value = forca


def pintar():
    mat_la("la_a", "#2A3D4F", "#4C657B", "#0C131B", "#CBBE9C", "#8F8771")
    mat_la("la_b", "#38222F", "#5F4153", "#12090F", "#BDB394", "#7D7258", 24.0, ("caban", .30, .48, .545))
    mat_forro()
    mat_negro()
    mat_beico()
    mat_ferro()
    mat_osso()
    mat_folha()
    mat_luz("luz_b", 2.6)


# ==========================================================================
# Fotografias
# ==========================================================================
def cena(a, forma):
    F.cena(a)
    c = V.vestir()
    preparar(c)
    vestir_forma(c, forma)
    F._ceu(V.CEU)
    pintar()
    print("[manto]", forma, sum(len(o.data.polygons) for o in c["obs"]), "faces", flush=True)
    return c


def luzes(az, alvo=(0, 0, 1.1), forca=1.0):
    """As luzes das outras pranchas, com a chave mais de lado e mais dura: sem isso as pregas não se leem."""
    R = V.luzes(az, alvo, forca)
    p = Vector(alvo)
    for q in ("chave", "frente"):
        bpy.data.objects.remove(bpy.data.objects[q])
    F._luz("chave", p + R @ Vector((-3.9, -1.9, 2.8)), p, 380 * forca, (.7, .7), (1, .94, .85))
    F._luz("frente", p + R @ Vector((1.2, -4.4, 1.0)), p, 42 * forca, (1.6, 1.6), (.90, .95, 1))
    return R


def ver_corpo(a, forma):
    for v, az in (("frente", 0), ("costas", 180), ("lado", 90), ("tres", -38)):
        if (a.vista and v != a.vista) or (not a.vista and v in ("lado", "tres")):
            continue
        R = luzes(az)
        F._camera(R @ Vector((0, -6, 1.75)), (0, 0, 1.05), escala=2.32)
        F._render(a, f"corpo_{forma}_{v}", 1100, 1500, a.escala)


def ver_jogo(a, forma):
    m, b, no, nt = F._mat("chao")
    b.inputs["Base Color"].default_value = (.030, .031, .035, 1)
    b.inputs["Roughness"].default_value = .95
    b.inputs["Specular IOR Level"].default_value = .1
    ch = F._objeto("chao", np.array([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], float), [(0, 1, 2, 3)], m)
    for v, az in (("frente", 0), ("costas", 180)):
        if a.vista and v != a.vista:
            continue
        R = luzes(az, forca=.85)
        cam = camera_jogo(R, 2.30)
        F._render(a, f"jogo_{forma}_{v}", 484, 580, a.escala * 1.5)
        cam.data.angle_y = 2 * math.atan(math.tan(math.radians(16)) * 236 / 720)
        F._render(a, f"real_{forma}_{v}", 206, 236)
        bpy.data.objects.remove(cam)
    bpy.data.objects.remove(ch)


def camera_jogo(R, alto):
    peito, el = Vector((0, 0, .9)), math.radians(42)
    d = R @ Vector((0, -math.cos(el), math.sin(el)))
    cam = F._camera(peito + d * 14, peito, fov=2 * math.atan(alto / 2 / 14))
    cam.data.shift_y = .07
    return cam


def ver_perto(a, forma, c):
    alvo = {"A": (-.02, -.20, 1.615), "B": (-.02, -.14, 1.60)}[forma]
    c["malhas"]["arma"].hide_render = True
    for v, az, el in (("perto", -28, 14), ("perto_c", 152, 24)):
        if a.vista and v != a.vista:
            continue
        luzes(az, alvo)
        e = math.radians(el)
        d = Matrix.Rotation(math.radians(az), 3, "Z") @ Vector((0, -math.cos(e), math.sin(e)))
        F._camera(Vector(alvo) + d * 4, alvo, escala=.74 if forma == "A" else .80)
        F._render(a, f"{v}_{forma}", 640, 500, a.escala)
    c["malhas"]["arma"].hide_render = False


def ver_contorno(a, nome):
    """Só o recorte (alfa), a 42 graus, de costas."""
    antes = a.amostras
    bpy.context.scene.cycles.samples = 8
    bpy.context.scene.cycles.use_denoising = False
    for v, az in (("costas", 180), ("frente", 0), ("lado", 90)):
        if v != "costas" and not a.tudo:
            continue
        cam = camera_jogo(Matrix.Rotation(math.radians(az), 3, "Z"), 2.30)
        F._render(a, f"contorno_{nome}_{v}", 484, 580)
        bpy.data.objects.remove(cam)
    bpy.context.scene.cycles.samples = antes
    bpy.context.scene.cycles.use_denoising = True


def hoje(a):
    """A armadura de hoje: a de aço, a mesma das outras pranchas, com o mesmo báculo."""
    F.cena(a)
    c = V.vestir()
    c["malhas"]["coluna"].hide_render = c["malhas"]["pes"].hide_render = True
    for e in ("cabeca", "peito", "bracos", "pernas", "pes"):
        antes = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(V.KITS / f"{e}_t3.glb"))
        for o in set(bpy.data.objects) - antes:
            md = next((m for m in o.modifiers if m.type == "ARMATURE"), None) if o.type == "MESH" else None
            if md:
                md.object = c["arm"]
            elif o.type == "MESH":
                bpy.data.objects.remove(o)
    ver_contorno(a, "hoje")


# ==========================================================================
# Prancha
# ==========================================================================
NOMES = {"A": ("Manto de Finados", "capuz alto em arco, escrito de luz; manto em sino"),
         "B": ("Manto do Cardo", "coroa de folhas de couro; manto em pétalas")}


def sombra(a, nome, tam):
    """O recorte a preto, de costas a 42 graus."""
    from PIL import Image
    im = Image.open(a.trab / f"contorno_{nome}_costas.png").convert("RGBA").crop((60, 10, 454, 570))
    m = im.getchannel("A").resize(tam, Image.LANCZOS)
    r = Image.new("RGBA", tam, (8, 8, 10, 255))
    r.putalpha(m)
    return r


def prancha(a):
    from PIL import Image, ImageDraw
    t = F._fundo(2000, 3000)
    d = ImageDraw.Draw(t)
    d.text((1000, 34), "Armadura de manto: duas ideias", F.CLARO, F._letra(84), anchor="ma")
    d.line((1000, 176, 1000, 2360), F.LINHA, 3)
    fim = 0
    for f, x in (("A", 0), ("B", 1000)):
        d.text((x + 500, 160), f"{f} · {NOMES[f][0]}", F.CLARO, F._letra(66), anchor="ma")
        d.text((x + 500, 244), NOMES[f][1], F.CINZA, F._letra(36, False), anchor="ma")
        y = 300
        for v, x1 in (("frente", 8), ("costas", 506)):
            q = (150, 44, 900, 1478) if v == "frente" else (205, 22, 955, 1456)
            im = V._corta(F._abre(a, f"corpo_{f}_{v}", 1100, 1500, brilho=.45), q, (486, 929))
            F._cola(t, im, x + x1, y)
        y = 1240
        for v, x1, leg in (("frente", 10, "de frente"), ("costas", 506, "de costas")):
            V._quadro(t, d, a, f"jogo_{f}_{v}", 484, 580, x + x1, y)
            d.text((x + x1 + 20, y + 526), leg, F.CLARO, F._letra(34, False), anchor="la")
        y = 1836
        V._quadro(t, d, a, f"perto_{f}", 640, 500, x + 10, y)
        d.text((x + 822, y - 4), "No tamanho do jogo", F.CLARO, F._letra(32), anchor="ma")
        for v, x1 in (("frente", 664), ("costas", 828)):
            im = F._abre(a, f"real_{f}_{v}", 206, 236)
            t.paste(im.crop((25, 0, 187, 236)).convert("RGB"), (x + x1, y + 46))
        im = Image.open(a.trab / f"perto_c_{f}.png").convert("RGBA").resize((326, 255), Image.LANCZOS).crop((0, 45, 326, 249))
        F._cola(t, im, x + 664, y + 296)
        d.rounded_rectangle((x + 664, y + 296, x + 990, y + 500), 14, outline=F.LINHA, width=3)
        fim = y + 500
    y = fim + 24
    d.rounded_rectangle((10, y, 1990, y + 600), 14, fill=(150, 152, 156))
    d.text((40, y + 22), "Só o contorno", (14, 14, 17), F._letra(44))
    d.text((40, y + 76), "de costas, como no jogo", (40, 40, 45), F._letra(32, False))
    for nome, leg, cx in (("hoje", "Hoje", 640), ("A", "A", 1160), ("B", "B", 1680)):
        im = sombra(a, nome, (372, 529))
        t.paste(im, (cx - 186, y + 12), im)
        d.text((cx + (-20 if nome != "hoje" else -20), y + 540), leg, (14, 14, 17), F._letra(46), anchor="ma")
    t.crop((0, 0, 2000, y + 612)).save(AQUI / "manto_1_formas.png", optimize=True)
    print("[manto] altura", y + 612)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--trab", type=pathlib.Path, required=True)
    ap.add_argument("--so", default="", help="partes separadas por vírgula: corpo, jogo, perto, contorno, montar")
    ap.add_argument("--formas", default="AB")
    ap.add_argument("--vista", default="")
    ap.add_argument("--amostras", type=int, default=24)
    ap.add_argument("--escala", type=float, default=1.0)
    ap.add_argument("--tudo", action="store_true", help="contornos também de frente e de lado")
    a_ = ap.parse_args()
    a_.trab = a_.trab.resolve()
    a_.trab.mkdir(parents=True, exist_ok=True)
    so = a_.so.split(",") if a_.so else ["corpo", "jogo", "perto", "contorno", "montar"]
    if set(so) - {"montar"}:
        for f_ in a_.formas:
            c_ = cena(a_, f_)
            if "contorno" in so:
                ver_contorno(a_, f_)
            if "corpo" in so:
                ver_corpo(a_, f_)
            if "jogo" in so:
                ver_jogo(a_, f_)
            if "perto" in so:
                ver_perto(a_, f_, c_)
        if "contorno" in so:
            hoje(a_)
    if "montar" in so:
        prancha(a_)
