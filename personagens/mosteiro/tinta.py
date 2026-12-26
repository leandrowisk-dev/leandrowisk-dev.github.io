"""A pintura da gente do mosteiro: um atlas só, igual para os três. Usado por `montagem.py`.

    tinta.imagens(base, pecas, cenas)     # {papel: bytes} das quatro imagens do .glb

Parte do atlas aprovado do lacaio. Mudam dois blocos: o crânio, sem o risco (`cranio_sem_risco/`), e o da roçadoura, onde moram as sete
peças novas (`pecas.REG`). O resto é copiado bloco a bloco, sem recomprimir. As peças são pintadas como as do lacaio: em mm, na posição
3D de cada ponto da malha cheia, com ruído do estúdio; o que se repete (tábuas, forros, topo da madeira) é desenhado em 2D.
"""
import io
import math
import pathlib

import numpy as np
from scipy.ndimage import distance_transform_edt
from PIL import Image

import atlas_variantes as AV
import pecas as PC
import pintura as PT
import texturas as T
import variantes as VR
from pintura import gauss, lin, liso, mist, r3

AQUI = pathlib.Path(__file__).resolve().parent
SS = 4                                                         # superamostra sobre o atlas de 1024
W, H = 256, 492
CRANIO = (464, 528, 304, 496)                                  # x, y do alto, largura, altura, em px de 1024 (múltiplos de 16)
BLOCO = (768, 528, 256, 496)                                   # o mesmo, para o bloco das peças (4 px de margem em cima)

C = {k: lin(v) for k, v in dict(
    veu="#CFC7B4", prega="#9E9684", borda="#DED7C6",
    feltro="#3A3536", feltro_aresta="#6A625A", feltro_vale="#242122", po="#575048",
    tabua="#7D674B", veio="#54442F", tabua_aresta="#97805F",
    pao="#A8703F", crosta="#C08B55", tostado="#6E4023", farinha="#CDB48C",
    pano="#5F6375", pano_claro="#7A7F92", pano_vale="#3D404E",
    couro="#62432E", gasto="#85603F", couro_vale="#3A271B", cortada="#A07E58",
    madeira="#6B5A47", pega="#7F6C55", madeira_veio="#3E3226",
    ferro="#8A8C90", polido="#A9ABAE", ferro_escuro="#55575C", ferrugem="#6B4630",
    burel="#42454F", crista="#5F6371", burel_vale="#292B33", bainha="#957950").items()}


