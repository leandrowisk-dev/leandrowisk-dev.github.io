"""Animações da Maria (setor Animador): onze ações a 30 fps, iguais nas duas versões. Código comum em
../camponeses/comum/animacao.py.

    python3 personagens/maria-afonso/animacao.py base TRAB                    # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py casca TRAB                                                # malha nova: refaz acerto_casca.json (ver animacao.md, Regerar)
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão
"""
import copy
import math
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import modelo as X  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import animacao as A, articulado as AR, pouso, rendicao as RE  # noqa: E402
from comum.animacao import P, Canais, onda, passada, quat, suave, tr, vez  # noqa: E402


def pega(s):
    """Ponto do eixo do cabo a s mm do pé dele, no referencial da pá (m)."""
    return np.array([PR.ponto(float(x)) for x in np.atleast_1d(s)]) / 1000


PARADO = dict(quadril=(0, .004, -.012), ombL=(0, 7, -17), ombR=(0, -6, 0), peL=(.200, -.015), peR=(-.200, .010), girL=12, girR=12, pegaL=900, pegaR=500)
def _parada(D=(-.262, -.193, 1.004), E=(.098, -.378, .950)):
    """A pá parada: palma direita em s 500, esquerda em s 900, face de cima para o céu."""
    z = A.nrm(np.array(E) - np.array(D))
    x = A.nrm(np.array([0, 0, 1.]) - z * z[2])
    R = np.stack([x, np.cross(z, x), z], -1)
    return dict(arma_q=quat(R[None])[0], arma_p=np.array(D) - R @ pega(500)[0])


PARADO |= _parada()
VEL = {"walk-loop": .95, "run-loop": 2.15}
CIMA = (0, 0, 1)


def pa(C, *ks):
    """Poses-chave da pá: (quadro, palma direita em mm, direção do pé do cabo para o disco, para onde olha a face de cima). None = parado.
    A palma direita está em `pegaR` naquele quadro, então a mão pode correr no cabo sem a pá sair do lugar: preencha `pegaR` antes."""
    pq, pp = C.padrao["arma_q"], C.padrao["arma_p"]
    R0 = A.de_quat(pq)
    qs, ps, ant = [], [], pq
    for k in ks:
        if k[1] is None:
            R, p = R0, R0 @ pega(C.padrao["pegaR"][0])[0] + pp
        else:
            z = A.nrm(np.array(k[2], float))
            x = np.array(k[3] if len(k) > 3 else CIMA, float)
            x = A.nrm(x - z * (x @ z))
            R, p = np.stack([x, np.cross(z, x), z], -1), np.array(k[1], float) / 1000
        q = quat(R[None])[0]
        q = -q if q @ ant < 0 else q
        ant = q
        qs.append((k[0], q)), ps.append((k[0], p))
    C.chaves("arma_q", *qs), C.chaves("arma_p", *ps)
    C["arma_p"] = C["arma_p"] - vez(A.de_quat(C["arma_q"]), pega(C["pegaR"][:, 0]))


def pano(c, M, folga=.006, solta=1.0, ciclo=False, teto=30):
    """Depois da saia: a ponta do avental, presa em `sec_saia_F1`, abre o que o vestido por baixo pede e balança um pouco mais que ele."""
    g = A.Grupo([A.Painel("sec_avental", (0, -1), 40, w=8.0, z=.34, lado=4)], ["avental_saia"], ["vestido_saia"], folga, alav=.05, minimo_w=.3)
    M["sec_avental"] = M["sec_saia_F1"].copy()
    T = len(M["sec_avental"])
    ini = np.zeros((T, 1))
    req = np.max([A.pisar(m, M, g, ini, ini)[0] for m in (c.m, c.leve)], 0)[:, 0]
    a = vez(tr(M["sec_saia_F1"][:, :3, :3]), np.gradient(np.gradient(M["sec_saia_F1"][:, :3, 3] + vez(M["sec_saia_F1"][:, :3, :3], np.array([0, -.235, .5])), axis=0), axis=0)) * 900
    bal = np.clip(A.gauss(a[:, 1] * .5, 2.0, ciclo), 0, 8) * solta                # freou: a ponta segue para a frente
    th = A.envelope(np.maximum(req, 0), 2, 1.4, ciclo) + bal + 1.0
    th = np.minimum(th, teto)
    M["sec_avental"] = M["sec_saia_F1"] @ A.em_volta(A.eixo_ang(g.paineis[0].eixo, th), c.m.cab["sec_avental"])
    return th


def avental_fora(c, M, entra, sai=None, folga=.006, custo=.4, liso=15.):
    """Onde o vestido ainda fura a barra do avental, o osso dele anda e gira o mínimo para ela ficar por fora. `entra` e `sai`: (começa, cheio) e (cheio, zero), em quadros."""
    q = np.arange(1, len(M["sec_avental"]) + 1)
    p = suave(*entra, q) * (1 - suave(*sai, q) if sai else 1)
    print("   avental por fora da saia (mm, graus):", c.desencosta(M, ["avental_saia"], ["vestido_saia"], ["sec_avental"], folga=folga, custo=custo, liso=liso, peso=p))


def no_chao(c, M, folga=.002):
    """death: a barra do avental que passaria do chão encolhe ao longo do osso, amontoada, e o que sobrar sobe. Nada fica enterrado."""
    o, cab = "sec_avental", c.m.cab["sec_avental"]
    y = c.m.rest[o][:3, 1] / np.linalg.norm(c.m.rest[o][:3, 1])
    base_, T = M[o].copy(), len(M[o])
    ms = [(m, m.verts("avental_saia", "avental_avesso")) for m in (c.m, c.leve)]
    z = lambda: np.min([m.pele_lote(M, v)[..., 2].min(1) for m, v in ms], 0)  # noqa: E731

    def poe(k, sobe):
        S = np.tile(np.eye(4), (T, 1, 1))
        S[:, :3, :3] += (k - 1)[:, None, None] * np.outer(y, y)
        S[:, :3, 3] = cab - vez(S[:, :3, :3], cab)
        M[o] = base_ @ S
        M[o][:, 2, 3] += sobe
    zero, a, b = np.zeros(T), np.full(T, .45), np.ones(T)
    ruim = z() < folga
    for _ in range(9):
        k = (a + b) / 2
        poe(np.where(ruim, k, 1), zero)
        ok = z() >= folga
        a, b = np.where(ok, k, a), np.where(ok, b, k)
    em_pe = 1 - suave(44, 49, np.arange(1, T + 1))                               # deitada, o que passa do chão está debaixo dela
    k = 1 - A.envelope(np.where(ruim, 1 - a, 0), 2, 1.2) * em_pe
    poe(k, zero)
    sobe = zero
    for _ in range(3):
        sobe = sobe + A.envelope(np.maximum(folga - z(), 0) / .8, 1, 1.0)
        poe(k, np.minimum(sobe, .045) * em_pe)
    print("   avental no chão: escala", k.min().round(2), "em", int(k.argmin()) + 1, "; sobe até (mm)", (np.minimum(sobe, .045).max() * 1000).round(1), "; fica (mm)", (z().min() * 1000).round(1))


def lenco_cai(c, M, entra=(12, 20), lado=0., junta=1., quando=(27, 35, 42, 52), folga=.003):
    """death: com a cabeça baixa as pontas do lenço caem do nó para a nuca e escorregam para o lado do pescoço. O ponto mais baixo que alcançam sem entrar no corpo é o alvo de uma mola.
    `lado`: graus para o lado, e `junta`: largura das duas pontas, que penduradas se juntam; os dois só em `quando` (entra, cheio, sai, zero)."""
    from mathutils.bvhtree import BVHTree
    o, T = "sec_lenco", len(M["sec_lenco"])
    H, cab, e, l = M[P + "Head"], c.m.cab[o], np.array([1., 0, 0]), np.array([0., 1, 0])
    dentro = ("cabeca", "cabelo", "cabelo_fundo", "lenco", "vestido_corpo", "vestido_gola", "camisa_gola", "avental_tira", "avental_alca")
    q = np.arange(1, T + 1)
    vai = suave(quando[0], quando[1], q)
    lado, estreita = lado * vai * (1 - suave(quando[2], quando[3], q)), 1 - (1 - junta) * vai
    corpo = []
    for m in (c.m, c.leve):
        io, v = m.ossos.index(o), m.verts("lenco_pontas")
        v = v[(m.W[v, io] > .5) & (np.linalg.norm(m.V[v] - cab, axis=1) > .035)]
        den = m.verts(*[p for p in dentro if p in m.peca])
        mapa = np.zeros(len(m.V), int)
        mapa[den] = np.arange(len(den))
        corpo.append((m, io, v, m.pele_lote(M, den), mapa[m.tris(*[p for p in dentro if p in m.peca])].tolist()))
    g = np.arange(-120, 61, 4.)                                                  # + abre para longe da nuca
    R0 = np.linalg.inv(H) @ M[o]
    th0 = A.deg(np.arctan2(R0[:, 2, 1], R0[:, 1, 1]))
    alvo, piso = th0.copy(), np.full(T, -120.)
    for t in range(T):
        G = A.eixo_ang(l, np.full(len(g), float(lado[t]))) @ A.eixo_ang(e, g)
        Mo = H[t] @ A.em_volta(G, cab)
        falta = np.zeros(len(g))
        for m, io, v, den, tri in corpo:
            arv = BVHTree.FromPolygons(den[t].tolist(), tri)
            w, X = m.W[v, io], np.einsum("gij,nj->gni", Mo, np.c_[m.V[v], np.ones(len(v))])[..., :3]
            X = X * w[None, :, None] + (np.c_[m.V[v], np.ones(len(v))] @ H[t].T)[None, :, :3] * (1 - w)[None, :, None]
            for k in range(len(g)):
                for x in X[k].tolist():
                    p, n, _, d = arv.find_nearest(x, .07)
                    if p is not None:
                        s = (x[0] - p[0]) * n[0] + (x[1] - p[1]) * n[1] + (x[2] - p[2]) * n[2]
                        falta[k] = max(falta[k], folga - (d if s >= 0 else -d))
        k0 = int(np.argmin(np.abs(g - max(th0[t], 0))))
        k = k0
        while k > 0 and falta[k - 1] <= max(.002, falta[k0]):
            k -= 1
        piso[t] = g[k]
        d = H[t][:3, :3] @ G @ np.array([0, .35, -.94])
        alvo[t] = g[k:][np.argmin(d[k:, 2])]                                      # o ponto mais baixo que ela alcança sem entrar no corpo
    w = suave(*entra, q)
    alvo = np.maximum(alvo, piso) * w + th0 * (1 - w)
    th, x, v = alvo.copy(), alvo[0], 0.
    for t in range(1, T):
        for k in range(1, 9):
            f = k / 8
            v += (-14. ** 2 * (x - alvo[t - 1] * (1 - f) - alvo[t] * f) - 14. * v) / 240
            x += v / 240
            b = piso[t - 1] * (1 - f) + piso[t] * f
            if x < b:
                x, v = b, max(v, 0)
        th[t] = x
    th = np.maximum(A.gauss(th, .7), piso)
    S = np.tile(np.eye(3), (T, 1, 1))
    S[:, 0, 0] = estreita
    N = H @ A.em_volta(A.eixo_ang(l, lado) @ A.eixo_ang(e, th) @ S, cab)
    N[:entra[0]] = M[o][:entra[0]]
    M[o] = N
    print("   lenço: de", th.min().round(1), "em", int(th.argmin()) + 1, "a", th.max().round(1), "em", int(th.argmax()) + 1)


