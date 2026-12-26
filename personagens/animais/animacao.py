"""Animação de quadrúpedes: curvas, patas com apoio no chão, cauda e orelhas com atraso, ações dentro do .glb e medidas.

Serve aos animais de `esqueletos.json`; cada um traz os seus números em `personagens/<slug>/animacao.py`.
Tudo corre para todos os quadros ao mesmo tempo (primeiro eixo = quadro). mm, graus, frente = -Y, chão em z 0, 30 quadros por segundo; quadro 1 = tempo 0.
Sinais (ver esqueletos.md): +X leva a ponta da perna para trás, o focinho para baixo e a cauda para cima; +Z leva a ponta de qualquer osso para a direita do bicho (-X)."""
from __future__ import annotations

import json
import pathlib
import struct

import numpy as np
from scipy.interpolate import CubicHermiteSpline, CubicSpline, PchipInterpolator

from . import pose as PO

FPS = 30
PATAS = ("mao_E", "mao_D", "pe_E", "pe_D")
CADEIA = {"mao": PO.BRACO, "pe": PO.PERNA}
rad, deg = np.radians, np.degrees


# ---------------------------------------------------------------- 1. curvas
def curva(chaves, n, ciclo=False, solta=False):
    """Chaves [(quadro, valor ou (x, y, z))] -> (n, k). Ciclo: spline periódica (não repetir a do fim). Ação única: sem passar das chaves e parada nas pontas;
    `solta` deixa a curva passar redonda pelas chaves do meio."""
    q = np.arange(1, n + 1.)
    K = np.array([c[0] for c in chaves], float)
    V = np.array([np.atleast_1d(np.asarray(c[1], float)) for c in chaves])
    if len(K) == 1:
        return np.repeat(V, n, 0)
    if ciclo:
        i = np.argsort(K)
        K, V = np.r_[K[i], K[i][0] + n - 1], np.r_[V[i], V[i][:1]]
        return CubicSpline(K, V, bc_type="periodic")((q - K[0]) % (n - 1) + K[0])
    if solta:
        return CubicSpline(K, V, bc_type="clamped")(np.clip(q, K[0], K[-1]))
    D = PchipInterpolator(K, V, axis=0).derivative()(K)
    D[0] = D[-1] = 0
    return CubicHermiteSpline(K, V, D)(np.clip(q, K[0], K[-1]))


def onda(n, amp, voltas=1, fase=0.):
    """Cosseno com `voltas` inteiras no ciclo de n quadros; `fase` = quadro do máximo."""
    return amp * np.cos(2 * np.pi * voltas * (np.arange(n) + 1 - fase) / (n - 1))


def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)


def alisa(x, s, ciclo):
    """Média gaussiana no tempo, de desvio `s` quadros; numa ação única as pontas não mexem."""
    from scipy.ndimage import gaussian_filter1d
    if ciclo:
        y = gaussian_filter1d(x[:-1], s, axis=0, mode="wrap")
        return np.concatenate([y, y[:1]])
    f = np.minimum(1, np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / (3 * s))[:, None]
    return x * (1 - f) + gaussian_filter1d(x, s, axis=0, mode="nearest") * f


# ---------------------------------------------------------------- 2. giros em lote
def giro(g):
    """Euler XYZ em graus (..., 3) -> matrizes (..., 3, 3), como `pose.giro`."""
    x, y, z = np.moveaxis(rad(np.asarray(g, float)), -1, 0)
    cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.stack([np.stack([cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx], -1), np.stack([sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx], -1), np.stack([-sy, cy * sx, cy * cx], -1)], -2)


def quat(R):
    """(n, 3, 3) -> (n, 4) em x, y, z, w, sem trocas de sinal entre quadros."""
    from scipy.spatial.transform import Rotation
    q = Rotation.from_matrix(R).as_quat()
    if q[0, 3] < 0:
        q = -q
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0:
            q[i] = -q[i]
    return q


