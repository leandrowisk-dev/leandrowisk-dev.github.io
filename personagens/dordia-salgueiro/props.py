"""Props da Dórdia Salgueiro (setor Props): prato de barro com a vela, chama, colar das nove casas e matraca atada. Ver props.md.

    import props
    pr, ch = props.prato_e_vela("cheia"), props.chama("cheia")   # ou "leve"
    props.posicionar(pr, arm, "sec_prato"); props.posicionar(ch, arm, "sec_chama")
    co = props.colar("cheia", caminho=[...])                     # já traz os grupos `mixamorig:Neck` e `sec_colar`
    ma = props.matraca("cheia"); props.posicionar(ma, arm, "mixamorig:Hips", props.matriz_matraca())

Referenciais (metros), todos com +Z para cima no mundo e -Y para a frente:
  PRATO: origem = centro da palma ESQUERDA (`sec_prato`); o fundo do prato fica 12 acima.
  CHAMA: origem = pivô `sec_chama`, no pavio: PIVO_CHAMA no referencial do prato.
  COLAR: origem = pivô `sec_colar`, (0, -120, 1290) no mundo.
  MATRACA: origem = meio do cinto onde as laçadas prendem; -Y = para fora da anca.

Sem metal. Rodar `python3 props.py` regrava props/*.glb; `python3 props.py folha` regrava props.png.
"""
import math
import pathlib
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
import props_base as B                                                       # noqa: E402
from blender_lib import carregar_design, material                            # noqa: E402

# ==========================================================================
# Medidas do design (mm)
# ==========================================================================
FUNDO, PRATO_R, PRATO_H, PAREDE = 12.0, 65.0, 22.0, 5.0          # o fundo fica 12 acima da palma; a borda chega a z 34
LASCA_G, LASCA = -62.0, 12.0                                     # onde está a lasca (graus, 0 = +X) e a largura dela
VELA_R, VELA_TOPO, TORTA = 14.0, 86.0, 4.0                       # 52 de vela à mostra acima da borda
PAVIO, CHAMA = 8.0, (18.0, 40.0)
POCA_R = 35.0


def _eixo_vela(z):
    """Centro da vela na altura z: torta 4 graus, para +X e um pouco para trás."""
    k = math.tan(math.radians(TORTA)) * (z - 17)
    return -2.0 + k * .86, 1.0 + k * .5


PIVO_CHAMA = (*_eixo_vela(90), 90.0)                             # mm, no referencial do prato: 4 abaixo da ponta do pavio
PIVO_COLAR = (0.0, -120.0, 1290.0)                               # mundo, T-pose

# colar: altura, feitio e marca de cada tabuinha, da mais alta do lado direito até à última do fundo
MARCAS = ("escada", "garfo", "roda", "riscos", "casa", "lua", "seta", "xis", "pente")
#           altura, largura em cima, no meio, em baixo, bico (mm que o meio de baixo desce), canto cortado, inclinação (graus)
TABUAS = ((46, 25, 26, 25, 0, 4, 5), (52, 22, 25, 26, 2, 5, -7), (42, 26, 26, 24, 3, 7, 9), (50, 24, 26, 22, 0, 3, -5), (54, 21, 26, 26, 0, 6, 6),
          (44, 26, 25, 21, 5, 4, -8), (48, 23, 26, 25, 0, 5, 7), (40, 26, 26, 26, 2, 8, -2), (51, 25, 24, 26, 0, 3, -7))
ESP_T, CORDEL_R = 6.0, 2.0
PASSO_T, FUNDO_T = 47.0, 31.0                                    # distância entre tabuinhas no lado direito e no fundo

TABUA, BATENTE = (210.0, 95.0, 16.0), 120.0

ZONAS = {"barro": 0, "barro_dentro": 1, "borda": 2, "lasca": 3, "poca": 5, "vela": 6, "vela_topo": 7, "escorrido": 8, "pavio": 9, "chama": 12,
         "cordel": 16, "laco": 17, "tabua": 20, "tabua_costas": 21, "tabua_beira": 22, "furo": 23,
         "matraca": 30, "matraca_topo": 31, "cabo": 32, "batente": 33, "batente_topo": 34, "tira": 35, "tira_no": 36, "lacada": 37}
SUPERFICIES = {"barro": ("#A8694A", 0.78, 0.0), "cera": ("#D9C48E", 0.36, 0.0), "chama": ("#FFC766", 1.0, 0.0), "madeira": ("#B98F5C", 0.66, 0.0),
               "madeira__matraca": ("#7B5E41", 0.62, 0.0), "linho__cordel": ("#A89B7E", 0.88, 0.0)}
EMISSAO = 1.2                                                    # 4,0 (design) estoura e a chama sai branca; ver props.md


def _mats(m, *chaves):
    m = m or {}
    return {k: m.get(k) or material(k, *SUPERFICIES[k]) for k in chaves}


def _confere_versao(v):
    if v not in ("cheia", "leve"):
        raise ValueError(f"versao = {v!r}: use 'cheia' ou 'leve'")


def posicionar(ob, arm, osso, mt=None):
    """Prende 100% em `osso`, no descanso. Sem `mt`: a cabeça do osso, com os eixos do mundo (é o caso do prato e da chama)."""
    if mt is None:
        mt = Matrix.Translation((arm.matrix_world @ arm.data.bones[osso].matrix_local).translation)
    return B.prender_no_osso(ob, arm, osso, mt)


def matriz_prato(palma_mm=(145, -320, 1000)):
    return Matrix.Translation(Vector(palma_mm) / 1000)


def matriz_chama(palma_mm=(145, -320, 1000)):
    return Matrix.Translation((Vector(palma_mm) + Vector(PIVO_CHAMA)) / 1000)


def matriz_matraca(cinto_mm=(-160, -10, 970), para_fora=(-1, -.18, 0), tomba=13.0):
    """No quadril direito, encostada ao cinto; `tomba` = graus que a ponta de baixo vai para trás."""
    f = Vector(para_fora)
    f.z = 0
    y = -f.normalized()
    z = Vector((0, 0, 1))
    x = y.cross(z)
    mt = Matrix((x, y, z)).transposed().to_4x4()
    s = 1 if x.y < 0 else -1                                 # a ponta de baixo para +Y do mundo
    mt = mt @ Matrix.Rotation(math.radians(tomba) * s, 4, "Y")
    mt.translation = Vector(cinto_mm) / 1000
    return mt


def _aro(cx, cy, z, r, n, fase=0.0, f=None):
    return [(cx + r * (f(a) if f else 1) * math.cos(a), cy + r * (f(a) if f else 1) * math.sin(a), z) for a in (2 * math.pi * k / n + fase for k in range(n))]


# ==========================================================================
# Prato e vela
# ==========================================================================
#            raio, z a partir do fundo, zona do anel até ao seguinte
_PERFIL = [(41.0, 0.0, "barro"), (56.0, 11.5, "barro"), (61.5, 17.0, "borda"), (65.0, 19.6, "borda"), (64.2, 22.0, "borda"),
           (59.0, 20.6, "barro_dentro"), (50.0, 9.0, "barro_dentro"), (41.0, 5.0, "barro_dentro")]


