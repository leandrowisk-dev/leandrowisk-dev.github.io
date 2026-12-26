"""Animações da Senhorinha (setor Animador): oito ações a 30 fps, iguais nas duas versões. Código comum em
../camponeses/comum/animacao.py.

    python3 personagens/senhorinha-fagundes/animacao.py base TRAB              # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py bracos TRAB [ação ...]                                     # ombro, cotovelo e punho dentro do alcance humano
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py saltos TRAB [ação ...]                                     # quanto cada junta e cada pano anda por quadro
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão

A vara é a "arma" da biblioteca comum: presa à mão direita, corre nela por `pegaR` (mm do pé da vara ao centro da palma), e tudo nela é escrito no mundo
(`segue` = 0). A esquerda, quando larga a vara, vai para poses presas ao peito ou à cabeça (`esquerda`).
"""
import copy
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

RASCUNHO = "SEM_PANO" in os.environ
PROVADAS = ("parada", "recolhe", "golpe", "alerta", "assobio", "chama", "encolhe", "ajoelhado", "deitado", "passo", "corrida")


def pega(s):
    """Ponto do eixo da vara a s mm do pé, no referencial dela (m)."""
    return np.array([PR.pega(float(x))[:] for x in np.atleast_1d(s)])


def base_extra(c):
    """A vara na T-pose, no referencial de quem a fez, e as poses provadas pelo Modelador."""
    d = {"arma0": np.array(c.vara0)}
    for k in PROVADAS:
        ps, _ = PZ.POSES[k](c)
        d |= {f"P_{k}|{o}": ps.delta(o) for o in ps.n}
    return d


def dedos(d, polegar=(0, 0, 0)):
    """Postura solta da mão: três dobras por dedo e o polegar."""
    return [float(x) for n in A.Corpo.NOMES for x in d[n]] + [float(x) for x in polegar]


CHAPA = dedos(PZ.CHAPA, (0, -4, 0))
PUNHO = dedos(PZ.PUNHO, (10, -24, 0))
SOLTA = dedos(PZ.SOLTA, (6, -8, 0))
ABERTA = dedos({"Index": (2, 8, 4), "Middle": (4, 10, 6), "Ring": (8, 14, 8), "Pinky": (12, 18, 10)}, (0, -8, 4))
ASSOBIO = dedos({"Index": (12, 18, 8), "Middle": (14, 20, 8), "Ring": (78, 95, 55), "Pinky": (80, 96, 56)}, (16, -30, 0))
MOLE = dedos({"Index": (7, 13, 8), "Middle": (9, 14, 8), "Ring": (9, 15, 9), "Pinky": (8, 14, 9)}, (2, -4, 4))
S_D, S_E = 1085., 1212.
S_TRAS, INVESTE = 520., .440                                                     # na estocada: mm do pé da vara à mão de trás; passo do pé esquerdo (m)
PE_VARA = np.array([.020, -.380, 0.])
D0 = A.nrm(np.array([-.110, -.256, 1.841]) - PE_VARA)
OLHA = (5., 11.)                                                                 # parada, a cara vira um pouco para a esquerda dela: vigia o terreiro e tira a vara da frente dos olhos
PARADO = dict(quadril=(0, 0, -.006), peL=(.150, -.010), peR=(-.150, -.010), girL=12, girR=12, pegaR=S_D, pegaL=S_E, segue=0, pesc=(1, 0, OLHA[0]), cabeca=(1, 0, OLHA[1]))
VEL = {"walk-loop": .87, "run-loop": 2.0}
SAIA, PERNAS = ["vestido_saia"], ["meia_E", "meia_D", "sapato_E", "sapato_D"]
ANDA = dict(ar=.945, k=dict(atrito=15., amassa=30., toca=120000., chao=220000., piso=.010, escala_armado=.8))              # lã pesada, em pregas fundas
GIRO, GIRO_ABRE, GIRO_FORA = -1, 26., 35.                                        # alert: sentido em que a vara roda na palma; quanto os dedos abrem e quanto o pé dela vai para fora (graus)
LIVRE = {}


# ==========================================================================
# Vara e mão esquerda
# ==========================================================================
def cara(c, tag):
    """Pescoço e cabeça de uma pose provada, em graus dos canais `pesc` e `cabeca`."""
    from mathutils import Matrix
    R = [c.base[f"P_{tag}|{P}{o}"][:3, :3] for o in ("Spine2", "Neck", "Head")]
    return [tuple(np.degrees(np.array(Matrix((a.T @ b).tolist()).to_euler("XYZ")))) for a, b in zip(R, R[1:])]


def curto(a, b):
    """Giro mais curto de a para b (3, 3)."""
    a, b = A.nrm(np.asarray(a, float)), A.nrm(np.asarray(b, float))
    v = np.cross(a, b)
    n = np.linalg.norm(v)
    return np.eye(3) if n < 1e-9 else A.eixo_ang((v / n)[None], np.array([math.degrees(math.atan2(n, a @ b))]))[0]


def no_pe(pe, d, s=S_D):
    """(palma, direção) com o pé da vara em `pe` (m) e a palma a `s` mm dele."""
    d = A.nrm(np.asarray(d, float))
    return tuple(np.asarray(pe, float) + d * s / 1000), tuple(d)


def entre(palma, pe):
    """(palma, direção) com a palma em `palma` e o pé da vara para os lados de `pe` (m): para ele dar a volta por fora da saia."""
    return tuple(palma), tuple(A.nrm(np.asarray(palma, float) - np.asarray(pe, float)))


def vara(C, *ks, s=None):
    """(quadro, onde está a palma direita (m), do pé para a ponteira). None = parada. A mão corre na vara por `pegaR`, já escrito. `s`: em vez da palma, o ponto a `s` mm do pé."""
    pq, pp = C.padrao["arma_q"], C.padrao["arma_p"]
    R0 = A.de_quat(pq)
    qs, ps, ant = [], [], pq
    for k in ks:
        q = pq if k[1] is None else quat((curto(D0, k[2]) @ R0)[None])[0]
        q = -q if q @ ant < 0 else q
        ant = q
        qs.append((k[0], q))
        ps.append((k[0], R0 @ pega(S_D if s is None else s)[0] + pp if k[1] is None else np.array(k[1], float)))
    C.chaves("arma_q", *qs), C.chaves("arma_p", *ps)
    C["arma_p"] = C["arma_p"] - vez(A.de_quat(C["arma_q"]), pega(C["pegaR"][:, 0]) if s is None else np.broadcast_to(pega(s)[0], (C.T, 3)))


def provada(c, tag, osso):
    """Mão esquerda de uma pose do Modelador, vista do `osso`: (osso, palma, dedos, para onde olha a palma)."""
    if osso is None:                                                             # mão direita da parada, no mundo
        H = c.base[f"P_{tag}|{P}RightHand"]
        return H[:3, :3] @ c.K.palma["Right"] + H[:3, 3], -H[:3, 0], -H[:3, 2]
    O, H = c.base[f"P_{tag}|{P}{osso}"], c.base[f"P_{tag}|{P}LeftHand"]
    R = O[:3, :3].T
    p = H[:3, :3] @ c.K.palma["Left"] + H[:3, 3]
    return osso, R @ (p - O[:3, 3]), R @ H[:3, 0], R @ -H[:3, 2]


def esquerda(c, C, *ks, livre=None, alisa=.8):
    """Mão esquerda fora da vara: (quadro, (osso, palma, dedos, normal), postura dos dedos); a palma vai com o osso (None = mundo). `livre`: chaves (quadro, 0 ou 1)."""
    M = c.corpo(C)[0]
    T, n = C.T, len(ks)
    w = np.stack([A.gauss(C.curva(*[(k[0], float(i == j)) for i, k in enumerate(ks)]), alisa) for j in range(n)], 1) if n > 1 else np.ones((T, 1))
    w /= w.sum(1, keepdims=True)
    som = [0., 0., 0.]
    for j, (_, (o, p, f, u), d) in enumerate(ks):
        O = np.broadcast_to(np.eye(4), (T, 4, 4)) if o is None else M[P + o]
        som[0] = som[0] + w[:, j, None] * (vez(O[:, :3, :3], np.asarray(p, float)) + O[:, :3, 3])
        som[1] = som[1] + w[:, j, None] * vez(O[:, :3, :3], np.asarray(f, float))
        som[2] = som[2] + w[:, j, None] * vez(O[:, :3, :3], np.asarray(u, float))
    C["maoL"], C["dedL"], C["palL"] = som[0], A.nrm(som[1]), A.nrm(som[2])
    C["mao_deL"] = np.stack([np.asarray(k[2], float) for k in ks], 0).T.dot(w.T).T
    C["livreL"] = np.ones((T, 1)) if livre is None else C.curva(*livre)[:, None]
    C["mao_pesoL"] = C["livreL"].copy()


def troca(C, *ks, k="R"):
    """A mão abre, dá meia-volta em volta da vara e fecha com o polegar para o outro lado: (abre, fora, volta, fecha, sentido novo). A outra segura a vara entretanto."""
    q = np.arange(1, C.T + 1)
    w, v = np.zeros(C.T), np.zeros(C.T)
    for a, b, d, e, s in ks:
        w = np.maximum(w, suave(a, b, q) * (1 - suave(d, e, q)))
        v = np.where(q >= math.ceil((b + d) / 2), s, v)
    C["livre" + k], C["vira" + k], C["mao_peso" + k] = w[:, None], v[:, None], .85 * w[:, None]
    C["mao_de" + k] = np.tile(np.array(ABERTA, float), (C.T, 1))


