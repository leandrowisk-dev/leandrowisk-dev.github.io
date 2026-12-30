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
import hashlib
import importlib.util
import io
import json
import pathlib
import re
import shutil
import struct
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

RAIZ = pathlib.Path(__file__).resolve().parents[1]
PERSONAGENS = RAIZ / "personagens"
MODELO_HTML = RAIZ / "estudio" / "painel" / "index.html"
DIST = RAIZ / "estudio" / "painel" / "dist"
GUARDADO = RAIZ / "estudio" / "painel" / ".cache"   # o que já foi convertido, pelo conteúdo do original; pode apagar-se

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


def _guardado(chave: tuple, fazer) -> bytes:
    """Converte uma vez só: a chave leva o conteúdo do original e os parâmetros. Ao mudar a conversão, mude a versão."""
    h = hashlib.sha1(b"v1" + bytes(Image is None))
    for c in chave:
        h.update(c if isinstance(c, bytes) else str(c).encode())
        h.update(b"|")
    arq = GUARDADO / h.hexdigest()
    if arq.exists():
        arq.touch()
        return arq.read_bytes()
    dados = fazer()
    GUARDADO.mkdir(exist_ok=True)
    meio = arq.with_suffix(f".{threading.get_ident()}")
    meio.write_bytes(dados)
    meio.replace(arq)
    return dados


def _miniatura(bruto: bytes, lado: int) -> bytes:
    saida = io.BytesIO()
    with Image.open(io.BytesIO(bruto)) as im:
        im = im.convert("RGB")
        im.thumbnail((lado, lado))
        im.save(saida, "JPEG", quality=86, optimize=True)
    return saida.getvalue()


def _imagem(origem: pathlib.Path, destino: pathlib.Path, lado: int) -> str | None:
    if not origem.exists():
        return None
    destino.parent.mkdir(parents=True, exist_ok=True)
    if Image is None:
        destino = destino.with_suffix(origem.suffix)
        shutil.copyfile(origem, destino)
    else:
        destino, bruto = destino.with_suffix(".jpg"), origem.read_bytes()
        destino.write_bytes(_guardado(("imagem", lado, bruto), lambda: _miniatura(bruto, lado)))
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
        "acoes": len(gltf.get("animations", [])),
        "kb": round(len(dados) / 1024),
    }


def _glb_leve(dados: bytes) -> bytes:
    """O mesmo .glb com as texturas de cor, brilho e ORM em WebP: baixa mais rápido no celular.
    O relevo (normal) fica como está, porque a compressão o estraga."""
    if Image is None:
        return dados
    tam = struct.unpack_from("<I", dados, 12)[0]
    gltf, bruto = json.loads(dados[20:20 + tam]), dados[28 + tam:]
    relevo = {gltf["textures"][m["normalTexture"]["index"]]["source"]
              for m in gltf.get("materials", []) if "normalTexture" in m}
    troca = {}
    for i, im in enumerate(gltf.get("images", [])):
        if i in relevo or "bufferView" not in im:
            continue
        v = gltf["bufferViews"][im["bufferView"]]
        ini = v.get("byteOffset", 0)
        velho, novo = bruto[ini:ini + v["byteLength"]], io.BytesIO()
        with Image.open(io.BytesIO(velho)) as foto:
            foto.save(novo, "WEBP", quality=88, method=3)
        if novo.tell() < len(velho):
            troca[im["bufferView"]] = novo.getvalue()
            im["mimeType"] = "image/webp"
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
    return (struct.pack("<4sII", b"glTF", 2, 28 + len(cab) + pos) + struct.pack("<I4s", len(cab), b"JSON") + cab
            + struct.pack("<I4s", pos, b"BIN\0") + b"".join(partes))


