"""Capa de junco do Lacaio do Ermo (mm, T-pose com os painéis em repouso).

A capa é escrita em (u, s): u = 0..1 em volta (da borda esquerda dele do V da frente até a
direita, passando pelas costas) e s = distância nominal a partir da gola (mm, medida pelo lado).
Duas camadas de feixes; cada feixe repete uma de três tiras de textura por camada (TIRAS), às
vezes espelhada. A malha baixa e a alta saem das MESMAS funções, então casam no bake.
"""
import math

import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

from campo import curva, gauss, liso, nuvem, quadro

RG = np.random.default_rng

GOLA = dict(r=(75, 75, 75), z=(1385, 1345, 1385))            # lado, frente, costas
QUEBRA = dict(r=(215, 150, 165), z=(1335, 1300, 1330))
CIMA = dict(r=(285, 205, 235), z=(1185, 1175, 1165))
# desvio do design: 1045 -> 1080 de lado. O úmero do rig tem 231 (e não 285): com 1045 a
# beirada cobria o cotovelo e o antebraço furava o painel ao dobrar.
BAIXO = dict(r=(330, 240, 270), z=(1080, 1075, 1065))
# terceira camada, só no elite (capa_variantes.py): sai da gola quase plana e só dobra perto da ponta
ASA = dict(quebra=((380, 158, 176), (1333, 1327, 1360)), ponta=((460, 200, 250), (1235, 1238, 1240)))
L_CIMA, S_BAIXO, L_BAIXO = 315.0, 205.0, 432.0
AMARRA = (110.0, 215.0, 354.0)                              # a de baixo sobe com a beirada
V_MEIO = 90.0                                               # meia abertura do V na beirada
V_S0 = 42.0
CORTE = 115.0                                               # graus
L_ASA, AMARRA_ASA, V_ASA = 415.0, (130.0, 270.0), 128.0     # comprimento, cordas e meia abertura do V na beirada


def _perfil(chave, k):
    """Curva (r, z) da camada em uma direção k (0 lado, 1 frente, 2 costas), por comprimento."""
    g = np.array([GOLA["r"][k], GOLA["z"][k]], float)
    q = np.array([QUEBRA["r"][k], QUEBRA["z"][k]], float)
    e = np.array([CIMA["r"][k], CIMA["z"][k]], float)

    def herm(a, ta, b, tb, n=120):
        t = np.linspace(0, 1, n)[:, None]
        L = np.linalg.norm(b - a)
        ta, tb = np.array(ta, float) / np.linalg.norm(ta) * L, np.array(tb, float) / np.linalg.norm(tb) * L
        return (2 * t ** 3 - 3 * t ** 2 + 1) * a + (t ** 3 - 2 * t ** 2 + t) * ta + (-2 * t ** 3 + 3 * t ** 2) * b + (t ** 3 - t ** 2) * tb
    if chave == "asa":
        (rq, zq), (re, ze) = ASA["quebra"], ASA["ponta"]
        q, e = np.array([rq[k], zq[k]], float), np.array([re[k], ze[k]], float)
        c = np.vstack([herm(g, (1, -.03), q, (.93, -.36))[:-1], herm(q, (.93, -.36), e, (.50, -.87))])
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        fim = c[-1] + (c[-1] - c[-6]) / np.linalg.norm(c[-1] - c[-6]) * 60
        return np.append(s / s[-1] * L_ASA, L_ASA + 60), np.vstack([c, fim])
    tq = (.80, -.62)
    c = np.vstack([herm(g, (1, -.12), q, tq)[:-1], herm(q, tq, e, (.38, -.92))])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    s = s / s[-1] * L_CIMA
    if chave == "cima":
        # continua reto além da beirada, para as línguas compridas
        fim = c[-1] + (c[-1] - c[-6]) / np.linalg.norm(c[-1] - c[-6]) * 60
        return np.append(s, s[-1] + 60), np.vstack([c, fim])
    i = int(np.argmin(np.abs(s - S_BAIXO)))
    t = c[i + 3] - c[i - 3]
    t /= np.linalg.norm(t)
    ini = c[i] + np.array([t[1], -t[0]]) * 9.0                 # nasce dentro da folha de cima
    meio = e + np.array([-31.0, 0.0])
    fim = np.array([BAIXO["r"][k], BAIXO["z"][k]], float)
    tm = (.62, -.78)                                       # estufa cedo e cai: peso, e não sino
    b = np.vstack([herm(ini, t, meio, tm)[:-1], herm(meio, tm, fim, (.44, -.90))])
    sb = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(b, axis=0), axis=1))])
    sb = S_BAIXO + sb / sb[-1] * (L_BAIXO - S_BAIXO)
    x = b[-1] + (b[-1] - b[-6]) / np.linalg.norm(b[-1] - b[-6]) * 60
    return np.append(sb, sb[-1] + 60), np.vstack([b, x])


