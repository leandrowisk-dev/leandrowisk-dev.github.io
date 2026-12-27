"""
Prepara quem aparece em multidão: cada tipo de gente vira um desenho só, seja quantos forem.

Uso:
    python3 estudio-jogos/multidao.py <jogo>              # refaz o que mudou
    python3 estudio-jogos/multidao.py <jogo> --tudo       # refaz todos

Quem entra diz-se em `projeto/dados/elenco.json`, em `opcoes.multidao` do personagem:
    {"triangulos": 1500}                       a malha leve é reduzida sozinha
    {"a_mao": "<commit>"}                      usa a malha feita à mão, `personagens/<slug>/<slug>_horda.glb` desse commit
    "so": true                                 só aparece em multidão: o modelo leve não vai na página
    "sem": ["attack"]                          ações que quem luta em multidão nunca faz: não são gravadas
    "pontos": ["sec_arma"]                     ossos de que o jogo quer saber o lugar (de onde sai a flecha)
    "metal": 0.35                              quanto o metal escurece (0,8 se nada for dito): elmo fosco pede menos
Sai em `projeto/multidao/`, fora do git como `projeto/elenco/`. `testar.py` e `exportar.py` chamam isto sozinhos.
O jogo lê com `arte/assado.gd`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

from comum import ESTUDIO, SAIDA, erros_de, projeto, rodar_godot

ASSAR = ESTUDIO / "multidao/assar.gd"
COZER = ESTUDIO / "multidao/cozer.py"


def _arquivo(raiz: pathlib.Path, res: str) -> pathlib.Path:
    return raiz / res.removeprefix("res://")


def sincronizar(jogo: str, tudo: bool = False) -> list[str]:
    """Refaz quem mudou. Os modelos leves já têm de estar importados. Devolve os erros."""
    raiz, bruto = projeto(jogo), SAIDA / jogo / "multidao"
    elenco = json.loads((raiz / "dados/elenco.json").read_text(encoding="utf-8")) if (raiz / "dados/elenco.json").exists() else {}
    receita = hashlib.sha1(ASSAR.read_bytes() + COZER.read_bytes()).hexdigest()
    quem = {s: f["opcoes"]["multidao"] for s, f in elenco.items() if "multidao" in f.get("opcoes", {})}
    pasta = raiz / "multidao"
    marcas, faltam = {}, []
    for slug, m in quem.items():
        leve = _arquivo(raiz, elenco[slug]["cena"]).with_suffix(".origem").read_text()
        marcas[slug] = hashlib.sha1((receita + leve + json.dumps(m, sort_keys=True)).encode()).hexdigest()
        selo = pasta / f"{slug}.origem"
        if tudo or not (pasta / f"{slug}.json").exists() or not selo.exists() or selo.read_text() != marcas[slug]:
            faltam.append(slug)
    for selo in pasta.glob("*.origem"):
        if selo.stem not in quem:
            for fim in (".origem", ".json", ".res", "_ossos.res", "_cor.res"):
                (pasta / f"{selo.stem}{fim}").unlink(missing_ok=True)
    if not faltam:
        return []
    try:
        sys.path.insert(0, str(COZER.parent))
        import cozer
    except ModuleNotFoundError as e:
        return [f"multidão: falta o módulo {e.name} (python3 -m pip install numpy pillow scipy)"]
    from importar_personagem import Fonte, fixar

    bruto.mkdir(parents=True, exist_ok=True)

    def godot(nome: str, gente: list[str], *mais: str) -> list[str]:
        lista = ",".join(f"{s}:{quem[s].get('triangulos', 1500)}" for s in gente)
        codigo, texto = rodar_godot(["--headless", "--path", raiz, "--script", ASSAR, "--", *mais, f"--bruto={bruto}", f"--gente={lista}"],
                                    bruto / f"{nome}.log", 900)
        print(*[f"[multidão] {l[7:]}" for l in texto.splitlines() if l.startswith("ASSADO ")], sep="\n", end="\n" if nome == "assar" else "")
        return erros_de(texto) + ([f"multidão: {nome} saiu com código {codigo}"] if codigo else [])

    reduzir = [s for s in faltam if "a_mao" not in quem[s]]
    for slug in reduzir:
        fora, todos = cozer.escondidos(bruto, slug, _arquivo(raiz, elenco[slug]["cena"]).read_bytes())
        print(f"[multidão] {slug}: {fora} de {todos} triângulos ficam debaixo de outros e saem antes de reduzir")
    if reduzir and (erros := godot("reduzir", reduzir, "--malhas")):
        return erros
    for slug in faltam:
        leve = _arquivo(raiz, elenco[slug]["cena"]).read_bytes()
        pontos, sem = quem[slug].get("pontos", []), quem[slug].get("sem", [])
        if "a_mao" in quem[slug]:
            onde = {**elenco[slug]["opcoes"], "commit": fixar(quem[slug]["a_mao"])["commit"]}
            cozer.a_mao(bruto, slug, leve, Fonte(slug, onde).ler(f"{slug}_horda.glb"), pontos, sem)
        else:
            cozer.cozer(bruto, slug, leve, pontos, sem, quem[slug].get("metal", cozer.METAL))
    if erros := godot("assar", faltam):
        return erros
    for slug in faltam:
        (pasta / f"{slug}.origem").write_text(marcas[slug])
    return []


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("jogo")
    p.add_argument("--tudo", action="store_true")
    a = p.parse_args()
    problemas = sincronizar(a.jogo, a.tudo)
    print(*problemas, sep="\n")
    sys.exit(bool(problemas))
