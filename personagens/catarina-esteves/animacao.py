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
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import modelo as X  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import animacao as A, pendurado as PD, saia_perna as SP  # noqa: E402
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
CONCHA = dedos({"Index": (10, 20, 10), "Middle": (14, 22, 10), "Ring": (17, 24, 10), "Pinky": (20, 24, 10)}, (6, 10, 8))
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
PENDE = {"sec_cordel": (A.Painel("sec_cordel", (0, -1), 40, w=5.6, z=.22, lado=14), "cordel", .007), "sec_manto": (A.Painel("sec_manto", (0, 1), 45, w=6.8, z=.34, lado=10), "manto_pontas", .004)}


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
    C.chaves("quadril_r", (1, None), (4, (0, -1, -10)), (7, (-2, -2, -19)), (8.6, (-2, -2, -20)), (10.2, (2, 0, -5)), (12.2, (4, 0, 16)), (15, (5, 0, 26)), (18, (5, 0, 25)), (24, (3, 0, 9)), (31, (0, 0, -1)), (37, None), (40, None))
    for n, g, w in (("sp0", 1.0, .8), ("sp1", 1.0, 1.0), ("sp2", 1.0, 1.1)):
        C.chaves(n, (1, None), (4, (2 * g, -2, -5 * w)), (7.2, (-2 * g, -1, -9 * w)), (8.8, (-2 * g, -1, -9.5 * w)), (10.4, (2 * g, 0, -2 * w)), (12.3, (4 * g, 0, 6 * w)), (15.3, (4 * g, 0, 12 * w)), (18.3, (4 * g, 0, 11.5 * w)), (24.5, (4 * g, -1, 4 * w)), (31.5, (3.3 * g, -4, 0)), (37.5, None), (40, None))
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
    bate(C, (1, None), (3.6, (-232, -315, 1040), (-.80, -.20, .57), (-.1, -.9, -.4)), (6, (-304, -160, 1186), (-.62, .20, .76), (-.50, -.80, -.3)), (7.4, (-300, -58, 1232), (-.52, .38, .76), (-.65, -.72, -.1)), (8.5, (-300, -66, 1242), (-.52, .38, .76), (-.65, -.72, -.1)),
         (10.2, (-205, -425, 1284), *rumo(92, 34, 82)), (11.2, (12, -606, 1310), *rumo(65, 33, 88)), (12.2, (205, -668, 1312), *rumo(34, 36, 90)), (13.1, (312, -636, 1282), *rumo(8, 27, 84)),
         (14.2, (392, -570, 1222), *rumo(-16, 18, 74)), (15.8, (416, -510, 1144), *rumo(-26, 14, 66)), (18, (406, -508, 1130), *rumo(-24, 16, 66)), (20.7, (265, -545, 1075), *rumo(2, 32, 74)), (23, (98, -508, 1020), *rumo(34, 36, 80)), (27, (-85, -440, 965), *rumo(64, 24, 80)), (33, None), (40, None))
    return fecha(c, *c.acao(C, humano=9, torce=50, entra=3, sai=5, sai_panos=6, entra_panos=3, saia=ANDA), sai=6, entra=3)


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
    """Avistou o inimigo: leva o susto (ombros sobem, peso atrás), faz concha na boca e grita para a frente, com a pá erguida na direita; segura e volta à guarda."""
    T = 36
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4.5, (-.008, .052, -.040)), (7.5, (-.010, .058, -.046)), (12.5, (-.012, -.050, -.034)), (14.5, (-.012, -.042, -.030)), (22.5, (-.012, -.038, -.032)), (33, None), (36, None))
    C.chaves("quadril_r", (1, None), (4.5, (-3, 0, 2)), (7.5, (-3, 0, 1)), (12.5, (3, 0, -5)), (22.5, (3, 0, -5)), (33, None), (36, None))
    for n, g in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (4.8, (-3 * g, -1, 2)), (7.5, (-3.5 * g, 0, 1)), (12.8, (6 * g, 1, -2)), (15, (4.6 * g, 1, -2)), (18, (5.4 * g, 1, -2)), (22.8, (4.6 * g, 1, -2)), (33.5, None), (36, None))
    C.chaves("pesc", (1, None), (3.6, (4, 0, 4)), (7, (3, 0, 4)), (12.5, (-5, 0, 6)), (23, (-5, 0, 6)), (33.5, None), (36, None))
    C.chaves("cabeca", (1, None), (4, (2, 0, 5)), (7.4, (1, 0, 5)), (12.6, (-15, 0, 7)), (15, (-12, 0, 7)), (18, (-15, 0, 7)), (23, (-12, 0, 7)), (33.5, None), (36, None))
    C.chaves("ombL", (1, None), (4.5, (0, -12, -2)), (7.5, (0, -11, -4)), (12.5, (0, -10, -12)), (23, (0, -10, -12)), (33, None), (36, None))
    C.chaves("ombR", (1, None), (4.5, (0, 12, 2)), (7.5, (0, 12, 0)), (12.5, (0, 9, -2)), (23, (0, 9, -2)), (33, None), (36, None))
    C.chaves("segue", (1, 1), (4, 0), (27, 0), (36, 1))
    alto = ((-420, -302, 1232), *rumo(118, 66, 96))
    bate(C, (1, None), (4.5, (-215, -345, 1035), *rumo(82, 34, 84)), (8.5, (-345, -300, 1140), *rumo(102, 56, 92)), (13, *alto), (15, (-416, -296, 1218), *rumo(116, 63, 96)), (22.5, (-416, -294, 1220), *rumo(116, 64, 96)), (28, (-285, -330, 1090), *rumo(92, 44, 88)), (33, None), (36, None))
    g_ = (-.041, -.355, .924)
    C.chaves("maoL", (1, g_), (3.5, g_), (6, (.055, -.380, 1.080)), (9, (.100, -.340, 1.215)), (12.8, CONCHA_EM[0]), (15, CONCHA_EM[1]), (18, CONCHA_EM[0]), (22.8, CONCHA_EM[1]), (26.5, (.080, -.345, 1.180)), (30, (-.010, -.375, .985)), (32, g_), (36, g_))
    C.chaves("dedL", (1, (-.40, -.46, -.79)), (4, (-.40, -.46, -.79)), (9, (-.35, -.35, .70)), (13, (-.06, -.40, .91)), (23, (-.06, -.40, .91)), (27, (-.40, -.55, .30)), (31, (-.40, -.46, -.79)), (36, (-.40, -.46, -.79)))
    C.chaves("palL", (1, (-.30, .88, -.35)), (4, (-.30, .88, -.35)), (9, (-.75, .60, .10)), (13, (-.97, .10, -.05)), (23, (-.97, .10, -.05)), (27, (-.60, .78, -.10)), (31, (-.30, .88, -.35)), (36, (-.30, .88, -.35)))
    C["livreL"] = C.curva((1, 0), (2.5, 0), (6, 1), (26.5, 1), (32, 0), (36, 0))[:, None]
    C["soltaL"] = C.curva((1, 0), (1.5, 0), (4, 30), (8, 0), (26, 0), (29, 30), (32.5, 0), (36, 0))[:, None]
    C["mao_pesoL"] = C.curva((1, 0), (3, 0), (7, 1), (26, 1), (31, 0), (36, 0))[:, None]
    C["mao_deL"] = np.tile(np.array(CONCHA), (T, 1))
    return fecha(c, *c.acao(C, liso=4, torce=52, entra=2, sai=4, sai_panos=5, entra_panos=2, saia=ANDA), sai=5, entra=2)


