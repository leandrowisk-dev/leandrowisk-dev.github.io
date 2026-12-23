"""Props da Guiomar Nunes (setor Props): cutelo de cozinha, tampa de barril e argola com nove chaves. Ver props.md.

    import props
    ob = props.cutelo("cheia")           # ou "leve"
    props.posicionar(ob, arm, "sec_arma")
    props.posicionar(props.tampa(), arm, "sec_tampa")
    props.posicionar(props.chaves(), arm, "sec_chaves", props.matriz_chaves())

CUTELO: origem = eixo do cabo na palma DIREITA (65 mm do fim); +Z para a ponta; -Y = fio; ±X = chapas.
TAMPA: origem = eixo da pega na palma ESQUERDA; +Z ao longo da pega; -Y = face de fora, a 77 da palma.
CHAVES: origem = alto da argola, no passador (pivô de `sec_chaves`); pendem em -Z; -Y = para fora da saia.

No código, `s` = mm a partir do fim do cabo do cutelo.
Rodar `python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png.
"""
import math
import pathlib
import sys

import bpy  # noqa: F401  (carrega o mathutils)
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
import props_base as B                                                       # noqa: E402
from blender_lib import carregar_design, material                            # noqa: E402

# ==========================================================================
# Medidas do design (mm)
# ==========================================================================
ORIGEM_S = 65.0                              # cutelo: s da palma direita
COSTAS_Y, FIO_Y, BARRIGA, FIO_CLARO = 20.0, -65.0, 5.0, 9.0
FURO = (320.0, 2.5, 6.0)                     # s, y, raio
REBITES = (24.0, 65.0, 106.0)

RAIO, PLANO, FACE, DENTRO = 240.0, 200.0, -77.0, -52.0
TABUAS = (88.0, 112.0, 104.0, 78.0, 92.0)    # de -X para +X; frestas de 1,5
FRESTA = 1.5
TROCADA = 3                                  # a mais clara
TRAVESSA_Z, PEGA_R = 100.0, 14.0
BATOQUE = (14.0, 179.4, 15.0)                # x, z, raio: a 60 da borda
#         x, z do meio, ângulo com X, comprimento
TALHOS = ((-86.0, 128.0, 38.0, 92.0), (44.0, 62.0, 24.0, 78.0), (-128.0, 22.0, 52.0, 64.0))
MOSSAS_BORDA = ((56.0, 5.0), (121.0, 7.0), (201.0, 3.5), (318.0, 4.0))       # graus, fundo

ARO_R, ARO_FIO = 42.0, 3.0                   # argola Ø 90 por fora, vergalhão de 6
#       L, modelo, tamanho, cortes, graus na argola, inclinação, fio atado, entra na leve
# e, por chave, (graus em volta da haste, quanto sobe na argola): achados por busca, sem uma chave cruzar outra
GIRO = ((-29.2, 7), (-42.8, 3.2), (-34, 2.8), (-32.2, 2.6), (-34, 1.4), (-50.3, 1.2), (-36.6, 5.3), (-46.7, 2.7), (-27, 7))
CHAVES = ((80, "losango", 1, 1, -47.9, 17.5, 0, 0),
          (110, "redondo", 2, 2, -36.4, 18.6, 1, 1),
          (135, "rim", 3, 2, -25.1, 6.6, 0, 0),
          (92, "redondo", 1, 1, -14.2, 2.9, 2, 1),
          (150, "losango", 3, 2, 0.3, -2.1, 0, 1),
          (100, "rim", 2, 1, 12.3, -3.6, 3, 0),
          (120, "redondo", 3, 3, 26.1, -13, 0, 1),
          (62, "rim", 1, 1, 35.9, -18, 4, 0),
          (70, "losango", 2, 2, 47.5, -19.9, 0, 1))

ZONAS = {"cabo": 0, "cabo_ponta": 1, "espiga": 2, "rebite": 3, "lamina": 4, "bisel": 5, "fio": 6, "costas": 7, "furo": 8,
         "face": 10, "chanfro": 11, "borda": 12, "fresta": 13, "dentro": 14, "chanfro_dentro": 15, "travessa": 16, "travessa_ponta": 17, "pega": 18,
         "pega_ponta": 19, "cavilha": 20, "rolha": 21, "rolha_topo": 22,
         "argola": 30, "olhal": 31, "haste": 32, "palhetao": 33, "fio_atado": 34}
SUPERFICIES = {"ferro": ("#6F7074", 0.46, 0.92), "ferro__fio": ("#C2C4C7", 0.18, 1.0), "madeira__cabo": ("#6E4B30", 0.50, 0.0),
               "madeira": ("#9C6B3F", 0.80, 0.0), "madeira__dentro": ("#7E5531", 0.84, 0.0),
               "ferro__chave": ("#5C5C5F", 0.52, 0.90), "linho": ("#BFB296", 0.91, 0.0)}


def _mats(m, *chaves):
    m = m or {}
    return {k: m.get(k) or material(k, *SUPERFICIES[k]) for k in chaves}


def _confere_versao(v):
    if v not in ("cheia", "leve"):
        raise ValueError(f"versao = {v!r}: use 'cheia' ou 'leve'")


# ==========================================================================
# Pose
# ==========================================================================

def ponto(s, y=0.0, x=0.0):
    """Cutelo: (s, y, x) -> mm no referencial do prop."""
    return (x, y, s - ORIGEM_S)


PEGAS_LOCAL = {"cutelo": (0, 0, 0), "tampa": (0, 0, 0)}                      # as duas palmas são a origem


def _base(z, menos_y, onde_mm):
    z = Vector(z).normalized()
    y = -Vector(menos_y)
    y = (y - y.dot(z) * z).normalized()
    mt = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    mt.translation = Vector(onde_mm) / 1000
    return mt


def matriz_cutelo_na_pose(palma_mm=(-265, -235, 935), direcao=(.25, -.90, .36), plano=30.0):
    """Cutelo -> mundo; `plano` = graus da chapa com o chão, com o fio para baixo e para fora (-X)."""
    d = Vector(direcao).normalized()
    lado = d.cross(Vector((0, 0, 1))).normalized()
    cima = lado.cross(d)
    melhor = min((abs(abs((d.cross(f)).z) - math.cos(math.radians(plano))), tuple(f)) for f in
                 (lado * math.cos(a) + cima * math.sin(a) for a in (math.radians(g / 4) for g in range(1440))) if f.z < 0 and f.x < 0)
    return _base(d, melhor[1], palma_mm)


def matriz_tampa_na_pose(palma_mm=(215, -300, 955), normal=(.5, -.76, .42), alto=(-55, 84, 218)):
    """Tampa -> mundo: face de fora para `normal`, pega ao longo de `alto` (do centro para a borda de cima)."""
    n, z = Vector(normal).normalized(), Vector(alto)
    return _base(z - z.dot(n) * n, n, palma_mm)


def matriz_chaves(pivo_mm=(-50, -225, 975), para_fora=0.0):
    """Molho -> mundo, a prumo no cinto."""
    return Matrix.Translation(Vector(pivo_mm) / 1000) @ Matrix.Rotation(math.radians(para_fora), 4, "Z")


def posicionar(ob, arm, osso, mt=None):
    """Prende 100% no osso, no descanso: cutelo `sec_arma`, tampa `sec_tampa`, chaves `sec_chaves` (passe `mt`)."""
    return B.prender_no_osso(ob, arm, osso, mt)


# ==========================================================================
# Cutelo
# ==========================================================================

def fio_y(s):
    """Linha do fio: barriga de 5 e a borda ondulada de 40 anos de pedra de afiar."""
    t = np.clip((np.asarray(s, float) - 140) / 200, 0, 1)
    return FIO_Y - BARRIGA * 4 * t * (1 - t) + .55 * np.sin(s * .115) + .35 * np.sin(s * .271 + 1)


def _meia_esp(s, y):
    """Meia espessura da chapa: 4,5 nas costas, 2,6 onde começa o fio, um pouco mais fina no nariz."""
    return B.interp(y, [-60, 20], [1.3, 2.25]) * (1 - .14 * (s - 140) / 200 if s > 140 else 1)


