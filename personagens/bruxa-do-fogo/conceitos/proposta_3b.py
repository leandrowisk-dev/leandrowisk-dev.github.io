"""Bruxa do Fogo, proposta 3b: os Pés de Fogo. A 3 sem a cauda. Conceito iluminado, não é o modelo do jogo.

    LACAIO_CACHE=<pasta> python3 proposta_3b.py --trab <pasta> [--so jogo contorno apagada grande prancha] [--escala .5] [--amostras 24]
"""
import argparse
import math
import pathlib

import numpy as np

import corpo_b as B
import base as Ba
import comum as K
import fogo as Fo
import proposta_3 as P3
import roupa as R
from base import A3, Pele, chapa, forma, giro, junta, liso, peca, rebite, revolto, rret, ruido, smax, tubo, unit

AZ, AFASTA, ALTO_CAM = 33, -1.50, 11                                      # câmera da imagem grande
PASSO, Y_DIR, Y_ESQ = .50, -.23, .27
FORCAS = (1.0, .74, .50, .26, .0)                                         # da pegada mais viva à que já só é fuligem


# --------------------------------------------------------------------------
# Peito e ombro
# --------------------------------------------------------------------------
PAINEL = [(66, 1468), (44, 1400), (10, 1300), (-44, 1218), (-100, 1130), (-108, 1070), (84, 1070), (146, 1170), (158, 1290), (150, 1400), (118, 1452)]
FECHO = ((84, 1392), (42, 1300), (-12, 1218), (-64, 1140))
GRAUS = 34


@peca
def painel():
    """Couro queimado cruzado por baixo da linha dos fechos: do ombro esquerdo à anca direita."""
    c = Pele(70)

    def corte(q):
        g = forma(q.x, q.z, PAINEL, 9)
        g = g + (3.0 * ruido(q.P, 24, 201) + 1.6 * ruido(q.P, 10, 202)) * liso(-24, -3, g)
        return smax(g, q.y + 30, 6)

    def extra(q):
        g = forma(q.x, q.z, PAINEL, 9)
        cin = liso(1230, 1130, q.z)
        return 3.2 * np.exp(-((g + 25) / 5) ** 2) - 3.4 * np.exp(-((g + 14) / 3.2) ** 2) + 3.2 * cin * R.vinca(q.P + np.stack([0 * q.x, 0 * q.x, q.x * .3], 1), (150, 150, 27), 203) + 2.4 * ruido(q.P, 75, 204)
    f, w = chapa(c, corte, sobe=17, esp=8, rolo=7, chanfro=12, cai=4, extra=extra, martelo=.7, sem=61)
    return f, w, (-170, -240, 1040), (195, 10, 1500), 2.1


def costura():
    """Ponto grosso de tira de linho, a direito sobre a orla do painel."""
    pe = Pele(70)
    out = []
    for lin in ([(66, 1418), (56, 1390), (25, 1294), (-30, 1206), (-84, 1124), (-93, 1090)], [(74, 1088), (131, 1176), (143, 1290), (137, 1380), (132, 1400)]):
        p = Ba.curva([(x, 0, z) for x, z in lin], 1.0)
        for i in range(8, len(p) - 24, 27):
            a, b = p[i], p[i + 15]
            n = unit(np.cross(b - a, (0, 1, 0)))
            tr = n * 3.0
            q, no = pe.assenta([(a[0] + tr[0], -165, a[2] + tr[2]), (b[0] - tr[0], -165, b[2] - tr[2])], 24.0)
            me = q.mean(0) + no.mean(0) * 4.5
            out.append(tubo([q[0] - no[0] * 5, q[0] + no[0] * 1.5, me, q[1] + no[1] * 1.5, q[1] - no[1] * 5], [3.0, 4.0, 4.4, 4.0, 3.0], 10, 1.6, quina=.4))
    return junta(out)


def _eixo(q, k):
    x0, z0 = FECHO[k]
    a = math.radians(GRAUS)
    return (q.x - x0) * math.cos(a) + (q.z - z0) * math.sin(a), -(q.x - x0) * math.sin(a) + (q.z - z0) * math.cos(a)