def prato_e_vela(versao="cheia", m=None):
    """Prato de barro de 130 × 22 com uma lasca na borda, vela de cera torta, poça, dois escorridos e o pavio. `barro` e `cera`."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    M = B.Malha()
    g0 = math.radians(LASCA_G)
    if cheia:
        meia = LASCA / 2 / PRATO_R
        G = [g0 - meia * 1.25, g0 - meia * .35, g0 + meia * .55, g0 + meia * 1.3]
        n = 17
        G += [G[-1] + (2 * math.pi - (G[-1] - G[0])) * k / (n + 1) for k in range(1, n + 1)]
        perfil = _PERFIL
    else:
        n = 10
        G = [2 * math.pi * k / n for k in range(n)]
        perfil = [(39.0, 0.0, "barro"), (64.5, 19.0, "borda"), (62.0, 22.0, "barro_dentro"), (42.0, 5.4, "barro_dentro")]
    R = []
    for r, z, zona in perfil:
        an = []
        for k, a in enumerate(G):
            t = 1 + (.010 * math.sin(2 * a + .8) + .005 * math.sin(3 * a)) * (r > 45)                       # rodado à mão: não é um círculo
            zz = z + .8 * math.sin(a + 1.1) * (r > 55) + .45 * math.sin(3 * a) * (r > 60)
            rr = r * t
            if cheia and k in (1, 2) and r > 58:             # a lasca: falta um bocado da borda, até à parede
                rr, zz = {17.0: (57.4, 12.9), 19.6: (58.4, 14.4), 22.0: (57.0, 15.6), 20.6: (54.6, 14.8)}[z]
                zz += .9 if k == 1 else -.4
            an.append((rr * math.cos(a), rr * math.sin(a), FUNDO + zz))
        R.append(an)
    comp = B.acumulado([(r, z, 0) for r, z, _ in perfil])

    def zona(i, j):
        if cheia and j in (0, 1, 2) and perfil[i][0] > 58:
            return "lasca" if j == 1 or perfil[i][0] > 61 else perfil[i][2]
        return perfil[i][2]
    B.loft(M, "prato", R, zona, lambda i, j: "lasca" if zona(i, j) == "lasca" else "prato", lambda i, j: "fora" if i < (3 if cheia else 1) else "dentro", "barro", comp=comp, de=0)
    B.tampa(M, "prato", R[0], "barro", "pe", "pe", "barro", (1, 0, 0), (0, 1, 0))
    K = "cera"
    if not cheia:
        B.tampa(M, "prato", R[-1], "poca", "poca", "poca", K, (1, 0, 0), (0, 1, 0))
        q = 6
        A = [_aro(*_eixo_vela(z), z, r, q, .3) for z, r in ((17, 15.5), (VELA_TOPO - 1, 13.5))]
        B.loft(M, "vela", A, "vela", "vela", "vela", K)
        B.tampa(M, "vela", A[-1], "vela_topo", "topo", "topo", K, (1, 0, 0), (0, 1, 0))
        c = _eixo_vela(VELA_TOPO)
        A = [_aro(*c, VELA_TOPO - 2, 1.4, 3), _aro(c[0] + .5, c[1], VELA_TOPO + PAVIO, .9, 3)]
        B.loft(M, "pavio", A, "pavio", "pavio", "pavio", K)
        return B.montar(M, "prato_e_vela", _mats(m, "barro", K), ZONAS, ordem=("barro", K))
    B.tampa(M, "prato", R[-1], "barro_dentro", "prato", "chao", "barro", (1, 0, 0), (0, 1, 0), dens=B.ESCONDIDO)
    # poça: corre mais para o lado para onde a vela pende
    chao = FUNDO + 5.0
    forma = lambda a: 1 + .13 * math.cos(a - .5) + .07 * math.sin(3 * a + .4) + .05 * math.sin(5 * a)                                  # noqa: E731
    n = 14
    A = [_aro(0, 0, chao - .2, POCA_R, n, 0, forma), _aro(0, 0, chao + 2.4, POCA_R - 2.6, n, 0, forma), _aro(*_eixo_vela(20), chao + 3.6, 21, n), _aro(*_eixo_vela(24), chao + 9.5, VELA_R - .9, n)]
    B.loft(M, "poca", A, "poca", "poca", "poca", K, comp=[0, 4, 16, 23])
    # vela: mais gorda em baixo, derretida em cima, com uma bacia funda e uma beira que cedeu
    n = 10
    cede = lambda a: -4.6 * max(0, math.cos(a + .75)) ** 3 - 1.2 * max(0, math.cos(a - 3.7)) ** 2                                      # noqa: E731
    A = []
    for z, r in ((23, 14.6), (52, 13.9), (VELA_TOPO - 4, 13.7), (VELA_TOPO, 12.4), (VELA_TOPO - 1.6, 9.6)):
        c = _eixo_vela(z)
        k = B.suave(60, 82, z)
        A.append([(c[0] + r * (1 + .035 * math.sin(3 * a + z * .05)) * math.cos(a), c[1] + r * (1 + .03 * math.sin(2 * a + z * .07)) * math.sin(a), z + cede(a) * float(k))
                  for a in (2 * math.pi * q / n for q in range(n))])
    B.loft(M, "vela", A, lambda i, j: "vela_topo" if i >= 3 else "vela", "vela", lambda i, j: "vela" if i < 3 else "topo", K, comp=[0, 29, 59, 64, 68])
    c = _eixo_vela(VELA_TOPO - 6)
    B.tampa(M, "vela", A[-1], "vela_topo", "vela", "topo2", K, (1, 0, 0), (0, 1, 0), centro=(*c, VELA_TOPO - 6.0))
    # dois escorridos: um gordo onde a beira cedeu, outro fino do outro lado
    for i, (a, z0, z1, w) in enumerate(((-.75, 79.5, 23, 4.4), (3.65, 81.5, 40, 3.2))):
        Q = []
        for t, k in ((0, .45), (.22, .75), (.60, .85), (.86, 1.30), (1.0, .60)):
            z = z0 + (z1 - z0) * t
            cx, cy = _eixo_vela(z)
            aa = a + .13 * math.sin(t * 4 + i)
            u, v = (math.cos(aa), math.sin(aa)), (-math.sin(aa), math.cos(aa))
            p = lambda r, s: (cx + u[0] * r + v[0] * s, cy + u[1] * r + v[1] * s, z)                         # noqa: B023,E731
            sai = 0 if t == 0 else w * k * .72             # nasce rente à cera e engrossa
            Q.append([p(12.2, -w * k * 1.12), p(13.2 + sai, -w * k * .52), p(13.2 + sai, w * k * .52), p(12.2, w * k * 1.12)])
        nome = f"esc{i}"
        M.fixas.add(nome)
        ac = B.acumulado([q[1] for q in Q])
        for (q0, q1), (s0, s1) in zip(zip(Q, Q[1:]), zip(ac, ac[1:])):
            for j in range(3):
                M.f(nome, [q1[j], q1[j + 1], q0[j + 1], q0[j]], [(j * w * 1.3, s1), ((j + 1) * w * 1.3, s1), ((j + 1) * w * 1.3, s0), (j * w * 1.3, s0)], "escorrido", nome, nome, K)
        for q, s in ((Q[-1], 1),):
            fim = tuple(np.mean(q, 0) + np.array([0, 0, -1.5]))
            for j in range(3):
                M.f(nome, [q[j + 1], q[j], fim], [(0, 0), (w, 0), (w / 2, 2)], "escorrido", nome, f"{nome}p{j}", K)
    # pavio: queimado, a vergar
    c = _eixo_vela(VELA_TOPO)
    B.loft(M, "pavio", B.tubo_no_caminho([(c[0], c[1], VELA_TOPO - 6.5), (c[0] + .1, c[1], VELA_TOPO + 2.5), (c[0] + 1.6, c[1] + .5, VELA_TOPO + PAVIO)], [1.15, 1.05, .8], 3, fim=(1, .7)),
           "pavio", "pavio", "pavio", K)
    return B.montar(M, "prato_e_vela", _mats(m, "barro", K), ZONAS, ordem=("barro", K))


def chama(versao="cheia", m=None):
    """Gota de 18 × 40, sólida e opaca, com a ponta a fugir; envolve o pavio. `chama` (emissão). `rel` = (ângulo, altura 0 a 1)."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    larg, alt = CHAMA
    n = 6 if cheia else 5
    P = [(0, .36), (.11, .82), (.28, 1.0), (.52, .78), (.78, .33)] if cheia else [(0, .4), (.28, 1.0), (.66, .52)]
    foge = lambda t: (2.6 * math.sin(t * 3.0) * t, 1.4 * math.sin(t * 4.2 + .6) * t)                      # noqa: E731
    M = B.Malha()
    A = [_aro(*foge(t), alt * t, larg / 2 * k, n, .5 * t, lambda a, t=t: 1 + .07 * math.sin(2 * a + 5 * t)) for t, k in P]
    B.loft(M, "chama", A, "chama", "chama", "chama", "chama")
    B.tampa(M, "chama", A[0], "chama", "chama", "pe", "chama", (1, 0, 0), (0, 1, 0))
    B.tampa(M, "chama", A[-1], "chama", "chama", "ponta", "chama", (1, 0, 0), (0, 1, 0), centro=(*foge(1), alt))
    return B.montar(M, "chama", _mats(m, "chama"), ZONAS)


# ==========================================================================
# Colar das nove casas
# ==========================================================================

def _caminho_padrao():
    """Laço do cordel, em mm no mundo (T-pose): nuca, lado DIREITO dela (-X), fundo em z 900, lado esquerdo, nuca. Profundidade
    estimada: no personagem, passe o caminho assentado no vestido."""
    d = [(0, 58, 1352), (-38, 46, 1344), (-60, 8, 1322), (-68, -38, 1290), (-74, -84, 1245), (-76, -116, 1180), (-74, -134, 1110), (-69, -145, 1040), (-60, -152, 980), (-46, -156, 935), (-24, -158, 908), (0, -159, 900)]
    e = [(-x * k, y, z) for (x, y, z), k in zip(d[1:-1], (1, 1, 1.02, 1.0, .98, .97, .98, 1.0, 1.0, 1.0))][::-1]
    return d + e


