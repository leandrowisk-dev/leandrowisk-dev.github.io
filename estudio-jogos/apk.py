"""
Gera o APK de um jogo, para instalar no Android.

Uso:
    python3 estudio-jogos/apk.py <jogo> --chave <arquivo.keystore> --senha-em <arquivo.txt>
    python3 estudio-jogos/apk.py <jogo> --nova-chave <pasta>     # só na primeira vez de cada jogo

Sai em estudio-jogos/saida/<jogo>/<jogo>.apk. O jogo precisa de um modelo de exportação "Android" no `export_presets.cfg`.

A chave é o que deixa atualizar por cima sem desinstalar. Perdida, quem já instalou perde o progresso. Ela e a senha
NUNCA entram no git (o repositório é público): ficam com o dono do jogo.

Para o APK se atualizar sozinho (`atualizacao.py`), junte:
    --endereco https://o.servidor/pasta --chave-da-atualizacao <arquivo>    # a privada ou só a pública; dentro vai a pública
Sem endereço o recurso fica desligado e o APK não pede acesso à internet.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import pathlib
import re
import secrets
import subprocess
import urllib.parse
import urllib.request
import zipfile

import atualizacao
from comum import SAIDA, erros_de, rodar_godot
from setup import BASE, PASTA_MODELOS, VENDOR, VERSAO, ArquivoRemoto, instalar

SDK = VENDOR / "android"
FERRAMENTAS = SDK / "build-tools/36.0.0"
GOOGLE = "https://dl.google.com/android/repository/"
MODELOS = ["android_release.apk", "android_debug.apk"]
AJUSTES = pathlib.Path.home() / ".config/godot" / f"editor_settings-{'.'.join(VERSAO.split('.')[:2])}.tres"


def _soltar(url: str, destino: pathlib.Path) -> None:
    """Abre um zip do Google em `destino`, sem a pasta de cima e com as permissões de execução."""
    with urllib.request.urlopen(GOOGLE + url) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    for info in z.infolist():
        dentro = pathlib.PurePosixPath(info.filename).parts[1:]
        if info.is_dir() or not dentro or ".." in dentro:
            continue
        arq = destino.joinpath(*dentro)
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_bytes(z.read(info))
        arq.chmod(info.external_attr >> 16 & 0o777 or 0o644)


def instalar_android() -> None:
    instalar()
    if not (FERRAMENTAS / "apksigner").exists():
        print("[apk] Baixando as ferramentas do Android...", flush=True)
        _soltar("build-tools_r36_linux.zip", FERRAMENTAS)
    if not (SDK / "platform-tools/adb").exists():
        _soltar("platform-tools_r37.0.4-linux.zip", SDK / "platform-tools")
    faltam = [m for m in MODELOS if not (PASTA_MODELOS / m).exists()]
    if faltam:
        print("[apk] Baixando os modelos do Android (~100 MB)...", flush=True)
        with zipfile.ZipFile(io.BufferedReader(ArquivoRemoto(BASE + f"Godot_v{VERSAO}_export_templates.tpz"), 4 << 20)) as z:
            for nome in faltam:
                (PASTA_MODELOS / nome).write_bytes(z.read(f"templates/{nome}"))
    java = pathlib.Path(subprocess.run(["readlink", "-f", "/usr/bin/java"], capture_output=True, text=True).stdout.strip()).parents[1]
    texto = AJUSTES.read_text() if AJUSTES.exists() else '[gd_resource type="EditorSettings" format=3]\n\n[resource]\n'
    for nome, valor in {"export/android/java_sdk_path": java, "export/android/android_sdk_path": SDK}.items():
        texto = re.sub(rf"^{re.escape(nome)} = .*\n", "", texto, flags=re.M).rstrip("\n") + f'\n{nome} = "{valor}"\n'
    AJUSTES.parent.mkdir(parents=True, exist_ok=True)
    AJUSTES.write_text(texto)


def nova_chave(jogo: str, pasta: pathlib.Path) -> tuple[pathlib.Path, pathlib.Path]:
    pasta.mkdir(parents=True, exist_ok=True)
    chave, senha = pasta / f"{jogo}.keystore", pasta / f"{jogo}-senha.txt"
    if chave.exists():
        raise SystemExit(f"já existe uma chave em {chave}: não se troca")
    senha.write_text(secrets.token_urlsafe(18) + "\n")
    senha.chmod(0o600)
    subprocess.run(["keytool", "-genkeypair", "-keystore", chave, "-storetype", "PKCS12", "-alias", "jogo", "-keyalg", "RSA", "-keysize", "4096",
                    "-validity", "18000", "-dname", f"CN={jogo}", "-storepass:file", senha, "-keypass:file", senha], check=True, capture_output=True)
    return chave, senha


def ajustes(jogo: str, versao: int, endereco: str, chave: pathlib.Path | None) -> dict:
    """O que vai dentro do APK para ele saber quem é e onde procurar."""
    d = {"jogo": jogo, "versao": versao, "motor": atualizacao.motor(jogo), "endereco": "", "chave": ""}
    if not endereco:
        return d
    u = urllib.parse.urlsplit(endereco)
    if not u.hostname or u.query or u.fragment or not (u.scheme == "https" or u.scheme == "http" and u.hostname in ("127.0.0.1", "localhost")):
        raise SystemExit("o endereço da atualização tem de ser https://... , sem ? nem #")
    if not chave:
        raise SystemExit("com --endereco é precisa também --chave-da-atualizacao")
    return d | {"endereco": endereco.rstrip("/"), "chave": atualizacao.publica(chave)}


def gerar(jogo: str, chave: pathlib.Path, senha: pathlib.Path, endereco: str = "", chave_da_atualizacao: pathlib.Path | None = None) -> pathlib.Path:
    versao, saida = atualizacao.versao_de_agora(), SAIDA / jogo
    dentro = ajustes(jogo, versao, endereco, chave_da_atualizacao)
    raiz = atualizacao.preparar(jogo)
    os.environ |= {"GODOT_ANDROID_KEYSTORE_RELEASE_PATH": str(chave.resolve()), "GODOT_ANDROID_KEYSTORE_RELEASE_USER": "jogo",
                   "GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD": senha.read_text().strip()}
    apk = saida / f"{jogo}.apk"
    apk.unlink(missing_ok=True)
    modelos = raiz / "export_presets.cfg"
    antes = modelos.read_text(encoding="utf-8")
    try:
        v = str(versao)
        t = re.sub(r"version/code=\d+", f"version/code={v}", antes)
        t = re.sub(r"permissions/internet=\w+", f"permissions/internet={'true' if endereco else 'false'}", t)
        modelos.write_text(re.sub(r'version/name="[^"]*"', f'version/name="20{v[:2]}.{v[2:4]}.{v[4:6]}"', t), encoding="utf-8")
        (raiz / atualizacao.AJUSTES).write_text(json.dumps(dentro), encoding="utf-8")
        codigo, texto = rodar_godot(["--headless", "--path", raiz, "--export-release", "Android", apk], saida / "apk.log", 1500)
    finally:
        modelos.write_text(antes, encoding="utf-8")
        (raiz / atualizacao.AJUSTES).unlink(missing_ok=True)
    problemas = erros_de(texto) + ([f"exportação saiu com código {codigo}"] if codigo or not apk.exists() else [])
    if problemas:
        raise SystemExit("APK FALHOU\n  " + "\n  ".join(problemas))
    return apk


def conferir(apk: pathlib.Path, com_internet: bool) -> None:
    subprocess.run([FERRAMENTAS / "apksigner", "verify", "--min-sdk-version", "24", apk], check=True)
    subprocess.run([FERRAMENTAS / "zipalign", "-c", "-P", "16", "4", apk], check=True, stdout=subprocess.DEVNULL)
    ficha = subprocess.run([FERRAMENTAS / "aapt2", "dump", "badging", apk], check=True, capture_output=True, text=True).stdout
    for linha in ficha.splitlines():
        if re.match(r"package|minSdk|sdkVersion|targetSdk|application-label:|native-code|uses-permission", linha):
            print("  " + linha)
    if ("android.permission.INTERNET" in ficha) != com_internet:
        raise SystemExit(f"APK FALHOU\n  devia {'' if com_internet else 'não '}pedir acesso à internet")
    print(f"[apk] {apk} ({apk.stat().st_size / 1e6:.1f} MB), assinado e alinhado")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo")
    a.add_argument("--chave", type=pathlib.Path)
    a.add_argument("--senha-em", type=pathlib.Path)
    a.add_argument("--nova-chave", type=pathlib.Path)
    a.add_argument("--endereco", default="", help="pasta https de onde o APK se atualiza; sem isto, não se atualiza")
    a.add_argument("--chave-da-atualizacao", type=pathlib.Path)
    o = a.parse_args()
    instalar_android()
    if o.nova_chave:
        o.chave, o.senha_em = nova_chave(o.jogo, o.nova_chave)
    if not (o.chave and o.senha_em):
        a.error("falta a chave: --chave e --senha-em, ou --nova-chave na primeira vez")
    conferir(gerar(o.jogo, o.chave, o.senha_em, o.endereco, o.chave_da_atualizacao), bool(o.endereco))
