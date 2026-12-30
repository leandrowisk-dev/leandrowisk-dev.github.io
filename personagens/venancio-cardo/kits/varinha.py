"""Varinha "Osso fino" (conceitos/varinha_3.jpg, opção A): uma arma, um visual só.

  python3 kits/varinha.py                    kits/glb/arma_varinha_t1.glb e kits/glb_leve/arma_varinha_t1.glb, malha e pintura
  python3 kits/varinha.py --saida <pasta>    os dois numa pasta de rascunho (cheia.glb e leve.glb)

Não abre o Blender. Um só osso comprido, uma peça só: a malha é um tubo de anéis e a pintura calcula-se ponto a ponto nas mesmas fórmulas, sem emenda.
Do .glb que já existe ficam o esqueleto, os nós, os nomes e o material; mudam só a malha e as imagens, e por isso o jogo e o painel trocam sem dar por ela.
Medidas em mm: z 0 no meio do punho, +Z = ponta. Tudo rígido na mão direita, já no lugar de NO_OSSO.
"""
import argparse
import io
import math
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parents[2] / "estudio"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np  # noqa: E402

import glb_b as G  # noqa: E402
import texturas as T  # noqa: E402

NOME, OSSO, TAU = "arma_varinha_t1", "mixamorig:RightHand", 2 * math.pi
sd, L = T.suave_degrau, T.lin_hex
VERDE = "#3DFFC4"
FORCA = 1.0                                                                  # a imagem de luz já traz a cor
# no osso da mão direita, em metros: o meio do punho e os três eixos da varinha (o terceiro é o rumo da ponta)
MEIO = (-0.02322, 0.09035, 0.01451)
EIXOS = ((-0.754924, -0.580040, 0.306013), (0.653059, -0.707609, 0.269821), (0.060031, 0.403539, 0.912991))
NA_PALMA = 23.8                                                              # graus do polegar para os dedos; mais 3 para fora da palma. A pega de punho fechado: varinha_pega.json
FUNDO, PONTA = -71.5, 292.0
TIRO = (0.0, 0.0, PONTA)

EIXO = ((-72, 0, 0), (30, 0, 0), (90, .8, .2), (150, 2.4, .4), (210, 3.0, .2), (256, 2.0, 0), (292, .4, 0))              # z, desvio x e y: o arco leve de um osso
FUSO = ((-73, 10.2), (-68, 10.8), (-63, 11.1), (-57, 10.4), (-50, 9.3), (-44, 9.0), (-28, 10.6), (0, 11.2), (22, 10.2), (36, 8.6), (44, 8.2), (52, 8.6), (62, 8.0), (110, 6.6),
        (180, 5.1), (245, 3.5), (286, 2.0), (292, .8))


# ==========================================================================
# Forma: tudo em função da volta `g` (radianos) e da altura `z` (mm)
# ==========================================================================
def raio(g, z):
    """Contorno sem os entalhes: corte de três cantos moles e, no topo, a junta gasta do osso, dois lombos com um rego."""
    r = np.interp(z, *np.array(FUSO).T)
    h, no = np.clip((z - 62) / 14, 0, 1), sd(-46, -64, z)
    rego = np.exp(-(np.cos(g) / .30) ** 2) * np.clip((-55 - z) / 12, 0, 1)
    torto = 1 + .022 * np.sin(z / 9.5 + 2 * np.cos(g)) + .018 * np.sin(z / 5.3 - 1.7 * np.sin(g + 1)) + .012 * np.sin(z / 23 + np.cos(2 * g))        # osso não é tubo
    return r * torto * (1 + .075 * np.cos(3 * g) * (.35 + .65 * h) * (1 - no) + no * .16 * np.cos(2 * g) - .20 * rego)


