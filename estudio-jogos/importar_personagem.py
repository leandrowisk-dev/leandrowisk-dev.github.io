"""
Traz personagens do Estúdio de Personagens para um jogo.

Uso:
    python3 estudio-jogos/importar_personagem.py <jogo> <personagem> [mais personagens...]
        [--cheia]            versão cheia (o padrão é a leve, quando existe)
        [--lado 1024]        tamanho máximo das texturas
        [--kits 0,1,6]       níveis de equipamento (só quem tem kits/)
        [--linhas b]         outras linhas de peças, com os níveis pintados por imagem (ver "Linhas")
        [--de origin/ramo]   lê do git, e não da pasta personagens/ (ver "De outro ramo")
        [--soltos flecha]    objetos de props/ ou dos kits que o jogo desenha à parte (versão leve, se houver)
        [--imagens frasco_vida_256]   ícones de kits/icones/, em .png
        [--sem work-loop]    ações que o jogo não usa: saem da cópia, para a página pesar menos
        [--enxuto]           sem malhas de longe nem de sombra (câmera fixa e sombra simples)
        [--acoes attack_1,order]   ações entregues à parte, em acoes/*.glb: entram no corpo, casadas pelo nome do osso
        [--claro 0.7]        o branco do pano dele não passa disto (0 a 1): a luz do jogo o queimava; das armas, só as de `pinturas`
        [--parado]           gente que só está ali (mercador, ferreiro): não anda nem golpeia
        [--pecas cova,manto]       peças de kit com nome próprio (`<encaixe>_cova_t1.glb`): entram em `kits.<encaixe>.cova`
        [--modelo nome_leve]       outro .glb da pasta dele no lugar do padrão (ex.: um com várias malhas)
    python3 estudio-jogos/importar_personagem.py <jogo>      # sincroniza o elenco inteiro

A lista fica em projeto/dados/elenco.json, que vai para o git junto com velocidades e
tempo dos golpes, lidos do animacao.md. Os modelos em projeto/elenco/ são cópias: ficam
fora do git e são refeitos daqui sempre que o personagem mudar.
O jogo `sala-de-teste` é o projeto-base do estúdio.

Kits: usa kits/glb_leve/ quando existe (`--cheia` força kits/glb/). Nível pedido que a leve não tem fica de fora do
elenco, e o jogo veste no lugar o maior nível abaixo dele (`Ator.equipar`). A peça que existir também em kits/glb_jogo/ (mesmo
nome, menos triângulos, mesmos ossos) vem de lá.

Linhas: a segunda família é um .glb por peça (`<encaixe>_t1b.glb`, que já é o nível 1) e, para cada nível acima, duas
imagens em niveis/ (`<encaixe>_t3b_cor.jpg` e `_orm.jpg`). Entram na ficha em `linhas.b.<encaixe>` = {malha, niveis, luz};
quem as põe no material é o jogo (`Ator.equipar(encaixe, nivel, "b")`), só quando a peça aparece.

Uma pintura só: `opcoes.pinturas` = {"b": 3} em elenco.json traz `<encaixe>_t1b.glb` já com as imagens do nível 3 por dentro, e a
peça entra em `kits.<encaixe>.b` como outra qualquer. `opcoes.niveis_kit` também pode dizer os níveis de cada encaixe:
{"arma": [0, 1], "pes": [0, 1, 3]}.

Pasta dentro de outra: `mosteiro/aldara-tourem` entra no elenco como `aldara-tourem`; o animacao.md pode ser o da pasta de cima.

De outro ramo: o Estúdio de Personagens trabalha no ramo dele, e a pasta personagens/ daqui pode
estar velha. Com `--de <ref>` os arquivos saem do git (`git show`), sem mexer em nenhuma pasta nem
trocar de ramo. A ref vira um commit fixo em elenco.json (`opcoes.commit`, por personagem): quem
sincronizar depois recebe exatamente os mesmos arquivos. Para pegar uma versão mais nova, rode de
novo com `--de`. Sem `--de`, tudo continua vindo da pasta local.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import pathlib
import re
import struct
import subprocess
from concurrent.futures import ThreadPoolExecutor

from comum import PERSONAGENS, RAIZ, projeto

VERSAO_RECEITA = "2"  # mude quando a preparação do .glb mudar, para refazer as cópias
CICLOS = {"walk-loop": "andar_ms", "run-loop": "correr_ms", "walk_back-loop": "recuar_ms"}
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
# Malhas a mais que a Godot gera para ver de longe e para a sombra: pesam na página e, com câmera fixa e sombra simples, nunca aparecem.
IMPORT_ENXUTO = IMPORT.replace("generate_lods=true", "generate_lods=false\nmeshes/create_shadow_meshes=false")

# Imagem de nível: vai ao material à mão. Com perda (na página pesa como o .jpg de lá) e sem a Godot a refazer sozinha ao vê-la em 3D.
IMPORT_IMAGEM = """[remap]