# ---------------------------------------------------------------- 3. a ação
class Acao:
    """Uma ação em construção: `g` giros por osso (n, 3), `t` posição somada em mm do mundo, `R` giro local já pronto (vale sobre `g`)."""

    def __init__(self, oss, nome, n, ciclo=False):
        self.o, self.nome, self.n, self.ciclo, self.g, self.t, self.R, self.info = oss, nome, n, ciclo, {}, {}, {}, {}
        self.M0 = PO.descanso(oss)
        self.rel = {b: (np.linalg.inv(self.M0[oss.pai[b]]) @ self.M0[b] if oss.pai[b] else self.M0[b]) for b in oss.nomes}
        self.q = np.arange(1, n + 1.)

    def _tres(self, v):
        v = np.asarray(v, float)
        v = np.broadcast_to(v[:, None] if v.ndim == 1 and len(v) == self.n and self.n != 3 else v, (self.n, v.shape[-1] if v.ndim == 2 else (1 if v.ndim == 1 and len(v) == self.n else len(np.atleast_1d(v)))))
        return np.c_[v, np.zeros((self.n, 2))] if v.shape[1] == 1 else np.array(v)

    def gira(self, solta=False, **k):
        """osso=[(quadro, graus em X ou (x, y, z)), ...]"""
        for b, c in k.items():
            self.g[b] = self._tres(curva(c, self.n, self.ciclo, solta))
        return self

    def soma(self, osso, x=0., y=0., z=0.):
        """Soma ondas ou vetores de n quadros aos giros do osso."""
        self.g[osso] = self.g.get(osso, np.zeros((self.n, 3))) + np.stack([np.broadcast_to(v, self.n) for v in (x, y, z)], 1)
        return self

    def move(self, solta=False, **k):
        for b, c in k.items():
            self.t[b] = curva(c, self.n, self.ciclo, solta)
        return self

    def empurra(self, osso, x=0., y=0., z=0.):
        self.t[osso] = self.t.get(osso, np.zeros((self.n, 3))) + np.stack([np.broadcast_to(v, self.n) for v in (x, y, z)], 1)
        return self

    def local(self, b):
        return self.R[b] if b in self.R else giro(self.g[b]) if b in self.g else np.broadcast_to(np.eye(3), (self.n, 3, 3))

    def mundo(self, so=None, M=None):
        """{osso: (n, 4, 4)}, com `M` já calculado para os pais de `so`."""
        M = dict(M or {})
        for b in so or self.o.nomes:
            p = self.o.pai[b]
            m = M[p] @ self.rel[b] if p else np.repeat(self.rel[b][None], self.n, 0)
            m = m.copy()
            if b in self.t:
                m[:, :3, 3] += self.t[b]
            m[:, :3, :3] = m[:, :3, :3] @ self.local(b)
            M[b] = m
        return M

    def ponta(self, b, M):
        return (M[b] @ np.linalg.inv(self.M0[b]) @ np.r_[self.o.pta[b], 1])[:, :3]

    def base(self):
        """{osso: (posição local em mm (n, 3), giro local (n, 3, 3))}: o que vai para o ficheiro."""
        M, out = self.mundo(), {}
        for b in self.o.nomes:
            p = self.o.pai[b]
            m = M[p] @ self.rel[b] if p else np.repeat(self.rel[b][None], self.n, 0)
            t = np.einsum("nji,nj->ni", m[:, :3, :3], self.t[b]) if b in self.t else np.zeros((self.n, 3))
            out[b] = (t, self.local(b))
        return out

    # ---- cabeça firme -----------------------------------------------------
    def firmar_cabeca(self, partes=(.5, .3, .2), quanto=1., alto=0., guinada=0.):
        """Tira ao pescoço e à cabeça a parte da arfagem do peito, para o focinho não acenar. `alto`: quanto (0 a 1) a altura da cabeça também fica parada; `guinada`: quanto se tira das voltas do peito para os lados."""
        M = self.mundo(["pelvis", "lombo", "peito"] if "lombo" in self.o.nomes else ["pelvis", "peito"])
        y, y0 = M["peito"][:, :3, 1], self.M0["peito"][:3, 1]
        a = (deg(np.arctan2(y[:, 2], -y[:, 1])) - deg(np.arctan2(y0[2], -y0[1]))) * quanto        # + = o peito aponta para cima
        for b, f in zip(("pescoco_1", "pescoco_2", "cabeca"), partes):
            self.soma(b, x=a * f, z=deg(np.arctan2(y[:, 0], -y[:, 1])) * f * guinada)
        if alto:
            z = self.ponta("cabeca", self.mundo(["pescoco_1", "pescoco_2", "cabeca"], M))[:, 2]
            d = (z - z.mean()) * alto
            L = 330.                                                  # do pé do pescoço à testa, mais ou menos
            c = deg(d / L)
            self.soma("pescoco_1", x=c)
            self.soma("cabeca", x=-c)
        return self

    # ---- patas ------------------------------------------------------------
    def pata(self, qual, P, dedos, guinada=0., refe=None, peso=None, limites=None, alisar=4):
        """Pernas por cinemática inversa: leva a cabeça de `dedos_*` a P (n, 3) e deixa os dedos com a inclinação `dedos` (n,) no mundo.
        `refe` (n, 4 ou 3): giros preferidos; o resto fica perto deles. `alisar`: voltas em que cada junta procura também a média dos quadros vizinhos. Devolve o erro em mm (n,)."""
        parte, s = qual.split("_")
        K = [b + "_" + s for b in CADEIA[parte]]
        C, f = K[:-1], K[-1]
        k, n = len(C), self.n
        M = self.mundo()
        lim = np.repeat(np.array(limites if limites is not None else self.limites(parte), float)[None], n, 0)
        if parte == "mao":                                            # o carpo só dobra para a frente com peso em cima: no ar fica direito ou fecha
            lim[:, 3, 0] = lim[:, 3, 0] * (1 - suave(36, 90, P[:, 2])) - 8 * suave(36, 90, P[:, 2])
        w = np.array(peso if peso is not None else ([1.6, 1., 1., .55] if parte == "mao" else [1., 1., 1.])) * .05
        ref = np.broadcast_to(np.zeros(k) if refe is None else refe, (n, k))
        iz = 1 if parte == "mao" else 0                              # quem abre para o lado: o úmero ou o fêmur
        gz = [self.g.get(b, np.zeros((n, 3))).copy() for b in C]

        def frente(x):
            for i, b in enumerate(C):
                self.g[b] = np.c_[x[:, i], gz[i][:, 1:]]
            self.g[C[iz]][:, 2] += x[:, k]
            m = self.mundo(C, M)
            return (m[C[-1]] @ self.rel[f])[:, :3, 3], m

        def res(x, viz, forte=1.):
            p, _ = frente(x)
            r = [(p - P) * 2., (x[:, :k] - ref) * w, (((x - np.c_[ref, np.zeros(n)])[:, 1:3]).sum(1) * (.10 if parte == "mao" else .08))[:, None], x[:, k:] * .02, np.maximum(np.abs(x[:, k:] + gz[iz][:, 2:]) - 42, 0) * .6]
            if viz is not None:
                r.append((x - viz) * np.r_[np.full(k, .35), .2] * forte)
            r.append((np.maximum(lim[..., 0] - x[:, :k], 0) + np.maximum(x[:, :k] - lim[..., 1], 0)) * .6)
            return np.concatenate(r, 1)
        x, viz = np.c_[ref, np.zeros(n)].astype(float), None
        for volta in range(alisar + 1):
            forte = 1. if volta < alisar else .2                   # a última volta volta a pôr a pata no sítio
            for _ in range(40 if viz is None else 12):
                r0 = res(x, viz, forte)
                J = np.stack([(res(x + np.eye(k + 1)[i] * .01, viz, forte) - r0) / .01 for i in range(k + 1)], 2)
                d = np.linalg.solve(np.einsum("nri,nrj->nij", J, J) + np.eye(k + 1) * 1e-5, np.einsum("nri,nr->ni", J, r0)[..., None])[..., 0]
                d *= np.minimum(1, 12 / np.abs(d).max(1).clip(1e-9))[:, None]
                x = x - d
                if np.abs(d).max() < 1e-4:
                    break
            viz = alisa(x, 1.1, self.ciclo)
        p, m = frente(x)
        alvo = giro(np.stack([np.broadcast_to(np.asarray(dedos, float), n), np.zeros(n), np.broadcast_to(np.asarray(guinada, float), n)], 1)) @ self.M0[f][:3, :3]
        pai = (m[C[-1]] @ self.rel[f])[:, :3, :3]
        self.R[f] = np.einsum("nji,njk->nik", pai, alvo)
        self.info[qual] = dict(P=P, dedos=np.asarray(dedos), x=x, erro=np.linalg.norm(p - P, axis=1))
        return self.info[qual]["erro"]

    def dobra_no_ar(self, qual, P, giros=(0, 14, -38, 62)):
        """Giros preferidos da mão que voa encolhida: cotovelo fechado e carpo dobrado para trás. Zero no chão e com o braço esticado. O pé não precisa."""
        parte, s = qual.split("_")
        if parte == "pe":
            return None
        b = "escapula_" + s
        d = np.linalg.norm(P - self.mundo()[b][:, :3, 3], axis=1) / np.linalg.norm(self.o.cab["dedos_mao_" + s] - self.o.cab[b])
        k = suave(36, 170, P[:, 2]) * (1 - suave(.55, 1.02, d))
        return k[:, None] * np.array(giros, float)

    def limites(self, parte):
        """Giros em X permitidos a cada junta, dos ângulos de dentro da família; joelho e jarrete param em 152, onde a coxa começa a enrugar."""
        a0 = PO.Pose(self.o).angulos("E")
        if parte == "mao":
            return [(-34, 34), (a0["ombro"] - 160, a0["ombro"] - 60), (40 - a0["cotovelo"], 163 - a0["cotovelo"]), (a0["carpo"] - 195, a0["carpo"] - 35)]
        return [(-80, 80), (a0["joelho"] - 152, a0["joelho"] - 45), (40 - a0["jarrete"], 152 - a0["jarrete"])]

    def angulos(self, M=None):
        """{junta_lado: ângulo de dentro (n,)}"""
        M = M or self.mundo()
        p = {b: M[b][:, :3, 3] for b in self.o.nomes}

        def a(u, c, v):
            u, v = u - c, v - c
            return deg(np.arccos(np.clip((u * v).sum(1) / np.linalg.norm(u, axis=1) / np.linalg.norm(v, axis=1), -1, 1)))
        out = {}
        for s in "ED":
            c = {b: p.get(b + "_" + s) for b in ("escapula", "umero", "radio", "mao", "dedos_mao", "femur", "tibia", "metatarso", "dedos_pe")}
            out |= {"ombro_" + s: a(c["escapula"], c["umero"], c["radio"]), "cotovelo_" + s: a(c["umero"], c["radio"], c["mao"]), "carpo_" + s: a(c["radio"], c["mao"], c["dedos_mao"]),
                    "joelho_" + s: a(c["femur"], c["tibia"], c["metatarso"]), "jarrete_" + s: a(c["tibia"], c["metatarso"], c["dedos_pe"])}
        return out


