"""Props do Pero Anes (setor Props): mangual de três peças articuladas e raminho de alecrim seco. Ver props.md.

    import props
    cabo, elo, pirtigo = props.mangual("cheia")                  # ou "leve"; também props.cabo(), elo(), pirtigo()
    props.posicionar_mangual((cabo, elo, pirtigo), arm)          # sec_arma, sec_elo, sec_pirtigo
    ob = props.alecrim("cheia")

MANGUAL, referencial (metros): +Z = ao longo do cabo, para a ponta.
  cabo: origem = eixo no centro da palma DIREITA (330 mm do pé); +X = para cima, como no forcado e na pá;
  elo: origem = pivô `sec_elo`, dentro da alça do cabo (z 1182 do cabo);
  pírtigo: origem = pivô `sec_pirtigo`, dentro da alça do pírtigo (z 66 do elo); +X = face batida.
ALECRIM: origem = ponto da costura (o do meio); +Z = para a ponta do raminho, que sai do ombro; +Y = para fora do pano.

No código, `s` = mm a partir do pé do cabo. Sem metal: madeira, couro cru e desgaste.
Rodar `python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png;
`python3 props.py angulos` refaz a tabela de limites do elo e do pírtigo.
"""
import math
import pathlib
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
import props_base as B                                                       # noqa: E402
from blender_lib import carregar_design, material                            # noqa: E402

# ==========================================================================
# Medidas do design (mm)
# ==========================================================================
CABO, ORIGEM_S, CURVA = 1500.0, 330.0, 8.0
PIVO_ELO = 1182.0                            # no referencial do cabo: 12 depois da madeira
PASSO = 66.0                                 # do pivô do elo ao do pírtigo
PIRTIGO, MADEIRA_P = 720.0, 12.0             # comprimento do pau; onde a madeira dele começa
CAPUZ_C, CAPUZ_P, ALCA = 90.0, 85.0, 24.0
ELO, ELO_S = (78.0, 28.0), 7.0
LASCAS = 200.0
PEGAS_LISAS = ((230.0, 430.0), (600.0, 800.0))

PEGAS = {"parada": {"direita": 330.0, "esquerda": 700.0},
         "andar_correr": {"direita": 330.0, "esquerda": 700.0},
         "ataque_lado": {"direita": 330.0, "esquerda": 620.0},
         "ataque_alto": {"direita": 330.0, "esquerda": 700.0},
         "ataque_no_acerto": {"direita": 330.0, "esquerda": 600.0},
         "morte_bengala": {"direita": 900.0, "esquerda": 1050.0}}

ZONAS = {"cabo": 0, "cabo_ponta": 1, "capuz": 2, "capuz_beira": 3, "alca": 4, "alca_dentro": 5, "alca_lado": 6, "amarra": 7, "no": 8, "elo": 9,
         "elo_costura": 10, "ponto": 11, "pirtigo": 12, "pirtigo_ponta": 13, "lasca": 14, "talo": 15, "agulha": 16, "talho": 17, "linha": 18}
SUPERFICIES = {"madeira": ("#A98457", 0.76, 0.0), "madeira__pirtigo": ("#7A5A38", 0.58, 0.0), "couro__cru": ("#8A6A46", 0.72, 0.0),
               "alecrim": ("#7F7A5B", 0.85, 0.0)}


def _mats(m, *chaves):
    m = m or {}
    return {k: m.get(k) or material(k, *SUPERFICIES[k]) for k in chaves}


def _confere_versao(v):
    if v not in ("cheia", "leve"):
        raise ValueError(f"versao = {v!r}: use 'cheia' ou 'leve'")


# ==========================================================================
# Eixo, pegas e pose
# ==========================================================================

def _eixo(s):
    t = min(max(s / CABO, 0.0), 1.0)
    return 1.4 * math.sin(2 * math.pi * t), CURVA * math.sin(math.pi * t ** 1.12)


def ponto(s, y=0.0, x=0.0):
    """(s, y, x) -> mm no referencial do cabo. `y` e `x` contam do eixo curvo; a origem fica sobre ele em s 330.
    A ponta (s 1500) volta à reta do pivô: a curva morre nos 150 finais."""
    (ax, ay), (ox, oy) = _eixo(s), _eixo(ORIGEM_S)
    k = float(B.suave(1250, 1500, s))                        # leva o eixo da ponta para cima de (0, 0), onde está `sec_elo`
    return (x + (ax - ox) * (1 - k), y + (ay - oy) * (1 - k), s - ORIGEM_S)


