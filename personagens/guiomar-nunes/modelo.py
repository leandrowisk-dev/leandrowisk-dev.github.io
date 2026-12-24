"""Guiomar Nunes, "a Tranca": taberneira viúva de Vilar do Ermo. Peças em pecas.py, módulos em ../camponeses/comum.

    python3 personagens/guiomar-nunes/modelo.py                 cheia, leve, imagens e medidas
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
import acerto as AT  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import avesso as AV, corpo as C, montar as MO, superficies as S  # noqa: E402

SLUG = "guiomar-nunes"
CLOSES = [("tampa ao lado do corpo", 24, 14, (.24, -.32, .98), .62), ("chaves no passador", -4, 10, (-.05, -.24, .88), .36), ("rosto", 10, -2, (0, -.17, 1.46), .30), ("véu: rolo e queda", 170, 14, (0, .06, 1.25), .60), ("cutelo", -34, 34, (-.24, -.36, .98), .50),
          ("gola a 60 graus", 60, 10, (0, -.08, 1.34), .32), ("rolo escuro sobre linho", -62, 8, (-.26, -.10, 1.08), .46), ("mão na pega da tampa", 120, 10, (.24, -.28, .98), .46), ("barra no chão", 20, 12, (0, -.12, .16), .92), ("costas: queda e nó do cinto", 200, 10, (0, .10, 1.02), .62)]
PARES = {"perna_x_saia": (["_pernas"], ["vestido_saia"], lambda V: V[:, 2] > .03), "corpo_x_vestido": (["_tronco"], ["vestido_corpo"], None), "vestido_x_veu": (["vestido_corpo"], ["veu_queda"], None),
         "cabeca_x_veu": (["cabeca"], ["veu"], None)}
PROVA = ("parada", "passo", "golpe", "corte", "ajoelhado", "agachado")
CAMADAS = [("vestido_saia", "saia_avesso", PE.CY, .040)]
QUADRO = ((0, -.10, .80), 1.80)
LIMITE = {"cheia": 18000, "leve": 5000}
PX = {"cheia": 2048, "leve": 512}
DENS = {"forro": .35, "cabeca": 1.8, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.3, "mao_D": 1.3, "cabelo": 1.1, "sobrancelha": 1.3, "vestido_saia": .80, "saia_avesso": .30, "vestido_corpo": .85, "veu": 1.05, "veu_queda": .95,
        "cutelo": 1.2, "tampa": 1.05, "chaves": 1.4, "meia_E": .3, "meia_D": .3, "sapato_E": .7, "sapato_D": .7, "punho_boca_E": .5, "punho_boca_D": .5}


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
    ve, valta = PE.veu(c, leve, p["cabelo"], [altas["vestido"], altas["saia"], p["cinto"], p["cinto_no"], p["gola"]])
    p.update(ve)
    b = c.arm.data.bones
    p["cutelo"] = MO.de_prop(PR.cutelo(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_cutelo)
    p["tampa"] = MO.de_prop(PR.tampa(versao), c, "sec_tampa", b["sec_tampa"].matrix_local, PR.pintor_tampa)
    p["chaves"] = MO.de_prop(PR.chaves(versao), c, "sec_chaves", np.array(PR.matriz_chaves(tuple(x * 1000 for x in PE.CHAVES))), PR.pintor_chaves)
    acertar(c, p, altas)
    return p, {**p, "vestido_alta": altas["vestido"], "veu_alta": valta}


def prova(c):
    """Pernas e tronco do corpo inteiro, só para medir folga."""
    a = c.alta
    pe = a.W[:, [c.i(s + x) for s in ("Left", "Right") for x in ("UpLeg", "Leg", "Foot", "ToeBase")]].sum(1)
    tr = a.W[:, [c.i(x) for x in ("Spine", "Spine1", "Spine2")]].sum(1)
    f = np.maximum(a.F, 0)
    return a.filtra((pe[f] > .5).all(1)), a.filtra((tr[f] > .8).all(1))


def acertar(c, p, altas):
    """Recua o avesso da saia que apareceria nas poses de prova."""
    from comum import avental as AE
    c.pecas = p
    v = p["vestido_saia"]
    c.saia_prova = v.filtra(np.ones(len(v.F), bool))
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
    print("acerto final:", AT.acertar(ob, versao), "vértices", flush=True)
    p.update(medida)
    c.pecas = p
    if exporta:
        MO.exportar(ob, c, AQUI, SLUG, versao, PE.VOLTA)
    print(f"[{SLUG}] {versao}:", {k: v for k, v in inf.items() if k != "sup"}, flush=True)
    return c, ob, J, p, inteiras, inf


def medir(c, ps, p, pose):
    """Folgas do design, em mm: tampa ao vestido 40, cutelo à saia 30, dedos da direita às chaves 60, saia atrás do pivô das chaves 15."""
    from comum import gerar as G
    pano = [p[k] for k in ("vestido_saia", "vestido_corpo", "cinto")]
    r = dict(tampa_vestido=G.distancia(ps, [p["tampa"]], pano), cutelo_saia=G.distancia(ps, [p["cutelo"]], pano), dedos_chaves=G.distancia(ps, [p["mao_D"]], [p["chaves"]]), chaves_saia=G.distancia(ps, [p["chaves"]], [p["vestido_saia"]]),
             queda_vestido=G.distancia(ps, [p["veu_queda"]], [p["vestido_corpo"]]), sola_chao=round(float(min(ps.malha(p["sapato_E"])[:, 2].min(), ps.malha(p["sapato_D"])[:, 2].min())) * 1000, 1),
             barra_chao=round(float(ps.malha(p["vestido_saia"])[:, 2].min()) * 1000, 1))
    r["saia_atras_do_pivo"] = folga_das_chaves(p)
    return r


def folga_das_chaves(p):
    """No descanso: do plano do pivô ao pano, na largura do molho (x -112 a 12) e do cinto até z 751. Em mm."""
    m = p["vestido_saia"]
    b = m.bvh()
    from mathutils import Vector
    x, y, z = PE.CHAVES
    ys = [q.y for q in (b.ray_cast(Vector((a, -.8, h)), Vector((0, 1, 0)), 1.)[0] for a in np.linspace(-.112, .012, 13) for h in np.linspace(.751, .965, 14)) if q is not None]
    return round((min(ys) - y) * 1000, 1)


if __name__ == "__main__":
    from comum import gerar as G
    G.rodar(sys.modules[__name__], PZ, sys.argv[1:])