CONCHA_EM = ((.092, -.345, 1.262), (.092, -.330, 1.262))                       # canto esquerdo da boca, no grito e na respiração


CORPO = ["cabeca", "lenco", "vestido_corpo", "manto_E", "manto_D", "faixa", "meia_E", "meia_D"]


def _deita_saia(c, M):
    """death: para onde cada painel da saia é puxado: a perna do seu lado, com o pano encostado nela e o meio caindo entre as duas."""
    T, r = len(M[P + "Hips"]), {}
    q = np.arange(T)
    cai, meio = suave(20, 28, q), suave(26, 36, q)
    for n in SP.NOMES:
        s, b = (1 if n[-2] == "E" else -1), n[-1] == "2"
        x0, y0, z0 = (s * .155, -.036, .27) if b else (s * .128, -.034, .60)
        S = np.tile(np.eye(4), (T, 1, 1))
        S[:, 0, 0], S[:, 1, 1] = 1 - .10 * cai, 1 - (.52 + .20 * meio if n[-3] == "F" else .60) * cai
        S[:, 1, 0] = -.50 * s * meio * (n[-3] == "F")
        S[:, :3, 3] = np.array([x0, y0, z0]) - vez(S[:, :3, :3], np.array([x0, y0, z0]))
        r[n] = M[P + PERNA[n[-2]] + ("Leg" if b else "UpLeg")] @ S
    return r


