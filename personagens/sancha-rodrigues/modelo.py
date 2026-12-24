"""Sancha Rodrigues, "a Garça": caçadora de Vilar do Ermo. Peças em pecas.py, módulos em ../camponeses/comum.

    python3 personagens/sancha-rodrigues/modelo.py                  cheia, leve, imagens e medidas
    ... modelo.py cheia|leve                                    só uma versão
    ... modelo.py imagens [cheia|leve]                          refaz as imagens sem exportar
    ... modelo.py trabalho SAIDA.blend                          peças inteiras, corpo todo e malhas altas
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import blender_lib as bl  # noqa: E402  (traz o bpy, que traz o mathutils)
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import assento as AS, avental as AE, avesso as AV, corpo as C, malha as M, montar as MO, superficies as S  # noqa: E402

SLUG = "sancha-rodrigues"
CLOSES = [("rosto", 22, 0, (.03, -.12, 1.62), .30), ("cabeça de lado", 80, 4, (.02, -.03, 1.62), .34), ("trança e pena", 172, 6, (0, .10, 1.26), .80), ("arco na mão", 20, 8, (.24, -.28, 1.06), .42), ("aljava", -100, 6, (-.22, .02, .90), .74),
          ("cinto e nó", 10, 4, (.02, -.12, .98), .50), ("fenda e camisa", 84, 4, (.16, -.03, .74), .56), ("manga atada e tira", 60, 14, (.24, -.18, 1.12), .36), ("gola", 8, 16, (0, -.08, 1.44), .30), ("sapatos", 20, 6, (0, -.10, .12), .50)]
PROVA = ("parada", "passo", "golpe", "ajoelhado", "agachado")
CAMADAS = [("tunica_frente", "camisa_nesga", PE.CY, .012), ("tunica_tras", "camisa_nesga", PE.CY, .012)]
PARES = {"perna_x_tunica": (["_pernas", "calca_E", "calca_D"], ["tunica_frente", "tunica_tras"], None), "corpo_x_tunica": (["_tronco"], ["tunica_corpo"], None), "perna_x_calca": (["_pernas"], ["calca_E", "calca_D"], None), "tranca_x_tunica": (["tranca"], ["tunica_corpo"], None)}
QUADRO = ((.08, -.10, .89), 1.82)
LIMITE = {"cheia": 18000, "leve": 5000}
PX = {"cheia": 2048, "leve": 512}
DENS = {"forro": .35, "cabeca": 1.8, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.3, "mao_D": 1.3, "cabelo": 1.1, "cabelo_solto": .8, "sobrancelha": 1.3, "tranca": 1., "tunica_corpo": .95, "tunica_frente": .90, "tunica_tras": .90, "tunica_frente_avesso": .4, "tunica_tras_avesso": .4,
        "manga_E": .85, "manga_D": .85, "calca_E": .65, "calca_D": .65, "camisa_nesga": .5, "sapato_E": .9, "sapato_D": .9, "arco": 1.0, "corda": .8, "aljava": .9, "flecha": 1., "pena": 1.3, "tira_antebraco": 1.2}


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
    gola = PE.gola_de(c, leve)
    p = {**PE.pele(c, leve, gola), **PE.pelos(c, leve)}
    ro, altas = PE.roupa(c, leve, gola)
    p.update(ro)
    tr, ponta = PE.tranca(c, leve, altas["tunica"], p["cabelo"])
    p.update(tr)
    # ---- props ----
    b = c.arm.data.bones
    T = b["sec_arco"].matrix_local
    p["arco"] = MO.de_prop(PR.arco(versao), c, None, T, PR.pintor_arco)
    p["corda"] = MO.de_prop(PR.corda(versao), c, None, T, PR.pintor_corda)
    p["flecha"] = MO.de_prop(PR.flecha(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_flecha)
    p["aljava"] = MO.de_prop(PR.aljava(versao), c, "sec_aljava", np.array(PR.matriz_aljava()), PR.pintor_aljava)
    p["pena"] = MO.de_prop(PR.pena(versao), c, "sec_tranca3", np.array(PR.matriz_pena(tuple(1000 * ponta))), PR.pintor_pena)
    esconder(c, p)
    return p, {**p, "tunica_alta": altas["tunica"]}


def esconder(c, p):
    """Acerta as camadas que se tocam e tira o que nenhuma pose de prova mostra."""
    ks = ("calca_E", "calca_D", "camisa_nesga", "camisa_gola", "punho_E", "punho_D", "tunica_frente_avesso", "tunica_tras_avesso", "calca_pe_E", "calca_pe_D")
    antes = {k: p[k].n_tris() for k in ks}
    c.pecas = p
    c.poses = {k: f(c)[0] for k, f in PZ.POSES.items()}
    ps = [None] + [c.poses[k] for k in PROVA]
    sobra = AE.recuar_camadas(c, p, ps, CAMADAS)
    leve = p["tunica_frente"].n_tris() < 250
    sobra["calca"] = AS.passar([p["calca_E"], p["calca_D"]], [p["tunica_frente"], p["tunica_tras"]], ps, margem=.0070 if leve else .0045, alcance=.035, teto=.026 if leve else .012, mexe=lambda V: M.liso(.56, .66, V[:, 2]))
    print("camadas (mm que sobram):", sobra, flush=True)
    for k in ks:
        p[k] = p[k].filtra(a_vista(p, k, [None, *c.poses.values()]))
    print("escondido:", {k: v - p[k].n_tris() for k, v in antes.items()}, flush=True)


def a_vista(p, nome, poses):
    """Faces de `nome` de onde se vê a rua em alguma pose."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    vc = p[nome]
    outros = [m for k, m in p.items() if k[0] != "_" and k != nome]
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
        A = q.V[np.maximum(q.F, 0)]
        N = M.unit(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]))
        C_ = q.centros()
        for i in range(len(C_)):
            if ve[i] < 1:
                o = Vector(C_[i] + N[i] * .0008)
                ve[i] += sum(b.ray_cast(o, Vector(d), 3.)[0] is None for d in D if d @ N[i] > .15)
    v = np.zeros(len(vc.V) + 1, bool)                        # uma volta de tolerância
    v[vc.F[ve > 0]] = True
    v[-1] = False
    return (ve > 0) | v[vc.F].any(1)