# ---------------------------------------------------------------- 4. a pata no chão
class Sola:
    """Onde a pata toca o chão conforme os dedos inclinam, medido na malha: rola na ponta dos dedos (graus > 0) ou na almofada (< 0)."""

    def __init__(self, oss, V, W, qual, folga=0.):
        parte, s = qual.split("_")
        f = f"dedos_{parte}_{s}"
        c = oss.cab[f]
        q = W[:, oss.i[f]] > .5
        self.L = (V[q] - c)[:, 1:] - [0, folga]                       # y e z em volta da cabeça dos dedos
        self.a = np.arange(-40, 111.)
        r = rad(self.a)
        Y = self.L[:, :1] * np.cos(r) - self.L[:, 1:] * np.sin(r)
        Z = self.L[:, :1] * np.sin(r) + self.L[:, 1:] * np.cos(r)
        self.z = -Z.min(0)
        i0 = 40
        ponta, calc = Z[:, i0 + 35].argmin(), Z[:, i0 - 20].argmin()
        self.y = np.where(self.a >= 0, Y[ponta, i0] - Y[ponta], Y[calc, i0] - Y[calc])

    def __call__(self, graus):
        return np.interp(graus, self.a, self.y), np.interp(graus, self.a, self.z)


def passos(n, sola, apoios, voos=(), vel=0., ciclo=False):
    """Caminho de uma pata. apoios: [dict(de, ate, em=(x, y), sai=graus com que descola, desde=quadro em que começa a rolar, entra=graus com que pousa, guinada)], por ordem;
    `em` é onde a cabeça dos dedos fica com a pata de chapa (no meio do apoio, se `vel` mm por quadro a leva para trás).
    voos: pontos no ar [(quadro, (x, y, z), graus)]. `vel` = mm por quadro que o chão recua. Devolve (P (n, 3), graus (n,), no chão (n,))."""
    q = np.arange(1, n + 1.)
    per = n - 1
    if ciclo:
        ap = [dict(a, de=a["de"] + k * per, ate=a["ate"] + k * per, desde=a.get("desde", a["ate"]) + k * per) for k in (-1, 0, 1) for a in apoios]
        ar = [(v[0] + k * per, *v[1:]) for k in (-1, 0, 1) for v in voos]
    else:
        ap, ar = [dict(a, desde=a.get("desde", a["ate"])) for a in apoios], list(voos)

    def chao(a, t):
        g = np.full_like(t, 0.)
        if a.get("sai"):
            u = np.clip((t - a["desde"]) / max(a["ate"] - a["desde"], 1e-6), 0, None)
            g = a["sai"] * u ** 1.6
        if a.get("entra"):
            g = g + a["entra"] * np.clip(1 - (t - a["de"]) / a.get("assenta", 1.5), 0, 1) ** 2
        dy, z = sola(g)
        x0, y0 = a["em"]
        return np.stack([np.full_like(t, x0), y0 + vel * (t - (a["de"] + a["ate"]) / 2) + dy, z], -1), g

    P, G, T = np.zeros((n, 3)), np.zeros(n), np.zeros(n, bool)
    for a in ap:
        i = (q >= a["de"] - 1e-6) & (q <= a["ate"] + 1e-6)
        P[i], G[i] = chao(a, q[i])
        T |= i
    for a, b in zip(ap[:-1], ap[1:]):
        i = (q > a["ate"] + 1e-6) & (q < b["de"] - 1e-6)
        if not i.any():
            continue
        e = 1e-3
        meio = [v for v in ar if a["ate"] < v[0] < b["de"]]
        K = np.array([a["ate"], *[v[0] for v in meio], b["de"]], float)
        pa, ga = chao(a, np.array([a["ate"] - e, a["ate"]]))
        pb, gb = chao(b, np.array([b["de"], b["de"] + e]))
        V = np.array([[*pa[1], ga[1]], *[[*v[1], v[2]] for v in meio], [*pb[0], gb[0]]])
        D = np.gradient(V, K, axis=0) if len(K) > 2 else np.zeros_like(V)
        for j in range(1, len(K) - 1):                              # nos extremos do voo a curva passa a direito
            for c in range(4):
                if (V[j, c] - V[j - 1, c]) * (V[j + 1, c] - V[j, c]) <= 0:
                    D[j, c] = 0
        sobe = a.get("sobe", 0.)
        D[0] = [0, vel if a.get("solta") is None else a["solta"], sobe, (ga[1] - ga[0]) / e * a.get("leva", 1.)]
        D[-1] = [0, vel, b.get("cai", -abs(b.get("desce", 6.))), 0]
        X = CubicHermiteSpline(K, V, D)(q[i])
        P[i], G[i] = X[:, :3], X[:, 3]
        P[i, 2] = np.maximum(P[i, 2], sola(G[i])[1] + 1.)
    return P, G, T


