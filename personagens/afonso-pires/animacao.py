"""Animações do Afonso (setor Animador): sete ações a 30 fps, iguais nas duas versões. Código comum em
../camponeses/comum/animacao.py.

    python3 personagens/afonso-pires/animacao.py base TRAB                     # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py casca TRAB                                                # malha nova: refaz acerto_casca.json (ver animacao.md, Regerar)
    ... animacao.py bracos TRAB [ação ...]                                     # ombro, cotovelo e punho dentro do alcance humano
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão

A mão direita segura as duas cordas da funda; para a biblioteca comum, a "arma" é o eixo do punho fechado (+Z sai pelo dedo mínimo) e
não a funda. A esquerda é livre e leva o malhete com a pedra. A funda só se decide depois dos braços, em `montado`: em U entre as duas
palmas, ou pela corda com peso de `corda`.
"""
import math
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import acerto_panos as PN  # noqa: E402
import modelo as X  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import animacao as A, articulado as AR  # noqa: E402
from comum.animacao import P, Canais, onda, passada, quat, suave, tr, vez  # noqa: E402

FUNDA = tuple(PE.FUNDA)
SUMIDA = .001                                                                    # escala da pedra escondida
ELOS = np.array([PR.JUNTA, PR.ZM - PR.JUNTA, 2 * PR.XM, PR.ZM - PR.JUNTA, PR.JUNTA]) / 1000
CHEIO = PR.Z_PEDRA / 1000                                                        # da mão ao centro da pedra, esticada
TOPO = np.array([-.040, 0, -.006])                                               # por onde a corda sai do punho erguido: em cima dos nós dos dedos (descanso da mão direita)


def pega(s):
    """Ponto do eixo do punho a s mm do centro da palma (m)."""
    s = np.atleast_1d(s).astype(float)
    return np.c_[np.zeros((len(s), 2)), s / 1000]


def dedos(d, polegar=(0, 0, 0)):
    """Postura solta da mão: três dobras por dedo e o polegar."""
    return [x for n in A.Corpo.NOMES for x in d[n]] + list(polegar)


CONCHA = dedos(PZ.CONCHA, (0, -12, 0))                                             # malhete com a pedra na palma
SOLTA = dedos({"Index": (14, 22, 12), "Middle": (18, 24, 12), "Ring": (22, 26, 12), "Pinky": (26, 26, 12)}, (4, -4, 6))
ABERTA = dedos({"Index": (2, 8, 4), "Middle": (4, 10, 6), "Ring": (8, 14, 8), "Pinky": (12, 18, 10)}, (0, -8, 4))
PLANA = dedos({"Index": (-2, 3, 2), "Middle": (-2, 4, 2), "Ring": (-1, 4, 3), "Pinky": (0, 5, 3)}, (0, -6, 2))
MOLE = dedos({"Index": (7, 13, 8), "Middle": (9, 14, 8), "Ring": (9, 15, 9), "Pinky": (8, 14, 9)}, (2, -4, 4))                      # palma no chão, sem força: as pontas pousam
APONTA = dedos({"Index": (0, 3, 2), "Middle": (58, 80, 44), "Ring": (68, 88, 50), "Pinky": (72, 88, 50)}, (8, -28, 22))
PUNHO = dedos({"Index": (46, 62, 34), "Middle": (50, 66, 36), "Ring": (54, 66, 36), "Pinky": (58, 66, 34)}, (6, -20, 24))              # fechada em volta de uma pedra
PARADO = dict(quadril=(0, -.010, -.024), sp0=(6.3, 0, -1.4), sp1=(6.3, 0, -1.4), sp2=(5.4, 0, -1.2), pesc=(-6.3, 0, 1.6), cabeca=(-10.8, 0, 8), ombL=(0, 0, -6),
              peL=(.110, -.150), peR=(-.110, .110), girL=10, girR=20, incL=-10, incR=-10, viraR=1, livreL=1, mao_pesoL=1, mao_deL=CONCHA, pedra=1, topo=0, na_mao=0)
VEL = {"walk-loop": 1.20, "run-loop": 2.85}


# ==========================================================================
# Funda
# ==========================================================================
def _u(v):
    return v / max(np.linalg.norm(v), 1e-9)


def _dobra(p, q, a, b, baixo):
    """Dobra entre p e q com elos de a e b, para o lado de `baixo`."""
    d = q - p
    L = min(max(np.linalg.norm(d), abs(a - b) + .001), a + b - 1e-5)
    u = _u(d)
    v = baixo - u * (baixo @ u)
    c = (a * a - b * b + L * L) / (2 * L)
    return p + u * c + _u(v) * math.sqrt(max(a * a - c * c, 0))


def laco(H, E, n0, baixo=(0, 0, -1.)):
    """Funda fechada, as duas pontas na mão H e a pedra em E: (seis pontos, normal). Esticada, é a do descanso; frouxa, pende em U."""
    b = np.asarray(baixo, float)
    d = E - H
    L = np.linalg.norm(d)
    if L > CHEIO - 1e-4:
        E, L = H + d / L * (CHEIO - 1e-4), CHEIO - 1e-4
    n = np.cross(E - H, -b)
    k = float(suave(.03, .20, np.linalg.norm(n) / max(L, 1e-6)))                 # a prumo não há plano: fica o de antes
    n = _u(n)
    n = _u(n * k * (1 if n @ n0 > -.2 or k > .999 else -1) + n0 * (1 - k))
    b2 = np.cross(n, _u(E - H))
    b2 = b2 if b2 @ b > 0 or k < .5 else -b2
    J = _dobra(H, E, ELOS[0], CHEIO - ELOS[0], b * k + b2 * (1 - k) if k > 0 else b2)
    z = _u(E - J)
    n = _u(n - z * (n @ z))
    x = np.cross(n, z)
    pa = E - z * (CHEIO - PR.ZM / 1000)
    a, c = pa - x * PR.XM / 1000, pa + x * PR.XM / 1000
    K = H + n * PR.YK / 1000
    return np.array([H, _dobra(H, a, ELOS[0], ELOS[1], b2), a, c, _dobra(c, K, ELOS[3], ELOS[4], b2), K]), n


def lacos(H, E, baixo=None, n0=(0, -1., 0)):
    n, Q, N = np.array(n0, float), [], []
    for t in range(len(H)):
        p, n = laco(H[t], E[t], n, (0, 0, -1.) if baixo is None else baixo[t])
        Q.append(p), N.append(n)
    return np.array(Q), np.array(N)


def cadeia(Q, N, frouxa=None):
    """Pontos (T, 6, 3) e normais (T, 3) em metros -> {osso: (T, 4, 4) do descanso da funda ao mundo}. `frouxa` (T,): onde é 1, cada elo encolhe por igual até caber entre os seus nós (ver `amolece`)."""
    out = {o: np.zeros((len(Q), 4, 4)) for o in FUNDA}
    L = np.linalg.norm(np.diff(Q, axis=1), axis=2) / ELOS
    elo = {"sec_arma": (0, 0), "sec_funda_2": (1, 1), "sec_funda_solta1": (3, 3), "sec_funda_solta2": (4, 4)}                       # osso: (elo, nó do pivô)
    for t in range(len(Q)):
        for o, m in PR.cadeia(*(Q[t] * 1000), N[t]).items():
            m = np.array(m, float)
            m[:3, 3] /= 1000
            if frouxa is not None and o in elo:
                i, p = elo[o]
                e = 1 + (min(L[t, i], 1.0) - 1) * frouxa[t]
                m[:3] = np.c_[m[:3, :3] * e, Q[t, p] * (1 - e) + m[:3, 3] * e]
            out[o][t] = m
    return out


def amolece(Q, livre, teto=26.0):
    """Cada corda tem uma dobra só (dois elos): quando ela fecha muito, são dois paus com uma quina. Onde `livre` é 1, o nó do meio chega-se à reta entre as pontas
    até a dobra ficar abaixo de `teto` graus; as pontas não saem do lugar."""
    Q = Q.copy()
    for a, i, b in ((0, 1, 2), (3, 4, 5)):
        r = Q[:, b] - Q[:, a]
        f = ((Q[:, i] - Q[:, a]) * r).sum(1) / np.maximum((r * r).sum(1), 1e-9)
        d = np.degrees(np.arccos(np.clip((A.nrm(Q[:, i] - Q[:, a]) * A.nrm(Q[:, b] - Q[:, i])).sum(1), -1, 1)))
        n = teto * np.tanh(d / teto)
        k = np.tan(np.radians(n / 2)) / np.maximum(np.tan(np.radians(d / 2)), 1e-6)
        k = np.where(d < 1, 1, k) * livre + 1 - livre
        reta = Q[:, a] + r * f[:, None]
        meio = Q[:, a] + r * (f + (np.clip(f, .42, .58) - f) * (1 - k))[:, None]
        Q[:, i] = meio + (Q[:, i] - reta) * k[:, None]
    return Q


def normais(Q, n0, w, Nf):
    """Largura da trança ao longo do tempo: deitada no plano da corda, sem dar voltas; com `w` = 1, a do U (`Nf`)."""
    n, N = np.array(n0, float), []
    for t in range(len(Q)):
        d = A.nrm(np.diff(Q[t], axis=0))[[0, 1, 3, 4]]
        S = d.T @ d - .35 * np.outer(n, n) - 3 * w[t] * np.outer(Nf[t], Nf[t])
        e = np.linalg.eigh(S)[1][:, 0]
        n = e if e @ n > 0 else -e
        N.append(n)
    N = A.nrm(A.gauss(np.array(N), 1.0))
    f = w > .999
    N[f] = Nf[f]
    return N


