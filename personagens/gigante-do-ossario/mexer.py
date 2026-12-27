"""Motor da animação da Besta do Ossário: curvas, montagem do corpo quadro a quadro, coisas que balançam, escrita no .glb e medidas.

As ações estão em `animacao.py`; o esqueleto e a cinemática inversa, em `postura.py`. Metros, graus, frente = -Y, chão em z 0.
Quadro q = (q - 1) / 30 s. Só precisa de numpy e scipy."""
from __future__ import annotations

import json
import math
import pathlib
import struct

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

import postura as PO

A, un, euler, eixo, lado = PO.A, PO.un, PO.euler, PO.eixo, PO.lado
FPS, G = 30, 9.81
NOMES = PO.OSS.nomes
NO = A(1.20, -1.10, .03)                                     # nó dos dedos: o ponto do punho que fica preso ao chão
BOLA = A(.82, .62, .05)                                      # raiz dos dedos do pé: idem


def esp(v, l):
    """Um vetor do lado esquerdo, espelhado se `l` for D."""
    return np.asarray(v, float) * A(lado(l), 1, 1)


# ==========================================================================
# Curvas
# ==========================================================================
def curva(chaves, n, ciclo=False):
    """[(quadro, valor[, modo])] -> (n, k). Hermite sem ultrapassar os extremos.
    modo: 'p' pára na chave; 'c' canto (a velocidade muda de repente: impacto); 'l' lança (tangente do troço seguinte, sem travar antes)."""
    K = sorted(chaves, key=lambda c: c[0])
    t = np.array([c[0] for c in K], float)
    Y = np.array([np.atleast_1d(np.asarray(c[1], float)) for c in K])
    m = [c[2] if len(c) > 2 else "" for c in K]
    if ciclo:
        T = n - 1
        assert t[-1] - t[0] < T, "a última chave de um ciclo não repete a primeira"
        t, Y, m = np.r_[t - T, t, t + T], np.vstack([Y, Y, Y]), m * 3
    q = np.arange(1, n + 1, dtype=float)
    if len(t) == 1:
        return np.repeat(Y, n, 0)
    h = np.diff(t)
    d = np.diff(Y, axis=0) / h[:, None]
    e, s = np.zeros_like(Y), np.zeros_like(Y)                # tangente à chegada e à saída
    for i in range(len(t)):
        a, b = d[max(i - 1, 0)], d[min(i, len(d) - 1)]
        if m[i] == "p" or i in (0, len(t) - 1) and not m[i]:
            continue
        if m[i] == "c":
            e[i], s[i] = a * 1.5, b * .5
        elif m[i] == "l":
            e[i] = s[i] = b
        else:
            w1, w2 = 2 * h[min(i, len(h) - 1)] + h[i - 1], h[min(i, len(h) - 1)] + 2 * h[i - 1]
            with np.errstate(divide="ignore", invalid="ignore"):
                g = (w1 + w2) / (w1 / a + w2 / b)
            e[i] = s[i] = np.where(a * b > 0, g, 0)
    k = np.clip(np.searchsorted(t, q, side="right") - 1, 0, len(h) - 1)
    u = np.clip((q - t[k]) / h[k], 0, 1)[:, None]
    H = h[k][:, None]
    return (2 * u ** 3 - 3 * u ** 2 + 1) * Y[k] + (u ** 3 - 2 * u ** 2 + u) * H * s[k] + (3 * u ** 2 - 2 * u ** 3) * Y[k + 1] + (u ** 3 - u ** 2) * H * e[k + 1]


