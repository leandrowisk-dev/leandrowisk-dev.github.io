"""Animações da Catarina (setor Animador): sete ações a 30 fps, iguais nas duas versões. Código comum em
../camponeses/comum/animacao.py.

    python3 personagens/catarina-esteves/animacao.py base TRAB                 # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão
"""
import json
import os
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import modelo as X  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import animacao as A, pouso, saia_perna as SP  # noqa: E402
from comum.animacao import P, Canais, onda, passada, quat, suave, tr, vez  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402


def pega(s):
    """Ponto do eixo do cabo a s mm do pé dele, no referencial do batedor (m). A palma direita está em 195."""
    s = np.atleast_1d(s).astype(float)
    return np.c_[np.zeros((len(s), 2)), (s - PR.ORIGEM_S) / 1000]


def dedos(d, polegar=(0, 0, 0)):
    """Postura solta da mão: três dobras por dedo e o polegar."""
    return [x for n in A.Corpo.NOMES for x in d[n]] + list(polegar)


SOLTA = dedos({"Index": (16, 24, 12), "Middle": (22, 26, 10), "Ring": (26, 28, 12), "Pinky": (28, 26, 12)}, (4, -4, 6))
ABERTA = dedos({"Index": (-10, 8, 4), "Middle": (-4, 9, 4), "Ring": (-3, 11, 5), "Pinky": (-8, 12, 5)})
APERTA = dedos({"Index": (22, 26, 12), "Middle": (25, 28, 13), "Ring": (28, 30, 14), "Pinky": (30, 30, 14)}, (4, -4, 8))
BARRIGA = 1.06                                                                 # altura (m, em T) de onde a mão aperta na death
LADO = -4.0                                                                    # graus por vértebra: o peso dela mora no pé direito
PARADO = dict(quadril=(0, .010, -.022), sp0=(3.33, LADO, 0), sp1=(3.33, LADO, 0), sp2=(3.33, LADO, 0), pesc=(-3, 5, 0), cabeca=(-8, 7, 0),
              peL=(.230, -.015), peR=(-.230, .010), girL=25, girR=25, ombR=(0, 0, 5), pegaL=70, pegaR=195, mao_deL=SOLTA, mao_deR=SOLTA)
VEL = {"walk-loop": .73, "run-loop": 2.07}
ANDA = dict(ar=.945, k=dict(amassa=45., toca=120000.))                        # barra encharcada: o pano tem corpo e para depressa


def rumo(az, el, ro):
    """(do cabo para a pá, face de bater): graus à direita da frente, para cima e de rolo (0 = face para baixo, 90 = para a esquerda dela)."""
    a, e, r = np.radians([az, el, ro])
    z = np.array([-np.cos(e) * np.sin(a), -np.cos(e) * np.cos(a), np.sin(e)])
    u = A.nrm(np.cross(z, [0, 0, 1.]))
    return z, -np.cross(u, z) * np.cos(r) - u * np.sin(r)


def bate(C, *ks):
    """Poses-chave do batedor: (quadro, palma direita em mm, do cabo para a pá, para onde olha a face de bater). None = parado."""
    pq, pp = C.padrao["arma_q"], C.padrao["arma_p"]
    qs, ps, ant = [], [], pq
    for k in ks:
        q, p = pq, pp
        if k[1] is not None:
            z = A.nrm(np.array(k[2], float))
            y = -np.array(k[3], float)
            y = A.nrm(y - z * (y @ z))
            q, p = quat(np.stack([np.cross(y, z), y, z], -1)[None])[0], np.array(k[1], float) / 1000
        ant = -q if q @ ant < 0 else q
        qs.append((k[0], ant)), ps.append((k[0], p))
    C.chaves("arma_q", *qs), C.chaves("arma_p", *ps)


# ==========================================================================
# O que pende: cordel, pontas do manto e pontas do lenço
# ==========================================================================
PENDE = {"sec_cordel": (A.Painel("sec_cordel", (0, -1), 60, w=5.6, z=.22, lado=14), "cordel", .007), "sec_manto": (A.Painel("sec_manto", (0, 1), 45, w=6.8, z=.34, lado=10), "manto_pontas", .004)}


