"""O fole de forja às costas: duas tábuas em gota, pregas de couro com brasa no fundo, aro de cobre e o cano por cima do ombro.

Descanso (mm), preso a `Spine2`. u = lado (+X), w = altura (z), d = fundo (+Y, para trás).
"""
import math

import numpy as np

from base import A3, C, Placa, cap, curva, forma, gauss, grelha, haste, junta, liso, peca, rebite, ruido, smax, smin, unit, v3
from campo import eixos
from scipy.spatial import cKDTree

Y0 = 106.0                                                             # face de dentro, a 60 das costas
ALTO_, BAIXO = 1456.0, 900.0
CANO = [(0, 150, 1418), (4, 158, 1470), (34, 160, 1534), (92, 132, 1588), (150, 66, 1614), (188, -12, 1612), (210, -74, 1606), (228, -130, 1600)]
BOCA_D = unit(A3(math.sin(math.radians(20)), -math.cos(math.radians(20)), -.10))


def gota(larg, z0, z1, bico=44., n=240):
    """Contorno em gota, bico para cima (n x 2), a começar no bico, no sentido do relógio visto de trás. Passo igual."""
    r = larg / 2
    cz = z0 + r * .98
    t = np.linspace(0, 1, 400)
    z = z1 + (z0 - z1) * t
    # meia largura: bico, ombro da gota, círculo em baixo
    hw = np.where(z < cz, np.sqrt(np.clip(r * r - ((cz - z) / .98) ** 2, 0, None)), bico + (r - bico) * (.5 - .5 * np.cos(math.pi * np.clip((z1 - z) / (z1 - cz), 0, 1))) ** .92)
    hw[0] = 0
    P = np.concatenate([np.stack([hw, z], 1), np.stack([-hw[::-1], z[::-1]], 1)[1:-1]])
    P = np.concatenate([[[0, z1], [bico * .8, z1]], P[1:-1], [[-bico * .8, z1]]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1))]
    q = np.linspace(0, s[-1], n, endpoint=False)
    Pf = np.r_[P, P[:1]]
    return np.stack([np.interp(q, s, Pf[:, k]) for k in (0, 1)], 1)


DENTRO = dict(larg=380., z0=BAIXO, z1=ALTO_)
FORA = dict(larg=268., z0=BAIXO + 58, z1=ALTO_ - 34, bico=40.)
ABRE = (34., 196.)                                                     # vão entre as tábuas no bico e em baixo


def fundo(z):
    """Fundo (y) da face de dentro da tábua de fora, à altura z: abre em baixo como quem inspira."""
    t = np.clip((ALTO_ - np.asarray(z, float)) / (ALTO_ - BAIXO), 0, 1.2)
    return Y0 + 20 + ABRE[0] + (ABRE[1] - ABRE[0]) * t


def _tabua(P, pol, y0, y1, r=5):
    g = forma(P[:, 0], P[:, 2], pol, 22)
    return g, smax(g, np.maximum(y0 - P[:, 1], P[:, 1] - y1), r)


def _incl(P):
    """Leva a tábua de fora (inclinada) para um plano direito: y passa a ser a altura sobre a face de dentro."""
    Q = P.copy()
    k = (ABRE[1] - ABRE[0]) / (ALTO_ - BAIXO)
    Q[:, 1] = (P[:, 1] - fundo(P[:, 2])) / math.sqrt(1 + k * k)
    return Q


@peca
def tabua(qual):
    pol = gota(**(DENTRO if qual == 0 else FORA), n=90)

    def f(P):
        Q = P if qual == 0 else _incl(P)
        y0, y1 = (Y0, Y0 + 20) if qual == 0 else (0, 20)
        g, d = _tabua(Q, pol, y0, y1)
        if qual == 1:                                                 # cabo de trás, como nos foles de forja
            cabo = haste(Q, [(0, 10, 990, 9, 40), (0, 10, 940, 10, 32), (0, 12, 890, 12, 25), (0, 14, 850, 14, 29), (0, 15, 836, 13, 26)], ref=(0, 1, 0), quina=3.2)
            d = smin(d, cabo, 12)
        # juntas entre as pranchas
        for x0 in (-62, 66):
            d = smax(d, 3.4 - np.hypot(Q[:, 0] - x0 - 3 * np.sin(Q[:, 2] / 60.), Q[:, 1] - y1) * 1.0, 2) if qual else d
        return (d + 1.1 * ruido(P, (26, 26, 150), 101 + qual) + .8 * ruido(P, 30, 103)).astype(np.float32)

    def quina(P):
        Q = P if qual == 0 else _incl(P)
        g = forma(Q[:, 0], Q[:, 2], pol, 22)
        return np.clip(gauss(g + 2, 7) + .8 * gauss(Q[:, 2] - 836, 14), 0, 1), np.zeros(len(P))
    return f, quina, (-215, 95, 810), (215, 400, 1475), 2.4


