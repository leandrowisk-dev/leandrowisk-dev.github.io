"""Props da Senhorinha Fagundes (setor Props): aguilhada de zambujeiro (ponteira e pazinha de ferro) e a bolsa do contrato. Ver props.md.

    import props
    ag = props.aguilhada("cheia"); props.posicionar(ag, arm)     # sec_arma; ou "leve"
    bo = props.bolsa("cheia", assenta=f)                         # f(x, z) -> (ponto, normal) no vestido, em mm; sem f, a direito

AGUILHADA, referencial (metros): origem = eixo **real** da vara no centro da palma DIREITA parada (1100 mm do fio da pazinha); +Z = para a
ponteira; +X = para cima na T-pose, e é para onde olha a face da pazinha.
BOLSA: origem = meio da face de trás, a que encosta no vestido; +Z = para cima, -Y = para fora do peito, +X = esquerda dela.

No código, `s` = mm a partir do fio da pazinha. Rodar `python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png.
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
VARA, ORIGEM_S = 1850.0, 1100.0
#        s, volta (graus: 0 = +X), quanto salta
NOS = ((300, 70, 8.0), (440, 215, 6.5), (620, 330, 11.0), (760, 130, 6.0), (940, 255, 7.0), (1290, 20, 9.0), (1420, 170, 7.5), (1560, 300, 10.0), (1670, 95, 6.5))
PEGAS_LISAS = ((700.0, 900.0), (1000.0, 1260.0))
PA_S, PA_LARG, PA_ESP, PA_ALV = 150.0, 92.0, 5.0, 50.0
PONTEIRA_S, ALVADO_P, BICO_R = 1760.0, 55.0, 4.5
PEGAS = {"parada": {"direita": 1100.0, "esquerda": 1200.0}, "andar_correr": {"direita": 1100.0}, "attack": {"direita": 750.0, "esquerda": 1250.0},
         "alert_e_call_group": {"direita": 900.0}, "death": {"direita": 1250.0}}

BOLSA, PALA, BOTAO, CANTO = (130.0, 160.0, 10.0), 45.0, 16.0, (26.0, 14.0)

ZONAS = {"vara": 0, "topo": 1, "pa": 4, "fio": 5, "alvado": 6, "bico": 7, "ponta": 8, "cravo": 9, "saco": 14, "lado": 15, "pala": 16, "pala_beira": 17, "botao": 18, "pergaminho": 19}
SUPERFICIES = {"zambujeiro": ("#5C4733", 0.60, 0.0), "ferro": ("#5E5B57", 0.56, 0.95), "encerado": ("#3B342B", 0.34, 0.0), "encerado__pergaminho": ("#CDBB94", 0.60, 0.0)}


def _mats(m, *chaves):
    m = m or {}
    return {k: m.get(k) or material(k, *SUPERFICIES[k]) for k in chaves}


def _confere_versao(v):
    if v not in ("cheia", "leve"):
        raise ValueError(f"versao = {v!r}: use 'cheia' ou 'leve'")


# ==========================================================================
# Eixo em S, pegas e pose
# ==========================================================================
_SY = ([0, 150, 350, 600, 850, 1100, 1350, 1560, 1760, 1850], [0, 3, 13, 22, 13, -5, -16, -11, -2, 0])
_SX = ([0, 150, 440, 800, 1150, 1500, 1760, 1850], [0, 0, -5, 3, 6, -4, 0, 0])


def _suave1(x, tab):
    """Interpolação cúbica monótona por pedaços: sem cotovelo nos pontos dados."""
    xs, ys = np.array(tab[0], float), np.array(tab[1], float)
    m = np.gradient(ys, xs)
    x = np.clip(x, xs[0], xs[-1])
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
    h = xs[i + 1] - xs[i]
    t = (x - xs[i]) / h
    return (2 * t ** 3 - 3 * t * t + 1) * ys[i] + (t ** 3 - 2 * t * t + t) * h * m[i] + (-2 * t ** 3 + 3 * t * t) * ys[i + 1] + (t ** 3 - t * t) * h * m[i + 1]


def _eixo(s):
    return _suave1(s, _SX), _suave1(s, _SY)


def ponto(s, x=0.0, y=0.0):
    """(s, x, y) -> mm no referencial da vara; `x` e `y` contam do eixo torto. A origem fica sobre ele em s 1100."""
    (ax, ay), (ox, oy) = _eixo(s), _eixo(ORIGEM_S)
    return (x + float(ax - ox), y + float(ay - oy), s - ORIGEM_S)


def raio(s):
    """50 em baixo, 45 na mão, 38 na ponta, com 4 de irregular."""
    return B.interp(s, [0, 1100, VARA], [25.0, 22.5, 19.0]) + 1.0 * math.sin(s * .011 + 1) + .8 * math.sin(s * .027)


def pega(s):
    """Centro da palma (m) no referencial da vara, sobre o eixo real."""
    return Vector(ponto(s)) / 1000


PEGAS_LOCAL = {p: {k: tuple(pega(s)) for k, s in v.items()} for p, v in PEGAS.items()}


def matriz(a_mm, sa, b_mm, sb, face=(0, -1, 0)):
    """Vara -> mundo (m): o eixo real passa por `a_mm` em `sa` e por `b_mm` em `sb`; a face da pazinha olha para `face`."""
    a, b = Vector(a_mm) / 1000, Vector(b_mm) / 1000
    pa, pb = pega(sa), pega(sb)
    k = 1 if sb > sa else -1
    z = (b - a).normalized() * k
    x = Vector(face)
    x = (x - x.dot(z) * z).normalized()
    R = Matrix((x, z.cross(x), z)).transposed()
    R = R @ ((pb - pa) * k).normalized().rotation_difference(Vector((0, 0, 1))).to_matrix()
    mt = R.to_4x4()
    mt.translation = a - R @ pa
    return mt


def matriz_na_pose(pe_mm=(20, -380, 0), ponta_mm=(-110, -256, 1841)):
    """Cravada à frente do corpo: fio no chão, face da pazinha para a frente."""
    return matriz(pe_mm, 0.0, ponta_mm, VARA)


def matriz_na_tpose(palma_mm=(-770, 0, 1390)):
    """Deitada ao longo de Y, a ponteira para trás, +X para cima."""
    mt = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))).to_4x4()
    mt.translation = Vector(palma_mm) / 1000
    return mt


def matriz_bolsa(centro_mm=(20, -150, 1235)):
    return Matrix.Translation(Vector(centro_mm) / 1000)


def posicionar(ob, arm, osso="sec_arma", mt=None):
    """Prende 100% em `osso`, no descanso."""
    return B.prender_no_osso(ob, arm, osso, mt)


# ==========================================================================
# Aguilhada
# ==========================================================================

def _salto(s, a):
    """Quanto a madeira sai do raio em (s, ângulo): o galho cortado e o colo que ele deixou à volta."""
    q = 0.0
    for sn, g, k in NOS:
        d = (a - math.radians(g) + math.pi) % (2 * math.pi) - math.pi
        q += k * math.exp(-((s - sn - 5 * math.cos(d)) / 17) ** 2 - (d / .62) ** 2)
        q += .16 * k * math.exp(-((s - sn) / 30) ** 2)       # o tronco engrossa todo ali
    return q


def aguilhada(versao="cheia", m=None):
    """Zambujeiro torto de 1850 com nove nós, casca raspada; pazinha de ferro em baixo e ponteira em cima. `zambujeiro` e `ferro`.
    `rel` = (perímetro, s)."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    W, F = "zambujeiro", "ferro"
    M = B.Malha()
    if cheia:
        S = sorted({112.0, 200.0, 370.0, 530.0, 690.0, 850.0, 1040.0, 1160.0, 1355.0, 1782.0} | {float(n[0] + d) for n in NOS for d in (-21, 0, 20)})
    else:
        S = [112.0] + [float(n[0]) for n in NOS if n[2] > 6.9] + [530.0, 1110.0, 1775.0]
        S = sorted(S)
    lados = 11 if cheia else 7
    R = []
    for s in S:
        an = []
        for k in range(lados):
            a = 2 * math.pi * k / lados + s * .0011          # os anéis acompanham o veio torcido
            r = raio(s) * (1 + .035 * math.sin(2 * a + s * .007) + .022 * math.sin(3 * a - s * .013)) + _salto(s, a)
            an.append(ponto(s, r * math.cos(a), r * math.sin(a)))
        R.append(an)
    sm = lambda i: (S[i] + S[i + 1]) / 2                                     # noqa: E731
    B.loft(M, "vara", R, "vara", "vara", lambda i, j: f"v{sum(sm(i) > c for c in ((380, 700, 1040, 1420) if cheia else (900,)))}", W, comp=S, de=lados // 2)
    _pazinha(M, cheia, F)
    _ponteira(M, cheia, F)
    return B.montar(M, "aguilhada", _mats(m, W, F), ZONAS, ordem=(W, F))


def _pazinha(M, cheia, F):
    """Ferro chato de 92 com o fio gasto em curva, que se enrola num alvado de 50 à volta da madeira."""
    n = 12 if cheia else 6
    #    s, meia largura, meia grossura, quanto é redondo (0 = chapa, 1 = tubo)
    P = [(0, 41.0, .7, 0), (7, 44.0, 1.7, 0), (30, 46.0, 2.5, 0), (66, 45.0, 2.6, 0), (84, 40.0, 4.0, .12), (99, 31.5, 14.0, .6), (108, 28.0, 25.5, 1), (144, 28.6, 28.0, 1), (147, 30.4, 29.8, 1), (PA_S, 28.8, 28.2, 1), (PA_S - 1, 25.6, 25.0, 1)] if cheia else \
        [(2, 43.0, 1.0, 0), (72, 45.5, 2.8, 0), (106, 29, 26, 1), (PA_S, 29.5, 28.5, 1)]
    A = []
    for s, a, b, red in P:
        an = []
        for k in range(n):
            g = 2 * math.pi * (k + (.5 if cheia else 0)) / n
            c, d = math.cos(g), math.sin(g)
            if red < .5:                                     # chapa: retângulo de lados corridos, com o meio da face um nada mais grosso
                y = a * math.copysign(min(1, abs(c) * 1.10), c)
                x = b * math.copysign(min(1, abs(d) * 1.9), d)
            else:
                y, x = a * c, b * d
            ss = s
            if s < 60:                                       # a terra comeu o fio: em curva, mais de um lado
                ss = s + (1 - s / 60) * (9.0 * (y / 46) ** 2 + 4.5 * (y / 46) - 1.0 + 1.2 * math.sin(y * .22))
            x += 2.2 * math.sin(min(s, 90) / 90 * math.pi) * (red < .5)                    # leve concha
            p = ponto(max(s, 60), x, y) if red > .5 else ponto(100, x, y)
            an.append((p[0], p[1], max(ss, 0) - ORIGEM_S))
        A.append(an)
    zona = lambda i, j: "fio" if P[i][0] < 5 else "pa" if P[i][3] < .5 else "alvado"         # noqa: E731
    B.loft(M, "pa", A, zona, lambda i, j: "pa" if i < (8 if cheia else 9) else "pal", "pa", F, comp=[p[0] for p in P[:-1]] + [P[-1][0] + (5 if cheia else 0)], de=0)
    B.tampa(M, "pa", A[0], "fio", "pafio", "paf", F, (0, 1, 0), (1, 0, 0))
    if cheia:
        for i, sg in enumerate((1, -1)):
            c = Vector(ponto(127, sg * 27.6, 2 * sg))
            _cravo(M, f"cp{i}", c, Vector((sg, .07 * sg, 0)).normalized(), 5.4, 3.0, F)


def _ponteira(M, cheia, F):
    n = 10 if cheia else 5
    P = [(1758, 19.4), (1759, 22.6), (1765, 23.2), (1771, 21.6), (1800, 18.4), (1812, 12.0), (1817, 8.2), (1826, 6.6), (1842, 4.6), (1848, 3.4), (VARA, 1.6)] if cheia else [(1757, 23.5), (1810, 14.0), (1820, 7.5), (1848, 3.0)]
    A = [[ponto(s, r * math.cos(g), r * math.sin(g)) for g in (2 * math.pi * k / n for k in range(n))] for s, r in P]
    B.loft(M, "pt", A, lambda i, j: "alvado" if P[i][0] < 1812 else "bico" if P[i][0] < 1842 else "ponta", lambda i, j: "pta" if i < (4 if cheia else 1) else "ptb", "pt", F, comp=[s for s, _ in P])
    B.tampa(M, "pt", A[-1], "ponta", "ptb", "ptt", F, (1, 0, 0), (0, 1, 0))
    if cheia:
        _cravo(M, "ct", Vector(ponto(1786, 0, -20.0)), Vector((0, -1, .12)).normalized(), 4.4, 2.6, F)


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
# Bolsa do contrato
# ==========================================================================

def _bojo(x, z):
    """Altura (mm) do pano sobre o vestido: cheio no meio, colado nas costuras, com o papel dobrado a marcar-se por dentro."""
    a, b, e = BOLSA[0] / 2, BOLSA[1] / 2, BOLSA[2]
    u = max(0.0, 1 - abs(x) / a) * a
    v = min(b - z, 999) if z > 0 else b + z
    k = float(B.suave(0, 17, u)) * (float(B.suave(0, 19, b + z)) if z < 0 else 1)
    papel = float(B.suave(43, 37, abs(x - 2))) * float(B.suave(-58, -50, z)) * 1.6
    h = 1.2 + (e - 4.6) * k * (1 + .10 * math.sin(x * .06 + z * .04)) + papel * (v > 0)
    zp = _baixo_da_pala(x)
    return h * (1 - .62 * float(B.suave(zp - 14, zp + 8, z)))      # a pala aperta o saco por baixo dela


def _baixo_da_pala(x):
    return BOLSA[1] / 2 - PALA + 3.5 * (x / 65) ** 2 - 3.0 * math.exp(-(x / 26) ** 2) + 1.2 * math.sin(x * .09 + 1)


def bolsa(versao="cheia", m=None, assenta=None):
    """
    Pano encerado de 130 × 160 × 10, cosido em três lados, pala de 45 com botão de osso e um canto de pergaminho à vista. `encerado` e
    `encerado__pergaminho`. Sem osso: copie os pesos do vestido por baixo. `assenta(x, z)` -> (ponto, normal) em mm leva-a à curva do peito;
    `loc` fica sempre no plano dela, para a pintura não mudar.
    """
    _confere_versao(versao)
    cheia = versao == "cheia"
    K, G = "encerado", "encerado__pergaminho"
    M = B.Malha()
    a, b = BOLSA[0] / 2, BOLSA[1] / 2
    plano = {}

    def P(x, z, h):
        if assenta is None:
            q = (float(x), float(-h), float(z))
        else:
            p, n = assenta(x, z)
            q = tuple(Vector(p) + Vector(n) * h)
        plano[tuple(round(v, 3) for v in q)] = (float(x), float(-h), float(z))
        return q

    def poe(parte, q, zona, grupo, ilha, mat, dens=1.0):
        """q = [(x, z, h)]"""
        M.fixas.add(parte)
        M.loc[parte] = lambda p: plano.get(tuple(round(v, 3) for v in p), tuple(p))
        M.f(parte, [P(*t) for t in q], [(t[0], t[1]) for t in q], zona, grupo, ilha, mat, dens=dens)
    # frente
    X = [-a, -a + 7, -a + 19, -22, 2, 24, a - 19, a - 7, a] if cheia else [-a, 0, a]
    Z_ = [-b, -b + 7, -b + 20, -34, -8, 18, 44, 66] if cheia else [-b, -b + 26, 40]
    borda = lambda x, z: (x + 1.3 * math.sin(z * .055 + (x > 0) * 2) * (abs(x) > a - 1), z + 1.1 * math.sin(x * .07) * (z < -b + 1))                    # noqa: E731
    pt = lambda x, z: (*borda(x, z), _bojo(x, z) if cheia else ((5.0 if z > 39 else 7.5) if abs(x) < 1 and z > -b else 3.0))                                   # noqa: E731
    for i in range(len(Z_) - 1):
        for j in range(len(X) - 1):
            poe("saco", [pt(X[j], Z_[i]), pt(X[j + 1], Z_[i]), pt(X[j + 1], Z_[i + 1]), pt(X[j], Z_[i + 1])], "saco", "saco", "saco", K)
    # parede em volta: a beira do pano, cosida ao vestido
    volta = [(X[0], z) for z in Z_[::-1]] + [(x, Z_[0]) for x in X[1:]] + [(X[-1], z) for z in Z_[1:]]
    for i, (p, q) in enumerate(zip(volta, volta[1:])):
        f0, f1 = pt(*p), pt(*q)
        n0 = [(f0[0], f0[1], -.8), (f1[0], f1[1], -.8), f1, f0]
        L = math.dist(p, q)
        M.fixas.add("saco")
        M.loc["saco"] = lambda p: plano.get(tuple(round(v, 3) for v in p), tuple(p))
        M.f("saco", [P(*t) for t in n0], [(0, 0), (L, 0), (L, 3), (0, 3)], "lado", "lado", f"lado{i // 8}", K, [(t[0], t[1]) for t in n0], dens=.7)
    # pala
    Xp = [-a - 1.5, -a + 12, -28, 0, 28, a - 12, a + 1.5] if cheia else [-a - 1, 0, a + 1]
    T_ = [0, .34, .74, 1.0] if cheia else [0, 1.0]

    def pala(x, t):
        z0 = _baixo_da_pala(x)
        z = b + 1.0 + (z0 - b - 1.0) * t
        u = float(B.suave(0, 16, a + 2 - abs(x)))
        sobe = 3.0 + 5.4 * u * float(B.suave(0, .45, t)) + (1.6 * math.sin(x * .085 + .8) * t if cheia else 0) + 1.4 * float(B.suave(.8, 1, t)) * (abs(x) > 20)
        return (x, z, sobe + 1.8 * (x > 38 and t > .9))      # o canto da mão dela já não assenta
    for i in range(len(T_) - 1):
        for j in range(len(Xp) - 1):
            poe("pala", [pala(Xp[j], T_[i + 1]), pala(Xp[j + 1], T_[i + 1]), pala(Xp[j + 1], T_[i]), pala(Xp[j], T_[i])], "pala", "pala", "pala", K)
    volta = [pala(Xp[0], t) for t in T_] + [pala(x, 1.0) for x in Xp[1:]] + [pala(Xp[-1], t) for t in T_[-2::-1]] + [pala(x, 0) for x in Xp[-2:0:-1]]
    for i in range(len(volta)):
        p, q = volta[i], volta[(i + 1) % len(volta)]
        if not cheia and i >= len(volta) - 3:
            continue
        L = math.dist(p[:2], q[:2])
        n0 = [(p[0], p[1], max(p[2] - 2.2, -.5)), (q[0], q[1], max(q[2] - 2.2, -.5)), q, p]
        M.f("pala", [P(*t) for t in n0], [(0, 0), (L, 0), (L, 2.2), (0, 2.2)], "pala_beira", "palab", f"palab{i // 6}", K, [(t[0], t[1]) for t in n0])
    # canto de pergaminho: sai por baixo da pala, do lado esquerdo dela, com uma dobra
    w, h = CANTO
    cx = -25.0
    zp = _baixo_da_pala(cx)
    c = [(cx - w / 2 - 1, zp + 9), (cx + w / 2 + 2, zp + 9), (cx + w / 2, zp - h * .38), (cx - 3, zp - h), (cx - w / 2, zp - h * .55)]
    al = [6.9, 6.9, 8.6, 9.6, 8.2] if cheia else [6, 6, 8.5, 8.8, 8.5]
    q = [(x, z, k) for (x, z), k in zip(c, al)]
    if cheia:
        meio = (cx - 1, zp - h * .30, 8.4)
        for k in range(5):
            poe("perg", [q[(k + 1) % 5], q[k], meio], "pergaminho", "perg", "perg", G)
        for k in range(1, 4):
            p0, p1 = q[k], q[k + 1]
            n0 = [p0, p1, (p1[0], p1[1], p1[2] - 1.1), (p0[0], p0[1], p0[2] - 1.1)]
            L = math.dist(p0[:2], p1[:2])
            M.f("perg", [P(*t) for t in n0], [(0, 0), (L, 0), (L, 1.1), (0, 1.1)], "pergaminho", "pergb", f"pergb{k}", G, [(t[0], t[1]) for t in n0])
    else:
        poe("perg", q[::-1], "pergaminho", "perg", "perg", G)
    # botão de osso
    r, zb = BOTAO / 2, _baixo_da_pala(0) + 11
    n = 9 if cheia else 5
    hb = pala(0, .75)[2]
    aro = lambda k, z: [(r * k * math.cos(g), zb + r * k * math.sin(g), z) for g in (2 * math.pi * q / n for q in range(n))]           # noqa: E731
    A = [aro(.9, hb - 1.2), aro(1.0, hb + 1.4), aro(.84, hb + 3.0), aro(.55, hb + 2.4)] if cheia else [aro(1, hb - 1), aro(.8, hb + 2.4)]
    for i in range(len(A) - 1):
        for k in range(n):
            j = (k + 1) % n
            t = [A[i][k], A[i][j], A[i + 1][j], A[i + 1][k]]
            M.fixas.add("botao")
            M.loc["botao"] = lambda p: plano.get(tuple(round(v, 3) for v in p), tuple(p))
            e = [1 + .35 * (len(A) - 2 - i), 1 + .35 * max(len(A) - 3 - i, 0)] if i < 1 else [1, 1]
            uv = [((x) * s_, (z - zb) * s_) for (x, z, _), s_ in zip(t, (e[0], e[0], e[1], e[1]))]
            M.f("botao", [P(*p) for p in t], uv, "botao", "botao", "botao", G, [(p[0], p[1]) for p in t])
    M.f("botao", [P(*p) for p in A[-1]], [(p[0], p[1] - zb) for p in A[-1]], "botao", "botao", "botao", G, [(p[0], p[1]) for p in A[-1]])
    return B.montar(M, "bolsa_do_contrato", _mats(m, K, G), ZONAS, ordem=(K, G))


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final): campos em props_base.campos
# ==========================================================================

