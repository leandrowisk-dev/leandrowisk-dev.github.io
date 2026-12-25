"""O avental de couro claro que era do mestre: largo de mais para ele, dá quase meia volta, cai a prumo da correia em três canudos e vira
os dois cantos para fora. A correia dá duas voltas e fecha num nó à esquerda. Medidas em metros."""
import numpy as np
from scipy.spatial import cKDTree

import pecas as PE
from comum import avental as AE, malha as M, roupa as R

lin, liso, unit = M.lin, M.liso, M.unit
CY, ZC, ZC2 = PE.CY, PE.ZC, PE.ZC2
Z_ALTO, Z_BARRA = 1.007, .590
MEIA, DEBRUM = .230, .014
CANUDOS = ((-.128, .030, .92), (.014, .026, .80), (.132, .032, 1.05))      # onde nasce, largura, força
FUNDO = .026
VIRA = .020
NO = np.radians(47.)                         # o nó, à esquerda dele, já fora do couro da frente


class Folha:
    """Superfície do couro: `ponto(s, t)`, s = arco (m) a contar do meio, t = 0 na correia e 1 na barra."""

    def __init__(self, baixo):
        self.an = AE.Anel(baixo, .600, 1.012, CY, nz=44, nt=144, largo=.20).alisar(1).pendurar(.900, .06)

    def altura(self, s, t):
        """Relevo dos canudos (m): nascem do nada na correia e abrem até a barra."""
        h = 0.
        for x0, w, f in CANUDOS:
            x = x0 * (1 + .10 * t)
            h = h + f * AE.prega_de_peso(s - x, w * (.65 + .45 * t))
        return h * FUNDO * liso(.02, 1., t) ** .9

    def __call__(self, s, t, fora=.0028):
        s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float))
        u = np.abs(s) / MEIA
        zb = Z_BARRA + .006 * s / MEIA + .005 * np.sin(9 * s + .6) + .010 * u ** 4
        z = Z_ALTO + (zb - Z_ALTO) * t
        canto = liso(MEIA - .075, MEIA, np.abs(s)) * liso(.42, 1., t)
        a = self.an.angulo(np.round(s * (1 + .05 * t) - np.sign(s) * .012 * canto, 4), np.round(z, 3))
        h = self.altura(s, t)
        beira = .0035 * liso(MEIA - .05, MEIA, np.abs(s)) * liso(.05, .3, t)      # o couro teso não cola ao pano na beira
        P_ = self.an.ponto(a, z, fora + np.maximum(h, -.6 * fora) + beira + VIRA * canto ** 1.4)
        P_[..., 2] += .012 * canto ** 1.6
        return P_, h


def _riscos(s, y):
    """Riscos a carvão, sem letra nem número: duas linhas de régua, arcos de compasso e marcas de medida. y = distância à correia (m)."""
    d = np.full(np.shape(s), 9.)

    def reta(x0, y0, x1, y1):
        v = np.array([x1 - x0, y1 - y0])
        L = np.hypot(*v)
        v = v / L
        q = np.clip((s - x0) * v[0] + (y - y0) * v[1], 0, L)
        return np.hypot(s - x0 - q * v[0], y - y0 - q * v[1])

    def arco(x0, y0, r, a0, a1):
        a = np.arctan2(y - y0, s - x0)
        return np.where((a > a0) & (a < a1), abs(np.hypot(s - x0, y - y0) - r), 9.)
    for q in (reta(-.050, .115, .060, .245), reta(-.036, .104, .074, .233), arco(.085, .118, .072, .6, 2.9), arco(.085, .118, .052, .9, 2.4), arco(-.095, .290, .060, -2.6, -.4),
              *(reta(-.050 + .022 * k - .007, .115 + .026 * k + .006, -.050 + .022 * k + .005, .115 + .026 * k - .005) for k in range(1, 5))):
        d = np.minimum(d, q)
    return d