def ponto(g, z, r):
    from scipy.interpolate import PchipInterpolator
    e = np.array(EIXO, float)
    c = PchipInterpolator(e[:, 0], e[:, 1:])(np.clip(z, e[0, 0], e[-1, 0]))
    return np.stack([c[..., 0] + r * np.cos(g), c[..., 1] + r * np.sin(g), np.broadcast_to(z, r.shape)], -1)


def normal(g, z):
    a, b = 1e-3, .05
    P = lambda g_, z_: ponto(g_, z_, raio(g_, z_))                           # noqa: E731
    n = np.cross(P(g + a, z) - P(g - a, z), P(g, z + b) - P(g, z - b))
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def _risco(u, z, z0, z1, meia):
    """Entalhe fino: 1 no fundo, 0 fora."""
    return np.clip(1.6 - np.abs(u) / meia, 0, 1) * np.clip((z - z0) / 2.5, 0, 1) * np.clip((z1 - z) / 2.5, 0, 1)


def entalhes(g, z, r):
    """(no punho, na haste). No punho, dois cordões e quatro voltas de traços curtos, como na escrita dele: não é letra nenhuma.
    Na haste, uma linha de cada lado com barbas curtas, como um cálamo: só esta leva luz."""
    rg = np.random.default_rng(12)
    lado = lambda a: ((g - a + math.pi) % TAU - math.pi) * r                 # noqa: E731
    punho, haste = np.zeros_like(g), np.zeros_like(g)
    for zc in (27, 30.5):
        punho = np.maximum(punho, np.clip(1.6 - np.abs(z - zc) / .6, 0, 1))
    for i, zc in enumerate((-35, -18, -1, 16)):
        for j in range(9):
            h = rg.uniform(4, 7)
            punho = np.maximum(punho, _risco(lado((j + .5 * (i % 2)) * TAU / 9) + .22 * (z - zc), z, zc - h, zc + h, .55))
    for a in (0.0, math.pi):
        u = lado(a)
        haste = np.maximum(haste, _risco(u, z, 66, 296, .50))
        for zc in np.arange(76, 246, 13.0):
            for s in (1, -1):
                haste = np.maximum(haste, _risco(z - zc - 1.5 * u * s, u * s, .2, 4.2 - 2.4 * (zc - 76) / 170, .7))
    return punho, haste


# ==========================================================================
# Malha e UV: três tiras do punho à ponta e um disco para o topo
# ==========================================================================
TIRAS = ((-68.0, 50.0, 12, 372), (50.0, 172.0, 396, 312), (172.0, 291.0, 720, 204))                    # z de baixo, z de cima, x e largura em px de 1024
BORDA = 10                                                                   # px livres em cima e em baixo de cada tira
DISCO = (978, 90, 42, 12.9)                                                  # centro em px, raio em px, raio em mm
CHEIA = dict(lados=24, z=(*np.linspace(-68, -44, 9), *np.linspace(-38, 22, 8), 25.5, 27, 28.8, 30.5, 32, 38, 44, 50, *np.linspace(57, 172, 15)[0:], *np.linspace(180, 268, 12), 275, 281, 285.5, 289, 291))
LEVE = dict(lados=12, z=(-68, -63, -58, -52, -45, -34, -20, -5, 10, 22, 27, 32, 41, 50, 58, 68, 82, 98, 116, 134, 153, 172, 188, 204, 220, 236, 250, 262, 272, 280, 286, 291))


