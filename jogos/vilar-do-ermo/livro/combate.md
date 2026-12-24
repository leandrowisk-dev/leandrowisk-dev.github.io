# Combate
**O que é.** A conta: do golpe até a vida que se perde. O que foi medido no jogo está no diário `../combate.md`.
**Para que serve.** Para nada quebrar. Todo número de dano passa por aqui, uma vez.

## Decidido
### A fórmula
```
dano = base do golpe                                 o Caminho e a variação mudam a base
     × (1 + nível + linhas de dano da peça)          o que se veste: soma
     × (1 + árvore + atributo + Vulnerável + poder)  como se joga: soma
     × (1 + dano crítico)    se saiu crítico
     × elemento da pessoa    1,25 fraca, 0,8 resiste
```
1. **Dentro do parêntese soma; entre parênteses multiplica.** São quatro partes, e não seis. "Poder" é todo "bate X% mais": poder, joia, peça única e o Toque de avançar.
2. Quem dá **golpe a mais, alvo a mais ou lacaio a mais** não entra na conta: é outro golpe, que passa por ela.
3. **Do mesmo tipo não soma: vale o maior.** A peça mostra o tipo.

| Tipo | Quem é |
|---|---|
| Marca | Mão que marca, Pena de garça, Do escrivão (2) |
| Ânimo dos lacaios | Cinza quente, Pão repartido, Cortejo de guerra, Mandador que ensina, Cilício |
| Alvo a mais de lacaio | Abade, Roçadoura larga, Lâmina larga, Mandador |
| Golpe mandado | Matraca, Cilício de Crina Preta, Do escrivão (4) |
| Giro a mais | Terceira badalada, Meia-lua |
| Chama a atenção | Cerco, Mandador que chama, Deixa a cova, Cabido em roda |
| Corpo vale dois | A Quarenta e Uma, Vala comum |
| Segunda chance | Noite branca, Última vela, Relicário: uma a cada 60 s |

4. **Tetos:** recarga, 40%; menos dano recebido, 25%; Vulnerável, +50%; crítico, 50% de chance e +150% de dano. Recarga nunca abaixo de 2,5 s.
5. **O que eles tiram dele:** `golpe × (1 − menos dano) × (1 − resistência)`.

### Crítico
6. **5% de chance, metade a mais de dano,** para começar. Sobe por peça, árvore, atributo e Raspadeira.
7. **Sem azar:** a chance enche um balde, e o crítico sai quando ele transborda. Vem entre metade e uma vez e meia do esperado: nunca seca, nunca dois seguidos por sorte.
8. **O crítico certo da sinergia é sempre de metade a mais.** O dano crítico das peças só conta no do balde.
9. Um sorteio por golpe ou conjuro, e não por pessoa. Habilidade e lacaio também dão crítico; os lacaios usam a chance dele, com um balde só para todos.
10. Número maior, com som de osso rachado.

**Toque de avançar.** Aqui o bônus é 112, 146 e 180%, e no jogo de hoje é 100, 130 e 160%. Hoje ele multiplica à parte; aqui soma com a árvore. Com os mesmos dois pontos em dano de lacaio, o livro empata ou ganha por até 1%, do nível 1 ao 9. **`rpg.json` só muda na fatia 1, junto com a árvore:** antes disso o jogo fica como está.

### O que limita o que se repete
11. **Quem parou descansa.** Congelamento, Atordoamento, Paralisia, Medo e cinza nos olhos param a mesma pessoa uma vez a cada 6 s, seja qual for. Dentro do descanso ela leva o dano na mesma.
    - **Uma proteção de cada vez.** Mortalha, Pegada fria, De cova a cova, Cinza nos olhos, Calar, Costelas, Chão de vidro e tudo o que chama a atenção: usar uma tranca as outras até ela acabar e mais 6 s. Vala, Sopro e Estalar, que o vale já tem, ficam de fora.
    - **Numa pancada só conta a maior redução:** Lentidão, Fraqueza ou menos dano da peça. Não se somam.