def fecha(c, M, rel, sai=0, entra=4, **kw):
    """Avental por cima da saia já simulada; nas pontas da ação ele é o do idle-loop."""
    th = pano(c, M, **kw)
    if not kw.get("ciclo"):
        q, T, I = np.arange(len(th)), len(th), c.M_idle
        n = len(I["sec_avental"]) - 1
        r = np.linalg.inv(I["sec_saia_F1"]) @ I["sec_avental"]
        w = suave(0, entra, q) * (1 - suave(T - 1 - sai, T - 1, q) if sai else 1)
        j = np.where(q < T / 2, q % n, (q - (T - 1)) % n)
        L = np.linalg.inv(M["sec_saia_F1"]) @ M["sec_avental"]
        R = A.slerp(r[j][:, :3, :3], L[:, :3, :3], w)
        p = c.m.cab["sec_avental"]
        M["sec_avental"] = M["sec_saia_F1"] @ A.afim(R, p - vez(R, p))
    print("   avental:", th.min().round(1), th.max().round(1), "em", int(th.argmax()) + 1)
    return M, rel


def dedos(d, polegar=(0, 0, 0)):
    """Postura solta da mão: três dobras por dedo e o polegar."""
    return [x for n in A.Corpo.NOMES for x in d[n]] + list(polegar)


SOLTA = dedos({"Index": (16, 24, 12), "Middle": (24, 26, 0), "Ring": (28, 28, 0), "Pinky": (30, 26, 0)}, (4, -4, 6))
PLANA = dedos({"Index": (-6, 6, 4), "Middle": (-4, 6, 2), "Ring": (-3, 8, 2), "Pinky": (-4, 9, 2)})
FECHADA = dedos({"Index": (34, 38, 20), "Middle": (42, 40, 18), "Ring": (46, 40, 16), "Pinky": (48, 38, 14)}, (8, -10, 14))
CORPO = ["cabeca", "lenco", "vestido_corpo", "avental_peito", "avental_tira", "meia_E", "meia_D"]
MOLE = dedos({"Index": (7, 13, 8), "Middle": (9, 14, 0), "Ring": (9, 15, 0), "Pinky": (8, 14, 0)}, (2, -4, 4))                      # palma no chão, sem força
# pose final da `death`, já apoiada: de bruços, a face esquerda no chão, os cotovelos pousados e os pés deitados
FIM = dict(quadril=(0.05601, -0.6619, -0.7977), quadril_r=(87.14, -4.819, -3.76), sp0=(9.9, 0.8912, -1.703), sp1=(11, 0.9903, -1.892), sp2=(12.1, 1.089, -2.081), pesc=(-26.85, -16.2, -28.99), cabeca=(-8.129, -12.65, -46.68), ombL=(0, -4, -8), ombR=(0, 4, 8),
           torL=(0.2116, 0.1752, 0.06873), torR=(-0.1235, 0.1807, 0.07201), rpeL=(145.9, 7.909, -11.26), rpeR=(147.1, 36.25, -2.494), jdL=(-0.1448, -0.1694, -0.9749), jdR=(-0.5177, -0.1726, -0.838))


def montado(c, M, C):
    if hasattr(C, "solto"):                                                      # no fim da queda os braços vão pelas juntas
        AR.aplicar(c, M, C)


def ponta(C, *ks, s=2050, vai=-1):
    """A pá pelo ponto `s` do cabo (2050 = borda do disco, `vai` -1; 0 = pé do cabo, `vai` 1): (quadro, onde ele está em mm, direção dele para a outra ponta, para onde olha a face de cima)."""
    pq, pp = C.padrao["arma_q"], C.padrao["arma_p"]
    R0 = A.de_quat(pq)
    ant, qs, ps = pq, [], []
    for k in ks:
        if k[1] is None:
            R, p = R0, R0 @ pega(s)[0] + pp
        else:
            z = vai * A.nrm(np.array(k[2], float))
            x = np.array(k[3], float)
            x = A.nrm(x - z * (x @ z))
            R, p = np.stack([x, np.cross(z, x), z], -1), np.array(k[1], float) / 1000
        q = quat(R[None])[0]
        ant = -q if q @ ant < 0 else q
        qs.append((k[0], ant)), ps.append((k[0], p))
    C.chaves("arma_q", *qs), C.chaves("arma_p", *ps)
    C["arma_p"] = C["arma_p"] - vez(A.de_quat(C["arma_q"]), pega(s)[0])


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """Plantada: respira fundo, troca o peso devagar, olha de lado para o vizinho; a esquerda corre no cabo e volta; o disco sobe e desce atrasado."""
    T = 105
    C = Canais(T, c.f.parado)
    z, ar = np.zeros(T), onda(T, (2, 1, -.22))
    C.soma("quadril", np.c_[onda(T, (1, .015, 0)), onda(T, (1, .003, .25)), -.004 - .004 * onda(T, (2, 1, .25)) + .001 * ar])
    C.soma("quadril_r", np.c_[-.3 * ar, onda(T, (1, -1.0, 0)), onda(T, (1, .7, .1))])
    C.soma("sp0", np.c_[-.6 * ar, onda(T, (1, .5, -.03)), onda(T, (1, -.4, .05))])
    C.soma("sp1", np.c_[-1.1 * onda(T, (2, 1, -.25)), onda(T, (1, .4, -.06)), z])
    C.soma("sp2", np.c_[-.8 * onda(T, (2, 1, -.28)), onda(T, (1, .3, -.08)), onda(T, (1, -.5, .02))])
    C.soma("ombL", np.c_[z, -.9 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, .9 * onda(T, (2, 1, -.30)), z])
    olha = C.curva((1, 0), (46, 0), (57, 1), (76, 1), (90, 0), (105, 0))
    C.soma("pesc", np.c_[.8 * onda(T, (2, 1, -.32)), z, 6 * olha])
    C.soma("cabeca", np.c_[.6 * onda(T, (2, 1, -.36)), -2 * olha, 14 * olha])
    r = C.curva((1, 0), (14, 0), (26, 1), (36, 1), (50, 0), (105, 0))
    C["pegaL"] = C["pegaL"] - 25 * r[:, None]
    C["soltaL"] = 16 * C.curva((1, 0), (12, 0), (18, 1), (24, 1), (30, 0), (34, 0), (40, 1), (46, 1), (52, 0), (105, 0))[:, None]
    # o disco pesa: sobe e desce 15 mm, dois quadros depois do peito
    R0, s = A.de_quat(C.padrao["arma_q"]), pega(500)[0]
    G = A.eixo_ang(np.cross(R0[:, 2], [0, 0, 1.]), .31 * onda(T, (2, 1, -.24))) @ R0
    C["arma_p"] = R0 @ s + C.padrao["arma_p"] - vez(G, np.broadcast_to(s, (T, 3)))
    C["arma_q"] = quat(G)
    return C


ANDA = dict(k=dict(amassa=45., toca=120000.))


def _em_pe(C, k, a, alto, lado, ba, bl, xy=(-.205, -.262, .905)):
    """A pá quase em pé, disco no alto à esquerda: `alto` graus do chão, `lado` graus para a esquerda, com o balanço de cada um."""
    T, f = C.T, np.arange(C.T) / (C.T - 1)
    g, h = np.radians(alto + ba[0] * k(2, ba[1])), np.radians(lado + bl[0] * k(1, bl[1]))
    z = np.stack([np.cos(g) * np.sin(h), -np.cos(g) * np.cos(h), np.sin(g)], -1)
    x = A.nrm(np.array([0, 0, 1.]) - z * z[:, 2:])
    R = np.stack([x, np.cross(z, x), z], -1)
    C["arma_q"] = quat(R)
    p = np.array(xy) + a
    C["arma_p"] = p - vez(R, pega(C["pegaR"][:, 0]))
    return f


def andar(c):
    """Passo largo e pesado, tronco reto; a pá vai em pé, disco no alto, e o balanço dela chega atrasado."""
    T = 35
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    passada(C, "R", 0, v, .63, -.030, -.125, .070, 14, -28, -34, fora=10, abre=.016)
    passada(C, "L", .5, v, .63, -.030, .125, .070, 14, -28, -34, fora=10, abre=.016)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.026 * k(1, .30), .003 * k(2, .1), -.050 - .015 * k(2, .13)]
    C["quadril_r"] = np.c_[2.5 + 1.0 * k(2, .16), 3.2 * k(1, .27), 6.5 * k(1, .02)]
    C["sp0"] = np.c_[2 + .8 * k(2, .20), -1.7 * k(1, .28), -3.2 * k(1, .05)]
    C["sp1"] = np.c_[2 + 1.0 * k(2, .24), -1.5 * k(1, .30), -4.0 * k(1, .08)]
    C["sp2"] = np.c_[1.5 + .9 * k(2, .28), -.8 * k(1, .32), -3.6 * k(1, .11)]
    C["pesc"] = np.c_[3 - 1.0 * k(2, .30), .8 * k(1, .34), 2.6 * k(1, .13)]
    C["cabeca"] = np.c_[-6 - 1.3 * k(2, .36), .9 * k(1, .38), 2.4 * k(1, .16)]
    C["ombL"] = np.c_[z, 4 + 1.4 * k(2, .30), -10 + 2.2 * k(1, .13)]
    C["ombR"] = np.c_[z, -4 - 1.4 * k(2, .30), 2 + 2.2 * k(1, .13)]
    _em_pe(C, k, np.c_[.006 * k(1, .16), .008 * k(2, .40), -.014 * k(2, .24)], 56, 46, (1.6, .44), (2.6, .22), (-.262, -.300, .925))
    M, rel = c.ciclo(C, vento=np.tile([0, .95, 0.], (T, 1)), saia=ANDA)
    return fecha(c, M, rel, ciclo=True)


