"""Props do Garcia Barreiro (setor Props): gorro de ferro e chuço da arca. Ver props.md.

    import props
    go = props.gorro("cheia"); props.posicionar(go, arm, "sec_gorro", props.matriz_gorro())      # ou "leve"
    ch = props.chuco("cheia"); props.posicionar(ch, arm)                                         # sec_arma

GORRO: origem = pivô `sec_gorro`, no centro da beira (0, 0, 1694 no mundo); eixos do mundo. Forma igual à frente e atrás: o jogo gira-o 180°.
CHUÇO: origem = eixo da haste no centro da palma direita parada (s 1060); +Z para o ferro; +X = face larga da folha.
No código, `s` = mm a partir do pé da haste. `python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png.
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
CHUCO, ORIGEM_S = 1780.0, 1060.0
ALVADO, FOLHA = (1530.0, 1640.0), (140.0, 38.0, 8.0)
ANEIS = (1420.0, 1440.0)
PEGAS = {"parada_andar_correr": {"direita": 1060.0}, "attack": {"direita": 620.0, "esquerda": 1180.0}, "alert": {"direita": 620.0, "esquerda": 1200.0}}
PEGAS_LOCAL = {p: {k: (0.0, 0.0, (s - ORIGEM_S) / 1000) for k, s in v.items()} for p, v in PEGAS.items()}
GORRO = (205.0, 236.0, 105.0)
#        ângulo (graus, -90 = frente, 180 = direita dele), quanto subiu do bordo (0 a 1), raio, fundo
MOSSAS = ((-128, .42, 21, 4.0), (-158, .66, 15, 3.4), (58, .50, 22, 4.0), (-20, .95, 18, 3.2))

ZONAS = {"haste": 0, "pe": 1, "alvado": 4, "folha": 5, "fio": 6, "cravo": 7, "calota": 10, "borda": 11, "dentro": 12}
SUPERFICIES = {"ferro": ("#6F6D69", 0.52, 0.92), "freixo": ("#8F7350", 0.58, 0.0)}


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


def matriz_gorro(beira_mm=(0, 0, 1694)):
    return Matrix.Translation(Vector(beira_mm) / 1000)


def matriz_na_pose(palma_mm=(-385, -150, 1060), direcao=(.014, -.056, .998)):
    """Cravado no chão ao lado direito, a face larga da folha para a frente."""
    return matriz(palma_mm, direcao)


# ==========================================================================
# Gorro
# ==========================================================================

def _perfil(t):
    """t 0 (beira) a 1 (alto) -> (raio relativo, altura). Quase a prumo na beira, cheio em cima: calota batida numa forma."""
    a = t * math.pi / 2
    return math.cos(a) ** .82, GORRO[2] * math.sin(a) ** .96


def gorro(versao="cheia", m=None):
    """Calota de uma chapa, 205 × 236 × 105, borda dobrada de 5. As mossas são relevo pintado. `ferro`. Na pintura, `rel` = planta do alto."""
    cheia = _cheia(versao)
    M = B.Malha()
    n = 20 if cheia else 10
    a, b = GORRO[0] / 2 - 2.5, GORRO[1] / 2 - 2.5
    ang = [2 * math.pi * k / n for k in range(n)]

    def aro(r, z, fora=0.0):
        return [((a * r + fora) * math.cos(g), (b * r + fora) * math.sin(g), z) for g in ang]
    T_ = (.07, .20, .36, .53, .71, .88) if cheia else (.09, .42, .76)
    if cheia:
        A = [aro(1, 20, -4.0), aro(1, 1.0, -2.0), aro(1, 0, 1.2), aro(1, 2.4, 2.5), aro(1, 5.2, 1.6), aro(1, 6.2, .2)]
        zona = ["dentro", "borda", "borda", "borda", "borda"]
    else:
        A = [aro(1, 8, -4.0), aro(1, 0, 0), aro(1, 4, 2.5)]
        zona = ["dentro", "borda"]
    nb = len(zona)
    for t in T_:
        r, z = _perfil(t)
        A.append(aro(r, z))
    P = [(0, 0)]                                             # comprimento do arco, do alto para a beira
    ac, ant = [], (0.0, GORRO[2])
    for r, z in [(x[0][0], x[0][2]) for x in A[::-1]]:
        ac.append((ac[-1] if ac else 0) + math.hypot(r - ant[0], z - ant[1]))
        ant = (r, z)
    ac = ac[::-1]
    for i in range(len(A) - 1):
        z_ = zona[i] if i < nb else "calota"
        for j in range(n):
            k = (j + 1) % n
            uv = [(ac[q] * math.cos(ang[t]), ac[q] * math.sin(ang[t])) for q, t in ((i, j), (i, k), (i + 1, k), (i + 1, j))]
            M.f("gorro", [A[i][j], A[i][k], A[i + 1][k], A[i + 1][j]], uv, z_, "calota" if i >= nb else f"b{'d' if i == 0 else 'o'}", "gorro", "ferro")
    for j in range(n):
        k = (j + 1) % n
        M.f("gorro", [A[-1][j], A[-1][k], (0, 0, GORRO[2])], [(ac[-1] * math.cos(ang[j]), ac[-1] * math.sin(ang[j])), (ac[-1] * math.cos(ang[k]), ac[-1] * math.sin(ang[k])), (0, 0)],
            "calota", "calota", "gorro", "ferro")
    M.fixas.add("gorro")                                     # aberto por baixo: a cabeça tapa
    return B.montar(M, "gorro_de_ferro", _mats(m, "ferro"), ZONAS)


# ==========================================================================
# Chuço
# ==========================================================================

def raio(s):
    return B.interp(s, [0, 1060, 1545], [17.0, 16.0, 14.0]) + .35 * math.sin(s * .013)


def chuco(versao="cheia", m=None):
    """Haste de freixo de 1780 com o ferro, reta, e folha em losango de 140 × 38 × 8 sem asas. `freixo` e `ferro`."""
    cheia = _cheia(versao)
    W, F = "freixo", "ferro"
    M = B.Malha()
    o = ORIGEM_S
    n = 10 if cheia else 6
    c = 1 if cheia else 1.08                                 # com poucos lados, engorda para manter o vulto
    S = [0, 5, 60, 420, 800, 1200, 1545] if cheia else [0, 1540]
    R = []
    for s in S:
        r = raio(s) * c * ((.80 if s == 0 else 1) if cheia else 1)
        R.append([(r * math.cos(g), r * math.sin(g), s - o) for g in (2 * math.pi * k / n for k in range(n))])
    B.loft(M, "haste", R, lambda i, j: "pe" if cheia and i < 1 else "haste", "haste", lambda i, j: f"h{(S[i] >= 420) + (S[i] >= 1200)}" if cheia else "h", W, comp=S, de=n // 2)
    B.tampa(M, "haste", R[0], "pe", "pe", "pe", W, (1, 0, 0), (0, 1, 0))
    # alvado: chapa enrolada, estrangula no pescoço
    s0, s1 = ALVADO
    A_ = [(s0 + 1, 14.0), (s0, 17.2), (s0 + 7, 17.6), (s0 + 12, 16.2), (s0 + 62, 13.2), (s1 - 8, 8.6), (s1 + 6, 7.0)] if cheia else [(s0, 17.5), (s1, 8)]
    q = [[(r * math.cos(g), r * math.sin(g), s - o) for g in (2 * math.pi * (k + .5) / n for k in range(n))] for s, r in A_]
    B.loft(M, "alvado", q, "alvado", lambda i, j: "al0" if i < 1 else "al", "alvado", F, comp=[s + (3 if s == s0 + 1 else 0) * -1 for s, _ in A_] if cheia else None, de=n // 2)
    # folha: losango; nervura ao meio, dois fios claros de 4
    L, larg, esp = FOLHA
    f0 = CHUCO - L
    if cheia:
        perf = [(-9, 6.5, 6.0), (6, 9.5, 5.2), (26, 17.0, 4.4), (40, 19.0, 4.0), (80, 12.6, 3.2), (118, 5.6, 2.0), (136, 1.6, .9)]
        A = []
        for z, w, t in perf:
            fio = min(4.0, w * .55)
            e = .35
            A.append([(x, y, f0 + z - o) for x, y in ((0, w), (t * fio / w + e, w - fio), (t, 0), (t * fio / w + e, -(w - fio)), (0, -w), (-t * fio / w - e, -(w - fio)), (-t, 0), (-t * fio / w - e, w - fio))])
        zona = lambda i, j: "fio" if j in (0, 3, 4, 7) else "folha"                             # noqa: E731
        grupo = lambda i, j: f"fo{j}"                                                            # noqa: E731
        ilha = lambda i, j: "fa" if j < 4 else "fb"                                               # noqa: E731
        B.loft(M, "folha", A, zona, grupo, ilha, F, comp=[p[0] for p in perf])
        pt = (0.0, 0.0, CHUCO - o)
        for j in range(8):
            k = (j + 1) % 8
            M.f("folha", [A[-1][j], A[-1][k], pt], [(j * .8, 0), (j * .8 + .8, 0), (j * .8 + .4, 4)], "fio", f"fo{j}", "fponta", F)
        for i, sg in enumerate((1, -1)):
            _cravo(M, f"cr{i}", Vector((0, sg * 15.2, s0 + 34 - o)), Vector((0, sg, .1)).normalized(), 4.6, 2.6, F)
    else:
        A = [[(x * t, y * w, f0 + z - o) for x, y in ((0, 1), (1, 0), (0, -1), (-1, 0))] for z, w, t in ((-6, 8, 6), (38, 19.5, 4.4))]
        B.loft(M, "folha", A, "folha", lambda i, j: f"fo{j}{i}", lambda i, j: "fa" if j < 2 else "fb", F, comp=[-6, 38])
        pt = (0.0, 0.0, CHUCO - o)
        for j in range(4):
            k = (j + 1) % 4
            y = A[-1]
            uv = lambda p: (p[1] * (1 if j < 2 else -1), p[2])                                 # noqa: E731
            M.f("folha", [y[j], y[k], pt], [uv(y[j]), uv(y[k]), uv(pt)], "folha", f"fo{j}2", "fa2" if j < 2 else "fb2", F)
    return B.montar(M, "chuco", _mats(m, W, F), ZONAS, ordem=(W, F))


def _cravo(M, nome, c, n, r, alto, mat, lados=6):
    """Cabeça de cravo batida."""
    u = n.orthogonal().normalized()
    v = n.cross(u)
    aro = lambda k, h: [tuple(c + n * h + (u * math.cos(a) + v * math.sin(a)) * r * k) for a in (2 * math.pi * q / lados for q in range(lados))]            # noqa: E731
    A = [aro(1, -.8), aro(.72, alto * .7)]
    M.fixas.add(nome)
    uv = lambda p: ((Vector(p) - c).dot(u) * 1.2, (Vector(p) - c).dot(v) * 1.2)          # noqa: E731
    for k in range(lados):
        q = (A[0][k], A[0][(k + 1) % lados], A[1][(k + 1) % lados], A[1][k])
        M.f(nome, q, [uv(p) for p in q], "cravo", nome, nome, mat)
    M.f(nome, A[1], [uv(p) for p in A[1]], "cravo", nome, nome, mat)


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


def _ferro(L, k, seed=0, marca=11.0, fundo=.8, claro=0.0, fio="crista", viva=1.0):
    """Ferro de forja: batidas, casca escura no vale, quina limpa. `claro` 0-1 = limpo pelo uso; `viva` = quanto a quina entre batidas aclara. (cor, rug, altura)"""
    N = len(L)
    alt, quina = B.martelado(L, marca, fundo, 11 + seed)[:2]
    n, f = B.ruido(L, 24, 21 + seed, 3), B.ruido(L, 2.2, 22 + seed, 3)
    cor = B.tinta(np.broadcast_to(k["base"], (N, 3)), k[fio], np.clip(.20 + .34 * viva * quina + .30 * n + .10 * f, 0, 1))
    cor = B.tinta(cor, k["vale"], np.clip(.32 - .55 * alt / max(fundo, .1) - .30 * n, 0, .85))
    cor = B.tinta(cor, k[fio] * 1.2, .8 * claro)
    return cor, np.clip(.50 + .08 * n + .09 * f - .24 * claro - .06 * viva * quina, .22, .85), alt * (1 - .6 * claro) + .06 * f


def pintor_gorro(c):
    L, zona, N, Z = c["loc"], c["zona"], len(c["loc"]), ZONAS
    k = _k("ferro")
    dentro, borda = zona == Z["dentro"], zona == Z["borda"]
    # mossas: bacia rasa com beira levantada e clara
    h2, fundo, beira = np.zeros(N), np.zeros(N), np.zeros(N)
    for g, t, r, prof in MOSSAS:
        rr, z = _perfil(t)
        g = math.radians(g)
        p = np.float32([GORRO[0] / 2 * rr * math.cos(g), GORRO[1] / 2 * rr * math.sin(g), z])
        d = np.linalg.norm((L - p) * np.float32([1, 1.18, .94]), axis=1) / r + .22 * B.ruido(L, 17, 31, 2)
        h2 -= prof * np.clip(1 - d * d, 0, 1) ** 1.3
        h2 += .40 * np.exp(-((d - 1.12) / .24) ** 2)
        fundo = np.maximum(fundo, B.suave(.85, .20, d))
        beira = np.maximum(beira, np.exp(-((d - 1.10) / .20) ** 2) * B.suave(-.45, .35, B.ruido(L, 11, 38, 2)))
    alto = L[:, 2] / GORRO[2]
    mao = B.suave(.70, .96, alto + .10 * B.ruido(L, 26, 32, 2))                                             # onde se pega para o tirar
    quina = np.exp(-((L[:, 2] - 2.6) / 1.8) ** 2) * borda
    ris = B.suave(.52, .75, B.ruido(np.stack([L[:, 0] * .10 + L[:, 2] * .05, L[:, 1] * .9, L[:, 2] * .9 + L[:, 0] * .3], 1).astype(np.float32), 2.0, 35, 2))
    claro = np.clip(.50 * mao + .40 * beira + .75 * quina + .30 * ris, 0, 1)
    cor, rug, h = _ferro(L, k, 0, 27, .42, claro.astype(np.float32), viva=.12)
    casca = B.suave(.02, .42, B.ruido(L, 38, 36, 4) + .25 * B.ruido(L, 7, 37, 2)) * (1 - claro)               # casca de forja: manchas grandes, escuras e baças
    cor = B.tinta(cor, k["vale"], .55 * casca)
    rug = rug + .10 * casca
    n1, n2 = B.ruido(L, 15, 33, 3), B.ruido(L, 4.5, 34, 3)
    lado = .5 + .5 * L[:, 0] / 102                                                                         # enferruja mais de um lado
    fe = B.suave(24, 5, L[:, 2] + 12 * n1 - 14 * lado) * B.suave(-.35, .25, n1 + .5 * n2) + .75 * fundo * B.suave(-.10, .45, n2 + .5 * n1)
    fe = np.maximum(fe, .9 * np.exp(-((L[:, 2] - 7.5) / 1.6) ** 2) * B.suave(-.6, .1, n2))
    fe = np.clip(fe, 0, 1) * (1 - .9 * quina)
    fer = k["ferrugem"] * (.80 + .45 * n2 + .20 * n1)[:, None]
    cor = B.tinta(cor, fer, .88 * fe)
    cor = B.tinta(cor, k["vale"] * .55, .8 * dentro)
    rug = .55 + (rug - .50) * .8 - .02 * mao + .35 * fe
    return np.clip(cor, 0, 1), np.clip(rug, .30, .95), .92 * (1 - .92 * fe) * (1 - .5 * dentro), h * (1 - .4 * fe) + h2 + .16 * fe * n2


def pintor_chuco(c):
    L, zona, N, Z = c["loc"], c["zona"], len(c["loc"]), ZONAS
    S = L[:, 2] + ORIGEM_S
    cor, rug, met, h = np.zeros((N, 3), np.float32), np.zeros(N), np.zeros(N), np.zeros(N)
    w = c["mat"] == "freixo"
    P, s = L[w], S[w]
    k = _k("freixo")
    q = np.stack([np.hypot(P[:, 0] + 30, P[:, 1] - 16) + .006 * s + 1.6 * B.ruido(P, 150, 41, 2, (1, 1, 3)), .2 * P[:, 1], P[:, 2]], 1)
    cr, tom, rel = _madeira(P, k, q, 42, 4.2, 60)
    on = 22 * B.ruido(P, 30, 43, 2)
    pg = np.maximum.reduce([f * np.exp(-((s + on - x) / 88) ** 4) for x, f in ((620, .85), (1060, 1.0), (1190, .8))])
    cr = cr * (.80 + .10 * B.ruido(P, 70, 48, 2, (1, 1, 3)))[:, None]                                        # encardida onde a mão não passa
    cr = B.tinta(cr, k["pega"] * (1.12 + .28 * np.clip(tom, -1, 1))[:, None], .85 * pg)
    # marca da arca: dois anéis queimados, com o chamuscado em volta
    d = np.min([np.abs(s - a) for a in ANEIS], 0) + .5 * B.ruido(P, 5, 44, 2)
    q_ = B.suave(4.6, 3.6, d)
    cr = B.tinta(cr, k["queimado"] * 1.7, .55 * B.suave(13, 4, d + 2.5 * B.ruido(P, 6, 45, 2)))
    cr = B.tinta(cr, k["queimado"] * .55, .95 * q_)
    pe = B.suave(120, 15, s + 30 * B.ruido(P, 16, 46, 3))
    cr = B.tinta(cr, k["vale"] * .62, .70 * pe)
    mossa = B.suave(.60, .80, B.ruido(P, 5, 47, 2, (1, 1, 1.4))) * (1 - pg) * B.suave(900, 200, s)
    cr = B.tinta(cr, k["vale"] * .8, .6 * mossa)
    cr = cr * (1 - .40 * B.suave(ALVADO[0] - 22, ALVADO[0] - 2, s))[:, None]
    cor[w], rug[w] = cr, np.clip(.58 + .06 * tom - .18 * pg + .22 * pe + .10 * q_, .36, .92)
    h[w] = rel * 1.6 * (1 - .6 * pg) - .5 * q_ - .5 * mossa
    w = ~w
    P, s, z = L[w], S[w], zona[w]
    k = _k("ferro")
    y = np.abs(P[:, 1])
    meia = np.interp(s, [1631, 1646, 1666, 1680, 1720, 1758, 1776, 1780], [6.5, 9.5, 17, 19, 12.6, 5.6, 1.6, 0])
    na = s > ALVADO[1] + 3
    borda = np.maximum(meia - y, 0)
    fio = na * B.suave(4.6, 3.4, borda + .6 * B.ruido(P, 6, 51, 2))
    fio = np.maximum(fio, B.suave(1764, 1772, s))
    nerv = na * np.exp(-(P[:, 1] / 1.3) ** 2) * B.suave(1770, 1750, s)
    co, ru, hh = _ferro(P, k, 3, 10, .28, np.clip(fio + .45 * nerv + .35 * (z == Z["cravo"]), 0, 1).astype(np.float32), "fio", .45)
    ris = B.ruido(np.stack([P[:, 1] * .15, 0 * s, P[:, 2] + .5 * P[:, 1]], 1).astype(np.float32), 1.3, 52, 2)
    co = B.tinta(co, k["fio"] * (1.55 + .10 * ris)[:, None], .9 * fio)
    ru = ru - .02 + fio * (.27 + .06 * ris - ru) * .9
    # picado de ferrugem no alvado e na boca
    n2 = B.ruido(P, 3.6, 53, 3)
    fe = np.clip(B.suave(.10, .40, n2 + .4 * B.ruido(P, 14, 54, 2)) * ~na + .8 * np.exp(-((s - 1531) / 3.5) ** 2), 0, 1) * (1 - .8 * (z == Z["cravo"]))
    co = B.tinta(co, k["ferrugem"] * (1 + .25 * n2)[:, None], .80 * fe)
    em = np.exp(-((np.remainder(np.arctan2(P[:, 1], P[:, 0]) - 2.4 + np.pi, 2 * np.pi) - np.pi) * 14 / .9) ** 2) * ~na * (s > 1543)
    co = B.tinta(co, k["vale"] * .45, np.clip(.85 * em + .55 * np.exp(-((s - 1543) / 1.3) ** 2), 0, 1))
    cor[w], rug[w], met[w], h[w] = co, np.clip(ru + .35 * fe, .24, .92), (.95 - .25 * fio) * (1 - .9 * fe), hh * (1 - fio) - .5 * em - .15 * fe + .03 * fio * ris
    return np.clip(cor, 0, 1), rug, met, h


# ==========================================================================
# Avulsos e folha
# ==========================================================================
#        nome: (função, pintor, lado da textura, osso)
PROPS = {"gorro": (gorro, pintor_gorro, 1024, "sec_gorro"), "chuco": (chuco, pintor_chuco, 2048, "sec_arma")}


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
            print(f"[garcia] {arq}: {o['triangulos']} triângulos, {B.conferir(o)}")


if __name__ == "__main__":
    if "folha" in sys.argv:
        import folha_props
        folha_props.rodar(sys.modules["__main__"], [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    exportar_avulsos()