def _suaviza(C, n):
    """n pontos por igual numa curva fechada de Catmull-Rom."""
    P = np.array(C, float)
    q = []
    for i in range(len(P)):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    q = np.array(q)
    ac = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[q, q[:1]], axis=0), axis=1))]
    f = lambda s: np.stack([np.interp(np.asarray(s) % ac[-1], ac, np.r_[q[:, i], q[:1, i]]) for i in range(3)], -1)    # noqa: E731
    return f, ac[-1]


def _aneis_cordel(P, r, lados, fechado=True):
    n = len(P)
    out = []
    for i in range(n + (1 if fechado else 0)):
        p = Vector(P[i % n])
        t = (Vector(P[(i + 1) % n]) - Vector(P[i - 1])).normalized()
        ref = Vector((0, -1, 0)) if abs(t.y) < .9 else Vector((0, 0, 1))
        u = (ref - ref.dot(t) * t).normalized()
        w = t.cross(u)
        out.append([tuple(p + u * math.cos(a) * r + w * math.sin(a) * r) for a in (2 * math.pi * (k + .5) / lados for k in range(lados))])
    return out


def _outline(t, lados):
    """Contorno convexo de uma tabuinha no plano local (x, z), z = 0 no furo, sentido anti-horário visto de frente (-Y)."""
    alt, lc, lm, lb, bico, canto, _ = TABUAS[t]
    lm = max(lm, lc + (lb - lc) * .52 + 1.2)                 # nunca em linha com as pontas: daria um triângulo sem área
    z0, z1 = 6.0, 6.0 - alt                                  # 6 de madeira acima do furo
    s = 1 if t % 2 else -1                                   # o canto mais cortado muda de lado
    c0, c1 = canto * (1.25 if s > 0 else .8), canto * (.8 if s > 0 else 1.25)
    zm = z0 - alt * .52
    if lados == 4:
        return [(-lc / 2, z0), (-lb / 2, z1), (lb / 2, z1), (lc / 2, z0)]
    q = [(-lc / 2 + c0, z0), (-lc / 2, z0 - c0 * .8), (-lm / 2, zm), (-lb / 2, z1 + 1.8 + bico)]
    q += [(0, z1)] if bico else [(-lb / 2 + 1.8, z1), (lb / 2 - 1.8, z1)]
    q += [(lb / 2, z1 + 1.8 + bico), (lm / 2, zm), (lc / 2, z0 - c1 * .8), (lc / 2 - c1, z0)]
    return q if t % 2 else [p for p in q if p[1] != zm]      # metade delas é reta dos lados


def colocacao(caminho=None):
    """Onde está cada tabuinha: [(furo em mm no mundo, matriz 3×3 da tabuinha)], da mais alta do lado direito até à última do fundo."""
    f, L = _suaviza(caminho or _caminho_padrao(), 0)
    s = np.linspace(0, L, 2000)
    q = f(s)
    fundo = s[int(np.argmin(q[:, 2]))]
    sinal = 1 if q[int(np.argmin(np.abs(s - fundo * .5)))][0] < 0 else -1      # o lado direito dela é -X
    pos = [fundo - sinal * (FUNDO_T * 1.18 + 27 + PASSO_T * k) for k in range(5, -1, -1)] + [fundo - sinal * FUNDO_T, fundo, fundo + sinal * FUNDO_T]
    out = []
    for i, a in enumerate(pos):
        p = Vector(f(a))
        fora = (Vector((p.x, p.y, 0)) - Vector((0, 40, 0)))
        rumo = math.atan2(fora.x, -fora.y) * .45                               # vira-se com o corpo, sem ir ao raso do ombro
        lado = (-1 if i % 2 else 1) * (5.5 if i < 6 else 0)                      # no lado direito, uma para cada lado do cordel
        R = Matrix.Rotation(rumo, 3, "Z") @ Matrix.Rotation(math.radians(-5.5 if i < 6 else -3), 3, "X") @ Matrix.Rotation(math.radians(TABUAS[i][6]), 3, "Y")
        c = p + Matrix.Rotation(rumo, 3, "Z") @ Vector((lado, -CORDEL_R - ESP_T / 2 - 1.0 - (.9 if i == 7 else 0), -4.5))
        out.append((c, R, p))
    return out


def colar(versao="cheia", m=None, caminho=None):
    """
    Cordel em laço e nove tabuinhas de castanho, cada uma pendurada por uma laçada: seis no lado direito dela, três no fundo, o lado
    esquerdo nu. `caminho` = pontos do laço em mm no mundo (T-pose), a começar na nuca e a descer pelo lado direito. `madeira` e
    `linho__cordel`. Na pintura, `loc` das tabuinhas é (x, y, z) da própria tabuinha + 1000 × (número + 1) em Y.
    """
    _confere_versao(versao)
    cheia = versao == "cheia"
    W, K = "madeira", "linho__cordel"
    M = B.Malha()
    o = Vector(PIVO_COLAR)
    f, L = _suaviza(caminho or _caminho_padrao(), 0)
    n, lados = (24, 3) if cheia else (18, 3)
    r = CORDEL_R * (1.22 if cheia else 1.35)
    ss = np.linspace(0, L, 1200, endpoint=False)             # mais anéis onde o laço curva, menos no direito
    t = f(ss + 2) - f(ss - 2)
    t = t / np.linalg.norm(t, axis=1, keepdims=True)
    curva = np.convolve(np.r_[[0] * 20, np.linalg.norm(np.diff(np.r_[t, t[:1]], axis=0), axis=1), [0] * 20], np.ones(41) / 41, "valid")
    ac = np.cumsum(curva + .55 * curva.mean())
    onde = np.interp(np.linspace(0, ac[-1], n, endpoint=False), ac, ss)
    C = [tuple(Vector(p) - o) for p in f(onde)]
    B.loft(M, "cordel", _aneis_cordel(C, r, lados), "cordel", "cordel", lambda i, j: f"c{i * 4 // n}", K)
    for i, (c, R, p) in enumerate(colocacao(caminho)):
        nome = f"t{i}"
        inv = R.transposed()
        c = c - o
        M.loc[nome] = lambda q, inv=inv, c=c, i=i: tuple(inv @ (Vector(q) - c) + Vector((0, 1000 * (i + 1), 0)))
        g = lambda x, y, z, R=R, c=c: tuple(c + R @ Vector((x, y, z)))         # noqa: E731
        q = _outline(i, 8 if cheia else 4)
        h = ESP_T / 2
        if not cheia:
            fr, tr = [g(x, -h, z) for x, z in q], [g(x, h, z) for x, z in q]
            M.fixas.add(nome)
            M.f(nome, fr, q, "tabua", nome + "f", nome + "f", W)
            for a, b in ((0, 1), (1, 2), (2, 3)):            # sem costas nem topo: oito triângulos
                w = B.dist(fr[a], fr[b])
                M.f(nome, [fr[b], fr[a], tr[a], tr[b]], [(0, 0), (w, 0), (w, ESP_T), (0, ESP_T)], "tabua_beira", f"{nome}{a}", f"{nome}{a}", W)
            continue
        cen = (0, 6 - TABUAS[i][0] / 2)
        dentro = [(x + (cen[0] - x) * .085, z + (cen[1] - z) * .05) for x, z in q]                          # quina comida pelos dedos
        A = [[g(x, -h, z) for x, z in dentro], [g(x, -h + 1.5, z) for x, z in q], [g(x, h, z) for x, z in q]]
        B.tampa(M, nome, A[0], "tabua", nome + "a", nome + "f", W, R @ Vector((1, 0, 0)), R @ Vector((0, 0, 1)))
        B.loft(M, nome, A, "tabua_beira", lambda i_, j, nome=nome: nome + ("a" if i_ == 0 else f"b{j}"), nome + "b", W, comp=[0, 2, 6.5])
        B.tampa(M, nome, A[2], "tabua_costas", nome + "c", nome + "c", W, R @ Vector((1, 0, 0)), R @ Vector((0, 0, 1)), dens=.5)
        # laçada: sai do furo, sobe pela frente, dá a volta ao cordel e desce por trás
        e, z = p - o, Vector((0, 0, 1))
        y = R @ Vector((0, 1, 0))
        volta = [Vector(g(0, -h + 1.0, -.6)), Vector(g(0, -h - 1.5, 3.4)), Vector(g(0, -h - 1.0, 7.6)), e - y * 2.2 + z * 3.2, e + y * 3.0 + z * 1.8, Vector(g(0, h + .4, 5.0))]
        B.loft(M, f"l{i}", B.tubo_no_caminho([tuple(x) for x in volta], 1.25, 3), "laco", "laco", f"l{i}", K)
    if cheia:                                                # nó na nuca
        c = Vector(C[0])
        A = [[tuple(c + Vector((x, math.cos(a) * r_, math.sin(a) * r_ * 1.1))) for a in (2 * math.pi * k / 5 for k in range(5))] for x, r_ in ((-6.5, 2.4), (-2, 5.0), (3, 4.7), (7, 2.3))]
        B.loft(M, "no", A, "laco", "no", "no", K)
    return pesar_colar(B.montar(M, "colar", _mats(m, W, K), ZONAS, ordem=(W, K)))


