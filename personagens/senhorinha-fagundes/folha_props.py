"""Quadros da folha de conferência (props.png), no motor comum `estudio/props_folha.py`:

    python3 personagens/senhorinha-fagundes/props.py folha [quadro | montar]
"""
import props_folha as PF

# rótulo, câmera (azimute, elevação, giro), largura do quadro em mm, alvo em mm, px (l, a), lugar (x, y), régua mm, luz (graus, força)
QUADROS = {
    "aguilhada": (2048, [
        ("aguilhada de 1,85 m: em S, nove nós", (90, 0, -90), 1900, (0, 0, -175), (1880, 110), (20, 80), 500, (-50, 1.0, (0, 0, 0))),
        ("câmera do jogo, 52°", (52, 0, -90), 1900, (0, 0, -175), (1880, 110), (20, 240), 500, (-60, 1.0, (0, 0, 0))),
        ("as duas pegas polidas (s 700 a 900 e 1000 a 1260)", (70, 0, -90), 640, (0, 6, -110), (1240, 130), (20, 400), 100, (-50, 1.0)),
        ("pazinha: fio gasto em curva, terra seca", (64, 12, 0), 200, (0, 4, -1015), (460, 560), (20, 600), 50, (70, 1.0)),
        ("de lado", (6, 8, 0), 200, (0, 4, -1015), (300, 560), (500, 600), 50, (-50, 1.0)),
        ("ponteira: alvado, cravo, ponta romba", (-20, 8, 0), 150, (0, 4, 700), (420, 560), (820, 600), 50, (-60, 1.0)),
        ("nó com olho (s 620)", (62, 10, 0), 130, (0, 26, -480), (440, 560), (1260, 600), 20, (0, 1.0)),
    ]),
    "aguilhada:leve": (1024, [("LEVE, 52°", (52, 0, -90), 1900, (0, 0, -175), (1240, 90), (20, 1690), 500, (-60, 1.0, (0, 0, 0)))]),
    "bolsa:cheia:1": (1024, [
        ("bolsa do contrato (curva de exemplo)", (-12, 8, 0), 185, (0, 0, 0), (460, 420), (20, 1230), 50, (-40, 1.0)),
        ("pala, botão de osso, canto de pergaminho", (-22, 16, 0), 76, (-14, -8, 30), (460, 420), (500, 1230), 20, (-50, 1.0)),
        ("canto que a mão gastou", (30, 14, 0), 70, (44, 0, 32), (420, 420), (980, 1230), 20, (20, 1.0)),
    ]),
    "bolsa:leve:1": (512, [("LEVE", (-12, 20, 0), 185, (0, 0, 0), (300, 420), (1420, 1230), 50, (-40, 1.0))]),
}
PF.FOLHAS["senhorinha-fagundes"] = (QUADROS, (1920, 1840), "Senhorinha Fagundes: aguilhada de zambujeiro e bolsa do contrato")


def rodar(props, args):
    PF.rodar(props, props.AQUI, args)