# ---------------------------------------------------------------- 5. cauda e orelhas com atraso
def arrastar(a, ossos, hz, amort=.45, quanto=1., limite=28., alavanca=120., so_x=False, voltas=6, solto=0.):
    """O que é mole chega tarde: cada osso da corrente é uma mola que o giro e o arranque do pai puxam. Soma o atraso aos giros que o osso já tem.
    `hz`: um valor por osso, da raiz à ponta, cada vez mais lento. Nas ações únicas começa parado; `solto` = quadros do fim em que o atraso morre em zero."""
    n, sub = a.n, 10
    for b, f in zip(ossos, hz):
        M = a.mundo()
        p = a.o.pai[b]
        R = M[p][:, :3, :3] @ a.rel[b][:3, :3]                      # o pai com o osso parado
        c = M[b][:, :3, 3]
        per = n - 1

        def deriva(v):
            if a.ciclo:
                v = v[:-1]
                return np.concatenate([d := (np.roll(v, -1, 0) - np.roll(v, 1, 0)) * FPS / 2, d[:1]])
            return np.gradient(np.concatenate([v[:1], v, v[-1:]]), axis=0)[1:-1] * FPS
        w = np.zeros((n, 3))                                         # velocidade de giro do pai, no mundo
        ant, dep = np.roll(R[:-1], 1, 0) if a.ciclo else np.concatenate([R[:1], R[:-1]]), np.roll(R[:-1], -1, 0) if a.ciclo else np.concatenate([R[1:], R[-1:]])
        r0 = R[:-1] if a.ciclo else R
        d = np.einsum("nij,nkj->nik", dep, ant)
        ww = np.stack([d[:, 2, 1] - d[:, 1, 2], d[:, 0, 2] - d[:, 2, 0], d[:, 1, 0] - d[:, 0, 1]], 1) / 2 * FPS / 2
        w[:len(ww)] = ww
        if a.ciclo:
            w[-1] = w[0]
        acc, alfa = deriva(deriva(c)) / 1000, deriva(w)
        u = M[b][:, :3, 1]
        # binário no mundo: o giro do pai fica para trás e o arranque puxa a ponta ao contrário
        tq = -alfa - np.cross(u, acc) / (alavanca / 1000) * .6
        L = np.einsum("nji,nj->ni", R, tq)[:, [0, 2]] * quanto
        om = 2 * np.pi * f
        x, v, out = np.zeros(2), np.zeros(2), np.zeros((n, 2))
        for volta in range(voltas if a.ciclo else 1):
            for i in range(n):
                out[i] = x
                j = (i + 1) % per if a.ciclo else min(i + 1, n - 1)
                if a.ciclo and i == n - 1:
                    break
                for s in range(sub):
                    k = s / sub
                    F = L[i] * (1 - k) + L[j] * k
                    v = v + (F - om * om * x - 2 * amort * om * v) / FPS / sub
                    x = x + v / FPS / sub
        if a.ciclo:
            out[-1] = out[0]
        out = deg(out)
        out = limite * np.tanh(out / limite)
        if solto:
            out *= (1 - suave(n - solto, n - 1, np.arange(1, n + 1)))[:, None]
        a.soma(b, x=out[:, 0], z=0 if so_x else out[:, 1])
    return a