def _abre(c, M, p, peca, folga, passo=2.0):
    """(T,) menor ângulo em que a peça que pende fica `folga` por fora da saia já resolvida, nas duas versões."""
    T, gs = len(M[P + "Hips"]), np.arange(0, p.teto + .1, passo)
    piv, ang = c.m.cab[p.osso], np.zeros(T)
    G = A.em_volta(p.giro(gs, np.zeros(len(gs))), piv)
    for m in (c.m, c.leve):
        v = m.V[m.verts(peca)]
        v = v[v[:, 2] < piv[2] - .05]
        v = v[:: max(1, len(v) // 40)]
        f = m.tris("vestido_saia")
        u = np.unique(f)
        mapa = np.zeros(len(m.V), int)
        mapa[u] = np.arange(len(u))
        X_ = m.pele_lote(M, u)
        for t in range(T):
            arv = BVHTree.FromPolygons(X_[t].tolist(), mapa[f].tolist())
            Q = A.apl(M[P + "Hips"][t][None] @ G, v)
            for i in range(int(round(ang[t] / passo)), len(gs)):
                ang[t] = gs[i]
                if all((np.array(q) - np.array(h[0])) @ np.array(h[1]) > folga for q in Q[i].tolist() for h in [arv.find_nearest(q, .2)] if h[0] is not None):
                    break
    return ang


def _orelhas(M, ciclo, cab):
    """(T, 2) graus: as pontas curtas do lenço são tesas e só tremem com o tranco da cabeça, até 12."""
    H = M[P + "Head"]
    p = vez(H[:, :3, :3], np.broadcast_to(cab, (len(H), 3))) + H[:, :3, 3]
    if ciclo:
        a = np.roll(p[:-1], -1, 0) - 2 * p[:-1] + np.roll(p[:-1], 1, 0)
        a = np.concatenate([a, a[:1]])
    else:
        a = np.zeros_like(p)
        a[1:-1] = p[2:] - 2 * p[1:-1] + p[:-2]
    a = vez(tr(H[:, :3, :3]), A.gauss(a, .8, ciclo)) * 900                      # no referencial da cabeça
    x, v, out, T = np.zeros(2), np.zeros(2), np.zeros((len(H), 2)), len(H)
    for t in (list(range(T - 1)) * 4 if ciclo else [0] * 20 + list(range(T))):
        for _ in range(8):
            v = v + (-24. ** 2 * x - 2 * .22 * 24. * v + np.degrees([a[t, 1], -a[t, 0]]) / .055 * .30) / 240
            x = x + v / 240
        out[t] = x
    if ciclo:
        out[-1] = out[0]
    return 12 * np.tanh(out / 12)


def fecha(c, M, rel=None, ciclo=False, sai=0, entra=4, vento=None, puxa=None, rolha=None):
    """Depois da saia: cordel, manto e lenço. Fora de ciclo, saem do idle-loop e voltam a ele. `puxa`: graus que a mão abre o cordel."""
    T = len(M[P + "Hips"])
    q = np.arange(T)
    w = np.ones(T) if ciclo else suave(0, entra, q) * (1 - suave(T - 1 - sai, T - 1, q) if sai else 1)
    if ciclo and not hasattr(c, "pend"):
        c.pend = {}
        c.pend_idle = True
    vol = {}
    for o, (p, peca, folga) in PENDE.items():
        piso = A.envelope(_abre(c, M, p, peca, folga), 1, 1.0, ciclo)
        ini = None
        if not ciclo:
            a, b = c.pend[o]
            n = len(a) - 1
            ini = (a[0], b[0], (a[1] - a[0]) * 30, (b[1] - b[0]) * 30)
            j = np.where(q < T / 2, q % n, (q - (T - 1)) % n)
        th, fi = A.pendulo(c.m, M, p, piso, ciclo, vento, ini=ini)
        th, fi = np.maximum(A.gauss(th, .6, ciclo), piso), A.gauss(fi, .6, ciclo)
        if puxa is not None and o == "sec_cordel":
            th, fi = th * (1 - puxa[1]) + puxa[0] * puxa[1], fi * (1 - puxa[1])
        if not ciclo:
            th, fi = th * w + a[j] * (1 - w), fi * w + b[j] * (1 - w)
        else:
            c.pend.setdefault(o, (th, fi))
        M[o] = M[P + "Hips"] @ A.em_volta(p.giro(th, fi), c.m.cab[o])
        vol[o[4:]] = (round(float(th.min()), 1), round(float(th.max()), 1), round(float(abs(fi).max()), 1))
    e = _orelhas(M, ciclo, c.m.cab["sec_lenco"])
    if ciclo:
        c.pend.setdefault("sec_lenco", e)
    else:
        i = c.pend["sec_lenco"]
        n = len(i) - 1
        e = e * w[:, None] + i[np.where(q < T / 2, q % n, (q - (T - 1)) % n)] * (1 - w[:, None])
    if rolha is not None:
        e = e * rolha[:, None]
    M["sec_lenco"] = M[P + "Head"] @ A.em_volta(A.eixo_ang((1, 0, 0), e[:, 0]) @ A.eixo_ang((0, 1, 0), e[:, 1]), c.m.cab["sec_lenco"])
    print("   pende (menor, maior, lado):", vol, "lenço", abs(e).max().round(1))
    return M, rel


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """Balança de um pé ao outro como quem está em corrente; no 55 baixa os olhos para o cordel e volta; a pá sobe e desce dois quadros atrás."""
    T = 97
    C = Canais(T, c.f.parado)
    z, ar = np.zeros(T), onda(T, (2, 1, -.22))
    C.soma("quadril", np.c_[onda(T, (1, .014, 0)), onda(T, (1, .003, .25)), -.003 - .004 * onda(T, (2, 1, .25)) + .001 * ar])
    C.soma("quadril_r", np.c_[-.3 * ar, onda(T, (1, -1.2, 0)), onda(T, (1, 1.2, .1))])
    C.soma("sp0", np.c_[-.6 * ar, onda(T, (1, .9, -.03)), onda(T, (1, -.6, .05))])
    C.soma("sp1", np.c_[-1.0 * onda(T, (2, 1, -.25)), onda(T, (1, .8, -.06)), z])
    C.soma("sp2", np.c_[-.8 * onda(T, (2, 1, -.28)), onda(T, (1, .5, -.08)), onda(T, (1, -.6, .02))])
    C.soma("ombL", np.c_[z, -.9 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, .9 * onda(T, (2, 1, -.30)), z])
    olha = C.curva((1, 0), (42, 0), (54, 1), (68, 1), (82, 0), (97, 0))
    C.soma("pesc", np.c_[.7 * onda(T, (2, 1, -.32)) + 7 * olha, onda(T, (1, -.5, -.10)), 5 * olha])
    C.soma("cabeca", np.c_[.5 * onda(T, (2, 1, -.36)) + 13 * olha, onda(T, (1, -.6, -.14)), 9 * olha])
    # a pá sobe e desce 15 mm na ponta, dois quadros depois do peito
    R0 = A.de_quat(C.padrao["arma_q"])
    G = A.eixo_ang(np.cross(R0[:, 2], [0, 0, 1.]), 1.05 * onda(T, (2, 1, -.24))) @ R0
    C["arma_q"] = quat(G)
    return C


def andar(c):
    """Bamboleio curto, pés chatos e pontas para fora: o corpo todo cai para o lado do pé que apoia; a barra pesada bate e volta."""
    T = 29
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    passada(C, "R", 0, v, .64, -.010, -.150, .042, 7, -20, -24, fora=20, abre=.022)
    passada(C, "L", .5, v, .64, -.010, .150, .042, 7, -20, -24, fora=20, abre=.022)
    f = np.arange(T) / (T - 1)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.034 * k(1, .30), .004 + .002 * k(2, .1), -.044 - .010 * k(2, .13)]
    C["quadril_r"] = np.c_[2.5 + .9 * k(2, .16), 4.2 * k(1, .27), 7.0 * k(1, .02)]
    C["sp0"] = np.c_[3.2 + .7 * k(2, .20), -1.0 - .6 * k(1, .28), -3.4 * k(1, .05)]
    C["sp1"] = np.c_[3.2 + .9 * k(2, .24), -1.0 - .4 * k(1, .30), -4.0 * k(1, .08)]
    C["sp2"] = np.c_[3.0 + .9 * k(2, .28), -1.0 - .3 * k(1, .32), -3.4 * k(1, .11)]
    C["pesc"] = np.c_[-1 - 1.0 * k(2, .30), 1.5 - 1.2 * k(1, .34), 2.2 * k(1, .13)]
    C["cabeca"] = np.c_[-9 - 1.2 * k(2, .36), 1.5 - 1.4 * k(1, .38), 2.2 * k(1, .16)]
    C["ombL"] = np.c_[0 * f, 1.2 * k(2, .30), 2.4 * k(1, .13)]
    C["ombR"] = np.c_[0 * f, -1.2 * k(2, .30), 2.4 * k(1, .13)]
    C["segue"] = np.ones((T, 1))
    R0 = A.de_quat(C.padrao["arma_q"])
    C["arma_p"] = C["arma_p"] + [.004, .004, .020] + np.c_[.010 * k(1, .20), 0 * f, -.009 * k(2, .26)]
    C["arma_q"] = quat(A.eixo_ang((0, 0, 1), 3.0 * k(1, .22)) @ A.eixo_ang(np.cross(R0[:, 2], [0, 0, 1.]), -2.0 * k(2, .30)) @ R0)
    ve = np.tile([0, .7, 0.], (T, 1))
    return fecha(c, *c.ciclo(C, vento=ve, saia=ANDA), ciclo=True, vento=ve)


def correr(c):
    """Corre baixa e larga, cotovelos abertos: a esquerda larga o cabo e rema; a direita leva a pá pela altura da coxa, para a frente e para baixo."""
    T = 19
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    passada(C, "R", 0, v, .42, -.010, -.125, .090, 6, -30, -46, fora=14, abre=.024)
    passada(C, "L", .5, v, .42, -.010, .125, .090, 6, -30, -46, fora=14, abre=.024)
    f = np.arange(T) / (T - 1)
    z = 0 * f
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.024 * k(1, .20), .008 * k(2, .1), -.066 - .024 * k(2, .16)]
    C["quadril_r"] = np.c_[7 + 1.6 * k(2, .18), 3.6 * k(1, .18), 9 * k(1, .02)]
    C["sp0"] = np.c_[6 + 1.4 * k(2, .24), -1.8 * k(1, .20), -4.5 * k(1, .05)]
    C["sp1"] = np.c_[6 + 1.7 * k(2, .30), -1.5 * k(1, .23), -5.4 * k(1, .09)]
    C["sp2"] = np.c_[5 + 1.5 * k(2, .36), -.8 * k(1, .26), -4.6 * k(1, .13)]
    C["pesc"] = np.c_[-6 - 1.6 * k(2, .36), 1.0 * k(1, .3), 3.4 * k(1, .14)]
    C["cabeca"] = np.c_[-14 - 1.7 * k(2, .42), 1.0 * k(1, .34), 3.2 * k(1, .18)]
    C["ombL"] = np.c_[z, -3 + 2.0 * k(2, .36), -4 + 5 * k(1, .15)]
    C["ombR"] = np.c_[z, 3 - 2.0 * k(2, .36), 4 + 5 * k(1, .15)]
    C["livreL"], C["mao_pesoL"], C["segue"] = np.ones((T, 1)), np.ones((T, 1)), np.zeros((T, 1))
    b = k(1, .06)                                                                 # o braço esquerdo vai com a perna direita, que toca no quadro 1
    C["maoL"] = np.c_[.335 - .070 * b, -.250 - .190 * b, .985 + .105 * b + .014 * k(2, .1)]
    C["dedL"] = A.nrm(np.c_[-.35 - .25 * b, -.80 - .1 * b, .05 + .45 * b])
    C["palL"] = A.nrm(np.c_[-.90 + .1 * b, .15 + 0 * b, -.35 + 0 * b])
    C["mao_deL"] = np.tile(np.array(SOLTA) * 1.35, (T, 1))
    C["arma_p"] = np.c_[-.335 + .012 * b, -.175 + .085 * b, .800 + .014 * k(2, .1) - .020 * b]
    a, l = np.radians(-30 - 9 * k(1, .12)), np.radians(12 + 4 * k(1, .16))
    d = np.stack([-np.cos(a) * np.sin(l), -np.cos(a) * np.cos(l), np.sin(a)], -1)
    y = A.nrm(np.array([.85, 0, .5]) - d * (d @ [.85, 0, .5])[:, None])
    C["arma_q"] = quat(np.stack([np.cross(y, d), y, d], -1))
    ve = np.tile([0, 3.2, 0.], (T, 1))
    return fecha(c, *c.ciclo(C, vento=ve, estica_livre=True, saia=ANDA), ciclo=True, vento=ve)