def correr(c):
    """Corre reta, passo curto; a pá mais alta e firme, o disco balança; avental, lenço e carimbo chegam depois."""
    T = 23
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    passada(C, "R", 0, v, .42, -.015, -.115, .125, 8, -32, -54, fora=11, abre=.024)
    passada(C, "L", .5, v, .42, -.015, .115, .125, 8, -32, -54, fora=11, abre=.024)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.020 * k(1, .20), .009 * k(2, .1), -.070 - .029 * k(2, .16)]
    C["quadril_r"] = np.c_[5.5 + 2.0 * k(2, .18), 3.0 * k(1, .18), 8.5 * k(1, .02)]
    C["sp0"] = np.c_[3 + 1.6 * k(2, .24), -1.6 * k(1, .20), -4.2 * k(1, .05)]
    C["sp1"] = np.c_[2.5 + 1.9 * k(2, .30), -1.4 * k(1, .23), -5.0 * k(1, .09)]
    C["sp2"] = np.c_[2 + 1.6 * k(2, .36), -.8 * k(1, .26), -4.2 * k(1, .13)]
    C["pesc"] = np.c_[-2 - 1.8 * k(2, .36), 1.0 * k(1, .3), 3.2 * k(1, .14)]
    C["cabeca"] = np.c_[-8 - 1.8 * k(2, .42), 1.0 * k(1, .34), 2.8 * k(1, .18)]
    C["ombL"] = np.c_[z, 3 + 2.2 * k(2, .36), -11 + 2.6 * k(1, .15)]
    C["ombR"] = np.c_[z, -3 - 2.2 * k(2, .36), 1 + 2.6 * k(1, .15)]
    _em_pe(C, k, np.c_[.008 * k(1, .16), .010 * k(2, .40), -.022 * k(2, .30)], 60, 45, (2.4, .48), (3.0, .24), (-.262, -.315, .975))
    M, rel = c.ciclo(C, vento=np.tile([0, 4.0, 0.], (T, 1)), tetos=dict(sec_saia_F1=80), saia=ANDA)
    r = fecha(c, M, rel, ciclo=True)
    avental_fora(c, M, (7, 11), (15, 20))
    return r


def varrer(c):
    """O golpe: a pá sobe para trás do ombro esquerdo, o pé direito investe e o disco corta de quina, de cima para o peito de quem está na frente; passa, ela segura e recua para a guarda."""
    T = 42
    C = Canais(T, c.f.parado)
    x, y = PARADO["peR"]
    C.chaves("quadril", (1, None), (4, (.018, .022, -.040)), (8, (.040, .052, -.066)), (10, (.040, .046, -.072)), (12, (.010, -.090, -.080)), (13.5, (-.018, -.140, -.088)), (16, (-.034, -.176, -.104)), (19, (-.034, -.170, -.100)), (25, (-.016, -.110, -.066)), (32, (0, -.012, -.028)), (38, None), (42, None))
    C.chaves("quadril_r", (1, None), (4, (1, 0, 9)), (8, (-1, 0, 20)), (10, (0, 0, 21)), (12, (6, 0, 4)), (13.5, (9, 0, -10)), (16, (10, 0, -22)), (19, (9, 0, -21)), (26, (4, 0, -8)), (34, (0, 0, 1)), (39, None), (42, None))
    for n, g, w in (("sp0", 1.0, .8), ("sp1", 1.0, 1.0), ("sp2", 1.0, 1.1)):
        C.chaves(n, (1, None), (4, (1 * g, 0, 5 * w)), (8, (-2 * g, 0, 12 * w)), (10.3, (-2 * g, 0, 12.5 * w)), (12.2, (4 * g, 0, 4 * w)), (13.7, (7 * g, 0, -4 * w)), (16.3, (8 * g, 0, -11 * w)), (19.3, (7 * g, 0, -10 * w)), (26, (3 * g, 0, -3 * w)), (34, (0, 0, .5 * w)), (39, None), (42, None))
    # os olhos não saem do inimigo: pescoço e cabeça desfazem o giro do corpo
    C.chaves("pesc", (1, None), (4, (0, 0, -9)), (8, (2, 0, -24)), (10, (2, 0, -25)), (12.5, (-5, 0, -4)), (16, (-7, 0, 20)), (19, (-7, 0, 19)), (26, (-3, 0, 6)), (36, None), (42, None))
    C.chaves("cabeca", (1, None), (4, (-2, 0, -11)), (8, (0, 0, -30)), (10, (0, 0, -31)), (12.5, (-11, 0, -4)), (16, (-14, 0, 24)), (19, (-14, 0, 24)), (26, (-8, 0, 8)), (36, None), (42, None))
    C.chaves("ombL", (1, None), (8, (0, 8, 4)), (10, (0, 9, 5)), (13.5, (0, 0, -14)), (17, (0, 2, -16)), (28, (0, 2, -18)), (34, (0, 4, -20)), (40.5, None), (42, None))
    C.chaves("ombR", (1, None), (8, (0, -5, 14)), (10, (0, -5, 14)), (13.5, (0, -2, 6)), (17, (0, 2, -8)), (28, (0, 0, 2)), (38, None), (42, None))
    # o pé direito entra com o golpe e volta depois dele; o esquerdo gira na ponta e empurra
    C.chaves("peR", (1, None), (8.5, None), (12.6, (x + .035, y - .350)), (24, (x + .035, y - .350)), (30, None), (42, None))
    C.chaves("altR", (1, 0), (8.5, 0), (10.6, .060), (12.6, 0), (24, 0), (27, .042), (30, 0), (42, 0))
    C.chaves("incR", (1, 0), (8, 0), (10, -12), (12.3, 14), (13.6, 0), (23.5, 0), (26, 10), (29.4, -8), (31, 0), (42, 0))
    C.chaves("incL", (1, 0), (9, 0), (13, -16), (17, -24), (20, -22), (27, 0), (42, 0))
    C.chaves("segue", (1, 1), (4, 0), (33, 0), (42, 1))
    C.chaves("pegaR", (1, None), (2, None), (7, 850), (23, 850), (34, 500), (42, None))
    C.chaves("pegaL", (1, None), (2, None), (7, 1240), (23, 1240), (34, 900), (42, None))
    C["soltaR"] = C.curva((1, 0), (2, 0), (3.5, 8), (6, 8), (7.5, 0), (24, 0), (26, 8), (32, 8), (34, 0), (42, 0))[:, None]
    C["soltaL"] = C["soltaR"].copy()
    pa(C, (1, None), (3.5, (-190, -300, 1050), (.90, -.38, .16)), (6, (-60, -375, 1110), (.93, .16, .36)), (8.5, (15, -385, 1165), (.62, .48, .62)), (10.2, (20, -380, 1170), (.58, .52, .63)), (11.6, (-70, -420, 1170), (.88, -.10, .46)), (12.6, (-165, -425, 1155), (.70, -.62, .34)),
       (13.6, (-250, -405, 1130), (.20, -.94, .28)), (14.8, (-330, -365, 1090), (-.20, -.97, .08)), (16.5, (-365, -325, 1060), (-.28, -.96, -.05)), (19.5, (-365, -325, 1060), (-.28, -.96, -.06)), (25, (-330, -275, 1045), (.10, -.99, -.10)), (32, (-265, -205, 1010), (.80, -.58, -.12)), (38, None), (42, None))
    M, rel = c.acao(C, humano=9, torce=50, entra=3, sai=5, sai_panos=6, entra_panos=3, tetos=dict(sec_carimbo=26), saia=ANDA)
    r = fecha(c, M, rel, sai=6, entra=3)
    avental_fora(c, M, (1, 5), (30, 39))
    return r


