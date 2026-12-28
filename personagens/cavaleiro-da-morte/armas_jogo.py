"""As armas do Cavaleiro da Morte em modelo de jogo, cheias e leves, a partir das formas de `conceitos/armas.py`.

    LACAIO_CACHE=<pasta> python3 personagens/cavaleiro-da-morte/armas_jogo.py [--so espada escudo machado lanca maca] [--versao cheia leve]

Grava `pecas/arma_<nome>.glb`, `pecas_leve/arma_<nome>.glb` e `armas.json` (osso, posição, rotação, pegas). O relevo e a pintura são os do
corpo: `relevo.py` passa a forma fina para a malha e `tinta.py` pinta o ferro, o osso e o couro. As imagens de prova: `provas_armas.py`.

Aqui a arma está como no conceito, em mm: origem na pega da direita, +Z ao longo da haste, gume em X, chapa em Y. No ficheiro (glTF) a
haste fica em +Z e o gume em +Y, que é como a mão a segura. O escudo fica direito: +Y para cima, face para +Z.
"""
import argparse
import json
import math
import os
import pathlib
import pickle
import sys
import tempfile
import time

AQUI = pathlib.Path(__file__).resolve().parent
os.environ.setdefault("LACAIO_CACHE", str(pathlib.Path(tempfile.gettempdir()) / "cavaleiro-da-morte" / "cache"))
sys.path.insert(0, str(AQUI))

import bpy  # noqa: E402
import esqueleto as E  # noqa: E402  (põe os módulos do conceito no caminho)
import numpy as np  # noqa: E402

import armas as A  # noqa: E402  (do conceito)
import campo as C  # noqa: E402
import exporta as X  # noqa: E402
import montar  # noqa: E402
import planta  # noqa: E402
import relevo  # noqa: E402
import tinta as T  # noqa: E402
from campo import curva  # noqa: E402
from cavalo import poligono, unit  # noqa: E402
from chapas import Malha, _contornos, _de_dentro, reduz, soma, vara  # noqa: E402,F401
from comum import Parte  # noqa: E402
from relevo import IDS, Fina  # noqa: E402
from tinta import faixa, mix  # noqa: E402

A3 = lambda *p: np.array(p, float)  # noqa: E731
LEVE = [False]
vs = lambda cheia, leve: leve if LEVE[0] else cheia  # noqa: E731


# --------------------------------------------------------------------------
# Formas finas: as do conceito, sem as malhar
# --------------------------------------------------------------------------
def campo(peca, *a):
    """(distância, quina) de uma peça do conceito."""
    return _de_dentro(peca)(*a)[:2]


def une(*fs):
    """Junta formas: a distância é a menor; a quina é a de quem está mais perto."""
    def f(P):
        return np.min([g(P) for g, _ in fs], 0).astype(np.float32)

    def q(P):
        d, w = np.stack([g(P) for g, _ in fs]), np.stack([h(P)[0] for _, h in fs])
        return np.take_along_axis(w, d.argmin(0)[None], 0)[0], np.zeros(len(P))
    return f, q


def fina(M, nome, fq, alcance=16.0, folga=5.0, osso=False):
    """Diz à malha de que forma vem; `relevo` vai buscá-la pelo nome."""
    ch = ("arma", nome + ("_l" if LEVE[0] else "_c"), ())
    relevo._FEITAS[repr(ch) + repr(())] = Fina(fq[0], None if osso else fq[1], alcance, folga)
    return M.marca(*ch)


def raio(f, O, D, rmax, passo=.6):
    """Até onde vai a forma a partir de O, para D (a última saída antes de rmax)."""
    O, D = np.broadcast_arrays(np.asarray(O, float), np.asarray(D, float))
    r = np.arange(0, rmax, passo)
    P = (O[:, None] + D[:, None] * r[None, :, None]).reshape(-1, 3).astype(np.float32)
    d = f(P).reshape(len(O), -1)
    s = (d[:, :-1] < 0) & (d[:, 1:] >= 0)
    k = np.where(s.any(1), s.shape[1] - 1 - s[:, ::-1].argmax(1), 0)
    i = np.arange(len(O))
    a, b = d[i, k], d[i, k + 1]
    return np.where(s.any(1), r[k] + passo * a / (a - b + 1e-9), 0)


# --------------------------------------------------------------------------
# Malhas
# --------------------------------------------------------------------------
def torno(f, zs, lados, rmax=70, tampa=(False, False), gira=0.0):
    """Peça à volta da haste: um anel em cada cota, assente na forma fina."""
    zs = np.asarray(zs, float)
    an = np.arange(lados) * 2 * math.pi / lados + gira
    u = np.stack([-np.cos(an), np.sin(an), 0 * an], 1)                 # os eixos de `vara` numa haste a prumo: binormal -X, normal Y
    O = np.repeat(np.c_[0 * zs, 0 * zs, zs], lados, 0)
    r = raio(f, O, np.tile(u, (len(zs), 1)), rmax).reshape(len(zs), lados)
    r = np.where(r < .5, np.median(r, 1)[:, None], r) * (1 + (1 / math.cos(math.pi / lados) - 1) * .5)
    sec = np.stack([r * np.cos(an), r * np.sin(an)], -1)
    return para_fora(vara(np.c_[0 * zs, 0 * zs, zs], np.tile(A3(0, 1, 0), (len(zs), 1)), sec, tampa), np.c_[0 * zs, 0 * zs, zs])


def barra(pts, ref, n, lados, tampa=(True, True), quina=3.0, gira=.5):
    """Haste curva do conceito, pontos (x, y, z, a, b), em n secções. A secção é um retângulo de cantos cortados."""
    c = curva(pts, 1.0)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1))]
    q = np.stack([np.interp(np.linspace(0, s[-1], n), s, c[:, k]) for k in range(5)], 1)
    _, no, _ = C.quadro(q[:, :3], ref)
    an = (np.arange(lados) + gira) * 2 * math.pi / lados
    k = (np.abs(np.cos(an)) ** quina + np.abs(np.sin(an)) ** quina) ** (-1 / quina) * (1 + (1 / math.cos(math.pi / lados) - 1) * .4)
    sec = np.stack([q[:, 4:5] * np.cos(an) * k, q[:, 3:4] * np.sin(an) * k], -1)
    return para_fora(vara(q[:, :3], no, sec, tampa), q[:, :3])


def para_fora(M, eixo):
    """Faces viradas para longe do eixo."""
    v = M.V[M.F]
    c = v.mean(1)
    n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    if (n * (c - eixo[C.cKDTree(eixo).query(c)[1]])).sum() < 0:
        M.F, M.T = M.F[:, ::-1], None if M.T is None else M.T[:, ::-1]
    return M


def contorno(g, lo, hi, n, passo=1.5):
    """Linha g = 0 num plano, com n pontos (os que mais contam)."""
    u, v = np.arange(lo[0], hi[0], passo), np.arange(lo[1], hi[1], passo)
    U, W = np.meshgrid(u, v, indexing="ij")
    c = max(_contornos(g(U.ravel(), W.ravel()).reshape(U.shape)), key=len) * passo + np.asarray(lo, float)
    q = c[reduz(np.c_[c, 0 * c[:, 0]], n)]
    a = .5 * (q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)).sum()
    return q if a > 0 else q[::-1]