def malha(lados, z):
    """V (mm), N, UV, F."""
    z = np.unique(np.round(z, 3))
    V, N, U, F, n = [], [], [], [], 0

    def poe(p, m, u, f):
        nonlocal n
        V.append(p.reshape(-1, 3)), N.append(m.reshape(-1, 3)), U.append(u.reshape(-1, 2)), F.append(np.asarray(f) + n)
        n += len(V[-1])
    q = np.arange(lados + 1) / lados
    for z0, z1, x, larg in TIRAS:
        zs = z[(z >= z0 - 1e-6) & (z <= z1 + 1e-6)]
        g, zz = np.meshgrid(q * TAU, zs)
        u = np.stack([(x + q[None] * larg) / 1024 + 0 * zz, (BORDA + (z1 - zz) / (z1 - z0) * (1024 - 2 * BORDA)) / 1024], -1)
        i, j = np.meshgrid(np.arange(len(zs) - 1), np.arange(lados), indexing="ij")
        a = (i * (lados + 1) + j).ravel()
        poe(ponto(g, zz, raio(g, zz)), normal(g, zz), u, np.r_[np.c_[a, a + 1, a + lados + 2], np.c_[a, a + lados + 2, a + lados + 1]])
    # a ponta fecha num bico rombo
    x, larg = TIRAS[-1][2:]
    g = q * TAU
    an = ponto(g, np.full_like(g, 291.0), raio(g, np.full_like(g, 291.0)))
    bico = np.broadcast_to(ponto(np.zeros(1), np.full(1, PONTA), np.zeros(1)), (lados, 3))
    poe(np.r_[an, bico], np.r_[normal(g, np.full_like(g, 291.0)), np.broadcast_to((0, 0, 1.0), (lados, 3))],
        np.stack([np.r_[x + q * larg, x + (q[:-1] + .5 / lados) * larg] / 1024, np.r_[np.full(lados + 1, BORDA), np.full(lados, BORDA - 5.0)] / 1024], -1),
        [(k, k + 1, lados + 1 + k) for k in range(lados)])
    # o topo: beira mole e um disco
    g = np.arange(lados) / lados * TAU
    aneis = [(1.0, -68.0, .25), (.93, -70.4, .75), (.66, FUNDO, .97)]
    P, M = [], []
    for k, h, desce in aneis:
        P.append(ponto(g, np.full_like(g, h), raio(g, np.full_like(g, -68.0)) * k))
        m = normal(g, np.full_like(g, -68.0)) * math.sqrt(1 - desce ** 2) + np.array([0, 0, -desce])
        M.append(m / np.linalg.norm(m, axis=1, keepdims=True))
    M[0] = normal(g, np.full_like(g, -68.0))
    P, M = np.r_[np.vstack(P), [(0, 0, FUNDO + .3)]], np.r_[np.vstack(M), [(0, 0, -1.0)]]
    f = []
    for a in (0, 1):
        for k in range(lados):
            b = (k + 1) % lados
            f += [(a * lados + b, a * lados + k, (a + 1) * lados + k), (a * lados + b, (a + 1) * lados + k, (a + 1) * lados + b)]
    f += [(2 * lados + (k + 1) % lados, 2 * lados + k, 3 * lados) for k in range(lados)]
    poe(P, M, np.stack([DISCO[0] + P[:, 0] / DISCO[3] * DISCO[2], DISCO[1] + P[:, 1] / DISCO[3] * DISCO[2]], -1) / 1024, f)
    return np.vstack(V), np.vstack(N), np.vstack(U), np.vstack(F)