12. **Efeito descansa.** Contada do gesto, a recarga nunca é menor que 1,2 vez o que uma ordem dura, 2,6 vezes o que protege e 3 vezes o que enfraquece. É o que o vale já alcança hoje com os 40%: lá nada muda, mas nenhum poder novo passa disto. "Dura mais" não vale nas ordens. Habilidade de ferir, como o Sopro frio, fica de fora.
13. **Recarga devolvida** entra nos mesmos 40%. Só a Hora certa passa.
14. **Muitas do mesmo ofício:** com 3 habilidades de ferir, a recarga delas demora 30% mais; com 4, 80%. O mesmo para as de proteger, enfraquecer e curar. A tela avisa ao trocar.
15. **Por segundo:** 4 estouros, 6 saltos de raio, 4 quedas que devolvem calor, 1 golpe mandado por lacaio a cada 2 s, 1 corpo criado a cada 2 s. **Calor devolvido:** 8 a cada 10 s, somando poder, passiva, variação, Tirar o calor e Apagar. Colher não entra: já rende menos a cada corpo seguido.
16. **Ultimate:** tira no máximo 20% da vida de um chefe por uso, e 60% da de gente forte. A barra não enche enquanto ela dura.
17. **Guarda do chefe:** o que passa de 7% da vida dele por segundo, na média de 3 s, conta um terço.

### Inimigos
18. Vida × (1 + 0,17 por ponto de força da cidade) × Inverno. Dano × (1 + 0,36 por ponto) × Inverno; contra lacaio, 0,21. A tabela do Inverno está em `../builds.md`. **Não se sobe inimigo para tapar peça forte.**
19. O que cai: chance e nível em `invernos.json` e `rpg.json`.

### Equilíbrio
20. **Faixa:** cada build fica entre 85 e 120% do meio do seu nível, somando um chefe e um grupo de cinco. Cada uma é a melhor em alguma coisa.
21. **Limite da pior combinação em dano:** até uma vez e meia da melhor das 17 builds bem vestida, e nenhum chefe em menos de 60% do tempo do meio.
22. **Limite em defesa:** aguentar cinco até uma vez e meia da melhor das 17 vestida para isso, e a cura devolver menos de 60% do que se perde. Nenhuma das 17 abaixo de 70% do meio. **Dano e defesa ao mesmo tempo** (raiz de um vezes o outro): também até uma vez e meia da melhor vestida.
23. Fora da faixa, corrige-se a peça ou o Caminho, de 5 em 5 pontos.

## O que o simulador diz
É **conta**, e o piloto confirma. O modelo parte do que foi medido: 0,49 golpe por segundo em 1,29 pessoa, 5,4 lacaios de pé, 60% do dano na pessoa mirada.
<!-- MEDIDO -->
| Quem | Medido | Conta | Erro |
|---|---|---|---|
| Ajudante | 2.0 s | 2.0 s | -2% |
| Restolha | 2.1 s | 2.0 s | -7% |
| Cepo | 3.6 s | 3.9 s | +9% |
| Domingos (chefe) | 16.0 s | 12.9 s | -19% |
<!-- FIM MEDIDO -->

**Supostos, não medidos:** sobram 1,3 de calor por segundo para habilidades; uma Ultimate a cada 30 quedas, e a barra cheia ao chegar ao chefe; na Pira, um corpo para estalar a cada 6 s (9 s no chefe); quanto cada proteção evita; peça de nível 1,5, 3, 5 e 6 nos níveis 5, 10, 20 e 30.
**"Num só" é um chefe,** com a Ultimate pronta à chegada. **O simulador não vê:** o que vale o calor que sobra (conta por alto: 1 de calor por segundo a mais é um lacaio novo a cada 16 s), quem é fraco ou resiste ao elemento, a vida dos lacaios, distância, e quem foge ou chama reforço.
<!-- TABELA -->
**Nível 5** (peça 1.5, vale). Meio: 26 de dano por segundo em um, 45 em cinco; aguenta 16.5 s.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 84% | 89% | 105% | 4.5 s | 12.0 s | 18.0 s |
| Lâmina de gelo | 106% | 120% | 106% | 3.6 s | 9.6 s | 14.3 s |
| Fila gelada | 123% | 102% | 91% | 3.1 s | 8.2 s | 13.6 s |
| Ossada | 126% | 106% | 100% | 3.0 s | 8.1 s | 13.5 s |
| Trovoada | 76% | 100% | 102% | 5.0 s | 13.3 s | 20.0 s |
| Três trovões | 107% | 106% | 101% | 3.5 s | 9.4 s | 14.2 s |
| Fogo-fátuo | 93% | 102% | 106% | 4.1 s | 11.0 s | 16.4 s |
| Vapor | 96% | 113% | 87% | 4.0 s | 10.6 s | 15.9 s |
| Coveiro | 92% | 80% | 93% | 4.1 s | 11.0 s | 16.5 s |
| Ofício de trevas | 79% | 92% | 92% | 4.8 s | 12.9 s | 19.4 s |
| Ceifeiro | 93% | 133% | 77% | 4.1 s | 10.8 s | 16.3 s |
| Matraca | 105% | 79% | 96% | 3.6 s | 9.6 s | 14.5 s |
| Rasura | 117% | 87% | 101% | 3.2 s | 8.7 s | 13.8 s |
| Vala de peste | 108% | 99% | 116% | 3.5 s | 9.4 s | 14.2 s |
| Vidro | 100% | 123% | 95% | 3.8 s | 10.1 s | 15.2 s |
| Cego | 98% | 73% | 96% | 3.9 s | 10.4 s | 15.6 s |
| Vigília | 109% | 99% | 103% | 3.5 s | 9.3 s | 14.2 s |