@peca
def aro(qual):
    """Cinta de cobre de 40 à volta de cada tábua, batida, dobrada sobre a quina."""
    pol = gota(**(DENTRO if qual == 0 else FORA), n=90)

    def h(P):
        Q = P if qual == 0 else _incl(P)
        y0, y1 = (Y0, Y0 + 20) if qual == 0 else (0, 20)
        g = forma(Q[:, 0], Q[:, 2], pol, 22)
        fora_ = smax(g, np.maximum(y0 - Q[:, 1], Q[:, 1] - y1), 6)
        return Q, g, fora_, y0, y1

    def f(P):
        Q, g, d, y0, y1 = h(P)
        ma = 1.5 * ruido(P, 34, 111 + qual) + .7 * ruido(P, 15, 113)
        ch = np.abs(d - 2.5 + ma * .6) - 3.0
        # na face, a cinta tem 40; no canto da tábua fica inteira
        ch = smax(ch, -g - 38 - 1.6 * np.sin(Q[:, 2] / 23.), 3)
        rolo_ = np.hypot(-g - 37 - 1.6 * np.sin(Q[:, 2] / 23.), np.minimum(np.abs(Q[:, 1] - y1 - 3), np.abs(Q[:, 1] - y0 + 3))) - 4.2
        d = smin(ch, rolo_, 3)
        if qual:                                                      # abre para o cabo
            d = smax(d, 34 - np.maximum(np.abs(Q[:, 0]), (Q[:, 2] - 1000)), 4)
        return d.astype(np.float32)

    def quina(P):
        Q, g, d, y0, y1 = h(P)
        w = np.maximum(.9 * gauss(g + 37, 5), .8 * gauss(np.maximum(g, 0) - 4, 3) * gauss(np.minimum(np.abs(Q[:, 1] - y0), np.abs(Q[:, 1] - y1)), 6))
        return np.clip(w + .25 * liso(.7, 1.6, ruido(P, 34, 111 + qual)), 0, 1), np.zeros(len(P))
    return f, quina, (-215, 88, 880), (215, 400, 1480), 2.0


def cravos():
    out = []
    for qual in (0, 1):
        k = gota(**(DENTRO if qual == 0 else FORA), n=26 if qual == 0 else 20)
        c = k.mean(0)
        for u, z in k:
            d = unit(np.array([c[0] - u, c[1] - z]))
            u, z = u + d[0] * 21, z + d[1] * 21
            if qual == 1 and abs(u) < 46 and z < 1020:
                continue
            kk = (ABRE[1] - ABRE[0]) / (ALTO_ - BAIXO)
            if qual:
                n = unit(A3(0, 1, kk))
                out.append(rebite(A3(u, fundo(z), z) + n * 26, n, 7.5, 5))
            elif abs(u) > 100:
                out.append(rebite(A3(u, Y0 + 26, z), (0, 1, 0), 7.5, 5))
    return junta(out)