def boiar(c):
    """death: leva nas pernas, abre os braços, o batedor escapa e estala no chão; dois passos para trás como em pedra com limo; o pé esquerdo foge, ela senta, deita e fica aberta como quem boia."""
    T = 74
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1)
    C.chaves("quadril", (1, None), (3.5, (.006, -.010, -.070)), (6.5, (0, .020, -.094)), (9, (-.010, .060, -.070)), (13, (-.034, .130, -.066)), (18, (.030, .190, -.074)), (22, (.020, .235, -.086)), (25, (.004, .275, -.190)), (28, (0, .325, -.460)), (30, (0, .352, -.640)), (33, (0, .356, -.650)), (36, (0, .366, -.655)), (46, (0, .372, -.655)), (60, (0, .376, -.655)), (74, (0, .376, -.655)))
    C.chaves("quadril_r", (1, None), (3.5, (9, 0, 2)), (6.5, (7, 0, 4)), (10, (-3, 0, -3)), (14, (-3, 3, -5)), (19, (-1, -3, 3)), (23, (2, 0, 2)), (27, (-14, 0, 4)), (30, (-34, 0, 4)), (32, (-46, 0, 3)), (35, (-79, 0, 1)), (36.5, (-83, 0, 0)), (39, (-81, 0, 0)), (74, (-82, 0, 0)))
    for n, g, a in (("sp0", 1.0, 0.), ("sp1", 1.1, .3), ("sp2", 1.0, .6)):
        C.chaves(n, (1, None), (3.5 + a, (12 * g, -2, 0)), (7 + a, (8 * g, 0, 0)), (11 + a, (0, 2, -2)), (17 + a, (3 * g, -2, 2)), (22 + a, (7 * g, 0, 0)), (27 + a, (13 * g, 0, 0)), (30.5 + a, (15 * g, 0, 0)), (33 + a, (9 * g, 0, 0)), (36 + a, (0, 0, 0)), (39, (1, 0, 0)), (74, (.5, 0, 0)))
    C.chaves("pesc", (1, None), (4, (10, 2, 0)), (8, (2, 0, 0)), (12, (-4, 0, 0)), (18, (2, 0, 0)), (25, (10, 0, 0)), (31, (18, 0, 0)), (35, (14, 0, 0)), (37.5, (2, 0, 0)), (41, (2, 0, 8)), (74, (2, 0, 9)))
    C.chaves("cabeca", (1, None), (4, (8, 3, 0)), (8, (-4, 0, 0)), (12, (-10, 0, 0)), (18, (-2, 0, 0)), (25, (8, 0, 0)), (31, (14, 0, 0)), (35.4, (12, 0, 0)), (38, (-7, 0, 2)), (42, (-5, 0, 13)), (45, (-5, 0, 12)), (74, (-5, 0, 13)))
    C.chaves("ombL", (1, None), (6, (0, -6, 4)), (22, (0, -8, 2)), (30, (0, -2, -6)), (38, (0, -2, 12)), (74, (0, -2, 12)))
    C.chaves("ombR", (1, None), (6, (0, 6, -4)), (22, (0, 8, -2)), (30, (0, 2, 6)), (38, (0, 6, -12)), (50, (0, 8, -12)), (74, (0, 8, -12)))
    # dois passos curtos para trás; depois o pé esquerdo foge para a frente
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C.chaves("peR", (1, None), (8, None), (12.5, (xr, yr + .170)), (74, (xr, yr + .170)))
    C.chaves("altR", (1, 0), (8, 0), (10.2, .038), (12.5, 0), (74, 0))
    C.chaves("incR", (1, 0), (7.5, 0), (9, 9), (12, -11), (14, 0), (74, 0))
    C.chaves("peL", (1, None), (14, None), (18.5, (xl, yl + .165)), (74, (xl, yl + .165)))
    C.chaves("altL", (1, 0), (14, 0), (16.2, .036), (18.5, 0), (74, 0))
    C.chaves("incL", (1, 0), (13.5, 0), (15, 9), (18, -10), (20, 0), (74, 0))
    yr, yl, z0 = yr + .170, yl + .165, c.m.cab[P + "LeftFoot"][2]
    C["pernaL"], C["pernaR"] = C.curva((1, 0), (22, 0), (24, 1), (74, 1))[:, None], C.curva((1, 0), (24, 0), (27, 1), (74, 1))[:, None]
    C.chaves("torL", (1, (xl, yl, z0)), (22, (xl, yl, z0)), (24, (xl, yl - .020, z0)), (27, (.236, -.060, z0 + .030)), (30, (.240, -.250, z0 + .050)), (32.5, (.242, -.285, z0 - .004)), (40, (.244, -.262, z0 - .008)), (46, (.248, -.255, z0 - .010)), (58, (.330, -.215, z0 - .014)), (66, (.338, -.212, z0 - .014)), (74, (.338, -.212, z0 - .014)))
    C.chaves("torR", (1, (xr, yr, z0)), (24, (xr, yr, z0)), (27, (-.234, yr - .030, z0)), (30, (-.244, yr - .150, z0 + .004)), (34, (-.258, -.040, z0 + .014)), (38, (-.262, -.075, z0 - .004)), (46, (-.266, -.080, z0 - .006)), (58, (-.350, -.170, z0 - .014)), (66, (-.360, -.176, z0 - .014)), (74, (-.360, -.176, z0 - .014)))
    C.chaves("rpeL", (1, (0, 0, 25)), (22, (0, 0, 25)), (25, (-14, 0, 24)), (30, (-36, 0, 22)), (33, (-30, 0, 24)), (46, (-32, 0, 28)), (58, (-44, 0, 48)), (66, (-45, 0, 52)), (74, (-45, 0, 52)))
    C.chaves("rpeR", (1, (0, 0, -25)), (24, (0, 0, -25)), (30, (0, 0, -25)), (34, (-14, 0, -26)), (38, (-6, 0, -28)), (46, (-8, 0, -30)), (58, (-42, 0, -48)), (66, (-45, 0, -54)), (74, (-45, 0, -54)))
    C.chaves("jdL", (1, (.42, -.90, 0)), (22, (.42, -.90, 0)), (30, (.42, -.40, .82)), (44, (.50, -.20, .84)), (52, (.72, -.10, .66)), (60, (.86, 0, .46)), (74, (.87, 0, .45)))
    C.chaves("jdR", (1, (-.42, -.90, 0)), (24, (-.42, -.90, 0)), (31, (-.44, -.70, .60)), (38, (-.40, -.40, .82)), (45, (-.48, -.20, .84)), (53, (-.72, -.10, .66)), (61, (-.87, 0, .46)), (74, (-.88, 0, .45)))
    c.assentar(C, CORPO, 27, colar=31)
    C["segue"] = C.curva((1, 1), (4, 0), (T, 0))[:, None]
    # o batedor escapa para a direita e cai de chapa no 16
    def cai(q_):
        t = (q_ - 4) / 30
        return 950 - 330 * t - 4905 * t * t
    bate(C, (1, None), (2.5, (-215, -412, 945), *rumo(78, 13, 74)), (4, (-300, -430, cai(4)), *rumo(70, 12, 58)), (7, (-400, -402, cai(7)), *rumo(46, 15, 22)), (10, (-485, -365, cai(10)), (-.52, -.82, .22), (0, .1, -1)), (13, (-566, -315, cai(13)), (-.42, -.90, .10), (0, 0, -1)), (16, (-640, -300, 25), (-.35, -.94, .0), (0, 0, -1)),
         (18.6, (-656, -294, 60), (-.31, -.95, .045), (0, 0, -1)), (21, (-669, -290, 26), (-.29, -.957, 0), (0, 0, -1)), (23, (-670, -290, 25), (-.29, -.957, 0), (0, 0, -1)), (74, (-670, -290, 25), (-.29, -.957, 0), (0, 0, -1)))
    c.arma_no_chao(C, 22, "batedor")
    # braços: abrem para o equilíbrio, remam, caem abertos com a palma para cima
    C["livreL"], C["livreR"] = C.curva((1, 0), (1.5, 0), (5, 1), (74, 1))[:, None], C.curva((1, 0), (2.5, 0), (6, 1), (74, 1))[:, None]
    C["soltaL"], C["soltaR"] = (C.curva((1, 0), (1.2, 0), (4, 46), (9, 40), (74, 40))[:, None] for _ in "LR")
    C["mao_pesoL"] = C["mao_pesoR"] = C.curva((1, 0), (3, 0), (8, 1), (74, 1))[:, None]
    h = C.curva((1, 1), (33, 1), (46, 0), (74, 0))[:, None]
    C["mao_deL"] = C["mao_deR"] = np.array(ABERTA) * h + np.array(SOLTA) * (1 - h)
    C.chaves("maoL", (1, (-.041, -.355, .924)), (2.5, (.060, -.470, .930)), (4.5, (.270, -.610, .985)), (7, (.420, -.420, 1.080)), (12, (.500, -.100, 1.230)), (16, (.520, .020, 1.140)), (20, (.500, .000, 1.200)), (24, (.500, -.050, 1.130)), (28, (.470, .080, .900)), (31, (.480, .270, .560)), (35, (.520, .580, .330)), (38, (.560, .700, .200)), (44, (.590, .690, .045)), (47, (.592, .690, .040)), (74, (.592, .690, .040)))
    C.chaves("maoR", (1, (-.160, -.385, .950)), (2.5, (-.250, -.430, .945)), (4.5, (-.360, -.460, .975)), (7, (-.450, -.250, 1.080)), (12, (-.500, -.040, 1.210)), (16, (-.490, .040, 1.280)), (20, (-.500, .040, 1.170)), (24, (-.500, .020, 1.180)), (28, (-.470, .130, .960)), (31, (-.480, .330, .640)), (35, (-.510, .640, .360)), (38, (-.555, .740, .210)), (43, (-.590, .775, .048)), (46, (-.594, .778, .040)), (74, (-.594, .778, .040)))
    C.chaves("dedL", (1, (-.40, -.46, -.79)), (4, (-.10, -.90, -.10)), (7, (.35, -.85, .35)), (12, (.45, -.55, .70)), (16, (.55, -.65, .50)), (24, (.45, -.45, .75)), (31, (.60, -.05, .75)), (35, (.85, .10, .50)), (38, (.95, .25, .15)), (46, (.98, .05, 0)), (74, (.98, .05, 0)))
    C.chaves("dedR", (1, (.56, -.73, .39)), (4, (-.10, -.90, .35)), (7, (-.35, -.85, .40)), (12, (-.35, -.65, .68)), (16, (-.35, -.40, .85)), (24, (-.45, -.50, .75)), (31, (-.40, .05, .90)), (35, (-.65, .25, .65)), (38, (-.88, .35, .25)), (46, (-.98, .15, 0)), (74, (-.98, .15, 0)))
    C.chaves("palL", (1, (-.30, .88, -.35)), (4, (-.50, .10, -.85)), (7, (0, -.40, -.90)), (16, (.1, -.65, -.75)), (24, (.1, -.85, -.55)), (31, (0, -1, -.10)), (38, (0, -.80, .50)), (45, (0, -.05, 1)), (74, (0, -.05, 1)))
    C.chaves("palR", (1, (.02, .49, .87)), (4, (.80, -.30, .30)), (7, (.35, -.40, -.80)), (16, (0, -.85, -.45)), (24, (-.1, -.85, -.55)), (31, (0, -1, -.10)), (38, (0, -.80, .50)), (45, (0, -.05, 1)), (74, (0, -.05, 1)))
    n = np.arange(T)
    M, rel = c.acao(C, entra=2, sai=-1, entra_panos=2, chao=.040, chao_pano=20, quieto=52, lat=(-60, 95), dobra=62, largo="LR", solto=np.array([110., 14, 80]), saia=dict(
        mole=suave(30, 40, n), freia=62, ar=.93, lado=28, k=dict(toca=120000., chao=160000., lim_d=.16, lim_e=(-1., .3), desl=60., escala_armado=.8, amassa=45.),
        alvos=_deita_saia, veste=1.0 * suave(14, 22, n) + 26 * suave(22, 27, n)))
    fecha(c, M, rel, entra=2, rolha=1 - suave(36, 44, n))
    cordel_deita(c, M)
    manto_embaixo(c, M)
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