**Nível 10** (peça 3, Inverno 1). Meio: 48 de dano por segundo em um, 82 em cinco; aguenta 10.9 s.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 84% | 103% | 100% | 5.3 s | 14.1 s | 21.2 s |
| Lâmina de gelo | 100% | 116% | 130% | 4.5 s | 11.9 s | 17.9 s |
| Fila gelada | 121% | 97% | 84% | 3.7 s | 9.8 s | 15.0 s |
| Ossada | 126% | 100% | 100% | 3.5 s | 9.4 s | 14.6 s |
| Trovoada | 80% | 120% | 96% | 5.6 s | 14.9 s | 22.4 s |
| Três trovões | 96% | 99% | 100% | 4.6 s | 12.3 s | 18.5 s |
| Fogo-fátuo | 93% | 110% | 109% | 4.8 s | 12.7 s | 19.1 s |
| Vapor | 111% | 120% | 114% | 4.0 s | 10.7 s | 16.8 s |
| Coveiro | 102% | 87% | 83% | 4.4 s | 11.6 s | 17.4 s |
| Ofício de trevas | 100% | 138% | 81% | 4.4 s | 11.8 s | 18.1 s |
| Ceifeiro | 97% | 129% | 110% | 4.6 s | 12.3 s | 18.4 s |
| Matraca | 123% | 79% | 82% | 3.6 s | 9.6 s | 15.0 s |
| Rasura | 96% | 79% | 96% | 4.6 s | 12.3 s | 18.5 s |
| Vala de peste | 90% | 91% | 115% | 4.9 s | 13.1 s | 19.6 s |
| Vidro | 103% | 134% | 81% | 4.3 s | 11.5 s | 17.2 s |
| Cego | 110% | 90% | 123% | 4.0 s | 10.8 s | 16.2 s |
| Vigília | 102% | 94% | 94% | 4.3 s | 11.6 s | 17.3 s |

**Nível 20** (peça 5, Inverno 3). Meio: 113 de dano por segundo em um, 211 em cinco; aguenta 10.4 s.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 88% | 114% | 98% | 4.2 s | 11.2 s | 16.7 s |
| Lâmina de gelo | 83% | 101% | 158% | 4.4 s | 11.8 s | 17.7 s |
| Fila gelada | 130% | 92% | 80% | 2.8 s | 7.5 s | 13.2 s |
| Ossada | 100% | 86% | 100% | 3.7 s | 9.8 s | 14.9 s |
| Trovoada | 78% | 143% | 89% | 4.7 s | 12.6 s | 18.8 s |
| Três trovões | 112% | 108% | 91% | 3.3 s | 8.8 s | 14.1 s |
| Fogo-fátuo | 83% | 93% | 111% | 4.4 s | 11.8 s | 17.7 s |
| Vapor | 99% | 100% | 103% | 3.7 s | 9.8 s | 15.9 s |
| Coveiro | 115% | 105% | 81% | 3.2 s | 8.5 s | 14.0 s |
| Ofício de trevas | 92% | 128% | 76% | 4.0 s | 10.6 s | 16.7 s |
| Ceifeiro | 92% | 145% | 124% | 4.0 s | 10.6 s | 16.2 s |
| Matraca | 127% | 82% | 85% | 2.9 s | 7.7 s | 13.4 s |
| Rasura | 107% | 69% | 110% | 3.4 s | 9.2 s | 15.0 s |
| Vala de peste | 102% | 92% | 120% | 3.6 s | 9.6 s | 15.1 s |
| Vidro | 75% | 100% | 109% | 4.9 s | 13.1 s | 19.7 s |
| Cego | 113% | 101% | 132% | 3.2 s | 8.7 s | 14.1 s |
| Vigília | 114% | 95% | 95% | 3.2 s | 8.6 s | 14.1 s |

