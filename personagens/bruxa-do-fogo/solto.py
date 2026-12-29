"""O que é solto na Bruxa: saia (quatro panos de dois ossos), trança (três) e a ombreira esquerda, gravados com o atraso que o peso lhes dá.

A regra de `poses.pano` (o pano segue 85% da coxa) é o mínimo; por cima dela cada pano é um pêndulo com ar, e no fim de cada quadro
acerta-se para não entrar nas pernas nem no chão, sempre dentro dos máximos do `design.md` (secção 5). Nos ciclos correm-se várias
voltas e grava-se a última; nas outras ações parte-se do estado do parado e volta-se a ele."""
import math

import numpy as np
from scipy.optimize import least_squares, minimize
from scipy.spatial.transform import Rotation

import mexer as X
from mexer import A, FPS, entre, giro, suave, unit

PANOS = ("FD", "FE", "TD", "TE")
SAIA = [f"sec_saia_{k}{i}" for k in PANOS for i in (1, 2)]
TRANCA = ["sec_tranca_1", "sec_tranca_2", "sec_tranca_3"]
SOLTOS = SAIA + TRANCA + ["sec_ombro_E"]
JA_CEDE = {"FD": 14, "FE": 0, "TD": 0, "TE": 0}
SEGUE_OMBRO = .40
#        para fora 1, de lado, para fora 2
LO = np.array([[-5, -12, -34], [-5, -12, -34], [-5, -12, -29], [-5, -12, -29]], float)
HI = np.array([[65, 12, 34], [65, 12, 34], [45, 12, 29], [45, 12, 29]], float)
# rigidez (1/s2) e ar (1/s)
K1, C1, K2, C2, KL, CL = 60., 7.5, 45., 6.0, 60., 9.
PASSOS = 6
MARGEM = 2                                                             # quanto o acerto pode ficar aquém da regra, em graus; deitada, a regra não conta


# ---------------------------------------------------------------- saia: ângulos -> ossos
def poe_saia(p, S):
    """S: (4, 3) = para fora, de lado (positivo = para longe do meio), para fora do osso de baixo."""
    for i, k in enumerate(PANOS):
        s = -1 if k[0] == "F" else 1
        l = 1 if k[1] == "E" else -1
        a, b, c = S[i]
        p.L[f"sec_saia_{k}1"] = giro((0, 1, 0), -l * b) @ giro((1, 0, 0), s * a)
        p.L[f"sec_saia_{k}2"] = giro((1, 0, 0), s * c)


def _pernas(p):
    H = p.R["Hips"]
    out = {}
    for L, l, k in (("E", "Left", 1), ("D", "Right", -1)):
        v = H.T @ (p.p[l + "Leg"] - p.p[l + "UpLeg"])
        w = p.o.h[l + "Leg"] - p.o.h[l + "UpLeg"]
        g, f = (lambda v: math.degrees(math.atan2(-v[1], -v[2]))), (lambda v: math.degrees(math.atan2(k * v[0], -v[2])))
        jo = math.degrees(math.acos(np.clip(unit(p.p[l + "Leg"] - p.p[l + "UpLeg"]) @ unit(p.p[l + "Foot"] - p.p[l + "Leg"]), -1, 1)))
        out[L] = g(v) - g(w), f(v) - f(w), jo
    return out


def regra(p):
    """O mínimo de cada pano pela posição das coxas (a conta de `poses.pano`)."""
    c = _pernas(p)
    S = np.zeros((4, 3))
    for i, k in enumerate(PANOS):
        L = k[1]
        f, lado, jo = c[L]
        o = c["D" if L == "E" else "E"][0]
        if k[0] == "F":
            fr = np.clip(max(.85 * (f - JA_CEDE[k]), -5 if f < -5 else 0), -5, 65)
            ab = np.clip(max(lado - 4, 0) * .6, 0, 12)
            S[i] = fr, max(ab, min(12, max(o - 25, 0) * .514)), np.clip(-.20 * fr, -34, 0)
        else:
            tr = np.clip(max(.85 * -f, 0), -5, 45)
            S[i] = tr, np.clip(max(lado - 4, 0) * .6, 0, 12), np.clip(1.4 * (jo - 20) if f < 0 else 0, 0, 29)
    return np.clip(S, LO, HI)


# ---------------------------------------------------------------- o pano contra as pernas e o chão
_c = {}