def _contorno(cheia):
    """[(s, y, é fio)], do pescoço em cima, pelas costas e nariz, ao fio, e de volta por baixo."""
    if cheia:
        cima = [(125, 13.5), (134, 14.5), (138.5, 17.2), (144, 19.6), (172, 20.3), (206, 19.5), (246, 20.1), (290, 19.7), (330, 19.0), (335.4, 17.4), (338.8, 13.8), (340, 9)]
        nariz = [(339.6, -22), (340.2, -56.4)]
        fio = [(338.6, float(fio_y(338)))] + [(s, float(fio_y(s))) for s in (326, 309, 290, 271, 252, 233, 214, 195, 176, 158, 142)]
        volta = [(140.2, -55.6), (140.6, -28), (139.2, -17.5), (134.6, -13.6), (125, -13)]
    else:
        cima = [(125, 13.5), (141, 19.6), (331, 19.4), (340, 9)]
        nariz = [(340.2, -56.4)]
        fio = [(338.6, float(fio_y(338))), (276, float(fio_y(276))), (205, float(fio_y(205))), (142, float(fio_y(142)))]
        volta = [(140.2, -55.6), (139.6, -15), (125, -13)]
    return [(*p, False) for p in cima + nariz] + [(*p, True) for p in fio] + [(*p, False) for p in volta]