def rodar(c):
    """`attack_2`, o giro largo: vira a pá por cima, agarra o pé do cabo com as duas mãos, arma com o disco deitado atrás à direita, segura, e varre na horizontal, à altura da
    cintura, da direita para a esquerda dela. O pé esquerdo entra, o corpo inteiro roda. A armada (12-22) aguenta parada."""
    T = 62
    C = Canais(T, c.f.parado)
    (xL, yL), (xR, yR) = PARADO["peL"], PARADO["peR"]
    C.chaves("quadril", (1, None), (5, (-.010, .010, -.030)), (12, (-.052, .062, -.090)), (17, (-.056, .066, -.094)), (22, (-.060, .072, -.102)), (24, (-.020, .000, -.104)), (26, (.022, -.075, -.098)), (29, (.050, -.120, -.098)), (33, (.050, -.116, -.092)), (41, (.028, -.066, -.056)), (49, (.004, -.006, -.026)), (56, None), (T, None))
    C.chaves("quadril_r", (1, None), (5, (1, 0, -6)), (12, (4, 0, -24)), (17, (4, 0, -25)), (22, (4, 0, -28)), (24, (6, 0, -8)), (26, (7, 0, 16)), (29, (6, 0, 34)), (33, (6, 0, 33)), (42, (3, 0, 12)), (50, (0, 0, 1)), (56, None), (T, None))
    for n, w in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (5, (1, 0, -4 * w)), (12, (7, 0, -11 * w)), (17, (6.4, 0, -11.4 * w)), (22, (7, 0, -13 * w)), (24.2, (7, 0, -6 * w)), (26.2, (6, 0, 5 * w)), (29.4, (5, 0, 13 * w)), (33, (5, 0, 12.5 * w)), (42, (2, 0, 4 * w)), (51, None), (T, None))
    # os olhos não saem do inimigo: pescoço e cabeça desfazem o giro do corpo
    C.chaves("pesc", (1, None), (5, (-3, 0, 8)), (12, (-7, 0, 25)), (17, (-7, 0, 26)), (22, (-7, 0, 28)), (24.4, (-7, 0, 9)), (26.4, (-7, 0, -12)), (29.5, (-6, 0, -30)), (33, (-6, 0, -29)), (43, (-3, 0, -10)), (53, None), (T, None))
    C.chaves("cabeca", (1, None), (5, (-4, 0, 9)), (12, (-9, 0, 29)), (17, (-9, 0, 30)), (22, (-10, 0, 34)), (24.4, (-11, 0, 12)), (26.4, (-11, 0, -12)), (29.5, (-10, 0, -32)), (33, (-9, 0, -31)), (43, (-6, 0, -11)), (53, None), (T, None))
    C.chaves("ombL", (1, None), (12, (0, 2, -22)), (22, (0, 2, -24)), (26, (0, 2, -14)), (30, (0, 4, -10)), (41, (0, 5, -15)), (54, None), (T, None))
    C.chaves("ombR", (1, None), (12, (0, -4, -10)), (22, (0, -4, -12)), (26, (0, -2, 16)), (30, (0, -3, 20)), (41, (0, -3, 6)), (54, None), (T, None))
    # o direito recua para armar; o esquerdo entra com o golpe; voltam um de cada vez
    C.chaves("peR", (1, None), (4, None), (10, (xR - .040, yR + .200)), (44, (xR - .040, yR + .200)), (51, None), (T, None))
    C.chaves("altR", (1, 0), (4, 0), (7, .040), (10, 0), (44, 0), (47.5, .038), (51, 0), (T, 0))
    C.chaves("incR", (1, 0), (4, 0), (6, -12), (10, 0), (22, 0), (26, -20), (30, -32), (34, -28), (43, -10), (46, -12), (50.5, 6), (52, 0), (T, 0))
    C.chaves("girR", (1, None), (4, None), (10, 34), (44, 34), (51, None), (T, None))
    C.chaves("peL", (1, None), (21.6, None), (25, (xL + .010, yL - .280)), (36, (xL + .010, yL - .280)), (43, None), (T, None))
    C.chaves("altL", (1, 0), (21.6, 0), (23.4, .034), (25, 0), (36, 0), (39.5, .038), (43, 0), (T, 0))
    C.chaves("incL", (1, 0), (21.4, 0), (22.8, -10), (24.8, 12), (26, 0), (35.5, 0), (38, 8), (42.4, -8), (44, 0), (T, 0))
    C.chaves("segue", (1, 1), (4, 0), (52, 0), (T, 1))
    # as mãos: a esquerda larga, desce por fora e agarra no pé do cabo. Na volta, o contrário
    C.chaves("pegaR", (1, None), (3, 500), (11, 405), (38, 405), (46, 500), (T, None))
    C.chaves("pegaL", (1, None), (3, 900), (8, 105), (40, 105), (47, 900), (T, None))
    C["soltaR"] = C.curva((1, 0), (3, 0), (5, 6), (9, 6), (11, 0), (38, 0), (40, 6), (45, 6), (47, 0), (T, 0))[:, None]
    C["soltaL"] = C.curva((1, 0), (2, 0), (3.5, 30), (9, 30), (11.5, 0), (33, 0), (35, 30), (46.5, 30), (49.5, 0), (T, 0))[:, None]
    C["livreL"] = C.curva((1, 0), (2, 0), (6.2, 1), (7.5, 1), (10.8, 0), (33.5, 0), (39.5, 1), (43, 1), (48.5, 0), (T, 0))[:, None]
    C.chaves("maoL", (1, (140, -420, 1000)), (5, (150, -470, 960)), (8, (30, -440, 940)), (34, (330, -300, 1000)), (40, (270, -430, 980)), (T, (140, -420, 1000)))
    C["maoL"] = C["maoL"] / 1000
    C.chaves("dedL", (1, (-.55, -.75, .1)), (T, (-.55, -.75, .1))), C.chaves("palL", (1, (-.75, .45, .3)), (T, (-.75, .45, .3)))
    pa(C, (1, None), (4, (-240, -340, 1040), (.72, -.50, .48)), (7, (-262, -405, 1090), (.05, -.18, .98)), (9.5, (-330, -310, 1085), (-.62, -.04, .78)), (12, (-392, -148, 1060), (-.90, .26, .34)), (17, (-405, -138, 1050), (-.915, .32, .25)), (22, (-423, -110, 1035), (-.915, .37, .16)),
       (23.4, (-410, -280, 1030), (-.995, -.05, .08)), (24.6, (-240, -510, 1000), (-.80, -.60, .06)), (25.4, (-75, -628, 965), (-.45, -.89, .06)), (26, (50, -668, 962), (-.12, -.99, .06)), (27, (228, -680, 975), (.22, -.975, .07)), (29, (415, -610, 990), (.52, -.85, .08)), (33, (420, -592, 980), (.53, -.845, .06)), (37, (275, -640, 1000), (.655, -.755, .03)),
       (40, (120, -570, 1010), (.78, -.62, .0)), (47, (-200, -300, 1015), (.88, -.46, -.10)), (55, None), (T, None))
    M, rel = c.acao(C, humano=9, torce=50, entra=2, sai=5, sai_panos=6, entra_panos=3, tetos=dict(sec_carimbo=26), saia=ANDA)
    r = fecha(c, M, rel, sai=6, entra=3)
    avental_fora(c, M, (2, 7), (48, 58), custo=2.)
    return r


def fornear(c):
    """`work-loop`, o ofício. Mete o pão: recua com a mão direita no pé do cabo, investe reta, vira a pá de quina e empurra para a esquerda; o disco cai pelo peso e as pernas o levantam."""
    T = 54
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (-.004, .030, -.040)), (9, (-.030, .118, -.058)), (12, (-.032, .124, -.062)), (13.5, (-.018, .040, -.085)), (16, (0, -.165, -.092)), (18.5, (0, -.168, -.098)), (20, (-.004, -.160, -.100)), (25, (.030, -.120, -.092)), (29, (.052, -.092, -.110)), (32, (.050, -.080, -.124)), (36, (.032, -.030, -.090)), (41, (.006, .040, -.050)), (46, (0, .016, -.026)), (51, None), (54, None))
    C.chaves("quadril_r", (1, None), (4, (2, 0, -5)), (9, (-1, 0, -17)), (12, (-1, 0, -18)), (13.5, (4, 0, -12)), (16, (11, 0, -5)), (18.5, (11, 0, -6)), (20, (9, 0, -8)), (25, (6, 0, 14)), (29, (13, 0, 18)), (32, (19, 0, 17)), (37, (4, 0, 7)), (42, (-1, 0, 0)), (49, None), (54, None))
    for n, g, w in (("sp0", 1.0, .7), ("sp1", 1.1, 1.0), ("sp2", 1.0, 1.1)):
        C.chaves(n, (1, None), (4, (3 * g, 0, -3 * w)), (9, (-1 * g, 0, -11 * w)), (12, (-2 * g, 0, -11.5 * w)), (13.5, (4 * g, 0, -8 * w)), (16 + .2 * w, (9 * g, 0, -2 * w)), (18.5, (8.5 * g, 0, -3 * w)), (20, (7 * g, 0, -4 * w)), (25, (5 * g, 0, 9 * w)), (29, (9 * g, 0, 9 * w)), (32.5, (10 * g, 0, 7 * w)), (37, (1 * g, 0, 3 * w)), (41, (-2.5 * g, 0, 0)), (49, None), (54, None))
    C.chaves("pesc", (1, None), (4, (4, 0, 5)), (12, (5, 0, 20)), (16, (-12, 0, 3)), (19, (-11, 0, 5)), (25, (-4, 0, -4)), (31, (6, 0, -6)), (38, (0, 0, -2)), (48, None), (54, None))
    C.chaves("cabeca", (1, None), (4, (-2, 0, 6)), (12, (-1, 0, 23)), (16, (-19, 0, 4)), (19, (-18, 0, 7)), (25, (-9, 0, -8)), (31, (4, 0, -8)), (38, (-6, 0, 4)), (48, None), (54, None))
    C.chaves("ombL", (1, None), (9, (0, 3, -16)), (12, (0, 3, -17)), (16, (0, 0, -16)), (20, (0, 1, -15)), (25, (0, 3, -6)), (32, (0, 0, -8)), (38, (0, -5, -8)), (47, None), (54, None))
    C.chaves("ombR", (1, None), (9, (0, 4, -14)), (12, (0, 5, -15)), (16, (0, -2, 16)), (20, (0, -2, 15)), (25, (0, -4, 20)), (32, (0, 0, 18)), (38, (0, 5, 10)), (47, None), (54, None))
    # o pé direito recua para tomar distância; o esquerdo entra com a estocada; voltam um de cada vez, depois que o disco subiu
    C.chaves("peR", (1, None), (2, None), (7, (-.200, .150)), (42, (-.200, .150)), (47.5, None), (54, None))
    C.chaves("altR", (1, 0), (2, 0), (4.6, .040), (7, 0), (42, 0), (44.8, .036), (47.5, 0), (54, 0))
    C.chaves("incR", (1, 0), (2, 0), (4, -12), (6.6, -6), (8.5, 0), (12.5, 0), (16, -20), (19, -20), (25, -14), (32, -4), (36, 0), (41, 0), (43.5, -12), (47, 8), (48.5, 0), (54, 0))
    C.chaves("peL", (1, None), (12.2, None), (15.8, (.150, -.380)), (35, (.150, -.380)), (41, None), (54, None))
    C.chaves("altL", (1, 0), (12.2, 0), (14.2, .055), (15.8, 0), (35, 0), (38, .040), (41, 0), (54, 0))
    C.chaves("incL", (1, 0), (12, 0), (13.4, -12), (15.6, 14), (17, 0), (34.5, 0), (37, 10), (40.4, -8), (42, 0), (54, 0))
    C.chaves("segue", (1, 1), (5, 0), (47, 0), (54, 1))
    # as mãos no cabo: a direita corre ao pé dele; a esquerda é o trilho da estocada e abre para varrer
    C.chaves("pegaR", (1, None), (3, 480), (8, 190), (9.5, 180), (33, 180), (36, 200), (45, 500), (54, None))
    C.chaves("pegaL", (1, None), (3, 850), (8.5, 640), (12.5, 620), (16, 350), (18.5, 352), (24, 600), (31, 640), (36, 680), (46, 900), (54, None))
    C["soltaR"] = C.curva((1, 0), (2, 0), (4, 16), (7, 16), (9, 0), (35, 0), (38, 14), (43, 14), (46, 0), (54, 0))[:, None]
    C["soltaL"] = C.curva((1, 0), (2, 0), (4, 12), (8, 12), (10, 0), (12.5, 0), (13.5, 14), (15.5, 14), (16.5, 0), (18.6, 0), (20, 12), (23, 12), (25, 0), (37, 0), (40, 12), (44, 12), (47, 0), (54, 0))[:, None]
    q = (-1, 0, -.09)
    pa(C, (1, None), (4, (-290, -70, 1010), (.62, -.78, -.07)), (9, (-300, 150, 1050), (.170, -.98, -.086)), (12, (-302, 160, 1052), (.165, -.98, -.080)), (13.6, (-265, -50, 1040), (.13, -.985, -.075)), (16, (-205, -520, 1000), (.115, -.990, -.071)),
       (17, (-206, -522, 1000), (.108, -.990, -.080), (-.35, 0, .94)), (19, (-212, -505, 1005), (.100, -.990, -.070), q), (20, (-216, -485, 1008), (.13, -.990, -.066), q), (22.5, (-225, -410, 1012), (.39, -.92, -.065), (-.93, -.36, -.09)), (25, (-205, -340, 1010), (.706, -.706, -.07), (-.7, -.7, -.05)),
       (28, (-175, -340, 965), (.80, -.56, -.21), (-.5, -.72, .48)), (30.5, (-150, -355, 925), (.80, -.50, -.335), (-.1, -.42, .90)), (32.5, (-150, -355, 915), (.80, -.50, -.340), (.05, -.3, .95)), (36, (-210, -290, 955), (.815, -.55, -.16)), (40, (-245, -200, 1005), (.83, -.555, -.045)), (45, (-265, -170, 1012), (.845, -.52, -.10)), (50, None), (54, None))
    M, rel = c.acao(C, humano=12, liso=4, entra=3, sai=5, sai_panos=6, entra_panos=3, tetos=dict(sec_carimbo=12), saia=ANDA)
    r = fecha(c, M, rel, sai=6, entra=3)
    avental_fora(c, M, (2, 7), (44, 51))
    return r