importer="texture"
type="CompressedTexture2D"

[params]

compress/mode=1
compress/lossy_quality=0.8
mipmaps/generate=true
detect_3d/compress_to=0
process/size_limit=%d
"""
LADO_DOS_DADOS = 256  # a _orm e a luz: rugosidade e metal não pedem mais


class Fonte:
    """De onde se lê um personagem: a pasta local ou, com `commit`, o git. Nunca escreve em nenhum dos dois."""

    def __init__(self, slug: str, opcoes: dict):
        self.slug, self.commit = opcoes.get("pasta", slug), opcoes.get("commit", "")
        slug = self.slug
        if not self.commit:
            self.nomes = {str(p.relative_to(PERSONAGENS / slug)) for p in (PERSONAGENS / slug).rglob("*") if p.is_file()}
            return
        if _git("cat-file", "-e", f"{self.commit}^{{commit}}") is None:  # clone novo: ainda não tem o ramo de lá
            _git("fetch", "origin", self.commit)
        lista = _git("ls-tree", "-r", "-z", "--name-only", f"{self.commit}:personagens/{slug}")
        if lista is None and _git("cat-file", "-e", f"{self.commit}^{{commit}}") is None:
            raise SystemExit(f"{slug}: o commit {self.commit[:9]} não está aqui nem no servidor. Baixe o ramo "
                             f"({opcoes.get('ramo', '?')}) com git fetch, ou escolha outra versão com --de")
        self.nomes = set((lista or b"").decode().split("\0")) - {""}

    def __contains__(self, nome: str) -> bool:
        return nome in self.nomes

    def ler(self, nome: str) -> bytes:
        if not self.commit:
            return (PERSONAGENS / self.slug / nome).read_bytes()
        dados = _git("show", f"{self.commit}:personagens/{self.slug}/{nome}")
        if dados is None:
            raise SystemExit(f"{self.slug}: não consegui ler {nome} no commit {self.commit[:9]}")
        return dados

    def animacao(self) -> bytes | None:
        """O animacao.md dele, ou o da pasta de cima, que vale para todos os que lá estão."""
        if "animacao.md" in self:
            return self.ler("animacao.md")
        em_cima = str(pathlib.PurePosixPath(self.slug).parent)
        if em_cima == ".":
            return None
        if self.commit:
            return _git("show", f"{self.commit}:personagens/{em_cima}/animacao.md")
        arq = PERSONAGENS / em_cima / "animacao.md"
        return arq.read_bytes() if arq.exists() else None


def _git(*args: str) -> bytes | None:
    r = subprocess.run(["git", "-C", str(RAIZ), *args], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def fixar(ref: str) -> dict:
    """A ref de agora vira um commit: o ramo de lá pode andar que a cópia daqui não muda sozinha."""
    commit = _git("rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}")
    if commit is None:
        raise SystemExit(f"não achei {ref} no git: rode git fetch antes")
    return {"ramo": ref, "commit": commit.decode().strip()}


def _num(t: str) -> float:
    return float(t.replace(",", "."))


def ler_animacao(md: str) -> dict:
    """Velocidade dos ciclos e segundo do golpe, das tabelas de ações do animacao.md: por extenso ("**acerto ... 0,63 s**")
    ou numa coluna chamada Efeito ou Acerto."""
    dados: dict = {"impactos": {}}
    coluna = -1
    for linha in md.splitlines():
        celas = [c.strip() for c in linha.split("|")]
        if not linha.startswith("|"):
            coluna = -1
        elif len(celas) > 2 and celas[1] == "Ação":
            coluna = next((i for i, c in enumerate(celas) if c in ("Efeito", "Acerto")), -1)
        m = re.match(r"\|\s*`([\w-]+)`\s*\|", linha)
        if not m:
            continue
        acao = m.group(1)
        t = re.search(r"(\d+[.,]\d+) s", celas[coluna]) if 0 <= coluna < len(celas) else None
        if t:
            dados["impactos"].setdefault(acao, _num(t.group(1)))
        v = re.search(r"\*\*[−-]?(\d+[.,]\d+) m/s\*\*", linha)
        if v and acao in CICLOS:
            dados.setdefault(CICLOS[acao], _num(v.group(1)))
        i = re.search(r"\*\*[^*]*?(?:acerto|impacto|liberação|acerta|dispara)[^*]*?(\d+[.,]\d+) s\)?\*\*", linha)
        if i:
            dados["impactos"].setdefault(acao, _num(i.group(1)))
    return dados


def tirar_acoes(glb: bytes, fora: list[str]) -> bytes:
    """O mesmo .glb sem estas ações. Os dados que só elas usavam saem junto; o resto fica igual, byte por byte."""
    tam = struct.unpack_from("<I", glb, 12)[0]
    gltf, bruto = json.loads(glb[20:20 + tam]), glb[28 + tam:]
    if not any(a["name"] in fora for a in gltf.get("animations", [])):
        return glb

    def usados() -> set[int]:
        s = {i for a in gltf.get("animations", []) for q in a["samplers"] for i in (q["input"], q["output"])}
        for m in gltf.get("meshes", []):
            for p in m["primitives"]:
                s |= {p[k] for k in ("indices",) if k in p} | set(p["attributes"].values())
                s |= {i for alvo in p.get("targets", []) for i in alvo.values()}
        return s | {p["inverseBindMatrices"] for p in gltf.get("skins", []) if "inverseBindMatrices" in p}

    antes = usados()
    gltf["animations"] = [a for a in gltf["animations"] if a["name"] not in fora]
    for i in antes - usados():  # o número de cada peça não pode mudar: ela fica, vazia
        gltf["accessors"][i].pop("bufferView", None)
        gltf["accessors"][i].pop("sparse", None)
        gltf["accessors"][i]["count"] = 1
    ficam = {a["bufferView"] for a in gltf["accessors"] if "bufferView" in a} | {im["bufferView"] for im in gltf.get("images", []) if "bufferView" in im}
    partes, pos = [], 0
    for i, v in enumerate(gltf["bufferViews"]):
        ini = v.get("byteOffset", 0)
        bloco = bruto[ini:ini + v["byteLength"]] if i in ficam else b"\0" * 4
        v["byteOffset"], v["byteLength"] = pos, len(bloco)
        bloco += b"\0" * (-len(bloco) % 4)
        partes.append(bloco)
        pos += len(bloco)
    return _fechar(gltf, partes, pos)


def colar_acoes(glb: bytes, de: list[bytes], nomes: list[str]) -> bytes:
    """O mesmo .glb com mais ações, tiradas de outros .glb do mesmo esqueleto. Casa por nome de osso; malha, textura e as
    outras ações passam iguais."""
    tam = struct.unpack_from("<I", glb, 12)[0]
    gltf, bruto = json.loads(glb[20:20 + tam]), bytearray(glb[28 + tam:])
    osso = {n["name"]: i for i, n in enumerate(gltf["nodes"]) if "name" in n}
    faltam = set(nomes)
    for outro in de:
        t2 = struct.unpack_from("<I", outro, 12)[0]
        o, ob = json.loads(outro[20:20 + t2]), outro[28 + t2:]
        levadas: dict[int, int] = {}

        def levar(i: int) -> int:
            if i not in levadas:
                a = dict(o["accessors"][i])
                if "sparse" in a or "bufferView" not in a:
                    raise SystemExit("ação com dados esparsos: ainda não sei colar")
                v = dict(o["bufferViews"][a["bufferView"]])
                ini = v.get("byteOffset", 0)
                bruto.extend(b"\0" * (-len(bruto) % 4))
                pedaco = ob[ini:ini + v["byteLength"]]
                v["buffer"], v["byteOffset"] = 0, len(bruto)
                bruto.extend(pedaco)
                gltf["bufferViews"].append(v)
                a["bufferView"] = len(gltf["bufferViews"]) - 1
                gltf["accessors"].append(a)
                levadas[i] = len(gltf["accessors"]) - 1
            return levadas[i]

        for a in o["animations"]:
            if a["name"] not in faltam:
                continue
            nova = {"name": a["name"], "samplers": [{**s, "input": levar(s["input"]), "output": levar(s["output"])} for s in a["samplers"]], "channels": []}
            for c in a["channels"]:
                nome = o["nodes"][c["target"]["node"]]["name"]
                if nome not in osso:
                    raise SystemExit(f"ação {a['name']}: o corpo não tem o osso {nome}")
                nova["channels"].append({**c, "target": {**c["target"], "node": osso[nome]}})
            gltf["animations"] = [x for x in gltf["animations"] if x["name"] != a["name"]] + [nova]
            faltam.discard(a["name"])
    if faltam:
        raise SystemExit(f"não achei em acoes/: {', '.join(sorted(faltam))}")
    bruto.extend(b"\0" * (-len(bruto) % 4))
    return _fechar(gltf, [bytes(bruto)], len(bruto))


def _fechar(gltf: dict, partes: list[bytes], pos: int) -> bytes:
    gltf["buffers"][0]["byteLength"] = pos
    cab = json.dumps(gltf, separators=(",", ":")).encode()
    cab += b" " * (-len(cab) % 4)
    return (struct.pack("<4sII", b"glTF", 2, 28 + len(cab) + pos) + struct.pack("<I4s", len(cab), b"JSON")
            + cab + struct.pack("<I4s", pos, b"BIN\0") + b"".join(partes))


def apagar_o_branco(foto, claro: float):
    """Só o que é claro desce: acima do joelho, o brilho é comprimido até `claro`. O escuro fica como estava, e a cor não muda."""
    import numpy as np
    from PIL import Image

    px = np.asarray(foto.convert("RGB")).astype("float32") / 255.0
    v, joelho = px.max(axis=2, keepdims=True), claro - 0.2
    novo = np.where(v > joelho, joelho + (v - joelho) * (claro - joelho) / (1.0 - joelho), v)
    return Image.fromarray((px * novo / np.maximum(v, 1e-4) * 255.0 + 0.5).astype("uint8"))


def encolher(glb: bytes, lado: int, claro: float = 1.0) -> bytes:
    """O mesmo .glb com as texturas limitadas a `lado` pixels."""
    from PIL import Image

    tam = struct.unpack_from("<I", glb, 12)[0]
    gltf, bruto = json.loads(glb[20:20 + tam]), glb[28 + tam:]
    troca = {}
    for im in gltf.get("images", []):
        v = gltf["bufferViews"][im["bufferView"]]
        ini = v.get("byteOffset", 0)
        with Image.open(io.BytesIO(bruto[ini:ini + v["byteLength"]])) as foto:
            de_cor = claro < 1.0 and im.get("name", "").endswith("_cor")
            if max(foto.size) <= lado and not de_cor:
                continue
            formato = foto.format
            foto.thumbnail((lado, lado), Image.LANCZOS)
            if de_cor:
                foto = apagar_o_branco(foto, claro)
            novo = io.BytesIO()
            foto.save(novo, formato, **({"quality": 92} if formato == "JPEG" else {}))
            troca[im["bufferView"]] = novo.getvalue()
    if not troca:
        return glb
    return _trocar_blocos(gltf, bruto, troca)


def pintar(glb: bytes, cor: bytes, orm: bytes) -> bytes:
    """O mesmo .glb com outra pintura por dentro: a cor e a _orm (oclusão, rugosidade e metal). A malha, o relevo e a luz ficam."""
    tam = struct.unpack_from("<I", glb, 12)[0]
    gltf, bruto = json.loads(glb[20:20 + tam]), glb[28 + tam:]
    troca = {}
    for m in gltf["materials"]:
        p = m["pbrMetallicRoughness"]
        for textura, nova in ((p.get("baseColorTexture"), cor), (p.get("metallicRoughnessTexture"), orm), (m.get("occlusionTexture"), orm)):
            if textura:
                im = gltf["images"][gltf["textures"][textura["index"]]["source"]]
                im["mimeType"] = "image/jpeg"
                troca[im["bufferView"]] = nova
    return _trocar_blocos(gltf, bruto, troca)


def _trocar_blocos(gltf: dict, bruto: bytes, troca: dict[int, bytes]) -> bytes:
    partes, pos = [], 0
    for i, v in enumerate(gltf["bufferViews"]):
        ini = v.get("byteOffset", 0)
        bloco = troca.get(i, bruto[ini:ini + v["byteLength"]])
        v["byteOffset"], v["byteLength"] = pos, len(bloco)
        bloco += b"\0" * (-len(bloco) % 4)
        partes.append(bloco)
        pos += len(bloco)
    return _fechar(gltf, partes, pos)


def _copiar(tarefa: tuple[Fonte, str, pathlib.Path, dict]) -> bool:
    fonte, nome, destino, opcoes = tarefa
    lado, fora = opcoes.get("lado", 1024), opcoes.get("sem", [])
    receita = IMPORT_ENXUTO if opcoes.get("enxuto") else IMPORT
    dados = fonte.ler(nome)
    claro = 1.0 if "arma_" in nome and nome not in opcoes.get("_pinturas", {}) or nome.startswith("props/") or pathlib.PurePosixPath(nome).stem in opcoes.get("soltos", []) else float(opcoes.get("claro", 1.0))
    selado = f"|claro {claro}" if claro < 1.0 else ""
    pintura = opcoes.get("_pinturas", {}).get(nome)
    if pintura:
        dados = pintar(dados, *map(fonte.ler, pintura))
    if destino.suffix != ".glb":
        receita = IMPORT_IMAGEM % (lado if "_cor." in nome else min(lado, LADO_DOS_DADOS))
        marca = hashlib.sha1(dados + (receita + (selado if "_cor." in nome else "")).encode()).hexdigest()
        selo = destino.with_suffix(".origem")
        if destino.exists() and selo.exists() and selo.read_text() == marca:
            return False
        destino.parent.mkdir(parents=True, exist_ok=True)
        if selado and "_cor." in nome:
            from PIL import Image

            novo = io.BytesIO()
            apagar_o_branco(Image.open(io.BytesIO(dados)), claro).save(novo, "JPEG", quality=92)
            dados = novo.getvalue()
        destino.write_bytes(dados)
        destino.with_name(destino.name + ".import").write_text(receita, encoding="utf-8")
        selo.write_text(marca)
        return True
    acoes = opcoes.get("acoes", []) if nome == opcoes.get("_corpo") else []
    juntas = [fonte.ler(n) for n in sorted(fonte.nomes) if re.fullmatch(r"acoes/[^/]+\.glb", n)] if acoes else []
    marca = hashlib.sha1(dados + b"".join(juntas) + "|".join(acoes).encode() + f"{lado}|{VERSAO_RECEITA}|{receita}{'|'.join(['', *fora])}{selado}".encode()).hexdigest()
    selo = destino.with_suffix(".origem")
    if destino.exists() and selo.exists() and selo.read_text() == marca:
        return False
    destino.parent.mkdir(parents=True, exist_ok=True)
    if acoes:
        dados = colar_acoes(dados, juntas, acoes)
    destino.write_bytes(encolher(tirar_acoes(dados, fora), lado, claro))
    destino.with_suffix(".glb.import").write_text(receita, encoding="utf-8")
    selo.write_text(marca)
    return True


def preparar(slug: str, opcoes: dict, ja: dict | None = None) -> tuple[dict, list]:
    pasta = Fonte(slug, opcoes)
    if not pasta.nomes:
        raise SystemExit(f"personagem não existe: {slug}" + (f" no commit {pasta.commit[:9]}" if pasta.commit else ""))
    leve, cheia = f"{slug}_leve.glb", f"{slug}.glb"
    niveis = opcoes.get("niveis_kit", [])
    dos_kits = "kits/glb" if opcoes.get("cheia") or "kits/glb_leve/corpo.glb" not in pasta else "kits/glb_leve"
    corpo_kit = f"{dos_kits}/corpo.glb"
    origem = (f"{opcoes['modelo']}.glb" if opcoes.get("modelo") else corpo_kit if niveis and corpo_kit in pasta
              else leve if leve in pasta and not opcoes.get("cheia") else cheia)
    if origem not in pasta:
        raise SystemExit(f"{slug} ainda não tem modelo 3D ({cheia}): espere o Estúdio de Personagens entregar")
    animacao = pasta.animacao()
    if animacao is None:
        raise SystemExit(f"{slug} ainda não tem animações (animacao.md): espere o Estúdio de Personagens entregar")
    desenho = json.loads(pasta.ler("design.json")) if "design.json" in pasta else {}

    def no_jogo(nome: str) -> str:
        return f"{slug}/{pathlib.PurePosixPath(nome).name}"

    ficha = {"nome": desenho.get("nome_exibicao", slug), "cena": f"res://elenco/{no_jogo(origem)}",
             **ler_animacao(animacao.decode("utf-8")), "opcoes": opcoes}
    if opcoes.get("parado"):
        ficha["parado"] = True
    copias = [origem]
    if niveis:
        if origem != corpo_kit:
            raise SystemExit(f"{slug} não tem kits de equipamento")
        ficha["kits"] = {}
        for encaixe in ENCAIXES:
            pecas = ficha["kits"][encaixe] = {}
            for n in niveis.get(encaixe, []) if isinstance(niveis, dict) else niveis:
                peca = f"{dos_kits}/{encaixe}_t{n}.glb"
                if peca in pasta:
                    pecas[str(n)] = f"res://elenco/{no_jogo(peca)}"
                    copias.append(peca)
            for nome in opcoes.get("pecas", []):
                peca = f"{dos_kits}/{encaixe}_{nome}_t1.glb"
                if peca in pasta:
                    pecas[nome] = f"res://elenco/{no_jogo(peca)}"
                    copias.append(peca)
    pinturas = {}
    for linha, n in opcoes.get("pinturas", {}).items():
        for encaixe in ENCAIXES:
            malha = f"{dos_kits}/{encaixe}_t1{linha}.glb"
            if malha in pasta:
                if n > 1:
                    pinturas[malha] = [f"{dos_kits}/niveis/{encaixe}_t{n}{linha}_{q}.jpg" for q in ("cor", "orm")]
                ficha["kits"][encaixe][linha] = f"res://elenco/{no_jogo(malha)}"
                copias.append(malha)
    for linha in opcoes.get("linhas", []):
        pecas = ficha.setdefault("linhas", {})[linha] = {}
        for encaixe in ENCAIXES:
            malha = f"{dos_kits}/{encaixe}_t1{linha}.glb"
            if malha not in pasta:
                continue
            copias.append(malha)
            peca = pecas[encaixe] = {"malha": f"res://elenco/{no_jogo(malha)}", "niveis": {}}
            for n in range(2, 10):
                par = [f"{dos_kits}/niveis/{encaixe}_t{n}{linha}_{q}.jpg" for q in ("cor", "orm")]
                if all(i in pasta for i in par):
                    peca["niveis"][str(n)] = {q: f"res://elenco/{no_jogo(i)}" for q, i in zip(("cor", "orm"), par)}
                    copias += par
            luz = f"{dos_kits}/niveis/{encaixe}_{linha}_luz.jpg"
            if luz in pasta:
                peca["luz"] = f"res://elenco/{no_jogo(luz)}"
                copias.append(luz)
        if not pecas:
            raise SystemExit(f"{slug} não tem a linha {linha}")
    for solto in opcoes.get("soltos", []):
        achado = next((n for n in (f"props/{solto}_leve.glb", f"props/{solto}.glb", f"{dos_kits}/{solto}.glb") if n in pasta), None)
        if achado is None:
            raise SystemExit(f"{slug} não tem o objeto solto {solto} (props/{solto}.glb)")
        ficha.setdefault("soltos", {})[solto] = f"res://elenco/{no_jogo(achado)}"
        copias.append(achado)
    for imagem in opcoes.get("imagens", []):
        achada = f"kits/icones/{imagem}.png"
        if achada not in pasta:
            raise SystemExit(f"{slug} não tem a imagem {achada}")
        ficha.setdefault("imagens", {})[imagem] = f"res://elenco/{no_jogo(achada)}"
        copias.append(achada)
    faltou = [r for r, k in [("velocidade de andar", "andar_ms"), ("velocidade de correr", "correr_ms")] if k not in ficha]
    faltou += [] if "attack" in {**ficha["impactos"], **(ja or {}).get("impactos", {})} else ["tempo do golpe"]
    for f in [] if opcoes.get("parado") else faltou:
        print(f"[elenco] AVISO {slug}: não achei {f} no animacao.md; preencha em dados/elenco.json")

    def mais_leve(nome: str) -> str:
        jogo = f"kits/glb_jogo/{pathlib.PurePosixPath(nome).name}"
        return jogo if dos_kits == "kits/glb_leve" and nome.startswith(dos_kits + "/") and nome not in pinturas and jogo in pasta else nome
    return ficha, [(pasta, mais_leve(nome), no_jogo(nome), {**opcoes, "_corpo": mais_leve(origem), "_pinturas": pinturas}) for nome in copias]


def sincronizar(jogo: str, novos: dict[str, dict] | None = None) -> int:
    raiz = projeto(jogo)
    arq = raiz / "dados/elenco.json"
    elenco = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}
    pedidos = {**{s: f["opcoes"] for s, f in elenco.items()}, **(novos or {})}
    tarefas = []
    for slug, opcoes in pedidos.items():
        ficha, t = preparar(slug, opcoes, elenco.get(slug))
        # o que foi ajustado à mão no jogo vale; o personagem só completa o que falta
        antiga = {} if slug in (novos or {}) else elenco.get(slug, {})
        ficha["impactos"] = {**ficha["impactos"], **antiga.get("impactos", {})}
        for k in ("andar_ms", "correr_ms"):
            if k in antiga:
                ficha[k] = antiga[k]
        elenco[slug] = ficha
        tarefas += [(fonte, nome, raiz / "elenco" / d, o) for fonte, nome, d, o in t]
    with ThreadPoolExecutor(4) as fila:
        mudou = sum(fila.map(_copiar, tarefas))
    usados = {t[2].with_suffix("") for t in tarefas}
    for selo in (raiz / "elenco").glob("*/*.origem"):
        if selo.with_suffix("") not in usados:
            for fim in ("", ".glb", ".glb.import", ".jpg", ".jpg.import", ".png", ".png.import"):
                (selo.with_suffix(fim) if fim else selo).unlink(missing_ok=True)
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
    p.add_argument("--linhas", default="")
    p.add_argument("--de", default="", metavar="REF")
    p.add_argument("--soltos", default="")
    p.add_argument("--imagens", default="")
    p.add_argument("--sem", default="")
    p.add_argument("--enxuto", action="store_true")
    p.add_argument("--acoes", default="")
    p.add_argument("--parado", action="store_true")
    p.add_argument("--pecas", default="")
    p.add_argument("--modelo", default="")
    p.add_argument("--claro", type=float, default=1.0)
    a = p.parse_args()
    op: dict = {"lado": a.lado}
    if a.de:
        op |= fixar(a.de)
    if a.imagens:
        op["imagens"] = a.imagens.split(",")
    if a.soltos:
        op["soltos"] = a.soltos.split(",")
    if a.enxuto:
        op["enxuto"] = True
    if a.sem:
        op["sem"] = a.sem.split(",")
    if a.acoes:
        op["acoes"] = a.acoes.split(",")
    if a.claro < 1.0:
        op["claro"] = a.claro
    if a.modelo:
        op["modelo"] = a.modelo
    if a.parado:
        op["parado"] = True
    if a.pecas:
        op["pecas"] = a.pecas.split(",")
    if a.cheia:
        op["cheia"] = True
    if a.kits:
        op["niveis_kit"] = sorted({0, *map(int, a.kits.split(","))})
    if a.linhas:
        op["linhas"] = a.linhas.split(",")
    sincronizar(a.jogo, {s.rsplit("/", 1)[-1]: {**op, **({"pasta": s} if "/" in s else {})} for s in a.personagens})
