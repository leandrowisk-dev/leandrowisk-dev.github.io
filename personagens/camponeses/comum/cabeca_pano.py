"""Panos justos na cabeça com barra dobrada (lenço de nó na nuca, touca) e gola com fundo: a borda de dentro já nasce
encostada no pescoço, com os pesos da pele, e a pele escondida recua. Medidas em metros."""
from __future__ import annotations

import math

import numpy as np

from . import corpo as C, malha as M, roupa as R
from .malha import liso, unit


def justo(c, borda, volume, sup, cor, tris, barra=.012, esp=.003, n_barra=30, folga=.005, passo_liso=26, dobras=1, nome="touca", peso=None, frente=None):
    """Pano justo do alto da cabeça até a altura `borda(V)`, com barra de `barra` virada por fora. `volume(V)`: cabelo preso.
    Devolve (baixa, barra, alta, campo)."""
    campo = lambda V: V[:, 2] - borda(V)  # noqa: E731
    a = c.alta
    dom = a.W[:, [c.i("Head"), c.i("Neck")]].sum(1)
    dentro = lambda V: np.where(dom > .02, 1., -1.) if len(V) == len(dom) else np.ones(len(V))  # noqa: E731
    alta = R.casca_pano(c, dentro, lambda V: folga + volume(V), sup, cor, voltas=passo_liso, subdiv=1, campo=campo, nome=nome, folga_min=folga * .8)
    alta = C._componente_maior(alta)
    b = liso(.03, .0, np.clip(campo(alta.V), 0, None))
    baixa = M.reduzir(alta, tris, (.3 + .4 * b) if peso is None else peso(alta.V, b), uv=False)
    n = baixa.normais(1)[np.maximum(baixa.F, 0)][:, :3].mean(1)
    ce = baixa.centros()
    baixa = M.desdobrar(baixa, M.maioria(baixa, (ce[:, 1] > np.median(ce[:, 1])) & (n[:, 1] > -.2), 3) if frente is None else frente(baixa))
    bv = alta.bvh()
    ct = max(M.contornos(alta), key=len)
    Q = M.reamostrar(alta.V[ct], n=n_barra)
    for _ in range(2):
        Q = .5 * Q + .25 * (np.roll(Q, 1, 0) + np.roll(Q, -1, 0))
    N = np.array([M.perto(bv, q)[1] for q in Q])
    lado = unit(np.cross(unit(N), unit(np.roll(Q, -1, 0) - np.roll(Q, 1, 0))))
    if np.median(campo(Q + lado * .006) - campo(Q - lado * .006)) < 0:
        lado = -lado

    def linha(d, h):
        P_ = []
        for q, l_ in zip(Q, lado):
            p, nn, _ = M.perto(bv, q + l_ * max(d, 0))
            P_.append(p + nn * h + (l_ * d if d < 0 else 0))
        return np.array(P_)
    niveis = [(.006, -.0045, .40), (-.0010, -.0030, .62), (-.0018, .0010, .95), (.0010, esp, 1.12)]
    for k in range(1, dobras + 1):
        z = barra * k / dobras
        niveis += [(z - .0022, esp * (1.05 - .18 * (k - 1)) + .0004, 1.04), (z, .0012 if k == dobras else esp * .55, .62)]
        if k < dobras:
            niveis += [(z + .0016, esp * .92, 1.06)]
    P_ = np.array([linha(d, h) for d, h, _ in niveis])
    cc = np.array([x[2] for x in niveis])[:, None, None] * np.ones((len(niveis), len(Q), 1)) * cor
    g = M.grade(P_, sup, np.clip(cc, 0, 1), fechada=True, nome=nome + "_barra")
    nn = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
    k = np.arange(len(g.F)) >= 3 * len(Q)
    if (nn[k] * N[np.arange(len(g.F)) % len(Q)][k]).sum() < 0:
        g.inverter()
    for m in (alta, baixa, g):
        m.W = C.pesos_da_pele(c, m.V, 16)
    return baixa, g, alta, campo