def _cores():
    return carregar_design(AQUI)["cores_pintadas"]


def _k(grupo):
    return {a: B.lin(b) for a, b in _cores()[grupo].items()}


def _ferro(L, seed=0, marca=11.0, fundo=.8, claro=0.0):
    """Ferro de forja: batidas, casca escura, quina limpa. `claro` 0-1 = limpo pelo uso. (cor, rug, metal, altura)"""
    k, N = _k("ferro"), len(L)
    alt, quina = B.martelado(L, marca, fundo, 11 + seed)[:2]
    n, f = B.ruido(L, 24, 21 + seed, 3), B.ruido(L, 2.2, 22 + seed, 3)
    cor = B.tinta(np.broadcast_to(k["base"], (N, 3)), k["crista"], np.clip(.18 + .40 * quina + .28 * n + .10 * f, 0, 1))
    cor = B.tinta(cor, k["vale"], np.clip(.35 - .55 * alt / max(fundo, .1) - .30 * n, 0, .85))
    cor = B.tinta(cor, k["crista"] * 1.25, .75 * claro)
    rug = .56 + .08 * n + .10 * f - .26 * claro - .06 * quina
    return cor, np.clip(rug, .26, .85), np.full(N, .95, np.float32), alt * (1 - .6 * claro) + .06 * f