def suave(a, b, q):
    x = np.clip((np.asarray(q, float) - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


# ==========================================================================
# Malha
# ==========================================================================
class Glb:
    def __init__(self, arq):
        b = pathlib.Path(arq).read_bytes()
        n = struct.unpack("<I", b[12:16])[0]
        self.j = json.loads(b[20:20 + n])
        self.bin = b[28 + n:28 + n + struct.unpack("<I", b[20 + n:24 + n])[0]]

    def ler(self, i):
        a = self.j["accessors"][i]
        v = self.j["bufferViews"][a["bufferView"]]
        t = {5120: "i1", 5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        x = np.frombuffer(self.bin, t, a["count"] * k, o)
        return x.reshape(-1, k) if k > 1 else x

    def malha(self):
        """(V no mundo do Blender, F, pesos (v, 41)). Vértices iguais juntos."""
        p = self.j["meshes"][0]["primitives"][0]
        at = p["attributes"]
        V = self.ler(at["POSITION"]).astype(float)
        V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)
        J, w = self.ler(at["JOINTS_0"]).astype(int), self.ler(at["WEIGHTS_0"]).astype(float)
        if w.max() > 2:
            w = w / w.sum(1, keepdims=True)
        nos = [self.j["nodes"][k]["name"] for k in self.j["skins"][0]["joints"]]
        para = np.array([NOMES.index(x) for x in nos])
        W = np.zeros((len(V), len(NOMES)))
        for c in range(4):
            np.add.at(W, (np.arange(len(V)), para[J[:, c]]), w[:, c])
        F = self.ler(p["indices"]).astype(int).reshape(-1, 3)
        _, um, inv = np.unique(np.c_[V, W].round(6), axis=0, return_index=True, return_inverse=True)
        return V[um], inv.ravel()[F], W[um]

    def com_acoes(self, acoes, arq):
        """Junta as ações no fim do bloco binário; o que já lá estava fica byte a byte. Ações antigas saem."""
        j = json.loads(json.dumps(self.j))
        velho = self.bin
        if "animations" in j:                                # volta ao modelo sem ações
            corte = min(s[k] for x in j["animations"] for s in x["samplers"] for k in ("input", "output"))
            bv = j["accessors"][corte]["bufferView"]
            velho = velho[:j["bufferViews"][bv]["byteOffset"]]
            j["accessors"], j["bufferViews"] = j["accessors"][:corte], j["bufferViews"][:bv]
            del j["animations"]
        d = bytearray(velho)

        def poe(x, tipo, lim=False):
            while len(d) % 4:
                d.append(0)
            x = np.asarray(x, np.float32)
            j["bufferViews"].append(dict(buffer=0, byteOffset=len(d), byteLength=x.nbytes))
            a = dict(bufferView=len(j["bufferViews"]) - 1, componentType=5126, count=len(x), type=tipo)
            if lim:
                a |= dict(min=[float(x.min())], max=[float(x.max())])
            d.extend(x.tobytes())
            j["accessors"].append(a)
            return len(j["accessors"]) - 1
        no = {x["name"]: i for i, x in enumerate(j["nodes"])}
        j["animations"] = []
        for ac in acoes:
            q = np.arange(ac.n) / FPS
            tt = poe(q, "SCALAR", True)
            t2 = poe(q[[0, -1]], "SCALAR", True)
            ch, sa = [], []
            T, R, S = ac.locais()
            for b in NOMES:
                for via, x, tipo in (("translation", T[b], "VEC3"), ("rotation", R[b], "VEC4"), ("scale", S[b], "VEC3")):
                    if via == "scale" and b != "olhos":
                        continue
                    fixo = np.abs(x - x[0]).max() < 1e-6
                    sa.append(dict(input=t2 if fixo else tt, output=poe(x[[0, -1]] if fixo else x, tipo), interpolation="LINEAR"))
                    ch.append(dict(sampler=len(sa) - 1, target=dict(node=no[b], path=via)))
            j["animations"].append(dict(name=ac.nome, channels=ch, samplers=sa))
        while len(d) % 4:
            d.append(0)
        j["buffers"][0]["byteLength"] = len(d)
        js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
        js += b" " * (-len(js) % 4)
        pathlib.Path(arq).write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(d)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(d), b"BIN\0") + bytes(d))


_g = {}


def malha():
    if "m" not in _g:
        _g["m"] = Glb(PO.__file__.replace("postura.py", "gigante-do-ossario_leve.glb")).malha()
    return _g["m"]


def pecas():
    """{osso: vértices no descanso} do que é rígido."""
    if "p" not in _g:
        V, F, W = malha()
        k = W.argmax(1)
        _g["p"] = {n: V[(k == i) & (W[:, i] > .99)] for i, n in enumerate(NOMES) if ((k == i) & (W[:, i] > .99)).any()}
    return _g["p"]


def _abre(l, dedos):
    B = PO.descanso()["dedos_mao_" + l][:3, :3]
    return B @ euler(x=dedos) @ B.T


def _no(l, dedos, pino):
    """O ponto que fica no sítio: fixo na mão (pino 0) ou na ponta dos dedos, que abrem e fecham (pino 1)."""
    L, k = PO.OSS.cab["dedos_mao_" + l], esp(NO, l)
    return k if not pino else k * (1 - pino) + (_abre(l, dedos) @ (k - L) + L) * pino


def _punho_z(l, M, dedos, k):
    """Altura a que tem de ficar o nó dos dedos para o ponto mais baixo do punho tocar em z 0."""
    P, L, D = pecas(), PO.OSS.cab["dedos_mao_" + l], _abre(l, dedos)
    z = min(((P["mao_" + l] - k) @ M[2]).min(), (((P["dedos_mao_" + l] - L) @ D.T + L - k) @ M[2]).min())
    return -z


def _pe_z(l, M, dedos):
    P, L = pecas(), PO.OSS.cab["dedos_pe_" + l]
    B = PO.descanso()["dedos_pe_" + l][:3, :3]
    D = B @ euler(x=dedos) @ B.T
    k = esp(BOLA, l)
    z = min(((P["pe_" + l] - k) @ M[2]).min(), (((P["dedos_pe_" + l] - L) @ D.T + L - k) @ M[2]).min())
    return -z


def no_de(l, centro, M):
    """Onde está o nó dos dedos quando o centro do punho está em `centro`."""
    return np.asarray(centro, float) + M @ (esp(NO, l) - esp(PO.PUNHO, l))


# ==========================================================================
# Ação
# ==========================================================================
def giro_cabeca(x, y, z):
    return euler(z=z) @ euler(x=30) @ euler(y=y) @ euler(x=-30) @ euler(x=x)


PADRAO = dict(bacia=(0, 0, 0), bgiro=None, lombo=(.5,), peito=(0, 0, 0), cab=(0, 0, 0), pesc=(0, 0, 0), queixo=(0,), costelas=(0,), olhos=(1,), crista=(0, 0, 0),
              esc_E=(0, 0, 0), esc_D=(0, 0, 0), escg_E=(0, 0, 0), escg_D=(0, 0, 0),
              mao_E=(.60, -1.34, .03), mao_D=(-.60, -1.34, .03), maog_E=(0, 0, 0), maog_D=(0, 0, 0), polo_E=(.45, .75, .1), polo_D=(-.45, .75, .1), dedos_E=(0,), dedos_D=(0,), cot_E=(1, 0, 1), cot_D=(-1, 0, 1), guia_E=(0,), guia_D=(0,),
              pe_E=(.82, .62, .05), pe_D=(-.82, .62, .05), peg_E=(0, 0, 0), peg_D=(0, 0, 0), dpe_E=(0,), dpe_D=(0,), pino=(0,), polop_E=(.12, -1, .55), polop_D=(-.12, -1, .55))