# ==========================================================================
# Gola com fundo
# ==========================================================================
class Gola:
    """Tira em pé no pescoço cujo avesso desce `fundo` e entra até a pele. z_frente, z_tras: base da tira; altura: da
    base ao lábio. `recuar(V)`: leva a pele escondida `recuo` para dentro (use em `corpo.cabeca(ajuste=...)`)."""

    def __init__(self, c, z_frente, z_tras, altura, folga, esp, cy, fundo=.045, recuo=.006, colunas=24, lado=0.):
        self.c, self.cy, self.alt, self.fg, self.esp, self.fundo, self.rec = c, cy, altura, folga, esp, fundo, recuo
        self.zf, self.zt, self.lado = z_frente, z_tras, lado
        self.th = np.linspace(0, 2 * np.pi, colunas, endpoint=False) + np.pi / colunas
        self.b = c.parte("tudo")

    def base(self, th):
        """Altura da base da tira no ângulo th: frente baixa, nuca alta; `lado` sobe ou desce só os lados."""
        return self.zf + (self.zt - self.zf) * liso(0, 1, .5 - .5 * np.cos(th)) + self.lado * np.sin(th) ** 2

    def _pele(self, z, teto=.115):
        r = np.array([M.mais_longe(self.b, (0, self.cy, zz), (math.sin(a), -math.cos(a), 0), .16) for a, zz in zip(self.th, z)])
        r = np.where(np.isfinite(r) & (r < teto), r, np.nan)
        ok = np.isfinite(r)
        return np.interp(self.th, self.th[ok], r[ok], period=2 * np.pi)

    def raio(self, torto=.0012):
        """(pele no lábio, raio da tira) por coluna."""
        zb = self.base(self.th)
        labio = self._pele(zb + self.alt)
        r0 = C.raio_convexo(self.th, np.minimum(self._pele(zb + self.alt * .5), labio * 1.12)) + self.fg
        return labio, np.maximum(r0, labio + self.fg) + torto * np.sin(3 * self.th + 1)

    def decote(self, V, sobe=.0, entra=.005):
        """Campo do decote da peça de baixo (> 0 fica): abaixo da base da tira, ou por fora dela. Assim o pano chega à tira também
        em cima do trapézio, onde o ombro é quase deitado, e não sobra pele entre os dois."""
        th, r = np.arctan2(V[:, 0], -(V[:, 1] - self.cy)), np.hypot(V[:, 0], V[:, 1] - self.cy)
        if not hasattr(self, "_r0"):
            self._r0 = self.raio()[1]
        rg = np.interp(th, self.th, self._r0, period=2 * np.pi)
        por_fora = np.minimum(r - rg - entra, self.base(th) + .013 * np.sin(th) ** 2 + .003 - V[:, 2])      # só em cima do ombro: o queixo não conta
        return np.maximum(self.base(th) + sobe - V[:, 2], por_fora)

    def malha(self, sup, cor, desce=.026, leve=False, nome="gola", torto=.0012):
        th, zb = self.th, self.base(self.th)
        labio, r0 = self.raio(torto)
        e = self.esp
        niveis = [(-desce, r0 - .001, .72), (0, r0 + e, .92), (self.alt - .003, r0 + e * 1.3, 1.05), (self.alt, r0 + e * .5, 1.12), (self.alt - .002, r0 - e * .7, .86), (self.alt * .35, r0 - e, .58)]
        if leve:
            niveis = [niveis[i] for i in (0, 2, 3, 5)]
        # o fundo: desce e entra na pele
        for f, k, tom in ((.45, .55, .40), (1., 1., .30)) if not leve else ((.8, 1., .34),):
            z = zb + self.alt - self.fundo * f
            rp = self._pele(z)
            r = np.minimum(r0 - e, (r0 - e) * (1 - k) + (np.minimum(rp, labio * 1.15) - .0035 - self.rec * (1 if f < 1 else .6)) * k)
            niveis.append((self.alt - self.fundo * f, r, tom))
        P_ = np.array([np.c_[np.sin(th) * r, self.cy - np.cos(th) * r, zb + dz] for dz, r, _ in niveis])
        cc = np.array([x[2] for x in niveis])[:, None, None] * np.ones((len(niveis), len(th), 1)) * cor
        g = M.grade(P_, sup, np.clip(cc, 0, 1), fechada=True, nome=nome)
        n = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
        fora = np.arange(len(g.F)) < len(th)
        if (n[fora] * unit(g.centros()[fora] - np.array([0, self.cy, 0])) * [1, 1, 0]).sum() < 0:
            g.inverter()
        W = C.pesos_da_pele(self.c, g.V, 24)
        g.W = W
        k = len(th)
        g.W[-k:] = C.pesos_da_pele(self.c, g.V[-k:], 3)       # o fundo anda com a pele que toca
        g.angulo = 75.
        return g

    def labio_z(self, V):
        return self.base(np.arctan2(V[:, 0], -(V[:, 1] - self.cy))) + self.alt

    def recuar(self, V):
        """A pele abaixo do lábio entra `recuo`, em rampa de 14 mm; acima não muda."""
        q = np.c_[V[:, 0], V[:, 1] - self.cy, 0 * V[:, 0]]
        r = np.linalg.norm(q, axis=1)
        k = liso(.003, -.011, V[:, 2] - self.labio_z(V)) * (r < .13)
        return V - unit(q) * (self.rec * k)[:, None]