# ==========================================================================
# Pintura
# ==========================================================================
def osso(P, g, z, r):
    """Cor (linear), rugosidade, relevo (mm), oclusão e luz em cada ponto."""
    from scipy import ndimage as ndi
    forma = g.shape
    q = P.reshape(-1, 3).astype(np.float32) / 1000
    R = lambda cel, sem, oit=4, k=1.0: T.ruido3(q * np.array([1, 1, k], np.float32), cel, sem, oit).reshape(forma)             # noqa: E731
    n1, n2, n3, n4 = R(.030, 3101, 4, .4), R(.0085, 3102, 4, .7), R(.0028, 3103, 3), R(.0016, 3104, 3, .07)
    pu, ha = entalhes(g, z, r)
    pega = sd(-52, -40, z) * sd(66, 48, z)
    polida = np.clip(pega * sd(.30, .62, .6 * n2 + .4 * n1 + .12), 0, 1)                             # onde os dedos passam
    pontas = np.clip(sd(-52, -64, z) + .30 * sd(210, 270, z), 0, 1)

    def poros(cel, sem, quantos, k):
        d, _, i = T.voronoi3(q * np.array([1, 1, k], np.float32), cel, sem)
        return (sd(.34, .16, d) * (i < quantos.ravel())).reshape(forma)
    po = np.maximum(poros(.0019, 3111, (.10 + .30 * sd(.48, .64, n2)) * (1 - .75 * pega) + .55 * pontas, .42), poros(.0034, 3112, .05 + .30 * pontas, .30))
    d1, d2, _ = T.voronoi3(q * np.array([1, 1, .10], np.float32) + .0010 * (n3.reshape(-1, 1) - .5), .011, 3113)
    fenda = (sd(.050, .012, d2 - d1).reshape(forma)) * sd(.52, .64, n1)
    # tom: mel escuro no punho, marfim sujo no meio da haste, fumado perto da luz
    claro, medio, escuro = L("#978C75"), L("#716653"), L("#372D22")
    m = np.clip(sd(48, 100, z) * sd(292, 205, z) + .35 * (n1 - .5), 0, 1)[..., None]
    c = medio * (1 - m) + claro * m
    nuvem = 1.7 * (n1 - .5) + 1.3 * (n2 - .5)
    e = np.clip(.12 + .30 * pega + .18 * sd(-50, -66, z) + .62 * sd(205, 280, z) + nuvem, 0, .92)[..., None]
    c = c * (1 - e) + escuro * e
    c = c * (1 + .85 * (n4 - .5) + .45 * (n3 - .5) + .30 * (n2 - .5))[..., None]
    v5 = R(.0042, 3105, 4, .06)
    c = c * (1 - (.62 * sd(.55, .70, v5) * sd(.38, .60, n2 + .08))[..., None])                       # veios de sujidade ao comprido
    mancha = (.60 * sd(.52, .66, .6 * n2 + .4 * n3))[..., None]
    c = c * (1 - mancha) + L("#3E3120") * mancha
    h = -1.15 * pu - np.minimum(.8, .34 * r) * ha - .22 * po - .30 * fenda + .42 * (n3 - .5) * (1 - .6 * polida) + .50 * (n2 - .5) + .16 * (n4 - .5)
    larga = ndi.gaussian_filter(pu + .8 * ha, (7, 5), mode=("nearest", "wrap"))
    suja = np.clip(.95 * pu + .70 * po + .85 * fenda + .85 * larga * sd(.25, .55, n3) + .45 * np.exp(-(np.cos(g) / .24) ** 2) * sd(-54, -66, z), 0, .95)[..., None]
    c = c * (1 - suja) + L("#1D150D") * (.7 + .6 * n3[..., None]) * suja
    beira = np.clip(ndi.gaussian_filter(pu, (3, 2.2), mode=("nearest", "wrap")) * 1.7 - 1.6 * pu, 0, 1)[..., None] * .60       # o fio de cada corte, gasto e claro
    c = c * (1 - beira) + L("#BFB294") * beira
    luz = np.maximum(ha * np.clip(.25 + (z - 66) / 210, 0, 1), sd(264, 288, z))
    halo = np.clip(ndi.gaussian_filter(ha, (5, 4), mode=("nearest", "wrap")) * np.clip((z - 66) / 210, 0, 1) * .8, 0, .5)[..., None]
    c = c * (1 - .7 * halo) + L("#2C5A4B") * .7 * halo
    k = np.clip(1.5 * luz, 0, 1)[..., None]
    c = c * (1 - .88 * k) + L("#0C3B33") * .88 * k                                              # debaixo da luz fica escuro, para não somar branco
    cl = np.where(k < .6, L("#0B8064") + (L(VERDE) - L("#0B8064")) * k / .6, L(VERDE) + (L("#8DFFE0") - L(VERDE)) * (np.maximum(k - .6, 0) / .4) ** 1.5)
    em = cl * np.clip(k * 1.2, 0, 1) + L(VERDE) * .05 * halo
    ru = np.clip(.74 - .30 * polida + .14 * (n3 - .5) + .10 * (n2 - .5) + .25 * suja[..., 0] - .10 * beira[..., 0], .30, .95)
    fundo = ndi.gaussian_filter(h, (6, 5), mode=("nearest", "wrap")) - h
    ao = np.clip(1 - 1.0 * np.clip(fundo, 0, .8) - .25 * sd(-54, -66, z) * np.exp(-(np.cos(g) / .24) ** 2), .25, 1)
    return np.clip(c, 0, 1), ru, h, ao, np.clip(em, 0, 1)


