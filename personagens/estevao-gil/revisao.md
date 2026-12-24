# Estêvão Gil, "o Cepo": revisão

## Rodada 1 — 2026-12-23

**Veredito:** CORREÇÕES NECESSÁRIAS. São dois itens obrigatórios, pequenos. Silhueta, roupa, machado, texturas e as sete ações estão
aprovados: nenhuma animação precisa ser refeita.

### Como foi conferido
Os arquivos finais foram abertos de novo no Blender: os dois `.glb` e os três `.fbx`, todos os quadros de todas as ações. Fotos próprias
em Cycles, com uma face só, como no jogo: parado de frente, costas, lados e a 52°; `attack` a 52° na cheia; `death` a 52° nas duas
versões, por vários lados; gola de perto com a cabeça virada. Godot, Unity, three.js e o site do Mixamo não foram testados.

### Inspeção do modelo
| | Cheia | Leve | `_mixamo.fbx` |
|---|---|---|---|
| Triângulos (limite) | 17 985 (18 000) | 4 980 (5 000) | 17 985 |
| Malhas; materiais; atlas | 1; 1; 2048 | 1; 1; 512 | 1; 1; 2048 |
| Ossos; influências por vértice | 58; 4 | 58; 4 | 52; 4 |
| Altura com cabelo, em T-pose | 1,771 m | 1,766 m | igual à cheia |
| Ações | 7 | 7 | nenhuma, como documentado |
| Problemas do inspetor | nenhum | nenhum | não se aplica |

`.glb` e `.fbx` têm os mesmos nomes de ação, os mesmos quadros e a mesma malha em movimento (diferença até 0,01 mm). Quadros e tempos batem com
o `animacao.md` e com o design. O `_mixamo.fbx` tem a mesma malha, a mesma gola e as mesmas texturas da cheia.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e história | ✅ | gente comum, ferramenta de trabalho, pose de quem barra uma porta; o necromante é o vilão em todos os textos |
| Âncoras do roteiro | ✅ | quase quadrado, velo com mangas enroladas, cunha do pai: as três existem e se veem |
| Leitura a 52° | ✅ | bloco creme com cabeça escura e machado para fora, nas duas versões |
| Costas e lados | ✅ | velo com mechas e volume, cinto que aperta, barra com pregas; nada solto |
| Ar de plástico | ✅ | velo, lã, couro, madeira e ferro se separam sem depender da cor |
| Lâmina | ✅ | clareia e escurece com o ângulo, o fio acende; corpo batido diferente do aço |
| `attack` | ✅ | um golpe só, arco por cima e para baixo; começa e acaba no parado (0,05 mm) e desacelera até 2 mm por quadro |
| `death` | ⚠️ | boa leitura: crava, ajoelha, senta, tomba, larga o machado. Ver "Pontos declarados" |
| Ciclos e pés | ✅ | emendas em 0,00 mm; pé no chão escorrega até 0,2 mm por quadro nas velocidades da tabela |
| Gola com a cabeça virada | ❌ | leve sem fresta; na cheia a pele atravessa o linho (correção 1) |
| Imagens batem com o arquivo | ❌ | duas antigas (correção 2). `preview`, `tpose`, `silhueta`, `rig_teste` e os nove GIFs conferem |
| Documentos entre si | ⚠️ | detalhes velhos (observações 1 a 4) |
| Licenças | ✅ | Poly Haven CC0 com autor, link e data; o resto, do estúdio |
| Dados pessoais | ✅ | nenhum caminho de máquina, endereço ou nome de modelo de IA em texto, imagem, `.glb` ou `.fbx`. Nomes reais, só os créditos das texturas e dos estudos citados |

### Pontos declarados pelo Animador
**Não bloqueiam.**
- **Coxa pela túnica, `death` 37–47:** real, mas curta. A 52° aparecem recortes escuros na barra da túnica nos quadros 36 a 41, piores no 37, vistos
  de trás e do lado direito, e um retângulo no 46, de frente. No tamanho do jogo duram um ou dois quadros e parecem sombra. Só incomoda em câmera
  lenta ou de perto.
- **Cunha 4,9 mm no velo e 12 mm de calça no quadril em repouso:** não se veem a 52°.

### Correções obrigatórias
1. **[Modelador] Na cheia, a pele do pescoço atravessa a gola de linho quando ele vira a cabeça.** `alert`, quadros 32 a 44, lado direito
   do pescoço: duas a três manchas rosadas sobre o linho, a maior de uns 26 × 17 mm; um pouco também no `attack` 13. O `comum/gola.py`
   pula esta versão (`SEM_AJUSTE`), porque só procurava fresta.
   → Recuar a pele escondida pela gola na cheia, só movendo vértices, como na leve. Na mesma passada, fechar o furo de ~7 mm na
   túnica junto da beirada direita do colete, no alto do peito, com um fiapo branco ao lado: vê-se o fundo por ele, até parado. Aplicar
   no `.glb`, no `.fbx` e no `_mixamo.fbx`.
   Conferir: `alert` 33, 38 e 40 e parado, de frente e a 60° pela direita dele, sem pele sobre o linho e sem furo.
   *Importa: médio. A 52° é um ponto rosado; de perto, aparece.*
