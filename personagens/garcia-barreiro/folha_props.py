"""Quadros da folha de conferência (props.png), no motor comum `estudio/props_folha.py`:

    python3 personagens/garcia-barreiro/props.py folha [quadro | montar]
"""
import props_folha as PF

# rótulo, câmera (azimute, elevação, giro), largura do quadro em mm, alvo em mm, px (l, a), lugar (x, y), régua mm, luz (graus, força)
QUADROS = {
    "gorro": (1024, [
        ("gorro de ferro, 205 × 236 × 105", (28, 16, 0), 300, (0, 0, 50), (560, 460), (20, 80), 50, (-30, 1.0)),
        ("como no jogo, 52°", (20, 52, 0), 290, (0, 0, 45), (480, 460), (600, 80), 50, (-30, 1.0)),
        ("beira dobrada e mossas da frente", (-38, 8, 0), 130, (-60, -80, 38), (480, 460), (1100, 80), 20, (-80, 1.0)),
    ]),
    "chuco": (2048, [
        ("chuço, 1780", (0, 6, -90), 1840, (0, 0, -170), (1560, 110), (20, 590), 500, (-30, 1.0)),
        ("pega do meio (s 1060)", (30, 8, -90), 420, (0, 0, 0), (760, 120), (20, 760), 50, (-30, 1.0)),
        ("ferro, alvado e a marca de dois anéis", (72, 10, -90), 420, (0, 0, 530), (760, 200), (820, 730), 50, (-30, 1.0)),
        ("folha em losango, dois fios claros", (68, 12, 0), 180, (0, 0, 640), (460, 500), (20, 960), 20, (10, 1.0)),
    ]),
    "gorro:leve": (512, [("LEVE, 52°", (20, 52, 0), 290, (0, 0, 45), (460, 500), (500, 960), 50, (-30, 1.0))]),
    "chuco:leve": (1024, [("LEVE, 52°", (60, 52, 0), 620, (0, 0, 480), (460, 500), (980, 960), 100, (-30, 1.0))]),
}
PF.FOLHAS["garcia-barreiro"] = (QUADROS, (1600, 1500), "Garcia Barreiro: gorro de ferro e chuço da arca")


def rodar(props, args):
    PF.rodar(props, props.AQUI, args)