@peca
def chapas_fecho():
    """Quatro fechos de cobre batido: a chapa cravada no painel e o encaixe cravado no casaco, do outro lado da orla."""
    c = Pele(70)

    def corte(q):
        d = np.full(len(q.P), 99., np.float32)
        for k in range(4):
            u, v = _eixo(q, k)
            boca = 1.0 * np.sin(v / 7. + k) + .8 * np.sin(u / 9. + 2 * k)
            d = np.minimum(d, rret(u, v, 5, 60, -22, 22, 8) + boca)         # chapa
            d = np.minimum(d, rret(u, v, -52, -20, -17, 17, 8) + boca)      # encaixe
        return smax(d, q.y + 40, 5)

    def extra(q):
        e = 0
        for k in range(4):
            u, v = _eixo(q, k)
            e = e + 3.0 * np.exp(-((u - 26) / 22) ** 2 - (v / 15) ** 2)
        return e - 2.4 * np.clip(ruido(q.P, 16, 211), 0, 1.3)
    f, w = chapa(c, corte, sobe=25, esp=8, rolo=6, chanfro=9, cai=4, extra=extra, martelo=1.7, sem=62)
    return f, w, (-140, -260, 1080), (160, -20, 1450), 1.6


def ganchos():
    """O que segura: aro grosso que sai da chapa, passa a orla e prende no botão do encaixe."""
    pe = Pele(70)
    a = math.radians(GRAUS)
    out = []
    for x0, z0 in FECHO:
        at = lambda u, v: (x0 + u * math.cos(a) - v * math.sin(a), -165, z0 + u * math.sin(a) + v * math.cos(a))  # noqa: E731
        q, n = pe.assenta([at(8, 8), at(-16, 9), at(-38, 6), at(-42, 0), at(-38, -6), at(-16, -9), at(8, -8), at(14, 0)], 36.5)
        out.append(tubo(q, 3.6, 12, 2.0, fechado=True, quina=.5))
        b, m = pe.assenta([at(-35, 0), at(46, 12), at(46, -12)], 35)
        out += [rebite(b[0], m[0], 8.5, 11), rebite(b[1], m[1], 6, 5), rebite(b[2], m[2], 6, 5)]
    return junta(out)


def _ombro():
    return revolto([(104, 1350, -37, 90, 80, 78), (150, 1352, -37, 92, 82, 80), (200, 1349, -37, 84, 78, 76), (280, 1346, -37, 72, 70, 70)], eixo="x", passo=2.2)


@peca
def remate(k):
    """Ombro esquerdo: duas folhas de couro queimado, baixas, a de cima por fora."""
    c = _ombro()
    x0, x1 = ((110, 204), (184, 272))[k]
    cima = lambda q: np.clip((q.z - 1350) / 92., -1, 1)  # noqa: E731

    def corte(q):
        roi = 3.0 * ruido(q.P, 34, 221 + k) + 1.0 * ruido(q.P, 12, 223 + k)
        return smax(np.maximum(x0 - q.x, q.x - x1 - (30, 22)[k] * cima(q) - roi), 14 - 80 * (cima(q) + (.10, .0)[k]) + roi, 14)

    def extra(q):
        return 4 * np.exp(-((q.x - x1 - (30, 22)[k] * cima(q) + 17) / 4.5) ** 2) - 3 * np.exp(-((q.x - x1 - (30, 22)[k] * cima(q) + 25) / 3) ** 2) + 2.6 * ruido(q.P, 60, 225 + k) + 2 * R.vinca(q.P, (30, 60, 60), 227 + k)
    f, w = chapa(c, corte, sobe=(15, 5)[k], esp=8, rolo=7, chanfro=13, cai=6, extra=extra, martelo=.8, sem=63 + k)
    return f, w, (90, -170, 1240), (300, 95, 1490), 2.0


@peca
def cabeca_direita():
    """Ombro direito: a cabeça da manga em pregas de lã, centrada em cima do ombro."""
    c = revolto([(128, 1346, -37, 92, 78, 78), (160, 1350, -37, 98, 80, 80), (196, 1348, -37, 88, 76, 76), (250, 1346, -37, 70, 66, 66)], eixo="x", passo=2.2)
    cima = lambda q: np.clip((q.z - 1350) / 95., -1, 1)  # noqa: E731

    def corte(q):
        return smax(np.maximum(130 - q.x, q.x - 222 - 14 * cima(q)), 10 - 80 * (cima(q) + .12), 10)

    def extra(q):
        a = np.arctan2(q.y + 37, q.z - 1346)
        return 7 * np.clip(np.sin(a * 9.), 0, 1) ** .6 * liso(-.3, .4, cima(q)) * liso(228, 200, q.x)
    f, w = chapa(c, corte, sobe=0, esp=7, rolo=6, chanfro=10, cai=3, extra=extra, sem=65)
    return f, w, (105, -170, 1230), (265, 95, 1490), 2.0


