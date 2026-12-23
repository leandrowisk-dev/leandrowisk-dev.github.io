"""Props da Catarina Esteves (setor Props): batedor de roupa e cordel de sete nós. Ver props.md.

    import props
    ob = props.batedor("cheia")          # ou "leve"
    props.posicionar(ob, arm, "sec_arma")
    co = props.cordel("cheia"); props.posicionar(co, arm, "sec_cordel", props.matriz_cordel())

BATEDOR, referencial (metros): origem = eixo do cabo no centro da palma DIREITA (195 mm do pé);
+Z = ao longo do cabo, para a pá; -Y = face de bater; +Y = costas, com a nervura; ±X = largura da pá.
CORDEL: origem = laçada na faixa (pivô de `sec_cordel`); pende em -Z; -Y = para fora da saia.

No código, `s` = mm a partir do pé do cabo. Ela não tem metal.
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
TOTAL, ORIGEM_S = 600.0, 195.0
RACHA_X, RACHA_DE = 21.0, 520.0              # a racha entra 80 pela ponta, ao longo do veio
#          s, para que lado, quanto comeu, meia altura da marca
MOSSAS = ((352.0, 1, 4.4, 8.0), (462.0, -1, 5.2, 10.0), (533.0, 1, 3.8, 8.0), (401.0, -1, 2.6, 9.0))
PEGAS = {"parada": {"esquerda": 70.0, "direita": 195.0}}                     # as mãos não correm

COMPRIDO = 380.0
#       (z do centro, Ø)
NOS = ((-38.0, 11.0), (-82.0, 16.0), (-115.0, 9.0), (-167.0, 20.0), (-225.0, 13.0), (-261.0, 10.0), (-308.0, 18.0))
GASTO = 3                                    # o de 20: é o que ela mais aperta

ZONAS = {"cabo": 0, "cabo_ponta": 1, "face": 2, "costas": 3, "nervura": 4, "aro": 5, "topo": 6, "racha": 7, "fio": 8, "no": 9, "desfiado": 10}
SUPERFICIES = {"madeira": ("#B3A083", 0.82, 0.0), "linho__cordel": ("#BBAE92", 0.88, 0.0)}


def _mats(m, *chaves):
    m = m or {}
    return {k: m.get(k) or material(k, *SUPERFICIES[k]) for k in chaves}


def _confere_versao(v):
    if v not in ("cheia", "leve"):
        raise ValueError(f"versao = {v!r}: use 'cheia' ou 'leve'")


# ==========================================================================
# Batedor: eixo, pegas e pose
# ==========================================================================

def ponto(s, x=0.0, y=0.0):
    """(s, x, y) -> mm no referencial do prop. O cabo é direito: foi tirado da mesma tábua."""
    return (x, y, s - ORIGEM_S)


def pega(pose, mao):
    """Centro da palma (m) no referencial do prop."""
    return Vector(ponto(PEGAS[pose][mao])) / 1000


PEGAS_LOCAL = {p: {k: tuple(pega(p, k)) for k in v} for p, v in PEGAS.items()}


def matriz_na_pose(direita_mm=(-148, -333, 848), esquerda_mm=(-70, -250, 900), giro=25.0):
    """Batedor -> mundo com as palmas nos alvos. `giro` = graus em volta do cabo a partir de "costas para cima":
    25 vira a face para baixo e para a esquerda dela, com as costas a ~35° do horizontal."""
    a, b = Vector(direita_mm) / 1000, Vector(esquerda_mm) / 1000
    z = (a - b).normalized()
    y = Vector((0, 0, 1))
    y = (y - y.dot(z) * z).normalized()
    y = Matrix.Rotation(math.radians(giro), 3, z) @ y
    if giro and (Matrix.Rotation(math.radians(-2 * giro), 3, z) @ y).x < y.x:
        y = Matrix.Rotation(math.radians(-2 * giro), 3, z) @ y
    mt = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    mt.translation = a
    return mt


def matriz_cordel(laco_mm=(125, -165, 905), para_fora=0.0):
    """Cordel -> mundo, a prumo na faixa. `para_fora` = graus em volta de Z, para acompanhar a curva da cintura."""
    return Matrix.Translation(Vector(laco_mm) / 1000) @ Matrix.Rotation(math.radians(para_fora), 4, "Z")


def posicionar(ob, arm, osso, mt=None):
    """Prende 100% no osso, no descanso: batedor -> `sec_arma`; cordel -> `sec_cordel` (passe `mt`)."""
    return B.prender_no_osso(ob, arm, osso, mt)


# ==========================================================================
# Batedor: uma tábua só, do pé do cabo à ponta da pá
# ==========================================================================

def _meia(s):
    """Meia largura da silhueta em s, antes das mossas e dos cantos."""
    if s < 312:                                              # ombro: côncavo no cabo, convexo na pá, sem degrau
        return B.interp(s, [232, 244, 254, 264, 274, 285, 298, 312], [17.1, 18.8, 23.0, 31.5, 42.0, 51.5, 57.4, 59.6])
    return B.interp(s, [312, 440, 600], [59.6, 63.0, 65.0])


def _come(s, lado):
    """Quanto a borda recua (mm): cantos de raio 25 comidos, cada um à sua maneira, mais as mossas."""
    R = 25.0 if lado > 0 else 31.0                           # o canto esquerdo (-X) perdeu uma lasca
    d = max(s - (TOTAL - R), 0)
    r = R - math.sqrt(max(R * R - d * d, 0))
    r = r * (1 if lado > 0 else .90)
    for ms, ml, fundo, meia in MOSSAS:
        if ml == lado:
            r += fundo * math.exp(-((s - ms) / meia) ** 2)
    return r + .7 * math.sin(s * .043 + 2 * lado) * (s > 300)


def _secao(s, fino=1.0, cheia=True):
    """Pontos à volta, a começar na borda +X da face: ([(x, y)], [zona de cada lado]). Do cabo redondo à tábua."""
    k = float(B.suave(232, 300, s))
    wp, wm = max(_meia(s) - _come(s, 1), 6), max(_meia(s) - _come(s, -1), 6)
    # tábua
    ab = lambda u: -(10.2 + 3.0 * (1 - u * u)) * fino                         # noqa: E731  face abaulada
    g = B.interp(s, [RACHA_DE, 545, 575, 600], [0, .9, 1.9, 3.2]) / 2 if cheia else 0
    rx = RACHA_X + 1.6 * math.sin(s * .06)
    nerv = 16.5 * float(B.suave(600, 540, s)) ** .35         # a nervura morre 20 antes da ponta
    alto = 10.4 * fino + 6.0 * float(B.suave(592, 545, s))
    if cheia:
        T = [(wp, -5.6 * fino), (wp * .945, ab(.945)), (rx + g, ab(rx / 62)), (rx - g, ab(rx / 62)), (-8, ab(.13)), (-wm * .55, ab(.55)), (-wm * .945, ab(.945)),
             (-wm, -5.6 * fino), (-wm, 5.8 * fino), (-wm * .945, 9.6 * fino), (-22.5, 10.6 * fino), (-max(nerv, 3), alto), (max(nerv, 3), alto), (22.5 - .5, 10.6 * fino),
             (rx + 1.6 - g + 1.5, 10.6 * fino), (rx + 1.6 + g + 1.5, 10.6 * fino), (wp * .945, 9.6 * fino), (wp, 5.8 * fino)]
        T[13] = (min(T[13][0], T[14][0] - .6), T[13][1])
        zn = ["aro", "face", "racha", "face", "face", "face", "aro", "aro", "aro", "costas", "nervura", "nervura", "nervura", "costas", "racha", "costas", "aro", "aro"]
        A = [-18, -40, -66, -66, -98, -122, -142, -162, -198, -219, -240, -258, -282, -300, -314, -314, -330, -345]
    else:
        T = [(wp, -8 * fino), (0, ab(0)), (-wm, -8 * fino), (-wm, 8 * fino), (-19, 11 * fino), (0, alto), (19, 11 * fino), (wp, 8 * fino)]
        zn = ["face", "face", "aro", "costas", "nervura", "nervura", "costas", "aro"]
        A = [-22, -90, -158, -202, -236, -270, -304, -338]
    # cabo: redondo, desbastado à faca, mais grosso no pé
    r = B.interp(s, [0, 30, 60, 120, 195, 240], [19, 18.6, 17.2, 16.6, 17.0, 17.2]) * fino
    C = []
    for a in A:
        t = math.radians(a)
        q = r * (1 + .022 * math.sin(2 * t + s * .02) + .014 * math.sin(3 * t - s * .03))
        C.append((q * math.cos(t), q * math.sin(t) * .97))
    return [(c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k) for c, p in zip(C, T)], zn


def batedor(versao="cheia", m=None):
    """O batedor: uma malha, `madeira`. A racha da ponta é aberta de lado a lado. `rel` = (mm até a borda da pá, s)."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    K = "madeira"
    M = B.Malha()
    if cheia:
        niveis = [(0, .70), (3, .92), (11, 1), (60, 1), (150, 1), (232, 1), (244, 1), (254, 1), (264, 1), (274, 1), (285, 1), (298, 1), (312, 1), (340, 1), (352, 1), (366, 1), (401, 1), (446, 1), (462, 1), (480, 1),
                  (520, 1), (533, 1), (548, 1),
                  (572, 1), (586, 1), (594.5, .97), (600, .74)]
    else:
        niveis = [(0, .84), (12, 1), (238, 1), (254, 1), (264, 1), (276, 1), (298, 1), (446, 1), (462, 1), (480, 1), (560, 1), (588, 1), (600, .85)]
    S = [s for s, _ in niveis]
    R, Zn = [], None
    for s, f in niveis:
        pts, Zn = _secao(s, f, cheia)
        R.append([ponto(s, x, y) for x, y in pts])
    n = len(R[0])
    corte = S.index(264)                                     # daqui para cima a pele é aberta em quatro ilhas chatas
    per = [B.acumulado(r, True) for r in R]
    for i in range(len(R) - 1):
        for j in range(n):
            k = (j + 1) % n
            q = (R[i][j], R[i][k], R[i + 1][k], R[i + 1][j])
            z = Zn[j]
            if z == "racha":                                 # no cabo o par está junto (some); na ponta é vão
                continue
            sm = (S[i] + S[i + 1]) / 2
            rel = [(B.interp(abs(p[0]), [0, 70], [70, 0]), p[2] + ORIGEM_S) for p in q]
            if i < corte:
                g = per[i], per[i + 1]
                u = [(g[a][b] - g[a][-1] / 2, S[i + a]) for a, b in ((0, j), (0, j + 1), (1, j + 1), (1, j))]
                M.f("tabua", q, u, "cabo" if sm < 246 else "face" if z == "face" else "costas" if z in ("costas", "nervura") else "aro", "pele", "cabo", K, rel)
            elif z == "aro":
                lado = "a" if R[i][j][0] + R[i][k][0] > 0 else "b"
                b = per[i], per[i + 1]
                i0 = 0 if lado == "a" and j == 0 else j
                u = [(b[a_][c] - (b[a_][-1] if (lado == "a" and j >= n - 3) else 0), S[i + a_]) for a_, c in ((0, i0), (0, i0 + 1), (1, i0 + 1), (1, i0))]
                M.f("tabua", q, u, "aro", "pele", f"aro{lado}", K, rel)
            else:
                M.f("tabua", q, [((1 if z == "face" else -1) * p[0], p[2]) for p in q], z, "rampa" if z == "nervura" and (j != 11 or not cheia) else "pele",
                    "face" if z == "face" else "costas", K, rel)
    t = R[0]
    B.tampa(M, "tabua", t, "cabo_ponta", "pele" if cheia else "pe", "pe", K, (1, 0, 0), (0, 1, 0))
    fim, uv = R[-1], lambda p: (p[0], p[1])                                   # noqa: E731
    if cheia:                                                # topo em duas metades e as paredes da racha
        a, b = [2, 1, 0, 17, 16, 15], [3, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4]
        for nome, idx in (("ta", a), ("tb", b)):
            M.f("tabua", [fim[i] for i in idx], [uv(fim[i]) for i in idx], "topo", "topo", nome, K)
        for lado, (jf, jc) in (("ra", (2, 15)), ("rb", (3, 14))):
            for i in range(S.index(520), len(S) - 1):
                q = (R[i][jf], R[i][jc], R[i + 1][jc], R[i + 1][jf])
                M.f("tabua", q, [(p[1], p[2]) for p in q], "racha", lado, lado, K)
    else:
        M.f("tabua", fim, [uv(p) for p in fim], "topo", "topo", "topo", K)
    return B.montar(M, "batedor", _mats(m, K), ZONAS, forte=("face",))


