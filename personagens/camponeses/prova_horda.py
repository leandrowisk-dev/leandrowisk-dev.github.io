"""Folha de prova leve x horda: `personagens/camponeses/horda.jpg`.

    THREE_DIR=<pasta do pacote three> python3 personagens/camponeses/prova_horda.py [pasta de rascunho]
Usa `../mosteiro/animacoes/previa.js` (câmera do jogo: 42 graus, campo de 32, 14 m). Precisa de node com playwright e do Pillow.
"""
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

AQUI = pathlib.Path(__file__).resolve().parent
PREVIA = AQUI.parent / "mosteiro" / "animacoes" / "previa.js"
FIG = [  # nome, pasta, [(ação, quadros)], quadro do golpe
    ("Arqueira", "sancha-rodrigues", [("idle-loop", "1"), ("walk-loop", "9"), ("alert", "13"), ("attack", "10,21,24"), ("death", "24,76")]),
    ("Malhador", "pero-anes", [("idle-loop", "1"), ("walk-loop", "11"), ("alert", "13"), ("attack", "11,17,20"), ("death", "30,79")]),
    ("Pastor", "afonso-pires", [("idle-loop", "1"), ("walk-loop", "8"), ("alert", "13"), ("attack", "14,20,28"), ("death", "24,70")]),
    ("Forcado", "martim-peres", [("idle-loop", "1"), ("walk-loop", "10"), ("alert", "13"), ("attack", "9,13,18"), ("death", "30,76")]),
]
ALT = {"Malhador": (2.4, 2.7), "Forcado": (1.9, 2.2), "Arqueira": (1.9, 2.1)}      # altura do quadro em metros: (jogo, grande)
AZ = "0,45,90,180,270,315"


def tira(glb, saida, cenas, **k):
    op = {"cenas": ";".join(f"{a}:{q}" for a, q in cenas), "el": "42", "lente": "jogo", "alvo": "mixamorigHips", **k}
    subprocess.run(["nice", "-n", "10", "node", str(PREVIA), "folha", str(glb), str(saida), *(f"{a}={b}" for a, b in op.items())], check=True)
    return Image.open(saida)


def main():
    tmp = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp())
    fonte = lambda t: ImageFont.load_default(t)
    blocos = []
    for nome, slug, cenas in FIG:
        glb = {v: AQUI.parent / slug / f"{slug}_{v}.glb" for v in ("leve", "horda")}
        if not glb["horda"].exists():
            continue
        # tamanho do jogo: 6 ângulos x 8 instantes; grande (2,6 vezes): 1 ângulo por instante, em 3/4 e de costas
        peq = {v: tira(g, tmp / f"{slug}_{v}_p.png", cenas, az=AZ, lado="150x180", alt=ALT.get(nome, (1.9, 0))[0]) for v, g in glb.items()}
        gra = {v: tira(g, tmp / f"{slug}_{v}_g.png", cenas, az="45,200", lado="300x330", alt=ALT.get(nome, (0, 1.9))[1]) for v, g in glb.items()}
        W = gra["leve"].width
        B = Image.new("RGB", (W, 56 + 4 * 330 + 30 + peq["leve"].height + 12), "#1d1c1a")
        d = ImageDraw.Draw(B)
        d.text((10, 6), nome, fill="#ffe9b0", font=fonte(30))
        x = 0
        for a, qs in cenas:
            for q in qs.split(","):
                d.text((x + 6, 40), f"{a} q{q}", fill="#cfc6ae", font=fonte(14)); x += 300
        y = 58
        for lin in range(2):
            for v in ("leve", "horda"):
                B.paste(gra[v].crop((0, lin * 330, W, lin * 330 + 330)), (0, y))
                d.text((8, y + 6), v, fill="#ffe08a" if v == "horda" else "#ffffff", font=fonte(20)); y += 330
        d.text((10, y + 6), f"tamanho do jogo; {AZ} graus, de cima para baixo; leve do lado esquerdo, horda do lado direito", fill="#cfc6ae", font=fonte(16))
        y += 30
        B.paste(peq["leve"], (0, y)); B.paste(peq["horda"], (W // 2, y))
        blocos.append(B)
        B.save(tmp / f"bloco_{slug}.png")
    F = Image.new("RGB", (blocos[0].width, sum(b.height for b in blocos)))
    y = 0
    for b in blocos:
        F.paste(b, (0, y)); y += b.height
    for q in range(88, 40, -4):
        F.save(AQUI / "horda.jpg", quality=q, optimize=True, progressive=True)
        if (AQUI / "horda.jpg").stat().st_size < 1.95e6:
            break
    print(F.size, q, (AQUI / "horda.jpg").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
