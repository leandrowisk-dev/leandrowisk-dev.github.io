"""Varinha na mão: a pega de punho fechado, a guarda e os golpes, iguais para qualquer personagem com esqueleto Mixamo. Só numpy e scipy.

O personagem dá as poses-chave (em graus e metros, eixos do Blender: frente -Y, esquerda dele +X) e a pega, medida por `pega_varinha.py`:
    base = Pose do parado          chaves = {nome: dict(...)} para `chave`          golpe(base, ...) -> uma Pose por quadro
A ordem do golpe é a do corpo: calcanhar de trás e bacia, tronco, ombro, braço, punho. A bacia só empurra (no tiro volta ao rumo do parado),
para o mesmo golpe apontar direito com as pernas de outra ação por baixo (máscara de `Spine` para cima).
"""
import json
import math
import pathlib
import struct

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro

FPS = 30
P = "mixamorig:"
YUP = np.array([(1, 0, 0), (0, 0, -1), (0, 1, 0)], float)              # glTF -> Blender
Z = np.array((0., 0, 1))
A = lambda *x: np.array(x, float)  # noqa: E731


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def giro(eixo, graus):
    return Ro.from_rotvec(np.radians(graus) * unit(eixo)).as_matrix()


def entre(a, b):
    """O giro mais curto de a para b."""
    a, b = unit(a), unit(b)
    e = np.cross(a, b)
    s = np.linalg.norm(e)
    return np.eye(3) if s < 1e-9 else giro(e, math.degrees(math.atan2(s, a @ b)))


def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def angulo(a, b):
    return math.degrees(math.acos(np.clip(unit(a) @ unit(b), -1, 1)))


# ---------------------------------------------------------------- esqueleto e poses
class Glb:
    def __init__(s, f):
        b = pathlib.Path(f).read_bytes()
        n = struct.unpack("<I", b[12:16])[0]
        s.j, s.b = json.loads(b[20:20 + n]), b[20 + n + 8:]

    def ler(s, i):
        a = s.j["accessors"][i]
        v = s.j["bufferViews"][a["bufferView"]]
        t = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        o, w = v.get("byteOffset", 0) + a.get("byteOffset", 0), np.dtype(t).itemsize * k
        st = v.get("byteStride") or w
        x = np.frombuffer(s.b, "u1", (a["count"] - 1) * st + w, o)
        x = np.lib.stride_tricks.as_strided(x, (a["count"], w), (st, 1)).copy().view(t).reshape(-1, k)
        return x / np.iinfo(np.dtype(t)).max if a.get("normalized") else x


class Corpo:
    """Descanso no mundo do Blender: h = cabeça do osso, B = eixos dele."""

    def __init__(s, nomes, pai, h, B):
        s.nomes, s.pai, s.h, s.B = nomes, pai, h, B
        s.ordem = []
        while len(s.ordem) < len(nomes):
            s.ordem += [n for n in nomes if n not in s.ordem and (not pai[n] or pai[n] in s.ordem)]
        s.desc = {n: [m for m in s.ordem if _sob(pai, m, n)] for n in nomes}

    @classmethod
    def do_glb(cls, f):
        g = Glb(f)
        no, sk = g.j["nodes"], g.j["skins"][0]
        nm = lambda i: no[i]["name"].replace(P, "")  # noqa: E731
        sobe = {f_: i for i, x in enumerate(no) for f_ in x.get("children", [])}
        J = sk["joints"]
        h, B, pai = {}, {}, {}
        for i, M in zip(J, g.ler(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)):
            W = np.linalg.inv(M)
            h[nm(i)], B[nm(i)], pai[nm(i)] = YUP @ W[:3, 3], YUP @ W[:3, :3], nm(sobe[i]) if sobe.get(i) in J else ""
        return cls([nm(i) for i in J], pai, h, B)

    def mede(s, a, b):
        return float(np.linalg.norm(s.h[a] - s.h[b]))


def _sob(pai, m, n):
    while m:
        if m == n:
            return True
        m = pai[m]
    return False


