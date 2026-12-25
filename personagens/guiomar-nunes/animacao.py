"""Animações da Guiomar (setor Animador): nove ações a 30 fps, iguais nas duas versões. Código comum em
../camponeses/comum/animacao.py.

    python3 personagens/guiomar-nunes/animacao.py base TRAB                    # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py casca TRAB                                                # malha nova: refaz acerto_casca.json (ver animacao.md, Regerar)
    ... animacao.py bracos TRAB [ação ...]                                     # ombro, cotovelo e punho dentro do alcance humano
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão
"""
import math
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
from comum import animacao as A, articulado as AR, pendurado as PD, pouso, rendicao as RE, saia_perna as SP  # noqa: E402
from comum.animacao import P, Canais, onda, passada, quat, suave, tr, vez  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402


def pega(s):
    """Ponto do eixo do cabo do cutelo a s mm do fim, no referencial dele (m). A mão não corre: fica em 65."""
    s = np.atleast_1d(s).astype(float)
    return np.c_[np.zeros((len(s), 2)), (s - 65) / 1000]


def dedos(d, polegar=(0, 0, 0)):
    """Postura solta da mão: três dobras por dedo e o polegar."""
    return [x for n in A.Corpo.NOMES for x in d[n]] + list(polegar)


SOLTA = dedos({"Index": (14, 22, 12), "Middle": (18, 24, 12), "Ring": (22, 26, 12), "Pinky": (26, 26, 12)}, (4, -4, 6))
BEIRA = dedos({"Index": (34, 38, 18), "Middle": (36, 40, 18), "Ring": (36, 40, 18), "Pinky": (34, 38, 16)}, (8, 0, 6))     # dedos por cima da borda da tampa
PARADO = dict(quadril=(0, 0, -.001), sp0=(-.67, 0, 0), sp1=(-.67, 0, 0), sp2=(-.67, 0, 0), pesc=(-1, 0, 0), cabeca=(-3, 0, 0),
              peL=(.130, -.030), peR=(-.130, -.015), girL=10, girR=10, pegaL=65, pegaR=65, livreL=1, mao_pesoL=1, mao_deR=SOLTA,
              tam_w=0, tam_p=(0, 0, 0), tam_q=(1, 0, 0, 0))
VEL = {"walk-loop": .70, "run-loop": 1.90}
ANDA = dict(ar=.945, k=dict(atrito=15., amassa=40., toca=120000.))              # burel pesado; a barra está no limite do chão e não pode colar nele


# ==========================================================================
# Cutelo na direita, tampa na esquerda
# ==========================================================================
def base_extra(c):
    """Dedos da esquerda na pega da tampa, como a pose do Modelador os fecha."""
    _, r = PZ.parada(c)
    return {"tam_ded": np.array([x for n in A.Corpo.NOMES for x in r["Left_dedos"][n][:3]] + list(r["Left_dedos"]["Thumb"][:3]), float)}


def montado(c, M, C):
    """A tampa vai com a mão esquerda; solta, com as chaves `tam_p`, `tam_q` (peso `tam_w`)."""
    if hasattr(C, "solto"):                                                      # no fim da queda os braços vão pelas juntas
        AR.aplicar(c, M, C)
    o, h, R = "sec_tampa", P + "LeftHand", c.m.rest
    M[o] = M[h] @ (np.linalg.inv(c.parada[h]) @ c.parada[o])
    w = C["tam_w"][:, 0]
    if w.any():
        T0, T1 = M[o] @ R[o], A.afim(A.de_quat(C["tam_q"]), C["tam_p"])
        T = A.afim(A.slerp(T0[:, :3, :3], T1[:, :3, :3], w), T0[:, :3, 3] * (1 - w[:, None]) + T1[:, :3, 3] * w[:, None])
        M[o] = T @ np.linalg.inv(R[o])


def nova(c, T):
    C = Canais(T, c.f.parado)
    C["mao_deL"] = np.tile(c.base["tam_ded"], (T, 1))
    C.padrao["mao_deL"] = c.base["tam_ded"].copy()
    return C


def _eixos(z, fora):
    """Rotação do prop: +Z ao longo de z, -Y para `fora` (fio do cutelo, face de fora da tampa)."""
    z = A.nrm(np.array(z, float))
    y = -np.array(fora, float)
    y = A.nrm(y - z * (y @ z))
    return np.stack([np.cross(y, z), y, z], -1)


def _seq(C, cq, cp, ks):
    """Poses-chave de um prop solto: (quadro, posição mm, eixo +Z, para onde olha -Y). None = parado."""
    pq, pp = C.padrao[cq], C.padrao[cp]
    qs, ps, ant = [], [], pq
    for k in ks:
        q, p = (pq, pp) if k[1] is None else (quat(_eixos(k[2], k[3])[None])[0], np.array(k[1], float) / 1000)
        ant = -q if q @ ant < 0 else q
        qs.append((k[0], ant)), ps.append((k[0], p))
    C.chaves(cq, *qs), C.chaves(cp, *ps)


def cutelo(C, *ks):
    """(quadro, palma, do cabo para a ponta, para onde corta o fio), mm no mundo."""
    _seq(C, "arma_q", "arma_p", ks)


ALTO = (-55, 84, 218)


def _mao_da_tampa(c, R):
    par = (c.parada["sec_tampa"][0] @ c.m.rest["sec_tampa"])[:3, :3]
    H = R @ par.T @ c.parada[P + "LeftHand"][0][:3, :3]
    return H[:, 0], -H[:, 2]


def tampa(c, C, *ks):
    """(quadro, palma, para onde olha a face de fora, do centro para o batoque), mm no mundo. None = parado."""
    f = {"mao": [], "ded": [], "pal": []}
    for k in ks:
        v = (None,) * 3
        if k[1] is not None:
            n = A.nrm(np.array(k[2], float))
            z = np.array(k[3] if len(k) > 3 else ALTO, float)
            v = (np.array(k[1], float) / 1000, *_mao_da_tampa(c, _eixos(z - n * (z @ n), n)))
        for n, x in zip(f, v):
            f[n].append((k[0], x))
    for n in f:
        C.chaves(n + "L", *f[n])


# ==========================================================================
# O que pende: molho de chaves e queda do véu
# ==========================================================================
CHAVES = A.Painel("sec_chaves", (0, -1), 45, w=7.0, z=.16, lado=16)
VEU = A.Painel("sec_veu", (0, 1), 30, w=8.5, z=.34, lado=10)