CAPS = (("Hips", "Spine2", .19, .19), ("Spine2", "Neck", .19, .12), ("Head", "HeadTop_End", .135, .135), ("LeftUpLeg", "LeftLeg", .13, .125), ("RightUpLeg", "RightLeg", .10, .08), ("LeftLeg", "LeftFoot", .125, .12), ("RightLeg", "RightFoot", .07, .06))


def capsulas(c, M):
    L = []
    for a, b, r1, r2 in CAPS:
        na, nb = P + a, P + b
        p = A.apl(M[na], c.m.cab[na])[:, 0]
        q = A.apl(M[P + ("Head" if a == "Head" else a)], c.m.cab[nb] if nb in c.m.cab else c.m.cab[na] + [0, 0, .16])[:, 0]
        if a == "Hips":
            p = p - vez(M[na][:, :3, :3], [0, 0, .12])
        L.append((p, q, r1, r2))
    return L


def corda(c, M, H, w, alvo, chao=None, passos=20, ar=.7, solta=None, larga=None, vazia=None):
    """A funda como corda de seis nós. `w` (T, 6): 1 = o nó vai em `alvo` (T, 6, 3), 0 = solto; no meio, puxado. `solta`: quadro (1..) em que o
    nó de largar sai da mão; `larga`: o da dedeira; `vazia`: o malhete fica sem pedra. Pesos: malhete com pedra, depois só a lã. Corpo por cápsulas, chão com atrito. O nó 0 é a dedeira."""
    T, h = len(H), 1 / A.FPS / passos
    x, v = alvo[0].copy(), np.zeros((6, 3))
    cap = capsulas(c, M) if M is not None else []
    out = np.zeros((T, 6, 3))
    out[0] = x
    for t in range(T - 1):
        livre = solta is not None and t + 1 >= solta
        cheia = not livre if vazia is None else t + 1 < vazia
        m = np.array([1e3 if larga is None or t + 1 < larga else .02, .02, .07 if cheia else .012, .07 if cheia else .012, .02, .012 if livre else 1e3])
        for s in range(1, passos + 1):
            f = s / passos
            ant = x.copy()
            v = v * math.exp(-(ar if cheia else ar * 3.2) * h) + np.array([0, 0, -9.8]) * h
            x = x + v * h
            al, k = alvo[t] * (1 - f) + alvo[t + 1] * f, w[t] * (1 - f) + w[t + 1] * f
            k = np.where(k > .999, 1, 1 - (1 - np.minimum(k, .999)) ** (9 / passos) * 1.0)
            for _ in range(14):
                x = x * (1 - k[:, None]) + al * k[:, None] if _ == 0 else np.where(k[:, None] > .999, al, x)
                for i in range(5):
                    d = x[i + 1] - x[i]
                    n = np.linalg.norm(d)
                    e = d * (1 - ELOS[i] / max(n, 1e-6))
                    a, b = 1 / m[i] * (k[i] < .999), 1 / m[i + 1] * (k[i + 1] < .999)
                    if a + b > 0:
                        x[i] += e * a / (a + b)
                        x[i + 1] -= e * b / (a + b)
                for i in range(5):                                               # não dobra em cotovelo fechado
                    if i < 4 and i != 1 and i != 2:
                        d = x[i + 2] - x[i]
                        n, mn = np.linalg.norm(d), .30 * (ELOS[i] + ELOS[i + 1])
                        if n < mn and k[i + 2] < .999:
                            x[i + 2] += d / max(n, 1e-6) * (mn - n) * .5
                for A_, B_, r1, r2 in cap:
                    a, b = A_[t] * (1 - f) + A_[t + 1] * f, B_[t] * (1 - f) + B_[t + 1] * f
                    e = b - a
                    for i in range(0 if m[0] < 1 else 1, 6):
                        for g in (1.0, .5):
                            if k[i] > .999:
                                continue
                            q = x[i] * g + x[max(i - 1, 0)] * (1 - g)
                            u = np.clip((q - a) @ e / (e @ e), 0, 1)
                            z = q - a - e * u
                            n, r = np.linalg.norm(z), r1 + (r2 - r1) * u + .035
                            if n < r:
                                x[i] += z / max(n, 1e-6) * (r - n) * g
                if chao is not None:
                    x[:, 2] = np.maximum(x[:, 2], chao + (.034 if cheia else .026) * np.array([0, 0, 1, 1, 0, 0]) + np.array([.013, .005, .004, .004, .005, .008]))
            v = (x - ant) / h
            if chao is not None:
                v[x[:, 2] < chao + .04] *= .90
            sp = np.linalg.norm(v, axis=1, keepdims=True)
            v = v * np.minimum(1, 16 / np.maximum(sp, 1e-6))
        out[t + 1] = x
    return out


def palmas(c, M, C):
    H = A.apl(M[P + "RightHand"], c.K.palma["Right"])[:, 0] + vez(M[P + "RightHand"][:, :3, :3], TOPO) * C["topo"]
    return H, A.apl(M[P + "LeftHand"], c.K.palma["Left"])[:, 0]


def montado(c, M, C):
    """Depois dos braços: capuz com a cabeça, bolsa com a bacia (o balanço vem em `fecha`) e a funda."""
    AR.aplicar(c, M, C)
    M["sec_capuz"], M["sec_bolsa"] = M[P + "Head"].copy(), M[P + "Hips"].copy()
    H, E = palmas(c, M, C)
    if hasattr(C, "funda"):
        Q, N, *frouxa = C.funda(c, M, H, E)
    else:
        (Q, N), frouxa = lacos(H, E, getattr(C, "baixo", None)), ()
    C.medida = dict(H=H, E=E, Q=Q, N=N)
    iR = np.linalg.inv(c.m.rest["sec_arma"])
    for o, m in cadeia(Q, N, *frouxa).items():
        M[o] = m @ iR
    k = c.m.rest["sec_arma"] @ np.array([0, 0, CHEIO, 1.])
    e = np.where(C["pedra"][:, 0] > .5, 1.0, SUMIDA)
    M["sec_pedra"] = M["sec_funda_malha"] @ A.em_volta(np.eye(3) * e[:, None, None], k[:3])
    na = C["na_mao"][:, 0] > .5                                                  # pedra nova já na esquerda, fora do malhete
    M["sec_pedra"][na, :3, 3] += (E - A.apl(M["sec_pedra"], k[:3])[:, 0])[na]
    if hasattr(C, "rola"):
        C.rola(M, k[:3])
    if hasattr(C, "capuz"):
        C.capuz(c, M)


def punho(c, C, *ks):
    """Mão direita: (quadro, palma mm, por onde sai a corda (lado do mínimo), para onde vai o dorso da mão até os nós). None = parado."""
    qs, ps, ant = [], [], C.padrao["arma_q"]
    for k in ks:
        if k[1] is None:
            q, p = C.padrao["arma_q"], C.padrao["arma_p"]
        else:
            z = A.nrm(np.array(k[2], float))
            R = A.quadro_arma(z, np.array(k[3], float)) @ A.eixo_ang((0, 0, 1), float(c.ref["Right"][0]))
            q, p = quat(R[None])[0], np.array(k[1], float) / 1000
        ant = -q if q @ ant < 0 else q
        qs.append((k[0], ant)), ps.append((k[0], p))
    C.chaves("arma_q", *qs), C.chaves("arma_p", *ps)


def esquerda(C, *ks):
    """(quadro, palma mm, para onde vão os dedos, para onde olha a palma) no mundo. None = parado."""
    for i, n in enumerate(("maoL", "dedL", "palL")):
        C.chaves(n, *[(k[0], None if k[1] is None else np.array(k[1 + i], float) / (1000 if i == 0 else 1)) for k in ks])


def tronco(C, *ks, atraso=.4):
    """Tronco somado ao parado: (quadro, inclina para a frente, para a esquerda, gira para a esquerda), repartido pelas três vértebras."""
    for i, (n, g) in enumerate((("sp0", .35), ("sp1", .35), ("sp2", .30))):
        C.chaves(n, *[(min(max(k[0] + (atraso * i if 1 < k[0] < C.T else 0), 1), C.T), tuple(g * x for x in k[1:4])) for k in ks], mais=True)


def olhar(C, *ks):
    """Pescoço e cabeça somados ao parado: (quadro, abaixa, inclina para a esquerda, vira para a esquerda)."""
    for n, g, d in (("pesc", .42, 0), ("cabeca", .58, .3)):
        C.chaves(n, *[(min(max(k[0] + (d if 1 < k[0] < C.T else 0), 1), C.T), tuple(g * x for x in k[1:4])) for k in ks], mais=True)


def posturas(C, *ks):
    """Dedos da esquerda: (quadro, postura) — None = parado."""
    C.chaves("mao_deL", *[(q, None if v is None else v) for q, v in ks])


# ==========================================================================
# O que pende: bolsa; a capa são os painéis da ficha
# ==========================================================================
BOLSA = A.Painel("sec_bolsa", (1, 0), 40, w=8.0, z=.36, lado=16, piso=0)


