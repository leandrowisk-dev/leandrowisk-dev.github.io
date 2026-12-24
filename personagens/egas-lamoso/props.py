"""Props do Egas Lamoso (setor Props): a balança romana que lê como vara (haste, corrente curta, pedra) e a corrente de ofício com a
medalha. Ver props.md.

    import props
    va, co, pe = props.balanca("cheia")                          # ou "leve"; também props.vara(), corrente_curta(), pedra()
    props.posicionar_balanca((va, co, pe), arm)                  # sec_arma, sec_pedra_1, sec_pedra_2
    of = props.corrente_de_oficio("cheia", caminho=[...])        # quinze elos e a medalha, por qualquer caminho (mm)

BALANÇA, referencial (metros): +Z = ao longo da haste, para a cabeça de ferro; +Y = para onde sai o braço de ferro.
  vara: origem = eixo no centro da palma DIREITA parada (1150 mm da ponta de ferro); na pose +Y aponta para a frente dele, na T-pose +X
    aponta para cima;
  corrente: origem = pivô `sec_pedra_1`, no eixo do braço, a 150 da haste (z 780); -Z desce pela corrente, +Y ao longo do braço;
  pedra: origem = pivô `sec_pedra_2`, onde a argola encosta no último elo (131 abaixo do outro pivô).
CORRENTE DE OFÍCIO: o referencial é o do caminho que receber; sem caminho, o mundo na T-pose, em medidas estimadas.

No código, `s` = mm a partir da ponta de ferro. Rodar `python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png;
`python3 props.py folgas` mede a pedra contra a haste.
"""
import math
import pathlib
import sys

import bpy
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
VARA, ORIGEM_S, FACES = 2050.0, 1150.0, 44.0
RISCAS, RISCA_H, FINA_H, FINA_PASSO = tuple(400.0 + 200 * i for i in range(8)), 40.0, 6.0, 40.0
FERRO_PE, CABECA = 190.0, 1860.0
BRACO_S, BRACO = 1930.0, 150.0
PIVO_1 = (0.0, BRACO, BRACO_S - ORIGEM_S)    # no referencial da vara
ELO, ARAME, PASSO_E = (40.0, 24.0), 6.0, 28.0
ENCOSTO = 6.0                                # raio da garganta do braço, onde o primeiro elo corre
PIVO_2 = ENCOSTO - 5 * PASSO_E + 3.0         # -131: a argola da pedra encosta no quinto elo
CENTRO = -235.0                              # centro da pedra, a contar do pivô 1
PEDRA_R, PEDRA_H, FUNDO_R = 95.0, 130.0, 55.0
CINTA, CRAVO = (34.0, 5.0), 14.0
PEGA_LISA = (1000.0, 1400.0)

PEGAS = {"parada_andar_correr_order": {"direita": 1150.0}, "attack": {"direita": 900.0, "esquerda": 400.0}, "attack_2": {"direita": 1250.0, "esquerda": 850.0},
         "alert": {"direita": 1200.0}, "call_group": {"direita": 1400.0, "esquerda": 800.0}}
PEGAS_LOCAL = {p: {k: (0.0, 0.0, (s - ORIGEM_S) / 1000) for k, s in v.items()} for p, v in PEGAS.items()}

ELOS_OF, ELO_OF, ARGOLA_OF, MEDALHA = 15, (74.0, 44.0, 5.0), 18.0, (100.0, 6.0)

ZONAS = {"haste": 0, "quina": 1, "alvado": 4, "espigao": 5, "ponta": 6, "luva": 7, "braco": 8, "garganta": 9, "olhal": 10, "cravo": 11,
         "elo": 14, "pedra": 18, "raspada": 19, "cinta": 20, "argola": 21, "chumbo": 22, "placa": 26, "placa_lado": 27, "argola_of": 28, "medalha": 29, "medalha_aro": 30, "medalha_lado": 31}
SUPERFICIES = {"madeira": ("#8A6238", 0.52, 0.0), "ferro": ("#5C5955", 0.55, 0.95), "pedra": ("#8E8C86", 0.86, 0.0), "pedra__raspada": ("#C3C0B6", 0.95, 0.0),
               "estanho": ("#B9B8B2", 0.40, 0.95)}


def _mats(m, *chaves):
    m = m or {}
    return {k: m.get(k) or material(k, *SUPERFICIES[k]) for k in chaves}


def _confere_versao(v):
    if v not in ("cheia", "leve"):
        raise ValueError(f"versao = {v!r}: use 'cheia' ou 'leve'")


# ==========================================================================
# Pose e ossos
# ==========================================================================

def matriz(palma_mm, direcao, braco=(0, -1, 0), s_palma=ORIGEM_S):
    """Vara -> mundo (m): palma direita em `s_palma`, +Z em `direcao`, o braço de ferro para o lado de `braco`."""
    z = Vector(direcao).normalized()
    y = Vector(braco)
    y = (y - y.dot(z) * z).normalized()
    mt = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    mt.translation = Vector(palma_mm) / 1000 - z * (s_palma - ORIGEM_S) / 1000
    return mt


def matriz_na_pose(palma_mm=(-512, -170, 1146), direcao=(-.08, 0, .997)):
    return matriz(palma_mm, direcao)


def matriz_na_tpose(palma_mm=(-860, 0, 1514)):
    """Deitada ao longo de Y, a cabeça de ferro para trás, o braço na horizontal, para o lado do corpo."""
    return matriz(palma_mm, (0, 1, 0), (1, 0, 0))


def pendurar(vara, para=(0, 0, -1), atraso=0.0, rumo=0.0):
    """
    (sec_pedra_1 no referencial da vara, sec_pedra_2 no da corrente), com a corrente a apontar para `para` (mundo): a prumo, se for (0, 0, -1).
    O primeiro elo corre à volta do braço de ferro, por isso o Y da corrente fica o mais perto possível do braço. `atraso` = graus que a
    pedra fica para trás da corrente, no rumo `rumo` (graus em volta dela).
    """
    d = (vara.to_3x3().inverted() @ Vector(para)).normalized()
    z = -d
    y = Vector((0, 1, 0))
    y = y - y.dot(z) * z
    y = (y if y.length > .05 else Vector((0, 0, 1)) - z.z * z).normalized()
    E = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    E.translation = Vector(PIVO_1) / 1000
    r = math.radians(rumo)
    P = Matrix.Translation((0, 0, PIVO_2 / 1000)) @ Matrix.Rotation(math.radians(atraso), 4, Vector((-math.sin(r), math.cos(r), 0)))
    return E, P


def vao_da_haste(E, P):
    """Menor vão (mm) entre a haste e a pedra ou a corrente, com as matrizes locais de `pendurar`. Negativo = dentro da madeira."""
    pts = []
    for r, z in _PEDRA:
        pts += [((r + CINTA[1] * (abs(z) < 20)) * math.cos(a), (r + CINTA[1] * (abs(z) < 20)) * math.sin(a), z + CENTRO - PIVO_2) for a in (math.pi / 12 * k for k in range(24))]
    m = np.array(E @ P)
    q = np.array(pts) / 1000 @ m[:3, :3].T + m[:3, 3]
    c = np.array([E @ Vector((0, 0, z / 1000)) for z in range(-130, -20, 6)])
    out = []
    for v, gordo in ((q, 0.0), (c, 12.0)):
        z = v[:, 2] * 1000
        d = np.hypot(v[:, 0], v[:, 1]) * 1000 - FACES / 2 * 1.06 - gordo
        d = d[(z < VARA - ORIGEM_S) & (z > -ORIGEM_S)]
        out.append(float(d.min()) if len(d) else 999.0)
    return min(out)