# ==========================================================================
# Cordel de sete nós
# ==========================================================================

def _linha(z):
    """Desvio do fio: linho torcido nunca pende a direito entre nós."""
    return (1.5 * math.sin(z * .052 + .6) + .7 * math.sin(z * .131), .9 * math.sin(z * .071 + 2))


def _no(M, i, z, d):
    """Nó de meia volta apertado: miolo com cintura e uma volta do fio por cima, em diagonal."""
    x, y = _linha(z)
    r, K = d / 2, "linho__cordel"
    c = Vector((x, y, z))
    g = i * 1.7
    n = 6 if d > 12 else 5
    alt = r * .86
    R = []
    for h, e in ((alt, .34), (alt * .55, .80), (-alt * .30, .88), (-alt, .40)) if d > 12 else ((alt, .40), (alt * .1, .92), (-alt, .36)):
        R.append([tuple(c + Vector((r * e * math.cos(a) * (1 + .10 * math.sin(a * 2 + g)), r * e * math.sin(a) * .90, h + r * .12 * math.sin(a + g)))) for a in
                  (2 * math.pi * k / n + g for k in range(n))])
    B.loft(M, f"no{i}", R, "no", "no", f"no{i}", K)
    B.tampa(M, f"no{i}", R[0], "no", "no", f"no{i}a", K, (1, 0, 0), (0, 1, 0))
    B.tampa(M, f"no{i}", R[-1], "no", "no", f"no{i}b", K, (1, 0, 0), (0, 1, 0))
    if d < 12:                                               # nos três pequenos o cruzamento é pintado
        return
    # a volta: sobe de um lado e desce do outro
    m = 7 if d > 12 else 6
    inc = math.radians(38 + 9 * math.sin(i * 2.6))
    e1 = Vector((math.cos(g), math.sin(g), 0))
    e2 = Vector((-math.sin(g) * math.cos(inc), math.cos(g) * math.cos(inc), math.sin(inc)))
    P = [c + (e1 * math.cos(t) + e2 * math.sin(t)) * (r * .80) for t in (2 * math.pi * k / m for k in range(m))]
    A = []
    for k in range(m + 1):
        p, q = P[k % m], (P[(k + 1) % m] - P[k - 1 if k < m else m - 1]).normalized()
        u = (p - c).normalized()
        w = q.cross(u).normalized()
        e = max(r * .27, 1.7)
        A.append([tuple(p + (u * math.cos(a) + w * math.sin(a) * 1.25) * e) for a in (2 * math.pi * (h + .5) / 3 for h in range(3))])
    B.loft(M, f"volta{i}", A, "no", "no", f"volta{i}", K)