def cutelo(versao="cheia", m=None):
    """O cutelo quadrado de cozinha: uma malha com `ferro`, `ferro__fio` e `madeira__cabo`. `rel` da chapa = (s, mm até o fio)."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    F, FF, W = "ferro", "ferro__fio", "madeira__cabo"
    M = B.Malha()
    C = _contorno(cheia)
    n = len(C)
    D = []                                                   # contorno de dentro: chanfro de 0,9; no fio, 9
    for i, (s, y, f) in enumerate(C):
        if f:
            D.append((min(max(s, 141.1), 339.3), max(y + FIO_CLARO, -56.4 if s > 338 or s < 143 else -99)))
            continue
        a, b = Vector(C[max(i - 1, 0)][:2]), Vector(C[min(i + 1, n - 1)][:2])
        t = (b - a).normalized()
        q = Vector((s, y)) + Vector((t.y, -t.x)) * .9
        D.append((q.x, q.y))
    ini, fim = [i for i in range(n) if C[i][2]][0], [i for i in range(n) if C[i][2]][-1]
    D[ini - 1], D[fim + 1] = D[ini], D[fim]                  # o fio morre no nariz e no talão
    perto = lambda s, y: [(s, y - float(fio_y(s)))]                          # noqa: E731
    furo = [(FURO[0] + FURO[2] * math.cos(a), FURO[1] + FURO[2] * math.sin(a)) for a in (2 * math.pi * (k + .5) / 8 for k in range(8))] if cheia else []
    idx = [i for i in range(n) if i not in (ini - 1, fim + 1)]
    pts = [D[i] for i in idx] + furo
    nb, nf = len(idx), len(furo)
    arestas = [(i, (i + 1) % nb) for i in range(nb)] + [(nb + i, nb + (i + 1) % nf) for i in range(nf)]
    V, _, T, *_ = delaunay_2d_cdt([Vector(p) for p in pts], arestas, [], 1, 1e-4)
    for x_ in (1, -1):
        ilha = "da" if x_ > 0 else "db"
        P3 = lambda s, y, e: ponto(s, y, x_ * e)                             # noqa: E731,B023
        uv = lambda s, y: (x_ * y, s)                                        # noqa: E731,B023
        for t in T:
            if cheia and all((V[k] - Vector(FURO[:2])).length < FURO[2] + .05 for k in t):
                continue
            q = [tuple(V[k]) for k in t]
            M.f("lamina", [P3(s, y, _meia_esp(s, y)) for s, y in q], [uv(*p) for p in q], "lamina", "chapa", ilha, F, [perto(*p)[0] for p in q])
        for i in range(n - 1):
            k = i + 1
            f = C[i][2] or C[k][2]
            e = lambda j: .5 if C[j][2] and cheia else 0 if C[j][2] else _meia_esp(*C[j][:2]) - .6       # noqa: E731
            q = [(*C[i][:2], e(i)), (*C[k][:2], e(k)), (*D[k], _meia_esp(*D[k])), (*D[i], _meia_esp(*D[i]))]
            if not cheia and not f:                          # na leve a chapa vai direto à beirada
                q[2], q[3] = (*D[k], _meia_esp(*D[k])), (*D[i], _meia_esp(*D[i]))
            M.f("lamina", [P3(*p) for p in q], [uv(*p[:2]) for p in q], "bisel" if f else "lamina", "bisel" if f else "quina" if cheia else "chapa", ilha,
                FF if f else F, [perto(*p[:2])[0] for p in q])
    ac = B.acumulado([p[:2] + (0,) for p in C])
    for i in range(n - 1):
        k = i + 1
        f = C[i][2] and C[k][2]
        e = lambda j: .5 if C[j][2] and cheia else 0 if C[j][2] else _meia_esp(*C[j][:2]) - .6           # noqa: E731
        q = [(*C[i][:2], e(i)), (*C[k][:2], e(k)), (*C[k][:2], -e(k)), (*C[i][:2], -e(i))]
        M.f("lamina", [ponto(*p) for p in q], [(p[2], ac[j]) for p, j in zip(q, (i, k, k, i))], "fio" if f else "costas",
            "gume" if f else "costas", "gume" if f else "beira", FF if f else F, [perto(*p[:2])[0] for p in q])
    for i in range(nf):
        a, b = furo[i], furo[(i + 1) % nf]
        q = [(*a, _meia_esp(*a)), (*b, _meia_esp(*b)), (*b, -_meia_esp(*b)), (*a, -_meia_esp(*a))]
        M.f("lamina", [ponto(*p) for p in q], [(p[2], 4.6 * (i + (h in (1, 2)))) for h, p in enumerate(q)], "furo", "furo", "furo", F)

    # cabo: duas talas com a espiga de ferro à vista entre elas
    #         s, meia altura, meia largura, desvio em y
    N = [(0, 15.4, 9.6, -.8), (3.5, 17.6, 12.0, -.8), (16, 17.8, 12.3, -.6), (42, 15.6, 11.8, 0), (74, 16.0, 12.2, .3), (106, 15.8, 11.9, 0), (125, 15.2, 11.2, 0), (130, 13.6, 9.2, 0)] if cheia else \
        [(0, 15.8, 10.4, -.8), (10, 17.8, 12.2, -.6), (44, 15.6, 11.8, 0), (124, 15.2, 11.4, 0), (130, 13.6, 9.2, 0)]
    R = []
    for i, (s, h, w, d) in enumerate(N):
        if cheia:
            q = [(2.3, h), (w * .74, h * .92), (w, h * .48), (w * 1.02, -h * .42), (w * .74, -h * .92), (2.3, -h)]
            q = q + [(-x, y) for x, y in reversed(q)]
            q = [(x * (1 + .025 * math.sin(j * 2.1 + i * 1.3)), y) for j, (x, y) in enumerate(q)]
        else:
            q = [(w * .55, h), (w, h * .4), (w, -h * .4), (w * .55, -h), (-w * .55, -h), (-w, -h * .4), (-w, h * .4), (-w * .55, h)]
        R.append([ponto(s, y + d, x) for x, y in q])
    esp = lambda j: cheia and (j + 8) % 12 in (5, 11)                                   # noqa: E731
    B.loft(M, "cabo", R, lambda i, j: "espiga" if esp(j) else "cabo", "cabo", "cabo", lambda i, j: F if esp(j) else W, comp=[q[0] for q in N], de=8 if cheia else 5)
    B.tampa(M, "cabo", R[0], "cabo_ponta", "fim", "fim", W, (1, 0, 0), (0, 1, 0))
    B.tampa(M, "cabo", R[-1], "cabo_ponta", "frente", "frente", W, (1, 0, 0), (0, 1, 0))
    if cheia:
        for i, s in enumerate(REBITES):
            for x_ in (1, -1):
                y0 = .8 * math.sin(i * 2.4 + x_)
                x0 = B.interp(s, [q[0] for q in N], [q[2] for q in N])
                A = [[ponto(s + r * math.cos(a), y0 + r * math.sin(a), x_ * x) for a in (2 * math.pi * k / 6 for k in range(6))] for x, r in ((x0 - 1.2, 3.5), (x0 + .7, 2.7))]
                B.loft(M, f"reb{i}{x_}", A, "rebite", "rebite", f"reb{i}{x_}", F)
                B.tampa(M, f"reb{i}{x_}", A[-1], "rebite", "rebite", f"rebt{i}{x_}", F, (0, 1, 0), (0, 0, 1))
    return B.montar(M, "cutelo", _mats(m, F, FF, W), ZONAS, forte=("lamina",), ordem=(F, FF, W))


# ==========================================================================
# Tampa de barril
# ==========================================================================

def tabuas():
    """[(x inicial, x final)] das cinco tábuas, com a fresta já descontada."""
    out, x = [], -RAIO
    for w in TABUAS:
        out.append((x, x + w))
        x += w + FRESTA
    return out


#          recuo em y, empeno de borda a borda, sobra no comprimento
_TORTO = ((.5, .7, -1.0), (-.6, -.5, .8), (.3, .4, -.4), (-.9, .6, 1.6), (.6, -.8, -1.4))


def _raio_da_borda(g):
    r = RAIO
    for a, f in MOSSAS_BORDA:
        d = (g - a + 180) % 360 - 180
        r -= f * max(1 - abs(d) / 3.0, 0)
    return r


def _arco(xa, xb, r, cima, n, extra=()):
    """Ângulos (graus) do arco de raio r entre x = xb e x = xa, por cima ou por baixo, no sentido anti-horário."""
    a = math.degrees(math.acos(max(min(xb / r, 1), -1)))
    b = math.degrees(math.acos(max(min(xa / r, 1), -1)))
    return (a, b) if cima else (360 - b, 360 - a)


def _tabua(M, i, xa, xb, cheia, nseg):
    """Uma tábua: face, chanfro, borda, chanfro de dentro, face de dentro e as beiradas das frestas."""
    F, D = "madeira", "madeira__dentro"
    off, emp, sobra = _TORTO[i] if cheia else (0, 0, 0)
    xc, w = (xa + xb) / 2, max(xb - xa, 1)
    dy = lambda x: off + emp * (x - xc) / w                                  # noqa: E731
    ponta_e, ponta_d = xa <= -RAIO + .1, xb >= RAIO - .1
    if ponta_e and ponta_d:
        arcos = [((0, 360), (0, 360), nseg)]
    elif ponta_e:
        lim = [math.degrees(math.acos(xb / r)) for r in (RAIO, PLANO)]
        arcos = [((lim[0], 360 - lim[0]), (lim[1], 360 - lim[1]), nseg)]
    elif ponta_d:
        lim = [math.degrees(math.acos(xa / r)) for r in (RAIO, PLANO)]
        arcos = [((-lim[0], lim[0]), (-lim[1], lim[1]), nseg)]
    else:
        arcos = [(_arco(xa, xb, RAIO, c, 0), _arco(xa, xb, PLANO, c, 0), 4 if w > 90 else 3) for c in (True, False)]
    pares = []                                               # [(fora (x, z), dentro (x, z))], em volta da tábua
    corr = []
    for (ea, eb), (pa, pb), n in arcos:
        ts = [k / n for k in range(n + 1)]
        if cheia:                                            # um vértice cai no fundo de cada mossa, e dois ao lado
            for a, _ in MOSSAS_BORDA:
                for h in (-360, 0):
                    g = a + h
                    if ea + 4 < g < eb - 4:
                        t0 = (g - ea) / (eb - ea)
                        dt = 3.0 / (eb - ea)
                        ts = [t for t in ts if abs(t - t0) > 1.4 * dt or t in (0, 1)] + [t0 - dt, t0, t0 + dt]
        ts = sorted(ts)
        L = []
        for t in ts:
            g, q = ea + (eb - ea) * t, pa + (pb - pa) * t
            r = (_raio_da_borda(g) + (sobra if 0 < t < 1 or not (ponta_e or ponta_d) else 0)) if cheia else RAIO
            fo = (r * math.cos(math.radians(g)), r * math.sin(math.radians(g)))
            if t in (0, 1) and not (ponta_e and ponta_d):    # nas frestas, o x é o da beirada da tábua
                fo = (xa if abs(fo[0] - xa) < abs(fo[0] - xb) else xb, fo[1])
            L.append((fo, (PLANO * math.cos(math.radians(q)), PLANO * math.sin(math.radians(q)))))
        if ponta_e and ponta_d:
            L.pop()
        corr.append((len(pares), len(L)))
        pares += L
    volta = ponta_e and ponta_d
    ym = (FACE + DENTRO) / 2
    pt = lambda p, y: (p[0], y + dy(p[0]), p[1])                             # noqa: E731
    lados = ((FACE, ym - 4, "face", "chanfro", F, 1, 1.0), (DENTRO, ym + 4, "dentro", "chanfro_dentro", D, -1, .78))
    for yf, yb, zf, zc, K, sg, dens in lados:
        ilha = f"t{i}{zf}"
        uv = lambda p: (sg * p[0], p[1])                                     # noqa: E731,B023
        plano = [q for _, q in pares]
        M.f("tab%d" % i, [pt(p, yf) for p in plano], [uv(p) for p in plano], zf, zf, ilha, K, dens=dens)
        for a0, n in corr:
            for k in range(n if volta else n - 1):
                (o1, i1), (o2, i2) = pares[a0 + k], pares[a0 + (k + 1) % n]
                M.f("tab%d" % i, [pt(i1, yf), pt(o1, yb), pt(o2, yb), pt(i2, yf)], [uv(p) for p in (i1, o1, o2, i2)], zc, zc, ilha, K, dens=dens)
        if cheia:                                            # beirada chanfrada da fresta: desce 7 e entra por baixo da vizinha
            for borda, sx, tem in ((xb, 1, not ponta_d), (xa, -1, not ponta_e)):
                if not tem:
                    continue
                seq = [p for p in pares if abs(p[0][0] - borda) < .02 and abs(p[1][0] - borda) < .02]
                seq = sorted(seq, key=lambda p: -p[0][1])
                a, b = seq[0], seq[-1]
                fx = [(a[0], yb, 3.4), (a[1], yf, 7.0), (b[1], yf, 7.0), (b[0], yb, 3.4)]
                for (p, y1, f1), (q, y2, f2) in zip(fx, fx[1:]):
                    s_ = 1 if yf == FACE else -1
                    M.f("tab%d" % i, [pt(p, y1), pt(q, y2), (q[0] + sx * 1.3, y2 + s_ * f2 + dy(q[0]), q[1]), (p[0] + sx * 1.3, y1 + s_ * f1 + dy(p[0]), p[1])],
                        [uv(p), uv(q), uv((q[0] + sx * f2, q[1])), uv((p[0] + sx * f1, p[1]))], "fresta", f"fr{sx}{zf}", ilha, K, dens=dens)
    for h, (a0, n) in enumerate(corr):
        ac = 0
        for k in range(n if volta else n - 1):
            o1, o2 = pares[a0 + k][0], pares[a0 + (k + 1) % n][0]
            d = math.dist(o1, o2)
            M.f("tab%d" % i, [pt(o1, ym - 4), pt(o1, ym + 4), pt(o2, ym + 4), pt(o2, ym - 4)], [(ac, -4), (ac, 4), (ac + d, 4), (ac + d, -4)], "borda", "borda",
                f"b{i}{h}{k // 6}", F)
            ac += d


def _travessa(M, z0, cheia):
    """Travessa de 380 × 36 × 48, ajustada ao chanfro nas pontas; o lado colado à tábua não tem face."""
    D = "madeira__dentro"
    nome = "tr" + ("c" if z0 > 0 else "b")
    X = [-190, -177, -161, -48, 62, 161, 177, 190] if cheia else [-190, 190]
    R = []
    for i, x in enumerate(X):
        base = DENTRO - 1.0 - 8.5 * max(math.hypot(x, abs(z0) + 18) - PLANO, 0) / (RAIO - PLANO)
        fim = abs(x) > 185
        top = DENTRO + 48 - (11 if fim and cheia else 0) + (.7 * math.sin(i * 1.9 + z0) if cheia else 0)
        a = 18 + (.6 * math.sin(i * 2.3 + z0) if cheia else 0)
        q = [(-a, base), (-a, top - 4), (-a + 4, top), (a - 4, top), (a, top - 4), (a, base)] if cheia else [(-a, base), (-a + 2, top), (a - 2, top), (a, base)]
        R.append([(x, y, z0 + z) for z, y in q])
    for i in range(len(R) - 1):
        for j in range(len(R[0]) - 1):
            p = B.acumulado(R[i]), B.acumulado(R[i + 1])
            g = ("lado1", "quina", "topo", "quina", "lado2")[j] if cheia else f"l{j}"
            M.f(nome, (R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]), [(p[0][j], X[i]), (p[0][j + 1], X[i]), (p[1][j + 1], X[i + 1]), (p[1][j], X[i + 1])], "travessa", g, nome, D, dens=.9)
    for k in (0, -1):
        B.tampa(M, nome, R[k], "travessa_ponta", f"p{k}", f"{nome}{k}", D, (0, 1, 0), (0, 0, 1), dens=.9)


def tampa(versao="cheia", m=None):
    """A tampa de barril: cinco tábuas, batoque, duas travessas e pega. `madeira` por fora, `madeira__dentro` por dentro."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    F, D = "madeira", "madeira__dentro"
    M = B.Malha()
    if cheia:
        T = tabuas()
        for i, (a, b) in enumerate(T):
            _tabua(M, i, a, b, True, 12)
    else:
        T = [(-RAIO, RAIO)]
        _tabua(M, 0, -RAIO, RAIO, False, 24)
    # rolha do batoque, torneada à faca, 8 para fora
    bx, bz, br = BATOQUE
    n = 10 if cheia else 6
    P = [(FACE + 3, .97), (FACE - 6.2, .99), (FACE - 8, .84)] if cheia else [(FACE + 2, 1.0), (FACE - 8, .92)]
    A = [[(bx + br * r * (1 + .03 * math.sin(3 * a + 1)) * math.cos(a), y, bz + br * r * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))] for y, r in P]
    B.loft(M, "rolha", A, "rolha", "rolha", "rolha", F)
    B.tampa(M, "rolha", A[-1], "rolha_topo", "rolha_topo", "rolha_topo", F, (1, 0, 0), (0, 0, 1))
    for z0 in (TRAVESSA_Z, -TRAVESSA_Z):
        _travessa(M, z0, cheia)
    # pega: vara lascada e polida pela mão, encaixada por cima das travessas
    n = 8 if cheia else 6
    Z = [(-119, .82), (-115.5, .98), (-80, 1.0), (-40, .97), (0, 1.03), (42, .98), (80, 1.0), (115.5, .97), (119, .80)] if cheia else [(-118, 1), (0, 1.03), (118, 1)]
    A = [[(PEGA_R * r * math.cos(a) * (1 + .03 * math.sin(2 * a + z * .02)), PEGA_R * r * math.sin(a), z) for a in (2 * math.pi * (k + .5) / n for k in range(n))] for z, r in Z]
    B.loft(M, "pega", A, "pega", "pega", "pega", D, de=2)
    B.tampa(M, "pega", A[0], "pega_ponta", "pa", "pa", D, (1, 0, 0), (0, 1, 0))
    B.tampa(M, "pega", A[-1], "pega_ponta", "pb", "pb", D, (1, 0, 0), (0, 1, 0))
    if cheia:                                                # cavilhas: uma por tábua e travessa, pela face; e as duas da pega
        for i, (x, z) in enumerate(cavilhas()):
            e = _TORTO[i % 5]
            A = [[(x + r * math.cos(a) * (1 + .07 * math.sin(2 * a + i)), y + e[0], z + r * math.sin(a)) for a in (2 * math.pi * k / 8 + i for k in range(8))]
                 for y, r in ((FACE + 1.5, 6.3), (FACE - 1.1, 5.7))]
            B.loft(M, f"cav{i}", A, "cavilha", "cav", f"cav{i}", F)
            B.tampa(M, f"cav{i}", A[-1], "cavilha", "cavt", f"cavt{i}", F, (1, 0, 0), (0, 0, 1))
        for i, z in enumerate((TRAVESSA_Z + 1, -TRAVESSA_Z - 2)):
            A = [[(r * math.cos(a), y, z + r * math.sin(a)) for a in (2 * math.pi * k / 6 for k in range(6))] for y, r in ((11, 5), (16.2, 4.4))]
            B.loft(M, f"cap{i}", A, "cavilha", "cav", f"cap{i}", D)
            B.tampa(M, f"cap{i}", A[-1], "cavilha", "cavt", f"capt{i}", D, (1, 0, 0), (0, 0, 1))
    return B.montar(M, "tampa", _mats(m, F, D), ZONAS, forte=("face", "dentro"), ordem=(F, D))


