# Combate
**O que é.** A conta: do golpe até a vida que se perde. O que foi medido no jogo está no diário `../combate.md`.
**Para que serve.** Para nada quebrar. Todo número de dano passa por aqui, uma vez.

## Decidido
### A fórmula
```
dano = base do golpe                                 a especialização e a variação mudam a base
     × (1 + nível + linhas de dano da peça)          o que se veste: soma
     × (1 + árvore + primário + Vulnerável + poder)  como se joga: soma
     × (1 + dano crítico)    se saiu crítico
     × elemento da pessoa    1,25 fraca, 0,8 resiste
```
1. **Dentro do parêntese soma; entre parênteses multiplica.** São quatro partes, e não seis. "Poder" é todo "bate X% mais": lendário, peça única, as três peças da mesma armadura e o Toque de avançar. O dano base é 15.
2. Quem dá **golpe a mais, alvo a mais ou lacaio a mais** não entra na conta: é outro golpe, que passa por ela.
3. **Do mesmo tipo não soma: vale o maior.** A peça mostra o tipo.

| Tipo | Quem é |
|---|---|
| Marca | Mão que marca, Pena de garça |
| Ânimo dos lacaios | Cinza quente, Pão repartido, Cortejo de guerra, Mandador que ensina, Cilício |
| Alvo a mais de lacaio | Abade, Roçadoura larga, Lâmina larga, Mandador |
| Golpe mandado | Grimório, Cilício do Avesso |
| Giro a mais | Terceira badalada, Meia-lua |
| Chama a atenção | Cerco, Mandador que chama, Deixa a cova, Cabido em roda |
| Corpo vale dois | A Quarenta e Uma, Vala comum |
| Segunda chance | Noite branca, Última vela: uma a cada 60 s |

4. **Tetos:** recarga, 40%; Vulnerável, +50%; crítico, 50% de chance e +150% de dano. Recarga nunca abaixo de 2,5 s. Os das outras linhas: [atributos](atributos.md).
5. **O que eles tiram dele:** `golpe × (1 − armadura) × (1 − passivas) × (1 − resistência) × (1 − Guarda)`. Juntos, nunca mais de **50%**.

### Crítico
6. **5% de chance, metade a mais de dano,** para começar. Sobe por peça, árvore, primário e Varinha.
7. **Sem azar:** a chance enche um balde, e o crítico sai quando ele transborda. Vem entre metade e uma vez e meia do esperado: nunca seca, nunca dois seguidos por sorte.
8. **O crítico certo da sinergia é sempre de metade a mais.** O dano crítico das peças só conta no do balde.
9. Um sorteio por golpe ou conjuro, e não por pessoa. Habilidade e lacaio também dão crítico; os lacaios usam a chance dele, com um balde só para todos.
10. Número maior, com som de osso rachado.

**Toque de avançar.** Aqui o bônus é 112, 146 e 180%, e no jogo de hoje é 100, 130 e 160%. Hoje ele multiplica à parte; aqui soma com a árvore. Com os mesmos dois pontos em dano de lacaio, o livro empata ou ganha por até 1%, do nível 1 ao 9. Custa 15 de mana, com recarga de 12 s.

### O que limita o que se repete
11. **Quem parou descansa.** Congelamento, Atordoamento, Paralisia, Medo e cinza nos olhos param a mesma pessoa uma vez a cada 6 s, seja qual for. Dentro do descanso ela leva o dano na mesma.
    - **Uma proteção de cada vez.** Mortalha, Pegada fria, De cova a cova, Cinza nos olhos, Calar, Costelas, Chão de vidro e tudo o que chama a atenção: usar uma tranca as outras até ela acabar e mais 6 s. Vala, Sopro e Estalar, que o vale já tem, ficam de fora.
    - **Numa pancada só conta a maior redução:** Lentidão, Fraqueza ou menos dano da peça. Não se somam.
12. **Efeito descansa.** Contada do gesto, a recarga nunca é menor que 1,2 vez o que uma ordem dura, 2,6 vezes o que protege e 3 vezes o que enfraquece. É o que o vale já alcança hoje com os 40%: lá nada muda, mas nenhum poder novo passa disto. "Dura mais" não vale nas ordens nem nas proteções. Habilidade de ferir, como o Sopro frio, fica de fora.
13. **Recarga devolvida** entra nos mesmos 40%. Só a Hora certa passa.
14. **Muitas do mesmo ofício:** com 3 habilidades de ferir, a recarga delas demora 30% mais; com 4, 80%. A principal conta e, com 5, custa 25% mais mana. O mesmo para as de proteger e enfraquecer. A tela avisa ao trocar.
15. **Por segundo:** 4 estouros, 6 saltos de raio, 1 golpe mandado por lacaio a cada 2 s, 1 corpo criado a cada 2 s. **Mana devolvida:** 5 por segundo, na média de 5 s, somando corpos, quedas, passivas, lendários, Drenar e Apagar. O golpe e a que volta sozinha não contam.
16. **Ultimate:** tira no máximo 20% da vida de um chefe por uso, e 60% da de gente forte. A recarga não corre enquanto ela dura.
17. **Guarda do chefe:** o que passa de 7% da vida dele por segundo, na média de 3 s, conta um terço.

### Inimigos
18. Vida × (1 + 0,17 por ponto de força da cidade) × dificuldade. Dano nele × (1 + 0,36 por ponto) × **1,5 com força 0; 1,75, 2,2, 2,4 e 3 com 1, 2, 3 e 4 ou mais** (medido com as hordas, 2026-12-27) × dificuldade; contra lacaio, 0,21 e sem o dobro. Nenhum golpe tira mais de 45% da vida dele sem peças. Fácil: 85% da vida e 70% do dano deles; Difícil: 140% e 130%. O Tormento está em `../builds.md`. **Não se sobe inimigo para tapar peça forte.**
19. O que cai: chance e Poder em `tormento.json`.

