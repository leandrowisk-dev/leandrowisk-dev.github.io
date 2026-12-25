"""As sete peças novas da gente do mosteiro, em numpy: véu, chapéu, tabuleiro, avental, malho, capuz de bico e escada.

    p = pecas.aldara("cheia" | "leve", obst)      # {nome da peça: Peca}; também rui() e telo()

mm, T-pose com os painéis da capa baixos (frente -Y, esquerda deles +X). As duas versões saem das mesmas superfícies: só muda a
quantidade de linhas. UV em px do bloco livre do atlas (`REG`), com as metades espelhadas. `obst` = árvore com o corpo e a capa
do lacaio, para as peças de pano ficarem sempre por fora deles.

O que é segurado com as mãos nasce no referencial da ferramenta (Z = ao longo do cabo, para cima quando está em pé; origem = a
palma direita) e vai ao lugar pelo descanso de `sec_arma`.
"""
import math

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

# blocos do atlas: (x, y, largura, altura) em px de 1024, origem embaixo à esquerda, dentro do bloco da roçadoura (768, 0, 256, 492)
REG = {
    "pala": (0, 0, 256, 124), "aba": (0, 126, 204, 50), "bojo": (206, 126, 50, 50),
    "capuz": (0, 178, 100, 92), "bico": (102, 178, 154, 44), "cabo": (102, 224, 154, 20), "haste": (102, 246, 154, 24),
    "veu": (0, 272, 112, 100), "chapeu": (114, 272, 142, 100),
    "tabua": (0, 374, 256, 48), "pao": (0, 424, 66, 66), "rolo": (68, 424, 80, 40), "rolo_ponta": (68, 466, 24, 24),
    "forro_couro": (150, 424, 34, 32), "forro_burel": (186, 424, 34, 32), "forro_veu": (222, 424, 34, 32), "forro_feltro": (150, 458, 34, 32), "topo": (186, 458, 34, 32),
}
BLOCO = (768, 0)
CORDA = (4, 624, 456, 24)                                     # a corda de junco do lacaio, já pintada: 14 passos no comprimento


def liso(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def px(reg, u, v):
    """UV local 0..1 -> px do atlas de 1024."""
    if reg == "corda":
        x, y, w, h = CORDA
        return np.stack(np.broadcast_arrays(x + w * np.asarray(u, float), y + h * np.asarray(v, float)), -1)
    x, y, w, h = REG[reg]
    return np.stack(np.broadcast_arrays(BLOCO[0] + x + 1.5 + (w - 3) * np.asarray(u, float), BLOCO[1] + y + 1.5 + (h - 3) * np.asarray(v, float)), -1)


class Peca:
    """Triângulos por canto: co (mm), uv (px), cor-chave por face e parâmetros (a, b) por canto, que a pintura usa."""

    def __init__(self, quina=48):
        self.co, self.uv, self.cor, self.ab, self.quina = [], [], [], [], quina

    def tri(self, co, uv, cor, ab=None):
        self.co.append(np.asarray(co, float))
        self.uv.append(np.asarray(uv, float))
        self.cor.append(cor)
        self.ab.append(np.zeros((3, 2)) if ab is None else np.asarray(ab, float))

    def quad(self, c, t, cor, ab=None, diag=0):
        for k in ((0, 1, 2), (0, 2, 3)) if diag == 0 else ((0, 1, 3), (1, 2, 3)):
            self.tri([c[i] for i in k], [t[i] for i in k], cor, None if ab is None else [ab[i] for i in k])

    def grade(self, G, T, cor, vira=False, ab=None):
        """G (n, m, 3), T (n, m, 2). Face para fora = d/dn x d/dm; `vira` inverte."""
        n, m = G.shape[:2]
        for i in range(n - 1):
            for j in range(m - 1):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if vira:
                    q = q[::-1]
                c = [G[k] for k in q]
                d = np.linalg.norm(c[0] - c[2]) > np.linalg.norm(c[1] - c[3])
                self.quad(c, [T[k] for k in q], cor, None if ab is None else [ab[k] for k in q], int(d))

    def fim(self):
        co = np.array(self.co)
        ok = np.linalg.norm(np.cross(co[:, 1] - co[:, 0], co[:, 2] - co[:, 0]), axis=1) > .02
        self.co, self.uv, self.ab, self.cor = co[ok], np.array(self.uv)[ok], np.array(self.ab)[ok], np.array(self.cor)[ok]
        return self

    def __add__(self, o):
        p = Peca(self.quina)
        for k in ("co", "uv", "cor", "ab"):
            setattr(p, k, np.concatenate([getattr(self, k), getattr(o, k)]))
        p._no = np.concatenate([self.normais(), o.normais()])
        return p

    def normais(self):
        """Normal por canto: média das faces vizinhas a menos de `quina` graus."""
        if hasattr(self, "_no"):
            return self._no
        co = np.asarray(self.co)
        fn = np.cross(co[:, 1] - co[:, 0], co[:, 2] - co[:, 0])
        u = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
        e = [co[:, (k + 1) % 3] - co[:, k] for k in range(3)]
        n1 = lambda v: v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)  # noqa: E731
        ang = np.stack([np.arccos(np.clip((n1(e[k]) * n1(-e[k - 1])).sum(1), -1, 1)) for k in range(3)], 1)
        i = np.unique(np.round(co.reshape(-1, 3) * 50).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
        out, ordem, lim = np.zeros((len(co) * 3, 3)), np.argsort(i, kind="stable"), math.cos(math.radians(self.quina))
        for g in np.split(ordem, np.nonzero(np.diff(i[ordem]))[0] + 1):
            f = g // 3
            w = (u[f] @ u[f].T > lim) * ang.ravel()[g][None]
            out[g] = w @ u[f]
        self._no = (out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)).reshape(-1, 3, 3)
        return self._no

    def mover(self, R, t):
        """Leva ao mundo: x -> R x + t (R sem espelho)."""
        self.normais()
        self.co, self._no = np.asarray(self.co) @ np.asarray(R).T + t, self._no @ np.asarray(R).T
        return self


def curva(pts, n=None, t=None):
    """Curva lisa pelos pontos, por comprimento; `t` 0..1 ou n pontos iguais."""
    p = np.asarray(pts, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    c = CubicSpline(s, p, bc_type="natural")
    f = np.linspace(0, s[-1], 400)
    q = c(f)
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    t = np.linspace(0, 1, n) if t is None else np.asarray(t, float)
    return np.stack([np.interp(t * a[-1], a, q[:, k]) for k in range(3)], -1)


def normais_da_grade(G):
    n = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))
    return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)


def espelha(G):
    """(n, m) com a coluna 0 no meio (x = 0) -> (n, 2m - 1), da direita deles para a esquerda."""
    return np.concatenate([(G * [-1, 1, 1])[:, :0:-1], G], 1)