def fecha(c, M, rel=None, ciclo=False, sai=0, entra=4, vento=None, segura=0.0):
    """Depois da capa: a bolsa cheia de pedras, a prumo na correia."""
    T = len(M[P + "Hips"])
    q, o = np.arange(T), "sec_bolsa"
    w = np.ones(T) if ciclo else suave(0, entra, q) * (1 - suave(T - 1 - sai, T - 1, q) if sai else 1)
    ini = None
    if ciclo and not hasattr(c, "pend"):
        c.pend = {}
    if not ciclo:
        a, b = c.pend[o]
        n = len(a) - 1
        ini = (a[0], b[0], (a[1] - a[0]) * 30, (b[1] - b[0]) * 30)
    th, fi = A.pendulo(c.m, M, BOLSA, np.zeros(T), ciclo, vento, ini=ini)
    k = 1 - np.broadcast_to(segura, (T,))
    th, fi = np.maximum(A.gauss(th, .8, ciclo), 0) * k, A.gauss(fi, .8, ciclo) * k
    if ciclo:
        c.pend.setdefault(o, (th, fi))
    else:
        j = np.where(q < T / 2, q % n, (q - (T - 1)) % n)
        th, fi = th * w + a[j] * (1 - w), fi * w + b[j] * (1 - w)
    M[o] = M[P + "Hips"] @ A.em_volta(BOLSA.giro(th, fi), c.m.cab[o])
    print("   bolsa: fora %.1f a %.1f°, lado %.1f°" % (th.min(), th.max(), abs(fi).max()))
    return M, rel


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """Pronto a correr: o peso passa de uma ponta de pé à outra, a cabeça salta de um ponto a outro como quem conta; a esquerda sopesa a pedra duas vezes."""
    T = 85
    C = Canais(T, c.f.parado)
    z = np.zeros(T)
    p = onda(T, (1, 1, 0))
    C.soma("quadril", np.c_[.016 * p, .003 * onda(T, (2, 1, .1)), -.003 * onda(T, (2, 1, .25))])
    C.soma("quadril_r", np.c_[z, -1.2 * p, 1.6 * onda(T, (1, 1, .06))])
    C.soma("sp0", np.c_[-.5 * onda(T, (2, 1, -.05)), .6 * p, z])
    C.soma("sp1", np.c_[-.8 * onda(T, (2, 1, -.08)), .5 * p, -.8 * onda(T, (1, 1, .02))])
    C.soma("sp2", np.c_[-.7 * onda(T, (2, 1, -.12)), z, -.6 * onda(T, (1, 1, 0))])
    C.soma("ombL", np.c_[z, -.9 * onda(T, (2, 1, -.14)), z])
    C.soma("ombR", np.c_[z, .9 * onda(T, (2, 1, -.14)), z])
    C.soma("incL", 4 * p[:, None]), C.soma("incR", -4 * p[:, None])
    vira = C.curva((1, 0), (9, 0), (12, 15), (24, 15), (27, 3), (36, 3), (39, -17), (53, -17), (56, -6), (64, -6), (68, 0), (T, 0))
    baixa = C.curva((1, 0), (9, 0), (12, -2), (24, -2), (27, 2), (36, 2), (39, -1), (53, -1), (56, 5), (64, 5), (70, 0), (T, 0))
    C.soma("pesc", np.c_[.35 * baixa, z, .35 * vira])
    C.soma("cabeca", np.c_[.65 * baixa, -.12 * vira, .65 * vira])
    s = C.curva((1, 0), (56, 0), (59, -.010), (62, .030), (65, -.004), (68, .022), (72, 0), (T, 0))
    C.soma("maoL", np.c_[z, z, s])
    C.soma("arma_p", np.c_[z, z, .20 * A.gauss(s, 1.5) + .003 * onda(T, (2, 1, -.15))])
    e = suave(0, 10, np.arange(T)) * (1 - suave(T - 11, T - 1, np.arange(T)))
    C.baixo = np.c_[.05 * onda(T, (2, 1, .1)) * e, .05 * onda(T, (3, 1, .3)) * e, z - 1]
    return C


def andar(c):
    """Passo leve e miúdo, meio curvado; os olhos vão ao chão e voltam ao longe."""
    T = 29
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    C.fecha = True
    passada(C, "R", 0, v, .56, -.020, -.075, .065, 10, -36, -40, fora=8, abre=.015)
    passada(C, "L", .5, v, .56, -.020, .075, .065, 10, -36, -40, fora=8, abre=.015)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               1 = um lado, 2 = cada passo
    C["quadril"] = np.c_[-.016 * k(1, .28), -.012 + .004 * k(2, .1), -.058 - .013 * k(2, .13)]
    C["quadril_r"] = np.c_[3 + .8 * k(2, .16), 2.6 * k(1, .26), 7 * k(1, .02)]
    C.soma("sp0", np.c_[1 + .6 * k(2, .20), -1.3 * k(1, .28), -3.4 * k(1, .05)])
    C.soma("sp1", np.c_[1 + .8 * k(2, .25), -1.1 * k(1, .31), -4.0 * k(1, .09)])
    C.soma("sp2", np.c_[.5 + .7 * k(2, .30), -.7 * k(1, .34), -3.4 * k(1, .13)])
    ol = A.gauss(np.maximum(k(1, .5), 0), 1, True)
    C.soma("pesc", np.c_[-1 - .8 * k(2, .34) + 3 * ol, .8 * k(1, .36), 1.5 * k(1, .15)])
    C.soma("cabeca", np.c_[-1.5 - .9 * k(2, .40) + 4 * ol, .8 * k(1, .40), 1.7 * k(1, .18) - 3])
    C.soma("ombL", np.c_[z, z + 1.0 * k(2, .32), 1.8 * k(1, .14)])
    C.soma("ombR", np.c_[z, z - 1.0 * k(2, .32), 1.8 * k(1, .14)])
    C.soma("maoL", np.c_[.006 * k(1, .3), -.012 * k(1, .53), .009 * k(2, .42)])
    C.soma("arma_p", np.c_[.006 * k(1, .3), .028 * k(1, .53), .010 * k(2, .42)])
    C.baixo = np.c_[.05 * k(1, .45), .12 * k(1, .62) + .05, z - 1]
    C.vento = np.tile([0, 1.0, 0.], (T, 1))
    r = c.ciclo(C, vento=C.vento, tetos=TETO, pisos={"sec_capa_T1": -24, "sec_capa_E1": 8})
    return fecha(c, *r, ciclo=True, vento=C.vento)


def correr(c):
    """Corre agachado: tronco 38° à frente, a esquerda aperta a pedra e a aba da capa ao peito, a direita leva as cordas recolhidas; a capa bate atrás."""
    T = 19
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    C.fecha = True
    passada(C, "R", 0, v, .36, -.070, -.070, .17, 6, -32, -62, fora=6, abre=.02)
    passada(C, "L", .5, v, .36, -.070, .070, .17, 6, -32, -62, fora=6, abre=.02)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.013 * k(1, .20), .010 + .008 * k(2, .1), -.128 - .026 * k(2, .15)]
    C["quadril_r"] = np.c_[14 + 2.0 * k(2, .18), 3.0 * k(1, .18), 8 * k(1, .02)]
    C["sp0"] = np.c_[8 + 1.4 * k(2, .24), -1.6 * k(1, .20), -4.2 * k(1, .05)]
    C["sp1"] = np.c_[8 + 1.7 * k(2, .30), -1.4 * k(1, .23), -5.0 * k(1, .09)]
    C["sp2"] = np.c_[6 + 1.4 * k(2, .36), -.8 * k(1, .26), -4.4 * k(1, .13)]
    C["pesc"] = np.c_[-11 - 1.4 * k(2, .36), .9 * k(1, .30), 2.4 * k(1, .15)]
    C["cabeca"] = np.c_[-17 - 1.6 * k(2, .42), .9 * k(1, .34), 2.4 * k(1, .18)]
    C["ombL"] = np.c_[z, z + 1.6 * k(2, .36), 2 * k(1, .15) - 8]
    C["ombR"] = np.c_[z, z - 1.6 * k(2, .36), 3 * k(1, .15)]
    vai = k(1, .03)
    C["maoL"] = np.array(PEITO) + np.c_[z, .006 * vai, .006 * k(2, .4)]
    C["dedL"] = np.tile([-.80, -.35, .48], (T, 1))
    C["palL"] = np.tile([-.35, .93, .10], (T, 1))
    punho(c, C, (1, (-420, -300, 1075), (.45, -.40, -.80), (.10, -.90, .42)), (T, (-420, -300, 1075), (.45, -.40, -.80), (.10, -.90, .42)))
    C.soma("arma_p", np.c_[.010 * vai, .080 * vai, .020 * -np.abs(vai)])
    C.baixo = np.c_[.10 * k(1, .3), -.50 + .15 * k(2, .3), z - 1]
    C.vento = np.tile([0, 8.0, 0.], (T, 1))
    r = c.ciclo(C, vento=C.vento, tetos=TETO, pisos={"sec_capa_T1": -28, "sec_capa_E1": 14})
    return fecha(c, *r, ciclo=True, vento=C.vento)


PEITO = (.110, -.300, 1.100)
SOLTA_Q = 20


def _spline(ks, q):
    from scipy.interpolate import CubicSpline
    a = np.array([k[0] for k in ks], float)
    return CubicSpline(a, np.array([k[1] for k in ks], float))(np.clip(q, a[0], a[-1]))