def _abre(c, M, p, peca, folga, passo=2.0):
    """(T,) menor ângulo em que a peça que pende fica `folga` por fora da saia já resolvida, nas duas versões."""
    T, gs = len(M[P + "Hips"]), np.arange(0, p.teto + .1, passo)
    piv, ang = c.m.cab[p.osso], np.zeros(T)
    G = A.em_volta(p.giro(gs, np.zeros(len(gs))), piv)
    for m in (c.m, c.leve):
        v = m.V[m.verts(peca)]
        v = v[v[:, 2] < piv[2] - .06]
        v = v[:: max(1, len(v) // 50)]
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


def _costas(c, M):
    """Referencial em que a queda do véu descansa: o pivô vai com o pescoço, a direção com as costas."""
    k = c.m.cab["sec_veu"]
    R = M[P + "Spine2"][:, :3, :3]
    p = A.apl(M[P + "Neck"], k)[:, 0]
    return A.afim(R, p - vez(R, np.broadcast_to(k, p.shape)))


def fecha(c, M, rel=None, ciclo=False, sai=0, entra=4, vento=None, puxa=None, veu_lado=None, presas=None):
    """Depois da saia: chaves e véu. Fora de ciclo, saem do idle-loop e voltam a ele. `puxa` (T, 2): graus somados às chaves (para fora, de lado). `presas` (T,): 1 = a mão espalmada segura as chaves."""
    T = len(M[P + "Hips"])
    if "SEM_PANO" in os.environ:
        M["sec_veu"] = _costas(c, M)
        return M, rel
    q = np.arange(T)
    w = np.ones(T) if ciclo else suave(0, entra, q) * (1 - suave(T - 1 - sai, T - 1, q) if sai else 1)
    if ciclo and not hasattr(c, "pend"):
        c.pend = {}
    vol = {}
    for p in (CHAVES, VEU):
        o, N = p.osso, dict(M)
        N[P + "Neck"] = _costas(c, M)
        piso = A.envelope(_abre(c, M, p, "chaves", .004), 1, 1.0, ciclo) if p is CHAVES else np.zeros(T)
        ini = None
        if not ciclo:
            a, b = c.pend[o]
            n = len(a) - 1
            ini = (a[0], b[0], (a[1] - a[0]) * 30, (b[1] - b[0]) * 30)
            j = np.where(q < T / 2, q % n, (q - (T - 1)) % n)
        th, fi = A.pendulo(c.m, N, p, piso, ciclo, vento, ini=ini)
        th, fi = np.maximum(A.gauss(th, .6, ciclo), piso), A.gauss(fi, .6, ciclo)
        if puxa is not None and p is CHAVES:
            th, fi = np.maximum(th + puxa[:, 0], piso), fi + puxa[:, 1]
        if presas is not None and p is CHAVES:
            th, fi = np.maximum(th * (1 - presas) + PRESAS[0] * presas, piso), fi * (1 - presas) + PRESAS[1] * presas
        if veu_lado is not None and p is VEU:
            fi = fi + veu_lado
        if not ciclo:
            th, fi = th * w + a[j] * (1 - w), fi * w + b[j] * (1 - w)
        else:
            c.pend.setdefault(o, (th, fi))
        M[o] = N[c.m.pai[o]] @ A.em_volta(p.giro(th, fi), c.m.cab[o])
        vol[o[4:]] = (round(float(th.min()), 1), round(float(th.max()), 1), round(float(abs(fi).max()), 1))
    print("   pende (menor, maior, lado):", vol)
    return M, rel


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """Quase imóvel: ela é a porta. Respira fundo e a tampa sobe com o peito; no 50 a cabeça vai para a direita, escuta e volta; o cutelo gira uma vez no punho."""
    T = 109
    C = nova(c, T)
    z, ar = np.zeros(T), onda(T, (2, 1, -.22))
    C.soma("quadril", np.c_[onda(T, (1, .008, .05)), onda(T, (1, .004, .2)), -.003 - .003 * onda(T, (2, 1, .25))])
    C.soma("quadril_r", np.c_[-.3 * ar, onda(T, (1, -.7, .05)), onda(T, (1, .5, .1))])
    C.soma("sp0", np.c_[-.5 * ar, onda(T, (1, .4, .02)), z])
    C.soma("sp1", np.c_[-1.2 * onda(T, (2, 1, -.25)), onda(T, (1, .3, 0)), z])
    C.soma("sp2", np.c_[-1.0 * onda(T, (2, 1, -.28)), z, onda(T, (1, -.4, .05))])
    C.soma("ombL", np.c_[z, -1.1 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, 1.1 * onda(T, (2, 1, -.30)), z])
    olha = C.curva((1, 0), (46, 0), (57, 1), (75, 1), (90, 0), (109, 0))
    C.soma("pesc", np.c_[.9 * onda(T, (2, 1, -.32)), z, -10 * olha])
    C.soma("cabeca", np.c_[.6 * onda(T, (2, 1, -.36)) - 2 * olha, 2 * olha, -17 * olha])
    C["maoL"] = C["maoL"] + np.c_[z, onda(T, (2, .002, -.2)), onda(T, (2, .004, -.24))]
    R0 = A.de_quat(C.padrao["arma_q"])
    g = 10 * (C.curva((1, 0), (60, 0), (66, 1), (72, 1), (81, 0), (109, 0)))
    C["arma_q"] = quat(A.eixo_ang(R0[:, 2], g) @ A.eixo_ang(np.cross(R0[:, 2], [0, 0, 1.]), 1.0 * onda(T, (2, 1, -.24))) @ R0)
    C["arma_p"] = C["arma_p"] + np.c_[z, z, onda(T, (2, .004, -.26))]
    return C


def andar(c):
    """Desliza: passo curto, pé rente ao chão, cabeça nivelada; só as chaves e a barra dizem que ela anda."""
    T = 27
    C, v = nova(c, T), VEL["walk-loop"]
    passada(C, "R", 0, v, .64, -.020, -.115, .030, 5, -15, -17, fora=9, abre=.012)
    passada(C, "L", .5, v, .64, -.020, .115, .030, 5, -15, -17, fora=9, abre=.012)
    f = np.arange(T) / (T - 1)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.016 * k(1, .30), .002 * k(2, .1), -.022 - .005 * k(2, .13)]
    C["quadril_r"] = np.c_[1 + .5 * k(2, .16), 2.4 * k(1, .27), 4.0 * k(1, .02)]
    C["sp0"] = np.c_[.3 + .5 * k(2, .20), -1.2 * k(1, .28), -2.2 * k(1, .05)]
    C["sp1"] = np.c_[.3 + .7 * k(2, .24), -1.0 * k(1, .30), -2.6 * k(1, .08)]
    C["sp2"] = np.c_[.3 + .7 * k(2, .28), -.4 * k(1, .32), -2.0 * k(1, .11)]
    C["pesc"] = np.c_[-2 - .7 * k(2, .30), .4 * k(1, .34), 1.5 * k(1, .13)]
    C["cabeca"] = np.c_[-4 - .8 * k(2, .36), .4 * k(1, .38), 1.4 * k(1, .16)]
    C["maoL"] = C["maoL"] + np.c_[0 * f, 0 * f, .006 * k(2, .28)]
    R0 = A.de_quat(C.padrao["arma_q"])
    C["arma_p"] = C["arma_p"] + np.c_[.006 * k(1, .20), .016 * k(1, .06), -.007 * k(2, .26)]
    C["arma_q"] = quat(A.eixo_ang(np.cross(R0[:, 2], [0, 0, 1.]), -2.5 * k(2, .30)) @ R0)
    ve = np.tile([0, .7, 0.], (T, 1))
    return fecha(c, *c.ciclo(C, vento=ve, saia=ANDA), ciclo=True, vento=ve)


def correr(c):
    """Passo miúdo e depressa: a tampa colada ao peito, o cutelo baixo e longe da saia; o véu voa atrás."""
    T = 17
    C, v = nova(c, T), VEL["run-loop"]
    passada(C, "R", 0, v, .43, -.030, -.110, .052, 6, -24, -36, fora=8, abre=.014)
    passada(C, "L", .5, v, .43, -.030, .110, .052, 6, -24, -36, fora=8, abre=.014)
    f = np.arange(T) / (T - 1)
    z = 0 * f
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.016 * k(1, .20), -.012 + .006 * k(2, .1), -.046 - .013 * k(2, .16)]
    C["quadril_r"] = np.c_[4 + 1.2 * k(2, .18), 2.8 * k(1, .18), 6 * k(1, .02)]
    C["sp0"] = np.c_[2.6 + 1.2 * k(2, .24), -1.4 * k(1, .20), -3.2 * k(1, .05)]
    C["sp1"] = np.c_[2.8 + 1.5 * k(2, .30), -1.2 * k(1, .23), -3.8 * k(1, .09)]
    C["sp2"] = np.c_[2.6 + 1.3 * k(2, .36), -.6 * k(1, .26), -3.0 * k(1, .13)]
    C["pesc"] = np.c_[-4 - 1.4 * k(2, .36), .6 * k(1, .3), 2.4 * k(1, .14)]
    C["cabeca"] = np.c_[-7 - 1.5 * k(2, .42), .6 * k(1, .34), 2.2 * k(1, .18)]
    C["segue"] = np.zeros((T, 1))
    a = C.curva((1, 0), (T, 0))
    tampa(c, C, (1, (190, -350, 1005), (.42, -.84, .34)), (T, (190, -350, 1005), (.42, -.84, .34)))
    C["maoL"] = C["maoL"] + np.c_[-.010 * k(1, .10), -.012 * k(1, .10), .016 * k(2, .30) + a]
    b = k(1, .08)
    cutelo(C, (1, (-318, -205, 905), (-.10, -.90, .02), (-.70, 0, -.70)), (T, (-318, -205, 905), (-.10, -.90, .02), (-.70, 0, -.70)))
    C["arma_p"] = C["arma_p"] + np.c_[-.006 * b, .050 * b, .016 * k(2, .32) - .008 * b]
    C["arma_q"] = quat(A.eixo_ang((1, 0, 0), 7 * k(1, .16) + 3 * k(2, .40)) @ A.de_quat(C["arma_q"]))
    ve = np.tile([0, 3.0, 0.], (T, 1))
    return fecha(c, *c.ciclo(C, vento=ve, saia=ANDA), ciclo=True, vento=ve)