def cordel(versao="cheia", m=None):
    """O fio de 380 com os sete nós, a laçada na faixa e a ponta desfiada em três. `rel` = (perímetro, comprimento)."""
    _confere_versao(versao)
    K = "linho__cordel"
    M = B.Malha()
    p = lambda z: (*_linha(z), z)                                             # noqa: E731
    if versao == "leve":
        A = []
        f = lambda z, r: A.append([(_linha(z)[0] + r * math.cos(a), _linha(z)[1] + r * math.sin(a), z) for a in (.5, 2.594, 4.689)])      # noqa: E731
        f(0, 2.3)
        for z, d in NOS:
            r = d / 2 * 1.12
            for h, e in ((r * .95, 2.4), (0, r), (-r * .95, 2.4)) if d > 10 else ((r * .8, r * .8), (-r, 2.4)):
                f(z + h, e)
        f(-COMPRIDO, 1.6)
        B.loft(M, "fio", A, lambda i, j: "fio", "fio", lambda i, j: f"fio{i // 5}", K)
        return B.montar(M, "cordel", _mats(m, K), ZONAS)
    # laçada: o fio dá a volta na faixa e aperta-se a si próprio
    volta = [(1.5, .2, -9), (7.2, -1, 2), (5.0, -2.2, 17), (-1, -2.6, 25), (-6.8, -1.6, 16), (-7.0, 0, 2), (-1.2, .4, -9)]
    B.loft(M, "laco", B.tubo_no_caminho(volta, 2.1, 4), "fio", "fio", "laco", K)
    ini = -7.0
    for i, (z, d) in enumerate((*NOS, (-COMPRIDO + 20, 0))):
        fim = z + d * .30
        c = [ini, (ini + fim) / 2, fim] if ini - fim > 30 else [ini, fim]
        B.loft(M, f"fio{i}", B.tubo_no_caminho([p(q) for q in c], 2.15, 4), "fio", "fio", f"fio{i}", K)
        ini = z - d * .30
    for i, (z, d) in enumerate(NOS):
        _no(M, i, z, d)
    z0 = -COMPRIDO + 20
    for i, (dx, dy, cai) in enumerate(((4.6, -1.5, 20), (-3.8, -2.2, 17), (-.4, 3.0, 22))):
        x, y = _linha(z0)
        c = [(x, y, z0 + 1.5), (x + dx * .55, y + dy * .6, z0 - cai * .5), (x + dx, y + dy, z0 - cai)]
        A = B.tubo_no_caminho(c, [1.25, 1.1, .5], 3)
        B.loft(M, f"des{i}", A, "desfiado", "fio", f"des{i}", K)
    return B.montar(M, "cordel", _mats(m, K), ZONAS)


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final): campos em props_base.campos
# ==========================================================================