def girar(c):
    """Larga o malhete, a pedra passa por trás, uma volta inteira por cima da cabeça, passo à frente e larga no 20; agacha-se, tira outra pedra da bolsa e mete-a."""
    T, S = 54, SOLTA_Q
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1.0)
    C.chaves("quadril", (1, None), (5, (-.020, .012, -.036)), (10, (-.026, .030, -.008)), (15, (-.006, -.015, -.024)), (18, (.004, -.115, -.066)), (20.5, (.012, -.180, -.082)), (24, (.018, -.200, -.100)), (32, (.012, -.150, -.110)), (40, (.008, -.120, -.120)), (47, (0, -.020, -.040)), (52, None), (T, None))
    C.chaves("quadril_r", (1, None), (5, (0, -2, -15)), (10, (-3, -2, -36)), (15, (-2, 0, -22)), (20, (2, 0, 20)), (24, (5, 0, 28)), (32, (6, 0, 14)), (40, (4, 0, 4)), (50, None), (T, None))
    tronco(C, (1, 0, 0, 0), (5, -4, -2, -3), (10, -15, -3, -4), (15, -15, 2, 0), (20, -1, 3, 14), (24, 10, 0, 22), (29, 2, -7, 12), (35, 0, -9, 8), (41, 9, 0, 2), (50, 0, 0, 0), (T, 0, 0, 0))
    olhar(C, (1, 0, 0, 0), (5, 4, 0, 10), (10, 14, 3, 32), (15, 14, -2, 14), (20, -2, -3, -38), (24, -12, -2, -52), (29, -6, 2, -20), (34, 14, 8, 18), (37, 8, 3, 10), (41, 6, 0, 0), (50, 0, 0, 0), (T, 0, 0, 0))
    C.chaves("ombR", (1, None), (6, (0, 4, 0)), (11, (0, 16, 4)), (16, (0, 18, 4)), (20, (0, 10, 16)), (24, (0, 0, 20)), (32, (0, 0, 6)), (42, None), (T, None))
    C.chaves("ombL", (1, None), (10, (0, -2, -10)), (16, (0, -2, -8)), (21, (0, -2, 4)), (32, (0, 0, 6)), (42, None), (T, None))
    # pés: o esquerdo entra no golpe; o direito roda na ponta
    C.chaves("peL", (1, None), (13, None), (18.6, (.115, -.470)), (40, (.115, -.470)), (46.5, None), (T, None))
    C.chaves("altL", (1, 0), (13, 0), (15.8, .060), (18.6, 0), (40, 0), (43, .035), (46.5, 0), (T, 0))
    C.chaves("incL", (1, None), (12, -8), (15, 4), (18.2, 10), (20, 0), (38, 0), (41, -14), (46.5, None), (T, None))
    C.chaves("girL", (1, None), (13, None), (18.6, 4), (40, 4), (46.5, None), (T, None))
    C.chaves("incR", (1, None), (9, -4), (15, -14), (20, -30), (25, -38), (34, -42), (42, -30), (50, None), (T, None))
    C.chaves("girR", (1, None), (13, None), (21, 14), (42, 14), (50, None), (T, None))
    C["segue"] = C.curva((1, 1), (4, 0), (43, 0), (52, 1), (T, 1))[:, None]
    # direita: abre, sobe pela direita, uma volta curta por cima, chicoteia, acaba baixa à esquerda, recolhe
    a = np.radians(_volta(q))
    roda = np.c_[np.cos(a - 1.2), np.sin(a - 1.2), 0 * a] * 26
    w = (suave(10, 12.5, q) * (1 - suave(17, 19, q)))[:, None]
    punho(c, C, (1, None), (4.5, (-395, -190, 1010), (-.10, -.20, -.97), (-.30, -.95, .10)), (8, (-415, 40, 1290), (-.85, .20, -.48), (-.40, -.30, .86)), (11, (-285, 30, 1580), (-.92, .30, .10), (.10, -.10, 1)), (14, (-215, -20, 1655), (-.95, .10, .05), (.10, -.15, 1)),
          (17, (-230, -80, 1650), (-.95, .15, .05), (.08, -.30, .95)), (20, (-225, -510, 1465), (-.93, .30, .20), (.18, -.75, .62)), (22.3, (-85, -800, 1170), (-.80, -.45, -.40), (.40, -.90, .10)), (25.5, (60, -760, 830), (-.45, -.55, -.70), (.50, -.65, -.57)), (30, (-40, -690, 840), (-.15, -.35, -.92), (.35, -.92, .15)),
          (36, (-260, -585, 990), (-.22, -.28, -.93), (.12, -.95, .25)), (41, (-268, -500, 1005), (.15, -.15, -.98), (.05, -.99, .10)), (49, None), (T, None))
    C["arma_p"] = C["arma_p"] + roda * w / 1000
    C["topo"] = C.curva((1, 0), (7, 0), (11, 1), (21, 1), (27, 0), (T, 0))[:, None]
    # esquerda: larga a pedra, aponta o alvo, entra na bolsa no 34, sai fechada no 38, mete a pedra no 45
    esquerda(C, (1, None), (4.6, (165, -405, 990), (-.25, -.92, .22), (-.25, .1, .96)), (8, (185, -440, 1120), (-.15, -.98, .10), (-.90, .10, .30)), (12, (110, -585, 1270), (-.12, -.99, .06), (-.80, .05, -.60)), (16.5, (110, -590, 1265), (-.12, -.99, .06), (-.80, .05, -.60)),
             (21, (300, -400, 980), (.10, -.90, -.40), (-.90, -.10, .20)), (26, (385, -300, 860), (.15, -.60, -.78), (-.95, .10, -.20)), (30.5, (365, -210, 860), (.05, -.15, -.98), (-.98, .10, .05)), (34, (283, -195, 800), (-.02, .05, -1), (-.99, .10, .05)), (35.2, (283, -195, 798), (-.02, .05, -1), (-.99, .10, .05)),
             (37.6, (285, -330, 850), (-.05, -.75, -.65), (-.98, .10, .05)), (41.6, (90, -490, 655), (-.50, -.82, -.25), (-.35, -.05, .93)), (43.4, (85, -490, 690), (-.55, -.82, -.10), (-.12, -.02, .99)), (51, None), (T, None))
    posturas(C, (1, None), (3.6, ABERTA), (10, SOLTA), (17, SOLTA), (31, SOLTA), (34, SOLTA), (35.6, PUNHO), (40, PUNHO), (42.5, None), (T, None))
    C["pedra"], C["na_mao"] = ((q < S) | (q >= 35)).astype(float)[:, None], ((q > S + 4) & (q < 44)).astype(float)[:, None]
    C.funda = funda_do_golpe
    r = acao(c, C, GIRA, entra=2, sai=5, sai_panos=8)
    Q = C.medida["Q"]
    print("   saída da pedra (mm):", (1000 * M_pedra(c, r[0])[S - 1]).round(0).tolist(), "antes:", (1000 * M_pedra(c, r[0])[S - 2]).round(0).tolist(), "mão ao malhete no 45: %.0f mm" % (1000 * np.linalg.norm(C.medida["E"][44] - M_pedra(c, r[0])[44])), "corda até o chão:", round(float(Q[..., 2].min() * 1000)))
    return fecha(c, *r, sai=8, entra=3)


GIRA = {"Right": dict(humano=14, lat=(-30, 175), torce=80, dobra=56, solto=np.array([60., 14, 60])), "Left": dict(lat=(4, 100), torce=70, dobra=56, solto=np.array([40., 14, 60]))}


def acao(c, C, lados=None, **kw):
    """`Cena.acao` com limites de braço próprios desta ação, um conjunto por lado."""
    c.idle()                                                                       # antes da troca: resolvida sozinha (`resolver TRAB attack`), a ação resolveria o idle com estes limites
    antes = c.f.op
    c.f.op = {l: {**antes[l], **(lados or {}).get(l, {})} for l in antes}
    try:
        return c.acao(C, **kw)
    finally:
        c.f.op = antes


def M_pedra(c, M):
    k = c.m.rest["sec_arma"] @ np.array([0, 0, CHEIO, 1.])
    return A.apl(M["sec_pedra"], k[:3])[:, 0]


def _volta(q):
    """Azimute da pedra (graus, anti-horário visto de cima): do 10 ao 20, uma volta e um pouco, a acelerar."""
    q = np.asarray(q, float)
    u = np.clip(q - 10, 0, 10)
    return 134 + 25 * u + 1.5 * u ** 2 + 30 * np.minimum(q - 10, 0) * 0


def funda_do_golpe(c, M, H, E):
    T, S = len(H), SOLTA_Q
    q = np.arange(1, T + 1.0)
    fim, _ = _volta(20.0), 0
    az = np.radians(_volta(q) + (174 - fim))
    el = np.radians(np.interp(q, [10, 12, 14, 16, 18, 20], [-32, -6, 9, 10, 9, 15]))
    D = np.c_[np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)]
    j = lambda i: D[i - 1]  # noqa: E731
    d = A.nrm(_spline([(5, (.12, -.25, -.96)), (6.5, (-.12, -.10, -.98)), (8, (-.30, .35, -.88)), (9, (-.45, .62, -.64)), (10, j(10)), (11, j(11)), (12, j(12))], q))
    D = np.where((q <= 11)[:, None], d, D)
    P0, N0 = lacos(H, E)
    P1, N1 = lacos(H, H + D * CHEIO, n0=(0, -1, 0))
    preso = 1 - suave(1.5, 3, q)
    volta = suave(5, 9, q) * (q < S)
    junta = suave(37.5, 41.5, q)
    alvo = np.where((q < 4)[:, None, None], P0, P1)
    alvo = np.where((q > S)[:, None, None], P0, alvo)
    w = np.maximum(np.maximum(preso, volta), junta)
    W = np.tile(w[:, None], (1, 6))
    W[:, 0] = 1
    W[:S - 1, 5] = 1
    alvo[:, 0] = H
    alvo[:S, 5] = np.where((q[:S] < 4)[:, None], P0[:S, 5], P1[:S, 5])
    Q = corda(c, M, H, W, alvo, chao=0., solta=S)
    f = (w > .999) & ((q < 3) | (q >= 42))
    Q[f] = P0[f]
    N = normais(Q, N0[0], np.where(q < 3, preso, junta), N0)
    frouxa = suave(20, 23, q) * (1 - suave(36.5, 41, q))                           # largada: frouxa, em curva; volta a dobrar para a mão a apanhar
    return amolece(Q, frouxa), N, frouxa