def folha(p, G, T, esp, cor, forro, ab=None, dentro=None, bordas="nsol", vira=False, T_dentro=None):
    """Pano ou couro com espessura: folha de fora, folha de dentro (`dentro` = índices das linhas e das colunas que ficam) e parede nas
    beiras: n/s = primeira e última linha, o/l = primeira e última coluna."""
    N = normais_da_grade(G) * (-1 if vira else 1)
    I = G - N * esp
    p.grade(G, T, cor, vira, ab)
    li, co = (range(G.shape[0]), range(G.shape[1])) if dentro is None else dentro
    li, co = list(li), list(co)
    Gi = I[np.ix_(li, co)]
    u, v = np.meshgrid(np.linspace(0, 1, len(li)), np.abs(np.linspace(-1, 1, len(co))), indexing="ij")
    Ti = px(forro, u, v) if T_dentro is None else T_dentro[np.ix_(li, co)]
    p.grade(Gi, Ti, forro, not vira)
    for b in bordas:
        s = {"n": (0, slice(None)), "s": (-1, slice(None)), "o": (slice(None), 0), "l": (slice(None), -1)}[b]
        a, d, t = G[s], I[s], T[s]
        k = co if b in "ns" else li
        a, d, t = a[k], d[k], t[k]
        q = None if ab is None else ab[s][k]
        viz = G[{"n": (1, slice(None)), "s": (-2, slice(None)), "o": (slice(None), 1), "l": (slice(None), -2)}[b]][k]
        A, B = np.stack([a, d]), np.stack([t, t])
        nn = np.cross(d[:-1] - a[:-1], a[1:] - a[:-1])
        p.grade(A, B, cor, (nn * (a - viz)[:-1]).sum() < 0, None if q is None else np.stack([q, q]))
    return I


class Obst:
    """Corpo e capa do lacaio, para empurrar panos para fora."""

    def __init__(self, partes):
        from mathutils.bvhtree import BVHTree
        self.arv = {k: BVHTree.FromPolygons(t.reshape(-1, 3).tolist(), np.arange(len(t) * 3).reshape(-1, 3).tolist()) for k, t in partes.items()}

    def fora(self, G, folgas, centro, voltas=6, alisa=0):
        """Empurra os pontos, na direção que se afasta de `centro` (função ponto -> direção), até ficarem `folga` mm fora de cada parte."""
        P = G.reshape(-1, 3).copy()
        for _ in range(voltas):
            mexeu = 0
            for k, folga in folgas.items():
                dir_ = _do_queixo if k == "cranio" and centro is _sai else centro
                for i, q in enumerate(P):
                    d = dir_(q)
                    h = self.arv[k].find_nearest(q.tolist(), 60)
                    if h[0] is None:
                        continue
                    v = q - np.array(h[0])
                    lado = v @ d
                    dist = h[3] if lado > 0 else -h[3]
                    if dist < folga:
                        P[i] = q + d * (folga - dist) * .7
                        mexeu += 1
            if not mexeu:
                break
        return P.reshape(G.shape)


# ==========================================================================
# A calota de pano: véu e capuz. u = da beira do rosto para a barra; v = do alto (0) para o queixo (1), só a metade esquerda
# ==========================================================================
_CALOTA = np.array([
    [(0, -131, 1553), (0, -114, 1606), (0, -55, 1632), (0, 25, 1618), (0, 72, 1556), (0, 78, 1462), (0, 138, 1366)],
    [(42, -119, 1546), (50, -98, 1588), (52, -50, 1612), (50, 15, 1602), (50, 62, 1545), (62, 72, 1462), (90, 116, 1370)],
    [(68, -90, 1518), (74, -70, 1548), (78, -40, 1560), (78, 5, 1550), (76, 40, 1510), (92, 50, 1448), (132, 64, 1378)],
    [(76, -68, 1478), (81, -52, 1490), (85, -30, 1490), (87, -8, 1478), (91, 8, 1455), (106, 8, 1420), (144, 8, 1382)],
    [(66, -68, 1436), (74, -60, 1438), (80, -50, 1436), (87, -42, 1428), (95, -40, 1416), (106, -44, 1400), (128, -60, 1380)],
    [(36, -86, 1407), (42, -87, 1404), (49, -89, 1401), (57, -92, 1397), (66, -96, 1391), (74, -102, 1385), (86, -114, 1376)],
    [(0, -101, 1397), (0, -104, 1394), (0, -107, 1391), (0, -111, 1387), (0, -115, 1383), (0, -120, 1379), (0, -128, 1374)]], float)


def _empurra(G, obst, folgas, desde, us):
    """Como `Obst.fora`, mas liso: cada ponto sai o que saírem os vizinhos, senão a barra copia os dentes da palha."""
    from scipy.ndimage import gaussian_filter, maximum_filter
    d = np.array([_sai(q) for q in G.reshape(-1, 3)]).reshape(G.shape)
    e = ((obst.fora(G, folgas, _sai) - G) * d).sum(-1).clip(0)
    n = max(2, round(.09 * G.shape[1]))
    m = gaussian_filter(maximum_filter(e, (1, 2 * n + 1), mode="reflect"), (0, n * .6), mode="reflect")
    k = liso(desde - .1, desde + .05, us)[:, None]
    return G + d * (e * (1 - k) + np.maximum(m, e) * k)[..., None]


def calota(us, vs, barra=1.0):
    """Superfície (len(us), len(vs), 3). `barra` < 1 recolhe a barra para junto do pescoço."""
    C = _CALOTA.copy()
    C[:, -1] = C[:, -2] + (C[:, -1] - C[:, -2]) * barra
    ku, kv = np.array([0, .13, .28, .46, .64, .82, 1.0]), np.array([0, .17, .35, .55, .72, .88, 1.0])
    # simétrica: no meio, a tangente em v só tem x
    a = CubicSpline(kv, C, axis=0, bc_type=((1, (C[1] - C[0]) / kv[1] * [1.15, 0, 0]), (1, (C[6] - C[5]) / (1 - kv[5]) * [1.15, 0, 0])))(vs)
    return np.moveaxis(CubicSpline(ku, a, axis=1, bc_type="natural")(us), 1, 0)


def _sai(q):
    """Para fora da cabeça e do pescoço."""
    c = np.array([0, -34 + 20 * liso(1470, 1400, q[2]), np.clip(q[2], 1400, 1552)])
    d = q - c
    d[2] = max(d[2], 0) if q[2] > 1552 else .0
    if q[2] < 1420:
        d[2] = np.linalg.norm(d) * .9
    return d / max(np.linalg.norm(d), 1e-6)


def _do_queixo(q):
    """Debaixo do queixo o pano foge do crânio para baixo e para a frente."""
    d, k = _sai(q), float(liso(1452, 1432, q[2]) * liso(-62, -78, q[1]))
    d = d * (1 - k) + np.array([0, -.60, -.80]) * k
    return d / np.linalg.norm(d)


