"""Esqueleto da Besta do Ossário (41 ossos) e poses por cinemática inversa. Metros; frente = -Y; esquerda dela = +X.

Os eixos são os da família do lobo: +Y da cabeça à ponta do osso, X o mais paralelo possível ao da direita para a esquerda dela.
Um giro local de +X baixa o focinho e leva a ponta do membro para trás."""
from __future__ import annotations

import math
from types import SimpleNamespace as Ns

import numpy as np

A = lambda *p: np.array(p, float)  # noqa: E731
_M = A(-1, 1, 1)
S3 = np.diag(_M)

# nome: (pai, cabeça, ponta). Os _E ganham irmão _D por espelho.
_TAB = [
    ("root", None, (0, 0, 0), (0, 0, .30)),
    ("pelvis", "root", (0, 1.14, 1.10), (0, .90, 1.70)),
    ("lombo", "pelvis", (0, .90, 1.70), (0, .56, 2.02)),
    ("peito", "lombo", (0, .56, 2.02), (0, -.49, 2.36)),
    ("costelas_E", "peito", (.10, .18, 2.30), (.62, .14, 1.50)),
    ("crista_1", "peito", (0, .37, 2.16), (.12, .92, 3.10)),
    ("crista_2", "peito", (0, -.04, 2.37), (0, .30, 3.50)),
    ("pescoco_1", "peito", (0, -.49, 2.36), (0, -.71, 2.28)),
    ("pescoco_2", "pescoco_1", (0, -.71, 2.28), (0, -1.07, 2.18)),
    ("cabeca", "pescoco_2", (0, -1.07, 2.18), (0, -2.005, 1.434)),
    ("queixo", "cabeca", (0, -1.225, 2.059), (0, -1.77, 1.20)),
    ("olhos", "cabeca", (0, -1.517, 2.065), (0, -1.60, 2.15)),
    ("escapula_E", "peito", (.80, -.40, 2.35), (1.05, -.69, 2.00)),
    ("umero_E", "escapula_E", (1.05, -.69, 2.00), (1.48, -.27, 1.33)),
    ("radio_E", "umero_E", (1.48, -.27, 1.33), (1.30, -.72, .697)),
    ("cubito_E", "umero_E", (1.48, -.27, 1.33), (1.36, -.70, .697)),
    ("mao_E", "radio_E", (1.30, -.72, .697), (1.265, -1.19, .345)),
    ("dedos_mao_E", "mao_E", (1.265, -1.19, .345), (1.25, -1.10, .03)),
    ("femur_E", "pelvis", (.306, 1.213, 1.058), (.69, .63, .82)),
    ("tibia_E", "femur_E", (.69, .63, .82), (.70, 1.05, .22)),
    ("pe_E", "tibia_E", (.70, 1.05, .22), (.82, .62, .06)),
    ("dedos_pe_E", "pe_E", (.82, .62, .06), (.86, .46, .04)),
    ("sec_argola", "cabeca", (0, -2.005, 1.434), (0, -1.885, 1.22)),
    ("sec_corrente_1", "sec_argola", (0, -1.885, 1.22), (.028, -1.86, .945)),
    ("sec_corrente_2", "sec_corrente_1", (.028, -1.86, .945), (.024, -1.87, .67)),
    ("sec_corda_1", "pescoco_1", (.10, -.73, 1.98), (.10, -.70, 1.26)),
    ("sec_corda_2", "pescoco_1", (-.04, -.73, 1.98), (-.05, -.68, 1.52)),
    ("sec_mortalha_1", "pelvis", (0, 1.50, 1.45), (0, 1.60, 1.05)),
    ("sec_mortalha_E", "lombo", (.65, 1.00, 1.50), (.74, 1.02, 1.00)),
]


def esqueleto():
    nomes, cab, pta, pai = [], {}, {}, {}

    def poe(n, p, a, b):
        nomes.append(n)
        cab[n], pta[n], pai[n] = np.array(a, float), np.array(b, float), p
    # um lado inteiro antes do outro
    for n, p, a, b in _TAB:
        if n.endswith("_E"):
            poe(n, p, a, b)
            d = lambda s: s[:-2] + "_D" if s and s.endswith("_E") else s  # noqa: E731
            poe(d(n), d(p), np.array(a) * _M, np.array(b) * _M)
        else:
            poe(n, p, a, b)
    return Ns(nomes=nomes, cab=cab, pta=pta, pai=pai, i={n: k for k, n in enumerate(nomes)})


