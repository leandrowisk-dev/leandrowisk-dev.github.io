"""Animações do Domingos (setor Animador): nove ações a 30 fps, iguais nas duas versões. Código comum em
../camponeses/comum/animacao.py.

    python3 personagens/domingos-vasques/animacao.py base TRAB                 # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py casca TRAB                                                # malha nova: refaz acerto_casca.json (ver animacao.md, Regerar)
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão

Martelo: `sec_arma`, na direita, como nos outros. Tenaz: `sec_tenaz` presa à mão esquerda (a mão nunca corre nela) e `sec_tenaz_b`,
que gira no rebite de 3 a 8 graus. Na queda, `ten_w` passa a tenaz da mão para o mundo.
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402
from scipy.ndimage import maximum_filter1d  # noqa: E402

import modelo as X  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import animacao as A, pouso  # noqa: E402
from comum.animacao import P, Canais, onda, passada, quat, suave, tr, vez  # noqa: E402

ABRE = 8.0                                                                       # abertura máxima da tenaz com a mão parada na pega
PARADO = dict(quadril=(0, -.040, -.010), sp0=(-3.2, 0, 0), sp1=(-2.8, 0, 0), sp2=(-2.0, 0, 0), pesc=(10, 0, 0), cabeca=(8.2, 0, 0), ombL=(0, 5, -10), ombR=(0, -5, 10),
              peL=(.200, -.030), peR=(-.200, .015), girL=25, girR=25, pegaL=70, pegaR=70, livreL=1, mao_pesoL=1,
              ten_g=5, ten_w=0, ten_p=(0, 0, 0), ten_q=(1, 0, 0, 0))
ANDA = dict(k=dict(toca=150000., prega=500., amassa=120., murcho=120., lim_d=.05))        # couro grosso: não estica, não enruga, vai com a coxa
VEL = {"walk-loop": .80, "run-loop": 1.90}


def pega(s):
    """Ponto do eixo do cabo do martelo a s mm do pé, no referencial dele (m). A mão não corre: fica em 70."""
    s = np.atleast_1d(s).astype(float)
    return np.c_[np.zeros((len(s), 2)), (s - 70) / 1000]


def base_extra(c):
    """Dedos da esquerda nas hastes, com a tenaz a 5 e a 8 graus, como a pose do Modelador os fecha."""
    ps, r = PZ.parada(c)
    f = lambda d: [x for n in A.Corpo.NOMES for x in d[n][:3]] + list(d["Thumb"][:3])  # noqa: E731
    o = {"ten_ded5": np.array(f(r["Left_dedos"]), float)}
    ps.basis["sec_tenaz_b"] = np.array(PR.abertura(ABRE)[1])
    ps.fk()
    o["ten_ded8"] = np.array(f(PZ._dedos_tenaz(c, ps)["Left_dedos"]), float)
    return o


def montado(c, M, C):
    """A tenaz vai com a mão; caída, com as chaves `ten_p`, `ten_q`. A metade `b` gira no rebite."""
    a, b, R = "sec_tenaz", "sec_tenaz_b", c.m.rest
    M[a] = M[P + "LeftHand"] @ (np.linalg.inv(c.parada[P + "LeftHand"]) @ c.parada[a])
    w = C["ten_w"][:, 0]
    if w.any():
        T0, T1 = M[a] @ R[a], A.afim(A.de_quat(C["ten_q"]), C["ten_p"])
        T = A.afim(A.slerp(T0[:, :3, :3], T1[:, :3, :3], w), T0[:, :3, 3] * (1 - w[:, None]) + T1[:, :3, 3] * w[:, None])
        M[a] = T @ np.linalg.inv(R[a])
    M[b] = M[a] @ R[b] @ A.afim(A.eixo_ang((1, 0, 0), C["ten_g"][:, 0] - PR.DESCANSO), np.zeros((C.T, 3))) @ np.linalg.inv(R[b])


# ==========================================================================
# Poses-chave das duas ferramentas
# ==========================================================================
def _quadros(C, ks, f, pq, pp):
    qs, ps, ant = [], [], pq
    for k in ks:
        if k[1] is None:
            q, p = pq, pp
        else:
            m = np.array(f(*k[1:]))
            q, p = quat(m[None, :3, :3])[0], m[:3, 3]
        q = -q if q @ ant < 0 else q
        ant = q
        qs.append((k[0], q)), ps.append((k[0], p))
    return qs, ps


def martelo(C, *ks):
    """(quadro, palma, para onde vai o cabo, para onde olha a face), mm no mundo. None = parado."""
    f = lambda p, d, face=(0, -.7, -.7): PR.matriz_martelo_na_pose(p, tuple(np.array(p, float) + d), face)  # noqa: E731
    qs, ps = _quadros(C, ks, f, C.padrao["arma_q"], C.padrao["arma_p"])
    C.chaves("arma_q", *qs), C.chaves("arma_p", *ps)


def _mao_da_tenaz(c, T):
    """Direção dos dedos e da palma para a tenaz ficar na matriz T."""
    par = (c.parada["sec_tenaz"][0] @ c.m.rest["sec_tenaz"])[:3, :3]
    H = T[:3, :3] @ par.T @ c.parada[P + "LeftHand"][0][:3, :3]
    return H[:, 0], -H[:, 2]


def tenaz(c, C, *ks):
    """(quadro, palma, para onde aponta a boca, eixo do rebite), mm no mundo. None = parado. A mão vem atrás."""
    f = {"mao": [], "ded": [], "pal": []}
    for k in ks:
        if k[1] is None:
            v = (None,) * 3
        else:
            T = np.array(PR.matriz_tenaz_na_pose(k[1], tuple(np.array(k[1], float) + k[2]), k[3] if len(k) > 3 else (0, 0, 1)))
            v = (T[:3, 3], *_mao_da_tenaz(c, T))
        for n, x in zip(f, v):
            f[n].append((k[0], x))
    for n in f:
        C.chaves(n + "L", *f[n])


def abrir(c, C, *ks):
    """Abertura da tenaz em graus; os dedos vão com a haste de baixo."""
    C["ten_g"] = C.curva(*ks)[:, None]
    dedos(c, C)


def dedos(c, C):
    a, b = c.base["ten_ded5"], c.base["ten_ded8"]
    C["mao_deL"] = a + (b - a) * (C["ten_g"] - 5) / (ABRE - 5)


def abas(c, M):
    """Destino do couro na queda: cada aba sai da cinta, passa por cima do joelho da sua perna e desce pela canela."""
    o, cab = {}, c.m.cab
    H = M[P + "Hips"]
    i = np.arange(len(H))
    for k, l in (("E", "Left"), ("D", "Right")):
        a, b = cab[f"sec_avental_{k}1"], cab[f"sec_avental_{k}2"]
        q, j, t = (A.apl(M[P + l + n], cab[P + l + n])[:, 0] for n in ("UpLeg", "Leg", "Foot"))
        cinta = A.apl(H, a + [0, 0, .10])[:, 0]
        cx, cn = A.nrm(j - q), A.nrm(t - j)
        lado = vez(H[:, :3, :3], np.array([1., 0, 0]))
        cima = lambda e: A.nrm(np.cross(lado, e))  # noqa: E731               frente da coxa, para fora dela
        n1, n2 = cima(cx), cima(cn)
        n1, n2 = n1 * np.sign((n1 * vez(H[:, :3, :3], np.array([0, -1., .3]))).sum(1, keepdims=True)), n2 * np.sign((n2 * vez(H[:, :3, :3], np.array([0, -1., .3]))).sum(1, keepdims=True))
        jo = j + A.nrm(n1 + n2) * (.138 + .022 * suave(23, 26, i) * (1 - suave(28, 31, i)))[:, None]
        for n, u, x in ((1, A.nrm(jo - cinta), a), (2, A.nrm(A.nrm(t + n2 * .085 - jo) + [0, 0, -.25]), b)):
            v0 = A.nrm(b - a) if n == 1 else np.array([0, 0, -1.])
            f = lambda e: np.stack([A.nrm(lado - (lado * e).sum(1, keepdims=True) * e), e], -1)  # noqa: E731
            B, B0 = f(u), f_base(v0, (1 if k == "E" else -1) * (8 if n == 1 else -5))
            B = np.concatenate([B, np.cross(B[..., 0], B[..., 1])[..., None]], -1)
            R = B @ (np.diag([.80, 1, 1]) if n == 2 else np.eye(3)) @ B0.T           # o couro dobra em volta do joelho: visto de frente, a aba estreita
            o[f"sec_avental_{k}{n}"] = A.afim(R, jo - vez(R, b))
    return o


def f_base(e, g):
    """Lado e comprimento da aba no descanso; g = quanto ela já nasce virada em volta do corpo, para o canto de fora cair ao lado da perna."""
    x = np.array([np.cos(np.radians(g)), np.sin(np.radians(g)), 0])
    x = A.nrm(x - (x @ e) * e)
    return np.stack([x, e, np.cross(x, e)], -1)


def nova(c, T):
    C = Canais(T, c.f.parado)
    dedos(c, C)
    C.padrao["mao_deL"] = C["mao_deL"][0].copy()
    return C


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """A barriga respira e empurra o couro; o peso vai aos calcanhares e volta; a tenaz abre e fecha dois graus, de cisma."""
    T = 97
    C = nova(c, T)
    z, ar = np.zeros(T), onda(T, (2, 1, -.22))
    C.soma("quadril", np.c_[onda(T, (1, .006, .1)), onda(T, (1, .011, -.1)), -.003 - .003 * onda(T, (2, 1, .25))])
    C.soma("quadril_r", np.c_[onda(T, (1, -.9, -.1)) - .3 * ar, onda(T, (1, -.4, .1)), onda(T, (1, .5, .2))])
    C.soma("sp0", np.c_[onda(T, (1, .5, -.12)) - .4 * ar, onda(T, (1, .2, .05)), z])
    C.soma("sp1", np.c_[-1.1 * onda(T, (2, 1, -.25)), z, onda(T, (1, -.4, .1))])
    C.soma("sp2", np.c_[-.7 * onda(T, (2, 1, -.28)), z, onda(T, (1, -.4, .05))])
    C.soma("ombL", np.c_[z, -.9 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, .9 * onda(T, (2, 1, -.30)), z])
    C.soma("pesc", np.c_[.9 * onda(T, (2, 1, -.32)), z, z])
    olha = C.curva((1, 0), (20, 0), (30, 1), (52, 1), (64, -.35), (80, -.35), (92, 0), (97, 0))
    C.soma("cabeca", np.c_[.6 * onda(T, (2, 1, -.36)) - 2.0 * abs(olha), z, 7 * olha])
    abrir(c, C, (1, 5), (58, 5), (61, 7), (64, 4.6), (69, 4.6), (72, 6.8), (75, 5), (97, 5))
    C["maoL"] = C["maoL"] + np.c_[z, onda(T, (2, .003, .3)), onda(T, (2, .004, -.2))]
    C["arma_p"] = C["arma_p"] + np.c_[z, onda(T, (2, .003, .25)), onda(T, (2, .005, -.24))]
    return C


def andar(c):
    """Passo curto e plantado, bamboleio de barriga cheia, tronco para trás; as ferramentas vão baixas, apontadas para a frente."""
    T = 31
    C, v = nova(c, T), VEL["walk-loop"]
    passada(C, "R", 0, v, .65, -.035, -.150, .062, 14, -25, -28, fora=21, abre=.022)
    passada(C, "L", .5, v, .65, -.035, .150, .062, 14, -25, -28, fora=21, abre=.022)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               1 = um lado, 2 = cada passo
    C["quadril"] = np.c_[-.025 * k(1, .30), -.030 + .004 * k(2, .1), -.045 - .015 * k(2, .13)]
    C["quadril_r"] = np.c_[-1 + .9 * k(2, .16), 3.6 * k(1, .27), 6.0 * k(1, .02)]
    C["sp0"] = np.c_[-2.5 + .8 * k(2, .20), -2.4 * k(1, .28), -3.5 * k(1, .05)]
    C["sp1"] = np.c_[-2.0 + 1.0 * k(2, .26), -2.2 * k(1, .31), -4.0 * k(1, .09)]
    C["sp2"] = np.c_[-1.0 + .9 * k(2, .30), -1.0 * k(1, .34), -3.6 * k(1, .13)]
    C["pesc"] = np.c_[7 - 1.1 * k(2, .32), 1.0 * k(1, .36), 2.6 * k(1, .15)]
    C["cabeca"] = np.c_[2 - 1.3 * k(2, .38), 1.0 * k(1, .40), 2.4 * k(1, .18)]
    C["ombL"] = np.c_[z, 5 + 1.4 * k(2, .32), -8 + 2.4 * k(1, .14)]
    C["ombR"] = np.c_[z, -5 - 1.4 * k(2, .32), 8 + 2.4 * k(1, .14)]
    b = k(1, .08)                                                                # braços: contra a perna do mesmo lado
    p = np.c_[-335 + 0 * b, -215 + 60 * b, 850 + 12 * k(2, .30) - 6 * b]
    M = [np.array(PR.matriz_martelo_na_pose((0, 0, 0), d, (0, -.35, -.94))) for d in ((40, -215, 60), (55, -205, 105))]
    w = .5 + .5 * k(1, .16)
    C["arma_q"] = quat(A.slerp(np.broadcast_to(M[0][:3, :3], (T, 3, 3)), np.broadcast_to(M[1][:3, :3], (T, 3, 3)), w))
    C["arma_p"] = p / 1000
    p = np.c_[330 + 0 * b, -235 - 55 * b, 850 + 12 * k(2, .30) + 5 * b]
    da, db = (np.array(_mao_da_tenaz(c, np.array(PR.matriz_tenaz_na_pose((0, 0, 0), d)))) for d in ((-95, -375, -30), (-120, -370, 25)))
    w = (.5 - .5 * k(1, .16))[:, None]
    C["maoL"], C["dedL"], C["palL"] = p / 1000, da[0] * (1 - w) + db[0] * w, da[1] * (1 - w) + db[1] * w
    return c.ciclo(C, vento=np.tile([0, .8, 0.], (T, 1)), saia=ANDA)


def correr(c):
    """Corre ereto, de perna curta e rápida, com a barriga atrasada; martelo junto ao peito, tenaz fechada ao lado da coxa."""
    T = 21
    C, v = nova(c, T), VEL["run-loop"]
    passada(C, "R", 0, v, .43, -.025, -.135, .105, 8, -30, -50, fora=20, abre=.030)
    passada(C, "L", .5, v, .43, -.025, .135, .105, 8, -30, -50, fora=20, abre=.030)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.020 * k(1, .20), -.025 + .008 * k(2, .1), -.062 - .026 * k(2, .16)]
    C["quadril_r"] = np.c_[2 + 1.8 * k(2, .18), 3.4 * k(1, .18), 8 * k(1, .02)]
    C["sp0"] = np.c_[0 + 1.8 * k(2, .28), -2.0 * k(1, .20), -4.5 * k(1, .05)]
    C["sp1"] = np.c_[0 + 2.2 * k(2, .34), -1.8 * k(1, .24), -5.0 * k(1, .10)]
    C["sp2"] = np.c_[1 + 1.8 * k(2, .39), -.8 * k(1, .28), -4.5 * k(1, .14)]
    C["pesc"] = np.c_[3 - 2.0 * k(2, .40), 1.0 * k(1, .32), 3.4 * k(1, .16)]
    C["cabeca"] = np.c_[-3 - 2.0 * k(2, .45), 1.0 * k(1, .36), 2.8 * k(1, .20)]
    C["ombL"] = np.c_[z, 5 + 2.2 * k(2, .38), -8 + 2.8 * k(1, .16)]
    C["ombR"] = np.c_[z, -5 - 2.2 * k(2, .38), 9 + 2.8 * k(1, .16)]
    b = k(1, .08)
    C["arma_p"] = np.c_[-250 + 8 * b, -335 + 26 * b, 1130 + 20 * k(2, .34) + 10 * b] / 1000
    m = np.array(PR.matriz_martelo_na_pose((0, 0, 0), (75, -95, 200), (.1, -.9, -.4)))[:3, :3]
    C["arma_q"] = quat(A.eixo_ang((1, 0, 0), 5 * k(1, .18) + 3 * k(2, .42)) @ m)
    p = np.c_[384 + 0 * b, -90 - 70 * b, 835 + 18 * k(2, .34) + 4 * b]
    da, db = (np.array(_mao_da_tenaz(c, np.array(PR.matriz_tenaz_na_pose((0, 0, 0), d)))) for d in ((-18, -370, -130), (-55, -375, -50)))
    w = (.5 - .5 * k(1, .16))[:, None]
    C["maoL"], C["dedL"], C["palL"] = p / 1000, da[0] * (1 - w) + db[0] * w, da[1] * (1 - w) + db[1] * w
    C["ten_g"] = np.full((T, 1), 3.5)
    dedos(c, C)
    return c.ciclo(C, vento=np.tile([0, 3.5, 0.], (T, 1)), saia=ANDA)


def martelar(c):
    """O golpe: a tenaz entra pelo meio e varre a guarda do outro para fora; ele investe com o pé esquerdo e o martelo vem de lado, aberto, na altura da cabeça; o corpo gira com o ferro, freia e volta."""
    T = 40
    C = nova(c, T)
    C.chaves("quadril", (1, None), (4, (-.030, -.004, -.036)), (6.5, (-.052, .012, -.046)), (8.5, (-.050, .006, -.050)), (10.5, (-.022, -.100, -.072)), (13, (.014, -.225, -.096)), (15.5, (.034, -.255, -.112)), (18.5, (.034, -.250, -.108)), (25, (.010, -.150, -.066)), (32, (-.006, -.056, -.026)), (37, None), (40, None))
    C.chaves("quadril_r", (1, None), (4, (-1, 0, -10)), (6.5, (-3, 0, -21)), (8.5, (-2, 0, -22)), (10.5, (3, 0, -10)), (13, (7, 0, 13)), (15.5, (9, 0, 28)), (18.5, (8, 0, 28)), (25, (3, 0, 12)), (33, (0, 0, 0)), (38, None), (40, None))
    for n, g, w in (("sp0", 1.0, .8), ("sp1", 1.1, 1.0), ("sp2", 1.0, 1.1)):
        C.chaves(n, (1, None), (4, (-3, 0, -6 * w)), (6.7, (-6 * g, 0, -12 * w)), (8.7, (-6 * g, 0, -13 * w)), (10.7, (1 * g, 0, -6 * w)), (13.2, (5 * g, 0, 6 * w)), (15.8, (7 * g, 0, 13 * w)), (18.8, (6 * g, 0, 13 * w)), (25, (2 * g, 0, 5 * w)), (33, (-2, 0, 0)), (38, None), (40, None))
    # os olhos não saem do inimigo: pescoço e cabeça desfazem o giro do corpo
    C.chaves("pesc", (1, None), (4, (9, 0, 11)), (6.5, (9, 0, 23)), (8.5, (9, 0, 25)), (10.7, (4, 0, 11)), (13.2, (0, 0, -12)), (15.8, (-1, 0, -27)), (18.8, (0, 0, -27)), (25, (6, 0, -11)), (35, None), (40, None))
    C.chaves("cabeca", (1, None), (4, (7, 0, 12)), (6.5, (7, 0, 25)), (8.5, (6, 0, 27)), (10.7, (-4, 0, 12)), (13.2, (-10, 0, -13)), (15.8, (-13, 0, -28)), (18.8, (-12, 0, -28)), (25, (-2, 0, -11)), (35, None), (40, None))
    C.chaves("ombL", (1, None), (4, (0, 0, -12)), (6.5, (0, -2, -20)), (9.5, (0, -2, -22)), (12, (0, 0, -4)), (15, (0, 3, 6)), (19, (0, 3, 5)), (28, (0, 5, -6)), (37, None), (40, None))
    C.chaves("ombR", (1, None), (4, (0, -8, 6)), (6.5, (0, -9, 4)), (8.5, (0, -9, 4)), (10.5, (0, -10, 9)), (13, (0, -8, 18)), (15.5, (0, -4, 21)), (18.5, (0, -4, 21)), (27, (0, -5, 10)), (37, None), (40, None))
    # o pé esquerdo entra com o golpe e volta depois dele; o direito gira na ponta e empurra
    x, y = PARADO["peL"]
    C.chaves("peL", (1, None), (7, None), (11.6, (x - .015, y - .340)), (23, (x - .015, y - .340)), (30, None), (40, None))
    C.chaves("altL", (1, 0), (7, 0), (9.3, .062), (11.6, 0), (23, 0), (26.5, .046), (30, 0), (40, 0))
    C.chaves("incL", (1, 0), (6.6, 0), (8.4, -14), (11.3, 15), (12.8, 0), (22.5, 0), (25, 10), (28.8, -9), (31, 0), (40, 0))
    C.chaves("girL", (1, None), (7, None), (11.6, 14), (23, 14), (30, None), (40, None))
    C.chaves("incR", (1, 0), (8, 0), (12, -20), (15.5, -30), (19, -27), (26, 0), (40, 0))
    C["segue"] = C.curva((1, 1), (4, 0), (T, 0))[:, None]
    # tenaz: sobe fechada pelo meio, cruza e varre para fora, para a esquerda dele; fica alta e aberta do corpo enquanto o martelo passa
    tenaz(c, C, (1, None), (4, (185, -430, 1110), (-200, -315, 110)), (6.8, (120, -470, 1210), (-210, -290, 150)), (8.6, (120, -545, 1245), (-170, -310, 160)), (10.4, (215, -640, 1245), (0, -360, 150)), (12, (360, -580, 1205), (170, -330, 110)), (14, (455, -400, 1110), (270, -280, 40)), (18, (465, -360, 1085), (285, -265, 30)),
          (24, (330, -430, 1050), (20, -385, 50)), (30, (255, -395, 1000), (-130, -363, 45)), (36, None), (40, None))
    abrir(c, C, (1, 5), (40, 5))
    # martelo: sobe atrás do ombro direito; desce em diagonal, de fora para dentro, e acerta com a face na altura da cabeça; passa e freia à frente da barriga
    martelo(C, (1, None), (4, (-352, -115, 1235), (-4, -30, 227), (.1, -1, -.1)), (6.5, (-440, 60, 1450), (-30, 85, 210), (.2, -.90, .36)), (8.6, (-445, 70, 1478), (-34, 100, 202), (.2, -.88, .40)), (10.4, (-440, -310, 1540), (-60, 0, 222), (.3, -.95, .1)),
            (11.8, (-310, -690, 1470), (-40, -98, 204), (.40, -.80, -.42)), (13, (-130, -880, 1340), (10, -138, 184), (.50, -.62, -.60)), (14, (0, -900, 1215), (45, -160, 160), (.50, -.55, -.68)), (15.6, (80, -855, 1085), (75, -165, 145), (.45, -.52, -.73)), (18.6, (84, -845, 1070), (77, -165, 143), (.45, -.52, -.73)),
            (23.5, (-20, -700, 1045), (90, -165, 130), (.35, -.45, -.82)), (29, (-160, -480, 1040), (95, -165, 130), (.1, -.5, -.86)), (36, None), (40, None))
    M, rel = c.acao(C, entra=3, sai=5, sai_panos=7, entra_panos=3, saia=ANDA, humano=4, liso=6)
    couro_com_a_perna(c, M, 5, 38)
    return M, rel


def prender(c):
    """`attack_2`, o golpe de quem já segura: a tenaz entra aberta, morde e prende, com o martelo armado atrás do ombro (a armada, 11-21, aguenta parada: o outro puxa e ele não larga);
    depois o puxão para o quadril vira o tronco inteiro e o martelo cai no mesmo giro."""
    T = 58
    C = nova(c, T)
    C.chaves("quadril", (1, None), (3.5, (-.018, .004, -.030)), (6, (-.006, -.070, -.064)), (8.6, (.008, -.172, -.098)), (11, (.004, -.166, -.104)), (14, (.008, -.180, -.100)), (17, (.002, -.164, -.108)), (21, (.004, -.176, -.112)), (23.6, (-.034, -.070, -.086)), (25.4, (-.030, -.078, -.080)), (27.4, (-.006, -.150, -.134)),
             (29, (-.006, -.146, -.131)), (32, (-.006, -.144, -.126)), (39, (-.014, -.080, -.060)), (47, (-.004, -.046, -.018)), (52, None), (58, None))
    C.chaves("quadril_r", (1, None), (3.5, (-1, 0, -9)), (8.6, (4, 0, -19)), (11, (3, 0, -20)), (14, (4, 0, -19)), (17, (3, 0, -21)), (21, (4, 0, -23)), (23.6, (-4, 0, 6)), (25.4, (-2, 0, 14)), (27.4, (6, 0, 22)), (32, (5, 0, 21)), (39, (2, 0, 10)), (48, (0, 0, 0)), (53, None), (58, None))
    for n, g, a in (("sp0", 1.0, 0.), ("sp1", 1.1, .3), ("sp2", 1.0, .5)):
        C.chaves(n, (1, None), (3.5, (-3, 0, -5 * g)), (8.6 + a, (5 * g, 0, -9 * g)), (11 + a, (4 * g, 0, -10 * g)), (14 + a, (5 * g, 0, -9.5 * g)), (17 + a, (3.6 * g, 0, -10.5 * g)), (21 + a, (4.5 * g, 0, -12 * g)), (23.6 + a, (-6 * g, 0, 1 * g)), (25.2 + a, (-4 * g, 0, 6 * g)), (27.4 + a, (8 * g, 0, 10 * g)),
                 (32, (7 * g, 0, 10 * g)), (39, (2, 0, 4 * g)), (48, (-2.5, 0, 0)), (53, None), (58, None))
    # olhos no inimigo: pescoço e cabeça desfazem o giro do corpo
    C.chaves("pesc", (1, None), (3.5, (8, 0, 9)), (8.6, (1, 0, 22)), (14, (1, 0, 22)), (21, (1, 0, 26)), (23.8, (8, 0, -3)), (25.6, (5, 0, -14)), (27.6, (0, 0, -23)), (32, (1, 0, -23)), (39, (7, 0, -9)), (50, None), (58, None))
    C.chaves("cabeca", (1, None), (3.5, (5, 0, 9)), (8.6, (-7, 0, 23)), (14, (-7, 0, 23)), (21, (-7, 0, 28)), (23.8, (6, 0, -4)), (25.6, (0, 0, -15)), (27.6, (-6, 0, -24)), (32, (-5, 0, -24)), (39, (2, 0, -9)), (50, None), (58, None))
    C.chaves("ombL", (1, None), (3.5, (0, 2, 0)), (8.6, (0, 3, -28)), (14, (0, 3, -26)), (17, (0, 4, -28)), (21, (0, 3, -28)), (23.8, (0, 7, 2)), (27.4, (0, 6, 4)), (32, (0, 6, 3)), (41, (0, 5, -6)), (53, None), (58, None))
    C.chaves("ombR", (1, None), (4, (0, -9, 4)), (8.6, (0, -12, 2)), (21, (0, -12, 1)), (23.8, (0, -12, 5)), (25.6, (0, -9, 12)), (27.4, (0, -3, 24)), (32, (0, -3, 23)), (41, (0, -5, 13)), (53, None), (58, None))
    # o esquerdo entra com a tenaz e fica; no puxão o calcanhar dele crava; volta no fim
    x, y = PARADO["peL"]
    C.chaves("peL", (1, None), (4, None), (8, (x - .010, y - .270)), (38, (x - .010, y - .270)), (46, None), (58, None))
    C.chaves("altL", (1, 0), (4, 0), (6, .055), (8, 0), (38, 0), (42, .046), (46, 0), (58, 0))
    C.chaves("incL", (1, 0), (3.6, 0), (5.2, -14), (7.8, 14), (9.4, 0), (21.5, 0), (23.6, 10), (25.2, 7), (27, 0), (37, 0), (39.5, 10), (44.6, -9), (47, 0), (58, 0))
    C.chaves("girL", (1, None), (4, None), (8, 14), (38, 14), (46, None), (58, None))
    C.chaves("incR", (1, 0), (5, 0), (8.6, -18), (11, -16), (14, -18), (17, -15), (21, -18), (23.6, 0), (25, 0), (27.4, -16), (32, -13), (39, 0), (58, 0))
    C["segue"] = C.curva((1, 1), (4, 0), (T, 0))[:, None]
    # tenaz: abre, entra reta à altura do peito, morde no 9 e prende: a boca treme com a força do outro; no puxão vem até o quadril; larga no 33
    tenaz(c, C, (1, None), (3.5, (290, -270, 1070), (-30, -384, 60)), (6, (255, -520, 1120), (-60, -374, 90)), (8.6, (180, -790, 1140), (-80, -368, 95)), (11, (184, -764, 1134), (-80, -369, 90)), (14, (178, -792, 1142), (-76, -368, 98)), (17, (186, -758, 1129), (-84, -369, 86)), (21, (180, -776, 1135), (-80, -368, 92)),
          (23.8, (242, -400, 1010), (-140, -360, 30)), (25.4, (246, -346, 982), (-180, -343, 5)), (27.4, (238, -400, 962), (-180, -343, -8)), (32, (238, -396, 965), (-175, -346, -2)), (36, (262, -400, 1005), (-140, -360, 30)), (43, (245, -385, 1000), (-150, -355, 45)), (51, None), (58, None))
    abrir(c, C, (1, 5), (2, 5), (5, ABRE), (7.6, ABRE), (9, 5.4), (31.5, 5.4), (34, ABRE), (38, ABRE), (45, 5), (58, 5))
    # martelo: sobe atrás do ombro e espera; cai reto por cima, curto, com o tronco atrás dele
    martelo(C, (1, None), (3.5, (-352, -115, 1235), (-4, -30, 227), (.1, -1, -.1)), (6.5, (-430, -20, 1430), (-30, 60, 218), (.2, -.92, .30)), (9, (-440, -80, 1490), (-34, 92, 206), (.2, -.90, .37)), (14, (-438, -96, 1486), (-34, 92, 206), (.2, -.90, .37)), (17, (-442, -78, 1494), (-34, 95, 204), (.2, -.89, .38)), (21, (-446, -66, 1506), (-34, 108, 198), (.2, -.88, .42)),
            (23.4, (-415, -150, 1540), (-40, 60, 215), (.25, -.92, .28)), (25, (-300, -450, 1515), (-22, -55, 225), (.15, -.97, -.15)), (26, (-225, -690, 1365), (12, -140, 180), (.12, -.75, -.65)), (27, (-185, -795, 1175), (30, -190, 126), (.1, -.55, -.83)), (28.4, (-182, -792, 1155), (32, -194, 118), (.1, -.52, -.85)), (32, (-184, -772, 1160), (34, -192, 122), (.1, -.53, -.84)),
            (38, (-195, -530, 1080), (78, -178, 128), (0, -.6, -.8)), (46, (-240, -370, 1040), (106, -160, 131), (0, -.7, -.7)), (53, None), (58, None))
    M, rel = c.acao(C, entra=3, sai=5, sai_panos=8, entra_panos=3, saia=ANDA, humano=4, liso=6)
    couro_com_a_perna(c, M, 4, 54)
    return M, rel


def ferrar(c):
    """`work-loop`, o ofício. Agarra, puxa, bate, bate: a tenaz entra de fora e morde; o corpo todo puxa; duas marteladas curtas, como em cravo de ferradura."""
    T = 54
    C = nova(c, T)
    C.chaves("quadril", (1, None), (4, (-.030, .000, -.030)), (7, (-.050, .015, -.032)), (9, (-.020, -.070, -.060)), (12, (.012, -.180, -.100)), (13, (.012, -.180, -.102)), (16, (-.030, -.085, -.085)), (18, (-.045, -.050, -.070)), (19, (-.040, -.058, -.066)), (21, (-.010, -.118, -.112)), (22.5, (-.010, -.116, -.111)), (24.5, (-.016, -.100, -.088)),
             (27, (-.008, -.120, -.130)), (28.5, (-.008, -.118, -.128)), (33, (-.010, -.095, -.088)), (40, (-.022, -.050, -.040)), (47, None), (54, None))
    C.chaves("quadril_r", (1, None), (4, (-1, 0, -9)), (7, (-2, 0, -16)), (9, (1, 0, -14)), (12, (4, 0, -14)), (13, (4, 0, -13)), (16, (-3, 0, 10)), (18, (-5, 0, 16)), (19, (-4, 0, 15)), (21, (2, 0, 18)), (24.5, (0, 0, 15)), (27, (3, 0, 18)), (33, (1, 0, 10)), (42, (0, 0, 0)), (48, None), (54, None))
    for n, g, a in (("sp0", 1.0, 0.), ("sp1", 1.1, .3), ("sp2", 1.0, .6)):
        C.chaves(n, (1, None), (4, (-3, 0, -5)), (7 + a * .3, (-6, 0, -9 * g)), (9, (0, 0, -8 * g)), (12, (4 * g, 0, -7 * g)), (13, (4 * g, 0, -6 * g)), (16 + a, (-4, 0, 3 * g)), (18 + a, (-8 * g, 0, 1 * g)), (19 + a, (-7, 0, 2 * g)), (21, (4 * g, 0, 6 * g)), (22.5, (4 * g, 0, 6 * g)), (24.5 + a, (0, 0, 4 * g)),
                 (27, (5.5 * g, 0, 6.5 * g)), (28.5, (5.5 * g, 0, 6 * g)), (33, (3, 0, 3 * g)), (42, (-1, 0, 0)), (49, None), (54, None))
    C.chaves("pesc", (1, None), (4, (8, 0, 6)), (7, (7, 0, 14)), (12, (-2, 0, 10)), (16, (8, 0, -8)), (18, (10, 0, -10)), (21, (6, 0, -12)), (25, (5, 0, -12)), (27, (6, 0, -12)), (33, (14, 0, -8)), (42, (12, 0, 0)), (50, None), (54, None))
    C.chaves("cabeca", (1, None), (4, (6, 0, 6)), (7, (5, 0, 14)), (12, (-6, 0, 12)), (16, (8, 0, -10)), (18, (8, 0, -12)), (21, (2, 0, -14)), (25, (4, 0, -12)), (27, (2, 0, -14)), (30, (8, 5, -12)), (34, (10, 6, -8)), (43, (8, 0, 0)), (50, None), (54, None))
    C.chaves("ombL", (1, None), (4, (0, 3, -4)), (7, (0, 2, 2)), (10, (0, 4, -14)), (12, (0, 3, -26)), (13, (0, 3, -25)), (16, (0, 6, -4)), (18, (0, 7, 2)), (21, (0, 5, -6)), (33, (0, 5, -8)), (49, None), (54, None))
    C.chaves("ombR", (1, None), (4, (0, -8, 4)), (7, (0, -15, -8)), (12, (0, -12, 2)), (17, (0, -12, 6)), (19, (0, -12, 8)), (21, (0, -4, 24)), (22.5, (0, -5, 23)), (24.5, (0, -9, 14)), (27, (0, -2, 24)), (28.5, (0, -2, 23)), (36, (0, -5, 14)), (49, None), (54, None))
    # passo de 280 com o esquerdo; no puxão o peso volta ao direito; no fim o pé recolhe
    x, y = PARADO["peL"]
    C.chaves("peL", (1, None), (7, None), (11.4, (x - .015, y - .280)), (36, (x - .015, y - .280)), (44, None), (54, None))
    C.chaves("altL", (1, 0), (7, 0), (9.2, .060), (11.4, 0), (36, 0), (40, .046), (44, 0), (54, 0))
    C.chaves("incL", (1, 0), (6.5, 0), (8, -14), (11.2, 15), (13, 0), (15.5, 0), (17.5, 9), (19, 7), (20.6, 0), (35, 0), (37.5, 10), (42.6, -9), (45, 0), (54, 0))
    C.chaves("girL", (1, None), (7, None), (11.4, 14), (36, 14), (44, None), (54, None))
    C.chaves("incR", (1, 0), (8, 0), (11, -20), (13, -20), (16, 0), (19, 0), (21, -13), (23, -11), (25, -9), (27, -15), (30, -12), (36, 0), (54, 0))
    C["segue"] = C.curva((1, 1), (5, 0), (T, 0))[:, None]
    # tenaz: abre para fora, entra de fora para dentro, morde e volta puxada até a cintura
    tenaz(c, C, (1, None), (4, (300, -280, 1030), (40, -385, 40)), (7, (400, -200, 1090), (190, -335, 60)), (9, (400, -340, 1070), (90, -375, 30)), (12, (185, -640, 1000), (-40, -388, 0)), (13, (182, -637, 994), (-40, -388, -5)), (15, (195, -470, 975), (-95, -375, 0)), (17.5, (232, -345, 975), (-195, -335, 12)), (18.5, (232, -340, 975), (-200, -333, 12)),
          (21, (228, -404, 962), (-200, -333, -4)), (24.5, (230, -398, 966), (-200, -333, 6)), (27, (226, -408, 952), (-200, -333, -8)), (29, (226, -406, 955), (-200, -333, -4)), (33, (250, -400, 985), (-150, -355, 20)), (40, (235, -375, 990), (-165, -345, 45)), (48, None), (54, None))
    abrir(c, C, (1, 5), (3, 5), (6, ABRE), (11, ABRE), (12, 5.6), (13, 5.4), (28, 5.4), (30.5, ABRE), (35, ABRE), (41, 5), (54, 5))
    # martelo: arma atrás do ombro direito, bate por cima, quica, bate de novo mais baixo
    martelo(C, (1, None), (4, (-352, -115, 1235), (-4, -30, 227), (.1, -1, -.1)), (7, (-430, 50, 1440), (-30, 85, 210), (.2, -.90, .36)), (12, (-430, -170, 1440), (-45, 20, 224), (.25, -.95, .15)), (17, (-425, -150, 1470), (-60, 40, 218), (.35, -.90, .25)), (18.4, (-420, -145, 1480), (-60, 45, 217), (.35, -.90, .27)),
            (19.6, (-320, -330, 1440), (-20, -50, 226), (.1, -.98, -.13)), (20.4, (-215, -480, 1270), (30, -150, 175), (.1, -.75, -.65)), (21, (-150, -590, 1085), (55, -200, 105), (.1, -.45, -.88)), (22, (-150, -588, 1088), (55, -200, 107), (.1, -.45, -.88)),
            (24.5, (-185, -465, 1250), (40, -120, 196), (.1, -.85, -.5)), (26, (-155, -530, 1160), (48, -170, 150), (.1, -.65, -.74)), (27, (-150, -585, 1050), (55, -202, 100), (.1, -.45, -.88)), (28.5, (-151, -581, 1055), (55, -202, 102), (.1, -.45, -.88)),
            (33, (-200, -430, 1060), (80, -175, 131), (0, -.6, -.8)), (41, (-245, -345, 1035), (108, -160, 130), (0, -.7, -.7)), (48, None), (54, None))
    M, rel = c.acao(C, entra=4, sai=8, sai_panos=9, saia=ANDA, humano=4, liso=6)
    couro_com_a_perna(c, M, 5, 50)
    return M, rel


def apanhar(c):
    """A barriga absorve: o couro treme, o tronco vai para trás, tenaz e martelo cruzam na frente. Os pés não saem do chão."""
    T = 14
    C = nova(c, T)
    C.chaves("quadril", (1, None), (3, (0, .030, -.030)), (5.5, (0, .042, -.052)), (8, (0, .010, -.045)), (12, None), (14, None))
    C.chaves("quadril_r", (1, None), (3, (6, 0, -3)), (5.5, (4, 0, -4)), (8, (0, 0, -2)), (12, None), (14, None))
    C.chaves("sp0", (1, None), (3, (3, 0, -2)), (5.5, (-5, 0, -3)), (8, (-6, 0, -1)), (12.5, None), (14, None))
    C.chaves("sp1", (1, None), (3, (2, 0, -2)), (6, (-7, 0, -3)), (8.5, (-5, 0, -1)), (13, None), (14, None))
    C.chaves("sp2", (1, None), (3, (0, 0, -2)), (6.3, (-7, 0, -3)), (9, (-3, 0, 0)), (13, None), (14, None))
    C.chaves("pesc", (1, None), (3, (17, 0, 0)), (6, (20, 0, 2)), (9, (14, 0, 2)), (13, None), (14, None))
    C.chaves("cabeca", (1, None), (3, (15, 0, 0)), (6, (14, -3, 2)), (9, (8, 0, 2)), (13, None), (14, None))
    C.chaves("ombL", (1, None), (4, (0, 0, -16)), (8, (0, 2, -15)), (13, None), (14, None))
    C.chaves("ombR", (1, None), (4, (0, 0, 16)), (8, (0, -2, 15)), (13, None), (14, None))
    C.chaves("incL", (1, 0), (3, 0), (5.5, 7), (8, 0), (14, 0))
    C.chaves("incR", (1, 0), (3, 0), (5.5, 7), (8, 0), (14, 0))
    C["segue"] = C.curva((1, 1), (4, 0), (T, 0))[:, None]
    tenaz(c, C, (1, None), (4, (215, -365, 1040), (-200, -320, 95)), (7, (215, -372, 1050), (-205, -315, 105)), (12.5, None), (14, None))
    martelo(C, (1, None), (4, (-205, -365, 1105), (125, -100, 168), (0, -.86, -.5)), (7, (-200, -372, 1115), (130, -95, 168), (0, -.86, -.5)), (12.5, None), (14, None))
    abrir(c, C, (1, 5), (4, 3.5), (8, 4), (13, 5), (14, 5))
    return c.acao(C, entra=2, sai=4, sai_panos=4, entra_panos=1, saia=dict(ANDA, entra=1))


def avistar(c):
    """Avistou o inimigo: leva o susto (ombros sobem, barriga para trás), planta-se, aponta o martelo para ele de braço quase esticado e a tenaz sobe à frente do peito; segura e volta à guarda."""
    T = 36
    C = nova(c, T)
    C.chaves("quadril", (1, None), (4.5, (0, .034, -.034)), (7.5, (.002, .036, -.042)), (12.5, (.010, -.135, -.062)), (14.5, (.010, -.127, -.058)), (22.5, (.010, -.125, -.060)), (28, (.006, -.080, -.036)), (33.5, None), (36, None))
    C.chaves("quadril_r", (1, None), (4.5, (-3, 0, -2)), (7.5, (-3, 0, 0)), (12.5, (4, 0, 18)), (22.5, (4, 0, 18)), (33, None), (36, None))
    for n, g in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (4.8, (-6 * g, 0, -1)), (7.5, (-6.5 * g, 0, 1)), (12.8, (3 * g, 0, 9 * g)), (15, (2 * g, 0, 8.4 * g)), (22.8, (2.2 * g, 0, 8.4 * g)), (33.5, None), (36, None))
    # olhos no inimigo: pescoço e cabeça desfazem o giro do corpo
    C.chaves("pesc", (1, None), (3.6, (14, 0, 1)), (7, (13, 0, -2)), (12.5, (-1, 0, -19)), (23, (0, 0, -18)), (33.5, None), (36, None))
    C.chaves("cabeca", (1, None), (4, (8, 0, 1)), (7.4, (7, 0, -2)), (12.6, (-9, 0, -24)), (23, (-8, 0, -23)), (33.5, None), (36, None))
    C.chaves("ombL", (1, None), (4.5, (0, -10, -6)), (7.5, (0, -9, -8)), (12.5, (0, -2, -10)), (23, (0, -2, -10)), (33, None), (36, None))
    C.chaves("ombR", (1, None), (4.5, (0, 10, 6)), (7.5, (0, 8, 10)), (12.5, (0, 2, 20)), (23, (0, 2, 19)), (33, None), (36, None))
    C["segue"] = C.curva((1, 1), (4, 0), (27, 0), (36, 1))[:, None]
    # o pé esquerdo avança meio passo e finca; volta depois
    x, y = PARADO["peL"]
    C.chaves("peL", (1, None), (6.5, None), (11.6, (x + .010, y - .170)), (24, (x + .010, y - .170)), (31, None), (36, None))
    C.chaves("altL", (1, 0), (6.5, 0), (9, .045), (11.6, 0), (24, 0), (27.5, .035), (31, 0), (36, 0))
    C.chaves("incL", (1, 0), (6, 0), (7.6, -10), (11.2, 11), (13, 0), (23.5, 0), (25.5, 9), (30.2, -7), (32.5, 0), (36, 0))
    C.chaves("incR", (1, 0), (9, 0), (12.5, -9), (23, -9), (29, 0), (36, 0))
    martelo(C, (1, None), (4.5, (-262, -262, 1075), (60, -130, 183), (0, -.8, -.6)), (8, (-240, -400, 1190), (35, -120, 197), (0, -.85, -.5)), (12.4, (-150, -835, 1310), (28, -165, 162), (0, -.70, -.71)), (15, (-152, -822, 1298), (28, -167, 160), (0, -.70, -.71)),
            (22.5, (-152, -822, 1299), (28, -167, 160), (0, -.70, -.71)), (28, (-205, -510, 1120), (75, -165, 145), (0, -.65, -.75)), (33.5, None), (36, None))
    tenaz(c, C, (1, None), (4.5, (222, -300, 1020), (-170, -330, 120)), (8, (235, -330, 1085), (-190, -250, 225)), (12.8, (242, -345, 1130), (-190, -190, 285)), (15, (242, -342, 1122), (-190, -194, 280)), (22.5, (242, -342, 1122), (-190, -194, 280)), (28, (225, -335, 1040), (-180, -315, 140)), (33.5, None), (36, None))
    abrir(c, C, (1, 5), (4, 5), (8, 6.5), (12.5, ABRE), (22, ABRE), (28, 6), (33, 5), (36, 5))
    return c.acao(C, humano=4, liso=6, entra=2, sai=4, sai_panos=5, entra_panos=2, saia=ANDA)


CORPO = ["cabeca", "touca", "camisa_corpo", "calca_E", "calca_D", "correias"]


def morrer(c):
    """Leva na barriga; a tenaz cai; recua com a mão na ferradura; senta de uma vez e o couro cobre as pernas; o martelo bate no chão; deita de costas."""
    T = 76
    C = nova(c, T)
    q = np.arange(1, T + 1)
    C.chaves("quadril", (1, None), (3, (0, .010, -.050)), (6, (0, .035, -.075)), (9, (.004, .040, -.070)), (14, (-.010, .120, -.090)), (17, (-.006, .160, -.098)), (19, (-.004, .170, -.125)), (22, (0, .215, -.235)), (25, (0, .290, -.430)), (28, (0, .385, -.665)), (30, (0, .434, -.764)), (32, (0, .437, -.768)), (35, (0, .438, -.780)), (46, (0, .438, -.780)), (53, (-.010, .430, -.790)), (58, (-.020, .410, -.795)), (62, (-.024, .402, -.800)), (76, (-.024, .402, -.800)))
    C.chaves("quadril_r", (1, None), (3, (10, 0, 0)), (6, (12, 0, -2)), (10, (7, 0, -2)), (18, (5, 0, 0)), (21, (4, 0, 0)), (25, (-16, 0, 0)), (28, (-31, 0, 0)), (30, (-33, 0, 0)), (33, (-33, 0, 0)), (39, (-32, 0, 0)), (46, (-33, -.5, 0)), (52, (-48, -3, -1)), (57, (-78, 0, -3)), (59, (-83, 3, -4)), (62, (-82, 3, -4)), (68, (-83, 3, -4)), (76, (-83, 3, -4)))
    for n, g, a in (("sp0", 1.0, 0.), ("sp1", 1.1, .4), ("sp2", 1.0, .8)):
        C.chaves(n, (1, None), (3 + a * .5, (10 * g, 0, 0)), (6 + a, (13 * g, 0, -1)), (10 + a, (8 * g, 0, 0)), (18, (4, 0, 0)), (22, (6, 0, 0)), (28, (10 * g, 0, 0)), (30 + a, (9 * g, 0, 0)), (32.5 + a, (16 * g, 0, 0)), (36 + a, (11 * g, 0, 0)), (46, (11 * g, 0, 0)), (52, (10 * g, 1, 0)), (57, (5 * g, 0, 0)), (59, (1, 0, 0)), (62, (2, 0, 0)), (68, (1.5, 0, 0)), (76, (1.5, 0, 0)))
    C.chaves("pesc", (1, None), (3, (18, 0, 0)), (7, (16, 0, 0)), (12, (8, 0, 0)), (18, (10, 0, 0)), (25, (14, 0, 0)), (30, (8, 0, 0)), (33, (26, 0, 0)), (37, (18, 0, 0)), (46, (22, 0, 0)), (53, (20, 0, 0)), (58, (6, 0, -4)), (60, (2, -2, -8)), (68, (2, -3, -10)), (76, (2, -3, -10)))
    C.chaves("cabeca", (1, None), (3, (14, 0, 0)), (7, (12, 0, 0)), (12, (0, 0, 0)), (18, (6, 0, 0)), (25, (8, 0, 0)), (30, (0, 0, 0)), (33.5, (18, 0, 0)), (38, (10, 0, 0)), (46, (16, 0, 0)), (53, (14, 0, 0)), (58, (2, 0, -6)), (60.5, (-4, -4, -14)), (63, (-3, -4, -16)), (68, (-3, -4, -18)), (76, (-3, -4, -18)))
    C.chaves("ombL", (1, None), (6, (0, 2, -12)), (18, (0, 2, -18)), (33, (0, 8, -18)), (58, (0, 2, -16)), (76, (0, 2, -16)))
    C.chaves("ombR", (1, None), (6, (0, -2, 10)), (18, (0, -4, 8)), (33, (0, 8, 8)), (46, (0, 8, 6)), (58, (0, -4, -2)), (76, (0, -4, -2)))
    # passo atrás (direito, depois esquerdo); sentado, as pernas ficam livres e escorregam
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C.chaves("peR", (1, None), (8, None), (12.5, (xr - .010, yr + .190)), (76, (xr - .010, yr + .190)))
    C.chaves("altR", (1, 0), (8, 0), (10.2, .040), (12.5, 0), (76, 0))
    C.chaves("incR", (1, 0), (7.5, 0), (9, 10), (12, -12), (14, 0), (76, 0))
    C.chaves("peL", (1, None), (13, None), (17.5, (xl + .010, yl + .150)), (76, (xl + .010, yl + .150)))
    C.chaves("altL", (1, 0), (13, 0), (15.2, .036), (17.5, 0), (76, 0))
    C.chaves("incL", (1, 0), (12.5, 0), (14, 10), (17, -10), (19, 0), (76, 0))
    yr, yl, z0 = yr + .190, yl + .150, c.m.cab[P + "LeftFoot"][2]
    w = C.curva((1, 0), (20, 0), (24, 1), (76, 1))[:, None]
    C["pernaL"] = C["pernaR"] = w
    C.chaves("torR", (1, (xr - .01, yr, z0)), (20, (xr - .01, yr, z0)), (21.5, (-.211, yr - .008, z0)), (24, (-.220, yr - .130, z0 + .012)), (26, (-.232, -.060, z0 + .040)), (28, (-.245, -.190, z0 + .055)), (30, (-.255, -.262, z0 + .035)), (32, (-.265, -.275, z0 - .005)), (46, (-.268, -.280, z0 - .006)), (54, (-.235, -.330, z0 - .010)), (62, (-.225, -.411, z0 - .012)), (68, (-.226, -.413, z0 - .012)), (76, (-.226, -.413, z0 - .012)))
    C.chaves("torL", (1, (xl + .01, yl, z0)), (20, (xl + .01, yl, z0)), (21.5, (.211, yl - .008, z0)), (24, (.222, yl - .130, z0 + .012)), (26, (.236, -.130, z0 + .040)), (28, (.252, -.250, z0 + .055)), (30, (.265, -.318, z0 + .035)), (32, (.275, -.330, z0 - .005)), (46, (.280, -.335, z0 - .006)), (54, (.250, -.350, z0 - .010)), (62, (.235, -.411, z0 - .012)), (68, (.236, -.413, z0 - .012)), (76, (.236, -.413, z0 - .012)))
    C.chaves("rpeR", (1, (0, 0, -25)), (20, (0, 0, -25)), (27, (-6, 0, -24)), (30, (-34, 0, -22)), (33, (-26, 0, -24)), (46, (-28, 0, -26)), (54, (-40, 0, -30)), (62, (-48, 0, -38)), (68, (-48, 0, -40)), (76, (-48, 0, -40)))
    C.chaves("rpeL", (1, (0, 0, 25)), (20, (0, 0, 25)), (27, (-6, 0, 22)), (30, (-34, 0, 20)), (33, (-27, 0, 22)), (46, (-29, 0, 24)), (54, (-40, 0, 30)), (62, (-46, 0, 40)), (68, (-46, 0, 42)), (76, (-46, 0, 42)))
    C.chaves("jdR", (1, (-.40, -.92, 0)), (20, (-.40, -.92, 0)), (30, (-.40, -.40, .82)), (46, (-.44, -.30, .84)), (62, (-.50, -.10, .86)), (68, (-.52, -.10, .85)), (76, (-.52, -.10, .85)))
    C.chaves("jdL", (1, (.40, -.92, 0)), (20, (.40, -.92, 0)), (30, (.44, -.40, .82)), (46, (.48, -.30, .82)), (62, (.50, -.10, .86)), (68, (.52, -.10, .85)), (76, (.52, -.10, .85)))
    pouso.cabeca(c, C, toca=62, corpo=CORPO, de=27, colar=30)
    C["segue"] = C.curva((1, 1), (4, 0), (T, 0))[:, None]
    # tenaz: a mão abre e ela cai de chapa, à esquerda dele
    tenaz(c, C, (1, None), (3, (225, -345, 960), (-140, -350, 40)), (5, (250, -340, 930), (-120, -350, 0)), (76, (250, -340, 930), (-120, -350, 0)))
    g = 4905.
    cai = lambda q_: 925 - 500 * (q_ - 4) / 30 - g * ((q_ - 4) / 30) ** 2  # noqa: E731
    ks = [(1, (250, -340, 925), (-120, -350, 0)), (4, (250, -340, 925), (-120, -350, 0)), (8, (345, -325, cai(8)), (-85, -340, -90)), (11, (430, -300, cai(11)), (-70, -340, -120)), (14, (510, -275, 130), (-50, -350, -120), (0, -.2, 1)), (15, (532, -268, 60), (-45, -352, -25), (0, 0, 1)),
          (17, (562, -256, 52), (-32, -354, 30), (.1, 0, 1)), (19, (580, -250, 20), (-22, -356, 0)), (21, (583, -249, 20), (-20, -357, 0)), (76, (583, -249, 20), (-20, -357, 0))]
    qs, ps = _quadros(C, ks, lambda p, d, reb=(0, 0, 1): PR.matriz_tenaz_na_pose(p, tuple(np.array(p, float) + d), reb), C["ten_q"][0], None)
    C.chaves("ten_q", *qs), C.chaves("ten_p", *ps)
    C["ten_w"] = suave(3, 5.5, q)[:, None]
    abrir(c, C, (1, 5), (3, 5), (6, 7.5), (13, 7.5), (15, 3), (17, 6.5), (20, 5), (76, 5))
    tenaz_no_chao(c, C, 20)
    solta = np.array([10, 14, 6, 12, 16, 8, 14, 18, 8, 16, 18, 8, 4, -4, 6.])
    aperta = np.array([26, 34, 16, 30, 38, 18, 32, 38, 18, 30, 34, 16, 6, -6, 12.])
    a, b, d = (C.curva(*k)[:, None] for k in (((1, 1), (3, 1), (5, 0), (76, 0)), ((1, 0), (3, 0), (5, 1), (13, 1), (17, 0), (76, 0)), ((1, 0), (13, 0), (17, 1), (76, 1))))
    C["mao_deL"] = C["mao_deL"] * a + np.array([-8, 8, 4, -6, 8, 4, -4, 10, 4, -2, 10, 4, 0, 0, 0.]) * b + (aperta * .62) * d
    # a esquerda vai à ferradura e fica: ponto do couro no peito, levado pelo tronco
    M, _, _ = c.corpo(C)
    S = M[P + "Spine2"]
    v = c.m.verts("ferradura")
    f0 = c.m.V[v].mean(0)                                                       # a palma pousa de chapa no couro, por cima da ferradura
    a = c.m.verts("avental")
    a = a[np.linalg.norm(c.m.V[a] - f0, axis=1) < .075]
    fora = np.linalg.svd(c.m.V[a] - c.m.V[a].mean(0))[2][2]
    fora *= -np.sign(fora[1])
    ded = A.nrm(np.array([-.80, 0, .60]) - fora * (fora @ [-.80, 0, .60]))
    alvo = A.apl(S, f0 + fora * .018 - ded * .030)[:, 0]
    folga = C.curva((1, 0), (28, 0), (31, .55), (35, .5), (38, .1), (42, .15), (46, .4), (52, .4), (57, 0), (76, 0))[:, None]     # tronco dobrado: o couro sobe contra a mão
    alvo = alvo + folga * vez(S[:, :3, :3], fora * .022 + [0, 0, .030])
    k = suave(7, 17, q)[:, None]
    for n, val in (("mao", alvo), ("ded", vez(S[:, :3, :3], ded)), ("pal", vez(S[:, :3, :3], -fora))):
        C[n + "L"] = C[n + "L"] * (1 - k) + val * k
    C["maoL"] = C["maoL"] + np.c_[.02 * np.sin(np.pi * suave(6, 18, q)), -.06 * np.sin(np.pi * suave(6, 18, q)), np.zeros(T)]
    # martelo: pende da mão, bate uma vez no chão no 40, escapa e fica
    ch = 72.
    martelo(C, (1, None), (4, (-300, -330, 960), (60, -190, 110)), (10, (-345, -160, 900), (30, -225, 40), (0, -.2, -1)), (18, (-350, -60, 880), (10, -222, 45), (0, -.2, -1)), (24, (-390, 60, 760), (-30, -205, 105), (0, -.4, -.9)), (28, (-440, 180, 470), (-60, -195, 112), (0, -.4, -.9)), (30, (-440, 185, 300), (-70, -200, 95), (0, -.4, -.9)), (32, (-435, 180, 262), (-70, -205, 60), (0, -.2, -1)),
            (36, (-430, 150, 250), (-70, -190, 110), (0, -.5, -.85)), (38, (-430, 140, 235), (-70, -200, 90), (0, -.4, -.9)), (40, (-430, 135, 128), (-70, -215, -52), (0, .2, -1)), (42, (-430, 135, 140), (-70, -216, -36), (0, .1, -1)), (45, (-432, 140, 120), (-70, -216, -46), (0, .2, -1)), (50, (-440, 150, ch), (-68, -222, -8), (0, 0, -1)), (53, (-442, 152, 26), (-66, -223, 0), (-1, 0, 0)), (76, (-442, 152, 26), (-66, -223, 0), (-1, 0, 0)))
    c.arma_no_chao(C, 53, "martelo")
    C["arma_p"] = C["arma_p"] - np.c_[np.zeros((T, 2)), np.minimum(c.m.pele_lote({"sec_arma": A.afim(A.de_quat(C["arma_q"]), C["arma_p"]) @ np.linalg.inv(c.m.rest["sec_arma"])}, None, c.m.V[c.m.verts("martelo")], np.eye(len(c.m.ossos))[[c.m.ossos.index("sec_arma")] * len(c.m.verts("martelo"))])[..., 2].min(1), 0)]
    C["livreR"] = C.curva((1, 0), (48, 0), (54, 1), (76, 1))[:, None]
    C["soltaR"] = C.curva((1, 0), (46, 0), (51, 26), (56, 40), (76, 46))[:, None]
    C["mao_deR"], C["mao_pesoR"] = np.tile(solta + 6, (T, 1)), C.curva((1, 0), (48, 0), (57, 1), (76, 1))[:, None]
    C.chaves("maoR", (1, (-.440, .150, .10)), (48, (-.440, .150, .10)), (54, (-.500, .290, .060)), (58, (-.520, .390, .037)), (76, (-.520, .392, .035)))
    C.chaves("dedR", (1, (-.2, -.97, -.1)), (50, (-.2, -.97, -.1)), (58, (-.42, -.90, 0)), (76, (-.42, -.90, 0)))
    C.chaves("palR", (1, (.9, -.2, -.3)), (50, (.9, -.2, -.3)), (58, (.25, -.1, .96)), (76, (.2, -.1, .97)))
    n = np.arange(T)
    M, rel = c.acao(C, entra=2, entra_panos=1, sai=-1, chao=.045, chao_pano=20, quieto=64, tetos=dict(sec_camisa_T=60), lat=(-60, 95), dobra=62, largo="LR", solto=np.array([110., 14, 80]), humano=4,
                  saia=dict(mole=suave(28, 34, n), freia=64, entra=1, ar=.86, alvos=abas, k=dict(toca=150000., chao=150000., prega=500., amassa=120., murcho=60., lim_d=.05, escala=1.5, lim_e=(-.35, .0)),
                            depois=(suave(17, 24, n), dict(lim_d=.16, desl=15., prega=200.)), veste=(60 + 240 * suave(18, 22, n) * (1 - suave(33, 42, n))) * suave(15, 20, n) * (1 - .75 * suave(58, 68, n))))
    pouso.braco(c, M, "Left", de=50, toca=63, mao=("avental", "ferradura"), corpo=("avental", "camisa_corpo", "ferradura"))
    pouso.braco(c, M, "Right", de=56, toca=63)
    cauda(c, M, suave(26, 32, n) * (1 - suave(60, 70, n)))
    abas_ = ["sec_avental_E1", "sec_avental_D1", "sec_avental_E2", "sec_avental_D2"]
    print("   couro por cima da calça:", c.desencosta(M, ["avental"], ["calca_E", "calca_D"], abas_, peso=suave(16, 20, n), custo=1., folga=.004),
          "e da camisa ao deitar:", c.desencosta(M, ["avental"], ["camisa_barra", "calca_E", "calca_D"], abas_, peso=suave(49, 54, n), folga=.004, fundo=.03))
    return M, rel


def cauda(c, M, w):
    """Cauda da camisa no tombo: ele senta em cima dela. Vira para baixo das coxas só o bastante para não entrar no chão."""
    o, H = "sec_camisa_T", M[P + "Hips"]
    p, T = c.m.cab[o], len(H)
    v = c.m.verts("camisa_barra")
    v = v[c.m.W[v][:, c.m.ossos.index(o)] > .3]
    gs, z = np.arange(0, 121, 4.), []
    N = dict(M)
    gira = lambda g: H @ A.afim(np.broadcast_to(A.eixo_ang((1, 0, 0), -g), (T, 3, 3)), p - vez(np.broadcast_to(A.eixo_ang((1, 0, 0), -g), (T, 3, 3)), p))  # noqa: E731
    for g in gs:
        N[o] = gira(np.full(T, g))
        z.append(c.m.pele_lote(N, v)[..., 2].min(1))
    z = np.array(z)
    g = np.array([gs[np.argmax(z[:, t] > .006)] if (z[:, t] > .006).any() else gs[z[:, t].argmax()] for t in range(T)])
    q = np.arange(T)
    g = np.minimum(np.where(q < 28, g[28], g), 56 - 50 * suave(47, 58, q))                             # deitado, ela volta a acompanhar as pernas
    g = A.gauss(g, 1.5)
    print("   cauda da camisa:", [int(x) for x in g[26::5]])
    X = gira(g)
    a = lambda Y: A.apl(Y, p)[:, 0]  # noqa: E731
    R = A.slerp(M[o][:, :3, :3], X[:, :3, :3], w)
    M[o] = A.afim(R, a(M[o]) * (1 - w[:, None]) + a(X) * w[:, None] - vez(R, p))
    v = [(m, m.verts("camisa_barra", "camisa_avesso")) for m in (c.m, c.leve)]                       # o que ainda afunda sobe para dentro da calça, onde não se vê
    for _ in range(12):
        z = np.min([m.pele_lote(M, i)[..., 2].min(1) for m, i in v], 0)
        M[o][:, 2, 3] += A.gauss(maximum_filter1d(np.maximum(.001 - .010 * suave(58, 68, q) - z, 0) * (q > 25), 3), .8)


def tenaz_no_chao(c, C, de):
    """De `de` em diante a tenaz fica apoiada no z = 0."""
    R, T = c.m.rest, A.afim(A.de_quat(C["ten_q"]), C["ten_p"])
    z = []
    for m in (c.m, c.leve):
        for o, Mo in (("sec_tenaz", T @ np.linalg.inv(R["sec_tenaz"])), ("sec_tenaz_b", T @ np.linalg.inv(R["sec_tenaz"]) @ R["sec_tenaz_b"] @ A.afim(A.eixo_ang((1, 0, 0), C["ten_g"][:, 0] - PR.DESCANSO), np.zeros((C.T, 3))) @ np.linalg.inv(R["sec_tenaz_b"]))):
            z.append(A.apl(Mo, m.V[m.verts({"sec_tenaz": "tenaz", "sec_tenaz_b": "tenaz_b"}[o])])[..., 2].min(1))
    z = np.min(z, 0)
    q = np.arange(1, C.T + 1)
    C["ten_p"] = C["ten_p"] - np.c_[np.zeros((C.T, 2)), np.where(q >= de, z, np.minimum(z, 0))]


def _livre(n, T):
    q = np.arange(1, T + 1)
    z = np.zeros(T)
    return {"Left": (q > 2) * 1.0 if n == "death" else z, "Right": (q > 47) * 1.0 if n == "death" else z}


AV = ["avental", "avental_beirada", "reforco"]
def camisa_sob_a_correia(ob, versao, fx, folga=.009):
    """Na leve, dois vértices da camisa saem por cima da correia do ombro direito, junto ao pescoço: descem para `folga` por baixo dela."""
    if versao != "leve":
        return
    from mathutils.bvhtree import BVHTree
    me = ob.data
    F = lambda p: [tuple(me.polygons[i].vertices) for i in range(*map(int, fx[p]))]  # noqa: E731
    arv = BVHTree.FromPolygons([v.co for v in me.vertices], F("correias"))
    n = 0
    for i in {i for f in F("camisa_corpo") for i in f}:
        v = me.vertices[i].co
        if v.x < 0 and v.z > 1.43:
            p, nor, _, d = arv.find_nearest(v)
            s = (v - p).dot(nor)
            if d < .008 and s > -folga:
                me.vertices[i].co = v - nor * (s + folga)
                n += 1
    print(f"[domingos-vasques] camisa sob a correia: {n} vértices")


def roupa_junta(ob, versao, fx):
    """Camisa sob o peito do avental e correias sobre a camisa: cada uma leva os pesos do que está encostado nela, e não furam nem descolam quando o ombro sobe."""
    camisa_sob_a_correia(ob, versao, fx)
    n = [A.pesos_de(ob, fx, ["camisa_corpo"], ["avental"], *((.035, .075) if versao == "cheia" else (.05, .11)), so_por_baixo=True), A.pesos_de(ob, fx, ["correias"], ["camisa_corpo", "avental"], .03, .05),
         A.pesos_de(ob, fx, ["forro"], ["correias", "camisa_corpo"], .0025, .004), correia_assenta(ob, fx)]
    if versao == "leve":
        print("[domingos-vasques] leve: camisa recuada por baixo do couro em", camisa_por_baixo(ob, fx), "vértices")
    print(f"[domingos-vasques] {versao}: pesos iguais aos da peça encostada em {n[0]} vértices da camisa, {n[1]} das correias e {n[2]} do verso; {n[3]} das correias assentados na camisa")


def camisa_por_baixo(ob, fx, folga=.018):
    """Na leve os triângulos são grandes: a camisa coberta pelo peito do avental recua até `folga`, para a corda não sair pelo couro quando o braço cruza."""
    from mathutils.bvhtree import BVHTree
    me, n = ob.data, 0
    F = lambda p: [tuple(me.polygons[i].vertices) for i in range(*map(int, fx[p]))]  # noqa: E731
    arv = BVHTree.FromPolygons([v.co for v in me.vertices], F("avental"))
    for i in {i for f in F("camisa_corpo") for i in f}:
        v = me.vertices[i].co
        q, nor, _, d = arv.find_nearest(v)
        s = (v - q).dot(nor)
        if v.z > 1.0 and d < .05 and abs(s) > .5 * d and s > -folga:              # abs(s) ~ d: está atrás da face, não ao lado da beirada
            me.vertices[i].co = v - nor * (s + folga)
            n += 1
    return n


def correia_assenta(ob, fx, alta=.022, folga=.009, sobe=.004):
    """Entre o avental e o ombro a correia passava até 32 mm acima da camisa: com o tronco virado via-se o fundo por baixo dela. Desce para 9 mm; no alto do ombro,
    onde roçava, sobe 4. As duas faces e o verso vão juntos: largura e grossura não mudam."""
    from mathutils.bvhtree import BVHTree
    me = ob.data
    F = lambda p: [tuple(me.polygons[i].vertices) for i in range(*map(int, fx[p]))]  # noqa: E731
    arv = BVHTree.FromPolygons([v.co for v in me.vertices], F("camisa_corpo"))
    V = np.array([v.co for v in me.vertices])
    tira = BVHTree.FromPolygons(V.tolist(), F("correias"))
    cor = np.array(sorted({i for f in F("correias") for i in f}))
    d = np.zeros((len(cor), 3))
    for k, i in enumerate(cor):
        x, y, z = V[i]
        q, nor, _, r = arv.find_nearest(V[i])
        nor = np.array(nor)
        fora = r if (V[i] - np.array(q)) @ nor > 0 else 0.
        w = float(suave(1.335, 1.375, z)) * float(suave(-.05, -.08, y))
        d[k] = nor * (sobe * float(suave(1.38, 1.41, z)) * float(suave(-.075, -.045, y)) - max(fora - (alta + (folga - alta) * w), 0) * w)
    D = np.linalg.norm(V[cor][:, None] - V[cor][None], axis=-1)
    g = np.exp(-(D / .028) ** 2)
    d = g @ d / g.sum(1, keepdims=True)
    for i in range(*(lambda a: (min(a), max(a) + 1))([i for f in F("forro") for i in f])):
        q, nor, f, r = tira.find_nearest(V[i])
        if r < .004:                                                             # verso da correia: vai com a face dela, mesmo sem vértice em comum
            w = np.exp(-(np.linalg.norm(V[cor] - np.array(q), axis=1) / .012) ** 2) + 1e-9
            me.vertices[i].co = V[i] + w @ d / w.sum()
    for k, i in enumerate(cor):
        me.vertices[i].co = V[i] + d[k]
    verso_por_baixo(ob, fx)
    return int((np.linalg.norm(d, axis=1) > .001).sum())


def verso_por_baixo(ob, fx, fundo=.0024, voltas=60):
    """O verso da correia tem faces maiores que as dela: na curva do ombro o meio de uma delas saía por cima do couro (mancha preta no alto da correia direita).
    Desce até `fundo` abaixo da face de fora, conferido também no meio das faces do verso."""
    from mathutils.bvhtree import BVHTree
    me = ob.data
    F = lambda p: [tuple(me.polygons[i].vertices) for i in range(*map(int, fx[p]))]  # noqa: E731
    V = np.array([v.co for v in me.vertices])
    camisa, fora = BVHTree.FromPolygons(V.tolist(), F("camisa_corpo")), []
    for f in F("correias"):
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
        q, nor, _, _ = camisa.find_nearest(V[list(f)].mean(0))
        if n @ np.array(nor) > .3 * np.linalg.norm(n):
            fora.append(f)
    tira = BVHTree.FromPolygons(V.tolist(), fora)
    faces = [f for f in F("forro") if all(tira.find_nearest(V[i])[3] < .02 for i in f) and V[list(f)].mean(0)[2] > 1.3]
    for _ in range(voltas):
        mexe, conta = np.zeros_like(V), np.zeros(len(V))
        for f in faces:
            for a in range(len(f) - 2):
                t = (f[0], f[a + 1], f[a + 2])
                for u in range(7):
                    for v in range(7 - u):
                        b = np.array([u, v, 6 - u - v]) / 6
                        x = b @ V[list(t)]
                        q, nor, _, dist = tira.find_nearest(x)
                        s = (x - np.array(q)) @ np.array(nor)
                        if abs(s) > .4 * dist and s > -fundo:
                            for i, w in zip(t, b):
                                mexe[i] -= np.array(nor) * (s + fundo) * w
                                conta[i] += w
        if not conta.any():
            break
        V += mexe / np.maximum(conta, 1e-9)[:, None]
    for i in {i for f in faces for i in f}:
        me.vertices[i].co = V[i]


def couro_no_joelho(c, M):
    """idle-loop: na troca de peso o joelho esquerdo empurra a aba. Nas pontas o couro fica onde estava, porque as outras ações saem dali."""
    q = np.arange(1, len(M["sec_arma"]) + 1)
    r = c.desencosta(M, ["avental"], ["calca_E", "calca_D"], [f"sec_avental_{k}" for k in ("E1", "D1", "E2", "D2")], folga=.006, custo=.05, liso=20., peso=suave(3, 16, q) * (1 - suave(82, 95, q)))
    print("   couro do idle-loop à frente do joelho (mm, graus):", r)


def couro_com_a_perna(c, M, de, ate, folga=.006):
    """No passo, a coxa empurra a aba por dentro: os quatro ossos do couro andam com ela, nunca ao contrário."""
    q = np.arange(1, len(M["sec_arma"]) + 1)
    r = c.desencosta(M, ["avental"], ["calca_E", "calca_D"], [f"sec_avental_{k}" for k in ("E1", "D1", "E2", "D2")], folga=folga, custo=.05, liso=2., peso=suave(de - 3, de, q) * (1 - suave(ate - 4, ate, q)))
    print("   couro à frente da coxa (mm, graus):", r)


FICHA = A.Ficha(
    slug="domingos-vasques", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=PE.RAIO_MARTELO, minimo=PZ.MIN_D, pega=pega, prona=.5, parado=PARADO, vel=VEL,
    props=("sec_arma", "sec_tenaz", "sec_tenaz_b"), montado=montado, base_extra=base_extra,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": martelar, "hit": apanhar, "alert": avistar, "death": morrer, "work-loop": ferrar, "attack_2": prender},
    saia=dict(cima=["sec_avental_E1", "sec_avental_D1", "sec_camisa_T"], baixo=["sec_avental_E2", "sec_avental_D2"], pano=["avental", "camisa_barra"], pernas=["calca_E", "calca_D", "sapato_E", "sapato_D"], coxa=.085, joelho=.065, quadril=.10, folga=.010),
    obst={"Head": ("cabeca", "touca"), "Spine2": ("camisa_corpo", "avental"), "Spine1": ("camisa_corpo", "avental"), "Hips": ("avental", "camisa_barra", "correia_cintura")}, obst_alto={"Spine2": ("camisa_corpo",), "Spine1": ("camisa_corpo",)},
    r_alto=.062, r_ante=.050, r_mao=.045, polegares={"Right": "abraca"},
    op={"Right": dict(torce=60, dobra=36, lat=(4, 66), solto=np.array([22., 10, 50])), "Left": dict(torce=60, dobra=36, lat=(4, 66), solto=np.array([14., 7, 50]))},
    grupos=lambda: [
        A.Grupo([A.Painel(f"sec_avental_{k}1", (0, -1), 80, w=6.5, z=.62, lado=7, coxa=l_, copia=.55) for k, l_ in (("E", "Left"), ("D", "Right"))], ["avental"], ["calca_E", "calca_D"], .014),
        A.Grupo([A.Painel(f"sec_avental_{k}2", (0, -1), 60, w=6.0, z=.60, lado=4, volta=True, prumo=.8) for k in "ED"], ["avental"], ["calca_E", "calca_D", "sapato_E", "sapato_D"], .014, alav=.06),
        A.Grupo([A.Painel("sec_camisa_T", (0, 1), 45, w=8.5, z=.42, lado=6)], ["camisa_barra"], ["calca_E", "calca_D"], .013)],
    brisa=lambda T: np.c_[onda(T, (1, .15, .1)), onda(T, (2, .35, -.2)), np.zeros(T)],
    sem_mao=_livre, acerto_idle=couro_no_joelho, acerto_depois=roupa_junta,
    quadro={"attack": (2.5, (-.03, -.35, .98)), "attack_2": (2.5, (-.03, -.35, .98)), "work-loop": (2.5, (-.03, -.32, .86)), "death": (2.4, (0, .10, .70))},
    poses_rig=[("idle-loop", 1), ("walk-loop", 6), ("run-loop", 5), ("attack", 8), ("attack", 13), ("attack", 16), ("alert", 13), ("work-loop", 21), ("death", 76)],
    medir=dict(apoios=dict(pe_D=(["sapato_D"], ["RightFoot", "RightToeBase"], 13, 20), pe_E=(["sapato_E"], ["LeftFoot", "LeftToeBase"], 18, 20), assento=(["calca_E", "calca_D"], ["Hips", "LeftUpLeg", "RightUpLeg"], 31, 46)),
               arma=["martelo", "tenaz", "tenaz_b"], pano=["avental", "avental_beirada", "avental_avesso", "reforco", "camisa_barra", "camisa_avesso", "forro"], mao={"Left": ["mao_E"], "Right": ["mao_D"]},
               sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               corpo_todo=["cabeca", "touca", "bigode", "mao_E", "mao_D", "rolo_E", "rolo_D", "camisa_corpo", "camisa_barra", "avental", "calca_E", "calca_D", "sapato_E", "sapato_D", "correias", "correia_cintura"],
               pares={"mao_couro": (["mao_E", "mao_D"], ["avental"]), "camisa_couro": (["camisa_corpo"], ["avental"])},
               cobre={"perna_couro": (["calca_E", "calca_D"], ["avental"]), "perna_camisa": (["calca_E", "calca_D"], ["camisa_barra"])}))

if __name__ == "__main__":
    A.principal(FICHA, sys.argv[1:])