def bater(c):
    """O golpe: a pá sobe atrás do ombro direito, o pé esquerdo investe e ela bate de chapa, de lado, na cara de quem está na frente, com o corpo inteiro no giro; passa, freia e recua para a guarda."""
    T = 40
    C = Canais(T, c.f.parado)
    x, y = PARADO["peL"]
    C.chaves("quadril", (1, None), (4, (-.020, .040, -.036)), (7, (-.034, .058, -.048)), (8.6, (-.034, .052, -.050)), (10.2, (-.014, -.070, -.060)), (12.2, (.008, -.185, -.068)), (15, (.026, -.215, -.084)), (18, (.026, -.210, -.080)), (24, (.010, -.105, -.056)), (31, (0, .000, -.030)), (36, None), (40, None))
    C.chaves("quadril_r", (1, None), (4, (0, -1, -10)), (7, (-2, -2, -19)), (8.6, (-2, -2, -20)), (10.2, (2, 0, -5)), (12.2, (4, 0, 17)), (15, (5, 0, 29)), (18, (5, 0, 28)), (24, (3, 0, 10)), (31, (0, 0, -1)), (37, None), (40, None))
    for n, g, w in (("sp0", 1.0, .8), ("sp1", 1.0, 1.0), ("sp2", 1.0, 1.1)):
        C.chaves(n, (1, None), (4, (2 * g, -2, -5 * w)), (7.2, (-2 * g, -1, -9 * w)), (8.8, (-2 * g, -1, -9.5 * w)), (10.4, (2 * g, 0, -2 * w)), (12.3, (4 * g, 0, 6.5 * w)), (15.3, (4 * g, 0, 13.5 * w)), (18.3, (4 * g, 0, 13 * w)), (24.5, (4 * g, -1, 4 * w)), (31.5, (3.3 * g, -4, 0)), (37.5, None), (40, None))
    # os olhos não saem do inimigo: pescoço e cabeça desfazem o giro do corpo
    C.chaves("pesc", (1, None), (4, (-2, 1, 9)), (7, (2, 1, 20)), (8.6, (2, 1, 21)), (10.5, (-4, 0, 4)), (12.4, (-6, 0, -15)), (15, (-6, 0, -27)), (18, (-6, 0, -26)), (24.5, (-5, 1, -9)), (34, None), (40, None))
    C.chaves("cabeca", (1, None), (4, (-7, 2, 11)), (7, (-3, 2, 25)), (8.6, (-3, 2, 26)), (10.5, (-10, 0, 5)), (12.4, (-13, 0, -17)), (15, (-12, 0, -32)), (18, (-12, 0, -31)), (24.5, (-10, 2, -11)), (34, None), (40, None))
    C.chaves("ombL", (1, None), (7, (0, -2, -16)), (8.6, (0, -3, -17)), (12.2, (0, -10, -14)), (15, (0, -4, 4)), (18, (0, -4, 4)), (28, (0, 0, -4)), (36, None), (40, None))
    C.chaves("ombR", (1, None), (7, (0, 7, -8)), (8.6, (0, 8, -8)), (12.2, (0, 10, 16)), (15, (0, 2, 20)), (18, (0, 2, 19)), (28, (0, 0, 6)), (36, None), (40, None))
    # o pé esquerdo entra com o golpe e volta depois dele; o direito gira na ponta e empurra
    C.chaves("peL", (1, None), (7, None), (11.4, (x - .035, y - .345)), (22, (x - .035, y - .345)), (28.5, None), (40, None))
    C.chaves("altL", (1, 0), (7, 0), (9.2, .050), (11.4, 0), (22, 0), (25.2, .040), (28.5, 0), (40, 0))
    C.chaves("incL", (1, 0), (6.6, 0), (8.6, -12), (11, 12), (12.6, 0), (21.5, 0), (24, 10), (27.6, -8), (29.5, 0), (40, 0))
    C.chaves("incR", (1, 0), (8, 0), (11, -14), (15, -26), (18, -24), (25, 0), (40, 0))
    C.chaves("segue", (1, 1), (4, 0), (32, 0), (40, 1))
    # as mãos puxam e a pá fica para trás; no fim os punhos soltam a chicotada
    # depois do acerto a esquerda larga o pé do cabo e abre para o lado; volta a ele no recuo
    C["livreL"] = C.curva((1, 0), (11.7, 0), (14.6, 1), (22.5, 1), (26.5, 0), (40, 0))[:, None]
    C["soltaL"] = C.curva((1, 0), (12.2, 0), (13.4, 40), (17, 0), (23, 0), (25, 30), (27, 0), (40, 0))[:, None]
    C["mao_pesoL"] = C.curva((1, 0), (13.5, 0), (16, 1), (22, 1), (25.5, 0), (40, 0))[:, None]
    C["mao_deL"] = np.tile(np.array(SOLTA) * .6 + np.array(ABERTA) * .4, (T, 1))
    C.chaves("maoL", (1, (.330, -.530, 1.240)), (12.4, (.330, -.530, 1.240)), (13.8, (.380, -.455, 1.180)), (16, (.455, -.300, 1.000)), (18.5, (.460, -.275, .965)), (21, (.390, -.340, .950)), (24, (.170, -.410, .965)), (27, (.020, -.380, .925)), (40, (.020, -.380, .925)))
    C.chaves("dedL", (1, (.45, -.88, .10)), (13, (.45, -.88, .10)), (16, (.35, -.88, -.30)), (21, (.10, -.93, -.35)), (26, (-.60, -.70, -.35)), (40, (-.60, -.70, -.35)))
    C.chaves("palL", (1, (-.4, -.2, -.9)), (13, (-.4, -.2, -.9)), (16, (-.75, -.10, -.65)), (21, (-.75, .10, -.65)), (26, (-.5, .7, -.4)), (40, (-.5, .7, -.4)))
    bate(C, (1, None), (3.6, (-232, -315, 1040), (-.80, -.20, .57), (-.1, -.9, -.4)), (6, (-304, -174, 1188), (-.62, .20, .76), (-.50, -.80, -.3)), (7.4, (-300, -76, 1234), (-.52, .38, .76), (-.65, -.72, -.1)), (8.5, (-300, -84, 1244), (-.52, .38, .76), (-.65, -.72, -.1)),
         (10.2, (-215, -400, 1260), *rumo(98, 28, 82)), (11.2, (-10, -585, 1310), *rumo(74, 28, 86)), (12.2, (185, -660, 1330), *rumo(46, 28, 88)), (13.1, (300, -636, 1290), *rumo(25, 26, 84)),
         (14.2, (380, -575, 1215), *rumo(10, 24, 80)), (15.8, (400, -525, 1140), *rumo(6, 16, 74)), (18, (392, -522, 1128), *rumo(8, 18, 74)), (20.7, (265, -545, 1075), *rumo(20, 28, 76)), (23, (98, -516, 1022), *rumo(34, 36, 80)), (27, (-85, -440, 965), *rumo(64, 24, 80)), (33, None), (40, None))
    return fecha(c, *c.acao(C, humano=9, torce=50, liso=6, entra=3, sai=5, sai_panos=6, entra_panos=3, saia=ANDA), sai=6, entra=3)


def apanhar(c):
    """Os pés não saem do lugar: leva como pedra que leva água, vai para trás e volta; o batedor sobe de chapa e apara; as pontas do manto chegam três quadros depois."""
    T = 19
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (3, (-.004, .044, -.040)), (5.5, (-.008, .066, -.052)), (9.5, (.004, -.014, -.040)), (12, (.002, -.006, -.032)), (17, None), (19, None))
    C.chaves("quadril_r", (1, None), (3, (-4, 0, -4)), (5.5, (-7, 0, -6)), (9.8, (5, 0, 1)), (12.5, (2, 0, 0)), (17, None), (19, None))
    for n, g in (("sp0", .9), ("sp1", 1.0), ("sp2", 1.0)):
        C.chaves(n, (1, None), (3, (-1 * g, -3, -2)), (5.8, (-7 * g, -2, -3)), (10, (8 * g, -3, 0)), (13, (4 * g, -4, 0)), (17.5, None), (19, None))
    C.chaves("pesc", (1, None), (3, (6, 4, 2)), (6.2, (9, 3, 4)), (10.4, (-4, 4, 0)), (17.5, None), (19, None))
    C.chaves("cabeca", (1, None), (3, (6, 5, 3)), (6.4, (9, 3, 5)), (10.6, (-12, 6, 0)), (17.5, None), (19, None))
    C.chaves("ombL", (1, None), (4, (0, -7, -10)), (8, (0, -5, -8)), (17, None), (19, None))
    C.chaves("ombR", (1, None), (4, (0, 7, 8)), (8, (0, 5, 6)), (17, None), (19, None))
    C.chaves("segue", (1, 1), (3, 0), (13, 0), (19, 1))
    bate(C, (1, None), (3.6, (-125, -360, 1080), (-.88, -.12, .46), (0, -1, 0)), (5.5, (-138, -308, 1115), (-.86, -.06, .51), (0, -1, 0)), (9.8, (-95, -470, 990), (-.88, -.34, .28), (-.2, -.9, -.4)), (17, None), (19, None))
    return fecha(c, *c.acao(C, entra=2, sai=4, sai_panos=4, entra_panos=2, saia=ANDA), sai=4, entra=2)


