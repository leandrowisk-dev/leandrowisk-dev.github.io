"""Prop do Lacaio do Ermo (setor Props): a roçadoura. Ver props.md.

    import props
    ob = props.rocadoura("cheia", m)      # ou "leve"; `m` = materiais da paleta

Devolve UMA malha chamada `rocadoura`, já com UV, normais e os materiais `madeira` e `ferro`.

Referencial do prop (metros)
    origem = eixo do cabo no centro da palma DIREITA na pose parada (1160 mm da ponta de baixo)
    +Z     = ao longo do cabo, da ponta de baixo para a lâmina
    -Y     = para onde o bico aponta (a frente do personagem); o gancho sai em +Y
    ±X     = as duas faces da lâmina; +X é a face de cima na pose parada (emenda e cravo)
É o mesmo referencial do osso `sec_arma`: presa nele com matriz identidade, está no lugar.

No texto e nas tabelas, `s` é a distância em mm a partir da ponta de baixo do cabo (0 a 1640) e
`u` é a distância do eixo para a frente (u = -Y).
"""
import math
import pathlib
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
from blender_lib import carregar_design, materiais_da_paleta  # noqa: E402

# ==========================================================================
# Medidas do design (mm)
# ==========================================================================
TOTAL = 1640.0
CABO = 1280.0                       # os 90 finais ficam dentro do encaixe
CABO_U, CABO_X = 34.0, 30.0         # seção oval; o eixo maior fica no plano da lâmina
FLECHA = 12.0                       # curva leve do cabo, para trás (u negativo)
ENC0, ENC1 = 1190.0, 1300.0         # encaixe
ENC_D0, ENC_D1 = 42.0, 36.0
EMENDA = 3.0
CURVA0 = 1510.0                     # a curva ocupa os últimos 130
RAIO, FECHA = 95.0, 70.0            # raio por dentro e ângulo final do bico
BICO, GANCHO_SAI, GANCHO_COMP = 78.0, 26.0, 48.0
GANCHO_S = ENC1 + 95.0
ESP_COSTAS, ESP_FIO = 7.0, 1.5
FIO = 9.0                           # largura da faixa afiada

# Contorno: costas em u = -33, fio em u = +37 (70 no meio). As costas da curva são um quarto de
# elipse que começa em s = 1510 e tem o topo em s = 1640; o arco do fio começa em ARCO0. ARCO0 e
# TOPO_U são a solução de: largura 45 a 35° do arco, e o bico exatamente sobre a elipse.
COSTAS_U, FIO_U = 33.0, 37.0
ARCO0, TOPO_U = 1538.2, 79.0        # refinados por _resolver_curva()
RETA_BICO = (BICO - RAIO * (1 - math.cos(math.radians(FECHA)))) / math.sin(math.radians(FECHA))

ORIGEM_S = 1160.0

# Centro da palma ao longo do cabo (mm da ponta de baixo), por pose
PEGAS = {
    "parado": {"esquerda": 1020.0, "direita": 1160.0},
    "andar_correr": {"esquerda": 400.0, "direita": 950.0},
    "ataque": {"esquerda": 300.0, "direita": 780.0},
}

# "zona" (atributo inteiro por face), para o setor de Materiais pintar sem adivinhar
ZONAS = {"cabo": 0, "cabo_ponta": 1, "encaixe": 2, "emenda": 3, "cravo": 4,
         "lamina": 5, "fio": 6, "costas": 7, "escondido": 8}

# Blocos do atlas (fração de 1024): madeira 5%, ferro 7%. Saem empilhados em (0,0)-(0,25; 0,48).
BLOCO_UV = {"madeira": (0.0, 0.0, 256 / 1024, 205 / 1024),
            "ferro": (0.0, 205 / 1024, 256 / 1024, 287 / 1024)}     # u0, v0, largura, altura


# ==========================================================================
# Pegas e pose
# ==========================================================================

def _flecha(s):
    """Desvio do eixo do cabo (mm, em u). Zero nas duas pontas e reto dentro do encaixe."""
    t = min(max(s / ENC0, 0.0), 1.0)
    return -FLECHA * t * (1 - t) ** 2 / (4 / 27)


def ponto(s, u=0.0, x=0.0):
    """(s, u, x) em mm -> ponto no referencial do prop, em metros."""
    return Vector((x, -u, s - ORIGEM_S)) / 1000


def pega(pose, mao):
    """Centro da palma no referencial do prop (m), sobre o eixo real (curvo) do cabo."""
    s = PEGAS[pose][mao]
    return ponto(s, _flecha(s))