def cortar(c):
    """A porta bate e a tranca cai: investe com o corpo todo atrás da tampa, abre-a para a esquerda e o cutelo desce por cima dela, no pescoço de quem está na frente; puxa a lâmina e fecha a tampa outra vez."""
    T = 44
    C = nova(c, T)
    x, y = PARADO["peL"]
    C.chaves("quadril", (1, None), (4, (-.014, .034, -.026)), (6.6, (-.018, .042, -.036)), (8.8, (.004, -.175, -.060)), (10.5, (.008, -.225, -.064)), (14, (.012, -.250, -.066)), (16.5, (.016, -.262, -.082)), (20, (.016, -.258, -.078)), (28, (.004, -.120, -.044)), (35, (0, -.014, -.012)), (39, None), (44, None))
    C.chaves("quadril_r", (1, None), (4, (-2, 0, -9)), (6.6, (-2, 0, -13)), (8.8, (6, 0, -11)), (10.5, (6, 0, -8)), (12.4, (6, 0, 2)), (14, (8, 0, 13)), (16.5, (9, 0, 20)), (20, (8, 0, 20)), (28, (3, 0, 8)), (36, None), (44, None))
    for n, g, w in (("sp0", 1.0, .8), ("sp1", 1.0, 1.0), ("sp2", 1.0, 1.1)):
        C.chaves(n, (1, None), (4, (-1.5 * g, 0, -5 * w)), (6.6, (-2.5 * g, 0, -7.5 * w)), (8.8, (5 * g, 0, -6 * w)), (10.5, (3.5 * g, 0, -5 * w)), (12.4, (2.5 * g, 0, 1 * w)), (14, (6 * g, 0, 7 * w)), (16.6, (8 * g, 0, 10.5 * w)), (20.4, (7.5 * g, 0, 10.5 * w)), (28.5, (2.5 * g, 0, 4 * w)), (37, None), (44, None))
    # os olhos não saem do inimigo: pescoço e cabeça desfazem o giro do corpo
    C.chaves("pesc", (1, None), (4, (0, 0, 9)), (6.6, (2, 0, 14)), (8.8, (-7, 0, 11)), (10.5, (-6, 0, 9)), (12.6, (-6, 0, 0)), (14.2, (-9, 0, -13)), (16.8, (-10, 0, -20)), (20, (-10, 0, -20)), (28, (-4, 0, -8)), (38, None), (44, None))
    C.chaves("cabeca", (1, None), (4, (-2, 0, 11)), (6.6, (0, 0, 17)), (8.8, (-14, 0, 13)), (10.5, (-13, 0, 11)), (12.6, (-13, 0, 0)), (14.2, (-18, 0, -16)), (16.8, (-20, 0, -26)), (20, (-19, 0, -26)), (28, (-9, 0, -10)), (38, None), (44, None))
    C.chaves("ombL", (1, None), (6.6, (0, -2, 4)), (8.8, (0, -4, -16)), (10.5, (0, -4, -16)), (14, (0, 0, 4)), (20, (0, 0, 4)), (30, (0, 0, -3)), (38, None), (44, None))
    C.chaves("ombR", (1, None), (4.5, (0, 9, -8)), (6.6, (0, 14, -12)), (9.5, (0, 16, -10)), (12.2, (0, 14, 8)), (14, (0, 8, 18)), (16.5, (0, 2, 20)), (20, (0, 2, 19)), (30, (0, 0, 6)), (38, None), (44, None))
    # o pé esquerdo entra com a tampa e volta depois do corte; o direito gira na ponta e empurra
    C.chaves("peL", (1, None), (5.4, None), (8.8, (x - .005, y - .285)), (23, (x - .005, y - .285)), (29.5, None), (44, None))
    C.chaves("altL", (1, 0), (5.4, 0), (7.1, .046), (8.8, 0), (23, 0), (26.2, .034), (29.5, 0), (44, 0))
    C.chaves("incL", (1, 0), (5, 0), (6.6, -10), (8.4, 11), (10, 0), (22.5, 0), (25, 9), (28.6, -7), (30.5, 0), (44, 0))
    C.chaves("incR", (1, 0), (6.6, 0), (9, -20), (14, -27), (19, -27), (27, 0), (44, 0))
    C.chaves("segue", (1, 1), (4, 0), (34, 0), (44, 1))
    porta = (-60, 12, 200)
    tampa(c, C, (1, None), (4, (150, -240, 1040), (.34, -.90, .26)), (6.6, (135, -236, 1055), (.20, -.96, .18)), (8.9, (75, -745, 1125), (.04, -.99, .10), porta), (10.4, (78, -770, 1130), (.05, -.99, .10), porta), (12.4, (190, -590, 990), (.30, -.86, .42)), (14.2, (285, -520, 925), (.46, -.78, .42)), (17, (325, -515, 905), (.50, -.76, .42)), (21, (322, -512, 907), (.50, -.76, .42)),
          (25, (290, -455, 930), (.50, -.76, .42)), (29, (245, -375, 950), (.50, -.76, .42)), (34, (214, -322, 962), (.50, -.76, .42)), (37.5, (216, -290, 952), (.50, -.76, .42)), (40, None), (44, None))
    cutelo(C, (1, None), (3.8, (-370, -90, 1150), (-.28, -.34, .90), (-.3, -.9, -.2)), (6.6, (-365, 40, 1420), (-.20, .16, .97), (0, -.98, .16)), (9.4, (-350, -330, 1480), (-.22, 0, .98), (0, -1, 0)), (11, (-300, -450, 1540), (-.14, -.06, .99), (0, -1, -.06)), (12.3, (-205, -640, 1520), (-.04, -.30, .95), (.03, -.95, -.30)), (13.2, (-112, -840, 1420), (.03, -.64, .77), (.04, -.77, -.64)),
           (14, (-42, -948, 1262), (.06, -.82, .57), (.06, -.57, -.82)), (15.2, (58, -915, 1105), (.22, -.86, .46), (.10, -.45, -.89)), (17, (135, -845, 985), (.40, -.82, .42), (.14, -.40, -.90)), (20.5, (134, -838, 984), (.40, -.82, .44), (.14, -.42, -.90)), (27, (-70, -600, 965), (.28, -.86, .42), (-.05, -.3, -.95)), (33, (-205, -360, 938), (.26, -.92, .26), (-.3, -.3, -.9)), (39, None), (44, None))
    return fecha(c, *c.acao(C, entra=3, sai=5, sai_panos=6, entra_panos=3, saia=ANDA, so_no_cabo=False), sai=6, entra=3)


def apanhar(c):
    """Defesa: em três quadros a tampa sobe e fecha até a boca, com os olhos por cima da borda; o tranco vem no 5 e afunda-lhe os joelhos; baixa a tampa e o queixo volta a subir. Os pés não saem do lugar."""
    T = 19
    C = nova(c, T)
    C.chaves("quadril", (1, None), (3.2, (0, .006, -.020)), (5.6, (0, .040, -.046)), (9, (0, .018, -.034)), (13, (0, .004, -.012)), (17.5, None), (19, None))
    C.chaves("quadril_r", (1, None), (3.2, (4, 0, -4)), (5.6, (0, 0, -7)), (9, (2, 0, -4)), (14, (0, 0, 0)), (17.5, None), (19, None))
    for n, g in (("sp0", .9), ("sp1", 1.1), ("sp2", 1.1)):
        C.chaves(n, (1, None), (3.2, (5 * g, 0, -2)), (5.8, (0 * g, 0, -4)), (9, (4 * g, 0, -2)), (14, (0, 0, 0)), (18, None), (19, None))
    C.chaves("pesc", (1, None), (3.2, (8, 0, 3)), (6, (12, 0, 6)), (9.5, (5, 0, 3)), (14, (-1, 0, 0)), (18, None), (19, None))
    C.chaves("cabeca", (1, None), (3.2, (2, 0, 4)), (6.2, (6, 0, 7)), (9.8, (-2, 0, 3)), (14.5, (-7, 0, 0)), (18, None), (19, None))
    C.chaves("ombL", (1, None), (3.4, (0, -8, -8)), (9, (0, -5, -5)), (17, None), (19, None))
    C.chaves("ombR", (1, None), (4, (0, 6, -6)), (9, (0, 4, -4)), (17, None), (19, None))
    C.chaves("segue", (1, 1), (2.5, 0), (12, 0), (19, 1))
    tampa(c, C, (1, None), (4.2, (95, -395, 1150), (.16, -.97, .18), (-40, 10, 218)), (6.2, (92, -330, 1130), (.14, -.98, .10), (-40, 10, 218)), (8.5, (115, -350, 1110), (.22, -.95, .20), (-45, 30, 218)), (13.5, (205, -300, 975), (.46, -.78, .42)), (18, None), (19, None))
    cutelo(C, (1, None), (3.6, (-330, -95, 1000), (-.10, -.70, .70), (-.3, -.7, -.6)), (6, (-330, -50, 990), (-.10, -.66, .75), (-.3, -.7, -.6)), (9.5, (-300, -150, 965), (.08, -.80, .58), (-.4, -.5, -.7)), (17.5, None), (19, None))
    return fecha(c, *c.acao(C, entra=2, sai=4, sai_panos=4, entra_panos=2, saia=ANDA, so_no_cabo=False), sai=4, entra=2)


def avistou(c):
    """Avistou-o: o susto levanta-lhe os ombros e a tampa; aponta-lhe o cutelo, de braço esticado, e fecha a tampa diante do corpo, à frente das chaves."""
    T = 37
    C = nova(c, T)
    C.chaves("quadril", (1, None), (4.6, (.006, .050, -.006)), (8.5, (.004, .020, -.034)), (12.5, (.002, -.040, -.050)), (22.5, (.002, -.038, -.048)), (30, (0, -.010, -.016)), (36, None), (37, None))
    C.chaves("quadril_r", (1, None), (4.6, (-2, 0, -4)), (8.5, (1, 0, 4)), (12.5, (3, 0, 12)), (22.5, (3, 0, 12)), (31, (0, 0, 2)), (36, None), (37, None))
    for n, g in (("sp0", .9), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (4.6, (-3 * g, 0, -2 * g)), (8.5, (-1 * g, 0, 2 * g)), (12.5, (2 * g, 0, 5 * g)), (22.5, (2 * g, 0, 5 * g)), (31, (.4 * g, 0, 1 * g)), (36, None), (37, None))
    C.chaves("pesc", (1, None), (4.4, (4, 0, 4)), (8.5, (0, 0, -4)), (12.5, (-4, 0, -11)), (22.5, (-4, 0, -11)), (31, (0, 0, -2)), (36, None), (37, None))
    C.chaves("cabeca", (1, None), (4.6, (5, 0, 6)), (8.5, (-1, 0, -6)), (12.5, (-6, 0, -15)), (22.5, (-6, 0, -15)), (31, (-1, 0, -3)), (36, None), (37, None))
    C.chaves("ombL", (1, None), (4.4, (0, -12, -4)), (12.5, (0, -4, -8)), (22.5, (0, -4, -8)), (33, None), (37, None))
    C.chaves("ombR", (1, None), (4.4, (0, 12, 2)), (9, (0, 9, 10)), (12.5, (0, 5, 16)), (22.5, (0, 5, 16)), (32, None), (37, None))
    C.chaves("segue", (1, 1), (3, 0), (28, 0), (37, 1))
    tampa(c, C, (1, None), (4.6, (180, -285, 1040), (.42, -.84, .34)), (8.5, (150, -350, 1010), (.32, -.90, .28), (-50, 50, 218)), (12.5, (138, -392, 975), (.26, -.93, .26), (-50, 50, 218)), (22.5, (138, -390, 977), (.26, -.93, .26), (-50, 50, 218)), (29, (185, -340, 962), (.42, -.82, .38)), (34.5, None), (37, None))
    cutelo(C, (1, None), (4.6, (-318, -190, 1090), (-.16, -.62, .77), (-.2, -.75, -.6)), (8.5, (-285, -400, 1215), (-.06, -.62, .78), (-.1, -.78, -.62)), (12.5, (-165, -650, 1222), (.05, -.82, .57), (.04, -.57, -.82)), (22.5, (-165, -646, 1222), (.05, -.82, .57), (.04, -.57, -.82)), (28.5, (-245, -400, 1070), (.10, -.90, .42), (-.2, -.42, -.88)), (34.5, None), (37, None))
    return fecha(c, *c.acao(C, entra=2, sai=4, sai_panos=6, entra_panos=2, saia=ANDA, so_no_cabo=False), sai=5, entra=2)