2. **[Materiais] Duas imagens não mostram o arquivo entregue.** `vistas.png` é da fase de modelagem, com cor e relevo provisórios.
   `materiais.png` tem a leve de antes do acerto da gola.
   → Refazer `materiais.png` a partir dos `.glb` finais, depois da correção 1. Refazer ou apagar `vistas.png`, que nenhum documento cita.

### Observações menores (não bloqueiam)
1. **[Materiais] `materiais.md`:** "Limites" ainda fala de frestas no olho e na gola da leve, já fechadas. A tabela de tamanhos é de antes das
   animações: hoje são 4846 KB (`.glb`), 7498 (`.fbx`), 1172 (`_leve.glb`) e 4074 (`_leve.fbx`).
2. **[Modelador] `modelo.md`:** o desvio do machado diz "10 acima do alvo". No arquivo final, o pé do cabo está em (153, -418, 877) e a palma
   direita em (-411, -452, 1106): cerca de 105 mm para a direita dele, 120 à frente e 3 a 18 **abaixo**. O texto também chama de provisórios cor e
   relevo que já são finais.
3. **[Designer] Tiras do colete:** o design pede duas tiras de couro na frente. Não existem no modelo e não estão nos desvios. O colete lê
   bem sem elas: tirar do `design.md`, do `design.json` e dos prompts.
4. **[Props] `props.md`:** "Não conferido: dedos fechados no cabo" já foi conferido pelo Modelador e pelo Animador.
5. **[Animador] `attack` sem alvo:** se ele erra, o machado para no ar e ele empurra o vazio com o pé, do 19 ao 38. É do roteiro, mas vale uma
   linha no `animacao.md`: no erro, saltar do 19 para o 39 com mistura curta.
6. **[Modelador] Túnica, na frente:** duas faixas verticais mudam de tom com borda reta. Visível só de perto.

### Para fechar a rodada 2
Olhar a gola nos quadros da correção 1, rodar o inspetor nas duas versões, comparar o `_mixamo.fbx` com a cheia e abrir as imagens novas.

## Rodada 2 — 2026-12-23

**Veredito:** APROVADO

### Inspeção do modelo
Inspetor sem problemas nas duas versões: 17 985 e 4 980 triângulos, 1,771 e 1,766 m, 58 ossos, até 4 influências, 1 malha, 1 material, atlas de
2048 e 512. `.glb` e `.fbx` iguais em repouso e nas sete ações (até 0,01 mm). `_mixamo.fbx` igual ao `.fbx` em repouso, com 52 ossos.

### Correções da rodada 1
| Item | Status | Observação |
|---|---|---|
| 1. Gola da cheia e furo junto do colete | ✅ | `alert` 33, 38 e 40, `attack` 13 e parado, de frente, dos lados e de costas, nas duas versões: sem pele sobre o linho e sem furo. Nos três arquivos |
| 2. `materiais.png` e `vistas.png` | ✅ | A primeira mostra o arquivo final; a segunda foi apagada |
| Menores: `materiais.md`, `modelo.md`, `attack` sem alvo | ✅ | Textos conferidos com os arquivos |
| Menores: tiras do colete e `props.md` | ⚠️ | Falta o texto, abaixo |
| Menor: faixas de tom na frente da túnica | ⚠️ | Continuam; só de perto. Pode ficar assim |

### Regressão
| Item | Status | Observação |
|---|---|---|
| `idle`, `walk`, `run`, `attack`, `hit`, `alert` | ✅ | Iguais à rodada 1; só mudaram os pontos da gola acertados |
| Ciclos e volta ao parado | ✅ | Emenda de 0,00 mm; `attack`, `hit` e `alert` voltam ao parado (até 0,05 mm) |
| Troca de ação depois da `death` | ✅ | O pano não herda a deformação: diferença 0,0 nas duas versões |
| 52°, parado e `attack` | ✅ | Machado, colete e volta ao parado leem bem nas duas versões |
| 52°, `death` | ⚠️ | A queda lê bem e para parada. A túnica se move com mais calma (pior passo de 278 para 109 mm por quadro). Ver a menor 1 |

### Observações menores (não bloqueiam)
1. **[Animador] Túnica aberta na `death`, quadros 37 a 44.** Quando ele senta, a barra levanta do lado direito dele e na frente, e aparece o
   avesso, que no jogo some (o pano tem uma face só). A 52° são até 110 cm² na cheia (38) e 95 na leve (38), por 0,27 s. Na rodada 1 eram 145 e
   186 no quadro 37, e eu não tinha listado. Melhorou, mas é a menor que mais vale resolver. O `animacao.md` não fala dela.
   → Agora: uma linha no `animacao.md`, depois da linha 36. No jogo, desligar o descarte de faces do material (na Godot, *Cull Mode: Disabled*)
   resolve sem refazer nada. Se houver nova rodada de animação, baixar a barra direita nesses quadros.