PEGAS_LOCAL = {p: {m: tuple(pega(p, m)) for m in v} for p, v in PEGAS.items()}


def matriz_na_pose(ponta_mm=(680, -240, 0), lamina_mm=(-460, -240, 1180), frente=(0, -1, 0)):
    """Prop -> mundo, com a ponta do cabo e a direção da lâmina dadas (padrão: pose parada)."""
    a, b = Vector(ponta_mm) / 1000, Vector(lamina_mm) / 1000
    z = (b - a).normalized()
    y = -Vector(frente)
    y = (y - y.dot(z) * z).normalized()
    mt = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    mt.translation = a + z * (ORIGEM_S / 1000)
    return mt


def posicionar(ob, arm, osso="sec_arma", mt=None):
    """
    Leva o prop ao lugar no DESCANSO por `mt` (prop -> mundo) e o prende 100% em `osso`.
    Sem `mt`, usa a cabeça e os eixos do osso (o `sec_arma` nasce com os eixos do prop).
    """
    if mt is None:
        mt = arm.matrix_world @ arm.data.bones[osso].matrix_local
    ob.data.transform(mt)
    ob.data.update()
    for g in list(ob.vertex_groups):
        ob.vertex_groups.remove(g)
    ob.vertex_groups.new(name=osso).add(range(len(ob.data.vertices)), 1.0, "REPLACE")
    if not any(md.type == "ARMATURE" for md in ob.modifiers):
        ob.modifiers.new("Armature", "ARMATURE").object = arm
    ob.parent = arm
    ob.matrix_parent_inverse = arm.matrix_world.inverted()
    return ob


# ==========================================================================
# Construtor: vértices soldados por posição, faces com grupo de suavização, zona e UV em mm
# ==========================================================================

class _Malha:
    def __init__(self):
        self.verts, self.idx, self.faces = [], {}, []

    def v(self, parte, s, u, x):
        k = (parte, round(s, 3), round(u, 3), round(x, 3))
        if k not in self.idx:
            self.idx[k] = len(self.verts)
            self.verts.append(ponto(s, u, x))
        return self.idx[k]

    def f(self, vs, uvs, zona, grupo, ilha, mat):
        """Descarta vértices repetidos (onde duas linhas se encontram o quad vira triângulo)."""
        vv, tt = [], []
        for a, t in zip(vs, uvs):
            if a not in vv:
                vv.append(a)
                tt.append(t)
        if len(vv) >= 3:
            self.faces.append((vv, tt, zona, grupo, ilha, mat))


def _ziper(P, Q):
    """Triângulos entre duas polilinhas com número diferente de pontos, pela diagonal mais curta."""
    i = j = 0
    out = []
    while i < len(P) - 1 or j < len(Q) - 1:
        if j == len(Q) - 1:
            anda_p = True
        elif i == len(P) - 1:
            anda_p = False
        else:
            anda_p = math.dist(P[i + 1], Q[j]) <= math.dist(P[i], Q[j + 1])
        if anda_p:
            out.append((("P", i), ("P", i + 1), ("Q", j)))
            i += 1
        else:
            out.append((("P", i), ("Q", j + 1), ("Q", j)))
            j += 1
    return out


# ==========================================================================
# Cabo
# ==========================================================================

def _cabo(M, lados, aneis, nos, cortes):
    ru, rx = CABO_U / 2, CABO_X / 2
    ang = [2 * math.pi * k / lados for k in range(lados)]
    cx = 1 / max(abs(math.sin(a)) for a in ang)       # a largura em X fica exata com qualquer nº de lados
    # a costura do UV cai embaixo na pose parada (-X): o vértice de menor sen
    k0 = min(range(lados), key=lambda k: math.sin(ang[k]))
    ordem = [(k0 + i) % lados for i in range(lados + 1)]
    per = math.pi * (3 * (ru + rx) - math.sqrt((3 * ru + rx) * (ru + 3 * rx)))

    def anel(s, esc):
        out = []
        for a in ang:
            r = 0.0
            for s0, meia, fase, alt in nos:                  # nó: calombo de um lado só
                d = abs(s - s0) / meia
                if d < 1:
                    da = (a - fase + math.pi) % (2 * math.pi) - math.pi
                    r += alt * (1 - d * d) * math.exp(-(da / 0.75) ** 2)
            out.append((s, _flecha(s) + math.cos(a) * (ru * esc + r), math.sin(a) * cx * (rx * esc + r)))
        return out

    R = [anel(s, e) for s, e in aneis]
    ids = [[M.v("cabo", *p) for p in r] for r in R]
    for i in range(len(R) - 1):
        s0, s1 = aneis[i][0], aneis[i + 1][0]
        parte = sum(1 for c in cortes if (s0 + s1) / 2 > c)
        escondido = s0 >= ENC0
        for j in range(lados):
            a, b = ordem[j], ordem[j + 1]
            ua, ub = per * j / lados, per * (j + 1) / lados
            M.f((ids[i][a], ids[i][b], ids[i + 1][b], ids[i + 1][a]),
                ((ua, s0), (ub, s0), (ub, s1), (ua, s1)),
                "escondido" if escondido else "cabo", "cabo", f"cabo{'_dentro' if escondido else parte}",
                "madeira")
    for i, zona, ilha in ((0, "cabo_ponta", "cabo_pe"), (len(R) - 1, "escondido", "cabo_topo")):
        M.f(ids[i], [(p[1], p[2]) for p in R[i]], zona, ilha, ilha, "madeira")


