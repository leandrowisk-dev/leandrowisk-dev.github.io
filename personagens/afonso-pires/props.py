"""Props do Afonso Pires (setor Props): funda, pedra, bolsa de pedras, chocalho entupido e faca na bainha. Ver props.md.

    import props
    fu, pe = props.funda("cheia"), props.pedra("cheia")          # ou "leve"
    PIVOS, LIMITES                                               # ossos da funda, para o Modelador e o Animador
    props.na_pose()                                              # {osso: matriz prop -> mundo} da funda parada

FUNDA, referencial (metros): origem = dedeira, na palma DIREITA; +Z = ao longo das cordas, para a pedra;
±X = separa as duas cordas (-X a presa, +X a de largar); Y = largura da trança. Descanso: esticada, dobrada,
com as cordas juntas e a pedra no malhete.
PEDRA: origem = centro. Na funda, `sec_pedra` fica em (0, 0, 685).
BOLSA: origem = meio da boca; +Z para cima; -Y = para fora da anca; ±X = comprimento.
CHOCALHO: origem = face da frente do cinto, a meia altura; pende em -Z; -Y para fora.
FACA: origem = face de fora do cinto; +Z = para o cabo; -Y para fora.

Rodar `python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png.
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
CORDA_L, CORDA_E = 12.0, 5.0                 # trança chata
Z0, ZM = 29.0, 668.0                         # 640 de corda, da dedeira ao malhete
XM, MALHETE = 28.0, 120.0                    # meia distância entre as pontas do malhete; arco dele
YK = 12.0                                    # o nó de largar fica 12 ao lado da dedeira, para o polegar
JUNTA, MISTURA = 320.0, 40.0                 # dobra do meio da corda; pesos misturados em 80
CURTA = 24.0                                 # mistura da corda com o malhete
_F = 1.9449                                  # meio arco do malhete: 120 de pano entre pontas a 56
RM = MALHETE / 2 / _F
ZC = ZM - RM * math.cos(_F)
PEDRA = (46.0, 52.0, 38.0)                   # x, y, z no malhete
Z_PEDRA = ZC + RM - CORDA_E - PEDRA[2] / 2 - 1.2         # assente no pano, sem o furar

ZONAS = {"dedeira": 0, "corda_a": 1, "corda_b": 2, "no": 3, "malhete": 4, "malhete_dentro": 5, "no_b": 6,
         "pedra": 8,
         "bolsa": 10, "bolsa_fundo": 11, "bolsa_boca": 12, "bolsa_dentro": 13, "aba": 14,
         "chapa": 20, "chapa_dentro": 21, "asa": 22, "rebite": 23, "la": 24, "atilho": 25,
         "bainha": 30, "bainha_ponta": 31, "cabo": 32, "virola": 33, "cabo_ponta": 34, "passador": 35}
SUPERFICIES = {"la": ("#C9BC9C", 0.88, 0.0), "pedra": ("#8C8A86", 0.82, 0.0), "couro": ("#7A5334", 0.62, 0.0),
               "ferro": ("#6B6560", 0.58, 0.85)}


def _mats(m, *chaves):
    m = m or {}
    return {k: m.get(k) or material(k, *SUPERFICIES[k]) for k in chaves}


def _confere_versao(v):
    if v not in ("cheia", "leve"):
        raise ValueError(f"versao = {v!r}: use 'cheia' ou 'leve'")


# ==========================================================================
# Funda: eixos, pivôs, pesos e cadeia
# ==========================================================================

def eixo_a(z):
    """Centro da corda PRESA (a da dedeira) em z."""
    t = (z - Z0) / (ZM - Z0)
    return Vector((-3.4 + (3.4 - XM) * t, 0, z))


def eixo_b(z):
    """Centro da corda DE LARGAR em z."""
    t = (z - Z0) / (ZM - Z0)
    return Vector((3.4 + (XM - 3.4) * t, YK * (1 - t), z))


# pivô no descanso (mm, referencial da funda) e pai; o Z local do osso segue `para`
PIVOS = {"sec_arma": ((0, 0, 0), "mixamorig:RightHand", "+Z"),
         "sec_funda_2": (tuple(eixo_a(JUNTA)), "sec_arma", "+Z"),
         "sec_funda_malha": (tuple(eixo_a(ZM)), "sec_funda_2", "+Z"),
         "sec_funda_solta1": (tuple(eixo_b(ZM)), "sec_funda_malha", "-Z"),
         "sec_funda_solta2": (tuple(eixo_b(JUNTA)), "sec_funda_solta1", "-Z"),
         "sec_pedra": ((0, 0, Z_PEDRA), "sec_funda_malha", "+Z")}
# maior dobra (graus, em volta de Y local): a 100 a trança perde um terço da grossura no meio da curva, a 120 metade
LIMITES = {"sec_funda_2": 120, "sec_funda_malha": 110, "sec_funda_solta1": 110, "sec_funda_solta2": 120}


def pesar_funda(ob):
    """Grupos de vértices dos cinco ossos. A dobra do meio ocupa 80 mm de corda. Junto ao malhete, só os
    últimos 24, até metade: o pivô está no fim da corda, e com 80 ela saía em S."""
    g = {n: ob.vertex_groups.new(name=n) for n in PIVOS if n != "sec_pedra"}
    zona = ob.data.attributes["zona"].data
    z_de = {}
    for p in ob.data.polygons:
        for i in p.vertices:
            z_de.setdefault(i, zona[p.index].value)
    loc = ob.data.attributes["loc"].data
    for i, zn in z_de.items():
        z = loc[i].vector[2]
        meio = float(np.clip((z - JUNTA + MISTURA) / (2 * MISTURA), 0, 1))
        meio = meio * meio * (3 - 2 * meio)                  # em S: com peso reto a corda recua antes da dobra
        fim = .5 * float(B.suave(ZM - CURTA, ZM, z))
        if zn in (ZONAS["malhete"], ZONAS["malhete_dentro"]):
            w = {"sec_funda_malha": 1}
        elif zn == ZONAS["corda_a"]:
            w = {"sec_arma": 1 - meio, "sec_funda_2": meio * (1 - fim), "sec_funda_malha": meio * fim}
        elif zn in (ZONAS["corda_b"], ZONAS["no_b"]):
            w = {"sec_funda_solta2": 1 - meio, "sec_funda_solta1": meio * (1 - fim), "sec_funda_malha": meio * fim}
        else:
            w = {"sec_arma": 1}
        for n, x in w.items():
            if x > 1e-4:
                g[n].add([i], x, "REPLACE")
    return ob


def cadeia(H, JA, A, B_, JB, K, normal):
    """{osso: matriz 4x4 em mm, descanso -> mundo} a partir dos pontos da funda no mundo (mm): dedeira H, dobra JA, pontas do
    malhete A e B, dobra JB, nó K. `normal` = Y local, a largura da trança. A pedra sai pelo malhete."""
    n = Vector(normal).normalized()

    def eixos(z, y):
        z = Vector(z).normalized()
        y = (y - y.dot(z) * z).normalized()
        return Matrix((y.cross(z), y, z)).transposed()

    def base(z, onde, repouso, z0=(0, 0, 1)):                # z0 = direção do elo no descanso (as cordas abrem 2°)
        R = eixos(z, n) @ eixos(z0, Vector((0, 1, 0))).transposed()
        return Matrix.Translation(onde) @ R.to_4x4() @ Matrix.Translation(-Vector(repouso))
    H, JA, A, B_, JB, K = (Vector(p) for p in (H, JA, A, B_, JB, K))
    x = (B_ - A).normalized()
    out = {"sec_arma": base(JA - H, H, (0, 0, 0), eixo_a(JUNTA)), "sec_funda_2": base(A - JA, JA, eixo_a(JUNTA), eixo_a(ZM) - eixo_a(JUNTA)),
           "sec_funda_malha": base(x.cross(n), A, eixo_a(ZM)),
           "sec_funda_solta1": base(B_ - JB, B_, eixo_b(ZM), eixo_b(ZM) - eixo_b(JUNTA)),
           "sec_funda_solta2": base(JB - K, JB, eixo_b(JUNTA), eixo_b(JUNTA) - eixo_b(0))}
    out["sec_pedra"] = out["sec_funda_malha"].copy()
    return out


def _dois_elos(P, Q, a, b, baixo=(0, 0, -1)):
    """Dobra entre P e Q com elos de a e b, do lado de `baixo`."""
    P, Q = Vector(P), Vector(Q)
    d = Q - P
    L = min(max(d.length, abs(a - b) + 1), a + b - .01)
    u = d.normalized()
    v = Vector(baixo)
    v = (v - v.dot(u) * u).normalized()
    c = (a * a - b * b + L * L) / (2 * L)
    return P + u * c + v * math.sqrt(max(a * a - c * c, 0))


def na_pose(direita_mm=(-300, -260, 960), esquerda_mm=(120, -430, 930)):
    """A funda parada, em U: dedeira na direita, malhete com a pedra na palma esquerda. Matrizes em mm."""
    H, E = Vector(direita_mm), Vector(esquerda_mm)
    J = _dois_elos(H, E, JUNTA, Z_PEDRA - JUNTA)
    z = (E - J).normalized()
    n = (E - H).cross(Vector((0, 0, 1))).normalized()
    x = n.cross(z)
    pa = E - z * (Z_PEDRA - ZM)
    A, B_ = pa - x * XM, pa + x * XM
    K = H + n * YK
    return cadeia(H, _dois_elos(H, A, JUNTA, ZM - JUNTA), A, B_, _dois_elos(B_, K, ZM - JUNTA, JUNTA), K, n)


def girando(mao_mm=(-260, -520, 1500), direcao=(-.94, .10, .29), normal=(0, 0, 1)):
    """A funda esticada pela pedra: é o descanso, virado para `direcao`."""
    H, z, n = Vector(mao_mm), Vector(direcao).normalized(), Vector(normal)
    n = (n - n.dot(z) * z).normalized()
    R = Matrix((n.cross(z), n, z)).transposed()
    p = lambda v: H + R @ Vector(v)                                          # noqa: E731
    return cadeia(H, p(eixo_a(JUNTA)), p(eixo_a(ZM)), p(eixo_b(ZM)), p(eixo_b(JUNTA)), p(eixo_b(0)), n)


def aberta(mao_mm=(60, -640, 900), normal=(0, -1, 0), baixo=(0, 0, -1)):
    """Depois de largar: uma linha só, pendurada pela dedeira."""
    H, u, n = Vector(mao_mm), Vector(baixo).normalized(), Vector(normal)
    a, b = JUNTA, ZM - JUNTA
    A = H + u * (a + b)
    B_ = A + u * 2 * XM
    return cadeia(H, H + u * a, A, B_, B_ + u * b, B_ + u * (a + b), n)


def deformar(ob, mats):
    """Aplica as matrizes (mm) pelos grupos de vértices: só para conferir e para a folha."""
    g = {x.index: x.name for x in ob.vertex_groups}
    M = {k: np.array(v) for k, v in mats.items()}
    V = []
    for v in ob.data.vertices:
        p, q = np.array([*(v.co * 1000), 1.0]), np.zeros(3)
        for w in v.groups:
            q += w.weight * (M[g[w.group]] @ p)[:3]
        V.append(q / 1000)
    ob.data.vertices.foreach_set("co", np.array(V, np.float32).ravel())
    if ob.data.has_custom_normals:                           # as normais gravadas eram as do descanso
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    ob.data.update()
    return ob


# ==========================================================================
# Funda e pedra
# ==========================================================================

def _tira(eixo, z, larg, cheia):
    """Secção da trança em z: chata, de quinas moles."""
    c = eixo(z)
    q = [(.5, 0), (.30, .5), (-.30, .5), (-.5, 0), (-.30, -.5), (.30, -.5)] if cheia else [(.5, 0), (0, .5), (-.5, 0), (0, -.5)]
    e = CORDA_E if cheia else CORDA_E * 1.25
    return [(c.x + v * e, c.y + u * larg, z) for u, v in q]


def _malhete(M, cheia):
    """Losango trançado, curvado em berço em volta da pedra: 120 ao longo do arco, 70 de largo, 18 de fundo."""
    K = "la"
    ns, nv = (12, 6) if cheia else (6, 2)
    dentro, fora = [], []
    for i in range(ns + 1):
        t = i / ns
        a = -_F + 2 * _F * t
        larg = CORDA_L + (70 - CORDA_L) * math.sin(math.pi * t) ** .85
        c, s = math.cos(a), math.sin(a)
        L1, L2 = [], []
        for j in range(nv + 1):
            v = -1 + 2 * j / nv
            sobe = 18 * (larg - CORDA_L) / 58 * v * v
            borda = 1 - .45 * (abs(v) == 1)
            for L, e in ((L1, RM - CORDA_E * (1 + borda) / 2), (L2, RM - CORDA_E * (1 - borda) / 2)):
                r = e - sobe
                L.append(((r * s, v * larg / 2 * (1 - .05 * v * v), ZC + r * c), (v * larg / 2, (t - .5) * MALHETE)))
        dentro.append(L1)
        fora.append(L2)
    for lado, G, sg in (("malhete_dentro", dentro, 1), ("malhete", fora, -1)):
        for i in range(ns):
            for j in range(nv):
                q = [G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]]
                M.f("malhete", [p for p, _ in q], [(sg * r[0], r[1]) for _, r in q], lado, "pano", lado, K, [r for _, r in q])
    for j, n in ((0, "ba"), (nv, "bb")):
        for i in range(ns):
            q = [dentro[i][j], fora[i][j], fora[i + 1][j], dentro[i + 1][j]]
            M.f("malhete", [p for p, _ in q], [(e, r[1]) for e, (_, r) in zip((0, 3, 3, 0), q)], "malhete", "pano", n, K, [r for _, r in q])
    for i, n in ((0, "pa"), (ns, "pb")):                     # topos, enterrados na corda
        q = dentro[i] + fora[i][::-1]
        M.f("malhete", [p for p, _ in q], [(r[0], e) for e, (_, r) in zip([0] * (nv + 1) + [4] * (nv + 1), q)], "malhete", n, n, K, [r for _, r in q], dens=.5)


def _gomo(M, nome, c, r, mat, zona, n=6, alto=1.0, giro=0.0):
    """Nó pequeno: gomo torto, com cintura."""
    A = [[(c[0] + r * e * math.cos(a) * (1 + .12 * math.sin(2 * a + giro)), c[1] + r * e * math.sin(a), c[2] + h * r * alto + .15 * r * math.sin(a + giro)) for a in (2 * math.pi * k / n + giro for k in range(n))]
         for h, e in ((-1, .35), (-.45, .92), (.35, 1.0), (1, .40))]
    B.loft(M, nome, A, zona, "no", nome, mat)
    for k in (0, -1):
        B.tampa(M, nome, A[k], zona, "no", f"{nome}t{k}", mat, (1, 0, 0), (0, 1, 0))


def funda(versao="cheia", m=None):
    """A funda no descanso: dedeira, duas cordas, malhete e nó de largar. Uma malha, `la`, já com os grupos dos cinco ossos.
    `rel` do malhete = (mm do eixo, mm ao longo). Tem um anel a cada 10 nas dobras."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    K = "la"
    M = B.Malha()
    larg = CORDA_L if cheia else 14.0
    dobra = [280, 290, 300, 310, 320, 330, 340, 350, 360]
    if cheia:
        Z = [Z0 - 3, 44, 74, 104, 134, 164, 194, 224, 252, *dobra, 390, 420, 450, 480, 510, 540, 566, 588, 603, 618, 633, 648, 660, ZM + 2]
    else:
        Z = [Z0 - 3, 150, 280, 300, 320, 340, 360, 480, 588, ZM + 2]
    B.loft(M, "a", [_tira(eixo_a, z, larg, cheia) for z in Z], "corda_a", "corda", lambda i, j: f"a{i * (4 if cheia else 3) // len(Z)}", K, comp=Z)
    Zb = [16, *Z[1:]]
    B.loft(M, "b", [_tira(eixo_b, z, larg, cheia) for z in Zb], "corda_b", "corda", lambda i, j: f"b{i * (4 if cheia else 3) // len(Z)}", K, comp=Zb)
    _malhete(M, cheia)
    # dedeira: a própria trança dobrada num laço de 34 e cosida
    n = 14 if cheia else 7
    r = 17 + CORDA_E / 2
    A = []
    for k in range(n + 1):
        t = 2 * math.pi * (k % n) / n
        q = [(.5, 0), (0, .5), (-.5, 0), (0, -.5)] if cheia else [(.5, .3), (-.5, .3), (0, -.5)]
        A.append([((r + v * CORDA_E) * math.sin(t), u * larg * .92, (r + v * CORDA_E) * math.cos(t)) for u, v in q])
    B.loft(M, "dedeira", A, "dedeira", "corda" if cheia else lambda i, j: f"dd{j}", lambda i, j: f"d{i * 2 // n}", K)
    if cheia:
        _gomo(M, "no_a", (-2.2, 0, 27), 6.0, K, "no", 6, 1.15)
        _gomo(M, "no_b", tuple(eixo_b(12)), 6.5, K, "no_b", 6, 1.0, .8)
    else:
        _gomo(M, "no_b", tuple(eixo_b(12)), 7.0, K, "no_b", 4)
    return pesar_funda(B.montar(M, "funda", _mats(m, K), ZONAS))


