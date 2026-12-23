"""Folhas de conferência dos props (props.png). Cada prop vira um processo, para rodar em paralelo:

    python3 personagens/<slug>/props.py folha <prop>     # renderiza os quadros dele em /tmp
    python3 personagens/<slug>/props.py folha montar     # junta tudo em props.png
Sem nome, faz tudo em seguida. O nome do quadro pode levar a versão e a abertura: "pa:leve", "tenaz:cheia:16".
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
# a 52° do jogo a peça está deitada: com +X para cima, a câmera fica em az 52, el 0, giro -90 (o cabo na horizontal)
MARIA = {
    "pa": (2048, [
        ("pá, face de cima (+X)", (90, 0, -90), 2090, (0, 0, 525), (1880, 300), (20, 80), 500, (-50, 1.0)),
        ("de lado: o pescoço entra por baixo da paleta", (0, 0, -90), 2090, (0, 0, 525), (1880, 70), (20, 425), 500, (-40, 1.0)),
        ("câmera do jogo, 52° de cima", (52, 0, -90), 2090, (0, 0, 525), (1880, 250), (20, 545), 500, (-60, 1.0)),
        ("paleta: arco queimado, dentes, farinha", (90, 6, 0), 345, (0, -8, 1395), (560, 560), (20, 855), 100, (-40, 1.0)),
        ("por baixo", (-90, 6, 0), 345, (0, -8, 1372), (440, 560), (600, 855), 100, (-150, 1.0)),
        ("racha até a cravilha", (62, 26, 0), 120, (12, 0, 1300), (400, 400), (1060, 855), 20, (-40, 1.0)),
        ("borda queimada e dente", (55, 24, 0), 120, (8, 48, 1520), (400, 400), (1480, 855), 20, (-60, 1.0)),
        ("pega polida: palma direita (centro) e nó da vara", (68, 0, -90), 640, (0, 0, 40), (820, 90), (1060, 1310), 100, (-50, 1.0)),
    ]),
    "pa:leve": (1024, [
        ("LEVE, 52°", (52, 0, -90), 2090, (0, 0, 525), (1300, 180), (20, 1470), 500, (-60, 1.0)),
        ("leve: paleta", (78, 14, 0), 345, (0, -8, 1395), (300, 300), (1360, 1470), 100, (-40, 1.0)),
    ]),
    "carimbo": (1024, [
        ("carimbo: a face, uma metade para cada um", (0, 0, 0), 84, (0, 0, 4), (440, 440), (20, 1840), 20, (-60, 1.0)),
        ("52° de cima", (-24, 52, 0), 100, (0, 0, 10), (400, 440), (480, 1840), 20, (-70, 1.0)),
        ("costas: cabinho, furo e nó", (156, 22, 0), 100, (0, 0, 10), (400, 440), (900, 1840), 20, (95, 1.0)),
        ("com o cordão", (24, 14, 0), 380, (0, 50, 130), (300, 440), (1320, 1840), 100, (-50, 1.0)),
    ]),
    "carimbo:leve": (512, [("leve", (-24, 24, 0), 100, (0, 0, 10), (260, 260), (1640, 1840), 20, (-60, 1.0))]),
}
DOMINGOS = {
    "martelo": (1024, [
        ("martelo: lado", (90, 0, 0), 350, (0, 0, 95), (330, 560), (20, 80), 100, (-45, 1.0)),
        ("frente", (0, 0, 0), 350, (0, 0, 95), (200, 560), (360, 80), 100, (-45, 1.0)),
        ("câmera do jogo, 52°", (52, 0, -90), 350, (0, 0, 95), (560, 240), (580, 80), 100, (-60, 1.0)),
        ("face polida, beirada amassada", (22, 14, 0), 66, (0, -50, 233), (380, 380), (1160, 80), 20, (-60, 1.0)),
        ("cunha e olho, 3/4 de costas", (132, 34, 0), 140, (0, 4, 236), (340, 380), (1560, 80), 20, (90, 1.0)),
        ("corpo martelado, canto escuro", (66, 16, 0), 92, (0, 0, 236), (560, 250), (580, 390), 20, (-90, 1.0)),
        ("pega polida e pé esgarçado", (78, 6, -90), 150, (0, 0, -4), (380, 150), (1160, 530), 20, (-45, 1.0)),
    ]),
    "martelo:leve": (512, [("LEVE", (60, 24, 0), 380, (0, 0, 95), (220, 200), (1640, 530), 100, (-60, 1.0))]),
    "tenaz:cheia:0": (1024, [("tenaz fechada, 0°", (90, 0, -90), 500, (0, 0, 150), (620, 220), (20, 735), 100, (-45, 1.0))]),
    "tenaz:cheia:5": (1024, [
        ("parada, 5°", (90, 0, -90), 500, (0, 0, 150), (620, 220), (650, 735), 100, (-45, 1.0)),
        ("câmera do jogo, 52°", (52, 0, -90), 500, (0, 0, 150), (900, 210), (20, 1040), 100, (-90, 1.0)),
        ("de lado: as metades passam uma sobre a outra", (0, 0, -90), 500, (0, 0, 150), (900, 110), (20, 1320), 100, (40, 1.0)),
        ("rebite batido, preto de forja", (68, 18, 0), 125, (0, 0, 232), (300, 390), (1600, 1040), 20, (90, 1.0)),
    ]),
    "tenaz:cheia:16": (1024, [
        ("aberta, 16°", (90, 0, -90), 500, (0, 0, 150), (620, 220), (1280, 735), 100, (-45, 1.0)),
        ("boca: a mordida e a meia-cana", (62, 25, 0), 105, (0, 0, 338), (300, 390), (950, 1040), 20, (-135, 1.0)),
        ("a outra face", (118, 25, 0), 105, (0, 0, 338), (300, 390), (1280, 1040), 20, (-45, 1.0)),
    ]),
    "tenaz:leve:16": (512, [("LEVE, 16°", (90, 0, -90), 500, (0, 0, 150), (620, 220), (20, 1510), 100, (-45, 1.0))]),
    "ferradura": (1024, [
        ("ferradura: frente", (0, 0, 0), 96, (0, 0, 0), (300, 300), (680, 1510), 20, (-45, 1.0)),
        ("52° de cima", (-20, 52, 0), 96, (0, 0, 0), (300, 300), (990, 1510), 20, (60, 1.0)),
        ("por dentro do couro: cravos dobrados", (158, 14, 0), 96, (0, 0, 0), (300, 300), (1300, 1510), 20, (90, 1.0)),
    ]),
    "ferradura:leve": (512, [("leve", (0, 0, 0), 96, (0, 0, 0), (260, 260), (1640, 1510), 20, (-45, 1.0))]),
}
MARTIM = {
    "forcado": (2048, [
        ("forcado, lado de cima (+X): um galho só", (90, 0, -90), 1740, (0, -12, 411), (1880, 330), (20, 80), 500, (-50, 1.0)),
        ("de lado: os dentes sobem juntos", (0, 0, -90), 1740, (22, 0, 411), (1880, 130), (20, 450), 500, (-40, 1.0)),
        ("câmera do jogo, 52° de cima", (52, 0, -90), 1740, (0, 0, 411), (1880, 290), (20, 620), 500, (-60, 1.0)),
        ("três dentes que não são iguais", (90, 8, 0), 375, (0, -8, 1092), (560, 600), (20, 950), 100, (-40, 1.0)),
        ("a junta: axilas, veio que abre, casca", (66, 26, 0), 165, (5, -8, 978), (480, 600), (600, 950), 20, (-40, 1.0)),
        ("por baixo", (-90, 6, 0), 375, (0, -8, 1092), (400, 440), (1100, 950), 100, (-150, 1.0)),
        ("ponta queimada e gasta", (62, 24, 0), 80, (56, -14, 1228), (380, 440), (1520, 950), 20, (-40, 1.0)),
        ("pega polida, palma direita ao centro; nó de galho cortado", (112, 0, -90), 560, (0, 0, 60), (800, 118), (1100, 1432), 100, (-50, 1.0)),
    ]),
    "forcado:leve": (1024, [
        ("LEVE, 52°", (52, 0, -90), 1740, (0, 0, 411), (1300, 220), (20, 1600), 500, (-60, 1.0)),
        ("leve: dentes", (78, 14, 0), 375, (0, -8, 1092), (270, 290), (1360, 1600), 100, (-40, 1.0)),
    ]),
    "chapeu": (2048, [
        ("chapéu: frente, com a mordida do boi", (0, 18, 0), 490, (0, 0, 10), (700, 400), (20, 1930), 100, (-40, .85)),
        ("52° de cima", (-24, 52, 0), 490, (0, 0, 0), (560, 520), (740, 1930), 100, (-50, .75)),
        ("de lado", (90, 6, 0), 490, (0, 0, 20), (560, 250), (1320, 1930), 100, (50, .85)),
        ("mordida: palha partida e fiapos", (-40, 34, 0), 150, (-128, -166, -14), (560, 420), (1320, 2220), 20, (-40, .85)),
        ("fita de burel: sobra cosida", (112, 22, 0), 130, (84, 28, 20), (400, 300), (20, 2370), 20, (80, .85)),
        ("por baixo", (160, -24, 0), 490, (0, 0, 0), (460, 300), (440, 2370), 100, (120, .85)),
    ]),
    "chapeu:leve": (1024, [("LEVE", (-24, 40, 0), 490, (0, 0, 0), (360, 260), (920, 2490), 100, (-50, .75))]),
}
PERO = {
    "mangual:cheia:0": (1536, [
        ("mangual em linha, como na T-pose", (90, 0, -90), 2290, (0, 0, 826), (1880, 90), (20, 80), 500, (-50, 1.0)),
        ("câmera do jogo, 52°", (52, 0, -90), 2290, (0, 0, 826), (1880, 90), (20, 220), 500, (-60, 1.0)),
        ("as duas pegas polidas (s 230 a 430 e 600 a 800)", (90, 0, -90), 800, (0, 0, 190), (1000, 90), (20, 362), 100, (-50, 1.0)),
        ("elo esticado", (24, 14, 0), 130, (0, 0, 1212), (400, 520), (20, 505), 20, (-50, 1.0)),
    ]),
    "mangual:cheia:37": (1536, [
        ("dobrado 37 + 37, por cima do arco da alça", (12, 12, 0), 210, (0, 24, 1212), (460, 520), (450, 505), 20, (-50, 1.0)),
        ("o mesmo, de lado", (90, 12, 0), 210, (0, 24, 1212), (460, 520), (940, 505), 20, (-40, 1.0)),
    ]),
    "mangual:cheia:75": (1536, [("no limite, 75 + 75", (90, 12, 0), 260, (0, 40, 1180), (460, 520), (1430, 505), 20, (-40, 1.0))]),
    "cabo": (1536, [("capuz do cabo: costura, amarra, nó", (-64, 14, 0), 150, (0, 0, 1130), (400, 440), (20, 1080), 20, (-160, 1.0))]),
    "pirtigo": (1536, [
        ("pírtigo: face batida (+X)", (90, 0, -90), 780, (0, 0, 360), (1440, 110), (450, 1080), 100, (-50, 1.0)),
        ("costas", (-90, 0, -90), 780, (0, 0, 360), (1440, 110), (450, 1245), 100, (-150, 1.0)),
        ("ponta: lascas e madeira nova", (58, 22, 0), 230, (0, 0, 655), (420, 400), (20, 1580), 20, (-50, 1.0)),
    ]),
    "alecrim": (1024, [
        ("alecrim: por fora do ombro", (180, 14, 0), 100, (0, 5, 4), (300, 400), (460, 1580), 20, (150, 1.0)),
        ("de lado (o pano à esquerda)", (118, 30, 0), 100, (0, 5, 4), (300, 400), (780, 1580), 20, (120, 1.0)),
    ]),
    "mangual:leve:37": (768, [
        ("LEVE, 37 + 37", (90, 12, 0), 210, (0, 24, 1212), (380, 400), (1100, 1580), 20, (-40, 1.0)),
    ]),
    "alecrim:leve": (512, [("leve", (180, 14, 0), 100, (0, 5, 4), (300, 400), (1500, 1580), 20, (150, 1.0))]),
    "mangual:leve:0": (768, [("LEVE, 52°", (52, 0, -90), 2290, (0, 0, 826), (1880, 90), (20, 2035), 500, (-60, 1.0))]),
}
CATARINA = {
    "batedor": (2048, [
        ("batedor: face de bater (-Y)", (0, 0, -90), 640, (0, 0, 105), (1420, 330), (20, 80), 100, (-60, 1.0)),
        ("de lado", (90, 0, -90), 640, (0, 0, 105), (1420, 100), (20, 450), 100, (-50, 1.0)),
        ("costas, com a nervura que continua o cabo", (180, 0, -90), 640, (0, 0, 105), (1420, 330), (20, 595), 100, (140, 1.0)),
        ("câmera do jogo, 52°", (0, 52, -90), 720, (0, 0, 105), (1420, 280), (20, 965), 100, (-60, 1.0)),
        ("canto comido e racha de 80", (-35, 24, 0), 170, (0, 0, 345), (420, 520), (1470, 80), 20, (-60, 1.0)),
        ("mossa e veio levantado", (-40, 18, 0), 120, (-54, -8, 268), (420, 440), (1470, 645), 20, (-90, 1.0)),
        ("ombro sem degrau; pega escura", (215, 26, 0), 190, (0, 0, 60), (420, 400), (1470, 1130), 20, (150, 1.0)),
    ]),
    "batedor:leve": (1024, [("LEVE, 52°, pelas costas", (180, 52, -90), 640, (0, 0, 105), (1100, 240), (20, 1290), 100, (140, 1.0))]),
    "cordel": (512, [
        ("cordel: sete nós, todos diferentes", (10, 8, -90), 420, (0, 0, -178), (1420, 110), (20, 1590), 50, (-50, 1.0)),
        ("o nó de 20, o do dedo dela", (20, 14, 0), 90, (0, 0, -186), (420, 420), (1470, 1590), 20, (-50, 1.0)),
    ]),
    "cordel:leve": (256, [("LEVE, 52°", (0, 52, -90), 420, (0, 0, -178), (1420, 110), (20, 1770), 50, (-50, 1.0))]),
}
GUIOMAR = {
    "cutelo": (1024, [
        ("cutelo: chapa batida, fio claro", (90, 0, -90), 370, (0, -22, 105), (900, 300), (20, 80), 50, (50, 1.0)),
        ("a mesma chapa com a luz do outro lado", (90, 0, -90), 370, (0, -22, 105), (900, 300), (960, 80), 50, (110, 1.0)),
        ("por cima (costas) e como a câmera do jogo o vê na pose", (180, 0, -90), 370, (0, -22, 105), (900, 100), (20, 430), 50, (0, 1.0)),
        ("", (-113, 57, -90), 370, (0, -22, 105), (900, 260), (20, 580), 50, (-60, 1.0)),
        ("fio: riscos da pedra, dente, onda", (76, -8, -90), 90, (0, -52, 200), (440, 410), (960, 430), 20, (0, 1.0)),
        ("talas, espiga, rebites, sebo", (58, 24, 0), 150, (0, 0, 0), (440, 410), (1420, 430), 20, (-20, 1.0)),
    ]),
    "cutelo:leve": (512, [("LEVE", (90, 0, -90), 370, (0, -22, 105), (440, 150), (20, 895), 50, (50, 1.0)),
                          ("LEVE, 52° na pose", (-113, 57, -90), 370, (0, -22, 105), (440, 150), (480, 895), 50, (-60, 1.0))]),
    "tampa": (2048, [
        ("tampa: face de fora", (0, 0, 0), 500, (0, 0, 0), (620, 620), (20, 1100), 100, (-60, 1.0)),
        ("por dentro: travessas e pega", (180, 0, 0), 500, (0, 0, 0), (620, 620), (650, 1100), 100, (130, 1.0)),
        ("de lado", (90, 0, 0), 145, (0, -38, 0), (180, 620), (1280, 1100), 100, (-40, 1.0)),
        ("chanfro, batoque, talho, mossa", (-35, 35, 0), 230, (-40, -66, 165), (410, 620), (1470, 1100), 50, (-60, 1.0)),
        ("pega a 38 da tábua", (150, 30, 0), 330, (0, 0, 20), (620, 470), (20, 1775), 50, (130, 1.0)),
        ("marca de umidade: linha de água, sem vermelho", (-14, 20, 0), 260, (-30, -70, -130), (620, 470), (650, 1775), 50, (-60, 1.0)),
    ]),
    "tampa:leve": (1024, [("LEVE, 52° na inclinação da pose", (-23, 30, -15), 640, (0, -40, 0), (610, 470), (1280, 1775), 100, (-60, 1.0))]),
    "chaves": (1024, [
        ("nove chaves, três modelos, três tamanhos", (0, 0, 0), 250, (0, 0, -110), (620, 640), (20, 2300), 50, (-60, 1.0)),
        ("quatro com fio, cada um com o seu nó", (0, 0, 0), 116, (0, 0, -100), (620, 640), (650, 2300), 20, (-60, 1.0)),
        ("de lado", (90, 0, 0), 73, (0, 0, -110), (180, 640), (1280, 2300), 50, (-40, 1.0)),
    ]),
    "chaves:leve": (512, [("LEVE, 52°: cinco chaves", (0, 52, 0), 220, (0, 0, -112), (410, 300), (1470, 2300), 50, (-60, 1.0)),
                          ("LEVE", (0, 0, 0), 250, (0, 0, -110), (410, 290), (1470, 2650), 50, (-60, 1.0))]),
}
FOLHAS = {"estevao-gil": (ESTEVAO, (1920, 1440), "Estêvão Gil: machado de lenha, cunha do pai, fivela"),
          "constanca-gil": (CONSTANCA, (1920, 1710), "Constança Gil: foice de mão, dedais de cana, chapéu de palha"),
          "maria-afonso": (MARIA, (1920, 2360), "Maria Afonso: pá de forno e carimbo de pão"),
          "domingos-vasques": (DOMINGOS, (1920, 1880), "Domingos Vasques: martelo de ferrador, tenaz, ferradura de burrinha"),
          "martim-peres": (MARTIM, (1920, 2790), "Martim Peres: forcado de um galho só e chapéu de palha"),
          "pero-anes": (PERO, (1920, 2180), "Pero Anes: mangual de três peças e raminho de alecrim"),
          "catarina-esteves": (CATARINA, (1920, 2070), "Catarina Esteves: batedor de roupa e cordel de sete nós"),
          "guiomar-nunes": (GUIOMAR, (1920, 3010), "Guiomar Nunes: cutelo de cozinha, tampa de barril e argola com chaves")}


def rodar(props, pasta, args):
    quadros, (l, a), titulo = FOLHAS[pasta.name]
    tmp = TMP / pasta.name
    tmp.mkdir(parents=True, exist_ok=True)
    for nome, (n, vistas) in quadros.items():
        if args and nome not in args:
            continue
        preparar_cena()
        peca, versao, *abre = (nome.split(":") + ["cheia"])[:3] if ":" in nome else (nome, "cheia")
        props.pintado(peca, versao, n, *([float(abre[0])] if abre and abre[0] != "cheia" else []))
        for i, (_, (az, el, g), larg, alvo, px, _, _, luz) in enumerate(vistas):
            B.estudio(luz[2] if len(luz) > 2 else alvo, luz[:2])          # 3º valor: centro das luzes, se não for o alvo
            B.foto(tmp / f"{nome.replace(':', '_')}_{i}.png", alvo, az, el, larg, px, g)
    if args and "montar" not in args:
        return
    Q = [dict(img=tmp / f"{nome.replace(':', '_')}_{i}.png", x=v[5][0], y=v[5][1] + 22, rotulo=v[0], px_mm=v[4][0] / v[2], regua=v[6])
         for nome, (_, vistas) in quadros.items() for i, v in enumerate(vistas)]
    print(B.folha(Q, pasta / "props.png", l, a, titulo))


estevao = constanca = rodar
