# Estúdio de Personagens (Claude Code)

Um estúdio de criação de personagens feito de agentes do Claude Code. Funciona
**inteiro na nuvem**, em sessões do Claude Code na web (claude.ai/code) ou no app
do celular/desktop: você não precisa instalar nada no seu computador.

> A raiz deste repositório também serve o site do GitHub Pages (`index.html`,
> `en.html`, `app-ads.txt`). O estúdio não mexe nesses arquivos.

> Os jogos feitos com estes personagens são do [Estúdio de Jogos](estudio-jogos/README.md).

## Setores

| Setor | Agente | O que faz | Entrega |
|---|---|---|---|
| Diretor | [`diretor`](.claude/agents/diretor.md) | Recebe o pedido, escreve o briefing, distribui as tarefas, coordena as correções e aprova | `pedido.md`, `ficha.md` |
| Roteirista | [`roteirista`](.claude/agents/roteirista.md) | História, personalidade, motivações, voz e âncoras visuais | `roteiro.md` |
| Designer | [`designer`](.claude/agents/designer.md) | Aparência, roupas, paleta e silhueta, além dos prompts de imagem | `design.md`, `design.json`, `prompts-imagem.md` |
| Props e armas | [`props`](.claude/agents/props.md) | Objetos rígidos com detalhe (armas, cajados, livros, joias), presos ao esqueleto e exportados também avulsos | `props.py`, `props/<prop>.glb`, `props.md` |
| Modelador | [`modelador`](.claude/agents/modelador.md) | Humano 3D **realista e riggado** (esqueleto Mixamo, T-pose), gerado por script Python do Blender | `modelo.py`, `<slug>.glb`, `<slug>.fbx`, renders, `modelo.md` |
| Materiais | [`materiais`](.claude/agents/materiais.md) | Texturas de cada superfície (trama do pano, veio da madeira, desgaste do metal, poros da pele) embutidas no `.glb`/`.fbx` | `materiais.py`, `materiais.md` |
| Animador | [`animador`](.claude/agents/animador.md) | Ossos secundários (barra, capa, correntes) com física de mola e animações (idle, andar, ataques, magia, dano, morte) embutidas no `.glb`/`.fbx` | `animacao.py`, `animacoes/*.gif`, `animacao.md` |
| Revisor | [`revisor`](.claude/agents/revisor.md) | Confere a coerência entre os setores e pede correções a quem for responsável | `revisao.md` |

O fluxo é este:

```
pedido → Diretor → Roteirista → Designer → Modelador → Revisor ─┬─ APROVADO → Diretor aprova → ficha.md + commit
                                    ▲                           │
                                    └──── correções (até 3 rodadas) ┘
```

## Como pedir um novo personagem