def apanhar(c):
    """Dobra sobre a pá, pé direito meio passo atrás; o cabo sobe e apara; olha por cima do ombro direito, para o lado do forno; endireita."""
    T = 17
    C = Canais(T, c.f.parado)
    x, y = PARADO["peR"]
    C.chaves("quadril", (1, None), (3, (-.008, .044, -.050)), (6, (-.016, .066, -.074)), (9, (-.014, .056, -.062)), (15, None), (17, None))
    C.chaves("quadril_r", (1, None), (3, (3, -1, -5)), (6, (7, -1, -8)), (9.5, (5, 0, -7)), (15, None), (17, None))
    for n, g in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.0)):
        C.chaves(n, (1, None), (3, (6 * g, -1, -2)), (6, (11 * g, -1, -4)), (9.5, (7 * g, 0, -4)), (15.5, None), (17, None))
    C.chaves("pesc", (1, None), (3, (12, 0, 0)), (6, (8, 0, -6)), (9, (2, 0, -14)), (11, (1, 0, -13)), (16, None), (17, None))
    C.chaves("cabeca", (1, None), (3, (10, 0, 0)), (6, (4, 0, -10)), (9, (-8, 2, -27)), (11, (-8, 2, -25)), (16, None), (17, None))
    C.chaves("ombL", (1, None), (4, (0, -5, -13)), (9, (0, -3, -12)), (15, None), (17, None))
    C.chaves("ombR", (1, None), (4, (0, 6, 2)), (9, (0, 4, 2)), (15, None), (17, None))
    C.chaves("peR", (1, None), (2, None), (5.5, (x - .014, y + .130)), (9.5, (x - .014, y + .130)), (14, None), (17, None))
    C.chaves("altR", (1, 0), (2, 0), (3.7, .034), (5.5, 0), (9.5, 0), (11.7, .030), (14, 0), (17, 0))
    C.chaves("incR", (1, 0), (2, 0), (3.6, -14), (6, -10), (9, -12), (11, -10), (13.5, 4), (14.5, 0), (17, 0))
    C.chaves("segue", (1, 1), (4, 0), (12, 0), (17, 1))
    pa(C, (1, None), (3, (-275, -215, 1030), (.86, -.50, .02)), (5.5, (-290, -290, 1115), (.90, -.40, .10)), (9, (-285, -255, 1080), (.89, -.44, .05)), (15.5, None), (17, None))
    M, rel = c.acao(C, humano=12, liso=4, entra=2, sai=4, sai_panos=5, entra_panos=2, tetos=dict(sec_carimbo=26), saia=ANDA)
    return fecha(c, M, rel, sai=5, entra=2)


def avistar(c):
    """Avistou o inimigo: leva o susto (ombros sobem, peso atrás), recua o pé direito e abaixa a pá como lança, com o disco no inimigo; segura e volta à guarda."""
    T = 34
    C = Canais(T, c.f.parado)
    x, y = PARADO["peR"]
    C.chaves("quadril", (1, None), (4.5, (-.006, .056, -.030)), (8, (-.022, .084, -.066)), (12, (-.018, .068, -.092)), (14, (-.018, .072, -.088)), (22, (-.018, .072, -.090)), (28, (-.006, .024, -.036)), (32, None), (34, None))
    C.chaves("quadril_r", (1, None), (4.5, (-3, 0, 0)), (8, (0, 0, -14)), (12, (5, 0, -20)), (22, (5, 0, -20)), (28, (2, 0, -8)), (32.5, None), (34, None))
    for n, g, w in (("sp0", .8, .8), ("sp1", 1.0, 1.0), ("sp2", 1.0, 1.1)):
        C.chaves(n, (1, None), (4.5, (-6 * g, 0, 0)), (8, (-1 * g, 0, -5 * w)), (12.3, (6 * g, 0, -7 * w)), (14.5, (5 * g, 0, -7 * w)), (22.3, (5.5 * g, 0, -7 * w)), (28, (2 * g, 0, -3 * w)), (32.5, None), (34, None))
    # a cabeça trava no inimigo e não sai mais dele
    C.chaves("pesc", (1, None), (4, (8, 0, 0)), (8, (2, 0, 14)), (12.3, (-4, 0, 19)), (22.3, (-4, 0, 19)), (28, (0, 0, 8)), (33, None), (34, None))
    C.chaves("cabeca", (1, None), (4, (5, 0, 0)), (8, (-2, 0, 17)), (12.3, (-11, 0, 23)), (22.3, (-11, 0, 23)), (28, (-4, 0, 9)), (33, None), (34, None))
    C.chaves("ombL", (1, None), (4.3, (0, -14, -16)), (8, (0, -5, -16)), (12, (0, 0, -18)), (22, (0, 0, -18)), (32, None), (34, None))
    C.chaves("ombR", (1, None), (4.3, (0, 14, 0)), (8, (0, 6, -8)), (12, (0, 3, -12)), (22, (0, 3, -12)), (32, None), (34, None))
    C.chaves("peR", (1, None), (4, None), (9.6, (x - .035, y + .200)), (22.6, (x - .035, y + .200)), (28.6, None), (34, None))
    C.chaves("altR", (1, 0), (4, 0), (6.8, .045), (9.6, 0), (22.6, 0), (25.6, .036), (28.6, 0), (34, 0))
    C.chaves("incR", (1, 0), (4, 0), (5.6, -14), (9.2, -10), (11.5, 0), (22, 0), (24, -12), (28, 8), (29.6, 0), (34, 0))
    C.chaves("girR", (1, None), (4, None), (9.6, 30), (22.6, 30), (28.6, None), (34, None))
    C.chaves("segue", (1, 1), (3, 0), (27, 0), (34, 1))
    C.chaves("pegaR", (1, None), (3, None), (9.5, 330), (22.5, 330), (30, 500), (34, None))
    C.chaves("pegaL", (1, None), (3, None), (9.5, 740), (22.5, 740), (30, 900), (34, None))
    C["soltaR"] = C.curva((1, 0), (2.5, 0), (4.5, 8), (8, 8), (10, 0), (22.5, 0), (24.5, 8), (28.5, 8), (30.5, 0), (34, 0))[:, None]
    C["soltaL"] = C["soltaR"].copy()
    pa(C, (1, None), (4.3, (-275, -165, 1095), (.80, -.58, .08)), (8, (-300, -40, 1090), (.36, -.93, .16)), (12, (-296, -8, 1062), (.115, -.985, .115)), (14, (-296, 2, 1058), (.115, -.985, .110)), (18, (-296, -4, 1060), (.115, -.985, .118)), (22.3, (-296, 0, 1058), (.115, -.985, .110)), (27, (-285, -120, 1030), (.52, -.85, .02)), (32, None), (34, None))
    M, rel = c.acao(C, humano=6, torce=52, liso=3, entra=2, sai=7, sai_panos=5, entra_panos=2, tetos=dict(sec_carimbo=26), saia=ANDA)
    r = fecha(c, M, rel, sai=5, entra=2)
    avental_fora(c, M, (2, 7), (26, 32), custo=.5)
    return r


# ==========================================================================
# A rendição
# ==========================================================================
DEITA = dict(eixo=(.80, -.60), ponto=(-.02, -.42))                               # a pá no chão: rumo do cabo e onde fica o pé dele
RENDE = dict(quadril=(0, .006, -.010), sp1=(-1, 0, 0), sp2=(-1.5, 0, 0), pesc=(2, 0, 0), cabeca=(-3, 0, 0), ombL=(0, 4, -4), ombR=(0, -4, 4), livreL=1, livreR=1, mao_pesoL=1, mao_pesoR=1,
             maoL=(.300, -.375, 1.115), maoR=(-.310, -.365, 1.105), dedL=(.42, -.90, .12), dedR=(-.45, -.88, .10), palL=(-.30, 0, 1), palR=(.46, 0, 1), pegaL=900, pegaR=180)
ABERTA = dedos({"Index": (2, 8, 6), "Middle": (4, 10, 6), "Ring": (6, 12, 6), "Pinky": (8, 14, 6)}, (-6, 10, 4))


def _pa_deitada(c):
    q, p = RE.deitada(c, "pa", DEITA["eixo"], CIMA, DEITA["ponto"], em=float(pega(0)[0][2]))
    return dict(arma_q=q, arma_p=p)


def rendida(c):
    """`yield-loop`: em pé, plantada, as duas mãos abertas para cima à altura da cintura. A cabeça vai um pouco para o lado do forno e volta a ele; o carimbo balança no peito. 6 s."""
    T = 181
    c.idle()
    C = Canais(T, c.f.parado | RENDE | dict(mao_deL=ABERTA, mao_deR=ABERTA) | _pa_deitada(c))
    z, ar = np.zeros(T), onda(T, (2, 1, -.25))
    C.soma("quadril", np.c_[onda(T, (1, .010, .1)), onda(T, (1, .002, .3)), -.002 + .0015 * ar])
    C.soma("quadril_r", np.c_[-.2 * ar, onda(T, (1, -.6, .1)), onda(T, (1, .4, .2))])
    C.soma("sp1", np.c_[-.7 * ar, onda(T, (1, .4, .05)), z])
    C.soma("sp2", np.c_[-.6 * onda(T, (2, 1, -.28)), onda(T, (1, .3, .02)), z])
    C.soma("ombL", np.c_[z, -.8 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, .8 * onda(T, (2, 1, -.30)), z])
    olha = C.curva((1, 0), (52, 0), (72, 1), (112, 1), (134, 0), (T, 0))         # o forno fica do lado direito dela, como no `hit`
    C.soma("pesc", np.c_[z, z, -9 * olha])
    C.soma("cabeca", np.c_[2 * olha, 1.5 * olha, -17 * olha])
    for k, s, f in (("L", 1, .0), ("R", -1, .07)):
        C.soma("mao" + k, np.c_[s * .003 * onda(T, (2, 1, -.2 + f)), z, .005 * onda(T, (2, 1, -.33 + f)) + .003 * onda(T, (3, 1, f))])
    RE.maos_no_peito(c, C)
    M, rel = c.ciclo(C, vento=c.f.brisa(T))
    g, k = 3.0 * onda(T, (4, 1, .1)) + 1.4 * onda(T, (5, 1, .3)), c.m.cab["sec_carimbo"]
    M["sec_carimbo"] = M["sec_carimbo"] @ A.em_volta(A.eixo_ang((0, 1, 0), g), k)
    RE.guarda(c, C, M)
    return M, rel