CORPO = ["cabeca", "veu", "vestido_corpo", "meia_E", "meia_D"]
RAIO_T = .240
MOLE = dedos({"Index": (7, 13, 8), "Middle": (9, 14, 8), "Ring": (9, 15, 9), "Pinky": (8, 14, 9)}, (2, -4, 4))                      # palma no chão, sem força
# pose final da `death`, já apoiada: de bruços, a face esquerda no chão, a mão esquerda ainda em cima da tampa
FIM = dict(quadril=(0.0002542, -0.07585, -0.5931), quadril_r=(98.34, -2.678, -0.3923), sp0=(5.624, -0.2456, -0.842), sp1=(6.249, -0.2729, -0.9355), sp2=(6.874, -0.3002, -1.029), pesc=(-26.35, -10.4, -27.29), cabeca=(-7.798, -11.03, -45.4), ombL=(0, -4, -8), ombR=(0, 4, 8),
           torL=(0.1567, 0.6154, 0.06236), torR=(-0.1873, 0.63, 0.06166), rpeL=(146.8, 0.4587, -2.556), rpeR=(146.7, -3.026, 6.454), jdL=(0.02289, -0.2866, -0.9578), jdR=(0.06847, -0.2597, -0.9633))


def fechar_porta(c):
    """death: dobra os joelhos a prumo, pousa o cutelo, põe a tampa de pé à frente com as duas mãos na borda: a porta ainda está fechada. O pé da tampa escorrega, ela cai de chapa e Guiomar desce com ela; a face deita no antebraço, em cima da madeira."""
    T = 80
    C = nova(c, T)
    q = np.arange(1, T + 1)
    C.chaves("quadril", (1, None), (3.5, (0, .030, -.036)), (6.5, (0, .036, -.052)), (9, (0, .020, -.070)), (13, (-.010, .006, -.200)), (17, (-.014, .000, -.375)), (20, (0, .000, -.402)), (26, (0, .000, -.405)), (40, (0, -.004, -.405)), (45, (0, -.055, -.395)), (48.5, (0, -.150, -.400)), (54, (0, -.145, -.430)), (60, (0, -.110, -.540)), (66, (0, -.090, -.660)), (70, (0, -.088, -.690)), (80, (0, -.088, -.690)))
    C.chaves("quadril_r", (1, None), (3.5, (-4, 0, -4)), (7, (2, 0, -2)), (12, (6, 0, 0)), (17, (3, -2, 0)), (20, (2, 0, 0)), (24, (12, 0, 2)), (30, (6, 0, 0)), (40, (6, 0, 0)), (45, (26, 0, 0)), (49, (52, 0, 0)), (54, (62, 0, 0)), (60, (70, 0, 0)), (66, (79, 0, 0)), (70, (81, 0, 0)), (80, (81, 0, 0)))
    for n, g, a in (("sp0", 1.0, 0.), ("sp1", 1.1, .4), ("sp2", 1.0, .8)):
        C.chaves(n, (1, None), (3.5 + a * .5, (-4 * g, 0, -2)), (7 + a, (5 * g, 0, 0)), (13, (3 * g, 0, -1)), (18 + a, (6 * g, 0, -2)), (23, (13 * g, 1, 2)), (26, (11 * g, 0, 1)), (31, (5 * g, 0, 0)), (40, (4 * g, 0, 0)), (46, (9 * g, 0, 0)), (51, (9 * g, 0, 0)), (53.5, (12 * g, 0, 0)), (58, (9 * g, 0, 0)), (68, (4 * g, 0, 0)), (80, (4 * g, 0, 0)))
    C.chaves("pesc", (1, None), (4, (6, 0, 3)), (9, (-2, 0, 0)), (17, (-2, 0, 0)), (20.5, (6, 0, 0)), (25, (4, 0, 0)), (31, (-6, 0, 0)), (40, (-6, 0, 0)), (46, (-10, 0, 0)), (51, (-14, 0, -4)), (57, (-6, 0, -22)), (62, (-2, 0, -26)), (80, (-2, 0, -26)))
    C.chaves("cabeca", (1, None), (4, (5, 0, 4)), (9, (-8, 0, 0)), (17, (-6, 0, 0)), (21, (8, 0, 0)), (25, (4, 0, 0)), (32, (-12, 0, 0)), (40, (-12, 0, 0)), (46, (-14, 0, 0)), (51, (-16, 0, -6)), (57, (-8, 0, -36)), (62, (-2, 0, -44)), (80, (-2, 0, -44)))
    C.chaves("ombL", (1, None), (5, (0, -2, 6)), (14, (0, 0, -4)), (23, (0, 4, -14)), (32, (0, -4, -10)), (40, (0, -4, -10)), (52, (0, -10, -14)), (80, (0, -10, -14)))
    C.chaves("ombR", (1, None), (14, (0, 0, 4)), (22, (0, -6, 8)), (32, (0, 4, 10)), (40, (0, 4, 10)), (52, (0, 10, 14)), (80, (0, 10, 14)))
    # pernas: joelho direito no 17, esquerdo no 20; do 54 em diante estendem para trás, uma de cada vez
    (xl, yl), (xr, yr), z0 = PARADO["peL"], PARADO["peR"], c.m.cab[P + "LeftFoot"][2]
    C["pernaR"], C["pernaL"] = C.curva((1, 0), (9, 0), (14, 1), (T, 1))[:, None], C.curva((1, 0), (12, 0), (17, 1), (T, 1))[:, None]
    C.chaves("torR", (1, (xr, yr, z0)), (9, (xr, yr, z0)), (14, (-.125, .150, .110)), (17, (-.122, .300, .115)), (52, (-.122, .300, .110)), (58, (-.130, .460, .085)), (64, (-.140, .610, .075)), (80, (-.140, .615, .072)))
    C.chaves("torL", (1, (xl, yl, z0)), (12, (xl, yl, z0)), (17, (.125, .150, .110)), (20, (.122, .300, .115)), (56, (.122, .300, .110)), (62, (.132, .450, .085)), (68, (.145, .590, .075)), (80, (.145, .592, .072)))
    C.chaves("rpeR", (1, (0, 0, -10)), (9, (0, 0, -10)), (14, (62, 0, -8)), (18, (112, 0, -4)), (22, (124, 0, 0)), (54, (124, 0, 0)), (64, (142, 0, 10)), (80, (142, 0, 10)))
    C.chaves("rpeL", (1, (0, 0, 10)), (12, (0, 0, 10)), (17, (62, 0, 8)), (21, (112, 0, 4)), (25, (124, 0, 0)), (56, (124, 0, 0)), (68, (142, 0, -10)), (80, (142, 0, -10)))
    C.chaves("jdR", (1, (-.18, -.98, 0)), (52, (-.10, -.99, 0)), (62, (-.12, -.50, -.86)), (80, (-.12, -.45, -.88)))
    C.chaves("jdL", (1, (.18, -.98, 0)), (54, (.10, -.99, 0)), (66, (.12, -.50, -.86)), (80, (.12, -.45, -.88)))
    c.assentar(C, CORPO, 16, colar=68)
    c.fixar_joelhos(C, {"R": (17, 52, (-.122, -.035, .066), (0, 1), .108), "L": (20, 55, (.122, -.040, .066), (0, 1), .108)}, entra=5, sai=5)
    pouso.deita(C, 54, 66, FIM, cabeca=3)
    pe = {k: C[k].copy() for k in ("torL", "torR")}
    c.assentar(C, CORPO, 54, colar=66)
    for k, v in pe.items():
        C[k] = np.where(q[:, None] < 53, v, C[k])
    C["segue"] = C.curva((1, 1), (4, 0), (T, 0))[:, None]
    # cutelo: baixa-o como quem pousa na mesa; a ponta toca no 22, ele deita e escorrega até o 28
    cutelo(C, (1, None), (4, (-275, -190, 930), (.18, -.88, .42), (-.4, -.3, -.85)), (10, (-300, -240, 860), (.05, -.92, .20), (-.4, -.2, -.9)), (17, (-335, -290, 510), (-.06, -.97, .02), (-.5, 0, -.85)), (22, (-345, -330, 215), (-.12, -.76, -.62), (-.3, .6, -.7)), (23.5, (-347, -334, 208), (-.12, -.76, -.62), (-.3, .6, -.7)), (26, (-372, -340, 90), (-.18, -.95, -.22), (-.9, .2, -.1)),
           (27.5, (-394, -342, 22), (-.20, -.98, 0), (-1, .2, 0)), (29.5, (-404, -346, 34), (-.21, -.98, -.02), (-1, .2, 0)), (31.5, (-410, -348, 20), (-.21, -.98, 0), (-1, .2, 0)), (80, (-410, -348, 20), (-.21, -.98, 0), (-1, .2, 0)))
    c.arma_no_chao(C, 31, "cutelo")
    # tampa: o golpe empurra-a; desce com a mão, larga-a de pé (24); o pé dela escorrega e ela cai de chapa (41 a 50)
    alto = (-10, 0, 218)
    tampa(c, C, (1, None), (3.4, (195, -235, 940), (.46, -.80, .38)), (8, (190, -330, 900), (.36, -.90, .20)), (14, (120, -400, 720), (.16, -.98, .06), alto), (20, (45, -430, 470), (.04, -1, .02), alto), (23, (28, -430, 372), (0, -1, .02), alto), (80, (28, -430, 372), (0, -1, .02), alto))
    y0, d = -.400, .077                                                           # plano da pega; a face de fora fica d à frente dele
    g = np.radians(C.curva((1, 0), (41, 0), (44, 7), (46.5, 27), (48.5, 62), (50, 90), (51.2, 87.5), (52.5, 90), (T, 90)))
    esc = C.curva((1, 0), (41, 0), (45, .030), (50, .075), (52, .080), (T, .080))      # o pé recua para junto dela
    cai = C.curva((1, .372 - .24), (22.5, .372 - .24), (24, 0), (25, .010), (26, 0), (T, 0))
    foge = C.curva((1, 0), (50, 0), (54, .17), (59, .40), (63, .44), (T, .44))          # e escorrega para a frente e para a esquerda, empurrada pelo peso dela nas mãos
    pe = np.stack([0 * g + .028 + .76 * foge, y0 - d + esc - foge, cai], 1)                           # onde a beirada de baixo, na face de fora, toca o chão
    up, fr = np.stack([0 * g, -np.sin(g), np.cos(g)], 1), np.stack([0 * g, -np.cos(g), -np.sin(g)], 1)
    C["tam_p"] = pe + up * RAIO_T - fr * d
    C["tam_q"] = quat(np.stack([np.cross(-fr, up), -fr, up], -1))
    C["tam_w"] = suave(21.5, 23, q)[:, None]
    chao_da_tampa(c, C, 24)
    # as mãos: direita larga o cutelo no 24, esquerda larga a pega no 23; as duas vão à borda, seguram e descem com ela
    C["livreR"] = C.curva((1, 0), (23, 0), (27, 1), (T, 1))[:, None]
    C["soltaR"] = C.curva((1, 0), (22, 0), (25, 50), (T, 50))[:, None]
    C["mao_pesoR"] = C.curva((1, 0), (23, 0), (28, 1), (T, 1))[:, None]
    bo = C.curva((1, 0), (26, 0), (31, 1), (45, 1), (51, 0), (T, 0))[:, None]
    s = C.curva((1, 1), (24.5, 1), (27.5, 0), (T, 0))[:, None]                       # os dedos só abrem depois de a mão sair de trás da pega
    C["mao_deR"] = np.array(SOLTA) * (1 - bo) + np.array(BEIRA) * bo
    C["mao_deL"] = c.base["tam_ded"] * s + (1 - s) * (np.array(SOLTA) * (1 - bo) + np.array(BEIRA) * bo)
    w = {"L": C.curva((1, 0), (24, 0), (31, 1), (47, 1), (53, 0), (T, 0))[:, None], "R": C.curva((1, 0), (26, 0), (33, 1), (47, 1), (53, 0), (T, 0))[:, None]}
    fim = {"L": ((-.030, -.735, .128), (-.95, -.30, -.05), (0, 0, -1)), "R": ((-.285, -.640, .022), (.10, -.99, 0), (0, 0, -1))}
    ini = {"R": ((-.345, -.335, .27), (0, -.6, -.8), (.8, .4, -.3))}
    for k, sx in (("L", 1), ("R", -1)):
        a = np.radians(27)
        vira = suave(40, 45, q)[:, None]                                            # a tampa roda debaixo das mãos: elas seguem para a frente, sem quebrar o punho
        borda = pe + np.c_[-.76 * foge, foge, 0 * foge] + up * RAIO_T + (up * np.cos(a) + np.array([sx, 0, 0.]) * np.sin(a)) * (RAIO_T + .012) - fr * .030
        alvo = {"mao": borda - fr * .015 + up * .012, "ded": A.nrm((fr * .75 - up * .60) * (1 - vira) + np.array([0, -.90, -.42]) * vira), "pal": A.nrm((-up * .85 - fr * .40) * (1 - vira) + np.array([0, .42, -.90]) * vira)}
        for n, f in zip(("mao", "ded", "pal"), fim[k]):
            v = C[n + k] if k == "L" else np.broadcast_to(np.array(ini["R"][("mao", "ded", "pal").index(n)], float), (T, 3))
            z = C.curva((1, 0), (44, 0), (55, 1), (T, 1))[:, None]
            x = v * (1 - suave(24 if k == "L" else 26, 31 if k == "L" else 33, q)[:, None]) + alvo[n] * suave(24 if k == "L" else 26, 31 if k == "L" else 33, q)[:, None]
            C[n + k] = x * (1 - z) + np.array(f, float) * z
        sobe = np.sin(np.pi * suave(24 if k == "L" else 26, 31 if k == "L" else 33, q))[:, None]
        C["mao" + k] = C["mao" + k] + sobe * np.array([sx * .05, .02, .13]) + np.sin(np.pi * suave(46, 56, q))[:, None] * np.array([sx * .05, 0, .05])
    C["maoL"] = C["maoL"] + C.curva((1, 0), (22.5, 0), (25, 1), (27, 1), (31, 0), (T, 0))[:, None] * np.array([0, .075, .010])
    chao, tabua = dict(pal=(0, 0, -1), vira=1.5, pulso=.022), dict(pal=(0, 0, -1), vira=1.5, pulso=.040)
    cai = lambda s: dict(U=(.67 * s, 0, .65), roda=-70, dobra=25, prona=-50, flete=5, desvia=10)  # noqa: E731
    fica = lambda s: dict(U=(.67 * s, .24, .71), roda=-76, dobra=5, prona=-82, flete=12, desvia=28, manso=2.5)  # noqa: E731
    C.solto = {
        "Left": AR.Solto((46, 51), [                                             # bate com a palma na tampa, vai com ela até parar e o braço cai atrás da mão
            (51, dict(U=(.40, -.85, -.30), dobra=35, prona=25, mao=(.150, -.795, .085), ded=(0, -.99, -.1), **tabua)),
            (55, dict(segue=True, mao=(.255, -.750, .115), ded=(.1, -.99, 0), **tabua)),
            (60, dict(cai(1), mao=(.41, -.845, .110), cot_em=(.35, -.60, .17), ded=(.5, -.85, 0), **tabua)),
            (66, dict(fica(1), mao=(.45, -.86, .095), cot_em=(.33, -.63, .092), ded=(.8, -.6, 0), **tabua)),
            (71, dict(fica(1), mao=(.45, -.86, .068), cot_em=(.33, -.63, .070), ded=(.8, -.6, 0), **tabua)), (T, None)]),
        "Right": AR.Solto((46, 51), [                                            # escapa da borda, apara no chão e cede
            (51, dict(U=(-.40, -.85, -.30), dobra=35, prona=25, mao=(-.120, -.795, .085), ded=(0, -.99, -.1), **tabua)),
            (56, dict(segue=True, mao=(-.34, -.76, .080), ded=(-.2, -.97, 0), **chao)),
            (61, dict(cai(-1), mao=(-.40, -.85, .120), cot_em=(-.35, -.60, .16), ded=(-.5, -.85, 0), **chao)),
            (67, dict(fica(-1), mao=(-.44, -.86, .062), cot_em=(-.33, -.63, .062), ded=(-.8, -.6, 0), **chao)),
            (72, dict(fica(-1), mao=(-.44, -.86, .045), cot_em=(-.33, -.63, .058), ded=(-.8, -.6, 0), **chao)), (T, None)])}
    mo = suave(56, 65, q)[:, None]
    for k in "LR":
        C["mao_de" + k] = C["mao_de" + k] * (1 - mo) + np.array(MOLE) * mo
    n = np.arange(T)
    M, rel = c.acao(C, entra=2, entra_panos=2, sai=-1, chao=.030, chao_pano=14, quieto=68, lat=(-60, 95), dobra=62, largo="LR", solto=np.array([110., 14, 80]), saia=dict(
        mole=suave(14, 30, n), freia=58, ar=.93, lado=50, k=dict(toca=120000., chao=160000., atrito=30., lim_d=.16, lim_e=(-.9, .4), desl=60., escala_armado=.8, amassa=45.),
        veste=(4 * suave(48, 56, n)) * (1 - .6 * suave(62, 70, n))))
    fecha(c, M, rel, entra=2, veu_lado=14 * suave(52, 64, n))
    if "SEM_PANO" not in os.environ:
        chaves_deitam(c, M, 45)
        veu_nas_costas(c, M)
        veu_pousa(c, M)
    return M, rel