def _malhas():
    if not _c:
        import medir_acoes as M
        V, F, W, z = M.malha("leve")
        o = X.oss()
        m = z == "saia"
        fs = F[m[F[:, 0]]]
        # pontos do pano: vértices de todas as fiadas abaixo do cós, e o meio das faces
        V1, W1 = np.vstack([V[m], V[fs].mean(1)]), np.vstack([W[m], W[fs].mean(1)])
        q = V1[:, 2] < .97
        _c["V"], _c["W"] = np.c_[V1[q], np.ones(q.sum())], W1[q]
        _c["j"] = [o.nomes.index(n) for n in SAIA]
        _c["h"] = o.nomes.index("Hips")
        # pernas: cápsulas tiradas da malha das calças e das botas
        cap = []
        for l, k in (("Left", 1), ("Right", -1)):
            a, b, c = o.h[l + "UpLeg"], o.h[l + "Leg"], o.h[l + "Foot"]
            for x, y, osso, r0, r1 in ((a + (0, 0, -.08), b, l + "UpLeg", .116, .078), (b, c, l + "Leg", .088, .066)):
                cap.append((osso, x - o.h[osso], y - o.h[osso], r0, r1))
        _c["cap"] = cap
        P = _Pano(X.Pose())
        _c["nasce"] = P.entra(P.pontos(np.zeros((4, 3))), .010)[0]
    return _c


def _raios():
    """Confere as cápsulas com a malha: raio medido em cima, a meio e em baixo de cada troço."""
    import medir_acoes as M
    V, F, W, z = M.malha("leve")
    o = X.oss()
    for osso, x, y, r0, r1 in _malhas()["cap"]:
        a, b = o.h[osso] + x, o.h[osso] + y
        l = "E" if osso[0] == "L" else "D"
        P = V[np.isin(z, ["coxa" + l, "canela" + l])]
        t = (P - a) @ (b - a) / ((b - a) @ (b - a))
        d = np.linalg.norm(P - a - t[:, None] * (b - a), axis=1)
        print(osso, [(round(f, 1), round(float(d[abs(t - f) < .12].max(initial=0)), 3)) for f in (0, .25, .5, .75, 1)], r0, r1)


def _yx(y, x):
    """giro em y vezes giro em x, em graus, sem passar pela biblioteca."""
    a, b = math.radians(y), math.radians(x)
    c, s, e, f = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    return np.array([[c, s * f, s * e], [0, e, -f], [-s, c * f, c * e]])


class _Pano:
    """Para uma pose: dos 12 ângulos aos pontos da saia (só a saia muda)."""

    def __init__(s, p):
        c = _malhas()
        s.p, s.c = p, c
        s.H, s.t = p.R["Hips"], p.p["Hips"] - p.R["Hips"] @ p.o.h["Hips"]
        if "B" not in c:                                               # peso x ponto por osso: a pele da saia é uma só multiplicação
            c["Bh"] = c["W"][:, c["h"], None] * c["V"]
            c["B"] = (c["W"][:, c["j"]][:, :, None] * c["V"][:, None]).reshape(len(c["V"]), -1)
        s.fixo = c["Bh"] @ np.vstack([s.H.T, s.t])
        s.a = np.array([p.p[o] + p.R[o] @ x for o, x, y, *_ in c["cap"]])
        s.b = np.array([p.p[o] + p.R[o] @ y for o, x, y, *_ in c["cap"]])
        s.r = np.array([k[3:] for k in c["cap"]])

    def pontos(s, S):
        h, M = s.p.o.h, []
        for i, k in enumerate(PANOS):
            sg, l = (-1 if k[0] == "F" else 1), (1 if k[1] == "E" else -1)
            R1 = s.H @ _yx(-l * S[i, 0 + 1], sg * S[i, 0])
            R2 = R1 @ _yx(0, sg * S[i, 2])
            h1, h2 = h[f"sec_saia_{k}1"], h[f"sec_saia_{k}2"]
            p1 = s.H @ h1 + s.t
            p2 = p1 + R1 @ (h2 - h1)
            M += [R1.T, p1 - R1 @ h1, R2.T, p2 - R2 @ h2]
        return s.fixo + s.c["B"] @ np.vstack(M)

    def entra(s, Q, folga):
        """Quanto cada ponto entra na perna mais próxima (m), e quanto entra no chão."""
        ab = s.b - s.a
        v = Q[:, None] - s.a[None]
        t = np.clip((v * ab).sum(2) / (ab * ab).sum(1), 0, 1)
        d = np.linalg.norm(v - t[..., None] * ab, axis=2)
        r = s.r[:, 0] * (1 - t) + s.r[:, 1] * t
        e = np.maximum(r + folga - d, 0).max(1)
        if "nasce" in s.c:                                             # o que já em descanso roça a cápsula não conta
            e = np.maximum(e - s.c["nasce"], 0)
        return e, np.maximum(.006 - Q[:, 2], 0)


