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
| Golpe mandado | Grimório, Cilício do Avesso, Do escrivão (4) |
| Giro a mais | Terceira badalada, Meia-lua |
| Chama a atenção | Cerco, Mandador que chama, Deixa a cova, Cabido em roda |
| Corpo vale dois | A Quarenta e Uma, Vala comum |
| Segunda chance | Noite branca, Última vela, Relicário: uma a cada 60 s |

4. **Tetos:** recarga, 40%; menos dano recebido, 25%; Vulnerável, +50%; crítico, 50% de chance e +150% de dano. Recarga nunca abaixo de 2,5 s.
5. **O que eles tiram dele:** `golpe × (1 − menos dano) × (1 − resistência)`.

### Crítico
6. **5% de chance, metade a mais de dano,** para começar. Sobe por peça, árvore, atributo e Varinha.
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
**Nível 5** (peça 1.5, vale). Meio: 27 de dano por segundo em um, 45 em cinco; aguenta 16.5 s.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 83% | 90% | 105% | 4.5 s | 12.0 s | 18.0 s |
| Lâmina de gelo | 104% | 122% | 106% | 3.6 s | 9.6 s | 14.3 s |
| Fila gelada | 121% | 103% | 91% | 3.1 s | 8.2 s | 13.6 s |
| Ossada | 124% | 107% | 100% | 3.0 s | 8.1 s | 13.5 s |
| Trovoada | 75% | 101% | 102% | 5.0 s | 13.3 s | 20.0 s |
| Três trovões | 102% | 93% | 101% | 3.7 s | 9.8 s | 14.7 s |
| Fogo-fátuo | 83% | 98% | 106% | 4.5 s | 12.0 s | 18.0 s |
| Vapor | 95% | 114% | 87% | 4.0 s | 10.6 s | 15.9 s |
| Coveiro | 91% | 81% | 93% | 4.1 s | 11.0 s | 16.5 s |
| Ofício de trevas | 77% | 93% | 92% | 4.8 s | 12.9 s | 19.4 s |
| Ceifeiro | 92% | 135% | 77% | 4.1 s | 10.8 s | 16.3 s |
| Mestre dos mortos | 108% | 88% | 96% | 3.5 s | 9.2 s | 14.1 s |
| Atirador | 100% | 103% | 101% | 3.7 s | 10.0 s | 15.0 s |
| Vala de peste | 107% | 100% | 116% | 3.5 s | 9.4 s | 14.2 s |
| Vidro | 102% | 116% | 95% | 3.7 s | 9.8 s | 14.7 s |
| Cego | 100% | 88% | 96% | 3.8 s | 10.0 s | 15.1 s |
| Vigília | 107% | 100% | 103% | 3.5 s | 9.3 s | 14.2 s |

**Nível 10** (peça 3, Inverno 1). Meio: 48 de dano por segundo em um, 85 em cinco; aguenta 10.9 s.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 84% | 100% | 100% | 5.3 s | 14.1 s | 21.2 s |
| Lâmina de gelo | 100% | 113% | 130% | 4.5 s | 11.9 s | 17.9 s |
| Fila gelada | 121% | 94% | 84% | 3.7 s | 9.8 s | 15.0 s |
| Ossada | 126% | 97% | 100% | 3.5 s | 9.4 s | 14.6 s |
| Trovoada | 80% | 116% | 96% | 5.6 s | 14.9 s | 22.4 s |
| Três trovões | 93% | 85% | 100% | 4.8 s | 12.7 s | 19.0 s |
| Fogo-fátuo | 88% | 107% | 112% | 5.0 s | 13.4 s | 20.1 s |
| Vapor | 111% | 116% | 114% | 4.0 s | 10.7 s | 16.8 s |
| Coveiro | 102% | 84% | 83% | 4.4 s | 11.6 s | 17.4 s |
| Ofício de trevas | 100% | 134% | 81% | 4.4 s | 11.8 s | 18.1 s |
| Ceifeiro | 97% | 126% | 110% | 4.6 s | 12.3 s | 18.4 s |
| Mestre dos mortos | 119% | 79% | 82% | 3.7 s | 9.9 s | 15.2 s |
| Atirador | 82% | 89% | 96% | 5.4 s | 14.5 s | 21.7 s |
| Vala de peste | 90% | 89% | 115% | 4.9 s | 13.1 s | 19.6 s |
| Vidro | 107% | 122% | 81% | 4.2 s | 11.1 s | 16.7 s |
| Cego | 111% | 102% | 123% | 4.0 s | 10.7 s | 16.0 s |
| Vigília | 102% | 92% | 94% | 4.3 s | 11.6 s | 17.3 s |