def apanhar(c):
    """Encolhe-se dentro da capa, ombro direito à frente; salta 12 cm para trás e cai na ponta dos pés. O malhete não sai da mão."""
    T = 16
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (3, (.010, .030, -.050)), (5.5, (.012, .135, -.075)), (7.5, (.012, .140, -.120)), (10, (.008, .090, -.080)), (14, None), (T, None))
    C.chaves("quadril_r", (1, None), (3, (-4, 2, 12)), (6, (-6, 3, 20)), (9, (-2, 1, 12)), (14, None), (T, None))
    tronco(C, (1, 0, 0, 0), (2.8, 8, 6, 12), (5.5, 21, 9, 20), (8, 17, 5, 12), (13.5, 0, 0, 0), (T, 0, 0, 0), atraso=.5)
    olhar(C, (1, 0, 0, 0), (2.8, 10, -8, -10), (5.5, 12, -10, -26), (8, 2, -5, -22), (11, -4, 0, -8), (14, 0, 0, 0), (T, 0, 0, 0))
    C.chaves("ombL", (1, None), (3, (0, -12, -8)), (6, (0, -14, -12)), (9, (0, -6, -8)), (14, None), (T, None))
    C.chaves("ombR", (1, None), (3, (0, 12, 10)), (6, (0, 14, 14)), (9, (0, 6, 8)), (14, None), (T, None))
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C.chaves("peR", (1, None), (2, None), (5, (xr - .005, yr + .130)), (9.5, (xr - .005, yr + .130)), (13, None), (T, None))
    C.chaves("altR", (1, 0), (2, 0), (3.4, .050), (5, 0), (9.5, 0), (11.2, .028), (13, 0), (T, 0))
    C.chaves("peL", (1, None), (2.6, None), (6, (xl + .010, yl + .110)), (11, (xl + .010, yl + .110)), (14.4, None), (T, None))
    C.chaves("altL", (1, 0), (2.6, 0), (4.2, .055), (6, 0), (11, 0), (12.6, .024), (14.4, 0), (T, 0))
    C.chaves("incR", (1, None), (3.4, -22), (5, -20), (7.5, -12), (13, None), (T, None))
    C.chaves("incL", (1, None), (4, -20), (6, -18), (8, -8), (14.4, None), (T, None))
    C["segue"] = C.curva((1, 1), (T, 1))[:, None]
    esquerda(C, (1, None), (4.2, (75, -330, 1000), (-.68, -.70, .20), (-.20, .10, .97)), (6.2, (62, -295, 1020), (-.76, -.60, .22), (-.20, .15, .96)), (8.8, (80, -340, 995), (-.68, -.70, .20), (-.20, .10, .97)), (14.4, None), (T, None))
    punho(c, C, (1, None), (3.4, (-225, -330, 1080), (.55, -.25, -.80), (.55, -.70, .45)), (6, (-190, -335, 1110), (.60, -.20, -.77), (.62, -.60, .50)), (9, (-235, -310, 1040), (.60, -.25, -.76), (.45, -.80, .40)), (14, None), (T, None))
    q = np.arange(T)
    C.baixo = np.c_[.0 * q, -.35 * np.sin(np.pi * np.clip((q - 1) / 6, 0, 1)) + .18 * np.sin(np.pi * np.clip((q - 7) / 7, 0, 1)), 0 * q - 1.0]
    r = c.acao(C, entra=2, sai=4, sai_panos=5, entra_panos=2)
    return fecha(c, *r, sai=6, entra=2)


CORPO = ["cabeca", "cabelo", "camisa_corpo", "cinto", "calca_E", "calca_D", "faixa_E", "faixa_D", "botao"]


def morrer(c):
    """O golpe torce-o e abre-lhe as mãos; cambaleia três passos curtos, o pé prende na barra da capa e o capuz sai-lhe para trás. Cai de joelho, mão e peito,
    escorrega um pouco e fica de bruços, a cara para a esquerda; a capa chega depois e pousa-lhe nas costas."""
    T = 76
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1)
    hz = c.m.cab[P + "Hips"][2]
    bacia = lambda *ks: C.chaves("quadril", *[(k[0], None if len(k) == 1 else (k[1], k[2], k[3] - hz if k[3] > .05 else k[3])) for k in ks])  # noqa: E731
    bacia((1,), (3.5, .012, .045, -.050), (8, -.010, -.120, -.045), (12, .015, -.390, -.060), (16, -.010, -.680, -.075), (19, 0, -.900, -.150), (22, .010, -1.080, .600), (24.5, .015, -1.200, .400), (27, .010, -1.310, .230), (29.5, 0, -1.390, .130), (33, -.005, -1.445, .120), (40, -.006, -1.450, .118), (76, -.006, -1.450, .118))
    C.chaves("quadril_r", (1, None), (3.5, (-6, 4, 20)), (8, (6, -3, 10)), (12, (10, 3, -8)), (16, (17, -3, 8)), (19, (28, 0, 4)), (22, (42, 3, -2)), (24.5, (56, 5, -4)), (27, (74, 4, -2)), (29.5, (88, 2, 0)), (33, (96, 0, 2)), (42, (95, 0, 3)), (76, (95, 0, 3)))
    tronco(C, (1, 0, 0, 0), (3.5, 10, 8, 18), (8, 6, -4, 6), (12, 0, 4, -6), (16, 6, -3, 4), (19, 10, 0, 0), (22, 4, -4, -8), (24.5, -10, -5, -12), (27, -26, -3, -8), (29.5, -20, 0, -3), (33, -17, 2, 0), (44, -16, 3, 2), (76, -16, 3, 2), atraso=.5)
    olhar(C, (1, 0, 0, 0), (3.5, 14, -8, -22), (8, 8, 4, -6), (12, 14, -3, 4), (16, 12, 3, -4), (19, 6, 0, 0), (22, -10, 0, 0), (25, -20, 0, 6), (28, -14, 0, 14), (30.5, 0, 0, 20), (33, -8, 0, 24), (38, -4, 0, 30), (47, 8, 0, 62), (52, 11, 0, 66), (76, 11, 0, 66))
    C.chaves("ombL", (1, None), (4, (0, -8, 6)), (12, (0, -4, 0)), (20, (0, -10, -14)), (27, (0, -14, -14)), (34, (0, -10, -6)), (52, (0, -16, -6)), (76, (0, -16, -6)))
    C.chaves("ombR", (1, None), (4, (0, 10, 8)), (12, (0, 3, 0)), (20, (0, 8, 14)), (27, (0, 14, 16)), (32, (0, 14, 6)), (76, (0, 12, 4)))
    # três passos curtos: direito, esquerdo, direito, que cai em cima da barra
    (xl, yl), (xr, yr), z0 = PARADO["peL"], PARADO["peR"], c.m.cab[P + "LeftFoot"][2]
    C.chaves("peR", (1, None), (4.5, None), (8.3, (-.120, -.330)), (12, (-.120, -.330)), (16, (-.090, -.860)), (76, (-.090, -.860)))
    C.chaves("altR", (1, 0), (4.5, 0), (6.4, .060), (8.3, 0), (12, 0), (14, .055), (16, 0), (76, 0))
    C.chaves("incR", (1, None), (4.5, -22), (6.4, -10), (8.2, 6), (9.4, 0), (11.8, -24), (14, -14), (16, 4), (17.4, 0), (20, -20), (23, -48), (76, -48))
    C.chaves("girR", (1, None), (8.3, 14), (76, 14))
    C.chaves("peL", (1, None), (8, None), (12, (.105, -.620)), (76, (.105, -.620)))
    C.chaves("altL", (1, 0), (8, 0), (10, .060), (12, 0), (76, 0))
    C.chaves("incL", (1, None), (4, -6), (8, -26), (10, -12), (12, 6), (13.2, 0), (17, -28), (19.5, -52), (76, -52))
    C["pernaL"], C["pernaR"] = C.curva((1, 0), (17.5, 0), (21.5, 1), (76, 1))[:, None], C.curva((1, 0), (19.5, 0), (24, 1), (76, 1))[:, None]
    C.chaves("torL", (1, (.105, -.660, .150)), (18, (.105, -.660, .150)), (22, (.112, -.735, .130)), (24.5, (.115, -.765, .115)), (30, (.125, -.735, .100)), (34, (.135, -.705, .060)), (40, (.150, -.692, .042)), (76, (.150, -.692, .042)))
    C.chaves("rpeL", (1, (52, 0, 8)), (18, (52, 0, 8)), (22, (74, 0, 6)), (24.5, (92, 0, 4)), (30, (128, 0, 8)), (40, (163, -36, -33)), (76, (163, -36, -33)))
    C.chaves("jdL", (1, (.10, -1, 0)), (20, (.10, -1, -.1)), (25, (.10, -.75, -.65)), (31, (.35, -.25, -.90)), (40, (.80, -.15, -.45)), (76, (.80, -.15, -.45)))
    C.chaves("torR", (1, (-.095, -.900, .140)), (20, (-.095, -.900, .140)), (24.5, (-.110, -.900, .200)), (29, (-.120, -.800, .150)), (32, (-.150, -.745, .090)), (35, (-.215, -.785, .060)), (40, (-.290, -.830, .042)), (76, (-.290, -.830, .042)))
    C.chaves("rpeR", (1, (48, 0, -14)), (20, (48, 0, -14)), (24.5, (80, 0, -10)), (29, (118, 0, -10)), (32, (138, 6, -8)), (35, (160, 26, 12)), (40, (188, 57, 42)), (76, (188, 57, 42)))
    C.chaves("jdR", (1, (-.12, -1, 0)), (20, (-.12, -1, -.1)), (25, (-.15, -.80, -.55)), (30, (-.30, -.30, -.90)), (34, (-.75, -.40, -.45)), (38, (-.92, -.38, -.08)), (76, (-.92, -.38, -.08)))
    c.assentar(C, CORPO, 21, colar=31)
    G = AR.Solto
    C.solto = {
        "Left": G((1, 6.5), [
            (4, dict(U=(.45, -.45, -.77), dobra=70, roda=15, prona=20)),                                       # a mão abre e o malhete cai
            (8, dict(U=(.62, -.30, -.72), dobra=45, prona=30)),
            (12, dict(U=(.60, -.55, -.58), dobra=38, prona=30)),                                               # braços à procura do equilíbrio
            (16, dict(U=(.62, -.35, -.70), dobra=50, prona=30)),
            (20, dict(U=(.45, -.82, -.35), dobra=42, prona=35, flete=-10)),
            (24, dict(U=(.42, -.88, -.10), dobra=30, prona=45, flete=-25)),
            (28, dict(U=(.58, -.70, .40), dobra=40, prona=30, mao=(.430, -2.040, .075), pal=(0, 0, -1), ded=(.20, -1, .10), vira=5, cot=.055)),
            (31, dict(U=(.65, -.55, .45), dobra=50, prona=20, mao=(.495, -2.115, .042), pal=(0, 0, -1), ded=(.20, -1, .12), vira=5, cot=.055)),
            (34, dict(U=(.75, -.30, .42), dobra=45, mao=(.520, -2.165, .046), cot_em=(.410, -1.910, .088), pal=(0, 0, -1), ded=(.20, -1, .08), vira=5, cot=.055, pulso=.022)),
            (39, dict(U=(.80, -.10, .40), dobra=38, mao=(.540, -2.185, .018), cot_em=(.424, -1.925, .056), pal=(0, 0, -1), ded=(.20, -1, .08), vira=5, pulso=.022)),   # o cotovelo cede e o braço descansa no chão
            (46, dict(U=(.80, -.10, .40), dobra=38, mao=(.542, -2.188, .014), cot_em=(.427, -1.928, .054), pal=(0, 0, -1), ded=(.20, -1, .08), vira=5, pulso=.022)),
            (76, None)]),
        "Right": G((2, 6), [
            (5, dict(U=(-.55, -.40, -.72), dobra=65, roda=0, prona=15)),
            (9, dict(U=(-.66, -.42, -.62), dobra=48, prona=20)),                                               # a funda escapa
            (13, dict(U=(-.66, -.20, -.72), dobra=52, prona=30)),
            (17, dict(U=(-.55, -.65, -.52), dobra=40, prona=35)),
            (21, dict(U=(-.45, -.86, -.24), dobra=34, prona=45, flete=-20)),
            (26, dict(U=(-.46, -.88, .05), dobra=34, mao=(-.300, -1.720, .100), pal=(0, 0, -1), ded=(-.15, -1, .10), vira=5)),
            (29, dict(U=(-.70, -.60, .10), dobra=70, prona=20, mao=(-.390, -1.850, .036), pal=(0, 0, -1), ded=(-.15, -1, .10), vira=5, cot=.060)),
            (31, dict(U=(-.75, -.45, .0), dobra=85, prona=15, mao=(-.430, -1.910, .052), pal=(0, 0, -1), ded=(-.16, -1, .16), vira=5, cot=.055)),
            (34, dict(U=(-.80, -.25, -.20), dobra=90, prona=10, mao=(-.460, -1.955, .042), cot_em=(-.325, -1.735, .090), pal=(0, 0, -1), ded=(-.17, -1, .13), vira=5, cot=.055, pulso=.022)),
            (39, dict(U=(-.80, -.05, -.40), dobra=88, prona=10, mao=(-.470, -1.975, .038), cot_em=(-.325, -1.748, .058), pal=(0, 0, -1), ded=(-.17, -1, .13), vira=5, pulso=.022)),
            (46, dict(U=(-.80, -.05, -.40), dobra=88, prona=10, mao=(-.472, -1.978, .038), cot_em=(-.327, -1.750, .055), pal=(0, 0, -1), ded=(-.17, -1, .13), vira=5, pulso=.022)),
            (76, None)])}
    posturas(C, (1, None), (3.4, ABERTA), (20, ABERTA), (25, PLANA), (36, PLANA), (48, MOLE), (76, MOLE))
    C["mao_deR"] = np.tile(np.array(SOLTA, float), (T, 1))
    C.chaves("mao_deR", (1, SOLTA), (12, ABERTA), (19, ABERTA), (24, PLANA), (35, PLANA), (46, MOLE), (76, MOLE))
    C["mao_pesoR"] = C.curva((1, 0), (8, 0), (11, 1), (T, 1))[:, None]
    C["livreR"] = C.curva((1, 0), (8, 0), (11, 1), (T, 1))[:, None]
    C.funda, C.rola, C.capuz = funda_da_queda, pedra_rola, capuz_cai
    M, rel = acao(c, C, dict(Right=dict(largo="R")), entra=2, entra_panos=1, sai=-1, chao=.045, chao_pano=22, quieto=64, tetos=TETO | {"sec_capa_T1": 55, "sec_capa_T2": 45}, pisos={"sec_capa_T1": -50, "sec_capa_E1": 0, "sec_capa_T2": -50, "sec_capa_E2": -40})
    fecha(c, M, rel, entra=2)
    pousa_capa(c, M)
    deita_capuz(c, M)
    print("   bolsa escorre (graus acima da horizontal, mm dentro):", c.escorre(M, "sec_bolsa", "bolsa", ["camisa_fralda", "camisa_corpo", "calca_E", "calca_D", "cinto"], de=20, quieto=60, junto=.07, chao=.010))
    return M, rel