class Pose(PO.Pose):
    """A de `postura.py`, com posições locais `tl` (m, nos eixos de descanso do osso) além das `t` do mundo."""

    def __init__(self):
        super().__init__()
        self.tl = {}

    def matrizes(self):
        M = {}
        for n in self.o.nomes:
            p = self.o.pai[n]
            m = M[p] @ self.rel[n] if p else self.rel[n].copy()
            if n in self.tl:
                m[:3, 3] += m[:3, :3] @ self.tl[n]
            if n in self.t:
                m[:3, 3] += self.t[n]
            if n in self.R:
                m[:3, :3] = m[:3, :3] @ self.R[n]
            M[n] = m
        return M

    def poe_mundo(self, D):
        """Osso a osso, a matriz do mundo {osso: 4x4}; quem falta segue o pai."""
        M = {}
        self.t, self.tl, self.R = {}, {}, {}
        for n in self.o.nomes:
            p = self.o.pai[n]
            b = M[p] @ self.rel[n] if p else self.rel[n].copy()
            if n in D:
                x = np.linalg.inv(b) @ D[n]
                self.R[n], self.tl[n] = x[:3, :3], x[:3, 3]
                b = D[n].copy()
            M[n] = b
        return self


class Acao:
    """Canais por quadro -> poses. `chao[membro]` diz em que quadros o apoio está preso ao chão."""

    def __init__(self, nome, n, ciclo=False):
        self.nome, self.n, self.ciclo = nome, n, ciclo
        self.q = np.arange(1, n + 1, dtype=float)
        self.c = {k: np.repeat(np.array([v], float), n, 0) for k, v in PADRAO.items() if v is not None}
        self.chao = {m + "_" + l: np.zeros(n, bool) for m in ("mao", "pe") for l in "ED"}
        self.vel = 0.
        self.L = None

    def poe(self, **k):
        for a, v in k.items():
            self.c[a] = curva(v, self.n, self.ciclo) if isinstance(v, list) else np.broadcast_to(np.atleast_1d(np.asarray(v, float)), (self.n, len(np.atleast_1d(np.asarray(v, float))) if np.ndim(v) < 2 else np.shape(v)[1])).copy()
        return self

    def soma(self, **k):
        for a, v in k.items():
            v = curva(v, self.n, self.ciclo) if isinstance(v, list) else np.asarray(v, float)
            self.c[a] = self.c.get(a, np.zeros((self.n, 3))) + (v if v.ndim > 1 else v[:, None])
        return self

    # ---- corpo
    def monta(self, i, corpo_so=False):
        c = {k: v[i] for k, v in self.c.items()}
        p = Pose().tronco(c["bacia"], c["peito"], c["lombo"], c.get("bgiro"))
        p.move(escapula_E=c["esc_E"], escapula_D=c["esc_D"])
        p.gira(escapula_E=c["escg_E"], escapula_D=c["escg_D"], costelas_E=(0, -c["costelas"][0], 0), costelas_D=(0, c["costelas"][0], 0), crista_1=c["crista"] * .8, crista_2=c["crista"])
        p.cabeca_(giro_cabeca(*c["cab"]), c["pesc"])
        p.gira(queixo=float(c["queixo"][0]))
        p.s["olhos"] = float(c["olhos"][0])
        for l in "ED":
            M, d = euler(*c["maog_" + l]), float(c["dedos_" + l][0])
            P = c["mao_" + l].copy()
            k = _no(l, d, float(c["pino"][0]))
            z = _punho_z(l, M, d, k)
            P[2] = z if self.chao["mao_" + l][i] else max(P[2], z) if self.nome != "spawn" else P[2]
            w, polo = float(c["guia_" + l][0]), un(c["polo_" + l])
            if w:                                            # cot = por onde o cotovelo deve passar
                polo = polo * (1 - w) + un(c["cot_" + l] - p.matrizes()["umero_" + l][:3, 3]) * w
            p.braco(l, P + M @ (esp(PO.PULSO, l) - k), M, polo=polo, dedos=d)
            M, d = euler(*c["peg_" + l]), float(c["dpe_" + l][0])
            P = c["pe_" + l].copy()
            z = _pe_z(l, M, d)
            P[2] = z if self.chao["pe_" + l][i] else max(P[2], z) if self.nome != "spawn" else P[2]
            p.perna(l, P + M @ (esp(PO.PE, l) - esp(BOLA, l)), M, polo=c["polop_" + l], dedos=d)
        return p

    def _toca(self, mb, i):
        """Vértices do punho ou do pé em relação ao ponto preso, já com o giro do quadro i."""
        b, l = mb.split("_")
        c, P = {k: v[i] for k, v in self.c.items()}, pecas()
        if b == "mao":
            M, d = euler(*c["maog_" + l]), float(c["dedos_" + l][0])
            k, D, no = _no(l, d, float(c["pino"][0])), _abre(l, d), "dedos_mao_" + l
        else:
            M, d, no = euler(*c["peg_" + l]), float(c["dpe_" + l][0]), "dedos_pe_" + l
            B = PO.descanso()[no][:3, :3]
            k, D = esp(BOLA, l), B @ euler(x=d) @ B.T
        L = PO.OSS.cab[no]
        return np.vstack([P[mb] - k, (P[no] - L) @ D.T + L - k]) @ M.T

    def rolar(self):
        """Enquanto toca o chão, o membro rola sem escorregar: em cada quadro, o que tocava no anterior fica onde estava. O desvio que sobra gasta-se no ar."""
        N = self.n - 1 if self.ciclo else self.n
        for mb, C in self.chao.items():
            P, C = self.c[mb].copy(), C[:N]
            self.c[mb] = P
            tudo = C.all()
            ini = [0] if tudo else [i for i in range(N) if C[i] and not (C[i - 1] if i or self.ciclo else False)]
            for i0 in ini:
                s = [i0]
                while len(s) < N + (tudo and self.ciclo) and (self.ciclo or s[-1] + 1 < N) and (C[(s[-1] + 1) % N]):
                    s.append((s[-1] + 1) % N)
                novo, R = [P[i0, :2].copy()], self._toca(mb, i0)
                for t in range(1, len(s)):
                    Q = self._toca(mb, s[t])
                    w = np.exp(-(R[:, 2] - R[:, 2].min() + Q[:, 2] - Q[:, 2].min()) / .006)[:, None]
                    novo.append(novo[-1] + A(0, self.vel / FPS) + ((R - Q)[:, :2] * w).sum(0) / w.sum())
                    R = Q
                novo = np.array(novo)
                if tudo:
                    if self.ciclo:
                        novo -= np.linspace(0, 1, len(s))[:, None] * (novo[-1] - novo[0])
                    P[s, :2] = novo
                    continue
                e = novo[-1] - P[s[-1], :2]
                P[s, :2] = novo
                ar = []
                j = s[-1] + 1
                while (self.ciclo or j < N) and not C[j % N] and len(ar) < N:
                    ar.append(j % N)
                    j += 1
                for t, j in enumerate(ar):
                    P[j, :2] += e * (1 - float(suave(-1, len(ar) + 1, t)))
            if self.ciclo:
                P[-1] = P[0]
        return self

    def faz(self):
        self.P = [self.monta(i) for i in range(self.n)]
        return self

    def emenda(self, alvo, j, k):
        """Nos últimos k quadros, leva cada osso à pose do quadro j de `alvo`; no último é exactamente ela."""
        B = alvo.P[j - 1].base()
        C = self.P[-1].base()
        for i in range(self.n - k, self.n):
            f = float(suave(self.n - k, self.n, i + 1))
            p = self.P[i]
            b = p.base()
            for n in NOMES:
                self.P[i].R[n] = PO.parte(B[n][1] @ C[n][1].T, f) @ b[n][1] if f < 1 else B[n][1].copy()
                self.P[i].tl[n] = b[n][0] + (B[n][0] - C[n][0]) * f
            p.t = {}
            p.s["olhos"] = p.s.get("olhos", 1.) * (1 - f) + B["olhos"][2] * f
        return self

    def emenda_inicio(self, alvo, j, k):
        """O quadro 1 é exactamente o j de `alvo`; a diferença morre em k quadros."""
        B, C = alvo.P[j - 1].base(), self.P[0].base()
        for i in range(k):
            f, p = 1 - float(suave(0, k, i)), self.P[i]
            b = p.base()
            for n in NOMES:
                p.R[n] = B[n][1].copy() if i == 0 else PO.parte(B[n][1] @ C[n][1].T, f) @ b[n][1]
                p.tl[n] = b[n][0] + (B[n][0] - C[n][0]) * f
            p.t = {}
        return self

    # ---- saída
    def mundos(self):
        """{osso: (n, 4, 4)} no mundo do Blender, sem a escala."""
        M = [p.matrizes() for p in self.P]
        return {b: np.stack([m[b] for m in M]) for b in NOMES}

    def locais(self):
        """Posição, giro (xyzw) e escala de cada osso em relação ao pai: os nós do .glb. O pai da `root` já traz a troca de eixos."""
        C = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])
        M = self.mundos()
        T, R, S = {}, {}, {}
        for b in NOMES:
            p = PO.OSS.pai[b]
            m = np.linalg.inv(M[p]) @ M[b] if p else C @ M[b]
            T[b] = m[:, :3, 3]
            q = Rotation.from_matrix(m[:, :3, :3]).as_quat()
            for i in range(1, len(q)):
                if q[i] @ q[i - 1] < 0:
                    q[i] = -q[i]
            R[b] = q
            S[b] = np.repeat([[p_.s.get(b, 1.)] * 3 for p_ in self.P], 1, 0)
        return T, R, S

    def pele(self):
        """(n, v, 3) da malha leve."""
        V, F, W = malha()
        H = np.c_[V, np.ones(len(V))]
        out = np.empty((self.n, len(V), 3))
        for i, p in enumerate(self.P):
            L = p.leva()
            K = np.stack([L[b] for b in NOMES])[:, :3]
            out[i] = np.einsum("vb,bij,vj->vi", W, K, H, optimize=True)
        return out


