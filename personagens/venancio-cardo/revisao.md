# Venâncio Cardo — Revisão

## Varinha refeita: `wand_1`, `wand_2`, `*_light-loop` e `drink_run` — 2026-12-25

**Veredito:** APROVADO. Nada a corrigir em nenhum setor. O braço partido da primeira versão já não aparece. Há um ângulo que convém mostrar ao dono do projeto (observação 1).

| Item | Veredito | Porquê |
|---|---|---|
| `wand_1` | **APROVADO** | Ombro, cotovelo, punho e dedos de gente nos 8 lados, também entre as poses fortes. Cotovelo de 120° a 26° e de volta; punho 30° e varinha a 18° do antebraço do princípio ao fim |
| `wand_2` | **APROVADO** | O mesmo: estica até 26° e nunca encrava direito (a versão antiga ia a 2°). De frente é onde se lê pior (observação 1) |
| `idle_light-loop`, `walk_light-loop`, `run_light-loop` | **APROVADO** | Guarda natural dos 8 lados: cotovelo em baixo, mão à frente do ombro, varinha a continuar o antebraço. Emenda do ciclo 0,0 mm |
| Emendas | **APROVADO** | Com a guarda, 0,001 mm no começo e no fim. 1→2 e 2→1 a 0,35 s, vistas a meio da mistura: o braço passa sem dobrar ao contrário |
| `drink_run` | **APROVADO** | A correção pedida está feita: cotovelo em baixo e junto do corpo, a 0° e a ±20°. O braço desce 0,86 a 0,91 do q 5 ao 14 (pedia-se 0,6). Bem com o cajado e a Foice, que fica a 190 mm ou mais do chão |
| `drink` por cima dos três `*_light` | **APROVADO** | O frasco chega à boca nos três, a varinha fica quieta do outro lado |
| Peça da Varinha, cheia e leve | **APROVADO** | Só rodou: 42,0° em volta da pega, resto de 0,0001 mm. UV, pesos, índices, imagens e material iguais. Os cinco dedos fecham no cabo |
| Outras 19 ações do ficheiro | **IGUAIS** | Diferença 0 em todas as chaves, contra o commit 190f309 |
| `inspecionar_glb.py` | **sem problemas** | 95 176 triângulos, 1,72 m, 91 ossos |

### Conferido
| Ponto | Resultado |
|---|---|
| Tempos | `wand_1` 0,70 s, `wand_2` 0,75 s. A 0,12 s o cotovelo já vai a 34° e 35°, a abrir; de 0,17 a 0,23 s segura; a 0,35 s a volta já começou |
| Máscara (`Spine`) | As pernas e a barra seguem o ciclo sem tranco, em 4 fases do passo |
| Pés | A andar e a correr são os do `walk-loop` e do `run-loop` (0,0 mm); parado não mexem |
| Ponto do tiro | Está na ponta: 13 mm à frente do fim da peça e 18 mm do vértice mais próximo. A 11 mm por pixel são 1 a 2 pixels |
| Varinha em `hit`, `dash` e `death`, a 11 mm por pixel | O indicador no cabo **não se nota**. Os 12 mm da ponta no chão **também não**. Com os dedos do `idle_light-loop` por cima, como manda o `animacao.md`, a mão fecha bem nas três, mesmo de perto |
| Cantinho da manga esquerda | A malha **é antiga** (é o corte da ponta da manga, já descrito na secção seguinte). O que é novo é ver-se na guarda: o cotovelo esquerdo mudou 18 a 23 cm e vira a boca da manga para a câmera. De perto, a 90° e quase ao nível do chão, vê-se a abertura; a 42° e no tamanho do jogo **não se nota** |

### Observações (não bloqueiam)
1. **[Animador] Braço para baixo no ecrã.** A câmera olha de 42°: braço estendido na direção dela desenha-se para baixo. Acontece na `wand_2` vista de 0° a −20°, de 0,08 a 0,37 s, e na `wand_1` a −45°, de 0,15 a 0,37 s. A mão fica à altura
   da cinta e a varinha aponta para os pés, embora no espaço a mão esteja, parado, só 7 a 11 cm abaixo do ombro. Não parece partido: a linha do ombro à ponta é contínua, e é para ali que o tiro vai. A `staff_bolt`, já aprovada, faz o mesmo. Mas é
   parecido com a queixa antiga: **mostrar ao dono a `wand_2` de frente, em movimento e com a bola**, antes de a dar por fechada.
2. **[Animador] `dash` com a Varinha:** do q 4 ao 13 a varinha faz 66 a 83° com o antebraço, à altura da anca. Vê-se a −45° e a −90°, durante 0,3 s, com o corpo todo baixo. Lê-se como corrida rasteira, não como defeito. Uma `dash` de arma curta resolvia.
3. A 45° e a 90° o ombro direito fica atrás do capuz e o braço parece nascer dele. É da postura curvada, igual em todas as ações.

**Vi em imagem** (42° com a lente do jogo, e de perto a 15, 20 e 30°): os dois tiros no parado dos 8 lados; a andar a 0° e −45° em 4 fases; a correr dos 8 lados em 2 fases; kits 0, 1, 3, 6 e 1b a andar; as cadeias 1→2 (parado e a correr) e 2→1 (parado e a andar);
a guarda dos 8 lados; `drink`, `drink_run`, `hit`, `dash`, `death` e a manga.
**Só medi:** tempos, ângulos do braço, emendas, pés, ponto do tiro, igualdade das outras ações e da peça, altura da Foice ao chão.
**Não verifiquei:** as folgas em milímetros do `animacao.md` e do `LEIA.md` (nas imagens nada se atravessa); os tiros a andar de lado e de costas; kits 2, 4 e 5; `drink_run` com outros cajados e kits; engine nenhuma.

## Beber, tiro do cajado, Varinha, Livro proibido e frasco — 2026-12-25

**Veredito do lote:** CORREÇÕES NECESSÁRIAS, uma só: o braço direito da `drink_run`. O resto está aprovado. A `wand_1` e a `wand_2` saíram desta ronda e não têm veredito.

| Item | Veredito | Porquê |
|---|---|---|
| `drink` | **APROVADO** | Lê-se dos 8 lados e a cerca de 50 px de altura: a cabeça vai atrás, a cara aparece e o vermelho sobe à boca. Ombro, cotovelo e punho naturais |
| `drink_run` | **CORRIGIR** | O braço esquerdo está certo. O direito, visto de frente, parece pendurado (correção 1) |
| `staff_bolt` | **APROVADO** | Tiro para a frente dos 8 lados: recua, o corpo entra atrás do cajado, estica e segura. De frente é onde se lê pior, mas a cabeça do cajado desce e o tronco avança. O cotovelo fica sempre abaixo do ombro |
| Outras 19 ações do ficheiro | **IGUAIS** | Comparadas com os três commits anteriores: diferença 0 em todos os ossos. `corpo.glb` sem mudança |
| Varinha, modelo (cheia e leve) | **APROVADO** | É a A da prancha: espiral, conta com redemoinho, espigão, pega e os dois nós em baixo. A conta e a ponta leem-se a 42° |
| Livro proibido, modelo (cheia e leve) | **APROVADO** | É o B: costelas numa página, texto na outra, dobra acesa, cantoneiras, dois fechos, corrente e bossa. Visto na mão com as ações de rascunho, dos 8 lados. Continua fora do jogo até ter ações próprias |
| Frasco (cheio, leve, aberto) e ícones | **APROVADO** | É o A. Na mão e no cinto vê-se bem a 42°; o ícone de 96 lê-se |

