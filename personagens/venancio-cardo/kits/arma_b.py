"""Arma da segunda família (design-familia-2.md, "Arma"; design-familia-2.json, `arma_t1b`): a Vara de cinza.

  modelar(nivel, contexto=None) -> {parte: [objetos]}
  python3 kits/arma_b.py --base <base.blend> [--saida pasta]        kits/glb/arma_t1b.glb, pintada

Mesmo contrato do arma.py: metros no referencial da pega, +Z = ponta, um material por objeto; a parte "sino" vai no osso
`sec_campainha_1`, o resto na mão. Haste, pega, ponto do sino e altura são os da primeira família (cajado.py).
Coordenadas de desenho: mm, z a partir da ponteira, -y = frente, +x = lado do corpo; a cabeça fica no plano (u, z) do báculo.

O FOGO tem três camadas, de fora para dentro: a madeira passada na cinza; a racha cavada na malha, com as paredes em carvão; e, no fundo
dela, a brasa (malha própria, `risco_aceso`), que a pintura quebra em crosta e núcleo. A luz que lambe as paredes é da pintura (`derrama`).
"""
import argparse
import contextlib
import json
import math
import os
import pathlib
import sys
import types

AQUI = os.path.dirname(os.path.abspath(__file__))
for _p in (AQUI, os.path.join(AQUI, ".."), os.path.join(AQUI, "..", "..", "..", "estudio")):
    if os.path.abspath(_p) not in map(os.path.abspath, sys.path):
        sys.path.insert(0, os.path.abspath(_p))

import bpy  # noqa: E402,F401
import numpy as np
from scipy import ndimage as ndi

import arma as A
import cajado as CJ
import comum as C
import glb_b as G
import pintura_b as PB
import volume as V

_m, _marca = CJ._m, CJ._marca
LUZ = "#3DFFC4", 3.0                             # cor e força no material; a imagem é cinza
PONTO_DO_EFEITO = (0.0, 0.0, 1985.0)

# ---- a racha da haste: sobe pela frente, torta, com três falhas em que a madeira ficou fechada (mm)
RACHA_Z = (1290.0, 1800.0)
FALHAS = ((1398, 7), (1553, 9), (1694, 6))
# ---- as duas metades da cabeça (u, z)
FORA = ((-9, 1812), (-12, 1840), (-50, 1878), (-80, 1938), (-84, 1995), (-64, 2058), (-30, 2110), (-9, 2140))
CORPO = ((9, 1812), (12, 1840), (44, 1874), (70, 1928), (74, 1983), (58, 2038), (32, 2076))
BRASA_Z = (1856.0, 2062.0)
TOMBO = {1: 0.15, -1: 0.55}                      # quanto a face da racha vira para a frente em cada metade: a de quem olha vê a brasa das duas


def _racha_s(z):
    """Desvio lateral da racha, em mm sobre a frente da haste: quebra em degraus, como madeira que abre pelo veio."""
    z = np.asarray(z, float)
    q = np.interp(z, [1290, 1318, 1330, 1372, 1384, 1430, 1446, 1492, 1500, 1548, 1566, 1610, 1622, 1668, 1684, 1730, 1742, 1800],
                  [-7.0, -4.0, 0.5, 2.0, 6.0, 4.5, -0.5, -3.0, -6.5, -4.0, 1.5, 3.5, 7.0, 4.5, -1.0, -2.5, 2.0, 0.0])
    return q + 0.8 * np.sin(z / 6.1) + 0.5 * np.sin(z / 2.9)


def _racha_w(z):
    """Meia largura da brasa (2,5 a 4), zero nas pontas e nas falhas."""
    z = np.asarray(z, float)
    w = 3.3 + 0.55 * np.sin(z / 31.0) + 0.45 * np.sin(z / 11.0 + 1)
    w = w * V.liso(RACHA_Z[0], RACHA_Z[0] + 34, z)
    for zf, h in FALHAS:
        w = w * V.liso(h, h + 15, np.abs(z - zf))
    return w