def imagens():
    """cor, relevo, (oclusão, rugosidade, metal) e luz, a 1024, em bytes 0 a 255."""
    cor, nrm, orm, luz = (np.zeros((1024, 1024, 3), np.float32) for _ in range(4))
    cor[:], nrm[:], orm[:] = L("#6A5638"), (.5, .5, 1), (1, .7, 0)

    def cola(onde, P, g, z, r, dx, dy):
        c, ru, h, ao, em = osso(P, g, z, r)
        hy, hx = np.gradient(h)
        n = np.stack([-hx / dx, hy / dy, np.ones_like(h)], -1)                                   # a imagem cresce para baixo; o verde do relevo, para cima
        n[..., :2] *= np.minimum(1, 2.2 / np.maximum(np.hypot(n[..., 0], n[..., 1]), 1e-6))[..., None]
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        cor[onde], nrm[onde], luz[onde] = c, n * .5 + .5, em
        orm[onde] = np.stack([ao, ru, 0 * ru], -1)
    for z0, z1, x, larg in TIRAS:
        a, b = x - 10, x + larg + 10                                         # a pintura passa a borda e dá a volta: nada para dilatar
        g, z = np.meshgrid((np.arange(a, b) + .5 - x) / larg * TAU, z1 - (np.arange(1024) + .5 - BORDA) / (1024 - 2 * BORDA) * (z1 - z0))
        r = raio(g, z)
        cola(np.s_[:, a:b], ponto(g, z, r), g, z, r, np.maximum(r, .8) * TAU / larg, (z1 - z0) / (1024 - 2 * BORDA))
    cx, cy, rp, rm = DISCO
    ys, xs = np.mgrid[cy - 45:cy + 45, cx - 45:min(cx + 45, 1024)]
    X, Y = (xs + .5 - cx) / rp * rm, (ys + .5 - cy) / rp * rm
    g, z = np.arctan2(Y, X), np.full(X.shape, -70.0)
    cola(np.s_[cy - 45:cy + 45, cx - 45:min(cx + 45, 1024)], np.stack([X, Y, z], -1), g, z, np.full(X.shape, 11.0), rm / rp, rm / rp)
    return [np.clip(q * 255, 0, 255) for q in (G.srgb(cor), nrm, orm, G.srgb(luz))]


def jpg(a, lado, q):
    from PIL import Image
    im = Image.fromarray((a + .5).clip(0, 255).astype(np.uint8))
    s = io.BytesIO()
    (im if lado == 1024 else im.resize((lado, lado), Image.LANCZOS)).save(s, "JPEG", quality=q, subsampling=0, optimize=True)
    return s.getvalue()


