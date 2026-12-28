"""Motor das ações do Cavaleiro da Morte: curvas, pose por quadro, pegas dentro do que um punho faz, e leitura/escrita de .glb.

As ações estão em `animar.py`; manta, crina, topete e ombreiras em `balanco.py`; as contas em `medir.py`.
Metros, graus, frente = -Y, esquerda dele = +X, chão em z 0. Quadro q = (q - 1) / 30 s, e pode ser fracionário. Só numpy e scipy.

O corpo é dado por canais (bacia, coluna, cabeça, pés); os braços, por poses-chave resolvidas uma vez por cinemática inversa e
depois misturadas junta a junta. Assim a mão anda em arco e o punho nunca passa pelo que as chaves não têm."""
import json
import math
import os
import pathlib
import struct

import numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation

AQUI = pathlib.Path(__file__).resolve().parent
GLBS = pathlib.Path(os.environ.get("CAVALEIRO_GLB", AQUI))            # onde ler o esqueleto e as malhas (só leitura)
FPS = 30
P = "mixamorig:"
A = lambda *p: np.array(p, float)  # noqa: E731
LADOS = (("Left", 1), ("Right", -1))
BRACO = ("Shoulder", "Arm", "ForeArm", "Hand")
PEGA = A(-.080, 0, -.048)                                             # meio da pega, da cabeça de RightHand, em descanso
TORNO = .104                                                          # tornozelo com a sola no chão
CALCANHAR = A(0, .070, -TORNO)                                        # beira do tacão, a partir do tornozelo


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-12)


def giro(eixo, graus):
    return Rotation.from_rotvec(unit(eixo) * math.radians(graus)).as_matrix()


def euler(v):
    """x = baixa para a frente, y = tomba para o lado, z = roda para a esquerda dele."""
    return Rotation.from_euler("xyz", v, degrees=True).as_matrix()


def quadro(y, z):
    y = unit(y)
    z = np.asarray(z, float)
    z = unit(z - y * (y @ z))
    return np.stack([np.cross(y, z), y, z], 1)


def angulo(R):
    return math.degrees(math.acos(np.clip((np.trace(R) - 1) / 2, -1, 1)))


def parcial(R, f):
    return Rotation.from_rotvec(Rotation.from_matrix(R).as_rotvec() * f).as_matrix()


def entre(a, b):
    """A rotação mais curta que leva a para b."""
    a, b = unit(a), unit(b)
    c = np.cross(a, b)
    s = np.linalg.norm(c)
    return np.eye(3) if s < 1e-9 else giro(c, math.degrees(math.atan2(s, a @ b)))


def suave(a, b, x):
    u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return u * u * u * (u * (6 * u - 15) + 10)