2. **[Designer] Tiras do colete:** não foram modeladas e não fazem falta. Só texto:
   - `design.md`, linha 43, última coluna: "2 tiras de couro na frente; cinto" → "cinto".
   - `design.json`, linha 154: apagar `"tiras": {"z": [1300, 1180], "largura": 9},`.
   - `design.json`, linha 201: tirar `, "tiras": "couro"` de `subpartes`.
   - `prompts-imagem.md`, linha 8: "open at the front with two leather ties" → "open at the front, held by the belt".
3. **[Props] `props.md`, linha 58:** "Não conferido: dedos fechados no cabo" → conferido: as duas mãos fecham no cabo.

## Rodada 3 — 2026-12-24: `attack` de combate e `work-loop`

**Veredito:** CORREÇÕES NECESSÁRIAS. O golpe está bom; os braços, não.

> **Aviso sobre os números de quadro desta rodada** (acrescentado em 24/12). Os quadros citados para **braços, punhos e mãos** saíram deslocados, por erro das
> minhas ferramentas. O defeito e a correção continuam valendo; o quadro, não. Os tirados das folhas de perto estão um a menos (o 12 é o 13). Os da régua
> foram lidos a 24 quadros por segundo em vez de 30: o real é (número − 1) × 1,25 + 1 (o 9 é o 11). Para achar o lugar certo, vale a tabela
> de braços do `animacao.md`. O quadro da menor, na leve, está certo.

### O que mudou nos arquivos
Comparado com a versão aprovada, antes do commit `10917e2`, nos `.glb` da cheia e da leve: malha, UV, pesos, imagens, material e esqueleto **idênticos**; as outras
seis ações, diferença 0,0; o `attack` antigo é o `work-loop`, diferença 0,0. `.fbx` igual ao `.glb` nas oito ações, até 0,01 mm. Inspetor sem problemas
nas duas versões. O `attack` novo começa e acaba no parado (0,02 mm), e a arma não atravessa corpo nem roupa em nenhum quadro.

### Checklist
| Item | Status | Observação |
|---|---|---|
| `attack` como golpe | ✅ | Lê como machadada a 52° e de frente: sobe atrás do ombro, passo, desce em diagonal do ombro ao peito, volta à guarda |
| `attack`, mãos e punhos | ❌ | Correção 2 |
| `work-loop` e `death`, mãos | ❌ | Correção 3 |
| `idle-loop`, `walk-loop`, `run-loop`, `hit`, braços | ✅ | Ombro, cotovelo, punho e dedos parecem de gente |

Folhas de perto, do quadril para cima, 400 px, de frente e a 45°, na cheia (a leve tem os mesmos ossos): `attack`, `hit` e `run-loop` a cada 3
quadros; `work-loop` e `death` (até o 27) a cada 4; `walk-loop` a cada 9; `idle-loop`, um. As juntas foram medidas em **todos** os quadros com `comum/bracos.py`. O `alert`
não foi julgado: vai ser refeito.

### Correções obrigatórias
1. **[Animador] O antebraço esquerdo gira para o lado contrário da mão** (código comum, vale para todos os camponeses). Em
   `camponeses/comum/animacao.py`, linha 545, `por_braco` usa `-s * self.PRONA * r["torce"]`. No braço direito (`s = -1`) o sinal sai certo; no
   esquerdo sai trocado: em vez de o antebraço assumir metade da torção, o punho fica com uma vez e meia. Medido aqui: 105 de
   105 quadros trocados na esquerda, 0 de 331 na direita.
   → Usar `self.PRONA * r["torce"]` nos dois lados e resolver de novo as ações. A mão e a arma não saem do lugar: só a pele do antebraço muda.
   Conferir: em todos os quadros com o antebraço girado, `ForeArm` e `Hand` giram para o mesmo lado, nos dois braços.
2. **[Animador] No `attack`, do 10 ao 26, as mãos carregam o machado em vez de segurar.** A palma esquerda vira para cima de um quadro para o outro (63° do 9
   para o 10) e fica assim no golpe e na parada: torcida até 120° e dobrada 60°, como punho quebrado. A direita também vai de palma para cima, e do 22
   ao 29 os dedos se abrem.
   → Mãos por cima do cabo, polegar fechado, e a virada do punho espalhada por vários quadros. Conferir nas folhas de frente e a 45°, do 9 ao 30: nenhuma palma à
   vista, nenhum salto de mais de 30° por quadro no punho.
3. **[Animador] O mesmo no `work-loop` e na `death`.** `work-loop`, 15 a 40: as duas palmas para cima (torção de 112°; salto de 78° no 14). `death`, 6 a 13: punhos dobrados
   de lado, 55° no esquerdo e 42° no direito (limite 32), e mão esquerda espalmada no cabo.
   → Mesma pega do `attack` corrigido. O `work-loop` pode ficar por último, pela prioridade do pedido.
   Já existia nas rodadas 1 e 2, e eu aprovei sem olhar as mãos de perto.

### Observação menor (não bloqueia)
- **[Animador] Leve, `attack` 11 a 24 e `work-loop`:** entre o velo e a túnica, abaixo do cinto e à esquerda dele, abre uma fresta escura de uns 2 × 3 cm. Só de perto.
