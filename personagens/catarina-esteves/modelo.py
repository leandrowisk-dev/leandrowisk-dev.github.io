"""Catarina Esteves, "a Rã": lavadeira de Vilar do Ermo. Peças em pecas.py e manto.py, módulos em ../camponeses/comum.

    python3 personagens/catarina-esteves/modelo.py              cheia, leve, imagens e medidas
    ... modelo.py cheia|leve                                    só uma versão
    ... modelo.py imagens [cheia|leve]                          refaz as imagens sem exportar
    ... modelo.py trabalho SAIDA.blend                          peças inteiras, corpo todo e malhas altas
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import blender_lib as bl  # noqa: E402
import manto as MT  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import avesso as AV, corpo as C, montar as MO, superficies as S  # noqa: E402

SLUG = "catarina-esteves"
CLOSES = [("manto cruzado", 16, 8, (0, -.12, 1.06), .56), ("costas: X e nó", 190, 10, (0, .02, 1.02), .62), ("rosto", 10, -2, (0, -.16, 1.37), .30), ("nó do lenço", 24, 34, (0, -.08, 1.42), .36), ("mãos no cabo", 6, 34, (-.12, -.30, .88), .50),
          ("gola a 60 graus", 60, 12, (0, -.08, 1.25), .32), ("cordel de nós", 34, 6, (.13, -.22, .72), .48), ("manga cortada", 70, 8, (.24, -.10, 1.05), .40), ("barra molhada e sapatos", 22, 8, (0, -.12, .22), .80), ("pá do batedor", -20, 40, (-.30, -.48, .76), .46)]
PARES = {"perna_x_saia": (["_pernas"], ["vestido_saia"], lambda V: V[:, 2] > .16), "corpo_x_vestido": (["_tronco"], ["vestido_corpo"], None), "vestido_x_manto": (["vestido_corpo"], ["manto_E", "manto_D"], None),
         "cabeca_x_lenco": (["cabeca"], ["lenco"], None)}
PROVA = ("parada", "passo", "golpe", "erguido", "ajoelhado", "agachado")


def sob_o_manto(V):
    """Quanto o vestido pode recuar sob o manto: a costura da manga não anda, senão abre."""
    return .012 * (np.abs(V[:, 0]) < .225)


CAMADAS = [("manto_E", "vestido_corpo", PE.CY, sob_o_manto), ("manto_D", "vestido_corpo", PE.CY, sob_o_manto),
           ("vestido_saia", "saia_avesso", PE.CY, .030), ("vestido_saia", "saia_de_baixo", PE.CY, .010)]
QUADRO = ((-.10, -.08, .76), 1.62)
LIMITE = {"cheia": 18000, "leve": 5000}
PX = {"cheia": 2048, "leve": 512}
DENS = {"forro": .35, "cabeca": 1.8, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.3, "mao_D": 1.3, "cabelo": 1.1, "cabelo_solto": 1.0, "sobrancelha": 1.3, "vestido_saia": .85, "saia_avesso": .35, "saia_de_baixo": .5, "vestido_corpo": .85, "manto_E": 1.05, "manto_D": 1.05,
        "batedor": 1.1, "cordel": 1.5, "meia_E": .3, "meia_D": .3, "sapato_E": .9, "sapato_D": .9, "lenco": 1.05, "manga_boca_E": .5, "manga_boca_D": .5}


def cena():
    d = bl.carregar_design(AQUI)
    d["humano"] = {**d["humano"], **PE.MACROS, "alvos": {**d["humano"]["alvos"], **PE.ALVOS}}
    bl.preparar_cena()
    m = bl.materiais_da_paleta(d["paleta"], d["materiais"])
    c = C.Corpo(d, m, PE.NOMES)
    C.ossos_extras(c, PE.ossos(c))
    c.ob.hide_render = True
    c.design = d
    return c


def construir(c, versao):
    leve = versao == "leve"
    gola = PE.gola_de(c)
    p = {**PE.pele(c, leve, gola), **PE.pelos(c, leve)}
    ro, altas = PE.roupa(c, leve, gola)
    p.update(ro)
    le, lalta = PE.lenco(c, leve, p["cabelo"])
    p.update(le)
    b = c.arm.data.bones
    p["batedor"] = MO.de_prop(PR.batedor(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_batedor)
    x, z = PE.CORDEL
    p["cordel"] = MO.de_prop(PR.cordel(versao), c, "sec_cordel", np.array(PR.matriz_cordel((x * 1000, PE.Y_CORDEL * 1000, z * 1000), 12)), PR.pintor_cordel)
    acertar(c, p, altas)
    return p, {**p, "vestido_alta": altas["vestido"], "lenco_alta": lalta}


def prova(c):
    """Pernas e tronco do corpo inteiro, só para medir folga."""
    a = c.alta
    pe = a.W[:, [c.i(s + x) for s in ("Left", "Right") for x in ("UpLeg", "Leg", "Foot", "ToeBase")]].sum(1)
    tr = a.W[:, [c.i(x) for x in ("Spine", "Spine1", "Spine2")]].sum(1)
    f = np.maximum(a.F, 0)
    return a.filtra((pe[f] > .5).all(1)), a.filtra((tr[f] > .8).all(1))


def a_vista(p, vc, poses):
    """Faces do vestido de onde se vê a rua em alguma pose: o braço à frente levanta a beira do manto e descobre a axila."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from comum import malha as M
    outros = [m for k, m in p.items() if k[0] != "_" and k != "vestido_corpo"]
    T, n = [], 0
    for m in outros:
        T.append(m.tris()[0] + n)
        n += len(m.V)
    T = [tuple(int(i) for i in t) for t in np.vstack(T)]
    g = np.arange(24) * np.pi * (3 - 5 ** .5)
    h = np.linspace(-.35, .85, 24)
    D = np.c_[np.cos(g) * np.sqrt(1 - h * h), np.sin(g) * np.sqrt(1 - h * h), h]
    ve = np.zeros(len(vc.F), int)
    for ps in poses:
        pos = (lambda m: m.V) if ps is None else ps.malha
        b = BVHTree.FromPolygons([tuple(v) for v in np.vstack([pos(m) for m in outros])], T)
        q = M.Malha(pos(vc), vc.F, sup="?")
        N, C_ = _normais(q), q.centros()
        for i in range(len(C_)):
            o = Vector(C_[i] + N[i] * .0008)
            ve[i] += sum(b.ray_cast(o, Vector(d), 3.)[0] is None for d in D if d @ N[i] > .15)
    return ve > 0