class Pose:
    """R = giro do osso no mundo a contar do descanso; p = onde está a cabeça dele."""

    def __init__(s, c, R=None, p=None):
        s.c, s.R, s.p = c, dict(R or {}), dict(p or {})

    def copia(s):
        return Pose(s.c, s.R, s.p)

    def gira(s, n, M):
        o = s.p[n]
        for m in s.c.desc[n]:
            s.R[m], s.p[m] = M @ s.R[m], o + M @ (s.p[m] - o)

    def poe(s, n, R):
        s.gira(n, R @ s.R[n].T)

    def leva(s, d):
        for m in s.p:
            s.p[m] = s.p[m] + d

    # locais ao pai, nos eixos do mundo em descanso
    def L(s, n):
        q = s.c.pai[n]
        return s.R[q].T @ s.R[n] if q else s.R[n]

    @classmethod
    def de(cls, c, L, bacia):
        s = cls(c)
        for n in c.ordem:
            q = c.pai[n]
            s.R[n] = s.R[q] @ L[n] if q else L[n]
            s.p[n] = s.p[q] + s.R[q] @ (c.h[n] - c.h[q]) if q else np.asarray(bacia, float)
        return s

    def dois(s, a, b, h, alvo, polo, dobra_min=0.):
        """Dois ossos até `alvo`, com o cotovelo (ou o joelho) para `polo`. Devolve os rumos dos dois e o que faltou."""
        c, S = s.c, s.p[a]
        L1, L2 = c.mede(a, b), c.mede(b, h)
        D = np.asarray(alvo, float) - S
        n = min(np.linalg.norm(D), math.sqrt(L1 * L1 + L2 * L2 + 2 * L1 * L2 * math.cos(math.radians(dobra_min))) * .9999)
        u = unit(D)
        x = (L1 * L1 - L2 * L2 + n * n) / (2 * n)
        po = unit(polo - u * (u @ polo))
        K = S + u * x + po * math.sqrt(max(0, L1 * L1 - x * x))
        return unit(K - S), unit(S + u * n - K), po, np.linalg.norm(D) - n

    def braco(s, l, punho, polo, mao=None, meia=.5, dobra_min=6.):
        """Braço ao punho. mao(Rf neutro, rumo do antebraço) -> giro da mão; metade da torção dela fica no antebraço."""
        c = s.c
        a, b, h = l + "Arm", l + "ForeArm", l + "Hand"
        d1, d2, po, s.falta = s.dois(a, b, h, punho, polo, dobra_min)
        Ra = _base(d1, -po) @ _base(unit(c.h[b] - c.h[a]), A(0, -1, 0)).T
        Rf = _base(d2, np.cross(np.cross(d1, -po), d2)) @ _base(unit(c.h[h] - c.h[b]), A(0, -1, 0)).T
        s.cot, s.f = angulo(d1, d2), d2
        s.poe(a, Ra)
        H = Rf if mao is None else mao(Rf, d2)
        s.tor = torcao(H @ Rf.T, d2)
        s.poe(b, giro(d2, s.tor * meia) @ Rf)
        s.poe(h, H)
        return s

    def perna(s, l, alvo, polo, pe, dedo):
        c = s.c
        a, b, h = l + "UpLeg", l + "Leg", l + "Foot"
        d1, d2, po, _ = s.dois(a, b, h, alvo, polo, .5)
        s.poe(a, _base(d1, po) @ _base(unit(c.h[b] - c.h[a]), A(0, -1, 0)).T)
        s.poe(b, _base(d2, po) @ _base(unit(c.h[h] - c.h[b]), A(0, -1, 0)).T)
        s.poe(h, pe)
        s.poe(l + "ToeBase", dedo)


def _base(d, b):
    b = unit(b - d * (b @ d))
    return np.stack([d, b, np.cross(d, b)], 1)


def torcao(M, eixo):
    q = Ro.from_matrix(M).as_quat()
    return (2 * math.degrees(math.atan2(q[:3] @ eixo, q[3])) + 180) % 360 - 180