def solta(C, k, *ks):
    """Dedos que afrouxam para a vara correr: (quadro, graus)."""
    C["solta" + k] = C.curva(*ks)[:, None]


def chega(c, C, ate=.996):
    """O pé no chão manda: onde falta perna, a bacia desce."""
    for _ in range(5):
        r = c.corpo(C)[2]
        f = np.maximum(r["Left"]["perna"], r["Right"]["perna"]) - ate
        if f.max() < 1e-4:
            break
        C["quadril"][:, 2] -= A.envelope(np.maximum(f, 0) * 1.0, 1, 1.0, bool(C.ciclos))
    print("   perna: falta %.1f / %.1f; joelhos até %.0f / %.0f; bacia %.0f a %.0f" % (r["Left"]["falta_pe"].max(), r["Right"]["falta_pe"].max(), r["Left"]["joelho"].max(), r["Right"]["joelho"].max(), C["quadril"][:, 2].min() * 1000, C["quadril"][:, 2].max() * 1000))


def haste(c):
    """A vara, no descanso do osso, para a saia não a atravessar."""
    a, b = A.apl(c.m.rest["sec_arma"][None], pega((30, 1830)))[0]
    return ("sec_arma", a, b, .028)


# ==========================================================================
# A ponta de trás do lenço, depois da saia
# ==========================================================================
def ponta_do_lenco(c, M, ciclo=False, sai=0, entra=4, vento=None, folga=.006):
    """Pende a prumo, atrasa com o corpo e pousa na saia e nas costas: `sec_lenco_T`."""
    o = "sec_lenco_T"
    M[o] = M[P + "Spine2"].copy()
    if RASCUNHO:
        return
    T = len(M[o])
    p = A.Painel(o, (0, 1), 50, w=9.0, z=.36, lado=9)
    g = A.Grupo([p], ["lenco"], ["vestido_saia", "cinto"], folga, alav=.06, minimo_w=.35)
    bx = vez(tr(M[o][:, :3, :3]), np.broadcast_to([0, 0, -1.], (T, 3)))
    prumo = np.clip(np.degrees(np.arctan2(bx[:, 1], np.maximum(-bx[:, 2], .05))), -32, 45)
    z = np.zeros((T, 1))
    req = np.max([A.pisar(m, M, g, np.minimum(prumo, 0)[:, None], z, devolve=False)[0][:, 0] for m in (c.m, c.leve)], 0)
    piso = A.envelope(req, ciclo=ciclo)
    ini = None if ciclo else (c.lenco_idle[0][0], c.lenco_idle[1][0], 0., 0.)
    th, fi = A.pendulo(c.m, M, p, piso, ciclo, vento, ini=ini)
    th, fi = np.maximum(A.gauss(th, .6, ciclo), piso), A.gauss(fi, .6, ciclo)
    if not ciclo:
        q, n = np.arange(T), len(c.lenco_idle[0]) - 1
        w = suave(0, entra, q) * (1 - suave(T - 1 - sai, T - 1, q) if sai > 0 else 1)
        j = np.where(q < T / 2, q % n, (q - (T - 1)) % n)
        th, fi = th * w + c.lenco_idle[0][j] * (1 - w), fi * w + c.lenco_idle[1][j] * (1 - w)
    elif not hasattr(c, "lenco_idle"):
        c.lenco_idle = th, fi
    M[o] = M[P + "Spine2"] @ A.em_volta(p.giro(th, fi), c.m.cab[o])
    print(f"   ponta do lenço: {th.min():.0f} a {th.max():.0f} graus")


CADEIA = ("Shoulder", "Arm", "ForeArm", "Hand")


def por_juntas(c, M, C):
    """`C.juntas` = {lado: [(quadro, pose provada ou None)]}: entre poses o braço vai de junta em junta, não por um caminho da mão (que torceria o ombro). None = o que o cálculo da pega deu."""
    punho = M[P + "RightHand"].copy()
    for l, ks in getattr(C, "juntas", {}).items():
        q, T = np.arange(1, C.T + 1, dtype=float), C.T
        H0, pais = M[P + l + "Hand"].copy(), [P + "Spine2"] + [P + l + k for k in CADEIA[:-1]]
        antes = {n: M[n].copy() for n in pais}
        for j, (k, pai) in enumerate(zip(CADEIA, pais)):
            n = P + l + k
            da = lambda tag: tr(antes[pai][:, :3, :3]) @ M[n][:, :3, :3] if tag is None else np.broadcast_to(c.base[f"P_{tag}|{pai}"][:3, :3].T @ c.base[f"P_{tag}|{n}"][:3, :3], (T, 3, 3))  # noqa: E731, B023
            L = da(ks[0][1]).copy()
            for (a, _), (b, t2) in zip(ks, ks[1:]):
                w = suave(a + .35 * j * min(1, (b - a) / 6), b, q)               # o ombro sai primeiro, a mão por último
                L = np.where((q > a)[:, None, None], A.slerp(L, da(t2), w), L)
            R = M[pai][:, :3, :3] @ L
            o = A.apl(M[pai], c.m.cab[n])[:, 0]
            M[n] = A.afim(R, o - vez(R, c.m.cab[n]))
        G = M[P + l + "Hand"] @ np.linalg.inv(H0)
        for n in c.m.ossos:
            if n.startswith(P + l + "Hand") and n != P + l + "Hand":
                M[n] = G @ M[n]
    if hasattr(C, "gira"):
        gira_na_palma(c, M, C, punho)


def gira_na_palma(c, M, C, H0):
    """A mão direita troca a pega sem largar a vara: `C.gira` = (pose provada, mm da pega nela, (começa, acaba) da ida, idem da volta, sentido). Entre a pega de baixo, que o cálculo deu, e a da pose, a vara roda em cima da
    palma aberta, em volta da normal dela, e vai sempre com a mão."""
    tag, sB, ida, volta, sentido = C.gira
    q, arma, hd = np.arange(1, C.T + 1), "sec_arma", P + "RightHand"
    r0 = c.m.rest[arma]
    k = lambda x: A.apl(r0[None], pega(x))[0, 0]  # noqa: E731
    B = np.linalg.inv(c.base[f"P_{tag}|{hd}"]) @ c.base[f"P_{tag}|{arma}"]
    baixo = [np.linalg.inv(H0[t - 1]) @ M[arma][t - 1] for t in (ida[0], volta[1])]
    sA = [float(C["pegaR"][t - 1, 0]) for t in (ida[0], volta[1])]
    rumo = lambda X: math.atan2(*(X[:3, :3] @ r0[:3, 2])[[1, 0]])  # noqa: E731                               da vara, no plano da palma
    for t in range(ida[0], volta[1] + 1):
        n = 0 if t <= (ida[1] + volta[0]) / 2 else 1
        w = float(suave(ida[0], ida[1], t) if n == 0 else 1 - suave(volta[0], volta[1], t))
        g = (rumo(B) - rumo(baixo[n])) % (2 * math.pi) - (2 * math.pi if sentido < 0 else 0)
        z = lambda a: A.eixo_ang((0, 0, 1), np.array([math.degrees(a)]))[0]  # noqa: E731
        R = z(g * w) @ A.slerp(baixo[n][None, :3, :3], (z(-g) @ B[:3, :3])[None], np.array([w]))[0]
        pt = (baixo[n][:3, :3] @ k(sA[n]) + baixo[n][:3, 3]) * (1 - w) + (B[:3, :3] @ k(sB) + B[:3, 3]) * w
        X_ = np.eye(4)
        X_[:3, :3], X_[:3, 3] = R, pt - R @ k(sA[n] * (1 - w) + sB * w)
        Y, o = M[hd][t - 1] @ X_, A.apl(M[hd][t - 1:t], pt)[0, 0]
        V = np.eye(4)                                                            # no meio da volta o pé da vara abre para fora, para passar ao lado do ombro
        V[:3, :3] = A.eixo_ang((0, 0, 1), np.array([GIRO_FORA * math.sin(math.pi * w)]))[0]
        V[:3, 3] = o - V[:3, :3] @ o
        M[arma][t - 1] = V @ Y


def montado(c, M, C):
    por_juntas(c, M, C)
    if hasattr(C, "solto"):                                                      # no fim da queda os braços vão pelas juntas
        AR.aplicar(c, M, C)


