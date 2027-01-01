"""Roupa do Caçador Sombrio, comum às três propostas: gibão acolchoado, calças, botas, luvas, braçal, cintos, peitoral lavrado, ombreira.

Tudo em mm na T-pose, lado esquerdo dele = +x. Cada peça de couro sai com a sua costura: pontos verdadeiros a 12 mm da quina.
"""
import math

import numpy as np

import homem as Hm  # noqa: F401
import base as Ba
import sem_cavalo_b as SB
from base import C, Placa, chapa, curva, forma, gauss, haste, junta, liso, rebite, revolto, rret, ruido, smax, smin, unit, v3
from forja import fivela, forjar, tubo
from homem import A3, Corpo

vinca = lambda P, esc, sem: 1 - np.abs(ruido(P, esc, sem)) * 1.1  # noqa: E731


# --------------------------------------------------------------------------
# Peça com costura
# --------------------------------------------------------------------------
def contorno(V, F, g, n0, nivel=0.0):
    """Linhas onde g = nivel na malha: lista de (pontos, normais, fechada)."""
    s = g[F] > nivel
    k = s.any(1) & ~s.all(1)
    T, s = F[k], s[k]
    pares = {}
    for t, b in zip(T, s):
        e = [(min(t[i], t[j]), max(t[i], t[j])) for i, j in ((0, 1), (1, 2), (2, 0)) if b[i] != b[j]]
        pares.setdefault(e[0], []).append(e[1])
        pares.setdefault(e[1], []).append(e[0])
    visto, out = set(), []
    ini = [e for e, v in pares.items() if len(v) == 1] + list(pares)
    for e0 in ini:
        if e0 in visto:
            continue
        lin, e = [], e0
        while e is not None and e not in visto:
            visto.add(e)
            lin.append(e)
            e = next((x for x in pares[e] if x not in visto), None)
        if len(lin) < 12:
            continue
        a, b = np.array(lin).T
        t = ((nivel - g[a]) / (g[b] - g[a] + 1e-9))[:, None]
        out.append((V[a] * (1 - t) + V[b] * t, unit(n0[a] * (1 - t) + n0[b] * t), e0 in pares[lin[-1]] and len(lin) > 20))
    return out


def pontos(V, N, F, g, recuo, passo=15., comp=9.5, r=1.75, minimo=70.):
    """Ponto largo: linha grossa que entra e sai do couro, a `recuo` da quina."""
    out = []
    for p, n, fe in contorno(V, F, g, N, -recuo):
        if fe:
            p, n = np.vstack([p, p[:1]]), np.vstack([n, n[:1]])
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        if s[-1] < minimo:
            continue
        m = max(2, int(s[-1] / passo))
        for i in range(m):
            a = (i + .5) * s[-1] / m
            u = np.clip(a + np.array([-.5, -.36, 0, .36, .5]) * comp, 0, s[-1])
            q = np.stack([np.interp(u, s, p[:, e]) for e in range(3)], 1)
            no = unit(np.stack([np.interp(u, s, n[:, e]) for e in range(3)], 1))
            out.append(tubo(q + no * (np.array([-1.6, .7, 1.25, .7, -1.6]) * r / 1.75)[:, None], [r * .7, r, r, r, r * .7], 7, 2.0, quina=.4))
    return junta(out) if out else None


def costurada(fn):
    """A função devolve um dicionário (c, corte, lo, hi...). Sai (placa, pontos)."""
    def faz(*a, **k):
        def conta():
            d = fn(*a, **k)
            c, corte, rec = d["c"], d["corte"], d.get("ponto", 12)
            ex0, qx = d.get("extra"), d.get("quina")

            def extra(q):
                e = ex0(q) if ex0 else 0.0
                return e - 1.9 * gauss(corte(q) + rec, 2.6) if rec else e
            f, w0 = chapa(c, corte, sobe=d.get("sobe", 10), esp=d.get("esp", 5), rolo=d.get("rolo", 3.4), chanfro=d.get("chanfro", 9), cai=d.get("cai", 2.0), extra=extra, martelo=d.get("martelo", .5), sem=d.get("sem", 0))

            def w(P):
                a_, b_ = w0(P)
                q = c(P)
                g = corte(q)
                a_ = np.maximum(liso(-d.get("gasta", 10), -2, g), 0)
                if qx:
                    a_ = np.maximum(a_, qx(q))
                return a_, b_
            V, N, F, qu, de = forjar(f, w, d["lo"], d["hi"], d.get("vox", 2.0))
            r = [V, N, F, qu, de]
            if rec:
                q = c(V)
                g = corte(q).astype(float)
                fora = (q.h - d.get("sobe", 10)) > -d.get("esp", 5) * .55
                # só a face de fora: dentro, empurra o valor para não haver linha
                Ff = F[fora[F].all(1)]
                pt = pontos(V, N, Ff, g, rec, d.get("passo", 15.), d.get("comp", 9.5), d.get("fio", 1.75))
                if pt is not None:
                    r += [pt.V, pt.N, pt.F, pt.quina, pt.dentro]
            return tuple(r)
        r = C.guardar("cac_" + fn.__name__, conta, Ba._fontes(fn), Ba._fontes(costurada), Ba._fontes(pontos), a, sorted(k.items()), repr(Hm.HOMEM), repr(Hm.ROSTO), 4)
        return Placa(*r[:5]), (Placa(*r[5:]) if len(r) > 5 else None)
    faz.__name__, faz.crua, faz.__module__ = fn.__name__, fn, fn.__module__
    return faz


