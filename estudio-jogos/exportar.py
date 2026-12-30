"""
Gera a versão web de um jogo, para jogar no navegador do celular ou do computador.

Uso:
    python3 estudio-jogos/exportar.py <jogo>        # gera e confere num Chromium

Sai em estudio-jogos/saida/<jogo>/web/. A Godot gera .wasm e .pck, que o host de páginas do
Claude não serve; aqui eles viram pedaços de .json comprimidos, remontados pela página.
"""

from __future__ import annotations

import gzip
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

from comum import ESTUDIO, SAIDA, erros_de, projeto, rodar_godot
from setup import instalar_basisu
from testar import importar

PEDACO = 6_500_000  # bytes por parte, antes de virar texto; múltiplo de 13
APERTADAS = SAIDA / "apertadas"
SINAIS = [chr(c) for c in range(35, 127) if c != 92]  # os 91 que um .json guarda sem escapar
PARES = [a + b for a in SINAIS for b in SINAIS][:8192]


def em_texto(dados: bytes) -> str:
    """13 bits em cada 2 letras: engorda 23%, contra 33% do base64. `web/index.html` desfaz."""
    dados += bytes(-len(dados) % 13)
    saida = []
    for i in range(0, len(dados), 13):
        n = int.from_bytes(dados[i:i + 13], "big")
        saida += [PARES[n >> d & 8191] for d in range(91, -1, -13)]
    return "".join(saida)


def exportar(jogo: str) -> pathlib.Path:
    raiz, saida = projeto(jogo), SAIDA / jogo
    problemas = importar(jogo)
    bruto, web = saida / "web-bruto", saida / "web"
    for p in (bruto, web):
        shutil.rmtree(p, ignore_errors=True)
        p.mkdir(parents=True)
    if not problemas:
        if (raiz / "addons/pagina_leve").exists():
            os.environ["BASISU"] = str(instalar_basisu())
            os.environ["APERTADAS"] = str(APERTADAS)  # fica de uma exportação para a outra: a primeira leva minutos, as seguintes nada
            APERTADAS.mkdir(parents=True, exist_ok=True)
        codigo, texto = rodar_godot(["--headless", "--path", raiz, "--export-release", "Web", bruto / "index.html"],
                                    saida / "exportar.log", 1500)
        problemas = erros_de(texto) + ([f"exportação saiu com código {codigo}"] if codigo else [])
    if problemas:
        raise SystemExit("EXPORTAÇÃO FALHOU\n  " + "\n  ".join(problemas))

    partes = {}
    for nome in ("index.wasm", "index.pck"):
        dados = gzip.compress((bruto / nome).read_bytes(), 6, mtime=0)
        partes[nome] = []
        for i in range(0, len(dados), PEDACO):
            arq = f"{nome.split('.')[-1]}-{i // PEDACO:02d}.json"
            (web / arq).write_text(json.dumps({"n": len(dados[i:i + PEDACO]), "d": em_texto(dados[i:i + PEDACO])}))
            partes[nome].append(arq)
    for js in bruto.glob("*.js"):
        shutil.copyfile(js, web / js.name)
    shutil.copyfile(ESTUDIO / "web/sem-formato.js", web / "sem-formato.js")
    original = (bruto / "index.html").read_text(encoding="utf-8")
    config = re.search(r"GODOT_CONFIG\s*=\s*(\{.*?\});", original, re.S).group(1)
    titulo = re.search(r'config/name="(.*?)"', (raiz / "project.godot").read_text(encoding="utf-8")).group(1)
    pagina = (ESTUDIO / "web/index.html").read_text(encoding="utf-8")
    pagina = (pagina.replace("__TITULO__", titulo.replace("&", "&amp;").replace("<", "&lt;"))
              .replace("__PARTES__", json.dumps(partes)).replace("__CONFIG__", config))
    (web / "index.html").write_text(pagina, encoding="utf-8")
    mb = sum(f.stat().st_size for f in web.iterdir()) / 1e6
    pck = (bruto / "index.pck").stat().st_size / 1e6
    print(f"[web] {jogo}: página com {mb:.1f} MB (dados do jogo: {pck:.1f} MB)" + ("  AVISO: acima de 60 MB demora no celular" if mb > 60 else ""))
    return web


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    pasta = exportar(sys.argv[1])
    foto = SAIDA / sys.argv[1] / "web.png"
    r = subprocess.run(["node", ESTUDIO / "web/conferir.js", pasta, foto], timeout=110)
    print(f"[web] {'ok' if r.returncode == 0 else 'FALHOU'}; foto em {foto}")
    sys.exit(r.returncode)
