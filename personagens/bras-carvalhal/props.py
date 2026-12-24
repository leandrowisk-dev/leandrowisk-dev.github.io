"""Props do Brás Carvalhal (setor Props): cesto, as quatro cargas de trocar, as correias e o pau de carvalho. Ver props.md.

    import props
    ce = props.cesto("cheia"); props.posicionar(ce, arm, "sec_cesto", props.matriz_cesto())              # ou "leve"
    ra = props.opc_raios("cheia"); props.posicionar(ra, arm, "sec_cesto", props.matriz_cesto())          # idem opc_cabos, opc_corda, opc_tabuas
    co = props.correias("cheia", caminhos=[esquerda, direita], normal=f)                                 # por cima da túnica
    pa = props.pau("cheia"); props.posicionar(pa, arm)                                                   # sec_arma

CESTO e CARGAS: origem = pivô `sec_cesto`, (0, 140, 1300) no mundo, no meio da parede da frente; eixos do mundo. As cargas já nascem no lugar.
CORREIAS: o referencial é o dos caminhos que receber (mm); sem eles, o mundo, em medidas estimadas.
PAU: origem = eixo da haste no centro da palma direita (s 250); +Z para o encaixe; +X = de um dente do rasgo para o outro (através dele vê-se ao longo de Y).
No código, `s` = mm a partir da ponta lisa. `python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png.
"""
import math
import pathlib
import sys

import bpy  # noqa: F401  (carrega o mathutils)
import numpy as np
from mathutils import Matrix, Vector

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
import props_base as B                                                       # noqa: E402
import texturas as T                                                         # noqa: E402
from blender_lib import carregar_design, material                            # noqa: E402

# ==========================================================================
# Medidas do design (mm)
# ==========================================================================
PAU, ORIGEM_S, PAU_R = 1300.0, 250.0, 23.0
ENCAIXE, CABECA, RASGO = (1140.0, 1300.0), 62.0, (24.0, 70.0)
PEGAS = {"parada_andar_correr_attack": {"direita": 250.0, "esquerda": 640.0}}
PEGAS_LOCAL = {p: {k: (0.0, 0.0, (s - ORIGEM_S) / 1000) for k, s in v.items()} for p, v in PEGAS.items()}
PIVO = (0.0, 140.0, 1300.0)
BOCA, BASE, Z0, Z1 = (340.0, 270.0), (290.0, 230.0), -400.0, 60.0
ARO, FUNDO_FALSO, QUINA = 26.0, 70.0, 40.0
TIRAS, FIADAS = 6, 9                                         # por lado; na altura
BASTIDOR = 24 * 37.0                                         # mm de pintura à volta do cesto: a tira vertical k fica em (k + 0,5) × 37

ZONAS = {"parede": 0, "aro": 1, "atado": 2, "dentro": 3, "boca": 4, "fundo": 5, "lasca": 6, "vara": 10, "topo": 11, "maco": 12, "maco_topo": 13, "rolo": 15, "tabua": 16, "tabua_topo": 17,
         "pau": 20, "pau_topo": 21, "encaixe": 22, "rasgo": 23, "correia": 30, "correia_lado": 31, "no": 32}
SUPERFICIES = {"cesto": ("#A37B4E", 0.70, 0.0), "cesto__boca": ("#3A2A1C", 0.90, 0.0), "carvalho": ("#B0956E", 0.64, 0.0), "couro": ("#5A4030", 0.50, 0.0), "linho": ("#C4B99C", 0.90, 0.0)}


def _mats(m, *chaves):
    m = m or {}
    return {k: m.get(k) or material(k, *SUPERFICIES[k]) for k in chaves}


def _cheia(v):
    if v not in ("cheia", "leve"):
        raise ValueError(f"versao = {v!r}: use 'cheia' ou 'leve'")
    return v == "cheia"


def posicionar(ob, arm, osso="sec_arma", mt=None):
    """Prende 100% em `osso`, no descanso. `mt` = peça -> mundo (padrão: a matriz do osso)."""
    return B.prender_no_osso(ob, arm, osso, mt)


def matriz(palma_mm, direcao, face=(0, -1, 0), s_palma=None):
    """Arma -> mundo (m): a palma em `s_palma` (padrão: a origem), +Z em `direcao`, +X para o lado de `face`."""
    z = Vector(direcao).normalized()
    x = Vector(face)
    x = (x - x.dot(z) * z).normalized()
    mt = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    mt.translation = Vector(palma_mm) / 1000 - z * ((ORIGEM_S if s_palma is None else s_palma) - ORIGEM_S) / 1000
    return mt


def matriz_na_tpose(palma_mm):
    """Deitada ao longo de Y, +Z para trás e +X para cima."""
    return matriz(palma_mm, (0, 1, 0), (0, 0, 1))


def _fita(M, parte, caminho, normal, largura, grosso, n, zona, mat):
    """Fita de couro assente num caminho aberto (mm), sem a face de baixo. `normal(p)` = para fora do pano. Devolve as seções."""
    C = np.array(caminho, float)
    ac = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    X = np.r_[[2 * C[0] - C[1]], C, [2 * C[-1] - C[-2]]]     # Catmull-Rom
    q = []
    for v in np.linspace(0, ac[-1], n):
        i = min(int(np.searchsorted(ac, v, "right")) - 1, len(C) - 2)
        t = (v - ac[i]) / (ac[i + 1] - ac[i])
        a, b, c, d = X[i:i + 4]
        q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    A, w = [], largura / 2
    for i, p in enumerate(q):
        t = Vector(q[min(i + 1, n - 1)] - q[max(i - 1, 0)]).normalized()
        k = Vector(normal(tuple(p)))
        k = (k - k.dot(t) * t).normalized()
        b = t.cross(k)
        A.append([tuple(Vector(p) + b * x + k * y) for x, y in ((-w, 0), (w, 0), (w * .88, grosso), (-w * .88, grosso))])
    ac = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(q, q[1:])])]
    M.fixas.add(parte)
    lado = math.hypot(w * .12, grosso)
    U = {1: (-w * .88 - lado, -w * .88), 2: (-w * .88, w * .88), 3: (w * .88, w * .88 + lado)}
    for i in range(n - 1):
        for j in (1, 2, 3):
            k = (j + 1) % 4
            (a, b), y0, y1 = U[j], ac[i], ac[i + 1]
            M.f(parte, [A[i][j], A[i][k], A[i + 1][k], A[i + 1][j]], [(a, y0), (b, y0), (b, y1), (a, y1)],
                zona if j == 2 else zona + "_lado", parte, f"{parte}{i * 3 // n}", mat)
    for i, f in ((0, A[0]), (n - 1, A[-1][::-1])):
        M.f(parte, f[::-1], [(p[0], p[2]) for p in f[::-1]], zona + "_lado", f"{parte}t{i}", f"{parte}t{i}", mat)
    return A

