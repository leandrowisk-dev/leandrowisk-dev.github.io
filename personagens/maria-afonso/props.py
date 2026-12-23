"""Props da Maria Afonso (setor Props): pá de forno e carimbo de pão com cordão. Ver props.md.

    import props
    ob = props.pa("cheia")               # ou "leve"
    props.posicionar(ob, arm, "sec_arma")
    ca = props.carimbo("cheia", cordao=pontos); props.pesar_carimbo(ca)

PÁ, referencial (metros): origem = eixo do cabo no centro da palma DIREITA na pose parada (500 mm do pé);
+Z = ao longo do cabo, do pé para o disco; +X = face de cima do disco; ±Y = largura do disco.
CARIMBO: origem = furo do cabinho, por onde passa o cordão; -Y = face riscada, para fora do corpo;
+Z para cima; o cabinho vai para +Y e encosta no avental.

No código, `s` = mm a partir do pé do cabo. Toda de madeira: ela não tem metal.
Rodar `python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png.
"""
import math
import pathlib
import sys

import bpy  # noqa: F401  (carrega o mathutils)
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
import props_base as B                                                       # noqa: E402
from blender_lib import carregar_design, material                            # noqa: E402

# ==========================================================================
# Medidas do design (mm)
# ==========================================================================
TOTAL, ORIGEM_S = 2050.0, 500.0
CURVA = 10.0                                 # curva natural da vara, para +Y
DISCO_S, DISCO_R = 1895.0, 155.0
MEIO, BORDA, CHANFRO = 18.0, 7.0, 60.0       # espessuras e largura do chanfro (todo na face de cima)
CRAVILHAS = ((-17.0, 1772.0), (15.0, 1814.5), (-7.0, 1843.0))                # (y, s), em triângulo
RACHA_Y, RACHA_FIM = 15.0, 1810.0            # nasce na beirada de trás e morre na segunda cravilha
DENTES = ((24.0, 4.0), (-41.0, 3.0))         # (graus a partir da ponta, fundo)
QUEIMADO = 25.0
PEGA = (120.0, 1000.0)                       # onde as mãos correm: madeira escura e lisa

PEGAS = {"parada": {"direita": 500.0, "esquerda": 950.0},
         "andar_correr": {"direita": 500.0, "esquerda": 900.0},
         "ataque_recuo": {"direita": 180.0, "esquerda": 620.0},
         "ataque_no_acerto": {"direita": 180.0, "esquerda": 350.0},
         "ataque_fim_da_varrida": {"direita": 180.0, "esquerda": 600.0}}

ZONAS = {"cabo": 0, "cabo_ponta": 1, "lingua": 2, "topo": 3, "chanfro": 4, "aro": 5, "fundo": 6, "racha": 7, "cravilha": 8,
         "face": 9, "sulco": 10, "quina": 11, "costas": 12, "cabinho": 13, "furo": 14, "cordao": 15, "no": 16}

SUPERFICIES = {"madeira": ("#B59468", 0.76, 0.0), "madeira__paleta": ("#C9B48E", 0.88, 0.0),
               "madeira__carimbo": ("#7A5230", 0.62, 0.0), "linho": ("#C0B394", 0.92, 0.0)}


def _mats(m, *chaves):
    m = m or {}
    return {k: m.get(k) or material(k, *SUPERFICIES[k]) for k in chaves}


def _confere_versao(v):
    if v not in ("cheia", "leve"):
        raise ValueError(f"versao = {v!r}: use 'cheia' ou 'leve'")


# ==========================================================================
# Pá: eixo, pegas e pose
# ==========================================================================

def _eixo(s):
    """Desvio do eixo (x, y) em relação à reta pé-disco: a vara é de galho, só quase reta."""
    t = min(max(s / 1720.0, 0.0), 1.0)
    return 1.6 * math.sin(2 * math.pi * t), CURVA * math.sin(math.pi * t) ** 1.15


def ponto(s, y=0.0, x=0.0):
    """(s, y, x) -> mm no referencial do prop. `y` e `x` contam do eixo curvo; a origem fica sobre ele em s 500."""
    (ax, ay), (ox, oy) = _eixo(s), _eixo(ORIGEM_S)
    return (x + ax - ox, y + ay - oy, s - ORIGEM_S)


def pega(pose, mao):
    """Centro da palma (m) no referencial do prop, sobre o eixo real do cabo."""
    return Vector(ponto(PEGAS[pose][mao])) / 1000


PEGAS_LOCAL = {p: {k: tuple(pega(p, k)) for k in v} for p, v in PEGAS.items()}