# ---------------------------------------------------------------- .glb
class Glb:
    def __init__(s, arq):
        b = pathlib.Path(arq).read_bytes()
        n = struct.unpack("<I", b[12:16])[0]
        s.j = json.loads(b[20:20 + n])
        s.bin = b[28 + n:28 + n + struct.unpack("<I", b[20 + n:24 + n])[0]]

    def ler(s, i):
        a = s.j["accessors"][i]
        v = s.j["bufferViews"][a["bufferView"]]
        t = {5120: "i1", 5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        x = np.frombuffer(s.bin, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0))
        return x.reshape(-1, k) if k > 1 else x

    def ossos(s):
        """nome -> (pai, matriz 4x4 em descanso no mundo do Blender), pais primeiro."""
        N, out = s.j["nodes"], {}
        juntas = set(s.j["skins"][0]["joints"])
        C = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])

        def vai(i, M, pai):
            x = N[i]
            m = np.eye(4)
            m[:3, :3] = Rotation.from_quat(x.get("rotation", [0, 0, 0, 1])).as_matrix()
            m[:3, 3] = x.get("translation", [0, 0, 0])
            M = M @ m
            if i in juntas:
                out[x["name"]] = (pai, C @ M)
                pai = x["name"]
            for c in x.get("children", []):
                vai(c, M, pai)
        for i in s.j["scenes"][s.j.get("scene", 0)]["nodes"]:
            vai(i, np.eye(4), None)
        return out

    def malha(s, nomes):
        """(V, F, W) no mundo do Blender; vértices iguais juntos."""
        p = s.j["meshes"][0]["primitives"][0]
        at = p["attributes"]
        V = s.ler(at["POSITION"]).astype(float)
        V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)
        J, w = s.ler(at["JOINTS_0"]).astype(int), s.ler(at["WEIGHTS_0"]).astype(float)
        w = w / w.sum(1, keepdims=True)
        para = np.array([nomes.index(s.j["nodes"][k]["name"]) for k in s.j["skins"][0]["joints"]])
        W = np.zeros((len(V), len(nomes)))
        for c in range(4):
            np.add.at(W, (np.arange(len(V)), para[J[:, c]]), w[:, c])
        F = s.ler(p["indices"]).astype(int).reshape(-1, 3)
        _, um, inv = np.unique(np.c_[V, W].round(6), axis=0, return_index=True, return_inverse=True)
        return V[um], inv.ravel()[F], W[um]

    def grava(s, arq):
        d = bytearray(s.bin)
        while len(d) % 4:
            d.append(0)
        s.j["buffers"] = [dict(byteLength=len(d))]
        js = json.dumps(s.j, separators=(",", ":"), ensure_ascii=False).encode()
        js += b" " * (-len(js) % 4)
        pathlib.Path(arq).write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(d)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(d), b"BIN\0") + bytes(d))

    def sem_acoes(s):
        """Tira as ações e os dados delas, se estiverem no fim do ficheiro (é onde `com_acoes` as põe)."""
        if s.j.get("animations"):
            c = min(q[k] for x in s.j["animations"] for q in x["samplers"] for k in ("input", "output"))
            v = s.j["accessors"][c]["bufferView"]
            s.bin = s.bin[:s.j["bufferViews"][v]["byteOffset"]]
            s.j["accessors"], s.j["bufferViews"] = s.j["accessors"][:c], s.j["bufferViews"][:v]
        s.j.pop("animations", None)
        return s

    def so_esqueleto(s):
        """Fica só com os ossos: sem malha, material nem imagem."""
        j = s.j
        sk = j["skins"][0]
        ib = s.ler(sk["inverseBindMatrices"]).astype("<f4").tobytes()
        fora = {i for i, x in enumerate(j["nodes"]) if "mesh" in x}
        novo = {i: k for k, i in enumerate(i for i in range(len(j["nodes"])) if i not in fora)}
        nos = []
        for i, x in enumerate(j["nodes"]):
            if i not in fora:
                x = dict(x)
                if "children" in x:
                    x["children"] = [novo[c] for c in x["children"] if c not in fora]
                nos.append(x)
        s.j = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(name="Scene", nodes=[novo[i] for i in j["scenes"][0]["nodes"] if i not in fora])], nodes=nos,
                   skins=[dict(name="esqueleto", joints=[novo[i] for i in sk["joints"]], inverseBindMatrices=0)],
                   accessors=[dict(bufferView=0, componentType=5126, count=len(sk["joints"]), type="MAT4")], bufferViews=[dict(buffer=0, byteOffset=0, byteLength=len(ib))])
        s.bin = ib
        return s

    def com_acoes(s, acoes):
        """acoes: [(nome, tempos (n,), {osso: posições (n, 3)}, {osso: giros xyzw (n, 4)})], locais do osso no glTF."""
        s.sem_acoes()
        d, j = bytearray(s.bin), s.j

        def poe(x, tipo, lim=False):
            while len(d) % 4:
                d.append(0)
            x = np.asarray(x, "<f4")
            j["bufferViews"].append(dict(buffer=0, byteOffset=len(d), byteLength=x.nbytes))
            a = dict(bufferView=len(j["bufferViews"]) - 1, componentType=5126, count=len(x), type=tipo)
            if lim:
                a |= dict(min=[float(x.min())], max=[float(x.max())])
            d.extend(x.tobytes())
            j["accessors"].append(a)
            return len(j["accessors"]) - 1
        no = {x["name"]: i for i, x in enumerate(j["nodes"])}
        j["animations"] = []
        for nome, t, T, R in acoes:
            tt, t2 = poe(t, "SCALAR", True), poe(t[[0, -1]], "SCALAR", True)
            ch, sa = [], []
            for via, D, tipo in (("translation", T, "VEC3"), ("rotation", R, "VEC4")):
                for b, x in D.items():
                    fixo = np.abs(x - x[0]).max() < 1e-7
                    sa.append(dict(input=t2 if fixo else tt, output=poe(x[[0, -1]] if fixo else x, tipo), interpolation="LINEAR"))
                    ch.append(dict(sampler=len(sa) - 1, target=dict(node=no[b], path=via)))
            j["animations"].append(dict(name=nome, channels=ch, samplers=sa))
        s.bin = bytes(d)
        return s


