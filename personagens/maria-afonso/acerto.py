"""Acerto final da malha da Maria, só movendo vértices: fecha os bolsos escuros do cabelo e o vão do pescoço.

Roda no fim de modelo.gerar(), com a malha já em atlas e com pesos. Topologia, ordem, UV e pesos não mudam, então as texturas valem.
  - cheia e leve, dos dois lados: atrás da orelha o cabelo tem duas folhas com um funil entre elas; a de trás entra por baixo da da frente;
  - cheia e leve, dos dois lados: a beira de trás do cabelo entra por baixo da barra do lenço;
  - cheia e leve: um canto solto da pele do pescoço, à direita dela, vai até o vizinho por baixo da gola.
Cada linha: x y z de repouso e x y z de destino, em centésimos de milímetro. As normais guardadas na malha acompanham a face sozinhas:
não são regravadas, porque isso abriria costuras novas no arquivo exportado.
"""
import numpy as np

TOL = 1.1e-4
TABELA = {
    "cheia": """
        -6341 777 152418 -6777 -1905 150693;
        8632 -123 165075 8250 300 165150; -8786 -532 165320 -8250 200 165350; 8747 -5320 165335 8750 -5340 165040;
        8425 -5176 165182 8420 -5180 164900; 8766 -4102 164765 8700 -4450 164740; 8715 -3479 163299 8560 -4050
        163300; 7996 -3601 162562 7740 -4020 162660; 8711 -1265 166976 8050 -100 166700; 8631 -1076 167577 7950 -150
        167400; 8338 -705 167954 8000 -250 168000; 8840 -812 165652 8350 -250 165650; -8839 -5460 165252 -8820 -5340
        165120; -8685 -5008 165214 -8720 -5100 164960; -8775 -4305 164879 -8680 -4450 164750; -8771 -3774 164546
        -8680 -4050 164450; -8704 -3494 163272 -8560 -4100 163270; -7996 -3601 162562 -7740 -4020 162660; -8741
        -1230 166781 -8050 -100 166700; -8641 -1207 167325 -7950 -150 167350; -8460 -774 167916 -8000 -250 168000;
        -8842 -968 165996 -8350 -250 165850""",
    "leve": """
        8717 -3934 163382 8740 -3450 163300; 8605 -2798 163061 8460 -3680 163160; -8798 -3693 163410 -8790 -3500
        163350; -8593 -3350 162909 -8320 -3780 163050; -7159 1517 151955 -8265 -1445 148935; 8806 -375 165041 8250 300 165300; 8733 -1253 167462 7900 -100 167200; -8678 -120 164969 -8250 300
        165300; -8811 -1354 167300 -7900 -100 167100""",
}


def acertar(ob, versao):
    """Devolve quantos vértices mudaram (0 se já estava feito). `ob` em repouso, em metros no mundo."""
    lin = np.array(" ".join(TABELA[versao].split(";")).split(), float).reshape(-1, 2, 3) * 1e-5
    me, M = ob.data, np.array(ob.matrix_world, float)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    P, n = co @ M[:3, :3].T + M[:3, 3], 0
    volta = np.linalg.inv(M[:3, :3]).T
    for i, (de, para) in enumerate(lin):
        aqui = np.linalg.norm(P - de, axis=1) < TOL
        if aqui.any():
            co[aqui] = (para - M[:3, 3]) @ volta
            n += int(aqui.sum())
        elif not (np.linalg.norm(P - para, axis=1) < TOL).any():
            raise ValueError(f"acerto da Maria, {versao}: não achei o ponto {i} da tabela; a malha mudou, refaça a tabela")
    if n:
        me.vertices.foreach_set("co", co.ravel())
        me.update()
    return n
