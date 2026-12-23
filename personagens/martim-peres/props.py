"""Props do Martim Peres (setor Props): forcado de um galho só e chapéu de palha de aba larga. Ver props.md.

    import props
    ob = props.forcado("cheia")          # ou "leve"
    props.posicionar(ob, arm, "sec_arma")
    ch = props.chapeu("cheia"); props.posicionar(ch, arm, "sec_chapeu", props.matriz_chapeu(centro_mm))

FORCADO, referencial (metros): origem = eixo do cabo no centro da palma DIREITA na pose parada (440 mm do pé);
+Z = ao longo do cabo, do pé para os dentes; +X = lado para onde os dentes curvam (para cima); +Y = dente direito.
CHAPÉU: origem = centro da copa, no plano em que ela encontra a aba; +Z para cima; -Y = frente.

No código, `s` = mm a partir do pé do cabo. Sem metal. A fita da Aldonça é de vestir: não está aqui.
Rodar `python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png.
"""
import importlib.util
import math
import pathlib
import sys

import bpy  # noqa: F401  (carrega o mathutils)
import numpy as np
from mathutils import Matrix, Vector

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
import props_base as B                                                       # noqa: E402
from blender_lib import carregar_design, material                            # noqa: E402


def _chapeu_comum():
    """`camponeses/comum/chapeu.py` direto do arquivo: não puxa o resto do pacote."""
    nome = "comum_chapeu"
    if nome not in sys.modules:
        sp = importlib.util.spec_from_file_location(nome, AQUI.parent / "camponeses" / "comum" / "chapeu.py")
        sys.modules[nome] = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(sys.modules[nome])
    return sys.modules[nome]


CH = _chapeu_comum()

# ==========================================================================
# Medidas do design (mm)
# ==========================================================================
TOTAL, ORIGEM_S = 1700.0, 440.0
PEGA = (120.0, 1000.0)                       # onde as mãos correm: madeira escura e lisa
AXILA_E, AXILA_D = 1407.0, 1427.0            # o galho esquerdo nasce mais baixo que o direito
NOS = ((655.0, 112.0, 8.2), (1178.0, -38.0, 7.0))        # nós de galho cortado: (s, graus a partir de +X, raio)
CASCA = (1356.0, 1397.0)                     # o trecho que ninguém raspou, por cima, do lado esquerdo

PEGAS = {"parada": {"direita": 440.0, "esquerda": 893.0},
         "andar_correr": {"direita": 440.0, "esquerda": 880.0},
         "ataque_recuo": {"direita": 180.0, "esquerda": 620.0},
         "ataque_erguido": {"direita": 180.0, "esquerda": 480.0},
         "ataque_no_acerto": {"direita": 180.0, "esquerda": 400.0}}

ZONAS = {"cabo": 0, "cabo_ponta": 1, "no_galho": 2, "no_corte": 3, "forquilha": 4, "dente_e": 5, "dente_m": 6, "dente_d": 7, "ponta": 8,
         "casca": 9, "casca_beira": 10, **CH.ZONAS}
SUPERFICIES = {"madeira": ("#B08F5E", 0.76, 0.0), "madeira__dentes": ("#BC9D6C", 0.70, 0.0), "palha": ("#CBA75C", 0.74, 0.0),
               "burel": ("#625B51", 0.95, 0.0)}


def _mats(m, *chaves):
    m = m or {}
    return {k: m.get(k) or material(k, *SUPERFICIES[k]) for k in chaves}


def _confere_versao(v):
    if v not in ("cheia", "leve"):
        raise ValueError(f"versao = {v!r}: use 'cheia' ou 'leve'")


# ==========================================================================
# Forcado: três eixos de galho (o cabo continua no dente do meio) e a pele que os junta
# ==========================================================================

class _Curva:
    """Curva suave (cúbica natural) por pontos (s, x, y, raio em x, raio em y): x, y e raios em função de s."""

    def __init__(self, pts):
        P = np.array(pts, float)
        self.s, self.V = P[:, 0], P[:, 1:]
        n, h = len(P), np.diff(P[:, 0])
        A, b = np.eye(n), np.zeros((n, P.shape[1] - 1))
        for i in range(1, n - 1):
            A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
            b[i] = 6 * ((self.V[i + 1] - self.V[i]) / h[i] - (self.V[i] - self.V[i - 1]) / h[i - 1])
        self.m, self.h = np.linalg.solve(A, b), h

    def __call__(self, s):
        s = np.asarray(s, float)
        i = np.clip(np.searchsorted(self.s, s) - 1, 0, len(self.h) - 1)
        h = self.h[i][..., None]
        a, c = (self.s[i + 1] - s)[..., None], (s - self.s[i])[..., None]
        dentro = np.clip(np.stack([a, c]), -60, None)
        a, c = dentro
        return (self.m[i] * a ** 3 + self.m[i + 1] * c ** 3) / (6 * h) + (self.V[i] / h - self.m[i] * h / 6) * a + (self.V[i + 1] / h - self.m[i + 1] * h / 6) * c