def gritar(c):
    """Avistou o inimigo: leva o susto (ombros sobem, peso atrás), estica o braço esquerdo com a palma aberta para ele ("para aí!") e ergue a pá na direita, pronta para bater; segura e volta à guarda."""
    T = 36
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4.5, (-.008, .052, -.040)), (7.5, (-.010, .056, -.046)), (12.5, (-.012, -.040, -.040)), (14.5, (-.012, -.032, -.036)), (22.5, (-.012, -.030, -.038)), (33, None), (36, None))
    C.chaves("quadril_r", (1, None), (4.5, (-3, 0, 1)), (7.5, (-3, 0, -3)), (12.5, (2, 0, -14)), (22.5, (2, 0, -14)), (33, None), (36, None))
    for n, g in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (4.8, (-3 * g, -1, 1)), (7.5, (-3.5 * g, 0, -2 * g)), (12.8, (3.4 * g, 1, -8 * g)), (15, (2.6 * g, 1, -7.4 * g)), (22.8, (2.8 * g, 1, -7.4 * g)), (33.5, None), (36, None))
    # olhos no inimigo: pescoço e cabeça desfazem o giro do corpo
    C.chaves("pesc", (1, None), (3.6, (4, 0, 0)), (7, (3, 0, 5)), (12.5, (-3, 0, 17)), (23, (-3, 0, 16)), (33.5, None), (36, None))
    C.chaves("cabeca", (1, None), (4, (2, 0, 0)), (7.4, (1, 0, 5)), (12.6, (-8, 0, 21)), (23, (-7, 0, 20)), (33.5, None), (36, None))
    C.chaves("ombL", (1, None), (4.5, (0, -12, -2)), (7.5, (0, -9, -6)), (12.5, (0, -5, -22)), (23, (0, -5, -21)), (33, None), (36, None))
    C.chaves("ombR", (1, None), (4.5, (0, 12, 2)), (7.5, (0, 12, 0)), (12.5, (0, 14, -4)), (23, (0, 14, -4)), (33, None), (36, None))
    C.chaves("segue", (1, 1), (4, 0), (27, 0), (36, 1))
    bate(C, (1, None), (4.5, (-215, -345, 1035), *rumo(82, 34, 84)), (8.5, (-345, -270, 1150), *rumo(108, 56, 92)), (13, (-430, -215, 1270), *rumo(125, 66, 96)), (15, (-426, -210, 1258), *rumo(123, 64, 96)), (22.5, (-426, -208, 1260), *rumo(123, 65, 96)), (28, (-285, -330, 1090), *rumo(92, 44, 88)), (33, None), (36, None))
    g_ = (-.041, -.355, .924)
    C.chaves("maoL", (1, g_), (1.6, g_), (4, (.055, -.335, .975)), (6.2, (.115, -.345, 1.080)), (9, (.140, -.480, 1.225)), (12.3, PARE[0]), (15, PARE[1]), (22.8, PARE[1]), (26.5, (.130, -.480, 1.150)), (30, (-.005, -.385, .985)), (32, g_), (36, g_))
    C.chaves("dedL", (1, (-.40, -.46, -.79)), (1.6, (-.40, -.46, -.79)), (4.2, (-.45, -.80, -.35)), (8, (-.15, -.75, .45)), (12, PARE[2]), (23, PARE[2]), (27, (-.40, -.80, .10)), (31, (-.40, -.46, -.79)), (36, (-.40, -.46, -.79)))
    C.chaves("palL", (1, (-.30, .88, -.35)), (1.6, (-.30, .88, -.35)), (4.2, (-.62, .45, -.65)), (8, (-.45, -.45, -.75)), (12, PARE[3]), (23, PARE[3]), (27, (-.60, .10, -.75)), (31, (-.30, .88, -.35)), (36, (-.30, .88, -.35)))
    C["livreL"] = C.curva((1, 0), (1.3, 0), (4, 1), (26.5, 1), (32, 0), (36, 0))[:, None]
    C["soltaL"] = C.curva((1, 0), (1.2, 0), (3, 30), (7, 0), (26, 0), (29, 30), (32.5, 0), (36, 0))[:, None]
    C["mao_pesoL"] = C.curva((1, 0), (1.5, 0), (4.5, 1), (26, 1), (31, 0), (36, 0))[:, None]
    C["mao_deL"] = np.tile(np.array(ABERTA), (T, 1))
    return fecha(c, *c.acao(C, liso=4, torce=52, dobra={"Left": 80}, entra=2, sai=4, sai_panos=5, entra_panos=2, saia=ANDA), sai=5, entra=2)


# "para aí!": palma no alcance do braço, dedos para cima, palma para o inimigo
PARE = ((.105, -.700, 1.305), (.105, -.692, 1.298), (.04, -.26, .96), (0, -.96, -.26))


CORPO = ["cabeca", "lenco", "vestido_corpo", "manto_E", "manto_D", "faixa", "meia_E", "meia_D"]


def _deita_saia(c, M):
    """death: para onde cada painel da saia é puxado: a perna do seu lado, com o pano encostado nela e o meio caindo entre as duas."""
    T, r = len(M[P + "Hips"]), {}
    q = np.arange(T)
    cai, meio = suave(14, 21, q), suave(19, 29, q)
    for n in SP.NOMES:
        s, b = (1 if n[-2] == "E" else -1), n[-1] == "2"
        x0, y0, z0 = (s * .155, -.036, .27) if b else (s * .128, -.034, .60)
        S = np.tile(np.eye(4), (T, 1, 1))
        S[:, 0, 0], S[:, 1, 1] = 1 - .10 * cai, 1 - (.52 + .20 * meio if n[-3] == "F" else .60) * cai
        S[:, 1, 0] = -.50 * s * meio * (n[-3] == "F")
        S[:, :3, 3] = np.array([x0, y0, z0]) - vez(S[:, :3, :3], np.array([x0, y0, z0]))
        r[n] = M[P + PERNA[n[-2]] + ("Leg" if b else "UpLeg")] @ S
    # deitada: o pano de trás estende-se no chão; o da frente passa por cima da canela e desce para o meio
    w = suave(27, 36, q)[:, None, None]
    H = M[P + "Hips"]
    for n in SP.NOMES:
        s, b, F = (1 if n[-2] == "E" else -1), n[-1] == "2", n[-3] == "F"
        N = np.tile(np.eye(4), (T, 1, 1))
        N[:, 0, 0] = 1.0 if F else 1.12
        # altura = a + k * (fundo em repouso) + r * (afastamento do meio)
        a, k, r_ = ((-.005, -.04, .75) if b else (.05, -.28, .45)) if F else (.010, -.01, 0.)
        N[:, 1, :] = 0
        L = H @ N
        L[:, 1, :] = H[:, 1, :]
        L[:, 1, 3] += (.08 if b else .03) * F                                      # o caminho por cima da perna é mais comprido
        L[:, 2, :] = np.array([r_ * s, k, 0., a])
        r[n] = r[n] * (1 - w) + L * w
    return r


def saia_da_queda(T):
    """death: as contas do pano. Sentada, ele é levado pelas pernas; deitada (28 a 40), a parte de trás estende-se no chão e o meio da frente cai entre as canelas."""
    n = np.arange(T)
    return dict(mole=suave(23, 33, n), freia=55, ar=.93, lado=28, k=dict(toca=120000., chao=160000., lim_d=.16, lim_e=(-1., .3), desl=60., escala_armado=.8, amassa=45., murcho=8.),
                depois=(suave(28, 36, n), dict(lim_e=(-1.8, .3))),
                alvos=_deita_saia, veste=1.0 * suave(8, 13, n) + (26 + 320 * (1 - suave(23.5, 29, n))) * suave(13, 18, n) + 120 * suave(28, 36, n))


def saia_assenta(c, M):
    """death, deitada: as pregas da barra de trás achatam no chão; onde a canela ainda fura a frente da saia, o pano cede o mínimo e passa por cima."""
    n = np.arange(len(M[P + "Hips"]))
    w = suave(30, 36, n)
    for l in "ED":
        o = f"sec_saia_T{l}2"
        Q = c.m.rest[o][:3, :3]
        B = M[o][:, :3, :3] @ Q
        f = np.ones((len(n), 3))
        f[:, np.abs(Q[1]).argmax()] = 1 - .35 * w                                   # o eixo do osso que era o fundo da prega
        V = []
        for m in (c.m, c.leve):
            v = m.verts(*SAIA)
            V.append((m, v[m.W[v][:, m.ossos.index(o)] > .9]))
        M[o][:, :3, :3] = B * f[:, None] @ tr(Q)
        for _ in range(3):
            z = np.min([m.pele_lote(M, v)[..., 2].min(1) for m, v in V], 0)
            M[o][:, 2, 3] += (.003 - z) * w
    print("   saia por cima das canelas (mm, graus):", c.desencosta(M, ["vestido_saia"], ["meia_E", "meia_D"], ["sec_saia_FE1", "sec_saia_FE2", "sec_saia_FD1", "sec_saia_FD2"],
                                                                    folga=.010, custo=.02, liso=8., liga=.3, voltas=10, peso=suave(29, 34, n)))


