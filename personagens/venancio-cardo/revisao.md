# Venâncio Cardo — Revisão

## Rodada 5 — 2026-12-22

**Veredito:** APROVADO. Os 10 itens obrigatórios da rodada 4 estão resolvidos, as 10 animações passam de frente e de costas, e os
6 kits passam. Não sobrou nenhuma correção obrigatória.

### Inspeção do modelo
| Item | Medido |
|---|---|
| Problemas do inspetor | nenhum |
| Altura do corpo | 1,72 m (alvo 1,72 m) |
| Triângulos | 95 176 de 100 000: roupa 41 355, corpo 15 288, cajado 14 309, acessórios 12 275, armadura 11 949 |
| Rig | 91 ossos; máx. 4 influências; 0 vértices sem peso |
| Personagem com kit completo | 103 034 (nível 1) a 107 506 (nível 4) triângulos; limite de 110 000 |
| Emenda com o parado | 0,0 mm no fim de `attack`, `cast`, `summon`, `hit`, `turn_l` e `turn_r`, em todos os ossos |
| Perna fora da saia | 0 vértices em `idle-loop`, `walk-loop`, `run-loop` e `turn_r` |
| Cajado × roupa, todos os quadros das 10 ações | não cruza capuz, mozeta nem escapulário; encosta na barra da saia em `hit` 7–8 e `summon` 38–39, sem aparecer na imagem |
| Cajado × chão | no máximo 6 mm abaixo, no `death` |
| Armas dos níveis 1 a 6 | nas 10 ações, só encostam na saia, no `hit` 8 (níveis 2, 4 e 5); nunca cruzam capuz, máscara, ombreira ou peça da cintura |

Nas armas dos kits, `attack` e `run-loop` foram medidos quadro a quadro; as outras ações, com passo de 2 a 8 quadros.

### Os 10 itens da rodada 4
| # | Item | Status | O que foi visto ou medido |
|---|---|---|---|
| 1 | Faixa de linho do braço | ✅ | Anel fechado, com trama e nó encostado, vista em três ângulos. Cobre a divisa entre manga e necrose. |
| 2 | Arreio dos kits 2 a 5 | ✅ | As tiras entram sob a peça ou são rebitadas nela. Vão entre malhas: 1,4 mm no nível 2, 4,2 no 3, 2,4 no 4 e 4,7 no 5, coberto pela sobreposição. |
| 3 | Bordado do rodapé | ✅ | Frente (7 lápides) e costas (5) retas, com folga até a moldura. |
| 4 | Borda da saia na cintura | ✅ | A serra sumiu: a túnica entra lisa atrás da corda, dos dois lados e atrás. |
| 5 | Caminhos da máquina nos arquivos | ✅ | Nenhum nos `.glb`, `.fbx`, `.png` e `.gif` atuais, kits incluídos. O histórico do git não foi reescrito. |
| 6 | Citação de outro projeto | ✅ | Nenhuma ocorrência. |
| 7 | `preview.png` com os olhos | ✅ | Os dois aparecem acesos. |
| 8 | `modelo.md` | ✅ | Números e tabela de malhas batem com o inspetor. |
| 9 | Promessa da `fala` | ✅ | Saiu dos três arquivos. |
| 10 | Especificações | ✅ | `cajado.md`, `armadura-v3.md`, `kits.md` e `design.json` batem com o modelo. |

### Checklist
| Item | Status | Observação |
|---|---|---|
| Necromante medieval reconhecível | ✅ | Capuz fundo, olhos acesos, crânio na curva de vértebras, coluna nas costas e livro com runa. |
| Sem cara de plástico | ✅ | Pano com trama e pesponto; osso, couro, ferro e ouro se separam, também nos kits. |
| Costas | ✅ | Capuz redondo com costura até a borda, coluna no eixo, rodapé reto e cintura limpa. |
| Capuz sem cauda, capa curta, sem almas, cajado refeito | ✅ | Conferidos de todos os lados. |
| Kits: só peças trocam | ✅ | A roupa vem sempre do `corpo.glb`. |
| Kits: cada nível se distingue na câmera do jogo | ✅ | Fila dos 7 níveis a ~150 px, de frente, de costas e de lado: osso, castanho, ferro com velas, aço, ouro, verde-água e violeta. |
| Kits: acabamento | ✅ | Peitos presos, penas do nível 3 em leque, costelas do nível 6 deitadas ao longo do aro, botas lisas com metal e sola separados. |
| Kits: misturas | ✅ | Mais 2 misturas com peças dos 6 níveis, no andar, de frente e de costas: nada solto nem atravessado à vista. |
| Licenças | ✅ | A base do MakeHuman (CC0) entrou no `licencas.md`. |