**Nível 20** (peça 5, Inverno 3). Meio: 113 de dano por segundo em um, 213 em cinco; aguenta 10.4 s.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 88% | 113% | 98% | 4.2 s | 11.2 s | 16.7 s |
| Lâmina de gelo | 84% | 100% | 158% | 4.4 s | 11.8 s | 17.7 s |
| Fila gelada | 131% | 91% | 80% | 2.8 s | 7.5 s | 13.2 s |
| Ossada | 101% | 85% | 100% | 3.7 s | 9.8 s | 14.9 s |
| Trovoada | 78% | 141% | 89% | 4.7 s | 12.6 s | 18.8 s |
| Três trovões | 111% | 100% | 91% | 3.3 s | 8.8 s | 14.2 s |
| Fogo-fátuo | 79% | 91% | 114% | 4.6 s | 12.4 s | 18.6 s |
| Vapor | 100% | 98% | 103% | 3.7 s | 9.8 s | 15.9 s |
| Coveiro | 115% | 103% | 81% | 3.2 s | 8.5 s | 14.0 s |
| Ofício de trevas | 93% | 127% | 76% | 4.0 s | 10.6 s | 16.7 s |
| Ceifeiro | 93% | 138% | 124% | 4.0 s | 10.6 s | 16.2 s |
| Mestre dos mortos | 124% | 82% | 85% | 3.0 s | 8.0 s | 13.5 s |
| Atirador | 98% | 86% | 110% | 3.8 s | 10.1 s | 15.9 s |
| Vala de peste | 102% | 91% | 120% | 3.6 s | 9.6 s | 15.1 s |
| Vidro | 78% | 101% | 105% | 4.7 s | 12.6 s | 18.9 s |
| Cego | 107% | 104% | 130% | 3.4 s | 9.2 s | 14.5 s |
| Vigília | 115% | 94% | 95% | 3.2 s | 8.6 s | 14.1 s |

**Nível 30** (peça 6, Inverno 6). Meio: 188 de dano por segundo em um, 386 em cinco; aguenta 10.2 s.

