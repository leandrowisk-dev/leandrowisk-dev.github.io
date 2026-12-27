"""O que é fixo na classe: crânio, queixada, elmo, camal, crina, crista, topete e as três brasas. E o encaixe `cabeca`."""
import math

import numpy as np

import campo as C
import cavalo as K
import pecas as P
import sem_cavalo_b as S
from armadura import tronco
from campo import liso, ruido
from chapas import Malha, anel, limpa, reparte, soma, vara
from comum import A3, Parte, assenta, giro, pedra, reduz_malha, um, unit
from forja import Carta, chapa, forma, revolto

CORPO, CABECA = "corpo", "cabeca"
ESCALA = 1.24                                                         # 1,32 no desenho; teto. Olhos sempre no mesmo sítio
ANGULO = 62                                                           # mm (do crânio) a mais que o ângulo da queixada sobe
ALTA = 54                                                             # mm (do crânio): altura das mechas da crista
DESCE = 19                                                            # graus que o focinho baixa (29 no desenho): dá folga aos dentes
OLHOS = (0, -135, 1858)                                               # mm no descanso do desenho: 7 mm à frente do que estava (com 20 o focinho passava de 0,52)
LIMPO = np.array([1, 1, 1.2])


CURTO = .15                                                           # quanto o focinho encolhe, da órbita para baixo


def encurta(p):
    """Focinho mais curto e a ponta mais fina na mesma proporção; testa, órbitas e largura das faces não mudam."""
    p = np.array(p, float)
    y = p[..., 1]
    d = np.maximum(-44 - y, 0)                                        # para lá da beira da órbita
    e = d * d / (d + 26)                                              # entra devagar
    u = np.clip(d / 360, 0, 1)
    p[..., 0] *= 1 - .14 * u
    p[..., 2] = 12 + (p[..., 2] - 12) * (1 - .16 * u)
    t = np.maximum(y - 100, 0)                                        # a nuca, escondida pela crina, também recua um pouco
    p[..., 1] = y + CURTO * 1.07 * e - .30 * t * t / (t + 20)
    return p


class Cranio:
    """Leva pontos do crânio (mm) para o descanso do modelo (m)."""

    def __init__(s, e):
        R, t, h = e.d.quadro("Head")
        s.M = giro((1, 0, 0), DESCE) * ESCALA
        s.t = (np.asarray(OLHOS) / 1000 - h) @ R.T + t - s.M @ (A3(0, 0, 116) / 1000)

    def __call__(s, p):
        return encurta(np.asarray(p, float)) / 1000 @ s.M.T + s.t

    def malha(s, M):
        return Malha(s(M.V), M.F)


# --------------------------------------------------------------------------
# Osso e queixada
# --------------------------------------------------------------------------
def cranio(leva, alvo=1800):
    """Do campo do conceito: malha regular, reduzida com a órbita, os dentes e o nariz protegidos, e assente outra vez na forma."""
    o = K.cranio(1.5)
    V = o.V * 1000
    q = V.copy()
    q[:, 0] = np.abs(q[:, 0])
    pr = np.full(len(V), .55)                                         # 1 = reduz à vontade
    pr[V[:, 2] < 95] = .75
    d = np.linalg.norm(q - K.ORB * LIMPO, axis=1)
    pr[(d < 62) & (d > 18)] = .30
    pr[(V[:, 1] < -330)] = .35
    pr[(V[:, 2] < 25) & (V[:, 1] < -355)] = .15
    pr[(q[:, 0] < 40) & (V[:, 1] > 60)] = .9                           # nuca: sob a crina
    pr[(V[:, 2] < 40) & (V[:, 1] > -30)] = 1.0                         # base: contra o elmo
    M = reduz_malha(V, o.F, alvo, protege=pr)
    X = M.V.astype(np.float32)
    for _ in range(3):                                                # volta a assentar na forma
        v = K._cranio(X)
        g = np.stack([K._cranio(X + C.v3(a)) - K._cranio(X - C.v3(a)) for a in np.eye(3)], 1) / 2
        X = X - (np.clip(v, -2, 2) / np.maximum((g * g).sum(1), .3))[:, None] * g
    # a parede da órbita é escura até à beira
    ce = X[M.F].mean(1)
    ce[:, 0] = np.abs(ce[:, 0])
    k = ce - K.ORB * LIMPO
    fu = k @ K.ORD
    ra = np.linalg.norm(k - fu[:, None] * K.ORD, axis=1)
    esc = (ra < 36) & (fu < 7) & (fu > -80)
    return [Parte(n, CORPO, c, leva.malha(_so(X, M.F[q])), {"Head": 1}, quina=42) for n, c, q in (("cranio", "osso", ~esc), ("orbitas", "negro", esc))]


