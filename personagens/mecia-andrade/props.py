"""Props da Mécia Andrade (setor Props): as duas colheres de buxo e os quatro molhos de ervas da faixa. Ver props.md.

    import props
    co = props.colheres("cheia"); props.posicionar(co, arm, "sec_colheres", props.matriz_colheres())     # ou "leve"
    mo = props.molho_hipericao("cheia"); mo.matrix_world = props.matriz_molho("molho_hipericao")         # pesos: os de um ponto da faixa

COLHERES: origem = pivô `sec_colheres`, onde a laçada passa no cinto, (-75, -150, 990) no mundo; +Z para cima, -Y = frente; pendem para -Z.
MOLHOS: origem = meio do atado; +Z para as pontas; -Y = para fora do corpo (o lado +Y encosta na faixa).
`python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png.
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
from blender_lib import carregar_design, material                            # noqa: E402

# ==========================================================================
# Medidas do design (mm)
# ==========================================================================
COMPRIDO, CABO_R, BOTAO_R, CONCHA = 130.0, 4.0, 5.5, (44.0, 34.0, 10.0)
PIVO = (-75.0, -150.0, 990.0)
ABRE = 7.6                                                   # graus que cada colher abre para o seu lado: as conchas ficam lado a lado
# centro no mundo, para onde olha, quanto foge do esquadro da faixa (graus)
MOLHOS = {"molho_hipericao": ((-75, -110, 1250), (0, -1, 0), 12), "molho_alecrim": ((25, -135, 1135), (0, -1, 0), -10),
          "molho_marcela": ((115, -120, 1030), (.18, -1, 0), 14), "molho_carqueja": ((10, 125, 1190), (0, 1, 0), -13)}
DESCIDA = (285.0, 0.0, -420.0)                               # a faixa, do ombro direito à anca esquerda

ZONAS = {"cabo": 0, "botao": 1, "concha_fora": 2, "concha_dentro": 3, "beira": 4, "cordel": 5, "talo": 8, "corte": 9, "flor": 10, "folha": 11, "miolo": 12}
SUPERFICIES = {"madeira": ("#B9966A", 0.46, 0.0), "linho__cordel": ("#CBBE9E", 0.90, 0.0), "erva": ("#8E8450", 0.88, 0.0), "erva__flor": ("#B7984F", 0.90, 0.0), "erva__escura": ("#756E45", 0.88, 0.0)}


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


def matriz_colheres(pivo_mm=PIVO):
    return Matrix.Translation(Vector(pivo_mm) / 1000)


def matriz_molho(nome, centro_mm=None, normal=None, torto=None):
    """Molho -> mundo: atravessado na faixa, com o lado -Y para `normal`, tombado `torto` graus."""
    c, n, g = MOLHOS[nome]
    y = -Vector(normal or n).normalized()
    f = Vector(DESCIDA)
    z = y.cross(f - f.dot(y) * y).normalized()
    z = z if z.z > 0 else -z
    z = Matrix.Rotation(math.radians(g if torto is None else torto), 3, y) @ z
    mt = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    mt.translation = Vector(centro_mm or c) / 1000
    return mt


# ==========================================================================
# Colheres
# ==========================================================================

def _colher(M, nome, lado, cheia):
    """Uma colher de 130, de pé, conchas para baixo e abertas para a frente; `lado` = -1 (à direita dela) ou +1."""
    W = "madeira"
    g = math.radians(ABRE) * lado
    x0 = lado * 4.6
    leva = lambda x, y, z: (x0 + x * math.cos(g) - z * math.sin(g), y, x * math.sin(g) + z * math.cos(g))           # noqa: E731
    M.loc[nome] = lambda p: ((p[0] - x0) * math.cos(g) + p[2] * math.sin(g) + 60 * lado, p[1], -(p[0] - x0) * math.sin(g) + p[2] * math.cos(g))
    a, b, f = CONCHA[0] / 2, CONCHA[1] / 2, CONCHA[2]
    zc = -COMPRIDO + a                                       # centro da concha
    n = 6 if cheia else 4
    # cabo: botão, garganta e um engrossar leve antes da concha; a faca deixou-o de seis faces
    pf = [(0, 3.4), (-3.2, BOTAO_R), (-8.5, 3.6), (zc + a + 3, 3.7), (zc + a - 7, 4.6)] if cheia else [(0, 5.0), (-10, 4.0), (zc + a - 5, 4.4)]
    A = []
    for z, r in pf:
        q = (.35 if z == pf[-1][0] else 1)
        dy = 0 if q == 1 else 2.2 if cheia else -3.2         # a leve entra na beira, que é o que tem de concha ali
        A.append([leva(r * math.cos(t), dy + r * q * math.sin(t), z) for t in (2 * math.pi * (k + .5) / n for k in range(n))])
    B.loft(M, nome, A, lambda i, j: "botao" if cheia and i < 2 else "cabo", nome + "c", nome + "c", W, de=n // 4 + n // 2)
    B.tampa(M, nome, A[0], "botao", nome + "t", nome + "t", W, (1, 0, 0), (0, 1, 0))
    # concha: ovo mais largo em baixo
    m = 10 if cheia else 7
    ang = [2 * math.pi * k / m + math.pi / 2 for k in range(m)]
    ovo = lambda e, y, dz=0.0: [leva(b * e * math.cos(t) * (1 - .10 * math.sin(t)), y, zc + dz + a * e * math.sin(t)) for t in ang]    # noqa: E731
    uv = lambda p: (p[0], p[2])                              # noqa: E731
    k = nome + "x"
    M.loc[k] = M.loc[nome]
    beira = ovo(1, -f * .42)
    if cheia:
        dentro, meio, fora, fundo = ovo(.88, -f * .40), ovo(.55, f * .22), ovo(.86, f * .12), ovo(.46, f * .56)
        for P, Q, z_, gr, il in ((beira, dentro, "beira", "bd", "d"), (dentro, meio, "concha_dentro", "dd", "d"), (beira, fora, "concha_fora", "ff", "f"), (fora, fundo, "concha_fora", "ff", "f")):
            for i in range(m):
                j = (i + 1) % m
                q = (P[i], P[j], Q[j], Q[i])
                M.f(k, q, [uv(p) for p in q], z_, nome + gr, nome + il, W)
        B.tampa(M, k, meio, "concha_dentro", nome + "dd", nome + "d", W, (1, 0, 0), (0, 0, 1), centro=leva(0, f * .36, zc - 1))
        B.tampa(M, k, fundo, "concha_fora", nome + "ff", nome + "f", W, (1, 0, 0), (0, 0, 1))
    else:
        B.tampa(M, k, beira, "concha_dentro", nome + "dd", nome + "d", W, (1, 0, 0), (0, 0, 1), centro=leva(0, f * .25, zc))
        B.tampa(M, k, beira, "concha_fora", nome + "ff", nome + "f", W, (1, 0, 0), (0, 0, 1), centro=leva(0, f * .58, zc))


def colheres(versao="cheia", m=None):
    """Duas colheres iguais de 130, atadas uma à outra com cinco voltas de cordel, e a laçada do cinto. `madeira` e `linho__cordel`."""
    cheia = _cheia(versao)
    M, C = B.Malha(), "linho__cordel"
    for nome, lado in (("dir", -1), ("esq", 1)):
        _colher(M, nome, lado, cheia)
    # cinco voltas, justas por baixo dos botões
    n = 8 if cheia else 4
    pf = [(-10.5, 0), (-12, 1.5), (-18, 1.9), (-24, 1.5), (-25.5, 0)] if cheia else [(-10, 1.4), (-26, 1.4)]
    A = []
    for z, e in pf:
        l, r = 5.2 - z * math.tan(math.radians(ABRE)), 3.8 + e
        A.append([(l * (1 if math.cos(t) > 0 else -1) + r * math.cos(t), r * 1.05 * math.sin(t), z + .8 * math.sin(t)) for t in (2 * math.pi * (k + .5) / n for k in range(n))])
    B.loft(M, "atado", A, "cordel", "at", "at", C, de=n // 4)
    # laçada: sai do atado entre os dois cabos, dá a volta ao cinto (26 de alto) e volta
    y1 = 20.0
    P = [(-.6, -2, -13), (-1.4, -3.5, 4), (-.8, 3, 17), (0, 12, 19.5), (.6, y1, 13), (.6, 16, -16), (0, 3, -17)] if cheia else [(0, -2, -13), (0, 0, 15), (0, 12, 19), (0, y1, 10)]
    B.loft(M, "lacada", B.tubo_no_caminho(P, 1.7 if cheia else 2.2, 4 if cheia else 3, fim=(1, 1)), "cordel", "la", "la", C)
    if cheia:                                                # as duas pontas do nó
        for i, P in enumerate((((2, -5.4, -21), (4.5, -8.0, -28), (4.0, -7.0, -37)), ((-2, -5.4, -20), (-5.5, -7.5, -25), (-7.0, -6.8, -32)))):
            B.loft(M, f"ponta{i}", B.tubo_no_caminho(P, [1.5, 1.4, .9], 3), "cordel", f"p{i}", f"p{i}", C)
    M.fixas |= {"lacada", "atado"} if not cheia else set()
    return B.montar(M, "colheres", _mats(m, "madeira", C), ZONAS, ordem=("madeira", C))


# ==========================================================================
# Molhos
# ==========================================================================

def _curva(dx, dy, s=0.0):
    """Eixo mole do molho: cai para um lado e para baixo nas pontas; é reto no atado."""
    return lambda z: (dx * (z / 80) ** 2 + s * z / 80, dy * (abs(z) / 80) ** 1.7)


def _feixe(M, eixo, pf, mat, zona="talo", n=8, nome="feixe", dente=(9, 9)):
    """O corpo do molho: secção de gomos, um por haste; nas pontas as hastes acabam desencontradas (`dente`), com o meio fundo e escuro.
    `pf` = [(z, meia largura, meia espessura)]."""
    M.loc[nome] = lambda p: (p[0] - eixo(p[2])[0], p[1] - eixo(p[2])[1], p[2])
    A = []
    for i, (z, a, b) in enumerate(pf):
        cx, cy = eixo(z)
        d = -dente[0] if i == 0 else dente[1] if i == len(pf) - 1 else 0
        A.append([(cx + a * (1.0 if k % 2 else .80) * math.cos(t), cy + b * (1.0 if k % 2 else .80) * math.sin(t), z + d * (1, -.9, .5, -.6, .9, -1, .2, -.4)[k]) for k, t in ((k, 2 * math.pi * k / n + .10 * i) for k in range(n))])
    B.loft(M, nome, A, zona, nome, nome, mat, comp=[p[0] - pf[0][0] for p in pf], de=n // 4)
    for q, r in ((0, 1), (-1, -2)):
        c = Vector(B.mistura((*eixo(pf[q][0]), pf[q][0]), (*eixo(pf[r][0]), pf[r][0]), .35))
        B.tampa(M, nome, A[q], "miolo", f"{nome}{q}", f"{nome}{q}", mat, (1, 0, 0), (0, 1, 0), centro=tuple(c))


def _haste(M, nome, P, r, mat, corta=True, lados=3):
    """Talo solto; `corta` fecha a ponta de fora com o corte claro da foice."""
    A = B.tubo_no_caminho(P, r, lados)
    B.loft(M, nome, A, "talo", nome, nome, mat)
    if corta:
        d = (Vector(P[0]) - Vector(P[1])).normalized()
        u = d.orthogonal().normalized()
        B.tampa(M, nome, A[0], "corte", nome + "k", nome + "k", mat, u, d.cross(u))


def _pes(M, eixo, rng, mat, n, larg, esp, r=2.6, z0=-52, comp=(64, 84)):
    """Os pés das hastes, cortados à foice: cada um acaba na sua altura."""
    for i in range(n):
        t = 2 * math.pi * (i + rng.uniform(-.2, .2)) / n
        z = -rng.uniform(*comp)
        (ax, ay), (bx, by) = eixo(z), eixo(z0)
        a, b = larg * math.cos(t), esp * math.sin(t)
        _haste(M, f"pe{i}", [(ax + a * 1.06, ay + b * 1.02, z), (bx + a * .66, by + b * .66, z0 + 6)], r * rng.uniform(.85, 1.2), mat)


def _cordel(M, a, b, cheia=True):
    """Três voltas de cordel no meio, um pouco tortas, e a ponta do nó."""
    C, n = "linho__cordel", 7
    pf = [(-6.6, 0), (-4.4, 1.7), (-2.2, .5), (0, 1.8), (2.2, .5), (4.4, 1.7), (6.6, 0)]
    A = [[((a + e) * math.cos(t), (b + e) * math.sin(t), z + 1.3 * math.sin(t + .8)) for t in (2 * math.pi * k / n for k in range(n))] for z, e in pf]
    B.loft(M, "cordel", A, "cordel", "cordel", "cordel", C, comp=B.acumulado([(e, z, 0) for z, e in pf]), de=2)
    for i, P in enumerate((((3, -b - .5, 1), (10, -b - 3.5, -7), (12, -b - 2.0, -20)),)):
        B.loft(M, f"no{i}", B.tubo_no_caminho(P, [1.7, 1.5, .8], 3), "cordel", f"no{i}", f"no{i}", C)


def _botao(M, nome, c, r, h, rng, n=4):
    """Cacho de flor seca: abre do pé, encostado ao eixo do molho, para uma copa baixa de pontas desiguais."""
    c = Vector(c)
    t0 = rng.uniform(0, 6)
    A = []
    for k in range(n):
        t, q = t0 + 2 * math.pi * k / n, r * (rng.uniform(1.05, 1.35) if k % 2 else rng.uniform(.75, .95))
        A.append(tuple(c + Vector((q * math.cos(t), q * math.sin(t), (.20 if k % 2 else -.12) * h + rng.uniform(-.1, .1) * h))))
    cima, pe = tuple(c + Vector((0, 0, h * .42))), (c.x * .72, c.y * .72, c.z - h * 1.9)
    for alvo, il in ((cima, "a"), (pe, "b")):                # `rel` = (volta, quanto desce da copa para o pé: 0 a 1)
        L = 1.0 if il == "a" else 2.0
        for k in range(n):
            a, b = A[k], A[(k + 1) % n]
            t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            uv = [(r * L * math.cos(t0), r * L * math.sin(t0)), (r * L * math.cos(t1), r * L * math.sin(t1)), (0, 0)]
            M.f(nome, (a, b, alvo), uv, "flor", nome, nome + il, "erva__flor", [(k / n, 0), ((k + 1) / n, 0), (k / n, 0 if il == "a" else 1)])


def _folha(M, nome, a, d, larg, mat):
    """Folha estreita, de duas faces: base em `a`, ponta em `a + d`."""
    a, d = Vector(a), Vector(d)
    l = d.cross((0, .35, 1)).normalized() * larg / 2
    t = [tuple(a - l), tuple(a + l), tuple(a + d)]
    for i, (q, y) in enumerate(((t, 0), (t[::-1], 20))):
        M.fixas.add(nome + str(i))
        L = d.length
        uv = {t[0]: (0, y), t[1]: (larg, y), t[2]: (larg / 2, y + L)}
        M.f(nome + str(i), q, [uv[p] for p in q], "folha", nome + str(i), nome + str(i), mat)


def _leve(nome, m, eixo, pf, mats, corta, dente):
    """Volume denteado de seis lados: cada erva guarda o contorno dela. `pf` = [(z, a, b, zona, material)]."""
    M, n = B.Malha(), 6
    A = []
    for i, (z, a, b, *_) in enumerate(pf):
        cx, cy = eixo(z)
        ponta = i in (0, len(pf) - 1)
        A.append([(cx + a * (1 if k % 2 else .82) * math.cos(t), cy + b * (1 if k % 2 else .86) * math.sin(t), z + (dente * (1 if k % 2 else -1) * (1 if i else -.7) if ponta else 0))
                  for k, t in ((k, 2 * math.pi * k / n) for k in range(n))])
    B.loft(M, "leve", A, lambda i, j: pf[i][3], lambda i, j: f"g{pf[i][3]}", "leve", lambda i, j: pf[i][4], comp=[p[0] - pf[0][0] for p in pf], de=1)
    B.tampa(M, "leve", A[0], "corte", "l0", "l0", pf[0][4], (1, 0, 0), (0, 1, 0))
    z = pf[-1][0]
    B.tampa(M, "leve", A[-1], corta, "l1", "l1", pf[-2][4], (1, 0, 0), (0, 1, 0), centro=(*eixo(z), z + dente * .4))
    return B.montar(M, nome, _mats(m, *mats), ZONAS, ordem=mats)


def molho_hipericao(versao="cheia", m=None):
    """Hastes castanhas direitas, com cachos de flor amarelo-velho a sair a alturas diferentes. `erva`, `erva__flor` e `linho__cordel`."""
    e, H, F, C = _curva(7, 5, -2), "erva", "erva__flor", "linho__cordel"
    if not _cheia(versao):
        return _leve("molho_hipericao", m, e, [(-76, 17, 12, "talo", H), (-7, 13, 11, "cordel", C), (7, 13, 11, "talo", H), (30, 20, 14, "flor", F), (52, 30, 18, "flor", F), (74, 15, 11, "", "")], (H, F, C), "flor", 9)
    M, rng = B.Malha(), np.random.default_rng(21)
    _feixe(M, e, [(-58, 19, 13), (-9, 12.5, 11), (9, 12.5, 11), (50, 20, 13)], H, n=7)
    _pes(M, e, rng, H, 4, 21, 13)
    _cordel(M, 12.4, 11)
    for i, (x, y, z, r) in enumerate(((-19, -3, 66, 7), (-9, -6, 77, 6.5), (2, -3, 86, 6), (11, -7, 76, 7), (24, -2, 57, 6.5), (14, 5, 81, 6.5), (-2, -11, 65, 7), (-25, -3, 50, 6), (-12, -12, 56, 6.5), (9, -13, 58, 7), (19, -8, 66, 6.5), (-10, 6, 70, 7), (19, 5, 69, 6.5))):
        cx, cy = e(z)
        _botao(M, f"f{i}", (cx + x, cy + y, z - 4), r, r * 1.5, rng)
        if i in (4, 7, 0):
            bx, by = e(26)
            _haste(M, f"h{i}", [(cx + x * .85, cy + y * .85, z - 14), (bx + x * .5, by + y * .7, 26)], 1.5, H, False)
    return B.montar(M, "molho_hipericao", _mats(m, H, F, C), ZONAS, ordem=(H, F, C))


def molho_alecrim(versao="cheia", m=None):
    """Ramos cerrados de folha em agulha, o mais escuro dos quatro. `erva__escura` e `linho__cordel`."""
    e, H, C = _curva(-8, 6, 3), "erva__escura", "linho__cordel"
    if not _cheia(versao):
        return _leve("molho_alecrim", m, e, [(-64, 13, 11, "talo", H), (-24, 21, 15, "folha", H), (-7, 13, 11.5, "cordel", C), (7, 13, 11.5, "folha", H), (34, 25, 18, "folha", H), (74, 14, 9, "", "")], (H, C), "folha", 13)
    M, rng = B.Malha(), np.random.default_rng(22)
    _feixe(M, e, [(-56, 15, 11), (-9, 12.5, 11), (9, 12.5, 11), (36, 18, 13)], H, "folha", n=6)
    _pes(M, e, rng, H, 3, 14, 10, 2.6, comp=(60, 76))
    _cordel(M, 12.4, 11.2)
    # ramos: fusos que se tocam, um por haste, com agulhas a sair da beira
    for i, (x, y, z, r) in enumerate(((-21, -2, 66, 6.5), (-11, -10, 78, 7.5), (1, -12, 64, 8), (11, -6, 84, 7.5), (22, -3, 69, 7), (-14, 7, 72, 7), (8, 9, 76, 7))):
        P = []
        for q in (0, .45, .80, 1.0):
            zz = 14 + (z - 14) * q
            cx, cy = e(zz)
            P.append((cx + x * (.42 + .62 * q), cy + y * (.75 + .35 * q), zz))
        nome = f"r{i}"
        A = B.tubo_no_caminho(P, [r * .8, r * 1.08, r * .85, 1.0], 3, gira=.4 * i)
        M.loc[nome] = lambda p, i=i, P=P: (p[0] - B.interp(p[2], [q[2] for q in P], [q[0] for q in P]) + 40 * i, p[1] - B.interp(p[2], [q[2] for q in P], [q[1] for q in P]), p[2])
        B.loft(M, nome, A, "folha", nome, nome, H)
        for k in range(2):
            q = Vector(P[1]).lerp(Vector(P[2]), rng.uniform(-.7, 1.1))
            s = (1 if (k + i) % 2 else -1)
            _folha(M, f"{nome}a{k}", tuple(q + Vector((s * r * .7, -2, 0))), (s * rng.uniform(5, 9), rng.uniform(-6, 1), rng.uniform(9, 14)), 3.4, H)
    for k in range(5):
        s = 1 if k % 2 else -1
        z = -rng.uniform(16, 50)
        _folha(M, f"b{k}", (e(z)[0] + s * 12, -5, z), (s * rng.uniform(8, 12), -3, rng.uniform(4, 9)), 3.4, H)
    return B.montar(M, "molho_alecrim", _mats(m, H, C), ZONAS, ordem=(H, C))


def molho_marcela(versao="cheia", m=None):
    """Hastes claras e finas que abrem num tapete de cabecinhas palha. `erva`, `erva__flor` e `linho__cordel`."""
    e, H, F, C = _curva(5, 7, 4), "erva", "erva__flor", "linho__cordel"
    if not _cheia(versao):
        return _leve("molho_marcela", m, e, [(-72, 15, 11, "talo", H), (-7, 11, 10, "cordel", C), (7, 11, 10, "talo", H), (46, 24, 15, "flor", F), (56, 33, 21, "flor", F), (74, 22, 14, "", "")], (H, F, C), "flor", 5)
    M, rng = B.Malha(), np.random.default_rng(23)
    _feixe(M, e, [(-54, 15, 11), (-9, 11, 10), (9, 11, 10), (54, 23, 14)], H, n=7)
    _pes(M, e, rng, H, 4, 17, 12, 2.2, comp=(62, 82))
    _cordel(M, 11, 10)
    cab = [(0, -3, 81, 7.5), (-12, -4, 77, 7.5), (12, -4, 78, 7.5), (-5, -13, 71, 7.5), (-26, -1, 64, 7), (27, 0, 65, 7), (-5, 8, 77, 7.5), (8, 7, 77, 7.5), (7, -14, 70, 7.5), (20, -10, 65, 7), (-18, -10, 66, 7), (-22, 6, 69, 7), (21, 7, 70, 7)]
    for i, (x, y, z, r) in enumerate(cab):
        cx, cy = e(z)
        _botao(M, f"f{i}", (cx + x, cy + y, z - 3), r, r * 1.25, rng)
    for i in (4, 5):
        x, y, z, r = cab[i]
        (cx, cy), (bx, by) = e(z), e(22)
        _haste(M, f"h{i}", [(cx + x, cy + y, z - 5), (bx + x * .42, by + y * .75, 22)], 1.3, H, False)
    return B.montar(M, "molho_marcela", _mats(m, H, F, C), ZONAS, ordem=(H, F, C))


def molho_carqueja(versao="cheia", m=None):
    """Talos achatados com asas aos degraus, sem flor nem folha. `erva` e `linho__cordel`."""
    e, H, C = _curva(-6, 5, -3), "erva", "linho__cordel"
    if not _cheia(versao):
        return _leve("molho_carqueja", m, e, [(-72, 19, 9, "talo", H), (-30, 17, 10, "talo", H), (-7, 13, 9.5, "cordel", C), (7, 13, 9.5, "talo", H), (38, 24, 12, "talo", H), (70, 30, 9, "", "")], (H, C), "talo", 14)
    M, rng = B.Malha(), np.random.default_rng(24)
    _feixe(M, e, [(-50, 16, 8), (-9, 12.5, 9.5), (9, 12.5, 9.5), (36, 18, 10)], H, n=6)
    _cordel(M, 12.4, 9.6)
    for i in range(8):
        t = (i - 2.5) / 2.5                                  # -1 a 1 na largura
        y = (-7.5 if i % 2 else 3.5) - 3 * (1 - abs(t))
        zs = np.linspace(8, rng.uniform(60, 84), 5)
        cima, nome = i < 6, f"t{i}"
        if not cima:                                         # dois talos mostram-se em baixo
            t, zs, y = (i - 6.5) * 1.3, -np.linspace(8, rng.uniform(62, 80), 5), -5.5
        vira = rng.uniform(-.5, .5)
        E, D = [], []
        for k, z in enumerate(zs):
            cx, cy = e(z)
            q = abs(z) / 80
            w = (3.4, 6.2, 3.2, 6.0, 1.6)[k] * rng.uniform(.9, 1.1)                                    # as asas estreitam em cada nó
            c = Vector((cx + t * (11 + 17 * q ** 1.3), cy + y * (1 + .4 * q), z))
            l = Vector((math.cos(vira * (1 + q)), math.sin(vira * (1 + q)), .10 * (1 if k % 2 else -1)))
            E.append(tuple(c - l * w)), D.append(tuple(c + l * w))
        ac = B.acumulado(E)
        for lado, o in ((nome + "a", 0), (nome + "b", 30)):
            M.fixas.add(lado)
            M.loc[lado] = lambda p, i=i: (p[0] + 50 * i, p[1], p[2])
            for k in range(4):
                q = [E[k], D[k], D[k + 1], E[k + 1]]
                wa, wb = B.dist(E[k], D[k]) / 2, B.dist(E[k + 1], D[k + 1]) / 2
                uv = [(-wa, ac[k]), (wa, ac[k]), (wb, ac[k + 1]), (-wb, ac[k + 1])]
                if (o > 0) != (not cima):
                    q, uv = q[::-1], uv[::-1]
                M.f(lado, q, uv, "folha", lado, lado, H, uv)
    return B.montar(M, "molho_carqueja", _mats(m, H, C), ZONAS, ordem=(H, C))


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


def _cordel_cor(L, u, k, seed):
    """Cordel de linho de dois cabos: o fio enviesado e a sombra entre as voltas. `u` = mm ao longo da volta."""
    f1, f2 = B.ruido(L, 9, seed, 2), B.ruido(L, 1.4, seed + 1, 2)
    fio = .5 + .5 * np.sin(2 * np.pi * u / 3.2)
    cor = B.tinta(np.broadcast_to(k["base"], (len(L), 3)), k["crista"], np.clip(.55 * fio + .5 * f1 + .3 * f2, 0, 1))
    return B.tinta(cor, k["vale"], np.clip(.75 * (1 - fio) ** 2 - .4 * f1 + .15, 0, .9)), .45 * fio + .1 * f2


def pintor_colheres(c):
    L, zona, N, Z = c["loc"], c["zona"], len(c["loc"]), ZONAS
    cor, rug, h = np.zeros((N, 3), np.float32), np.full(N, .5), np.zeros(N)
    w = c["mat"] == "madeira"
    P, zn = L[w].copy(), zona[w]
    lado = np.sign(P[:, 0])
    x = P[:, 0] - 60 * lado
    P[:, 2] += 300 * lado                                    # cada uma com o seu veio
    z = L[w][:, 2]
    k = _k("madeira")
    q = np.stack([np.hypot(x + 9 * lado, P[:, 1] - 16) + .02 * z, .3 * P[:, 1], P[:, 2]], 1)
    co, tom, rel = _madeira(P, k, q, 301, 2.6, 34, 60, .45)
    zc = -COMPRIDO + CONCHA[0] / 2
    e = np.hypot(x / (CONCHA[1] / 2), (z - zc) / (CONCHA[0] / 2))
    ce = np.isin(zn, [Z["concha_fora"], Z["concha_dentro"], Z["beira"]])
    alt, quina = B.martelado(np.stack([x + 200 * lado, P[:, 1], z * .55], 1).astype(np.float32), 6.5, .35, 302)[:2]              # golpes de canivete
    dentro = np.isin(zn, [Z["concha_dentro"], Z["beira"]])
    pega = np.exp(-((z + 44) / 24) ** 4)                     # onde a mão vai: mais clara e lustrosa
    papa = dentro * B.suave(1.0, .2, e)                      # o fundo escureceu de papas e de anos
    co = B.tinta(co, k["crista"], np.clip(.50 * pega + .28 * quina * (1 - pega), 0, 1))
    co = B.tinta(co, k["vale"], np.clip(.52 * papa + .10 * papa * B.ruido(P, 9, 303, 2) + .55 * dentro * B.suave(.80, .88, e) * B.suave(.97, .89, e), 0, .8))
    co = B.tinta(co, k["crista"] * 1.06, .85 * ce * B.suave(.88, .97, e))                                                   # beira gasta
    co = B.tinta(co, k["vale"] * .8, .7 * (zn == Z["cabo"]) * B.suave(-8, -14, z) * B.suave(-32, -26, z))                   # sombra do cordel
    co = B.tinta(co, k["vale"], .55 * (zn == Z["cabo"]) * B.suave(-78, -90, z) * B.suave(1, 4, np.abs(x) + 2 * (P[:, 1] > 0)))
    for g in (-.32, -.06, .20):                              # três mossas de dentinhos, na borda da colher da esquerda
        px, pz = CONCHA[1] / 2 * np.sin(g + .75) * .97, zc - CONCHA[0] / 2 * np.cos(g + .75) * .97
        d = np.hypot(x - px, z - pz)
        no = (lado > 0) * ce * np.exp(-(d / 1.9) ** 2)
        co = B.tinta(co, k["vale"] * .75, .9 * no)
        rel = rel - 1.0 * no
    cor[w], h[w] = co, rel * .5 + alt * (1 - pega)
    rug[w] = np.clip(.46 - .12 * pega + .10 * papa + .05 * tom, .30, .7)
    w = ~w
    u = c["rel"][w][:, 0] + .45 * c["rel"][w][:, 1]
    co, r = _cordel_cor(L[w], u, _k("linho"), 304)
    v = np.where((L[w][:, 1] > -8) & (L[w][:, 2] < -10) & (L[w][:, 2] > -26.2), np.abs(np.remainder((L[w][:, 2] + 25.6) / 3.0, 1) - .5) * 2, 0)                     # cinco voltas
    co = B.tinta(co, _k("linho")["vale"] * .45, .92 * B.suave(.55, .95, v))
    cor[w], rug[w], h[w] = co, .9, r + 1.1 * (1 - v ** 2)
    return np.clip(cor, 0, 1), rug, np.zeros(N, np.float32), h


def pintor_molho(c):
    """O mesmo para os quatro: o nome do objeto dá a cor da haste."""
    L, zona, N, Z = c["loc"], c["zona"], len(c["loc"]), ZONAS
    tipo = c["ob"].name.split(".")[0]
    k, li = _k("erva"), _k("linho")
    s = {"molho_hipericao": 1, "molho_alecrim": 2, "molho_marcela": 3, "molho_carqueja": 4}[tipo]
    base = {1: k["flor_vale"] * 1.25, 2: k["escura"], 3: (k["crista"] + k["flor_crista"]) / 2, 4: k["base"]}[s]
    clara = {1: k["flor"] * .80, 2: k["base"], 3: k["flor_crista"], 4: k["crista"]}[s]
    leve = len(c["ob"].data.polygons) < 90
    x, y, z = L.T
    n1, n2 = B.ruido(L, 16, 310 + s, 2), B.ruido(L, 2.0, 320 + s, 2)
    # hastes ao comprido: seguem a abertura do molho a partir do atado
    ab = 1 + np.abs(z) / 70 * (.55 if tipo != "molho_alecrim" else .3)
    V = np.stack([x / ab, y / ab, z * .035], 1).astype(np.float32)
    f1, f2 = B.ruido(V, 3.2, 330 + s, 2), B.ruido(V, 1.5, 340 + s, 2)
    vao = np.clip(1 - np.abs(f1) * 3.4, 0, 1)
    cor = B.tinta(np.broadcast_to(base, (N, 3)), clara, np.clip(.32 + .75 * f1 + .45 * f2 + .4 * n1, 0, 1))
    cor = B.tinta(cor, k["vale"] * (.8 if s != 3 else 1.0), np.clip(1.0 * vao - .25 * f2, 0, .92))
    h, rug = .5 * f1 - .8 * vao + .2 * f2, np.full(N, .88)
    # folha
    fo = zona == Z["folha"]
    if s == 2:                                               # agulhas cerradas, a subir para fora
        lados = []
        for q, g in enumerate((-.42, .42)):                  # duas camadas cruzadas, abertas 24 graus
            for p in (x + y * .6, y - x * .6):
                W = np.stack([p * math.cos(g) - z * math.sin(g), np.full(N, 17.0 * q), (p * math.sin(g) + z * math.cos(g)) * .20], 1).astype(np.float32)
                lados.append(B.ruido(W, 1.35, 370 + q, 1))
        ny = np.abs(c["nrm"][:, 1])
        a_, b_ = (np.where(ny > .6, lados[2 * q], lados[2 * q + 1]) for q in (0, 1))
        ag = np.maximum(a_, b_)                              # por cima fica a agulha mais alta
        lz = B.suave(-.05, .42, ag)
        co = B.tinta(np.broadcast_to(base * .82, (N, 3)), clara, np.clip(.80 * lz + .25 * n1 - .10, 0, 1))
        co = B.tinta(co, k["vale"] * .70, np.clip(.85 * B.suave(.08, -.18, ag), 0, .85))
        cor, h = np.where(fo[:, None], co, cor), np.where(fo, 1.3 * lz, h)
    elif s == 4 and not leve:                                # asa: nervura ao meio, beira clara e quebradiça
        u, v = c["rel"][:, 0], c["rel"][:, 1]
        nv = np.exp(-(u / 1.0) ** 2)
        co = B.tinta(np.broadcast_to(base, (N, 3)), clara, np.clip(.30 + .35 * np.abs(u) / 4 + .7 * n1 + .4 * n2, 0, 1))
        co = B.tinta(co, k["flor"], np.clip(B.suave(.10, .5, n1) * .55, 0, 1))
        co = B.tinta(co, k["vale"], np.clip(.62 * np.exp(-((np.abs(u) - 1.7) / .7) ** 2) + .5 * B.suave(26, 6, np.abs(z)) + .25 * n2, 0, .9))
        cor, h = np.where(fo[:, None], co, cor), np.where(fo, .9 * nv, h)
    elif s != 4:
        co = B.tinta(np.broadcast_to(k["base"], (N, 3)), k["crista"], np.clip(.4 + n1 + .4 * n2, 0, 1))
        cor = np.where(fo[:, None], co, cor)
    # flor seca: grão de 3, coração escuro
    fl = zona == Z["flor"]
    g_, gq = B.martelado(L, 2.9 if s == 3 else 3.5, 1.0, 350 + s)[:2]
    t = np.clip(.5 + 1.5 * g_ + .4 * n1 + .25 * n2, 0, 1)
    co = B.tinta(np.broadcast_to(k["flor"] * (.92 if s == 1 else 1.02), (N, 3)), k["flor_crista"], t * (.7 if s == 1 else 1))
    co = B.tinta(co, k["flor_vale"], np.clip(1.0 * B.suave(.15, .75, gq) + (.30 if s == 1 else .08) - .8 * n1 - .4 * n2, 0, .95))
    baixo = np.clip(-c["nrm"][:, 2], 0, 1)
    if not leve:                                             # da copa para o pé, o grão de flor desfaz-se em pés finos
        d = c["rel"][:, 1] * fl
        pe = B.suave(.22, .42, d + .5 * n2)[:, None]
        co = co * (1 - pe) + pe * B.tinta(np.broadcast_to(base * .85, (N, 3)), k["vale"] * .8, np.clip(.30 + 1.1 * vao + .5 * n2, 0, .9))
        co = co * (1 - .45 * B.suave(.03, .5, d))[:, None]
    co = B.tinta(co, k["vale"], np.clip(.35 * baixo, 0, .85) if not leve else .55 * B.suave(48, 30, z) + .5 * B.suave(.15, .4, B.ruido(L, 11, 360, 2)))
    cor, h = np.where(fl[:, None], co, cor), np.where(fl, 1.5 * g_, h)
    # corte da foice, miolo escuro, e a sombra ao pé do atado
    ct = zona == Z["corte"]
    cor = np.where(ct[:, None], B.tinta(np.broadcast_to(k["flor_crista"], (N, 3)), k["flor_vale"], np.clip(.35 + n2, 0, 1)) if not leve else cor * .7, cor)
    cor = np.where((zona == Z["miolo"])[:, None], k["vale"] * .55, cor)
    cd = c["mat"] == "linho__cordel"
    cor = cor * (1 - .45 * ~cd * np.exp(-(np.maximum(np.abs(z) - 6.5, 0) / 5) ** 2))[:, None]
    if not leve:                                             # o lado de trás e os flancos ficam na sombra dos vizinhos
        cor = cor * (1 - .30 * ~cd * B.suave(-.3, .8, c["nrm"][:, 1]))[:, None]
    if cd.any():
        co, r = _cordel_cor(L[cd], c["rel"][cd][:, 0] + .5 * c["rel"][cd][:, 1], li, 305)
        v = np.where(np.hypot(x[cd], y[cd]) < 17, np.abs(np.remainder((z[cd] - 1.3 * np.sin(np.arctan2(y[cd], x[cd]) + .8) + 6.6) / 4.4, 1) - .5) * 2, 0)
        co = B.tinta(co, li["vale"] * .5, .85 * B.suave(.6, 1.0, v))
        cor[cd], h[cd], rug[cd] = co, r + .8 * (1 - v ** 2), .9
    return np.clip(cor, 0, 1), rug, np.zeros(N, np.float32), h


# ==========================================================================
# Avulsos e folha
# ==========================================================================
PROPS = {"colheres": (colheres, pintor_colheres, 1024, "sec_colheres"), **{n: (f, pintor_molho, 1024, None) for n, f in
         (("molho_hipericao", molho_hipericao), ("molho_alecrim", molho_alecrim), ("molho_marcela", molho_marcela), ("molho_carqueja", molho_carqueja))}}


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
            print(f"[mecia] {arq}: {o['triangulos']} triângulos, {B.conferir(o)}")


if __name__ == "__main__":
    if "folha" in sys.argv:
        import folha_props
        folha_props.rodar(sys.modules["__main__"], [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    exportar_avulsos()