def _haste(m):
    """A haste torta da família, sem talhos, com a racha cavada na frente."""
    tr = CJ.Tronco()
    zd = np.arange(62.0, 1812.0, 2.0)
    aneis, CJ.ANEIS = CJ.ANEIS, ()                            # os anéis cavados separam os talhos; sem talhos, na madeira clara, viram bambu
    try:
        R = CJ.raio_haste(np.arange(62.0, 1812.0, 3.0), tronco=tr, topo=1812.0)
    finally:
        CJ.ANEIS = aneis
    na = 240
    i, j = np.meshgrid((zd - 62) / 3, np.arange(na) * R.shape[1] / na, indexing="ij")
    R = ndi.map_coordinates(R, [np.minimum(i, R.shape[0] - 1), j], order=1, mode="grid-wrap")
    ang = np.arange(na) * 2 * math.pi / na
    s = ((ang + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi)[None, :] * 20.0
    Z = zd[:, None]
    w = _racha_w(Z)
    x = np.abs(s - _racha_s(Z))
    vivo = np.clip(w / 2.0, 0, 1)
    # boca mais larga que a brasa, parede a pique, beiço que levantou com o calor
    R = R - 7.0 * vivo * V.liso(w + 2.2, w - 0.3, x) + 1.1 * vivo * np.exp(-((x - w - 3.6) / 1.8) ** 2)
    sob = V.liso(1059, 1064, Z) * V.liso(1251, 1246, Z)      # debaixo do linho a madeira não fura as voltas
    R = R * (1 - sob) + np.minimum(R, 15.7) * sob
    ob = CJ._casca("haste", tr, zd, R, 2450, m["freixo_cinza"], manter=lambda z: (z < 1072) | (z > 1238), angulo_vivo=36)
    return _marca(ob, "haste", l=np.zeros((len(ob.data.vertices), 2)))


def _ponta(m):
    """A ponteira é a própria madeira, comida pelo fogo; assenta em z 0."""
    G = V.Caixa((-30, -28, -2), (30, 30, 74), 1.1)
    tr = CJ.Tronco()
    x, y = G.X - tr.cx(np.clip(G.Z, 66, 90)), G.Y - tr.cy(np.clip(G.Z, 66, 90))
    an = np.arctan2(y, x)
    zd = np.arange(62.0, 1812.0, 3.0)
    boca = CJ.raio_haste(zd, tronco=tr, topo=1812.0)[1]                 # em cima, o mesmo contorno da haste: sem degrau na emenda
    boca = np.interp((an % (2 * math.pi)) / (2 * math.pi) * len(boca), np.arange(len(boca) + 1), np.r_[boca, boca[0]])
    gasta = np.interp(G.Z, [0, 4, 12, 34, 66], [13.5, 18.0, 18.6, 19.0, 20.6]) + 1.8 * np.abs(np.sin(3.5 * an + G.Z / 34)) - 0.9
    k = V.liso(18, 60, G.Z)
    r = gasta * (1 - k) + boca * k
    r = r - 2.2 * np.exp(-(((an * 3 + G.Z / 9) % (2 * math.pi) - math.pi) / 0.5) ** 2) * V.liso(40, 10, G.Z)      # carvão aos cubos
    f = np.maximum(np.hypot(x, y) - r, np.maximum(0.8 + 1.8 * V.liso(4, 20, np.abs(x + 4)) + 0.9 * np.sin(5 * an) - G.Z, G.Z - 70))
    ob = A._campo("ponta", f, G, 240, m["freixo_cinza"], 36)
    return _marcar_linha(ob, np.array([[0, 0, 0], [0, 0, 68.0]]))


def _marcar_linha(ob, pts):
    """Grava a peça como madeira que corre por uma linha (o veio da pintura segue por ela)."""
    p = V.curva(np.array(pts, float), 1.5) if len(pts) > 2 else np.linspace(pts[0], pts[1], 60)
    p = _m(p)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    c, l, _ = CJ._ao_da_linha(CJ._coords(ob).astype(float), p, s, s / s[-1])
    return _marca(ob, "raiz", c=c, l=l)


def _uvz(G):
    """Grade -> (u, v, z) do plano da cabeça."""
    a, b = CJ.U_XY / np.hypot(*CJ.U_XY)
    return G.X * a + G.Y * b, -G.X * b + G.Y * a, G.Z


def _metade(m, nome, pts, dentro, partida, tris):
    """Meia madeira rachada: lombo redondo por fora, face de dentro chata e lascada, com a racha cavada ao meio.
    `dentro` = +1 se o vazio fica para +u."""
    p = V.curva(np.array([CJ._uz(u, z) for u, z in pts], float), 1.0)
    lo, hi = p.min(0) - 24, p.max(0) + 24
    if partida:
        hi[2] += 12
    lo[:2], hi[:2] = np.minimum(lo[:2], -24), np.maximum(hi[:2], 24)
    G = V.Caixa(lo, hi, 1.15)
    U, W, Z = _uvz(G)
    c = V.curva(np.array(pts, float), 1.0)
    # distância à linha no plano (u, z): `n` para dentro do vazio, `al` ao longo
    sh = U.shape
    from scipy.spatial import cKDTree
    d, k = cKDTree(c).query(np.stack([U.ravel(), Z.ravel()], 1))
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    r = np.stack([U.ravel(), Z.ravel()], 1) - c[k]
    n = ((r * np.stack([t[k, 1], -t[k, 0]], 1)).sum(1) * dentro).reshape(sh)
    alem = np.where(k == len(c) - 1, (r * t[k]).sum(1), np.where(k == 0, -(r * t[k]).sum(1), -9.0)).reshape(sh)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
    q = (s[k] / s[-1]).reshape(sh)
    ao = s[k].reshape(sh)
    # secção 26 x 20 na base, 12 na ponta
    e = np.interp(q, [0, .18, .5, .8, 1], [10.0, 10.5, 10.0, 8.6, 6.0] if partida else [10.0, 10.5, 10.2, 8.2, 4.6])
    a = np.interp(q, [0, .10, .22, .5, .8, 1], [10.0, 11.5, 13.0, 12.6, 10.2, 7.6] if partida else [10.0, 11.5, 13.0, 12.8, 9.8, 5.0])
    ang = np.arctan2(W / e, n / a)
    # veio torcido e nós que o fogo comeu
    torce = ang * 3 + ao / 46.0 + 0.7 * np.sin(ao / 31.0)
    casca = 1.7 * np.abs(np.sin(torce)) ** 3 + 1.1 * V.ruido(sh, (7, 7, 20), 11 if partida else 5)
    f = (np.sqrt((n / a) ** 2 + (W / e) ** 2) - 1) * np.minimum(a, e) + casca
    if not partida:                                          # o miolo que ficou inteiro fecha o topo da haste, em lascas
        lx, ly = G.X, G.Y
        topo = 1836 + 7 * np.sin(lx / 3.1 + 1) * np.sin(ly / 4.3) + 6 * np.exp(-((lx + 6) / 5) ** 2)
        miolo = np.maximum(np.hypot(lx, ly) - 20.0, np.maximum(Z - topo, 1800 - Z))
    # face de dentro: o plano da racha, em degraus de lasca
    face = 0.34 * a + TOMBO[dentro] * W + 0.9 * np.sin(ao / 9.0 + 0.35 * W) + 0.8 * np.sign(np.sin(W / 2.7 + ao / 40)) * V.liso(2, 5, np.abs(W))
    liga = V.liso(26, 52, ao)                                # em baixo as duas metades ainda são uma só
    f = V.smax(f, n - face - 30 * (1 - liga), 0.8)
    # racha no meio da face, onde mora a brasa
    w = 5.0 * V.liso(BRASA_Z[0] - 8, BRASA_Z[0] + 16, Z) * V.liso(BRASA_Z[1] + 6, BRASA_Z[1] - 26, Z)
    w = w * (0.86 + 0.20 * np.sin(ao / 14.0 + 1.3 * dentro))
    lado = np.abs(W - _torto(ao, dentro))
    cava = np.maximum(lado - w - 0.9, face - 6.2 * np.clip(w / 3, 0, 1) - n)
    f = np.maximum(f, -cava)
    if partida:                                              # quebrou: três lascas em altura diferente
        corte = 5.0 * np.sin(W / 2.1 + 0.8) + 9.0 * np.exp(-((W + 4) / 3.0) ** 2) - 13.0 * np.exp(-((W - 4) / 2.4) ** 2) + 5.0 * np.sin(n / 1.9)
        f = np.maximum(f, (alem - corte) * 0.6)
    else:
        f = np.maximum(f, (alem - 4.0 + 0.10 * W ** 2) * 0.8)
        f = V.smin(f, miolo, 3.0)
    ob = A._campo(nome, f, G, tris, m["freixo_cinza"], 36)
    return _marcar_linha(ob, p)


def _torto(ao, dentro):
    return (-2.2 if dentro < 0 else -0.6) + 1.0 * np.sin(np.asarray(ao, float) / 19.0 + dentro) + 0.6 * np.sin(np.asarray(ao, float) / 6.5)


def _brasa_da_metade(m, pts, dentro, partida):
    """A brasa no fundo da racha de cada metade: fita com o miolo mais fundo que as beiras."""
    c = V.curva(np.array(pts, float), 1.0)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    q = s / s[-1]
    a = np.interp(q, [0, .10, .22, .5, .8, 1], [10.0, 11.5, 13.0, 12.6, 10.2, 7.6] if partida else [10.0, 11.5, 13.0, 12.8, 9.8, 5.0])
    ok = np.flatnonzero((c[:, 1] > BRASA_Z[0]) & (c[:, 1] < BRASA_Z[1]))
    ix = np.linspace(ok[0], ok[-1], 34).round().astype(int)
    z = c[ix, 1]
    w = 5.0 * V.liso(BRASA_Z[0] - 8, BRASA_Z[0] + 16, z) * V.liso(BRASA_Z[1] + 6, BRASA_Z[1] - 26, z) + 0.9
    face = 0.34 * a[ix] + 0.9 * np.sin(s[ix] / 9.0)
    vs = []
    for i, k in enumerate(ix):
        n = np.array([t[k, 1], -t[k, 0]]) * dentro
        for v, h in ((-1.05, -3.2), (-0.45, -4.3), (0.45, -4.1), (1.05, -3.2)):
            lat = float(_torto(s[k], dentro)) + v * w[i]
            h = h + 0.7 * math.sin(k * 0.9 + 2 * v) + TOMBO[dentro] * lat
            u, zz = c[k] + n * (face[i] + h)
            vs.append(_m(CJ._uz(u, zz, lat)))
    return _fita(m, "brasa", vs, len(ix), dentro > 0)


def _fita(m, nome, vs, n, vira):
    fs = []
    for i in range(n - 1):
        for k in range(3):
            f = (4 * i + k, 4 * i + k + 1, 4 * i + k + 5, 4 * i + k + 4)
            fs.append(f[::-1] if vira else f)
    PR = A._pr()
    ob = PR.malha(nome, vs, fs, m["risco_aceso"])
    PR.uv_smart(ob, 80)
    return PR.acabar(ob, 70, wn=False)


def _brasa_da_haste(m):
    """Um pedaço por trecho entre falhas, 4 abaixo da casca."""
    tr = CJ.Tronco()
    z = np.arange(RACHA_Z[0], RACHA_Z[1], 2.0)
    w = _racha_w(z)
    obs, vivo = [], w > 0.5
    ini = np.flatnonzero(vivo & ~np.r_[False, vivo[:-1]])
    fim = np.flatnonzero(vivo & ~np.r_[vivo[1:], False])
    for a, b in zip(ini, fim):
        k = np.unique(np.linspace(a, b, max(int((b - a) * 2 / 9), 5)).round().astype(int))
        vs = []
        for i in k:
            r0 = float(tr.d(z[i])) / 2
            for v, h in ((-1.12, 3.6), (-0.42, 4.7), (0.42, 4.5), (1.12, 3.6)):
                x = float(_racha_s(z[i])) + v * w[i]
                vs.append(_m(tr.ponto(z[i], -math.pi / 2 + x / 20.0, r0 - h + 0.5 * math.sin(i * 1.7 + 3 * v))))
        obs.append(_fita(m, "brasa", vs, len(k), False))
    return obs


def _colar(m):
    """Sete voltas de corda de 1795 a 1840, Ø 50, e as duas pontas; um alfinete de bronze de 34 atravessa-as."""
    d, r = 6.6, 25.0 - 3.3
    t = np.linspace(0, 7 * 2 * math.pi, 7 * 26)
    z = 1798.3 + (1836.7 - 1798.3) * t / t[-1]
    q = [(r * math.cos(a), r * math.sin(a), h) for a, h in zip(t + 0.6, z)]
    partes = [C.corda(_m(np.array(q)), d, 5, .38)]
    for pts in (((21, 9, 1800), (25, 6, 1797), (27, 1, 1784), (25, -4, 1766), (26, -5, 1752)), ((20, 11, 1803), (24, 14, 1798), (26, 13, 1786), (25, 14, 1774))):
        partes.append(C.corda(_m(np.array(pts, float)), 5.6, 5, .2))
    corda = C.cordas("corda", partes, m["corda"])
    a, b = np.array([-21.0, -19.0, 1825.0]), np.array([10.0, -28.0, 1814.0])
    pino = A._tubo("alfinete", [a, (a + b) / 2, b], [1.7, 1.5, 0.7], m["bronze"], 6, 50)
    cab = A._torno("alfinete", [(0.0, -3.4), (2.6, -2.4), (3.6, 0), (2.6, 2.4), (0.0, 3.4)], m["bronze"], 8, (a[0], a[1], a[2] + CJ.PEGA_Z - 1156.0), 70)
    return [corda], [pino, cab]


def _gancho(m):
    """Toco de galho nos pontos do gancho de hoje: o sino descansa em (0, -72)."""
    pts = ((2, -8, 1800), (1, -24, 1806), (0, -44, 1811), (0, -60, 1810), (0, -72, 1808.2), (0, -82, 1812), (-1, -88, 1822), (-2, -89, 1834))
    p = V.curva(np.array(pts, float), 1.0)
    G = V.Caixa(p.min(0) - 13, p.max(0) + 13, 0.9)
    k = np.linspace(0, 1, len(p))
    r = np.interp(k, [0, .2, .45, .66, .72, .8, .93, 1], [10.5, 8.0, 6.6, 4.9, 4.6, 5.2, 5.8, 4.2])
    f = CJ._rastro(G, p, r) + 0.55 * V.ruido(G.X.shape, (5, 12, 5), 3)
    f = np.minimum(f, np.sqrt((G.X - 3) ** 2 + (G.Y + 42) ** 2 + (G.Z - 1818) ** 2) - 5.0)              # nó de um raminho aparado
    ob = A._campo("gancho", f, G, 210, m["freixo_cinza"], 40)
    return _marcar_linha(ob, pts)


def _pano_do_sino(m):
    """Linho atado por cima do sino: cobre-o de z 1700 para cima e deixa a boca livre; o elo sai pelo meio do nó."""
    n = 24
    linhas = ((1760, 14.5, 3.4), (1755, 11.0, 2.0), (1749.5, 9.2, 0.3), (1743.5, 11.6, 0.8), (1737, 17.0, 1.2), (1731, 26.8, 1.2), (1723, 32.4, 1.2),
              (1713, 34.4, 1.4), (1701, 37.4, 2.6), (1701.5, 34.8, 1.6))
    vs, fs = [], []
    for i, (z, r, o) in enumerate(linhas):
        for k in range(n):
            a = 2 * math.pi * k / n
            rr = r + o * (math.sin(5 * a + 0.5) * 0.6 + 0.4 * math.sin(8 * a + 2))
            dz = (4.0 * math.sin(3 * a + 1) + 2.0 * math.sin(7 * a)) * (i >= 8) + 3.5 * math.sin(4 * a) * (i == 0)
            vs.append(_m((CJ.SINO[0] + rr * math.cos(a), CJ.SINO[1] + rr * math.sin(a), z + dz)))
    for i in range(len(linhas) - 1):
        for k in range(n):
            q = (k + 1) % n
            fs.append((i * n + k, (i + 1) * n + k, (i + 1) * n + q, i * n + q))
    PR = A._pr()
    ob = PR.malha("pano_do_sino", vs, fs, m["linho"])
    PR.uv_smart(ob, 80)
    pano = PR.acabar(ob, 70, wn=False)
    t = np.linspace(0, 4 * math.pi, 26)
    y0 = CJ.SINO[1]
    q = [(10.4 * math.cos(a), y0 + 10.4 * math.sin(a), 1747.8 + 3.4 * a / t[-1]) for a in t]
    q += [(12, y0 - 7, 1750), (17, y0 - 14, 1744), (24, y0 - 18, 1733), (30, y0 - 21, 1720)]
    return [pano, C.cordas("corda", [C.corda(_m(np.array(q)), 3.4, 4, .3)], m["corda"])]


def paleta():
    """A paleta da família; a brasa também atende por `luz_dele`, que é como a pintura dos kits conhece uma fonte de luz."""
    with open(os.path.join(AQUI, "design-familia-2.json"), encoding="utf-8") as fh:
        pal = json.load(fh)["paleta"]
    return dict(pal, luz_dele=pal["risco_aceso"])


def materiais(nivel, contexto=None):
    ctx = contexto or {}
    pal = ctx.get("paleta") or paleta()
    faz = ctx.get("material") or (lambda chave, d: A.material_simples("arma_t%db_%s" % (nivel, chave), d))
    m = {k: faz(k, pal[k]) for k in ("freixo_cinza", "linho", "corda", "bronze")}
    return dict(m, risco_aceso=faz("luz_dele", pal["risco_aceso"]))


def arma_1(m):
    pega = [A._cintas_linho("pega", 1064, 20.5, 9, 28, (15.2, 15.2), m["linho"], lados=12, esp=3.7, inclina=5.0)]
    corda, bronze = _colar(m)
    sino = A._sino(dict(m, ferro=m["bronze"]), "bronze")
    return {
        "haste": [_haste(m), _ponta(m)], "pega": pega, "colar": corda, "alfinete": bronze,
        "cabeca": [_metade(m, "metade_fora", FORA, 1, False, 1180), _metade(m, "metade_corpo", CORPO, -1, True, 1020)],
        "risco": _brasa_da_haste(m) + [_brasa_da_metade(m, FORA, 1, False), _brasa_da_metade(m, CORPO, -1, True)],
        "gancho": [_gancho(m)], "sino": sino + _pano_do_sino(m),
    }


def modelar(nivel, contexto=None):
    """{parte: [objetos]} da arma do nível, no referencial da pega."""
    partes = globals()["arma_%d" % nivel](materiais(nivel, contexto))
    for obs in partes.values():
        for ob in obs:
            A._marcar(ob)
    return partes


# ==========================================================================
# Pintura
# ==========================================================================
def _no_eixo(cj):
    """(q, s): ponto na secção e distância ao longo (m) de cada texel de madeira; o veio corre por s."""
    k = cj["v"]
    q, s = np.zeros((len(k), 3), np.float32), np.zeros(len(k), np.float32)
    h = np.isin(k, (CJ.CODIGO["haste"], CJ.CODIGO["toco"]))
    if h.any():
        x, y, z = cj["p"][h].T
        tr, zc = CJ.Tronco(), np.clip(z, 66, 1800)
        f = CJ._fase(z, np.arctan2(y - tr.cy(zc), x - tr.cx(zc)))
        r = np.hypot(x - tr.cx(zc), y - tr.cy(zc)) / 1000
        q[h], s[h] = np.stack([r * np.cos(f), r * np.sin(f), 0 * f], 1), z / 1000
    if (~h).any():
        q[~h, :2], s[~h] = cj["c"][~h][:, :2], cj["l"][~h][:, 0] + 3.0
        a = s[~h] * 11.0                                                 # as metades também torcem um pouco
        x, y = q[~h, 0].copy(), q[~h, 1].copy()
        q[~h, 0], q[~h, 1] = x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)
    return q, s


