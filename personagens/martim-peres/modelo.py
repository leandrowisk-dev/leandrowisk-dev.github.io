"""Martim Peres, "o Vara": lavrador de Vilar do Ermo. Peças em pecas.py, módulos em ../camponeses/comum.

    python3 personagens/martim-peres/modelo.py                  cheia, leve, imagens e medidas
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

SLUG = "martim-peres"
QUADRO = ((-.06, -.30, .92), 1.98)
CLOSES = [("papo, cinto e pregas", 14, 6, (0, -.10, 1.06), .62), ("costas", 190, 10, (0, 0, 1.12), .95), ("rosto", 12, -4, (0, -.24, 1.66), .34), ("mãos no forcado", 20, 30, (-.12, -.30, 1.03), .72), ("fita da Aldonça", 40, 10, (-.03, -.36, .96), .32),
          ("gola e chapéu", 70, 8, (0, -.16, 1.62), .52), ("fenda, pernas e tornozelo", 16, 4, (0, -.10, .46), 1.02), ("ombro caído e manga", 80, 8, (.18, -.16, 1.28), .62), ("dentes", 20, 30, (.32, -.95, .80), .56), ("barra descosida", 205, 0, (-.05, 0, .82), .56)]
PARES = {"perna_x_tunica": (["calca_E", "calca_D"], ["tunica_barra_E", "tunica_barra_D"], None), "corpo_x_tunica": (["_tronco"], ["tunica_corpo", "tunica_papo"], None), "braco_x_manga": (["punho_E", "punho_D"], ["manga_E", "manga_D"], None),
         "cabeca_x_chapeu": (["cabelo"], ["chapeu"], None)}
PROVA = ("parada", "passo", "golpe", "ajoelhado", "agachado")
CAMADAS = [("tunica_barra_E", "tunica_avesso_E", PE.CY, .030), ("tunica_barra_D", "tunica_avesso_D", PE.CY, .030)]
LIMITE = {"cheia": 18000, "leve": 5000}
PX = {"cheia": 2048, "leve": 512}
DENS = {"forro": .35, "cabeca": 1.8, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.35, "mao_D": 1.35, "cabelo": .9, "cabelo_mechas": .8, "sobrancelha": 1.3, "tunica_corpo": .95, "tunica_papo": 1.05, "tunica_barra_E": .95, "tunica_barra_D": .95,
        "tunica_avesso_E": .35, "tunica_avesso_D": .35, "manga_E": .85, "manga_D": .85, "manga_boca_E": .4, "manga_boca_D": .4, "calca_E": .70, "calca_D": .70, "sapato_E": .9, "sapato_D": .9, "forcado": 1.25, "chapeu": .95, "fita_no": 1.5, "fita_pontas": 1.5, "fita_voltas": 1.4}


def tabela(paleta):
    """Superfícies provisórias dele por cima das comuns."""
    f = S.tabela(paleta)
    t = {"barro": lambda x, y, c: S.sarja(x, y, c, .0026), "burel": lambda x, y, c: S.trama(x, y, c, .0032, .16, .95), "fita": lambda x, y, c: S.trama(x, y, c, .0009, .05, .48)}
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
    p.update(PE.fita(c, p["punho_E"], leve))
    # ---- props ----
    b = c.arm.data.bones
    p["forcado"] = MO.de_prop(PR.forcado(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_forcado)
    p["chapeu"] = MO.de_prop(PR.chapeu(versao), c, "sec_chapeu", PR.matriz_chapeu(tuple(1000 * x for x in PE.CHAPEU)), PR.pintor_chapeu)
    acertar(c, p)
    return p, {**p, "tunica_alta": altas["tunica"]}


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
    ob, J, inf = MO.montar(c, p, SLUG, versao, PX[versao], DENS, tabela(c.paleta))
    print("acerto final:", AT.acertar(ob, versao), "vértices", flush=True)
    p.update(medida)
    c.pecas = p
    if exporta:
        MO.exportar(ob, c, AQUI, SLUG, versao, PE.VOLTA)
    print(f"[{SLUG}] {versao}:", {k: v for k, v in inf.items() if k != "sup"}, flush=True)
    return c, ob, J, p, inteiras, inf


def medir(c, ps, p, pose):
    """Folgas do design: cabo à túnica 30 ou mais, cabo ao cotovelo 40, dedos 10, aba do chapéu às costas 20. Em mm."""
    from comum import gerar as G
    so_mao = lambda m: m.filtra(abs(m.centros()[:, 0]) > c.junta["LeftHand"][0])  # noqa: E731
    tu = [p[k] for k in ("tunica_corpo", "tunica_papo", "tunica_barra_E", "tunica_barra_D")]
    return dict(cabo_tunica=G.distancia(ps, [p["forcado"]], tu), cabo_manga=G.distancia(ps, [p["manga_D"]], [p["forcado"]]), mao_direita_tunica=G.distancia(ps, [so_mao(p["mao_D"])], tu), mao_esquerda_tunica=G.distancia(ps, [so_mao(p["mao_E"])], tu),
                chapeu_ombros=G.distancia(ps, [p["chapeu"]], [p["tunica_corpo"], p["camisa_gola"]]), sola_chao=round(float(min(ps.malha(p["sapato_E"])[:, 2].min(), ps.malha(p["sapato_D"])[:, 2].min())) * 1000, 1))


if __name__ == "__main__":
    from comum import gerar as G
    G.rodar(sys.modules[__name__], PZ, sys.argv[1:])