def _cores():
    return carregar_design(AQUI)["cores_pintadas"]


def pintor_batedor(c):
    """Amieiro lavado de anos: o mole foi-se e o veio duro ficou de pé, acinzentado; escuro só onde há mão ou água parada."""
    ma = {k: B.lin(v) for k, v in _cores()["madeira"].items()}
    molhada = ma["vale"] * .52                               # madeira que ainda não secou
    L, zona, nrm = c["loc"], c["zona"], c["nrm"]
    Z = ZONAS
    N = len(L)
    x, y, s = L[:, 0], L[:, 1], L[:, 2] + ORIGEM_S
    # veio de tábua serrada ao lado do coração: linhas compridas que fecham em bico na face
    q = L.copy()
    q[:, 0] += 5.5 * B.ruido(L, 90, 31, 2, (1, 1, 3)) + 1.2 * B.ruido(L, 18, 32, 2, (1, 1, 5))
    bico = ((s - 455) / 165) ** 2 * 26
    fase = (np.sqrt((q[:, 0] + 14) ** 2 + 40 + bico * 16) + .75 * y) / 6.4 + .22 * B.ruido(L, 30, 33, 2, (1, 1, 6))
    a, qual = fase - np.floor(fase), np.floor(fase)
    forte = .45 + .55 * np.abs(np.sin(qual * 12.9898) * 43758.5453 % 1)
    duro = forte * np.where(a < .72, np.exp(-((a - .72) / .17) ** 2), np.exp(-((a - .72) / .07) ** 2))
    fibra = B.ruido(L, 1.5, 34, 2, (1, 1, 24))
    corte = B.suave(.12, .45, np.abs(nrm[:, 2])) * (s > 236) * (s < 330)      # no ombro o veio sai de topo: pontilhado, e não riscas
    duro = duro * (1 - corte) + .35 * corte * (.5 + .5 * B.ruido(L, 2.2, 50, 2))
    aberto = B.suave(.22, .62, B.ruido(L, 1.7, 35, 2, (1, 1, 17))) * (1 - duro)              # veio aberto: poro comprido e fundo
    base = np.broadcast_to(ma["base"], (N, 3))
    base = B.tinta(base, ma["crista"], np.clip(.20 + .85 * duro + .25 * fibra, 0, 1))
    base = B.tinta(base, ma["vale"], np.clip(.62 * aberto + .28 * (1 - duro) * B.suave(-.2, .5, B.ruido(L, 60, 36, 3)) - .10, 0, .85))
    cinza = B.suave(-.10, .45, B.ruido(L, 75, 37, 3, (1, 1, 1.6)))            # prateado de sol e água
    luz = base.mean(1, keepdims=True)
    base = base + (luz * np.array([1.03, 1.0, .93], np.float32) - base) * (.38 * cinza)[:, None]

    pa = B.suave(250, 300, s)
    borda = np.minimum(np.maximum(TOTAL - s, 0), 64 - np.abs(x)) * pa + 99 * (1 - pa)
    centro = np.exp(-((x / 40) ** 2 + ((s - 455) / 88) ** 2) ** 1.3)          # onde a roupa bate
    face = (nrm[:, 1] < -.5) * pa
    polido = np.clip(centro * face * (.85 + .3 * B.ruido(L, 30, 38, 3)), 0, 1)
    base = B.tinta(base, ma["crista"] * 1.06, .40 * polido)
    # água: a ponta da pá e as bordas ficam encharcadas, com risca clara onde secou
    ondula = 13 * B.ruido(L, 34, 39, 3) - 15 * (x / 60) ** 2 + 5 * np.sin(x * .09 + 1) + 3 * B.ruido(L, 9, 40, 2, (1, 1, 2)) + 5 * fibra
    agua = np.clip(B.suave(34, 8, (TOTAL - s) + ondula) * pa + .55 * B.suave(9, 1, borda + .5 * ondula), 0, 1)
    risca = np.exp(-(((TOTAL - s) + ondula - 38) / 3.2) ** 2) * pa
    base = B.tinta(base, molhada, .62 * agua * (1 - .35 * duro))
    base = B.tinta(base, ma["crista"] * 1.12, .26 * risca * (.5 + .5 * B.suave(-.3, .3, B.ruido(L, 20, 49, 2))))
    # lodo e sabão no canto da nervura
    canto = (nrm[:, 1] > .3) * pa * np.exp(-((np.abs(x) - 21.5) / 3.4) ** 2)
    base = B.tinta(base, ma["vale"] * .60, .85 * canto * (.7 + .3 * B.ruido(L, 14, 41, 2)))

    # cabo: duas pegas encardidas
    pg = np.zeros(N, np.float32)
    for m_, meia, k in ((70, 58, .95), (195, 56, .90)):
        pg = np.maximum(pg, k * np.exp(-(np.abs(s - m_) / meia) ** 3.2))
    pg = np.clip(np.maximum(pg, .55 * B.suave(255, 215, s)) * (.85 + .25 * B.ruido(L, 26, 42, 3)), 0, 1)
    base = B.tinta(base, ma["pega"] * (.66 + .20 * fibra)[:, None], .92 * pg)
    base = B.tinta(base, ma["vale"], .45 * pg * np.clip(aberto + .5 * (1 - duro) - .4, 0, 1))
    pe = B.suave(20, 0, s) * (.7 + .3 * B.ruido(L, 5, 43, 2))
    base = base * (1 - .38 * pe)[:, None]

    # mossas: fibra esmagada e escura; quinas da borda gastas e claras
    mos = np.zeros(N, np.float32)
    for ms, ml, _, meia in MOSSAS:
        mos = np.maximum(mos, np.exp(-((s - ms) / (meia * .8)) ** 2) * B.suave(45, 60, x * ml) * (.7 + .4 * B.ruido(L, 3, 44, 2)))
    quina = B.suave(7, 2, borda) * (np.abs(nrm[:, 1]) > .35) * (np.abs(nrm[:, 1]) < .97) * (.6 + .4 * B.ruido(L, 12, 45, 3))
    base = B.tinta(base, ma["crista"] * 1.10, .45 * np.clip(quina, 0, 1) * (1 - agua))
    base = B.tinta(base, ma["vale"] * .60, .60 * np.clip(mos, 0, 1))
    # pancadas na face: meias-luas rasas de botão, fivela e pedra
    panc = B.suave(.62, .76, B.ruido(L, 6.5, 46, 1)) * face * B.suave(20, 5, borda - 30)
    # racha: sombra, e a fibra levantada ao lado
    rx = RACHA_X + 1.6 * np.sin(s * .06)
    d = np.abs(x - rx - 2.2 * (y > 0)) + .5 * B.ruido(L, 8, 47, 2, (1, 1, 3))
    ra = B.suave(498, 535, s)
    fenda = ra * B.suave(1.1 + 1.6 * B.suave(540, 600, s), .3, d) * (np.abs(nrm[:, 1]) > .5)
    base = B.tinta(base, ma["vale"] * .30, .92 * fenda)
    base[zona == Z["racha"]] = ma["vale"] * .34

    # topos: o veio de ponta, escuro de água
    tp = (zona == Z["topo"]) | (zona == Z["cabo_ponta"])
    an = np.sin(np.hypot(x * .5 + 6, y + 60) * 1.9 + 1.3 * B.ruido(L, 9, 48, 2))
    base[tp] = B.tinta(np.broadcast_to(ma["vale"] * .80, (N, 3)), ma["vale"] * .5, np.clip(.4 + .5 * an, 0, 1))[tp]

    rug = np.clip(.84 + .04 * fibra - .29 * polido - .42 * pg - .24 * agua * (1 - pg), .38, .95)
    h = .80 * duro * (1 - .55 * polido) * (1 - .8 * pg) - .42 * aberto * (1 - .6 * polido) + .07 * fibra - .7 * np.clip(mos, 0, 1) - .35 * panc - 1.0 * fenda
    h = np.where(tp, .15 * an, h)
    return np.clip(base, 0, 1), rug, np.zeros(N, np.float32), h.astype(np.float32)


