"""Props da Marinha Carreira (setor Props): canudo de recados com a correia, e a faca de mato. Ver props.md.

    import props
    ca = props.canudo("cheia"); props.posicionar(ca, arm, "mixamorig:Spine2", props.matriz_canudo())      # ou "leve"
    co = props.correia("cheia", caminho=[...], normal=f)                                                 # fita por cima da capinha
    fa = props.faca("cheia"); props.posicionar(fa, arm)                                                  # sec_arma

CANUDO: origem = o meio dele; +Z para a ponta de cima (a selada); +X = para longe das costas.
CORREIA: o referencial é o do caminho que receber (mm); sem caminho, o mundo, em medidas estimadas.
FACA: origem = centro da palma direita, no cabo; +Z para a ponta, a 270; -Y = para onde olha o fio; +X = face esquerda da lâmina.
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
import texturas as T                                                         # noqa: E402
from blender_lib import carregar_design, material                            # noqa: E402

# ==========================================================================
# Medidas do design (mm)
# ==========================================================================
CANA, CANA_R, TAMPA = 560.0, 33.0, 60.0
BAIXO, CIMA = (-160.0, 185.0, 956.0), (200.0, 185.0, 1384.0)
NOS = (-118.0, 74.0)                                         # os dois nós da cana, a contar do meio
FACA, LAMINA, CABO_R, PONTA = 340.0, (210.0, 46.0, 4.0), 14.0, 270.0
ORIGEM_S = 0.0
PEGAS_LOCAL = {"todas": {"direita": (0.0, 0.0, 0.0)}}

ZONAS = {"cana": 0, "tampa": 1, "tampa_topo": 2, "cordel": 3, "lacre": 4, "correia": 6, "correia_lado": 7, "lamina": 10, "fio": 11, "dorso": 12, "cabo": 14, "pomo": 15, "cordao": 16}
SUPERFICIES = {"cana": ("#C4AC74", 0.42, 0.0), "couro": ("#5E4330", 0.58, 0.0), "ferro": ("#77746E", 0.46, 0.95)}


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

def matriz_canudo(baixo_mm=BAIXO, cima_mm=CIMA, para_fora=(0, 1, 0)):
    """Atravessado nas costas, pelas duas pontas do design."""
    a, b = Vector(baixo_mm), Vector(cima_mm)
    return matriz((a + b) / 2, b - a, para_fora)


def matriz_na_pose(palma_mm=(-300, -180, 830), ponta_mm=(-273, -437, 749)):
    """Baixa, a ponta para a frente, o fio para o chão."""
    d = (Vector(ponta_mm) - Vector(palma_mm)).normalized()
    fio = Vector((0, 0, -1))
    fio = (fio - fio.dot(d) * d).normalized()                # -Y = fio, logo +X = Y × Z = -fio × d
    return matriz(palma_mm, d, (-fio).cross(d))


# ==========================================================================
# Canudo e correia
# ==========================================================================

def canudo(versao="cheia", m=None):
    """Cana de 560 × 66 com dois nós, tampas de couro de 60; a de cima atada e selada a lacre. `cana` e `couro`."""
    cheia = _cheia(versao)
    K, C = "cana", "couro"
    M = B.Malha()
    n = 10 if cheia else 7
    h, r = CANA / 2, CANA_R - 2.2
    aro = lambda z, q, f=0.0: [(q * (1 + f * math.cos(2 * g + 1)) * math.cos(g), q * (1 + f * math.cos(2 * g + 1)) * math.sin(g), z) for g in (2 * math.pi * k / n for k in range(n))]        # noqa: E731
    z0, z1 = -h + TAMPA - 6, h - TAMPA + 6
    if cheia:
        P = [(z0, r)] + [(z + d, r + e) for z in NOS for d, e in ((-9, 0), (1, 2.8), (10, -.4))] + [(z1, r)]
    else:
        P = [(z0, r * 1.04), (z1, r * 1.04)]
    B.loft(M, "cana", [aro(z, q, .012) for z, q in P], "cana", "cana", lambda i, j: f"ca{int(i > 3) if cheia else 0}", K, comp=[z for z, _ in P], de=n // 2)
    e = 1.0 if cheia else 1.04
    for sg, nome in ((-1, "tb"), (1, "tc")):
        # boca, aba dobrada, corpo; na de cima, o estrangulamento do atado
        q = [(TAMPA, r - .4), (TAMPA, r + 3.0), (TAMPA - 8, r + 2.2)] if cheia else [(TAMPA, (r + 2.5) * e)]
        if sg > 0 and cheia:
            q += [(39, r + 2.2), (33, r - .4), (27, r + 1.8)]
        q += [(5, r + 2.2), (0, r - 3)] if cheia else [(0, (r + 1) * e)]
        A = [aro(sg * (h - z), v, .012) for z, v in q]
        B.loft(M, nome, A, "tampa", nome, nome, C, comp=[-sg * z for z, _ in q] if cheia else None, de=n // 2)
        B.tampa(M, nome, A[-1], "tampa_topo", nome + "t", nome + "t", C, (1, 0, 0), (0, 1, 0))
    if cheia:
        for i, z in enumerate((h - 33.0,)):                  # cordel no estrangulamento (as duas voltas são pintadas)
            pts = aro(z, r + .6)
            A = []
            for p in pts + pts[:1]:
                v = Vector((p[0], p[1], 0)).normalized()
                A.append([tuple(Vector(p) + v * a + Vector((0, 0, b))) for a, b in ((2.0, 0), (-.8, 3.4), (-.8, -3.4))])
            B.loft(M, f"at{i}", A, "cordel", f"at{i}", f"at{i}", C)
        # lacre: pingo achatado por cima do nó, do lado de fora
        cx = r + 2.4
        A = [[(cx + a, q * math.cos(g) * (1 + .16 * math.sin(3 * g + .6)), h - 34 + q * 1.15 * math.sin(g) - (3.5 if math.sin(g) < -.8 else 0)) for g in (2 * math.pi * k / 8 for k in range(8))] for a, q in ((-1.5, 11.5), (2.8, 9.2))]
        B.loft(M, "lacre", A, "lacre", "lacre", "lacre", C, comp=[0, 5])
        B.tampa(M, "lacre", A[-1], "lacre", "lacret", "lacret", C, (0, 1, 0), (0, 0, 1))
    return B.montar(M, "canudo", _mats(m, K, C), ZONAS, ordem=(K, C))


def _caminho_padrao():
    """Da ponta de cima do canudo, por cima do ombro esquerdo, pelo peito, até à ponta de baixo, à direita. Mundo; capinha estimada."""
    return [(172, 176, 1352), (150, 120, 1356), (120, 50, 1346), (98, -30, 1318), (76, -92, 1262), (44, -128, 1190), (0, -140, 1118), (-52, -132, 1050), (-104, -98, 994), (-142, -34, 958), (-154, 50, 946),
            (-148, 130, 958), (-138, 172, 982)]


def correia(versao="cheia", m=None, caminho=None, normal=None, largura=24.0, grosso=3.0):
    """Fita de couro de 24 por um caminho aberto (mm), por cima do pano. `normal(p)` = para fora do pano (padrão: para longe do eixo do
    tronco). `couro`. Sai sem pesos: copie os da capinha, ponto a ponto."""
    M = B.Malha()
    normal = normal or (lambda p: (p[0], p[1] - 25, max(0, p[2] - 1270) * 1.6))
    _fita(M, "co", caminho or _caminho_padrao(), normal, largura, grosso, 26 if _cheia(versao) else 10, "correia", "couro")
    return B.montar(M, "correia_do_canudo", _mats(m, "couro"), ZONAS)


# ==========================================================================
# Faca
# ==========================================================================

def _y_dorso(z):
    """O dorso vai direito e cai para o fio nos últimos 62."""
    return 19.0 - 39.0 * float(np.clip((z - (PONTA - 62)) / 62, 0, 1)) ** 1.75


def _y_fio(z):
    """Fio direito, comido no meio."""
    return -27.0 + 3.2 * math.exp(-((z - 158) / 30) ** 2) + 7.0 * float(np.clip((z - (PONTA - 26)) / 26, 0, 1)) ** 2


def faca(versao="cheia", m=None):
    """340: lâmina de 210 × 46 × 4 com o dorso grosso e a ponta caída para o fio; cabo de 130 forrado de couro, com cordão. `ferro` e `couro`."""
    cheia = _cheia(versao)
    F, C = "ferro", "couro"
    M = B.Malha()
    Z_ = [56, 62, 100, 140, 176, 208, 232, 252, 263] if cheia else [56, 160, 212, 250]
    A = []
    for z in Z_:
        d, f = _y_dorso(z), _y_fio(z)
        if z < 60:                                           # a raiz entra no cabo
            d, f = 13, -13
        larg = d - f
        b = f + min(15.0, larg * .55)                         # onde começa o bisel
        e = 2.0 * min(1, larg / 26 + .25)
        A.append([(-e, d, z), (-e * .82, b, z), (0, f, z), (e * .82, b, z), (e, d, z)] if cheia else [(-e, d, z), (0, f, z), (e, d, z)])
    n = len(A[0])
    zona = lambda i, j: ("lamina", "fio", "fio", "lamina", "dorso")[j] if cheia else ("lamina", "lamina", "dorso")[j]              # noqa: E731
    ilha = lambda i, j: "dorso" if j == n - 1 else "fa" if j < n // 2 else "fb"                # noqa: E731
    for i in range(len(A) - 1):
        for j in range(n):
            k = (j + 1) % n
            q = [A[i][j], A[i][k], A[i + 1][k], A[i + 1][j]]
            uv = [(p[0] * 1.0, p[2]) if j == n - 1 else (p[1] * (1 if j < n // 2 else -1), p[2]) for p in q]
            M.f("lam", q, uv, zona(i, j), f"l{j}", ilha(i, j), F, dens=1.0)
    pt = (0.0, _y_fio(PONTA) + .5, PONTA)
    for j in range(n):
        k = (j + 1) % n
        q = [A[-1][j], A[-1][k], pt]
        M.f("lam", q, [(p[0], p[2]) if j == n - 1 else (p[1] * (1 if j < n // 2 else -1), p[2]) for p in q], zona(0, j), f"l{j}", ilha(0, j), F)
    # cabo: cheio na palma, com bico no fundo para não fugir da mão
    lados = 10 if cheia else 6
    P = [(-69.5, 9, 10.5, -2), (-67, 12.5, 15.5, -2), (-58, 13.2, 16, -1), (-44, 11.8, 13.4, 0), (-8, 13.6, 15.2, .5), (28, 12.2, 13.6, 0), (52, 13.6, 15.6, 0), (59, 13.0, 15.0, 0), (61, 9.0, 12.0, 0)] if cheia else [(-69, 13, 16, -2), (-36, 13, 15, 0), (60, 13.5, 16, 0)]
    R = [[(rx * math.cos(g), cy + ry * math.sin(g), z) for g in (2 * math.pi * k / lados for k in range(lados))] for z, rx, ry, cy in P]
    B.loft(M, "cabo", R, "cabo", "cabo", "cabo", C, comp=[p[0] for p in P], de=lados // 4)
    B.tampa(M, "cabo", R[0], "pomo", "pomo", "pomo", C, (1, 0, 0), (0, 1, 0))
    if cheia:
        B.tampa(M, "cabo", R[-1], "cabo", "boca", "boca", C, (1, 0, 0), (0, 1, 0))
        # cordão: sai de um furo no fundo do cabo e cai em laço; nesta pose o chão está para -Y
        cam = [(0, -9, -56), (6, -20, -64), (9, -38, -72), (6, -58, -74), (0, -66, -72), (-6, -58, -70), (-8, -38, -68), (-5, -20, -62), (0, -8, -55)]
        B.loft(M, "cord", B.tubo_no_caminho(cam, 1.9, 3), "cordao", "cord", "cord", C)
    return B.montar(M, "faca_de_mato", _mats(m, F, C), ZONAS, ordem=(F, C))


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final): campos em props_base.campos
# ==========================================================================

def _k(grupo):
    return {a: B.lin(b) for a, b in carregar_design(AQUI)["cores_pintadas"][grupo].items()}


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


def pintor_canudo(c):
    L, zona, N, Z = c["loc"], c["zona"], len(c["loc"]), ZONAS
    z, a = L[:, 2], np.arctan2(L[:, 1], L[:, 0])
    k = _k("cana")
    # cana: casca lisa, risca fina ao comprido, nós com anel escuro e cicatriz
    f1, f2 = B.ruido(L, 1.1, 71, 2, (1, 1, 60)), B.ruido(L, 5.5, 72, 2, (1, 1, 30))
    larga = B.ruido(L, 60, 73, 2, (1, 1, 2.2))
    cor = B.tinta(np.broadcast_to(k["base"], (N, 3)), k["crista"], np.clip(.24 + .34 * f1 + .38 * f2 + .34 * larga, 0, 1))
    cor = B.tinta(cor, k["vale"], np.clip(-.30 * f1 - .45 * f2 - .25 * larga, 0, .7))
    dn = np.min([np.abs(z - x + 1.5 * np.sin(a + i)) for i, x in enumerate(NOS)], 0)
    sg = np.where(np.abs(z - NOS[0]) < np.abs(z - NOS[1]), z - NOS[0], z - NOS[1])
    cor = B.tinta(cor, k["vale"] * .45, .88 * np.exp(-((sg - 5.5) / 1.5) ** 2))
    cor = B.tinta(cor, k["crista"] * 1.08, .60 * np.exp(-((sg + 2) / 3) ** 2))
    cor = B.tinta(cor, k["vale"], .40 * B.suave(26, 4, sg) * (sg > 5))
    # riscos de unha: um por recado levado, aos molhos
    ang = np.remainder(a - .25 + np.pi, 2 * np.pi) - np.pi
    risco = np.zeros(N)
    for i in range(9):
        zz = -44 + i * 7.5 + 1.8 * math.sin(i * 2.3)
        risco = np.maximum(risco, np.exp(-((z - zz - .06 * ang * 33) / .75) ** 2) * B.suave(9 + 2 * math.sin(i * 1.7), 7, np.abs(ang * 33 + 2 * math.sin(i))))
    cor = B.tinta(cor, k["vale"] * .40, .9 * risco)
    costas = B.suave(.15, .75, -np.cos(a) + .25 * B.ruido(L, 22, 74, 2))                                     # escurecida onde roça nela
    cor = B.tinta(cor, k["vale"] * 1.05, .55 * costas)
    cor = cor * (1 - .45 * B.suave(CANA / 2 - TAMPA - 16, CANA / 2 - TAMPA + 1, np.abs(z)))[:, None]
    rug = .42 - .05 * f2 + .06 * costas - .07 * np.exp(-(dn / 6) ** 2) + .2 * risco
    h = .06 * f1 + .10 * f2 - .7 * np.exp(-((sg - 5.5) / 1.4) ** 2) - .45 * risco
    w = c["mat"] == "couro"
    if w.any():
        P, zz, aa, zn = L[w], np.abs(z[w]), a[w], zona[w]
        dz = CANA / 2 - zz                                   # distância à ponta
        kc = _k("couro")
        gasto = np.clip(.8 * np.exp(-((dz - 3) / 3) ** 2) + .55 * np.exp(-((dz - TAMPA + 3) / 2.6) ** 2), 0, 1)
        co, ru, hh = _couro(P, 0, gasto)
        cima = z[w] > 0
        fr = np.abs(np.sin(aa * 9 + .8 * np.sin(aa * 4))) * cima * np.exp(-((dz - 33) / 17) ** 2)                # franzido do atado
        co = B.tinta(co, kc["vinco"] * .7, .75 * B.suave(.55, .05, fr) * cima * np.exp(-((dz - 33) / 15) ** 2))
        # costura ao comprido da tampa
        dc = (np.remainder(aa - 2.5 + np.pi, 2 * np.pi) - np.pi) * CANA_R
        co = B.tinta(co, kc["vinco"] * .5, .8 * np.exp(-(dc / .9) ** 2) * (dz > 2))
        pt = B.suave(.8, .4, np.abs(np.abs(dc) - 3.2)) * B.suave(1.6, 1.2, np.abs(np.remainder(dz, 5) - 2.5))
        co = B.tinta(co, k["base"], .75 * pt)
        cd = zn == Z["cordel"]
        fio = np.sin((aa * CANA_R + P[:, 2] * 1.2) * 2 * np.pi / 4.2)
        meio = np.exp(-((P[:, 2] - CANA / 2 + 33) / .55) ** 2)                                              # a junta entre as duas voltas
        co[cd] = (k["base"] * .62 * ((1 + .35 * fio) * (1 - .75 * meio))[:, None])[cd]
        la = zn == Z["lacre"]
        nl = B.ruido(P, 5, 75, 2)
        r = np.hypot(P[:, 1], (P[:, 2] - CANA / 2 + 33) / 1.15)
        marca = B.suave(7.5, 4.5, r + 1.2 * nl)                                                              # a marca do polegar, funda e lisa
        co[la] = (kc["lacre"] * (1.5 + .5 * nl)[:, None] * (1 - .35 * marca)[:, None])[la]
        ru = np.where(cd, .85, np.where(la, .34 + .08 * nl, ru))
        hh = np.where(cd, .3 * fio, np.where(la, .4 * nl - 1.6 * marca, hh + .8 * fr - .5 * np.exp(-(dc / .9) ** 2)))
        cor[w], rug[w], h[w] = co, ru, hh
    return np.clip(cor, 0, 1), np.clip(rug, .30, .92), np.zeros(N, np.float32), h


def pintor_correia(c):
    cor, rug, h = _pintar_fita(c["rel"][:, 0], c["rel"][:, 1], c["zona"] == ZONAS["correia"], 12.0)
    return np.clip(cor, 0, 1), rug, np.zeros(len(h), np.float32), h


def pintor_faca(c):
    L, zona, N, Z = c["loc"], c["zona"], len(c["loc"]), ZONAS
    cor, rug, met, h = np.zeros((N, 3), np.float32), np.zeros(N), np.zeros(N), np.zeros(N)
    w = c["mat"] == "ferro"
    P, zn = L[w], zona[w]
    k = _k("ferro")
    y, z = P[:, 1], P[:, 2]
    yf = -27.0 + 3.2 * np.exp(-((z - 158) / 30) ** 2) + 7.0 * np.clip((z - (PONTA - 26)) / 26, 0, 1) ** 2
    d = np.maximum(y - yf, 0)                                # distância ao fio
    fio = B.suave(5.8, 4.4, d + .7 * B.ruido(P, 9, 91, 2))
    bis = B.suave(17, 13, d + 1.2 * B.ruido(P, 16, 92, 2))
    # riscos de pedra: no bisel, de través; no corpo, ao comprido
    r1 = B.ruido(np.stack([y * .12 + z * .5, 0 * y, z - .45 * y], 1).astype(np.float32), 1.1, 93, 2, (1, 1, 1))
    r2 = B.ruido(np.stack([y, 0 * y, z * .05], 1).astype(np.float32), 1.3, 94, 2)
    n1, n2 = B.ruido(P, 24, 95, 3), B.ruido(P, 4, 96, 3)
    dorso = zn == Z["dorso"]
    # corpo com a casca escura da forja, gasta em clareiras; bisel e fio trazidos a brilho na pedra
    lim = B.suave(-.15, .45, n1 + .30 * n2 + .7 * B.suave(110, 250, z) - .25)
    mt_ = B.martelado(P, 24, .32, 97)[0]
    co = B.tinta(np.broadcast_to(k["base"], (len(P), 3)), k["vale"], np.clip(.72 - .70 * lim - .20 * r2, 0, .85) * (1 - bis))
    co = B.tinta(co, k["fio"], np.clip(.20 * lim + .14 * r2, 0, .8) * (1 - bis))
    co = B.tinta(co, k["fio"] * (1.10 + .16 * r1)[:, None], .85 * bis)
    co = B.tinta(co, k["fio"] * 1.62, np.clip(.95 * fio + .45 * dorso * B.suave(-.3, .4, n1), 0, 1))
    ferr = np.float32([.20, .085, .045])                     # a ferrugem do ferro comum, puxada do vale
    fe = B.suave(.05, .60, .8 * n2 + .5 * B.ruido(P, 9, 98, 3) + .95 * B.suave(100, 58, z) - .50) * (1 - fio)
    co = B.tinta(co, (.35 * k["vale"] + .65 * ferr) * (1 + .5 * n2)[:, None], .85 * fe)
    cor[w], met[w] = co, (.95 - .22 * fio) * (1 - .85 * fe)
    rug[w] = np.clip(.46 + .10 * (1 - lim) + .07 * r2 - .16 * bis - .09 * fio + .05 * r1 * bis + .35 * fe, .22, .9)
    h[w] = .05 * r1 * bis + (.06 * r2 + mt_) * (1 - bis) + .10 * n2 * fe - .35 * np.exp(-((d - 15) / 1.0) ** 2) * ~dorso
    w = ~w
    P, zn = L[w], zona[w]
    kc = _k("couro")
    a, z = np.arctan2(P[:, 1], P[:, 0]), P[:, 2]
    volta = np.remainder(z / 17 + a / (2 * np.pi), 1)        # tira enrolada, cada volta a montar na de baixo
    beira = np.minimum(volta, 1 - volta) * 17
    palma = np.exp(-((z + 2) / 34) ** 4)
    co, ru, hh = _couro(P, 9, np.clip(.45 * palma + .65 * B.suave(.78, .97, volta) + .5 * (z < -62), 0, 1))
    cabo = zn == Z["cabo"]
    co = B.tinta(co, kc["vinco"] * .55, .85 * np.exp(-(beira / .9) ** 2) * cabo)
    cd = zn == Z["cordao"]
    fio_ = np.sin((c["rel"][w][:, 1] + c["rel"][w][:, 0] * .8) * 2 * np.pi / 5)
    co[cd] = (kc["quina"] * (1.15 + .35 * fio_)[:, None])[cd]
    cor[w], rug[w] = co, np.where(cd, .82, ru - .12 * palma)
    h[w] = np.where(cd, .3 * fio_, hh + (.9 * volta - .45) * cabo)
    return np.clip(cor, 0, 1), np.clip(rug, .22, .92), met, h


# ==========================================================================
# Avulsos e folha
# ==========================================================================
#        nome: (função, pintor, lado da textura, osso)
PROPS = {"canudo": (canudo, pintor_canudo, 1024, "mixamorig:Spine2"), "correia": (correia, pintor_correia, 1024, None), "faca": (faca, pintor_faca, 1024, "sec_arma")}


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
            print(f"[marinha] {arq}: {o['triangulos']} triângulos, {B.conferir(o)}")


if __name__ == "__main__":
    if "folha" in sys.argv:
        import folha_props
        folha_props.rodar(sys.modules["__main__"], [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    exportar_avulsos()
