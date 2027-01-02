"""
Confere um jogo de ponta a ponta, sem ninguém olhando.

Uso:
    python3 estudio-jogos/testar.py <jogo>                 # tudo, em paralelo
    python3 estudio-jogos/testar.py <jogo> --so testes     # só os testes automáticos
    python3 estudio-jogos/testar.py <jogo> --so robo       # só o robô jogando
    python3 estudio-jogos/testar.py <jogo> --roteiros vitoria,toque   # só estes roteiros
    python3 estudio-jogos/testar.py <jogo> --roteiros hordas --telas monitor,tablet

1. Importa os arquivos e falha se a Godot reclamar de qualquer coisa.
2. Roda projeto/testes/teste_*.gd.
3. O robô joga cada roteiro de projeto/testes/roteiros/ em três telas (celular deitado,
   celular em pé, computador) e tira fotos em estudio-jogos/saida/<jogo>/fotos/<tela>/.

As fotos são a prova: abra e olhe antes de dizer que está pronto. O desenho aqui é feito
pelo processador, então o robô mede peso (desenhos e triângulos por quadro), não fps.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

import multidao
from comum import SAIDA, erros_de, projeto, rodar_godot
from importar_personagem import sincronizar

TELAS = {"celular": (1280, 592), "em-pe": (592, 1280), "computador": (1280, 720)}
# Só com --telas: o painel por cima do jogo tem de ficar bem nestas também.
OUTRAS = {"monitor": (2560, 1440), "largo": (3440, 1440), "tablet": (1024, 768), "dobravel": (1100, 950)}
# Teto por quadro para celular comum. Passou, vira aviso para o Testador julgar.
TETO = {"desenhos": 150, "triangulos": 250_000}
# Foto com mais do que isto de uma cor só é tela vazia: o robô passava por ela sem a ver. Numa foto boa a cor mais comum não chega a 20%.
VAZIA = 0.95


def vazia(foto) -> bool:
    pequena = Image.open(foto).convert("RGB").resize((160, 90), Image.NEAREST)
    return max(n for n, _ in pequena.getcolors(160 * 90)) > VAZIA * 160 * 90


def refazer_imagens(raiz) -> None:
    """A Godot não volta a importar as imagens quando muda em project.godot o modo de as comprimir: faz-se aqui."""
    modo = "\n".join(re.findall(r"^textures/webp_compression/.*$", (raiz / "project.godot").read_text(encoding="utf-8"), re.M))
    selo = raiz / ".godot/webp.txt"
    if selo.parent.exists() and (selo.read_text(encoding="utf-8") if selo.exists() else "") != modo:
        for velha in (raiz / ".godot/imported").glob("*.ctex"):
            velha.unlink()
        selo.write_text(modo, encoding="utf-8")


def importar(jogo: str) -> list[str]:
    raiz = projeto(jogo)
    refazer_imagens(raiz)
    mudou = sincronizar(jogo)
    primeira = not (raiz / ".godot/imported").exists()
    log = SAIDA / jogo / "importar.log"
    codigo, texto = rodar_godot(["--headless", "--path", raiz, "--import"], log, 600)
    if primeira or mudou:  # a 1ª passada registra as classes; só a 2ª mostra erro de verdade
        codigo, texto = rodar_godot(["--headless", "--path", raiz, "--import"], log, 600)
    problemas = erros_de(texto) + ([f"importação saiu com código {codigo}"] if codigo else [])
    return problemas or multidao.sincronizar(jogo)


def testes(jogo: str) -> tuple[str, list[str], str]:
    codigo, texto = rodar_godot(
        ["--headless", "--path", projeto(jogo), "--fixed-fps", 60, "res://testes/rodar.tscn"],
        SAIDA / jogo / "testes.log", 900, usuario=SAIDA / jogo / "usuario")
    falhas = [l for l in texto.splitlines() if l.startswith("FALHOU")] + erros_de(texto)
    resumo = next((l for l in texto.splitlines() if l.startswith("TESTES")), "não terminou")
    if codigo and not falhas:
        falhas = [f"testes saíram com código {codigo}: {resumo}"]
    return "testes", falhas, resumo


def robo(jogo: str, roteiro: str, tela: str) -> tuple[str, list[str], str]:
    nome = f"robô {roteiro} ({tela})"
    pasta = SAIDA / jogo / "fotos" / tela / roteiro
    shutil.rmtree(pasta, ignore_errors=True)
    pasta.mkdir(parents=True)
    w, h = (TELAS | OUTRAS)[tela]
    codigo, texto = rodar_godot(
        ["--path", projeto(jogo), "--rendering-driver", "opengl3", "--audio-driver", "Dummy", "--resolution", f"{w}x{h}",
         "--fixed-fps", 20, "--", f"--robo={roteiro}", f"--saida={pasta}"],
        pasta / "robo.log", 600, tela=True, usuario=pasta / "usuario")
    shutil.rmtree(pasta / "usuario", ignore_errors=True)
    falhas = erros_de(texto)
    if not (pasta / "robo.json").exists():
        return nome, falhas + [f"o robô não terminou (código {codigo})"], ""
    r = json.loads((pasta / "robo.json").read_text(encoding="utf-8"))
    falhas += r["falhas"] + [f"foto vazia: {f.name}" for f in sorted(pasta.glob("*.png")) if vazia(f)]
    pico = {k: int(v) for k, v in r["pico"].items()}
    avisos = [f"AVISO {k} {pico[k]} > {t}" for k, t in TETO.items() if pico[k] > t]
    return nome, falhas, f"{len(r['fotos'])} fotos, {pico['desenhos']} desenhos, {pico['triangulos']} triângulos  {' '.join(avisos)}"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("jogo")
    p.add_argument("--so", choices=["testes", "robo"])
    p.add_argument("--roteiros", default="", help="nomes separados por vírgula; só o robô, só estes")
    p.add_argument("--telas", default=",".join(TELAS), help=f"entre {', '.join(TELAS | OUTRAS)}")
    p.add_argument("--de-cada-vez", type=int, default=4, metavar="N", help="quantas Godots ao mesmo tempo (menos, se a máquina é dividida)")
    a = p.parse_args()
    telas = a.telas.split(",")
    if estranhas := set(telas) - set(TELAS | OUTRAS):
        p.error(f"tela não existe: {', '.join(sorted(estranhas))}")
    raiz = projeto(a.jogo)
    problemas = importar(a.jogo)
    if problemas:
        print("IMPORTAÇÃO FALHOU", *problemas, sep="\n  ")
        return 1
    ruim = False
    with ThreadPoolExecutor(a.de_cada_vez) as fila:
        tarefas = [] if a.so == "robo" or a.roteiros else [fila.submit(testes, a.jogo)]
        if a.so != "testes":
            roteiros = sorted(r.stem for r in (raiz / "testes/roteiros").glob("*.json"))
            if a.roteiros:
                pedidos = a.roteiros.split(",")
                if faltam := set(pedidos) - set(roteiros):
                    p.error(f"roteiro não existe: {', '.join(sorted(faltam))}")
                roteiros = pedidos
            tarefas += [fila.submit(robo, a.jogo, r, t) for r in roteiros for t in telas]
        for t in tarefas:
            nome, falhas, resumo = t.result()
            ruim |= bool(falhas)
            print(f"{'FALHOU' if falhas else 'ok    '} {nome}: {resumo}")
            for f in falhas:
                print(f"    {f}")
    print(f"Fotos e registros: {SAIDA / a.jogo}")
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main())