# ==========================================================================
# Encaixe: tubo de chapa dobrada, emenda aberta, e o pescoço que achata e entra na lâmina
# ==========================================================================

def _raio_enc(s):
    return (ENC_D0 + (ENC_D1 - ENC_D0) * (s - ENC0) / (ENC1 - ENC0)) / 2


def _encaixe_aberto(M, n):
    """n = segmentos da chapa; a emenda é a coluna que falta, virada para +X e um pouco para trás."""
    fim = 1282.0                                       # onde a emenda acaba (fundo do furo)
    fase = math.radians(122)                           # 90° = +X; mais que isso = para as costas

    def angs(r):
        meia = math.asin(EMENDA / 2 / r)
        a0, a1 = fase + meia, fase + 2 * math.pi - meia
        return [a0 + (a1 - a0) * k / n for k in range(n + 1)]

    def anel(s, ru, rx, r_ang=None):
        return [(s, ru * math.cos(a), rx * math.sin(a)) for a in angs(r_ang or ru)]

    ext = [anel(s, _raio_enc(s) * 1.015, _raio_enc(s) * 1.015) for s in (ENC0, fim, ENC1)] + [
           anel(1315, 18.5, 9.5), anel(1345, 13.0, 1.5)]         # pescoço: some dentro da chapa
    inte = [anel(ENC0, 17.7, 16.6), anel(fim, 15.6, 14.6)]
    I = [[M.v("enc", *p) for p in r] for r in ext]
    J = [[M.v("enc", *p) for p in r] for r in inte]

    def per(r):
        ac = [0.0]
        for a, b in zip(r, r[1:]):
            ac.append(ac[-1] + math.dist(a, b))
        return [c - ac[-1] / 2 for c in ac]

    P = [per(r) for r in ext]
    V = [ENC0, fim, ENC1, 1315 + 3, 1345 + 7]                    # comprimento real da superfície
    for i in range(4):
        for k in range(n):
            M.f((I[i][k], I[i][k + 1], I[i + 1][k + 1], I[i + 1][k]),
                ((P[i][k], V[i]), (P[i][k + 1], V[i]), (P[i + 1][k + 1], V[i + 1]), (P[i + 1][k], V[i + 1])),
                "encaixe", "tubo", "encaixe", "ferro")
        if i:                                                    # acima da emenda o tubo é fechado
            a, b, c, d = P[i][n], P[i][n] + EMENDA, P[i + 1][n] + EMENDA, P[i + 1][n]
            M.f((I[i][n], I[i][0], I[i + 1][0], I[i + 1][n]),
                ((a, V[i]), (b, V[i]), (c, V[i + 1]), (d, V[i + 1])), "encaixe", "tubo", "encaixe", "ferro")
    M.f(I[4], [(p[1], p[2]) for p in ext[4]], "escondido", "topo", "enc_topo", "ferro")
    for k in range(n):                                           # boca (espessura da chapa) e furo
        M.f((I[0][k], I[0][k + 1], J[0][k + 1], J[0][k]),
            ((P[0][k], V[0]), (P[0][k + 1], V[0]), (P[0][k + 1], V[0] - 3.6), (P[0][k], V[0] - 3.6)),
            "encaixe", "boca", "encaixe", "ferro")
        M.f((J[0][k], J[0][k + 1], J[1][k + 1], J[1][k]),
            ((P[0][k], 0), (P[0][k + 1], 0), (P[0][k + 1], 92), (P[0][k], 92)),
            "escondido", "furo", "enc_furo", "ferro")
    for k, lado, g in ((0, -1, "ea"), (n, 1, "eb")):             # as duas paredes da emenda
        M.f((I[0][k], I[1][k], J[1][k], J[0][k]),
            ((P[0][k], V[0]), (P[1][k], V[1]), (P[1][k] + lado * 3.5, V[1]), (P[0][k] + lado * 3.5, V[0])),
            "emenda", g, "encaixe", "ferro")
    M.f((I[1][n], I[1][0], J[1][0], J[1][n]), ((0, 0), (3, 0), (3, 3.5), (0, 3.5)),
        "emenda", "fim", "enc_fim", "ferro")
    M.f(J[1], [(p[1], p[2]) for p in inte[1]], "escondido", "fundo", "enc_fundo", "ferro")