def alisar_giros(a, ossos, de, ate, s=1.3, borda=3):
    """Média gaussiana dos giros locais entre os quadros `de` e `ate`, a entrar e a sair em `borda` quadros."""
    from scipy.spatial.transform import Rotation, Slerp
    f = suave(de - borda, de, a.q) * (1 - suave(ate, ate + borda, a.q))
    for b in ossos:
        R = a.local(b)
        q = alisa(quat(R), s, False)
        q /= np.linalg.norm(q, axis=1, keepdims=True)
        S = Rotation.from_quat(q).as_matrix()
        a.R[b] = np.stack([Slerp([0, 1], Rotation.from_matrix(np.stack([R[i], S[i]])))(f[i]).as_matrix() for i in range(a.n)])
    return a


def assentar(a, V, W, partes, alvo=-10., desde=1, eixo=2, sinal=0, ate=9999, passa=60., suaviza=1.2):
    """Cair sem furar o chão: para cada parte (ossos que se medem, osso que gira), gira o osso no `eixo` local, quadro a quadro, o mínimo para que nada desça de `alvo` mm;
    a correção é alisada no tempo. `sinal` 1 ou -1: só gira para esse lado. Com osso None levanta o bicho inteiro."""
    from scipy.ndimage import maximum_filter1d
    for medir_, roda in partes:
        idx = np.where(W[:, [a.o.i[b] for b in medir_]].sum(1) > .5)[0]
        falta = lambda: np.maximum(alvo - pele(a, V, W, idx)[..., 2].min(1), 0) * ((a.q >= desde) & (a.q <= ate))  # noqa: E731
        if roda is None:
            d = maximum_filter1d(falta(), 3)
            a.empurra("pelvis", z=np.maximum(d, alisa(d[:, None], suaviza, False)[:, 0]) if d.max() > 0 else 0)
            continue
        R0 = a.local(roda).copy()

        def poe(c):
            g = np.zeros((a.n, 3))
            g[:, eixo] = c
            a.R[roda] = R0 @ giro(g)
        grelha = sorted((p for p in np.arange(-passa, passa + .1, 1.5) if p * sinal >= 0), key=abs)
        c, melhor, feito = np.zeros(a.n), np.full(a.n, 1e9), np.zeros(a.n, bool)
        for p in grelha:
            poe(np.full(a.n, p))
            f = falta()
            q = ~feito & (f < melhor - .5)
            c[q], melhor[q] = p, f[q]
            feito |= f < 1
            if feito.all():
                break
        e = maximum_filter1d(np.abs(c), 3) * sinal if sinal else c
        c = alisa(e[:, None], suaviza, False)[:, 0]
        poe(c)
    return a