def render(c):
    """`yield`: pousa a pá com cuidado, o disco primeiro, como se tivesse pão em cima; empurra-a para a frente e larga o cabo, que cai (baque no 41). Limpa as palmas no avental e abre-as."""
    T = 86
    c.idle()
    C = Canais(T, c.f.parado)
    fim = {k: v[0] for k, v in RE.laco(c)[0].items()}
    d = _pa_deitada(c)
    C.chaves("quadril", (1, None), (6, (.004, .012, -.022)), (15, (.020, .040, -.075)), (22, (.028, .056, -.115)), (28, (.034, .050, -.150)), (33, (.036, .044, -.165)), (38, (.030, .044, -.140)), (48, (.006, .012, -.030)), (56, fim["quadril"]), (T, fim["quadril"]))
    C.chaves("quadril_r", (1, None), (6, (1, 0, 2)), (15, (10, 0, 4)), (22, (17, 0, 5)), (28, (22, 0, 8)), (33, (23, 0, 11)), (38, (19, 0, 9)), (48, (4, 0, 2)), (57, fim["quadril_r"]), (T, fim["quadril_r"]))
    for n, g in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.0)):
        C.chaves(n, (1, None), (6, (-1 * g, 0, 0)), (15, (6 * g, 0, 1)), (22, (10 * g, 0, 2)), (28, (12 * g, 0, 5)), (33, (12.5 * g, 0, 8)), (38, (11 * g, 0, 6)), (48, (4 * g, 0, 1)), (60, fim[n]), (T, fim[n]))
    C.chaves("pesc", (1, None), (6, (2, 0, 5)), (15, (2, 0, 8)), (22, (0, 0, 6)), (33, (-4, 0, 3)), (40, (-8, 0, 0)), (48, (-6, 0, -1)), (60, fim["pesc"]), (T, fim["pesc"]))
    C.chaves("cabeca", (1, None), (6, (2, 0, 8)), (15, (2, 0, 12)), (22, (0, 0, 10)), (33, (-4, 0, 4)), (40, (-14, 0, -6)), (48, (-10, 0, -3)), (62, fim["cabeca"]), (T, fim["cabeca"]))
    C.chaves("ombL", (1, None), (15, (0, -2, -18)), (22, (0, -4, -20)), (34, (0, 2, -12)), (46, (0, 2, -14)), (58, (0, 0, -14)), (72, fim["ombL"]), (T, fim["ombL"]))
    C.chaves("ombR", (1, None), (15, (0, 2, 14)), (22, (0, 4, 18)), (33, (0, 5, 20)), (46, (0, 0, 14)), (58, (0, 0, 14)), (72, fim["ombR"]), (T, fim["ombR"]))
    C.chaves("segue", (1, 1), (5, 0), (T, 0))
    # a pá: o disco desce, pousa no 20, corre para a frente com ela a empurrar; larga no 33, o cabo cai no 41, quica e para no 46
    C.chaves("pegaR", (1, None), (3, None), (16, 240), (33, 180), (T, 180))
    C.chaves("pegaL", (1, None), (8, 740), (17, 520), (T, 520))
    C["soltaR"] = C.curva((1, 0), (2, 0), (5, 9), (13, 9), (16, 0), (32, 0), (34.5, 45), (T, 45))[:, None]
    C["soltaL"] = C.curva((1, 0), (2, 0), (5, 9), (13, 9), (16, 0), (22, 0), (25, 45), (T, 45))[:, None]
    e, L, R0 = A.nrm(np.array([*DEITA["eixo"], 0.])), (2050 - 0) / 1000, A.de_quat(d["arma_q"])
    q = np.arange(1, T + 1)
    p0, y0 = R0 @ pega(0)[0] + d["arma_p"], None
    pa(C, (1, None), (6, (-255, -205, 1005), (.80, -.58, -.10)), (13, (-190, -290, 930), (.77, -.565, -.30)), (20, (-110, -350, 810), (.716, -.537, -.4445)), (26, (-60, -385, 730), (.735, -.552, -.393)), (33, (-5, -430, 640), (.755, -.566, -.331)), (T, (-5, -430, 640), (.755, -.566, -.331)))
    # queda: do quadro 33 em diante o disco fica no chão e corre até o lugar; o pé do cabo cai em arco
    Rk, pk = A.de_quat(C["arma_q"]), C["arma_p"]
    t0 = 32
    S = A.slerp(np.broadcast_to(Rk[t0], (T, 3, 3)), np.broadcast_to(R0, (T, 3, 3)), C.curva((1, 0), (33, 0), (36, .16), (39, .62), (41, 1), (42.6, .975), (44, 1), (45, .994), (46, 1), (T, 1)))
    cab, ca2 = vez(Rk, pega(2050)[0]) + pk, R0 @ pega(2050)[0] + d["arma_p"]
    w = suave(33, 40, q)[:, None]
    ponta_ = np.where(q[:, None] < 33, cab, cab[t0] * (1 - w) + ca2 * w)
    R_ = np.where(q[:, None, None] < 33, Rk, S)
    C["arma_q"], C["arma_p"] = quat(R_), ponta_ - vez(R_, pega(2050)[0])
    c.arma_no_chao(C, 22, "pa")
    z = np.min([A.apl(A.afim(A.de_quat(C["arma_q"]), C["arma_p"]) @ np.linalg.inv(c.m.rest["sec_arma"]), m.V[m.verts("pa")])[..., 2].min(1) for m in (c.m, c.leve)], 0)
    C["arma_p"][:, 2] += A.gauss(A.envelope(np.maximum(-z, 0), 1, .8), .6)        # ao pousar, o disco não entra no chão
    # as mãos: limpa as palmas no avental, duas passadas, e abre-as
    C["livreL"] = C.curva((1, 0), (22, 0), (28, 1), (T, 1))[:, None]
    C["livreR"] = C.curva((1, 0), (33, 0), (39, 1), (T, 1))[:, None]
    C["mao_pesoL"], C["mao_pesoR"] = C.curva((1, 0), (26, 0), (36, 1), (T, 1))[:, None], C.curva((1, 0), (36, 0), (45, 1), (T, 1))[:, None]
    F = lambda k: tuple(fim[k])  # noqa: E731
    for k, s, a in (("L", 1, 0), ("R", -1, 1.5)):
        C.chaves("mao" + k, (1, (s * .24, -.60, .60)), (22 + 6 * a, (s * .20 + .10 * (1 - a / 1.5), -.56, .62)), (34 + 3 * a, (s * .24, -.44, .72)), (46 + a, (s * .115, -.250, 1.05)), (51 + a, (s * .135, -.268, .90)), (55 + a, (s * .120, -.262, 1.02)), (60 + a, (s * .140, -.270, .90)), (66 + a, (s * .235, -.35, .99)), (74 + a, F("mao" + k)), (T, F("mao" + k)))
        C.chaves("ded" + k, (1, (.1 * s, -.8, -.5)), (34 + 3 * a, (0, -.6, -.7)), (46 + a, (-.30 * s, -.10, -.95)), (61 + a, (-.12 * s, -.12, -.98)), (67 + a, (.2 * s, -.75, -.6)), (74 + a, F("ded" + k)), (T, F("ded" + k)))
        C.chaves("pal" + k, (1, (-.5 * s, .3, -.6)), (34 + 3 * a, (-.7 * s, .5, -.3)), (46 + a, (0, .97, -.1)), (61 + a, (0, .97, -.12)), (67 + a, (-.7 * s, .5, .5)), (74 + a, F("pal" + k)), (T, F("pal" + k)))
        C["mao_de" + k] = np.array(PLANA) + (np.array(ABERTA) - PLANA) * suave(62, 72, q)[:, None]
    RE.chega(c, C)
    M, rel = c.acao(C, humano=9, torce=50, entra=3, sai=-1, entra_panos=3, chao_pano=T, tetos=dict(sec_carimbo=40), saia=ANDA)
    r = fecha(c, M, rel, entra=3)
    avental_fora(c, M, (3, 8), custo=2.)
    RE.funde(c, M)
    return r


def carimbo_no_chao(c, M, rumo):
    """Giro do carimbo caído para o lado `rumo`: o cordel sobe ou desce o bastante para o disco pousar."""
    o, melhor = "sec_carimbo", None
    k, S = c.m.cab[o], M[P + "Spine2"][-1]
    piv = S[:3, :3] @ k + S[:3, 3]
    for g in np.arange(-30, 46, 1.):
        h = A.nrm(np.array([*(A.nrm(rumo)[:2] * math.cos(math.radians(g))), math.sin(math.radians(g))]))
        cima = A.nrm(np.array([0, 0, 1.]) - h * h[2])
        R = np.stack([np.cross(cima, -h), cima, -h], -1)
        z = []
        for m in (c.m, c.leve):
            v = m.V[m.verts("carimbo")] - k
            z.append(((v[v[:, 2] < -.20]) @ R.T)[:, 2].min() + piv[2])
        if melhor is None or abs(min(z) - .001) < melhor[0]:
            melhor = abs(min(z) - .001), R, g
    print(f"   carimbo no chão: cordel a {melhor[2]:.0f} graus, disco a {melhor[0] * 1000:.0f} mm")
    return melhor[1]