| Build | Num só | Em cinco | Média | Aguenta | Pico | Ele / habilidades / lacaios / estados | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|---|---|---|
| Fogueira | 84% | 108% | **96%** | 99% | 402 | 18 / 61 / 9 / 12% | 4.4 s | 11.7 s | 17.6 s |
| Lâmina de gelo | 87% | 95% | **91%** | 166% | 498 | 43 / 41 / 16 / 0% | 4.3 s | 11.3 s | 17.2 s |
| Fila gelada | 137% | 95% | **116%** | 82% | 131 | 20 / 27 / 52 / 0% | 2.7 s | 7.2 s | 13.0 s |
| Ossada | 111% | 88% | **100%** | 100% | 243 | 23 / 39 / 38 / 1% | 3.3 s | 8.8 s | 14.2 s |
| Trovoada | 82% | 154% | **118%** | 93% | 450 | 12 / 69 / 5 / 14% | 4.5 s | 12.0 s | 18.1 s |
| Três trovões | 112% | 93% | **102%** | 96% | 296 | 18 / 12 / 56 / 14% | 3.3 s | 8.8 s | 14.1 s |
| Fogo-fátuo | 94% | 113% | **104%** | 124% | 345 | 12 / 70 / 7 / 11% | 3.9 s | 10.5 s | 15.8 s |
| Vapor | 100% | 97% | **98%** | 103% | 616 | 52 / 36 / 0 / 12% | 3.7 s | 9.8 s | 15.8 s |
| Coveiro | 122% | 107% | **115%** | 85% | 682 | 16 / 67 / 9 / 7% | 3.0 s | 8.0 s | 13.6 s |
| Ofício de trevas | 99% | 137% | **118%** | 79% | 686 | 9 / 72 / 6 / 14% | 3.7 s | 9.9 s | 15.9 s |
| Ceifeiro | 96% | 137% | **116%** | 122% | 460 | 71 / 12 / 0 / 18% | 3.8 s | 10.2 s | 15.8 s |
| Mestre dos mortos | 124% | 75% | **100%** | 87% | 44 | 10 / 23 / 67 / 1% | 3.0 s | 7.9 s | 13.5 s |
| Atirador | 113% | 100% | **106%** | 105% | 566 | 31 / 49 / 9 / 11% | 3.3 s | 8.7 s | 14.5 s |
| Vala de peste | 96% | 86% | **91%** | 119% | 285 | 25 / 57 / 9 / 10% | 3.9 s | 10.3 s | 15.7 s |
| Vidro | 82% | 105% | **93%** | 104% | 421 | 44 / 46 / 7 / 3% | 4.5 s | 12.0 s | 18.0 s |
| Cego | 111% | 106% | **108%** | 132% | 320 | 18 / 36 / 45 / 2% | 3.3 s | 8.9 s | 14.2 s |
| Vigília | 112% | 93% | **103%** | 96% | 223 | 23 / 30 / 46 / 0% | 3.3 s | 8.8 s | 14.2 s |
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
| Três trovões | Cabido | +5% | 1.2 vezes o normal | 12% da vida |
| Fogo-fátuo | Vala comum | +21% | 1.8 vezes o normal | 20% da vida |
| Vapor | Ofício de trevas | +14% | 1.9 vezes o normal | 20% da vida |
| Coveiro | Ossário de pé | +30% | 2.3 vezes o normal | 20% da vida |
| Ofício de trevas | Ofício de trevas | +21% | 2.0 vezes o normal | 20% da vida |
| Ceifeiro | Noite branca | +8% | 1.8 vezes o normal | 6% da vida |
| Mestre dos mortos | Cabido | +4% | 1.2 vezes o normal | 14% da vida |
| Atirador | Dia de ira | +16% | 1.9 vezes o normal | 20% da vida |
| Vala de peste | Vala comum | +19% | 1.9 vezes o normal | 20% da vida |
| Vidro | Ossário de pé | +15% | 1.6 vezes o normal | 20% da vida |
| Cego | Cabido | +4% | 1.1 vezes o normal | 11% da vida |
| Vigília | Cabido | +5% | 1.2 vezes o normal | 13% da vida |
<!-- FIM ULTIMATE -->

### Entre classes
Cada classe nua, no nível 1, contra o Necromante. Mesma faixa.
<!-- CLASSES -->
| Classe | Num só | Em cinco |
|---|---|---|
| Necromante | 100% | 100% |
| Cavaleiro da Morte | 108% | 97% |
| Bruxa das Águas | 103% | 100% |
| Bruxa do Fogo | 105% | 109% |
| Clérigo Sombrio | 100% | 89% |
| Caçador Sombrio | 100% | 91% |
<!-- FIM CLASSES -->