def cavilhas():
    """[(x, z)] das dez cabeças de cavilha na face."""
    out = []
    for h, z in enumerate((TRAVESSA_Z, -TRAVESSA_Z)):
        for i, (a, b) in enumerate(tabuas()):
            x = (a + b) / 2 + (18 if i == 0 else -18 if i == 4 else 9 * math.sin(i * 2.2 + h))
            out.append((x, z + 4 * math.sin(i * 1.7 + 2 * h)))
    return out


# ==========================================================================
# Argola com chaves
# ==========================================================================
_OLHAL = {1: (26.0, 4.6, 4.0), 2: (28.0, 5.0, 4.2), 3: (33.0, 5.6, 4.6)}     # largura por fora, aba, espessura


def _olhal(modelo, larg, aba, n):
    """Linha média do olhal em (u, w): w = 0 no alto do vão, por onde passa a argola."""
    r = larg / 2 - aba / 2
    P = []
    for k in range(n):
        a = math.pi / 2 + 2 * math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        if modelo == "redondo":
            P.append((r * c, r * .96 * s))
        elif modelo == "losango":
            q = 1 / (abs(c) ** 1.25 + abs(s) ** 1.25) ** (1 / 1.25)
            P.append((r * 1.06 * q * c, r * 1.10 * q * s))
        else:                                                # rim: largo, com o lado de baixo a entrar
            P.append((r * 1.12 * c, r * (.78 * s + (.26 * (1 - abs(c)) if s < -.3 else 0))))
    alto = max(p[1] for p in P)
    return [(u, w - alto + aba / 2) for u, w in P]


def _palhetao(cortes, u, alto, w0, cheia):
    """Contorno (u, w) do palhetão, da haste para fora e de volta."""
    c = [(1.5, w0 + alto), (u, w0 + alto * .97)]
    if cheia:
        for k in range(cortes):
            m = w0 + alto * (1 - (k + 1) / (cortes + 1))
            e = alto * (.16 if cortes == 1 else .11 if cortes == 2 else .085)
            f = u * (.42 if (k + cortes) % 2 else .30)
            c += [(u, m + e), (u - f, m + e), (u - f, m - e), (u, m - e)] if cortes == 1 else [(u, m + e), (u - f, m), (u, m - e)]
    return c + [(u * .98, w0), (1.5, w0 + .6)]