def pega(pose, mao):
    """Centro da palma (m) no referencial do cabo, sobre o eixo real."""
    return Vector(ponto(PEGAS[pose][mao])) / 1000


PEGAS_LOCAL = {p: {k: tuple(pega(p, k)) for k in v} for p, v in PEGAS.items()}


def matriz_na_pose(direita_mm=(-250, -190, 850), esquerda_mm=(-65, -505, 906), pose="parada", giro=0.0):
    """Cabo -> mundo com as duas palmas nos alvos e +X para cima. `giro` = graus em volta do cabo."""
    a, b = Vector(direita_mm) / 1000, Vector(esquerda_mm) / 1000
    pa, pb = pega(pose, "direita"), pega(pose, "esquerda")
    z = (b - a).normalized()
    x = Vector((0, 0, 1))
    x = (x - x.dot(z) * z).normalized()
    R = Matrix.Rotation(math.radians(giro), 3, z) @ Matrix((x, z.cross(x), z)).transposed()
    R = R @ (pb - pa).normalized().rotation_difference(Vector((0, 0, 1))).to_matrix()
    mt = R.to_4x4()
    mt.translation = a - R @ pa
    return mt


def elos(dobra_elo=0.0, dobra_pirtigo=0.0, rumo=0.0, torcao=0.0, rumo_pirtigo=None):
    """(elo no cabo, pírtigo no elo): as matrizes locais dos dois ossos. Graus; `rumo` = para que lado dobra
    (0 = +X do cabo); `torcao` = giro do pírtigo no próprio eixo."""
    def vira(g, r):
        r = math.radians(r)
        return Matrix.Rotation(math.radians(g), 4, Vector((-math.sin(r), math.cos(r), 0)))
    E = Matrix.Translation((0, 0, PIVO_ELO / 1000)) @ vira(dobra_elo, rumo)
    P = Matrix.Translation((0, 0, PASSO / 1000)) @ vira(dobra_pirtigo, rumo if rumo_pirtigo is None else rumo_pirtigo) @ Matrix.Rotation(math.radians(torcao), 4, "Z")
    return E, P


def posicionar_mangual(pecas, arm, mt=None):
    """Prende as três, em linha, no descanso. `mt` = cabo -> mundo (padrão: o osso `sec_arma`)."""
    mt = mt or arm.matrix_world @ arm.data.bones["sec_arma"].matrix_local
    E, P = elos()
    for ob, osso, M_ in zip(pecas, ("sec_arma", "sec_elo", "sec_pirtigo"), (mt, mt @ E, mt @ E @ P)):
        B.prender_no_osso(ob, arm, osso, M_)
    return pecas


def montar_mangual(pecas, dobra_elo=0.0, dobra_pirtigo=0.0, **k):
    """Para avulso e folha: pírtigo filho do elo, elo filho do cabo, cada um no seu pivô."""
    c, e, p = pecas
    E, P = elos(dobra_elo, dobra_pirtigo, **k)
    e.parent, p.parent = c, e
    e.matrix_local, p.matrix_local = E, P
    return pecas


# ==========================================================================
# Capuz de couro cru: um só pedaço vestido na ponta da madeira, com a alça em cima
# ==========================================================================

def _aro(raio, s, lados, amassa=.0, fase=0.0, chato=0.0):
    out = []
    for k in range(lados):
        a = 2 * math.pi * k / lados
        r = raio * (1 + amassa * math.sin(3 * a + fase) + amassa * .7 * math.sin(2 * a - fase * 1.7))
        x = r * math.cos(a)
        if chato:
            x = min(x, raio * (1 - chato))
        out.append((x, r * math.sin(a), s))
    return out