# --------------------------------------------------------------------------
# Couro lavrado: ramos de teixo em relevo
# --------------------------------------------------------------------------
def _ramos(nome, caules, larg, alt, res=.6, folha=(27, 6.2), passo=10.5):
    """Mapa de alturas (-1 fundo, 0 a 1 ramo) em [-larg, larg] x [0, alt] mm. caules: linhas de pontos (u, v)."""
    def conta():
        nx, ny = int(2 * larg / res), int(alt / res)
        H = np.full((ny, nx), -1., np.float32)

        def poe(c, d, L, w, fn):
            """Forma alongada desde c na direção d."""
            m = L + 4
            x0, x1 = int((c[0] - m + larg) / res), int((c[0] + m + larg) / res)
            y0, y1 = int((c[1] - m) / res), int((c[1] + m) / res)
            x0, x1, y0, y1 = max(x0, 0), min(x1, nx), max(y0, 0), min(y1, ny)
            if x0 >= x1 or y0 >= y1:
                return
            Y, X = np.mgrid[y0:y1, x0:x1]
            X, Y = X * res - larg - c[0], Y * res - c[1]
            t, n = (X * d[0] + Y * d[1]) / L, -X * d[1] + Y * d[0]
            H[y0:y1, x0:x1] = np.maximum(H[y0:y1, x0:x1], fn(t, n, w))

        def agulha(t, n, w):
            n = n - 2.6 * np.clip(t, 0, 1) ** 2 * np.sign(w)              # curva-se para a ponta
            m = abs(w) * .5 * np.sin(np.clip(t, 0, 1) ** .62 * math.pi) ** .8 + 1e-3
            d = np.abs(n) / m
            h = np.where((t > 0) & (t < 1) & (d < 1), .25 + .75 * (1 - d ** 2.2) - .42 * np.exp(-(n / .8) ** 2), -1)
            return h
        rg = np.random.default_rng(5)
        for cau in caules:
            c = curva(np.array([(x, y, 0.) for x, y in cau]), 1.0)[:, :2]
            tg = unit(np.gradient(c, axis=0))
            n = len(c)
            for i in range(6, n, int(passo)):
                f = i / n
                L = folha[0] * (1.0 - .45 * f) * rg.uniform(.92, 1.08) * min(1, .55 + i / 50)
                for k in (-1, 1):
                    a = math.radians(52 - 16 * f)
                    d = tg[i] * math.cos(a) + k * np.array([-tg[i][1], tg[i][0]]) * math.sin(a)
                    poe(c[i], d, L, folha[1] * k, agulha)
            d = tg[-1]
            poe(c[-1], d, folha[0] * .7, folha[1], agulha)
            for i in range(0, n, 2):                                       # o caule
                poe(c[i] - tg[i] * 3, tg[i], 7, 1, lambda t, u, w, r=3.1 - 1.4 * i / n: np.where((np.abs(u) < r) & (t > -.2) & (t < 1.2), 1 - .5 * (u / r) ** 2, -1))
        return (H,)
    H, = C.guardar("cac_ramos_" + nome, conta, caules, larg, alt, res, folha, passo, 3)

    def le(u, v):
        from scipy import ndimage as ndi
        x, y = (u + larg) / res, v / res
        return ndi.map_coordinates(H, [y, x], order=1, mode="constant", cval=-1.).astype(np.float32)
    return le


# --------------------------------------------------------------------------
# Gibão de lã acolchoada
# --------------------------------------------------------------------------
def _gomos(q, n=24):
    a = np.arctan2(q.x / 1.12, -(q.y + 25))
    s = np.abs(np.sin(a * n / 2))
    return s, a


BARRA = 838


@costurada
def gibao(barra=BARRA):
    """Lã ardósia em gomos ao alto, do pescoço à coxa; racha dos lados e sobreposição à frente."""
    c = Corpo(70)

    def corte(q):
        ax = np.abs(q.x)
        g = np.where(q.z > 1390, ax - 226, -60.)
        r = np.hypot(q.x, (q.y + 22) * 1.02)
        g = smax(g, np.where(q.z > 1500, 70 - r, -60.), 8)
        bar = barra + 10 * np.sin(np.arctan2(q.x, -(q.y + 25)) * 3 + 1) - 16 * gauss(q.x, 90) * (q.y < -30)
        g = smax(g, bar - q.z, 6)
        g = smax(g, 26 * liso(985, 845, q.z) - np.abs(q.y + 30 + .15 * (985 - q.z)) - 200 * (ax < 60) - 60 * (q.z > 985), 6)      # rachas dos lados
        g = smax(g, 20 * liso(1000, 845, q.z) - np.abs(q.x + 14) - 200 * (q.y > -30) - 60 * (q.z > 1000), 6)                     # à frente
        return g

    def extra(q):
        s, a = _gomos(q)
        cin = gauss(q.z - 1120, 75)
        ond = 1.6 * ruido(q.P, (60, 60, 26), 41) + 2.0 * ruido(q.P, (90, 90, 60), 42)
        e = 9.5 * s ** .62 - 2.6 * gauss(s, .10)
        e = e * (1 - .35 * cin) + ond * s + 2.6 * cin * vinca(q.P, (120, 120, 24), 43) * s
        return e + 20 * liso(1060, 850, q.z) + 7 * (q.y < -30) * liso(3, -3, q.x + 14 - .12 * (q.z - 1100)) * (q.z < 1120)

    def qx(q):
        s, _ = _gomos(q)
        return .55 * liso(.72, 1.0, s + .12 * ruido(q.P, 20, 44))
    return dict(c=c, corte=corte, extra=extra, quina=qx, sobe=7, esp=5, rolo=4.2, chanfro=7, cai=2, ponto=11, martelo=.3, lo=(-250, -260, 800), hi=(250, 170, 1610), vox=2.3, sem=1, gasta=7)


@costurada
def colchetes():
    """Os pespontos dos gomos não precisam de geometria; aqui só a carcela de couro da frente, que se vê abaixo do cinto."""
    c = Corpo(70)
    lin = lambda q: -14 + .12 * (q.z - 1100)  # noqa: E731
    return dict(c=c, corte=lambda q: smax(np.maximum(np.abs(q.x - lin(q) - 17) - 15, np.maximum(852 - q.z, q.z - 1100)), q.y + 40, 4), extra=lambda q: 20 * liso(1060, 850, q.z), sobe=21, esp=5, ponto=7, comp=7, passo=12, fio=1.4,
                lo=(-80, -260, 830), hi=(60, -40, 1120), vox=1.9, sem=2, gasta=6)