#               s, x, y, meia altura (x), meia largura (y)
_MEIO = _Curva([(0, 0, 0, 16.6, 17.6), (170, 1.2, 4.6, 16.0, 17.5), (420, 2.6, 10.6, 16.2, 17.4), (700, .8, 14.0, 15.8, 17.6),
                (960, -1.8, 11.8, 16.1, 17.1), (1180, -2.8, 6.4, 15.6, 16.4), (1330, -1.4, 1.6, 15.0, 15.2), (1400, .4, 1.4, 14.2, 13.4),
                (1455, 5, 4.4, 13.0, 12.2), (1530, 16.5, 6.2, 11.7, 11.6), (1605, 34.5, 1.8, 10.2, 9.9), (1660, 51, -3.0, 8.5, 8.7), (1700, 64.5, -4.6, 6.7, 6.9)])
_ESQ = _Curva([(1340, -1.4, -3, 10, 9), (1368, -.4, -10.5, 13.0, 11.6), (1395, .8, -23.5, 13.7, 13.0), (1425, 2.8, -41, 13.3, 13.2),
               (1470, 8, -66, 12.4, 12.1), (1512, 16.5, -90, 12.7, 12.5), (1548, 23.5, -105, 11.0, 10.8), (1610, 40, -121, 9.6, 9.8), (1674, 66, -130, 6.8, 6.5)])
_DIR = _Curva([(1350, -1.2, 6, 9, 9), (1384, .2, 13.5, 12.4, 11.6), (1412, 1.8, 25.5, 12.8, 12.6), (1440, 4.6, 40, 12.6, 12.2),
               (1490, 11, 65.5, 11.6, 11.2), (1545, 20.5, 93, 10.8, 10.9), (1600, 36, 113, 9.4, 9.6), (1664, 61, 128, 6.6, 6.7)])
_FIM = {"m": 1700.0, "e": 1674.0, "d": 1664.0}
_CUR = {"m": _MEIO, "e": _ESQ, "d": _DIR}
_INI = {"m": -1e9, "e": 1340.0, "d": 1350.0}


def _distancias(p):
    """Distância com sinal (mm) à pele de cada galho em (x, y, s)."""
    out = []
    for k, c in _CUR.items():
        if p[2] < _INI[k]:
            out.append(99.0)
            continue
        x, y, rx, ry = c(p[2])
        d = (c(p[2] + 2) - c(p[2] - 2)) / 4
        dx, dy = p[0] - x, p[1] - y
        fx, fy = 1 / math.hypot(1, d[0]), 1 / math.hypot(1, d[1])
        dx, dy = dx * fx, dy * fy                            # distância à curva inclinada, e não na horizontal
        r = math.hypot(dx, dy) or 1e-6
        out.append(r - 1 / math.hypot(dx / r / rx, dy / r / ry))
    return out


def _campo(p, k=9.0):
    """União macia dos três: a madeira engrossa no encontro, como cresce."""
    ds = sorted(_distancias(p))
    d = ds[0]
    for e in ds[1:]:
        h = max(k - abs(d - e), 0) / k
        d = min(d, e) - h * h * k * .25
    return d


def _raio_ate(o, d, longe=70.0):
    """Do ponto `o` (dentro) na direção `d`: onde a pele está."""
    o, d = Vector(o), Vector(d).normalized()
    a, passo = 0.0, 1.5
    while a < longe and _campo(o + d * a) < 0:
        a += passo
    lo, hi = max(a - passo, 0), a
    for _ in range(18):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if _campo(o + d * m) < 0 else (lo, m)
    return o + d * hi


def _dir(g):
    return Vector((math.cos(math.radians(g)), math.sin(math.radians(g)), 0))


_OX, _OY = _MEIO(ORIGEM_S)[:2]


def _loc(p):
    """(x, y, s) do galho -> referencial do prop."""
    return (p[0] - _OX, p[1] - _OY, p[2] - ORIGEM_S)


def ponto(s, y=0.0, x=0.0):
    """(s, y, x) -> mm no referencial do prop. `y` e `x` contam do eixo curvo; a origem fica sobre ele em s 440."""
    a = _MEIO(s)
    return _loc((a[0] + x, a[1] + y, s))


def pega(pose, mao):
    """Centro da palma (m) no referencial do prop, sobre o eixo real do cabo."""
    return Vector(ponto(PEGAS[pose][mao])) / 1000


PEGAS_LOCAL = {p: {k: tuple(pega(p, k)) for k in v} for p, v in PEGAS.items()}


def ponta(qual="m"):
    """Ponta de um dente (mm no referencial do prop): "e", "m" ou "d"."""
    c = _CUR[qual](_FIM[qual])
    return _loc((c[0], c[1], _FIM[qual]))


def matriz_na_pose(direita_mm=(-285, -60, 1090), esquerda_mm=(-40, -420, 965), pose="parada", giro=0.0):
    """Forcado -> mundo com as duas palmas nos alvos e a curva dos dentes para cima. `giro` = graus em volta do cabo."""
    a, b = Vector(direita_mm) / 1000, Vector(esquerda_mm) / 1000
    pa, pb = pega(pose, "direita"), pega(pose, "esquerda")
    z = (b - a).normalized()
    x = Vector((0, 0, 1))
    x = (x - x.dot(z) * z).normalized()
    R = Matrix.Rotation(math.radians(giro), 3, z) @ Matrix((x, z.cross(x), z)).transposed()
    R = R @ (pb - pa).normalized().rotation_difference(Vector((0, 0, 1))).to_matrix()         # a reta das palmas, e não o +Z
    mt = R.to_4x4()
    mt.translation = a - R @ pa
    return mt


