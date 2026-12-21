"""
Gera o painel do estúdio: uma página que mostra, para cada personagem, em que
setor ele está, o log do Diretor, a paleta, a evolução da modelagem e o modelo
3D giratório.

Uso:
    python3 estudio/painel.py            # gera estudio/painel/dist/

A pasta dist/ (fora do git) tem index.html + dados.json + imagens + .glb e é
publicada como página privada (artifact do Claude) pela sessão. Também pode ser
aberta localmente com `python3 -m http.server -d estudio/painel/dist`.

Não depende do Blender. Usa Pillow, se houver, para reduzir as imagens.
"""

from __future__ import annotations

import base64
import json
import pathlib
import re
import shutil
import struct
from datetime import datetime

RAIZ = pathlib.Path(__file__).resolve().parents[1]
PERSONAGENS = RAIZ / "personagens"
MODELO_HTML = RAIZ / "estudio" / "painel" / "index.html"
DIST = RAIZ / "estudio" / "painel" / "dist"

SETORES = [
    ("diretor", "Diretor", "Briefing"),
    ("roteirista", "Roteirista", "História"),
    ("designer", "Designer", "Visual"),
    ("props", "Props e armas", "Objetos e armas"),
    ("modelador", "Modelador", "Modelo 3D"),
    ("materiais", "Materiais", "Texturas"),
    ("animador", "Animador", "Animações"),
    ("revisor", "Revisor", "Coerência"),
    ("aprovacao", "Aprovação", "Ficha final"),
]

try:
    from PIL import Image
except ImportError:  # sem Pillow: copia as imagens no tamanho original
    Image = None


def _ler(p: pathlib.Path) -> str:
    return p.read_text(encoding="utf-8") if p.exists() else ""


def _secao(md: str, titulo: str) -> str:
    m = re.search(rf"^##\s+{re.escape(titulo)}\s*$(.*?)(?=^##\s|\Z)", md, re.M | re.S)
    return m.group(1).strip() if m else ""


def _limpa_md(t: str) -> str:
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t = re.sub(r"`(.+?)`", r"\1", t)
    t = re.sub(r"\[(.+?)\]\(.+?\)", r"\1", t)
    return re.sub(r"\s+", " ", t).strip()


def _imagem(origem: pathlib.Path, destino: pathlib.Path, lado: int) -> str | None:
    if not origem.exists():
        return None
    destino.parent.mkdir(parents=True, exist_ok=True)
    if Image is None:
        destino = destino.with_suffix(origem.suffix)
        shutil.copyfile(origem, destino)
    else:
        with Image.open(origem) as im:
            im = im.convert("RGB")
            im.thumbnail((lado, lado))
            destino = destino.with_suffix(".jpg")
            im.save(destino, "JPEG", quality=86, optimize=True)
    return destino.relative_to(DIST).as_posix()


def _info_glb(glb: pathlib.Path) -> dict:
    """Lê o cabeçalho JSON do .glb (sem Blender): malhas, triângulos, materiais."""
    dados = glb.read_bytes()
    magic, _versao, _total = struct.unpack_from("<4sII", dados, 0)
    if magic != b"glTF":
        return {}
    tam, tipo = struct.unpack_from("<I4s", dados, 12)
    gltf = json.loads(dados[20:20 + tam])
    tris = 0
    for malha in gltf.get("meshes", []):
        for prim in malha.get("primitives", []):
            if "indices" in prim:
                tris += gltf["accessors"][prim["indices"]]["count"] // 3
    return {
        "ossos": sum(len(sk.get("joints", [])) for sk in gltf.get("skins", [])),
        "malhas": len(gltf.get("meshes", [])),
        "triangulos": tris,
        "materiais": len(gltf.get("materials", [])),
        "kb": round(len(dados) / 1024),
    }


def _estado_inferido(pasta: pathlib.Path, slug: str) -> dict:
    """Quando não há status.json, deduz o andamento pelos arquivos entregues."""
    tem = lambda *n: all((pasta / x).exists() for x in n)  # noqa: E731
    revisao = _ler(pasta / "revisao.md")
    e = {
        "diretor": "concluido" if tem("pedido.md") else "pendente",
        "roteirista": "concluido" if tem("roteiro.md") else "pendente",
        "designer": "concluido" if tem("design.md", "design.json", "prompts-imagem.md") else "pendente",
        "modelador": ("concluido" if tem(f"{slug}.glb", "modelo.md")
                      else "em_andamento" if tem("modelo.py") else "pendente"),
        "props": "concluido" if tem("props.md") else "pendente",
        "materiais": "concluido" if tem("materiais.md") else "pendente",
        "animador": "concluido" if tem("animacao.md") else "pendente",
        "revisor": "pendente",
        "aprovacao": "aprovado" if tem("ficha.md") else "pendente",
    }
    if revisao:
        e["revisor"] = "correcao" if "CORREÇÕES NECESSÁRIAS" in revisao.split("## Rodada")[-1] else "concluido"
    return {k: {"estado": v} for k, v in e.items()}