# ==========================================================================
# O que balança
# ==========================================================================
def _sub(X, k, ciclo):
    """Interpola (n, ...) para k passos por quadro."""
    from scipy.interpolate import CubicSpline
    n = len(X)
    return CubicSpline(np.arange(n), X, bc_type="periodic" if ciclo else "natural")(np.arange(0, n - 1 + 1e-9, 1 / k))


def mola(sinal, hz, amort, ciclo, ganho=1.):
    """Oscilador preso a um corpo que mexe: devolve o atraso (sinal seguido - sinal) x ganho. sinal (n, k)."""
    K = 8
    X = np.asarray(sinal, float)
    if ciclo:
        X = X.copy()
        X[-1] = X[0]
    S = _sub(X, K, ciclo)
    w, dt = 2 * np.pi * hz, 1 / FPS / K
    y, v = S[0].copy(), np.zeros(S.shape[1])
    out = np.empty_like(S)
    for _ in range(16 if ciclo else 1):                      # voltas que cheguem para se repetir
        for i, s in enumerate(S):
            v += (w * w * (s - y) - 2 * amort * w * v) * dt
            y = y + v * dt
            out[i] = y
    out = (out - S)[::K] * ganho
    if ciclo:
        out[-1] = out[0]
    return out


def cadeia(ancora, comp, ciclo, ar=1.2, dir0=None, g=G):
    """Cadeia de pêndulos pendurada de `ancora` (n, 3): devolve as direções (n, elos, 3)."""
    K = 12
    X = np.asarray(ancora, float)
    if ciclo:
        X = X.copy()
        X[-1] = X[0]
    S = _sub(X, K, ciclo)
    dt = 1 / FPS / K
    m = len(comp)
    D = np.tile(A(0, 0, -1), (m, 1)) if dir0 is None else np.array(dir0, float)
    P = np.vstack([S[0], S[0] + np.cumsum(D * np.array(comp)[:, None], 0)])
    Q = P.copy()
    out = np.empty((len(S), m, 3))
    for _ in range(16 if ciclo else 1):                      # voltas que cheguem para se repetir
        for i, s in enumerate(S):
            v = (P - Q) * (1 - ar * dt)
            Q = P.copy()
            P = P + v + A(0, 0, -g) * dt * dt
            P[0] = s
            for _ in range(14):
                for e in range(m):
                    d = P[e + 1] - P[e]
                    L = np.linalg.norm(d)
                    c = d * (1 - comp[e] / L)
                    if e == 0:
                        P[1] = P[1] - c
                    else:
                        P[e], P[e + 1] = P[e] + c / 2, P[e + 1] - c / 2
            out[i] = un(np.diff(P, axis=0))
    out = out[::K].copy()
    if ciclo:
        out[-1] = out[0]
    return out


