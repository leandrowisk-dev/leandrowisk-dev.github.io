"""Os anéis, as juntas e as peças pequenas do lobo, para a malha da família canina (animais/canino.py)."""
from __future__ import annotations

import types

import numpy as np

from animais import canino as C
from animais.forma import liso
from .forma import CAB_D, CAB_O, CAB_U, DEDOS, PATAS, X, cab, forma

LABIO = ([60, 104, 130, 158, 190, 216, 234, 247], [-29, -30, -29.5, -28, -26, -22.5, -18.5, -16])     # altura da linha da boca ao longo da cabeça
SO_CORPO = ["tronco", "pescoco", "cranio", "focinho", "faces"]
SO_CABECA = ["cranio", "focinho"]


def _seg(p, a, b):
    """Distância no plano YZ a um osso."""
    p, a, b = np.asarray(p, float)[1:], np.asarray(a, float)[1:], np.asarray(b, float)[1:]
    t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - a - t * (b - a)), t


class Peso:
    """Pesos do tronco, do pescoço e da cabeça pela posição ao longo da coluna, mais escápula, úmero e fêmur onde passam por baixo da pele."""

    def __init__(self, oss):
        self.o = oss
        c = [oss.cab["pelvis"], oss.cab["lombo"], oss.cab["peito"], oss.cab["pescoco_1"], oss.cab["pescoco_2"], oss.cab["cabeca"], oss.pta["cabeca"]]
        self.c = np.array(c)[:, 1:]
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.c, axis=0), axis=1))]
        self.meia = [75, 80, 58, 45, 34]

    def base(self, y, z):
        p, m = np.array([y, z]), (9e9, 0)
        for i, (a, b) in enumerate(zip(self.c[:-1], self.c[1:])):
            t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            d = np.linalg.norm(p - a - t * (b - a))
            m = min(m, (d, self.s[i] + t * (self.s[i + 1] - self.s[i])))
        return C.pesos_corrente(self.o, ["pelvis", "lombo", "peito", "pescoco_1", "pescoco_2", "cabeca"], list(zip(self.s[1:-1], self.meia)), m[1])

    def __call__(self, p, w):
        p = np.asarray(p, float)
        l_, x, o = "_E" if p[0] >= 0 else "_D", abs(p[0]), self.o
        out = dict(w)
        s, h = (p - CAB_O) @ CAB_D, (p - CAB_O) @ CAB_U
        if w.get("cabeca", 0) > .3:                          # a garganta fica com o pescoço quando a cabeça sobe
            out = C.mistura(out, {"pescoco_2": 1.}, .55 * float(liso(-25, -75, h) * liso(75, 15, s)))
        tronco = w.get("peito", 0) + w.get("pescoco_1", 0) * .6 + w.get("lombo", 0) * .4
        d, _ = _seg(p, o.cab["escapula_E"] + [0, 0, 25], o.pta["escapula_E"])
        e = .88 * liso(118, 38, d) * liso(2, 40, x) * min(tronco, 1) * liso(385, 450, p[2])
        d, _ = _seg(p, o.cab["umero_E"], o.pta["umero_E"])
        u = .38 * liso(80, 22, d) * liso(35, 80, x) * min(tronco, 1)
        d, _ = _seg(p, o.cab["femur_E"] + [0, 0, 15], o.pta["femur_E"])
        f = .50 * liso(125, 30, d) * liso(18, 70, x) * (w.get("pelvis", 0) + w.get("lombo", 0))
        for n, q in ((f"femur{l_}", f), (f"escapula{l_}", e), (f"umero{l_}", u)):
            if q > .01:
                out = C.mistura(out, {n: 1.}, q)
        return out