### Equilíbrio
20. **Faixa:** cada build fica entre 85 e 120% do meio do seu nível, somando um chefe e um grupo de cinco. Cada uma é a melhor em alguma coisa.
21. **Limite da pior combinação em dano:** até uma vez e meia da melhor das 17 builds bem vestida, e nenhum chefe em menos de 60% do tempo do meio.
22. **Limite em defesa:** aguentar cinco até uma vez e meia da melhor das 17 vestida para isso. A cura devolve menos de 60% do que se perde sem contar a poção, e menos de 90% com ela: parado no meio de cinco, sempre se cai. Nenhuma das 17 abaixo de 70% do meio. **Dano e defesa ao mesmo tempo** (raiz de um vezes o outro): também até uma vez e meia da melhor vestida.
23. Fora da faixa, corrige-se a peça ou a especialização, de 5 em 5 pontos.
24. **Só as três builds da etapa 1 estão acertadas.** As outras 14 trazem o valor de hoje e a etapa em que se reveem; não se forçam antes de haver o que medir.

## O que o simulador diz
É **conta**, e o piloto confirma. São duas contas: a vida que se perde contra a que se cura, e a mana que entra contra a que sai. Primeiro pagam-se as habilidades com recarga; o que sobra vira Estilhaço.

**O medido é de antes da vida e da mana,** com o Cajado de perto. Ao lado, a conta. É a primeira coisa que o piloto mede outra vez.
<!-- MEDIDO -->
| Quem | Medido, antes da B1a | Conta, com a B1a | Diferença |
|---|---|---|---|
| Ajudante | 2.0 s | 1.6 s | -22% |
| Restolha | 2.1 s | 1.6 s | -26% |
| Cepo | 3.6 s | 3.1 s | -14% |
| Domingos (chefe) | 16.0 s | 10.2 s | -36% |
<!-- FIM MEDIDO -->

**Medido antes, e ainda usado:** 5,4 lacaios de pé e 60% do dano na pessoa mirada. No meio de cinco, 0,42 golpe por segundo chega nele.
**Suposto:** a parte do tempo em que o golpe dele acerta (45% de perto, 50% a meia distância, 55% de longe); o Estalar segue os corpos que caem e os da Cova; corpo que sobra e vira mana a cada 4 s, 20 s no chefe; quanto cada proteção evita; Poder 15, 30, 50 e 60 nos níveis 5, 10, 20 e 30, com 0, 1, 4 e 6 lendários.
**O dano deles** é o medido na B1a; no Tormento, conta.
**"Num só" é um chefe,** com a Ultimate pronta à chegada. **O simulador não vê** a esquiva, quem é fraco ou resiste ao elemento, a vida dos lacaios, a distância, e quem foge ou chama reforço.
**"Aguenta"** compara quantas vezes o dano de cinco se suporta durante um minuto, com os quatro goles.

### As três da etapa 1, como se jogam já
Só o que existe na etapa 1: sem lendário, sem Ultimate, com o Estilhaço na barra. Contra o meio das três.
<!-- ETAPA1 -->
| Build | Nível 5 | 10 | 15 | Num só, em cinco (15) | Aguenta (15) | Mana: entra, gasta (15) | Estilhaço a cada |
|---|---|---|---|---|---|---|---|
| Fogueira | 104% | 105% | 106% | 93%, 118% | 81% | 8.9, 8.9 por segundo | 3.7 s |
| Fila gelada | 91% | 95% | 96% | 107%, 84% | 87% | 8.1, 8.1 por segundo | 5.5 s |
| Coveiro | 104% | 100% | 99% | 99%, 98% | 132% | 8.3, 8.3 por segundo | 4.4 s |
<!-- FIM ETAPA1 -->

### As catorze a rever
A nota de hoje, sem mexer nelas. Em negrito, o que está fora de 85 a 120%.
<!-- REVER -->
| Build | Se revê na etapa | Nível 5 | 10 | 20 | 30 |
|---|---|---|---|---|---|
| Lâmina de gelo | 3 | 99% | 100% | 91% | 92% |
| Ossada | 3 | 95% | 90% | **82%** | 86% |
| Trovoada | E3 | 100% | 99% | 110% | 111% |
| Três trovões | 4 | 98% | **81%** | 100% | 93% |
| Fogo-fátuo | 4 | 90% | 92% | 90% | 94% |
| Vapor | 4 | 106% | 102% | 95% | 93% |
| Ofício de trevas | 3 | 97% | 115% | 94% | 94% |
| Ceifeiro | 3 | **129%** | 117% | 115% | 119% |
| Mestre dos mortos | 4 | 86% | **79%** | 86% | **81%** |
| Atirador | 2v | 102% | 101% | **126%** | **142%** |
| Vala de peste | 5 e 6 | 102% | 94% | 99% | 88% |
| Vidro | 5 e 6 | 102% | 117% | 115% | **122%** |
| Cego | 5 e 6 | 91% | 109% | 101% | 97% |
| Vigília | 4 | 93% | 96% | 104% | 103% |
<!-- FIM REVER -->

### As dezessete, completas
<!-- TABELA -->
**Nível 5** (Poder 15, Normal). Meio: 36 de dano por segundo em um, 81 em cinco; parado no meio de cinco, cai em 24 s a beber e 9 s sem beber.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 97% | 106% | 90% | 2.8 s | 7.6 s | 13.2 s |
| Lâmina de gelo | 91% | 107% | 103% | 3.0 s | 8.1 s | 13.5 s |
| Fila gelada | 102% | 83% | 88% | 2.7 s | 7.2 s | 12.9 s |
| Ossada | 102% | 89% | 104% | 2.7 s | 7.3 s | 13.0 s |
| Trovoada | 84% | 117% | 101% | 3.3 s | 8.8 s | 13.9 s |
| Três trovões | 106% | 90% | 96% | 2.6 s | 6.9 s | 12.7 s |
| Fogo-fátuo | 87% | 94% | 105% | 3.2 s | 8.5 s | 13.7 s |
| Vapor | 98% | 114% | 81% | 2.8 s | 7.5 s | 13.1 s |
| Coveiro | 111% | 100% | 124% | 2.5 s | 6.7 s | 12.5 s |
| Ofício de trevas | 91% | 102% | 96% | 3.0 s | 8.1 s | 13.5 s |
| Ceifeiro | 120% | 139% | 97% | 2.3 s | 6.2 s | 12.1 s |
| Mestre dos mortos | 93% | 80% | 93% | 3.0 s | 8.0 s | 13.4 s |
| Atirador | 100% | 103% | 112% | 2.8 s | 7.3 s | 13.0 s |
| Vala de peste | 110% | 95% | 136% | 2.5 s | 6.7 s | 12.6 s |
| Vidro | 99% | 105% | 108% | 2.8 s | 7.5 s | 13.1 s |
| Cego | 102% | 79% | 90% | 2.7 s | 7.2 s | 12.9 s |
| Vigília | 100% | 86% | 100% | 2.8 s | 7.4 s | 13.0 s |

