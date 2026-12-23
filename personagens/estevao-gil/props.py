"""Props do Estêvão Gil (setor Props): machado de lenha, cunha do pai e fivela do cinto. Ver props.md.

    import props
    ob = props.machado("cheia")          # ou "leve"; também cunha() e fivela()
    props.posicionar(ob, arm, "sec_arma")

MACHADO, referencial (metros): origem = eixo do cabo no centro da palma DIREITA na pose parada (610 mm
do pé); +Z = ao longo do cabo, do pé para a cabeça; -Y = para onde o fio aponta (talão em +Y); ±X = as
duas faces, +X para cima na pose parada (é a face dos três talhos). É o referencial do osso `sec_arma`.
CUNHA: origem = pivô do `sec_cunha`, na borda de baixo do cinto; -Z para a ponta; -Y para fora do corpo.
FIVELA: origem = centro da argola, na face de fora do cinto; -Y para fora; o pino aponta para +X.

No código, `s` = mm a partir do pé do cabo e `u` = mm do eixo para o fio (u = -Y).
Rodar `python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png.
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
TOTAL, ORIGEM_S = 840.0, 610.0
FLECHA = 14.0                                # barriga do cabo para trás, entre o pé e o olho
OLHO0, OLHO1, OLHO_S = 766.0, 828.0, 797.0   # base e topo do olho; centro
FIO_U, TALAO_U = 149.0, -56.0                # 205 do talão ao fio; o eixo do cabo é u = 0
FIO0, FIO1 = 722.0, 840.0                    # 118 no fio; a barba desce 30 abaixo das orelhas
ORELHA = 14.0
ACO, BISEL, FLECHA_FIO = 48.0, 15.0, 9.0
LADOS_TOCO = {True: 16, False: 8}            # o cabo que sai por cima da cabeça
TALHOS_S = (61.0, 71.5, 80.5)                # três talhos de faca, na face +X do pé
PEGA = (80.0, 650.0)                         # onde a mão corre: madeira escura e lisa

PEGAS = {"parado": {"esquerda": 110.0, "direita": 610.0},
         "andar_correr": {"esquerda": 130.0, "direita": 600.0},
         "ataque_no_alto": {"esquerda": 110.0, "direita": 610.0},
         "ataque_no_acerto": {"esquerda": 110.0, "direita": 230.0}}

ZONAS = {"cabo": 0, "cabo_ponta": 1, "talho": 2, "escondido": 3, "olho": 4, "talao": 5, "olho_borda": 6, "solda": 7,
         "aco": 8, "bisel": 9, "cunha_face": 10, "cunha_cabeca": 11, "cunha_ponta": 12, "tira": 13, "no": 14,
         "argola": 15, "pino": 16}

# material: (cor de paleta ou pintada, rugosidade, metálico)
SUPERFICIES = {"madeira": ("#A98457", 0.78, 0.0), "madeira__carvalho": ("#7D5B38", 0.70, 0.0),
               "ferro__olho": ("#77787B", 0.48, 0.92), "ferro__aco": ("#A3A5A7", 0.26, 1.0),
               "ferro__fio": ("#C6C8CA", 0.16, 1.0), "ferro": ("#8F9092", 0.42, 1.0), "couro": ("#6A4429", 0.60, 0.0)}


def _mats(m, *chaves):
    m = m or {}
    return {k: m.get(k) or material(k, *SUPERFICIES[k]) for k in chaves}


# ==========================================================================
# Machado: eixo, pegas e pose
# ==========================================================================

def _flecha(s):
    """Desvio do eixo (mm em u): 0 no pé e no olho, 14 para trás a um terço do cabo."""
    t = min(max(s / OLHO0, 0.0), 1.0)
    return -FLECHA * t * (1 - t) ** 2 / (4 / 27)


def ponto(s, u=0.0, x=0.0):
    """(s, u, x) -> mm no referencial do prop. `u` conta da reta pé-olho; a origem fica sobre o eixo curvo."""
    return (x, -(u - _flecha(ORIGEM_S)), s - ORIGEM_S)


def pega(pose, mao):
    """Centro da palma (m) no referencial do prop, sobre o eixo real do cabo."""
    s = PEGAS[pose][mao]
    return Vector(ponto(s, _flecha(s))) / 1000


PEGAS_LOCAL = {p: {k: tuple(pega(p, k)) for k in v} for p, v in PEGAS.items()}


def matriz_na_pose(pe_mm=(255, -300, 880), olho_mm=(-474, -336, 1199), fio=(0, -0.940, -0.342)):
    """Machado -> mundo na pose parada (`pose_alvos_mm`; o fio vai para a frente e 20° para baixo)."""
    a, b = Vector(pe_mm) / 1000, Vector(olho_mm) / 1000
    z = (b - a).normalized()
    y = -Vector(fio)
    y = (y - y.dot(z) * z).normalized()
    mt = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    mt.translation = a - mt.to_3x3() @ (Vector(ponto(0)) / 1000)
    return mt


def posicionar(ob, arm, osso, mt=None):
    """Prende no osso, no descanso. Machado -> `sec_arma`; cunha -> `sec_cunha`; fivela -> `mixamorig:Hips`
    (nesta passe `mt`, o lugar dela no cinto)."""
    return B.prender_no_osso(ob, arm, osso, mt)


# ==========================================================================
# Cabo
# ==========================================================================
#            s, meia seção em u, em x, desvio em u (o pé é mais cheio para o lado do fio)
_SECOES = [(0, 17.0, 13.6, 2.4), (3.5, 20.6, 16.8, 2.4), (12, 22.0, 18.0, 2.2), (28, 21.6, 17.8, 1.8), (50, 20.0, 16.6, 1.0),
           (95, 18.9, 15.2, 0.2), (200, 19.0, 15.0, 0), (330, 19.3, 15.1, 0), (470, 18.8, 14.8, 0), (590, 19.0, 15.0, 0),
           (670, 20.4, 15.0, 0), (725, 23.4, 15.0, 0), (772, 25.7, 15.0, 0)]


def _secao(s):
    c = list(zip(*_SECOES))
    return [B.interp(s, c[0], c[k]) for k in (1, 2, 3)]


def _anel_cabo(s, lados, fora=0.0):
    ru, rx, du = _secao(s)
    torto = 0.35 * math.sin(s * 0.021 + 1.0)                # feito a faca de duas mãos: nunca reto de todo
    out = []
    for k in range(lados):
        a = 2 * math.pi * k / lados
        r = 0.30 * math.sin(3 * a + s * 0.013) if 12 < s < 700 else 0.0
        out.append(ponto(s, _flecha(s) + du + math.cos(a) * (ru + fora + r), torto + math.sin(a) * (rx + fora + r)))
    return out


def _cabo(M, cheia):
    lados = 12 if cheia else 8
    ss = [c[0] for c in _SECOES] if cheia else [0, 5, 50, 100, 330, 640, 772]
    R = [_anel_cabo(s, lados) for s in ss]
    cortes = (275, 540)
    ilha = lambda s: f"cabo{sum(s > c for c in cortes)}"                     # noqa: E731
    # costura do UV na face -X (para baixo na pose parada)
    de = 3 * lados // 4 if lados % 4 == 0 else 4
    P = [B.acumulado([r[(de + j) % lados] for j in range(lados)], True) for r in R]
    P = [[a - p[-1] / 2 for a in p] for p in P]
    talhos = cheia
    k90 = lados // 4                                        # vértice em +X
    for i in range(len(R) - 1):
        s0, s1 = ss[i], ss[i + 1]
        tem = talhos and s0 <= TALHOS_S[0] and s1 >= TALHOS_S[-1]
        for j in range(lados):
            a, b = (de + j) % lados, (de + j + 1) % lados
            if tem and a in (k90 - 2, k90 - 1, k90, k90 + 1):
                continue
            M.f("cabo", (R[i][a], R[i][b], R[i + 1][b], R[i + 1][a]),
                ((P[i][j], s0), (P[i][j + 1], s0), (P[i + 1][j + 1], s1), (P[i + 1][j], s1)),
                "cabo", "cabo", ilha((s0 + s1) / 2), "madeira")
        if tem:
            B.talhos(M, "cabo", TALHOS_S, s0, s1, lambda a, s, f=0.0: B.na_face(R[i], R[i + 1], a, (s - s0) / (s1 - s0), f),
                    k90, lambda a, s: (B.interp_j(P[i], P[i + 1], (a - de) % lados, (s - s0) / (s1 - s0)), s),
                    "cabo0", "madeira")
    B.tampa(M, "cabo", R[0], "cabo_ponta", "pe", "cabo_pe", "madeira", (1, 0, 0), (0, 1, 0))
    # o toco que aparece 12 acima da cabeça (o cabo entra por cima, sem cunha)
    aneis = [(823, 0.0), (836.0, 0.3), (839.2, -1.0), (840, -3.0)] if cheia else [(824, 0.0), (840, -0.5)]
    T_ = []
    for s, f in aneis:
        T_.append([ponto(s + (0.5 * math.sin(a + 1) + 0.3 * math.sin(3 * a) if s > 830 else 0), (27.2 + f) * math.cos(a), (15.4 + f) * math.sin(a))
                   for a in (2 * math.pi * k / LADOS_TOCO[cheia] for k in range(LADOS_TOCO[cheia]))])
    B.loft(M, "toco", T_, "cabo", "toco", "toco", "madeira", de=3 * LADOS_TOCO[cheia] // 4)
    B.tampa(M, "toco", T_[-1], "cabo_ponta", "toco_topo" if not cheia else "toco", "toco_topo", "madeira", (1, 0, 0), (0, 1, 0))


# ==========================================================================
# Cabeça: ferro dobrado em volta do olho, lâmina de aço caldeada
# ==========================================================================

def _torto(u, s, lado):
    """Desvio de forja na espessura (mm): as duas faces não são iguais."""
    return 0.42 * math.sin(u * 0.085 + s * 0.05 + 1.3 * lado) + 0.30 * math.sin(u * 0.045 - s * 0.12 + 2.1 * lado)


def _base_topo(u):
    """Borda de baixo e de cima da cabeça, por u."""
    b = B.interp(u, [-60, -46, -40, -36, -32, -23, -15, -7.5, 0, 7.5, 15, 23, 32, 46, 62, 80, 98, 120, 140],
                 [782, 781.5, 778, 772, 767, 765.2, 759.6, 754, 752, 753.5, 758.8, 764.6, 766, 765, 760.5, 751, 739.5, 728, 722])
    t = B.interp(u, [-60, -40, -30, 30, 62, 80, 100, 120, 140], [826, 826.5, 828, 828, 828, 828.8, 831, 835, 840])
    return b, t


def _meia(u):
    """Meia espessura: olho 38, meio 16, começo do bisel 4."""
    return B.interp(u, [-60, -44, -34, -20, 0, 18, 32, 46, 62, 75, 101], [17.4, 17.0, 16.3, 18.0, 19.0, 17.9, 14.6, 12.0, 9.6, 8.0, 4.9])


def _coluna(u_de, h_de, t, lado, c, forja=1.0, chanfra_ate=None):
    """Perfil vertical de uma face: [borda de baixo, linhas..., borda de cima] em (x, y, z) mm."""
    u0, u1 = u_de(0.0), u_de(1.0)
    b0, t1 = _base_topo(u0)[0], _base_topo(u1)[1]
    out = []
    for i, k in enumerate(t):
        u = u_de(k)
        s = b0 + c + (t1 - b0 - 2 * c) * k
        h = h_de(u, k) * (1 - 0.10 * abs(2 * k - 1) ** 3) + _torto(u, s, lado) * forja * min(1, h_de(u, k) / 6)
        out.append((u, s, h))
    ini, fim = out[0], out[-1]
    pts = [(ini[0], b0, max(ini[2] - c, 0.25))] + out + [(fim[0], t1, max(fim[2] - c, 0.25))]
    return [ponto(s, u, lado * h) for u, s, h in pts]


def _fio_pontos(cheia):
    """O fio (uma aresta só), com dois dentes rasos."""
    u_t = lambda k: FIO_U - FLECHA_FIO * abs(2 * k - 1) ** 2.2               # noqa: E731
    if cheia:
        ks = [0, .05, .17, .295, .33, .355, .47, .60, .705, .73, .76, .86, .95, 1]
        dente = {.33: 1.9, .73: 1.3}
    else:
        ks, dente = [0, .18, .38, .62, .82, 1], {}
    out = []
    for k in ks:
        recuo = 2.2 if k in (0, 1) and cheia else 0.0       # calcanhar e ponta gastos
        s = FIO0 + (FIO1 - FIO0) * k + (0.8 if k == 0 else -0.8 if k == 1 else 0) * bool(cheia)
        out.append(ponto(s, u_t(k) - dente.get(k, 0.0) - recuo, 0.18 * math.sin(k * 9)))
    return out


def _uv_face(lado):
    return lambda p, *_: (lado * p[1], p[2])


def _rel_face(p, *_):
    return (-p[1] + _flecha(ORIGEM_S), p[2] + ORIGEM_S)     # (u, s)


def _cabeca(M, cheia):
    c = 1.7 if cheia else 0.0
    t3 = [0, .35, .7, 1] if cheia else [0, 1]
    t7 = [0, .07, .16, .27, .38, .47, .59, .70, .80, .91, 1] if cheia else [0, .3, .7, 1]
    reto = lambda u: (lambda k: u)                                           # noqa: E731
    solda = [1.8, 2.9, 1.0, -1.7, -2.3, -0.4, 2.2, 3.1, 1.3, -1.2, -2.6]          # a linha da caldeação, torta
    u_solda = (lambda k: FIO_U - ACO - 3.0 * (2 * k - 1) ** 2 + (np.interp(k, t7, solda) if cheia else 0.0))
    u_bis = lambda k: FIO_U - BISEL - FLECHA_FIO * abs(2 * k - 1) ** 2.2 + (0.7 * math.sin(k * 11) if cheia else 0)   # noqa: E731
    h_ferro = lambda u, k: _meia(u)                                          # noqa: E731
    h_aco = lambda u, k: B.interp(u, [90, 101, 134, 140], [4.6, 4.1, 2.15, 2.0])  # noqa: E731

    # estações: (função u(t), meia espessura, linhas, zona da faixa que TERMINA nela, grupo, material)
    F = "ferro__olho"
    if cheia:
        E = [(reto(-52.6), None, t3, None), (reto(-46), h_ferro, t3, "talao"), (reto(-37), h_ferro, t3, "talao")]
        E += [(reto(u), h_ferro, t3, "olho") for u in (-32, -23, -15, -7.5, 0, 7.5, 15, 23, 32)]
        E += [(reto(46), h_ferro, t3, "olho"), (reto(66), h_ferro, t7, "olho"), (reto(84), h_ferro, t7, "olho"), (u_solda, h_ferro, t7, "olho")]
        i_olho = (3, 11)
    else:
        E = [(reto(-56), h_ferro, t3, None)] + [(reto(u), h_ferro, t3, "olho") for u in (-34, -17, 0, 17, 32)]
        E += [(reto(50), h_ferro, t3, "olho"), (reto(76), h_ferro, t3, "olho"), (u_solda, h_ferro, t7, "olho")]
        i_olho = (1, 5)

    cols = {}
    for lado in (1, -1):
        L = []
        for u_de, h_de, t, _ in E:
            if h_de is None:                                # beirada do talão, amassada para fora 2 a 3
                f = [2.9, 1.5, 2.2, 2.7] if lado > 0 else [1.9, 2.8, 1.6, 2.2]
                ab = [-2.6, 0, 0, 2.2] if lado > 0 else [-1.8, 0, 0, 1.6]
                b, tp = _base_topo(-52.6)
                du = [0.5, -0.6, 0.4, -0.2] if lado > 0 else [-0.5, 0.3, -0.3, 0.6]
                L.append([ponto(b + ab[0], -53.2, lado * 14.8)] +
                         [ponto(b + 2.5 + (tp - b - 5) * k + ab[i], -52.6 + du[i], lado * (17.2 + f[i])) for i, k in enumerate(t)] +
                         [ponto(tp + ab[-1] - .3, -53.0, lado * 14.6)])
            else:
                cc = c if len(t) else 0
                L.append(_coluna(u_de, h_de, t, lado, cc, forja=1.0 if cheia else 0.0))
        cols[lado] = L
        ilha = f"face{lado}"
        for i in range(len(L) - 1):
            z = E[i + 1][3]
            for a, b in ((0, 1), (-2, -1)) if cheia else ():
                M.faixa("cab", [L[i][a], L[i][b]], [L[i + 1][a], L[i + 1][b]], _uv_face(lado), "olho_borda" if z == "olho" else z,
                        "ferro", ilha, F, _rel_face, quads=True)
            m = slice(1, -1)
            M.faixa("cab", L[i][m], L[i + 1][m], _uv_face(lado), z, "ferro", ilha, F, _rel_face)

    # cima e baixo: tiras entre as duas faces, com o furo do olho entre i_olho
    def tira(k, nome, col_a, col_b, zona, grupo, mat, y0=0.0):
        for i in range(len(col_a) - 1):
            a, b, c_, d = col_a[i][k], col_a[i + 1][k], col_b[i + 1][k], col_b[i][k]
            M.f("cab", (a, b, c_, d), [(p[1], p[0]) for p in (a, b, c_, d)], zona, grupo, nome, mat, [_rel_face(p) for p in (a, b, c_, d)])
    i0, i1 = i_olho
    A, Bb = cols[1], cols[-1]
    for k, nome in ((0, "baixo"), (-1, "cima")):
        g = "ferro" if cheia else nome
        tira(k, nome, A[:i0 + 1], Bb[:i0 + 1], "talao", g, F)
        tira(k, nome, A[i1:], Bb[i1:], "olho_borda", g, F)
        lados = (12 if k == 0 else 16) if cheia else 8
        meia = lados // 2
        anel = []                                           # beirada do olho, encostada na madeira
        for j in range(lados):
            a = 2 * math.pi * j / lados
            uu = 26.6 * math.cos(a)
            b_, t_ = _base_topo(uu)
            s = (b_ + (1.4 if cheia else 0)) if k == 0 else (t_ - 1.2)
            ru, rx, _ = _secao(min(s, 772))
            if k == -1:
                ru, rx = 27.2, 15.4
            anel.append(ponto(s, math.cos(a) * (ru - 0.5), math.sin(a) * (rx - 0.5)))
        for lado, C in ((1, A), (-1, Bb)):
            fora = [C[i][k] for i in range(i0, i1 + 1)]
            dentro = [anel[(meia - lado * j) % lados] for j in range(meia + 1)]
            M.faixa("cab", dentro, fora, lambda p, *_: (p[1], p[0]), "olho_borda", g, nome, F, _rel_face)
        for i, j in ((i0, meia), (i1, 0)):
            q = (A[i][k], Bb[i][k], anel[j])
            M.f("cab", q, [(p[1], p[0]) for p in q], "olho_borda", g, nome, F, [_rel_face(p) for p in q])

    # talão: a face que bate na cunha, abaulada e amassada
    a, b = A[0], Bb[0]
    if cheia:
        meio = [((p[0] + q[0]) / 2, max(p[1], q[1]) + d, (p[2] + q[2]) / 2) for p, q, d in zip(a, b, (0.6, 2.4, 3.3, 3.2, 2.2, 0.7))]
        for lado, C in ((1, a), (-1, b)):
            M.faixa("cab", C, meio, lambda p, *_: (p[0], p[2]), "talao", "bate", "talao", F, _rel_face, quads=True)
    else:
        q = [b[1], a[1], a[-2], b[-2]]
        M.f("cab", q, [(p[0], p[2]) for p in q], "talao", "bate", "talao", F, [_rel_face(p) for p in q])

    # aço: degrau da solda, corpo e bisel
    fio = _fio_pontos(cheia)
    for lado in (1, -1):
        ilha, ultimo = f"face{lado}", cols[lado][-1]
        if cheia:
            dentro_ = slice(None)
            s1 = _coluna(lambda k: u_solda(k) + 0.9, lambda u, k: h_aco(u, k), t7, lado, 1.1, 0.5)
            M.faixa("cab", ultimo, s1, _uv_face(lado), "solda", "solda", ilha, "ferro__olho", _rel_face, quads=True)
        else:
            s1, dentro_ = ultimo, slice(1, -1)
        b1 = _coluna(u_bis, h_aco, t7, lado, 0.7 if cheia else 0.0, 0.25 if cheia else 0)
        cols[lado] += [s1, b1]
        M.faixa("cab", s1[dentro_], b1[dentro_], _uv_face(lado), "aco", "aco", ilha, "ferro__aco", _rel_face, quads=True)
        P = b1[1:-1] if cheia else b1[1:-1]
        M.faixa("cab", P, fio, _uv_face(lado), "bisel", f"bisel{lado}", ilha, "ferro__fio", _rel_face)
        for e, f_ in ((0, fio[0]), (-1, fio[-1])) if cheia else ():
            q = (b1[e], b1[e + 1 if e == 0 else e - 1], f_)
            M.f("cab", q, [_uv_face(lado)(p) for p in q], "bisel", f"bisel{lado}", ilha, "ferro__fio", [_rel_face(p) for p in q])
    A, Bb = cols[1], cols[-1]
    for k, nome, f_ in ((0, "baixo", fio[0]), (-1, "cima", fio[-1])):
        if cheia:
            tira(k, nome, A[-3:-1], Bb[-3:-1], "solda", "solda", "ferro__olho")
        tira(k, nome, A[-2:], Bb[-2:], "aco", "aco" if cheia else nome, "ferro__aco")
        q = (A[-1][k], Bb[-1][k], f_)
        M.f("cab", q, [(p[1], p[0]) for p in q], "bisel", "bisel" + nome, nome, "ferro__fio", [_rel_face(p) for p in q])


def machado(versao="cheia", m=None):
    """O machado de lenha: uma malha com `madeira`, `ferro__olho`, `ferro__aco` e `ferro__fio`.
    Atributo `rel`: no ferro (u, s); no cabo (perímetro, s)."""
    _confere_versao(versao)
    M = B.Malha()
    _cabo(M, versao == "cheia")
    _cabeca(M, versao == "cheia")
    return B.montar(M, "machado", _mats(m, "madeira", "ferro__olho", "ferro__aco", "ferro__fio"), ZONAS, forte=("olho", "aco"))


def _confere_versao(v):
    if v not in ("cheia", "leve"):
        raise ValueError(f"versao = {v!r}: use 'cheia' ou 'leve'")


# ==========================================================================
# Cunha do pai
# ==========================================================================
CUNHA_TOPO, CUNHA_COMP = -45.0, 150.0
CUNHA_Y = -14.0                              # o meio da cunha fica 14 à frente da face do cinto
FURO_Z = CUNHA_TOPO - 24.0


def _secao_cunha(z, larg, esp, chanfro, dx=0.0, dy=0.0, irreg=None, n10=True):
    """Seção com cantos chanfrados. -Y = face de fora."""
    a, b, c = larg / 2, esp / 2, chanfro
    P = [(-a + c, -b), (0, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (0, b), (-a + c, b), (-a, b - c), (-a, -b + c)]
    if not n10:
        P = [(-a, -b), (a, -b), (a, b), (-a, b)]
    out = []
    for i, (x, y) in enumerate(P):
        e, h = irreg[i % len(irreg)] if irreg else (0.0, 0.0)
        r = math.hypot(x / a, y / b) or 1
        out.append((x + dx + e * x / a / r, CUNHA_Y + y + dy + e * y / b / r, z + h))
    return out


def cunha(versao="cheia", m=None, cinto=(38.0, 4.0), folga=2.0):
    """
    Cunha de carvalho com a tira de couro. `cinto` = (altura, espessura) por onde a tira passa; a borda
    de baixo do cinto fica em z = -4. Uma malha: `madeira__carvalho` e `couro`.
    """
    _confere_versao(versao)
    cheia = versao == "cheia"
    M = B.Malha()
    K, C = "madeira__carvalho", "couro"
    z0 = CUNHA_TOPO - CUNHA_COMP
    if cheia:
        frouxo = [(1.0, 0), (0.2, 0), (-0.4, 0), (0.6, 0), (0, 0), (0.5, 0), (-0.3, 0), (0.8, 0), (-0.5, 0), (0.3, 0)]
        flare = [(2.6, -1.5), (4.6, 1), (1.4, -.5), (4.8, -2.5), (2.0, 0), (3.9, -1), (2.2, 1), (5.0, -2.2), (1.2, 0), (3.6, -1.5)]
        beira = [(1.8, 1.5), (3.6, -2.6), (0.2, 2.2), (3.0, -3.4), (0.6, 1.8), (3.0, -.8), (1.2, 2.6), (3.6, -2.8), (-.2, 1.2), (2.0, -1.8)]
        dentro = [(0, -2.5), (0, .5), (0, -3), (0, -1), (0, -2.8), (0, .2), (0, -2), (0, -.5), (0, -3.2), (0, -1.2)]
        R = [_secao_cunha(z0, 45, 3.0, 1.0, dx=.8), _secao_cunha(z0 + 3.5, 49.5, 4.6, 1.2, dx=.6),
             _secao_cunha(CUNHA_TOPO - 15, 55, 35.4, 4.0, irreg=frouxo),
             _secao_cunha(CUNHA_TOPO - 6, 55, 38, 5.0, irreg=flare), _secao_cunha(CUNHA_TOPO - .5, 53, 36.5, 5.0, irreg=beira),
             _secao_cunha(CUNHA_TOPO - 1.5, 33, 20, 4.0, irreg=dentro)]
        zona = lambda i, j: "cunha_ponta" if i == 0 else "cunha_face" if i < 2 else "cunha_cabeca"      # noqa: E731
        B.loft(M, "cunha", R, zona, lambda i, j: "corpo" if i < 3 else "topo", lambda i, j: "lados" if i < 4 else "topo", K,
               comp=[0, 3.6, 135, 145, 151, 163], de=7)
        B.tampa(M, "cunha", R[0], "cunha_ponta", "ponta", "ponta", K, (1, 0, 0), (0, 1, 0))
        B.tampa(M, "cunha", R[-1], "cunha_cabeca", "topo", "topo_meio", K, (1, 0, 0), (0, 1, 0))
        # lascas dobradas para fora na cabeça
        for x, y, gx, gy in ((-22, -19, -.35, -1), (17, -19.5, .25, -1), (27, 8, 1, .3), (-9, 19.5, -.2, 1)):
            z = CUNHA_TOPO - 5.0
            p = Vector((x, CUNHA_Y + y, z))
            fora = Vector((gx, gy, 0)).normalized()
            t = Vector((-fora.y, fora.x, 0))
            a, b_, c_ = p - t * 3.6 + Vector((0, 0, 3)), p + t * 3.4 + Vector((0, 0, 3.4)), p - fora * 1.0 - Vector((0, 0, 10))
            d = p + fora * 7.0 - Vector((0, 0, 3.5))
            for q in ((a, b_, d), (b_, c_, d), (c_, a, d)):
                M.f(f"lasca{x}", [tuple(v) for v in q], [(v.dot(t), v.z) for v in q], "cunha_cabeca", "lasca" + str(x), "lasca" + str(x), K)
    else:
        R = [_secao_cunha(z0, 47, 4, 0, n10=False), _secao_cunha(CUNHA_TOPO - 9, 55, 37, 0, n10=False),
             _secao_cunha(CUNHA_TOPO, 61, 43, 0, n10=False, irreg=[(0, 0), (0, -3), (0, 1), (0, -2)])]
        B.loft(M, "cunha", R, lambda i, j: "cunha_face" if i == 0 else "cunha_cabeca", lambda i, j: f"l{j}", "lados", K, de=3)
        B.tampa(M, "cunha", R[0], "cunha_ponta", "ponta", "ponta", K, (1, 0, 0), (0, 1, 0))
        B.tampa(M, "cunha", R[-1], "cunha_cabeca", "topo", "topo", K, (1, 0, 0), (0, 1, 0))

    # tira de couro de 10: volta no cinto, nó acima da cabeça e duas pontas que descem ao furo
    alt, esp = cinto
    zt, yb = -4 + alt + folga, esp + folga
    no = (0.0, CUNHA_Y + 1.0, CUNHA_TOPO + 10)
    h_furo = 0.5 * B.interp(FURO_Z, [CUNHA_TOPO - 90, CUNHA_TOPO - 15], [18.6, 35.4])
    yf, yt = CUNHA_Y - h_furo, CUNHA_Y + h_furo
    e2 = 1.0                                                # meia espessura da tira
    if cheia:
        volta = [(0.6, no[1] - 1.5, no[2] + 1), (0.4, -4.5, -10), (0, -2.0, 4), (0, -1.9, zt - 1), (0, yb - .3, zt - 1), (-.4, yb - .3, -4), (-.6, no[1] + 3, no[2] - 1)]
        frente = [(0.8, no[1] - 2, no[2] - 1), (1.2, yf - 6.0, CUNHA_TOPO - 2), (0.6, yf - 2.6, FURO_Z + 5), (0, yf + 5, FURO_Z - 6)]
        tras = [(-.8, no[1] + 2, no[2] - 1), (-1.0, yt + 5.6, CUNHA_TOPO - 1), (-.6, yt + 3.8, CUNHA_TOPO - 11), (0, yt - 3, FURO_Z)]
        for nome, cam in (("volta", volta), ("frente", frente), ("tras", tras)):
            A = B.tubo_no_caminho(cam, 5.0 * math.sqrt(2) * 0.96, 4, chato=0.21, largura_em=(1, 0, 0))
            B.loft(M, nome, A, "tira", lambda i, j: f"{'l' if j % 2 else 'q'}{j}", nome, C, de=3)
        # nó: a tira passada por cima dela mesma (um anel achatado) e uma ponta curta solta
        q = [(5.6, 0, 3.2), (6.0, -4.6, -.6), (3.0, -6.0, -4.0), (-4.0, -5.8, -3.2), (-6.0, -3.0, 1.4), (-4.6, 3.8, 3.8), (3.0, 4.4, 4.4)]
        ab = [tuple(Vector(no) + Vector((x, y, z))) for x, y, z in q]
        fundo = tuple(Vector(no) + Vector((0, 5.0, -3)))
        topo = tuple(Vector(no) + Vector((0, -2.0, 6.0)))
        frente_ = tuple(Vector(no) + Vector((.4, -7.4, .8)))
        for i in range(len(ab)):
            a, b_ = ab[i], ab[(i + 1) % len(ab)]
            meio = frente_ if i in (0, 1, 2, 3) else topo
            B.tris(M, "no", ((a, b_, meio), (a, b_, fundo)), "no", "no", f"no{i}", C)
        B.tris(M, "no", ((frente_, ab[4], topo), (frente_, ab[0], topo)), "no", "no", "no_f", C)
        ponta = [(2.5, no[1] - 6, no[2] - 1), (8.5, no[1] - 9.5, no[2] - 9), (10.5, no[1] - 14.8, no[2] - 21)]
        A = B.tubo_no_caminho(ponta, [5, 5.4, 4.2], 4, chato=0.25, largura_em=(1, .25, .2))
        B.loft(M, "pt", A, "tira", lambda i, j: f"l{j}", "pt", C, de=3)
        B.tampa(M, "pt", A[-1], "tira", "fim", "pt_fim", C, (1, 0, 0), (0, 1, 0))
    else:
        # as duas pernas da tira num corpo só, que o cinto atravessa por dentro; e a perna da frente até o furo
        R = [[(-w, y0, z), (w, y0, z), (w, y1, z), (-w, y1, z)] for w, y0, y1, z in
             ((5, CUNHA_Y - 4, CUNHA_Y + 5, CUNHA_TOPO - 2), (5, -2.5, yb, -7), (5, -2.5, yb, zt))]
        B.loft(M, "volta", R, "tira", lambda i, j: f"l{j}", "volta", C, de=2)
        B.tampa(M, "volta", R[-1], "tira", "fim", "volta_topo", C, (1, 0, 0), (0, 1, 0))
        P, Q = [[(x, yf + d, z) for x in (-5, 5)] for d, z in ((8, CUNHA_TOPO + 7), (-5, CUNHA_TOPO + 1))], [(x, yf + 1, FURO_Z - 4) for x in (-5, 5)]
        P.append(Q)
        M.fixas.add("frente")
        for i in range(2):
            q = (P[i][1], P[i][0], P[i + 1][0], P[i + 1][1])
            M.f("frente", q, [(p[0], (0, 18, 46)[i + (k > 1)]) for k, p in enumerate(q)], "tira", "tira", "frente", C)
    return B.montar(M, "cunha", _mats(m, K, C), ZONAS, forte=("cunha_face",))


# ==========================================================================
# Fivela
# ==========================================================================

def fivela(versao="cheia", m=None):
    """Argola de ferro Ø 46, arame de 6, com o pino enrolado nela. Uma malha: `ferro`."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    M = B.Malha()
    n, k = (16, 6) if cheia else (8, 3)
    R0, r = 20.0, 3.0
    aneis = []
    for i in range(n):
        a = 2 * math.pi * i / n
        solda = math.exp(-((math.remainder(a - 1.9, 2 * math.pi)) / 0.30) ** 2) if cheia else 0  # a emenda da forja, mais grossa
        gasto = 0.35 * math.exp(-((math.remainder(a, 2 * math.pi)) / 0.35) ** 2) if cheia else 0  # onde o pino bate
        R = R0 * (1 + 0.022 * math.cos(2 * a + .5) * cheia)
        cx, cz = R * math.cos(a), R * math.sin(a)
        rr = r + 0.55 * solda - gasto + 0.12 * math.sin(5 * a) * cheia
        an = []
        for j in range(k):
            b = 2 * math.pi * (j + .5) / k
            an.append((cx + rr * math.cos(b) * math.cos(a), -r + 0.86 * rr * math.sin(b), cz + rr * math.cos(b) * math.sin(a)))
        aneis.append(an)
    aneis.append(aneis[0])
    comp = [2 * math.pi * R0 * i / n for i in range(n + 1)]
    B.loft(M, "argola", aneis, "argola", "argola", lambda i, j: f"argola{i * 2 // n}", "ferro", comp=comp)
    if cheia:
        # pino: nasce achatado, dá a volta no arame (lado -X) e apoia a ponta no arame de +X
        cam = [(-17.2, -.2, 0), (-20.6, .6, 0), (-24.2, -2.4, 0), (-22.4, -6.6, .1), (-17.2, -7.4, .2), (0, -7.0, .6), (15, -7.0, .3), (23.8, -7.2, 0)]
        A = B.tubo_no_caminho(cam, [2.2, 2.7, 2.9, 3.0, 3.0, 2.6, 2.2, 1.5], 4, chato=0.72, largura_em=(0, 0, 1))
        B.loft(M, "pino", A, "pino", "pino", "pino", "ferro")
        B.tampa(M, "pino", A[-1], "pino", "ponta", "pino_p", "ferro", (0, 1, 0), (0, 0, 1))
        B.tampa(M, "pino", A[0], "pino", "ponta0", "pino_0", "ferro", (0, 1, 0), (0, 0, 1))
    else:
        A = [[(x, -4.4, 2.6 * e), (x, -7.2, 0), (x, -4.4, -2.6 * e)] for x, e in ((-23.4, 1), (23.6, .7))]
        B.loft(M, "pino", A, "pino", lambda i, j: f"p{j}", "pino", "ferro")
    return B.montar(M, "fivela", _mats(m, "ferro"), ZONAS)


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final): campos em props_base.campos
# ==========================================================================