def freixo(g, p, pal):
    """Freixo passado na cinza: claro no alto do veio, carvão no fundo dele e nos nós. Perto da brasa a madeira é carvão em
    cubos, com fio aceso no fundo das gretas mais próximas."""
    import materiais as MAT
    import texturas as T
    L, sd = T.lin_hex, T.suave_degrau
    cj = {k: g["caj_" + k] for k in "pclv"}
    pos, z = g["pos"], cj["p"][:, 2]
    q, s = _no_eixo(cj)
    veio, fibra, racha = MAT._fibra(q, s, 71)
    m1, m2, m3 = T.ruido3(pos, 0.045, 811, 3), T.ruido3(pos, 0.011, 812, 3), T.ruido3(pos, 0.0024, 813, 2)
    # ---- o que queimou
    d = g["luz_d"] + 0.008 * (m2 - 0.5) + 0.004 * (m3 - 0.5)
    beira = 1 - sd(0.0032, 0.0072, d)                                    # beiço da racha: carvão inteiro
    fumo = np.exp(-(np.maximum(d - 0.005, 0) / 0.0045) ** 1.2)            # e a fuligem em volta
    ponteira = 1 - sd(55, 150, z + 110 * (m2 - 0.5) + 60 * (fibra - 0.5))
    quebra = np.where(g["nome"] == "metade_corpo", sd(0.90, 0.985, cj["l"][:, 1] + 0.05 * (m2 - 0.5)), 0)
    alto = np.where(g["nome"] == "metade_fora", sd(0.93, 1.0, cj["l"][:, 1] + 0.05 * (m2 - 0.5)), 0) * 0.8
    lambida = sd(0.62, 0.78, 0.6 * m1 + 0.4 * m2) * 0.50                 # o fogo lambeu a haste aqui e ali
    carvao = np.clip(np.max([beira, ponteira, quebra, alto], 0), 0, 1)
    # ---- os nós
    no = np.zeros(len(z), np.float32)
    h = cj["v"] == CJ.CODIGO["haste"]
    tr, zc = CJ.Tronco(), np.clip(z, 66, 1800)
    A_ = np.arctan2(cj["p"][:, 1] - tr.cy(zc), cj["p"][:, 0] - tr.cx(zc))
    for zn, an, _, alt in CJ.NOS:
        da = (A_ - math.radians(an) + math.pi) % (2 * math.pi) - math.pi
        e = np.hypot((z - zn) / alt, da * tr.d(zc) / 2 / 17.0) + 0.12 * (veio - 0.5)
        no = np.maximum(no, h * np.clip((1 - sd(0.30, 0.52, e)) + 0.55 * np.exp(-((e - 0.80) / 0.10) ** 2) + 0.35 * np.exp(-((e - 1.12) / 0.08) ** 2), 0, 1))
    # ---- madeira
    linha = sd(0.50, 0.24, veio)                                         # fundo do veio
    fino = sd(0.42, 0.22, fibra) * (0.4 + 0.8 * m2)
    fresta = np.clip(0.9 * g["cav"] + 0.9 * sd(0.75, 0.25, g["ao"]), 0, 1)
    escuro = np.clip(0.62 * linha + 0.34 * fino + 0.85 * racha + 0.70 * fresta + no + 0.75 * fumo + lambida * (0.35 + 0.65 * linha), 0, 1)
    gasto = np.clip(0.8 * g["quina"] + np.exp(-(g["viva"] / 0.0022) ** 1.3), 0, 1) * (0.35 + 0.9 * m3)
    k = 0.92 + 0.34 * (m1 - 0.5) + 0.42 * (fibra - 0.5) + 0.30 * (veio - 0.5) + 0.34 * gasto * (1 - fumo)
    cza, crv = L(pal["freixo_cinza"]["hex"]), L(pal["carvao"]["hex"])
    c = cza[None] * k[:, None]
    c = c * (1 - 0.93 * escuro)[:, None] + crv[None] * ((0.6 + 0.8 * m3) * 0.93 * escuro)[:, None]
    # ---- carvão em cubos: gretas atravessadas no veio, cinza fina no alto de cada cubo
    esp = np.concatenate([q[:, :2] * 1.0, (s * 0.62)[:, None]], 1).astype(np.float32)
    d1, d2, cel = T.voronoi3(esp + 0.0012 * (m3[:, None] - 0.5), 0.0062, 814)
    greta = 1 - sd(0.03, 0.17, d2 - d1)
    cv = crv[None] * ((0.45 + 0.75 * cel + 0.5 * (m3 - 0.5)) * (1 - 0.75 * greta))[:, None]
    po = np.clip(sd(0.62, 0.80, 0.5 * m2 + 0.5 * m3 + 0.25 * gasto), 0, 1) * (1 - greta) * 0.55
    cv = cv * (1 - po)[:, None] + cza[None] * (0.72 * po)[:, None]
    c = (c * (1 - carvao)[:, None] + cv * carvao[:, None]) * (0.30 + 0.70 * g["ao"] ** 1.1)[:, None]
    luz = L(pal["risco_aceso"]["hex"])
    acesa = greta * carvao * np.exp(-(np.maximum(g["luz_d"] - 0.0010, 0) / 0.0026) ** 1.5) * sd(0.35, 0.62, m2)
    return dict(cor=c.astype(np.float32), rug=np.clip(0.92 + 0.03 * carvao - 0.05 * gasto, 0.8, 0.97).astype(np.float32), met=np.zeros(len(z), np.float32),
                h=(0.55 * veio + 0.22 * fibra - 0.6 * racha - 0.4 * no) * (1 - carvao) + carvao * (0.35 - 0.75 * greta),
                emi=(luz[None] * (0.42 * acesa)[:, None]).astype(np.float32))