# ---------------------------------------------------------------- a pega
class Pega:
    """eixo e meio: rumo da varinha e meio do punho dela a contar do punho da mão, com a mão em descanso; dedos: giro de cada falange a contar da mão."""

    def __init__(s, d):
        s.eixo, s.meio = unit(d["eixo"]), A(*d["meio"])
        s.dedos = {n: Ro.from_quat(q).as_matrix() for n, q in d["dedos"].items()}

    def fecha(s, p):
        for n, M in s.dedos.items():
            p.poe(n, p.R["RightHand"] @ M)

    def rumo(s, p):
        return p.R["RightHand"] @ s.eixo

    def ponto(s, p, z=0.):
        return p.p["RightHand"] + p.R["RightHand"] @ (s.meio + s.eixo * z)

    def encaixe(s, B):
        """(posição, giro xyzw) da arma no osso da mão, eixos do glTF: origem na pega, +Z ao comprido. B = eixos do osso em descanso."""
        e = unit(np.cross(s.eixo, Z))
        return B.T @ s.meio, B.T @ np.stack([e, np.cross(s.eixo, e), s.eixo], 1)


DESVIO = 33.                                                           # o mais que o punho dobra para o lado do mínimo (graus)


def aponta(p, pega, punho, polo, v, dorso, mira=8., preso=(1, 1, 1), dobra_min=6., x0=None):
    """Braço direito com a varinha a apontar para `v`, a mão perto de `punho` e as costas dela para `dorso`. A mira manda; quem cede é o lugar da mão."""
    v, dorso, punho = unit(v), unit(dorso), np.asarray(punho, float)
    preso = np.asarray(preso, float)

    def monta(y):
        q = p.copia()
        return q.braco("Right", punho + y[:3] * .1, A(*polo), lambda R, f: giro(f, y[3] * 60) @ R @ giro(Z, -y[4]) @ giro((0, 1, 0), -y[5]), dobra_min=dobra_min)

    def erro(y):
        q = monta(y)
        H = q.R["RightHand"]
        return np.r_[mira * (H @ pega.eixo - v), preso * y[:3], 1.3 * (H @ Z - dorso), .04 * (y[4] - 26), .06 * y[5], 60 * max(q.falta, 0), .03 * max(0, abs(q.tor) - 80)]
    ini = [(0, 0, 0, t, 26, 0) for t in (-1.3, -.4, .4, 1.3)] if x0 is None else [x0]
    r = min((least_squares(erro, y, bounds=([-4] * 3 + [-4, -12, -24], [4] * 3 + [4, DESVIO, 24]), x_scale=[1, 1, 1, 1, 10, 10], diff_step=1e-4) for y in ini), key=lambda r: r.cost)
    q = monta(r.x)
    pega.fecha(q)
    q.y = r.x
    return q


# ---------------------------------------------------------------- poses-chave
def _pes(p):
    r = {}
    for l in ("Left", "Right"):
        r[l] = p.p[l + "Foot"], p.R[l + "Foot"], p.R[l + "ToeBase"], unit(p.p[l + "Leg"] - (p.p[l + "UpLeg"] + p.p[l + "Foot"]) / 2) + A(0, -.3, 0)
    return r


def planta(p, pes, calcanhar=None):
    """Pés onde estão em `pes`; calcanhar = {lado: graus que ele sobe, a rodar na bola do pé}."""
    for l, (o, R, T, po) in pes.items():
        g = (calcanhar or {}).get(l, 0.)
        t = R @ (p.c.h[l + "ToeBase"] - p.c.h[l + "Foot"])
        M = giro(np.cross(unit(t * A(1, 1, 0)), Z), -g)
        p.perna(l, o + t - M @ t, po, M @ R, T)