def acerta(p, S, folga=.008, antes=None, preso=.0018):
    """Os ângulos mais perto de S que tiram o pano das pernas e do chão, sem descer da `regra` nem passar dos máximos. antes = a solução do quadro anterior."""
    P = _Pano(p)
    lo, hi = np.maximum(LO, regra(p) - (MARGEM if p.R["Hips"][2, 2] > .6 else 45, MARGEM + 3, 60)), HI
    if p.R["Hips"][2, 2] < .6:                                         # deitada: o peso dela aperta o pano contra as pernas, para lá dos máximos do design
        lo = np.maximum(LO - (15, 16, 0), regra(p) - (45, 40, 60))
    lo = np.minimum(lo, hi - .5)
    S = np.clip(S, lo, hi)
    livre = _malhas()["V"][:, 2] < .90                                 # a fiada de cima vai com o cós: nenhum ângulo a tira da virilha
    Q = P.pontos(S)
    e, z = P.entra(Q, folga)
    if e[livre].max() < .001 and z.max() < .001:
        return S
    pes = np.array([1, 1.6, .8] * 4) * preso

    def f(x):
        e, z = P.entra(P.pontos(x.reshape(4, 3)), folga)
        return np.r_[(x - S.ravel()) * pes, e[livre] * 1.5, z * 5]
    baixo = S.copy()
    baixo[2:] = np.clip([[4, 0, -4], [4, 0, -4]], lo[2:], hi[2:])
    ini = [S, baixo] if antes is None else [S, antes, baixo]
    if z.max() > .02:                                                  # de joelhos o pano abre-se no chão
        ini.append(np.stack([S[:, 0] * 0 + hi[:, 0], S[:, 1], hi[:, 2]], 1))
        ini.append(np.stack([S[:, 0], S[:, 1], hi[:, 2]], 1))
    m = None
    for x0 in ini:
        r = least_squares(f, np.clip(x0, lo + .01, hi - .01).ravel(), bounds=((lo - .02).ravel(), (hi + .02).ravel()), diff_step=.02, x_scale=10, max_nfev=20)
        if m is None or r.cost < m.cost * .97:
            m = r
    return np.clip(m.x.reshape(4, 3), lo, hi)


# ---------------------------------------------------------------- trança
TMAX = np.array([[20, 20], [25, 9], [35, 9]], float)                  # para fora das costas, de lado


def poe_tranca(p, T):
    R = p.R["Spine2"]
    a = p.R["Head"].T @ R
    for i, n in enumerate(TRANCA):
        g = giro((0, 1, 0), -T[i, 1]) @ giro((1, 0, 0), T[i, 0])
        p.L[n] = a @ g if i == 0 else g


def _tranca_min(p):
    """Costas dobradas para trás vêm contra a trança; cabeça levantada também."""
    v = getattr(p, "cab", (0, 0, 0))
    M = p.R["Hips"].T @ p.R["Spine2"]
    tras = max(0., math.degrees(math.asin(np.clip(M[1, 2], -1, 1))))   # > 0 = tronco inclinado para trás
    return min(20, 6 + .10 * abs(v[2]) + .25 * max(-v[0], 0) + .30 * max(v[0], 0) + .5 * tras), .35 * tras


def _angs(u, tras=1):
    """Direção (nos eixos do pai) -> (para fora, de lado). tras = +1 atrás, -1 à frente."""
    return math.degrees(math.atan2(tras * u[1], -u[2])), math.degrees(math.atan2(u[0], math.hypot(u[1], u[2]) if u[2] > 0 else -u[2]))


