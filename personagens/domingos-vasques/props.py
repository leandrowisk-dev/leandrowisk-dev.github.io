"""Props do Domingos Vasques (setor Props): martelo de ferrador, tenaz em duas metades e ferradura de burrinha.
Ver props.md.

    import props
    ob = props.martelo("cheia");  props.posicionar(ob, arm, "sec_arma")
    a, b = props.tenaz("cheia")          # a: sec_tenaz (polegar), b: sec_tenaz_b (dedos)
    fe = props.ferradura("cheia")

MARTELO (metros): origem = eixo do cabo no centro da palma DIREITA (70 mm do pé); +Z para a cabeça;
-Y = face redonda; +Y = cunha.
TENAZ: origem = centro da palma ESQUERDA, no meio das duas hastes; +Z para a boca; X = eixo do rebite, que fica
em (0, 0, 250). A metade `a` tem a haste em -Y e a boca em +Y; a `b` é a mesma peça girada 180° em Z. A malha de `b`
nasce no referencial do rebite, com os mesmos eixos. **Abrir = girar `sec_tenaz_b` em +X.** O descanso é 5°.
FERRADURA: origem = centro da peça na face de fora do couro; -Y para fora; +Z para cima; pontas para cima.

Rodar `python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png;
`python3 props.py folga` mede a tenaz de 0° a 16°.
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
from blender_lib import carregar_design, material                            # noqa: E402

# ==========================================================================
# Medidas do design (mm)
# ==========================================================================
ORIGEM_S, CABECA_S, SOBRA = 70.0, 303.0, 8.0             # palma, centro da cabeça e madeira acima do olho
FACE_U, GUME_U = 55.0, -55.0                             # u = -Y, do cabo para a face
FACE_R, FURO_U, FURO_X = 17.0, 13.0, 10.0
REBITE, BOCA, HASTE = 250.0, 140.0, 340.0                # palma ao rebite; rebite à ponta da boca; rebite ao fim da haste
MORDIDA, CANA_Z, CANA_R, CANA_F = 60.0, 110.0, 15.0, 3.4  # a meia-cana atravessa a boca, a 110 do rebite
DESCANSO, ABERTA, MORDENDO = 5.0, 16.0, 14.0
FERRO_E = 6.0                                            # espessura da ferradura
COURO = 3.0                                              # o que os cravos atravessam

PEGAS = {"martelo": 70.0, "tenaz_da_ponta_das_hastes": 90.0}

ZONAS = {"cabo": 0, "cabo_ponta": 1, "corpo": 2, "olho_borda": 3, "face": 4, "labio": 5, "gume": 6, "mordida": 7, "boca": 8,
         "haste": 9, "pega": 10, "rebite": 11, "frente": 12, "aro": 13, "canal": 14, "furo": 15, "fundo_furo": 16, "costas": 17,
         "cravo": 18, "quina": 19}

SUPERFICIES = {"madeira": ("#A98457", 0.78, 0.0), "ferro__martelo": ("#6F7074", 0.46, 0.92), "ferro__face": ("#C2C4C7", 0.20, 1.0),
               "ferro__forja": ("#5C5C5F", 0.52, 0.90), "ferro__atrito": ("#A9ABAE", 0.28, 1.0), "ferro__ferradura": ("#8D8C8A", 0.34, 0.95)}


def _mats(m, *chaves):
    m = m or {}
    return {k: m.get(k) or material(k, *SUPERFICIES[k]) for k in chaves}


def _confere_versao(v):
    if v not in ("cheia", "leve"):
        raise ValueError(f"versao = {v!r}: use 'cheia' ou 'leve'")


def _base(z, x, origem):
    """Matriz com +Z em `z` e +X o mais perto possível de `x`."""
    z = Vector(z).normalized()
    x = Vector(x)
    x = (x - x.dot(z) * z).normalized()
    mt = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    mt.translation = Vector(origem)
    return mt


def matriz_martelo_na_pose(palma_mm=(-235, -300, 1010), cabeca_mm=(-126, -456, 1144), face=(0, -.7, -.7)):
    """Martelo -> mundo na pose parada; a face redonda olha para `face`."""
    z = (Vector(cabeca_mm) - Vector(palma_mm)).normalized()
    return _base(z, (-Vector(face)).cross(z), Vector(palma_mm) / 1000)


def matriz_tenaz_na_pose(palma_mm=(205, -330, 985), boca_mm=(43, -678, 1053), rebite=(0, 0, 1)):
    """Tenaz (sec_tenaz) -> mundo na pose parada; o eixo do rebite olha para `rebite` (para cima: a boca abre
    na horizontal e lê de cima)."""
    return _base(Vector(boca_mm) - Vector(palma_mm), rebite, Vector(palma_mm) / 1000)


def abertura(graus, centrar=True):
    """(M_a, M_b): matrizes locais que levam a tenaz do descanso (5°) a `graus`. M_b é o giro de `sec_tenaz_b` em volta
    do rebite; com `centrar`, M_a gira a tenaz toda metade para o outro lado, e o meio das hastes não sai da palma."""
    g = math.radians(graus - DESCANSO)
    P = Matrix.Translation((0, 0, REBITE / 1000))
    Ma = P @ Matrix.Rotation(-g / 2 if centrar else 0.0, 4, "X") @ P.inverted()
    return Ma, Matrix.Rotation(g, 4, "X")


def posicionar(ob, arm, osso, mt=None):
    """Prende 100% no osso, no descanso. Martelo -> `sec_arma`; tenaz -> `sec_tenaz` e `sec_tenaz_b`; ferradura ->
    `mixamorig:Spine2` (passe `mt`), ou deixe o Modelador copiar os pesos do couro."""
    return B.prender_no_osso(ob, arm, osso, mt)


# ==========================================================================
# Martelo
# ==========================================================================
#            s, meia largura (Y), meia espessura (X)
_CABO = [(0, 13.6, 10.4), (2.4, 16.3, 12.8), (11, 16.6, 13.0), (38, 15.1, 11.9), (112, 16.1, 12.6), (188, 15.3, 11.8), (250, 13.3, 10.2), (287, 13.0, 10.0)]


def _anel_cabo(s, ry, rx, lados):
    c = 1.4 * math.sin(math.pi * min(s / 290, 1))            # leve barriga para o lado da cunha
    out = []
    for k in range(lados):
        a = 2 * math.pi * k / lados
        r = 1 + .022 * math.sin(3 * a + s * .03) * (s < 260)
        out.append((r * rx * math.sin(a), c + r * ry * math.cos(a), s - ORIGEM_S))
    return out


def _secao(u, a, b, p, n, torto=0.0):
    """Anel da cabeça na estação u: superelipse a × b (X × Z), de redonda (p 2) a quadrada de quina batida (p 5)."""
    out = []
    for k in range(n):
        t = 2 * math.pi * (k + .5) / n
        c, s = math.cos(t), math.sin(t)
        e = torto * (math.sin(2.0 * k + u * .11) + .7 * math.sin(3.1 * k - u * .07))
        out.append(((a + e) * math.copysign(abs(c) ** (2 / p), c), -u, CABECA_S - ORIGEM_S + (b + e) * math.copysign(abs(s) ** (2 / p), s)))
    return out


def martelo(versao="cheia", m=None):
    """O martelo de ferrador: uma malha com `madeira`, `ferro__martelo` e `ferro__face`.
    Atributo `rel`: na cabeça (u, z a partir do centro); no cabo (perímetro, s)."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    M = B.Malha()
    # ---- cabo ----
    lados = 12 if cheia else 8
    S = _CABO if cheia else [_CABO[i] for i in (1, 3, 5, 7)]
    R = [_anel_cabo(*q, lados) for q in S]
    B.loft(M, "cabo", R, "cabo", "cabo", "cabo", "madeira", comp=[q[0] for q in S], de=lados // 2)
    B.tampa(M, "cabo", R[0], "cabo_ponta", "pe", "pe", "madeira", (1, 0, 0), (0, 1, 0))
    topo = CABECA_S + 17.5
    oval = lambda s, f, t=0.0, l_=lados: [((FURO_X + f) * math.sin(a), (FURO_U + f) * math.cos(a), s - ORIGEM_S + t * math.sin(a + .7))      # noqa: E731
                                          for a in (2 * math.pi * k / l_ for k in range(l_))]
    T_ = [oval(topo - 1.6, 0), oval(topo + SOBRA - 1.2, .5, .5), oval(topo + SOBRA, -.8, .5)] if cheia else [oval(topo - 1, 0), oval(topo + SOBRA, 0)]
    B.loft(M, "toco", T_, "cabo", "toco", "toco", "madeira", de=lados // 2)
    B.tampa(M, "toco", T_[-1], "cabo_ponta", "toco" if cheia else "toco_t", "toco_t", "madeira", (1, 0, 0), (0, 1, 0))
    # ---- cabeça ----
    F, C = "ferro__face", "ferro__martelo"
    n = 16 if cheia else 8
    if cheia:
        E = [(54.75, 10.5, 10.5, 2, "face", F), (53.5, 16.3, 16.3, 2, "face", F), (51.0, 17.6, 17.6, 2, "labio", F), (46.8, 15.7, 15.7, 2.1, "labio", C),
             (35, 13.9, 14.6, 3.0, "corpo", C), (18, 15.0, 17.2, 4.6, "corpo", C), (9, 16.3, 17.6, 5, "corpo", C), (0, 16.7, 17.5, 5, "corpo", C),
             (-9, 16.1, 17.5, 5, "corpo", C), (-18, 14.4, 17.2, 4.6, "corpo", C), (-31, 9.6, 16.0, 4.6, "corpo", C), (-46, 4.9, 15.2, 5, "corpo", C),
             (-53.2, 3.2, 15.0, 5, "gume", F), (-55, 1.9, 13.8, 4, "gume", F)]
        olho = (5, 9)
    else:
        E = [(54.6, 16.2, 16.2, 2, "face", F), (48, 17, 17, 2, "labio", C), (18, 15.3, 17.5, 5, "corpo", C), (-18, 14.6, 17.5, 5, "corpo", C), (-55, 2.8, 15, 5, "corpo", C)]
        olho = None
    R = []
    for i, (u, a, b, p, *_) in enumerate(E):
        r = _secao(u, a, b, p, n, .35 if cheia and 2 < i < 11 else 0)
        if cheia and i == 2:                                 # beirada amassada 1 a 2 para fora, mais de um lado
            r = [(x * (1 + .050 * max(0, math.sin(k * .39 + 2.4)) + .012 * math.sin(k * 1.57)), y - .4 * math.sin(k * .8),
                  CABECA_S - ORIGEM_S + (z - CABECA_S + ORIGEM_S) * (1 + .050 * max(0, math.sin(k * .39 + 2.4)) + .012 * math.sin(k * 1.57))) for k, (x, y, z) in enumerate(r)]
        R.append(r)
    zc = CABECA_S - ORIGEM_S
    rel = lambda p, *_: (-p[1], p[2] - zc)                                    # noqa: E731
    P = [B.acumulado([r[(3 * n // 4 + j) % n] for j in range(n)], True) for r in R]
    cu = B.acumulado([(0, u, max(a, b)) for u, a, b, *_ in E])
    topo_k = (n // 8, n // 8 + 1, n // 8 + 2) if cheia else ()                # lados que levam o furo do cabo, em cima
    base_k = tuple(k + n // 2 for k in topo_k)
    for i in range(len(E) - 1):
        zona, mat = E[i + 1][4], E[i + 1][5]
        zona = "face" if E[i][4] == "face" and zona == "face" else zona
        grupo = zona if zona in ("face", "gume") else "labio" if cheia and i == 1 else "corpo"      # a beirada é viva: o brilho não dá a volta
        for j in range(n):
            a, b = (3 * n // 4 + j) % n, (3 * n // 4 + j + 1) % n
            if olho and olho[0] <= i < olho[1] and (a in topo_k or a in base_k):
                continue
            q = (R[i][a], R[i][b], R[i + 1][b], R[i + 1][a])
            t = ((P[i][j] - P[i][-1] / 2, cu[i]), (P[i][j + 1] - P[i][-1] / 2, cu[i]), (P[i + 1][j + 1] - P[i + 1][-1] / 2, cu[i + 1]), (P[i + 1][j] - P[i + 1][-1] / 2, cu[i + 1]))
            M.f("cab", q, t, zona, grupo, "cab_f" if i < 2 else "cab_a" if i < 5 or not cheia else "cab_b", mat, [rel(p) for p in q])
    if cheia:                                                # olho: a beirada encosta na madeira, em cima e embaixo
        i0, i1 = olho
        for K_, sz, nome in ((topo_k, 1, "olho_c"), (base_k, -1, "olho_b")):
            ka, kb = K_[0], K_[-1] + 1
            fora = [R[i][ka] for i in range(i0, i1)] + [R[i1][k] for k in range(ka, kb)] + [R[i][kb] for i in range(i1, i0, -1)] + [R[i0][k] for k in range(kb, ka, -1)]
            m_ = 12
            dentro = [((FURO_X - .3) * math.sin(a), (FURO_U - .3) * math.cos(a), zc + sz * 16.1) for a in (2 * math.pi * k / m_ for k in range(m_))]
            j0 = min(range(m_), key=lambda j: B.dist(dentro[j], fora[0]))
            sent = 1 if B.dist(dentro[(j0 + 1) % m_], fora[2]) < B.dist(dentro[(j0 - 1) % m_], fora[2]) else -1
            D = [dentro[(j0 + sent * j) % m_] for j in range(m_ + 1)]
            M.faixa("cab", D, fora + [fora[0]], lambda p, *_: (sz * p[0], p[1]), "olho_borda", "corpo", nome, C, rel)
        ponta = (0.0, -FACE_U, zc)
        B.tampa(M, "cab", R[0], "face", "face", "face", F, (1, 0, 0), (0, 0, 1), centro=ponta)
    else:
        B.tampa(M, "cab", R[0], "face", "face", "face", F, (1, 0, 0), (0, 0, 1))
    B.tampa(M, "cab", R[-1], "gume", "gume_t", "gume_t", F, (1, 0, 0), (0, 0, 1))
    return B.montar(M, "martelo", _mats(m, "madeira", C, F), ZONAS)


# ==========================================================================
# Tenaz
# ==========================================================================

def _cana(z):
    """Fundo da meia-cana de Ø 30 a `z` mm do rebite."""
    d = abs(z - CANA_Z)
    return max(0.0, math.sqrt(max(CANA_R ** 2 - d * d, 0)) - (CANA_R - CANA_F))


# metade `a`, fechada (0°), a partir do rebite: z, y de dentro, y de fora, meia largura (X), centro em X, canto
_BOCA = [(140.0, 1.0, 6.0, 10.6, 0, 1.6), (137.6, .15, 7.2, 12.4, 0, 1.7), (119.5, .15, 8.6, 13.0, 0, 1.8), (115.0, .15 + _cana(115), 10.4, 13.1, 0, 1.8),
         (110.0, .15 + _cana(110), 11.4, 13.2, 0, 1.8), (105.0, .15 + _cana(105), 11.2, 13.1, 0, 1.8), (100.5, .15, 10.4, 13.0, 0, 1.8), (83.0, .15, 10.6, 12.8, 0, 2.0)]
# z, centro em Y, meia altura no plano, meia largura (X), centro em X, canto
_BRACO = [(76.0, 7.6, 5.8, 12.0, .2, 2.2), (59.0, 13.6, 5.9, 9.6, 1.0, 2.4), (49.5, 14.6, 6.2, 8.6, 2.2, 2.4), (38.0, 13.6, 7.2, 7.2, 4.3, 2.4), (25.5, 9.8, 9.2, 5.85, 6.15, 2.2), (12.5, 3.6, 14.6, 5.85, 6.15, 2.4),
          (0.0, 0.0, 16.6, 5.85, 6.15, 2.6), (-12.5, -3.6, 14.4, 5.85, 6.15, 2.4), (-26.0, -9.6, 9.0, 5.85, 6.15, 2.3), (-41.0, -13.0, 8.0, 6.0, 4.4, 2.6),
          (-66.0, -14.8, 7.7, 6.0, 1.6, 2.8), (-112.0, -17.2, 7.0, 5.9, .2, 2.9), (-176.0, -19.8, 6.2, 5.6, 0, 2.9), (-250.0, -21.0, 5.6, 5.4, 0, 2.9),
          (-300.0, -20.6, 5.1, 5.1, 0, 2.8), (-325.5, -19.8, 5.0, 5.0, 0, 2.8), (-329.5, -19.6, 6.3, 6.3, 0, 3.4), (-335.5, -19.4, 6.5, 6.5, 0, 3.6), (-340.0, -19.2, 3.9, 3.9, 0, 1.9)]


def _aneis_metade(cheia):
    E = [(z, (a + b) / 2, (b - a) / 2, hx, xc, c) for z, a, b, hx, xc, c in _BOCA] + _BRACO
    if not cheia:
        E = [E[i] for i in (0, 2, 4, 6, 7, 9, 10, 12, 14, 16, 18, 20, 23, 24, 26)]
    R = []
    for i, (z, y, hy, hx, xc, c) in enumerate(E):
        a, b = E[max(i - 1, 0)], E[min(i + 1, len(E) - 1)]
        t = Vector((0, b[1] - a[1], b[0] - a[0]))
        if z > 82 or abs(z) > 320:                           # a mordida é reta, e a ponta também
            t = Vector((0, 0, -1))
        t.normalize()
        nv = Vector((0, -t.z, t.y))                          # no plano da tenaz, para +Y
        cc = Vector((xc, y, z))
        bate = .35 * math.sin(z * .19) if -300 < z < -60 and cheia else 0      # haste batida a olho
        hy, hx = hy + bate, hx - .7 * bate
        X = Vector((1, 0, 0))
        if cheia:
            P = [(hx, -hy + c), (hx, hy - c), (hx - c, hy), (-hx + c, hy), (-hx, hy - c), (-hx, -hy + c), (-hx + c, -hy), (hx - c, -hy)]
        else:
            P = [(hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy)]
        R.append([tuple(cc + X * p + nv * q) for p, q in P])
    return E, R


def _metade(versao, lado, graus):
    """Malha de uma metade em mm, no referencial do rebite, girada de fechada para `graus`/2."""
    cheia = versao == "cheia"
    M = B.Malha()
    E, R = _aneis_metade(cheia)
    n = len(R[0])
    g = math.radians(graus / 2) * (-1 if lado == "a" else 1)
    Gi = Matrix.Rotation(-g, 3, "X")
    G = Matrix.Rotation(g, 3, "X") @ (Matrix.Identity(3) if lado == "a" else Matrix.Rotation(math.pi, 3, "Z"))
    gira = lambda p: tuple(G @ Vector(p))                                     # noqa: E731
    R = [[gira(p) for p in r] for r in R]
    zm = [(E[i][0] + E[i + 1][0]) / 2 for i in range(len(E) - 1)]

    def zona(i, j):
        z = zm[i]
        if z > 80:
            return "mordida" if j == (6 if cheia else 3) else "boca" if not cheia or j % 2 == 0 else "quina"
        return "pega" if z < -150 else "haste" if z < -40 else "corpo" if not cheia or j % 2 == 0 else "quina"
    mat = lambda i, j: "ferro__atrito" if zm[i] > 80 or zm[i] < -150 else "ferro__forja"        # noqa: E731
    grupo = lambda i, j: "ferro" if cheia else f"l{j}" if zm[i] > -30 else "ferro"             # noqa: E731
    ilha = lambda i, j: f"p{sum(zm[i] < c for c in (80, -30, -180))}"         # noqa: E731
    B.loft(M, "metade", R, zona, grupo, ilha, mat, comp=[-e[0] for e in E], de=0 if cheia else 1)
    B.tampa(M, "metade", R[0], "boca", "ponta", "ponta", "ferro__atrito", G @ Vector((1, 0, 0)), G @ Vector((0, 1, 0)))
    B.tampa(M, "metade", R[-1], "pega", "ferro" if cheia else "fim", "fim", "ferro__atrito", G @ Vector((1, 0, 0)), G @ Vector((0, 1, 0)))
    if lado == "a":                                          # o rebite atravessa as duas e vai com esta
        k = 14 if cheia else 5
        for sx in (1, -1):
            A = []
            for r, x in ((10.0, 11.6), (9.5, 14.9), (5.6, 16.8)) if cheia else ((9.6, 11.6), (7.0, 16.4)):
                A.append([(sx * (x + .35 * math.sin(a * 2 + sx) * (x > 12)), r * (1 + .05 * math.sin(3 * a + sx)) * math.cos(a), r * (1 + .05 * math.sin(2 * a)) * math.sin(a))
                          for a in (2 * math.pi * q / k for q in range(k))])
            B.loft(M, f"reb{sx}", A, "rebite", "rebite", f"reb{sx}", "ferro__forja")
            B.tampa(M, f"reb{sx}", A[-1], "rebite", "rebite", f"rebt{sx}", "ferro__forja", (0, 1, 0), (0, 0, 1))
            M.loc[f"reb{sx}"] = lambda p: tuple(p)
    M.loc["metade"] = lambda p: tuple(Gi @ Vector(p))        # fechada, no rebite; a `b` fica com x e y trocados de sinal
    if lado == "a":                                          # `a` é entregue no referencial da palma
        velha = dict(M.loc)
        for k_, f in velha.items():
            M.loc[k_] = lambda p, f=f: f((p[0], p[1], p[2] - REBITE))
        M.pts = [(x, y, z + REBITE) for x, y, z in M.pts]
    return M


def tenaz(versao="cheia", m=None, graus=DESCANSO):
    """
    [a, b]: duas malhas, `tenaz` (com o rebite, no referencial da palma) e `tenaz_b` (no do rebite), com
    `ferro__forja` e `ferro__atrito`. `graus` só para conferir: no personagem, 5° no descanso e o osso faz o resto.
    `loc` = mm a partir do rebite, com a tenaz fechada; `rel` = (perímetro, -z).
    """
    _confere_versao(versao)
    out = []
    for lado, nome in (("a", "tenaz"), ("b", "tenaz_b")):
        M = _metade(versao, lado, graus)
        out.append(B.montar(M, nome, _mats(m, "ferro__forja", "ferro__atrito"), ZONAS, forte=("mordida", "boca", "corpo"), ordem=("ferro__forja", "ferro__atrito")))
    return out


def tenaz_b(versao="cheia", m=None):
    """Só a metade dos dedos, para `MO.de_prop(..., "sec_tenaz_b", matrix_local)`."""
    a, b = tenaz(versao, m)
    bpy.data.objects.remove(a, do_unlink=True)
    return b


def tenaz_a(versao="cheia", m=None):
    a, b = tenaz(versao, m)
    bpy.data.objects.remove(b, do_unlink=True)
    return a


def montar_tenaz(a, b, graus_a_mais=0.0):
    """Pendura `b` em `a` no rebite (avulso e folha)."""
    b.parent = a
    b.matrix_local = Matrix.Translation((0, 0, REBITE / 1000)) @ Matrix.Rotation(math.radians(graus_a_mais), 4, "X")
    return a


def medir_tenaz(versao="cheia", passos=(0, 2, 3, 5, 8, 11, 14, 16)):
    """Abertura por abertura: cruzamento das malhas (tem de ser 0), folga entre elas, boca e hastes."""
    from mathutils.bvhtree import BVHTree
    out = []
    for g in passos:
        V, F = {}, {}
        for lado in "ab":
            M = _metade(versao, lado, g)
            dz = REBITE if lado == "a" else 0
            i = [k for (p, *_), k in M.idx.items() if p == "metade"]
            novo = {k: j for j, k in enumerate(i)}
            V[lado] = np.array([M.pts[k] for k in i]) - (0, 0, dz)
            F[lado] = [[novo[q] for q in f[0]] for f in M.faces if f[0][0] in novo]
        ta, tb = (BVHTree.FromPolygons([Vector(v) for v in V[k]], F[k], epsilon=0.0) for k in "ab")
        folga = min(min(tb.find_nearest(Vector(v))[3] for v in V["a"]), min(ta.find_nearest(Vector(v))[3] for v in V["b"]))
        def na_palma(V_):                                    # a haste na altura da palma: entre os dois anéis vizinhos
            n = 8 if versao == "cheia" else 4
            A = V_[:len(V_) // n * n].reshape(-1, n, 3)
            zz = A[:, :, 2].mean(1)
            i = np.argsort(np.where(zz >= -REBITE, zz, np.inf))[0]
            t = (zz[i] + REBITE) / (zz[i] - zz[i + 1])
            return (A[i] * (1 - t) + A[i + 1] * t)[:, 1]
        pa_, pb_ = na_palma(V["a"]), na_palma(V["b"])
        ponta = V["a"][V["a"][:, 2] > 134][:, 1].min() - V["b"][V["b"][:, 2] > 134][:, 1].max()
        out.append(dict(graus=g, cruzam=len(ta.overlap(tb)), folga_min=round(folga, 2), boca=round(float(ponta), 1),
                        hastes_eixo=round(float(pb_.mean() - pa_.mean()), 1), hastes_por_fora=round(float(pb_.max() - pa_.min()), 1)))
    return out


# ==========================================================================
# Ferradura de burrinha
# ==========================================================================
_FORA = [(29.3, 40.0), (33.2, 24.0), (35.0, 6.0), (34.0, -11.0), (28.6, -26.0), (16.8, -37.2), (0.0, -40.0)]       # do talão direito à pinça
_LARG = [(0, 12.0), (.12, 14.6), (.45, 17.0), (.80, 16.6), (1.0, 15.2)]       # largura do ferro, do talão à pinça (gasta)
FUROS_T = (.30, .50, .70)                    # onde estão, em fração do meio aro
CANAL = (3.5, 8.3)                           # onde corre o canal dos cravos, a partir da beirada de fora
CRAVADO = 0                                  # o de cima de cada lado leva cravo


def _contorno():
    """Aro de fora como curva fina, da ponta direita (x > 0) à esquerda, com normal para dentro."""
    P = np.array(_FORA + [(-x * 1.012, z + (.8 if z > 30 else 0)) for x, z in _FORA[-2::-1]], float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = np.linspace(0, d[-1], 400)
    Q = P
    for _ in range(3):                                       # curva suave pelos pontos (Chaikin)
        a, b = Q[:-1] * .75 + Q[1:] * .25, Q[:-1] * .25 + Q[1:] * .75
        Q = np.vstack([Q[:1], np.stack([a, b], 1).reshape(-1, 2), Q[-1:]])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    t = np.linspace(0, d[-1], 401)
    C = np.stack([np.interp(t, d, Q[:, 0]), np.interp(t, d, Q[:, 1])], -1)
    # a suavização encolhe: volta ao tamanho do design
    C[:, 0] *= 70 / np.ptp(C[:, 0])
    C[:, 1] = (C[:, 1] - C[:, 1].min()) * 80 / np.ptp(C[:, 1]) - 40
    C[:, 0] -= (C[:, 0].max() + C[:, 0].min()) / 2
    T_ = np.gradient(C, axis=0)
    T_ /= np.linalg.norm(T_, axis=1, keepdims=True)
    N_ = np.stack([T_[:, 1], -T_[:, 0]], -1)
    if (N_[200] @ (-C[200])) < 0:
        N_ = -N_
    return C, N_, t


def ferradura(versao="cheia", m=None, cravos=True, couro=COURO):
    """
    Ferradura de 80 × 70 × 6, ferro de 17, canal com 6 furos; nos dois de cima, um cravo que atravessa `couro` mm e
    dobra por dentro. Uma malha: `ferro__ferradura`. `rel` na frente = (mm ao longo do aro, mm da beirada de fora).
    """
    _confere_versao(versao)
    cheia = versao == "cheia"
    K = "ferro__ferradura"
    M = B.Malha()
    C, Nn, ac = _contorno()
    L = ac[-1]
    larg = lambda u: B.interp(1 - abs(2 * u - 1), *zip(*_LARG))               # noqa: E731

    def pt(u, inset, y):
        i = u * 400
        a, f = min(int(i), 399), i - min(int(i), 399)
        q, nn = C[a] * (1 - f) + C[a + 1] * f, Nn[a] * (1 - f) + Nn[a + 1] * f
        q = q + nn / np.linalg.norm(nn) * inset
        return (float(q[0]), float(y), float(q[1]))
    meia = 2.7 / L                                           # furo de 5,4 ao comprido
    tf = [t / 2 for t in FUROS_T] + [1 - t / 2 for t in FUROS_T[::-1]]
    uvp = lambda p, *_: (p[0], p[2])                                          # noqa: E731
    if not cheia:
        us = [0, .16, .33, .44, .56, .67, .84, 1]
        S = [[(0, 0), (.6, -FERRO_E), (larg(u) - .6, -FERRO_E + .4), (larg(u), 0)] for u in us]
        for i in range(len(us) - 1):
            for k, zona in enumerate(("aro", "frente", "aro", "costas")):
                a, b = S[i][k], S[i][(k + 1) % 4]
                c, d = S[i + 1][(k + 1) % 4], S[i + 1][k]
                q = [pt(us[i], *a), pt(us[i], *b), pt(us[i + 1], *c), pt(us[i + 1], *d)]
                r = [(us[i] * L, a[0]), (us[i] * L, b[0]), (us[i + 1] * L, c[0]), (us[i + 1] * L, d[0])]
                uv = [uvp(p) for p in q] if zona == "frente" else [(-p[0], p[2]) for p in q] if zona == "costas" else [(us[i] * L, a[1]), (us[i] * L, b[1]), (us[i + 1] * L, c[1]), (us[i + 1] * L, d[1])]
                M.f("aro", q, uv, zona, f"g{k}", f"g{k}", K, r)
        for i, u in ((0, 0), (-1, 1)):
            q = [pt(u, *a) for a in S[i]]
            M.f("aro", q, [(a[0], a[1]) for a in S[i]], "aro", f"talao{i}", f"talao{i}", K, [(u * L, a[0]) for a in S[i]])
        return B.montar(M, "ferradura", _mats(m, K), ZONAS)

    us, furo = [0.0], {}
    for k, t in enumerate(tf):
        furo[len(us)] = k
        us += [t - meia, t + meia]
    us.append(1.0)
    i = len(us) // 2                                         # a pinça, onde a curva é fechada, ganha três pontos
    pinca = [us[i - 1] + (us[i] - us[i - 1]) * q / 4 for q in (1, 2, 3)]
    us[i:i] = pinca
    furo = {j + (3 if k > 2 else 0): k for j, k in furo.items()}
    gasto = lambda u: .9 * math.exp(-((u - .47) / .10) ** 2)                  # noqa: E731   pinça comida pelo caminho
    linhas = [[pt(u, 0, -FERRO_E + 1.9 + gasto(u)) for u in us], [pt(u, CANAL[0], -FERRO_E + gasto(u) * .8) for u in us],
              [pt(u, CANAL[1], -FERRO_E + .1) for u in us], [pt(u, larg(u), -FERRO_E + 1.1) for u in us]]
    ins = [[0] * len(us), [CANAL[0]] * len(us), [CANAL[1]] * len(us), [larg(u) for u in us]]
    for k, zona in enumerate(("quina", "canal", "frente")):
        for i in range(len(us) - 1):
            q = [linhas[k][i], linhas[k + 1][i], linhas[k + 1][i + 1], linhas[k][i + 1]]
            r = [(us[i] * L, ins[k][i]), (us[i] * L, ins[k + 1][i]), (us[i + 1] * L, ins[k + 1][i + 1]), (us[i + 1] * L, ins[k][i + 1])]
            if zona == "canal" and i in furo and not (cravos and furo[i] in (CRAVADO, 5 - CRAVADO)):
                ce = np.mean(q, axis=0)
                fu = [tuple(np.array([*(ce + (np.array(p) - ce) * .72)]) * (1, 0, 1) + (0, -1.2, 0)) for p in q]
                M.f("aro", fu, [uvp(p) for p in fu], "fundo_furo", "fundo", "frente", K, r)
                for a in range(4):
                    b = (a + 1) % 4
                    w = [q[a], q[b], fu[b], fu[a]]
                    M.f("aro", w, [uvp(p) for p in w], "furo", f"furo{i}{a}", "frente", K, [r[a], r[b], r[b], r[a]])
                continue
            M.f("aro", q, [uvp(p) for p in q], zona, "frente", "frente", K, r)
    # costas com metade das divisões: ninguém vê, e o contorno é o mesmo
    ub = [0.0, *tf[:3], *pinca, *tf[3:], 1.0]
    fb, ib = [pt(u, 0, 0) for u in ub], [pt(u, larg(u), 0) for u in ub]
    for a, b, nome, k in ((linhas[0], fb, "fora", 0), (linhas[-1], ib, "dentro", 1)):
        aca, acb = B.acumulado(a), B.acumulado(b)
        e = aca[-1] / acb[-1]
        M.faixa("aro", a, b, lambda p, w, i: (aca[i], -FERRO_E) if w == "P" else (acb[i] * e, 0), "aro", nome, nome, K,
                lambda p, w, i: ((us if w == "P" else ub)[i] * L, 0 if nome == "fora" else 17))
    M.faixa("aro", fb, ib, lambda p, *_: (-p[0], p[2]), "costas", "costas", "costas", K, quads=True)
    for i, u in ((0, 0), (-1, 1)):
        q = [fb[i]] + [li[i] for li in linhas] + [ib[i]]
        ii = [0, *[x[i] for x in ins], larg(u)]
        M.f("aro", q, [(a, p[1]) for a, p in zip(ii, q)], "aro", f"talao{i}", f"talao{i}", K, [(u * L, a) for a in ii])
    if cravos:
        for i, k in furo.items():
            if k in (CRAVADO, 5 - CRAVADO):
                _cravo(M, f"cravo{k}", np.mean([linhas[1][i], linhas[1][i + 1], linhas[2][i], linhas[2][i + 1]], axis=0),
                       np.array(linhas[1][i + 1]) - np.array(linhas[1][i]), couro, k)
    return B.montar(M, "ferradura", _mats(m, K), ZONAS, forte=("frente",))


def _cravo(M, nome, c, d, couro, k):
    """Cabeça de cravo batida no furo e a espiga dobrada por dentro do couro."""
    K = "ferro__ferradura"
    a = math.atan2(d[2], d[0]) + (.16 if k else -.10)
    e1, e2 = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
    if e2 @ np.array([c[0], 0, c[2]]) < 0:
        e2 = -e2
    q = lambda w, h, y: [tuple(np.array([c[0], y, c[2]]) + e1 * x * w + e2 * z * h) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]       # noqa: E731
    A = [q(3.4, 2.6, -FERRO_E + .7), q(3.8, 3.0, -FERRO_E - .9), q(2.4, 1.7, -FERRO_E - 2.2)]
    B.loft(M, nome, A, "cravo", lambda i, j: f"{nome}{i}{j}", nome, K)
    B.tampa(M, nome, A[-1], "cravo", nome + "t", nome + "t", K, (1, 0, 0), (0, 0, 1))
    y = couro + 1.0
    base = np.array([c[0], 0, c[2]])
    P = [tuple(base + (0, -.6, 0)), tuple(base + (0, y, 0)), tuple(base + e2 * -10.5 + (0, y + .3, 0))]
    R = B.tubo_no_caminho(P, [1.9, 1.9, .7], 3, chato=.8, largura_em=tuple(e1))
    B.loft(M, nome + "e", R, "cravo", nome + "e", nome + "e", K)
    B.tampa(M, nome + "e", R[-1], "cravo", nome + "f", nome + "f", K, (1, 0, 0), (0, 1, 0))


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final): campos em props_base.campos
# ==========================================================================

def _vazio(N):
    return np.zeros((N, 3), np.float32), np.full(N, .5, np.float32), np.ones(N, np.float32), np.zeros(N, np.float32)


def _cor3(q, n):
    return np.broadcast_to(q, (n, 3))


def pintor_martelo(c):
    d = carregar_design(AQUI)["cores_pintadas"]
    fe, ma = {k: B.lin(v) for k, v in d["ferro"].items()}, {k: B.lin(v) for k, v in d["madeira"].items()}
    loc, zona, mat = c["loc"], c["zona"], c["mat"]
    Z = ZONAS
    N = len(loc)
    cor, rug, met, h = _vazio(N)
    s = loc[:, 2] + ORIGEM_S
    w = mat == "madeira"
    L, S = loc[w], s[w]
    tom, rel = B.veio(L, 7, 3.4, 24)
    pg = B.suave(8, 34, S) * B.suave(205, 135, S) * (.72 + .28 * B.ruido(L, 34, 61, 3)) + .30 * np.exp(-((S - 70) / 34) ** 2)
    pg = np.clip(pg, 0, 1.1)
    base = B.tinta(_cor3(ma["base"], len(S)), ma["crista"], np.clip(.3 + .5 * tom + .4 * B.ruido(L, 40, 62, 3), 0, 1))
    base = B.tinta(base, ma["pega"] * .82, pg)
    base = B.tinta(base, ma["vale"], np.clip(-.6 * tom, 0, .8) * (1 - .3 * np.clip(pg, 0, 1)))
    base *= (1 - .55 * B.suave(246, 284, S) * B.suave(330, 300, S))[:, None]          # fuligem e ferro junto ao olho
    pe = B.suave(13, 0, S)                                   # pé esgarçado de bater e apoiar
    fib = B.ruido(L, 1.3, 63, 2, (1, 1, 7))
    base = base * (1 + pe * (.30 * fib - .14))[:, None]
    tp = zona[w] == Z["cabo_ponta"]
    alto = tp & (S > 200)
    base[alto] *= (.72 + .10 * tom[alto])[:, None]
    corte = np.exp(-((L[:, 0] - .4 - .05 * L[:, 1]) / .75) ** 2) * alto * B.suave(12.5, 11, np.abs(L[:, 1]))     # cunha que aperta o cabo
    base = B.tinta(base, ma["vale"] * .35, .9 * corte)
    cor[w], rug[w], met[w] = base, np.clip(.78 - .32 * np.clip(pg, 0, 1) + .05 * tom + .08 * pe, .42, .95), 0
    h[w] = rel * 1.4 * (1 - .65 * np.clip(pg, 0, 1)) + .35 * pe * fib - .5 * corte + .10 * B.ruido(L, 14, 64, 2)

    f = ~w
    L, U, V, z_ = loc[f], -loc[f][:, 1], s[f] - CABECA_S, zona[f]
    n = len(L)
    mart, borda = B.martelado(L, 14, .6, 21)
    fino, mancha = B.ruido(L, 1.8, 65, 3), B.ruido(L, 24, 66, 4)
    raio = np.hypot(L[:, 0], V)
    canto = np.clip(B.suave(13, 6, np.abs(np.hypot(L[:, 0] / 10, U / 13) - 1.0) * 14) * (np.abs(V) > 14), 0, 1)
    esc = np.clip(.32 + .58 * mancha + .14 * borda + .14 * fino + .75 * canto, 0, 1)
    C = B.tinta(_cor3(fe["martelo_crista"], n), fe["martelo"], np.clip(esc * 1.6, 0, 1))
    C = B.tinta(C, fe["martelo_vale"], np.clip(esc * 1.5 - .75, 0, .9))
    R = .45 + .13 * esc + .03 * fino
    H = mart + .04 * fino
    Mt = np.full(n, .92, np.float32)
    # quinas do corpo roçadas: claras
    q = B.suave(18.0, 20.6, np.hypot(L[:, 0], V)) * (np.abs(U) < 40) * (.6 + .4 * mancha)
    C, R = B.tinta(C, fe["face_vale"], .65 * np.clip(q, 0, 1)), R - .12 * np.clip(q, 0, 1)
    # face e gume polidos; o claro sobe pela beirada e morre no corpo
    pf = np.maximum(B.suave(44.5, 50.5, U + 1.5 * mancha), B.suave(-43.5, -49.5, U + 1.8 * mancha))
    ris = B.ruido(np.stack([L[:, 0] + .4 * V, V - .4 * L[:, 0], U], -1), .8, 67, 2, (1, 22, 1))
    ris2 = B.ruido(np.stack([L[:, 0] - .7 * V, V + .7 * L[:, 0], U], -1), .9, 68, 2, (26, 1, 1))
    ponto_ = B.suave(.60, .78, B.ruido(L, 3.2, 69, 2)) * (U > 50) * B.suave(17, 6, raio)       # mossas de cabeça de cravo
    lim = B.tinta(_cor3(fe["face"], n), fe["face_crista"], np.clip(.4 + .5 * ris, 0, 1))
    lim = B.tinta(lim, fe["face_vale"], np.clip(.30 * mancha + .35 * ponto_ + .25 * np.clip(-ris2, 0, 1) + .55 * B.suave(16.3, 18, raio) * (U > 49), 0, 1))
    C = B.tinta(C, lim, pf)
    R = R * (1 - pf) + pf * (.19 + .035 * ris + .03 * ris2 + .05 * ponto_)
    Mt = Mt * (1 - pf) + pf
    H = H * (1 - pf) + pf * (.014 * ris + .012 * ris2 - .10 * ponto_ + .05 * B.ruido(L, 9, 70, 2))
    cor[f], rug[f], met[f], h[f] = C, R, Mt, H
    return np.clip(cor, 0, 1), np.clip(rug, .1, .95), met, h


def pintor_tenaz(c):
    """Serve às duas metades: `loc` vem da tenaz fechada, a partir do rebite."""
    d = carregar_design(AQUI)["cores_pintadas"]["ferro"]
    fe = {k: B.lin(v) for k, v in d.items()}
    L, zona = c["loc"], c["zona"]
    Z = ZONAS
    n = len(L)
    z = L[:, 2]
    mart, borda = B.martelado(L / np.array([1, 1, 2.1], np.float32), 12, .66, 31)
    fino, mancha = B.ruido(L, 1.7, 71, 3), B.ruido(L, 26, 72, 4)
    esc = np.clip(.34 + .60 * mancha + .10 * borda + .16 * fino - .8 * mart, 0, 1)      # o alto da batida fica claro, o fundo guarda a carepa
    C = B.tinta(_cor3(fe["forja_crista"], n), fe["forja"], np.clip(esc * 1.5, 0, 1))
    C = B.tinta(C, fe["forja_vale"], np.clip(esc * 1.6 - .8, 0, .9))
    R, H, Mt = .50 + .10 * esc + .03 * fino, mart + .05 * fino, np.full(n, .90, np.float32)
    # casca de forja (carepa) solta em placas: um pouco mais escura e áspera
    placa = B.suave(.12, .30, B.ruido(L, 13, 73, 3))
    R, H = R + .06 * placa, H + .08 * placa
    qn = (zona == Z["quina"]) | (zona == Z["rebite"]) & (np.abs(L[:, 0]) > 14)
    roca = np.clip((.55 + .5 * mancha) * qn, 0, .8)
    C, R = B.tinta(C, fe["atrito_vale"], roca), R - .14 * roca
    # disco de atrito em volta do rebite, onde uma metade gira na outra
    giro = B.suave(18.5, 16, np.hypot(L[:, 1], z)) * (np.abs(L[:, 0]) < 1.2)
    # boca e pega: polidas, com passagem de 40
    pol = np.maximum(B.suave(66, 104, z + 9 * mancha), B.suave(-140, -190, z + 14 * mancha))
    pol = np.maximum(pol, giro)
    pega = z < -100
    risc = np.where(pega, B.ruido(L, .8, 74, 2, (1, 1, 26)), B.ruido(L, .8, 75, 2, (18, 1, 3)))
    lim = B.tinta(_cor3(fe["atrito"], n), fe["atrito_crista"], np.clip(.35 + .5 * risc + .4 * mancha, 0, 1))
    lim = B.tinta(lim, fe["atrito_vale"], np.clip(.22 - .45 * mancha + .06 * borda, 0, .8))
    mord = zona == Z["mordida"]
    pol = np.where(pega, pol * (.86 + .14 * B.ruido(L, 20, 76, 3)), pol)
    C = B.tinta(C, lim, pol)
    R = R * (1 - pol) + pol * (.265 + .04 * risc - .05 * mord + .04 * np.clip(-mancha, 0, 1))
    Mt = Mt * (1 - pol) + pol
    H = H * (1 - .72 * pol) + pol * .014 * risc
    C = B.tinta(C, fe["atrito_vale"] * .8, .45 * mord * np.exp(-((np.abs(z - CANA_Z) - 9.4) / .8) ** 2))
    # sujeira no encontro do rebite com o ferro
    sj = np.exp(-((np.hypot(L[:, 1], z) - 10.6) / 1.0) ** 2) * (np.abs(L[:, 0]) > 11) * (zona != Z["rebite"])
    C, R, H = B.tinta(C, fe["forja_vale"] * .6, .85 * sj), R + .15 * sj, H - .4 * sj
    return np.clip(C, 0, 1), np.clip(R, .12, .95), Mt, H


pintor_tenaz_a = pintor_tenaz_b = pintor_tenaz


def pintor_ferradura(c):
    d = carregar_design(AQUI)["cores_pintadas"]["ferro"]
    fe = {k: B.lin(v) for k, v in d.items()}
    L, zona, r = c["loc"], c["zona"], c["rel"]
    Z = ZONAS
    n = len(L)
    mart, borda = B.martelado(L, 8, .30, 41)
    fino, mancha = B.ruido(L, 1.1, 81, 3), B.ruido(L, 13, 82, 4)
    esc = np.clip(.30 + .6 * mancha + .35 * borda, 0, 1)
    C = B.tinta(_cor3(fe["ferradura"], n), fe["ferradura_crista"], np.clip(.62 - esc, 0, .8) * 1.3)
    C = B.tinta(C, fe["ferradura_vale"], np.clip(esc - .55, 0, .7))
    R, H, Mt = .29 + .13 * esc + .03 * fino, mart + .03 * fino, np.full(n, .95, np.float32)
    frente = L[:, 1] < -.5
    cr = zona == Z["cravo"]
    ins = np.where(cr | ~frente, 99, r[:, 1])
    can = (np.exp(-((ins - 5.9) / 1.9) ** 4) * B.suave(8, 16, r[:, 0]) * B.suave(8, 16, r[:, 0].max() - r[:, 0]) * frente)      # canal dos cravos
    C = B.tinta(C, fe["ferradura_vale"], .55 * can)
    R, H = R + .10 * can, H - .75 * can
    aro = np.clip(B.suave(4.4, 1.6, ins) + .85 * B.suave(10.5, 14, ins) * (ins < 50), 0, 1) * (.75 + .25 * mancha)       # aro de fora gasto e claro
    pinca = np.exp(-((r[:, 0] / max(r[:, 0].max(), 1) - .47) / .13) ** 2) * (ins < 50) * (1 - can)
    aro = np.clip(aro + .5 * pinca, 0, 1)
    risc = B.ruido(L, .7, 83, 2, (14, 1, 1))
    C = B.tinta(C, B.tinta(_cor3(fe["ferradura_crista"], n), fe["face"], np.clip(.35 + .4 * risc, 0, 1)), aro)
    R, H = R * (1 - aro) + aro * (.20 + .03 * risc), H * (1 - .6 * aro) + .012 * risc * aro
    C = B.tinta(C, fe["forja_crista"], .75 * cr * np.clip(.6 - mancha, 0, 1))
    C = B.tinta(C, fe["ferradura_crista"], .8 * cr * (L[:, 1] < -FERRO_E - 2.0))
    # furos: na leve são pintura
    Cx, Nn, ac = _contorno()
    P = np.stack([L[:, 0], L[:, 2]], -1)
    tf = [t / 2 for t in FUROS_T] + [1 - t / 2 for t in FUROS_T[::-1]]
    ferr = np.zeros(n, np.float32)
    malha = (zona == Z["furo"]).any()
    for k, t in enumerate(tf):
        i = int(round(t * 400))
        q, nn = Cx[i] + Nn[i] * 5.9, Nn[i]
        a, b = (P - q) @ nn, (P - q) @ np.array([-nn[1], nn[0]])
        if not malha:
            dentro = frente * B.suave(3.3, 2.7, np.abs(b)) * B.suave(2.5, 2.0, np.abs(a))
            cravo = k in (CRAVADO, 5 - CRAVADO)
            C = B.tinta(C, fe["ferradura_crista"] if cravo else fe["ferradura_vale"] * .25, .9 * dentro)
            H = H + (.8 if cravo else -.8) * dentro
        if k in (1, 4):                                      # dois pontos de ferrugem, que escorrem para baixo
            dd = np.hypot(a, (L[:, 2] - q[1]) * np.where(L[:, 2] > q[1], 1.5, .62)) + 3.4 * B.ruido(L, 5, 84, 3) + 1.1 * fino
            ferr = np.maximum(ferr, frente * B.suave(4.8, 2.6, dd) * ~cr)
    esc_f = (zona == Z["fundo_furo"])
    C = B.tinta(C, fe["ferradura_vale"] * .22, .92 * esc_f + .55 * (zona == Z["furo"]))
    R = R + .3 * esc_f
    fc = B.tinta(_cor3(fe["ferrugem"], n), fe["ferrugem"] * .55, np.clip(.4 + .8 * fino, 0, 1))
    C, R, Mt, H = B.tinta(C, fc, .9 * ferr), R * (1 - ferr) + .86 * ferr, Mt * (1 - ferr), H + ferr * (.10 + .12 * fino)
    return np.clip(C, 0, 1), np.clip(R, .12, .95), Mt, H


PROPS = {"martelo": (martelo, pintor_martelo, 1024, "sec_arma"), "tenaz": (tenaz, pintor_tenaz, 1024, "sec_tenaz / sec_tenaz_b"),
         "ferradura": (ferradura, pintor_ferradura, 512, "mixamorig:Spine2")}


def pintado(nome, versao="cheia", n=None, graus=DESCANSO):
    """Prop com a pintura provisória (para avulso e folha). `graus`: só na tenaz. Devolve o objeto (a tenaz: o pai)."""
    f, pintor, lado, _ = PROPS[nome]
    n = n or (lado if versao == "cheia" else lado // 2)
    if nome == "tenaz":
        obs = f(versao)
        for i, k in enumerate(("ferro__forja", "ferro__atrito")):               # cada metade com os seus materiais e as suas imagens
            obs[1].data.materials[i] = material(k + "_b", *SUPERFICIES[k])
        for o in obs:
            B.aplicar_pintura(o, lambda c: pintor({**c, "mat": np.array([str(x).replace("_b", "") for x in c["mat"]])}), n)
        a = montar_tenaz(*obs, graus - DESCANSO)
        Ma, _ = abertura(graus)
        a.matrix_world = Ma
        return a
    ob = f(versao)
    B.aplicar_pintura(ob, pintor, n)
    return ob


if __name__ == "__main__":
    from blender_lib import preparar_cena
    if "folha" in sys.argv:
        import props_folha
        props_folha.rodar(sys.modules["__main__"], AQUI, [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    if "folga" in sys.argv:
        for v in ("cheia", "leve"):
            for q in medir_tenaz(v):
                print(v, q)
        sys.exit()
    for nome in PROPS:
        for v, arq in (("cheia", nome), ("leve", nome + "_leve")):
            preparar_cena()
            o = pintado(nome, v)
            obs = [o, *o.children]
            B.exportar(obs, AQUI / "props" / f"{arq}.glb")
            print(f"[domingos] {arq}: {[q['triangulos'] for q in obs]} triângulos, {[B.conferir(q) for q in obs]}")