def _glb_em_json(glb: pathlib.Path, destino: pathlib.Path) -> str:
    """O host de páginas não serve .glb: vai como JSON com o binário em base64. O ?v= muda só
    quando o arquivo muda, para o navegador não baixar de novo o que já tem."""
    bruto = glb.read_bytes()
    texto = json.dumps({"formato": "glb-base64", "arquivo": glb.name,
                        "dados": base64.b64encode(_guardado(("glb", bruto), lambda: _glb_leve(bruto))).decode()})
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(texto, encoding="utf-8")
    return f"{destino.relative_to(DIST).as_posix()}?v={hashlib.sha1(texto.encode()).hexdigest()[:10]}"


def _com_acoes(pasta: pathlib.Path, glb: pathlib.Path) -> pathlib.Path:
    """Ações entregues em arquivo separado (acoes/*_acoes.glb) entram na prévia da página, só as que o
    Diretor listou em acoes/aprovadas.txt; o .glb do repositório não muda."""
    extras = sorted((pasta / "acoes").glob("*_acoes.glb"))
    cola = RAIZ / "personagens" / "venancio-cardo" / "acoes_novas.py"
    nomes = _ler(pasta / "acoes" / "aprovadas.txt").split()
    if not extras or not nomes or not cola.exists():
        return glb
    spec = importlib.util.spec_from_file_location("acoes_novas", cola)
    mod = sys.modules["acoes_novas"] = importlib.util.module_from_spec(spec)   # o acoes_livro procura-o pelo nome
    spec.loader.exec_module(mod)
    saida = pathlib.Path(tempfile.mkdtemp()) / glb.name
    for extra in extras:
        mod.anexar(glb, extra, saida, nomes)
        glb = saida
    return glb


def _fogo(pasta: pathlib.Path) -> dict | None:
    """Tempos e forças do fogo por ação (acoes/*_efeitos.json): a página acende as chamas por eles."""
    for f in sorted((pasta / "acoes").glob("*_efeitos.json")):
        return json.loads(_ler(f)).get("acoes")
    return None


def _armas(pasta: pathlib.Path, destino: pathlib.Path) -> list | None:
    """Armas soltas presas a um osso (armas.json); `modo` e `golpes` dizem que ações cada conjunto mostra."""
    dados = json.loads(_ler(pasta / "armas.json") or "{}")
    pecas = dados.get("armas", {})
    conjuntos = []
    for c in dados.get("conjuntos", []):
        if not c.get("golpes"):
            continue   # sem ações próprias a mão ainda não pega na arma: não se mostra
        conjuntos.append({"nome": c["nome"], "modo": c.get("modo"), "golpes": c.get("golpes"),
                          **{k: c["acoes"][k] for k in ("por_cima", "larga_na_morte") if k in c.get("acoes", {})}, "armas": [
            {"glb": _glb_em_json(pasta / pecas[a]["cheia"]["ficheiro"], destino / "armas" / f"{a}.json"), "id": a,
             **({"chama": pecas[a]["chama"]} if "chama" in pecas[a] else {}), **pecas[a]["encaixe"]}
            for a in c["armas"]]})
    return conjuntos or None