### Correção
1. **[Animador] `drink_run`, braço direito, q 4 a 15, vista de frente (0°) e até 20° para cada lado, a 42°.** O cotovelo abre até quase à altura do ombro e o antebraço cai a direito dele, como um braço de espantalho
   preso ao cajado. Vê-se em todas as fases que olhei, com os kits 0 e 3. De lado e de trás está bem. Medido (1 = para baixo a prumo): o braço desce só 0,09 a 0,30, contra 0,65 a 0,76 no `run-loop` e 0,72 a 0,99 na `staff_bolt`.
   → Cotovelo em baixo e junto do corpo, com a mão à frente dele, como na `staff_bolt` q 7 a 9. **Conferir:** o braço desce 0,6 ou mais do q 5 ao 14, em 4 fases do passo; a 0° e a ±20° vê-se o cotovelo abaixo da ombreira;
   nada se atravessa com os cajados 0, 3 e 6 e a Foice. Ficheiro: `acoes/venancio_acoes.glb`, só esta ação.

### Pontos que o Animador levantou
| Ponto | Decisão |
|---|---|
| Fenda na axila, `staff_bolt` q 13 a 17 | **Fica.** De perto é um rasgo preto de uns 3 cm; a 11 mm por pixel são 1 a 2 pixels, a −90° e a −120° |
| Dedos dentro do vidro, `drink` | **Fica.** Nem a cerca de 1 mm por pixel se nota: parecem pousados no bojo |
| Tronco da `wand_2`, ombreira amarrotada, mão tapada a 135° e 180° | Sem decisão: as duas ações vão mudar. Voltar a olhar na nova versão |

### Observações (não bloqueiam)
1. **[Animador] Para refazer as `wand_*`:** o cotovelo passa de cerca de 104° (`wand_1`) e 86° (`wand_2`) de dobra para 17° em 0,06 s e fica quase direito até aos 0,30 s, com o punho quebrado 30 a 55°. É a causa provável do "braço partido".
2. **[Animador] Ações do Livro:** no rascunho, o braço direito vai esticado para o lado, com a mão caída. Visto a 45° e a 90° arrisca a mesma queixa.
3. **[Animador]** Na `drink`, a nuca abre um furinho de 1 a 2 cm entre o capuz e a mozeta, q 8 a 12, visto a 60° e a −120°. No jogo são 1 a 2 pixels.
4. **[Modelador]** Frasco leve: uma lasca vermelha de vidro atravessa as garras de ferro, junto do rebite. Só de muito perto.
5. A fenda na ponta da manga esquerda, que a `drink` mostra a −45°, é o corte de 9 cm do desenho. Não é defeito.
6. **Frasco no cinto:** não toca em nada nas ações que medi. O mais justo é a mão esquerda, a 24 mm, na `shovel_smash` q 22; no `run-loop` a mão direita passa a 48 mm.

**Como olhei.** Folhas próprias a 42° com a lente do jogo, 8 lados, no tamanho do jogo e de perto; kits 0, 3 e 6, versão leve e cheia; frasco verdadeiro na mão. `drink` por cima de `idle-loop`, `walk-loop`, `walk_light-loop` e
`run_light-loop`; `drink_run` em 4 fases, com cajado e Foice. Folgas do frasco no cinto por computador, na leve, quadro a quadro, 24 ações.
**Não verifiquei:** kits 1, 2, 4, 5 e Do Claustro em imagem; as folgas do `animacao.md`, que não voltei a medir (na imagem nada se atravessa); frasco no cinto em `walk-loop`, `walk_light-loop`, `idle_light-loop`, `drink`, `breath`,
`summon`, `turn_l` e `turn_r`; engine nenhuma. Usei uma cópia do ficheiro de ações do commit 63171f8.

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

## Linha Do Claustro — 2026-12-25

**Veredito:** CORREÇÕES NECESSÁRIAS (duas peças na `death`, Barra e Sandálias, e uma frase sobre a carta)

Coifa, Cilício, Mangas, Vara e os seis níveis estão aprovados. O desenho foi seguido de perto e as duas famílias misturam-se bem. O que falta aparece na queda.

### Limites
| Item | Status | Observação |
|---|---|---|
| Triângulos, leve | ✅ | Linha vestida 29 714; pior mistura das duas famílias 29 916, em 7 draws; com a carta 29 990, em 8. Todas as peças dentro do teto. Iguais aos do `LEIA.md` |
| Arquivos, cheia e leve | ✅ | 1 malha e 1 material cada; 91 ossos, mesma ordem, hierarquia e T-pose do corpo; pesos somam 1, até 4 por ponto; nenhum caminho de máquina |
| Imagens dos níveis | ✅ | As 73, no tamanho da textura da peça. O nível 1 é igual à do `.glb`. No `orm`, metal no azul e rugosidade no verde, como escrito |

### Desenho
| Item | Status | Observação |
|---|---|---|
| Peças e âncoras | ✅ | Quatro anéis de cima: touca clara, gola preta, hábito, barra clara. Boca atada, 14 selos, 41 nós (21 à esquerda, 20 à direita), risco aceso só na Vara |
| Níveis 1 a 6, montados por mim a partir do `LEIA.md` | ✅ | Cor sRGB, `orm`, luz do Cilício só no 5 e no 6 e luz da Vara com as cores e forças da tabela. Nada sai trocado nem aceso a mais |
| A 64 px, a cores e em cinza | ✅ | Os seis distinguem-se entre si e do mesmo nível da família 1. O ouro da Barra não parece palha |
| Leve × cheia, parada | ✅ | Mesma forma, cor e dobra |

### Em movimento
| Item | Status | Observação |
|---|---|---|
| Coifa, Cilício, Mangas e Vara nas 26 ações | ✅ | Nada fura. A gola dobra com a mozeta. A Vara não toca o corpo, fora as mãos |
| Barra na `death` | ❌ | Correção 1. Nas outras 25 ações está limpa |
| Sandálias na `death` | ❌ | Correção 2. Nas outras 25 ações estão limpas |
| Misturas com os kits 0 a 6 | ✅ | Peças vizinhas cruzadas uma a uma, nas 26 ações. Os poucos contatos ficam debaixo da manga ou são do tipo que a família 1 já tem |
| Carta sobre os peitos | ❌ | Correção 3. Com o Cilício está bem |

### Retoques da rodada anterior
| Item | Status | Observação |
|---|---|---|
| `arma_t5`, arco de prata | ✅ | Inteiro, de coluna a coluna |
| `arma_t4`, aro dourado | ✅ | Sem o dente e sem o amassado |
| `LEIA.md`, luz | ✅ | Diz 9% |

**Como olhei.** Renders próprios a 52°, 45° e de perto, de frente, de lado e de costas. Medi por computador, de sete lados, onde o corpo aparece através de cada peça: a cada 6 quadros na leve e 9 na cheia, nas 26 ações.
Na `death` medi de 2 em 2 ou de 3 em 3. As misturas foram cruzadas na leve, a cada 6 quadros. Não testei na engine. Os furos do corpo no ombro e na nuca, já conhecidos, não contaram.

