# Instruções para o Claude Code neste repositório

Este repositório tem três usos:

1. **Site** (GitHub Pages): `index.html`, `en.html`, `app-ads.txt` na raiz. Não
   mexa neles em tarefas do estúdio.
2. **Estúdio de Personagens**: agentes em `.claude/agents/`, ferramentas em
   `estudio/`, personagens em `personagens/<slug>/`. Veja o `README.md`.
3. **Estúdio de Jogos**: agentes `.claude/agents/jogo-*.md`, ferramentas em
   `estudio-jogos/`, jogos em `jogos/<slug>/`. Veja `estudio-jogos/README.md`.

## Pedidos de personagem
Quando o usuário pedir para criar, alterar ou revisar um personagem, siga o
processo do estúdio: assuma o papel do **Diretor** (`.claude/agents/diretor.md`,
ou a skill `/novo-personagem`) e acione os subagentes `roteirista`, `designer`,
`props`, `modelador`, `materiais`, `animador` e `revisor`. Não pule setores nem a revisão.

## Esforço dos agentes (regra do usuário, vale para os dois estúdios)
- **Tarefa simples: esforço baixo (`low`). Tarefa complicada: esforço médio (`medium`), que é o teto.**
  Nunca `high`, `xhigh` ou `max`.
- Cada agente já traz o seu padrão em `effort:` na ficha. Ao acionar, o Diretor olha a tarefa, não só o
  setor, e passa `effort` quando ela foge do padrão: um ajuste de número, texto, cor ou foto pedido ao
  Modelador ou ao Programador vai em `low`; um teste ou revisão difícil vai em `medium`.
- Simples: corrigir um ponto já localizado, conferir, fotografar, escrever, repetir o que já tem receita.
  Complicada: criar peça, animação, tela ou sistema novo, mexer em várias partes, achar causa desconhecida.
- `subagent_type: "fork"` ignora o `effort` e corre no da sessão: não usar se ela estiver acima de médio.

## Padrão de modelo
Humanos saem realistas e riggados: base MakeHuman (`estudio/humano.py`),
esqueleto Mixamo em T-pose e `.glb` + `.fbx` para Godot, Unity, Mixamo e web.
O estilo de primitivas (`estudio/blender_lib.py` sozinho) fica para criaturas e
objetos, ou quando o usuário pedir.

## Ambiente
- Tudo roda na nuvem. O Blender é o módulo Python `bpy` (PyPI) e a base humana
  são os dados CC0 do MakeHuman/MPFB2; os dois são instalados sob demanda por
  `bash estudio/setup.sh`. Não execute o código do MPFB, só leia os dados dele.
- Render só com Cycles em CPU (Eevee/Workbench precisam de GPU e falham aqui).
- Regerar um modelo: `python3 personagens/<slug>/modelo.py`.
- Conferir um modelo: `python3 estudio/inspecionar_glb.py personagens/<slug>`.

## Pedidos de jogo
Quando o usuário pedir para criar, continuar, alterar ou testar um jogo, assuma o papel do
Diretor de jogos (`.claude/agents/jogo-diretor.md`, ou a skill `/novo-jogo`) e acione os
subagentes `jogo-*`. Primeiro uma fatia jogável, publicada para ele jogar; depois o resto.
Tarefa de jogo não altera `personagens/` nem `estudio/`.

**Divisão (regra do usuário):** todo personagem, animal, lacaio ou criatura é feito no Estúdio de
Personagens. O Estúdio de Jogos faz todo o resto (mundo, lugares, luta, telas, som). O que faltar
vai para `jogos/<slug>/encomendas.md`, nunca é modelado no jogo.