def _kits(pasta: pathlib.Path, destino: pathlib.Path) -> dict | None:
    """Corpo + peças trocáveis (kits/glb/, nomes em kits.json) para o seletor de equipamento."""
    glb, desc = pasta / "kits" / "glb", json.loads(_ler(pasta / "kits.json") or "{}")
    if not (glb / "corpo.glb").exists() or not desc.get("encaixes"):
        return None
    nomes = {p["id"]: p["nome"] for p in desc.get("pecas", [])}
    niveis = [{"n": 0, "nome": "Base"}] + [
        {"n": v["nivel"], "nome": re.sub(r"^d[eo] ", "", v["nome"])} for v in desc.get("niveis", [])]
    encaixes, tarefas = [], []
    for chave, e in desc["encaixes"].items():
        opcoes = []
        for v in niveis:
            ident = f"{chave}_t{v['n']}"
            arq = glb / f"{ident}.glb"
            opcoes.append({"n": v["n"], "nome": nomes.get(ident) or ("Base" if arq.exists() else "Sem peça"),
                           "arq": None})
            if arq.exists():
                tarefas.append((opcoes[-1], arq, destino / "kits" / f"{ident}.json"))
        encaixes.append({"id": chave, "nome": ENCAIXES.get(chave) or e.get("peca", chave), "pecas": opcoes})
    linhas = ([{"nome": "Kit completo", "niveis": niveis}] + _segunda_linha(pasta, destino, encaixes, tarefas)
              + _arma_nova(pasta, destino, encaixes, tarefas, niveis[1:], "gadanha", "Foice", 20)
              + _varinha(pasta, destino, encaixes, tarefas)
              + _conjunto(pasta, destino, encaixes, tarefas, "cova", "Da Cova", 41)
              + _conjunto(pasta, destino, encaixes, tarefas, "manto", "Manto de Finados", 51))
    with ThreadPoolExecutor() as fila:  # o Pillow solta o GIL ao comprimir
        corpo = fila.submit(_glb_em_json, _com_acoes(pasta, glb / "corpo.glb"), destino / "kits" / "corpo.json")
        for opcao, url in fila.map(lambda t: (t[0], _glb_em_json(t[1], t[2])), tarefas):
            opcao["arq"] = url
        kit = {"corpo": corpo.result(), "linhas": linhas, "encaixes": encaixes}
    frasco = pasta / "kits" / "glb_leve" / "frasco_vida_aberto.glb"   # aparece na mão enquanto ele bebe
    if frasco.exists():
        kit["frasco"] = _glb_em_json(frasco, destino / "kits" / "frasco.json")
    return kit


PINTURA = 3   # um visual só por peça: a pintura escolhida para a linha Do Claustro e para a Foice


def _segunda_linha(pasta: pathlib.Path, destino: pathlib.Path, encaixes: list, tarefas: list) -> list:
    """Linha Do Claustro (kits/glb_leve/<encaixe>_t1b.glb + niveis/): uma malha por peça, seis pinturas.
    Monta um .glb por nível, só para a página. Na página o número da peça é 10 + nível."""
    kits, desc = pasta / "kits", json.loads(_ler(pasta / "kits" / "design-familia-2.json") or "{}")
    nomes = {p["encaixe"]: p["nome"] for p in desc.get("pecas", []) if p.get("encaixe")}
    niveis = [{"n": 10 + v["nivel"], "nome": "Do Claustro"}
              for v in next((x for x in desc.values() if isinstance(x, list) and x and "leitura" in x[0]), [])
              if v["nivel"] == PINTURA]
    if not niveis or not (kits / "glb_leve" / "niveis").is_dir():
        return []
    sys.path[:0] = [str(kits), str(pasta)]
    import niveis_b as nb
    tmp = pathlib.Path(tempfile.mkdtemp())
    for enc in encaixes:
        e = enc["id"]
        base = kits / "glb_leve" / f"{e}_t1b.glb"
        if not base.exists():
            continue
        for v in niveis:
            k = v["n"] - 10
            arq = tmp / f"{e}_t{k}b.glb"
            nb.vestir(base, e, k, base.parent / "niveis", arq, nb.luz_de(e, k))
            enc["pecas"].append({"n": v["n"], "nome": f"{nomes.get(e, e)} (Do Claustro)", "arq": None})
            tarefas.append((enc["pecas"][-1], arq, destino / "kits" / f"{e}_t{k}b.json"))
    return [{"nome": "Linha Do Claustro", "niveis": niveis}]


