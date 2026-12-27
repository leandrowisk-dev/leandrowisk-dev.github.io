"""Versões de horda (até 1 500 triângulos, 2 ossos por vértice), refeitas sobre o `_leve.glb` final.

    python3 personagens/camponeses/horda.py arqueira | malhador | pastor | forcado     # um por vez
    python3 personagens/camponeses/horda.py conferir                         # mede os que existem contra o leve
    ... horda.py arqueira PASTA                                              # grava também uma cópia com a ação `repouso` (T-pose)

Cada figura é uma lista de peças. Anel = contorno medido no leve por raios; o resto é feito à mão. Medidas em cm, no eixo do .glb.
Os números das peças são os das ilhas do leve: se o leve mudar, `impressao` acusa e a lista tem de ser revista.
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from horda_base import *  # noqa: E402,F403

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
faixa = lambda *r: [i for a in r for i in (range(a[0], a[1] + 1) if isinstance(a, tuple) else [a])]


def braco(of, lado, grupo, eixo_yz, medidas, n, rmax, falta, **k):
    """Manga inteira. medidas: (x, folga) = medido no leve; (x, 'r', raio) = feito à mão."""
    s = 1 if lado == "Left" else -1
    ang = np.arange(n) * 360 / n
    an = []
    for m in medidas:
        c = (s * m[0], *eixo_yz)
        if len(m) > 2:
            an.append(of.poligono((s * m[0], *(m[3] if len(m) > 3 else eixo_yz)), X, Y, n, m[2]))
        else:
            an.append(of.anel(grupo, c, X, Y, ang, rmax, m[1], falta))
    return of.tubo(f"manga_{lado}", grupo, an, costura=n // 2, **k)


def perna(of, lado, grupo, sapato, aneis, pe, n=7, labio=0, **k):
    """Do quadril à sola numa tira só. aneis: (y, x, z, rmax[, folga]); o que a roupa tapa leva folga < 1 e não a fura. pe: (y, x, z, inclina, rmax, folga) com a sola por último."""
    s = 1 if lado == "Left" else -1
    ang = np.arange(n) * 360 / n
    an = [of.anel(grupo, (s * x, y, z), Y, Z, ang, r, f[0] if f else 1.03 if q < len(aneis) - 1 else .7) for q, (y, x, z, r, *f) in enumerate(aneis)]
    of.tubo(f"perna_{lado}", grupo, an, costura=n // 2, **k)
    a8 = np.array([14, 40, 95, 155, 205, 265, 320, 346])
    an = [of.anel(sapato, (s * x, y, z), (0, 1, inc), Z, a8, r, f, r * .5 if q == 0 else r * .6) for q, (y, x, z, inc, r, f) in enumerate(pe)]
    if labio:                                            # borda de dentro: tapa o vão entre o calcanhar e o tornozelo
        y, x, z, *_ = pe[0]
        an.insert(0, np.array([s * x, y - .8, labio]) / 100 + (an[0] - an[0].mean(0)) * .35)
    of.tubo(f"sapato_{lado}", sapato, an, costura=4, base=True, vinco=50, **k)


# ---------------------------------------------------------------- Arqueira
def arqueira(of):
    l = of.l
    tunica, tronco = [16, 74, 109, 123, 124], faixa(16, 74, 81, 109, 123, 124, 145, 146, 147, 150)
    a12 = [0, 26, 56, 90, 124, 154, 180, 206, 236, 270, 304, 334]
    an = [of.poligono((0, 148.2, .7), (0, 1, .38), Z, 12, 4.6, 4.9), of.anel(tunica, (0, 147, .8), (0, 1, .38), Z, a12, 8, 1.02, 6)]
    an += [of.anel(tunica, (0, y, 1), Y, Z, a12, r, f, r) for y, r, f in (
        (145.3, [9, 9, 10, 12, 12, 12, 12, 12, 12, 12, 10, 9], 1), (139, [14, 15, 15, 14.5, 14, 12, 12, 12, 14, 14.5, 15, 15], 1),
        (131, [20, 20, 18, 15.5, 15, 14, 14, 14, 15, 15.5, 18, 20], 1.02), (124.5, 20, 1.03), (113, 20, 1.03), (103.5, 20, 1.02), (99.5, 20, 1.0),
        (90, 24, 1.03), (70, 24, 1.03), (51.5, 24, 1.03))]
    of.tubo("tunica", tronco, an, costura=6, fundo=.012)
    for lado, g in (("Left", [16, 167, 168, 169, 170, 171, 172]), ("Right", faixa(0, (12, 33)))):
        braco(of, lado, g, (140, 2), [(8, 1), (14, 1.02), (20, 1.04), (31, 1.04), (39, 1.04), (45, 1.04), (50, 1.05), (52.2, 1.05), (55, 'r', 5.0), (55.2, 'r', 3.4), (58.6, 'r', 3.4), (58.8, 'r', 2.4)],
              7, 9, [8, 8, 9, 7, 7, 8, 8])
        s = 1 if lado == "Left" else -1
        of.mao(lado, [170, 177] if s > 0 else [0], 58, (1.9, 2.3), densidade=1.2)
    for lado, g, sp in (("Left", [143, 157], [151, 152]), ("Right", [101, 88], faixa(52, 53, 69, 71, 57, 59, 78, 84, 88, 97, 106, 107, (110, 119)))):
        perna(of, lado, g, sp, [(82, 11, 1, 12, .78), (57, 12.8, 4.4, 11, .86), (48, 13.8, 4.2, 10), (40, 14.2, 2.5, 10), (28, 15.2, 1.2, 9), (11, 16.6, 1.6, 7), (4.5, 17, 2.5, 5)],
              [(6.4, 17.2, 3, .1, 12, 1.04), (3.2, 17.4, 8, .05, 14, 1.03), (.1, 17.4, 8, 0, 14, 1.02)], labio=2)
    cabeca = faixa((120, 122), (125, 130), (138, 142), 144, 148)
    a = [0, 21, 48, 80, 112, 146, 180, 214, 248, 280, 312, 339]
    an = [of.anel(cabeca, (0, y, z), (0, 1, inc), Z, a, 15, f, 5) for y, z, inc, f in (
        (146.6, .6, .3, 1), (153, .8, .25, 1), (155, 3, .16, 1), (157.4, 3, 0, 1.01), (160.5, 3, 0, 1.01), (163.6, 3, 0, 1.01), (167.5, 3, 0, 1.02), (171.3, 3, 0, 1.03), (174, 3, 0, 1.03))]
    of.tubo("cabeca", cabeca, an + [[(0, 1.759, .025)]], costura=6, densidade=1.7, vinco=70)
    tr = [131, 134, 135, 132, 133, 137]
    an = []
    for y in (155.5, 146, 134, 120, 106, 99.6):
        c, h = l.meio(tr, 1, y)
        an.append(of.poligono(c, Y, Z, 4, max(h[2], 1.1) * 1.15, max(h[0], 1.1) * 1.15))
    of.tubo("tranca", tr, an, base=True)
    of.tiras_cruzadas("pena", [136], (-.5, 98.5, -13.3), (-.5, 82.5, -13.3), 2.1, .9, X, 1)
    # arco: 4 lados, mais grosso que o leve; corda em prisma, para se ver a 14 m
    ar, an = [173, 174, 178], []
    for z in (-60, -52, -40, -23, -6.5, 2.8, 12, 28.5, 46, 58, 65.6):
        c, h = l.meio(ar, 2, z)
        an.append(of.poligono(c, Z, Y, 4, max(h[1] * 1.55, 1.25), max(h[0] * 1.9, 1.35), giro=45))
    of.tubo("arco", ar, an, topo=True, base=True, vinco=80)
    c = [l.meio([175], 2, z)[0] for z in (-58.8, 2.8, 64.5)]
    of.tubo("corda", [175], [of.poligono(p, Z, X, 3, .6) for p in c], ganho=1.25)
    # aljava e flechas
    al = [34, 35, 39, 40, 44, 51, 73, 89, 98, 104, 105]
    v = l.P[np.unique(l.F[l.L == 34])] * 100
    m = v.mean(0); e = np.linalg.svd(v - m)[2][0]; e = e * np.sign(e[1]); t = (v - m) @ e
    a6 = np.arange(6) * 60
    of.tubo("aljava", al, [of.anel(al, m + e * q, e, X, a6, 9, 1.05, 3.5) for q in (t.max() - .8, (t.max() + t.min()) / 2, t.min() + 1)], topo=True, base=True)
    pena = [f for f in faixa((36, 103)) if f not in al and f not in (52, 53, 69, 71, 57, 59, 78, 84, 88, 97, 74, 81, 101)]
    for i, h in enumerate((52, 53, 69, 71)):
        v = l.P[np.unique(l.F[l.L == h])] * 100
        a, b = v[v[:, 1] < v[:, 1].min() + 2].mean(0), v[v[:, 1] > v[:, 1].max() - 1].mean(0)
        of.tiras_cruzadas(f"flecha{i}", pena, a + (b - a) * .25, b, 1.1, 2.6, X)
    fl = faixa((1, 11))
    of.tubo("flecha_mao", fl, [of.poligono((-72.6, 137.8, z), Z, Y, 3, .55) for z in (.8, 62)], solto=.01)
    of.tubo("flecha_ponta", fl, [of.poligono((-72.6, 137.8, z), Z, Y, 3, r) for z, r in ((62, .9), (67.3, 1.3))], base=True)
    of.tiras_cruzadas("flecha_pena", fl, (-72.6, 137.8, 5.5), (-72.6, 137.8, 15.5), 3.4, 1.6, Y)


# ---------------------------------------------------------------- Malhador
def malhador(of):
    l = of.l
    camisa = [9, 66, 8, 131]
    tronco = [9, 8, 131, 49, 61, 66]
    a12 = [0, 28, 58, 90, 124, 154, 180, 206, 236, 270, 302, 332]
    an = [of.anel(camisa, (0, 134.6, 1), (0, 1, .3), Z, a12, 9, 1.02, 6.5)]
    an += [of.anel(camisa, (0, y, 1), Y, Z, a12, r, f, r) for y, r, f in (
        (131.3, [9, 9, 10, 12, 12, 10, 10, 10, 12, 12, 10, 9], 1), (125.5, [13, 14, 15, 13, 14, 14, 13, 14, 14, 13, 15, 14], 1),
        (118, [16, 17, 18, 14.5, 15, 15, 15, 15, 15, 14.5, 18, 17], 1.01), (109, 21, 1.03), (97, 22, 1.03), (84, 24, 1.03), (72, 26, 1.03))]
    an.append(of.anel(camisa, (0, 62, 1), Y, Z, a12, 27, 1.02, [19.8, 21.4, 24.8, 23, 16.6, 12.5, 9.4, 12.5, 16.8, 23, 24.8, 21.2]))
    of.tubo("camisa", tronco, an, costura=6, fundo=.012)
    for lado, g, mao in (("Left", faixa(131, 87, 130, 133, (155, 163)), [164]), ("Right", [8], [0])):
        braco(of, lado, [9, *g], (127.3, 1.2), [(7.5, 1), (12.5, 1.02), (18, 1.04), (27, 1.04), (35, 1.04), (40, 1.04), (46.4, 1.04), (46.6, 'r', 4.6), (44.5, 'r', 2.0)],
              7, 9, [8, 8, 9, 7, 7, 8, 8])
        of.mao(lado, mao, 43.5, (1.9, 2.2), densidade=1.2)
    for lado, g, sp in (("Left", faixa(79, 99, 104, 110, 132, 144, 145, 149), [103, 105]),
                        ("Right", faixa(11, 10, 16, 17, 25, 33, 34), [13, 14])):
        perna(of, lado, g, sp, [(76, 12, 0, 12, .8), (60, 15, 1.5, 12, .97), (52, 16.2, 2, 12), (45, 16.8, 2, 11), (38.3, 17, 1, 9), (33.5, 17, .6, 9), (21, 17.4, 0, 9), (11.5, 17.6, 0, 7), (4.5, 17.6, 1.5, 5)],
              [(6.6, 17.6, 2, .08, 12, 1.04), (3.3, 17.6, 7, .05, 14, 1.03), (.1, 17.5, 7, 0, 14, 1.02)], n=8, labio=.5)
    # cabeça à mão: touca e rosto numa forma só, redonda, com o nariz comprido no vértice da frente
    cabeca = faixa(63, 64, 65, (69, 76), (80, 83), 86)
    a = [0, 20, 46, 78, 112, 146, 180, 214, 248, 282, 314, 340]
    an = [of.anel(cabeca, (0, y, z), (0, 1, inc), Z, a, 15.5, f, 5.5) for y, z, inc, f in (
        (131.5, .5, .3, 1), (137, 1, .3, 1), (140.6, 3, .16, 1), (142.4, 3, 0, 1), (144.6, 3, 0, 1), (147.8, 3, 0, 1.01), (151, 3, 0, 1.02), (154.6, 3, 0, 1.03), (157.4, 3, 0, 1.03), (159.4, 3.4, 0, 1.06))]
    of.tubo("cabeca", cabeca, an + [[(0, 1.606, .035)]], costura=6, densidade=1.9, vinco=70)
    of.tubo("touca_ponta_1", [78, 81], [of.poligono(p, Y, X, 3, r) for p, r in (((2.6, 137, 10), 1.3), ((.9, 132, 10.3), 1.4), ((.4, 128, 10.2), 1.2))])
    of.tubo("touca_ponta_2", [84, 81], [of.poligono(p, Y, X, 3, r) for p, r in (((2.6, 137, 10), 1.3), ((3.8, 131, 10.3), 1.4), ((4.4, 125, 10.1), 1.2))])
    of.tiras_cruzadas("alecrim", [91, 93, 96, 98, 101], (10.4, 130.2, 3.4), (12.8, 135, -1.6), 1.2, 3.4, Y, 1)
    # mangual: cabo e pírtigo grossos; o elo tem uma ponta em cada pau, por isso nunca se solta
    of.tubo("cabo", [3, 4, 5], [of.poligono((-67, 124.4, z), Z, Y, 5, r) for z, r in ((-31, 1.9), (107, 1.9), (111, 2.3), (120, 2.1))], topo=True, base=True)
    of.tubo("elo", [7], [of.poligono((-67, 124.4, z), Z, Y, 4, r, giro=45) for z, r in ((117.5, 1.7), (121, 1.75), (125, 1.75), (129, 1.7))],
            osso=lambda p, i: "sec_arma" if p[2] < 119 else "sec_pirtigo" if p[2] > 127 else "sec_elo")
    of.tubo("pirtigo", [1, 2, 6], [of.poligono((-67, 124.4, z), Z, Y, 6, r) for z, r in ((126.4, 2.0), (129, 2.7), (165, 2.8), (199.6, 2.3))], topo=True, base=True)


# ---------------------------------------------------------------- Pastor
def pastor(of):
    l = of.l
    tun = [7, 16, 26]
    tronco = [7, 16, 26, 24, 19, 42]
    a12 = [0, 28, 58, 90, 122, 152, 180, 208, 238, 270, 302, 332]
    an = [of.anel(tun, (0, 130, 1.4), (0, 1, .3), Z, a12, 8, 1, 6)]
    an += [of.anel(tun, (0, y, 1.5), Y, Z, a12, r, f, q) for y, r, q, f in (
        (126, [9, 9, 10, 11, 11, 10, 10, 10, 11, 11, 10, 9], 10, 1), (118, [14, 15, 15, 14, 14, 12, 12, 12, 14, 14, 15, 15], [14, 15, 15, 14, 14, 11, 10.5, 11, 14, 14, 15, 15], 1),
        (107, 19, [13, 14, 15, 16, 13.5, 10, 9, 10, 13.5, 16, 15, 14], 1.02), (94, 20, [10, 11, 12, 12, 9.5, 7.3, 6.5, 7.3, 9.5, 12, 12, 11], 1.03), (82, 22, 15, 1.03), (64.2, 25, [15, 17, 19, 20, 16, 15, 12.5, 15, 16.5, 20, 20, 17], 1.03))]
    of.tubo("tunica", tronco, an, costura=6)
    for lado, g, mao, om in (("Left", [7, 64], [63], .9), ("Right", [7, 8], [0], 1)):
        braco(of, lado, [*g, *mao], (123.9, 2), [(8, om), (14, om), (21, 1.03 * om), (31, 1.04), (39, 1.04), (45, 1.04), (56, 1.05), (62.4, 1.04), (62.6, 'r', 2.0)],
              7, 9, [6, 6, 8, 8, 8, 8, 6])
        of.mao(lado, mao, 60.5, (1.6, 2.4), np_=3, densidade=1.2)
    for lado, g, sp in (("Left", [41, 48, 50, 51, 54, 55], [52, 53]), ("Right", [15, 14, 13], [11, 12])):
        perna(of, lado, g, sp, [(76, 11, 1, 12, .85), (58, 13.6, 3, 10), (48, 15, 3, 10), (40.5, 15.5, 2.5, 10), (30, 16.6, 1.5, 9), (12, 18.6, 1.4, 7), (4.5, 19.2, 2.5, 5)],
              [(6.3, 19.4, 3, .08, 12, 1.04), (3.2, 19.5, 8, .05, 14, 1.03), (.1, 19.5, 8, 0, 14, 1.02)])
    cabeca = [25, 27, *range(30, 38), 40, 43]
    a = [0, 21, 50, 84, 122, 160, 200, 238, 276, 310, 339]
    an = [of.anel(cabeca, (0, y, z), (0, 1, inc), Z, a, 15, f, 5) for y, z, inc, f in (
        (129, .8, .3, 1), (135, 1, .25, 1), (137.6, 3, .16, 1), (140.4, 3, 0, 1), (143.8, 3, 0, 1), (147, 3, 0, 1.01), (151, 3, 0, 1.02), (155.4, 3, 0, 1.02))]
    of.tubo("cabeca", cabeca, an + [[(0, 1.585, .035)]], costura=5, densidade=1.7, vinco=70)
    # capuz redondo: colunas de aba a aba, sem o bico de trás
    t, n = [], 11
    for y, z, r, tira in ((126.5, 1, 20, 1.09), (131, 2, 20, 1.03), (135, 3, 15, 1.03), (140, 3, 14, 1.03), (146.5, 3, 14, 1.03), (151.5, 3, 14, .97), (155.5, 3, 14, .95), (158.6, 4, 12, 1)):
        ok = [g for g in range(0, 361, 2) if l.bvh([22])[0].ray_cast(Vector(np.array([np.sin(np.radians(g)) * r, y, z + np.cos(np.radians(g)) * r]) / 100),
                                                               Vector((-np.sin(np.radians(g)), 0, -np.cos(np.radians(g)))), r / 100)[0] is not None]
        a0, a1 = min(ok), max(ok)
        t.append((y, z, r, tira, a0, a1))
    an = []
    for y, z, r, f, a0, a1 in t:
        a0 = max(a0, 360 - a1)
        if y < 132:
            a0 = min(a0, 25)
        g = np.linspace(a0, 360 - a0, n)
        an.append(of.anel([22], (0, y, z), Y, Z, g, r, 1, 10 if y > 132 else 13))
        c = np.array([0, y, z]) / 100
        dif = an[-1] - c
        an[-1] = c + dif * np.where(np.abs(g - 180) < 40, f, 1.06 if y < 130 else 1.02)[:, None]
    of.tubo("capuz", [22], an + [[(0, 1.603, .085)]], fechado=False, eixo_ref=(0, 3))
    capa = of.reduzida("capa", [9], 236)
    capa.grupo = [9, 45, 49]                                # os remendos vêm só na textura
    nn = np.zeros_like(capa.V)
    np.add.at(nn, capa.T.ravel(), normais(capa.V, capa.T, 180).reshape(-1, 3))
    capa.V += un(nn) * np.interp(capa.V[:, 1], [1.05, 1.12, 1.2, 1.25], [0, .007, .007, 0])[:, None]      # nos ombros, folga sobre a manga
    of.reduzida("correia", [17, 18, 21, 28, 46, 47, 57, 62], 44, fundo=.01)
    # bolsa, chocalho e bainha
    of.tubo("bolsa", faixa(56, (58, 61)), [of.anel([56], (26.4, y, 4), Y, X, np.arange(6) * 60 + 30, 14, 1.04, 5) for y in (89, 79, 71.5)], topo=True, base=True, solto=.05)
    for z in (-6.6, 14.4):
        of.tiras_cruzadas("alca_bolsa", [59, 60], (25.6, 94, z), (25.6, 85, z), 3, 3, X, 1)
    of.tubo("chocalho", [38, 39, 44], [of.poligono((c[0], y, c[2]), Y, Z, 4, r, giro=45) for y, c, r in ((92, (4, 0, 14.2), 2.2), (84.5, (4, 0, 14.6), 3.0))], topo=True, base=True)
    of.tubo("bainha", [20], [of.poligono((-13, y, .6), Y, Z, 3, r) for y, r in ((96.5, 1.5), (84.5, 1.2))])
    # funda: duas cordas em prisma e o malhete em fita
    for nome, g, x, xb, ya, yb in (("funda_presa", [5, 6], -72.8, -72.8, 121.2, 118.8), ("funda_solta", [4, 3], -73.9, -72.8, 122, 124.3)):
        of.tubo(nome, g, [of.poligono((x + (xb - x) * q, ya + (yb - ya) * q, 1.5 + 67.8 * q), Z, X, 3, .75) for q in (0, .27, .49, .73, 1)], ganho=1.1)
    c = np.array([-72.8, 121.6, 0])
    p = [c + d for d in ((0, -3.2, 68.6), (2.6, -2, 72.4), (0, 0, 74.6), (2.6, 2, 72.4), (0, 3.2, 68.6), (-2.6, 2, 72.4), (-2.6, -2, 72.4))]
    of.folha("malhete", [1], np.array(p) / 100, [[0, 1, 2], [0, 2, 6], [2, 1, 3], [2, 3, 4], [2, 4, 5], [2, 5, 6]], ganho=1.1)
    of.tubo("pedra", [2], [[(-.727, 1.215, .733)], of.poligono((-72.7, 121.5, 71.1), Z, Y, 4, 2.0, 2.5), [(-.727, 1.215, .69)]])


# ---------------------------------------------------------------- Forcado
def forcado(of):
    l = of.l
    tun = [20, 21, 30, 34]
    tronco = [20, 21, 30, 32, 34, 44, 45]
    a12 = [0, 28, 58, 90, 124, 154, 180, 206, 236, 270, 302, 332]
    an = [of.poligono((0, 157.6, .8), (0, 1, .3), Z, 12, 4.8, 5.1), of.anel(tun, (0, 155.6, 1), (0, 1, .3), Z, a12, 9, 1.02, 6.5)]
    an += [of.anel(tun, (0, y, 1), Y, Z, a12, r, f, r) for y, r, f in (
        (152.6, [9, 9, 10, 12, 12, 10, 10, 10, 12, 12, 10, 9], 1), (146, [13, 14, 15, 13.5, 14, 12, 12, 12, 14, 13.5, 15, 14], 1),
        (139, [16, 17, 18, 15.5, 15, 14, 14, 14, 15, 15.5, 18, 17], 1.01), (127, 20, 1.03), (113.5, 20, 1.03), (107.6, 20, 1.02), (104, 20, 1.02), (91, 22, 1.03))]
    an.append(of.anel(tun, (0, 77.4, 1), Y, Z, a12, 24, 1.03, [17.8, 18, 20.6, 20, 16, 13, 11.7, 12.6, 16, 19.3, 19.8, 18.4]))
    of.tubo("tunica", tronco, an, costura=6, fundo=.012)
    for lado, g, mao in (("Left", [63, 72, 74, 75, 76], [73]), ("Right", [3, 2], [0])):
        s = 1 if lado == "Left" else -1
        braco(of, lado, [21, *g, *mao], (148.5, 1.7), [(8, 1), (13.5, 1.02), (19.5, 1.04), (30, 1.04), (38.5, 1.04), (43.5, 1.04), (49.5, 1.04), (57.6, 1.05), (57.8, 'r', 3.4), (60.8, 'r', 3.2), (61, 'r', 2.2)],
              7, 9, [8, 8, 9, 7, 7, 8, 8])
        of.mao(lado, mao, 60, (1.9, 2.3), densidade=1.2)
    for x, y in ((59.7, 137), (62.6, 135)):
        of.tiras_cruzadas("fita", [74, 77], (x, 145.5, 2), (x, y, 2), 2, 2.4, X, 1)
    for lado, g, sp in (("Left", [41, 49], [46, 47]), ("Right", [15, 9], [4, 6])):
        perna(of, lado, g, sp, [(94, 11, 0, 12, .8), (75, 12.8, 1.5, 12, .97), (58, 14.4, 2.6, 11), (50.5, 15, 2.8, 11), (43, 15.6, 2.4, 10), (31, 17, 1, 9), (18.6, 18, .5, 8), (17, 18.4, .3, 7), (8.5, 18.8, .3, 6), (4.5, 19, 1.5, 5)],
              [(6.6, 19, 2.6, .08, 12, 1.04), (3.3, 19.2, 7.5, .05, 14, 1.03), (.1, 19.2, 7.5, 0, 14, 1.02)], labio=.8)
    cabeca = [33, 35, 36, 37, 39, 42]
    a = [0, 20, 47, 80, 115, 150, 180, 210, 245, 280, 313, 340]
    an = [of.anel(cabeca, (0, y, z), (0, 1, inc), Z, a, 15, f, 5) for y, z, inc, f in (
        (155.6, .6, .3, 1), (162.4, .8, .25, 1), (164.8, 3, .16, 1), (167.2, 3, 0, 1), (170.3, 3, 0, 1), (173.6, 3, 0, 1.01), (178, 3, 0, 1.02))]
    of.tubo("cabeca", cabeca, an + [[(0, 1.836, .03)]], costura=6, densidade=1.7, vinco=70)
    # chapéu: aba de 12 lados tirada da borda verdadeira (o dente da direita fica), copa redonda
    v = l.P[np.unique(l.F[l.L == 17])] * 100
    d = v - (0, 0, 6)
    ang, r = np.degrees(np.arctan2(d[:, 0], d[:, 2])) % 360, np.hypot(d[:, 0], d[:, 2])
    borda = []
    for a in np.arange(12) * 30:
        perto = np.flatnonzero(np.abs((ang - a + 180) % 360 - 180) < 16)
        m = perto[r[perto].argmax()]
        borda.append(((np.sin(np.radians(a)) * r[m]), v[m, 1], 6 + np.cos(np.radians(a)) * r[m]))
    a12 = np.arange(12) * 30
    copa = [of.anel([17], (0, y, 6), (0, 1, -.1), Z, a12, 12.6, f, 10) for y, f in ((178.2, 1.0), (185.2, 1.02))]
    of.tubo("chapeu", [17], [np.array(borda) / 100, *copa, [(0, 1.866, .06)]], vinco=50, costura=6)
    # forcado: cabo grosso e três dentes
    of.tubo("cabo", [1], [of.poligono((x, y, z), Z, Y, 5, r) for x, y, z, r in ((-76.9, 145.1, -40.6, 1.9), (-78.2, 145.1, 40, 1.95), (-77.2, 144.9, 95, 1.9))], topo=True)
    for i, c in enumerate((((-76, 145.2, 93), (-69.9, 146.2, 106), (-65.8, 148.2, 116), (-63.6, 151.6, 125.5)), ((-77.4, 145.2, 93), (-77.4, 146, 106), (-77.1, 148, 116), (-76.5, 151.5, 128)),
                           ((-78.4, 145.2, 93), (-82.8, 146.1, 106), (-87.3, 148.2, 116), (-90, 151.6, 125.5)))):
        c = np.array(c, float)
        of.tubo(f"dente{i}", [1], [of.poligono(p, c[min(q + 1, 3)] - c[max(q - 1, 0)], Y, 3, r) for q, (p, r) in enumerate(zip(c[:3], (1.7, 1.65, 1.45)))] + [[c[3] / 100]])


FIGURAS = {"arqueira": ("sancha-rodrigues", arqueira, "4985-851146"), "malhador": ("pero-anes", malhador, "4983-712561"), "pastor": ("afonso-pires", pastor, "4983-709400"),
           "forcado": ("martim-peres", forcado, "4983-844142")}


def impressao(l):
    return f"{len(l.F)}-{int(np.abs(np.round(l.P, 4)).sum() * 100)}"


def conferir(quais):
    """Mede cada horda e compara esqueleto e ações com o leve, valor a valor. Tudo o que não for zero é erro."""
    mau = 0
    for q in quais:
        slug = FIGURAS[q][0]
        f = [AQUI.parent / slug / f"{slug}_{v}.glb" for v in ("leve", "horda")]
        a, b = map(Leve, f)
        dif = 0
        limpo = lambda j: json.dumps([j["nodes"], j["scenes"], [{k: v for k, v in s.items() if k != "inverseBindMatrices"} for s in j["skins"]],
                                      [(x["name"], x["channels"], [s.get("interpolation") for s in x["samplers"]]) for x in j["animations"]]])
        dif += limpo(a.j) != limpo(b.j)
        dif += not np.array_equal(a.inv, b.inv)
        for x, y in zip(a.j["animations"], b.j["animations"]):
            for s, r in zip(x["samplers"], y["samplers"]):
                for k in ("input", "output"):
                    dif += not np.array_equal(acessor(a.j, a.b, s[k]), acessor(b.j, b.b, r[k]))
        n = (b.W > 0).sum(1).max()
        soma = np.abs(b.W.sum(1) - 1).max()
        # aresta que mais estica face ao descanso, em todos os quadros de todas as ações (sem o que o jogo esconde por escala)
        rot, G = b.globais()
        A = np.unique(np.sort(np.r_[b.F[:, :2], b.F[:, 1:]], 1), axis=0)
        L0 = np.linalg.norm(b.P[A[:, 0]] - b.P[A[:, 1]], axis=1)
        pior = np.zeros(len(A)); onde = np.zeros(len(A), int)
        for t in range(len(G)):
            M = np.einsum("vk,vkab->vab", b.W, G[t][b.J])
            V = np.einsum("vab,vb->va", M, np.c_[b.P, np.ones(len(b.P))])
            e = np.linalg.norm(V[A[:, 0]] - V[A[:, 1]], axis=1)
            r = np.where(L0 > .01, np.maximum(e - L0, 0), 0)
            onde = np.where(r > pior, t, onde); pior = np.maximum(pior, r)
        im = [i["name"] for i in b.j["images"]]
        ok = len(b.F) <= 1500 and len(b.P) <= 2300 and n <= 2 and soma < 1e-5 and not dif and len(b.j["meshes"]) == len(b.j["materials"]) == 1
        mau += not ok
        print(f"{slug}: {len(b.F)} triângulos, {len(b.P)} vértices, {n} ossos por vértice (soma ±{soma:.0e}), "
              f"{f[1].stat().st_size / 1024:.0f} KB (leve {len(a.F)} / {len(a.P)} / {f[0].stat().st_size / 1024:.0f} KB), "
              f"{len(b.j['animations'])} ações, {len(b.ossos)} ossos, {len(im)} imagens de {b.im['cor'].shape[0]}, diferenças de esqueleto e ações: {dif} -> {'certo' if ok else 'ERRADO'}")
        for i in np.argsort(-pior)[:6]:
            o = b.ossos[b.J[A[i, 0], 0]], b.ossos[b.J[A[i, 1], 0]]
            ac, s = rot[onde[i]]
            print(f"    estica {1000 * pior[i]:4.0f} mm sobre {1000 * L0[i]:4.0f}  {ac} q{s * 30 + 1:.0f}  {o[0]}-{o[1]}  em {np.round(100 * b.P[A[i, 0]]).astype(int)}")
    return mau


def main():
    qual = sys.argv[1]
    if qual == "conferir":
        sys.exit(conferir([q for q, (s, *_) in FIGURAS.items() if (AQUI.parent / s / f"{s}_horda.glb").exists()]))
    slug, faz, marca = FIGURAS[qual]
    pasta = AQUI.parent / slug
    l = Leve(pasta / f"{slug}_leve.glb")
    if marca and impressao(l) != marca:
        sys.exit(f"o leve de {slug} mudou ({impressao(l)}): reveja os números das peças em horda.py")
    of = Oficina(l)
    faz(of)
    im = fechar(l, of, pasta / f"{slug}_horda.glb", slug, repouso=pathlib.Path(sys.argv[2]) / f"{slug}_repouso.glb" if len(sys.argv) > 2 else None)
    if len(sys.argv) > 2:
        for k, v in im.items():
            Image.fromarray((v * 255).astype(np.uint8)).save(pathlib.Path(sys.argv[2]) / f"{slug}_{k}.png")


if __name__ == "__main__":
    main()