def veu(versao, obst):
    cheia = versao == "cheia"
    us = np.array([0, .035, .08, .35, .60, .70, .79, .87, .94, 1.0]) if cheia else np.array([0, .07, .35, .60, .80, 1.0])
    vs = np.linspace(0, 1, 18 if cheia else 11)
    G = calota(us, vs)
    N = normais_da_grade(G)
    N *= np.sign((N * (G - [0, -34, 1480])).sum(-1, keepdims=True).sum())
    # quatro pregas largas, da têmpora e de trás da orelha para a barra
    w = (liso(.45, 1, us)[:, None] * liso(1.0, .80, vs)[None])[..., None]
    G = G + N * w * (9.0 * np.cos(2 * math.pi * 2.15 * vs[None, :, None] + .2)) + [0, 0, 0]
    G[..., 0] = np.maximum(G[..., 0], 0)
    G[:, 0, 0] = G[:, -1, 0] = 0
    G = _empurra(G, obst, {"cranio": 11.0, "linho": 9.0, "capa": 17.0}, .75, us)
    G[:, 0, 0] = G[:, -1, 0] = 0
    G = _dentro_do_chapeu(G)
    T = px("veu", us[:, None], vs[None])
    ab = np.stack(np.broadcast_arrays(us[:, None], vs[None]), -1)
    p = Peca(60)
    # o alto fica dentro do chapéu: só as linhas de fora dele viram malha
    G2, T2, A2 = espelha(G), np.concatenate([T[:, :0:-1], T], 1), np.concatenate([ab[:, :0:-1], ab], 1)
    m = len(vs)
    folha(p, G2, T2, 2.5, "veu", "forro_veu", A2, None, "ns", vira=True)          # avesso inteiro: com menos linhas, fura as pregas
    # nó chato debaixo do queixo
    c, k = G2[0, 0] * .5 + G2[2 if cheia else 1, 0] * .5, 8 if cheia else 5
    c = np.array([0, c[1] - 6, c[2] - 3])
    a = np.linspace(0, 2 * math.pi, k + 1)
    for e, r in ((0, 1.0),):
        anel = lambda f, y: np.stack([c[0] + 15 * f * np.cos(a), np.full(k + 1, c[1] + y), c[2] + 10 * f * np.sin(a)], -1)  # noqa: E731,B023
        A = np.stack([anel(1.0, 6), anel(1.0, 0), anel(.55, -5), anel(0, -6)])
        p.grade(A, px("veu", np.array([.9, .95, .98, 1.0])[:, None], np.abs(np.linspace(-1, 1, k + 1))[None] * .3), "veu", True)
    p.fim()
    fora = (_no_chapeu(p.co)[0][..., 2] < 21.9).any(1)            # o que entrou de vez na copa não se vê
    for n in ("co", "uv", "ab", "cor"):
        setattr(p, n, getattr(p, n)[fora])
    return p


# ==========================================================================
# Chapéu
# ==========================================================================
CHAPEU = dict(cx=88.0, cf=103.0, ct=102.0, aba=(73.0, 112.0, 102.0), alto=85.0, base=np.array([0, -36.0, 1563.0]), tombo=8.0)


def _chapeu_ponto(a, r):
    """a = ângulo (0 frente, + esquerda); r = 0 no alto da copa, 1 na base dela, 2 na beira da aba. Referencial do chapéu."""
    a, r = np.broadcast_arrays(np.asarray(a, float), np.asarray(r, float))
    si, co = np.sin(a), np.cos(a)
    H = CHAPEU
    q = np.clip(r, 0, 1)
    raio = PchipInterpolator([0, .25, .5, .72, .88, 1.0], [0, .46, .78, .93, .985, 1.0])(q)
    z = PchipInterpolator([0, .25, .5, .72, .88, 1.0], [1.0, .965, .82, .52, .20, 0.0])(q) * H["alto"]
    cy = np.where(co > 0, H["cf"], H["ct"])
    x, y = H["cx"] * si * raio, -cy * co * raio
    # amolgado de mão: a copa não é um torno
    amolga = 1 + (.045 * np.sin(2 * a + 1.1) * q + .02 * np.sin(3 * a)) * liso(1.0, .6, q)
    x, y = x * amolga, y * amolga
    z = z - 7.0 * np.exp(-((a - .5) / .8) ** 2) * (q < .9) * (1 - q)
    t = np.clip(r - 1, 0, 1)
    larg = H["aba"][1] * si ** 2 + np.where(co > 0, H["aba"][0], H["aba"][2]) * co ** 2
    x, y = x + larg * t * si, y - larg * t * co
    cai = -9.0 * t ** 2 + 5.0 * np.sin(2 * a + .6) * t ** 2 + 4.0 * np.sin(3 * a + 2.0) * t ** 2 + 7.0 * np.exp(-(t / .12) ** 2) * (r > 1)
    return np.stack([x, y, z + cai - 7.0 * (r > 1) * np.exp(-(t / .12) ** 2) * 0], -1)


def _no_chapeu(P):
    """Pontos do mundo no referencial do chapéu."""
    t = math.radians(CHAPEU["tombo"])
    R = np.array([[1, 0, 0], [0, math.cos(t), math.sin(t)], [0, -math.sin(t), math.cos(t)]])
    return (P - CHAPEU["base"]) @ R, R


def _dentro_do_chapeu(P, folga=7.0):
    """O alto do véu acaba dentro da copa e passa por baixo da aba, sem a furar."""
    L, R = _no_chapeu(P)
    H = CHAPEU
    rr = np.hypot(L[..., 0] / H["cx"], L[..., 1] / np.where(L[..., 1] < 0, H["cf"], H["ct"]))
    k = liso(-52, -18, L[..., 2])                              # ao entrar na copa, estreita para caber nela
    novo = rr * (1 - k) + np.minimum(rr, .915) * k
    L[..., :2] *= (novo / np.maximum(rr, 1e-6))[..., None]
    teto = PchipInterpolator([0, .46, .78, .90, .95, 3], [.965, .90, .55, .12, 0, 0])(np.clip(novo, 0, 3)) * H["alto"] - folga
    L[..., 2] = np.minimum(L[..., 2], np.where(novo < .92, np.clip(teto, 4, 22), teto))
    return L @ R.T + H["base"]


def chapeu(versao, obst=None):
    cheia = versao == "cheia"
    n = 30 if cheia else 20
    a = np.linspace(-math.pi, math.pi, n + 1)
    rs = np.array([0, .25, .5, .74, .93, 1.0, 1.10, 1.5, 1.90, 2.0]) if cheia else np.array([0, .42, .80, 1.0, 1.90, 2.0])
    G = _chapeu_ponto(a[None], rs[:, None])
    G[0] = G[0].mean(0)
    v = np.where(rs <= 1, rs * .52, .52 + (rs - 1) * .48)
    T = px("chapeu", np.abs(a)[None] / math.pi, v[:, None])
    ab = np.stack(np.broadcast_arrays(rs[:, None], a[None]), -1)
    p = Peca(52)
    p.grade(G, T, "feltro", False, ab)
    # avesso: só a aba e um palmo da copa (o resto o véu tampa)
    ri = np.array([.74, 1.0, 1.5, 2.0]) if cheia else np.array([.80, 1.0, 1.90, 2.0])          # na leve, as mesmas linhas da frente: com menos, fura a aba
    I = _chapeu_ponto(a[None], ri[:, None])
    I[..., 2] -= 5
    I[ri <= 1, :, :2] *= .95
    p.grade(I, px("forro_feltro", np.linspace(0, 1, len(ri))[:, None], (np.abs(a) / math.pi)[None]), "forro_feltro", True)
    B = np.stack([G[-1], I[-1]])
    p.grade(B, np.stack([T[-1], T[-1]]), "feltro", False, np.stack([ab[-1], ab[-1]]))
    p.fim()
    t = math.radians(CHAPEU["tombo"])
    R = np.array([[1, 0, 0], [0, math.cos(t), math.sin(t)], [0, -math.sin(t), math.cos(t)]])      # a frente sobe
    return p.mover(R, CHAPEU["base"])