### Arma contra arma
**No Necromante:** as mesmas 17 builds, no nível 30, trocando só a arma. A média tem de ficar na faixa do item 20.
<!-- ARMAS -->
| Arma | Golpe dele, num só | Golpe dele, em cinco | A build inteira, num só | Em cinco | Média |
|---|---|---|---|---|---|
| Cajado | 51 | 106 | 111% | 110% | **111%** |
| Pá | 56 | 77 | 121% | 99% | **110%** |
| Tenebrário | 34 | 72 | 101% | 99% | **100%** |
| Varinha | 44 | 78 | 102% | 100% | **101%** |
| Varinha de três pontas | 32 | 79 | 93% | 99% | **96%** |
| Foice | 35 | 100 | 98% | 112% | **105%** |
| Foice de corrente | 40 | 93 | 100% | 105% | **103%** |
| Grimório | 20 | 47 | 88% | 94% | **91%** |
| Grimório dos gritos | 32 | 72 | 99% | 101% | **100%** |
<!-- FIM ARMAS -->
Pá e Cajado ferem mais porque ele tem de estar colado. O Grimório fere menos com a mão; a vantagem dele cresce com quem veste para lacaio ou magia. **O simulador não vê a distância:** a Varinha está no meio de propósito, e o piloto diz se atirar de 8 m vale demais.

**Em todas as classes,** a arma nua, no nível 1, sem o que ela provoca.
<!-- NUAS -->
| Classe | Arma | Num só, por segundo | Em cinco | Contra o meio da classe | Alcance |
|---|---|---|---|---|---|
| **Necromante** | Cajado | 9.2 | 17.0 | 129% | 2 m |
|  | Pá | 10.1 | 12.3 | 118% | 1.8 m |
|  | Tenebrário | 6.3 | 12.1 | 90% | 3.5 m |
|  | Varinha | 7.9 | 12.6 | 103% | 8 m |
|  | Varinha de três pontas | 6.2 | 13.5 | 95% | 6 m |
|  | Foice | 5.3 | 13.5 | 89% | 2.6 m |
|  | Foice de corrente | 7.3 | 15.0 | 108% | 5 m |
|  | Grimório | 4.4 | 9.3 | 66% | 6 m |
|  | Grimório dos gritos | 7.0 | 14.1 | 103% | 7 m |
| **Cavaleiro da Morte** | Espada e escudo | 9.5 | 14.3 | 115% | 1.7 m |
|  | Escudo de espinhos | 7.7 | 12.3 | 97% | 1.6 m |
|  | Machado de guerra | 8.4 | 14.1 | 108% | 2.1 m |
|  | Machado do carrasco | 10.5 | 10.1 | 104% | 2.2 m |
|  | Lança | 8.8 | 11.9 | 101% | 2.8 m |
|  | Alabarda | 6.6 | 13.9 | 97% | 2.9 m |
|  | Maça | 8.5 | 9.3 | 89% | 1.5 m |
|  | Maça de espinhos | 7.6 | 10.9 | 90% | 1.5 m |
| **Bruxa das Águas** | Tridente | 8.8 | 11.1 | 120% | 2.7 m |
|  | Arpão | 7.3 | 8.6 | 97% | 7 m |
|  | Chicote de água | 6.1 | 10.7 | 98% | 4.5 m |
|  | Corrente da âncora | 5.3 | 13.0 | 104% | 3.6 m |
|  | Adagas | 8.3 | 6.9 | 95% | 1.4 m |
|  | Adagas de gelo | 6.6 | 8.3 | 90% | 6 m |
|  | Orbe da maré | 5.5 | 11.1 | 96% | 5 m |
|  | Orbe da tempestade | 6.6 | 10.6 | 101% | 7 m |
| **Bruxa do Fogo** | Mangual em chamas | 4.7 | 10.2 | 91% | 3 m |
|  | Mangual de duas bolas | 7.3 | 10.4 | 113% | 2.4 m |
|  | Tocha | 6.6 | 9.4 | 103% | 1.6 m |
|  | Tocha de duas pontas | 6.5 | 10.4 | 107% | 2.2 m |
|  | Frasco de fogo | 5.4 | 9.1 | 91% | 7 m |
|  | Frasco de fumo | 4.9 | 8.6 | 85% | 7 m |
|  | Bastão de brasas | 5.9 | 8.9 | 94% | 6 m |
|  | Gancho em brasa | 7.7 | 10.4 | 117% | 2.4 m |
| **Clérigo Sombrio** | Cetro | 7.7 | 11.0 | 101% | 2.2 m |
|  | Cetro de raios | 6.3 | 12.2 | 96% | 5 m |
|  | Livro de maldições | 7.9 | 7.9 | 89% | 8 m |
|  | Livro acorrentado | 6.6 | 15.0 | 110% | 2.6 m |
|  | Martelo | 7.1 | 11.9 | 100% | 1.8 m |
|  | Martelo de guerra | 6.8 | 16.0 | 115% | 2.4 m |
|  | Besta | 8.8 | 8.9 | 100% | 11 m |
|  | Besta de três virotes | 6.0 | 11.1 | 89% | 8 m |
| **Caçador Sombrio** | Arco | 8.1 | 7.8 | 94% | 10 m |
|  | Arco longo | 7.9 | 12.6 | 117% | 13 m |
|  | Adagas duplas | 9.0 | 9.9 | 111% | 1.5 m |
|  | Facas de arremesso | 6.8 | 10.0 | 97% | 6 m |
|  | Besta de mão | 8.3 | 7.6 | 94% | 7 m |
|  | Duas bestas de mão | 7.6 | 9.9 | 101% | 7 m |
|  | Armadilha de dentes | 7.6 | 9.6 | 100% | 5 m |
|  | Armadilha de espinhos | 4.9 | 10.6 | 87% | 5 m |
<!-- FIM NUAS -->