# ==========================================================================
# Pontos do atlas sobre a malha cheia
# ==========================================================================
def _pontos(p, regs):
    """Desenha a peça no bloco. Devolve linha, coluna (do alto), pos, normal, ab, mm por px em x e em y e a face."""
    uv = (p.uv - [768, 0]) * SS
    m = np.zeros(len(uv), bool)
    c = p.uv.mean(1) - [768, 0]
    for r in regs:
        x, y, w, h = PC.REG[r]
        m |= (c[:, 0] > x) & (c[:, 0] < x + w) & (c[:, 1] > y) & (c[:, 1] < y + h)
    k = np.nonzero(m)[0]
    tri = np.full((H * SS, W * SS), -1, np.int32)
    bar = np.zeros((H * SS, W * SS, 3), np.float32)
    q = uv[k] - .5
    q[..., 1] = H * SS - 1 - q[..., 1]
    for i, ((x0, y0), (x1, y1), (x2, y2)) in enumerate(q):
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-6:
            continue
        a0, a1 = max(math.ceil(min(x0, x1, x2) - .01), 0), min(math.floor(max(x0, x1, x2) + .01), W * SS - 1)
        b0, b1 = max(math.ceil(min(y0, y1, y2) - .01), 0), min(math.floor(max(y0, y1, y2) + .01), H * SS - 1)
        if a1 < a0 or b1 < b0:
            continue
        yy, xx = np.mgrid[b0:b1 + 1, a0:a1 + 1]
        a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den
        b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den
        g = 1 - a - b
        ok = (a >= -1e-4) & (b >= -1e-4) & (g >= -1e-4)
        tri[yy[ok], xx[ok]] = k[i]
        bar[yy[ok], xx[ok]] = np.stack([a[ok], b[ok], g[ok]], 1)
    r, c = np.nonzero(tri >= 0)
    t, B = tri[r, c], bar[r, c][..., None]
    pos, n, ab = ((x[t] * B).sum(1) for x in (p.co, p.normais(), p.ab))
    # mm por px do atlas superamostrado, em cada eixo da imagem
    e1, e2 = p.co[:, 1] - p.co[:, 0], p.co[:, 2] - p.co[:, 0]
    d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    det = np.where(np.abs(det) < 1e-6, 1e-6, det)
    dx = np.linalg.norm((e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det[:, None], axis=1)
    dy = np.linalg.norm((-e1 * d2[:, 0:1] + e2 * d1[:, 0:1]) / det[:, None], axis=1)
    return dict(r=r, c=c, pos=pos, n=n / np.linalg.norm(n, axis=1, keepdims=True), ab=ab, dx=dx[t], dy=dy[t], t=t)


def _direcoes(n):
    i = np.arange(n) + .5
    f, g = np.arccos(1 - i / n), math.pi * (1 + 5 ** .5) * i
    return np.stack([np.cos(g) * np.sin(f), np.sin(g) * np.sin(f), np.cos(f)], 1)


def _oclusao(F, arv, dist, raios=20):
    """Oclusão (0 a 1) na resolução do atlas de 1024, contra a pessoa inteira em T-pose."""
    ch = F["r"] // SS * W + F["c"] // SS
    _, um, inv = np.unique(ch, return_index=True, return_inverse=True)
    P, N_ = F["pos"][um], F["n"][um]
    D = _direcoes(raios)
    aux = np.where(np.abs(N_[:, 2:3]) < .9, [[0, 0, 1.0]], [[1.0, 0, 0]])
    x = np.cross(aux, N_)
    x /= np.linalg.norm(x, axis=1, keepdims=True)
    y = np.cross(N_, x)
    out = np.zeros(len(um))
    from mathutils import Vector
    for i in range(len(um)):
        o = Vector((P[i] + N_[i] * 1.2).tolist())
        s = 0.0
        for d in (D[:, :1] * x[i] + D[:, 1:2] * y[i] + D[:, 2:3] * N_[i]).tolist():
            h = arv.ray_cast(o, Vector(d), dist)
            s += 1.0 if h[0] is None else (h[3] / dist) ** .8
        out[i] = s / raios
    a = np.ones((H * W,))
    a[ch[um]] = out
    # um pouco de alisamento, sem sair da ilha
    m = np.zeros(H * W)
    m[ch[um]] = 1
    a, m = a.reshape(H, W), m.reshape(H, W)
    from scipy.ndimage import gaussian_filter
    a = gaussian_filter(a * m, .9) / np.maximum(gaussian_filter(m, .9), 1e-3)
    return a.ravel()[ch][...].astype(np.float32), inv


def _curva(F):
    """Côncavo (-) e convexo (+) da peça, pela normal lisa: quanto ela abre por mm."""
    n = np.zeros((H * SS, W * SS, 3), np.float32)
    m = np.zeros((H * SS, W * SS), bool)
    p = np.zeros_like(n)
    n[F["r"], F["c"]], p[F["r"], F["c"]], m[F["r"], F["c"]] = F["n"], F["pos"], True
    k = 6
    out, tem = np.zeros(m.shape, np.float32), np.zeros(m.shape, bool)
    for ax in (0, 1):
        a, b = np.roll(n, -k, ax), np.roll(n, k, ax)
        pa, pb = np.roll(p, -k, ax), np.roll(p, k, ax)
        ok = np.roll(m, -k, ax) & np.roll(m, k, ax) & m
        d = pa - pb
        L = np.maximum((d ** 2).sum(-1), 4)
        out += np.where(ok, ((a - b) * d).sum(-1) / L, 0)
        tem |= ok
    # a normal muda aos degraus, um por triângulo: alisa por cima deles
    from scipy.ndimage import gaussian_filter
    out = gaussian_filter(np.clip(out * 100, -4, 4), 3 * SS) / np.maximum(gaussian_filter(tem.astype(np.float32), 3 * SS), 1e-3)
    return np.clip(out[F["r"], F["c"]], -4, 4)                   # graus de abertura, em 1/100 por mm


# ==========================================================================
# Panos, feltro e couro (3D)
# ==========================================================================
def _sim(p):
    return np.c_[np.abs(p[:, 0]), p[:, 1:]]


def pinta_veu(F):
    p, (u, v), k = _sim(F["pos"]), F["ab"].T, F["k"]
    larga, media = r3(p, 85, 11, 2), r3(p, 24, 12, 3)
    cor = C["veu"] * (1 + .10 * (larga - .5) + .08 * (media - .5))[:, None]
    # as quatro pregas: vale quente e escuro, crista clara
    pr = np.cos(2 * math.pi * 2.15 * v + .2) * liso(.45, .9, u) * liso(1.0, .85, v)
    cor = mist(cor, C["prega"], np.clip(1.0 * liso(.1, -.9, pr) + .35 * liso(0, -1.2, k), 0, .95))
    cor = mist(cor, C["borda"], np.clip(.55 * liso(.2, .95, pr) + .3 * liso(.3, 1.5, k), 0, .8))
    # trama: fios nos dois sentidos, só como relevo
    fio = r3(p * [1, 1, .12], 3.6, 13, 1) + r3(p * [.12, .12, 1], 3.6, 14, 1) - 1
    cor = cor * (1 + .10 * fio)[:, None]
    bar = np.maximum(liso(.945, .955, u), liso(.030, .018, u))   # bainhas: na barra e no rosto
    cost = np.maximum(gauss(u - .945, .005), gauss(u - .034, .005))
    cor = mist(cor, C["borda"] * 1.03, .7 * bar)
    cor = mist(cor, C["prega"] * .8, .60 * cost)
    alt = .22 * fio + .8 * bar - .8 * cost + 1.4 * (media - .5)
    return cor * .88, .92 - .03 * bar, 0, alt


def pinta_feltro(F):
    p, (r, a) = F["pos"], F["ab"].T
    fibra = r3(p, 3.2, 21, 2)
    tufo, larga = r3(p, 13, 22, 3), r3(p, 60, 23, 3)
    cor = C["feltro"] * (1 + .55 * (tufo - .5) + .45 * (larga - .5) + .40 * (fibra - .5))[:, None]
    # poeira do caminho no alto da copa e na aba, em manchas
    cor = mist(cor, C["po"], .55 * liso(.52, .80, larga * .6 + tufo * .4) * (liso(1.05, 1.3, r) + liso(.75, .4, r)))
    # vale: a volta da copa
    vale = np.exp(-((r - 1.02) / .10) ** 2)
    cor = mist(cor, C["feltro_vale"] * .7, .85 * vale)
    # suor antigo: uma linha torta e clara logo acima da aba
    cor = mist(cor, C["po"] * 1.1, .45 * gauss(r - .80 - .05 * np.sin(3 * a), .022))
    # a beira gasta e clara, 10 mm: é ela que recorta o chapéu no chão
    be = liso(1.895, 1.93, r + .02 * (tufo - .5))
    cor = mist(cor, C["feltro_aresta"] * (1.05 + .5 * (fibra - .5))[:, None], .95 * be)
    alt = 1.3 * (tufo - .5) + .55 * (fibra - .5) + 1.8 * (larga - .5) + .7 * be
    return cor, .96 - .03 * be, 0, alt


def pinta_burel(F, bico=False):
    """Burel tingido de azul escuro, de trama grossa. As pregas são largas e atravessadas: riscos ao comprido, num castanho liso, liam-se como cabelo."""
    p, (u, v) = _sim(F["pos"]), F["ab"].T
    larga, no = r3(p, 70, 31, 3), r3(p, 9, 32, 2)
    # duas direções do pano: em volta e para baixo. O bico começa com as do capuz, para a trama não quebrar na raiz, e passa às dele
    em, ao = np.arctan2(p[:, 0], -(p[:, 1] + 34)) * 95, p[:, 2]
    f = np.sin((ao + .30 * p[:, 1] + 44 * (larga - .5)) / 47 * 2 * math.pi)
    q = liso(1545, 1440, p[:, 2]) * (1 if bico else liso(.03, .12, u))

    def pano(em, ao):
        fina = r3(np.c_[em / 9, ao / 1.3, 0 * u], 5, 35, 2) + r3(np.c_[em / 1.3, ao / 9, 0 * u + 9], 5, 36, 2)
        grossa = r3(np.c_[em / 5, ao, 0 * u], 13, 37, 2) + r3(np.c_[em, ao / 5, 0 * u + 40], 13, 38, 2)
        return .5 * fina - .5, .5 * grossa - .5
    trama, grossa = pano(em, ao)
    if bico:                                                   # pregas compridas e em viés, poucas: anéis certos liam-se como cauda
        m, em, ao = liso(.14, .30, u), np.abs(2 * v - 1) * 90, u * 800
        t2, g2 = pano(em, ao)
        f2 = np.sin((ao + 70 * np.cos(math.pi * v) + 130 * (larga - .5)) / 165 * 2 * math.pi)
        trama, grossa, f, q = trama * (1 - m) + t2 * m, grossa * (1 - m) + g2 * m, f * (1 - m) + f2 * m, q * (1 - m) + .6 * m
    cor = C["burel"] * (1 + .30 * (larga - .5) + .9 * trama + .8 * grossa)[:, None]
    cor = mist(cor, C["crista"], .62 * q * liso(.1, 1, f))
    cor = mist(cor, C["burel_vale"], .62 * q * liso(-.1, -1, f))
    # bainha clara: na barra do pescoço e na ponta do bico, a mesma do rosto
    be = liso(.962, .972, u) if bico else liso(.935, .95, u)
    cor = mist(cor, C["bainha"] * (1 + .8 * trama)[:, None], be)
    return cor, .96 + 0 * u, 0, 1.6 * trama + 1.8 * grossa + 3.0 * q * f + 1.0 * be


def beira():
    """Bainha do rosto: 34 px = 105 mm ao comprido, 32 px = 54 mm em volta do rolo. Cosida a fio escuro do lado do pano."""
    X, Y = _grelha("beira", 105, 54)
    q = np.c_[X, Y, 0 * X]
    trama = .5 * (r3(np.c_[X / 7, Y, 0 * X], 4, 39, 2) + r3(np.c_[X, Y / 7, 0 * X + 9], 4, 40, 2)) - .5
    cor = C["bainha"] * (1 + .7 * trama + .16 * (r3(q, 22, 41, 2) - .5))[:, None]
    pt = gauss(Y - 20, 1.5) * (np.sin(X / 105 * 9 * 2 * math.pi) > -.2)
    cor = mist(cor, C["burel_vale"], .75 * pt)
    return cor, .95 + 0 * X, 1.4 * trama - 1.0 * pt


def _couro(p, F, gasto):
    larga, media, fina = r3(p, 90, 41, 3), r3(p, 26, 42, 3), r3(p, 7, 43, 2)
    cor = C["couro"] * (1 + .50 * (larga - .5) + .30 * (media - .5))[:, None]
    cor = mist(cor, C["couro_vale"], .55 * liso(.60, .78, media * .5 + larga * .5))
    g = np.clip(gasto * (.55 + .9 * (media - .25)), 0, 1)
    cor = mist(cor, C["gasto"] * (1 + .25 * (fina - .5))[:, None], .92 * g)
    # flor do couro: células de 5 mm, e vincos largos onde ele dobra
    d1, d2, _ = T.voronoi3((p / 1000).astype(np.float32), .0062, 44)
    cel = liso(.02, .16, d2 - d1)
    vinco = 1 - np.abs(2 * r3(p, 48, 45, 3) - 1)
    vinco = liso(.90, .985, vinco) * liso(.35, .6, larga) * liso(8, 55, p[:, 0])          # nada no eixo do espelho
    cor = mist(cor, C["couro_vale"] * .8, .65 * vinco + .16 * (1 - cel))
    # fagulhas da forja: pontos queimados
    e1, _, vl = T.voronoi3((p / 1000).astype(np.float32), .034, 46)
    f = liso(.12, .07, e1) * (vl > .45)
    cor = mist(cor, C["couro_vale"] * .35, .9 * f)
    rug = .62 + .10 * (media - .5) - .18 * g + .12 * vinco + .15 * f
    alt = .55 * cel - 1.5 * vinco + .5 * (fina - .5) + 1.8 * (larga - .5) - .8 * f
    return cor, rug, alt


def _aresta(cor, rug, alt, d, larg, ruido, ponto):
    """Beira cortada, clara, com uma linha de costura por dentro. d = mm até a beira."""
    be = liso(larg, larg - 3, d + 5 * (ruido - .5))
    cor = mist(cor, C["cortada"] * (1 + .35 * (ruido - .5))[:, None], .95 * be)
    s = gauss(d - larg - 9, 1.7)
    cor = mist(cor, C["couro_vale"] * .6, .7 * s)
    cor = mist(cor, C["cortada"] * .9, .85 * gauss(d - larg - 9, 1.5) * liso(-.2, .1, np.sin(ponto / 13 * 2 * math.pi)))
    return cor, rug + .12 * be, alt + 1.0 * be - 1.0 * s


def pinta_pala(F):
    p, (s, t) = _sim(F["pos"]), F["ab"].T
    # gasto: o alto dos ombros, onde ele carregou o sino
    ombro = np.exp(-((p[:, 0] - 225) / 85) ** 2 - ((p[:, 1] + 5) / 130) ** 2)
    cor, rug, alt = _couro(p, F, np.clip(1.15 * ombro + .25 * np.exp(-((s - .62) / .10) ** 2) + .35 * liso(.5, 2.0, F["k"]), 0, 1))
    cor = mist(cor, C["couro_vale"] * .8, .55 * liso(.10, .0, s))          # entra debaixo do linho
    # escorrido de chuva na queda
    esc = r3(np.c_[p[:, 0] + p[:, 1], 0 * s, p[:, 2] / 9], 16, 47, 2) * liso(.65, .85, s)
    cor = mist(cor, C["couro_vale"], .35 * liso(.55, .8, esc))
    cor = mist(cor, C["couro_vale"] * .7, .5 * liso(-.1, -1.6, F["k"]))
    k = np.linspace(0, 1, 60)
    d = (1 - s) * np.interp(t, k, PC.pala_mm(k))
    cor, rug, alt = _aresta(cor, rug, alt, d, 16, r3(p, 12, 48, 2), t * 1000)
    return cor, rug, 0, alt


def pinta_aba(F):
    p, (a, w) = _sim(F["pos"]), F["ab"].T
    z = PC.ABA_Z[0] - a * (PC.ABA_Z[0] - PC.ABA_Z[1])
    joelho = np.exp(-((p[:, 0] - 95) / 50) ** 2 - ((z - 640) / 130) ** 2)
    cor, rug, alt = _couro(p, F, np.clip(.75 * joelho + .5 * np.exp(-((z - 1230) / 60) ** 2) * liso(40, 90, p[:, 0]), 0, 1))
    # fuligem no meio, de limpar as mãos
    fu = np.exp(-(p[:, 0] / 70) ** 2 - ((z - 820) / 120) ** 2) * liso(.3, .7, r3(p, 40, 49, 3))
    cor = mist(cor, C["couro_vale"] * .55, .75 * fu)
    cor = mist(cor, C["couro_vale"] * .7, .55 * np.exp(-((z - PC.CINTA_Z) / 34) ** 2))      # sujo e apertado debaixo da cinta
    meia = np.interp(z, *PC.ABA_MEIA)
    d = np.minimum((1 - np.abs(w)) * meia, np.minimum(z - PC.ABA_Z[1], PC.ABA_Z[0] - 14 - z))
    cor, rug, alt = _aresta(cor, rug, alt, d, 14, r3(p, 12, 50, 2), np.where((z - 380 < 40) | (z > 1270), p[:, 0], z))
    return cor, rug, 0, alt


# ==========================================================================
# Ferro, madeira do cabo (3D) e pão
# ==========================================================================
def pinta_ferro(F, L):
    """L = pontos no referencial da ferramenta, mm. As contas são em mm / 1,27: y -135 é a face plana que batia no bronze."""
    y, r = L[:, 1] / 1.27, np.hypot(L[:, 0], L[:, 2] + PC.MALHO["pega"]) / 1.27
    d1, d2, vl = T.voronoi3((L / 1000).astype(np.float32), .017, 51)
    crista = liso(.20, .02, d2 - d1)
    m1, m2 = r3(L, 40, 52, 3), r3(L, 9, 53, 2)
    cor = C["ferro"] * (.86 + .22 * (vl - .5) + .20 * crista + .15 * (m1 - .5))[:, None]
    rug, met = .38 + .08 * (vl - .5) - .10 * crista + .08 * (m2 - .5), np.full(len(y), .55)
    # carepa escura nos fundos: em volta do olho e no pescoço do badalo
    ca = np.clip(liso(24, 40, y + 60 * 0) * 0 + np.exp(-((y + 34) / 13) ** 2) + np.exp(-((y - 30) / 9) ** 2) + liso(.62, .78, m1 * .6 + m2 * .4) * .8, 0, 1)
    cor = mist(cor, C["ferro_escuro"] * .45, .80 * ca)
    rug, met = rug + .34 * ca, met * (1 - .75 * ca)
    fe = liso(.62, .8, m2 * .5 + r3(L, 22, 54, 2) * .5) * np.clip(np.exp(-((y - 118) / 14) ** 2) + np.exp(-((np.abs(y) - 24) / 7) ** 2), 0, 1)
    cor = mist(cor, C["ferrugem"] * .8, .7 * fe)
    rug, met = rug + .4 * fe, met * (1 - fe)
    # o disco polido: quarenta anos a bater no bronze
    di = liso(41.5, 38.5, r + 1.5 * (m2 - .5)) * (y < -128)
    cor = mist(cor, C["polido"] * 1.35, di)
    rug, met = rug * (1 - di) + (.34 + .10 * (m2 - .5)) * di, met * (1 - di) + .35 * di
    anel = gauss(r - 43.5, 1.6) * (y < -125)
    cor = mist(cor, C["ferro_escuro"] * .5, .7 * anel)
    toco = liso(130, 135, y)                                    # o corte da argola: metal vivo
    cor = mist(cor, C["polido"], .8 * toco)
    return cor, np.clip(rug, .18, .95), met, (.012 * np.minimum(d1 * 17, 10) ** 2 + .5 * (m2 - .5)) * (1 - di) - .8 * anel


def _madeira(q, base, veio, clara, semente):
    """q: mm, com z ao comprido da fibra."""
    e = np.c_[q[:, 0], q[:, 1], q[:, 2] / 15]
    v1, v2, l = r3(e, 5.0, semente, 3), r3(e, 12, semente + 1, 2), r3(np.c_[q[:, :2], q[:, 2] / 5], 45, semente + 2, 3)
    cor = base * (1 + .35 * (l - .5))[:, None]
    cor = mist(cor, clara, .45 * liso(.52, .72, l))
    cor = mist(cor, veio, .80 * liso(.52, .70, v1))
    cor = mist(cor, veio * .8, .55 * liso(.56, .72, v2))
    racha = liso(.82, .92, v1) * liso(.45, .65, r3(np.c_[q[:, :2] * 0, q[:, 2]], 90, semente + 3, 1))
    cor = mist(cor, veio * .35, .8 * racha)
    return cor, .82 + .08 * liso(.6, .8, v1), .45 * (1 - liso(.5, .74, v1)) - .8 * racha


def pinta_cabo(F, L):
    s = L[:, 2] + PC.MALHO["pega"]
    cor, rug, alt = _madeira(L, C["madeira"], C["madeira_veio"], C["pega"], 61)
    pg = liso(700, 760, s) * liso(985, 955, s)
    cor = mist(cor, C["pega"] * 1.05, .55 * pg)
    cor *= (1 - .40 * gauss(s - 715, 18) - .45 * liso(120, 45, s))[:, None]
    return cor, rug - .27 * pg, 0, alt * (1 - .5 * pg)


def pinta_pao(F):
    c = np.array([-155.0, -398, 953])
    q = F["pos"] - c
    r = np.hypot(q[:, 0], q[:, 1]) / 85
    m1, m2, m3 = r3(q, 34, 71, 3), r3(q, 9, 72, 3), r3(q, 3.5, 73, 2)
    cor = C["pao"] * (1 + .30 * (m1 - .5) + .30 * (m2 - .5))[:, None]
    cor = mist(cor, C["tostado"], .75 * liso(.55, .95, r + .35 * (m1 - .5)) + .25 * liso(.6, .8, m2))
    cor = mist(cor, C["farinha"], .55 * liso(.50, .72, m1 * .5 + m3 * .5) * liso(.95, .5, r))
    d = q[:, 0] * .5 + q[:, 1] * .87                              # um só corte, reto
    corte = liso(8.5, 6, np.abs(d) + 2 * (m2 - .5)) * liso(.88, .80, r)
    cor = mist(cor, C["crosta"] * 1.12, .95 * corte)
    cor = mist(cor, C["tostado"] * .8, .8 * gauss(np.abs(d) - 9, 1.6) * liso(.90, .82, r))
    d1 = T.voronoi3((q / 1000).astype(np.float32), .012, 74)[0]
    rac = liso(.55, .8, d1) * liso(.35, .7, r)
    cor = mist(cor, C["crosta"], .35 * rac)
    return cor, .85 - .10 * liso(.6, .9, r), 0, 1.6 * (m2 - .5) + .6 * (m3 - .5) - 1.5 * corte * m2


# ==========================================================================
# O que se repete (2D)
# ==========================================================================
def _grelha(reg, mmx, mmy):
    x, y, w, h = PC.REG[reg]
    X, Y = np.meshgrid((np.arange(w * SS) + .5) / (w * SS) * mmx, (np.arange(h * SS)[::-1] + .5) / (h * SS) * mmy)
    return X.ravel(), Y.ravel()


def tabuas():
    """Três tábuas, 48 px de altura para 135 mm, 256 px para 780 mm. Cada uma começa com 1,5% de quina clara (o chanfro)."""
    X, Y = _grelha("tabua", 780, 135)
    v = Y / 135
    f = np.clip((v * 3).astype(int), 0, 2)
    q = np.c_[Y + 300 * f, 0 * X + 90 * f, X + 500 * f]
    cor, rug, alt = _madeira(q, C["tabua"], C["veio"], C["tabua_aresta"], 81)
    # anéis largos da tábua serrada ao meio
    y = (v * 3 - f) * 45 - 22 + 6 * np.sin(X / 170 + 2 * f) + 7 * (r3(q, 160, 85, 2) - .5)
    an = np.sin(np.sign(y) * np.abs(y) ** 1.25 / 2.6 + f)
    cor = mist(cor, C["veio"], .38 * liso(.3, .95, an))
    # nós
    for i, (kx, ky, r) in enumerate(((130, 24, 6), (430, 66, 7.5), (610, 112, 5.5), (300, 110, 4))):
        d = np.hypot((X - kx) / 1.8, Y - ky)
        cor = mist(cor, C["veio"] * .55, .85 * liso(r, r * .6, d) + .45 * gauss(d - r * 1.5, 1.6))
        alt = alt - .8 * liso(r, r * .6, d)
    b = v * 3 - f
    junta = np.maximum(liso(.022, .0, b), liso(.978, 1.0, b))
    cor = mist(cor, C["veio"] * .3, .75 * junta)
    ar = liso(.035, .040, b) * liso(.112, .106, b)                 # a faixa que o chanfro lê: v = .02 a .035 da folha inteira
    cor = mist(cor, C["tabua_aresta"] * 1.12, .85 * ar)
    return cor, np.clip(rug - .04, .5, .95), alt - 1.0 * junta


def topo():
    X, Y = _grelha("topo", 40, 40)
    r = np.hypot(X - 17, Y - 14) + 2.5 * (r3(np.c_[X, Y, 0 * X], 14, 86, 2) - .5)
    cor = mist(C["tabua_aresta"], C["veio"], .65 * liso(.1, .9, np.sin(r * 1.9)))
    cor = mist(cor, C["veio"] * .4, .5 * liso(.75, .9, r3(np.c_[X, Y, 0 * X], 5, 87, 2)))
    return cor, .88 + 0 * X, .4 * np.sin(r * 1.9)


def rolo():
    """Pano azul enrolado: 80 px = 230 mm ao comprido, 40 px = 236 mm em volta, com a ponta solta e um atilho de palha."""
    X, Y = _grelha("rolo", 230, 236)
    q = np.c_[X, 38 * np.cos(Y / 37.5), 38 * np.sin(Y / 37.5)]
    m1, m2 = r3(q, 40, 91, 3), r3(q, 7, 92, 2)
    dob = r3(np.c_[X * .22, q[:, 1:]], 17, 93, 2)
    cor = C["pano"] * (1 + .30 * (m1 - .5) + .22 * (m2 - .5))[:, None]
    cor = mist(cor, C["pano_vale"], .7 * liso(.48, .2, dob))
    cor = mist(cor, C["pano_claro"], .55 * liso(.56, .8, dob))
    pt = Y - 52 + 5 * np.sin(X / 38)
    cor = mist(cor, C["pano_vale"] * .5, .85 * liso(0, 1, pt) * liso(9, 1, pt))
    cor = mist(cor, C["pano_claro"] * 1.08, .8 * liso(-9, -7, pt) * liso(1, 0, pt))
    at = gauss(X - 66, 4.0) + gauss(X - 172, 4.0)
    li = np.maximum(liso(5.5, 4.0, np.abs(X - 66)), liso(5.5, 4.0, np.abs(X - 172)))
    cor = mist(cor, C["pano_vale"] * .5, .55 * at)
    cor = mist(cor, PT.C["palha"] * (.55 + .5 * (np.sin((Y + X * 1.2) / 2.4) > -.2))[:, None], li)
    return cor, .93 + 0 * X, 1.4 * dob - 1.6 * at + 2.0 * li + .3 * m2 + 1.4 * liso(1, 0, pt)


def tira():
    """Tira de couro cru, gasta: 54 px = 160 mm ao comprido, 24 px = 38 mm de largo. Beiras cortadas claras, pesponto por dentro."""
    X, Y = _grelha("tira", 160, 38)
    q = np.c_[X, Y, 0 * X]
    m1, m2 = r3(np.c_[X / 3, Y, 0 * X], 16, 121, 3), r3(q, 4, 122, 2)
    cor = mist(C["couro"] * 1.1, C["gasto"] * 1.12, .35 + .6 * liso(.35, .65, m1)) * (1 + .3 * (m2 - .5))[:, None]
    d = np.minimum(Y, 38 - Y)
    be = liso(5.5, 3.5, d)
    cor = mist(cor, C["cortada"] * 1.1, .9 * be)
    s = gauss(d - 8.5, 1.3)
    cor = mist(cor, C["couro_vale"] * .5, .7 * s)
    cor = mist(cor, C["cortada"], .8 * gauss(d - 8.5, 1.1) * (np.sin(X / 12 * 2 * math.pi) > -.1))
    return cor, .55 + .15 * be, .5 * (m2 - .5) + .8 * be - .8 * s


def rolo_ponta():
    X, Y = _grelha("rolo_ponta", 76, 76)
    r, a = np.hypot(X - 38, Y - 38), np.arctan2(Y - 38, X - 38)
    e = (r - a / (2 * math.pi) * 6.2) / 6.2
    s = np.abs((e % 1) - .5) * 2
    cor = mist(C["pano_vale"] * .5, C["pano_claro"], liso(.0, .75, 1 - s))
    return cor, .95 + 0 * X, 1.8 * (1 - s)


def forro(reg, base, semente, grao=.35):
    X, Y = _grelha(reg, 130, 120)
    q = np.c_[X, Y, 0 * X]
    cor = base * (1 + grao * (r3(q, 6, semente, 2) - .5) + grao * (r3(q, 40, semente + 1, 3) - .5))[:, None]
    return cor, .95 + 0 * X, .6 * (r3(q, 5, semente + 2, 2) - .5)


# ==========================================================================
# Juntar
# ==========================================================================
PINTORES = {                                                   # região: (pessoa, peça, alcance da oclusão em mm)
    "pala": ("rui", "avental_pala", 130), "aba": ("rui", "avental_aba", 130), "bojo": ("rui", "ferro", 60), "haste": ("rui", "ferro", 60), "cabo": ("rui", "cabo", 50),
    "capuz": ("telo", "capuz", 110), "bico": ("telo", "bico", 110), "veu": ("aldara", "veu", 110), "chapeu": ("aldara", "chapeu", 110), "pao": ("aldara", "pao", 60),
}


def bloco(pecas, cenas, arma, ao=True):
    """Pinta o bloco das peças: dict com cor, rug, met, oc (H*SS, W*SS) e normal."""
    n = (H * SS, W * SS)
    cor, nrm = np.zeros((*n, 3), np.float32), np.zeros((*n, 3), np.float32)
    nrm[..., 2] = 1
    rug, met, oc = np.full(n, .9, np.float32), np.zeros(n, np.float32), np.ones(n, np.float32)
    mask = np.zeros(n, bool)

    def por_(r, c, q, dx, dy):
        co, ru, me, al = q
        cor[r, c], rug[r, c], met[r, c], mask[r, c] = np.clip(co, 0, 1), ru, me, True
        h, m = np.zeros(n, np.float32), np.zeros(n, bool)
        h[r, c], m[r, c] = al, True
        gx = np.where(np.roll(m, 1, 1) & np.roll(m, -1, 1), (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, 0)[r, c] / np.clip(dx, .05, None)
        gy = np.where(np.roll(m, 1, 0) & np.roll(m, -1, 0), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2, 0)[r, c] / np.clip(dy, .05, None)
        k = np.minimum(1, .9 / np.maximum(np.hypot(gx, gy), 1e-6))
        nrm[r, c] = np.stack([-gx * k, gy * k, np.ones_like(gx)], -1)
    for reg, (quem, peca, dist) in PINTORES.items():
        F = _pontos(pecas[quem][peca], (reg,))
        F["k"] = _curva(F)
        if reg in ("bojo", "haste", "cabo"):
            i = np.linalg.inv(arma)
            L = F["pos"] @ i[:3, :3].T + i[:3, 3] * 1000
        q = {"pala": pinta_pala, "aba": pinta_aba, "capuz": pinta_burel, "veu": pinta_veu, "chapeu": pinta_feltro, "pao": pinta_pao}.get(reg)
        q = q(F) if q else pinta_burel(F, True) if reg == "bico" else pinta_cabo(F, L) if reg == "cabo" else pinta_ferro(F, L)
        if ao:
            o = _oclusao(F, cenas[quem], dist)[0]
            if reg in ("capuz", "bico"):                       # a raiz do bico é o mesmo pano: sem sombra a marcar a junta
                x, y, z = np.abs(F["pos"]).T
                o = np.maximum(o, .95 * liso(95, 70, x) * liso(25, 45, y) * liso(1445, 1475, z)) if reg == "capuz" else np.maximum(o, .95 * liso(.30, .18, F["ab"][:, 0]))
            oc[F["r"], F["c"]] = o
            q = (q[0] * (1 - .42 * (1 - o) ** 1.1)[:, None], *q[1:])
        por_(F["r"], F["c"], q, F["dx"], F["dy"])
        print("   ", reg, "cor média", (T.srgb(q[0].mean(0)) * 255).round().astype(int).tolist(), "mm/px", round(float(np.median(F["dx"]) * SS), 1), round(float(np.median(F["dy"]) * SS), 1))

    def plano(reg, q, mmx, mmy):
        x, y, w, h = PC.REG[reg]
        r, c = np.mgrid[(H - y - h) * SS:(H - y) * SS, x * SS:(x + w) * SS]
        por_(r.ravel(), c.ravel(), (q[0], q[1], 0, q[2]), np.full(r.size, mmx / w / SS), np.full(r.size, mmy / h / SS))
    plano("tabua", tabuas(), 780, 135)
    plano("topo", topo(), 40, 40)
    plano("rolo", rolo(), 230, 236)
    plano("rolo_ponta", rolo_ponta(), 76, 76)
    plano("tira", tira(), 160, 38)
    plano("beira", beira(), 105, 54)
    for reg, base, s in (("forro_couro", C["couro_vale"], 101), ("forro_burel", C["burel_vale"], 104), ("forro_veu", C["prega"] * .8, 107), ("forro_feltro", C["feltro_vale"], 110)):
        plano(reg, forro(reg, base, s), 130, 120)
    k = 5 * SS
    cor, rug, met, oc, nrm = (T.dilatar(x, mask, k) for x in (cor, rug, met, oc, nrm))
    # o que sobra longe das peças (os cantos em volta do disco do chapéu) leva a cor mais próxima: preto ali escurecia as beiras no mipmap
    perto = distance_transform_edt(~mask, return_distances=True, return_indices=True)
    falta, (li, co) = perto[0] > k, perto[1]
    for x in (cor, rug, met, oc, nrm):
        x[falta] = x[li[falta], co[falta]]
    return dict(cor=cor, rug=rug, met=met, oc=oc, nrm=nrm)


def _reduz(a, e):
    h, w = a.shape[0] // e, a.shape[1] // e
    return a.reshape(h, e, w, e, *a.shape[2:]).mean((1, 3))


def _na_imagem(velha, novas):
    """Troca só os blocos de 8 x 8 px pedidos: [(x, y, pedaço)]. JPEG sem recomprimir o resto; PNG direto."""
    im = Image.open(io.BytesIO(velha))
    a = np.asarray(im.convert("RGB")).copy()
    for x, y, q in novas:
        a[y:y + q.shape[0], x:x + q.shape[1]] = q
    g = io.BytesIO()
    if im.format == "PNG":
        Image.fromarray(a).save(g, "PNG", optimize=True)
        return g.getvalue()
    Image.fromarray(a).save(g, "JPEG", qtables=im.quantization, subsampling=0, optimize=True)
    Q, N = AV.abrir(velha), AV.abrir(g.getvalue())
    for x, y, q in novas:
        s = (slice(y // 8, (y + q.shape[0]) // 8), slice(x // 8, (x + q.shape[1]) // 8))
        Q[s] = N[s]
    return AV.fechar(velha, Q)


def imagens(b, B):
    """{papel: bytes} do atlas de uma versão. `B` = saída de `bloco`."""
    lado = VR.LADO[b.versao]
    k = 1024 // lado
    e = SS * k
    r = {n: _reduz(x, e) for n, x in B.items()}
    r["nrm"] /= np.linalg.norm(r["nrm"], axis=-1, keepdims=True)
    u8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)  # noqa: E731
    peca = {"cor": u8(T.srgb(r["cor"])), "normal": u8(r["nrm"] * .5 + .5), "orm": u8(np.stack([r["oc"], r["rug"], r["met"]], -1)), "emissao": np.zeros((H // k, W // k, 3), np.uint8)}
    out = {}
    for papel, (_, velha) in VR.imagens(b.j, b.b).items():
        q = peca[papel]
        margem = BLOCO[3] // k - q.shape[0]
        q = np.concatenate([np.repeat(q[:1], margem, 0), q])
        cr = np.asarray(Image.open(AQUI / "cranio_sem_risco" / f"{b.versao}_{papel}.png").convert("RGB"))
        out[papel] = _na_imagem(velha, [(CRANIO[0] // k, CRANIO[1] // k, cr), (BLOCO[0] // k, BLOCO[1] // k, q)])
    return out