def prova(c):
    """Pernas e tronco do corpo inteiro, só para medir folga."""
    a = c.alta
    pe = a.W[:, [c.i(s + x) for s in ("Left", "Right") for x in ("UpLeg", "Leg")]].sum(1)
    tr = a.W[:, [c.i(x) for x in ("Spine", "Spine1", "Spine2")]].sum(1)
    f = np.maximum(a.F, 0)
    return a.filtra((pe[f] > .5).all(1)), a.filtra((tr[f] > .8).all(1))


def gerar(versao, exporta=True, c=None):
    c = c or cena()
    p, inteiras = construir(c, versao)
    p["_pernas"], p["_tronco"] = prova(c)
    AV.fechar(c, p, PZ.POSES, versao, LIMITE[versao])
    medida = {k: p.pop(k) for k in ("_pernas", "_tronco")}
    ob, J, inf = MO.montar(c, p, SLUG, versao, PX[versao], DENS, S.tabela(c.paleta))
    p.update(medida)
    c.pecas = p
    if exporta:
        MO.exportar(ob, c, AQUI, SLUG, versao, PE.VOLTA)
    print(f"[{SLUG}] {versao}:", {k: v for k, v in inf.items() if k != "sup"}, flush=True)
    return c, ob, J, p, inteiras, inf


def medir(c, ps, p, pose):
    """Folgas do design, em mm: corda ao antebraço 60 (10 no tiro), arco ao corpo, mãos ao pano, sola ao chão."""
    from comum import gerar as G
    so_mao = lambda m, k: m.filtra(abs(m.centros()[:, 0]) > c.junta[k + "Hand"][0] * (1 if k == "Left" else -1))  # noqa: E731
    braco = [p["manga_E"], p["punho_E"], p["tira_antebraco"]]
    pano = [p[k] for k in ("tunica_corpo", "tunica_frente", "tunica_tras")]
    return dict(corda_antebraco=G.distancia(ps, [p["corda"]], braco), corda_rosto=G.distancia(ps, [p["corda"]], [p["cabeca"]]), corda_tronco=G.distancia(ps, [p["corda"]], pano), arco_corpo=G.distancia(ps, [p["arco"]], [*pano, p["calca_E"], p["calca_D"], p["cabeca"]]),
                mao_direita_pano=G.distancia(ps, [so_mao(p["mao_D"], "Right")], pano), mao_esquerda_pano=G.distancia(ps, [so_mao(p["mao_E"], "Left")], pano), aljava_pano=G.distancia(ps, [p["aljava"]], pano),
                sola_chao=round(float(min(ps.malha(p["sapato_E"])[:, 2].min(), ps.malha(p["sapato_D"])[:, 2].min())) * 1000, 1))


if __name__ == "__main__":
    from comum import gerar as G
    G.rodar(sys.modules[__name__], PZ, sys.argv[1:])