@costurada
def gola(alta=46):
    """Gola em pé de lã, debruada a couro."""
    c = revolto([(1535, 0, -14, 84, 74, 62), (1560, 0, -20, 76, 72, 58), (1595, 0, -32, 72, 78, 62), (1640, 0, -40, 74, 86, 66)], passo=2.0)
    topo = lambda q: 1596 + alta * .45 * liso(20, 120, np.abs(q.b))  # noqa: E731
    return dict(c=c, corte=lambda q: smax(smax(np.interp(q.z, [1545, 1600], [6, 22]) - np.abs(q.b), q.z - topo(q), 10), 1545 - q.z, 4),
                extra=lambda q: 2.2 * vinca(q.P, (40, 40, 60), 51) + 3.0 * np.abs(np.sin(q.b / 14.)) ** .6, sobe=0, esp=6, rolo=4.5, chanfro=6, cai=1, ponto=9, passo=12, comp=8, lo=(-120, -140, 1530), hi=(120, 70, 1660), vox=1.8, sem=3, gasta=7)


ANG = lambda q: np.arctan2(q.z - 1484, -(q.y + 20))  # noqa: E731


@costurada
def manga(ate=740):
    """Manga acolchoada em gomos ao comprido, com pregas fundas na dobra do cotovelo."""
    c = Corpo(10, "braco")

    def extra(q):
        a = ANG(q)
        s = np.abs(np.sin(a * 4 + .3))
        co = gauss(q.x - 498, 80)
        p = vinca(q.P + np.stack([20 * np.cos(a), 0 * a, 0 * a], 1), (44, 120, 120), 61)
        e = 7.5 * s ** .65 * (1 - .55 * co) + 2.2 * ruido(q.P, (30, 70, 70), 62)
        return e + 3.4 * co * np.clip(p, -.2, 1) + 2.6 * liso(330, 220, q.x) * vinca(q.P, (30, 80, 80), 63) + 4 * liso(430, 260, q.x)
    return dict(c=c, corte=lambda q: np.maximum(196 - q.x, q.x - ate), extra=extra, quina=lambda q: .5 * liso(.75, 1.0, np.abs(np.sin(ANG(q) * 4 + .3))) * (1 - gauss(q.x - 498, 70)), sobe=6, esp=5, rolo=3.5, chanfro=6, ponto=0,
                lo=(180, -150, 1390), hi=(755, 110, 1620), vox=2.1, sem=4, gasta=5)


@costurada
def sovaco():
    """Lã lisa que tapa a junta da manga com o gibão, por baixo."""
    c = Corpo(40)
    return dict(c=c, corte=lambda q: np.maximum(np.maximum(175 - q.x, q.x - 290), 0 * q.x - 50), sobe=9, esp=5, ponto=0, extra=lambda q: 3 * vinca(q.P, (26, 60, 60), 64), lo=(165, -160, 1330), hi=(300, 110, 1570), vox=2.3, sem=5)


# --------------------------------------------------------------------------
# Pernas
# --------------------------------------------------------------------------
@costurada
def calca():
    """Uma perna (esquerda): malha de lã justa, com pregas atrás do joelho."""
    c = Corpo(10)

    def extra(q):
        jo = gauss(q.z - 530, 80)
        vi = gauss(q.z - 900, 70)
        return 2.0 * vinca(q.P, (70, 70, 34), 91) * (.5 + jo) + 5 * jo * liso(-60, 20, q.y) * vinca(q.P, (110, 110, 22), 92) + 3.5 * vi * vinca(q.P + np.stack([0 * q.x, 0 * q.x, .6 * q.x], 1), (110, 110, 26), 93)
    return dict(c=c, corte=lambda q: np.maximum(np.maximum(492 - q.z, q.z - 1000), 5 - q.x), extra=extra, sobe=5, esp=5, rolo=0, chanfro=0, ponto=0, lo=(0, -190, 390), hi=(260, 130, 1010), vox=2.5, sem=6)


PAINEL = [(78, 905), (72, 800), (88, 690), (118, 590), (196, 590), (222, 700), (232, 830), (226, 930)]


@costurada
def coxote():
    """Painel de couro na frente da coxa, com uma segunda folha por cima do joelho."""
    c = Corpo(10)

    def corte(q):
        return smax(forma(q.x, q.z, PAINEL, 16), q.y + 20 + 26 * liso(900, 600, q.z), 8)
    return dict(c=c, corte=corte, extra=lambda q: 2.6 * ruido(q.P, 60, 101) + 3.0 * gauss(q.z - 620, 40) * vinca(q.P, (110, 110, 20), 102) + 1.6 * vinca(q.P, (60, 60, 120), 103) + 2.5 * gauss(q.x - 152, 5) * (q.z < 880) * (q.z > 640),
                quina=lambda q: .55 * gauss(np.abs(q.x - 152) - 3, 4) * (q.z < 880) * (q.z > 640) + .5 * liso(.75, 1, vinca(q.P, (110, 110, 20), 102)) * gauss(q.z - 620, 40), sobe=13, esp=5, lo=(50, -200, 570), hi=(260, 10, 950), vox=1.9, sem=7)


PE = [(198, 22, 44, 42, 32), (199, -20, 56, 54, 36), (199, -80, 48, 48, 41), (199, -140, 38, 40, 46), (197, -186, 32, 33, 45), (194, -218, 28, 28, 40), (192, -236, 23, 23, 31)]
CANO = 512


def _pe(P):
    z = P[:, 2]
    d = haste(P, PE, ref=(0, 0, 1), quina=2.5)
    pl = haste(np.stack([P[:, 0], P[:, 1], 0 * z + 26], 1), [(p[0], p[1], 26, 60, p[4]) for p in PE], ref=(0, 0, 1))
    return d, pl


