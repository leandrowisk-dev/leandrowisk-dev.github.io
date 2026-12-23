"""Maria Afonso, "a Fornada": padeira de Vilar do Ermo. Peças em pecas.py, módulos em ../camponeses/comum.

    python3 personagens/maria-afonso/modelo.py                  cheia, leve, imagens e medidas
    ... modelo.py cheia|leve                                    só uma versão
    ... modelo.py imagens [cheia|leve]                          refaz as imagens sem exportar
    ... modelo.py trabalho SAIDA.blend                          peças inteiras, corpo todo e malhas altas
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import acerto as AC  # noqa: E402
import blender_lib as bl  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import avesso as AV, corpo as C, montar as MO, superficies as S  # noqa: E402

SLUG = "maria-afonso"
CLOSES = [("avental", 18, 8, (0, -.10, .84), .72), ("costas: laço e pregas", 200, 10, (0, 0, .80), .80), ("rosto", 10, -2, (0, -.20, 1.62), .30), ("nó do lenço", 205, 14, (0, 0, 1.55), .42), ("mãos no cabo", 20, 30, (-.06, -.28, .98), .62),
          ("gola a 60 graus", 60, 12, (0, -.10, 1.50), .34), ("carimbo", 14, 6, (0, -.24, 1.25), .40), ("rolo da manga", 62, 8, (.28, -.14, 1.18), .40), ("barra e sapatos", 25, 8, (0, -.12, .20), .74), ("disco da pá", 30, 48, (.88, -.78, .80), .46)]
PARES = {"perna_x_saia": (["_pernas"], ["vestido_saia"], lambda V: V[:, 2] > .16), "saia_x_avental": (["vestido_saia"], ["avental_saia"], None), "corpo_x_vestido": (["_tronco"], ["vestido_corpo"], None),
         "cabeca_x_lenco": (["cabeca"], ["lenco"], None), "vestido_x_peito": (["vestido_corpo"], ["avental_peito"], None)}
PROVA = ("parada", "passo", "golpe", "ajoelhado", "agachado")
CAMADAS = [("avental_saia", "avental_avesso", PE.CY, .030), ("avental_saia", "vestido_saia", PE.CY, PE.recuo_sob_avental), ("avental_peito", "vestido_corpo", PE.CY, .012), ("vestido_saia", "saia_avesso", PE.CY, .030), ("vestido_saia", "saia_de_baixo", PE.CY, .010)]
QUADRO = ((.20, -.06, .87), 2.04)            # a pá ocupa 1,8 m
LIMITE = {"cheia": 18000, "leve": 5000}
PX = {"cheia": 2048, "leve": 512}
DENS = {"forro": .35, "cabeca": 1.8, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.3, "mao_D": 1.3, "cabelo": 1.2, "cabelo_solto": 1.0, "cabelo_fundo": .4, "sobrancelha": 1.3, "avental_saia": 1.0, "avental_avesso": .45, "avental_peito": 1.05, "vestido_saia": .72, "saia_avesso": .35, "saia_de_baixo": .5,
        "vestido_corpo": .85, "carimbo": 1.7, "pa": .95, "meia_E": .3, "meia_D": .3, "sapato_E": .9, "sapato_D": .9, "lenco": 1.05, "sup:farinha__avesso": .45}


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
    lb, lo, lalta, _, no, pno = PE.lenco(c, leve)
    p["lenco"], p["lenco_barra"] = lb, lo
    from comum.malha import Malha, juntar
    chao = juntar([Malha(m.V, m.F, sup="?") for m in (altas["vestido"], ro["camisa_gola"], lalta)]).bvh()
    n = juntar(no, "lenco_no")
    n.W = c.w(len(n.V), Head=1)
    p["lenco_no"], p["lenco_pontas"] = n, PE.lenco_pontas(c, pno, chao, leve)
    # ---- props ----
    b = c.arm.data.bones
    p["pa"] = MO.de_prop(PR.pa(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_pa)
    mt, volta = PE.carimbo_lugar(c, [altas["vestido"], altas["avental"], ro["camisa_gola"], ro["avental_alca"]], gola, leve)
    p["carimbo"] = MO.de_prop(PR.pesar_carimbo(PR.carimbo(versao, cordao=volta)), c, None, mt, PR.pintor_carimbo)
    acertar(c, p)
    return p, {**p, "vestido_alta": altas["vestido"], "lenco_alta": lalta, "vestido_saia_alta": altas["saia"]}


def prova(c):
    """Pernas e tronco do corpo inteiro, só para medir folga."""
    a = c.alta
    pe = a.W[:, [c.i(s + x) for s in ("Left", "Right") for x in ("UpLeg", "Leg", "Foot", "ToeBase")]].sum(1)
    tr = a.W[:, [c.i(x) for x in ("Spine", "Spine1", "Spine2")]].sum(1)
    f = np.maximum(a.F, 0)
    return a.filtra((pe[f] > .5).all(1)), a.filtra((tr[f] > .8).all(1))


def acertar(c, p):
    """Recua o que está por dentro e apareceria nas poses de prova."""
    from comum import avental as AE
    c.pecas = p
    v = p["vestido_saia"]
    c.saia_prova = v.filtra(np.ones(len(v.F), bool))         # como era antes do recuo: é ela que as pernas empurram nas provas
    p["_pernas"], p["_tronco"] = prova(c)
    ps = [None] + [PZ.POSES[k](c)[0] for k in PROVA]
    del p["_pernas"], p["_tronco"]
    print("camadas (mm que sobram):", AE.recuar_camadas(c, p, ps, CAMADAS), flush=True)


def gerar(versao, exporta=True, c=None):
    c = c or cena()
    p, inteiras = construir(c, versao)
    p["_pernas"], p["_tronco"] = prova(c)
    AV.fechar(c, p, PZ.POSES, versao, LIMITE[versao])
    medida = {k: p.pop(k) for k in ("_pernas", "_tronco")}
    ob, J, inf = MO.montar(c, p, SLUG, versao, PX[versao], DENS, S.tabela(c.paleta))
    print("acerto do cabelo:", AC.acertar(ob, versao), "vértices", flush=True)
    p.update(medida)
    c.pecas = p
    if exporta:
        MO.exportar(ob, c, AQUI, SLUG, versao, PE.VOLTA)
    print(f"[{SLUG}] {versao}:", {k: v for k, v in inf.items() if k != "sup"}, flush=True)
    return c, ob, J, p, inteiras, inf


def medir(c, ps, p, pose):
    """Folgas do design: cabo ao avental 40 ou mais, dedos 10 ou mais. Em mm."""
    from comum import gerar as G
    so_mao = lambda m: m.filtra(abs(m.centros()[:, 0]) > c.junta["LeftHand"][0])  # noqa: E731  (o antebraço encosta nas costelas, é natural)
    av = [p["avental_saia"], p["avental_peito"], p["avental_tira"]]
    return dict(cabo_avental=G.distancia(ps, [p["pa"]], av), mao_direita_avental=G.distancia(ps, [so_mao(p["mao_D"])], av), mao_esquerda_avental=G.distancia(ps, [so_mao(p["mao_E"])], av),
                sola_chao=round(float(min(ps.malha(p["sapato_E"])[:, 2].min(), ps.malha(p["sapato_D"])[:, 2].min())) * 1000, 1))


if __name__ == "__main__":
    from comum import gerar as G
    G.rodar(sys.modules[__name__], PZ, sys.argv[1:])
