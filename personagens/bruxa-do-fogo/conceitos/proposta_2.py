"""Bruxa do Fogo, proposta 2: A Canga dos Lumes. Conceito iluminado, não é o modelo do jogo.

    LACAIO_CACHE=<pasta> python3 proposta_2.py --trab <pasta> [--so contorno jogo apagada grande vizinhos prancha] [--escala .5] [--amostras 24]
"""
import math
import sys

import numpy as np

import corpo_b as B
import base as Ba
import comum as K
import fogo as Fo
import roupa as R
from base import A3, C, Pele, Placa, curva, grelha, junta, liso, rebite, tubo, unit

N, AZ, AFASTA, VIRA, CENTRO, ALTURA, FOV = 2, -14, -1.25, -178, -.40, 1.00, 14.4


# --------------------------------------------------------------------------
# A canga e os braseiros
# --------------------------------------------------------------------------
def _arco(t):
    t = np.asarray(t, float)
    return np.stack([325 * t, 118 + 235 * t ** 2, 1448 - 62 * t + 22 * (1 - t ** 2)], -1)


def canga():
    """Meia-lua de madeira queimada, grossa ao meio, com as pontas forradas de cobre."""
    t = np.linspace(-1, 1, 41)
    r = 27 + 20 * (1 - t ** 2) + 1.4 * np.sin(t * 17) + .9 * np.sin(t * 39 + 1)
    pau = tubo(_arco(t), r, 40, 4.0, chato=.80, ref=np.array([0, 0, 1.0]), quina=.25)
    cob = []
    for k in (-1, 1):
        a = _arco(np.linspace(.80, 1.03, 9) * k)
        cob.append(tubo(a, [34, 33.5, 33, 32.5, 32, 32, 32, 31, 21], 40, 3.0, chato=.82, ref=np.array([0, 0, 1.0]), quina=.3))
        cob += [tubo(_arco(np.array([x - .012, x, x + .012]) * k), [35, 38.5, 35], 40, 2.0, chato=.82, ref=np.array([0, 0, 1.0]), quina=.8) for x in (.80, .985)]
    return pau, junta(cob)


def almofada():
    t = np.linspace(-1, 1, 25)
    p = np.stack([185 * t, 72 - 40 * t ** 2, 1424 + 14 * (1 - t ** 2) - 26 * t ** 4], -1)
    r = 38 * (1 - .55 * np.abs(t) ** 7) + 2.0 * np.cos(t * 26)
    return tubo(p, r, 40, 4.0, chato=.85, ref=np.array([0, 0, 1.0]), quina=.35)


def torneado(perfil, c, eixo, n=96, amolga=0.0, sem=0):
    """Superfície de revolução: perfil (raio, altura) em mm, à volta de `eixo` no ponto c."""
    z = unit(np.asarray(eixo, float))
    x = unit(np.cross(z, (0, 1, 0)))
    y = np.cross(z, x)
    pf = curva(np.asarray(perfil, float), 4.0)
    q = np.arange(n) * 2 * math.pi / n
    r = pf[:, 0][:, None] * (1 + amolga * (np.sin(q * 3 + sem) + .6 * np.sin(q * 5 + 2 * sem + pf[:, 1][:, None] / 30.)))
    V = np.asarray(c, float) + (r * np.cos(q))[..., None] * x + (r * np.sin(q))[..., None] * y + pf[:, 1][:, None, None] * z
    m = len(pf)
    G = grelha(m, n, True)
    F = np.concatenate([G[:, [0, 1, 2]], G[:, [0, 2, 3]]])
    V = V.reshape(-1, 3)
    N_ = C.normais(V, F)
    return Placa(V.astype(np.float32), N_.astype(np.float32), F, np.repeat(np.exp(-(pf[:, 1] / 7) ** 2), n).astype(np.float32), np.zeros(len(V), np.float32))


