"""Props da Sancha Rodrigues (setor Props): arco curto e corda, flecha de ponta romba, aljava com flechas, pena de garça. Ver props.md.

    import props
    ar, co = props.arco("cheia"), props.corda("cheia")           # ou "leve"
    fl = props.flecha("cheia"); props.posicionar(fl, arm, "sec_arma")
    PIVOS; props.dobra(500)                                      # ossos do arco; giro das lâminas pela puxada

ARCO e CORDA, mesmo referencial (metros): origem = centro da pega; +Z = lâmina de cima; +Y = lado da corda (barriga);
-Y = costas, para o alvo; ±X = largura das lâminas. Corda no descanso em y = 150.
FLECHA: origem = fundo do entalhe, onde a corda encosta; +Z = para a ponta (650), que é a direção do voo;
a corda passa ao longo de X; a pena-guia aponta para +Y.
ALJAVA: origem = meio da boca; +Z = para fora da boca; -Y = para fora da anca; ±X = largura.
PENA: origem = ponta da trança; pende em -Z; -Y = face à vista.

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
MEIO, RECUO = 625.0, 150.0                   # ponta da lâmina: altura e recuo, com a corda posta
PRESA = MEIO - 6                             # onde a corda morde a ponta
PIVO, MACIA = 90.0, (90.0, PRESA)            # pivô das lâminas; o peso vai de 0 a 100% até à ponta, em arco
NOS = ((214.0, 1, 2.6), (-338.0, -1, 3.0))   # nós da madeira: z, lado em X, quanto saltam
FALHA = (120.0, 205.0)                       # casca que ficou, nas costas da lâmina de cima
FLECHA, HASTE = 650.0, 9.0
PENAS = (38.0, 128.0, 14.0)                  # de z a z, altura
ROMBA = (602.0, 11.0)                        # onde começa, raio
ALJAVA = 460.0

ZONAS = {"lamina": 0, "ponta": 1, "pega": 2, "corda": 3, "laco": 4,
         "haste": 8, "entalhe": 9, "pena": 10, "romba": 11, "romba_face": 12,
         "saco": 16, "fundo": 17, "boca": 18, "dentro": 19, "presilha": 20,
         "garca": 24, "calamo": 25, "cordao": 26}
SUPERFICIES = {"madeira": ("#B08A57", 0.55, 0.0), "couro": ("#5F4632", 0.64, 0.0), "linho": ("#BDB094", 0.90, 0.0), "pena": ("#9A9C9E", 0.60, 0.0)}


def _mats(m, *chaves):
    m = m or {}
    return {k: m.get(k) or material(k, *SUPERFICIES[k]) for k in chaves}


def _confere_versao(v):
    if v not in ("cheia", "leve"):
        raise ValueError(f"versao = {v!r}: use 'cheia' ou 'leve'")


# ==========================================================================
# Arco: eixo, pivôs, dobra e pose
# ==========================================================================

def eixo(z):
    """Recuo (y, mm) do meio da madeira em z: um D raso, com a pega direita."""
    t = max(abs(z) - 46, 0) / (MEIO - 46)
    return RECUO * t ** 1.75


PIVOS = {"sec_arco": ((0, 0, 0), "mixamorig:LeftHand"),
         "sec_arco_cima": ((0, 0, PIVO), "sec_arco"), "sec_arco_baixo": ((0, 0, -PIVO), "sec_arco"),
         "sec_corda": ((0, RECUO, 0), "sec_arco")}


def dobra(corda_a_pega):
    """Graus que cada lâmina gira para a corda ficar à distância pedida (mm) sem mudar de comprimento: `sec_arco_cima` gira
    -graus em X local, `sec_arco_baixo` +graus."""
    meia = lambda g: math.dist(_ponta(g), (corda_a_pega, 0))                 # noqa: E731  (metade da corda)
    a, b = -5.0, 30.0
    if corda_a_pega <= RECUO:                                # a passar do descanso: as lâminas não abrem mais
        return 0.0
    for _ in range(50):
        c = (a + b) / 2
        a, b = (c, b) if meia(c) > PRESA else (a, c)
    return (a + b) / 2


def _ponta(g):
    """(recuo, altura) da presa da corda em cima com a lâmina girada g graus."""
    r = math.radians(g)
    y, z = RECUO, PRESA - PIVO
    return (y * math.cos(r) + z * math.sin(r), PIVO + z * math.cos(r) - y * math.sin(r))


def matrizes_do_arco(corda_a_pega=RECUO, base=None):
    """{osso: 4x4 em mm, descanso -> mundo} do arco puxado. `base` = matriz de `sec_arco`."""
    base = base or Matrix()
    g = math.radians(dobra(corda_a_pega))
    gira = lambda s: Matrix.Translation((0, 0, s * PIVO)) @ Matrix.Rotation(-s * g, 4, "X") @ Matrix.Translation((0, 0, -s * PIVO))       # noqa: E731
    return {"sec_arco": base, "sec_arco_cima": base @ gira(1), "sec_arco_baixo": base @ gira(-1),
            "sec_corda": base @ Matrix.Translation((0, corda_a_pega - RECUO, 0))}


def _base(z, y, onde):
    z = Vector(z).normalized()
    y = Vector(y)
    y = (y - y.dot(z) * z).normalized()
    mt = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    mt.translation = Vector(onde)
    return mt


def matriz_arco_na_pose(pega_mm=(250, -290, 1060), cima=(.42, .25, .87), corda_mm=(333, -191, 991)):
    """Arco -> mundo (metros) na pose parada."""
    return _base(cima, Vector(corda_mm) - Vector(pega_mm), Vector(pega_mm) / 1000)


def matriz_arco_no_tiro(pega_mm=(-61, -670, 1440), inclina=12.0):
    """Arco -> mundo (metros) no quadro 22: costas para -Y, inclinado para a direita dela em cima. O design dá x -56: com a
    pega de 31 a haste entrava 3 no couro, daí -61."""
    a = math.radians(inclina)
    return _base((-math.sin(a), 0, math.cos(a)), (0, 1, 0), Vector(pega_mm) / 1000)


def matriz_flecha(entalhe_mm=(-40, -170, 1455), direcao=(0, -1, 0), corda=(-.208, 0, .978)):
    """Flecha -> mundo (metros): +Z na direção do voo e X ao longo da corda."""
    z, x = Vector(direcao).normalized(), Vector(corda)
    x = (x - x.dot(z) * z).normalized()
    mt = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    mt.translation = Vector(entalhe_mm) / 1000
    return mt


def posicionar(ob, arm, osso, mt=None):
    """Prende 100% no osso, no descanso: flecha `sec_arma`, aljava `sec_aljava`, pena `sec_tranca3`. O arco e a corda já
    trazem os grupos de vértices."""
    return B.prender_no_osso(ob, arm, osso, mt)


def pesar_arco(ob):
    """Lâminas: 0 a 100% de `sec_arco_cima` / `_baixo` entre 90 e a ponta, em linha reta. O design para em 350, mas com o pivô a 90
    isso faz um cotovelo de 13° em 350; até à ponta dá um arco só, com a ponta no mesmo lugar. Corda: pontas 100% da lâmina, meio
    100% `sec_corda`, nada entre eles: é o que a mantém reta."""
    g = {n: ob.vertex_groups.new(name=n) for n in PIVOS}
    loc = ob.data.attributes["loc"].data
    for v in ob.data.vertices:
        z = loc[v.index].vector[2]
        lado = "sec_arco_cima" if z > 0 else "sec_arco_baixo"
        if ob.name.startswith("corda"):
            g["sec_corda" if abs(z) < 60 else lado].add([v.index], 1, "REPLACE")
            continue
        w = float(np.clip((abs(z) - MACIA[0]) / (MACIA[1] - MACIA[0]), 0, 1))
        if w > 1e-4:
            g[lado].add([v.index], w, "REPLACE")
        if w < 1 - 1e-4:
            g["sec_arco"].add([v.index], 1 - w, "REPLACE")
    return ob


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
    if ob.data.has_custom_normals:
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    ob.data.update()
    return ob


# ==========================================================================
# Arco e corda
# ==========================================================================

def _secao(z, cheia):
    """Lâmina em z: costas redondas (a pele da árvore, em -Y), barriga quase chata. Largura 30 -> 14, grossura 20 -> 11."""
    a = abs(z)
    larg = B.interp(a, [50, 90, 160, 350, 520, 625], [25, 30, 30, 25.5, 18.5, 14]) * (1 if cheia else 1.13)
    esp = B.interp(a, [50, 90, 160, 350, 520, 625], [20, 20, 19, 16, 13, 11])
    dx = 1.8 * math.sin(z * .011 + .4) + .9 * math.sin(z * .027)              # um pau rachado à mão segue o veio
    q = [(1, -.02), (.80, .40), (.30, .50), (-.30, .50), (-.80, .40), (-1, -.02), (-.62, -.40), (0, -.54), (.62, -.40)] if cheia else [(1, .05), (.55, .5), (-.55, .5), (-1, .05), (0, -.56)]
    y0 = eixo(z)
    sl = (eixo(z + 1) - eixo(z - 1)) / 2 * (1 if abs(z) > 47 else 0)          # secção perpendicular ao eixo
    n = 1 / math.sqrt(1 + sl * sl)
    out = []
    for u, v in q:
        x, y = u * larg / 2, v * esp
        for zn, s, k in NOS:
            g = math.exp(-((z - zn) / 13) ** 2)
            if u * s > .5:
                x += s * k * g
            if v < 0:
                y -= .5 * k * g
        out.append((x + dx, y0 + y * n, z - y * n * sl))
    return out


def arco(versao="cheia", m=None):
    """O arco de um pau só, 1250 com a corda posta, pega de tira de couro. `madeira` e `couro`, já com os grupos dos ossos.
    Anéis a cada ~25 onde a lâmina dobra."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    W, C = "madeira", "couro"
    M = B.Malha()
    fim = MEIO + 7
    Z = [46, 66, 90, 112, 138, 164, 190, 214, 240, 268, 296, 324, 350, 392, 440, 492, 548, 596, 613, 617, 622, 626, fim] if cheia else [46, 90, 160, 225, 290, 350, 470, fim]
    n = 9 if cheia else 5
    for s in (1, -1):
        R = []
        for z in Z:
            q = _secao(s * z, cheia)
            if cheia and z in (617, 622):                    # entalhe: um corte de 4 de cada lado, na diagonal
                q = [(x * (.52 if abs(x) > 4 and y > eixo(z) - 5 else 1), y, w) for x, y, w in q]
            if z == fim:
                c = np.mean(q, 0)
                q = [tuple(c + (np.array(p) - c) * .66) for p in q]
            R.append(q)
        nome = "cima" if s > 0 else "baixo"
        B.loft(M, nome, R, lambda i, j, Z=Z: "ponta" if Z[i] > 610 else "lamina", "lamina", lambda i, j, k=nome: f"{k}{'c' if j >= n - 4 else 'b'}{i * 2 // len(Z)}" if cheia else k, W,
               comp=[s * z for z in Z])
        B.tampa(M, nome, R[-1], "ponta", "fim", nome + "f", W, (1, 0, 0), (0, 1, 0))
    # pega: tira de couro velha em espiral, 100 de alto, 28 × 30, mais cheia no meio
    k = 10 if cheia else 6
    Zp = [-53, -50, -36, -20, -4, 12, 28, 42, 50, 53] if cheia else [-51, 0, 51]
    A = []
    for z in Zp:
        f = (.90 if abs(z) == 53 else 1) * (1 + .05 * math.exp(-(z / 28) ** 2)) * (1 if cheia else 1.02)
        A.append([(1.0 + 15.6 * f * math.cos(t), eixo(z) - .4 + 16.2 * f * math.sin(t), z + 1.5 * math.cos(t) * (abs(z) < 50)) for t in (2 * math.pi * h / k for h in range(k))])
    B.loft(M, "pega", A, "pega", "pega", "pega", C, comp=Zp)
    for i in (0, -1):
        B.tampa(M, "pega", A[i], "pega", "fim", f"pega{i}", C, (1, 0, 0), (0, 1, 0), dens=B.ESCONDIDO)
    return pesar_arco(B.montar(M, "arco", _mats(m, W, C), ZONAS, ordem=(W, C)))


