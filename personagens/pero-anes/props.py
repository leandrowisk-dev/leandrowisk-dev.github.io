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
ELO_LARG, ELO_S = 28.0, 7.0                  # o comprimento sai de PASSO + 2 × MEIO_VAO + a tira: 79
ALCA_R = 2.6                                 # meia grossura da tira da alça
MEIO_VAO = 3.2                               # do pivô ao centro da tira da alça (de um lado) e ao da tira do elo (do outro)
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


def _dobra(g, r):
    r = math.radians(r)
    return Matrix.Rotation(math.radians(g), 4, Vector((-math.sin(r), math.cos(r), 0)))


def _em(p, R):
    return Matrix.Translation(p) @ R @ Matrix.Translation(-p)


def escorrega_elo(R):
    """Deslocamento (m) de `sec_elo` para um giro `R` (3×3 ou 4×4, no referencial do cabo): as duas tiras rolam uma na
    outra em vez de se furarem. No máximo 6,3 mm."""
    A, T = Vector((0, 0, MEIO_VAO / 1000)), Vector((0, 0, -MEIO_VAO / 1000))
    b, a = math.atan2(R[0][2], R[2][2]), math.asin(max(-1, min(1, -R[1][2])))
    return (_em(A, Matrix.Rotation(b, 4, "Y")) @ _em(T, Matrix.Rotation(a, 4, "X"))).translation


def escorrega_pirtigo(R):
    """O mesmo para `sec_pirtigo`, com `R` no referencial do elo."""
    A, T = Vector((0, 0, -MEIO_VAO / 1000)), Vector((0, 0, MEIO_VAO / 1000))
    b, a = math.asin(max(-1, min(1, R[0][2]))), math.atan2(-R[1][2], R[2][2])
    return (_em(T, Matrix.Rotation(a, 4, "X")) @ _em(A, Matrix.Rotation(b, 4, "Y"))).translation


def elos(dobra_elo=0.0, dobra_pirtigo=0.0, rumo=0.0, torcao=0.0, rumo_pirtigo=None, escorrega=True):
    """(elo no cabo, pírtigo no elo): as matrizes locais dos dois ossos. Graus; `rumo` = para que lado dobra
    (0 = +X do cabo); `torcao` = giro do pírtigo no próprio eixo. `escorrega=False`: só giro, sem deslocar o osso."""
    E = _dobra(dobra_elo, rumo)
    P = _dobra(dobra_pirtigo, rumo if rumo_pirtigo is None else rumo_pirtigo) @ Matrix.Rotation(math.radians(torcao), 4, "Z")
    de, dp = (escorrega_elo(E), escorrega_pirtigo(P)) if escorrega else (Vector(), Vector())
    return Matrix.Translation(Vector((0, 0, PIVO_ELO / 1000)) + de) @ E, Matrix.Translation(Vector((0, 0, PASSO / 1000)) + dp) @ P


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