def matriz_na_pose(direita_mm=(-265, -130, 985), esquerda_mm=(121, -353, 922), pose="parada", giro=0.0):
    """Pá -> mundo com as duas palmas nos alvos e a face do disco para cima. `giro` = graus em volta do cabo
    (90 = disco de risca)."""
    a, b = Vector(direita_mm) / 1000, Vector(esquerda_mm) / 1000
    pa_, pb = pega(pose, "direita"), pega(pose, "esquerda")
    z = (b - a).normalized()
    x = Vector((0, 0, 1))
    x = (x - x.dot(z) * z).normalized()
    R = Matrix.Rotation(math.radians(giro), 3, z) @ Matrix((x, z.cross(x), z)).transposed()
    R = R @ (pb - pa_).normalized().rotation_difference(Vector((0, 0, 1))).to_matrix()     # a reta das palmas, e não o +Z
    mt = R.to_4x4()
    mt.translation = a - R @ pa_
    return mt


def posicionar(ob, arm, osso, mt=None):
    """Prende 100% no osso, no descanso: pá -> `sec_arma`. Carimbo: use `pesar_carimbo`."""
    return B.prender_no_osso(ob, arm, osso, mt)


# ==========================================================================
# Cabo e pescoço
# ==========================================================================
#          s, meia largura (y), meia altura (x), centro em x, expoente da seção (2 = oval, 5 = tábua)
_SECOES = [(0, 13.0, 12.6, 0, 2), (2.5, 16.8, 16.4, 0, 2), (9, 19.0, 18.8, 0, 2), (26, 18.8, 18.2, 0, 2), (75, 17.4, 15.6, 0, 2.1),
           (340, 17.0, 15.0, 0, 2.15), (690, 17.2, 15.2, 0, 2.1), (1040, 16.8, 14.8, 0, 2.15), (1360, 17.1, 15.1, 0, 2.1),
           (1620, 17.0, 14.8, 0, 2.2), (1668, 19.8, 13.2, -.6, 2.5), (1706, 24.6, 10.6, -3.4, 3.2), (1737, 29.0, 8.2, -7.9, 4.2),
           (1780, 31.0, 7.1, -6.9, 4.8), (1842, 30.2, 5.2, -5.0, 4.8), (1860, 24.5, 2.4, -2.2, 3.5)]
_CORTES = (340, 690, 1040, 1360, 1668)       # onde a pele do cabo é cortada no UV


def _anel(sec, lados):
    s, ry, rx, xc, p = sec
    out = []
    for k in range(lados):
        a = 2 * math.pi * k / lados
        c, n = math.cos(a), math.sin(a)
        r = 1 + (0.022 * math.sin(2 * a + s * .011) + .012 * math.sin(3 * a - s * .017)) * (20 < s < 1690)     # plaina de mão
        q = ponto(s, r * ry * math.copysign(abs(n) ** (2 / p), n), xc + r * rx * math.copysign(abs(c) ** (2 / p), c))
        out.append(q)
    return out