_PERF = {c: [_perfil(c, k) for k in range(3)] for c in ("cima", "baixo", "asa")}


def meio_v(s, cam="cima"):
    """Meia abertura do V (mm em x) na distância s."""
    if cam == "asa":                                        # cintura: o V da asa abre mais e mais cedo
        return V_ASA * np.clip((s - 20) / (L_ASA - 20), 0, 1.15) ** .8 + 1.0
    return V_MEIO * np.clip((s - V_S0) / (L_BAIXO - V_S0), 0, 1.15) + 1.0


def ponto(cam, th, s):
    """Superfície lisa da camada: th em radianos a partir da frente (+ = esquerda dele)."""
    th, s = np.broadcast_arrays(np.asarray(th, float), np.asarray(s, float))
    si, co = np.sin(th), np.cos(th)
    rz = [np.stack([np.interp(s, p[0], p[1][:, j]) for j in range(2)]) for p in _PERF[cam]]
    fr = co > 0
    rl, zl = rz[0]
    rf, zf = np.where(fr, rz[1][0], rz[2][0]), np.where(fr, rz[1][1], rz[2][1])
    # ondulação larga: a beirada não é um círculo perfeito
    k = liso(120, 420, s)
    on = k * (4.5 * np.sin(3 * th + .7) + 3.0 * np.sin(5 * th + 2.1) + 2.0 * np.sin(8 * th - .4))
    if cam == "asa":                                        # planta de asa: cheia nos quartos, com cintura na frente e nas costas
        on = on * .5
        rf = rf * (1 + liso(60, 300, s) * np.where(fr, .20, .34) * np.sin(2 * th) ** 2 - liso(60, 300, s) * np.where(fr, .05, -.02) * co ** 8)
    x = (rl + on) * si
    y = -(rf + on) * co
    z = zl * si ** 2 + zf * co ** 2 + k * 3.0 * np.sin(4 * th + 1.3)
    if cam == "asa":                                        # covinha para o queixo, quando ele abaixa a cabeça no golpe
        z = z - (27.0 * liso(20, 85, s) * (1 - liso(190, 300, s)) + 20.0 * liso(90, 165, s) * (1 - liso(200, 300, s))) * np.clip(co * 1.15, 0, 1)
    # folga sobre a cabeça do úmero (rig: junta em x 166, z 1298), que sobe com o braço à frente
    if cam == "cima":
        o = 7.0 * si ** 4 * liso(70, 140, s) * (1 - liso(230, 320, s))
        x, z = x + o * .55 * np.sign(si), z + o * .85
    return np.stack([x, y, z], -1)


def theta_v(cam, s):
    """Ângulo da borda do V em cada s."""
    s = np.asarray(s, float)
    r = np.interp(s, _PERF[cam][0][0], _PERF[cam][0][1][:, 0])
    return np.arcsin(np.clip(meio_v(s, cam) / r, 0, .9))


def th_de(cam, u, s):
    tv = theta_v(cam, s)
    return tv + np.asarray(u) * (2 * math.pi - 2 * tv)


def normal(cam, th, s):
    e, d = 2e-3, .6
    a = ponto(cam, th + e, s) - ponto(cam, th - e, s)
    b = ponto(cam, th, s + d) - ponto(cam, th, s - d)
    n = np.cross(a, b)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    p = ponto(cam, th, s)
    fora = np.stack([p[..., 0], p[..., 1], 0 * p[..., 2] + 60], -1)
    return n * np.sign((n * fora).sum(-1, keepdims=True))