def _so(V, F):
    us, inv = np.unique(F, return_inverse=True)
    return Malha(V[us], inv.reshape(-1, 3))


def _queixada():
    """`queixada_b` do conceito, com a beira de baixo 0,03 mais alta atrás."""
    y, v = np.linspace(-352, 74, 170), np.linspace(0, 1, 80)
    kt = [-352, -300, -200, -80, 0, 40, 74]
    x = np.interp(y, kt, [22, 31, 46, 66, 80, 86, 88])
    zt = np.interp(y, kt, [-58, -52, -46, -42, -34, 6, 40])
    zb = np.interp(y, kt, [-80, -82, -84, -90, -144 + ANGULO, -142 + ANGULO, -112 + ANGULO * .5])
    k = 13 * (1 - np.abs(v - .52) / .52)
    G = np.stack([x[:, None] + k[None] - 9 * v[None], np.repeat(y[:, None], 80, 1), zt[:, None] + (zb - zt)[:, None] * v[None]], -1)
    c = Carta(G, np.stack([0 * y, y, (zt + zb) / 2], -1)[:, None], 40)
    pol = [(-348, -60), (-300, -54), (-200, -49), (-90, -45), (-14, -42), (18, -12), (34, 28), (66, 30), (66, -50 + ANGULO * .5), (54, -104 + ANGULO * .8), (16, -137 + ANGULO), (-34, -127 + ANGULO), (-110, -86), (-200, -81), (-300, -80), (-348, -76)]
    return chapa(c, lambda q: forma(q.y, q.z, pol, 7), esp=6, rolo=5, chanfro=11, cai=4, martelo=.3)


def queixada(leva):
    M = limpa(_queixada, n=20, miolo=10, aros=2)
    r = [Parte(f"queixada_{l}", CORPO, "ferro", leva.malha(q), {"Head": 1}) for l, q in (("E", M), ("D", M.espelho()))]
    ce = np.array([(0, 66, -48), (0, -40, -68), (0, -160, -66), (0, -262, -64)], float)
    sec = [[(a * math.cos(q), b * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 6, endpoint=False)] for a, b in ((66, 40), (56, 32), (38, 20), (24, 11))]
    r.append(Parte("goela", CORPO, "negro", leva.malha(vara(ce, np.repeat([[0, 0, 1.0]], 4, 0), sec)), {"Head": 1}, quina=80))
    return r


def brasas(e, leva):
    """Brasa funda nas órbitas, atrás e em baixo; sob os dentes; e nas costas, dentro de uma cova escura."""
    r = []
    for s, l in ((1, "E"), (-1, "D")):
        o = K.ORB * [s, 1, 1.2]
        d = unit(K.ORD * [s, 1, 1])
        c = o - d * 30 + A3(-4 * s, 15, -7)                              # parede de trás e de baixo: é a que se vê de frente
        r.append(Parte("brasa_olho_" + l, CORPO, "brasa", leva.malha(pedra(c, (20, 17, 19), 3 + s)), {"Head": 1}, quina=20))
    r.append(Parte("brasa_dentes", CORPO, "brasa", leva.malha(pedra((0, -124, -40), (35, 112, 11), 4)), {"Head": 1}, quina=20))
    p, n = tronco("tras").perto((-P.COVA1[0], 130, P.COVA1[1]))
    r += um(e, "brasa_costas", CORPO, "brasa", pedra(p - n * 30, (62, 20, 80), 5), "Spine2", quina=20)
    x = unit(np.cross((0, 0, 1), n))
    q = np.linspace(0, 2 * math.pi, 10, endpoint=False)
    aro = [p + x * 100 * math.cos(a) + A3(0, 0, 118) * math.sin(a) - n * 4 for a in q]
    V = np.array(aro + [p - n * 62])
    F = [(i, (i + 1) % 10, 10) for i in range(10)]
    r += um(e, "cova_costas", CORPO, "negro", Malha(V, F), "Spine2")
    return r