**Nível 10** (Poder 30, Tormento 1). Meio: 57 de dano por segundo em um, 119 em cinco; parado no meio de cinco, cai em 30 s a beber e 11 s sem beber.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 86% | 112% | 79% | 4.4 s | 11.6 s | 17.4 s |
| Lâmina de gelo | 88% | 112% | 115% | 4.3 s | 11.4 s | 17.2 s |
| Fila gelada | 112% | 78% | 84% | 3.4 s | 9.0 s | 14.3 s |
| Ossada | 103% | 77% | 111% | 3.7 s | 9.7 s | 14.8 s |
| Trovoada | 83% | 114% | 98% | 4.5 s | 12.0 s | 18.0 s |
| Três trovões | 90% | 73% | 97% | 4.2 s | 11.2 s | 16.8 s |
| Fogo-fátuo | 84% | 100% | 111% | 4.5 s | 11.9 s | 17.9 s |
| Vapor | 109% | 95% | 87% | 3.4 s | 9.2 s | 15.1 s |
| Coveiro | 110% | 88% | 126% | 3.4 s | 9.1 s | 14.4 s |
| Ofício de trevas | 112% | 118% | 88% | 3.4 s | 9.0 s | 14.9 s |
| Ceifeiro | 110% | 124% | 106% | 3.4 s | 9.1 s | 14.3 s |
| Mestre dos mortos | 100% | 58% | 85% | 3.8 s | 10.0 s | 15.3 s |
| Atirador | 93% | 110% | 115% | 4.0 s | 10.8 s | 16.2 s |
| Vala de peste | 98% | 90% | 151% | 3.8 s | 10.2 s | 15.4 s |
| Vidro | 113% | 121% | 103% | 3.3 s | 8.9 s | 14.2 s |
| Cego | 117% | 102% | 100% | 3.2 s | 8.6 s | 13.8 s |
| Vigília | 97% | 95% | 96% | 3.9 s | 10.3 s | 15.5 s |

**Nível 20** (Poder 50, Tormento 3). Meio: 125 de dano por segundo em um, 257 em cinco; parado no meio de cinco, cai em 37 s a beber e 13 s sem beber.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 87% | 118% | 77% | 3.8 s | 10.1 s | 15.5 s |
| Lâmina de gelo | 74% | 108% | 137% | 4.5 s | 12.0 s | 18.0 s |
| Fila gelada | 129% | 85% | 84% | 2.6 s | 6.9 s | 12.8 s |
| Ossada | 82% | 82% | 114% | 4.1 s | 10.9 s | 16.3 s |
| Trovoada | 78% | 143% | 96% | 4.2 s | 11.3 s | 17.2 s |
| Três trovões | 109% | 92% | 88% | 3.1 s | 8.1 s | 13.6 s |
| Fogo-fátuo | 78% | 103% | 114% | 4.3 s | 11.4 s | 17.1 s |
| Vapor | 100% | 89% | 83% | 3.3 s | 8.9 s | 14.8 s |
| Coveiro | 109% | 104% | 138% | 3.1 s | 8.1 s | 13.7 s |
| Ofício de trevas | 88% | 100% | 87% | 3.8 s | 10.0 s | 16.1 s |
| Ceifeiro | 96% | 135% | 121% | 3.5 s | 9.2 s | 14.5 s |
| Mestre dos mortos | 105% | 66% | 93% | 3.2 s | 8.4 s | 13.8 s |
| Atirador | 130% | 122% | 141% | 2.6 s | 6.8 s | 12.9 s |
| Vala de peste | 109% | 89% | 159% | 3.1 s | 8.2 s | 13.8 s |
| Vidro | 100% | 130% | 110% | 3.3 s | 8.9 s | 14.2 s |
| Cego | 105% | 97% | 100% | 3.2 s | 8.4 s | 13.7 s |
| Vigília | 108% | 100% | 95% | 3.1 s | 8.2 s | 13.6 s |

**Nível 30** (Poder 60, Tormento 6). Meio: 210 de dano por segundo em um, 451 em cinco; parado no meio de cinco, cai em 46 s a beber e 15 s sem beber.