# --------------------------------------------------------------------------
# Feixes
# --------------------------------------------------------------------------
class Feixe:
    def __init__(self, cam, a, b, tira, vira, L, linguas, painel, desce=(0, 0)):
        self.cam, self.a, self.b, self.tira, self.vira = cam, a, b, tira, vira
        self.L, self.linguas, self.painel, self.desce = L, linguas, painel, desce
        self.fe = self.fd = None


def _partes(n, rg, a=0.0, b=1.0):
    w = 1 + rg.uniform(-.10, .10, n)
    return a + (b - a) * np.concatenate([[0], np.cumsum(w) / w.sum()])


def _linguas(rg, n, L):
    """Fendas (ápices) e pontas de um feixe: corte reto e oblíquo, de faca."""
    ap = L - rg.uniform(24, 58, n - 1)
    pontas = []
    for _ in range(n):
        m = L + rg.uniform(-17, 17)
        ob = rg.uniform(4, 11) * rg.choice([-1, 1])
        pontas.append((m - ob, m + ob, rg.uniform(.07, .16), rg.uniform(.07, .16), rg.uniform(0, 3.5)))
    return ap, pontas


def feixes(versao="cheia", semente=11):
    n1, n2, nl = (22, 26, 3) if versao == "cheia" else (16, 20, 2)
    rg = RG(semente)
    out = {"cima": [], "baixo": []}

    def tiras(n):
        t, ant = [], -1
        for _ in range(n):
            k = int(rg.choice([q for q in range(3) if q != ant]))
            t.append(k)
            ant = k
        return t
    us = _partes(n1, rg)
    for a, b, t in zip(us[:-1], us[1:], tiras(n1)):
        out["cima"].append(Feixe("cima", a, b, t, bool(rg.integers(2)), L_CIMA, _linguas(rg, nl, L_CIMA + rg.uniform(-6, 6)), "cima"))
    # camada de baixo: três folhas, com sobreposição de 30 nos cortes de trás
    tv = float(theta_v("baixo", L_BAIXO - 60))
    uc = (math.radians(CORTE) - tv) / (2 * math.pi - 2 * tv)
    du = 15.0 / 1700.0
    nlat = 9 if versao == "cheia" else 7
    ts = tiras(n2)
    j = 0
    for painel, a, b, n in (("E", 0.0, uc + du, nlat), ("T", uc - du, 1 - uc + du, n2 - 2 * nlat), ("D", 1 - uc - du, 1.0, nlat)):
        us = _partes(n, rg, a, b)
        for i in range(n):
            de = (0, 0)
            if painel == "T":                     # a folha das costas entra por baixo das laterais
                de = (13.0 if i == 0 else 0, 13.0 if i == n - 1 else 0)
            out["baixo"].append(Feixe("baixo", us[i], us[i + 1], ts[j], bool(rg.integers(2)), L_BAIXO,
                                      _linguas(rg, nl, L_BAIXO + rg.uniform(-6, 6)), painel, de))
            j += 1
    # as fendas ENTRE feixes também variam, e são as mesmas dos dois lados
    for c in out.values():
        for f, g in zip(c, c[1:] + [None]):
            f.fd = f.L - rg.uniform(28, 60)
            if g is not None and g.painel == f.painel:
                g.fe = f.fd
        for f in c:
            if f.fe is None:
                f.fe = f.L - rg.uniform(28, 50)
    return out


_BOJO = {"cima": PchipInterpolator([0, 20, 62, 103, 110, 117, 163, 208, 215, 222, 262, 340], [0, 1, 3.5, -1.5, -2, -1.5, 5.5, -1.5, -2, -1.5, 3.5, 1.5]),
         "baixo": PchipInterpolator([205, 250, 295, 347, 354, 361, 395, 470], [0, 2, 4.5, -1.5, -2, -1.5, 3, 1]),
         "asa": PchipInterpolator([0, 20, 75, 123, 130, 137, 200, 263, 270, 277, 345, 475], [0, 1, 3, -1.5, -2, -1.5, 5, -1.5, -2, -1.5, 5, 2])}