def _encaixe_simples(M, lados):
    """Leve: tronco fechado; o cabo entra pela boca. A emenda vai na textura."""
    ang = [2 * math.pi * (k + 0.5) / lados for k in range(lados)]
    c = 1 / math.cos(math.pi / lados)
    seg = [(ENC0, 21, 21), (ENC1, 18, 18), (1342, 14, 1.5)]
    R = [[(s, ru * c * math.cos(a), rx * c * math.sin(a)) for a in ang] for s, ru, rx in seg]
    I = [[M.v("enc", *p) for p in r] for r in R]
    k0 = min(range(lados), key=lambda k: math.sin(ang[k]))
    P = []
    for r in R:
        ac = [0.0]
        for j in range(lados):
            ac.append(ac[-1] + math.dist(r[(k0 + j) % lados], r[(k0 + j + 1) % lados]))
        P.append([c - ac[-1] / 2 for c in ac])
    V = [0, 110, 157]
    for i in range(2):
        for j in range(lados):
            a, b = (k0 + j) % lados, (k0 + j + 1) % lados
            M.f((I[i][a], I[i][b], I[i + 1][b], I[i + 1][a]),
                ((P[i][j], V[i]), (P[i][j + 1], V[i]), (P[i + 1][j + 1], V[i + 1]), (P[i + 1][j], V[i + 1])),
                "encaixe", "tubo", "encaixe", "ferro")
    M.f(I[0], [(p[1], p[2]) for p in R[0]], "encaixe", "boca", "enc_boca", "ferro")
    M.f(I[2], [(p[1], p[2]) for p in R[2]], "escondido", "topo", "enc_topo", "ferro")


def _cravo(M, lados=6):
    """Cabeça de cravo batido, na face +X, à frente da emenda."""
    s0, a = 1226.0, math.radians(68)
    r = _raio_enc(s0)
    eixo_u, eixo_x = math.cos(a), math.sin(a)
    aneis = [(5.0, -1.6), (4.6, 1.4), (2.6, 2.7)]                # raio, altura sobre a chapa
    P = []
    for raio, h in aneis:
        anel = []
        for k in range(lados):
            b = 2 * math.pi * k / lados + 0.3
            ds, dt = raio * math.cos(b), raio * 0.94 * math.sin(b)
            anel.append((s0 + ds, eixo_u * (r + h) - eixo_x * dt, eixo_x * (r + h) + eixo_u * dt))
        P.append([M.v("cravo", *p) for p in anel])
    uv = [[(e * math.cos(2 * math.pi * k / lados), e * math.sin(2 * math.pi * k / lados))
           for k in range(lados + 1)] for e in (8.0, 5.0, 2.8)]
    for i in range(2):
        for k in range(lados):
            q = (k + 1) % lados
            M.f((P[i][k], P[i][q], P[i + 1][q], P[i + 1][k]),
                (uv[i][k], uv[i][k + 1], uv[i + 1][k + 1], uv[i + 1][k]), "cravo", "cravo", "cravo", "ferro")
    M.f(P[2], uv[2][:lados], "cravo", "cravo", "cravo", "ferro")
    M.f(P[0], uv[0][:lados], "escondido", "cravo_base", "cravo_base", "ferro")


# ==========================================================================
# Lâmina e gancho
# ==========================================================================

def _resolver_curva():
    """(ARCO0, TOPO_U): largura 45 a 35° do arco e bico sobre a elipse das costas."""
    c, sn = math.cos(math.radians(35)), math.sin(math.radians(35))
    f70 = math.radians(FECHA)

    def topo(st):
        u = FIO_U + RAIO * (1 - c) - 45 * c
        k = math.sqrt(1 - ((st + (RAIO + 45) * sn - CURVA0) / (TOTAL - CURVA0)) ** 2)
        return (u + COSTAS_U * k) / (1 - k)

    def erro(st):
        tu = topo(st)
        s = st + RAIO * math.sin(f70) + RETA_BICO * math.cos(f70)
        return tu + (tu + COSTAS_U) * math.sqrt(1 - ((s - CURVA0) / (TOTAL - CURVA0)) ** 2) - (FIO_U + BICO)

    a, b = 1530.0, 1545.0
    for _ in range(50):
        m = (a + b) / 2
        a, b = (a, m) if erro(a) * erro(m) <= 0 else (m, b)
    return a, topo(a)


