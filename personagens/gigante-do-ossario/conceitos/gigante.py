"""Concept art do Gigante do Ossário: três propostas de forma. Só desenho: nada daqui vai para o jogo.

  python3 gigante.py --trab <rascunho> [--prop 1 2 3] [--so apresenta frente jogo silhueta folha] [--amostras 96] [--escala 1]

Medidas em metros; frente = -Y, esquerda dele = +X. Os ossos vêm de ossada.py; luz, materiais e câmeras, de cena.py.
"""
import argparse
import math
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import coisas as T  # noqa: E402
import ossada as S  # noqa: E402
from ossada import base, euler, giro, unit  # noqa: E402

A = lambda *p: np.array(p, float)  # noqa: E731
X = A(1, 0, 0)


class Corpo:
    """Junta os ossos por material e guarda olhos, luzes e medidas."""

    def __init__(s):
        s.osso, s.velho, s.gente, s.chifre, s.olhos, s.extra = [], [], [], [], [], []
        s.luzes = []
        s.corpo_pernas = []                       # o que conta para os 2,2 m

    def mais(s, *oo, em="osso", tom=None, corpo=False):
        for o in oo:
            if tom is not None:
                o.tom = tom
            getattr(s, em).append(o)
            if corpo:
                s.corpo_pernas.append(o)
        return oo[0]


def lado_(p, lado):
    return p if lado > 0 else p.espelho()


def dobra(a, m, c, pref):
    """Direção para onde a junta do meio aponta."""
    a, m, c = map(np.asarray, (a, m, c))
    d = unit(c - a)
    v = m - a - d * ((m - a) @ d)
    n = np.linalg.norm(v)
    return unit(v + np.asarray(pref, float) * max(0, .06 - n))


def braco(g, o, c, w, sh, sf, lado, fino=1.15, pref=(0, 1, 0), em="osso", ponta=.22, largo=1.0, mao=None):
    """mao = (dedos, dorso): o rádio e a ulna torcem-se para o punho encaixar na mão, como num braço de verdade."""
    f = -dobra(o, c, w, pref)
    g.mais(S.encaixa(lado_(S.umero(), lado), o, c, f, sh, fino, ponta, None, largo), em=em)
    par = [S.encaixa(lado_(p, lado), c, w, f, sf, fino, ponta, None, 1 + (largo - 1) * .78) for p in (S.ulna(), S.radio())]
    if mao:
        c, w = np.asarray(c, float), np.asarray(w, float)
        L = np.linalg.norm(w - c)
        e = (w - c) / L
        z, d = unit(mao[0]), np.asarray(mao[1], float)
        x = np.cross(-unit(d - z * (d @ z)), z) * (1 if lado > 0 else -1)              # lado do polegar
        a, b = unit(f - e * (f @ e)), unit(x - e * (x @ e))
        ang = np.clip(math.atan2(np.cross(a, b) @ e, a @ b), -2.1, 2.1)
        for o in par:
            q = o.V - c
            h = q @ e
            t = S.liso(.12, .92, h / L) * ang
            r = q - h[:, None] * e
            o.V = c + h[:, None] * e + r * np.cos(t)[:, None] + np.cross(e, r) * np.sin(t)[:, None]
    g.mais(*par, em=em)


def perna(g, h, k, t, s, lado, fino=1.15, sp=None, giro_pe=0, incl=0, corpo=True, em="osso", ponta=.20, largo=1.0):
    f = dobra(h, k, t, (0, -1, 0))
    st = s if np.ndim(s) == 0 else s[1]
    sf = s if np.ndim(s) == 0 else s[0]
    g.mais(S.encaixa(lado_(S.femur(), lado), h, k, f, sf, fino, ponta, None, largo), corpo=corpo, em=em)
    for p, lg in ((S.tibia(), largo), (S.fibula(), largo), (S.patela(), 1 + (largo - 1) * .25)):
        g.mais(S.encaixa(lado_(p, lado), k, t, f, st, fino, ponta, None, lg), corpo=corpo, em=em)
    g.mais(S.poe(lado_(S.pe_bruto(), lado), t, euler(z=giro_pe) @ euler(x=incl), sp or st), corpo=corpo, em=em)


def coluna(g, pts, n, s, esp, inc, lat, em="osso", corpo=True, t0=0, t1=1, gume=1.0, torce=0):
    """n vértebras pela curva; esp/inc/lat = listas (interpoladas) da base ao alto. Devolve pontos e eixos."""
    c = S.curva(np.asarray(pts, float) * 1000, 4) / 1000
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    L /= L[-1]
    out = []
    for i in range(n):
        u = t0 + (t1 - t0) * (i + .5) / n
        p = np.array([np.interp(u, L, c[:, k]) for k in range(3)])
        d = unit(np.array([np.interp(min(u + .02, 1), L, c[:, k]) - np.interp(max(u - .02, 0), L, c[:, k]) for k in range(3)]))
        x = unit(X - d * (X @ d))
        R = np.stack([x, np.cross(d, x), d], 1) @ euler(z=torce * (1 if i % 2 else -1) * (.7 + .3 * math.sin(i * 5.1)))
        v = lambda q: float(np.interp(u, np.linspace(0, 1, len(q)), q)) if np.ndim(q) else q  # noqa: E731
        e, a, l = round(v(esp) / 5) * 5, round(v(inc) / 5) * 5, round(v(lat) / 2) * 2
        g.mais(S.poe(S.vertebra(int(e), int(a), int(l), gume), p, R, v(s)), corpo=corpo, em=em)
        out.append((p, R))
    return out


def solta(R, c, s, p):
    """Ponto do descanso (mm) -> mundo."""
    return np.asarray(c, float) + np.asarray(R) @ (np.asarray(p, float) * s / 1000)


def olho(g, p, r, frente):
    g.olhos.append((np.asarray(p, float), r, unit(frente)))


def poe_coisa(g, nome, mat, *malhas, atrib=None):
    V, F = T.junta(*malhas) if len(malhas) > 1 else malhas[0]
    g.extra.append((nome, V, F, mat, atrib))


def mao_no_chao(w, *a, fundo=.02, **k):
    """Baixa ou sobe o punho até os dedos tocarem o chão."""
    w = np.array(w, float)
    for _ in range(2):
        m, p = S.mao(w, *a, **k)
        w[2] -= min(o.V[:, 2].min() for o in m) + fundo
    return w, *S.mao(w, *a, **k)