def _fole(P):
    """Poucas pregas no tornozelo, nenhuma à volta toda: cada uma nasce e morre onde o couro dobra."""
    a = np.arctan2(P[:, 0] - 199, -(P[:, 1] + 20))                        # 0 = frente
    z, y = P[:, 2] + 5 * ruido(P, 44, 97), P[:, 1] + 20
    r = lambda k, t, larg, a0, ab: gauss(z + t * y - k, larg) * np.exp(-(np.angle(np.exp(1j * (a - a0))) / ab) ** 2)  # noqa: E731
    return r(112, .55, 8, .25, 1.0) + .8 * r(142, .30, 9, -.9, .9) + .7 * r(134, -.28, 8, 2.5, .8) + .5 * r(176, .42, 11, .9, .7)


@Ba.peca
def bota():
    """Bota macia sem salto: cano justo até ao joelho, poucas pregas no tornozelo, sola cosida."""
    c = Corpo(10)

    def corpo_(P):
        z = P[:, 2]
        d, pl = _pe(P)
        d = smin(d, smax(pl + 1, np.abs(z - 8) - 12, 8), 14)
        g = np.maximum(np.maximum(c.h(P) - 7.5 - 4 * liso(330, 200, z), 62 - z), 8 - P[:, 0])
        h = smin(g, d, 36)
        h = h - 6.5 * _fole(P) - .8 * ruido(P, (110, 110, 260), 95) - .25 * ruido(P, 36, 96) + 1.5
        cos = gauss(P[:, 0] - 199 - .0 * z, 2.4) * (P[:, 1] > 0) + gauss(P[:, 1] + 20 - .10 * (z - 120), 2.4) * (z > 170) * (P[:, 0] > 199)
        meio = gauss(P[:, 0] - 199 + .05 * (P[:, 1] + 100), 2.2) * (P[:, 1] < -60) * (P[:, 1] > -168) * (z > 34)
        return h + 1.8 * cos + 2.2 * meio

    def f(P):
        z = P[:, 2]
        h = corpo_(P)
        d = smax(smax(h, z - CANO, 4), -smax(h + 5, 440 - z, 3), 2)
        d = smax(d, 3 - z, 2)
        _, pl = _pe(P)
        d = smin(d, smax(pl - 3.0, np.abs(z + 5) - 7.5, 3), 1.5)
        vira = smax(np.hypot(pl - 1.2, z - 7.5) - 3.2, 0 * z - 50, 1)        # vira cosida à volta da sola
        return smin(d, vira, 1.0).astype(np.float32)

    def quina(P):
        z = P[:, 2]
        _, pl = _pe(P)
        w = np.maximum(.75 * gauss(z - CANO, 7), .55 * liso(.55, .95, _fole(P)))
        w = np.maximum(w, .60 * gauss(z - 7, 5) * (pl > 0))
        return np.clip(w, 0, 1), ((corpo_(P) < -4) & (z > 445)).astype(np.float32)
    return f, quina, (95, -300, -24), (300, 120, CANO + 20), 2.1


@costurada
def canhao():
    """A dobra do cano: 70 mm de avesso claro virado para fora, com um bico à frente."""
    c = Corpo(10)
    baixo = lambda q: 438 - 22 * gauss(q.y + 90, 45) + 4 * np.sin(q.x / 11.)  # noqa: E731

    def corte(q):
        g = np.maximum(np.maximum(baixo(q) - q.z, q.z - CANO - 3), 8 - q.x)
        return smax(g, 9 * liso(CANO, 440, q.z) - np.abs(q.y + 8) - 300 * (q.x < 200), 4)          # aberta do lado de fora
    return dict(c=c, corte=corte, extra=lambda q: 11 * liso(CANO, CANO - 50, q.z) + 2.4 * ruido(q.P, 40, 111) + 1.6 * vinca(q.P, (50, 50, 70), 112), sobe=17, esp=6, rolo=4.5, chanfro=8, ponto=10, passo=13,
                lo=(60, -160, 390), hi=(300, 130, CANO + 25), vox=1.9, sem=8, gasta=7)


def correia_bota():
    """Correia de 30 por cima do peito do pé e do tornozelo, com fivela por fora."""
    pts = [(199, 50, 92), (238, 18, 102), (246, -30, 118), (222, -66, 126), (196, -78, 128), (168, -62, 124), (158, -24, 114), (168, 22, 100)]
    f = lambda P: _campo_bota(P)  # noqa: E731
    p = curva(np.array(pts, float), 4.0, True)
    for _ in range(8):
        h = f(p.astype(np.float32))
        g = np.stack([f((p + e).astype(np.float32)) - f((p - e).astype(np.float32)) for e in np.eye(3) * 3], 1) / 6
        p = p - ((h - 4.5)[:, None] * g / np.maximum((g * g).sum(1, keepdims=True), .3))
    from scipy.ndimage import gaussian_filter1d
    p = gaussian_filter1d(p, 4, axis=0, mode="wrap")
    n = unit(np.stack([f((p + e).astype(np.float32)) - f((p - e).astype(np.float32)) for e in np.eye(3) * 4], 1))
    n = unit(gaussian_filter1d(n, 5, axis=0, mode="wrap"))
    p, n = np.vstack([p, p[:3]])[::3], np.vstack([n, n[:3]])[::3]
    i = np.argmax(p[:, 0])
    t = unit(p[i + 1] - p[i - 1])
    return R_fita(p, n, 30, 5), junta(fivela(p[i] + n[i] * 2, n[i], t, 38, 3.4))