### A procura do que quebra
<!-- QUEBRA -->
| Nível | O que se procurou | Pior achada | Contra o meio | Contra a melhor build bem vestida | Chefe cai em | Passa? |
|---|---|---|---|---|---|---|
| 5 | Dano num só, em chefe | Procissão, Toque de avançar (Cerco), Chão de vidro (Vidro comprido), Estilhaço (Vai e volta), Tirar o calor (Até ao fim), Ultimate Ossário de pé (Gigante que desaba); Pá de cova de fogo, Maré, Lâmina larga, Passagem fechada, Ninguém cai sozinho, Hora certa, Ferida aberta; Da campainha 2, Da trovoada 2 | 162% | 107% | 12.1 s; no meio, 15.0 s | sim |
| 5 | Dano em cinco | Silêncio, Bolor (Bolor que corre), Corrente do livro (Dois elos), Sopro frio (Geada), Cova antiga (Cova que ergue), Ultimate Ofício de trevas (Uma por irmão); Foice de guerra de raio, Ninguém cai sozinho, Fio de fora, Pão repartido, Olho de copista, Colheita larga, Vento de volta; Do coveiro 2, Da colheita 2 | 151% | 104% | – | sim |
| 10 | Dano num só, em chefe | Procissão, Estalar ossos (Estouro largo), Ceifa geral (Ceifa de três), Rasto de cera (Rasto que fecha), Toque de avançar (Cerco), Ultimate Vala comum (Vala que engole); Pá de cova de fogo, Brasa funda, Capuz do Peregrino, Ferro preso, Mão que marca, Corda cortada, Ordem que rende; Da trovoada 2, Do ofício 2 | 242% | 137% | 11.3 s; no meio, 17.9 s | sim |
| 10 | Dano em cinco | Silêncio, Cinza nos olhos (Cinza de susto), Chão de vidro (Vidro fino), Corrente do livro (Dois elos), Costelas da terra (Lascas), Ultimate Ofício de trevas (Trevas lentas); Foice de guerra de fogo, Terceira badalada, Fio de fora, Ferida aberta, Água parada, Ferro preso, Véspera; Da geada 4 | 216% | 125% | – | sim |
| 20 | Dano num só, em chefe | Procissão, Toque de avançar (Carga), Tirar o calor (Tirar e dar), Cortejo (Cortejo de guerra), Ceifa geral (Ceifa de três), Ultimate Vala comum (Vala que devolve); Varinha de osso de fogo, Mão que marca, Compasso da ceifa, Cilício do Avesso, Primeiro da fila, Dois de uma vez, Erguer andando; Da geada 2, Da campainha 2 | 274% | 129% | 9.8 s; no meio, 15.9 s | sim |
| 20 | Dano em cinco | Pira, Toque de avançar (Carga), Tirar o calor (De três), Estalar ossos (Estouro largo), Mó de ossos (Mó que volta), Ultimate Dia de ira (Ira que passa); Grimório negro de podridao, Mó faminta, Voz alta, Hora certa, Estouro em cadeia, Passo de claustro, Ordem que rende; Da campainha 2, Do coveiro 2 | 236% | 128% | – | sim |
| 30 | Dano num só, em chefe | Procissão, Tirar o calor (Tirar e dar), Toque de avançar (Carga), Estalar ossos (Estouro seco), Alcunha (Dita alto), Ultimate Vala comum (Vala que devolve); Pá de cova de fogo, Pena de garça, Brasa funda, Cilício do Avesso, Terceira badalada, Osso que volta, Véspera; Do coveiro 4 | 266% | 123% | 9.9 s; no meio, 15.7 s | sim |
| 30 | Dano em cinco | Cova Rasa, Alcunha (Alcunha da casa), Apagar (Guardar o lume), Cinza nos olhos (Cinza acesa), Mó de ossos (Mó que volta), Ultimate Ossário de pé (Gigante que desaba); Grimório negro de fogo, Mó faminta, Resto da hora, Passagem fechada, Voz alta, Colheita larga, Passo de claustro; Da colheita 4 | 279% | 132% | – | sim |