def pintor_cordel(c):
    li = {k: B.lin(v) for k, v in _cores()["linho"].items()}
    L, zona, rel = c["loc"], c["zona"], c["rel"]
    N = len(L)
    t = ((rel[:, 1] * .62 + rel[:, 0]) / 3.0) % 1            # duas pernas torcidas
    perna = np.clip(np.sin(np.pi * t), 0, 1) ** .8
    m = B.ruido(L, 9, 81, 3)
    fio = B.ruido(L, .9, 82, 2, (1, 1, 3))
    cor = B.tinta(np.broadcast_to(li["cordel_vale"] * .72, (N, 3)), li["base"], B.suave(.10, .65, perna))
    cor = B.tinta(cor, li["cordel_crista"], np.clip(.65 * B.suave(.6, 1, perna) + .25 * fio, 0, 1))
    rug = np.full(N, .88, np.float32)
    for i, (z, d) in enumerate(NOS):                         # cada nó junta o seu sebo; o de 20 é o do dedo dela
        k = B.suave(d * .62, d * .40, np.abs(L[:, 2] - z))
        f = 1.0 if i == GASTO else .28 + .20 * abs(math.sin(i * 2.3))
        cor = B.tinta(cor, li["no_gasto"] * (.62 if i == GASTO else .95), .95 * f * k * (.85 + .15 * m))
        rug = rug - .26 * k * (i == GASTO)
    cor = cor * (1 - .16 * B.suave(-280, -380, L[:, 2]) * (.7 + .3 * m))[:, None]            # respingo da barra
    leve = not (zona == ZONAS["no"]).any()                   # na leve, e nos nós pequenos, o cruzamento é pintado
    for z, d in NOS:
        if leve or d < 12:
            a = np.arctan2(L[:, 1], L[:, 0])
            k = np.exp(-((L[:, 2] - z - d * .22 * np.sin(a)) / (d * .10)) ** 2)
            cor = B.tinta(cor, li["cordel_vale"] * .5, .7 * k)
    return np.clip(cor, 0, 1), rug, np.zeros(N, np.float32), .42 * perna.astype(np.float32)


PROPS = {"batedor": (batedor, pintor_batedor, 2048, "sec_arma"), "cordel": (cordel, pintor_cordel, 512, "sec_cordel")}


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
        props_folha.rodar(sys.modules["__main__"], AQUI, [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    for nome in PROPS:
        for v, arq in (("cheia", nome), ("leve", nome + "_leve")):
            preparar_cena()
            o = pintado(nome, v)
            B.exportar(o, AQUI / "props" / f"{arq}.glb")
            print(f"[catarina] {arq}: {o['triangulos']} triângulos, {B.conferir(o)}")
