"""Ações do Cavaleiro da Morte com as duas mãos na haste (machado e lança).

Aqui manda a arma: as chaves dizem onde está a mão direita, para onde aponta a haste e para onde vai o gume; os dois braços
resolvem-se em cada quadro, por isso as mãos nunca largam a haste. Direita na origem; esquerda ENTRE metros mais abaixo, os dois polegares para a ponta."""
import math

import numpy as np
from scipy.optimize import least_squares

import mexer as X
from mexer import A, Acao, Curva, braco_ik, cotovelo_de, dobra_de, giro, mao_de, mat, parcial, punho_de, quadro, quat, unit

ENTRE = .49
PALMA = {"Right": X.PEGA, "Left": X.PEGA * (-1, 1, 1)}                 # meio da pega, da cabeça da mão, em descanso


def mao_direita(W):
    """Giro da mão direita com a arma W (colunas: normal da chapa, gume, haste), pelo encaixe do machado."""
    return W @ X.encaixe("machado")[1].T


def mao_esquerda(W, g, inc):
    """Mão esquerda fechada na haste: g = volta em torno dela; inc = quanto a haste cruza a palma em diagonal."""
    d = W[:, 2]
    ded = giro(d, g) @ W[:, 0]
    H = np.stack([ded, -d, np.cross(ded, -d)], 1)
    return giro(H[:, 2], inc) @ H


def armada(haste, gume):
    """W da arma: haste para um lado, gume para o outro."""
    z, y = unit(haste), np.asarray(gume, float)
    y = unit(y - z * (z @ y))
    return np.stack([np.cross(y, z), y, z], 1)


def _braco(l, ombro, pega, H, polo):
    """(Ra, Rf, cotovelo, falta, (torção, dobra, desvio))."""
    Ra, Rf, j, t, falta = braco_ik(l, ombro, pega - H @ PALMA[l], polo)
    t, b, e = punho_de(l, Rf, H)
    return Ra, Rf, j, falta, (t + 360 if t < -100 else t, b, e)


def _resto(l, Ra, Rf, falta, m):
    """Parcelas do custo de um braço."""
    r = [max(0, falta) * 300]
    for v, (a, z), c, s in zip(m, (X.LIM["tor"], X.LIM["dobra"], X.LIM["desvio"]), (65, 0, 8), (180, 64, 50)):
        r += [(max(0, a - v) + max(0, v - z)) * .3, (v - c) / s]
    c = dobra_de(l, Ra, Rf)
    return r + [max(0, 24 - c) / 6, max(0, c - 128) / 6]