# ==========================================================================
# Caixas, tubos e cordas
# ==========================================================================
def tubo(p, C, rx, ry, lados, reg, cor, ref=(0, 0, 1), us=(0, 1), tampas=(True, True), fase=0.0, topo=None, voltas=1.0, ab=False):
    """Tubo oval pela linha C (n, 3); rx, ry = raios por ponto. u corre no comprimento, v em volta."""
    C = np.asarray(C, float)
    n = len(C)
    rx, ry = np.broadcast_to(rx, n).astype(float), np.broadcast_to(ry, n).astype(float)
    t = np.gradient(C, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    e1 = np.cross(np.broadcast_to(np.asarray(ref, float), t.shape), t)
    e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
    e2 = np.cross(t, e1)
    a = np.linspace(0, 2 * math.pi, lados + 1) + fase
    G = C[:, None] + e1[:, None] * (rx[:, None] * np.cos(a)[None])[..., None] + e2[:, None] * (ry[:, None] * np.sin(a)[None])[..., None]
    G[:, -1] = G[:, 0]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    u = us[0] + (us[1] - us[0]) * s / s[-1]
    v = np.linspace(0, voltas, lados + 1)
    if reg == "tabua":
        v = .02 + .30 * np.abs(np.linspace(-1, 1, lados + 1))
    q = np.stack(np.broadcast_arrays(u[:, None], v[None]), -1) if ab else None
    p.grade(G, px(reg, u[:, None], v[None]), cor, True, q)
    for k, tem, vira in ((0, tampas[0], True), (-1, tampas[1], False)):
        if tem:
            c = C[k]
            tt = px(topo or reg, .5 + .48 * np.cos(a), .5 + .48 * np.sin(a)) if topo else px(reg, np.full(lados + 1, us[k]), v)
            for i in range(lados):
                f = [G[k, i], G[k, i + 1], c]
                w = [tt[i], tt[i + 1], px(topo, .5, .5) if topo else tt[i] * .5 + tt[i + 1] * .5]
                p.tri(f[::-1] if vira else f, w[::-1] if vira else w, cor)
    return G


def prancha(p, a, b, h, w, cor="madeira_clara", us=(0, .5), faixa=0, chanfro=0.0, tampas=True, h2=None):
    """Tábua de a até b (centros das pontas); `h` e `w` = meias larguras (vetores). Quatro faces, chanfro opcional nas quinas."""
    a, b, h, w = (np.asarray(x, float) for x in (a, b, h, w))
    if chanfro:
        hh, ww = h / np.linalg.norm(h), w / np.linalg.norm(w)
        s = [h + w - hh * chanfro, h + w - ww * chanfro, h - w + ww * chanfro, h - w - hh * chanfro, -h - w + hh * chanfro, -h - w + ww * chanfro, -h + w - ww * chanfro, -h + w + hh * chanfro]
        larg = [1, 0, 1, 0, 1, 0, 1, 0]
    else:
        s, larg = [h + w, h - w, -h - w, -h + w], [0, 0, 0, 0]
    n = len(s)
    lado = np.dot(np.cross(s[1] - s[0], b - a), s[0] + s[1]) > 0
    f0 = .02 + faixa / 3.0
    for i in range(n):
        q = [a + s[i], a + s[(i + 1) % n], b + s[(i + 1) % n], b + s[i]]
        v = (f0, f0 + .015) if larg[i] and chanfro else (f0 + .01, f0 + .30)
        t = [px("tabua", us[0], v[0]), px("tabua", us[0], v[1]), px("tabua", us[1], v[1]), px("tabua", us[1], v[0])]
        p.quad(q if lado else q[::-1], t if lado else t[::-1], cor)
    if tampas:
        for c, vira in ((a, False), (b, True)):
            e = [c + x for x in s]
            for i in range(1, n - 1):
                f = [e[0], e[i], e[i + 1]]
                g = np.cross(f[1] - f[0], f[2] - f[0]) @ ((a - b) if not vira else (b - a))
                t = [px("topo", .1, .1), px("topo", .9, .1 + .8 * i / n), px("topo", .9 - .8 * i / n, .9)]
                p.tri(f if g > 0 else f[::-1], t, cor)


# ==========================================================================
# Tabuleiro
# ==========================================================================
CAIXA = dict(x=260.0, y=(-535.0, -215.0), z=(945.0, 990.0), g=12.0)
CORREIA = [(164, -222, 962), (164, -221, 992), (160, -207, 1080), (154, -190, 1160), (145, -172, 1240), (130, -146, 1308), (112, -96, 1362), (88, -48, 1392)]


def tabuleiro(versao, obst):
    cheia = versao == "cheia"
    p = Peca(40)
    X, (y0, y1), (z0, z1), g = CAIXA["x"], CAIXA["y"], CAIXA["z"], CAIXA["g"]
    zm, h, ch = (z0 + z1) / 2, (z1 - z0) / 2, 2.2 if cheia else 0
    # quatro bordas; as do lado passam por fora das outras e sobram um pouco: caixa pregada à mão
    for s in (-1, 1):
        prancha(p, (s * (X - g / 2), y1 + 6, zm), (s * (X - g / 2), y0 - 6, zm), (0, 0, h), (g / 2, 0, 0), us=(.02, .46), faixa=0, chanfro=ch)
    for y, f, dz in ((y0 + g / 2, 1, 0), (y1 - g / 2, 2, 0)):
        prancha(p, (-X + g, y, zm - 1.5), (X - g, y, zm - 1.5), (0, 0, h - 1.5), (0, g / 2, 0), us=(.03, .70), faixa=f, chanfro=ch, tampas=False)
    # fundo: tábuas ao comprido
    nt = 4 if cheia else 2
    yy = np.linspace(y0 + g, y1 - g, nt + 1)
    for i in range(nt):
        f = i % 3
        c = [(-X + g, yy[i], z0 + 8), (X - g, yy[i], z0 + 8), (X - g, yy[i + 1] - (1.5 if cheia else 0), z0 + 8), (-X + g, yy[i + 1] - (1.5 if cheia else 0), z0 + 8)]
        va, vb = f / 3 + .02, f / 3 + .315
        if not cheia:
            va, vb = (.02, .64) if i == 0 else (.36, .98)
        p.quad(c, [px("tabua", .1 * f, va), px("tabua", .1 * f + .66, va), px("tabua", .1 * f + .66, vb), px("tabua", .1 * f, vb)], "madeira_clara")
    c = [(-X + g, y0 + g, z0 + 1), (X - g, y0 + g, z0 + 1), (X - g, y1 - g, z0 + 1), (-X + g, y1 - g, z0 + 1)]
    p.quad(c[::-1], [px("tabua", u, v) for u, v in ((0, .05), (0, .95), (.7, .95), (.7, .05))][::-1], "madeira_clara")
    p.fim()
    zf = z0 + 8
    # pão: à direita dela
    q = Peca(70)
    n, rs = (18, [0, .35, .65, .88, 1.0, .97]) if cheia else (11, [0, .6, 1.0])
    zs = [80, 77, 64, 42, 20, 0] if cheia else [80, 66, 8]
    a = np.linspace(0, 2 * math.pi, n + 1)
    bo = 1 + .03 * np.sin(3 * a + .4) + .02 * np.sin(5 * a)
    bo[-1] = bo[0]
    G = np.stack([np.stack([85 * r * bo * np.cos(a), 85 * r * bo * np.sin(a), np.full(n + 1, z)], -1) for r, z in zip(rs, zs)])
    G[..., 2] -= 5.0 * np.exp(-(G[..., 0] * .5 + G[..., 1] * .87) ** 2 / 90) * (G[..., 2] > 60)
    r_uv = np.array([0, .33, .60, .80, .93, 1.0]) if cheia else np.array([0, .58, 1.0])
    T = px("pao", .5 + .5 * r_uv[:, None] * np.cos(a)[None], .5 + .5 * r_uv[:, None] * np.sin(a)[None])
    q.grade(G + [-155, -398, zf + .6], T, "pao", False)
    q.fim()
    # rolo de pano: deitado para a frente, um pouco torto
    r = Peca(50)
    d = np.array([math.sin(.10), -math.cos(.10), 0])
    c0 = np.array([14, -283, zf + 36.6])
    tubo(r, np.array([c0 + d * s for s in ((0, 6, 112, 224, 230) if cheia else (0, 230))]), [35, 37.5, 37.5, 37.5, 35] if cheia else 37, [34, 36, 36, 36, 34] if cheia else 36, 14 if cheia else 7, "rolo", "pano_azul", topo="rolo_ponta", fase=.3)
    r.fim()
    # novelo: corda de palha enrolada, achatado
    o = Peca(80)
    nl, nr = (16, 7) if cheia else (8, 4)
    la = np.linspace(-math.pi / 2 * .55, math.pi / 2, nr)
    lo = np.linspace(0, 2 * math.pi, nl + 1)
    G = np.stack([np.stack([60 * np.cos(b) * np.cos(lo), 60 * np.cos(b) * np.sin(lo), np.full(nl + 1, 45 * math.sin(b))], -1) for b in la])
    t = .5
    R = np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]])                 # enrolado de lado
    G = G @ (R if cheia else np.eye(3)).T
    k = nr - 1
    for i in range(k):
        o.grade(G[i:i + 2], np.stack([px("corda", lo / (2 * math.pi) * .94 + .02 * i, np.full(nl + 1, .02)), px("corda", lo / (2 * math.pi) * .94 + .02 * i, np.full(nl + 1, .98))]), "junco", True)
    o.fim()
    o.mover(np.eye(3), np.array([158.0, -385, zf + (50 if cheia else 35)]))
    # correia: duas tiras de couro da cor da madeira
    b = Peca(60)
    nc = 16 if cheia else 13
    L = curva(CORREIA, nc)
    ref = np.stack([np.interp(L[:, 2], [990, 1240, 1390], [.15, .45, .55]), np.interp(L[:, 2], [990, 1240, 1390], [-1, -.85, -.35]), np.interp(L[:, 2], [990, 1240, 1390], [0, .45, .8])], -1)
    ref /= np.linalg.norm(ref, axis=1, keepdims=True)
    tg = np.gradient(L, axis=0)
    tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    nn = ref - tg * (ref * tg).sum(1, keepdims=True)
    nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    ld = np.cross(tg, nn)
    from scipy.ndimage import gaussian_filter1d
    for _ in range(12):                                       # assenta na palha, medida em toda a largura
        sobe = np.zeros(nc)
        for i in range(3, nc):
            quer = 12.0 + 9.0 * float(np.exp(-((L[i, 2] - 1312) / 30) ** 2)) if L[i, 2] < 1345 else 6.0
            for k in np.linspace(-24, 24, 9):
                pt = L[i] + ld[i] * k
                h = obst.arv["capa"].find_nearest(pt.tolist(), 60)
                if h[0] is not None:
                    sobe[i] = max(sobe[i], quer - math.copysign(h[3], (pt - np.array(h[0])) @ nn[i]))
        if sobe.max() < .5:
            break
        L = L + nn * (gaussian_filter1d(sobe, .8, mode="nearest") * .6)[:, None]
    for s in (1, -1):
        sec = [L + ld * 22.5 + nn * 2, L - ld * 22.5 + nn * 2, L - ld * 22.5 - nn * 2, L + ld * 22.5 - nn * 2, L + ld * 22.5 + nn * 2]
        G = np.stack(sec, 1)
        if s < 0:
            G = G * [-1, 1, 1]
        v = np.array([.68, .98, .98, .68, .68])
        T = px("tabua", np.linspace(.0, .62, nc)[:, None], v[None])
        if cheia:
            b.grade(G, T, "madeira_clara", s < 0)
        else:
            b.grade(G[:, :2], T[:, :2], "madeira_clara", s < 0)
            b.grade(G[:, 2:4], T[:, 2:4], "madeira_clara", s < 0)
            b.grade(G[:, 1:3], T[:, 1:3], "madeira_clara", s < 0)
            b.grade(G[:, 3:5], T[:, 3:5], "madeira_clara", s < 0)
    return {"tabuleiro": p, "pao": q, "rolo": r, "novelo": o, "correia": b.fim()}