def pesar_colar(ob):
    """Nuca em `mixamorig:Neck`; passa para `sec_colar` entre 20 acima e 20 abaixo do pivô dele. As tabuinhas vão inteiras."""
    a, b = (ob.vertex_groups.new(name=x) for x in ("mixamorig:Neck", "sec_colar"))
    dono = {}
    z = ob.data.attributes["zona"].data
    for p in ob.data.polygons:
        for v in p.vertices:
            dono[v] = z[p.index].value
    for v in ob.data.vertices:
        w = float(B.suave(-20, 20, v.co.z * 1000)) if dono[v.index] == ZONAS["cordel"] else float(v.co.z * 1000 > 30)
        if w > 1e-4:
            a.add([v.index], w, "REPLACE")
        if w < 1 - 1e-4:
            b.add([v.index], 1 - w, "REPLACE")
    return ob


# ==========================================================================
# Matraca
# ==========================================================================
Z_TABUA = -84.0                              # o ombro da tábua, abaixo do cinto: por cima dele ficam o cabo e as laçadas
#           z a partir do ombro, meia largura, meia espessura
_M = [(62, 11.0, 7.0), (58, 14.0, 9.0), (34, 12.6, 8.0), (10, 14.5, 8.0), (0, 24.0, 8.0), (-10, 41.0, 8.0), (-34, 46.5, 8.0), (-120, 47.5, 8.0), (-194, 45.5, 8.0), (-207, 40.5, 7.6), (-210, 35.0, 6.4)]
_M_LEVE = [(62, 13.0, 8.0), (8, 13.5, 8.0), (-14, 45.0, 8.0), (-210, 45.0, 8.0)]


def _sec_tabua(z, a, b, ch):
    """Retângulo de cantos cortados, com a frente (-Y) primeiro."""
    x, y = min(ch, a * .55), min(ch, b * .55)
    dx = 1.6 * math.sin(z * .021 + .6)                       # talhada à enxó: as bordas não são de régua
    return [(px + dx, py, z + Z_TABUA) for px, py in ((-a + x, -b), (a - x, -b), (a, -b + y), (a, b - y), (a - x, b), (-a + x, b), (-a, b - y), (-a, -b + y))]


def matraca(versao="cheia", m=None):
    """
    Tábua de 210 × 95 × 16 com o cabo tirado da mesma peça, batente de pau de 120 atado com uma tira de linho em cruz, e duas laçadas
    curtas para o cinto. `madeira__matraca` e `linho__cordel`. Rígida: 100% em `mixamorig:Hips`.
    """
    _confere_versao(versao)
    cheia = versao == "cheia"
    W, K = "madeira__matraca", "linho__cordel"
    M = B.Malha()
    if cheia:
        A = [_sec_tabua(z, a, b, 3.2 if z < -5 else 5.5) for z, a, b in _M]
        B.loft(M, "tabua", A, lambda i, j: "cabo" if _M[i + 1][0] > -5 else "matraca", lambda i, j: f"m{j if j in (0, 4) else 'x'}", lambda i, j: "mf" if j in (7, 0, 1) else "mt" if j in (3, 4, 5) else f"ml{j}", W,
               comp=[-z for z, *_ in _M], de=3)
    else:
        A = [[(-a, -b, z + Z_TABUA), (a, -b, z + Z_TABUA), (a, b, z + Z_TABUA), (-a, b, z + Z_TABUA)] for z, a, b in _M_LEVE]
        B.loft(M, "tabua", A, lambda i, j: "cabo" if i == 0 else "matraca", lambda i, j: f"m{j}", lambda i, j: f"ml{j}", W, comp=[-z for z, *_ in _M_LEVE])
    for q, i in ((A[0], 0), (A[-1], 1)):
        B.tampa(M, "tabua", q, "matraca_topo", f"mt{i}", f"mtopo{i}", W, (1, 0, 0), (0, 1, 0))
    # batente: martelo de pau, deitado sobre a face de fora; a cabeça em baixo
    zt, y0 = Z_TABUA - 34, -8.0
    P = [(0, 4.8, 5.2), (4, 6.4, 6.4), (76, 6.2, 6.4), (84, 11.5, 10.5), (112, 12.4, 11.0), (BATENTE, 10.2, 9.0)] if cheia else [(0, 7.0, 6.8), (78, 7.0, 6.8), (BATENTE, 12.0, 11.0)]
    n = 6 if cheia else 4
    incl = math.radians(5)
    pb = lambda x, y, d: (x * math.cos(incl) + d * math.sin(incl), y, zt - d * math.cos(incl) + x * math.sin(incl))                    # noqa: E731
    A = [[pb(rx * math.cos(a) * (1 + .05 * math.sin(d * .3 + 2 * a)), y0 - 8.6 - (d > 80) * 3.0 + ry * math.sin(a), d) for a in (2 * math.pi * (k + .5) / n for k in range(n))] for d, rx, ry in P]
    B.loft(M, "bat", A, "batente", lambda i, j: "b1" if P[i][0] > 80 else "b0", "bat", W, comp=[d for d, *_ in P])
    B.tampa(M, "bat", A[-1], "batente_topo", "bt", "bt", W, (1, 0, 0), (0, 1, 0))
    B.tampa(M, "bat", A[0], "batente_topo", "bt0", "bt0", W, (1, 0, 0), (0, 1, 0))
    # a tira que o cala: em cruz por cima do pau e à volta da tábua
    a, b = 47.5, 8.0
    zc = Z_TABUA - 34 - 52
    for i, (za, zb, sobe) in enumerate(((zc + 25, zc - 23, 0.0), (zc - 25, zc + 21, 1.7)) if cheia else ((zc, zc, 0.0),)):
        zz = lambda x: za + (zb - za) * (x + a) / (2 * a)                                                     # noqa: B023,E731
        c = pb(0, 0, 52)[0]
        dx = 1.6 * math.sin((zc - Z_TABUA) * .021 + .6)
        e, d = a + dx, a - dx                                # a tábua não é de régua: a tira segue-lhe as bordas
        cam = [(-d - 1, b - 3), (-d - 1, -b + 3), (-d + 3, -b - 1), (c - 17, -b - 1.6 - sobe), (c - 6, -b - 15.2 - sobe), (c + 6, -b - 15.2 - sobe), (c + 17, -b - 1.6 - sobe), (e - 3, -b - 1), (e + 1, -b + 3),
               (e + 1, b - 3), (e - 3, b + 1), (-d + 3, b + 1)] if cheia else \
              [(-a - .9, 0), (c - 9, -b - 15.4), (c + 9, -b - 15.4), (a + .9, 0), (a - 2, b + 1.2), (-a + 2, b + 1.2)]
        w = 6.5 if cheia else 9
        nome = f"tira{i}"
        M.fixas.add(nome)
        atras = lambda x, y: zz(x) if y < b else za + (zb - za) * (x + a) / (2 * a)                           # noqa: B023,E731
        ac = B.acumulado([(x, y, 0) for x, y in cam], True)
        for k in range(len(cam)):
            (x0, y0_), (x1, y1) = cam[k], cam[(k + 1) % len(cam)]
            z0, z1 = atras(x0, y0_), atras(x1, y1)
            q = [(x0, y0_, z0 - w), (x1, y1, z1 - w), (x1, y1, z1 + w), (x0, y0_, z0 + w)]
            uv = [(ac[k], -w), (ac[k + 1], -w), (ac[k + 1], w), (ac[k], w)]
            M.f(nome, q, uv, "tira", nome, f"{nome}{k // 6}", K)
    if cheia:                                                # o nó no cruzamento e as duas pontas
        c = Vector(pb(0, 0, 52))
        c.y = -b - 18.4
        A = [[tuple(c + Vector((x + z_ * .5, -abs(math.cos(g)) * r * .55 + (r * .2 if math.cos(g) < 0 else 0), math.sin(g) * r + z_))) for g in (2 * math.pi * k / 5 for k in range(5))] for x, r, z_ in ((-8, 3.6, 1.5), (0, 7.4, 0), (8, 3.8, -1.5))]
        B.loft(M, "tno", A, "tira_no", "tno", "tno", K)
        for i, (s, cai) in enumerate(((1, 38), (-1, 27))):
            F = [(c + Vector((s * 5, .8, -1)), 3.0), (c + Vector((s * 13, 2.0, -11)), 5.2), (c + Vector((s * (15 + 3 * i), 11.0, -cai)), 5.6)]
            nome = f"pt{i}"
            M.fixas.add(nome)
            ac = 0
            for (p0, w0), (p1, w1) in zip(F, F[1:]):
                L = (p1 - p0).length
                q = [p0 + Vector((-w0, 0, 0)), p1 + Vector((-w1, 0, 0)), p1 + Vector((w1, 0, 0)), p0 + Vector((w0, 0, 0))]
                t = [(-w0, ac), (-w1, ac + L), (w1, ac + L), (w0, ac)]
                M.f(nome, [tuple(x) for x in q], t, "tira_no", nome, nome + "f", K)
                M.f(nome, [tuple(x + Vector((0, .9, 0))) for x in q[::-1]], t[::-1], "tira_no", nome + "v", nome + "v", K, dens=.6)
                ac += L
    # duas laçadas: agarram o pescoço do cabo e dão a volta ao cinto (24 × 3, na origem)
    for i, (x, zl) in enumerate(((-7.5, 27), (7.5, 21))):
        z0 = Z_TABUA + zl
        if cheia:
            C = [(x, -10.4, z0 + 2), (x * 1.4, -9.0, z0 + 24), (x * 1.5, -5.5, -17), (x * 1.5, -4.6, 6), (x * 1.5, 0, 15.5), (x * 1.5, 4.6, 6), (x * 1.5, 5.0, -17), (x * 1.2, 9.4, z0 + 16), (x, 10.4, z0)]
            B.loft(M, f"lac{i}", B.tubo_no_caminho(C, 2.4, 3), "lacada", "lacada", f"lac{i}", K)
        else:
            M.fixas.add(f"lac{i}")
            for y in (-1, 1):
                q = [(x * 1.4 - 2.6, y * 5, 14), (x * 1.4 + 2.6, y * 5, 14), (x + 2.6, y * 9, z0), (x - 2.6, y * 9, z0)]
                t = [(0, 0), (5.2, 0), (5.2, 70), (0, 70)]
                M.f(f"lac{i}", q[::-1] if y < 0 else q, t[::-1] if y < 0 else t, "lacada", f"lac{i}{y}", f"lac{i}{y}", K)
    if cheia:                                                # a volta das laçadas no cabo
        for i, zl in enumerate((22, 28)):
            C = [((13.6 + 1.9) * math.cos(g), (8.0 + 1.9) * math.sin(g), Z_TABUA + zl + .9 * math.sin(g * 2 + i)) for g in (2 * math.pi * k / 8 for k in range(8))]
            B.loft(M, f"ata{i}", _aneis_cordel(C, 2.3, 3), "lacada", "lacada", f"ata{i}", K)
    return B.montar(M, "matraca", _mats(m, W, K), ZONAS, ordem=(W, K))


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final): campos em props_base.campos
# ==========================================================================

