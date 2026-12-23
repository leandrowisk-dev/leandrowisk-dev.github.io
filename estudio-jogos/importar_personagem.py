"""
Traz personagens do Estúdio de Personagens para um jogo.

Uso:
    python3 estudio-jogos/importar_personagem.py <jogo> <personagem> [mais personagens...]
        [--cheia]            versão cheia (o padrão é a leve, quando existe)
        [--lado 1024]        tamanho máximo das texturas
        [--kits 0,1,6]       níveis de equipamento (só quem tem kits/)
    python3 estudio-jogos/importar_personagem.py <jogo>      # sincroniza o elenco inteiro

A lista fica em projeto/dados/elenco.json, que vai para o git junto com velocidades e
tempo dos golpes, lidos do animacao.md. Os modelos em projeto/elenco/ são cópias: ficam
fora do git e são refeitos daqui sempre que o personagem mudar.
O jogo `sala-de-teste` é o projeto-base do estúdio.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import pathlib
import re
import struct
from concurrent.futures import ThreadPoolExecutor

from comum import PERSONAGENS, projeto

VERSAO_RECEITA = "2"  # mude quando a preparação do .glb mudar, para refazer as cópias
ENCAIXES = ["cabeca", "peito", "bracos", "pernas", "pes", "arma"]
# Opções que o padrão da Godot erra para os nossos modelos: sem isto o pano que tem escala
# e posição gravadas fica torto ao trocar de ação.
IMPORT = """[remap]

importer="scene"
importer_version=1
type="PackedScene"

[params]