def pintor_aguilhada(c):
    L, zona, N, Z = c["loc"], c["zona"], len(c["loc"]), ZONAS
    S = L[:, 2] + ORIGEM_S
    ex, ey = _eixo(S)
    ox, oy = _eixo(ORIGEM_S)
    x, y = L[:, 0] - (ex - ox), L[:, 1] - (ey - oy)          # conta do eixo torto
    a = np.arctan2(y, x)
    cor, rug, met, h = np.zeros((N, 3), np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)
    w = c["mat"] == "zambujeiro"
    P, s, aw = L[w], S[w], a[w]
    k = _k("zambujeiro")
    # distância a cada nó, na pele: o veio desvia-se dele
    desvio, olho, colo = np.zeros(len(P)), np.zeros(len(P)), np.zeros(len(P))
    perto = np.full(len(P), 99.)
    for sn, g, sal in NOS:
        d = np.remainder(aw - math.radians(g) + np.pi, 2 * np.pi) - np.pi
        u, v = d * 24, s - sn
        r = np.hypot(u, v * .72)
        tam = 5.0 + .55 * sal
        desvio += np.sign(u) * np.exp(-np.abs(u) / 13) * np.exp(-(v / 34) ** 2) * (.20 + .020 * sal)
        olho = np.maximum(olho, B.suave(tam, tam - 1.6, r + .9 * B.ruido(P, 4, 31, 2)))
        colo = np.maximum(colo, np.exp(-((r - tam - 4.5) / 4.0) ** 2))
        perto = np.minimum(perto, r / tam)
    # veio torcido: sulcos que dão a volta à vara
    t = aw - desvio * 1.0 + s * .0042                        # uma volta a cada metro e meio
    q = np.stack([np.cos(t) * 23, np.sin(t) * 23, s], 1).astype(np.float32)
    n1 = B.ruido(q, 5.2, 32, 2, (1, 1, 20))
    n2 = B.ruido(q, 1.7, 33, 2, (1, 1, 26))
    sulco = B.suave(.16, .52, n1) * (.6 + .4 * B.ruido(q, 60, 34, 2, (1, 1, 2)))
    crista = B.suave(-.05, -.45, n1)
    larga = B.ruido(P, 120, 35, 3, (1, 1, 2))
    pg = np.zeros(len(P))
    for (p0, p1), f in zip(PEGAS_LISAS, (.85, 1.0)):
        on = 16 * B.ruido(P, 26, 36, 2)
        pg = np.maximum(pg, f * B.suave(p0 - 50, p0 + 30, s + on) * B.suave(p1 + 50, p1 - 30, s + on))
    base = B.tinta(np.broadcast_to(k["base"], (len(P), 3)), k["crista"], np.clip(.10 + .62 * crista + .30 * n2 + .32 * larga, 0, 1))
    base = B.tinta(base, k["vale"], np.clip(.92 * sulco - .25 * n2 - .12 * larga, 0, .95))
    # casca raspada à navalha: fitas claras compridas, e restos de casca escura nos vales e à volta dos nós
    rasp = B.suave(.22, .50, B.ruido(np.stack([np.cos(aw) * 23, np.sin(aw) * 23, s], 1).astype(np.float32), 8.5, 37, 2, (1, 1, 7)))
    base = B.tinta(base, k["crista"] * 1.12, .42 * rasp * (1 - sulco) * (1 - pg))
    casca = B.suave(.30, .48, B.ruido(P, 10, 38, 3, (1, 1, 2.2)) + .22 * colo) * (1 - pg) * (1 - rasp)
    base = B.tinta(base, k["vale"] * .55, .82 * casca)
    # pega: sebo e lustro, a crista a brilhar
    base = B.tinta(base, k["pega"] * (1 + .22 * crista - .28 * sulco)[:, None], .80 * pg)
    # nós: colo escuro, corte com o olho claro e anéis
    base = B.tinta(base, k["vale"] * .80, .66 * np.clip(colo, 0, 1) * (1 - .35 * pg))
    anel = .5 + .5 * np.cos(np.clip(perto, 0, 1.2) * 13 + 2.0 * B.ruido(P, 5, 39, 2))
    corte = B.tinta(np.broadcast_to(k["crista"] * 1.18, (len(P), 3)), k["base"] * .8, .55 * anel)
    corte = B.tinta(corte, k["vale"] * .45, B.suave(.34, .18, perto))                                       # o cerne podre no meio
    fenda = B.suave(.10, .03, np.abs(np.sin(3 * aw + s * .35 + 2 * B.ruido(P, 6, 40, 1))) * np.clip(perto, .2, 1)) * (perto > .2)
    corte = B.tinta(corte, k["vale"] * .4, .6 * fenda)
    base = B.tinta(base, corte, .95 * olho)
    # terra a subir do ferro, sebo no alvado
    terra = B.suave(330, 150, s) * B.suave(-.25, .35, B.ruido(P, 15, 41, 3))
    base = B.tinta(base, B.lin(_cores()["ferro"]["terra"]) * .85, .45 * terra)
    base = base * (1 - .40 * np.maximum(B.suave(166, 151, s), B.suave(1742, 1757, s)))[:, None]
    cor[w] = base
    rug[w] = np.clip(.60 + .10 * sulco + .06 * n2 + .14 * casca - .24 * pg * (1 - .5 * sulco) + .15 * terra + .06 * olho - .06 * rasp, .34, .95)
    h[w] = (-1.05 * sulco + .35 * crista + .14 * n2) * (1 - .55 * pg) + .45 * casca - .35 * rasp - (.35 * anel + .8 * B.suave(.34, .18, perto)) * olho
    w = ~w
    if w.any():
        P, s, z = L[w], S[w], zona[w]
        yy = y[w]
        fio = B.suave(24, 3, s - (9.0 * (yy / 46) ** 2 + 4.5 * (yy / 46)) + 6 * B.ruido(P, 9, 42, 2)) * (s < 60)
        claro = np.maximum(np.maximum(.95 * fio, .8 * B.suave(1836, 1849, s)), np.maximum(.30 * (z == Z["bico"]), .3 * (z == Z["cravo"])))
        co, ru, me, hh = _ferro(P, 0, 12, .7, claro.astype(np.float32))
        kf = _k("ferro")
        beira = np.exp(-((s - 143.6) / 1.5) ** 2) + np.exp(-((s - 1772) / 1.5) ** 2)
        co = co * (1 - .55 * np.clip(beira, 0, 1))[:, None]
        em = np.exp(-((np.remainder(a[w] - 2.6 + np.pi, 2 * np.pi) - np.pi) * 27 / 1.2) ** 2) * (z == Z["alvado"])        # a costura do alvado
        co = B.tinta(co, kf["vale"] * .5, .85 * em)
        afiado = B.suave(9, 2, s - (9.0 * (yy / 46) ** 2 + 4.5 * (yy / 46)) + 3 * B.ruido(P, 7, 49, 2)) * (s < 60)
        co = B.tinta(co, kf["crista"] * 2.6, .9 * afiado)     # o fio que a terra lima todos os dias
        ru, me = ru + (.46 - ru) * afiado, me * (1 - .35 * afiado)            # riscado, não espelhado: tem de clarear em qualquer luz
        # terra seca: um terço da pazinha, presa em cima e nos cantos; sem metal
        te = B.suave(-.02, .16, B.ruido(P, 21, 43, 3) + .55 * B.suave(38, 95, s) - .30 + .16 * (np.abs(yy) > 30)) * (s < 112) * (s > 8)
        te = te * (1 - .85 * fio)
        torto = np.stack([B.ruido(P, 7, 60 + q, 3) for q in range(3)], 1) * 4.5
        r1, r2, _ = T.voronoi3((P + torto).astype(np.float64), 13.0, 44)
        racha = B.suave(.075, .01, r2 - r1) * B.suave(.0, .5, B.ruido(P, 18, 45, 2))
        tc = kf["terra"] * (1 + .16 * B.ruido(P, 6, 46, 3) - .10 * B.ruido(P, 1.6, 47, 2))[:, None]
        co = B.tinta(co, B.tinta(tc, kf["terra"] * .45, .7 * racha), .93 * te)
        cor[w], rug[w], met[w] = co, ru * (1 - te) + .95 * te, me * (1 - te)
        h[w] = hh * (1 - te) + te * (.9 - .5 * racha + .15 * B.ruido(P, 3, 48, 2)) - .5 * beira - .6 * em
    return np.clip(cor, 0, 1), np.clip(rug, .26, .97).astype(np.float32), met, h.astype(np.float32)