def rebites_remate():
    """Dois cravos na folha de cima, junto ao pescoço, assentes na superfície."""
    c = _ombro()
    out = []
    for g in (58, -58):
        a = math.radians(g)
        y, z = -37 - 80 * math.sin(a), 1351 + 90 * math.cos(a)
        j = np.argmin((c.S[:, 0] - 130) ** 2 + (c.S[:, 1] - y) ** 2 + (c.S[:, 2] - z) ** 2)
        out.append(rebite(c.S[j].astype(float) + c.N[j] * 21, c.N[j], 9.5, 6))
    return junta(out)


# --------------------------------------------------------------------------
# Botas de brasa
# --------------------------------------------------------------------------
def altura_do_pe(tomba):
    """Altura do tornozelo (m) para o ponto mais baixo da sola tocar no chão."""
    V = R.bota().V / 1000. - A3(.178, -.020, .074)
    V = V[V[:, 2] < .02]
    return float(-(V @ giro((1, 0, 0), tomba).T)[:, 2].min()) + .003


def acende_botas(f):
    """Troca o couro da bota por carvão com fendas: fortes na sola e na biqueira, a sumir a meia canela."""
    V0 = R.bota().V
    z, y = V0[:, 2], V0[:, 1]
    f_ = np.maximum(liso(335, 30, z) ** .85 * .78, np.maximum(liso(46, 2, z), liso(-120, -215, y) * (z < 110)))
    for k, (V, N, F, at) in enumerate(f.grupos.pop("couro_bota")):
        at = dict(at, fenda=f_ * (1.0, .9)[k], carvao=liso(420, 240, z) * .9)
        f.grupos.setdefault("bota_brasa", []).append((V, N, F, at))