# ==========================================================================
# .glb: no lugar da malha e das imagens do que lá está
# ==========================================================================
def trocar(molde, saida, V, N, UV, F, imgs, lado, q):
    j, dados = G.abrir(molde)
    a, vistas, pele = j["accessors"], j["bufferViews"], j["skins"][0]
    ler = lambda k: dados[vistas[a[k]["bufferView"]].get("byteOffset", 0) + a[k].get("byteOffset", 0):]                       # noqa: E731
    i = [j["nodes"][n]["name"] for n in pele["joints"]].index(OSSO)
    ibm = np.frombuffer(ler(pele["inverseBindMatrices"])[64 * i:64 * i + 64], "<f4").reshape(4, 4).T.astype(float)
    B = np.eye(4)
    B[:3, :3], B[:3, 3] = np.array(EIXOS, float).T, MEIO
    M = np.linalg.inv(ibm) @ B
    P = np.c_[V / 1000, np.ones(len(V))] @ M.T
    n = N @ np.linalg.inv(M[:3, :3])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    assert np.linalg.det(M[:3, :3]) > 0
    juntas, pesos = np.zeros((len(V), 4)), np.zeros((len(V), 4))
    juntas[:, 0], pesos[:, 0] = i, 1
    m = j["meshes"][0]
    p = m["primitives"][0]
    novo = {}
    for k, x in ((p["attributes"]["POSITION"], P[:, :3]), (p["attributes"]["NORMAL"], n), (p["attributes"]["TEXCOORD_0"], UV), (p["attributes"]["JOINTS_0"], juntas),
                 (p["attributes"]["WEIGHTS_0"], pesos), (p["indices"], F.reshape(-1, 1))):
        c = a[k]
        tipo = {5126: "<f4", 5123: "<u2", 5121: "u1"}[c["componentType"]]
        if c.get("normalized"):
            x = np.round(x * np.iinfo(tipo).max)
        x = x.astype(tipo)
        v = vistas[c["bufferView"]]
        assert c.get("byteOffset", 0) == 0 and sum(q_["bufferView"] == c["bufferView"] for q_ in a) == 1
        passo = v.get("byteStride")
        if passo and passo != x.strides[0]:
            cheio = np.zeros((len(x), passo), "u1")
            cheio[:, :x.strides[0]] = np.frombuffer(x.tobytes(), "u1").reshape(len(x), -1)
            novo[c["bufferView"]] = cheio.tobytes()
        else:
            novo[c["bufferView"]] = x.tobytes()
        c["count"] = len(x)
        if "min" in c:
            c["min"], c["max"] = x.min(0).tolist(), x.max(0).tolist()
    mat = j["materials"][0]
    fonte = lambda t: j["textures"][t["index"]]["source"]                    # noqa: E731
    for t, im, qual in ((mat["pbrMetallicRoughness"]["baseColorTexture"], imgs[0], q), (mat["normalTexture"], imgs[1], q), (mat["pbrMetallicRoughness"]["metallicRoughnessTexture"], imgs[2], q - 4),
                        (mat["emissiveTexture"], imgs[3], q)):
        novo[j["images"][fonte(t)]["bufferView"]] = jpg(im, lado, qual)
    mat["emissiveFactor"] = [1.0, 1.0, 1.0]
    mat["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"] = FORCA
    m["extras"] = {"na_palma": NA_PALMA}
    junto = bytearray()
    for k, v in enumerate(vistas):
        o = v.get("byteOffset", 0)
        b = novo.get(k, dados[o:o + v["byteLength"]])
        junto += b"\0" * (-len(junto) % 4)
        v["byteOffset"], v["byteLength"] = len(junto), len(b)
        junto += b
    saida.parent.mkdir(parents=True, exist_ok=True)
    G.gravar(saida, j, bytes(junto))
    print(f"[varinha] {saida.name}: {len(F)} triângulos, {len(V)} vértices, {saida.stat().st_size // 1024} KB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", type=pathlib.Path)
    a = ap.parse_args()
    ims = imagens()
    for pasta, nome, forma, lado, q in (("glb", "cheia", CHEIA, 1024, 92), ("glb_leve", "leve", LEVE, 512, 88)):
        molde = AQUI / pasta / f"{NOME}.glb"
        trocar(molde, a.saida / f"{nome}.glb" if a.saida else molde, *malha(**forma), ims, lado, q)
    t = np.array(EIXOS, float).T @ (np.array(TIRO) / 1000) + MEIO
    print("[varinha] no osso da mão direita, tiro em", t.round(3).tolist())


if __name__ == "__main__":
    main()