def pintor_machado(c):
    d = carregar_design(AQUI)["cores_pintadas"]
    loc, zona, mat = c["loc"], c["zona"], c["mat"]
    Z = ZONAS
    s, x = loc[:, 2] + ORIGEM_S, loc[:, 0]
    N = len(s)
    cor, rug, met, h = np.zeros((N, 3), np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)

    w = mat == "madeira"
    L = loc[w]
    tom, rel = B.veio(L, 3)
    pega_ = B.suave(PEGA[0] - 45, PEGA[0] + 30, s[w]) * B.suave(PEGA[1] + 45, PEGA[1] - 40, s[w])
    pega_ *= 0.72 + 0.28 * B.ruido(L, 60, 21, 3)
    for centro, meia in ((110, 60), (610, 60)):             # as duas palmas da pose parada: mais escuro ainda
        pega_ += 0.30 * np.exp(-((s[w] - centro) / meia) ** 2)
    pega_ = np.clip(pega_, 0, 1.15)
    base = B.tinta(np.broadcast_to(B.lin(d["madeira"]["cabo"]), (w.sum(), 3)), B.lin(d["madeira"]["pega"]) * 0.74, pega_)
    base = base * (1 + 0.20 * tom + 0.10 * B.ruido(L, 70, 5, 3))[:, None]
    topo = zona[w] == Z["cabo_ponta"]
    base[topo] *= (0.70 + 0.05 * tom[topo])[:, None]                         # madeira cortada no topo: mais escura
    base *= (1 - 0.45 * B.suave(700, 768, s[w]) * B.suave(842, 760, s[w]))[:, None]   # sujo de ferro junto ao olho
    tal = zona[w] == Z["talho"]
    base[tal] = B.lin("#5A3F26") * 0.8
    base *= (1 - 0.30 * B.suave(14, 0, s[w]))[:, None]                       # o pé, encardido do chão
    cor[w], rug[w] = base, np.clip(0.78 - 0.32 * np.clip(pega_, 0, 1) + 0.06 * tom, .42, .9)
    h[w] = rel * (1 - 0.65 * np.clip(pega_, 0, 1)) + 0.10 * B.ruido(L, 16, 8, 2)

    f = ~w
    L, S, U = loc[f], s[f], -loc[f][:, 1] + _flecha(ORIGEM_S)
    nx = np.abs(c["nrm"][f][:, 0])
    mart, borda = B.martelado(L, 18, 0.6)
    fino = B.ruido(L, 2.2, 31, 3)
    manchas = B.ruido(L, 32, 33, 4)
    C, R, Mt, H = np.zeros((f.sum(), 3), np.float32), np.zeros(f.sum(), np.float32), np.ones(f.sum(), np.float32), np.zeros(f.sum(), np.float32)

    ol = mat[f] == "ferro__olho"
    q = np.broadcast_to(B.lin(d["ferro"]["olho"]), (f.sum(), 3))
    escuro = np.clip(0.18 * borda + 0.55 * manchas + 0.12 * fino + 0.8 * B.suave(14, 0, np.abs(S - 757)) * (np.abs(U) < 34), 0, 1)
    C[:] = B.tinta(q, B.lin("#4A4746"), 0.75 * escuro)
    R[:] = 0.48 + 0.12 * escuro + 0.05 * manchas + 0.03 * fino
    Mt[:] = 0.92
    H[:] = mart + 0.05 * fino
    bate = zona[f] == Z["talao"]
    k = bate * B.suave(-49, -53.5, U) * (0.75 + 0.25 * fino)                  # talão batido: claro e liso
    C[:] = B.tinta(C, B.lin(d["ferro"]["aco"]), np.clip(k, 0, 1))
    R[:] -= 0.17 * k
    H[:] += k * 0.5 * B.ruido(L, 7, 41, 2)

    # aço, com a sombra e a rebarba da solda dos dois lados da linha torta
    so = zona[f] == Z["solda"]
    ac = mat[f] == "ferro__aco"
    risco = B.ruido(np.stack([U * 1.0, S, x[f]], -1), 0.9, 51, 2, (1, 30, 1))      # pedra: paralelo ao fio
    risco_ob = B.ruido(np.stack([U + 0.5 * S, S - .5 * U, x[f]], -1), 1.0, 52, 2, (1, 24, 1))
    perto = B.suave(118, 134, U)
    C[ac] = B.tinta(np.broadcast_to(B.lin(d["ferro"]["aco"]), (ac.sum(), 3)), B.lin("#77787B"),
                    np.clip(0.30 + 0.35 * manchas - 0.5 * perto + 0.10 * risco_ob, 0, 1)[ac])
    R[ac] = (0.27 + 0.05 * risco_ob + 0.05 * manchas - 0.03 * perto)[ac]
    Mt[ac] = 1.0
    H[ac] = (0.35 * mart * (1 - 0.9 * perto) + 0.022 * risco_ob + 0.45 * B.ruido(L, 34, 58, 2))[ac]
    C[so] = B.tinta(C[so], B.lin("#3A3634"), np.clip(0.55 + 0.5 * manchas[so], 0, 1))
    R[so] = 0.60
    bi = mat[f] == "ferro__fio"
    C[bi] = B.lin(d["ferro"]["fio"]) * (1 + 0.05 * risco[bi])[:, None]
    R[bi], Mt[bi], H[bi] = 0.16 + 0.045 * risco[bi], 1.0, 0.012 * risco[bi]
    # afiado à mão: o bisel é levemente abaulado, e a pedra não tirou o mesmo em todo lugar
    v = np.clip((FIO_U - FLECHA_FIO * np.abs((S - FIO0) / (FIO1 - FIO0) * 2 - 1) ** 2.2 - U) / BISEL, 0, 1)
    H[bi] += (0.34 * 4 * v * (1 - v) + 0.16 * B.ruido(L, 26, 57, 2))[bi]
    cor[f], rug[f], met[f], h[f] = C, R, Mt, H
    return np.clip(cor, 0, 1), np.clip(rug, .1, .95), met, h