# ==========================================================================
# Manga inteira enrolada no alto do braço
# ==========================================================================
def rolo_ombro(c, lado, x0, larg, esp, sup, cores, colunas=14, leve=False, semente=1, braco=.8):
    """Manga enrolada até o ombro: anel de `larg` a partir de |x| = x0. Pesos: `braco` no Arm, o resto no Shoulder."""
    g = R.rolo_manga(c, lado, x0 + larg, larg, esp, sup, cores, None, None, .0, colunas, leve, semente, justo=.92)[0]
    g.W = c.w(len(g.V), **{lado + "Arm": braco, lado + "Shoulder": 1 - braco})
    return g


# ==========================================================================
# Pesos de saia longa e do avental que pende sobre ela
# ==========================================================================
def pesos_saia(c, V, cy, z1, z2, coxa=.90, lados=.40, avental=None):
    """Saia de 4 painéis x 2 ossos (sec_saia_F/E/D/T 1 e 2). z1, z2: pivôs dos ossos de cima e de baixo; quadril e parte da
    coxa até lá. `avental` = (z da barra, altura): soma o osso `sec_avental` no fim do pano da frente. Vestido e avental
    com a mesma função andam juntos."""
    x, y, z = V.T
    e = (z1 - z2) / .250                                     # medido primeiro numa saia de 250 entre pivôs
    q = lambda d: z1 + d * e  # noqa: E731
    ab = np.abs(np.degrees(np.arctan2(x, -(y - cy))))
    fr, tr = liso(100, 62, ab), liso(105, 145, ab)
    la = 1 - fr - tr
    lados = lados + .30 * liso(q(.14), q(.02), z)
    coxa = lados + (coxa - lados) * fr
    t1 = liso(q(.02), q(-.12), z) * (1 - fr) + liso(q(-.06), q(-.24), z) * fr
    t2 = liso(z2 + .095 * e, z2 - .095 * e, z)
    cx = coxa * liso(q(.18), q(.02), z) * (1 - .55 * tr)
    k = liso(q(.02), q(-.12), z)
    cx = np.where(z < q(.02), cx * (1 - k) + (1 - t1) * k, cx)
    cx = np.minimum(cx, 1 - t1)
    e_ = liso(-.085, .085, x)
    w = {}
    for a, b in dict(F=fr, T=tr, E=la * (x > 0), D=la * (x <= 0)).items():
        w[f"sec_saia_{a}1"], w[f"sec_saia_{a}2"] = t1 * (1 - t2) * b, t1 * t2 * b
    W = c.w(len(V), Hips=1 - t1 - cx, LeftUpLeg=cx * e_, RightUpLeg=cx * (1 - e_), **w)
    if avental:
        k = .75 * liso(avental[0] + avental[1], avental[0], z) * liso(110, 70, ab)
        W *= (1 - k)[:, None]
        W[:, c.i("sec_avental")] += k
    return W