def _arma_nova(pasta: pathlib.Path, destino: pathlib.Path, encaixes: list, tarefas: list, niveis: list,
               id_: str, rotulo: str, soma: int) -> list:
    """Armas do livro (kits/<id>.py, kits/glb_leve/arma_<id>_t1.glb + niveis/): só a arma troca.
    Na página o número da peça é soma + nível: a foice (ficheiros arma_gadanha) vai de 21 a 26."""
    leve = pasta / "kits" / "glb_leve"
    base, enc = leve / f"arma_{id_}_t1.glb", next((x for x in encaixes if x["id"] == "arma"), None)
    if not base.exists() or not enc:
        return []
    sys.path[:0] = [str(pasta / "kits"), str(pasta)]
    gd = importlib.import_module(id_)
    import glb_b as gb
    import niveis_b as nb
    tmp, dela = pathlib.Path(tempfile.mkdtemp()), []
    for v in (x for x in niveis if x["n"] == PINTURA):
        k = v["n"]
        arq = base if k == 1 else tmp / f"arma_{id_}_t{k}.glb"
        if k > 1:                                    # o nível 1 é o que já vem no .glb
            j, dados = gb.abrir(base)
            if k in gd.LUZ:
                m = j["materials"][0]
                m["emissiveFactor"] = gb.cor_de_luz(*gd.LUZ[k])["emissiveFactor"]
                m["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"] = gd.LUZ[k][1]
            img = {"cor": leve / "niveis" / f"arma_{id_}_t{k}_cor.jpg"}
            if gd.ORM[k] > 1:                        # 1 = fica a que vem no .glb
                img["orm"] = leve / "niveis" / f"arma_{id_}_t{gd.ORM[k]}_orm.jpg"
            gb.gravar(arq, j, dados, {i: img[q].read_bytes() for q, (i, _) in nb.imagens_do_glb(base).items() if q in img})
        dela.append({"n": soma + k, "nome": rotulo})
        enc["pecas"].append({"n": soma + k, "nome": rotulo, "arq": None})
        tarefas.append((enc["pecas"][-1], arq, destino / "kits" / f"arma_{id_}_t{k}.json"))
    return [{"nome": f"{rotulo} (só a arma)", "encaixe": "arma", "niveis": dela}]


def _varinha(pasta: pathlib.Path, destino: pathlib.Path, encaixes: list, tarefas: list) -> list:
    """Armas com movimentos próprios, já pintadas no .glb. Na página: 31 = varinha (ciclos *_light), 32 = Livro proibido (*_book)."""
    enc, linhas = next((x for x in encaixes if x["id"] == "arma"), None), []
    for n, id_, nome in ((31, "varinha", "Varinha"), (32, "grimorio", "Livro proibido")):
        arq = pasta / "kits" / "glb" / f"arma_{id_}_t1.glb"
        if not arq.exists() or not enc:
            continue
        enc["pecas"].append({"n": n, "nome": nome, "arq": None})
        tarefas.append((enc["pecas"][-1], arq, destino / "kits" / f"arma_{id_}.json"))
        linhas.append({"nome": f"{nome} (só a arma)", "encaixe": "arma", "niveis": [{"n": n, "nome": nome}]})
    return linhas


def _conjunto(pasta: pathlib.Path, destino: pathlib.Path, encaixes: list, tarefas: list, id_: str, rotulo: str, n: int) -> list:
    """Armadura de um visual só (kits/glb/<encaixe>_<id>_t1.glb), já pintada no .glb; não mexe na arma."""
    ha = False
    for enc in encaixes:
        arq = pasta / "kits" / "glb" / f"{enc['id']}_{id_}_t1.glb"
        if arq.exists():
            ha = True
            enc["pecas"].append({"n": n, "nome": rotulo, "arq": None})
            tarefas.append((enc["pecas"][-1], arq, destino / "kits" / f"{enc['id']}_{id_}.json"))
    return [{"nome": f"Armadura {rotulo}", "niveis": [{"n": n, "nome": rotulo}]}] if ha else []


