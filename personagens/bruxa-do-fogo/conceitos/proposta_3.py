"""Bruxa do Fogo, proposta 3: A Cauda de Brasa. Conceito iluminado, não é o modelo do jogo.

    LACAIO_CACHE=<pasta> python3 proposta_3.py --trab <pasta> [--so contorno jogo apagada grande vizinhos prancha] [--escala .5] [--amostras 24]
"""
import math
import sys

import numpy as np

import corpo_b as B
import base as Ba
import comum as K
import fogo as Fo
import roupa as R
from base import A3, Pele, chapa, espessa, junta, liso, peca, rebite, revolto, rret, ruido, simula, smax, unit

N, AZ, AFASTA, VIRA, CENTRO, ALTURA, FOV = 3, 20, -1.35, -165, -.40, .97, 14.2


# --------------------------------------------------------------------------
# O casaco
# --------------------------------------------------------------------------
@peca
def gola_alta():
    """Em pé, 130, aberta à frente, mais alta atrás, com as pontas a fugir para fora."""
    c = revolto([(1388, 0, -30, 92, 78, 74), (1420, 0, -33, 84, 72, 66), (1460, 0, -36, 86, 76, 70), (1510, 0, -38, 106, 94, 84), (1580, 0, -36, 142, 132, 108)], passo=2.2)
    topo = lambda q: 1506 + 34 * liso(60, 170, np.abs(q.b)) + 40 * np.exp(-((np.abs(q.b) - 118) / 34.) ** 2) + 5 * ruido(q.P, 26, 153)  # noqa: E731

    def corte(q):
        abre = np.interp(q.z, [1390, 1430, 1560], [30, 58, 104])
        return smax(smax(abre - np.abs(q.b), q.z - topo(q), 18), 1398 - q.z, 6)
    f, w = chapa(c, corte, sobe=0, esp=7, rolo=6.5, chanfro=9, cai=2.5, extra=lambda q: 2.4 * np.exp(-((q.z - topo(q) + 17) / 5) ** 2) + 2 * ruido(q.P, 60, 151), sem=52)
    return f, w, (-175, -200, 1385), (175, 100, 1640), 1.9


@peca
def cabeca_manga():
    """A cabeça da manga em prega levantada."""
    c = revolto([(128, 1346, -37, 92, 78, 78), (160, 1350, -37, 98, 80, 80), (196, 1348, -37, 88, 76, 76), (250, 1346, -37, 70, 66, 66)], eixo="x", passo=2.2)
    cima = lambda q: np.cos(q.b / 82.)  # noqa: E731

    def corte(q):
        return smax(np.maximum(134 - q.x, q.x - 226 - 10 * cima(q)), 18 - 60 * (cima(q) + .35), 8)
    f, w = chapa(c, corte, sobe=0, esp=7, rolo=6, chanfro=10, cai=3, extra=lambda q: 7 * np.clip(np.sin(q.b / 9.5), 0, 1) ** .6 * liso(-.2, .5, cima(q)), sem=55)
    return f, w, (110, -170, 1230), (260, 95, 1490), 2.0


@peca
def canhao(k):
    """Canhão largo de lã carvão, dobrado no cotovelo."""
    c = revolto([(300, 1346, -37, 60, 60, 60), (360, 1346, -37, 62, 62, 62), (425, 1346, -37, 70, 72, 72)], eixo="x", passo=2.0)
    f, w = chapa(c, lambda q: np.abs(q.x - 360 - 5 * np.sin(q.b / 60. + k)) - 52, sobe=0, esp=9, rolo=6, chanfro=9, cai=3,
                 extra=lambda q: 4 * R.vinca(q.P, (30, 70, 70), 158 + k) + 3 * np.exp(-((q.x - 400) / 5.) ** 2), sem=57 + k)
    return f, w, (290, -150, 1235), (435, 80, 1460), 2.0


@peca
def chapa_cinto():
    c = Pele(70)
    f, w = chapa(c, lambda q: smax(rret(q.x + 6, q.z - 1056, -56, 56, -50, 50, 18), q.y + 40, 4), sobe=36, esp=8, rolo=7, chanfro=16, cai=4, extra=lambda q: 7 * np.exp(-((q.x + 6) / 40) ** 2 - ((q.z - 1056) / 36) ** 2), martelo=1.2, sem=59)
    return f, w, (-90, -260, 985), (90, -40, 1130), 1.8