# --------------------------------------------------------------------------
# Elmo e camal
# --------------------------------------------------------------------------
def elmo(e):
    r = um(e, "elmo", CORPO, "ferro", anel(S.elmo_b, colunas=12, linhas=4, pos=(.25, .5, .72, .87), cima=False), "Head")
    c = revolto([(1676, 0, -46, 76, 70, 70), (1640, 0, -42, 73, 67, 72), (1606, 0, -34, 77, 70, 78), (1580, 0, -30, 92, 78, 88), (1556, 0, -27, 138, 92, 100), (1536, 0, -26, 168, 100, 104)][::-1], passo=2.2)
    m, n = c.g.shape[:2]
    li, co = np.linspace(0, m - 1, 6).astype(int), np.linspace(0, n - 1, 14, endpoint=False).astype(int)
    G = c.g[li][:, co]
    F = []
    for i in range(5):
        for j in range(14):
            a, b, d, f = i * 14 + j, i * 14 + (j + 1) % 14, (i + 1) * 14 + (j + 1) % 14, (i + 1) * 14 + j
            F += [(a, b, d), (a, d, f)] if (i + j) % 2 else [(a, b, f), (b, d, f)]
    M = Malha(G.reshape(-1, 3), F)
    cr = np.cross(M.V[M.F[:, 1]] - M.V[M.F[:, 0]], M.V[M.F[:, 2]] - M.V[M.F[:, 0]])
    if (cr * (M.V[M.F].mean(1) - [0, -35, 1600])).sum() < 0:
        M.F = M.F[:, ::-1]
    M = assenta(e, M, "Neck")
    z = M.V[:, 2]
    h, s = liso(1.725, 1.765, z), liso(1.695, 1.645, z)
    r.append(Parte("camal", CORPO, "malha", M, {"Head": h, "Neck": (1 - h) * (1 - s), "Spine2": s}, quina=80))
    return r


# --------------------------------------------------------------------------
# Crina: mechas de fita grossa, com aresta e ponta
# --------------------------------------------------------------------------
def mecha(pts, raios, linhas=7, achata=.42, torce=0.0, ref=(0, 1, 0), sem=0, lados=3):
    """pts (k x 3, m); raios na raiz, a meio e na ponta. Secção em lâmina: duas faces por fora com aresta, uma por dentro."""
    rg = np.random.default_rng(sem)
    c = C.curva(np.asarray(pts, float) * 1000, 6) / 1000
    t = np.linspace(0, 1, linhas) ** .92
    c = reparte(c, t)
    R = np.interp(t, [0, .22, .50, .78, .93, 1], [raios[0], raios[1], raios[1] * .80, raios[1] * .42, raios[1] * .17, raios[2]])
    R = R * (1 + rg.uniform(-.08, .08, linhas))
    T = unit(np.gradient(c, axis=0))
    N = unit(np.asarray(ref, float) - T * (T @ np.asarray(ref, float))[:, None])
    B = np.cross(T, N)
    an = torce * t + rg.uniform(-.25, .25)
    N = N * np.cos(an)[:, None] + B * np.sin(an)[:, None]
    f = rg.uniform(-.35, .35)
    if lados == 3:
        sec = np.array([(-1, -.25), (f, 1), (1, -.25)])
    else:
        sec = np.array([(-1, -.2), (-.35, .8), (.4, 1), (1, -.2)])
    return vara(c, N, np.array([sec * [q, q * achata] for q in R]), tampa=(False, True)), np.repeat(t, len(sec)).tolist() + [1.0]


def alto_do_cranio(y):
    return 1.2 * np.interp(y, [f[0] for f in K.FATIAS], [f[1][0][1] for f in K.FATIAS])