def _seixo(M, nome, n, faixas, mt=None, corta=None):
    """Seixo rolado de granito, 46 × 52 × 38, com duas faces de lasca. `corta` = só o que fica acima desse seno (na bolsa)."""
    a, b, c = PEDRA[0] * .512, PEDRA[1] * .532, PEDRA[2] * .5
    mt = mt or Matrix()

    def p(th, ph):
        d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
        r = 1 + .045 * math.sin(2 * ph + .7) * math.sin(th) + .035 * math.sin(3 * ph + 2 * math.cos(th)) + .03 * math.cos(2 * th + 1)
        q = Vector((d.x * a * r, d.y * b * r, d.z * c * (1 + .05 * d.x - .04 * d.y)))
        for w, e in ((Vector((.62, .55, .56)).normalized(), .86), (Vector((-.70, .25, -.67)).normalized(), .88), (Vector((.15, -.93, .34)).normalized(), .93)):
            alto = q.x * w.x / a + q.y * w.y / b + q.z * w.z / c         # lascas: a água comeu o canto
            if alto > e:
                q -= Vector((w.x * a, w.y * b, w.z * c)) * (alto - e) * .85
        return q
    R = [[p(math.pi * (i + 1) / (faixas + 1), 2 * math.pi * (k + .5 * (i % 2)) / n) for k in range(n)] for i in range(faixas)]
    topo, base = p(0, 0), p(math.pi, 0)
    M.loc[nome] = lambda q, inv=mt.inverted(): tuple(inv @ Vector(q))
    P = lambda q: tuple(mt @ q)                                              # noqa: E731
    meio = faixas // 2 if corta is None else faixas

    def uv(i, k, cima):                                      # leque: raio = caminho desde o polo
        th = math.pi * (i + 1) / (faixas + 1)
        th = th if cima else math.pi - th
        ph = 2 * math.pi * (k + .5 * (i % 2)) / n
        return (22 * th * math.cos(ph) * (1 if cima else -1), 22 * th * math.sin(ph))
    for k in range(n):
        j = (k + 1) % n
        M.f(nome, [P(topo), P(R[0][k]), P(R[0][j])], [(0, 0), uv(0, k, 1), uv(0, j, 1)], "pedra", "pedra", nome + "c", "pedra")
        if corta is None:
            M.f(nome, [P(base), P(R[-1][j]), P(R[-1][k])], [(0, 0), uv(faixas - 1, j, 0), uv(faixas - 1, k, 0)], "pedra", "pedra", nome + "b", "pedra")
    for i in range(faixas - 1):
        if corta is not None and i >= corta:
            break
        cima = i < meio
        for k in range(n):
            j = (k + 1) % n
            A0, A1, B0, B1 = (i, k), (i, j), (i + 1, k), (i + 1, j)
            tri = ((A0, B0, A1), (A1, B0, B1)) if i % 2 == 0 else ((A0, B0, B1), (A0, B1, A1))
            for t in tri:
                # na emenda do leque o ângulo é contínuo: usa k sem o resto
                kk = [(x, y if y >= k else y + n) for x, y in t]
                M.f(nome, [P(R[x][y]) for x, y in t], [uv(x, y, cima) for x, y in kk], "pedra", "pedra", nome + ("c" if cima else "b"), "pedra")