def pintor_cunha(c):
    d = carregar_design(AQUI)["cores_pintadas"]
    loc, zona = c["loc"], c["zona"]
    N = len(loc)
    cor, rug, met, h = np.zeros((N, 3), np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)
    w = c["mat"] == "madeira__carvalho"
    L = loc[w]
    z = L[:, 2] - (CUNHA_TOPO - CUNHA_COMP)                  # 0 na ponta, 150 no topo
    tom, rel = B.veio(L, 13, 2.6, 18)
    cab = np.clip(B.suave(118, 143, z) + 0.25 * B.ruido(L, 9, 15, 2, (1, 1, 4)) * B.suave(105, 130, z), 0, 1)
    base = B.tinta(np.broadcast_to(B.lin(d["madeira"]["cunha"]) * .85, (w.sum(), 3)), B.lin(d["madeira"]["cunha_cabeca"]) * .9, cab)
    fibra = B.ruido(L, 1.4, 17, 2, (1, 1, 14))
    base = base * (1 + (0.24 - 0.02 * cab) * tom + 0.16 * B.ruido(L, 30, 18, 3) + 0.32 * cab * fibra)[:, None]
    lustro = B.suave(118, 80, z) * (0.8 + 0.2 * B.ruido(L, 22, 19, 3))
    r = 0.70 - 0.25 * lustro + 0.18 * cab
    H = rel * (1 - 0.55 * lustro) + 0.55 * cab * fibra
    # riscos de entrar na madeira, ao longo da cunha; e os três talhos de faca
    ris = B.suave(0.62, 0.8, B.ruido(L, 1.6, 23, 1, (1, 1, 30))) * lustro
    base *= (1 + 0.25 * ris)[:, None]
    fr = L[:, 1] < CUNHA_Y - 1
    for i, z0 in enumerate((84.0, 92.5, 100.0)):
        dd = np.abs(z - z0 - (L[:, 0] - 2) * (0.10, -0.06, 0.13)[i])
        folha = np.clip(1 - (np.abs(L[:, 0] - 2 - (1, -1.5, .5)[i]) / (12, 13.5, 11)[i]) ** 2, 0, 1)      # fundo no meio, some nas pontas
        v = np.clip(1 - dd / np.maximum(1.7 * folha, .05), 0, 1) * folha * fr
        H = H - 1.5 * v
        base = B.tinta(base, B.lin("#33231A"), 0.85 * v)
    furo = np.hypot(L[:, 0], L[:, 2] - FURO_Z) + 100 * (np.abs(L[:, 1] - CUNHA_Y) < 8)
    k = B.suave(7.0, 5.2, furo)
    base, H = B.tinta(base, B.lin("#1E150F"), 0.9 * k), H - 1.5 * k
    cor[w], rug[w], h[w] = base, r, H
    cor[~w], rug[~w], h[~w] = B.couro(loc[~w], d["couro"])
    return np.clip(cor, 0, 1), np.clip(rug, .3, .98), met, h