def braseiro(topo, cai, boca, raio, fundo, haste, sem):
    """Corrente a cair de `topo` na direção `cai`; taça com a boca a `boca` mm de corrente. Devolve cobre, ferro, brasas, sítio e eixo."""
    z = -unit(np.asarray(cai, float))
    c = topo - z * boca
    lat = unit(np.cross(z, (0, 1, 0)))
    fr = np.cross(z, lat)
    pf = [(1, -fundo), (raio * .45, -fundo * .95), (raio * .80, -fundo * .66), (raio * .97, -fundo * .25), (raio, -4), (raio + 9, 2), (raio + 8, 8), (raio - 4, 6),
          (raio - 8, -fundo * .25), (raio * .70, -fundo * .60), (raio * .38, -fundo * .82), (1, -fundo * .85)]
    taca = [torneado(pf, c, z, amolga=.008, sem=sem), torneado([(raio * .99, -fundo * .40), (raio * 1.05, -fundo * .37), (raio * 1.06, -fundo * .30), (raio * 1.02, -fundo * .27)], c, z)]
    no = c + z * haste
    ferro = []
    for k in range(3):
        a = 2 * math.pi * k / 3 + .5
        d = lat * math.cos(a) + fr * math.sin(a)
        ferro.append(tubo([c + d * raio * 1.0 - z * fundo * .30, c + d * (raio + 8) + z * 4, c + d * raio * .62 + z * haste * .62, no], [9, 8, 7, 6], 14, 5.0, quina=.4))
        taca.append(rebite(c + d * (raio * 1.05) - z * fundo * .33, d, 13, 8))
    ferro.append(tubo([no + (lat * math.cos(a) + z * math.sin(a)) * 19 for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 5.5, 12, 3.0, fechado=True))
    L = np.linalg.norm(topo - no) - 14
    n = max(2, int(round(L / 34)))
    for k in range(n):
        p = no + z * (22 + (L - 20) * (k + .4) / n)
        u = lat if k % 2 else fr
        q = np.linspace(0, 2 * math.pi, 14, endpoint=False)
        ferro.append(tubo([p + z * 22 * math.sin(a) + u * 13 * math.cos(a) for a in q], 5.0, 10, 2.5, fechado=True, quina=.45))
    rg = np.random.default_rng(sem)
    br = []
    for k in range(34):
        a, r = rg.uniform(0, 2 * math.pi), raio * .84 * math.sqrt(rg.random())
        s = rg.uniform(.13, .24) * raio
        o = c + (lat * math.cos(a) + fr * math.sin(a)) * r + z * (-fundo * .30 + 14 * (1 - r / raio) + rg.uniform(-8, 10))
        br.append(rebite(o, unit(z + rg.normal(0, .5, 3)), s, s * .8, 9))
    return junta(taca), junta(ferro), junta(br), c, z


def correias(f):
    """Duas correias verticais, da almofada à faixa."""
    ps, pe = f.pose, Pele(70)
    for k in (-1, 1):
        d, dn = pe.assenta([(120 * k, 40, 1400), (122 * k, -30, 1430), (122 * k, -88, 1392), (122 * k, -120, 1320), (116 * k, -140, 1230), (108 * k, -140, 1150), (104 * k, -140, 1110)], 27)
        Q, N_ = ps.veste(d / 1000, dn)
        f.solta(R.fita(np.vstack([f.leva("Spine2", (120 * k, 84, 1400)), Q * 1000]), np.vstack([N_[:1], N_]), 46, 8), "correia", tom=.3)


# --------------------------------------------------------------------------
# Figura
# --------------------------------------------------------------------------
def figura(Z, solto=True, olhar=(0, -9, 1.3)):
    ps = B.pose_2()
    f = Ba.Figura(ps)
    R.comum(f, solto, "ocre", "ocre_t")
    g = R.corpete(2)
    f.justa(g, "ocre", tom=.4, carvao=np.maximum(R.chamusca(g, .9, 4), liso(1180, 1060, g.V[:, 2]) * .7), **R.tecido(g))
    f.justa(R.lapela(1), "carvao", tom=.3)
    f.justa(R.fechos([(-24, -170, 1300, 38), (-72, -170, 1212, 38)], 40), "cobre", tom=.2)
    f.justa(R.faixa(1068, 68, 28), "couro_queimado", tom=.4)
    f.justa(R.faixa(1074, 17, 37, 1), "correia", tom=.2)
    if solto:
        col = R.colisor(ps, ["Hips", "Spine", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg"], .007, 18)
        comp = lambda q: 370 + 34 * np.sin(q) + 26 * np.sin(q * 2 + .6)  # noqa: E731
        V, F, at = R.roda(ps, col, 1012, comp, abre=(.40, .45), preg=(6, .004, .056), fendas=((math.pi, .05, .055), (0.0, .05, .055)), sob=0, queima=.17, dobra=38, sem=1,
                          vento=((.75, .35, .65), 260.0))[0]
        f.panos.append(("aba", V, F, "ocre", at, 0))
    pau, cob = canga()
    f.presa(pau, "tabua", "Spine2", tom=.5)
    f.presa(cob, "cobre", "Spine2", tom=.2)
    f.presa(almofada(), "couro_ombro", "Spine2", tom=.2)
    correias(f)
    f.lumes = []
    for k, cai, boca, raio, fundo, haste, sem in ((1, (.30, .10, -1), 485, 122, 150, 165, 3), (-1, (-.42, .10, -1), 235, 100, 128, 130, 5)):
        T = f.leva("Spine2", _arco(np.array([.90 * k]))[0]) - A3(0, 0, 30)
        ta, fe, br, c, z = braseiro(T, cai, boca, raio, fundo, haste, sem)
        h = (ta.V - c) @ z
        f.solta(ta, "cobre", tom=.4, fuligem=np.clip(liso(-fundo * .5, 0, h) * .75, 0, 1))
        f.solta(fe, "cobre", tom=.8, fuligem=np.full(len(fe.V), .55))
        f.solta(br, "prega", tom=.5, brasa=np.random.default_rng(1).uniform(.45, 1.0, len(br.V)))
        f.lumes.append((c / 1000, z, raio / 1000))
    K.corpo_vivo(f, Z, olhar)
    K.cabeleira(f, Z, 1)
    return f


def lume(f, Z, cel=.003):
    for (c, z, r), sem, esc, w, inc, n in ((f.lumes[0], 13, 2.30, 24., (.35, .10), 40), (f.lumes[1], 12, 1.65, 13., (-.95, -.10), 26)):
        x = unit(np.cross((0, 1, 0), z))
        E = np.stack([x, np.cross(z, x), z], 1)
        Fo.acende(Z, c + z * .01, E, Fo.TOCHA, sem, esc, w, K.LUME, cel, inc, n, 1.22)
        Z.luz("POINT", c + z * .05, None, 2.0, .05, Z.lin(K.LUME2), "luz_fogo")


if __name__ == "__main__":
    K.main(sys.modules["__main__"])