def senta_na_saia(c, M, q0=24, q1=31, chao=.006):
    """death, ao sentar: os dois panos de trás iam sendo espremidos entre a coxa e o chão e viravam do avesso (26 a 28). Entre `q0` e `q1` (quadros, de 1) eles vão direto da
    pose de um à do outro, no mundo, e o de baixo sobe o que for preciso para a barra não entrar no chão. No fim a frente cede onde a perna a furava."""
    T = len(M[P + "Hips"])
    n, i, j = np.arange(T), q0 - 1, q1 - 1
    ombro = suave(i - 3, i, n) * (1 - suave(j, j + 3, n))                          # onde as emendas são alisadas
    w = suave(i, j, n)
    apo = lambda o, F: A.apl(F[o], c.m.cab[o])[:, 0]  # noqa: E731
    F0 = {o: M[o].copy() for o in SP.NOMES}
    for l in "ED":
        for nivel in "12":
            o = f"sec_saia_T{l}{nivel}"
            pai, Q = c.m.pai[o], c.m.rest[o][:3, :3]
            B = F0[o][:, :3, :3] @ Q
            S = np.linalg.norm(B, axis=1)
            U = np.linalg.svd(B / S[:, None])
            R, S, d = U[0] @ U[2], np.log(S), apo(o, F0) - A.apl((F0 if pai in F0 else M)[pai], c.m.cab[o])[:, 0]
            k = (n > i) & (n < j)
            mis = lambda x: np.where(k.reshape(-1, *[1] * (x.ndim - 1)), x[i] + (x[j] - x[i]) * w[:, None], x)  # noqa: E731
            R = np.where(k[:, None, None], A.slerp(np.broadcast_to(R[i], R.shape), np.broadcast_to(R[j], R.shape), w), R)
            S, d = mis(S), mis(d)
            R = A.slerp(R, A.de_quat(A.gauss(A.quat(R), 1.0)), ombro)
            S, d = (x + (A.gauss(x, 1.0) - x) * ombro[:, None] for x in (S, d))
            G = R * np.exp(S)[:, None] @ tr(Q)
            M[o] = A.afim(G, A.apl(M[pai], c.m.cab[o])[:, 0] + d - vez(G, c.m.cab[o]))
        # a barra de trás não afunda
        o, sobe = f"sec_saia_T{l}2", np.zeros(T)
        piv = apo(o, M)
        eixo = A.nrm(np.cross(A.apl(M[o], c.m.cab[o] - [0, 0, .27])[:, 0] - piv, [0, 0, 1.]))
        vs = []
        for m in (c.m, c.leve):
            v = m.verts(*SAIA)
            v = v[m.W[v][:, m.ossos.index(o)] > .6]
            vs.append(v[::max(1, len(v) // 150)])
        for t in range(i - 2, j + 3):
            V = np.concatenate([m.pele(M, t, v) for m, v in zip((c.m, c.leve), vs)]) - piv[t]
            for g in range(61):
                sobe[t] = g
                if (V @ A.eixo_ang(eixo[t][None], np.array([float(g)]))[0].T)[:, 2].min() + piv[t, 2] >= chao:
                    break
        M[o] = A.em_volta(A.eixo_ang(eixo, A.gauss(A.envelope(sobe, 2, 1.2), 1.2)), piv) @ M[o]
    print("   saia por fora da perna ao sentar (mm, graus):", c.desencosta(M, ["vestido_saia"], ["meia_E", "meia_D"], ["sec_saia_FE1", "sec_saia_FE2", "sec_saia_FD1", "sec_saia_FD2"],
                                                                         folga=.004, custo=.05, liso=8., peso=suave(i - 6, i - 2, n) * (1 - suave(j + 2, j + 7, n))))


def boiar(c):
    """death: o golpe entra na barriga e dobra ela; a direita larga o batedor e aperta o lugar; um passo para trás, outro para segurar, com a esquerda varrendo o ar atrás;
    o pé esquerdo foge como em pedra com limo, a mão esquerda chega ao chão antes dela, senta, o braço cede e ela deita com a direita ainda na barriga."""
    T = 68
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1)
    C.chaves("quadril", (1, None), (4.4, (.004, .026, -.050)), (6.2, (-.010, .072, -.088)), (8, (-.034, .122, -.092)), (10, (-.040, .162, -.078)), (12.5, (.010, .212, -.092)), (15, (.036, .262, -.120)), (17, (.030, .300, -.190)), (20, (.024, .342, -.390)), (22, (.022, .358, -.540)), (24, (.014, .366, -.690)), (25.4, (.008, .370, -.770)), (27, (.004, .371, -.768)), (28.5, (.002, .372, -.720)), (29, (0, .374, -.655)), (68, (0, .378, -.655)))
    C.chaves("quadril_r", (1, None), (4.4, (10, 0, 3)), (6.6, (9, -2, 5)), (9.2, (3, -5, 2)), (12, (2, 3, -4)), (15, (0, 7, -9)), (18, (-10, 12, -12)), (20.5, (-26, 20, -14)), (23, (-38, 24, -14)), (25.5, (-43, 14, -10)), (27.5, (-54, 3, -4)), (30.5, (-79, 0, 0)), (32, (-83, 0, 0)), (34.5, (-81, 0, 0)), (68, (-82, 0, 0)))
    for n, g, a in (("sp0", 1.0, 0.), ("sp1", 1.1, .3), ("sp2", 1.0, .6)):
        C.chaves(n, (1, None), (4.6 + a, (12 * g, -1, 1)), (7 + a, (14 * g, -3, 3)), (9.5 + a, (8 * g, -5, 2)), (12.5 + a, (9 * g, 2, -3)), (15.5 + a, (5 * g, 5, -5)), (19 + a, (8 * g, 6, -5)), (23 + a, (12 * g, 4, -4)), (26 + a, (13 * g, 2, -2)), (30 + a, (2 * g, 0, 0)), (34, (1, 0, 0)), (68, (.5, 0, 0)))
    C.chaves("pesc", (1, None), (5.2, (10, 2, 0)), (7.8, (12, -2, 0)), (10.5, (0, -4, 0)), (14, (4, 3, 0)), (18, (8, 4, 0)), (24, (16, 2, 0)), (28.5, (16, 0, 0)), (31.5, (2, 0, 0)), (35, (2, 0, 8)), (68, (2, 0, 9)))
    C.chaves("cabeca", (1, None), (4.6, (10, 3, 0)), (8, (10, -3, 2)), (11.4, (-9, -6, 3)), (15, (-2, 5, 5)), (18, (4, 6, 8)), (24.6, (14, 2, 6)), (29, (14, 0, 0)), (32, (-7, 0, 2)), (36, (-5, 0, 13)), (39, (-5, 0, 12)), (68, (-5, 0, 13)))
    C.chaves("ombL", (1, None), (6, (0, -4, 2)), (12, (0, -8, -6)), (18, (0, -4, -10)), (23, (0, -12, -8)), (28, (0, -8, -2)), (33, (0, -2, 10)), (68, (0, -2, 10)))
    C.chaves("ombR", (1, None), (6, (0, 4, 8)), (18, (0, 3, 8)), (28, (0, 2, 6)), (68, (0, 2, 4)))
    # dois passos curtos para trás; depois o pé esquerdo foge para a frente
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C.chaves("peR", (1, None), (4.5, None), (8.5, (xr, yr + .185)), (T, (xr, yr + .185)))
    C.chaves("altR", (1, 0), (4.5, 0), (6.4, .040), (8.5, 0), (T, 0))
    C.chaves("incR", (1, 0), (4, 0), (5.4, 9), (8, -11), (10, 0), (T, 0))
    C.chaves("peL", (1, None), (9.5, None), (13.5, (xl, yl + .200)), (T, (xl, yl + .200)))
    C.chaves("altL", (1, 0), (9.5, 0), (11.4, .038), (13.5, 0), (T, 0))
    C.chaves("incL", (1, 0), (9, 0), (10.4, 9), (13, -10), (15, 0), (T, 0))
    yr, yl, z0 = yr + .185, yl + .200, c.m.cab[P + "LeftFoot"][2]
    C["pernaL"], C["pernaR"] = C.curva((1, 0), (15, 0), (17, 1), (T, 1))[:, None], C.curva((1, 0), (17, 0), (20, 1), (T, 1))[:, None]
    C.chaves("torL", (1, (xl, yl, z0)), (15, (xl, yl, z0)), (17, (xl, yl - .030, z0)), (20, (.236, -.040, z0 + .035)), (23, (.240, -.240, z0 + .050)), (25.5, (.242, -.285, z0 - .004)), (33, (.244, -.262, z0 - .008)), (39, (.240, -.275, z0 - .010)), (51, (.224, -.311, z0 - .014)), (57, (.222, -.315, z0 - .014)), (T, (.222, -.315, z0 - .014)))
    C.chaves("torR", (1, (xr, yr, z0)), (17, (xr, yr, z0)), (20, (-.234, yr - .030, z0)), (23, (-.244, yr - .150, z0 + .004)), (27, (-.258, -.040, z0 + .014)), (31, (-.262, -.075, z0 - .004)), (39, (-.262, -.140, z0 - .008)), (51, (-.256, -.286, z0 - .014)), (57, (-.254, -.297, z0 - .014)), (T, (-.254, -.297, z0 - .014)))
    C.chaves("rpeL", (1, (0, 0, 25)), (15, (0, 0, 25)), (18, (-14, 0, 24)), (23, (-36, 0, 22)), (26, (-30, 0, 24)), (39, (-32, 0, 28)), (51, (-44, 0, 48)), (59, (-45, 0, 52)), (T, (-45, 0, 52)))
    C.chaves("rpeR", (1, (0, 0, -25)), (17, (0, 0, -25)), (23, (0, 0, -25)), (27, (-14, 0, -26)), (31, (-6, 0, -28)), (39, (-8, 0, -30)), (51, (-42, 0, -48)), (59, (-45, 0, -54)), (T, (-45, 0, -54)))
    C.chaves("jdL", (1, (.42, -.90, 0)), (15, (.42, -.90, 0)), (23, (.42, -.40, .82)), (37, (.50, -.20, .84)), (45, (.72, -.10, .66)), (53, (.86, 0, .46)), (T, (.87, 0, .45)))
    C.chaves("jdR", (1, (-.42, -.90, 0)), (17, (-.42, -.90, 0)), (24, (-.44, -.70, .60)), (31, (-.40, -.40, .82)), (38, (-.48, -.20, .84)), (46, (-.72, -.10, .66)), (54, (-.87, 0, .46)), (T, (-.88, 0, .45)))
    pouso.cabeca(c, C, toca=34, corpo=CORPO, de=21, colar=26)
    C["segue"] = C.curva((1, 1), (4, 0), (T, 0))[:, None]
    # o batedor escapa para a direita e cai de chapa no 16
    def cai(q_):
        t = (q_ - 4) / 30
        return 950 - 330 * t - 4905 * t * t
    bate(C, (1, None), (3.4, (-215, -412, 940), *rumo(78, 13, 74)), (4.8, (-290, -428, cai(4.8)), *rumo(68, 12, 54)), (7, (-400, -402, cai(7)), *rumo(46, 15, 22)), (10, (-485, -365, cai(10)), (-.52, -.82, .22), (0, .1, -1)), (13, (-566, -315, cai(13)), (-.42, -.90, .10), (0, 0, -1)), (16, (-640, -300, 25), (-.35, -.94, .0), (0, 0, -1)),
         (18.6, (-656, -294, 60), (-.31, -.95, .045), (0, 0, -1)), (21, (-669, -290, 26), (-.29, -.957, 0), (0, 0, -1)), (23, (-670, -290, 25), (-.29, -.957, 0), (0, 0, -1)), (T, (-670, -290, 25), (-.29, -.957, 0), (0, 0, -1)))
    c.arma_no_chao(C, 22, "batedor")
    # esquerda: larga o cabo, varre o ar para trás a cada passo, procura o chão e apoia; quando o tronco vai, escorrega para fora
    C["livreL"], C["livreR"] = C.curva((1, 0), (4.5, 1), (T, 1))[:, None], C.curva((1, 0), (1.5, 0), (5.5, 1), (T, 1))[:, None]
    C["soltaL"], C["soltaR"] = C.curva((1, 0), (1.2, 0), (4, 40), (9, 30), (T, 30))[:, None], C.curva((1, 0), (1.5, 0), (4, 34), (8, 20), (T, 20))[:, None]
    C["mao_pesoL"], C["mao_pesoR"] = C.curva((1, 0), (3, 0), (8, 1), (T, 1))[:, None], C.curva((1, 0), (3, 0), (8, 1), (T, 1))[:, None]
    h = C.curva((1, 1), (26, 1), (39, 0), (T, 0))[:, None]
    C["mao_deL"] = np.array(ABERTA) * h + np.array(SOLTA) * (1 - h)
    h = C.curva((1, 1), (6, 1), (10, 0), (T, 0))[:, None]
    C["mao_deR"] = np.array(ABERTA) * h + np.array(APERTA) * (1 - h)
    C.chaves("maoL", (1, (-.041, -.355, .924)), (3.2, (-.020, -.385, .905)), (5.6, (.130, -.390, .850)), (7.6, (.340, -.240, .850)), (9.8, (.480, .040, .925)), (11.8, (.565, .110, 1.010)), (14.2, (.590, .220, .950)), (17, (.500, .400, .800)), (20, (.475, .560, .410)), (22, (.490, .600, .235)), (23.6, (.502, .645, .085)), (24.8, (.510, .678, .036)), (27, (.515, .695, .036)), (31, (.550, .695, .070)), (35, (.585, .695, .046)), (38, (.592, .690, .040)), (T, (.592, .690, .040)))
    C.chaves("dedL", (1, (-.40, -.46, -.79)), (2.6, (-.33, -.62, -.71)), (5.4, (-.38, -.72, -.58)), (7.6, (.12, -.62, -.78)), (9.8, (.72, -.02, -.65)), (12.2, (.90, .10, .06)), (14.4, (.85, .30, -.30)), (18, (.60, .60, -.50)), (22, (.75, .64, .10)), (27, (.78, .62, 0)), (33, (.96, .20, 0)), (38, (.98, .05, 0)), (T, (.98, .05, 0)))
    C.chaves("palL", (1, (-.30, .88, -.35)), (2.6, (-.32, .84, -.40)), (5.8, (-.45, .62, -.60)), (9, (-.30, .34, -.88)), (11.5, (-.05, .20, -.98)), (18, (0, .20, -.97)), (22, (0, 0, -1)), (26.5, (0, 0, -1)), (31, (0, -1, -.15)), (35, (0, -.75, .65)), (39, (0, -.05, 1)), (T, (0, -.05, 1)))
    # direita: vai à barriga e fica nela, levada pela roupa
    M, _, _ = c.corpo(C)
    v = c.m.verts("vestido_corpo", "manto_E", "manto_D", "faixa")
    V = c.m.V[v]
    v = v[(np.abs(V[:, 0] + .035) < .075) & (np.abs(V[:, 2] - BARRIGA) < .055) & (V[:, 1] < 0)]
    w = c.m.pele_lote(M, v)
    y = c.m.V[v][:, 1]
    v_ = np.argsort(y)[:max(8, len(v) // 3)]
    f0 = w[v_].mean(0) if w.shape[0] == len(v) else w[:, v_].mean(1)
    S = M[P + "Spine"]
    fora = vez(S[:, :3, :3], np.tile([-.12, -.98, .10], (T, 1)))
    dd = vez(S[:, :3, :3], np.tile([.93, -.12, -.10], (T, 1)))
    dd = A.nrm(dd - fora * (dd * fora).sum(1, keepdims=True))
    for n, val, k in (("mao", f0 + fora * (.040 + .026 * C.curva((1, 0), (19, 0), (22, 1), (27, 1), (31, 0), (T, 0))[:, None]) - dd * .035, suave(2.5, 9, q)[:, None]), ("ded", dd, suave(2, 8, q)[:, None]), ("pal", -fora, suave(1.5, 8, q)[:, None])):
        C[n + "R"] = C[n + "R"] * (1 - k) + val * k
    C["maoR"] = C["maoR"] + np.c_[-.05 * np.sin(np.pi * suave(2, 9, q)), -.03 * np.sin(np.pi * suave(2, 9, q)), np.zeros(T)]
    n = np.arange(T)
    M, rel = c.acao(C, entra=5, sai=-1, entra_panos=2, chao=.040, chao_pano=14, quieto=46, lat=(-60, 95), dobra=62, largo="LR", solto=np.array([110., 14, 80]), liso=6, saia=saia_da_queda(T))
    if "SEM_PANO" not in os.environ:
        senta_na_saia(c, M)
        saia_assenta(c, M)
    with A.com_a_malha_final(c):
        pouso.braco(c, M, "Right", de=27, toca=36, mao=("manto_E", "manto_D", "vestido_corpo"), corpo=("vestido_corpo", "manto_E", "manto_D"), pesa=.7, giros=(54.53, -57.29, 1.99, 28.99, 12.84, 8.34, 1.82))
    pouso.braco(c, M, "Left", de=31, toca=39)
    fecha(c, M, rel, entra=2, rolha=1 - suave(29, 37, n))
    # a laçada pende 5 cm à frente da faixa: com ela deitada, o cordel desce até encostar e não fica em pé no ar
    M["sec_cordel"] = M["sec_cordel"].copy()
    M["sec_cordel"][:, :3, 3] += vez(M[P + "Hips"][:, :3, :3], np.array([0, .046, 0]) * suave(23, 34, n)[:, None])
    print("   cordel escorre (graus acima da horizontal, mm dentro):", c.escorre(M, "sec_cordel", "cordel", ["vestido_saia", "faixa", "vestido_corpo", "manto_E", "manto_D", "meia_E", "meia_D"], de=6, quieto=55))
    manto_embaixo(c, M, de=17)
    return M, rel


def manto_embaixo(c, M, de=24, folga=-.003):
    """death: ela deita em cima das pontas do manto; elas viram para junto das costas, só o bastante para não entrar no chão."""
    o, H, T = "sec_manto", M[P + "Hips"], len(M[P + "Hips"])
    p, k = PENDE[o][0], c.m.cab["sec_manto"]
    v = [(m, i[m.W[i, m.ossos.index(o)] > .9]) for m in (c.m, c.leve) for i in [m.verts("manto_pontas")]]
    gs, z, N = np.arange(-60, 46, 3.), [], dict(M)
    for g in gs:
        N[o] = H @ A.em_volta(p.giro(np.full(T, g), np.zeros(T)), k)
        z.append(np.min([m.pele_lote(N, i)[..., 2].min(1) for m, i in v], 0))
    q = A.apl(H, k)[:, 0]
    z = np.array(z) - np.minimum(q[:, 2] - .012, 0)                            # o nó entra nas costas dela, não no chão
    th = np.degrees(np.arctan2(*(vez(tr(H[:, :3, :3]) @ M[o][:, :3, :3], np.array([0, 0, -1.]))[:, [1, 2]] * [1, -1]).T))
    lim = np.array([gs[np.nonzero(z[:, t] > folga)[0][-1]] if (z[:, t] > folga).any() else gs[z[:, t].argmax()] for t in range(T)])
    a = np.where(np.arange(T) < de, th, np.minimum(th, lim))
    a = np.minimum(A.gauss(a, 1.2), np.where(np.arange(T) < de, 99, lim))
    R = A.slerp(M[o][:, :3, :3], (H @ A.em_volta(p.giro(a, np.zeros(T)), k))[:, :3, :3], suave(1, 5, np.arange(T)))
    q[:, 2] = np.maximum(q[:, 2], .012)
    M[o] = A.afim(R, q - vez(R, np.broadcast_to(k, (T, 3))))
    print("   manto por baixo:", a[-1].round(1), "graus")


SAIA = ["vestido_saia", "saia_de_baixo"]
PERNA = {"E": "Left", "D": "Right"}
def _guarda(palma, *g):
    z, f = rumo(*g)
    return dict(arma_p=np.array(palma) / 1000, arma_q=quat(np.stack([np.cross(-f, z), -f, z], -1)[None])[0])


# a pá mais alta que a do Modelador (centro da pá na altura da cintura, junto à anca direita): só assim o ombro e o antebraço direitos ficam no alcance humano
PARADO.update(_guarda((-160, -385, 950), 76, 12, 80))
def manga_por_baixo(ob, fx, folga=.010, longe=.06):
    """A manga e a túnica cobertas pelo manto recuam até `folga` abaixo da face de dentro dele: na dobra do ombro as duas malhas não dobram nas mesmas arestas."""
    from mathutils.bvhtree import BVHTree
    me, n = ob.data, 0
    F = lambda p: [tuple(me.polygons[i].vertices) for i in range(*map(int, fx[p]))]  # noqa: E731
    arv = BVHTree.FromPolygons([v.co for v in me.vertices], F("manto_E") + F("manto_D"))
    nov, h_ = {}, []
    for p in ("manga_E", "manga_D", "vestido_corpo"):
        nor = {}
        for f in F(p):
            a = me.vertices[f[0]].co
            k = (me.vertices[f[1]].co - a).cross(me.vertices[f[2]].co - a)
            for i in f:
                nor[i] = nor.get(i, k * 0) + k
        for i, d in nor.items():
            v = me.vertices[i].co
            if v.z < 1.15 or d.length < 1e-12:
                continue
            d = d.normalized()
            h = arv.ray_cast(v - d * .03, d)[3]                                  # começa 3 cm para dentro: acha também o manto que já ficou por baixo da manga
            if h is None or h - .03 > longe:
                continue
            h -= .03
            h_.append(h)
            if h < folga:
                nov[i] = v - d * (folga - h)
    for i, c in nov.items():
        me.vertices[i].co = c
    print("   folga manga-manto no descanso (mm), 0/10/50/90%:", np.percentile(np.array(h_) * 1000, [0, 10, 50, 90]).round(1), "recuaram", len(nov))
    return len(nov)


def manto_por_cima(ob, versao):
    """`acerto_manto.json`: quanto (mm, no descanso) cada vértice do manto e do verso dele sai para fora, para a manga e a túnica ficarem por baixo em todas as ações.
    Medido nas poses, vértice por vértice. Se a malha mudar, para e pede tabela nova."""
    t = json.loads((pathlib.Path(__file__).resolve().parent / "acerto_manto.json").read_text())[versao]
    if t["vertices"] != len(ob.data.vertices):
        raise SystemExit(f"acerto_manto.json ({versao}) é de uma malha de {t['vertices']} vértices; esta tem {len(ob.data.vertices)}")
    for i, d in t["desloca"].items():
        v = ob.data.vertices[int(i)]
        v.co = [a + b / 1000 for a, b in zip(v.co, d)]


def _verso(ob, fx, pecas, perto=.010, alto=1.05):
    """O verso escuro (`forro`) é cópia de faces dessas peças: guarda em que ponto delas cada vértice está agora e devolve a função que o põe de volta, com os pesos novos."""
    from mathutils.bvhtree import BVHTree
    me = ob.data
    fs = [tuple(me.polygons[i].vertices) for p in pecas for i in range(*map(int, fx[p]))]
    tris = [(f[0], f[i], f[i + 1]) for f in fs for i in range(1, len(f) - 1)]
    arv, onde = BVHTree.FromPolygons([v.co for v in me.vertices], tris), {}
    for i in sorted({v for k in range(*map(int, fx["forro"])) for v in me.polygons[k].vertices}):
        co = me.vertices[i].co
        q, _, t, d = arv.find_nearest(co)
        if co.z < alto or d > perto:
            continue
        a = np.array([me.vertices[j].co for j in tris[t]]).T
        x = np.linalg.lstsq(np.r_[a, [[1, 1, 1]]], np.r_[np.array(q), 1], rcond=None)[0].clip(0, 1)
        onde[i] = (tris[t], x / x.sum(), np.array(co - q))

    def volta():
        for i, (t, x, d) in onde.items():
            me.vertices[i].co = sum(k * np.array(me.vertices[j].co) for j, k in zip(t, x)) + d
            w = {}
            for j, k in zip(t, x):
                for g in me.vertices[j].groups:
                    w[g.group] = w.get(g.group, 0) + k * g.weight
            w = dict(sorted(w.items(), key=lambda z: -z[1])[:4])
            for g in [g.group for g in me.vertices[i].groups]:
                ob.vertex_groups[g].remove([i])
            for g, k in w.items():
                ob.vertex_groups[g].add([i], k / sum(w.values()), "REPLACE")
        return len(onde)
    return volta


def _faixa(a, b, c, d, x):
    """Sobe de a até b, fica em 1, desce de c até d."""
    return suave(a, b, x) * (1 - suave(c, d, x))


def ombro_afinado(ob, fx, eixo=(-.028, 1.180)):
    """attack 10-15: com o braço cruzado à frente, a frente da cava direita subia por cima do manto e a borda saía em dentes. A manga e a túnica se afinam ali, onde o manto
    sempre cobre (até 45 mm, liso em volta do braço, as duas camadas juntas), e a barra do manto dobra com menos quina. O que aparece passa a ser a barra dele."""
    me = ob.data
    V = np.array([v.co for v in me.vertices])
    nomes = [g.name for g in ob.vertex_groups]
    ids = lambda *ps: np.array(sorted({v for p in ps for i in range(*map(int, fx[p])) for v in me.polygons[i].vertices}))  # noqa: E731
    N, bd = V.copy(), nomes.index(P + "RightArm")
    # a manga: raio em volta do osso do braço
    g = ids("vestido_corpo", "manga_D", "manga_boca_D")
    g = g[V[g, 0] < 0]
    wa = suave(.35, .70, np.array([sum(k.weight for k in me.vertices[i].groups if k.group == bd) for i in g]))
    x, r = -V[g, 0], V[g, 1:] - eixo
    R, t = np.linalg.norm(r, axis=1), np.arctan2(-r[:, 0], r[:, 1])                # t: 0 em cima, 90 graus na frente
    gr = np.degrees(t)
    baixo = 1 - suave(150, 180, gr)
    R2 = R - np.minimum(.8 * R, .045) * _faixa(.165, .205, .235, .300, x) * suave(-10, 35, gr) * baixo * wa
    fora = ~np.isin(g, ids("manga_boca_D"))
    k = (x > .17) & (x < .40) & (wa > .05) & fora
    dt = np.angle(np.exp(1j * (t[:, None] - t[None, k]))) * .075
    q = np.exp(-(dt ** 2 + (x[:, None] - x[None, k]) ** 2) / (2 * .030 ** 2))
    w = _faixa(.19, .23, .30, .34, x) * suave(-20, 30, gr) * baixo * wa
    R3 = R2 * (1 - w) + (q * R2[None, k]).sum(1) / (q.sum(1) + 1e-12) * w
    dt = np.angle(np.exp(1j * (t[:, None] - t[None, fora]))) * .075                 # o avesso da boca vai com o lado de fora, um pouco mais fundo
    j = (dt ** 2 + (x[:, None] - x[None, fora]) ** 2).argmin(1)
    R3 = np.where(fora, R3, R + (R3 - R)[fora][j] - .003 * w)
    N[g, 1:] = eixo + r * (R3 / R)[:, None]
    # a barra do manto: pesos e forma alisados pela malha, na frente do ombro
    fs = [tuple(me.polygons[i].vertices) for p in ("manto_E", "manto_D") for i in range(*map(int, fx[p]))]
    gm = np.unique(np.concatenate([np.array(f) for f in fs]))
    _, inv = np.unique(np.round(V[gm], 5), axis=0, return_inverse=True)
    inv = inv.ravel()
    onde, n = dict(zip(gm.tolist(), inv.tolist())), inv.max() + 1
    L = np.zeros((n, n))
    for f in fs:
        for a, b in zip(f, f[1:] + f[:1]):
            if onde[a] != onde[b]:
                L[onde[a], onde[b]] = L[onde[b], onde[a]] = 1
    L /= np.maximum(L.sum(1, keepdims=True), 1)
    c = np.zeros((n, 3))
    c[inv] = V[gm]
    W = np.zeros((n, len(nomes)))
    for i, j in zip(gm, inv):
        W[j] = 0
        for h in me.vertices[i].groups:
            W[j, h.group] = h.weight
    p = (_faixa(.12, .16, .24, .27, -c[:, 0]) * _faixa(1.09, 1.13, 1.20, 1.24, c[:, 2]) * suave(.04, .08, -c[:, 1]))[:, None]
    for _ in range(4):
        W += .5 * p * (L @ W - W)
    pf = (suave(.10, .14, -c[:, 0]) * suave(1.05, 1.10, c[:, 2]) * suave(0, .04, -c[:, 1]))[:, None]
    for _ in range(6):
        for l in (.5, -.52):
            c = c + l * pf * (L @ c - c)
    N[gm] = c[inv]
    for i, j in zip(gm.tolist(), inv.tolist()):
        if p[j, 0] > 0:
            for h in [h.group for h in me.vertices[i].groups]:
                ob.vertex_groups[h].remove([i])
            m4 = np.argsort(-W[j])[:4]
            for h in m4[W[j, m4] > 1e-4]:
                ob.vertex_groups[int(h)].add([i], float(W[j, h] / W[j, m4].sum()), "REPLACE")
    d = np.linalg.norm(N - V, axis=1)
    for i in np.nonzero(d > 1e-6)[0]:
        me.vertices[int(i)].co = N[i]
    print(f"   ombro direito afinado: {int((d > 1e-4).sum())} vértices, até {d.max() * 1000:.0f} mm")


def saia_de_baixo_recolhe(ob, fx, quanto=.014):
    """death 25-30: o linho furava a lã acima da barra. O que fica coberto pela saia leva os pesos dela e recua."""
    from mathutils.bvhtree import BVHTree
    me = ob.data
    verso = _verso(ob, fx, ["saia_de_baixo"], perto=.002, alto=0)
    A.pesos_de(ob, fx, ["saia_de_baixo"], ["vestido_saia"], .03, .05)
    arv = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(me.polygons[i].vertices) for i in range(*map(int, fx["vestido_saia"]))])
    nov = {}
    for i in {v for k in range(*map(int, fx["saia_de_baixo"])) for v in me.polygons[k].vertices}:
        co = me.vertices[i].co
        nor = arv.find_nearest(co)[1]
        d = nor.copy()
        d.z = 0
        # no meio a barra dobra em V na `death`, e o linho tem menos colunas que a lã: ali recua mais
        nov[i] = co - d.normalized() * (quanto + .016 * float(suave(.070, .035, abs(co.x)))) * float(suave(.100, .160, co.z))
    for i, c in nov.items():
        me.vertices[i].co = c
    verso()


def remendo_por_cima(ob, fx):
    """Cheia: a lã furava o remendo em riscos (um quarto dele, já no `idle-loop`). Ele fica por cima dela em toda a área, e os pontos por cima dele."""
    from mathutils.bvhtree import BVHTree
    me = ob.data
    arv = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(me.polygons[i].vertices) for i in range(*map(int, fx["vestido_saia"]))])
    for p, folga in (("remendo", .0045), ("remendo_ponto", .0062)):
        if p not in fx:
            continue
        for _ in range(8):
            nov = {}
            for f in [tuple(me.polygons[i].vertices) for i in range(*map(int, fx[p]))]:
                P = [me.vertices[v].co for v in f]
                for vs, co in [((v,), me.vertices[v].co) for v in f] + [((f[k - 1], f[k]), (P[k - 1] + P[k]) / 2) for k in range(len(f))] + [(f, sum(P, P[0] * 0) / len(P))]:
                    q, nor, _, d = arv.find_nearest(co)
                    s = (co - q).dot(nor)
                    if s < folga - .0002:
                        for v in vs:
                            if v not in nov or nov[v].length < folga - s:
                                nov[v] = nor * (folga - s)
            for v, x in nov.items():
                me.vertices[v].co += x * .7