def _capuz(M, cheia, raio, comp, base, sinal, plano, leva, fase):
    """
    Capuz na ponta `base` (z da madeira) de um pau de raio `raio`; `sinal` = +1 se a alça aponta para +Z.
    `plano` = "x" ou "y": eixo que atravessa o olho da alça (o elo passa por ele). `leva`(p) -> referencial do prop.
    As duas madeiras têm as alças cruzadas a 90°, como num elo de corrente: cada uma dobra para o seu lado.
    """
    K = "couro__cru"
    lados = 12 if cheia else 7
    z = lambda d: base - sinal * d                                            # noqa: E731  d = mm da ponta da madeira para trás
    e = 2.6                                                                    # couro cru grosso
    P = lambda r, d, am=.02: [leva(p) for p in _aro(r, z(d), lados, am, fase + d * .05)]      # noqa: E731
    ranhura = comp * .62
    if cheia:
        beira = [leva((p[0], p[1], p[2] - sinal * (2.6 * math.sin(2 * math.atan2(p[1], p[0]) + fase) + 1.6 * math.sin(5 * math.atan2(p[1], p[0])))))
                 for p in _aro(raio + e * .9, z(comp), lados, .03, fase)]
        A = [P(raio - .6, comp - 1.5), beira, P(raio + e, comp - 9), P(raio + e + .5, ranhura + 9), P(raio + .9, ranhura + 3.5), P(raio + .9, ranhura - 3.5),
             P(raio + e + .4, ranhura - 9), P(raio + e, 14), P(raio + e - .4, 3), P(raio - 1.2, -2.2), P(raio * .55, -3.6)]
        zona = lambda i, j: "capuz_beira" if i == 0 else "capuz"              # noqa: E731
        comp_ = [0, 3.5, 12, comp - ranhura - 6, comp - ranhura, comp - ranhura + 7, comp - ranhura + 13, comp - 11, comp, comp + 6, comp + 14]
    else:
        A = [P(raio + 1.2, comp), P(raio + e, 3), P(raio * .6, -3.2)]
        zona, comp_ = "capuz", [0, comp - 3, comp + 12]
    B.loft(M, "capuz", A, zona, "capuz", "capuz", K, comp=comp_, de=lados // 2)
    B.tampa(M, "capuz", A[-1], "capuz", "capuz", "capuz_t", K, (1, 0, 0), (0, 1, 0))

    # alça: tira de 3 a 4 de grosso que sai do topo, faz o olho de 24 e volta a entrar no capuz
    gros, larg = 4.2, 15.0                                   # duas pernas, costuradas uma na outra junto ao topo
    w = Vector((1, 0, 0)) if plano == "x" else Vector((0, 1, 0))              # através do olho
    v = Vector((0, 1, 0)) if plano == "x" else Vector((1, 0, 0))              # para os lados do olho
    # o pivô fica 12 acima da madeira; o arco assenta o elo lá: vão por dentro de 24 (z) por 15 (v)
    alto = 12 + ELO_S / 2 + .3                               # face de dentro do arco
    if cheia:
        cam = [(-8.4, -3.5, 1.15), (-9.6, 2, 1.0), (-10.0, 8, .95), (-8.6, alto - 3.2, .95), (-5.0, alto + .8, .98), (0, alto + 2.2, 1.0), (5.0, alto + .8, .98),
               (8.6, alto - 3.2, .95), (10.0, 8, .95), (9.6, 2, 1.0), (8.4, -3.5, 1.15)]
    else:
        cam = [(-9.6, -2, 1), (-9.4, alto - 3, 1), (0, alto + 2.2, 1), (9.4, alto - 3, 1), (9.6, -2, 1)]
    pts = [Vector((0, 0, base)) + v * a + Vector((0, 0, sinal * h)) for a, h, _ in cam]
    A = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        n = t.cross(w).normalized()                          # para fora do olho
        if n.dot(p - Vector((0, 0, base + sinal * 6))) < 0:
            n = -n
        lw = larg / 2 * cam[i][2]
        g = gros / 2
        # secção de tira: seis lados na cheia (quinas gastas), quatro na leve
        sec = [(-lw, -g * .5), (-lw * .86, -g), (lw * .86, -g), (lw, -g * .5), (lw, g * .45), (lw * .84, g), (-lw * .84, g), (-lw, g * .45)] if cheia else [(-lw, -g), (lw, -g), (lw, g), (-lw, g)]
        A.append([leva(tuple(p + w * a + n * b)) for a, b in sec])
    ns = len(A[0])
    zn = (lambda i, j: {0: "alca_lado", 1: "alca_dentro", 2: "alca_lado", 3: "alca_lado", 4: "alca_lado", 5: "alca", 6: "alca_lado", 7: "alca_lado"}[j]) if cheia else \
        (lambda i, j: ("alca_dentro", "alca_lado", "alca", "alca_lado")[j])
    B.loft(M, "alca", A, zn, "alca" if cheia else (lambda i, j: f"alca{j}"), "alca", K, de=1 if cheia else 0)
    del ns
    if not cheia:
        return
    # amarra: duas voltas de tira fina na ranhura e o nó
    for q, dd in ((0, -2.0), (1, 2.0)):
        C = []
        for k in range(9):
            a = 2 * math.pi * k / 9 + fase
            r = raio + 2.6 + (.5 if (k + q) % 3 == 0 else 0)
            C.append(leva((r * math.cos(a), r * math.sin(a), z(ranhura + dd + .8 * math.sin(a * 1 + q * 2)))))
        A = _aneis_fechados(C, 1.75, 4)
        B.loft(M, f"amarra{q}", A, "amarra", "amarra", f"amarra{q}", K)
    a = fase + .5
    c = Vector(((raio + 4.0) * math.cos(a), (raio + 4.0) * math.sin(a), z(ranhura)))
    f, t, up = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)), Vector((0, 0, 1))
    A = [[leva(tuple(c + t * x + (f * math.cos(b) * .8 + up * math.sin(b) * 1.25) * r)) for b in (2 * math.pi * k / 5 for k in range(5))]
         for x, r in ((-4.2, 1.7), (0, 3.4), (4.2, 1.7))]
    B.loft(M, "no", A, "no", "no", "no", K)
    B.tampa(M, "no", A[0], "no", "no", "no_a", K, f, up)
    B.tampa(M, "no", A[-1], "no", "no", "no_b", K, f, up)
    for i, (s_, cai) in enumerate(((1, 19), (-1, 13))):      # as duas pontas da amarra, coladas ao couro
        p0 = c + t * s_ * 3.4
        g = lambda da, d, r: Vector((r * math.cos(a + da), r * math.sin(a + da), z(d)))        # noqa: E731
        q = [p0, g(s_ * .42, ranhura + 5, raio + 4.4), g(s_ * (.50 + .1 * i), ranhura + cai * .92, raio + 3.9)]
        A = B.tubo_no_caminho([tuple(x) for x in q], [1.3, 1.5, 1.7], 3)
        B.loft(M, f"rabo{i}", [[leva(p) for p in r] for r in A], "amarra", "amarra", f"rabo{i}", K)