def crista(leva):
    """Crina curta em pé no alto do crânio, em leque desigual: três fiadas de mechas que se cobrem, as do meio mais altas.
    Estreita, para não fazer cabeça de brinquedo na câmera do jogo; até 0,04 acima da nuca."""
    rg = np.random.default_rng(11)
    out = []
    for fi, (l, k, n) in enumerate(((0, 1.0, 9), (1, .84, 7), (-1, .84, 7))):
        for i, y in enumerate(np.linspace(4, 188, n) + (0 if fi == 0 else 11)):
            u = i / (n - 1)
            alt = k * ALTA * (.66 + .34 * math.sin(math.pi * (.20 + .60 * u))) * rg.uniform(.72, 1.10)
            z = lambda q: float(alto_do_cranio(min(y + q, 205))) - max(0, y + q - 200) * 1.9  # noqa: E731
            x, a = l * 9, l * rg.uniform(10, 24) + rg.uniform(-11, 11)
            pe = max(0, 1 - 1.7 * u) * rg.uniform(.5, 1)                    # as da frente ficam em pé, com a ponta para cima; as outras deitam-se
            cai = rg.uniform(.85, 1.4) * (1 - .42 * u)
            deita = [(x * .8, y - 8, z(-8) - 12), (x + a * .2, y + 4, z(4) + alt * .55), (x + a * .6, y + 24 * cai, z(24 * cai) + alt * .98), (x + a, y + 58 * cai, z(58 * cai) + alt * .92), (x + a * 1.35, y + 104 * cai, z(104 * cai) + alt * .50)]
            ergue = [(x * .8, y - 8, z(-8) - 12), (x + a * .3, y - 12, z(-8) + alt * .30), (x + a * .7, y - 6, z(0) + alt * .62), (x + a * 1.2, y + 8, z(8) + alt * .92), (x + a * 1.9, y + 32, z(30) + alt * 1.02)]
            pts = [leva(A3(*p) * (1 - pe) + A3(*q) * pe) for p, q in zip(deita, ergue)]
            out.append(mecha(pts, (.015, rg.uniform(.0105, .0205), .0005), 6, .30, rg.uniform(-.25, .25), ref=(l * 1.0 + .35 * (i % 2 - .5), -.5 * pe, .7), sem=i + 20 * fi)[0])
    return [Parte("crista", CORPO, "crina", soma(out), {"Head": 1}, quina=100)]


def topete(leva):
    """Seis mechas desiguais, caídas entre as órbitas sem as tapar."""
    out, w = [], []
    for i, (x, comp, r, ent, tor) in enumerate(((-26, 92, .0100, -9, .5), (-15, 158, .0140, 5, -.6), (-3, 112, .0085, -10, .9), (5, 176, .0130, 9, -.3), (17, 128, .0145, 4, .7), (27, 80, .0085, 12, -.8))):
        y = 58 - (i % 2) * 10
        pts = [(x * .7, y, 172), (x * .95, y - 26, 194 - (i % 3) * 4), (x + ent * .4, y - 26 - comp * .34, 190), (x + ent, y - 26 - comp * .68, 180 - .02 * comp), (x + ent * 1.9, y - 26 - comp, 172 - .05 * comp)]
        M, t = mecha([leva(p) for p in pts], (r * .9, r * 1.1, .0006), 6, .42, tor, ref=(0, -.3, 1), sem=40 + i)
        out.append(M)
        w += t
    w = np.clip((np.array(w) - .22) / .5, 0, 1)
    return [Parte("topete", CORPO, "crina", soma(out), {"Head": 1 - w, "sec_topete": w + 1e-9}, quina=100)]