def pendurar_livre(vara, para=(0, 0, -1), vao=8.0):
    """Como `pendurar`, mas quando a pedra bateria na haste desvia a corrente o mínimo para ela ficar encostada por fora, como faria de
    verdade. Devolve (sec_pedra_1, sec_pedra_2, graus de desvio)."""
    p = Vector(para).normalized()
    R = vara.to_3x3()
    lados = [(R @ Vector(e)).cross(p) * -1 for e in ((0, 1, 0), (1, 0, 0), (-1, 0, 0))]
    for g in range(0, 176, 3):
        ops = []
        for eixo in lados if g else lados[:1]:
            if eixo.length < 1e-4:
                eixo = R @ Vector((1, 0, 0))
            E, P = pendurar(vara, Matrix.Rotation(math.radians(g), 3, eixo.normalized()) @ p)
            ops.append((vao_da_haste(E, P), E, P))
        melhor = max(ops, key=lambda t: t[0])
        if melhor[0] >= vao:
            return melhor[1], melhor[2], g
    return (*pendurar(vara, para), 0)


def descanso(vara=None):
    """As mesmas matrizes na T-pose: a pedra a prumo."""
    return pendurar(vara or matriz_na_tpose())


def posicionar_balanca(pecas, arm, mt=None):
    """Prende as três no descanso. `mt` = vara -> mundo (padrão: o osso `sec_arma`)."""
    mt = mt or arm.matrix_world @ arm.data.bones["sec_arma"].matrix_local
    E, P = pendurar(mt)
    for ob, osso, M_ in zip(pecas, ("sec_arma", "sec_pedra_1", "sec_pedra_2"), (mt, mt @ E, mt @ E @ P)):
        B.prender_no_osso(ob, arm, osso, M_)
    return pecas


def montar_balanca(pecas, vara=None, **k):
    """Para avulso e folha: pedra filha da corrente, corrente filha da vara, cada uma no seu pivô."""
    v, c, p = pecas
    E, P = pendurar(vara or matriz_na_pose(), **k)
    c.parent, p.parent = v, c
    c.matrix_local, p.matrix_local = E, P
    return pecas


# ==========================================================================
# Haste e ferragem
# ==========================================================================

def _oit(ap, z, quina=0.0):
    """Octógono de meia largura `ap` entre faces; com `quina`, cada aresta vira uma face estreita dessa largura."""
    out = []
    t = ap * math.tan(math.pi / 8)
    for k in range(8):
        a = math.pi / 4 * k
        u, v = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        for s in ((-1, 1) if quina else (1,)):
            out.append(tuple(u * ap + v * s * (t - quina * .5) + Vector((0, 0, z))))
    return out


def _quad8(r, z, redondo=0.0):
    """Quadrado de meia largura `r` com oito pontos (cantos e meios), nas mesmas direções dos vértices de `_oit`."""
    out = []
    for k in range(8):
        a = math.pi / 4 * k + math.pi / 8
        c, s = math.cos(a), math.sin(a)
        q = r / max(abs(c), abs(s))
        out.append((c * (q + (r - q) * redondo), s * (q + (r - q) * redondo), z))
    return out


def vara(versao="cheia", m=None):
    """Haste oitavada de 2050 com ponta de ferro, luva, braço e olhal. As riscas de estanho são rasas: cor, metal e relevo na `madeira`.
    `rel` = (perímetro, s)."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    W, F = "madeira", "ferro"
    M = B.Malha()
    o = ORIGEM_S
    if cheia:
        # quinas comidas: mais largas onde as mãos correm
        S = [(FERRO_PE - 12, 2.2), (520, 2.6), (900, 4.2), (1180, 5.6), (1420, 4.0), (CABECA + 8, 2.2)]
        R = [_oit(FACES / 2, s - o, q) for s, q in S]
        B.loft(M, "haste", R, lambda i, j: "haste" if j % 2 == 0 else "quina", lambda i, j: f"h{j}" if j % 2 == 0 else f"q{j}", lambda i, j: f"h{i // 2}", W, comp=[s for s, _ in S], de=1)
    else:
        S = [FERRO_PE - 8, CABECA + 6]
        R = [[((FACES / 2 * 1.07) * math.cos(a), (FACES / 2 * 1.07) * math.sin(a), s - o) for a in (math.pi / 4 * (k + .5) for k in range(8))] for s in S]
        B.loft(M, "haste", R, "haste", lambda i, j: f"h{j}", "h0", W, comp=S)
    # ponta: alvado que abraça a madeira e espigão quadrado
    if cheia:
        P = [_oit(23.6, FERRO_PE - 3 - o), _oit(26.6, FERRO_PE - o), _oit(27.2, FERRO_PE - 9 - o), _oit(25.0, FERRO_PE - 15 - o), _oit(22.5, 122 - o), _oit(17.0, 86 - o), _quad8(12.2, 74 - o), _quad8(8.6, 30 - o), _quad8(5.0, 4 - o, .3), _quad8(3.0, 0 - o, .6)]
        z_ = [190, 187, 181, 175, 122, 86, 74, 30, 4, 0]
        B.loft(M, "ponta", P, lambda i, j: "alvado" if i < 5 else "espigao" if i < 7 else "ponta", lambda i, j: "pa" if i < 4 else f"pb{i > 5}{(j + 1) // 2 % 4 if i > 5 else ''}", "ponta", F, comp=[190 - s for s in z_])
        B.tampa(M, "ponta", P[-1], "ponta", "pp", "pponta", F, (1, 0, 0), (0, 1, 0))
        # luva: beira, corpo oitavado, anel de reforço onde nasce o braço, topo batido
        L = [(1859, 23.4), (1860, 26.8), (1870, 27.0), (1876, 25.2), (1908, 25.2), (1912, 29.0), (1948, 29.0), (1952, 25.2), (2030, 25.0), (2045, 22.0), (2050, 15.0)]
        A = [_oit(r, s - o) for s, r in L]
        B.loft(M, "luva", A, "luva", lambda i, j: f"l{i if i in (4, 5, 6) else 'x' if i < 4 else 'y'}", lambda i, j: "luva", F, comp=[s for s, _ in L])
        B.tampa(M, "luva", A[-1], "luva", "ltopo", "ltopo", F, (1, 0, 0), (0, 1, 0))
    else:
        P = [_quad8(r, s - o)[::2] for r, s in ((23, 192), (17, 84), (4.5, 0))]
        B.loft(M, "ponta", P, "espigao", lambda i, j: f"p{j}{i}", "ponta", F, comp=[0, 106, 190])
        A = [[(27.5 * k * math.cos(a), 27.5 * k * math.sin(a), s - o) for a in (math.pi / 4 * (q + .5) for q in range(8))] for s, k in ((CABECA, 1), (2042, .95), (2050, .6))]
        B.loft(M, "luva", A, "luva", lambda i, j: f"l{i}", "luva", F, comp=[CABECA, 2042, 2050])
        B.tampa(M, "luva", A[-1], "luva", "ltopo", "ltopo", F, (1, 0, 0), (0, 1, 0))
    # braço de ferro: quadrado na raiz, forjado a redondo, com a garganta onde corre o elo e a cabeça que o segura
    zb = BRACO_S - o
    cam = [(26, 13.5, 0), (34, 12.0, 0), (72, 10.0, .3), (132, 8.6, .8), (143, 8.6, 1), (146.5, ENCOSTO, 1), (153.5, ENCOSTO, 1), (157, 10.5, 1), (164, 10.5, 1), (168, 6.5, 1)] if cheia else [(24, 12, 0), (144, 7, 0), (156, 8, 0), (167, 9.5, 0)]
    n = 8 if cheia else 4
    A = []
    for y, r, red in cam:
        q = _quad8(r, 0, red) if cheia else [(r * a, r * b, 0) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        A.append([(x, y, zb + z) for x, z, _ in q])
    B.loft(M, "braco", A, lambda i, j: "garganta" if cheia and 4 <= i < 7 else "braco", lambda i, j: f"b{'r' if i > 1 else (j + 1) // 2 % 4}" if cheia else f"b{j}", "braco", F, comp=[c[0] for c in cam])
    B.tampa(M, "braco", A[-1], "braco", "bt", "bt", F, (1, 0, 0), (0, 0, 1))
    if cheia:
        # olhal de levantar, atrás, e dois cravos que prendem a luva à madeira
        C = [(0, -25 - 15 * (1 - math.cos(a)) * .92 + 3, 1995 - o + 15 * math.sin(a)) for a in (2 * math.pi * k / 9 for k in range(9))]
        _anel(M, "olhal", C, 4.2, 4, "olhal", F, fora=(1, 0, 0))
        for i, (x, y, s) in enumerate(((1, 0, 1892), (-1, 0, 1892), (1, 0, 150), (-1, 0, 150))):
            r = 25.0 if s > 1000 else 23.8
            _cravo(M, f"cr{i}", Vector((x * r, y * r, s - o)), Vector((x, y, 0)), 5.6, 3.2, F)
    return B.montar(M, "vara", _mats(m, W, F), ZONAS, ordem=(W, F))


def _anel(M, nome, C, r, lados, zona, mat, fora=None, chato=1.0):
    """Tubo por um caminho fechado."""
    n = len(C)
    P = [Vector(p) for p in C]
    cen = sum(P, Vector()) / n
    A = []
    for i in range(n + 1):
        p, t = P[i % n], (P[(i + 1) % n] - P[i - 1 if i % n else n - 1]).normalized()
        u = Vector(fora) if fora else p - cen
        u = (u - u.dot(t) * t).normalized()
        w = t.cross(u)
        A.append([tuple(p + u * math.cos(a) * r + w * math.sin(a) * r * chato) for a in (2 * math.pi * (k + .5) / lados for k in range(lados))])
    B.loft(M, nome, A, zona, nome, nome, mat)


def _cravo(M, nome, c, n, r, alto, mat, lados=6):
    """Cabeça de cravo batida: anel e bico raso, facetada."""
    u = n.orthogonal().normalized()
    v = n.cross(u)
    A = [[tuple(c - n * .8 + (u * math.cos(a) + v * math.sin(a)) * r) for a in (2 * math.pi * k / lados for k in range(lados))],
         [tuple(c + n * alto * .7 + (u * math.cos(a) + v * math.sin(a)) * r * .72) for a in (2 * math.pi * k / lados for k in range(lados))]]
    M.fixas.add(nome)
    uv = lambda p: ((Vector(p) - c).dot(u) * 1.2, (Vector(p) - c).dot(v) * 1.2)          # noqa: E731
    for k in range(lados):
        q = (A[0][k], A[0][(k + 1) % lados], A[1][(k + 1) % lados], A[1][k])
        M.f(nome, q, [uv(p) for p in q], "cravo", nome, nome, mat)
    M.f(nome, A[1], [uv(p) for p in A[1]], "cravo", nome, nome, mat)


# ==========================================================================
# Corrente curta e pedra
# ==========================================================================

def corrente_curta(versao="cheia", m=None):
    """Cinco elos de ferro de 40 × 24, arame de 6, cruzados um a um. `ferro`. Rígida: um osso só."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    M = B.Malha()
    comp, larg = ELO
    a, b = comp / 2 - ARAME / 2, larg / 2 - ARAME / 2                          # até ao eixo do arame
    for i in range(5):
        topo = ENCOSTO + ARAME - i * PASSO_E                 # por fora, em cima
        cz = topo - comp / 2
        C = []
        if cheia:                                            # lados direitos e duas meias voltas, com a caldeação de lado
            for g in (90, 45, 0):
                C.append((b * math.cos(math.radians(g)), a - b + b * math.sin(math.radians(g))))
            C += [(b, -(a - b))]
            for g in (-45, -90, -135):
                C.append((b * math.cos(math.radians(g)), -(a - b) + b * math.sin(math.radians(g))))
            C += [(-b, -(a - b)), (-b, a - b), (b * math.cos(math.radians(135)), a - b + b * math.sin(math.radians(135)))]
        else:
            C = [(0, a), (b + 1, 0), (0, -a), (-b - 1, 0)]
        torto = math.radians((3, -4, 5, -3, 2)[i])
        eixo = Vector((1, 0, 0)) if i % 2 == 0 else Vector((0, 1, 0))
        P = [tuple(eixo * (x * math.cos(torto) - z * math.sin(torto)) + Vector((0, 0, cz + z * math.cos(torto) + x * math.sin(torto)))) for x, z in C]
        _anel(M, f"elo{i}", P, ARAME / 2 * (1 if cheia else 1.12), 5 if cheia else 3, "elo", "ferro")
    return B.montar(M, "corrente_curta", _mats(m, "ferro"), ZONAS)