def pendulo(ancora, L, ciclo, am, lim=48.):
    """Peso pendurado a L metros de um ponto que mexe: inclinação (n, 2) em graus, no mundo. Nunca passa de `lim`: é ferro, não voa."""
    y = mola(np.asarray(ancora)[:, :2], math.sqrt(G / L) / 2 / np.pi, am, ciclo, 1 / L)
    r = np.linalg.norm(y, axis=1, keepdims=True) + 1e-9
    return y / r * lim * np.tanh(np.degrees(np.arctan(r)) / lim)


def _baixo(T):
    """Inclinação (…, 2) em graus -> direção."""
    r = np.linalg.norm(T, axis=-1, keepdims=True) + 1e-9
    a = np.radians(np.minimum(r, 88.))
    return np.concatenate([T / r * np.sin(a), -np.cos(a)], -1)


def _envolve(x, ciclo, s=1.):
    """Curva macia que nunca fica abaixo de x: chega antes e larga depois."""
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    m = "wrap" if ciclo else "nearest"
    y = np.asarray(x, float)[:-1] if ciclo else np.asarray(x, float)
    r = int(round(2 * s))
    y = gaussian_filter1d(maximum_filter1d(y, 2 * r + 1, mode=m), s, mode=m, radius=r)
    return np.r_[y, y[0]] if ciclo else y


def _corrente(a, L, topo, comp):
    """Dois pesos pendurados um no outro. O chão e a ponta do queixo empurram-nos para a frente, sem saltos. -> direções (n, 2, 3)."""
    T1 = pendulo(topo, .45, a.ciclo, .55)
    T2 = pendulo(topo + _baixo(T1) * comp[0], .45, a.ciclo, .55)
    F = np.stack([-l["cabeca"][:3, 1] for l in L])[:, :2]
    F /= np.linalg.norm(F, axis=1, keepdims=True)
    k = [np.linalg.inv(l["queixo"]) for l in L]
    f = np.linspace(0, 1, 7)[:, None]
    fora = np.flatnonzero(topo[:, 2] > sum(comp) + .07)      # a nascer, a ponta ainda vem presa na terra
    fora = fora[0] if topo[0, 2] < 0 else 0

    def serve(i, e):
        d = _baixo(np.stack([T1[i] + F[i] * e, T2[i] + F[i] * e * 1.25]))
        P = np.vstack([topo[i] + d[0] * comp[0] * f, topo[i] + d[0] * comp[0] + d[1] * comp[1] * f])
        S = P @ k[i][:3, :3].T + k[i][:3, 3]
        return P[:, 2].min() > min(.06, topo[i, 2] - .05) and not ((np.abs(S[:, 0]) < .24) & (S[:, 2] > 1.06) & (S[:, 2] < 1.42) & (S[:, 1] > -1.93) & (S[:, 1] < -1.45)).any()
    e = np.array([0. if i < fora else next((x for x in range(0, 130, 2) if serve(i, x)), 0.) for i in range(a.n)])
    e = _envolve(e, a.ciclo, 1.5)[:, None]
    return np.stack([_baixo(T1 + F * e), _baixo(T2 + F * e * 1.25)], 1)


def aponta(p, n, d, vira):
    """Osso n com o eixo na direção d (mundo), depois do giro `vira` (mundo)."""
    d0 = vira @ un(PO.OSS.pta[n] - PO.OSS.cab[n])
    k = np.cross(d0, d)
    s = np.linalg.norm(k)
    Q = np.eye(3) if s < 1e-9 else eixo(k, math.degrees(math.atan2(s, d0 @ d)))
    return p.orienta(n, Q @ vira)


