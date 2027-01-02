"""
Gera a versão web de um jogo, para jogar no navegador do celular ou do computador.

Uso:
    python3 estudio-jogos/exportar.py <jogo>        # gera e confere num Chromium

Sai em estudio-jogos/saida/<jogo>/web/. A Godot gera .wasm e .pck, que o host de páginas do
Claude não serve; aqui eles viram pedaços de .json comprimidos, remontados pela página.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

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


def soltar(pck: bytes) -> bytes:
    """O mesmo pacote com os recursos e os scripts que a Godot já tinha comprimido, um a um, por comprimir. Comprimidos todos juntos
    pela página pesam um terço menos, e o jogo lê-os sem os abrir. O que não conhece fica como está."""
    marca, versao, *_ = struct.unpack_from("<4sIIII", pck)
    marcas, base, pasta = struct.unpack_from("<IQQ", pck, 20)
    if marca != b"GDPC" or versao not in (3, 4) or marcas & 1:  # 1 = índice cifrado
        return pck
    onde, arquivos = pasta + 4, []
    for _ in range(struct.unpack_from("<I", pck, pasta)[0]):
        n = struct.unpack_from("<I", pck, onde)[0]
        nome = pck[onde + 4:onde + 4 + n]
        ini, tam, md5, marca_dele = struct.unpack_from("<QQ16sI", pck, onde + 4 + n)
        arquivos.append([nome, pck[base + ini:base + ini + tam], md5, marca_dele])
        onde += 4 + n + 36
    blocos = []
    for _, dados, _, m in arquivos:
        if m == 0 and dados[:4] == b"RSCC":  # recurso: blocos do mesmo tamanho, o último mais curto
            modo, cabe, total = struct.unpack_from("<III", dados, 4)
            n = total // cabe + 1
            pos = 16 + 4 * n
            if modo == 2:  # zstd
                for i, t in enumerate(struct.unpack_from(f"<{n}I", dados, 16)):
                    blocos.append(dados[pos:pos + t])
                    pos += t
        elif m == 0 and dados[:4] == b"GDSC" and struct.unpack_from("<I", dados, 8)[0]:
            blocos.append(dados[12:])
    abertos = iter(_abrir_zstd(blocos))
    for a in arquivos:
        dados = a[1]
        if a[3]:
            continue
        if dados[:4] == b"RSCC" and struct.unpack_from("<I", dados, 4)[0] == 2:
            cabe, total = struct.unpack_from("<II", dados, 8)
            novo = b"".join(next(abertos) for _ in range(total // cabe + 1))[:total]
            if len(novo) != total:
                raise SystemExit(f"{a[0]}: não abri o recurso inteiro")
            solto = _zstd_sem_apertar(novo)
            novo = dados[:8] + struct.pack("<III", total + 1, total, len(solto)) + solto
        elif dados[:4] == b"GDSC" and struct.unpack_from("<I", dados, 8)[0]:
            novo = next(abertos)
            if len(novo) != struct.unpack_from("<I", dados, 8)[0]:
                raise SystemExit(f"{a[0]}: não abri o script inteiro")
            novo = dados[:8] + bytes(4) + novo
        else:
            continue
        a[1], a[2] = novo, hashlib.md5(novo).digest()
    corpo, indice = bytearray(), struct.pack("<I", len(arquivos))
    for nome, dados, md5, m in arquivos:
        corpo += bytes(-len(corpo) % 32)
        indice += struct.pack("<I", len(nome)) + nome + struct.pack("<QQ16sI", len(corpo), len(dados), md5, m)
        corpo += dados
    corpo += bytes(-len(corpo) % 32)
    cabeca = bytearray(pck[:base])
    struct.pack_into("<Q", cabeca, 32, base + len(corpo))
    return bytes(cabeca + corpo + indice)


def _zstd_sem_apertar(dados: bytes) -> bytes:
    """Um quadro zstd que só guarda os bytes como são. O recurso continua a dizer-se comprimido: as posições escritas lá dentro
    contam a partir daí, e num arquivo aberto estariam todas erradas."""
    quadro = bytearray(b"\x28\xb5\x2f\xfd\xa0" + struct.pack("<I", len(dados)))
    for i in range(0, max(len(dados), 1), 1 << 17):
        bloco = dados[i:i + (1 << 17)]
        quadro += (len(bloco) << 3 | (i + (1 << 17) >= len(dados))).to_bytes(3, "little") + bloco
    return bytes(quadro)


def _abrir_zstd(blocos: list[bytes]) -> list[bytes]:
    """O Node já cá está e sabe zstd: entra e sai uma fila de blocos, cada um com o tamanho à frente."""
    if not blocos:
        return []
    fila = b"".join(struct.pack("<I", len(b)) + b for b in blocos)
    saiu = subprocess.run(["node", ESTUDIO / "web/abrir_zstd.js"], input=fila, capture_output=True, check=True).stdout
    abertos, pos = [], 0
    while pos < len(saiu):
        n = struct.unpack_from("<I", saiu, pos)[0]
        abertos.append(saiu[pos + 4:pos + 4 + n])
        pos += 4 + n
    return abertos


def apertar(dados: bytes) -> bytes:
    """Brotli no máximo: perto de dois minutos por arquivo. O motor é sempre o mesmo, e da segunda vez já está feito."""
    APERTADAS.mkdir(parents=True, exist_ok=True)
    feito = APERTADAS / f"{hashlib.sha1(dados).hexdigest()}.br"
    if not feito.exists():
        cru, parcial = (feito.with_suffix(f".{os.getpid()}{fim}") for fim in (".cru", ".parcial"))
        cru.write_bytes(dados)
        subprocess.run(["node", ESTUDIO / "web/apertar.js", cru, parcial], check=True)
        cru.unlink()
        os.replace(parcial, feito)
    return feito.read_bytes()


def em_pedacos(bruto: pathlib.Path, web: pathlib.Path) -> dict:
    """O motor, o jogo e quem os abre, em pedaços .json dentro de `web`. Devolve a lista que a página pede (`__PARTES__`)."""
    arquivos = {"index.wasm": (bruto / "index.wasm").read_bytes(), "index.pck": soltar((bruto / "index.pck").read_bytes())}
    with ThreadPoolExecutor(2) as fila:
        apertados = dict(zip(arquivos, fila.map(apertar, arquivos.values())))
    # o pacote do jogo muda a cada exportação: dele não se guarda cópia
    (APERTADAS / f"{hashlib.sha1(arquivos['index.pck']).hexdigest()}.br").unlink(missing_ok=True)
    apertados["brotli"] = gzip.compress((ESTUDIO / "web/brotli.wasm").read_bytes(), 9, mtime=0)
    lista = {}
    for nome, dados in apertados.items():
        partes = []
        for i in range(0, len(dados), PEDACO):
            arq = f"{nome.split('.')[-1]}-{i // PEDACO:02d}.json"
            (web / arq).write_text(json.dumps({"n": len(dados[i:i + PEDACO]), "d": em_texto(dados[i:i + PEDACO])}))
            partes.append(arq)
        lista[nome] = {"tamanho": len(arquivos.get(nome, b"")), "partes": partes}
    return lista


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

    partes = em_pedacos(bruto, web)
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