**Nível 30** (peça 6, Inverno 6). Meio: 188 de dano por segundo em um, 383 em cinco; aguenta 10.2 s.

| Build | Num só | Em cinco | Média | Aguenta | Pico | Ele / habilidades / lacaios / estados | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|---|---|---|
| Fogueira | 84% | 109% | **96%** | 99% | 402 | 18 / 61 / 9 / 12% | 4.4 s | 11.7 s | 17.6 s |
| Lâmina de gelo | 87% | 95% | **91%** | 166% | 498 | 43 / 41 / 16 / 0% | 4.3 s | 11.3 s | 17.2 s |
| Fila gelada | 137% | 95% | **116%** | 82% | 131 | 20 / 27 / 52 / 0% | 2.7 s | 7.2 s | 13.0 s |
| Ossada | 111% | 89% | **100%** | 100% | 243 | 23 / 39 / 38 / 1% | 3.3 s | 8.8 s | 14.2 s |
| Trovoada | 82% | 155% | **118%** | 93% | 450 | 12 / 69 / 5 / 14% | 4.5 s | 12.0 s | 18.1 s |
| Três trovões | 113% | 100% | **106%** | 96% | 300 | 23 / 11 / 52 / 14% | 3.3 s | 8.7 s | 14.0 s |
| Fogo-fátuo | 94% | 111% | **103%** | 119% | 304 | 15 / 67 / 7 / 11% | 3.9 s | 10.4 s | 15.8 s |
| Vapor | 100% | 98% | **99%** | 103% | 616 | 52 / 36 / 0 / 12% | 3.7 s | 9.8 s | 15.8 s |
| Coveiro | 122% | 108% | **115%** | 85% | 682 | 16 / 67 / 9 / 7% | 3.0 s | 8.0 s | 13.6 s |
| Ofício de trevas | 99% | 138% | **119%** | 79% | 686 | 9 / 72 / 6 / 14% | 3.7 s | 9.9 s | 15.9 s |
| Ceifeiro | 96% | 143% | **119%** | 122% | 460 | 71 / 12 / 0 / 18% | 3.8 s | 10.2 s | 15.8 s |
| Matraca | 128% | 75% | **102%** | 87% | 33 | 7 / 24 / 68 / 0% | 2.9 s | 7.7 s | 13.3 s |
| Rasura | 120% | 82% | **101%** | 105% | 527 | 26 / 53 / 11 / 9% | 3.1 s | 8.2 s | 13.9 s |
| Vala de peste | 96% | 87% | **91%** | 119% | 285 | 25 / 57 / 9 / 10% | 3.9 s | 10.3 s | 15.7 s |
| Vidro | 79% | 104% | **91%** | 109% | 421 | 42 / 46 / 7 / 4% | 4.7 s | 12.4 s | 18.6 s |
| Cego | 118% | 104% | **111%** | 134% | 297 | 6 / 35 / 58 / 1% | 3.1 s | 8.3 s | 13.8 s |
| Vigília | 112% | 94% | **103%** | 96% | 223 | 23 / 30 / 46 / 0% | 3.3 s | 8.8 s | 14.2 s |
<!-- FIM TABELA -->

### Ultimate: com e sem
<!-- ULTIMATE -->
| Build | Ultimate | Ela soma, em cinco | Nos segundos dela | Num uso, em chefe |
|---|---|---|---|---|
| Fogueira | Vala comum | +17% | 1.7 vezes o normal | 20% da vida |
| Lâmina de gelo | Noite branca | +6% | 1.8 vezes o normal | 6% da vida |
| Fila gelada | Cabido | +4% | 1.2 vezes o normal | 12% da vida |
| Ossada | Ossário de pé | +12% | 1.7 vezes o normal | 20% da vida |
| Trovoada | Dia de ira | +24% | 2.0 vezes o normal | 20% da vida |
| Três trovões | Cabido | +4% | 1.2 vezes o normal | 11% da vida |
| Fogo-fátuo | Vala comum | +23% | 1.9 vezes o normal | 20% da vida |
| Vapor | Ofício de trevas | +14% | 1.9 vezes o normal | 20% da vida |
| Coveiro | Ossário de pé | +30% | 2.3 vezes o normal | 20% da vida |
| Ofício de trevas | Ofício de trevas | +21% | 2.0 vezes o normal | 20% da vida |
| Ceifeiro | Noite branca | +8% | 1.8 vezes o normal | 6% da vida |
| Matraca | Cabido | +4% | 1.2 vezes o normal | 14% da vida |
| Rasura | Dia de ira | +15% | 2.0 vezes o normal | 20% da vida |
| Vala de peste | Vala comum | +19% | 1.9 vezes o normal | 20% da vida |
| Vidro | Ossário de pé | +15% | 1.6 vezes o normal | 20% da vida |
| Cego | Cabido | +5% | 1.2 vezes o normal | 14% da vida |
| Vigília | Cabido | +5% | 1.2 vezes o normal | 13% da vida |
<!-- FIM ULTIMATE -->