def prancha(fora, linhas, meia, leva, fio):
    """Chapa de duas faces: contorno `fora` (n x 2), linhas de dentro que têm de ser arestas, meia grossura em cada ponto; `leva(uv, h)` põe
    no espaço; fio(uv) = True onde as duas faces se encontram."""
    from mathutils.geometry import delaunay_2d_cdt
    pts, lig = [tuple(p) for p in fora], [(i, (i + 1) % len(fora)) for i in range(len(fora))]
    for l in linhas:
        k = len(pts)
        pts += [tuple(p) for p in l]
        lig += [(k + i, k + i + 1) for i in range(len(l) - 1)]
    while True:
        r = delaunay_2d_cdt(pts, lig, [], 1, 1e-3)
        U, Q = np.array(r[0]), np.array([t for t in r[2] if len(t) == 3])
        ce = U[Q].mean(1)
        Q = Q[poligono(ce[:, 0], ce[:, 1], np.asarray(fora)) < 0]
        f_ = fio(U) & (np.abs(poligono(U[:, 0], U[:, 1], np.asarray(fora))) < .05)
        chatos = [t for t in Q if f_[t].all() and abs(np.cross(np.r_[U[t[1]] - U[t[0]], 0], np.r_[U[t[2]] - U[t[0]], 0])[2]) > 1]
        if not chatos:
            break
        pts += [tuple(U[t].mean(0)) for t in chatos]                   # as três pontas no fio: falta-lhe grossura ao meio
    s = U[Q]
    ar = (s[:, 1, 0] - s[:, 0, 0]) * (s[:, 2, 1] - s[:, 0, 1]) - (s[:, 1, 1] - s[:, 0, 1]) * (s[:, 2, 0] - s[:, 0, 0])
    Q = Q[np.abs(ar) > .5]
    Q[ar[np.abs(ar) > .5] < 0] = Q[ar[np.abs(ar) > .5] < 0][:, ::-1]
    n = len(U)
    e = np.sort(np.vstack([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 0]]]), 1)
    eu, cont = np.unique(e, axis=0, return_counts=True)
    beira = eu[cont == 1]
    na_beira = np.zeros(n, bool)
    na_beira[beira.ravel()] = True
    h = np.maximum(meia(U), .5)
    solda = na_beira & fio(U)
    h[solda] = 0
    V = np.vstack([leva(U, h), leva(U, -h)])
    tras = np.where(solda, np.arange(n), np.arange(n) + n)
    F = [tuple(t) for t in Q] + [tuple(tras[t[::-1]]) for t in Q]
    dirigida = {(int(a), int(b)) for t in Q for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}
    for a, b in beira:
        a, b = (int(a), int(b)) if (int(a), int(b)) in dirigida else (int(b), int(a))
        for t in ((b, a, tras[a]), (b, tras[a], tras[b])):
            if len({int(x) for x in t}) == 3:
                F.append(t)
    F = np.array(F, int)
    us, inv = np.unique(F, return_inverse=True)
    M = Malha(V[us], inv.reshape(-1, 3))
    v = M.V[M.F]
    if np.einsum("ij,ij->i", v[:, 0], np.cross(v[:, 1], v[:, 2])).sum() < 0:
        M.F = M.F[:, ::-1]
    return M


def grossura(f, eixo, leva, alto=60):
    """Meia grossura da forma num ponto (u, v) da prancha."""
    def faz(U):
        P = leva(U, np.zeros(len(U)))
        return raio(f, P, np.broadcast_to(np.asarray(eixo, float), P.shape), alto, .25)
    return faz


def parte(nome, cor, M, quina=33):
    p = Parte(nome, "arma", cor, Malha(M.V / 1000, M.F, de=M), {"arma": 1.0}, quina)
    return p


# --------------------------------------------------------------------------
# Espada
# --------------------------------------------------------------------------
XZ = lambda U, h: np.stack([U[:, 0], h, U[:, 1]], 1)  # noqa: E731


def _bisel(q, d, tira):
    """Linha paralela ao contorno, d mm para dentro, sem os cantos que se atropelam."""
    n = len(q)
    t = unit(np.roll(q, -1, 0) - np.roll(q, 1, 0))
    p = q + np.stack([-t[:, 1], t[:, 0]], 1) * d
    ok = (poligono(p[:, 0], p[:, 1], q) < -d * .93) & tira(p)
    k = [i for i in range(n) if ok[i]]
    return p[k]


def espada():
    fl = campo(A.grande_lamina)
    fb = [campo(A.grande_brasa, s)[0] for s in (-1, 1)]
    g = lambda x, z: fl[0](np.stack([x, 0 * x, z], 1).astype(np.float32))  # noqa: E731
    q = contorno(g, (-90, 66), (90, 1256), vs(48, 30))
    de = []
    for s in (-1, 1):                                                  # a linha onde o bisel encontra a chapa, de cada lado
        l = _bisel(q, 21, lambda p: (p[:, 0] * s > 8) & (p[:, 1] > 330) & (p[:, 1] < 1190))
        l = l[np.argsort(l[:, 1])]
        l = np.vstack([[(s * 44, 325)], l, [(0, 1212)]])
        de.append(l[np.r_[True, np.linalg.norm(np.diff(l, axis=0), axis=1) > vs(18, 90)]] if not LEVE[0] else np.array([(s * 44, 325), (s * 44, 700), (s * 46, 1060), (0, 1205)]))
    if not LEVE[0]:                                                    # caneluras: beira e fundo, de cada lado
        de += [[(x, z) for z in ((74, 852) if k else (74, 330, 600, 856))] for s in (-1, 1) for x, k in ((s * 5.5, 0), (s * 10.5, 1), (s * 29.5, 1), (s * 34.5, 0))]
    M = prancha(q, de, grossura(fl[0], (0, 1, 0), XZ, 20), XZ, lambda U: U[:, 1] > 72)

    def lum(P):                                                        # brasa: onde o carvão fica acima do fundo da canelura
        Q = P.copy()
        Q[:, 1] = 12.0
        y = 12 - fl[0](Q) / .92
        return faixa(12 - fb[1](Q) - y, -.6, 1.2) * (np.abs(np.abs(P[:, 0]) - 20) < 13)
    ps = [parte("lamina", "ferro", fina(M, "lamina", fl), vs(16, 30))]
    ARCO = [(-64, 0, 288, 14.5, 15), (-90, 0, 258, 15.5, 21), (-102, 0, 208, 17, 25.5), (-92, 0, 154, 19, 30), (-54, 0, 117, 21, 33), (0, 0, 104, 23, 35)]
    ARCO += [(-x, y, z, a, b) for x, y, z, a, b in ARCO[-2::-1]]
    fg = campo(A.grande_guarda)
    ps.append(parte("guarda", "ferro", fina(barra(ARCO, (0, 1, 0), vs(23, 13), vs(8, 5), quina=vs(5.0, 5.0)), "guarda", fg, 18), vs(35, 50)))
    fp = campo(A.grande_pomo)
    ps.append(parte("pomo", "ferro", fina(torno(fp[0], vs([-103, -108, -118, -165, -171, -187, -191.5], [-104, -112, -172, -190]), 8, 60, (False, True), math.pi / 8), "pomo", fp), 30))
    fc = campo(A.punho_couro, -108, 78, 21.5, 18.5, 23)
    fa = campo(A.anel, -60, 21.5, 18.5, 11, 4)
    zs = vs([-107, -68, -65.5, -54.5, -52, 10, 77], [-107, -67, -64, -56, -53, 77])
    tudo = une(fc, fa)
    ps.append(parte("punho", "couro", fina(torno(tudo[0], zs, vs(12, 7), 40), "punho", tudo), 50))
    anel_ = lambda P: np.abs(P[:, 2] + 60) < 6.5  # noqa: E731
    co = curva(ARCO, 1.0)[:, :3]
    s_ = np.linspace(0, 1, len(co))
    furos = [co[np.argmin(np.abs(s_ - u))] for u in (.12, .20, .28, .72, .80, .88)]
    cravo = lambda P: np.max([faixa(np.maximum(np.abs(P[:, 0] - p[0]) / 5.2, np.abs(P[:, 2] - p[2]) / 6.8), 1.25, .85) for p in furos], 0)  # noqa: E731
    return ps, dict(brasa=dict(lamina=lum), id=dict(punho=("ferro", anel_)), lamina=("lamina",), escuro=dict(guarda=cravo), peso=dict(lamina=.78), ponta=1250, fim=-192)


