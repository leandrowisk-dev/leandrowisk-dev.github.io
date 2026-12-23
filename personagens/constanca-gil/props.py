"""Props da Constança Gil (setor Props): foice de mão, três dedais de cana e chapéu de palha. Ver props.md.

    import props
    ob = props.foice("cheia")                       # ou "leve"; também dedais() e chapeu()
    props.posicionar(ob, arm, "sec_arma")
    dd = props.dedais_na_mao("cheia", corpo, arm)   # mede os dedos e já sai preso

FOICE, referencial (metros): origem = eixo do cabo no centro da palma DIREITA (62 mm do fim do cabo);
+Z = ao longo do cabo, para a lâmina; -Y = para onde o fio aponta na base da curva; a lâmina corre num
plano paralelo ao cabo, 35 mm para -X (embaixo da mão na pose parada); +X = face dos três talhos.
DEDAL: origem = centro da boca de trás; +Z para a ponta do dedo; -Y = lado do polegar; +X = costas da mão.
CHAPÉU: origem = centro da copa, no plano em que ela encontra a aba; +Z para cima; -Y = frente.

Rodar `python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png.
"""
import math
import pathlib
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
import props_base as B                                                       # noqa: E402
from blender_lib import carregar_design, material                            # noqa: E402

ZONAS = {"cabo": 0, "cabo_ponta": 1, "talho": 2, "virola": 3, "virola_borda": 4, "pescoco": 5, "lamina": 6, "costas": 7,
         "nervura": 8, "bisel": 9, "cana": 10, "cana_corte": 11, "cana_dentro": 12, "cordao": 13, "copa": 14, "aba": 15,
         "aba_borda": 16, "palha_dentro": 17, "ponta_solta": 18, "no": 19}
SUPERFICIES = {"madeira": ("#A98457", 0.78, 0.0), "ferro": ("#85868A", 0.34, 1.0), "ferro__fio": ("#C6C8CA", 0.17, 1.0),
               "palha__cana": ("#D3BE8C", 0.42, 0.0), "palha": ("#CBA75C", 0.72, 0.0), "linho": ("#C0B394", 0.92, 0.0)}


def _mats(m, *chaves):
    m = m or {}
    return {k: m.get(k) or material(k, *SUPERFICIES[k]) for k in chaves}


def _confere_versao(v):
    if v not in ("cheia", "leve"):
        raise ValueError(f"versao = {v!r}: use 'cheia' ou 'leve'")


def posicionar(ob, arm, osso, mt=None):
    """Prende no osso, no descanso. Foice -> `sec_arma`; chapéu -> `mixamorig:Head` (passe `mt`, prop -> mundo)."""
    return B.prender_no_osso(ob, arm, osso, mt)


# ==========================================================================
# Foice
# ==========================================================================
TOTAL, CABO, ORIGEM_S = 430.0, 125.0, 62.0
VIROLA0, VIROLA1, VIROLA_D = 125.0, 139.0, 27.0
AFASTA = 35.0                                # o plano da lâmina, para -X
TALHOS_S = (103.5, 110.5, 116.5)
FIO_CLARO = 7.0
RICASSO = 13.0                               # começo cego da lâmina, antes do fio

# Costas da lâmina: ângulo ao longo do arco (0 = para +Z, positivo = para o fio). Ajustado por mínimos
# quadrados às medidas do design: arco 400 (na meia-largura), corda 285, fundo 135, recuo 30, total 430.
ARCO, PHI0, L1, PHI1, E_, U0, Z0 = 430.471, -0.298, 0.195, 2.124, 0.751, -12.5, 104.018
PEGAS = {"parado": {"direita": 62.0}}
PEGAS_LOCAL = {"parado": {"direita": (0.0, 0.0, 0.0)}}


def _phi(l):
    k = min(max((l / ARCO - L1) / (1 - L1), 0), 1)
    return PHI0 + (PHI1 - PHI0) * (k * k * (3 - 2 * k) * (1 - E_) + E_ * k)


_LS = np.linspace(0, ARCO, 400)
_PH = np.array([_phi(l) for l in _LS])
_CU = U0 + np.concatenate([[0], np.cumsum(np.sin((_PH[1:] + _PH[:-1]) / 2) * np.diff(_LS))])
_CZ = Z0 + np.concatenate([[0], np.cumsum(np.cos((_PH[1:] + _PH[:-1]) / 2) * np.diff(_LS))])


def largura(l):
    return B.interp(l / ARCO, [0, .08, .5, .8, .93, 1], [26, 26.5, 32, 24, 14, 8])


def costas(l):
    """(ponto (u, z) das costas, direção para o fio) a `l` mm da base da lâmina."""
    f = float(np.interp(l, _LS, _PH))
    return (float(np.interp(l, _LS, _CU)), float(np.interp(l, _LS, _CZ))), (math.cos(f), -math.sin(f))


def _na_lamina(l, w, h):
    (u, z), (bu, bz) = costas(l)
    torto = 0.5 * math.sin(l * 0.031) + 0.25 * math.sin(l * 0.083 + 1)       # batida a olho
    return (-AFASTA + h, -(u + (w + torto) * bu), z + (w + torto) * bz)


def matriz_na_pose(palma_mm=(-325, -150, 800), fora_mm=(-417, -492, 708), ponta_mm=(-225, -440, 720)):
    """Foice -> mundo na pose parada: palma no lugar exato, curva e ponta o mais perto possível dos alvos."""
    fora = np.array(_na_lamina(ARCO * 0.62, 0, 0))
    ponta = np.array(_na_lamina(ARCO, 4, 0))
    A = np.stack([fora, ponta])
    P = np.array([fora_mm, ponta_mm], float) - np.array(palma_mm, float)
    H = A.T @ P
    U, _, Vt = np.linalg.svd(H)
    R = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T
    mt = Matrix(R.tolist()).to_4x4()
    mt.translation = Vector(palma_mm) / 1000
    return mt


#           s, meia seção em u, em x: lábio no fim, barriga no meio, estreita na virola
_SECOES = [(0, 12.4, 10.8), (2.5, 15.6, 13.6), (7.5, 16.4, 14.4), (15, 14.7, 12.7), (28, 14.6, 12.6), (54, 16.0, 14.0),
           (82, 15.0, 13.3), (98, 13.7, 12.6), (121, 12.5, 12.2), (128, 12.4, 12.2)]


def _anel_cabo(s, lados):
    c = list(zip(*_SECOES))
    ru, rx = B.interp(s, c[0], c[1]), B.interp(s, c[0], c[2])
    torto = 0.5 * math.sin(s * 0.045 + .4)
    return [(torto + (rx + .22 * math.sin(2 * a + s * .05)) * math.sin(a), -(ru + 0.25 * math.sin(3 * a + s * .03)) * math.cos(a), s - ORIGEM_S)
            for a in (2 * math.pi * k / lados for k in range(lados))]