def _corpo(p):
    """Função: distância (negativa por dentro) de um ponto ao corpo da pose, sem braços, pano nem crina."""
    import medir
    import bpy  # noqa: F401
    from mathutils import Vector
    V, F, _, z = medir.malha()
    t, _ = medir._arvore(p, ("maoD", "maoE", "antebracoD", "antebracoE", "bracoD", "bracoE", "manta", "crina", "topete"))
    seg = [(p.p[a], p.p[b], r) for a, b, r in (("Hips", "Spine2", .13), ("Spine2", "Neck", .14), ("Neck", "Head", .10), ("LeftUpLeg", "LeftLeg", .09), ("RightUpLeg", "RightLeg", .09),
                                              ("LeftLeg", "LeftFoot", .06), ("RightLeg", "RightFoot", .06), ("Hips", "LeftUpLeg", .10), ("Hips", "RightUpLeg", .10))]

    def dentro(x):                                                    # as normais das abas soltas enganam: confirma-se pelos ossos
        for a, b, r in seg:
            k = np.clip((x - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            if np.linalg.norm(x - a - k * (b - a)) < r:
                return True
        return False

    def dist(x):
        r = t.find_nearest(Vector(x), .5)
        if r[0] is None:
            return .5
        v = Vector(x) - r[0]
        return -v.length if v @ r[1] < 0 and dentro(x) else v.length
    return dist


# pontos da haste e das cabeças das armas que não podem entrar no corpo, contados da mão direita: (ao longo, para o gume, raio)
BRACO = ((0, .065), (.3, .072), (.6, .068), (.85, .070), (1, .084))                # antebraço, do cotovelo à pega: (onde, raio)
_haste = [(x, 0, .025) for x in (-.64, -.56, -.48, -.40, -.32, -.24, -.16, .12, .22)]
PONTOS = dict(machado=[*_haste, (.40, .15, .05), (.55, .22, .05), (.62, -.10, .04), (.75, .18, .04), (.62, 0, .05)],
              lanca=[*_haste, (-1.17, 0, .03), (-1.05, 0, .03), (-.93, 0, .025), (-.80, 0, .025), (-.72, 0, .025), (.35, 0, .06), (.45, 0, .06), (.62, 0, .05), (.80, 0, .07), (1.0, 0, .05), (1.22, 0, .02)])


class Acao2(Acao):
    """Canais a mais: pega2 (mão direita, mundo), arma2 (giro da arma), polo2_D e polo2_E (cotovelos, nos eixos do peito), volta2 (volta e
    inclinação da mão esquerda), larga_E e larga_D (0 = na haste; 1 = o braço segue os canais de uma mão; só a queda os usa)."""

    armas = ("machado", "lanca")
    sem_arma = False
    pousa = 1e9                                                        # a partir deste quadro o corpo está deitado e a arma já não se corrige

    def __init__(s, *x, **k):
        super().__init__(*x, **k)
        s._corpos, s.contas, s.remendos = {}, [], []

    def _bracos(s, p, q):
        if s.sem_arma:
            return
        larga = {l: float(s.v("larga_" + L, q)[0]) if "larga_" + L in s.c else 0. for l, L in X.LADOS_E}
        if max(larga.values()) > 0:
            super()._bracos(p, q)
        if min(larga.values()) >= 1:
            p.palma = None
            return
        W, pega = mat(s.v("arma2", q)), s.v("pega2", q)
        g, inc = s.v("volta2", q)
        T = p.R["Spine2"]
        p.palma = {}
        for l, L, H, x in (("Right", "D", mao_direita(W), pega), ("Left", "E", mao_esquerda(W, g, inc), pega - W[:, 2] * ENTRE)):
            Ra, Rf, _, falta, m = _braco(l, p.p[l + "Arm"], x, H, T @ s.v("polo2_" + L, q))
            p.palma[l] = max(0, falta)
            meia = giro((1, 0, 0), -m[0] * .5)
            N = {l + "Arm": p.R[l + "Shoulder"].T @ Ra, l + "ForeArm": cotovelo_de(l, dobra_de(l, Ra, Rf)) @ meia, l + "Hand": meia.T @ mao_de(l, np.eye(3), *m)}
            for n, M in N.items():
                w = larga[l]
                p.L[n] = M @ parcial(M.T @ p.L[n], w) if w else M

    def arma(s, chaves):
        """chaves: [(quadro, dict(pega, haste, gume, cotD, cotE[, solto, fio, anda])[, modo])]: tudo no mundo. solto = quanto a haste pode ceder (graus / 10),
        fio = peso do gume, anda = quanto a pega pode ceder (m)."""
        CAN = ("pega2", "arma2", "polo2_D", "polo2_E", "volta2")
        C = {k: [] for k in CAN}
        ant = None
        T = s.n - 1 if s.ciclo else None
        for q, d, *m in chaves:
            if "canais" in d:
                v = {k: C[k][-1][1] for k in CAN if C[k]} | d["canais"]
                ant = v["_x"] if "_x" in v else ant
            else:
                v, c = resolve(s.corpo(q), d, ant, d.get("armas", s.armas))
                ant = v["_x"]
                s.contas.append(("2", q, c))
            for k in C:
                x = np.asarray(v[k], float)
                if k == "arma2" and C[k] and x @ C[k][-1][1] < 0:
                    x = -x
                C[k].append((q, x, *m))
        if s.ciclo and C["arma2"][0][1] @ C["arma2"][-1][1] < 0:
            raise ValueError(s.nome + ": a arma dá a volta ao quaternião")
        for k, K in C.items():
            s.c[k] = Curva(K, T)
        s.limpa(C, T)
        return s

    def corpo(s, q):
        """A pose do corpo no quadro q, sem precisar da arma."""
        if q not in s._corpos:
            s.sem_arma = True
            p = s.pose(q)
            s.sem_arma = False
            s._corpos[q] = (p, _corpo(p))
        return s._corpos[q]

    def limpa(s, C, T, vezes=18):
        """Entre as chaves, onde a arma toca no corpo ou um braço passa do limite, põe uma chave corrigida."""
        pts = np.array(sorted({x for w in s.armas for x in PONTOS[w]}))
        for _ in range(vezes):
            pior = (0, None)
            K = [k[0] for k in C["pega2"]]
            for q in np.arange(1, min(s.n, s.pousa) + .1, .5):
                if min(abs(q - x) for x in K) < .38:
                    continue
                p, dist = s.corpo(q)
                solta = "larga_E" in s.c and s.v("larga_E", q)[0] > .02
                W, P = mat(s.v("arma2", q)), s.v("pega2", q)
                m = max(.014 + ra - dist(y) for (a, b, ra), y in zip(pts, P + pts[:, :1] * W[:, 2] + pts[:, 1:2] * W[:, 1])) / .01
                if min(P[2], (P - W[:, 2] * .64)[2], (P + W[:, 2] * .9)[2]) < .015:
                    m = max(m, 2)
                g, inc = s.v("volta2", q)
                for l, L, H, x in (("Right", "D", mao_direita(W), P), ("Left", "E", mao_esquerda(W, g, inc), P - W[:, 2] * ENTRE))[:1 if solta else 2]:
                    Ra, Rf, c, falta, a = _braco(l, p.p[l + "Arm"], x, H, p.R["Spine2"] @ s.v("polo2_" + L, q))
                    m = max(m, *[(ra - .006 - dist(c * (1 - k) + x * k)) / .01 for k, ra in BRACO], falta / .002, (13 - dobra_de(l, Ra, Rf)) / 4, *[max(u - v, v - z) / 4 - .5 for v, (u, z) in zip(a, (X.LIM["tor"], X.LIM["dobra"], X.LIM["desvio"]))])
                if m > pior[0]:
                    pior = (m, q)
            if pior[1] is None:
                break
            q = pior[1]
            W, T2 = mat(s.v("arma2", q)), s.corpo(q)[0].R["Spine2"]
            g, inc = s.v("volta2", q)
            v, c = resolve(s.corpo(q), dict(pega=s.v("pega2", q), haste=W[:, 2], gume=W[:, 1], cotD=T2 @ s.v("polo2_D", q), cotE=T2 @ s.v("polo2_E", q), solto=1., anda=.06, so="Right" if "larga_E" in s.c and s.v("larga_E", q)[0] > .02 else None), np.r_[np.zeros(5), g / 10, inc / 10, np.zeros(3)], s.armas)
            s.remendos.append((float(q), round(float(pior[0]), 1), round(float(c["custo"]), 2)))
            i = sum(x < q for x in K)
            for k in C:
                x = np.asarray(v[k], float)
                if k == "arma2" and x @ C[k][i - 1][1] < 0:
                    x = -x
                C[k].insert(i, (q, x))
                s.c[k] = Curva(C[k], T)


def resolve(corpo, d, ant=None, armas=("machado", "lanca")):
    """corpo = (pose, distância). Acha a volta das mãos e dos cotovelos (e cede um pouco na haste) para os dois braços ficarem naturais. Devolve (canais, conta)."""
    p, dist = corpo
    pega, z, fio = np.asarray(d["pega"], float), unit(d["haste"]), np.asarray(d["gume"], float)
    W0 = armada(z, fio)
    ch = {"Right": unit(d["cotD"]), "Left": unit(d.get("cotE", COTE))}
    solto, anda, pf = d.get("solto", 1.5), d.get("anda", .05), d.get("fio", 1.)
    om = {l: p.p[l + "Arm"] for l in ch}
    toca, so = [1.], d.get("so")
    livre, chao = d.get("livre", .035), d.get("chao", .0)
    pts = np.array(sorted({x for w in armas for x in PONTOS[w]}))

    def monta(x):
        a, b, r, sd, se, g, inc = x[:7] * 10
        W = giro(W0[:, 0], a) @ giro(W0[:, 1], b) @ W0 @ giro((0, 0, 1), r)
        P = pega + x[7:] * .1
        out = {}
        for l, H, y, sw in (("Right", mao_direita(W), P, sd), ("Left", mao_esquerda(W, g, inc), P - W[:, 2] * ENTRE, se)):
            po = giro(unit(y - om[l]), sw) @ ch[l]
            out[l] = (*_braco(l, om[l], y, H, po), po)
        return W, P, g, inc, out

    def res(x):
        W, P, g, inc, o = monta(x)
        r = [x[0] / solto, x[1] / solto, x[2] * 10 / 28 * pf, x[3] / 3.5, x[4] / 3.5, x[6] * 10 / 9, max(0, abs(x[6] * 10) - 18) / 3, *(x[7:] * .1 / anda)]
        for l in (so,) if so else o:                                   # so = "Right" quando a esquerda já largou
            r += _resto(l, *o[l][:2], *o[l][3:5])
            r.append(max(0, .13 - o[l][2][2]) / .004 if so else 0)           # o braço não pode levantar o corpo do chão
            c, t = o[l][2], P - W[:, 2] * (ENTRE if l == "Left" else 0)
            for a, m in BRACO if toca[0] else ():
                r.append(max(0, m + .008 - dist(c * (1 - a) + t * a)) / .015)
        for (a, b, ra), y in zip(pts, P + pts[:, :1] * W[:, 2] + pts[:, 1:2] * W[:, 1]) if toca[0] else ():
            r += [max(0, livre + ra - dist(y)) / .012, max(0, chao + ra - y[2]) / .01]
        if "tor" in d:                                                 # para o antebraço não rodar para trás e para a frente entre chaves
            r.append((o["Right"][4][0] - d["tor"]) / 12)
        if ant is not None:
            r.append((g - ant[5] * 10) / 70)
        return np.array(r)
    def desce(x0, n):
        def jac(x):
            r0 = res(x)
            return np.stack([(res(x + h) - r0) / .002 for h in np.eye(10) * .002], 1)
        return least_squares(res, x0, jac=jac, method="trf", loss="linear", max_nfev=n)
    ini = []
    for g in range(0, 360, 45) if ant is None else (ant[5] * 10, ant[5] * 10 - 50, ant[5] * 10 + 50):
        for r0 in ((0,) if ant is not None else (0, 40, -40)):
            x0 = np.zeros(10)
            x0[5], x0[2] = g / 10, r0 / 10
            toca[0] = 0.
            r = desce(x0, 25)
            ini.append((r.cost, len(ini), r.x))
    toca[0] = 1.
    m = None
    for _, _, x in sorted(ini)[:2]:                                    # primeiro os braços; depois também o corpo, de vários lados
        for e in np.vstack([np.zeros(3), np.eye(3) * .7, -np.eye(3) * .7]):
            if m is not None and m.cost < .8:
                break
            r = desce(x + np.r_[np.zeros(7), e], 30)
            if m is None or r.cost < m.cost:
                m = r
    W, P, g, inc, o = monta(m.x)
    T = p.R["Spine2"]
    c = dict(custo=m.cost, haste=math.degrees(math.acos(np.clip(W[:, 2] @ z, -1, 1))), gume=math.degrees(math.acos(np.clip(W[:, 1] @ W0[:, 1], -1, 1))), pega=np.linalg.norm(P - pega),
             **{L: (dobra_de(l, *o[l][:2]), *o[l][4], o[l][3]) for l, L in X.LADOS_E}, cotE=o["Left"][2], cotD=o["Right"][2])
    x = m.x.copy()
    return dict(pega2=P, arma2=quat(W), polo2_D=T.T @ o["Right"][5], polo2_E=T.T @ o["Left"][5], volta2=(g, inc), _x=x), c


# ---------------------------------------------------------------- as ações. As pernas e a bacia vêm das de uma mão.
def _an():
    """O módulo das ações de uma mão, seja ele o programa ou importado."""
    import sys
    m = sys.modules.get("__main__")
    return m if m is not None and hasattr(m, "ida_e_volta") else __import__("animar")


BASE = "idle_2h-loop"


def de(nome, novo, bracos=False, **k):
    """Ação de duas mãos com o corpo da de uma mão (e os braços dela, se alguma mão largar a haste); k troca canais."""
    o = _an().acao(nome)
    a = Acao2(novo, o.n, o.ciclo, o.vel)
    a.c = {c: v for c, v in o.c.items() if bracos or c[-3:] != "Arm" and c[-5:] != "Punho"}
    for x in ("assente", "crina_pesada", "placa_foge"):
        if hasattr(o, x):
            setattr(a, x, getattr(o, x))
    a.poe(**k)
    a.base, a.de = BASE, nome
    return a


def golpe(nome, n):
    p = _an().acao(BASE)
    a = Acao2(nome, n)
    for k in p.c:
        a.c[k] = Curva([(1, p.v(k, 1))])
    a.base = BASE
    a.crina_pesada = a.placa_foge = True
    return a


def parada():
    """A arma no quadro 1 do parado, como chave."""
    p = _an().acao(BASE)
    v = {k: p.v(k, 1) for k in ("pega2", "arma2", "polo2_D", "polo2_E", "volta2")}
    return dict(canais=v | dict(_x=np.r_[np.zeros(5), v["volta2"] / 10, np.zeros(3)]))


def fecha(a, **k):
    """Todas as poses e o que balança."""
    import balanco
    p = _an().acao(BASE)
    return balanco.balanca(a.feita(p, **{x: v for x, v in k.items() if x != "solta"}), p, sai=k.get("solta", 12))


def segue(a, f=.7, atraso=1., pega=(0, 0, 0), haste=(0, 0, 0), q0=None):
    """A guarda do parado levada pelo peito: f = quanto da rotação dele a arma acompanha; o resto é inércia. Devolve quadro -> chave."""
    p0 = _an().acao(BASE).pose(1)
    T0, c0 = p0.R["Spine2"], (p0.p["LeftArm"] + p0.p["RightArm"]) / 2

    def chave(q, pega=pega, haste=haste, f=f, **mais):
        qa = q - atraso
        p = a.tronco((qa - 1) % (a.n - 1) + 1 if a.ciclo else max(1, qa))
        R = parcial(p.R["Spine2"] @ T0.T, f)
        c = (p.p["LeftArm"] + p.p["RightArm"]) / 2
        return dict(pega=c + R @ (PEGA0 - c0) + A(*pega), haste=R @ unit(HASTE0) + A(*haste), gume=R @ GUME0, cotD=R @ COTD, cotE=R @ COTE) | mais
    return chave


PEGA0, HASTE0, GUME0 = A(-.27, -.465, 1.42), A(-.72, -.15, .64), A(-.62, -.62, -.48)
COTD, COTE = A(-.80, .25, -.55), A(.85, .20, -.50)


def idle():
    """Arma em guarda à frente do corpo: a mão esquerda à anca, a cabeça da arma acima do ombro direito. O mesmo fôlego do outro parado."""
    import balanco
    a = de("idle-loop", BASE, dedos_E=1.)
    K = []
    for q in (1, 25, 49, 73):
        f = 2 * math.pi * (q - 1) / 96
        K.append((q, dict(pega=PEGA0 + A(.004 * math.cos(f), .005 * math.sin(f), .010 * math.sin(f - .9)), haste=HASTE0 + A(.02 * math.sin(f - 1.2), .03 * math.cos(f), .02 * math.sin(f - 1.2)), gume=GUME0, cotD=COTD, cotE=COTE)))
    a.arma(K)
    return balanco.balanca(a.feita())


def walk():
    import balanco
    a = de("walk-loop", "walk_2h-loop", dedos_E=1.)
    k = segue(a, .6, 1.5, pega=(0, -.03, .01))
    a.arma([(q, k(q)) for q in (2.5, 7, 11.5, 16, 20.5, 25, 29.5, 34)])
    return balanco.balanca(a.feita())


def run():
    import balanco
    a = de("run-loop", "run_2h-loop", dedos_E=1.)
    k = segue(a, .5, 1., pega=(0, -.06, .035), haste=(0, 0, -.10))
    a.arma([(q, k(q)) for q in (1, 4, 7, 10, 13, 16, 19, 22)])
    return balanco.balanca(a.feita())


def hit():
    a = de("hit", "hit_2h", dedos_E=1.)
    k = segue(a, .75, .6, pega=(0, -.045, .015))
    a.arma([(1, parada()), *[(q, k(q)) for q in (3, 5, 7, 9.5, 12)], (16, parada())])
    return fecha(a, entra=1.2, sai=6, solta=8)


def dash():
    """Investida: a arma recolhida contra o corpo, com a cabeça dela para trás do ombro direito."""
    a = de("dash", "dash_2h", dedos_E=1.)
    k = segue(a, .8, .6, pega=(0, -.07, .04), haste=(0, 0, -.24))
    a.arma([(1, parada()), *[(q, k(q)) for q in (3, 5.5, 9, 12, 15, 18, 21)], (25, parada())])
    return fecha(a, entra=2.4, solta=9)


def death():
    """A mesma queda. As duas mãos na haste até ele se endireitar; quando a brasa apaga, a esquerda larga-a, e a arma cai com a direita e fica deitada à frente dele."""
    a = de("death", "death_2h", bracos=True, dedos_E=[(1, 1, "p"), (51.5, 1, "p"), (55, .45), (62, .1, "p"), (91, .1)], larga_E=[(1, 0, "p"), (52.5, 0, "p"), (62, 1, "p"), (91, 1)],
           ombro_D=[(1, _an().acao(BASE).v("ombro_D", 1)), (5, (-8, 6)), (22, (6, -8)), (44, (-6, -2), "p"), (60, (8, 4)), (67.6, (41.3, -17.21), "p"), (91, (41.3, -17.21))], aba_D=[(1, 1, "p"), (60, 1, "p"), (67.6, .1, "p"), (91, .1)])   # o braço da arma fica estendido e a ombreira pousa em vez de o levantar
    a.pousa = 66.5
    k = segue(a, .7, .6, pega=(0, -.05, .02))
    so = dict(so="Right", chao=-.05, livre=.045)
    fim = lambda z=0: dict(canais=dict(pega2=A(-.5787, -.8841, .182 + z), arma2=unit((.68933, .31262, -.65027, .06508)), polo2_D=A(.1113, .4211, .9002)))  # noqa: E731   as cabeças das duas armas pousam e a haste fica segura pela mão caída no chão
    a.arma([(1, parada()), *[(q, k(q)) for q in (4.5, 8, 13, 18)], (23, k(23, haste=(0, -.1, -.1))), (30, k(30)), (44, k(44), "p"), (52, k(52)),
            (57, dict(pega=(-.42, -.64, .82), haste=(-.86, -.28, .34), gume=(-.2, -.7, -.6), cotD=(-.7, .3, -.5)) | so),
            (61, dict(pega=(-.50, -.84, .64), haste=(-.92, -.28, .16), gume=(.1, -.85, -.5), cotD=(-.6, .2, -.4)) | so),
            (64.5, dict(pega=(-.53, -.86, .35), haste=(-.88, -.46, -.02), gume=(.4, -.85, -.3), cotD=(-.3, -.1, -.4), tor=120) | so),
            (67.6, fim(), "c"), (69.6, fim(.012), "p"), (71.6, fim(), "p"), (91, fim())])
    return fecha(a, entra=1.6, sai=0, solta=0)


# ---------------------------------------------------------------- machado
def attack_1():
    """Corte largo, de cima do ombro direito para baixo à esquerda. A anca roda primeiro, o machado vem de trás e leva-o consigo; o pé direito segura-o."""
    an, a = _an(), golpe("attack_1_2h", 34)
    a.armas = ("machado",)
    an.ida_e_volta(a, bacia=[(3.4, (-.025, .04, -.045)), (7.5, (-.055, .09, -.06), "p"), (11.5, (.03, -.07, -.085)), (15, (.07, -.125, -.14), "p"), (19, (.06, -.12, -.13)), (25, (.02, -.05, -.055)), (30, (-.005, .0, -.012))],
                   bgiro=[(3, (-1, 1, -15)), (6.6, (-4, 3, -28), "p"), (10.2, (5, 0, 8)), (13, (9, 2, 28)), (15.5, (10, 3, 34), "p"), (19, (8, 2, 30)), (25, (4, 1, 12)), (30, (0, 0, 0))],
                   coluna=[(3.6, (-3, 4, -8)), (8, (-11, 8, -22), "p"), (11.5, (8, 2, 26)), (14, (16, -2, 44)), (16, (18, -3, 48), "p"), (19.5, (15, -2, 42)), (25, (3, 2, 18)), (30, (-1, 1, 3))],
                   cab=[(5, (-3, 0, 1)), (11.5, (4, 0, 4)), (15.5, (8, 0, 16)), (20, (6, 0, 12)), (28, (0, 0, 2))],
                   ombro_D=[(3.6, (2, 2)), (8.4, (-12, 12), "p"), (11.5, (12, 4)), (15, (20, -5), "p"), (20, (15, -4)), (28, (2, 1))], ombro_E=[(8.4, (14, 4), "p"), (12, (0, 0)), (15.5, (-12, 0), "p"), (21, (-6, 0))])
    a.poe(dedos_E=1.)
    c = dict(solto=1.2, anda=.12)
    a.arma([(1, parada()),
            (3.4, dict(pega=(-.35, -.36, 1.48), haste=(-.74, .16, .65), gume=(-.6, -.7, -.4), cotD=(-.85, .4, -.3), cotE=(.7, -.2, -.7))),
            (6.2, dict(pega=(-.46, -.06, 1.56), haste=(-.50, .68, .54), gume=(-.75, -.6, .1), cotD=(-.8, .5, -.4), cotE=(.4, -.6, -.7))),
            (8.4, dict(pega=(-.46, .0, 1.60), haste=(-.44, .76, .48), gume=(-.8, -.55, .1), cotD=(-.8, .5, -.4), cotE=(.4, -.6, -.7)), "p"),
            (10.2, dict(pega=(-.36, -.56, 1.50), haste=(-.74, -.30, .60), gume=(.0, -.85, -.5), cotD=(-.8, .3, -.5), cotE=(.6, .1, -.8))),
            (11.5, dict(pega=(-.06, -.80, 1.28), haste=(-.44, -.88, .16), gume=(.75, -.4, -.52), cotD=(-.7, .3, -.65), cotE=(.8, .3, -.5), **c), "m"),
            (12.9, dict(pega=(.20, -.82, 1.10), haste=(.20, -.95, -.14), gume=(.85, .2, -.45), cotD=(-.6, .3, -.75), cotE=(.8, .4, -.4), **c)),
            (15.2, dict(pega=(.34, -.76, 1.00), haste=(.50, -.82, -.26), gume=(.7, .6, -.3), cotD=(-.5, .1, -.8), cotE=(.7, .6, -.3), **c), "p"),
            (18.6, dict(pega=(.32, -.77, 1.01), haste=(.46, -.84, -.26), gume=(.7, .6, -.3), cotD=(-.5, .1, -.8), cotE=(.7, .6, -.3), **c)),
            (23, dict(pega=(.10, -.74, 1.14), haste=(-.02, -.98, .08), gume=(.5, -.2, -.8), cotD=(-.7, .2, -.7), cotE=(.8, .4, -.4), **c)),
            (28, dict(pega=(-.19, -.60, 1.36), haste=(-.56, -.52, .60), gume=(-.3, -.6, -.6), cotD=COTD, cotE=COTE)),
            (34, parada())])
    an.passos(a, "E", (3.4, 9.8, (.01, -.24)), (23, 30, (0, 0), .035))
    an.passos(a, "D", (12.4, 16, (.01, -.16), .025), (18, 23, (0, 0), .035))
    return fecha(a)


def attack_2():
    """O corte de volta: enrola-se para a esquerda, com o machado acima do ombro, e desce em diagonal até à direita, com um passo do pé direito.
    Vai em diagonal, e não raso, porque a mão direita não vira o gume para uma varredura de volta."""
    an, a = _an(), golpe("attack_2_2h", 34)
    a.armas = ("machado",)
    an.ida_e_volta(a, bacia=[(3.4, (.025, .03, -.03)), (7.6, (.045, .05, -.045), "p"), (11.5, (-.015, -.08, -.085)), (15.4, (-.085, -.12, -.135), "p"), (19.5, (-.07, -.11, -.115)), (26, (-.015, -.04, -.035)), (30, (0, 0, -.01))],
                   bgiro=[(3, (1, 0, 12)), (6.8, (-2, 0, 29), "p"), (10.4, (4, 0, 8)), (13, (6, -2, -18)), (15.4, (7, -3, -28), "p"), (19, (6, -2, -25)), (26, (2, -1, -9)), (31, (0, 0, -1))],
                   coluna=[(3.6, (0, -2, 20)), (8.4, (-8, -6, 42), "p"), (11.5, (8, 2, 18)), (14, (16, 3, -8)), (16.4, (18, 4, -18), "p"), (20.5, (14, 5, -14)), (26, (4, 3, -4)), (31, (1, 0, 0))],
                   cab=[(5, (-10, 0, 2)), (8, (-9, 0, 8)), (11.5, (0, 0, 0)), (15.4, (8, 0, -8)), (20, (6, 0, -6)), (29, (1, 0, 0))],
                   ombro_D=[(8, (16, 8), "p"), (11.5, (12, 2)), (15.4, (-6, -3), "p"), (20, (-4, -3)), (28, (0, -1))], ombro_E=[(8, (-6, 8), "p"), (12, (4, 0)), (15.4, (16, -2), "p"), (21, (9, -2))])
    a.poe(dedos_E=1.)
    c = dict(solto=1.2, anda=.12)
    a.arma([(1, parada()),
            (3.4, dict(pega=(-.10, -.58, 1.48), haste=(-.40, -.14, .90), gume=(-.5, -.8, -.3), cotD=(-.8, .1, -.6), cotE=COTE, **c)),
            (8.4, dict(pega=(.27, -.46, 1.62), haste=(-.04, -.12, .98), gume=(.25, -.95, -.18), cotD=(-.7, -.4, -.5), cotE=(.7, .5, -.5), **c), "p"),
            (10.2, dict(pega=(.20, -.74, 1.52), haste=(.0, -.56, .82), gume=(-.6, -.6, -.5), cotD=(-.7, -.2, -.6), cotE=(.7, .4, -.5), **c)),
            (11.5, dict(pega=(-.06, -.86, 1.28), haste=(-.22, -.94, .24), gume=(-.7, .0, -.7), cotD=(-.8, .3, -.55), cotE=(.8, .3, -.4), **c), "m"),
            (12.9, dict(pega=(-.34, -.76, 1.04), haste=(-.68, -.70, -.14), gume=(-.5, .3, -.8), cotD=(-.7, .5, -.5), cotE=(.7, .1, -.6), **c)),
            (15.2, dict(pega=(-.46, -.62, 1.0), haste=(-.92, -.34, -.22), gume=(-.3, .6, -.7), cotD=(-.5, .7, -.5), cotE=(.5, -.2, -.7), **c), "p"),
            (18.8, dict(pega=(-.44, -.62, 1.02), haste=(-.92, -.36, -.19), gume=(-.3, .6, -.7), cotD=(-.5, .7, -.5), cotE=(.5, -.2, -.7), **c)),
            (25, dict(pega=(-.36, -.52, 1.28), haste=(-.84, -.30, .40), gume=(-.45, -.35, -.8), cotD=COTD, cotE=COTE, **c)),
            (34, parada())])
    an.passos(a, "D", (3.4, 9.8, (-.04, -.32)), (22, 30, (0, 0), .04))
    a.poe(ponta_D=[(1, 26, "p"), (3.4, 26, "p"), (9.6, 14, "p"), (21.5, 14, "p"), (30, 26, "p")], tomba_E=[(1, 0, "p"), (11, 0, "p"), (15.4, 20, "p"), (19.5, 17), (25.5, 0, "p")])
    return fecha(a)


def attack_3():
    """O que acaba, para as duas armas: o pé direito passa à frente, a haste sai de trás da cabeça e cai com o corpo todo em cima. Com a lança, a ponta varre de cima até ao chão."""
    an, a = _an(), golpe("attack_3_2h", 43)
    an.ida_e_volta(a, bacia=[(4, (-.03, .06, -.055)), (9.4, (-.035, .11, -.045), "p"), (12.4, (.0, .02, -.045)), (16, (.04, -.28, -.13)), (18.6, (.05, -.34, -.19), "p"), (23.5, (.045, -.33, -.18)), (29, (.03, -.24, -.13)), (36, (.0, -.05, -.04))],
                   bgiro=[(4, (-2, 1, -14)), (9, (-7, 2, -22), "p"), (12.2, (-3, -1, -12)), (16, (10, 0, 8)), (18.6, (15, 0, 14), "p"), (23.5, (14, 0, 13)), (29.5, (5, 0, 7)), (36, (1, 0, 2))],
                   coluna=[(4.4, (-5, 5, -6)), (10.6, (-18, 5, -8), "p"), (13.2, (-14, 3, -4)), (16, (8, 0, 10)), (18.8, (20, 0, 18), "p"), (24, (20, 0, 17)), (29.5, (5, 0, 8)), (36, (-2, 0, 1))],
                   cab=[(5, (-3, 0, 0)), (11, (-6, 0, 2)), (16, (8, 0, 5)), (18.6, (12, 0, 10)), (24, (10, 0, 9)), (35, (1, 0, 2))],
                   ombro_D=[(4.4, (4, 2)), (10.6, (-6, 20), "p"), (13.2, (0, 20)), (16, (14, 6)), (18.6, (20, -4), "p"), (25, (17, -4)), (33, (3, 0))], ombro_E=[(4.4, (0, 2)), (10.6, (8, 18), "p"), (13.2, (10, 16)), (16, (12, 4)), (18.6, (10, -4), "p"), (25, (8, -4)), (33, (0, 0))])
    a.poe(dedos_E=1.)
    c = dict(solto=1.2, anda=.12)
    a.arma([(1, parada()),
            (4, dict(pega=(-.36, -.38, 1.55), haste=(-.62, .22, .75), gume=(-.5, -.8, -.2), cotD=(-.85, .3, -.4), cotE=(.7, -.2, -.7))),
            (7, dict(pega=(-.42, -.10, 1.84), haste=(-.36, .60, .72), gume=(-.3, -.85, .5), cotD=(-.9, -.1, -.4), cotE=(.5, -.6, -.6))),
            (10.6, dict(pega=(-.36, .02, 1.95), haste=(-.24, .84, .48), gume=(-.1, -.5, .87), cotD=(-.9, -.3, -.2), cotE=(.6, -.7, -.3)), "p"),
            (12.8, dict(pega=(-.38, -.03, 1.95), haste=(-.14, .80, .58), gume=(-.1, -.5, .87), cotD=(-.9, -.3, -.2), cotE=(.6, -.7, -.3)), "p"),
            (14.6, dict(pega=(-.22, -.64, 1.82), haste=(-.22, -.30, .92), gume=(0, -.9, -.4), cotD=(-.85, -.2, -.5), cotE=(.8, -.2, -.6), **c)),
            (16, dict(pega=(-.06, -1.04, 1.32), haste=(-.32, -.90, .28), gume=(0, -.3, -.95), cotD=(-.8, .1, -.6), cotE=(.85, .1, -.5), **c), "m"),
            (17.3, dict(pega=(.0, -1.07, .98), haste=(-.26, -.94, -.10), gume=(0, .1, -1), cotD=(-.75, .3, -.6), cotE=(.85, .3, -.4), **c)),
            (18.4, dict(pega=(.02, -1.04, .90), haste=(-.22, -.92, -.30), gume=(0, .3, -.95), cotD=(-.75, .3, -.6), cotE=(.85, .4, -.4), **c), "p"),
            (23.5, dict(pega=(.02, -1.03, .92), haste=(-.22, -.92, -.28), gume=(0, .3, -.95), cotD=(-.75, .3, -.6), cotE=(.85, .4, -.4), **c), "p"),
            (26.8, dict(pega=(-.06, -.98, 1.14), haste=(-.38, -.90, .10), gume=(0, 0, -1), cotD=(-.8, .3, -.5), cotE=(.85, .3, -.4), **c)),
            (33, dict(pega=(-.20, -.66, 1.33), haste=(-.62, -.52, .56), gume=(-.3, -.6, -.6), cotD=COTD, cotE=COTE)),
            (43, parada())])
    an.passos(a, "D", (6, 14.8, (-.03, -.66), .09), (28, 38.5, (0, 0), .05))
    a.poe(ponta_D=[(1, 26, "p"), (6.4, 26, "p"), (14.4, 10, "p"), (27.5, 10, "p"), (38, 26, "p")], tomba_E=[(1, 0, "p"), (12.4, 0, "p"), (18.6, 34, "p"), (25, 31), (34, 0, "p")], joelho_E=[(1, (.34, -1, 0), "p"), (18.6, (.16, -1, 0), "p"), (34, (.34, -1, 0), "p")])
    return fecha(a, sai=8)


# ---------------------------------------------------------------- lança
def _estocada(nome, arma, cab):
    """A fundo com o pé direito: enrola para a esquerda, a ponta alinha-se, a anca empurra e a mão de trás leva a haste. Recolhe logo."""
    an, a = _an(), golpe(nome, 28)
    a.armas = ("lanca",)
    an.ida_e_volta(a, bacia=[(2.8, (.0, .05, -.04)), (5.4, (.0, .085, -.06), "p"), (8.5, (.0, -.34, -.15), "p"), (11, (.0, -.35, -.155), "p"), (16.5, (.0, -.12, -.06)), (22, (0, -.01, -.012))],
                   bgiro=[(2.6, (0, 0, 14)), (5.2, (-2, 1, 24), "p"), (8.5, (6, 0, 22)), (11, (6, 0, 20)), (17, (2, 0, 8)), (22.5, (0, 0, 1))],
                   coluna=[(2.8, (-1, 3, 18)), (5.6, (-3, 6, 34), "p"), (8.5, (8, 4, 22)), (11.2, (8, 4, 20), "p"), (17, (2, 2, 10)), (22.5, (0, 0, 1))],
                   cab=cab,
                   ombro_D=[(5.4, (4, 0), "p"), (8.7, (22, 0), "p"), (11.4, (20, 0)), (18, (4, 0))], ombro_E=[(5.4, (-14, 2), "p"), (8.7, (16, 2), "p"), (11.4, (14, 2)), (18, (3, 0))])
    a.poe(dedos_E=1.)
    a.arma([(1, parada()), *arma, (28, parada())])
    an.passos(a, "D", (3.4, 8.3, (-.03, -.74), .06), (11.8, 18.6, (0, 0), .045))
    a.poe(ponta_D=[(1, 26, "p"), (3.4, 26, "p"), (8, 8, "p"), (11.6, 8, "p"), (18.6, 26, "p")], tomba_E=[(1, 0, "p"), (5.4, 0, "p"), (8.6, 28, "p"), (11.4, 27), (16.5, 0, "p")])
    return fecha(a)


def spear_1():
    c = dict(cotD=(-.6, .3, -.75), cotE=(.75, .6, -.3), solto=1., anda=.12)
    return _estocada("spear_1", [
        (3, dict(pega=(.02, -.56, 1.40), haste=(-.45, -.66, .55), gume=(-.3, -.5, -.8), **c)),
        (5.5, dict(pega=(.22, -.40, 1.26), haste=(-.30, -.92, .22), gume=(-.2, -.1, -1), **c), "p"),
        (7, dict(pega=(.20, -.62, 1.27), haste=(-.24, -.94, .23), gume=(-.2, -.1, -1), **c)),
        (8.5, dict(pega=(.12, -1.04, 1.27), haste=(-.16, -.95, .24), gume=(-.2, -.1, -1), **c), "p"),
        (10.6, dict(pega=(.12, -1.03, 1.27), haste=(-.16, -.95, .24), gume=(-.2, -.1, -1), **c), "p"),
        (13.8, dict(pega=(.16, -.68, 1.32), haste=(-.26, -.92, .28), gume=(-.2, -.1, -1), **c)),
        (18.5, dict(pega=(-.10, -.56, 1.42), haste=(-.50, -.56, .62), gume=(-.4, -.55, -.7), cotD=COTD, cotE=COTE))], [(5, (0, 0, 2)), (8.5, (3, 0, -2)), (11, (3, 0, -2)), (18, (0, 0, 1))])


def spear_2():
    c = dict(cotD=(-.6, .3, -.75), cotE=(.75, .6, .1), solto=1., anda=.12)
    return _estocada("spear_2", [
        (3, dict(pega=(.04, -.56, 1.40), haste=(-.45, -.74, .40), gume=(-.3, -.4, -.8), **c)),
        (5.5, dict(pega=(.22, -.42, 1.24), haste=(-.30, -.92, -.18), gume=(-.2, .2, -1), **c), "p"),
        (7, dict(pega=(.20, -.64, 1.10), haste=(-.24, -.92, -.30), gume=(-.2, .3, -1), **c)),
        (8.5, dict(pega=(.12, -.98, .94), haste=(-.18, -.90, -.38), gume=(-.2, .4, -1), **c), "p"),
        (10.6, dict(pega=(.12, -.97, .95), haste=(-.18, -.90, -.37), gume=(-.2, .4, -1), **c), "p"),
        (13.8, dict(pega=(.16, -.68, 1.18), haste=(-.26, -.95, -.10), gume=(-.2, 0, -1), **c)),
        (18.5, dict(pega=(-.10, -.56, 1.40), haste=(-.50, -.58, .60), gume=(-.4, -.55, -.7), cotD=COTD, cotE=COTE))], [(5, (2, 0, 2)), (8.5, (8, 0, -2)), (11, (8, 0, -2)), (18, (1, 0, 1))])


FAZ = {BASE: idle, "walk_2h-loop": walk, "run_2h-loop": run, "attack_1_2h": attack_1, "attack_2_2h": attack_2, "attack_3_2h": attack_3, "spear_1": spear_1, "spear_2": spear_2, "dash_2h": dash, "hit_2h": hit, "death_2h": death}