# --------------------------------------------------------------------------
# Peças que se repetem nas de haste
# --------------------------------------------------------------------------
def cabo(nome, z0, z1, a, b, sem, zs=None, lados=None, tampa=(False, False)):
    fc = campo(A.cabo, z0 - 30, z1 + 30, a, b, sem)
    return parte(nome, "couro", fina(torno(fc[0], [z0, z1] if zs is None else zs, lados or vs(10, 6), 45, tampa), nome, fc), 50)


def couro(nome, z0, z1, a, b, passo, sem):
    fc = campo(A.punho_couro, z0, z1, a, b, passo, sem)
    zs = vs([z0 + .7, z0 + 5, z1 - 5, z1 - .7], [z0 + .7, z1 - .7])
    return parte(nome, "couro", fina(torno(fc[0], zs, vs(12, 6), 45), nome, fc), 50)


def aro(nome, z, a, b, alto, grosso):
    fa = campo(A.anel, z, a, b, alto, grosso)
    h = alto / 2
    zs = vs([z - h - .5, z - h + 2, z - h + 8, z + h - 8, z + h - 2, z + h + .5], [z - h - .4, z - h + 3, z + h - 3, z + h + .4])
    M = torno(fa[0], zs, vs(12, 6), 70)
    q = M.V[:, 2]
    M.V[(q < zs[0] + .1) | (q > zs[-1] - .1), :2] *= .90               # as pontas entram na haste
    return parte(nome, "ferro", fina(M, nome, fa), 40)


def canela(nome, z0, z1, r, abre):
    fo = campo(A.osso_comprido, z0, z1, r, abre)
    L = z1 - z0
    return parte(nome, "osso", fina(torno(fo[0], [z0 + u * L for u in vs((.01, .12, .22, .32, .52, .72, .84, .92, .99), (.01, .16, .34, .72, .99))], vs(12, 7), 60), nome, fo, osso=True), 60)