def _contornos(cheia):
    """
    Três polilinhas (u, s) da base ao bico: fio, divisa da faixa afiada e costas; e o gancho.
    A divisa começa e acaba sobre o fio, para a faixa nascer e morrer em ponta.
    """
    arco0, topo_u = _resolver_curva()
    bico = (FIO_U + BICO, arco0 + RAIO * math.sin(math.radians(FECHA)) + RETA_BICO * math.cos(math.radians(FECHA)))

    def reto_fio(s):                                   # 31 na base, 37 no meio, e daí reto
        t = min((s - 1300) / 170, 1)
        return 31 + 6 * math.sin(t * math.pi / 2)

    def reto_costas(s):
        return -(31 + 2 * min((s - 1300) / 170, 1))

    na = 10 if cheia else 7
    arco = [(FIO_U + RAIO * (1 - math.cos(t)), arco0 + RAIO * math.sin(t), t)
            for t in (math.radians(FECHA) * k / na for k in range(na + 1))]

    ombro = [(14, 1287), (23, 1292.5)] if cheia else [(14, 1290)]
    fio = ombro + [(31, 1300)]
    if cheia:
        fio += [(reto_fio(1312), 1312)]
        for s0, fundo, l0, l1 in ((1361, 2.2, 5, 6), (1452, 3.0, 5, 8)):      # dentes rasos
            fio += [(reto_fio(s0 - l0), s0 - l0), (reto_fio(s0) - fundo, s0), (reto_fio(s0 + l1), s0 + l1)]
        fio += [(FIO_U, 1500)]
    else:
        fio += [(reto_fio(1314), 1314), (reto_fio(1395), 1395), (FIO_U, 1470)]
    fio += [(a[0], a[1]) for a in arco] + [bico]

    # divisa: a FIO para dentro do fio (ignora os dentes); perto do bico acompanha a largura
    div = [(31, 1300)] + [(reto_fio(s) - FIO, s) for s in ((1315, 1361, 1452, 1502) if cheia else (1318, 1395, 1470))]
    for u, s, t in arco:
        larg = FIO * (1 - max(0, (t - math.radians(48)) / math.radians(22)) * 0.38)
        div.append((u - larg * math.cos(t), s + larg * math.sin(t)))
    div.append(bico)

    ncos = 11 if cheia else 8
    fim = math.pi / 2 + math.asin((bico[0] - topo_u) / (topo_u + COSTAS_U))
    costas = [(-a, s) for a, s in ombro] + [(-31, 1300)]
    if cheia:
        costas.append((reto_costas(1345), 1345))
    g0, g1 = GANCHO_S + 13, GANCHO_S + GANCHO_COMP     # raiz do gancho nas costas
    raiz = [(reto_costas(g0), g0), (reto_costas(g1), g1)]
    costas += raiz + ([(-COSTAS_U, 1476)] if cheia else [])
    for k in range(ncos):
        t = fim * k / ncos
        costas.append((topo_u - (topo_u + COSTAS_U) * math.cos(t), CURVA0 + (TOTAL - CURVA0) * math.sin(t)))
    costas.append(bico)

    # gancho em (para fora, para cima): raiz de cima -> dorso -> ponta rombuda -> garganta -> raiz de baixo
    if cheia:
        g = [(2.2, 43.6), (8.5, 39.8), (17, 33.2), (23.6, 22.5), (26, 9), (25, 3.2), (20.8, 0), (16.8, 2.2), (15, 8), (14.4, 16.5), (11.2, 22), (6.6, 22.6), (2.6, 19)]
    else:
        g = [(3.5, 42), (17, 33), (24.5, 20), (26, 8), (23.3, 0), (18.3, 0.4), (15.5, 7), (12, 20), (5, 21.5)]
    base = reto_costas(GANCHO_S)
    gancho = [raiz[1]] + [(base - o, GANCHO_S + c) for o, c in g] + [raiz[0]]
    return fio, div, costas, gancho


