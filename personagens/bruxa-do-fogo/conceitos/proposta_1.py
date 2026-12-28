"""Bruxa do Fogo, proposta 1: O Fole às Costas. Conceito iluminado, não é o modelo do jogo.

    LACAIO_CACHE=<pasta> python3 proposta_1.py --trab <pasta> [--so contorno jogo apagada grande vizinhos prancha] [--escala .5] [--amostras 24]
"""
import math
import sys

import numpy as np

import corpo_b as B
import base as Ba
import comum as K
import fogo as Fo
import fole as L
import roupa as R
from base import A3, Pele, liso, unit

N, AZ, AFASTA, VIRA, CENTRO, ALTURA, FOV = 1, -33, -1.05, -184, -.26, 1.09, 14.6

# línguas no referencial da boca: x = para onde sopra (deitado), y = para a esquerda dela, z = alto; metros, última coluna = raio
JATO = [
    [(-.03, 0, 0, .036), (.04, .004, .000, .046), (.095, .010, .028, .056), (.135, .016, .090, .054), (.150, .008, .165, .040), (.140, .0, .240, .024), (.150, .002, .310, .005)],
    [(-.02, -.010, 0, .032), (.07, -.020, -.006, .040), (.130, -.032, .018, .044), (.176, -.042, .070, .042), (.196, -.036, .150, .030), (.186, -.030, .235, .006)],
    [(-.02, .010, .010, .028), (.040, .020, .030, .040), (.062, .034, .095, .043), (.056, .026, .165, .032), (.072, .014, .230, .018), (.066, .016, .285, .005)],
    [(.03, -.010, .010, .028), (.085, -.030, .050, .038), (.108, -.046, .115, .035), (.094, -.040, .180, .022), (.106, -.044, .245, .005)],
]


def ponto_eixos(f):
    """Boca do cano no mundo (m) e os eixos do jato."""
    p = f.leva("Spine2", L.CANO[-1]) / 1000
    d = f.pose.R["Spine2"] @ L.BOCA_D
    d[2] = 0
    x = unit(d)
    return p, np.stack([x, np.cross((0, 0, 1), x), (0, 0, 1)], 1)


def fole_e_cano(f):
    f.presa(L.tabua(0), "tabua", "Spine2", tom=.2)
    f.presa(L.tabua(1), "tabua", "Spine2", tom=.5)
    f.presa(L.aro(0), "cobre", "Spine2", tom=.4, colide=False)
    f.presa(L.aro(1), "cobre", "Spine2", tom=.2, colide=False)
    f.presa(L.cravos(), "cobre", "Spine2", tom=.1, colide=False)
    p, br = L.pregas()
    f.presa(p, "prega", "Spine2", brasa=br)
    c = L.cano()
    f.presa(c, "cobre", "Spine2", tom=.3, colide=False, fuligem=L.fuligem_cano(c.V))
    f.presa(L.abracadeiras(), "cobre", "Spine2", tom=.1, colide=False)
    f.presa(L.berco(), "cobre", "Spine2", tom=.6, colide=False)


def correias(f):
    """Duas correias a direito, do fole ao cinto: a esquerda some-se por baixo do traçado."""
    ps, pe = f.pose, Pele(70)
    for k, alto in ((-1, 23), (1, 21)):
        d, dn = pe.assenta([(118 * k, 62, 1330), (122 * k, 40, 1390), (122 * k, -30, 1430), (122 * k, -88, 1392), (122 * k, -120, 1320), (116 * k, -140, 1230), (104 * k, -140, 1150), (98 * k, -140, 1100)], alto)
        Q, N = ps.veste(d / 1000, dn)
        f.solta(R.fita(np.vstack([f.leva("Spine2", (120 * k, 116, 1300)), Q * 1000]), np.vstack([N[:1], N]), 44, 7.5), "correia", tom=.3)


def gancho(f, p, n):
    """Gancho de cobre de 80 que apanha a lã na anca."""
    z, s = A3(0, 0, 1), np.cross((0, 0, 1), n)
    pt = [p - n * 6 + z * 62, p + n * 10 + z * 50, p + n * 40 + z * 26, p + n * 46 - z * 10, p + n * 26 - z * 34, p + n * 4 - z * 26]
    f.solta(Ba.tubo(pt, [7, 7, 7, 6.5, 5.5, 3], 14, 2.0, chato=1.5, ref=s), "cobre", tom=.2)


def figura(Z, solto=True, olhar=(0, -9, 1.3)):
    ps = B.pose_1()
    f = Ba.Figura(ps)
    R.comum(f, solto)
    g = R.gibao()
    f.justa(g, "couro", tom=.3, carvao=liso(1010, 880, g.V[:, 2]))
    g = R.gola()
    f.justa(g, "couro_queimado", tom=.3, carvao=liso(1470, 1550, g.V[:, 2]))
    for k in (0, 1):
        f.justa(R.lapela(k), "couro_queimado", tom=(.5, .1)[k])
    f.justa(R.fechos([(-30, -170, 1300, 38), (-76, -170, 1216, 38)], 42), "cobre", tom=.2)
    f.justa(R.cinto(), "correia", tom=.7)
    f.justa(R.fivela_grande(), "cobre", tom=.1)
    if solto:
        col = R.colisor(ps, ["Hips", "Spine", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg"], .007, 18)
        gp, gn = Pele(70).assenta((-176, -62, 902), 34)
        gp, gn = ps.veste(gp / 1000, gn, ps.pesos(np.array([[-.176, -.055, .905]])))
        gn = unit(gn[0] * [1, 1, 0])
        (V, F, at), _ = R.saia(ps, col, (gp[0], gn))
        f.panos.append(("saia", V, F, "ferrugem", at, 0))
        gancho(f, gp[0] * 1000, gn)
    fole_e_cano(f)
    for k, o in enumerate(("Spine2", "LeftOmbro", "LeftOmbro")):
        f.presa(R.ombreira(k), "couro_ombro", o, tom=(.1, .5, .3)[k])
    f.presa(R.rebites_ombreira(), "cobre", "LeftOmbro", tom=.1)
    correias(f)
    K.corpo_vivo(f, Z, olhar)
    K.cabeleira(f, Z, -1)
    return f


def lume(f, Z, cel=.003):
    p, E = ponto_eixos(f)
    Fo.acende(Z, p, E, JATO, 5, 2.05, 24., K.LUME, cel, faul=60)
    Z.luz("POINT", p - E @ A3(.04, 0, 0), None, 1.6, .02, Z.lin(K.LUME), "luz_fogo")
    for x in L.linhas_brasa(4, 14):
        Z.luz("POINT", f.leva("Spine2", x) / 1000, None, .045, .010, Z.lin(K.LUME2), "luz_fogo")
    br = np.array([f.leva("Spine2", x) / 1000 for x in L.linhas_brasa(4, 60)])
    V, F, at = Fo.faulhas(br, 26, 5, .42, (0, .12, 0), .03, (.1, .8))
    Z.malha("fig_faulha", V, F, "faulha", at)


if __name__ == "__main__":
    K.main(sys.modules["__main__"])