def fim(c, C, nome, saia=None, sai_lenco=6, pernas=True, **kw):
    """Resolve uma ação que não é ciclo: corpo, braços, saia e ponta do lenço."""
    LIVRE[nome] = {l: (C["livre" + l[0]][:, 0] > 0) * 1.0 for l in ("Left", "Right")}
    if pernas:
        chega(c, C)
    k = dict(entra=3, sai=4, sai_panos=6, entra_panos=2, humano=4, liso=10, solto=np.array([110., 12, 70])) | kw
    M, rel = c.acao(C, saia=dict(ANDA, bastao=haste(c)) | (saia or {}), **k)
    ponta_do_lenco(c, M, sai=sai_lenco, entra=k["entra"])
    return M, rel


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """O esteio: só o peito enche, e as mãos sobem com ele na vara. Do 40 ao 88 a cabeça vai da esquerda para a direita e para três vezes: conta as portas."""
    T = 110
    C = Canais(T, c.f.parado)
    z, ar = np.zeros(T), onda(T, (2, 1, -.22))
    C.soma("quadril", np.c_[onda(T, (1, .004, .05)), onda(T, (1, .0025, .2)), -.0012 + .0012 * ar])
    C.soma("quadril_r", np.c_[-.2 * ar, onda(T, (1, -.4, .05)), onda(T, (1, .3, .1))])
    C.soma("sp0", np.c_[-.4 * ar, onda(T, (1, .3, .02)), z])
    C.soma("sp1", np.c_[-1.0 * onda(T, (2, 1, -.25)), z, z])
    C.soma("sp2", np.c_[-.9 * onda(T, (2, 1, -.28)), z, z])
    C.soma("ombL", np.c_[z, -1.0 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, 1.0 * onda(T, (2, 1, -.30)), z])
    g = C.curva((1, 0), (38, 0), (45, 16), (54, 16), (60, -14), (68, -14), (74, -42), (83, -42), (96, 0), (T, 0))        # três portas: esquerda, meio, direita
    x = C.curva((1, 0), (45, 0), (48, 3), (51, 0), (61, 0), (64, 3), (67, 0), (75, 0), (78, 3.4), (81, 0), (T, 0))            # o queixo marca cada uma
    C.soma("pesc", np.c_[.7 * onda(T, (2, 1, -.32)) + .4 * x, z, .36 * g])
    C.soma("cabeca", np.c_[.5 * onda(T, (2, 1, -.36)) + .8 * x, z, .64 * g])
    C["pegaR"], C["pegaL"] = C["pegaR"] + 3 * onda(T, (2, 1, -.28))[:, None], C["pegaL"] + 3 * onda(T, (2, 1, -.28))[:, None]
    LIVRE["idle-loop"] = {l: z for l in ("Left", "Right")}
    return C


def _bacia_do_ciclo(c, C, faixa=(-.040, .012), boa=4., media=-.012, rigor=1.5):
    """Num ciclo, a altura da bacia de cada quadro: a perna de apoio quase direita, sem nunca esticar de todo, e o sobe e desce liso."""
    from scipy.optimize import minimize
    T, z0 = C.T, C["quadril"].copy()
    g, J = np.arange(faixa[0], faixa[1] + 1e-6, .003), []
    for h in g:
        C["quadril"] = z0 + [0, 0, h]
        r = c.corpo(C)[2]
        j = 0.
        for l in ("Left", "Right"):
            j = j + (np.maximum(boa - r[l]["joelho"], 0) / 1.5) ** 2 + (r[l]["falta_pe"] / 1.0) ** 2 + (np.maximum(r[l]["perna"] - .996, 0) * 900) ** 2
        J.append(j + ((h - media) / .012) ** 2)
    J, t = np.array(J)[:, :-1], np.arange(T - 1)

    def f(x):
        x = np.clip(x, g[0], g[-1])
        i = np.clip(np.searchsorted(g, x) - 1, 0, len(g) - 2)
        u = (x - g[i]) / (g[i + 1] - g[i])
        y = np.roll(x, -1) - 2 * x + np.roll(x, 1)
        return (J[i, t] * (1 - u) + J[i + 1, t] * u).sum() + rigor * ((y / .0012) ** 2).sum()
    x = minimize(f, A.gauss(np.r_[g[J.argmin(0)], g[J.argmin(0)][:1]], 2., True)[:-1], method="L-BFGS-B", options=dict(maxiter=300, maxfun=60000)).x
    x = np.clip(x, g[0], g[-1])
    C["quadril"] = z0 + np.c_[np.zeros((T, 2)), np.r_[x, x[:1]]]
    r = c.corpo(C)[2]
    print("   bacia (mm):", np.round(C["quadril"][:, 2] * 1000).astype(int).tolist(), "falta pé %.1f %.1f" % (r["Left"]["falta_pe"].max(), r["Right"]["falta_pe"].max()), "joelho até %.0f" % r["Left"]["joelho"].max())


def _caido(c, C, frente, lado=0.):
    """Braço esquerdo caído, preso ao peito: a mão da pose `passo`, girada em volta do ombro `frente` graus (T,)."""
    _, p, f, u = provada(c, "passo", "Spine2")
    M = c.corpo(C)[0]
    S = c.m.cab[P + "LeftArm"]
    G = A.eixo_ang((-1, 0, 0), np.broadcast_to(np.asarray(frente, float) + 18, (C.T,))) @ A.eixo_ang((0, -1, 0), np.full(C.T, float(lado)))
    O = M[P + "Spine2"]
    C["maoL"] = vez(O[:, :3, :3], S + vez(G, p - S)) + O[:, :3, 3]
    C["dedL"], C["palL"] = vez(O[:, :3, :3], vez(G, f)), vez(O[:, :3, :3], vez(G, u))
    C["livreL"], C["mao_pesoL"] = np.ones((C.T, 1)), np.ones((C.T, 1))
    C["mao_deL"] = np.tile(np.array(SOLTA, float), (C.T, 1))


def andar(c):
    """Anda como quem mede a terra: passo inteiro, ombros nivelados, o peso a passar todo de um pé para o outro. A vara pousa com o pé esquerdo, fica no chão enquanto ela passa e só então se ergue."""
    T = 34
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    passada(C, "R", 0, v, .63, -.004, -.115, .046, 11, -22, -28, fora=10, abre=.010)
    passada(C, "L", .5, v, .63, -.004, .115, .046, 11, -22, -28, fora=10, abre=.010)
    f = np.arange(T) / (T - 1)
    z = 0 * f
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               1 = um lado (direita no chão em .0-.6), 2 = cada passo
    C["quadril"] = np.c_[-.026 * k(1, .30), .002 * k(2, .1), z]
    C["quadril_r"] = np.c_[1.5 + .6 * k(2, .16), 3.0 * k(1, .27), 4.6 * k(1, .02)]
    C["sp0"] = np.c_[.8 + .6 * k(2, .20), -1.6 * k(1, .28), -2.6 * k(1, .05)]
    C["sp1"] = np.c_[.4 + .8 * k(2, .24), -1.3 * k(1, .30), -3.2 * k(1, .08)]
    C["sp2"] = np.c_[.2 + .8 * k(2, .28), -.4 * k(1, .32), -2.8 * k(1, .11)]
    C["pesc"] = np.c_[.4 - .8 * k(2, .30), .4 * k(1, .34), 2.2 * k(1, .13)]
    C["cabeca"] = np.c_[-1.6 - .9 * k(2, .36), .4 * k(1, .38), 1.8 * k(1, .16)]
    C["ombL"], C["ombR"] = np.c_[z, 1 + 1.0 * k(2, .30), 1.6 * k(1, .13)], np.c_[z, -1 - 1.0 * k(2, .30), 1.6 * k(1, .13)]
    # a vara: apoio .44 do ciclo a partir do contacto do pé esquerdo; no ar o pé dela volta à frente e sobe 70
    ap, y0, L, fase = .44, -.330, S_D / 1000, (f - .5) % 1.0
    n = (T - 1) / A.FPS
    Dn, va, u = v * ap * n, v * (1 - ap) * n, np.clip((fase - ap) / (1 - ap), 0, 1)
    h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    y = y0 + np.where(fase < ap, -Dn / 2 + v * fase * n, h00 * Dn / 2 + h10 * va - h01 * Dn / 2 + h11 * va)
    alto = .070 * np.sin(np.pi * u) ** 1.5 * (fase >= ap)
    pe = np.c_[z - .455, y, alto]
    hy = -.315 - .058 * k(1, .58)
    hx = z - .372 + .006 * k(1, .3)
    mao = np.c_[hx, hy, alto + np.sqrt(L ** 2 - (hx - pe[:, 0]) ** 2 - (hy - y) ** 2)]
    R0 = A.de_quat(C.padrao["arma_q"])
    R = np.stack([curto(D0, d) @ R0 for d in mao - pe])
    C["arma_q"], C["arma_p"] = quat(R), pe - vez(R, np.broadcast_to(pega(0)[0], (T, 3)))
    _caido(c, C, 4 + 13 * k(1, .06), 2)
    _bacia_do_ciclo(c, C)
    _caido(c, C, 4 + 13 * k(1, .06), 2)
    LIVRE["walk-loop"] = {"Left": np.ones(T), "Right": z}
    vento = np.tile([0, .6, 0.], (T, 1))
    M, rel = c.ciclo(C, vento=vento, saia=dict(ANDA, bastao=haste(c)), humano=4)
    ponta_do_lenco(c, M, ciclo=True, vento=vento)
    return M, rel


# run-loop, 14 a 18: a barra de trás abria e mostrava o avesso. Giro (graus, na bacia) e log da escala que se somam aos da simulação, no 14 a 16 por inteiro
ABA_DA_CORRIDA = {"sec_saia_FE": ((-.2, -.5, -2.1), (-.01, 0, -.01)), "sec_saia_FD": ((-1.1, -.5, -1.6), (0, .02, 0)), "sec_saia_T": ((-1.7, 1, -1.5), (0, 0, 0)), "sec_saia_TT": ((-4.9, -2, 5.5), (.01, -.02, 0))}