| Build | Num só | Em cinco | Média | Aguenta | Pico | Ele / habilidades / lacaios / estados | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|---|---|---|
| Fogueira | 79% | 107% | **93%** | 74% | 334 | 17 / 64 / 6 / 13% | 4.2 s | 11.1 s | 16.7 s |
| Lâmina de gelo | 74% | 111% | **92%** | 127% | 365 | 25 / 61 / 13 / 1% | 4.5 s | 11.9 s | 18.0 s |
| Fila gelada | 132% | 87% | **110%** | 79% | 109 | 16 / 33 / 50 / 1% | 2.5 s | 6.7 s | 12.7 s |
| Ossada | 90% | 82% | **86%** | 107% | 220 | 22 / 45 / 31 / 2% | 3.7 s | 9.8 s | 14.9 s |
| Trovoada | 78% | 143% | **111%** | 93% | 316 | 14 / 65 / 5 / 17% | 4.2 s | 11.3 s | 17.2 s |
| Três trovões | 103% | 84% | **93%** | 87% | 259 | 27 / 9 / 49 / 14% | 3.2 s | 8.6 s | 13.9 s |
| Fogo-fátuo | 79% | 108% | **94%** | 108% | 297 | 13 / 69 / 6 / 12% | 4.2 s | 11.1 s | 16.7 s |
| Vapor | 97% | 89% | **93%** | 76% | 430 | 56 / 32 / 0 / 12% | 3.4 s | 9.1 s | 15.0 s |
| Coveiro | 105% | 97% | **101%** | 135% | 358 | 23 / 61 / 8 / 8% | 3.2 s | 8.4 s | 13.9 s |
| Ofício de trevas | 87% | 100% | **94%** | 82% | 776 | 15 / 64 / 6 / 15% | 3.8 s | 10.1 s | 16.2 s |
| Ceifeiro | 103% | 135% | **119%** | 106% | 367 | 72 / 8 / 0 / 19% | 3.2 s | 8.6 s | 13.8 s |
| Mestre dos mortos | 100% | 62% | **81%** | 88% | 43 | 20 / 19 / 60 / 1% | 3.3 s | 8.8 s | 14.1 s |
| Atirador | 144% | 140% | **142%** | 126% | 607 | 26 / 59 / 6 / 9% | 2.3 s | 6.1 s | 12.3 s |
| Vala de peste | 97% | 80% | **88%** | 145% | 257 | 30 / 51 / 7 / 11% | 3.4 s | 9.0 s | 14.6 s |
| Vidro | 105% | 139% | **122%** | 105% | 570 | 41 / 51 / 5 / 3% | 3.1 s | 8.4 s | 13.9 s |
| Cego | 100% | 93% | **97%** | 100% | 263 | 25 / 31 / 41 / 3% | 3.3 s | 8.8 s | 14.0 s |
| Vigília | 105% | 101% | **103%** | 90% | 238 | 21 / 44 / 35 / 1% | 3.1 s | 8.4 s | 13.7 s |
<!-- FIM TABELA -->

### Ultimate: com e sem
<!-- ULTIMATE -->
| Build | Ultimate | Ela soma, em cinco | Nos segundos dela | Num uso, em chefe |
|---|---|---|---|---|
| Fogueira | Vala comum | +8% | 1.5 vezes o normal | 20% da vida |
| Lâmina de gelo | Noite branca | +4% | 1.8 vezes o normal | 6% da vida |
| Fila gelada | Cabido | +3% | 1.2 vezes o normal | 14% da vida |
| Ossada | Ossário de pé | +9% | 1.7 vezes o normal | 20% da vida |
| Trovoada | Dia de ira | +7% | 1.6 vezes o normal | 20% da vida |
| Três trovões | Cabido | +3% | 1.2 vezes o normal | 11% da vida |
| Fogo-fátuo | Vala comum | +9% | 1.6 vezes o normal | 20% da vida |
| Vapor | Ofício de trevas | +8% | 1.8 vezes o normal | 20% da vida |
| Coveiro | Ossário de pé | +16% | 2.0 vezes o normal | 20% da vida |
| Ofício de trevas | Ofício de trevas | +9% | 1.9 vezes o normal | 20% da vida |
| Ceifeiro | Noite branca | +4% | 1.8 vezes o normal | 8% da vida |
| Mestre dos mortos | Cabido | +3% | 1.2 vezes o normal | 12% da vida |
| Atirador | Dia de ira | +7% | 1.6 vezes o normal | 20% da vida |
| Vala de peste | Vala comum | +10% | 1.6 vezes o normal | 20% da vida |
| Vidro | Ossário de pé | +7% | 1.4 vezes o normal | 20% da vida |
| Cego | Cabido | +3% | 1.1 vezes o normal | 10% da vida |
| Vigília | Cabido | +3% | 1.1 vezes o normal | 13% da vida |
<!-- FIM ULTIMATE -->

### Entre classes
Cada classe nua, no nível 1, contra o Necromante. Mesma faixa.
<!-- CLASSES -->
| Classe | Num só | Em cinco |
|---|---|---|
| Necromante | 100% | 100% |
| Cavaleiro da Morte | 103% | 90% |
| Bruxa das Águas | 100% | 93% |
| Bruxa do Fogo | 97% | 96% |
| Clérigo Sombrio | 98% | 88% |
| Caçador Sombrio | 100% | 86% |
<!-- FIM CLASSES -->

### Arma contra arma
**No Necromante:** as mesmas 17 builds, no nível 30, trocando só a arma. A média tem de ficar na faixa do item 20.
<!-- ARMAS -->
| Arma | Golpe dele, num só | Golpe dele, em cinco | A build inteira, num só | Em cinco | Média | Aguenta | Mana por segundo, sem falhar |
|---|---|---|---|---|---|---|---|
| Cajado | 59 | 113 | 100% | 100% | **100%** | 98% | 9.0 |
| Pá | 74 | 97 | 111% | 97% | **104%** | 114% | 10.6 |
| Tenebrário | 45 | 97 | 96% | 97% | **97%** | 98% | 9.1 |
| Varinha | 64 | 113 | 108% | 100% | **104%** | 103% | 8.6 |
| Varinha de três pontas | 47 | 118 | 98% | 100% | **99%** | 103% | 8.0 |
| Foice | 53 | 147 | 101% | 111% | **106%** | 111% | 10.5 |
| Foice de corrente | 56 | 125 | 101% | 104% | **103%** | 98% | 9.0 |
| Grimório | 32 | 73 | 88% | 94% | **91%** | 98% | 8.3 |
| Grimório dos gritos | 41 | 94 | 94% | 101% | **97%** | 100% | 8.6 |
<!-- FIM ARMAS -->
"Aguenta" já traz a Guarda. O Grimório fere menos com a mão; cresce com quem veste para lacaio ou magia.

**O que o Cajado paga por atirar de longe.** Em cinco, o golpe dele fere um terço menos do que o da Foice; num só, um quinto menos do que o da Pá. Aguenta menos do que as duas e junta menos mana. O simulador acusa se deixar de pagar, mas **não vê a distância:** isso diz o piloto.