### Entre classes
Cada classe nua, no nível 1, contra o Necromante. Mesma faixa.
<!-- CLASSES -->
| Classe | Num só | Em cinco |
|---|---|---|
| Necromante | 100% | 100% |
| Capitão sem Paga | 108% | 102% |
| Barqueira | 100% | 102% |
| Defumadora | 103% | 114% |
| Dizimeiro | 102% | 87% |
<!-- FIM CLASSES -->

### A procura do que quebra
<!-- QUEBRA -->
| Nível | O que se procurou | Pior achada | Contra o meio | Contra a melhor build bem vestida | Chefe cai em | Passa? |
|---|---|---|---|---|---|---|
| 5 | Dano num só, em chefe | Procissão, Toque de avançar (Carga), Pegada fria (Pegada que corta), Estalar ossos (Estouro que prende), Costelas da terra (Grade), Ultimate Ofício de trevas (Trevas no livro); Pá de cova de fogo, A Quarenta e Uma, Terceira badalada, Passo de claustro, Brasa funda, Corda cortada, Ordem que rende; Do peregrino 2, Da trovoada 2 | 164% | 107% | 12.1 s; no meio, 15.2 s | sim |
| 5 | Dano em cinco | Silêncio, Sopro frio (Sopro longo), Vala aberta (Vala funda), Calar (Calar o ferro), De cova a cova (Chega batendo), Ultimate Dia de ira (Ira dos mortos); Gadanha de centeio de raio, Maré, Fio de fora, Vento de volta, Geada que passa, Joelheiras do Coveiro Velho, Véspera; Do cárcere 4 | 149% | 102% | – | sim |
| 10 | Dano num só, em chefe | Procissão, Toque de avançar (Roda), Cortejo (Despedida), Pegada fria (Pegada que corta), Ceifa geral (Ceifa que paga), Ultimate Vala comum (Vala que engole); Matraca de trevas de fogo, Matraca de Sexta-feira, Pena de garça, Ferro preso, Compasso da ceifa, Hora certa, Fila sem fim; Do cárcere 4 | 257% | 146% | 11.0 s; no meio, 17.9 s | sim |
| 10 | Dano em cinco | Silêncio, Cinza nos olhos (Cinza de susto), Ceifa geral (Ceifa de três), Corrente do livro (Volta à mão), De cova a cova (Chega batendo), Ultimate Ofício de trevas (Uma por irmão); Gadanha de centeio de fogo, Terceira badalada, Fio de fora, Ferida aberta, Água parada, Colheita larga, Pão repartido; Do ofício 2, Do coveiro 2 | 221% | 124% | – | sim |
| 20 | Dano num só, em chefe | Procissão, Toque de avançar (Carga), Tirar o calor (Tirar e dar), Ceifa geral (Ceifa de três), Cortejo (Cortejo de guerra), Ultimate Dia de ira (Ira dos mortos); Raspadeira de copista de fogo, Primeiro da fila, Mão que marca, Cilício de Crina Preta, Compasso da ceifa, Véspera, Dois de uma vez; Do sineiro 2, Da geada 2 | 272% | 130% | 9.8 s; no meio, 15.1 s | sim |
| 20 | Dano em cinco | Pira, Mó de ossos (Mó que volta), Estalar ossos (Estouro largo), Sopro frio (Sopro longo), Alcunha (Alcunha da casa), Ultimate Vala comum (Vala que engole); Báculo de podridao, Varapau do Lopo, Estouro em cadeia, Hora certa, Mó faminta, Passo de claustro, Vento de volta; Da geada 2, Do coveiro 2 | 238% | 128% | – | sim |
| 30 | Dano num só, em chefe | Procissão, Toque de avançar (Carga), Alcunha (Dita alto), Ceifa geral (Ceifa de três), Cortejo (Cortejo curto), Ultimate Vala comum (Vala que devolve); Raspadeira de copista de fogo, Compasso da ceifa, Mão que marca, Cilício de Crina Preta, Olho de copista, Erguer andando, Dois de uma vez; Da trovoada 4 | 272% | 124% | 9.8 s; no meio, 15.7 s | sim |
| 30 | Dano em cinco | Silêncio, Cinza nos olhos (Cinza acesa), Mó de ossos (Mó que volta), Estilhaço (Vai e volta), Alcunha (Alcunha da casa), Ultimate Ossário de pé (Gigante que desaba); Báculo de raio, Varapau do Lopo, Mó faminta, Hora certa, Lasca dobrada, Colheita larga, Passo de claustro; Da colheita 4 | 261% | 125% | – | sim |