def _fecha_a_barra(c, M):
    from mathutils import Euler
    H = P + "Hips"
    for t in range(13, 18):                                                      # quadros 14 a 18; os outros ficam como estão
        w = float(suave(13, 14.5, t + 1) * (1 - suave(16, 19, t + 1)))
        Rh, novo = M[H][t][:3, :3], {}
        for o, (g, e) in ABA_DA_CORRIDA.items():
            Q = c.m.rest[o][:3, :3]
            R = Rh @ np.array(Euler(np.radians(np.array(g) * w)).to_matrix()) @ Rh.T @ M[o][t][:3, :3] @ Q @ np.diag(np.exp(np.array(e) * w)) @ Q.T
            novo[o] = R, A.apl(M[o][t:t + 1], c.m.cab[o])[0, 0] - A.apl(M[c.m.pai[o]][t:t + 1], c.m.cab[o])[0, 0]
        for o, (R, d) in novo.items():                                           # pai antes do filho
            M[o][t][:3, :3] = R
            M[o][t][:3, 3] = A.apl(M[c.m.pai[o]][t:t + 1], c.m.cab[o])[0, 0] + d - R @ c.m.cab[o]


def correr(c):
    """Marcha pesada: passo curto e batido, o tronco vai à frente; a esquerda segura a ponta do lenço no cinto e a vara vai inclinada, sem tocar no chão."""
    T = 22
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    passada(C, "R", 0, v, .46, -.004, -.110, .085, 8, -28, -42, fora=8, abre=.012)
    passada(C, "L", .5, v, .46, -.004, .110, .085, 8, -28, -42, fora=8, abre=.012)
    f = np.arange(T) / (T - 1)
    z = 0 * f
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.022 * k(1, .22), -.014 + .008 * k(2, .1), z]
    C["quadril_r"] = np.c_[5 + 1.4 * k(2, .18), 3.0 * k(1, .20), 6 * k(1, .02)]
    C["sp0"] = np.c_[2.6 + 1.4 * k(2, .24), -1.6 * k(1, .20), -3.4 * k(1, .05)]
    C["sp1"] = np.c_[2.4 + 1.6 * k(2, .30), -1.4 * k(1, .23), -4.0 * k(1, .09)]
    C["sp2"] = np.c_[1.6 + 1.2 * k(2, .36), -.5 * k(1, .26), -3.0 * k(1, .13)]
    C["pesc"] = np.c_[-3 - 1.4 * k(2, .36), .5 * k(1, .3), 2.4 * k(1, .14)]
    C["cabeca"] = np.c_[-6 - 1.4 * k(2, .42), .5 * k(1, .34), 2.2 * k(1, .18)]
    C["ombL"], C["ombR"] = np.c_[z, 1 + 1.8 * k(2, .36), 1.5 * k(1, .13)], np.c_[z, -1 - 1.8 * k(2, .36), 2.0 * k(1, .13)]
    d = A.nrm(np.c_[z + .13, -.35 - .05 * k(1, .12) + .03 * k(2, .34), z + .93])
    p = np.array([-.385, -.240, 1.105]) + np.c_[z, -.035 * k(1, .58), -.016 * k(2, .30)]
    R0 = A.de_quat(C.padrao["arma_q"])
    C["arma_q"], C["arma_p"] = quat(np.stack([curto(D0, x) @ R0 for x in d])), p
    C["arma_p"] = p - vez(A.de_quat(C["arma_q"]), pega(C["pegaR"][:, 0]))
    _bacia_do_ciclo(c, C, faixa=(-.050, .016), boa=8, media=-.014, rigor=.6)
    esquerda(c, C, (1, provada(c, "corrida", "Spine"), PUNHO))
    C.juntas = {"Left": [(1, "corrida"), (T, "corrida")]}
    LIVRE["run-loop"] = {"Left": np.ones(T), "Right": z}
    vento = np.tile([0, 2.6, 0.], (T, 1))
    M, rel = c.ciclo(C, vento=vento, saia=dict(ANDA, bastao=haste(c)), humano=9)
    ponta_do_lenco(c, M, ciclo=True, vento=vento)
    _fecha_a_barra(c, M)
    return M, rel


def estocar(c):
    """attack: estocada de lança. Ela puxa a vara toda para trás da anca, com a ponteira quase na mão da frente, senta-se no pé de trás e torce o peito para a direita: é o aviso. A bacia arranca primeiro,
    o tamanco esquerdo bate no chão quase meio metro à frente, a mão de trás atira a vara e ela corre pela mão da frente até ao peito do outro. O pé direito não sai do lugar."""
    T = 46
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (-.022, .044, -.036)), (7.6, (-.056, .112, -.082)), (12, (-.062, .124, -.092)), (16.4, (-.063, .127, -.095)), (18.2, (-.044, .010, -.090)), (19.8, (-.014, -.205, -.108)), (21, (.004, -.328, -.134)), (22.4, (.006, -.350, -.144)), (25, (.005, -.346, -.142)), (31, (.0, -.220, -.094)), (37.5, (.0, -.045, -.026)), (43, None), (T, None))
    C.chaves("quadril_r", (1, None), (4, (-1, 0, -7)), (7.6, (-5, 1, -21)), (16.4, (-6, 1, -24)), (18.2, (-1, 0, -19)), (19.8, (5, 0, -11)), (21, (8, 0, -6)), (25, (8, 0, -5)), (32, (5, 0, -3)), (42, None), (T, None))
    for n, g, w in (("sp0", 1.0, .9), ("sp1", 1.0, 1.0), ("sp2", .9, 1.1)):
        C.chaves(n, (1, None), (4, (-1 * g, 0, -4 * w)), (7.6, (-3.6 * g, 0, -10.5 * w)), (16.6, (-4.2 * g, 0, -11.6 * w)), (18.6, (-1.5 * g, 0, -10 * w)), (20, (3 * g, 0, -6 * w)), (21.2, (4.8 * g, 0, -3.4 * w)), (22.4, (5.3 * g, 0, -3.0 * w)), (25, (5.2 * g, 0, -3.2 * w)), (32, (3 * g, 0, -3 * w)), (42, None), (T, None))
    # os olhos não largam o alvo
    C.chaves("pesc", (1, None), (3.4, (2, 0, 4)), (7.6, (5, 0, 19)), (16.6, (6, 0, 21)), (18.6, (2, 0, 17)), (20, (-4, 0, 10)), (21.2, (-8, 0, 6)), (25, (-8, 0, 6)), (32, (-3, 0, 5)), (42, None), (T, None))
    C.chaves("cabeca", (1, None), (3.4, (3, 0, 6)), (7.6, (7, 0, 27)), (16.6, (8, 0, 30)), (18.6, (2, 0, 24)), (20, (-7, 0, 13)), (21.2, (-14, 0, 8)), (25, (-14, 0, 7)), (32, (-4, 0, 7)), (42, None), (T, None))
    C.chaves("ombR", (1, None), (7.6, (0, 4, -14)), (16.6, (0, 4, -16)), (19, (0, 2, -6)), (21, (0, -2, 12)), (25, (0, -2, 12)), (34, (0, 0, 2)), (42, None), (T, None))
    C.chaves("ombL", (1, None), (7.6, (0, 3, -14)), (16.6, (0, 3, -15)), (21, (0, 2, -12)), (25, (0, 2, -12)), (35, None), (T, None))
    x, y = PARADO["peL"]
    C.chaves("peL", (1, None), (16.6, None), (20.4, (x - .020, y - INVESTE)), (30, (x - .020, y - INVESTE)), (38, None), (T, None))
    C.chaves("girL", (1, None), (16.6, None), (20.4, 4), (30, 4), (38, None), (T, None))
    C.chaves("altL", (1, 0), (16.6, 0), (18.4, .070), (20.4, 0), (30, 0), (33.8, .050), (38, 0), (T, 0))
    C.chaves("incL", (1, 0), (3.4, 0), (7.6, -13), (16.4, -15), (17.6, -13), (19.6, 14), (20.9, 0), (29.4, 0), (32.2, -14), (37, 6), (38.6, 0), (T, 0))
    C.chaves("incR", (1, 0), (17.6, 0), (21, -30), (25, -33), (30, -20), (35, 0), (T, 0))
    r = S_TRAS
    C.chaves("pegaR", (1, None), (2.2, None), (7, r + 14), (8.4, r), (27, r), (36.5, S_D), (T, None))
    C.chaves("pegaL", (1, None), (2.0, None), (7.6, 1410), (9, 1420), (17, 1420), (18.6, 1340), (21, 1005), (22, 995), (26, 995), (29, 1030), (36.5, S_E), (T, None))
    a, g, h = (-.445, .47, 1.02), (-.305, -.475, .915), (.225, -.922, .315)
    vara(C, (1, None), (2.6, *entre((-.115, -.325, 1.095), (-.110, -.440, .040))), (4, *entre((-.240, -.290, 1.060), (-.400, -.330, .190))), (5.6, *entre((-.385, -.020, 1.040), (-.600, .220, .420))), (7.6, (-.436, .425, 1.020), (.275, -.935, .220)), (9, (a[0], .455, 1.02), (.282, -.935, .205)), (16.6, a, (.283, -.935, .203)),
         (18.2, (-.450, .325, 1.015), (.280, -.935, .210)), (19.6, (-.415, -.055, .965), (.262, -.930, .255)), (21, g, h), (22.2, (g[0], g[1] - .024, g[2] - .004), (.223, -.924, .309)), (23.2, (g[0], g[1] - .014, g[2]), h), (25, (g[0], g[1] - .014, g[2]), h),
         (29, (-.350, -.330, 1.050), (.215, -.86, .46)), (32.4, *entre((-.325, -.270, 1.060), (-.560, .080, .340))), (34.6, *entre((-.230, -.300, 1.080), (-.410, -.330, .140))), (36.4, *entre((-.110, -.330, 1.105), (-.080, -.440, .030))), (38.4, *no_pe(PE_VARA, D0)), (39.4, None), (T, None))
    solta(C, "R", (1, 0), (2, 0), (3.4, 9), (6.4, 9), (8, 0), (26.6, 0), (28.5, 9), (35.4, 9), (37.4, 0), (T, 0))
    solta(C, "L", (1, 0), (2, 0), (3.4, 9), (6.4, 9), (8, 0), (16.8, 0), (18.4, 7), (20.4, 7), (21.6, 0), (26.6, 0), (28.5, 9), (35.4, 9), (37.4, 0), (T, 0))
    return fim(c, C, "attack", lat={"Left": (-60, 80), "Right": (-20, 58)}, humano={"Left": 24, "Right": 8}, dobra=48)