# ---------------------------------------------------------------- 6. o ficheiro .glb
class Glb:
    """Lê malha, pesos e ossos de um .glb do estúdio e mete-lhe ações sem tocar num só byte do que lá está."""
    TIPO = {5120: "i1", 5121: "u1", 5122: "i2", 5123: "u2", 5125: "u4", 5126: "f4"}
    N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}

    def __init__(self, f):
        d = pathlib.Path(f).read_bytes()
        k = struct.unpack("<I", d[12:16])[0]
        self.j, self.bin = json.loads(d[20:20 + k]), d[28 + k:28 + k + struct.unpack("<I", d[20 + k:24 + k])[0]]
        an = self.j.pop("animations", None)
        if an:                                                       # já tinha ações postas por aqui: voltam a sair, porque ficam sempre no fim do bloco
            na = min(x[c] for a in an for x in a["samplers"] for c in ("input", "output"))
            nv = min(a["bufferView"] for a in self.j["accessors"][na:])
            self.bin = self.bin[:self.j["bufferViews"][nv]["byteOffset"]]
            del self.j["accessors"][na:], self.j["bufferViews"][nv:]
            self.j["buffers"][0]["byteLength"] = len(self.bin)

    def ler(self, i):
        a = self.j["accessors"][i]
        v = self.j["bufferViews"][a["bufferView"]]
        t, n = self.TIPO[a["componentType"]], self.N[a["type"]]
        x = np.frombuffer(self.bin, "<" + t, a["count"] * n, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, n)
        return x / {"u1": 255., "u2": 65535.}.get(t, 1.) if a.get("normalized") else x

    def malha(self, oss):
        """V em mm nos eixos do estúdio, F, W (vértice x osso de `oss`)."""
        p = self.j["meshes"][0]["primitives"][0]
        x = self.ler(p["attributes"]["POSITION"]).astype(float) * 1000
        V = np.c_[x[:, 0], -x[:, 2], x[:, 1]]
        J, w = self.ler(p["attributes"]["JOINTS_0"]).astype(int), self.ler(p["attributes"]["WEIGHTS_0"]).astype(float)
        nomes = [self.j["nodes"][i]["name"] for i in self.j["skins"][0]["joints"]]
        W = np.zeros((len(V), len(oss.nomes)))
        for c in range(4):
            np.add.at(W, (np.arange(len(V)), np.array([oss.i[b] for b in nomes])[J[:, c]]), w[:, c])
        return V, self.ler(p["indices"]).reshape(-1, 3).astype(int), W / W.sum(1, keepdims=True)

    def com_acoes(self, acoes, saida):
        """Escreve o mesmo .glb com as ações no fim do bloco binário. Giro em todos os ossos; posição só onde algum quadro a tem."""
        j, B = json.loads(json.dumps(self.j)), bytearray(self.bin)
        no = {x["name"]: i for i, x in enumerate(j["nodes"])}
        com_t = [b for b in acoes[0].o.nomes if any(b in a.t and np.abs(a.t[b]).max() > 1e-6 for a in acoes)]
        tempos = {}

        def junta(x, tipo, limites=False):
            x = np.ascontiguousarray(x, "<f4")
            while len(B) % 4:
                B.append(0)
            j["bufferViews"].append(dict(buffer=0, byteOffset=len(B), byteLength=x.nbytes))
            B.extend(x.tobytes())
            a = dict(bufferView=len(j["bufferViews"]) - 1, componentType=5126, count=len(x), type=tipo)
            if limites:
                a |= dict(min=[float(x.min())], max=[float(x.max())])
            j["accessors"].append(a)
            return len(j["accessors"]) - 1
        j["animations"] = []
        for a in acoes:
            if a.n not in tempos:
                tempos[a.n] = junta(np.arange(a.n) / FPS, "SCALAR", True)
            an = dict(name=a.nome, samplers=[], channels=[])
            for b, (t, R) in a.base().items():
                nd = j["nodes"][no[b]]
                q0 = np.array(nd.get("rotation", [0, 0, 0, 1]), float)
                from scipy.spatial.transform import Rotation
                r0 = Rotation.from_quat(q0)
                q = quat((r0 * Rotation.from_matrix(R)).as_matrix())
                if a.ciclo:
                    q[-1] = q[0] if q[0] @ q[-1] > 0 else -q[0]
                if (np.ptp(q, 0) < 1e-6).all():
                    ti, q = tempos.setdefault(1, junta(np.zeros(1), "SCALAR", True)) if 1 not in tempos else tempos[1], q[:1]
                else:
                    ti = tempos[a.n]
                an["samplers"].append(dict(input=ti, output=junta(q, "VEC4"), interpolation="LINEAR"))
                an["channels"].append(dict(sampler=len(an["samplers"]) - 1, target=dict(node=no[b], path="rotation")))
                if b in com_t:
                    p = np.array(nd.get("translation", [0, 0, 0]), float) + r0.apply(t / 1000)
                    if a.ciclo:
                        p[-1] = p[0]
                    an["samplers"].append(dict(input=tempos[a.n], output=junta(p, "VEC3"), interpolation="LINEAR"))
                    an["channels"].append(dict(sampler=len(an["samplers"]) - 1, target=dict(node=no[b], path="translation")))
            j["animations"].append(an)
        while len(B) % 4:
            B.append(0)
        j["buffers"][0]["byteLength"] = len(B)
        J = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
        J += b" " * (-len(J) % 4)
        pathlib.Path(saida).write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(J) + len(B)) + struct.pack("<II", len(J), 0x4E4F534A) + J + struct.pack("<II", len(B), 0x004E4942) + bytes(B))


