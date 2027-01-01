# Fila do Estúdio de Personagens

Ordem de trabalho do Diretor. Os dez camponeses terminaram em 2026-12-24; agora vem a encomenda do jogo.

## Ordem em vigor (2026-12-25): só o essencial
O usuário pediu para fazer só o que o jogo precisa mesmo. **Esta lista vale sobre tudo o que está abaixo**, que fica como registo.

| # | Essencial | Estado |
|---|---|---|
| 1 | `drink` e o frasco da poção de vida | **prontos e aprovados**, com `drink_run` |
| 2 | `staff_bolt`, o tiro do Cajado | **pronta e aprovada** |
| 3 | Uma pintura para a Do Claustro e uma para a Foice | **decidido pelo usuário: a 3 nas duas** |
| 4 | Varinha "Osso torcido": `wand_1`, `wand_2` e revisão | **pronta e aprovada**, com os três ciclos `*_light` |
| 5 | Marinha Carreira, a Corredeira | **aprovada** |
| 6 | Três pessoas do mosteiro: Aldara (vende), Rui (ferreiro), Telo (missões) | **aprovados** (2026-12-26) |
| 7 | Armadura com pano próprio: Manto de Finados (A), um visual só | **aprovada**, com os golpes, a esquiva, `shroud` e `pit` corrigidos |
| 8 | Lobo | **aprovado** (2026-12-26) |
| 9 | Gralha | **aprovada** (2026-12-26) |
| 10 | Armadura Da Cova, um visual só | **aprovada** |
| 11 | Livro proibido: parado, andar, correr, `dash`, `hit`, `death`, três golpes `book_*` e beber com a direita | **aprovado** (2026-12-26) |

**Depois do 11 (revisto em 2026-12-26 com o Estúdio de Jogos, a pedido do usuário: só o que o jogo precisa mesmo):**
Brás, Elvira e Garcia **aprovados**. A seguir, por ordem:
1. **Besta do Ossário** (pasta `gigante-do-ossario`): o usuário escolheu a proposta 2. **Aprovada** e entregue (2026-12-27). `ult_ossuary` do Venâncio **aprovada** (efeito aos 0,90 s).
2. **Horda:** o usuário não quer inimigos comuns novos ("Já temos bastante variações"). Versões de multidão da Arqueira, do Malhador, do Pastor e do Forcado **aprovadas** (`camponeses/horda.md`); os outros passam com a redução automática do jogo.
3. **Cavaleiro da Morte:** o usuário escolheu a proposta 1, O Cavaleiro sem Cavalo (2026-12-27). Design, modelo, materiais, animações; as quatro armas (Espada e escudo, Machado de guerra, Lança, Maça) passam antes por conceito.
   **Aprovado pelo usuário** (2027-01-01).
4. **Manto de Finados:** capuz novo pronto e entregue (2026-12-27).
5. **Bruxa do Fogo: aprovada** (2027-01-01), com varinha, orbe, livro e cajado. Animações a mais, pela ordem do Estúdio de Jogos e sem pressa: sopro (língua de fogo e fole), último fole, largar a nuvem, beber a poção, dia sem sol.
6. **Caçador Sombrio:** em conceito desde 2027-01-01 (pasta `cacador-sombrio`); três propostas para o usuário escolher. Depois dele faltam a Bruxa das Águas e o Clérigo Sombrio.

**Limite de custo (usuário, 2026-12-27):** no máximo 2 agentes ao mesmo tempo no estúdio.

**Parado, sem data, tudo guardado:** cão, ovelha, javali; Foice de corrente, Grimório dos gritos, Varinha de três pontas, peças soltas, únicos, armaduras a mais; Rolo, Candeia, Relicário; `ult_chapter`, `ult_grave`, `ult_wrath`, `sink`; as outras quatro classes; retoques e ações de trabalho.
**Saiu do jogo:** Mécia (modelo e pintura guardados, sem animação); `yield`, `yield-loop` e `block-loop`.
**Cancelado:** pinturas de nível 2 a 6 e as ações `clap_*` e `attack_light_*`.

