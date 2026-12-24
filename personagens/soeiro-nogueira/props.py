"""Props do Soeiro Nogueira (setor Props): vara de puxador com o pano de sinal, e a corda torcida a tiracolo. Ver props.md.

    import props
    va, pa = props.vara("cheia"), props.pano_de_sinal("cheia")   # ou "leve"; os dois no mesmo referencial
    props.posicionar(va, arm); props.posicionar(pa, arm)         # sec_arma; o pano já traz os grupos dos três ossos
    M1 = props.pano_a_prumo(vara_no_mundo)                       # onde pôr `sec_pano_1` para o pano pender a prumo
    co = props.corda("cheia", caminhos=[volta1, volta2])         # tubo torcido por qualquer caminho fechado (mm)

VARA e PANO, referencial (metros): origem = eixo da vara no centro da palma DIREITA parada (680 mm do pé); +Z = para a ponta do pano;
+X = para cima na T-pose, com a vara deitada; as tiras pendem em -X, com a largura ao longo de Y.
CORDA: o referencial é o do caminho que receber.

No código, `s` = mm a partir do pé da vara. Sem ferro, sem riscas de medir, sem nós de galho.
Rodar `python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png;
`python3 props.py folgas` mede o pano contra a vara em toda a volta.
"""
import math
import pathlib
import sys

import bpy  # noqa: F401  (carrega o mathutils)
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
import props_base as B                                                       # noqa: E402
import texturas as T                                                         # noqa: E402
from blender_lib import carregar_design, material                            # noqa: E402

# ==========================================================================
# Medidas do design (mm)
# ==========================================================================
VARA, ORIGEM_S = 2350.0, 680.0
AGUA, PEGA_LISA, CAL_PE = 1300.0, (600.0, 1350.0), 60.0
NO_S = 2250.0
Z_NO = NO_S - ORIGEM_S                       # 1570 no referencial da vara
X_NO = -21.0                                 # o nó fica encostado à vara, do lado das tiras: é o pivô de `sec_pano_1`
ALTO = 150.0                                 # do nó ao pivô de cada tira
TIRAS = {"A": (560.0, 85.0), "B": (500.0, 85.0)}
CORDA_R, PASSO, FUNDO = 17.0, 46.0, 5.0      # raio, passo de uma perna, fundo do sulco

PEGAS = {"parada_andar_correr": {"direita": 680.0}, "ataque": {"direita": 1250.0, "esquerda": 770.0},
         "alert": {"direita": 1100.0, "esquerda": 1500.0}, "order": {"direita": 1100.0}}
APOIO_S = 1050.0                             # onde a vara pousa na almofada

PIVOS = {"sec_arma": ((0, 0, 0), "mixamorig:RightHand"), "sec_pano_1": ((X_NO, 0, Z_NO), "sec_arma"),
         "sec_pano_A": ((X_NO - ALTO, 16, Z_NO), "sec_pano_1"), "sec_pano_B": ((X_NO - ALTO, -16, Z_NO), "sec_pano_1")}

ZONAS = {"vara": 0, "pe": 1, "ponta": 2, "tira": 8, "avesso": 9, "beira": 10, "gola": 11, "no": 12, "fio": 13,
         "corda": 16, "corda_no": 17, "corda_topo": 18}
SUPERFICIES = {"madeira": ("#9A8464", 0.72, 0.0), "madeira__molhada": ("#6B5A44", 0.64, 0.0), "tijolo": ("#B5502F", 0.90, 0.0), "corda": ("#5B4A38", 0.88, 0.0)}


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
    """Curva natural de 16: quase toda para o lado (Y), que é o que se vê de cima, e um nada para baixo."""
    t = min(max(s / VARA, 0.0), 1.0)
    c = math.sin(math.pi * t ** 1.08)
    return -4.0 * c + 1.2 * math.sin(3 * math.pi * t), 15.0 * c + 1.5 * math.sin(2 * math.pi * t)


def ponto(s, x=0.0, y=0.0):
    """(s, x, y) -> mm no referencial da vara; `x` e `y` contam do eixo curvo. A curva passa pela origem em s 680 e volta à
    reta do pivô no nó."""
    (ax, ay), (ox, oy) = _eixo(s), _eixo(ORIGEM_S)
    k = 1 - float(B.suave(1500, NO_S - 30, s)) * (1 if s < NO_S else 1)
    return (x + (ax - ox) * k, y + (ay - oy) * k, s - ORIGEM_S)


def raio(s):
    return B.interp(s, [0, 1100, VARA], [22.0, 19.0, 14.0])


def pega(s):
    """Centro da palma (m) no referencial da vara, sobre o eixo real."""
    return Vector(ponto(s)) / 1000


PEGAS_LOCAL = {p: {k: tuple(pega(s)) for k, s in v.items()} for p, v in PEGAS.items()}


def matriz(palma_mm, outro_mm, s_outro=APOIO_S, s_palma=ORIGEM_S, cima=(0, 0, 1)):
    """Vara -> mundo (m): o eixo passa pela palma direita em `s_palma` e por `outro_mm` em `s_outro`; +X para `cima`."""
    a, b = Vector(palma_mm) / 1000, Vector(outro_mm) / 1000
    pa, pb = pega(s_palma), pega(s_outro)
    z = (b - a).normalized() * (1 if s_outro > s_palma else -1)
    x = Vector(cima)
    x = (x - x.dot(z) * z).normalized()
    R = Matrix((x, z.cross(x), z)).transposed()
    R = R @ ((pb - pa) * (1 if s_outro > s_palma else -1)).normalized().rotation_difference(Vector((0, 0, 1))).to_matrix()
    mt = R.to_4x4()
    mt.translation = a - R @ pa
    return mt


def matriz_na_pose(palma_mm=(-141, -263, 1218), apoio_mm=(-215, -82, 1532)):
    """Pose parada: a palma e o apoio na almofada do design."""
    return matriz(palma_mm, apoio_mm)


def matriz_na_tpose(palma_mm=(-845, 0, 1490)):
    """T-pose: deitada ao longo de Y, a ponta do pano para trás (+Y), +X para cima, as tiras a prumo."""
    mt = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))).to_4x4()
    mt.translation = Vector(palma_mm) / 1000
    return mt