def _capuz(M, cheia, raio, comp, base, sinal, fase):
    """
    Capuz na ponta `base` (z da madeira) de um pau de raio `raio`; `sinal` = +1 se a alça aponta para +Z.
    A alça é um arco no plano YZ: o elo atravessa o olho dela em X. O pivô do osso fica 12 acima da madeira,
    entre a tira da alça e a do elo.
    """
    K = "couro__cru"
    lados = 10 if cheia else 8
    z = lambda d: base - sinal * d                                            # noqa: E731  d = mm da ponta da madeira para trás
    e = 2.6                                                                    # couro cru grosso
    P = lambda r, d, am=.02: _aro(r, z(d), lados, am, fase + d * .05)      # noqa: E731
    ranhura = comp * .62
    if cheia:
        beira = [(p[0], p[1], p[2] - sinal * (2.6 * math.sin(2 * math.atan2(p[1], p[0]) + fase) + 1.6 * math.sin(5 * math.atan2(p[1], p[0]))))
                 for p in _aro(raio + e * .9, z(comp), lados, .03, fase)]
        A = [P(raio - .6, comp - 1.5), beira, P(raio + e + .4, ranhura + 9), P(raio + .9, ranhura + 3.0), P(raio + .9, ranhura - 3.0),
             P(raio + e + .4, ranhura - 9), P(raio + e - .1, 3.5), P(raio - 1.0, -2.2), P(raio * .55, -3.6)]
        zona = lambda i, j: "capuz_beira" if i == 0 else "capuz"              # noqa: E731
        comp_ = [0, 3.5, comp - ranhura - 6, comp - ranhura, comp - ranhura + 6, comp - ranhura + 12, comp, comp + 6, comp + 14]
    else:
        A = [P(raio + 1.2, comp), P(raio + e, 3), P(raio * .6, -3.2)]
        zona, comp_ = "capuz", [0, comp - 3, comp + 12]
    B.loft(M, "capuz", A, zona, "capuz", "capuz", K, comp=comp_, de=lados // 2)
    B.tampa(M, "capuz", A[-1], "capuz", "capuz", "capuz_t", K, (1, 0, 0), (0, 1, 0))

    # alça: tira enrolada que sai do topo, faz o arco por onde passa o elo e volta a entrar no capuz
    w, v = Vector((1, 0, 0)), Vector((0, 1, 0))              # através do olho; para os lados do arco
    alto = MADEIRA_P + MEIO_VAO                              # eixo da tira no alto do arco
    if cheia:                                                # (y, altura, meia largura em x): larga na raiz, fina onde o elo roça
        cam = [(-8.4, -3.5, 6.4), (-8.6, 2.4, 5.6), (-7.7, alto - 5.4, 2.8), (-4.3, alto - .9, 2.6), (0, alto + .1, 2.6), (4.3, alto - .9, 2.6),
               (7.7, alto - 5.4, 2.8), (8.6, 2.4, 5.6), (8.4, -3.5, 6.4)]
    else:
        cam = [(-8.6, -2, 5), (-8.0, alto - 6, 3), (0, alto + .6, 2.9), (8.0, alto - 6, 3), (8.6, -2, 5)]
    pts = [Vector((0, 0, base)) + v * a + Vector((0, 0, sinal * h)) for a, h, _ in cam]
    A = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        n = t.cross(w).normalized()                          # para fora do olho
        if n.dot(p - Vector((0, 0, base + sinal * 6))) < 0:
            n = -n
        lw, g = cam[i][2], ALCA_R
        # secção: cinco lados na cheia (tira enrolada, quinas gastas), quatro na leve
        sec = [(-lw * .62, -g), (lw * .62, -g), (lw, .1), (0, g * 1.05), (-lw, .1)] if cheia else [(-lw, -g), (lw, -g), (lw, g), (-lw, g)]
        A.append([tuple(p + w * a + n * b) for a, b in sec])
    zn = lambda i, j: "alca_dentro" if j == 0 else "alca"                     # noqa: E731
    B.loft(M, "alca", A, zn, "alca", "alca", K, de=3 if cheia else 2)
    if not cheia:
        return
    # amarra: duas voltas de tira fina na ranhura e o nó
    for q, dd in ((0, -2.0), (1, 2.0)):
        C = []
        for k in range(8):
            a = 2 * math.pi * k / 8 + fase
            r = raio + 2.6 + (.5 if (k + q) % 3 == 0 else 0)
            C.append((r * math.cos(a), r * math.sin(a), z(ranhura + dd + .8 * math.sin(a * 1 + q * 2))))
        A = _aneis_fechados(C, 2.0, 3)
        B.loft(M, f"amarra{q}", A, "amarra", "amarra", f"amarra{q}", K)
    a = fase + .5
    c = Vector(((raio + 4.0) * math.cos(a), (raio + 4.0) * math.sin(a), z(ranhura)))
    f, t, up = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)), Vector((0, 0, 1))
    A = [[tuple(c + t * x + (f * math.cos(b) * .8 + up * math.sin(b) * 1.25) * r) for b in (2 * math.pi * k / 5 for k in range(5))]
         for x, r in ((-4.2, 1.7), (0, 3.4), (4.2, 1.7))]
    B.loft(M, "no", A, "no", "no", "no", K)
    B.tampa(M, "no", A[0], "no", "no", "no_a", K, f, up)
    B.tampa(M, "no", A[-1], "no", "no", "no_b", K, f, up)
    for i, (s_, cai) in enumerate(((1, 19), (-1, 13))):      # as duas pontas da amarra, coladas ao couro
        p0 = c + t * s_ * 3.4
        g = lambda da, d, r: Vector((r * math.cos(a + da), r * math.sin(a + da), z(d)))        # noqa: E731
        q = [p0, g(s_ * .42, ranhura + 5, raio + 4.4), g(s_ * (.50 + .1 * i), ranhura + cai * .92, raio + 3.9)]
        A = B.tubo_no_caminho([tuple(x) for x in q], [1.3, 1.5, 1.7], 3)
        B.loft(M, f"rabo{i}", A, "amarra", "amarra", f"rabo{i}", K)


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
    lados = 12 if cheia else 8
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
    _capuz(M, cheia, 15.0, CAPUZ_C, CABO - ORIGEM_S, 1, .7)
    return B.montar(M, "cabo", _mats(m, "madeira", "couro__cru"), ZONAS)


def _caminho_elo(m, lado):
    """Volta do elo no referencial dele, no plano XZ: pontas de raio 7,4, que abraçam a tira da alça, e barriga de 28 no meio."""
    r, meio = 7.4, PASSO / 2
    a = meio + MEIO_VAO                                      # do meio ao eixo da tira, na ponta
    larg = lambda u: r + ((ELO_LARG - ELO_S) / 2 - r) * math.sin(math.pi / 2 * min(max(u / (a - r), 0), 1)) ** 1.2             # noqa: E731
    out = []
    for sinal in (1, -1):
        for i in range(m + 1):
            t = math.pi * i / m
            out.append((sinal * r * math.cos(t), 0, sinal * (a - r + r * math.sin(t))))
        for h in lado:                                       # descendo o lado, de uma ponta à outra
            out.append((-sinal * larg((a - r) * (1 - abs(h))), .8 * sinal * math.cos(math.pi / 2 * h), sinal * (a - r) * h))
    return [(x, y, z + meio) for x, y, z in out]