def chave(base, pega, k):
    """k: anca, coluna, ombro = giros à volta da vertical (graus; positivo = ombro direito para a frente), inclina, bacia = deslocação (m), calcanhar,
    punho (m) ou braco = ((rumo ombro-punho), quanto estica), polo, vara, dorso, preso; esq = ((rumo), quanto estica, polo[, dedos])."""
    p, cab = base.copia(), base.R["Head"].copy()
    p.leva(A(*k.get("bacia", (0, 0, 0))))
    p.gira("Hips", giro(Z, k.get("anca", 0)))
    for n, f in (("Spine", .3), ("Spine1", .35), ("Spine2", .35)):
        p.gira(n, giro((1, 0, 0), k.get("inclina", 0) * f) @ giro(Z, k.get("coluna", 0) * f))
    p.gira("RightShoulder", giro(Z, k.get("ombro", 0)))
    p.gira("Neck", giro(Z, -(k.get("anca", 0) + k.get("coluna", 0)) * .45))
    p.poe("Head", giro((1, 0, 0), k.get("queixo", 0)) @ cab)
    planta(p, _pes(base), k.get("calcanhar"))
    if "vara" in k:
        c, S = p.c, p.p["RightArm"]
        L = c.mede("RightArm", "RightForeArm") + c.mede("RightForeArm", "RightHand")
        alvo = k["punho"] if "punho" in k else S + L * k["braco"][1] * unit(k["braco"][0])
        p = aponta(p, pega, alvo, k["polo"], k["vara"], k["dorso"], k.get("mira", 8.), k.get("preso", (1, 1, 1)), k.get("dobra_min", 6.))
    if "esq" in k:
        d, est, po, *de = k["esq"]
        L = p.c.mede("LeftArm", "LeftForeArm") + p.c.mede("LeftForeArm", "LeftHand")
        p.braco("Left", p.p["LeftArm"] + L * est * unit(d), A(*po), lambda R, f: giro(f, 55) @ R @ giro((0, 1, 0), 10))
        g, H = de[0] if de else (12, 18, 12), p.R["LeftHand"]
        for i, f in enumerate(("Index", "Middle", "Ring", "Pinky")):
            M, h = np.eye(3), p.c.h
            for j in (1, 2, 3):
                a = h[f"LeftHand{f}{j}"]
                b = h[f"LeftHand{f}{j + 1}"] if j < 3 else 2 * a - h[f"LeftHand{f}2"]
                M = M @ giro(np.cross(unit(b - a), -Z), g[j - 1] * (1 + .25 * i))
                p.poe(f"LeftHand{f}{j}", H @ M)
    return p


# ---------------------------------------------------------------- do parado ao golpe e de volta
#          quem chega antes e quem chega depois, em quadros
ATRASO = {"Hips": -.55, "Spine": -.40, "Spine1": -.30, "Spine2": -.20, "RightShoulder": -.10, "RightArm": 0., "RightForeArm": .10, "RightHand": .20, "Neck": -.2, "Head": -.2}


def _curva(t, Y, seco):
    """Hermite por troços: suave nas chaves, menos na do tiro, onde se chega com velocidade e se para de vez."""
    from scipy.interpolate import CubicHermiteSpline, PchipInterpolator
    d = PchipInterpolator(t, Y)(t, 1)
    d[0] = d[-1] = 0
    d0, d1 = d.copy(), d.copy()                                        # à saída e à chegada de cada chave
    for i in seco:
        c = (Y[i] - Y[i - 1]) / (t[i] - t[i - 1])
        d1[i], d0[i] = 1.25 * c, 0
    S = [CubicHermiteSpline(t[i:i + 2], Y[i:i + 2], [d0[i], d1[i + 1]]) for i in range(len(t) - 1)]

    def f(x):
        i = int(np.clip(np.searchsorted(t, x, "right") - 1, 0, len(S) - 1))
        return S[i](np.clip(x, t[0], t[-1]))
    return f