# --------------------------------------------------------------------------
# Machado de guerra
# --------------------------------------------------------------------------
def machado():
    H = A.MH
    fl = campo(A.machado_lamina)
    g = lambda x, z: fl[0](np.stack([x, 0 * x, z + H], 1).astype(np.float32))  # noqa: E731
    leva = lambda U, h: np.stack([U[:, 0], h, U[:, 1] + H], 1)  # noqa: E731
    q = contorno(g, (-24, -330), (262, 270), vs(44, 24))
    ar = C.cKDTree(curva([(x, z, 0) for x, z in A.FIO_M], 3)[:, :2])
    fio_ = lambda U: ar.query(U)[0] < 17  # noqa: E731
    d = curva([(x, z, 0) for x, z in A.FIO_M], 4)[:, :2]
    t = unit(np.gradient(d, axis=0))
    p = d + np.stack([t[:, 1], -t[:, 0]], 1) * (33 if np.cross(np.r_[t[len(t) // 2], 0], [-1, 0, 0])[2] < 0 else -33)
    p = p[g(*p.T) < -4]
    p = p[np.linspace(0, len(p) - 1, vs(12, 6)).astype(int)]
    li = [p] + [np.array([(x, z) for z in zz]) for x, zz in vs(((62, (-44, 4, 52)), (104, (-88, 0, 92)), (150, (-196, -90, 20, 120, 200))), ((62, (-40, 48)), (128, (-120, 110))))]
    M = prancha(q, li, grossura(fl[0], (0, 1, 0), leva, 40), leva, fio_)
    ps = [parte("lamina", "ferro", fina(M, "lamina", fl), vs(14, 24))]
    fo = campo(A.machado_olho)
    zs = [H + z for z in vs((-75, -71, -50, -46, 46, 50, 71, 75), (-74, -69, 69, 74))]
    ps.append(parte("olho", "ferro", fina(torno(fo[0], zs, vs(14, 8), 41, (True, True)), "olho", fo, 22), 35))
    cor = lambda x, y, z, c: [(x, y - c, z), (x, y, z - c), (x, -y, z - c), (x, -y + c, z), (x, -y + c, -z), (x, -y, -z + c), (x, y, -z + c), (x, y - c, -z)]  # noqa: E731
    qd = lambda x, y, z, c: [(x, y, z), (x, -y, z), (x, -y, -z), (x, y, -z)]  # noqa: E731
    S = [vs(cor, qd)(*k) for k in vs([(-20, 22, 34, 5), (-60, 24, 32, 5), (-104, 33, 44, 6), (-111, 28, 39, 6)], [(-20, 22, 34, 5), (-62, 24, 32, 5), (-111, 32, 43, 6)])]
    ps.append(parte("martelo", "ferro", fina(anilhas(np.array(S, float) + [0, 0, H], (False, True)), "olho", fo, 22), 30))
    b = [(0, 58), (74, 48), (96, 0), (74, -48), (0, -58)]
    M = prancha(np.array(b, float)[::-1], [], lambda U: np.where(U[:, 0] > 60, 21, 25), leva, lambda U: U[:, 0] > 1e9)
    ps.append(parte("face", "ferro", fina(M, "olho", fo, 22), 30))
    ps += [cabo("haste", -585, 292, 21, 18, 2, None), canela("osso", H - 372, H - 72, 23, 1.32), aro("aro_1", H - 92, 32, 30, 34, 6), aro("aro_2", H - 362, 32, 30, 34, 6)]
    ps += [couro("couro_1", -560, -240, 23.5, 20.5, 26, 1), couro("couro_2", -110, 130, 23.5, 20.5, 26, 2), ponta_de_ferro("ponteira", -640, 24, 24, 21, 44)]
    return ps, dict(lamina=("lamina",), madeira=("haste",), peso=dict(haste=.7, lamina=1.15, couro=.85), ponta=H + 258, fim=-640, esquerda=-490)


def ponta_de_ferro(nome, z, r, a, b, alto):
    """O pé da haste: ponteira e a braçadeira por cima."""
    fp = une(campo(A.ponteira, z, r), campo(A.anel, z + 34, a, b, alto, 6)) if alto == 44 else une(campo(A.ponteira, z, r), campo(A.anel, z + 42, a, b, 24, 5))
    topo = z + (56 if alto == 44 else 54)
    return parte(nome, "ferro", fina(torno(fp[0], vs([z + .5, z + 4, z + 13, topo - 8, topo - 2, topo + .3], [z + .5, z + 13, topo]), vs(12, 6), 60, (True, False)), nome, fp), 40)


def anilhas(S, tampa=(True, True)):
    """Liga secções já feitas (m x k x 3)."""
    m, k = S.shape[:2]
    V, F = list(S.reshape(-1, 3)), []
    for i in range(m - 1):
        for j in range(k):
            a, b, c, d = i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j
            F += [(a, b, c), (a, c, d)]
    for q, i in ((0, 0), (1, m - 1)):
        if tampa[q]:
            F += [(i * k, i * k + j, i * k + j + 1)[::1 if q else -1] for j in range(1, k - 1)]
    return para_fora(Malha(V, F), S.mean(1))


# --------------------------------------------------------------------------
# Lança
# --------------------------------------------------------------------------
def lanca():
    Z0, Z1 = A.LZ + 232, A.LZ + 770
    ff = campo(A.lanca_folha)
    fa = campo(A.lanca_alvado)
    g = lambda x, z: ff[0](np.stack([x, 0 * x, z], 1).astype(np.float32))  # noqa: E731
    q = contorno(g, (-84, Z0 + 2), (84, Z1 + 4), vs(32, 18), 1.0)
    li = [[(0, z) for z in vs((Z0 + 30, Z0 + 130, Z0 + 300, Z0 + 480, Z1 - 40), (Z0 + 40, Z0 + 260, Z1 - 60))]]
    if not LEVE[0]:
        li += [[(s * 11, Z0 + 60), (s * 10, Z0 + 180), (s * 7, Z0 + 400)] for s in (-1, 1)]
        for s in (-1, 1):
            l = _bisel(q, 16, lambda p: (p[:, 0] * s > 14) & (p[:, 1] > Z0 + 90))
            l = l[np.argsort(l[:, 1])]
            li.append(l[np.r_[True, np.linalg.norm(np.diff(l, axis=0), axis=1) > 20]])
    M = prancha(q, li, grossura(ff[0], (0, 1, 0), XZ, 24), XZ, lambda U: U[:, 1] > Z0 + 66)
    L = A.LZ
    ps = [parte("lamina", "ferro", fina(M, "lamina", ff), vs(16, 28)),
          parte("alvado", "ferro", fina(torno(fa[0], [L + z for z in vs((187, 190, 206, 210, 236, 264, 311), (187, 191, 208, 262, 311))], vs(12, 7), 60), "alvado", fa), 40),
          canela("osso", L, L + 204, 23, 1.28), aro("aro_1", L + 12, 33, 31, 34, 6)]
    fx = campo(A.anel, L - 22, 21, 21, 20, 6)
    ps += [parte("atadura", "couro", fina(torno(fx[0], vs([L - 33, L - 28, L - 16, L - 6], [L - 32, L - 8]), vs(12, 6), 60), "atadura", fx), 40)]
    ps += [cabo("haste", -580, L, 20, 20, 5, vs([-566, 200, L], [-566, L])), couro("couro_1", -130, 130, 22, 22, 26, 3), couro("couro_2", 330, 660, 22, 22, 26, 4), ponta_de_ferro("ponteira", -620, 24, 20, 20, 24)]
    ps.append(crina_da_lanca())
    return ps, dict(lamina=("lamina",), madeira=("haste",), peso=dict(haste=.55, lamina=1.1, couro=.7, crina=.8), ponta=Z1, fim=-620, esquerda=60)


def crina_da_lanca():
    """Metade do comprimento do desenho e rasgada: duas camadas de barra partida em bicos desiguais, coladas à haste, e umas mechas soltas."""
    z0 = A.LZ - 5
    out = []

    def saia(n, r, comp, gira, bicos):
        """n bicos à volta; entre dois bicos a barra sobe."""
        k = 2 * n
        an = np.arange(k) * 2 * math.pi / k + gira
        fim = np.where(np.arange(k) % 2 == 0, np.repeat(bicos, 2)[:k], .42 * np.repeat(bicos, 2)[:k]) * comp
        S = []
        for f, rr in ((0, r[0]), (.34, r[1]), (1, r[2])):
            zz = z0 - f * fim if f == 1 else np.full(k, z0 - f * comp * .9)
            q = rr * (1 + (.10 * np.sin(an * 2 + gira * 3) if f else 0)) * np.where((np.arange(k) % 2 == 1) & (f == 1), 1.10, 1)
            S.append(np.stack([q * np.cos(an + .10 * f), q * np.sin(an + .10 * f), np.minimum(zz, z0 - f * 30)], 1))
        S = np.array(S)
        C_ = np.c_[0 * S[:, :1, 0], 0 * S[:, :1, 0], S[..., 2].mean(1)]
        M = para_fora(anilhas(S, (False, False)), C_)
        u = np.tile(np.r_[an - gira, 0], 1)[:k] * r[1]
        uv = np.stack([np.tile(u, 3), z0 - S.reshape(-1, 3)[:, 2]], 1)
        T_ = uv[M.F]
        volta = np.ptp(T_[..., 0], axis=1) > math.pi * r[1]
        T_[..., 0] += volta[:, None] * (T_[..., 0] < math.pi * r[1]) * 2 * math.pi * r[1]
        M.T = T_
        out.append(M)
    saia(vs(7, 4), (27, 41, 33), 172, .2, np.array(vs((1.0, .62, .88, .50, 1.08, .74, .56), (1.0, .60, 1.08, .74))))
    if not LEVE[0]:
        saia(6, (28, 47, 45), 124, .75, np.array((.80, 1.10, .55, .95, .66, 1.18)))
    for a, L, w, ab in vs(((.5, 128, 15, 20), (1.9, 92, 13, 24), (2.8, 168, 12, 10), (3.9, 118, 16, 22), (5.3, 150, 13, 16)), ((.9, 120, 21, 18), (2.9, 158, 19, 14), (4.9, 96, 22, 20))):
        u, l = A3(math.cos(a), math.sin(a), 0), A3(-math.sin(a), math.cos(a), 0)
        pts = np.array([u * 27 + [0, 0, z0], u * (40 + ab * .6) + [0, 0, z0 - L * .28], u * (37 + ab) + l * 6 + [0, 0, z0 - L * .68], u * (35 + ab * .8) + l * 10 + [0, 0, z0 - L]])
        if LEVE[0]:
            pts = pts[[0, 1, 3]]
        k = np.array(vs((.7, 1.0, .72, .06), (.7, 1.0, .06)))
        out.append(vara(pts, np.tile(u, (len(pts), 1)), np.stack([[(-w * q, -2), (0, 6 * q + 1), (w * q, -2)] for q in k]), (False, True)))
    m = soma(out)
    m.T = m.T / 1000 + np.repeat(np.repeat(np.arange(len(out)), [len(o.F) for o in out])[:, None, None], 3, 1) * [.5, 0]
    m.S, m.campo = None, None
    return parte("crina", "crina", m, 100)


# --------------------------------------------------------------------------
# Maça
# --------------------------------------------------------------------------
def maca():
    H = A.GH
    fc = campo(A.maca_cabeca)
    plano = lambda U: np.stack([U[:, 0], 0 * U[:, 0], U[:, 1] + H], 1)  # noqa: E731
    g = lambda u, z: np.where(u < 24, 9.0, fc[0](plano(np.stack([u, z], 1)).astype(np.float32)))  # noqa: E731
    q = contorno(g, (18, -136), (130, 144), vs(22, 10), 1.0)
    ps, copia = [], {}
    for i in range(6):
        an = i * math.pi / 3
        co, se = math.cos(an), math.sin(an)
        leva = lambda U, h, co=co, se=se: np.stack([U[:, 0] * co - h * se, U[:, 0] * se + h * co, U[:, 1] + H], 1)  # noqa: E731
        gr = lambda U: np.maximum(np.interp(U[:, 0], [30, 60, 96, 122], [11, 16.5, 12, 6.5]) - 1.0, 1)  # noqa: E731
        M = prancha(q, [], gr, leva, lambda U: U[:, 0] > 1e9)
        ps.append(parte(f"aba_{i}", "ferro", fina(M, "cabeca", fc, 18), 30))
        if i > 1:
            copia[f"aba_{i}"] = f"aba_{i % 2}"
    fr = lambda P: C.smax(np.hypot(P[:, 0], P[:, 1]) - np.interp(P[:, 2] - H, [-140, -84], [33, 45]), np.abs(P[:, 2] - H + 106) - 34, 6)  # noqa: E731
    ft = lambda P: C.smax(np.hypot(P[:, 0], P[:, 1]) - np.interp(P[:, 2] - H, [56, 104, 146], [50, 42, 16]), np.abs(P[:, 2] - H - 102) - 44, 7)  # noqa: E731
    ps.append(parte("copo", "ferro", fina(torno(fr, [H + z for z in vs((-139, -134, -80, -74), (-138, -74))], vs(12, 6), 60, (False, True)), "cabeca", fc, 18), 40))
    ps.append(parte("tampa", "ferro", fina(torno(ft, [H + z for z in vs((60, 66, 102, 136, 144), (60, 104, 143))], vs(12, 6), 60, (True, True)), "cabeca", fc, 18), 40))
    bola = lambda P: (np.sqrt((P[:, 0] / 34) ** 2 + (P[:, 1] / 34) ** 2 + ((P[:, 2] - H + 8) / 78) ** 2) - 1) * 34 + 1.6 * C.ruido(P, 20, 3)  # noqa: E731
    ps.append(parte("brasa", "negro", torno(bola, [H - 8 + z for z in vs((-66, -40, -12, 16, 44, 66), (-64, -20, 24, 64))], vs(10, 6), 60), 80))
    ps += [canela("osso", H - 356, H - 132, 23, 1.28), aro("aro_1", H - 350, 31, 29, 30, 6), aro("aro_2", H - 142, 32, 30, 30, 6), couro("couro", vs(-112, -122), H - 366, 22, 20, 24, 5)]
    fp = campo(A.maca_pomo)
    ps.append(parte("pomo", "ferro", fina(torno(fp[0], vs([-187.5, -182, -168, -150, -136, -113, -110], [-187, -174, -134, -116]), vs(12, 6), 60, (True, False)), "pomo", fp), 45))
    lum = lambda P: faixa(np.abs(P[:, 2] - H + 8), 66, 34) * faixa(C.ruido(P.astype(np.float32), 52, 9), -1.2, .5, .35, .95)  # noqa: E731
    return ps, dict(brasa=dict(brasa=lum), copia=copia, peso=dict(brasa=1.0, couro=.8), geada=.08, ponta=H + 146, fim=-190)


# --------------------------------------------------------------------------
# Escudo
# --------------------------------------------------------------------------
def _face(x, z, h):
    return np.stack([x, 74 * (np.abs(x) / 254) ** 1.7 + 26 * (z / 446) ** 2 - 92 - h, z], -1)


def _dentes():
    """[(raiz, ponta, meia largura, lado)] dos molares e dos incisivos, como em `conceitos/armas.py`."""
    c = curva([(x, z, 0) for x, z, _, _ in A.RAMO], 2)[:, :2]
    out = []
    for i in range(6):
        k = np.argmin(np.abs(c[:, 1] - (44 - 34 * i)))
        tg = unit(c[min(k + 4, len(c) - 1)] - c[k - 4])
        n = A3(tg[1], -tg[0])
        n = n if n[0] < 0 else -n
        b = c[k] + n * (18 - 1.5 * i)
        al, ca = (49, 54, 51, 55, 50, 45)[i], (15.2, 14.2, 15.6, 14.6, 15.4, 13.4)[i]
        a0, a1 = A3(*A._sobre_escudo(*b, 14)), A3(*A._sobre_escudo(*(b + n * (13 + i % 2 * 3)), al + 9))
        out.append((a0, a1, ca, 12, A3(tg[0], 0, tg[1]), i))
    fr = []
    for x, r, L, ab in ((9.5, 9.6, 74, .02), (28.5, 9.4, 69, .13), (46, 8.6, 58, .27)):
        u = A3(math.sin(ab), 0, -math.cos(ab))
        p = A3(x * .86, A._sobre_escudo(0, -300, 24)[1], -296 + 13 * (x / 46) ** 2)
        fr.append((p, p + u * L * .5 + [0, -13, 0], p + u * (L + 7) + [0, -23, 0], r))
    return out, fr


def escudo():
    fc, fa, fq = campo(A.escudo_campo), campo(A.escudo_aro), campo(A.escudo_queixada)
    ps = []
    pol = A._escudo_pol()
    g = lambda x, z: poligono(x, z, pol)  # noqa: E731
    mord = lambda x, z: -(np.hypot((x - 222) * .8 + (z + 118) * .45, (z + 118) * 1.5) - 34)  # noqa: E731
    q = contorno(lambda x, z: np.maximum(g(x, z), mord(x, z)), (-270, -460), (270, 345), vs(30, 18), 3)
    # uma casca só: aro e campo, do meio para fora
    na = lambda f, U, alto=60: _face(U[:, 0], U[:, 1], 0) - np.outer(raio(f, _face(U[:, 0], U[:, 1], -4), np.broadcast_to(A3(0, -1, 0), (len(U), 3)), alto, .4) - 4, [0, 1, 0]) * 1.0  # noqa: E731
    tudo = une(fc, fa)
    dentro = _bisel(q, 50, lambda p: np.abs(p[:, 0]) < 1e9)
    dentro = dentro[np.r_[True, np.linalg.norm(np.diff(dentro, axis=0), axis=1) > vs(30, 60)]]
    from mathutils.geometry import delaunay_2d_cdt
    mio = [(0, z) for z in vs((260, 150, 30, -90, -210, -320), (230, 0, -230))] + ([(x * s, z) for s in (-1, 1) for x, z in ((110, 200), (130, 60), (100, -80), (60, -210))] if not LEVE[0] else [(s * 125, 60) for s in (-1, 1)])
    bei = dentro * 1.0
    fun = np.array([p + unit(-p) * 5 for p in bei])                     # o degrau do aro para o campo
    pts, lig = [], []
    for l, fecha in ((q, 1), (bei, 1), (fun, 1)) if not LEVE[0] else ((q, 1), (bei, 1)):
        k, n = len(pts), len(l)
        pts += [tuple(p) for p in l]
        lig += [(k + i, k + (i + 1) % n) for i in range(n)]
    pts += mio
    kq = len(pts) - len(mio)
    lig += [(kq + i, kq + i + 1) for i in range(vs(6, 3) - 1)]
    r = delaunay_2d_cdt(pts, lig, [], 1, 1e-3)
    U, Q = np.array(r[0]), np.array([t for t in r[2] if len(t) == 3])
    ce = U[Q].mean(1)
    Q = Q[poligono(ce[:, 0], ce[:, 1], q) < 0]
    s = U[Q]
    ar = (s[:, 1, 0] - s[:, 0, 0]) * (s[:, 2, 1] - s[:, 0, 1]) - (s[:, 1, 1] - s[:, 0, 1]) * (s[:, 2, 0] - s[:, 0, 0])
    Q[ar < 0] = Q[ar < 0][:, ::-1]                                     # x para a direita, z para cima, visto de -Y: face para fora
    gu = poligono(U[:, 0], U[:, 1], q)
    V = na(tudo[0], U)
    fora = gu > -.5
    V[fora] = _face(U[fora, 0], U[fora, 1], 22)                        # quina da frente do aro
    vol = [int(np.argmin(np.hypot(*(U - p).T))) for p in q]
    k0 = len(V)
    V = np.vstack([V, _face(q[:, 0], q[:, 1], -3)])                    # e a de trás
    m = len(q)
    F = [tuple(t) for t in Q]
    for i in range(m):
        a, b, c, d = vol[i], vol[(i + 1) % m], k0 + (i + 1) % m, k0 + i
        F += [(b, a, d), (b, d, c)]
    ps.append(parte("chapa", "ferro_pardo", fina(Malha(V, F), "chapa", tudo, 30, 8), 40))
    from mathutils.bvhtree import BVHTree
    frente = BVHTree.FromPolygons(V.tolist(), [tuple(int(i) for i in t) for t in F])

    def pousa(M):
        """O avesso do osso fica à frente da chapa: senão atravessa-a e vê-se por dentro do escudo, de costas."""
        for v in M.V:
            h = frente.ray_cast((v[0], -400, v[2]), (0, 1, 0))[0]
            if h is not None:
                v[1] = min(v[1], h.y - vs(5, 8))
        return M
    # a queixada
    al = [(168, 250, 13, 21), (176, 206, 13, 34), (177, 130, 14, 45), (159, 52, 17, 45), (131, -30, 19, 34), (99, -112, 20, 28), (66, -196, 19, 23), (40, -262, 18, 23), (12, -292, 17, 26)]
    al = al if not LEVE[0] else [al[i] for i in (0, 2, 4, 6, 8)]
    copia = {}
    for l, s in (("E", 1), ("D", -1)):
        pts = [(s * x, float(_face(np.array(float(x)), np.array(float(z)), a)[1]), z, a, b) for x, z, a, b in al]
        if s < 0:                                                      # este ramo tem o côndilo inteiro
            pts = [(s * 159, float(_face(np.array(159.), np.array(290.), 18)[1]), 296, 12, 22)] + pts
        ps.append(parte("ramo_" + l, "osso", pousa(fina(barra(pts, (0, 1, 0), vs(len(pts) + 2, len(pts)), vs(8, 5), (True, False), 2.6), "queixada", fq, 26, 6, osso=True)), 60))
        co = [(s * x, *A._sobre_escudo(x, z, h)[1:], a, b) for x, z, h, a, b in ((138, 180, 16, 10, 24), (113, 226, 23, 9, 15), (110, 280, 27, 5, 6))]
        ps.append(parte("coronoide_" + l, "osso", pousa(fina(barra(co, (0, 1, 0), vs(4, 3), vs(6, 4), (False, True), 2.2), "queixada", fq, 26, 6, osso=True)), 60))
    mol, fre = _dentes()
    md, bl = [], []
    for s in (1, -1):
        lista = mol
        if LEVE[0]:                                                    # leve: dois a dois
            lista = [(np.add(a[0], b[0]) / 2, np.add(a[1], b[1]) / 2, (a[2] + b[2]) * 1.02, 12, a[4], a[5]) for a, b in zip(mol[::2], mol[1::2])]
        for a0, a1, ca, gr, tg, i in lista:
            if s < 0 and i == 2:
                if LEVE[0]:
                    a1 = (a0 + a1) / 2 + tg * 0
                else:
                    a1 = a0 + (a1 - a0) * .30
            k = A3(s, 1, 1)
            e = unit(a1 - a0)
            w = unit(np.cross(e, tg)) * gr
            S = np.array([[c + tg * u * ca * f + w * v * f for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c, f in vs(((a0, .95), (a1 - e * 5, 1.0), (a1, .80)), ((a0, .95), (a1, .92)))])
            md.append(anilhas(S * k, (False, True)))
        fl = fre if not LEVE[0] else []
        for a, b, c, rr in fl:
            S = np.array([[p * [s, 1, 1] + [x * rr * f, y * 9, 0] for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, f in ((a, .9), (b, 1.05), (c, .95))])
            bl.append(anilhas(S, (False, True)))
    if LEVE[0]:                                                        # os seis da frente num leque
        S = np.array([[(x, y0 + y, z) for x, y in ((-w, -9), (w, -9), (w, 8), (-w, 8))] for w, y0, z in ((44, _face(np.array(0.), np.array(-300.), 24)[1], -292), (57, _face(np.array(0.), np.array(-300.), 24)[1] - 13, -330), (62, _face(np.array(0.), np.array(-300.), 24)[1] - 21, -371))], float)
        bl.append(anilhas(S, (False, True)))
    for n, l in (("molares", md), ("incisivos", bl)):
        ps.append(parte(n, "dente", pousa(fina(soma(l), "queixada", fq, 24, 6, osso=True)), 40))
    # cintas de ferro, em ponte por cima do osso
    for k in range(3):
        ft = campo(A.escudo_tala, k)
        x0, z0, gi = ((152, 128, 6), (-152, 128, -6), (0, -216, 0))[k]
        L, alto = ((92, 34), (92, 34), (112, 34))[k]
        us = np.array(vs((-1, -.86, -.68, .68, .86, 1), (-1, -.68, .68, 1))) * (L - 1)
        co, se = math.cos(math.radians(gi)), math.sin(math.radians(gi))
        S = []
        todos = np.linspace(-1, 1, 61) * (L - 1)

        def alto_em(u, v):
            """Quanto a cinta sobe em u; toma o troço todo até aos vizinhos, para a corda não afundar no osso."""
            i = np.argmin(np.abs(us - u))
            t = todos[(todos >= us[max(i - 1, 0)] - .1) & (todos <= us[min(i + 1, len(us) - 1)] + .1)] if 0 < i < len(us) - 1 else np.array([u])
            x, z = x0 + t * co - v * (alto / 2 - 1) * se, z0 + t * se + v * (alto / 2 - 1) * co
            o = _face(x, z, 0.)
            return max(float((raio(lambda P: ft[0](P), o + [0, 30, 0], np.tile(A3(0, -1, 0), (len(o), 1)), 160) - 30).max()), 8)
        for u in us:
            anel_ = []
            for v in (-1, 1):
                x, z = x0 + u * co - v * (alto / 2 - 1) * se, z0 + u * se + v * (alto / 2 - 1) * co
                o = _face(np.array([x]), np.array([z]), 0.)
                t_ = alto_em(u, v)
                anel_.append((o[0] - [0, t_, 0], o[0] - [0, t_ - 11, 0]))
            S.append([anel_[0][1], anel_[0][0], anel_[1][0], anel_[1][1]])
        ps.append(parte(f"tala_{k}", "ferro", fina(anilhas(np.array(S, float), (True, True)), f"tala_{k}", ft, 18), 30))
    # por trás: duas correias, perto do cotovelo e no punho da manopla, à volta do antebraço, que fica quase a prumo atrás do escudo (ver ESCUDO)
    for n, z, xc, yc, w, la in (("correia_1", 160, 4, 148, 64, 46), ("correia_2", 75, 0, 84, 54, 34)):
        pt = [(xc - w - 6, -78), (xc - w, yc), (xc - w * .55, yc + w * .82), (xc + w * .55, yc + w * .82), (xc + w, yc), (xc + w + 6, -78)] if not LEVE[0] else [(xc - w - 6, -78), (xc - w * .8, yc + w * .7), (xc + w * .8, yc + w * .7), (xc + w + 6, -78)]
        S = np.array([[(x, y, z - la / 2), (x, y, z + la / 2)] for x, y in pt], float)
        F = [f for i in range(len(pt) - 1) for f in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))]
        ps.append(parte(n, "couro", Malha(S.reshape(-1, 3), F), 60))

    cont = curva([(x, z, 0) for x, z in A.CONTORNO], 4)[:, :2]
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cont, axis=0), axis=1))]
    ce = []
    for u in (.07, .22, .37, .52, .68, .84):
        i = np.argmin(np.abs(s_ / s_[-1] - u))
        p = cont[i] + unit(A3(0, -40) - cont[i]) * 25
        ce += [p * [l, 1] for l in (-1, 1) if (l, u) != (1, .68)]
    ce = np.array(ce)

    def rebites(P):
        return faixa(C.cKDTree(ce).query(P[:, [0, 2]])[0], vs(11.5, 13), vs(9, 9)) * (P[:, 1] < 40)
    aro_ = lambda P: poligono(P[:, 0], P[:, 2], pol) > -51  # noqa: E731
    return ps, dict(id=dict(chapa=("ferro", aro_)), rebite=dict(chapa=rebites), copia=copia, peso=dict(chapa=1.0, ramo=1.1, molares=1.2, incisivos=1.2, correia=.5, tala=1.0), cima=(0, -.35, 1), geada=.12)