def _anel_da_cabeca(f, s, hc, th, jl, inc=None):
    """O anel na cabeça, com o ângulo do beiço acertado para cair na linha da boca."""
    c = cab(s, hc)
    if inc is not None:                                      # atrás do canto da boca o anel vai rodando até ao do pescoço
        return (*c[1:], inc, np.array(th, float))
    a, b = 92., 150.
    alvo = np.interp(s, *LABIO)
    for _ in range(14):
        m = (a + b) / 2
        p = C.anel(f, c, CAB_U, X, [m], SO_CORPO)[0]
        a, b = (m, b) if (p - CAB_O) @ CAB_U > alvo else (a, m)
    th = np.array(th, float)
    th[:jl + 1] *= m / th[jl]
    th[jl:] = m + (th[jl:] - th[jl]) * (180 - m) / (180 - th[jl])
    return (*c[1:], np.degrees(np.arctan2(CAB_U[1], CAB_U[2])), th)


def receita(f, oss, cheia):
    P = Peso(oss)
    if cheia:
        tt = [0, 8, 18, 30, 43, 56, 69, 81, 92, 112, 134, 156, 180]
        tc = [0, 10, 21, 33, 46, 60, 75, 91, 106, 126, 145, 163, 180]
        jl, j1, jt = 8, 11, 5
        tras = [(336, 590, -20), (304, 582, -14), (254, 577, -7), (208, 572, -3), (156, 566, 0), (112, 561, 0), (64, 557, 0), (14, 553, 0), (-38, 548, 0), (-90, 544, 1), (-140, 541, 2), (-184, 540, 6),
                (-214, 541, 11), (-264, 546, 17.7), (-292, 549, 17.7), (-338, 556, 25), (-383, 570, 32), (-410, 604, 34), (-434, 634, 26), (-455, 660, 18), (-472, 682, 13), (-491, 703, 9)]
        fura, frentes = {"perna": (1, 4, jl, j1), "braco": (12, 16, jl, j1)}, 21
        cabs = [(11, -8, 4), (29, -9, 1), (50, -9, -3), (72, -9, -8), (90, -9), (106, -10), (119, -11), (133, -12), (151, -13), (171, -13), (191, -13), (210, -12), (226, -10), (238, -7)]
        nb = 5
    else:
        tt = [0, 11, 24, 39, 55, 73, 91, 112, 134, 157, 180]
        tc = [0, 13, 27, 42, 60, 82, 106, 126, 145, 163, 180]
        jl, j1, jt = 6, 9, 4
        tras = [(336, 590, -20), (304, 582, -14), (218, 574, -4), (128, 564, 0), (70, 558, 0), (2, 552, 0), (-72, 546, 0), (-150, 541, 2),
                (-206, 541, 10), (-264, 546, 17.7), (-292, 549, 17.7), (-380, 568, 32), (-424, 624, 28), (-457, 667, 17), (-488, 701, 9)]
        fura, frentes = {"perna": (1, 3, jl, j1), "braco": (8, 11, jl, j1)}, 14
        cabs = [(13, -8, 3), (40, -9, -2), (72, -9, -8), (102, -10), (121, -12), (152, -13), (190, -13), (224, -10), (238, -7)]
        nb = 3
    R = types.SimpleNamespace(so_corpo=SO_CORPO, furos=fura, cauda_j=jt, labio_j=jl, cheia=cheia)
    R.aneis = [(y, z, inc, tt, P.base(y, z)) for y, z, inc in tras]
    y, z, inc, _, w = R.aneis[-1]
    R.aneis[-1] = (y, z, inc, (np.array(tt) + tc) / 2, w)
    for s, h, *q in cabs:
        y, z, inc, th = _anel_da_cabeca(f, s, h, tc, jl, *q)
        R.aneis.append((y, z, inc, th, P.base(y, z) if s < 50 else {"cabeca": 1}))
    R.livre = frentes
    R.boca = len(tras) + nb
    R.corte_cabeca = len(tras) - 1
    R.ilha = lambda k: "cabeca" if k >= R.corte_cabeca else "corpo"
    R.nome_parte = lambda k: "cabeca" if k >= R.corte_cabeca else "tronco"
    R.peso_corpo = P
    sb = cabs[nb][0]
    R.peso_queixo = lambda k: C.mistura({"cabeca": 1.}, {"queixo": 1.}, float(liso(sb - 12, sb + 26, cabs[k - len(tras)][0])))
    R.garganta = cab(sb - 14, -26)[1:]
    R.ceu, R.chao, R.beico, R.bico = 7., 7., 1.5, 7.
    R.nariz, R.mento = cab(249, 7), cab(240, -32)
    # cauda: centro, inclinação (0 = a frente do anel aponta para trás), peso
    q = [((362, 577), 32), ((392, 530), 26), ((414, 470), 17), ((429, 405), 9), ((437, 345), 4), ((441, 292), 0)]
    if cheia:
        q = [((346, 592), 42), ((366, 572), 34), ((384, 545), 28), ((400, 512), 22), ((413, 474), 17), ((423, 435), 11), ((430, 395), 8), ((436, 354), 4), ((439, 315), 2), ((441, 282), 0)]
    cc = np.array([oss.cab["cauda_1"], oss.cab["cauda_2"], oss.cab["cauda_3"], oss.pta["cauda_3"]])[:, 1:]
    sc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cc, axis=0), axis=1))]
    R.cauda = []
    for (y, z), i in q:
        s = np.interp(-z, -cc[:, 1], sc) - (0 if z < 605 else 20)
        R.cauda.append(((y, z), i, C.pesos_corrente(oss, ["pelvis", "cauda_1", "cauda_2", "cauda_3"], [(14, 40), (sc[1], 42), (sc[2], 42)], s)))
    R.cauda_ponta = (0, 442, 243)
    return R