def pano_a_prumo(vara, para=(0, 0, -1), deita_max=80.0):
    """
    Matriz local (no referencial da vara, descanso -> pose) que põe as tiras a pender para `para` (mundo; troque por outra direção
    para o balanço). O nó dá a volta à vara, em vez de a atravessar, e as tiras deitam ao longo dela até `deita_max` graus.
    É giro **e posição**: `sec_pano_1` precisa dos dois canais.
    """
    d = (vara.to_3x3().inverted() @ Vector(para)).normalized()
    lado = math.hypot(d.x, d.y)
    volta = math.atan2(-d.y, -d.x) if lado > .05 else 0.0    # vara a prumo: fica do lado em que está
    deita = max(-math.radians(deita_max), min(math.radians(deita_max), math.atan2(d.z, lado)))
    p = Vector((X_NO, 0, Z_NO)) / 1000
    return Matrix.Rotation(volta, 4, "Z") @ Matrix.Translation(p) @ Matrix.Rotation(deita, 4, "Y") @ Matrix.Translation(-p)


def posicionar(ob, arm, mt=None):
    """Prende no descanso. `mt` = vara -> mundo (padrão: o osso `sec_arma`). A vara vai 100% em `sec_arma`; o pano guarda os grupos."""
    mt = mt or arm.matrix_world @ arm.data.bones["sec_arma"].matrix_local
    if not ob.name.startswith("pano"):
        return B.prender_no_osso(ob, arm, "sec_arma", mt)
    pesos = [[(ob.vertex_groups[g.group].name, g.weight) for g in v.groups] for v in ob.data.vertices]
    B.prender_no_osso(ob, arm, "sec_arma", mt)
    ob.vertex_groups.clear()
    return _grupos(ob, pesos)


def _grupos(ob, pesos):
    g = {n: ob.vertex_groups.new(name=n) for n in PIVOS}
    for i, w in enumerate(pesos):
        for n, x in w:
            if x > 1e-4:
                g[n].add([i], x, "REPLACE")
    return ob


def deformar(ob, mats):
    """Aplica {osso: matriz local em metros} pelos grupos de vértices: só para conferir e para a folha."""
    g = {x.index: x.name for x in ob.vertex_groups}
    V = []
    for v in ob.data.vertices:
        q = Vector((0, 0, 0))
        for w in v.groups:
            q += w.weight * (mats.get(g[w.group], Matrix()) @ v.co)
        V.append(q)
    ob.data.vertices.foreach_set("co", np.array(V, np.float32).ravel())
    if ob.data.has_custom_normals:
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    ob.data.update()
    return ob


# ==========================================================================
# Vara
# ==========================================================================
_S = [(0, .42), (3, .74), (9, .95), (20, 1.02), (46, 1.0), (180, 1), (420, 1), (720, 1), (1000, 1), (AGUA, 1), (1560, 1), (1880, 1), (2140, 1),
      (2238, 1), (2244, .87), (2256, .87), (2262, 1), (2335, 1), (2345, .84), (VARA, .5)]
_S_LEVE = [0, 2, 9, 7, 13, 17, 19]