FAZ = dict(espada=espada, escudo=escudo, machado=machado, lanca=lanca, maca=maca)


# --------------------------------------------------------------------------
# Pintura: a do corpo, mais o fio, a madeira queimada e a brasa funda
# --------------------------------------------------------------------------
def fio(t):
    """O ferro negro do corpo, riscado ao comprido, com o gume de aço limpo."""
    c, r, met = T.ferro(t, 0)
    ris = t.ruido(.030, 201, 4, .7, (1, 1, .05))
    larga = t.ruido(.16, 202, 4)
    c = mix(faixa(larga, .40, .60) * .45, c, "#1E2023")
    c = mix(.25, c, "#26282C")
    c = mix(faixa(ris, .60, .74) * .30, c, "#7C8185")
    g = faixa(t.quina + (t.ruido(.022, 203, 4, .7) - .5) * 1.5, .38, .62)
    c = mix(g * faixa(larga, .30, .70, 1.0, .72), c, mix(faixa(ris, .42, .64), "#C2C7CA", "#969B9F"))
    r = r * (1 - g) + g * faixa(ris, .35, .65, .30, .46)
    return c, r, met * (1 - .30 * g)


def madeira(t):
    """Freixo endurecido ao fogo: quase preto, veio aberto; clareia só onde a mão gastou."""
    v, n = t.ruido(.013, 211, 5, .72, (1, 1, .05)), t.ruido(.14, 212, 4)
    c = mix(faixa(v, .40, .62), "#3A2C21", "#140E0A")
    c = mix(faixa(n, .46, .68) * .6, c, "#17110D")
    c = mix(t.quina * faixa(v, .55, .40) * .5, c, "#5E4836")
    c = mix(faixa(t.ao, .55, .15) * .7, c, "#0A0705")
    t.h += .0012 * (v - .5)
    return c, faixa(v, .3, .7, .62, .85), np.zeros(len(t.P))


