"""O avental que ela teceu: linho pesado que cai da cintura à canela em cinco pregas, com as duas barras de tear em tiras próprias (malha e
superfície), e a fita que o ata, com o laço atrás. Medidas em metros."""
import numpy as np
from scipy.spatial import cKDTree

import pecas as PE
from comum import avental as AE, malha as M, roupa as R

lin, liso, unit = M.lin, M.liso, M.unit
CY, ZC = PE.CY, PE.ZC
Z_ALTO, Z_BARRA = ZC + .009, .250
L_ = Z_ALTO - Z_BARRA
MEIA = (.226, .345)                          # meio arco na cintura e na barra
PREGAS = ((-.168, .021, 1.0), (-.088, .024, .85), (.004, .023, 1.0), (.092, .025, .80), (.172, .021, 1.1))      # onde nasce na fita, largura, força
FUNDO = .031
BARRAS = ((.300, (("avental__castanho", .022), ("avental__palha", .030), ("avental__castanho", .010), ("avental__palha", .028))),
          (.560, (("avental__castanho", .010), ("avental__palha", .040), ("avental__castanho", .010))))          # z de baixo, riscas de baixo para cima


def faixas():
    """[(t de cima, t de baixo, superfície)] das riscas, de cima para baixo."""
    r = []
    for z, rs in BARRAS:
        for s, h in rs:
            r.append(((Z_ALTO - z - h) / L_, (Z_ALTO - z) / L_, s))
            z += h
    return sorted(r)


class Folha:
    """Superfície do pano: `ponto(u, t)`, u = -1 a 1 na largura, t = 0 na fita e 1 na barra."""

    def __init__(self, baixo, rcin):
        self.rcin = rcin
        self.an = AE.Anel(baixo, .235, .985, CY, nz=60, nt=144, largo=.16).alisar(1).pendurar(.80, .16)
        self.rente = AE.Anel(baixo, .235, .985, CY, nz=60, nt=144, largo=.02)

    def meia(self, t):
        return MEIA[0] + (MEIA[1] - MEIA[0]) * np.asarray(t, float) ** .85

    def altura(self, u, t):
        """Relevo das pregas (m): apertadas na fita, abrem até à barra."""
        s = np.asarray(u) * self.meia(t)
        h = 0.
        for x0, w, f in PREGAS:
            x = x0 / MEIA[0] * self.meia(t) * .97 + .010 * np.sin(5 * x0 * 30) * t
            h = h + f * AE.prega_de_peso(s - x, w * (.50 + .85 * np.asarray(t) ** .8))
        return h * FUNDO * (.22 + .78 * liso(.0, .75, t)) * liso(-.02, .04, t)

    def __call__(self, u, t, fora=.0048):
        u, t = np.broadcast_arrays(np.asarray(u, float), np.asarray(t, float))
        zb = Z_BARRA + .005 * u + .004 * np.sin(4.2 * u + .6) + .012 * np.abs(u) ** 5
        z = Z_ALTO + (zb - Z_ALTO) * t
        s = u * self.meia(t)
        a = self.an.angulo(np.round(s, 4), np.round(z, 3))
        h = self.altura(u, t)
        beira = .0018 * liso(.80, 1., np.abs(u)) * liso(.05, .4, t)
        k = liso(.74, .98, np.abs(u))                        # as ourelas assentam na saia
        r = self.an(a, z) * (1 - k) + self.rente(a, z) * k + fora * (.45 + .55 * liso(0, .10, t)) + np.maximum(h, -.55 * fora) + beira
        k = liso(.075, .015, t)                              # em cima vai apertado debaixo da fita
        r = r * (1 - k) + (self.rcin(a) + .0030) * k
        return np.stack([np.sin(a) * r, CY - np.cos(a) * r, z], -1), h


def _colunas(leve):
    v = [x / MEIA[0] for x, _, _ in PREGAS]
    if leve:
        m = [(a + b) / 2 for a, b in zip(v[:-1], v[1:])]
        return np.sort(np.r_[-1, 1, v, m])
    d = .105
    m = [(a + b) / 2 for a, b in zip(v[:-1], v[1:])]
    return np.sort(np.r_[-1, 1, v, m, [x - d for x in v], [x + d for x in v[:-1]], .5 * (v[-1] + 1) + .02])