def pintor_bolsa(c):
    L, zona, N, Z = c["loc"], c["zona"], len(c["loc"]), ZONAS
    k = _k("encerado")
    x, z = L[:, 0], L[:, 2]
    a, b = BOLSA[0] / 2, BOLSA[1] / 2
    V = np.stack([x, 0 * x + np.where(zona == Z["pala"], 300, 0), z], 1).astype(np.float32)
    f = float(B.suave(.62, .30, c["texel"] / 1.5))
    tr = np.sin(x * 2 * np.pi / 1.5) * np.sin(z * 2 * np.pi / 1.5) * f
    fio = .5 * B.ruido(V, 1.6, 51, 2, (12, 1, 1)) + .5 * B.ruido(V, 1.6, 52, 2, (1, 1, 12))
    n = B.ruido(V, 34, 53, 3)
    cor = B.tinta(np.broadcast_to(k["base"], (N, 3)), k["crista"], np.clip(.10 + .15 * tr + .24 * fio + .30 * n, 0, 1))
    cor = B.tinta(cor, k["vale"], np.clip(.20 - .22 * tr - .30 * n, 0, .8))
    pala = (zona == Z["pala"]) | (zona == Z["pala_beira"])
    zp = BOLSA[1] / 2 - PALA + 3.5 * (x / 65) ** 2 - 3.0 * np.exp(-(x / 26) ** 2) + 1.2 * np.sin(x * .09 + 1)
    # onde o papel dobrado por dentro marca o pano: moldura esfregada
    px, pz = np.abs(x - 2) - 40, -z - 54
    papel = np.exp(-(np.maximum(px, pz) / 2.6) ** 2) * ((px < 3) & (pz < 3)) * ~pala
    cor = B.tinta(cor, k["crista"] * 1.10, .50 * papel * (.6 + .4 * fio))
    # cera rachada: linhas claras onde dobra, na viração da pala, nos cantos e em leque a partir do botão
    dob = np.where(pala, np.maximum(np.exp(-((z - b + 5) / 5) ** 2), .8 * B.suave(30, 6, np.hypot(x, (z - zp - 11)))), .75 * papel + .6 * np.exp(-((z + 6 + .22 * x) / 5) ** 2) + .5 * np.exp(-((z + 34 - .30 * x) / 4) ** 2))
    d1, d2, _ = T.voronoi3((V + 1.8 * np.stack([B.ruido(V, 7, 54 + q, 2) for q in range(3)], 1) * np.float32([1, 0, 1])).astype(np.float64) * np.array([1, 0, .62]), 6.0, 55)
    racha = B.suave(.10, .03, d2 - d1) * np.clip(dob * 1.3 + .10 * B.suave(.1, .5, n), 0, 1)
    cor = B.tinta(cor, k["crista"] * 1.35, .72 * racha)
    vinco = np.exp(-((z + 6 + .22 * x + 1.5 * np.sin(x * .1)) / 1.6) ** 2) * ~pala + .7 * np.exp(-((z + 34 - .30 * x) / 1.4) ** 2) * ~pala
    cor = B.tinta(cor, k["vale"] * .7, .55 * vinco)
    # o canto que a mão procura: cera gasta, pano à vista
    mao = B.suave(30, 6, np.hypot(x - 52, z - zp - 3) + 7 * B.ruido(V, 11, 56, 3)) * pala + .6 * B.suave(26, 6, np.hypot(x - 58, z + 72) + 7 * B.ruido(V, 11, 57, 3)) * ~pala
    cor = B.tinta(cor, k["crista"] * 1.45 * (1 + .5 * fio + .25 * tr)[:, None], .72 * mao)
    # beira e pesponto claro de 6
    borda = np.where(pala, np.minimum(np.minimum(a + 1.5 - np.abs(x), 99), z - zp), np.minimum(a - np.abs(x), z + b))
    ao = np.where(np.where(pala, z - zp, z + b) < a - np.abs(x), x, z)
    qn = B.suave(2.2, .3, borda + .8 * B.ruido(V, 4, 58, 2))
    cor = B.tinta(cor, k["crista"] * 1.2, .55 * qn)
    vir = np.exp(-((borda - 8.6) / .9) ** 2)
    cor = B.tinta(cor, k["vale"] * .6, .55 * vir)
    cel = np.remainder(ao, 6.0) - 3.0
    enc = (zona == Z["saco"]) | (zona == Z["pala"])
    pt = B.suave(1.05, .55, np.abs(borda - 5.0 - .3 * np.sin(ao / 9))) * B.suave(2.2, 1.7, np.abs(cel)) * enc
    furo = np.exp(-(((np.abs(cel) - 2.7) / .55) ** 2 + ((borda - 5.0) / .8) ** 2)) * enc
    cor = B.tinta(cor, k["vale"] * .5, .7 * furo)
    cor = B.tinta(cor, k["pergaminho"] * (.86 + .12 * fio)[:, None], .92 * pt)
    sombra = ~pala * (zona == Z["saco"]) * B.suave(-9, 1, z - zp)
    cor = cor * (1 - .45 * sombra)[:, None]
    if not (zona == Z["pala_beira"]).any():
        cor = B.tinta(cor, k["vale"] * .5, .7 * np.exp(-((z - zp) / 1.2) ** 2))
    rug = .30 + .06 * n + .03 * fio - .07 * np.clip(dob, 0, 1) * (1 - racha) + .36 * mao + .22 * racha + .4 * pt
    h = (.045 + .10 * mao) * tr + (.04 + .06 * mao) * fio + .16 * n - .30 * racha - .55 * vinco + .35 * papel + .40 * B.suave(9.2, 8.0, borda) * enc - .35 * vir + .28 * pt - .35 * furo
    # osso e pergaminho
    g = c["mat"] == "encerado__pergaminho"
    if g.any():
        m1, m2 = B.ruido(V, 7, 59, 3), B.ruido(V, 1.4, 60, 2)
        pe = B.tinta(np.broadcast_to(k["pergaminho"], (N, 3)), k["pergaminho_crista"], np.clip(.35 + .5 * m1 + .2 * m2, 0, 1))
        pe = B.tinta(pe, k["pergaminho_vale"], np.clip(.12 - .5 * m1 + .25 * B.suave(.3, .6, m2), 0, .6))
        cx, zq = -25.0, zp
        baixo = zq - 14
        orla = B.suave(4.5, .3, np.minimum(z - baixo - .30 * np.abs(x - cx + 3), 13 - np.abs(x - cx)) + 1.0 * m1)
        pe = B.tinta(pe, k["pergaminho_vale"] * .62, .62 * orla)                                            # borda escura de cinquenta anos
        dobra = np.exp(-((x - cx - 2 + .35 * (z - zq)) / .8) ** 2)
        pe = B.tinta(pe, k["pergaminho_vale"] * .8, .55 * dobra)
        pe = pe * (1 - .5 * B.suave(-4, 2, z - zq))[:, None]
        bt = zona == Z["botao"]
        zb = BOLSA[1] / 2 - PALA - 3.0 + 1.2 * math.sin(1) + 11
        r = np.hypot(x, z - zb)
        os = B.tinta(np.broadcast_to(k["pergaminho"] * 1.02, (N, 3)), k["pergaminho_crista"], np.clip(.4 + .4 * m1, 0, 1))
        os = B.tinta(os, k["pergaminho_vale"] * .7, np.clip(.75 * np.exp(-((r - 5.2) / .9) ** 2) + .55 * B.suave(6.8, 8.2, r) + .3 * B.suave(.3, .6, m2), 0, .9))
        fu = B.suave(1.35, .85, np.hypot(np.abs(x) - 2.1, z - zb))
        li = B.suave(.8, .4, np.abs(z - zb)) * (np.abs(x) < 2.2)
        os = B.tinta(B.tinta(os, k["vale"] * .4, .95 * fu), k["pergaminho_vale"], .9 * li)
        cor = np.where(g[:, None], np.where(bt[:, None], os, pe), cor)
        rug = np.where(g, np.where(bt, .42, .60), rug)
        h = np.where(g, np.where(bt, -.5 * np.exp(-((r - 5.2) / .9) ** 2) - .6 * fu + .2 * li, .12 * m1 - .35 * dobra), h)
    return np.clip(cor, 0, 1), np.clip(rug, .22, .95).astype(np.float32), np.zeros(N, np.float32), h.astype(np.float32)