def elo(versao="cheia", m=None):
    """
    O anel de couro cru torcido, 79 × 28 por fora, tira de 7, com a emenda costurada num dos lados.
    Fica no plano XZ do elo: passa pelo olho da alça do cabo (aberto em X) e pelo do pírtigo.
    """
    _confere_versao(versao)
    cheia = versao == "cheia"
    K = "couro__cru"
    M = B.Malha()
    C = _caminho_elo(5, (.55, 0, -.55)) if cheia else _caminho_elo(2, (0,))
    lados = 6 if cheia else 4
    n = len(C)
    if cheia:                                                # mais grosso na emenda (lado -X), mais fino onde roça nas alças
        raio = [ELO_S / 2 * (1 + .16 * math.exp(-((z - PASSO / 2) / 15) ** 2) * (x < 0) - .06 * (abs(z - PASSO / 2) > 26)) for x, y, z in C]
    else:
        raio = ELO_S / 2 * 1.08
    A = _aneis_fechados(C, raio, lados, torce=0, larg_em=(0, 1, 0))
    B.loft(M, "elo", A, "elo", "elo", lambda i, j: f"elo{i * 2 // n}", K)
    if cheia:                                                # quatro pontos de tira fina a fechar a emenda
        for i, z in enumerate((-12.5, -4.5, 4, 12)):
            c = Vector((-(ELO_LARG - ELO_S) / 2 + .5, 0, PASSO / 2 + z))
            tomba = math.radians(24 + 7 * math.sin(i * 2.1))
            volta = []
            for k in range(6):
                a = 2 * math.pi * k / 6
                q = Vector((math.cos(a) * 4.45, math.sin(a) * 4.45, 0))
                q.z = q.y * math.tan(tomba)
                volta.append(tuple(c + q))
            B.loft(M, f"ponto{i}", _aneis_fechados(volta, 1.05, 3, .8), "ponto", "ponto", f"ponto{i}", K)
    return B.montar(M, "elo", _mats(m, K), ZONAS)