def corda(versao="cheia", m=None):
    """A corda de linho torcido, Ø 5: anéis só nas pontas e três no meio, para ficar reta entre os dedos e as lâminas."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    K = "linho"
    M = B.Malha()
    n, r = (4, 2.75) if cheia else (3, 3.0)
    Z = [-PRESA, -12, 0, 12, PRESA] if cheia else [-PRESA, -10, 10, PRESA]
    A = [[(r * math.cos(t), RECUO + r * math.sin(t), z) for t in (2 * math.pi * (k + .5) / n for k in range(n))] for z in Z]
    B.loft(M, "corda", A, "corda", "corda", lambda i, j: f"c{i}", K, comp=Z)
    if cheia:                                                # laços: abraçam o entalhe pelas costas e voltam à corda
        for s in (1, -1):
            y0 = eixo(MEIO - 5)
            cam = [(1.0, RECUO + .5, s * (MEIO - 14)), (7.0, y0 + 1, s * (MEIO - 5)), (0, y0 - 8.5, s * (MEIO - 7)), (-7.0, y0 + 1, s * (MEIO - 5)), (-1.0, RECUO + .5, s * (MEIO - 14))]
            B.loft(M, f"laco{s}", B.tubo_no_caminho(cam, 2.3, 3), "laco", "laco", f"laco{s}", K)
    return pesar_arco(B.montar(M, "corda", _mats(m, K), ZONAS))


# ==========================================================================
# Flecha
# ==========================================================================

def _pena_de_flecha(M, nome, ang, z0, z1, alto, cheia, r=HASTE / 2, falha=0.0):
    """Meia pena colada à haste: cunha fechada, fina, com o perfil cortado à tesoura."""
    c, s = math.cos(ang), math.sin(ang)
    p = lambda a, t, z: (c * a - s * t, s * a + c * t, z)                     # noqa: E731
    T = [(0, .05), (.16, .62), (.52, 1.0), (.90, .92), (1.0, .10)] if cheia else [(0, .1), (.5, 1.0), (1.0, .55)]
    for (t0, h0), (t1, h1) in zip(T, T[1:]):
        za, zb = z1 + (z0 - z1) * t0, z1 + (z0 - z1) * t1
        ha, hb = r + alto * h0 * (1 - falha * (t0 > .4) * (t0 < .8)), r + alto * h1 * (1 - falha * (t1 > .4) * (t1 < .8))
        for sg in (1, -1):
            q = [p(r - .6, sg * .7, za), p(ha, sg * .12, za), p(hb, sg * .12, zb), p(r - .6, sg * .7, zb)]
            M.f(nome, q, [(sg * r, za), (sg * ha, za), (sg * hb, zb), (sg * r, zb)], "pena", f"p{sg}", f"{nome}{sg}", "pena", [(r, za), (ha, za), (hb, zb), (r, zb)])


def _flecha(M, nome, cheia, mt=None, de=0.0, ponta=True, falha=0.0):
    """Monta uma flecha em M. `de` = só o trecho até esse z (na aljava, o resto fica escondido)."""
    W = "madeira"
    r = HASTE / 2
    N = B.Malha()
    n = 6 if cheia else 4
    ate = ROMBA[0] + 4 if ponta else de
    anel = lambda z, k, g=0.0: [(k * math.cos(t + g), k * math.sin(t + g), z) for t in (2 * math.pi * h / n for h in range(n))]     # noqa: E731
    if cheia and ponta:
        # entalhe: a haste abre em duas orelhas, com o vão ao longo de X
        for s in (1, -1):
            q = [(-r * .78, s * 1.7, .2), (r * .78, s * 1.7, .2), (r * .5, s * r * .866, .2), (-r * .5, s * r * .866, .2)]
            t = [(x * .9, y * .96, -7.0) for x, y, _ in q]
            B.loft(N, f"e{s}", [q, t], "entalhe", lambda i, j: f"e{j}", f"e{s}", W)
            B.tampa(N, f"e{s}", t, "entalhe", "et", f"et{s}", W, (1, 0, 0), (0, 1, 0))
        R = [anel(0, r), anel(ate, r)]
    else:
        R = [anel(-6, r * 1.05), anel(ate, r)]
    B.loft(N, "haste", R, "haste", "haste", "haste", W, comp=[p[0][2] for p in R])
    B.tampa(N, "haste", R[0], "entalhe", "topo", "topo", W, (1, 0, 0), (0, 1, 0))
    for k in range(3 if cheia or ponta else 2):
        a = math.pi / 2 + 2 * math.pi * k / 3 if cheia or ponta else math.pi / 2 * k + math.pi / 4
        if cheia or ponta:
            _pena_de_flecha(N, f"pena{k}", a, *PENAS[:2], PENAS[2] + 2 * (not cheia), cheia, falha=falha * (k == 1))
        else:                                                # penas em cruz: duas lâminas que passam pela haste
            for g in (a, a + math.pi):
                _pena_de_flecha(N, f"pena{k}{g > a}", g, PENAS[0] - 6, PENAS[1], 16.0, False)
    if ponta:
        z0, R0 = ROMBA
        k = 8 if cheia else 5
        c = lambda z, q: [(q * math.cos(t), q * math.sin(t), z) for t in (2 * math.pi * h / k for h in range(k))]         # noqa: E731
        A = [c(z0 - 8, r * 1.05), c(z0 + 6, R0 * .93), c(FLECHA - 3, R0), c(FLECHA, R0 * .84)] if cheia else [c(z0 - 2, R0 * .8), c(FLECHA, R0 * 1.05)]
        B.loft(N, "romba", A, "romba", "romba", "romba", W, comp=[q[0][2] for q in A])
        B.tampa(N, "romba", A[-1], "romba_face", "face", "face", W, (1, 0, 0), (0, 1, 0))
    mt = mt or Matrix()
    inv = mt.inverted()
    pts, dono = {}, {}
    for (parte, *_), i in N.idx.items():
        dono[i] = parte
        pts[i] = tuple(mt @ Vector(N.pts[i]))
        M.loc.setdefault(f"{nome}{parte}", lambda q, inv=inv: tuple(inv @ Vector(q)))
    for vv, tt, z, g, il, mat, rr, dens in N.faces:
        pa = f"{nome}{dono[vv[0]]}"
        if pa.count("pena"):
            M.fixas.add(pa)
        M.f(pa, [pts[i] for i in vv], tt, z, g, f"{nome}{il}", mat, rr, dens)


def flecha(versao="cheia", m=None):
    """A flecha da mão e do projétil: 650, três penas de 90 × 14, ponta romba de 22 × 48. `madeira` e `pena`.
    `rel` das penas = (mm do eixo, z)."""
    _confere_versao(versao)
    M = B.Malha()
    _flecha(M, "f", versao == "cheia")
    return B.montar(M, "flecha", _mats(m, "madeira", "pena"), ZONAS, ordem=("madeira", "pena"))


# ==========================================================================
# Aljava com flechas
# ==========================================================================
SAEM = 190.0
#             x, y na boca; inclina em X e em Y (graus); giro; quanto sai a menos
LEQUE = ((-27, 5, 2.0, -5.0, 10, 0), (-13, -9, -2.5, -2.6, 70, 9), (3, 8, 3.0, .6, 35, -5), (15, -8, -2.0, 2.4, 95, 6), (28, 4, 1.2, 5.2, 50, 14), (-2, -3, -.6, -.9, 20, 20))
NA_LEVE = (0, 1, 3, 4)


def matriz_flecha_na_aljava(i=5):
    """Flecha `i` -> referencial da aljava (mm): entalhe para cima, ponta no fundo. A da mão nasce sobre a 5, no quadro 4."""
    x, y, ax, ay, g, menos = LEQUE[i]
    R = Matrix.Rotation(math.radians(ay), 4, "Y") @ Matrix.Rotation(math.radians(-ax), 4, "X") @ Matrix.Rotation(math.radians(g), 4, "Z") @ Matrix.Rotation(math.pi, 4, "X")
    sai = R.to_3x3() @ Vector((0, 0, -(SAEM - menos)))
    return Matrix.Translation(Vector((x, y, 0)) + sai) @ R


#          z, meia largura, meia grossura, desvio x, desvio y
_SACO = ((-460, 20, 14, 5, 5), (-452, 30, 21, 5, 5), (-425, 35, 25, 4, 4), (-360, 38, 27, 1, 3), (-290, 41, 26, -3, 0), (-215, 43, 29, -2, -2), (-140, 45, 27, 2, -1), (-70, 45, 28, 2, 0),
         (-24, 46.5, 29, 0, 0), (-6, 47.5, 30, 0, 0))


def aljava(versao="cheia", m=None, flechas=True):
    """Saco de couro mole, 460 × 95 × 60, de boca revirada, com seis flechas (quatro na leve). `couro`, `madeira`, `pena`.
    As duas presilhas (`PRESILHAS`) vão ao cinto."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    K = "couro"
    M = B.Malha()
    n = 12 if cheia else 7
    linhas = _SACO if cheia else [_SACO[i] for i in (0, 2, 5, 9)]

    def anel(z, a, b, dx, dy, k=0.0):
        out = []
        for h in range(n):
            t = 2 * math.pi * (h + .5) / n
            c, s = math.cos(t), math.sin(t)
            murcho = 1 + (.035 * math.sin(3 * t + z * .021) + .025 * math.sin(2 * t - z * .034)) * (1 if z < -30 else .4)
            out.append((dx + (a + k) * murcho * math.copysign(abs(c) ** .86, c), dy + (b + k) * murcho * math.copysign(abs(s) ** .86, s) * (.86 if s > 0 else 1), z + (2.6 * math.sin(t * 2 + .5) if z > -30 else 0)))
        return out
    R = [anel(*p) for p in linhas]
    B.loft(M, "saco", R, "saco", "saco", lambda i, j: ("fr" if j >= n // 2 else "co") + str(i * 2 // len(R)), K, comp=[p[0] for p in linhas])
    B.tampa(M, "saco", R[0], "fundo", "saco", "fundo", K, (1, 0, 0), (0, 1, 0))
    if cheia:                                                # boca revirada: a beirada dobra para fora, 20 de virada
        V = [R[-1], anel(-1, 48, 30.5, 0, 0), anel(2.5, 49.5, 32, 0, 0), anel(-2, 52, 34.5, 0, 0), anel(-20, 51.5, 34, 0, 0), anel(-20.5, 48, 30.5, 0, 0)]
        B.loft(M, "vira", V[1:], "boca", "boca", lambda i, j: f"vira{j * 2 // n}", K, comp=[0, 4, 9, 27, 31])
        D = [V[1], anel(-4, 45, 27.5, 0, 0), anel(-62, 43, 25.5, 1, 0)]
    else:
        V = [R[-1], anel(1, 51.5, 34, 0, 0), anel(-1, 45, 27, 0, 0)]
        B.loft(M, "vira", V, "boca", "boca", lambda i, j: f"vira{j * 2 // n}", K, comp=[0, 7, 14])
        D = [V[-1], anel(-50, 42, 25, 1, 0)]
    B.loft(M, "dentro", D, "dentro", "dentro", lambda i, j: f"dentro{j * 2 // n}", K, dens=.5)
    B.tampa(M, "dentro", D[-1], "dentro", "chao", "chao", K, (1, 0, 0), (0, 1, 0), dens=B.ESCONDIDO)
    for i, (x, z) in enumerate(PRESILHAS):                   # duas tiras cosidas atrás, onde passa o cinto de 24 × 3
        pf = [(23, -46), (33.5, -30), (34.5, 6), (30, 18), (26, 8), (24, -12)] if cheia else [(23, -44), (34, -28), (33, 8), (22, 22)]
        A = [[(x + dx, y + e, z + w) for dx, e in (((-10, -1.1), (10, -1.1), (10, 1.1), (-10, 1.1)) if cheia else ((-11, 0), (11, 0), (0, 2)))] for y, w in pf]
        B.loft(M, f"pr{i}", A, "presilha", lambda i, j: f"j{j}", f"pr{i}", K)
    if flechas:
        for i in (range(6) if cheia else NA_LEVE):
            mt = matriz_flecha_na_aljava(i)
            _flecha(M, f"f{i}", cheia, mt, de=SAEM + 48, ponta=False, falha=.35 * (i in (1, 4)))
    return B.montar(M, "aljava", _mats(m, K, "madeira", "pena"), ZONAS, ordem=(K, "madeira", "pena"))


PRESILHAS = ((-22.0, -34.0), (22.0, -34.0))                  # x e z do meio da presilha; o cinto passa em y 25 a 33


def matriz_aljava(boca_mm=(-225, -70, 1010), fundo_mm=(-248, 137, 600)):
    """Aljava -> mundo: baixa, na anca direita, inclinada para trás; -Y local para fora (-X)."""
    z = Vector(boca_mm) - Vector(fundo_mm)
    return _base(z, (1, 0, 0), Vector(boca_mm) / 1000)


# ==========================================================================
# Pena de garça
# ==========================================================================

def pena(versao="cheia", m=None):
    """A pena de garça, 150 × 22, com o cordão que a prende à ponta da trança. `pena` e `linho`. `rel` da pena = (mm da raque, mm da ponta)."""
    _confere_versao(versao)
    cheia = versao == "cheia"
    P, W = "pena", "linho"
    M = B.Malha()
    z0 = -26.0                                               # onde o cordão morde o cálamo
    #      t, meia largura esquerda, direita (a pena não é igual dos dois lados; duas falhas na borda)
    T = [(0, .9, .9), (.13, 1.1, 1.1), (.20, 5.4, 3.6), (.42, 9.6, 6.6), (.50, 9.8, 7.0), (.53, 6.4, 6.9), (.57, 9.6, 6.6), (.76, 7.8, 5.9), (.79, 7.4, 3.2), (.83, 6.5, 4.9), (.93, 3.6, 2.6), (1, .3, .3)] if cheia else \
        [(-.12, 1.2, 1.2), (.17, 2.0, 2.0), (.45, 11.5, 8.5), (1, .4, .4)]
    k = 1.3 if cheia else 1.08                              # 22 de largo
    A = []
    for t, e, d in [(t, e * k if e > 3 else e, d * k if d > 3 else d) for t, e, d in T]:
        z, y = z0 + 14 - 150 * t, -9.0 * (t - .1) ** 2 * 1.3 - 1.0              # encurva para a frente
        x = 4.0 * math.sin(t * 2.2)
        raq = 1.15 * (1 - .75 * t)
        A.append([(x - e, y + .5 * (e > 2) + .12 * e, z - .55 * e * (e > 2)), (x, y - raq, z), (x + d, y + .5 * (d > 2) + .12 * d, z - .55 * d * (d > 2)), (x, y + raq * .6, z)])
    for i in range(len(A) - 1):
        for j in range(4):
            k = (j + 1) % 4
            q = (A[i][j], A[i][k], A[i + 1][k], A[i + 1][j])
            cx = lambda a: 4.0 * math.sin(T[a][0] * 2.2)                     # noqa: E731
            r = [(p[0] - cx(a), 150 * T[a][0]) for p, a in zip(q, (i, i, i + 1, i + 1))]
            lado = "f" if j < 2 else "v"
            M.f("pena", q, [((1 if lado == "f" else -1) * a, -b) for a, b in r], "garca" if T[i][0] >= .12 else "calamo", lado, lado, P, r)
    # cordão: três voltas na ponta da trança (26 × 16), nó, e o fio que desce
    def volta(nome, z, rx, ry, r, n, l):
        q = [[((rx + r * math.cos(b)) * math.cos(t), (ry + r * math.cos(b)) * math.sin(t), z + r * math.sin(b) + 1.2 * math.sin(t)) for b in (2 * math.pi * h / l for h in range(l))] for t in (2 * math.pi * k / n for k in range(n))]
        B.loft(M, nome, q + [q[0]], "cordao", "fio", nome, W)
    if cheia:
        for i, z in enumerate((13.0, 8.8)):
            volta(f"v{i}", z, 10.5 - .6 * i, 7.5 - .4 * i, 2.2, 5, 3)
        g = [[(3.4 * e * math.cos(t), -8.6 + 3.4 * e * math.sin(t), 8 + 3.8 * h) for t in (2 * math.pi * k / 5 for k in range(5))] for h, e in ((1, .3), (.1, 1), (-1, .35))]
        B.loft(M, "no", g, "cordao", "fio", "no", W)
        B.loft(M, "desce", B.tubo_no_caminho([(0, -8.6, 6), (1, -5, -6), (.3, -1.6, z0 + 10), (.2, -1.2, z0 + 2)], 1.4, 3), "cordao", "fio", "desce", W)
        B.loft(M, "ponta", B.tubo_no_caminho([(0, -8.6, 7), (-5, -9.5, -4), (-6.5, -8, -15)], [1.3, 1.2, .5], 3), "cordao", "fio", "ponta", W)
    else:
        volta("v0", 10.5, 11, 8, 4.2, 4, 3)                 # o fio que desce é o próprio cálamo, mais comprido
    return B.montar(M, "pena", _mats(m, P, W), ZONAS, ordem=(P, W))


def matriz_pena(ponta_mm=(0, 130, 1000)):
    """Pena -> mundo, a prumo na ponta da trança, com a face à vista para trás (+Y)."""
    return Matrix.Translation(Vector(ponta_mm) / 1000) @ Matrix.Rotation(math.pi, 4, "Z")


# ==========================================================================
# Pintura provisória (também serve de receita para o atlas final): campos em props_base.campos
# ==========================================================================

def _cores():
    return carregar_design(AQUI)["cores_pintadas"]


def _cor3(c, n):
    return np.broadcast_to(np.asarray(c, np.float32), (n, 3)).copy()


def pintor_arco(c):
    """Olmo raspado à faca: veio ao comprido, dois nós, uma tira de casca que ficou. Lustro só junto à pega."""
    d = _cores()
    ma, co = {k: B.lin(v) for k, v in d["madeira"].items()}, {k: B.lin(v) for k, v in d["couro"].items()}
    L, zona, mat, nrm = c["loc"], c["zona"], c["mat"], c["nrm"]
    Z = ZONAS
    N = len(L)
    x, z = L[:, 0], L[:, 2]
    y = L[:, 1] - RECUO * (np.maximum(np.abs(z) - 46, 0) / (MEIO - 46)) ** 1.75
    P = np.stack([x, y, z], -1).astype(np.float32)
    # o veio contorna os nós
    for zn, s, _ in NOS:
        g = np.exp(-((z - zn) / 24) ** 2)
        P[:, 0] += s * 5 * g * np.exp(-((x * s - 11) / 9) ** 2)
    tom, rel = B.veio(P, 5, 3.0, 30)
    fibra, mancha = B.ruido(P, 1.3, 41, 2, (1, 1, 20)), B.ruido(L, 60, 42, 3)
    cor = B.tinta(_cor3(ma["base"], N), ma["crista"], np.clip(.32 + .5 * tom + .25 * mancha + .15 * fibra, 0, 1))
    cor = B.tinta(cor, ma["vale"], np.clip(-.55 * tom - .18 * fibra, 0, .75))
    face = np.abs(((x * .22 + z / 90) % 1) - .5) * 2         # facetas de plaina de faca
    h = rel * .7 + .06 * fibra
    rug = .57 + .05 * tom + .04 * fibra
    # costas mais claras, da pele do pau; barriga mais escura, da mão e do sebo
    ba = B.suave(.2, .8, nrm[:, 1])
    cor = B.tinta(cor, ma["vale"], .16 * ba)
    lus = B.suave(210, 60, np.abs(z)) * (.80 + .3 * mancha)
    cor = B.tinta(cor, ma["vale"], .34 * np.clip(lus, 0, 1))
    rug, h = rug - .17 * np.clip(lus, 0, 1), h * (1 - .6 * np.clip(lus, 0, 1)) + .05 * face
    # nós: olho escuro com anéis e uma racha
    for zn, s, k in NOS:
        q = np.hypot((z - zn) * .8, (y + 3) * 1.1) + 60 * (x * s < 4)
        olho = B.suave(7.5, 3.5, q + 1.2 * B.ruido(L, 5, 43, 2))
        an = (.5 + .5 * np.sin(q * 2.1)) * B.suave(15, 6, q)
        cor = B.tinta(cor, ma["casca"], np.clip(.85 * olho + .45 * an, 0, .95))
        h = h + .35 * an - .4 * B.suave(1.2, .4, np.abs(y + 3 + .2 * (z - zn))) * olho
    # falha de casca nas costas da lâmina de cima
    f = B.suave(FALHA[0] - 4, FALHA[0] + 10, z + 7 * fibra) * B.suave(FALHA[1] + 4, FALHA[1] - 12, z + 9 * fibra) * B.suave(8, 5.5, np.abs(x + 4 + 2.2 * B.ruido(L, 13, 44, 3))) * (nrm[:, 1] < -.3)
    cs = B.ruido(L, 3.4, 45, 3, (1, 1, 2.6))
    f = B.suave(.30, .62, f)
    cor = B.tinta(cor, ma["crista"] * 1.1, .8 * 4 * f * (1 - f))                       # beirada raspada
    cor = B.tinta(cor, ma["casca"] * (.85 + .8 * cs)[:, None], f)
    rug, h = rug + .26 * f, h * (1 - f) + f * (.6 + .5 * cs)
    # pontas: roçadas pela corda, encardidas
    pt = B.suave(585, 612, np.abs(z))
    cor = B.tinta(cor, ma["vale"], .38 * pt)
    ent = np.exp(-((np.abs(z) - 619.5) / 3.2) ** 2)
    cor, rug = B.tinta(cor, ma["vale"] * .55, .75 * ent), rug - .08 * ent
    k = mat == "couro"
    if k.any():
        q, r2, h2 = B.couro(L[k], d["couro"])
        zz, an = z[k], np.arctan2(L[k][:, 1], L[k][:, 0]) / (2 * np.pi)
        fr = (zz / 15.5 + an) % 1                             # tira de 15 em espiral, cada volta por cima da outra
        ju = np.exp(-(np.minimum(fr, 1 - fr) / .055) ** 2)
        q = B.tinta(q, co["vinco"], .35 + .25 * np.exp(-(zz / 34) ** 2))
        q = B.tinta(q, co["quina"], .45 * B.suave(.60, .92, fr) * (1 - ju))
        q = B.tinta(q, co["vinco"] * .5, .85 * ju)
        cor[k], rug[k], h[k] = q, np.clip(r2 - .14 * np.exp(-(zz / 40) ** 2), .4, .9), h2 * .6 + .55 * fr - .6 * ju
    return np.clip(cor, 0, 1), np.clip(rug, .36, .95).astype(np.float32), np.zeros(N, np.float32), h.astype(np.float32)


def _linho(L, along, per, d, passo=3.4):
    t = ((along * .60 + per) / passo) % 1
    perna = np.clip(np.sin(np.pi * t), 0, 1) ** .8
    m = B.ruido(L, 10, 81, 3)
    cor = B.tinta(_cor3(B.lin(d["vale"]) * .8, len(L)), B.lin(d["base"]), B.suave(.1, .65, perna))
    cor = B.tinta(cor, B.lin(d["crista"]), np.clip(.6 * B.suave(.6, 1, perna) + .2 * m, 0, 1))
    return cor, np.full(len(L), .88, np.float32), .30 * perna


def pintor_corda(c):
    d = _cores()["linho"]
    L, zona, rel = c["loc"], c["zona"], c["rel"]
    z = L[:, 2]
    cor, rug, h = _linho(L, rel[:, 1], rel[:, 0], d)
    # meio reforçado em 80: fio fino enrolado, encardido dos dedos
    re = B.suave(41, 39.5, np.abs(z)) * (zona == ZONAS["corda"])
    fi = .5 + .5 * np.sin(z * 2 * np.pi / 1.7)
    q = B.tinta(_cor3(B.lin(d["base"]) * .82, len(z)), B.lin(d["vale"]) * .62, np.clip(.62 - .5 * fi + .35 * np.exp(-(z / 16) ** 2), 0, 1))
    cor = cor + (q - cor) * re[:, None]
    rug, h = rug - .16 * re * np.exp(-(z / 22) ** 2), h * (1 - re) + .28 * fi * re
    return np.clip(cor, 0, 1), rug.astype(np.float32), np.zeros(len(z), np.float32), h.astype(np.float32)


def _barbas(u, s, d, larg):
    """Pena: raque clara e barbas a 35°. `u` = mm da raque, `s` = mm ao longo. Devolve cor, rugosidade, altura."""
    a = np.abs(u)
    P = np.stack([a, s, np.sign(u) * 9], -1).astype(np.float32)
    f = (s + a * math.tan(math.radians(55))) / 1.35
    barba = .5 + .5 * np.sin(2 * np.pi * f)
    m, g = B.ruido(P, 16, 91, 3), B.ruido(P, 5, 92, 2)
    cor = B.tinta(_cor3(B.lin(d["base"]), len(u)), B.lin(d["vale"]), np.clip(.30 - .45 * barba + .30 * m + .35 * B.suave(.45, 1, a / larg), 0, .85))
    cor = B.tinta(cor, B.lin(d["raque"]), np.clip(.35 * barba + .25 * g, 0, .6))
    fenda = B.suave(.62, .74, B.ruido(np.stack([a * .15, s + a * 1.43, np.sign(u) * 5], -1).astype(np.float32), 3.4, 93, 1)) * B.suave(.35, .7, a / larg)
    cor = B.tinta(cor, B.lin(d["vale"]) * .55, .8 * fenda)
    return cor, .60 + .05 * m, .16 * barba - .3 * fenda


def _pinta_flecha(L, zona, mat, rel, leve):
    d = _cores()
    ma, pe = {k: B.lin(v) for k, v in d["madeira"].items()}, d["pena"]
    Z = ZONAS
    N = len(L)
    x, y, z = L[:, 0], L[:, 1], L[:, 2]
    tom, r_ = B.veio(L, 13, 2.0, 26)
    fibra = B.ruido(L, 1.1, 46, 2, (1, 1, 18))
    cor = B.tinta(_cor3(ma["base"], N), ma["crista"], np.clip(.40 + .5 * tom + .2 * fibra, 0, 1))
    cor = B.tinta(cor, ma["vale"], np.clip(-.45 * tom + .15 * fibra, 0, .6))
    rug, h = .65 + .05 * tom, r_ * .5
    li = d["linho"]                                          # amarrilho de fio nas duas pontas das penas
    for a, b in ((PENAS[0] - 9, PENAS[0] + 1), (PENAS[1] - 1, PENAS[1] + 8)):
        k = B.suave(a - .3, a + .3, z) * B.suave(b + .3, b - .3, z) * (zona == Z["haste"])
        fi = .5 + .5 * np.sin(z * 2 * np.pi / 1.5)
        cor = B.tinta(cor, B.lin(li["base"]) * (.45 + .55 * fi)[:, None], .95 * k)
        rug, h = rug + .2 * k, h * (1 - k) + .25 * fi * k
    en = B.suave(6, -2, z) * np.isin(zona, [Z["haste"], Z["entalhe"]])
    cor = B.tinta(cor, ma["vale"] * .7, .65 * en)
    ro = np.isin(zona, [Z["romba"], Z["romba_face"]])
    m2, am = B.ruido(L, 8, 47, 3), B.suave(.30, .62, B.ruido(L, 4.2, 48, 2))
    cor = B.tinta(cor, ma["vale"], ro * np.clip(.42 + .4 * m2, 0, .8))
    cor = B.tinta(cor, ma["casca"] * .8, ro * np.clip(.65 * B.suave(FLECHA - 14, FLECHA, z + 4 * m2) + .4 * am, 0, .85))
    h = h - .5 * am * ro
    fa = zona == Z["romba_face"]
    an = np.sin(np.hypot(x + 3, y - 2) * 2.2)
    cor = B.tinta(cor, ma["casca"] * .6, fa * (.35 + .2 * an))
    p = mat == "pena"
    if p.any():
        q, r2, h2 = _barbas(rel[p][:, 0] - HASTE / 2, -rel[p][:, 1], pe, PENAS[2])
        borda = B.suave(PENAS[2] - 2.5, PENAS[2] - .5, rel[p][:, 0] - HASTE / 2)
        q = B.tinta(q, B.lin(pe["raque"]) * 1.1, (.25 if leve else .10) + .35 * borda)
        cor[p], rug[p], h[p] = q, r2, h2
    return cor, rug, h


def pintor_flecha(c):
    cor, r, h = _pinta_flecha(c["loc"], c["zona"], c["mat"], c["rel"], not (c["zona"] == ZONAS["romba"]).any())
    return np.clip(cor, 0, 1), np.clip(r, .4, .95).astype(np.float32), np.zeros(len(r), np.float32), h.astype(np.float32)


def pintor_aljava(c):
    d = _cores()
    co, li = {k: B.lin(v) for k, v in d["couro"].items()}, B.lin(d["linho"]["vale"])
    L, zona, mat = c["loc"], c["zona"], c["mat"]
    Z = ZONAS
    N = len(L)
    x, y, z = L[:, 0], L[:, 1], L[:, 2]
    cor, rug, h = B.couro(L, d["couro"])
    mancha = B.ruido(L, 45, 51, 4)
    sa = np.isin(zona, [Z["saco"], Z["fundo"]])
    # couro mole: dobras atravessadas onde o saco se verga
    dob = B.suave(.13, .02, np.abs(B.ruido(L, 46, 52, 2, (2.4, 1.4, .8)))) * sa * B.suave(-20, -90, z)
    cor, h = B.tinta(cor, co["vinco"], .42 * dob), h - .45 * dob
    cor = B.tinta(cor, co["quina"], np.clip(.5 * B.suave(.1, .6, mancha), 0, .6) * sa)
    # riscos de silva
    ri = B.suave(.70, .82, B.ruido(np.stack([x + .5 * z, y, z - .5 * x], -1).astype(np.float32), 2.2, 53, 1, (14, 14, 1))) * sa * (y < 4)
    cor, h = B.tinta(cor, co["quina"] * 1.25, .60 * ri), h - .18 * ri
    # costura à frente, fundo raspado
    s = -8 + .02 * z
    cx = np.exp(-((x - 27 - s * .3) / 1.2) ** 2) * sa * (y < -8)
    p = B.suave(.62, .42, np.abs((z / 6.5) % 1 - .5) * 2)
    cor = B.tinta(cor, co["vinco"] * .6, .7 * np.exp(-((x - 27 - s * .3) / 3.4) ** 2) * sa * (y < -8) * (1 - cx * p))
    cor, h = B.tinta(cor, li, .8 * cx * p), h + .35 * cx * p - .3 * cx
    cor = B.tinta(cor, co["vinco"], .55 * B.suave(-415, -458, z + 16 * mancha) * sa)
    bo = zona == Z["boca"]
    cor = B.tinta(cor, co["quina"], .50 * bo * (.7 + .5 * mancha))
    rug = np.where(bo, .45 + .06 * mancha, rug + .03)
    de = zona == Z["dentro"]
    cor[de] = B.tinta(cor, co["vinco"] * .40, .9)[de]
    w = mat != "couro"
    if w.any():
        q, r2, h2 = _pinta_flecha(L[w], zona[w], mat[w], c["rel"][w], True)
        so = B.suave(SAEM - 40, SAEM + 25, L[w][:, 2])        # a haste escurece ao entrar no saco
        cor[w], rug[w], h[w] = q * (1 - .75 * so)[:, None], r2, h2
    return np.clip(cor, 0, 1), np.clip(rug, .38, .95).astype(np.float32), np.zeros(N, np.float32), h.astype(np.float32)


def pintor_pena(c):
    d = _cores()
    L, zona, mat, rel = c["loc"], c["zona"], c["mat"], c["rel"]
    N = len(L)
    cor, rug, h = np.zeros((N, 3), np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)
    p = mat == "pena"
    u, s = rel[p][:, 0], rel[p][:, 1]
    q, r, a = _barbas(u, s, d["pena"], 12.0)
    q = B.tinta(q, B.lin(d["pena"]["vale"]) * .75, .55 * B.suave(105, 145, s))                # ponta mais escura, de garça-real
    q = B.tinta(q, B.lin(d["pena"]["raque"]), .55 * B.suave(42, 20, s) * (zona[p] == ZONAS["garca"]))        # penugem clara em baixo
    meio = 1.25 * (1 - .75 * s / 150) + .15
    ra = np.maximum(B.suave(meio, meio * .55, np.abs(u)), 1.0 * (zona[p] == ZONAS["calamo"]))
    q = B.tinta(q, B.lin(d["pena"]["raque"]) * 1.25, .95 * ra)
    cor[p], rug[p], h[p] = q, r * (1 - ra) + .42 * ra, a * (1 - ra) + .5 * ra
    w = ~p
    if w.any():
        cor[w], rug[w], h[w] = _linho(L[w], rel[w][:, 1], rel[w][:, 0], d["linho"], 2.4)
    return np.clip(cor, 0, 1), np.clip(rug, .35, .95).astype(np.float32), np.zeros(N, np.float32), h.astype(np.float32)


PROPS = {"arco": (arco, pintor_arco, 2048, None), "corda": (corda, pintor_corda, 512, None), "flecha": (flecha, pintor_flecha, 1024, "sec_arma"),
         "aljava": (aljava, pintor_aljava, 2048, "sec_aljava"), "pena": (pena, pintor_pena, 512, "sec_tranca3")}


def pintado(nome, versao="cheia", n=None, puxada=None):
    """Prop com a pintura provisória. "arco_armado" = arco, corda e, puxado, a flecha, para a folha."""
    if nome == "arco_armado":
        k = float(puxada or RECUO)
        a, c = pintado("arco", versao, n), pintado("corda", versao, 512)
        for o in (a, c):
            deformar(o, matrizes_do_arco(k))
            for s in o.data.materials:                       # a flecha tem a mesma `madeira`, com outra pintura
                s.name = "arco_" + s.name
        if k > RECUO:
            f = pintado("flecha", versao, 1024)
            f.data.transform(matriz_flecha((0, k, 0), (0, -1, 0), (0, 0, 1)))
        return a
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
            o = pintado(nome, v, 128 if nome == "flecha" else None)         # projétil: atlas de 128, como no design
            for g in list(o.vertex_groups):                  # avulso: sem esqueleto
                o.vertex_groups.remove(g)
            B.exportar(o, AQUI / "props" / f"{arq}.glb")
            print(f"[sancha] {arq}: {o['triangulos']} triângulos, {B.conferir(o)}")