def pedra(versao="cheia", m=None):
    """O seixo: uma malha, `pedra`, origem no centro. É a do malhete e a do projétil."""
    _confere_versao(versao)
    M = B.Malha()
    _seixo(M, "pedra", *((10, 6) if versao == "cheia" else (5, 4)))
    return B.montar(M, "pedra", _mats(m, "pedra"), ZONAS)


# ==========================================================================
# Bolsa de pedras
# ==========================================================================
#        x, y, z do centro, giro (x, y, z) em graus
NA_BOLSA = ((-22, -9, -9, 20, 10, 95), (64, -5, -9, -15, 25, 100), (-66, 3, -15, 35, -20, 60), (23, 4, -16, 60, 10, 85))
ALCAS = ((-109.0, 0.0, 34.0), (109.0, 0.0, 34.0))            # onde a correia de 38 passa
#        z, meio comprimento, meia espessura
_PERFIL = ((-200, 58, 20), (-194, 86, 36), (-172, 109, 50), (-132, 120, 55), (-88, 116, 50), (-46, 106, 43), (-16, 105, 42), (0, 109, 46))


def _bolsa_ponto(z, t, folga=0.0):
    a = B.interp(z, [p[0] for p in _PERFIL], [p[1] for p in _PERFIL]) + folga
    b = B.interp(z, [p[0] for p in _PERFIL], [p[2] for p in _PERFIL]) + folga
    c, s = math.cos(t), math.sin(t)
    e = 2 / 2.5
    x, y = a * math.copysign(abs(c) ** e, c), b * math.copysign(abs(s) ** e, s)
    if y > 0:
        y *= .80                                             # o lado do corpo assenta na anca
    # as pedras empurram o couro de dentro
    for px, pz, am in ((-62, -150, 7), (10, -168, 6), (66, -138, 8), (-20, -105, 5), (48, -80, 4), (-78, -84, 4)):
        g = math.exp(-((x - px) / 27) ** 2 - ((z - pz) / 25) ** 2) * am
        y -= g if y < 0 else -.5 * g
    cai = (12 * (1 - (x / 110) ** 2) if y < 0 else 2) * float(B.suave(-70, 0, z))       # a boca abre para a frente
    return (x, y, z - cai)


