"""Domingos Vasques, "o Cravo": ferrador de Vilar do Ermo. Peças em pecas.py, módulos em ../camponeses/comum.

    python3 personagens/domingos-vasques/modelo.py                  cheia, leve, imagens e medidas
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
from comum import avesso as AV, corpo as C, montar as MO, superficies as S  # noqa: E402

SLUG = "domingos-vasques"
CLOSES = [("avental de couro", 18, 8, (0, -.12, .76), 1.10), ("costas: Y e barra", 200, 10, (0, 0, 1.02), .90), ("rosto", 10, -2, (0, -.20, 1.53), .32), ("tenaz e martelo", 16, 34, (0, -.42, 1.02), .74), ("mão da tenaz", 62, 24, (.20, -.36, .99), .40),
          ("gola a 60 graus", 60, 12, (0, -.10, 1.42), .36), ("ferradura e correias", 20, 8, (.02, -.2, 1.26), .42), ("rolo e braço nu", 70, 6, (.26, -.14, 1.18), .52), ("fenda, beirada e sapatos", 22, 8, (0, -.18, .30), .74), ("touca, costas", 205, 22, (0, -.02, 1.55), .40)]
PARES = {"perna_x_avental": (["calca_E", "calca_D"], ["avental"], lambda V: V[:, 2] > .16), "corpo_x_camisa": (["_tronco"], ["camisa_corpo"], None), "camisa_x_avental": (["camisa_corpo"], ["avental"], None),
         "cabeca_x_touca": (["cabeca"], ["touca"], None), "perna_x_camisa": (["calca_E", "calca_D"], ["camisa_barra"], None)}
PROVA = ("parada", "passo", "golpe", "ajoelhado", "agachado")
CAMADAS = [("avental", "avental_avesso", PE.CY, .030), ("avental", "camisa_barra", PE.CY, .012), ("avental", "camisa_corpo", PE.CY, .012), ("camisa_barra", "camisa_avesso", PE.CY, .030)]
LIMITE = {"cheia": 18000, "leve": 5000}
PX = {"cheia": 2048, "leve": 512}
DENS = {"forro": .35, "cabeca": 1.8, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.1, "mao_D": 1.1, "cabelo": 1.1, "bigode": 1.6, "bigode_mechas": 1.2, "sobrancelha": 1.3, "avental": 1.0, "avental_avesso": .40, "avental_beirada": .8, "camisa_corpo": .80,
        "camisa_barra": .75, "camisa_avesso": .35, "calca_E": .60, "calca_D": .60, "sapato_E": .9, "sapato_D": .9, "touca": 1.0, "martelo": 1.5, "tenaz": 1.4, "tenaz_b": 1.4, "ferradura": 1.6}


def cena():
    d = bl.carregar_design(AQUI)
    d["humano"] = {**d["humano"], "alvos": {**d["humano"]["alvos"], **PE.ALVOS}}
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
    ro, altas, camisa = PE.roupa(c, leve, gola)
    p.update(ro)
    p["touca"], p["touca_barra"], talta, _ = PE.touca(c, leve)
    # ---- props ----
    b = c.arm.data.bones
    p["martelo"] = MO.de_prop(PR.martelo(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_martelo)
    p["tenaz"] = MO.de_prop(PR.tenaz_a(versao), c, "sec_tenaz", b["sec_tenaz"].matrix_local, PR.pintor_tenaz)
    p["tenaz_b"] = MO.de_prop(PR.tenaz_b(versao), c, "sec_tenaz_b", b["sec_tenaz_b"].matrix_local, PR.pintor_tenaz_b)
    fe = MO.de_prop(PR.ferradura(versao, couro=3), c, "Spine2", PE.ferradura_lugar(altas["avental"]), PR.pintor_ferradura)
    from comum import avental as AE
    fe.W = np.repeat(AE.pesos_de(altas["avental"], fe.V.mean(0)[None], 6), len(fe.V), 0)       # rígida, com o couro em que está cravada
    p["ferradura"] = fe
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
    """Folgas do design: ferramentas ao couro 20 ou mais, dedos 15 ou mais. Em mm."""
    from comum import gerar as G
    so_mao = lambda m: m.filtra(abs(m.centros()[:, 0]) > c.junta["LeftHand"][0])  # noqa: E731  (o antebraço encosta nas costelas, é natural)
    av = [p["avental"], p["correia_cintura"]]
    return dict(tenaz_avental=G.distancia(ps, [p["tenaz"], p["tenaz_b"]], av), martelo_avental=G.distancia(ps, [p["martelo"]], av), mao_direita_avental=G.distancia(ps, [so_mao(p["mao_D"])], av), mao_esquerda_avental=G.distancia(ps, [so_mao(p["mao_E"])], av),
                martelo_tenaz=G.distancia(ps, [p["martelo"]], [p["tenaz"], p["tenaz_b"], p["mao_E"]]), sola_chao=round(float(min(ps.malha(p["sapato_E"])[:, 2].min(), ps.malha(p["sapato_D"])[:, 2].min())) * 1000, 1))


if __name__ == "__main__":
    from comum import gerar as G
    G.rodar(sys.modules[__name__], PZ, sys.argv[1:])