def crina(e, leva):
    """Da nuca às espáduas, em cascata; cai para a esquerda dele e deixa a brasa à vista. Mechas compridas que acabam em fio,
    de larguras desiguais: as largas por baixo, as médias a cobrir as juntas, os fios por cima."""
    rg = np.random.default_rng(8)
    b = lambda x, y, z: assenta(e, Malha([(x, y, z)], [(0, 0, 0)]), "Spine2").V[0]  # noqa: E731
    n0, n1 = leva((0, 208, 122)), b(0, 116, 1560)
    out, t_, u_ = [], [], []

    def poe(u, x, comp, raio, fora, raiz=.40, sem=0, linhas=7, gira=.35):
        lado = np.sign(x) or 1
        a = n0 * (1 - u) + n1 * u + A3(0, .030, 0) * math.sin(math.pi * u) + A3(.012 * lado, fora * .3, 0)
        k = comp * .80 / .5
        dx = rg.uniform(-.014, .020) * lado
        pts = [a, a + A3(x * .40, .040 + fora, -.016 * k), a + A3(x * .92, .056 + fora, -.12 * k), a + A3(x * 1.16, .062 + fora + .014 * (1 - u), -.34 * k),
               a + A3(x * 1.20 + dx * .4, .080 + fora + .010 * (1 - u), -.58 * k), a + A3(x * 1.16 + dx, .108 + fora, -.84 * k)]
        M, t = mecha(pts, (raio * raiz, raio, .0005), linhas, .34, rg.uniform(-gira, gira), ref=(.30 * lado, 1, .1), sem=sem)
        out.append(M)
        t_.extend(t)
        u_.extend([u] * len(t))
    abre = lambda u: (.036 + .136 * (1 - u) ** .8 * min(1, .45 + 4 * u))  # noqa: E731
    for i in range(12):                                               # fundo: largas
        u = i / 11
        d = i % 4 == 2
        poe(u, -.42 * abre(u) if d else abre(u) * rg.uniform(.45, 1.05), rg.uniform(.42, .54) * (1 - .30 * u) * (.60 if d else 1), rg.uniform(.030, .040), 0, sem=70 + i)
    for i in range(16):                                               # meio: a cobrir as juntas
        u = (i + .5) / 16
        d = i % 5 == 3
        poe(u, -.36 * abre(u) if d else abre(u) * rg.uniform(.10, 1.12), rg.uniform(.38, .60) * (1 - .32 * u) * (.62 if d else 1), rg.uniform(.016, .029), .010, sem=100 + i)
    for i in range(3):                                                # a tapar a nuca
        poe(.02 + .08 * i, (-.012, .020, .004)[i], .34, .032, .012, sem=130 + i, linhas=6)
    for i in range(12):                                               # fios soltos
        u = rg.uniform(.0, .85)
        d = i % 5 == 1
        poe(u, -.40 * abre(u) if d else abre(u) * rg.uniform(.0, 1.22), rg.uniform(.42, .66) * (1 - .32 * u) * (.6 if d else 1), rg.uniform(.007, .013), .017, sem=170 + i, linhas=6, gira=.6)
    t, u = np.array(t_), np.array(u_)
    solto = liso(.42, .86, t)
    ponta = liso(.66, 1.0, t)
    he, sp = liso(.42, .10, u), liso(.52, .88, u)
    ne = 1 - he - sp
    raiz = {"Head": he, "Neck": ne, "Spine2": sp}
    # quatro influências: a raiz mistura duas, a ponta outras duas
    W = {o: w * (1 - solto) for o, w in raiz.items()}
    W["sec_crina_1"], W["sec_crina_2"] = solto * (1 - ponta), solto * ponta
    return [Parte("crina", CORPO, "crina", soma(out), W, quina=100)]


# --------------------------------------------------------------------------
# Encaixe `cabeca`
# --------------------------------------------------------------------------
def testeira(leva):
    M = limpa(S.testeira, n=20, miolo=6, aros=2, tol=.6)
    return [Parte("testeira", CABECA, "ferro", leva.malha(M), {"Head": 1})]


def nuca(e):
    r = []
    for k, o in enumerate(("Head", "Head", "Neck")):
        r += um(e, f"nuca_{k}", CABECA, "ferro_pardo" if k == 2 else "ferro", limpa(P.nuca1, k, n=13, miolo=8, aros=3), o)
    return r


def corpo(e):
    leva = Cranio(e)
    return cranio(leva) + queixada(leva) + elmo(e) + brasas(e, leva) + crista(leva) + topete(leva) + crina(e, leva)


def cabeca(e):
    return testeira(Cranio(e)) + nuca(e)
