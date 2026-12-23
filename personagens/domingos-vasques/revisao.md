# Domingos Vasques, "o Cravo": revisão

## Rodada 1 — 2026-12-23

**Veredito:** CORREÇÕES NECESSÁRIAS

O avental foi bem corrigido: em `walk-loop`, `run-loop`, `attack` e `death`, o avesso não fura mais a frente em manchas. O que impede a aprovação
são três coisas menores: a perna atravessa o couro no parado, a camisa fura a correia na leve, e a ordem de regeração não está escrita.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 987 | 1,686 m | 60 | 4 | 2048 | 3 964 KB | nenhum |
| Leve | 4 989 | 1,687 m | 60 | 4 | 512 | 1 005 KB | nenhum |

Uma malha e um material de duas faces. `.glb` e `.fbx` iguais em repouso e nas sete ações, até 0,01 mm. `_mixamo.fbx`: 52 ossos, sem ações.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e roteiro | ✅ | Ferrador de 50 anos, barrigudo, com medo e culpa; ferramenta de trabalho, não arma de guerra |
| Roteiro → design | ✅ | As três âncoras resolvidas: barril, avental com touca, ferradura no peito |
| `design.md` ↔ `design.json` | ✅ | Paleta, peças, altura e ações iguais |
| Design → prompts | ✅ | Mesmas cores, peças e idade |
| Design → modelo | ✅ | Todas as peças obrigatórias existem e aparecem. Costas limpas: Y de couro, camisa com pregas |
| Leitura a 52° | ✅ | Touca escura, correias, frente de couro e duas ferramentas; não se confunde com o Estêvão |
| Props e pegas | ✅ | As mãos fecham no martelo e na tenaz; a tenaz abre pelo rebite |
| Materiais | ✅ | Couro, linho, lã e ferro respondem diferente à luz; nada parece plástico |
| Gola com a cabeça virada | ✅ | `alert` 40 e giro de 40° para o outro lado: sem fresta e sem pele sobre o linho |
| Camisa × correia, na leve | ❌ | Correção 2 |
| Avental em `walk-loop`, `run-loop` e `attack` | ✅ | De frente e a 52°, nas duas versões. Lascas de até uns 9 cm², por poucos quadros |
| Avental em `death` | ✅ | O couro cobre as coxas e assenta. Restam encontros curtos na queda, já aceitos pelo Diretor |
| Avental em `idle-loop` | ❌ | Correção 1 |
| `attack`, `hit`, `alert`, `death` | ✅ | O golpe abre no 7, morde no 12 e bate no 21 e no 27. A morte tem peso e para no fim |
| Ciclos, emendas e troca de ação | ✅ | Emenda dos ciclos em 0,00 mm; volta ao parado até 0,04 mm; depois da `death`, o couro não herda deformação |
| Ordem de regeração | ❌ | Correção 3 |

### Correções obrigatórias
1. **[Animador] No `idle-loop`, a perna esquerda atravessa o avental.** Abre uma mancha cinza de calça de uns 6 × 13 cm, ao lado do joelho
   esquerdo dele, mais ou menos do quadro 37 ao 67 dos 97. É um segundo a cada volta, na ação que mais aparece.

   | Pior quadro (49), cm² de calça à vista | De frente | A 50° para a esquerda dele | A 52° de altura |
   |---|---:|---:|---:|
   | Cheia | 39 | 60 | 37 |
   | Leve | 13 | 22 | 13 |

   O `animacao.md`, linha 57, diz que isso vem da pose parada, mas no quadro 1 a mancha é de 0 a 1 cm². Ela vem da troca de peso.
   → Levar a aba esquerda (`sec_avental_E1` e `E2`) para a frente junto com a coxa nesses quadros, e corrigir a linha 57.
   Conferir: `idle-loop` 43, 49 e 55, de 0° a 50°, sem calça na frente do couro, nas duas versões; as outras seis ações iguais.
2. **[Modelador] Na leve, a camisa fura a correia do ombro direito.** Uma ponta clara de linho, de uns 5 × 2 cm, sai no meio do couro, junto ao
   pescoço. Aparece parado, andando e no `alert`, de frente, de costas e a 52° (7 a 9 cm²), na versão que o jogo mais usa.
   → Baixar os vértices da camisa sob a correia, ou subir a correia ali, só movendo vértices. Aplicar no `_leve.glb` e no `_leve.fbx`.
   Conferir: `idle-loop` 1 e `walk-loop` 23 a 52°, e `alert` 40 a 60° para cada lado, sem linho sobre o couro.
3. **[Animador] A ordem de regeração não está clara, e uma etapa não tem comando.** Cada `.md` explica só a sua parte. Quem refizer hoje erra em
   três pontos:
   - `modelo.py` regrava os cinco arquivos sem textura e sem ações. O aviso existe, mas não diz o que rodar depois.
   - Se a malha do avental mudar, `animacao.py base` para e pede tabela nova. Só que nenhum comando chama `casca.recuar`, e não está escrito que é
     preciso apagar o `acerto_casca.json` antes, porque o próprio `base` para com a tabela velha.
   - O que são `TRAB`, `MAPAS` e `DESTINO` não aparece em nenhum `.md`.

   → Criar o comando que gera a tabela (por exemplo, `animacao.py casca TRAB`) e pôr esta sequência em "Regerar", no `animacao.md`, com um
   link no `modelo.md` e outro no `materiais.md`:
   1. `modelo.py`: malha e pesos.
   2. `materiais.py base`, `pintar` e `aplicar`, na cheia e na leve: texturas, inclusive no `_mixamo.fbx`.
   3. Só se a malha mudou: apagar `acerto_casca.json`; `animacao.py base TRAB`; `resolver TRAB`; `casca TRAB`.
   4. `animacao.py base TRAB` (aplica a tabela), `resolver`, `medir` e `exportar TRAB MAPAS DESTINO`.
   5. `gifs`, `imagens` e o inspetor nas duas versões.

   E os atalhos: se só mudou a textura, `pintar` e `aplicar` bastam; se só mudou uma ação, começar no 4. Montei a sequência lendo o código;
   não a executei. Conferir: rodar uma vez numa pasta de trabalho nova.