def golpe(base, pega, chaves, n, seco, calcanhar=()):
    """chaves: [(quadro, Pose)], a contar de 0; a primeira e a última são o parado. `seco` = quais são paragens (índices).
    calcanhar: [(quadro, {lado: graus})]. Devolve n + 1 poses e as funções de cada osso."""
    c, t = base.c, np.array([q for q, _ in chaves], float)
    soltos = [o for o in c.ordem if o.startswith("sec_")]
    B = {o: base.L(o) for o in c.ordem}
    F = {}
    for o in c.ordem:
        if o in soltos or "Leg" in o or "Foot" in o or "Toe" in o:
            continue
        v = [Ro.from_matrix(B[o].T @ p.L(o)).as_rotvec() for _, p in chaves]
        for i in range(1, len(v)):                                     # a mesma volta, sem saltar de lado
            a = np.linalg.norm(v[i])
            if a > 1e-6:
                alt = v[i] * (1 - 2 * math.pi / a)
                if np.linalg.norm(alt - v[i - 1]) < np.linalg.norm(v[i] - v[i - 1]):
                    v[i] = alt
        d = np.where((np.arange(len(t)) > 0) & (np.arange(len(t)) <= max(seco)), ATRASO.get(o, .15 if o.startswith("Right") else 0.), 0.)
        F[o] = _curva(t + d, np.array(v), seco)
    H = _curva(t + np.where((np.arange(len(t)) > 0) & (np.arange(len(t)) <= max(seco)), ATRASO["Hips"], 0.), np.array([p.p["Hips"] for _, p in chaves]), seco)
    pes, K = _pes(base), calcanhar or [(0, {}), (n, {})]
    G = {l: _curva(np.array([q for q, _ in K], float), np.array([[g.get(l, 0.)] for _, g in K], float), ()) for l in ("Left", "Right")}

    j = base.copia()
    planta(j, pes)
    J = {l + o: Ro.from_matrix(j.L(l + o).T @ B[l + o]).as_rotvec() for l in ("Left", "Right") for o in ("UpLeg", "Leg")}

    def pose(q):
        L = {o: B[o] @ Ro.from_rotvec(F[o](q)).as_matrix() if o in F else B[o] for o in c.ordem}
        p = Pose.de(c, L, H(q))
        planta(p, pes, {l: float(G[l](q)[0]) for l in G})
        x = 1 - float(suave(0, 3, q)) + float(suave(n - 6, n, q))       # nas pontas, o joelho exatamente como no parado
        if x > 0:
            R = {o: p.R[o] for o in p.R if "Foot" in o or "Toe" in o}
            onde = {l: p.p[l + "Foot"].copy() for l in ("Left", "Right")}
            for l in ("Left", "Right"):
                for o in (l + "UpLeg", l + "Leg"):
                    p.poe(o, p.R[c.pai[o]] @ p.L(o) @ Ro.from_rotvec(J[o] * x).as_matrix())
                q, j_, a, t = l + "UpLeg", l + "Leg", l + "Foot", onde[l]     # e o pé de volta ao sítio: dobra o joelho o que faltar e roda a perna da anca
                for _ in range(3):
                    e, v = unit(p.p[a] - p.p[q]), p.p[a] - p.p[j_]
                    m = unit(np.cross(p.p[j_] - p.p[q], v))
                    p.gira(j_, giro(m, math.degrees((np.linalg.norm(t - p.p[q]) - np.linalg.norm(p.p[a] - p.p[q])) / (np.cross(m, v) @ e))))
                p.gira(q, entre(p.p[a] - p.p[q], t - p.p[q]))
                for o in (l + "Foot", l + "ToeBase"):
                    p.poe(o, R[o])
        return p
    return [pose(q) for q in range(n + 1)], pose


def ciclo(poses, pega, g, balanco=None):
    """Troca só o braço direito (do ombro à mão) e os dedos de um ciclo. g: punho a contar do ombro, polo, vara, dorso.
    balanco(fração) -> (quanto o punho anda, quanto a vara roda), pequeno."""
    N, out = len(poses) - 1, []
    y = None
    for volta in range(2):                                             # a segunda volta parte do fim da primeira: fecha
        out = []
        for i in range(N):
            dP, dv = balanco(i / N) if balanco else ((0, 0, 0), (0, 0, 0))
            p = poses[i].copia()
            q = aponta(p, pega, p.p["RightArm"] + A(*g["punho"]) + A(*dP), g["polo"], unit(g["vara"]) + A(*dv), g["dorso"], preso=(2, 2, 2), x0=y)
            y = q.y
            out.append(q)
    return out + [out[0].copia()]