def veu_pousa(c, M, q0=54, q1=68):
    """No fim da `death` o véu perde a goma: do quadro `q0` ao `q1` gira e desce até as pregas encostarem nas costas, sem as furar. A pose é achada no último quadro, nas duas versões."""
    from mathutils.bvhtree import BVHTree
    from scipy.optimize import least_squares
    o, k, N, dd = "sec_veu", c.m.cab["sec_veu"], {n: x[-1:] for n, x in M.items()}, []
    for m in (c.m, c.leve):
        i, io = m.verts("veu_queda", "veu_barra", "veu"), m.ossos.index(o)
        i = i[m.W[i, io] > .05]
        Z = m.pele_lote(N, np.arange(len(m.V)))[0]
        dd.append((BVHTree.FromPolygons(Z.tolist(), m.tris("vestido_corpo", "cinto", "vestido_saia").tolist()), Z[i], A.apl(N[o], m.V[i])[0], m.W[i, io]))
    piv = A.apl(N[o], k)[0, 0]

    def folgas(y):
        G = A.rot(np.array([y[:3] * 10]))[0]
        for arv, Z, X, w in dd:
            Y = Z + w[:, None] * ((X - piv) @ G.T + piv + y[3:] * .02 - X)
            yield np.array([(1 if (z - np.array(p)) @ np.array(n) > 0 else -1) * d for z in Y for p, n, _, d in [arv.find_nearest(z.tolist())]]), w

    def custo(y):
        e = [x for d, w in folgas(y) for x in (np.minimum(d - .003, 0) / .0015 / math.sqrt(20) * w, np.maximum(d - .003, 0) * w / .04 / math.sqrt(len(d)) * 3)]
        return np.concatenate([*e, y * np.r_[.15, .15, .15, .6, .6, .6]])
    y = least_squares(custo, np.zeros(6), diff_step=.05, max_nfev=30).x
    print("   véu pousado: folga mediana (mm)", [int(np.median(d[w > .5]) * 1000) for d, w in folgas(np.zeros(6))], "->", [int(np.median(d[w > .5]) * 1000) for d, w in folgas(y)])
    S = M[P + "Spine2"]                                                          # vai com as costas: a mesma correção, vista do peito, entra aos poucos
    G = S[-1][:3, :3].T @ A.rot(np.array([y[:3] * 10]))[0] @ S[-1][:3, :3]
    w = suave(q0, q1, np.arange(1, len(S) + 1))
    G = A.slerp(np.broadcast_to(np.eye(3), (len(S), 3, 3)), np.broadcast_to(G, (len(S), 3, 3)), w)
    R, p = S[:, :3, :3] @ G @ tr(S[:, :3, :3]), A.apl(M[o], k)[:, 0]
    v = vez(S[:, :3, :3], np.broadcast_to(S[-1][:3, :3].T @ (y[3:] * .02), p.shape)) * w[:, None]
    M[o] = A.afim(np.eye(3)[None], p + v) @ A.afim(R, -vez(R, p)) @ M[o]