**Em todas as classes,** a arma nua, no nível 1, sem o que ela provoca.
<!-- NUAS -->
| Classe | Arma | Num só, por segundo | Em cinco | Contra o meio da classe | Alcance |
|---|---|---|---|---|---|
| **Necromante** | Cajado | 11.9 | 22.7 | 107% | 7 m |
|  | Pá | 14.6 | 19.3 | 112% | 1.8 m |
|  | Tenebrário | 8.6 | 18.1 | 81% | 3.5 m |
|  | Varinha | 12.9 | 22.3 | 111% | 7 m |
|  | Varinha de três pontas | 10.3 | 24.6 | 104% | 5 m |
|  | Foice | 9.0 | 24.6 | 98% | 2.6 m |
|  | Foice de corrente | 11.2 | 25.1 | 109% | 5 m |
|  | Grimório | 7.9 | 18.0 | 78% | 5 m |
|  | Grimório dos gritos | 10.5 | 23.0 | 101% | 5 m |
| **Cavaleiro da Morte** | Espada e escudo | 16.7 | 27.4 | 115% | 1.7 m |
|  | Escudo de espinhos | 13.6 | 23.6 | 97% | 1.6 m |
|  | Machado de guerra | 14.8 | 27.1 | 108% | 2.1 m |
|  | Machado do carrasco | 18.4 | 19.4 | 104% | 2.2 m |
|  | Lança | 15.5 | 22.7 | 101% | 2.8 m |
|  | Alabarda | 11.6 | 26.6 | 97% | 2.9 m |
|  | Maça | 15.0 | 17.8 | 89% | 1.5 m |
|  | Maça de espinhos | 13.4 | 20.8 | 90% | 1.5 m |
| **Bruxa das Águas** | Tridente | 15.5 | 21.3 | 107% | 2.7 m |
|  | Arpão | 15.8 | 20.2 | 106% | 7 m |
|  | Chicote de água | 11.9 | 22.8 | 97% | 4.5 m |
|  | Corrente da âncora | 10.4 | 27.6 | 103% | 3.6 m |
|  | Adagas | 16.0 | 14.6 | 93% | 1.4 m |
|  | Adagas de gelo | 12.9 | 17.7 | 89% | 5 m |
|  | Orbe da cheia | 10.8 | 23.6 | 95% | 5 m |
|  | Orbe da tempestade | 14.2 | 24.7 | 110% | 7 m |
| **Bruxa do Fogo** | Mangual em chamas | 9.1 | 21.5 | 93% | 3 m |
|  | Mangual de duas bolas | 12.8 | 19.8 | 105% | 2.4 m |
|  | Tocha | 11.6 | 18.1 | 96% | 1.6 m |
|  | Tocha de duas pontas | 11.5 | 19.9 | 100% | 2.2 m |
|  | Frasco de fogo | 11.6 | 21.3 | 104% | 7 m |
|  | Frasco de fumo | 10.5 | 20.2 | 96% | 7 m |
|  | Bastão de brasas | 11.5 | 18.9 | 97% | 5 m |
|  | Gancho em brasa | 13.6 | 19.8 | 109% | 2.4 m |
| **Clérigo Sombrio** | Cetro | 13.6 | 21.1 | 92% | 2.2 m |
|  | Cetro de raios | 12.4 | 26.0 | 98% | 5 m |
|  | Livro de maldições | 16.9 | 18.6 | 99% | 7 m |
|  | Livro de ferro | 11.6 | 28.7 | 101% | 2.6 m |
|  | Martelo | 12.4 | 22.7 | 92% | 1.8 m |
|  | Martelo de guerra | 11.9 | 30.5 | 106% | 2.4 m |
|  | Besta | 19.0 | 20.8 | 111% | 7 m |
|  | Besta de três virotes | 12.9 | 25.9 | 100% | 7 m |
| **Caçador Sombrio** | Arco | 17.4 | 18.3 | 104% | 7 m |
|  | Arco longo | 14.2 | 24.7 | 109% | 7 m |
|  | Adagas duplas | 15.9 | 18.9 | 100% | 1.5 m |
|  | Facas de arremesso | 13.3 | 21.3 | 97% | 5 m |
|  | Besta de mão | 17.2 | 17.3 | 101% | 5 m |
|  | Duas bestas de mão | 14.9 | 21.0 | 102% | 5 m |
|  | Armadilha de dentes | 14.9 | 20.4 | 100% | 5 m |
|  | Armadilha de espinhos | 9.5 | 22.5 | 87% | 5 m |
<!-- FIM NUAS -->

### Quantos golpes o deitam
Sem beber nem esquivar, já com o dano medido.
<!-- CAIR -->
| Onde | Nível, Poder | Vida | Lenhador | Ajudante | Vizinha | Os três, com a Guarda |
|---|---|---|---|---|---|---|
| Casal | 1, sem peças | 100 | 4 | 7 | 12 | 5 / 8 / 14 |
| Vilar | 4, 10 | 128 | 3 | 5 | 9 | 4 / 6 / 10 |
| Pedralva | 6, 20 | 150 | 3 | 5 | 9 | 4 / 6 / 10 |
| Última cidade, Normal | 9, 30 | 178 | 4 | 5 | 8 | 4 / 5 / 9 |
| Tormento 6 | 30, 60 | 334 | 4 | 5 | 8 | 5 / 6 / 10 |
<!-- FIM CAIR -->