def fase_do_passo(poses):
    """Fração do ciclo em que o pé esquerdo vai mais à frente: é quando o braço direito avança."""
    d = [p.p["LeftFoot"][1] - p.p["RightFoot"][1] for p in poses[:-1]]
    return int(np.argmin(d)) / len(d)


# ---------------------------------------------------------------- os dois golpes
TRAS, PASSA = ((.62, .60, -.55), .90, (.2, .6, -.7)), ((.80, -.10, -.60), .86, (.5, .5, -.6))
FRENTE, SALTA = (0, -1, .05), (0, -1, .068)                              # 3 graus para cima, que o tronco inclinado do correr come; no coice, 4
N, EFEITO, CANCELA = 21, dict(wand_1=.16, wand_2=.14), .35
#            quadro a contar de 0; as chaves 3 a 6 são a paragem: chega, coice, assenta, segura
TEMPOS = dict(wand_1=[(0, "guarda"), (1.8, "armar"), (2.75, "chicote"), (3.95, "tiro"), (5.5, "coice"), (7, "tiro"), (9.3, "tiro"), (13.5, "volta"), (N, "guarda")],
              wand_2=[(0, "guarda"), (1.8, "armar2"), (2.9, "corte"), (4, "trava"), (5, "coice2"), (6.5, "trava"), (8.8, "trava"), (13, "volta2"), (N, "guarda")])
CALCANHAR = dict(wand_1=[(0, {}), (2, dict(Left=4)), (4.4, dict(Left=24)), (9, dict(Left=22)), (15, {}), (N, {})],
                 wand_2=[(0, {}), (2, dict(Right=10)), (4, dict(Left=14)), (9, dict(Left=12)), (15, {}), (N, {})])


def rumo_do_passo(base, anda):
    """Graus que a bacia do andar, em média, roda em relação à do parado."""
    d = sum(p.R["Hips"] @ A(0, -1, 0) for p in anda[:-1])
    return torcao(entre((base.R["Hips"] @ A(0, -1, 0)) * A(1, 1, 0), d * A(1, 1, 0)), Z)