def vestir(c, p, leve):
    av = PE.cores(c, "avental")
    d = c.design["cores_pintadas"]["avental"]
    co = {"avental": av["base"], "avental__palha": lin(d["palha"]), "avental__castanho": lin(d["castanho"])}
    um = lin(d["umido"])
    f = Folha([p["saia"]], c.rcin)
    fx = faixas()
    us = _colunas(leve)
    ts = np.r_[[x for a, b, _ in fx for x in (a, b)], [0, .055, .15, .30, .70, 1.] if leve else [0, .025, .070, .14, .22, .31, .40, .64, .72, .97, 1.]]
    ts = np.unique(np.round(ts, 5))
    U_, T_ = np.meshgrid(us, ts)
    P_, h = f(U_, T_)
    fl = AE.folha(P_, CY, "avental", av, "avental__avesso", av["vale"] * .70, esp=.0022, H=np.clip(h / .016, -1, 1), beira=("avental", av["crista"]), lados="ebd", labio=.008,
                  linhas=None if leve else [len(ts) - 5, len(ts) - 3, len(ts) - 1], salto=2, nome="avental", sobra=.0015)
    fr = fl[0]
    tm = T_.ravel()[np.maximum(fr.F, 0)].mean(1)
    qual = np.full(len(tm), -1)
    for i, (a, b, s) in enumerate(fx):
        k = (tm > a) & (tm < b)
        fr.sup[k] = M.sup_id(s)
        qual[k] = i
    # linho, barra de cima, linho, barra de baixo, linho: cinco tiras no atlas
    n = 0
    il = np.zeros(len(tm), int)
    o_ = np.argsort(tm, kind="stable")
    ant = None
    for i in o_:
        g = "b" if qual[i] >= 0 else "l"
        if ant is not None and g != ant:
            n += 1
        ant = g
        il[i] = n
    fr.ilha = il
    fu, ft = np.meshgrid(np.linspace(-1, 1, 161), np.linspace(0, 1, 220))
    kd, fu, ft = cKDTree(f(fu, ft)[0].reshape(-1, 3)), fu.ravel(), ft.ravel()
    ru = M.Ruido(23, .035, 3)

    def tinta(P, _c):
        d_, i = kd.query(P, k=4)
        w = 1 / np.maximum(d_, 1e-5) ** 2
        w /= w.sum(1, keepdims=True)
        u, t = (fu[i] * w).sum(1), (ft[i] * w).sum(1)
        y = t * L_
        t_ = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
        g = f.altura(u, t) / FUNDO
        cor = R._cor_prega(np.clip(g * 1.7, -1, 1), av)
        dente = .0011 * np.sin(u * 900) / L_                 # a borda da risca vai fio a fio
        for a, b, s in fx:
            k = (t + dente > a) & (t + dente < b)
            q = co[s] * (1 + .34 * np.clip(g * 1.25, -1.4, 1))[:, None]
            cor = np.where(k[:, None], q, cor)
        n = ru(P)
        fino = (R.onda(u * 21 + .3 * np.sin(9 * u)) - .70) * liso(.10, .0, t)      # franzido miúdo rente à fita
        cor = cor * (1 - .30 * np.clip(-fino, 0, 1) - .38 * liso(.036, .012, t) + .03 * n)[:, None]
        vh = np.exp(-((t - .50) * L_ / .0016) ** 2) + np.exp(-((t - .24) * L_ / .0016) ** 2) + np.exp(-((t - .75) * L_ / .0016) ** 2)
        vv = np.exp(-(u * f.meia(t) / .0016) ** 2) * liso(.08, .16, t)
        cor = cor * (1 - .13 * np.clip(vh + vv, 0, 1))[:, None]      # o vinco de dobrado em quatro
        ma = np.exp(-(((u + .66) / .17) ** 2 + ((y - .175) / .050) ** 2) ** 2) * np.clip(.8 + .5 * n, 0, 1)
        cor = M.mistura(cor, t_(um * .82), .55 * ma)         # onde enxuga a mão
        ba = np.exp(-((1 - t) * L_ - .016) ** 2 / .0015 ** 2)
        cor = M.mistura(cor, t_(lin("#A08F72")), .30 * liso(.94, 1., t) * np.clip(.6 + .7 * n, 0, 1))
        return cor * (1 - .22 * ba)[:, None], .0022 * fino - .0007 * np.clip(vh + vv, 0, 1) - .0008 * ba
    fr.tinta = tinta
    o = {"avental": fr, "avental_beirada": fl[1]}
    be = fl[1]
    if len(be.V):                                            # a ourela leva a cor da risca que nela acaba
        _, i = kd.query(be.V)
        tb = ft[i]
        for a, b, s in fx:
            k = (tb > a) & (tb < b) & (np.abs(fu[i]) > .8)
            be.cor[k] = be.cor[k] / av["crista"] * co[s]
    for m in o.values():
        m.W = PE.pesos_saia(c, m.V)
    c.folha_avental = f
    o["fita"] = _fita(c, o, p, leve, av)
    return o


