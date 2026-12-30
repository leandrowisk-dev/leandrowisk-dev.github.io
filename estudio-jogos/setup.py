"""
Prepara a Godot na nuvem (idempotente, sem precisar de PC).

Uso:
    python3 estudio-jogos/setup.py        # editor + modelos de exportação web

O pacote oficial de modelos de exportação tem 1,3 GB. Como ele é um zip e o
servidor aceita pedidos parciais, só os arquivos da web são baixados.
Tudo fica em estudio-jogos/vendor/ (fora do git).
"""

from __future__ import annotations

import io
import os
import pathlib
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request
import zipfile

VERSAO = "4.7.2-stable"
BASE = f"https://github.com/godotengine/godot/releases/download/{VERSAO}/"
VENDOR = pathlib.Path(__file__).resolve().parent / "vendor"
GODOT = VENDOR / f"godot-{VERSAO}"
BASISU = VENDOR / "basisu"
BASISU_FONTE = "https://codeload.github.com/BinomialLLC/basis_universal/tar.gz/refs/tags/v1_60"
MODELOS_WEB = ["web_nothreads_release.zip", "web_nothreads_debug.zip"]
PASTA_MODELOS = pathlib.Path.home() / ".local/share/godot/export_templates" / VERSAO.replace("-", ".")


def instalar_basisu() -> pathlib.Path:
    """O compressor de imagens que ficam comprimidas na placa de vídeo. Compila da fonte (Apache 2.0), perto de 2 minutos."""
    if not BASISU.exists():
        print("[jogos] Preparando o compressor de imagens (basisu)...", flush=True)
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            with urllib.request.urlopen(BASISU_FONTE) as r, tarfile.open(fileobj=r, mode="r|gz") as z:
                z.extractall(t / "fonte", filter="data")
            fonte = next((t / "fonte").iterdir())
            subprocess.run(["cmake", "-S", fonte, "-B", t / "obra", "-DCMAKE_BUILD_TYPE=Release", "-DOPENCL=OFF"], check=True, stdout=subprocess.DEVNULL)
            subprocess.run(["cmake", "--build", t / "obra", f"-j{os.cpu_count()}", "--target", "basisu"], check=True, stdout=subprocess.DEVNULL)
            VENDOR.mkdir(parents=True, exist_ok=True)
            shutil.copy2(fonte / "bin/basisu", BASISU)
    return BASISU


class ArquivoRemoto(io.RawIOBase):
    """Arquivo na internet lido por pedaços (HTTP Range), para o zipfile abrir sem baixar tudo."""

    def __init__(self, url: str):
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD")) as r:
            self.url, self.tam, self.pos = r.url, int(r.headers["Content-Length"]), 0

    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos

    def seek(self, desloc, de=0):
        self.pos = desloc + (0 if de == 0 else self.pos if de == 1 else self.tam)
        return self.pos

    def readinto(self, buf):
        if self.pos >= self.tam or not len(buf):
            return 0
        fim = min(self.pos + len(buf), self.tam) - 1
        pedido = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{fim}"})
        with urllib.request.urlopen(pedido) as r:
            if r.status != 206:
                raise OSError("o servidor não aceitou pedido parcial")
            dados = r.read()
        buf[:len(dados)] = dados
        self.pos += len(dados)
        return len(dados)


def instalar() -> pathlib.Path:
    VENDOR.mkdir(parents=True, exist_ok=True)
    if not GODOT.exists():
        print(f"[jogos] Baixando Godot {VERSAO} (~70 MB)...", flush=True)
        with urllib.request.urlopen(BASE + f"Godot_v{VERSAO}_linux.x86_64.zip") as r:
            z = zipfile.ZipFile(io.BytesIO(r.read()))
        parcial = GODOT.with_suffix(".parcial")
        parcial.write_bytes(z.read(f"Godot_v{VERSAO}_linux.x86_64"))
        parcial.chmod(0o755)
        os.replace(parcial, GODOT)
    faltam = [m for m in MODELOS_WEB if not (PASTA_MODELOS / m).exists()]
    if faltam:
        print("[jogos] Baixando modelos de exportação web...", flush=True)
        PASTA_MODELOS.mkdir(parents=True, exist_ok=True)
        remoto = io.BufferedReader(ArquivoRemoto(BASE + f"Godot_v{VERSAO}_export_templates.tpz"), 4 << 20)
        with zipfile.ZipFile(remoto) as z:
            for nome in faltam:
                parcial = PASTA_MODELOS / (nome + ".parcial")
                parcial.write_bytes(z.read(f"templates/{nome}"))
                os.replace(parcial, PASTA_MODELOS / nome)
    return GODOT


if __name__ == "__main__":
    g = instalar()
    v = subprocess.run([g, "--headless", "--version"], capture_output=True, text=True).stdout.strip()
    print(f"[jogos] Godot {v} pronta em {g}")