def cordel_deita(c, M, de=20):
    """death: solto da saia, o cordel cai como fio com peso, bate no corpo e no chão e fica esticado ao lado, para a mão esquerda."""
    o = "sec_cordel"
    H, k = M[P + "Hips"], c.m.cab[o]
    T, e = len(H), np.array([0, 0, -1.])
    piv = vez(H[:, :3, :3], np.broadcast_to(k, (T, 3))) + H[:, :3, 3]
    L = lambda n: A.apl(M[P + n], c.m.cab[P + n])[:, 0]  # noqa: E731
    d0 = vez(M[o][:, :3, :3], np.broadcast_to(e, (T, 3)))
    q = np.arange(T)
    # no fim ele se apoia no lado dela: o mais inclinado que cabe por fora da saia e da faixa, com a ponta para a mão esquerda
    v = c.m.V[c.m.verts("cordel")][::9]
    pc = [x for x in ("vestido_saia", "faixa", "vestido_corpo", "manto_E") if x in c.m.peca]
    u = c.m.verts(*pc)
    mapa = np.zeros(len(c.m.V), int)
    mapa[u] = np.arange(len(u))
    arv = BVHTree.FromPolygons(c.m.pele_lote({x: y[-1:] for x, y in M.items()}, u)[0].tolist(), mapa[c.m.tris(*pc)].tolist())
    fim = A.nrm(np.array([.96, .28, -.20]))
    for g in np.radians(np.arange(12, 89, 2)):
        f = np.array([.96 * np.cos(g), .28 * np.cos(g), -np.sin(g)])
        V = A.apl(PD.apontar(H[-1:], k, e, A.nrm(f)[None]), v)[0]
        h = [(x, arv.find_nearest(x.tolist(), .2)) for x in V if np.linalg.norm(x - piv[-1]) > .06]
        if V[:, 2].min() < .002 or any(q_[0] is not None and (x - np.array(q_[0])) @ np.array(q_[1]) < .004 for x, q_ in h):
            break
        fim = A.nrm(f)
    alvo = np.where(q[:, None] < de, d0, fim)
    d = PD.pendular(piv, .26, comp=.375, amort=2.2, corpo=[(L("Hips"), L("Spine1"), .165), (L("LeftUpLeg"), L("LeftLeg"), .110)], raio=.010, chao=.002, ini=(d0[0], np.zeros(3)), puxa=(np.where(q < de, 1., .30 * suave(de + 8, de + 18, q)), alvo))
    w = suave(46, 58, q)
    d = A.nrm(A.gauss(d, .7) * (1 - w[:, None]) + fim * w[:, None])
    N = PD.apontar(H, k, e, d)
    m = suave(de - 3, de + 1, q)
    R = A.slerp(M[o][:, :3, :3], N[:, :3, :3], m)
    M[o] = A.afim(R, piv - vez(R, np.broadcast_to(k, (T, 3))))
    print("   cordel: para", d[-1].round(2), "ponta em", (piv[-1] + d[-1] * .38).round(3))