def _cabo_foice(M, cheia):
    lados = 12 if cheia else 8
    ss = [c[0] for c in _SECOES] if cheia else [0, 6, 18, 54, 98, 128]
    R = [_anel_cabo(s, lados) for s in ss]
    de = 3 * lados // 4
    P = [B.acumulado([r[(de + j) % lados] for j in range(lados)], True) for r in R]
    P = [[a - p[-1] / 2 for a in p] for p in P]
    k90 = lados // 4
    for i in range(len(R) - 1):
        s0, s1 = ss[i], ss[i + 1]
        tem = cheia and s0 <= TALHOS_S[0] and s1 >= TALHOS_S[-1]
        for j in range(lados):
            a, b = (de + j) % lados, (de + j + 1) % lados
            if tem and a in (k90 - 2, k90 - 1, k90, k90 + 1):
                continue
            M.f("cabo", (R[i][a], R[i][b], R[i + 1][b], R[i + 1][a]),
                ((P[i][j], s0), (P[i][j + 1], s0), (P[i + 1][j + 1], s1), (P[i + 1][j], s1)), "cabo", "cabo", "cabo", "madeira")
        if tem:
            B.talhos(M, "cabo", TALHOS_S, s0, s1, lambda a, s, f=0.0: B.na_face(R[i], R[i + 1], a, (s - s0) / (s1 - s0), f),
                     k90, lambda a, s: (B.interp_j(P[i], P[i + 1], (a - de) % lados, (s - s0) / (s1 - s0)), s),
                     "cabo", "madeira", meia=1.3, fundo=1.5)
    B.tampa(M, "cabo", R[0], "cabo_ponta", "cabo", "pe", "madeira", (1, 0, 0), (0, 1, 0))


def _virola(M, cheia):
    lados = 14 if cheia else 8
    r = VIROLA_D / 2
    z = lambda s: s - ORIGEM_S                                               # noqa: E731
    perfil = [(VIROLA0 + .4, r - 1.6), (VIROLA0, r - .5), (VIROLA0 + 1.0, r + .1), (VIROLA1 - 1.2, r - .1), (VIROLA1, r - 1.0), (VIROLA1 + .3, 4.0)] if cheia \
        else [(VIROLA0, r), (VIROLA1, r)]
    A = []
    for s, q in perfil:
        a_ = []
        for k in range(lados):
            t = 2 * math.pi * k / lados
            solda = 0.6 * math.exp(-((math.remainder(t - 4.2, 2 * math.pi)) / .3) ** 2) if cheia and 8 < q < r + .05 or cheia and q > r - .2 else 0
            incl = 0.35 * math.cos(t + .6) if cheia else 0
            a_.append(((q + solda) * math.sin(t), -(q + solda) * math.cos(t), z(s) + incl))
        A.append(a_)
    comp = B.acumulado([(s, q) for s, q in perfil])
    n = len(A) - 1
    B.loft(M, "virola", A, lambda i, j: "virola" if (i == 2 or not cheia) else "virola_borda", "virola", lambda i, j: "virola" if i < n - 1 or not cheia else "virola_topo",
           "ferro", comp=comp)
    if cheia:
        return
    B.tampa(M, "virola", A[-1], "virola_borda", "vt", "virola_topo", "ferro", (1, 0, 0), (0, 1, 0))


def _perfil(W, bis, h, cheia):
    """Meio perfil da lâmina: (w das costas para o fio, meia espessura). `h` escala a espessura."""
    if cheia:
        return [(0, 1.25 * h), (.9, 2.15 * h), (min(4.9, W * .3), 2.1 * h), (min(7.2, W * .45), 1.35 * h), (W - bis, 1.0 * h), (W, 0.0)]
    return [(0, 1.8 * h), (W - bis, 1.05 * h), (W, 0.0)]


def _lamina(M, cheia):
    # pescoço: da espiga quadrada, dentro da virola, ao pé da lâmina, dobrado para o lado
    (cu, cz), (bu, bz) = costas(0)
    fim = Vector((-AFASTA, -(cu + 13 * bu), cz + 13 * bz))
    d = Vector((0, bz, bu))                                                  # direção da lâmina na base
    P = [Vector((0, 0, 73)), Vector((0, 0, 91)), fim - d * 17, fim]
    ts = [0, .22, .42, .6, .78, .93] if cheia else [0, .45, .8]
    aneis, comp, ls = [], [], []
    nf = 6 if cheia else 3
    for t in ts:
        q = P[0] * (1 - t) ** 3 + P[1] * 3 * t * (1 - t) ** 2 + P[2] * 3 * t * t * (1 - t) + P[3] * t ** 3
        tg = ((P[1] - P[0]) * 3 * (1 - t) ** 2 + (P[2] - P[1]) * 6 * t * (1 - t) + (P[3] - P[2]) * 3 * t * t).normalized()
        wd = Vector((0, -1, 0)).lerp(Vector((0, -bu, bz)), t ** 1.5)
        wd = (wd - wd.dot(tg) * tg).normalized()
        n = tg.cross(wd).normalized()
        W = B.interp(t, [0, .3, .6, .85, 1], [10.5, 11.5, 15, 22, 26])
        H = B.interp(t, [0, .3, .6, .85, 1], [4.6, 4.4, 3.6, 2.5, 2.0])
        if cheia:
            pf = [(0, H * .62), (W * .10, H), (W * .36, H * (1.0 + .05 * t)), (W * .52, H * (1 - .12 * t)), (W * .88, H * (1 - .3 * t)), (W, H * (.62 - .1 * t))]
        else:
            pf = [(0, H * .9), (W * .8, H * .9), (W, H * .6)]
        aneis.append(([tuple(q + wd * (w - W / 2) + n * h) for w, h in pf], [tuple(q + wd * (w - W / 2) - n * h) for w, h in pf], pf))
        ls.append(-(1 - t) * 58)
    if cheia:
        est = [0, 7, RICASSO, 25, 50, 76, 98, 115, 131, 147, 163, 179, 195, 211, 227, 243, 259, 275, 291, 307, 323, 339, 355, 371, 387, 402, 415, 424, ARCO]
    else:
        est = [0, 45, 95, 130, 165, 200, 235, 270, 305, 340, 375, 408, ARCO]
    for l in est:
        W = largura(l)
        k = max(l / ARCO - .72, 0) / .28
        h = 1 - 0.55 * k ** 1.6
        bis = min(FIO_CLARO, W * .42) + (0.4 * math.sin(l * .11) if cheia and RICASSO < l < 410 else 0)
        pf = _perfil(W, bis, h, cheia)
        if cheia and l < RICASSO - .1:                       # ricasso: o fio ainda não foi aberto
            pf[-1] = (W, 0.9 if l > 3 else 1.1)
            pf[4] = (W - bis * .35, 1.25)
        aneis.append(([_na_lamina(l, w, a) for w, a in pf], [_na_lamina(l, w, -a) for w, a in pf], pf))
        ls.append(l)
    zonas = ["costas", "nervura", "nervura", "lamina", "bisel"] if cheia else ["lamina", "bisel"]
    np_ = len(ts)
    cortes = (147.5, 291.5) if cheia else (165.0,)
    for i in range(len(aneis) - 1):
        A, C = aneis[i], aneis[i + 1]
        parte_ = sum((ls[i] + ls[i + 1]) / 2 > c for c in cortes)
        pesc = i < np_
        for lado in (0, 1):
            for k in range(len(zonas)):
                z = "pescoco" if pesc else zonas[k]
                corta = k == len(zonas) - 1 and (ls[i] >= RICASSO - .1 if cheia else i >= np_)
                mat = "ferro__fio" if corta else "ferro"
                if not corta and z == "bisel":
                    z = "lamina"
                q = (A[lado][k], A[lado][k + 1], C[lado][k + 1], C[lado][k])
                uv = [(ls[i], A[2][k][0]), (ls[i], A[2][k + 1][0]), (ls[i + 1], C[2][k + 1][0]), (ls[i + 1], C[2][k][0])]
                M.f("lam", q, uv, z, f"fio{lado}" if corta else "ferro", f"lado{lado}{parte_}", mat)
        for k, nome in ((0, "costas"), (-1, "gume")):        # a faixa das costas; a do gume só existe no ricasso
            q = (A[0][k], C[0][k], C[1][k], A[1][k])
            a, b = A[2][k][1], C[2][k][1]
            M.f("lam", q, ((ls[i], a), (ls[i + 1], b), (ls[i + 1], -b), (ls[i], -a)), "pescoco" if pesc else "costas",
                "ferro" if cheia else nome, f"{nome}{parte_}", "ferro",
                [(ls[i], A[2][k][0]), (ls[i + 1], C[2][k][0]), (ls[i + 1], C[2][k][0]), (ls[i], A[2][k][0])])
    # ponta romba: arredonda e fecha
    A = aneis[-1]
    if cheia:
        pf = [(1.6 + (w - 0) * .60, h * .6) for w, h in A[2]]
        pf[-1] = (6.2, .25)
        N = ([_na_lamina(ARCO, w, a) for w, a in pf], [_na_lamina(ARCO, w, -a) for w, a in pf])
        f = float(np.interp(ARCO, _LS, _PH))
        av = Vector((0, -math.sin(f), math.cos(f))) * 2.2
        N = [[tuple(Vector(p) + av) for p in L] for L in N]
        volta = lambda L: list(L[0]) + list(reversed(L[1]))                   # noqa: E731
        a, b = volta(A), volta(N)
        uvv = lambda p: (p[1], p[2])                                         # noqa: E731
        for i in range(len(a) - 1):
            j = i + 1
            M.f("lam", (a[i], a[j], b[j], b[i]), [uvv(p) for p in (a[i], a[j], b[j], b[i])], "costas", "ponta", "ponta" + str(i < 5) + str(i == 5), "ferro",
                [(ARCO, 3)] * 4)
        M.f("lam", (a[-1], a[0], b[0], b[-1]), ((0, 0), (0, 2), (2, 2), (2, 0)), "costas", "ponta", "ponta_c", "ferro", [(ARCO, 0)] * 4)
        M.f("lam", b, [(p[0], p[1]) for p in b], "costas", "ponta", "ponta_f", "ferro", [(ARCO, 3)] * len(b))
    else:
        q = [A[0][0], A[0][1], A[0][2], A[1][1], A[1][0]]
        M.f("lam", q, [(p[0], p[1]) for p in q], "costas", "ponta", "ponta_f", "ferro", [(ARCO, 3)] * 5)