_REL = {"cima": PchipInterpolator([0, 20, 62, 103, 117, 163, 208, 222, 262, 340], [4, 5, 7, 4.2, 4.2, 9, 5, 5, 9, 7.5]),
        "baixo": PchipInterpolator([205, 250, 295, 347, 361, 395, 470], [5, 7, 9, 5, 5, 9, 7.5]),
        "asa": PchipInterpolator([0, 20, 75, 123, 137, 200, 263, 277, 345, 475], [4, 5, 8, 5, 5, 12, 7, 7, 14, 12])}


def bojo(cam, s):
    """Aperta nas amarrações, estufa entre elas (mm na normal, somado à folha)."""
    return _BOJO[cam](np.asarray(s, float))


def relevo_feixe(cam, s):
    return _REL[cam](np.asarray(s, float))


def coroa(v):
    return 1 - np.abs(2 * np.asarray(v) - 1) ** 2.3


def pos(f, v, s, h=0.0, aba=0.0):
    """Ponto do feixe f em (v 0..1 na largura, s) com altura extra h (mm)."""
    v, s = np.broadcast_arrays(np.asarray(v, float), np.asarray(s, float))
    th = th_de(f.cam, f.a + (f.b - f.a) * v, s)
    d = f.desce[0] * (1 - v) + f.desce[1] * v
    alt = bojo(f.cam, s) + relevo_feixe(f.cam, s) * coroa(v) - d + h + aba
    return ponto(f.cam, th, s) + normal(f.cam, th, s) * alt[..., None]


def normal_feixe(f, v, s):
    """Normal da folha com o estufado do feixe (sem os talos); no vale, a do próprio feixe."""
    v = float(np.clip(v, .07, .93))
    e = .03
    a = pos(f, v + e, s) - pos(f, v - e, s)
    b = pos(f, v, s + 6.0) - pos(f, v, s - 6.0)
    n = np.cross(a, b)
    n /= np.linalg.norm(n)
    g = normal(f.cam, th_de(f.cam, f.a + (f.b - f.a) * v, s), s)
    return n if n @ g > 0 else -n


def fase_corda(n):
    """Passos de torção acumulados nos nós da amarração baixa: meio feixe, feixes, meio feixe."""
    return np.concatenate([[1.0], 2.0 * np.arange(1, n - 1), [2.0 * (n - 2) + 1.0]])


def espessura(s, cam="cima"):
    if cam == "asa":                                        # palha pesada: engrossa para a beira
        return np.interp(s, [0, 60, 130, 300, 415], [16, 13, 13, 17, 23])
    if cam == "cima":
        return np.interp(s, [0, 60, 200, 315], [18, 13, 12, 8])
    return np.interp(s, [205, 260, 432], [7, 10, 8])


# --------------------------------------------------------------------------
# Tiras: talos (altura e tom), iguais para todos os feixes que usam a mesma tira
# --------------------------------------------------------------------------
LARG_TIRA = 66.0
_TIRAS = {}


def tira(cam, k):
    """(v, s, altura mm, tom) em grade v x s; v em 0,55 mm, s em 1,0 mm."""
    if (cam, k) in _TIRAS:
        return _TIRAS[cam, k]
    rg = RG(100 + k + 10 * (cam == "baixo"))
    s0, s1 = (0, 345) if cam == "cima" else (200, 465)
    vs = np.linspace(0, LARG_TIRA, 121)
    ss = np.arange(s0, s1 + 1, 1.0)
    H = np.full((len(vs), len(ss)), -1.0)
    T = np.zeros_like(H)
    ties = [t for t in AMARRA if s0 < t < s1]
    for camada, base in enumerate((0.0, .75, 1.3)):
        n = (17, 13, 8)[camada]
        for i in range(n):
            c = (i + rg.uniform(.2, .8)) / n * LARG_TIRA
            r = rg.uniform(1.6, 2.5)
            cx = c + np.interp(ss, np.linspace(s0, s1, 5), np.cumsum(rg.normal(0, 1.1, 5)))
            cx = gaussian_filter1d(cx, 30, mode="nearest")
            alt = base + rg.uniform(-.3, .3) + gaussian_filter1d(rg.normal(0, 1, len(ss)), 25, mode="nearest") * 2.2
            for t in ties:                          # mergulha para dentro da amarração
                alt = alt - .9 * gauss(ss - t, 13)
            no = np.zeros(len(ss))
            for z in np.arange(s0 + rg.uniform(0, 80), s1, rg.uniform(70, 110)):
                no += gauss(ss - z, 1.6)
            tom = rg.normal(0, .07) + (rg.choice([-.22, .20]) if rg.random() < .15 else 0)
            fim = rg.uniform(s0 + 120, s1) if camada == 2 and rg.random() < .5 else s1 + 1
            d = (vs[:, None] - cx[None]) / (r * (1 + .10 * no))
            h = alt[None] + r * np.sqrt(np.clip(1 - d ** 2, 0, 1)) + .25 * no
            h = np.where((np.abs(d) < 1) & (ss[None] < fim), h, -1.0)
            m = h > H
            H[m] = h[m]
            T[m] = np.repeat((tom - .13 * no)[None], len(vs), 0)[m]
    H = gaussian_filter(np.maximum(H, -.8) - 2.0, (.55, .8))
    _TIRAS[cam, k] = (vs / LARG_TIRA, ss, H, T)
    return _TIRAS[cam, k]