### Observações menores (não bloqueiam)
1. **[Modelador] `_mixamo.fbx`:** no andar e no correr, a coxa atravessa o avental dos dois lados, porque lá o couro fica preso ao quadril. A saia da
   Constança faz o mesmo, então é limite do formato. O `animacao.md`, linha 107, só fala em "sem balanço": dizer que a coxa aparece. Ligar as abas às
   coxas nesse arquivo melhoraria. O avesso dele também é o antigo (850 vértices, até 32 mm); nos seis quadros que testei, não aparece.
2. **[Modelador] `modelo.md`:** linha 72, "Backface culling ligado" → "material de duas faces" (o `.glb` já sai assim; no `.fbx`, ligar na engine).
   Linha 41, "provisórios" → são finais. Linhas 63, 88 e 89: a mão que escorrega na tenaz já foi decidida (8°, mão fixa). Linha 18: 4 989.
3. **[Materiais] `materiais.md`, linhas 47 a 56:** tamanhos de antes das ações. Hoje, em KB: 3 964 (`.glb`), 7 036 (`.fbx`), 3 467 (`_mixamo.fbx`),
   1 005 (`_leve.glb`) e 4 124 (`_leve.fbx`).
4. **[Designer] Decisões que não voltaram ao design:** a tenaz abre 8°, e não 16° e 14° (`design.md`, linhas 112 a 115, 180 e 182; `design.json`, linhas
   186, 222, 244 e 251). O chamuscado é na barra, e não do colo ao joelho (`design.md`, linha 70). A pega da tenaz é escura (`design.md`, linha 104).
   "Decisão pendente" (linha 219) já foi aprovada.
5. **[Props] `props.md`, linha 74:** "Não conferido: dedos nas hastes" → conferido, até 8°.
6. **[Materiais] `vistas.png`** é de antes das texturas, e nenhum documento a cita. Apagar, como na primeira dupla.
7. **[Modelador] `silhueta.png`:** no ângulo escolhido, o corpo esconde as duas ferramentas, que são o elemento marcante. De lado elas aparecem bem.
8. **[Animador] `death`:** o assento desliza 21 mm (limite 10), e na leve aparece uma mancha de avesso na coxa direita, de uns 5 cm, no 57 e no 60, vista do
   lado direito dele. Pode ficar assim.

### Para fechar a rodada 2
Repetir os quadros das correções 1 e 2, o inspetor nas duas versões, a comparação `.glb` × `.fbx` e a leitura do "Regerar".

## Rodada 2 — 2026-12-23

**Veredito:** APROVADO

### Inspeção do modelo
Inspetor sem problemas nas duas versões: 17 987 e 4 989 triângulos, 60 ossos, até 4 influências. `.glb` e `.fbx` iguais em repouso e nas sete ações,
até 0,01 mm. Texturas idênticas às da rodada 1.

### Correções da rodada 1
| Item | Status | Observação |
|---|---|---|
| 1. Perna através do avental no `idle-loop` | ✅ | De 60 para 0 cm² na cheia e de 22 para 0 na leve, no quadro 49. O que resta no ciclo é uma lasca de até 3 cm² perto do 93, só na cheia |
| 2. Camisa na correia, na leve | ✅ | Some parado, andando e no `alert`, de frente, de costas e a 52°. Só dois vértices desceram, até 14 mm. Em `run-loop` e `attack` passam lascas de até 4 cm² |
| 3. Ordem de regeração | ✅ | Sequência inteira no "Regerar", com `TRAB`, `MAPAS`, `DESTINO`, atalhos e o comando `casca`; `modelo.md` e `materiais.md` apontam para ela. Bate com o código. Quem a executou foi o Animador, numa cópia; eu não repeti |
| Menores 1 a 6 | ✅ | Textos acertados e `vistas.png` apagada |
| Menores 7 e 8 | ⚠️ | `silhueta.png` e os detalhes da `death` ficam como estão |

### Regressão
| Item | Status | Observação |
|---|---|---|
| `walk-loop`, `run-loop`, `attack`, `hit`, `alert`, `death` | ✅ | Idênticas à rodada 1 (0,0 mm), fora os dois vértices da camisa na leve |
| `idle-loop` | ✅ | Só o avental mudou, até 18 mm. Emenda do ciclo em 0,00 mm; `attack`, `hit` e `alert` ainda voltam ao parado |
| Malha, UV e pesos | ✅ | Iguais |
| Troca de ação depois da `death` | ✅ | Diferença 0,0 nos quatro arquivos |

### Observação menor (não bloqueia)
- **[Animador] `animacao.md`, "Regerar", passo 5:** o inspetor só confere a cheia. Acrescentar a linha
  `python3 estudio/inspecionar_glb.py personagens/domingos-vasques leve`.