def _cores():
    return carregar_design(AQUI)["cores_pintadas"]


def _k(grupo):
    return {a: B.lin(b) for a, b in _cores()[grupo].items()}


def _barro(L, zona, borda_rug=.60):
    """Barro vermelho de oleiro: marcas de roda, areia, mancha de fogo. (cor, rug, altura)"""
    b, Z, N = _k("barro"), ZONAS, len(L)
    pingo, cera = np.zeros(N, np.float32), np.zeros(N, np.float32)
    r, a = np.hypot(L[:, 0], L[:, 1]), np.arctan2(L[:, 1], L[:, 0])
    q = r + (L[:, 2] - FUNDO) * .8                           # caminho ao longo do perfil
    roda = np.sin(q * 2 * np.pi / 3.1 + .8 * np.sin(a) + .9 * B.ruido(L, 26, 71, 2)) * (.55 + .45 * B.ruido(np.stack([q, 0 * q, 0 * q], 1).astype(np.float32), 6, 72, 2))
    nuvem, areia = B.ruido(L, 34, 73, 3), B.ruido(L, 1.5, 74, 2)
    cor = B.tinta(np.broadcast_to(b["base"], (N, 3)), b["crista"], np.clip(.20 + .42 * roda + .40 * nuvem + .22 * areia, 0, 1))
    cor = B.tinta(cor, b["vale"], np.clip(-.48 * roda - .30 * nuvem - .02, 0, .8))
    # fogo: do lado de fora e uma língua que passa a borda, como sai da soenga
    d = np.abs(np.remainder(a - 2.55 + np.pi, 2 * np.pi) - np.pi)
    fogo = B.suave(.95, .25, d + .35 * B.ruido(L, 17, 75, 3)) * np.where(zona == Z["barro_dentro"], B.suave(46, 62, r), 1)
    cor = B.tinta(cor, b["fogo"], .84 * fogo)
    grao = B.suave(.60, .78, B.ruido(L, 1.9, 76, 1))         # grãos de quartzo na pasta
    cor = B.tinta(cor, b["crista"] * 1.25, .35 * grao)
    # a borda pega dedos e brilha; a quina de cima gastou
    borda = B.suave(57, 63, r) * B.suave(12, 17, L[:, 2] - FUNDO)
    cor = B.tinta(cor, b["crista"] * 1.12, .42 * borda * (.6 + .4 * B.ruido(L, 9, 77, 2)) * (1 - .7 * fogo))
    # duas marcas escuras de dedo no barro mole e sujo no canto de dentro
    canto = np.exp(-((r - 45) / 4.5) ** 2) * (zona == Z["barro_dentro"])
    cor = B.tinta(cor, b["vale"] * .72, .60 * canto)
    pe = (zona == Z["barro"]) * B.suave(4.5, .5, L[:, 2] - FUNDO)
    cor = B.tinta(cor, b["vale"], .5 * pe)
    for g, rr, t in ((1.15, 52.5, 3.4), (1.32, 58.5, 2.2), (-2.3, 53., 2.6)):                   # pingos de cera na parede de dentro
        p = np.hypot((r - rr) / 1.25, (np.remainder(a - g + np.pi, 2 * np.pi) - np.pi) * rr) + .5 * B.ruido(L, 5, 70, 2)
        ce = B.suave(t, t - .9, p) * (zona != Z["barro"])
        cor = B.tinta(B.tinta(cor, b["vale"], .5 * B.suave(t + 1.8, t, p) * (zona != Z["barro"])), _k("cera")["crista"], .95 * ce)
        pingo = np.maximum(pingo, ce * np.sqrt(np.clip(1 - (p / t) ** 2, 0, 1)))
        cera = np.maximum(cera, ce)
    la = zona == Z["lasca"]
    nova = b["crista"] * np.float32([1.12, 1.02, .92])       # por dentro o barro é mais claro e cru
    cor[la] = (nova * (1 + .20 * areia + .18 * B.ruido(L, 3.5, 78, 2))[:, None])[la]
    cor = np.where(la[:, None], B.tinta(cor, b["vale"], .5 * B.suave(-.1, -.6, B.ruido(L, 5, 79, 2))), cor)
    rug = .78 + .04 * areia - (.78 - borda_rug) * borda + .06 * fogo
    rug = np.where(la, .92, rug * (1 - cera) + .36 * cera)
    h = 1.4 * pingo + (.16 * roda * ~la + .12 * areia) * (1 - cera) + .45 * B.ruido(L, 3.2, 80, 2) * la
    return cor, rug, h