def acoes_no_blender(arm, acoes):
    """As mesmas ações como `Action` do Blender, para o .fbx."""
    import bpy
    arm.animation_data_create()
    for a in acoes:
        ac = bpy.data.actions.new(a.nome)
        ac.use_fake_user = True
        arm.animation_data.action = ac
        for b, (t, R) in a.base().items():
            pb = arm.pose.bones[b]
            pb.rotation_mode = "QUATERNION"
            q = quat(R)[:, [3, 0, 1, 2]]
            for i in range(a.n):
                pb.rotation_quaternion, pb.location = q[i], t[i] / 1000
                pb.keyframe_insert("rotation_quaternion", frame=i + 1)
                pb.keyframe_insert("location", frame=i + 1)
        for c in ac.layers[0].strips[0].channelbags[0].fcurves:
            for k in c.keyframe_points:
                k.interpolation = "LINEAR"
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.matrix_basis.identity()


# ---------------------------------------------------------------- 7. medidas
def pele(a, V, W, quais=None):
    """Malha em todos os quadros (n, v, 3)."""
    M = a.mundo()
    q = np.arange(len(V)) if quais is None else quais
    H, out = np.c_[V[q], np.ones(len(q))], np.zeros((a.n, len(q), 3))
    for b, i in a.o.i.items():
        s = W[q, i] > 0
        if s.any():
            out[:, s] += W[q][s, i][None, :, None] * np.einsum("nij,vj->nvi", (M[b] @ np.linalg.inv(a.M0[b]))[:, :3], H[s])
    return out


def medir(a, V, W, chao, vel=0.):
    """O que reprova uma ação, em mm e graus. `chao`: {pata: (n,) no chão}."""
    M = a.mundo()
    r = {}
    for p in PATAS:
        parte, s = p.split("_")
        q = np.where(W[:, a.o.i[f"dedos_{parte}_{s}"]] > .5)[0]
        X = pele(a, V, W, q)
        T = chao[p]
        z = X[..., 2].min(1)
        g = 0.
        for i in np.where(T[:-1] & T[1:])[0]:                        # os vértices que tocam nos dois quadros não podem correr no chão
            c = (X[i, :, 2] < 4) & (X[i + 1, :, 2] < 4)
            if c.any():
                g = max(g, np.median(np.linalg.norm((X[i + 1, c] - X[i, c])[:, :2] - [0, vel], axis=1)))
        r[p] = dict(patina=round(float(g), 1), fura=round(float(z.min()), 1), quadro=int(z.argmin()) + 1, paira=round(float(z[T].max()), 1) if T.any() else None, erro=round(float(a.info[p]["erro"].max()), 1) if p in a.info else None)
    r["angulos"] = {k: (round(float(v.min())), round(float(v.max()))) for k, v in a.angulos(M).items()}
    J = np.stack([M[b][:, :3, 3] for b in a.o.nomes] + [a.ponta(b, M) for b in ("cabeca", "cauda_3")], 1)
    d = np.linalg.norm(np.diff(J, axis=0), axis=2)
    k = np.unravel_index(d.argmax(), d.shape)
    nm = a.o.nomes + ["nariz", "ponta da cauda"]
    r["passo"] = (nm[k[1]], int(k[0]) + 1, round(float(d.max())))
    dd = np.linalg.norm(np.diff(np.concatenate([J, J[1:3]]) if a.ciclo else J, 2, axis=0), axis=2)
    k = np.unravel_index(dd.argmax(), dd.shape)
    r["tranco"] = (nm[k[1]], int(k[0]) + 2, round(float(dd.max())))
    gg = {b: deg(np.arccos(np.clip((np.einsum("nij,nij->n", a.local(b)[1:], a.local(b)[:-1]) - 1) / 2, -1, 1))) for b in a.o.nomes}
    r["giro"] = [(b, int(gg[b].argmax()) + 1, round(float(gg[b].max()))) for b in sorted(gg, key=lambda b: -gg[b].max())[:5]]
    B = a.base()
    r["emenda"] = round(float(max(np.abs(x[1][0] - x[1][-1]).max() for x in B.values())), 5)
    X = pele(a, V, W)
    r["cruza"] = cruzar(a, V, W)
    r["mais_baixo"] = (round(float(X[..., 2].min()), 1), int(X[..., 2].min(1).argmin()) + 1)
    return r