def duelo(base, pega, g, armar, cruza, roda=1., passa=None, passo=0.):
    """Poses-chave dos dois golpes. base = parado já com a guarda; g = a guarda (punho no mundo, polo, vara, dorso); armar e cruza = onde o punho arma num e noutro (m);
    roda = quanto o corpo recua ao armar; passa = por onde a mão esquerda passa a caminho de trás, se não estiver já ao lado dela;
    passo = `rumo_do_passo`: no tiro a bacia fica virada como a andar, para o golpe apontar em frente parado e em andamento.
    wand_1, estocada: a mão arma ao lado da têmpora, a bacia abre primeiro, o ombro direito entra e o braço vai em linha reta ao alvo.
    wand_2, revés: arma cruzado diante do peito, corta para fora e trava no alvo. A mão esquerda fica com o corpo: não acompanha. Nos dois a varinha aponta em frente e o antebraço cede os 33 graus do punho."""
    k = {}
    k["armar"] = dict(anca=-14 * roda, coluna=-24 * roda, ombro=-8, inclina=-4, bacia=(0, .03, -.025), punho=armar, polo=(-1, -.15, -.45), vara=(-.05, .50, .86), dorso=(-.62, .70, .1))
    k["chicote"] = dict(anca=5, coluna=10, ombro=6, inclina=2, bacia=(0, -.045, -.04), braco=((-.60, -.62, .40), .74), polo=(-.78, -.30, -.50), vara=(-.05, .02, 1), dorso=(-.85, .45, .1), **(dict(esq=passa) if passa else {}))
    tiro = dict(anca=passo, vara=FRENTE, mira=40., preso=(.5, 1, 2), dobra_min=12)
    k["tiro"] = dict(tiro, coluna=42 - passo * .5, ombro=17, inclina=5, queixo=4, bacia=(0, -.075, -.035), braco=((-.20, -1, -.05), .955), polo=(-.70, .10, -.62), dorso=(-.50, .05, .86), esq=TRAS)
    k["coice"] = dict(k["tiro"], coluna=37 - passo * .5, ombro=12, inclina=2, bacia=(0, -.066, -.035), braco=((-.20, -1, -.02), .93), vara=SALTA)
    k["volta"] = dict(coluna=16, ombro=6, inclina=2, bacia=(0, -.03, -.015), **dict(g, punho=A(*g["punho"]) + A(.03, -.09, .01), vara=(.01, -.90, .36)))
    k["armar2"] = dict(anca=12 * roda, coluna=30 * roda, ombro=16, inclina=6, bacia=(.01, .02, -.05), punho=cruza, polo=(-.75, -.35, -.62), vara=(.72, .38, .58), dorso=(-.15, -.95, .28))
    k["corte"] = dict(anca=-5, coluna=18, ombro=12, inclina=5, bacia=(-.005, -.04, -.05), braco=((.02, -.96, -.08), .86), polo=(-.80, -.05, -.60), vara=(.62, -.76, .18), dorso=(-.40, -.35, .85))
    k["trava"] = dict(tiro, coluna=-4, ombro=4, inclina=4, queixo=3, bacia=(-.02, -.06, -.04), braco=((-.34, -1, -.05), .955), polo=(-.78, .15, -.55), dorso=(-.45, .05, .88))
    k["coice2"] = dict(k["trava"], coluna=-8, ombro=0, inclina=1, bacia=(-.02, -.052, -.04), braco=((-.34, -1, -.02), .93), vara=SALTA)
    k["volta2"] = dict(coluna=0, ombro=2, inclina=1, bacia=(-.01, -.02, -.02), **dict(g, punho=A(*g["punho"]) + A(-.02, -.035, .0), vara=(-.01, -.90, .36)))
    return dict({n: chave(base, pega, d) for n, d in k.items()}, guarda=base)


def faz_golpe(nome, base, pega, K):
    return golpe(base, pega, [(q, K[n]) for q, n in TEMPOS[nome]], N, [3], CALCANHAR[nome])


# ---------------------------------------------------------------- o que balança, por mola
def balanca(poses, em, tipos, volta=(13, 21), sub=6):
    """Pêndulos e panos `sec_*` de um golpe, com atraso. em(q) = pose num quadro qualquer (sem balanço); tipos: {prefixo: (pende?, rigidez, ar, comprimento, máximo em graus)}.
    O que pende fica a prumo; o pano segue o osso de que sai. Parte do parado e volta a ele entre os quadros de `volta`."""
    c, b, n = poses[0].c, poses[0], len(poses)
    S = [(o, next(v for k, v in tipos.items() if o.startswith(k))) for o in c.ordem if any(o.startswith(k) for k in tipos)]
    W, w, L0 = {o: b.R[o].copy() for o, _ in S}, {o: np.zeros(3) for o, _ in S}, {o: b.L(o) for o in c.ordem}
    dt = 1 / FPS / sub
    ant, vant = {o: b.p[o] for o, _ in S}, {o: np.zeros(3) for o, _ in S}
    for i in range(1, (n - 1) * sub + 1):
        p = em(i / sub)
        for o, (pende, k, ar, comp, lim) in S:
            q = c.pai[o]
            p.p[o] = p.p[q] + p.R[q] @ (c.h[o] - c.h[q])
            v = (p.p[o] - ant[o]) / dt
            a = np.clip((v - vant[o]) / dt, -60, 60)
            ant[o], vant[o] = p.p[o], v
            if pende:
                D = p.R[q] @ b.R[q].T
                alvo = giro(Z, torcao(D, Z)) @ b.R[o]
            else:
                alvo = p.R[q] @ L0[o]
            d = W[o] @ c.B[o][:, 1]
            e = Ro.from_matrix(alvo @ W[o].T).as_rotvec()
            w[o] += dt * (k * e - ar * w[o] + np.cross(d, -a) / comp * .5)
            W[o] = Ro.from_rotvec(w[o] * dt).as_matrix() @ W[o]
            e = Ro.from_matrix(W[o] @ alvo.T).as_rotvec()
            g = math.degrees(np.linalg.norm(e))
            if g > lim:
                W[o] = giro(e, lim) @ alvo
                w[o] *= .5
            p.R[o] = W[o]
        if i % sub == 0:
            t, f = i // sub, poses[i // sub]
            x = float(suave(*volta, t))
            for o in c.ordem:
                if o in W:
                    L = f.R[c.pai[o]].T @ W[o]
                    D = Ro.from_matrix(L0[o].T @ L).as_rotvec() * (1 - x)
                    f.R[o] = f.R[c.pai[o]] @ L0[o] @ Ro.from_rotvec(D).as_matrix()
                elif c.pai[o] in W or o.startswith("sec_"):
                    f.R[o] = f.R[c.pai[o]] @ L0[o]
                if o.startswith("sec_"):
                    f.p[o] = f.p[c.pai[o]] + f.R[c.pai[o]] @ (c.h[o] - c.h[c.pai[o]])
    return poses