def pano_linho(g, p, pal):
    """Tiras de linho cru: fio ao longo da tira, beirada desfiada; suja onde a mão fecha e encardida na barra do sino."""
    import texturas as T
    L, sd = T.lin_hex, T.suave_degrau
    pos, z = g["pos"], g["caj_p"][:, 2]
    m1, m2, m3 = T.ruido3(pos, 0.030, 821, 3), T.ruido3(pos, 0.008, 822, 3), T.ruido3(pos, 0.0020, 823, 2)
    pega = g["nome"] == "pega"
    fio = T.ruido3(np.stack([pos[:, 0] * 0.12, pos[:, 1] * 0.12, z / 1000], 1).astype(np.float32), 0.0013, 824, 2)       # voltas quase deitadas
    prumo = T.ruido3(pos * np.array([1, 1, 0.12], np.float32), 0.0016, 825, 2)
    fio = np.where(pega, fio, 0.5 * fio + 0.5 * prumo)
    mao = np.where(pega, np.exp(-((z - 1156) / 52) ** 4), 0) * (0.55 + 0.7 * m1)
    barra = np.where(pega, 0, sd(1722, 1700, z + 14 * (m2 - 0.5))) * 0.8
    sujo = np.clip(mao + barra + 0.5 * sd(0.58, 0.8, m1), 0, 1)
    fresta = np.clip(0.9 * g["cav"] + 1.0 * sd(0.80, 0.30, g["ao"]) + 0.7 * np.exp(-(g["junta"] / 0.0018) ** 1.3), 0, 1)
    c = L(pal["linho"]["hex"])[None] * (1 - sujo)[:, None] + L("#A3946F")[None] * sujo[:, None]
    c = c * (0.80 + 0.50 * (fio - 0.4) + 0.28 * (m2 - 0.5) + 0.12 * (m3 - 0.5))[:, None]
    c = c * (1 - 0.62 * fresta)[:, None] * (0.35 + 0.65 * g["ao"])[:, None]
    return dict(cor=np.clip(c, 0, 1).astype(np.float32), rug=np.full(len(z), 0.92, np.float32), met=np.zeros(len(z), np.float32), h=0.45 * fio + 0.12 * m3)


