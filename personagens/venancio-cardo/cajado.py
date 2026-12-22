"""Báculo da Espinha: o cajado do Venâncio (desenho e medidas em cajado.md) e as PARTES
que as armas dos outros níveis reaproveitam (kits.md, encaixe `arma`).

Coordenadas de desenho: mm, z = altura a partir da ponteira (chão), eixo (0, 0) = eixo da pega,
-y = frente, +x = lado do corpo. Toda parte sai em metros no referencial do prop: origem na pega
(z local = z - 1156).

Partes (cada uma devolve objetos prontos, com UV em metros e normal da malha densa):
  haste()       madeira torta com veio torcido, nós e 4 anéis (os 41 talhos: talhos_tabela(), pintados)
  pega()        couro enrolado com sobreposição (Ø 37) e os 2 cordões
  linho()       pano do abade, 5 voltas e 2 pontas
  ponteira()    sapata de pá
  virola()      colar de ferro martelado;  gancho() barra torcida do sino (ponto SINO)
  vertebra()    uma vértebra de qualquer tamanho;  curva_espinha() a coluna em báculo
  raiz()        madeira que nasce da virola: pescoço, dedos sobre as vértebras, garras no crânio
  cranio_atado() crânio do abade, boca fechada, tira de couro e órbitas acesas
O campo é esculpido em numpy (estudio/volume.py), vira malha densa e é reduzido.

Atributos de vértice para a pintura (materiais.py), gravados por cada parte e guardados pelo join:
  caj_p  posição de desenho (m, z a partir da ponteira, antes de qualquer pose ou esticada)
  caj_c  posição na própria peça (vértebra, anel, crânio em escala 1, lente; na raiz e no tutano, o
         afastamento até a linha do centro)
  caj_l  (m ao longo, 0 a 1 até a ponta) na raiz e no tutano; na haste, (quantos talhos, 0)
  caj_v  que peça é: ver CODIGO (vértebras: 1 a 10, da haste para a ponta)
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

import volume as V

PEGA_Z = 1156.0
VOLTA = 900.0                                  # mm por volta do veio torcido
SINO = (0.0, -72.0, 1790.0)                    # ponto de suspensão, igual em todas as armas
# z, centro x, centro y, diâmetro (cajado.md 3.1)
EIXO_HASTE = ((66, 0, 0, 42), (200, -10, 4, 40), (330, -20, 8, 40), (480, -27, 10, 38), (620, -28, 10, 38),
              (760, -20, 7, 39), (900, -8, 3, 38), (1020, 0, 0, 37), (1062, 0, 0, 35), (1250, 0, 0, 35),
              (1340, -10, 8, 40), (1400, -14, 10, 41), (1480, -12, 8, 40), (1560, -4, 3, 40), (1600, 0, 0, 40),
              (1800, 0, 0, 40))
# nó: z, ângulo (0 = +x, -90 = frente), quanto incha, meia altura
NOS = ((330, 185, 15, 30), (760, -12, 14, 28), (1400, 125, 13, 27))
ANEIS = (945.0, 835.0, 725.0, 615.0)
# curva de báculo: plano girado que lê de frente e de lado; u -> (x, y)
U_XY = np.array([0.82, -0.57])
CURVA = ((-14, 1800), (-54, 1840), (-90, 1890), (-104, 1950), (-99, 2014), (-67, 2065), (-18, 2091), (42, 2092),
         (98, 2075), (138, 2038), (154, 1993), (149, 1952))
MIOLO = (20.0, 1985.0)                         # "para fora" sai daqui
# comprimento, largura, fundura, espinho, ponta a ponta (cajado.md 3.5), encostadas uma na outra pela curva
VERTEBRAS = ((66, 54, 42, 16, 78), (70, 58, 45, 36, 94), (68, 57, 44, 44, 92), (66, 54, 43, 40, 92),
             (63, 51, 41, 43, 84), (60, 47, 38, 34, 78), (56, 43, 35, 29, 68), (52, 39, 32, 24, 62),
             (47, 34, 29, 17, 54), (42, 30, 26, 10, 46))
CODIGO = dict(anel=11, cranio=20, olho=30, luz_anel=31, raiz=40, haste=41, toco=42, tutano=43, pega=50, tira=51,
              linho=60, ponta=61, ponteira=70, virola=71, gancho=72, cravo=73)
OLHO = (0.0262, -0.0500, -0.0090)              # centro da lente da órbita (m, crânio em escala 1; x espelha)
# queixo > 0 baixa o rosto, < 0 ergue: a câmera do jogo olha de cima (~33°) e a arcada escondia as órbitas acesas
CRANIO = dict(centro=(30, -18, 1966), escala=0.92, queixo=-14, tombo=8)


def _pr():
    import props                                # tardio: props.py também importa este módulo
    return props


def _m(p):
    """mm de desenho (z no chão) -> metros no referencial do prop."""
    p = np.asarray(p, dtype=float)
    return (p - np.array([0, 0, PEGA_Z])) / 1000.0


def _uz(u, z, v=0.0):
    """Ponto do plano da curva -> mm."""
    return np.array([U_XY[0] * u - U_XY[1] * v, U_XY[1] * u + U_XY[0] * v, z])


# ==========================================================================
# Ferramentas
# ==========================================================================

def _coords(ob):
    a = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def _marca(ob, que, c=None, l=None, p=None):
    """Grava os atributos da pintura. `c` = coordenada da peça, `l` = (ao longo, 0 a 1), `p` = já no lugar."""
    n = len(ob.data.vertices)
    p = (_coords(ob) if p is None else p) + np.array([0, 0, PEGA_Z / 1000], np.float32)
    for nome, tipo, campo, v in (("caj_p", "FLOAT_VECTOR", "vector", p), ("caj_c", "FLOAT_VECTOR", "vector", c),
                                 ("caj_l", "FLOAT2", "vector", l), ("caj_v", "FLOAT", "value", np.full(n, CODIGO.get(que, que)))):
        if v is None:
            continue
        at = ob.data.attributes.get(nome) or ob.data.attributes.new(nome, tipo, "POINT")
        at.data.foreach_set(campo, np.ascontiguousarray(v, np.float32).ravel())
    return ob


def _ao_da_linha(P, pts, s, t):
    """Para pontos P (m): afastamento até a linha `pts` mais perto e (m ao longo, 0 a 1) nela."""
    d, k = cKDTree(pts).query(P)
    return P - pts[k], np.stack([s[k], t[k]], -1), d


def _capsula(P, a, b, ra, rb=None, esc=(1, 1, 1)):
    """Cápsula de raio variável em grade P = (X, Y, Z); `esc` achata o espaço (lâmina)."""
    rb = ra if rb is None else rb
    e = np.asarray(esc, dtype=np.float32)
    a, b = np.asarray(a, dtype=np.float32) * e, np.asarray(b, dtype=np.float32) * e
    ab = b - a
    q = [P[k] * e[k] - a[k] for k in range(3)]
    t = np.clip(sum(q[k] * ab[k] for k in range(3)) / float(ab @ ab), 0, 1)
    d = np.sqrt(sum((q[k] - t * ab[k]) ** 2 for k in range(3)))
    return (d - (ra + (rb - ra) * t)) / float(e.max()) ** 0.5


def _rastro(C, pts, raios, folga=14.0):
    """Distância (com raio variável) a uma polilinha densa, só na caixa em volta dela."""
    pts, raios = np.asarray(pts, float), np.asarray(raios, float)
    f = np.full(C.X.shape, 50.0, np.float32)
    s = []
    for k, ax in enumerate(C.ax):
        i0 = max(0, int(np.searchsorted(ax, pts[:, k].min() - raios.max() - folga)) - 1)
        i1 = int(np.searchsorted(ax, pts[:, k].max() + raios.max() + folga)) + 1
        s.append(slice(i0, i1))
    s = tuple(s)
    G = np.stack([C.X[s].ravel(), C.Y[s].ravel(), C.Z[s].ravel()], 1)
    d, k = cKDTree(pts).query(G)
    f[s] = (d - raios[k]).reshape(C.X[s].shape)
    return f


def _raios_ao_longo(pts, r0, r1, pot=1.0):
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    return r0 + (r1 - r0) * (s / s[-1]) ** pot


def _pronto(nome, densa, tris, material, angulo_vivo=42, smart=66):
    """Densa em mm de desenho -> objeto em metros no referencial do prop, com UV."""
    densa.V = densa.V - np.array([0, 0, PEGA_Z / 1000.0])
    ob = V.reduzir(nome, densa, tris, material, angulo_vivo=angulo_vivo)
    if smart:
        _pr().uv_smart(ob, smart)
    return ob


class Tronco:
    """Superfície em volta do eixo torto da haste: ponto(z, ang, r) em mm."""

    def __init__(self, eixo=EIXO_HASTE):
        e = np.array(eixo, float)
        self.cx, self.cy, self.d = (PchipInterpolator(e[:, 0], e[:, k]) for k in (1, 2, 3))

    def ponto(self, z, ang, r):
        z, ang, r = np.broadcast_arrays(np.asarray(z, float), np.asarray(ang, float), np.asarray(r, float))
        return np.stack([self.cx(z) + r * np.cos(ang), self.cy(z) + r * np.sin(ang), z], -1)


def _casca(nome, tronco, zs, R, tris, material, manter=None, partes=1, angulo_vivo=42):
    """Mapa de raios R[z, ângulo] em volta do tronco -> malha reduzida, com UV cilíndrico em metros."""
    nz, na = R.shape
    ang = np.arange(na) * 2 * math.pi / na
    P = tronco.ponto(zs[:, None], ang[None, :], R)
    F = []
    i, j = np.meshgrid(np.arange(nz - 1), np.arange(na), indexing="ij")
    a, b = i * na + j, i * na + (j + 1) % na
    F = np.concatenate([np.stack([a, b, b + na], -1).reshape(-1, 3), np.stack([a, b + na, a + na], -1).reshape(-1, 3)])
    # quina e cavidade pela curvatura do mapa de raios
    from scipy import ndimage as ndi
    k = R - ndi.gaussian_filter(R, (2.2, 2.2), mode=("nearest", "wrap"))
    dz = V.Densa(P.reshape(-1, 3) / 1000, F, np.clip(k.ravel() * 1.5, 0, 1), np.clip(-k.ravel() * 1.2, 0, 1), P.reshape(-1, 3))
    if manter is not None:
        dz = dz.manter(manter(zs[(F[:, 0] // na)]))
    ob = _pronto(nome, dz, tris, material, angulo_vivo, smart=None)
    # UV: u = ângulo × raio médio, v = altura, em `partes` ilhas
    me = ob.data
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) * 1000 + np.array([0, 0, PEGA_Z])
    th = np.arctan2(co[:, 1] - tronco.cy(np.clip(co[:, 2], zs[0], zs[-1])), co[:, 0] - tronco.cx(np.clip(co[:, 2], zs[0], zs[-1])))
    rm = float(R.mean()) / 1000
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    f3 = vi.reshape(-1, 3)
    t = th[f3]
    t0 = t[:, :1]
    t = t0 + (t - t0 + math.pi) % (2 * math.pi) - math.pi
    t = t + 2 * math.pi * (np.floor(-t.mean(1) / (2 * math.pi)) + 1)[:, None]
    zf = co[f3][:, :, 2]
    H = (zs[-1] - zs[0]) / partes
    parte = np.clip(((zf.mean(1) - zs[0]) / H).astype(int), 0, partes - 1)
    uv = np.stack([t * rm + parte[:, None] * (2 * math.pi * rm + 0.05), (zf - zs[0] - parte[:, None] * H) / 1000], -1)
    lay = me.uv_layers.new(name="UVMap")
    lay.data.foreach_set("uv", uv.astype(np.float32).ravel())
    return ob


# ==========================================================================
# Haste, pega, linho
# ==========================================================================

def _fase(Z, A):
    """Ângulo desenrolado do veio: os 4 sulcos ficam em fase = 45° + 90°·k e desviam dos nós."""
    desvia = sum(0.55 * np.exp(-((Z - zn) / (h * 1.4)) ** 2) * np.sin(A - math.radians(an)) for zn, an, _, h in NOS)
    return A - 2 * math.pi * Z / VOLTA + desvia + 0.28 * np.sin(Z / 74.0)


def raio_haste(zs, na=72, tronco=None, topo=1800.0, seco=1.0, semente=3):
    """Mapa de raios (mm) da madeira: veio torcido, nós com olho, facetas de enxó e anéis."""
    tr = tronco or Tronco()
    ang = np.arange(na) * 2 * math.pi / na
    Z, A = np.meshgrid(zs, ang, indexing="ij")
    r0 = tr.d(Z) / 2
    dz = zs[1] - zs[0]
    # vira 0 na pega, sob o linho e dentro da virola
    livre = 1 - np.exp(-((Z - 1156) / 105) ** 8)
    reto = V.liso(1590, 1620, Z)                         # trecho do sino: nunca acima de Ø 41
    fase = _fase(Z, A)
    v = np.abs((fase / (2 * math.pi) * 4) % 1.0 - 0.5) / 4 * 2 * math.pi * r0      # mm até o sulco mais perto
    qual = np.floor(fase / (2 * math.pi) * 4) % 4
    forca = 0.80 + 0.35 * np.sin(Z / 70.0 + qual * 2.1)
    frente = np.exp(-(((A + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) / 0.62) ** 6) * V.liso(535, 550, Z) * V.liso(1056, 1048, Z)
    forca = forca * (1 - 0.88 * frente)                  # a face dos 41 talhos foi alisada antes de cortar
    sulco = np.exp(-(v / 3.4) ** 2.6) * np.clip(forca, 0.08, 1.2)
    R = r0 + livre * seco * (1.0 * V.liso(4, 13, v) - 4.0 * sulco)
    # facetas largas de enxó e fibra
    fac = V.ruido((len(zs), na + 24), (70 / dz, 6), semente)[:, 12:-12]
    fib = V.ruido((len(zs), na + 24), (60 / dz, 2.2), semente + 1)[:, 12:-12]
    janela = np.minimum(1, np.minimum(np.arange(na), na - np.arange(na)) / 6.0)[None, :]
    R += livre * (0.75 * fac + 0.38 * fib) * janela
    # nós: calombo de um lado, beiço em volta de um olho fundo
    for zn, an, inc, h in NOS:
        da = (A - math.radians(an) + math.pi) % (2 * math.pi) - math.pi
        d = np.hypot((Z - zn) / h, da * r0 / 17.0)
        R += inc * np.exp(-(d / 0.95) ** 2.4) - 7.0 * np.exp(-(d / 0.36) ** 2.6) + 1.3 * np.exp(-((d - 0.62) / 0.13) ** 2) \
            - 1.2 * np.exp(-((d - 1.25) / 0.16) ** 2)
    for za in ANEIS:                                      # anel cavado, 12 de altura, 3 de fundo
        R -= 3.0 * (1 - V.liso(4.6, 6.6, np.abs(Z - za)))
    R = np.where(reto > 0, np.minimum(R, 20.5 + 40 * (1 - reto)), R)
    return R


def haste(m, z0=62.0, topo=1800.0, talhos=41, seco=1.0, tronco=None, passo=31.0):
    """Madeira da ponteira à virola (o trecho sob a pega fica vazio). [madeira, toco]
    As colunas da malha SEGUEM o veio torcido (fundo, 2 ombros e lombo de cada sulco): a quina corre
    a haste inteira com poucos triângulos. Anéis só onde a forma muda (nós, anéis cavados, pontas)."""
    PR = _pr()
    tr = tronco or Tronco()
    zd = np.arange(z0, topo + 1, 3.0)
    Rm = raio_haste(zd, tronco=tr, topo=topo, seco=seco)
    na = Rm.shape[1]
    from scipy import ndimage as ndi

    def r_em(z, a):
        return ndi.map_coordinates(Rm, [(np.asarray(z) - z0) / 3.0, (np.asarray(a) / (2 * math.pi) * na) % na], order=1, mode="grid-wrap")
    zs = set(np.linspace(z0, topo, int((topo - z0) / passo)).round(1))
    for zn, _, _, h in NOS:
        zs = {z for z in zs if abs(z - zn) > h * 1.45} | {zn + h * d for d in (-1.35, -0.92, -0.58, -0.28, 0, 0.28, 0.58, 0.92, 1.35)}
    for za in ANEIS:
        zs = {z for z in zs if abs(z - za) > 13} | {za + d for d in (-7.2, -4.6, 4.6, 7.2)}
    zs = {z for z in zs if not 1052 < z < 1258 and not 1505 < z < 1577} | {1052.0, 1066.0, 1246.0, 1258.0, 1505.0, 1577.0}
    fixos = {round(z, 3) for zn, _, _, h in NOS for z in (zn - h * 1.35, zn + h * 1.35)} | {za + d for za in ANEIS for d in (-7.2, 7.2)}
    zs = sorted(zs)
    zs = np.array([z for i, z in enumerate(zs) if i in (0, len(zs) - 1) or round(z, 3) in fixos or
                   not any(0 < abs(z - f) < 14 for f in fixos if (min(f, z), max(f, z)) and not any(abs(z - q[0]) < q[3] * 1.2 for q in NOS)
                           and not any(abs(z - za) < 6 for za in ANEIS))])
    Rm = ndi.gaussian_filter1d(Rm, 1.6, axis=0, mode="nearest")
    for za in ANEIS:                                           # o alisado não come a quina do anel cavado
        i = np.abs(zd - za) < 12
        Rm[i] = raio_haste(zd, tronco=tr, topo=topo, seco=seco)[i]
    d1 = 5.0 / 20.0                                            # ombro a 5 mm do fundo
    alvo = np.array([k * math.pi / 2 + math.pi / 4 + d for k in range(4) for d in (-d1, 0.0, d1, math.pi / 4)])
    Z = np.repeat(zs[:, None], len(alvo), 1)
    A = alvo[None, :] + 2 * math.pi * Z / VOLTA
    for _ in range(25):                                        # ângulo em que a fase vale `alvo`
        A = A - 0.7 * (_fase(Z, A) - alvo[None, :])
    P = _m(tr.ponto(Z, A, r_em(Z.ravel(), A.ravel()).reshape(Z.shape)))
    nz, nc = Z.shape
    partes, H = 4, (topo - z0) / 4
    faces, uvs, per = [], [], 2 * math.pi * 0.0205
    for i in range(nz - 1):
        zm = (zs[i] + zs[i + 1]) / 2
        if 1066 <= zm <= 1246:
            continue
        q = min(partes - 1, int((zm - z0) / H))
        for k in range(nc):
            l = (k + 1) % nc
            faces.append((i * nc + k, i * nc + l, (i + 1) * nc + l, (i + 1) * nc + k))
            u0, u1 = q * (per + 0.05) + per * k / nc, q * (per + 0.05) + per * (k + 1) / nc
            v0, v1 = (zs[i] - z0 - q * H) / 1000, (zs[i + 1] - z0 - q * H) / 1000
            uvs.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    ob = PR.acabar(PR.malha("haste", P.reshape(-1, 3), faces, PR.mat(m, "cinza_mortalha__madeira"), uvs), 33, wn=False)
    ob.data.validate()
    obs = [ob]
    # toco de galho cortado do nó 3: Ø 24, 30 de comprimento, para fora e para trás
    C = V.Caixa((-62, -6, 1380), (4, 62, 1440), 1.2)
    d = np.array([math.cos(math.radians(125)), math.sin(math.radians(125)), 0.42])
    d /= np.linalg.norm(d)
    c0 = np.array([-14, 10, 1398.0])
    q = [C.X - c0[0], C.Y - c0[1], C.Z - c0[2]]
    t = sum(q[k] * d[k] for k in range(3))
    rad = np.sqrt(np.maximum(sum((q[k] - t * d[k]) ** 2 for k in range(3)), 0))
    casca = 12.0 + 1.0 * np.sin(5 * np.arctan2(q[2], q[0])) + 4.0 * np.exp(-((t - 16) / 9) ** 2)
    f = V.smax(rad - casca, t - 47 + 0.35 * q[0], 1.5)
    f = np.maximum(f, 12 - t)
    f = np.maximum(f, -(np.abs(rad - 6.5) - 0.9 + 50 * (t < 43)))     # anel de crescimento na face cortada
    obs.append(_pronto("toco", V.malhar(f, C, alisa=0.5), 110, PR.mat(m, "cinza_mortalha__madeira"), 40))
    _marca(ob, "haste", l=np.tile([float(talhos), 0.0], (len(ob.data.vertices), 1)))      # os cortes são pintados
    _marca(obs[1], "toco")
    return obs


def _sobre(arv, tr, z, a, folga, r=60.0, perto=()):
    """Ponto (m) a `folga` mm da malha real, na direção do ângulo `a`."""
    fora, eixo = _m(tr.ponto(z, a, r)), _m(tr.ponto(z, a, 0.0))
    d = Vector(eixo - fora).normalized()
    h = arv.ray_cast(Vector(fora), d, 0.1)
    p = h[0] if h[0] is not None else Vector(_m(tr.ponto(z, a, 20.0)))
    for dz, da in perto:                                       # o mais alto da vizinhança: nada fura
        f2, e2 = Vector(_m(tr.ponto(z + dz, a + da, r))), Vector(_m(tr.ponto(z + dz, a + da, 0.0)))
        g = arv.ray_cast(f2, (e2 - f2).normalized(), 0.1)
        if g[0] is not None and (g[0] - e2).length > (p - Vector(eixo)).length:
            p = Vector(eixo) - d * (g[0] - e2).length
    return p - d * folga / 1000


def _arvore(ob):
    return BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())


def talhos_tabela(n=41):
    """Os cortes a faca da face da frente, um por irmão: 4 grupos de 10 e um sozinho em z 560. Linhas de
    (z, x do meio, meio comprimento, meia altura, inclinação, fundo), em mm na superfície da haste; x = 0
    é a frente. O 10º de cada grupo é mais comprido, como quem fecha a dezena. Vão na textura."""
    rg = np.random.default_rng(41)
    z_t = [1040 - g * 110 - 9.0 * k for g in range(4) for k in range(10)][:n - 1] + [560.0]
    out = []
    for i, z in enumerate(z_t):
        fecha = i % 10 == 9 or i == len(z_t) - 1
        meia = 14.5 if fecha else 9.5 + rg.normal(0, 1.7)
        out.append((z + rg.normal(0, 0.7), rg.normal(0, 1.4), meia, float(np.clip(rg.normal(2.5, 0.55), 1.7, 3.5)) * (1.25 if fecha else 1),
                    float(np.clip(rg.normal(0.10, 0.13), -0.2, 0.42)), float(np.clip(rg.normal(1.6, 0.4), 0.9, 2.4))))
    return np.array(out, np.float32)


def pega(m, z0=1062.0, z1=1250.0, r_pega=18.5):
    """Tira de couro em hélice, cada volta monta na de baixo (o beiço chega a r_pega). [couro, cordões]"""
    PR = _pr()
    couro = PR.mat(m, "cinza_mortalha__couro")
    passo, seg = 21.5, 12
    n = int((z1 - z0 + passo) / passo * seg)
    vs, fs, uvs = [], [], []
    s = 0.0
    for i in range(n + 1):
        a = 2 * math.pi * i / seg
        z = z0 - passo + passo * i / seg
        o = 0.9 * math.sin(a * 0.37) + 0.5 * math.sin(a * 1.3)
        for dz, r in ((passo + 1.5, r_pega - 0.9), (o + 1.0, r_pega + 0.7), (o - 0.4, r_pega - 0.7)):
            zz = min(max(z + dz, z0), z1)
            vs.append(_m((r * math.cos(a), r * math.sin(a), zz)))
        s = a * r_pega / 1000
        if i:
            b = 3 * i
            q = (s - 2 * math.pi * r_pega / 1000 / seg, s)
            for k, (v0, v1) in enumerate(((0.024, 0.002), (0.002, 0.0))):
                fs.append((b - 3 + k, b - 3 + k + 1, b + k + 1, b + k))
                l = int(i * 3 / (n + 1))                                 # 3 ilhas
                y = -l * 0.03
                uvs.append([(q[0], v0 + y), (q[0], v1 + y), (q[1], v1 + y), (q[1], v0 + y)])
    # descarta o que colapsou nas pontas
    ok = [k for k, f in enumerate(fs) if (Vector(vs[f[0]]) - Vector(vs[f[1]])).length + (Vector(vs[f[2]]) - Vector(vs[f[3]])).length > 1e-5]
    tira = PR.acabar(PR.malha("pega", vs, [fs[k] for k in ok], couro, [uvs[k] for k in ok]), 40, wn=False)
    obs = [tira]
    for z in (z0, z1):                                                     # cordão boleado, um pouco torto
        pts = [Vector(_m((19.0 * math.cos(a), 19.0 * math.sin(a), z + 0.8 * math.sin(a + z)))) for a in
               [2 * math.pi * k / 14 for k in range(14)]]
        obs.append(PR.acabar(PR.varrer("cordao", pts, PR.circulo(5, 0.3, 0.6, 1.0), couro, escala=0.0042, fechado=True, tampas=False), 80, wn=False))
    return [_marca(o, "pega") for o in obs]


# voltas do linho, da de baixo para a de cima: altura (0 a 1), meia largura (mm), fase e quanto sobe (mm)
VOLTAS_LINHO = ((0.52, 17, 0.9, 7), (0.18, 14, 2.6, -8), (0.80, 14, 4.0, -6), (0.40, 13, 5.4, 10), (0.62, 12, 1.7, -10))
Z_LINHO = (1498.0, 1584.0)


def linho(m, madeira=None, z0=Z_LINHO[0], z1=Z_LINHO[1], pontas=((1362.0, -2.00, 0.75), (1418.0, -1.35, 0.55)), tronco=None):
    """Pano do abade: voltas montadas umas nas outras, com vinco, e 2 pontas gastas coladas na haste."""
    PR = _pr()
    pano = PR.mat(m, "cinza_mortalha__linho")
    tr = tronco or Tronco()
    zs, na = np.arange(z0, z1 + 0.1, 1.5), 72
    A = np.arange(na) * 2 * math.pi / na
    Z, A = np.meshgrid(zs, A, indexing="ij")
    R = np.full(Z.shape, 20.6)
    for t, meia, fase, inc in VOLTAS_LINHO:
        c = z0 + t * (z1 - z0) + inc * np.sin(A + fase)
        d = np.abs(Z - c) - meia
        dentro = 1 - V.liso(-1.2, 0.6, d)
        vinco = 0.55 * np.sin((Z - c) / 3.1 + 2.0 * np.sin(A + fase)) * V.liso(-2, -6, d)
        beira = 0.7 * np.exp(-((d + 2.0) / 1.3) ** 2)
        R = R * (1 - dentro) + (np.maximum(R, 20.8) * 0.55 + 20.9 * 0.45 + 1.7 + vinco + beira) * dentro
    R -= 1.6 * (1 - V.liso(0, 5, np.minimum(Z - z0, z1 - Z)))
    obs = [_marca(_casca("linho", tr, zs, R, 520, pano, angulo_vivo=34), "linho")]
    arv = _arvore(madeira) if madeira else None
    for k, (zf, a0, torce) in enumerate(pontas):
        n, vs, fs, uvs = 11, [], [], []
        for i in range(n + 1):
            t = i / n
            z = z0 + 8 + (zf - z0 - 8) * t
            larg = 9.5 * (1 + 0.22 * t) * (1 + 0.16 * math.sin(8 * t + 2 * k))
            a = a0 + torce * t + 0.16 * math.sin(6 * t + 2 * k)
            onda = 0.8 + 3.4 * math.sin(math.pi * min(1, t * 1.15)) * (0.6 + 0.4 * math.sin(9 * t + k)) + 3.0 * t ** 3
            for s, alto in ((-1, 0.6 + 1.2 * t), (-0.35, 2.4), (0.3, 0.3), (1, 1.4)):   # dobra ao comprido
                dente = (0, 9.0, -7.0, 5.0)[int(round((s + 1) * 1.5))] if i == n else 0.0
                vs.append(_sobre(arv, tr, z + dente + s * 5 * torce, a + s * larg / 21.0, max(0.3, onda) + alto) if arv else
                          _m(tr.ponto(z + dente, a + s * larg / 21.0, 21.6 + onda + alto)))
        for i in range(n):
            for j in range(3):
                b = 4 * i + j
                f = (b, b + 4, b + 5, b + 1)
                fs.append(f)
                uvs.append([((q % 4) * 0.007, -(q // 4) * abs(zf - z0) / n / 1000 + 0.3 * k) for q in f])
        ob = PR.malha("ponta", vs, fs, pano, uvs)
        _marca(ob, "ponta", l=[(2 * (i % 4) / 3 - 1, (i // 4) / n) for i in range(len(vs))])     # (-1 a 1 na largura, 0 a 1 até a ponta)
        md = ob.modifiers.new("s", "SOLIDIFY")
        md.thickness, md.offset = 0.0018, 1.0
        PR._aplicar_mods(ob)
        obs.append(PR.acabar(ob, 50, wn=False))
    return obs


# ==========================================================================
# Ferro: ponteira, virola, gancho
# ==========================================================================

def _martelo(C, passo=9.0, fundo=0.8, semente=5):
    """Marca de martelo: bacias rasas que se encontram em quina."""
    rg = np.random.default_rng(semente)
    lo = np.array([a[0] for a in C.ax])
    hi = np.array([a[-1] for a in C.ax])
    n = max(8, int(np.prod((hi - lo) / passo)))
    d, _ = cKDTree(lo + rg.random((n, 3)) * (hi - lo)).query(np.stack([C.X.ravel(), C.Y.ravel(), C.Z.ravel()], 1))
    d = d.reshape(C.X.shape).astype(np.float32) / passo
    return fundo * (np.clip(d, 0, 1.1) ** 2 - 0.35)


def ponteira(m, tris=420, tronco=None):
    """Sapata da pá dobrada em volta da madeira: cunha com fio gasto, chapa que monta na outra na frente,
    beiço e 2 aletas cravadas que sobem pela haste."""
    tr = tronco or Tronco()
    C = V.Caixa((-42, -32, -2), (42, 32, 128), 1.0)
    X, Y, Z = C.X, C.Y, C.Z
    fio = 1.0 + 2.4 * V.liso(2, 24, X) + 1.3 * np.sin(X / 5.5) * V.liso(30, 0, np.abs(X + 6))      # comido de um lado
    larg = 25.5 + 5.0 * V.liso(2, 24, Z) - 0.10 * np.maximum(Z - 28, 0)
    lados = np.maximum(np.abs(X) - larg, (np.abs(Y) - (4.2 + 0.40 * Z)) * 0.93)
    f = V.smax(lados, np.hypot(X / 1.25, Y) - 25.5, 5.0)                 # planos de bigorna, com quina viva
    f = V.smax(f, fio - Z, 1.2)
    f = np.maximum(f, Z - 66)
    f = f + _martelo(C, 13, 0.7, 7)
    dobra = X + 6 - 0.20 * (Z - 30)                                       # a chapa de fora, na frente
    f = np.minimum(f, np.maximum(np.maximum(f - 2.4, dobra), np.maximum(Y + 2, 9 - Z)))
    f = np.minimum(f, np.hypot(np.maximum(np.hypot(X / 1.06, Y) - 24.0, 0), np.maximum(np.abs(Z - 65.5) - 3.0, 0)) - 2.4)   # beiço
    x0 = X - tr.cx(np.clip(Z, 66, 200))
    y0 = Y - tr.cy(np.clip(Z, 66, 200))
    rr = np.hypot(x0, y0)
    for s in (1, -1):
        meia = 9.0 - 6.5 * np.clip((Z - 104) / 17, 0, 1) ** 2
        ap = np.maximum(np.abs(rr - 21.6) - 2.0, np.maximum(np.abs(y0) - meia, np.maximum(-x0 * s, np.maximum(60 - Z, Z - 121))))
        f = np.minimum(f, ap)
    obs = [_pronto("ponteira", V.malhar(f, C, alisa=0.4), tris, m["ferro"], 32)]
    for s in (1, -1):
        c = (float(tr.cx(98)) + s * 23.4, float(tr.cy(98)), 98)
        obs.append(_cravo(m, V.rebite(_m(c), (s, 0, 0), 5.6, 3.4, 6)))
    _marca(obs[0], "ponteira")
    return obs


def _cravo(m, vf):
    PR = _pr()
    ob = V.objeto("cravo", [vf], m["ferro"])
    PR.uv_smart(ob, 80)
    return _marca(PR.acabar(ob, 45, wn=False), "cravo")


def virola(m, z0=1795.0, z1=1835.0, r=26.0, tris=330):
    """Colar de ferro martelado: 2 lábios, a volta que monta sobre si mesma, 4 cravos."""
    C = V.Caixa((-36, -36, z0 - 4), (36, 36, z1 + 4), 1.0)
    rad, an = np.hypot(C.X, C.Y), np.arctan2(C.Y, C.X)
    volta = ((an - math.radians(150)) / (2 * math.pi)) % 1.0
    corpo = r - 0.9 + 1.7 * volta
    f = V.smax(rad - corpo, np.maximum(z0 + 1 - C.Z, C.Z - z1 + 1), 1.0)
    for za, s in ((z0 + 3.6, 1), (z1 - 3.6, -1)):
        labio = np.hypot(np.maximum(rad - (r - 0.6 + 1.0 * volta), 0), np.maximum(np.abs(C.Z - za - 0.7 * np.sin(2 * an + s)) - 1.6, 0)) - 2.3
        f = np.minimum(f, labio)                               # sem solda: a junta lábio-corpo fica viva
    f += _martelo(C, 9, 0.9, 11)
    cravos = []
    for k in range(4):
        a = math.radians(20 + 90 * k + (6, -9, 4, 12)[k])
        c = ((r + 0.2) * math.cos(a), (r + 0.2) * math.sin(a), (z0 + z1) / 2 + (1.5, -2, 0.5, 2)[k])
        cravos.append(V.rebite(_m(c), (math.cos(a), math.sin(a), 0.0), 5.4, 3.6, 6))
    ob = _pronto("virola", V.malhar(f, C, alisa=0.45), tris, m["ferro"], 34)
    return [_marca(ob, "virola")] + [_cravo(m, c) for c in cravos]


def gancho(m, pts=((0, -18, 1804), (0, -30, 1813), (0, -44, 1817), (0, -58, 1813), (0, -72, 1808.5), (0, -83, 1813), (0, -87, 1823), (0, -81, 1830)),
           lado=11.0):
    """Barra quadrada forjada, torcida no meio, que desce, vira para cima e enrola a ponta: a argola do sino
    descansa no fundo dela (SINO)."""
    PR = _pr()
    p = V.curva(np.array(pts, float), 4.0)
    n = len(p)
    ps = [Vector(_m(q)) for q in p]
    k = np.linspace(0, 1, n)
    larg = lado * (1.05 - 0.50 * k ** 1.6)
    larg[-1] *= 0.55
    giro = 2 * math.pi * 0.75 * V.liso(0.08, 0.50, k)
    e = 0.5
    perfil = [(-e, -e), (e, -e), (e, e), (-e, e)]
    ob = PR.varrer("gancho", ps, perfil, m["ferro"], escala=list(larg / 1000), ref=(1, 0, 0))
    co = ob.data.vertices                                     # torção: gira cada anel no plano dele
    for i in range(n):
        t = (ps[min(i + 1, n - 1)] - ps[max(i - 1, 0)]).normalized()
        rot = Matrix.Rotation(float(giro[i]), 3, t)
        for j in range(4):
            v = co[i * 4 + j]
            v.co = ps[i] + rot @ (v.co - ps[i])
    ob.data.update()
    obs = [PR.acabar(ob, 35, wn=True)]
    # rosca de chapa onde o gancho entra na virola
    base = PR.torno("roseta", [(0.0100, 0.0), (0.0105, 0.0020), (0.0078, 0.0040), (0.0, 0.0046)], m["ferro"], lados=8)
    d = Vector((0, -1, 0.25)).normalized()
    PR.transformar(base, Matrix.Translation(_m((0, -25.0, 1807))) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4())
    obs.append(PR.acabar(base, 40, wn=False))
    return [_marca(o, "gancho") for o in obs]


# ==========================================================================
# Vértebras
# ==========================================================================

def campo_vertebra(C, L, W, D, E, T, semente=0, quebra=None):
    """Campo (mm) de uma vértebra: Y = eixo da coluna (+ = seguinte), Z = para fora (espinho), X = lado.
    Corpo de carretel com lábio, ombro do arco com o vão do forame, transversos em cabeça e espinhoso em garra,
    tudo caído para -Y (o começo da curva). Poucas formas grandes: é o que sobra com ~300 triângulos."""
    rg = np.random.default_rng(100 + semente)
    P = X, Y, Z = C.X, C.Y, C.Z
    ax = np.abs(X)
    Q = (ax, Y, Z)
    h, k = L / 2, W / 44.0                                    # k: escala das soldas e raios
    # corpo: cintura funda e lábio vivo, mais grosso na ponta de baixo
    rx, rz, zc = W * 0.50, D * 0.50, -0.14 * D
    y = Y / h
    rr = 0.68 + 0.27 * np.abs(np.clip(y, -1.2, 1.2)) ** 2.0 - 0.03 * y
    rr = rr + 0.075 * V.liso(0.70, 0.80, np.abs(y))           # degrau do lábio
    el = np.sqrt((X / rx) ** 2 + ((Z - zc) / rz) ** 2 + 1e-6)
    corpo = (el - rr) * min(rx, rz) * 0.92
    corpo = V.smax(corpo, np.abs(Y) - h + 2.0 * k * np.clip(1 - el / 0.8, 0, 1), 1.8 * k)
    # ombro do arco: sela larga nas costas do corpo, de onde saem os três processos
    arco = V.elipsoide(X, Y + 0.02 * L, Z - 0.36 * D, 0.33 * W, 0.36 * L, 0.26 * D)
    d = V.smin(corpo, arco, 4 * k)
    # facetas: duas orelhas que montam na vértebra seguinte
    d = V.smin(d, _capsula(Q, (0.17 * W, 0.12 * L, 0.42 * D), (0.22 * W, 0.56 * L, 0.46 * D), 5.6 * k, 4.4 * k, (1, 1, 1)), 3.5 * k)
    # transversos: caem 20 a 30 graus e acabam em cabeça
    for s in (1, -1):
        t2 = T / 2 * (1 + rg.normal(0, 0.05))
        toco = quebra == ("t", s)
        if toco:
            t2 = 0.40 * T
        dx = t2 - 0.24 * W
        q = (X * s, Y, Z)
        p1 = (t2 - 5 * k, 0.05 * L - dx * (0.48 + rg.normal(0, 0.06)), 0.26 * D + dx * 0.16)
        tr = _capsula(q, (0.20 * W, 0.07 * L, 0.22 * D), p1, 8.2 * k, 5.0 * k, (1, 0.8, 1.1))
        if toco:
            tr = np.maximum(tr, q[0] - p1[0] + 0.5 * Y + 1.4 * np.sin(Y / 1.9))
        else:
            tr = V.smin(tr, V.elipsoide(q[0] - p1[0], q[1] - p1[1], q[2] - p1[2], 6.6 * k, 7.4 * k, 5.4 * k), 3 * k)
        d = V.smin(d, tr, 6 * k)
    # espinhoso: garra em lâmina (larga de lado, fina de frente), quilha viva por cima, caída
    if E > 1:
        cai = math.tan(math.radians(28 + rg.normal(0, 4)))
        zp = D / 2 + E
        p0 = np.array((0.0, 0.10 * L, 0.36 * D))
        p2 = np.array((rg.normal(0, 1.5), 0.10 * L - (zp - 0.36 * D) * cai - 0.10 * E, zp - 3.4))
        p1 = (p0 + p2) / 2 + np.array((0, 0.13 * E, 0.05 * E))
        esc = (1.7, 1, 1)
        kk = max(k, 0.75)
        esp = V.smin(_capsula(P, p0, p1, 14.0 * k, 9.6 * kk, esc), _capsula(P, p1, p2, 9.6 * kk, 3.0 * kk, esc), 3)
        esp = V.smin(esp, V.elipsoide(X - p2[0], Y - p2[1], Z - p2[2] + 1, 3.2 * kk, 4.6 * kk, 6.4 * kk), 2.5)
        if quebra == "e":                                      # ponta partida, corte em dentes
            esp = np.maximum(esp, (Z - (D / 2 + 0.62 * E)) - 0.55 * (Y - p1[1]) + 1.7 * np.sin(Y / 2.2))
        d = V.smin(d, esp, 7 * k)
    # forame: vão escuro entre o corpo e o arco, dos dois lados, aberto para a vértebra seguinte
    d = V.smax(d, -_capsula(Q, (0.60 * W, 0.40 * L, 0.10 * D), (0.24 * W, 0.42 * L, 0.10 * D), 5.2 * k, 4.2 * k), 1.6 * k)
    return d + 0.30 * V.ruido(d.shape, 9.0 / C.vox, semente)


def vertebra(m, L, W, D, E, T, semente=0, quebra=None, tris=240, mt=None, osso="osso__velho", ordem=None):
    """Vértebra solta (origem no meio, Y = eixo, +Z = espinho), em metros; `mt` leva ao lugar. `ordem` (1 = a
    que sai da madeira) diz ao pintor quanto dela ainda é madeira."""
    PR = _pr()
    C = V.Caixa((-T / 2 - 9, -L / 2 - E * 0.75 - 9, -D / 2 - 9), (T / 2 + 9, L / 2 + 11, D / 2 + E + 7), 1.15 if W > 34 else 0.95)
    dz = V.malhar(campo_vertebra(C, L, W, D, E, T, semente, quebra), C, alisa=0.6)
    ob = V.reduzir("vertebra", dz, tris, PR.mat(m, osso), angulo_vivo=50)
    # a redução corta as pontas em tampa chata: o vértice mais perto volta à ponta de verdade
    co = np.array([v.co for v in ob.data.vertices])
    pontas = [(1, 0, 0), (-1, 0, 0)] + ([(0, -0.35, 1)] if E > 1 else [])
    for d in pontas:
        if quebra == "e" and d[2] or quebra and quebra[0] == "t" and d[0] == quebra[1]:
            continue
        alvo = dz.V[int((dz.V @ np.array(d, float)).argmax())]
        i = int(np.linalg.norm(co - alvo, axis=1).argmin())
        ob.data.vertices[i].co = alvo + np.array(d) * 0.0012
    PR.uv_smart(ob, 66)
    c = _coords(ob)
    if mt is not None:
        PR.transformar(ob, mt)
    return _marca(ob, semente + 1 if ordem is None else ordem, c=c)


def _curva_uz():
    p = V.curva(np.array(CURVA, float), 1.5)
    return p


def lugar_na_curva(u, z):
    """Matriz (metros) da vértebra no plano da curva: Y = tangente, Z = para fora, X = lado."""
    c = _curva_uz()
    i = int(np.argmin(np.hypot(c[:, 0] - u, c[:, 1] - z)))
    t = c[min(i + 12, len(c) - 1)] - c[max(i - 12, 0)]
    t /= np.linalg.norm(t)
    o = np.array([-t[1], t[0]])
    if o @ (np.array([u, z]) - np.array(MIOLO)) < 0:
        o = -o
    T3 = Vector((U_XY[0] * t[0], U_XY[1] * t[0], t[1])).normalized()
    O3 = Vector((U_XY[0] * o[0], U_XY[1] * o[0], o[1]))
    O3 = (O3 - O3.dot(T3) * T3).normalized()
    return _pr().matriz_eixos(T3.cross(O3), T3, O3, _m(_uz(u, z)))


def curva_espinha(m, vertebras=VERTEBRAS, quebras={3: "e", 5: ("t", -1), 7: ("t", 1)}, tris=(430, 260)):
    """As 10 vértebras, o anel do Tomé com a luz e o tutano escuro. [ossos..., tutano, luz]
    A coluna inteira usa `osso__velho`: o pintor passa da madeira para o osso pelo número da vértebra."""
    PR = _pr()
    obs = []
    n = len(vertebras)
    rg = np.random.default_rng(9)
    c = _curva_uz()
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
    comp = np.array([v[0] for v in vertebras])
    s0 = 24.0                                              # antes da 1ª, um toco de madeira
    k = (s[-1] - 17.0 - s0) / comp.sum()                    # a fileira acaba onde começa o anel
    centros = s0 + (np.cumsum(comp) - comp / 2) * k
    for i, (L, W, D, E, T) in enumerate(vertebras):
        folga = 5.0
        L = L * k
        u, z = c[int(np.searchsorted(s, centros[i]))]
        mt = lugar_na_curva(u, z) @ Matrix.Rotation(math.radians(rg.normal(0, 5)), 4, "Y")
        alvo = int(tris[0] + (tris[1] - tris[0]) * i / (n - 1))
        obs.append(vertebra(m, L - folga, W, D, E, T, i, quebras.get(i), alvo, mt))
    # vértebra 11: anel com dois cornichos, face virada para v
    C = V.Caixa((-13, -28, -26), (13, 24, 28), 0.9)
    rad = np.hypot(C.Y, C.Z)
    f = np.hypot((rad - 13.5) / 1.0, C.X / 1.35) - 4.8
    f = V.smin(f, _capsula((np.abs(C.X), C.Y, C.Z), (2, 0, 16), (6, -4, 23), 3.8, 2.6), 3)
    f = V.smin(f, _capsula((C.X, C.Y, C.Z), (0, -14, 0), (0, -22, 0), 6.5, 6.5), 3)
    f = V.smax(f, -(rad - 9.0), 0.8) + 0.35 * V.ruido(f.shape, 6, 77)
    mt = lugar_na_curva(*c[-1])
    ob = V.reduzir("tome", V.malhar(f, C, alisa=0.5), 200, m["osso"], angulo_vivo=44)
    PR.uv_smart(ob, 66)
    q = _coords(ob)
    obs.append(_marca(PR.transformar(ob, mt), "anel", c=q))
    # tutano: dentro dos corpos, um pouco menor que a cintura; escurece os vãos
    c = c[(c[:, 1] > 1806) | (c[:, 0] > 0)]
    idx = np.linspace(0, len(c) - 22, 15).astype(int)
    pts = []
    for i in idx:
        M = lugar_na_curva(*c[i])
        pts.append(M @ Vector((0, 0, -0.0045)))
    tut = PR.acabar(PR.tubo("tutano", pts, [0.0125 - 0.0060 * i / 14 for i in range(15)], PR.mat(m, "cinza_mortalha__madeira"), lados=6), 80, wn=False)
    pts = np.array(pts)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    q, l, _ = _ao_da_linha(_coords(tut), pts, s, s / s[-1])
    obs.append(_marca(tut, "tutano", c=q, l=l))
    luz = PR.acabar(PR.esfera("luz_tome", (0, 0, 0), (0.0028, 0.0094, 0.0094), m["espectral"], 8, 4), 80, wn=False)
    q = _coords(luz)[:, [1, 2, 0]] / 0.0094                 # (no disco, no disco, fundo), 1 = beira
    obs.append(_marca(PR.transformar(luz, mt), "luz_anel", c=q))
    return obs


# ==========================================================================
# Crânio do Abade Ourique
# ==========================================================================

def matriz_cranio(centro, escala, queixo, tombo):
    return (Matrix.Translation(_m(centro)) @ Matrix.Rotation(math.radians(tombo), 4, "Y")
            @ Matrix.Rotation(math.radians(queixo), 4, "X"))


def _fita(PR, nome, pts, normais, larg, esp, material):
    """Tira de couro com a beira virada (seção em 6 pontos), colada no caminho."""
    w, e = larg / 2, esp
    perfil = [(0.0, -w), (e * 0.9, -w * 0.94), (e * 0.55, 0.0), (e * 0.9, w * 0.94), (0.0, w)]
    return PR.acabar(PR.varrer(nome, pts, perfil, material, normais=normais, tampas=True), 38, wn=False)


def relevo_cranio(p, d):
    """Escultura do crânio do abade (m, escala 1): linha temporal, arcada viva, fossa do canino e as três
    suturas abertas (coronal, sagital, lambdoide). São elas que tiram a cara de bola da calota."""
    PR = _pr()
    q = PR.s_espelho(p)
    x, y, z = q[..., 0], q[..., 1], q[..., 2]
    linha = [(0.049, -0.068, 0.018), (0.053, -0.050, 0.044), (0.056, -0.018, 0.063), (0.058, 0.026, 0.066), (0.061, 0.066, 0.046),
             (0.060, 0.082, 0.014)]
    d = PR.s_une(d, *[PR.s_capsula(q, a, b, 0.0030, 0.0030) for a, b in zip(linha, linha[1:])], k=0.009)
    d = PR.s_cava(d, PR.s_elipsoide(q, (0.083, 0.012, 0.022), (0.0150, 0.050, 0.034)), k=0.010)          # têmpora chata
    d = PR.s_cava(d, PR.s_elipsoide(q, (0.028, -0.090, -0.036), (0.009, 0.008, 0.009)), k=0.006)        # fossa do canino
    d = PR.s_une(d, PR.s_capsula(q, (0.014, -0.0870, 0.0150), (0.046, -0.0700, 0.0185), 0.0058, 0.0050), k=0.005)   # arcada
    alto = np.clip((z - 0.030) / 0.02, 0, 1)
    zz = 0.0022 * np.sin(x / 0.0021) + 0.0012 * np.sin(x / 0.0009)
    cor = np.abs(y + 0.018 - 0.25 * x + zz)                                   # coronal, de têmpora a têmpora
    sag = np.abs(p[..., 0] + 0.0020 * np.sin(y / 0.0022)) + 1.0 * (y < -0.018) + 1.0 * (y > 0.084)
    lam = np.abs((z - 0.066) + 0.95 * x + 0.0022 * np.sin(x / 0.0021)) / 1.38 + 1.0 * (y < 0.05)
    c = np.minimum(np.minimum(cor + 1.0 * (1 - alto), sag + 1.0 * (z < 0.03)), lam + 1.0 * (z < 0.0))
    d = d + 0.0017 * np.exp(-(c / 0.0019) ** 2)
    return d + 0.0007 * np.sin(p[..., 0] * 90 + 1.0) * np.sin(p[..., 1] * 75) * np.sin(p[..., 2] * 80 + 2)


def cranio_atado(m, centro, escala=0.92, queixo=12, tombo=8, tris=1900, atado=True):
    """Crânio com a mandíbula fechada por uma tira de couro (sob o queixo, têmporas, alto) e órbitas acesas.
    Devolve (objetos, BVH do osso, matriz)."""
    PR = _pr()
    M = matriz_cranio(centro, escala, queixo, tombo)
    s = escala
    cr = PR.cranio("cranio_abade", PR.mat(m, "osso"), s, True, alvo_tris=tris, vazio=m["tinta_preta"], fecha=0.0075 if atado else 0.0,
                   relevo=relevo_cranio, passo=0.0017 * s)
    # o fundo das órbitas e do nariz fica no MESMO osso (a sombra e a luz são pintadas, sem recorte preto)
    for pl in cr.data.polygons:
        pl.material_index = 0
    while len(cr.data.materials) > 1:
        cr.data.materials.pop(index=len(cr.data.materials) - 1)
    q = _coords(cr) / s
    _marca(PR.transformar(cr, M), "cranio", c=q)
    arv = BVHTree.FromObject(cr, bpy.context.evaluated_depsgraph_get())
    obs = [cr]
    for k in (1, -1):
        c, r = np.array((k * OLHO[0], OLHO[1], OLHO[2])) * s, (0.0104, 0.0042, 0.0090)
        o = PR.esfera("orb", c, r, m["espectral"], 8, 5)
        q = ((_coords(o) - c) / np.array(r))[:, [0, 2, 1]]
        obs.append(_marca(PR.acabar(PR.transformar(o, M), 80, wn=False), "olho", c=q))
    if atado:
        couro = PR.mat(m, "cinza_mortalha__couro")
        meio = [(0.0, -0.052, -0.120), (0.022, -0.050, -0.116), (0.044, -0.030, -0.092), (0.064, -0.016, -0.052),
                (0.074, -0.010, -0.018), (0.076, -0.004, 0.018), (0.066, 0.004, 0.062), (0.036, 0.010, 0.098), (0.0, 0.012, 0.108)]
        cam = [Vector((-x, y, z)) * s for x, y, z in meio[::-1]] + [Vector(p) * s for p in meio[1:]]
        cam = PR.suavizar_caminho(cam, 3)
        # fita esticada: passa por cima dos vãos (casco), não entra na fossa da têmpora
        pp, nn = [], []
        for p in cam:
            q = M @ p
            fora = (M.to_3x3() @ Vector((p.x, 0, p.z + 0.01 * s))).normalized()
            hit = arv.ray_cast(q + fora * 0.05, -fora, 0.10)
            pp.append(hit[0] if hit[0] is not None else q)
            nn.append(fora)
        r = np.array([(a - M.translation).dot(n) for a, n in zip(pp, nn)])
        for _ in range(12):                                   # só estica para fora
            m1 = (np.roll(r, 1) + np.roll(r, -1)) / 2
            m1[0], m1[-1] = r[0], r[-1]
            r = np.maximum(r, m1)
        pp = [a + n * (rr - (a - M.translation).dot(n) + 0.0004) for a, n, rr in zip(pp, nn, r)]
        obs.append(_fita(PR, "tira", pp, nn, 0.021, 0.0032, couro))
        # nó no alto da cabeça: laço curto e 2 pontas caídas para trás
        topo, n0 = pp[0], nn[0]
        for a, L in ((0.5, 0.036), (-0.7, 0.028)):
            d = M.to_3x3() @ Vector((math.sin(a) * 0.6, 1, 0)).normalized()
            q = [topo + n0 * 0.003, topo + d * 0.010 + n0 * 0.008, topo + d * L * 0.7 + n0 * 0.003, topo + d * L - n0 * 0.006]
            q = [x if arv.find_nearest(x)[3] > 0.002 else x + n0 * 0.004 for x in q]
            obs.append(_fita(PR, "no", q, [n0] * 4, 0.011, 0.0026, couro))
        for o in obs[3:]:
            _marca(o, "tira")
    return obs, arv, M


# ==========================================================================
# Raiz: a cabeça nasce da haste
# ==========================================================================

GARRAS = (([(-12, 44, -92), (-30, 66, -45), (-58, 48, -2), (-68, 12, 42), (-46, -26, 86), (-24, -56, 80)], 12.5, 3.2),
          ([(12, 44, -92), (32, 66, -45), (60, 44, -8), (71, 22, 26), (62, 10, 62)], 11.0, 3.0),
          ([(-2, 48, -92), (-6, 90, -30), (-16, 104, 20), (-30, 88, 66), (-22, 62, 92)], 11.0, 2.8),
          ([(6, 48, -92), (14, 88, -34), (30, 96, 10), (48, 78, 46)], 10.0, 2.6))


def raiz(m, arv_cranio=None, M_cranio=None, escala=0.92, dedos=True, garras=GARRAS, tris=1200,
         pescoco=((0, 0, 1796), (3, 1, 1822), (13, 6, 1852), (25, 8, 1892), (30, 2, 1930))):
    """Madeira acima da virola: pescoço que entra no crânio, dedos que abraçam as 2 primeiras vértebras e
    garras que seguram a calota. Um campo só: tudo solda e sai torcido do mesmo tronco."""
    PR = _pr()
    trilhas = [(V.curva(np.array(pescoco, float), 1.5), 17.5, 12.5, 1.0)]
    if dedos:
        c = _curva_uz()
        i = int(np.searchsorted(np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))]), 34))
        trilhas.append((np.vstack([V.curva(np.array([[0, 0, 1794.0], _uz(*c[8])]), 1.5)] + [_uz(*q)[None] for q in c[9:i]]), 19.5, 16.0, 1.0))
        # em volta da curva: ângulo (0 = lado +X da vértebra, 90 = espinho), até onde sobe (mm), raio
        c = _curva_uz()
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
        for a0, gira, ate, r in ((18, 34, 150, 11.0), (64, -22, 74, 9.5), (118, 26, 92, 10.0), (162, -30, 138, 11.0), (222, 26, 120, 10.0), (-42, -22, 104, 9.5)):
            pts = [np.array([4.0 * math.cos(math.radians(a0)), 3.0, 1792.0])]
            for q in np.linspace(16, ate + 10, 9):
                i = int(np.searchsorted(s, q))
                M = lugar_na_curva(*c[i])
                t = q / (ate + 10)
                W = np.interp(q, [0, 60, 130], [52, 54, 52])
                D = np.interp(q, [0, 60, 130], [42, 43, 42])
                a = math.radians(a0 + gira * t + 9 * math.sin(q / 17 + a0))
                f = V.liso(0, 0.3, t)
                ex, ez = (W * 0.43 + 3.5) * (0.50 + 0.50 * f), (D * 0.52 + 3.0) * (0.50 + 0.50 * f)
                loc = Vector((ex * math.cos(a), 0, ez * math.sin(a) - D * 0.10)) / 1000
                pts.append(np.array(M @ loc) * 1000 + np.array([0, 0, PEGA_Z]))
            trilhas.append((V.curva(np.array(pts), 1.5), r, 2.6, 1.0))
    if arv_cranio is not None and garras:
        for loc, r0, r1 in garras:
            p = [np.array(M_cranio @ (Vector(q) * escala / 1000)) for q in loc]
            p = np.vstack([[_m((loc[0][0] * 0.4 + 4, 4, 1838))], np.array(p)])
            d = V.curva(p * 1000, 2.0) / 1000
            r = _raios_ao_longo(d, r0, r1, 0.9)
            for i in range(len(d)):                          # encosta no osso, meio raio para fora
                if i / len(d) < 0.16:
                    continue
                h, nrm, _, dist = arv_cranio.find_nearest(Vector(d[i]))
                alvo = np.array(h + nrm * (r[i] * 0.62 / 1000))
                d[i] += (alvo - d[i]) * V.liso(0.16, 0.34, i / len(d))
            from scipy.ndimage import gaussian_filter1d
            d = gaussian_filter1d(d, 2.0, axis=0, mode="nearest")
            trilhas.append((d * 1000 + np.array([0, 0, PEGA_Z]), r0, r1, 0.9))
    todos = np.vstack([t[0] for t in trilhas])
    lo, hi = todos.min(0) - 22, todos.max(0) + 22
    lo[2] = 1790
    C = V.Caixa(lo, hi, 1.45)
    f = None
    for p, r0, r1, pot in trilhas:
        r = _raios_ao_longo(p, r0, r1, pot)
        r = r * (1 + 0.09 * np.sin(np.arange(len(p)) / 7.0 + r0) + 0.05 * np.sin(np.arange(len(p)) / 3.1))
        g = _rastro(C, p, r)
        f = g if f is None else V.smin(f, g, 5.0)
    # veio: sulcos que correm para cima, torcidos com a haste
    an = np.arctan2(C.Y, C.X) - 2 * math.pi * C.Z / VOLTA
    n = V.ruido(C.X.shape, (3.2 / C.vox, 3.2 / C.vox, 26 / C.vox), 21)
    perto = 1 - V.liso(1850, 1900, C.Z)
    f = f + 0.9 * np.maximum(np.abs(n), 0) - 0.6 + 1.6 * perto * np.exp(-((np.abs((an / (2 * math.pi) * 6) % 1 - 0.5) * 2) / 0.35) ** 2)
    f = np.maximum(f, 1793 - C.Z)
    ob = _pronto("raiz", V.malhar(f, C, alisa=0.6), tris, PR.mat(m, "cinza_mortalha__madeira"), 44)
    # veio ao longo de cada raiz: o ramo mais perto (menos o raio dele) e a altura nele
    P, melhor = _coords(ob), None
    for p, r0, r1, pot in trilhas:
        p = p / 1000 - np.array([0, 0, PEGA_Z / 1000])
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        q, l, d = _ao_da_linha(P, p, s, s / s[-1])
        d = d - _raios_ao_longo(p, r0, r1, pot)[cKDTree(p).query(P)[1]] / 1000
        if r1 > 10:                                               # pescoço e tronco não acabam em ponta
            l[:, 1] *= 0.35
        if melhor is None:
            melhor = [q, l, d]
        else:
            k = d < melhor[2]
            for a, b in zip(melhor, (q, l, d)):
                a[k] = b[k]
    return [_marca(ob, "raiz", c=melhor[0], l=melhor[1])]


# ==========================================================================
# Montagem do nível 3
# ==========================================================================

def montar(m, z_base=-PEGA_Z / 1000, r_pega=0.0185):
    """{peça do design: [objetos]} no referencial do prop. A ponteira toca z_base."""
    cr, arv, M = cranio_atado(m, CRANIO["centro"], CRANIO["escala"], CRANIO["queixo"], CRANIO["tombo"])
    pau = haste(m)
    out = {
        "cajado_haste": pau + pega(m, r_pega=r_pega * 1000),
        "cajado_linho": linho(m, pau[0]),
        "cajado_ponteira": ponteira(m),
        "cajado_virola": virola(m) + gancho(m) + raiz(m, arv, M, CRANIO["escala"]),
        "cajado_espinha": curva_espinha(m),
        "cranio_abade": cr,
    }
    # a pose muda a altura do punho em mm: só o trecho abaixo da pega estica até o chão
    for ob in out["cajado_haste"] + out["cajado_ponteira"]:
        for v in ob.data.vertices:
            if v.co.z < -0.10:
                v.co.z = -0.10 + (v.co.z + 0.10) * ((z_base + 0.10) / (-PEGA_Z / 1000 + 0.10))
    return out
