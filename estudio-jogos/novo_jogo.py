"""
Abre um jogo novo a partir do projeto-base.

Uso:
    python3 estudio-jogos/novo_jogo.py <slug> "Nome do jogo" [--em-pe]

Cria jogos/<slug>/ com projeto/ (Godot) e status.json. A sala de teste vai junto em
projeto/cenas/sala_de_teste.*; a cena principal do jogo é escrita pelo Programador.
"""

from __future__ import annotations

import argparse
import re
import shutil

from comum import BASE, JOGOS, SALA
from status import atualizar


def criar(slug: str, nome: str, em_pe: bool = False) -> None:
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug) or slug == SALA:
        raise SystemExit("slug: minúsculas sem acento, com hífen (ex.: cerco-de-vilar)")
    if '"' in nome or "\\" in nome:
        raise SystemExit('o nome não pode ter aspas nem barra invertida')
    pasta = JOGOS / slug
    if pasta.exists():
        raise SystemExit(f"já existe: {pasta}")
    shutil.copytree(BASE, pasta / "projeto",
                    ignore=shutil.ignore_patterns(".godot", "elenco", "*.import", "*.uid", "elenco.json"))
    raiz = pasta / "projeto"
    (raiz / "dados/elenco.json").write_text("{}\n", encoding="utf-8")
    cfg = raiz / "project.godot"
    texto = cfg.read_text(encoding="utf-8").replace('config/name="Sala de teste"', f'config/name="{nome}"')
    if em_pe:
        for a, b in (("viewport_width=1280", "viewport_width=720"), ("viewport_height=720", "viewport_height=1280"),
                     ("handheld/orientation=4", "handheld/orientation=1")):
            texto = texto.replace(a, b)
    cfg.write_text(texto, encoding="utf-8")
    atualizar(slug, "diretor", "em_andamento", "Jogo aberto")
    print(f"[jogos] {pasta} criado. Próximo: pedido.md e importar_personagem.py {slug} <personagens>")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("slug")
    p.add_argument("nome")
    p.add_argument("--em-pe", action="store_true", help="jogo para celular em pé")
    a = p.parse_args()
    criar(a.slug, a.nome, a.em_pe)