def vara(versao="cheia", m=None):
    """Freixo de rio, 2350: aparada à mão (faces rasas), pé arredondado e felpudo, ranhura para o pano. `rel` = (perímetro, s)."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    S = _S if cheia else [_S[i] for i in sorted(_S_LEVE)]
    if not cheia:
        S[0], S[1] = (0, .62), (12, 1.0)
    lados = 12 if cheia else 8
    M = B.Malha()
    R = []
    for s, k in S:
        r = raio(s) * k
        an = []
        for j in range(lados):
            a = 2 * math.pi * j / lados
            f = 1 + (.026 * math.sin(2 * a + s * .006) + .018 * math.sin(3 * a - s * .0085) + .012 * math.sin(5 * a + s * .011)) * (k > .9)
            ds = 0.0
            if cheia and 0 < s < 15:                         # felpa: a boca do pé bateu em pedra e abriu em tufos desiguais
                tufo = (1 if j % 2 else -1) * (.7 + .5 * math.sin(j * 2.3))
                f, ds = f * (1 + (.055 if s < 5 else .03) * tufo), (-3.4 if s < 5 else 2.5) * tufo
            an.append(ponto(s, r * f * math.cos(a), r * f * math.sin(a))[:2] + (s - ORIGEM_S + ds,))
        R.append(an)
    cortes = (430, 860, 1301, 1720, 2140)
    sm = lambda i: (S[i][0] + S[i + 1][0]) / 2                               # noqa: E731
    B.loft(M, "vara", R, lambda i, j: "pe" if sm(i) < 9 else "ponta" if sm(i) > 2340 else "vara", "vara", lambda i, j: f"v{sum(sm(i) > c for c in cortes)}",
           lambda i, j: "madeira__molhada" if sm(i) < AGUA else "madeira", comp=[s[0] for s in S], de=lados // 2)
    B.tampa(M, "vara", R[0], "pe", "vara", "tp", "madeira__molhada", (1, 0, 0), (0, 1, 0))
    B.tampa(M, "vara", R[-1], "ponta", "vara", "tt", "madeira", (1, 0, 0), (0, 1, 0))
    return B.montar(M, "vara", _mats(m, "madeira", "madeira__molhada"), ZONAS)


# ==========================================================================
# Pano de sinal
# ==========================================================================
_FEITIO = {"A": dict(lado=1, gira=16, fase=.3, vinco=-.18), "B": dict(lado=-1, gira=-21, fase=2.2, vinco=.24)}


def _pele_da_tira(nome, u, d):
    """(u de -1 a 1 na largura, d mm abaixo do nó) -> ponto do meio do pano. Junta-se no nó e abre; uma prega ao comprido."""
    comp, larg = TIRAS[nome]
    f = _FEITIO[nome]
    abre = float(B.suave(4, 165, d))                         # 0 = apanhado no nó, 1 = aberto
    meia = larg / 2 * (.20 + .74 * abre)
    e = (u - f["vinco"]) / .30
    prega = 10.5 * math.exp(-e * e) - 7.0 * math.exp(-((e - 1.5) / .9) ** 2)      # a prega: crista e vale ao lado
    onda = prega * (1.15 - .55 * d / comp) + (1 - abre) * 4.0 * math.sin(u * 5.4 + f["fase"])
    onda += abre * 5.0 * u * math.sin(d / 95 + f["fase"])                       # as beiras torcem um pouco
    g = math.radians(f["gira"] * (.35 + .65 * abre) + 7 * math.sin(d / 150 + f["fase"]))
    yc = f["lado"] * (4 + 33 * float(B.suave(0, 260, d)) + 3 * math.sin(d / 120 + f["fase"]))
    zc = f["lado"] * (2.4 + 5.6 * abre) + 5 * abre * math.sin(d / 130 + 1.3 * f["fase"])
    y, z = u * meia * math.cos(g) - onda * math.sin(g), u * meia * math.sin(g) + onda * math.cos(g)
    return Vector((X_NO - d + 1.5 * abre * math.sin(u * 3 + f["fase"]), yc + y, Z_NO + zc + z))


def _tira(M, nome, cheia):
    comp, larg = TIRAS[nome]
    v = _FEITIO[nome]["vinco"]
    U = [-1, v - .34, v, v + .30, v + .62, 1] if cheia else [-1, v, v + .42, 1]
    D = [2, 38, 82, 132, 190, 255, 325, 400, 480, comp] if cheia else [2, 90, 200, 360, comp]
    if cheia and comp < 540:
        D = [2, 38, 82, 132, 185, 240, 300, 365, 435, comp]
    K, e = "tijolo", 1.0
    h = .02

    def lados(u, d):
        a, b = _pele_da_tira(nome, u + h, d) - _pele_da_tira(nome, u - h, d), _pele_da_tira(nome, u, d + 2) - _pele_da_tira(nome, u, d - 2)
        n = b.cross(a).normalized()
        p = _pele_da_tira(nome, u, d)
        return tuple(p + n * e), tuple(p - n * e)
    G = [[lados(u, d) for u in U] for d in D]
    uv = lambda i, j: (U[j] * larg / 2, D[i])                                # noqa: E731
    M.fixas.add(nome)
    for lado, zona in ((0, "tira"), (1, "avesso")):
        for i in range(len(D) - 1):
            for j in range(len(U) - 1):
                c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                if (lado == 0) == _VIRA:
                    c = c[::-1]
                M.f(nome, [G[a][b][lado] for a, b in c], [uv(a, b) for a, b in c], zona, f"{nome}{lado}", f"{nome}{lado}", K)
    if not cheia:
        return
    borda = [(i, 0) for i in range(len(D))] + [(len(D) - 1, j) for j in range(1, len(U))] + [(i, len(U) - 1) for i in range(len(D) - 2, -1, -1)]
    ac = 0.0
    for p, q in zip(borda, borda[1:]):
        L = B.dist(G[p[0]][p[1]][0], G[q[0]][q[1]][0])
        c = [(p, 0), (q, 0), (q, 1), (p, 1)]
        t = [(ac, 0), (ac + L, 0), (ac + L, 2 * e), (ac, 2 * e)]
        if _VIRA:
            c, t = c[::-1], t[::-1]
        M.f(nome, [G[a[0]][a[1]][k] for a, k in c], t, "beira", f"{nome}b", f"{nome}b{borda.index(p) // 6}", K, [uv(*a) for a, _ in c])
        ac += L


_VIRA = True                                 # sentido das faces da frente (a normal sai para +N)


def pano_de_sinal(versao="cheia", m=None):
    """Duas tiras de lã fina atadas na ranhura: gola apanhada em volta da vara, três voltas de fio cru, nó e as tiras. `tijolo`.
    Já traz os grupos dos ossos. `rel` das tiras = (mm do meio da largura, mm abaixo do nó)."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    K = "tijolo"
    M = B.Malha()
    for n in TIRAS:
        _tira(M, n, cheia)
    r0 = raio(NO_S)
    n = 12 if cheia else 6
    # gola: o pano dá a volta à vara e é apertado ao meio
    perfil = [(-27, -.4), (-29, 4.6), (-9, 2.6), (-6, .9), (6, .9), (10, 2.8), (25, 5.6), (23, -.4)] if cheia else [(-28, 0), (-24, 5.2), (0, 2.0), (22, 6.0), (24, 0)]
    A = []
    for i, (z, g) in enumerate(perfil):
        an = []
        for k in range(n):
            a = 2 * math.pi * k / n
            pr = (1.1 * math.sin(5 * a + .6) + .7 * math.sin(3 * a + 2)) * (g > 2)
            dz = 3.2 * math.sin(2 * a + (0 if z < 0 else 1.9)) * (abs(z) > 20)
            an.append(((r0 + g + pr) * math.cos(a), (r0 + g + pr) * math.sin(a), Z_NO + z + dz))
        A.append(an)
    B.loft(M, "gola", A, "gola", "gola", "gola", K, comp=[0, 5, 25, 28.5, 40.5, 44.5, 60, 66] if cheia else [0, 7, 31, 54, 61], de=n // 2)
    # nó: a massa de pano de onde saem as tiras
    c = Vector((X_NO, 0, Z_NO))
    N = []
    for z, r in ((-14, 7.0), (-6, 14.5), (6, 15.2), (14, 7.5)) if cheia else ((-12, 10.5), (11, 11.5)):
        q = 6 if cheia else 4
        N.append([tuple(c + Vector((r * .80 * math.cos(a) - 4.0, r * 1.05 * math.sin(a), z + 1.6 * math.sin(a * 2 + z)))) for a in (2 * math.pi * k / q + .4 for k in range(q))])
    B.loft(M, "no", N, "no", "no", "no", K)
    B.tampa(M, "no", N[0], "no", "no", "noa", K, (1, 0, 0), (0, 1, 0))
    B.tampa(M, "no", N[-1], "no", "no", "nob", K, (1, 0, 0), (0, 1, 0))
    if cheia:                                                # três voltas de fio cru, uma ao lado da outra, e a ponta solta
        for i, z in enumerate((-3.6, .1, 3.7)):
            C = []
            for k in range(9):
                a = 2 * math.pi * k / 9 + i
                C.append((((r0 + 1.4 + .4 * (k % 2)) * math.cos(a)), (r0 + 1.4 + .4 * (k % 2)) * math.sin(a), Z_NO + z + .7 * math.sin(a + i)))
            an = []
            for k in range(10):
                p = Vector(C[k % 9])
                o = Vector((p.x, p.y, 0)).normalized()
                an.append([tuple(p + Vector((0, 0, -1.9)) - o * .7), tuple(p + o * 1.7), tuple(p + Vector((0, 0, 1.9)) - o * .7)])
            for k in range(9):
                for j in range(2):
                    M.fixas.add(f"fio{i}")
                    q = [an[k][j], an[k + 1][j], an[k + 1][j + 1], an[k][j + 1]]
                    M.f(f"fio{i}", q, [(k * 11, j * 2.6), (k * 11 + 11, j * 2.6), (k * 11 + 11, j * 2.6 + 2.6), (k * 11, j * 2.6 + 2.6)], "fio", f"fio{i}", f"fio{i}", K)
        a = 2.05
        g = lambda da, dz, r: ((r0 + r) * math.cos(a + da), (r0 + r) * math.sin(a + da), Z_NO + dz)                      # noqa: E731
        B.loft(M, "pontafio", B.tubo_no_caminho([g(0, 3, 1), g(.10, 10, 6.4), g(.35, 23, 7.8), g(.30, 36, 3.4)], 1.15, 3), "fio", "pf", "pf", K)
    return pesar_pano(B.montar(M, "pano_de_sinal", _mats(m, K), ZONAS))


def _peso_tira(d):
    """Quanto do osso da tira (A ou B) manda a `d` mm do nó: 0 até 95, 1 a partir de 205."""
    return float(B.suave(95, 205, d))


def pesar_pano(ob):
    """Gola e fio em `sec_arma` (rodam com a vara); nó e alto das tiras em `sec_pano_1`; daí para baixo, `sec_pano_A` e `_B`."""
    me = ob.data
    z = me.attributes["zona"].data
    dono = [None] * len(me.vertices)
    for p in me.polygons:
        for v in p.vertices:
            dono[v] = z[p.index].value
    pesos = []
    for v in me.vertices:
        if dono[v.index] in (ZONAS["gola"], ZONAS["fio"]):
            pesos.append([("sec_arma", 1.0)])
        elif dono[v.index] == ZONAS["no"]:
            pesos.append([("sec_pano_1", 1.0)])
        else:
            pesos.append(None)
    # as tiras: a peça ligada (A ou B) sai pela ilha a que o vértice pertence
    liga = _peca_ligada(me)
    for v in me.vertices:
        if pesos[v.index] is None:
            x, i = v.co * 1000, liga[v.index]
            w = _peso_tira(X_NO - x.x)
            pesos[v.index] = [("sec_pano_1", 1 - w), ("sec_pano_A" if i else "sec_pano_B", w)]
    return _grupos(ob, pesos)


def _peca_ligada(me):
    """True nos vértices das peças cujo ponto mais baixo passa dos 530 (a tira de 560)."""
    pai = list(range(len(me.vertices)))

    def raiz(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]
            i = pai[i]
        return i
    for e in me.edges:
        a, b = map(raiz, e.vertices)
        pai[a] = b
    y = {}
    for v in me.vertices:
        y.setdefault(raiz(v.index), []).append(v.co.y)
    return [np.mean(y[raiz(i)]) > 0 for i in range(len(me.vertices))]


# ==========================================================================
# Corda de cânhamo, três pernas torcidas
# ==========================================================================

def _voltas_padrao():
    """Duas voltas lado a lado do ombro direito (x -140) ao flanco esquerdo (z 1130), na T-pose. Medida estimada: no personagem, use o
    caminho assentado na capa e na túnica."""
    a, b = Vector((-140, 0, 1508)), Vector((178, 0, 1130))
    meio, u = (a + b) / 2, (b - a) / 2
    n = u.normalized().cross(Vector((0, 1, 0)))
    out = []
    for lado in (-18, 18):
        out.append([tuple(meio + u * math.cos(t) + Vector((0, 1, 0)) * 148 * math.copysign(abs(math.sin(t)) ** .86, math.sin(t)) + n * lado)
                    for t in (2 * math.pi * k / 72 for k in range(72))])
    return out


def _reamostra(C, n, fechado=True):
    ac = B.acumulado(C, fechado)
    P = np.array(list(C) + ([C[0]] if fechado else []), float)
    t = np.linspace(0, ac[-1], n + 1)
    return np.stack([np.interp(t, ac, P[:, i]) for i in range(3)], 1), ac[-1]


def _tubo_corda(M, parte, C, normal, lados, r=CORDA_R, s0=0.0, zona="corda", pontas=False, ilhas=1):
    """Tubo por C (N+1 pontos). `rel` = (ângulo em volta, comprimento): é por ele que a pintura torce as pernas. Costura do lado de dentro."""
    K, n = "corda", len(C)
    C = [Vector(p) for p in C]
    fechado = (C[0] - C[-1]).length < .01
    s, A, S = s0, [], []
    for i, p in enumerate(C):
        a, b = (C[-2] if fechado else C[0]) if i == 0 else C[i - 1], (C[1] if fechado else C[-1]) if i == n - 1 else C[i + 1]
        t = (b - a).normalized()
        o = Vector(normal(i, p))
        o = (o - o.dot(t) * t).normalized()
        w = t.cross(o)
        s += (p - C[i - 1]).length if i else 0
        an = []
        for k in range(lados):
            g = 2 * math.pi * (k + .5) / lados - math.pi
            # contorno ondulado: a secção de três pernas, um pouco, na malha; o resto é relevo
            f = 1 + (.045 * math.cos(3 * (g - 2 * math.pi * s / PASSO)) if not (fechado and i in (0, n - 1)) else 0)
            an.append(tuple(p + o * (math.cos(g) * r * f) + w * (math.sin(g) * r * f)))
        A.append(an)
        S.append(s)
    P = 2 * math.pi * r
    for i in range(n - 1):
        for k in range(lados):
            j = (k + 1) % lados
            g0, g1 = 2 * math.pi * (k + .5) / lados - math.pi, 2 * math.pi * (k + 1.5) / lados - math.pi
            q = [A[i][k], A[i][j], A[i + 1][j], A[i + 1][k]]
            rel = [(g0, S[i]), (g1, S[i]), (g1, S[i + 1]), (g0, S[i + 1])]
            M.f(parte, q, [(a / (2 * math.pi) * P, b) for a, b in rel], zona, parte, f"{parte}{i * ilhas // (n - 1)}", K, rel)
    if pontas:
        for an, i in ((A[0], 0), (A[-1], 1)):
            t = (C[1] - C[0]) if i == 0 else (C[-1] - C[-2])
            u = t.normalized().orthogonal().normalized()
            B.tampa(M, parte, an, "corda_topo", f"{parte}t{i}", f"{parte}t{i}", K, u, t.normalized().cross(u))
    return S[-1]


def corda(versao="cheia", m=None, caminhos=None, no_em=None, aneis=None, no=True):
    """
    Corda de Ø 34, uma volta por caminho (listas fechadas de pontos em mm, em qualquer referencial). `no_em` = índice (0 a 1) da volta onde
    fica o nó chato (padrão: o ponto mais baixo, um pouco à frente). `aneis` = anéis por volta. Sem pesos: copie-os do pano onde assenta.
    `rel` = (ângulo em volta em radianos, mm ao longo).
    """
    _confere_versao(versao)
    cheia = versao == "cheia"
    V = caminhos or _voltas_padrao()
    aneis = aneis or (24 if cheia else 9)
    M = B.Malha()
    todos = np.concatenate([np.array(c, float) for c in V])
    cen = Vector(todos.mean(0))
    lados = 8 if cheia else 5
    for i, c in enumerate(V):
        C, comp = _reamostra(c, aneis)
        _tubo_corda(M, f"volta{i}", C, lambda k, p: p - cen, lados, ilhas=4 if cheia else 2)
    if no:
        _no_chato(M, V, cen, no_em, cheia)
    return B.montar(M, "corda", _mats(m, "corda"), ZONAS)


def _no_chato(M, V, cen, em, cheia):
    """Nó chato por cima das duas voltas: duas alças cruzadas e, na cheia, as pontas curtas."""
    C = [np.array(c, float) for c in V]
    if em is None:
        k = int(np.argmin(C[0][:, 2]))
        em = (k / len(C[0]) - .055 if C[0][k - 4][1] < C[0][k][1] else k / len(C[0]) + .055) % 1
    q = [Vector(c[int(em * len(c)) % len(c)]) for c in C]
    ant = [Vector(c[int(em * len(c) - 2) % len(c)]) for c in C]
    p, t = sum(q, Vector()) / len(q), (sum(q, Vector()) - sum(ant, Vector())).normalized()
    n = (p - cen)
    n = (n - n.dot(t) * t).normalized()
    b = t.cross(n)
    P = lambda a, c, h: p + t * a + b * c + n * h                            # noqa: E731
    r = CORDA_R * .94
    if not cheia:
        _tubo_corda(M, "no0", [P(-34, -20, 6), P(0, 0, 25), P(34, 20, 6)], lambda k, x: n, 4, r * 1.15, zona="corda_no")
        return
    _tubo_corda(M, "no0", [P(-46, -26, 2), P(-24, -17, 21), P(8, 2, 27), P(34, 20, 18), P(50, 27, 0)], lambda k, x: n, 6, r, zona="corda_no")
    _tubo_corda(M, "no1", [P(-40, 30, 0), P(-22, 22, 19), P(2, 3, 41), P(24, -20, 24), P(33, -46, 13), P(35, -78, 10)], lambda k, x: n, 6, r * .95, s0=11, zona="corda_no", pontas=True)


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final): campos em props_base.campos
# ==========================================================================