def _mao(s, y):
    """Mancha da mão com que ele se limpa, à direita: palma e quatro dedos arrastados para baixo."""
    m = np.exp(-(((s + .145) / .030) ** 2 + ((y - .120) / .034) ** 2) ** 2)
    for k, x in enumerate((-.170, -.152, -.134, -.117)):
        m = np.maximum(m, .8 * np.exp(-((s - x - .10 * (y - .15)) / .0075) ** 2) * liso(.115, .135, y) * liso(.215 - .012 * abs(k - 1.4), .165, y))
    return m


def vestir(c, p, leve):
    """Couro, debrum, verso e correia. `p`: túnica já pronta."""
    av = PE.cores(c, "avental")
    ri, db = PE.cores(c, "avental", "risco")["base"], PE.cores(c, "avental", "debrum")["base"]
    f = Folha([p["tunica_saia"], p["tunica_cintura"]])
    q = 1 - DEBRUM / MEIA
    us = np.array([-1, -q, -.80, -.555, -.36, -.16, .06, .25, .42, .575, .80, q, 1]) if leve else np.sort(np.r_[-1, -q, q, 1, np.linspace(-.86, .86, 19)])
    tb = 1 - DEBRUM / (Z_ALTO - Z_BARRA)
    ts = np.array([0, .125, .40, .70, tb, 1]) if leve else np.r_[np.linspace(0, tb, 10), 1]
    S_, T_ = np.meshgrid(us * MEIA, ts)
    P_, h = f(S_, T_)
    fl = AE.folha(P_, CY, "avental", av, "avental__avesso", av["vale"] * .75, esp=.0025, H=np.clip(h / .020, -1, 1), beira=("avental__debrum", db), lados="ebd", labio=.008,
                  linhas=None if leve else [len(ts) - 4, len(ts) - 3, len(ts) - 2, len(ts) - 1], salto=1, nome="avental", sobra=.0015)
    fr = fl[0]
    uu, tt = (np.broadcast_to(x, S_.shape).ravel() for x in (S_ / MEIA, T_))
    k = np.maximum(fr.F, 0)
    um, tm = np.abs(uu[k]).min(1), tt[k].min(1)
    s_mid, y_mid = (uu[k] * MEIA).mean(1), tt[k].mean(1) * (Z_ALTO - Z_BARRA)
    deb = (um > q - 1e-6) | (tm > tb - 1e-6)
    sup = np.array([M.sup_id("avental__debrum") if d else M.sup_id("avental__risco") if abs(s + .005) < .165 and .07 < y < .34 else M.sup_id("avental") for d, s, y in zip(deb, s_mid, y_mid)])
    fr.sup = sup
    fs, ft = np.meshgrid(np.linspace(-MEIA, MEIA, 185), np.linspace(0, 1, 130))
    kd, fs, ft = cKDTree(f(fs, ft)[0].reshape(-1, 3)), fs.ravel(), ft.ravel()
    ru = M.Ruido(23, .028, 3)

    def tinta(P, _c):
        d, i = kd.query(P, k=4)
        w = 1 / np.maximum(d, 1e-5) ** 2
        w /= w.sum(1, keepdims=True)
        s, t = (fs[i] * w).sum(1), (ft[i] * w).sum(1)
        y = t * (Z_ALTO - Z_BARRA)
        g = f.altura(s, t) / FUNDO
        cor = R._cor_prega(np.clip(g * 1.5, -1, 1), av)
        t_ = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
        n = ru(P)
        cor = M.mistura(cor, t_(av["vale"]), np.clip(.55 * liso(.080, .035, y) + .15 * np.clip(n, 0, 1) + .30 * liso(.78, 1., t), 0, 1))      # sombra da correia, sebo e pó da barra
        cor = M.mistura(cor, t_(lin("#6A5138")), .72 * _mao(s, y))
        r = _riscos(s, y)
        cor = M.mistura(cor, t_(ri), .85 * np.exp(-(r / (.0021 if leve else .0014)) ** 2) * np.clip(.75 + .6 * ru(P * 2.3), .25, 1))
        b = np.minimum(MEIA - np.abs(s), (1 - t) * (Z_ALTO - Z_BARRA))
        racha = liso(.050, .010, np.hypot(MEIA - np.abs(s), (1 - t) * .417)) * np.exp(-((np.sin((s + y * np.sign(s)) * 240 + 3 * n)) / .22) ** 2)
        cor = M.mistura(cor, t_(ri), .55 * racha)
        e = liso(DEBRUM + .0008, DEBRUM - .0008, b)
        cor = M.mistura(cor, t_(db) * (1 + .25 * np.clip(g, -1, 1))[:, None], e)
        po = np.exp(-((b - DEBRUM + .003) / .0009) ** 2) * (np.sin((s + y) * 900) > -.2)      # ponto do debrum
        cor = cor * (1 - .35 * np.exp(-((b - DEBRUM) / .0016) ** 2))[:, None]
        return M.mistura(cor, t_(lin("#C4B99C")), .45 * po), .0016 * e - .0008 * racha - .0004 * (r < .002)
    fr.tinta = tinta
    o = {"avental": fr, "avental_beirada": fl[1]}
    if not leve:
        o["avental_avesso"] = fl[2]
    for m in o.values():
        m.W = PE.pesos_tunica(c, m.V)
    c.folha_avental = f
    o["correia_cinta"] = _correia(c, o, p, leve)
    return o