# --------------------------------------------------------------------------
# Figura
# --------------------------------------------------------------------------
def figura(Z, olhar=(0, -9, 1.3)):
    ps = B.pose_3b(altura_do_pe, Y_DIR, Y_ESQ)
    f = Ba.Figura(ps)
    R.comum(f, True, "ferrugem", "ferrugem_t")
    f.grupos.pop("linho_t")
    f.grupos.pop("ferrugem_t", None)
    acende_botas(f)
    g = R.corpete(3)
    f.justa(g, "ferrugem", tom=.4, carvao=np.maximum(R.chamusca(g, .9, 8), liso(1200, 1040, g.V[:, 2]) * .7), **R.tecido(g))
    for k, l in enumerate(("Left", "Right")):
        pcs = [(P3.canhao(k), "carvao")] + ([(cabeca_direita(), "ferrugem_t")] if k else [])
        for p, mat in pcs:
            f.presa(R.espelha(p) if k else p, mat, l + "Arm", tom=.4, carvao=R.chamusca(p, .8, k))
    for k, o in enumerate(("LeftOmbro", "LeftArm")):
        p = remate(k)
        f.presa(p, "couro_queimado", o, tom=(.4, .1)[k], carvao=liso(150, 262, p.V[:, 0]) * .7)
    f.presa(rebites_remate(), "cobre", "LeftOmbro", tom=.3, fuligem=np.full(len(rebites_remate().V), .5))
    f.justa(P3.gola_alta(), "couro_queimado", tom=.4)
    p = painel()
    f.justa(p, "couro_queimado", tom=.2, carvao=np.clip(.9 * liso(1240, 1090, p.V[:, 2]) + .35 * ruido(p.V.astype(np.float32), 60, 206), 0, 1))
    f.justa(costura(), "ponto", tom=.6)
    p = chapas_fecho()
    f.justa(p, "cobre", tom=.7, fuligem=np.clip(.56 + .35 * ruido(p.V.astype(np.float32), 30, 212), 0, 1))
    p = ganchos()
    f.justa(p, "cobre", tom=.5, fuligem=np.full(len(p.V), .40))
    f.justa(R.faixa(1056, 50, 24, 2), "correia", tom=.6)
    p = P3.chapa_cinto()
    f.justa(p, "cobre", tom=.4, fuligem=np.full(len(p.V), .42))
    # saia de lã carvão, fechada a toda a volta: mais comprida atrás, racha à frente da perna que avança
    col = R.colisor(ps, ["Hips", "Spine", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg"], .008, 18)
    comp = lambda q: 628 + 62 * np.cos(q) + 20 * np.sin(q * 2 + 1) + 12 * np.sin(q * 5)  # noqa: E731
    V, F, at = R.roda(ps, col, 1014, comp, abre=(.24, .16), preg=(10, .004, .052), fendas=((math.pi * 1.13, .20, .070), (math.pi * .42, .46, .024), (math.pi * 1.72, .44, .026)),
                      folga=13, sob=0, queima=.34, sem=3, dobra=15, vento=((.05, 1.0, .12), 190.0))[0]
    f.panos.append(("saia", V, F, "saia_la", at, 0))
    K.corpo_vivo(f, Z, olhar)
    K.cabeleira(f, Z, 0)
    f.palma = ps.p["RightHand"] + ps.R["RightHand"] @ A3(-.095, 0, -.045)
    return f


# --------------------------------------------------------------------------
# Lume: mão, pés, pegadas
# --------------------------------------------------------------------------
def solto(Z, p, curvas, sem, cel, luzes=(), rastro=False, **forma_):
    """Línguas desenhadas em metros à volta de p; o vento da passada já vem nas curvas."""
    q, c, lo = Fo.linguas(curvas, cel=cel, sem=sem, folga=.04, **{**Fo.FORMA, **forma_})
    antes = set(Z.bpy.data.objects)
    Fo.volume(Z, "chama", q, float(c[0]), p + lo, np.eye(3), "chama", 1.0)
    for d, w in luzes:
        Z.luz("POINT", p + A3(*d), None, w, .04, Z.lin(K.LUME), "luz_fogo")
    if rastro:
        for o in set(Z.bpy.data.objects) - antes:
            o["rastro"] = 1


def lume_do_pe(alto, longe):
    """Nasce no calcanhar e nos lados da sola, rasteiro e largo, e varre para trás (+y)."""
    a, l = alto, longe
    return [[(0, -.030, -.015, .036), (.004, .035, .0, .052), (-.006, .10 * l, .16 * a, .050), (.010, .17 * l, .42 * a, .038), (-.004, .22 * l, .72 * a, .022), (.012, .25 * l, 1.0 * a, .005)],
            [(-.045, -.07, -.022, .022), (-.062, -.01, -.010, .034), (-.066, .07 * l, .08 * a, .036), (-.050, .15 * l, .22 * a, .028), (-.064, .23 * l, .40 * a, .016), (-.050, .29 * l, .56 * a, .004)],
            [(.045, -.07, -.022, .022), (.060, -.01, -.010, .034), (.070, .06 * l, .10 * a, .037), (.052, .14 * l, .30 * a, .029), (.070, .20 * l, .52 * a, .016), (.058, .25 * l, .70 * a, .004)],
            [(0, .02, -.020, .030), (.02, .10 * l, .0, .036), (-.012, .20 * l, .05 * a, .030), (.012, .30 * l, .14 * a, .018), (0, .37 * l, .26 * a, .004)]]


def lume_da_pegada(alto, sem):
    """Três ou quatro línguas baixas e separadas ao longo da sola, deitadas para trás."""
    rg = np.random.default_rng(sem)
    out = []
    for k, (x, y, h) in enumerate(((.0, .03, 1.0), (.022, -.06, .74), (-.024, -.09, .62), (.0, -.15, .44))):
        h = h * alto * rg.uniform(.9, 1.1)
        r = .043 * (.55 + .45 * alto / .2) * (1.1 - .1 * k)
        s = rg.uniform(-.018, .018)
        out.append([(x, y, -.004, r), (x + s * .4, y + .012, .18 * h, r * 1.22), (x + s, y + .034, .46 * h, r * .95), (x + s * .5, y + .055, .76 * h, r * .5), (x + s * 1.6, y + .080, h, .004)])
    return out


def pegadas():
    """(x, y) do tornozelo de cada marca, da mais recente à mais velha: direita, esquerda, direita..."""
    return [((-.045, .042)[k % 2], Y_ESQ + PASSO * (k + 1), (-5, 6)[k % 2]) for k in range(len(FORCAS))]


def marca(Z, x, y, graus, forca, sem):
    """Decalque da pegada, rente ao chão."""
    lx, ly = np.meshgrid(np.arange(-150, 151, 5.), np.arange(-330, 151, 5.))
    P = np.stack([lx.ravel(), ly.ravel()], 1)
    pe = np.array([(p[0] - 178, p[1] + 20, p[4]) for p in R.PE])
    d = np.full(len(P), 1e3)
    for a, b in zip(pe[:-1], pe[1:]):
        t = np.clip(((P - a[:2]) @ (b[:2] - a[:2])) / ((b[:2] - a[:2]) ** 2).sum(), 0, 1)
        d = np.minimum(d, np.hypot(*(P - a[:2] - t[:, None] * (b[:2] - a[:2])).T) - a[2] - t * (b[2] - a[2]))
    m, n = lx.shape
    V = np.c_[P / 1000, np.zeros(len(P))] @ giro((0, 0, 1), graus).T + A3(x, y, .0072)
    g = Ba.grelha(m, n, False)
    Z.malha("fig_pegada", V, g, "pegada", dict(loc=np.c_[P / 1000, np.zeros(len(P))] + sem * 3.1, sola=d / 10, forca=np.full(len(P), forca)))


def rastro(Z, cel):
    for k, ((x, y, g), fo) in enumerate(zip(pegadas(), FORCAS)):
        marca(Z, x, y, g, fo, k + 1)
        if fo > .1:
            h = .075 + .125 * fo
            solto(Z, A3(x, y, .012), lume_da_pegada(h, 31 + k), 31 + k, cel, [((0, 0, .09), 2.6 * fo ** 1.4)], True, torce=(.010, .010, .005), solta=.09, come=.40)
            V, F, at = Fo.faulhas(np.array([[x, y, .05]]), int(9 * fo), 50 + k, .30, (0, .10, 0), .05)
            Z.malha("fig_faulha", V, F, "faulha", at)["rastro"] = 1


def lume(f, Z, cel=.003):
    ps = f.pose
    E = np.eye(3)
    Fo.acende(Z, f.palma + A3(0, 0, .03), E, [[(x * .6, y * .6, z, r * .62) for x, y, z, r in c] for c in Fo.TOCHA], 12, 1.75, 11., K.LUME, cel, (-.3, 0), 16, 1.2)
    for l, alto, longe, sem, w in (("Left", .27, 1.15, 5, 5.0), ("Right", .15, .85, 14, 3.0)):
        k = 1 if l == "Left" else -1
        h = ps.leva(l + "Foot", (k * .180, .030, .012))
        solto(Z, h, lume_do_pe(alto, longe), sem, cel, [((0, .12, .10), w), ((k * .12, -.05, .05), w * .3), ((-k * .11, -.12, .05), w * .25)], torce=(.013, .011, .006), solta=.12, come=.40)
        V, F, at = Fo.faulhas(np.array([h + [0, .10, .05]]), 14, sem, .45, (0, .30, 0), .05)
        Z.malha("fig_faulha", V, F, "faulha", at)
    rastro(Z, cel)


# --------------------------------------------------------------------------
# Cena e fotografias
# --------------------------------------------------------------------------
def cena(aceso=True, cel=.003):
    """A mesma cena das três, com mais três materiais."""
    import materia
    base = materia.materiais

    def mais():
        base()
        materia.couro("bota_brasa", "#2B2421", "#1E1A18", "#0F0D0C", "#5A4A3E", (.52, .80), fenda=True)
        materia.pegada()
        materia.pano_peca("ponto", "#A89880", "#7C6E5C", "#2E2620", 700.)
        materia.la("saia_la", "#3B302B", "#2A2421", "#1B1715", "#0B0908", "#6A3A28", trama=520)
    materia.materiais = mais

    class Prop:
        pass
    Prop.AZ = AZ
    Prop.figura = staticmethod(lambda Z, s, o: figura(Z, o))
    Prop.lume = staticmethod(lume)
    try:
        return K.cena(Prop, aceso, True, cel)
    finally:
        materia.materiais = base


class Lugar:
    """Onde fica a figura de costas: afasta-se de quem olha e o rastro vem para cá, a direito."""
    AZ, AFASTA = AZ, AFASTA


def _vira():
    d, f = K.direitos(AZ)
    v = -f * .999 - d * .02                                               # para onde fica o +y dela
    return math.degrees(math.atan2(-v[0], v[1]))


def chao(Z):
    """O terreiro, aplanado também ao longo dos dois rastros."""
    K.chao(Z, Lugar)
    c = Z.bpy.data.objects["chao"].data
    X = np.empty(len(c.vertices) * 3, np.float32)
    c.vertices.foreach_get("co", X)
    X = X.reshape(-1, 3)
    for o, g in ((A3(0, 0, 0), 0.0), (K.atras(Lugar), _vira())):
        q = (X - o) @ giro((0, 0, 1), g)
        y = np.clip(q[:, 1], -.4, 3.0)
        w = liso(.75, .35, np.hypot(q[:, 0], q[:, 1] - y))
        X[:, 2] = X[:, 2] * (1 - w) - .0085 * w
    c.vertices.foreach_set("co", X.ravel())
    c.update()
    # pedras fora do caminho
    pd = Z.bpy.data.objects.get("chao_pedras")
    if pd is not None:
        m = pd.data
        X = np.empty(len(m.vertices) * 3, np.float32)
        m.vertices.foreach_get("co", X)
        X = X.reshape(-1, 3)
        for o, g in ((A3(0, 0, 0), 0.0), (K.atras(Lugar), _vira())):
            q = (X - o) @ giro((0, 0, 1), g)
            X[(np.abs(q[:, 0]) < .30) & (q[:, 1] > -.6) & (q[:, 1] < 3.1), 2] -= .5
        m.vertices.foreach_set("co", X.ravel())
        m.update()


def grande(Z, trab, k, am, aceso=True):
    import bpy
    d, fu = K.direitos(AZ)
    bpy.context.view_layer.update()
    chao(Z)
    fig = [o for o in bpy.data.objects if o.name.startswith("fig_")]
    if aceso:
        onde = K.atras(Lugar)
        cop = K.copia(Z, onde, _vira())
        ch = [o for o in bpy.data.objects if o.name.startswith("chao")]
        K.luzes(Z, AZ, k=1.0, so=K.colecao("frente", fig + ch))
        K.luzes(Z, AZ, onde, 1.05, K.colecao("tras", [o for o in cop if o.type != "LIGHT"]))
        al, px, fov, el = Z.Vector(tuple(d * -.18 + A3(0, 0, .955))), (2300, 1800), 14.3, ALTO_CAM
    else:
        K.luzes(Z, AZ)
        al, px, fov, el = Z.Vector((0, 0, .92)), (660, 900), 13.4, 4
    Z.ambiente("#7C89A2", .26, K.NEVOA, K.NOITE)
    Z.camera(al + Z.orbita(AZ, el, 9.5), al, fov=fov)
    K.bate(Z, trab / ("grande.png" if aceso else "apagada.png"), tuple(int(x * k) for x in px), am, .30, aceso)


def jogo(Z, trab, k, am):
    chao(Z)
    for q, az, y in (("jf", AZ, 1.05), ("jc", 180 + AZ, 1.05)):
        Z.tirar("luz")
        K.luzes(Z, az, k=1.15)
        Z.ambiente("#7C89A2", .32, K.NEVOA, K.NOITE)
        al = Z.Vector((0, y, .55))
        Z.camera(al + Z.orbita(az, 42, 14), al, fov=15.6)
        K.bate(Z, trab / f"{q}.png", (int(1320 * k), int(1006 * k)), am, .20)


def contornos(Z, trab):
    """Alfa à mesma escala das outras provas (720 px = 2,9 m), sem e com o rastro."""
    import bpy
    from PIL import Image
    s, r = bpy.context.scene, bpy.context.scene.render
    for q, com in (("cb", False), ("cr", True)):
        for su, az, el in (("", AZ, 5), ("j", 180 + AZ, 42)):
            for o in bpy.data.objects:
                n = o.name.split(".")[0]
                if o.type not in ("LIGHT", "CAMERA"):
                    o.hide_render = n in ("chao", "chao_pedras", "fig_faulha", "fig_pegada") or (o.get("rastro") is not None and not com)
            c, e = Z.Vector((0, 1.2 if com else 0, 1.0)), 6.2 if com else 2.9
            Z.camera(c + Z.orbita(az, el, 14), c, escala=e)
            n = round(720 * e / 2.9)
            r.resolution_x, r.resolution_y, r.film_transparent = n, n, True
            r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
            s.cycles.samples, s.cycles.use_denoising = 12, False
            arq = trab / f"{q}{su}.png"
            r.filepath = str(arq)
            bpy.ops.render.render(write_still=True)
            r.film_transparent = False
            a = np.asarray(Image.open(arq).convert("RGBA"))[..., 3]
            Image.fromarray(np.where(a > 45, 0, 255).astype(np.uint8)).save(arq)


def prancha(trab):
    from PIL import Image, ImageDraw
    import cena as Z
    import folha
    im = Image.open(trab / "grande.png").convert("RGB")
    im.save(trab / "_grande.png")
    Z.acabar(trab / "_grande.png", brilho=0, vinheta=.20)
    folha.grava(Image.open(trab / "_grande.png"), K.AQUI / "proposta_3b.png", 4.8e6)
    V, L, A, A2 = 18, 1010, 770, 1080
    T = Image.new("RGB", (2 * L + 3 * V, A + A2 + 3 * V), folha.FUNDO)
    for i, q in enumerate(("jf", "jc")):
        T.paste(folha.recorta(Image.open(trab / f"{q}.png").convert("RGB"), L, A, (.46, .51)[i], (.57, .50)[i], 1.13), (V + i * (L + V), V))
    y = A + 2 * V
    ap = Image.open(trab / "apagada.png").convert("RGB")
    la_ = int(A2 * ap.width / ap.height)
    T.paste(ap.resize((la_, A2), Image.LANCZOS), (V, y))
    x0 = 2 * V + la_
    w = T.width - V - x0
    esc, gr = 64 / (1.90 / 2.9 * 720), 4
    M = np.full((A2, w), 255, np.uint8)

    def poe(a, cx, base):
        h, l = a.shape
        x, yy = int(cx - l / 2), int(base - h)
        M[yy:yy + h, x:x + l] = np.minimum(M[yy:yy + h, x:x + l], a)
    col = (.11, .33, .63, .89)
    for l, su in enumerate(("", "j")):
        for c, q in enumerate(("cv", "cb", "cr", "cc")):
            g = Image.open((trab.parent if q in ("cv", "cc") else trab) / f"{q}{su}.png").convert("L")
            n = round(g.width * esc)
            a = np.asarray(g.resize((n, n), Image.LANCZOS))
            i, j = np.where(a < 200)
            a = a[max(i.min() - 1, 0):i.max() + 2, max(j.min() - 1, 0):j.max() + 2]
            poe(a, w * col[c] + (l * 2 - 1) * (62 if c == 2 else 40), 170)
            poe(np.kron(a, np.ones((gr, gr), np.uint8)), w * col[c], (600, 1040)[l])
    T.paste(Image.fromarray((M[..., None] / 255. * np.array([0xE9, 0xE6, 0xDE])).astype(np.uint8)), (x0, y))
    d = ImageDraw.Draw(T)
    for tx, x, yy, cor in (("câmera do jogo, frente", V + 16, V + 12, folha.CLARO), ("câmera do jogo, costas", 2 * V + L + 16, V + 12, folha.CLARO), ("fogo apagado", V + 16, y + 12, folha.CLARO),
                           ("64 px: Venâncio, Bruxa sem e com rastro, Cavaleiro", x0 + 16, y + 12, "#15171D")):
        d.text((x, yy), tx, font=folha.letra(24), fill=cor)
    folha.grava(T, K.AQUI / "prova_3b.jpg", 2.4e6)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--trab", required=True)
    a.add_argument("--so", nargs="*", default=["jogo", "contorno", "apagada", "grande", "prancha"])
    a.add_argument("--amostras", type=int, default=36)
    a.add_argument("--escala", type=float, default=1.0)
    a = a.parse_args()
    trab = pathlib.Path(a.trab) / "3b"
    trab.mkdir(parents=True, exist_ok=True)
    k, am = a.escala, a.amostras
    if "jogo" in a.so or "contorno" in a.so:
        Z, _ = cena()
        if "jogo" in a.so:
            jogo(Z, trab, k, am)
        if "contorno" in a.so:
            contornos(Z, trab)
    if "apagada" in a.so:
        grande(cena(False)[0], trab, k, am, False)
    if "grande" in a.so:
        grande(cena()[0], trab, k, am)
    if "prancha" in a.so:
        prancha(trab)


if __name__ == "__main__":
    main()
