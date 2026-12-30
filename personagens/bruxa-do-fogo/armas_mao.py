"""A arma na mão da Bruxa: encaixes de `armas.json`, rumo da varinha, livro, e as duas mãos presas ao cajado, quadro a quadro.

Usa o motor de `mexer.py`; as ações estão em `animar_armas.py`."""
import functools
import json
import math

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation

import mexer as X
from mexer import A, Acao, Curva, giro, unit

ARMAS = json.loads((X.AQUI / "armas.json").read_text())["armas"]
YUP = np.array([(1, 0, 0), (0, 0, -1), (0, 1, 0)], float)              # glTF -> Blender
VAO = -ARMAS["cajado"]["pega_esquerda"]                               # metros entre as duas mãos na haste


def eixos(arma):
    """Do nosso +Z (ao comprido, ou para cima) para os eixos do ficheiro da arma."""
    return np.eye(3) if ARMAS[arma]["chama"]["eixo"] == "+Z" else YUP.T


def dedos_de(arma):
    d = ARMAS[arma]["dedos"]
    return np.array([*d["indicador"], *d["medio"], *d["anelar"], *d["mindinho"], *d["polegar"], d.get("abre", 0)], float)


@functools.lru_cache(None)
def encaixe(arma):
    """(giro, posição a contar do punho) da arma com a mão em descanso, eixos do Blender: origem na pega, +Z ao comprido (livro e orbe: para cima)."""
    e, o = ARMAS[arma]["encaixe"], X.oss()
    n = e["osso"].replace(X.P, "")
    R = o.B[n] @ Rotation.from_quat(e.get("rotacao", (0, 0, 0, 1))).as_matrix() @ eixos(arma)
    return R, o.B[n] @ A(*e["posicao"])


def lugar(p, arma):
    """(giro, origem) da arma presa à mão na pose p. No orbe, o centro da bola."""
    R, t = encaixe(arma)
    n = ARMAS[arma]["encaixe"]["osso"].replace(X.P, "")
    if arma == "orbe":
        x, y, z = ARMAS["orbe"]["encaixe"]["flutua"]["acima"]
        return np.eye(3), p.p[n] + p.R[n] @ t + A(x, -z, y)
    return p.R[n] @ R, p.p[n] + p.R[n] @ t


def chama(p, arma):
    R, t = lugar(p, arma)
    return t + R @ A(0, 0, ARMAS[arma]["chama"]["metros"])


class Passagem:
    """Um canal que vai do valor `de` ao de outra curva entre os quadros q0 e q1."""

    def __init__(s, de, para, q0, q1):
        s.k = np.atleast_1d(np.asarray(de, float)), para, q0, q1

    def __call__(s, q):
        de, para, q0, q1 = s.k
        w = X.suave(q0, q1, q)
        return de * (1 - w) + para(q) * w


# ---------------------------------------------------------------- mão que aponta a varinha
def mao_que_aponta(l, Rf, d0, v, palma=None):
    """(torção, dobra, desvio) que leva a arma (rumo d0 com a mão em descanso) para v, com o punho dentro de 28 graus e a palma o mais perto que der de `palma`."""
    v = unit(v)
    pa = None if palma is None else unit(palma)

    def custo(x):
        H = X.mao_de(l, Rf, *x)
        e = math.degrees(math.acos(np.clip(H @ d0 @ v, -1, 1)))
        c = e * e + .06 * (x[1] ** 2 + x[2] ** 2)
        if pa is not None:
            c += .06 * math.degrees(math.acos(np.clip(-H[:, 2] @ pa, -1, 1))) ** 2
        return c
    B = ((-12, 150), (-28, 28), (-22, 28))
    r = min((minimize(custo, (t, 0, 0), method="L-BFGS-B", bounds=B) for t in (10, 50, 90, 130)), key=lambda r: r.fun)
    return tuple(r.x), math.degrees(math.acos(np.clip(X.mao_de(l, Rf, *r.x) @ d0 @ v, -1, 1)))