def matriz_cesto(pivo_mm=PIVO):
    return Matrix.Translation(Vector(pivo_mm) / 1000)


def matriz_na_pose(palma_mm=(-230, -260, 900), direcao=(.70, -.05, .712)):
    """Atravessado à frente do corpo, o rasgo visto de frente."""
    d = Vector(direcao).normalized()
    return matriz(palma_mm, direcao, Vector((0, -1, 0)).cross(d))


# ==========================================================================
# Cesto
# ==========================================================================

def _lados(z):
    """Meia largura, profundidade e barriga na altura z."""
    t = (z - Z0) / (Z1 - Z0)
    b = 6 * math.sin(math.pi * min(t * 1.08, 1))
    return (BASE[0] + (BOCA[0] - BASE[0]) * t) / 2 + b - 5, BASE[1] + (BOCA[1] - BASE[1]) * t - 5 + b


def _quadro(z, u, fora=0.0):
    """Ponto do retângulo de quinas redondas, na fração u (0 a 1) do perímetro, a partir do meio da frente, para a direita dele."""
    hx, prof = _lados(z)
    r = QUINA
    # a frente é reta e fica no y 0: a barriga só cresce para os lados e para trás
    x0, x1, y0, y1 = -hx, hx, 8.0, prof
    seg = [("l", (0, y0), (x0 + r, y0)), ("a", (x0 + r, y0 + r), 270), ("l", (x0, y0 + r), (x0, y1 - r)), ("a", (x0 + r, y1 - r), 180), ("l", (x0 + r, y1), (x1 - r, y1)), ("a", (x1 - r, y1 - r), 90),
           ("l", (x1, y1 - r), (x1, y0 + r)), ("a", (x1 - r, y0 + r), 0), ("l", (x1 - r, y0), (0, y0))]
    comp = [math.dist(s[1], s[2]) if s[0] == "l" else math.pi / 2 * r for s in seg]
    d = (u % 1.0) * sum(comp)
    for s, c in zip(seg, comp):
        if d <= c + 1e-6:
            break
        d -= c
    if s[0] == "l":
        dx, dy = (s[2][0] - s[1][0]) / c, (s[2][1] - s[1][1]) / c
        p, n = (s[1][0] + dx * d, s[1][1] + dy * d), (dy, -dx)
        if (p[0] + n[0] - 0) ** 2 + (p[1] + n[1] - prof / 2) ** 2 < p[0] ** 2 + (p[1] - prof / 2) ** 2:
            n = (-n[0], -n[1])
    else:
        a = math.radians(s[2] - 90 * d / c)
        n = (math.cos(a), math.sin(a))
        p = (s[1][0] + r * n[0], s[1][1] + r * n[1])
    return (p[0] + n[0] * fora, p[1] + n[1] * fora, z)


def _marcas(por_quina, por_lado):
    """Frações do perímetro com `por_quina` pontos em cada quina e `por_lado` no meio de cada lado."""
    hx, prof = _lados(Z1)
    x, y, arco = 2 * (hx - QUINA), prof - 8 - 2 * QUINA, math.pi / 2 * QUINA
    out, d = [], -x / 2
    for lado in (x, y, x, y):
        out += [d + lado * (k + 1) / (por_lado + 1) for k in range(por_lado)]
        d += lado
        out += [d + arco * k / (por_quina - 1) for k in range(por_quina)]
        d += arco
    tot = 2 * x + 2 * y + 4 * arco
    out = [v / tot for v in out]
    return sorted(v % 1 for v in out)