def _w(**k):
    return {(n if n in ("peito", "pelvis", "lombo") else n + "_E"): v for n, v in k.items()}


def aneis_das_pernas(cheia):
    t = lambda y, z: np.array([z, -y], float)  # noqa: E731     do sentido do osso para a frente do anel
    B, PT = ["braco", "pata"], ["pata", "braco"]
    br = [((68, -284, 358), t(.30, -.95), _w(umero=.52, radio=.48), B), ((65, -288, 314), t(.06, -1), _w(umero=.08, radio=.92), B), ((60, -290, 236), t(-.04, -1), _w(radio=1.), B),
          ((57, -290, 162), t(-.04, -1), _w(radio=.90, mao=.10), B), ((55, -290, 131), t(-.12, -1), _w(radio=.5, mao=.5), B), ((55, -295, 101), t(-.22, -.97), _w(radio=.08, mao=.92), B),
          ((55, -309, 52), t(-.52, -.85), _w(mao=.62, dedos_mao=.38), B), ((57, -334, 25), t(-.93, -.36), _w(mao=.05, dedos_mao=.95), PT), ((59, -364, 17), t(-1, -.06), _w(dedos_mao=1.), PT)]
    pe = [((71, 226, 404), t(-.16, -.98), _w(femur=.86, tibia=.14), ["perna"]), ((74, 216, 352), t(.16, -.98), _w(femur=.48, tibia=.52), ["perna"]), ((71, 244, 303), t(.46, -.88), _w(femur=.08, tibia=.92), ["perna"]),
          ((66, 286, 242), t(.52, -.85), _w(tibia=1.), ["perna"]), ((62, 318, 204), t(.48, -.88), _w(tibia=.78, metatarso=.22), ["perna"]), ((61, 332, 173), t(.22, -.97), _w(tibia=.40, metatarso=.60), ["perna"]),
          ((60, 329, 136), t(-.10, -1), _w(tibia=.06, metatarso=.94), ["perna"]), ((60, 319, 84), t(-.13, -1), _w(metatarso=1.), ["perna"]), ((60, 309, 46), t(-.52, -.85), _w(metatarso=.58, dedos_pe=.42), ["perna", "pata"]),
          ((61, 290, 23), t(-.93, -.36), _w(dedos_pe=1.), ["perna", "pata"]), ((63, 268, 16), t(-1, -.06), _w(dedos_pe=1.), ["perna", "pata"])]

    def mais(L, onde):
        out = []
        for i, a in enumerate(L):
            out.append(a)
            if cheia and i in onde:
                b = L[i + 1]
                out.append((tuple((np.array(a[0]) + b[0]) / 2), a[1] / np.linalg.norm(a[1]) + b[1] / np.linalg.norm(b[1]), C.mistura(a[2], b[2], .5), a[3]))
        return [(*x, None) for x in out]
    m = (lambda p, t: C.mistura(_w(peito=.38, escapula=.44, umero=.18), _w(umero=1.), float(liso(-.1, .95, t))))
    n = (lambda p, t: C.mistura(_w(pelvis=.72, femur=.28), _w(femur=1.), float(liso(-.05, .95, t))))
    tb, tp = ([.25, .5, .75], [.2, .4, .6, .8]) if cheia else ([.25, .5, .75], [.25, .5, .75])
    return dict(braco=(mais(br, (0, 1, 2, 5, 6, 7)), [(q, m) for q in tb]), perna=(mais(pe, (1, 2, 6, 8, 9)), [(q, n) for q in tp]))


