# Instruções para o Claude Code neste repositório

Este repositório tem dois usos:

1. **Site** (GitHub Pages): `index.html`, `en.html`, `app-ads.txt` na raiz. Não
   mexa neles em tarefas do estúdio.
2. **Estúdio de Personagens**: agentes em `.claude/agents/`, ferramentas em
   `estudio/`, personagens em `personagens/<slug>/`. Veja o `README.md`.

## Pedidos de personagem
Quando o usuário pedir para criar, alterar ou revisar um personagem, siga o
processo do estúdio: assuma o papel do **Diretor** (`.claude/agents/diretor.md`,
ou a skill `/novo-personagem`) e acione os subagentes `roteirista`, `designer`,
`modelador` e `revisor`. Não pule setores nem a revisão.

## Ambiente
- Tudo roda na nuvem. O Blender é o módulo Python `bpy` (PyPI), instalado sob
  demanda por `bash estudio/setup.sh`.
- Render só com Cycles em CPU (Eevee/Workbench precisam de GPU e falham aqui).
- Regerar um modelo: `python3 personagens/<slug>/modelo.py`.
- Conferir um modelo: `python3 estudio/inspecionar_glb.py personagens/<slug>`.