def _seg(a, b, c, d):
    """Distância entre os segmentos ab e cd, em lote (n, 3)."""
    u, v, w = b - a, d - c, a - c
    A_, B_, C_, D_, E_ = (u * u).sum(-1), (u * v).sum(-1), (v * v).sum(-1), (u * w).sum(-1), (v * w).sum(-1)
    m = np.full(A_.shape, 1e9)
    den = A_ * C_ - B_ * B_
    s = np.clip(np.where(den > 1e-6, (B_ * E_ - C_ * D_) / np.maximum(den, 1e-6), 0), 0, 1)
    t = np.clip((B_ * s + E_) / C_, 0, 1)
    s = np.clip((B_ * t - D_) / A_, 0, 1)
    return np.minimum(m, np.linalg.norm(w + s[..., None] * u - t[..., None] * v, axis=-1))


def cruzar(a, V, W, limite=0.):
    """Pernas entre si, cauda com pernas, focinho com mãos: folga em mm entre as peças, cada osso como um cilindro com a grossura medida na malha parada.
    Devolve [(peça, peça, folga, quadro)] do que fica abaixo de `limite`."""
    M = a.mundo()
    L = {f"{p}": [b + "_" + p[-1] for b in (["radio", "mao", "dedos_mao"] if p[0] == "m" else ["tibia", "metatarso", "dedos_pe"])] for p in PATAS} | dict(cauda=["cauda_1", "cauda_2", "cauda_3"], cabeca=["cabeca"])
    gr, pt = {}, {}
    for b in {x for v in L.values() for x in v}:
        q = W[:, a.o.i[b]] > .6
        u = (a.o.pta[b] - a.o.cab[b]) / np.linalg.norm(a.o.pta[b] - a.o.cab[b])
        d = V[q] - a.o.cab[b]
        gr[b] = float(np.median(np.linalg.norm(d - (d @ u)[:, None] * u, axis=1)))
        pt[b] = (M[b][:, :3, 3], a.ponta(b, M))
    out, K = [], list(L)
    for i, x in enumerate(K):
        for y in K[i + 1:]:
            f = np.min([_seg(*pt[b], *pt[c]) - gr[b] - gr[c] for b in L[x] for c in L[y]], 0)
            if f.min() < limite:
                out.append((x, y, round(float(f.min())), int(f.argmin()) + 1, [int(k) + 1 for k in np.where(f < limite)[0]]))
    return out


def contorno(X, F, az, el=42., mm=11., janela=2600.):
    """Silhueta (imagem de zeros e uns) da malha X (v, 3) vista do azimute `az` (0 = frente, 90 = da esquerda dele), a `mm` por píxel."""
    from PIL import Image, ImageDraw
    a, e, k = rad(az), rad(el), 3
    d = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])
    r = np.array([np.cos(a), np.sin(a), 0])
    P = np.c_[X @ r, -(X @ np.cross(d, r))] / mm * k + janela / mm * k / 2
    im = Image.new("L", (int(janela / mm * k),) * 2)
    ds = ImageDraw.Draw(im)
    for f in F:
        ds.polygon([tuple(P[i]) for i in f], fill=255)
    return np.asarray(im.resize((int(janela / mm),) * 2, Image.BOX)) > 127


def muda_contorno(X, F, q0, az, **k):
    """Por quadro, % da silhueta que muda contra o quadro `q0` (o que entra mais o que sai, sobre a área dele): a mesma conta das pessoas."""
    A = contorno(X[q0 - 1], F, az, **k)
    return np.array([(A ^ contorno(x, F, az, **k)).sum() / A.sum() * 100 for x in X])