def morrer(c):
    """O cabo escorrega pelas mãos até bater no chão e ela se apoia nele; as mãos descem, um joelho e depois o outro; larga, a pá tomba para a frente; procura o carimbo, a mão direita vai ao chão e ela desce de frente."""
    T = 74
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (-.004, .036, -.046)), (8, (-.020, .018, -.075)), (11, (-.030, -.010, -.105)), (14, (-.020, -.070, -.250)), (17, (.000, -.120, -.390)), (20, (.004, -.125, -.396)), (23, (.008, -.120, -.402)), (27, (.004, -.070, -.420)), (32, (0, -.010, -.450)), (36, (0, -.030, -.440)), (40, (-.004, -.165, -.410)), (43, (-.006, -.320, -.430)), (46, (0, -.480, -.535)), (49, (.006, -.590, -.670)), (51.5, (.008, -.640, -.760)), (54, (.008, -.644, -.768)), (74, (.008, -.644, -.768)))
    C.chaves("quadril_r", (1, None), (4, (7, 0, -5)), (8, (8, 0, -9)), (11, (9, 0, -11)), (17, (7, 3, -10)), (23, (6, 0, -9)), (32, (6, 0, -3)), (36, (14, 0, 0)), (40, (32, 0, -2)), (43, (48, 0, -3)), (46, (66, -1, -3)), (49, (82, -2, -3)), (51.5, (90, -3, -3)), (54, (89, -3, -3)), (74, (89, -3, -3)))
    for k, a in (("sp0", 1.0), ("sp1", 1.1), ("sp2", 1.0)):
        C.chaves(k, (1, None), (4, (10 * a, 0, -1)), (8, (7 * a, 0, -3)), (11, (8 * a, 0, -4)), (17, (5 * a, 0, -4)), (19, (8 * a, 0, -4)), (23, (7 * a, 0, -4)), (25, (10 * a, 0, -3)), (32, (9 * a, 0, 0)), (37, (18 * a, 0, -1)), (41, (20 * a, 0, -2)), (44, (16 * a, 0, -2)), (48, (5 * a, 0, -1)), (52, (-2 * a, 0, 0)), (55, (-1 * a, 0, 0)), (74, (-1 * a, 0, 0)))
    C.chaves("pesc", (1, None), (4, (13, 0, 0)), (9, (4, 0, 2)), (17, (2, 0, 2)), (20, (10, 0, 0)), (26, (4, 0, 0)), (32, (14, 0, 0)), (38, (8, 0, -2)), (44, (-8, 0, -10)), (50, (-8, 0, -24)), (53, (-4, 0, -27)), (74, (-3, 0, -28)))
    C.chaves("cabeca", (1, None), (4, (10, 0, 0)), (9, (-6, 0, 4)), (17, (-4, 0, 4)), (20.5, (10, 0, 0)), (26, (0, 0, 0)), (32, (14, 0, 0)), (38, (4, 0, -4)), (44, (-14, 0, -16)), (50, (-12, 0, -42)), (53, (-6, 0, -46)), (74, (-5, 0, -47)))
    C.chaves("ombL", (1, None), (6, (0, 2, -16)), (12, (0, -4, -18)), (24, (0, -4, -18)), (32, (0, 2, -16)), (44, (0, 0, -12)), (54, (0, -4, -4)), (74, (0, -4, -4)))
    C.chaves("ombR", (1, None), (6, (0, 0, 2)), (12, (0, 4, 4)), (24, (0, 4, 4)), (33, (0, -4, 8)), (42, (0, 4, 20)), (54, (0, 2, 12)), (74, (0, 2, 12)))
    # pernas: o joelho direito cede no 17, o esquerdo no 23; os pés ficam para trás e deitam com o corpo
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C["pernaR"], C["pernaL"] = C.curva((1, 0), (11, 0), (16, 1), (T, 1))[:, None], C.curva((1, 0), (17, 0), (22, 1), (T, 1))[:, None]
    C.chaves("torR", (1, (xr, yr, .071)), (11, (xr, yr, .071)), (16, (-.170, .150, .118)), (19, (-.160, .185, .124)), (40, (-.160, .185, .120)), (52, (-.165, .185, .075)), (74, (-.165, .185, .072)))
    C.chaves("torL", (1, (xl, yl, .071)), (17, (xl, yl, .071)), (21, (.160, .070, .112)), (25, (.150, .170, .124)), (40, (.150, .170, .120)), (52, (.155, .170, .075)), (74, (.155, .170, .072)))
    C.chaves("rpeR", (1, (0, 0, -12)), (11, (0, 0, -12)), (16, (62, 0, -10)), (19, (106, 0, -6)), (22, (122, 0, 0)), (36, (122, 0, 0)), (54, (140, 0, 8)), (74, (140, 0, 8)))
    C.chaves("rpeL", (1, (0, 0, 12)), (17, (0, 0, 12)), (21, (54, 0, 8)), (24, (104, 0, 4)), (27.5, (122, 0, 0)), (36, (122, 0, 0)), (54, (140, 0, -8)), (74, (140, 0, -8)))
    C.chaves("jdR", (1, (-.30, -.95, 0)), (11, (-.30, -.95, 0)), (19, (-.18, -.90, -.4)), (32, (-.12, -.99, 0)), (74, (-.10, -.60, -.8)))
    C.chaves("jdL", (1, (.30, -.95, 0)), (17, (.30, -.95, 0)), (25, (.16, -.90, -.4)), (32, (.12, -.99, 0)), (74, (.10, -.60, -.8)))
    # a pá: o pé do cabo bate no 9 e fica; solta no 27, tomba para a frente e para fora, o disco bate no 36, para no 42
    b, ra = (-330, -430, 2), math.radians
    v = lambda g, a=11: (-math.sin(ra(a)) * math.sin(ra(g)), -math.cos(ra(a)) * math.sin(ra(g)), math.cos(ra(g)))  # noqa: E731
    f = lambda g, a=11: (math.sin(ra(a)) * math.cos(ra(g)), math.cos(ra(a)) * math.cos(ra(g)), math.sin(ra(g)))  # noqa: E731
    ponta(C, (1, None), (3, None), (6.5, (-470, -330, 330), (.42, -.25, .87), (-.3, .8, .4)), (9, b, (.17, -.06, .98), f(0)), (11, b, (.12, -.09, 1), f(0)), (17, b, (.09, -.10, 1), f(0)), (24, b, (.07, -.11, 1), f(0)), (27, b, (.01, -.18, 1), f(10)), (30, (-335, -430, 4), v(22), f(22)), (33, (-380, -330, 14), v(48), f(48)), (36, (-460, -160, 19), v(89.4), f(89.4)),
          (38, (-490, -110, 19), v(87.0), f(87.0)), (40, (-503, -84, 14), v(89.6), f(89.6)), (42, (-506, -78, 14), v(89.7), f(89.7)), (74, (-506, -78, 14), v(89.7), f(89.7)), s=0, vai=1)
    c.arma_no_chao(C, 37, "pa")
    C.chaves("pegaR", (1, None), (3, None), (8.5, 960), (12, 940), (17, 760), (23, 720), (27, 700), (74, 700))
    C.chaves("pegaL", (1, None), (3, None), (8.5, 1270), (12, 1240), (17, 1040), (23, 990), (27, 970), (74, 970))
    C["segue"] = C.curva((1, 1), (4, 0), (T, 0))[:, None]
    C["livreL"] = C.curva((1, 0), (25, 0), (30, 1), (74, 1))[:, None]
    C["livreR"] = C.curva((1, 0), (26, 0), (31, 1), (74, 1))[:, None]
    C["soltaL"] = C.curva((1, 0), (11, 0), (14, 12), (21, 8), (24.5, 0), (27, 50), (74, 50))[:, None]
    C["soltaR"] = C.curva((1, 0), (11, 0), (14, 12), (21, 8), (25.5, 0), (28, 50), (74, 50))[:, None]
    C["mao_pesoL"] = C.curva((1, 0), (26, 0), (32, 1), (74, 1))[:, None]
    C["mao_pesoR"] = C.curva((1, 0), (27, 0), (33, 1), (74, 1))[:, None]
    # direita: desce ao chão, segura e cede; esquerda: procura o carimbo, e ele fica junto do ombro
    C.chaves("maoR", (1, (-.270, -.450, .720)), (26, (-.270, -.450, .720)), (32, (-.250, -.520, .600)), (37, (-.220, -.640, .400)), (41, (-.262, -.805, .150)), (43.5, (-.275, -.850, .012)), (46.5, (-.282, -.872, .006)), (52, (-.430, -1.240, .010)), (56, (-.440, -1.260, .010)), (74, (-.440, -1.260, .010)))
    C.chaves("dedR", (1, (.3, -.8, -.2)), (32, (.1, -.9, -.5)), (38, (0, -.9, -.4)), (43, (-.15, -.99, 0)), (74, (-.30, -.95, 0)))
    C.chaves("palR", (1, (0, .6, -.6)), (32, (.2, .3, -.9)), (43, (0, 0, -1)), (74, (0, 0, -1)))
    C.chaves("maoL", (1, (-.220, -.450, .980)), (25, (-.220, -.450, .980)), (30, (-.020, -.460, .900)), (34, (.075, -.455, .790)), (38, (.075, -.620, .610)), (41, (.150, -.780, .450)), (45, (.330, -.960, .280)), (49, (.400, -1.080, .060)), (52, (.410, -1.110, .020)), (74, (.410, -1.115, .016)))
    C.chaves("dedL", (1, (-.3, -.9, .1)), (30, (-.7, -.5, .3)), (35, (-.86, -.2, .45)), (39, (-.8, -.4, .2)), (45, (-.1, -1, -.2)), (52, (.10, -.99, 0)), (74, (.10, -.99, 0)))
    C.chaves("palL", (1, (-.6, .6, -.3)), (30, (-.4, .8, -.2)), (35, (0, 1, 0)), (39, (0, .8, -.5)), (45, (0, 0, -1)), (74, (0, 0, -1)))
    g, h = C.curva((1, 0), (38, 0), (43, 1), (47, 1), (54, 0), (74, 0))[:, None], C.curva((1, 0), (30, 0), (34, 1), (38, 1), (44, 0), (74, 0))[:, None]
    C["mao_deR"] = np.array(SOLTA) * (1 - g) + np.array(PLANA) * g
    C["mao_deL"] = np.array(SOLTA) * (1 - h) + np.array(FECHADA) * h
    c.assentar(C, CORPO, 14, colar=52)
    joelhos = {"R": (17, 74, (-.130, -.215, .062), (-.03, 1), .118), "L": (23, 74, (.130, -.225, .062), (.03, 1), .118)}
    D = copy.deepcopy(C)
    c.fixar_joelhos(D, joelhos, entra=5, sai=1)
    q = np.arange(1, T + 1)                                                      # a bacia vai chegando ao lugar que o segundo joelho pede; sem isto saltava 6 cm no 21
    C["quadril"] = C["quadril"] + (D["quadril"] - C["quadril"])[22] * (suave(11, 23, q) * (q < 23))[:, None]
    c.fixar_joelhos(C, joelhos, entra=5, sai=1)
    C["quadril"][19:22] = [C["quadril"][18] * (1 - suave(18, 22, x)) + C["quadril"][22] * suave(18, 22, x) for x in (19, 20, 21)]
    pouso.deita(C, 44, 54, FIM, cabeca=3)
    q = np.arange(T)
    pe = {k: C[k].copy() for k in ("torL", "torR")}
    c.assentar(C, CORPO, 44, colar=54)
    for k, v in pe.items():
        C[k] = np.where(q[:, None] < 43, v, C[k])                                # até a queda nada muda: a saia chega ao tombo dobrada do mesmo modo
    C["quadril"] = C["quadril"] - np.c_[np.zeros((T, 2)), .013 * suave(48, 56, q + 1)]    # o pano e a carne cedem: sem isto ela fica 1 cm no ar
    chao = dict(pal=(0, 0, -1), vira=5, pulso=.022)
    C.solto = {
        "Left": AR.Solto((46, 52), [                                             # passa do carimbo e cai dobrado ao lado da cabeça
            (52, dict(U=(.75, -.60, .10), dobra=50, mao=(.42, -1.33, .070), cot_em=(.44, -1.09, .11), ded=(-.05, -.99, .1), **chao)),
            (56, dict(U=(.9, -.2, .2), dobra=75, mao=(.44, -1.38, .045), cot_em=(.46, -1.12, .070), ded=(-.1, -.99, 0), **chao)),
            (61, dict(U=(.9, -.2, .2), dobra=75, mao=(.44, -1.38, .042), cot_em=(.46, -1.12, .068), ded=(-.1, -.99, 0), **chao)), (74, None)]),
        "Right": AR.Solto((44, 48), [                                            # apoiou, cede: a mão corre no chão, o cotovelo abre para fora e pousa
            (48, dict(U=(-.85, -.45, -.1), dobra=95, prona=10, flete=-45, mao=(-.345, -.98, .090), ded=(-.05, -.98, .15), pal=(0, 0, -1), vira=1, pulso=.050)),
            (51, dict(segue=True, mao=(-.41, -1.12, .085), cot_em=(-.42, -.88, .19), ded=(-.2, -.95, .1), pal=(0, 0, -1), vira=1, pulso=.040)),
            (57, dict(U=(-.9, -.1, .1), dobra=60, mao=(-.48, -1.26, .055), cot_em=(-.385, -1.01, .068), ded=(-.5, -.85, 0), **chao)),
            (62, dict(segue=True, manso=.6, mao=(-.48, -1.26, .042), cot_em=(-.385, -1.01, .055), ded=(-.5, -.85, 0), **chao)), (74, None)])}
    m = suave(50, 57, q + 1)[:, None]                                            # no chão a mão fica mole
    for l in "LR":
        C["mao_de" + l] = C["mao_de" + l] * (1 - m) + np.array(MOLE) * m
    M, rel = c.acao(C, entra=3, sai=-1, humano=6, chao=.040, chao_pano=10, quieto=62, tetos=dict(sec_lenco=40, sec_saia_F1=80, sec_saia_T1=60, sec_saia_E1=40, sec_saia_D1=40), lat=(-60, 90), largo="LR", solto=np.array([110., 14, 80]), saia=dict(
        mole=suave(40, 56, q), lado=36, freia=56, veste=suave(12, 20, q), k=dict(toca=100000., chao=160000., lim_d=.20, lim_e=(-1., .6), desl=50., escala_armado=.5)))
    # o carimbo vai com a mão esquerda: escapa de baixo do peito e fica no chão, de costas para cima, entre o rosto e a mão
    Rt = carimbo_no_chao(c, M, np.array([.87, -.50, 0]))
    k, w = c.m.cab["sec_carimbo"], suave(40, 52, q + 1)
    p = vez(M[P + "Spine2"][:, :3, :3], np.broadcast_to(k, (T, 3))) + M[P + "Spine2"][:, :3, 3]
    R = A.slerp(M["sec_carimbo"][:, :3, :3], np.broadcast_to(Rt, (T, 3, 3)), w)
    M["sec_carimbo"] = A.afim(R, p - vez(R, np.broadcast_to(k, (T, 3))))
    r = fecha(c, M, rel, entra=3, solta=1 - suave(30, 40, q))
    avental_fora(c, M, (13, 19), (30, 42), folga=.004, custo=1.5)
    no_chao(c, M)
    lenco_cai(c, M, lado=14., junta=.62)
    return r