**As mesmas 17 builds com as melhores peças, contra o meio de hoje.** Num só: nível 5, 111% (a melhor, 151%); nível 10, 136% (a melhor, 176%); nível 20, 131% (a melhor, 212%); nível 30, 145% (a melhor, 217%). Em cinco: nível 5, 121% (a melhor, 146%); nível 10, 140% (a melhor, 173%); nível 20, 136% (a melhor, 185%); nível 30, 149% (a melhor, 211%).

**Defesa: parado no meio de cinco pessoas comuns**

| Nível | O que se procurou | Pior achada | Aguenta cinco | Contra o meio | Dano em cinco | Contra a melhor build bem vestida | Cura / perda | Passa? |
|---|---|---|---|---|---|---|---|---|
| 5 | Ficar de pé | Abade, Vela posta (Vela que anda), Cortejo (Cortejo de guerra), Vala aberta (Vala funda), Toque de avançar (Roda), Ultimate Cabido (Cabido calado); Pá de cova de frio, Pena de garça, Terceira badalada, Dois de uma vez, Mão que marca, Ferro preso, Passagem fechada; Do escrivão 4 | 21 s; no meio, 17 s | 130% | 76% | 110% | 13% | sim |
| 5 | Dano e defesa ao mesmo tempo | Mão Fria, Corrente do livro (Pelo osso), Costelas da terra (Grade), Mortalha (Linho repartido), Sopro frio (Sopro longo), Ultimate Cabido (Cabido calado); Foice de guerra de raio, Elo solto, Mão que marca, Última vela, Água parada, Pão repartido, Dois de uma vez; Da geada 2, Da campainha 2 | 18 s; no meio, 17 s | 112% | 142% | 101% | 9% | sim |
| 10 | Ficar de pé | Abade, Pegada fria (Duas pegadas), Cinza nos olhos (Cinza de susto), Mortalha (Linho curto), De cova a cova (Chega batendo), Ultimate Noite branca (Noite que quebra); Varinha de prata de raio, Ninguém cai sozinho, Coifa dos Quarenta e Um Pontos, Ferro preso, Tiro fundo, Última vela, Passo atrás; Do escrivão 2, Da colheita 2 | 28 s; no meio, 11 s | 256% | 72% | 128% | 12% | sim |
| 10 | Dano e defesa ao mesmo tempo | Mão Fria, Cinza nos olhos (Cinza acesa), Mó de ossos (Nora), Chão de vidro (Vidro dele), Estalar ossos (Estouro largo), Ultimate Noite branca (Noite que quebra); Foice de guerra de podridao, Brasa funda, Terceira badalada, Colheita larga, Água parada, Ferro preso, Ferida aberta; Do ofício 2, Do escrivão 2 | 20 s; no meio, 11 s | 181% | 162% | 117% | 7% | sim |
| 20 | Ficar de pé | Abade, Mortalha (Linho que gela), Estalar ossos (Estouro que prende), Vala aberta (Vala funda), Toque de avançar (Roda), Ultimate Noite branca (Noite que quebra); Varinha de prata de podridao, Linho pesado, Tiro fundo, Ferro preso, Ninguém cai sozinho, Joelheiras de Quem Enterrou, Corda cortada; Do peregrino 2, Do cárcere 2 | 35 s; no meio, 10 s | 334% | 53% | 134% | 10% | sim |
| 20 | Dano e defesa ao mesmo tempo | Cova Rasa, Toque de avançar (Carga), Mortalha (Linho que gela), Mó de ossos (Mó que volta), Estalar ossos (Estouro largo), Ultimate Noite branca (Noite que quebra); Grimório negro de raio, Voz alta, Mó faminta, Ferro preso, Brasa funda, Passo de claustro, Véspera; Do cárcere 2, Do peregrino 2 | 23 s; no meio, 10 s | 219% | 177% | 120% | 5% | sim |
| 30 | Ficar de pé | Abade, De cova a cova (Leva os dele), Toque de avançar (Roda), Mortalha (Linho que gela), Vala aberta (Vala funda), Ultimate Noite branca (Noite dos mortos); Grimório negro, Terra na boca, Voz alta, Corda cortada, Ninguém cai sozinho, Joelheiras de Quem Enterrou, Ferro preso; Do peregrino 2, Do cárcere 2 | 44 s; no meio, 10 s | 425% | 41% | 149% | 10% | sim |
| 30 | Dano e defesa ao mesmo tempo | Abade, Mortalha (Linho que gela), Toque de avançar (Carga), Estilhaço (Vai e volta), Mó de ossos (Mó que volta), Ultimate Noite branca (Noite que quebra); Grimório negro de raio, Mó faminta, Lasca dobrada, Colheita larga, Voz alta, Passo de claustro, Erguer andando; Da colheita 4 | 27 s; no meio, 10 s | 264% | 195% | 134% | 5% | sim |