def _cores():
    return carregar_design(AQUI)["cores_pintadas"]


def _nitido(texel, medida):
    """1 se o detalhe de `medida` mm cabe no texel, 0 se viraria chuvisco."""
    return float(B.suave(.62, .30, texel / medida))


def _fibra(L, tom, rel, seed, forca=.55):
    """Junta aos anéis a fibra fina ao comprido: feixes claros, poros curtos e escuros, um fio levantado aqui e ali. (tom, altura mm)"""
    a = B.ruido(L, 1.5, seed, 2, (1, 1, 34))
    b = B.ruido(L, 4.5, seed + 1, 2, (1, 1, 26))
    poro = B.suave(.42, .74, B.ruido(L, 1.05, seed + 2, 1, (1, 1, 13)))
    return tom * (1 - .25 * forca) + forca * (.75 * a + .55 * b - .85 * poro), rel + forca * (.11 * a + .06 * b - .16 * poro)


def pintor_vara(c):
    ma = {k: B.lin(v) for k, v in _cores()["madeira"].items()}
    L, zona, N = c["loc"], c["zona"], len(c["loc"])
    S = L[:, 2] + ORIGEM_S
    a = np.arctan2(L[:, 1], L[:, 0])
    # pau rachado de um tronco: os anéis cortam a vara de esguelha e desenham línguas compridas, não riscas paralelas
    q = np.stack([np.hypot(L[:, 0] + 15, L[:, 1] - 10) + .016 * S + 2.6 * B.ruido(L, 150, 20, 2, (1, 1, 2.5)), .15 * L[:, 1], L[:, 2]], 1).astype(np.float32)
    tom, rel = _fibra(L, *B.veio(q, 21, 4.2, 44), 121, .8)
    larga = B.ruido(L, 130, 22, 2, (1, 1, 3))
    # linha da água: ondula em volta, 50 de passagem, com uma maré mais antiga por baixo
    linha = AGUA + 9 * np.sin(a + .7) + 7 * B.ruido(L, 20, 23, 3) + 5 * tom
    molh = B.suave(25, -25, S - linha)
    # pegas: de 600 a 1350 a vara corre na mão; espelho onde ela pára (680, 1100, 1250), meio lustro onde a esquerda agarra
    bo = 15 * B.ruido(L, 26, 24, 2)
    liso = B.suave(PEGA_LISA[0] - 45, PEGA_LISA[0] + 30, S + bo) * B.suave(PEGA_LISA[1] + 45, PEGA_LISA[1] - 30, S + bo)
    liso = liso * (.62 + .38 * np.clip(np.exp(-((S - 690) / 95) ** 2) + np.exp(-((S - 1170) / 150) ** 2), 0, 1))
    meio = np.maximum(.45 * np.exp(-((S - 1500) / 100) ** 2), .16 * B.suave(300, 600, S) * B.suave(2150, 1700, S))
    pg = np.clip(np.maximum(liso, meio) * (.86 + .14 * B.ruido(L, 9, 25, 2)), 0, 1)
    seca = B.tinta(np.broadcast_to(ma["base"], (N, 3)), ma["crista"], np.clip(.34 + .60 * tom + .42 * larga, 0, 1))
    seca = B.tinta(seca, ma["vale"], np.clip(-1.0 * tom, 0, .88) * (1 - .35 * pg))
    agua = B.tinta(np.broadcast_to(ma["molhada"], (N, 3)), ma["molhada_crista"], np.clip(.12 + .42 * tom + .30 * larga, 0, 1))
    agua = B.tinta(agua, ma["molhada_vale"], np.clip(-.95 * tom + .18 * B.ruido(L, 60, 26, 2), 0, .85))
    cor = seca + (agua - seca) * molh[:, None]
    # prata do sol na metade seca, onde nenhuma mão pega
    prata = B.suave(.05, .6, B.ruido(L, 24, 27, 3, (1, 1, 7))) * B.suave(1500, 1900, S)
    cinza = np.float32(cor.mean(1, keepdims=True)) * np.float32([1.04, 1.0, .93]) * 1.12
    cor = cor + (cinza - cor) * (.55 * prata)[:, None]
    # fendas de secagem: finas, ao comprido, meio abertas
    fenda = np.zeros(N, np.float32)
    for s0, comp, a0 in ((1780, 210, .5), (2070, 120, -1.2), (1455, 130, 2.5), (560, 190, -.4), (1905, 150, -2.6), (330, 150, 1.7)):
        d = np.abs(np.remainder(a - a0 + .10 * B.ruido(L, 34, 28, 2, (1, 1, 3)) + np.pi, 2 * np.pi) - np.pi) * np.hypot(L[:, 0], L[:, 1])
        u = np.clip((S - s0) / comp, 0, 1)
        fenda = np.maximum(fenda, B.suave(1.15, .35, d / np.maximum(np.clip(np.sin(np.pi * u), 0, 1) ** .6, .02)) * (u > 0) * (u < 1))
    cor = B.tinta(cor, ma["molhada_vale"] * .55, .85 * fenda)
    # sebo da mão: a pega fecha o tom e aquece, com a crista gasta a brilhar
    sebo = ma["base"] * np.float32([.86, .74, .58])
    cor = B.tinta(cor, sebo + (ma["molhada"] * .92 - sebo) * molh[:, None], .66 * liso)
    cor = B.tinta(cor, ma["crista"], .22 * liso * np.clip(tom + .2, 0, 1))
    # pancadas de pedra: mossas claras de quina gasta, a crescer para o pé
    alt, quina = B.martelado(L, 13, .8, 29)[:2]
    bate = B.suave(640, 120, S) * B.suave(-.35, .35, B.ruido(L, 32, 30, 2)) * (1 - pg)
    cor = B.tinta(cor, ma["molhada_crista"], .55 * bate * quina)
    risco = B.suave(.60, .84, B.ruido(L, 2.0, 31, 2, (3.0, 3.0, .7))) * bate                  # vergões de través
    cor = B.tinta(cor, ma["molhada_vale"], .50 * risco)
    # risco de cal no limite da água e a crosta do pé
    dl = S - linha
    cal = np.exp(-((dl - 4) / 3.4) ** 2) * B.suave(-.55, .05, B.ruido(L, 8, 32, 3)) + .38 * np.exp(-((dl + 34) / 2.6) ** 2) * B.suave(-.1, .4, B.ruido(L, 10, 33, 3))
    cal = cal * (1 - .30 * liso)
    crosta = B.suave(CAL_PE + 9, CAL_PE - 14, S + 13 * B.ruido(L, 13, 34, 3)) * B.suave(-.62, -.25, B.ruido(L, 6, 35, 3))
    d1, d2, _ = T.voronoi3((L + 1.6 * B.ruido(L, 6, 36, 2)[:, None]).astype(np.float64), 11.0, 36)            # lama de cal seca: estala em placas
    racha = (B.suave(.09, .02, d2 - d1) * B.suave(-.25, .30, B.ruido(L, 16, 31, 2))).astype(np.float32)
    respingo = B.suave(.56, .66, B.ruido(L, 5.5, 37, 2)) * B.suave(330, 60, S)
    c3 = ma["cal"] * (1 + .16 * B.ruido(L, 3, 38, 2))[:, None]
    cor = B.tinta(cor, c3, np.clip(.90 * cal, 0, 1))
    cor = B.tinta(cor, c3, .90 * crosta * (1 - .50 * racha) * (.80 + .20 * B.suave(-.4, .3, B.ruido(L, 3.4, 33, 3))) + .6 * respingo * (1 - crosta))
    fibra = B.suave(.05, .5, B.ruido(L, 1.7, 39, 2, (1, 1, 9))) * B.suave(24, 6, S + 9 * B.ruido(L, 6, 35, 2))        # a felpa: fibra aberta e clara
    cor = B.tinta(cor, ma["crista"] * 1.15, .70 * fibra)
    cor = B.tinta(cor, ma["molhada_vale"] * .8, .55 * B.suave(16, 3, S) * (1 - fibra))
    topo = zona == ZONAS["ponta"]
    anel = np.sin(np.hypot(L[:, 0], L[:, 1]) * 2.3) * .5 + .5
    cor[topo] = B.tinta(cor, ma["vale"], .35 * anel)[topo]
    junto = np.exp(-((S - NO_S) / 34) ** 2)                  # sujo debaixo do pano
    cor = cor * (1 - .35 * junto)[:, None]
    rug = .72 - .08 * molh + .05 * tom - (.32 - .06 * molh) * liso - .14 * np.clip(pg - liso, 0, 1) + .05 * prata
    rug = np.where(crosta + cal > .35, .95, rug)
    h = rel * 2.6 * (1 - .78 * pg) * (1 - .45 * molh) + .30 * B.ruido(L, 30, 40, 1, (1, 1, 5)) + alt * bate * .9 - .8 * fenda - .35 * risco
    h = h + .9 * crosta * (1 - .8 * racha) + .30 * cal
    return np.clip(cor, 0, 1), np.clip(rug, .36, .97), np.zeros(N, np.float32), h