**As mesmas 17 builds com as melhores peças, contra o meio de hoje.** Num só: nível 5, 113% (a melhor, 153%); nível 10, 137% (a melhor, 176%); nível 20, 132% (a melhor, 210%); nível 30, 152% (a melhor, 220%). Em cinco: nível 5, 120% (a melhor, 146%); nível 10, 144% (a melhor, 178%); nível 20, 141% (a melhor, 185%); nível 30, 149% (a melhor, 209%).

**Defesa: parado no meio de cinco pessoas comuns**

| Nível | O que se procurou | Pior achada | Aguenta cinco | Contra o meio | Dano em cinco | Contra a melhor build bem vestida | Cura / perda | Passa? |
|---|---|---|---|---|---|---|---|---|
| 5 | Ficar de pé | Abade, Cortejo (Despedida), Vala aberta (Vala funda), Toque de avançar (Cerco), Apagar (Passa o lume), Ultimate Vala comum (Vala que engole); Pá de cova de raio, A Quarenta e Uma, Terceira badalada, Pão repartido, Mão que marca, Hora certa, Erguer andando; Da trovoada 4 | 21 s; no meio, 17 s | 130% | 77% | 110% | 13% | sim |
| 5 | Dano e defesa ao mesmo tempo | Mão Fria, Corrente do livro (Volta à mão), Sopro frio (Geada), Mó de ossos (Mó que junta), Apagar (Passa o lume), Ultimate Noite branca (Noite comprida); Gadanha de centeio de raio, Ninguém cai sozinho, Maré, Passagem fechada, Luva da Mão Viva, Erguer andando, Véspera; Do cárcere 2, Da trovoada 2 | 18 s; no meio, 17 s | 112% | 140% | 101% | 9% | sim |
| 10 | Ficar de pé | Abade, Cinza nos olhos (Cinza de susto), Ceifa geral (Ceifa de três), Pegada fria (Pegada que fica), Mortalha (Linho que gela), Ultimate Noite branca (Noite comprida); Raspadeira de copista, Rasura funda, Ninguém cai sozinho, Colheita larga, Linho pesado, Última vela, Véspera; Do sineiro 4 | 27 s; no meio, 11 s | 251% | 65% | 127% | 12% | sim |
| 10 | Dano e defesa ao mesmo tempo | Mão Fria, Rasto de cera (Rasto que fecha), Calar (Calar o ferro), Cinza nos olhos (Cinza de susto), Estalar ossos (Estouro largo), Ultimate Noite branca (Noite que quebra); Gadanha de centeio de raio, Terceira badalada, Brasa funda, Colheita larga, Água parada, Joelheiras do Coveiro Velho, Cinza quente; Do cárcere 2, Da trovoada 2 | 19 s; no meio, 11 s | 176% | 168% | 121% | 7% | sim |
| 20 | Ficar de pé | Abade, Mortalha (Linho que gela), Toque de avançar (Roda), Estalar ossos (Estouro que prende), Vala aberta (Vala larga), Ultimate Noite branca (Noite que quebra); Raspadeira de copista de frio, Ninguém cai sozinho, Rasura funda, Ferro preso, Mão que marca, Joelheiras do Coveiro Velho, Corda cortada; Do peregrino 2, Do cárcere 2 | 36 s; no meio, 10 s | 345% | 48% | 139% | 11% | sim |
| 20 | Dano e defesa ao mesmo tempo | Pira, Estalar ossos (Estouro largo), Cinza nos olhos (Cinza que espalha), Mó de ossos (Mó que volta), Toque de avançar (Carga), Ultimate Noite branca (Noite que quebra); Vara de cinza de podridao, Mó faminta, Brasa funda, Passagem fechada, Estouro em cadeia, Joelheiras do Coveiro Velho, Colheita larga; Do peregrino 2, Do cárcere 2 | 21 s; no meio, 10 s | 204% | 176% | 120% | 5% | sim |
| 30 | Ficar de pé | Abade, Vala aberta (Vala funda), Tirar o calor (Até ao fim), Mortalha (Linho que gela), Toque de avançar (Roda), Ultimate Noite branca (Noite que quebra); Matraca de trevas de frio, Pena de garça, Linho pesado, Calor emprestado, Ninguém cai sozinho, Joelheiras do Coveiro Velho, Véspera; Do peregrino 2, Do cárcere 2 | 44 s; no meio, 10 s | 427% | 49% | 143% | 11% | sim |
| 30 | Dano e defesa ao mesmo tempo | Abade, Toque de avançar (Carga), Mó de ossos (Mó que volta), Estilhaço (Vai e volta), Mortalha (Linho que gela), Ultimate Noite branca (Noite que quebra); Castiçal de trevas de raio, A do Meio, Mó faminta, Corda cortada, Lasca dobrada, Véspera, Colheita larga; Da colheita 4 | 27 s; no meio, 10 s | 262% | 184% | 134% | 5% | sim |

