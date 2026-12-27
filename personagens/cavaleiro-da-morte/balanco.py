"""O que é solto: ombreiras, manta, crina e topete, gravados com o atraso que o peso lhes dá.

Cada osso solto é um pêndulo: gravidade, ar (o vento de andar), uma mola fraca para a forma de descanso e cápsulas nas pernas, na
anca e nos braços para o pano não as atravessar. Nos ciclos corre-se várias voltas e grava-se a última; nas outras ações parte-se do
estado do parado e volta-se a ele."""
import math

import numpy as np
from scipy.spatial.transform import Rotation

import mexer as X
from mexer import A, FPS, entre, giro, suave, unit

SEGUE = {1: .35, 2: .80}
MANTA = ("sec_manta_1", "sec_manta_E1", "sec_manta_E2", "sec_manta_D1", "sec_manta_D2")
CRINA = ("sec_crina_1", "sec_crina_2")
FIM = {"sec_manta_1": A(0, .24, 1.10), "sec_manta_E1": A(.22, .26, .76), "sec_manta_E2": A(.25, .28, .42), "sec_manta_D1": A(-.22, .26, .76),
       "sec_manta_D2": A(-.25, .28, .42), "sec_crina_1": A(.13, .24, 1.55), "sec_crina_2": A(.14, .25, 1.30), "sec_topete": A(0, -.24, 1.98)}
#            mola (1/s2)  ar (1/s)
FORCA = {"sec_manta_1": (26, 4.4), "sec_manta_E1": (7, 4.4), "sec_manta_E2": (5, 4.8), "sec_manta_D1": (7, 4.4), "sec_manta_D2": (5, 4.8),
         "sec_crina_1": (90, 11.), "sec_crina_2": (40, 9.), "sec_topete": (260, 9.)}
TETO = {"sec_manta_1": .72, "sec_manta_E1": .58, "sec_manta_D1": .58, "sec_manta_E2": .42, "sec_manta_D2": .42}
PASSOS = 6
DE_LADO = (.062, -.046, -.03)
# (osso de cima, ponto de descanso, osso de baixo, ponto, raio)
CAPS = [("LeftUpLeg", A(.13, .02, 1.12), "LeftLeg", A(.155, -.02, .605), .135), ("RightUpLeg", A(-.13, .02, 1.12), "RightLeg", A(-.155, -.02, .605), .135),
        ("LeftLeg", A(.155, -.02, .60), "LeftFoot", A(.209, .0, .15), .085), ("RightLeg", A(-.155, -.02, .60), "RightFoot", A(-.209, .0, .15), .085),
        ("Hips", A(.12, .035, .97), "Hips", A(-.12, .035, .97), .20),
        ("LeftArm", A(.36, -.01, 1.635), "LeftForeArm", A(.527, .0, 1.635), .085), ("RightArm", A(-.36, -.01, 1.635), "RightForeArm", A(-.527, .0, 1.635), .085),
        ("LeftForeArm", A(.527, -.01, 1.635), "LeftHand", A(.80, -.019, 1.635), .085), ("RightForeArm", A(-.527, -.01, 1.635), "RightHand", A(-.80, -.019, 1.635), .085),
        ("LeftHand", A(.80, -.02, 1.63), "LeftHand", A(.92, -.02, 1.60), .07), ("RightHand", A(-.80, -.02, 1.63), "RightHand", A(-.92, -.02, 1.60), .07)]
SO_PERNAS = 5


def ombreiras(p, antes=None):
    """As placas seguem o braço 35% e 80% (vezes `p.aba`: deitado, a esquerda pousa sobre o braço); cedem ao virar a cabeça para o lado delas."""
    T = p.R["Spine2"]
    v = getattr(p, "cab", (0, 0, 0))
    for l, k, L in (("Left", 1, "E"), ("Right", -1, "D")):
        d = T.T @ p.R[l + "Arm"] @ A(k, 0, 0)
        if antes is not None:                                          # um nada de atraso: a chapa pesa
            d = unit(d * .72 + antes[l] * .28)
        q = entre((k, 0, 0), d)
        a, b = f"sec_ombro_{L}1", f"sec_ombro_{L}2"
        aba = getattr(p, "aba", {})
        Ra, Rb = T @ X.parcial(q, SEGUE[1] * aba.get(L + "1", 1.)), T @ X.parcial(q, SEGUE[2] * aba.get(L, 1.))
        p.L[a], p.L[b] = p.R[l + "Shoulder"].T @ Ra, Ra.T @ Rb
        w = float(np.clip((v[2] * k - 25) / 15, 0, 1))
        f = getattr(p, "foge", False) * float(np.clip((-v[2] * k - 14) / 16, 0, 1))  # vira para o outro lado: a nuca e a raiz da crina vêm contra a placa
        alto = float(suave(100, 140, math.degrees(math.acos(np.clip(-d[2], -1, 1)))))
        p.desliza[a] = A(k * (.036 * w + .025 * alto + DE_LADO[0] * f), DE_LADO[1] * f, -.016 * w - .02 * alto + DE_LADO[2] * f)
        p.desliza[b] = A(k * .025 * alto, 0, -.01 * alto)