def lume(t, luz):
    """Carvões quase apagados: crosta preta, vermelho-escuro nas fendas. As cores são as da brasa do corpo."""
    Q = t.P + .012 * np.stack([t.ruido(.03, 221 + k, 3) - .5 for k in range(3)], 1) * 3
    a, b, tom = T.voronoi3(Q, max(.013, t.px * 4.5), 225)
    fenda, miolo = faixa(b - a, .26, .02), faixa(t.ruido(.045, 226, 3), .42, .60)
    fogo = np.clip(fenda * (.10 + .75 * miolo) + .10 * miolo * tom, 0, 1.0) * luz
    c = mix(faixa(t.ruido(.02, 227, 4), .4, .65), "#0B0706", "#1C1310")
    c = mix(luz * .6, c, "#2A0705")
    em = mix(faixa(fogo, .05, .42), T.lin("#3A0403"), T.lin("#B8150A")) * faixa(fogo, .02, .20)[:, None]
    em = mix(faixa(fogo, .55, 1.0) * .8, em, T.lin("#E03018"))
    t.h -= .0016 * fenda * luz
    return c, np.full(len(t.P), .92), em


def pinta(m, inf, versao):
    leve = versao == "leve"
    forma = m["id"].shape
    mm = m["pos"].reshape(-1, 3) * 1000
    idx = {n: i for i, n in enumerate(m["nomes"])}
    ids = m["id"].copy()
    for n, (cor, onde) in inf.get("id", {}).items():
        q = (m["peca"] == idx[n]) & onde(mm.astype(np.float32)).reshape(forma)
        ids[q] = IDS.index(cor)
    luz = np.zeros(forma, np.float32)
    for n, onde in inf.get("brasa", {}).items():
        q = m["peca"] == idx[n]
        luz[q] = onde(m["pos"][q].astype(np.float32) * 1000)
    mm = mm.astype(np.float32)
    m = dict(m, id=ids, pos=m["pos"] + np.float32([0, 0, 6]))          # longe do chão: o ferro das pernas é mais roçado
    passo, local = T._passo(m)
    cor, asp, met = np.zeros(forma + (3,), np.float32), np.full(forma, .8, np.float32), np.zeros(forma, np.float32)
    emi, h = np.zeros(forma + (3,), np.float32), np.zeros(forma, np.float32)
    eh = lambda *n: np.isin(ids, [IDS.index(x) for x in n])  # noqa: E731
    de = lambda ns: np.isin(m["peca"], [idx[n] for n in ns if n in idx])  # noqa: E731
    lam, mad = de(inf.get("lamina", ())), de(inf.get("madeira", ()))
    cima = unit(A3(*inf.get("cima", (0, 1, .3))))
    for q, faz in ((eh("ferro") & ~lam, lambda t: T.ferro(t, 0)), (eh("ferro") & lam, fio), (eh("ferro_pardo"), lambda t: T.ferro(t, 1)), (eh("osso", "dente"), T.osso),
                   (eh("couro") & ~mad, T.couro), (eh("couro") & mad, madeira), (eh("crina"), T.crina)):
        if not q.any():
            continue
        t = T.Texels(m, q, float(np.median(passo[m["peca"][q]])), leve, local)
        if not (eh("ferro")[q] & lam[q]).any():
            t.quina = t.quina * (.62 if eh("ferro", "ferro_pardo")[q].any() else 1)     # as armas são quase só quina: menos que na armadura
        t.dente, t.orbita = ids[q] == IDS.index("dente"), np.zeros(int(q.sum()), bool)
        c, r, k = faz(t)
        if eh("osso", "dente")[q].any():                                # peças pequenas: nódoas mais fracas, e o dente quase da cor do osso
            if t.dente.any():
                d, t.dente = t.dente, np.zeros(len(t.dente), bool)
                c = np.where(d[:, None], c * .45 + faz(t)[0] * .55, c)
            c = mix(.30 * faixa(t.ao, .3, .7) * faixa(c.mean(1), .05, .20), c, "#C3B697")
        if eh("ferro", "ferro_pardo")[q].any():                        # geada: só no ferro, no lado que costuma ficar para cima
            c, r, g = t.geada(c, r, inf.get("geada", .13) * np.clip((t.N @ cima - .25) / .6, 0, 1), .80)
            k = k * (1 - g)
        cor[q], asp[q], met[q], h[q] = c, r, np.clip(k, 0, 1), t.h
    for n, onde in inf.get("escuro", {}).items():                      # furos
        q = m["peca"] == idx[n]
        f = onde(mm.reshape(forma + (3,))[q]).astype(np.float32)
        cor[q], met[q], asp[q] = mix(f * .92, cor[q], "#060607"), met[q] * (1 - f), np.maximum(asp[q], f * .8)
        h[q] -= .0022 * f
    for n, onde in inf.get("rebite", {}).items():
        q = m["peca"] == idx[n]
        f = onde(mm.reshape(forma + (3,))[q]).astype(np.float32)
        meio = f * (1 - f) * 4                                         # a beira guarda sombra, a cabeça está polida
        cor[q] = mix(meio * .7, mix(f * .75, cor[q], "#6E665C"), "#0A0807")
        h[q] += .0030 * f
    q = luz > .01
    if q.any():
        t = T.Texels(m, q, float(np.median(passo[m["peca"][q]])), leve, local)
        c, r, e = lume(t, luz[q])
        f = faixa(luz[q], .02, .5)
        cor[q], asp[q], met[q], emi[q], h[q] = mix(f, cor[q], c), asp[q] * (1 - f) + r * f, met[q] * (1 - f), e, h[q] + t.h
        d = T.ndi.gaussian_filter(luz, 6 if not leve else 3)            # clarão no ferro à volta
        cor = mix(np.clip(d * 1.2, 0, 1) * .35 * (luz < .5), cor, "#5A1A12")
    out = dict(cor=T.srgb(cor).astype(np.float32), normal=T._inclina(m["normal"], h, passo, m["peca"]).astype(np.float32),
               orm=np.stack([m["ao"], np.clip(asp, .28, 1), met], -1).astype(np.float32))
    if q.any():
        out["emissao"] = T.srgb(emi).astype(np.float32)
    return T._entre_ilhas(out, m["pos"])


