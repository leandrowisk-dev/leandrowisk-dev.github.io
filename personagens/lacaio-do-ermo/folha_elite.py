"""Folha de conferência da roçadoura de elite: props/rocadoura_elite.png, com a comum ao lado.

    python3 personagens/lacaio-do-ermo/props_elite.py folha [quadro | montar]
"""
import os
import pathlib
import tempfile

import props_base as B
from blender_lib import preparar_cena

TMP = pathlib.Path(os.environ.get("PROPS_TMP", tempfile.gettempdir())) / "props_folha" / "lacaio-elite"
AM = int(os.environ.get("AMOSTRAS", "96"))
CIMA = (90, 0, -90)                                          # deitada: a lâmina à esquerda, o bico para baixo
# quadro: (versão, comum?, [(rótulo, câmera, largura mm, alvo mm, px, lugar, régua mm, luz)])
QUADROS = {
    "elite": ("cheia", False, [
        ("elite: 1810, face da emenda", CIMA, 1900, (0, -50, -250), (1880, 300), (20, 80), 500, (-60, 1.0, (0, -50, 300))),
        ("lâmina de 510: corpo, fio de 14, bico de 128 e gancho", CIMA, 640, (0, -45, 370), (1240, 560), (20, 780), 100, (-60, 1.0)),
        ("a outra face, luz do outro lado", (-90, 0, 90), 640, (0, -45, 370), (920, 416), (20, 1390), 100, (150, 1.0)),
        ("bico e fio", (70, 14, -90), 230, (0, -95, 610), (600, 416), (960, 1390), 50, (-40, 1.0)),
        ("gancho de 66 × 42 e carepa", (76, 10, -90), 230, (0, 30, 230), (600, 560), (1300, 780), 50, (-60, 1.0)),
    ]),
    "comum": ("cheia", True, [("comum: 1640, na mesma escala", CIMA, 1900, (0, -50, -250), (1880, 240), (20, 460), 500, (-60, 1.0, (0, -50, 300)))]),
    "leve": ("leve", False, [("LEVE, câmera do jogo, 52°", (90, 52, -60), 900, (0, -45, 300), (900, 420), (20, 1860), 100, (-60, 1.0))]),
    "comum_leve": ("leve", True, [("comum LEVE, 52°, mesma escala", (90, 52, -60), 900, (0, -45, 300), (900, 420), (960, 1860), 100, (-60, 1.0))]),
}


def rodar(props, args):
    TMP.mkdir(parents=True, exist_ok=True)
    for nome, (versao, comum, vistas) in QUADROS.items():
        if args and nome not in args:
            continue
        preparar_cena()
        props.pintada(versao, comum)
        for i, (_, (az, el, g), larg, alvo, px, _, _, luz) in enumerate(vistas):
            B.estudio(luz[2] if len(luz) > 2 else alvo, luz[:2])
            B.foto(TMP / f"{nome}_{i}.png", alvo, az, el, larg, px, g, AM)
    if args and "montar" not in args:
        return
    Q = [dict(img=TMP / f"{nome}_{i}.png", x=v[5][0], y=v[5][1] + 22, rotulo=v[0], px_mm=v[4][0] / v[2], regua=v[6])
         for nome, (_, _, vistas) in QUADROS.items() for i, v in enumerate(vistas)]
    print(B.folha(Q, props.AQUI / "props" / "rocadoura_elite.png", 1920, 2340, "Lacaio do Ermo: roçadoura do elite (mesmo atlas, mesmas pegas)"))