# ---- peças pequenas ---------------------------------------------------------
def orelha(ob, lado, cheia):
    """Concha grossa de ponta redonda, aberta para a frente e um pouco para fora."""
    c, t = np.array([60, -540, 778.]), np.array([84, -546, 852.])
    U = (t - c) / np.linalg.norm(t - c)
    F = np.array([.50, -.87, 0])
    F -= U * (F @ U)
    F /= np.linalg.norm(F)
    L = np.cross(F, U)
    L *= np.sign(L[0])
    ks = [(-26, 40, 31, 6), (2, 38, 29, -4), (28, 32, 22, -10), (48, 22, 15, -7), (61, 11.5, 8, 0)] if cheia else [(-24, 40, 31, 6), (14, 36, 27, -8), (43, 25.5, 16, -8), (60, 12.5, 8, 0)]
    an = np.radians([0, 45, 90, 135, 180, 225, 270, 315] if cheia else [0, 60, 120, 180, 240, 300])
    ant, frente, tras = None, [], []
    nome = "orelha_E" if lado > 0 else "orelha_D"
    todos = []
    for h, w, g, cova in ks:
        P = []
        for a in an:
            x, y = np.cos(a), np.sin(a)                      # y > 0: costas da orelha
            P.append(c + U * h + L * w * x - F * (g * y if y >= 0 else cova * y * 1.0) + F * 4 * abs(x))
        v = ob.vert(np.array(P) * [lado, 1, 1], C.mistura({"cabeca": 1.}, {nome: 1.}, float(liso(-20, 34, h))))
        if ant:
            for i in range(len(an)):
                j = (i + 1) % len(an)
                ob.face([ant[i], ant[j], v[j], v[i]], nome, "orelha" if i < len(an) // 2 else "orelha_dentro")
        ant = v
        todos.append(v)
    p = ob.vert((c + U * 66) * [lado, 1, 1], {nome: 1.})[0]
    for i in range(len(an)):
        ob.face([ant[i], ant[(i + 1) % len(an)], p], nome, "orelha" if i < len(an) // 2 else "orelha_dentro")
    m = len(an) // 2
    ob.corte([v[0] for v in todos])
    return [v[m] for v in todos]


OLHO = dict(s=119., h=22, x=36., comp=12.5, alto=5.4, sobe=27.)           # centro, meio comprimento, meia altura, inclinação


def eixos_do_olho(f):
    c = f.encostar(cab(OLHO["s"], OLHO["h"], OLHO["x"])[None], 8)[0]
    n = f.grad(c[None])[0]
    a = np.radians(OLHO["sobe"])
    e = -CAB_D * np.cos(a) + CAB_U * np.sin(a)               # do canto do nariz para o canto de fora: sobe para trás
    e -= n * (e @ n)
    e /= np.linalg.norm(e)
    b = np.cross(n, e)
    return c, n, e, b * np.sign(b[2])


def olho(ob, f, lado, cheia):
    c, n, e, b = eixos_do_olho(f)
    k = 10 if cheia else 6
    a = np.arange(k) * 2 * np.pi / k
    r = []
    for q, sai in ((1., .2), (.55, 2.4)) if cheia else ((1., .2),):
        P = c + np.cos(a)[:, None] * e * OLHO["comp"] * q + np.sin(a)[:, None] * b * OLHO["alto"] * q
        P = f.encostar(P, 4) + n * sai
        r.append(ob.vert(P * [lado, 1, 1], {"cabeca": 1.}))
    if cheia:
        ob.faixa(r[0], r[1], "olho", "olho")
    ob.leque(r[-1], ob.vert((f.encostar(c[None], 3)[0] + n * 3.0) * [lado, 1, 1], {"cabeca": 1.})[0], "olho", "olho")


def dentes(ob, cheia):
    """Quatro caninos e dois arcos de dentes; a língua."""
    q = {"queixo": 1.}
    for lado in (1, -1):
        for s, h0, comp, x, w in ((220, -18, -19, 22, {"cabeca": 1.}), (227, -29, 16, 18.5, q)):
            b = [cab(s + 5, h0, x), cab(s - 5, h0, x + 2.5), cab(s - 4, h0, x - 4)]
            v = ob.vert(np.array(b) * [lado, 1, 1], w)
            p = ob.vert(cab(s - 5, h0 + comp, x + .5) * [lado, 1, 1], w)[0]
            ob.leque(v, p, "dente", "dente")
    ss = [126, 158, 194, 224] if not cheia else [118, 138, 158, 178, 196, 212, 225]
    for cima, w in ((True, {"cabeca": 1.}), (False, q)):
        A, B = [], []
        cam = [(s, 1) for s in ss] + [(s, -1) for s in ss[::-1]]
        for s, l_ in cam:
            x = float(np.interp(s, [105, 158, 190, 220, 238], [33, 32, 30, 24, 16])) - (0 if cima else 3.5)
            hl = np.interp(s, *LABIO)
            A.append(cab(s, hl + (6 if cima else -8), x - 1.5) * [l_, 1, 1])
            B.append(cab(s, hl + (-6.5 if cima else 5), x) * [l_, 1, 1])
        a, b = ob.vert(A, w), ob.vert(B, w)
        for i in range(len(a) - 1):
            ob.face([a[i], a[i + 1], b[i + 1], b[i]], "dente", "dente_fora")
            if cheia or i in (0, len(a) - 2):
                c, d = (ob.vert([np.array(ob.V[q_]) * [.86, 1, 1] for q_ in (u[i], u[i + 1])], w) for u in (a, b))
                ob.face([d[0], d[1], c[1], c[0]], "dente", "dente_dentro")
    ls = [(112, 9), (145, 16), (182, 16), (212, 11)] if cheia else [(112, 10), (158, 17), (208, 11)]
    v = [ob.vert([cab(s, np.interp(s, *LABIO) - (5 if s < 205 else 3), x) for x in (-m, 0, m)], C.mistura({"cabeca": 1.}, q, float(liso(95, 140, s)))) for s, m in ls]
    for r in v:
        ob.V[r[1]] = ob.V[r[1]] + CAB_U * -1.5
    for a, b in zip(v[:-1], v[1:]):
        ob.faixa(a, b, "boca", "lingua", False)


def dedos(ob, cheia):
    """Quatro dedos por pata, enterrados no bloco: é o intervalo entre eles que se vê de cima."""
    k = 7 if cheia else 5
    an = np.radians(np.linspace(-28, 208, k))
    for (cx, y0, comp, larg, alto), osso in ((PATAS[0], "dedos_mao"), (PATAS[1], "dedos_pe")):
        a = np.radians(5.)
        d, x, z = np.array([np.sin(a), -np.cos(a), 0]), np.array([np.cos(a), np.sin(a), 0]), np.array([0, 0, 1.])
        for g, ate in DEDOS:
            c, q = np.array([cx, y0 + comp, 0]) + x * larg * g, larg * .124
            est = [(comp * .60, alto * .40, 1.), (comp * ate - 12, 13., 1.08), (comp * ate - 2, 10.5, .72)]
            for lado, l_ in ((1, "_E"), (-1, "_D")):
                w, ant = {osso + l_: 1.}, None
                parte = ("braco" if osso == "dedos_mao" else "perna") + l_
                for t, h, m in est if cheia else (est[0], est[1]):
                    P = [c + d * t + x * np.cos(e) * q * m + z * (.8 if t > alto * .9 and i in (0, k - 1) else max(.8, h + np.sin(e) * q * m)) for i, e in enumerate(an)]
                    v = ob.vert(np.array(P) * [lado, 1, 1], w)
                    if ant:
                        ob.faixa(ant, v, parte, parte, False)
                    ant = v
                ob.leque(ant, ob.vert((c + d * (comp * ate + (4 if cheia else 1)) + z * 7.) * [lado, 1, 1], w)[0], parte, parte, False)


def pontas(ob, f, cheia, peso):
    """Dezasseis mechas de malha, só onde quebram o contorno: (raiz, para onde, comprimento, meia largura, grossura)."""
    def pt(y, z, x):
        return np.array([x, y, z], float)
    # as últimas duas colunas: grossura e quanto se deita na pele (1 = de todo)
    L = [(pt(-352, 742, 30), (.10, .97, -.12), 60, 28, 5, 1.), (pt(-238, 725, 26), (.10, .97, -.05), 66, 32, 5, .93)]             # nuca; degrau da juba na cernelha
    L += [(pt(-272, 615, 108), (.05, .85, -.50), 58, 34, 5, .95)]                                                                # degrau da juba no ombro
    L += [(cab(-2, -46, 104), (.22, .86, -.48), 54, 25, 5, .985), (cab(4, -84, 80), (.12, .70, -.72), 46, 24, 5, .98)]             # leque das faces
    L += [(pt(-440, 480, 26), (.10, .30, -.95), 52, 30, 7, .90)]                                                                 # garganta
    L += [(pt(-232, 392, 90), (.05, .90, -.42), 34, 20, 6, .93)]                                                                 # atrás do cotovelo
    L += [(pt(443, 290, 13), (.10, .06, -1.), 54, 24, 11, .93)]                                                                  # fim da cauda
    for r, d, comp, meia, g, deita in L:
        for lado in (1, -1):
            p = f.encostar(r[None], 8)[0]
            n = f.grad(p[None])[0]
            d1 = np.array(d, float)
            d1 /= np.linalg.norm(d1)
            t = d1 - n * (d1 @ n) * deita
            t /= np.linalg.norm(t)
            b = np.cross(n, t)
            q, W = comp * (1 if lado > 0 else .92), None
            A = [p - t * 20 - b * meia * .8 - n * 17, p - t * 22 - n * 12, p - t * 20 + b * meia * .8 - n * 17]
            M = [p + t * q * .30 - b * meia * .84 - n * 5, p + t * q * .30 + n * g * .40, p + t * q * .30 + b * meia * .84 - n * 5]
            Z = p + t * q + n * g * .15
            W = peso(p, lado)
            a, m, z = (ob.vert(np.array(k).reshape(-1, 3) * [lado, 1, 1], W) for k in (A, M, Z))
            for i in range(3):
                j = (i + 1) % 3
                ob.face([a[i], a[j], m[j], m[i]], "ponta", "ponta")
                ob.face([m[i], m[j], z[0]], "ponta", "ponta")


def montar(cheia):
    """A malha inteira: dicionário com V, F (triângulos), ilha e parte por triângulo, W e cortes."""
    f, oss = forma(), C.Ossos()
    ob, R, L = C.Obra(oss), None, aneis_das_pernas(cheia)
    R = receita(f, oss, cheia)
    A, furo = C.tubo_do_corpo(ob, f, R, oss)
    P, meio = {}, len(A[0]) // 2
    for n in ("braco", "perna"):
        for lado, s in ((1, "_E"), (-1, "_D")):
            P[n + s] = C.perna(ob, f, A, furo[n], L[n][0], oss, lado, n + s, L[n][1])
            k = len(P[n + s][0])
            ob.corte([r[(3 * k // 4) % len(r)] for r in P[n + s]])
    cauda = C.rabo(ob, f, A[0], R, oss)
    ob.corte([r[(len(cauda[0]) // 2) % len(r)] for r in cauda])
    sup, inf, ce, ch = C.focinho(ob, A, R)
    ob.corte([a[meio] for a in A[:R.boca + 1]])
    pele = len(ob.F)
    n_pele = len(ob.V)
    for l_ in (1, -1):
        ob.corte(orelha(ob, l_, cheia))
        olho(ob, f, l_, cheia)
    dentes(ob, cheia)
    dedos(ob, cheia)
    V0, W0 = np.array(ob.V[:n_pele]), np.array(ob.W[:n_pele])

    def peso(p, lado):
        q = p * [lado, 1, 1]
        d = np.linalg.norm(V0 - q, axis=1)
        k = np.argsort(d)[:3]
        w = (W0[k] / np.maximum(d[k], 5)[:, None]).sum(0)
        w /= w.sum()
        return {o: float(w[i]) for o, i in oss.i.items() if w[i] > .02}
    pontas(ob, f, cheia, peso)
    V, W = np.array(ob.V), np.array(ob.W)
    # sentido das faces
    F = _virar(V, C.acertar_sentido(ob.F, V), ob.parte)
    # pesos macios em volta dos ombros e das virilhas
    q = np.zeros(len(V))
    perto = lambda p, r: np.exp(-(np.linalg.norm((np.abs(V) if p[0] else V) - p, axis=1) / r) ** 2)  # noqa: E731
    q = np.maximum(q, .55 * np.maximum(perto((80, -330, 490), 125), perto((75, 240, 530), 140)))
    q = np.maximum(q, .62 * np.maximum(perto((66, 325, 455), 105), perto((72, 292, 372), 75)))         # nádega: sem degraus com a perna esticada para trás
    q[n_pele:] = 0
    W = C.limitar(C.alisar_pesos(W, F, q, 6))
    T, de = C.triangular(V, F)
    # fora os vértices que nenhuma face usa
    usa = np.unique(T)
    novo = np.full(len(V), -1)
    novo[usa] = np.arange(len(usa))
    cortes = {tuple(sorted((int(novo[a]), int(novo[b])))) for a, b in ob.cortes}
    return dict(V=V[usa], F=novo[T], W=W[usa], de=de, ilha=np.array(ob.ilha)[de], parte=np.array(ob.parte)[de], cortes=cortes, oss=oss, forma=f)


def _virar(V, F, parte):
    """Sentido das chapas abertas: língua para cima, olho e dentes para fora."""
    F = list(F)
    for i, q in enumerate(parte):
        p = V[list(F[i])]
        n = np.cross(p[1] - p[0], p[2] - p[0]) if len(p) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
        c = p.mean(0)
        if q == "lingua":
            v = CAB_U
        elif q == "olho":
            v = np.array([np.sign(c[0]), -.4, .2])
        elif q in ("dente_fora", "dente_dentro"):
            v = (c - CAB_O - CAB_D * 150) * [1, 1, 0] * (1 if q == "dente_fora" else -1)
        else:
            continue
        if n @ v < 0:
            F[i] = F[i][::-1]
    return F


DENS = dict(corpo=1., cabeca=1.62, cauda=.92, olho=3.2, boca=.62, ceu=.62, chao=.62, dente=.75, ponta=.62, braco_E=1.08, perna_E=1.02, orelha_E=1.2, orelha_D=1.2)
JUNTAS = dict(braco_D="braco_E", perna_D="perna_E", orelha_D="orelha_E")