def _chave(M, i, dados, cheia):
    """Uma chave, já pendurada na argola."""
    K = "ferro__chave"
    L, modelo, tam, cortes, g, inclina, fio, _ = dados
    nome = f"ch{i}"
    larg, aba, esp = _OLHAL[tam]
    a = math.radians(g)
    onde = Vector((ARO_R * math.sin(a), 0, -ARO_R - ARO_R * math.cos(a) + ARO_FIO + .3 + GIRO[i][1]))
    G = Matrix.Rotation(math.radians(inclina), 3, "Y") @ Matrix.Rotation(math.radians(GIRO[i][0]), 3, "Z")
    X = lambda u, w, n: tuple(onde + G @ Vector((n, -u, w)))                 # noqa: E731   u = largura do olhal, n = espessura
    r = B.interp(L, [62, 150], [3.5, 4.7])
    if cheia or tam > 1 and L > 100:
        n = {"redondo": 8 if tam > 2 else 7, "losango": 8 if tam > 1 else 4, "rim": 8}[modelo] if cheia else 4
        P = _olhal(modelo, larg, aba, n)
        A = []
        for k in range(n + 1):
            p, q = Vector(P[k % n]), (Vector(P[(k + 1) % n]) - Vector(P[k - 1 if 0 < k < n else n - 1])).normalized()
            if k == n:
                q = (Vector(P[1]) - Vector(P[n - 1])).normalized()
            f = Vector((q.y, -q.x)) * aba / 2 * (1.25 if n == 4 else 1)
            s = [(p + f, esp * .30), (p - f, esp * .30), (p - f, -esp * .30), (p + f, -esp * .30)] if cheia else [(p + f, 0), (p - f, esp * .5), (p - f, -esp * .5)]
            if cheia:                                        # de lombo, como o ferro dobrado na bigorna
                s = [(p + f, 0), (p - f * .2, esp * .55), (p - f, 0), (p - f * .2, -esp * .55)]
            A.append([X(v.x, v.y, e) for v, e in s])
        B.loft(M, nome + "o", A, "olhal", (lambda i, j: "olhal") if cheia else (lambda i, j: "vao" if j == 1 else "olhal"), nome + "o", K)
        baixo = min(p[1] for p in P if abs(p[0]) < larg * .3)
    else:                                                    # leve: olhal cheio, furo na cor
        q = [(0, aba), (larg / 2, -larg * .40), (0, -larg * .85), (-larg / 2, -larg * .40)]
        for s in (1, -1):
            for h in range(4):
                M.f(nome + "o", (X(*q[h], 0), X(*q[(h + 1) % 4], 0), X(0, -larg * .4, s * esp * .6)), [(s * q[h][0], q[h][1]), (s * q[(h + 1) % 4][0], q[(h + 1) % 4][1]), (0, -larg * .4)],
                    "olhal", "olhal", f"{nome}o{s}", K)
        baixo = -larg * .85 + aba / 2
    fim = aba - L                                            # o comprimento conta do alto do olhal
    n = 5 if cheia else 3
    H = [(baixo + 2.6, .62), (baixo - 5, 1.18), (fim, .84)] if cheia else [(baixo + 2, 1.1), (fim, 1.0)]
    A = [[X(r * e * math.cos(t), w, r * e * math.sin(t)) for t in (2 * math.pi * k / n for k in range(n))] for w, e in H]
    B.loft(M, nome + "h", A, "haste", "haste", nome + "h", K)
    if cheia:
        B.tampa(M, nome + "h", A[-1], "haste", "haste", nome + "hp", K, G @ Vector((1, 0, 0)), G @ Vector((0, 1, 0)))
    # palhetão
    alto, u, e = B.interp(L, [62, 150], [13, 25]), B.interp(L, [62, 150], [13.5, 21]), 1.7
    C = _palhetao(cortes, u, alto, fim + 4 + .02 * L, cheia)
    if cheia:
        V, _, T, *_ = delaunay_2d_cdt([Vector(p) for p in C], [(k, (k + 1) % len(C)) for k in range(len(C))], [], 1, 1e-4)
        for s in (1, -1):
            for t in T:
                M.f(nome + "p", [X(V[k].x, V[k].y, s * e) for k in t], [(s * V[k].x, V[k].y) for k in t], "palhetao", "palheta", f"{nome}p{s}", K)
        ac = B.acumulado([(*p, 0) for p in C])
        for k in range(len(C) - 1):
            M.f(nome + "p", [X(*C[k], e), X(*C[k], -e), X(*C[k + 1], -e), X(*C[k + 1], e)], [(e, ac[k]), (-e, ac[k]), (-e, ac[k + 1]), (e, ac[k + 1])], "palhetao", "beira", nome + "pb", K)
    else:                                                    # cunha
        b = [C[0], C[-1]]
        q = [C[1], C[-2]]
        for s in (1, -1):
            M.f(nome + "p", [X(*b[0], s * 2.2), X(*b[1], s * 2.2), X(*q[1], 0), X(*q[0], 0)], [(s * p[0], p[1]) for p in (b[0], b[1], q[1], q[0])], "palhetao", "palheta", f"{nome}p{s}", K)
        for k in (0, 1):
            M.f(nome + "p", [X(*b[k], 2.2), X(*b[k], -2.2), X(*q[k], 0)], [(2.2, 0), (-2.2, 0), (0, u)], "palhetao", f"b{k}", f"{nome}pb{k}", K)
    if cheia and fio:
        _fio_atado(M, i, fio, X, baixo, r)


def _fio_atado(M, i, qual, X, w, r):
    """Fio de linho atado no colo da chave; cada chave tem o seu nó: um, dois, laço ou três."""
    K, nome = "linho", f"fio{i}"

    def conta(k, u, v, n, d):
        d *= 1.25
        A = [[X(u + d * e * math.cos(t), v + h * d, n + d * e * math.sin(t)) for t in (2 * math.pi * q / 4 + k for q in range(4))] for h, e in ((.9, .0), (-.1, 1.0), (-1.0, .0))]
        B.loft(M, f"{nome}n{k}", A, "fio_atado", "no", f"{nome}n{k}", K)

    def ponta(k, pts, d=1.5):
        B.loft(M, f"{nome}p{k}", B.tubo_no_caminho([X(*p) for p in pts], [d] * (len(pts) - 1) + [d * .6], 3), "fio_atado", "fio", f"{nome}p{k}", K)

    f = r + 3.0                                           # à frente da haste, para quem olha
    if qual == 1:                                            # um nó e duas pontas compridas
        conta(0, 0, w - 3, f, 3.6)
        ponta(0, [(0, w - 4, f), (3, w - 16, f + 1), (2, w - 31, f)])
        ponta(1, [(0, w - 4, f), (-4, w - 14, f + 1), (-6, w - 25, f - 1)])
    elif qual == 2:                                          # dois nós seguidos
        conta(0, 0, w - 2, f, 3.4)
        conta(1, .6, w - 9.5, f + .4, 3.0)
        ponta(0, [(0, w - 9, f), (3, w - 27, f)])
    elif qual == 3:                                          # laço
        conta(0, 0, w - 3, f, 3.2)
        ponta(0, [(0, w - 3, f), (7.5, w + 1, f + 1), (12, w - 4.5, f + 1), (8, w - 10, f + 1), (1, w - 6, f)], 1.1)
        ponta(1, [(0, w - 4, f), (-5, w - 19, f)])
    else:                                                    # três nós miúdos
        for k in range(3):
            conta(k, (-.5, .7, -.3)[k], w - 2 - 6.6 * k, f, 2.7)


