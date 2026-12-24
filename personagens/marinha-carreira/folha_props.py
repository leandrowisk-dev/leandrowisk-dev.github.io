"""Quadros da folha de conferência (props.png), no motor comum `estudio/props_folha.py`:

    python3 personagens/marinha-carreira/props.py folha [quadro | montar]
"""
import props_folha as PF

# rótulo, câmera (azimute, elevação, giro), largura do quadro em mm, alvo em mm, px (l, a), lugar (x, y), régua mm, luz (graus, força)
QUADROS = {
    "canudo": (1024, [
        ("canudo, 560 × 66", (75, 10, -90), 620, (0, 0, 0), (1100, 190), (20, 80), 100, (-30, 1.0)),
        ("ponta de cima: tampa atada e lacre", (75, 14, 0), 190, (0, 0, 226), (440, 460), (1140, 80), 20, (20, 1.0)),
        ("nó da cana e riscos de unha", (80, 6, 0), 170, (0, 0, 20), (540, 420), (20, 330), 20, (30, 1.0)),
        ("como no jogo, 52°", (70, 52, 0), 520, (0, 0, 0), (540, 420), (580, 330), 100, (-30, 1.0)),
    ]),
    "correia": (1024, [("correia, caminho estimado", (0, 20, 0), 560, (10, 0, 1160), (440, 460), (1140, 610), 100, (-30, 1.0))]),
    "faca": (1024, [
        ("faca de mato, 340", (90, 6, -90), 380, (0, -4, 100), (1100, 270), (20, 810), 50, (20, 1.0)),
        ("lâmina, bisel e ferrugem junto ao cabo", (72, 14, -90), 170, (0, -4, 120), (540, 440), (20, 1150), 20, (30, 1.0)),
        ("cabo forrado, cordão", (60, 10, -90), 170, (0, -14, -14), (540, 440), (580, 1150), 20, (0, 1.0)),
    ]),
    "canudo:leve": (512, [("LEVE, 52°", (70, 52, 0), 520, (0, 0, 0), (210, 440), (1140, 1150), 100, (-30, 1.0))]),
    "faca:leve": (512, [("LEVE, 52°", (80, 40, 0), 300, (0, 0, 100), (210, 440), (1370, 1150), 50, (20, 1.0))]),
}
PF.FOLHAS["marinha-carreira"] = (QUADROS, (1600, 1640), "Marinha Carreira: canudo de recados, correia e faca de mato")


def rodar(props, args):
    PF.rodar(props, props.AQUI, args)
