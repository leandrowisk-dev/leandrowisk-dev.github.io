"""Concept art do Cavaleiro da Morte: as três propostas, da pose à fotografia.

    LACAIO_CACHE=<pasta> python3 cavaleiro.py --trab <pasta de trabalho> [--prop 1 2 3] [--so apresenta costas jogo silhueta folha]

FORJA_VOXEL=1.6 dá um rascunho rápido. Medidas em `propostas.md`; o que mudou, em `conceitos.md`.
"""
import argparse
import math
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import cavalo as K  # noqa: E402  (primeiro: põe campo.py no caminho)
import armadura as A  # noqa: E402
import campo as C  # noqa: E402
import corpo as Q  # noqa: E402
import figura as G  # noqa: E402
import panos as T  # noqa: E402
import pecas as P  # noqa: E402
from cavalo import unit  # noqa: E402
from corpo import giro, quadro  # noqa: E402
from forja import Placa, fivela, junta, rebite, tubo  # noqa: E402

A3 = lambda *p: np.array(p, float)  # noqa: E731
NOMES = {1: "O Cavaleiro sem Cavalo", 2: "A Companhia às Costas", 3: "A Última Guarda"}
CHAO = .092                                                             # tornozelo com sola


def eixo_haste(d, ref=(0, 0, 1)):
    """Colunas: z local -> d; x local o mais perto de ref."""
    z = unit(d)
    x = np.asarray(ref, float)
    x = unit(x - z * (x @ z))
    return np.stack([x, np.cross(z, x), z], 1)


def quente(fig, p, n, w=.25, r=.02):
    fig.luzes.append((np.asarray(p, float) + unit(n) * .03, w, r))


def rebites(fig, carta, pts, osso, mat="ferro2", r=8, sobe=0.0):
    """Rebites nos pontos (x, y, z) mais perto da carta."""
    out = []
    for p in pts:
        q, n = carta.perto(p)
        out.append(rebite(q + n * sobe, n, r))
    fig.poe(junta(out), mat, osso, tom=.3)