def acerta_tranca(p, T, folga=.004):
    """A trança que chega ao chão deita-se nele."""
    if "tr" not in _c:
        import medir_acoes as M
        V, F, W, z = M.malha("leve")
        m = np.flatnonzero(z == "tranca")[::3]
        _c["tr"] = W[m], np.c_[V[m], np.ones(len(m))]
    W, V = _c["tr"]
    j = [X.oss().nomes.index(n) for n in TRANCA]

    def alt(x):
        poe_tranca(p, x.reshape(3, 2))
        p.faz()
        M = p.matrizes()[:, 2]
        return np.maximum(folga - np.einsum("vj,jk,vk->v", W, M, V, optimize=True), 0)
    T = np.asarray(T, float)
    if alt(T.ravel()).max() < .001:
        return T
    lo, hi = np.c_[[-2, -6, -6], -TMAX[:, 1]].ravel(), TMAX.ravel()
    f = lambda x: np.r_[(x - T.ravel()) * .001, alt(x) * 4]  # noqa: E731
    r = min((least_squares(f, np.clip(np.tile((a, b), 3), lo + .1, hi - .1), bounds=(lo - .01, hi + .01), diff_step=.02, x_scale=10, max_nfev=20) for a in (2, 15) for b in (-20, 0, 20)), key=lambda r: r.cost)
    return r.x.reshape(3, 2)


def pende_tranca(p, folga=.006):
    """Onde a trança pára, caída por gravidade contra o corpo de `p`: o mais baixo possível, sem entrar nele. Só aqui passa dos máximos de lado."""
    import bpy  # noqa: F401  (o mathutils vem com ele)
    from mathutils.bvhtree import BVHTree
    import medir_acoes as M
    V, F, W, z = M.malha("leve")
    Q, zf = M.pele(p, "leve"), z[F[:, 0]]
    corpo = BVHTree.FromPolygons(Q.tolist(), F[np.isin(zf, ["peito", "gola", "pescoco", "cabeca", "bracoD", "bracoE", "ombreira", "anca", "antebracoD", "maoD"])].tolist())
    j = [X.oss().nomes.index(n) for n in TRANCA]
    m = np.flatnonzero((z == "tranca") & (W[:, j].sum(1) > .5))[::4]
    Wt, Vt = W[m], np.c_[V[m], np.ones(len(m))]

    def pontos(x):
        poe_tranca(p, x.reshape(3, 2))
        p.faz()
        return np.einsum("vj,jik,vk->vi", Wt, p.matrizes(), Vt, optimize=True)

    def custo(x):
        P = pontos(x)
        e = 0.
        for q in P:
            c, n, _, d = corpo.find_nearest(q.tolist())
            dentro = (A(*q) - A(*c)) @ A(*n) < 0
            e += max(0, folga + d if dentro and d < .12 else folga - d)
        return P[:, 2].mean() * 6 + e / len(P) * 160 + ((x / 60) ** 2).sum() * .12 + np.maximum(np.abs(x) - (70, 75, 40, 50, 40, 40), 0).sum() + 20 * max(0, .01 - P[:, 2].min())
    m0 = None
    for x0 in ((5, 45, 0, 40, 0, 25), (5, -45, 0, -40, 0, -25)):
        r = minimize(custo, x0, method="Powell", options=dict(maxiter=5, xtol=.5, ftol=1e-3))
        if m0 is None or r.fun < m0.fun:
            m0 = r
    return m0.x.reshape(3, 2)