1. Abra uma sessão do Claude Code na nuvem com este repositório: em
   [claude.ai/code](https://claude.ai/code) ou no app, escolha o repositório
   `leandrowisk-dev.github.io`.
2. Use o comando do estúdio e descreva o que você quer:

   ```
   /novo-personagem um ferreiro anão rabugento, mas de bom coração, para um jogo infantil de fantasia
   ```

   Também funciona sem o comando, em linguagem natural ("Crie um personagem: …"),
   porque o `CLAUDE.md` manda a sessão seguir o processo do estúdio.
3. A sessão assume o papel de Diretor e aciona cada setor em sequência. No fim,
   ela faz commit e push no branch da sessão e responde com um resumo. Para levar
   o personagem para o branch principal, peça "abra um pull request" ou faça o
   merge pelo GitHub.

**Dicas para um bom pedido:** diga o papel do personagem (herói, vilão, mascote…),
o tipo de obra (jogo, livro, animação), o público, o tom e qualquer detalhe que seja
obrigatório. O que você não disser, o Diretor decide e registra em
`pedido.md → Premissas assumidas`.

**Para alterar um personagem existente:**

```
/novo-personagem alterar janaina-lume: troque a capa amarela por uma laranja e dê a ela um chapéu de palha
```

Nesse caso, o Diretor aciona só os setores afetados e o Revisor no final.

**Para chamar um setor isolado** (sem passar pelo fluxo completo), peça direto:
"use o agente revisor em personagens/janaina-lume" ou "peça ao modelador para
deixar a cabeça da Janaína 10% maior".

## Acompanhar o trabalho: painel do estúdio

O Diretor mantém uma página privada no Claude, o **Painel do estúdio**, e a atualiza
a cada etapa. Ela é enxuta e mostra só três coisas:

- **o escritório** em pixel art isométrica, com os agentes nas mesas. Quem está
  trabalhando digita e o balão diz o que está fazendo. O telão do Modelador mostra
  o último render, e o Diretor leva a pasta até o setor da vez;
- **o personagem atual**, que é o que tem algum setor trabalhando ou, se nenhum
  tiver, o mais recente. Ele aparece com o modelo 3D, que você gira com o dedo ou
  o mouse, e o render;
- **o andamento e o que já foi feito**: os setores com o estado de cada um e o log
  do Diretor, do mais novo para o mais antigo.

A página aparece na sua lista de artifacts do Claude. O slug dela fica em
`estudio/painel/ARTIFACT`. Ela é gerada por:

```bash
python3 estudio/status.py <slug> <setor> <estado> "nota"   # o Diretor marca o andamento
python3 estudio/painel.py                                  # gera estudio/painel/dist/
```

Também dá para abrir o painel no navegador local com
`python3 -m http.server -d estudio/painel/dist`.

## O que cada personagem recebe

```
personagens/<slug>/
├── ficha.md            ← comece por aqui (resumo, paleta, links)
├── pedido.md           ← pedido original, briefing, premissas, log das rodadas
├── roteiro.md          ← história, personalidade, motivações, voz
├── design.md           ← visual explicado
├── design.json         ← especificação técnica (altura, paleta, peças)
├── prompts-imagem.md   ← prompts para Midjourney/DALL·E/Stable Diffusion/Flux
├── referencias.md      ← pesquisa de referências do gênero
├── props.py            ← props e armas (funções reutilizáveis)
├── props/<prop>.glb    ← cada prop avulso, para reusar
├── modelo.py           ← script do Blender que gera o modelo
├── materiais.py        ← que textura vai em cada material
├── <slug>.glb          ← modelo 3D com esqueleto e pesos (Godot, web, Unity)
├── <slug>.fbx          ← o mesmo, para Mixamo e Unity
├── tpose.png           ← pose de descanso do rig (T-pose)
├── preview.png         ← render na pose de apresentação
├── silhueta.png        ← silhueta preta, de frente
├── rig_teste.png       ← pose exagerada para conferir a deformação
├── modelo.md           ← notas do modelador
├── props.md / materiais.md ← notas dos artistas de props e de materiais
├── revisao.md          ← checklist e veredito de cada rodada
└── status.json         ← andamento por setor (lido pelo painel)
```

O catálogo fica em [`personagens/README.md`](personagens/README.md).

Para ver o `.glb`, abra o arquivo no GitHub e baixe, ou arraste-o para um
visualizador online de glTF (por exemplo, o *glTF Viewer* de donmccurdy ou o
*3D Viewer* do Windows). Ele também abre direto no Blender, no Godot, no Unity
(com o plugin glTFast) e em páginas web com `<model-viewer>`.

## Padrão dos modelos: humano realista com rig

Todo personagem humano sai como um **humano de proporções reais**:

- **Corpo:** malha única, com topologia feita para animação.
- **Esqueleto:** humanoide com **nomes Mixamo** (`mixamorig:Hips`, `mixamorig:Spine`,
  …), 52 ossos com dedos, pesos de pele e no máximo 4 influências por vértice.
- **Pose de descanso:** T-pose. A postura característica do personagem (curvado,
  ombros caídos…) é só uma pose de apresentação, usada nas imagens.
- **Roupas e acessórios:** já vêm riggados. As roupas seguem os pesos do corpo, e
  os objetos ficam presos ao osso que os carrega, como o cajado na mão.

A anatomia vem da base do **MakeHuman** (assets CC0, via MPFB2), controlada no
`design.json` por idade, gênero, músculo, peso, altura, proporções, ancestralidade
e ajustes finos de rosto e corpo. O estúdio lê apenas os dados (malha, alvos,
rig e pesos) e não executa código de terceiros.

Como usar o modelo em cada destino:

| Destino | Arquivo | Como importar |
|---|---|---|
| Godot 4 | `.glb` | Arraste para o projeto. Em *Import → Skeleton → Retarget*, use o BoneMap `SkeletonProfileHumanoid`, que reconhece os nomes Mixamo. |
| Unity | `.fbx` (ou `.glb` com glTFast) | *Rig → Animation Type: Humanoid*. O Avatar é mapeado automaticamente. |
| Mixamo | `.fbx` | *Upload Character*. O esqueleto já usa os nomes do Mixamo. |
| Web (three.js) | `.glb` | Abra com `GLTFLoader` e anime com `AnimationMixer`. O painel do estúdio já mostra o modelo assim. |

O estilo antigo, de primitivas e cartoon (o da Janaína Lume), continua disponível
para criaturas e objetos, ou se você pedir explicitamente.

## Blender na nuvem

O ambiente de nuvem **consegue** rodar o Blender. Usamos o **Blender oficial como
módulo Python** ([`bpy` no PyPI](https://pypi.org/project/bpy/), versão 5.3.1), sem
interface gráfica:

- `bash estudio/setup.sh` baixa os dados da base humana (MakeHuman, CC0, cerca de 45 MB,
  em `estudio/vendor/`, fora do git) e instala o `bpy` quando ele ainda não está
  instalado. O download do `bpy` tem uns 430 MB e leva cerca de 1 minuto. O Modelador e o Revisor rodam
  esse script sozinhos, já que cada sessão na nuvem começa num contêiner novo.
- A exportação `.glb` usa o exportador glTF nativo do Blender.
- Os renders usam **Cycles em CPU**. Eevee e Workbench precisam de GPU/EGL, que o
  contêiner não tem.
- O instalador completo do Blender (download.blender.org) é bloqueado pela rede do
  ambiente, mas o `bpy` do PyPI traz o mesmo motor e basta para tudo o que o estúdio
  faz.

Ferramentas compartilhadas em [`estudio/`](estudio/):

| Arquivo | Uso |
|---|---|
| `setup.sh` | Instala o Blender (`bpy`) se faltar |
| `blender_lib.py` | Primitivas, materiais por paleta, exportação `.glb` e renders de conferência |
| `humano.py` | Corpo humano realista, esqueleto Mixamo, T-pose, roupas e acessórios riggados, exportação `.glb`/`.fbx` |
| `texturas.py` | Texturas geradas por código ou baixadas das bibliotecas CC0 ambientCG e Poly Haven (registradas em `licencas.md`), aplicadas como cor × detalhe, rugosidade e normal map |
| `guias/` | Guias de referência AAA que os agentes leem antes de trabalhar: `personagem-realista.md`, `props-armas.md`, `materiais-pbr.md` e `rig-tecido-animacao.md`. `metodo-estudio.md` e `tecnicas-referencia.md` são lidos primeiro por todos |
| `inspecionar_glb.py` | Confere o `.glb` contra o `design.json`: paleta = materiais, altura, triângulos e rig (ossos, pesos, influências) |
| `status.py` | Registra o andamento de cada setor (`personagens/<slug>/status.json`) |
| `painel.py` + `painel/index.html` | Gera o painel de acompanhamento |

Comandos úteis em qualquer sessão:

```bash
bash estudio/setup.sh
python3 personagens/janaina-lume/modelo.py                 # regera .glb e renders
python3 estudio/inspecionar_glb.py personagens/janaina-lume   # confere coerência técnica
```

## Personagem de exemplo

- [**Janaína Lume**](personagens/janaina-lume/ficha.md) é uma guardiã de farol de
  16 anos numa ilha do litoral nordestino, que conversa com as gaivotas. Ela foi
  criada passando por todos os setores, no estilo de primitivas (o primeiro padrão
  do estúdio), e o histórico completo está em `pedido.md` e `revisao.md`.
- [**Venâncio Cardo**](personagens/venancio-cardo/ficha.md) é um necromante medieval,
  ex-monge copista de 1350. É o primeiro personagem no padrão humano realista riggado,
  com 10 animações e 6 kits de armadura e arma que trocam por peça.