def bolsa(versao="cheia", m=None):
    """O saco de couro de boca aberta, com as pedras à vista e as duas presilhas da correia. `couro` e `pedra`.
    A correia é do Modelador: passa em `ALCAS`."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    K = "couro"
    M = B.Malha()
    n = 14 if cheia else 8
    T = [2 * math.pi * (k + .5) / n for k in range(n)]
    Z = [-200, -190, -166, -130, -90, -46, -14, 0] if cheia else [-200, -178, -130, -46, 0]
    R = [[_bolsa_ponto(z, t) for t in T] for z in Z]
    B.loft(M, "saco", R, "bolsa", "saco", lambda i, j: "frente" if j >= n // 2 else "costas", K, comp=Z)
    B.tampa(M, "saco", R[0], "bolsa_fundo", "saco", "fundo", K, (1, 0, 0), (0, 1, 0))
    sobe = lambda A, dz: [(x, y, z + dz) for x, y, z in A]                   # noqa: E731
    boca = [R[-1], *([sobe([_bolsa_ponto(0, t, 1.8) for t in T], 4.5)] if cheia else []), sobe([_bolsa_ponto(0, t, -3.5) for t in T], 3), sobe([_bolsa_ponto(-46, t, -4) for t in T], 0)]
    ac = [0, 5, 12, 60] if cheia else [0, 6, 52]
    B.loft(M, "saco", boca, lambda i, j: "bolsa_boca" if i < len(boca) - 2 else "bolsa_dentro", lambda i, j: "saco" if i < len(boca) - 2 else "dentro",
           lambda i, j: f"boca{j * 2 // n}", K, comp=ac)
    B.tampa(M, "saco", boca[-1], "bolsa_dentro", "chao", "chao", K, (1, 0, 0), (0, 1, 0), dens=B.ESCONDIDO)
    for i, (x, y, z, a, b, c) in enumerate(NA_BOLSA[:4 if cheia else 2]):
        R3 = Matrix.Rotation(math.radians(c), 4, "Z") @ Matrix.Rotation(math.radians(b), 4, "Y") @ Matrix.Rotation(math.radians(a), 4, "X")
        _seixo(M, f"p{i}", *((9, 5) if cheia else (5, 3)), Matrix.Translation((x, y, z + (0 if cheia else 4))) @ R3, 3 if cheia else 1)
    for s in (1, -1):                                        # presilhas: tira de 38 dobrada e cosida, onde passa a correia
        x = 108.0
        perfil = [(x + 2, -52), (x + 5.5, -10), (x + 6, 25), (x + 3, 35), (x - 2.5, 35), (x - 6, 24), (x - 6.5, -4)] if cheia else [(x + 2, -50), (x + 5, 30), (x - 5, 26), (x - 6, -4)]
        A = [[(s * (px + dx * nx), dy, pz + dx * nz) for dy, dx in ((-15, -1.6), (15, -1.6), (15, 1.6), (-15, 1.6))]
             for (px, pz), (nx, nz) in zip(perfil, [(1, 0), (1, 0), (1, .2), (.4, 1), (-.4, 1), (-1, .2), (-1, 0)] if cheia else [(1, 0), (.8, .6), (-.8, .6), (-1, 0)])]
        B.loft(M, f"al{s}", A, "aba", lambda i, j: f"j{j}", f"al{s}", K)
        B.tampa(M, f"al{s}", A[0], "aba", "fim", f"al{s}f", K, (0, 1, 0), (1, 0, 0))
    return B.montar(M, "bolsa", _mats(m, K, "pedra"), ZONAS, ordem=(K, "pedra"))


def matriz_bolsa(boca_mm=(225, -40, 950)):
    """Bolsa -> mundo na anca esquerda: -Y local vira +X. O pivô de `sec_bolsa` é (210, -40, 950)."""
    mt = Matrix(((0, -1, 0), (1, 0, 0), (0, 0, 1))).to_4x4()
    mt.translation = Vector(boca_mm) / 1000
    return mt


# ==========================================================================
# Chocalho entupido
# ==========================================================================
SINO_TOPO, SINO_Y = -30.0, -21.5             # alto da chapa e eixo dela; 60 de alto


def chocalho(versao="cheia", m=None):
    """Chocalho de chapa dobrada, 60 × 50 × 34, entupido de lã crua e atado curto ao cinto. `ferro`, `la`, `couro`.
    Não balança: 100% no osso do cinto."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    F, W, C = "ferro", "la", "couro"
    M = B.Malha()
    n = 10 if cheia else 6
    #      desce, meia largura, meia fundura, quina (2 = oval)
    P = [(0, 15.5, 7.5, 5), (3, 18.5, 10.5, 4.5), (22, 21.0, 13.2, 3.2), (44, 23.4, 15.6, 2.4), (58, 24.8, 16.8, 2.1), (60, 25.2, 17.2, 2.1)] if cheia else \
        [(0, 16.5, 8.5, 4), (26, 21.5, 13.6, 3), (60, 25.2, 17.2, 2.1)]

    def anel(d, a, b, q, enc=0.0):
        out = []
        for k in range(n):
            t = 2 * math.pi * (k + (.5 if n == 6 else 0)) / n
            c, s = math.cos(t), math.sin(t)
            am = 1 + .018 * math.sin(3 * t + d * .1)
            out.append(((a - enc) * am * math.copysign(abs(c) ** (2 / q), c), SINO_Y + (b - enc) * am * math.copysign(abs(s) ** (2 / q), s) + .04 * d * 0, SINO_TOPO - d - (1.2 * math.sin(t * 2 + 1) if d > 57 else 0)))
        return out
    R = [anel(*p) for p in P]
    B.loft(M, "sino", R, "chapa", "chapa", lambda i, j: "frente" if j >= n // 2 else "costas", F, comp=[-p[0] for p in P])
    B.tampa(M, "sino", R[0], "chapa", "topo", "topo", F, (1, 0, 0), (0, 1, 0))
    if cheia:
        D = [R[-1], anel(60, 25.2, 17.2, 2.1, 1.9), anel(48, 23.8, 16.0, 2.2, 1.8)]
        B.loft(M, "sino", D, "chapa_dentro", "dentro", lambda i, j: f"dentro{j * 2 // n}", F)
        for s in (1, -1):                                    # dobra da chapa, com dois rebites de cada lado
            for i, d in enumerate((16, 44)):
                a = B.interp(d, [p[0] for p in P], [p[1] for p in P])
                A = [[(s * (a + h), SINO_Y + r * math.cos(t), SINO_TOPO - d + r * math.sin(t)) for t in (2 * math.pi * k / 5 for k in range(5))] for h, r in ((-1.0, 3.4), (1.3, 2.4))]
                B.loft(M, f"reb{s}{i}", A, "rebite", "reb", f"reb{s}{i}", F)
                B.tampa(M, f"reb{s}{i}", A[-1], "rebite", "reb", f"rebt{s}{i}", F, (0, 1, 0), (0, 0, 1))
    # asa: tira de ferro em arco, 16 de alto
    arco = [(-8.5, -2), (-7.6, 10), (0, 16), (7.6, 10), (8.5, -2)] if cheia else [(-8.5, -2), (-5, 14), (5, 14), (8.5, -2)]
    A = B.tubo_no_caminho([(x, SINO_Y, SINO_TOPO + z) for x, z in arco], 2.6, 4 if cheia else 3, largura_em=(0, 1, 0))
    B.loft(M, "asa", A, "asa", "asa", "asa", F)
    # a lã, socada, a sair pela boca
    k_ = 8 if cheia else 4
    L = []
    for d, e in ((54, .82), (64, .90), (73.5, .52)) if cheia else ((56, .86), (72, .55)):
        L.append([(25 * e * math.cos(t) * (1 + .10 * math.sin(3 * t + d)), SINO_Y + 17 * e * math.sin(t) * (1 + .12 * math.sin(2 * t + d * .5)), SINO_TOPO - d - (2.2 * math.sin(2 * t + 1) if d > 62 else 0))
                  for t in (2 * math.pi * k / k_ for k in range(k_))])
    B.loft(M, "la", L, "la", "la", lambda i, j: f"la{j * 2 // k_}", W)
    B.tampa(M, "la", L[-1], "la", "la", "lat", W, (1, 0, 0), (0, 1, 0))
    # atilho: duas voltas de couro, justas, pela asa e por trás do cinto (26 × 3)
    y1 = SINO_Y
    for i, dx in enumerate((-2.8, 2.6) if cheia else (0,)):
        cam = [(dx, y1 - 3.5, SINO_TOPO + 8), (dx, y1 + 4, SINO_TOPO + 6.5), (dx * 1.3, 5, -14.5), (dx * 1.4, 6, 12), (dx * 1.3, 1, 16), (dx * 1.2, -4.0, 11), (dx, y1 - 3.5, SINO_TOPO + 8)] if cheia else \
            [(0, y1 - 4, SINO_TOPO + 8), (0, 5, -14), (0, 5.5, 14), (0, -4, 14), (0, y1 - 4, SINO_TOPO + 8)]
        A = B.tubo_no_caminho(cam, 3.2 if cheia else 4, 3, chato=.60, largura_em=(1, 0, 0))
        A[-1] = A[0]
        B.loft(M, f"at{i}", A, "atilho", "atilho", f"at{i}", C)
    return B.montar(M, "chocalho", _mats(m, F, W, C), ZONAS, ordem=(F, W, C))


def matriz_no_cinto(onde_mm, para_fora=0.0, inclina=0.0):
    """Chocalho ou faca -> mundo: `onde_mm` = face de fora do cinto; `para_fora` = graus em Z a partir de -Y (positivo para a
    esquerda dele); `inclina` = graus no plano do cinto."""
    return Matrix.Translation(Vector(onde_mm) / 1000) @ Matrix.Rotation(math.radians(para_fora), 4, "Z") @ Matrix.Rotation(math.radians(inclina), 4, "Y")


# ==========================================================================
# Faca na bainha
# ==========================================================================

def faca(versao="cheia", m=None):
    """Cabo de 95 e bainha de 130, sem lâmina: nunca sai. `couro` (cabo enrolado em tira) e `ferro` (virola e botão da espiga)."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    C, F = "couro", "ferro"
    M = B.Malha()
    n = 8 if cheia else 5
    yc = -12.0                                               # eixo da faca, à frente do cinto

    def anel(z, a, b, dx=0.0, dy=0.0, q=2.6):
        out = []
        for k in range(n):
            t = 2 * math.pi * (k + .5) / n
            c, s = math.cos(t), math.sin(t)
            out.append((dx + a * math.copysign(abs(c) ** (2 / q), c), yc + dy + b * math.copysign(abs(s) ** (2 / q), s), z))
        return out
    topo = 22.0                                              # boca da bainha, 22 acima do meio do cinto
    # bainha: couro dobrado, cosido na costa (+X), ponta mole a entortar
    P = [(topo, 17.0, 8.6, 0, 0), (topo - 5, 17.4, 8.4, 0, 0), (topo - 42, 16.0, 7.2, .3, 0), (topo - 84, 13.4, 5.8, 1.4, .4), (topo - 114, 9.6, 4.8, 3.2, 1.0), (topo - 130, 4.4, 3.4, 5.0, 1.6)] if cheia else \
        [(topo, 17.0, 8.4, 0, 0), (topo - 84, 13.6, 6.0, 1.4, .4), (topo - 130, 5.2, 3.8, 5.0, 1.6)]
    R = [anel(*p) for p in P]
    B.loft(M, "bainha", R, "bainha", "bainha", lambda i, j: "frente" if j >= n // 2 else "costas", C, comp=[p[0] for p in P])
    B.tampa(M, "bainha", R[-1], "bainha_ponta", "bainha", "ponta", C, (1, 0, 0), (0, 1, 0))
    boca = anel(topo - 2, 13.6, 6.6)
    B.loft(M, "bainha", [R[0], boca], "bainha_ponta", "boca", "boca", C)
    # virola de ferro e cabo de 95
    z = topo - 2
    if cheia:
        V = [anel(z - 2, 12.6, 7.0), anel(z + 8, 12.4, 7.4), anel(z + 9.5, 11.4, 6.6)]
        B.loft(M, "virola", V, "virola", "virola", "virola", F)
        Q = [(z + 8, 10.6, 6.8, 0), (z + 24, 11.6, 7.8, .3), (z + 46, 12.4, 8.6, .2), (z + 66, 11.6, 8.0, -.4), (z + 84, 13.4, 8.8, -1.6), (z + 93, 12.6, 8.0, -2.2), (z + 95, 9.6, 5.8, -2.4)]
    else:
        Q = [(z - 2, 12.0, 7.4, 0), (z + 48, 12.2, 8.4, 0), (z + 95, 12.4, 8.0, -2)]
    A = [anel(q[0], q[1], q[2], q[3]) for q in Q]
    B.loft(M, "cabo", A, "cabo", "cabo", "cabo", C, comp=[q[0] for q in Q])
    B.tampa(M, "cabo", A[-1], "cabo_ponta", "fim", "fim", F if cheia else C, (1, 0, 0), (0, 1, 0))
    # passador: a tira de trás da bainha, por onde entra o cinto de 26 × 3
    pas = [(-4.6, 19), (5.5, 18), (6.5, 0), (5.5, -19), (-5.0, -21)]
    if cheia:
        A = [[(x, y + e, z_) for x, e in ((-9, 0), (9, 0), (9, 1.8), (-9, 1.8))] for y, z_ in pas]
        A[0] = [(x, y, z_ + e) for (x, y, z_), e in zip(A[0], (0, 0, 2, 2))]
        A[-1] = [(x, y, z_ - e) for (x, y, z_), e in zip(A[-1], (0, 0, 2, 2))]
        B.loft(M, "passador", A, "passador", lambda i, j: f"p{j}", "passador", C)
    return B.montar(M, "faca", _mats(m, C, F), ZONAS, ordem=(C, F))


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final): campos em props_base.campos
# ==========================================================================

def _cores():
    return carregar_design(AQUI)["cores_pintadas"]


def _cor3(c, n):
    return np.broadcast_to(np.asarray(c, np.float32), (n, 3)).copy()


def tranca3(u, t):
    """Trança chata de três: `u` em [-1, 1] através, `t` em passos (12 mm). Devolve (altura 0-1, qual perna 0-2, u dentro da perna,
    sentido da perna)."""
    N = len(u)
    alt, qual, dentro, dire = np.full(N, -9., np.float32), np.zeros(N, int), np.zeros(N, np.float32), np.zeros(N, np.float32)
    for k in range(3):
        f = 2 * np.pi * (t / 1.5 + k / 3)
        c, prof = .56 * np.sin(f), .5 * np.sin(2 * f)
        w = (u - c) / .50
        a = np.where(np.abs(w) < 1, np.sqrt(np.clip(1 - w * w, 0, 1)) * .55 + prof * .75, -9)
        m = a > alt
        alt, qual = np.where(m, a, alt), np.where(m, k, qual)
        dentro, dire = np.where(m, w, dentro), np.where(m, np.cos(f), dire)
    return np.clip((alt + .45) / 1.35, 0, 1), qual, dentro, dire


def pintor_funda(c):
    la = {k: B.lin(v) for k, v in _cores()["la"].items()}
    L, zona, rel = c["loc"], c["zona"], c["rel"]
    Z = ZONAS
    N = len(L)
    y, z = L[:, 1], L[:, 2]
    ma = np.isin(zona, [Z["malhete"], Z["malhete_dentro"]])
    u, t = y / 6.2, z / CORDA_L
    b = zona == Z["corda_b"]
    u = np.where(b, (y - YK * (1 - (z - Z0) / (ZM - Z0))) / 6.2, u)
    # malhete: tranças lado a lado, que abrem do bico para o meio
    abre = np.clip(12 + 58 * np.clip(np.sin(np.pi * np.clip(rel[:, 1] / MALHETE + .5, 0, 1)), 0, 1) ** .85, 12, 70)
    col = rel[:, 0] / abre * 5 + .5
    u = np.where(ma, (col - np.floor(col)) * 2 - 1, u)
    t = np.where(ma, rel[:, 1] / 10 + .5 * (np.floor(col) % 2), t)
    de = zona == Z["dedeira"]
    t = np.where(de, np.arctan2(L[:, 0], z) * 19.5 / CORDA_L, t)
    alto, qual, w, dire = tranca3(np.clip(u, -1, 1), t)
    fibra = B.ruido(np.stack([y * 1.6 + 4 * np.sign(dire) * t, L[:, 0], z], -1).astype(np.float32), .8, 21, 2)
    mancha = B.ruido(L, 34, 22, 3)
    cor = B.tinta(_cor3(la["vale"] * .72, N), la["base"], B.suave(.12, .62, alto))
    cor = B.tinta(cor, la["crista"], np.clip(.75 * B.suave(.55, 1, alto) + .25 * fibra, 0, 1))
    cast = (qual == 1) * (np.abs(w) < .30) * (~ma | (np.floor(col) == 2))    # um fio castanho numa das pernas
    cor = B.tinta(cor, la["fio_castanho"] * (.80 + .4 * alto)[:, None], .72 * cast)
    # sujo de mão na dedeira, no nó e nos primeiros palmos; malhete escurecido pela pedra
    no = np.isin(zona, [Z["no"], Z["no_b"]])
    pega = np.clip(np.maximum(1.0 * (de | no), .55 * B.suave(150, 40, z)) * (.85 + .3 * mancha), 0, 1)
    pg = ma * (.55 + .45 * np.exp(-(rel[:, 1] / 34) ** 2 - (rel[:, 0] / 24) ** 2)) * (.80 + .4 * mancha) * np.where(zona == Z["malhete_dentro"], 1.1, .85)
    cor = B.tinta(cor, la["vale"] * .85, np.clip(.42 * pega + .48 * pg, 0, .8))
    rug = .88 - .16 * pega - .05 * pg + .03 * fibra
    h = .85 * alto + .05 * fibra
    vol = np.sin((L[:, 0] * .8 + z * 1.4) * 2.1)
    cor[no] = B.tinta(_cor3(la["base"] * .72, N), la["vale"] * .6, np.clip(.5 - .6 * vol, 0, 1))[no]
    h = np.where(no, .35 * vol, h)
    return np.clip(cor, 0, 1), np.clip(rug, .4, .95).astype(np.float32), np.zeros(N, np.float32), h.astype(np.float32)


def granito(L):
    """Seixo de granito rolado: grão de 2, pintas claras e escuras, um pó claro nas quinas."""
    d = {k: B.lin(v) for k, v in _cores()["pedra"].items()}
    N = len(L)
    grao, mica, quartzo = B.ruido(L, 1.9, 31, 2), B.ruido(L, 1.5, 32, 1), B.ruido(L, 2.6, 33, 1)
    mancha = B.ruido(L, 17, 34, 3)
    c = B.tinta(_cor3(d["base"], N), d["vale"], np.clip(.25 + .5 * mancha - .4 * grao, 0, .8))
    c = B.tinta(c, d["crista"], np.clip(.6 * grao + .25 * mancha, 0, .8))
    c = B.tinta(c, d["crista"] * 1.25, .75 * B.suave(.38, .56, quartzo))
    c = B.tinta(c, d["vale"] * .30, .85 * B.suave(.40, .52, mica))
    veio = np.exp(-((L[:, 0] * .55 + L[:, 2] - 4 + 2.0 * B.ruido(L, 12, 35, 2)) / 1.1) ** 2)
    c = B.tinta(c, d["crista"] * 1.15, .55 * veio)
    c = B.tinta(c, np.array([.30, .24, .16], np.float32), .18 * B.suave(.1, .6, B.ruido(L, 9, 36, 3)))       # terra nos poros
    return c, .82 + .06 * grao - .10 * B.suave(.40, .52, mica), .22 * grao + .10 * B.ruido(L, 5, 37, 2) - .12 * B.suave(.40, .52, mica)


def pintor_pedra(c):
    cor, r, h = granito(c["loc"])
    return np.clip(cor, 0, 1), np.clip(r, .5, .95).astype(np.float32), np.zeros(len(r), np.float32), h.astype(np.float32)


def _ponto(x, passo=5.0, cheio=.62):
    """Pontos de uma costura ao longo de x."""
    f = np.abs((x / passo) % 1 - .5) * 2
    return B.suave(cheio, cheio - .2, f)


def pintor_bolsa(c):
    d = {k: B.lin(v) for k, v in _cores()["couro"].items()}
    L, zona, mat, nrm = c["loc"], c["zona"], c["mat"], c["nrm"]
    Z = ZONAS
    N = len(L)
    x, y, z = L[:, 0], L[:, 1], L[:, 2]
    cor, rug, h = B.couro(L, _cores()["couro"])
    mancha = B.ruido(L, 40, 51, 4)
    # onde as pedras empurram o couro ficou claro e liso; entre elas, vinco escuro
    bol = np.max([np.exp(-((x - px) / 23) ** 2 - ((z - pz) / 21) ** 2) for px, pz in ((-62, -150), (10, -168), (66, -138), (-20, -105), (48, -80), (-78, -84))], 0) * (zona == Z["bolsa"])
    cor = B.tinta(cor, d["quina"], np.clip(.75 * bol * (.7 + .5 * mancha), 0, .8))
    rug = rug - .12 * bol
    vinc = B.suave(.10, .015, np.abs(B.ruido(L, 34, 52, 2, (1.7, 1, 1)))) * (zona == Z["bolsa"]) * (1 - bol) * B.suave(-10, -60, z)
    cor = B.tinta(cor, d["vinco"], .22 * vinc)
    h = h - .22 * vinc
    # fundo encardido, costura dos lados, boca engordurada
    cor = B.tinta(cor, d["vinco"], .50 * B.suave(-150, -200, z + 14 * mancha))
    cost = np.exp(-((np.abs(x) - 101 + .05 * z) / 1.6) ** 2) * (zona == Z["bolsa"]) * (y < 0)
    p = _ponto(z, 6.5)
    cor = B.tinta(cor, d["vinco"] * .7, .8 * np.exp(-((np.abs(x) - 101 + .05 * z) / 4) ** 2) * (zona == Z["bolsa"]) * (y < 0) * (1 - p * cost))
    cor = B.tinta(cor, B.lin(_cores()["linho"]["vale"]), .8 * cost * p)
    h = h + .4 * cost * p - .3 * cost
    bo = np.clip((zona == Z["bolsa_boca"]) + B.suave(-26, -8, z) * (zona == Z["bolsa"]), 0, 1)
    cor = B.tinta(cor, d["quina"] * .92, .45 * bo * (.7 + .5 * mancha))
    rug = rug * (1 - bo) + bo * (.42 + .05 * mancha)
    de = zona == Z["bolsa_dentro"]
    cor[de] = B.tinta(cor, d["vinco"] * .45, .88)[de]
    ab = zona == Z["aba"]
    bei = B.suave(11.5, 14.5, np.abs(y)) * ab
    cor = B.tinta(cor, d["quina"], .55 * bei)
    ca = np.exp(-((np.abs(y) - 10.5) / 1.0) ** 2) * ab * _ponto(z, 5.5) * (np.abs(nrm[:, 0]) > .6)
    cor = B.tinta(cor, B.lin(_cores()["linho"]["vale"]), .75 * ca)
    w = mat == "pedra"
    if w.any():
        g, r2, h2 = granito(L[w])
        cor[w], rug[w], h[w] = g, r2, h2
    return np.clip(cor, 0, 1), np.clip(rug, .3, .95).astype(np.float32), np.zeros(N, np.float32), h.astype(np.float32)


def pintor_chocalho(c):
    """Chapa de ferro de forja, escura e baça; só as quinas e a asa roçadas. Ferrugem nos rebites e na boca."""
    cs = _cores()
    fe, la = {k: B.lin(v) for k, v in cs["ferro"].items()}, {k: B.lin(v) for k, v in cs["la"].items()}
    L, zona, mat, nrm, rel = c["loc"], c["zona"], c["mat"], c["nrm"], c["rel"]
    Z = ZONAS
    N = len(L)
    x, y, z = L[:, 0], L[:, 1], L[:, 2]
    mart, quina = B.martelado(L, 9, .40, 61)
    fino, mancha = B.ruido(L, 1.6, 62, 3), B.ruido(L, 20, 63, 4)
    d = SINO_TOPO - z
    C = B.tinta(_cor3(fe["base"], N), fe["vale"], np.clip(.50 + .55 * mancha + .10 * quina, 0, 1))
    C = B.tinta(C, fe["vale"] * .55, np.clip(.8 * mancha + .2 * fino, 0, .6))
    R, H, Mt = .57 + .07 * mancha + .04 * fino, mart + .05 * fino, np.full(N, .85, np.float32)
    rocado = np.clip(np.maximum(B.suave(4.5, 1, np.abs(d - 60)) * .75, B.suave(3.2, .5, np.abs(d - 2)) * .55) * (.6 + .6 * mancha), 0, 1) * (zona == Z["chapa"])
    rocado = np.maximum(rocado, (zona == Z["asa"]) * np.exp(-((z - SINO_TOPO - 13) / 5) ** 2) * .9)
    C, R = B.tinta(C, fe["crista"], rocado), R - .18 * rocado
    # dobra da chapa dos dois lados: uma aba por cima da outra
    ab = np.exp(-((y - SINO_Y - 6) / .9) ** 2) * (np.abs(x) > 12) * (zona == Z["chapa"])
    C, H = B.tinta(C, fe["vale"] * .4, .8 * ab), H - .5 * ab
    dr = np.min([np.hypot(np.abs(y - SINO_Y), d - q) for q in (16, 44)], 0) + 99 * (np.abs(x) < 12)
    ferr = np.clip(np.maximum(B.suave(7.5, 3, dr + 2.5 * mancha) * .85, .9 * B.suave(50, 62, d + 9 * mancha) * B.suave(-.1, .5, B.ruido(L, 5, 64, 3))) + .30 * B.suave(.25, .6, B.ruido(L, 8, 65, 3)), 0, .85)
    C = B.tinta(C, fe["ferrugem"] * (.85 + .4 * fino)[:, None], ferr)
    R, Mt = np.minimum(R + .26 * ferr, .9), Mt * (1 - ferr)
    if (zona == Z["rebite"]).sum() == 0:                     # leve: rebites na cor
        k = B.suave(3.6, 2.8, dr) * (zona == Z["chapa"])
        C, Mt = B.tinta(C, fe["vale"] * .8, k), np.maximum(Mt, .85 * k)
    de = zona == Z["chapa_dentro"]
    C[de] = C[de] * .40
    # lã crua, socada
    w = mat == "la"
    g1, g2 = B.ruido(L, 5.5, 66, 3), B.ruido(L, 1.2, 67, 2, (1, 1, 2))
    li = B.tinta(_cor3(la["base"], N), la["vale"], np.clip(.08 - .55 * g1 - .3 * g2, 0, .7))
    li = B.tinta(li, la["crista"], np.clip(.35 + .5 * g1 + .3 * g2, 0, 1))
    li = B.tinta(li, fe["ferrugem"], .20 * B.suave(63, 58, d + 2 * g1))       # a ferrugem manchou a lã da boca
    C[w], R[w], Mt[w], H[w] = li[w], (.93 + .03 * g2)[w], 0, (.9 * g1 + .35 * g2)[w]
    k = mat == "couro"
    if k.any():
        q, r2, h2 = B.couro(L[k], cs["couro"])
        C[k], R[k], Mt[k], H[k] = q * .82, r2, 0, h2
    return np.clip(C, 0, 1), np.clip(R, .3, .95).astype(np.float32), Mt.astype(np.float32), H.astype(np.float32)


def pintor_faca(c):
    cs = _cores()
    d, fe = {k: B.lin(v) for k, v in cs["couro"].items()}, {k: B.lin(v) for k, v in cs["ferro"].items()}
    L, zona, mat = c["loc"], c["zona"], c["mat"]
    Z = ZONAS
    N = len(L)
    x, y, z = L[:, 0], L[:, 1], L[:, 2]
    cor, rug, h = B.couro(L, cs["couro"])
    Mt = np.zeros(N, np.float32)
    mancha = B.ruido(L, 16, 71, 3)
    ba = np.isin(zona, [Z["bainha"], Z["bainha_ponta"]])
    # o relevo da lâmina marcou-se no couro; costura do lado da costa
    risca = np.exp(-((x + 5.5 + .02 * (z - 22)) / 1.3) ** 2) * ba * (y < -14)
    cor, h = B.tinta(cor, d["vinco"], .45 * risca), h - .35 * risca
    alto = np.exp(-((x + .5) / 4.5) ** 2) * ba * (y < -14) * B.suave(-105, -60, z)
    cor, rug = B.tinta(cor, d["quina"], .45 * alto * (.7 + .5 * mancha)), rug - .10 * alto
    xs = np.interp(z, [-108, -92, -62, -20, 22], [6.5, 9.8, 12.0, 13.2, 14.2])
    cs_ = np.exp(-((x - xs) / 1.1) ** 2) * ba * (np.abs(y + 12) > 2)
    p = _ponto(z, 5.2)
    cor = B.tinta(cor, d["vinco"] * .6, .65 * np.exp(-((x - xs) / 2.8) ** 2) * ba * (1 - cs_ * p))
    cor = B.tinta(cor, B.lin(cs["linho"]["vale"]), .85 * cs_ * p)
    h = h + .35 * cs_ * p
    cor = B.tinta(cor, d["vinco"], .55 * B.suave(-78, -108, z + 8 * mancha) * ba)             # ponta raspada e suja
    # cabo: tira enrolada em espiral, sebenta da mão
    ca = zona == Z["cabo"]
    ang = np.arctan2(y + 12, x) / (2 * np.pi)
    f = ((z - 28) / 9.5 + ang) % 1
    junta = np.exp(-(np.minimum(f, 1 - f) / .075) ** 2) * ca
    cor = B.tinta(cor, d["vinco"], .55 * ca)
    cor = B.tinta(cor, d["quina"] * .85, .35 * ca * B.suave(.15, .5, f) * B.suave(1, .6, f) * (.6 + .5 * mancha))
    cor, h = B.tinta(cor, d["vinco"] * .45, .85 * junta), h - .7 * junta
    rug = np.where(ca, .44 + .08 * junta + .04 * mancha, rug)
    if not (zona == Z["virola"]).any():                      # leve: virola na cor
        k = B.suave(32, 30, z) * ca
        cor, rug, Mt = B.tinta(cor, fe["vale"], k), rug + .12 * k, .85 * k
    fr = mat == "ferro"
    if fr.any():
        fino = B.ruido(L, 1.5, 72, 3)
        mart, _ = B.martelado(L, 6, .22, 73)
        q = B.tinta(_cor3(fe["base"] * .9, N), fe["vale"], np.clip(.5 + .6 * mancha, 0, 1))
        roc = np.clip(B.suave(3, .5, np.abs(z - 28.5)) + (zona == Z["cabo_ponta"]) * .5, 0, 1) * (.6 + .5 * mancha)
        q = B.tinta(q, fe["crista"], .7 * roc)
        cor[fr], rug[fr], Mt[fr], h[fr] = q[fr], (.55 + .06 * fino - .14 * roc)[fr], .85, mart[fr]
    return np.clip(cor, 0, 1), np.clip(rug, .3, .95).astype(np.float32), Mt, h.astype(np.float32)


PROPS = {"funda": (funda, pintor_funda, 2048, None), "pedra": (pedra, pintor_pedra, 512, "sec_pedra"), "bolsa": (bolsa, pintor_bolsa, 2048, "sec_bolsa"),
         "chocalho": (chocalho, pintor_chocalho, 1024, "mixamorig:Hips"), "faca": (faca, pintor_faca, 1024, "mixamorig:Hips")}


def pintado(nome, versao="cheia", n=None):
    """Prop com a pintura provisória. "funda_u", "funda_giro" e "funda_solta": a funda com a pedra, já deformada, para a folha."""
    if nome.startswith("funda_"):
        estado = nome.split("_")[1]
        f, p = pintado("funda", versao, n), pintado("pedra", versao, 256)
        mats = na_pose() if estado == "u" else girando() if estado == "giro" else aberta((0, 0, 1400))
        deformar(f, mats)
        p.data.transform(Matrix.Translation((0, 0, Z_PEDRA / 1000)))
        p.data.transform(Matrix.Diagonal((.001, .001, .001, 1)) @ mats["sec_pedra"] @ Matrix.Diagonal((1000, 1000, 1000, 1)))
        if estado == "solta":
            bpy.data.objects.remove(p)
        return f
    f, pintor, lado, _ = PROPS[nome]
    ob = f(versao)
    B.aplicar_pintura(ob, pintor, n or (lado if versao == "cheia" else lado // 2))
    return ob


if __name__ == "__main__":
    from blender_lib import preparar_cena
    if "folha" in sys.argv:
        import props_folha
        props_folha.rodar(sys.modules["__main__"], AQUI, [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    for nome in PROPS:
        for v, arq in (("cheia", nome), ("leve", nome + "_leve")):
            preparar_cena()
            o = pintado(nome, v, 128 if nome == "pedra" else None)          # projétil: atlas de 128, como no design
            for g in list(o.vertex_groups):                  # avulso: sem esqueleto
                o.vertex_groups.remove(g)
            B.exportar(o, AQUI / "props" / f"{arq}.glb")
            print(f"[afonso] {arq}: {o['triangulos']} triângulos, {B.conferir(o)}")