#           z a partir da madeira, raio, quanto da face batida é chato
_SEC_P = [(0, 20.0, 0), (84, 20.9, 0), (150, 21.4, .02), (290, 23.2, .05), (400, 24.4, .07), (480, 24.9, .09), (560, 24.4, .10), (640, 23.4, .10), (690, 22.7, .09),
          (711, 21.2, .08), (720, 16.0, .08)]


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
    lados = 10 if cheia else 8
    S = _SEC_P if cheia else [_SEC_P[i] for i in (1, 5, 8, 10)]
    if cheia:
        S = [s for i, s in enumerate(S) if i not in (0, 2, 4)]                                            # a madeira debaixo do capuz não aparece
    R = [_anel_pirtigo(*s, lados) for s in S]
    sm = lambda i: (S[i][0] + S[i + 1][0]) / 2                               # noqa: E731
    B.loft(M, "pau", R, "pirtigo", "pirtigo", lambda i, j: f"pau{sum(sm(i) > c for c in (345, 600))}", K, comp=[s[0] for s in S], de=lados // 2)
    B.tampa(M, "pau", R[-1], "pirtigo_ponta", "topo", "topo", K, (1, 0, 0), (0, 1, 0))
    if cheia:
        for i, (z, comp, g, larg, sobe) in enumerate(_LASCAS):
            _lasca(M, i, z, comp, g, larg, sobe)
    _capuz(M, cheia, 20.6, CAPUZ_P, MADEIRA_P, -1, 2.3)
    return B.montar(M, "pirtigo", _mats(m, K, "couro__cru"), ZONAS)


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
        A = B.tubo_no_caminho([tuple(p) for p in T], [1.35, 1.2, 1.1, 1.0, .8, .5], 3)
        B.loft(M, "talo", A, "talo", "talo", "talo", K)
        B.tampa(M, "talo", A[0], "talho", "talho", "talho", K, (1, 0, 0), (0, 1, 0))
        # agulhas aos pares, cada par cruzado com o de baixo, mais curtas para a ponta; umas caíram
        n = 0
        for i in range(27):
            t = .15 + .83 * (i / 26) ** .92
            for par in (0, 1):
                if (i, par) in ((2, 1), (5, 0), (9, 1), (14, 0)):
                    continue
                a = i * 1.35 + par * math.pi + rng.uniform(-.35, .35)
                L = (18.5 - 8.0 * t + rng.uniform(-2.2, 1.6)) * (.62 if (i * 2 + par) % 11 == 3 else 1)              # a ponta quebrou
                _agulha(M, n, no_talo(t + .012 * par), (no_talo(min(t + .05, 1)) - no_talo(t - .05)).normalized(), a, L, rng.uniform(1.05, 1.4), rng)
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
            q = [p - d * 3, p + d * 8 + lado * 1.6 + Vector((0, 2.6, 0)), p + d * L + lado * L * .52 + Vector((0, 1.5, 0)), p + d * 3 + lado * 6.4 + Vector((0, -.8, 0))]
            q2 = [p - d * 3, p + d * 8 - lado * 1.6 + Vector((0, 2.6, 0)), p + d * L - lado * L * .42 + Vector((0, 1.2, 0)), p + d * 2.5 - lado * 5.8 + Vector((0, -.8, 0))]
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
    """Agulha seca: estreita, mais larga a meio, dobrada para fora e com a ponta a virar para dentro. Frente e verso."""
    x = d.cross(Vector((0, 1, 0))).normalized()
    y = x.cross(d).normalized()
    y = y if y.y > 0 else -y
    s = math.sin(a)
    lado = (x * math.cos(a) + y * (s if s > 0 else s * .12) + Vector((0, .10, 0))).normalized()                       # contra o pano elas deitam
    ab = rng.uniform(.55, .85)
    b = (d + lado * ab).normalized()
    f = (d + lado * ab * rng.uniform(.25, 1.5) + x * rng.uniform(-.2, .2)).normalized()
    n = b.cross(d)
    n = (n if n.length > .05 else x).normalized()
    n = (n + lado * rng.uniform(-.5, .5)).normalized()       # torcida ao secar
    m = p + b * L * .48
    q = [p + lado * .4, m + n * e, m + f * L * .52, m - n * e]
    uv = [(0, 0), (e, L * .48), (0, L), (-e, L * .48)]
    for k, ordem in enumerate(((0, 1, 3), (1, 2, 3), (3, 1, 0), (3, 2, 1))):
        parte = f"ag{i}{k // 2}"
        M.fixas.add(parte)
        M.f(parte, [tuple(q[j]) for j in ordem], [uv[j] for j in ordem], "agulha", parte, parte, "alecrim", [uv[j] for j in ordem])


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


def _voltas(P, A):
    """Número de voltas da malha A (vértices, triângulos) em torno de cada ponto: > 0,5 = dentro, mesmo com pontas abertas."""
    V = np.array(A[0])[np.array(A[1])]                       # T×3×3
    a, b, c = (V[None, :, i] - P[:, None] for i in range(3))
    la, lb, lc = (np.linalg.norm(x, axis=2) for x in (a, b, c))
    num = np.einsum("ijk,ijk->ij", a, np.cross(b, c))
    den = la * lb * lc + np.einsum("ijk,ijk->ij", a, b) * lc + np.einsum("ijk,ijk->ij", b, c) * la + np.einsum("ijk,ijk->ij", c, a) * lb
    return np.arctan2(num, den).sum(1) / (2 * np.pi)


def _fundo(A, arv, V, M_, B_):
    """Quanto (mm) os pontos `V` da malha B_ (levados por M_) entram na malha A. Sem superfícies cruzadas, 0."""
    if not arv.overlap(_mundo(B_, M_)):
        return 0.0
    P = [M_ @ Vector(v) for v in V]
    D = [arv.find_nearest(p, .012) for p in P]
    q = [(p, d[3]) for p, d in zip(P, D) if d[0] is not None]
    if not q:
        return 0.0
    w = _voltas(np.array([p[:] for p, _ in q]), A)
    return max([d * 1000 for (_, d), k in zip(q, w) if abs(k) > .5] or [0.0])


def _denso(ob, zonas):
    """Pontos da superfície (vértices, meios e centros) das zonas pedidas."""
    V, F = _arvore(ob, zonas)
    V = [Vector(v) for v in V]
    out = []
    for a, b, c in F:
        a, b, c = V[a], V[b], V[c]
        out += [a, b, c, (a + b) / 2, (b + c) / 2, (c + a) / 2, (a + b + c) / 3]
    return [tuple(p) for p in {tuple(round(x, 6) for x in p) for p in out}]


def medir_angulos(versao="cheia"):
    """Varre dobras de 0 a 170° (elo + pírtigo) em vários rumos, com e sem escorregar. Imprime quanto cada par se fura (mm)."""
    pc = mangual(versao)
    couro = ("alca", "alca_dentro", "capuz", "capuz_beira", "amarra", "no")
    Tc, Te, Tp = (_arvore(o) for o in pc)
    Pc, Pp = _denso(pc[0], couro), _denso(pc[2], couro)
    Pe, Pau = _denso(pc[1], ("elo", "ponto")), _denso(pc[2], ("pirtigo", "lasca", "capuz"))
    I = Matrix.Identity(4)
    c0, e0, p0 = (_mundo(T, I) for T in (Tc, Te, Tp))

    def fura(de, dp, r, rp=None, tor=0.0, esc=True):
        E, P = elos(de, dp, r, tor, rp, esc)
        Ei, Pi, Q = E.inverted(), P.inverted(), E @ P
        return (max(_fundo(Tc, c0, Pe, E, Te), _fundo(Te, e0, Pc, Ei, Tc)), max(_fundo(Tp, p0, Pe, Pi, Te), _fundo(Te, e0, Pp, P, Tp)),
                _fundo(Tc, c0, Pau, Q, Tp), bool(c0.overlap(_mundo(Tp, Q))))
    rumos = (0, 30, 45, 60, 90, 135, 180, 270)
    for esc in (True, False):
        print("com escorregar" if esc else "só giro")
        for tot in range(0, 171, 10):
            q = [fura(tot / 2, tot / 2, r, esc=esc) for r in rumos]
            print(f"  total {tot:3d} (metade em cada): cabo-elo {max(x[0] for x in q):4.1f}  elo-pírtigo {max(x[1] for x in q):4.1f}  "
                  f"cabo-pírtigo {max(x[2] for x in q):4.1f} cruza {sum(x[3] for x in q)}")
    print("uma junta só, com escorregar:")
    for g in range(60, 116, 5):
        q = [(fura(g, 0, r), fura(0, g, r)) for r in rumos]
        print(f"  {g:3d}: elo no cabo {max(a[0] for a, _ in q):4.1f}  pírtigo no elo {max(b[1] for _, b in q):4.1f}")
    print("torção do pírtigo no próprio eixo, em linha e a 75 + 75:")
    for g in range(0, 71, 10):
        print(f"  {g:3d}: em linha {fura(0, 0, 0, tor=g)[1]:4.1f}  dobrado {max(fura(75, 75, r, tor=g)[1] for r in rumos):4.1f}")
    print("rumos desencontrados (o pau volta sobre o cabo):")
    for dif in (0, 45, 90, 135, 180):
        q = max((fura(75, 75, r, r + dif) for r in rumos), key=lambda x: x[2])
        print(f"  desvio {dif:3d}: cabo-pírtigo {q[2]:4.1f} cruza {q[3]}")


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final): campos em props_base.campos
# ==========================================================================

def _cores():
    return carregar_design(AQUI)["cores_pintadas"]