# cor, meio e meia largura na cintura (graus: 0 atrás, 90 esquerda dela), ponta (m), escala do lume
TIRAS = [("ferrugem", -86, 34, (-.400, .270, .400), 1.15), ("carvao_la", -27, 25, (-.170, .560, .270), 1.30),
         ("ocre", 27, 25, (.170, .660, .210), 1.45), ("ferrugem", 88, 36, (.470, .400, .150), 1.70)]


def tira(ps, k):
    """Uma cauda: cosida à cintura, presa pela ponteira no ar da volta, com uma prega larga ao meio."""
    cor, qm, ql, ponta, _ = TIRAS[k]
    m, n = 58, 26
    an, _ = Pele(70).anel(985, 360, 15)
    qq = np.radians(qm + np.linspace(-ql, ql, n))
    ce0 = an.mean(0)
    cin = np.stack([np.interp(np.degrees(qq) % 360, np.arange(360), an[:, j], period=360) for j in range(3)], -1)
    topo = ps.veste(cin / 1000, W=ps.pesos(cin / 1000, 24, .05))
    ce = ps.veste(ce0[None] / 1000, W=ps.pesos(ce0[None] / 1000, 24, .05))[0]
    T = A3(*ponta)
    fora = unit((T - ce) * [1, 1, 0])
    foge = unit(fora + A3(0, 0, -.42))
    larg = unit(np.cross((0, 0, 1), fora))
    larg = larg if larg @ (topo[-1] - topo[0]) > 0 else -larg
    larg = unit(larg + A3(0, 0, .22 * (-1) ** k))
    u, s = np.linspace(-1, 1, n), np.linspace(0, 1, m)
    fim = T + larg * (u * .100)[:, None]
    f0 = unit((topo - ce) * [1, 1, 0])
    P = np.empty((m, n, 3))
    nor = unit(np.cross(larg, foge))
    for i, t in enumerate(s):
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        P[i] = a * topo + b * (topo + f0 * .11 + A3(0, 0, -.30)) + c * (fim - foge * .34) + d * fim
        am = math.sin(math.pi * min(t * 1.15, 1.0)) ** .8
        P[i] += nor * ((.060 * np.cos(u * math.pi * 1.5 + .6 * k) + .016 * np.cos(u * 11 + k)) * am)[:, None] + larg * (.05 * am * u)[:, None]
    pr = np.zeros((m, n))
    pr[:2], pr[-3:] = 1, 1
    al = P.copy()
    al[-3:] -= foge * .035 - A3(0, 0, .012)                               # folga de pano: cai em barriga
    G = simula(P, False, pr, al, R.colisor(ps, ["Hips", "Spine", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg"], .010, 18), anda=14, quadros=30, massa=.45, dobra=14, tensao=26, atrito=3, folga=.005, ar=2.5)
    ax = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G.mean(1), axis=0), axis=1))]
    L = ax[-1]
    lw = np.linspace(.13, .23, m)[:, None]
    Pn = np.stack([np.repeat(u[None] * 110, m, 0) + 400 * k, np.zeros((m, n)), np.repeat(ax[:, None] * 1000, n, 1)], -1).reshape(-1, 3).astype(np.float32)
    lado = (1 - np.abs(u))[None] * lw - .004
    vivo = np.minimum(lado - np.clip(R._roido(Pn, 20 + k).reshape(m, n), -.004, .06) * liso(.25, .6, s)[:, None], .5)
    queima = liso(L - .33, L - .06, ax[:, None] + .07 * ruido(Pn, (50, 50, 110), 60 + k).reshape(m, n) + .10 * np.abs(u)[None] ** 3)
    _, lu = R.queimado(Pn, vivo, .1, (m, n))
    lu = np.maximum(lu * liso(.30, .6, s)[:, None], np.exp(-((ax[:, None] - L + .055) / .022) ** 2) * liso(-.4, .8, ruido(Pn, 22, 64 + k)).reshape(m, n))
    tela = np.stack([u[None] * lw, np.repeat(ax[:, None], n, 1) + k], -1)
    pano = espessa(G, False, tela, vivo, .0055, 4, .6, carvao=queima, lume=lu)
    fi = G[-3:].mean(0)
    return pano, fi, unit(G[-1].mean(0) - G[-6].mean(0))