def bordas_feixe(f):
    """(v das divisas, s dos ápices das fendas), com as duas laterais."""
    ap, pontas = f.linguas
    return np.linspace(0, 1, len(pontas) + 1), np.concatenate([[f.fe], ap, [f.fd]])


def recortar(f, v, s, dv, ds):
    """Encosta na borda da língua os pontos até uma célula além dela. Devolve (v, s, dentro)."""
    vs, aps = bordas_feixe(f)
    v, s = v.copy(), s.copy()
    ok = np.zeros(v.shape, bool)
    for k, (sa, sb, ia, ib, _) in enumerate(f.linguas[1]):
        a, b = vs[k], vs[k + 1]
        w = b - a
        m = (v >= a - 1e-9) & (v <= b + 1e-9)
        q, z = v[m], s[m]
        la = a + w * ia * np.clip((z - aps[k]) / (sa - aps[k]), 0, 1)
        lb = b - w * ib * np.clip((z - aps[k + 1]) / (sb - aps[k + 1]), 0, 1)
        fim = sa + (sb - sa) * np.clip((q - a) / w, 0, 1)
        dentro = (q >= la - dv) & (q <= lb + dv) & (z <= fim + ds)
        v[m] = np.where(dentro, np.clip(q, la, lb), q)
        s[m] = np.where(dentro, np.minimum(z, fim), z)
        ok[m] |= dentro
    return v, s, ok


def _lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


COR = {k: _lin(h) for k, h in dict(crista="#A39C86", meio="#928C78", vale="#4E4A3F", dentro="#3C3930", amarracao="#6E6857", ponta="#B8B096").items()}