def _guinada(p, n):
    d = p.delta(n) @ A(0, -1, 0)
    return eixo((0, 0, 1), math.degrees(math.atan2(d[0], -d[1])))


def pendurar(a, pano=.8, rijo=None):
    """Argola, corrente, cordas e mortalha, com peso e atraso. Corre depois de `faz`."""
    n, O = a.n, PO.OSS
    L = [p.leva() for p in a.P]
    pt = lambda b, x: np.stack([(l[b] @ np.r_[x, 1])[:3] for l in L])  # noqa: E731
    # a argola roda no focinho, só para a frente e para trás, até onde o osso deixa
    eixoX = np.stack([l["cabeca"][:3, 0] for l in L])
    d = _baixo(pendulo(pt("cabeca", O.cab["sec_argola"]), .25, a.ciclo, .6))
    d = un(d - (d * eixoX).sum(1, keepdims=True) * eixoX)
    d0 = un(O.pta["sec_argola"] - O.cab["sec_argola"])
    ang = np.empty(n)
    for i in range(n):
        loc = L[i]["cabeca"][:3, :3].T @ d[i]
        ang[i] = math.degrees(math.atan2(np.cross(d0, loc)[0], d0 @ loc))
    ang = np.clip(ang, -45, 6)                               # negativo: para a frente, fora do queixo
    R0, c0 = pecas()["sec_argola"], O.cab["sec_argola"]
    for i in range(n):                                       # e nunca dentro dele
        k = np.linalg.inv(L[i]["queixo"]) @ L[i]["cabeca"]
        while ang[i] > -66:
            S = ((R0 - c0) @ euler(x=ang[i]).T + c0) @ k[:3, :3].T + k[:3, 3]
            if not ((np.abs(S[:, 0]) < .22) & (S[:, 2] > 1.08) & (S[:, 2] < 1.46) & (S[:, 1] > -1.89)).any():
                break
            ang[i] -= 2
    ang = -_envolve(-ang, a.ciclo)
    for i, p in enumerate(a.P):
        p.gira(sec_argola=0)
        base = p.delta("cabeca")
        p.orienta("sec_argola", base @ euler(x=ang[i]))
    L = [p.leva() for p in a.P]
    comp = [np.linalg.norm(O.pta[b] - O.cab[b]) for b in ("sec_corrente_1", "sec_corrente_2")]
    c = _corrente(a, L, pt("sec_argola", O.cab["sec_corrente_1"]), comp)
    corda = {b: _baixo(pendulo(pt("pescoco_1", O.cab[b]), np.linalg.norm(O.pta[b] - O.cab[b]), a.ciclo, .4)) for b in ("sec_corda_1", "sec_corda_2")}
    mort = {}
    for b in ("sec_mortalha_1", "sec_mortalha_E", "sec_mortalha_D"):
        mort[b] = cadeia(pt(O.pai[b], O.cab[b]), [.45], a.ciclo, 7.)[:, 0]
    for i, p in enumerate(a.P):
        y = _guinada(p, "cabeca")
        aponta(p, "sec_corrente_1", c[i, 0], y)
        aponta(p, "sec_corrente_2", c[i, 1], y)
        y = _guinada(p, "pescoco_1")
        for b, x in corda.items():
            r0 = un(O.pta[b] - O.cab[b])
            aponta(p, b, un(x[i] + y @ (r0 - A(0, 0, -1))), y)
        for b, x in mort.items():
            R = p.delta(O.pai[b])
            H = R @ PO.parte(R.T, pano)
            v = x[i]
            Q = np.cross(A(0, 0, -1), v)
            s = np.linalg.norm(Q)
            g = np.clip(math.degrees(math.atan2(s, -v[2])), 0, 28) * .8
            p.orienta(b, (eixo(Q, g) if s > 1e-6 else np.eye(3)) @ H)
    return a


# ==========================================================================
# Ossos soltos
# ==========================================================================
def solto(n, M, larga, fim, v=None, bate=None, g=14., salta=.07, balanca=7., semente=0, desvio=(0, 0)):
    """Voo de um osso: preso até `larga` (M = (q, 4, 4) do que o prende), depois cai com gravidade até à matriz `fim`, ressalta duas vezes e assenta.
    v = velocidade de saída em z (m/s); sem ela, herda a que trazia. bate = quadro em que tem de tocar (só então a saída se acerta). Devolve ((n, 4, 4), quadro do toque)."""
    cen = np.mean(pecas()[solto.osso], 0)
    c0 = np.linalg.inv(PO.descanso()[solto.osso]) @ np.r_[cen, 1]
    i = larga - 1
    A0, out = M[i], M.copy()
    p0, p1 = (A0 @ c0)[:3], (fim @ c0)[:3]
    h = (M[i] @ c0 - M[max(i - 1, 0)] @ c0)[:3] * FPS
    if bate:
        T = (bate - larga) / FPS
        vz = (p1[2] - p0[2]) / T + g * T / 2
    else:
        vz = h[2] if v is None else v
        T = (vz + math.sqrt(max(vz * vz + 2 * g * (p0[2] - p1[2]), 1e-4))) / g
    R0 = Rotation.from_matrix(A0[:3, :3])
    W = (Rotation.from_matrix(fim[:3, :3]) * R0.inv()).as_rotvec()
    bat = abs(vz - g * T)
    al = min(salta, bat * .02)
    T1, T2 = 2 * math.sqrt(2 * al / g), math.sqrt(2 * al / g)          # o segundo ressalto tem um quarto da altura
    rnd = np.random.default_rng(semente)
    a = rnd.uniform(0, 2 * np.pi)
    kx = A(math.cos(a), math.sin(a), 0)
    for q in range(i, n):
        t = (q - i) / FPS
        if t < T:
            u = t / T
            p = p0 + (p1 - p0) * A(u, u, 0)
            p[2] = p0[2] + vz * t - g * t * t / 2
            p[:2] += np.array(desvio) * math.sin(np.pi * u)
            R = Rotation.from_rotvec(W * (u ** 2 if any(desvio) else u)) * R0
        else:
            u, amp = ((t - T) / T1, 1.) if t < T + T1 else ((t - T - T1) / T2, .35)
            p, R = p1.copy(), Rotation.from_matrix(fim[:3, :3])
            if u < 1:
                p[2] += 4 * al * u * (1 - u) * (1 if amp == 1 else .25)
                R = Rotation.from_rotvec(kx * math.radians(balanca) * amp * math.sin(np.pi * u) * (1 if amp == 1 else -1)) * R
        m = np.eye(4)
        m[:3, :3] = R.as_matrix()
        m[:3, 3] = p - m[:3, :3] @ c0[:3]
        out[q] = m
    # em voo não entra no chão mais do que no fim
    V = pecas()[solto.osso]
    H = np.c_[V, np.ones(len(V))] @ np.linalg.inv(PO.descanso()[solto.osso]).T
    fundo = min(0., (H @ fim[2]).min())
    for q in range(i + 1, n):
        out[q][2, 3] += max(0., fundo - (H @ out[q][2]).min())
    return out, larga + T * FPS