### Correções
1. **[Modelador] `pernas_t1b.glb`: a saia fura a Barra na `death`.** Na leve, uma prega escura corta a faixa clara de lado a lado, à esquerda dele, junto do livro: 30 a 81 cm² vistos a 52°, do quadro 52 ao 70 (1,7 a 2,3 s), pior no 68. Volta
   no 74 a 76, com 58. Na cheia o corte existe e é menor (até 37 no 68 e 45 no 76). O `LEIA.md` e o `modelo.md` não o dizem. → Afastar mais a faixa ali ou dar-lhe a dobra da saia. Conferir: `death` 52 a 76, de frente e de costas a 52°,
   sem prega a atravessar a faixa; menos de 10 cm² na leve. A pose final já está limpa.
2. **[Modelador] `pes_t1b.glb`: a sola fura a saia na `death`.** Uma cunha clara sai do pano atrás, à esquerda do escapulário, do 52 ao 67 (1,7 a 2,2 s), nas duas versões: até 14 cm² na cheia e 11 na leve. As botas da família 1 que comparei (0, 1 e 6) não o
   fazem. → Recolher a beira da sola, que sai 14 mm da bota, ou só o canto que fura. Conferir: `death` 37 a 82, de costas a 52°, abaixo de 1 cm².
3. **[Modelador] `LEIA.md`, "Segunda família": a carta não serve "por cima de qualquer peito".** Ela cai em cima do pingente dos peitos 1 a 6 e é atravessada por ele; no 6 as garras rasgam-na. → Escrever que só se usa com o Cilício (e com o peito 0, em
   que nada a fura), ou mudá-la de sítio. O desenho só a pede na peça única Carta sem Resposta.

### Observações menores (não bloqueiam)
- **[Modelador]** `LEIA.md` e `modelo.md` chamam-lhe "carta de profissão". O Diretor decidiu que é a carta do bispo, sem resposta.
- **[Designer]** `design-familia-2.md`, linha 7, e o campo `estado` do `.json` ainda dizem que nada foi modelado.
- As Sandálias quase nunca se veem, nem a correr, porque a saia as tapa. O desenho já o avisava: a tela de peças tem de as mostrar.

## Linha Do Claustro, correções — 2026-12-25

**Veredito:** APROVADO. As duas peças que tinham voltado estão resolvidas; a linha fica aprovada inteira.

| Item | Status | Observação |
|---|---|---|
| Barra na `death`, 36 a 74 | ✅ | A prega que cortava a faixa sumiu. Saia por cima da faixa, a 52°, no pior de oito lados: de 78 para 13 cm² na leve e de 32 para 11 na cheia. O que sobra é um fio na beira de cima |
| Barra na `death`, 75 a 77 | ⚠️ | Observação 1 |
| Barra nas outras 25 ações | ✅ | Nenhum furo novo. Na leve, o fio da beira de cima vai até 12 cm² (eram 6): a orla entra uns milímetros debaixo da saia e não se vê |
| Sandálias na `death` | ✅ | A cunha de sola sumiu: de 14 para 0 cm² na cheia e de 12 para 0 na leve. Só no 82 há 1 cm², um quadro. Nas outras ações, 0 |
| Buraco no ombro e na nuca do corpo | ✅ | Fechado nos três momentos, cheia e leve. Fica um ponto na nuca da leve no `burst` e duas dobras escuras pequenas no ombro, na `death` da cheia |
| Corpo, 26 ações, sem kit e com o kit 4 | ✅ | Nenhum buraco novo; vários antigos fecharam também. Só na leve sem kit, um risco escuro de 6 a 10 cm² na orla da mozeta (`death` 61, `scythe_spin` 9, `attack` 13), que a 52° se confunde com a orla |
| Níveis 3 e 6 mais escuros | ✅ | As zonas claras baixaram 15% e as escuras não mudaram. Os seis níveis distinguem-se a 52°, de frente e de costas, também a 64 px e em cinza. O 3 continua o mais branco |
| O resto dos arquivos | ✅ | Ossos, hierarquia, ações, nomes, materiais, UV, imagens e triângulos iguais aos do commit anterior. Só mudam lugar e pesos de pontos, e 106 e 16 faces do corpo encolhidas |

### Observação menor (não bloqueia)
1. **[Modelador] Barra na `death`, 75 a 77 (2,47 a 2,53 s), cheia e leve, do lado da Vara:** quando a saia vira de um quadro para o outro, o forro escuro tapa um pedaço da faixa e deixa farrapos de palha: 135 cm² na cheia e 153 na leve no 75, 26 e 61 no 77.
   Já era assim e pior (171 e 187). São três quadros, no meio da queda, e a 52° passa por dobra do pano. Mas a tabela do `modelo.md` diz 7 e 27 cm², e só fala do lado do livro → escrever ali este lado e estes números.

**Como olhei.** Medi a `death` quadro a quadro, do 36 ao 90, de oito lados a 52°; as outras 25 ações de 8 em 8 quadros, de quatro lados; o corpo sem kit de 4 em 4 e com o kit 4 de 6 em 6, de onze lados. Antes e depois lado a lado, e renders dos piores casos. Não testei na engine.

## Gadanha — 2026-12-25

**Veredito:** CORREÇÕES NECESSÁRIAS (uma imagem: os níveis 3 e 4 confundem-se)

A malha, os movimentos e os arquivos estão aprovados. Só falta a cor do nível 3.

| Item | Status | Observação |
|---|---|---|
| `attack_1` a `attack_3` e `scythe_spin`, todos os quadros, cheia e leve | ✅ | Lâmina e cabo não cortam corpo, saia, livro nem peça nenhuma. Lâmina a 47 cm ou mais do corpo e a 14 cm ou mais do chão; a ponteira entra 2 mm na `scythe_spin` |
| `idle-loop`, `walk-loop`, `run-loop`, `hit`, `dash`, `turn_l` e `turn_r`, 1 quadro em cada 3 | ✅ | Nada corta. O mais justo é o cabo com a saia: 12 mm no `hit` |
| Seis níveis a 52° e 64 px | ❌ | Correção 1. Os outros quatro distinguem-se bem entre si e destes dois |
| Tabela de imagens do `LEIA.md` | ✅ | Montei os seis níveis por ela: cada um sai como está descrito, e nenhum ficheiro falta |
| Luz | ✅ | Apagada do 1 ao 4. No 5 e no 6 acende só a escrita, com as cores e forças escritas |
| Arquivos | ✅ | 7 673 e 2 335 triângulos, 1 malha, 1 material, 91 ossos na ordem do corpo; 687 KB com os seis níveis. A pior mistura com ela dá 28 345 triângulos na leve |
| Desenho | ✅ | O "7" vazio, as duas pegas, a argola com cunha e corda, o fio claro. Não parece a foice da Morte |
| Licenças e caminhos | ✅ | Pintura do estúdio, CC0, registada. Nenhum caminho de máquina nos `.glb` |