def _couro_cru(L, zona, rel, roca, escuro=0.0):
    """Couro cru: duro, amarelado, com riscos ao comprido; `roca` 0-1 = polido pelo atrito. (cor, rug, altura)"""
    d = {k: B.lin(v) for k, v in _cores()["couro"].items()}
    m1, m2 = B.ruido(L, 14, 61, 3), B.ruido(L, 4.5, 62, 3)
    cor = B.tinta(np.broadcast_to(d["cru"], (len(L), 3)), d["cru_crista"], np.clip(.30 + .55 * m1 + .30 * m2, 0, 1))
    cor = B.tinta(cor, d["cru_vale"], np.clip(.80 * B.suave(-.05, .45, -m1) + .45 * B.suave(.1, .6, m2), 0, .9))
    poro = B.suave(.35, .75, B.ruido(L, .8, 63, 2))
    risco = B.suave(.52, .74, B.ruido(L, 1.3, 64, 1, (1, 1, 22)))
    cor = B.tinta(cor, d["cru_vale"], .35 * poro)
    cor = B.tinta(cor, d["cru_crista"] * 1.12, .45 * risco)
    cor = B.tinta(cor, d["cru_vale"] * .75, np.broadcast_to(np.asarray(escuro, np.float32), (len(L),)))
    cor = B.tinta(cor, d["cru_vale"] * 1.25, .55 * roca)     # sebo escuro e lustro
    return cor, np.clip(.72 + .05 * m2 - .27 * roca - .08 * risco, .4, .9), .16 * m2 - .14 * poro - .10 * risco


def _pinta_couro(c, w, base, sinal, comp, raio):
    """Capuz, alça e amarra. `base` = z da madeira; `d` = mm para trás da ponta."""
    L, z_, rel = c["loc"][w], c["zona"][w], c["rel"][w]
    Z = ZONAS
    d = (base - L[:, 2]) * sinal
    a = np.arctan2(L[:, 1], L[:, 0])
    alca = (z_ == Z["alca"]) | (z_ == Z["alca_dentro"])
    amarra = (z_ == Z["amarra"]) | (z_ == Z["no"])
    # lustro onde o elo corre: face de dentro do arco, no alto
    roca = np.where(alca, B.suave(-6, -13, d) * np.where(z_ == Z["alca_dentro"], 1, .45), 0)
    escuro = np.where(amarra, .62, 0)
    ran = comp * .62
    capuz = ~alca & ~amarra
    escuro = np.where(capuz, .60 * np.exp(-((d - ran) / 5.5) ** 2) + .35 * B.suave(comp - 5, comp + 1, d) + .50 * B.suave(4, -2, d), escuro)
    cor, rug, h = _couro_cru(L, z_, rel, roca.astype(np.float32), escuro)
    rug = np.where(capuz, rug + .22 * B.suave(4, -2, d), rug)                                # o topo do capuz junta pó: baço
    k = {n: B.lin(v) for n, v in _cores()["couro"].items()}
    # o couro molhado encolheu na madeira: pregas que descem do topo e se juntam na ranhura
    n = 11
    prega = np.sin(a * n + 1.6 * B.ruido(L, 16, 65, 2)) * np.maximum(np.exp(-((d - ran) / 15) ** 2), .8 * B.suave(16, 0, d)) * capuz * B.suave(3, 10, np.hypot(L[:, 0], L[:, 1]))
    cor = B.tinta(cor, k["cru_vale"] * .8, .55 * np.clip(-prega, 0, 1))
    cor = B.tinta(cor, k["cru_crista"], .30 * np.clip(prega, 0, 1))
    h = h + .55 * prega
    # costura ao comprido, do lado de baixo (-X): a beira de um lado sobre o outro e pontos de tira
    lado = np.where(np.cos(a) < 0, L[:, 1], 99)
    beira = np.exp(-((lado - .8 * np.sin(d / 9)) / .55) ** 2) * capuz * (d > 2) * (np.abs(d - ran) > 4)
    cor = B.tinta(cor, k["cru_vale"] * .45, .85 * beira)
    x, y = lado, (d + lado * .55) % 9.5 - 4.75
    ponto_ = B.suave(1.35, .8, np.abs(y)) * B.suave(5.4, 4.7, np.abs(x)) * capuz * (d > 5) * (np.abs(d - ran) > 7) * (d < comp - 5)
    furo = np.exp(-((np.abs(x) - 5.4) ** 2 + y ** 2) / .9) * capuz * (d > 5) * (np.abs(d - ran) > 7) * (d < comp - 5)
    cor = B.tinta(cor, k["cru_vale"] * .95, .80 * ponto_)
    cor = B.tinta(cor, k["cru_vale"] * .35, .90 * furo)
    h = h - .8 * beira + .75 * ponto_ - .7 * furo
    if amarra.any():                                         # tira fina: beira clara, torcida
        fio = np.abs(((rel[:, 0] * .9 + rel[:, 1]) / 5.2) % 1 - .5) * 2
        cor[amarra] = B.tinta(cor, k["cru"], .28 * B.suave(.55, 1, fio))[amarra]
    else:                                                    # leve: a amarra é pintada
        s = (d - ran + .8 * np.sin(a)) / 4
        v = capuz * B.suave(1.15, .95, np.abs(s)) * (1 - .8 * np.exp(-(s / .12) ** 2))
        cor = B.tinta(cor, k["cru_vale"] * .62, .85 * v)
        h = h + .8 * v
    risca = np.where(alca, np.abs(((rel[:, 0]) / 3.1) % 1 - .5) * 2, 0)                      # a tira da alça é enrolada: linhas ao comprido
    cor = B.tinta(cor, k["cru_vale"] * .7, .45 * B.suave(.82, .97, risca))
    return cor, rug, h - .3 * B.suave(.82, .97, risca)