**As mesmas 17 builds vestidas para aguentar, contra o meio de hoje:** nível 5, 110% (a melhor, 119%); nível 10, 141% (a melhor, 198%); nível 20, 179% (a melhor, 249%); nível 30, 217% (a melhor, 298%).

**A que menos aguenta, das 17:** nível 5, Ceifeiro, 77%; nível 10, Vidro, 81%; nível 20, Ofício de trevas, 76%; nível 30, Ofício de trevas, 79%.
<!-- FIM QUEBRA -->

**Limites provisórios.** Foram escolhidos depois de ver os resultados. Só o piloto, jogando a pior combinação, os confirma. A distância até o meio é grande e não se esconde: em dano, até 272% (294% noutra procura) do meio; em defesa, até 427% (448% noutra procura, já no limite).

**Por que não se mede contra o meio.** Trocar só as peças da mesma build já leva a melhor delas a 220% do meio em dano e a 298% em defesa. Um limite de 2 vezes o meio em defesa proibiria vestir-se para aguentar.

**A pior em defesa refeita à mão,** nível 30, Inverno 6: cinco pessoas dão 120,5 × 0,42 = 50,6 por segundo. Menos dano: × 0,75. O que não chega: Mortalha 30% do tempo, parar 15%, Lentidão e peças 32%, ou seja × 0,70 × 0,845 × 0,68 = × 0,40. Ficam 15,3 por segundo, menos 1,65 de cura. Calor 444, mais um quarto da Noite branca: 556 ÷ 13,7 = 41 s, e 3 s de gelo: **44 s**, igual ao simulador. No meio são 10 s.

**O que a procura não joga, e como ficou fechado**

| Tentativa | Antes | Agora |
|---|---|---|
| Toque de avançar sem parar | 91% do tempo | No máximo o que o vale já alcança: 6 s em cada 7,2, mais os gestos |
| Parar a mesma pessoa sem parar | Sem limite, somando fontes | Item 11: até 3 s em cada 6 |
| Mortalha, Cinza, Pegada e Calar em fila | Oito proteções multiplicavam-se | Itens 11 e 14 |
| Mortalha sem parar | Quase metade do tempo | No máximo o que o vale já alcança: 5 s em cada 13, mais o gesto |
| Duas Ultimates seguidas | As quedas de uma enchiam a outra | Item 16 |
| Meia barra a salvar da morte (Barra da Vigília com Noite branca) | A cada 15 quedas | Só com a barra inteira |
| Reação em cadeia: cinco com Veneno e um fogo | 25 explosões | Uma por pessoa em cada conjuro |
| Exército que não cai | – | No Inverno 6 um lacaio cai em 2 golpes; com tudo em vida, em 4 ou 5 |