def un(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def eixo(k, graus):
    k = un(k)
    a = math.radians(graus)
    M = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(a) * M + (1 - math.cos(a)) * M @ M


def euler(x=0, y=0, z=0):
    """Giro em eixos do mundo: primeiro X, depois Y, depois Z. +X baixa a frente; +Y tomba para a esquerda dela; +Z vira-a para a esquerda dela."""
    return eixo((0, 0, 1), z) @ eixo((0, 1, 0), y) @ eixo((1, 0, 0), x)


def vetor(R):
    """Matriz -> eixo vezes ângulo (rad)."""
    from scipy.spatial.transform import Rotation
    return Rotation.from_matrix(R).as_rotvec()


def parte(R, k):
    """Uma fração k do giro R."""
    from scipy.spatial.transform import Rotation
    return Rotation.from_rotvec(vetor(R) * k).as_matrix()


def quadro(d, n):
    """Colunas: d, n perpendicular a d, d x n."""
    d = un(d)
    n = un(n - d * (n @ d))
    return np.stack([d, n, np.cross(d, n)], 1)


OSS = esqueleto()


def descanso(oss=OSS):
    M = {}
    for n in oss.nomes:
        y = un(oss.pta[n] - oss.cab[n])
        x = A(1, 0, 0)
        x = un(x - y * (x @ y))
        m = np.eye(4)
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, np.cross(x, y), oss.cab[n]
        M[n] = m
    return M


class Pose:
    """Giros locais `R[osso]`, posições somadas `t[osso]` (mundo) e escalas `s[osso]` (só `olhos`)."""

    def __init__(self, oss=OSS):
        self.o, self.M0 = oss, descanso(oss)
        self.R, self.t, self.s, self.erro = {}, {}, {}, {}
        self.rel = {n: (np.linalg.inv(self.M0[p]) @ self.M0[n] if (p := oss.pai[n]) else self.M0[n]) for n in oss.nomes}

    # ---- contas
    def matrizes(self):
        M = {}
        for n in self.o.nomes:
            p = self.o.pai[n]
            m = M[p] @ self.rel[n] if p else self.rel[n].copy()
            if n in self.t:
                m[:3, 3] += self.t[n]
            if n in self.R:
                m[:3, :3] = m[:3, :3] @ self.R[n]
            M[n] = m
        return M

    def base(self):
        """{osso: (posição local, matriz 3x3, escala)}: o que o Blender guarda em matrix_basis."""
        M, out = self.matrizes(), {}
        for n in self.o.nomes:
            p = self.o.pai[n]
            b = np.linalg.inv(M[p] @ self.rel[n] if p else self.rel[n]) @ M[n]
            out[n] = (b[:3, 3], b[:3, :3], self.s.get(n, 1.0))
        return out

    def leva(self):
        """{osso: matriz 4x4 que leva a malha do descanso para a pose}."""
        M = self.matrizes()
        return {n: M[n] @ np.linalg.inv(self.M0[n]) @ (np.eye(4) if n not in self.s else _escala(self.o.cab[n], self.s[n])) for n in self.o.nomes}

    def ponto(self, n, p, L=None):
        """Onde vai parar um ponto do descanso preso ao osso n."""
        return ((L or self.leva())[n] @ np.r_[p, 1])[:3]

    # ---- pôr
    def gira(self, **k):
        """osso=graus em X, ou osso=(x, y, z), nos eixos locais."""
        for n, v in k.items():
            self.R[n] = euler(*(v if np.ndim(v) else (v, 0, 0)))
        return self

    def move(self, **k):
        for n, v in k.items():
            self.t[n] = np.array(v, float)
        return self

    def orienta(self, n, D):
        """Osso n com o giro D (mundo) contado desde o descanso. Os de baixo na cadeia têm de vir depois."""
        p = self.o.pai[n]
        M = self.matrizes()
        base = (M[p] @ self.rel[n])[:3, :3] if p else self.rel[n][:3, :3]
        self.R[n] = base.T @ D @ self.M0[n][:3, :3]
        return self

    def delta(self, n):
        return self.leva()[n][:3, :3]

    def _dois(self, a, m, c, alvo, polo):
        """Cadeia de dois ossos: devolve (giro do 1.º, giro do 2.º, junta do meio, erro)."""
        P0 = [self.o.cab[a], self.o.cab[m], self.o.cab[c]]
        L1, L2 = np.linalg.norm(P0[1] - P0[0]), np.linalg.norm(P0[2] - P0[1])
        o = self.matrizes()[a][:3, 3]
        v = np.asarray(alvo, float) - o
        D = np.linalg.norm(v)
        d = v / D
        D1 = np.clip(D, abs(L1 - L2) + .05, (L1 + L2) * .995)
        x = (L1 ** 2 - L2 ** 2 + D1 ** 2) / (2 * D1)
        p = np.asarray(polo, float)
        p = un(p - d * (p @ d))
        j = o + d * x + p * math.sqrt(max(L1 ** 2 - x ** 2, 0))
        f = o + d * D1
        d0 = un(P0[2] - P0[0])
        q = P0[1] - P0[0]
        n0, n1 = np.cross(d0, un(q - d0 * (q @ d0))), np.cross(d, p)          # eixo da dobradiça
        return quadro(j - o, n1) @ quadro(P0[1] - P0[0], n0).T, quadro(f - j, n1) @ quadro(P0[2] - P0[1], n0).T, j, abs(D - D1)

    def braco(self, l, pulso, mao=np.eye(3), polo=None, dedos=0., torce=.85):
        """Pulso no ponto (m), mão com o giro `mao` desde o descanso, cotovelo para o lado do `polo`. dedos = graus que abrem."""
        s = 1 if l == "E" else -1
        polo = A(.55 * s, .75, .1) if polo is None else np.asarray(polo, float)
        a, r, u, h = (n + "_" + l for n in ("umero", "radio", "cubito", "mao"))
        R1, R2, j, e = self._dois(a, r, h, pulso, polo)
        self.orienta(a, R1)
        # torção do punho em volta do antebraço, repartida
        d0 = un(self.o.cab[h] - self.o.cab[r])
        d1 = R2 @ d0
        Q = R2.T @ np.asarray(mao)
        from scipy.spatial.transform import Rotation
        q = Rotation.from_matrix(Q).as_quat()
        tw = math.degrees(2 * math.atan2(q[:3] @ d0, q[3]))
        tw = (tw + 180) % 360 - 180
        self.orienta(r, eixo(d1, tw * torce) @ R2)
        self.orienta(u, eixo(d1, np.clip(tw * .35, -30, 30)) @ R2)
        self.orienta(h, mao)
        self.gira(**{"dedos_mao_" + l: dedos})
        self.erro["mao_" + l] = round(float(e) * 1000, 1)
        self.torcao = getattr(self, "torcao", {}) | {l: round(tw)}
        return self

    def perna(self, l, tornozelo, pe=np.eye(3), polo=None, dedos=0.):
        s = 1 if l == "E" else -1
        a, t, h = (n + "_" + l for n in ("femur", "tibia", "pe"))
        R1, R2, j, e = self._dois(a, t, h, tornozelo, A(.45 * s, -1, .25) if polo is None else polo)
        self.orienta(a, R1).orienta(t, R2).orienta(h, pe)
        self.gira(**{"dedos_pe_" + l: dedos})
        self.erro["pe_" + l] = round(float(e) * 1000, 1)
        return self

    def cabeca_(self, D, pescoco=(0, 0, 0)):
        """Cabeça com o giro D (mundo). `pescoco` = graus (mundo) que o pescoço dobra em relação ao peito; a primeira vértebra faz metade."""
        P = self.delta("peito")
        self.orienta("pescoco_1", euler(*(np.array(pescoco, float) * .5)) @ P).orienta("pescoco_2", euler(*pescoco) @ P)
        return self.orienta("cabeca", D)

    def tronco(self, bacia=(0, 0, 0), peito=(0, 0, 0), lombo=.5, bacia_giro=None):
        """Bacia movida (m) e peito com o giro (x, y, z) graus do mundo; a bacia faz .35 dele, se não se disser outro, e o lombo `lombo`."""
        g = np.array(peito, float)
        self.move(pelvis=bacia)
        b = g * .35 if bacia_giro is None else np.array(bacia_giro, float)
        self.orienta("pelvis", euler(*b)).orienta("lombo", euler(*(b + (g - b) * lombo)))
        return self.orienta("peito", euler(*g))

    def pendura(self, corrente=(0, 0), argola=0., corda=(0, 0), pano=.8):
        """O que pende fica a prumo: corrente e cordas de todo, a mortalha em parte. (x, y) = graus de balanço."""
        yaw = lambda n: eixo((0, 0, 1), math.degrees(math.atan2(-(d := self.delta(n) @ A(0, -1, 0))[0] * -1, -d[1])))  # noqa: E731
        if argola:
            self.gira(sec_argola=argola)
        y = yaw("cabeca")
        self.orienta("sec_corrente_1", euler(corrente[0], corrente[1]) @ y)
        self.orienta("sec_corrente_2", euler(corrente[0] * 1.6, corrente[1] * 1.6) @ y)
        for n in ("sec_corda_1", "sec_corda_2"):
            self.orienta(n, euler(*corda) @ yaw("pescoco_1"))
        for n in ("sec_mortalha_1", "sec_mortalha_E", "sec_mortalha_D"):
            p = self.delta(self.o.pai[n])
            self.orienta(n, p @ parte(p.T, pano))
        return self


def _escala(c, k):
    m = np.eye(4) * k
    m[3, 3] = 1
    m[:3, 3] = np.asarray(c) * (1 - k)
    return m


# ==========================================================================
# Poses de prova
# ==========================================================================
PULSO = A(1.30, -.72, .697)                                  # pulso do descanso: os dedos tocam em z 0
PUNHO = A(1.27, -.96, .40)                                   # centro do punho no descanso
PE = A(.70, 1.05, .22)


def lado(l):
    return 1 if l == "E" else -1


def pulso_de(l, centro, mao=np.eye(3)):
    """Onde fica o pulso para o centro do punho estar em `centro`."""
    m = A(lado(l), 1, 1)
    return np.asarray(centro, float) + np.asarray(mao) @ ((PULSO - PUNHO) * m)


def no_chao(l, x, y, mao=np.eye(3), sobe=0.):
    """Pulso para o punho assente, com o centro em (x, y)."""
    return pulso_de(l, (x, y, PUNHO[2] + sobe), mao)


def rola_mao(l, x, y, graus, sobe=0.):
    """Punho que rola sobre os nós dos dedos, assentes em (x, y): devolve (pulso, giro da mão)."""
    M, k = euler(x=graus), A(1.20 * lado(l), -1.10, .03)
    return A(x, y, .03 + sobe) + M @ (PULSO * A(lado(l), 1, 1) - k), M


def rola_pe(l, x, y, graus):
    """Pé que rola sobre a raiz dos dedos; (x, y) = tornozelo com o pé assente. Devolve (tornozelo, giro)."""
    M, k = euler(x=graus), A(.82 * lado(l), .62, .05)
    c = PE * A(lado(l), 1, 1)
    return A(x, y, PE[2]) - c + k + M @ (c - k), M


def apoia(p, pe_E=(.70, 1.05), pe_D=(-.70, 1.05), sobe=(0, 0), rola=(0, 0), dedos=(0, 0)):
    for l, q, z, r, d in zip("ED", (pe_E, pe_D), sobe, rola, dedos):
        p.perna(l, (*q, PE[2] + z), euler(x=r), polo=(.12 * lado(l), -1, .55), dedos=d)
    return p


def desenho():
    """A pose da imagem escolhida: cabeça a 27 para a esquerda, tombada 8; um punho à frente do outro."""
    p = Pose()
    p.move(escapula_E=(.03, .10, -.02), escapula_D=(-.01, -.06, .02))
    p.cabeca_(euler(z=27) @ euler(x=30) @ euler(y=8) @ euler(x=-30), (0, 0, -17))
    p.braco("E", (1.28, -.42, PULSO[2]), polo=(.25, .42, 0)).braco("D", (-1.34, -.96, PULSO[2]), polo=(-.32, .44, 0))
    p.perna("E", (.66, .92, .22), euler(z=-2), polo=(.13, -.52, .18)).perna("D", (-.74, 1.18, .22), euler(z=-2), polo=(-.10, -.47, .18))
    return p.pendura()


def idle(volta=0.):
    """Quadro 1 da idle-loop (o desenho) com a cabeça a `volta` graus."""
    p = desenho()
    return p.cabeca_(euler(z=volta) @ euler(x=30) @ euler(y=8 * volta / 27) @ euler(x=-30), (0, 0, -17 * volta / 27)).pendura()


def erguido(l="D", sobe=0.):
    """Aviso do stomp-loop (q 4 a 16 com o punho direito; q 49 a 61 com o esquerdo): senta-se nas ancas, punho no alto."""
    s, o = lado(l), "E" if l == "D" else "D"
    p = Pose().tronco((0, .10, -.15), (-11, -8 * s, 0), bacia_giro=(-7, -3 * s, 0))
    p.move(**{"escapula_" + l: (.02 * s, .02, .05), "escapula_" + o: (-.05 * s, .08, -.02)})
    p.gira(**{"escapula_" + l: (-10, 0, 0)})
    p.cabeca_(euler(x=-6, z=27 * -s), (-4, 0, 8 * s))
    p.gira(queixo=2)
    p.braco(o, no_chao(o, -.60 * s, -1.20), polo=(-.45 * s, .75, .05))
    # para fora e para trás: a 1,25; -1,05 (design) o punho tapava-se com o corpo, visto a 315 graus
    M = euler(x=-150, z=0)
    p.braco(l, pulso_de(l, (1.90 * s, 0, 3.35 + sobe), M), M, polo=(.75 * s, .30, -.35), dedos=-18)
    return apoia(p).pendura()


def impacto(l="D"):
    """Q 22 e 67: os dois punhos no chão, perto do meio; o queixo fecha."""
    s = lado(l)
    p = Pose().tronco((0, -.02, -.02), (5, 0, 0))
    p.cabeca_(euler(x=8, z=10 * -s), (4, 0, 0)).gira(queixo=-17)
    for k in "ED":
        p.braco(k, no_chao(k, .60 * lado(k), -1.20), polo=(.45 * lado(k), .75, .1))
    return apoia(p).pendura((-10 * 1, 0))


def queda(l="D"):
    """Q 19: o punho a descer, por fora do chifre."""
    s, o = lado(l), "E" if l == "D" else "D"
    p = Pose().tronco((0, .05, -.08), (-3, -4 * s, 0))
    p.move(**{"escapula_" + o: (-.03 * s, .05, -.01)})
    p.cabeca_(euler(x=0, z=24 * -s), (0, 0, 6 * s))
    p.braco(o, no_chao(o, -.60 * s, -1.20), polo=(-.45 * s, .75, .05))
    M = euler(x=-50)
    p.braco(l, pulso_de(l, (1.34 * s, -1.42, 2.20), M), M, polo=(.8 * s, .45, -.1))
    return apoia(p).pendura()


def troca(l="E"):
    """Q 40: o punho sai do chão por fora do chifre; o peso já está no outro."""
    s, o = lado(l), "E" if l == "D" else "D"
    p = Pose().tronco((0, .06, -.09), (-6, -5 * s, 0))
    p.cabeca_(euler(x=-2, z=12 * -s), (0, 0, 5 * s))
    p.braco(o, no_chao(o, -.60 * s, -1.20), polo=(-.45 * s, .75, .05))
    M = euler(x=-35, z=-10 * s)
    p.braco(l, pulso_de(l, (1.45 * s, -1.05, 1.55), M), M, polo=(.8 * s, .55, .1))
    return apoia(p).pendura()


def passo(l="E"):
    """walk-loop: punho `l` a pousar à frente, o outro atrás a rolar sobre os nós; pés trocados."""
    s, o = lado(l), "E" if l == "D" else "D"
    p = Pose().tronco((0, 0, -.045), (2, 3 * s, 4 * -s))
    p.cabeca_(euler(x=6), (0, 0, 0))
    w, M = rola_mao(l, 1.0 * s, -1.62, -10, .012)
    p.braco(l, w, M, polo=(.45 * s, .75, 0), dedos=-6)
    w, M = rola_mao(o, -1.0 * s, -.78, 24, .05)
    p.braco(o, w, M, polo=(-.45 * s, .75, 0), dedos=-16)
    for k, y, g in ((l, 1.40, 26), (o, .62, 0)):
        w, M = rola_pe(k, .60 * lado(k), y, g)
        p.perna(k, w, M, polo=(.12 * lado(k), -1, .55), dedos=-g)
    return p.pendura()


def nasce():
    """spawn, q 20: punhos cravados, dorso e chifres fora da terra, ancas ainda enterradas."""
    p = Pose().tronco((0, .05, -1.45), (-22, 0, 0), bacia_giro=(-30, 0, 0))
    p.cabeca_(euler(x=-4), (10, 0, 0)).gira(queixo=6)
    p.braco("D", no_chao("D", -1.05, -1.25), polo=(-1, .5, .5)).braco("E", no_chao("E", 1.05, -1.15), polo=(1, .5, .5))
    for k in "ED":
        p.perna(k, (.70 * lado(k), 1.10, -.75), euler(x=0), polo=(.12 * lado(k), -1, .4))
    p.s["olhos"] = .5
    return p.pendura()


# death do q 50 em diante: osso, giro (x, y, z) desde o descanso em eixos do mundo, sítio da cabeça do osso (m).
# Saiu de uma procura: cada peça cai deitada sobre as que já lá estão. A espinha (bacia, lombo, peito) fica inteira, porque a mortalha se agarra a ela;
# as pontas das costelas ficam até 0,28 m dentro da terra.
MONTE = [
    ("cabeca", (-27, -2, 32), (-0.08, -0.626, 0.255)), ("costelas_E", (126, 60, 102), (1.628, 0.01, 0.445)), ("costelas_D", (88, -80, 152), (-0.65, 0.883, 0.595)),
    ("femur_E", (-15, -3, -1), (0.776, 1.194, 0.208)), ("femur_D", (-18, -11, 55), (-1.139, 1.262, 0.246)), ("tibia_E", (-133, -70, -132), (1.322, 0.036, 0.171)),
    ("tibia_D", (-127, 44, -135), (-0.897, 0.181, 0.151)), ("pe_E", (-173, 7, 73), (1.418, 0.923, 0.06)), ("pe_D", (-177, -7, 174), (-1.461, 1.125, 0.057)),
    ("umero_E", (57, -11, -80), (0.635, -0.656, 0.153)), ("umero_D", (47, 30, -48), (-1.21, -0.837, 0.209)), ("mao_E", (-45, 18, -36), (1.308, -0.914, 0.344)),
    ("mao_D", (125, 22, 93), (-0.809, -1.064, 0.557)), ("escapula_E", (160, 69, -100), (0.938, 0.444, 0.594)), ("escapula_D", (109, 82, 110), (-0.922, 0.433, 0.183)),
    ("crista_1", (114, -35, 57), (-1.006, 1.27, 0.511)), ("crista_2", (-57, 34, 171), (0.837, 0.603, 0.54)), ("radio_E", (-73, -28, -147), (1.505, -0.447, 0.396)),
    ("cubito_E", (-80, -72, -11), (0.946, -0.436, 0.438)), ("radio_D", (-63, 29, 74), (-1.61, -0.408, 0.35)), ("cubito_D", (129, -46, 71), (-0.523, -0.967, 0.45)),
    ("pescoco_1", (77, -19, 168), (-0.565, -0.495, 0.646)), ("pescoco_2", (27, 67, 106), (0.707, -1.19, 0.698)), ("queixo", (140, 15, 56), (-0.499, -1.353, 0.386)),
    ("sec_argola", (66, -5, -19), (-0.009, -1.633, 0.041)), ("sec_corrente_1", (-63, 74, 33), (0.639, -1.436, 0.102)), ("sec_corrente_2", (92, -10, -123), (0.71, -1.585, 0.067)),
]


def poisa(p, n, D, onde):
    """Osso solto com o giro D e a cabeça no ponto `onde` (mundo)."""
    p.t.pop(n, None)
    p.orienta(n, D)
    p.t[n] = A(*onde) - p.matrizes()[n][:3, 3]
    return p


def monte(geo=None):
    p, Z = Pose(), euler(z=-42)
    poisa(p, "pelvis", Z @ euler(64, 6, 0), (.51, 1.0, .05))
    p.orienta("lombo", Z @ euler(46, 4, 0)).orienta("peito", Z @ euler(10, 24, 0))
    for n, g, c in sorted(MONTE, key=lambda x: OSS.i[x[0]]):           # os pais primeiro
        poisa(p, n, euler(*g), c)
    p.orienta("sec_corda_1", euler(x=62, z=-70)).orienta("sec_corda_2", euler(x=66, z=30))
    p.orienta("sec_mortalha_1", Z @ euler(x=70)).orienta("sec_mortalha_E", Z @ euler(y=-62)).orienta("sec_mortalha_D", Z @ euler(y=62))
    p.s["olhos"] = .02
    return p


POSES = {"descanso": Pose, "desenho": desenho, "erguido_D": erguido, "queda_D": queda, "impacto_D": impacto, "troca_E": troca, "erguido_E": lambda: erguido("E"), "impacto_E": lambda: impacto("E"),
         "passo_E": passo, "passo_D": lambda: passo("D"), "spawn_meio": nasce, "monte": monte}