animation/import=true
animation/fps=30
animation/trimming=false
animation/remove_immutable_tracks=false
meshes/generate_lods=true
gltf/embedded_image_handling=2
"""


def _num(t: str) -> float:
    return float(t.replace(",", "."))


def ler_animacao(md: str) -> dict:
    """Velocidade dos ciclos e segundo do golpe, da tabela de ações do animacao.md."""
    dados: dict = {"impactos": {}}
    for linha in md.splitlines():
        m = re.match(r"\|\s*`([\w-]+)`\s*\|", linha)
        if not m:
            continue
        acao = m.group(1)
        v = re.search(r"\*\*(\d+[.,]\d+) m/s\*\*", linha)
        if v and acao in ("walk-loop", "run-loop"):
            dados.setdefault("andar_ms" if acao == "walk-loop" else "correr_ms", _num(v.group(1)))
        i = re.search(r"\*\*(?:acerto|impacto|liberação)[^*]*?=\s*(\d+[.,]\d+) s\*\*", linha)
        if i:
            dados["impactos"].setdefault(acao, _num(i.group(1)))
    return dados


def encolher(glb: bytes, lado: int) -> bytes:
    """O mesmo .glb com as texturas limitadas a `lado` pixels."""
    from PIL import Image

    tam = struct.unpack_from("<I", glb, 12)[0]
    gltf, bruto = json.loads(glb[20:20 + tam]), glb[28 + tam:]
    troca = {}
    for im in gltf.get("images", []):
        v = gltf["bufferViews"][im["bufferView"]]
        ini = v.get("byteOffset", 0)
        with Image.open(io.BytesIO(bruto[ini:ini + v["byteLength"]])) as foto:
            if max(foto.size) <= lado:
                continue
            formato = foto.format
            foto.thumbnail((lado, lado), Image.LANCZOS)
            novo = io.BytesIO()
            foto.save(novo, formato, **({"quality": 92} if formato == "JPEG" else {}))
            troca[im["bufferView"]] = novo.getvalue()
    if not troca:
        return glb
    partes, pos = [], 0
    for i, v in enumerate(gltf["bufferViews"]):
        ini = v.get("byteOffset", 0)
        bloco = troca.get(i, bruto[ini:ini + v["byteLength"]])
        v["byteOffset"], v["byteLength"] = pos, len(bloco)
        bloco += b"\0" * (-len(bloco) % 4)
        partes.append(bloco)
        pos += len(bloco)
    gltf["buffers"][0]["byteLength"] = pos
    cab = json.dumps(gltf, separators=(",", ":")).encode()
    cab += b" " * (-len(cab) % 4)
    return (struct.pack("<4sII", b"glTF", 2, 28 + len(cab) + pos) + struct.pack("<I4s", len(cab), b"JSON")
            + cab + struct.pack("<I4s", pos, b"BIN\0") + b"".join(partes))


def _copiar(tarefa: tuple[pathlib.Path, pathlib.Path, int]) -> bool:
    origem, destino, lado = tarefa
    dados = origem.read_bytes()
    marca = hashlib.sha1(dados + f"{lado}|{VERSAO_RECEITA}|{IMPORT}".encode()).hexdigest()
    selo = destino.with_suffix(".origem")
    if destino.exists() and selo.exists() and selo.read_text() == marca:
        return False
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(encolher(dados, lado))
    destino.with_suffix(".glb.import").write_text(IMPORT, encoding="utf-8")
    selo.write_text(marca)
    return True


def preparar(slug: str, opcoes: dict) -> tuple[dict, list]:
    pasta = PERSONAGENS / slug
    if not pasta.is_dir():
        raise SystemExit(f"personagem não existe: {slug}")
    leve, cheia = pasta / f"{slug}_leve.glb", pasta / f"{slug}.glb"
    niveis = opcoes.get("niveis_kit", [])
    corpo_kit = pasta / "kits/glb/corpo.glb"
    origem = (corpo_kit if niveis and corpo_kit.exists()
              else leve if leve.exists() and not opcoes.get("cheia") else cheia)
    if not origem.exists():
        raise SystemExit(f"{slug} ainda não tem modelo 3D ({cheia.name}): espere o Estúdio de Personagens entregar")
    if not (pasta / "animacao.md").exists():
        raise SystemExit(f"{slug} ainda não tem animações (animacao.md): espere o Estúdio de Personagens entregar")
    lado = opcoes.get("lado", 1024)
    desenho = json.loads((pasta / "design.json").read_text(encoding="utf-8")) if (pasta / "design.json").exists() else {}
    ficha = {"nome": desenho.get("nome_exibicao", slug), "cena": f"res://elenco/{slug}/{origem.name}",
             **ler_animacao((pasta / "animacao.md").read_text(encoding="utf-8")), "opcoes": opcoes}
    tarefas = [(origem, pathlib.Path(slug) / origem.name, lado)]
    if niveis:
        if origem != corpo_kit:
            raise SystemExit(f"{slug} não tem kits de equipamento")
        ficha["kits"] = {}
        for encaixe in ENCAIXES:
            pecas = ficha["kits"][encaixe] = {}
            for n in niveis:
                peca = pasta / f"kits/glb/{encaixe}_t{n}.glb"
                if peca.exists():
                    pecas[str(n)] = f"res://elenco/{slug}/{peca.name}"
                    tarefas.append((peca, pathlib.Path(slug) / peca.name, lado))
    faltou = [r for r, k in [("velocidade de andar", "andar_ms"), ("velocidade de correr", "correr_ms")] if k not in ficha]
    faltou += [] if "attack" in ficha["impactos"] else ["tempo do golpe"]
    for f in faltou:
        print(f"[elenco] AVISO {slug}: não achei {f} no animacao.md; preencha em dados/elenco.json")
    return ficha, tarefas


def sincronizar(jogo: str, novos: dict[str, dict] | None = None) -> int:
    raiz = projeto(jogo)
    arq = raiz / "dados/elenco.json"
    elenco = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}
    pedidos = {**{s: f["opcoes"] for s, f in elenco.items()}, **(novos or {})}
    tarefas = []
    for slug, opcoes in pedidos.items():
        ficha, t = preparar(slug, opcoes)
        # o que foi ajustado à mão no jogo vale; o personagem só completa o que falta
        antiga = {} if slug in (novos or {}) else elenco.get(slug, {})
        ficha["impactos"] = {**ficha["impactos"], **antiga.get("impactos", {})}
        for k in ("andar_ms", "correr_ms"):
            if k in antiga:
                ficha[k] = antiga[k]
        elenco[slug] = ficha
        tarefas += [(o, raiz / "elenco" / d, lado) for o, d, lado in t]
    with ThreadPoolExecutor(4) as fila:
        mudou = sum(fila.map(_copiar, tarefas))
    usados = {d.with_suffix("") for _, d, _ in tarefas}
    for selo in (raiz / "elenco").glob("*/*.origem"):
        if selo.with_suffix("") not in usados:
            for sobra in (selo, selo.with_suffix(".glb"), selo.with_suffix(".glb.import")):
                sobra.unlink(missing_ok=True)
            mudou += 1
    texto = json.dumps(elenco, ensure_ascii=False, indent=2) + "\n"
    if not arq.exists() or arq.read_text(encoding="utf-8") != texto:
        arq.write_text(texto, encoding="utf-8")
    print(f"[elenco] {jogo}: {len(elenco)} personagens, {len(tarefas)} modelos, {mudou} atualizados")
    return mudou


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("jogo")
    p.add_argument("personagens", nargs="*")
    p.add_argument("--cheia", action="store_true")
    p.add_argument("--lado", type=int, default=1024)
    p.add_argument("--kits", default="")
    a = p.parse_args()
    op: dict = {"lado": a.lado}
    if a.cheia:
        op["cheia"] = True
    if a.kits:
        op["niveis_kit"] = sorted({0, *map(int, a.kits.split(","))})
    sincronizar(a.jogo, {s: op for s in a.personagens})