# ==========================================================================
# Avulsos e folha
# ==========================================================================
#        nome: (função, pintor, lado da textura, osso)
PROPS = {"aguilhada": (aguilhada, pintor_aguilhada, 2048, "sec_arma"), "bolsa": (bolsa, pintor_bolsa, 1024, None)}


def peito(x, z, r=210.0):
    """Curva de peito de exemplo (cilindro de raio `r`), para a folha."""
    g = x / r
    return (r * math.sin(g), r - r * math.cos(g), z), (math.sin(g), -math.cos(g), 0.0)


def pintado(nome, versao="cheia", n=None, curva=0):
    """Prop com a pintura provisória. `curva` = 1 dobra a bolsa num peito de exemplo."""
    f, pintor, lado, _ = PROPS[nome]
    ob = f(versao, assenta=peito) if curva else f(versao)
    B.aplicar_pintura(ob, pintor, n or (lado if versao == "cheia" else lado // 2))
    return ob


def exportar_avulsos():
    from blender_lib import preparar_cena
    for nome in PROPS:
        for v, arq in (("cheia", nome), ("leve", nome + "_leve")):
            preparar_cena()
            o = pintado(nome, v, 1024 if v == "cheia" else 512)
            B.exportar(o, AQUI / "props" / f"{arq}.glb")
            print(f"[senhorinha] {arq}: {o['triangulos']} triângulos, {B.conferir(o)}")


if __name__ == "__main__":
    if "folha" in sys.argv:
        import folha_props
        folha_props.rodar(sys.modules["__main__"], [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    exportar_avulsos()
