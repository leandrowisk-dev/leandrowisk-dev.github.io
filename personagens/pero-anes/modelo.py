"""Pero Anes, "o Moinha": malhador de Vilar do Ermo. Peças em pecas.py, módulos em ../camponeses/comum.

    python3 personagens/pero-anes/modelo.py                  cheia, leve, imagens e medidas
    ... modelo.py cheia|leve                                    só uma versão
    ... modelo.py imagens [cheia|leve]                          refaz as imagens sem exportar
    ... modelo.py trabalho SAIDA.blend                          peças inteiras, corpo todo e malhas altas
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import acerto as AT  # noqa: E402
import blender_lib as bl  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import avesso as AV, corpo as C, montar as MO, superficies as S  # noqa: E402

SLUG = "pero-anes"
QUADRO = ((.02, -.60, .70), 2.02)
CLOSES = [("camisa curvada", 60, 12, (0, -.16, .98), 1.0), ("costas", 188, 28, (0, -.08, .98), .95), ("rosto e touca", 14, 0, (0, -.36, 1.31), .36), ("mãos no cabo", 14, 30, (-.13, -.36, .90), .70), ("alecrim no ombro", 30, 12, (.12, -.26, 1.16), .34),
          ("touca de lado e nó", 78, 4, (0, -.30, 1.27), .42), ("calça, cordões e remendos", 12, 6, (0, .0, .36), .86), ("gola e nuca", 170, 40, (0, -.22, 1.24), .46), ("elo do mangual", 60, 4, (.34, -1.17, .96), .30), ("abertura do lado", 90, 4, (.1, .02, .76), .62)]
PARES = {"perna_x_camisa": (["calca_E", "calca_D"], ["camisa_frente", "camisa_costas"], None), "corpo_x_camisa": (["_tronco"], ["camisa_corpo", "camisa_frente", "camisa_costas"], None), "braco_x_manga": (["mao_E", "mao_D"], ["manga_E", "manga_D"], None),
         "cabeca_x_touca": (["cabeca"], ["touca"], None)}
PROVA = ("parada", "passo", "golpe", "ajoelhado", "agachado")
CAMADAS = [("camisa_frente", "camisa_avesso_frente", PE.CY, .030), ("camisa_costas", "camisa_avesso_costas", PE.CY, .030)]
LIMITE = {"cheia": 18000, "leve": 5000}
PX = {"cheia": 2048, "leve": 512}
DENS = {"forro": .35, "cabeca": 1.8, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.25, "mao_D": 1.25, "cabelo": 1.1, "sobrancelha": 1.3, "sobrancelha_fios": 1.2, "camisa_corpo": .95, "camisa_frente": .90, "camisa_costas": .95, "camisa_avesso_frente": .35, "camisa_avesso_costas": .35,
        "manga_E": .85, "manga_D": .85, "manga_boca_E": .4, "manga_boca_D": .4, "calca_E": .70, "calca_D": .70, "sapato_E": .9, "sapato_D": .9, "touca": 1.1, "cabo": 1.05, "pirtigo": 1.15, "elo": 1.5, "alecrim": 1.6}


def tabela(paleta):
    """Superfícies provisórias dele por cima das comuns."""
    f = S.tabela(paleta)
    t = {"barro": lambda x, y, c: S.sarja(x, y, c, .0026), "calca": lambda x, y, c: S.trama(x, y, c, .0032, .16, .95), "touca": lambda x, y, c: S.trama(x, y, c, .0015, .10, .90), "alecrim": lambda x, y, c: S.fosco(x, y, c, .85)}
    return lambda n: t.get(n) or t.get(n.split("__")[0]) or f(n)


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
    to, talta = PE.touca(c, leve)
    p.update(to)
    # ---- props ----
    A = c.arm.data.bones["sec_arma"].matrix_local
    E, P = PR.elos()
    p["cabo"] = MO.de_prop(PR.cabo(versao), c, "sec_arma", A, PR.pintor_cabo)
    p["elo"] = MO.de_prop(PR.elo(versao), c, "sec_elo", A @ E, PR.pintor_elo)
    p["pirtigo"] = MO.de_prop(PR.pirtigo(versao), c, "sec_pirtigo", A @ E @ P, PR.pintor_pirtigo)
    mt = PE.alecrim_lugar(altas["camisa"])
    al = MO.de_prop(PR.alecrim(versao), c, "Spine2", mt, PR.pintor_alecrim)
    from comum import avental as AE
    pt = mt[:3, 3] - mt[:3, 2] * .004                        # rígido: os pesos da camisa num ponto só
    al.W = np.repeat(AE.pesos_de(altas["camisa"], pt[None], 6), len(al.V), 0)
    p["alecrim"] = al
    acertar(c, p)
    return p, {**p, "camisa_alta": altas["camisa"], "touca_alta": talta}


def prova(c):
    """Pernas e tronco do corpo inteiro, só para medir folga."""
    a = c.alta
    pe = a.W[:, [c.i(s + x) for s in ("Left", "Right") for x in ("UpLeg", "Leg")]].sum(1)
    tr = a.W[:, [c.i(x) for x in ("Spine", "Spine1", "Spine2")]].sum(1)
    f = np.maximum(a.F, 0)
    return a.filtra((pe[f] > .5).all(1)), a.filtra((tr[f] > .8).all(1))


def acertar(c, p):
    """Recua o que está por dentro e apareceria nas poses de prova."""
    from comum import avental as AE
    c.pecas = p
    p["_pernas"], p["_tronco"] = prova(c)
    ps = [None] + [PZ.POSES[k](c)[0] for k in PROVA]
    del p["_pernas"], p["_tronco"]
    print("camadas (mm que sobram):", AE.recuar_camadas(c, p, ps, CAMADAS), flush=True)


def gerar(versao, exporta=True, c=None):
    c = c or cena()
    p, inteiras = construir(c, versao)
    p["_pernas"], p["_tronco"] = prova(c)
    c.pecas = p
    ps = [(None, 1.)] + [(PZ.POSES[k](c)[0], w) for k, w in (("parada", 3.), ("passo", 1.5), ("golpe", 1.))]
    livre = LIMITE[versao] - sum(x.n_tris() for k, x in p.items() if k[0] != "_") - 4
    # o verso do verso atravessava as quedas da camisa: essas peças ficam sem ele
    fo, rel = AV.forro(p, ps, livre, fora=("camisa_avesso_frente", "camisa_avesso_costas", "camisa_beira_frente", "camisa_beira_costas", "manga_boca_E", "manga_boca_D"))
    if fo is not None:                                       # na axila o verso furava a dobra que o braço fecha
        ce = fo.centros()
        axila = (abs(ce[:, 0]) > .125) & (abs(ce[:, 0]) < .215) & (ce[:, 2] > 1.13) & (ce[:, 2] < 1.255)
        if versao == "leve":                                 # na leve só furam as faces que a dobra estica; as outras tapam frestas
            q, P = np.where(fo.F >= 0, fo.F, fo.F[:, :1]), ps[1][0].malha(fo)
            lado = lambda V: np.linalg.norm(V[q] - V[np.roll(q, 1, 1)], axis=2).max(1)  # noqa: E731
            axila = (abs(ce[:, 0]) > .100) & (ce[:, 2] > 1.05) & (lado(P) > .045) & (lado(P) > 1.8 * lado(fo.V))
        p["forro"] = fo.filtra(~axila)
    print(f"forro {versao}: cabiam {livre}", rel, flush=True)
    medida = {k: p.pop(k) for k in ("_pernas", "_tronco")}
    ob, J, inf = MO.montar(c, p, SLUG, versao, PX[versao], DENS, tabela(c.paleta))
    print("acerto final:", AT.acertar(ob, versao), "vértices", flush=True)
    p.update(medida)
    c.pecas = p
    if exporta:
        MO.exportar(ob, c, AQUI, SLUG, versao, PE.VOLTA)
    print(f"[{SLUG}] {versao}:", {k: v for k, v in inf.items() if k != "sup"}, flush=True)
    return c, ob, J, p, inteiras, inf


def medir(c, ps, p, pose):
    """Folgas do design: cabo à camisa 40 ou mais, dedos 10, touca à gola 20, pau ao chão. Em mm."""
    from comum import gerar as G
    so_mao = lambda m: m.filtra(abs(m.centros()[:, 0]) > c.junta["LeftHand"][0])  # noqa: E731
    ca = [p[k] for k in ("camisa_corpo", "camisa_frente", "camisa_costas")]
    return dict(cabo_camisa=G.distancia(ps, [p["cabo"]], ca), mao_direita_camisa=G.distancia(ps, [so_mao(p["mao_D"])], ca), mao_esquerda_camisa=G.distancia(ps, [so_mao(p["mao_E"])], ca), touca_gola=G.distancia(ps, [p["camisa_gola"]], [p["touca"], p["touca_barra"]]),
                pau_chao=round(float(ps.malha(p["pirtigo"])[:, 2].min()) * 1000, 1), sola_chao=round(float(min(ps.malha(p["sapato_E"])[:, 2].min(), ps.malha(p["sapato_D"])[:, 2].min())) * 1000, 1), **curvatura(ps, p))


def curvatura(ps, p):
    """Prova da camisa: folga das costas ao corpo, aresta mais esticada e faces da frente que se dobram sobre si."""
    fr, co = p["camisa_frente"], p["camisa_costas"]
    out = {}
    from mathutils import Vector
    b = p["_tronco"]
    B = type(b)(ps.malha(b), b.F, sup="?").bvh()
    V, z = ps.malha(co), co.V[:, 2]
    s = []
    for v in V[(z > .90) & (abs(co.V[:, 0]) < .13)]:
        h = B.find_nearest(Vector(v), .15)
        if h[0] is not None:
            s.append((Vector(v) - h[0]).dot(h[1]))
    out["folga_costas"] = round(float(min(s)) * 1000, 1)
    for k, m in (("frente", fr), ("costas", co), ("ombros", p["camisa_corpo"])):
        E = m.arestas()
        a0, a1 = (np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) for X in (m.V, ps.malha(m)))
        g = a0 > .008
        q = a1[g] / a0[g]
        i = E[g][q.argmax()]
        out["estica_" + k] = (round(float(np.percentile(q, 98)), 2), round(float(q.max()), 2), np.round(m.V[i[0]], 2).tolist())
    n0 = fr.normais()
    F = fr.F[fr.F[:, 3] >= 0]
    X = ps.malha(fr)
    n1 = np.cross(X[F[:, 2]] - X[F[:, 0]], X[F[:, 3]] - X[F[:, 1]])
    n1 /= np.maximum(np.linalg.norm(n1, axis=1, keepdims=True), 1e-12)
    m0 = np.cross(fr.V[F[:, 2]] - fr.V[F[:, 0]], fr.V[F[:, 3]] - fr.V[F[:, 1]])
    s0 = np.sign((m0 * n0[F].mean(1)).sum(1))
    fora = np.tile([0, -1., 0], (len(F), 1)) @ ps.delta("Spine1")[:3, :3].T
    lado = abs(fr.V[F].mean(1)[:, 0]) < .12
    out["frente_dobrada"] = int(((n1 * s0[:, None] * fora).sum(1)[lado] < -.2).sum())
    return out


if __name__ == "__main__":
    from comum import gerar as G
    G.rodar(sys.modules[__name__], PZ, sys.argv[1:])