def _aneis_fechados(C, raio, lados, chato=1.0, torce=0.0, larg_em=None):
    """Tubo por um caminho fechado: o último anel é o primeiro. `torce` = graus de torção na volta toda (múltiplo de 360/lados)."""
    n = len(C)
    C = [Vector(p) for p in C]
    cen = sum(C, Vector()) / n
    out = []
    for i in range(n + 1):
        p, t = C[i % n], (C[(i + 1) % n] - C[(i - 1) % n]).normalized()
        u = (Vector(larg_em) if larg_em is not None else (p - cen))
        u = (u - u.dot(t) * t).normalized()
        w = t.cross(u)
        g = math.radians(torce) * i / n
        anel = []
        for k in range(lados):
            a = 2 * math.pi * (k + .5) / lados + g
            r = raio[i % n] if hasattr(raio, "__len__") else raio
            anel.append(tuple(p + u * (math.cos(a) * r) + w * (math.sin(a) * r * chato)))
        out.append(anel)
    return out


# ==========================================================================
# As três peças
# ==========================================================================
#          s, raio (x), raio (y)
_SECOES = [(0, 11.5, 11.8), (3, 15.2, 15.6), (10, 17.0, 17.4), (28, 16.6, 17.0), (90, 16.0, 16.3), (230, 15.7, 16.0), (330, 15.6, 16.0), (430, 15.8, 16.1),
           (600, 15.8, 16.1), (700, 15.5, 15.9), (800, 15.8, 16.0), (980, 15.6, 15.8), (1160, 15.3, 15.6), (1320, 15.1, 15.3), (1418, 15.0, 15.0)]