def pregas(n_pregas=4, sem=0):
    """O couro entre as tábuas, em harmónio. Devolve Placa e a máscara `brasa` (fundo da prega)."""
    N, por = 720, 22
    M = n_pregas * por + 1
    a = gota(**{**DENTRO, "larg": 380. - 26, "z0": BAIXO + 13, "z1": ALTO_ - 13}, n=N)
    b = gota(**{**FORA, "larg": 268. - 26, "z0": BAIXO + 71, "z1": ALTO_ - 47}, n=N)
    s = np.linspace(0, 1, M)
    c = a[None] * (1 - s)[:, None, None] + b[None] * s[:, None, None]
    y = (Y0 + 18) * (1 - s)[:, None] + (fundo(c[..., 1]) + 2) * s[:, None]
    t = np.roll(c, -3, 1) - np.roll(c, 3, 1)
    nn = unit(np.stack([-t[..., 1], t[..., 0]], -1))
    if (nn * (c - c.mean(1, keepdims=True))).sum(-1).mean() < 0:
        nn = -nn
    vao = (fundo(c[..., 1]) - Y0 - 20) / n_pregas                      # passo de cada prega
    fase = np.abs(np.mod(s * n_pregas, 1) - .5) * 2                    # 1 nas pontas (vale), 0 a meio (crista)
    crista = 1 - fase
    # crista boleada, vale fundo e estreito
    perfil = np.where(crista > .5, 1 - 2 * (1 - crista) ** 2, 2 * crista ** 2) * .45 + crista * .55
    amp = np.clip(vao * 1.05 + 9, 14, 52)
    q3 = np.stack([c[..., 0], y, c[..., 1]], -1).reshape(-1, 3).astype(np.float32)
    # o couro não estica por igual: cada crista tem altos e baixos e pregas miúdas nos cantos
    idx = np.floor(s * n_pregas).clip(0, n_pregas - 1)[:, None]
    am = 1 + .10 * ruido(np.stack([q3[:, 0], np.repeat(idx, N, 1).ravel() * 300, q3[:, 2]], 1).astype(np.float32), 70, 121 + sem).reshape(M, N)
    fran = 2.6 * ruido(np.stack([q3[:, 0], np.repeat(idx, N, 1).ravel() * 300, q3[:, 2]], 1).astype(np.float32), 17, 122).reshape(M, N) * crista[:, None]
    des = perfil[:, None] * amp * am - amp * .42 + fran
    u = c + nn * des[..., None]
    y = y + 3.0 * ruido(q3, 60, 123).reshape(M, N) * np.sin(math.pi * s)[:, None]
    V = np.stack([u[..., 0], y, u[..., 1]], -1)
    F4 = grelha(M, N, True)
    F = np.concatenate([F4[:, [0, 1, 2]], F4[:, [0, 2, 3]]])
    V = V.reshape(-1, 3)
    No = C.normais(V, F)
    fo = np.stack([nn[..., 0], 0 * y, nn[..., 1]], -1).reshape(-1, 3)
    if (No * fo).sum() < 0:
        F, No = F[:, ::-1], -No
    cri = np.repeat(crista[:, None], N, 1).ravel()
    meio = np.repeat(((s * n_pregas > .45) & (s * n_pregas < n_pregas - .45))[:, None], N, 1).ravel()
    larga = np.repeat(np.clip(vao / 46, .15, 1), 1, 0).ravel()
    br = liso(.52, .30, cri) * meio * (.35 + .65 * larga)
    w = liso(.74, 1.0, cri) * .95
    return Placa(V.astype(np.float32), No.astype(np.float32), F.astype(np.int32), w.astype(np.float32), np.zeros(len(V), np.float32)), br


def linhas_brasa(n_pregas=4, passo=34):
    """Pontos no fundo dos vales (mm, descanso), para as luzes que riscam as costas e a saia."""
    a = gota(**{**DENTRO, "larg": 380. - 30, "z0": BAIXO + 15}, n=360)
    b = gota(**{**FORA, "larg": 268. - 30, "z0": BAIXO + 73}, n=360)
    out = []
    for k in range(1, n_pregas):
        s = k / n_pregas
        c = a * (1 - s) + b * s
        for i in range(0, 360, passo):
            z = c[i, 1]
            if z < 1330:
                out.append((c[i, 0], (Y0 + 20) * (1 - s) + fundo(z) * s, z))
    return np.array(out)


# --------------------------------------------------------------------------
# Cano
# --------------------------------------------------------------------------
R_CANO = 40.
ABRACA = (.16, .42, .70)


def _eixo():
    c = curva(CANO, 2.0)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    return c, s / s[-1], s[-1]