def pintor_pano_de_sinal(c):
    d = _cores()
    t, cru = {k: B.lin(v) for k, v in d["tijolo"].items()}, B.lin(d["pedra"]["gola_crista"])
    L, zona, rel, N = c["loc"], c["zona"], c["rel"], len(c["loc"])
    Z = ZONAS
    tira = (zona == Z["tira"]) | (zona == Z["avesso"]) | (zona == Z["beira"])
    x, y = rel[:, 0], rel[:, 1]
    lado_a = L[:, 1] > np.where(y > 60, 0, -99)
    meia = 42.5
    # trama: fio de 1,2 se couber no texel; fio grosso e fino e manchas de tina sempre
    q = np.stack([x, y, np.where(L[:, 1] > 0, 0., 400.)], 1).astype(np.float32)
    f = _nitido(c["texel"], 1.2)
    u, v = x / 1.2, y / 1.2
    tr = (.5 + .5 * np.cos(np.pi * u) * np.sign(np.cos(np.pi * (np.floor(v) % 2))) * np.cos(np.pi * (v % 1 - .5)) ** 2) * f + .5 * (1 - f)
    grosso = .5 * B.ruido(q, 2.6, 51, 2, (1, 14, 1)) + .5 * B.ruido(q, 2.6, 52, 2, (14, 1, 1))
    tina = B.ruido(q, 46, 53, 3)
    cor = B.tinta(np.broadcast_to(t["base"], (N, 3)), t["crista"], np.clip(.18 + .50 * grosso + .30 * (tr - .5) + .30 * tina, 0, 1))
    cor = B.tinta(cor, t["vale"], np.clip(.16 - .55 * grosso - .35 * (tr - .5) - .28 * tina, 0, .8))
    # metade de baixo desbotada de sol e chuva, sem linha dura
    desb = B.suave(180, 420, y + 60 * B.ruido(q, 70, 54, 3)) * tira
    cor = B.tinta(cor, t["desbotado"] * (1 + .10 * grosso)[:, None], .62 * desb)
    # a prega: fundo escuro ao lado da crista, a perder força para baixo
    vinco = np.where(L[:, 1] > 0, _FEITIO["A"]["vinco"], _FEITIO["B"]["vinco"])
    e = (x / meia - vinco) / .30
    virado = np.where(zona == Z["avesso"], -1, 1)
    vale, crista = np.exp(-((e - 1.35) / .55) ** 2), np.exp(-(e / .42) ** 2)
    k = tira * (1 - .30 * B.suave(150, 520, y)) * B.suave(10, 60, y)
    cor = B.tinta(cor, t["vale"], .82 * k * np.where(virado > 0, vale, crista))
    cor = B.tinta(cor, t["crista"], .45 * k * np.where(virado > 0, crista, vale))
    apanha = tira * B.suave(130, 8, y)                       # rugas que descem do nó
    ruga = np.sin(x / 42.5 * 13 + 1.5 * np.sin(y / 40))
    cor = B.tinta(cor, t["vale"] * .8, apanha * np.clip(.38 - .45 * ruga, 0, .8))
    # bainha dobrada e pesponto cru nas quatro bordas
    comp = np.where(L[:, 1] > 0, TIRAS["A"][0], TIRAS["B"][0])
    dy = comp - y
    borda = np.minimum(meia - np.abs(x), dy)
    ao_longo = np.where(meia - np.abs(x) < dy, y, x)
    face = tira & (zona != Z["beira"])
    dobra = np.exp(-((borda - 10.5) / 1.0) ** 2) * face
    bainha = B.suave(11.2, 9.6, borda) * face
    cor = B.tinta(cor, t["vale"] * .8, .60 * dobra)
    cor = B.tinta(cor, t["crista"], .16 * bainha)
    cel = ao_longo % 8.2 - 4.1
    ponto_ = B.suave(1.25, .7, np.abs(borda - 7.4 - .35 * np.sin(ao_longo / 11))) * B.suave(2.9, 2.3, np.abs(cel)) * face * (y > 12)
    furo = np.exp(-(((np.abs(cel) - 3.4) / .75) ** 2 + ((borda - 7.4) / .9) ** 2)) * face * (y > 12)
    cor = B.tinta(cor, t["vale"] * .55, .7 * furo)
    cor = B.tinta(cor, cru * (.86 + .10 * grosso)[:, None], .92 * ponto_)
    gasta = B.suave(2.2, .3, borda + 1.2 * B.ruido(q, 5, 55, 2)) * tira                        # a aresta puiu: fio à vista
    cor = B.tinta(cor, t["crista"] * 1.10, .55 * gasta)
    lama = tira * B.suave(34, 0, dy + 16 * B.ruido(q, 14, 56, 3))
    cor = B.tinta(cor, t["vale"] * 1.15, .38 * lama)
    # gola e nó: pano apertado, rugas para o fio
    g = (zona == Z["gola"]) | (zona == Z["no"])
    a = np.arctan2(L[:, 1], L[:, 0])
    dz = L[:, 2] - Z_NO
    ru = np.sin(a * 11 + 1.6 * B.ruido(L, 11, 57, 2))
    cor = np.where(g[:, None], B.tinta(cor, t["vale"] * .75, np.clip(.55 * np.exp(-(dz / 9) ** 2) + .42 * np.clip(-ru, 0, 1), 0, .9)), cor)
    cor = np.where(g[:, None], B.tinta(cor, t["crista"], .30 * np.clip(ru, 0, 1) * B.suave(5, 15, np.abs(dz))), cor)
    fio = zona == Z["fio"]
    if fio.any():
        tw = .5 + .5 * np.sin((x * 1.0 + y * 1.6) * 2.1)
        cor[fio] = (cru * (.52 + .50 * tw)[:, None])[fio]
    else:                                                    # leve: as três voltas são pintadas na gola
        w = (zona == Z["gola"]) * B.suave(6.6, 5.4, np.abs(dz))
        cor = B.tinta(cor, cru * (.60 + .40 * np.abs(np.sin(dz * np.pi / 3.8)))[:, None], .95 * w)
    h = .16 * (tr - .5) * tira + .14 * grosso * ~fio + .75 * bainha - .45 * dobra + .30 * ponto_ - .45 * furo + .9 * ru * g * .5 + .8 * apanha * ruga
    rug = np.where(fio, .88, .90 + .03 * grosso)
    return np.clip(cor, 0, 1), rug.astype(np.float32), np.zeros(N, np.float32), h.astype(np.float32)


