"""Quadros da folha de conferência (props.png), no motor comum `estudio/props_folha.py`:

    python3 personagens/mecia-andrade/props.py folha [quadro | montar]
"""
import props_folha as PF

L1, L2 = (-30, 1.25), (-30, 1.15)
_molho = lambda nome, x: (1024, [(f"{nome}, 160", (14, 12, 0), 190, (0, 0, 4), (420, 500), (x, 660), 50, L1),                         # noqa: E731
                                 ("52°", (14, 52, 0), 190, (0, 0, 4), (420, 320), (x, 1230), 50, L1)])
_leve = lambda x: (512, [("LEVE, 52°", (14, 52, 0), 200, (0, 0, 4), (420, 320), (x, 1620), 50, L1)])                                  # noqa: E731
# rótulo, câmera (azimute, elevação, giro), largura do quadro em mm, alvo em mm, px (l, a), lugar (x, y), régua mm, luz (graus, força)
QUADROS = {
    "colheres": (1024, [
        ("colheres, 130", (12, 10, 0), 132, (0, 0, -54), (440, 500), (20, 80), 20, L2),
        ("conchas; três mossas na da esquerda dela", (10, 16, 0), 84, (0, 0, -106), (500, 500), (480, 80), 20, L2),
        ("de trás", (190, 10, 0), 132, (0, 0, -54), (400, 500), (1000, 80), 20, (150, 1.15)),
    ]),
    "colheres:leve": (512, [("LEVE, 52°", (12, 52, 0), 132, (0, 0, -54), (360, 500), (1420, 80), 20, L2)]),
    "molho_hipericao": _molho("hipericão", 20), "molho_alecrim": _molho("alecrim", 460), "molho_marcela": _molho("marcela", 900), "molho_carqueja": _molho("carqueja", 1340),
    "molho_hipericao:leve": _leve(20), "molho_alecrim:leve": _leve(460), "molho_marcela:leve": _leve(900), "molho_carqueja:leve": _leve(1340),
}
PF.FOLHAS["mecia-andrade"] = (QUADROS, (1800, 1990), "Mécia Andrade: duas colheres e quatro molhos de ervas")


def rodar(props, args):
    PF.rodar(props, props.AQUI, args)