# ==========================================================================
# 1. Colosso de costelas
# ==========================================================================
def presas(R, c, s, boca, avanca, lista):
    """Presas por varredura: (x, y, z, comprimento com sinal, raio, para fora). As de baixo abrem com a boca."""
    out = []
    for x, y, z, L, r, f in lista:
        for l in (1, -1):
            p = A(l * x, y, z)
            q = [p - A(0, -4, .3 * L), p + A(l * f * .5, -3, L * .45), p + A(l * f, 1, L)]
            if L > 0:
                q = [giro(X, boca) @ (k - S.EIXO_MAND) + S.EIXO_MAND + A(0, -avanca, 0) for k in q]
            e = np.array([r * .9, r, r * .8, r * .12]) * s / 1000
            o = S.varre([solta(R, c, s, k) for k in q], e, e * 1.1, R[:, 0], 24, rug=.03, quina=2.0)
            o.dente = np.full(len(o.V), .9)
            out.append(o)
    return out


def carranca(p, k=1.0):
    """Arcada de quem não perdoa: avança, desce no meio e sobe nas pontas."""
    x, y, z = p.V.T
    cr = S.gauss(z + 13, 13) * np.clip(-(y + 45) / 30, 0, 1)
    V = np.stack([x, y - 9 * k * cr, z + k * cr * (-9 * np.clip(1 - np.abs(x) / 30, 0, 1) + 5 * np.clip((np.abs(x) - 28) / 20, 0, 1))], 1)
    return S.Peca(V, p.F, dente=p.dente)


def miolo(g, R, c, s, bolas):
    """Escuro no fundo da boca e atrás dos olhos (terra seca), para não se ver o outro lado."""
    B = [(*solta(R, c, s, p[:3]), p[3] * s / 1000) for p in bolas]
    poe_coisa(g, "miolo", "terra", T.torrao(B, 9, 12))


def proposta_1():
    g = Corpo()
    pb, Rb, sb = A(0, .46, 1.22), euler(x=22), 3.0
    g.mais(S.poe(S.bacia(), pb, Rb, sb), corpo=True)
    quadril = lambda l: solta(Rb, pb, sb, S.J["quadril"] * A(l, 1, 1) - A(0, 0, 890))  # noqa: E731
    L_ = 1.62
    perna(g, quadril(1), A(.72, -.28, .86), A(.70, .02, .232), (2.75, 2.8), 1, 1.15, 3.5, 14, largo=L_)
    perna(g, quadril(-1), A(-.72, .04, .82), A(-.76, .48, .232), (2.75, 2.8), -1, 1.15, 3.5, -22, largo=L_)
    # espinha: sobe pelas costas, faz a corcova e desce para a cabeça
    esp = [A(0, .62, 1.38), A(0, .80, 1.72), A(0, .80, 2.18), A(0, .56, 2.66), A(0, .16, 2.98), A(0, -.28, 3.06), A(0, -.66, 2.96)]
    vs = coluna(g, esp, 12, [6.4, 7.0, 7.4, 7.0, 5.4], [30, 35, 40, 45, 40, 30, 20], [15, 25, 30, 25, 20, 10, 0], [24, 20, 18, 20, 22, 16], gume=1.4)
    # jaula: seis pares largos, abertos na frente, com as pontas a fechar para dentro
    tab = [(3, .74, 1.06, 46, .36, 1.40), (4, .88, 1.28, 41, .46, 1.55), (5, .97, 1.44, 35, .55, 1.65), (6, .98, 1.50, 28, .56, 1.65), (7, .90, 1.42, 20, .50, 1.5), (8, .78, .98, 11, .40, 1.35)]
    for n, (iv, W, D, qd, fe, gr) in enumerate(tab):
        p, R = vs[iv]
        a = math.radians(qd)
        f = A(0, -math.cos(a), -math.sin(a))
        up = -np.cross(X, f)
        for l in (1, -1):
            u = X * l
            k = 1 + .03 * math.sin(n * 2.3 + l)
            pts = [p + u * .10 + A(0, .02, 0), p + u * W * .48 - f * .13, p + u * W * .86 + f * .12 * D, p + u * W * k + f * .42 * D, p + u * W * .95 * k + f * .72 * D,
                   p + u * W * (1 - fe * .50) + f * .98 * D, p + u * W * (1 - fe) + f * 1.06 * D * k]
            g.mais(S.varre(pts, A(.050, .062, .066, .064, .062, .046, .010) * gr, A(.038, .036, .034, .033, .034, .030, .008) * gr, up, 40, sem=n * 2 + l, sulco=.18, rug=.05), corpo=True)
    # ombros: omoplata como pedra de moinho, clavícula grossa
    om = {1: A(1.18, -.14, 2.62), -1: A(-1.18, -.14, 2.68)}
    for l in (1, -1):
        g.mais(S.poe(lado_(S.escapula(), l), om[l] - A(.12 * l, 0, 0), euler(z=-24 * l) @ euler(x=20) @ euler(y=10 * l), A(6.4, 7.6, 6.4)))
        g.mais(S.varre([A(.14 * l, -.62, 2.60), A(.48 * l, -.74, 2.66), A(.88 * l, -.50, 2.84), A(1.16 * l, -.16, 2.98)], A(.12, .085, .095, .125), A(.09, .075, .078, .09), (0, 0, 1), 36, sem=l + 5, rug=.06))
    # braço esquerdo cravado no chão; direito erguido, garra aberta
    w, m, _ = mao_no_chao(A(1.46, -.46, .98), A(-.10, -.48, -.86), A(.12, -.84, .48), .55, (8, 26, 20), 2.7, (30, 18, 20), 1)
    braco(g, om[1], A(1.70, .18, 1.76), w, 5.0, 4.7, 1, 1.12, largo=1.62, mao=(A(-.10, -.48, -.86), A(.12, -.84, .48)))
    g.punho_e = w
    g.mais(*m)
    c, w = A(-1.84, -.30, 1.88), A(-1.78, -1.06, 2.42)
    braco(g, om[-1], c, w, 5.0, 4.7, -1, 1.12, pref=(0, .5, -1), largo=1.62, mao=(A(.10, -.66, .74), A(-.25, .70, .66)))
    m, _ = S.mao(w, A(.10, -.66, .74), A(-.25, .70, .66), .55, (16, 34, 30), 1.7, (30, 22, 25), -1)
    g.mais(*m)
    # cabeça baixa entre os ombros
    a, b = S.cranio_colosso()
    boca, av = 21, 0
    b = S.abre_boca(b, boca, av)
    ch, Rh, sh = A(0, -1.10, 2.88), euler(z=12) @ euler(x=-13) @ euler(y=-5), 3.95
    g.mais(S.poe(a, ch, Rh, sh, (0, 0, 0)), S.poe(b, ch, Rh, sh, (0, 0, 0)), tom=.0)
    g.mais(*presas(Rh, ch, sh, boca, av, [(25, -104, -118, 46, 10, 7), (24, -107, -98, -20, 7.5, 0)]), tom=.1)
    miolo(g, Rh, ch, sh, [(0, -62, -98, 26), (0, -20, -96, 32), (24, -26, -34, 24), (-24, -26, -34, 24), (0, 0, -20, 34)])
    for l in (1, -1):
        olho(g, solta(Rh, ch, sh, (l * 33, -76, -39)), .027, Rh @ A(l * .1, -1, .05))
    # a cova que ele traz nas costas: terra e raízes
    rg = np.random.default_rng(3)
    B = [(rg.normal(0, .20), y + rg.normal(0, .05), z + rg.normal(0, .04), rg.uniform(.13, .21)) for y, z in ((.72, 1.75), (.74, 2.02), (.70, 2.28), (.58, 2.52), (.38, 2.72), (.14, 2.88), (-.10, 2.94), (-.32, 2.96)) for _ in range(3)]
    poe_coisa(g, "terra", "terra", T.torrao(B, 1))
    R_ = []
    for i in range(26):
        x, y, z, r = B[rg.integers(len(B))]
        l = 1 if i % 2 else -1
        R_.append(T.raiz((x, y, z), (x + l * rg.uniform(.15, .75), y - rg.uniform(-.1, .5), z - rg.uniform(.25, .85)), rg.uniform(.012, .026), i))
    poe_coisa(g, "raizes", "raiz", *R_)
    # grilhões arrebentados
    f_ = []
    for l, (cc, ww, comp) in {1: (A(1.70, .18, 1.76), None, 9), -1: (A(-1.84, -.30, 1.88), w, 6)}.items():
        ww = g.punho_e if ww is None else ww
        d = unit(ww - cc)
        q = ww - d * .22
        f_.append(T.algema(q, d, .225, .20, .030, 1.0))
        o = q + A(.10 * l, .10, -.24)
        if l > 0:
            P = [q + A(.23, .04, -.02), A(o[0] + .24, o[1] + .05, .45), A(o[0] + .30, o[1] + .10, .06), A(o[0] + .42, o[1] + .42, .035), A(o[0] + .25, o[1] + .80, .035)]
        else:
            P = [q + A(-.02, .02, -.25), q + A(-.03, .02, -.60), q + A(-.02, .03, -1.0)]
        f_.append(T.corrente(P, .19, .021))
    poe_coisa(g, "ferro", "ferro", *f_)
    # a alma presa
    g.alma = (A(0, -.02, 2.02), A(.36, .40, .46))
    poe_coisa(g, "alma", "luz", T.alma(*g.alma, 2))
    g.luzes = [(g.alma[0], 62, .22), (g.alma[0] + A(0, -.50, -.30), 14, .12)]
    return g