def torcida(ang, s, r=CORDA_R, passo=PASSO, pernas=3, fundo=FUNDO):
    """Relevo da corda: (altura mm <= 0, 0 no alto da perna; quanto é sulco 0-1; posição na perna -1 a 1; número da perna)."""
    f = pernas * (ang / (2 * np.pi) - s / passo)
    n = np.floor(f + .5)
    x = 2 * (f - n)                                          # -1 a 1 dentro da perna
    h = -fundo * (1 - np.sqrt(np.clip(1 - .93 * x * x, 0, 1))) / (1 - math.sqrt(.07))
    return h, B.suave(.70, .98, np.abs(x)), x, n % pernas


def pintor_corda(c):
    d = _cores()
    k, cal = {a: B.lin(b) for a, b in d["corda"].items()}, B.lin(d["pedra"]["cal"])
    L, zona, rel, N = c["loc"], c["zona"], c["rel"], len(c["loc"])
    ang, s = rel[:, 0], rel[:, 1]
    h, sulco, x, n = torcida(ang, s)
    # fios de cada perna: torcem ao contrário da corda, quase ao longo dela
    ao = np.stack([x * 8 + n * 31, s * .9 - x * 5, n * 57], 1).astype(np.float32)
    fio = .5 + .5 * np.sin((x * 8.4 + s * .52) * 2 * np.pi / 2.6 + 1.3 * B.ruido(ao, 9, 41, 2))
    fib = B.ruido(ao, 1.5, 42, 2, (1, 9, 1))
    mancha = B.ruido(L, 60, 43, 3)
    cor = B.tinta(np.broadcast_to(k["base"], (N, 3)), k["crista"], np.clip(.55 * (1 - x * x) + .32 * (fio - .5) + .34 * mancha + .20 * fib, 0, 1))
    cor = B.tinta(cor, k["vale"], np.clip(.95 * sulco + .30 * (1 - fio) - .22 * mancha - .1, 0, 1))
    pelo = B.suave(.58, .80, B.ruido(ao, 1.8, 44, 2, (1, 5, 1)))                              # cânhamo solto, mais claro
    cor = B.tinta(cor, k["crista"] * 1.35, .45 * pelo * (1 - sulco))
    po = B.suave(-.05, .55, B.ruido(L, 34, 45, 3)) * B.suave(.55, .85, np.abs(x)) * (1 - B.suave(.95, 1.0, np.abs(x)))
    cor = B.tinta(cor, cal, .34 * po)
    dentro = B.suave(-.2, -.8, np.cos(ang)) * (zona == ZONAS["corda"])                      # o lado que roça a capa: lustro de atrito
    cor = B.tinta(cor, k["base"] * .72, .45 * dentro * (1 - sulco))
    topo = zona == ZONAS["corda_topo"]
    if topo.any():
        cor[topo] = B.tinta(np.broadcast_to(k["crista"] * 1.15, (N, 3)), k["vale"], .5 + .5 * B.ruido(L, 2.2, 46, 2))[topo]
        h = np.where(topo, 0, h)
    rug = .88 - .24 * dentro * (1 - sulco) + .04 * sulco
    return np.clip(cor, 0, 1), rug.astype(np.float32), np.zeros(N, np.float32), (h + .28 * fio * (1 - sulco) + .15 * fib).astype(np.float32)