def apanhar(c):
    """hit: o golpe atira-lhe o peito para trás e para a direita; o pé direito recua um palmo para a aguentar, a vara abre para o lado, presa pelo pé no chão, a esquerda vai à bolsa e ela já está a olhar para quem bateu."""
    T = 18
    C = Canais(T, c.f.parado)
    x, y = PARADO["peR"]
    C.chaves("quadril", (1, None), (3.6, (-.040, .084, -.050)), (5.2, (-.054, .112, -.070)), (8, (-.038, .086, -.056)), (12, (-.004, .026, -.022)), (16.4, None), (T, None))
    C.chaves("quadril_r", (1, None), (3.6, (-6, -4, -8)), (5.4, (-5, -5, -9)), (8.4, (-1, -1, -6)), (12, (1, 0, -2)), (17, None), (T, None))
    for n, w in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (3.6, (-5.5 * w, -3.5 * w, -5 * w)), (5.2, (-5 * w, -4.5 * w, -6 * w)), (8.4, (2 * w, -2 * w, -4 * w)), (12, (2 * w, 0, -1 * w)), (17, None), (T, None))
    C.chaves("pesc", (1, None), (3.2, (8, 0, 3)), (5.4, (5, 0, 8)), (8.4, (2, 0, 7)), (12, (0, 0, 4)), (17, None), (T, None))
    C.chaves("cabeca", (1, None), (3.2, (11, 0, 4)), (5.4, (6, -2, 12)), (8.4, (-3, 0, 11)), (12, (-3, 0, 5)), (17, None), (T, None))
    C.chaves("ombL", (1, None), (3.6, (0, -8, -10)), (8.4, (0, -3, -5)), (15, None), (T, None))
    C.chaves("ombR", (1, None), (3.6, (0, 12, -8)), (8.4, (0, 5, -4)), (15, None), (T, None))
    C.chaves("peR", (1, None), (1.8, None), (4.8, (x - .015, y + .150)), (9.6, (x - .015, y + .150)), (14.4, None), (T, None))
    C.chaves("altR", (1, 0), (1.8, 0), (3.2, .035), (4.8, 0), (9.6, 0), (12, .032), (14.4, 0), (T, 0))
    C.chaves("incR", (1, 0), (1.8, 0), (3.4, -12), (5.2, 0), (9.2, 0), (11, -9), (13.6, 5), (15, 0), (T, 0))
    vara(C, (1, None), (3.9, *no_pe(PE_VARA, (-.300, .160, .940))), (5.4, *no_pe(PE_VARA, (-.350, .180, .920))), (8.4, *no_pe(PE_VARA, (-.265, .140, .954))), (12, *no_pe(PE_VARA, (-.120, .080, .990))), (16, None), (T, None))
    esquerda(c, C, (1, provada(c, "encolhe", "Spine2"), CHAPA), livre=[(1, 0), (1.4, 0), (3.8, 1), (11, 1), (15.6, 0), (T, 0)])
    C.juntas = {"Left": [(1.4, None), (4.6, "encolhe"), (10.4, "encolhe"), (16, None)]}
    solta(C, "L", (1, 0), (2.4, 24), (14, 24), (16.6, 0), (T, 0))
    return fim(c, C, "hit", entra=2, sai=3, sai_panos=4, entra_panos=1, sai_lenco=4)


def avistar(c):
    """alert: vi-te. A cabeça vira de uma vez, com o corpo a recuar; a direita ergue a vara por cima do ombro sem a largar, ela roda-lhe na palma e a ponteira desce para a cara do inimigo, e a esquerda bate de chapa na bolsa."""
    T = 38
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (.004, .046, -.014)), (6, (.004, .044, -.020)), (13, (-.014, -.050, -.040)), (15, (-.014, -.042, -.036)), (24, (-.018, -.052, -.043)), (32, (-.004, -.004, -.014)), (35.5, None), (T, None))
    C.chaves("quadril_r", (1, None), (4, (-4, 0, 0)), (6, (-3, 0, -3)), (13, (4, 0, -8)), (24, (4, 0, -8)), (33, None), (T, None))
    for n, w in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (4, (-4.5 * w, 0, 0)), (6.5, (-3.5 * w, 0, -2 * w)), (13, (2.6 * w, 0, -4 * w)), (15, (2.0 * w, 0, -4 * w)), (24, (2.9 * w, 0, -4.4 * w)), (33, None), (T, None))
    C.chaves("pesc", (1, None), (4, (3, 0, -2)), (6.5, (3, 0, 1)), (13, (-1, 0, 8)), (24, (-1, 0, 8)), (33, None), (T, None))
    C.chaves("cabeca", (1, None), (4, (7, 0, -4)), (6.5, (6, 0, 2)), (13, (-6, 0, 11)), (24, (-6, 0, 11)), (33, None), (T, None))
    C.chaves("ombL", (1, None), (4, (0, -10, 0)), (7, (0, -7, -3)), (13, (0, 0, -3)), (24, (0, 0, -3)), (32, None), (T, None))
    C.chaves("ombR", (1, None), (4, (0, 10, 0)), (7, (0, 10, 0)), (13, (0, 18, 0)), (24, (0, 18, 0)), (32, None), (T, None))
    C.chaves("incL", (1, 0), (5, 0), (12, 0), (T, 0))
    # a vara sai para o lado de fora dela, na mão direita, que nunca a larga: do 4 ao 12 a mão sobe com ela por cima do ombro, abre os dedos e a vara roda na palma, até a ponteira descer para o inimigo. Na volta, o mesmo ao contrário
    k9, fora = 900., ((-.240, -.310, 1.010), (.22, -.14, .965))
    C.chaves("pegaR", (1, None), (2.6, None), (4, 1010), (5, 1000), (33, 1000), (35, S_D), (T, None))
    vara(C, (1, None), (3.4, *no_pe(PE_VARA, (-.072, .080, .994), k9)), (5, *fora), (33, *fora), (35, *no_pe(PE_VARA, D0, k9)), (35.8, None), (T, None), s=k9)
    esquerda(c, C, (1, provada(c, "alerta", "Spine2"), CHAPA), livre=[(1, 0), (2.8, 0), (6, 1), (28, 1), (33.4, 0), (T, 0)])
    solta(C, "L", (1, 0), (3, 24), (32, 24), (34.4, 0), (T, 0))
    solta(C, "R", (1, 0), (5, 0), (6.6, GIRO_ABRE), (9.4, GIRO_ABRE), (11.4, 0), (26, 0), (27.6, GIRO_ABRE), (30.4, GIRO_ABRE), (32, 0), (T, 0))
    C.juntas = {"Right": [(4.4, None), (11.4, "alerta"), (26, "alerta"), (32.6, None)], "Left": [(3, None), (11, "alerta"), (25.6, "alerta"), (34.4, None)]}
    C.gira = ("alerta", k9, (4, 12), (25, 32), GIRO)
    return fim(c, C, "alert", entra=2, sai=3, lat={"Left": (-20, 62), "Right": (-60, 180)}, solto=np.array([160., 14, 90]), dobra=48, largo="R")