def posicionar(ob, arm, osso, mt=None):
    """Prende 100% no osso, no descanso: forcado -> `sec_arma`; chapéu -> `sec_chapeu` (passe `mt`, prop -> mundo)."""
    return B.prender_no_osso(ob, arm, osso, mt)


# --------------------------------------------------------------------------
def _anel_cabo(s, lados, enc=1.0):
    x, y, rx, ry = _MEIO(s)
    out = []
    for k in range(lados):
        a = 2 * math.pi * k / lados
        r = enc * (1 + (.024 * math.sin(2 * a + s * .009) + .014 * math.sin(3 * a - s * .015)) * (20 < s < 1320))      # raspado à mão
        for ns, ng, nr in NOS:                               # a madeira incha em volta do nó
            d = math.degrees(abs(math.remainder(a - math.radians(ng), 2 * math.pi))) / 57.3 * 17
            r += .15 * math.exp(-((s - ns) / 17) ** 2 - (d / 13) ** 2)
        out.append((x + r * rx * math.cos(a), y + r * ry * math.sin(a), s))
    return out


def _forquilha(cheia):
    """Anéis do tronco (16 ou 12 pontos) até o contorno onde se divide, e o primeiro anel de cada dente."""
    if cheia:
        fora = (0, 45, 90, 135, 180)
        tronco = (0, 22, 40, 62, 90, 118, 140, 158, 180, 202, 220, 242, 270, 298, 320, 338)
        niveis = (1334, 1360, 1383)
        part = (45, 135)
    else:
        fora = (30, 90, 150)
        tronco = (0, 24, 56, 90, 124, 156, 180, 204, 236, 270, 304, 336)
        niveis = (1340, 1378)
        part = (30, 150)
    T = []
    for s in niveis:
        m = _MEIO(s)
        T.append([tuple(_raio_ate((m[0], m[1] - (3.5 if s > 1350 else 0), s), _dir(g))) for g in tronco])

    def axila(c, s):
        """Entre o dente do meio e o de fora: fundo da axila (C) e as duas beiradas do vinco, em cima (F) e em baixo (K)."""
        meio = lambda z: (_MEIO(z)[:2] + _CUR[c](z)[:2]) / 2                  # noqa: E731
        lo, hi = s - 25, s + 40
        for _ in range(24):
            z = (lo + hi) / 2
            q = meio(z)
            lo, hi = (z, hi) if _campo((q[0], q[1], z)) < 0 else (lo, z)
        C = (*meio(hi), hi)
        z = hi - (9 if cheia else 7)
        q = (*meio(z), z)
        return tuple(_raio_ate(q, (1, 0, 0))), C, tuple(_raio_ate(q, (-1, 0, 0)))
    Fe, Ce, Ke = axila("e", AXILA_E)
    Fd, Cd, Kd = axila("d", AXILA_D)
    sd, se = Cd[2] - 3, Ce[2] - 3
    lado = lambda c, s, sinal: [tuple(_raio_ate((*_CUR[c](s)[:2], s), _dir(sinal * g))) for g in fora]         # noqa: E731
    D, E = lado("d", sd, 1), lado("e", se, -1)
    sm = (Ce[2] + Cd[2]) / 2 - 7
    a = (*_MEIO(sm)[:2], sm)
    Mf, Mk = tuple(_raio_ate(a, (1, 0, 0))), tuple(_raio_ate(a, (-1, 0, 0)))
    contorno = [Mf, Fd, *D, Kd, Mk, Ke, *E[::-1], Fe]
    T.append(contorno)
    base = {"m": [Mf, Fd, Cd, Kd, Mk, Ke, Ce, Fe], "d": [*D, Kd, Cd, Fd], "e": [E[0], Fe, Ce, Ke, *E[::-1][:-1]]}
    ang = {"m": [0, part[0], 90, part[1], 180, 180 + part[0], 270, 180 + part[1]],
           "d": [*fora, 180 + part[0], 270, 180 + part[1]],
           "e": [-fora[0], part[0], 90, part[1], *[-g for g in fora[::-1]][:-1]]}
    return T, base, ang, {"e": Ce, "d": Cd}


def _dente(qual, ang, s, enc=1.0, desvia=(0, 0)):
    """Anel atravessado no dente em `s`: raios a partir do eixo, no plano perpendicular a ele."""
    c = _CUR[qual]
    x, y, rx, ry = c(s)
    d = (c(s + 2) - c(s - 2)) / 4
    t = Vector((d[0], d[1], 1)).normalized()
    u = Vector((1, 0, 0))
    u = (u - u.dot(t) * t).normalized()
    w = t.cross(u)
    o = Vector((x, y, s))
    fase = {"m": 0.4, "e": 2.0, "d": 4.1}[qual]
    out = []
    for g in ang:
        a = math.radians(g)
        r = 1 / math.hypot(math.cos(a) / rx, math.sin(a) / ry)
        r *= enc * (1 + .035 * math.sin(2 * a + s * .021 + fase) + .022 * math.sin(3 * a - s * .034 + fase))                  # faca, não torno
        out.append(tuple(o + u * (math.cos(a) * r + desvia[0]) + w * (math.sin(a) * r + desvia[1])))
    return out