class AcaoArma(Acao):
    """Uma ação com arma. A mais do que `Acao`: chaves de braço com `rumo` (para onde aponta a varinha) e, com o cajado, os canais
    cajP e cajA (pega da direita e rumo da haste), cajD e cajE (para onde apontam os cotovelos), todos nos eixos do peito, e
    solta (1 = as mãos largaram a haste e valem os braços da ação)."""

    def de(s, base):
        """Copia os canais de outra ação do mesmo tamanho."""
        s.c = dict(base.c)
        s.atraso = base.atraso
        return s

    def soma(s, **k):
        for n, v in k.items():
            c = s.c[n]
            K = Curva([(1, c.Y[0])])
            K.__dict__ = dict(c.__dict__, Y=c.Y + np.asarray(v, float))
            s.c[n] = K
        return s

    def peito(s, q):
        p = s.tronco(q)
        return p.R["Spine2"], (p.p["LeftArm"] + p.p["RightArm"]) / 2

    def braco(s, l, chaves):
        K = []
        for q, d, *m in chaves:
            if "rumo" in d:
                p = s.tronco(q)
                d = dict(d)
                if d.get("do") == "peito":
                    T, c0 = p.R["Spine2"], (p.p["LeftArm"] + p.p["RightArm"]) / 2
                    d.update({n: T @ np.asarray(d[n], float) for n in ("cot", "rumo", "palma") if d.get(n) is not None}, punho=c0 + T @ np.asarray(d["punho"], float))
                    d.pop("do")
                _, Rf, *_ = X.braco_ik(l, p.p[l + "Arm"], np.asarray(d["punho"], float), d["cot"])
                mao, e = mao_que_aponta(l, Rf, encaixe("varinha")[0][:, 2], d.pop("rumo"), d.pop("palma", None))
                if e > 6:
                    print(f"[{s.nome}] q{q}: varinha a {e:.0f} graus do pedido")
                d["mao"] = mao
            K.append((q, d, *m))
        return super().braco(l, K)

    def cajado(s, chaves, no="mundo"):
        """chaves: [(quadro, dict(P, A, D, E)[, modo])]: P e A no mundo (ou no="peito"); D e E = cotovelos, sempre no peito; o que falta repete a anterior."""
        ch = {n: [] for n in "PADE"}
        ant = {}
        for q, d, *m in chaves:
            if "V" in d:                                               # valores já no peito, de outra ação
                ant = dict(zip("PADE", d["V"]))
            else:
                T, c0 = s.peito(q)
                for n, v in d.items():
                    v = np.asarray(v, float)
                    ant[n] = v if n in "DE" or no == "peito" else T.T @ (v - c0) if n == "P" else T.T @ unit(v)
                ant["A"] = unit(ant["A"])
            for n in "PADE":
                ch[n].append((q, ant[n], *m))
        T = s.n - 1 if s.ciclo else None
        for n in "PADE":
            s.c["caj" + n] = Curva(ch[n], T)
        s.c.setdefault("solta", Curva([(1, 0)]))
        return s

    def _bracos(s, p, q):
        super()._bracos(p, q)
        if "cajP" in s.c:
            p.faz()
            T, c0 = p.R["Spine2"], (p.p["LeftArm"] + p.p["RightArm"]) / 2
            p.caj = c0 + T @ s.v("cajP", q), unit(T @ s.v("cajA", q)), T @ s.v("cajD", q), T @ s.v("cajE", q), float(s.v("solta", q)[0])

    def agarra(s, parado=None, volta=True):
        """As duas mãos na haste em todas as poses. A volta de cada mão em torno dela escolhe-se para a ação inteira, de modo a dobrar o punho o menos possível."""
        prende(s, parado, volta)
        return s


# ---------------------------------------------------------------- as duas mãos no cajado
PHI = np.arange(0, 360, 6.)
INCL = np.arange(-16, 17, 8.)                                          # quanto a haste pode deitar mais ou menos na mão esquerda


@functools.lru_cache(None)
def _maos():
    R, t = encaixe("cajado")
    e = X.oss().B["LeftHand"] @ A(*ARMAS["cajado"]["encaixe_da_mao_esquerda"]["posicao"])
    M = np.diag((-1., 1, 1))
    Rl = M @ R @ M                                                     # a mesma pega, ao espelho: a haste para o lado do polegar
    return dict(Right=(R, t), Left=(Rl, e))


def _base(a):
    x = unit(np.cross(a, (0, 1, 0)) if abs(a[1]) < .8 else np.cross(a, (1, 0, 0)))
    return np.stack([x, np.cross(a, x), a], 1)


def _mao_na_haste(l, a, phi, incl, B):
    R = _maos()[l][0]
    if incl:
        R = giro((0, 0, 1), incl) @ R                                  # no plano da palma
    return B @ giro((0, 0, 1), phi) @ R.T


def _estado(l, om, Q, a, polo, phi, incl, B):
    H = _mao_na_haste(l, a, phi, incl, B)
    w = Q - H @ _maos()[l][1]
    perto = max(0, .17 - np.linalg.norm(w - om))
    if perto:                                                          # punho colado ao ombro: não há cotovelo que o faça
        w = om + unit(w - om) * .17
    Ra, Rf, j, t, falta = X.braco_ik(l, om, w, polo)
    tor, dob, dev = X.punho_de(l, Rf, H)
    if tor < -100:
        tor += 360
    c = (abs(dob) / 24) ** 4 + (abs(dev) / 20) ** 4 + .15 * ((dob / 30) ** 2 + (dev / 25) ** 2) + (max(0, 5 - tor, tor - 130) / 14) ** 2 + (max(0, falta) / .008) ** 2 + (perto / .02) ** 2 + .3 * (incl / 16) ** 2
    return c, (Ra, Rf, H, (tor, dob, dev), falta)


def _transporta(As):
    """Bases em volta da haste sem torção de quadro para quadro, para `phi` querer dizer o mesmo em toda a ação."""
    B = [_base(As[0])]
    for a, b in zip(As[:-1], As[1:]):
        B.append(X.entre(a, b) @ B[-1])
    return B