def ponteira(fi, foge):
    """Bainha de cobre na barra da tira: onde o lume pega."""
    p = fi * 1000
    lar = unit(np.gradient(p, axis=0))
    n = unit(np.cross(lar, foge))
    d = unit(p[-1] - p[0])
    pts = np.vstack([p[0] - d * 10, p[::5], p[-1] + d * 10])
    nn = np.vstack([n[:1], n[::5], n[-1:]])
    k = [R.fita(pts, nn, 72, 17)]
    for s in (-1, 1):
        k += [rebite(p[j] + n[j] * s * 9 - foge * 16, n[j] * s, 8, 6) for j in (3, 9, 16, 22)]
    return junta(k)


# --------------------------------------------------------------------------
# Figura
# --------------------------------------------------------------------------
def figura(Z, solto=True, olhar=(0, -9, 1.3)):
    ps = B.pose_3()
    f = Ba.Figura(ps)
    R.comum(f, solto, "ferrugem", "ferrugem_t")
    f.grupos.pop("linho_t")                                               # pescoço à vista, dentro da gola
    f.grupos.pop("ferrugem_t", None)                                      # em vez da manga enrolada, o canhão
    g = R.corpete(3)
    f.justa(g, "ferrugem", tom=.4, carvao=np.maximum(R.chamusca(g, .9, 8), liso(1200, 1040, g.V[:, 2]) * .7), **R.tecido(g))
    for k, l in enumerate(("Left", "Right")):
        for p, mat in ((cabeca_manga(), "ferrugem_t"), (canhao(k), "carvao")):
            f.presa(p if k == 0 else R.espelha(p), mat, l + "Arm", tom=.4, carvao=R.chamusca(p, .8, k))
    f.justa(gola_alta(), "couro_queimado", tom=.4)
    f.justa(R.fechos([(84, -150, 1384, 40), (44, -170, 1286, 40), (-14, -170, 1206, 40), (-66, -160, 1130, 40)], 24, 34, 84), "cobre", tom=.2)
    f.justa(R.faixa(1056, 50, 24, 2), "correia", tom=.6)
    f.justa(chapa_cinto(), "cobre", tom=.1)
    f.pontas = []
    if solto:                                                             # saia curta de lã carvão, roída, por baixo das caudas
        V, F, at = R.roda(ps, None, 990, lambda q: np.maximum(430 + 30 * np.sin(q * 3) - 412 * liso(-.62, .05, np.cos(q)), 14), abre=(.13, .10), preg=(8, .004, .034), fendas=((math.pi * .93, .16, .045),), folga=5, sob=0, queima=.30, sem=2, cai=False)[0]
        f.panos.append(("saia", V, F, "carvao_la", at, 0))
        for k in range(4):
            (V, F, at), fi, foge = tira(ps, k)
            f.panos.append((f"tira{k}", V, F, TIRAS[k][0], at, 0))
            p = ponteira(fi, foge)
            f.solta(p, "cobre", tom=.3, fuligem=np.full(len(p.V), .35))
            f.pontas.append((fi, foge))
    K.corpo_vivo(f, Z, olhar)
    K.cabeleira(f, Z, 0)
    f.palma = ps.p["RightHand"] + ps.R["RightHand"] @ A3(-.095, 0, -.045)
    return f


def lume(f, Z, cel=.003):
    """O lume pega na face de fora das ponteiras e foge dela, como a cauda de um cometa."""
    for k, (fi, foge) in enumerate(f.pontas):
        fora = unit(foge * [1, 1, 0])
        x = unit(fi[-1] - fi[0])
        z = unit(fora * .75 + A3(0, 0, .80))
        x = unit(x - z * (x @ z))
        E = np.stack([x, np.cross(z, x), z], 1)
        Fo.acende(Z, fi.mean(0) + fora * .025 + z * .030, E, Fo.TOCHA, (14, 21, 5, 11)[k], TIRAS[k][4], 7. + 2 * k, K.LUME, cel, (.15 * (-1) ** k, 0), 14)
    if f.pontas:
        E = np.eye(3)
        Fo.acende(Z, f.palma + A3(0, 0, .03), E, [[(x * .6, y * .6, z, r * .62) for x, y, z, r in c] for c in Fo.TOCHA], 12, 1.75, 11., K.LUME, cel, (-.3, 0), 16, 1.2)


if __name__ == "__main__":
    K.main(sys.modules["__main__"])