@costurada
def ligaduras():
    """Correias cruzadas por cima do cano, do tornozelo ao joelho, e uma larga a fechar em cima."""
    c = Corpo(10)

    def corte(q):
        a = np.arctan2(q.x - np.interp(q.z, [150, 480], [199, 176]), -(q.y + np.interp(q.z, [150, 480], [5, 12]))) / math.pi
        on = lambda v: np.abs(((v / 104.) % 1) - .5) * 104  # noqa: E731
        g = np.minimum(on(q.z - 176 + 104 * (.5 + a)), on(q.z - 176 + 104 * (.5 - a))) - 9
        g = np.maximum(g, np.maximum(188 - q.z, q.z - 470))
        return np.maximum(np.minimum(g, np.abs(q.z - 482) - 17), 8 - q.x)
    return dict(c=c, corte=corte, sobe=17, esp=6, rolo=3, chanfro=5, cai=1.5, ponto=0, lo=(20, -190, 170), hi=(310, 140, 515), vox=1.9, sem=24, gasta=5)


def _campo_bota(P):
    d, pl = _pe(P)
    g = np.maximum(np.maximum(Corpo(10).h(P) - 9, 62 - P[:, 2]), 8 - P[:, 0])
    return smin(smin(d, smax(pl + 1, np.abs(P[:, 2] - 8) - 12, 8), 14), g, 36) - 3.5


def R_fita(p, n, larg, esp, **k):
    import roupa as R
    return R.fita(p, n, larg, esp, **k)


# --------------------------------------------------------------------------
# Mãos e antebraço
# --------------------------------------------------------------------------
def _dedo(q):
    """Coordenada ao longo da mão (x) e junta mais próxima: pregas nos nós dos dedos."""
    return 0


@Ba.peca
def luva():
    """Luva de arqueiro: couro fino que segue os dedos, pregas nas juntas, três dedos com dedeira reforçada."""
    c = Corpo(0, "mao")
    ps = Hm.Pose()
    H = lambda n: (ps.hd0[n] if hasattr(ps, "hd0") else _juntas()[n])  # noqa: E731
    J = _juntas()
    del H
    dobras = [J[f"LeftHand{d}{k}"] for d in ("Index", "Middle", "Ring", "Pinky") for k in (2, 3)]
    nos = [J[f"LeftHand{d}1"] for d in ("Index", "Middle", "Ring", "Pinky")]
    pol = [J["LeftHandThumb2"], J["LeftHandThumb3"]]

    def capa_(P):
        h = c.h(P)
        e = np.full(len(P), 2.6, np.float32)
        for j in dobras + pol:
            d = np.linalg.norm(P - v3(j), axis=1)
            e = e + 1.5 * liso(17, 9, d) * (np.cos((P[:, 0] - j[0]) * 1.15) * .6 + .3)                     # pregas da junta
        for j in nos:
            e = e + 1.8 * gauss(np.linalg.norm((P - v3(j) - v3((0, 0, 9))) * v3((1, 1.1, 1)), axis=1), 9)        # nós
        e = e + .8 * vinca(P, (40, 24, 40), 121) * liso(880, 800, P[:, 0])
        e = e - 1.1 * gauss(h - 1, 6) * gauss(P[:, 2] - _meio(P), 1.3) * (P[:, 0] > 860)                    # costura entre os dedos
        # dedeiras: indicador, médio, anelar
        for d in ("Index", "Middle", "Ring"):
            a, b = J[f"LeftHand{d}3"], J[f"LeftHand{d}3"] * 2 - J[f"LeftHand{d}2"]
            u = unit(b - a)
            t = (P - v3(a)) @ u.astype(np.float32)
            r = np.linalg.norm(P - v3(a) - t[:, None] * v3(u), axis=1)
            e = e + 1.7 * (r < 15) * liso(-9, -7, t)
        return h - e

    def f(P):
        return smax(capa_(P), 745 - P[:, 0], 2).astype(np.float32)

    def quina(P):
        w = np.zeros(len(P), np.float32)
        for j in nos:
            w = np.maximum(w, .55 * gauss(np.linalg.norm(P - v3(j) - v3((0, 0, 11)), axis=1), 10))
        for d in ("Index", "Middle", "Ring"):
            a, b = J[f"LeftHand{d}3"], J[f"LeftHand{d}3"] * 2 - J[f"LeftHand{d}2"]
            u = unit(b - a)
            t = (P - v3(a)) @ u.astype(np.float32)
            r = np.linalg.norm(P - v3(a) - t[:, None] * v3(u), axis=1)
            w = np.maximum(w, .8 * gauss(t + 7, 2.2) * (r < 16))
        return w, np.zeros(len(P), np.float32)
    return f, quina, (738, -165, 1432), (1005, 80, 1560), 1.15


def _juntas():
    ps = Hm.Pose()
    c = ps.h0("LeftHand")
    return {n: ((ps.h0(n) - c) / Hm.B.Q.MAO + c) * 1000 for n in ps.nomes if n.startswith("LeftHand") and n != "LeftHand"}


def _meio(P):
    return np.interp(P[:, 0], [760, 890, 1000], [1484, 1492, 1484]).astype(np.float32)


@costurada
def punho():
    """Canhão da luva: abre por cima da manga, debruado."""
    c = revolto([(655, 1484, -20, 50, 49, 49), (700, 1484, -20, 42, 42, 42), (745, 1484, -20, 32, 36, 34), (775, 1484, -20, 29, 36, 32)], eixo="x", passo=1.8)
    return dict(c=c, corte=lambda q: np.maximum(672 - q.x + 9 * np.cos(q.b / 40.), q.x - 766), extra=lambda q: 1.8 * vinca(q.P, (22, 60, 60), 131) + 3.0 * np.sqrt(np.clip(1 - ((q.x - 742) / 9) ** 2, 0, 1)), sobe=5, esp=4.5, ponto=9, passo=12, comp=8, fio=1.4,
                lo=(645, -110, 1410), hi=(780, 70, 1560), vox=1.7, sem=9, gasta=7)