# ---------------------------------------------------------------- contas
def contas(p, pega):
    v, f = pega.rumo(p), unit(p.p["RightHand"] - p.p["RightForeArm"])
    H = p.R["RightHand"]
    return dict(sobe=math.degrees(math.asin(np.clip(v[2], -1, 1))), lado=math.degrees(math.atan2(-v[0], -v[1])), vara_antebraco=angulo(v, f), punho=angulo(H @ A(-1, 0, 0), f),
                cotovelo=angulo(f, p.p["RightForeArm"] - p.p["RightArm"]), mao_ombro=float(p.p["RightHand"][2] - p.p["RightArm"][2]))


def locais(poses):
    """({osso: posições}, {osso: giros xyzw}) dos nós do glTF."""
    c, T, R = poses[0].c, {}, {}
    for n in c.nomes:
        q = c.pai[n]
        W = np.array([p.R[n] @ c.B[n] for p in poses])
        x = np.array([p.p[n] for p in poses])
        if q:
            K = np.array([p.R[q] @ c.B[q] for p in poses]).transpose(0, 2, 1)
            W, x = K @ W, np.einsum("nij,nj->ni", K, x - np.array([p.p[q] for p in poses]))
        else:
            W, x = YUP.T @ W, x @ YUP
        r = Ro.from_matrix(W).as_quat()
        for i in range(1, len(r)):
            if r[i] @ r[i - 1] < 0:
                r[i] = -r[i]
        nome = n if n.startswith("sec_") else P + n
        T[nome], R[nome] = x, r
    return T, R


def poses_do_glb(c, f, acao):
    """As poses de uma ação de um .glb com o mesmo esqueleto, uma por chave."""
    g = Glb(f)
    an = next(a for a in g.j["animations"] if a["name"] == acao)
    D, n = {}, 1
    for k in an["channels"]:
        x = g.ler(an["samplers"][k["sampler"]]["output"]).astype(float)
        D[g.j["nodes"][k["target"]["node"]]["name"].replace(P, ""), k["target"]["path"]] = x
        n = max(n, len(x))
    out = []
    for i in range(n):
        s = Pose(c)
        for o in c.ordem:
            q, b = c.pai[o], None
            W0 = c.B[q].T @ c.B[o] if q else YUP.T @ c.B[o]
            t0 = c.B[q].T @ (c.h[o] - c.h[q]) if q else YUP.T @ c.h[o]
            r, t = D.get((o, "rotation")), D.get((o, "translation"))
            r = W0 if r is None else Ro.from_quat(r[min(i, len(r) - 1)]).as_matrix()
            t = t0 if t is None else t[min(i, len(t) - 1)]
            b = s.R[q] @ c.B[q] if q else YUP
            s.R[o], s.p[o] = b @ r @ c.B[o].T, b @ t + (s.p[q] if q else 0)
        out.append(s)
    return out