def veu_nas_costas(c, M):
    """Caída, com o tronco a rolar por baixo dele, o véu anda e gira o mínimo para ficar inteiro por cima das costas."""
    r = c.desencosta(M, ["veu_queda", "veu_barra"], ["vestido_corpo"], ["sec_veu"], folga=.004, peso=suave(50, 58, np.arange(1, len(M["sec_veu"]) + 1)), custo=.05, liso=10., alcance=.08, fundo=.07)
    print("   véu por cima das costas (mm, graus):", r)
    return r


def chao_da_tampa(c, C, de, pulo=None):
    """De `de` em diante a tampa fica apoiada no z = 0; antes, só não o atravessa. `pulo` (T,): altura do quique; sem ele, o da `death`."""
    T1, z = A.afim(A.de_quat(C["tam_q"]), C["tam_p"]) @ np.linalg.inv(c.m.rest["sec_tampa"]), []
    for m in (c.m, c.leve):
        z.append(A.apl(T1, m.V[m.verts("tampa")])[..., 2].min(1))
    z, q = np.min(z, 0), np.arange(1, C.T + 1)
    pulo = pulo if pulo is not None else C.curva((1, 0), (24, 0), (25, .008), (26, 0), (50, 0), (51.2, 0), (C.T, 0))
    C["tam_p"] = C["tam_p"] - np.c_[np.zeros((C.T, 2)), np.where(q >= de, z - pulo, np.minimum(z, 0))]


def chaves_deitam(c, M, de=14):
    """death: o molho cai como corrente curta, bate no pano e no chão e abre à direita dela."""
    o = "sec_chaves"
    H, k = M[P + "Hips"], c.m.cab[o]
    T, e = len(H), np.array([0, 0, -1.])
    piv = A.apl(H, k)[:, 0]
    piv[:, 2] = np.where(np.arange(T) > de, np.maximum(piv[:, 2], .026), piv[:, 2])          # de bruços o passador fica debaixo da barriga: as chaves pousam no chão, não dentro dele
    L = lambda n: A.apl(M[P + n], c.m.cab[P + n])[:, 0]  # noqa: E731
    d0 = vez(M[o][:, :3, :3], np.broadcast_to(e, (T, 3)))
    q = np.arange(T)
    v = suave(de + 6, de + 14, q)[:, None]                                          # primeiro pende a prumo, sem dar com o peito; depois abre à direita
    alvo = np.where(q[:, None] < de, d0, A.nrm(np.array([0, -.10, -1.]) * (1 - v) + np.array([-.93, -.10, -.20]) * v))
    d = PD.pendular(piv, .15, comp=.224, amort=2.6, corpo=[(L("LeftUpLeg"), L("LeftLeg"), .130), (L("RightUpLeg"), L("RightLeg"), .130)], raio=.012, chao=.004, ini=(d0[0], np.zeros(3)), puxa=(np.where(q < de, 1., np.maximum(.6 * (1 - suave(de, de + 9, q)), .16 * suave(de + 3, de + 15, q))), alvo))
    w = suave(64, 70, q)
    d = A.nrm(A.gauss(d, .7) * (1 - w[:, None]) + d[70] * w[:, None])
    N = PD.apontar(H, k, e, d)
    m = suave(de - 3, de + 1, q)
    R = A.slerp(M[o][:, :3, :3], N[:, :3, :3], m)
    M[o] = A.afim(R, piv - vez(R, np.broadcast_to(k, (T, 3))))
    print("   chaves: para", d[-1].round(2), "ponta em", (piv[-1] + d[-1] * .224).round(3))


# ==========================================================================
# Rendição
# ==========================================================================
PRESAS = 6.0, 14.0                                                              # graus: as chaves contra a saia e puxadas para debaixo da palma
ABERTA = dedos({"Index": (2, 8, 6), "Middle": (4, 10, 6), "Ring": (6, 12, 6), "Pinky": (8, 14, 6)}, (-6, 10, 4))
ESPALMA = dedos({"Index": (6, 8, 4), "Middle": (6, 8, 4), "Ring": (6, 9, 4), "Pinky": (7, 10, 5)}, (-4, 6, 2))
TAPA = (.022, -.322, .893), (-.80, -.08, -.58), (.03, .99, -.10)   # a esquerda sobre as chaves, na pose parada: palma, dedos, para onde olha a palma
RENDE = dict(quadril=(0, 0, -.004), sp1=(-1.5, 0, 0), sp2=(-1.5, 0, 0), pesc=(-2, 0, 0), cabeca=(-4, 0, 0), ombL=(0, 7, -23), ombR=(0, -3, 4), livreR=1, mao_pesoR=1, mao_deR=ABERTA, mao_deL=ESPALMA,
             maoR=(-.335, -.330, 1.035), dedR=(-.48, -.86, .10), palR=(.36, -.22, .90), tam_w=1)
CUTELO_NO = (-660, -330, 20), (-.35, -.94, 0), (-1, .37, 0)                      # onde o cutelo para: fora da barra da saia
CAI, PE_T, FACE = A.nrm(np.array([.60, -.80, 0])), np.array([.000, -.675, 0]), .077     # para onde a tampa tomba, onde o pé dela encosta, da pega à face de fora


def _tampa_em(g):
    """Tampa apoiada no pé e tombada g graus (T,) para `CAI`: centro, para cima dela, para fora dela."""
    g = np.radians(np.atleast_1d(np.asarray(g, float)))[:, None]
    z = np.array([0, 0, 1.])
    up, fr = z * np.cos(g) + CAI * np.sin(g), CAI * np.cos(g) - z * np.sin(g)
    return PE_T + up * RAIO_T - fr * FACE, up, fr


def _pousadas(c):
    """Cutelo e tampa no chão, como ficam do fim do `yield` em diante."""
    C = nova(c, 2)
    cutelo(C, (1, *CUTELO_NO), (2, *CUTELO_NO))
    p, up, fr = _tampa_em([90, 90])
    C["tam_p"], C["tam_q"], C["tam_w"] = p, quat(np.stack([np.cross(-fr, up), -fr, up], -1)), np.ones((2, 1))
    c.arma_no_chao(C, 1, "cutelo")
    chao_da_tampa(c, C, 1, np.zeros(2))
    return {k: C[k][0] for k in ("arma_q", "arma_p", "tam_q", "tam_p")}