### O que o piloto joga para confirmar
1. **A pior em chefe,** níveis 10 e 30 da tabela: Domingos não cai em menos de 60% do tempo da Fila gelada.
2. **A pior em cinco,** nível 30, contra a Fogueira com as mesmas peças: no máximo uma vez e meia mais depressa.
3. **"Ficar de pé",** nível 20: parado no meio de cinco, tem de cair.
4. **Dano de lacaio** com e sem o Avançar, contra o vale de hoje (lá o Avançar multiplica à parte; aqui soma com a árvore), e quantos ficam de pé: as builds de exército dependem disto.
5. **A pior em defesa,** níveis 20 e 30: os segundos até cair, parado e a jogar. E quanto se apanha com Mortalha, Cinza e Cova a cova, uma de cada vez. É o maior palpite.
6. **A pior em dano e defesa juntos,** nível 30: um grupo de cinco e Domingos sem cair não pode ser rotina.
7. **Dízimo maior, Osso limpo e Cova que paga:** quantos erguer a mais dão. Se nenhum, trocam de número.
8. Corpos por minuto na Pira, e quedas por minuto (a barra da Ultimate).

### As builds
<!-- BUILDS -->
| Build | Caminho | Arma | Habilidades | Ultimate | Joias | Leva |
|---|---|---|---|---|---|---|
| **Fogueira** | Pira | Vara de cinza | Estalar ossos, Vala aberta, Cortejo, Cova antiga | Vala comum | Da colheita 4 | 1 |
| **Fila gelada** | Procissão | Báculo | Toque de avançar, Cortejo, Estalar ossos, Ceifa geral | Cabido | Do escrivão 4 | 1 |
| **Coveiro** | Pira | A Quarenta e Uma | Cova antiga, Estalar ossos, De cova a cova, Cortejo | Ossário de pé | Do coveiro 4 | 1 |
| **Lâmina de gelo** | Mão Fria | Báculo | Sopro frio, Estalar ossos, Toque de avançar, Chão de vidro | Noite branca | Da geada 2 + Do escrivão 2 | 2 |
| **Ossada** | Procissão | Varapau do Lopo | Estalar ossos, Cortejo, Toque de avançar, Costelas da terra | Ossário de pé | Do sineiro 4 | 2 |
| **Ofício de trevas** | Pira | A do Meio | Vela posta, Apagar, Estalar ossos, Rasto de cera | Ofício de trevas | Do ofício 4 | 2 |
| **Trovoada** | Pira | Vara de cinza | Estalar ossos, Sopro frio, Corrente do livro, Cortejo | Dia de ira | Do sineiro 4 | 3 |
| **Ceifeiro** | Silêncio | Meia-lua de São Miguel | Pegada fria, Tirar o calor, Mortalha, Alcunha | Noite branca | Do peregrino 4 | 4 |
| **Três trovões** | Abade | Báculo | Toque de avançar, Sopro frio, Mortalha, Mandador | Cabido | Do cárcere 4 | 5 |
| **Fogo-fátuo** | Cova Rasa | Vara de cinza | Vala aberta, Estalar ossos, Mortalha, Bolor | Vala comum | Da geada 4 | 5 |
| **Vapor** | Silêncio | Castiçal de trevas | Sopro frio, Vala aberta, Mortalha, Apagar | Ofício de trevas | Do cárcere 2 + Da colheita 2 | 5 |
| **Matraca** | Procissão | Matraca de Sexta-feira | Toque de avançar, Ceifa geral, Mandador, Alcunha | Cabido | Do escrivão 2 + Do sineiro 2 | 5 |
| **Vigília** | Abade | Báculo | Toque de avançar, Sopro frio, Mandador, Estilhaço | Cabido | Do cárcere 2 + Do escrivão 2 | 5 |
| **Rasura** | Mão Fria | Raspadeira do Noviço | Alcunha, Estilhaço, Corrente do livro, Calar | Dia de ira | Da trovoada 4 | 6 |
| **Vidro** | Mão Fria | Gadanha de centeio | Chão de vidro, Estilhaço, Mó de ossos, Pegada fria | Ossário de pé | Do peregrino 2 + Da geada 2 | 7 |
| **Vala de peste** | Cova Rasa | Pá de cova | Bolor, Vala aberta, De cova a cova, Costelas da terra | Vala comum | Do coveiro 4 | 8 |
| **Cego** | Abade | Matraca de trevas | Cinza nos olhos, Costelas da terra, Mó de ossos, Toque de avançar | Cabido | Do cárcere 4 | 8 |
<!-- FIM BUILDS -->

## O que não faz
- Não mede: isso é o diário e o piloto.
- Não fala de tranqueira, sino nem alarme: `../defesas.md`.

## Com quem se liga
Com todos. Catálogos: [combate](dados/comum/jogo/combate.json), [builds](dados/necromante/builds.json).