def _cabo(M, cheia):
    S = _SECOES if cheia else [_SECOES[i] for i in (1, 3, 5, 6, 7, 9, 11, 12, 14)]
    lados = 12 if cheia else 8
    R = [_anel(s, lados) for s in S]
    sm = lambda i: (S[i][0] + S[i + 1][0]) / 2                               # noqa: E731
    ilha = lambda i, j: f"cabo{sum(sm(i) > c for c in _CORTES)}"             # noqa: E731
    B.loft(M, "cabo", R, lambda i, j: "lingua" if sm(i) > 1700 else "cabo", "cabo", ilha, "madeira", comp=[s[0] for s in S], de=lados // 2)
    B.tampa(M, "cabo", R[0], "cabo_ponta", "pe" if not cheia else "cabo", "pe", "madeira", (1, 0, 0), (0, 1, 0))
    B.tampa(M, "cabo", R[-1], "lingua", "fim", "lingua_fim", "madeira", (1, 0, 0), (0, 1, 0))


# ==========================================================================
# Paleta: tábua única, lisa por baixo, desbastada por cima até a beirada
# ==========================================================================
_CEN = ponto(DISCO_S)


def _disco(r, graus, x):
    a = math.radians(graus)
    return (x, _CEN[1] + r * math.sin(a), _CEN[2] + r * math.cos(a))


def _raio(g):
    """Contorno riscado à mão e gasto na frente; Ø 310."""
    a = math.radians(g)
    return DISCO_R + 1.0 * math.sin(2 * a + .6) + .8 * math.sin(3 * a + 1.9) - 1.0 * math.exp(-(math.remainder(g, 360) / 30) ** 2)


def _x_topo(y, s):
    """Altura da face de cima num ponto (y a partir do meio, s)."""
    dy, dz = y - (_CEN[1] - ponto(DISCO_S)[1]), s - DISCO_S
    d = _raio(math.degrees(math.atan2(dy, dz))) - math.hypot(dy, dz)
    return BORDA + (MEIO - BORDA) * min(max((d - 2) / (CHANFRO - 2), 0), 1)


def _uv_disco(lado):
    return lambda p, *_: (lado * (p[1] - _CEN[1]), p[2] - _CEN[2])


def _rel_disco(p, *_):
    dy, dz = p[1] - _CEN[1], p[2] - _CEN[2]
    g = math.degrees(math.atan2(dy, dz))
    return (_raio(g) - math.hypot(dy, dz), g)


def _poligono(M, parte, pts, zona, grupo, ilha, mat, uv, rel):
    for t in tessellate_polygon([[Vector((p[1], p[2], 0)) for p in pts]]):
        q = [pts[i] for i in t]
        M.f(parte, q, [uv(p) for p in q], zona, grupo, ilha, mat, [rel(p) for p in q])


def _paleta(M, cheia):
    K = "madeira__paleta"
    n = 42 if cheia else 28
    rac = math.degrees(math.asin(RACHA_Y / DISCO_R))         # a racha sai da beirada de trás em 180 - rac
    meia = .42
    if cheia:
        g = [180 - rac + meia - 360 + 360 / n * i for i in range(1, n)]
        for d, _ in DENTES:                                  # cada dente: três pontos do contorno
            g = [q for q in g if abs(q - d) > 3.4]
            g += [d - 1.5, d + .2, d + 2.1]
        g = [180 - rac + meia - 360] + sorted(g) + [180 - rac - meia]
    else:
        g = [360 / n * (i + .5) - 180 for i in range(n)]
    fundo = {round(d + .2, 3): f for d, f in DENTES} if cheia else {}
    rr = [_raio(a) - fundo.get(round(a, 3), 0) for a in g]
    nd = 16 if cheia else 8
    alto = [_disco(DISCO_R - CHANFRO + 1.6 * math.sin(3 * i + 1), a, MEIO + .25 * math.sin(i * 2.4)) for i, a in
            enumerate([(180 - rac) - 360 + 360 / nd * (k + (0 if cheia else .5)) for k in range(nd)])]
    if cheia:
        fim = (MEIO, _CEN[1] + RACHA_Y, RACHA_FIM - ORIGEM_S)
        alto[0] = fim
        niveis = [(2.0, BORDA), (0, BORDA - 1.8), (.2, 1.9), (2.0, 0.0)]
    else:
        niveis = [(0, BORDA), (0, 0.0)]
    A = [[_disco(r - d, a, x) for r, a in zip(rr, g)] for d, x in niveis]
    uv, uvb = _uv_disco(1), _uv_disco(-1)
    _poligono(M, "disco", alto, "topo", "topo", "cima", K, uv, _rel_disco)
    if cheia:
        M.faixa("disco", alto + [alto[0]], A[0], uv, "chanfro", "chanfro", "cima", K, _rel_disco)
        fb = (0.0, fim[1], fim[2])
        _poligono(M, "disco", A[-1] + [fb], "fundo", "fundo", "baixo", K, uvb, _rel_disco)
        for i, nome in ((0, "ra"), (-1, "rb")):              # as duas paredes da racha
            q = [fim, *[a[i] for a in A], fb]
            M.f("disco", q, [(p[2], p[0]) for p in q], "racha", nome, nome, K, [_rel_disco(p) for p in q])
    else:
        M.faixa("disco", alto + [alto[0]], A[0] + [A[0][0]], uv, "chanfro", "chanfro", "cima", K, _rel_disco)
        _poligono(M, "disco", A[-1], "fundo", "fundo", "baixo", K, uvb, _rel_disco)
        A = [a + [a[0]] for a in A]
    ac = B.acumulado(A[0])
    larg = [0] + list(np.cumsum([math.dist(a, b) for a, b in zip([(-d, x) for d, x in niveis], [(-d, x) for d, x in niveis][1:])]))
    m = len(A[0]) - 1
    for k in range(len(A) - 1):
        for i in range(m):
            q = (A[k][i], A[k][i + 1], A[k + 1][i + 1], A[k + 1][i])
            M.f("disco", q, ((ac[i], larg[k]), (ac[i + 1], larg[k]), (ac[i + 1], larg[k + 1]), (ac[i], larg[k + 1])), "aro", "aro",
                f"aro{i * 3 // m}", K, [_rel_disco(p) for p in q])


def _cravilhas(M):
    """Três pinos de madeira, cortados a faca 2 acima da tábua."""
    for i, (y, s) in enumerate(CRAVILHAS):
        z, yy = s - ORIGEM_S, y + _CEN[1]
        x0 = _x_topo(y, s)
        torto = (.35, -.25, .3)[i]
        R = []
        for r, x in ((4.6, x0 - 1.6), (4.5, x0 + 1.5), (3.7, x0 + 2.1)):
            R.append([(x + torto * math.cos(a + i) * (x > x0), yy + r * math.sin(a), z + r * math.cos(a) * .96) for a in (2 * math.pi * (k + .5) / 8 for k in range(8))])
        B.loft(M, f"crav{i}", R, "cravilha", "cravilha", f"crav{i}", "madeira", comp=[0, 3.1, 4.1])
        B.tampa(M, f"crav{i}", R[-1], "cravilha", "crav_topo", f"crav{i}t", "madeira", (0, 1, 0), (0, 0, 1))


def pa(versao="cheia", m=None):
    """A pá de forno: uma malha com `madeira` (cabo, pescoço, cravilhas) e `madeira__paleta`.
    Atributo `rel`: na paleta (mm até a beirada, graus a partir da ponta); no cabo (perímetro, s)."""
    _confere_versao(versao)
    M = B.Malha()
    _cabo(M, versao == "cheia")
    _paleta(M, versao == "cheia")
    if versao == "cheia":
        _cravilhas(M)
    return B.montar(M, "pa", _mats(m, "madeira", "madeira__paleta"), ZONAS, forte=("topo", "fundo"))


# ==========================================================================
# Carimbo de pão
# ==========================================================================
CARIMBO_R, CARIMBO_E, CABINHO, CABINHO_R, SULCO = 35.0, 14.0, 31.0, 9.0, 2.5
FURO_Y = 13.0                                # o furo fica a 13 das costas do disco, no meio do cabinho
FACE_Y = -(FURO_Y + CARIMBO_E)
# riscos (x0, z0, x1, z1, meia largura): o do meio e três de cada lado, à faca, nenhum igual ao outro
RISCOS = ((0.4, -26.5, -0.5, 27.0, 2.1), (-4.6, 12.5, -19.5, 21.0, 1.9), (-4.9, -1.5, -25.5, 7.5, 2.0), (-4.4, -15.5, -21.5, -7.5, 1.8),
          (4.4, 11.5, 20.5, 19.5, 1.8), (5.0, -2.5, 25.0, 6.0, 2.0), (4.5, -16.5, 20.8, -8.8, 1.9))


def _face_riscada(borda):
    """Face do disco com os sulcos em V: ([triângulos da face], [triângulos dos sulcos]) em (x, z, fundo)."""
    P, E, F, S = [], [], [], []
    n = len(borda)
    P += [(x, z) for x, z in borda]
    E += [(i, (i + 1) % n) for i in range(n)]
    buracos = []
    for k, (x0, z0, x1, z1, w) in enumerate(RISCOS):
        a, b = Vector((x0, z0)), Vector((x1, z1))
        d = (b - a).normalized()
        t = Vector((-d.y, d.x)) * w
        L = (b - a).length
        c0, c1 = a + d * min(4.5, L * .25), b - d * (5.5 + k % 3)
        A = [a, c0 + t, c1 + t * .85, b, c1 - t * .85, c0 - t]
        i0 = len(P)
        P += [tuple(q) for q in A]
        E += [(i0 + i, i0 + (i + 1) % 6) for i in range(6)]
        buracos.append(A)
        z = lambda q, f=0.0: (q[0], q[1], f)                                  # noqa: E731
        f0, f1 = z(c0, SULCO), z(c1, SULCO * .8)
        for sinal, (p, q) in ((0, (1, 2)), (1, (5, 4))):
            S += [(z(A[0]), z(A[p]), f0, k, sinal), (z(A[p]), z(A[q]), f1, k, sinal), (z(A[p]), f1, f0, k, sinal), (z(A[q]), z(A[3]), f1, k, sinal)]
    V, _, T, *_ = delaunay_2d_cdt([Vector(p) for p in P], E, [], 1, 1e-4)

    def dentro(c, A):
        s = [(A[(i + 1) % 6] - A[i]).cross(c - A[i]) for i in range(6)]
        return all(x > 0 for x in s) or all(x < 0 for x in s)
    for t in T:
        c = sum((V[i] for i in t), Vector((0, 0))) / 3
        if not any(dentro(c, A) for A in buracos):
            F.append([(*V[i], 0.0) for i in t])
    return F, S


def cordao_padrao():
    """Volta no pescoço do design (mm, no referencial do carimbo), do nó ao nó: direita dela, nuca, esquerda.
    O Modelador passa a dele, medida por cima da gola."""
    m = [(-15, 9, 82), (-40, 24, 164), (-61, 52, 238), (-68, 96, 282), (-43, 133, 299)]
    return m + [(0, 146, 304)] + [(-x, y, z) for x, y, z in m[::-1]]


def carimbo(versao="cheia", m=None, cordao=None, com_cordao=True):
    """
    Disco de castanheiro com cabinho nas costas, sete riscos na face e o cordão de 3 no furo.
    `cordao` = pontos (mm, no referencial do carimbo) da volta no pescoço, sem repetir o primeiro no fim; o nó
    fica 40 acima do furo, atrás do alto do disco. Uma malha: `madeira__carimbo` e `linho`.
    """
    _confere_versao(versao)
    cheia = versao == "cheia"
    K = "madeira__carimbo"
    M = B.Malha()
    n = 24 if cheia else 10
    ang = [2 * math.pi * (k + .5) / n for k in range(n)]
    R = [CARIMBO_R + .7 * math.sin(2 * a + 1) + .4 * math.sin(3 * a) for a in ang]
    aro = lambda enc, y: [((r - enc) * math.cos(a), y, (r - enc) * math.sin(a)) for r, a in zip(R, ang)]      # noqa: E731
    y0, y1 = FACE_Y, FACE_Y + CARIMBO_E
    rel = lambda p, *_: (p[0], p[2])                                          # noqa: E731
    if cheia:
        A = [aro(2.6, y0), aro(.4, y0 + 2.2), aro(0, y1 - 3.0), aro(2.8, y1 - .3)]
        F, S = _face_riscada([(p[0], p[2]) for p in A[0]])
        for t in F:
            q = [(x, y0 + f, z) for x, z, f in t]
            M.f("disco", q, [rel(p) for p in q], "face", "face", "face", K)
        for *t, k, sinal in S:
            q = [(x, y0 + f, z) for x, z, f in t]
            M.f("disco", q, [rel(p) for p in q], "sulco", f"s{k}{sinal}", "face", K)
        lados = 8
    else:
        A = [aro(1.2, y0), aro(0, y1)]
        q = A[0]
        M.f("disco", q, [rel(p) for p in q], "face", "face", "face", K)
        lados = 5
    B.loft(M, "disco", A, lambda i, j: "quina" if cheia and i != 1 else "costas", "aro", lambda i, j: f"aro{j * 2 // n}", K)
    # cabinho: torneado a faca, mais fino junto ao disco e abaulado no fim
    cil = lambda r, y: [(r * (1 + .03 * math.sin(2 * a + y)) * math.cos(a), y, r * math.sin(a)) for a in (2 * math.pi * (k + .5) / lados for k in range(lados))]     # noqa: E731
    if cheia:
        C = [cil(10.2, y1 - .3), cil(7.7, 0.5), cil(9.0, y1 + CABINHO - 2.4), cil(6.0, y1 + CABINHO)]
        M.faixa("disco", C[0] + [C[0][0]], A[-1] + [A[-1][0]], lambda p, *_: (-p[0], p[2]), "costas", "costas", "costas", K, rel)
    else:
        C = [cil(8.4, y1), cil(9.0, y1 + CABINHO)]
        q = A[-1]
        M.f("disco", q, [(-p[0], p[2]) for p in q], "costas", "costas", "costas", K, [rel(p) for p in q])
    parte = "disco" if cheia else "cabinho"
    B.loft(M, parte, C, "cabinho", "cabinho", "cabinho", K)
    B.tampa(M, parte, C[-1], "cabinho", "fim", "cabinho_fim", K, (1, 0, 0), (0, 0, 1))
    usa = [K]
    if com_cordao:
        usa.append("linho")
        _cordao(M, [tuple(p) for p in (cordao or cordao_padrao())], cheia)
    return B.montar(M, "carimbo", _mats(m, *usa), ZONAS, forte=("face",))


NO = (0.0, 5.5, 40.0)


def _cordao(M, volta, cheia):
    r = 1.5 * 1.16                                           # três lados com a área de um fio redondo de 3
    if cheia:
        laco = [(-1.0, 5.0, 38), (-8.9, 2.6, 22), (-9.6, 0, 1), (-6.0, 0, 0), (6.0, 0, 0), (9.6, 0, 1), (8.4, 2.8, 23), (1.0, 5.6, 38)]
        A = B.tubo_no_caminho(laco, r, 3, largura_em=(0, 1, 0))
        B.loft(M, "laco", A, "cordao", "cordao", "laco", "linho")
        cam = [(-1.2, 5.5, 41), *volta, (1.2, 5.5, 41)]
        A = B.tubo_no_caminho(cam, r, 3)
        B.loft(M, "volta", A, "cordao", "cordao", lambda i, j: f"volta{i * 3 // (len(A) - 1)}", "linho")
        # nó: um gomo torto por cima dos fios
        q = [[(NO[0] + rr * math.cos(a) * 1.25 + dx, NO[1] + rr * math.sin(a), NO[2] + z + 1.2 * math.cos(a + 1)) for a in (2 * math.pi * k / 5 for k in range(5))]
             for z, rr, dx in ((-4.0, 1.7, .5), (-.6, 3.8, .1), (4.2, 1.6, 0))]
        B.loft(M, "no", q, "no", "no", "no", "linho")
    else:
        cam = [(0, 1, 2)] + [volta[i] for i in np.linspace(0, len(volta) - 1, 7).round().astype(int)] + [(0, 1, 2)]
        A = B.tubo_no_caminho(cam, r * 1.1, 3)
        B.loft(M, "volta", A, "cordao", "cordao", lambda i, j: f"volta{i * 2 // (len(A) - 1)}", "linho")


def pesar_carimbo(ob, de=110.0, ate=235.0, osso="sec_carimbo", pai="mixamorig:Spine2"):
    """Grupos de vértices: disco e cordão até `de` mm acima do furo no osso; daí a `ate` passa para o pai (a volta
    na gola não gira). Chame antes de `MO.de_prop(ob, corpo, None, mt, pintor_carimbo)`."""
    a, b = ob.vertex_groups.new(name=osso), ob.vertex_groups.new(name=pai)
    loc = ob.data.attributes["loc"].data
    for v in ob.data.vertices:
        w = float(B.suave(ate, de, loc[v.index].vector[2]))
        if w > .001:
            a.add([v.index], w, "REPLACE")
        if w < .999:
            b.add([v.index], 1 - w, "REPLACE")
    return ob


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final): campos em props_base.campos
# ==========================================================================