## Em andamento
- **Camponeses:** os dez estão aprovados. No fim da fila: retoques pequenos e as ações de trabalho que faltam.

## Câmera do jogo Vilar do Ermo
Confirmada pelo Estúdio de Jogos em 2026-12-25. **Vale 42°, fixa.** O que foi aprovado a 52° não se refaz.

- **Ângulo:** 42° abaixo da horizontal, câmera girada 45° no mundo. O personagem vira para qualquer lado: provar de frente, de lado e de costas.
- **Lente:** perspectiva com 32° de campo vertical, a 14 m do peito (0,9 m do chão). Com a tela em pé, afasta até 1,6 vez.
- **Tamanho na tela:** a 1280 × 720, cerca de 11 mm por pixel; no celular, 14. Um adulto fica com uns 120 a 150 px. A 64 px é a prova dura, para o pior caso.

## Encomenda do jogo Vilar do Ermo (2026-12-24, liberada pelo usuário)
Medidas e nomes de animação: `jogos/vilar-do-ermo/encomendas.md`, no branch do Estúdio de Jogos.

Ordem combinada com o Estúdio de Jogos (2026-12-24):

| Lote | O quê | Estado |
|---|---|---|
| 1 | Venâncio leve com kits 1 a 3 (até 30 mil triângulos e 8 desenhos, kit vestido), com as 10 ações de hoje | prontos (`kits/glb_leve/`: 29 916 triângulos e 7 desenhos no pior caso); aprovados na revisão. Kits 4 a 6 prontos e aprovados na revisão |
| 2 | Venâncio: `attack_blade`, `burst`, `order` | aprovadas (`acoes/venancio_acoes.glb`) |
| 3 | Venâncio: `attack_1`, `attack_2`, `attack_3` (golpes em arco, efeito em 0,20 / 0,20 / 0,35 s; o terceiro gira) | aprovadas |
| 4 | Lacaio: `attack_2`, `attack_wide`, elite, 2 capas. Kits 4 a 6 do Venâncio leve | roçadoura do elite pronta; as três ações aprovadas (`acoes/lacaio_acoes.glb`); capas e elite prontos (`lacaio-do-ermo_variantes_leve.glb`), com a queda própria do elite, `death_elite`. **Aprovado pelo Revisor** |
| 5 | Capataz, Rezadeira, Almotacé, Caseira (podem passar à frente de parte do 4) | desenhados e com armas; Soeiro **pronto**; Dórdia **pronta**; Egas **pronto**; Senhorinha **pronta**|
| 6 | Venâncio: `breath` (0,45 s), `pit` (0,70), `shroud` (0,40), `harvest` (0,40) | aprovadas |
| 7 | Lobo, cão de guarda, gralha, ovelha, javali; Miliciano, Corredeira, Ajudante, Vizinha | tudo desenhado; armas dos quatro prontas; **Brás (Ajudante) aprovado**; **Elvira (Vizinha) aprovada**; Marinha aprovada; **Garcia (Miliciano) aprovado** |
| 8 | Resistência: `yield` e `yield-loop` (Maria, Sancha, Guiomar; depois Catarina, Afonso, Pero, Martim, Estêvão, Constança), `block-loop` da Guiomar, Mécia Andrade | rendição da Maria, Sancha e Guiomar **aprovada pelo Revisor**; Mécia desenhada, objetos prontos |
| sobra | Segunda família de peças do Venâncio, nível 1: vara de cinza, coifa, cilício, mangas de copista, barra pesada, sandálias (`<encaixe>_t1b.glb`) | pronta e **aprovada pelo Revisor** |

