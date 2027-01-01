"""
Gera a pasta que o servidor serve para o APK se atualizar sozinho.

Uso:
    python3 estudio-jogos/atualizacao.py <jogo> --chave-da-atualizacao <ficheiro> --saida <pasta>
    python3 estudio-jogos/atualizacao.py --nova-chave-da-atualizacao <ficheiro>     # só na primeira vez de cada jogo

Na pasta ficam `versao.json`, `versao.json.assinatura` e `<jogo>-<versão>.pck`. Copie o pacote primeiro e `versao.json` no fim.

A chave é privada: NUNCA entra no git (esta ferramenta recusa-a lá dentro) nem no servidor. O APK leva só a metade pública
(`apk.py --endereco ... --chave-da-atualizacao ...`). Perdida a chave, quem já instalou precisa de um APK novo para voltar a atualizar.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import pathlib
import re
import subprocess

from comum import SAIDA, erros_de, projeto, rodar_godot
from setup import VERSAO, instalar_basisu
from testar import importar

AJUSTES = "atualizacao.json"  # dentro do APK, e só do APK


def _openssl(*args, entrada: bytes | None = None) -> bytes:
    p = subprocess.run(["openssl", *map(str, args)], input=entrada, capture_output=True)
    if p.returncode:
        raise SystemExit(f"openssl {args[0]} falhou: a chave da atualização não serve")  # sem o texto dele: podia citar a chave
    return p.stdout


def _fora_do_git(chave: pathlib.Path) -> None:
    pasta = chave.resolve().parent
    if subprocess.run(["git", "-C", pasta, "rev-parse", "--is-inside-work-tree"], capture_output=True, text=True).stdout.strip() == "true":
        raise SystemExit(f"{chave} está dentro de um repositório git: guarde a chave noutro lugar")


def nova_chave(chave: pathlib.Path) -> None:
    chave.parent.mkdir(parents=True, exist_ok=True)
    _fora_do_git(chave)
    if chave.exists():
        raise SystemExit(f"já existe uma chave em {chave}: não se troca")
    dados = _openssl("genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:3072")
    with open(os.open(chave, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as f:
        f.write(dados)


def publica(chave: pathlib.Path) -> str:
    """A metade pública, venha a privada ou já a pública."""
    if b"PUBLIC KEY" in chave.read_bytes():
        return _openssl("pkey", "-pubin", "-in", chave, "-pubout").decode()
    _fora_do_git(chave)
    return _openssl("pkey", "-in", chave, "-pubout").decode()


def versao_de_agora() -> int:
    """A mesma conta para o APK e para o pacote: ano, mês, dia e hora. Sobe sempre e cabe no número de versão do Android."""
    return int(f"{datetime.datetime.now(datetime.timezone.utc):%y%m%d%H}")


def motor(jogo: str) -> str:
    """O que um pacote não consegue trocar: a Godot, o `project.godot` e o arranque. Se muda, é preciso APK novo."""
    raiz, soma = projeto(jogo), hashlib.sha256()
    for nome in ["project.godot", "nucleo/arranque.gd"]:
        for linha in (raiz / nome).read_text(encoding="utf-8").splitlines():
            if linha.strip() and not re.match(r"\s*[;#]", linha):
                soma.update(linha.rstrip().encode() + b"\n")
    return f"{VERSAO}-{soma.hexdigest()[:8]}"


def preparar(jogo: str) -> pathlib.Path:
    """Importa e deixa pronto o que a exportação usa. O APK e o pacote passam pelo mesmo."""
    raiz = projeto(jogo)
    (raiz / AJUSTES).unlink(missing_ok=True)
    if (problemas := importar(jogo)):
        raise SystemExit("IMPORTAÇÃO FALHOU\n  " + "\n  ".join(problemas))
    if (raiz / "addons/pagina_leve").exists():
        os.environ["BASISU"] = str(instalar_basisu())
        os.environ["APERTADAS"] = str(SAIDA / "apertadas")
        (SAIDA / "apertadas").mkdir(parents=True, exist_ok=True)
    return raiz


def gerar(jogo: str, chave: pathlib.Path, saida: pathlib.Path, versao: int | None = None) -> dict:
    publica(chave)  # antes do trabalho demorado: a chave serve e está fora do git
    if b"PUBLIC KEY" in chave.read_bytes():
        raise SystemExit("para assinar é precisa a chave privada")
    raiz, ficha = preparar(jogo), saida / "versao.json"
    saida.mkdir(parents=True, exist_ok=True)
    la = json.loads(ficha.read_text())["versao"] if ficha.exists() else 0
    versao = versao or max(versao_de_agora(), la + 1)
    pacote = saida / f"{jogo}-{versao}.pck"
    codigo, texto = rodar_godot(["--headless", "--path", raiz, "--export-pack", "Android", pacote.resolve()], SAIDA / jogo / "atualizacao.log", 1500)
    problemas = erros_de(texto) + ([f"exportação saiu com código {codigo}"] if codigo or not pacote.exists() else [])
    if problemas:
        pacote.unlink(missing_ok=True)
        raise SystemExit("PACOTE FALHOU\n  " + "\n  ".join(problemas))
    with open(pacote, "rb") as f:
        sha = hashlib.file_digest(f, "sha256").hexdigest()
    d = {"jogo": jogo, "versao": versao, "motor": motor(jogo), "pacote": pacote.name, "tamanho": pacote.stat().st_size, "sha256": sha}
    assinar(ficha, d, chave)
    for velho in saida.glob(f"{jogo}-*.pck"):
        if velho != pacote and re.fullmatch(rf"{re.escape(jogo)}-\d+\.pck", velho.name):
            velho.unlink()
    return d


def assinar(ficha: pathlib.Path, d: dict, chave: pathlib.Path) -> None:
    dados = json.dumps(d, indent=1).encode("ascii")
    ficha.with_name(ficha.name + ".assinatura").write_bytes(_openssl("dgst", "-sha256", "-sign", chave, entrada=dados))
    ficha.write_bytes(dados)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", nargs="?")
    a.add_argument("--chave-da-atualizacao", type=pathlib.Path)
    a.add_argument("--saida", type=pathlib.Path)
    a.add_argument("--nova-chave-da-atualizacao", type=pathlib.Path)
    a.add_argument("--versao", type=int, help="em vez de ano, mês, dia e hora")
    o = a.parse_args()
    if o.nova_chave_da_atualizacao:
        nova_chave(o.nova_chave_da_atualizacao)
        print(f"[atualização] chave nova em {o.nova_chave_da_atualizacao}. Guarde uma cópia fora desta máquina.")
    else:
        if not (o.jogo and o.chave_da_atualizacao and o.saida):
            a.error("faltam o jogo, --chave-da-atualizacao ou --saida")
        d = gerar(o.jogo, o.chave_da_atualizacao, o.saida, o.versao)
        print(f"[atualização] versão {d['versao']}, {d['tamanho'] / 1e6:.1f} MB, motor {d['motor']}, em {o.saida}")