def alta(versao="cheia", fino=1.0):
    """Malha alta da capa: (V, F, cor linear por vértice)."""
    partes = []
    todos = feixes(versao)
    for cam, lista in todos.items():
        for f in lista:
            tv, ts, H, T = tira(cam, f.tira)
            s0 = 6.0 if cam == "cima" else S_BAIXO
            s1 = f.L + 24
            nv, ns = int(104 / fino), int((s1 - s0) / (1.6 * fino))
            vv, sg = np.meshgrid(np.linspace(0, 1, nv), np.linspace(s0, s1, ns), indexing="ij")
            vv, sg, ok = recortar(f, vv, sg, .98 / nv, .98 * (s1 - s0) / ns)
            vt = 1 - vv if f.vira else vv
            ci = [vt * (len(tv) - 1), sg - ts[0]]
            h = map_coordinates(H, ci, order=1, mode="nearest")
            tom = map_coordinates(T, ci, order=1, mode="nearest")
            # a ponta de cada língua abre um pouco
            aba = np.zeros_like(vv)
            vs, _ = bordas_feixe(f)
            for k, p in enumerate(f.linguas[1]):
                m = (vv >= vs[k]) & (vv <= vs[k + 1])
                aba[m] = (p[4] * np.clip((sg - (p[0] - 50)) / 50, 0, 1.3) ** 2)[m]
            P = pos(f, vv, sg, h, aba)
            q = ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]
            N = nv * ns
            idx = np.arange(N).reshape(nv, ns)
            i, j = np.nonzero(q)
            a, b, c, d = idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]
            F = np.concatenate([np.stack([a, c, b], 1), np.stack([a, d, c], 1)])
            # espessura: folha de dentro + parede em toda a volta
            n = normal(cam, th_de(cam, f.a + (f.b - f.a) * vv, sg), sg)
            I = pos(f, vv, sg, -espessura(sg, cam) - 1, aba) - n * (relevo_feixe(cam, sg) * coroa(vv))[..., None] * .35
            e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]).astype(np.int64)
            bd = e[~np.isin(e[:, 0] * 2 * N + e[:, 1], e[:, 1] * 2 * N + e[:, 0])]
            Fp = np.concatenate([np.stack([bd[:, 1], bd[:, 0], bd[:, 0] + N], 1), np.stack([bd[:, 1], bd[:, 0] + N, bd[:, 1] + N], 1)])
            # cor: vale escuro entre feixes e entre talos, talo claro ou escuro, ponta cortada clara
            al = np.clip((h + 2.6) / 4.2, 0, 1)
            w = ((al ** 1.4 * .92 + .08) * (.25 + .75 * np.clip(coroa(vv) * 1.55, 0, 1)))[..., None]
            C = (COR["vale"] * (1 - w) + (COR["meio"] * .45 + COR["crista"] * .55) * w) * (1 + tom[..., None])
            C = C.reshape(-1, 3)
            Ci = np.broadcast_to(COR["dentro"], C.shape).copy()
            borda = np.zeros(N, bool)
            borda[bd.ravel()] = True
            C[borda & (sg.ravel() > s1 - 75)] = COR["ponta"] * .9
            FF = np.concatenate([F, F[:, ::-1] + N, Fp])
            us, inv = np.unique(FF, return_inverse=True)
            partes.append((np.concatenate([P.reshape(-1, 3), I.reshape(-1, 3)])[us], inv.reshape(-1, 3), np.concatenate([C, Ci])[us]))
    partes += amarras_altas(todos, fino) + talos(versao, todos, alta_=True)
    return somar(partes)


def somar(partes):
    base, Vs, Fs, Cs = 0, [], [], []
    for V, F, C in partes:
        Vs.append(V)
        Fs.append(np.asarray(F) + base)
        Cs.append(C)
        base += len(V)
    return np.vstack(Vs).astype(np.float32), np.vstack(Fs).astype(np.int32), np.vstack(Cs).astype(np.float32)


# --------------------------------------------------------------------------
# Amarrações (junco torcido em 3 fios) e gola trançada
# --------------------------------------------------------------------------
FAIXAS = [("cima", None, AMARRA[0]), ("cima", None, AMARRA[1]), ("baixo", "E", AMARRA[2]), ("baixo", "T", AMARRA[2]), ("baixo", "D", AMARRA[2])]


def linha_amarra(cam, painel, s, todos, por_feixe=1, alto=0.0):
    """Pontos da amarração (sobre as cristas) e normais, para uma folha."""
    P, N = [], []
    fs = [f for f in todos[cam] if painel in (None, f.painel)]
    for k, f in enumerate(fs):
        vs = ([0.0] if k == 0 else []) + list((np.arange(por_feixe) + .5) / por_feixe) + ([1.0] if k == len(fs) - 1 else [])
        for v in vs:
            d = f.desce[0] * (1 - v) + f.desce[1] * v
            th = th_de(cam, f.a + (f.b - f.a) * v, s)
            n = normal(cam, th, s)
            P.append(ponto(cam, th, s) + n * float(bojo(cam, s) + relevo_feixe(cam, s) * coroa(np.clip(v, .28, .72)) - d + alto))
            N.append(n)
    return np.array(P), np.array(N)