def cesto(versao="cheia", m=None):
    """Boca 340 × 270, base 290 × 230, 460 de alto. Tiras verticais e aro em malha; fiadas pintadas. `cesto` e `cesto__boca` (dentro)."""
    cheia = _cheia(versao)
    K, O = "cesto", "cesto__boca"
    M = B.Malha()
    N = 4 * TIRAS
    # parede: três pontos por tira vertical (as duas beiras altas e a junta funda)
    alt = [Z0, Z0 + 150, Z0 + 310, Z1 - 16] if cheia else [Z0, Z0 + 230, Z1 - 16]
    if cheia:
        us = [((k + f) / N, e, (k + f) * 37) for k in range(N) for f, e in ((0, -2.2), (.09, 1.8), (.91, 1.8))]
    else:
        us = [(u, .8, u * BASTIDOR) for u in _marcas(2, 1)]                  # as mesmas quinas do aro: não abre fresta
    A = [[_quadro(z, u, e - (3 if z == alt[-1] else 0)) for u, e, _ in us] for z in alt]
    M.fixas.add("parede")
    n = len(us)
    for i in range(len(A) - 1):
        for j in range(n):
            k = (j + 1) % n
            a, b = us[j][2], us[k][2] if k else us[0][2] + BASTIDOR
            f = int(a // (BASTIDOR / 4)) if b <= BASTIDOR else 0
            if not cheia:
                f = j // 3
            uv = [(a, alt[i]), (b, alt[i]), (b, alt[i + 1]), (a, alt[i + 1])]
            if cheia and k == 0:
                f = 3
            M.f("parede", [A[i][j], A[i][k], A[i + 1][k], A[i + 1][j]][::-1], uv[::-1], "parede", "parede", f"p{f}", K)
    c = 24 if cheia else 12
    base = [_quadro(Z0 + 1.5, (k + .5) / c, -1) for k in range(c)]
    M.fixas |= {"base", "falso"}
    B.tampa(M, "base", base, "fundo", "base", "base", O, (1, 0, 0), (0, 1, 0))
    # aro: tira de 26 dobrada por cima da boca
    ue = _marcas(4, 2) if cheia else _marcas(2, 1)
    if cheia:
        perf = [(Z1 - ARO, 1.0, "aro"), (Z1 - ARO + 1, 6.2, "aro"), (Z1 - 3, 7.2, "aro"), (Z1, 4.0, "aro"), (Z1, -5.0, "aro"), (Z1 - 4, -8.0, "dentro"), (Z1 - FUNDO_FALSO, -9.0, None)]
    else:
        perf = [(Z1 - ARO, 5.5, "aro"), (Z1, 5.5, "aro"), (Z1, -7.0, "dentro"), (Z1 - FUNDO_FALSO, -9.0, None)]
    comp = B.acumulado([(e, z, 0) for z, e, _ in perf])
    R = [[_quadro(z, u, e) for u in ue] for z, e, _ in perf]
    for i in range(len(R) - 1):
        zo = perf[i][2]
        for j in range(c):
            k = (j + 1) % c
            a = ue[j] * BASTIDOR
            b = (ue[k] if k else ue[0] + 1) * BASTIDOR
            uv = [(a, comp[i]), (b, comp[i]), (b, comp[i + 1]), (a, comp[i + 1])]
            M.f("aro", [R[i][j], R[i][k], R[i + 1][k], R[i + 1][j]][::-1], uv[::-1], zo, "aro" if zo == "aro" else "dentro",
                f"{'ar' if zo == 'aro' else 'de'}{int(j >= c / 2)}", K if zo == "aro" else O)
    M.fixas.add("aro")
    B.tampa(M, "falso", R[-1][::-1], "boca", "boca", "boca", O, (1, 0, 0), (0, 1, 0))
    if cheia:
        for t in range(16):                                  # vime que ata o aro: laçada inclinada
            u, du, w = (t + .5) / 16 + .004 * math.sin(t * 5), .010, .0046
            p = [(Z1 - ARO - 4, 2.0, -du), (Z1 - ARO + 1, 8.4, -du * .7), (Z1 - 2, 9.2, du * .5), (Z1 + 2.2, 1.0, du), (Z1 - 5, -9.4, du * 1.2)]
            q = [[_quadro(z, u + d + g, e) for g in (-w, w)] for z, e, d in p]
            cc = B.acumulado([a[0] for a in q])
            nome = f"at{t}"
            M.fixas.add(nome)
            for i in range(len(q) - 1):
                M.f(nome, [q[i][0], q[i][1], q[i + 1][1], q[i + 1][0]][::-1], [(0, cc[i]), (8, cc[i]), (8, cc[i + 1]), (0, cc[i + 1])][::-1], "atado", nome, nome, K)
        for i, (u, z, s) in enumerate(((.115, -92, 1), (.62, -215, -1), (.885, -330, -1))):       # pontas de tira a levantar nas quinas
            nome = f"la{i}"
            M.fixas.add(nome)
            q = [[_quadro(z + g, u + d * s, e) for g in (-15, 15)] for d, e in ((0, 2.5), (.026, 6), (.048, 17))]
            for a, b, x in zip(q, q[1:], (0, 24)):
                f = [a[0], b[0], b[1], a[1]]
                uv = [(x, 0), (x + 24, 0), (x + 24, 30), (x, 30)]
                M.f(nome, f if s < 0 else f[::-1], uv if s < 0 else uv[::-1], "lasca", nome, nome, K)
    return B.montar(M, "cesto", _mats(m, K, O), ZONAS, ordem=(K, O))


# ==========================================================================
# Cargas: já no lugar, no referencial do cesto
# ==========================================================================

def _vara(M, nome, a, b, r, lados, cheia, ponta=None, oval=.86, z0="vara", mat="carvalho", bojo=None):
    """Vara de `a` a `b` (mm), falquejada: seção um pouco oval. `ponta` = (lado, comprimento) do espigão quadrado. Pintada na direção dela."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.cross(Vector((0, 1, 0))).normalized()
    v = d.cross(u)
    L = (b - a).length
    i = sum(map(ord, nome))
    M.loc[nome] = lambda p: ((Vector(p) - a).dot(u) + 97 * (i % 7), (Vector(p) - a).dot(v) + 61 * (i % 5), (Vector(p) - a).dot(d) + 700 * (i % 3))
    fim = L - (ponta[1] if ponta else 0)
    perf = bojo or ([(0, 1), (fim * .55, 1.05), (fim - 4, .97), (fim, .80)] if cheia else [(0, 1.05), (fim, 1.05)])
    an = [[tuple(a + d * (t * fim if bojo else t) + u * (r * k * math.cos(g)) + v * (r * k * oval * math.sin(g))) for g in (2 * math.pi * (q + .5) / lados for q in range(lados))] for t, k in perf]
    B.loft(M, nome, an, z0, nome, nome, mat)
    M.fixas.add(nome)                                        # aberta em baixo, dentro do cesto
    B.tampa(M, nome, an[-1], "topo", nome + "t", nome + "t", mat, u, v)
    if ponta:
        w = ponta[0] / 2
        q = [[tuple(a + d * t + u * (x * k) + v * (y * k)) for x, y in ((w, w), (-w, w), (-w, -w), (w, -w))] for t, k in ((fim - 3, 1), (L - 3, .94), (L, .80))]
        B.loft(M, nome, q, "topo", nome + "p", nome + "p", mat)
        B.tampa(M, nome, q[-1], "topo", nome + "q", nome + "q", mat, u, v)


FUNDO = Z1 - FUNDO_FALSO - 3.0                               # as varas somem no fundo falso


def opc_raios(versao="cheia", m=None):
    """Cinco raios de roda Ø 30, um com o espigão quadrado. Topos de z 1560 a 1740, a tombar para a direita dele."""
    cheia = _cheia(versao)
    M = B.Malha()
    for i, (a, b, p) in enumerate((((-20, 70), (-128, 98, 392), None), ((20, 150), (-66, 186, 437), (20, 46)), ((60, 80), (0, 92, 322), None), ((-70, 160), (-172, 214, 300), None), ((85, 175), (62, 222, 260), None))):
        _vara(M, f"r{i}", (*a, FUNDO), b, 15, 8 if cheia else 4, cheia, p if cheia else None)
    return B.montar(M, "opc_raios", _mats(m, "carvalho"), ZONAS)


def opc_cabos(versao="cheia", m=None):
    """Três cabos de ferramenta Ø 34, sem ferro, e um maço de madeira de 130 × 90. Topos de z 1540 a 1700."""
    cheia = _cheia(versao)
    M = B.Malha()
    n = 8 if cheia else 4
    for i, (a, b) in enumerate((((-30, 80), (-116, 96, 400)), ((30, 165), (-34, 196, 330)), ((-85, 170), (-168, 216, 262)))):
        # cabo de machado: cintura fina e punho cheio no fim
        _vara(M, f"r{i}", (*a, FUNDO), b, 17, n, cheia, None, .74, bojo=[(0, .92), (.55, .90), (.80, .96), (.95, 1.12), (1, .82)] if cheia else None)
    a, b = Vector((85, 120, FUNDO)), Vector((70, 128, 240))
    d = (b - a).normalized()
    _vara(M, "mc", a, a + d * 178, 14, n, cheia)
    u = Vector((1, .25, 0))
    e = (u - u.dot(d) * d).normalized()                      # o eixo da cabeça do maço, deitado
    f, c = d.cross(e), a + d * 205
    k = 10 if cheia else 6
    perf = [(-65, 36), (-58, 43), (0, 45), (58, 43), (65, 36)] if cheia else [(-65, 43), (65, 43)]
    M.loc["maco"] = lambda p: ((Vector(p) - c).dot(d), (Vector(p) - c).dot(f), (Vector(p) - c).dot(e))
    A = [[tuple(c + e * t + d * (r * math.cos(g)) + f * (r * math.sin(g))) for g in (2 * math.pi * q / k for q in range(k))] for t, r in perf]
    B.loft(M, "maco", A, "maco", "maco", "maco", "carvalho", de=k // 2)
    for q, s in ((A[0], "a"), (A[-1], "b")):
        B.tampa(M, "maco", q, "maco_topo", "m" + s, "m" + s, "carvalho", f, d)
    return B.montar(M, "opc_cabos", _mats(m, "carvalho"), ZONAS)


def _secao_do_rolo(cheia):
    """Seção (raio, altura) do rolo de corda: três voltas à vista por fora, duas por cima. Devolve (pontos, juntas ao longo da seção)."""
    if not cheia:
        return [(112, -28), (113, 27), (66, 30), (62, -16)], [18, 36, 80]
    sec, fim = [], []
    for (x, y), arco in (((104, -21), (-100, 30)), ((104.5, 0), (-32, 32)), ((102, 21), (-30, 118)), ((80, 24), (62, 128)), ((67, 6), (95, 215))):
        sec += [(x + 11 * math.cos(math.radians(g)), y + 11 * math.sin(math.radians(g))) for g in arco]
        fim.append(len(sec) - 1)
    q = B.acumulado([(x, y, 0) for x, y in sec])
    return sec, [(q[i] + q[i + 1]) / 2 for i in fim[:-1]]


def opc_corda(versao="cheia", m=None):
    """Rolo de corda de 230 pousado na boca, encostado às varas, e dois raios que o atravessam. `linho` e `carvalho`."""
    cheia = _cheia(versao)
    M = B.Malha()
    c = Vector((-4, 148, Z1 + 6))                           # encostado: atrás monta no aro, à frente desce para dentro da boca
    eixo = Vector((-.08, -.32, 1)).normalized()
    u = eixo.orthogonal().normalized()
    v = eixo.cross(u)
    for i, (a, b) in enumerate((((-20, 128), (-70, 146, 418)), ((20, 142), (10, 178, 292)))):
        _vara(M, f"r{i}", (*a, FUNDO), b, 15, 8 if cheia else 4, cheia)
    sec, n = _secao_do_rolo(cheia)[0], 20 if cheia else 10
    P = [[tuple(c + (u * math.cos(g) + v * math.sin(g)) * (x * (1 + .02 * math.sin(3 * g + 1))) + eixo * (y + 2 * math.sin(2 * g + x * .05))) for x, y in sec] for g in (2 * math.pi * k / n for k in range(n))]
    P.append(P[0])
    comp = [2 * math.pi * 96 * k / n for k in range(n + 1)]
    q = B.acumulado([(x, y, 0) for x, y in sec])
    M.fixas.add("rolo")                                      # sem a face de baixo, que assenta no aro
    for i in range(n):
        for j in range(len(sec) - 1):
            M.f("rolo", [P[i][j], P[i][j + 1], P[i + 1][j + 1], P[i + 1][j]][::-1], [(q[j], comp[i]), (q[j + 1], comp[i]), (q[j + 1], comp[i + 1]), (q[j], comp[i + 1])][::-1],
                "rolo", "rolo", f"ro{int(i >= n / 2)}", "linho")
    return B.montar(M, "opc_corda", _mats(m, "linho", "carvalho"), ZONAS, ordem=("linho", "carvalho"))


def opc_tabuas(versao="cheia", m=None):
    """Duas tábuas de 120 × 22, a desencontrar. Topos em z 1640 e 1700."""
    cheia = _cheia(versao)
    M = B.Malha()
    for i, (a, b, giro) in enumerate((((30, 92), (-58, 104, 380), .10), ((0, 158), (-20, 196, 340), -.16))):
        a, b = Vector((*a, FUNDO)), Vector(b)
        d = (b - a).normalized()
        u = Vector((math.cos(giro), math.sin(giro), 0))
        u = (u - u.dot(d) * d).normalized()
        v = d.cross(u)
        L, nome = (b - a).length, f"ta{i}"
        M.loc[nome] = lambda p, a=a, u=u, v=v, d=d, i=i: ((Vector(p) - a).dot(v) + 90 * i, (Vector(p) - a).dot(u) + 300 * i, (Vector(p) - a).dot(d))
        w, e, f = 60, 11, 2.2
        sec = ((w, -e + f), (w, e - f), (w - f, e), (-w + f, e), (-w, e - f), (-w, -e + f), (-w + f, -e), (w - f, -e)) if cheia else ((w, -e), (w, e), (-w, e), (-w, -e))
        tp = lambda x, i=i: (-9 if i else 7) * x / 60                                          # topo serrado um pouco torto            # noqa: E731
        A = [[tuple(a + u * (x * k) + v * (y * (k if k == 1 else .84)) + d * (0 if t == 0 else L + t + tp(x))) for x, y in sec] for t, k in (((0, 1), (-2.4, 1), (-.01, .965)) if cheia else ((0, 1), (-.01, 1)))]
        M.fixas.add(nome)
        B.loft(M, nome, A, "tabua", lambda q, j, nome=nome: nome + ("c" if q else ""), nome, "carvalho", comp=[0, L - 2.4, L] if cheia else [0, L], de=1)
        B.tampa(M, nome, A[-1], "tabua_topo", nome + "t", nome + "t", "carvalho", u, v)
    return B.montar(M, "opc_tabuas", _mats(m, "carvalho"), ZONAS)


# ==========================================================================
# Correias
# ==========================================================================

def _caminhos_padrao():
    """Do aro do cesto, por cima do ombro, à axila e de volta ao cesto. Mundo, T-pose; túnica estimada."""
    e = [(96, 146, 1330), (100, 112, 1398), (106, 52, 1424), (110, -18, 1404), (112, -74, 1346), (114, -112, 1262), (128, -112, 1180), (152, -66, 1118), (164, 6, 1092), (154, 84, 1080), (126, 146, 1070)]
    return [e, [(-x, y, z) for x, y, z in e]]


def correias(versao="cheia", m=None, caminhos=None, normal=None, largura=32.0, grosso=3.4, no_em=.44):
    """As duas alças de 32, por caminhos abertos (mm): a primeira é a esquerda dele e leva o nó de remendo, na fração `no_em` do caminho.
    `couro`. Sai sem pesos: no ombro, copie os da túnica; da axila para trás, `sec_cesto`."""
    cheia = _cheia(versao)
    M = B.Malha()
    normal = normal or (lambda p: (p[0] * .8, p[1] - 30, max(0, p[2] - 1310) * 2.2))
    for i, C in enumerate(caminhos or _caminhos_padrao()):
        n = 25 if cheia else 9
        A = _fita(M, f"c{i}", C, normal, largura, grosso, n, "correia", "couro")
        if i == 0:
            k = round(no_em * (n - 1))
            q, p = [Vector(x) for x in A[k]], [Vector(x) for x in A[k + 1]]
            c = (q[0] + q[1] + p[0] + p[1]) / 4
            d, x = (p[0] - q[0]).normalized(), (q[1] - q[0]).normalized()
            z = x.cross(d)
            z = z if z.dot(q[2] - q[1]) > 0 else -z
            # duas voltas da tira, uma por cima da outra, e as duas pontas que sobram
            for t, (dz, g, w, h) in enumerate(((-7, .20, 10, 12), (8, -.32, 9, 15)) if cheia else ((0, -.2, 15, 13),)):
                e = (x * math.cos(g) + d * math.sin(g)).normalized()
                f = z.cross(e)
                P = [[tuple(c + d * dz + e * (19.5 * math.cos(a)) + z * (max(-1.0, h * math.sin(a) ** .8 if a not in (0, math.pi) else -1)) + f * y * (.72 + .28 * math.sin(a))) for y in (-w, w)] for a in (math.pi * r / (4 if cheia else 3) for r in range(5 if cheia else 4))]
                cc = B.acumulado([r[0] for r in P])
                nome = f"no{t}"
                M.fixas.add(nome)
                for r in range(len(P) - 1):
                    M.f(nome, [P[r][0], P[r][1], P[r + 1][1], P[r + 1][0]], [(-w, cc[r]), (w, cc[r]), (w, cc[r + 1]), (-w, cc[r + 1])], "no", nome, nome, "couro")
                if cheia:                                    # beiras: fecham a volta contra a correia
                    for lado, o in ((0, 1), (1, -1)):
                        b = [r[lado] for r in P]
                        M.f(nome, b[::-1] if o > 0 else b, [((Vector(v_) - c).dot(e) + 60 * (1 + lado), (Vector(v_) - c).dot(z)) for v_ in (b[::-1] if o > 0 else b)], "no", nome + str(lado), nome + str(lado), "couro")
            if cheia:
                for t, (g, L) in enumerate(((-.75, 44), (-2.2, 36))):
                    e = (x * math.cos(g) + d * -math.sin(g) * (1 if t == 0 else 1)).normalized()
                    f = z.cross(e)
                    b = c + z * 4
                    P = [[tuple(b + e * s + f * y + z * h) for y in (-6.5, 6.5)] for s, h in ((6, 3), (24, 5), (L, 1.5))]
                    nome = f"po{t}"
                    M.fixas.add(nome)
                    for r in range(2):
                        M.f(nome, [P[r][0], P[r][1], P[r + 1][1], P[r + 1][0]][::-1], [(-6.5, 20 * r), (6.5, 20 * r), (6.5, 20 * r + 20), (-6.5, 20 * r + 20)][::-1], "no", nome, nome, "couro")
    return B.montar(M, "correias_do_cesto", _mats(m, "couro"), ZONAS)


# ==========================================================================
# Pau
# ==========================================================================

def pau(versao="cheia", m=None):
    """Pau de carvalho de 1300 × 46, lavrado à enxó, com a cabeça quadrada de 62 e o rasgo aberto de 24 × 70. `carvalho`."""
    cheia = _cheia(versao)
    W, o = "carvalho", ORIGEM_S
    M = B.Malha()
    n = 8 if cheia else 6
    c = PAU_R / math.cos(math.pi / n) * (.97 if cheia else .95)
    S = [(0, .86), (6, 1), (210, .985), (470, 1.015), (760, .985), (1000, 1.01), (1150, 1)] if cheia else [(0, 1), (1145, 1)]
    R = [[(c * k * math.cos(g) + .8 * math.sin(s * .02), c * k * math.sin(g) + .7 * math.sin(s * .013 + 1), s - o) for g in (2 * math.pi * (q + .5) / n for q in range(n))] for s, k in S]
    B.loft(M, "pau", R, lambda i, j: "pau_topo" if cheia and i == 0 else "pau", "pau", lambda i, j: f"p{int(S[i][0] >= 470)}", W, comp=[s for s, _ in S], de=n // 2)
    B.tampa(M, "pau", R[0], "pau_topo", "pt", "pt", W, (1, 0, 0), (0, 1, 0))
    w, f, g = CABECA / 2, 3.2, RASGO[0] / 2
    s0, s1 = ENCAIXE
    corte = s1 - RASGO[1]
    # contorno do quadrado com as beiras do rasgo marcadas (x = ±12): bloco inteiro e, acima do corte, dois dentes
    if cheia:
        q = [(g, -w), (w - f, -w), (w, -w + f), (w, w - f), (w - f, w), (g, w), (-g, w), (-w + f, w), (-w, w - f), (-w, -w + f), (-w + f, -w), (-g, -w)]
        A = [[(x * k, y * k, s - o) for x, y in q] for s, k in ((s0, .70), (s0 + 14, 1), (corte, 1))]
    else:
        q = [(g, -w), (w, -w), (w, w), (g, w), (-g, w), (-w, w), (-w, -w), (-g, -w)]
        A = [[(x * k, y * k, s - o) for x, y in q] for s, k in ((s0, .85), (corte, 1))]
    B.loft(M, "cab", A, "encaixe", lambda i, j: "cb" if i == 0 and cheia else f"ca{j}", "cab", W, de=len(q) - 1)
    B.tampa(M, "cab", A[0], "encaixe", "cc", "cc", W, (1, 0, 0), (0, 1, 0))
    m_ = len(q) // 2
    for t, sg in ((0, 1), (1, -1)):
        d = q[:m_] if t == 0 else q[m_:]
        cx = sg * (g + w) / 2
        P = [[(cx + (x - cx) * k, y * k2, s - o) for x, y in d] for s, k, k2 in (((corte, 1, 1), (s1 - 3, 1, 1), (s1, .72, .95)) if cheia else ((corte, 1, 1), (s1, 1, 1)))]
        for i in range(len(P) - 1):
            for j in range(m_):
                k = (j + 1) % m_
                face = [P[i][j], P[i][k], P[i + 1][k], P[i + 1][j]]
                dentro = j == m_ - 1                         # a face do rasgo
                if dentro:
                    uv = [(p[1], p[2]) for p in face]
                else:
                    ac = B.acumulado([(x, y, 0) for x, y in d])
                    uv = [(ac[j], P[i][j][2]), (ac[j + 1], P[i][j][2]), (ac[j + 1], P[i + 1][j][2]), (ac[j], P[i + 1][j][2])]
                M.f("cab", face, uv, "rasgo" if dentro else "encaixe", f"d{t}{j if i == 0 else 'c'}", f"d{t}{'r' if dentro else ''}", W)
        B.tampa(M, "cab", P[-1], "pau_topo", f"dt{t}", f"dt{t}", W, (1, 0, 0), (0, 1, 0))
    z = corte - o
    M.f("cab", [(g, -w, z), (g, w, z), (-g, w, z), (-g, -w, z)], [(g, -w), (g, w), (-g, w), (-g, -w)], "rasgo", "rf", "rf", W)
    return B.montar(M, "pau_de_carvalho", _mats(m, W), ZONAS)


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final): campos em props_base.campos
# ==========================================================================

def _k(grupo):
    return {a: B.lin(b) for a, b in carregar_design(AQUI)["cores_pintadas"][grupo].items()}


def _madeira(P, k, q, seed, anel=4.6, longo=44, larga=130, forca=.6):
    """Madeira com veio ao longo de Z: anéis cortados por `q`, fibra fina, poro curto. (cor, tom, altura mm)"""
    tom, rel = B.veio(q.astype(np.float32), seed, anel, longo)
    a, b = B.ruido(P, 1.5, seed + 90, 2, (1, 1, 34)), B.ruido(P, 4.5, seed + 91, 2, (1, 1, 26))
    poro = B.suave(.42, .74, B.ruido(P, 1.05, seed + 92, 1, (1, 1, 13)))
    tom = tom * (1 - .25 * forca) + forca * (.75 * a + .55 * b - .85 * poro)
    rel = rel + forca * (.11 * a + .06 * b - .16 * poro)
    cor = B.tinta(np.broadcast_to(k["base"], (len(P), 3)), k["crista"], np.clip(.16 + .50 * tom + .34 * B.ruido(P, larga, seed + 93, 2, (1, 1, 3)), 0, 1))
    return B.tinta(cor, k["vale"], np.clip(-.85 * tom + .06, 0, .85)), tom, rel


def _couro(L, seed=0, gasto=0.0):
    """Couro escuro: grão, vinco, quina lustrada. (cor, rug, altura)"""
    k = _k("couro")
    d1, d2, _ = T.voronoi3(L.astype(np.float64), 1.4, 61 + seed)
    grao = np.clip((d2 - d1) * 2.2, 0, 1)
    n = B.ruido(L, 13, 62 + seed, 3)
    cor = B.tinta(np.broadcast_to(k["base"], (len(L), 3)), k["quina"], np.clip(.16 + .55 * n + .9 * gasto, 0, 1))
    cor = B.tinta(cor, k["vinco"], np.clip(.34 - .55 * n - .30 * grao - .8 * gasto, 0, .85))
    return cor, np.clip(.58 - .08 * n + .05 * (1 - grao) - .16 * gasto, .34, .8), .12 * grao * (1 - .6 * gasto)


def _pintar_fita(u, s, topo, w, seed=5):
    """Correia: beira lustrada, sulco corrido, rachas de través. `u` = de través a contar do meio, `s` = ao comprido. (cor, rug, altura)"""
    lat = np.where(topo, np.abs(u), w + 2)
    V = np.stack([u, 0 * u, s], 1).astype(np.float32)
    k = _k("couro")
    n = B.ruido(V, 60, 76 + seed, 2)
    cor, rug, h = _couro(V, seed, np.clip(.75 * B.suave(.72 * w, .90 * w, lat) + .30 * B.suave(0, .6, n), 0, 1))
    vin = np.exp(-((lat - .66 * w) / .55) ** 2) * topo
    racha = B.suave(.52, .75, B.ruido(V, 2.2, 77 + seed, 2, (6, 1, 1))) * B.suave(-.1, .4, n)
    cor = B.tinta(B.tinta(cor, k["vinco"] * .6, .75 * vin), k["vinco"] * .8, .55 * racha)
    return cor, np.clip(rug - .12 + .1 * racha, .34, .8), h - .5 * vin - .25 * racha


def pintor_cesto(c):
    L, u, z, zona, N, Z = c["loc"], c["rel"][:, 0], c["rel"][:, 1], c["zona"], len(c["loc"]), ZONAS
    k = _k("cesto")
    V = np.stack([u, 0 * u, z], 1).astype(np.float32)
    # entrançado: tira vertical k, fiada i; em xadrez, uma por cima da outra
    passo = (Z1 - ARO - Z0) / FIADAS
    it, fz = np.remainder(np.floor(u / 37), 24), np.remainder(u / 37, 1) - .5
    ang = 2.0 * B.ruido(V, 60, 101, 2)
    jt, fy = np.floor((z - Z0 + ang) / passo), np.remainder((z - Z0 + ang) / passo, 1) - .5
    cima = np.remainder(it + jt, 2) < .5                     # a vertical por cima
    de = np.where(cima, np.abs(fz) * 37, np.abs(fy) * passo)                                                # de través, na tira de cima
    ao = np.where(cima, np.abs(fy) * passo, np.abs(fz) * 37)                                                # ao comprido, a contar do meio do cruzamento
    meia, ate = np.where(cima, 17.0, passo / 2 - 1.2), np.where(cima, passo / 2, 18.5)
    junta = B.suave(meia - 1.6, meia + .4, de)
    mergulha = B.suave(ate * .45, ate, ao)
    idt = np.where(cima, it * 7.13, 50 + jt * 3.71)                                 # tom de cada tira
    tomt = np.sin(idt * 12.9898) * .5 + .5 * np.sin(idt * 5.3)
    fib_v, fib_h = np.stack([u, 0 * u, z * .04], 1).astype(np.float32), np.stack([u * .04, 0 * u, z], 1).astype(np.float32)
    f1 = np.where(cima, B.ruido(fib_v, 1.5, 102, 2), B.ruido(fib_h, 1.5, 103, 2))
    f2 = np.where(cima, B.ruido(fib_v, 5, 104, 2), B.ruido(fib_h, 5, 105, 2))
    mancha = B.ruido(L, 90, 106, 3)
    cor = B.tinta(np.broadcast_to(k["base"], (N, 3)), k["crista"], np.clip(.26 + .42 * f1 + .36 * f2 + .34 * tomt + .26 * mancha, 0, 1))
    cor = B.tinta(cor, k["vale"], np.clip(-.40 * f1 - .40 * f2 - .32 * tomt - .2 * mancha - .05, 0, .75))
    cor = B.tinta(cor, k["crista"] * 1.10, .45 * B.suave(meia - 4.5, meia - 2, de) * (1 - junta) * (1 - mergulha))
    cor = cor * (1 - .52 * mergulha)[:, None]
    cor = B.tinta(cor, k["vale"] * .30, .95 * junta)
    cor = B.tinta(cor, k["vale"] * .8, .35 * B.suave(Z0 + 90, Z0, z + 25 * mancha))                          # encardido de pousar no chão
    rug, h = .70 - .06 * f2 + .16 * junta, 2.4 * (1 - mergulha) - 1.6 * junta + .13 * f1 + .10 * f2
    # aro e vime
    w = np.isin(zona, [Z["aro"], Z["lasca"], Z["atado"]])
    fv, fh = np.where(zona == Z["atado"], u, z), np.where(zona == Z["atado"], z, u)
    Q = np.stack([fh * .04, L[:, 2] * 0, fv], 1).astype(np.float32)
    a1, a2 = B.ruido(Q, 1.5, 107, 2), B.ruido(Q, 5, 108, 2)
    ca = B.tinta(np.broadcast_to(k["base"], (N, 3)), k["crista"], np.clip(.42 + .45 * a1 + .40 * a2 + .25 * mancha + .35 * (zona == Z["atado"]), 0, 1))
    ca = B.tinta(ca, k["vale"], np.clip(-.5 * a1 - .5 * a2 - .05, 0, .8))
    perto = np.abs(np.remainder(u / BASTIDOR * 16, 1) - .5) * BASTIDOR / 16                                   # sombra do vime no aro
    ca = np.where((zona == Z["aro"])[:, None], ca * (1 - .45 * B.suave(16, 4, perto))[:, None], ca)
    mao = B.suave(.1, .5, mancha) * (zona == Z["aro"])
    cor, rug, h = np.where(w[:, None], ca, cor), np.where(w, .66 - .08 * a2 - .14 * mao, rug), np.where(w, .14 * a1 + .12 * a2, h)
    w = np.isin(zona, [Z["dentro"], Z["boca"], Z["fundo"]])
    esc = np.where(zona == Z["dentro"], 1.0 - .75 * B.suave(Z1 - 4, Z1 - 50, L[:, 2]), np.where(zona == Z["boca"], .30, .9))
    cor = np.where(w[:, None], k["boca"] * (esc * (1 + .25 * mancha))[:, None], cor)
    return np.clip(cor, 0, 1), np.clip(np.where(w, .92, rug), .4, .95), np.zeros(N, np.float32), np.where(w, 0, h)


def _carvalho(P, seed, larga=150):
    """Carvalho de lenha rachada: veio quase reto, poro aberto, raio prateado curto."""
    k = _k("carvalho")
    q = np.stack([P[:, 0] + 30 + .9 * B.ruido(P, 90, seed, 2, (1, 1, 4)), P[:, 1] * .55, P[:, 2]], 1)
    return (*_madeira(P, k, q, seed + 1, 4.8, 60, larga), k)


def pintor_carga(c):
    L, zona, N, Z = c["loc"], c["zona"], len(c["loc"]), ZONAS
    cor, tom, rel, k = _carvalho(L, 121)
    topo = np.isin(zona, [Z["topo"], Z["maco_topo"], Z["tabua_topo"]])
    # topo de grão: anéis e fendas
    va = zona == Z["topo"]                                   # as varas são pintadas com um avanço cada uma: volta ao eixo delas
    x, y = np.where(va, np.remainder(L[:, 0] + 40, 97) - 40, L[:, 0]), np.where(va, np.remainder(L[:, 1] + 30, 61) - 30, L[:, 1])
    r = np.hypot(x + 6, np.where(zona == Z["tabua_topo"], np.remainder(y, 300) * .25 + 60, y - 4)) + 1.2 * B.ruido(L, 12, 122, 2)
    an = np.sin(r * 2 * np.pi / 3.4)
    ct = B.tinta(np.broadcast_to(k["crista"], (N, 3)), k["vale"], np.clip(.18 - .34 * an - .3 * B.ruido(L, 2, 123, 2), 0, .8))
    cor = np.where(topo[:, None], ct, cor * 1.06)
    # golpes de enxó curtos: facetas rasas
    var = zona == Z["vara"]
    xv, yv = np.remainder(L[:, 0] + 40, 97) - 40, np.remainder(L[:, 1] + 30, 61) - 30
    d = np.remainder(L[:, 2] / 52 + .43 * np.floor(np.arctan2(yv, xv) / (np.pi / 4)) + .40 * B.ruido(L, 40, 124, 2), 1)
    cor = np.where(var[:, None], B.tinta(cor, k["crista"] * 1.08, .26 * B.suave(.80, .97, d)), cor)
    h = np.where(topo, .10 * an, rel * 1.5 + 1.0 * d * var)
    mz = zona == Z["maco"]
    bat = mz * B.suave(48, 62, np.abs(L[:, 2]) + 4 * B.ruido(L, 9, 125, 2))
    cor = B.tinta(cor, k["vale"], .55 * bat + .25 * mz * B.suave(-.1, .5, B.ruido(L, 30, 126, 2)))
    rug = np.clip(np.where(topo, .78, .64 + .06 * tom - .08 * mz), .4, .9)
    dz = np.where(var | (zona == Z["topo"]), np.remainder(L[:, 2] + 5, 700), L[:, 2])
    fundo = B.suave(68, 12, dz) * ~(mz | (zona == Z["maco_topo"]))                                           # escurece dentro da boca
    cor = cor * (1 - .72 * fundo)[:, None]
    w = zona == Z["rolo"]
    if w.any():                                              # corda de linho: três cordões torcidos
        kl = _k("linho")
        q, s = c["rel"][w][:, 0], c["rel"][w][:, 1]
        J = np.array(_secao_do_rolo(len(c["ob"].data.polygons) > 90)[1])
        f = np.remainder((s + 9 * np.searchsorted(J, q) + q * 1.1) / (2 * np.pi * 96 / 46), 1)                      # 46 cordões à volta: fecha certo
        go = np.abs(f - .5) * 2                              # 0 no alto do cordão, 1 no fundo
        fi = np.sin((s * .8 - q * 1.6) * 2 * np.pi / 2.6) + .7 * B.ruido(L[w], 2.0, 127, 2)
        mm = B.ruido(L[w], 34, 128, 2)
        co = B.tinta(np.broadcast_to(kl["base"], (w.sum(), 3)), kl["crista"], np.clip(.42 - .5 * go + .2 * fi + .3 * mm, 0, 1))
        co = B.tinta(co, kl["vale"], np.clip(1.15 * B.suave(.45, 1, go) - .1 * fi - .2 * mm, 0, .92))
        co = co * (1 - .84 * np.exp(-(np.abs(q[:, None] - J).min(1) / 4.6) ** 2))[:, None]
        cor[w], rug[w], h[w] = co, .90, 1.5 * (1 - go ** 2) + .14 * fi
    return np.clip(cor, 0, 1), rug, np.zeros(N, np.float32), h


def pintor_correias(c):
    w = c["zona"] == ZONAS["no"]
    u, s = c["rel"][:, 0], c["rel"][:, 1]
    cor, rug, h = _pintar_fita(u, s + 400 * w, c["zona"] == ZONAS["correia"], 16.0, 7)
    co, ru, hh = _couro(c["loc"], 8, np.clip(.45 * B.ruido(c["loc"], 12, 141, 2), 0, 1))
    return np.clip(np.where(w[:, None], co, cor), 0, 1), np.where(w, ru, rug), np.zeros(len(u), np.float32), np.where(w, hh, h)


def pintor_pau(c):
    L, zona, N, Z = c["loc"], c["zona"], len(c["loc"]), ZONAS
    S = L[:, 2] + ORIGEM_S
    cor, tom, rel, k = _carvalho(L, 131, 200)
    # enxó: em cada face, golpes de ~60 a descer para a ponta, cada um com a sua beira viva
    a = np.arctan2(L[:, 1], L[:, 0])
    face = np.where(zona == Z["pau"], np.floor(a / (np.pi / 4)) + 4, 9 + np.floor((a + np.pi / 4) / (np.pi / 2)))
    des = np.sin(face * 7.7) * 60
    d = np.remainder((S + des + 34 * B.ruido(L, 75, 132, 2) + .25 * L[:, 0]) / 60, 1)
    pega = np.maximum(np.exp(-((S - 250) / 95) ** 4), np.exp(-((S - 640) / 95) ** 4))
    corpo = np.isin(zona, [Z["pau"], Z["encaixe"]])
    viva = B.suave(.86, .98, d) * corpo * (1 - .85 * pega)
    forte = .30 + .70 * B.suave(-.35, .40, B.ruido(L, 48, 138, 2))         # uns golpes fundos, outros quase apagados
    cor = B.tinta(cor, k["crista"] * 1.10, .42 * viva * forte)
    cor = B.tinta(cor, k["vale"], .26 * forte * B.suave(.14, .02, d) * corpo * (1 - pega))
    qn = B.suave(.75, 1, np.abs(np.remainder(a / (np.pi / 4), 1) - .5) * 2) * (zona == Z["pau"])                # quina do oitavado, polida
    cor = B.tinta(cor, k["crista"] * 1.05, .30 * qn)
    cor = B.tinta(cor, k["vale"] * 1.25, .42 * pega * B.suave(-.6, .3, B.ruido(L, 26, 133, 2)))                  # suor da mão: mais escura e lisa
    en = zona == Z["encaixe"]
    q = np.maximum(np.abs(L[:, 0]), np.abs(L[:, 1]))
    cor = B.tinta(cor, k["crista"] * 1.1, .50 * en * B.suave(26, 30, np.minimum(np.abs(L[:, 0]), np.abs(L[:, 1]))))
    # rasgo: mais claro, serrado de través
    ra = zona == Z["rasgo"]
    se = B.ruido(np.stack([L[:, 1] * .06, 0 * a, S], 1).astype(np.float32), 1.6, 134, 2)
    cor = np.where(ra[:, None], B.tinta(np.broadcast_to(k["crista"] * 1.12, (N, 3)), k["base"], np.clip(.3 + .6 * se, 0, 1)) * (.62 + .38 * B.suave(1232, 1280, S))[:, None], cor)
    tp = zona == Z["pau_topo"]
    an = np.sin((np.hypot(L[:, 0] + 9, L[:, 1] - 5) + B.ruido(L, 12, 135, 2)) * 2 * np.pi / 3.6)
    cor = np.where(tp[:, None], B.tinta(np.broadcast_to(k["base"], (N, 3)), k["vale"], np.clip(.25 - .35 * an + .35 * (S < 50), 0, .85)), cor)
    pe = B.suave(90, 5, S + 22 * B.ruido(L, 14, 136, 3))
    cor = B.tinta(cor, k["vale"] * .8, .55 * pe)
    mo = B.suave(.60, .80, B.ruido(L, 6, 137, 2)) * (1 - pega) * corpo
    cor = B.tinta(cor, k["vale"], .45 * mo)
    rug = np.clip(.64 + .06 * tom - .18 * pega + .14 * ra + .12 * tp + .1 * pe, .4, .92)
    h = rel * 1.6 * (1 - .5 * pega) + 1.2 * d * corpo * (1 - .8 * pega) * (.25 + .75 * forte) + .25 * se * ra + .12 * an * tp - .5 * mo - .02 * q
    return np.clip(cor, 0, 1), rug, np.zeros(N, np.float32), h


# ==========================================================================
# Avulsos e folha
# ==========================================================================
#        nome: (função, pintor, lado da textura, osso)
PROPS = {"cesto": (cesto, pintor_cesto, 2048, "sec_cesto"), "correias": (correias, pintor_correias, 1024, None), "opc_raios": (opc_raios, pintor_carga, 1024, "sec_cesto"),
         "opc_cabos": (opc_cabos, pintor_carga, 1024, "sec_cesto"), "opc_corda": (opc_corda, pintor_carga, 1024, "sec_cesto"), "opc_tabuas": (opc_tabuas, pintor_carga, 1024, "sec_cesto"),
         "pau": (pau, pintor_pau, 2048, "sec_arma")}


def pintado(nome, versao="cheia", n=None, *_):
    """Prop com a pintura provisória."""
    f, pintor, lado, _ = PROPS[nome]
    ob = f(versao)
    B.aplicar_pintura(ob, pintor, n or (lado if versao == "cheia" else lado // 2))
    return ob


def exportar_avulsos():
    from blender_lib import preparar_cena
    for nome in PROPS:
        for v, arq in (("cheia", nome), ("leve", nome + "_leve")):
            preparar_cena()
            o = pintado(nome, v, min(PROPS[nome][2], 1024) // (1 if v == "cheia" else 2))
            B.exportar(o, AQUI / "props" / f"{arq}.glb")
            print(f"[bras] {arq}: {o['triangulos']} triângulos, {B.conferir(o)}")


if __name__ == "__main__":
    if "folha" in sys.argv:
        import folha_props
        folha_props.rodar(sys.modules["__main__"], [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    exportar_avulsos()