# ==========================================================================
# Saída: kits/glb/arma_t1b.glb
# ==========================================================================
@contextlib.contextmanager
def _pintura_da_familia(PT, pal):
    """Empresta o pintor de kits (uma textura por encaixe) com a paleta e as superfícies daqui; devolve tudo no fim."""
    import materiais as MAT
    guarda = PT.NIVEIS[1], PT.json, PT._campos

    def campos(c, cfg, guia, luzes, solidos, sup):
        g = guarda[2](c, cfg, guia, luzes, solidos, sup)
        g.update({"caj_" + k: v for k, v in MAT._caj(c).items()})
        g["luz_d"] = PT.cKDTree(PT._amostrar(luzes, 4e-6)[0]).query(g["pos"])[0].astype(np.float32)
        PB.anotar(c, g, sup)
        return g
    PT.NIVEIS[1] = dict(
        superficie=PB.anotando({
            "freixo_cinza": (freixo, {}), "linho": (pano_linho, {}),
            "corda": (PT.corda, dict(cor="corda", beira="#C9B98F", sujo="#2A2114")),
            "bronze": (PT.metal_nobre, dict(cor="bronze", patina="#2F3427", beira="#C09A5E", rug=0.60, claro=0.62, escova=0.05, mossa=1.2, mancha=0.70)),
            "luz_dele": (PT.luz_viva, dict(luz="luz_dele", nucleo="nucleo_da_brasa", sujo="#26221F", base=0.24, crosta=1.0, forte=(), forca=1.0)),
        }), derrama=dict(luz="luz_dele", forca=0.16, alcance=0.005), teto="#FFFFFF", especular=0.30)
    pal = dict(pal, nucleo_da_brasa={"hex": "#D9FFF4"})
    PT._campos = campos

    def ler(txt):
        d = json.loads(txt)
        return {"niveis": [{"paleta": pal}]} if isinstance(d, dict) and "niveis" in d else d
    PT.json = types.SimpleNamespace(loads=ler, dumps=json.dumps)
    try:
        yield
    finally:
        PT.NIVEIS[1], PT.json, PT._campos = guarda