def pintor_cabo(c):
    ma = {k: B.lin(v) for k, v in _cores()["madeira"].items()}
    loc, zona = c["loc"], c["zona"]
    N = len(loc)
    cor, rug, met, h = np.zeros((N, 3), np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)
    w = c["mat"] == "madeira"
    L = loc[w]
    S = L[:, 2] + ORIGEM_S
    tom, rel = B.veio(L, 13, 3.4, 36)
    liso = np.zeros(len(L), np.float32)                      # duas pegas de sessenta colheitas: cera de mão
    for (a, b), k in zip(PEGAS_LISAS, (1.0, .95)):
        liso = np.maximum(liso, k * B.suave(a - 55, a + 25, S + 14 * B.ruido(L, 22, 71, 2)) * B.suave(b + 55, b - 25, S + 14 * B.ruido(L, 22, 72, 2)))
    entre = .42 * B.suave(110, 230, S) * B.suave(1180, 800, S) * (.7 + .3 * B.ruido(L, 60, 73, 2))
    pg = np.clip(np.maximum(liso, entre), 0, 1)
    base = B.tinta(np.broadcast_to(ma["base"], (len(L), 3)), ma["crista"], np.clip(.32 + .5 * tom + .45 * B.ruido(L, 110, 74, 2), 0, 1))
    base = B.tinta(base, ma["pega"] * .90, pg)
    base = B.tinta(base, ma["vale"], np.clip(-.9 * tom, 0, .85) * (1 - .35 * pg))
    risco = B.suave(.15, .6, B.ruido(L, 7, 75, 3, (1, 1, 16)))
    base = B.tinta(base, ma["vale"], .32 * risco * (1 - .6 * pg))
    for ss, a in ((905, 1.9), (1262, -.4)):                  # nós fechados, lixados pela mão
        alvo = np.array(ponto(ss, 16 * math.sin(a), 15.6 * math.cos(a)), np.float32)
        q = np.linalg.norm((L - alvo) / np.array([1, 1, 1.8], np.float32), axis=1) + .7 * B.ruido(L, 4, 76, 2)
        base = B.tinta(base, ma["vale"] * .55, .8 * B.suave(4.6, 2.0, q))
        base = B.tinta(base, ma["vale"], .4 * np.exp(-((q - 7) / 1.6) ** 2))
    meio = L[:, 0] + 4 + 1.6 * B.ruido(L, 30, 77, 2, (1, 1, 3))                              # fenda de secagem perto da ponta
    f = B.suave(.9, .25, np.abs(meio)) * (L[:, 1] > 0) * B.suave(1085, 1130, S) * B.suave(1330, 1240, S)
    base = B.tinta(base, ma["pirtigo_vale"] * .5, .85 * f)
    pe = B.suave(30, 0, S) * (.75 + .25 * B.ruido(L, 6, 78, 2))
    base *= (1 - .44 * pe)[:, None]
    junto = B.suave(1396, 1412, S)                           # sebo na beira do capuz
    base *= (1 - .30 * junto)[:, None]
    cor[w] = base
    rug[w] = np.clip(.76 + .05 * tom - .36 * liso - .16 * np.clip(pg - liso, 0, 1), .36, .92)
    h[w] = rel * 1.7 * (1 - .75 * pg) + .28 * B.ruido(L, 26, 79, 1, (1, 1, 5)) * (1 - .6 * pg) - .5 * f
    w = ~w
    if w.any():
        cor[w], rug[w], h[w] = _pinta_couro(c, w, CABO - ORIGEM_S, 1, CAPUZ_C, 15.0)
    return np.clip(cor, 0, 1), rug, met, h


def pintor_elo(c):
    k = {n: B.lin(v) for n, v in _cores()["couro"].items()}
    loc, zona, rel = c["loc"], c["zona"], c["rel"]
    N = len(loc)
    z = loc[:, 2] - PASSO / 2
    fora = np.abs(z)
    # lustro nas duas pontas, do lado de dentro; a tira torce ao longo da volta
    dentro = np.hypot(loc[:, 0], (fora - 29.8) * (fora > 29.8)) < (ELO_LARG - ELO_S) / 2 - 3.4
    roca = B.suave(22, 33, fora) * (.55 + .45 * dentro)
    cor, rug, h = _couro_cru(loc, zona, rel, roca.astype(np.float32))
    volta = np.arctan2(loc[:, 1], np.abs(loc[:, 0]) - 10)
    t = (rel[:, 1] / 19 + rel[:, 0] / 21 + .22 * B.ruido(loc, 11, 67, 2)) % 1                # a torção: um sulco que corre em hélice
    sulco = np.exp(-((t - .5) / .06) ** 2) * (1 - .6 * roca) * (.55 + .45 * B.ruido(loc, 6, 68, 2))
    cor = B.tinta(cor, k["cru_vale"] * .7, .75 * np.clip(sulco, 0, 1))
    beira = np.exp(-((np.abs(t - .5) - .13) / .06) ** 2)
    cor = B.tinta(cor, k["cru_crista"], .40 * beira)
    # emenda: uma ponta por cima da outra, lado -X
    em = B.suave(17.5, 15.5, np.abs(z)) * (loc[:, 0] < -3)
    cor = B.tinta(cor, k["cru"] * .82, .45 * em)
    borda = np.exp(-((np.abs(z) - 16.6 - .8 * np.sin(volta * 2)) / .7) ** 2) * (loc[:, 0] < -3)
    cor = B.tinta(cor, k["cru_vale"] * .4, .85 * borda)
    h = h - .7 * sulco - .6 * borda
    p = zona == ZONAS["ponto"]
    if p.any():
        cor[p] = B.tinta(np.broadcast_to(k["cru_vale"] * .85, (N, 3)), k["cru"], .35 + .3 * B.ruido(loc, 3, 66, 2))[p]
        rug[p] = .66
    else:
        s = B.suave(.9, .5, np.abs((z + loc[:, 1] * .4) % 8.6 - 4.3)) * em
        cor = B.tinta(cor, k["cru_vale"] * .7, .8 * s)
        h = h + .7 * s
    return np.clip(cor, 0, 1), rug, np.zeros(N, np.float32), h