def _recuar(pol, c_de):
    """Recuo de cada ponto de uma polilinha para dentro (à direita do sentido base -> bico das costas)."""
    out = []
    for i, p in enumerate(pol):
        c = c_de(i, p)
        if c <= 0:
            out.append(p)
            continue
        a, b = pol[max(i - 1, 0)], pol[min(i + 1, len(pol) - 1)]
        def nrm(q, r):
            d = math.dist(q, r) or 1
            return ((r[1] - q[1]) / d, -(r[0] - q[0]) / d)
        n0, n1 = (nrm(a, p) if a != p else nrm(p, b)), (nrm(p, b) if b != p else nrm(a, p))
        m = (n0[0] + n1[0], n0[1] + n1[1])
        l2 = m[0] ** 2 + m[1] ** 2
        k = min(2 / max(l2, 1e-6), 1.6)                # emenda em meia-esquadria, limitada
        out.append((p[0] + m[0] * c * k, p[1] + m[1] * c * k))
    return out


def _lamina(M, cheia):
    fio, div, costas, gancho = _contornos(cheia)
    bico = costas[-1]
    ig = costas.index(gancho[-1])                      # raiz de baixo; a de cima é ig + 1

    def h_costas(p):                                   # meia espessura: 3,5, afinando só no bico
        d = math.dist(p, bico)
        return ESP_FIO / 2 + (ESP_COSTAS - ESP_FIO) / 2 * min(d / 62, 1) ** 0.8

    def h_div(p):
        d = math.dist(p, bico)
        return ESP_FIO / 2 + (2.6 - ESP_FIO / 2) * min(d / 62, 1) ** 0.8

    def h_fio(p):
        if not cheia:
            return h_div(p) if p[1] <= 1300 else (0.0 if p != bico else ESP_FIO / 2)
        return h_div(p) if p[1] <= 1300 else ESP_FIO / 2

    def h_gancho(p):
        return ESP_COSTAS / 2 - 0.9 * min(max((costas[ig][0] - p[0]) / GANCHO_SAI, 0), 1)

    # chanfro das costas e do gancho: 1,2 (só na cheia); zero nas pontas, onde as linhas se juntam
    cz = 1.2 if cheia else 0.0
    ch_costas = lambda i, p: 0 if p == bico else min(cz, math.dist(p, bico) * 0.035)
    ch_gancho = lambda i, p: cz
    completo = costas[:ig] + list(reversed(gancho)) + costas[ig + 2:]       # base -> gancho -> bico
    gset = set(gancho[1:-1])
    rec = _recuar(completo, lambda i, p: ch_gancho(i, p) if p in gset else ch_costas(i, p))
    n0, ng = ig, len(gancho)
    rec_costas = rec[:n0] + [rec[n0], rec[n0 + ng - 1]] + rec[n0 + ng:]
    rec_gancho = rec[n0:n0 + ng]
    fora_h = [h_gancho(p) if p in gset else h_costas(p) for p in completo]
    lado_h = {q: h for q, h in zip(rec, fora_h)}

    for sx, nome in ((1, "face_a"), (-1, "face_b")):
        uv = (lambda p: (p[1], p[0])) if sx > 0 else (lambda p: (p[1], -p[0]))

        def q(p, h):
            return M.v("lam", p[1], p[0], sx * h)

        # corpo: entre as costas (recuadas) e [ombro + divisa]
        dentro = fio[:fio.index((31, 1300))] + div
        for tri in _ziper(rec_costas, dentro):
            pts = [(rec_costas if w == "P" else dentro)[i] for w, i in tri]
            hs = [lado_h[p] if w == "P" else h_div(p) for (w, i), p in zip(tri, pts)]
            M.f([q(p, h) for p, h in zip(pts, hs)], [uv(p) for p in pts], "lamina", "corpo", nome, "ferro")
        # gancho
        meio = max(range(len(gancho)), key=lambda i: -gancho[i][1])     # ponta rombuda
        dorso, garganta = rec_gancho[:meio + 1], rec_gancho[meio:][::-1]
        for tri in _ziper(dorso, garganta):
            pts = [(dorso if w == "P" else garganta)[i] for w, i in tri]
            M.f([q(p, lado_h[p]) for p in pts], [uv(p) for p in pts], "lamina", "corpo", nome, "ferro")
        # faixa afiada
        fi = fio[fio.index((31, 1300)):]
        for tri in _ziper(div, fi):
            pts = [(div if w == "P" else fi)[i] for w, i in tri]
            hs = [h_div(p) if w == "P" else h_fio(p) for (w, i), p in zip(tri, pts)]
            M.f([q(p, h) for p, h in zip(pts, hs)], [uv(p) for p in pts], "fio", "fio" + nome, nome, "ferro")
        # chanfro das costas e do gancho: na ilha da face, encostado no contorno
        if cz:
            for i in range(len(completo) - 1):
                a, b, c, d = rec[i], rec[i + 1], completo[i + 1], completo[i]
                ha, hb = fora_h[i], fora_h[i + 1]
                cb, ca = math.dist(b, c), math.dist(a, d)
                M.f((q(a, ha), q(b, hb), q(c, max(hb - min(cb, cz), 0.75)), q(d, max(ha - min(ca, cz), 0.75))),
                    (uv(a), uv(b), uv(c), uv(d)), "costas", "corpo", nome, "ferro")

    # fitas que fecham o contorno: costas + gancho, e o fio de 1,5
    def fita(pol, hs, zona, grupo, ilha):
        ac = 0.0
        for i in range(len(pol) - 1):
            a, b, ha, hb = pol[i], pol[i + 1], hs[i], hs[i + 1]
            d = math.dist(a, b)
            M.f((M.v("lam", a[1], a[0], ha), M.v("lam", b[1], b[0], hb),
                 M.v("lam", b[1], b[0], -hb), M.v("lam", a[1], a[0], -ha)),
                ((ac, ha), (ac + d, hb), (ac + d, -hb), (ac, -ha)), zona, grupo, ilha(i), "ferro")
            ac += d
    hc = []
    for p, r, h in zip(completo, rec, fora_h):
        c = math.dist(p, r)
        hc.append(max(h - min(c, cz), 0.75) if c else h)
    fita(completo, hc, "costas", "corpo" if cz else "costas",
         lambda i: "costas0" if i < n0 + ng - 1 else "costas1")
    fita(fio, [h_fio(p) for p in fio], "fio", "gume",
         lambda i: "gume0" if fio[i][1] < CURVA0 - 60 else "gume1")
    # fundo da chapa, dentro do pescoço
    a, b = completo[0], fio[0]
    ra, ha, hb = rec[0], hc[0], h_fio(b)
    H = fora_h[0]
    M.f((M.v("lam", a[1], a[0], ha), M.v("lam", a[1], a[0], -ha), M.v("lam", ra[1], ra[0], -H),
         M.v("lam", b[1], b[0], -hb), M.v("lam", b[1], b[0], hb), M.v("lam", ra[1], ra[0], H)),
        ((a[0], ha), (a[0], -ha), (ra[0], -H), (b[0], -hb), (b[0], hb), (ra[0], H)),
        "escondido", "fundo", "lam_fundo", "ferro")