### Correções
1. **[Materiais] `niveis/arma_gadanha_t3_cor.jpg`: o nível 3 parece o 4.** Os dois têm dorso, argola e sino dourados, e visto de cima o dorso é quase tudo o que se vê da lâmina. A 64 px são iguais, parado (cinco lados) e a correr (um lado); só no meio do
   golpe, com a lâmina deitada, se percebe o preto do 4. Em números, a diferença média de cor nos pontos da arma é de 5 a 7 (em 255); o par seguinte mais parecido, 1 e 2, tem 10 a 13. → No nível 3, dorso em aço claro (#D0D6DD), e o latão só na
   argola e no sino. Basta essa imagem: malha, `_orm` e os outros níveis ficam. Conferir: 3 e 4 com diferença de 10 ou mais, parado, de quatro lados, a 52° e 64 px. Acertar a linha 3 da tabela do `LEIA.md`.

### Observações menores (não bloqueiam)
1. **[Modelador] `LEIA.md`, folgas:** na `attack_1` diz 58 e 34 mm; medi 17 na cheia e 24 na leve, no quadro 5 (0,13 s), do cabo à saia. Não toca, mas a menor folga dos golpes é essa, e não os 19 da `scythe_spin`.
2. **[Designer] `design-armas-novas.md`, nível 6:** pede luz nas rachaduras; acende a escrita, e as rachas são pintadas. Fica bem e o `LEIA.md` di-lo; falta acertar o desenho.

**Como olhei.** Cruzamento de malhas e distâncias por computador: leve com os kits 1 a 6 e a linha Do Claustro; cheia com a Do Claustro e, nos quatro golpes, com os kits 4 e 6. As mãos não contaram, porque seguram o cabo. Renders próprios dos seis níveis, parado de
cinco lados e em três ações, e de nove poses de golpe. Usei os arquivos do commit. Não testei na engine.

**Rodada 2 — 2026-12-25: APROVADO.** Nível 3 branco, nível 4 dourado: a 52° e 64 px já não se confundem, parado de seis lados, a correr e no golpe. A diferença média entre os dois subiu de 5 a 7 para 7 a 13; fica abaixo do alvo de 10 em três lados (7,4, 8,2 e 8,9), onde a lâmina ocupa poucos pontos, mas neles a cor muda mais do que entre o 1 e o 2, e o olho separa-os. Do 2 e do 5 o nível 3 difere 14 ou mais.
Desenho e `LEIA.md` acertados. Confirmei o roçar de 0,01 s do cabo na saia entre os quadros 5 e 6 da `attack_1`, que a minha medida por quadros inteiros não via: os cajados `arma_t0` e `arma_t1b` fazem o mesmo, é da ação.

## Matraca — 2026-12-25

**Veredito:** APROVADO. Nada a corrigir no que o jogo usa. Há um erro na luz da versão cheia (observação 1), que hoje ninguém acende.

| Item | Status | Observação |
|---|---|---|
| Malha | ✅ | 3 914 e 1 366 triângulos; sem faces degeneradas nem viradas. Todos os sólidos fechados, fora o couro da pega, na cheia, que tem bordas soltas e não se nota |
| Tábuas, de 0 a 62° | ✅ | Não se cruzam em nenhum dos 12 ângulos medidos. Só se toca o que está dentro da dobradiça. Abaixo de 0 entram uma na outra, como o `LEIA.md` avisa |
| Mão | ✅ | Os dedos fecham na pega como no báculo; o mindinho roça o pomo da cheia 0,4 mm |
| Osso `sec_matraca_1` | ✅ | É o 92.º, filho de `RightHand`. Contra o commit, nos dois `corpo.glb`: malha, pesos, imagens, 10 ações e os 91 ossos de antes são iguais byte a byte |
| `acoes_novas.py anexar` | ✅ | As 26 ações, em 9 instantes cada: as mesmas poses, diferença 0 |
| Kits 1 a 6 e Do Claustro | ✅ | As peças têm os mesmos 91 ossos, na mesma ordem e com as mesmas matrizes: vestem como antes |
| Parado e a andar, a 0, 58 e 62° | ✅ | Nada corta. Mais justo: 25 mm à ombreira do kit 3, aberta, a andar. Bate com o `LEIA.md` |
| Outras ações de hoje, fechada | ✅ | `hit`, `turn_l`, `turn_r`, `dash`, `death`, `summon`, `order` e `cast` também não cortam nada (leve, 1 quadro em 3) |
| Seis níveis | ✅ | Montados pela tabela do `LEIA.md`: as oito imagens existem e cada nível sai como descrito. Fechada, a 52° e 17 mm por ponto, os pares mais parecidos diferem 14 ou mais (em 255); em ícone de 64 px, 18 ou mais |
| V ao abrir | ✅ | Lê-se dos quatro lados. Aberta, por dentro, os níveis 1 a 4 são iguais de propósito: no inventário, mostrá-la **fechada** |
| Luz do 5 e do 6, leve | ✅ | Só nas faces de dentro. Verde-água só no 5 |
| Aspeto | ✅ | Veio na madeira, grão no couro, quina gasta. Não parece plástico |
| Documentos, licença, caminhos | ✅ | Números, pesos (461 KB) e folgas conferem. Registada como CC0. Nenhum caminho de máquina |

### Observações (não bloqueiam)
1. **[Modelador] Luz da cheia de pernas para o ar, `glb/arma_matraca_t1.glb` e também `glb/arma_gadanha_t1.glb`.** A imagem de luz está virada na vertical em relação à cor. Com a força a 0 não se nota, mas quem a acender vê a pega e a tábua de fora a brilhar, e as faces de
   dentro quase apagadas. Na Gadanha escapou-me na revisão anterior. As leves estão certas. → Gravar sem `vira=True` em `matraca.py` (`gerar`) e em `gadanha.py` (o `por_luz` da cheia). Conferir: com força 3, só acende o lado de dentro (na Gadanha, só a escrita).
2. **[Modelador] `LEIA.md`, "fechada não se vê luz nenhuma":** vê-se um fio de 2 a 3 mm na fresta entre as tábuas, de perto. Fica bem; falta dizê-lo.
3. **[Modelador]** Na leve, a imagem de luz chama-se `arma_gadanha_luz`: nome herdado, sem efeito na imagem.
4. **[Materiais]** De muito perto, os cantos de aço e de ouro (3 e 4) mostram o veio da madeira. À distância do jogo não se vê.

**Como olhei.** Leitura direta dos `.glb` e cruzamento de malhas por computador, com os kits 1 a 6 e a Do Claustro: `walk-loop` quadro a quadro na cheia e de 2 em 2 na leve; `idle-loop` de 6 em 6 e de 2 em 2. Renders próprios da leve nos seis níveis, no jogo de quatro lados, em ícone e de perto na mão; da
cheia, só o nível 1.
**Não verifiquei:** os golpes e a corrida próprios, que não existem; a tabela do arco do braço direito; a corrida e os `attack_1` a `attack_3`, que só medi por alto na leve; `osso_na_cena`; refazer a peça ou os níveis com o `matraca.py`; engine nenhuma.

## Foice, ombro do Cilício e ações de arma curta — 2026-12-25

Tudo visto a 42°, a câmera do jogo.

| Item | Veredito | O que trava |
|---|---|---|
| 1. Foice de guerra (`arma_gadanha`) | **APROVADO** | nada |
| 2. Ombro direito do Cilício (`peito_t1b`) | **APROVADO** | nada |
| 3. `idle_light-loop`, `walk_light-loop`, `run_light-loop` | **APROVADO** | nada |

### 1. Foice
| Item | Status | Observação |
|---|---|---|
| É a B que o usuário escolheu? | ✅ | Sim. Meia-lua larga, gancho fechado, calcanhar em bico, esporão, argola e corda. Fio, ponta e esporão passam a 2 mm ou menos das medidas da B; as costas, até 8 mm para fora, que é o nervo. Cada nível é o da prancha |
| Lê-se como foice | ✅ | De frente, de costas, dos dois lados e na diagonal, a 11 mm por ponto. O lado direito é o mais fraco: arco fino, com a ponta a dobrar |
| Seis níveis | ✅ | Os pares mais parecidos diferem 13 (1 e 2, em 255); o 3 e o 4, 20 ou mais |
| Ações permitidas | ✅ | Nas 11, nenhum cruzamento nos quadros que medi. Lâmina e esporão a 247 mm ou mais do corpo e das peças, e a 140 ou mais do chão. Bate com o `LEIA.md` |
| Luz da cheia | ✅ | Direita: só a lâmina acende, nada no cabo nem na pega |

### 2. Ombro direito do Cilício
| Item | Status | Observação |
|---|---|---|
| `attack_2`, `attack_3` | ✅ | A faixa clara que rasgava a pele sumiu, comparada com a peça de antes |
| `shovel_smash`, `death` | ✅ | Pele inteira, cheia e leve, da pose em pé até ao chão |
| `ult_tenebrae` | ✅ | Agora vista em imagem, 12 quadros em cada versão: a pele acompanha o braço aberto e a bainha fica toda por fora |

### 3. Arma curta
| Item | Status | Observação |
|---|---|---|
| Postura | ✅ | Parado sem apoio, a andar curvado, a correr inclinado: é ele, e não parece segurar um cajado |
| Pés | ✅ | Iguais aos do `walk-loop` e do `run-loop`. No contacto andam a 0,60 e perto de 2,40 m/s: não escorregam na velocidade escrita |
| Mãos | ✅ | A direita fecha na pega, punho direito. A esquerda vai solta, sem dedos partidos |
| Saia | ✅ | Segue as pernas, sem furos à vista. Entra 4 mm no chão num quadro da corrida |
| Volta do ciclo | ✅ | O último quadro é o primeiro, 0,0 mm nas três |

### Observações (não bloqueiam)
1. **[Diretor] Morrer com a Foice:** a `death` está fora da lista dela, porque a lâmina entra 0,53 m no chão. O jogo precisa de uma regra para esse momento: sumir com a arma ou trocá-la pelo báculo.
2. **[Designer] Varinha vista do lado esquerdo dele:** o capuz tapa a mão e a metade de baixo da arma, nas três ações. O que sobra parece sair da cabeça. Na Varinha, a ponta tem de se destacar do capuz; ver esta vista antes de aprovar o modelo.
3. **[Animador]** O braço da arma quase não balança a correr. Lê-se como guarda; com a Varinha na mão, voltar a olhar.
4. **[Modelador]** Na `attack_2` fica um risco azul de 2 a 3 cm na pele, em cima do ombro direito. Já lá estava e a 11 mm por ponto não se nota.

**Como olhei.** Folhas grandes da leve em todos os itens e da cheia no ombro; a Foice também com luz de estúdio, parada, com o kit 3. Cruzamentos por computador, por amostra: leve nas 11 ações, com os kits 3 e 6 e a Do Claustro; cheia nos quatro golpes, na corrida e na `dash`.
**Não verifiquei:** a Foice com os kits 1, 2, 4 e 5 por medida; o roçar do cabo na saia entre quadros, na `attack_1`, que o `LEIA.md` já descreve; passagens entre ações; a Varinha, que ainda não existe (usei um cilindro); engine nenhuma.

## Manto de Finados e braço esquerdo nos golpes — 2026-12-26

**Veredito: CORREÇÕES.** Uma obrigatória, em duas ações. As cinco peças do Manto e as seis ações corrigidas passam. Quadros a 30 por segundo, o primeiro é o 1; 0° é a frente e 60° mostra o lado esquerdo dele.

| Item | Status | Observação |
|---|---|---|
| Fiel à prancha A | ✅ | Sino inteiro, arco com a escrita acesa, espinha de osso, abas, punhos, botas e azul: é ela, dos seis lados. Lê-se como pano, com pregas e grão |
| Leitura a 64 px | ✅ | Em chão claro, médio e terroso não se confunde com os níveis 0, 1, 3, 6 nem com a Do Claustro |
| Pano em movimento | ✅ | Todas as ações dos dois ficheiros: não rasga, não estica, não vira, e o capuz por dentro é preto, sem buraco. Só o debrum da romeira falha (observação 2) |
| Morte | ✅ | O arco enterrado não se vê como erro: lê-se como a cabeça deitada, dos seis lados |
| Armas contra o capuz | ❌ | A haste atravessa-o em `shroud` e `pit` (correção 1) |
| Armas contra o manto | ⚠️ | A haste mergulha na beira direita uma vez por passo na `walk-loop` (observação 1). Na `attack` (0,75 s) e na `summon` mal se vê |
| Castiçal no resto | ✅ | `attack_blade`, `dash`, `death`, `drink_run` e `snuff`: roça ou passa à frente da boca um ou dois quadros. Não se nota |
| Foice, Varinha, Grimório | ✅ | Foice só roça. Varinha não toca. O canto do Grimório entra na boca do capuz na `run_light-loop` e lê-se como livro encostado à cara |
| Seis ações corrigidas | ✅ | Braço natural e mão pela abertura, com o Manto e com 0, 1, 3, 6 e Do Claustro; nenhuma manga a furar à vista |
| Força e direção do golpe | ✅ | Só mudaram o braço e a mão esquerdos e o que pende deles. Tronco, pernas, braço direito, arma e tempos são os de antes |
| Cadeia 1, 2, 3 | ✅ | Passagem no quadro 12 sem salto: menos de 0,001 mm e 0,001° em todos os ossos. Distinguem-se: corte para baixo, revés, volta inteira |
| Manga e livro na `dash` | ✅ | Confirmo o autor: entra (quadros 3 a 13), mas parece pousada em cima do livro, a 42° e também a 20° |
| Peças misturadas | ✅ | Capuz do Manto sobre os peitos `t1`, `t3`, `t6` e `t1b`, e as cabeças deles sobre o peito do Manto: sem buracos, em corrida, golpe e `dash` |
| Ficheiros | ✅ | Leve 8 690 triângulos (28 838 com corpo e arma), dentro dos tetos; cheia 25 100. Um material por peça, malhas sem defeito. As 18 ações não corrigidas são iguais bit a bit às do fff3ab3. Nenhum caminho de máquina |
| Licenças | ⚠️ | Falta o Manto em `licencas.md` (observação 3) |

### Correções
1. **[Animador] `acoes/venancio_acoes.glb`, `shroud` e `pit`: a haste fura o capuz do Manto.** Com qualquer arma comprida (0, 1, 2, 3 e 6), não só o castiçal: entra pelo alto do capuz, sai pela boca, e o debrum claro passa por cima dela. Vê-se à distância do jogo.
   - `shroud`, quadros 13 a 24 (0,40 a 0,77 s, a pose segurada), pior no 18: 9 a 14 cm para dentro. De 0°, 60° e 315°.
   - `pit`, quadros 5 e 6 e sobretudo 23 a 31 (0,73 a 1,0 s), pior no 27: cerca de 8 cm. De 0°, 60° e 315°.

   → Nesses quadros, afastar a haste para a frente ou para a direita dele, ou baixar e virar menos a cabeça, cerca de 10 a 15 cm. O capuz está aprovado e não muda. Conferir: nenhum cruzamento da haste com `cabeca_manto_t1` nas duas ações, com as armas 0, 1, 2, 3 e 6; a mão
   direita continua fechada na haste; os kits antigos continuam limpos; começo e fim das ações iguais.

### Observações (não bloqueiam)
1. **[Modelador] `peito_manto_t1`, beira direita.** Na `walk-loop`, quadros 9 a 20 (pior de 14 a 18), de 270° a 330°, o terço de baixo da haste entra no pano a cada passo, também com a Foice. É castanho sobre azul e nota-se pouco, mas a ação repete-se sempre. → Recuar a beira abaixo de 0,90 m de altura, de −115° para −130°, como o `design-manto.md` já previa.
2. **[Modelador] `peito_manto_t1`, romeira atrás do ombro esquerdo.** Com o braço levantado, o manto passa por cima da romeira: a linha clara do debrum interrompe-se e, de perto, a beira fica aos dentes. `run-loop` inteira, `attack_1` 8 a 16, `attack_2` 1 a 14, `scythe_spin` 4 a 24, `dash` 5 a 14; de 60° a 120°, leve e cheia. A corrida é onde mais se vê, sobretudo com uma cabeça de outro kit. → Dar à romeira, nesse troço, os pesos do manto que está por baixo, ou folga.
3. **[Materiais] `licencas.md`:** acrescentar o Manto de Finados (pintura do estúdio em `kits/manto.py`, com `hessian_230` e `fabric_leather_02`, CC0, Poly Haven).
4. **[Modelador] `kits/LEIA.md`, "Folgas das armas":** diz que é o castiçal que entra 26 a 46 mm em `pit` e `shroud`. É a haste de todas as armas compridas, e entra bem mais. Atualizar depois da correção 1.
5. **[Modelador] `glb_leve/cabeca_manto_t1`:** de frente vêem-se dois tracinhos claros dentro da boca, do rosto e do capuz antigo. De perfil, a ponta preta do capuz antigo passa 10 a 15 mm à frente do arco. Na cheia quase não se vê.
6. **[Modelador]** Furos escuros de milímetros na romeira, sobre o ombro direito (`attack_2` 18, `order` 18). Só de perto.

**Como olhei.** Leve, a 42°, lente de 32°, à distância do jogo e de perto. Com o Manto: todas as ações de seis lados, por amostra de quadros, e as seis corrigidas em todos os quadros; `drink`, `drink_run`, `wand_1` e `wand_2` de três a cinco lados, sobre um ciclo cada (`drink` em três). Com 0, 1, 3, 6 e Do Claustro: doze quadros por ação, de quatro lados. Cruzamento das armas com o Manto por computador, em todos os quadros das ações inteiras. Cheia: parada de todos os lados e 18 quadros de 13 ações.
**Não verifiquei:** as seis ações com os outros kits quadro a quadro nem de seis lados; os níveis 2, 4 e 5 da armadura; a Matraca; as parciais noutras fases do ciclo e, por medida, contra as armas; as misturas, além de 12 quadros de `run-loop`, `attack_2`, `attack_3` e `dash`; chão mesmo escuro (o meu saiu cinzento médio); refazer as peças com o `manto.py`; engine nenhuma.

## Da Cova — 2026-12-26

**Veredito: APROVADO.** Nada que se veja no jogo impede o uso. Quadros a 30 por segundo, o primeiro é o 1; 0° é a frente e 60° mostra o lado esquerdo dele.

| Item | Status | Observação |
|---|---|---|
| Fiel à prancha | ✅ | Capuz pregado e cosido, corda cruzada, boca coberta, arreio em X, ganchos, meada, ombreira, nó aceso, tampas, luvas e tamancos: está tudo, na cor e no sítio. Leve e cheia |
| Leitura a 64 px | ✅ | Em chão claro, escuro e terroso não se confunde com 0, 1, 3, 6, Do Claustro nem Manto. De frente mandam as duas tampas acesas; de costas, o capuz castanho e o nó |
| Tampas de caixão | ⚠️ | Assentes na saia em quase tudo. A direita entra no pano na `dash` e na `death` (observação 1) |
| Ganchos das costas | ✅ | Confirmo o autor: na `summon` (quadros 21, 41 e 57, de 150° a 210°) vêem-se inteiros, pousados nas costas. Os −55 mm são erro de medida |
| Meada | ⚠️ | Dobra com a mozeta quando o braço sobe, e com a arma curta fica sempre em bico (observação 2) |
| Luvas e mão no cabo | ✅ | Os dedos fecham na haste e na Varinha. O azul na `attack_2`, quadro 8, é a pele dos dedos e do polegar na beira da luva: não é furo |
| Mãos contra capuz e arreio | ✅ | `ult_white_night` 5, `pit` 26, `run-loop` 10 e `scythe_spin` 18: a mão encosta por baixo do capuz. Não se vê nada a sair do outro lado |
| Capuz quando a cabeça roda | ✅ | `turn_l`, `turn_r`, `hit`, `breath`: roda por cima do arreio sem abrir buraco |
| Castiçal, báculo, Foice, Varinha | ✅ | Por medida, em todos os quadros das ações inteiras, só tocam nas luvas, que é a pega. Na `drink_run` as velas passam à frente do capuz no primeiro quadro; não se nota |
| `shroud` e `pit` | ✅ | Vistas na versão anterior e na nova (3086270). Na nova, a mão toca menos no capuz e nas tiras |
| Misturas | ✅ | Com `t1`, `t3`, `t6`, `t1b` e `manto_t1`, nos dois sentidos, em corrida, golpe, `dash` e magia: sem buracos nem peças a furar à distância do jogo |
| Ficheiros | ✅ | Leve 9 109 triângulos (29 257 com corpo e arma), cheia 25 746, tudo dentro dos tetos e igual ao `LEIA.md`. Um material por peça, quatro ossos por ponto, sem buracos nem caminhos de máquina |
| Licenças | ⚠️ | Falta a linha da Cova (observação 4) |

### Observações (não bloqueiam)
1. **[Modelador] `pernas_cova_t1`, tampa direita.** Na `dash`, quadros 18 a 22, de 300° a 0°, o canto de cima some na saia e a beira fica aos dentes. Na `death`, quadros 41 a 45 e 73, uma prega corta-a ao meio. Tapa até um quinto da frente na `dash` e um quarto na `death`; o `LEIA.md` diz um décimo. A 11 mm por ponto lê-se como tampa meio encoberta. → Mais folga no canto de cima, ou corrigir o número.
2. **[Modelador] `peito_cova_t1`, meada.** Em `idle_light-loop`, `walk_light-loop` e `run_light-loop`, de 60° a 120°, as cordas abrem e descem em bico. O bico é da mozeta do corpo: também está no nível 0 e na Do Claustro. Lê-se como corda frouxa, mas com a Varinha está sempre à vista. O mesmo, mais curto, em `attack` 15, `snuff` 14 e `ult_tenebrae` 18. → Se voltarem à peça, amarrar as cordas umas às outras nos pesos, para o molho dobrar junto.
3. **[Modelador] `peito_cova_t1`, ombreira direita.** Na `run-loop`, de 180° a 330°, o couro estica até duas vezes e meia: o desenho borra e os pregos parecem deitados. Só de perto.
4. **[Materiais] `licencas.md`:** acrescentar a Da Cova (pintura do estúdio em `kits/cova.py` e `conceitos/cova.py`, com `fabric_leather_02`, CC0, Poly Haven).
5. **[Modelador]** Com o `cabeca_manto_t1`, uma ponta da tira aparece no canto de baixo da boca na `ult_tenebrae`, como o `LEIA.md` já diz. Mal se vê.
6. **[Modelador]** O `peito_cova_t1` tem duas faces sem área. Sem efeito na imagem.

**Como olhei.** Leve, a 42°, lente de 32°. As ações inteiras de seis lados, em todos os quadros (menos o 28 da `attack_2`); `summon` e `death` de 2 em 2, os dois `idle` de 12 em 12. `drink`, `drink_run`, `wand_1` e `wand_2` de três a cinco lados. Os pontos da lista também de perto. Cruzamento de armas e peças por computador em todos os quadros. Misturas: 20 instantes de 11 ações por linha e por sentido. Cheia: parada de seis lados e 21 instantes de 17 ações.
**Não verifiquei:** as linhas 2, 4 e 5 nas misturas; as misturas fora desses instantes, nem por medida; a `shroud` e a `pit` novas com imagem em todos os quadros (vi oito de cada, de seis lados, e medi todos); as parciais noutras fases do ciclo e por medida; Grimório e Matraca; o Manto que está a ser acertado (usei o do git); refazer as peças com o `cova.py`; engine nenhuma.

## Manto de Finados, rodada 2 — 2026-12-26

**Veredito:** APROVADO. A correção obrigatória está resolvida e as menores pedidas também.

| Item | Status | Observação |
|---|---|---|
| Haste através do capuz na `shroud` e na `pit` | ✅ | Zero cruzamentos com capuz, peito, pernas e corpo, em todos os quadros e meios quadros, com as armas 0, 1, 2, 3, 6 e Foice. Antes: `shroud` 13–24, `pit` 5–7 e 23–32 |
| Mão na haste, gesto e tempos | ✅ | Mão direita fechada na haste. Durações iguais; tronco, pernas e pés iguais. Lado a lado com a antiga, lê-se o mesmo gesto |
| Outros kits nas duas ações | ✅ | Linhas 1, 3, 6, 1B e Da Cova: zero cruzamentos com as mesmas armas |
| Beira direita na `walk-loop`, `idle-loop` e `run-loop` | ✅ | Zero cortes na beira. Também ficaram limpas `cast`, `summon`, `breath`, `harvest` e `turn_r` |
| Romeira atrás do ombro esquerdo na `run-loop` | ✅ | Debrum contínuo de 60°, 90° e 120° |
| Tracinhos no capuz leve | ✅ | Sumiram de frente; a ponta preta de perfil também |
| Silhueta e prancha A | ✅ | Iguais à versão anterior, leve e cheia. O capuz não mudou de forma |
| Mistura com 1, 3, 6, 1B e Da Cova | ✅ | Capuz ou peito do manto com o resto da outra linha: sem buracos novos |

### O que o autor declarou: nota-se a 42°?
- **Haste na beira do manto** (`order`, `scythe_spin`, `attack_3`, `snuff`, `shovel_smash`, `staff_bolt`, `ult_tenebrae`, `attack_2`, `attack`, `attack_blade`): não. No tamanho do jogo a haste parece passar à frente do pano. Só de perto se vê onde entra.
- **`scythe_spin`, pior quadro:** não se nota. Pela minha conta não piorou no quadro 3: com a arma 0, 221 cruzamentos, contra 243 antes; com o castiçal, 233 contra 263; com a Foice, 290 contra 316.
- **Debrum em `wand_1`, `wand_2` e `*_light`:** de perto, de 60° a 90°, a tira para na dobra do ombro. No tamanho do jogo parece uma prega. Está melhor do que antes.

### Observações menores (não bloqueiam)
1. **[Modelador]** Novo: um risco escuro de uns 2 cm na romeira leve, atrás do ombro esquerdo, na `walk_light-loop` 12 (90°) e na `run_light-loop` 8 (60° e 120°). Antes não havia. No tamanho do jogo é um ponto que mal se vê.
2. **[Animador]** Continua, igual à rodada 1: a arma 0 corta o capuz na `attack_blade` 5–7 e o castiçal na 4 e na `dash` 4–12. Na `run-loop` as duas roçam o canto da boca do capuz em 1, 11–13 e 20–21. Parecem sobreposição.

**Como olhei.** Leve, a 42°, lente de 32°. `shroud` e `pit` de seis lados, quadros 3–30 e 3–38, com o castiçal; as outras armas em 12 instantes. As dez ações declaradas no pior quadro, com a arma 0, de perto e a 11 mm por pixel, antes e depois. Misturas: 12 instantes por linha e por sentido. Cheia: 9 instantes. Cruzamentos por computador em todos os quadros das ações de arma comprida, com as armas 0, 2 e Foice.
**Não verifiquei:** as armas 1, 3 e 6 fora de `shroud` e `pit`; as dez ações declaradas com imagem em todos os quadros; `drink` e `drink_run`; a cópia das ações que outro agente está a alterar; engine nenhuma.

## Livro proibido, 11 ações — 2026-12-26

**Veredito:** CORREÇÕES. Uma só obrigatória, na `book_page`. As outras dez ações passam.

| Item | Status | Observação |
|---|---|---|
| Braço, punho e mão esquerdos | ✅ | Nada torcido nem solto, de seis lados e de perto. A torção fica dentro da manga, também na `dash_book` e na `death_book`. A palma assenta na capa e a tira passa por cima da mão |
| Mão direita em repouso | ✅ | Aberta, dedos um pouco dobrados, punho a 7°. Parece natural |
| "Segura um livro aberto e conjura" | ✅ | Lê-se dos seis lados. A 270° o capuz tapa meia página, sem estragar |
| `book_command` e `book_cast` | ✅ | Distinguem-se dos seis lados: uma abre para o lado, a outra sobe acima da cabeça |
| `book_page` | ❌ | De frente não se vê o golpe. Ver a correção |
| `dash_book`, `hit_book`, `death_book` | ✅ | Leem-se como as originais. O livro cai de páginas para baixo, com a mão em cima |
| Beber, parado, a andar e a correr | ✅ | Com o frasco na mão certa. Capuz do Manto igual ao da `drink` já aprovada |
| `book_*` por cima de andar e correr | ✅ | Sem quebra na cintura, braços inteiros, livro fora da saia e do capuz |
| Emendas e misturas | ✅ | Ciclos fecham a 0,0 mm; as `book_*` começam e acabam no parado a 0,0 mm. Medi 21 trocas com 0,10 s: a mão direita anda até 442 mm por quadro (542 se morrer a meio da `book_cast`), contra 382 na `book_cast` sozinha. Uma sequência vista de frente, sem saltos nem poses partidas |
| Corpo e pés | ✅ | Ciclos iguais aos `*_light-loop` a 0,0 mm. Na `dash_book`, `hit_book` e `death_book` os pés diferem no máximo 7 mm, no quadro 2 |
| Livro nas roupas | ✅ | Zero cruzamentos com capuz, peito e pernas nos sete kits, em `book_*`, `hit_book`, `dash_book`, `walk_book-loop` e `run_book-loop`. No corpo, só um toque, na `hit_book` 5 |
| Ficheiro | ✅ | As 24 ações antigas iguais, bit a bit, às do commit 5b2e4ef. 35 ações, nomes e durações certos. Nenhum caminho de máquina novo |
| Versão cheia | ✅ | 9 ações, um instante cada, três lados: igual à leve |

### Correção obrigatória
1. **[Animador]** `book_page`, quadros 11 a 15, câmera a 0° (e fraca a 315°). No instante do efeito a ponta dos dedos fica, no ecrã, a **2 cm** de onde está em repouso (4 cm aos 0,40 s). A 315° são 18 cm, mas o braço quase não muda de desenho. Vê-se a mão tocar a página e voltar; o disparo parece o parado, com todos os kits. Não chega para o golpe mais repetido: o clarão sairia de uma mão parada. A `wand_1`, aprovada, desloca 27 cm de frente.
   → Levantar o braço cerca de 15° e abri-lo cerca de 15° para a direita dele, só no `RightArm`, entre os 0,15 e os 0,75 s, com o máximo de 0,35 a 0,45 s. Ponta dos dedos perto de **(−0,31; 1,54; 0,75)** no efeito, em vez de (−0,16; 1,28; 0,79). Experimentei numa cópia: 29 cm de frente e 20 a 56 cm nos outros cinco lados, sem a mão andar mais depressa (157 mm por quadro, como agora). De frente passa a ver-se o braço a apontar.
   → **Aceite quando:** a ponta dos dedos fica a 20 cm ou mais do repouso, no ecrã, aos 0,35 s, nos seis lados. Manter tempos, a passagem pela página e o braço abaixo da altura da `book_cast` (1,90 m). Rever a repetição aos 0,60 s, as entradas de `book_command` e `book_cast`, e o ponto do efeito em `animacao.md`. Arquivo: `acoes_livro.py`.

### O que o autor declarou: nota-se no jogo?
- **Manga na saia** (`dash_book`; `book_cast` a correr): não. Parece a manga pousada na saia, também no `cova_t1`.
- **Romeira do Manto no braço** (`book_command` 6 a 11): não. O debrum passa por cima do braço como pano.
- **Vidro e dedos no capuz ao beber:** não. O capuz abre e a mão entra pela boca.
- **Corrente espetada na `death_book`:** pouco. De 180° a 270° é um risco fino em pé atrás do livro. De frente não se vê.

### Observações menores (não bloqueiam)
1. **[Animador]** `book_cast` 8 a 12, a 315°: a mão levantada tapa a cara e lembra "mão na testa" durante 0,15 s. Abrir a mão uns 10 cm para fora resolvia.
2. **[Animador]** `death_book`: o terço fica esticado e rígido no ar, de 78 a 83. Só de perto.
3. **[Animador]** `animacao.md` diz que as de beber começam no `idle_book-loop`. A `drink_run_book` começa e acaba no quadro 1 do `run_book-loop`, e está certo assim. Corrigir o texto.
4. **[Props]** `kits/LEIA.md` dá 41 mm entre o livro e as peças do braço em todos os kits. Com o `cova_t1` a luva esquerda cruza a tira e a capa em todos os quadros. Não se vê a 42°. Corrigir a tabela.

**Como olhei.** Leve, a 42°, lente de 32°, seis lados, kit 0: todos os quadros de andar, correr e `hit_book`; 1 a 24 da `dash_book`, `book_command` e `book_cast`; na `book_page` todos até ao 24 a 0°, 45° e 315°, e um em cada dois nos outros lados; na `death_book` um em cada três. De perto, as mãos e os quadros declarados. Por cima de andar e correr: 11 instantes, 2 fases e 3 lados por ação, com `t1`, `manto_t1` ou `cova_t1`. Números refeitos por mim a partir do ficheiro, não copiados do autor.
**Não verifiquei:** os sete kits com imagem em todas as ações; imagem de todos os quadros do `idle_book-loop` (12 instantes), da `death_book` e do fim das `book_*`; as trocas com imagem fora de uma sequência de frente; as profundidades em mm da manga e do capuz; cruzamentos medidos na `death_book` e ao beber; o frasco verdadeiro (usei um volume de prova); engine nenhuma.

## Livro proibido, rodada 2 — 2026-12-26

**Veredito:** APROVADO. A correção obrigatória está resolvida e as menores também.

| Item | Status | Observação |
|---|---|---|
| `book_page`, critério dos 20 cm | ✅ | No ecrã, aos 0,35 s: 26 cm a 0°, 42 a 45°, 53 a 90°, 56 a 180°, 39 a 270°, 24 a 315°. Antes: 2 cm a 0° e 18 a 315° |
| `book_page`, a olho e em sequência | ✅ | A 0° a mão sai da página, sobe para o lado do ombro e fica 4 quadros a apontar: já não é a pose parada. A 315° a mão recolhe da página e aponta para a câmera. Nos outros lados o golpe é claro |
| Cotovelo e punho | ✅ | Braço quase esticado (20° de dobra), cotovelo 4 cm acima do ombro, punho até 11°. Natural de perto |
| Repetição e entradas | ✅ | Repetida aos 0,60 s, a mão anda 243 mm por quadro (antes 251). `book_command` entra aos 0,60 s e `book_cast` aos 0,37 s, sem saltos |
| Por cima de andar e correr | ✅ | 2 fases, três lados, com o Manto: braço inteiro, manga fora do livro |
| `book_cast` a 315° | ✅ | A mão ainda passa à frente da beira do capuz, mas a cara fica à vista. Lê-se como mão erguida. Não incomoda; não mexer mais |
| Terço na `death_book`, 78 a 83 | ✅ | Deitado na capa, da 77 até ao fim. Sai um pouco da beira, só de perto |
| Outras 32 ações | ✅ | Iguais, bit a bit, às do commit 703226a. Nas três mudadas só mexeram o braço e a mão direitos com os panos do ombro, e o osso do terço |
| Textos | ✅ | `animacao.md` e `kits/LEIA.md` corrigidos |

**A saber (não bloqueia):** a 0° continua a ser o lado mais discreto, sobretudo com o Manto, em que a mão fica sobre o azul-escuro. Aí o clarão na ponta dos dedos, aos 0,35 s, é parte da leitura: não o tirar nem atrasar.

**Como olhei.** Leve, a 42°, lente de 32°, no tamanho do jogo: todos os quadros da `book_page` a 0°, 45° e 315°, oito nos outros lados; de perto, 3 instantes de seis lados com `t1` e `manto_t1`. Uma sequência de sete ações, quadro a quadro, a 0° e a 315°. `book_cast` 7 a 13 com três kits. Terço em 10 quadros, três lados.
**Não verifiquei:** vídeo a correr em tempo real; os outros kits com imagem; engine nenhuma.
