"""Constança Gil, "a Restolha": ceifeira de Vilar do Ermo. Peças em pecas.py, módulos em ../camponeses/comum.

    python3 personagens/constanca-gil/modelo.py                 cheia, leve, imagens e medidas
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
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import avesso as AV, corpo as C, malha as M, montar as MO, superficies as S  # noqa: E402

SLUG = "constanca-gil"
CLOSES = [("saia apanhada", 32, 8, (.02, -.08, .82), .66), ("saia, costas", 205, 10, (0, 0, .78), .74), ("chapéu e rosto", 16, 4, (0, -.24, 1.42), .42), ("mão dos dedais", 30, 28, (.10, -.44, 1.0), .34), ("foice", -30, 34, (-.33, -.30, .76), .52),
          ("rosto", 8, -4, (0, -.26, 1.39), .27), ("cabeça, costas", 180, 12, (0, -.10, 1.33), .52), ("cinto e aba", 60, 14, (.10, -.12, .92), .40), ("manga", 55, 10, (.22, -.25, 1.08), .40), ("sapatos e barra", 25, 8, (.02, -.12, .16), .60)]
PARES = {"perna_x_saia_de_baixo": (["_pernas"], ["saia_de_baixo"], lambda V: V[:, 2] > .16), "saia_de_baixo_x_presa": (["saia_de_baixo"], ["saia_presa"], None), "corpo_x_vestido": (["_tronco"], ["vestido_corpo"], None),
         "antebraco_x_punho": (["mao_E", "mao_D"], ["punho_E", "punho_D"], None), "cabeca_x_lenco": (["cabeca"], ["lenco"], None), "lenco_x_chapeu": (["lenco"], ["chapeu"], None)}
LIMITE = {"cheia": 18000, "leve": 5000}
PX = {"cheia": 2048, "leve": 512}
DENS = {"forro": .35, "cabeca": 1.8, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.3, "mao_D": 1.3, "cabelo": 1.1, "sobrancelha": 1.3, "saia_presa": 1.0, "saia_de_baixo": .66, "saia_avesso": .35, "presa_avesso": .5, "saia_aba": 1.0, "chapeu": 1.0, "lenco": 1.05,
        "vestido_corpo": .95, "dedais": 1.7, "foice": 1.5, "meia_E": .5, "meia_D": .5, "sapato_E": .9, "sapato_D": .9, "remendo": 1.1}


def cena():
    d = bl.carregar_design(AQUI)
    bl.preparar_cena()
    m = bl.materiais_da_paleta(d["paleta"], d["materiais"])
    c = C.Corpo(d, m, PE.NOMES)
    C.ossos_extras(c, PE.ossos(c))
    c.ob.hide_render = True
    c.design = d
    return c


def construir(c, versao):
    leve = versao == "leve"
    lb, lo, lalta, campo = PE.cabeca_de_pano(c, leve)
    p = {**PE.pele(c, leve, campo), **PE.pelos(c, leve)}
    ro, altas = PE.roupa(c, leve)
    p.update(ro)
    p["lenco"], p["lenco_borda"] = lb, lo
    p["lenco_queda"] = PE.nuca(c, [altas["vestido"], lalta], leve)
    # ---- props ----
    mt = PE.chapeu_lugar(lalta)
    c.chapeu = mt
    print("chapéu em", np.round(mt[:3, 3] * 1000), "topo", round((mt[2, 3] + .070) * 1000))
    p["chapeu"] = MO.de_prop(PR.chapeu(versao, None, PE.cordao(lalta, lo, mt, c)), c, "Head", mt, PR.pintor_chapeu)
    b = c.arm.data.bones
    p["foice"] = MO.de_prop(PR.foice(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_foice)
    dd = PR.dedais_na_mao(versao, c.ob, c.arm)
    p["dedais"] = MO.de_prop(dd, c, None, np.array(dd.matrix_world), PR.pintor_dedais)
    inteiras = {**p, "vestido_alta": altas["vestido"], "saia_presa_alta": altas["presa"], "lenco_alta": lalta}
    return p, inteiras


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
    pernas = {k: p.pop(k) for k in ("_pernas", "_tronco")}
    ob, J, inf = MO.montar(c, p, SLUG, versao, PX[versao], DENS, S.tabela(c.paleta))
    p.update(pernas)
    c.pecas = p
    if exporta:
        MO.exportar(ob, c, AQUI, SLUG, versao, PE.VOLTA)
    print(f"[{SLUG}] {versao}:", {k: v for k, v in inf.items() if k != "sup"}, flush=True)
    return c, ob, J, p, inteiras, inf


def medir(c, ps, p, pose):
    """Folgas do design: mão direita ao gomo 20 ou mais, foice à saia. Em mm."""
    from comum import gerar as G
    sa = [p["saia_presa"], p["saia_aba"]]
    return dict(mao_direita_gomo=G.distancia(ps, [p["mao_D"]], sa), foice_saia=G.distancia(ps, [p["foice"]], sa + [p["saia_de_baixo"]]), sola_chao=round(float(min(ps.malha(p["sapato_E"])[:, 2].min(), ps.malha(p["sapato_D"])[:, 2].min())) * 1000, 1))


_ = M
if __name__ == "__main__":
    from comum import gerar as G
    G.rodar(sys.modules[__name__], PZ, sys.argv[1:])
