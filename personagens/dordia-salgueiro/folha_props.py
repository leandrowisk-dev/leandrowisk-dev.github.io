"""Quadros da folha de conferência (props.png), no motor comum `estudio/props_folha.py`:

    python3 personagens/dordia-salgueiro/props.py folha [quadro | montar]
"""
import props_folha as PF

# rótulo, câmera (azimute, elevação, giro), largura do quadro em mm, alvo em mm, px (l, a), lugar (x, y), régua mm, luz (graus, força)
QUADROS = {
    "prato": (1024, [
        ("prato e vela, de frente", (0, 12, 0), 170, (0, 0, 68), (600, 520), (20, 80), 50, (-40, .8)),
        ("câmera do jogo, 52°", (0, 52, 0), 170, (0, 0, 52), (600, 520), (650, 80), 50, (-40, .8)),
        ("lasca na borda", (32, 30, 0), 56, (28, -54, 26), (400, 400), (1280, 80), 20, (-30, .8)),
        ("por baixo: mancha de fogo", (150, -28, 0), 160, (0, 0, 46), (400, 400), (20, 670), 50, (150, 1.3)),
        ("escorrido e poça", (75, 26, 0), 72, (6, 4, 52), (460, 460), (450, 670), 20, (40, .8)),
        ("beira que cedeu, bacia e pavio", (60, 44, 0), 46, (3, 3, 90), (400, 400), (940, 670), 10, (-20, .8)),
    ]),
    "prato:leve": (512, [("LEVE, 52°", (0, 52, 0), 170, (0, 0, 52), (440, 400), (1370, 670), 50, (-40, .8))]),
    "colar": (2048, [
        ("colar das nove casas (o lado direito dela à esquerda)", (0, 8, 0), 340, (0, 0, -190), (640, 960), (20, 1210), 50, (-40, 1.0)),
        ("as seis do lado direito", (-14, 6, 0), 240, (-72, -20, -190), (580, 700), (690, 1210), 20, (-40, 1.0)),
        ("as três do fundo", (0, 10, 0), 124, (0, -38, -408), (580, 420), (1310, 1210), 20, (-40, 1.0)),
        ("cordel nu e nó na nuca", (160, 24, 0), 70, (-4, 178, 62), (280, 400), (1310, 1700), 10, (120, 1.0)),
    ]),
    "colar:leve": (1024, [("LEVE, 52°", (0, 52, 0), 330, (0, 0, -190), (280, 400), (1610, 1700), 50, (-40, 1.0))]),
    "matraca": (1024, [
        ("matraca: batente atado", (0, 4, 0), 400, (0, 0, -140), (600, 840), (20, 2260), 100, (-40, 1.0)),
        ("tira de linho e nó", (-24, 14, 0), 130, (0, -20, -168), (580, 520), (650, 2260), 20, (-40, 1.0)),
        ("laçadas no cinto", (36, 24, 0), 110, (0, 0, -36), (400, 520), (1260, 2260), 20, (-20, 1.0)),
        ("de lado", (90, 4, 0), 380, (0, 0, -140), (200, 520), (1690, 2260), 100, (40, 1.0)),
    ]),
    "matraca:leve": (512, [("LEVE", (-20, 30, 0), 460, (0, 0, -140), (400, 260), (650, 2850), 100, (-40, 1.0))]),
}
PF.FOLHAS["dordia-salgueiro"] = (QUADROS, (1920, 3200), "Dórdia Salgueiro: prato, vela e chama; colar das nove casas; matraca atada")


def rodar(props, args):
    PF.rodar(props, props.AQUI, args)