# ==========================================================================
# Conferência do pano contra a vara
# ==========================================================================

def medir_folgas(versao="cheia"):
    """Põe as tiras a prumo com a vara em toda a volta (inclinação e rolamento) e mede quanto entram na madeira (mm)."""
    va = vara(versao)
    V = [tuple(v.co) for v in va.data.vertices]
    T = BVHTree.FromPolygons(V, [tuple(p.vertices) for p in va.data.polygons])
    pior = {}
    for incl in range(-90, 91, 15):
        for rol in range(0, 360, 45):
            mt = Matrix.Rotation(math.radians(90 - incl), 4, "X") @ Matrix.Rotation(math.radians(rol), 4, "Z")
            pa = pano_de_sinal(versao)
            M1 = pano_a_prumo(mt)
            deformar(pa, {"sec_pano_1": M1, "sec_pano_A": M1, "sec_pano_B": M1})
            z = pa.data.attributes["zona"].data
            f = 0.0
            for p in pa.data.polygons:
                if z[p.index].value in (ZONAS["tira"], ZONAS["avesso"]):
                    for q in [p.center] + [pa.data.vertices[i].co for i in p.vertices]:
                        o, n, _, dist = T.find_nearest(q)
                        if (q - o).dot(n) < 0 and (q - Vector((X_NO / 1000, 0, Z_NO / 1000))).length > .03:
                            f = max(f, dist * 1000)
            pior.setdefault(incl, []).append(f)
            bpy.data.objects.remove(pa, do_unlink=True)
            bpy.context.view_layer.update()
    for i, f in pior.items():
        print(f"  ponta {i:4d} graus acima do horizonte: o pano entra na vara até {max(f):.1f} mm")