def chamar(c):
    """call_group: a esquerda larga a vara e vai à boca, dois dedos estendidos; assobia de peito cheio, a cabeça atrás; e a direita levanta o pé da vara e aponta com ele, uma vez só."""
    T = 46
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (5, (-.004, .004, -.010)), (8.5, (-.004, .016, -.004)), (16, (-.004, .018, -.004)), (19, (-.008, .016, -.024)), (24, (-.014, -.070, -.034)), (26, (-.014, -.062, -.031)), (34, (-.017, -.070, -.037)), (41, (-.004, -.004, -.014)), (44, None), (T, None))
    C.chaves("quadril_r", (1, None), (5, (1, 0, 1)), (8.5, (-3, 0, 2)), (16, (-3, 0, 2)), (19, (-1, 0, -4)), (24, (4, 0, -2)), (34, (4, 0, -2)), (42, None), (T, None))
    for n, w in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (5, (2 * w, 0, 0)), (8.8, (-3.4 * w, 0, 1 * w)), (12.5, (-4.0 * w, 0, 1 * w)), (16, (-3 * w, 0, 1 * w)), (19, (0, 0, -3 * w)), (24, (2.4 * w, 0, -1 * w)), (34, (2 * w, 0, -1 * w)), (42, None), (T, None))
    pp, pc = cara(c, "assobio")
    C.chaves("pesc", (1, None), (5, (2, 0, 1)), (8.6, pp), (16, pp), (19.5, (0, 0, 0)), (24, (-2, 0, 2)), (34, (-2, 0, 2)), (42, None), (T, None))
    C.chaves("cabeca", (1, None), (5, (3, 0, 2)), (8.6, pc), (16, pc), (19.5, (0, 0, 0)), (24, (-5, 0, 4)), (34, (-4, 0, 6)), (42, None), (T, None))
    C.chaves("ombL", (1, None), (8.6, (0, -6, -4)), (16, (0, -6, -4)), (24, (0, 2, 0)), (34, (0, 2, 0)), (42, None), (T, None))
    C.chaves("ombR", (1, None), (8.6, (0, 3, 0)), (16, (0, 3, 0)), (24, (0, 4, 0)), (34, (0, 4, 0)), (42, None), (T, None))
    d = (-.120, .993, .015)
    vara(C, (1, None), (16.4, None), (18, (-.110, -.330, 1.140), (-.12, .20, .972)), (20.4, (-.235, -.400, 1.270), (-.20, .62, .76)), (22.6, (-.275, -.380, 1.400), (-.13, .955, .27)), (24, (-.262, -.345, 1.425), (-.120, .991, -.050)), (25.4, (-.262, -.330, 1.420), (-.120, .993, .022)), (27, (-.262, -.332, 1.420), d), (33.4, (-.262, -.330, 1.420), d),
         (36.6, (-.300, -.390, 1.360), (-.17, .80, .57)), (39, (-.170, -.350, 1.170), (-.13, .25, .96)), (41, *no_pe(PE_VARA, D0)), (42, None), (T, None))
    boca, caida = provada(c, "assobio", "Head"), provada(c, "chama", "Spine2")
    esquerda(c, C, (1, boca, ABERTA), (8.6, boca, ASSOBIO), (16.4, boca, ASSOBIO), (20.8, ("Spine2", (.235, -.290, 1.160), (-.20, -.80, -.56), (-.95, .10, .25)), SOLTA), (26, caida, SOLTA), (35, caida, SOLTA), (41, ("Spine2", (-.02, -.36, 1.12), (-.7, -.68, .24), (-.71, .68, -.15)), ABERTA), (T, ("Spine2", (-.02, -.36, 1.12), (-.7, -.68, .24), (-.71, .68, -.15)), ABERTA),
             livre=[(1, 0), (1.8, 0), (7.4, 1), (38, 1), (43, 0), (T, 0)])
    C.juntas = {"Left": [(1.8, None), (8.4, "assobio"), (15.6, "assobio"), (24.5, "chama"), (33.5, "chama"), (42.5, None)]}
    solta(C, "L", (1, 0), (2.6, 24), (41, 24), (44, 0), (T, 0))
    return fim(c, C, "call_group", sai=3, lat={"Left": (-20, 90), "Right": (-60, 120)}, solto=np.array([160., 14, 90]), dobra=52, largo="R")


# de bruços, achada com a malha: bacia, peito por cima da mão e cara no mesmo chão
FIM = dict(quadril=(0, -.62, -.752), quadril_r=(90.2, 2.1, 0), sp0=(-.3, 0, 0), sp1=(6.2, 0, 0), sp2=(7, 0, -2), pesc=(-2.7, 0, -26), cabeca=(.9, -1.3, -36), ombR=(0, 12, 0), ombL=(0, 0, 0),
           torL=(.205, .215, .070), torR=(-.210, .210, .060), rpeL=(150, -14, 0), rpeR=(149, 14, 0), jdL=(.10, -.2, -1), jdR=(-.10, -.2, -1))
CORPO_CHAO = ["cabeca", "touca", "vestido_corpo", "vestido_cintura", "bolsa", "cinto"]


def _pano_da_queda(n):
    return dict(mole=suave(40, 54, n), lado=36, freia=60, veste=14 * suave(13, 21, n) * (1 - .93 * suave(41, 48, n)),
                k=dict(ANDA["k"], toca=100000., chao=200000., lim_d=.10, lim_e=(-1.2, .25), desl=150., escala_armado=.5, estica=7000., prega=600.),            # de joelhos os panos não se separam
                depois=(suave(41, 50, n), dict(lim_d=.20, lim_e=(-1., .6), desl=40., estica=2500., prega=120.)))


# De joelhos, quatro ossos bastam para a saia cair por cima das barrigas das pernas com os tamancos por fora, mas a simulação não chega lá sozinha: estas poses foram procuradas com a malha das duas versões (nenhuma sola a
# furar o pano, nenhum avesso à vista a 42 graus, pano sem esticar). Quadro: giro (graus, na bacia) e log da escala de FE, FD, T e TT
SAIA_DE_JOELHOS = {
    13: ((-16.3, -9.2, -6.9), (-0.15, -0.25, -0.04), (-22.2, -5.1, -2.6), (-0.03, -0.23, -0.03), (13.8, 1.9, -4.3), (0, 0, 0), (-49.4, -1.4, 4.6), (0.06, -0.11, -0.11)),
    15: ((-21.6, -11.4, -4.9), (-0.18, -0.34, -0.05), (-21.4, -0.8, -2.2), (-0.05, -0.41, -0.05), (30.9, 3, -3.2), (0, 0, 0), (-57.6, -0.3, 10.8), (0.03, -0.12, -0.19)),
    16: ((-21.6, -13.7, -1.4), (-0.18, -0.41, -0.03), (-10.9, 5.8, 6.2), (-0.02, -0.52, -0.01), (35.1, 7.8, 7.7), (0, 0, 0), (-70.1, 0.8, 5.9), (0.05, -0.23, -0.11)),
    17: ((-13.9, -22.4, -3.4), (-0.18, -0.4, -0.05), (-3.5, -9.5, -4.9), (-0.05, -0.6, -0.05), (42.7, 0.7, -3.3), (0, 0, 0), (-63.7, -1.2, 19.9), (0.01, -0.26, -0.14)),
    19: ((-12.2, -25.5, -6.6), (-0.24, -0.44, -0.02), (-0.4, -2.8, -3), (-0.16, -0.57, -0.07), (49.1, 7.2, 1.7), (0, 0, 0), (-52.2, -2, 11.9), (0.03, -0.28, -0.1)),
    21: ((3.5, -9.9, -9.4), (-0.25, -0.52, -0.02), (7.7, 1.8, 0.9), (-0.37, -0.51, -0.06), (48.1, 2.8, 3.3), (0, 0, 0), (-49.3, -1, 5), (0.04, -0.39, -0.15)),
    23: ((12.4, -5.1, -10), (-0.41, -0.51, 0.09), (10.2, 4.7, 3.5), (-0.48, -0.46, 0.08), (48.1, -14.9, 3.7), (0, 0, 0), (-43.7, -3.3, 8.9), (-0.09, -0.47, -0.14)),
    25: ((12.6, -9.4, -4.9), (-0.4, -0.46, -0.02), (5.3, 1.6, 10.8), (-0.38, -0.52, 0.06), (50.1, -14.5, 3.2), (0, 0, 0), (-35.9, -1.8, 9.5), (-0.24, -0.58, -0.18)),
    28: ((2.1, -14.5, -8.1), (-0.29, -0.46, 0.03), (-1.3, 1.6, 21.1), (-0.4, -0.61, 0.19), (45.4, -15.9, -1.8), (0, 0, 0), (-38.8, -6.1, -4.1), (-0.25, -0.75, -0.01)),
    32: ((16, -3.3, -6.1), (-0.14, -0.47, 0), (16.4, -0.7, 15.1), (-0.34, -0.48, 0.09), (51.8, -15.8, -3.3), (0, 0, 0), (-29.1, -3.8, -0.7), (-0.05, -0.67, 0.12)),
    36: ((12.4, -0.5, -6.7), (-0.16, -0.48, -0.06), (14.4, 1.4, 12.5), (-0.33, -0.47, 0.01), (41.6, -5.2, 1.7), (0, 0, 0), (-38.5, 1.5, 0.4), (-0.19, -0.66, 0.19)),
    40: ((7.4, -0.1, -6.9), (-0.13, -0.53, -0.06), (11.1, 3, 13.6), (-0.26, -0.48, 0), (32.1, 1.8, -0.2), (0, 0, 0), (-43.9, -1, -2.3), (-0.2, -0.58, 0.21)),
    43: ((8.9, -3.5, -6.5), (-0.18, -0.51, -0.06), (8.5, 2.9, 14.2), (-0.07, -0.52, -0.03), (33.9, 2.7, 2.2), (0, 0, 0), (-44.4, -1.7, 1.3), (-0.14, -0.53, 0.14)),
    45: ((7.3, 0.6, -12.9), (-0.17, -0.55, -0.17), (11.4, 5.5, 19.6), (-0.05, -0.5, -0.03), (20.7, 6.3, 2.6), (0, 0, 0), (-38.2, -3.8, -1.1), (-0.01, -0.31, 0.03)),
    47: ((8.4, 2.3, -24.4), (0.03, -0.5, 0.01), (9.6, 0.6, 28.2), (-0.04, -0.46, -0.15), (4.5, 10.7, -1.7), (0, 0, 0), (-39.3, -2.3, 6.6), (0, -0.09, -0.09)),
    49: ((5.6, 2.4, -28.7), (0.04, -0.42, 0.06), (7.1, 1.6, 25.8), (-0.01, -0.39, -0.18), (4.6, 7.4, -7), (0, 0, 0), (-37.4, -1.5, 2.2), (0.08, 0.08, -0.25)),
    51: ((6.4, 0.4, -25.9), (-0.01, -0.4, 0), (4.4, 1.9, 21.2), (0.12, -0.35, -0.21), (2, 6.9, -6.4), (0, 0, 0), (-38.5, -2.1, 3.6), (0.1, 0.15, -0.25)),
}