class Solto:
    def __init__(s, p):
        s.S = regra(p)
        s.Sv = np.zeros((4, 3))
        s.T = np.array([[8., 0], [4, 0], [2, 0]])
        s.Tv = np.zeros((3, 2))
        s.vento = np.zeros(3)
        s.deitar = 0.

    def copia(s):
        n = object.__new__(Solto)
        n.__dict__ = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in s.__dict__.items()}
        return n

    def passo(s, H, T, vH, vT, aH, aT, min_, tmin, dt):
        """H, T: giros da bacia e do peito; v e a: velocidade e aceleração deles; mínimos do pano e da trança."""
        for i, k in enumerate(PANOS):
            tr, l = (-1 if k[0] == "F" else 1), (1 if k[1] == "E" else -1)
            ar = s.vento - vH
            u = H.T @ (A(0, 0, -9.81) - .55 * aH + 1.9 * ar)
            fo, la = _angs(u, tr)
            alvo = np.array([np.clip(fo, -20, 75), np.clip(la * l, -14, 14), 0])
            alvo[0] = max(alvo[0], min_[i, 0])
            a = K1 * (alvo[0] - s.S[i, 0]) - C1 * s.Sv[i, 0], KL * (max(alvo[1], min_[i, 1]) - s.S[i, 1]) - CL * s.Sv[i, 1]
            c = K2 * (np.clip((alvo[0] - s.S[i, 0]) * .9 + min_[i, 2], -34, 34) - s.S[i, 2]) - C2 * s.Sv[i, 2] - .8 * a[0]
            s.Sv[i] += np.array([a[0], a[1], c]) * dt
            s.S[i] += s.Sv[i] * dt
            for j, m in ((0, min_[i, 0]), (1, max(min_[i, 1], -4))):   # contra a perna, não ressalta
                if s.S[i, j] < m:
                    s.S[i, j], s.Sv[i, j] = m, max(s.Sv[i, j], 0)
            b = np.clip(s.S[i], LO[i], HI[i])
            s.Sv[i][b != s.S[i]] *= -.1
            s.S[i] = b
        g0, g1 = tmin
        for i in range(3):
            R = T if i == 0 else R @ giro((0, 1, 0), -s.T[i - 1, 1]) @ giro((1, 0, 0), s.T[i - 1, 0])   # noqa: F821
            ar = s.vento - vT
            u = R.T @ (A(0, 0, -9.81) - (.30 + .12 * i) * aT + (.8 + .5 * i) * ar)
            fo, la = _angs(u)
            m0, m1 = (g0, 20) if i == 0 else (-2 + g1 * (i == 2), TMAX[i, 0])
            fo, la = np.clip(fo + (0, 1, 1)[i], m0, m1), np.clip(la, -TMAX[i, 1], TMAX[i, 1])
            w, c = ((110, 13), (80, 9), (65, 7.5))[i]
            s.Tv[i] += (w * (np.array([fo, la]) - s.T[i]) - c * s.Tv[i]) * dt
            s.T[i] += s.Tv[i] * dt
            b = np.clip(s.T[i], (m0, -TMAX[i, 1]), (m1, TMAX[i, 1]))
            s.Tv[i][b != s.T[i]] *= -.15
            s.T[i] = b


def _orto(M):
    u, _, v = np.linalg.svd(M)
    return u @ v


def ombreira(p):
    R = p.R["LeftShoulder"].T @ p.R["LeftArm"]
    p.L["sec_ombro_E"] = X.parcial(entre((1, 0, 0), R @ A(1, 0, 0)), SEGUE_OMBRO)


def _suaviza(L, ciclo, vezes=2):
    for _ in range(vezes):
        M = L.copy()
        if ciclo:
            L[:-1] = .5 * M[:-1] + .25 * np.roll(M[:-1], 1, 0) + .25 * np.roll(M[:-1], -1, 0)
            L[-1] = L[0]
        else:
            L[1:-1] = .5 * M[1:-1] + .25 * (M[:-2] + M[2:])
    return L