### A pior da B1b
Só com o que existe nela: leva 1, sem lendário nem única, uma linha certa por peça, no Normal.
<!-- B1B -->
| Nível | O que se procurou | Pior achada | Contra a melhor das três | Menos dano, com Guarda | Cura / perda: sem poção, com poção | Passa? |
|---|---|---|---|---|---|---|
| 5 | Dano num só | Mão Fria, Toque de avançar, Cortejo, Estalar ossos, Estilhaço de osso; Pá de Coveiro; dano, dano, vida máxima, dano, vida dos lacaios, menos recarga | 108% | 20% | 0%, 12% | sim |
| 5 | Dano em cinco | Pira, Estalar ossos, Cova antiga, Toque de avançar, Cortejo; Voz do Abismo; dano, dano, vida dos lacaios, dano, vida máxima, armadura | 100% | 8% | -0%, 9% | sim |
| 5 | Ficar de pé | Mão Fria, Estalar ossos, Toque de avançar, Cova antiga, Cortejo; Pá de Coveiro; roubo de vida, vida máxima, vida máxima, roubo de vida, vida máxima, armadura | 101% | 21% | 12%, 25% | sim |
| 5 | Dano e defesa ao mesmo tempo | Pira, Estalar ossos, Estilhaço de osso, Cortejo, Toque de avançar; Pá de Coveiro; roubo de vida, vida máxima, vida máxima, dano, vida máxima, armadura | 103% | 22% | 11%, 25% | sim |
| 10 | Dano num só | Procissão, Estilhaço de osso, Toque de avançar, Cortejo, Cova antiga; Pá de Coveiro; dano, dano, armadura, dano, vida dos lacaios, menos recarga | 104% | 27% | 0%, 12% | sim |
| 10 | Dano em cinco | Pira, Estalar ossos, Estilhaço de osso, Cova antiga, Toque de avançar; Voz do Abismo; dano, dano, vida máxima, dano, cura da poção, armadura | 106% | 16% | 0%, 11% | sim |
| 10 | Ficar de pé | Mão Fria, Estalar ossos, Estilhaço de osso, Cortejo, Toque de avançar; Pá de Coveiro; dano crítico, vida máxima, vida máxima, roubo de vida, vida máxima, armadura | 102% | 30% | 15%, 33% | sim |
| 10 | Dano e defesa ao mesmo tempo | Pira, Estilhaço de osso, Estalar ossos, Cova antiga, Toque de avançar; Pá de Coveiro; dano, vida máxima, vida máxima, roubo de vida, vida máxima, armadura | 104% | 31% | 15%, 31% | sim |
<!-- FIM B1B -->

### A procura do que quebra, com o livro inteiro
<!-- QUEBRA -->
| Nível | O que se procurou | Pior achada | Contra o meio | Contra a melhor build bem vestida | Chefe cai em | Passa? |
|---|---|---|---|---|---|---|
| 5 | Dano num só, em chefe | Silêncio, Alcunha (Dita alto), Calar (Calar o ferro), Cortejo (Despedida), Rasto de cera (Rasto que fecha), Ultimate Cabido (Cabido em marcha); Pá de Coveiro de fogo, Resto da hora, Terceira badalada, Pão repartido, Alcunha dobrada, Passo de claustro, Última vela; 3 de Couro da Cova | 157% | 118% | 10.7 s; no meio, 13.0 s | sim |
| 5 | Dano em cinco | Silêncio, Cortejo (Cortejo curto), Calar (Calar e ouvir), Mortalha (Linho repartido), Sopro frio (Sopro que recolhe), Ultimate Ossário de pé (Gigante da porta); Foice de Guerra de raio, Geada que passa, Terceira badalada, Passo de claustro, Fio de fora, Ferida aberta, Última vela; 3 de Manto de Finados | 163% | 105% | – | sim |
| 10 | Dano num só, em chefe | Silêncio, Mó de ossos (Nora), Calar (De medo), Pegada fria (Pegada que fica), Vela posta (Vela que cai), Ultimate Dia de ira (Ira dos mortos); Pá de Coveiro de podridao, Terceira badalada, Terra solta, Hora certa, Ninguém cai sozinho, Última vela, Passo de claustro; 3 de Couro da Cova | 224% | 145% | 10.8 s; no meio, 15.3 s | sim |
| 10 | Dano em cinco | Silêncio, Estilhaço de osso (Leque), Estalar ossos (Estouro seco), Cinza nos olhos (Cinza de susto), Sopro frio (Sopro longo), Ultimate Cabido (Cabido calado); Foice de Guerra de raio, Terceira badalada, Lasca dobrada, Véspera, Resto da hora, Vento de volta, Ferro preso; 3 de Manto de Finados | 212% | 128% | – | sim |
| 20 | Dano num só, em chefe | Silêncio, Estilhaço de osso (Crava), Vela posta (Vela que cai), Alcunha (Alcunha da casa), Estalar ossos (Estouro seco), Ultimate Ossário de pé (Gigante que abraça); Varinha de Prata de podridao, Varinha do Noviço, Lasca dobrada, Ferro preso, Tiro fundo, Passo de claustro, Última vela; 3 de Manto de Finados | 247% | 121% | 9.9 s; no meio, 14.2 s | sim |
| 20 | Dano em cinco | Silêncio, Sopro frio (Sopro que recolhe), Estalar ossos (Estouro largo), Alcunha (Alcunha da casa), Estilhaço de osso (Vai e volta), Ultimate Ossário de pé (Gigante que desaba); Foice de Guerra de raio, Meia-lua de São João, Lasca dobrada, Ferro preso, Alcunha dobrada, Passo de claustro, Osso que volta; 3 de Manto de Finados | 268% | 155% | – | **não** |
| 30 | Dano num só, em chefe | Silêncio, Vela posta (Vela que cai), Alcunha (Alcunha da casa), Mó de ossos (Mó que volta), Estilhaço de osso (Crava), Ultimate Ossário de pé (Gigante que desaba); Varinha de Prata de podridao, Varinha do Noviço, Tiro fundo, Ferro preso, Olho de copista, Passo de claustro, Ferida aberta | 296% | 129% | 9.0 s; no meio, 14.1 s | sim |
| 30 | Dano em cinco | Silêncio, Estilhaço de osso (Vai e volta), Estalar ossos (Estouro largo), Sopro frio (Sopro que recolhe), Alcunha (Alcunha da casa), Ultimate Ossário de pé (Gigante que desaba); Foice de Guerra de raio, Meia-lua de São João, Lasca dobrada, Ferro preso, Alcunha dobrada, Passo de claustro, Vento de volta; 3 de Manto de Finados | 317% | 155% | – | **não** |