# ==========================================================================
# Avental do Rui
# ==========================================================================
def _planta(t, X, F, T_, r):
    """Retângulo de cantos curtos; t 0..1 da frente (meio) às costas (meio), pelo lado esquerdo."""
    arco = math.pi * r / 2
    ls = np.cumsum([X - r, arco, F + T_ - 2 * r, arco, X - r])
    s = np.asarray(t, float) * ls[-1]
    x, y = np.zeros_like(s), np.zeros_like(s)
    for i in range(s.size):
        q = s.flat[i]
        if q <= ls[0]:
            x.flat[i], y.flat[i] = q, -F
        elif q <= ls[1]:
            a = (q - ls[0]) / r
            x.flat[i], y.flat[i] = X - r + r * math.sin(a), -F + r - r * math.cos(a)
        elif q <= ls[2]:
            x.flat[i], y.flat[i] = X, -F + r + q - ls[1]
        elif q <= ls[3]:
            a = (q - ls[2]) / r
            x.flat[i], y.flat[i] = X - r + r * math.cos(a), T_ - r + r * math.sin(a)
        else:
            x.flat[i], y.flat[i] = X - r - (q - ls[3]), T_
    return x, y


PALA_S = 480.0                                                # comprimento nominal: tampo e queda
ABA_Z = (1195.0, 380.0)
ABA_MEIA = ([380, 620, 800, 975, 1080, 1135, 1195], [185, 172, 138, 90, 124, 150, 150])         # meia largura da aba, por altura