def gerar(base, saida=None, campos=None):
    """Mesmo caminho do kits.py (cena, contexto, mão, acabamento, pintura, exportação), com a paleta da família."""
    import kits as K
    import pintura as PT
    bpy.ops.wm.open_mainfile(filepath=base)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    if arm.animation_data:
        arm.animation_data.action = None
    K.H.pose_descanso(arm)
    bpy.context.view_layer.update()
    por, pal = K.separar(), paleta()
    ctx = C.Contexto(arm, por, {"niveis": [{"paleta": pal}]}, 1)
    with PT.desenho_na_textura(C):
        obs = K.colocar_arma(sys.modules[__name__], 1, ctx)
    ctx.posar()
    C.acabar(obs, 1)
    with _pintura_da_familia(PT, pal):
        obs = PT.pintar_kit("arma", 1, obs)
    obs[0].data.materials[0].name = "kit1b_arma"
    ob = K.juntar(obs, "arma_t1b")
    ob.data.validate(verbose=True)
    pasta = pathlib.Path(saida).resolve() if saida else pathlib.Path(AQUI) / "glb"
    PB.gravar("arma_t1b", pasta, campos)
    print("[arma_b]", K.tris(ob), "triângulos,", K.exportar([ob], arm, pasta / "arma_t1b.glb") // 1024, "kB")
    G.acender(pasta / "arma_t1b.glb", *LUZ, cinza=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--saida")
    ap.add_argument("--campos")
    a_ = ap.parse_args()
    gerar(a_.base, a_.saida, a_.campos)