def no_blender(arm, acoes):
    """As mesmas ações como `Action` do Blender, para o .fbx."""
    import bpy
    arm.animation_data_create()
    for a in acoes:
        ac = bpy.data.actions.new(a.nome)
        ac.use_fake_user = True
        arm.animation_data.action = ac
        B = [p.base() for p in a.P]
        for b in NOMES:
            pb = arm.pose.bones[b]
            pb.rotation_mode = "QUATERNION"
            q = Rotation.from_matrix(np.stack([x[b][1] for x in B])).as_quat()[:, [3, 0, 1, 2]]
            for i in range(1, a.n):
                if q[i] @ q[i - 1] < 0:
                    q[i] = -q[i]
            for i in range(a.n):
                pb.rotation_quaternion, pb.location, pb.scale = q[i], B[i][b][0], [B[i][b][2]] * 3
                for via in ("rotation_quaternion", "location") + (("scale",) if b == "olhos" else ()):
                    pb.keyframe_insert(via, frame=i + 1)
        for c in ac.layers[0].strips[0].channelbags[0].fcurves:
            for k in c.keyframe_points:
                k.interpolation = "LINEAR"
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.matrix_basis.identity()


# ==========================================================================
# Medidas
# ==========================================================================
def _ossos_de(m):
    b, l = m.split("_")
    return ["mao_" + l, "dedos_mao_" + l] if b == "mao" else ["pe_" + l, "dedos_pe_" + l]


def medir(a, vel=None):
    """Escorregamento (mm, somado num apoio inteiro), altura do apoio, o que entra no chão, erro da cinemática, dobra do pulso, cotovelo e torção."""
    X = a.pele()
    V, F, W = malha()
    k = W.argmax(1)
    vel = a.vel if vel is None else vel
    r = {}
    for m, C in a.chao.items():
        C = np.r_[C[:-1], False] if a.ciclo else C
        v = np.isin(k, [NOMES.index(b) for b in _ossos_de(m)])
        Y = X[:, v]
        z = Y[:, :, 2].min(1) * 1000
        pior, troca = 0, 0
        N = a.n - 1 if a.ciclo else a.n
        ini = [i for i in range(N) if C[i] and not (C[(i - 1) % N] if i or a.ciclo else False)] or ([0] if C[0] else [])
        for i in ini:                                        # um apoio inteiro, mesmo que dê a volta ao ciclo
            s = [i]
            while len(s) < N and (a.ciclo or s[-1] + 1 < N) and C[(s[-1] + 1) % N]:
                s.append((s[-1] + 1) % N)
            B = Y[s].copy()
            B[:, :, 1] -= np.arange(len(s))[:, None] * vel / FPS
            t = B[:, :, 2] < .008                            # quanto anda cada ponto do osso enquanto toca o chão
            for v_ in np.where(t.sum(0) > 1)[0]:
                p_ = B[t[:, v_], v_, :2]
                pior = max(pior, np.linalg.norm(p_ - p_[0], axis=1).max() * 1000)
            e = np.linalg.norm(np.diff(B[:, :, :2], axis=0), axis=2) * (t[1:] & t[:-1])
            troca = max(troca, e.max() * 1000 if len(e) else 0)
        r[m] = f"escorrega {pior:.1f} | num quadro {troca:.1f} | paira {z[C].max() if C.any() else 0:.1f} | mais fundo {z.min():.1f} no {z.argmin() + 1}"
    z = X[:, :, 2].min(1) * 1000
    r["ponto mais baixo"] = f"{z.min():.0f} no {z.argmin() + 1} ({NOMES[k[X[z.argmin(), :, 2].argmin()]]})"
    e = np.array([[p.erro.get(x, 0) for x in ("mao_E", "mao_D", "pe_E", "pe_D")] for p in a.P])
    r["IK (mm)"] = {x: f"{e[:, i].max()} no {e[:, i].argmax() + 1}" for i, x in enumerate(("mao_E", "mao_D", "pe_E", "pe_D")) if e[:, i].max() > 0} or "0"
    M = a.mundos()
    M0 = PO.descanso()
    for l in "ED":
        rel = lambda x, y: np.einsum("nji,njk->nik", M[x][:, :3, :3] @ (M0[x][:3, :3].T @ M0[y][:3, :3]), M[y][:, :3, :3])  # noqa: E731
        u, f = [un(M[b][:, :3, 1]) for b in ("umero_" + l, "radio_" + l)]
        cot = np.degrees(np.arccos(np.clip((u * f).sum(1), -1, 1)))
        h0 = np.degrees(np.arccos(M0["radio_" + l][:3, 1] @ M0["mao_" + l][:3, 1]))
        h = np.degrees(np.arccos(np.clip((M["radio_" + l][:, :3, 1] * M["mao_" + l][:, :3, 1]).sum(1), -1, 1)))
        pv = np.degrees(Rotation.from_matrix(rel("radio_" + l, "mao_" + l)).magnitude())
        dc = np.degrees(Rotation.from_matrix(rel("radio_" + l, "cubito_" + l)).magnitude())
        tw = [p.torcao[l] if hasattr(p, "torcao") else 0 for p in a.P]
        J = M["radio_" + l][:, :3, 3]
        r["braço " + l] = f"cotovelo {cot.min():.0f}..{cot.max():.0f} | pulso contra o antebraço {h.min():.0f}..{h.max():.0f} (descanso {h0:.0f}) | pulso giro {pv.max():.0f} no {pv.argmax() + 1} | cúbito/rádio {dc.max():.0f} no {dc.argmax()+1} | torção {min(tw)}..{max(tw)} | cotovelo anda {np.linalg.norm(np.diff(J, axis=0), axis=1).max() * 1000:.0f} no {np.linalg.norm(np.diff(J, axis=0), axis=1).argmax() + 1}"
    return r