def argolas(fig, z0=1.055, z1=.745, abre=.10, n=150, m=34, cols=None, margem=0.0):
    """Saia de cota de malha, aberta à frente: pano pesado."""
    ps = fig.pose
    c = P.quadril("tras")
    v = np.linspace(0, z0 - z1, m)
    Rm, t, h = ps.quadro("Hips")
    G0 = np.empty((m, n, 3))
    lin = lambda z: int(np.argmin(np.abs(c.g[:, 0, 2] - z)))  # noqa: E731
    col = np.linspace(2 + margem * c.g.shape[1], c.g.shape[1] * (1 - margem) - 3, n).astype(int)
    for i, d in enumerate(v):
        a = c.g[lin(1000 * (z0 - d))][col] / 1000
        nn = c.gN[lin(1000 * (z0 - d))][col]
        G0[i] = a + nn * (-.012 + .035 * d / v[-1] * 1.0 + .012 * np.sin(np.linspace(0, 26 * math.pi, n))[:, None] * (d / v[-1]))
        G0[i, :, 2] = z0 - d
    G0 = (G0 - h) @ Rm.T + t
    pr = np.zeros((m, n), bool)
    pr[0] = True
    R = T.cair(G0, pr, cols, quadros=46, massa=1.2, dobra=.4, auto=False, tensao=30, folga=.006)
    M_, N_ = R.shape[:2]
    larg = np.linalg.norm(np.diff(G0[m // 2], axis=0), axis=1).sum()
    U, W = np.meshgrid(np.linspace(0, larg, N_), v)
    i, j = np.meshgrid(np.arange(M_ - 1), np.arange(N_ - 1), indexing="ij")
    F = np.stack([i * N_ + j, i * N_ + j + 1, (i + 1) * N_ + j + 1, (i + 1) * N_ + j], -1).reshape(-1, 4)
    fig.soltos.append(("saia", R.reshape(-1, 3), F, "malha", dict(tela=np.stack([U, W, 0 * U], -1).reshape(-1, 3)), 2))


def pano(fig, G0, presos, cols, tela, corte, nome="pano", sim=None, ponto=None, geada=None, esp=.006, avesso=1, fios=260, sem=0):
    R = T.cair(G0, presos, cols, **(sim or {}))
    V, F, at, info = T.tecido(R, tela, corte, esp=esp, ponto=ponto, geada=geada, avesso=avesso)
    fig.soltos.append((nome, V, F, "ferrugem", at))
    f = T.fiapos(info, sem, fios)
    if f:
        fig.soltos.append((nome + "_fios", *f[:2], "ferrugem", f[2]))
    return R


def circulo(cx, cy, r, sem=0, dentes=.10, n=46):
    rg = np.random.default_rng(sem)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    k = 1 + dentes * np.interp(a, np.linspace(0, 2 * math.pi, 14), np.r_[(x := rg.uniform(-1, 1, 13)), x[:1]])
    return [(cx + r * q * math.cos(t), cy + r * q * math.sin(t)) for t, q in zip(a, k)]


def cranio_na_cabeca(fig, desce=22, escala=1.0, assenta=(0, -58, 1912), ponto=(0, 44, 70)):
    """Leva o crânio de cavalo para cima do elmo. Devolve a função que leva um ponto do crânio (mm) ao mundo (m)."""
    o = K.cranio(1.5 * max(1, P.C.__dict__.get("_g", 1)))
    R0 = giro((1, 0, 0), desce)
    R, t, h = fig.pose.quadro("Head")
    M = np.eye(4)
    M[:3, :3] = R @ R0 * escala
    M[:3, 3] = (np.asarray(assenta) / 1000 - h) @ R.T + t - R @ R0 @ (np.asarray(ponto) / 1000) * escala
    fig.ossos.append(o.levado(M))
    return lambda p: np.asarray(p, float) / 1000 @ M[:3, :3].T + M[:3, 3], M


# ==========================================================================
# 1. O Cavaleiro sem Cavalo
# ==========================================================================
def sem_cavalo():
    ps = Q.Pose()
    ps.tronco(quadril=(-.02, 0, 0), bacia=(-2, 0, 6), coluna=(-5, 0, -8), cabeca=(9, 0, -16))
    pe, pd = A3(.20, .15, CHAO), A3(-.235, -.17, CHAO)
    ps.assenta({"Left": pe, "Right": pd})
    ps.perna("Left", pe, (.42, -1, 0), 32)
    ps.perna("Right", pd, (-.20, -1, 0), 14)
    ps.ombro("Left", -8, 2)
    ps.ombro("Right", -4, 0)
    d = unit((.10, -.86, -.49))                                        # a ponta vai baixa, à frente
    pega = A3(-.475, -.09, 1.02)
    ps.segura("Right", pega, d, (-.62, .78, 0), raio=.023)
    ps.dedos("Right", (66, 78, 46), (34, -6, 34, 40))
    ps.braco("Left", (.52, -.13, 1.10), (.62, .78, -.05), None)
    ps.poe("LeftHand", ps.R["LeftForeArm"] @ giro((0, 1, 0), 6))
    ps.dedos("Left", {"Index": (14, 22, 14), "Middle": (24, 30, 20), "Ring": (30, 36, 22), "Pinky": (34, 38, 24)}, (14, 4, 12, 14), 5)
    f = G.Figura(ps)
    f.base()
    # elmo, nuca, crânio
    f.poe(P.elmo1(), "ferro", "Head", tom=.2)
    f.poe(P.queixo1(), "ferro2", "Head", tom=.6)
    f.poe(P.brasa_bola((0, -128, 1774), (86, 26, 20)), "brasa", "Head")
    for k, o in enumerate(("Head", "Head", "Neck", "Spine2", "Spine2")):
        f.poe(P.nuca1(k), "ferro2" if k == 2 else "ferro", o)
    leva, M = cranio_na_cabeca(f, 21, 1.12, (0, -62, 1936))
    for s in (-1, 1):                                                   # a brasa no fundo das órbitas
        c = K.ORB * [s, 1, 1] - unit(K.ORD * [s, 1, 1]) * 27
        b = P.brasa_bola((0, 0, 0), (30, 30, 28), 2 + s)
        f.solta(b, "brasa_olho", M[:3, :3], leva(c))
        f.luzes.append((leva(K.ORB * [s, 1, 1] + unit(K.ORD * [s, 1, 1]) * 6), .16, .012))
    # tronco
    f.poe(P.costas1(), "ferro", "Spine2")
    f.poe(P.peito1(False), "ferro", "Spine2")
    f.poe(P.peito1(True), "ferro2", "Spine2")
    p, n = A.tronco("tras").perto((-P.COVA1[0], 130, P.COVA1[1]))
    f.poe(P.brasa_bola(p - n * 34, (66, 20, 84), 5), "brasa", "Spine2")
    R, t, h = ps.quadro("Spine2")
    f.luzes.append((((p + n * 6) / 1000 - h) @ R.T + t, .8, .03))
    for k in range(3):
        for l in (-1, 1):
            V, F, pts = P.costela1(k, l, k == 2 and l == -1)
            o = K.Osso((V / 1000 - h) @ R.T + t, F, V[:, [0, 2, 1]] / 1000, tom=.05)
            f.ossos.append(o)
    f.poe(junta([rebite(q[:3] + q[3:] * 9, q[3:], 9) for k in range(3) for l in (-1, 1) for q in [P.costela1(k, l, k == 2 and l == -1)[2][i] for i in ((3, 63) if not (k == 2 and l == -1) else (3,))]]), "ferro2", "Spine2")
    # cintura
    f.poe(P.aro_quadril(1), "ferro", "Hips")
    f.poe(P.aro_quadril(0), "ferro", "Hips")
    f.poe(P.cinto(), "couro", "Hips")
    p, n = P.quadril().perto((0, -170, 1112))
    f.poe(junta(fivela(p + n * 14, n, (1, 0, 0), 62, 5)), "ferro2", "Hips")
    for e in (False, True):
        f.poe(P.escarcela(38, 232, 770, 1034, 30), "ferro", "LeftTasset", e)
        f.poe(P.escarcela(206, 400, 800, 1036, 26, sobe=9), "ferro2" if e else "ferro", "LeftTasset", e)
    # lança
    Rl = eixo_haste(d, (1, 0, .2))
    base = pega - d * .82
    f.solta(P.lanca(2350), "ferro2", Rl, base, tom=.1)
    f.solta(P.haste_pau(2350 - 420, 23, 60), "madeira", Rl, base)
    # pano
    argolas(f, cols=T.colisor(f.pontos(5), vox=22))
    manta1(f, T.colisor(f.pontos(5), vox=24))
    for e in (False, True):
        f.poe(P.garupa(int(e)), "ferro", "Spine2", e, tom=.35)
        f.poe(P.garupa_reforco(), "ferro2", "Spine2", e, tom=.5)
        f.poe(junta(P.garupa_rebites()), "ferro2", "Spine2", e, tom=.2)
        f.poe(P.ombro_lamina(1), "ferro", "LeftArm", e)
        f.poe(P.ombro_lamina(0), "ferro2", "LeftArm", e)
    crina1(f, leva)
    return f


def manta1(f, cols, vento=((.9, .45, .05), 1.3)):
    """Manta de guerra: presa sob os ombros, aberta em duas abas da cintura para baixo."""
    ps = f.pose
    R, t, h = ps.quadro("Spine2")
    m, n, alto = 64, 84, 1.26
    v = np.linspace(0, alto, m)
    s = np.linspace(-1, 1, n)
    top = np.stack([.290 * s, .200 - .066 * s ** 2, 1.505 - .020 * s ** 2], 1)
    G0, U = np.empty((m, n, 3)), np.empty((m, n, 2))
    preg = np.cos(s * math.pi * 5.0 + .6 * np.sin(s * 5))
    meio, abre = n // 2 - 1, .50
    for i, d in enumerate(v):
        k = d / alto
        G0[i, :, 0] = .290 * (1 + 1.10 * k) * s + np.sign(s) * .14 * max(0, d - abre)
        G0[i, :, 1] = top[:, 1] + .10 * k + (.012 + .050 * k) * preg
        G0[i, :, 2] = top[:, 2] - d
        U[i] = np.stack([.330 * (1 + 1.10 * k) * s, np.full(n, d)], 1)
    G0 = (G0 - h) @ R.T + t
    pr = np.zeros((m, n), bool)
    pr[0] = True
    pr[1, ::6] = True
    w_ = lambda q: .330 * (1 + 1.10 * q / alto)  # noqa: E731
    cont = [(-.330, -.05), (.330, -.05), (w_(.5) * .985, .5), (w_(1.0) * .985, 1.0), (w_(1.1) * .95, 1.15), (.57, 1.10), (.47, 1.22), (.35, 1.13), (.28, 1.21), (.19, 1.22), (.13, 1.12), (.06, 1.19), (0, 1.20),
            (-.05, 1.08), (-.12, 1.20), (-.21, 1.15), (-.27, 1.02), (-.33, 1.17), (-.46, 1.23), (-.56, 1.12), (-w_(1.1) * .96, 1.19), (-w_(1.0) * .985, 1.0), (-w_(.5) * .985, .5)]
    corte = T.recorte(cont, [circulo(-.066, .205, .118, 3, .09)], [[(0, abre - .02, .003), (0, abre + .06, .011), (.002, 1.3, .013)], [(.30, .58, .001), (.292, .82, .010), (.315, .98, .018), (.305, 1.25, .028)], [(-.36, .90, .001), (-.352, 1.25, .022)]], ruga=.0045, sem=1)

    def ponto(u, w):
        lado = np.abs(np.abs(u) - (w_(w) * .985 - .026))
        return ((lado < .0014) & (np.sin(w * 2 * math.pi / .015) > -.1) & (w < .9)).astype(float)
    geada = lambda u, w: np.clip((w - 1.0) / .2, 0, 1) * .7 + .35 * np.clip((.05 - w) / .05, 0, 1)  # noqa: E731
    pano(f, G0, pr, cols, U, corte, "manta", dict(quadros=100, massa=.8, dobra=2.8, ar=2.0, vento=vento, fenda=(meio, int(abre / alto * m))), ponto, geada, .0065, avesso=-1, sem=1)


def crina1(f, leva):
    """Crista em pé da testa à nuca, depois queda para a esquerda dele."""
    R, t, h = f.pose.quadro("Head")
    R2, t2, h2 = f.pose.quadro("Spine2")
    b = lambda x, y, z: (A3(x, y, z) / 1000 - h2) @ R2.T + t2  # noqa: E731
    M = []
    rg = np.random.default_rng(5)
    for i, y in enumerate(np.linspace(40, 206, 8)):                      # crista cortada, em pé: linha de guerra, não cabeleira
        a = leva((0, y, 176 - .10 * max(0, y - 120)))
        alt = (62, 78, 92, 100, 104, 100, 94, 86)[i]
        M.append(([a, leva((2, y + 12, 178 + alt * .55)), leva((6 + rg.uniform(-5, 5), y + 34, 176 + alt)), leva((12 + rg.uniform(-8, 8), y + 62, 172 + alt * 1.18))], .022, .021, .005, .3))
    for i, y in enumerate(np.linspace(150, 212, 5)):                     # da nuca, a crina comprida cai para a esquerda, pelas costas
        a = leva((4, y, 172 - .18 * (y - 120)))
        M.append(([a, leva((26, y + 40, 208 - 12 * i)), leva((70, y + 78, 176 - 16 * i)), b(128 - 6 * i, 92 + 14 * i, 1770 - 10 * i), b(142 - 12 * i, 152 + 10 * i, 1650), b(136 - 15 * i, 200 + 5 * i, 1530), b(126 - 14 * i + rg.uniform(-14, 14), 222 + 3 * i, 1400 - rg.uniform(0, 110))], .026, .036, .007))
    for i, y in enumerate((228, 240, 236)):                                # nuca
        a = leva((0, 208, 140 - 40 * i))
        M.append(([a, leva((8, y + 40, 150 - 40 * i)), leva((36, y + 74, 96 - 46 * i)), b(84 - 22 * i, 184, 1690 - 22 * i), b(76 - 24 * i, 214, 1560), b(66 - 22 * i, 224, 1400 + 50 * i - rg.uniform(0, 70))], .028, .034, .006))
    V, F, at = T.crina(M, 210, .0010, 2)
    f.soltos.append(("crina", V, F, "crina", at))
    # topete, curto e partido, entre as órbitas
    M = [([leva((x, 66, 180)), leva((x * 1.6, 34, 214)), leva((x * 2.4 + 6, -12, 206)), leva((x * 3.0 + 10, -52, 184))], .016, .017, .004) for x in (-9, 8)]
    V, F, at = T.crina(M, 120, .0010, 9)
    f.soltos.append(("topete", V, F, "crina", at))


# ==========================================================================
# 2. A Companhia às Costas
# ==========================================================================
LEQUE = [(-56, 800), (-42, 830), (-26, 980), (2, 900), (20, 930), (36, 740), (52, 720)]


def companhia():
    ps = Q.Pose()
    ps.tronco(quadril=(.015, 0, 0), bacia=(0, 0, -8), coluna=(-2, 0, 4), cabeca=(6, 0, 8))
    pe, pd = A3(.215, -.19, CHAO), A3(-.215, .12, CHAO)
    ps.assenta({"Left": pe, "Right": pd})
    ps.perna("Left", pe, (.22, -1, 0), 14)
    ps.perna("Right", pd, (-.42, -1, 0), 32)
    ps.ombro("Left", -4, 0)
    ps.ombro("Right", -4, 0)
    d = unit((-.20, -.66, -.72))                                        # cabeça do machado para baixo e para a frente
    pega = A3(-.50, -.05, 1.00)
    ps.segura("Right", pega, d, (-.62, .78, 0), raio=.020)
    ps.dedos("Right", (66, 78, 46), (34, -6, 34, 40))
    ps.braco("Left", (.585, -.12, 1.12), (.62, .78, -.05), None)
    ps.poe("LeftHand", ps.R["LeftForeArm"] @ giro((1, 0, 0), 14) @ giro((0, 1, 0), 4))
    ps.dedos("Left", {"Index": (16, 24, 16), "Middle": (28, 34, 22), "Ring": (36, 40, 24), "Pinky": (40, 42, 26)}, (14, 4, 12, 14), 5)
    f = G.Figura(ps)
    f.base()
    f.poe(P.elmo2(), "ferro", "Head", tom=.2)
    f.poe(P.viseira2(), "ferro2", "Head", tom=.5)
    f.poe(P.brasa_bola((0, -138, 1776), (92, 26, 22)), "brasa", "Head")
    f.poe(P.gola2(1), "ferro", "Spine2")
    f.poe(P.gola2(0), "ferro", "Spine2")
    f.poe(P.costas2(), "ferro", "Spine2")
    for k in range(3):
        f.poe(P.peito2(k), ("ferro", "ferro2", "ferro")[k], "Spine2", tom=(.2, .3, .9)[k])
    R, t, h = ps.quadro("Spine2")
    mundo = lambda p: (np.asarray(p, float) / 1000 - h) @ R.T + t  # noqa: E731
    # ombros: dois elmos vazios
    for l, k in (("E", 1), ("D", -1)):
        z = unit((k * .50, -.02, 1))
        cara = unit((k * .93, .12 if l == "E" else -1.05, -.12))
        cara = unit(cara - z * (cara @ z))
        L = np.stack([np.cross(-cara, z), -cara, z], 1)
        c = A3(k * 280, -14, 1436)
        q = P.elmo_morto(l)
        f.solta(Placa(q.V * 1.14, q.N, q.F, q.quina, q.dentro), "ferro2" if l == "E" else "ferro", R @ L, mundo(c), tom=.3)
        fundo = P.brasa_bola((0, -112, 163), (112, 28, 28), 3) if l == "E" else None
        if fundo:
            f.solta(fundo, "brasa", R @ L, mundo(c))
            f.luzes.append((mundo(c) + R @ L @ A3(0, -.16, .163), .5, .02))
        for j in (1, 2):
            f.poe(P.ombro_lamina(j), "ferro", "LeftArm", l == "D")
    # escápulas, travessa e leque
    for k in (-1, 1):
        L = giro((0, 1, 0), k * 17) @ giro((1, 0, 0), 5)
        V, F = _osso(P.escapula(), k)
        f.ossos.append(K.Osso(V / 1000 @ (R @ L).T + mundo((k * 92, 150, 1402)), F, V / 1000, tom=.25))
    f.solta(P.travessa(), "ferro", R, mundo((0, 186, 1300)), tom=.5)
    for i, (a, L) in enumerate(LEQUE):
        x = -168 + 56 * i
        e = unit(A3(-math.sin(math.radians(-a)), math.tan(math.radians(12)), math.cos(math.radians(a))))
        base = mundo((x * 1.0, 204, 1304))
        M = R @ eixo_haste(e, (1, 0, 0) if i in (1, 3, 5) else (1, .3, 0))
        if i in (0, 6):
            f.solta(P.haste_lascada(L, 26, i), "madeira", M, base)
        elif i in (1, 3, 5):
            f.solta(P.espada_partida(L, 98, {3: .8, 5: -.25}.get(i, 0), i != 5, i), "ferro2", M, base, tom=.2)
        else:
            f.solta(P.haste_pau(L - 240, 25, -20, 4), "madeira", M, base)
            f.solta(P.ferro_lanca(.0 if i == 2 else .9, 124, 330), "ferro2", M, base + M @ A3(0, 0, (L - 310) / 1000), tom=.2)
    # cintura
    f.poe(P.aro_quadril(1), "ferro", "Hips")
    f.poe(P.aro_quadril(0), "ferro2", "Hips")
    for e in (False, True):
        f.poe(P.escarcela(38, 250, 750, 1034, 34, 34), "ferro", "LeftTasset", e)
        f.poe(P.escarcela(226, 420, 790, 1036, 26, sobe=9), "ferro", "LeftTasset", e)
    Rl = eixo_haste(d, (-.25, -.8, .5))
    base = pega - d * .50
    f.solta(P.machado(1450), "ferro2", Rl, base, tom=.1)
    f.solta(P.haste_pau(1450 + 30, 20, 10, 3), "madeira", Rl, base)
    argolas(f, cols=T.colisor(f.pontos(5), vox=22))
    meia_saia2(f, T.colisor(f.pontos(5), vox=24))
    f.poe(P.cinto(90, sobe=32, esp=25), "couro", "Hips")                         # depois do pano: o cinto aperta-o contra a anca
    p, n = P.quadril().perto((0, -170, 1112))
    f.poe(junta(fivela(p + n * 35, n, (1, 0, 0), 64, 5)), "ferro2", "Hips")
    return f


def _osso(p, k=1):
    q = p if k == 1 else p.espelho()
    return q.V, q.F


def meia_saia2(f, cols):
    """O pendão dobrado sobre o cinto: das costas ao lado esquerdo dele."""
    ps = f.pose
    R, t, h = ps.quadro("Hips")
    c = P.quadril("tras")
    m, n, alto = 70, 72, .98
    q = np.linspace(-1, 1, n)
    larg = np.linspace(-.24, .40, n)                                     # m ao longo da cintura, 0 = coluna, + = esquerda dele
    v = np.linspace(0, alto, m)
    k = int(np.argmin(np.abs(c.g[:, 0, 2] - 1118)))
    lin, nn, b = c.g[k], c.gN[k], c.gB[k]
    s = np.sign((c.g[k][-1] - c.g[k][len(b) // 2])[0]) or 1
    esq = 1 if c.g[k][len(b) // 2 + 60][0] > 0 else -1
    del s, q
    top = np.stack([np.interp(larg * 1000 * esq, b, lin[:, i]) for i in range(3)], 1) / 1000
    nor = unit(np.stack([np.interp(larg * 1000 * esq, b, nn[:, i]) for i in range(3)], 1) * [1, 1, 0])
    G0, U = np.empty((m, n, 3)), np.empty((m, n, 2))
    pr_ = np.cos((larg + .24) / .68 * 2 * math.pi * 4 + .7 * np.sin(larg * 9))
    for i, d in enumerate(v):
        w = d / alto
        solto = np.clip((d - .044) / .040, 0, 1)                           # até aqui está debaixo do cinto
        G0[i] = top + nor * (.024 + solto * (.046 + .17 * min(1, w * 2.2) + (.012 + .046 * w) * pr_))[:, None]
        G0[i, :, 2] = top[:, 2] - d
        U[i] = np.stack([larg * (1 + .34 * w), np.full(n, d)], 1)
    G0 = (G0 - h) @ R.T + t
    pr = np.zeros((m, n), bool)
    pr[v < .045] = True
    cont = [(-.25, -.05), (.415, -.05), (.505, .60), (.530, .84), (.50, .78), (.47, .95), (.39, .84), (.33, .96), (.25, .80), (.17, .90), (.08, .74), (0, .86), (-.08, .70), (-.16, .82), (-.23, .66), (-.31, .76), (-.29, .50)]
    corte = T.recorte(cont, [circulo(.02, .46, .115, 7, .10)], [[(.31, .56, .001), (.315, .80, .010), (.31, 1.0, .024)], [(-.135, .52, .001), (-.145, .9, .016)]], ruga=.004, sem=4)
    geada = lambda u, w: np.clip((w - .66) / .2, 0, 1) * .75  # noqa: E731
    pano(f, G0, pr, cols, U, corte, "pendao", dict(quadros=90, massa=.7, dobra=2.4, ar=3.0), None, geada, .0055, avesso=-1, sem=4)


# ==========================================================================
# 3. A Última Guarda
# ==========================================================================
def guarda():
    ps = Q.Pose()
    ps.tronco(bacia=(0, 0, 0), coluna=(-2, 0, 0), cabeca=(4, 0, 0))
    pe, pd = A3(.235, -.02, CHAO), A3(-.235, -.02, CHAO)
    ps.assenta({"Left": pe, "Right": pd}, .992)
    ps.perna("Left", pe, (.30, -1, 0), 22)
    ps.perna("Right", pd, (-.30, -1, 0), 22)
    ps.ombro("Left", 12, 0)
    ps.ombro("Right", 12, 0)
    topo = A3(0, -.40, 1.01)                                            # pomo da maça
    for l, k, z in (("Left", 1, .036), ("Right", -1, .010)):
        # palmas sobre o pomo: uma em cima da outra
        ded = unit((-k * .72, -.60, -.34))
        cima = unit((k * .10, -.16, 1))
        x = k * ded
        zz = unit(cima - x * (cima @ x))
        H = np.stack([x, np.cross(zz, x), zz], 1)
        w = topo + [0, 0, z + .030] - H @ A3(k * .088, 0, 0)
        ps.braco(l, w, (k * .95, .30, -.10), H)
        ps.dedos(l, (26, 38, 24), (22, 0, 16, 18), 3)
    f = G.Figura(ps)
    f.base()
    for k in range(3):
        f.poe(P.elmo3(k), ("ferro", "ferro", "ferro2")[k], "Head", tom=(.7, .2, .4)[k])
    f.poe(P.brasa_bola((0, -140, 1778), (104, 26, 24)), "brasa", "Head")
    c = P.revolto(P.ELMO3, passo=3, pot=2.12)
    rebites(f, c, [(x, y, 1728) for x, y in ((-122, -110), (122, -110))] + [(x, y, 1926) for x, y in ((-70, -160), (70, -160), (-120, -80), (120, -80), (-110, 20), (110, 20), (0, 90))], "Head", r=9, sobe=14)
    f.poe(P.gola3(), "ferro2", "Spine2", tom=.4)
    f.poe(P.peito3(), "ferro", "Spine2", tom=.3)
    f.poe(P.grade3(), "ferro", "Spine2", tom=.1)
    f.poe(P.costas3(), "ferro", "Spine2")
    R, t, h = ps.quadro("Spine2")
    mundo = lambda p: (np.asarray(p, float) / 1000 - h) @ R.T + t  # noqa: E731
    p, n = A.tronco().perto((0, -190, 1330))
    f.poe(P.brasa_bola(p - n * 42, (140, 26, 128), 5), "brasa", "Spine2")
    f.luzes.append((mundo(p - n * 6), 1.0, .05))
    p, n = A.tronco("tras").perto((0, 120, 1518))
    f.poe(P.brasa_bola(p - n * 34, (118, 22, 62), 6), "brasa", "Spine2")
    f.luzes.append((mundo(p + n * 14), .35, .04))
    for e in (False, True):
        f.poe(P.ombro_lamina(0), "ferro", "LeftArm", e)
        for k in (2, 1, 0):
            f.poe(P.ombro3(k), "ferro2" if k == 1 else "ferro", "Spine2" if k == 0 else "LeftOmbro", e, tom=.3)
        for k in (1, 0, 2):
            f.poe(P.escarcela3(k), "ferro", "LeftTasset", e)
    # mandíbulas que mordem o pendão
    for k in (-1, 1):
        L = np.stack([A3(-k, 0, 0), A3(0, 1, 0), A3(0, 0, 1)], 1) @ giro((1, 0, 0), 9) if k == 1 else np.stack([A3(1, 0, 0), A3(0, 1, 0), A3(0, 0, 1)], 1) @ giro((1, 0, 0), 9)
        q = P.mandibula()
        o = K.Osso(q.V * 1.12 / 1000 @ (R @ L).T + mundo((k * 192, 142, 1412)), q.F if np.linalg.det(L) > 0 else q.F[:, ::-1], q.V / 1000, q.quina, .3)
        f.ossos.append(o)
    f.poe(P.aro_quadril(0), "ferro", "Hips")
    f.poe(P.cinto(84), "couro", "Hips")
    f.solta(P.maca(990), "ferro2", np.diag([1.0, -1, -1]), topo, tom=.15)
    argolas(f, cols=T.colisor(f.pontos(5), vox=22))
    pendao3(f, T.colisor(f.pontos(5), vox=24))
    return f


def pendao3(f, cols):
    ps = f.pose
    R, t, h = ps.quadro("Spine2")
    m, n, alto = 84, 60, 1.50
    s = np.linspace(-1, 1, n)
    v = np.linspace(0, alto, m)
    G0, U = np.empty((m, n, 3)), np.empty((m, n, 2))
    preg = np.cos(s * math.pi * 4)
    for i, d in enumerate(v):
        w = d / alto
        G0[i, :, 0] = (.262 + .12 * w) * s
        G0[i, :, 1] = .222 - .03 * s ** 2 + .10 * w + (.012 + .034 * min(1, w * 2)) * preg
        G0[i, :, 2] = 1.440 - d
        U[i] = np.stack([(.296 + .134 * w) * s, np.full(n, d)], 1)
    G0 = (G0 - h) @ R.T + t
    pr = np.zeros((m, n), bool)
    pr[0] = True
    cont = [(-.296, -.05), (.296, -.05), (.415, 1.40), (.33, 1.35), (.25, 1.47), (.13, 1.38), (.02, 1.48), (-.08, 1.40), (-.18, 1.47), (-.27, 1.37), (-.36, 1.46), (-.415, 1.36)]
    corte = T.recorte(cont, [circulo(-.01, .58, .175, 11, .08)], [[(.150, 1.02, .001), (.145, 1.22, .010), (.155, 1.6, .024)], [(-.145, .96, .001), (-.155, 1.22, .010), (-.14, 1.6, .026)]], ruga=.0045, sem=8)
    geada = lambda u, w: np.clip((w - 1.10) / .34, 0, 1) * 1.05  # noqa: E731
    pano(f, G0, pr, cols, U, corte, "pendao", dict(quadros=170, massa=.9, dobra=2.8, ar=7.0), None, geada, .008, avesso=-1, sem=8)


PROPOSTAS = {1: sem_cavalo, 2: companhia, 3: guarda}


def frio(n):
    """Onde a geada assenta: no que olha para cima, no alto, mais junto da brasa."""
    def f(V, N):
        z = np.clip((N[:, 2] - .55) / .4, 0, 1)
        alto = np.clip((V[:, 2] - 1.25) / .35, 0, 1)
        return .56 * z * alto + .10 * z
    return f


def main():
    import fotos
    a = argparse.ArgumentParser()
    a.add_argument("--trab", required=True)
    a.add_argument("--prop", type=int, nargs="*", default=[1, 2, 3])
    a.add_argument("--so", nargs="*", default=["apresenta", "costas", "jogo", "silhueta", "folha"])
    a.add_argument("--amostras", type=int, default=48)
    a.add_argument("--escala", type=float, default=1.0)
    a = a.parse_args()
    fotos.tudo(a, PROPOSTAS, frio, AQUI)


if __name__ == "__main__":
    main()
