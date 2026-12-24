"""Quadros da folha de conferência (props.png), no motor comum `estudio/props_folha.py`:

    python3 personagens/bras-carvalhal/props.py folha [quadro | montar]
"""
import props_folha as PF

# rótulo, câmera (azimute, elevação, giro), largura do quadro em mm, alvo em mm, px (l, a), lugar (x, y), régua mm, luz (graus, força)
QUADROS = {
    "cesto": (2048, [
        ("cesto por trás, como no jogo, 52°", (155, 52, 0), 620, (0, 135, -150), (620, 700), (20, 80), 100, (150, 1.0)),
        ("canto de trás", (142, 14, 0), 600, (0, 135, -170), (620, 700), (660, 80), 100, (140, 1.0)),
        ("aro atado a vime, entrançado", (150, 24, 0), 230, (60, 262, 0), (580, 700), (1300, 80), 50, (130, 1.0)),
    ]),
    "opc_raios": (1024, [("opc_raios", (160, 22, 0), 460, (-30, 140, 200), (440, 560), (20, 840), 100, (150, 1.0))]),
    "opc_cabos": (1024, [("opc_cabos", (160, 22, 0), 460, (-20, 140, 190), (440, 560), (480, 840), 100, (150, 1.0))]),
    "opc_corda": (1024, [("opc_corda", (160, 28, 0), 460, (-10, 130, 190), (440, 560), (940, 840), 100, (150, 1.0))]),
    "opc_tabuas": (1024, [("opc_tabuas", (150, 22, 0), 460, (-20, 140, 190), (440, 560), (1400, 840), 100, (140, 1.0))]),
    "correias": (1024, [
        ("correias, caminho estimado", (12, 16, 0), 480, (0, 0, 1250), (500, 520), (20, 1450), 100, (-30, 1.0)),
        ("nó de remendo, à esquerda", (24, 10, 0), 150, (114, -106, 1270), (420, 520), (540, 1450), 20, (-20, 1.0)),
    ]),
    "pau": (2048, [
        ("pau de carvalho, 1300", (20, 6, -90), 1360, (0, 0, 400), (900, 110), (980, 1450), 200, (-30, 1.0)),
        ("cabeça quadrada, rasgo aberto", (28, 24, 0), 240, (0, 0, 960), (440, 370), (980, 1600), 50, (-10, 1.0)),
        ("golpes de enxó, pega lisa", (20, 6, -90), 420, (0, 0, 120), (440, 110), (1440, 1600), 50, (-30, 1.0)),
    ]),
    "cesto:leve": (1024, [("LEVE, 52°", (155, 52, 0), 860, (0, 135, -150), (440, 330), (1440, 1770), 100, (150, 1.0))]),
}
PF.FOLHAS["bras-carvalhal"] = (QUADROS, (1900, 2160), "Brás Carvalhal: cesto, correias, quatro cargas e pau de carvalho")


def rodar(props, args):
    PF.rodar(props, props.AQUI, args)
