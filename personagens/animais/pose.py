"""Pose de um animal da família: giros por osso, patas postas por cinemática inversa (só no plano do passo) e pele por pesos.

Giro em graus nos eixos locais do osso (X paralelo ao +X do mundo: ver esqueletos.md). mm, frente = -Y."""
from __future__ import annotations

import numpy as np

BRACO = ["escapula", "umero", "radio", "mao", "dedos_mao"]
PERNA = ["femur", "tibia", "metatarso", "dedos_pe"]


def giro(g):
    """Euler XYZ em graus -> matriz, como o Blender."""
    x, y, z = np.radians(g)
    cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


def descanso(oss):
    """Matriz 4x4 de cada osso parado: +Y da cabeça à ponta, X paralelo ao do mundo."""
    M = {}
    for n in oss.nomes:
        y = oss.pta[n] - oss.cab[n]
        y = y / np.linalg.norm(y)
        x = np.array([1., 0, 0])
        x = x - y * (x @ y)
        x /= np.linalg.norm(x)
        m = np.eye(4)
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, np.cross(x, y), oss.cab[n]
        M[n] = m
    return M


class Pose:
    def __init__(self, oss):
        self.o, self.M0, self.g, self.t = oss, descanso(oss), {}, {}
        self.rel = {n: (np.linalg.inv(self.M0[oss.pai[n]]) @ self.M0[n] if oss.pai[n] else self.M0[n]) for n in oss.nomes}

    def gira(self, **k):
        """nome=graus em X, ou nome=(x, y, z)."""
        for n, v in k.items():
            self.g[n] = np.array(v if np.ndim(v) else (v, 0, 0), float)
        return self

    def move(self, **k):
        """Posição somada, em mm do mundo (pelvis, escapula)."""
        for n, v in k.items():
            self.t[n] = np.array(v, float)
        return self

    def matrizes(self, so=None):
        M = {}
        for n in self.o.nomes if so is None else so:
            m = np.eye(4)
            if n in self.g:
                m[:3, :3] = giro(self.g[n])
            p = self.o.pai[n]
            M[n] = (M[p] @ self.rel[n] if p else self.rel[n].copy())
            if n in self.t:
                M[n][:3, 3] += self.t[n]
            M[n] = M[n] @ m
        return M

    def base(self):
        """{osso: (posição local em mm, matriz 3x3)}: o que o Blender guarda em `matrix_basis`."""
        M, out = self.matrizes(), {}
        for n in self.o.nomes:
            p = self.o.pai[n]
            b = np.linalg.inv(M[p] @ self.rel[n] if p else self.rel[n]) @ M[n]
            out[n] = (b[:3, 3], b[:3, :3])
        return out

    def ponta(self, n, M=None):
        M = M or self.matrizes()
        return (M[n] @ np.linalg.inv(self.M0[n]) @ np.r_[self.o.pta[n], 1])[:3]

    def pele(self, V, W):
        M = self.matrizes()
        out = np.zeros_like(V)
        H = np.c_[V, np.ones(len(V))]
        for n, i in self.o.i.items():
            q = W[:, i] > 0
            if q.any():
                out[q] += W[q, i][:, None] * (H[q] @ (M[n] @ np.linalg.inv(self.M0[n])).T)[:, :3]
        return out

    def mirar(self, ponto, alvo, ossos, peso=.10, eixo=0, quais=(1, 2)):
        """Gira os `ossos` num eixo (0 = X) para que as coordenadas `quais` de `ponto(matrizes)` cheguem a `alvo`, com o menor desvio dos giros que já tinham."""
        from scipy.optimize import least_squares
        for n in ossos:
            self.g[n] = np.array(self.g.get(n, np.zeros(3)), float)
        x0, a = np.array([self.g[n][eixo] for n in ossos]), np.atleast_1d(alvo)

        def f(x):
            for n, v in zip(ossos, x):
                self.g[n][eixo] = v
            p = ponto(self.matrizes())
            return np.r_[[p[k] - v for k, v in zip(quais, a)], (x - x0) * peso * 10]
        s = least_squares(f, x0, max_nfev=60)
        f(s.x)
        return self

    # ---- patas ----------------------------------------------------------
    def angulos(self, lado, M=None):
        """Ângulos de dentro (graus), para conferir com os limites da família."""
        M = M or self.matrizes()
        p = {n: M[n][:3, 3] for n in self.o.nomes}
        a = lambda u, c, v: float(np.degrees(np.arccos(np.clip(np.dot(u - c, v - c) / np.linalg.norm(u - c) / np.linalg.norm(v - c), -1, 1))))  # noqa: E731
        s = "_" + lado
        d = self.ponta("mao" + s, M)
        e = self.ponta("metatarso" + s, M)
        return dict(ombro=a(p["escapula" + s], p["umero" + s], p["radio" + s]), cotovelo=a(p["umero" + s], p["radio" + s], p["mao" + s]), carpo=a(p["radio" + s], p["mao" + s], d),
                    joelho=a(p["femur" + s], p["tibia" + s], p["metatarso" + s]), jarrete=a(p["tibia" + s], p["metatarso" + s], e))

    def pata(self, qual, alvo, dedos=0., inicio=None, extra=None):
        """Leva a cabeça de `dedos_*` a `alvo` (y, z) e pousa os dedos com `dedos` graus de inclinação (0 = como no descanso).
        `qual` = "mao_E", "pe_D"... Fica o mais perto possível do descanso, com a escápula paralela ao antebraço (e o fêmur ao metatarso)."""
        from scipy.optimize import least_squares
        parte, lado = qual.split("_")
        K = [n + "_" + lado for n in (BRACO if parte == "mao" else PERNA)]
        sobe, n = [], K[0]
        while n:
            sobe.append(n)
            n = self.o.pai[n]
        so = sobe[::-1] + K[1:]
        s0 = np.array([self.g.get(n, np.zeros(3))[0] for n in K]) if inicio is None else np.array(inicio, float)
        peso = np.array([1.6, 1., 1., .55]) if parte == "mao" else np.array([1., 1., 1.])
        lim = dict(mao=[(-32, 32), (-75, 60), (-90, 80), (-30, 150)], pe=[(-75, 75), (-85, 90), (-95, 85)])[parte]

        def f(x):
            for n, v in zip(K, np.r_[x, 0]):
                self.g[n] = np.r_[v, self.g.get(n, np.zeros(3))[1:]]
            M = self.matrizes(so)
            p = M[K[-1]][:3, 3]
            r = [(p[1] - alvo[0]) * 2, (p[2] - alvo[1]) * 2, *(x * peso * .05)]
            if parte == "mao":
                r.append((x[0] - (x[0] + x[1] + x[2])) * .10)
            else:
                r.append((x[0] - (x[0] + x[1] + x[2])) * .08)
            r += list(np.array([max(a - v, 0) + max(v - b, 0) for v, (a, b) in zip(x, lim)]) * .5)
            if extra:
                r += extra(self, M)
            return r
        s = least_squares(f, s0[:-1], max_nfev=200)
        f(s.x)
        soma = sum(self.g.get(n, (0,))[0] for n in sobe + K[1:-1])
        self.g[K[-1]] = np.array([dedos - soma, 0, 0])
        M = self.matrizes(so)
        return float(np.hypot(M[K[-1]][1, 3] - alvo[0], M[K[-1]][2, 3] - alvo[1]))