**As mesmas 17 builds com as melhores peças, contra o meio de hoje.** Num só: nível 5, 118% (a melhor, 134%); nível 10, 126% (a melhor, 154%); nível 20, 130% (a melhor, 203%); nível 30, 144% (a melhor, 229%). Em cinco: nível 5, 118% (a melhor, 155%); nível 10, 139% (a melhor, 166%); nível 20, 142% (a melhor, 173%); nível 30, 155% (a melhor, 205%).

**Defesa: parado no meio de cinco pessoas comuns**

| Nível | O que se procurou | Pior achada | Aguenta cinco | Contra o meio | Dano em cinco | Contra a melhor build bem vestida | Cura / perda: sem poção, com poção | Passa? |
|---|---|---|---|---|---|---|---|---|
| 5 | Ficar de pé | Abade, Drenar (De três), Cortejo (Cortejo curto), Mandador (Mandador teimoso), Ceifa geral (Ceifa que paga), Ultimate Ossário de pé (Gigante que abraça); Pá de Coveiro, Terceira badalada, Olho de copista, Hora certa, Água parada, Passagem fechada, Passo de claustro; 3 de Couro do Coveiro | 44 s; no meio, 24 s | 173% | 71% | 107% | 13%, 29% | sim |
| 5 | Dano e defesa ao mesmo tempo | Mão Fria, Drenar (Até ao fim), Ceifa geral (Ceifa de três), Mortalha (Linho repartido), Sopro frio (Geada), Ultimate Vala comum (Vala que anda); Foice de Guerra de raio, Água parada, Terceira badalada, Última vela, Luva da Mão Viva, Passo de claustro, Ferro preso; 3 de Aço do Copista | 37 s; no meio, 24 s | 151% | 137% | 110% | 12%, 25% | sim |
| 10 | Ficar de pé | Abade, Cinza nos olhos (Cinza de susto), Rasto de cera (Rasto que fecha), Ceifa geral (Ceifa que paga), Calar (De medo), Ultimate Noite branca (Noite dos mortos); Pá de Coveiro de raio, A Quarenta e Uma, Água parada, Passagem fechada, Terceira badalada, Hora certa, Ferida aberta; 3 de Couro do Coveiro | 99 s; no meio, 30 s | 246% | 89% | 143% | 19%, 43% | sim |
| 10 | Dano e defesa ao mesmo tempo | Pira, Cinza nos olhos (Cinza que espalha), Ceifa geral (Ceifa de três), Calar (De medo), Estalar ossos (Estouro largo), Ultimate Noite branca (Noite que quebra); Foice de Guerra de podridao, Estouro em cadeia, Terceira badalada, Osso que volta, Água parada, Véspera, Passagem fechada; 3 de Couro do Coveiro | 67 s; no meio, 30 s | 192% | 166% | 125% | 15%, 33% | sim |
| 20 | Ficar de pé | Abade, Cinza nos olhos (Cinza que espalha), Estalar ossos (Estouro que prende), Calar (Calar o ferro), Toque de avançar (Roda), Ultimate Noite branca (Noite que quebra); Pá de Coveiro, A Quarenta e Uma, Terceira badalada, Corda cortada, Cinza no vento, Livro fechado, Passo de claustro; 3 de Linho do Claustro | 201 s; no meio, 37 s | 294% | 61% | 139% | 26%, 60% | sim |
| 20 | Dano e defesa ao mesmo tempo | Pira, Estalar ossos (Estouro largo), Cinza nos olhos (Cinza que espalha), Estilhaço de osso (Vai e volta), Sopro frio (Sopro que recolhe), Ultimate Noite branca (Noite que quebra); Foice de Guerra de raio, Estouro em cadeia, Lasca dobrada, Carta sem Resposta, Olho de copista, Ferro preso, Chamado longo; 3 de Aço do Copista | 112 s; no meio, 37 s | 222% | 203% | 136% | 20%, 46% | sim |
| 30 | Ficar de pé | Abade, Toque de avançar (Roda), Pegada fria (Duas pegadas), Mortalha (Linho que gela), Vala aberta (Vala funda), Ultimate Noite branca (Noite que quebra); Pá de Coveiro, Resto da hora, Ninguém cai sozinho, Corda cortada, Terceira badalada, Véspera, Passo atrás; 3 de Couro do Coveiro | 406 s; no meio, 46 s | 308% | 46% | 143% | 32%, 76% | sim |
| 30 | Dano e defesa ao mesmo tempo | Mão Fria, Cinza nos olhos (Cinza que espalha), Estalar ossos (Estouro largo), Estilhaço de osso (Vai e volta), Sopro frio (Sopro que recolhe), Ultimate Noite branca (Noite que quebra); Foice de Guerra de raio, Estouro em cadeia, Lasca dobrada, Carta sem Resposta, Terceira badalada, Passo de claustro, Ferro preso; 3 de Aço do Copista | 112 s; no meio, 46 s | 187% | 227% | 130% | 20%, 46% | sim |

**As mesmas 17 builds vestidas para aguentar, contra o meio de hoje:** nível 5, 135% (a melhor, 162%); nível 10, 143% (a melhor, 172%); nível 20, 173% (a melhor, 211%); nível 30, 191% (a melhor, 215%).

**A que menos aguenta, das 17:** nível 5, Vapor, 81%; nível 10, Fogueira, 79%; nível 20, Fogueira, 77%; nível 30, Fogueira, 74%.
<!-- FIM QUEBRA -->

**O que a primeira procura partiu, e a peça que se corrigiu.** Nenhum inimigo subiu.
- **Estilhaço de graça ou forte demais:** Lasca dobrada (1 em cada 9 a 7), Vai e volta (15%), Leque (46%), Crava (30%), Colheita larga (40 a 60% de cada corpo), Voz alta (12 a 16%), Terceira badalada (130 a 160%), Terra solta (30 a 45%), Vento de volta (1,5 a 2 m), Sopro que recolhe (4 de mana).
- **Não cair:** Mortalha (2,5 a 3,5 s, a cada 26 s), Véspera (8 a 14%), Abade (lacaios com 1,3 vez a vida), Silêncio (2% por nome), Joelheiras de Quem Enterrou (15%), Ninguém cai sozinho (a cada 4 s), Relicário (120 s), Cristal dos Mortos (30 s).