@costurada
def bracal():
    """Braçal de couro lavrado de 230, aberto por dentro, com um ramo de teixo ao comprido."""
    c = revolto([(520, 1484, -22, 60, 62, 58), (600, 1484, -22, 60, 62, 58), (680, 1484, -20, 50, 51, 48), (765, 1484, -20, 41, 43, 41)], eixo="x", passo=1.8, frente=0)
    r = _ramos("bracal", [[(0, 14), (5, 70), (-5, 140), (0, 196)]], 46, 230, folha=(30, 7.0), passo=12)
    # coluna do meio virada para cima (+z): b = 0 no dorso
    cor = lambda q: rret(q.x, q.b, 524, 752, -118, 118, 20)  # noqa: E731

    def lav(q):
        return r(q.b, 752 - 12 - q.x) * (np.abs(q.b) < 44)
    return dict(c=c, corte=cor, extra=lambda q: np.where(np.abs(q.b) < 44, 1.5 * lav(q), 1.2) + 2.2 * gauss(np.abs(q.b) - 50, 3) + 1.2 * ruido(q.P, 60, 141),
                quina=lambda q: np.maximum(.72 * liso(.55, .95, lav(q)), .6 * gauss(np.abs(q.b) - 50, 3)), sobe=8, esp=6, lo=(510, -110, 1400), hi=(770, 80, 1570), vox=1.5, sem=10, martelo=.2)


def correias_bracal():
    out, fv = [], []
    for x, r in ((560, 73), (640, 68), (720, 58)):
        q = np.linspace(0, 2 * math.pi, 40, endpoint=True)
        p = np.stack([x + 0 * q, -21 + r * np.cos(q) * 1.02, 1484 + r * np.sin(q)], 1)
        n = np.stack([0 * q, np.cos(q), np.sin(q)], 1)
        out.append(R_fita(p, n, 20, 4.5))
        fv += fivela(p[1] + n[1] * 2, n[1], (0, 0, 1), 28, 2.8)
    return junta(out), junta(fv)


# --------------------------------------------------------------------------
# Peitoral, cintos, ombreira
# --------------------------------------------------------------------------
PEITO = [(0, 1182), (70, 1196), (138, 1226), (176, 1290), (186, 1352), (172, 1420), (148, 1470), (104, 1486), (62, 1452), (0, 1428), (-62, 1452), (-104, 1486), (-148, 1470), (-172, 1420), (-186, 1352), (-176, 1290), (-138, 1226), (-70, 1196)]
CAULES = [[(-4, 20), (-12, 90), (-46, 150), (-98, 190), (-138, 232)], [(4, 20), (12, 90), (46, 150), (98, 190), (138, 232)], [(-30, 40), (-80, 74), (-132, 128)], [(30, 40), (80, 74), (132, 128)], [(0, 110), (-4, 160), (0, 214)]]


@costurada
def peitoral():
    """Couraça de couro lavrado: dois ramos de teixo que abrem do cinto para os ombros, dentro de uma moldura."""
    c = Corpo(70)
    r = _ramos("peito", CAULES, 175, 300, folha=(33, 8.0), passo=13)

    def corte(q):
        return smax(forma(q.x, q.z, PEITO, 14), q.y + 20, 8)
    mold = lambda q: -corte(q) - 26  # noqa: E731

    def lav(q):
        return np.where(mold(q) > 3, r(q.x, q.z - 1192), 0)

    def extra(q):
        m = mold(q)
        return np.where(m > 3, 2.0 * lav(q), 0) + 2.6 * gauss(m, 3.0) + 2.0 * ruido(q.P, 90, 151)
    return dict(c=c, corte=corte, extra=extra, quina=lambda q: np.maximum(.66 * liso(.5, .95, lav(q)), .65 * gauss(mold(q), 3.2)), sobe=25, esp=6, lo=(-210, -270, 1165), hi=(210, 0, 1505), vox=1.75, sem=11, martelo=.3)


@costurada
def lamina(k):
    """Duas lâminas de couro na barriga, por baixo do peitoral: descem até ao cinto."""
    c = Corpo(70)
    z0, z1 = ((1146, 1240), (1096, 1186))[k]
    zq = lambda q: q.z - .0006 * q.x ** 2 - (8 * np.cos(q.x / 60.)) * -1  # noqa: E731
    return dict(c=c, corte=lambda q: smax(np.maximum(z0 - zq(q), zq(q) - z1), q.y + 24 - 4 * k, 6), extra=lambda q: 2.0 * ruido(q.P, 70, 161 + k) + 2.2 * vinca(q.P, (110, 110, 20), 163 + k), sobe=(20, 15)[k], esp=5,
                lo=(-200, -270, 1060), hi=(200, 10, 1290), vox=2.0, sem=12 + k)


def fechos_lado():
    """Três correias com fivela de 50, no lado direito, entre a frente e as costas da couraça."""
    pe = Corpo(70)
    cs, fv = [], []
    for z in (1362, 1296, 1230):
        an = np.linspace(-38, 46, 12)
        P, _ = _volta(pe, z, an, 30)
        g = np.array([pe.assenta(p, 32)[1][0] for p in P])
        cs.append(R_fita(P, g, 30, 5))
        fv += fivela(P[6] + g[6] * 2, g[6], P[7] - P[5], 48, 4.2)
    return junta(cs), junta(fv)


def _volta(pe, z, graus, alto):
    """Pontos no lado direito (-x): graus = 0 no flanco, negativo para a frente."""
    a = np.radians(np.asarray(graus, float))
    d = np.stack([-np.cos(a), np.sin(a), 0 * a], 1)
    r = np.linspace(40, 330, 300)
    P = A3(0, -30, z) + d[:, None] * r[None, :, None]
    h = pe.h(P.reshape(-1, 3).astype(np.float32)).reshape(len(a), -1)
    k = np.argmax(h > alto, 1)
    return A3(0, -30, z) + d * r[k][:, None], d


