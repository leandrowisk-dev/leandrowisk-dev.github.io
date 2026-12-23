"""Estêvão Gil, "o Cepo": lenhador de Vilar do Ermo. Peças em pecas.py e colete.py, módulos em ../camponeses/comum.

    python3 personagens/estevao-gil/modelo.py                   cheia, leve, imagens e medidas
    ... modelo.py cheia|leve                                    só exporta uma versão
    ... modelo.py imagens [cheia|leve]                          refaz as imagens a partir das malhas
    ... modelo.py trabalho SAIDA.blend                          peças inteiras, corpo todo e malhas altas
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import blender_lib as bl  # noqa: E402
import colete as CO  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import avesso as AV, corpo as C, malha as M, montar as MO, superficies as S  # noqa: E402

SLUG = "estevao-gil"
CLOSES = [("colete", 24, 10, (0, -.10, 1.18), .74), ("colete, costas", 180, 10, (0, 0, 1.18), .74), ("rosto", 12, 2, (0, -.12, 1.58), .33), ("machado e mãos", 0, 20, (-.05, -.35, 1.03), .86), ("túnica e barra", 20, 5, (0, -.1, .74), .62),
          ("rosto, lado", 80, 2, (0, -.10, 1.57), .36), ("mão direita", -10, 25, (-.31, -.33, 1.13), .30), ("mão esquerda", 20, 25, (.16, -.30, .92), .30), ("rolo da manga", 60, 10, (.27, -.05, 1.24), .36), ("bota", 40, 12, (.25, -.06, .10), .40)]
# camada de dentro, camada de fora, região (V -> máscara)
PARES = {"calca_x_tunica": (["calca_E", "calca_D"], ["tunica_saia"], None), "tunica_x_colete": (["manga_E", "manga_D"], ["velo"], None), "antebraco_x_rolo": (["mao_E", "mao_D"], ["rolo_E", "rolo_D"], None),
         "pescoco_x_camisa": (["cabeca"], ["camisa_gola"], None), "calca_x_bota": (["bota_E", "bota_D"], ["calca_E", "calca_D"], lambda V: V[:, 2] < .16)}


def so_mao(c, m):
    return m.filtra(abs(m.centros()[:, 0]) > c.junta["LeftHand"][0] + .01)


def medir(c, ps, p, pose):
    """Folgas do design: cabo-velo 45 ou mais, dedos-velo 10 ou mais, colete no ombro. Em mm."""
    from comum import gerar as G
    ve = [p["velo"], p["mechas"]]
    return dict(machado_velo=G.distancia(ps, [p["machado"]], ve), maos_velo=G.distancia(ps, [so_mao(c, p["mao_E"]), so_mao(c, p["mao_D"])], ve), antebraco_velo=G.folga(ps, ve[:1], [p["mao_D"]], .03), cunha_velo=G.distancia(ps, [p["cunha"]], ve),
                sola_chao=round(float(min(ps.malha(p["bota_E"])[:, 2].min(), ps.malha(p["bota_D"])[:, 2].min())) * 1000, 1))

LIMITE = {"cheia": 18000, "leve": 5000}
PX = {"cheia": 2048, "leve": 512}
DENS = {"forro": .35, "cabeca": 1.75, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.35, "mao_D": 1.35, "cabelo": 1.0, "barba": 1.25, "sobrancelha": 1.3, "velo": 1.05, "mechas": .80, "couro_dentro": .45, "machado": 1.45, "cunha": 1.3, "fivela": 1.3,
        "tunica_avesso": .45, "tunica_tampa": .12, "calca_E": .72, "calca_D": .72, "bota_E": .95, "bota_D": .95, "remendo": 1.2}


# "Um cepo": o corpo do design somado a estes alvos (pescoço curto e grosso, tronco fundo, barriga cheia, perna
# grossa). O design.json não muda; PE.ref/PE.novo levam o desenho do rosto para a cabeça nova.
CEPO = {"neck/neck-scale-vert-decr": .95, "neck/neck-scale-horiz-incr": .75, "neck/neck-scale-depth-incr": .55, "neck/neck-back-scale-depth-incr": .6, "torso/torso-scale-depth-incr": .55, "torso/torso-scale-horiz-incr": .45,
        "torso/torso-muscle-dorsi-incr": .4, "stomach/stomach-pregnant-incr": .24, "stomach/stomach-tone-decr": .6, "hip/hip-scale-horiz-incr": .35, "hip/hip-scale-depth-incr": .3,
        **{f"{k.format(s)}": v for s in "lr" for k, v in {"legs/{}-upperleg-fat-incr": .55, "legs/{}-upperleg-scale-horiz-incr": .35, "legs/{}-lowerleg-fat-incr": .5, "legs/{}-lowerleg-muscle-incr": .5, "arms/{}-upperarm-fat-incr": .35,
                                                              "arms/{}-lowerarm-muscle-incr": .4, "arms/{}-upperarm-shoulder-muscle-incr": .3}.items()}}


def cena():
    d = bl.carregar_design(AQUI)
    d["humano"] = {**d["humano"], "alvos": {**d["humano"].get("alvos", {}), **CEPO}}
    bl.preparar_cena()
    m = bl.materiais_da_paleta(d["paleta"], d["materiais"])
    nomes = ["sec_arma", "sec_cunha", "sec_tunica_F", "sec_tunica_T", "sec_tunica_E", "sec_tunica_D"]
    c = C.Corpo(d, m, nomes)
    C.ossos_extras(c, PE.ossos(c))
    c.ob.hide_render = True
    c.design = d
    return c


def construir(c, versao):
    """{peça: Malha} da versão, já com o que não aparece cortado, e as inteiras para a versão de trabalho."""
    leve = versao == "leve"
    pele, _ = PE.corpo_visivel(c, leve)
    col = CO.montar(c, versao, PE.ZC, PE.ZB)
    roupa, _ = PE.roupa(c, leve)
    col["couro_dentro"] = M.juntar([col["couro_dentro"], CO.forro_cava(c, col["velo"], roupa["_tunica_tronco"])], "couro_dentro")
    cin, pf = PE.cinto(c, col["_alta"], leve)
    # sob o colete a túnica não aparece: some o que está a mais de 45 mm da beirada (80 na barra da frente, onde o velo é curto)
    def sob(m):
        C_ = m.centros()
        return m.filtra(CO.campo(C_, PE.ZC, PE.ZB, PE.CAP) < np.where((abs(C_[:, 0]) > .115) & (C_[:, 2] > 1.12), .15, np.where((C_[:, 2] < .99) & (C_[:, 1] < -.05), .080, .068 if leve else .045)))
    inteiras = {**pele, **{k.strip("_"): v for k, v in roupa.items()}, "cinto": cin, **{k: v for k, v in col.items() if k[0] != "_"}, "alta_velo": col["_alta"]}
    p = {**pele, **PE.pelos(c, leve)}
    from comum import mechas as K
    for k in ("cabelo", "barba"):                            # mecha torta que mostraria o avesso sai
        p[k], _ = K.enxugar(p[k], [p["cabeca"], p["barba" if k == "cabelo" else "cabelo"], col["velo"]], .15)
    for k, v in roupa.items():
        p[k.strip("_")] = sob(v) if k[0] == "_" else v
    p.update(velo=col["velo"], mechas=col["mechas"], couro_dentro=col["couro_dentro"], beirada=col["beirada"], cinto=cin)
    # ---- props ----
    b = c.arm.data.bones
    p["machado"] = MO.de_prop(PR.machado(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_machado)
    q = c.junta_cunha = np.array(b["sec_cunha"].head_local)
    mt = np.eye(4)
    a = np.arctan2(q[0], -(q[1] - PE.CY))
    mt[:3, :3] = [[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]
    mt[:3, 3] = q
    p["cunha"] = MO.de_prop(PR.cunha(versao), c, "sec_cunha", mt, PR.pintor_cunha)
    mt = np.eye(4)
    mt[:3, 3] = pf
    p["fivela"] = MO.de_prop(PR.fivela(versao), c, "Hips", mt, PR.pintor_fivela)
    inteiras.update({k: p[k] for k in ("cabelo", "barba", "sobrancelha", "machado", "cunha", "fivela")})
    return p, inteiras


def gerar(versao, exporta=True, c=None):
    c = c or cena()
    p, inteiras = construir(c, versao)
    AV.fechar(c, p, PZ.POSES, versao, LIMITE[versao])
    ob, J, inf = MO.montar(c, p, SLUG, versao, PX[versao], DENS, S.tabela(c.paleta))
    if exporta:
        MO.exportar(ob, c, AQUI, SLUG, versao, PE.VOLTA)
    print(f"[{SLUG}] {versao}:", {k: v for k, v in inf.items() if k != "sup"}, flush=True)
    return c, ob, J, p, inteiras, inf


if __name__ == "__main__":
    from comum import gerar as G
    G.rodar(sys.modules[__name__], PZ, sys.argv[1:])