**O que a procura não joga, e como ficou fechado**

| Tentativa | Antes | Agora |
|---|---|---|
| Toque de avançar sem parar | 91% do tempo | No máximo o que o vale já alcança: 6 s em cada 7,2, mais os gestos |
| Parar a mesma pessoa sem parar | Sem limite, somando fontes | Item 11: até 3 s em cada 6 |
| Mortalha, Cinza, Pegada e Calar em fila | Oito proteções multiplicavam-se | Itens 11 e 14 |
| Duas Ultimates seguidas | As quedas de uma enchiam a outra | Recarga de 60 s, que nada encurta |
| Meia Ultimate a salvar da morte (Barra da Vigília com Noite branca) | A cada 15 quedas | Só com a recarga inteira |
| **Estilhaço sem parar:** Varapau do Lopo, Lasca dobrada e mana devolvida | 1 por segundo, 228% da melhor | O Varapau só vale nas que têm recarga; mana devolvida, 5 por segundo, e não 10 |
| **Curar mais do que se perde:** poção, 2% de cura por atributo e menos dano | Não se caía | Só o Roubo de vida cura, até 1%; passivas, 15%; cura da poção, +15%; Relicário a cada 120 s |
| Exército que não cai | – | No Tormento 6 um lacaio cai em 2 golpes; com tudo em vida, em 4 ou 5 |

### O que o piloto joga para confirmar
1. **Tempo de derrubar** Ajudante, Ceifeira, Lenhador e Domingos com o tiro novo.
2. **Mana:** quanto tempo fica sem poder soltar o Estilhaço, e quantos solta por minuto (a conta diz 9).
3. **Guarda:** Pá contra Cajado, na mesma luta: vida perdida e poções bebidas.
4. **A pior em chefe,** níveis 10 e 30 da tabela: Domingos não cai em menos de 60% do tempo da Fila gelada.
5. **"Ficar de pé",** nível 20: parado no meio de cinco, tem de cair.
6. **Quantos lacaios ficam de pé:** a conta usa os 5,4 de antes.
7. **O Cajado a 7 m:** se atirar deixar de custar, o alcance desce para 6 m; no dano não se mexe.
8. **O Grimório:** quantos golpes mandados saem mesmo por segundo.
9. Corpos por minuto na Pira, e quanto demora uma Ultimate a fazer falta.

### As builds
<!-- BUILDS -->
| Build | Especialização | Arma | Habilidades | Ultimate | Três peças de | Leva |
|---|---|---|---|---|---|---|
| **Fogueira** | Pira | Voz do Abismo | Estalar ossos, Vala aberta, Cortejo, Cova antiga | Vala comum | Manto de Finados | 1 |
| **Fila gelada** | Procissão | Báculo do Abade | Toque de avançar, Cortejo, Estalar ossos, Ceifa geral | Cabido | Ouro do Abade | 1 |
| **Coveiro** | Pira | A Quarenta e Uma | Cova antiga, Estalar ossos, De cova a cova, Cortejo | Ossário de pé | Couro da Cova | 1 |
| **Lâmina de gelo** | Mão Fria | Duas Penas | Sopro frio, Estalar ossos, Toque de avançar, Chão de vidro | Noite branca | Aço do Copista | 2 |
| **Ossada** | Procissão | Varapau do Lopo | Estalar ossos, Cortejo, Toque de avançar, Costelas da terra | Ossário de pé | Ouro do Abade | 2 |
| **Ofício de trevas** | Pira | A do Meio | Vela posta, Apagar, Estalar ossos, Rasto de cera | Ofício de trevas | Linho do Claustro | 2 |
| **Trovoada** | Pira | Lanterna dos Mortos | Estalar ossos, Sopro frio, Corrente do livro, Cortejo | Dia de ira | Linho do Claustro | 3 |
| **Ceifeiro** | Silêncio | Meia-lua de São João | Pegada fria, Drenar, Mortalha, Alcunha | Noite branca | Couro da Cova | 4 |
| **Três trovões** | Abade | Osso Torcido | Toque de avançar, Sopro frio, Mortalha, Mandador | Cabido | Ouro do Abade | 5 |
| **Fogo-fátuo** | Cova Rasa | Grimório dos Gritos | Vala aberta, Estalar ossos, Mortalha, Bolor | Vala comum | Linho do Claustro | 5 |
| **Vapor** | Silêncio | Tenebrário de Finados | Sopro frio, Vala aberta, Mortalha, Apagar | Ofício de trevas | Cristal dos Mortos | 5 |
| **Mestre dos mortos** | Procissão | Livro de Sexta-feira | Toque de avançar, Ceifa geral, Mandador, Alcunha | Cabido | Ouro do Abade | 5 |
| **Vigília** | Abade | Vara de Cinza | Toque de avançar, Sopro frio, Mandador, Estilhaço de osso | Cabido | Linho do Claustro | 5 |
| **Atirador** | Mão Fria | Varinha do Noviço | Alcunha, Estilhaço de osso, Corrente do livro, Calar | Dia de ira | Garras do Abismo | 6 |
| **Vidro** | Mão Fria | Foice de Corrente | Chão de vidro, Estilhaço de osso, Mó de ossos, Pegada fria | Ossário de pé | Couro da Cova | 7 |
| **Vala de peste** | Cova Rasa | Pá de Coveiro | Bolor, Vala aberta, De cova a cova, Costelas da terra | Vala comum | nenhuma | 8 |
| **Cego** | Abade | Varinha de Garra | Cinza nos olhos, Costelas da terra, Mó de ossos, Toque de avançar | Cabido | Ouro do Abade | 8 |
<!-- FIM BUILDS -->

## O que não faz
- Não mede: isso é o diário e o piloto.
- Não fala de tranqueira, sino nem alarme: `../defesas.md`.

## Com quem se liga
Com todos. Catálogos: [combate](dados/comum/jogo/combate.json), [builds](dados/necromante/builds.json).