def _pala_ponto(t, s):
    """Tampo de s 0 (gola) a 0,5 (começo da quina); quina até 0,6; queda até 1. É uma pele de couro posta nos ombros, não uma caixa: a
    cumeeira vai de ombro a ombro, a frente e as costas descem, e as pontas do retângulo são as que caem mais."""
    t, s = np.broadcast_arrays(np.asarray(t, float), np.asarray(s, float))
    xq, yq = _planta(t, 304.0, 190.0, 254.0, 50.0)             # começo da quina
    xf, yf = _planta(t, 330.0, 208.0, 274.0, 58.0)             # fim da quina
    xb, yb = _planta(t, 345.0, 215.0, 285.0, 62.0)             # barra
    ponta = np.exp(-((t - .262) / .060) ** 2) + np.exp(-((t - .738) / .055) ** 2)
    a = np.arctan2(xq, -yq)
    si, co = np.sin(a), np.cos(a)
    f = np.clip(co, 0, 1)
    xg, yg = 70 * si, -(70 + 12 * f) * co
    zg = 1385 - 46 * f ** 1.5

    def cai(y):
        return 32.0 * np.abs((y + 15) / 230) ** 1.8
    k = np.clip(s / .5, 0, 1)
    x, y = xg + (xq - xg) * k, yg + (yq - yg) * k
    zq = 1339.0 - cai(yq) - 6 * ponta
    z = zg + (zq - zg) * (1 - (1 - k) ** 2.2) + (cai(yq) * k ** 2 - cai(y) * k ** .5) * .6
    z = z + 6.0 * np.exp(-((np.abs(x) - 166) / 46) ** 2 - ((y + 15) / 60) ** 2) * (s < .55)       # a cabeça do úmero levanta o couro
    raios = k ** 1.5 * (4.0 * np.sin(13 * t + .6) + 3.0 * np.sin(24 * t + 2.0))                   # pregas que saem da gola
    z = z + raios * (s <= .5)
    zq = zq + 4.0 * np.sin(13 * t + .6) + 3.0 * np.sin(24 * t + 2.0)
    an = np.clip((s - .5) / .1, 0, 1) * math.pi / 2
    x = np.where(s > .5, xq + (xf - xq) * np.sin(an), x)
    y = np.where(s > .5, yq + (yf - yq) * np.sin(an), y)
    z = np.where(s > .5, zq - 28 * (1 - np.cos(an)), z)
    c = np.clip((s - .6) / .4, 0, 1)
    onda = (4.5 + 6.0 * ponta) * np.sin(t * math.pi * 9 + .5) + 3.0 * np.sin(t * math.pi * 15 + 2) + 7.0 * ponta
    # para fora da planta: a normal do retângulo
    e = 1e-3
    x1, y1 = _planta(np.clip(t + e, 0, 1), 345.0, 215.0, 285.0, 62.0)
    x0, y0 = _planta(np.clip(t - e, 0, 1), 345.0, 215.0, 285.0, 62.0)
    L = np.maximum(np.hypot(x1 - x0, y1 - y0), 1e-9)
    nx, ny = (y1 - y0) / L, -(x1 - x0) / L
    x = np.where(s > .6, xf + (xb - xf) * c + nx * onda * c, x)
    y = np.where(s > .6, yf + (yb - yf) * c + ny * onda * c, y)
    zb = 1147 + 16 * liso(.70, .85, t) - 26 * ponta + 3 * np.sin(t * 23) + 3 * np.sin(t * 41 + 1)
    z = np.where(s > .6, zq - 28 + (zb - (zq - 28)) * c, z)
    return np.stack([x, y, z], -1)


def avental(versao, obst):
    cheia = versao == "cheia"
    ts = (np.array([0, .06, .12, .18, .235, .26, .285, .33, .39, .45, .51, .57, .63, .69, .715, .74, .765, .80, .85, .90, .95, 1.0]) if cheia
          else np.array([0, .09, .18, .235, .262, .29, .36, .44, .52, .60, .68, .715, .738, .765, .83, .91, 1.0]))
    ss = np.array([0, .10, .22, .34, .44, .50, .54, .57, .60, .73, .86, 1.0]) if cheia else np.array([0, .14, .32, .5, .55, .60, .80, 1.0])
    G = _pala_ponto(ts[None], ss[:, None])
    # não encosta no peito nem na cabeça do úmero, e passa por baixo do nó do linho
    G[1:] = obst.fora(G[1:], {"corpo": 9.0}, lambda q: np.array([0, 0, 1.0]) if q[2] > 1322 else np.array([np.sign(q[0]) * .7, np.sign(q[1]) * .7, 0]))
    k = (G[..., 0] < 75) & (G[..., 1] < -60) & (np.arange(len(ss)) > 0)[:, None] & (ss < .5)[:, None]
    G[k] = obst.fora(G[k], {"linho": 7.0}, lambda q: np.array([0, -.35, -.94]))          # o nó do linho pousa no couro
    if cheia:                                                 # duas mordidas de fogo na barra de trás
        for k, e in ((17, 13.0), (19, 16.0)):
            G[-1, k, 2] += e
    G[:, 0, 0] = G[:, -1, 0] = 0
    T = px("pala", ts[None], ss[:, None])
    ab = np.stack(np.broadcast_arrays(ss[:, None], ts[None]), -1)
    G2, T2, A2 = espelha(G), np.concatenate([T[:, :0:-1], T], 1), np.concatenate([ab[:, :0:-1], ab], 1)
    m = len(ts)
    if cheia:                                                 # as mordidas não são iguais dos dois lados
        G2[-1, m - 1 - 19, 2] -= 16
        G2[-1, m - 1 - 17, 2] -= 13
    G2[:, -1] = G2[:, 0]                                      # fecha atrás
    p = Peca(50)
    dl = range(4, 12) if cheia else [5, 6, 7]
    folha(p, G2, T2, 4.0, "couro", "forro_couro", A2, (dl, range(2 * m - 1)), "s")
    p.fim()
    # aba da frente: sai de trás da pala e desce até z 380, cavada na cintura
    q = Peca(50)
    zs = np.array([1195, 1135, 1080, 1010, 950, 880, 800, 710, 620, 530, 450, 394, 380]) if cheia else np.array([1195, 1080, 950, 800, 620, 380.])
    w = np.linspace(-1, 1, 11 if cheia else 5)
    meia = PchipInterpolator(*ABA_MEIA)(zs)
    x = meia[:, None] * w[None]
    ab_ = np.stack(np.broadcast_arrays((ABA_Z[0] - zs)[:, None] / (ABA_Z[0] - ABA_Z[1]), w[None]), -1)
    k = liso(1130, 700, zs)[:, None]
    y = -160 - 4 * k + 26 * np.abs(w[None]) ** 2.2 * (1 - .35 * k) + 26 * np.abs(w[None]) ** 1.6 * np.exp(-((zs[:, None] - 985) / 75) ** 2) + 7 * k * np.sin(w[None] * 5.2 + .8 + zs[:, None] / 300)
    z = np.broadcast_to(zs[:, None], x.shape) + (zs[:, None] < 400) * 6 * np.sin(w[None] * 4 + 1)
    A = np.stack([x, y, z], -1)
    Ta = px("aba", np.broadcast_to((ABA_Z[0] - zs)[:, None] / (ABA_Z[0] - ABA_Z[1]), x.shape), np.broadcast_to(np.abs(w)[None], x.shape))
    folha(q, A, Ta, 4.0, "couro", "forro_couro", ab_, None, "sol")
    q.fim()
    return {"avental_pala": p, "avental_aba": q}


# ==========================================================================
# Malho do badalo (referencial da ferramenta: Z do ferro para a ponta do cabo; bojo para -Y; origem a 800 do ferro)
# ==========================================================================
MALHO = dict(cabo=1000.0, pega=800.0, raio=17.0)