def foice(versao="cheia", m=None):
    """A foice de mão: uma malha com `madeira`, `ferro` e `ferro__fio`.
    Atributo `rel`: na lâmina (mm da base ao longo das costas, mm das costas para o fio); no cabo (perímetro, s)."""
    _confere_versao(versao)
    M = B.Malha()
    _cabo_foice(M, versao == "cheia")
    _virola(M, versao == "cheia")
    _lamina(M, versao == "cheia")
    return B.montar(M, "foice", _mats(m, "madeira", "ferro", "ferro__fio"), ZONAS, forte=("lamina",))


# ==========================================================================
# Dedais de cana
# ==========================================================================
#          comprimento, diâmetro, altura do nó, inclinação do corte na ponta e na boca (mm)
DEDAIS = {"medio": (62.0, 23.0, 37.0, 1.6, -.9), "anelar": (58.0, 22.0, 24.0, -1.8, 1.0), "minimo": (48.0, 19.0, 31.0, 1.3, .8)}
PAREDE = 2.0
OSSOS_DEDAIS = {"medio": "mixamorig:LeftHandMiddle2", "anelar": "mixamorig:LeftHandRing2", "minimo": "mixamorig:LeftHandPinky2"}


def _dedal(M, dedo, mt, cheia):
    comp, diam, no, tp, tb = DEDAIS[dedo]
    lados = (10 if dedo == "minimo" else 12) if cheia else 6
    R = diam / 2 / math.cos(math.pi / lados) ** .5            # polígono com a área do círculo
    parte = "dedal_" + dedo
    inv = mt.inverted()
    M.loc[parte] = lambda p: tuple(inv @ Vector(p))
    fase = {"medio": .2, "anelar": .9, "minimo": .5}[dedo]

    def anel(z, r, tilt, irr=0.0):
        out = []
        for k in range(lados):
            a = 2 * math.pi * k / lados + fase
            oval = 1 + .025 * math.cos(2 * a + fase)
            out.append(tuple(mt @ Vector((r * oval * math.sin(a), -r * oval * math.cos(a), z + tilt * math.cos(a - 1) + irr * math.sin(2.3 * k + fase)))))
        return out
    irr = .5 if cheia else 0
    if cheia:
        A = [anel(0, R, tb, irr), anel(comp, R * .985, tp, irr), anel(comp - .2, R - PAREDE, tp, irr),
             anel(0.2, R - PAREDE, tb, irr)]
        A.append(A[0])
        z = ["cana", "cana_corte", "cana_dentro", "cana_corte"]
        g = ["cana", "corte", "dentro", "corte"]
        B.loft(M, parte, A, lambda i, j: z[i], lambda i, j: g[i] + str(i > 1), lambda i, j: parte + ("" if i < 2 else "d" if i == 2 else "b"), "palha__cana",
               comp=[0, comp, comp + 2, 2 * comp + 2, 2 * comp + 4], de=lados // 2)
    else:
        A = [anel(0, R, tb), anel(comp, R, tp)]
        B.loft(M, parte, A, "cana", "cana", parte, "palha__cana", comp=[0, comp], de=lados // 2)
        # a boca vira uma tampa escura (zona cana_dentro)
        M.f(parte, A[1], [(R * math.sin(k * 1.0472), R * math.cos(k * 1.0472)) for k in range(lados)], "cana_dentro", "tampa", parte + "t", "palha__cana")


def _cordao_teto(M, parte, pts, foras, raio, ini=0.0):
    """Cordão deitado sobre a pele: dois lados à vista, aberto embaixo. `foras` = para onde fica o lado de fora."""
    P = [Vector(p) for p in pts]
    ac = B.acumulado([tuple(p) for p in P])
    A = []
    M.fixas.add(parte)
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        n = Vector(foras[i])
        n = (n - n.dot(t) * t).normalized()
        l = t.cross(n)
        A.append([tuple(p + l * raio - n * raio * .6), tuple(p + n * raio * .9), tuple(p - l * raio - n * raio * .6)])
    for i in range(len(A) - 1):
        for j in (0, 1):
            M.f(parte, (A[i][j], A[i][j + 1], A[i + 1][j + 1], A[i + 1][j]),
                ((j * 3 * raio, ini + ac[i]), ((j + 1) * 3 * raio, ini + ac[i]), ((j + 1) * 3 * raio, ini + ac[i + 1]), (j * 3 * raio, ini + ac[i + 1])),
                "cordao", "cordao", parte, "linho")


def _punho_padrao():
    """Volta do cordão para a peça avulsa: deitada na mesa, solta, no mesmo plano dos dedais."""
    out = []
    for k in range(9):
        a = 2 * math.pi * k / 8
        r = 1 + .10 * math.sin(2 * a + .8) + .05 * math.sin(3 * a)
        out.append((Vector((-8, -6 + 30 * r * math.sin(a), -92 + 21 * r * math.cos(a))), Vector((1, .25 * math.sin(a), .25 * math.cos(a)))))
    return out


def _layout():
    """Matrizes (mm) dos três dedais fora da mão: lado a lado, como nos dedos abertos."""
    m = {}
    for dedo, y, z, ang in (("medio", 0, 0, 3), ("anelar", 25.5, -6, -2), ("minimo", 48.5, -17, -8)):
        m[dedo] = Matrix.Translation((0, y - 24, z)) @ Matrix.Rotation(math.radians(ang), 4, "X")
    return m


def dedais(versao="cheia", m=None, matrizes=None, punho=None, pele=None):
    """
    Os três canudos com o cordão, numa malha só (`palha__cana` e `linho`); na leve não há cordão.
    `matrizes` = {dedo: Matrix dedal -> cena, em mm}; `punho` = [(ponto, para fora)] da volta, fechada, em mm.
    `pele(p, n)` = ponto da pele das costas da mão sob `p` (o cordão corre por cima dela). Sem os três, sai arrumado fora da mão. O grupo de vértices de cada canudo tem o nome do osso dele;
    o cordão fica em `mixamorig:LeftHand`. `rel` no canudo = (perímetro, altura).
    """
    _confere_versao(versao)
    cheia = versao == "cheia"
    mats = matrizes or _layout()
    M = B.Malha()
    for d in DEDAIS:
        _dedal(M, d, mats[d], cheia)
    if cheia:
        furo = lambda d, f=.6: mats[d] @ Vector((DEDAIS[d][1] / 2 + f, 0, 5.0))   # nas costas do dedo, junto à boca   # noqa: E731
        fora = {d: (mats[d].to_3x3() @ Vector((1, 0, 0))) for d in DEDAIS}
        baixo = {d: (mats[d].to_3x3() @ Vector((0, 0, -1))) for d in DEDAIS}
        a, b, c = furo("minimo"), furo("anelar"), furo("medio")
        s1 = (a + b) / 2 + (baixo["minimo"] + baixo["anelar"]) * 3.5
        s2 = (b + c) / 2 + (baixo["anelar"] + baixo["medio"]) * 3.2
        _cordao_teto(M, "cordao_a", [a, s1, b, s2, c], [fora["minimo"], fora["anelar"], fora["anelar"], fora["medio"], fora["medio"]], 1.0)
        pun = punho or _punho_padrao()
        k = max(range(len(pun) - 1), key=lambda i: Vector(pun[i][1]).normalized().dot(fora["anelar"])) if punho else 0
        p1, n1 = Vector(pun[k][0]), Vector(pun[k][1])
        mm = (b + p1) / 2 + (fora["anelar"] * 1.5 if punho else Vector((-5, 7, 0)))
        b0, caminho, foras = b + baixo["anelar"] * 1.0, [mm], [fora["anelar"]]
        if pele:                                             # quatro pontos sobre a pele, dos nós dos dedos ao punho
            foras = [fora["anelar"].lerp(n1, t) for t in (.22, .42, .62, .82)]
            caminho = [pele(b0.lerp(p1, t), n) + n * 1.0 for t, n in zip((.22, .42, .62, .82), foras)]
        _cordao_teto(M, "cordao_b", [b0] + caminho + [p1], [fora["anelar"]] + foras + [n1], 1.0, 60)
        _cordao_teto(M, "cordao_c", [q for q, _ in pun], [n for _, n in pun], 1.0, 170)
    ob = B.montar(M, "dedais", _mats(m, *(("palha__cana", "linho") if cheia else ("palha__cana",))), ZONAS)
    for d, osso in OSSOS_DEDAIS.items():
        ob.vertex_groups.new(name=osso).add([i for (p, *_), i in M.idx.items() if p == "dedal_" + d], 1.0, "REPLACE")
    if cheia:
        mao = ob.vertex_groups.new(name="mixamorig:LeftHand")
        for (p, *r), i in M.idx.items():
            if not p.startswith("cordao"):
                continue
            if p == "cordao_a" or (p == "cordao_b" and B.dist(r, b) < 12):       # junto ao dedo, acompanha o dedo
                d = min(DEDAIS, key=lambda d: (Vector(r) - furo(d)).length)
                ob.vertex_groups[OSSOS_DEDAIS[d]].add([i], 1.0, "REPLACE")
            else:
                mao.add([i], 1.0, "REPLACE")
    return ob


def _secoes(V, E, origem, eixo, zs):
    """Pontos (mm) em que as arestas `E` da malha `V` cortam os planos a `zs` mm da origem, ao longo do eixo."""
    s = (V - origem) @ eixo
    out = []
    for z in zs:
        a, b = s[E[:, 0]] - z, s[E[:, 1]] - z
        k = a * b < 0
        t = (a[k] / (a[k] - b[k]))[:, None]
        out.append(V[E[k, 0]] * (1 - t) + V[E[k, 1]] * t)
    return out


def _centro(P):
    """Centro do menor círculo (aproximado) e raio."""
    c = (P.max(0) + P.min(0)) / 2
    for i in range(200):
        d = P - c
        r = np.linalg.norm(d, axis=1)
        c = c + d[r.argmax()] * 0.08 * (1 - i / 220)
    return c, float(np.linalg.norm(P - c, axis=1).max())


def encaixe_dedais(corpo, arm, recuo=2.0):
    """
    Mede a mão esquerda no DESCANSO: (matrizes, punho, folgas mm) para `dedais`. A boca do canudo fica
    `recuo` mm acima da junta 1-2 e o eixo passa pelo meio do dedo, não pelo osso.
    """
    corpo_me = corpo.data
    mw = np.array(corpo.matrix_world)
    V = np.zeros(len(corpo_me.vertices) * 3, np.float64)
    corpo_me.vertices.foreach_get("co", V)
    V = (V.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]) * 1000
    E = np.zeros(len(corpo_me.edges) * 2, np.int64)
    corpo_me.edges.foreach_get("vertices", E)
    E = E.reshape(-1, 2)
    nomes = {g.index: g.name for g in corpo.vertex_groups}
    dono = np.array([nomes[max(v.groups, key=lambda g: g.weight).group] if v.groups else "" for v in corpo_me.vertices])
    aw = arm.matrix_world
    mats, folga = {}, {}
    mao = arm.data.bones["mixamorig:LeftHand"]
    dir_mao = (aw.to_3x3() @ (mao.tail_local - mao.head_local)).normalized()
    ind, mind = (Vector(aw @ arm.data.bones[f"mixamorig:LeftHand{f}1"].head_local) for f in ("Index", "Pinky"))
    polegar = (ind - mind).normalized()                      # do mínimo para o indicador
    costas_mao = dir_mao.cross(polegar).normalized()
    if costas_mao.z < 0:                                     # T-pose, palma para baixo
        costas_mao.negate()
    for d, osso in OSSOS_DEDAIS.items():
        f = osso[:-1]
        a = Vector(aw @ arm.data.bones[f + "2"].head_local) * 1000
        t = Vector(aw @ arm.data.bones[f + "3"].tail_local) * 1000
        ax = np.array((t - a).normalized())
        sel = np.isin(dono, [f + k for k in "1234"])
        El = E[sel[E[:, 0]] & sel[E[:, 1]]]
        comp, diam = DEDAIS[d][:2]
        ate = (t - a).length
        zs = np.arange(recuo, ate * .9, 3.0)
        for _ in range(3):                                   # reta pelos centros das seções
            C = [(_centro(P)) for P in _secoes(V, El, np.array(a), ax, zs) if len(P) > 4]
            c = np.array([q[0] for q in C])
            m0 = c.mean(0)
            ax = np.linalg.svd(c - m0)[2][0]
            ax *= np.sign(ax @ np.array(t - a))
        o = m0 + ax * ((np.array(a) - m0) @ ax + recuo)
        P = np.concatenate([p for p in _secoes(V, El, o, ax, np.arange(.5, comp, 2.0)) if len(p)]) - o
        r = np.linalg.norm(P - (P @ ax)[:, None] * ax, axis=1)
        folga[d] = round(diam / 2 - PAREDE - float(r.max()), 1)
        z = Vector(ax)
        x = (costas_mao - costas_mao.dot(z) * z).normalized()
        mt = Matrix((x, z.cross(x), z)).transposed().to_4x4()
        mt.translation = Vector(o)
        mats[d] = mt
    # volta do punho: seção do antebraço 6 mm atrás da junta, pelo contorno convexo, 1 mm fora da pele
    h = Vector(aw @ mao.head_local) * 1000
    sel = np.isin(dono, ["mixamorig:LeftHand", "mixamorig:LeftForeArm"])
    P = _secoes(V, E[sel[E[:, 0]] & sel[E[:, 1]]], np.array(h), np.array(dir_mao), [-6.0])[0]
    lado = dir_mao.cross(costas_mao)
    c = (P.max(0) + P.min(0)) / 2
    volta = []
    for k in range(9):
        an = 2 * math.pi * k / 8
        n = costas_mao * math.cos(an) + lado * math.sin(an)
        r = max((np.array(P) - c) @ np.array(n)) * 1.05 + .8
        volta.append((Vector(c) + n * r, n))
    return mats, volta, folga


def dedais_na_mao(versao, corpo, arm, m=None):
    """Dedais já no lugar (descanso) e presos: canudo 100% na falange 2, cordão no dedo mais próximo ou na mão."""
    mats, punho, folga = encaixe_dedais(corpo, arm)
    dg = bpy.context.evaluated_depsgraph_get()
    arvore = BVHTree.FromObject(corpo, dg)
    inv = corpo.matrix_world.inverted()

    def pele(p, n):
        a = arvore.ray_cast(inv @ ((p + n * 40) / 1000), (inv.to_3x3() @ -n).normalized())[0]
        return (corpo.matrix_world @ a) * 1000 if a is not None else p
    ob = dedais(versao, m, mats, punho, pele)
    print("[constanca] folga do dedo no canudo (mm; negativo = entra na cana):", folga)
    ob.modifiers.new("Armature", "ARMATURE").object = arm
    ob.parent = arm
    ob.matrix_parent_inverse = arm.matrix_world.inverted()
    return ob


# ==========================================================================
# Chapéu de palha
# ==========================================================================
ABA_R, COPA_A, COPA_B, COPA_H, ESP_PALHA = 168.0, 85.0, 98.0, 70.0, 4.0
TRANCA = 12.0


def _aba(t, th):
    """(raio, z) da face de cima da aba: `t` de 0 (copa) a 1 (borda); th = 0 na frente (-Y), 90° = +X."""
    r0 = 1 / math.hypot(math.sin(th) / COPA_A, math.cos(th) / COPA_B)
    fim = 1.3 * math.sin(4 * th + .7) + .9 * math.sin(7 * th + 2)
    k = math.remainder(th - 2.5, 2 * math.pi)                # onde a última volta da trança acaba
    fim -= 5.0 * float(B.suave(0, .30, k)) * float(B.suave(1.5, .30, k))
    r = r0 + (ABA_R + fim - r0) * t
    cai = 6.5 + 5.5 * math.cos(th) - 1.5 * math.cos(2 * th - 1)              # 12° na frente, 1 a 5 atrás
    onda = 3.6 * math.sin(3 * th + .5) + 2.0 * math.sin(5 * th + 2.1)
    return r, -(r - r0) * math.tan(math.radians(cai)) + onda * t * t


def _copa(e, z, th):
    """Ponto da copa: escala da elipse, altura; um pouco torta, com o alto amassado."""
    b = 1.6 * math.sin(2 * th + 1) * z / COPA_H
    return ((COPA_A * e + b) * math.sin(th) + 1.5 * z / COPA_H, -(COPA_B * e + b) * math.cos(th) + 2 * z / COPA_H,
            z + (1.4 * math.sin(th * 2 + .6) - .8) * float(B.suave(45, 66, z)))


def _polar(r, z, th):
    return (r * math.sin(th), -r * math.cos(th), z)


def chapeu(versao="cheia", m=None, cordao=None, com_cordao=True):
    """
    Chapéu que veste a cabeça: copa oval 170 × 196 (162 × 188 por dentro), aba Ø 336. Uma malha: `palha` e `linho`.
    `cordao` = pontos (mm, no referencial do chapéu) do lado direito, por baixo do queixo, ao esquerdo
    (+X, onde vai o nó); padrão: medido no rosto dela. `rel` na palha = (ângulo, mm do centro pela trança).
    """
    _confere_versao(versao)
    cheia = versao == "cheia"
    M = B.Malha()
    n = 40 if cheia else 18
    ths = [2 * math.pi * k / n for k in range(n)]
    e_ = ESP_PALHA
    copa = [(.42, 69.6), (.76, 67.6), (.925, 61.5), (.985, 47), (1.0, 22), (1.03, 1.5)] if cheia else [(.80, 68), (.97, 52), (1.03, 1)]
    abat = [.30, .66, 1.0] if cheia else [.5, 1.0]
    PA = "palha"
    # v = distância do centro medida pela superfície (na frente), para a trança
    linhas = [("copa", [_copa(e, z, t) for t in ths]) for e, z in copa]
    linhas += [("aba", [_polar(*_aba(t, th), th) for th in ths]) for t in abat]
    v = [B.dist(linhas[0][1][0], (1.5, 2, 69))]
    for a, b in zip(linhas, linhas[1:]):
        v.append(v[-1] + float(np.mean([B.dist(p, q) for p, q in zip(a[1], b[1])])))

    def pele(A, C, va, vc, zona, grupo, ilha, uv, dens=1.0):
        for j in range(n):
            k = (j + 1) % n
            t0, t1 = ths[j], ths[j] + 2 * math.pi / n
            q = (A[j], A[k], C[k], C[j])
            M.f("chapeu", q, uv(A, C, j, k, va, vc), zona, grupo, ilha(j) if callable(ilha) else ilha, PA,
                [(t0, va), (t1, va), (t1, vc), (t0, vc)], dens)

    plano = lambda A, C, j, k, va, vc: [(p[0], p[1]) for p in (A[j], A[k], C[k], C[j])]              # noqa: E731

    def disco(A, C, j, k, va, vc):                           # achata sem encolher: o raio é o comprimento da superfície
        g = lambda i, w: (w * math.sin(ths[j] + 2 * math.pi / n * i), -w * math.cos(ths[j] + 2 * math.pi / n * i))   # noqa: E731
        return [g(0, va), g(1, va), g(1, vc), g(0, vc)]
    rm = (COPA_A + COPA_B) / 2
    tira = lambda A, C, j, k, va, vc: [(rm * 2 * math.pi / n * (j + i), w) for i, w in ((0, va), (1, va), (1, vc), (0, vc))]  # noqa: E731
    nt = 3 if cheia else 1                                   # anéis no disco de cima
    centro = (1.5, 2.0, 68.4)
    for j in range(n):
        k, t0 = (j + 1) % n, ths[j]
        q = (linhas[0][1][j], linhas[0][1][k], centro)
        t1 = t0 + 2 * math.pi / n
        M.f("chapeu", q, ((v[0] * math.sin(t0), -v[0] * math.cos(t0)), (v[0] * math.sin(t1), -v[0] * math.cos(t1)), (0, 0)),
            "copa", "copa", "alto", PA, [(t0, v[0]), (t1, v[0]), ((t0 + t1) / 2, 0)])
    nc = len(copa)
    for i in range(len(linhas) - 1):
        z, uvf = linhas[i + 1][0], disco if i + 1 < nt else tira if i + 1 < nc else plano
        ilha = "alto" if i + 1 < nt else (lambda j: f"lado{2 * j // n}") if i + 1 < nc else (lambda j: f"aba{2 * j // n}")
        pele(linhas[i][1], linhas[i + 1][1], v[i], v[i + 1], z, "copa" if i + 1 < nc else "aba", ilha, uvf)
    # borda, lado de baixo e por dentro
    fora = linhas[-1][1]
    baixo = [_polar(_aba(1, th)[0] - 1.2, _aba(1, th)[1] - e_ * .8, th) for th in ths]
    pele(fora, baixo, v[-1], v[-1] + e_, "aba_borda", "aba", lambda j: f"aba{2 * j // n}",
         lambda A, C, j, k, va, vc: [_mais(A[j], 0), _mais(A[k], 0), _mais(C[k], e_ + 1), _mais(C[j], e_ + 1)])
    rec = [(baixo, v[-1])]
    vi = v[nc - 1]
    if cheia:
        rec.append(([_polar(_aba(.5, th)[0], _aba(.5, th)[1] - e_, th) for th in ths], (v[-1] + vi) / 2))
    rec.append(([_copa(.98, -e_ + 1, th) for th in ths], vi))
    for a, b in zip(rec, rec[1:]):
        pele(a[0], b[0], a[1], b[1], "palha_dentro", "baixo", lambda j: f"baixo{2 * j // n}", plano, .6)
    dentro = [(_copa_anel(ths, .94, 45), vi - 46)] if cheia else []
    dentro.append((_copa_anel(ths, .84, 63.0), vi - 66))
    ant = rec[-1]
    for d in dentro:
        pele(ant[0], d[0], ant[1], d[1], "palha_dentro", "dentro", "dentro", tira, .4)
        ant = d
    M.f("chapeu", ant[0], [(p[0], p[1]) for p in ant[0]], "palha_dentro", "dentro", "dentro_alto", PA, [(t, 60) for t in ths], .4)
    if cheia:                                                # pontas de palha que escapam da borda
        for i, th in enumerate((.35, .9, 1.22, 1.9, 2.52, 2.62, 3.3, 3.75, 4.3, 4.8, 5.05, 5.7)):
            r, z = _aba(1, th)
            comp = 8 + 8 * abs(math.sin(i * 2.3))
            d = th + (1.12 + .22 * math.sin(i * 1.7)) * (1 if i % 4 else -1)       # quase rente à borda, no sentido da trança
            base = Vector(_polar(r - 1.5, z - 1.6, th))
            ponta = base + Vector((math.sin(d), -math.cos(d), .25 * math.sin(i * 3.1))) * (comp + 1.5)
            t, up = Vector((math.cos(th), math.sin(th), 0)), Vector((0, 0, 1))
            c = [base + t * 1.0 - up * .8, base - t * 1.0 - up * .8, base + up * 1.0]
            B_ = [tuple(p) for p in c]
            for q in range(3):
                M.f(f"pt{i}", (B_[q], B_[(q + 1) % 3], tuple(ponta)), ((-1, 0), (1, 0), (0, comp + 1.5)), "ponta_solta", f"pt{i}{q}", f"pt{i}{q}", PA,
                    [(th, v[-1])] * 3)
    if com_cordao:
        _cordao_chapeu(M, cordao or cordao_padrao(), cheia)
    return B.montar(M, "chapeu", _mats(m, *(("palha", "linho") if com_cordao else ("palha",))), ZONAS)


def _mais(p, d):
    r = math.hypot(p[0], p[1])
    return (p[0] * (1 + d / r), p[1] * (1 + d / r))


def _copa_anel(ths, e, z):
    return [_copa(e, z, th) for th in ths]


# meia largura do rosto + lenço, por distância do chapéu ao queixo (medido na cabeça do design, + 9 mm)
_ROSTO = [(0, 78), (8, 77.5), (45, 77), (90, 74.5), (120, 72), (143, 66), (163, 58), (180, 46), (194, 25), (199, 0)]
_QUEIXO = Vector((0, -61, -194)).normalized()


def cordao_padrao(pontos=None):
    """Do lado direito (-X), por baixo do queixo, ao esquerdo. Justo no rosto, sem furar o lenço."""
    R = pontos or _ROSTO
    P = [(-x, d) for d, x in R] + [(x, d) for d, x in reversed(R[:-1])]
    return [tuple(Vector((x, 0, -2)) + _QUEIXO * d) for x, d in P]


def _cordao_chapeu(M, pts, cheia):
    r = 2.0
    if not cheia:
        k = [0, 3, 6, len(pts) // 2, len(pts) - 7, len(pts) - 4, len(pts) - 1]
        A = B.tubo_no_caminho([pts[i] for i in k], r * 1.2, 3)
        B.loft(M, "cordao", A, "cordao", "cordao", "cordao", "linho")
        return
    A = B.tubo_no_caminho(pts, r, 4)
    B.loft(M, "cordao", A, "cordao", "cordao", lambda i, j: f"cordao{i * 2 // (len(A) - 1)}", "linho")
    # nó à esquerda, na altura da mandíbula: um laço apertado e duas pontas que caem na vertical
    i = next(k for k in range(len(pts) - 1, 0, -1) if pts[k][2] < pts[-1][2] - 145)
    c = Vector(pts[i])
    t = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
    f = Vector((1, -.55, 0)).normalized()
    f = (f - f.dot(t) * t).normalized()
    q = t.cross(f)
    volta = [c + q * (4.4 * math.cos(a)) + f * (1.2 + 3.2 * math.sin(a)) + t * (2.2 * math.sin(a * .5)) for a in (2 * math.pi * k / 7 for k in range(8))]
    A = B.tubo_no_caminho([tuple(p) for p in volta], 2.1, 4)
    B.loft(M, "no", A, "no", "no", "no", "linho")
    for s, comp, ab in ((1, 34, .30), (-1, 26, -.22)):
        p0 = c + f * 3.0
        cam = [p0, p0 + f * 3.4 + Vector((0, ab * 14, -5)), p0 + f * 3.6 + Vector((0, ab * 26, -comp * .55)), p0 + f * 2.2 + Vector((0, ab * 28, -comp))]
        A = B.tubo_no_caminho([tuple(p) for p in cam], [1.9, 1.9, 1.8, 2.5], 4)
        nome = f"ponta{s}"
        B.loft(M, nome, A, "cordao", "cordao", nome, "linho")
        B.tampa(M, nome, A[-1], "cordao", "fim", nome + "f", "linho", (1, 0, 0), (0, 1, 0))


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final)
# ==========================================================================

def _novo(c):
    N = len(c["loc"])
    return np.zeros((N, 3), np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)


def pintor_foice(c):
    d = carregar_design(AQUI)["cores_pintadas"]
    loc, zona, mat = c["loc"], c["zona"], c["mat"]
    Z = ZONAS
    cor, rug, met, h = _novo(c)
    w = mat == "madeira"
    L = loc[w]
    s = L[:, 2] + ORIGEM_S
    tom, rel = B.veio(L, 7, 2.8, 20)
    pega = np.clip(B.suave(4, 26, s) * B.suave(118, 94, s) * (0.8 + 0.25 * B.ruido(L, 24, 9, 3)), 0, 1)
    base = B.tinta(np.broadcast_to(B.lin(d["madeira"]["base"]), (len(L), 3)), B.lin(d["madeira"]["pega"]) * .78, pega)
    base = base * (1 + .18 * tom + .10 * B.ruido(L, 30, 5, 3))[:, None]
    base *= (1 - .40 * B.suave(119, 126, s))[:, None]
    base[zona[w] == Z["cabo_ponta"]] *= .78
    base[zona[w] == Z["talho"]] = B.lin("#5A3F26") * .8
    cor[w], rug[w] = base, np.clip(.78 - .33 * pega + .05 * tom, .4, .9)
    h[w] = rel * (1 - .7 * pega) + .08 * B.ruido(L, 9, 8, 2)

    f = ~w
    L, l, wd = loc[f], c["rel"][f][:, 0], c["rel"][f][:, 1]
    mart, borda = B.martelado(L, 12, .40, 17)
    fino, mancha = B.ruido(L, 1.8, 31, 3), B.ruido(L, 26, 33, 4)
    W = np.interp(l / ARCO, [0, .08, .5, .8, .93, 1], [26, 26.5, 32, 24, 14, 8])
    do_fio = W - wd                                          # mm a partir do gume
    escuro = np.clip(.25 + .45 * mancha + .15 * borda + .5 * B.suave(40, -20, l) + .10 * fino, 0, 1)
    C = B.tinta(np.broadcast_to(B.lin(d["ferro"]["corpo"]), (len(L), 3)), B.lin("#4C4A4A"), .7 * escuro)
    R = .34 + .14 * escuro + .03 * fino
    H = mart * .9 + .03 * fino
    perto = B.suave(17, 8, do_fio) * (l > RICASSO)           # onde a pedra sobe do fio para o corpo
    risco = B.ruido(np.stack([l, do_fio * 1.0, L[:, 0]], -1), .8, 51, 2, (26, 1, 1))
    C = B.tinta(C, B.lin("#A3A5A7"), .6 * perto)
    R, H = R - .08 * perto, H * (1 - .7 * perto) + .02 * perto * risco
    nv = zona[f] == Z["nervura"]
    C = B.tinta(C, B.lin("#A3A5A7"), .35 * nv)               # a nervura roça no molho e fica clara
    R -= .05 * nv
    vi = (zona[f] == Z["virola"]) | (zona[f] == Z["virola_borda"])
    C[vi] = B.tinta(np.broadcast_to(B.lin(d["ferro"]["virola"]), (vi.sum(), 3)), B.lin("#3E3A38"), np.clip(.35 + .6 * mancha[vi] + .3 * borda[vi], 0, 1))
    R[vi], H[vi] = .46 + .08 * mancha[vi], mart[vi] * .7
    fi = mat[f] == "ferro__fio"
    C[fi] = B.lin(d["ferro"]["fio"]) * (1 + .04 * risco[fi])[:, None]
    dente = np.abs(((l + .55 * do_fio) / 1.2) % 1 - .5) * 2                   # dente fino de 1,2, já gasto
    vivo = np.clip(.45 + .8 * B.ruido(L, 22, 77, 3), 0, 1) * B.suave(2.4, .6, do_fio)
    R[fi] = .17 + .04 * risco[fi] + .05 * vivo[fi]
    v = np.clip(do_fio / FIO_CLARO, 0, 1)                    # bisel levemente abaulado: afiado à mão
    H[fi] = (.012 * risco + .05 * dente * vivo + .13 * 4 * v * (1 - v) + .12 * B.ruido(L, 22, 57, 2))[fi]
    cor[f], rug[f], met[f], h[f] = C, R, np.where(vi, .95, 1.0), H
    return np.clip(cor, 0, 1), np.clip(rug, .1, .95), met, h


def linho(rel, loc, d):
    """Cordão de linho torcido: `rel` = (perímetro, comprimento)."""
    t = ((rel[:, 1] * .55 + rel[:, 0]) / 2.6) % 1
    perna = np.sin(np.pi * t)
    m = B.ruido(loc, 9, 81, 3)
    cor = B.tinta(np.broadcast_to(B.lin(d["base"]), (len(rel), 3)), B.lin(d["dobra"]) * .8, np.clip(.9 - 1.1 * perna + .2 * m, 0, 1))
    return cor, np.full(len(rel), .92, np.float32), .5 * perna


def pintor_dedais(c):
    d = carregar_design(AQUI)["cores_pintadas"]
    loc, zona, rel = c["loc"], c["zona"], c["rel"]
    cor, rug, met, h = _novo(c)
    pal = d["palha"]
    li = c["mat"] == "linho"
    if li.any():
        cor[li], rug[li], h[li] = linho(rel[li], loc[li], d["linho"])
    k = ~li
    L, z = loc[k], loc[k][:, 2]
    r = np.hypot(L[:, 0], L[:, 1])
    fibra = B.ruido(L, 1.0, 5, 2, (1, 1, 30))
    m = B.ruido(L, 22, 6, 3, (1, 1, 1.6))
    base = np.broadcast_to(B.lin(pal["cana"]), (len(L), 3)) * (1 + .07 * fibra + .13 * m)[:, None]
    H = .05 * fibra
    R = .42 + .05 * m + .03 * fibra
    # cada canudo tem o nó na sua altura
    dedo = _qual_dedo(c)[k]
    no = np.array([DEDAIS[n][2] for n in DEDAIS])[dedo]
    comp = np.array([DEDAIS[n][0] for n in DEDAIS])[dedo]
    dz = z - no - .5 * np.sin(np.arctan2(L[:, 1], L[:, 0]) * 2)
    anel = np.exp(-(dz / 1.3) ** 2)
    risca = np.exp(-((dz + 2.4) / .55) ** 2)
    base = B.tinta(base, B.lin(pal["cana_no"]), np.clip(.75 * anel + .35 * np.exp(-(dz / 5) ** 2), 0, 1))
    base = B.tinta(base, B.lin("#6B5330"), .75 * risca)
    H = H + .9 * anel - .45 * risca
    # riscos da foice do lado do polegar (-Y), rasos e atravessados
    ang = np.arctan2(L[:, 0], -L[:, 1])                      # 0 = lado do polegar, 90° = costas da mão
    lado_pol = B.suave(.95, .35, np.abs(ang))
    for i in range(7):
        z0, inc, g = 10 + (i * 17.3) % 46, .5 * math.sin(i * 2.1), .55 + .45 * abs(math.sin(i * 1.3))
        v = np.clip(1 - np.abs(z - z0 - ang * 11 * inc) / .45, 0, 1) * lado_pol * g * (z < comp - 3)
        H, base = H - .28 * v, B.tinta(base, B.lin("#8A7146"), .55 * v)
    # os três talhos do irmão, nas costas do dedo, perto da boca
    a2 = np.arctan2(L[:, 1], L[:, 0])                        # 0 = costas
    for i, z0 in enumerate((11.5, 15.0, 18.0)):
        folha = np.clip(1 - (np.abs(a2 - (.05, -.04, .02)[i]) / (.62, .7, .58)[i]) ** 2, 0, 1)
        v = np.clip(1 - np.abs(z - z0 - a2 * (.8, -.7, 1.0)[i]) / np.maximum(.9 * folha, .05), 0, 1) * folha
        H, base = H - .8 * v, B.tinta(base, B.lin("#5A4224"), .85 * v)
    den, ct = zona[k] == ZONAS["cana_dentro"], zona[k] == ZONAS["cana_corte"]
    fundo = B.suave(comp, comp - 16, z)
    base[den] = (B.tinta(np.broadcast_to(B.lin("#B59C68"), (len(L), 3)), B.lin("#3B2C1A"), fundo))[den]
    raio = np.array([DEDAIS[n][1] / 2 for n in DEDAIS])[dedo]
    boca = den & (r < raio - PAREDE - .8)                    # leve: a tampa vira um furo escuro com a parede em volta
    base[boca] = B.lin("#33261A")
    base[den & ~boca & (len(c["ob"].data.polygons) < 60)] = B.lin("#DCCB9E")
    base[ct] = (B.lin("#DCCB9E") * (1 + .16 * B.ruido(L, .9, 12, 2))[:, None])[ct]
    R[den], R[ct], H[den], H[ct] = .85, .80, 0, .10 * B.ruido(L, .9, 12, 2)[ct]
    base *= (1 - .22 * B.suave(8, 0, z))[:, None]            # encardido do lado da mão
    cor[k], rug[k], h[k] = base, R, H
    return np.clip(cor, 0, 1), np.clip(rug, .3, .95), met, h


def _qual_dedo(c):
    """Índice do dedal de cada texel, pelo grupo de vértices da face."""
    ob = c["ob"]
    g = {ob.vertex_groups[o].index: i for i, o in enumerate(OSSOS_DEDAIS.values())}
    por_v = [next((g[x.group] for x in v.groups if x.group in g), 0) for v in ob.data.vertices]
    return np.array([por_v[p.vertices[0]] for p in ob.data.polygons])[c["face"]]


def _trama_palha(th, v, loc):
    """Trança de 12 costurada em espiral: (tom -1 a 1, altura mm, sombra 0–1 da emenda entre voltas)."""
    x = v / TRANCA - th / (2 * np.pi)
    volta = np.floor(x)
    f = x - volta                                            # 0 = lado de dentro da trança, 1 = de fora
    phi = 2 * np.pi * volta + th
    # comprimento ao longo da espiral; o raio cresce no disco, para na copa e volta a crescer na aba
    tab_phi = np.linspace(-7, 2 * np.pi * 21, 5000)
    vc = (tab_phi / (2 * np.pi) + .5) * TRANCA
    r = np.interp(vc, [0, 88, 160, 238, 268], [2, 90, 92, 168, 178])
    s = np.interp(phi, tab_phi, np.cumsum(r) * (tab_phi[1] - tab_phi[0]))
    y = np.abs(2 * f - 1)
    lado = f > .5
    a = s / 6.2 + .95 * y + .5 * lado                        # espinha: os cinco colmos dobram na beira
    q = np.floor(a)
    g = a - q
    colmo = np.sin(np.pi * np.clip(g, 0, 1)) ** .6
    acaso = np.modf(np.abs(np.sin(q * 12.9898 + volta * 78.233 + lado * 37.7)) * 43758.5453)[0]
    fibra = B.ruido(np.stack([a * 6.2, y * 6, volta * 5], -1), .8, 91, 2, (1, 8, 1))
    # cada volta entra por baixo da anterior: desce em rampa e cai no fim
    degrau = 1.7 * (1 - f) * 1.0 + .3
    cai = B.suave(.0, .09, f)
    alt = degrau * cai + .55 * colmo * B.suave(1.0, .82, y) + .05 * fibra
    sombra = 1 - B.suave(.0, .16, f) * B.suave(1.0, .93, f)
    return .8 * (acaso - .5) * 2 + .25 * fibra, alt, np.clip(.85 * sombra + .55 * (1 - colmo), 0, 1), f


def pintor_chapeu(c):
    d = carregar_design(AQUI)["cores_pintadas"]
    loc, zona, rel = c["loc"], c["zona"], c["rel"]
    cor, rug, met, h = _novo(c)
    li = c["mat"] == "linho"
    if li.any():
        cor[li], rug[li], h[li] = linho(rel[li], loc[li], d["linho"])
    k = ~li
    L, pal = loc[k], {a: B.lin(b) for a, b in d["palha"].items()}
    tom, alt, sombra, _ = _trama_palha(rel[k][:, 0], rel[k][:, 1], L)
    m = B.ruido(L, 60, 5, 3)
    base = B.tinta(np.broadcast_to(pal["meio"], (len(L), 3)), pal["alto"], np.clip(.35 + .55 * tom + .3 * m, 0, 1))
    base = base * (1 + .10 * np.minimum(tom, 0))[:, None]
    base = B.tinta(base, pal["sombra"], np.clip(.80 * sombra + .25 * np.clip(-m, 0, 1), 0, 1))
    r = np.hypot(L[:, 0], L[:, 1])
    base *= (1 - .22 * np.exp(-((r - 95) / 9) ** 2) * (L[:, 2] < 14))[:, None]    # suor e pó no pé da copa
    z = zona[k]
    den = z == ZONAS["palha_dentro"]
    base[den] *= .80
    bd = (z == ZONAS["aba_borda"]) | (z == ZONAS["ponta_solta"])
    base[bd] = B.tinta(base, pal["alto"], .45)[bd]
    alt = np.where(bd, .5 * alt, alt)
    cor[k], rug[k], h[k] = base, np.clip(.60 + .22 * sombra - .03 * tom, .5, .9), alt
    return np.clip(cor, 0, 1), rug, met, h


PROPS = {"foice": (foice, pintor_foice, 1024, "sec_arma"), "dedais": (dedais, pintor_dedais, 512, "falange 2 de cada dedo"),
         "chapeu": (chapeu, pintor_chapeu, 1024, "mixamorig:Head")}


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
        props_folha.constanca(sys.modules["__main__"], AQUI, [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    for nome in PROPS:
        for v, arq in (("cheia", nome), ("leve", nome + "_leve")):
            preparar_cena()
            o = pintado(nome, v)
            B.exportar(o, AQUI / "props" / f"{arq}.glb")
            print(f"[constanca] {arq}: {o['triangulos']} triângulos, {B.conferir(o)}")