def corda(P, N, meia, alto, fase, fios=3, nw=22, passo=1.3):
    """Fios torcidos deitados sobre a linha P (normais N): campo de altura."""
    c = curva(np.c_[P, N, fase], passo)
    c, n, a = c[:, :3], c[:, 3:6], c[:, 6]                       # a = passos de torção
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    b = np.cross(n, t)
    w = np.linspace(-meia, meia, nw)
    R = meia * .56
    h = np.full((len(a), nw), -2.0)
    tom = np.zeros_like(h)
    for j in range(fios):
        f = 2 * math.pi * (a + j / fios)
        d = (w[None] - ((meia - R) * np.sin(f))[:, None]) / R
        g = ((alto - R * .8) * (.5 + .5 * np.cos(f)))[:, None] + R * .8 * np.sqrt(np.clip(1 - d ** 2, 0, 1))
        g = g + .28 * np.cos((d * 3.2 + a[:, None] * 2.5 + j) * math.pi)      # cada fio é feito de talos
        g = np.where(np.abs(d) < 1, g, -2.0)
        m = g > h
        h[m] = g[m]
        tom[m] = np.repeat((.10 * np.sin(f * .5 + j))[:, None], nw, 1)[m]
    h[:, [0, -1]] = -2.5
    V = (c[:, None] + b[:, None] * w[None, :, None] + n[:, None] * h[..., None]).reshape(-1, 3)
    idx = np.arange(len(V)).reshape(-1, nw)
    q = [idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()]
    F = np.concatenate([np.stack([q[0], q[1], q[2]], 1), np.stack([q[0], q[2], q[3]], 1)])
    k = np.clip((h + 1.0) / (alto + 1.0), 0, 1)[..., None]
    C = ((COR["amarracao"] * (.35 + .85 * k)) * (1 + tom[..., None])).reshape(-1, 3)
    if (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * n[F[:, 0] // nw]).sum() < 0:
        F = F[:, ::-1]
    return V, F, C


def amarras_altas(todos, fino):
    out = []
    for cam, painel, s in FAIXAS:
        P, N = linha_amarra(cam, painel, s, todos, 3, -.5)
        nf = (len(P) - 2) // 3
        fase = np.concatenate([[1.0], (np.arange(3 * nf) + .5) / 3 * 2 + 1.0, [2.0 * nf + 1.0]])
        out.append(corda(P, N, 7.0, 5.5, fase, passo=1.3 * fino))
    return out


def gola_linha(n=90, dz=1.0):
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    return ponto("cima", th, np.zeros(n)) + [0, 0, dz], th


def gola_campo(P):
    """Rolo de 22 x 16 na boca da capa."""
    c, _ = gola_linha(200)
    d = P - c[(i := cKDTree(c).query(P, workers=3)[1])]
    r = np.hypot(d[:, 0], d[:, 1]) * np.sign((d[:, :2] * c[i, :2]).sum(1))
    return (np.sqrt((r / 8.0) ** 2 + (d[:, 2] / 11.0) ** 2) - 1) * 8.0


def gola_alta(P):
    """O mesmo rolo, trançado em 3 fios."""
    c, _ = gola_linha(400)
    c = np.vstack([c, c[:1]])
    a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    ra = c / np.linalg.norm(c * [1, 1, 0], axis=1, keepdims=True) * [1, 1, 0]
    d = np.full(len(P), 50.0, np.float32)
    for j in range(3):
        f = 2 * math.pi * (a / (a[-1] / 12) + j / 3)
        p = c + ra * (2.8 * np.cos(f))[:, None] + np.c_[0 * a, 0 * a, 5.2 * np.sin(f)]
        d = np.minimum(d, nuvem(P, p[:-1], np.full(len(a) - 1, 5.6), k=2))
    return d + .25 * np.sin(P[:, 2] * 2.6 + np.arctan2(P[:, 1], P[:, 0]) * 60)


# --------------------------------------------------------------------------
# Talos soltos
# --------------------------------------------------------------------------
def talos(versao, todos, alta_=False, n=20):
    if versao != "cheia":
        return []
    rg = RG(33)
    out = []
    for k in range(n):
        cam = "cima" if k % 5 < 2 else "baixo"
        f = todos[cam][int(rg.integers(len(todos[cam])))]
        v, vaz = rg.uniform(.15, .85), rg.uniform(-.06, .06)
        s0, s1 = f.L - rg.uniform(60, 75), f.L + rg.uniform(8, 26)
        s = np.linspace(s0, s1, 3)
        P = pos(f, v + vaz * np.array([0, .4, 1]), s, np.array([-2.0, 2.2, 3.0]))
        r = rg.uniform(1.9, 2.5)
        lados = 10 if alta_ else 3
        t, nn, bb = quadro(P, normal(cam, th_de(cam, f.a + (f.b - f.a) * v, s1), s1))
        V, F = [], []
        for i in range(3):
            for j in range(lados):
                a = 2 * math.pi * j / lados + math.pi / 2
                V.append(P[i] + r * (nn[i] * math.sin(a) + bb[i] * math.cos(a)) + (t[i] * 2.5 * math.cos(a) if i == 2 else 0))
        for i in range(2):
            for j in range(lados):
                a, b = i * lados + j, i * lados + (j + 1) % lados
                F += [(a, b, b + lados), (a, b + lados, a + lados)]
        F += [(2 * lados, 2 * lados + j, 2 * lados + j + 1) for j in range(1, lados - 1)]
        F += [(0, j + 1, j) for j in range(1, lados - 1)]
        V, F = np.array(V), np.array(F)
        a, b, c = V[F[:, 0]] - P[1], V[F[:, 1]] - P[1], V[F[:, 2]] - P[1]
        if np.einsum("ij,ij->i", a, np.cross(b, c)).sum() < 0:
            F = F[:, ::-1]
        C = np.tile(COR["crista"] * rg.uniform(.85, 1.1), (len(V), 1))
        out.append((V, F, C) if alta_ else (V, F, C, (f, v, s0, s1)))
    return out


def mestres(U):
    """Tiras planas para assar o que se repete: seis tiras de feixe e a corda. Cada item:
    (nome, V, F, cor da alta; 4 cantos e UV do retângulo baixo). Ficam a 2 m do corpo."""
    out = []
    i = 0
    for cam in ("cima", "baixo"):
        for k in range(3):
            tv, ts, H, T = tira(cam, k)
            x = 2000 + i * 90 + tv * LARG_TIRA
            X, Z = np.meshgrid(x, ts, indexing="ij")
            h = map_coordinates(H, np.meshgrid(np.arange(len(tv)), np.arange(len(ts)), indexing="ij"), order=1)
            V = np.stack([X, -h, 1400 - (Z - ts[0])], -1).reshape(-1, 3)
            al = np.clip((h + 2.6) / 4.2, 0, 1)
            vale = np.clip(coroa(np.broadcast_to(tv[:, None], h.shape)) * 1.55, 0, 1)
            w = ((al ** 1.4 * .92 + .08) * (.25 + .75 * vale))[..., None]
            C = ((COR["vale"] * (1 - w) + (COR["meio"] * .45 + COR["crista"] * .55) * w) * (1 + T[..., None])).reshape(-1, 3)
            idx = np.arange(h.size).reshape(h.shape)
            a, b, c, d = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()
            F = np.concatenate([np.stack([a, c, b], 1), np.stack([a, d, c], 1)])
            z0, z1 = 1400.0, 1400.0 - (ts[-1] - ts[0])
            Vb = np.array([[x[0], 0, z0], [x[0], 0, z1], [x[-1], 0, z1], [x[-1], 0, z0]])
            zona = f"tira_{cam}_{k}"
            uvb = [np.array(U.px(zona, u, v)) / 1024 for u, v in ((0, 0), (0, 1), (1, 1), (1, 0))]
            out.append((f"mestre_{zona}", V, F, C, Vb, uvb))
            i += 1
    n = 8
    p = np.c_[2000 + np.arange(n) * 67.0, np.zeros(n), np.full(n, 1000.0)]
    V, F, C = corda(p, np.tile([0, -1.0, 0], (n, 1)), 7.0, 5.5, np.arange(n) * 2.0, passo=.8)
    if V[-1, 2] < V[0, 2]:                                 # v = 0 embaixo, como na malha baixa
        lo, hi = 1007.0, 993.0
    else:
        lo, hi = 993.0, 1007.0
    x1 = p[-1, 0]
    Vb = np.array([[2000, 0, lo], [x1, 0, lo], [x1, 0, hi], [2000, 0, hi]])
    if lo > hi:
        Vb = Vb[[0, 3, 2, 1]]
        q = ((0, 0), (0, 1), (1, 1), (1, 0))
    else:
        q = ((0, 0), (1, 0), (1, 1), (0, 1))
    out.append(("mestre_corda", V, F, C, Vb, [np.array(U.px("corda", *c)) / 1024 for c in q]))
    return out