### Animações
| Ação | Status | Observação |
|---|---|---|
| `idle-loop` | ✅ | Respira sem mexer o cajado. |
| `walk-loop`, `run-loop` | ✅ | Pés e saia coerentes; o cajado não toca o corpo. |
| `attack` | ✅ | Carga, martelada por cima, impacto e volta contínua ao parado. O giro é rápido (cerca de 3 quadros) e lê como golpe. Medido também entre os quadros: não toca a roupa. |
| `cast`, `summon` | ✅ | Gestos distintos entre si. A mão esquerda não atravessa rosto nem peito. |
| `hit` | ✅ | O cajado fica plantado e o corpo dobra em volta dele. |
| `turn_l`, `turn_r` | ✅ | O cajado contorna a saia sem entrar nela. |
| `death` | ✅ | Apoia-se no cajado, ajoelha, cede e cai. A sequência se entende dos quatro lados na câmera do jogo. |

### Defeitos conhecidos do `animacao.md`
Conferidos na câmera do jogo (33° de cima, ~150 px) ou, quando indicado, de perto. **Nenhum se nota; nenhum vira obrigatório.**
- **Manga esquerda sob o escapulário:** não se distingue em `cast`, `hit` e `turn_l`, vistos de 2 a 3 lados. O `death` 51–56 foi olhado de
  perto e também não mostra defeito. De perto, no `cast`, a manga só parece passar por trás da mozeta. O `turn_r` (3 mm) não foi olhado nesse quadro.
- **`death` no chão, corrente e manga:** ficam sob o corpo.
- **Tinteiro na perna, no andar e no correr:** acontece por baixo do pano.
- **Lâmina da ombreira no `walk-loop` 19:** nem de perto parece defeito; lê como lâmina encostada na capa.

### Limites conhecidos, aceitos
- No `rig_teste.png` a coxa a 75° fura a saia e o escapulário. Nenhuma ação chega lá.
- Na câmera do jogo os olhos dele somem sob o capuz. A leitura fica com o cajado e as costas.

### Ideias futuras (opcionais)
- **[Animador] `death` 73–75:** por uns 3 quadros a frente da saia se amassa contra o chão e a barra fica recortada. Só se vê de perto.
- **[Modelador] Nuca do nível 6:** melhorou muito, mas as seis costelas ainda lembram um inseto. Encurtar o par do meio ajudaria.
- **[Animador] `run-loop`:** a arma passa a 18 mm do capuz e a 23 mm da ombreira do nível 6. A regra do `kits.json` é 30.
- **[Animador] Terço no `cast`:** o fio some dentro da manga entre os quadros 16 e 20. Só se vê de perto.
- **[Modelador] `modelo.md`, "Pendências":** a lista é de tarefas já feitas. Pode sair.

## Histórico
- **Rodada 1** (21/12): interrompida pela troca do estilo de primitivas para humano realista. Sem revisão gravada.
- **Rodada 2** (21/12): rejeitada pelo usuário antes da revisão, porque não parecia um necromante.
- **Rodada 3** (21/12): modelo aprovado; correção de documentação, resolvida.
- **Rodada 4** (22/12): aprovado com ressalvas, com pano, capuz, capa, cajado, armadura e animações novos e a entrada dos 6 kits.
  Dez itens obrigatórios, todos resolvidos na rodada 5.

## Versão leve, kits 0 a 3 — 2026-12-24

**Veredito:** CORREÇÕES NECESSÁRIAS (uma peça: `arma_t2`)

O corpo e as outras 21 peças são fiéis à cheia e servem ao jogo. A arma do nível 2 ficou para trás: durante esta revisão a cheia passou a ter sete velas
(commit `97b5e3e`) e a leve continua com cinco. O `corpo.glb` da leve também foi trocado no meio (21:57); medi e olhei de novo, e está bom.

### Limites
| Item | Status | Observação |
|---|---|---|
| Triângulos | ✅ | Corpo 16 250. Kits inteiros: 26 966, 29 866, 29 847 e 29 711. Pior mistura: 29 916 |
| Draws e materiais | ✅ | 1 malha e 1 material por arquivo; 7 draws com tudo vestido |
| Esqueleto | ✅ | 91 ossos, mesma ordem, hierarquia, T-pose e amarração; pesos somam 1, até 4 por ponto |
| Ações do `corpo.glb` | ✅ | As 10, com valores iguais aos da cheia |
| Nomes | ✅ | Arquivos e malhas das peças iguais. No corpo a malha chama-se `corpo`; na cheia, `corpo.001` |
| Caminhos de máquina | ✅ | Nenhum |

### Fidelidade
| Item | Status | Observação |
|---|---|---|
| Kits 0, 1 e 3 a 52°, 45°, de costas e de perto | ✅ | Mesma silhueta, cor, metal, luz da runa e dos olhos. Costura, barra e pesponto ficam |
| Kit 2 | ❌ | Correção 1. Coroa, ombreiras, braços, pernas e pés estão bons |
| Misturas (duas, com peças dos níveis 0 a 3) | ✅ | Nenhuma fresta nova entre peças de níveis diferentes, nada solto |
| Ações pedidas, as nove | ✅ | Nenhum buraco nem peça a furar o pano que a cheia não tenha. Pano, manga e escapulário dobram igual |
| Avesso | ✅ | Escuro no capuz, na manga e sob a saia, também na `death` vista rente ao chão. Nenhuma mancha clara |