def prende(s, parado, volta):
    P, N = s.P, len(s.P)
    As = [p.caj[1] for p in P]
    Bs = _transporta(As)
    if s.ciclo:                                                        # fecha a base no fim da volta
        r = math.degrees(math.atan2(*(Bs[-1].T @ Bs[0])[[1, 0], 0]))
        Bs = [B @ giro((0, 0, 1), r * i / (N - 1)) for i, B in enumerate(Bs)]
    s.punhos = {}
    for l in ("Right", "Left"):
        om = [p.p[l + "Arm"] for p in P]
        Q = [p.caj[0] - (p.caj[1] * VAO if l == "Left" else 0) for p in P]
        po = [p.caj[2 if l == "Right" else 3] for p in P]
        I = INCL if l == "Left" else np.zeros(1)
        E = [(f, i) for f in PHI for i in I]
        C = np.array([[0. if P[k].caj[4] >= 1 else _estado(l, om[k], Q[k], As[k], po[k], f, i, Bs[k])[0] for f, i in E] for k in range(N)])
        fi, ii = np.array(E).T
        df = abs((fi[:, None] - fi + 180) % 360 - 180)
        muda = np.where(df > 30, 1e6, (df / 12) ** 2 * .35) + (abs(ii[:, None] - ii) / 8) ** 2 * .3
        if not s.ciclo and parado is not None:                         # começa (e acaba) como o parado
            for k in (0, N - 1) if volta else (0,):
                f0, i0 = parado.pega[l][0]
                b0 = parado.Bs[0]
                d = math.degrees(math.atan2(*(Bs[k].T @ b0)[[1, 0], 0]))
                C[k] = (abs((fi - f0 - d + 180) % 360 - 180) / 3) ** 2 * 50 + (ii - i0) ** 2
        seq = list(range(N)) if not s.ciclo else list(range(N - 1)) * 3
        c, de = C[seq[0]], []
        for k in seq[1:]:
            T = c[:, None] + muda
            j = T.argmin(0)
            de.append(j)
            c = T[j, np.arange(len(E))] + C[k]
        cam = [int(c.argmin())]
        for j in reversed(de):
            cam.append(int(j[cam[-1]]))
        cam = cam[::-1]
        if s.ciclo:
            cam = cam[N - 1:2 * (N - 1)]
        f, i = np.unwrap(fi[cam], period=360), ii[cam].astype(float)
        if s.ciclo:
            vol = 360 * round((f[-1] - f[0]) / 360)
            f = gaussian_filter1d(f - vol * np.arange(len(f)) / len(f), 2.2, mode="wrap")
            i = gaussian_filter1d(i, 2.2, mode="wrap")
            f, i = np.r_[f, f[0]], np.r_[i, i[0]]
        else:
            if parado is not None:
                for k in (0, N - 1) if volta else (0,):
                    d = math.degrees(math.atan2(*(Bs[k].T @ parado.Bs[0])[[1, 0], 0]))
                    x = parado.pega[l][0][0] + d
                    f[k], i[k] = x + 360 * round((f[k] - x) / 360), parado.pega[l][0][1]
            f0, i0 = f.copy(), i.copy()
            f, i = gaussian_filter1d(f, 1.6, mode="nearest"), gaussian_filter1d(i, 1.6, mode="nearest")
            w = np.minimum(np.arange(N), np.arange(N)[::-1] if volta else 99) / 3.
            w = np.clip(w, 0, 1)
            f, i = f0 * (1 - w) + f * w, i0 * (1 - w) + i * w
        s.punhos[l] = []
        for k, p in enumerate(P):
            _, (Ra, Rf, H, mao, falta) = _estado(l, om[k], Q[k], As[k], po[k], f[k], i[k], Bs[k])
            v0 = p.L[l + "Arm"], p.L[l + "ForeArm"], p.L[l + "Hand"]
            meia = giro((1, 0, 0), -mao[0] * .5)
            n = p.R[l + "Shoulder"].T @ Ra, Ra.T @ Rf @ meia, meia.T @ Rf.T @ H
            g = p.caj[4]
            for o, a0, a1 in zip(("Arm", "ForeArm", "Hand"), v0, n):
                p.L[l + o] = a1 if g <= 0 else a0 if g >= 1 else a1 @ X.parcial(a1.T @ a0, g)
            s.punhos[l].append((*mao, falta, X.dobra_de(l, Ra, Rf)))
        if not hasattr(s, "pega"):
            s.pega = {}
        s.pega[l] = list(zip(f, i))
        s.Bs = Bs
    for p in P:
        p.faz()
    # os canais dos braços ficam com o resultado, para outras ações partirem daqui
    for l in ("Right", "Left"):
        K = [X.quat(p.L[l + "Arm"]) for p in P]
        for a in range(1, N):
            if K[a] @ K[a - 1] < 0:
                K[a] = -K[a]
        V = [(m[4], *m[:3]) for m in s.punhos[l]]
        q = range(1, N) if s.ciclo else range(1, N + 1)
        T = N - 1 if s.ciclo else None
        s.c[l + "Arm"], s.c[l + "Punho"] = Curva([(k, K[k - 1]) for k in q], T), Curva([(k, V[k - 1]) for k in q], T)