# ==========================================================================
# 2. Besta de ossos
# ==========================================================================
def proposta_2():
    g = Corpo()
    pb, Rb, sb = A(0, 1.14, 1.10), euler(x=52), 2.9
    g.mais(S.poe(S.bacia(), pb, Rb, sb), corpo=True)
    quadril = lambda l: solta(Rb, pb, sb, S.J["quadril"] * A(l, 1, 1) - A(0, 0, 890))  # noqa: E731
    perna(g, quadril(1), A(.68, .54, .82), A(.66, .92, .22), (2.45, 2.6), 1, 1.12, 3.35, 12, largo=1.6)
    perna(g, quadril(-1), A(-.70, .72, .82), A(-.74, 1.18, .22), (2.45, 2.6), -1, 1.12, 3.35, -16, largo=1.6)
    esp = [A(0, 1.28, 1.26), A(0, 1.00, 1.60), A(0, .62, 1.98), A(0, .18, 2.30), A(0, -.28, 2.42), A(0, -.68, 2.30), A(0, -.98, 2.06)]
    vs = coluna(g, esp, 12, [5.6, 6.2, 6.8, 6.8, 5.8], [30, 40, 65, 105, 140, 155, 145, 90, 45], [20, 20, 20, 15, 15, 20, 20, 10], [22, 20, 18, 18, 20, 20], gume=1.6, torce=24)
    # peito fundo de touro, fechado embaixo
    tab = [(3, .66, .78, 30, .30), (4, .80, 1.00, 24, .20), (5, .89, 1.20, 17, .12), (6, .90, 1.28, 10, .08), (7, .82, 1.24, 2, .08), (8, .66, 1.06, -7, .12)]
    for n, (iv, W, D, inc, fim) in enumerate(tab):
        p, R = vs[iv]
        a = math.radians(inc)
        f = A(0, -math.sin(a), -math.cos(a))
        up = np.cross(X, f)
        for l in (1, -1):
            u = X * l
            pts = [p + u * .10, p + u * W * .55 - f * .06, p + u * W * .93 + f * .16 * D, p + u * W + f * .45 * D, p + u * W * .86 + f * .75 * D, p + u * W * .50 + f * .96 * D, p + u * fim + f * 1.02 * D]
            g.mais(S.varre(pts, A(.066, .094, .108, .108, .100, .080, .05), A(.050, .048, .046, .046, .048, .048, .034), up, 40, sem=n * 2 + l + 30, sulco=.18, rug=.05), corpo=True)
    om = {1: A(1.04, -.62, 1.98), -1: A(-1.06, -.76, 2.02)}
    for l in (1, -1):
        d = unit(A(-.66 * l, .46, .62))                                               # do encaixe para a beira de dentro
        fora = unit(A(.86 * l, .20, .46) - d * (A(.86 * l, .20, .46) @ d))
        x_ = -d * l
        z_ = np.cross(x_, fora)
        z_ = z_ if z_[1] < 0 else -z_
        Rs = np.stack([x_, fora, z_], 1)
        if np.linalg.det(Rs) < 0:
            Rs[:, 2] *= -1
        g.mais(S.poe(lado_(S.escapula(True), l), om[l], Rs, A(6.2, 9, 6.2)))
    for l, c, w, d_, n_ in ((1, A(1.46, -.14, 1.32), A(1.28, -.42, .66), A(-.08, -.80, -.60), A(.05, -.60, .80)), (-1, A(-1.52, -.42, 1.36), A(-1.34, -.96, .66), A(.08, -.80, -.60), A(-.05, -.60, .80))):
        w, m, _ = mao_no_chao(w, d_, n_, .60, (82, 92, 60), .9, (38, 48, 45), l, garra=.7)
        braco(g, om[l], c, w, 4.0, 3.9, l, 1.12, largo=1.72, mao=(d_, n_))
        g.mais(*m)
    # cabeça de auroque, testa baixa, virada para quem olha
    a, b = S.cranio_boi()
    ch, Rh, sh = A(.04, -1.40, 2.06), euler(z=27) @ euler(x=30) @ euler(y=8), 2.6
    eixo = A(0, 58, -34)
    for q in (a, b):                                                              # mais largo e mais curto que um boi
        q.V = q.V * A(1.22, .94, 1.08)
    V = (b.V - eixo) @ giro(X, 17).T + eixo
    g.mais(S.poe(a, ch, Rh, sh, (0, 0, 0)), S.poe(S.Peca(V, b.F, dente=b.dente), ch, Rh, sh, (0, 0, 0)), tom=.0)
    for l in (1, -1):
        q = [(112, 100, 42), (215, 128, 24), (335, 112, 28), (440, 50, 96), (488, -40, 210), (452, -120, 340)]
        o = S.varre([solta(Rh, ch, sh, A(x * l, y, z)) for x, y, z in q], A(.128, .124, .108, .084, .052, .006), A(.116, .112, .098, .078, .048, .006), Rh[:, 2], 48, sem=l + 9, rug=.05, quina=2.1, aneis=.03)
        g.mais(o, em="chifre", tom=.2)
        olho(g, solta(Rh, ch, sh, (l * 88, -38, 24)), .036, Rh @ unit(A(l * .60, -.55, .58)))
    # argola de ferro na venta e o que sobrou da corrente
    nz = solta(Rh, ch, sh, (0, -322, -92))
    t = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    aro = nz + .15 * (np.cos(t)[:, None] * Rh[:, 0] + (np.sin(t)[:, None] - .75) * unit(Rh[:, 2] * .9 + Rh[:, 1] * .1))
    k = nz - Rh[:, 2] * .15 * 1.75
    ferro = [T.anel(aro, .020, 14), T.corrente([k, k + A(.03, .02, -.25), k + A(.02, .0, -.55)], .18, .020)]
    poe_coisa(g, "ferro", "ferro", *ferro)
    # corda de carga à volta do pescoço e do peito
    p0, p1 = vs[9][0], vs[10][0]
    lac = [T.voltas(p0 + A(0, .06, .02), p1 + A(0, .02, .02), .30, .036, 4, 2, (1.0, 1.0))]
    o = p1 + A(.10, -.02, -.30)
    lac += [T.corda([o, o + A(.05, -.02, -.35), o + A(.0, .03, -.72)], .032), T.corda([o + A(-.14, 0, 0), o + A(-.18, .02, -.25), o + A(-.15, .05, -.46)], .032)]
    poe_coisa(g, "corda", "corda", *lac)
    # terra nas costelas e na nuca
    rg = np.random.default_rng(8)
    B = [(rg.normal(0, .13), p[1] + rg.normal(0, .05), p[2] - .10 + rg.normal(0, .04), rg.uniform(.10, .17)) for p, _ in vs[2:9] for _ in range(3)]
    poe_coisa(g, "terra", "terra", T.torrao(B, 5))
    R_ = [T.raiz(B[i % len(B)][:3], A(*B[i % len(B)][:3]) + A(rg.uniform(-.6, .6), rg.uniform(-.2, .2), -rg.uniform(.2, .6)), rg.uniform(.010, .020), 50 + i) for i in range(14)]
    poe_coisa(g, "raizes", "raiz", *R_)
    # mortalha caída na garupa
    m, n = 74, 70
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m))
    P0 = np.stack([u * 1.15, .30 + v * 1.55, 2.62 - v * .95 + .0 * u], -1)
    P0[..., 2] -= .10 * np.abs(u)
    caps = [(vs[i][0], vs[i + 1][0], .20) for i in range(0, 8)] + [(vs[i][0], vs[i][0] + vs[i][1][:, 1] * .36, .10) for i in range(0, 6)]
    caps += [(pb + A(-.36, .12, .14), pb + A(.36, .12, .14), .22), (quadril(1), A(.68, .54, .82), .17), (quadril(-1), A(-.70, .72, .82), .17)]
    for iv, W, D, inc, fim in tab[:3]:
        p, _ = vs[iv]
        f = A(0, -math.sin(math.radians(inc)), -math.cos(math.radians(inc)))
        for l in (1, -1):
            q = [p, p + X * l * W * .55, p + X * l * W * .95 + f * .2 * D, p + X * l * W + f * .5 * D]
            caps += [(q[i], q[i + 1], .10) for i in range(3)]
    G = T.cair(P0, np.zeros((m, n)), T.colisor(caps), 60, dobra=.4)
    tela = np.stack([(u + 1) * 1.15, v * 1.55], -1)
    fora_ = np.minimum((1 - np.abs(u)) * 1.15 - T.barra(v, 4, .34, 7, 4), np.minimum(v, 1 - v) * 1.55 - T.barra((u + 1) / 2, 6, .40, 8, 5))
    V, F, at = T.tecido(G, tela, fora_)
    poe_coisa(g, "mortalha", "mortalha", (V, F), atrib=at)
    gl = solta(Rh, ch, sh, (0, 60, -60))
    g.luzes = [(gl, 26, .10)]
    return g


