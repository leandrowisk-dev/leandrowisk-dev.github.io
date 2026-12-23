"""Caminhos e utilidades usados pelas ferramentas do Estúdio de Jogos."""

from __future__ import annotations

import os
import pathlib
import re
import signal
import subprocess
import time

from setup import instalar

ESTUDIO = pathlib.Path(__file__).resolve().parent
RAIZ = ESTUDIO.parent
JOGOS = RAIZ / "jogos"
PERSONAGENS = RAIZ / "personagens"
BASE = ESTUDIO / "base"
SAIDA = ESTUDIO / "saida"      # fotos, relatórios e exportações (fora do git)
SALA = "sala-de-teste"         # nome reservado: é o próprio projeto-base


def projeto(slug: str) -> pathlib.Path:
    p = BASE if slug == SALA else JOGOS / slug / "projeto"
    if not (p / "project.godot").exists():
        raise SystemExit(f"jogo não existe: {slug} (procurei em {p})")
    return p


def rodar_godot(args: list, log: pathlib.Path, limite: int = 180, tela: bool = False,
                usuario: pathlib.Path | None = None) -> tuple[int, str]:
    """Roda a Godot com tempo limite. `tela=True` desenha de verdade, num monitor virtual.
    `usuario` isola progresso salvo e cache: sem isso, rodadas em paralelo estragam o arquivo uma da outra."""
    cmd = [str(instalar()), *map(str, args)]
    if tela:
        cmd = ["xvfb-run", "-a", "-s", "-screen 0 1920x1920x24", *cmd]
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "w", encoding="utf-8") as saida:
        # grupo próprio: no tempo limite cai a Godot junto com o monitor virtual, e nada mais
        p = subprocess.Popen(cmd, stdout=saida, stderr=subprocess.STDOUT, start_new_session=True,
                             env={**os.environ, **({"XDG_DATA_HOME": str(usuario)} if usuario else {})})
        try:
            codigo = p.wait(limite)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGTERM)
            time.sleep(1)
            if p.poll() is None:
                os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            codigo = 124
    texto = re.sub(r"\x1b\[[0-9;]*m", "", log.read_text(encoding="utf-8", errors="replace"))
    return codigo, texto


def erros_de(texto: str) -> list[str]:
    """Linhas de erro da Godot (com o lugar do código), sem repetir."""
    linhas, achados = texto.splitlines(), []
    for i, linha in enumerate(linhas):
        if re.match(r"\s*(SCRIPT ERROR|USER ERROR|ERROR|Parse Error)\b", linha):
            onde = linhas[i + 1].strip() if i + 1 < len(linhas) and linhas[i + 1].strip().startswith("at:") else ""
            erro = f"{linha.strip()} {onde}".strip()
            if erro not in achados:
                achados.append(erro)
    return achados