def _saia_de_joelhos(c, M, n, entra=(11, 13), sai=(51, 57)):
    """Do 13 ao 51 a saia segue `SAIA_DE_JOELHOS`; antes e depois, a simulação (que já pousa bem)."""
    from mathutils import Euler
    from scipy.interpolate import PchipInterpolator
    q, nos, H = n + 1., ("sec_saia_FE", "sec_saia_FD", "sec_saia_T", "sec_saia_TT"), P + "Hips"
    ks = sorted(SAIA_DE_JOELHOS)
    V = PchipInterpolator(ks, [np.concatenate(SAIA_DE_JOELHOS[k]) for k in ks])(np.clip(q, ks[0], ks[-1])).reshape(len(n), 4, 6)
    w = suave(entra[0], entra[1], q) * (1 - suave(sai[0], sai[1], q))
    velho = {o: M[o].copy() for o in (*c.f.saia["cima"], *c.f.saia["baixo"])}
    for i, o in enumerate(nos):
        Q, pai = c.m.rest[o][:3, :3], c.m.pai[o]
        B = velho[o][:, :3, :3] @ Q
        S = np.linalg.norm(B, axis=1)
        U = np.linalg.svd(B / S[:, None])
        R0, d0 = U[0] @ U[2], A.apl(velho[o], c.m.cab[o])[:, 0] - A.apl(velho[pai] if pai in velho else M[pai], c.m.cab[o])[:, 0]
        R1 = M[H][:, :3, :3] @ np.array([np.array(Euler(np.radians(g)).to_matrix()) for g in V[:, i, :3]]) @ Q
        R, S = A.slerp(R0, R1, w), np.exp(np.log(S) * (1 - w[:, None]) + V[:, i, 3:] * w[:, None])
        G = R * S[:, None] @ Q.T
        M[o] = A.afim(G, A.apl(M[pai], c.m.cab[o])[:, 0] + d0 * (1 - w[:, None]) - vez(G, c.m.cab[o]))
    ponta_do_lenco(c, M, sai=0, entra=3)


def cair(c):
    """death: a vara é a última coisa que a segura. Um joelho no 18, o outro no 24; endireita-se, tenta levantar-se no 32 e não consegue; a vara tomba para a frente e leva-a, inteira, de bruços."""
    T = 80
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1)
    C.chaves("quadril", (1, None), (4, (-.004, .038, -.036)), (8, (-.034, .014, -.066)), (12, (-.034, -.020, -.125)), (15, (-.020, -.066, -.270)), (18, (-.006, -.110, -.412)), (21, (-.002, -.112, -.420)), (24, (0, -.110, -.430)), (28, (0, -.070, -.466)), (32.5, (-.004, -.160, -.424)), (35.5, (-.004, -.150, -.428)), (39, (-.010, -.170, -.426)), (42, (-.018, -.262, -.436)), (45, (-.020, -.420, -.510)), (48, (-.010, -.560, -.640)), (T, (0, -.62, -.752)))
    C.chaves("quadril_r", (1, None), (4, (5, 0, -5)), (8, (7, 1, -9)), (14, (8, 2, -8)), (18, (4, 2, -6)), (24, (5, 0, -4)), (28, (9, 0, -3)), (32.5, (0, 0, -2)), (35.5, (2, 0, -2)), (39, (8, 0, -2)), (42, (23, 0, -2)), (45, (45, 0, -1)), (48, (69, 0, 0)), (T, (90, 0, 0)))
    for n, a in (("sp0", .9), ("sp1", 1.1), ("sp2", 1.0)):
        C.chaves(n, (1, None), (4, (6 * a, 3 * a, -1)), (8, (5 * a, 2 * a, -3)), (14, (6 * a, 1 * a, -3)), (18, (4 * a, 1 * a, -3)), (20.5, (7 * a, 1 * a, -3)), (24, (5 * a, 2 * a, -3)), (26, (7 * a, 3 * a, -2)), (28.5, (7 * a, 3 * a, -2)), (32.5, (-3 * a, 0, -1)), (35.5, (0, 0, -1)), (40, (5 * a, 0, -2)), (45, (6 * a, 0, -2)), (T, (3 * a, 0, -1)))
    C.chaves("pesc", (1, None), (4, (6, 6, 0)), (9, (3, 2, 2)), (18, (1, 0, 2)), (20.5, (7, 2, 0)), (24, (2, 3, 0)), (28, (6, 6, 0)), (32.5, (-7, 0, 0)), (36, (-6, 0, 0)), (42, (-9, 0, -4)), (48, (-8, 0, -12)), (T, (4, 0, -26)))
    C.chaves("cabeca", (1, None), (4, (3, 9, 0)), (9, (-6, 2, 4)), (18, (-3, 0, 3)), (21, (8, 2, 0)), (25, (0, 4, 0)), (28.5, (7, 7, 0)), (32.5, (-10, 0, 0)), (36, (-8, 0, 0)), (42, (-12, 0, -6)), (48, (-12, 0, -18)), (T, (7, 0, -36)))
    C.chaves("ombL", (1, None), (4, (0, -4, -8)), (12, (0, 0, -3)), (T, (0, 0, 0)))
    C.chaves("ombR", (1, None), (8, (0, 6, 4)), (18, (0, 14, 4)), (T, (0, 14, 4)))
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C["pernaR"], C["pernaL"] = C.curva((1, 0), (12, 0), (17, 1), (T, 1))[:, None], C.curva((1, 0), (18, 0), (23, 1), (T, 1))[:, None]
    C.chaves("torR", (1, (xr, yr, .071)), (12, (xr, yr, .071)), (17, (-.160, .160, .118)), (20, (-.155, .205, .104)), (23.5, (-.155, .212, .074)), (T, (-.155, .212, .074)))
    C.chaves("torL", (1, (xl, yl, .071)), (18, (xl, yl, .071)), (22, (.155, .085, .112)), (26, (.155, .200, .100)), (29.5, (.155, .208, .074)), (T, (.155, .208, .074)))
    C.chaves("rpeR", (1, (0, 0, -12)), (12, (0, 0, -12)), (17, (62, 0, -10)), (20, (110, 0, -4)), (24, (146, 0, 0)), (T, (146, 0, 0)))
    C.chaves("rpeL", (1, (0, 0, 12)), (18, (0, 0, 12)), (22, (54, 0, 8)), (26, (110, 0, 4)), (30, (146, 0, 0)), (T, (146, 0, 0)))
    C.chaves("jdR", (1, (-.30, -.95, 0)), (12, (-.30, -.95, 0)), (20, (-.12, -.90, -.4)), (T, (-.10, -.99, 0)))
    C.chaves("jdL", (1, (.30, -.95, 0)), (18, (.30, -.95, 0)), (26, (.12, -.90, -.4)), (T, (.10, -.99, 0)))
    pouso.deita(C, 42, 52, FIM, cabeca=5, forca=1.7)
    cede = np.interp(q, (1, 48, 49, 50, 51, 52, 53, 54, T), (1, 48, 48.9, 49.7, 50.4, 51, 51.5, 52, T))                      # bate e ainda cede uns quadros
    for k in ("quadril", "quadril_r", "sp0", "sp1", "sp2"):
        C[k] = np.stack([np.interp(cede, q, x) for x in C[k].T], 1)
    joelhos = {"R": (18, 47, (-.155, -.190, .066), (0, 1), .072), "L": (24, 47, (.155, -.185, .066), (0, 1), .072)}
    D = copy.deepcopy(C)
    c.fixar_joelhos(D, joelhos, entra=5, sai=7)
    C["quadril"] = C["quadril"] + (D["quadril"] - C["quadril"])[23] * (suave(12, 24, q) * (q < 24))[:, None]           # a bacia vai chegando ao que o segundo joelho pede
    c.fixar_joelhos(C, joelhos, entra=5, sai=7)
    c.assentar(C, CORPO_CHAO, 44, colar=54)
    # a vara: escorrega um palmo no golpe e finca no 9; é o apoio até ao 38. Aí tomba para a frente e para a direita dela; a mão larga-a no 43, de vez, e ela cai sozinha e bate no 50
    v = lambda g, a: (math.sin(math.radians(a)) * math.sin(math.radians(g)), -math.cos(math.radians(a)) * math.sin(math.radians(g)), math.cos(math.radians(g)))  # noqa: E731
    s = 1110.
    C.chaves("pegaR", (1, None), (3, None), (9, s), (11, s), (19, 985), (T, 985))                                      # a mão escorrega por ela abaixo enquanto o corpo desce
    fica = np.array([-.200, -.565, 0.])
    up = (-.050, .050, .997)
    vara(C, (1, None), (3.4, *no_pe(PE_VARA + [-.02, 0, 0], (-.095, .050, .994), s)), (6, *no_pe(PE_VARA * .5 + fica * .5, (-.07, .08, .994), s)), (9, *no_pe(fica, (-.065, .070, .995), s)), (18, *no_pe(fica, (-.055, .045, .997), s)), (24, *no_pe(fica, up, s)), (28, *no_pe(fica, (-.050, .065, .996), s)), (32.5, *no_pe(fica, (-.045, .035, .998), s)), (38, *no_pe(fica, (-.040, -.020, 1), s)),
         (42, *no_pe(fica + [-.015, .005, 0], v(16, -14), s)), (44, *no_pe((-.255, -.545, 0), v(30, -21), s)), (46, *no_pe((-.330, -.505, 0), v(50, -26), s)), (48, *no_pe((-.415, -.465, 0), v(71, -29), s)), (50, *no_pe((-.470, -.440, 0), v(89, -31), s)), (52, *no_pe((-.485, -.434, 0), v(88.2, -31.6), s)), (54, *no_pe((-.490, -.432, 0), v(89.7, -32), s)), (T, *no_pe((-.490, -.432, 0), v(89.7, -32), s)), s=s)
    c.arma_no_chao(C, 4, "aguilhada")
    esquerda(c, C, (1, provada(c, "encolhe", "Spine2"), CHAPA), livre=[(1, 0), (1.6, 0), (6, 1), (T, 1)])
    solta(C, "L", (1, 0), (2.6, 24), (T, 24))
    solta(C, "R", (1, 0), (2.6, 0), (4, 9), (8, 9), (9.6, 0), (T, 0))
    C["livreR"], C["mao_pesoR"] = C.curva((1, 0), (42, 0), (46, 1), (T, 1))[:, None], C.curva((1, 0), (42, 0), (47, 1), (T, 1))[:, None]
    na = lambda t, s_=s: C["arma_p"][t - 1] + A.de_quat(C["arma_q"][t - 1]) @ pega(s_)[0]  # noqa: E731               ponto da vara no quadro t
    C["maoR"], C["dedR"], C["palR"] = np.tile(na(43, 985.), (T, 1)), np.tile([.2, -.9, .3], (T, 1)), np.tile([.9, .3, -.2], (T, 1))
    C["mao_deR"] = np.tile(np.array(MOLE, float), (T, 1))
    C.juntas = {"Left": [(1.6, None), (6.5, "encolhe"), (T, "encolhe")]}
    b_ = (.395, -.905, .092)
    C.solto = {
        "Left": AR.Solto((44, 51), [                                             # debaixo do peito, na bolsa; o cotovelo encosta no 48
            (48, dict(U=(.60, .20, -.70), dobra=100, mao=(.055, -.905, .075), cot_em=(.395, -.880, .120), ded=(-.99, -.05, 0), pal=(0, 0, 1), vira=.6, pulso=.040)),
            (51, dict(segue=True, mao=(.055, -.905, .068), cot_em=b_, ded=(-.99, -.05, 0), pal=(0, 0, 1), vira=1.2, pulso=.040)), (T, None)]),
        "Right": AR.Solto((43, 45), [                                            # abre a mão de vez: a vara cai para fora e a mão bate no chão, de palma, ao lado da cara (cotovelo para fora, nunca por cima da cabeça)
            (50, dict(U=(-.86, -.30, .25), dobra=62, mao=(-.500, -1.240, .088), cot_em=(-.450, -1.020, .150), ded=(-.30, -.94, -.05), pal=(0, 0, -1), vira=.8, pulso=.05)),
            (52, dict(segue=True, mao=(-.505, -1.320, .090), cot_em=(-.450, -1.070, .100), ded=(-.30, -.95, 0), pal=(0, 0, -1), vira=1., pulso=.05)),
            (55, dict(segue=True, mao=(-.500, -1.400, .018), cot_em=(-.450, -1.100, .064), ded=(-.28, -.96, 0), pal=(0, 0, -1), vira=1.2, pulso=.045)), (T, None)])}
    n = np.arange(T)
    M, rel = fim(c, C, "death", pernas=False, entra=3, sai=-1, sai_lenco=0, chao=.040, chao_pano=40, quieto=70, lat=(-60, 180), largo="", humano=5, liso=24, solto=np.array([160., 14, 90]), dobra=52,
                 saia=_pano_da_queda(n))
    if not RASCUNHO:
        _saia_de_joelhos(c, M, n)
    w = suave(54, 70, q)[:, None, None]
    for o in (*c.f.saia["cima"], *c.f.saia["baixo"], "sec_lenco_T"):             # corpo parado, pano parado
        M[o] = M[o] * (1 - w) + M[o][-1:] * w
    return M, rel


