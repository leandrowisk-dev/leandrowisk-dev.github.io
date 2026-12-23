"""Folhas de conferência dos props (props.png). Cada prop vira um processo, para rodar em paralelo:

    python3 personagens/<slug>/props.py folha <prop>     # renderiza os quadros dele em /tmp
    python3 personagens/<slug>/props.py folha montar     # junta tudo em props.png
Sem nome, faz tudo em seguida.
"""
import os
import pathlib
import tempfile

import props_base as B
from blender_lib import preparar_cena

TMP = pathlib.Path(os.environ.get("PROPS_TMP", tempfile.gettempdir())) / "props_folha"

# rótulo, câmera (azimute, elevação, giro), largura do quadro em mm, alvo em mm, px (l, a), lugar (x, y), régua mm, luz (graus, força)
ESTEVAO = {
    "machado": (2048, [
        ("face de cima (+X): os três talhos no pé", (90, 4, -90), 890, (0, -40, -190), (1240, 300), (20, 80), 100, (-40, 1.0)),
        ("face de baixo", (-90, 4, 90), 890, (0, -40, -190), (1240, 300), (20, 435), 100, (-165, 1.0)),
        ("cabeça: ferro, solda torta e aço", (68, 16, 0), 270, (0, -46, 185), (600, 480), (1290, 80), 100, (0, 1.0)),
        ("talão batido, 3/4 de costas", (148, 22, 0), 250, (0, -30, 185), (440, 440), (20, 790), 100, (95, 1.0)),
        ("de cima: o cabo entra pelo alto", (60, 62, 0), 260, (0, -45, 200), (440, 440), (470, 790), 100, (120, 1.0)),
        ("fio, solda e dentes", (76, 10, 0), 100, (0, -118, 172), (440, 440), (920, 790), 20, (3, 1.0)),
    ]),
    "cunha": (1024, [
        ("cunha: frente", (-14, 12, 0), 180, (0, -14, -80), (250, 400), (1400, 625), 100, (-70, 1.0)),
        ("lado", (82, 8, 0), 180, (0, -14, -80), (250, 400), (1650, 625), 100, (10, 1.0)),
        ("cabeça esgarçada e nó", (32, 36, 0), 112, (0, -16, -60), (300, 300), (1400, 1080), 50, (-40, 1.0)),
    ]),
    "fivela": (512, [("fivela Ø 46", (-18, 22, 0), 66, (0, -4, 0), (200, 200), (1710, 1130), 10, (-60, 1.0))]),
}
CONSTANCA = {
    "foice": (2048, [
        ("foice: face de cima", (84, 8, 0), 450, (-20, -62, 153), (560, 560), (20, 80), 100, (40, 1.0)),
        ("de costas", (-70, 14, 0), 450, (-20, -62, 153), (430, 560), (590, 80), 100, (-160, 1.0)),
        ("de lado: lâmina 35 abaixo", (8, 4, 0), 450, (-15, -62, 153), (270, 560), (1030, 80), 100, (-60, 1.0)),
        ("fio, nervura e martelado", (84, 8, 0), 100, (-35, 18, 235), (560, 420), (1310, 80), 20, (40, 1.0, (-20, -62, 153))),
        ("pescoço, virola e talhos", (52, 22, 0), 120, (-14, -2, 72), (380, 420), (1490, 555), 20, (40, 1.0)),
    ]),
    "dedais": (1024, [
        ("dedais: costas, com os talhos", (84, 14, 0), 200, (0, 0, -25), (420, 480), (20, 700), 100, (10, 1.0)),
        ("lado do polegar, riscado", (28, 34, 0), 112, (0, 0, 18), (400, 480), (450, 700), 20, (-40, 1.0)),
    ]),
    "chapeu": (2048, [
        ("chapéu: frente", (14, 26, 0), 350, (0, 0, -30), (600, 460), (870, 720), 100, (-20, .75)),
        ("costas, por baixo", (160, -24, 0), 350, (0, 0, -60), (450, 420), (20, 1235), 100, (120, .75)),
        ("trança costurada em espiral", (30, 48, 0), 120, (36, -92, 8), (450, 420), (490, 1235), 20, (-10, .75)),
        ("de cima", (0, 89, 0), 345, (0, 0, 0), (420, 420), (960, 1235), 100, (0, .6)),
        ("nó do cordão, à esquerda", (50, 5, 0), 90, (52, -52, -160), (380, 420), (1490, 1235), 20, (0, .9)),
    ]),
}
FOLHAS = {"estevao-gil": (ESTEVAO, (1920, 1440), "Estêvão Gil: machado de lenha, cunha do pai, fivela"),
          "constanca-gil": (CONSTANCA, (1920, 1710), "Constança Gil: foice de mão, dedais de cana, chapéu de palha")}


def rodar(props, pasta, args):
    quadros, (l, a), titulo = FOLHAS[pasta.name]
    tmp = TMP / pasta.name
    tmp.mkdir(parents=True, exist_ok=True)
    for nome, (n, vistas) in quadros.items():
        if args and nome not in args:
            continue
        preparar_cena()
        props.pintado(nome, "cheia", n)
        for i, (_, (az, el, g), larg, alvo, px, _, _, luz) in enumerate(vistas):
            B.estudio(luz[2] if len(luz) > 2 else alvo, luz[:2])          # 3º valor: centro das luzes, se não for o alvo
            B.foto(tmp / f"{nome}_{i}.png", alvo, az, el, larg, px, g)
    if args and "montar" not in args:
        return
    Q = [dict(img=tmp / f"{nome}_{i}.png", x=v[5][0], y=v[5][1] + 22, rotulo=v[0], px_mm=v[4][0] / v[2], regua=v[6])
         for nome, (_, vistas) in quadros.items() for i, v in enumerate(vistas)]
    print(B.folha(Q, pasta / "props.png", l, a, titulo))


estevao = constanca = rodar