def _cera(L, zona, rel):
    """Cera de abelha: funda, amarela, a clarear para a chama. (cor, rug, altura)"""
    k, Z, N = _k("cera"), ZONAS, len(L)
    z = L[:, 2]
    luz = B.suave(48, VELA_TOPO, z)                          # a cera deixa passar a chama: aquece e clareia em cima
    n, f = B.ruido(L, 13, 81, 3), B.ruido(L, 4, 82, 2, (1, 1, 5))
    cor = B.tinta(np.broadcast_to(k["base"], (N, 3)), k["vale"], np.clip(.30 * (1 - luz) + .30 * n + .20 * f, 0, 1))
    cor = B.tinta(cor, k["crista"], np.clip(.72 * luz + .25 * f - .10 * n, 0, 1))
    cor = B.tinta(cor, k["base"] * np.float32([1.12, .92, .55]), .40 * luz * B.suave(70, VELA_TOPO, z))
    # junto ao prato, a poça é mais fina e deixa ver o barro
    b = _k("barro")
    po = zona == Z["poca"]
    r = np.hypot(L[:, 0], L[:, 1])
    fina = po * B.suave(27, 35, r + 2.0 * B.ruido(L, 8, 83, 2))
    cor = B.tinta(cor, k["vale"] * .5 + b["base"] * .55, .62 * fina)
    c = np.stack(_eixo_vela(22))
    pe = np.exp(-((np.hypot(L[:, 0] - c[0], L[:, 1] - c[1]) - 16.5) / 3.0) ** 2) * po
    cor = B.tinta(cor, k["vale"], .50 * pe)
    d = np.hypot(L[:, 0] - 6, L[:, 1] - 3) + 3.2 * n + 1.2 * B.ruido(L, 6, 85, 2)
    ondas = (np.exp(-((d - 21) / 1.3) ** 2) + .8 * np.exp(-((d - 26.5) / 1.0) ** 2) + .5 * np.exp(-((d - 30.5) / .8) ** 2)) * po        # três vezes escorreu e secou
    cor = B.tinta(cor, k["crista"] * 1.03, .32 * np.clip(ondas, 0, 1))
    beira = B.suave(3.2, .3, POCA_R * (1 + .13 * np.cos(np.arctan2(L[:, 1], L[:, 0]) - .5) + .07 * np.sin(3 * np.arctan2(L[:, 1], L[:, 0]) + .4) + .05 * np.sin(5 * np.arctan2(L[:, 1], L[:, 0]))) - r) * po
    cor = B.tinta(cor, k["crista"], .45 * beira)
    es = zona == Z["escorrido"]
    cor = B.tinta(cor, k["crista"] * 1.03, .55 * es)
    ve = zona == Z["vela"]                                   # a sombra ao lado de cada escorrido, e os dois finos que só se pintam
    cx, cy = _eixo_vela(50)
    an = np.arctan2(L[:, 1] - cy, L[:, 0] - cx) - .08 * np.sin(z / 9)
    volta = lambda g: np.abs(np.remainder(an - g + np.pi, 2 * np.pi) - np.pi) * VELA_R      # noqa: E731
    lado = np.maximum(B.suave(9.5, 4.0, volta(-.75)), B.suave(7.5, 2.8, volta(3.65)) * B.suave(38, 44, z)) * ve
    cor = B.tinta(cor, k["vale"] * .82, .62 * lado)
    fino = np.maximum(B.suave(1.9, 1.1, volta(-1.75)) * B.suave(50, 53, z), B.suave(1.6, .9, volta(1.35)) * B.suave(61, 64, z)) * ve
    orla = np.maximum(B.suave(3.6, 1.8, volta(-1.75)) * B.suave(47, 52, z), B.suave(3.2, 1.6, volta(1.35)) * B.suave(58, 63, z)) * ve
    cor = B.tinta(cor, k["vale"] * .85, .50 * orla)
    cor = B.tinta(cor, k["crista"] * 1.05, .85 * fino)
    to = zona == Z["vela_topo"]
    cx, cy = _eixo_vela(VELA_TOPO)
    rt = np.hypot(L[:, 0] - cx, L[:, 1] - cy)
    cor = B.tinta(cor, k["crista"] * np.float32([1.05, .98, .80]), .75 * to)
    cor = B.tinta(cor, k["vale"] * .55, .70 * to * np.exp(-(rt / 3.4) ** 2))                    # fuligem à volta do pavio
    pa = zona == Z["pavio"]
    cinza = B.lin(_cores()["madeira"]["marca"])
    cor[pa] = (cinza * (.75 + .5 * B.suave(VELA_TOPO + 6, VELA_TOPO - 1, z) + .2 * f)[:, None])[pa]
    # pó e unha: a cera velha risca
    risco = B.suave(.50, .72, B.ruido(L, 1.6, 84, 1, (1, 1, 9))) * (zona == Z["vela"]) * B.suave(70, 40, z)
    cor = B.tinta(cor, k["vale"], .28 * risco)
    rug = .36 + .10 * B.suave(.1, .6, n) + .05 * risco - .08 * to
    rug = np.where(pa, .95, rug)
    return cor, rug, .22 * n + .10 * f + .22 * ondas - .12 * risco + .8 * fino


def pintor_prato_e_vela(c):
    L, zona, rel, N = c["loc"], c["zona"], c["rel"], len(c["loc"])
    cor, rug, h = np.zeros((N, 3), np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)
    for sup, f in (("barro", lambda w: _barro(L[w], zona[w])), ("cera", lambda w: _cera(L[w], zona[w], rel[w]))):
        w = c["mat"] == sup
        if w.any():
            cor[w], rug[w], h[w] = f(w)
    if not (zona == ZONAS["lasca"]).any():                   # leve: a lasca, a orla da poça e um escorrido são pintados
        a, r = np.degrees(np.arctan2(L[:, 1], L[:, 0])), np.hypot(L[:, 0], L[:, 1])
        b, k = _k("barro"), _k("cera")
        la = B.suave(1.1, .8, np.abs(a - LASCA_G) * np.radians(1) * PRATO_R / LASCA * 1.6 + .2 * B.ruido(L, 4, 78, 2)) * B.suave(58, 61, r)
        cor = B.tinta(cor, b["crista"] * 1.12, .9 * la)
        e = np.exp(-((r - 43) / 2.0) ** 2) * (c["mat"] == "barro")
        cor = B.tinta(cor, k["vale"], .6 * e)
        cx, cy = _eixo_vela(50)
        an = np.arctan2(L[:, 1] - cy, L[:, 0] - cx)
        es = (zona == ZONAS["vela"]) * (B.suave(.34, .22, np.abs(an - .6 - .08 * np.sin(L[:, 2] / 8))) * B.suave(24, 30, L[:, 2]) + B.suave(.26, .16, np.abs(an + 2.6)) * B.suave(42, 48, L[:, 2]))
        cor = B.tinta(cor, k["crista"] * 1.06, .85 * np.clip(es, 0, 1))
        cor = B.tinta(cor, k["vale"], .5 * (zona == ZONAS["vela"]) * np.clip(1 - es, 0, 1) * B.suave(.55, .36, np.abs(an - .6)))
    return np.clip(cor, 0, 1), np.clip(rug, .28, .97), np.zeros(N, np.float32), h


def pintor_chama(c):
    """A cor é também a emissão: pé laranja, corpo amarelo de cera, ponta clara."""
    k, L, N = _k("chama"), c["loc"], len(c["loc"])
    t = L[:, 2] / CHAMA[1]
    cor = B.tinta(np.broadcast_to(k["base"], (N, 3)), k["pe"], np.clip(1.0 * B.suave(.24, .02, t) + .55 * B.suave(.80, 1.0, t), 0, 1))
    cor = B.tinta(cor, k["ponta"], .90 * np.exp(-((t - .40) / .17) ** 2))
    return np.clip(cor, 0, 1), np.ones(N, np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)


def _traco(x, z, *segs):
    """Distância (mm) ao mais próximo dos segmentos (x0, z0, x1, z1)."""
    d = np.full(len(x), 99., np.float32)
    for x0, z0, x1, z1 in segs:
        ux, uz = x1 - x0, z1 - z0
        t = np.clip(((x - x0) * ux + (z - z0) * uz) / max(ux * ux + uz * uz, 1e-6), 0, 1)
        d = np.minimum(d, np.hypot(x - x0 - ux * t, z - z0 - uz * t))
    return d