def grupos():
    E = PZ.EIXOS
    p = lambda n, w=9.0, **k: A.Painel("sec_saia_" + n, E["sec_saia_" + n], PZ.TETO["sec_saia_" + n], w=w, lado=k.pop("lado", 5), **k)  # noqa: E731
    return [A.Grupo([p("FE", coxa="Left", copia=.5), p("FD", coxa="Right", copia=.5), p("F", lado=4), p("T", lado=4)], SAIA, PERNAS, .003),
            A.Grupo([p("FF", 8.0, volta=True), p("TT", 8.0, volta=True)], SAIA, PERNAS, .006, alav=.06)]


TRONCO = ("vestido_corpo", "vestido_cintura", "lenco", "bolsa", "cinto")
CORPO = ["cabeca", "touca", "vestido_corpo", "vestido_cintura", "bolsa"]
FICHA = A.Ficha(
    slug="senhorinha-fagundes", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=PZ.RAIO, minimo=PZ.MINIMO, pega=pega, prona=.5, parado=PARADO, vel=VEL, base_extra=base_extra, montado=montado,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": estocar, "hit": apanhar, "alert": avistar, "call_group": chamar, "death": cair},
    obst={"Head": ("cabeca", "touca"), "Spine2": TRONCO, "Spine1": TRONCO, "Hips": ("vestido_cintura", "vestido_saia", "cinto")}, obst_alto={"Spine2": ("vestido_corpo",), "Spine1": ("vestido_corpo",)}, r_alto=.055, r_ante=.046, r_mao=.040,
    polegares={"Right": "abraca", "Left": "abraca"},
    op={"Right": dict(torce=60, dobra=40, lat=(4, 66), humano=4), "Left": dict(torce=60, dobra=46, lat=(4, 66), humano=4)},
    grupos=grupos, brisa=lambda T: np.c_[onda(T, (1, .25, .1), (3, .15, .4)), onda(T, (1, .25, 0), (2, .15, .2)), np.zeros(T)],
    acerto_idle=lambda c, M: ponta_do_lenco(c, M, ciclo=True, vento=np.c_[onda(110, (1, .3, .1)), onda(110, (1, .35, 0), (2, .2, .2)), np.zeros(110)]), sem_mao=lambda n, T: LIVRE[n],
    quadro={n: (2.3, (-.05, -.15, .95)) for n in ("idle-loop", "walk-loop", "run-loop", "hit")} | {"attack": (3.2, (-.05, -.35, .95)), "alert": (2.9, (-.05, -.30, 1.10)), "call_group": (3.0, (-.05, -.35, 1.05)), "death": (3.0, (-.1, -.6, .75))},
    poses_rig=[("idle-loop", 1), ("walk-loop", 6), ("run-loop", 5), ("attack", 14), ("attack", 21), ("hit", 5), ("alert", 14), ("call_group", 11), ("call_group", 28), ("death", 30), ("death", 80)],
    saia=dict(cima=PE.SAIA[:3] + ["sec_saia_T"], baixo=["sec_saia_FF", "sec_saia_TT"], pano=["vestido_saia", "saia_avesso"], toca=SAIA, pernas=PERNAS, coxa=.095, joelho=.066, quadril=.125, folga=.012),
    medir=dict(apoios={}, arma=["aguilhada"], pano=["vestido_saia", "saia_avesso", "lenco", "lenco_beira", "lenco_avesso", "cinto", "forro"], mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               corpo_todo=["cabeca", "touca", "cabelo", "mao_E", "mao_D", "manga_E", "manga_D", "rolo_E", "rolo_D", "vestido_corpo", "vestido_cintura", "vestido_saia", "lenco", "cinto", "bolsa", "meia_E", "meia_D", "sapato_E", "sapato_D"],
               pares={"braco_roupa": (["mao_E", "mao_D", "rolo_E", "rolo_D"], ["vestido_corpo", "vestido_cintura", "vestido_saia"])}, cobre={"perna_saia": (PERNAS, SAIA)}))

def saltos(trab, nomes):
    """Quanto anda cada junta do corpo, a ponta da vara e cada pano de um quadro para o outro (mm), na malha leve."""
    m = A.Modelo(trab, "leve")
    J = {"bacia": "Hips", "cabeça": "Head", "joelho E": "LeftLeg", "joelho D": "RightLeg", "pé E": "LeftFoot", "pé D": "RightFoot", "cotovelo E": "LeftForeArm", "cotovelo D": "RightForeArm", "mão E": "LeftHand", "mão D": "RightHand"}
    for n in nomes or A.ordem(FICHA):
        M = A.ler(trab, n)
        t = []
        for k, o in J.items():
            d = np.linalg.norm(np.diff(A.apl(M[P + o], m.cab[P + o])[:, 0], axis=0), axis=1) * 1000
            t.append(f"{k} {d.max():.0f}@{d.argmax() + 1}")
        for k in ("aguilhada", "vestido_saia", "lenco"):
            d = np.linalg.norm(np.diff(m.pele_lote(M, m.verts(k)), axis=0), axis=2).max(1) * 1000
            t.append(f"{k} {d.max():.0f}@{d.argmax() + 1}")
        e = max(np.abs(M[o][0] - M[o][-1]).max() for o in M)
        print(f"[{n}] " + "  ".join(t) + f"  emenda {e * 1000:.3f}")


A.VISTA["alto"] = (20, 42)                                                      # a câmera do jogo: 42 graus abaixo da horizontal

if __name__ == "__main__":
    if sys.argv[1:2] == ["saltos"]:
        saltos(sys.argv[2], sys.argv[3:])
    else:
        A.principal(FICHA, sys.argv[1:])