def boca_por_dentro(ob, fx, folga=.008):
    """O avesso da boca da manga (escuro) sobe por dentro dela: onde a manga recuou, ele aparecia em riscos. Volta para `folga` abaixo."""
    from mathutils.bvhtree import BVHTree
    me, n = ob.data, 0
    for l in "ED":
        for _ in range(5):                                                         # vértices e meios de aresta, dos dois lados
            arv = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(me.polygons[i].vertices) for i in range(*map(int, fx["manga_" + l]))])
            boca = [tuple(me.polygons[i].vertices) for i in range(*map(int, fx["manga_boca_" + l]))]
            punho = max(abs(me.vertices[v].co.x) for f in boca for v in f) - .012   # a beirada da boca fica onde está
            nov = {}
            for f in boca:
                for a, b in zip(f, f[1:] + f[:1]):
                    for k in (0, .5):
                        co = me.vertices[a].co.lerp(me.vertices[b].co, k)
                        q, nor, _, d = arv.find_nearest(co, .03)
                        if q is None or abs(co.x) > punho:
                            continue
                        s = (co - q).dot(nor)
                        if abs(s) > .8 * d and s > -folga:
                            for v in {a, b} if k else {a}:
                                if abs(me.vertices[v].co.x) < punho and (v not in nov or nov[v].length < s + folga):
                                    nov[v] = nor * (s + folga)
            for v, x in nov.items():
                me.vertices[v].co -= x
            n = max(n, len(nov))
    print("   avesso da boca recuou:", n, "vértices")