# ---------------------------------------------------------------- curvas
class Curva:
    """[(quadro, valor[, modo])] -> função do quadro. Hermite que não passa dos extremos.
    modo: 'p' pára na chave; 'c' canto (pancada); 'l' lança (já sai com a velocidade do troço seguinte); 'm' passa pela chave com a velocidade média."""

    def __init__(s, chaves, T=None):
        K = sorted(chaves, key=lambda c: c[0])
        t = np.array([c[0] for c in K], float)
        Y = np.array([np.atleast_1d(np.asarray(c[1], float)) for c in K])
        m = [c[2] if len(c) > 2 else "" for c in K]
        if T:
            assert t[-1] - t[0] < T, "a última chave de um ciclo não repete a primeira"
            t, Y, m = np.r_[t - T, t, t + T], np.vstack([Y, Y, Y]), m * 3
        s.t, s.Y, s.T = t, Y, T
        if len(t) == 1:
            return
        h = np.diff(t)
        d = np.diff(Y, axis=0) / h[:, None]
        e, f = np.zeros_like(Y), np.zeros_like(Y)
        for i in range(len(t)):
            a, b = d[max(i - 1, 0)], d[min(i, len(d) - 1)]
            if m[i] == "p" or i in (0, len(t) - 1) and not m[i]:
                continue
            if m[i] == "c":
                e[i], f[i] = a * 1.5, b * .5
            elif m[i] == "l":
                e[i] = f[i] = b
            elif m[i] == "m":
                h0, h1 = h[max(i - 1, 0)], h[min(i, len(h) - 1)]
                e[i] = f[i] = (a * h1 + b * h0) / (h0 + h1)
            else:
                h0, h1 = h[max(i - 1, 0)], h[min(i, len(h) - 1)]
                w1, w2 = 2 * h1 + h0, h1 + 2 * h0
                with np.errstate(divide="ignore", invalid="ignore"):
                    g = (w1 + w2) / (w1 / a + w2 / b)
                e[i] = f[i] = np.where(a * b > 0, g, 0)
        s.h, s.e, s.f = h, e, f

    def __call__(s, q):
        if len(s.t) == 1:
            return s.Y[0].copy()
        if s.T:
            q = (q - s.t[len(s.t) // 3]) % s.T + s.t[len(s.t) // 3]
        k = int(np.clip(np.searchsorted(s.t, q, side="right") - 1, 0, len(s.h) - 1))
        u = float(np.clip((q - s.t[k]) / s.h[k], 0, 1))
        H = s.h[k]
        return (2 * u ** 3 - 3 * u ** 2 + 1) * s.Y[k] + (u ** 3 - 2 * u ** 2 + u) * H * s.f[k] + (3 * u ** 2 - 2 * u ** 3) * s.Y[k + 1] + (u ** 3 - u ** 2) * H * s.e[k + 1]


# ---------------------------------------------------------------- esqueleto
class Ossos:
    def __init__(s, arq):
        o = Glb(arq).ossos()
        s.nomes = [n.replace(P, "") for n in o]
        s.pai = {n.replace(P, ""): (p or "").replace(P, "") for n, (p, _) in o.items()}
        s.h = {n.replace(P, ""): M[:3, 3] for n, (_, M) in o.items()}
        s.B = {n.replace(P, ""): M[:3, :3] for n, (_, M) in o.items()}

    def glb(s, n):
        return n if n.startswith("sec_") else P + n


_o = {}


def oss():
    if "o" not in _o:
        _o["o"] = Ossos(GLBS / "cavaleiro-da-morte_leve.glb")
    return _o["o"]


class Pose:
    """L = giro de cada osso em relação ao pai (eixos do mundo em descanso); R, p = no mundo."""

    def __init__(s):
        s.o = oss()
        s.L = {n: np.eye(3) for n in s.o.nomes}
        s.bacia = s.o.h["Hips"].copy()
        s.desliza = {}                                                 # ombreiras, nos eixos do peito
        s.faz()

    def faz(s):
        o = s.o
        s.R, s.p = {}, {}
        for n in o.nomes:
            q = o.pai[n]
            if not q:
                s.R[n], s.p[n] = s.L[n], s.bacia
                continue
            s.R[n] = s.R[q] @ s.L[n]
            s.p[n] = s.p[q] + s.R[q] @ (o.h[n] - o.h[q]) + (s.R["Spine2"] @ s.desliza[n] if n in s.desliza else 0)
        return s

    def leva(s, n, x):
        return s.p[n] + s.R[n] @ (np.asarray(x, float) - s.o.h[n])

    def matrizes(s):
        """(ossos, 3, 4) de deformação, na ordem de `nomes`."""
        return np.stack([np.c_[s.R[n], s.p[n] - s.R[n] @ s.o.h[n]] for n in s.o.nomes])


def dois_ossos(a, alvo, L1, L2, polo):
    v = np.asarray(alvo, float) - a
    d = np.linalg.norm(v)
    m = min(d, (L1 + L2) * .997)
    u = v / d
    p = np.asarray(polo, float)
    p = unit(p - u * (u @ p))
    c = (L1 * L1 + m * m - L2 * L2) / (2 * L1 * m)
    return a + u * L1 * c + p * L1 * math.sqrt(max(0, 1 - c * c)), a + u * m, d - m


# ---------------------------------------------------------------- braço
def comp(l):
    h = oss().h
    return np.linalg.norm(h[l + "ForeArm"] - h[l + "Arm"]), np.linalg.norm(h[l + "Hand"] - h[l + "ForeArm"])


def braco_ik(l, ombro, punho, polo):
    """(giro do braço, giro do antebraço sem torção, cotovelo, punho, quanto faltou)."""
    k = 1 if l == "Left" else -1
    j, t, falta = dois_ossos(ombro, punho, *comp(l), polo)
    a, f = unit(j - ombro), unit(t - j)
    g = math.degrees(math.acos(np.clip(a @ f, -1, 1)))
    # em descanso o cotovelo aponta para +Y e a dobradiça é z
    tras = -(f - a * (a @ f)) if g > .5 else np.asarray(polo, float)
    Ra = quadro(a, tras) @ quadro(A(k, 0, 0), (0, 1, 0)).T
    return Ra, Ra @ cotovelo_de(l, g), j, t, falta


def dobra_de(l, Ra, Rf):
    """Dobra do cotovelo em graus: em relação ao braço, o antebraço sem torção só roda na dobradiça (z)."""
    return angulo(Ra.T @ Rf)


def cotovelo_de(l, g):
    return giro((0, 0, 1), -g if l == "Left" else g)


def punho_de(l, Rf, H):
    """Mão H contra o antebraço sem torção Rf -> (torção, dobra, desvio) em graus.
    torção: 0 = palma para baixo no T, + = vira a palma para cima (até uns 150); dobra: + = para a palma; desvio: + = para o mindinho."""
    k = 1 if l == "Left" else -1
    M = Rf.T @ H
    d = M @ A(k, 0, 0)
    S = entre(A(k, 0, 0), d)
    T = S.T @ M                                                        # torção à volta do eixo do antebraço
    tor = math.degrees(math.atan2(T[2, 1], T[1, 1]))                   # à volta de +X do mundo
    tor = -tor                                                         # nos dois lados, a mesma conta: o polegar (-Y) sobe
    dt = T.T @ d                                                       # direção dos dedos nos eixos da mão
    dobra = math.degrees(math.atan2(-dt[2], k * dt[0]))
    desvio = math.degrees(math.asin(np.clip(dt[1], -1, 1)))
    return tor, dobra, desvio


def mao_de(l, Rf, tor, dobra, desvio):
    """O inverso de `punho_de`."""
    k = 1 if l == "Left" else -1
    T = giro((1, 0, 0), -tor)
    b, e = math.radians(dobra), math.radians(desvio)
    d = T @ A(k * math.cos(e) * math.cos(b), math.sin(e), -math.cos(e) * math.sin(b))
    return Rf @ entre(A(k, 0, 0), d) @ T


LIM = dict(tor=(-12, 150), dobra=(-38, 45), desvio=(-24, 40))


def custo_punho(t, b, d):
    c = 0
    for v, (a, z), w in ((t, LIM["tor"], 1), (b, LIM["dobra"], 1), (d, LIM["desvio"], 1)):
        c += w * (max(0, a - v) ** 2 + max(0, v - z) ** 2) * .05
    return c + ((t - 65) / 90) ** 2 * .25 + (b / 45) ** 2 * .5 + ((d - 8) / 35) ** 2 * .5


_enc = {}


def resolve_espada(ombro, pega, lamina, polo, chapa=None, solto=1.0, peso_chapa=2.0, perto=None, gume=None, firme=4000, dob=None):
    """Braço direito com a espada: a pega em `pega`, a lâmina para `lamina`, o cotovelo para `polo`. Cede um pouco na lâmina e no
    cotovelo para o punho ficar no que um punho faz. chapa = para onde deve virar a palma (sem sinal); gume = o sentido do corte: um dos fios da espada vai à frente;
    perto e firme = a torção da chave anterior e quanto custa largá-la (menor = mais preso); dob = a dobra do punho que se quer.
    Devolve (Ra, (dobra do cotovelo, torção, dobra, desvio), conta)."""
    pega, lamina, polo = np.asarray(pega, float), unit(lamina), unit(polo)
    u0 = unit(pega - ombro)
    ex = unit(np.cross(lamina, (0, 0, 1) if abs(lamina[2]) < .95 else (0, 1, 0)))
    ey = np.cross(lamina, ex)

    def monta(v):
        g, sw, a, b = v
        d = unit(lamina + ex * math.tan(math.radians(np.clip(a, -80, 80))) + ey * math.tan(math.radians(np.clip(b, -80, 80))))
        q = quadro(d, (0, 0, 1) if abs(d[2]) < .95 else (0, 1, 0))
        ded = giro(d, g) @ q[:, 2]
        H = np.stack([-ded, -d, np.cross(-ded, -d)], 1)                # mão em descanso: dedos -x, polegar -y
        w = pega - H @ PEGA
        Ra, Rf, j, t, falta = braco_ik("Right", ombro, w, giro(u0, sw) @ polo)
        return d, H, Ra, Rf, j, falta

    def custo(v):
        d, H, Ra, Rf, j, falta = monta(v)
        c = custo_punho(*punho_de("Right", Rf, H)) + (v[1] / 25) ** 2 * .3 + ((v[2] ** 2 + v[3] ** 2) / 100) * .8 / solto ** 2 + 4e4 * max(0, falta) ** 2
        if chapa is not None:
            c += peso_chapa * (1 - abs(H[:, 2] @ unit(chapa)))
        if gume is not None:
            g = np.asarray(gume, float)
            c += 9 * (1 - abs(H @ encaixe("espada")[1][:, 1] @ unit(g - d * (g @ d))))
        if dob is not None:
            c += ((punho_de("Right", Rf, H)[1] - dob) / 14) ** 2
        if perto is not None:                                          # da chave anterior: o antebraço não dá a volta
            c += (punho_de("Right", Rf, H)[0] - perto) ** 2 / firme
        return c
    m = None
    for g in range(0, 360, 30):
        r = minimize(custo, (g, 0, 0, 0), method="Nelder-Mead", options=dict(maxiter=500, xatol=.05, fatol=1e-4, initial_simplex=np.array([[g, 0, 0, 0], [g + 25, 0, 0, 0], [g, 15, 0, 0], [g, 0, 10, 0], [g, 0, 0, 10]], float)))
        if m is None or r.fun < m.fun:
            m = r
    d, H, Ra, Rf, j, falta = monta(m.x)
    t, b, e = punho_de("Right", Rf, H)
    lam = math.degrees(math.acos(np.clip(d @ lamina, -1, 1)))
    return Ra, (dobra_de("Right", Ra, Rf), t, b, e), dict(tor=t, dobra=b, desvio=e, lamina=lam, falta=falta, cotovelo=j, custo=m.fun)


def resolve_livre(l, ombro, punho, polo, mao=(70, 0, 0)):
    """Braço sem arma: punho no ponto, mao = (torção, dobra, desvio)."""
    Ra, Rf, j, t, falta = braco_ik(l, ombro, np.asarray(punho, float), polo)
    return Ra, (dobra_de(l, Ra, Rf), *mao), dict(tor=mao[0], dobra=mao[1], desvio=mao[2], lamina=0, falta=falta, cotovelo=j, custo=0)


def encaixe(arma):
    """(osso, giro, posição) da arma contados da cabeça do osso, nos eixos do mundo em descanso (armas.json, só leitura)."""
    if arma not in _enc:
        e = json.loads((AQUI / "armas.json").read_text())["armas"][arma]["encaixe"]
        n = e["osso"].replace(P, "")
        _enc[arma] = n, oss().B[n] @ mat(e["rotacao"]), oss().B[n] @ np.array(e["posicao"], float)
    return _enc[arma]


def resolve_escudo(ombro, centro, face, cima, polo, mao=(4, 4), perto=None):
    """Braço esquerdo com o escudo: o meio do escudo em `centro`, a face para `face`, o bico para baixo (`cima` = o contrário dele).
    O cotovelo procura `polo`; a torção do antebraço sai da conta. Devolve o mesmo que `resolve_livre`."""
    centro, face, cima, polo = np.asarray(centro, float), unit(face), unit(cima), unit(polo)
    _, E, t0 = encaixe("escudo")

    def monta(v):
        punho = centro + v[:3]
        u0 = unit(punho - ombro)
        Ra, Rf, j, t, falta = braco_ik("Left", ombro, punho, giro(u0, v[3]) @ polo)
        M = Rf @ giro((1, 0, 0), -v[4] * .5)
        return Ra, Rf, j, falta, j + M @ t0, M @ E

    def custo(v):
        Ra, Rf, j, falta, c, M = monta(v)
        return ((c - centro) ** 2).sum() / .03 ** 2 + 14 * (1 - M[:, 2] @ face) + 7 * (1 - M[:, 1] @ cima) + custo_punho(v[4], *mao) + (v[3] / 40) ** 2 * .4 + 4e4 * max(0, falta) ** 2 \
            + max(0, dobra_de("Left", Ra, Rf) - 125) ** 2 * .02 + (0 if perto is None else (v[4] - perto) ** 2 / 4000)
    m = None
    for w in ((.1, 0, 0), (0, -.1, .1), (.1, .1, -.1), (-.1, -.1, 0)):
        for tor in (20, 70, 120):
            i = np.array([*w, 0, tor], float)
            r = minimize(custo, i, method="Nelder-Mead", options=dict(maxiter=900, xatol=1e-3, fatol=1e-4, initial_simplex=np.vstack([i, i + np.diag([.06, .06, .06, 20, 25])])))
            if m is None or r.fun < m.fun:
                m = r
    Ra, Rf, j, falta, c, M = monta(m.x)
    return Ra, (dobra_de("Left", Ra, Rf), m.x[4], *mao), dict(tor=m.x[4], dobra=mao[0], desvio=mao[1], falta=falta, cotovelo=j, custo=m.fun, lamina=math.degrees(math.acos(np.clip(M[:, 2] @ face, -1, 1))),
                                                          meio=np.linalg.norm(c - centro), bico=math.degrees(math.acos(np.clip(M[:, 1] @ cima, -1, 1))))


def angulos_braco(p, l):
    """(cotovelo, torção, dobra, desvio) da pose final, para medir."""
    a, j, t = p.p[l + "Arm"], p.p[l + "ForeArm"], p.p[l + "Hand"]
    cot = math.degrees(math.acos(np.clip(unit(j - a) @ unit(t - j), -1, 1)))
    return (cot, *punho_de(l, p.R[l + "Arm"] @ cotovelo_de(l, cot), p.R[l + "Hand"]))


DEDOS = {"fecha": ((66, 78, 46), (34, -6, 34, 40)), "solta": ((24, 32, 20), (14, 4, 14, 16)), "abre": ((6, 10, 6), (4, -10, 6, 6))}


def dedos(p, l, f):
    """f: 0 = solta (meio aberta), 1 = fechada, -1 = aberta."""
    k = 1 if l == "Left" else -1
    a, b = DEDOS["solta"], DEDOS["fecha" if f >= 0 else "abre"]
    w = abs(f)
    for q, d in enumerate(("Index", "Middle", "Ring", "Pinky")):
        for i in range(3):
            g = a[0][i] * (1 - w) + b[0][i] * w + (q - 1) * 5 * (1 - w)
            p.L[f"{l}Hand{d}{i + 1}"] = giro((0, k, 0), g)
    ops, ab, d2, d3 = (a[1][i] * (1 - w) + b[1][i] * w for i in range(4))
    h = p.o.h
    u = unit(h[f"{l}HandThumb2"] - h[f"{l}HandThumb1"])
    p.L[f"{l}HandThumb1"] = giro((1, 0, 0), ops) @ giro((0, 0, 1), k * ab)
    ex = np.cross(u, unit(A(k * .25, .75, -.6)))
    p.L[f"{l}HandThumb2"], p.L[f"{l}HandThumb3"] = giro(ex, d2), giro(ex, d3)


# ---------------------------------------------------------------- ação
def quat(R):
    return Rotation.from_matrix(R).as_quat()


def mat(q):
    return Rotation.from_quat(q).as_matrix()


CAB = dict(baixa=9, levanta=24, vira=38, tomba=11)


def cabeca_limites(v):
    """(baixa, tomba, vira) no peito -> dentro do que o crânio pode; amolece perto do limite."""
    def mole(x, a, z):
        for lim, s in ((z, 1), (-a, -1)):
            if s * x > lim * .8:
                e = s * x - lim * .8
                return s * (lim * .8 + lim * .2 * (1 - math.exp(-e / (lim * .2))))
        return x
    x, y, z = v
    z = mole(z, -CAB["vira"], CAB["vira"])
    x = mole(x, -CAB["levanta"], CAB["baixa"])
    x = min(x, CAB["baixa"] - 17 * float(suave(18, 34, abs(z))))       # a virar muito, tem de levantar
    return np.array([x, mole(y, -CAB["tomba"], CAB["tomba"]), z])


class Acao:
    """Canais (quadro -> valor). Os braços levam poses-chave: ver `braco`. Só a morte usa os últimos:
    fk = peso das pernas em ângulos (`pfk` = coxa à frente, coxa para fora, coxa roda para fora, joelho, ponta do pé);
    assenta = peso com que o corpo pousa no chão pelo ponto mais baixo; livre = a cabeça vai para `nuca` (contada do peito), sem os limites do parado; aba_E (ou aba_D) e placa_E = quanto a aba e a placa de cima da ombreira seguem o braço (1 = a regra de sempre)."""
    PADRAO = dict(bacia=(0, 0, 1.12), bgiro=(0, 0, 0), coluna=(0, 0, 0), cab=(0, 0, 0), ombro_E=(0, 0), ombro_D=(0, 0), dedos_E=(0,),
                  pe_E=(.235, -.165), pe_D=(-.175, .075), alto_E=(0,), alto_D=(0,), tomba_E=(0,), tomba_D=(0,), ponta_E=(20,), ponta_D=(26,),
                  dedao_E=(1,), dedao_D=(1,), joelho_E=(.34, -1, 0), joelho_D=(-.38, -1, 0),
                  fk=(0,), pfk_E=(0, 0, 0, 0, 0), pfk_D=(0, 0, 0, 0, 0), assenta=(0,), livre=(0,), nuca=(0, 0, 0), aba_E=(1,), placa_E=(1,), aba_D=(1,))

    def __init__(s, nome, n, ciclo=False, vel=0.):
        s.nome, s.n, s.ciclo, s.vel = nome, n, ciclo, vel
        s.c = {k: Curva([(1, v)]) for k, v in s.PADRAO.items()}
        s.atraso = (0, .5, 1.)                                         # quadros de atraso em Spine, Spine1, Spine2
        s.contas = []
        s.placa_foge = False                                           # a ombreira do outro lado desvia-se da nuca quando a cabeça vira muito

    def poe(s, **k):
        for a, v in k.items():
            s.c[a] = Curva(v if isinstance(v, list) else [(1, v)], s.n - 1 if s.ciclo else None)
        return s

    def v(s, k, q):
        return s.c[k](q)

    # ---- corpo sem braços nem pernas
    def tronco(s, q):
        p = Pose()
        p.bacia = s.v("bacia", q)
        p.L["Hips"] = euler(s.v("bgiro", q))
        for b, d in zip(("Spine", "Spine1", "Spine2"), s.atraso):
            p.L[b] = euler(s.v("coluna", q - d if s.ciclo else max(1, q - d)) / 3)
        for l, L in (("Left", "E"), ("Right", "D")):
            k = 1 if L == "E" else -1
            fr, so = s.v("ombro_" + L, q)
            p.L[l + "Shoulder"] = giro((0, 1, 0), -k * so) @ giro((0, 0, 1), -k * fr)
        p.faz()
        return p

    def _cabeca(s, p, q):
        """`cab` é para onde o crânio aponta no mundo; o pescoço faz 40% e a cabeça 60%, contados do peito."""
        M = p.R["Spine2"].T @ euler(s.v("cab", q))
        z, x, y = Rotation.from_matrix(M).as_euler("ZXY", degrees=True)
        lv = float(s.v("livre", q)[0])
        v = cabeca_limites((x, y, z)) * (1 - lv) + s.v("nuca", q) * lv
        p.cab, p.aba = v, {"E": float(s.v("aba_E", q)[0]), "E1": float(s.v("placa_E", q)[0]), "D": float(s.v("aba_D", q)[0])}
        p.foge = s.placa_foge
        G = lambda f: Rotation.from_euler("ZXY", (v[2] * f, v[0] * f, v[1] * f), degrees=True).as_matrix()  # noqa: E731
        p.L["Neck"] = G(.4)
        p.L["Head"] = G(.4).T @ G(1)

    def braco(s, l, chaves):
        """chaves: [(quadro, dict[, modo])]. Direita: pega, lamina, cot, chapa; esquerda: punho, cot, mao. `do='peito'` = eixos do peito
        (origem no meio dos ombros); senão mundo. `como=quadro` repete a solução de outra chave."""
        K, V, feitas, perto = [], [], {}, None
        for q, d, *m in chaves:
            if "L" in d:
                S = d["L"]
            elif "como" in d:
                S = feitas[d["como"]]
            else:
                p = s.pose(q) if "RightArm" in s.c and "LeftArm" in s.c and s.v("assenta", q)[0] > 0 else s.tronco(q)
                T, c0 = p.R["Spine2"], (p.p["LeftArm"] + p.p["RightArm"]) / 2
                do = d.get("do") == "peito"
                pt = lambda x: c0 + T @ np.asarray(x, float) if do else np.asarray(x, float)  # noqa: E731
                di = lambda x: T @ np.asarray(x, float) if do else np.asarray(x, float)  # noqa: E731
                om = p.p[l + "Arm"]
                if "lamina" in d:
                    Ra, v, c = resolve_espada(om, pt(d["pega"]), di(d["lamina"]), di(d["cot"]), None if d.get("chapa") is None else di(d["chapa"]), d.get("solto", 1.), perto=d.get("tor", perto), firme=d.get("firme", 4000), dob=d.get("dob"), gume=None if d.get("gume") is None else di(d["gume"]))
                    perto = c["tor"]
                elif "escudo" in d:
                    Ra, v, c = resolve_escudo(om, pt(d["escudo"]), di(d["face"]), di(d.get("cima", (0, 0, 1))), di(d["cot"]), d.get("mao", (4, 4)), perto=perto)
                    perto = c["tor"]
                else:
                    Ra, v, c = resolve_livre(l, om, pt(d["punho"]), di(d["cot"]), d.get("mao", (70, 0, 0)))
                s.contas.append((l, q, c))
                S = quat(p.R[l + "Shoulder"].T @ Ra), np.array(v, float)
            feitas[q] = S
            k = S[0]
            if K and k @ K[-1][1] < 0:
                k = -k
            K.append((q, k, *m))
            V.append((q, S[1], *m))
        if s.ciclo and K[0][1] @ K[-1][1] < 0:
            raise ValueError(f"{s.nome}: {l}Arm dá a volta ao quaternião")
        T = s.n - 1 if s.ciclo else None
        s.c[l + "Arm"], s.c[l + "Punho"] = Curva(K, T), Curva(V, T)
        return s

    def _bracos(s, p, q):
        for l in ("Left", "Right"):
            cot, tor, dob, dev = s.v(l + "Punho", q)
            meia = giro((1, 0, 0), -tor * .5)                          # o antebraço leva metade da torção da mão
            p.L[l + "Arm"] = mat(s.v(l + "Arm", q))
            p.L[l + "ForeArm"] = cotovelo_de(l, cot) @ meia
            p.L[l + "Hand"] = meia.T @ mao_de(l, np.eye(3), tor, dob, dev)

    def canais(s, q):
        return {k: s.v(k, q) for k in s.c}

    # ---- pose inteira a partir dos canais
    def pose(s, q, mistura=None):
        """mistura = (canais de outra ação, peso dela)."""
        if mistura and mistura[1] > 0:
            c0, (c1, w) = s.canais(q), mistura
            c = {}
            for k in c0:
                a, b = c0[k], c1.get(k, c0[k])
                if len(a) == 4 and a @ b < 0:
                    b = -b
                c[k] = a * (1 - w) + b * w
        else:
            c = None
        guarda = s.c
        if c is not None:
            s.c = {k: Curva([(1, x)]) for k, x in c.items()}
        try:
            p = s.tronco(q)
            s._cabeca(p, q)
            s._bracos(p, q)
            dedos(p, "Left", float(s.v("dedos_E", q)[0]))
            dedos(p, "Right", 1.)
            p.faz()
            fk = float(s.v("fk", q)[0])
            p.falta = {l: s._perna(p, l, L, q) if fk < 1 else 0. for l, L in (("Left", "E"), ("Right", "D"))}
            if fk:
                for l, L in (("Left", "E"), ("Right", "D")):
                    k = 1 if L == "E" else -1
                    fr, ab, ro, jo, po = s.v("pfk_" + L, q)
                    for n, M in (("UpLeg", giro((0, 0, 1), k * ro) @ giro((0, 1, 0), -k * ab) @ giro((1, 0, 0), -fr)), ("Leg", giro((1, 0, 0), jo)), ("Foot", giro((1, 0, 0), po)), ("ToeBase", giro((1, 0, 0), -max(0, po) * .35 + min(0, po) * 2))):
                        A0 = p.L[l + n]
                        p.L[l + n] = A0 @ parcial(A0.T @ M, fk) if fk < 1 else M
            p.faz()
            w = float(s.v("assenta", q)[0])
            if w or fk:                                                      # antes de assentar de vez, só não deixa entrar no chão
                f = _fundo(p)
                p.bacia = p.bacia - A(0, 0, f if f < 0 else w * f)
                p.faz()
                for l, L in LADOS_E:                                   # a mão que chega antes do ombro espera por ele em cima do chão
                    for _ in range(3):
                        z = _fundo(p, ("mao" + L, "antebraco" + L))
                        if z >= -.001:
                            break
                        d = p.p[l + "Hand"] - p.p[l + "Arm"]
                        p.L[l + "Arm"] = p.R[l + "Shoulder"].T @ giro(np.cross(d, (0, 0, 1)), math.degrees(-z / np.linalg.norm(d))) @ p.R[l + "Arm"]
                        p.faz()
        finally:
            s.c = guarda
        return p

    def _perna(s, p, l, L, q):
        h = p.o.h
        k = 1 if L == "E" else -1
        x, y = s.v("pe_" + L, q)
        t, z = float(s.v("tomba_" + L, q)[0]), float(s.v("alto_" + L, q)[0])
        Z = giro((0, 0, 1), k * float(s.v("ponta_" + L, q)[0]))
        X = giro((1, 0, 0), t)
        piv = h[l + "ToeBase"] - h[l + "Foot"] if t > 0 else CALCANHAR   # ao levantar o calcanhar roda na junta dos dedos, que ficam assentes
        F = Z @ X
        dedo = giro((1, 0, 0), -max(t, 0) * float(s.v("dedao_" + L, q)[0]))   # dedao 1 = dedos assentes no chão, 0 = direitos com o pé
        torn = A(x, y, 0) + Z @ (piv - X @ piv)
        torn[2] = z - _sola(l, X, dedo)                                # `alto` é a distância do ponto mais baixo do sapato ao chão
        joelho = s.v("joelho_" + L, q)
        a, b, c = l + "UpLeg", l + "Leg", l + "Foot"
        L1, L2 = np.linalg.norm(h[b] - h[a]), np.linalg.norm(h[c] - h[b])
        j, w, falta = dois_ossos(p.p[a], torn, L1, L2, joelho)
        R1 = quadro(j - p.p[a], joelho) @ quadro(h[b] - h[a], (0, -1, 0)).T
        R2 = quadro(w - j, np.cross(w - j, R1 @ A(1, 0, 0))) @ quadro(h[c] - h[b], (0, -1, 0)).T
        p.L[a], p.L[b], p.L[c] = p.R["Hips"].T @ R1, R1.T @ R2, R2.T @ F
        p.L[l + "ToeBase"] = dedo
        return falta

    def feita(s, parado=None, entra=3, sai=9, tempos=None):
        """Todas as poses. As que não são ciclo nascem do `parado` e voltam a ele com a velocidade dele."""
        qs = np.arange(1, s.n + 1, dtype=float) if tempos is None else tempos
        s.q, s.P = qs, []
        for q in qs:
            m = None
            if parado is not None:
                w0, w1 = 1 - suave(1, 1 + entra, q), suave(s.n - sai, s.n, q) if sai else 0
                qi = q if w0 > 0 else q - s.n + parado.n
                w = float(max(w0, w1))
                if w > 0:
                    m = (parado.canais((qi - 1) % (parado.n - 1) + 1), w)
            s.P.append(s.pose(q, m))
        if s.ciclo:
            s.P[-1] = s.pose(1)
        return s


LADOS_E = (("Left", "E"), ("Right", "D"))


def _fundo(p, partes=None):
    """Altura do ponto mais baixo do corpo, sem pano, crina, nem o antebraço e a mão (ou só das partes pedidas)."""
    import balanco
    import medir
    if partes not in _o:
        V, _, W, z = medir.malha()
        m = np.isin(z, partes) if partes else ~np.isin(z, ["manta", "crina", "topete", "maoE", "maoD", "antebracoE", "antebracoD"])
        _o[partes] = np.c_[V[m], np.ones(m.sum())], W[m]
    V, W = _o[partes]
    balanco.ombreiras(p)
    p.faz()
    return float(np.einsum("vb,bj,vj->v", W, p.matrizes()[:, 2], V, optimize=True).min())


def _sola(l, F, dedo):
    """Altura do ponto mais baixo do sapato (já inclinado) em relação ao tornozelo."""
    k = "sola" + l
    if k not in _o:
        o = oss()
        V, _, W = Glb(GLBS / "cavaleiro-da-morte_leve.glb").malha([o.glb(n) for n in o.nomes])
        i, j = o.nomes.index(l + "Foot"), o.nomes.index(l + "ToeBase")
        m = W[:, i] + W[:, j] > .9
        _o[k] = V[m] - o.h[l + "Foot"], W[m, j:j + 1], o.h[l + "ToeBase"] - o.h[l + "Foot"]
    V, w, t = _o[k]
    Q = V * (1 - w) + ((V - t) @ dedo.T + t) * w
    return float((Q @ F.T)[:, 2].min())


def locais(poses):
    """({osso: posição (n, 3)}, {osso: giro xyzw (n, 4)}) nos eixos dos nós do .glb."""
    o = oss()
    C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]])
    T, R = {}, {}
    for n in o.nomes:
        q, ts, rs = o.pai[n], [], []
        for p in poses:
            M = p.R[n] @ o.B[n]
            if q:
                K = p.R[q] @ o.B[q]
                ts.append(K.T @ (p.p[n] - p.p[q]))
                rs.append(K.T @ M)
            else:
                ts.append(C @ p.p[n])
                rs.append(C @ M)
        x = Rotation.from_matrix(np.array(rs)).as_quat()
        for i in range(1, len(x)):
            if x[i] @ x[i - 1] < 0:
                x[i] = -x[i]
        T[o.glb(n)], R[o.glb(n)] = np.array(ts), x
    return T, R