**Depois da tabela, o livro de classes do jogo (2026-12-24).** O livro está em `jogos/vilar-do-ermo/livro/`, no branch do Estúdio de Jogos. Ordem:

1. Kits 4 a 6 do Venâncio leve, logo depois dos kits 1 a 3.
2. Linha Do Claustro (é a segunda família de peças, já desenhada): coifa, cilício, mangas, barra pesada, sandálias e vara de cinza. **Pronta**, cheia e leve, com os níveis 1 a 6 em `kits/glb_leve/niveis/`; aprovada pelo Revisor.
3. Foice (ficheiros `arma_gadanha`; arma comprida, usa os golpes que já existem). O usuário pediu a foice clássica em 2026-12-25: **ele escolheu a forma B, de guerra. Pronta e aprovada pelo Revisor**, cheia, leve e seis níveis. Cabo, golpes e seis níveis ficam.
4. Pega curta: parado, andar e correr **prontos**; os golpes esperam pela arma. **A Matraca saiu do jogo** (o usuário não gostou, 2026-12-25); no lugar dela e da Raspadeira entram a Varinha e o Grimório. Linha Da Cova: conceito em curso.
   **Regras do usuário (2026-12-25):** arma reconhecida à primeira vista, com cara de RPG de ação; e **toda arma, armadura e joia passa primeiro por um conceito que ele aprova**, antes do modelo. Ordem dos conceitos: Foice (aprovado), linha Da Cova, Varinha, Grimório.
5. **Varinha** (tiros mágicos rápidos, numa mão; **ele escolheu a forma A, osso torcido; em modelo**) e **Grimório** (reforça lacaios e magias): **ele escolheu o Grimório B, "Livro proibido"**, que vai ao modelo depois da Varinha. Rolo dos mortos, Candeia e Relicário continuam, na outra mão, também com conceito primeiro. A Raspadeira saiu.
   **Grimório, proposta dos dois estúdios (falta o usuário ver):** o livro que ele já traz à cintura, aberto na mão; os seis níveis são encadernações. Na prancha vão duas ideias, essa e um livro maior e diferente. Esconder o da cintura pede um segundo `corpo` sem livro, corrente e fita (os pesos são partilhados com a saia: encolher ossos não serve; a saia por baixo está inteira). Precisa de ações próprias.
6. Gigante do Ossário (até 25 mil triângulos).
   Os itens 3, 4 e 6 já estão desenhados: `venancio-cardo/kits/design-armas-novas.md`; o Gigante (6) está sendo redesenhado do zero.
7. Cavaleiro da Morte (era Capitão sem Paga), a segunda classe. As outras vêm depois, uma por vez.

**Classes e armas fechadas pelo usuário (2026-12-25).** Pessoas e histórias aprovadas ficam; muda o nome da classe.

| Classe | Era | Armas |
|---|---|---|
| Necromante | — | Cajado, Varinha, Foice, Grimório (a Pá e o Tenebrário são cajados especiais) |
| Cavaleiro da Morte | Capitão sem Paga | Espada e escudo, Machado de guerra, Lança, Maça |
| Bruxa das Águas | Barqueira | Tridente, Chicote, Adagas, Orbe |
| Bruxa do Fogo | Defumadora | Varinha, Orbe, Livro, Cajado (trocadas pelo usuário em 2026-12-30) |
| Clérigo Sombrio | Dizimeiro | Cetro, Livro de maldições, Martelo, Besta |
| Caçador Sombrio | nova | Arco, Adagas duplas, Besta de mão, Armadilhas |

A história do Caçador Sombrio (Nuno Teixedo) e o Livro de maldições estão em `classes.md`, seção 6.

**Um visual só (2026-12-25).** O usuário decidiu: cada arma e cada armadura do Vilar do Ermo tem um visual só. Acabam os seis níveis; peça nova sai com uma aparência, a melhor, depois do conceito aprovado. O que já existe em níveis não se apaga.