@peca
def cano():
    c, s, L = _eixo()
    T = unit(np.gradient(c, axis=0))
    T[-20:] = BOCA_D
    t = cKDTree(c)

    def med(P):
        i = t.query(P, workers=C.FIOS)[1]
        d = P - c[i]
        al = (d * T[i]).sum(1)
        q = d - al[:, None] * T[i]
        r = np.linalg.norm(q, axis=1)
        si = s[i] * L + np.where((i == 0) | (i == len(c) - 1), al, 0)
        u = unit(np.cross(T[i], A3(0, 0, 1) * 1.0 + 1e-3))
        v = np.cross(u, T[i])
        an = np.arctan2((q * v).sum(1), (q * u).sum(1))
        return r, si, an

    def raio(si, an, P):
        k = si / L
        R = np.interp(k, [-.02, .03, .10, .74, .86, .97, 1.02], [58, 54, R_CANO, R_CANO + 1, 52, 74, 86])
        # planos largos do martelo
        fac = 1.6 * ruido(P, 30, 131) + .8 * ruido(P, 14, 132)
        am = np.zeros(len(k))
        for x in ABRACA:
            am += 5.5 * liso(15, 11, np.abs(si - x * L))
        am += 6 * liso(9, 5, np.abs(si - L - 2)) + 5 * liso(20, 15, np.abs(si - .035 * L))
        # solda ao comprido
        return R + fac + am - 6 * gauss(P[:, 2] - 1602, 20) * gauss(si - .60 * L, 30)

    def f(P):
        r, si, an = med(P)
        R = raio(si, an, P)
        d = np.maximum(r - R, np.maximum(-30 - si, si - L - 6))
        boca = np.maximum(r - (R - 7 - 6 * liso(9, 5, np.abs(si - L - 2))), .72 * L - si)
        return cava(d, boca, 3).astype(np.float32)

    def quina(P):
        r, si, an = med(P)
        w = np.zeros(len(P))
        for x in ABRACA:
            w = np.maximum(w, .8 * gauss(np.abs(si - x * L) - 13, 3))
        w = np.maximum(w, 1.0 * gauss(si - L - 2, 7))
        w = np.maximum(w, .30 * liso(.6, 1.7, ruido(P, 30, 131)))
        dn = ((r < raio(si, an, P) - 4.5) & (si > .72 * L)).astype(np.float32)
        return np.clip(w, 0, 1), dn
    return f, quina, (-75, -240, 1380), (330, 235, 1720), 1.9


def fuligem_cano(V):
    """0 a 1: o que o jato enegreceu, da boca para trás."""
    c, s, L = _eixo()
    i = cKDTree(c).query(V)[1]
    return liso(.62, .97, s[i] + .05 * ruido(np.asarray(V, np.float32), 40, 134))


def abracadeiras():
    """Cravos das cintas do cano."""
    c, s, L = _eixo()
    T = unit(np.gradient(c, axis=0))
    out = []
    for x in ABRACA:
        i = np.argmin(np.abs(s - x))
        u = unit(np.cross(T[i], (0, 0, 1)))
        v = np.cross(u, T[i])
        for a in range(0, 360, 60):
            n = u * math.cos(math.radians(a)) + v * math.sin(math.radians(a))
            out.append(rebite(c[i] + n * (R_CANO + 5), n, 6, 4))
    return junta(out)


@peca
def berco():
    """Forquilha de cobre que assenta o cano na ombreira."""
    c, s, L = _eixo()
    i = np.argmin(np.abs(s - .74))
    p = c[i]

    def f(P):
        d = haste(P, [(p[0] - 20, p[1] - 2, p[2] - 44, 8, 17), (p[0] - 34, p[1] - 6, 1520, 8, 14), (p[0] - 40, p[1] - 6, 1478, 8, 17), (p[0] - 38, p[1] - 4, 1440, 7, 26)], ref=(1, 0, 0), quina=3)
        return (d + .7 * ruido(P, 16, 141)).astype(np.float32)
    return f, lambda P: (np.full(len(P), .3), np.zeros(len(P))), (90, -90, 1420), (240, 60, 1600), 1.9


def cava(d, furo, k=1.0):
    return smax(d, -furo, k)
