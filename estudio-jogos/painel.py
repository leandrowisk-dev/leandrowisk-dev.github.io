"""
Gera o Painel do Estúdio de Jogos: escritório, jogos, elenco e a versão jogável de cada um.

Uso:
    python3 estudio-jogos/exportar.py <jogo>     # antes, se o jogo mudou
    python3 estudio-jogos/painel.py              # gera estudio-jogos/painel/dist/

A sessão publica dist/ como página privada (o slug fica em painel/ARTIFACT).
"""

from __future__ import annotations

import json
import re
import shutil
from datetime import datetime

from PIL import Image

from comum import ESTUDIO, JOGOS, PERSONAGENS, RAIZ, SAIDA, SALA

PAINEL = ESTUDIO / "painel"
DIST = PAINEL / "dist"
SETORES = [
    ("diretor", "Diretor", "Pedido e aprovação"), ("designer", "Game designer", "Regras e números"),
    ("combate", "Combate", "Ritmo e peso da luta"),
    ("fases", "Fases", "Mapas e desafios"), ("programador", "Programador", "Código na Godot"),
    ("arte", "Arte de jogo", "Cenário, luz e efeitos"), ("interface", "Interface", "Telas e controles"),
    ("som", "Som", "Efeitos e música"), ("testador", "Testador", "Joga e caça defeito"),
    ("aprovacao", "Aprovação", "Versão jogável"),
]
# O desenho do escritório é o do Estúdio de Personagens; só mudam as pessoas e as falas.
AGENTES = [
    dict(id="diretor", camisa="#1b4332", pele="#c68642", cabelo="#2b2b2b", estilo="curto", objeto="quadro", gravata="#ffd400"),
    dict(id="designer", camisa="#e76f51", pele="#f1c27d", cabelo="#3b2417", estilo="coque", objeto="estante", oculos=True),
    dict(id="combate", camisa="#7f1d1d", pele="#c68642", cabelo="#111111", estilo="rabo", objeto="armas"),
    dict(id="fases", camisa="#6d597a", pele="#8d5524", cabelo="#111111", estilo="cacheado", objeto="quadros"),
    dict(id="programador", camisa="#263238", pele="#ffdbac", cabelo="#7b3f00", estilo="curto", objeto="tela", fone=True, barba=True),
    dict(id="arte", camisa="#e9c46a", pele="#a5673f", cabelo="#1d1d1d", estilo="rabo", objeto="amostras"),
    dict(id="interface", camisa="#457b9d", pele="#e0ac69", cabelo="#e76f51", estilo="cacheado", objeto="paleta"),
    dict(id="som", camisa="#2a9d8f", pele="#8d5524", cabelo="#d0d0d0", estilo="curto", objeto="armas", fone=True),
    dict(id="testador", camisa="#9b2226", pele="#f1c27d", cabelo="#efe9d6", estilo="calvo", objeto="checklist", oculos=True),
]
FAZENDO = {"diretor": "Escrevendo o pedido…", "designer": "Definindo as regras…", "combate": "Ajustando a luta…",
           "fases": "Desenhando a fase…",
           "programador": "Programando…", "arte": "Montando o cenário…", "interface": "Desenhando as telas…",
           "som": "Criando os sons…", "testador": "Jogando para achar defeito…"}


def _escritorio() -> str:
    js = (RAIZ / "estudio/painel/escritorio.js").read_text(encoding="utf-8")
    nomes = {i: (n, f) for i, n, f in SETORES}
    agentes = [{**a, "nome": nomes[a["id"]][0], "faz": nomes[a["id"]][1]} for a in AGENTES]
    frases = {i: {"em_andamento": f, "correcao": "Corrigindo…", "concluido": "Entregue.",
                  "pendente": "Aguardando o jogo." if i == "diretor" else "Esperando a vez."} for i, f in FAZENDO.items()}
    for nome, valor, abre, fecha in (("AGENTES", agentes, r"\[", r"\]"), ("FRASES", frases, r"\{", r"\}")):
        js, n = re.subn(rf"const {nome} = {abre}\n.*?\n{fecha};", lambda _: f"const {nome} = {json.dumps(valor, ensure_ascii=False)};",
                        js, count=1, flags=re.S)
        if n != 1:
            raise SystemExit(f"o escritorio.js do Estúdio de Personagens mudou de formato: não achei {nome}")
    # Lá são oito mesas; aqui são nove. A sala cresce uma mesa na parede da esquerda.
    for de, para in (("Personagem aprovado!", "Jogo aprovado!"), ("RD = 248", "RD = 296"),
                     ("{ parede: 'x', o: 200 }", "{ parede: 'x', o: 248 }, { parede: 'x', o: 200 }")):
        if de not in js:
            raise SystemExit(f"o escritorio.js do Estúdio de Personagens mudou de formato: não achei {de}")
        js = js.replace(de, para, 1)
    return js


def _imagem(origem, nome: str, lado: int) -> str | None:
    if not origem.exists():
        return None
    destino = DIST / "img" / f"{nome}.jpg"
    destino.parent.mkdir(exist_ok=True)
    with Image.open(origem) as im:
        im = im.convert("RGB")
        im.thumbnail((lado, lado))
        im.save(destino, "JPEG", quality=84, optimize=True)
    return destino.relative_to(DIST).as_posix()