def malho(versao, obst=None):
    cheia = versao == "cheia"
    z = lambda s: s - MALHO["pega"]  # noqa: E731
    p = Peca(50)
    n = 10 if cheia else 6
    ss = [-52, 40, 200, 400, 640, 860, 985, 1000] if cheia else [20, 340, 680, 1000]
    C = np.array([(4 * math.sin(s / 210), 3 * math.sin(s / 330 + 1) - 3 * math.sin(1), z(s)) for s in ss])
    r = np.interp(ss, [-52, 40, 500, 985, 1000], [17, 17.5, 16, 17.5, 13 if cheia else 17])
    tubo(p, C, r, r * .92, n, "cabo", "madeira", ref=(0, 1, 0), us=(0, 1), tampas=(cheia, True), topo="topo")
    p.fim()
    # a cabeça: o badalo do sino, ao longo de Y
    q = Peca(52)
    cz = z(0)
    n = 16 if cheia else 10
    a = np.linspace(0, 2 * math.pi, n + 1)
    # bojo: esfera achatada de 110; perfil (y, raio) da face para o olho
    per = ([(-135, 0), (-134, 22.5), (-127, 38), (-112, 50.5), (-90, 55), (-68, 51), (-50, 41), (-36, 33), (-24, 30.5)] if cheia
           else [(-135, 0), (-133, 24), (-114, 49), (-90, 55), (-62, 48), (-38, 32)])
    prof = np.array(per)
    G = np.stack([prof[:, 1:2] * np.cos(a)[None], np.broadcast_to(prof[:, :1], (len(prof), n + 1)), cz + prof[:, 1:2] * np.sin(a)[None]], -1)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]
    rr = s / s[-1]
    T = px("bojo", .5 + .5 * rr[:, None] * np.cos(a)[None], .5 + .5 * rr[:, None] * np.sin(a)[None])
    q.grade(G, T, "ferro", False)
    # olho e haste, que afina até o toco da argola
    per = ([(-26, 31), (-22, 33), (22, 33), (27, 30), (60, 26), (104, 22), (120, 21)] if cheia else [(-40, 31), (24, 32), (120, 21)])
    prof = np.array(per, float)
    n2 = 12 if cheia else 6
    b = np.linspace(0, 2 * math.pi, n2 + 1) + math.pi / n2
    G = np.stack([prof[:, 1:2] * np.cos(b)[None], np.broadcast_to(prof[:, :1], (len(prof), n2 + 1)), cz + prof[:, 1:2] * np.sin(b)[None]], -1)
    T = px("haste", ((prof[:, 0] + 40) / 175)[:, None], np.linspace(0, 1, n2 + 1)[None])
    q.grade(G, T, "ferro", False)
    for i in range(n2):
        q.tri([G[-1, i + 1], G[-1, i], (0, 121, cz)], [T[-1, i + 1], T[-1, i], T[-1, i]], "ferro")
    # a argola de pendurar, cortada: dois tocos
    for s_ in (-1, 1):
        k = [(s_ * 12, 114, cz), (s_ * 15, 128, cz), (s_ * 14, 136, cz)] if cheia else [(s_ * 13, 112, cz), (s_ * 14, 136, cz)]
        tubo(q, k, 6.5, 7.5, 6 if cheia else 3, "haste", "ferro", us=(.86, .98), tampas=(False, True))
    q.fim()
    if cheia:                                                 # cunha de madeira no olho
        prancha(c := Peca(30), (0, 0, cz - 60), (0, 0, cz - 45), (0, 11, 0), (4, 0, 0), "madeira", us=(.1, .2))
        q = q + c.fim()
    return {"cabo": p, "ferro": q}


# ==========================================================================
# Capuz de bico do Telo
# ==========================================================================
BICO = [(0, 40, 1575), (0, 74, 1540), (0, 116, 1455), (0, 186, 1362), (0, 240, 1262), (0, 276, 1165), (0, 300, 1060), (0, 312, 985)]


def capuz(versao, obst):
    cheia = versao == "cheia"
    us = np.array([0, .06, .14, .26, .38, .50, .62, .73, .84, .93, 1.0]) if cheia else np.array([0, .10, .26, .42, .58, .78, 1.0])
    vs = np.linspace(0, 1, 15 if cheia else 9)
    G = calota(us, vs, .55)
    N = normais_da_grade(G)
    N *= np.sign((N * (G - [0, -34, 1480])).sum())
    lugar = liso(1.0, .8, vs)[None, :, None]
    G = G + N * (6.0 + 3 * liso(.2, .5, us)[:, None, None]) * (.35 + .65 * lugar)
    G = G + N * (liso(.55, .95, us)[:, None] * 5.0 * np.cos(2 * math.pi * 1.6 * vs + .4)[None] * lugar[..., 0])[..., None]
    G[..., 0] = np.maximum(G[..., 0], 0)
    G[:, 0, 0] = G[:, -1, 0] = 0
    G = _empurra(G, obst, {"cranio": 14.0, "linho": 9.0, "capa": 9.0}, .75, us)
    G[:, 0, 0] = G[:, -1, 0] = 0
    T = px("capuz", us[:, None], vs[None])
    ab = np.stack(np.broadcast_arrays(us[:, None], vs[None]), -1)
    G2, T2, A2 = espelha(G), np.concatenate([T[:, :0:-1], T], 1), np.concatenate([ab[:, :0:-1], ab], 1)
    p = Peca(60)
    folha(p, G2, T2, 5.0, "burel", "forro_burel", A2, None, "ns", vira=True)
    # rolo na beira do rosto
    b = G2[0].copy()
    n = normais_da_grade(G2)[0] * -1
    b = b + n * 1.5
    if cheia:
        tubo(p, b, 6.0, 6.0, 6, "capuz", "burel", ref=(0, 1, 0), us=(0, .10), tampas=(False, False), voltas=.5)
    p.fim()
    # bico: nasce na nuca já caindo e segue a palha
    q = Peca(60)
    C = curva(BICO, 60)
    s = np.linspace(0, 1, 60)
    larg = PchipInterpolator([0, .10, .30, .55, .80, .95, 1.0], [66, 62, 44, 31, 24, 15, 6])(s)
    fundo = larg * np.interp(s, [0, .15, .4, 1], [.45, .55, .62, .70])
    tg = np.gradient(C, axis=0)
    tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    nb = np.stack([0 * s, -tg[:, 2], tg[:, 1]], -1)            # para fora, no plano do meio
    for _ in range(40):                                       # a face de baixo a 18 da palha lisa (12 da crista)
        pior = 0
        for x in (-.8, -.4, 0, .4, .8):
            e = C - nb * (fundo * math.sqrt(1 - x * x))[:, None] + np.stack([larg * x, 0 * s, 0 * s], -1)
            for i in range(14, 60):
                h = obst.arv["capa"].find_nearest(e[i].tolist(), 60)
                if h[0] is None:
                    continue
                d = (e[i] - np.array(h[0])) @ nb[i]
                d = math.copysign(h[3], d)
                if d < 12:
                    C[i] += nb[i] * (12 - d) * .4
                    pior = max(pior, 12 - d)
        C[14:-1] = .25 * C[13:-2] + .5 * C[14:-1] + .25 * C[15:]
        if pior < .3:
            break
    ks = np.array([0, .06, .14, .22, .31, .40, .50, .60, .70, .80, .89, .96, 1.0]) if cheia else np.array([0, .10, .22, .36, .52, .70, .86, .97])
    P = np.stack([np.interp(ks, s, C[:, k]) for k in range(3)], -1)
    P[:, 0] += 6 * np.sin(ks * 4.0) * ks                       # não é uma régua
    tubo(q, P, np.interp(ks, s, larg), np.interp(ks, s, fundo), 12 if cheia else 8, "bico", "burel", ref=(0, -1, -.4), tampas=(False, True), ab=True, fase=-math.pi / 2)
    # v espelhado: metade da volta
    for i, t in enumerate(q.uv):
        x, y, w, h = REG["bico"]
        v = (t[:, 1] - y - 1.5) / (h - 3)
        q.uv[i] = np.stack([t[:, 0], y + 1.5 + (h - 3) * (1 - np.abs(2 * v - 1))], -1)
    q.fim()
    # a boca do tubo entra no capuz: a costura não abre fresta
    from mathutils.bvhtree import BVHTree
    arv = BVHTree.FromPolygons(p.co.reshape(-1, 3).tolist(), np.arange(len(p.co) * 3).reshape(-1, 3).tolist())
    c = np.array([0, -34, 1500.0])
    for t, k in np.argwhere(q.ab[..., 0] < 1e-4):
        h = np.array(arv.find_nearest(q.co[t, k].tolist())[0])
        d = c - h
        q.co[t, k] = h + d / np.linalg.norm(d) * 4.0
    return {"capuz": p, "bico": q}