# ==========================================================================
# Montagem: normais, quinas, UV
# ==========================================================================

def _normais(ob, grupos):
    """Quina viva entre grupos; dentro do grupo, normal ponderada por área e ângulo.
    As faces grandes da lâmina mandam, para a chapa ficar lisa e o brilho morar no chanfro."""
    me = ob.data
    zonas = me.attributes["zona"].data
    soma = {}
    for p, g in zip(me.polygons, grupos):
        vs = [me.vertices[i].co for i in p.vertices]
        n = len(vs)
        for k, vi in enumerate(p.vertices):
            a, b = vs[k - 1] - vs[k], vs[(k + 1) % n] - vs[k]
            w = a.angle(b, 0.0) * (p.area if g != "cabo" else 1.0) * (8 if zonas[p.index].value == ZONAS["lamina"] else 1)
            soma[(vi, g)] = soma.get((vi, g), Vector()) + p.normal * w
    faces_da_aresta = {}
    for p, g in zip(me.polygons, grupos):
        for ch in p.edge_keys:
            faces_da_aresta.setdefault(ch, set()).add(g)
    for p in me.polygons:
        p.use_smooth = True
    for e in me.edges:
        e.use_edge_sharp = len(faces_da_aresta[e.key]) > 1
    me.normals_split_custom_set([tuple(soma[(vi, g)].normalized())
                                 for p, g in zip(me.polygons, grupos) for vi in p.vertices])


def _empacotar(ob, ilhas, mats):
    """Empacota cada material no seu retângulo do atlas (ver BLOCO_UV), sem reescalar ilhas visíveis."""
    me = ob.data
    lay = me.uv_layers.active
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    for chave, (u0, v0, w, h) in BLOCO_UV.items():
        laces = [li for p, mt in zip(me.polygons, mats) if mt == chave for li in p.loop_indices]
        for li in laces:
            c = lay.data[li].uv
            lay.data[li].uv = (c.x / w, c.y / h)
        for p, mt in zip(me.polygons, mats):
            p.select = mt == chave
        bpy.context.scene.tool_settings.use_uv_select_sync = True
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.context.tool_settings.mesh_select_mode = (False, False, True)
        bpy.ops.uv.pack_islands(rotate=False, scale=True, margin_method="FRACTION", margin=0.012,
                                shape_method="CONCAVE")
        bpy.ops.object.mode_set(mode="OBJECT")
        lay = me.uv_layers.active
        for li in laces:
            c = lay.data[li].uv
            lay.data[li].uv = (u0 + c.x * w, v0 + c.y * h)
    for p in me.polygons:
        p.select = False