def _tapa(c, C):
    """Palma, dedos e palma-para-onde da esquerda sobre as chaves: vão com o quadril, como elas."""
    D = c.corpo(C)[0][P + "Hips"] @ np.linalg.inv(c.parada[P + "Hips"])
    return A.apl(D, np.array(TAPA[0]))[:, 0], *(vez(D[:, :3, :3], np.broadcast_to(np.array(v), (C.T, 3))) for v in TAPA[1:])


def rendida(c):
    """`yield-loop`: em pé e direita, a direita aberta ao lado; a esquerda não sai de cima das chaves e a meio aperta-as mais. O queixo não desce: sobe. 6 s."""
    T = 181
    c.idle()
    C = Canais(T, c.f.parado | RENDE | _pousadas(c))
    z, ar = np.zeros(T), onda(T, (2, 1, -.25))
    C.soma("quadril", np.c_[onda(T, (1, .007, .1)), onda(T, (1, .003, .3)), -.002 + .0015 * ar])
    C.soma("quadril_r", np.c_[-.2 * ar, onda(T, (1, -.5, .1)), onda(T, (1, .5, .2))])
    C.soma("sp1", np.c_[-.8 * ar, onda(T, (1, .3, .05)), z])
    C.soma("sp2", np.c_[-.7 * onda(T, (2, 1, -.28)), onda(T, (1, .2, .02)), z])
    C.soma("ombL", np.c_[z, -.7 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, .8 * onda(T, (2, 1, -.30)), z])
    firme = C.curva((1, 0), (70, 0), (84, 1), (122, 1), (146, 0), (T, 0))
    C.soma("pesc", np.c_[-1.5 * firme, z, 3 * firme])
    C.soma("cabeca", np.c_[-3.5 * firme, -1 * firme, 5 * firme])
    C.soma("sp2", np.c_[-1.2 * firme, z, 1.5 * firme])
    C.soma("maoR", np.c_[-.003 * onda(T, (2, 1, -.13)), z, .005 * onda(T, (2, 1, -.26)) + .003 * onda(T, (3, 1, .07))])
    C["mao_deL"] = np.array(ESPALMA) + np.outer(firme, dedos({n: (3, 7, 5) for n in A.Corpo.NOMES}, (3, 3, 3)))
    RE.maos_no_peito(c, C)
    C["maoL"], C["dedL"], C["palL"] = _tapa(c, C)
    ve = c.f.brisa(T)
    M, rel = c.ciclo(C, vento=ve, saia=ANDA, firme=("Left", "Right"))
    fecha(c, M, rel, ciclo=True, vento=ve, presas=np.ones(T))
    RE.guarda(c, C, M)
    return M, rel


def render(c):
    """`yield`: estende o cutelo para o lado e abre os dedos (bate no 26). A direita vai à borda da tampa e a esquerda, livre, corre a tapar as chaves; inclina-se de queixo erguido, deixa a tampa de pé no chão (bate no 46) e deita-a para a frente (56). Endireita-se com a direita aberta."""
    T = 86
    c.idle()
    C = nova(c, T)
    fim = {k: v[0] for k, v in RE.laco(c)[0].items()}
    F = lambda k: tuple(fim[k])  # noqa: E731
    q = np.arange(1, T + 1)
    C.chaves("quadril", (1, None), (5, (.006, .008, -.012)), (12, (-.012, .004, -.016)), (20, (-.006, .004, -.018)), (29, (0, .012, -.026)), (36, (0, .020, -.038)), (42, (0, .024, -.048)), (47, (0, .022, -.044)), (56, (0, .010, -.020)), (66, F("quadril")), (T, F("quadril")))
    C.chaves("quadril_r", (1, None), (5, (0, 0, 3)), (12, (0, 0, -5)), (20, (0, 0, -3)), (29, (0, 0, 4)), (36, (1, 0, 7)), (42, (2, 0, 9)), (47, (2, 0, 9)), (56, (1, 0, 4)), (67, F("quadril_r")), (T, F("quadril_r")))
    for n, g in (("sp0", 1.0), ("sp1", 1.0), ("sp2", 1.0)):
        C.chaves(n, (1, None), (5, (-1 * g, 0, 2)), (12, (-1 * g, 1, -4)), (20, (0, 0, -2)), (29, (2 * g, 0, 3)), (36, (8.5 * g, 0, 5)), (42, (13 * g, 0, 7)), (47, (12.5 * g, 0, 7)), (56, (4 * g, 0, 2)), (69, F(n)), (T, F(n)))
    # os olhos ficam nele; o queixo não desce, nem dobrada
    C.chaves("pesc", (1, None), (5, (-2, 0, -4)), (12, (-2, 0, 6)), (20, (-1, 0, 4)), (29, (-3, 0, -5)), (36, (-9, 0, -9)), (42, (-13, 0, -10)), (47, (-13, 0, -11)), (56, (-7, 0, -4)), (69, F("pesc")), (T, F("pesc")))
    C.chaves("cabeca", (1, None), (5, (-4, 0, -5)), (12, (-3, 0, 9)), (20, (-2, 0, 5)), (29, (-6, 0, -8)), (36, (-14, 0, -13)), (42, (-20, 0, -15)), (47, (-20, 0, -16)), (56, (-12, 0, -6)), (71, F("cabeca")), (T, F("cabeca")))
    C.chaves("ombL", (1, None), (14, (0, 0, -8)), (29, (0, 0, -10)), (42, (0, 4, -10)), (62, F("ombL")), (T, F("ombL")))
    C.chaves("ombR", (1, None), (6, (0, 3, -2)), (12, (0, 4, -6)), (20, (0, 2, 4)), (29, (0, 4, 14)), (42, (0, -4, 20)), (47, (0, -4, 21)), (58, (0, 0, 10)), (70, F("ombR")), (T, F("ombR")))
    C.chaves("segue", (1, 1), (4, 0), (T, 0))
    # cutelo: braço para o lado, solto no 13; cai com a ponta a descer, bate no 26, tomba, quica e para no 33
    z = lambda k: 1030 - 4900 * ((k - 13) / 30) ** 2  # noqa: E731
    cutelo(C, (1, None), (6, (-440, -255, 1010), (-.32, -.92, .20), (-.45, -.1, -.88)), (11, (-570, -262, 1034), (-.42, -.90, .06), (-.35, .1, -.93)), (13, (-580, -262, 1030), (-.42, -.90, .02), (-.35, .1, -.93)), (18, (-592, -270, z(18)), (-.42, -.90, -.06), (-.45, .1, -.88)), (22.5, (-606, -285, z(22.5)), (-.40, -.90, -.18), (-.65, .15, -.72)),
           (26, (-625, -305, 130), (-.37, -.90, -.24), (-.9, .25, -.35)), (28.5, (-642, -318, 32), (-.35, -.94, 0), (-1, .37, -.1)), (30.2, (-650, -324, 44), (-.35, -.94, -.03), (-1, .37, 0)), (32, (-658, -329, 20), (-.35, -.94, 0), (-1, .37, 0)), (33.5, *CUTELO_NO), (T, *CUTELO_NO))
    c.arma_no_chao(C, 33, "cutelo")
    # tampa: a esquerda trá-la para a frente do corpo; no 30 passa para a direita, que a baixa pela borda e a larga no 41, a um palmo do chão, com um empurrão para a frente que a livra da barra da saia; o pé bate no 46; tomba do 47 ao 56
    R0 = (c.parada["sec_tampa"][0] @ c.m.rest["sec_tampa"])
    k = R0[:3, :3].T @ (R0[:3, 3] - C.padrao["maoL"])                          # da palma ao centro, no referencial da tampa
    de_pe, up0, _ = _tampa_em(0)
    up_ini = R0[:3, 2]
    n_ini = -R0[:3, 1]
    ks = [(1, R0[:3, 3], n_ini, up_ini), (6, (.232, -.330, .955), (.46, -.82, .30), (-.10, .10, 1)), (14, (.180, -.390, .930), (.44, -.88, .14), (-.06, .06, 1)), (24, (.070, -.440, .885), (.42, -.90, .06), (0, .04, 1)), (30, (.035, -.470, .845), (.46, -.88, .04), (0, .03, 1)), (36, (-.015, -.520, .620), (.54, -.84, .02), (0, .02, 1)), (41, de_pe[0] + [0, .075, .190], CAI, (0, 0, 1)), (42.5, de_pe[0] + [0, .062, .165], CAI, (0, 0, 1)), (44.4, de_pe[0] + [0, .025, .080], CAI, (0, 0, 1)), (46, de_pe[0], CAI, (0, 0, 1)), (T, de_pe[0], CAI, (0, 0, 1))]
    qs, ant = [], None
    for kk in ks:
        x = quat(_eixos(np.array(kk[3], float) - A.nrm(np.array(kk[2], float)) * (np.array(kk[3], float) @ A.nrm(np.array(kk[2], float))), kk[2])[None])[0]
        ant = x if ant is None or x @ ant > 0 else -x
        qs.append((kk[0], ant))
    C.chaves("tam_p", *[(kk[0], kk[1]) for kk in ks]), C.chaves("tam_q", *qs)
    g = C.curva((1, 0), (45, 0), (48, 9), (50.5, 24), (53, 48), (56, 90), (57.3, 86.5), (58.8, 90), (T, 90))
    p, up, fr = _tampa_em(g)
    d = q >= 46
    C["tam_p"][d], C["tam_q"][d] = p[d], quat(np.stack([np.cross(-fr, up), -fr, up], -1))[d]
    C["tam_w"] = suave(3, 8, q)[:, None]
    chao_da_tampa(c, C, 46, np.zeros(T))
    Rt = A.de_quat(C["tam_q"])
    # esquerda: na pega até o 30; recua para o corpo e desce a tapar as chaves
    H = Rt @ R0[:3, :3].T @ c.parada[P + "LeftHand"][0][:3, :3]
    na = {"mao": C["tam_p"] - vez(Rt, np.broadcast_to(k, (T, 3))), "ded": H[:, :, 0], "pal": -H[:, :, 2]}
    preso = {n: na[n].copy() for n in na}
    for n in na:                                                               # depois de largar, a mão já não segue a tampa
        preso[n][30:] = na[n][29]
    v0, vai = suave(2, 7, q)[:, None], suave(30, 56, q)[:, None]
    for n, alvo in zip(("mao", "ded", "pal"), _tapa(c, C)):
        x = C[n + "L"] * (1 - v0) + preso[n] * v0
        C[n + "L"] = x * (1 - vai) + alvo * vai
    C["maoL"] += (np.sin(np.pi * suave(30, 48, q)))[:, None] * np.array([.030, .040, -.010])
    s = suave(29, 32, q)[:, None]
    C["mao_deL"] = c.base["tam_ded"] * (1 - s) + s * (np.array(SOLTA) * (1 - suave(34, 42, q)[:, None]) + np.array(ESPALMA) * suave(34, 42, q)[:, None])
    # direita: larga o cutelo, vai à borda por cima, desce com ela, dá-lhe o empurrão e abre-se
    C["livreR"] = C.curva((1, 0), (12.5, 0), (18, 1), (T, 1))[:, None]
    C["soltaR"] = C.curva((1, 0), (11.5, 0), (13.6, 45), (T, 45))[:, None]
    C["mao_pesoR"] = C.curva((1, 0), (12, 0), (21, 1), (T, 1))[:, None]
    up, fr = Rt[:, :, 2], -Rt[:, :, 1]
    lado, a = np.cross(up, fr), np.radians(14)
    lado = lado * np.sign(-lado[:, :1])                                          # para a direita dela
    borda = C["tam_p"] + (up * np.cos(a) + lado * np.sin(a)) * (RAIO_T + .012) + fr * (FACE - .030)
    pega_ = {"mao": borda - fr * .012 - up * .002, "ded": A.nrm(fr * .75 - up * .60), "pal": A.nrm(-up * .85 - fr * .40)}
    larga = 42
    for n in pega_:
        pega_[n][larga:] = pega_[n][larga - 1]
    solto = {"mao": ((13, (-.585, -.270, 1.045)), (17, (-.560, -.290, 1.085)), (T, (-.560, -.290, 1.085))), "ded": ((13, (-.45, -.88, .10)), (18, (-.60, -.78, .15)), (T, (-.60, -.78, .15))), "pal": ((13, (.4, .1, -.9)), (18, (.55, -.30, -.75)), (T, (.55, -.30, -.75)))}
    vem, abre = suave(16, 29, q)[:, None], suave(45, 66, q)[:, None]
    for n in pega_:
        C.chaves(n + "R", (1, solto[n][0][1]), *solto[n])
        C[n + "R"] = C[n + "R"] * (1 - vem) + pega_[n] * vem
        if n == "mao":
            C[n + "R"] = C[n + "R"] * (1 - abre) + fim[n + "R"] * abre
        else:                                                                  # a palma vira para cima passando pelo polegar, não pelo dorso
            x, m = C[n + "R"][41], np.array({"ded": (-.25, -.85, -.45), "pal": (.96, -.22, .02)}[n])
            C.padrao["vira"] = x
            C.chaves("vira", (1, x), (42, x), (54, m), (67, fim[n + "R"]), (T, fim[n + "R"]))
            C[n + "R"] = np.where(q[:, None] < 42, C[n + "R"], C.pop("vira"))
    C["maoR"] += np.sin(np.pi * suave(16, 28, q))[:, None] * np.array([0, -.03, .10]) + np.sin(np.pi * suave(45, 64, q))[:, None] * np.array([-.06, .02, .03])
    b = (C.curva((1, 0), (24, 0), (29, 1), (41, 1), (43.5, 0), (T, 0)))[:, None]
    ab = suave(50, 62, q)[:, None]
    C["mao_deR"] = np.array(BEIRA) * b + (1 - b) * (np.array(SOLTA) * (1 - ab) + np.array(ABERTA) * ab)
    RE.chega(c, C)
    M, rel = c.acao(C, entra=3, sai=-1, entra_panos=3, chao_pano=T, saia=ANDA, so_no_cabo=False)
    fecha(c, M, rel, entra=3, presas=suave(48, 57, q))
    RE.funde(c, M, fixos=("sec_arma", "sec_tampa"))
    return M, rel