def _vazio(N):
    return np.zeros((N, 3), np.float32), np.full(N, .9, np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)


def _ate_segmento(p, a, b):
    a, b = np.array(a, np.float32), np.array(b, np.float32)
    t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - a - t[:, None] * (b - a), axis=1), t


def pintor_pa(c):
    d = carregar_design(AQUI)["cores_pintadas"]
    ma, po = {k: B.lin(v) for k, v in d["madeira"].items()}, B.lin(d["farinha"]["po"])
    loc, zona, nrm = c["loc"], c["zona"], c["nrm"]
    Z = ZONAS
    N = len(loc)
    cor, rug, met, h = _vazio(N)
    s = loc[:, 2] + ORIGEM_S
    y = loc[:, 1] - _CEN[1]

    w = c["mat"] == "madeira"                                # ---- cabo, pescoço e cravilhas ----
    L, S = loc[w], s[w]
    tom, rel = B.veio(L, 3, 3.6, 34)
    pg = B.suave(PEGA[0] - 70, PEGA[0] + 70, S) * B.suave(PEGA[1] + 130, PEGA[1] - 90, S) * (.66 + .30 * B.ruido(L, 90, 21, 3))
    for centro, meia, k in ((500, 75, .34), (925, 80, .32), (180, 60, .20)):       # onde as palmas param
        pg += k * np.exp(-((S - centro) / meia) ** 2)
    pg = np.clip(pg, 0, 1.12)
    base = B.tinta(np.broadcast_to(ma["base"], (w.sum(), 3)), ma["crista"], np.clip(.35 + .5 * tom + .4 * B.ruido(L, 120, 22, 2), 0, 1))
    base = B.tinta(base, ma["pega"] * .86, pg)
    base = B.tinta(base, ma["vale"], np.clip(-.85 * tom, 0, .85) * (1 - .30 * np.clip(pg, 0, 1)))
    # nós da vara: três olhos escuros, com o veio a contorná-los
    for ss, a in ((742, 2.2), (1215, -.6), (1492, 1.1)):
        alvo = np.array(ponto(ss, 17 * math.sin(a), 15 * math.cos(a)), np.float32)
        q = np.linalg.norm((L - alvo) / np.array([1, 1, 1.9], np.float32), axis=1) + .8 * B.ruido(L, 4, 23, 2)
        base = B.tinta(base, ma["vale"] * .55, .8 * B.suave(5.0, 2.2, q))
        base = B.tinta(base, ma["vale"], .4 * np.exp(-((q - 7.5) / 1.6) ** 2))
    ponta = zona[w] == Z["cabo_ponta"]
    base *= (1 - .42 * B.suave(26, 0, S) * (.75 + .25 * B.ruido(L, 6, 24, 2)))[:, None]       # pé, encardido do chão
    base[ponta] *= (.86 + .10 * tom[ponta])[:, None]
    calor = B.suave(1500, 1760, S)                           # perto do forno: seca e tostada
    base = B.tinta(base, ma["paleta"], .35 * calor)
    grao = B.suave(-.2, .6, B.ruido(L, 1.3, 25, 2, (1, 1, 1.6))) * B.suave(-.3, .6, B.ruido(L, 34, 26, 4))
    farinha = np.clip(grao * (.55 * calor + .15 * B.suave(1200, 1000, S) * B.suave(80, 200, S)), 0, .6)
    crv = zona[w] == Z["cravilha"]
    if crv.any():
        base[crv] = ma["vale"] * (1.15 + .22 * tom[crv])[:, None]
        farinha[crv] *= .5
    # por baixo, a ponta das cravilhas aparece rente na língua
    bx = (zona[w] == Z["lingua"]) & (nrm[w][:, 0] < -.4)
    for cy, cs in CRAVILHAS:
        q = np.hypot(L[:, 1] - _CEN[1] - cy, S - cs)
        base = B.tinta(base, ma["vale"] * 1.1, bx * B.suave(4.7, 4.2, q))
        base = B.tinta(base, ma["vale"] * .3, bx * .9 * np.exp(-((q - 4.8) / .5) ** 2))
    base = B.tinta(base, po, farinha)
    cor[w] = base
    rug[w] = np.clip(.76 - .30 * np.clip(pg, 0, 1) + .05 * tom + .22 * farinha, .42, .97)
    faceta = B.ruido(L, 26, 27, 1, (1, 1, 5))                # plaina: facetas compridas
    h[w] = rel * 1.7 * (1 - .72 * np.clip(pg, 0, 1)) + .30 * faceta

    f = ~w                                                   # ---- paleta ----
    if f.any():
        L, S, Y, z_ = loc[f], s[f], y[f], zona[f]
        cima = (z_ == Z["topo"]) | (z_ == Z["chanfro"])
        fund = z_ == Z["fundo"]
        # veio ao comprido: linhas que abrem em volta do coração da tábua
        q = L.copy()
        q[:, 1] += 5.5 * B.ruido(L, 110, 31, 2, (1, 1, 2.2)) + 14 * np.exp(-((Y + 38) / 46) ** 2) * ((S - 1895) / 155) ** 2
        q[:, 1] += 16 * np.sin(q[:, 1] / 61 + .7)            # anéis juntos num lado da tábua e largos no outro
        fase = (q[:, 1] + .7 * q[:, 0]) / 9.5 + .35 * B.ruido(L, 34, 32, 2, (1, 1, 5))
        a, qual = fase - np.floor(fase), np.floor(fase)
        forte = .30 + .70 * np.abs(np.sin(qual * 12.9898) * 43758.5453 % 1)               # nenhum anel igual ao vizinho
        tardio = forte * np.where(a < .82, np.exp(-((a - .82) / .20) ** 2), np.exp(-((a - .82) / .05) ** 2))
        fibra = B.ruido(L, 1.7, 33, 2, (1, 1, 26))
        poro = B.suave(.30, .72, B.ruido(L, 1.6, 34, 2, (1, 1, 15)))
        base = np.broadcast_to(ma["paleta"], (f.sum(), 3))
        base = B.tinta(base, ma["paleta_crista"], np.clip(.35 + .5 * fibra + .5 * B.ruido(L, 60, 35, 3), 0, 1))
        base = B.tinta(base, ma["paleta_vale"], np.clip(.60 * tardio + .50 * poro - .28 * fibra + .25 * B.ruido(L, 45, 46, 3, (1, 1, 2)), 0, .9))
        g_ = np.degrees(np.arctan2(Y, S - DISCO_S))          # da posição, e não de `rel`: há triângulo que cruza o disco todo
        ga = np.radians(g_)
        raio = DISCO_R + np.sin(2 * ga + .6) + .8 * np.sin(3 * ga + 1.9) - np.exp(-(g_ / 30) ** 2)
        dist = np.where(z_ == Z["aro"], 0, np.maximum(raio - np.hypot(Y, S - DISCO_S), 0))
        # tostado geral para a frente, e o arco queimado de 25 com beira incerta
        ondula = 6.5 * B.ruido(L, 26, 36, 4) + 2.2 * B.ruido(L, 5, 37, 2)
        frente = B.suave(92, 58, np.abs(g_ - 3) + .7 * ondula)
        base = B.tinta(base, B.lin("#8A5F36"), .62 * B.suave(74, 12, dist + 1.6 * ondula) * B.suave(120, 60, np.abs(g_ - 3)) * (.85 + .15 * fibra))
        q_ = np.clip(B.suave(QUEIMADO + 9, QUEIMADO - 8, dist + ondula) * frente, 0, 1)
        base = B.tinta(base, ma["queimado"], q_ * (.88 + .12 * fibra))
        carvao = B.suave(13, 2, dist + .7 * ondula) * frente
        base = B.tinta(base, ma["queimado"] * .42, .88 * carvao)
        # por baixo: raspada na pedra do forno, mais parda
        base = B.tinta(base, ma["paleta_vale"], .30 * fund)
        risca = B.suave(.52, .74, B.ruido(L, 1.7, 38, 1, (1, 1, 46)))
        base = B.tinta(base, ma["paleta_crista"], (.45 * fund + .28 * cima) * risca * (1 - q_))
        # farinha: no poro e no veio aberto, mais no meio, onde assenta o pão
        meio = B.suave(150, 40, np.hypot(Y, S - 1905) + 26 * B.ruido(L, 42, 39, 3))
        grao = B.suave(-.25, .55, B.ruido(L, 1.4, 40, 2)) * B.suave(-.45, .55, B.ruido(L, 30, 44, 4))     # pó: grão fino em manchas largas
        fa = np.clip(cima * (1 - .85 * q_) * meio * (.10 + .62 * poro + .46 * grao), 0, .75)
        base = B.tinta(base, po, fa)
        # racha: sombra e beira escura; volta das cravilhas
        P = np.stack([Y, S], -1)
        dr, t = _ate_segmento(P, (RACHA_Y, 1741), (RACHA_Y, RACHA_FIM))
        dr = dr + .5 * B.ruido(L, 9, 41, 2, (1, 1, 3))
        base = B.tinta(base, ma["queimado"] * .38, cima * .92 * B.suave(1.9 - 1.1 * t, .5, dr))       # na leve ela é só isto
        for cy, cs in CRAVILHAS:
            q = np.hypot(Y - cy, S - cs)
            base = B.tinta(base, ma["vale"] * 1.15, cima * B.suave(4.8, 4.3, q))      # na leve a cravilha é só pintura
            base = B.tinta(base, ma["vale"] * .30, cima * .85 * np.exp(-((q - 5.0) / .8) ** 2))
        base[z_ == Z["racha"]] = ma["queimado"] * .45
        # sombra onde a tábua assenta no pescoço
        ling = fund * B.suave(37, 30, np.abs(Y)) * B.suave(1868, 1858, S)
        base *= (1 - .45 * ling)[:, None]
        cor[f] = base
        rug[f] = np.clip(.86 + .09 * q_ + .10 * fa - .16 * cima * (1 - meio) * (1 - q_) * B.suave(10, 60, dist) + .03 * fibra, .5, .97)
        greta = B.suave(.12, .02, np.abs(B.ruido(L, 9, 43, 2, (1, 1, 2.6)))) * carvao             # carvão gretado
        h[f] = -.34 * tardio + .10 * fibra - .26 * poro + .28 * B.ruido(L, 30, 42, 2, (1, 1, 1.6)) - .5 * greta - .10 * risca + .10 * fa
    return np.clip(cor, 0, 1), rug, met, h