# Na leve, a fileira do meio do avesso do avental: (x, y, z em 0,01 mm, no descanso) -> pesos da face de fora 40 mm mais abaixo
AVESSO_LEVE = [((-19698, -12057, 71985), {"mixamorig:RightUpLeg": .642, "sec_avental": .192, "sec_saia_F1": .152, "mixamorig:Hips": .014}),
               ((-11070, -16241, 71973), {"mixamorig:RightUpLeg": .685, "sec_avental": .179, "sec_saia_F1": .113, "mixamorig:Hips": .023}),
               ((-3925, -16856, 72230), {"mixamorig:RightUpLeg": .642, "sec_avental": .170, "sec_saia_F1": .111, "mixamorig:LeftUpLeg": .077}),
               ((2181, -19876, 72436), {"mixamorig:RightUpLeg": .412, "mixamorig:LeftUpLeg": .305, "sec_avental": .170, "sec_saia_F1": .113}),
               ((9181, -15999, 72262), {"mixamorig:LeftUpLeg": .700, "sec_avental": .166, "sec_saia_F1": .108, "mixamorig:Hips": .026}),
               ((19938, -12100, 71438), {"mixamorig:LeftUpLeg": .634, "sec_avental": .210, "sec_saia_F1": .146, "sec_saia_E1": .010})]


def avesso_na_dobra(ob, versao, fx):
    """Na leve o avesso do avental tem poucas fileiras e, na corrida, corta por fora a dobra debaixo do joelho. A fileira do meio passa a andar com a dobra; `acerto_casca.json` depois a desce até lá."""
    if versao != "leve":
        return
    from mathutils import Vector
    vs, n = ob.data.vertices, 0
    for p, pesos in AVESSO_LEVE:
        p = Vector(p) * 1e-5
        for i in [v.index for v in vs if (v.co - p).length < 5e-5]:
            for g in ob.vertex_groups:
                g.remove([i])
            for o, w in pesos.items():
                ob.vertex_groups[o].add([i], w, "REPLACE")
            n += 1
    if n < len(AVESSO_LEVE):
        raise ValueError("avesso_na_dobra: a malha mudou, refaça AVESSO_LEVE")
    print(f"[maria-afonso] avesso na dobra: {n} vértices")


FICHA = A.Ficha(
    montado=montado,
    slug="maria-afonso", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=PE.RAIO_CABO, minimo=PZ.MINIMO, pega=pega, prona=.5, parado=PARADO, vel=VEL,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": varrer, "hit": apanhar, "alert": avistar, "death": morrer, "work-loop": fornear, "attack_2": rodar, "yield": render, "yield-loop": rendida},
    saia=dict(cima=[f"sec_saia_{k}1" for k in "FTED"], baixo=[f"sec_saia_{k}2" for k in "FTED"], pano=["vestido_saia", "avental_saia"], toca=["vestido_saia", "avental_saia"], junto={"sec_avental": "sec_saia_F1"},
              pernas=["meia_E", "meia_D", "sapato_E", "sapato_D"], coxa=.095, joelho=.066, quadril=.115, folga=.012),
    obst={"Head": ("cabeca", "lenco"), "Spine2": ("vestido_corpo", "avental_peito", "carimbo"), "Spine1": ("vestido_corpo", "avental_peito"), "Hips": ("vestido_corpo", "avental_saia", "avental_tira")}, obst_alto={"Spine2": ("vestido_corpo",), "Spine1": ("vestido_corpo",)},
    r_alto=.060, r_ante=.046, r_mao=.042, polegares={"Right": "fecha", "Left": "fecha"},
    op={"Right": dict(torce=60, dobra=36, lat=(4, 62), humano=4), "Left": dict(torce=60, dobra=36, lat=(4, 60), humano=4)},
    grupos=lambda: [
        A.Grupo([A.Painel(f"sec_saia_{k}1", PZ.EIXOS[f"sec_saia_{k}1"], PZ.TETO[f"sec_saia_{k}1"], w=9.0, lado=5, coxa=x, copia=.5) for k, x in (("F", None), ("T", None), ("E", "Left"), ("D", "Right"))], ["vestido_saia", "avental_saia"], ["meia_E", "meia_D"], .003),
        A.Grupo([A.Painel(f"sec_saia_{k}2", PZ.EIXOS[f"sec_saia_{k}2"], PZ.TETO[f"sec_saia_{k}2"], w=8.0, lado=6, volta=True) for k in "FTED"], ["vestido_saia"], ["meia_E", "meia_D"], .008, alav=.06),
        A.Grupo([A.Painel("sec_avental", (0, -1), 25, w=8.0, z=.34, lado=4)], ["avental_saia"], ["vestido_saia"], .006, alav=.05, minimo_w=.3),
        A.Grupo([A.Painel("sec_lenco", (0, 1), 45, w=10.0, z=.26, lado=22)], ["lenco_pontas"], ["vestido_corpo", "vestido_gola", "camisa_gola"], .004, alav=.03, minimo_w=.5),
        A.Grupo([A.Painel("sec_carimbo", (0, -1), 40, w=7.5, z=.45, lado=9)], ["carimbo"], ["avental_peito", "vestido_corpo"], .004, alav=.08, minimo_w=.5)],
    brisa=lambda T: np.c_[onda(T, (1, .4, .1), (3, .25, .4)), onda(T, (1, .35, 0), (2, .25, .2)), np.zeros(T)],
    sem_mao=lambda n, T: _livre(n, T), casca_teto=.006, acerto_malha=avesso_na_dobra,
    quadro={"attack": (3.2, (.15, -.55, 1.02)), "attack_2": (4.3, (-.10, -.60, 1.00)), "yield": (3.6, (.35, -.75, .80)), "yield-loop": (3.6, (.35, -.75, .80)), "work-loop": (3.2, (.25, -.75, .80)), "death": (3.3, (-.25, -.75, .75)), "idle-loop": (2.6, (.2, -.2, .87)), "hit": (2.6, (.2, -.2, .87)), "alert": (3.2, (.0, -.55, .90))},
    poses_rig=[("idle-loop", 1), ("walk-loop", 6), ("run-loop", 5), ("attack", 10), ("attack", 13), ("attack", 17), ("alert", 12), ("death", 74)],
    medir=dict(apoios=dict(pe_D=(["sapato_D"], ["RightFoot", "RightToeBase"], 1, 10), pe_E=(["sapato_E"], ["LeftFoot", "LeftToeBase"], 1, 16)),
               arma=["pa"], pano=["vestido_saia", "saia_avesso", "saia_de_baixo", "avental_saia", "avental_avesso", "lenco_pontas", "carimbo", "forro"], mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               corpo_todo=["cabeca", "lenco", "lenco_pontas", "lenco_no", "mao_E", "mao_D", "manga_E", "manga_D", "rolo_E", "rolo_D", "vestido_corpo", "vestido_gola", "vestido_saia", "avental_saia", "avental_peito", "avental_tira", "saia_de_baixo", "meia_E", "meia_D", "sapato_E", "sapato_D", "carimbo"],
               pares={"braco_avental": (["mao_E", "mao_D"], ["avental_saia", "avental_peito"]), "saia_avental": (["vestido_saia"], ["avental_saia"]), "carimbo_peito": (["carimbo"], ["avental_peito"])},
               cobre={"perna_saia": (["meia_E", "meia_D"], ["vestido_saia"])}))


def _livre(n, T):
    q, z = np.arange(1, T + 1), np.zeros(T)
    if n == "yield-loop":
        return {"Left": z + 1, "Right": z + 1}
    if n == "yield":
        return {"Left": (q > 22) * 1.0, "Right": (q > 32) * 1.0}
    if n == "death":
        return {"Left": (q > 25) * 1.0, "Right": (q > 25) * 1.0}
    return {"Left": z, "Right": z}


if __name__ == "__main__":
    A.principal(FICHA, sys.argv[1:])