def manto_com_a_manga(ob, versao, fx):
    """O manto passa por cima do ombro: leva os pesos da túnica e da manga que estão debaixo dele, e a manga não o fura quando o braço sobe ou cruza.
    Na frente do ombro a passagem do peito para o braço é mais larga, para o manto não se amarrotar na dobra."""
    manto = ["manto_E", "manto_D"]
    verso = _verso(ob, fx, manto + ["manga_E", "manga_D", "vestido_corpo"])
    n = A.pesos_de(ob, fx, manto, ["vestido_corpo", "manga_E", "manga_D"], .06, .10)
    A.alisa_pesos(ob, fx, manto, .025, onde=lambda c: suave(1.12, 1.20, c[2]))
    A.alisa_pesos(ob, fx, manto, .055, onde=lambda c: suave(1.10, 1.15, c[2]) * suave(.02, -.05, c[1]) * suave(.10, .14, abs(c[0])))
    A.pesos_de(ob, fx, ["manga_E", "manga_D", "vestido_corpo"], manto, .03, .05, onde=lambda c: suave(1.15, 1.22, c[2]))
    manga_por_baixo(ob, fx)
    manto_por_cima(ob, versao)
    ombro_afinado(ob, fx)
    boca_por_dentro(ob, fx)
    verso()
    saia_de_baixo_recolhe(ob, fx)
    remendo_por_cima(ob, fx)
    print(f"[catarina-esteves] {versao}: {n} vértices do manto andam com a túnica e a manga")