def marca(nome, x, z):
    """Distância (mm) ao traço da marca, num quadro de cerca de 15 × 17 com o centro em (0, 0). Sem letra e sem runa."""
    if nome == "escada":
        return _traco(x, z, (-4, -8.5, -3.4, 8.5), (4, -8.5, 3.4, 8.5), (-4, -5, 4, -5), (-3.8, 0, 3.8, .4), (-3.6, 5, 3.6, 5.2))
    if nome == "garfo":
        return _traco(x, z, (0, -9, 0, 0), (-5.2, 1, 5.2, 0), (-5.2, 1, -5.5, 8.5), (0, 0, .2, 8.8), (5.2, 0, 5.6, 8.2))
    if nome == "roda":
        r = np.abs(np.hypot(x, z) - 7.2)
        return np.minimum(r, _traco(x, z, (-7, .2, 7, 0), (-3.5, -6.1, 3.5, 6.1), (3.4, -6.1, -3.5, 6.0)))
    if nome == "riscos":
        return _traco(x, z, (-3.6, -8, -2.6, 8), (3.0, -7.4, 3.8, 8.4))
    if nome == "casa":
        return _traco(x, z, (-6, -8, -6, 1), (6, -8, 6, 1), (-6, -8, 6, -8), (-7.4, .4, 0, 8.4), (0, 8.4, 7.4, .2))
    if nome == "lua":
        a = np.hypot(x + 1, z) - 7.6
        b = 7.4 - np.hypot(x - 3.6, z - .6)
        return np.maximum(np.maximum(a, b), 0)
    if nome == "seta":
        return _traco(x, z, (0, -9, 0, 8.6), (0, 8.6, -5.2, 2.6), (0, 8.6, 5.2, 2.4))
    if nome == "xis":
        return _traco(x, z, (-6, -6.6, 6, 6.6), (-6, 6.4, 6, -6.8))
    return _traco(x, z, (-6.4, 5, 6.4, 5.2), *((u, 5, u * 1.02, -6.5 + .6 * (i % 2)) for i, u in enumerate((-6.2, -3.1, 0, 3.1, 6.2))))                    # pente


def _cordel_torcido(L, rel, k, passo=9.0, pernas=2, suj=0.0):
    """Duas pernas torcidas: (cor, altura)."""
    N = len(L)
    # a volta em torno do fio sai do UV (perímetro) e o comprimento, dele também
    f = pernas * (rel[:, 0] / 13.0 + rel[:, 1] / passo)
    x = 2 * (f - np.floor(f) - .5)
    sul = B.suave(.62, 1.0, np.abs(x))
    fio = B.ruido(np.stack([x * 3, rel[:, 1], np.floor(f) * 9], 1).astype(np.float32), 1.2, 85, 2, (1, 4, 1))
    cor = B.tinta(np.broadcast_to(k["cordel"], (N, 3)), k["cordel_crista"], np.clip(.55 * (1 - x * x) + .35 * fio, 0, 1))
    cor = B.tinta(cor, k["cordel_vale"] * .62, np.clip(.90 * sul + .15 * B.ruido(L, 22, 86, 2), 0, 1))
    cor = B.tinta(cor, k["cordel_vale"] * .80, np.broadcast_to(np.asarray(suj, np.float32), (N,)))
    return cor, .55 * np.sqrt(np.clip(1 - x * x, 0, 1)) + .10 * fio


def _fibra(L, tom, rel, seed, forca=.55):
    """Junta aos anéis a fibra fina ao comprido: feixes claros, poros curtos e escuros, um fio levantado aqui e ali. (tom, altura mm)"""
    a = B.ruido(L, 1.5, seed, 2, (1, 1, 34))
    b = B.ruido(L, 4.5, seed + 1, 2, (1, 1, 26))
    poro = B.suave(.42, .74, B.ruido(L, 1.05, seed + 2, 1, (1, 1, 13)))
    return tom * (1 - .25 * forca) + forca * (.75 * a + .55 * b - .85 * poro), rel + forca * (.11 * a + .06 * b - .16 * poro)


def _tabuado(x, y, z, longe, foge, salto, seed, anel):
    """Veio de tábua rachada: anéis do tronco cortados de raspão, em arcos. `longe` = mm até ao miolo; `foge` = quanto o tronco inclina."""
    q = np.hypot(x + 3 + 2.4 * B.ruido(np.stack([0 * x + salto, 0 * x, z], 1).astype(np.float32), 34, seed + 5, 2), longe + z * foge + y)
    return _fibra(np.stack([x + salto * .37, y, z + salto], 1).astype(np.float32), *B.veio(np.stack([q, y * .2, z + salto], 1).astype(np.float32), seed, anel, 20), seed + 90)


def pintor_colar(c):
    L, zona, rel, N = c["loc"], c["zona"], c["rel"], len(c["loc"])
    Z = ZONAS
    ma, li = _k("madeira"), _k("linho")
    cor, rug, h = np.zeros((N, 3), np.float32), np.full(N, .88, np.float32), np.zeros(N, np.float32)
    w = c["mat"] == "linho__cordel"
    if w.any():
        q = L[w]
        dedos = .62 * B.suave(-60, -150, q[:, 2]) * B.suave(-330, -240, q[:, 2]) * (q[:, 0] > 30)           # é no cordel nu que ela passa os dedos
        cor[w], h[w] = _cordel_torcido(q, rel[w], li, suj=dedos * (zona[w] == Z["cordel"]))
        rug[w] = .88 - .22 * dedos
    w = ~w
    P, zz = L[w].copy(), zona[w]
    num = np.clip(np.round(P[:, 1] / 1000).astype(int) - 1, 0, 8)
    P[:, 1] -= 1000 * (num + 1)
    x, z = P[:, 0], P[:, 2]
    V = np.stack([x * .9, P[:, 1] * 1.6 + num * 61, z + num * 137], 1).astype(np.float32)
    tom, rel_ = _tabuado(x, P[:, 1], z, np.array([4, 17, 8, 26, 3, 12, 21, 6, 15.])[num], np.array([.30, -.18, .42, .10, -.36, .22, -.12, .5, .16])[num], num * 137, 33, 2.3)
    var = np.array([.02, -.16, .16, -.05, .12, -.20, .07, .20, -.10])[num]                                 # cada casa deu a sua madeira
    base = B.tinta(np.broadcast_to(ma["base"], (len(P), 3)), ma["crista"], np.clip(.30 + .60 * tom + .30 * B.ruido(V, 24, 87, 2), 0, 1))
    base = B.tinta(base, ma["vale"], np.clip(-.95 * tom, 0, .85))
    base = base * (1 + var)[:, None]
    alt, larg = np.array([t[0] for t in TABUAS])[num], np.array([t[2] for t in TABUAS])[num]
    borda = np.minimum(np.minimum(larg / 2 - np.abs(x), 6 - z), z - 6 + alt)
    quina = B.suave(3.0, .4, borda + .7 * B.ruido(V, 5, 88, 2))
    beira = zz == Z["tabua_beira"]
    base = B.tinta(base, ma["crista"] * 1.12, .62 * quina * ~beira + .40 * beira)                          # quina comida, mais clara e lisa
    mao = B.suave(-.35, .45, B.ruido(V, 15, 89, 2)) * (1 - quina) * ~beira
    base = B.tinta(base, ma["vale"] * 1.05, .34 * mao)
    # marca a ferro: traço fundo, beiras tostadas
    fr = zz == Z["tabua"]
    d = np.full(len(P), 99., np.float32)
    meio = 6 - alt / 2 - 3.5
    treme = .35 * B.ruido(V, 4, 90, 2)
    for i, nm in enumerate(MARCAS):
        k = fr & (num == i)
        if k.any():
            d[k] = marca(nm, x[k] * 1.02 + .5 * treme[k], z[k] - meio[k])
    leve = not beira.any() or (zona == Z["laco"]).sum() == 0
    meia = 1.15 if not leve else 1.7
    q_ = B.suave(meia + .55, meia - .25, d + treme)
    halo = B.suave(meia + 3.2, meia, d + 1.2 * treme)
    base = B.tinta(base, ma["vale"] * .80, .60 * halo)
    base = B.tinta(base, ma["marca"] * (.75 + .30 * B.ruido(V, 1.6, 91, 1))[:, None], .95 * q_)
    furo = B.suave(2.5, 1.8, np.hypot(x, z)) * ~beira                                                      # o furo por onde passa a laçada
    roda = np.exp(-((np.hypot(x, z) - 3.2) / 1.1) ** 2) * ~beira
    base = B.tinta(base, ma["marca"], np.clip(.95 * furo + .30 * roda, 0, 1))
    racha = B.suave(.7, .2, np.abs(x - 6.5 - .5 * np.sin(z * .4))) * (num == 4) * (z < -28) * ~beira       # uma delas rachou
    base = B.tinta(base, ma["marca"], .85 * racha)
    cor[w], rug[w] = base, np.clip(.66 + .04 * tom - .21 * np.maximum(quina, .5 * beira) + .10 * q_, .40, .9)
    h[w] = rel_ * 1.5 * (1 - .6 * quina) - .80 * q_ - 1.0 * furo - .5 * racha
    return np.clip(cor, 0, 1), rug, np.zeros(N, np.float32), h