def _acima_do_chao(p, folga=.004):
    """O que a mistura ainda deixe debaixo do chão sobe: cada osso solto roda só o preciso, a partir da raiz dele."""
    import medir
    V, _, W, _ = medir.malha()
    for _ in range(5):
        Q, bom = medir.pele(p), True
        for n in FIM:
            m = W[:, p.o.nomes.index(n)] > .3
            q = Q[m][np.argmin(Q[m][:, 2])]
            d = folga - q[2]
            if d <= .0005:
                continue
            bom = False
            h = q - p.p[n]
            eixo = unit(np.cross(A(h[0], h[1], 0), A(0, 0, 1)))        # roda para cima
            R = giro(eixo, math.degrees(min(d / max(np.hypot(h[0], h[1]), .05), .35)))
            Rp = p.R[p.o.pai[n]]
            p.L[n] = Rp.T @ R @ Rp @ p.L[n]
            p.faz()
        if bom:
            return


def _dir_braco(p):
    return {l: p.R["Spine2"].T @ p.R[l + "Arm"] @ A(k, 0, 0) for l, k in X.LADOS}


class _Corpo:
    """O que as coisas soltas precisam de saber do corpo, com meio caminho entre quadros."""

    def __init__(s, p):
        s.R = {n: p.R[n] for n in ("Spine2", "Neck", "Head", "Hips")}
        s.p = {n: p.p[n] for n in s.R}
        s.c = np.array([(p.leva(a, x), p.leva(b, y)) for a, x, b, y, r in CAPS])
        s.h = p.o.h

    def entre(s, o, f):
        n = object.__new__(_Corpo)
        n.R = {k: s.R[k] * (1 - f) + o.R[k] * f for k in s.R}
        n.R = {k: _orto(M) for k, M in n.R.items()}
        n.p = {k: s.p[k] * (1 - f) + o.p[k] * f for k in s.p}
        n.c = s.c * (1 - f) + o.c * f
        n.h = s.h
        return n


def _orto(M):
    u, _, v = np.linalg.svd(M)
    return u @ v


_RAIO = np.array([c[4] for c in CAPS])
# pontos de cada osso de pano a manter fora das cápsulas: (ao comprido 0-1, ao lado m)
_AMOSTRA = {"sec_manta_1": [(.6, -.27), (.6, .27), (1, -.29), (1, .29)], **{n: [(.5, -.12), (.5, .12), (1, -.13), (1, .0), (1, .13)] for n in MANTA[1:]}}

_pano = {}


def _barra(n, h):
    """Pontos de fora do pano que este osso leva, contados da cabeça dele no descanso."""
    if n not in _pano:
        import medir
        from scipy.spatial import ConvexHull
        V, _, W, _ = medir.malha()
        P = V[W[:, X.oss().nomes.index(n)] > .45] - h
        _pano[n] = P[ConvexHull(P).vertices]
    return _pano[n]