def pintor_pirtigo(c):
    ma = {k: B.lin(v) for k, v in _cores()["madeira"].items()}
    loc, zona = c["loc"], c["zona"]
    Z = ZONAS
    N = len(loc)
    cor, rug, met, h = np.zeros((N, 3), np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)
    w = c["mat"] == "madeira__pirtigo"
    L, zz = loc[w], zona[w]
    z = L[:, 2] - MADEIRA_P
    tom, rel = B.veio(L, 17, 2.2, 30)
    raio_med = B.suave(.25, .7, B.ruido(L, 2.4, 81, 2, (.7, .7, 5)))          # espelhos do azinho
    base = B.tinta(np.broadcast_to(ma["pirtigo"], (len(L), 3)), ma["pirtigo_crista"], np.clip(.22 + .5 * tom + .45 * B.ruido(L, 70, 82, 3), 0, 1))
    base = B.tinta(base, ma["pirtigo_vale"], np.clip(-.95 * tom + .25 * B.ruido(L, 40, 83, 2), 0, .85))
    base = B.tinta(base, ma["pirtigo_crista"], .35 * raio_med)
    # face batida (+X): lisa, mais clara no lustro, com amassados rasos
    a = np.degrees(np.arctan2(L[:, 1], L[:, 0]))
    face = B.suave(62, 30, np.abs(a) + 9 * B.ruido(L, 24, 84, 2)) * B.suave(110, 300, z)
    base = B.tinta(base, ma["pirtigo_crista"] * 1.10, .42 * face * (.75 + .25 * tom))
    alt, quina = B.martelado(L, 15, .55, 19)[:2]
    bate = B.suave(180, 420, z) * (.35 + .65 * face)
    base = B.tinta(base, ma["pirtigo_vale"], .22 * bate * quina)
    talho = B.suave(.52, .80, B.ruido(L, 2.6, 85, 2, (2.6, 2.6, .8))) * B.suave(250, 480, z) * B.suave(-.1, .4, B.ruido(L, 38, 90, 2))     # vergões das espigas e do chão
    base = B.tinta(base, ma["pirtigo_vale"] * .8, .42 * talho)
    # onde lascou a madeira de dentro aparece clara, fibrosa, com a beira escura
    limpa = np.zeros(len(L), np.float32)
    ang = np.radians(a)
    for zi, comp, g, larg, _ in _LASCAS + ((520, 60, 100, 6, 0), (655, 52, 190, 9, 0), (540, 48, -150, 6, 0), (676, 40, 5, 7, 0)):
        d = np.abs(np.remainder(ang - math.radians(g) + np.pi, 2 * np.pi) - np.pi) * 22.5
        u = (z - zi) / comp
        meia = larg * .72 * np.clip(np.sin(np.pi * np.clip(u * .92 + .06, 0, 1)), 0, 1) ** .7
        limpa = np.maximum(limpa, B.suave(1.0, .55, d / np.maximum(meia, .01) + .35 * B.ruido(L, 3, 86, 2, (1, 1, 6))) * (u > 0) * (u < 1.05))
    ponta = B.suave(672, 712, z + 16 * B.ruido(L, 8, 87, 3, (1, 1, 3)))
    beira = np.exp(-((limpa - .35) / .16) ** 2)
    limpa = np.maximum(limpa, .62 * ponta * (.7 + .3 * tom))
    fib = B.ruido(L, 1.3, 88, 2, (1, 1, 26))
    claro = B.tinta(np.broadcast_to(ma["lasca"], (len(L), 3)), ma["pirtigo_vale"], np.clip(.10 - .55 * fib, 0, .8))
    antes, base = base, B.tinta(base, claro, .92 * limpa)
    base = B.tinta(base, ma["pirtigo_vale"] * .55, .60 * beira)
    la = zz == Z["lasca"]
    if la.any():                                             # por fora a lasca ainda é a pele velha do pau; por dentro e nas beiras, madeira nova
        fora = (c["nrm"][w][:, :2] * L[:, :2]).sum(1) / np.maximum(np.hypot(L[:, 0], L[:, 1]), 1)
        ab = np.abs(c["rel"][w][:, 0]) / 4.2
        velha = B.suave(.25, .6, fora) * B.suave(1.05, .75, ab + .25 * fib) * B.suave(80, 40, c["rel"][w][:, 1] + 12 * fib)
        base[la] = B.tinta(B.tinta(claro, ma["lasca"] * 1.12, .35), antes, .85 * velha)[la]
    topo = zz == Z["pirtigo_ponta"]
    if topo.any():
        q = np.hypot(L[:, 0] - 2.6, L[:, 1] + 1.7) + 1.5 * B.ruido(L, 9, 89, 3)
        an = np.sin(q * 2.1 + 1.6 * np.sin(q * .55)) * (.5 + .5 * B.ruido(L, 3, 94, 2))
        base[topo] = B.tinta(np.broadcast_to(ma["lasca"] * .62, (len(L), 3)), ma["pirtigo_vale"], np.clip(.4 + .4 * an, 0, 1))[topo]
    base *= (1 - .30 * B.suave(92, 76, z) * (z > 0))[:, None]
    cor[w] = base
    rug[w] = np.clip(.58 + .05 * tom - .20 * face * (1 - limpa) + .26 * limpa, .34, .92)
    h[w] = rel * 1.2 * (1 - .5 * face) + alt * bate * .8 - .28 * talho - .55 * limpa + .35 * limpa * fib
    w = ~w
    if w.any():
        cor[w], rug[w], h[w] = _pinta_couro(c, w, MADEIRA_P, -1, CAPUZ_P, 20.6)
    return np.clip(cor, 0, 1), rug, met, h