SAIA = ["vestido_saia"]
PERNA = {"E": "Left", "D": "Right"}
PERNAS = ["meia_E", "meia_D", "sapato_E", "sapato_D"]


def _livre(n, T):
    q, z = np.arange(1, T + 1), np.zeros(T)
    de = {"death": (21, 22), "yield": (30, 12), "yield-loop": (0, 0)}.get(n)
    return {"Left": (q > de[0]) * 1.0, "Right": (q > de[1]) * 1.0} if de else {"Left": z, "Right": z}


FICHA = A.Ficha(
    slug="guiomar-nunes", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=PE.RAIO_CABO, minimo=PZ.MINIMO, pega=pega, prona=.5, parado=PARADO, vel=VEL,
    props=("sec_arma", "sec_tampa"), montado=montado, base_extra=base_extra,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": cortar, "hit": apanhar, "alert": avistou, "death": fechar_porta, "yield": render, "yield-loop": rendida},
    saia=dict(cima=[n for n in SP.NOMES if n[-1] == "1"], baixo=[n for n in SP.NOMES if n[-1] == "2"], pano=SAIA, toca=SAIA, pernas=PERNAS, coxa=.095, joelho=.066, quadril=.125, folga=.012),
    obst={"Head": ("cabeca", "veu"), "Spine2": ("vestido_corpo",), "Spine1": ("vestido_corpo",), "Hips": ("vestido_corpo", "vestido_saia", "cinto")}, obst_alto={"Spine2": ("vestido_corpo",), "Spine1": ("vestido_corpo",)},
    r_alto=.060, r_ante=.046, r_mao=.040,
    op={"Right": dict(torce=60, dobra=40, lat=(4, 66), humano=4, liso=12), "Left": dict(torce=60, dobra=40, lat=(-10, 62), solto=np.array([18., 8, 50]), humano=4, liso=12)},
    grupos=lambda: [
        A.Grupo([A.Painel(n, SP.EIXOS[n], PZ.TETO[n], w=9.0, lado=5, coxa=PERNA[n[-2]], copia=.5) for n in SP.NOMES if n[-1] == "1"], SAIA, PERNAS, .003),
        A.Grupo([A.Painel(n, SP.EIXOS[n], PZ.TETO[n], w=8.0, lado=6, volta=True) for n in SP.NOMES if n[-1] == "2"], SAIA, PERNAS, .008, alav=.06)],
    brisa=lambda T: np.c_[onda(T, (1, .3, .1), (3, .2, .4)), onda(T, (1, .3, 0), (2, .2, .2)), np.zeros(T)],
    acerto_idle=lambda c, M: fecha(c, M, ciclo=True, vento=c.f.brisa(len(M[P + "Hips"]))),
    sem_mao=_livre,
    quadro={"yield": (2.3, (-.10, -.30, .85)), "yield-loop": (2.3, (-.10, -.30, .85)), "attack": (2.4, (0, -.38, .92)), "death": (2.5, (0, -.22, .55))},
    poses_rig=[("idle-loop", 1), ("walk-loop", 5), ("run-loop", 4), ("attack", 9), ("attack", 14), ("attack", 18), ("alert", 13), ("death", 80)],
    medir=dict(apoios=dict(pe_D=(["sapato_D"], ["RightFoot", "RightToeBase"], 1, 8), pe_E=(["sapato_E"], ["LeftFoot", "LeftToeBase"], 1, 11), joelho_D=(["meia_D"], ["RightLeg"], 18, 50), joelho_E=(["meia_E"], ["LeftLeg"], 21, 53)),
               arma=["cutelo", "tampa"], pano=["vestido_saia", "saia_avesso", "veu_queda", "chaves", "forro"], mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               corpo_todo=["cabeca", "veu", "veu_rolo", "veu_queda", "mao_E", "mao_D", "camisa_E", "camisa_D", "punho_E", "punho_D", "manga_E", "manga_D", "rolo_E", "rolo_D", "vestido_corpo", "vestido_gola", "vestido_saia", "cinto", "meia_E", "meia_D", "sapato_E", "sapato_D"],
               pares={"braco_vestido": (["mao_E", "mao_D", "punho_E", "punho_D"], ["vestido_corpo"]), "braco_saia": (["mao_E", "mao_D"], ["vestido_saia"]), "chaves_saia": (["chaves"], ["vestido_saia"]), "veu_costas": (["veu_queda"], ["vestido_corpo"]), "cutelo_tampa": (["cutelo"], ["tampa"])},
               cobre={"perna_saia": (["meia_E", "meia_D"], ["vestido_saia"])}))


if __name__ == "__main__":
    A.principal(FICHA, sys.argv[1:])