class Solto:
    def __init__(s, corpo, vento=0.):
        s.pesada = False                                               # crina com peso: nunca sobe acima da linha do ombro
        s.vento, s.deitar = A(0, vento, 0), 0.                      # deitar: o corpo caiu, a manta deixa de ter teto
        s.x, s.v = {}, {}
        s.R = {}
        s._resolve(corpo, None)

    def copia(s):
        n = object.__new__(Solto)
        n.deitar, n.pesada = s.deitar, s.pesada
        n.vento, n.x, n.v, n.R = s.vento.copy(), {k: x.copy() for k, x in s.x.items()}, {k: x.copy() for k, x in s.v.items()}, dict(s.R)
        return n

    def _raiz(s, c, n):
        """(giro do pai, cabeça do osso)."""
        h = c.h
        if n == "sec_manta_1":
            return c.R["Spine2"], c.p["Spine2"] + c.R["Spine2"] @ (h[n] - h["Spine2"])
        if n == "sec_topete":
            return c.R["Head"], c.p["Head"] + c.R["Head"] @ (h[n] - h["Head"])
        if n == "sec_crina_1":
            return c.R["Neck"], c.p["Neck"] + c.R["Neck"] @ (h[n] - h["Neck"])
        q = {"sec_manta_E1": "sec_manta_1", "sec_manta_D1": "sec_manta_1", "sec_manta_E2": "sec_manta_E1", "sec_manta_D2": "sec_manta_D1", "sec_crina_2": "sec_crina_1"}[n]
        return s.R[q], s.pt[q] + s.R[q] @ (h[n] - h[q])

    def _resolve(s, c, dt):
        """Um passo. dt None: põe tudo no descanso."""
        s.pt = {}
        for n in FIM:
            Rp, raiz = s._raiz(c, n)
            d0 = FIM[n] - c.h[n]
            L = np.linalg.norm(d0)
            alvo = raiz + Rp @ d0
            if dt is None:
                x = alvo
                s.v[n] = np.zeros(3)
            else:
                k, ar = FORCA[n]
                a = A(0, 0, -9.81) * (.35 if n == "sec_topete" else 1) + k * (alvo - s.x[n]) + ar * (s.vento - s.v[n])
                v = s.v[n] + a * dt
                x = s.x[n] + v * dt
                x = raiz + L * unit(x - raiz)
                x = s._limites(c, n, Rp, raiz, d0, L, x)
                s.v[n] = (x - s.x[n]) / dt
                if s.deitar and n in MANTA:                            # pano que o chão empurra não ressalta
                    s.v[n][2] = min(s.v[n][2], 1.2 * (1 - s.deitar))
                m = np.linalg.norm(s.v[n])
                if m > 4.5:
                    s.v[n] *= 4.5 / m
            s.x[n] = x
            s.pt[n] = raiz
            s.R[n] = Rp @ entre(d0, Rp.T @ (x - raiz))

    def _limites(s, c, n, Rp, raiz, d0, L, x):
        T = c.R["Spine2"]
        if n in MANTA:
            # só abre para trás e pouco para os lados
            R0 = T if n == "sec_manta_1" else Rp
            d = R0.T @ (x - raiz)
            a = math.degrees(math.atan2(d[1], -d[2])) - math.degrees(math.atan2(d0[1], -d0[2]))
            b = math.degrees(math.atan2(d[0], math.hypot(d[1], d[2]))) - math.degrees(math.atan2(d0[0], math.hypot(d0[1], d0[2])))
            a0, a1 = (-1, 34) if n == "sec_manta_1" else (-30, 60)
            bl = 7 if n == "sec_manta_1" else 13
            w = s.deitar                                               # deitado: as abas caem de lado, uma sobre a outra
            bl, a0, a1 = bl + w * (15 if n == "sec_manta_1" else 55), a0 - w * 8, a1 + w * 15
            lado = 0 if n == "sec_manta_1" else (1 if "_E" in n else -1)
            b0, b1 = (-bl, bl) if not lado else ((-4 - w * 60, bl) if lado > 0 else (-bl, 4 + w * 60))   # as abas não se cruzam
            a2, b2 = np.clip(a, a0, a1), np.clip(b, b0, b1)
            if a2 != a or b2 != b:
                aa = math.radians(a2 + math.degrees(math.atan2(d0[1], -d0[2])))
                bb = math.radians(b2 + math.degrees(math.atan2(d0[0], math.hypot(d0[1], d0[2]))))
                x = raiz + R0 @ (L * A(math.sin(bb), math.cos(bb) * math.sin(aa), -math.cos(bb) * math.cos(aa)))
            teto = -TETO.get(n, 0) * L                                 # lã pesada: levanta, mas não voa
            if s.deitar < .5 and x[2] - raiz[2] > teto:
                w = (x - raiz)[:2]
                x = raiz + np.r_[w * math.sqrt(max(L * L - teto * teto, 0)) / max(np.linalg.norm(w), 1e-9), teto]
            tr = c.R["Hips"] @ A(0, 1, 0)
            tr = unit(tr * [1, 1, 0]) if np.linalg.norm(tr[:2]) > .4 else tr
            for _ in range(2):
                R = Rp @ entre(d0, Rp.T @ (x - raiz))
                pior, emp = 0, None
                for f, la in _AMOSTRA[n]:
                    q = raiz + R @ (d0 * f + A(la, 0, 0))
                    ab = c.c[:, 1] - c.c[:, 0]
                    t = np.clip(((q - c.c[:, 0]) * ab).sum(1) / (ab * ab).sum(1), 0, 1)
                    m = q - c.c[:, 0] - ab * t[:, None]
                    fora = _RAIO + .018 - np.linalg.norm(m, axis=1)
                    # quem está à frente do eixo da perna não é empurrado para a frente: sai por trás
                    i = int(np.argmax(fora))
                    if fora[i] > pior:
                        w = m[i] - tr * (m[i] @ tr)
                        r = _RAIO[i] + .018
                        e = math.sqrt(max(0, r * r - w @ w)) - m[i] @ tr
                        pior, emp = fora[i], tr * min(e, .25) / max(f, .5)
                if emp is None:
                    break
                x = raiz + L * unit(x + emp - raiz)
            R = Rp @ entre(d0, Rp.T @ (x - raiz))
            B = _barra(n, c.h[n])                                      # o pano de verdade pousa no chão: o osso sobe e abre para trás
            for _ in range(14):
                R = Rp @ entre(d0, Rp.T @ (x - raiz))
                z = .006 + .022 * s.deitar - (raiz[2] + (B @ R.T)[:, 2].min())
                if z <= 0:
                    break
                x = raiz + L * unit(x + A(0, 0, z * .8) + tr * (z * .5 + .02) - raiz)
        elif n == "sec_crina_1":                                       # a crina passa por fora do pano
            m = T.T @ s.R["sec_manta_1"]
            pano = max(0., math.degrees(math.atan2(-m[1, 2], m[1, 1])))
            m = s.R["sec_manta_1"].T @ s.R["sec_manta_E1"]
            pano += .30 * max(0., math.degrees(math.atan2(-m[1, 2], m[1, 1])))
            d = T.T @ (x - raiz)
            r = math.atan2(d0[1], -d0[2])
            a = math.degrees(math.atan2(d[1], -d[2]) - r)
            a2 = np.clip(a, min(2.4 * pano, 36) * (1 - s.deitar) - 1, 44)
            b = math.degrees(math.atan2(d[0], math.hypot(d[1], d[2])) - math.atan2(d0[0], math.hypot(d0[1], d0[2])))
            b2 = np.clip(b, -9 - 25 * s.deitar - 18 * s.pesada, 3 + 30 * s.deitar)
            if a2 != a or b2 != b:
                aa, bb = math.radians(a2) + r, math.radians(b2) + math.atan2(d0[0], math.hypot(d0[1], d0[2]))
                x = raiz + T @ (L * A(math.sin(bb), math.cos(bb) * math.sin(aa), -math.cos(bb) * math.cos(aa)))
            x = s._cai(x, raiz, L, .64)
            if x[2] < .06:
                x = raiz + L * unit(x + A(0, 0, .06 - x[2]) - raiz)
        elif n == "sec_crina_2":
            d = Rp.T @ (x - raiz)
            r = math.atan2(d0[1], -d0[2])
            a = math.degrees(math.atan2(d[1], -d[2]) - r)
            b = math.degrees(math.atan2(d[0], math.hypot(d[1], d[2])) - math.atan2(d0[0], math.hypot(d0[1], d0[2])))
            a2, b2 = np.clip(a, -16, 20), np.clip(b, -12, 12)
            if a2 != a or b2 != b:
                aa, bb = math.radians(a2) + r, math.radians(b2) + math.atan2(d0[0], math.hypot(d0[1], d0[2]))
                x = raiz + Rp @ (L * A(math.sin(bb), math.cos(bb) * math.sin(aa), -math.cos(bb) * math.cos(aa)))
            x = s._cai(x, raiz, L, .74)
            if x[2] < .05:
                x = raiz + L * unit(x + A(0, 0, .05 - x[2]) - raiz)
        else:
            d = Rp.T @ (x - raiz)
            e = unit(d0)
            g = math.degrees(math.acos(np.clip(unit(d) @ e, -1, 1)))
            if g > 14:
                x = raiz + Rp @ (giro(np.cross(e, unit(d)), 14) @ d0)
        return x

    def _cai(s, x, raiz, L, k):
        """Crina pesada: a ponta fica sempre k * L abaixo da raiz, ou mais; a direção no plano mantém-se."""
        d = x - raiz
        k = min(k, max(0., (raiz[2] - .06) / L))                       # perto do chão estende-se nele
        if not (s.pesada or s.deitar) or d[2] <= -k * L:
            return x
        w = d[:2] / max(np.linalg.norm(d[:2]), 1e-9)
        return raiz + np.r_[w * L * math.sqrt(1 - k * k), -k * L]

    def anda(s, c0, c1, dt):
        for i in range(PASSOS):
            s._resolve(c0.entre(c1, (i + 1) / PASSOS), dt / PASSOS)