@costurada
def cinto(qual):
    """0 = largo, direito; 1 = estreito, descaído para a direita."""
    c = Corpo(70)
    if qual == 0:
        zq, m, so = (lambda q: 1100 + .03 * q.x), 40, 31
    else:
        zq, m, so = (lambda q: 1030 + .26 * q.x - .0002 * q.x ** 2), 22.5, 34
    d = lambda q: np.abs(q.z - zq(q)) - m  # noqa: E731
    return dict(c=c, corte=d, extra=lambda q: (4.0 * gauss(d(q) + 24, 3.0) if qual == 0 else 0) + 1.4 * ruido(q.P, (90, 90, 30), 171 + qual) + 20 * .7 * liso(1060, 850, q.z), sobe=so, esp=6, ponto=10 if qual == 0 else 7, passo=14,
                lo=(-240, -270, 930), hi=(240, 130, 1180), vox=2.0, sem=14 + qual, gasta=8)


def fivelas_cinto():
    pe = Corpo(70)
    out = []
    p, n = pe.assenta((-8, -200, 1100), 38)
    out += fivela(p[0], n[0], (1, 0, 0), 92, 6.5)
    q, m = pe.assenta((-96, -170, 1003), 44)
    out += fivela(q[0], m[0], (.95, 0, .28), 54, 4.6)
    for x in (52, 74, 96):
        a, b = pe.assenta((x, -190, 1103), 37.5)
        out.append(rebite(a[0], b[0], 6, 4))
    return junta(out)


def ponta_cinto():
    """A ponta do cinto estreito: passa na fivela, dá a volta e cai à direita da frente."""
    pe = Corpo(70)
    a, n = pe.assenta([(-112, -165, 998), (-128, -150, 985), (-138, -148, 950), (-142, -146, 900), (-150, -142, 840)], 46)
    a = a + np.array([0, .0, 6, 14, 22])[:, None] * n
    return R_fita(a, n, 42, 5.5)


PERFIL = [(96, 1556), (140, 1562), (190, 1568), (236, 1564), (282, 1540), (316, 1494), (334, 1436), (344, 1376)]


def _telha(passo=2.2):
    return SB.telhado(PERFIL, (74, 96, 110, 114, 112, 106, 98, 92), (34, 56, 72, 78, 76, 70, 62, 56), y0=-18, passo=passo)


@costurada
def ombreira(k):
    """Três lâminas de couro lavrado, a de cima por fora; um ramo na primeira e filete nas outras."""
    c = _telha() if k < 2 else Ba.revolto([(205, 1484, -20, 82, 82, 80), (260, 1484, -20, 80, 80, 78), (350, 1484, -20, 70, 72, 70)], eixo="x", passo=1.8, frente=0)     # a última dá a volta ao braço e vai com ele
    a, b = ((4, 168), (132, 236), (22, 128))[k]
    ab = lambda q: np.abs(q.y + 18) if k < 2 else np.abs(q.b)  # noqa: E731
    lar = lambda q: np.interp(q.a, [0, 70, 170, 330], [70, 104, 110, 92])  # noqa: E731
    bx = lambda q: b - .16 * ab(q) + 10 * gauss(ab(q), 26)  # noqa: E731
    cor = lambda q: smax(ab(q) - lar(q), np.maximum(a - q.a, q.a - bx(q)), 26)  # noqa: E731
    r = _ramos("ombro", [[(0, 6), (0, 60), (0, 128)], [(-10, 26), (-44, 62), (-62, 112)], [(10, 26), (44, 62), (62, 112)]], 90, 150, folha=(27, 7.4), passo=12.5)
    lav = (lambda q: np.where(-cor(q) > 30, r(q.y + 18, 160 - q.a), 0)) if k == 0 else (lambda q: 0 * q.a)
    fil = lambda q: gauss(cor(q) + 24, 2.8)  # noqa: E731
    return dict(c=c, corte=cor, extra=lambda q: 2.0 * lav(q) + 2.4 * fil(q) + 1.8 * ruido(q.P, 70, 181 + k) + (3.5 * gauss(ab(q), 7) if k else 0),
                quina=lambda q: np.maximum(.66 * liso(.5, .95, lav(q)), np.maximum(.55 * fil(q), .6 * gauss(ab(q), 6) if k else 0)), sobe=(24, 15, 6)[k], esp=6, rolo=4, chanfro=10, cai=3,
                lo=(70, -170, 1300), hi=(385, 130, 1620), vox=1.75, sem=16 + k, martelo=.3)


def rebites_ombreira():
    c = _telha()
    out = []
    for a, y, s in ((150, 74, 27), (150, -74, 27), (218, 72, 18), (218, -72, 18), (26, 40, 27), (26, -40, 27)):
        j = np.argmin((c.A - a) ** 2 + (c.S[:, 1] + 18 - y) ** 2)
        out.append(rebite(c.S[j].astype(float) + c.N[j] * (s - 1), c.N[j], 9, 6))
    return junta(out)


def correia_ombreira():
    """Segura a ombreira por baixo do braço."""
    q = np.linspace(-2.5, 2.5, 30)
    p = np.stack([288 + 0 * q, -20 + 66 * np.sin(q + math.pi), 1486 + 66 * np.cos(q + math.pi)], 1)
    return R_fita(p, unit(p - A3(288, -20, 1486)), 30, 5)


# --------------------------------------------------------------------------
# Vestir
# --------------------------------------------------------------------------
def espelha(p):
    return None if p is None else p.espelho()


def par(f, r, mat, lado=None, modo="justa", linha="linha", tom=None, **k):
    """Põe (peça, pontos) na figura. lado "Right" espelha. modo = justa ou o nome do osso."""
    for p, m in zip(r if isinstance(r, tuple) else (r,), (mat, linha)):
        if p is None:
            continue
        p = espelha(p) if lado == "Right" else p
        kk = {a: (x(p.V) if callable(x) else x) for a, x in k.items()}
        if modo == "justa":
            f.justa(p, m, tom=tom, colide=m == mat, **kk)
        else:
            f.presa(p, m, modo, tom=tom, colide=m == mat, **kk)