ABRE_E, ABRE_D, BATE = 4, 9, 20                                                  # quadros: a esquerda larga o malhete, a direita a dedeira, a pedra sai a rolar


OSSOS_CAPA = (("sec_capa_T1", P + "Spine2", 27, 38), ("sec_capa_E1", P + "Spine2", 28, 42), ("sec_capa_T2", "sec_capa_T1", 28, 41), ("sec_capa_E2", "sec_capa_E1", 29, 44))


def _relevo(m, M, t, passo=.012):
    """Altura do corpo deitado visto de cima (m), alisada como pano por cima: função (x, y) -> z."""
    from mathutils.bvhtree import BVHTree
    F = m.tris(*[p for p in ("calca_E", "calca_D", "faixa_E", "faixa_D", "camisa_fralda", "camisa_corpo", "cinto", "faca", "sapato_E", "sapato_D") if p in m.peca])
    V = m.pele(M, t)
    u = np.unique(F)
    mapa = np.zeros(len(V), int)
    mapa[u] = np.arange(len(u))
    arv = BVHTree.FromPolygons(V[u].tolist(), mapa[F].tolist())
    a, b = V[u].min(0) - .30, V[u].max(0) + .30
    x, y = np.arange(a[0], b[0], passo), np.arange(a[1], b[1], passo)
    Z = np.zeros((len(x), len(y)))
    for i, xi in enumerate(x):
        for j, yj in enumerate(y):
            h = arv.ray_cast((xi, yj, 2.0), (0, 0, -1))
            Z[i, j] = max(h[0][2], 0) if h[0] is not None else 0
    from scipy.ndimage import grey_dilation, map_coordinates
    Z = grey_dilation(Z, 3)
    return lambda p: map_coordinates(Z, [(p[:, 0] - x[0]) / passo, (p[:, 1] - y[0]) / passo], order=1, mode="nearest")


def _rv(v):
    g = np.linalg.norm(v)
    return A.eixo_ang(v / max(g, 1e-9), np.degrees(g)) if g > 1e-9 else np.eye(3)