def _normais(m):
    A = m.V[np.maximum(m.F, 0)]
    n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]


def acertar(c, p, altas):
    """Recua o que está por dentro e apareceria nas poses de prova; tira o vestido que o manto cobre."""
    from comum import avental as AE
    c.pecas = p
    v = p["vestido_saia"]
    c.saia_prova = v.filtra(np.ones(len(v.F), bool))
    p["_pernas"], p["_tronco"] = prova(c)
    ps = [None] + [PZ.POSES[k](c)[0] for k in PROVA]
    del p["_pernas"], p["_tronco"]
    vc = p["vestido_corpo"]
    esc = MT.cobre(altas["manto"], vc.V)
    f = np.maximum(vc.F, 0)
    p["vestido_corpo"] = vc.filtra(~esc[f].all(1) | a_vista(p, vc, ps[:-1]))
    print("vestido sob o manto: saem", int(vc.n_tris() - p["vestido_corpo"].n_tris()), "triângulos", flush=True)
    print("camadas (mm que sobram):", AE.recuar_camadas(c, p, ps, CAMADAS), flush=True)
    b = p["saia_de_baixo"]
    if len(b.V) % 4 == 0 and b.n_tris() > 100:               # quatro anéis: o verso continua 3 mm por dentro da frente que recuou
        q = b.V.reshape(4, -1, 3)
        eixo = np.array([0, PE.CY])
        for i, j in ((2, 1), (3, 0)):
            r = q[j][:, :2] - eixo
            q[i][:, :2] = eixo + r * (1 - .003 / np.linalg.norm(r, axis=1))[:, None]


