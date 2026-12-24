"""Props da Elvira Moreiras (setor Props): rodilha e vassoura de giesta. Ver props.md.

    import props
    ro = props.rodilha("cheia"); props.posicionar(ro, arm, "sec_rodilha", props.matriz_rodilha())        # ou "leve"
    va = props.vassoura("cheia"); props.posicionar(va, arm)                                              # sec_arma

RODILHA: origem = pivô `sec_rodilha`, no meio da base do anel, (0, 0, 1558) no mundo; eixos do mundo; -Y = frente.
VASSOURA: origem = eixo do cabo no centro da palma direita parada (s 470); +Z para o molho; +X = face larga do leque.
No código, `s` = mm a partir da ponta do cabo. `python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png.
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
VASSOURA, ORIGEM_S, CABO_R = 1500.0, 470.0, 15.0
ATADO, MOLHO, LEQUE, GROSSO = (980.0, 1060.0), (1060.0, 1500.0), (90.0, 380.0), 120.0
PEGAS = {"parada": {"esquerda": 190.0, "direita": 470.0}, "andar_correr": {"direita": 700.0}, "attack": {"esquerda": 120.0, "direita": 560.0}, "alert": {"direita": 620.0}}
PEGAS_LOCAL = {p: {k: (0.0, 0.0, (s - ORIGEM_S) / 1000) for k, s in v.items()} for p, v in PEGAS.items()}
ANEL, ROLO, VOLTAS = (250.0, 122.0), 64.0, 5

ZONAS = {"rolo": 0, "ponta": 1, "fundo": 2, "cabo": 5, "cabo_topo": 6, "vime": 7, "tufo": 8, "miolo": 9, "haste": 10}
SUPERFICIES = {"linho": ("#CFC3A4", 0.90, 0.0), "lenco__fundo": ("#4A3A2E", 0.95, 0.0), "giesta": ("#8C6F42", 0.80, 0.0), "madeira": ("#A08258", 0.56, 0.0)}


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


def matriz_rodilha(base_mm=(0, 0, 1558)):
    return Matrix.Translation(Vector(base_mm) / 1000)


def matriz_na_pose(palma_mm=(-22, -277, 941), direcao=(-.387, -.227, -.894)):
    """Parada: o molho pousado à frente e à direita, o leque de frente para o inimigo."""
    return matriz(palma_mm, direcao)


# ==========================================================================
# Rodilha
# ==========================================================================

def rodilha(versao="cheia", m=None, fundo_z=14.0):
    """Pano torcido em anel, Ø 250 por fora, buraco de 122, rolo de 64, cinco voltas de torção; disco escuro próprio a `fundo_z` da base.
    `linho` e `lenco__fundo`. Na pintura, `rel` = (volta da seção, ângulo do anel), 0 a 1."""
    cheia = _cheia(versao)
    M = B.Malha()
    R, r = (ANEL[0] + ANEL[1]) / 4, ROLO / 2
    n = 8 if cheia else 4
    N = VOLTAS * n                                           # um passo de seção por anel: as arestas seguem a torção
    P, uv, rel = [], [], []
    for i in range(N + 1):
        t = 2 * math.pi * i / N
        linha, l2, l3 = [], [], []
        for j in range(n + 1):
            f = 2 * math.pi * (j + i) / n                    # ângulo na seção, já com a torção
            lob = (1.055, 1.02, .86, 1.0)[j % 4] if cheia else (1.12, .93)[j % 2]                    # dois gomos à volta da seção, com um sulco fundo entre eles
            irr = 1 + .035 * math.sin(3 * t + 1.1) + .025 * math.sin(7 * t + j % n)
            x, z = r * lob * irr * math.cos(f), r * lob * irr * math.sin(f)
            z = max(-r, min(r * .97, z))                     # assente em baixo e achatado em cima
            linha.append(((R + x) * math.cos(t), (R + x) * math.sin(t), z + r))
            l2.append((2 * math.pi * r * (j + i) / n - 2 * math.pi * r * i / n, 2 * math.pi * R * i / N))
            l3.append((j / n, i / N))
        P.append(linha), uv.append(l2), rel.append(l3)
    q = lambda A, i, j: (A[i][j], A[i + 1][j], A[i + 1][j + 1], A[i][j + 1])                   # noqa: E731
    P[N] = [P[0][j % n] for j in range(n + 1)]               # cinco voltas certas: o fim é o começo
    for i in range(N):
        for j in range(n):
            M.f("rolo", q(P, i, j), q(uv, i, j), "rolo", "rolo", f"r{4 * i // N}", "linho", q(rel, i, j))
    k = 16 if cheia else 8
    d = [((R - .35 * r) * math.cos(2 * math.pi * a / k), (R - .35 * r) * math.sin(2 * math.pi * a / k)) for a in range(k)]
    M.fixas |= {"cima", "baixo", "ponta"}
    B.tampa(M, "cima", [(x, y, fundo_z) for x, y in d], "fundo", "fc", "fc", "lenco__fundo", (.3, 0, 0), (0, .3, 0))
    B.tampa(M, "baixo", [(x, y, 3.0) for x, y in d[::-1]], "fundo", "fb", "fb", "lenco__fundo", (.3, 0, 0), (0, .3, 0))
    if cheia:                                                # a ponta que sobra, saída de baixo, atrás e à esquerda dele
        t = math.radians(38)
        e, l = Vector((math.cos(t), math.sin(t), 0)), Vector((-math.sin(t), math.cos(t), 0))
        q_ = [[tuple(e * a + l * (y * w + s) + Vector((0, 0, z + h * (1 - abs(y))))) for y in (-1, 0, 1)] for a, w, s, z, h in ((106, 11, 0, 12, 14), (124, 14, 2, 3, 12), (140, 19, 7, .8, 7), (155, 22, 13, .5, 2))]
        for i in range(3):
            for j in range(2):
                M.f("ponta", [q_[i][j], q_[i + 1][j], q_[i + 1][j + 1], q_[i][j + 1]], [(j * 21, i * 15), (j * 21, i * 15 + 15), (j * 21 + 21, i * 15 + 15), (j * 21 + 21, i * 15)], "ponta", "ponta", "ponta", "linho")
    return B.montar(M, "rodilha", _mats(m, "linho", "lenco__fundo"), ZONAS, ordem=("linho", "lenco__fundo"))


# ==========================================================================
# Vassoura
# ==========================================================================

def eixo(s):
    """Curva leve no cabo, 12 de lado a lado; a pega de repouso e o atado ficam no eixo."""
    return 6.0 * math.sin(math.pi * (s - 470) / 590) if s < 1060 else 0.0


def _gasto(y, x=0.0):
    """Até onde chega o molho: 1500, e menos do lado -Y, comido a direito pelo chão da pose parada."""
    return min(VASSOURA - 2, 1518 + .443 * y + .235 * x)


def vassoura(versao="cheia", m=None):
    """Cabo descascado Ø 30, atado de três voltas de vime, molho rígido em leque de 16 tufos até 380 de largo. `giesta` e `madeira`."""
    cheia = _cheia(versao)
    G, W, o = "giesta", "madeira", ORIGEM_S
    M = B.Malha()
    n = 8 if cheia else 5
    S = [0, 5, 190, 400, 620, 830, 1000] if cheia else [0, 470, 980]
    A = []
    for s in S:
        r = CABO_R * (1.03 if cheia else 1.1) * (.78 if cheia and s == 0 else 1.0 + .03 * math.sin(s * .017))
        A.append([(eixo(s) * .4 + r * math.cos(g), eixo(s) + r * math.sin(g), s - o) for g in (2 * math.pi * q / n for q in range(n))])
    B.loft(M, "cabo", A, lambda i, j: "cabo_topo" if cheia and i == 0 else "cabo", "cabo", lambda i, j: f"c{int(S[i] >= 400)}", W, comp=S, de=n // 2)
    B.tampa(M, "cabo", A[0], "cabo_topo", "ct", "ct", W, (1, 0, 0), (0, 1, 0))
    # atado: três voltas gordas de vime, a apertar as hastes que sobem pelo cabo
    a0 = ATADO[0]
    meia = lambda s: (B.interp(s, [950, 985, 1060], [19, 25, 40]), B.interp(s, [950, 985, 1060], [19, 25, 45]))         # (x, y)          # noqa: E731
    k = 10 if cheia else 6
    pf = [(950, -1.5), (a0, 0)] + [(a0 + 7 + 25 * v + d, e) for v in range(3) for d, e in ((0, 0), (5, 6.0), (17, 6.0), (22, 0))] if cheia else [(956, 0), (a0 + 4, 5), (1064, 5)]
    A = []
    for s, e in pf:
        hx, hy = meia(s)
        A.append([((hx + e) * math.cos(g), (hy + e) * math.sin(g), s - o + (3 if cheia and s > a0 else 0) * math.sin(g)) for g in (2 * math.pi * q / k for q in range(k))])
    zona = (lambda i, j: "vime" if i > 1 and (i - 2) % 4 != 3 else "haste") if cheia else (lambda i, j: "vime" if i else "haste")                       # noqa: E731
    B.loft(M, "vime", A, zona, "vime", "vime", G, comp=B.acumulado([(e, s, 0) for s, e in pf]), de=k // 2)
    s0, meio = MOLHO[0] - 6, LEQUE[1] / 2
    if not cheia:                                            # um volume só, com oito pontas
        F = lambda s, w, g: [(g * math.sqrt(max(0, 1 - (y * .94) ** 2)) * (1 if q % 2 else .80), y * w, s - o) for q, y in enumerate(np.linspace(-1, 1, 9))]            # noqa: E731
        A = []
        for s, w, g in ((s0, 45, 42), (1210, 108, 50), (1372, 172, 54)):
            f = F(s, w, g)
            A.append(f + [(-x, y, z) for x, y, z in f[::-1]])
        for i in range(2):
            for q in range(18):
                p = (q + 1) % 18
                uv = [((a[1] if q < 8 else -a[1]) if q not in (8, 17) else a[0], a[2]) for a in (A[i][q], A[i][p], A[i + 1][p], A[i + 1][q])]
                M.f("leve", (A[i][q], A[i][p], A[i + 1][p], A[i + 1][q]), uv, "tufo", "leve", "la" if q < 8 else "lb" if 8 < q < 17 else f"l{q}", G)
        for q in range(8):
            a, b, c, d = A[2][q], A[2][q + 1], A[2][17 - q - 1], A[2][17 - q]
            y = (a[1] + b[1]) / 2 * 1.12
            pt = (0.0, y, _gasto(y) - (0 if q % 2 else 22) - o)
            M.f("leve", (a, b, pt), [(p[1], p[2]) for p in (a, b, pt)], "tufo", "leve", "la", G)
            M.f("leve", (c, d, pt), [(-p[1], p[2]) for p in (c, d, pt)], "tufo", "leve", "lb", G)
            for x, z in ((b, c), (d, a)):                    # os flancos de cada ponta
                M.f("leve", (x, z, pt), [(x[0], 0), (z[0], 0), (0, 70)], "miolo", f"f{q}{x[0] > 0}", f"f{q}{x[0] > 0}", G)
        return B.montar(M, "vassoura", _mats(m, G, W), ZONAS, ordem=(G, W))
    # miolo escuro: tapa as frestas entre os tufos
    A = [[(g * math.cos(a), w * math.sin(a) * (1 if math.sin(a) > 0 else .84), min(s, _gasto(w * math.sin(a)) - 135) - o) for a in (2 * math.pi * q / 8 for q in range(8))]          # por cima acaba abaixo dos bicos, também do lado gasto
         for s, w, g in ((s0, 40, 34), (1200, 88, 26), (1400, 138, 22))]
    B.loft(M, "miolo", A, "miolo", "miolo", "miolo", G, de=4)
    B.tampa(M, "miolo", A[-1], "miolo", "mt", "mt", G, (0, 1, 0), (1, 0, 0))
    rng = np.random.default_rng(8)
    tortos = {0: (-16, 10), 8: (10, 15), 13: (20, -6)}       # três fogem do leque (desvio em y, em x)
    cheios = {14: 150.0, 15: -146.0}                         # dois a mais, à frente, no vão que os tortos das beiras deixam
    for t in range(16):
        frente = 1 if t in cheios else t % 2
        y1 = cheios[t] if t in cheios else -meio + 26 + (LEQUE[1] - 52) * t / 13
        x1 = (1 if frente else -1) * (34 - 14 * abs(y1 / meio) ** 2)
        dy, dx = tortos.get(t, (0, 0))
        y1, x1 = y1 + dy, x1 + dx * (1 if frente else -1)
        y0, x0 = y1 * .19, (1 if frente else -1) * 25 * math.sqrt(max(.1, 1 - (y1 * 1.0 / meio) ** 2))
        fim = _gasto(y1, x1) - rng.uniform(0, 26)
        nome, G0 = f"t{t:02d}", rng.uniform(0, math.pi)
        S_ = [s0, 1150, 1290, fim - 92]
        c = lambda s, y0=y0, y1=y1, x0=x0, x1=x1: (x0 + (x1 - x0) * ((s - s0) / 440) ** .8, y0 + (y1 - y0) * ((s - s0) / 440) ** .92)             # noqa: E731
        M.loc[nome] = lambda p, c=c, t=t: (p[0] - c(max(p[2] + o, s0))[0] + 90 * (t % 4), p[1] - c(max(p[2] + o, s0))[1] + 110 * (t // 4), p[2] + o)
        A = []
        for s, a, b in zip(S_, (16, 19, 22, 25), (13, 17, 20, 19)):
            x, y = c(s)
            A.append([(x + b * math.cos(g), y + a * math.sin(g), s - o + (16 * math.sin(2 * g + G0) if s == S_[-1] else 0)) for g in (2 * math.pi * q / 6 + G0 * .3 for q in range(6))])
        B.loft(M, nome, A, "tufo", nome, nome, G, comp=[s - s0 for s in S_])
        # a ponta desfaz-se em seis bicos finos, de comprimento desigual
        cx, cy = c(S_[-1])
        ct = (cx, cy, S_[-1] - o - 26)
        top = A[-1]
        ex, ey = c(fim)
        L_ = 2 * math.pi * 22 / 6
        for q in range(6):
            a, b = top[q], top[(q + 1) % 6]
            m_ = (Vector(a) + Vector(b)) / 2
            px, py = ex + (m_.x - cx) * rng.uniform(.8, 1.5), ey + (m_.y - cy) * rng.uniform(.9, 1.45)
            pt = (px, py, min(fim - (0, 34, 12, 46, 20, 28)[(q + t) % 6], _gasto(py, px)) - o)
            M.f(nome, (a, b, pt), [((q - 3) * L_, 0), ((q - 2) * L_, 0), ((q - 2.5) * L_, 80)], "tufo", nome, nome + f"b{q}", G)
            M.f(nome, (b, ct, pt), [(0, 0), (16, 0), (8, 80)], "miolo", f"{nome}i{q}", f"{nome}i{q}", G)
            M.f(nome, (ct, a, pt), [(16, 0), (32, 0), (8, 80)], "miolo", f"{nome}j{q}", f"{nome}i{q}", G)
    # hastes soltas, a sair do contorno
    for h in range(26):
        y1 = (-1 if h % 2 else 1) * rng.uniform(70, 182) if h < 14 else rng.uniform(-150, 150)
        x1 = (1 if h % 3 else -1) * rng.uniform(34, 60)
        s1, s2 = rng.uniform(1130, 1260), _gasto(y1 * 1.05, x1) - rng.uniform(0, 34)
        a = Vector((x1 * .55, y1 * (s1 - 960) / 520, s1 - o))
        b = Vector((x1, y1 * 1.05, s2 - o))
        md = (a + b) / 2 + Vector((6 * (1 if x1 > 0 else -1), 5 * (1 if y1 > 0 else -1), 0))
        nome = f"h{h:02d}"
        T_ = B.tubo_no_caminho([a, md, b], [2.8, 2.4, 1.4], 3)
        B.loft(M, nome, T_, "haste", nome, nome, G)
        M.fixas.discard(nome)
    return B.montar(M, "vassoura", _mats(m, G, W), ZONAS, margem=.004, ordem=(G, W))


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


def pintor_rodilha(c):
    L, zona, N, Z = c["loc"], c["zona"], len(c["loc"]), ZONAS
    k = _k("linho")
    v, t = c["rel"][:, 0], c["rel"][:, 1]
    go = 1 - np.abs(2 * np.remainder(2 * v, 1) - 1)          # dois gomos à volta da seção: 0 no alto, 1 no fundo do sulco
    go = np.clip(go ** 1.5 + .12 * B.ruido(L, 16, 151, 2), 0, 1)
    # pregas finas ao comprido da torção, irregulares
    V = np.stack([np.cos(v * 2 * np.pi) * 32, np.sin(v * 2 * np.pi) * 32, t * 585 * .10], 1).astype(np.float32)
    pr = B.ruido(V, 7.5, 152, 2)
    pr = 1 - np.abs(pr) * 2.6                                # vinco vivo onde o ruído passa por zero
    pr = np.clip(pr, 0, 1)
    fio = np.sin(v * 2 * np.pi * 32 * 2 * np.pi / 1.7) * np.sin(t * 585 * 2 * np.pi / 1.7)
    man = B.ruido(L, 42, 153, 3)
    cor = B.tinta(np.broadcast_to(k["base"], (N, 3)), k["crista"], np.clip(.50 - .7 * go + .25 * man + .12 * fio, 0, 1))
    alto = L[:, 2] / ROLO
    cor = B.tinta(cor, k["sujo"] * .92, .75 * B.suave(.72, .97, alto + .05 * man) * (1 - .4 * go))
    cor = B.tinta(cor, k["vale"], np.clip(1.05 * B.suave(.38, 1.0, go) + .38 * pr * (1 - go), 0, .95))
    cor = cor * (1 - .50 * B.suave(.80, 1, go))[:, None] * (1 - .35 * B.suave(.30, 0, alto))[:, None]
    dentro = B.suave(76, 62, np.hypot(L[:, 0], L[:, 1])) * B.suave(.75, .2, alto)
    cor = cor * (1 - .45 * dentro)[:, None]
    pt = zona == Z["ponta"]
    cp = B.tinta(np.broadcast_to(k["base"], (N, 3)), k["vale"], np.clip(.25 - .5 * man + .6 * B.suave(126, 112, np.hypot(L[:, 0], L[:, 1])), 0, .9))
    dp = B.ruido(np.stack([L[:, 1] * .8 - L[:, 0] * .6, 0 * v, (L[:, 0] * .8 + L[:, 1] * .6) * .12], 1).astype(np.float32), 5, 154, 2)
    cp = B.tinta(cp, k["vale"], np.clip(.10 - .55 * dp, 0, .6)) * (1 + .12 * fio)[:, None]
    cor = np.where(pt[:, None], cp, cor)
    fd = zona == Z["fundo"]
    cor = np.where(fd[:, None], B.lin(carregar_design(AQUI)["cores_pintadas"]["lenco"]["fundo"]) * (.80 + .10 * man)[:, None], cor)
    h = np.where(fd, 0, np.where(pt, .10 * fio + 1.8 * dp, 2.4 * (1 - go ** 2) - 1.3 * pr * (1 - go) + .10 * fio))
    return np.clip(cor, 0, 1), np.where(fd, .95, np.clip(.90 + .04 * go - .10 * B.suave(.8, 1, alto), .7, .96)), np.zeros(N, np.float32), h


def pintor_vassoura(c):
    L, zona, N, Z = c["loc"], c["zona"], len(c["loc"]), ZONAS
    cor, rug, h = np.zeros((N, 3), np.float32), np.full(N, .8), np.zeros(N)
    w = c["mat"] == "madeira"
    P = L[w]
    s = P[:, 2] + ORIGEM_S
    k = _k("madeira")
    q = np.stack([np.hypot(P[:, 0] + 14, P[:, 1] - 9) + .004 * s + 1.2 * B.ruido(P, 120, 161, 2, (1, 1, 3)), .2 * P[:, 1], P[:, 2]], 1)
    co, tom, rel = _madeira(P, k, q, 162, 4.0, 60)
    a = np.arctan2(P[:, 1], P[:, 0])
    # nós de ramo aparados: anel escuro, coração claro
    no, coracao = np.zeros(len(P)), np.zeros(len(P))
    for sn, an in ((92, .6), (318, 2.5), (566, -1.2), (742, .2), (884, -2.4)):
        d = np.hypot((s - sn) / 1.5, (np.remainder(a - an + np.pi, 2 * np.pi) - np.pi) * CABO_R)
        no, coracao = np.maximum(no, np.exp(-((d - 5) / 1.8) ** 2)), np.maximum(coracao, B.suave(4.5, 3, d))
    on = 18 * B.ruido(P, 30, 163, 2)
    pg = np.maximum.reduce([f * np.exp(-((s + on - x) / 100) ** 4) for x, f in ((170, 1.0), (500, 1.0), (680, .7))])
    co = B.tinta(co, k["crista"] * 1.10, .42 * pg)
    co = B.tinta(co, k["vale"] * .55, .85 * no)
    co = B.tinta(co, k["vale"], .5 * coracao)
    casca = B.suave(.44, .62, B.ruido(P, 16, 164, 2, (1, 1, 5))) * (1 - pg)                                   # restos de casca por descascar
    co = B.tinta(co, k["vale"] * .7, .75 * casca)
    co = co * (1 - .55 * B.suave(925, 958, s))[:, None]
    tp = B.suave(8, 2, s)
    co = B.tinta(co, k["vale"], .5 * tp)
    cor[w], rug[w], h[w] = co, np.clip(.56 + .06 * tom - .18 * pg + .20 * casca + .1 * tp, .34, .9), rel * 1.6 * (1 - .6 * pg) - .5 * no + .35 * casca
    w = ~w
    P, zn, ss = L[w], zona[w], L[w][:, 2]
    k = _k("giesta")
    tufo = np.isin(zn, [Z["tufo"], Z["miolo"]])
    leve = len(c["ob"].data.polygons) < 300
    s = np.where(tufo & (not leve), ss, ss + ORIGEM_S)
    # hastes finas: abrem em leque no volume leve; no cheio, cada tufo já vem endireitado
    y = P[:, 1] / np.where(tufo & leve, np.interp(s, [1060, 1500], [.26, 1]), 1)
    V = np.stack([P[:, 0], y, s * .022], 1).astype(np.float32)
    f1, f2, f3 = B.ruido(V, 2.6, 165, 2), B.ruido(V, 7.5, 166, 2), B.ruido(P, 70, 167, 2)
    go = np.clip(1 - np.abs(f1) * 3.2, 0, 1)                 # frincha entre hastes
    id_ = np.floor(P[:, 0] / 90 + .5) * 3.1 + np.floor(P[:, 1] / 110 + .5) * 5.7
    tt = .5 * np.sin(id_ * 4.3) * (not leve)
    t = np.clip((s - 1060) / 440, 0, 1)
    co = B.tinta(np.broadcast_to(k["base"], (len(P), 3)), k["ponta"], np.clip(.85 * t ** 1.4 + .40 * f1 + .30 * f2 + .30 * tt + .2 * f3 - .05, 0, 1))
    co = B.tinta(co, k["vale"], np.clip(.55 * go + .45 * B.suave(.28, 0, t) - .30 * f2 - .35 * tt, 0, .88))
    co = co * (1 - .45 * go * (1 - .5 * t))[:, None]
    if not leve:                                             # o flanco de cada tufo fica na sombra do vizinho; a ponta esfiapa
        nx = np.abs(c["nrm"][w][:, 0])
        co = np.where((zn == Z["tufo"])[:, None], co * ((.34 + .66 * B.suave(.10, .75, nx)) * (1 - .55 * B.suave(.2, .7, go) * B.suave(.72, .95, t)))[:, None], co)
    else:                                                    # sombra que separa os oito molhos
        lb = np.abs(np.remainder(y / 380 * 8, 1) - .5) * 2
        co = co * (1 - .60 * B.suave(.62, 1, lb) * B.suave(0, .2, t))[:, None]
    co = np.where((zn == Z["miolo"])[:, None], k["vale"] * (.42 + .25 * f2)[:, None], co)
    ba = B.suave(1490, 1440, s + 0) < .5
    co = B.tinta(co, k["vale"] * .9, .35 * ba * tufo * B.suave(-.3, .3, f3))                                 # pó e lama na beira que varre
    vi = zn == Z["vime"]
    u, v = c["rel"][w][:, 0], c["rel"][w][:, 1]
    vf = B.ruido(np.stack([u * .05, 0 * u, v], 1).astype(np.float32), 1.6, 168, 2)
    cv = B.tinta(np.broadcast_to(k["base"] * .92, (len(P), 3)), k["ponta"], np.clip(.35 + .5 * vf + .3 * f3, 0, 1))
    co = np.where(vi[:, None], cv, co)
    ha = zn == Z["haste"]
    fh = B.ruido(np.stack([u, 0 * u, v * .05], 1).astype(np.float32), 2.0, 169, 2)
    co = np.where(ha[:, None], B.tinta(np.broadcast_to(k["base"], (len(P), 3)), k["vale"], np.clip(.45 - .8 * fh, 0, .9)), co)
    cor[w], rug[w] = co, np.where(vi, .62, .80 + .08 * go)
    h[w] = np.where(vi, .18 * vf, np.where(ha, .5 * fh, 1.3 * (1 - go) + .5 * f2))
    return np.clip(cor, 0, 1), np.clip(rug, .34, .95), np.zeros(N, np.float32), h


# ==========================================================================
# Avulsos e folha
# ==========================================================================
#        nome: (função, pintor, lado da textura, osso)
PROPS = {"rodilha": (rodilha, pintor_rodilha, 1024, "sec_rodilha"), "vassoura": (vassoura, pintor_vassoura, 2048, "sec_arma")}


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
            print(f"[elvira] {arq}: {o['triangulos']} triângulos, {B.conferir(o)}")


if __name__ == "__main__":
    if "folha" in sys.argv:
        import folha_props
        folha_props.rodar(sys.modules["__main__"], [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    exportar_avulsos()