#             raio, z a partir do centro da pedra
_PEDRA = [(17, 63.5), (42, 61.0), (66, 51.5), (84, 35.0), (93.5, 14.0), (95.0, -4.0), (89.5, -26.0), (77.0, -46.5), (60.0, -61.5)]
_PEDRA_LEVE = [(24, 63.0), (70, 49), (94, 6), (86, -34), (57, -64.0)]


def _pele_pedra(a, r, z, topo=False):
    """Bola achatada talhada à mão: três barrigas largas e uma falha."""
    f = 1 + (.018 * math.sin(2 * a + .4) + .014 * math.sin(3 * a + z * .03) + .009 * math.sin(5 * a - z * .06)) * (r > 40)
    g = math.exp(-(((a - 1.0 + math.pi) % (2 * math.pi) - math.pi) / .30) ** 2 - ((z - 40) / 13) ** 2)                 # a lasca que saltou
    return (r * f * (1 - .055 * g)) * math.cos(a), (r * f * (1 - .055 * g)) * math.sin(a), z - 4.0 * g


def pedra(versao="cheia", m=None):
    """O peso: granito Ø 190 × 130 com o fundo raspado, chato e mais claro, cinta de ferro com três cravos e argola chumbada. `pedra`,
    `pedra__raspada` e `ferro`."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    W, X, F = "pedra", "pedra__raspada", "ferro"
    M = B.Malha()
    n = 20 if cheia else 12
    c0 = CENTRO - PIVO_2                                     # centro da pedra no referencial dela
    ang = [2 * math.pi * k / n for k in range(n)]
    perfil = _PEDRA if cheia else _PEDRA_LEVE
    A = [[(lambda p: (p[0], p[1], p[2] + c0))(_pele_pedra(a, r, z)) for a in ang] for r, z in perfil]
    if cheia:                                                # calotas em planta: em cilindro, o grão esticava no alto e em baixo
        B.loft(M, "pedra", A[3:7], "pedra", "pedra", "pd", W, de=n // 2)
        for nome, faixa, zp in (("ptopo", (0, 1, 2), 1), ("pbaixo", (6, 7), -1)):
            for i in faixa:
                ra = [math.hypot(perfil[i + d][0], .9 * (perfil[i + d][1] - perfil[0 if zp > 0 else -1][1])) if zp > 0 else perfil[i + d][0] * 1.12 for d in (0, 1)]
                for j in range(n):
                    k = (j + 1) % n
                    uv = [(q * math.cos(ang[t]), q * math.sin(ang[t])) for q, t in ((ra[0], j), (ra[0], k), (ra[1], k), (ra[1], j))]
                    M.f("pedra", [A[i][j], A[i][k], A[i + 1][k], A[i + 1][j]], uv, "pedra", "pedra", nome, W)
    else:
        B.loft(M, "pedra", A, "pedra", "pedra", lambda i, j: f"pd{i * 2 // len(perfil)}", W, de=n // 2)
    B.tampa(M, "pedra", A[0], "chumbo", "pedra", "pcume", W, (1, 0, 0), (0, 1, 0))
    # fundo: cortado de través, com a borda viva, um nada torto
    f = [(FUNDO_R * (1 + .03 * math.sin(3 * a + 1)) * math.cos(a), FUNDO_R * (1 + .03 * math.sin(3 * a + 1)) * math.sin(a), c0 - PEDRA_H / 2 + 1.4 * math.cos(a - .8)) for a in ang]
    if cheia:
        B.loft(M, "pedra", [A[-1], f], "raspada", "borda", "pborda", X, de=n // 2)
    else:
        f = A[-1]
    B.tampa(M, "pedra", f, "raspada", "fundo", "pfundo", X, (1, 0, 0), (0, 1, 0))
    if not cheia:
        _anel(M, "argola", [(0, 13 * math.cos(a), -11 + 14 * math.sin(a)) for a in (2 * math.pi * k / 4 for k in range(4))], 5.0, 3, "argola", F)
        z0, z1 = 13, -19
        q = [[(lambda p: (p[0] * k, p[1] * k, p[2] + c0))(_pele_pedra(a, 97, z)) for a in ang] for z, k in ((z0, 1.0), (z1, .985))]
        B.loft(M, "cinta", q, "cinta", "cinta", "cinta", F, de=n // 2)
        return B.montar(M, "pedra", _mats(m, W, X, F), ZONAS, ordem=(W, X, F))
    # cinta: chapa de 34 × 5 apertada a quente; segue a barriga da pedra
    h, e = CINTA
    zc = -2.0

    def aro(dz, fora):
        out = []
        for a in ang:
            r = B.interp(-(zc + dz), [-z for _, z in _PEDRA], [r for r, _ in _PEDRA])
            x, y, z = _pele_pedra(a, r, zc + dz)
            r = math.hypot(x, y)
            out.append((x * (r + fora) / r, y * (r + fora) / r, c0 + zc + dz + .8 * math.sin(a + 2)))
        return out
    q = [aro(h / 2, -1.5), aro(h / 2, e * .82), aro(h / 2 - 1.6, e), aro(-h / 2 + 1.6, e), aro(-h / 2, e * .82), aro(-h / 2, -1.5)]
    B.loft(M, "cinta", q, "cinta", lambda i, j: f"ci{i if i in (0, 4) else 'x'}", "cinta", F, comp=[0, 6, 8, 40, 42, 48], de=0)
    for i, a in enumerate((-math.pi / 2 - .45, -math.pi / 2 + .02, -math.pi / 2 + .50)):                 # três cravos, à frente
        r = math.hypot(*_pele_pedra(a, 95, zc)[:2]) + e
        _cravo(M, f"cr{i}", Vector((r * math.cos(a) * .995, r * math.sin(a) * .995, c0 + zc + (1.5, -1, 2)[i])), Vector((math.cos(a), math.sin(a), 0)), CRAVO / 2, 5.0, F)
    # argola: entra no furo e o chumbo tapa-o; o alto dela é o pivô
    C = [(0, 17 * math.cos(a), -20.5 + 20.5 * math.sin(a)) for a in (2 * math.pi * k / 11 + .3 for k in range(11))]
    _anel(M, "argola", C, 4.2, 5, "argola", F)
    A = [[(r * math.cos(a), r * math.sin(a) * 1.12, c0 + z) for a in (2 * math.pi * k / 10 for k in range(10))] for r, z in ((22, 61.0), (17, 66.5), (8, 68.0))]
    B.loft(M, "chumbo", A, "chumbo", "chumbo", "chumbo", F)
    B.tampa(M, "chumbo", A[-1], "chumbo", "chumbo", "chumbot", F, (1, 0, 0), (0, 1, 0))
    return B.montar(M, "pedra", _mats(m, W, X, F), ZONAS, ordem=(W, X, F))


def balanca(versao="cheia", m=None):
    """(vara, corrente, pedra): três objetos, cada um no seu pivô."""
    return vara(versao, m), corrente_curta(versao, m), pedra(versao, m)


# ==========================================================================
# Corrente de ofício
# ==========================================================================

def _caminho_padrao():
    """Do lado direito da medalha, pelo ombro direito e pela nuca, até ao lado esquerdo dela. Mundo, T-pose, garnacha estimada."""
    d = [(-38, -214, 1332), (-88, -200, 1378), (-138, -168, 1436), (-178, -112, 1492), (-202, -45, 1528), (-196, 25, 1540), (-150, 78, 1541), (-80, 108, 1536), (0, 118, 1532)]
    return d + [(-x, y, z) for x, y, z in d[-2::-1]]


def _curva(C, n=1600):
    """Catmull-Rom aberta: (pontos por igual, comprimento)."""
    P = np.array(C, float)
    P = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]
    q = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for t in np.linspace(0, 1, 40, endpoint=False):
            q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    q = np.array(q + [P[-2]])
    ac = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    t = np.linspace(0, ac[-1], n)
    return np.stack([np.interp(t, ac, q[:, i]) for i in range(3)], 1), ac[-1]


def corrente_de_oficio(versao="cheia", m=None, caminho=None, normal=None, medalha_em=None):
    """
    Quinze elos chatos de estanho, 74 × 44 × 5, dezasseis argolas e a medalha. `caminho` = linha aberta (mm) por cima do pano, de um lado da
    medalha ao outro, passando pela nuca; `normal(p)` = para fora do pano no ponto (padrão: para longe do eixo do tronco); `medalha_em` =
    centro da medalha. Cada elo é rígido: o atributo de vértice `elo` (0 a 14 elos, 20 a 35 argolas, 99 medalha) diz a que peça pertence,
    e `ob["centros"]` guarda onde ela assenta, para copiar **um peso só** por peça.
    """
    _confere_versao(versao)
    cheia = versao == "cheia"
    K = "estanho"
    M = B.Malha()
    Q, L = _curva(caminho or _caminho_padrao())
    eixo = np.array([0, float(np.mean(Q[:, 1])) * .5, 1400.0])
    normal = normal or (lambda p: (p[0], (p[1] - eixo[1]) * 1.15, max(0, p[2] - 1420) * 2.2))
    passo = L / ELOS_OF
    comp = min(ELO_OF[0], passo - 9)
    em = lambda s: Vector(Q[int(round(np.clip(s / L, 0, 1) * (len(Q) - 1)))])                          # noqa: E731
    dono, centros = {}, {}

    def base(s, ds):
        p, t = em(s), (em(s + ds) - em(s - ds)).normalized()
        p = (p + em(s - ds * .8) + em(s + ds * .8)) / 3      # o elo é uma corda da curva: assenta entre o meio e as pontas
        n = Vector(normal(tuple(p)))
        n = (n - n.dot(t) * t).normalized()
        return p, t, n.cross(t), n
    for i in range(ELOS_OF):
        p, t, b, n = base(passo * (i + .5), comp / 2)
        nome = f"e{i}"
        dono[nome], centros[i] = i, tuple(p)
        M.loc[nome] = lambda q, p=p, t=t, b=b, n=n, i=i: ((Vector(q) - p).dot(t), (Vector(q) - p).dot(b), (Vector(q) - p).dot(n) + 100 * (i + 1))
        a, h, e = comp / 2, ELO_OF[1] / 2, ELO_OF[2]
        c = 9.0
        if cheia:
            canto = [(a - c + c * math.cos(g), h - c + c * math.sin(g)) for g in (0, math.pi / 4, math.pi / 2)]
        else:
            canto = [(a, h - c), (a - c, h)]
        out = canto + [(-x, y) for x, y in canto[::-1]] + [(-x, -y) for x, y in canto] + [(x, -y) for x, y in canto[::-1]]
        g = lambda x, y, z, p=p, t=t, b=b, n=n: tuple(p + t * x + b * y + n * z)                          # noqa: E731
        A = [[g(x, y, .2) for x, y in out], [g(x, y, e * .72) for x, y in out], [g(x * (1 - 1.8 / a), y * (1 - 1.8 / h), e) for x, y in out]]
        if not cheia:
            A = [A[0], A[2]]
        M.fixas.add(nome)
        for r in range(len(A) - 1):
            for k in range(len(out)):
                j = (k + 1) % len(out)
                q = [A[r][k], A[r][j], A[r + 1][j], A[r + 1][k]]
                f = [out[k], out[j], out[j], out[k]]
                escala = [1 + (.5 if r + z == 0 else .18 if r + z == 1 and cheia else 0) for z in (0, 0, 1, 1)]
                uv = [(x * s_, y * s_) for (x, y), s_ in zip(f, escala)]
                M.f(nome, q, uv, "placa_lado", nome + ("l" if r == 0 and cheia else "f"), nome, K)
        M.f(nome, A[-1], [(x * (1 - 1.8 / a), y * (1 - 1.8 / h)) for x, y in out], "placa", nome + "f", nome, K)
    for i in range(ELOS_OF + 1):                             # argolas: de pé, entram por baixo da ponta de cada elo
        p, t, b, n = base(passo * i, 6)
        nome = f"a{i}"
        dono[nome], centros[20 + i] = 20 + i, tuple(p)
        r = ARGOLA_OF / 2 - 1.8
        if cheia:
            _anel(M, nome, [tuple(p + t * r * 1.12 * math.cos(g) + b * r * math.sin(g) + n * (2.6 + 1.0 * math.cos(2 * g))) for g in (2 * math.pi * k / 7 for k in range(7))], 1.9, 3, "argola_of", K, fora=tuple(n))
        else:
            M.fixas.add(nome)
            q = [tuple(p + t * x + b * y + n * 2.5) for x, y in ((-9, -6), (9, -6), (9, 6), (-9, 6))]
            M.f(nome, q, [(-9, -6), (9, -6), (9, 6), (-9, 6)], "argola_of", nome, nome, K)
    # medalha: disco com aro; pende da primeira e da última argola
    a, b_ = em(0), em(L)
    R, esp = MEDALHA[0] / 2, MEDALHA[1]
    c = Vector(medalha_em) if medalha_em else (a + b_) / 2 + Vector((0, -4, -math.sqrt(max((R + 5) ** 2 - ((b_ - a).length / 2) ** 2, 100))))
    n = Vector(normal(tuple(c)))
    n = (Vector((0, n.y, n.z * .4)) if abs(n.x) < 5 else n).normalized()
    if n.z > .25:
        n = Vector((n.x, n.y, .25)).normalized()
    x_ = Vector((0, 0, 1)).cross(n) * -1
    x_ = x_.normalized()
    z_ = x_.cross(n) * -1
    if z_.z < 0:
        z_ = -z_
    dono["med"], centros[99] = 99, tuple(c)
    M.loc["med"] = lambda q: ((Vector(q) - c).dot(x_), (Vector(q) - c).dot(z_), (Vector(q) - c).dot(n) + 5000)
    k = 24 if cheia else 10
    per = [(R - .8, .2), (R, 1.2), (R, esp - 1.6), (R - 1.6, esp), (R - 6.5, esp), (R - 8.0, esp - 2.0)] if cheia else [(R, 0), (R - 1.5, esp)]
    A = [[tuple(c + x_ * r * math.cos(g) + z_ * r * math.sin(g) + n * h) for g in (2 * math.pi * q / k for q in range(k))] for r, h in per]
    M.fixas.add("med")
    virar = x_.cross(z_).dot(n) < 0
    for r in range(len(per) - 1):
        for q in range(k):
            j = (q + 1) % k
            f = [A[r][q], A[r][j], A[r + 1][j], A[r + 1][q]]
            ra = [per[r][0] + (3 * (len(per) - 1 - r) if r < 2 or not cheia else 0), per[r + 1][0] + (3 * (len(per) - 2 - r) if r + 1 < 2 and cheia else 0)]
            uv = [(ra[0] * math.cos(2 * math.pi * q / k), ra[0] * math.sin(2 * math.pi * q / k)), (ra[0] * math.cos(2 * math.pi * j / k), ra[0] * math.sin(2 * math.pi * j / k)),
                  (ra[1] * math.cos(2 * math.pi * j / k), ra[1] * math.sin(2 * math.pi * j / k)), (ra[1] * math.cos(2 * math.pi * q / k), ra[1] * math.sin(2 * math.pi * q / k))]
            M.f("med", f[::-1] if virar else f, uv[::-1] if virar else uv, "medalha_lado" if r < 2 else "medalha_aro", "medl" if r < 2 else "medf", "med", K)
    f, uv = A[-1], [(per[-1][0] * math.cos(2 * math.pi * q / k), per[-1][0] * math.sin(2 * math.pi * q / k)) for q in range(k)]
    M.f("med", f[::-1] if virar else f, uv[::-1] if virar else uv, "medalha", "medc", "med", K)
    ob = B.montar(M, "corrente_de_oficio", _mats(m, K), ZONAS)
    at = ob.data.attributes.new("elo", "INT", "POINT")
    for (parte, *_), i in M.idx.items():
        at.data[i].value = dono[parte]
    ob["centros"] = {str(k_): [round(v, 2) for v in p] for k_, p in centros.items()}
    return ob


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final): campos em props_base.campos
# ==========================================================================

def _cores():
    return carregar_design(AQUI)["cores_pintadas"]


def _k(grupo):
    return {a: B.lin(b) for a, b in _cores()[grupo].items()}


def _ferro(L, seed=0, marca=11.0, fundo=.8, claro=0.0):
    """Ferro de forja: batidas, casca escura, quina limpa, ferrugem só no vale. `claro` 0-1 = limpo pelo uso. (cor, rug, altura)"""
    k, N = _k("ferro"), len(L)
    alt, quina = B.martelado(L, marca, fundo, 11 + seed)[:2]
    n, f = B.ruido(L, 24, 21 + seed, 3), B.ruido(L, 2.2, 22 + seed, 3)
    cor = B.tinta(np.broadcast_to(k["base"], (N, 3)), k["crista"], np.clip(.18 + .40 * quina + .28 * n + .10 * f, 0, 1))
    cor = B.tinta(cor, k["vale"], np.clip(.35 - .55 * alt / max(fundo, .1) - .30 * n, 0, .85))
    vale = B.suave(.0, -.6, alt / max(fundo, .1) + .5 * B.ruido(L, 9, 23 + seed, 2))
    fer = np.clip(vale * B.suave(.15, .5, B.ruido(L, 17, 24 + seed, 3)), 0, 1)
    cor = B.tinta(cor, k["ferrugem"], .75 * fer * (1 - claro))
    cor = B.tinta(cor, k["crista"] * 1.25, .75 * claro)
    rug = .55 + .08 * n + .10 * f + .20 * fer - .24 * claro - .06 * quina
    return cor, np.clip(rug, .26, .85), .95 * (1 - .8 * fer), alt * (1 - .6 * claro) + .06 * f


def _fibra(L, tom, rel, seed, forca=.55):
    """Junta aos anéis a fibra fina ao comprido: feixes claros, poros curtos e escuros, um fio levantado aqui e ali. (tom, altura mm)"""
    a = B.ruido(L, 1.5, seed, 2, (1, 1, 34))
    b = B.ruido(L, 4.5, seed + 1, 2, (1, 1, 26))
    poro = B.suave(.42, .74, B.ruido(L, 1.05, seed + 2, 1, (1, 1, 13)))
    return tom * (1 - .25 * forca) + forca * (.75 * a + .55 * b - .85 * poro), rel + forca * (.11 * a + .06 * b - .16 * poro)


def pintor_vara(c):
    L, zona, N, Z = c["loc"], c["zona"], len(c["loc"]), ZONAS
    S = L[:, 2] + ORIGEM_S
    cor, rug, met, h = np.zeros((N, 3), np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)
    w = c["mat"] == "madeira"
    P, s = L[w], S[w]
    ma, es, fe = _k("madeira"), _k("estanho"), _k("ferro")
    # castanho rachado: os anéis cortam as oito faces de esguelha
    q = np.stack([np.hypot(P[:, 0] + 34, P[:, 1] - 22) + .011 * s + 2.2 * B.ruido(P, 170, 31, 2, (1, 1, 2.5)), .2 * P[:, 1], P[:, 2]], 1).astype(np.float32)
    tom, rel = _fibra(P, *B.veio(q, 32, 4.6, 52), 132, .6)
    larga = B.ruido(P, 150, 33, 2, (1, 1, 3))
    ang = np.arctan2(P[:, 1], P[:, 0])
    de_face = np.abs((ang / (math.pi / 4) + .5) % 1 - .5) * 2                 # 0 no meio da face, 1 na quina
    quina = B.suave(.80, .97, de_face + .07 * B.ruido(P, 16, 34, 2))
    pg = B.suave(PEGA_LISA[0] - 60, PEGA_LISA[0] + 40, s + 18 * B.ruido(P, 26, 35, 2)) * B.suave(PEGA_LISA[1] + 60, PEGA_LISA[1] - 40, s + 18 * B.ruido(P, 26, 36, 2))
    pg = np.maximum(pg, .55 * np.maximum(np.exp(-((s - 860) / 90) ** 2), np.exp(-((s - 400) / 80) ** 2)))
    base = B.tinta(np.broadcast_to(ma["base"], (len(P), 3)), ma["crista"], np.clip(.18 + .50 * tom + .36 * larga, 0, 1))
    base = B.tinta(base, ma["vale"], np.clip(-.95 * tom + .10, 0, .88))
    base = B.tinta(base, ma["vale"] * 1.35, .38 * pg)        # o óleo e a mão fecham o tom
    base = B.tinta(base, ma["crista"] * 1.12, (.50 + .20 * pg) * quina)
    moss = B.suave(.62, .82, B.ruido(P, 5, 37, 2, (1, 1, .8))) * quina * (1 - pg)
    base = B.tinta(base, ma["vale"], .5 * moss)
    base = base * (1 - .30 * np.maximum(B.suave(FERRO_PE + 22, FERRO_PE + 2, s), B.suave(CABECA - 20, CABECA - 2, s)))[:, None]       # sebo junto ao ferro
    # riscas embutidas: oito largas e as finas de 40 em 40, com fio escuro e o cravinho da emenda
    treme = .5 * B.ruido(P, 9, 38, 2)
    larg = np.min([np.abs(s - r) for r in RISCAS], 0) + treme
    fina = np.abs((s + FINA_PASSO / 2) % FINA_PASSO - FINA_PASSO / 2) + .6 * treme
    fina = np.where((s > RISCAS[0] - 30) & (s < RISCAS[-1] + 30) & (larg > RISCA_H / 2 + 8), fina, 99)
    fino_ok = float(B.suave(5.0, 2.5, c["texel"]))
    risca = np.maximum(B.suave(RISCA_H / 2 + .5, RISCA_H / 2 - .5, larg), fino_ok * B.suave(FINA_H / 2 + .5, FINA_H / 2 - .5, fina) * .96)
    borda = np.maximum(np.exp(-((larg - RISCA_H / 2 - 1.1) / .9) ** 2), fino_ok * np.exp(-((fina - FINA_H / 2 - .8) / .7) ** 2))
    base = B.tinta(base, ma["vale"] * .30, .85 * borda)
    m1, m2 = B.ruido(P, 13, 39, 3), B.ruido(P, 2.4, 40, 2)
    est = B.tinta(np.broadcast_to(es["risca"], (len(P), 3)), es["vale"], np.clip(.18 - .45 * m1 + .22 * m2 - .20 * pg, 0, .75))
    est = B.tinta(est, es["crista"] * 1.08, .60 * quina + .25 * pg * (1 - quina))
    risco = B.suave(.55, .78, B.ruido(P, 1.4, 41, 1, (1, 1, 12)))
    est = B.tinta(est, es["vale"], .35 * risco)
    cor[w] = B.tinta(base, est, risca)
    rug[w] = np.where(risca > .5, np.clip(.46 + .14 * m1 - .14 * pg - .10 * quina, .26, .7), np.clip(.52 + .05 * tom - .18 * pg - .06 * quina, .32, .8))
    met[w] = .9 * B.suave(.4, .6, risca)
    h[w] = rel * 1.7 * (1 - .65 * pg) * (1 - risca) - .55 * risca - .35 * borda - .6 * moss + .10 * m1 * risca
    w = ~w
    if w.any():
        P, s, z = L[w], S[w], zona[w]
        y = P[:, 1]
        claro = np.maximum(B.suave(34, 4, s + 8 * B.ruido(P, 9, 42, 2)), np.where(z == Z["garganta"], .9, 0))                      # bate no chão, roça no elo
        claro = np.maximum(claro, .5 * (z == Z["ponta"]))
        claro = np.maximum(claro, .30 * (z == Z["cravo"]))
        co, ru, me, hh = _ferro(P, 0, 11, .8, claro.astype(np.float32))
        beira = np.exp(-((s - 176) / 1.6) ** 2) + np.exp(-((s - 1876) / 1.6) ** 2) + (np.exp(-((s - 1911) / 1.8) ** 2) + np.exp(-((s - 1950) / 1.8) ** 2)) * (np.hypot(P[:, 0], y) < 28)
        co = co * (1 - .55 * np.clip(beira, 0, 1))[:, None]
        terra = B.suave(120, 20, s) * B.suave(-.1, .5, B.ruido(P, 12, 43, 3)) * (1 - claro)
        co = B.tinta(co, fe["ferrugem"] * 1.5, .45 * terra)
        cor[w], rug[w], met[w], h[w] = co, np.clip(ru + .25 * terra, .26, .95), me * (1 - .7 * terra), hh - .5 * beira
    return np.clip(cor, 0, 1), rug, met, h


def pintor_corrente_curta(c):
    L, N = c["loc"], len(c["loc"])
    z = L[:, 2] - ENCOSTO - ARAME
    enc = np.abs((z % PASSO_E) - 0) if False else np.minimum(np.abs((z + 3) % PASSO_E), PASSO_E - np.abs((z + 3) % PASSO_E))   # onde um elo monta no outro
    claro = B.suave(6.5, 2.0, enc) * B.suave(9.5, 6.0, np.hypot(L[:, 0], L[:, 1])) * .85
    cor, rug, met, h = _ferro(L, 3, 6.5, .45, claro.astype(np.float32))
    return np.clip(cor, 0, 1), rug, met, h


def pintor_pedra(c):
    L, zona, N, Z = c["loc"], c["zona"], len(c["loc"]), ZONAS
    p = _k("pedra")
    P = L - np.float32([0, 0, CENTRO - PIVO_2])
    cor, rug, met, h = np.zeros((N, 3), np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)
    # granito: feldspato claro, quartzo cinzento, mica preta
    fino = float(B.suave(4.5, 1.6, c["texel"]))
    d1, d2, v = T.voronoi3((L + .8 * B.ruido(L, 3, 51, 2)[:, None]).astype(np.float64), 4.2, 52)
    _, _, v2 = T.voronoi3(L.astype(np.float64), 2.4, 53)
    g = B.tinta(np.broadcast_to(p["base"], (N, 3)), p["crista"] * 1.12, fino * B.suave(.52, .60, v) * .85)
    g = B.tinta(g, p["vale"], fino * B.suave(.27, .22, v) * .75)
    g = B.tinta(g, p["vale"] * .28, fino * B.suave(.115, .085, v2) * .85)
    g = B.tinta(g, p["crista"] * 1.35, fino * B.suave(.965, .98, v2) * .6)
    larga = B.ruido(P, 60, 54, 3)
    g = g * (1 + .13 * larga)[:, None]
    grao = (v - .5) * .30 + B.ruido(L, 2.0, 55, 2) * .14
    lustro = B.suave(22, 52, P[:, 2] + 9 * B.ruido(P, 26, 56, 2)) * B.suave(30, 48, np.hypot(P[:, 0], P[:, 1]))
    g = B.tinta(g, p["vale"] * np.float32([1.05, .98, .86]), .30 * lustro)                                 # sebo das mãos na volta de cima
    pico = B.suave(.48, .74, B.ruido(P, 6.5, 57, 2)) * (1 - .8 * lustro)                                   # picado do escopro
    g = B.tinta(g, p["crista"] * 1.10, .30 * pico)
    a = np.arctan2(P[:, 1], P[:, 0])
    lasca = np.exp(-(np.remainder(a - 1.0 + np.pi, 2 * np.pi) - np.pi) ** 2 / .10 - ((P[:, 2] - 40) / 15) ** 2)
    g = B.tinta(g, p["raspada"] * .92, .75 * B.suave(.35, .6, lasca + .15 * B.ruido(P, 6, 58, 2)))
    # escorrido de ferrugem por baixo da cinta e da argola
    fe = _k("ferro")
    esc = B.suave(-18, -24, P[:, 2]) * B.suave(-58, -26, P[:, 2]) * B.suave(.05, .55, B.ruido(np.stack([a * 90, 0 * a, P[:, 2] * .12], 1).astype(np.float32), 9, 59, 2))
    esc = np.maximum(esc, .6 * B.suave(40, 20, np.hypot(P[:, 0], P[:, 1])) * (P[:, 2] > 50))
    g = B.tinta(g, fe["ferrugem"] * 1.25, .42 * esc)
    g = g * (1 - .42 * np.exp(-((np.abs(P[:, 2] + 2) - 19) / 2.6) ** 2) * (np.hypot(P[:, 0], P[:, 1]) > 70))[:, None]           # sombra encostada à cinta
    w = c["mat"] == "pedra"
    cor[w], rug[w], h[w] = g[w], (.86 - .26 * lustro + .04 * pico)[w], (grao * (1 - .6 * lustro) - .35 * pico)[w]
    # fundo raspado: escopro sempre na mesma direção, pedra viva
    w = c["mat"] == "pedra__raspada"
    if w.any():
        x, y = P[w][:, 0], P[w][:, 1]
        u, t = x * math.cos(.5) + y * math.sin(.5), -x * math.sin(.5) + y * math.cos(.5)
        on = u + 1.6 * B.ruido(np.stack([t, 0 * t, np.floor(u / 9) * 40], 1).astype(np.float32), 22, 61, 2)
        n_ = np.floor(on / 9)
        f = on / 9 - n_                                      # 0 a 1 dentro de cada passada
        corta = B.suave(-.45, -.25, B.ruido(np.stack([t, 0 * t, n_ * 57], 1).astype(np.float32), 26, 62, 1))                      # o escopro parava e recomeçava
        sul = B.suave(.20, .09, np.abs(f - .5)) * corta
        cr = np.exp(-((np.abs(f - .5) - .23) / .05) ** 2) * corta
        r = B.tinta(np.broadcast_to(p["raspada"], (w.sum(), 3)), p["raspada_crista"], np.clip(.35 + .5 * cr + .4 * larga[w], 0, 1))
        r = B.tinta(r, p["raspada_vale"], .85 * sul)
        r = B.tinta(r, p["vale"], fino * B.suave(.12, .09, v2[w]) * .45)
        borda = B.suave(FUNDO_R - 5, FUNDO_R + .5, np.hypot(x, y) + 2.0 * B.ruido(P[w], 5, 63, 2))
        r = B.tinta(r, p["raspada_crista"] * 1.12, .55 * borda)
        cor[w], rug[w], h[w] = r, .95, -.85 * sul + .30 * cr + .4 * grao[w]
    w = c["mat"] == "ferro"
    if w.any():
        q, z = L[w], zona[w]
        claro = np.where(z == Z["argola"], B.suave(-12, -2, q[:, 2]) * .85, np.where(z == Z["cravo"], .35, 0)).astype(np.float32)
        co, ru, me, hh = _ferro(q, 5, 10, .8, claro)
        aw, zz = a[w], P[w][:, 2] + 2
        ci = z == Z["cinta"]
        em = np.exp(-(((aw - 1.15) * 97 + .10 * zz) / 1.3) ** 2) * ci                                    # a emenda caldeada, atrás
        co = B.tinta(co, fe["vale"] * .5, .8 * em)
        be = B.suave(13.5, 16.5, np.abs(zz)) * ci
        co = B.tinta(co, fe["crista"] * 1.1, .40 * be)
        if not (zona == Z["cravo"]).any():                   # leve: os cravos pintam-se
            for g_ in (-math.pi / 2 - .45, -math.pi / 2 + .02, -math.pi / 2 + .50):
                d = np.hypot((np.remainder(aw - g_ + np.pi, 2 * np.pi) - np.pi) * 97, zz)
                co = B.tinta(co, fe["vale"] * .6, .8 * B.suave(10.5, 7.5, d) * ci)
                co = B.tinta(co, fe["crista"] * 1.1, .9 * B.suave(7.4, 5.8, d) * ci)
        ch = z == Z["chumbo"]
        co[ch] = (np.float32([.16, .16, .165]) * (1 + .35 * B.ruido(q, 7, 64, 3))[:, None])[ch]
        ru, me = np.where(ch, .62, ru), np.where(ch, .85, me)
        cor[w], rug[w], met[w], h[w] = co, ru, me, hh - .6 * em
    w = (zona == Z["chumbo"]) & (c["mat"] == "pedra")
    cor[w] = cor[w] * .55
    return np.clip(cor, 0, 1), np.clip(rug, .26, .97), met, h


def _estanho(V, claro, sujo):
    """Estanho batido e sujo. (cor, rug, met, altura)"""
    k, N = _k("estanho"), len(V)
    alt, quina = B.martelado(V, 8, .35, 71)[:2]
    n, f = B.ruido(V, 16, 72, 3), B.ruido(V, 1.6, 73, 2)
    cor = B.tinta(np.broadcast_to(k["base"], (N, 3)), k["crista"], np.clip(.20 + .30 * quina + .35 * n, 0, 1))
    cor = B.tinta(cor, k["vale"], np.clip(.18 - .50 * alt / .35 - .35 * n + .10 * f, 0, .7))
    cor = B.tinta(cor, k["vale"] * np.float32([.42, .39, .33]), np.clip(sujo, 0, .92))
    cor = B.tinta(cor, k["crista"] * 1.10, np.clip(claro, 0, .9))
    risco = B.suave(.58, .80, B.ruido(np.stack([V[:, 0] + V[:, 1], V[:, 1] - V[:, 0], V[:, 2]], 1).astype(np.float32), 1.3, 74, 1, (1, 14, 1)))
    cor = B.tinta(cor, k["vale"], .25 * risco)
    rug = .40 + .07 * n + .05 * f - .14 * claro + .24 * sujo + .08 * risco
    return cor, np.clip(rug, .22, .8), .95 - .25 * np.clip(sujo, 0, 1), alt * (1 - .6 * np.clip(claro, 0, 1)) - .08 * risco


def pintor_corrente_de_oficio(c):
    L, zona, N, Z = c["loc"], c["zona"], len(c["loc"]), ZONAS
    med = (zona == Z["medalha"]) | (zona == Z["medalha_aro"]) | (zona == Z["medalha_lado"])
    pl = (zona == Z["placa"]) | (zona == Z["placa_lado"])
    num = np.where(pl, np.round(L[:, 2] / 100), 0)
    V = L.copy()
    V[:, 0] += num * 61
    x, y = L[:, 0], L[:, 1]
    claro, sujo, h2 = np.zeros(N, np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)
    # placas: moldura saliente, campo rebaixado com o sujo encostado, um losango batido no meio
    a, b, cn = 37.0, 22.0, 9.0
    dx, dy = np.abs(x) - (a - cn), np.abs(y) - (b - cn)
    beira = cn - (np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0))      # mm da borda para dentro
    t = .35 * B.ruido(V, 6, 75, 2)
    campo = B.suave(5.6, 7.0, beira + t)
    canal = np.exp(-((beira + t - 6.6) / 1.0) ** 2)
    los = np.abs(x) / 1.5 + np.abs(y)
    losango = B.suave(8.6, 7.4, los + t)
    lc = np.exp(-((los + t - 9.2) / 1.0) ** 2)
    punho = np.exp(-((np.hypot(np.abs(x) - 22, y) - 2.4 + t) / .8) ** 2)                                   # duas marcas de punção
    m_ = pl.astype(np.float32)
    claro += m_ * (.62 * B.suave(3.2, .8, beira) + .45 * losango * B.suave(6, 1, los) + .22 * B.suave(5.4, 4.0, beira))
    sujo += m_ * (.80 * canal + .75 * lc + .55 * punho + .20 * campo * (1 - losango))
    h2 += m_ * (-.9 * campo + 1.0 * losango * campo - .4 * canal - .4 * lc - .4 * punho)
    # medalha: aro, e a balança de dois pratos em relevo, sem letra e sem escudo
    r = np.hypot(x, y)
    seg = lambda *q: _traco(x, y, *q)                                         # noqa: E731
    pratos = np.minimum(np.where(y < -2, np.abs(np.hypot(np.abs(x) - 20, y + 2) - 9.5), 99), seg((-29.5, -2, -10.5, -2), (10.5, -2, 29.5, -2)))
    cheio = ((np.hypot(np.abs(x) - 20, y + 2) < 9.5) & (y < -2)).astype(np.float32)
    d = np.minimum(seg((0, 27, 0, -26), (-21, 16, 21, 16), (-10, -28, 10, -28)) - 1.5, seg((-20, 16, -28, -2), (-20, 16, -12, -2), (20, 16, 28, -2), (20, 16, 12, -2)) - .55)
    d = np.minimum(d, np.minimum(pratos - .9, np.abs(np.hypot(x, y - 29) - 4) - 1.0))
    d = np.minimum(d, np.where(cheio > 0, -1, 99)) + .4 * t
    fig = B.suave(.7, -.5, d)
    volta = np.exp(-((d - 1.5) / 1.1) ** 2)
    m_ = (zona == Z["medalha"]).astype(np.float32)
    polido = B.suave(30, 8, np.hypot(x - 24, (y + 4) * .8) + 4 * B.ruido(V, 12, 76, 2))                    # o polegar, sempre do mesmo lado (a esquerda dele)
    canto = B.suave(37, 42, r)
    claro += m_ * (.60 * fig + .75 * polido)
    sujo += m_ * (.85 * volta * (1 - .5 * polido) + .75 * canto * (1 - .5 * polido) + .22 * (1 - fig) * (1 - polido))
    h2 += m_ * (2.0 * fig)
    m_ = (zona == Z["medalha_aro"]).astype(np.float32)
    cel = np.abs((np.arctan2(y, x) / (2 * np.pi) * 40) % 1 - .5) * 2                                       # aro picado
    pic = np.exp(-((r - 46.4) / 1.1) ** 2) * B.suave(.75, .45, cel)
    claro += m_ * (.65 * B.suave(47.5, 49, r) + .4 * polido)
    sujo += m_ * (.80 * pic + .70 * B.suave(43.6, 42.2, r))
    h2 -= m_ * .6 * pic
    ar = zona == Z["argola_of"]
    claro += ar * .35
    cor, rug, met, h = _estanho(V, claro, sujo)
    if (zona == Z["placa"]).sum() and not (c["mat"] == "x").any() and c["texel"] > 2:                      # atlas miúdo: o relevo vira só cor
        h2 = h2 * .5
    cor = cor * (1 - .25 * ar)[:, None]
    return np.clip(cor, 0, 1), rug, met, h + h2


def _traco(x, z, *segs):
    """Distância (mm) ao mais próximo dos segmentos (x0, z0, x1, z1)."""
    d = np.full(len(x), 99., np.float32)
    for x0, z0, x1, z1 in segs:
        ux, uz = x1 - x0, z1 - z0
        t = np.clip(((x - x0) * ux + (z - z0) * uz) / max(ux * ux + uz * uz, 1e-6), 0, 1)
        d = np.minimum(d, np.hypot(x - x0 - ux * t, z - z0 - uz * t))
    return d


# ==========================================================================
# Conferência: a pedra contra a haste
# ==========================================================================

def medir_folgas(versao="cheia"):
    """Vão (mm) entre a pedra e a haste: a prumo, e com o desvio de `pendurar_livre`. A vara tomba para o lado do braço, para trás e para
    os lados."""
    pc = balanca(versao)
    V = np.array([v.co for v in pc[2].data.vertices])

    def mede(E, P):
        M_ = np.array(E @ P)
        q = V @ M_[:3, :3].T + M_[:3, 3]
        d = np.hypot(q[:, 0], q[:, 1]) - (FACES / 2 + 1) / 1000
        d = d[(q[:, 2] * 1000 < VARA - ORIGEM_S) & (q[:, 2] * 1000 > -ORIGEM_S)]
        return d.min() * 1000 if len(d) else 999
    print("rumo 0 = a cabeça tomba para o lado do braço; 180 = para trás. Vão a prumo -> vão com pendurar_livre (graus de desvio)")
    for rumo in (0, 90, 180):
        for incl in range(0, 121, 15):
            R = Matrix.Rotation(math.radians(rumo), 3, "Z") @ Matrix.Rotation(math.radians(incl), 3, "X") @ Matrix.Rotation(math.radians(-rumo), 3, "Z")
            mt = matriz((0, 0, 0), R @ Vector((0, 0, 1)), R @ Vector((0, -1, 0)))
            E, P, g = pendurar_livre(mt)
            print(f"  rumo {rumo:3d}  inclina {incl:3d}: {mede(*pendurar(mt)):6.1f} -> {mede(E, P):6.1f}  ({g})")


# ==========================================================================
# Avulsos e folha
# ==========================================================================
#        nome: (função, pintor, lado da textura, osso)
PROPS = {"vara": (vara, pintor_vara, 2048, "sec_arma"), "corrente_curta": (corrente_curta, pintor_corrente_curta, 512, "sec_pedra_1"),
         "pedra": (pedra, pintor_pedra, 1024, "sec_pedra_2"), "corrente_de_oficio": (corrente_de_oficio, pintor_corrente_de_oficio, 2048, None)}
BALANCA = ("vara", "corrente_curta", "pedra")


def pintado(nome, versao="cheia", n=None):
    """Prop com a pintura provisória. "balanca" = as três peças montadas na pose parada, a pedra a prumo."""
    if nome == "balanca":
        pc = []
        for k in BALANCA:                                    # cada peça com os seus materiais: a pintura é por objeto
            f, pintor, lado, _ = PROPS[k]
            sup = {s: material(f"{s}_{k}", *SUPERFICIES[s]) for s in ("madeira", "ferro", "pedra", "pedra__raspada")}
            ob = f(versao, sup)
            B.aplicar_pintura(ob, _pelo_nome(pintor, k), min(n or 9999, lado if versao == "cheia" else lado // 2))
            pc.append(ob)
        return montar_balanca(pc)
    f, pintor, lado, _ = PROPS[nome]
    ob = f(versao)
    B.aplicar_pintura(ob, pintor, n or (lado if versao == "cheia" else lado // 2))
    return ob


def _pelo_nome(pintor, peca):
    def f(c):
        c = dict(c)
        c["mat"] = np.array([str(m)[:-len(peca) - 1] for m in c["mat"]], object)
        return pintor(c)
    return f


def exportar_avulsos():
    from blender_lib import preparar_cena
    for nome in ("balanca", "corrente_de_oficio"):
        for v, arq in (("cheia", nome), ("leve", nome + "_leve")):
            preparar_cena()
            obs = pintado(nome, v, 1024 if v == "cheia" else 512)
            obs = list(obs) if isinstance(obs, (list, tuple)) else [obs]
            for o in obs:
                if "centros" in o:
                    del o["centros"]
            B.exportar(obs, AQUI / "props" / f"{arq}.glb")
            for o in obs:
                print(f"[egas] {arq}: {o.name} {o['triangulos']} triângulos, {B.conferir(o)}")


if __name__ == "__main__":
    from blender_lib import preparar_cena
    if "folha" in sys.argv:
        import folha_props
        folha_props.rodar(sys.modules["__main__"], [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    preparar_cena()
    if "folgas" in sys.argv:
        medir_folgas()
        sys.exit()
    exportar_avulsos()