def pintor_alecrim(c):
    d = _cores()
    al, li = {k: B.lin(v) for k, v in d["alecrim"].items()}, {k: B.lin(v) for k, v in d["linho"].items()}
    loc, zona, rel = c["loc"], c["zona"], c["rel"]
    Z = ZONAS
    N = len(loc)
    acaso = B.ruido(loc, 9, 91, 2)
    cor = B.tinta(np.broadcast_to(al["base"], (N, 3)), al["crista"], np.clip(.50 + .9 * acaso, 0, 1))
    t = np.clip(rel[:, 1] / 15, 0, 1)
    ag = zona == Z["agulha"]
    cor = B.tinta(cor, al["vale"], ag * np.clip(.40 * B.suave(.75, 1, t) + .30 * B.suave(.25, 0, t), 0, 1))
    nerv = np.exp(-(rel[:, 0] / .28) ** 2) * ag
    cor = B.tinta(cor, al["vale"], .55 * nerv)
    cor = B.tinta(cor, al["talo"], .45 * ag * B.suave(.25, .6, B.ruido(loc, 14, 92, 2)))    # umas agulhas já pardas
    ta = zona == Z["talo"]
    casca = B.ruido(loc, 1.6, 93, 2, (1, 1, 4))
    cor[ta] = (al["talo"] * (1 + .35 * casca)[:, None])[ta]
    tl = zona == Z["talho"]
    cor[tl] = al["crista"] * 1.15
    ln = zona == Z["linha"]
    cor[ln] = (li["crista"] * (1 + .15 * np.sin(rel[:, 1] * 3 + rel[:, 0] * 2))[:, None])[ln]
    if not ln.any():                                         # leve: cada losango é um molho de agulhas, separadas a escuro
        q = np.abs((rel[:, 0] / np.maximum(4.6 * np.sin(np.pi * np.clip(t * .9 + .06, 0, 1)), .5) * 1.5 + 9.5) % 1 - .5) * 2
        cor = B.tinta(cor, al["vale"] * .55, .85 * ag * B.suave(.62, .92, q) * B.suave(.12, .35, t))      # os pontos são duas faixas no talo
        for zc in (-15.5, 8.0):
            cor = B.tinta(cor, li["crista"], .85 * ta * B.suave(2.0, 1.2, np.abs(loc[:, 2] - zc)))
    return np.clip(cor, 0, 1), np.full(N, .85, np.float32), np.zeros(N, np.float32), .12 * casca * ta - .10 * nerv


#        nome: (função, pintor, lado da textura, osso)
PROPS = {"cabo": (cabo, pintor_cabo, 1024, "sec_arma"), "elo": (elo, pintor_elo, 512, "sec_elo"), "pirtigo": (pirtigo, pintor_pirtigo, 1024, "sec_pirtigo"),
         "alecrim": (alecrim, pintor_alecrim, 512, None)}
MANGUAL = ("cabo", "elo", "pirtigo")


def pintado(nome, versao="cheia", n=None, dobra=0.0, rumo=90.0):
    """Prop com a pintura provisória (para avulso e folha). "mangual" = as três peças montadas, dobradas `dobra` graus
    em cada junta."""
    if nome == "mangual":
        pc = []
        for k in MANGUAL:                                    # cada peça com os seus materiais: a pintura é por objeto
            f, pintor, lado, _ = PROPS[k]
            ob = f(versao, {s: material(f"{s}_{k}", *SUPERFICIES[s]) for s in ("madeira", "madeira__pirtigo", "couro__cru")})
            for m in ob.data.materials:
                m["superficie"] = m.name.rsplit("_", 1)[0]
            B.aplicar_pintura(ob, _pelo_nome(pintor), n or (lado if versao == "cheia" else lado // 2))
            pc.append(ob)
        return montar_mangual(pc, dobra, dobra, rumo=rumo)
    f, pintor, lado, _ = PROPS[nome]
    ob = f(versao)
    B.aplicar_pintura(ob, pintor, n or (lado if versao == "cheia" else lado // 2))
    return ob


def _pelo_nome(pintor):
    def f(c):
        c = dict(c)
        c["mat"] = np.array([str(m).rsplit("_", 1)[0] for m in c["mat"]], object)
        return pintor(c)
    return f


if __name__ == "__main__":
    from blender_lib import preparar_cena
    if "folha" in sys.argv:
        import props_folha
        props_folha.rodar(sys.modules["__main__"], AQUI, [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    preparar_cena()
    if "angulos" in sys.argv:
        medir_angulos()
        sys.exit()
    for nome in ("mangual", "alecrim"):
        for v, arq in (("cheia", nome), ("leve", nome + "_leve")):
            preparar_cena()
            o = pintado(nome, v)
            obs = list(o) if isinstance(o, (list, tuple)) else [o]
            B.exportar(obs, AQUI / "props" / f"{arq}.glb")
            for x in obs:
                print(f"[pero] {arq}: {x.name} {x['triangulos']} triângulos, {B.conferir(x)}")