FICHA = A.Ficha(
    slug="catarina-esteves", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=PE.RAIO_CABO, minimo=PZ.MINIMO, pega=pega, prona=.5, parado=PARADO, vel=VEL,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": bater, "hit": apanhar, "alert": gritar, "death": boiar},
    saia=dict(cima=[n for n in SP.NOMES if n[-1] == "1"], baixo=[n for n in SP.NOMES if n[-1] == "2"], pano=SAIA, toca=SAIA, pernas=["meia_E", "meia_D", "sapato_E", "sapato_D"], coxa=.095, joelho=.066, quadril=.115, folga=.012),
    obst={"Head": ("cabeca", "lenco"), "Spine2": ("vestido_corpo", "manto_E", "manto_D"), "Spine1": ("vestido_corpo", "manto_E", "manto_D"), "Hips": ("vestido_corpo", "vestido_saia", "faixa")}, obst_alto={"Spine2": ("vestido_corpo", "manto_E", "manto_D"), "Spine1": ("vestido_corpo", "manto_E", "manto_D")},
    r_alto=.056, r_ante=.044, r_mao=.040,
    ref_bracos={"Right": (40, -16, -66), "Left": (-50, 18, -2)}, polegares={"Right": "abraca", "Left": "abraca"},
    op={"Right": dict(torce=60, dobra=38, lat=(4, 62), humano=4), "Left": dict(torce=60, dobra=46, lat=(-10, 58), humano=4)},
    grupos=lambda: [
        A.Grupo([A.Painel(n, SP.EIXOS[n], PZ.TETO[n], w=9.0, lado=5, coxa=PERNA[n[-2]], copia=.5) for n in SP.NOMES if n[-1] == "1"], SAIA, ["meia_E", "meia_D"], .003),
        A.Grupo([A.Painel(n, SP.EIXOS[n], PZ.TETO[n], w=8.0, lado=6, volta=True) for n in SP.NOMES if n[-1] == "2"], SAIA, ["meia_E", "meia_D"], .008, alav=.06)],
    brisa=lambda T: np.c_[onda(T, (1, .4, .1), (3, .25, .4)), onda(T, (1, .35, 0), (2, .25, .2)), np.zeros(T)],
    acerto_depois=manto_com_a_manga, guarda_antes=True,
    acerto_idle=lambda c, M: fecha(c, M, ciclo=True, vento=c.f.brisa(len(M[P + "Hips"]))),
    sem_mao=lambda n, T: _livre(n, T),
    quadro={"attack": (2.4, (0, -.35, .90)), "death": (2.3, (0, .15, .55)), "idle-loop": (2.0, (0, -.15, .76)), "walk-loop": (2.0, (0, -.15, .76)), "run-loop": (2.0, (0, -.15, .76)), "hit": (2.0, (0, -.15, .76)), "alert": (2.0, (0, -.15, .76))},
    poses_rig=[("idle-loop", 1), ("walk-loop", 5), ("run-loop", 4), ("attack", 8), ("attack", 12), ("attack", 16), ("alert", 14), ("death", 68)],
    medir=dict(apoios=dict(pe_D=(["sapato_D"], ["RightFoot", "RightToeBase"], 1, 4), pe_E=(["sapato_E"], ["LeftFoot", "LeftToeBase"], 1, 9), pe_D_passo=(["sapato_D"], ["RightFoot", "RightToeBase"], 9, 17)),
               arma=["batedor"], pano=["vestido_saia", "saia_avesso", "saia_de_baixo", "remendo", "remendo_ponto", "manto_pontas", "manto_no", "cordel", "lenco_pontas", "lenco_no", "forro"], mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               corpo_todo=["cabeca", "lenco", "lenco_pontas", "lenco_no", "mao_E", "mao_D", "manga_E", "manga_D", "manga_boca_E", "manga_boca_D", "vestido_corpo", "vestido_gola", "vestido_saia", "saia_de_baixo", "faixa", "manto_E", "manto_D", "manto_no", "manto_pontas", "cordel", "meia_E", "meia_D", "sapato_E", "sapato_D"],
               pares={"braco_manto": (["mao_E", "mao_D", "manga_boca_E", "manga_boca_D"], ["manto_E", "manto_D"]), "braco_saia": (["mao_E", "mao_D"], ["vestido_saia"]), "cordel_saia": (["cordel"], ["vestido_saia"]), "manto_saia": (["manto_pontas"], ["vestido_saia"])},
               cobre={"perna_saia": (["meia_E", "meia_D"], ["vestido_saia"])}))


def _livre(n, T):
    q, z = np.arange(1, T + 1), np.zeros(T)
    if n == "alert":
        return {"Left": ((q > 2) & (q < 32)) * 1.0, "Right": z}
    if n == "attack":
        return {"Left": ((q > 13) & (q < 27)) * 1.0, "Right": z}
    if n == "death":
        return {"Left": (q > 1) * 1.0, "Right": (q > 2) * 1.0}
    if n == "run-loop":
        return {"Left": z + 1, "Right": z}
    return {"Left": z, "Right": z}


if __name__ == "__main__":
    A.principal(FICHA, sys.argv[1:])