# ==========================================================================
# 3. Rei dos mortos
# ==========================================================================
def proposta_3():
    g = Corpo()
    pb, Rb, sb = A(0, .06, 1.72), euler(x=4) @ euler(y=-3), 2.7
    g.mais(S.poe(S.bacia(), pb, Rb, sb), corpo=True)
    quadril = lambda l: solta(Rb, pb, sb, S.J["quadril"] * A(l, 1, 1) - A(0, 0, 890))  # noqa: E731
    jo = {1: A(.44, -.34, .98), -1: A(-.50, -.08, .97)}
    to = {1: A(.50, -.22, .211), -1: A(-.60, .34, .211)}
    for l, yaw in ((1, 10), (-1, -20)):
        perna(g, quadril(l), jo[l], to[l], (2.6, 2.6), l, 1.12, 3.4, yaw, largo=1.5)
    esp = [A(0, .18, 1.90), A(0, .10, 2.10), A(0, .22, 2.38), A(0, .26, 2.66), A(0, .10, 2.90), A(0, .0, 3.04)]
    vs = coluna(g, esp, 9, [5.0, 4.8, 4.6, 3.8, 3.0], [40, 45, 45, 40, 30], [15, 30, 35, 30, 20], [24, 20, 18, 18])
    tab = [(2, .50, .64, 26), (3, .58, .74, 22), (4, .60, .78, 18), (5, .56, .74, 12), (6, .44, .60, 6)]
    for n, (iv, W, D, qd) in enumerate(tab):
        p, R = vs[iv]
        a = math.radians(qd)
        f = A(0, -math.cos(a), -math.sin(a))
        up = -np.cross(X, f)
        for l in (1, -1):
            u = X * l
            pts = [p + u * .08, p + u * W * .5 - f * .07, p + u * W * .9 + f * .14 * D, p + u * W + f * .45 * D, p + u * W * .85 + f * .76 * D, p + u * W * .45 + f * .98 * D, p + u * .06 + f * 1.0 * D]
            g.mais(S.varre(pts, A(.050, .070, .076, .074, .070, .060, .050), A(.040, .038, .036, .036, .037, .037, .032), up, 36, sem=n * 2 + l + 60, sulco=.18, rug=.05), corpo=True)
    g.mais(S.varre([A(0, -.50, 2.62), A(0, -.60, 2.42), A(0, -.60, 2.20), A(0, -.56, 1.98)], A(.13, .095, .085, .03), A(.045, .04, .036, .02), X, 32, sem=77, rug=.06), corpo=True)
    om = {1: A(.94, .06, 2.62), -1: A(-.94, .0, 2.66)}
    for l in (1, -1):
        g.mais(S.poe(lado_(S.escapula(), l), om[l] - A(.09 * l, 0, 0), euler(z=-22 * l) @ euler(x=6), 4.8))
        g.mais(S.varre([A(.06 * l, -.46, 2.62), A(.34 * l, -.46, 2.70), A(.66 * l, -.20, 2.78), A(.92 * l, .02, 2.86)], A(.085, .060, .066, .085), A(.065, .054, .054, .066), (0, 0, 1), 32, sem=l + 70, rug=.05))
    co, pu = {1: A(1.48, .16, 1.78), -1: A(-1.42, -.06, 1.80)}, {1: A(1.56, -.36, 1.12), -1: A(-1.80, -.72, 2.14)}
    pose = {1: (A(.0, -.30, -1), A(.9, -.35, .1)), -1: (A(-.30, -.85, .42), A(-.30, .35, -.95))}
    for l in (1, -1):
        braco(g, om[l], co[l], pu[l], 4.2, 4.0, l, 1.12, largo=1.62, mao=pose[l])
    m, _ = S.mao(pu[1], A(.0, -.30, -1), A(.9, -.35, .1), .52, (72, 85, 55), 1.0, (25, 40, 35), 1, garra=.8)
    g.mais(*m)
    m, _ = S.mao(pu[-1], A(-.30, -.85, .42), A(-.30, .35, -.95), .52, (18, 34, 32), 1.5, (30, 20, 22), -1)
    g.mais(*m)
    # cabeça
    a, b = S.cranio()
    a = carranca(a, .9)
    b = S.abre_boca(b, 11)
    ch, Rh, sh = A(0, -.20, 3.16), euler(z=10) @ euler(x=-6), 3.0
    g.mais(S.poe(a, ch, Rh, sh, (0, 0, 0)), S.poe(b, ch, Rh, sh, (0, 0, 0)), tom=.0)
    miolo(g, Rh, ch, sh, [(0, -48, -100, 22), (22, -30, -36, 20), (-22, -30, -36, 20), (0, -10, -30, 34)])
    for l in (1, -1):
        olho(g, solta(Rh, ch, sh, (l * 28, -70, -37)), .021, Rh @ A(l * .1, -1, .1))
    # coroa: aro de ferro e nove costelas em leque
    t = np.linspace(0, 2 * math.pi, 72, endpoint=False)
    aro = lambda q, k=1.0, z=20: solta(Rh, ch, sh, (73 * k * math.sin(q), 8 + 92 * k * -math.cos(q), z + 12 * -math.cos(q)))  # noqa: E731
    V = []
    for q in t:
        a0, a1 = aro(q, 1.0, 6), aro(q, 1.02, 34)
        n_ = unit(aro(q, 1.2) - aro(q, 1.0))
        V.append([a0, a0 + n_ * .024, (a0 + a1) / 2 + n_ * .018, a1 + n_ * .024, a1])
    V = np.array(V)
    M, N = V.shape[:2]
    i, j = np.meshgrid(np.arange(M), np.arange(N), indexing="ij")
    a, b, c, d = i * N + j, i * N + (j + 1) % N, ((i + 1) % M) * N + (j + 1) % N, ((i + 1) % M) * N + j
    ferro = [(V.reshape(-1, 3), np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)]))]
    for k in range(-4, 5):
        q = math.radians(180 + k * 26)
        alt = .56 - .045 * abs(k) - (.06 if k % 2 else 0)
        p0 = aro(q, 1.05, 4)
        fo = unit((aro(q, 1.3) - aro(q, 1.0)) * A(1, .55, 0))
        up = Rh @ A(0, .10, 1)
        pts = [p0, p0 + up * alt * .35 + fo * .10, p0 + up * alt * .72 + fo * (.20 + .02 * abs(k)), p0 + up * alt + fo * (.17 + .02 * abs(k))]
        g.mais(S.varre(pts, A(.058, .064, .052, .012), A(.034, .032, .026, .010), np.cross(fo, up), 28, sem=k + 90, sulco=.15, rug=.05))
    poe_coisa(g, "ferro", "ferro", *ferro)
    # os mortos que o vestem
    def gente(tom, *a, **k):
        o, inf = S.morto(*a, **k)
        g.mais(*o, em="gente", tom=tom)
        return inf
    # um em cada ombro, deitado por cima, agarrado ao braço e à clavícula
    gente(.35, [A(.98, .46, 2.80), A(1.02, .28, 3.00), A(1.02, .04, 3.07), A(1.00, -.18, 2.98)], [A(0, -.3, -1), A(0, 0, -1), A(0, .1, -1), A(0, .3, -1)],
          {1: (A(1.20, -.16, 2.34), A(1, -.3, .2), A(-.5, -.1, -.85), A(.75, -.6, -.1), (25, 40, 35)), -1: (A(.56, -.42, 2.72), A(-.5, -.5, .7), A(-.75, -.2, -.6), A(-.3, -.8, .5), (30, 45, 35))},
          {1: (A(1.12, .62, 2.05), A(.6, .6, 0), A(.1, .5, -.9)), -1: (A(.62, .66, 2.12), A(-.3, 1, .3), A(-.1, .5, -.9))}, olhar=A(.25, -1, -.42), topo=A(.1, -.3, 1), h=1.15)
    gente(.55, [A(-1.00, .44, 2.84), A(-1.04, .24, 3.04), A(-1.04, .0, 3.10), A(-1.02, -.22, 3.00)], [A(0, -.3, -1), A(0, 0, -1), A(0, .1, -1), A(0, .3, -1)],
          {-1: (A(-1.24, -.24, 2.36), A(-1, -.3, .2), A(.5, -.1, -.85), A(-.75, -.6, -.1), (25, 40, 35)), 1: (A(-.58, -.44, 2.74), A(.5, -.5, .7), A(.75, -.2, -.6), A(.3, -.8, .5), (30, 45, 35))},
          {-1: (A(-1.12, .62, 2.08), A(-.6, .6, 0), A(-.1, .5, -.9)), 1: (A(-.62, .64, 2.16), A(.3, 1, .3), A(.1, .5, -.9))}, olhar=A(-.35, -1, -.35), topo=A(-.25, -.3, 1), h=1.15, boca=24)
    # um ajoelhado, abraçado à coxa da frente
    gente(.45, [A(.86, .30, .62), A(.90, .22, .86), A(.84, .06, 1.10), A(.74, -.06, 1.24)], [A(-.8, -.6, 0), A(-.8, -.6, 0), A(-.8, -.6, -.2), A(-.8, -.6, -.3)],
          {1: (A(.60, -.50, 1.16), A(.7, -.7, -.2), A(-.95, -.05, .15), A(.1, -1, .1), (20, 40, 35)), -1: (A(.22, .10, 1.30), A(-.2, .9, .2), A(-.6, -.75, .0), A(-.6, .6, .3), (25, 40, 35))},
          {1: (A(.92, .62, .20), A(.5, -1, .1), A(.2, .35, -1)), -1: (A(.58, .72, .20), A(-.3, -1, .2), A(-.1, .35, -1))}, olhar=A(.45, -1, .30), topo=A(-.35, .15, 1), h=1.15, boca=20)
    # um pendurado da cintura, do outro lado
    gente(.65, [A(-.86, .20, .98), A(-.88, .10, 1.24), A(-.82, .0, 1.48), A(-.74, -.10, 1.62)], [A(.7, -.6, 0), A(.7, -.6, 0), A(.8, -.6, -.1), A(.8, -.6, -.2)],
          {-1: (A(-.42, -.32, 1.86), A(-1, -.3, .2), A(.8, -.25, .5), A(-.2, -1, .3), (25, 45, 35)), 1: (A(-.24, .02, 1.42), A(.2, .8, -.3), A(.3, -.9, .0), A(-.5, .3, .8), (20, 40, 35))},
          {-1: (A(-.92, .42, .26), A(-.6, -1, 0), A(-.2, -.4, -1)), 1: (A(-.66, .52, .30), A(0, -1, .2), A(.1, -.3, -1))}, olhar=A(-.55, -1, -.10), topo=A(.25, 0, 1), h=1.15, boca=28)
    # corda da cintura
    cc = A(0, .02, 1.98)
    ang = np.linspace(0, 2 * math.pi, 48)
    lac = [T.corda([cc + A(math.cos(q) * (.47 + .01 * j), math.sin(q) * .36, -.055 * j - .10 * math.cos(q * 1 + .5) * .5 - .05 * max(0, -math.sin(q))) for q in ang], .034) for j in range(3)]
    lac += [T.corda([cc + A(.16, -.40, -.12), cc + A(.19, -.47, -.42), cc + A(.17, -.46, -.78)], .030), T.corda([cc + A(.10, -.40, -.12), cc + A(.08, -.48, -.35), cc + A(.10, -.47, -.60)], .030)]
    poe_coisa(g, "corda", "corda", *lac)
    # mortalha: capa rasgada que sai dos ombros e tira pesada na frente da cintura
    caps = [(A(-.20, -.46, 2.70), A(-.92, -.02, 2.86), .09), (om[-1] + A(-.06, .05, .12), om[1] + A(.06, .05, .12), .20), (A(0, .10, 2.55), A(0, -.05, 2.25), .56), (A(-.30, .10, 1.9), A(.30, .10, 1.9), .30)]
    caps += [(om[l], co[l], .20) for l in (1, -1)] + [(quadril(l), jo[l], .19) for l in (1, -1)] + [(jo[l], to[l], .17) for l in (1, -1)] + [(co[l], pu[l], .18) for l in (1, -1)]
    caps += [(A(.86, .30, .55), A(.80, .10, 1.2), .20), (A(-.86, .20, .98), A(-.80, .0, 1.55), .20), (A(.9, .62, .10), A(.9, .3, .5), .09), (A(-.9, .42, .3), A(-.88, .2, .9), .10)]
    caps += [(A(-1.0, .46, 2.80), A(-1.05, .64, 2.1), .12), (A(1.0, .46, 2.78), A(1.05, .64, 2.1), .12)]
    Vc, Fc = T.colisor(caps)
    Vc = np.vstack([Vc, [(-4, -4, .02), (4, -4, .02), (4, 4, .02), (-4, 4, .02)]])
    k = len(Vc) - 4
    Fc = np.vstack([Fc, [(k, k + 1, k + 2), (k, k + 2, k + 3)]])
    m, n = 104, 80
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m))
    # só num ombro: presa à frente do ombro direito, passa por trás da nuca e acaba no meio das costas
    topo = S.curva([(-.86, -.36, 2.90), (-1.08, -.16, 3.00), (-1.10, .10, 3.06), (-.74, .42, 2.90), (-.28, .54, 2.76), (.14, .54, 2.66), (.40, .46, 2.62)], .02)
    topo = np.stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(topo)), topo[:, q]) for q in range(3)], 1)
    topo[:, 1] += .035 * np.sin(np.arange(n) * .95)
    C_ = 2.95
    P0 = topo[None] + v[..., None] * C_ * np.stack([u * .10 - .02, .72 + 0 * u, -.62 + 0 * u], -1)
    presos = np.zeros((m, n))
    presos[0] = 1
    G = T.cair(P0, presos, (Vc, Fc), 80, dobra=.5, massa=.5)
    tela = np.stack([(u + 1) * 1.1, v * C_], -1)
    corte = 1.95 + .55 * S.liso(-.1, 1.0, u) - 1.05 * np.exp(-((u + .62) / .17) ** 2)   # curta, acima da cintura; só uma cauda estreita desce do lado direito
    viva = (1 - v) * C_ - corte - T.barra((u + 1) / 2, 12, .45, 11, 7, .02)
    viva = np.minimum(viva, (1 - np.abs(u)) * 1.1 + .05 - T.barra(v, 15, .20, 14, 3))
    viva = np.where(v < .05, np.maximum(viva, .3), viva)
    V, F, at = T.tecido(G, tela, viva)
    poe_coisa(g, "mortalha", "mortalha", (V, F), atrib=at)
    # a ponta que cai pela frente do mesmo ombro, por cima do peito
    m, n = 70, 40
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m))
    topo = np.stack([-1.02 + .76 * u, -.36 - .22 * np.sin(math.pi * u) - .02 * u, 2.99 - .16 * u], -1)[0]
    topo[:, 1] += .030 * np.sin(np.arange(n) * 1.15)
    P0 = topo[None] + v[..., None] * 1.45 * A(.05, -.80, -.55)
    presos = np.zeros((m, n))
    presos[0] = 1
    G = T.cair(P0, presos, (Vc, Fc), 70, dobra=.45, massa=.5)
    tela = np.stack([u * .85, v * 1.45], -1)
    viva = np.minimum((1 - v) * 1.45 - .10 - .45 * u - T.barra(u, 31, .50, 9, 5, .025), np.minimum(u, 1 - u) * .85 + .04 - T.barra(v, 33, .13, 10, 3))
    viva = np.where(v < .06, .4, viva)
    V, F, at = T.tecido(G, tela, viva)
    poe_coisa(g, "mortalha_ombro", "mortalha", (V, F), atrib=at)
    m, n = 60, 30
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m))
    q = u * .52 - .42                                          # tira estreita, puxada para o lado direito
    P0 = np.stack([np.sin(q) * .46 + v * 0, .02 - np.cos(q) * .42 + .018 * np.sin(np.arange(n) * 1.3)[None] - v * .85, 1.96 - .02 * np.abs(u) - v * .75], -1)
    presos = np.zeros((m, n))
    presos[0] = 1
    G = T.cair(P0, presos, (Vc, Fc), 70, dobra=.4)
    tela = np.stack([(u + 1) * .25, v * 1.15], -1)
    viva = np.minimum((1 - v) * 1.15 - .16 - T.barra((u + 1) / 2, 21, .42, 5, 4), (1 - np.abs(u)) * .25 + .03 - T.barra(v, 23, .07, 9, 2))
    viva = np.where(v < .06, .4, viva)
    V, F, at = T.tecido(G, tela, viva)
    poe_coisa(g, "mortalha_frente", "mortalha", (V, F), atrib=at)
    g.escala = .94
    return g


