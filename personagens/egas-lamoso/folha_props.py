"""Quadros da folha de conferência (props.png), no motor comum `estudio/props_folha.py`:

    python3 personagens/egas-lamoso/props.py folha [quadro | montar]
"""
import props_folha as PF

# rótulo, câmera (azimute, elevação, giro), largura do quadro em mm, alvo em mm, px (l, a), lugar (x, y), régua mm, luz (graus, força)
QUADROS = {
    "balanca": (2048, [
        ("a balança que lê como vara, em pé", (64, 8, 0), 1070, (0, 40, -125), (600, 1180), (20, 80), 500, (-20, .7)),
        ("riscas e pega (s 890 a 1410)", (64, 0, -90), 520, (0, 0, 0), (1240, 130), (660, 80), 100, (-20, .7)),
        ("cabeça, braço, olhal e corrente", (72, 14, 0), 330, (0, 62, 720), (600, 600), (660, 270), 100, (10, 1.0)),
        ("a pedra: cinta, cravos, argola chumbada", (30, 16, 0), 280, (0, 150, 555), (600, 600), (1300, 270), 100, (-40, 1.0)),
        ("fundo raspado, riscos de escopro", (30, -58, 0), 230, (0, 150, 510), (480, 460), (660, 930), 50, (20, 1.0, (0, 150, -300))),
        ("ponta de ferro", (64, 10, 0), 225, (0, 0, -1055), (340, 460), (1170, 930), 50, (-20, 1.0)),
        ("elos de 40 × 24 na garganta do braço", (118, 12, 0), 110, (0, 150, 755), (360, 460), (1540, 930), 20, (40, 1.0)),
    ]),
    "balanca:leve": (1024, [("LEVE, 52°", (30, 52, 0), 900, (0, 60, 420), (460, 460), (20, 1460), 500, (-20, 1.0))]),
    "corrente_de_oficio": (2048, [
        ("corrente de ofício (caminho estimado)", (0, 14, 0), 540, (0, -60, 1400), (640, 460), (510, 1460), 100, (-30, 1.0)),
        ("elo de 74 × 44 e argolas", (-32, 8, 0), 190, (-112, -190, 1405), (700, 460), (1200, 1460), 20, (-50, 1.0)),
        ("medalha: a balança em relevo, polida do polegar", (0, 6, 0), 124, (0, -225, 1296), (600, 560), (20, 1990), 20, (-40, 1.0)),
    ]),
    "corrente_de_oficio:leve": (1024, [("LEVE, 52°", (0, 52, 0), 660, (0, -60, 1385), (640, 460), (660, 1990), 100, (-30, 1.0))]),
}
PF.FOLHAS["egas-lamoso"] = (QUADROS, (1920, 2620), "Egas Lamoso: balança romana (haste, corrente curta, pedra) e corrente de ofício")


def rodar(props, args):
    PF.rodar(props, props.AQUI, args)