def pousa_capa(c, M, fim=60):
    """A capa cai por cima dele: a pose em que fica mais baixa sobre o corpo e o chão, sem entrar em nada nem esticar, e o caminho até lá."""
    from scipy.optimize import least_squares
    t, cab = fim - 1, c.m.cab
    um = lambda B, p: p @ B[:3, :3].T + B[:3, 3]  # noqa: E731
    loc = {o: np.linalg.inv(M[p][t]) @ M[o][t] for o, p, *_ in OSSOS_CAPA}
    nomes = [o for o, *_ in OSSOS_CAPA]
    dados, sob = [], []
    for m, k in ((c.m, 3), (c.leve, 1)):
        F = m.tris("capa")
        ed = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
        v = np.unique(F)
        mapa = np.zeros(len(m.V), int)
        mapa[v] = np.arange(len(v))
        W = m.W[v]
        io = [m.ossos.index(o) for o in nomes]
        solto = W[:, io].sum(1)
        fixo = sum(W[:, j, None] * um(M[o][t], m.V[v]) for j, o in enumerate(m.ossos) if o not in nomes and W[:, j].max() > 0)
        e = mapa[ed][solto[mapa[ed]].max(1) > .05][::k]
        dados.append((m.V[v], W[:, io], fixo, e, np.linalg.norm(m.V[v][e[:, 0]] - m.V[v][e[:, 1]], axis=1), _relevo(m, M, t), solto > .10, mapa[F][solto[mapa[F]].min(1) > .10]))
        X = fixo + sum(W[:, i, None] * um(M[o][t], m.V[v]) for i, o in enumerate(nomes))
        sob.append(X[:, 2] - dados[-1][5](X[:, :2]) < -.05)                       # já está por baixo dele (a frente da capa no peito): só não entra no chão

    def ossos(x):
        N = {}
        for i, (o, p, *_) in enumerate(OSSOS_CAPA):
            r, d = x[6 * i:6 * i + 3], x[6 * i + 3:6 * i + 6]
            B = _rv(r) @ loc[o][:3, :3]
            k = cab[o]
            L = np.eye(4)
            L[:3, :3], L[:3, 3] = B, loc[o][:3, :3] @ k + loc[o][:3, 3] + d - B @ k
            N[o] = (N[p] if p in N else M[p][t]) @ L
        return N

    def custo(x, inteiro=False):
        N, r = ossos(x), []
        for (V, W, fixo, e, L0, z, s, fa), b in zip(dados, sob):
            X = fixo + sum(W[:, i, None] * um(N[o], V) for i, o in enumerate(nomes))
            f = np.where(b, np.minimum(X[:, 2] - .005, 0), X[:, 2] - z(X[:, :2]) - .010)
            n = math.sqrt(s.sum())
            nz = np.cross(X[fa[:, 1]] - X[fa[:, 0]], X[fa[:, 2]] - X[fa[:, 0]])
            nz = (nz[:, 2] / np.maximum(np.linalg.norm(nz, axis=1), 1e-9)) * ~b[fa].any(1)
            est = np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1) / L0 - 1
            if inteiro:
                print("   capa pousada: sobra acima do corpo %.0f mm (média), entra %.0f mm (pior), %d pontos dentro mais de 5 mm, estica %.0f%%" % (1000 * np.maximum(f, 0)[s].mean(), -1000 * f[s].min(), (f[s] < -.012).sum(), 100 * np.quantile(est, .98)))
            r += [np.minimum(f, 0)[s] * 110 / n, np.maximum(f, 0)[s] * 12 / n, np.maximum(abs(est) - .05, 0) * 5 / math.sqrt(len(e)), np.minimum(nz - .1, 0) * 5 / math.sqrt(len(fa))]
        r.append(np.concatenate([(x[6 * i:6 * i + 3] - x0[6 * i:6 * i + 3]) * .06 for i in range(4)] + [x[6 * i + 3:6 * i + 6] * 3.0 for i in range(4)]))
        return np.concatenate(r)
    melhor = None
    for giros in (((-20, 4, 22), (-30, -52, 42), (-36, -12, -14), (35, 15, 21)), ((-10, 0, 10), (-10, -20, 50), (-30, 0, -10), (10, 10, 10)), ((-7, 0, 0), (0, 0, 69), (-7, 0, 0), (0, 0, 0))):
        x0 = np.zeros(24)                                                          # a aba da esquerda abre como um livro para o lado dela
        x0.reshape(4, 6)[:, :3] = np.radians(giros)
        s = least_squares(custo, x0, diff_step=2e-3, max_nfev=60)
        print("   partida: custo %.4f" % s.cost)
        if melhor is None or s.cost < melhor.cost:
            melhor = s
    custo(melhor.x, True)
    N = ossos(melhor.x)
    print("   giros da capa (graus):", {o: np.degrees(melhor.x[6 * i:6 * i + 3]).round().tolist() for i, o in enumerate(nomes)}, "custo %.4f" % melhor.cost)
    T = len(M[P + "Hips"])
    q = np.arange(1, T + 1.0)
    ant = {o: np.linalg.inv(M[p]) @ M[o] for o, p, *_ in OSSOS_CAPA}
    for o, p, a, b in OSSOS_CAPA:
        w = suave(a, b, q)
        L1 = np.linalg.inv(N[p] if p in N else M[p][t]) @ N[o]
        R_ = A.slerp(ant[o][:, :3, :3], np.broadcast_to(L1[:3, :3], (T, 3, 3)), w)
        k = cab[o]
        d = A.apl(ant[o], k)[:, 0] * (1 - w[:, None]) + (L1[:3, :3] @ k + L1[:3, 3]) * w[:, None]
        M[o] = M[p] @ A.afim(R_, d - vez(R_, np.broadcast_to(k, (T, 3))))


def funda_da_queda(c, M, H, E):
    T = len(H)
    q = np.arange(1, T + 1.0)
    P0, N0 = lacos(H, E)
    W = np.zeros((T, 6))
    W[:, 0], W[:, 5] = q < ABRE_D, q < ABRE_D
    W[q < ABRE_E] = 1
    Q = corda(c, M, H, W, P0, chao=0., ar=1.0, solta=ABRE_D, larga=ABRE_D, vazia=BATE)
    Q[q < ABRE_E] = P0[q < ABRE_E]
    p = suave(34, 46, q)[:, None, None]                                            # no chão, a lã acama e para
    Q = Q * (1 - p) + Q[45:46] * p
    N = normais(Q, N0[0], (q < ABRE_E) * 1.0, N0)
    frouxa = suave(ABRE_E, ABRE_E + 4, q)
    Q = amolece(Q, frouxa)
    Q[:, 4:] += suave(17, 23, q)[:, None, None] * NO_CHAO                          # as duas cordas não se espelham: a de largar cruza por cima da outra
    return Q, N, frouxa


NO_CHAO = np.array([(-.055, .012, .004), (-.140, .045, .005)])                    # quanto a dobra e a ponta da corda de largar caem para o lado da outra (m)




def pedra_rola(M, k):
    """Bate no chão, sai do malhete, rola uns 25 cm e para."""
    T, i = len(M["sec_pedra"]), BATE - 1
    X = A.apl(M["sec_pedra"], k)[:, 0]
    d = A.nrm(A.nrm((X[i] - X[i - 3]) * [1, 1, 0]) + [-1.2, .9, 0])                # o malhete fica, ela foge para o lado livre
    u = np.clip((np.arange(T) - i) / 11, 0, 1)
    s = .30 * (1 - (1 - u) ** 2)
    raio = .024
    p = X[i] * [1, 1, 0] + d * s[:, None] + [0, 0, raio]
    p[:, 2] += (X[i][2] - raio) * (1 - np.minimum(u * 5, 1)) + .018 * np.sin(np.pi * np.clip(u * 3, 0, 1))
    R = A.eixo_ang(np.cross([0, 0, 1.], d), A.deg(s / raio)) @ M["sec_pedra"][i, :3, :3]
    N = A.afim(R, p - vez(R, np.broadcast_to(k, (T, 3))))
    M["sec_pedra"][i:] = N[i:]


def capuz_cai(c, M):
    """A barra pisada puxa: do 17 ao 22 o capuz vai para trás; a cabeça que cai para a frente acaba de o deixar nas costas."""
    T = len(M[P + "Head"])
    q, k = np.arange(1, T + 1.0), c.m.cab["sec_capuz"]
    w = suave(17, 21, q)
    g = np.interp(q, [17, 19, 21, 23, 26, 30, 33, 36, 76], [0, 26, 80, 128, 118, 108, 122, 128, 128])
    g = A.gauss(g, .8)
    e = 1 + .08 * np.exp(-((q - 19.5) / 1.6) ** 2)
    H, N = M[P + "Head"], M[P + "Spine2"]
    p = A.apl(M[P + "Neck"], k)[:, 0]
    R = A.slerp(H[:, :3, :3], N[:, :3, :3], w) @ A.eixo_ang((1, 0, 0), -g) * e[:, None, None]
    p = A.apl(H, k)[:, 0] * (1 - w[:, None]) + p * w[:, None]
    M["sec_capuz"] = A.afim(R, p - vez(R, np.broadcast_to(k, (T, 3))))


# o capuz vazio deitado nas costas, em relação a Spine2: giro (graus, vetor), escala nos eixos do osso (o terceiro é a altura do saco) e onde fica o pivô
CAPUZ_GIRO, CAPUZ_ESCALA, CAPUZ_PIVO = (-144.17, -16.35, -8.09), (.761, .555, .140), (-.004, .025, 1.393)


def deita_capuz(c, M, de=30.5, ate=46.5):
    """Depois da capa pousada: vazio, o capuz perde a altura e deita nas costas, abaixo da correia. Do `ate` em diante só segue o peito, que já está parado."""
    O, T = "sec_capuz", len(M["sec_capuz"])
    q, k, L = np.arange(1, T + 1.0), c.m.cab[O], c.m.rest[O][:3, :3]
    w = suave(de, ate, q)
    w = w + .05 * np.sin(np.pi * np.clip(w, 0, 1)) * (w > .5)
    S = M[P + "Spine2"]
    a = np.radians(np.array(CAPUZ_GIRO))
    G = S[:, :3, :3] @ A.eixo_ang(a / np.linalg.norm(a), np.degrees(np.linalg.norm(a)))
    J = M[O][:, :3, :3] @ L
    e0 = np.linalg.norm(J, axis=1)
    R0 = J / e0[:, None, :] @ L.T
    e = np.exp(np.log(e0) * (1 - w[:, None]) + np.log(np.array(CAPUZ_ESCALA)) * w[:, None])
    p = A.apl(M[O], k)[:, 0] * (1 - w[:, None]) + A.apl(S, np.array(CAPUZ_PIVO))[:, 0] * w[:, None]
    R = A.slerp(R0, G, w) @ (L * e[:, None, :]) @ L.T
    M[O] = A.afim(R, p - vez(R, np.broadcast_to(k, (T, 3))))