def balanca(a, parado=None, sai=12):
    """Põe os 12 `sec_*` em todas as poses da ação. `a.solto` guarda o estado do primeiro quadro; a.vel dá o vento de andar."""
    P, N = a.P, len(a.P)
    dt = np.diff(a.q) / FPS
    for p in P:
        ombreira(p)
    mins, tmins = [regra(p) for p in P], [_tranca_min(p) for p in P]
    # velocidade e aceleração do cós e do alto das costas
    pH = np.array([p.leva("Hips", (0, 0, .84)) for p in P])
    pT = np.array([p.leva("Spine2", (0, .10, 1.40)) for p in P])

    def deriva(x):
        if a.ciclo:
            y = np.vstack([x[:-1], x[:-1], x[:-1]])
            v = np.gradient(y, 1 / FPS, axis=0)
            v = (v + np.roll(v, 1, 0) + np.roll(v, -1, 0)) / 3
            g = np.gradient(v, 1 / FPS, axis=0)
            n = N - 1
            i = np.r_[n:2 * n, n]
            return v[i], g[i]
        v = np.gradient(x, a.q / FPS, axis=0)
        g = np.gradient(v, a.q / FPS, axis=0)
        return v, np.clip(g, -45, 45)
    (vH, aH), (vT, aT) = deriva(pH), deriva(pT)

    def anda(S, i):
        for k in range(PASSOS):
            f = (k + 1) / PASSOS
            m = lambda x: x[i] * (1 - f) + x[i + 1] * f  # noqa: E731
            r = lambda n: _orto(P[i].R[n] * (1 - f) + P[i + 1].R[n] * f)  # noqa: E731
            S.passo(r("Hips"), r("Spine2"), m(vH), m(vT), m(aH), m(aT), mins[i] * (1 - f) + mins[i + 1] * f, tuple(np.array(tmins[i]) * (1 - f) + np.array(tmins[i + 1]) * f), dt[i] / PASSOS)

    vento = lambda q: A(0, a.vel + float(a.v("vento", q)[0]), 0)  # noqa: E731
    LS, LT = np.zeros((N, 4, 3)), np.zeros((N, 3, 2))
    if a.ciclo:
        S = Solto(P[0])
        for volta in range(max(3, math.ceil(7 * FPS / (N - 1)))):
            for i in range(N - 1):
                S.vento = vento(a.q[i])
                anda(S, i)
        for i in range(N):
            if i == 0:
                a.solto = S.copia()
            LS[i], LT[i] = S.S, S.T
            if i < N - 1:
                S.vento = vento(a.q[i])
                anda(S, i)
        a.fecho = float(max(abs(LS[0] - LS[-1]).max(), abs(LT[0] - LT[-1]).max()))
        w = np.linspace(0, 1, N)
        LS += w[:, None, None] * (LS[0] - LS[-1])
        LT += w[:, None, None] * (LT[0] - LT[-1])
    else:
        S = parado.solto.copia()
        for i in range(N):
            LS[i], LT[i] = S.S, S.T
            if i < N - 1:
                S.vento = vento(a.q[i])
                anda(S, i)
        for (LL, nome) in ((LS, "assente_saia"), (LT, "assente_tranca")):   # pano que acaba numa dobra escolhida
            if hasattr(a, nome):
                t0, t1, alvo = getattr(a, nome)
                w = np.array([float(suave(t0, t1, q)) for q in a.q])
                LL[:] = LL * (1 - w[:, None, None]) + np.asarray(alvo, float) * w[:, None, None]
        if hasattr(a, "pende_tranca"):                                 # (entra, assente, sai, solta, quadro onde se mede)
            t0, t1, t2, t3, tq = a.pende_tranca
            alvo = pende_tranca(P[int(tq) - 1])
            w = np.array([float(suave(t0, t1, q) * (1 - suave(t2, t3, q))) for q in a.q])[:, None, None]
            LT = LT * (1 - w) + alvo * w
            a.caida = alvo
        if sai:
            w = np.array([float(suave(a.n - sai, a.n, q)) for q in a.q])[:, None, None]
            i = [int(round(parado.n - (a.n - q))) - 1 if a.n - q < parado.n else 0 for q in a.q]
            LS, LT = LS * (1 - w) + parado.LS[i] * w, LT * (1 - w) + parado.LT[i] * w
    # acerto com as pernas e o chão, suavizado, e outra vez
    for volta in range(2):
        ant = None
        for i in range(N - 1 if a.ciclo else N):
            if hasattr(a, "assente_saia") and a.q[i] >= a.assente_saia[1]:
                continue                                               # a dobra final já vem escolhida
            LS[i] = ant = acerta(P[i], LS[i], .010 if volta == 0 else .006, ant)
        if a.ciclo:
            LS[-1] = LS[0]
        LS = _suaviza(LS, a.ciclo, 2 if volta == 0 else 0 if a.ciclo else 1)
    if not a.ciclo and max(p.p["Head"][2] for p in P[-3:]) < .5:       # caída
        LT[-1] = acerta_tranca(P[-1], LT[-1])
        fim = next(i for i, p in enumerate(P) if p.p["Head"][2] < .35)
        for i in range(N - 1):
            w = float(suave(fim - 7, fim + 3, i))
            LT[i] = LT[i] * (1 - w) + LT[-1] * w
            if w:
                LT[i] = acerta_tranca(P[i], LT[i])
        LT[fim - 4:] = _suaviza(LT[fim - 4:], False, 1)
    if not a.ciclo:
        LS[0], LT[0] = parado.LS[0], parado.LT[0]
        if sai:
            LS[-1], LT[-1] = parado.LS[0], parado.LT[0]
    a.LS, a.LT = LS, LT
    for i, p in enumerate(P):
        poe_saia(p, LS[i])
        poe_tranca(p, LT[i])
        p.faz()
    return a