def pintor_matraca(c):
    L, zona, rel, N = c["loc"], c["zona"], c["rel"], len(c["loc"])
    Z = ZONAS
    ma, li = _k("madeira"), _k("linho")
    b, cr, va = ma["matraca"], ma["matraca_crista"], ma["matraca_vale"]
    cor, rug, h = np.zeros((N, 3), np.float32), np.full(N, .88, np.float32), np.zeros(N, np.float32)
    w = c["mat"] == "madeira__matraca"
    P, zz = L[w], zona[w]
    x, y, z = P.T
    zt = z - Z_TABUA
    bat = (zz == Z["batente"]) | (zz == Z["batente_topo"])
    V = np.where(bat[:, None], P + np.float32([57, 40, 0]), np.stack([x, y * 1.4, z], 1)).astype(np.float32)
    tom, r_ = _tabuado(x + 6 * ~bat, y, np.where(bat, z, zt + 105), 16., np.where(bat, .02, .16), np.where(bat, 400, 0), 41, 3.6)
    base = B.tinta(np.broadcast_to(b, (len(P), 3)), cr, np.clip(.26 + .60 * tom + .40 * B.ruido(V, 60, 101, 2), 0, 1))
    base = B.tinta(base, va, np.clip(-.95 * tom + .10, 0, .85))
    tab = ~bat
    # amassados do batente: meias-luas fundas onde a cabeça bateu anos a fio, na face de fora
    frente = tab & (y < -6.5)
    alt, quina = B.martelado(P, 12, 1.0, 43)[:2]
    zc = Z_TABUA - 34 - 98
    onde = frente * B.suave(1.15, .35, np.hypot((x - 8) / 30, (z - zc) / 34) + .22 * B.ruido(P, 14, 102, 2))
    base = B.tinta(base, cr * 1.10, .55 * onde * quina)
    base = B.tinta(base, va * .85, .50 * onde * B.suave(-.1, -.7, alt))
    # cabo e batente: sebo e lustro de Quaresmas
    cabo = tab * B.suave(-4, 14, zt)
    liso = np.maximum(cabo, .55 * bat * B.suave(-25, -60, z - (Z_TABUA - 34) + 25))
    base = B.tinta(base, va * 1.25, .42 * liso)
    base = B.tinta(base, cr, .28 * liso * np.clip(tom + .3, 0, 1))
    # quinas: claras de roçar na saia
    ab = np.interp(-zt, [-q[0] for q in _M], [q[1] for q in _M])
    dx = 1.6 * np.sin(zt * .021 + .6)
    borda = np.minimum(ab - np.abs(x - dx), zt + 210) * tab + 9 * bat
    qn = B.suave(4.5, .6, borda + 1.3 * B.ruido(P, 7, 103, 2)) * (zt < 0) * tab
    base = B.tinta(base, cr * 1.15, .62 * qn)
    # uma racha que vem de baixo, e o topo de fibra cortada
    ra = B.suave(1.0, .3, np.abs(x + 24 - 2 * np.sin(z * .05) - 1.2 * B.ruido(P, 12, 104, 2)) / np.clip((-128 - zt) / 60, .02, 1)) * (zt < -128) * tab
    base = B.tinta(base, ma["marca"], .88 * ra)
    topo = (zz == Z["matraca_topo"]) | (zz == Z["batente_topo"])
    anel = np.sin(np.hypot(x * .5 + 9, y + 14) * 2.0 + .8 * tom)
    base[topo] = B.tinta(np.broadcast_to(cr, (len(P), 3)), va, .45 + .40 * anel)[topo]
    cab = (zz == Z["batente"]) * B.suave(74, 84, (Z_TABUA - 34) - z)
    base = B.tinta(base, cr * 1.05, .40 * cab * quina)
    # sombra de anos por baixo da tira e do batente
    dt = np.abs(np.abs(z - (Z_TABUA - 86)) - np.abs(x + 4) * .5)
    base = base * (1 - .38 * frente * B.suave(15, 6, dt))[:, None]
    base = base * (1 - .34 * frente * B.suave(20, 6, np.abs(x + 4 + .09 * (zt + 34))) * B.suave(-24, -44, zt) * B.suave(-172, -146, zt))[:, None]
    cor[w] = base
    rug[w] = np.clip(.62 + .05 * tom - .20 * liso - .10 * qn, .38, .9)
    h[w] = r_ * 1.9 * (1 - .6 * liso) + alt * onde * 1.2 + .4 * alt * cab - .8 * ra
    w = ~w
    if w.any():
        q, zz, r = L[w], zona[w], rel[w]
        co, hh = _cordel_torcido(q, r, li, passo=10.0)
        ti = zz != Z["lacada"]
        # tira de linho rasgada de um pano: trama, vincos ao comprido e beira desfiada
        u, v = r[:, 0], r[:, 1]
        fino = B.suave(.62, .30, c["texel"] / 1.4)
        tr = .5 + .5 * np.sin(u * 2 * np.pi / 1.4) * np.sin(v * 2 * np.pi / 1.4) * fino
        g = .5 * B.ruido(np.stack([u, v, 0 * u], 1).astype(np.float32), 2.2, 105, 2, (9, 1, 1)) + .5 * B.ruido(np.stack([u, v, 0 * u], 1).astype(np.float32), 2.2, 106, 2, (1, 9, 1))
        dob = v - 1.6 + 2.4 * np.sin(u / 31) + 1.5 * B.ruido(q, 18, 107, 2)                   # uma dobra que corre ao comprido, não canelado
        pr = np.exp(-((dob - 1.3) / 1.1) ** 2) - .95 * np.exp(-((dob + .8) / .8) ** 2) + .35 * B.ruido(np.stack([u, v, 0 * u], 1).astype(np.float32), 5, 109, 2, (4, 1, 1))
        t = B.tinta(np.broadcast_to(li["cordel"], (len(q), 3)), li["cordel_crista"], np.clip(.35 + .5 * g + .3 * (tr - .5) + .30 * pr, 0, 1))
        t = B.tinta(t, li["cordel_vale"], np.clip(-.42 * pr - .3 * g + .06, 0, .8))
        be = B.suave(4.9, 6.2, np.abs(v) + .8 * B.ruido(q, 2.5, 108, 1)) * (zz == Z["tira"])
        t = B.tinta(t, li["cordel_vale"] * .8, .55 * be)
        cor[w] = np.where(ti[:, None], t, co)
        h[w] = np.where(ti, .18 * (tr - .5) + .35 * pr + .12 * g, hh)
    return np.clip(cor, 0, 1), rug, np.zeros(N, np.float32), h


# ==========================================================================
# Avulsos e folha
# ==========================================================================
#        nome: (função, pintor, lado da textura, osso)
PROPS = {"prato_e_vela": (prato_e_vela, pintor_prato_e_vela, 1024, "sec_prato"), "chama": (chama, pintor_chama, 256, "sec_chama"),
         "colar": (colar, pintor_colar, 2048, None), "matraca": (matraca, pintor_matraca, 1024, "mixamorig:Hips")}


def acender(ob, forca=EMISSAO):
    """Liga a cor pintada à emissão e apaga o resto: a chama não recebe luz, dá."""
    for m in ob.data.materials:
        b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        for li in list(b.inputs["Base Color"].links):
            m.node_tree.links.new(li.from_socket, b.inputs["Emission Color"])
            m.node_tree.links.remove(li)
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        b.inputs["Emission Strength"].default_value = forca
    return ob


def pintado(nome, versao="cheia", n=None, forca=None):
    """Prop com a pintura provisória. "prato" = prato, vela e chama montados: a chama é filha do prato, no seu pivô."""
    if nome == "prato":
        p, c = pintado("prato_e_vela", versao, n), pintado("chama", versao, 256 if versao == "cheia" else 64, forca)
        c.parent = p
        c.location = Vector(PIVO_CHAMA) / 1000
        return [p, c]
    f, pintor, lado, _ = PROPS[nome]
    ob = f(versao)
    B.aplicar_pintura(ob, pintor, n or (lado if versao == "cheia" else lado // 2))
    if nome == "chama":
        acender(ob, forca or EMISSAO)
    return ob


def exportar_avulsos():
    from blender_lib import preparar_cena
    for nome in ("prato", "colar", "matraca"):
        for v, arq in (("cheia", nome), ("leve", nome + "_leve")):
            preparar_cena()
            obs = pintado(nome, v, 1024 if v == "cheia" else 512)
            obs = obs if isinstance(obs, list) else [obs]
            for o in obs:
                o.vertex_groups.clear()                      # avulso: sem esqueleto
            B.exportar(obs, AQUI / "props" / f"{arq}.glb")
            for o in obs:
                print(f"[dordia] {arq}: {o.name} {o['triangulos']} triângulos, {B.conferir(o)}")


if __name__ == "__main__":
    if "folha" in sys.argv:
        import folha_props
        folha_props.rodar(sys.modules["__main__"], [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    exportar_avulsos()
