"""
Registra em que pé está cada setor de um jogo (lido pelo painel).

Uso (pelo Diretor, ao acionar e ao receber cada setor):
    python3 estudio-jogos/status.py <jogo> <setor> <estado> ["nota curta"]

setor:  diretor | designer | combate | fases | programador | arte | interface | som | testador | aprovacao
estado: pendente | em_andamento | concluido | correcao | aprovado
"""

from __future__ import annotations

import json
import sys
from datetime import datetime

from comum import JOGOS

SETORES = ["diretor", "designer", "combate", "fases", "programador", "arte", "interface", "som", "testador", "aprovacao"]
ESTADOS = ["pendente", "em_andamento", "concluido", "correcao", "aprovado"]


def atualizar(slug: str, setor: str, estado: str, nota: str = "") -> dict:
    if setor not in SETORES:
        raise SystemExit(f"setor inválido: {setor} (use {', '.join(SETORES)})")
    if estado not in ESTADOS:
        raise SystemExit(f"estado inválido: {estado} (use {', '.join(ESTADOS)})")
    pasta = JOGOS / slug
    if not pasta.is_dir():
        raise SystemExit(f"jogo não existe: {pasta}")
    arq = pasta / "status.json"
    dados = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {"etapas": {}}
    agora = datetime.now().astimezone().isoformat(timespec="seconds")
    etapa = dados["etapas"].setdefault(setor, {})
    if estado == "em_andamento" or "inicio" not in etapa:
        etapa["inicio"] = agora
    if estado in ("concluido", "aprovado"):
        etapa["fim"] = agora
    else:
        etapa.pop("fim", None)
    etapa["estado"] = estado
    if nota:
        etapa["nota"] = nota
    else:
        etapa.pop("nota", None)  # a nota da etapa anterior não vale para a nova
    dados["atualizado"] = agora
    arq.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return dados


if __name__ == "__main__":
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    atualizar(sys.argv[1], sys.argv[2], sys.argv[3], " ".join(sys.argv[4:]))
    print(f"[status] {sys.argv[1]}: {sys.argv[2]} → {sys.argv[3]}")