**As mesmas 17 builds vestidas para aguentar, contra o meio de hoje:** nível 5, 110% (a melhor, 119%); nível 10, 136% (a melhor, 200%); nível 20, 174% (a melhor, 249%); nível 30, 217% (a melhor, 285%).

**A que menos aguenta, das 17:** nível 5, Ceifeiro, 77%; nível 10, Vidro, 81%; nível 20, Ofício de trevas, 76%; nível 30, Ofício de trevas, 79%.
<!-- FIM QUEBRA -->

**Limites provisórios.** Foram escolhidos depois de ver os resultados. Só o piloto, jogando a pior combinação, os confirma. A distância até o meio é grande e não se esconde: em dano, até 279% (294% noutra procura) do meio; em defesa, até 425% (448% noutra procura). No nível 30 a pior em defesa fica a 149% da melhor vestida, e o limite é 150%: está encostada, e é a primeira que o piloto deve jogar.

**Por que não se mede contra o meio.** Trocar só as peças da mesma build já leva a melhor delas a 217% do meio em dano e a 285% em defesa. Um limite de 2 vezes o meio em defesa proibiria vestir-se para aguentar.

**Uma das piores em defesa refeita à mão** (a da procura de 24 de dezembro, com a mesma duração que a de agora), nível 30, Inverno 6: cinco pessoas dão 120,5 × 0,42 = 50,6 por segundo. Menos dano: × 0,75. O que não chega: Mortalha 30% do tempo, parar 15%, Lentidão e peças 32%, ou seja × 0,70 × 0,845 × 0,68 = × 0,40. Ficam 15,3 por segundo, menos 1,65 de cura. Calor 444, mais um quarto da Noite branca: 556 ÷ 13,7 = 41 s, e 3 s de gelo: **44 s**, igual ao simulador. No meio são 10 s.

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
8. **A Varinha a 8 m,** contra o Cajado: calor perdido por luta e tempo por grupo. Se atirar de longe deixar de custar, baixa-se o alcance, e não o dano.
9. **O Grimório:** quantos golpes mandados saem mesmo por segundo, e se os 3,0 s da série se cumprem.
10. Corpos por minuto na Pira, e quedas por minuto (a barra da Ultimate).