PROPOSTAS = {1: ("Colosso de costelas", proposta_1), 2: ("Besta de ossos", proposta_2), 3: ("Rei dos mortos", proposta_3)}


# ==========================================================================
# Na cena
# ==========================================================================
def montar(n):
    """Constrói a proposta e põe tudo no Blender. Devolve o Corpo e as medidas."""
    import cena as Z
    import bpy
    g = PROPOSTAS[n][1]()
    e = getattr(g, "escala", 1.0)
    if e != 1.0:
        for k in ("osso", "velho", "gente", "chifre"):
            for o in getattr(g, k):
                o.V = o.V * e
        g.extra = [(a, V * e, F, m, at) for a, V, F, m, at in g.extra]
        g.olhos = [(p * e, r * e, f) for p, r, f in g.olhos]
    for k, m in (("osso", "osso"), ("velho", "osso_velho"), ("gente", "osso_gente"), ("chifre", "chifre")):
        if getattr(g, k):
            Z.ossos("gig_" + k, getattr(g, k), m, n)
    for nome, V, F, mat, at in g.extra:
        Z.malha("gig_" + nome, V, F, mat, at)
    for p, r, f in g.olhos:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p, segments=24, ring_count=16)
        o = bpy.context.object
        o.name = "gig_olho"
        o.data.materials.append(bpy.data.materials["olho"])
        # o fogo do olho: brasa que lambe para cima e para trás
        V, F = T.tubo([p + A(0, 0, -r * .3), p + f * r * .7 + A(0, 0, r * .5), p + f * r * 1.0 + A(0, r * .5, r * 1.9), p + f * r * .6 + A(0, r * 1.6, r * 3.4), p + A(0, r * 3.0, r * 4.6)], [r * .8, r * .95, r * .62, r * .30, r * .03], 14, r * .15)
        Z.malha("gig_fogo", V, F, "olho")
        Z.luz("POINT", p + f * r * 1.5, None, .35, .02, Z.lin(Z.LUZ), "luz_olho")
    for p, w, r in g.luzes:
        Z.luz("POINT", p, None, w, r, Z.lin(Z.LUZ), "luz_alma")
    if hasattr(g, "alma"):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=g.alma[0], segments=24, ring_count=16)
        o = bpy.context.object
        o.name, o.scale = "gig_nevoa", g.alma[1] * 1.35
        o.data.materials.append(bpy.data.materials["alma"])
    V = np.vstack([o.V for k in ("osso", "velho", "gente", "chifre") for o in getattr(g, k)])
    C_ = np.vstack([o.V for o in g.corpo_pernas])
    g.medidas = dict(altura=float(V[:, 2].max()), largura=float(np.ptp(V[:, 0])), fundo=float(np.ptp(V[:, 1])), corpo_pernas=float(np.ptp(C_[:, 0])), chao=float(V[:, 2].min()))
    return g


