"""Quadros da folha de conferência (props.png), no motor comum `estudio/props_folha.py`:

    python3 personagens/elvira-moreiras/props.py folha [quadro | montar]
"""
import props_folha as PF

# rótulo, câmera (azimute, elevação, giro), largura do quadro em mm, alvo em mm, px (l, a), lugar (x, y), régua mm, luz (graus, força)
QUADROS = {
    "rodilha": (1024, [
        ("rodilha, Ø 250", (20, 24, 0), 336, (10, 0, 32), (600, 440), (20, 80), 50, (-30, 1.0)),
        ("como no jogo, 52°", (20, 52, 0), 326, (10, 0, 30), (440, 440), (640, 80), 50, (-30, 1.0)),
        ("ponta metida por baixo", (128, 20, 0), 180, (90, 70, 28), (380, 440), (1100, 80), 20, (120, 1.0)),
    ]),
    "vassoura": (2048, [
        ("vassoura, 1500", (75, 6, 0), 720, (0, 0, 280), (460, 1040), (20, 580), 200, (30, 1.4)),
        ("molho, 380 de largo", (78, 8, 0), 440, (0, 0, 790), (520, 560), (500, 580), 100, (30, 1.4)),
        ("atado de vime", (70, 10, 0), 190, (0, 0, 540), (440, 560), (1040, 580), 20, (30, 1.25)),
        ("pega de repouso (s 470)", (60, 8, -90), 300, (0, 0, 0), (980, 120), (500, 1200), 50, (30, 1.0)),
    ]),
    "vassoura:leve": (1024, [("LEVE, 52°", (60, 52, 0), 700, (0, 0, 760), (480, 300), (500, 1380), 100, (30, 1.0))]),
    "rodilha:leve": (512, [("LEVE, 52°", (20, 52, 0), 320, (0, 0, 30), (480, 300), (1000, 1380), 50, (-30, 1.0))]),
}
PF.FOLHAS["elvira-moreiras"] = (QUADROS, (1500, 1730), "Elvira Moreiras: rodilha e vassoura de giesta")


def rodar(props, args):
    PF.rodar(props, props.AQUI, args)