def sem_placa(ob, J, inf, p):
    """Leve: o remendo do joelho fica só pintado na textura da saia (`materiais.py`). A placa de 25 pontos não acompanhava o pano e se levantava dele nas ações.
    Ela nasce e só sai aqui, depois do atlas, com as faces do `forro` que são o verso dela: assim UV, mapas e o resto da malha ficam como eram.
    `acerto_manto.json` já está nos índices de depois do corte."""
    import bmesh
    fora = J.sup == inf["sup"].index("aveia__remendo")
    fica = np.where(~fora)[0]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    fs = [bm.faces[int(i)] for i in np.where(fora)[0]]
    bmesh.ops.delete(bm, geom=fs, context="FACES")           # leva também os pontos e arestas que só elas usavam
    bm.to_mesh(ob.data)
    bm.free()
    antes = np.r_[0, np.cumsum(~fora)]                       # face antiga -> face nova
    usa = lambda F: np.isin(np.arange(len(J.V)), F[F >= 0])  # noqa: E731
    v = ~(usa(J.F[fora]) & ~usa(J.F[fica]))                  # só os pontos da placa saem; os índices dos outros têm de bater com o objeto
    novo = np.r_[np.cumsum(v) - 1, -1]
    N = J.copia()
    N.V, N.W, N.cor, N.Nc = J.V[v], J.W[v], J.cor[v], None if J.Nc is None else J.Nc[v]
    N.F, N.UV, N.sup, N.ilha, N.UV01 = novo[J.F[fica]], J.UV[fica], J.sup[fica], J.ilha[fica], J.UV01[fica]
    N.props = [(int(antes[a]), int(antes[b]), q) for a, b, q in getattr(J, "props", [])]
    N.tintas = [(int(antes[a]), int(antes[b]), q) for a, b, q in getattr(J, "tintas", []) if antes[b] > antes[a]]
    inf["fx"] = {k: (int(antes[a]), int(antes[b])) for k, (a, b) in inf["fx"].items() if k != "remendo"}
    inf["por_peca"] = {k: N.filtra(np.arange(a, b)).n_tris() for k, (a, b) in inf["fx"].items()}
    inf.update(triangulos=N.n_tris(), vertices=len(N.V))
    if len(ob.data.vertices) != len(N.V) or [tuple(f.vertices) for f in ob.data.polygons] != [tuple(int(i) for i in f if i >= 0) for f in N.F]:
        raise ValueError("sem_placa: o objeto e a malha ficaram diferentes")
    p.pop("remendo")
    return N


def gerar(versao, exporta=True, c=None):
    c = c or cena()
    p, inteiras = construir(c, versao)
    p["_pernas"], p["_tronco"] = prova(c)
    AV.fechar(c, p, PZ.POSES, versao, LIMITE[versao])
    medida = {k: p.pop(k) for k in ("_pernas", "_tronco")}
    ob, J, inf = MO.montar(c, p, SLUG, versao, PX[versao], DENS, S.tabela(c.paleta))
    if versao == "leve":
        J = sem_placa(ob, J, inf, p)
    p.update(medida)
    c.pecas = p
    if exporta:
        MO.exportar(ob, c, AQUI, SLUG, versao, PE.VOLTA)
    print(f"[{SLUG}] {versao}:", {k: v for k, v in inf.items() if k != "sup"}, flush=True)
    return c, ob, J, p, inteiras, inf


def medir(c, ps, p, pose):
    """Folgas do design: cabo ao vestido 15 ou mais, dedos ao pano 10 ou mais. Em mm."""
    from comum import gerar as G
    so_mao = lambda m: m.filtra(abs(m.centros()[:, 0]) > c.junta["LeftHand"][0])  # noqa: E731
    pano = [p[k] for k in ("vestido_saia", "vestido_corpo", "faixa", "manto_E", "manto_D")]
    return dict(cabo_vestido=G.distancia(ps, [p["batedor"]], pano), mao_direita_pano=G.distancia(ps, [so_mao(p["mao_D"])], pano), mao_esquerda_pano=G.distancia(ps, [so_mao(p["mao_E"])], pano),
                sola_chao=round(float(min(ps.malha(p["sapato_E"])[:, 2].min(), ps.malha(p["sapato_D"])[:, 2].min())) * 1000, 1))


if __name__ == "__main__":
    from comum import gerar as G
    G.rodar(sys.modules[__name__], PZ, sys.argv[1:])