def cabo(versao="cheia", m=None):
    """O cabo com o capuz e a alça: `madeira` e `couro__cru`. `rel` = (perímetro, comprimento)."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    M = B.Malha()
    S = _SECOES if cheia else [_SECOES[i] for i in (1, 4, 7, 9, 11, 14)]
    lados = 12 if cheia else 7
    R = []
    for s, rx, ry in S:
        an = []
        for k in range(lados):
            a = 2 * math.pi * k / lados
            r = 1 + (.022 * math.sin(2 * a + s * .012) + .013 * math.sin(3 * a - s * .016)) * (20 < s < 1400)
            an.append(ponto(s, r * ry * math.sin(a), r * rx * math.cos(a)))
        R.append(an)
    cortes = (260, 560, 860, 1160)
    sm = lambda i: (S[i][0] + S[i + 1][0]) / 2                               # noqa: E731
    B.loft(M, "cabo", R, "cabo", "cabo", lambda i, j: f"cabo{sum(sm(i) > c for c in cortes)}", "madeira", comp=[s[0] for s in S], de=lados // 2)
    B.tampa(M, "cabo", R[0], "cabo_ponta", "cabo" if cheia else "pe", "pe", "madeira", (1, 0, 0), (0, 1, 0))
    _capuz(M, cheia, 15.0, CAPUZ_C, CABO - ORIGEM_S, 1, "x", lambda p: p, .7)
    return B.montar(M, "cabo", _mats(m, "madeira", "couro__cru"), ZONAS)


def _caminho_elo(n_lado, n_arco):
    """Volta do elo no referencial dele: alongado em Z, no plano XZ, entre as duas alças. Meia largura em x, um pouco torta."""
    a, b = (ELO[0] - ELO_S) / 2, (ELO[1] - ELO_S) / 2        # eixo da tira
    out = []
    m = n_arco
    for sinal in (1, -1):
        for i in range(m + 1):
            t = math.pi * i / m
            out.append((sinal * b * math.cos(t), 0, sinal * (a - b + b * math.sin(t))))
        for i in range(1, n_lado):
            t = i / n_lado
            out.append((-sinal * (b - 1.1 * math.sin(math.pi * t)), .9 * sinal * math.sin(math.pi * t), sinal * (a - b) * (1 - 2 * t)))
    return [(x, y, z + PASSO / 2) for x, y, z in out]


def elo(versao="cheia", m=None):
    """
    O anel de couro cru torcido, 78 × 28 por fora, tira de 7, com a emenda costurada num dos lados.
    Fica no plano XZ do elo: passa pelo olho da alça do cabo (aberto em X) e pelo do pírtigo.
    """
    _confere_versao(versao)
    cheia = versao == "cheia"
    K = "couro__cru"
    M = B.Malha()
    C = _caminho_elo(4, 6) if cheia else _caminho_elo(1, 3)
    lados = 6 if cheia else 4
    n = len(C)
    if cheia:                                                # mais grosso na emenda (lado -X), mais fino onde roça nas alças
        raio = [ELO_S / 2 * (1 + .16 * math.exp(-((z - PASSO / 2) / 15) ** 2) * (x < 0) - .07 * (abs(z - PASSO / 2) > 29)) for x, y, z in C]
    else:
        raio = ELO_S / 2 * 1.08
    A = _aneis_fechados(C, raio, lados, torce=0, larg_em=(0, 1, 0))
    B.loft(M, "elo", A, "elo", "elo", lambda i, j: f"elo{i * 2 // n}", K)
    if cheia:                                                # quatro pontos de tira fina a fechar a emenda
        for i, z in enumerate((-13.5, -5, 4, 12.5)):
            c = Vector((-(ELO[1] - ELO_S) / 2 + 1.0, 0, PASSO / 2 + z))
            tomba = math.radians(24 + 7 * math.sin(i * 2.1))
            volta = []
            for k in range(6):
                a = 2 * math.pi * k / 6
                q = Vector((math.cos(a) * 4.35, math.sin(a) * 4.35, 0))
                q.z = q.y * math.tan(tomba)
                volta.append(tuple(c + q))
            B.loft(M, f"ponto{i}", _aneis_fechados(volta, 1.0, 3), "ponto", "ponto", f"ponto{i}", K)
    return B.montar(M, "elo", _mats(m, K), ZONAS)


#           z a partir da madeira, raio, quanto da face batida é chato
_SEC_P = [(0, 20.0, 0), (84, 20.9, 0), (150, 21.4, .02), (290, 22.8, .05), (400, 23.7, .08), (480, 24.0, .11), (560, 23.6, .13), (640, 22.7, .13), (690, 22.1, .12),
          (711, 20.6, .11), (720, 15.6, .10)]


def _anel_pirtigo(z, r, chato, lados):
    out = []
    for k in range(lados):
        a = 2 * math.pi * k / lados
        q = r * (1 + (.020 * math.sin(2 * a + z * .013) + .016 * math.sin(3 * a - z * .02 + 1) + .008 * math.sin(5 * a + z * .05)) * (z > 90))
        x = q * math.cos(a)
        if chato:
            lim = r * (1 - chato)
            x = lim + (x - lim) * .25 if x > lim else x      # a face que bate gastou: quase plana, quina macia
        out.append((x + 1.8 * math.sin(math.pi * z / 720), q * math.sin(a), z + MADEIRA_P))
    return out


# lascas: (z do pé, comprimento, graus em volta, largura, quanto levanta)
_LASCAS = ((566, 74, 24, 9.0, 3.2), (612, 66, -38, 7.5, 2.4), (650, 58, 74, 8.5, 4.0), (598, 88, 142, 8.0, 2.8), (644, 62, -100, 7.0, 3.4))


def pirtigo(versao="cheia", m=None):
    """O pau que bate: azinho de 720, mais grosso a dois terços, com o capuz e a alça. `madeira__pirtigo` e `couro__cru`."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    K = "madeira__pirtigo"
    M = B.Malha()
    lados = 12 if cheia else 7
    S = _SEC_P if cheia else [_SEC_P[i] for i in (1, 5, 8, 10)]
    if cheia:
        S = S[1:]                                            # a madeira debaixo do capuz não aparece
    R = [_anel_pirtigo(*s, lados) for s in S]
    sm = lambda i: (S[i][0] + S[i + 1][0]) / 2                               # noqa: E731
    B.loft(M, "pau", R, "pirtigo", "pirtigo", lambda i, j: f"pau{sum(sm(i) > c for c in (345, 600))}", K, comp=[s[0] for s in S], de=lados // 2)
    B.tampa(M, "pau", R[-1], "pirtigo_ponta", "topo", "topo", K, (1, 0, 0), (0, 1, 0))
    if cheia:
        for i, (z, comp, g, larg, sobe) in enumerate(_LASCAS):
            _lasca(M, i, z, comp, g, larg, sobe)
    _capuz(M, cheia, 20.6, CAPUZ_P, MADEIRA_P, -1, "y" if ALCAS_CRUZADAS else "x", lambda p: p, 2.3)
    return B.montar(M, "pirtigo", _mats(m, K, "couro__cru"), ZONAS)


ALCAS_CRUZADAS = False


def _lasca(M, i, z, comp, g, larg, sobe):
    """Lasca presa por um lado: nasce na pele, levanta para a ponta do pau e acaba em bico."""
    a = math.radians(g)

    def pele(zz, da, alt):
        r = B.interp(zz, [s[0] for s in _SEC_P], [s[1] for s in _SEC_P])
        ch = B.interp(zz, [s[0] for s in _SEC_P], [s[2] for s in _SEC_P])
        b = a + da / r
        x = r * math.cos(b)
        lim = r * (1 - ch)
        x = lim + (x - lim) * .25 if x > lim else x
        return (x + alt * math.cos(b) + 1.8 * math.sin(math.pi * zz / 720), r * math.sin(b) + alt * math.sin(b), zz + MADEIRA_P)
    h = larg / 2
    A = [pele(z, -h * .8, -.5), pele(z, h * .8, -.5)]
    C = [pele(z + comp * .55, -h, 1.0 + sobe * .25), pele(z + comp * .55, h * .9, .8 + sobe * .25)]
    P = pele(z + comp, h * .35, sobe)
    L = [pele(z + comp * .55, -h * 1.05, -.6), pele(z + comp * .55, h, -.6)]
    K, p = "madeira__pirtigo", f"lasca{i}"
    uv = lambda q, u, w: (q, (u, w))                                          # noqa: E731
    a0, a1, c0, c1, t = uv(A[0], -h * .8, 0), uv(A[1], h * .8, 0), uv(C[0], -h, comp * .55), uv(C[1], h * .9, comp * .55), uv(P, h * .35, comp)
    M.fixas.add(p)
    for f, gr in (((a0, a1, c1, c0), "c"), ((c0, c1, t), "c")):
        M.f(p, [q for q, _ in f], [w for _, w in f], "lasca", p + gr, p, K)
    for f in ((A[0], C[0], L[0]), (C[0], P, L[0]), (A[1], L[1], C[1]), (C[1], L[1], P), (L[0], P, L[1])):
        o = Vector(f[0])
        e = (Vector(f[1]) - o).normalized()
        n = e.cross(Vector(f[2]) - o).cross(e).normalized()
        M.f(p, f, [((Vector(q) - o).dot(e), (Vector(q) - o).dot(n)) for q in f], "lasca", p + "b" + str(f[0])[:9] + str(f[2])[:9], p + "b" + str(f[0])[:9] + str(f[2])[:9], K, dens=.6)


def mangual(versao="cheia", m=None):
    """(cabo, elo, pírtigo): três objetos, cada um no seu pivô."""
    return cabo(versao, m), elo(versao, m), pirtigo(versao, m)


# ==========================================================================
# Alecrim
# ==========================================================================
_TALO = [(0.0, 1.2, -42), (1.0, 1.6, -26), (-.6, 2.0, -6), (.8, 3.0, 14), (3.0, 5.0, 32), (6.0, 7.6, 47)]


def alecrim(versao="cheia", m=None):
    """
    Raminho seco de 90 com agulhas enroladas; preso por dois pontos de linha crua (mapa do mesmo material).
    Assenta em y = 0 (o pano) e a ponta levanta. `rel` = (através, ao longo) da agulha.
    """
    _confere_versao(versao)
    cheia = versao == "cheia"
    K = "alecrim"
    M = B.Malha()
    rng = np.random.default_rng(5)
    T = [Vector(p) for p in _TALO]
    comp = B.acumulado([tuple(p) for p in T])
    no_talo = lambda t: Vector([float(np.interp(t * comp[-1], comp, [p[i] for p in T])) for i in range(3)])        # noqa: E731
    if cheia:
        A = B.tubo_no_caminho([tuple(p) for p in T], [1.15, 1.05, 1.0, .9, .75, .5], 4)
        B.loft(M, "talo", A, "talo", "talo", "talo", K)
        B.tampa(M, "talo", A[0], "talho", "talho", "talho", K, (1, 0, 0), (0, 1, 0))
        # agulhas aos pares, mais curtas na ponta; umas caíram
        n = 0
        for i in range(32):
            t = .12 + .86 * i / 31
            if i in (4, 9, 10, 17, 26):
                continue
            a = i * 2.4 + rng.uniform(-.4, .4)
            L = (17 - 7.5 * t + rng.uniform(-2, 2)) * (.72 if i > 28 else 1)
            _agulha(M, n, no_talo(t), (no_talo(min(t + .05, 1)) - no_talo(t - .05)).normalized(), a, L, rng.uniform(.75, 1.1), rng)
            n += 1
        for i, t in enumerate((.30, .56)):                   # os dois pontos de linha, por cima do talo até ao pano
            c = no_talo(t)
            w = [(c.x - 3.4, -.6, c.z - 1), (c.x - .4, c.y + 1.7, c.z + .3), (c.x + 3.2, -.6, c.z + 1.2)]
            B.loft(M, f"linha{i}", B.tubo_no_caminho(w, .65, 3), "linha", "linha", f"linha{i}", K)
    else:
        A = B.tubo_no_caminho([tuple(T[i]) for i in (0, 3, 5)], [1.7, 1.5, 1.0], 3)
        B.loft(M, "talo", A, "talo", "talo", "talo", K)
        for i in range(5):                                   # cinco tufos: losangos dobrados
            t = .16 + .20 * i
            p, d = no_talo(t), (no_talo(min(t + .05, 1)) - no_talo(t - .05)).normalized()
            s = (-1) ** i
            lado = Vector((s, .35, 0)).normalized()
            L = 17 - 2 * i
            q = [p - d * 3, p + d * 8 + lado * 3.4 + Vector((0, 2.6, 0)), p + d * L + lado * L * .62 + Vector((0, 1.5, 0)), p + d * 2 + lado * 8 + Vector((0, -.8, 0))]
            q2 = [p - d * 3, p + d * 8 - lado * 3.4 + Vector((0, 2.6, 0)), p + d * L - lado * L * .5 + Vector((0, 1.2, 0)), p + d * 1 - lado * 7 + Vector((0, -.8, 0))]
            for k, r in enumerate((q, q2)):
                _dupla(M, f"tufo{i}{k}", r, L, 9)
    return B.montar(M, "alecrim", _mats(m, K), ZONAS)


def _dupla(M, parte, q, L, w):
    """Losango com as duas faces (frente e verso), cada uma com o seu lugar no UV."""
    uv = [(0, 0), (w / 2, L * .45), (0, L), (-w / 2, L * .45)]
    for lado, (r, u) in enumerate(((q, uv), (q[::-1], uv[::-1]))):
        M.fixas.add(f"{parte}{lado}")
        M.f(f"{parte}{lado}", [tuple(p) for p in r], u, "agulha", f"{parte}{lado}", f"{parte}{lado}", "alecrim", u)


def _agulha(M, i, p, d, a, L, e, rng):
    """Agulha seca, dobrada e enrolada para baixo: três faces na base que fecham em bico."""
    x = d.cross(Vector((0, 1, 0))).normalized()
    y = x.cross(d).normalized()
    y = y if y.y > 0 else -y
    lado = x * math.cos(a) + y * abs(math.sin(a)) * .75 + Vector((0, .18, 0))
    lado.normalize()
    b = (d * .80 + lado * .75).normalized()
    f = (d * .45 + lado * 1.0 + Vector((0, -.10, 0)) + x * rng.uniform(-.25, .25)).normalized()
    n = b.cross(d).normalized()
    cima = n.cross(b).normalized()
    q0 = [p + n * e * .5, p - n * e * .5]
    m = p + b * L * .5
    q1 = [m + n * e * .95 - cima * .35, m + cima * .55, m - n * e * .95 - cima * .35]
    t = m + f * L * .52
    parte = f"ag{i}"
    F = [((q0[0], q1[0], q1[1]), "c", ((-.5 * e, 0), (-e, L * .5), (0, L * .5))), ((q0[0], q1[1], q0[1]), "c", ((-.5 * e, 0), (0, L * .5), (.5 * e, 0))),
         ((q0[1], q1[1], q1[2]), "c", ((.5 * e, 0), (0, L * .5), (e, L * .5))), ((q1[0], t, q1[1]), "c", ((-e, L * .5), (0, L), (0, L * .5))),
         ((q1[1], t, q1[2]), "c", ((0, L * .5), (0, L), (e, L * .5))), ((q1[0], q1[2], t), "b", ((-e, 0), (e, 0), (0, L * .5))),
         ((q0[0], q0[1], q1[2], q1[0]), "b", ((-.5 * e, -L * .5), (.5 * e, -L * .5), (e, 0), (-e, 0)))]
    for f_, g, u in F:
        M.f(parte, [tuple(v) for v in f_], u, "agulha", parte + g, parte + g, "alecrim", [(a_, b_ + (L * .5 if g == "b" else 0)) for a_, b_ in u])


# ==========================================================================
# Ângulos: até onde o elo e o pírtigo dobram sem furar couro nem madeira
# ==========================================================================

def _arvore(ob, zonas=None):
    me = ob.data
    z = me.attributes["zona"].data
    ok = None if zonas is None else {ZONAS[k] for k in zonas}
    me.calc_loop_triangles()
    return [tuple(v.co) for v in me.vertices], [tuple(t.vertices) for t in me.loop_triangles if ok is None or z[t.polygon_index].value in ok]


def _mundo(A, M_):
    return BVHTree.FromPolygons([M_ @ Vector(v) for v in A[0]], A[1], epsilon=0.0)


def _fundo(T, V, M_):
    """Quanto (mm) os vértices `V` (levados por M_) entram na malha fechada `T`."""
    pior = 0.0
    for v in V:
        p = M_ @ Vector(v)
        q, n, _, d = T.find_nearest(p)
        if q is not None and (p - q).dot(n) < 0:
            pior = max(pior, d * 1000)
    return pior


def _denso(ob, zonas):
    """Pontos da superfície (vértices, meios e centros) das zonas pedidas."""
    V, F = _arvore(ob, zonas)
    V = [Vector(v) for v in V]
    out = []
    for a, b, c in F:
        a, b, c = V[a], V[b], V[c]
        out += [a, b, c, (a + b) / 2, (b + c) / 2, (c + a) / 2, (a + b + c) / 3]
    return [tuple(p) for p in {tuple(round(x, 6) for x in p) for p in out}]


if __name__ == "__main__":
    pass