# ==========================================================================
# Fotografias
# ==========================================================================
ESCALA = {  # quem está ao lado: (personagem, ação, quadro 0 a 1, lugar, giro)
    1: (("venancio-cardo", "summon", .45, (-1.98, -1.75, 0), 20), ("lacaio-do-ermo", "attack", .35, (2.12, -1.5, 0), 0)),
    2: (("venancio-cardo", "cast", .45, (-2.2, -1.35, 0), 24), ("lacaio-do-ermo", "walk-loop", .60, (2.05, -1.45, 0), -6)),
    3: (("venancio-cardo", "summon", .45, (-2.02, -1.5, 0), 18), ("lacaio-do-ermo", "walk-loop", .25, (2.1, -1.5, 0), -4))}
VISTA = {1: (30, 1.92), 2: (31, 1.85), 3: (28, 1.92)}                 # azimute da câmera, altura do alvo


def terreiro(Z, claro=1.0):
    """Chão de terra batida que se perde no escuro, com pedras e lascas de osso."""
    import campo as C
    n = 420
    r = np.linspace(0, 1, n) ** 1.7 * 26
    a = np.linspace(0, 2 * math.pi, 360, endpoint=False)
    P = np.stack([(r[:, None] * np.cos(a)).ravel(), (r[:, None] * np.sin(a)).ravel(), np.zeros(n * 360)], 1)
    q = (P * 1000).astype(np.float32)
    P[:, 2] = -.02 + .022 * C.ruido(q, 900, 1) + .010 * C.ruido(q, 260, 2) + .005 * C.ruido(q, 90, 3)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(360), indexing="ij")
    F = np.stack([i * 360 + j, (i + 1) * 360 + j, (i + 1) * 360 + (j + 1) % 360, i * 360 + (j + 1) % 360], -1).reshape(-1, 4)
    Z.malha("chao", P, F, "chao")
    rg = np.random.default_rng(4)
    V, G, k = [], [], 0
    for _ in range(150):
        an, d = rg.uniform(0, 2 * math.pi), rg.uniform(.8, 7)
        s_ = rg.uniform(.02, .075) * (1.6 if rg.uniform() < .08 else 1)
        u = np.linspace(0, math.pi, 9)
        w = np.linspace(0, 2 * math.pi, 14, endpoint=False)
        B = np.stack([np.sin(u)[:, None] * np.cos(w), np.sin(u)[:, None] * np.sin(w), np.cos(u)[:, None] * np.ones(14)], -1).reshape(-1, 3)
        B = B * (1 + .22 * C.ruido((B * 500 + rg.uniform(0, 9000, 3)).astype(np.float32), 420, 7))[:, None] * rg.uniform(.6, 1.2, 3) * [1, 1, .6] * s_
        B = B @ euler(z=rg.uniform(0, 360)).T + [d * math.cos(an), d * math.sin(an), 0]
        ii, jj = np.meshgrid(np.arange(8), np.arange(14), indexing="ij")
        V.append(B)
        G.append(np.stack([ii * 14 + jj, (ii + 1) * 14 + jj, (ii + 1) * 14 + (jj + 1) % 14, ii * 14 + (jj + 1) % 14], -1).reshape(-1, 4) + k)
        k += len(B)
    Z.malha("chao_pedras", np.vstack(V), np.vstack(G), "pedra")