def _personagem(pasta: pathlib.Path) -> dict:
    slug = pasta.name
    pedido = _ler(pasta / "pedido.md")
    roteiro = _ler(pasta / "roteiro.md")
    revisao = _ler(pasta / "revisao.md")
    design = json.loads(_ler(pasta / "design.json") or "{}")
    status = json.loads(_ler(pasta / "status.json") or "{}")

    nome = design.get("nome_exibicao") or (re.search(r"^#\s+(.+?)(?:\s+—.*)?$", pedido, re.M) or [None, slug])[1]
    conceito = _limpa_md(_secao(roteiro, "Resumo")) or _limpa_md(
        re.sub(r"^-\s*\*\*Conceito:\*\*", "", _secao(pedido, "Briefing").split("\n- ")[0]))

    inferido = _estado_inferido(pasta, slug)
    etapas = []
    for chave, rotulo, entrega in SETORES:
        e = {**inferido.get(chave, {}), **status.get("etapas", {}).get(chave, {})}
        etapas.append({"id": chave, "nome": rotulo, "entrega": entrega, **e})

    paleta = []
    usos = design.get("paleta_uso", {})
    for chave, valor in design.get("paleta", {}).items():
        hexa = valor if isinstance(valor, str) else (valor or {}).get("hex")
        if isinstance(hexa, str) and hexa.startswith("#"):
            paleta.append({"chave": chave, "hex": hexa.upper(), "uso": usos.get(chave, "")})

    destino = DIST / slug
    modelo = None
    glb = pasta / f"{slug}.glb"
    if glb.exists():
        destino.mkdir(parents=True, exist_ok=True)
        # O host de páginas não serve .glb: vai como JSON com o binário em base64.
        (destino / "modelo.json").write_text(
            json.dumps({"formato": "glb-base64", "arquivo": glb.name,
                        "dados": base64.b64encode(glb.read_bytes()).decode()}), encoding="utf-8")
        modelo = {"glb": f"{slug}/modelo.json", **_info_glb(glb)}

    iteracoes = []
    log_it = pasta / ".iteracoes" / "log.jsonl"
    if log_it.exists():
        for linha in log_it.read_text(encoding="utf-8").splitlines():
            if not linha.strip():
                continue
            r = json.loads(linha)
            img = _imagem(pasta / ".iteracoes" / r["arquivo"], destino / "iteracoes" / f"{r['n']:03d}", 360)
            if img:
                iteracoes.append({**r, "img": img})

    veredito = None
    if revisao:
        rodadas = re.findall(r"^## Rodada\s+(\d+)", revisao, re.M)
        ultima = revisao.split("## Rodada")[-1]
        m = re.search(r"\*\*Veredito:\*\*\s*(.+)", ultima)
        bloco = re.search(r"^###\s+Correções\s*$(.*?)(?=^###\s|\Z)", ultima, re.M | re.S)
        correcoes = re.findall(r"^\d+\.\s+\*\*\[?([^\]*]+)\]?\*\*", bloco.group(1) if bloco else "", re.M)
        veredito = {"rodada": int(rodadas[-1]) if rodadas else 1,
                    "texto": _limpa_md(m.group(1)) if m else "",
                    "correcoes_por_setor": {s: correcoes.count(s) for s in set(correcoes)}}

    log = [_limpa_md(l[1:]) for l in _secao(pedido, "Log").splitlines() if l.startswith("-")]

    arquivos = ["pedido.md", "roteiro.md", "design.md", "design.json", "prompts-imagem.md",
                "modelo.py", f"{slug}.glb", *([f"{slug}.fbx", "tpose.png", "rig_teste.png"] if design.get("rig") else []),
                "preview.png", "silhueta.png", "modelo.md",
                "revisao.md", "ficha.md"]

    return {
        "slug": slug,
        "nome": nome,
        "conceito": conceito,
        "altura_m": design.get("altura_m"),
        "silhueta_desc": (design.get("silhueta") or {}).get("elemento_marcante", ""),
        "etapas": etapas,
        "rodada": status.get("rodada", veredito["rodada"] if veredito else 1),
        "atualizado": status.get("atualizado"),
        "paleta": paleta,
        "modelo": modelo,
        "preview": _imagem(pasta / "preview.png", destino / "preview", 900),
        "silhueta": _imagem(pasta / "silhueta.png", destino / "silhueta", 600),
        "tpose": _imagem(pasta / "tpose.png", destino / "tpose", 900),
        "rig_teste": _imagem(pasta / "rig_teste.png", destino / "rig_teste", 900),
        "iteracoes": iteracoes,
        "revisao": veredito,
        "log": log,
        "arquivos": [{"nome": a, "ok": (pasta / a).exists()} for a in arquivos],
    }


def gerar() -> pathlib.Path:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    pastas = sorted((p for p in PERSONAGENS.iterdir() if p.is_dir() and not p.name.startswith(".")),
                    key=lambda p: (p / "pedido.md").stat().st_mtime if (p / "pedido.md").exists() else 0,
                    reverse=True)
    # A página mostra só o personagem atual: o que tem setor trabalhando ou em
    # correção; se nenhum tiver, o mais recente.
    def em_producao(pasta):
        st = pasta / "status.json"
        if not st.exists():
            return False
        etapas = json.loads(st.read_text(encoding="utf-8")).get("etapas", {})
        return any(e.get("estado") in ("em_andamento", "correcao") for e in etapas.values())
    atual = next((p for p in pastas if em_producao(p)), pastas[0] if pastas else None)
    dados = {
        "gerado": datetime.now().astimezone().isoformat(timespec="seconds"),
        "personagens": [_personagem(atual)] if atual else [],
    }
    (DIST / "dados.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    for arq in MODELO_HTML.parent.iterdir():  # index.html, escritorio.js...
        if arq.is_file() and arq.suffix in (".html", ".js", ".css"):
            shutil.copyfile(arq, DIST / arq.name)
    arquivos = sorted(p.relative_to(DIST).as_posix() for p in DIST.rglob("*") if p.is_file())
    print(json.dumps({"dist": str(DIST), "arquivos": arquivos}, ensure_ascii=False, indent=1))
    return DIST


if __name__ == "__main__":
    gerar()