def chaves(versao="cheia", m=None, quais=None):
    """O molho: argola de Ø 90 com nove chaves (cinco na leve). `quais` = índices de CHAVES, para fazer só algumas."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    K = "ferro__chave"
    M = B.Malha()
    n, l = (14, 4) if cheia else (8, 3)
    A = []
    for k in range(n + 1):
        t = 2 * math.pi * (k % n) / n
        c = Vector((math.sin(t), 0, math.cos(t)))
        f = ARO_FIO * (1.12 if cheia else 1.25)
        A.append([tuple(c * (ARO_R / math.cos(math.pi / n) ** .5 + f * math.cos(b)) + Vector((0, f * math.sin(b), -ARO_R))) for b in (2 * math.pi * (h + .5) / l for h in range(l))])
    B.loft(M, "argola", A, "argola", "argola", lambda i, j: f"argola{i * 2 // n}", K)
    for i, d in enumerate(CHAVES):
        if (quais is None and (cheia or d[7])) or (quais is not None and i in quais):
            _chave(M, i, d, cheia)
    return B.montar(M, "chaves", _mats(m, K, "linho"), ZONAS, ordem=(K, "linho"))


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final): campos em props_base.campos
# ==========================================================================

def _cores():
    return carregar_design(AQUI)["cores_pintadas"]


def _cor3(c, n):
    return np.broadcast_to(np.asarray(c, np.float32), (n, 3)).copy()


def pintor_cutelo(c):
    """Corpo escuro, martelado e gorduroso; o claro só onde a pedra passa. É o salto de claro que faz ler metal."""
    d = _cores()
    fe, ma = {k: B.lin(v) for k, v in d["ferro"].items()}, {k: B.lin(v) for k, v in d["madeira"].items()}
    L, zona, mat = c["loc"], c["zona"], c["mat"]
    Z = ZONAS
    N = len(L)
    cor, rug, met, h = np.zeros((N, 3), np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)
    s, y = L[:, 2] + ORIGEM_S, L[:, 1]
    # --- ferro
    mart, quina = B.martelado(L, 14, .5, 21)
    fino, mancha = B.ruido(L, 1.8, 65, 3), B.ruido(L, 26, 66, 4)
    df = y - fio_y(s)                                        # mm até o fio
    lam = s > 131
    leve = (zona == Z["furo"]).sum() == 0
    banda = 15.0 if leve else FIO_CLARO                      # de longe 9 mm somem: na leve a pedra subiu mais
    costas = B.suave(46, 84, df) * lam
    esc = np.clip(.36 + .50 * mancha + .11 * quina + .10 * fino + .45 * costas + .5 * B.suave(152, 134, s), 0, 1)
    C = B.tinta(_cor3(fe["corpo"], N), fe["vale"], np.clip(1.15 * esc, 0, 1))
    C = B.tinta(C, fe["vale"] * .42, np.clip(1.7 * esc - 1.0, 0, .85))
    C = B.tinta(C, fe["crista"], np.clip(.55 - 1.3 * esc, 0, .7))
    R = .37 + .13 * esc + .04 * fino
    H = .80 * mart * lam + .03 * fino
    # onde a pedra sobe do fio para o corpo: riscos cruzados, cada vez mais ralos
    onda = 1.6 * np.sin(s * .085 + .6) + 1.1 * B.ruido(L, 17, 67, 2)
    perto = B.suave(banda * 2.6, banda, df + 1.4 * onda) * lam
    risco = B.ruido(np.stack([L[:, 0], y + .30 * s, s - .30 * y], -1), .75, 51, 2, (1, 26, 1))
    ris2 = B.ruido(np.stack([L[:, 0], y - .45 * s, s + .45 * y], -1), .85, 52, 2, (1, 20, 1))
    C = B.tinta(C, fe["crista"] * 1.05, np.clip(.62 * perto * (.7 + .6 * risco), 0, 1))
    R, H = R - .13 * perto, H * (1 - .8 * perto) + .02 * perto * risco
    # o fio
    fi = B.suave(banda + 1.0, banda - .6, df + .55 * onda) * lam
    claro = fe["fio"] * (1.02 + .10 * risco + .06 * ris2)[:, None]
    vivo = B.suave(1.8, .4, df) * lam
    claro = B.tinta(claro, np.minimum(fe["fio"] * 1.25, 1), .8 * vivo)
    limite = np.exp(-((df + .55 * onda - banda) / .7) ** 2) * lam            # sombra fina na quina do bisel
    C = B.tinta(C, claro, fi)
    C = B.tinta(C, fe["vale"] * .6, .45 * limite)
    R = R * (1 - fi) + fi * ((.34 if leve else .18) + .035 * risco + .03 * ris2 + .05 * vivo)
    met_f = .92 * (1 - fi) + fi
    t = np.clip(df / FIO_CLARO, 0, 1)
    dente = B.suave(.60, .78, B.ruido(np.stack([s, s * 0, s * 0], -1), 5, 53, 1)) * B.suave(2.6, .3, df) * lam
    H = H * (1 - fi) + fi * (.014 * risco + .010 * ris2 + .16 * 4 * t * (1 - t)) - .35 * dente
    # beirada das costas e do nariz amassada e roçada
    q = ((zona == Z["costas"]) | ((np.abs(c["nrm"][:, 0]) < .93) & (zona == Z["lamina"]))) * lam * (.55 + .45 * mancha)
    C, R = B.tinta(C, fe["crista"], .55 * np.clip(q, 0, 1)), R - .10 * np.clip(q, 0, 1)
    # gordura e ferrugem no encontro com o cabo; à volta do furo, o prego poliu
    dfuro = np.hypot(s - FURO[0], y - FURO[1])
    aro = np.exp(-((dfuro - 7.6) / 1.5) ** 2) * lam
    C, R = B.tinta(C, fe["crista"] * 1.2, .30 * aro * (.7 + .5 * mancha)), R - .09 * aro
    fer = np.clip(B.suave(149, 136, s) * lam * (.45 + .9 * mancha), 0, .7)
    C, R, met_f = B.tinta(C, fe["ferrugem"] * .7, fer), R + .25 * fer, met_f * (1 - fer)
    if leve:                                                 # leve: furo na cor
        k = B.suave(6.4, 5.6, dfuro) * lam
        C, R, met_f = B.tinta(C, fe["vale"] * .10, k), R + .3 * k, met_f * (1 - k)
    reb = (zona == Z["rebite"]) | (zona == Z["espiga"])
    ri = 1.0 * (zona == Z["rebite"])
    C[reb] = B.tinta(_cor3(fe["corpo"], N) * .8, fe["crista"], np.clip(.25 + .4 * ri + .5 * mancha, 0, 1))[reb]
    R[reb], H[reb], met_f[reb] = (.42 - .08 * ri + .10 * mancha + .05 * fino)[reb], (.05 * fino)[reb], .92
    f = (mat != "madeira__cabo")
    cor[f], rug[f], met[f], h[f] = C[f], R[f], met_f[f], H[f]
    # --- cabo
    w = ~f
    Lw, S = L[w], s[w]
    tom, rel = B.veio(Lw, 9, 2.4, 22)
    cr = B.ruido(Lw, 1.1, 71, 2, (1, 1, 14))
    pg = np.clip(np.exp(-(np.abs(S - 66) / 46) ** 3) * (.8 + .3 * B.ruido(Lw, 22, 72, 3)), 0, 1)
    base = B.tinta(_cor3(ma["cabo"], len(S)), ma["cabo_crista"], np.clip(.10 + .45 * tom + .3 * B.ruido(Lw, 30, 73, 3), 0, 1) * (1 - .5 * pg))
    base = B.tinta(base, ma["cabo_vale"], np.clip(.12 + .50 * pg - .5 * tom + .35 * B.suave(.1, .6, cr), 0, .9))
    base = B.tinta(base, ma["cabo_vale"] * .55, .8 * np.clip(B.suave(5, 0, S) + B.suave(122, 129, S), 0, 1))
    for r_ in REBITES:                                       # sebo à volta dos rebites
        k = np.exp(-((np.hypot(S - r_, Lw[:, 1]) - 4.2) / 1.4) ** 2)
        base = B.tinta(base, ma["cabo_vale"] * .45, .75 * k)
    ce = B.suave(3.6, 2.4, np.abs(Lw[:, 0])) * (np.abs(Lw[:, 1]) > 12) * (zona[w] == Z["cabo"])
    base = B.tinta(base, ma["cabo_vale"] * .4, .6 * ce)      # fresta entre tala e espiga (na leve, a própria espiga)
    if (zona == Z["rebite"]).sum() == 0:
        k = np.max([B.suave(3.4, 2.8, np.hypot(S - r_, Lw[:, 1])) for r_ in REBITES], 0) * (np.abs(Lw[:, 0]) > 8)
        base = B.tinta(base, fe["crista"] * 1.1, k)
    cor[w], met[w] = base, 0
    rug[w] = np.clip(.60 - .16 * pg + .05 * tom + .05 * cr, .4, .8)
    h[w] = rel * .7 * (1 - .7 * pg) - .10 * B.suave(.2, .7, cr) + .06 * B.ruido(Lw, 10, 74, 2)
    return np.clip(cor, 0, 1), np.clip(rug, .1, .95), met, h


def _risco(x, z, x0, z0, graus, comp, larg):
    """Máscara de um traço direito, com pontas afiladas: 1 no eixo."""
    a = math.radians(graus)
    u, v = (x - x0) * math.cos(a) + (z - z0) * math.sin(a), -(x - x0) * math.sin(a) + (z - z0) * math.cos(a)
    afina = np.clip(1 - (2 * np.abs(u) / comp) ** 4, 0, 1)
    return B.suave(1.0, .55, np.abs(v) / np.maximum(larg / 2 * afina, 1e-3)) * (afina > 0), v


def _giz(x, z):
    """Riscos do fiado: quatro grupos, cada um de uma casa."""
    g = np.zeros(len(x), np.float32)
    k = 0
    for x0, z0, n, corta in ((-96, -36, 5, True), (-18, -48, 4, False), (-70, -152, 3, False), (98, -20, 5, True)):
        for i in range(n):
            k += 1
            g = np.maximum(g, _risco(x, z, x0 + 10.5 * i + 1.6 * math.sin(k * 2.3), z0 + 2.5 * math.sin(k * 1.7), 86 + 6 * math.sin(k * 3.1), 40 + 6 * math.sin(k), 3.6)[0])
        if corta:
            g = np.maximum(g, _risco(x, z, x0 + 21, z0, 24, 64, 3.6)[0])
    return g


def pintor_tampa(c):
    """Castanho de barril: cada tábua com o seu veio e o seu tom. A água marcou a beirada de baixo e o pé da rolha, sem vermelho."""
    ma = {k: B.lin(v) for k, v in _cores()["madeira"].items()}
    L, zona, nrm, mat = c["loc"], c["zona"], c["nrm"], c["mat"]
    Z = ZONAS
    N = len(L)
    x, y, z = L[:, 0], L[:, 1], L[:, 2]
    T = tabuas()
    leve = not (zona == Z["cavilha"]).any()
    meio = np.array([(T[i][1] + T[i + 1][0]) / 2 for i in range(4)])
    qual = np.searchsorted(meio, x)
    cx = np.array([(a + b) / 2 for a, b in T])[qual]
    dentro = mat == "madeira__dentro"
    disco = np.isin(zona, [Z[k] for k in ("face", "chanfro", "borda", "fresta", "dentro", "chanfro_dentro")])
    r = np.hypot(x, z)
    # veio: cada tábua foi serrada noutro sítio do tronco
    q = np.stack([x - cx, y + 64, z + 700.0 * qual], -1).astype(np.float32)
    q[:, 0] += 6 * B.ruido(q, 110, 81, 2, (1, 1, 3)) + 1.4 * B.ruido(q, 20, 82, 2, (1, 1, 5))
    fora = np.array([22, -46, 6, 60, -30])[qual]             # distância ao coração da árvore
    bico = ((z - np.array([60, -90, 130, 0, -40])[qual]) / 130) ** 2 * 34
    fase = np.sqrt((q[:, 0] + fora) ** 2 + 50 + bico * 14) / 8.6 + .8 * y / 25 + .25 * B.ruido(q, 34, 83, 2, (1, 1, 6))
    a, an = fase - np.floor(fase), np.floor(fase)
    forte = .4 + .6 * np.abs(np.sin((an + 7 * qual) * 12.9898) * 43758.5453 % 1)
    duro = forte * np.where(a < .74, np.exp(-((a - .74) / .20) ** 2), np.exp(-((a - .74) / .06) ** 2))
    fibra = B.ruido(q, 1.7, 84, 2, (1, 1, 22))
    poro = B.suave(.25, .62, B.ruido(q, 1.9, 85, 2, (1, 1, 16)))
    # travessas e pega: veio ao comprido de cada peça
    trav = np.isin(zona, [Z["travessa"], Z["travessa_ponta"]])
    tom_t, _ = B.veio(L[:, [1, 2, 0]] + np.array([0, 0, 300], np.float32) * np.sign(z)[:, None], 11, 3.4, 24)
    tom_p, _ = B.veio(L, 12, 3.0, 24)
    duro = np.where(trav, .5 + .5 * tom_t, np.where(disco, duro, .5 + .5 * tom_p))
    fibra = np.where(trav, B.ruido(L, 1.7, 86, 2, (22, 1, 1)), fibra)
    b_, cr_, va_ = (np.where(dentro[:, None], ma["dentro" + k], ma[j]) for k, j in (("", "base"), ("_crista", "crista"), ("_vale", "vale")))
    base = B.tinta(b_.astype(np.float32), cr_, np.clip(.30 + .30 * fibra + .35 * B.ruido(q, 70, 87, 3), 0, 1))
    base = B.tinta(base, va_, np.clip(.62 * duro + .30 * poro - .05, 0, .85))
    tom = np.array([-.06, .03, -.02, .06, 0])[qual]
    base = np.where(disco[:, None], base * (1 + 1.6 * tom)[:, None], base)
    nova = disco & (qual == TROCADA) & ~dentro
    base[nova] = B.tinta(base, ma["talho"], .30)[nova]       # a tábua trocada ainda não escureceu
    rug = .82 + .05 * fibra - .05 * duro
    h = .30 * duro - .26 * poro + .05 * fibra

    face = disco & ~dentro
    # centro roçado por mãos, saia e pancada
    cen = np.exp(-(r / 125) ** 4) * face * (.8 + .4 * B.ruido(L, 45, 88, 3))
    base = B.tinta(base, ma["crista"] * 1.08, .22 * np.clip(cen, 0, 1))
    rug = rug - .18 * np.clip(cen, 0, 1)
    # a beirada que vivia no sulco das aduelas: escura, com a risca do sulco
    ond = 5 * B.ruido(L, 40, 89, 3)
    bei = B.suave(216, 232, r + ond) * disco
    base = B.tinta(base, ma["vale"] * .78, .62 * bei)
    ris = np.exp(-((r + .6 * ond - 215) / 2.2) ** 2) * disco
    base = B.tinta(base, ma["vale"] * .62, .50 * ris)
    # MARCA DE UMIDADE: o barril dormiu deitado; a água subiu pela tampa até uma linha, e secou em ondas
    nivel = -118 + 12 * B.ruido(L, 60, 90, 3) + 7 * B.ruido(q, 11, 91, 2, (1, 1, 2)) + 9 * np.sin(qual * 2.1)
    molha = B.suave(16, -14, z - nivel) * disco
    linha = np.exp(-((z - nivel - 6) / 4.0) ** 2) * disco * (.55 + .45 * B.ruido(L, 26, 92, 2))
    cinza = np.array([.92, 1.0, 1.06], np.float32)           # puxa para o frio: água, não vinho
    k = .36 * molha + .30 * np.clip(linha, 0, 1)
    k = np.where(dentro, k * 1.35, k)
    base = B.tinta(base, ma["vale"] * .74 * cinza, np.clip(k, 0, .8))
    rug = rug - .08 * molha
    # escorrido fino por baixo da rolha
    bx, bz, br = BATOQUE
    larg = 6 + 7 * np.exp(-(bz - z) / 22) + 3 * B.ruido(L, 16, 93, 2)
    esc = B.suave(larg, larg * .4, np.abs(x - bx - 2 * np.sin(z * .06))) * B.suave(bz, bz - 12, z) * B.suave(70, 122, z + 14 * B.ruido(L, 9, 94, 2, (1, 1, 4))) * face
    base = B.tinta(base, ma["vale"] * .70 * cinza, .50 * esc)
    dbat = np.hypot(x - bx, z - bz)
    if (nrm[:, 1] < -.5).any():
        aro = np.exp(-((dbat - br - .8) / (1.7 if leve else 1.3)) ** 2) * face
        base = B.tinta(base, ma["fresta"] * .7, .95 * aro)
        h = h - .8 * aro
    por_dentro = B.suave(br + .6, br - .6, dbat) * (zona == Z["dentro"])
    base = B.tinta(base, ma["dentro_vale"] * .55, .8 * por_dentro)
    # frestas
    df = np.min(np.abs(x[:, None] - meio[None, :]), 1)
    fr = (B.suave(3.4, 1.6, df) if leve else B.suave(2.6, .8, df)) * disco * (zona != Z["borda"])
    base = B.tinta(base, ma["fresta"] * (.75 if leve else 1.0), .92 * fr)
    h = h - (1.6 if leve else .3) * fr
    base[zona == Z["fresta"]] = ma["fresta"] * .55
    fr2 = B.suave(1.6, .6, df) * (zona == Z["borda"])
    base = B.tinta(base, ma["fresta"] * .6, .9 * fr2)
    so = B.suave(9, 2.5, df) * face * (1 - fr)               # sujeira que se junta à beira da fresta
    base = B.tinta(base, ma["vale"], .30 * so * (.7 + .5 * B.ruido(L, 14, 95, 2)))
    # talhos novos: madeira clara no fundo, lasca levantada de um lado
    for x0, z0, g, comp in TALHOS:
        t, v = _risco(x, z, x0, z0, g, comp, 5.2 if not leve else 6.5)
        t = t * face
        base = B.tinta(base, ma["talho"] * 1.22, .95 * t)
        sombra = t * B.suave(.2, 1.4, v)
        base = B.tinta(base, ma["vale"] * .8, .60 * sombra)
        h = h - 2.0 * t + .35 * np.exp(-((v + 3.6) / 1.2) ** 2) * B.suave(comp * .5, comp * .3, np.hypot(x - x0, z - z0)) * face
    # pancadas curtas e velhas, já escuras
    for i in range(9):
        t, v = _risco(x, z, 150 * math.sin(i * 2.4), 120 * math.cos(i * 1.9 + 1), 20 + 57 * i, 16 + 5 * (i % 3), 2.4)
        base, h = B.tinta(base, ma["vale"] * .8, .55 * t * face), h - .7 * t * face
    # mossas da borda: fibra quebrada, clara
    ang = np.degrees(np.arctan2(z, x)) % 360
    for g, f in MOSSAS_BORDA:
        k = np.exp(-(((ang - g + 180) % 360 - 180) / 2.3) ** 2) * B.suave(218, 236, r + 3 * fibra) * disco
        base = B.tinta(base, ma["talho"], .70 * k * (.75 + .4 * fibra))
    # giz: só pega no alto do veio, e está meio apagado
    gz = _giz(x, z) * (zona == Z["face"]) * np.clip(.86 - .60 * poro - .35 * duro + .45 * B.ruido(L, 13, 96, 3) + .25 * B.ruido(L, 1.6, 97, 2), 0, 1)
    base = B.tinta(base, ma["giz"], np.clip(gz, 0, .92))
    rug = rug + .08 * gz

    # peças: cavilhas, rolha, pega
    cav = zona == Z["cavilha"]
    topo = np.zeros(N, np.float32)
    P = cavilhas()
    dc = np.min([np.hypot(x - px, z - pz) for px, pz in P], 0)
    if leve:                                                 # cabeças na cor
        topo = B.suave(6.6, 5.6, dc) * (zona == Z["face"])
    topo = np.maximum(topo, cav * 1.0)
    base = B.tinta(base, ma["vale"] * (1.10 + .30 * fibra)[:, None], .70 * topo)
    halo = np.exp(-((dc - 7.6) / 1.4) ** 2) * (zona == Z["face"])
    base = B.tinta(base, ma["fresta"], .38 * halo)
    ro, rt = zona == Z["rolha"], zona == Z["rolha_topo"]
    an2 = np.sin(np.hypot(x - bx + 5, z - bz - 3) * 1.7 + 1.2 * B.ruido(L, 8, 98, 2))
    base[ro] = B.tinta(_cor3(ma["base"] * .72, N), ma["vale"] * .7, np.clip(.4 + .5 * fibra, 0, 1))[ro]
    base[rt] = B.tinta(_cor3(ma["crista"] * .86, N), ma["vale"], np.clip(.35 + .35 * an2, 0, 1))[rt]
    rug[ro | rt], h[ro | rt] = .66, (.15 * an2)[ro | rt]
    pg = zona == Z["pega"]
    mao = np.clip(np.exp(-(np.abs(z) / 62) ** 4) * (.85 + .25 * B.ruido(L, 24, 99, 3)), 0, 1)
    base[pg] = B.tinta(base, ma["dentro_vale"] * 1.05, .55 * mao)[pg]
    rug[pg] = (.80 - .38 * mao + .04 * fibra)[pg]
    h[pg] = (h * (1 - .8 * mao))[pg]
    tp = np.isin(zona, [Z["travessa_ponta"], Z["pega_ponta"]])
    base[tp] = base[tp] * .62
    # sombra no pé das travessas
    pe = np.exp(-((np.abs(np.abs(z) - TRAVESSA_Z) - 19) / 3.5) ** 2) * (np.abs(x) < 192) * np.isin(zona, [Z["dentro"], Z["chanfro_dentro"]])
    base = B.tinta(base, ma["dentro_vale"] * .5, .7 * pe)
    return np.clip(base, 0, 1), np.clip(rug, .38, .95).astype(np.float32), np.zeros(N, np.float32), h.astype(np.float32)


def pintor_chaves(c):
    d = _cores()
    fe, li = {k: B.lin(v) for k, v in d["ferro"].items()}, {k: B.lin(v) for k, v in d["linho"].items()}
    L, zona, rel, nrm = c["loc"], c["zona"], c["rel"], c["nrm"]
    Z = ZONAS
    N = len(L)
    fino, mancha = B.ruido(L, 1.4, 41, 3), B.ruido(L, 15, 42, 4)
    mart, quina = B.martelado(L, 6, .16, 43)
    C = B.tinta(_cor3(fe["chave"], N), fe["chave_vale"], np.clip(.45 + .6 * mancha + .2 * quina, 0, 1))
    R, H, met = .50 + .08 * mancha + .03 * fino, mart + .03 * fino, np.full(N, .90, np.float32)
    ol = (zona == Z["olhal"]) * 1.0
    ar = (zona == Z["argola"]) * 1.0
    pal = (zona == Z["palhetao"]) * 1.0
    # argola e olhais: ferro de forja, com casca escura e áspera
    forja = np.maximum(ol, ar)
    C = B.tinta(C, fe["chave_vale"] * .80, forja * np.clip(.62 + .5 * mancha, 0, .92))
    R = R + forja * (.12 + .05 * fino)
    H = H + forja * .05 * B.ruido(L, 3.2, 46, 2)
    # brilho só onde ferro roça ferro: o arco de baixo da argola, do lado de cima, e o alto do vão de cada olhal
    ang = np.degrees(np.arctan2(L[:, 0], -(L[:, 2] + ARO_R)))
    dentro = B.suave(ARO_R + 2.4, ARO_R - 1.0, np.hypot(L[:, 0], L[:, 2] + ARO_R))
    gasto_ar = ar * B.suave(62, 48, np.abs(ang) + 6 * mancha) * dentro
    a_ = np.radians([k[4] for k in CHAVES])
    toque = np.stack([ARO_R * np.sin(a_), 0 * a_, -ARO_R - ARO_R * np.cos(a_) + ARO_FIO + [g[1] for g in GIRO]], -1)
    perto = np.min([np.linalg.norm(L - q, axis=1) for q in toque], 0)
    gasto_ol = ol * B.suave(6.5, 3.0, perto + 1.2 * mancha)
    lus = np.clip(np.maximum(gasto_ar, gasto_ol) * (.80 + .3 * mancha), 0, 1)
    C = B.tinta(C, fe["chave_olhal"] * 1.1, .92 * lus)
    R = R * (1 - lus) + .30 * lus
    H = H * (1 - .7 * lus)
    # pontas dos palhetões roçadas na fechadura
    gasto = pal * np.clip(.40 + .5 * mancha, 0, 1) * (np.abs(nrm[:, 2]) > .3)
    C, R = B.tinta(C, fe["chave_olhal"], .7 * gasto), R - .12 * gasto
    # ferrugem só no fundo: colo, canto do palhetão, contato com a argola
    fer = np.clip(B.suave(.15, .55, B.ruido(L, 6, 44, 3)) * (1 - lus) * .55 * (1 - ar) * (1 - .55 * ol) + .30 * ar * (1 - lus) * B.suave(.3, .6, B.ruido(L, 7, 45, 3)), 0, .7)
    C = B.tinta(C, fe["ferrugem"] * (.85 + .3 * fino)[:, None], fer)
    R, met = np.minimum(R + .32 * fer, .88), met * (1 - fer)
    if not (zona == Z["fio_atado"]).any():                          # leve: furo na cor nas duas chaves de olhal cheio
        for k in CHAVES:
            if k[7] and k[0] <= 100:
                a = math.radians(k[4])
                larg = _OLHAL[k[2]][0]
                cen = np.array([ARO_R * math.sin(a), 0, -ARO_R - ARO_R * math.cos(a) + ARO_FIO - larg * .38])
                g = B.suave(larg * .30, larg * .22, np.linalg.norm(L - cen, axis=1)) * ol
                C, R, met = B.tinta(C, fe["chave_vale"] * .2, .95 * g), R + .4 * g, met * (1 - g)
    w = zona == Z["fio_atado"]
    t = ((rel[:, 1] * .7 + rel[:, 0]) / 2.2) % 1
    perna = np.sin(np.pi * t)
    F = B.tinta(_cor3(li["vale"] * .9, N), li["base"], B.suave(.1, .7, perna))
    F = B.tinta(F, li["crista"], .6 * B.suave(.6, 1, perna))
    C[w], R[w], met[w], H[w] = F[w], .90, 0, (.3 * perna)[w]
    return np.clip(C, 0, 1), np.clip(R, .2, .95).astype(np.float32), met.astype(np.float32), H.astype(np.float32)


PROPS = {"cutelo": (cutelo, pintor_cutelo, 1024, "sec_arma"), "tampa": (tampa, pintor_tampa, 2048, "sec_tampa"), "chaves": (chaves, pintor_chaves, 1024, "sec_chaves")}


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
            print(f"[guiomar] {arq}: {o['triangulos']} triângulos, {B.conferir(o)}")