def pintor_carimbo(c):
    d = carregar_design(AQUI)["cores_pintadas"]
    ma, li = {k: B.lin(v) for k, v in d["madeira"].items()}, {k: B.lin(v) for k, v in d["linho"].items()}
    loc, zona = c["loc"], c["zona"]
    Z = ZONAS
    N = len(loc)
    cor, rug, met, h = _vazio(N)
    w = c["mat"] == "madeira__carimbo"
    L = loc[w]
    z_ = zona[w]
    tom, rel = B.veio(L, 5, 3.0, 9)
    base = B.tinta(np.broadcast_to(ma["carimbo"], (w.sum(), 3)), ma["carimbo_vale"], np.clip(.10 - .60 * tom, 0, .85))
    base = B.tinta(base, ma["carimbo_crista"], np.clip(.45 * tom + .35 * B.ruido(L, 16, 51, 3), 0, .8))
    r = np.hypot(L[:, 0], L[:, 2])
    quina = np.clip(B.suave(29, 34, r) * (L[:, 1] < -FURO_Y + 2) + B.suave(18, 28, L[:, 1]) * .8, 0, 1) * (.75 + .25 * B.ruido(L, 8, 52, 3))
    base = B.tinta(base, ma["carimbo_crista"] * 1.12, .60 * quina)
    fundo = np.clip((L[:, 1] - FACE_Y) / SULCO, 0, 1) * (z_ == Z["sulco"])
    P = np.stack([L[:, 0], L[:, 2]], -1)
    perto = np.full(len(L), 99.0, np.float32)
    for x0, zz0, x1, zz1, meia in RISCOS:
        q, t = _ate_segmento(P, (x0, zz0), (x1, zz1))
        perto = np.minimum(perto, q / meia)
    face = L[:, 1] < FACE_Y + SULCO + .3
    if not (zona == Z["sulco"]).any():                       # leve: o sulco é pintado e entra no relevo
        fundo = np.where(face, np.clip(1.15 - perto, 0, 1), 0)
        h[w] -= 1.2 * fundo
    base = B.tinta(base, ma["carimbo_vale"] * .7, .55 * B.suave(.10, .5, fundo))
    massa = np.clip(B.suave(.35, .85, fundo + .30 * B.ruido(L, 5, 53, 3)) + .34 * face * B.suave(1.9, 1.0, perto + .8 * B.ruido(L, 3.5, 57, 3)) * B.suave(-.1, .5, B.ruido(L, 1.3, 58, 2)), 0, 1)
    base = B.tinta(base, ma["massa_seca"], .86 * massa)
    furo = np.hypot(L[:, 1], L[:, 2])                        # boca do furo no cabinho, dos dois lados
    k = B.suave(3.3, 2.5, furo) * (np.abs(L[:, 0]) > 4)
    base = B.tinta(base, ma["carimbo_vale"] * .28, .95 * k)
    cor[w], rug[w] = base, np.clip(.60 + .05 * tom - .20 * quina + .30 * massa, .38, .95)
    h[w] += rel * .8 + .16 * B.ruido(L, 12, 54, 2) - .8 * k + .25 * massa * B.ruido(L, 1.6, 55, 2)

    f = ~w                                                   # cordão de linho, torcido
    if f.any():
        L, R = loc[f], c["rel"][f]
        t = (R[:, 1] + R[:, 0] * 1.15) / 3.4
        a = np.abs((t - np.floor(t)) - .5) * 2
        k = np.clip(1 - a ** 2.4, 0, 1)
        base = B.tinta(np.broadcast_to(li["vale"] * .8, (f.sum(), 3)), li["base"], B.suave(.05, .6, k))
        base = B.tinta(base, li["crista"], .6 * B.suave(.6, 1, k) * (.7 + .3 * B.ruido(L, 5, 56, 2)))
        base = base * (1 - .22 * B.suave(230, 300, L[:, 2]))[:, None]        # suor na nuca
        cor[f], rug[f], h[f] = base, .92, .35 * k
    return np.clip(cor, 0, 1), rug, met, h


PROPS = {"pa": (pa, pintor_pa, 2048, "sec_arma"), "carimbo": (carimbo, pintor_carimbo, 512, "sec_carimbo")}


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
            print(f"[maria] {arq}: {o['triangulos']} triângulos, {B.conferir(o)}")