# --------------------------------------------------------------------------
# Ficheiro
# --------------------------------------------------------------------------
PARA_GLTF = np.array([(0, -1, 0), (0, 0, -1), (1, 0, 0)], float)       # conceito -> Blender, para sair no glTF com haste +Z e gume +Y


def grava(partes, pint, nome, caminho):
    X.limpar()
    R = np.eye(3) if nome == "escudo" else PARA_GLTF
    with tempfile.TemporaryDirectory() as t:
        for p in partes:
            p.N = montar.cantos(p.V, p.F, p.quina)
        arr = [Parte(p.nome, "arma", p.cor, Malha(p.V @ R.T, p.F, p.N @ R.T), {"arma": 1.0}, p.quina) for p in partes]
        for a, p in zip(arr, partes):
            a.UV = p.UV
        mat = X.material("arma_" + nome, _imagens(pint, t, nome))
        o = _malha(arr, "arma_" + nome, mat)
        X.glb(caminho)
        n = len(o.data.polygons)
    return n


def _imagens(pint, pasta, nome):
    if not LEVE[0]:
        return X.imagens({k: v for k, v in pint.items()}, pasta, nome)
    for menos in range(0, 40, 4):                                      # leve: ficheiro até uns 120 KB
        out = {}
        for k, x in pint.items():
            out[k] = pathlib.Path(pasta) / f"{nome}_{k}.jpg"
            X.Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).save(out[k], quality=dict(cor=82, normal=80, orm=74, emissao=74)[k] - menos, subsampling=0 if k == "normal" else 2, optimize=True)
        if sum(c.stat().st_size for c in out.values()) < 84_000:
            break
    return out