def _secao(md: str, titulo: str) -> str:
    m = re.search(rf"^##\s+{re.escape(titulo)}\s*$(.*?)(?=^##\s|\Z)", md, re.M | re.S)
    return re.sub(r"[*`>]", "", m.group(1)).strip() if m else ""


def _jogavel(slug: str) -> str | None:
    web = SAIDA / slug / "web"
    if not (web / "index.html").exists():
        return None
    shutil.copytree(web, DIST / "jogar" / slug)
    return f"jogar/{slug}/index.html"


def _jogo(slug: str) -> dict:
    pasta = JOGOS / slug
    pedido = (pasta / "pedido.md").read_text(encoding="utf-8") if (pasta / "pedido.md").exists() else ""
    st = json.loads((pasta / "status.json").read_text(encoding="utf-8")) if (pasta / "status.json").exists() else {}
    config = (pasta / "projeto/project.godot").read_text(encoding="utf-8")
    foto = next((p for p in (pasta / "capa.png", SAIDA / slug / "web.png") if p.exists()), pasta / "capa.png")
    plano = json.loads((pasta / "plano.json").read_text(encoding="utf-8")) if (pasta / "plano.json").exists() else None
    for o in (plano or {}).get("escolha", {}).get("opcoes", []):
        o["imgs"] = [_imagem(pasta / "interface/telas" / f"{o['id']}-{t}.jpg", f"{slug}-tela-{o['id']}-{t}", 1600) for t in ("luta", "bolsa")]
    for i in (plano or {}).get("telas", {}).get("imagens", []):
        i["img"] = _imagem(pasta / "interface/telas" / i["arquivo"], f"{slug}-tela-{i['arquivo'].split('/')[-1].removesuffix('.jpg')}", 1600)
    if amostra := (plano or {}).get("amostra"):
        web = pasta / amostra["pasta"]
        if (web / "index.html").exists():
            shutil.copytree(web, DIST / "jogar" / f"{slug}-amostra")
            amostra["jogar"] = f"jogar/{slug}-amostra/index.html"
    return {"slug": slug, "nome": re.search(r'config/name="(.*?)"', config).group(1),
            "conceito": _secao(pedido, "Conceito"), "atualizado": st.get("atualizado"),
            "etapas": [{"id": i, "nome": n, "faz": f, "estado": "pendente", **st.get("etapas", {}).get(i, {})} for i, n, f in SETORES],
            "log": [l[1:].strip() for l in _secao(pedido, "Log").splitlines() if l.startswith("-")][::-1],
            "plano": plano,
            "preview": _imagem(foto, slug, 1100), "jogar": _jogavel(slug)}


def _elenco() -> list[dict]:
    """Quem já pode entrar em jogo: tem modelo e animação. Aprovado vem primeiro."""
    gente = []
    for pasta in sorted(PERSONAGENS.iterdir()):
        slug = pasta.name
        arq = pasta / "status.json"
        if not arq.exists() or not (pasta / "design.json").exists():
            continue
        aprovado = json.loads(arq.read_text(encoding="utf-8"))["etapas"].get("aprovacao", {}).get("estado") == "aprovado"
        modelo = (pasta / f"{slug}.glb").exists() and (pasta / "animacao.md").exists()
        gente.append({"nome": json.loads((pasta / "design.json").read_text(encoding="utf-8")).get("nome_exibicao", slug),
                      "estado": "pronto" if aprovado and modelo else "testavel" if modelo else "espera",
                      "leve": (pasta / f"{slug}_leve.glb").exists(), "kits": (pasta / "kits/glb/corpo.glb").exists(),
                      "img": _imagem(pasta / "preview.png", f"elenco-{slug}", 360)})
    return sorted(gente, key=lambda g: ["pronto", "testavel", "espera"].index(g["estado"]))


def gerar() -> None:
    shutil.rmtree(DIST, ignore_errors=True)
    DIST.mkdir(parents=True)
    jogos = [_jogo(p.parent.name) for p in JOGOS.glob("*/projeto")]
    jogos.sort(key=lambda j: j["atualizado"] or "", reverse=True)
    dados = {"gerado": datetime.now().astimezone().isoformat(timespec="seconds"), "jogos": jogos, "elenco": _elenco(),
             "setores": [{"id": i, "nome": n, "faz": f, "estado": "pendente"} for i, n, f in SETORES],
             "sala": {"jogar": _jogavel(SALA), "preview": _imagem(SAIDA / SALA / "web.png", SALA, 1100)}}
    (DIST / "dados.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    (DIST / "escritorio.js").write_text(_escritorio(), encoding="utf-8")
    shutil.copyfile(PAINEL / "index.html", DIST / "index.html")
    arquivos = [p for p in DIST.rglob("*") if p.is_file()]
    print(json.dumps({"dist": str(DIST), "mb": round(sum(p.stat().st_size for p in arquivos) / 1e6, 1),
                      "arquivos": sorted(p.relative_to(DIST).as_posix() for p in arquivos)}, ensure_ascii=False))


if __name__ == "__main__":
    gerar()
