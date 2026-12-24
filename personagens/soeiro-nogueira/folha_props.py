"""Quadros da folha de conferência (props.png), no motor comum `estudio/props_folha.py`:

    python3 personagens/soeiro-nogueira/props.py folha [quadro | montar]
"""
import props_folha as PF

# rótulo, câmera (azimute, elevação, giro), largura do quadro em mm, alvo em mm, px (l, a), lugar (x, y), régua mm, luz (graus, força)
QUADROS = {
    "vara_com_pano": (2048, [
        ("vara de 2,35 m, em T-pose: o pano a prumo", (90, 0, -90), 2420, (0, 0, 495), (1880, 80), (20, 80), 500, (-50, 1.0, (0, 0, 0))),
        ("a pega polida e a linha da água, s 890 a 1410", (60, 0, -90), 520, (0, 0, 470), (1880, 200), (20, 210), 100, (-50, 1.0)),
        ("pé: madeira aberta, mossas e crosta de cal", (60, 0, -90), 300, (0, -10, -550), (920, 240), (20, 460), 50, (-50, 1.0)),
        ("ponta e atado", (30, 8, -90), 200, (0, 0, 1585), (920, 240), (980, 460), 50, (-50, 1.0)),
        ("tiras, lado de fora", (0, 90, 90), 640, (-290, 0, 1570), (460, 640), (20, 760), 100, (-30, .55)),
        ("bainha e pesponto", (0, 90, 90), 130, (-540, 40, 1570), (460, 400), (500, 760), 20, (-30, .55)),
        ("nó, gola e fio", (-30, 0, -90), 130, (-34, 0, 1570), (460, 400), (980, 760), 20, (-60, .7)),
        ("boca do pé", (40, -38, 0), 90, (0, -10, -665), (400, 400), (1460, 760), 20, (-20, 1.0)),
    ]),
    "vara_com_pano:cheia:1": (2048, [
        ("pose parada, câmera do jogo, 52°", (0, 52, 0), 1700, (-60, 150, 250), (460, 640), (500, 1240), 500, (-40, 1.0)),
        ("pose parada, de lado", (-90, 0, 0), 2300, (0, 100, 180), (460, 460), (980, 1240), 500, (-90, .6)),
    ]),
    "vara_com_pano:cheia:3": (1024, [("order: tiras abertas", (150, 20, 0), 800, (0, 0, 980), (400, 460), (1460, 1240), 100, (120, 1.0))]),
    "vara_com_pano:leve:1": (1024, [("LEVE, 52°", (0, 52, 0), 1700, (-60, 150, 250), (460, 460), (20, 1940), 500, (-40, 1.0))]),
    "corda": (2048, [
        ("corda: duas voltas e nó (medida estimada)", (24, 14, 0), 620, (20, 0, 1310), (460, 460), (500, 1940), 100, (-40, 1.0)),
        ("três pernas torcidas, passo de 46", (24, 14, 0), 150, (95, -140, 1240), (460, 460), (980, 1940), 20, (-40, 1.0)),
        ("nó chato", (50, -8, 0), 230, (150, -60, 1135), (400, 460), (1460, 1940), 50, (10, 1.0)),
    ]),
    "corda:leve": (1024, [("LEVE", (24, 14, 0), 620, (20, 0, 1310), (460, 300), (20, 1440), 100, (-40, 1.0))]),
}
PF.FOLHAS["soeiro-nogueira"] = (QUADROS, (1920, 2460), "Soeiro Nogueira: vara de puxador, pano de sinal e corda torcida")


def rodar(props, args):
    PF.rodar(props, props.AQUI, args)