SAIA = ["vestido_saia", "saia_de_baixo"]
PERNA = {"E": "Left", "D": "Right"}
def _guarda(palma, *g):
    z, f = rumo(*g)
    return dict(arma_p=np.array(palma) / 1000, arma_q=quat(np.stack([np.cross(-f, z), -f, z], -1)[None])[0])


# a pá mais alta que a do Modelador (centro da pá na altura da cintura, junto à anca direita): só assim o ombro e o antebraço direitos ficam no alcance humano
PARADO.update(_guarda((-160, -385, 950), 76, 12, 80))
FICHA = A.Ficha(
    slug="catarina-esteves", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=PE.RAIO_CABO, minimo=PZ.MINIMO, pega=pega, prona=.5, parado=PARADO, vel=VEL,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": bater, "hit": apanhar, "alert": gritar, "death": boiar},
    saia=dict(cima=[n for n in SP.NOMES if n[-1] == "1"], baixo=[n for n in SP.NOMES if n[-1] == "2"], pano=SAIA, toca=SAIA, pernas=["meia_E", "meia_D", "sapato_E", "sapato_D"], coxa=.095, joelho=.066, quadril=.115, folga=.012),
    obst={"Head": ("cabeca", "lenco"), "Spine2": ("vestido_corpo", "manto_E", "manto_D"), "Spine1": ("vestido_corpo", "manto_E", "manto_D"), "Hips": ("vestido_corpo", "vestido_saia", "faixa")}, obst_alto={"Spine2": ("vestido_corpo", "manto_E", "manto_D"), "Spine1": ("vestido_corpo", "manto_E", "manto_D")},
    r_alto=.056, r_ante=.044, r_mao=.040,
    ref_bracos={"Right": (40, -16, -66), "Left": (-50, 18, -2)}, polegares={"Right": {-20: (-32, -14, 30), -5: (-36, -34, 18), 22: (-36, -48, 2)}, "Left": (-34, 30, 25)},
    op={"Right": dict(torce=60, dobra=38, lat=(4, 62), humano=4), "Left": dict(torce=60, dobra=46, lat=(-10, 58), humano=4)},
    grupos=lambda: [
        A.Grupo([A.Painel(n, SP.EIXOS[n], PZ.TETO[n], w=9.0, lado=5, coxa=PERNA[n[-2]], copia=.5) for n in SP.NOMES if n[-1] == "1"], SAIA, ["meia_E", "meia_D"], .003),
        A.Grupo([A.Painel(n, SP.EIXOS[n], PZ.TETO[n], w=8.0, lado=6, volta=True) for n in SP.NOMES if n[-1] == "2"], SAIA, ["meia_E", "meia_D"], .008, alav=.06)],
    brisa=lambda T: np.c_[onda(T, (1, .4, .1), (3, .25, .4)), onda(T, (1, .35, 0), (2, .25, .2)), np.zeros(T)],
    acerto_idle=lambda c, M: fecha(c, M, ciclo=True, vento=c.f.brisa(len(M[P + "Hips"]))),
    sem_mao=lambda n, T: _livre(n, T),
    quadro={"attack": (2.4, (0, -.35, .90)), "death": (2.3, (0, .15, .55)), "idle-loop": (2.0, (0, -.15, .76)), "walk-loop": (2.0, (0, -.15, .76)), "run-loop": (2.0, (0, -.15, .76)), "hit": (2.0, (0, -.15, .76)), "alert": (2.0, (0, -.15, .76))},
    poses_rig=[("idle-loop", 1), ("walk-loop", 5), ("run-loop", 4), ("attack", 8), ("attack", 12), ("attack", 16), ("alert", 14), ("death", 74)],
    medir=dict(apoios=dict(pe_D=(["sapato_D"], ["RightFoot", "RightToeBase"], 1, 8), pe_E=(["sapato_E"], ["LeftFoot", "LeftToeBase"], 1, 14)),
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
