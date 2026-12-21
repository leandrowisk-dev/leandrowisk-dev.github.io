"""
Registra em que pé está cada setor de um personagem (lido pelo painel).

Uso (pelo Diretor, ao acionar e ao receber cada setor):
    python3 estudio/status.py <slug> <setor> <estado> ["nota curta"]

setor:  diretor | roteirista | designer | props | modelador | materiais | animador | revisor | aprovacao
estado: pendente | em_andamento | concluido | correcao | aprovado

Grava personagens/<slug>/status.json.
"""

from __future__ import annotations

import json
import pathlib
import sys
from datetime import datetime

RAIZ = pathlib.Path(__file__).resolve().parents[1]
SETORES = ["diretor", "roteirista", "designer", "props", "modelador", "materiais", "animador", "revisor", "aprovacao"]
ESTADOS = ["pendente", "em_andamento", "concluido", "correcao", "aprovado"]


def atualizar(slug: str, setor: str, estado: str, nota: str = "") -> dict:
    if setor not in SETORES:
        raise SystemExit(f"setor inválido: {setor} (use {', '.join(SETORES)})")
    if estado not in ESTADOS:
        raise SystemExit(f"estado inválido: {estado} (use {', '.join(ESTADOS)})")
    pasta = RAIZ / "personagens" / slug
    if not pasta.is_dir():
        raise SystemExit(f"pasta não existe: {pasta}")
    arq = pasta / "status.json"
    dados = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {"etapas": {}}
    agora = datetime.now().astimezone().isoformat(timespec="seconds")
    etapa = dados["etapas"].get(setor, {})
    if estado == "em_andamento" or "inicio" not in etapa:
        etapa["inicio"] = agora
    if estado in ("concluido", "aprovado"):
        etapa["fim"] = agora
    else:
        etapa.pop("fim", None)
    if estado == "correcao":
        dados["rodada"] = dados.get("rodada", 1) + 1
    etapa["estado"] = estado
    if nota:
        etapa["nota"] = nota
    dados["etapas"][setor] = etapa
    dados["atualizado"] = agora
    arq.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return dados


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(2)
    atualizar(sys.argv[1], sys.argv[2], sys.argv[3], " ".join(sys.argv[4:]))
    print(f"[status] {sys.argv[1]}: {sys.argv[2]} → {sys.argv[3]}")