def _fita(c, o, p, leve, av):
    """Fita de 22 à volta da cintura; atrás, laço de duas asas e duas pontas de 180 que pousam na saia."""
    an = AE.Anel([o["avental"], p["saia"]], .74, .985, CY, nz=30, nt=144)
    cin = AE.Anel([o["avental"], p["saia"]], ZC - .011, ZC + .008, CY, nz=5, nt=144)
    raio = lambda a, z: np.maximum(cin(a, np.full(np.shape(a), ZC - .008)), cin(a, np.full(np.shape(a), ZC + .004))) + (.0030 if leve else .0006)  # noqa: E731
    ps = [R.cinto(raio, ZC, .022, .0030, "avental", av["base"] * 1.04, 16 if leve else 36, (0, CY), ondula=.0010, leve=leve)]
    a = np.linspace(-np.pi, np.pi, 24 if leve else 48, endpoint=False)      # tampa do vão entre a fita e o corpete: vista de cima, é sombra e não buraco
    G = np.array([np.c_[np.sin(a) * r, CY - np.cos(a) * r, np.full(len(a), ZC + .006)] for r in (raio(a, 0) + .0010, c.rcin(a) - .010)])
    lb = M.grade(G, "avental", np.ones((2, len(a), 1)) * av["vale"] * .55, fechada=True, nome="fita_tampa")
    if lb.normais()[:, 2].mean() < 0:
        lb.inverter()
    ps.append(lb)
    dr = lambda a: np.array([np.sin(a), -np.cos(a), 0.])  # noqa: E731
    th = np.pi
    n_ = dr(th)
    p0 = np.array([0, CY, ZC]) + n_ * (float(raio(np.array([th]), 0)[0]) + .0060)
    ps.append(AE.no_pano(p0, n_, (0, 0, 1), (.026, .026, .018), "avental", av, voltas=2, leve=True, nome="fita_no"))
    for s, L, cai in ((1, .078, .030), (-1, .070, .036)):    # as asas: cheias no meio, caídas do peso
        m = 3 if leve else 6
        q = np.linspace(0, 1, m)
        x = s * (.006 + L * q)
        z = p0[2] + .008 * np.sin(np.pi * q) - cai * q ** 1.6
        a = th - np.arcsin(np.clip(x / .17, -1, 1))
        r = np.array([float(an(np.array([b]), np.array([min(zz, ZC - .015)]))[0]) for b, zz in zip(a, z)])
        Q = np.array([[np.sin(b) * (rr + .010 + .012 * np.sin(np.pi * qq)), CY - np.cos(b) * (rr + .010 + .012 * np.sin(np.pi * qq)), zz] for b, rr, qq, zz in zip(a, r, q, z)])
        N = np.array([dr(b) + np.array([0, 0, .25]) for b in a])
        ps.append(AE.fita_pano(Q, unit(N), lambda t: .012 + .030 * float(np.sin(np.pi * min(max(t, .02), .97) ** .75)), "avental", av, esp=.0040 if leve else .0020, pregas=1, fundo=lambda t: .006 * float(np.sin(np.pi * t)), leve=leve, nome="laco"))
    for s, L, ab in ((1, .180, .12), (-1, .165, .20)):
        m = 3 if leve else 7
        q = np.linspace(0, 1, m)
        a = th - s * (.03 + ab * q)
        z = p0[2] - .006 - L * q
        r = np.maximum.accumulate(np.array([float(an(np.array([b]), np.array([min(zz, ZC - .02)]))[0]) for b, zz in zip(a, z)])) + .006
        Q = np.array([dr(b) * rr + [0, CY, zz] for b, rr, zz in zip(a, r, z)])
        Q[0] = p0 + [s * .004, 0, -.008]
        ps.append(AE.fita_pano(Q, np.array([dr(b) for b in a]), lambda t: .012 + .012 * float(liso(0, .3, t)), "avental", av, esp=.0036 if leve else .0018, pregas=1, fundo=.003, leve=leve, torce=.15 * s, nome="laco_ponta"))
    m = M.juntar(ps, "fita")
    m.V[:, 2] += 0
    k = liso(ZC - .013, ZC - .045, m.V[:, 2])[:, None]
    m.W = PE.pesos_tronco(c, m.V * [1, 1, 0] + [0, 0, ZC]) * (1 - k) + PE.pesos_saia(c, m.V) * k
    return m