def alertar(c):
    """Avistou-o: a cabeça vira de estalo e o corpo encolhe; larga a pedra da mão, agacha, aponta-o com a esquerda e ergue a funda na direita, com a pedra a pender."""
    T = 37
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1.0)
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C.chaves("quadril", (1, None), (4.6, (-.006, .045, .004)), (8, (-.016, .060, -.060)), (12.5, (-.012, .030, -.120)), (22.5, (-.012, .028, -.117)), (29, (-.004, .005, -.060)), (35, None), (T, None))
    C.chaves("quadril_r", (1, None), (4.6, (-4, 0, -4)), (8.5, (0, 0, -23)), (12.5, (3, 0, -30)), (22.5, (3, 0, -30)), (30, (0, 0, -8)), (36, None), (T, None))
    tronco(C, (1, 0, 0, 0), (4.6, -14, 0, -2), (8.5, -8, -2, -1), (12.5, -1, -3, -2), (22.5, -1, -3, -2), (30, -1, 0, 0), (36, 0, 0, 0), (T, 0, 0, 0))
    olhar(C, (1, 0, 0, 0), (4.4, 8, 0, -3), (8.5, 4, 2, 17), (12.5, -4, 3, 25), (22.5, -4, 3, 25), (30, 0, 0, 5), (36, 0, 0, 0), (T, 0, 0, 0))
    C.chaves("ombL", (1, None), (4.4, (0, -9, -4)), (8, (0, -2, -7)), (12.5, (0, 2, -9)), (22.5, (0, 2, -9)), (31, None), (T, None))
    C.chaves("ombR", (1, None), (4.4, (0, 12, 0)), (8, (0, 12, -2)), (12.5, (0, 14, -4)), (22.5, (0, 14, -4)), (31, None), (T, None))
    C.chaves("peR", (1, None), (4, None), (8.5, (xr - .050, yr + .210)), (24, (xr - .050, yr + .210)), (30, None), (T, None))
    C.chaves("altR", (1, 0), (4, 0), (6.2, .055), (8.5, 0), (24, 0), (27, .038), (30, 0), (T, 0))
    C.chaves("incR", (1, None), (4, -16), (6.2, -10), (8.6, -16), (12, -14), (23, -14), (26.5, -20), (30, None), (T, None))
    C.chaves("incL", (1, None), (4.5, -16), (9, -2), (24, -2), (33, None), (T, None))
    C.chaves("girR", (1, None), (8.5, 34), (24, 34), (30, None), (T, None))
    C["segue"] = C.curva((1, 1), (3, 0), (28, 0), (36, 1), (T, 1))[:, None]
    esquerda(C, (1, None), (4.4, (135, -390, 1060), (-.35, -.90, .25), (-.20, .10, .97)), (8.5, (120, -555, 1110), (-.10, -.99, .10), (-.70, .05, .30)), (12.4, (112, -700, 1130), (-.06, -.99, .10), (-.75, .05, -.65)), (13.6, (112, -694, 1128), (-.06, -.99, .10), (-.75, .05, -.65)), (22.5, (112, -694, 1126), (-.06, -.99, .10), (-.75, .05, -.65)),
             (27, (115, -560, 960), (-.30, -.95, .0), (-.35, .05, .93)), (31.5, (120, -470, 900), (-.45, -.87, .12), (-.02, .15, .98)), (36, None), (T, None))
    posturas(C, (1, None), (4.2, ABERTA), (8.5, APONTA), (23.5, APONTA), (27, ABERTA), (30, ABERTA), (32, None), (T, None))
    punho(c, C, (1, None), (4.4, (-345, -230, 1080), (-.10, -.25, -.96), (-.10, -.98, .20)), (8.5, (-430, -10, 1360), (-.80, .20, -.55), (-.35, -.20, .90)), (12.4, (-375, 60, 1590), (-.93, .30, -.10), (-.05, -.15, .98)), (22.5, (-375, 55, 1585), (-.93, .30, -.10), (-.05, -.15, .98)),
          (27.5, (-425, -120, 1290), (-.86, .05, -.50), (-.40, -.55, .72)), (31.5, (-330, -240, 1080), (-.05, -.25, -.97), (-.10, -.98, .15)), (36, None), (T, None))
    C["topo"] = C.curva((1, 0), (6, 0), (11, 1), (23, 1), (29, 0), (T, 0))[:, None]
    C.funda = funda_do_alerta
    r = acao(c, C, GIRA, entra=2, sai=5, sai_panos=8)
    return fecha(c, *r, sai=8, entra=2)


def funda_do_alerta(c, M, H, E):
    T = len(H)
    q = np.arange(1, T + 1.0)
    P0, N0 = lacos(H, E)
    a = np.radians(-60 + 24 * (q - 10))                                            # erguida, a pedra já roda curto, por fora do braço
    e = A.nrm(np.array([-.27, .05, -.95]))
    u = A.nrm(np.cross(e, [0, 1., 0]))
    D = A.nrm(e + .17 * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * np.cross(u, e)))
    P1, _ = lacos(H, H + D * CHEIO)
    w = np.maximum(1 - suave(2.5, 4.5, q), suave(26, 31.5, q))
    r = suave(5, 11, q) * (1 - suave(23, 27, q))
    W = np.tile(np.maximum(w, .9 * r)[:, None], (1, 6))
    W[:, [0, 5]] = 1
    alvo = np.where((r > w)[:, None, None], P1, P0)
    alvo[:, [0, 5]] = P0[:, [0, 5]]
    Q = corda(c, M, H, W, alvo, chao=0., ar=2.2)
    f = w > .999
    Q[f] = P0[f]
    return Q, normais(Q, N0[0], w, N0)


CAPA = ["capa"]
TETO = {"sec_capa_T1": 40, "sec_capa_E1": 50, "sec_capa_T2": 30, "sec_capa_E2": 30}
PERNAS = ["calca_E", "calca_D", "faixa_E", "faixa_D", "camisa_fralda"]


def grupos():
    e = PZ.EIXOS
    return [A.Grupo([A.Painel("sec_capa_T1", e["sec_capa_T1"], 45, w=7.5, z=.42, lado=6, piso=-22), A.Painel("sec_capa_E1", e["sec_capa_E1"], 50, w=7.8, z=.42, lado=6, piso=6)], CAPA, PERNAS, .005, alav=.08),
            A.Grupo([A.Painel("sec_capa_T2", e["sec_capa_T2"], 40, w=8.5, z=.36, lado=6, piso=-14), A.Painel("sec_capa_E2", e["sec_capa_E2"], 40, w=8.5, z=.36, lado=6, piso=-14)], CAPA, PERNAS, .005, alav=.08)]


def _livre(n, T):
    """1 nos quadros em que a mão está fora da corda: a régua não cobra contato."""
    q = np.arange(1, T + 1)
    return {"Left": np.ones(T), "Right": (q > 4) * 1.0 if n == "death" else np.zeros(T)}


def camisa_sob_a_capa(ob, versao, fx):
    """No vinco da frente do ombro esquerdo a camisa espetava a capa com o braço à frente: ali, tapada em repouso, recolhe-se até 21 mm para dentro do braço.
    Só posição: contagem, UV e pesos não mudam."""
    me, eixo = ob.data, ob.data.vertices
    dentro = {i for p in ("camisa_corpo", "manga_E") for f in range(*map(int, fx[p])) for i in me.polygons[f].vertices}
    n = 0
    for i in dentro:
        c = eixo[i].co
        w = float(1 - suave(.030, .068, math.dist((c.x, c.y, c.z), (.200, -.078, 1.207))))
        if w > 0:
            c.y += .017 * w
            c.z += .013 * w
            n += 1
    print("   camisa sob a capa (%s): %d vértices" % (versao, n))


FICHA = A.Ficha(
    slug="afonso-pires", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=PE.RAIO_CORDA, minimo=PZ.MINIMO, pega=pega, prona=.5, parado=PARADO, vel=VEL,
    props=(*FUNDA, "sec_bolsa", "sec_capuz"), montado=montado,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": girar, "hit": apanhar, "death": morrer, "alert": alertar},
    obst={"Head": ("cabeca", "capuz"), "Spine2": ("capa", "camisa_corpo"), "Spine1": ("capa", "camisa_corpo"), "Hips": ("camisa_fralda", "camisa_corpo", "cinto", "chocalho", "calca_E", "calca_D")}, obst_alto={"Spine2": ("camisa_corpo",), "Spine1": ("camisa_corpo",)},
    polegares={"Right": "fecha"},
    r_alto=.050, r_ante=.042, r_mao=.030,
    op={"Right": dict(torce=60, dobra=48, lat=(6, 80), humano=4, liso=12, solto=np.array([30., 14, 60])), "Left": dict(torce=60, dobra=48, lat=(4, 80), humano=4, liso=12, solto=np.array([18., 8, 60]))},
    grupos=grupos, acerto_malha=camisa_sob_a_capa, acerto_depois=lambda ob, versao, fx: PN.aplicar(ob, versao), guarda_antes=True,
    brisa=lambda T: np.c_[onda(T, (1, .4, .1), (3, .3, .4)), onda(T, (1, .4, 0), (2, .3, .2)), np.zeros(T)],
    acerto_idle=lambda c, M: fecha(c, M, ciclo=True),
    sem_mao=_livre,
    quadro={"attack": (2.9, (-.12, -.30, 1.12)), "alert": (2.5, (0, -.25, .92)), "death": (3.6, (0, -.90, .45))},
    poses_rig=[("idle-loop", 1), ("walk-loop", 5), ("run-loop", 5), ("attack", 15), ("attack", 20), ("hit", 6), ("alert", 13), ("death", 76)],
    medir=dict(arma=["funda"], pano=["capa", "capa_beira", "capa_avesso", "capuz_avesso", "fralda_avesso", "camisa_fralda", "forro", "correia", "bolsa"],
               mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               apoios=dict(pe_E=(["sapato_E"], ["LeftFoot", "LeftToeBase"], 1, 13), pe_D=(["sapato_D"], ["RightFoot", "RightToeBase"], 1, 13)),
               corpo_todo=["cabeca", "cabelo", "mao_E", "mao_D", "punho_E", "punho_D", "manga_E", "manga_D", "camisa_corpo", "camisa_fralda", "capa", "capuz", "cinto", "calca_E", "calca_D", "faixa_E", "faixa_D", "sapato_E", "sapato_D"],
               pares={"braco_capa": (["mao_E", "mao_D", "punho_E", "punho_D"], ["capa", "camisa_corpo"]), "camisa_capa": (["camisa_corpo", "manga_E", "camisa_fralda"], ["capa"]), "funda_corpo": (["funda"], ["camisa_corpo", "capa", "calca_E", "calca_D", "cabeca", "capuz"]), "bolsa_corpo": (["bolsa"], ["capa", "calca_E"])},
               cobre={"perna_capa": (PERNAS, CAPA, .95)}))


if __name__ == "__main__":
    A.principal(FICHA, sys.argv[1:])
