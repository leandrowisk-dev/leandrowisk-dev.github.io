"""Escreve a ficha.md de um camponês aprovado e a linha dele no catálogo.

Uso: python3 estudio/ficha_camponeses.py <dados.json>
O JSON tem uma lista de fichas: s (slug), n (nome), c (conceito), id, p, v (texto em markdown),
a (altura e ossos), t (triângulos cheia e leve), g (golpe), r (ressalvas), cat (frase do catálogo), rod (rodadas),
mais (opcional: ações além de parado, andar, correr, ataque, dano e morte).
"""
import json, sys, datetime, pathlib
R = pathlib.Path(__file__).resolve().parent.parent / "personagens"
MOLDE = """# {n} — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO ({dia}, {rod} rodada{pl} de revisão)
**Conceito:** {c}

## Identidade
{id}

## Personalidade
{p}

## Visual
{v}

## Modelo 3D e animações
Altura {a}, uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | {t0} | 2048 | poucos na tela ou câmera perto |
| Leve | {t1} | 512 | vários na tela, celular |

**Animações ({na}), iguais nas duas:** parado, andar, correr, ataque, dano, morte{trab}. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** {g}

| Uso | Arquivo |
|---|---|
| Godot, web | [{s}.glb]({s}.glb) · [{s}_leve.glb]({s}_leve.glb) |
| Unity (*Rig = Generic*) | [{s}.fbx]({s}.fbx) · [{s}_leve.fbx]({s}_leve.fbx) |
| Mixamo | [{s}_mixamo.fbx]({s}_mixamo.fbx) (só os 52 ossos) |
| Objetos soltos (sem a textura final) | [props/](props/) |

**No jogo:**
- Godot: desligar *Remove Immutable Tracks* na importação, senão o pano pode ficar torto ao trocar de ação.
- O `.glb` já sai com material de duas faces. No `.fbx`, ligar duas faces na engine.
- O ferro só brilha se a cena tiver o que refletir: céu com contraste ou sonda de reflexo.

## Arquivos
- Roteiro: [roteiro.md](roteiro.md) · Design: [design.md](design.md) · [design.json](design.json) · [referencias.md](referencias.md)
- Prompts de imagem: [prompts-imagem.md](prompts-imagem.md)
- Notas: [modelo.md](modelo.md) · [materiais.md](materiais.md) · [props.md](props.md) · [animacao.md](animacao.md)
- Licenças: [licencas.md](licencas.md) (texturas CC0, uso comercial livre)
- Revisão: [revisao.md](revisao.md)

## Ressalvas
Não se notam na câmera do jogo; de perto:
{r}

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
"""
cat = R / "README.md"
for d in json.load(open(sys.argv[1])):
    trab = (R / d["s"] / "animacoes" / "work-loop.gif").exists()
    d |= dict(na=8 if trab else 7, trab=", alerta e trabalho" if trab else " e alerta", pl="" if d["rod"] == 1 else "s",
              dia=datetime.date.today().isoformat(), t0=d["t"][0], t1=d["t"][1])
    if d.get("mais"):                       # ações além das seis comuns, em português: ["alerta", "ordem"]
        d |= dict(na=6 + len(d["mais"]), trab="".join(", " + x for x in d["mais"][:-1]) + " e " + d["mais"][-1])
    (R / d["s"] / "ficha.md").write_text(MOLDE.format(**d))
    linha = f'| [{d["n"]}]({d["s"]}/ficha.md) | {d["cat"]} | [ficha]({d["s"]}/ficha.md) | [{d["s"]}.glb]({d["s"]}/{d["s"]}.glb) |\n'
    t = cat.read_text()
    velha = next((l for l in t.splitlines(True) if l.startswith("|") and f']({d["s"]}/ficha.md) |' in l), None)
    cat.write_text(t.replace(velha, linha) if velha else t.rstrip("\n") + "\n" + linha)
    print("ficha:", d["s"])