def balanco(a):
    """O que pende: maior giro num quadro e maior mudança de giro de um quadro para o seguinte (graus e quadro), no mundo; e quanto a ponta muda de velocidade (cm/quadro), ao lado do mesmo valor no ponto que a segura."""
    L, O, r = [p.leva() for p in a.P], PO.OSS, {}
    pt = lambda b, x: np.stack([(l[b] @ np.r_[x, 1])[:3] for l in L]) * 100  # noqa: E731
    for b in ("sec_argola", "sec_corrente_1", "sec_corrente_2", "sec_corda_1", "sec_corda_2", "sec_mortalha_1", "sec_mortalha_E", "sec_mortalha_D"):
        e = "cabeca" if b in ("sec_argola", "sec_corrente_1", "sec_corrente_2") else O.pai[b]
        c, f = pt(b, O.cab[b]), pt(b, O.pta[b])
        s = pt(e, O.cab["sec_argola"] if e == "cabeca" else O.cab[b])
        d = un(f - c)
        if a.ciclo:                                          # dá a volta: a emenda conta como outro quadro qualquer
            d, f, s = (np.vstack([x, x[1:3]]) for x in (d, f, s))
        w = np.cross(d[:-1], d[1:])
        g = np.degrees(np.arctan2(np.linalg.norm(w, axis=1), (d[:-1] * d[1:]).sum(1)))
        w = np.degrees(np.linalg.norm(np.diff(un(w + 1e-12) * np.radians(g)[:, None], axis=0), axis=1))
        v = lambda x: np.linalg.norm(np.diff(x, 2, axis=0), axis=1)  # noqa: E731
        r[b] = f"giro {g.max():.0f} no {g.argmax() % (a.n - 1) + 2} | muda {w.max():.0f} no {w.argmax() % (a.n - 1) + 2} | ponta {v(f).max():.0f} no {v(f).argmax() % (a.n - 1) + 2}, quem segura {v(s).max():.0f} no {v(s).argmax() % (a.n - 1) + 2}"
    return r


def salto(a, b, i, j):
    """Maior distância (mm) entre a malha do quadro i de `a` e a do j de `b`."""
    V, F, W = malha()
    H = np.c_[V, np.ones(len(V))]
    f = lambda p: np.einsum("vb,bij,vj->vi", W, np.stack([p.leva()[o] for o in NOMES])[:, :3], H, optimize=True)  # noqa: E731
    return float(np.linalg.norm(f(a.P[i - 1]) - f(b.P[j - 1]), axis=1).max() * 1000)


def folgas(a, quadros=None, limite=.05):
    """Pares que se tocam ou ficam a menos de `limite`, por quadro (provas.py, na malha leve). mm; negativo = entra."""
    import bpy  # noqa: F401  (traz o mathutils)
    import provas
    provas._PARTES.setdefault("argola", ("sec_argola",))
    pares = provas.PARES + [("argola", "queixo"), ("argola", "punho E"), ("argola", "punho D"), ("chifres e cabeça", "pescoço"), ("canela E", "canela D"), ("canela E", "punho E"), ("canela D", "punho D"), ("canela E", "antebraço E"), ("canela D", "antebraço D"), ("omoplata E", "costelas"), ("omoplata D", "costelas")]
    V, F, W = malha()
    k = W.argmax(1)
    J = []
    for i, o in enumerate(NOMES):
        f = F[(k[F] == i).all(1)]
        if len(f):
            u, inv = np.unique(f, return_inverse=True)
            J.append((V[u], inv.reshape(-1, 3), o))
    out = {}
    for q in quadros or range(1, a.n + 1):
        for par, d in provas.folgas(J, a.P[q - 1], pares, n=600, limite=limite).items():
            out.setdefault(par, {})[q] = d
    return out