def _grava(p, S):
    for n in FIM:
        q = {"sec_manta_1": "Spine2", "sec_crina_1": "Neck", "sec_topete": "Head"}.get(n)
        Rp = p.R[q] if q else S.R[p.o.pai[n]]
        p.L[n] = Rp.T @ S.R[n]


def balanca(a, parado=None, sai=12):
    """Põe os 12 `sec_*` em todas as poses da ação. `a.solto` guarda o estado do primeiro quadro."""
    P = a.P
    N = len(P)
    dirs = [_dir_braco(p) for p in P]
    for i, p in enumerate(P):
        j = i - 1 if i else (N - 2 if a.ciclo else 0)
        ombreiras(p, dirs[j])
        p.faz()
    if a.ciclo:
        ombreiras(P[-1], dirs[-2])
        P[-1].faz()
    C = [_Corpo(p) for p in P]
    dt = np.diff(a.q) / FPS
    if a.ciclo:
        S = Solto(C[0], a.vel)
        voltas = max(3, math.ceil(8 * FPS / (N - 1)))
        for _ in range(voltas):
            for i in range(N - 1):
                S.anda(C[i], C[i + 1], dt[i])
        a.solto = S.copia()
        L = []
        for i in range(N):
            _grava(P[i], S)
            L.append({n: P[i].L[n].copy() for n in FIM})
            if i < N - 1:
                S.anda(C[i], C[i + 1], dt[i])
        a.fecho = max(X.angulo(L[0][n].T @ L[-1][n]) for n in FIM)
        for n in FIM:                                                  # o resto que não fechou distribui-se pela volta
            e = Rotation.from_matrix(L[-1][n].T @ L[0][n]).as_rotvec()
            for i in range(N):
                P[i].L[n] = L[i][n] @ Rotation.from_rotvec(e * i / (N - 1)).as_matrix()
            P[-1].L[n] = P[0].L[n].copy()
    else:
        S = parado.solto.copia()
        S.pesada = getattr(a, "crina_pesada", False)
        for i in range(N):
            _grava(P[i], S)
            if i < N - 1:
                S.vento = A(0, float(a.c["vento"](a.q[i])[0]) if "vento" in a.c else 0., 0)
                S.deitar = float(a.c["deitar"](a.q[i])[0]) if "deitar" in a.c else 0.
                S.anda(C[i], C[i + 1], dt[i])
        if sai:
            for i, p in enumerate(P):
                w = float(suave(a.n - sai, a.n, a.q[i]))
                if w > 0:
                    r = parado.P[int(round(parado.n - (a.n - a.q[i]))) - 1]
                    for n in FIM:
                        p.L[n] = p.L[n] @ X.parcial(p.L[n].T @ r.L[n], w)
        for n in FIM:
            P[0].L[n] = parado.P[0].L[n].copy()
        for n, (t0, t1, v) in getattr(a, "assente", {}).items():       # pano que acaba numa dobra escolhida: cada osso chega a seu tempo
            M = Rotation.from_rotvec(np.radians(v)).as_matrix()
            for i, p in enumerate(P):
                p.L[n] = p.L[n] @ X.parcial(p.L[n].T @ M, float(suave(t0, t1, a.q[i])))
            for _ in range(2):                                         # o embate no chão sem estalo de um quadro para o outro
                L = [p.L[n].copy() for p in P]
                for i in range(1, N - 1):
                    if a.q[i] > t0 - 8:
                        P[i].L[n] = L[i] @ Rotation.from_rotvec(.25 * (Rotation.from_matrix(L[i].T @ L[i - 1]).as_rotvec() + Rotation.from_matrix(L[i].T @ L[i + 1]).as_rotvec())).as_matrix()
    for p in P:
        p.faz()
        if "deitar" in a.c:
            _acima_do_chao(p)
    return a