# ==========================================================================
# Avulsos e folha
# ==========================================================================
#        nome: (função, pintor, lado da textura, osso)
PROPS = {"vara": (vara, pintor_vara, 2048, "sec_arma"), "pano_de_sinal": (pano_de_sinal, pintor_pano_de_sinal, 1024, None), "corda": (corda, pintor_corda, 2048, None)}
CONJUNTO = ("vara", "pano_de_sinal")


POSES = {1: matriz_na_pose, 2: lambda: matriz((-250, -100, 1130), (-150, -448, 1298), 1500.0, 1100.0), 3: lambda: matriz((-260, -140, 1950), (-260, -130, 2400), 1550.0, 1100.0)}


def pintado(nome, versao="cheia", n=None, pose=0, **k):
    """Prop com a pintura provisória. "vara_com_pano" = as duas peças no mesmo referencial (lista). `pose`: 1 parada, 2 alert, 3 order
    (vara a prumo, as tiras abertas 40 graus), com a vara em s 1100 na origem."""
    if nome == "vara_com_pano":
        obs = [pintado(x, versao, n) for x in CONJUNTO]
        if pose:
            mt = POSES[int(pose)]()
            mt.translation = -(mt.to_3x3() @ pega(1100.0))   # centro do quadro: s 1100
            M1 = pano_a_prumo(mt)
            mats = {"sec_pano_1": M1, "sec_pano_A": M1, "sec_pano_B": M1}
            if int(pose) == 3:                               # abrem para os lados, cada uma no seu pivô
                for o, g in (("A", -26), ("B", 26)):
                    q = Vector(PIVOS[f"sec_pano_{o}"][0]) / 1000
                    mats[f"sec_pano_{o}"] = M1 @ Matrix.Translation(q) @ Matrix.Rotation(math.radians(g), 4, "Z") @ Matrix.Translation(-q)
            deformar(obs[1], mats)
            for o in obs:
                o.data.transform(mt)
        return obs
    f, pintor, lado, _ = PROPS[nome]
    ob = f(versao, **k)
    B.aplicar_pintura(ob, pintor, n or (lado if versao == "cheia" else lado // 2))
    return ob


def exportar_avulsos():
    from blender_lib import preparar_cena
    for nome in ("vara_com_pano", "corda"):
        for v, arq in (("cheia", nome), ("leve", nome + "_leve")):
            preparar_cena()
            obs = pintado(nome, v, 1024 if v == "cheia" else 512)
            obs = obs if isinstance(obs, list) else [obs]
            for o in obs:
                o.vertex_groups.clear()                      # avulso: sem esqueleto
            B.exportar(obs, AQUI / "props" / f"{arq}.glb")
            for o in obs:
                print(f"[soeiro] {arq}: {o.name} {o['triangulos']} triângulos, {B.conferir(o)}")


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