### As builds
<!-- BUILDS -->
| Build | Caminho | Arma | Habilidades | Ultimate | Joias | Leva |
|---|---|---|---|---|---|---|
| **Fogueira** | Pira | Vara de cinza | Estalar ossos, Vala aberta, Cortejo, Cova antiga | Vala comum | Da colheita 4 | 1 |
| **Fila gelada** | Procissão | Báculo | Toque de avançar, Cortejo, Estalar ossos, Ceifa geral | Cabido | Do escrivão 4 | 1 |
| **Coveiro** | Pira | A Quarenta e Uma | Cova antiga, Estalar ossos, De cova a cova, Cortejo | Ossário de pé | Do coveiro 4 | 1 |
| **Lâmina de gelo** | Mão Fria | Báculo | Sopro frio, Estalar ossos, Toque de avançar, Chão de vidro | Noite branca | Da geada 2 + Do escrivão 2 | 2 |
| **Ossada** | Procissão | Varapau do Lopo | Estalar ossos, Cortejo, Toque de avançar, Costelas da terra | Ossário de pé | Da campainha 4 | 2 |
| **Ofício de trevas** | Pira | A do Meio | Vela posta, Apagar, Estalar ossos, Rasto de cera | Ofício de trevas | Do ofício 4 | 2 |
| **Trovoada** | Pira | Vara de cinza | Estalar ossos, Sopro frio, Corrente do livro, Cortejo | Dia de ira | Da campainha 4 | 3 |
| **Ceifeiro** | Silêncio | Meia-lua de São João | Pegada fria, Tirar o calor, Mortalha, Alcunha | Noite branca | Do peregrino 4 | 4 |
| **Três trovões** | Abade | Varinha de osso | Toque de avançar, Sopro frio, Mortalha, Mandador | Cabido | Do cárcere 4 | 5 |
| **Fogo-fátuo** | Cova Rasa | Grimório negro | Vala aberta, Estalar ossos, Mortalha, Bolor | Vala comum | Da geada 4 | 5 |
| **Vapor** | Silêncio | Castiçal de trevas | Sopro frio, Vala aberta, Mortalha, Apagar | Ofício de trevas | Do cárcere 2 + Da colheita 2 | 5 |
| **Mestre dos mortos** | Procissão | Livro de Sexta-feira | Toque de avançar, Ceifa geral, Mandador, Alcunha | Cabido | Do escrivão 2 + Da campainha 2 | 5 |
| **Vigília** | Abade | Báculo | Toque de avançar, Sopro frio, Mandador, Estilhaço | Cabido | Do cárcere 2 + Do escrivão 2 | 5 |
| **Atirador** | Mão Fria | Varinha do Noviço | Alcunha, Estilhaço, Corrente do livro, Calar | Dia de ira | Da trovoada 4 | 6 |
| **Vidro** | Mão Fria | Foice do carcereiro | Chão de vidro, Estilhaço, Mó de ossos, Pegada fria | Ossário de pé | Do peregrino 2 + Da geada 2 | 7 |
| **Vala de peste** | Cova Rasa | Pá de cova | Bolor, Vala aberta, De cova a cova, Costelas da terra | Vala comum | Do coveiro 4 | 8 |
| **Cego** | Abade | Varinha de garra | Cinza nos olhos, Costelas da terra, Mó de ossos, Toque de avançar | Cabido | Do cárcere 4 | 8 |
<!-- FIM BUILDS -->

## O que não faz
- Não mede: isso é o diário e o piloto.
- Não fala de tranqueira, sino nem alarme: `../defesas.md`.

## Com quem se liga
Com todos. Catálogos: [combate](dados/comum/jogo/combate.json), [builds](dados/necromante/builds.json).