def _malha(partes, nome, mat):
    k = np.r_[0, np.cumsum([len(p.V) for p in partes])]
    me = bpy.data.meshes.new(nome)
    me.from_pydata(np.vstack([p.V for p in partes]).tolist(), [], np.vstack([p.F + a for p, a in zip(partes, k)]).tolist())
    me.materials.append(mat)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.vstack([p.UV for p in partes]).astype(np.float32).ravel())
    me.normals_split_custom_set(np.vstack([p.N for p in partes]).reshape(-1, 3).tolist())
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def faz(nome, versao, so_pinta=False):
    t0 = time.time()
    LEVE[0] = versao == "leve"
    X.limpar()
    ps, inf = FAZ[nome]()
    guardado = pathlib.Path(os.environ["LACAIO_CACHE"]) / f"arma_{versao}_{nome}.pkl"
    if so_pinta and guardado.exists():
        ps, m, med = pickle.loads(guardado.read_bytes())
        return fecha(ps, inf, m, med, nome, versao, t0)
    print(f"[{versao}/{nome}]", {p.nome: len(p.F) for p in ps}, "=", sum(len(p.F) for p in ps), flush=True)
    copia = inf.get("copia", {})                                       # peças iguais, viradas: a mesma pintura
    unicas = [p for p in ps if p.nome not in copia]
    planta.PESO.update({"sola": .6, **inf.get("peso", {})})
    med = planta.arruma(unicas, "arma", versao)
    da = {p.nome: p for p in unicas}
    for p in ps:
        if p.nome in copia:
            p.UV, p.par = da[copia[p.nome]].UV, copia[p.nome]
    m = relevo.assa(ps, [], "arma", versao)
    guardado.parent.mkdir(parents=True, exist_ok=True)
    guardado.write_bytes(pickle.dumps((ps, m, med)))
    return fecha(ps, inf, m, med, nome, versao, t0)


def fecha(ps, inf, m, med, nome, versao, t0):
    im = pinta(m, inf, versao)
    cam = AQUI / ("pecas_leve" if LEVE[0] else "pecas") / f"arma_{nome}.glb"
    n = grava(ps, im, nome, cam)
    print(f"[{versao}/{nome}] {n} triângulos, {cam.stat().st_size / 1024:.0f} KB, UV cheio {med['cheio']}, {med['ilhas']} ilhas, {time.time() - t0:.0f} s", flush=True)
    return dict(triangulos=n, kb=round(cam.stat().st_size / 1024)), inf


def _z(graus):
    return [0, 0, round(math.sin(math.radians(graus) / 2), 6), round(math.cos(math.radians(graus) / 2), 6)]


MAO_D = dict(osso="mixamorig:RightHand", posicao=[-.048, .080, 0])
RODA = dict(espada=-30, machado=-45, lanca=-70, maca=0)                   # graus à volta da haste, para a chapa se ver também de costas
PEGA = dict(lanca=.55)                                                   # a mão direita sobe na haste: as duas mãos ficam a 0,49 m, como no machado
ESCUDO = dict(osso="mixamorig:LeftForeArm", posicao=[-.0492, .4076, .0089], rotacao=[-.5442, .2148, .8053, .0961])


def regista(nome, versao, med, inf):
    """`armas.json`: tudo o que o motor precisa para pôr a arma no sítio."""
    arq = AQUI / "armas.json"
    j = json.loads(arq.read_text()) if arq.exists() else {}
    j["leia"] = "A arma é filha do osso. posicao (m) e rotacao (quaternião x, y, z, w) são locais ao osso, nos eixos do glTF. No ficheiro: origem na pega da direita (na lança, 0,55 m abaixo dela), haste +Z, gume +Y (escudo: +Y para cima, face +Z). pega_* e ponta: metros ao longo de +Z da arma. conjuntos: modo 2h = usar a variante _2h de cada ação quando existir (attack_1 toca attack_1_2h); spear_1 e spear_2 já são de duas mãos e não têm variante."
    a = j.setdefault("armas", {}).setdefault(nome, {})
    a["encaixe"] = dict(ESCUDO) if nome == "escudo" else dict(MAO_D, posicao=[*MAO_D["posicao"][:2], -PEGA.get(nome, 0)], rotacao=_z(RODA[nome]), roda_graus=RODA[nome])
    if nome != "escudo":
        a["maos"] = 2 if "esquerda" in inf else 1
        a["pega_direita"] = PEGA.get(nome, 0)
        if "esquerda" in inf:
            a["pega_esquerda"] = inf["esquerda"] / 1000
            a["encaixe_da_mao_esquerda"] = dict(osso="mixamorig:LeftHand", posicao=[.048, .080, 0])
        a["ponta"], a["fim"] = round(inf["ponta"] / 1000, 3), inf["fim"] / 1000
    a[versao] = dict(ficheiro=("pecas/" if versao == "cheia" else "pecas_leve/") + f"arma_{nome}.glb", **med)
    j["armas"] = {n: j["armas"][n] for n in FAZ if n in j["armas"]}
    arq.write_text(json.dumps(j, ensure_ascii=False, indent=1) + "\n")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--so", nargs="*", default=list(FAZ))
    a.add_argument("--versao", nargs="*", default=["cheia", "leve"])
    a.add_argument("--registo", action="store_true", help="só refaz os encaixes em armas.json")
    a.add_argument("--pinta", action="store_true", help="aproveita o relevo já feito, se a malha não mudou")
    a = a.parse_args()
    for n in a.so:
        for v in a.versao:
            if a.registo:
                regista(n, v, {k: x for k, x in json.loads((AQUI / "armas.json").read_text())["armas"][n][v].items() if k != "ficheiro"}, FAZ[n]()[1])
                continue
            regista(n, v, *faz(n, v, a.pinta))


if __name__ == "__main__":
    main()