**Como olhei.** Cheia e leve lado a lado, mesma luz e câmera: 16 pares parados, 16 em ação, 16 de perto e 6 de confirmação com o corpo novo. Além disso, medi a
diferença de profundidade, contorno e cor entre as duas nas nove ações e no `idle-loop`, de seis lados, a cada 4 a 7 quadros, nos quatro kits e numa mistura.
Fora do castiçal, o maior afundamento é de 1 cm² e o contorno não muda em nenhuma mancha de mais de 1 cm. Não testei dentro da engine.

### Correções
1. **[Modelador] `arma_t2.glb` da leve tem 5 velas e a cheia tem 7.** A armação também é mais estreita, e a diferença vê-se a 52°. A tabela de velas do `LEIA.md` já é a de
   sete: o jogo acenderia chamas no ar. → `python3 kits/leve.py --nivel 2 --encaixes arma`. Conferir: sete velas nas posições da tabela, até 3 950 triângulos.

### Observações menores (não bloqueiam)
- **[Modelador] `LEIA.md`, "Leve":** com o corpo novo, o teto do corpo e a pior mistura mudaram (16 210 → 16 250; 29 850 → 29 916). Sobram 84 triângulos.
- De muito perto, a trama do pano some, como o `modelo.md` avisa. Em troca, a leve não mostra os riscos claros na manga nem a dobra escura na barra (`attack_2` 22)
  que a cheia mostra.

## Versão leve, kits 4 a 6 — 2026-12-24

**Veredito:** APROVADO

Os níveis 4 a 6 e o castiçal de sete velas são fiéis à cheia e servem ao jogo. A correção da seção anterior (`arma_t2` com cinco velas) está resolvida. O `corpo.glb`
também mudou neste commit (`893dea1`); conferi-o de novo e continua bom. Há dois defeitos pequenos nas cabeças das armas 4 e 5, só visíveis de perto.

### Limites
| Item | Status | Observação |
|---|---|---|
| Triângulos | ✅ | Kits 4, 5 e 6: 29 854, 29 797 e 29 812. Kit 2 com o castiçal novo: 29 845. Pior mistura dos sete níveis: 29 916 |
| Draws e materiais | ✅ | 1 malha e 1 material por arquivo; 7 draws com tudo vestido |
| Esqueleto e nomes | ✅ | 91 ossos, mesma ordem, hierarquia e T-pose; pesos somam 1; nomes iguais; nenhum caminho de máquina |
| Ações do `corpo.glb` | ✅ | As 10, com valores iguais aos da cheia |

### Fidelidade
| Item | Status | Observação |
|---|---|---|
| Pavios do `arma_t2` | ✅ | Sete velas. A ponta de cada pavio fica a menos de 2 mm do ponto da tabela do `LEIA.md`, 0,2 mm na altura, na leve e na cheia |
| Brilho dos níveis 5 e 6 | ✅ | Cristais, letreiros e garras acendem nos mesmos lugares, a 52° e de perto; o letreiro lê-se igual. A soma da luz fica até 7% abaixo no nível 5 e até 9% no 6 |
| Kits 4, 5 e 6 a 52°, de costas e de perto | ✅ | Mesma silhueta, cor e metal. Exceções de perto: observações 1 e 2 |
| Misturas 6-0-5-1-4-2, 4-6-5-0-3-6 e 2-4-6-6-1-5 | ✅ | Ordem: cabeça, peito, braços, pernas, pés, arma. Nenhuma fresta nova, nada solto |
| Ações do corpo e as quatro novas pedidas | ✅ | Nenhum buraco nem peça a furar o pano que a cheia não tenha |
| Avesso | ✅ | Nenhuma mancha clara, também na `death` |

**Como olhei.** Cheia e leve lado a lado, mesma luz e câmera: 12 pares de corpo inteiro (kits e misturas), 22 de perto e 2 de confirmação em ação. Além disso, medi a diferença de
profundidade, contorno e cor, de seis lados, a cada 6 a 8 quadros. As 14 ações foram cobertas, mas nem todas em todos os kits: as quatro novas foram medidas no kit 5 e em
duas misturas. O maior afundamento é de 0,6 cm² e o contorno não muda em nenhuma mancha de 2 cm. O brilho foi medido em quatro poses, de sete lados. Não testei dentro da engine.

### Observações menores (não bloqueiam)
1. **[Modelador] `arma_t5`:** o arco de prata da frente, sob o letreiro, afundou na caveira. Dele sobram duas lascas soltas acima da testa; na cheia vai inteiro de uma coluna à outra.
2. **[Modelador] `arma_t4`:** o aro dourado da caveira tem um dente de uns 8 mm na beira de baixo, na frente, e ficou amassado em volta.
   A 52°, com o corpo inteiro na tela, nenhum dos dois se vê. Vale corrigir se o jogo mostrar a arma de perto (inventário, seleção). Sobram 84 triângulos na pior mistura:
   os que faltam aqui têm de sair de outra parte da mesma arma.
3. **[Modelador] `LEIA.md`, "Luz dos níveis 5 e 6":** diz "até 5% de diferença"; a 52° medi até 7% no nível 5 e 9% no 6. Não se nota na imagem.