**Ordem do Venâncio, combinada com o Estúdio de Jogos (2026-12-25).** Desenho aprovado pelo usuário antes de cada modelo.
1. Varinha "Osso torcido" (modelada, na pintura).
2. Frasco da poção de vida (conceito em curso) e ação `drink`, só do tronco para cima.
3. Grimório "Livro proibido" (escolhido, por modelar).
4. Couro da Cova (conceito em curso), sem pano novo.
5. Primeira armadura com pano próprio: manto comprido e capuz alto.
6. Foice de corrente, Grimório dos gritos, Varinha de três pontas.
7. Seis peças soltas, começando pelos ombros; depois os únicos dos chefes, um com as ombreiras de velas.
8. Segunda armadura com pano próprio; terceira varinha, foice e grimório.

Ações: `drink`, `staff_bolt`, `wand_1`, `wand_2` em curso. As armaduras do nível 1, 3, 4, 5 e 6 e os cajados viram peças diferentes; a do nível 2 fica de reserva.

**Perto e longe (2026-12-25).** O usuário quer armas que batem de longe, como o Cajado e a Varinha; mana no sistema do Diablo 4, poção de vida, roubo de vida só como atributo. As ações do Grimório esperam a etapa dele no jogo.

**Ações próprias do Necromante** (segundo do efeito; leva em que entram no jogo). Todas têm reserva, nenhuma trava o jogo:

| Leva | Ações |
|---|---|
| 1 | `shovel_smash` (0,45): pancada da pá, de cima. **Aprovada** |
| 2 | `snuff` (0,35): apaga as sete velas; `ult_tenebrae` (0,60): Ofício de trevas. **Aprovadas**. O castiçal já tem as sete velas, na cheia e na leve |
| 4 | `dash` (0,10); `scythe_spin` (0,45); `ult_white_night` (0,45): Noite branca. **Aprovadas**. Com a gadanha na mão, a lâmina entra no chão no `attack`, no `shovel_smash` e na `death` |
| 5 | `ult_chapter` (0,50): Cabido; `ult_grave` (0,80): Vala comum; a pega curta |
| 7 | `ult_ossuary` (0,90): ergue a Besta. **Aprovada** |
| 8 | `sink` (0,40): afunda e reaparece; `ult_wrath` (0,60): Dia de ira |

As linhas Do Claustro e Da Cova têm 5 peças cada, um modelo por peça; os seis níveis saem por cor e material.

O Roteirista confere as classes novas e as peças únicas em `personagens/classes.md`.

**Faltas pequenas pedidas pelo jogo (2026-12-24),** quando houver máquina livre, sem passar na frente do Venâncio leve, dos chefes e do lacaio:
- Sancha: `walk_back-loop` (0,90 m/s) e a flecha com textura final. **Prontos.**
- Domingos: `attack_2`, agarra e bate: aviso de 0,33 a 0,67 s, acerto em 0,87 s. **Pronto.**
- Maria: `attack_2`, giro largo com a pá: aviso de 0,37 a 0,70 s, acerto em 0,83 s. **Pronto**, leve de 1,14 MB.

**Regra para todo golpe novo de inimigo:** uma pose de antecipação que aguente parada de 0,3 a 0,5 s (o jogo segura ali durante o aviso), e no `animacao.md` o tempo dessa pose e o do acerto, sempre em segundos.

Item aprovado não muda nome de osso, ação ou arquivo sem aviso. Ação nova do Venâncio é feita uma vez no esqueleto e vale para a cheia e a leve.
Regras: sem sangue, só adultos, verde-água só no que é do Venâncio; na ficha, o segundo exato do acerto e a velocidade em m/s.
Por último, depois de tudo: toda animação de trabalho que ainda não existe (camponeses, lacaio e chefes) e os retoques anotados nas fichas. O usuário repetiu em 2026-12-24 que trabalho não é prioridade; o que já está feito fica guardado.
