"""A PINTURA ENTRA AQUI. `pinta` recebe os mapas do relevo de um encaixe e devolve as imagens do material.

Por agora é cor lisa por matéria, com os valores da secção 7 do `design.md`: serve para ver a forma. O Artista de materiais só precisa de mexer
neste ficheiro; UV, relevo e oclusão já vêm feitos.

`m` (imagens h x w, linha 0 em cima; tudo vale para a cheia e para a leve):
    id      matéria do texel: índice em relevo.IDS (ferro, ferro_pardo, osso, manta, crina, malha, couro, brasa, negro, dente)
    peca    índice em m["nomes"] (o nome da parte: "ombreira_esquerda_0", "costela_2_E"...)
    pos     posição em descanso (m); nor = normal com o relevo, em descanso
    quina   0 a 1 onde a chapa se gasta (beiras, vincos, mossas, dentes); avesso = 1 na face de dentro da chapa
    ao      oclusão (1 = aberto); alto = altura do desenho da matéria (argolas, fios, acolchoado), 0 a 1
    tela    coordenadas da superfície (m): nas mechas, costelas, correias e na manta, a segunda corre ao comprido
    normal  normal tangente (0 a 1), pronta; pode-se somar-lhe riscos e poros
"""
import numpy as np

from relevo import IDS

COR = {"ferro": "#565B61", "ferro_pardo": "#625C57", "osso": "#D3C7AC", "manta": "#3D3129", "crina": "#1D1A1F", "malha": "#4A4C50", "couro": "#33261D", "brasa": "#E03018", "negro": "#0E0908", "dente": "#EDE3C4"}
ASPEREZA = {"ferro": .50, "ferro_pardo": .54, "osso": .63, "manta": .95, "crina": .55, "malha": .50, "couro": .70, "brasa": .80, "negro": .95, "dente": .50}
METAL = {"ferro": .65, "ferro_pardo": .60, "malha": .50}
BRASA = {"brasa_olho": 1.6, "brasa_dentes": 1.0, "brasa_costas": 1.4}   # força da emissão por sítio
FORCA = 1.6                                                           # a do material; a imagem leva o resto


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def pinta(m, encaixe, versao):
    """Devolve cor (h, w, 3; sRGB 0 a 1), normal, orm (oclusão, aspereza, metal) e, no corpo, emissao (sRGB)."""
    tab = lambda d, f: np.array([f(d.get(n)) for n in IDS])  # noqa: E731
    cor = tab(COR, lambda h: rgb(h or "#565B61"))[m["id"]]
    asp = tab(ASPEREZA, lambda x: x or .5)[m["id"]]
    met = tab(METAL, lambda x: x or 0.0)[m["id"]]
    out = dict(cor=cor, normal=m["normal"], orm=np.stack([m["ao"], asp, met], -1))
    if encaixe == "corpo":
        forca = np.array([next((v for k, v in BRASA.items() if n.startswith(k)), 0.0) for n in m["nomes"]])[m["peca"]] / FORCA
        negro = m["id"] == IDS.index("negro")
        for i, n in enumerate(m["nomes"]):                             # a brasa do olho arde virada para fora e morre para a beira
            t = m["peca"] == i
            if n.startswith("brasa_olho") and t.any():
                P = m["pos"][t]
                c = (P.min(0) + P.max(0)) / 2
                Q = m["pos"][negro & (m["pos"][..., 0] * c[0] > 0)]
                fora = Q[np.linalg.norm(Q - c, axis=1) < .07].mean(0) - c
                k = (P - c) @ fora / np.linalg.norm(fora) / np.linalg.norm(P - c, axis=1).max()
                forca[t] *= np.clip((k - .15) / .65, 0, 1) ** .8
        lin = np.where(rgb(COR["brasa"]) <= .04045, rgb(COR["brasa"]) / 12.92, ((rgb(COR["brasa"]) + .055) / 1.055) ** 2.4)
        x = lin * (forca * (m["id"] == IDS.index("brasa")))[..., None]
        out["emissao"] = np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
    return out