# ==========================================================================
# Escada (Z para cima; origem no montante de dentro, à altura da mão direita, 930; o outro montante em +X local)
# ==========================================================================
ESCADA = dict(alto=2050.0, pega=930.0, entre=258.0, degraus=(190, 500, 810, 1120, 1430, 1740), remendo=1430)


def escada(versao, obst=None):
    cheia = versao == "cheia"
    p = Peca(35)
    E = ESCADA
    z = lambda s: s - E["pega"]  # noqa: E731
    # montante: 42 no plano da escada, 28 de fundo
    for x0, fx, torto in ((0.0, 0, 5.0), (E["entre"], 1, -6.0)):
        ks = [0, 520, 1030, 1540, 2050] if cheia else [0, 1030, 2050]
        q = [np.array([x0 + torto * math.sin(s / 2050 * math.pi) * (0 if x0 == 0 else 1), 0, z(s)]) for s in ks]
        for i, (a, b) in enumerate(zip(q[:-1], q[1:])):
            c = (.65, .0) if i % 2 else (.0, .65)
            if not cheia:
                c = (1.0, 0) if i % 2 else (0, 1.0)
            _montante(p, a, b, c, fx, 3.0 if cheia else 0, (i == 0, i == len(q) - 2))
    for i, s in enumerate(E["degraus"]):
        r = 14.0 * (1 + .06 * math.sin(i * 2.3))
        dz = 5 * math.sin(i * 1.9)
        C = [(6, 0, z(s) - dz), (E["entre"] - 6, 0, z(s) + dz)]
        if cheia:
            C = [(-27, 0, z(s) - dz), (6, 0, z(s) - dz), (E["entre"] / 2, 2, z(s) - 1), (E["entre"] - 6, 0, z(s) + dz), (E["entre"] + 27, 0, z(s) + dz)]
        g = Peca(60)
        tubo(g, C, r, r, 8 if cheia else 4, "tabua", "madeira_clara", ref=(0, 1, 0), us=(.1 * (i % 3), .1 * (i % 3) + .38), tampas=(cheia, cheia), topo="topo", fase=math.pi / 4)
        p = p + g.fim() if isinstance(p.co, np.ndarray) else p.fim() + g.fim()
    # remendo: corda de palha em volta do degrau
    c = Peca(60)
    s, m = E["remendo"], E["entre"] / 2 + 14
    if cheia:
        n, L = 7, 110.0
        xs, rr = [], []
        for i in range(n):
            x = m - L / 2 + L * i / n
            xs += [x + 1.0, x + L / n / 2]
            rr += [18.5, 22.5]
        xs.append(m + L / 2)
        rr.append(17)
        G = np.array([(x, 1, z(s) - 1) for x in xs])
        tubo(c, G, rr, rr, 8, "corda", "junco", ref=(0, 1, 0), us=(0, 1.0), tampas=(True, True))
        # cada volta lê a corda ao comprido: u em volta, v atravessado
        for i, t in enumerate(c.co):
            x = t[:, 0]
            k = math.floor((x.mean() - (m - L / 2)) / (L / n))
            v = np.clip((x - (m - L / 2)) / (L / n) - k, 0, 1)
            a = np.arctan2(t[:, 2] - z(s), t[:, 1]) / (2 * math.pi)
            a = np.where(a < a.max() - .5, a + 1, a) % 2
            c.uv[i] = px("corda", .05 + .30 * a, v)
    else:
        G = np.array([(m - 55, 0, z(s)), (m + 55, 0, z(s))])
        tubo(c, G, 22, 22, 5, "corda", "junco", ref=(0, 1, 0), us=(0, .3), tampas=(True, True), voltas=1.0)
        for i, t in enumerate(c.co):
            a = np.arctan2(t[:, 2] - z(s), t[:, 1]) / (2 * math.pi)
            a = np.where(a < a.max() - .5, a + 1, a)
            c.uv[i] = px("corda", .05 + .30 * a, np.clip((t[:, 0] - m + 55) / 110, 0, 1))
    return {"escada": p, "remendo": c.fim()}


def _montante(p, a, b, us, faixa, ch, tampas):
    h, w = np.array([21.0, 0, 0]), np.array([0, 14.0, 0])
    q = Peca(35)
    prancha(q, a, b, h, w, us=us, faixa=faixa, chanfro=ch, tampas=False)
    for c, sinal, tem in ((a, -1, tampas[0]), (b, 1, tampas[1])):
        if tem:
            e = [c + h * x + w * y for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            q.quad(e if sinal > 0 else e[::-1], [px("topo", *t) for t in ((.05, .05), (.95, .05), (.95, .7), (.05, .7))], "madeira_clara")
    for k in ("co", "uv", "cor", "ab"):
        getattr(p, k).extend(getattr(q, k))


# ==========================================================================
# Quem leva o quê, e o osso de cada peça
# ==========================================================================
C_ = "sec_capa"


def pesos(nome, P, painel_t=None):
    """{osso: peso por canto} de uma peça já no lugar, em T-pose (P em mm)."""
    z, x = P[..., 2], P[..., 0]
    um = np.ones(P.shape[:-1])
    H = "mixamorig:Head"
    if nome == "chapeu":
        return {H: um}
    if nome == "veu":
        h = .12 + .88 * liso(1385, 1465, z)
        return {H: h, C_: 1 - h}
    if nome in ("tabuleiro", "pao", "rolo", "novelo", "cabo", "ferro", "escada", "remendo"):
        return {"sec_arma": um}
    if nome == "correia":
        w = liso(1050, 1250, z)
        return {"sec_arma": 1 - w, C_: w}
    if nome == "capuz":
        w = liso(1428, 1376, z)
        return {H: 1 - w, C_: w}
    if nome == "bico":
        w, t = liso(1500, 1400, z), liso(1400, 1320, z)
        return {H: 1 - w, C_: w * (1 - t), "sec_capa_T": w * t}
    if nome in ("avental_pala", "franja"):
        return queda(P)
    if nome == "avental_aba":
        w = liso(1180, 1080, z)
        return {C_: 1 - w, "sec_linho": w}
    raise KeyError(nome)


def queda(P):
    """O tampo é rígido; a queda leva até 60% do painel mais próximo. O couro e a franja de palha usam a mesma conta: andam juntos."""
    x, y, z = np.moveaxis(P, -1, 0)
    w = .60 * liso(1325, 1190, z)
    g = np.degrees(np.arctan2(np.abs(x), -y))                 # 0 frente, 180 costas
    lado = liso(28, 60, g) * liso(150, 118, g)
    tras = liso(118, 150, g)
    d = liso(-40, 40, x)
    return {"sec_capa": 1 - w * (lado + tras), "sec_capa_E": w * lado * d, "sec_capa_D": w * lado * (1 - d), "sec_capa_T": w * tras}


QUEM = {"aldara": ("veu", "chapeu", "tabuleiro"), "rui": ("avental", "malho"), "telo": ("capuz", "escada")}
NA_MAO = ("cabo", "ferro", "escada", "remendo")


def pecas_de(quem, versao, obst, arma):
    """{nome: Peca} no lugar. `arma` = descanso de `sec_arma` (4 x 4, m)."""
    out = {}
    for n in QUEM[quem]:
        r = globals()[n](versao, obst)
        out.update(r if isinstance(r, dict) else {n: r})
    for n in out:
        if n in NA_MAO:
            out[n].mover(arma[:3, :3], arma[:3, 3] * 1000)
    return out