# rótulo de cada encaixe no seletor da página
ENCAIXES = {"cabeca": "Máscara", "peito": "Ombreiras e peito", "bracos": "Braçadeiras",
            "pernas": "Cintura", "pes": "Botas", "arma": "Arma"}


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

    ficha = _ler(pasta / "ficha.md")
    da_ficha = re.search(r"^#\s+(.+?)(?:\s+—.*)?$", ficha, re.M)
    nome = design.get("nome_exibicao") or (da_ficha[1].replace('"', "") if da_ficha else None) or (re.search(r"^#\s+(.+?)(?:\s+—.*)?$", pedido, re.M) or [None, slug])[1]
    conceito = _limpa_md(_secao(roteiro, "Resumo")) or _limpa_md(
        re.sub(r"^-\s*\*\*Conceito:\*\*", "", _secao(pedido, "Briefing").split("\n- ")[0])) or _limpa_md(
        (re.search(r"^- \*\*Quem:\*\* (.+)$", pedido, re.M) or [None, ""])[1]) or _limpa_md((re.search(r"^\*\*Conceito:\*\* (.+)$", ficha, re.M) or [None, ""])[1])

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
    if glb.exists() and design.get("tipo") != "animal miúdo":  # os miúdos movem-se por shader: a página mostra só a imagem
        kits = _kits(pasta, destino)
        glb = _com_acoes(pasta, glb)
        # com kits, o corpo faz as vezes do modelo e as peças entram por cima
        modelo = {"glb": kits["corpo"] if kits else _glb_em_json(glb, destino / "modelo.json"),
                  "kits": kits, "armas": None if kits else _armas(pasta, destino), "fogo": _fogo(pasta), **_info_glb(glb)}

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
        "preview": _imagem(next((i for i in (pasta / "preview.png", pasta / "escolha.jpg", pasta / "conceito.png") if i.exists()),
                                pasta / "preview.png"), destino / "preview", 900),   # sem modelo ainda: o conceito
        "silhueta": _imagem(pasta / "silhueta.png", destino / "silhueta", 600),
        "tpose": _imagem(pasta / "tpose.png", destino / "tpose", 900),
        "rig_teste": _imagem(pasta / "rig_teste.png", destino / "rig_teste", 900),
        "iteracoes": iteracoes,
        "revisao": veredito,
        "log": log,
        "arquivos": [{"nome": a, "ok": (pasta / a).exists()} for a in arquivos],
    }


EXEMPLOS = {"janaina-lume"}   # personagem de demonstração, fora do painel


def gerar() -> pathlib.Path:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    # uma pasta de grupo (mosteiro/) guarda várias pessoas, cada uma com o seu status.json
    todas = [p for p in PERSONAGENS.iterdir() if p.is_dir() and not p.name.startswith(".")]
    todas += [s.parent for p in todas for s in p.glob("*/status.json")]
    pastas = sorted(todas,
                    key=lambda p: (p / "pedido.md").stat().st_mtime if (p / "pedido.md").exists() else 0,
                    reverse=True)
    # A página recebe quem está em produção (setor trabalhando ou em correção; se ninguém
    # estiver, o mais recente), quem espera a vez e depois os aprovados, do mais novo para o mais antigo.
    def estados(pasta):
        st = pasta / "status.json"
        return {k: e.get("estado") for k, e in json.loads(st.read_text(encoding="utf-8")).get("etapas", {}).items()} if st.exists() else {}
    producao = [p for p in pastas if {"em_andamento", "correcao"} & set(estados(p).values())]
    if not producao and pastas:
        producao = [next((p for p in pastas if estados(p)), pastas[0])]
    prontos = [p for p in pastas if p not in producao and p.name not in EXEMPLOS and estados(p).get("aprovacao") == "aprovado"]
    # começados que esperam a vez de um setor: entram depois dos que estão em produção
    producao += [p for p in pastas if p not in producao + prontos and p.name not in EXEMPLOS and estados(p)]
    dados = {
        "gerado": datetime.now().astimezone().isoformat(timespec="seconds"),
        "personagens": [_personagem(p) for p in producao + prontos],
    }
    (DIST / "dados.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    for arq in MODELO_HTML.parent.iterdir():  # index.html, escritorio.js...
        if arq.is_file() and arq.suffix in (".html", ".js", ".css"):
            shutil.copyfile(arq, DIST / arq.name)
    for velho in GUARDADO.glob("*") if GUARDADO.exists() else ():   # sem uso há dez dias
        if time.time() - velho.stat().st_mtime > 864000:
            velho.unlink()
    arquivos = sorted(p.relative_to(DIST).as_posix() for p in DIST.rglob("*") if p.is_file())
    print(json.dumps({"dist": str(DIST), "arquivos": arquivos}, ensure_ascii=False, indent=1))
    return DIST


if __name__ == "__main__":
    gerar()
