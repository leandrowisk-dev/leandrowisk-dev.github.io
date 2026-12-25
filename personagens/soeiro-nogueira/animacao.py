"""Animações do Soeiro (setor Animador): oito ações a 30 fps, iguais nas duas versões. Código comum em
../camponeses/comum/animacao.py.

    python3 personagens/soeiro-nogueira/animacao.py base TRAB                  # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py bracos TRAB [ação ...]                                     # ombro, cotovelo e punho dentro do alcance humano
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão

A vara é a "arma" da biblioteca comum: presa à mão direita, corre nela por `pegaR` (mm do pé da vara ao centro da palma). A esquerda vive
solta (`livreL`), com o polegar na corda. As duas tiras do pano são um peso num fio com arrasto do ar, em `pano`.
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
from comum import animacao as A, articulado as AR, pouso  # noqa: E402
from comum.animacao import P, Canais, onda, passada, quat, suave, tr, vez  # noqa: E402


def pega(s):
    """Ponto do eixo da vara a s mm do pé, no referencial dela (m)."""
    return np.array([PR.ponto(float(x)) for x in np.atleast_1d(s)]) / 1000


def dedos(d, polegar=(0, 0, 0)):
    """Postura solta da mão: três dobras por dedo e o polegar."""
    return [x for n in A.Corpo.NOMES for x in d[n]] + list(polegar)


NA_CORDA = dedos({"Index": (26, 34, 16), "Middle": (30, 38, 18), "Ring": (32, 40, 18), "Pinky": (34, 40, 18)})
SOLTA = dedos({"Index": (18, 26, 14), "Middle": (24, 30, 16), "Ring": (28, 32, 16), "Pinky": (32, 32, 16)}, (4, -6, 8))
ABERTA = dedos({"Index": (2, 8, 4), "Middle": (4, 10, 6), "Ring": (8, 14, 8), "Pinky": (12, 18, 10)}, (0, -8, 4))
MOLE = dedos({"Index": (7, 13, 8), "Middle": (9, 14, 8), "Ring": (9, 15, 9), "Pinky": (8, 14, 9)}, (2, -4, 4))
S0 = 680.
D0 = PE.D_VARA
PARADO = dict(quadril=(-.018, .012, -.014), sp0=(.7, 0, -1.4), sp1=(.7, 0, -1.4), sp2=(.6, 0, -1.2), pesc=(.4, 0, 5.0), cabeca=(3, 0, 9.0), ombL=(0, 6, 0), ombR=(0, -3, 0),
              peL=(.150, -.150), peR=(-.128, .034), girL=20, girR=14, pegaR=S0, livreL=1, mao_pesoL=1, mao_deL=NA_CORDA)
VEL = {"walk-loop": 1.15, "run-loop": 2.5}


# ==========================================================================
# Vara e pano
# ==========================================================================
def curto(a, b):
    """Giro mais curto de a para b (3, 3)."""
    a, b = A.nrm(np.asarray(a, float)), A.nrm(np.asarray(b, float))
    v = np.cross(a, b)
    n = np.linalg.norm(v)
    return np.eye(3) if n < 1e-9 else A.eixo_ang((v / n)[None], np.array([math.degrees(math.atan2(n, a @ b))]))[0]


def vara(C, *ks):
    """Poses-chave da vara: (quadro, onde está a palma direita, para onde aponta a ponta do pano). None = parado. `pegaR` já escrito: a vara corre na mão por ela."""
    pq, pp = C.padrao["arma_q"], C.padrao["arma_p"]
    R0 = A.de_quat(pq)
    d0, qs, ps, ant = R0[:, 2], [], [], pq
    for k in ks:
        R = R0 if k[1] is None else curto(d0, k[2]) @ R0
        q = quat(R[None])[0]
        q = -q if q @ ant < 0 else q
        ant = q
        qs.append((k[0], q))
        ps.append((k[0], R0 @ pega(S0)[0] + pp if k[1] is None else np.array(k[1], float)))
    C.chaves("arma_q", *qs)
    C.chaves("arma_p", *ps)
    C["arma_p"] = C["arma_p"] - vez(A.de_quat(C["arma_q"]), pega(C["pegaR"][:, 0]))


NO = np.array([0, 0, PR.Z_NO]) / 1000
FIO, ARRASTO = .357, 1.87                                                        # fio que dá 1,2 s de período; 1/m, que dá os 14 e os 50 graus do design a 1,15 e 2,5 m/s


def direcoes(K, ciclo, vel=0., ini=None, passos=16, brisa=None, fio=FIO, peso=9.8, cai=0.):
    """Para onde pendem as tiras: (T, 3), de um peso num fio preso em K(t), com arrasto do ar. `vel`: o ar que vem de frente (m/s)."""
    T, h = len(K), 1 / A.FPS / passos
    n = T - 1
    ar = np.tile([0, float(vel), 0], (T, 1)) + (0 if brisa is None else brisa)
    d = np.array([0, 0, -1.]) if ini is None else np.asarray(ini, float)
    x, v, out = K[0] + d * fio, (K[1] - K[0]) * A.FPS * (1 if ini is None else 0), np.zeros((T, 3))
    out[0], k0 = d, K[0]
    seq = [t for _ in range(5) for t in range(n)] if ciclo else list(range(n))
    for t in seq:
        a, b = K[t], K[t + 1]
        for s in range(passos):
            f = (s + 1) / passos
            w = ar[t] * (1 - f) + ar[t + 1] * f - v
            v = v + (np.array([0, 0, -peso]) + ARRASTO * w * np.linalg.norm(w) + .55 * w) * h
            y = x + v * h
            k = a * (1 - f) + b * f
            u = A.nrm(y - k)
            if cai and u[2] > .12:                                               # não fica de pé no ar: passa pouco da horizontal
                u = A.nrm(np.array([*(A.nrm(u[:2] + 1e-9) * math.sqrt(1 - .12 ** 2)), .12]))
            y = k + u * fio
            if cai:                                                              # a lã amortece o balanço em volta do nó
                y = k + A.nrm(y - k - ((y - k) - (x - k0)) * min(cai * h, 1)) * fio
            v, x, k0 = (y - x) / h, y, k
        out[t + 1] = A.nrm(x - b)
    if ciclo:
        out[0] = out[-1]
    return out


def torcoes(R, d, ciclo=False, volta0=0.):
    """Do prumo pedido ao giro do nó em volta da vara (rad) e à inclinação das tiras; com a vara a prumo o nó fica do lado em que estava."""
    v = vez(tr(R), d)
    T, volta, de = len(d), np.zeros(len(d)), np.zeros(len(d))
    a = volta0
    for rep in range(3 if ciclo else 1):
        for t in range(T):
            lado = math.hypot(v[t, 0], v[t, 1])
            w = min(max((lado - .06) / .20, 0), 1) * (1 if t == 0 and rep == 0 else .45)
            alvo = math.atan2(-v[t, 1], -v[t, 0])
            a += w * math.remainder(alvo - a, 2 * math.pi)
            volta[t] = a
            x = -(v[t, 0] * math.cos(a) + v[t, 1] * math.sin(a))
            de[t] = math.atan2(v[t, 2], max(x, .02))
    if ciclo:
        volta[-1] = volta[0]
    return volta, np.clip(de, -math.radians(82), math.radians(82))


def pano(c, M, C):
    """Escreve `sec_pano_1`, `A` e `B`. `C.pano`: dict(ciclo, vel, abre (T,), brisa, deita)."""
    k = dict(ciclo=False, vel=0., abre=None, brisa=None, sai=9)
    k.update(getattr(C, "pano", {}))
    T, iR = C.T, np.linalg.inv(c.m.rest["sec_arma"])
    Ma = M["sec_arma"] @ c.m.rest["sec_arma"]
    R, K = Ma[:, :3, :3], A.apl(Ma, NO)[:, 0]
    pi = getattr(c, "pano_idle", None)
    d = direcoes(K, k["ciclo"], k["vel"], None if k["ciclo"] else pi["d"][0], brisa=k["brisa"], **({} if k["ciclo"] else dict(fio=.24, peso=17., cai=10.)))        # nas ações curtas a lã cai mais depressa: o pano não fica no ar depois do gesto
    d2 = d.copy()                                                                # a metade de baixo vem dois quadros atrás
    q = np.arange(T)
    for j, w in ((1, .5), (2, .5)):
        d2 = d2 + w * (d[(q - j) % (T - 1)] if k["ciclo"] else d[np.maximum(q - j, 0)])
    d2 = A.nrm(d2)
    abre = np.full(T, 5.) if k["abre"] is None else k["abre"]
    if not k["ciclo"]:
        n = len(pi["d"]) - 1
        w = 1 - suave(0, 3, q) + (suave(T - 1 - k["sai"], T - 1, q) if k["sai"] > 0 else 0)
        j = np.where(q < T / 2, q % n, (q - (T - 1)) % n)
        d, d2 = A.nrm(d * (1 - w[:, None]) + pi["d"][j] * w[:, None]), A.nrm(d2 * (1 - w[:, None]) + pi["d2"][j] * w[:, None])
        abre = abre * (1 - w) + pi["abre"][j] * w
    if "chao" in k:                                                              # a vara caiu: as tiras batem no chão para lá da ponta e ficam
        w = suave(*k["chao"], q + 1)[:, None]
        fim = A.nrm(R[-1][:, 2] * [1, 1, 0]) * .997 + [0, 0, -.075]
        d, d2 = A.nrm(d * (1 - w) + fim * w), A.nrm(d2 * (1 - w) + (fim + [0, 0, .035]) * w)
        abre = abre * (1 - w[:, 0]) + 16 * w[:, 0]
        for x in (d, d2):                                                        # e não passam para baixo dele
            z = np.clip(np.maximum(x[:, 2], (.030 - K[:, 2]) / .62), -1, .5)
            x[:] = np.c_[A.nrm(x[:, :2] + 1e-9) * np.sqrt(1 - z ** 2)[:, None], z]
    v, de = torcoes(R, d, k["ciclo"], 0. if k["ciclo"] else pi["v"][0])
    if "chao" in k:
        z = R[-1].T @ np.array([0, 0, 1.])
        w = suave(k["chao"][0] - 4, k["chao"][1] - 3, q + 1)
        v = v + w * math.remainder(math.atan2(-z[1], -z[0]) - v[-1], 2 * math.pi)
        x = vez(tr(R), d)
        de = np.clip(np.arctan2(x[:, 2], np.maximum(-(x[:, 0] * np.cos(v) + x[:, 1] * np.sin(v)), .02)), -math.radians(86), math.radians(86))
    if not k["ciclo"] and k["sai"] > 0:                                          # volta ao lado em que o nó está no idle-loop
        w = suave(T - 1 - k["sai"] - 4, T - 1, q)
        v = v + w * (pi["v"][j] + 2 * math.pi * round((v[-1] - pi["v"][j][-1]) / (2 * math.pi)) - v)
        x = vez(tr(R), d)
        de = np.clip(np.arctan2(x[:, 2], np.maximum(-(x[:, 0] * np.cos(v) + x[:, 1] * np.sin(v)), .02)), -math.radians(82), math.radians(82))
    if k["ciclo"] and pi is None:
        c.pano_idle = dict(d=d, d2=d2, abre=abre, v=v)
    no = np.array([PR.X_NO, 0, PR.Z_NO]) / 1000
    g = lambda e, a: A.eixo_ang(np.array(e, float), np.degrees(a))  # noqa: E731
    L = A.afim(g((0, 0, 1), v), np.zeros((T, 3))) @ A.em_volta(g((0, 1, 0), de), no)
    M1 = Ma @ L                                                                  # referencial da vara, com o nó já virado
    M["sec_pano_1"] = M1 @ iR
    R1 = M1[:, :3, :3]
    v2 = vez(tr(R1), d2)                                                         # a metade de baixo no referencial da de cima: pende em -X, largura em Y
    fr, la = np.arctan2(v2[:, 2], np.maximum(-v2[:, 0], .05)), np.arctan2(v2[:, 1], np.maximum(-v2[:, 0], .05))
    for o, s in (("A", 1), ("B", -1)):
        piv = np.array(PR.PIVOS["sec_pano_" + o][0]) / 1000
        G = g((0, 0, 1), -la - s * np.radians(abre) / 2) @ g((0, 1, 0), fr)
        M["sec_pano_" + o] = M1 @ A.em_volta(G, piv) @ iR


def chapeu_cai(c, M, sai, bate, para):
    """O chapéu solta-se da cabeça em `sai`, cai para trás, bate no chão de aba em `bate`, tomba para o outro lado e assenta em `para`."""
    m, q = c.m, np.arange(1, len(M["sec_chapeu"]) + 1)
    piv = np.array(PE.CHAPEU)
    H = M[P + "Head"]
    p0, R0 = A.apl(H, piv)[:, 0], H[:, :3, :3]
    v = np.unique(np.r_[m.verts("chapeu")])
    aba = m.V[v] - piv
    cab, eixo = A.apl(H, np.asarray(m.cab[P + "Head"]))[-1, 0], A.nrm((H[-1, :3, :3] @ np.array([0, 0, 1.])) * [1, 1, 0])
    tras = np.array([-eixo[1], eixo[0], 0])
    alvo = cab * [1, 1, 0] + eixo * .34 + tras * .36
    t = np.clip((q - sai) / (bate - sai), 0, 1)
    i = sai - 1
    vz = 0.25
    dt = (bate - sai) / A.FPS
    zf = .085
    a = 2 * (p0[i, 2] + vz * dt - zf) / dt ** 2
    p = p0[i] * (1 - t[:, None]) + alvo * t[:, None]
    p[:, 2] = p0[i, 2] + vz * t * dt - .5 * a * (t * dt) ** 2
    g = A.AB.Curva([(sai, [0.]), (bate, [1.]), (para, [1.]), (len(q), [1.])])
    w = np.array([g(x)[0] for x in q])
    incl = A.AB.Curva([(sai, [40.]), (bate, [26.]), (bate + (para - bate) * .45, [-9.]), (bate + (para - bate) * .75, [3.]), (para, [0.]), (len(q) + 1, [0.])])
    chato = A.eixo_ang(np.broadcast_to(eixo, (len(q), 3)), np.array([incl(x)[0] for x in q])) @ A.eixo_ang((0, 0, 1), np.full(len(q), 140.))
    R = A.slerp(np.broadcast_to(R0[i], chato.shape), chato, w)
    solto = q > sai
    z = (np.einsum("tij,nj->tni", R, aba)[..., 2]).min(1)
    k = suave(bate - 1, bate, q)
    p[:, 2] = np.maximum(p[:, 2], .003 - z) * (1 - k) + (.003 - z) * k
    N = A.afim(R, p - vez(R, np.broadcast_to(piv, p.shape)))
    M["sec_chapeu"] = np.where(solto[:, None, None], N, M["sec_chapeu"])


def mao_por_cima(c, M, l, e):
    """Entre duas chaves do braço solto a mão ainda roçava por baixo do chão: o braço inteiro sobe pelo ombro o que faltar."""
    T, v = len(M[P + "Hips"]), c.m.verts("mao_" + e, "manga_" + e)
    N = dict(M)
    for n in c.m.ossos:
        if n not in N:
            N[n] = N[c.m.pai[n]]
    z = c.m.pele_lote(N, v)[..., 2].min(1)
    falta = np.maximum(.003 - z, 0) * (np.arange(T) > 38)
    falta = np.maximum(A.gauss(falta, .6), falta)
    o, h = A.apl(M[P + l + "Shoulder"], c.m.cab[P + l + "Arm"])[:, 0], A.apl(M[P + l + "Hand"], c.m.cab[P + l + "HandMiddle1"])[:, 0]
    d = (h - o) * [1, 1, 0]
    G = A.eixo_ang(np.cross(d, [0, 0, 1.]) + 1e-9, np.degrees(np.arctan2(falta, np.maximum(np.linalg.norm(d, axis=1), .15))))
    D = A.afim(G, o - vez(G, o))
    for n in c.m.ossos:
        if n.startswith(P + l) and n != P + l + "Shoulder" and not any(k in n for k in ("Leg", "Foot", "Toe")) and n in M:
            M[n] = D @ M[n]


def montado(c, M, C):
    """Depois dos braços: chapéu com a cabeça e as tiras do pano."""
    if hasattr(C, "solto"):
        AR.aplicar(c, M, C)
        mao_por_cima(c, M, "Left", "E")
    M["sec_chapeu"] = M[P + "Head"].copy()
    if hasattr(C, "chapeu"):
        chapeu_cai(c, M, *C.chapeu)
    pano(c, M, C)
    if hasattr(C, "depois"):
        C.depois(c, M, C)


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """Respira pelo peito, o peso todo no pé bom; no meio a cabeça corre os homens da esquerda para a direita, contando com o queixo."""
    T = 100
    C = Canais(T, c.f.parado)
    z, ar = np.zeros(T), onda(T, (2, 1, -.22))
    C.soma("quadril", np.c_[onda(T, (1, -.007, .05)), onda(T, (1, .004, .25)), -.0015 + .0012 * ar])
    C.soma("quadril_r", np.c_[-.3 * ar, onda(T, (1, .7, .05)), onda(T, (1, .7, .1))])
    C.soma("sp0", np.c_[-.4 * ar, onda(T, (1, -.4, .02)), onda(T, (1, -.3, .05))])
    C.soma("sp1", np.c_[-.8 * onda(T, (2, 1, -.25)), onda(T, (1, -.3, -.02)), z])
    C.soma("sp2", np.c_[-.7 * onda(T, (2, 1, -.28)), onda(T, (1, -.2, -.04)), onda(T, (1, -.6, .02))])
    C.soma("ombL", np.c_[z, -.8 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, .9 * onda(T, (2, 1, -.30)), z])
    conta = C.curva((1, 0), (36, 0), (42, 13), (45, 13), (49, 4), (52, 4), (56, -7), (59, -7), (64, -20), (69, -20), (84, 0), (100, 0))        # quatro homens, um a um
    queixo = C.curva((1, 0), (40, 0), (43, 3.2), (47, 0), (50, 3.2), (54, 0), (57, 3.2), (61, 0), (66, 3.8), (72, 0), (100, 0))
    C.soma("pesc", np.c_[.7 * onda(T, (2, 1, -.32)) + .3 * queixo, z, .38 * conta])
    C.soma("cabeca", np.c_[.5 * onda(T, (2, 1, -.36)) + .7 * queixo, z, .62 * conta])
    C.pano = dict(ciclo=True, brisa=np.c_[onda(T, (2, .32, .1), (3, .12, .4)), onda(T, (1, .2, 0), (2, .28, .3)), z])
    return C


def quadril_no_lugar(c, C, liso=1.2, faixa=(-.13, .05), dura=(4, 20), boa=5, media=-.02):
    """Num ciclo, acha a altura do quadril de cada quadro: a perna esquerda fica quase reta (`dura`: graus do joelho), a direita nunca estica de todo, e o corpo sobe e desce liso."""
    g = np.arange(faixa[0], faixa[1] + 1e-6, .004)
    T, L = C.T, []
    z0 = C["quadril"].copy()
    for h in g:
        C["quadril"] = z0 + [0, 0, h]
        r = c.corpo(C)[2]
        e, d = r["Left"], r["Right"]
        ar = C["altL"][:, 0] > 1e-4
        L.append((np.maximum(e["joelho"] - dura[1] - 5 * ar, 0) / 4) ** 2 + (np.maximum(dura[0] - e["joelho"], 0) / 2) ** 2 + (np.maximum(boa - d["joelho"], 0) / 2) ** 2 + (e["falta_pe"] / 2) ** 2 + (d["falta_pe"] / 2) ** 2 + (np.maximum(e["perna"] - .996, 0) * 900) ** 2 + (np.maximum(d["perna"] - .996, 0) * 900) ** 2 + ((h - media) / .05) ** 2)
    L = np.array(L)[:, :-1]                                                      # (n, T - 1), ciclo
    i = L.argmin(0)
    from scipy.optimize import minimize
    from scipy.interpolate import RectBivariateSpline
    F = RectBivariateSpline(g, np.arange(T - 1), L, kx=1, ky=1)
    t = np.arange(T - 1)

    def f(x):
        a = np.roll(x, -1) - 2 * x + np.roll(x, 1)
        return F.ev(np.clip(x, g[0], g[-1]), t).sum() + liso * (a / .0025) ** 2 @ np.ones(T - 1)
    x = minimize(f, A.gauss(np.r_[g[i], g[i][:1]], 2.0, True)[:-1], method="L-BFGS-B", options=dict(maxiter=300, maxfun=60000)).x
    x = np.r_[x, x[:1]]
    C["quadril"] = z0 + np.c_[np.zeros((T, 2)), x]
    r = c.corpo(C)[2]
    print("   quadril (mm):", np.round(C["quadril"][:, 2] * 1000).astype(int).tolist())
    print("   joelho esquerdo:", np.round(r["Left"]["joelho"]).astype(int).tolist(), "falta", round(float(r["Left"]["falta_pe"].max()), 1))
    print("   joelho direito:", np.round(r["Right"]["joelho"]).astype(int).tolist(), "falta", round(float(r["Right"]["falta_pe"].max()), 1))


def andar(c):
    """A esquerda não dobra: sobe a bacia desse lado e vai por fora; o corpo cai para o pé bom e passa por cima da dura. A vara não sai do ombro."""
    T = 36
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    passada(C, "R", 0, v, .57, .075, -.115, .085, 9, -44, -50, fora=12, abre=.006)
    passada(C, "L", .50, v, .47, -.060, .140, .028, 10, -8, 4, fora=20, abre=.080)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               1 = um lado (direita no chão em .0-.6), 2 = cada passo
    C["quadril"] = np.c_[-.012 - .026 * k(1, .32), .006 * k(2, .1), z - .030]
    C["quadril_r"] = np.c_[2 + 1.0 * k(2, .16), -1.0 - 5.0 * k(1, .28), 9.0 * k(1, .02)]
    C["sp0"] = np.c_[1.4 + .8 * k(2, .20), .3 + 2.4 * k(1, .28), -1.4 - 4.0 * k(1, .05)]
    C["sp1"] = np.c_[1.4 + 1.0 * k(2, .24), .3 + 2.6 * k(1, .30), -1.4 - 4.2 * k(1, .08)]
    C["sp2"] = np.c_[1.2 + .8 * k(2, .28), 1.4 * k(1, .34), -1.2 - 2.4 * k(1, .11)]
    C["pesc"] = np.c_[.5 - 1.0 * k(2, .30), -.6 * k(1, .34), 1.8 + 2.0 * k(1, .13)]
    C["cabeca"] = np.c_[1 - 1.3 * k(2, .36), -.8 * k(1, .38), 2.2 + 2.0 * k(1, .16)]
    C["ombL"] = np.c_[z, 6 + 1.0 * k(2, .30), 2.0 * k(1, .13)]
    C["ombR"] = np.c_[z, -3 - 1.2 * k(2, .30), 1.5 * k(1, .13)]
    C.soma("arma_p", np.c_[z, z, -.004 * k(2, .22)])
    C.pano = dict(ciclo=True, vel=v, abre=8 + 3 * k(2, .3))
    quadril_no_lugar(c, C)
    return com_couro(c, c.ciclo(C, vento=np.tile([0, 1.1, 0.], (T, 1))), peso=2.5)


def correr(c):
    """Trote de coxo: salta do pé bom, a dura varre por fora e bate; a esquerda largou a corda e balança para equilibrar."""
    T = 22
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    passada(C, "R", 0, v, .40, .050, -.110, .15, 4, -42, -60, fora=12, abre=.012)
    passada(C, "L", .5, v, .32, -.060, .150, .060, 6, -14, -8, fora=20, abre=.110)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.010 - .022 * k(1, .22), .012 * k(2, .1), z - .050]
    C["quadril_r"] = np.c_[6 + 2.0 * k(2, .18), -1.0 - 5.0 * k(1, .22), 10 * k(1, .02)]
    C["sp0"] = np.c_[4 + 1.6 * k(2, .24), .3 + 2.4 * k(1, .22), -1.4 - 4.8 * k(1, .05)]
    C["sp1"] = np.c_[4 + 2.0 * k(2, .30), .3 + 2.6 * k(1, .25), -1.4 - 5.4 * k(1, .09)]
    C["sp2"] = np.c_[3 + 1.6 * k(2, .36), 1.2 * k(1, .28), -1.2 - 3.6 * k(1, .13)]
    C["pesc"] = np.c_[-4 - 1.8 * k(2, .36), -.8 * k(1, .3), 1.8 + 3 * k(1, .14)]
    C["cabeca"] = np.c_[-9 - 1.8 * k(2, .42), -.8 * k(1, .34), 2.2 + 3 * k(1, .18)]
    C["ombL"] = np.c_[z, 3 + 2 * k(2, .30), 5.0 * k(1, .10)]
    C["ombR"] = np.c_[z, -3 - 2.0 * k(2, .30), 2 * k(1, .13)]
    C.soma("arma_p", np.c_[z, z, -.008 * k(2, .24)])
    g = -3.2 * np.exp(-((np.arange(1, T + 1) - 14.5) / 2.2) ** 2)          # a barra sobe na frente: o pé da vara afasta-se dela, em volta do ombro
    G, o = A.eixo_ang((1, 0, 0), g), np.array([-.20, -.18, 1.42])
    C["arma_p"], C["arma_q"] = o + vez(G, C["arma_p"] - o), quat(G @ A.de_quat(C["arma_q"]))
    vai = k(1, .06)                                                               # +1 = braço esquerdo à frente (perna direita atrás)
    C["maoL"] = np.c_[.395 + .015 * k(1, .3), -.13 - .20 * vai, 1.085 + .06 * vai + .015 * k(2, .3)]
    C["dedL"] = A.nrm(np.c_[-.18 - .10 * vai, -.72 - .10 * vai, -.62 + .42 * vai])
    C["palL"] = A.nrm(np.c_[z - .92, z + .12, z - .28])
    C["mao_deL"] = np.tile(np.array(SOLTA, float), (T, 1))
    C.pano = dict(ciclo=True, vel=v, abre=14 + 6 * k(2, .3))
    quadril_no_lugar(c, C, liso=.5, dura=(5, 26), boa=12, media=-.02)
    return com_couro(c, c.ciclo(C, vento=np.tile([0, 5.0, 0.], (T, 1))))


MIRA = (-.338, -.900, .276)                                                      # a vara no acerto, da mão para a ponta


def mao_livre(C, *ks):
    """Mão esquerda: 1 = fora da vara. Chaves (quadro, valor)."""
    C["livreL"] = C.curva(*ks)[:, None]
    C["mao_pesoL"] = C["livreL"].copy()


def atacar(c):
    """Aviso: a vara sobe do ombro para cima dele, a duas mãos, e o corpo abre para a direita, deita-se para trás e senta no pé bom. A bacia arranca dois quadros antes dos braços,
    o pé bom passa à frente, o corpo cai em cima dele e a vara bate de cima, em diagonal, no ombro do outro. A perna fraca fica atrás, a escorar. O choque segura três quadros, com a vara a tremer."""
    T = 45
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (-.024, .040, -.030)), (8, (-.056, .128, -.070)), (13, (-.062, .140, -.078)), (15.3, (-.064, .142, -.082)), (17, (-.066, .078, -.066)), (19, (-.074, -.110, -.048)), (21, (-.092, -.272, -.100)), (22, (-.094, -.284, -.112)), (24.5, (-.094, -.282, -.110)), (29, (-.078, -.215, -.080)), (35, (-.038, -.045, -.036)), (41, (-.019, .010, -.015)), (43.5, None), (T, None))
    C.chaves("quadril_r", (1, None), (4, (0, 0, -6)), (8, (-4, 1, -17)), (15.5, (-5, 1, -21)), (17.4, (-2, 1, -14)), (19, (4, 0, -1)), (21, (9, 0, 14)), (24.5, (9, 0, 15)), (32, (3, 0, 6)), (41, None), (T, None))
    for n, g, w in (("sp0", 1.0, .9), ("sp1", 1.0, 1.0), ("sp2", .9, 1.1)):
        C.chaves(n, (1, None), (4, (-1.4 * g, 0, -3.5 * w)), (8, (-3.8 * g, -2 * g, -8.5 * w)), (13, (-4.0 * g, -2.6 * g, -9.6 * w)), (17.2, (-4.3 * g, -3 * g, -10.6 * w)), (19.3, (2 * g, 0, -2 * w)), (21, (8.2 * g, 0, 6.4 * w)), (22, (8.9 * g, 0, 6.8 * w)), (24.5, (8.7 * g, 0, 6.8 * w)), (32, (4 * g, 0, 2 * w)), (41, None), (T, None))
    C.chaves("pesc", (1, None), (3.5, (-1, 0, 6)), (8, (5, 1, 18)), (17, (6, 2, 22)), (19.3, (0, 0, 6)), (21, (-9, 0, -12)), (24.5, (-9, 0, -13)), (33, (-2, 0, -2)), (41, None), (T, None))
    C.chaves("cabeca", (1, None), (3.5, (-4, 0, 7)), (8, (7, 1, 24)), (17, (8, 2, 29)), (19.3, (-2, 0, 8)), (21, (-15, 0, -17)), (24.5, (-15, 0, -19)), (33, (-4, 0, -3)), (41, None), (T, None))
    C.chaves("ombR", (1, None), (7, (0, 9, -8)), (17, (0, 10, -9)), (19, (0, 9, 6)), (21, (0, -2, 14)), (24.5, (0, -3, 14)), (33, (0, -2, 4)), (41, None), (T, None))
    C.chaves("ombL", (1, None), (7, (0, 2, -14)), (17, (0, 1, -15)), (19, (0, -2, -10)), (21, (0, 3, 6)), (24.5, (0, 4, 6)), (32, (0, 6, 0)), (41, None), (T, None))
    x, y = PARADO["peR"]
    C.chaves("peR", (1, None), (2.6, None), (6.6, (x - .025, y + .150)), (16, (x - .025, y + .150)), (20, (-.160, -.480)), (30, (-.160, -.480)), (37.4, None), (T, None))
    C.chaves("girR", (1, None), (2.6, None), (6.6, 34), (16, 34), (20, 6), (30, 6), (37.4, None), (T, None))
    C.chaves("altR", (1, 0), (2.6, 0), (4.6, .035), (6.6, 0), (16, 0), (18, .075), (20, 0), (30, 0), (33.8, .050), (37.4, 0), (T, 0))
    C.chaves("incR", (1, 0), (2.6, 0), (4.2, -9), (6.2, 5), (7.2, 0), (14.5, 0), (16.6, -14), (17.8, -10), (19.6, 13), (20.6, 0), (28.5, 0), (31.5, -13), (36.4, 6), (38, 0), (T, 0))

    C.chaves("pegaR", (1, None), (2.6, 690), (7.6, 1235), (8.6, 1250), (28, 1250), (31, 1160), (37.5, 700), (39, S0), (T, None))
    C["pegaL"] = np.full((T, 1), 770.)
    vara(C, (1, None), (3, (-.160, -.262, 1.295), (-.20, .47, .858)), (5.5, (-.255, -.100, 1.575), (-.36, .45, .82)), (8, (-.375, .062, 1.655), (-.585, .440, .68)), (13, (-.392, .090, 1.642), (-.615, .485, .620)), (17, (-.400, .086, 1.636), (-.635, .520, .570)),
         (18.2, (-.315, -.190, 1.765), (-.60, .16, .78)), (19.3, (-.130, -.525, 1.655), (-.50, -.22, .84)), (20.2, (.040, -.640, 1.375), (-.40, -.72, .57)), (21, (.105, -.632, 1.175), MIRA), (22, (.130, -.634, 1.128), (-.300, -.945, .130)), (23, (.128, -.634, 1.140), (-.300, -.935, .185)), (24, (.128, -.634, 1.133), (-.300, -.940, .155)), (25.2, (.126, -.633, 1.138), (-.302, -.935, .180)),
         (28, (.085, -.620, 1.210), (-.350, -.800, .430)), (30.6, (-.015, -.550, 1.295), (-.45, -.25, .86)), (32.8, (-.110, -.465, 1.350), (-.32, .02, .95)), (35, (-.160, -.320, 1.380), (-.25, .20, .945)), (38.5, (-.150, -.276, 1.252), (-.205, .47, .858)), (40, (-.141, -.277, 1.216), (-.20, .488, .849)), (42.4, None), (T, None))
    C.chaves("segue", (1, 1), (4, 0), (37, 0), (42, 1), (T, 1))
    mao_livre(C, (1, 1), (4, 1), (8, 0), (29.5, 0), (34, 1), (T, 1))
    C.chaves("maoL", (1, None), (4, (.09, -.28, 1.17)), (8, (-.09, -.25, 1.40)), (29, (.28, -.26, 1.12)), (34, (.27, -.29, 1.13)), (39, None), (T, None))
    C.chaves("mao_deL", (1, None), (4, ABERTA), (32, ABERTA), (38, None), (T, None))
    C["soltaL"] = C.curva((1, 0), (4, 20), (7, 26), (8.6, 0), (28.5, 0), (30, 26), (36, 0), (T, 0))[:, None]
    C["soltaR"] = C.curva((1, 0), (2, 0), (3.4, 10), (7, 10), (8.6, 0), (28, 0), (30, 10), (37, 10), (39.5, 0), (T, 0))[:, None]
    q = np.arange(1, T + 1)
    C.pano = dict(abre=5 + 16 * suave(18, 22, q) * (1 - suave(26, 36, q)))
    firme(c, C, 40.)
    return com_couro(c, c.acao(C, entra=3, sai=4, sai_panos=6, entra_panos=3, humano=4, liso=10, lat=(-60, 80), solto=np.array([110., 12, 70]), dobra=48, largo="LR"), 6, 40.)


def apanhar(c):
    """O ombro de couro leva o golpe: vira-o para ele em três quadros, recua no pé bom, a vara salta na almofada e bate de volta."""
    T = 16
    C = Canais(T, c.f.parado)
    x, y = PARADO["peR"]
    C.chaves("quadril", (1, None), (3.5, (-.030, .040, -.036)), (6, (-.030, .058, -.046)), (9, (-.026, .046, -.034)), (14, None), (T, None))
    C.chaves("quadril_r", (1, None), (3.5, (-3, -1, 9)), (6.5, (0, -1, 7)), (10, (1, 0, 3)), (15, None), (T, None))
    for n, w in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (3.6, (-2 * w, -2 * w, 7 * w)), (6.5, (5 * w, -2.5 * w, 5.5 * w)), (10, (3 * w, -1 * w, 2 * w)), (15, None), (T, None))
    C.chaves("ombR", (1, None), (3.4, (0, 12, 12)), (7, (0, 9, 10)), (11, (0, -1, 3)), (15, None), (T, None))
    C.chaves("ombL", (1, None), (3.4, (0, 1, 6)), (8, (0, 3, 4)), (14, None), (T, None))
    C.chaves("pesc", (1, None), (3.2, (6, -1, -2)), (6.5, (8, -3, -6)), (10, (3, -1, -1)), (15, None), (T, None))
    C.chaves("cabeca", (1, None), (3.2, (9, 1, -2)), (6.5, (7, -3, -8)), (10, (0, -1, -1)), (15, None), (T, None))
    C.chaves("peR", (1, None), (2, None), (5.5, (x - .008, y + .060)), (9.5, (x - .008, y + .060)), (13.5, None), (T, None))
    C.chaves("altR", (1, 0), (2, 0), (3.7, .030), (5.5, 0), (9.5, 0), (11.5, .026), (13.5, 0), (T, 0))
    C.chaves("incR", (1, 0), (2, 0), (3.6, -10), (6, 0), (9.2, 0), (11, -8), (13, 4), (14, 0), (T, 0))
    pq, pp = C["arma_q"].copy(), C["arma_p"].copy()
    salta = C.curva((1, 0), (2.4, 0), (4.2, 1), (6.4, 0), (7.8, .32), (9.2, 0), (T, 0))
    C["arma_p"] = pp + salta[:, None] * np.array([-.006, -.022, .036])
    C["arma_q"] = quat(A.eixo_ang((1, 0, 0), 4.0 * salta) @ A.de_quat(pq))
    return com_couro(c, c.acao(C, entra=2, sai=4, sai_panos=5, entra_panos=2, humano=4), 5)


def alertar(c):
    """Avistou-o: a cabeça larga os homens e vira de estalo para o inimigo, o corpo recua um palmo com o susto; logo o pé bom entra, a vara cai do ombro para a frente e fica apontada à garganta dele, com o pano entre os dois."""
    T = 36
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (-.022, .058, -.012)), (6, (-.022, .056, -.018)), (12, (-.004, -.052, -.074)), (14.5, (-.004, -.046, -.066)), (23, (-.004, -.047, -.068)), (30, (-.014, .000, -.030)), (34, None), (T, None))
    C.chaves("quadril_r", (1, None), (4, (-4, 0, -1)), (6, (-3, 0, -3)), (12, (5, 0, -13)), (23, (5, 0, -13)), (32.5, None), (T, None))
    for n, w in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (4, (-4 * w, 0, 0)), (6.5, (-3 * w, 0, -2 * w)), (12.5, (4.5 * w, 0, -7 * w)), (15, (4 * w, 0, -7 * w)), (23, (4 * w, 0, -7 * w)), (32.5, None), (T, None))
    C.chaves("pesc", (1, None), (3.8, (-7, 0, .5)), (6.5, (-5, 0, 2.5)), (12, (6, 0, 14)), (23, (6, 0, 14)), (32, None), (T, None))
    C.chaves("cabeca", (1, None), (3.8, (-11, 0, .5)), (6.5, (-8, 0, 3.5)), (12, (-20, 0, 19)), (23, (-20, 0, 19)), (32, None), (T, None))
    C.chaves("ombL", (1, None), (4, (0, -8, -4)), (7, (0, -6, -8)), (12.5, (0, 0, -16)), (23, (0, 1, -16)), (32, None), (T, None))
    C.chaves("ombR", (1, None), (4, (0, 11, 2)), (7, (0, 10, 0)), (12.5, (0, 1, -4)), (23, (0, 0, -4)), (32, None), (T, None))
    x, y = PARADO["peR"]
    # recua o pé bom e abre a base: a dura, à frente, não sai do lugar
    C.chaves("peR", (1, None), (4.5, None), (9.5, (x - .070, y + .120)), (25, (x - .070, y + .120)), (30.5, None), (T, None))
    C.chaves("girR", (1, None), (4.5, None), (9.5, 38), (25, 38), (30.5, None), (T, None))
    C.chaves("altR", (1, 0), (4.5, 0), (7.2, .050), (9.5, 0), (25, 0), (27.8, .035), (30.5, 0), (T, 0))
    C.chaves("incR", (1, 0), (4.5, 0), (6.3, -10), (8.8, 6), (10.2, 0), (24.5, 0), (26.6, -8), (29.8, 5), (31.2, 0), (T, 0))
    C.chaves("pegaR", (1, None), (5, 700), (11, 1090), (12, 1100), (23.5, 1100), (31, 700), (32.5, S0), (T, None))
    C["pegaL"] = np.full((T, 1), 1500.)
    vara(C, (1, None), (4, (-.165, -.225, 1.310), (-.20, .44, .875)), (6.3, (-.310, -.260, 1.280), (-.06, .16, .985)), (7.7, (-.365, -.230, 1.225), (.15, -.24, .96)), (9, (-.335, -.185, 1.170), (.13, -.58, .80)), (12, (-.255, -.105, 1.120), (.235, -.895, .378)), (13.5, (-.250, -.100, 1.130), (.250, -.870, .420)), (23, (-.250, -.102, 1.128), (.250, -.873, .414)),
         (26.4, (-.320, -.185, 1.180), (.12, -.60, .79)), (28, (-.365, -.230, 1.235), (.14, -.20, .97)), (29.6, (-.290, -.270, 1.270), (-.09, .16, .98)), (32, (-.150, -.262, 1.240), (-.205, .47, .858)), (33.5, None), (T, None))
    C.chaves("segue", (1, 1), (4, 0), (30, 0), (34, 1), (T, 1))
    mao_livre(C, (1, 1), (9, 1), (12, 0), (23.6, 0), (28.4, 1), (T, 1))
    C.chaves("maoL", (1, None), (4, (.215, -.250, 1.170)), (7, (.10, -.38, 1.20)), (10, (-.10, -.43, 1.26)), (24, (-.12, -.46, 1.30)), (28, (.06, -.42, 1.24)), (33, None), (T, None))
    C.chaves("dedL", (1, None), (5, (-.5, -.80, .1)), (11, (-.85, -.40, .1)), (25, (-.85, -.40, .1)), (31, None), (T, None))
    C.chaves("mao_deL", (1, None), (5, ABERTA), (27, ABERTA), (32, None), (T, None))
    C["soltaL"] = C.curva((1, 0), (5, 14), (10.4, 24), (12.4, 0), (23, 0), (24.6, 26), (31, 0), (T, 0))[:, None]
    C["soltaR"] = C.curva((1, 0), (4, 0), (6, 9), (10.5, 9), (12.4, 0), (23, 0), (25, 9), (30, 9), (33, 0), (T, 0))[:, None]
    C.pano = dict(sai=8)
    firme(c, C)
    return com_couro(c, c.acao(C, entra=2, sai=3, sai_panos=6, entra_panos=2, humano=4, liso=10, lat=(-60, 80), solto=np.array([110., 12, 70]), dobra=48, largo="LR"), 6)


def ordenar(c):
    """Bate a vara duas vezes no chão, ergue-a a prumo com o peito aberto e o pano a encher, e aponta o alvo. A ordem vale no 36."""
    T = 58
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (5, (-.024, .010, -.012)), (8, (-.030, .000, -.034)), (10.5, (-.028, .004, -.016)), (13, (-.030, -.002, -.036)), (16, (-.026, .006, -.030)), (22, (-.012, -.008, .000)), (29, (-.012, -.006, -.002)), (31.5, (-.016, .010, -.010)), (35.5, (-.022, -.052, -.050)), (45, (-.022, -.050, -.048)), (54, None), (T, None))
    C.chaves("quadril_r", (1, None), (8, (2, 0, -3)), (13, (2, 0, -4)), (22, (-3, 0, -3)), (30, (-4, 0, -5)), (35.5, (5, 0, 8)), (45, (5, 0, 8)), (55, None), (T, None))
    for n, w in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (5.5, (-1 * w, 0, -1 * w)), (8.2, (3 * w, 0, -2.4 * w)), (10.6, (.5 * w, 0, -2 * w)), (13.2, (3.4 * w, 0, -2.6 * w)), (16, (2 * w, 0, -2.4 * w)), (22.5, (-4 * w, 3 * w, -1 * w)), (30, (-5 * w, 3 * w, -3 * w)), (35.8, (3.4 * w, 0, 5 * w)), (45, (3 * w, 0, 5 * w)), (55, None), (T, None))
    C.chaves("pesc", (1, None), (6, (2, 0, 2)), (13, (4, 0, 5)), (22, (-6, -2, 3)), (30, (-6, -2, 5)), (35.5, (-1, 0, -9)), (45, (-1, 0, -9)), (55, None), (T, None))
    C.chaves("cabeca", (1, None), (6, (1, 0, 3)), (8.6, (5, 0, 5)), (10.6, (0, 0, 5)), (13.6, (5, 0, 5)), (22, (-10, -2, 4)), (30, (-10, -2, 6)), (35.5, (-7, 0, -13)), (45, (-7, 0, -13)), (55, None), (T, None))
    C.chaves("ombR", (1, None), (8, (0, -2, 4)), (13, (0, -2, 4)), (22, (0, 24, 4)), (30, (0, 24, 2)), (35.5, (0, 9, 18)), (45, (0, 8, 18)), (54, None), (T, None))
    C.chaves("ombL", (1, None), (8, (0, 5, 0)), (13, (0, 5, 0)), (22, (0, -6, 12)), (30, (0, -6, 13)), (36, (0, 3, 8)), (45, (0, 4, 8)), (54, None), (T, None))
    C.chaves("pegaR", (1, None), (2.5, 690), (6.5, 1090), (8, 1100), (47, 1100), (53, 700), (54.5, S0), (T, None))
    prumo = (-.012, -.02, .9997)
    vara(C, (1, None), (3, (-.200, -.285, 1.270), (-.19, .36, .912)), (6, (-.325, -.235, 1.200), (-.06, .06, .996)), (8, (-.330, -.200, 1.1005), prumo), (9, (-.330, -.200, 1.1005), prumo), (11, (-.330, -.202, 1.162), prumo), (13, (-.330, -.200, 1.1005), prumo), (14.5, (-.330, -.200, 1.1005), prumo),
         (18, (-.385, -.330, 1.440), (-.02, -.02, .9996)), (23, (-.340, -.240, 2.000), (0, -.02, .9998)), (26, (-.340, -.238, 2.010), (0, -.01, .9999)), (30, (-.345, -.215, 2.000), (-.01, .06, .998)), (32.6, (-.440, -.425, 1.820), (.13, -.42, .898)), (35, (-.415, -.490, 1.530), (.06, -.980, .19)), (36, (-.415, -.505, 1.495), (.075, -.983, .165)), (38, (-.415, -.500, 1.500), (.075, -.981, .178)),
         (46, (-.415, -.498, 1.498), (.075, -.982, .174)), (48.6, (-.440, -.485, 1.420), (.22, -.60, .77)), (50.2, (-.390, -.440, 1.390), (.09, -.22, .97)), (51.8, (-.285, -.330, 1.360), (-.17, .06, .98)), (54, (-.150, -.264, 1.240), (-.205, .465, .861)), (55.5, None), (T, None))
    C.chaves("segue", (1, 1), (4, 0), (52, 0), (56, 1), (T, 1))
    C.chaves("maoL", (1, None), (14, None), (18, (.33, -.27, 1.14)), (23, (.560, -.170, 1.270)), (30, (.575, -.140, 1.290)), (36, (.44, -.02, 1.03)), (45, (.44, -.02, 1.02)), (50, (.33, -.20, 1.08)), (54.5, None), (T, None))
    C.chaves("dedL", (1, None), (14, None), (18, (.3, -.8, -.4)), (23, (.86, -.45, .22)), (30, (.88, -.42, .24)), (36, (.35, -.25, -.90)), (45, (.35, -.25, -.90)), (50, (-.2, -.7, -.6)), (54.5, None), (T, None))
    C.chaves("palL", (1, None), (14, None), (18, (-.4, -.5, -.7)), (23, (.30, -.86, .30)), (30, (.30, -.88, .28)), (36, (-.90, -.10, -.35)), (45, (-.90, -.10, -.35)), (54.5, None), (T, None))
    C.chaves("mao_deL", (1, None), (13, None), (20, ABERTA), (30, ABERTA), (36, SOLTA), (46, SOLTA), (54, None), (T, None))
    C["soltaR"] = C.curva((1, 0), (2, 0), (3.6, 9), (6.4, 9), (8, 0), (46.5, 0), (48.5, 9), (52.5, 9), (55, 0), (T, 0))[:, None]
    q = np.arange(1, T + 1)
    C.pano = dict(abre=5 + 35 * suave(20, 27, q) * (1 - suave(31, 36, q)) + 4 * np.sin(q * .9) * suave(22, 27, q) * (1 - suave(31, 36, q)), sai=8)
    firme(c, C)
    return com_couro(c, c.acao(C, entra=3, sai=4, sai_panos=8, entra_panos=3, humano=4, liso=10, lat=(-60, 180), solto=np.array([110., 14, 90]), dobra=48, largo="R"), 8, 40.)


def firme(c, C, teto=23., ate=None):
    """Fora dos ciclos: sobe ou desce o quadril o mínimo para a perna esquerda não dobrar mais que `teto` graus nem passar do comprimento dela."""
    g, z0 = np.arange(-.06, .101, .004), C["quadril"].copy()
    T, J = C.T, []
    for h in g:
        C["quadril"] = z0 + [0, 0, h]
        r = c.corpo(C)[2]
        J.append(np.maximum(r["Left"]["joelho"] - teto, 0) + 400 * np.maximum(r["Left"]["perna"] - .996, 0) + 400 * np.maximum(r["Right"]["perna"] - .996, 0))
    J = np.array(J) + np.abs(g)[:, None] * 30
    d = g[J.argmin(0)]
    if ate:
        d = d * (1 - suave(ate - 6, ate, np.arange(1, T + 1)))
    d = A.envelope(np.maximum(d, 0), 2, 1.4) - A.envelope(np.maximum(-d, 0), 1, 1.2)
    d[0] = 0
    d[-1] = d[-1] if ate else 0
    C["quadril"] = z0 + np.c_[np.zeros((T, 2)), d]
    for _ in range(4):                                                           # o pé no chão manda: onde ainda falta perna, desce
        r = c.corpo(C)[2]
        f = np.maximum(r["Left"]["perna"], r["Right"]["perna"]) - .996
        if f.max() < 1e-4:
            break
        C["quadril"][:, 2] -= A.envelope(np.maximum(f, 0) * 1.1, 1, 1.0) * (np.arange(T) > 0) * (1 if ate else np.arange(T) < T - 1)
    r = c.corpo(C)[2]
    print(f"   perna firme: quadril {d.min() * 1000:.0f} a {d.max() * 1000:.0f} mm; joelho esquerdo até {r['Left']['joelho'].max():.0f} no {int(r['Left']['joelho'].argmax()) + 1}; falta {r['Left']['falta_pe'].max():.1f} / {r['Right']['falta_pe'].max():.1f}")


def eixos(baixo, frente, cede=0.):
    """Graus de um pé ou de um corpo: `baixo` é para onde vai a sola, `frente` a ponta; `cede` estica o peito do pé."""
    b, f = A.nrm(np.array(baixo, float)), np.array(frente, float)
    f = A.nrm(f - b * (f @ b))
    g = math.radians(cede)
    b, f = b * math.cos(g) - f * math.sin(g), f * math.cos(g) + b * math.sin(g)
    y, z = -f, -b
    return tuple(np.degrees(A.Matrix(np.stack([np.cross(y, z), y, z], 1).tolist()).to_euler("XYZ")))


# deitado sobre o lado esquerdo, meio de bruços: bacia, ombro e cabeça no mesmo chão (procurado com a malha)
FIM = dict(quadril=(.10, .05, -.844), quadril_r=(71.1, 61.52, 95.69), sp0=(5.21, 2.83, 9.44), sp1=(6.51, 3.53, 11.8), sp2=(7.17, 3.89, 12.98), pesc=(6.0, 1.56, 0.0), cabeca=(4.0, 5.23, -8.0), ombL=(0, -4, -12), ombR=(0, 0, 16),
           torL=(-.545, -.656, .055), rpeL=eixos((-.62, -.784, -.07), (.78, -.62, -.10), 32), jdL=(.75, -.60, -.05), torR=(-.250, -.720, .060), rpeR=eixos((-.805, -.59, 0), (.59, -.805, -.15), 30), jdR=(.82, -.31, -.47))


PASSA_D = (39, 53)
ARCO_E = (49.5, 1., 22)

# a esquerda escapa, abre para o lado, a palma bate no chão, o cotovelo cede e o braço fica dobrado atrás dele
CHAO = dict(segue=True, pal=(0, 0, -1), vira=1.2)
QUEDA_E = [(41, dict(U=(.50, -.72, -.45), dobra=42)), (43, dict(U=(.80, -.50, -.36), dobra=36, mao=(.56, -.16, .11), pal=(0, 0, -1), vira=.4)), (44, dict(CHAO, mao=(.60, -.10, .046), ded=(.3, -.95, -.05))),
           (45, dict(CHAO, mao=(.62, -.02, .030), ded=(.5, -.86, 0))), (46, dict(CHAO, mao=(.64, .10, .030), ded=(.75, -.66, 0))), (47, dict(CHAO, mao=(.65, .26, .034), ded=(.95, -.3, 0))),
           (48.3, dict(CHAO, mao=(.56, .48, .085), ded=(.95, .3, -.1), manso=.3)), (52, dict(U=(.93, .2, -.3), roda=60, dobra=60, prona=-48, flete=14, desvia=8, mao=(.30, .74, .170), cot=.11, manso=.6)), (55, dict(U=(.93, .2, -.3), roda=60, dobra=70, mao=(.12, .72, .072), pal=(0, 0, 1), vira=1.2, cot=.084)), (78, None)]


def braco_mais_alto(c, M, l, meio, largo, graus):
    """O braço `l` levanta-se do ombro `graus` à volta do quadro `meio`: enquanto o ombro gira depressa, a mão passa por cima do chão também entre dois quadros."""
    m, q = c.m, np.arange(1, len(M[A.P + "Hips"]) + 1)
    S, H = (A.apl(M[A.P + l + n], m.cab[A.P + l + n]).reshape(-1, 3) for n in ("Arm", "Hand"))
    g = graus * np.exp(-(((q - meio) / largo) ** 2) / 2) * (np.abs(q - meio) < 3.2 * largo)
    R = A.eixo_ang(A.nrm(np.cross((H - S) * [1, 1, 0], [0, 0, 1.])), g)
    G = A.afim(R, S - vez(R, S))
    for o in m.ossos:
        if o in (A.P + l + "Arm", A.P + l + "ForeArm") or o.startswith(A.P + l + "Hand"):
            M[o] = G @ M[o]


def morrer(c):
    """O golpe dobra-o; crava a vara à direita e agarra-se a ela com as duas mãos. O joelho bom cede, a perna dura escorrega reta para a frente. Desce mão abaixo de mão, levanta o queixo e conta os seus pela última vez.
    A esquerda escapa e ele tomba para esse lado, a cabeça por último; a vara cai para a direita, o chapéu para trás, e o couro pousa por cima."""
    T = 78
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1)
    C.chaves("quadril", (1, None), (3, (-.020, .060, -.055)), (5.5, (-.030, .055, -.090)), (9, (-.045, .020, -.130)), (13, (-.050, .030, -.170)), (19, (-.050, .080, -.360)), (23, (-.050, .110, -.470)), (25, (-.050, .112, -.482)), (32, (-.040, .130, -.500)), (38, (-.035, .135, -.515)), (T, (-.035, .135, -.515)))
    C.chaves("quadril_r", (1, None), (3, (6, 0, 4)), (8, (10, -1, -4)), (15, (10, -2, -7)), (24, (3, -3, -8)), (32, (2, -2, -6)), (38, (6, 0, -4)), (T, (8, 4, -4)))
    for n, w in (("sp0", .9), ("sp1", 1.0), ("sp2", 1.0)):
        C.chaves(n, (1, None), (3.2, (10 * w, -2, 3)), (6, (12 * w, -1, -1)), (10, (9 * w, 0, -4)), (17, (9 * w, 0, -4)), (24.5, (13 * w, -1, -4)), (30, (7 * w, -1, -3)), (35, (7 * w, 0, -2)), (39, (12 * w, 2, 0)), (T, (12 * w, 3, 2)))
    C.chaves("pesc", (1, None), (3.2, (12, 0, 0)), (9, (8, 0, 2)), (17, (6, 0, 3)), (24.5, (14, 0, 2)), (29, (-6, 0, 8)), (31, (-7, 0, 8)), (34.5, (-6, 0, -6)), (36, (-5, 0, -6)), (40, (14, 0, 0)), (T, (14, 4, 0)))
    C.chaves("cabeca", (1, None), (3.2, (14, 0, 0)), (9, (4, 7, 2)), (15, (3, 7, 3)), (18.5, (3, 2, 4)), (24.5, (16, 0, 2)), (29, (-14, 0, 16)), (31, (-15, 0, 16)), (34.5, (-13, 0, -14)), (36, (-11, 0, -14)), (40, (16, 0, 0)), (T, (14, 6, 0)))
    C.chaves("ombR", (1, None), (4, (0, 8, 10)), (9, (0, 9, 16)), (24, (0, 14, 14)), (38, (0, 14, 14)), (T, (0, 4, 14)))
    C.chaves("ombL", (1, None), (5, (0, 2, -8)), (9, (0, -4, -16)), (24, (0, -8, -16)), (38, (0, -8, -16)), (T, (0, -4, -10)))
    # pernas: o pé bom recua com o golpe, o joelho dele vai ao chão no 24; a dura escorrega reta, no calcanhar
    C["pernaL"] = C.curva((1, 0), (2.5, 0), (5, 1), (T, 1))[:, None]
    C["pernaR"] = C.curva((1, 0), (9, 0), (13, 1), (T, 1))[:, None]
    x, y = PARADO["peR"]
    C.chaves("peR", (1, None), (2.5, None), (7, (x - .020, .330)), (T, (x - .020, .330)))
    C.chaves("altR", (1, 0), (2.5, 0), (4.8, .050), (7, 0), (T, 0))
    C.chaves("incR", (1, 0), (2.5, 0), (4.5, -14), (7.4, -20), (13, -34), (T, -34))
    C.chaves("torR", (1, (x, y, .080)), (9, (x - .020, .330, .110)), (13, (x - .022, .345, .150)), (19, (-.160, .420, .150)), (24, (-.160, .455, .120)), (38, (-.160, .460, .105)), (T, (-.160, .460, .105)))
    C.chaves("rpeR", (1, (0, 0, -14)), (9, (24, 0, -14)), (13, (36, 0, -12)), (24, (62, 0, -8)), (38, (72, 0, -8)), (T, (72, 0, -8)))
    C.chaves("jdR", (1, (-.2, -.97, 0)), (13, (-.15, -.95, -.2)), (24, (-.05, -.80, -.60)), (T, (-.05, -.80, -.60)))
    C.chaves("torL", (1, (.150, -.150, .080)), (2.5, (.150, -.150, .080)), (9, (.156, -.330, .095)), (13, (.158, -.400, .098)), (24, (.165, -.720, .097)), (32, (.166, -.750, .096)), (38, (.166, -.760, .090)), (T, (.166, -.760, .086)))
    C.chaves("rpeL", (1, (0, 0, 20)), (3, (0, 0, 20)), (9, (-14, 0, 18)), (24, (-30, 0, 16)), (38, (-32, 0, 18)), (T, (-32, 0, 18)))
    C.chaves("jdL", (1, (.34, -.94, 0)), (9, (.25, -.9, .35)), (24, (.15, -.6, .78)), (T, (.15, -.6, .78)))
    # vara: sai do ombro, crava, fica de pé enquanto ele desce; depois cai para a direita e o pé dela escorrega para trás
    C.chaves("pegaR", (1, None), (4, 900), (8, 1180), (13, 1180), (24, 930), (31, 930), (35, 800), (T, 800))
    C.chaves("pegaL", (1, 900), (7, 930), (13, 930), (24, 690), (27, 690), (31, 560), (T, 560))
    pq, pp = C.padrao["arma_q"], C.padrao["arma_p"]
    R0 = A.de_quat(pq)
    pe0 = R0 @ pega(0)[0] + pp
    crava = (-.305, -.520, .004)
    ks = [(1, R0[:, 2]), (3, (-.15, .33, .932)), (4, (-.12, .21, .970)), (7.6, (-.038, .060, .997)), (13, (-.038, .070, .997)), (24, (-.040, .110, .993)), (32, (-.045, .10, .994)), (38, (-.050, .07, .996)), (42, (-.085, -.05, .995)), (45, (-.14, -.30, .943)), (48, (-.20, -.66, .725)), (51, (-.225, -.967, .12)), (52, (-.225, -.974, 0)), (53.6, (-.225, -.972, .022)), (55.2, (-.225, -.974, 0)), (T, (-.225, -.974, 0))]
    qs, ant = [], pq
    for a, d in ks:
        v = quat((curto(R0[:, 2], d) @ R0)[None])[0]
        v = -v if v @ ant < 0 else v
        ant = v
        qs.append((a, v))
    C.chaves("arma_q", *qs)
    C.chaves("arma_p", (1, pe0), (4, (-.150, -.590, .330)), (7.6, crava), (42, crava), (47, (-.430, -.330, .010)), (52, (-.760, .030, .022)), (56, (-.800, .062, .022)), (T, (-.800, .062, .022)))
    C["arma_p"] = C["arma_p"] - vez(A.de_quat(C["arma_q"]), np.broadcast_to(pega(0)[0], (T, 3)))
    c.arma_no_chao(C, 53, "vara")
    C.chaves("segue", (1, 1), (4, 0), (T, 0))
    C["livreL"] = C.curva((1, 1), (3, 1), (8, 0), (37.5, 0), (40.5, 1), (T, 1))[:, None]
    C["livreR"] = C.curva((1, 0), (41, 0), (44.5, 1), (T, 1))[:, None]
    C["mao_pesoL"], C["mao_pesoR"] = C["livreL"].copy(), C["livreR"].copy()
    C["mao_deR"] = np.tile(np.array(MOLE, float), (T, 1))
    C.chaves("mao_deL", (1, None), (4, ABERTA), (10, ABERTA), (40, ABERTA), (50, MOLE), (T, MOLE))
    C["soltaL"] = C.curva((1, 0), (3, 10), (6, 26), (8.4, 0), (26.6, 0), (28, 18), (30, 18), (31.5, 0), (36.5, 0), (39, 40), (T, 40))[:, None]
    C["soltaR"] = C.curva((1, 0), (2, 10), (7, 10), (8.4, 0), (31, 0), (32.4, 16), (34, 16), (35.4, 0), (40, 0), (43, 40), (T, 40))[:, None]
    C.chaves("maoL", (1, None), (4, (.02, -.40, 1.15)), (8, (-.24, -.50, .95)), (37.5, (-.29, -.48, .58)), (41, (-.08, -.44, .62)), (44, (.22, -.22, .58)), (47, (.26, .16, .30)), (50, (.02, .42, .10)), (52, (-.055, .455, .040)), (T, (-.060, .455, .034)))
    C.chaves("dedL", (1, None), (8, (-.8, -.5, .1)), (38, (-.8, -.5, .1)), (43, (.3, -.8, .1)), (47, (.5, .1, -.8)), (51, (-.95, .28, -.05)), (T, (-.95, .28, -.03)))
    C.chaves("palL", (1, None), (8, (.2, -.6, .5)), (38, (.2, -.6, .5)), (43, (.1, -.2, -.95)), (47, (.7, .3, -.4)), (51, (.1, .3, .9)), (T, (.1, .3, .9)))
    C.chaves("maoR", (1, (-.3, -.45, .9)), (41, (-.33, -.50, .78)), (44, (-.16, -.60, .74)), (47, (.20, -.58, .52)), (50, (.46, -.47, .20)), (53, (.53, -.42, .045)), (T, (.53, -.42, .036)))
    C.chaves("dedR", (1, (.5, -.8, .1)), (41, (.5, -.8, .1)), (47, (.1, -.85, -.35)), (53, (-.25, -.96, -.04)), (T, (-.25, -.96, -.02)))
    C.chaves("palR", (1, (.7, .5, -.2)), (41, (.7, .5, -.2)), (47, (.3, -.2, -.9)), (53, (.05, 0, -1)), (T, (.05, 0, -1)))
    C.solto = {"Left": AR.Solto((37, 41), QUEDA_E)}
    pouso.deita(C, 38, 50, FIM, cabeca=4)
    cede = np.interp(q, (1, 48, 49, 50, 51, 52, 53, T), (1, 48, 48.9, 49.5, 49.8, 49.95, 50, T))        # o corpo bate e ainda cede uns quadros: não para de repente
    for k in FIM:
        if k not in ("pesc", "cabeca"):
            C[k] = np.stack([np.interp(cede, q, x) for x in C[k].T], 1)
    c.assentar(C, [p for p in CORPO if not p.startswith("manga")] + ["corda"], 22, colar=54)
    c.fixar_joelhos(C, {"R": (24, 40, (-.165, .035, .068), (.02, 1), .110)}, entra=5, sai=6)
    h = (suave(38, 41, q) * (1 - suave(49, 53, q)))[:, None]
    C["quadril"] = C["quadril"] * (1 - h) + A.gauss(C["quadril"], 1.6) * h        # ao largar o joelho a bacia desce repartida, não de uma vez
    c.leva_joelho(C, "R", *PASSA_D, curto=True, bacia=True)                                              # a perna de trás passa pela direita dele: o joelho rente ao chão, a canela a girar por fora
    C.pano = dict(sai=0, chao=(50, 60))
    C.chapeu = (44, 56, 64)
    M, rel = c.acao(C, entra=3, sai=-1, chao=.045, chao_pano=40, quieto=60, lat=(-60, 95), largo="LR", solto=np.array([110., 14, 80]), humano=2, dobra=50,
                    saia=dict(passos=3, mole=.5 * suave(6, 20, q) + .5 * suave(44, 50, q), ar=.8, veste=90 * suave(5, 12, q) + 910 * suave(46, 56, q), depois=(suave(43, 48, q), dict(chao=900000., escala=1., escala_armado=1., lim_e=(-.5, .45), lim_d=.18, desl=5.)),
                              k=dict(toca=60000., chao=160000., escala=4., escala_armado=4., lim_e=(-.15, .45), lim_d=.14, desl=20., prega=60.)))
    M, rel = com_couro(c, (M, rel), -1, 20. * (1 - suave(38, 46, q)), depois=(suave(44, 50, q), dict(amassa=60., murcho=30., escala=2., escala_armado=2.)))
    braco_mais_alto(c, M, "Left", *ARCO_E)
    w = suave(51, 66, q)[:, None, None]
    for o in (*PE.TUNICA, *ABAS):                                                # corpo parado, pano parado: a ponta não fica a tremer
        M[o] = M[o] * (1 - w) + M[o][-1:] * w
    return M, rel


def _livre(n, T):
    """1 nos quadros em que a mão está fora da vara de propósito: a régua não cobra contato."""
    q, z = np.arange(1, T + 1), np.zeros(T)
    pega_ = {"attack": (8, 29), "alert": (12, 24)}.get(n)                        # quadros em que a esquerda está na vara
    if n == "death":
        return {"Left": 1. - ((q >= 8) & (q <= 37)), "Right": (q > 41) * 1.}
    return {"Left": z + 1 if pega_ is None else 1. - ((q >= pega_[0]) & (q <= pega_[1])), "Right": z}


CORPO = ["cabeca", "cabelo", "barba", "tunica_corpo", "tunica_cintura", "calca_E", "calca_D", "cinto", "manga_E", "manga_D"]
TRONCO = dict(Head=("cabeca", "cabelo", "barba"), Spine2=("tunica_corpo", "corda"), Spine1=("tunica_corpo", "tunica_cintura", "corda"), Hips=("tunica_cintura", "tunica_barra_F", "tunica_barra_T", "cinto"))
SAIA = ["tunica_barra_F", "tunica_barra_T"]


def aba_mais_alta(ob, fx, capa):
    """Os ossos das abas mandam no couro até à dobra do braço, e não só abaixo da corda: ali ele seguia só o peito e o braço, e entrava na axila quando o braço ia à frente."""
    me, ix = ob.data, {g.name: g.index for g in ob.vertex_groups}
    for i in sorted({v for p in capa if p in fx for f in range(*map(int, fx[p])) for v in me.polygons[f].vertices}):
        x, y, z = me.vertices[i].co
        w = {g.group: g.weight for g in me.vertices[i].groups}
        o = ix["sec_capa_T" if y > 0 else "sec_capa_F"]
        alvo = .72 * float(A.suave(1.53, 1.40, z) * A.suave(-.09, -.16, x) * (1 - .7 * A.suave(-.30, -.40, x)) * A.suave(.01, .06, abs(y + .015)))
        falta = alvo - w.get(o, 0)
        if falta <= 0:
            continue
        resto = 1 - w.get(o, 0)
        w = {g: v if g == o else v * (resto - falta) / resto for g, v in w.items()} | {o: alvo}
        for g, v in w.items():
            ob.vertex_groups[g].add([i], v, "REPLACE")


def pontas_do_cinto(ob, fx):
    """As duas pontas do laço andam com a prega em que estão, cada uma inteira: os pesos do pano atrás dela, iguais de um lado ao outro."""
    me, n = ob.data, 0
    ids = lambda q: np.array(sorted({v for i in range(*map(int, fx[q])) for v in me.polygons[i].vertices}))  # noqa: E731
    pano = ids("tunica_barra_F")
    X = np.array([v.co for v in me.vertices])
    for i in ids("cinto"):
        w = float(A.suave(.985, .955, X[i, 2]))
        if w <= 0:
            continue
        g = np.exp(-(((X[pano] - [.055, X[i, 1], X[i, 2]]) / [.045, .06, .012]) ** 2).sum(1) / 2)
        g[g < .05 * g.max()] = 0
        novo = {}
        for j, p in zip(pano[g > 0], g[g > 0] / g.sum()):
            for e in me.vertices[int(j)].groups:
                novo[e.group] = novo.get(e.group, 0) + p * e.weight * w
        for e in me.vertices[int(i)].groups:
            novo[e.group] = novo.get(e.group, 0) + e.weight * (1 - w)
        fica = sorted(novo, key=novo.get)[-4:]
        s = sum(novo[e] for e in fica)
        for e in {e.group for e in me.vertices[int(i)].groups} | set(fica):
            if e in fica:
                ob.vertex_groups[e].add([int(i)], novo[e] / s, "REPLACE")
            else:
                ob.vertex_groups[e].remove([int(i)])
        n += 1
    return n


def por_baixo(c):
    return float(A.suave(1.38, 1.43, c[2]) * A.suave(-.46, -.40, c[0]) * A.suave(-.03, -.07, c[0]))


def axila(c):
    """1 na metade de baixo da manga, entre o ombro e a dobra do braço: nunca se vê, e era ela que saía pelo couro com o braço erguido ou cruzado."""
    return float(A.suave(-.42, -.38, c[0]) * A.suave(-.19, -.235, c[0]) * A.suave(1.525, 1.495, c[2]))


RAIO_SOB = .060                                                                # raio da manga ali, no tamanho dela


# Os braços e o couro desviam da roupa: 1 mm na manga muda a queda da aba. Por isso as ações resolvem-se sempre com a mesma malha, e estes acertos,
# que só escondem pontas de pano, entram depois, com RETOQUE=1: no `casca` e no `base` que vêm antes de `medir` e de `exportar`.
# A tabela do avesso também mexe nos pesos vizinhos: há uma fixa para resolver e outra para a malha que se entrega.
RETOQUE = os.environ.get("RETOQUE") == "1"
if not RETOQUE:
    A.casca.ARQUIVO = "acerto_casca_resolver.json"


def recolhe(x, couro, versao, volta=False):
    """Quanto (y, z) a manga e a túnica recolhem debaixo do couro, no ponto x. `volta`: x já recolheu."""
    f = (.030 if versao == "cheia" else .034) + .020 * float(A.suave(-.38, -.33, x[0]) * A.suave(-.13, -.18, x[0]))                # mais junto à axila, onde o couro dobra
    d = couro.find_nearest(x.tolist())[3] - (f if volta else 0)
    w = float(A.suave(.080, .045, d)) * max(por_baixo(x), float(A.suave(-.55, -.47, x[0]) * A.suave(1.49, 1.53, x[2])))
    r = x[1:] - (np.array([-.017, 1.516]) if x[0] < -.18 else np.array([-.017, 1.416]))                                         # para dentro do braço, ou do peito
    n, a = float(np.hypot(*r)), axila(x)
    k = max(min(f * w, .8 * n), a * (max(RAIO_SOB - n, 0) if volta else max(n - (.012 if RETOQUE else .020), 0)))
    return k * r / n


_meio = {}


def avesso_curto(ob, versao, fx):
    """O avesso do couro só existe a menos de 10 cm da beira, onde se vê; o resto recolhe para dentro do braço e do peito. Nas dobras fundas (`death`, `attack`) o couro vira, e o avesso ficava por cima como uma mancha escura."""
    me = ob.data
    ids = lambda q: np.array(sorted({v for i in range(*map(int, fx[q])) for v in me.polygons[i].vertices}))  # noqa: E731
    V = np.array([v.co for v in me.vertices])
    beira = V[ids("capa_beira")]
    _meio.clear()
    for i in np.setdiff1d(ids("capa_avesso"), np.union1d(ids("capa_beira"), ids("capa"))):
        if np.linalg.norm(beira - V[i], axis=1).min() > .10:
            x = V[i, 0]
            _meio[int(i)] = x < -.20
            me.vertices[int(i)].co = (max(x, -.33), -.017, 1.500) if x < -.20 else (min(x, .02), -.020, 1.40)


def roupa_junta(ob, versao, fx):
    """O couro que cobre o braço anda com a manga; a manga e a túnica por baixo dele levam os mesmos pesos e recolhem (furavam o couro com o braço à frente, erguido ou deitado). As pontas do cinto andam com a túnica."""
    capa = ["capa", "capa_beira", "capa_avesso"]
    alto = lambda c: float(A.suave(1.40, 1.47, c[2]) * A.suave(-.15, -.21, c[0]) * A.suave(-.36, -.28, c[0]))  # noqa: E731
    n = A.pesos_de(ob, fx, capa, ["manga_D"], .035, .085, onde=alto)
    aba_mais_alta(ob, fx, capa)
    A.alisa_pesos(ob, fx, capa, .030, voltas=2)
    n += A.pesos_de(ob, fx, ["manga_D", "tunica_corpo"], ["capa"], .045, .085, onde=lambda c: por_baixo(c) * (1 - axila(c)))
    me = ob.data
    k = pontas_do_cinto(ob, fx)
    ids = lambda q: np.array(sorted({v for i in range(*map(int, fx[q])) for v in me.polygons[i].vertices}))  # noqa: E731
    V = np.array([v.co for v in me.vertices])
    couro = A.BVHTree.FromPolygons(V.tolist(), [tuple(me.polygons[i].vertices) for i in range(*map(int, fx["capa"]))])
    for i in np.union1d(ids("manga_D"), ids("tunica_corpo")):
        me.vertices[int(i)].co.yz = V[i, 1:] - recolhe(V[i], couro, versao)
    for i in ids("cinto"):                                                       # as pontas ficam por fora das pregas
        me.vertices[int(i)].co.y -= .012 * float(A.suave(.985, .960, V[i, 2]))
    for s_, l in ((1, "E"), (-1, "D")):                                          # o alto da calça, sempre debaixo da túnica, afina: furava-a na anca com a coxa erguida
        for i in ids("calca_" + l):
            x, y, z = V[i]
            r = np.array([x - s_ * .118, y + .002])
            d = np.hypot(*r)
            me.vertices[int(i)].co.xy = V[i, :2] - .026 * float(A.suave(.74, .86, z)) * min(1, d / .05) * r / max(d, 1e-6)
    for i in np.union1d(ids("tunica_cintura"), ids("tunica_corpo")):              # o flanco debaixo da axila, sempre tapado pelo couro
        x, y, z = V[i]
        me.vertices[int(i)].co.x += .032 * float(A.suave(1.27, 1.36, z) * A.suave(1.50, 1.44, z) * A.suave(-.11, -.19, x) * A.suave(-.07, .0, y))
    for i in np.union1d(ids("tunica_corpo"), ids("manga_D")):                     # a cava, do lado de dentro do ombro: saía pelo couro na dobra junto à almofada, na `death`
        x, y, z = V[i]
        me.vertices[int(i)].co.x += .045 * float(A.suave(1.35, 1.39, z) * A.suave(1.525, 1.49, z) * A.suave(-.14, -.175, x) * A.suave(-.26, -.21, x))
    if RETOQUE:
        for i in np.union1d(ids("tunica_corpo"), ids("tunica_cintura")):          # a barriga debaixo da beira da capa: saía pelo couro no `alert`
            x, y, z = V[i]
            me.vertices[int(i)].co.y += .011 * float(A.suave(-.10, -.15, y) * A.suave(1.13, 1.19, z) * A.suave(1.36, 1.29, z) * A.suave(.09, .04, x))
    for i in [] if RETOQUE else ids("manga_D"):                                  # só para resolver: com o cotovelo cheio, braço e couro desviam mais e a aba cai pior
        x, y, z = V[i]
        r = np.array([y + .010, z - 1.520])
        r *= .016 * float(A.suave(-.60, -.54, x) * A.suave(-.44, -.48, x)) / max(float(np.hypot(*r)), 1e-6)
        me.vertices[int(i)].co.y -= r[0]
        me.vertices[int(i)].co.z -= r[1]
    for i, braco in _meio.items():
        for e in [e.group for e in me.vertices[i].groups]:
            ob.vertex_groups[e].remove([i])
        ob.vertex_groups[P + ("RightArm" if braco else "Spine2")].add([i], 1., "REPLACE")
    print(f"[soeiro-nogueira] {versao}: {len(_meio)} vértices do avesso do couro recolhidos; {n} vértices da capa andam com a manga, {k} do cinto com a túnica")


ABAS = ("sec_capa_F", "sec_capa_T")
COURO_PARADO = dict(sec_capa_F=[[0.68662, 0.15367, -0.13056, 0.19142], [-0.10782, 0.92716, 0.06537, -0.10482], [0.15074, -0.02573, 0.97089, 0.03898]],
                    sec_capa_T=[[0.90864, 0.09924, 0.0591, -0.08604], [-0.0747, 1.08689, -0.03328, 0.02279], [-0.04706, 0.08126, 0.96369, 0.03275]])   # em Spine2: o caimento que o Modelador aprovou
COURO = dict(toca=60000., escala=20., escala_armado=20., lim_e=(-.35, .12), lim_d=.06, desl=300., prega=300., amassa=600., murcho=600.)


class _Couro:
    """A capa pela simulação da saia (comum/saia.py), presa a `Spine2` em vez da bacia; quem empurra é a túnica, a corda e as mangas."""

    def __init__(self, c):
        from comum.saia import Saia
        conf = dict(cima=["sec_capa_F", "sec_capa_T"], baixo=[], pano=["capa"], toca=["capa"], pernas=["tunica_corpo", "tunica_cintura", "tunica_barra_T", "tunica_barra_F", "manga_D", "manga_E", "vara"], coxa=.001, joelho=.001, quadril=.001, folga=.020)
        self.m, self.leve, self.f = c.m, c.leve, c.f
        S = self._saia = Saia([c.m, c.leve], conf)
        v, m = np.unique(c.m.tris(*conf["pernas"])), c.m                         # quem empurra o couro é a roupa no tamanho dela, antes de recolher (roupa_junta)
        couro, sob = A.BVHTree.FromPolygons(m.V.tolist(), m.tris("capa").tolist()), np.isin(v, m.verts("manga_D", "tunica_corpo"))
        for i in np.nonzero(sob)[0]:
            S.cV[i, 1:] += recolhe(m.V[v[i]], couro, "cheia", volta=True)
        self.vago = P + "LeftToeBase"                                            # a simulação prende o pano à bacia: `Hips` passa a ser `Spine2`, e a bacia de verdade vai neste lugar
        i, j = c.m.ossos.index(P + "Hips"), c.m.ossos.index(self.vago)
        S.cW[:, j], S.cW[:, i] = S.cW[:, i], 0
        S.cW[:, [c.m.ossos.index(o) for o in conf["cima"]]] = 0                   # o que está por baixo e segue o couro não o empurra com ele mesmo
        S.cW /= S.cW.sum(1, keepdims=True)


def couro_no_lugar(M):
    """As abas como o Modelador as deixou, levadas pelo peito."""
    return {o: M[P + "Spine2"] @ np.vstack([COURO_PARADO[o], [0, 0, 0, 1.]]) for o in ABAS}


def couro_idle(c, M):
    """Parado, o couro fica no caimento aprovado e só respira: as abas abrem um grau quando o peito enche."""
    if "SEM_PANO" in os.environ:
        return
    T = len(M[P + "Hips"])
    s = (1 - np.cos(2 * math.pi * 2 * np.arange(T) / (T - 1) - .5)) / 2
    for o, X in couro_no_lugar(M).items():
        eixo = vez(M[P + "Spine2"][:, :3, :3], np.array([1. if o[-1] == "T" else -1., 0, 0]))
        piv = A.apl(M[P + "Spine2"], c.m.cab[o])[:, 0]
        G = A.eixo_ang(eixo, -1.2 * (s - s[0]))
        M[o] = A.afim(G, piv - vez(G, piv)) @ X


def com_couro(c, r, sai=0, prende=20., peso=1.5, depois=None):
    """Fecha uma ação: o couro sai do lugar em que está no idle-loop, cai com o peso por cima do braço e do tronco e (sai > 0) volta a ele. `prende`: quanto puxa para o caimento aprovado."""
    M, rel = r
    if "SEM_PANO" in os.environ:
        return r
    T, alvo = len(M[P + "Hips"]), couro_no_lugar(M)
    for o in ABAS:
        M[o] = M[o].copy()
        M[o][0] = alvo[o][0]
    couro_solto(c, M, passos=3, mole=np.ones(T), ar=.5, k=dict(COURO), veste=np.broadcast_to(np.asarray(prende, float), (T,)), alvos=alvo, depois=depois, **(dict(ciclo=True) if sai == 0 else {}))
    q, S2, I = np.arange(T), M[P + "Spine2"], c.M_idle
    w = suave(0, 4, q) * (1 - suave(T - 1 - sai, T - 1, q) if sai > 0 else 1) if sai else np.ones(T)
    n = len(I[P + "Hips"]) - 1
    j = np.where(q < T / 2, q % n, (q - (T - 1)) % n)
    for o in ABAS:                                                               # o couro é pesado: o giro, o lugar e o encolher vão lisos; e as pontas da ação saem do couro do idle-loop, inteiro
        Q, cab = c.m.rest[o][:3, :3], c.m.cab[o]
        a, b = (np.linalg.inv(I[P + "Spine2"]) @ I[o])[j], np.linalg.inv(S2) @ M[o]
        (Ra, Sa), (Rb, Sb) = ((B / np.linalg.norm(B, axis=1)[:, None], np.log(np.linalg.norm(B, axis=1))) for B in (x[:, :3, :3] @ Q for x in (a, b)))
        Rb, Sb, d = A.de_quat(A.gauss(quat(Rb), peso, sai == 0)), A.gauss(Sb, peso, sai == 0), A.gauss(A.apl(b, cab)[:, 0], peso, sai == 0)
        L = A.slerp(Ra, Rb, w) * np.exp(Sa * (1 - w[:, None]) + Sb * w[:, None])[:, None] @ Q.T
        M[o] = S2 @ A.afim(L, A.apl(a, cab)[:, 0] * (1 - w[:, None]) + d * w[:, None] - vez(L, np.broadcast_to(cab, (T, 3))))
    return M, rel


def couro_solto(c, M, **kw):
    if not hasattr(c, "_couro"):
        c._couro = _Couro(c)
    N = dict(M)
    N[c._couro.vago], N[P + "Hips"] = M[P + "Hips"], M[P + "Spine2"]
    A.Cena.saia_solta(c._couro, N, lado=0, **kw)
    for o in ABAS:
        M[o] = N[o]


FICHA = A.Ficha(
    slug="soeiro-nogueira", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=PE.RAIO_CABO, minimo=PZ.MINIMO, pega=pega, prona=.5, parado=PARADO, vel=VEL,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": atacar, "hit": apanhar, "alert": alertar, "order": ordenar, "death": morrer},
    props=("sec_arma", "sec_pano_1", "sec_pano_A", "sec_pano_B", "sec_chapeu"), montado=montado,
    obst=TRONCO, obst_alto={"Spine2": ("tunica_corpo",), "Spine1": ("tunica_corpo",)}, r_alto=.058, r_ante=.046, r_mao=.040,
    polegares={"Right": "abraca", "Left": "abraca"},
    op={"Right": dict(torce=60, dobra=38, lat=(4, 66), humano=4), "Left": dict(torce=60, dobra=46, lat=(4, 66), humano=4)},
    grupos=lambda: [
        A.Grupo([A.Painel("sec_tunica_FE", (.30, -1), 100, w=9.0, lado=5, coxa="Left", copia=.5), A.Painel("sec_tunica_FD", (-.30, -1), 100, w=9.0, lado=5, coxa="Right", copia=.5),
                 A.Painel("sec_tunica_F", (0, -1), 60, w=8.5, lado=5), A.Painel("sec_tunica_T", (0, 1), 45, w=8.5, lado=5)], SAIA, ["calca_E", "calca_D"], .004),
        A.Grupo([A.Painel("sec_tunica_TT", (0, 1), 60, w=8.0, lado=6, volta=True)], ["tunica_barra_T"], ["calca_E", "calca_D"], .006, alav=.06),
        A.Grupo([A.Painel("sec_capa_F", (0, -1), 50, w=9.5, z=.42, lado=6), A.Painel("sec_capa_T", (0, 1), 50, w=9.5, z=.42, lado=6)], ["capa"], ["tunica_corpo", "tunica_cintura"], .003, alav=.05)],
    brisa=lambda T: np.c_[onda(T, (1, .4, .1), (3, .25, .4)), onda(T, (1, .35, 0), (2, .25, .2)), np.zeros(T)],
    sem_mao=lambda n, T: _livre(n, T), acerto_malha=avesso_curto, acerto_depois=roupa_junta, acerto_idle=couro_idle,
    quadro={n: (2.95, (-.05, -.10, 1.25)) for n in ("idle-loop", "walk-loop", "run-loop", "hit")} | {"attack": (3.6, (-.05, -.45, 1.35)), "alert": (3.3, (-.05, -.35, 1.25)), "order": (3.9, (-.05, -.30, 1.55)), "death": (3.4, (-.1, -.3, .8)), "death_alto": (4.0, (-.54, -.16, .4))},
    poses_rig=[("idle-loop", 1), ("walk-loop", 6), ("run-loop", 5), ("attack", 12), ("attack", 21), ("alert", 14), ("order", 24), ("order", 38), ("death", 78)],
    saia=dict(cima=PE.TUNICA[:4], baixo=PE.TUNICA[4:], pano=SAIA, toca=SAIA, pernas=["calca_E", "calca_D", "bota_E", "bota_D"], coxa=.095, joelho=.066, quadril=.115, folga=.012),
    medir=dict(apoios=dict(pe_D=(["bota_D"], ["RightFoot", "RightToeBase"], 8, 9)),
               arma=["vara"], pano=["tunica_barra_F", "tunica_barra_T", "tunica_beira_F", "tunica_beira_T", "tunica_avesso_F", "tunica_avesso_T", "capa", "capa_beira", "capa_avesso", "almofada", "pano_de_sinal", "chapeu", "forro"],
               mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["bota_E"], "Right": ["bota_D"]},
               corpo_todo=["cabeca", "cabelo", "barba", "chapeu", "mao_E", "mao_D", "manga_E", "manga_D", "tunica_corpo", "tunica_cintura", "tunica_barra_F", "tunica_barra_T", "capa", "almofada", "corda", "calca_E", "calca_D", "bota_E", "bota_D", "cinto"],
               pares={"braco_capa": (["mao_E", "mao_D", "manga_E", "manga_D"], ["capa"]), "braco_tunica": (["mao_E", "mao_D"], ["tunica_corpo", "tunica_cintura", *SAIA])}, cobre={"perna_tunica": (["calca_E", "calca_D"], SAIA)}))

APROVADA = pathlib.Path(__file__).resolve().parent / "order_aprovada.npz"


def repor_order(trab):
    """A `order` que se entrega é a gravada: com a malha atual, o braço resolve-se com o punho a -134 graus. `ORDER_NOVA=1` fica com a resolvida."""
    z = np.load(APROVADA)
    d = {k: z[k] for k in z.files}
    np.savez(pathlib.Path(trab) / "order.npz", **{k: v for k, v in d.items() if not k.startswith("livre/")})
    np.savez(pathlib.Path(trab) / "order_livre.npz", **{k[6:]: v for k, v in d.items() if k.startswith("livre/")})
    print("[soeiro-nogueira] order: pose aprovada reposta")


if __name__ == "__main__":
    A.principal(FICHA, sys.argv[1:])
    if sys.argv[1:2] == ["resolver"] and sys.argv[3:] in ([], ["order"]) and "ORDER_NOVA" not in os.environ:
        repor_order(sys.argv[2])