def pintor_fivela(c):
    L = c["loc"]
    mart, borda = B.martelado(L, 7, 0.35, 71)
    m, f = B.ruido(L, 9, 72, 3), B.ruido(L, 1.2, 73, 2)
    cor = B.tinta(np.broadcast_to(B.lin("#8F9092"), (len(L), 3)), B.lin("#4A4746"), np.clip(0.30 + 0.5 * m + 0.4 * borda, 0, 1))
    alto = B.suave(-4.6, -6.0, L[:, 1])                      # o que roça na roupa e na mão fica claro
    cor = B.tinta(cor, B.lin("#A3A5A7"), 0.75 * alto)
    return cor, 0.46 - 0.16 * alto + 0.08 * m + 0.03 * f, np.ones(len(L), np.float32), mart + 0.03 * f


PROPS = {"machado": (machado, pintor_machado, 1024, "sec_arma"), "cunha": (cunha, pintor_cunha, 512, "sec_cunha"),
         "fivela": (fivela, pintor_fivela, 256, "mixamorig:Hips")}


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
        props_folha.estevao(sys.modules["__main__"], AQUI, [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    for nome in PROPS:
        for v, arq in (("cheia", nome), ("leve", nome + "_leve")):
            preparar_cena()
            o = pintado(nome, v)
            B.exportar(o, AQUI / "props" / f"{arq}.glb")
            print(f"[estevao] {arq}: {o['triangulos']} triângulos, {B.conferir(o)}")