def rocadoura(versao="cheia", m=None, uv_origem=(0.0, 0.0)):
    """
    A roçadoura pronta: 1 malha, UV no bloco de 0,25 x 0,48 do atlas, materiais `madeira` e `ferro`.
    `m`: dicionário de materiais por chave da paleta (sem ele, nascem do design.json).
    `uv_origem`: desloca o bloco inteiro no atlas.
    Atributo de face "zona" (inteiro): ver ZONAS.
    """
    if versao not in ("cheia", "leve"):
        raise ValueError(f"versao = {versao!r}: use 'cheia' ou 'leve'")
    cheia = versao == "cheia"
    if m is None:
        d = carregar_design(AQUI)
        m = materiais_da_paleta({k: d["paleta"][k] for k in ("madeira", "ferro")}, d["materiais"])
    M = _Malha()
    if cheia:
        nos = [(190, 40, math.radians(60), 4.5), (615, 42, math.radians(200), 4.0)]
        _cabo(M, 10, [(0, 0.86), (4, 1), (150, 1), (188, 1), (230, 1), (400, 1), (573, 1), (612, 1), (657, 1),
                      (800, 1), (1194, 1), (CABO, 0.87)], nos, (400, 800))
        _encaixe_aberto(M, 10)
        _cravo(M)
    else:
        nos = [(190, 60, math.radians(60), 4.5), (615, 60, math.radians(180), 4.0)]
        _cabo(M, 6, [(0, 1), (190, 1), (400, 1), (615, 1), (800, 1), (1200, 1)], nos, (400, 800))
        _encaixe_simples(M, 8)
    _lamina(M, cheia)

    me = bpy.data.meshes.new("rocadoura")
    me.from_pydata([tuple(v) for v in M.verts], [], [f[0] for f in M.faces])
    lay = me.uv_layers.new(name="UVMap")
    ilhas = sorted({f[4] for f in M.faces})
    for p, f in zip(me.polygons, M.faces):             # UV em metros; cada ilha longe das outras
        i = ilhas.index(f[4])
        k = 0.25 if f[2] == "escondido" else 1.0
        for li, (a, b) in zip(p.loop_indices, f[1]):
            lay.data[li].uv = (a * k / 1000 + 10 * i, b * k / 1000)
    me.materials.append(m["madeira"])
    me.materials.append(m["ferro"])
    zona = me.attributes.new("zona", "INT", "FACE")
    for p, f in zip(me.polygons, M.faces):
        p.material_index = 0 if f[5] == "madeira" else 1
        zona.data[p.index].value = ZONAS[f[2]]
    ob = bpy.data.objects.new("rocadoura", me)
    bpy.context.scene.collection.objects.link(ob)

    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.update()
    _desespelhar(me, [f[4] for f in M.faces])
    _empacotar(ob, [f[4] for f in M.faces], [f[5] for f in M.faces])
    for d in me.uv_layers.active.data:
        d.uv = (d.uv[0] + uv_origem[0], d.uv[1] + uv_origem[1])
    _normais(ob, [f[3] for f in M.faces])
    return ob


def _desespelhar(me, ilhas):
    """Vira a ilha de UV que saiu espelhada (área com sinal negativo)."""
    lay = me.uv_layers.active
    area, laces = {}, {}
    for p, i in zip(me.polygons, ilhas):
        q = [lay.data[li].uv.copy() for li in p.loop_indices]
        area[i] = area.get(i, 0) + sum((q[k] - q[0]).cross(q[k + 1] - q[0]) for k in range(1, len(q) - 1))
        laces.setdefault(i, []).extend(p.loop_indices)
    for i, a in area.items():
        if a < 0:
            for li in laces[i]:
                lay.data[li].uv.y *= -1


def exportar_avulso(ob, caminho):
    """props/<nome>.glb: origem na pega, sem esqueleto."""
    caminho = pathlib.Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(caminho), export_format="GLB", use_selection=True,
                              export_normals=True, export_apply=True, export_skins=False, export_animations=False,
                              export_cameras=False, export_lights=False, export_yup=True)
    ob.select_set(False)


if __name__ == "__main__":
    from blender_lib import preparar_cena
    for v, arq in (("cheia", "rocadoura"), ("leve", "rocadoura_leve")):
        preparar_cena()
        o = rocadoura(v)
        o.data.calc_loop_triangles()
        exportar_avulso(o, AQUI / "props" / f"{arq}.glb")
        print(f"[lacaio] props: {arq} {len(o.data.loop_triangles)} triangulos")