def tronco(f, r, mat, linha="linha", tom=None, **k):
    """Peça rija do peito: segue a coluna e um pouco a clavícula, nunca o braço (senão enrola na axila)."""
    ps = f.pose
    for p, m in zip(r if isinstance(r, tuple) else (r,), (mat, linha)):
        if p is None:
            continue
        W = ps.pesos(p.V / 1000., 24, .05).copy()
        for n in ps.nomes:
            if "Arm" in n or "Hand" in n:
                W[:, ps.i[n]] = 0
            elif "Shoulder" in n:
                W[:, ps.i[n]] *= .3
        W /= W.sum(1, keepdims=True) + 1e-9
        V, N = ps.veste(p.V / 1000., p.N.astype(float), W)
        f._junta(V, N, p, m, tom, m == mat, {a: (x(p.V) if callable(x) else x) for a, x in k.items()})


def _bota_no_pe(f, l, p, mat):
    ps = f.pose
    p = espelha(p) if l == "Right" else p
    W = np.zeros((len(p.V), len(ps.nomes)), np.float32)
    t = liso(66, 130, p.V[:, 2])
    W[:, ps.i[l + "Leg"]], W[:, ps.i[l + "Foot"]] = t, 1 - t
    V, N = ps.veste(p.V / 1000., p.N.astype(float), W)
    f._junta(V, N, p, mat, .25 + .75 * liso(150, 90, p.V[:, 2]), mat == "couro_bota", {})


def pernas(f, coxa=True, dobra=True):
    ca = calca()
    bo, (co, fi) = bota(), correia_bota()
    for l in ("Left", "Right"):
        par(f, ca, "calca", l, tom=.4)
        if coxa:
            par(f, coxote(), "couro_negro", l, tom=.3)
        for p, m in ((bo, "couro_bota"), (co, "couro_bota"), (fi, "ferro")):
            _bota_no_pe(f, l, p, m)
        for p, m in zip(canhao() if dobra else (), ("avesso", "linha")):
            _bota_no_pe(f, l, p, m)


def maos(f, dois=False):
    """Luvas pelos pesos da mão (curtos, para um dedo não puxar o outro); braçal e canhões presos ao antebraço."""
    ps = f.pose
    lu = luva()
    for l in ("Left", "Right"):
        p = espelha(lu) if l == "Right" else lu
        c = ps.h0(l + "Hand") * 1000
        V0 = (p.V - c) * np.where(np.abs(p.V[:, :1]) > abs(c[0]), Hm.B.Q.MAO, 1 + (Hm.B.Q.MAO - 1) * liso(745, 769, np.abs(p.V[:, :1]))) + c
        V, N = ps.veste(V0 / 1000., p.N.astype(float), ps.pesos(V0 / 1000., 6, .006))
        f._junta(V, N, p, "couro_luva", .4, False, {})
        pu = punho()
        if l == "Right" and not dois:
            par(f, pu, "couro_luva", l, l + "ForeArm", tom=.5)
        else:
            par(f, bracal(), "couro_negro", l, l + "ForeArm", tom=.3)
            for q, mat in zip(correias_bracal(), ("couro_castanho", "ferro")):
                f.presa(espelha(q) if l == "Right" else q, mat, l + "ForeArm", tom=.5)


def mangas(f, l, mat="ardosia", r=None):
    """A manga dobra com pesos largos no cotovelo: a lã faz curva, não faz quina."""
    ps = f.pose
    for p, m in zip(r or manga(), (mat, "linha")):
        if p is None:
            continue
        p = espelha(p) if l == "Right" else p
        V0 = p.V / 1000.
        W = ps.pesos(V0, 24, .05)
        W2 = W.copy()
        a, b = ps.i[l + "Arm"], ps.i[l + "ForeArm"]
        x = np.abs(p.V[:, 0])
        t = liso(498 - 95, 498 + 95, x)
        k = liso(360, 400, x) * liso(660, 610, x)
        so = W[:, a] + W[:, b]
        W2[:, a], W2[:, b] = so * (1 - t), so * t
        W = W * (1 - k[:, None]) + W2 * k[:, None]
        V, N = ps.veste(V0, p.N.astype(float), W)
        f._junta(V, N, p, m, .5, m == mat, {})


def gibao_(f):
    par(f, gibao(), "ardosia", tom=.4)
    par(f, colchetes(), "couro_castanho", tom=.5)
    par(f, gola(), "ardosia", tom=.3)
    for l in ("Left", "Right"):
        mangas(f, l)
        par(f, sovaco(), "ardosia", l, tom=.5)


def comum(f):
    pernas(f)
    gibao_(f)
    maos(f)


def cintos(f):
    par(f, cinto(0), "couro_castanho", tom=.5)
    par(f, cinto(1), "couro_castanho", tom=.9)
    f.justa(fivelas_cinto(), "ferro", tom=.5)
    f.justa(ponta_cinto(), "couro_castanho", tom=.8)


def couraca(f):
    tronco(f, lamina(1), "couro_negro", tom=.6)
    tronco(f, lamina(0), "couro_negro", tom=.2)
    tronco(f, peitoral(), "couro_negro", tom=.4)
    co, fv = fechos_lado()
    f.presa(co, "couro_castanho", "Spine1", tom=.5)
    f.presa(fv, "ferro", "Spine1", tom=.5)


def ombro_direito(f):
    for k, o in enumerate(("RightOmbro", "RightOmbro", "RightArm")):
        par(f, ombreira(k), "couro_negro", "Right", o, tom=(.3, .5, .2)[k])
    f.presa(espelha(rebites_ombreira()), "ferro", "RightOmbro", tom=.5)
    f.presa(espelha(correia_ombreira()), "couro_castanho", "RightArm", tom=.5)