def luz_apresenta(Z, az, g):
    Z.tirar("luz")
    R = Z.Matrix.Rotation(math.radians(az), 3, "Z")
    p = Z.Vector((0, 0, 1.7))
    Z.luz("AREA", p + R @ Z.Vector((-4.2, -4.6, 4.4)), p + Z.Vector((0, 0, .3)), 760, .9, (1, .90, .76))              # principal quente
    Z.luz("AREA", p + R @ Z.Vector((4.6, 4.4, 3.4)), p, 1250, 1.3, (.60, .76, 1))                                     # contraluz fria
    Z.luz("AREA", p + R @ Z.Vector((-4.8, 4.2, 2.2)), p, 420, 1.2, (.66, .80, 1))
    Z.luz("AREA", p + R @ Z.Vector((3.4, -6.0, .6)), p, 60, 3.0, (.75, .85, 1))                                       # enchimento
    Z.ambiente("#6F7C94", .12, Z.NEVOA, Z.NOITE)


def fotos(n, g, trab, quais, am, k):
    import cena as Z
    import bpy
    trab = pathlib.Path(trab)
    if "silhueta" in quais:
        Z.camera(Z.Vector((0, 0, 1.75)) + Z.orbita(VISTA[n][0], 6, 14), (0, 0, 1.85), escala=5.2)
        Z.silhueta(trab / f"sil_{n}.png", (976, 800))
        Z.camera(Z.Vector((0, 0, 1.75)) + Z.orbita(0, 6, 14), (0, 0, 1.85), escala=5.2)
        Z.silhueta(trab / f"silf_{n}.png", (976, 800))
    terreiro(Z)
    az, alvo = VISTA[n]
    if "apresenta" in quais:
        for q in ESCALA[n]:
            sl, ac, qd, pos, rot = q
            c_, s_ = math.cos(math.radians(az)), math.sin(math.radians(az))
            pos = (pos[0] * c_ - pos[1] * s_, pos[0] * s_ + pos[1] * c_, 0)              # lugares dados no quadro da câmera
            Z.personagem(sl, ac, qd, pos, rot + az)
        luz_apresenta(Z, az, g)
        Z.camera(Z.Vector((0, 0, alvo - .40)) + Z.orbita(az, 2.5, 13.5), (0, 0, alvo - .50), fov=24 if n == 2 else 20.8)
        Z.render(trab / f"ap_{n}.png", (int(1800 * k), int(1560 * k)), am, .0)
        for o in [o for o in bpy.data.objects if o.name.startswith("escala_")]:
            o.hide_render = True
    if "frente" in quais:
        luz_apresenta(Z, 0, g)
        Z.camera(Z.Vector((0, 0, 1.7)) + Z.orbita(0, 4, 13), (0, 0, 1.68), fov=20.5)
        Z.render(trab / f"fr_{n}.png", (int(1000 * k), int(1000 * k)), am)
    if "costas" in quais:
        luz_apresenta(Z, 205, g)
        Z.camera(Z.Vector((0, 0, 1.7)) + Z.orbita(205, 10, 13), (0, 0, 1.68), fov=20.5)
        Z.render(trab / f"co_{n}.png", (int(1000 * k), int(1000 * k)), am)
    if "jogo" in quais:
        luz_apresenta(Z, 20, g)
        Z.ambiente("#6F7C94", .22, Z.NEVOA, Z.NOITE)
        for o in [o for o in bpy.data.objects if o.name.startswith("escala_")]:
            o.hide_render = False
        # câmera do jogo: 42 graus, campo de 32, a 14 m; a tela inteira tem 720 de alto
        Z.camera(Z.Vector((0, 0, 1.0)) + Z.orbita(16, 42, 14), (0, 0, 1.0), fov=32)
        Z.render(trab / f"jo_{n}.png", (int(1440 * k), int(810 * k)), am)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--trab", required=True)
    a.add_argument("--prop", type=int, nargs="*", default=[1, 2, 3])
    a.add_argument("--so", nargs="*", default=["apresenta", "frente", "jogo", "silhueta", "folha"])
    a.add_argument("--amostras", type=int, default=36)
    a.add_argument("--escala", type=float, default=1.0)
    a = a.parse_args()
    import cena as Z
    trab = pathlib.Path(a.trab)
    trab.mkdir(parents=True, exist_ok=True)
    if set(a.so) - {"folha"}:
        for n in a.prop:
            Z.limpar()
            Z.materiais()
            g = montar(n)
            print("[gigante]", n, PROPOSTAS[n][0], {k: round(v, 2) for k, v in g.medidas.items()}, flush=True)
            fotos(n, g, trab, a.so, a.amostras, a.escala)
            print("[gigante] pronto", n, flush=True)
    if "folha" in a.so:
        import folha
        folha.compor(trab, AQUI)


if __name__ == "__main__":
    main()