def _correia(c, o, p, leve):
    """Duas voltas de 26, a de cima por fora na frente; nó à esquerda e duas pontas."""
    co = PE.cores(c, "couro")
    cor = dict(base=co["base"], vale=co["vale"], crista=co["crista"])
    an = AE.Anel([o["avental"], p["tunica_cintura"], p["tunica_saia"]], .80, 1.012, CY, nz=30, nt=144)
    raio = lambda a, z: np.maximum(an(a, np.full(np.shape(a), ZC)), an(a, np.full(np.shape(a), ZC2))) + (.0046 if leve else .0008)  # noqa: E731   (a corda de cada troço fica por fora do couro)
    n = 15 if leve else 30
    ps = [R.cinto(raio, z, .026, e, "couro", co["base"] * k, n, (0, CY), ondula=w, leve=leve) for z, e, k, w in ((ZC2, .0032, .96, .0018), (ZC, .0036, 1.04, -.0015))]
    dr = lambda a: np.array([np.sin(a), -np.cos(a), 0.])  # noqa: E731
    r0 = float(raio(np.array([NO]), 0)[0])
    p0 = np.array([0, CY, (ZC + ZC2) / 2 + .004]) + dr(NO) * (r0 + .0075)
    ps.append(AE.no_pano(p0, dr(NO), (.25, 0, 1), (.036, .040, .020), "couro", cor, voltas=2, leve=leve, nome="cinto_no"))
    for s, L, ab in ((1, .090, .30), (-1, .062, .42)):
        m = 3 if leve else 7
        q = np.linspace(0, 1, m)
        aa = NO + s * (.05 + ab * .35 * q)
        zz = ZC2 - .006 - L * q
        dd = np.array([dr(x) for x in aa])
        r = np.maximum.accumulate(an(aa, np.minimum(zz, .955))) + .0065 + .004 * np.sin(np.pi * q)
        Q = np.c_[dd[:, 0] * r, CY + dd[:, 1] * r, zz]
        Q[0] = p0 + [s * .006, 0, -.012]
        w = np.interp(q, [0, .85, 1], [.0085, .0105, .0055])
        ps.append(M.varrer(Q, np.array([[(-x, -.0014), (-x, .0016), (x, .0016), (x, -.0014)] for x in w]), dd, "couro", co["base"] * .95))
    m = M.juntar(ps, "correia_cinta")
    k = liso(ZC2 - .016, ZC2 - .045, m.V[:, 2])[:, None]
    m.W = PE.pesos_tronco(c, m.V * [1, 1, 0] + [0, 0, ZC]) * (1 - k) + PE.pesos_tunica(c, m.V) * k
    return m