# a ponta de cada dente gastou de um jeito: (encolhe o último anel, desvio em x e y)
_GASTO = {"m": (.56, 1.6, .5), "e": (.48, 1.0, -1.7), "d": (.68, 2.0, 1.2)}


def _madeira_do_galho(M, cheia):
    lados = 14 if cheia else 8
    sec = [(3, 1), (10, 1), (30, 1), (170, 1), (420, 1)] if cheia else [(6, 1), (30, 1), (420, 1)]
    extra = [NOS[0][0] - 24, NOS[0][0], NOS[0][0] + 22, 860, 1030, NOS[1][0] - 22, NOS[1][0], NOS[1][0] + 22, 1270] if cheia else [760, 1130]
    ss = [s for s, _ in sec] + extra
    R = [_anel_cabo(0, lados, .72)] + [_anel_cabo(s, lados, .93 if s == 3 else 1.06 if s == 10 else 1.03 if s in (30, 6) else 1) for s in ss]
    ss = [0] + ss
    cortes = (240, 560, 860, 1130)
    ilha = lambda i, j: f"cabo{sum((ss[i] + ss[i + 1]) / 2 > c for c in cortes)}"             # noqa: E731
    R = [[_loc(p) for p in r] for r in R]
    B.loft(M, "galho", R, "cabo", "galho", ilha, "madeira", comp=ss, de=lados // 2)
    B.tampa(M, "galho", R[0], "cabo_ponta", "pe" if not cheia else "galho", "pe", "madeira", (1, 0, 0), (0, 1, 0))

    T, base, ang, _ = _forquilha(cheia)
    # do cabo à forquilha: anéis com números diferentes de pontos
    n = len(T[0])
    per = lambda r: [a - sum(math.dist(p, q) for p, q in zip(r, r[1:] + r[:1])) / 2 for a in B.acumulado(r, True)]             # noqa: E731
    gira = lambda r, k: r[k:] + r[:k]                                         # noqa: E731
    P, Q = gira(R[-1], lados // 2), gira([_loc(p) for p in T[0]], n // 2)
    uP, uQ = per(P), per(Q)
    K = "madeira__dentes"
    uv = lambda p, w, i: ((uP if w == "P" else uQ)[i], p[2] + ORIGEM_S)       # noqa: E731
    M.faixa("galho", P + P[:1], Q + Q[:1], uv, "cabo", "galho", f"cabo{len(cortes)}", "madeira")
    B.loft(M, "galho", [[_loc(p) for p in r] for r in T], "forquilha", "galho", "forq", K,
           comp=[float(np.mean([p[2] for p in r])) for r in T], de=n // 2)
    for q in "med":
        fim = _FIM[q]
        ini = {"m": AXILA_D + 24, "e": AXILA_E + 24, "d": AXILA_D + 22}[q]
        if cheia:
            niv = [ini + (fim - 14 - ini) * t for t in (0, .10, .22, .35, .47, .59, .73, .87, 1)] + [fim - 5]
            enc = [1] * 9 + [.93]
        else:
            niv = [ini + 14 + (fim - 14 - ini) * t for t in (0, .36, .72)]
            enc = [1] * 3
        A = [base[q]] + [_dente(q, ang[q], s, e) for s, e in zip(niv, enc)]
        g = _GASTO[q]
        A.append(_dente(q, ang[q], fim, g[0], (g[1], g[2])))
        A = [[_loc(p) for p in r] for r in A]
        nome = {"m": "dente_m", "e": "dente_e", "d": "dente_d"}[q]
        comp = [ini - 22] + niv + [fim]
        k = len(ang[q])
        baixo = min(range(k), key=lambda i: abs(math.remainder(ang[q][i] - 180, 360)))
        B.loft(M, "galho", A, nome, "galho", nome, K, comp=comp, de=baixo)
        B.tampa(M, "galho", A[-1], "ponta", "ponta" + q, nome + "p", K, (1, 0, 0), (0, 1, 0))


def _nos_de_galho(M):
    """Dois tocos de galho cortado à faca, 3 fora do cabo, virados para a frente como o galho crescia."""
    for i, (s, g, r) in enumerate(NOS):
        x, y, rx, ry = _MEIO(s)
        fora, z = _dir(g), Vector((0, 0, 1))
        d = (fora * math.cos(math.radians(24)) + z * math.sin(math.radians(24))).normalized()
        u = z.cross(fora).normalized()
        v = d.cross(u)
        a = Vector((x, y, s)) + fora * (17 if i == 0 else 16)
        R = []
        for alt, e in ((-4.5, 1.22), (1.4, 1.0), (3.4, .82)):
            R.append([_loc(a + d * (alt + (.7 * math.cos(t + i) if alt > 2 else 0)) + (u * math.cos(t) + v * math.sin(t) * 1.18) * r * e * (1 + .06 * math.sin(3 * t + i)))
                      for t in (2 * math.pi * (k + .5) / 9 for k in range(9))])
        B.loft(M, f"no{i}", R, "no_galho", "no", f"no{i}", "madeira", comp=[0, 6.2, 8.8])
        B.tampa(M, f"no{i}", R[-1], "no_corte", "no_corte", f"no{i}c", "madeira", u, v)


def _casca(M):
    """Casca que ninguém tirou: uma lasca fina, com beira rasgada, colada por cima da raiz do dente esquerdo."""
    s0, s1 = CASCA
    # contorno em (graus a partir de +X, s): rasgado ao comprido, com línguas que seguem o veio
    c = [(-30, s0 + 6), (-37, s0 - 4), (-43, s0 + 7), (-52, s0 + 3), (-59, s0 - 9), (-66, s0 + 5), (-77, s0 + 2), (-88, s0 + 12), (-93, s0 + 24), (-84, s0 + 31),
         (-80, s1 + 6), (-72, s1 - 5), (-63, s1 + 10), (-56, s1 - 4), (-47, s1 - 1), (-41, s1 - 13), (-29, s1 - 10), (-34, s0 + 20)]
    meio = (-60, (s0 + s1) / 2 - 2)

    def q(g, s, alt):
        m = _MEIO(s)
        o = Vector((m[0], m[1] - 5, s))
        p = _raio_ate(o, _dir(g))
        return _loc(p + (p - o).normalized() * alt)
    fora = [q(g, s, -.6) for g, s in c]
    gm, sm = zip(*[(meio[0] + (g - meio[0]) * .93, meio[1] + (s - meio[1]) * .93) for g, s in c])
    dentro = [q(meio[0] + (g - meio[0]) * .93, meio[1] + (s - meio[1]) * .93, 1.7 + .5 * math.sin(i * 2.1)) for i, (g, s) in enumerate(c)]
    # miolo com dois pontos, para seguir a barriga do galho
    m = [q(-44, meio[1] - 1, 2.5), q(-76, meio[1], 2.6)]
    onde = {p: (g * .42, s) for p, g, s in zip([*dentro, *m], [*gm, -44, -76], [*sm, meio[1] - 1, meio[1]])}
    n = len(c)
    perto = [0 if g > -60 else 1 for g, _ in c]
    f = lambda pts, z, g: M.f("casca", pts, [onde[p] for p in pts], z, g, "casca", "madeira__dentes")            # noqa: E731
    for i in range(n):
        k = (i + 1) % n
        a, b = perto[i], perto[k]
        f((dentro[i], dentro[k], m[a]), "casca", "casca")
        if a != b:
            f((dentro[k], m[b], m[a]), "casca", "casca")
    ac = B.acumulado(dentro, True)
    for i in range(n):
        k = (i + 1) % n
        M.f("casca", (dentro[i], dentro[k], fora[k], fora[i]), ((ac[i], 0), (ac[i + 1], 0), (ac[i + 1], 3), (ac[i], 3)), "casca_beira", "casca_beira",
            f"cascab{2 * i // n}", "madeira__dentes")


def forcado(versao="cheia", m=None):
    """Um galho só: `madeira` (cabo e nós) e `madeira__dentes` (forquilha e dentes), numa pele soldada.
    `rel` = (perímetro, s)."""
    _confere_versao(versao)
    M = B.Malha()
    _madeira_do_galho(M, versao == "cheia")
    if versao == "cheia":
        _nos_de_galho(M)
        _casca(M)
    return B.montar(M, "forcado", _mats(m, "madeira", "madeira__dentes"), ZONAS)


# ==========================================================================
# Chapéu: o feitio dele no código comum
# ==========================================================================

def _cai(th):
    return 10.75 - 3.5 * math.cos(th) - 3.0 * math.sin(th) - .25 * math.cos(2 * th)          # 7° na frente, 14° atrás e à direita


def _onda(th):
    return 5.2 * math.sin(3 * th + 1.1) + 3.8 * math.sin(5 * th + .4)


def _alto(e, z, th):
    """Alto da copa afundado por uma mão, à direita da frente, e um vinco que desce por trás."""
    x, y = e * math.sin(th), -e * math.cos(th)
    k = float(B.suave(60, 90, z))
    cova = 12.0 * math.exp(-((x + .20) / .42) ** 2 - ((y + .12) / .62) ** 2)
    return k * (1.8 * math.sin(2 * th + .6) - 1.2 - cova)


FEITIO = CH.Feitio(
    copa=(93.0, 106.0), altura=95.0, aba=(225.0, 235.0), torto=(-3.0, 4.0), cai=_cai, onda=_onda, alto=_alto,
    aneis={"cheia": [(.34, 93.5), (.68, 93.0), (.90, 87.5), (.975, 73), (.995, 48), (1.0, 25), (1.03, 1.5)],
           "leve": [(.74, 93), (.97, 76), (1.0, 24), (1.03, 1)]},
    abas={"cheia": [.27, .53, .76, 1.0], "leve": [.5, 1.0]}, centro_z=(83.5, 90.0),
    dentro={"cheia": [(.955, 58, 58), (.80, 84.0, 96)], "leve": [(.82, 80.0, 90)]}, lados={"cheia": 42, "leve": 20}, disco={"cheia": 3, "leve": 1},
    soltas=(.3, .8, 1.35, 1.7, 2.2, 2.52, 2.62, 3.1, 3.55, 3.9, 4.5, 6.05), mordida=CH.Mordida(), fita=(2.0, 24.0, 1.8), fita_fim=2.0,
    raios=((0, 97, 190, 325, 345), (2, 99, 101, 232, 246)), voltas=30)


def chapeu(versao="cheia", m=None):
    """Copa oval de 186 × 212 por fora, aba de 130 com a mordida do boi à frente e à direita, fita de burel. Sem amarra no queixo."""
    _confere_versao(versao)
    return CH.chapeu(FEITIO, versao, _mats(m, "palha", "burel"), amarra="fita")


def matriz_chapeu(centro_mm=(0, 0, 1765), tombo=6.0):
    """Chapéu -> mundo: centro da copa no plano da aba, tombado para trás."""
    return Matrix.Translation(Vector(centro_mm) / 1000) @ Matrix.Rotation(math.radians(-tombo), 4, "X")


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final): campos em props_base.campos
# ==========================================================================

def _galho_de(P):
    """Por texel, em (x, y, s): (qual galho 0 m, 1 e, 2 d; posição endireitada; folga ao galho vizinho)."""
    s = P[:, 2]
    D, Q = [], []
    for k, c in _CUR.items():
        v = c(np.clip(s, max(_INI[k], 0), _FIM[k]))
        dx, dy = P[:, 0] - v[:, 0], P[:, 1] - v[:, 1]
        r = np.hypot(dx, dy * (.88 if k != "m" else 1)) - (v[:, 2] + v[:, 3]) / 2
        D.append(np.where(s < _INI[k] + 12, 99, r))
        c0 = c(max(_INI[k], 1330.0))[1] - _MEIO(1330.0)[1] if k != "m" else 0.0
        Q.append(np.stack([dx, dy + c0, s], -1))
    D = np.array(D)
    q = D.argmin(0)
    o = np.sort(D, 0)
    return q, np.array(Q)[q, np.arange(len(P))].astype(np.float32), np.minimum(o[1] - o[0], 99)


def pintor_forcado(c):
    d = carregar_design(AQUI)["cores_pintadas"]
    ma = {k: B.lin(v) for k, v in d["madeira"].items()}
    loc, zona, nrm = c["loc"], c["zona"], c["nrm"]
    Z = ZONAS
    P = loc + np.array([_OX, _OY, ORIGEM_S], np.float32)
    S = P[:, 2]
    N = len(loc)
    met = np.zeros(N, np.float32)
    qual, L, folga = _galho_de(P)
    tom, rel = B.veio(L, 7, 4.2, 40)
    dente = B.suave(1318, 1392, S + 10 * B.ruido(loc, 40, 40, 2))
    pg = B.suave(PEGA[0] - 60, PEGA[0] + 60, S) * B.suave(PEGA[1] + 110, PEGA[1] - 70, S) * (.68 + .30 * B.ruido(L, 90, 21, 3))
    for centro, meia, k in ((440, 75, .34), (888, 80, .32), (180, 60, .20)):  # onde as palmas param
        pg += k * np.exp(-((S - centro) / meia) ** 2)
    pg = np.clip(pg, 0, 1.12)
    t1 = np.clip(.35 + .5 * tom + .45 * B.ruido(L, 120, 22, 2), 0, 1)
    cabo = B.tinta(np.broadcast_to(ma["base"], (N, 3)), ma["crista"], t1)
    cabo = B.tinta(cabo, ma["pega"] * .88, pg)
    cabo = B.tinta(cabo, ma["vale"], np.clip(-.85 * tom, 0, .85) * (1 - .30 * np.clip(pg, 0, 1)))
    den = B.tinta(np.broadcast_to(ma["dentes"], (N, 3)), ma["dentes_crista"], t1)
    den = B.tinta(den, ma["dentes_vale"], np.clip(-.95 * tom - .05 + .25 * B.ruido(L, 60, 23, 2), 0, .85))
    cor = B.tinta(cabo, den, dente)

    # manchas de seiva e de chuva ao comprido; o cinzento de quem dorme ao relento, por baixo
    nx = nrm[:, 0]
    risco = B.suave(.15, .6, B.ruido(L, 7, 24, 3, (1, 1, 14)))
    cor = B.tinta(cor, ma["vale"], .34 * risco * (1 - .5 * np.clip(pg, 0, 1)))
    polido = dente * B.suave(-.05, .75, nx) * B.suave(1395, 1450, S) * (.75 + .25 * B.ruido(L, 24, 25, 3))      # o feno alisa o lado de cima
    cor = B.tinta(cor, ma["dentes_crista"] * 1.04, .38 * polido)
    baixo = dente * B.suave(.1, -.7, nx) * B.suave(1380, 1440, S)
    cor = B.tinta(cor, ma["dentes_vale"], .30 * baixo * (.7 + .3 * B.ruido(L, 18, 26, 3)))

    # axila: vinco escuro e casca encravada, que segue para baixo na linha onde os galhos se juntaram
    vinco = B.suave(4.6, .6, folga + 1.1 * B.ruido(L, 6, 27, 2)) * B.suave(1352, 1392, S) * B.suave(1450, 1425, S)
    perto = B.suave(16, 2, folga) * B.suave(1372, 1405, S) * B.suave(1452, 1420, S)
    cor = B.tinta(cor, ma["dentes_vale"], .62 * perto)
    cor = B.tinta(cor, ma["queimado_vale"], .88 * vinco)
    franze = np.sin(S / 1.9 + 2.2 * B.ruido(L, 8, 28, 2)) * perto * (1 - vinco)              # a fibra enruga no encontro
    cor *= (1 + .10 * franze)[:, None]

    # nós de galho: anéis no corte, madeira a contornar
    h = rel * 1.8 * (1 - .72 * np.clip(pg, 0, 1)) + .30 * B.ruido(L, 26, 29, 1, (1, 1, 5)) * (1 - .6 * np.clip(pg, 0, 1))
    for i, (ns, ng, r) in enumerate(NOS):
        x, y, rx, ry = _MEIO(ns)
        a = np.array([x, y, ns]) + np.array(_dir(ng)) * (17 if i == 0 else 16)
        q = np.linalg.norm((P - a) / np.array([1, 1, 1.18]), axis=1).astype(np.float32)
        frente = (P[:, 0] - x) * math.cos(math.radians(ng)) + (P[:, 1] - y) * math.sin(math.radians(ng)) > 4
        volta = np.exp(-((q - r * 1.30) / 2.2) ** 2) * frente
        cor = B.tinta(cor, ma["vale"] * .55, .75 * volta * (zona != Z["no_corte"]))
        cor = B.tinta(cor, ma["vale"], .45 * np.exp(-((q - r * 2.0) / 3.0) ** 2) * frente * (.5 + .5 * np.sin(q * 1.9)))
        w = (zona == Z["no_corte"]) & frente & (q < 30)
        if w.any():
            an = np.sin(q[w] * 2.9 + 1.2 * B.ruido(P[w], 5, 30, 2))
            b = B.tinta(np.broadcast_to(ma["vale"] * 1.05, (w.sum(), 3)), ma["pega"], np.clip(.4 + .5 * an, 0, 1))
            b = B.tinta(b, ma["queimado_vale"], .8 * B.suave(2.6, 1.0, q[w] - 2.2) + .35 * B.suave(r * .6, r * .85, q[w]))
            cor[w], h[w] = b, .22 * an
    toco = zona == Z["no_galho"]
    cor[toco] = B.tinta(cor, ma["vale"] * .75, .7)[toco]
    if not toco.any():                                       # leve: o nó é só pintura
        for i, (ns, ng, r) in enumerate(NOS):
            x, y, rx, ry = _MEIO(ns)
            a = np.array([x, y, ns]) + np.array(_dir(ng)) * 17
            q = np.linalg.norm((P - a) / np.array([1, 1, 1.18]), axis=1)
            cor = B.tinta(cor, ma["vale"] * .5, .85 * B.suave(r, r * .7, q))

    # fendas de secagem: finas, ao comprido, a partir do pé e da forquilha
    for y0, s0, s1, seed in ((3.0, -20, 210, 31), (-6.0, 1190, 1372, 32), (8.5, 1040, 1165, 33)):
        meio = L[:, 1] - y0 + 1.7 * B.ruido(L, 30, seed, 2, (1, 1, 3))
        lado = L[:, 0] > 0 if seed != 32 else L[:, 0] < 0
        larg = .75 * B.suave(s0, s0 + 30, S) * B.suave(s1, s1 - 90, S)
        f = np.where(lado, B.suave(larg + .25, larg * .4, np.abs(meio)), 0) * (larg > .05)
        cor = B.tinta(cor, ma["queimado_vale"], .85 * f)
        h = h - .55 * f

    # pontas endurecidas no fogo: 50 queimados, 30 de passagem tostada
    fim = np.array([_FIM[k] for k in _CUR])[qual]
    dist = np.where(S > 1500, fim - S, 999) + 7 * B.ruido(L, 16, 34, 3) + 2 * tom
    dist = np.where(zona == Z["ponta"], 0, dist)
    cor = B.tinta(cor, B.lin("#785B37"), .60 * B.suave(105, 55, dist))
    q = B.suave(66, 38, dist)
    fogo = B.tinta(np.broadcast_to(ma["queimado"], (N, 3)), ma["queimado_crista"], np.clip(.25 + .5 * tom + .5 * B.ruido(L, 9, 35, 3, (1, 1, 3)), 0, 1))
    fogo = B.tinta(fogo, ma["queimado_vale"], np.clip(B.suave(30, 6, dist) * .8 + np.clip(-tom, 0, 1) * .5, 0, 1))
    cor = B.tinta(cor, fogo, q)
    # o uso raspou o carvão por cima da ponta: volta a aparecer madeira tostada
    raspa = q * B.suave(.15, .75, nx + .45 * B.ruido(L, 10, 36, 3)) * B.suave(4, 16, dist)
    cor = B.tinta(cor, ma["queimado_crista"] * 1.25, .55 * raspa)
    risca = B.suave(.50, .72, B.ruido(L, 1.5, 37, 1, (1, 1, 34))) * dente * (1 - .6 * q)
    cor = B.tinta(cor, ma["dentes_crista"], .32 * risca)
    greta = B.suave(.12, .02, np.abs(B.ruido(L, 7, 38, 2, (1, 1, 2.6)))) * q * (1 - raspa)

    # pé: esmagado e encardido de terra
    pe = B.suave(34, 0, S) * (.75 + .25 * B.ruido(L, 6, 39, 2))
    cor *= (1 - .46 * pe)[:, None]
    cor = B.tinta(cor, B.lin(d["barro"]["base"]) * .7, .35 * B.suave(70, 8, S) * B.suave(-.1, .4, B.ruido(L, 9, 41, 3)))
    rug = np.clip(.76 - .06 * dente + .05 * tom, 0, 1)
    rug = rug - (.76 - .44) * np.clip(pg, 0, 1) * (1 - dente) - .30 * polido * (1 - q)
    rug = rug + (.82 - rug) * q - .16 * raspa + .12 * vinco
    h = h * (1 - .5 * polido) - .8 * vinco + .22 * franze - .45 * greta - .10 * risca

    # casca: em volta dela, a pele de dentro que a faca deixou, e farrapos mais acima e mais abaixo
    ce = _MEIO(S.clip(0, 1700))
    gr_ = np.degrees(np.arctan2(P[:, 1] - ce[:, 1] + 5, P[:, 0] - ce[:, 0]))
    e = np.hypot((gr_ + 60) / 46, (S - 1377) / 40) + .42 * B.ruido(loc * np.array([1, 1, .35], np.float32), 6, 47, 3)
    entre = B.suave(1.02, .86, e) * (S > 1300) * (S < 1450)
    cor = B.tinta(cor, ma["dentes_vale"], .62 * entre)
    cor = B.tinta(cor, ma["queimado"], .75 * entre * B.suave(.18, .34, B.ruido(L, 6, 48, 3, (1, 1, 4))))
    k = (zona == Z["casca"]) | (zona == Z["casca_beira"])
    if not k.any():                                          # leve: pintada
        g = np.degrees(np.arctan2(P[:, 1] - _MEIO(S.clip(0, 1700))[:, 1] + 5, P[:, 0] - _MEIO(S.clip(0, 1700))[:, 0]))
        e = np.hypot((g + 52) / 40, (S - 1376) / 21) + .22 * B.ruido(loc, 7, 42, 2)
        k = (e < 1) & (S > 1340) & (S < 1410)
    if k.any():
        l_ = loc[k]
        g1, g2 = B.ruido(l_, 11, 43, 3, (1, 1, 1.8)), B.ruido(l_, 2.6, 44, 2, (2.2, 2.2, .8))
        b = B.tinta(np.broadcast_to(ma["dentes_vale"] * .80, (k.sum(), 3)), ma["queimado"], np.clip(.35 + 1.1 * g1, 0, 1))
        b = B.tinta(b, B.lin(d["burel"]["crista"]), .75 * B.suave(-.05, .5, B.ruido(l_, 6, 46, 3)))         # líquen cinzento de casca velha
        b = B.tinta(b, B.lin("#785B37") * 1.25, .45 * B.suave(.2, .7, g2))
        gr = B.suave(.16, .03, np.abs(B.ruido(l_, 12, 45, 2, (1, 1, 2.4))))
        b = B.tinta(b, ma["queimado_vale"], .8 * gr)
        beira = zona[k] == Z["casca_beira"]
        b[beira] = B.tinta(np.broadcast_to(ma["queimado_crista"], (beira.sum(), 3)), ma["dentes_vale"], .5)
        cor[k], rug[k], h[k] = b, .93, .28 * g2 - .6 * gr + .2 * g1
    return np.clip(cor, 0, 1), np.clip(rug, .36, .97), met, h


def pintor_chapeu(c):
    d = carregar_design(AQUI)["cores_pintadas"]
    return CH.pintor(FEITIO, d["palha"], velha=1.0, fita={k: d["burel"][k] for k in ("base", "crista", "vale")})(c)


PROPS = {"forcado": (forcado, pintor_forcado, 2048, "sec_arma"), "chapeu": (chapeu, pintor_chapeu, 1024, "sec_chapeu")}


def pintado(nome, versao="cheia", n=None):
    """Prop com a pintura provisória (para avulso e folha)."""
    f, pintor, lado, _ = PROPS[nome]
    ob = f(versao)
    B.aplicar_pintura(ob, pintor, n or (lado if versao == "cheia" else lado // 2))
    return ob


if __name__ == "__main__":
    from blender_lib import preparar_cena
    if "folha" in sys.argv:
        import props_folha
        props_folha.rodar(sys.modules["__main__"], AQUI, [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    for nome in PROPS:
        for v, arq in (("cheia", nome), ("leve", nome + "_leve")):
            preparar_cena()
            o = pintado(nome, v)
            B.exportar(o, AQUI / "props" / f"{arq}.glb")
            print(f"[martim] {arq}: {o['triangulos']} triângulos, {B.conferir(o)}")
