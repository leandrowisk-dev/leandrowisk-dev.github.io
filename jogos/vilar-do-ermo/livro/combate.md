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
14. **Muitas do mesmo ofício:** com 3 habilidades de ferir, a recarga delas demora 30% mais; com 4, 80%. A principal conta. O mesmo para as de proteger e enfraquecer. A tela avisa ao trocar.
15. **Por segundo:** 4 estouros, 6 saltos de raio, 1 golpe mandado por lacaio a cada 2 s, 1 corpo criado a cada 2 s. **Mana devolvida:** 5 por segundo, na média de 5 s, somando corpos, quedas, passivas, lendários, Drenar e Apagar. O golpe e a que volta sozinha não contam.
16. **Ultimate:** tira no máximo 20% da vida de um chefe por uso, e 60% da de gente forte. A recarga não corre enquanto ela dura.
17. **Guarda do chefe:** o que passa de 7% da vida dele por segundo, na média de 3 s, conta um terço.

### Inimigos
18. Vida × (1 + 0,17 por ponto de força da cidade) × dificuldade. Dano nele × (1 + 0,36 por ponto) × **1,5 no Casal, 2 de Vilar em diante** (medido na B1a) × dificuldade; contra lacaio, 0,21 e sem o dobro. Nenhum golpe tira mais de 45% da vida dele sem peças. Fácil: 85% da vida e 70% do dano deles; Difícil: 140% e 130%. O Tormento está em `../builds.md`. **Não se sobe inimigo para tapar peça forte.**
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
| Cepo | 3.6 s | 3.1 s | -13% |
| Domingos (chefe) | 16.0 s | 10.3 s | -36% |
<!-- FIM MEDIDO -->

**Medido antes, e ainda usado:** 5,4 lacaios de pé e 60% do dano na pessoa mirada. No meio de cinco, 0,42 golpe por segundo chega nele.
**Suposto:** a parte do tempo em que o golpe dele acerta (45% de perto, 50% a meia distância, 55% de longe); na Pira, um corpo para estalar a cada 6 s, 9 s no chefe; corpo que sobra e vira mana a cada 4 s, 20 s no chefe; quanto cada proteção evita; Poder 15, 30, 50 e 60 nos níveis 5, 10, 20 e 30, com 0, 1, 4 e 6 lendários.
**O dano deles** é o medido na B1a; no Tormento, conta.
**"Num só" é um chefe,** com a Ultimate pronta à chegada. **O simulador não vê** a esquiva, quem é fraco ou resiste ao elemento, a vida dos lacaios, a distância, e quem foge ou chama reforço.
**"Aguenta"** compara quantas vezes o dano de cinco se suporta durante um minuto, com os quatro goles.

### As três da etapa 1, como se jogam já
Só o que existe na etapa 1: sem lendário, sem Ultimate, com o Estilhaço na barra. Contra o meio das três.
<!-- ETAPA1 -->
| Build | Nível 5 | 10 | 15 | Num só, em cinco (15) | Aguenta (15) | Mana: entra, gasta (15) | Estilhaço a cada |
|---|---|---|---|---|---|---|---|
| Fogueira | 99% | 96% | 97% | 85%, 110% | 102% | 9.4, 9.4 por segundo | 6.4 s |
| Fila gelada | 96% | 105% | 100% | 111%, 90% | 92% | 9.8, 9.8 por segundo | 5.7 s |
| Coveiro | 105% | 99% | 103% | 104%, 101% | 107% | 9.7, 9.7 por segundo | 6.8 s |
<!-- FIM ETAPA1 -->

### As catorze a rever
A nota de hoje, sem mexer nelas. Em negrito, o que está fora de 85 a 120%.
<!-- REVER -->
| Build | Se revê na etapa | Nível 5 | 10 | 20 | 30 |
|---|---|---|---|---|---|
| Lâmina de gelo | 2 | 98% | 95% | 88% | 93% |
| Ossada | 2 | 93% | 88% | **79%** | 85% |
| Trovoada | E3 | 103% | 97% | 111% | 113% |
| Três trovões | 4 | 107% | 86% | 103% | 97% |
| Fogo-fátuo | 4 | 93% | 97% | 89% | 94% |
| Vapor | 4 | 110% | 110% | 99% | 99% |
| Ofício de trevas | 2 | 96% | 120% | 96% | 99% |
| Ceifeiro | 3 | **138%** | 117% | 112% | 113% |
| Mestre dos mortos | 4 | 87% | **82%** | 87% | **84%** |
| Atirador | 2v | 108% | 101% | **133%** | **155%** |
| Vala de peste | 5 e 6 | 105% | 95% | 100% | 90% |
| Vidro | 5 e 6 | 108% | 117% | 112% | 118% |
| Cego | 5 e 6 | 97% | 113% | 104% | 100% |
| Vigília | 4 | 97% | 96% | 104% | 104% |
<!-- FIM REVER -->

### As dezessete, completas
<!-- TABELA -->
**Nível 5** (Poder 15, Normal). Meio: 35 de dano por segundo em um, 66 em cinco; parado no meio de cinco, cai em 24 s a beber e 9 s sem beber.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 97% | 94% | 102% | 2.9 s | 7.9 s | 13.4 s |
| Lâmina de gelo | 93% | 103% | 104% | 3.1 s | 8.2 s | 13.5 s |
| Fila gelada | 104% | 82% | 89% | 2.7 s | 7.3 s | 13.0 s |
| Ossada | 101% | 84% | 105% | 2.8 s | 7.5 s | 13.1 s |
| Trovoada | 88% | 117% | 102% | 3.2 s | 8.6 s | 13.8 s |
| Três trovões | 106% | 107% | 97% | 2.7 s | 7.1 s | 12.9 s |
| Fogo-fátuo | 87% | 98% | 107% | 3.3 s | 8.8 s | 13.9 s |
| Vapor | 100% | 120% | 82% | 2.8 s | 7.6 s | 13.2 s |
| Coveiro | 107% | 96% | 103% | 2.7 s | 7.1 s | 12.8 s |
| Ofício de trevas | 93% | 100% | 98% | 3.1 s | 8.2 s | 13.6 s |
| Ceifeiro | 118% | 159% | 82% | 2.4 s | 6.4 s | 12.3 s |
| Mestre dos mortos | 94% | 81% | 94% | 3.0 s | 8.1 s | 13.5 s |
| Atirador | 103% | 112% | 100% | 2.8 s | 7.4 s | 13.0 s |
| Vala de peste | 111% | 100% | 127% | 2.6 s | 6.9 s | 12.7 s |
| Vidro | 99% | 116% | 93% | 2.9 s | 7.7 s | 13.2 s |
| Cego | 101% | 94% | 92% | 2.8 s | 7.5 s | 13.1 s |
| Vigília | 100% | 95% | 101% | 2.9 s | 7.6 s | 13.2 s |

**Nível 10** (Poder 30, Tormento 1). Meio: 57 de dano por segundo em um, 107 em cinco; parado no meio de cinco, cai em 29 s a beber e 11 s sem beber.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 86% | 100% | 100% | 4.4 s | 11.7 s | 17.5 s |
| Lâmina de gelo | 90% | 100% | 120% | 4.2 s | 11.2 s | 17.0 s |
| Fila gelada | 111% | 76% | 87% | 3.4 s | 9.0 s | 14.3 s |
| Ossada | 105% | 71% | 115% | 3.6 s | 9.5 s | 14.7 s |
| Trovoada | 86% | 108% | 102% | 4.4 s | 11.6 s | 17.5 s |
| Três trovões | 90% | 82% | 100% | 4.2 s | 11.2 s | 16.8 s |
| Fogo-fátuo | 92% | 102% | 115% | 4.1 s | 10.9 s | 16.4 s |
| Vapor | 111% | 109% | 90% | 3.4 s | 9.1 s | 15.0 s |
| Coveiro | 109% | 84% | 100% | 3.5 s | 9.2 s | 14.5 s |
| Ofício de trevas | 116% | 123% | 92% | 3.2 s | 8.6 s | 14.5 s |
| Ceifeiro | 107% | 128% | 86% | 3.5 s | 9.4 s | 14.7 s |
| Mestre dos mortos | 100% | 65% | 88% | 3.8 s | 10.0 s | 15.3 s |
| Atirador | 93% | 110% | 100% | 4.1 s | 10.8 s | 16.2 s |
| Vala de peste | 97% | 93% | 134% | 3.9 s | 10.4 s | 15.6 s |
| Vidro | 108% | 125% | 86% | 3.5 s | 9.3 s | 14.5 s |
| Cego | 118% | 109% | 104% | 3.2 s | 8.5 s | 13.8 s |
| Vigília | 98% | 93% | 100% | 3.8 s | 10.2 s | 15.3 s |

**Nível 20** (Poder 50, Tormento 3). Meio: 127 de dano por segundo em um, 238 em cinco; parado no meio de cinco, cai em 37 s a beber e 13 s sem beber.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 84% | 114% | 103% | 3.9 s | 10.4 s | 15.8 s |
| Lâmina de gelo | 84% | 93% | 142% | 3.9 s | 10.4 s | 16.0 s |
| Fila gelada | 127% | 84% | 86% | 2.6 s | 6.9 s | 12.8 s |
| Ossada | 86% | 72% | 118% | 3.8 s | 10.1 s | 15.2 s |
| Trovoada | 83% | 139% | 100% | 4.0 s | 10.5 s | 16.4 s |
| Três trovões | 107% | 99% | 91% | 3.1 s | 8.1 s | 13.6 s |
| Fogo-fátuo | 81% | 97% | 117% | 4.0 s | 10.8 s | 16.1 s |
| Vapor | 100% | 99% | 86% | 3.3 s | 8.7 s | 14.6 s |
| Coveiro | 122% | 109% | 105% | 2.7 s | 7.2 s | 13.1 s |
| Ofício de trevas | 89% | 103% | 91% | 3.7 s | 9.8 s | 15.8 s |
| Ceifeiro | 86% | 138% | 100% | 3.8 s | 10.2 s | 15.7 s |
| Mestre dos mortos | 103% | 72% | 96% | 3.2 s | 8.4 s | 13.8 s |
| Atirador | 137% | 130% | 124% | 2.4 s | 6.4 s | 12.5 s |
| Vala de peste | 105% | 95% | 144% | 3.1 s | 8.4 s | 14.0 s |
| Vidro | 93% | 131% | 90% | 3.5 s | 9.4 s | 14.6 s |
| Cego | 104% | 105% | 104% | 3.2 s | 8.4 s | 13.7 s |
| Vigília | 107% | 100% | 99% | 3.1 s | 8.1 s | 13.6 s |

**Nível 30** (Poder 60, Tormento 6). Meio: 207 de dano por segundo em um, 422 em cinco; parado no meio de cinco, cai em 42 s a beber e 15 s sem beber.

| Build | Num só | Em cinco | Média | Aguenta | Pico | Ele / habilidades / lacaios / estados | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|---|---|---|
| Fogueira | 79% | 104% | **92%** | 100% | 356 | 15 / 64 / 7 / 13% | 4.2 s | 11.2 s | 16.9 s |
| Lâmina de gelo | 93% | 94% | **93%** | 137% | 661 | 30 / 53 / 16 / 1% | 3.6 s | 9.6 s | 15.0 s |
| Fila gelada | 135% | 84% | **110%** | 85% | 115 | 17 / 28 / 55 / 1% | 2.5 s | 6.6 s | 12.6 s |
| Ossada | 97% | 73% | **85%** | 116% | 262 | 24 / 37 / 37 / 2% | 3.4 s | 9.2 s | 14.4 s |
| Trovoada | 86% | 141% | **113%** | 101% | 316 | 14 / 65 / 5 / 16% | 3.9 s | 10.4 s | 16.2 s |
| Três trovões | 104% | 90% | **97%** | 94% | 259 | 27 / 9 / 49 / 14% | 3.2 s | 8.6 s | 13.9 s |
| Fogo-fátuo | 86% | 102% | **94%** | 116% | 297 | 17 / 65 / 6 / 12% | 3.9 s | 10.4 s | 15.7 s |
| Vapor | 100% | 98% | **99%** | 82% | 430 | 55 / 34 / 0 / 12% | 3.3 s | 8.9 s | 14.8 s |
| Coveiro | 122% | 101% | **111%** | 105% | 627 | 21 / 62 / 8 / 8% | 2.8 s | 7.3 s | 13.2 s |
| Ofício de trevas | 93% | 106% | **99%** | 90% | 463 | 16 / 63 / 6 / 15% | 3.6 s | 9.6 s | 15.6 s |
| Ceifeiro | 92% | 134% | **113%** | 96% | 367 | 73 / 9 / 0 / 19% | 3.7 s | 9.7 s | 15.1 s |
| Mestre dos mortos | 101% | 66% | **84%** | 95% | 43 | 20 / 19 / 60 / 1% | 3.3 s | 8.8 s | 14.1 s |
| Atirador | 161% | 149% | **155%** | 115% | 759 | 28 / 57 / 6 / 10% | 2.1 s | 5.5 s | 11.9 s |
| Vala de peste | 96% | 84% | **90%** | 138% | 257 | 29 / 52 / 8 / 11% | 3.5 s | 9.3 s | 14.8 s |
| Vidro | 100% | 137% | **118%** | 89% | 570 | 41 / 50 / 5 / 3% | 3.3 s | 8.9 s | 14.2 s |
| Cego | 101% | 99% | **100%** | 108% | 263 | 25 / 31 / 41 / 3% | 3.3 s | 8.8 s | 14.0 s |
| Vigília | 107% | 100% | **104%** | 98% | 238 | 19 / 43 / 38 / 1% | 3.1 s | 8.3 s | 13.7 s |
<!-- FIM TABELA -->

### Ultimate: com e sem
<!-- ULTIMATE -->
| Build | Ultimate | Ela soma, em cinco | Nos segundos dela | Num uso, em chefe |
|---|---|---|---|---|
| Fogueira | Vala comum | +10% | 1.6 vezes o normal | 20% da vida |
| Lâmina de gelo | Noite branca | +4% | 1.8 vezes o normal | 7% da vida |
| Fila gelada | Cabido | +3% | 1.2 vezes o normal | 14% da vida |
| Ossada | Ossário de pé | +11% | 1.8 vezes o normal | 20% da vida |
| Trovoada | Dia de ira | +8% | 1.7 vezes o normal | 20% da vida |
| Três trovões | Cabido | +3% | 1.2 vezes o normal | 11% da vida |
| Fogo-fátuo | Vala comum | +12% | 1.6 vezes o normal | 20% da vida |
| Vapor | Ofício de trevas | +9% | 1.9 vezes o normal | 20% da vida |
| Coveiro | Ossário de pé | +15% | 1.9 vezes o normal | 20% da vida |
| Ofício de trevas | Ofício de trevas | +10% | 2.0 vezes o normal | 20% da vida |
| Ceifeiro | Noite branca | +4% | 1.8 vezes o normal | 7% da vida |
| Mestre dos mortos | Cabido | +3% | 1.2 vezes o normal | 12% da vida |
| Atirador | Dia de ira | +7% | 1.6 vezes o normal | 20% da vida |
| Vala de peste | Vala comum | +10% | 1.6 vezes o normal | 20% da vida |
| Vidro | Ossário de pé | +7% | 1.5 vezes o normal | 20% da vida |
| Cego | Cabido | +3% | 1.1 vezes o normal | 10% da vida |
| Vigília | Cabido | +3% | 1.2 vezes o normal | 13% da vida |
<!-- FIM ULTIMATE -->

### Entre classes
Cada classe nua, no nível 1, contra o Necromante. Mesma faixa.
<!-- CLASSES -->
| Classe | Num só | Em cinco |
|---|---|---|
| Necromante | 100% | 100% |
| Cavaleiro da Morte | 103% | 91% |
| Bruxa das Águas | 100% | 94% |
| Bruxa do Fogo | 97% | 97% |
| Clérigo Sombrio | 98% | 89% |
| Caçador Sombrio | 100% | 86% |
<!-- FIM CLASSES -->

### Arma contra arma
**No Necromante:** as mesmas 17 builds, no nível 30, trocando só a arma. A média tem de ficar na faixa do item 20.
<!-- ARMAS -->
| Arma | Golpe dele, num só | Golpe dele, em cinco | A build inteira, num só | Em cinco | Média | Aguenta | Mana por segundo, sem falhar |
|---|---|---|---|---|---|---|---|
| Cajado | 57 | 99 | 100% | 95% | **98%** | 99% | 9.0 |
| Pá | 71 | 100 | 111% | 96% | **103%** | 115% | 10.6 |
| Tenebrário | 43 | 97 | 97% | 99% | **98%** | 99% | 9.1 |
| Varinha | 62 | 113 | 111% | 100% | **106%** | 101% | 8.6 |
| Varinha de três pontas | 46 | 116 | 94% | 101% | **98%** | 101% | 8.0 |
| Foice | 52 | 150 | 101% | 111% | **106%** | 112% | 10.5 |
| Foice de corrente | 54 | 128 | 101% | 102% | **102%** | 99% | 9.0 |
| Grimório | 31 | 75 | 88% | 92% | **90%** | 99% | 8.3 |
| Grimório dos gritos | 40 | 94 | 96% | 101% | **99%** | 100% | 8.6 |
<!-- FIM ARMAS -->
"Aguenta" já traz a Guarda. O Grimório fere menos com a mão; cresce com quem veste para lacaio ou magia.

**O que o Cajado paga por atirar de longe.** Em cinco, o golpe dele fere um terço menos do que o da Foice; num só, um quinto menos do que o da Pá. Aguenta menos do que as duas e junta menos mana. O simulador acusa se deixar de pagar, mas **não vê a distância:** isso diz o piloto.

**Em todas as classes,** a arma nua, no nível 1, sem o que ela provoca.
<!-- NUAS -->
| Classe | Arma | Num só, por segundo | Em cinco | Contra o meio da classe | Alcance |
|---|---|---|---|---|---|
| **Necromante** | Cajado | 11.9 | 19.5 | 100% | 7 m |
|  | Pá | 14.6 | 19.3 | 113% | 1.8 m |
|  | Tenebrário | 8.6 | 18.1 | 82% | 3.5 m |
|  | Varinha | 12.9 | 22.3 | 111% | 7 m |
|  | Varinha de três pontas | 10.3 | 24.6 | 105% | 5 m |
|  | Foice | 9.0 | 24.6 | 99% | 2.6 m |
|  | Foice de corrente | 11.2 | 25.1 | 110% | 5 m |
|  | Grimório | 7.9 | 18.0 | 78% | 5 m |
|  | Grimório dos gritos | 10.5 | 23.0 | 102% | 5 m |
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
| 5 | Dano num só | Mão Fria, Toque de avançar, Cortejo, Cova antiga, Estalar ossos; Pá de Coveiro; dano, dano, vida máxima, dano, vida máxima, menos recarga | 109% | 22% | 0%, 13% | sim |
| 5 | Dano em cinco | Mão Fria, Estalar ossos, Estilhaço de osso, Toque de avançar, Cova antiga; Pá de Coveiro; dano, dano, cura da poção, dano, cura da poção, menos recarga | 106% | 22% | 0%, 13% | sim |
| 5 | Ficar de pé | Mão Fria, Estalar ossos, Cortejo, Cova antiga, Estilhaço de osso; Pá de Coveiro; roubo de vida, vida máxima, vida máxima, roubo de vida, vida máxima, armadura | 102% | 22% | 10%, 24% | sim |
| 5 | Dano e defesa ao mesmo tempo | Mão Fria, Cortejo, Estalar ossos, Estilhaço de osso, Toque de avançar; Pá de Coveiro; roubo de vida, dano, vida máxima, roubo de vida, vida máxima, armadura | 108% | 23% | 11%, 24% | sim |
| 10 | Dano num só | Procissão, Toque de avançar, Estalar ossos, Estilhaço de osso, Cova antiga; Pá de Coveiro; dano, dano, armadura, dano, vida máxima, menos recarga | 103% | 32% | 0%, 16% | sim |
| 10 | Dano em cinco | Mão Fria, Toque de avançar, Estilhaço de osso, Estalar ossos, Cova antiga; Pá de Coveiro; dano, dano, cura da poção, dano, armadura, menos recarga | 107% | 32% | 0%, 16% | sim |
| 10 | Ficar de pé | Mão Fria, Estilhaço de osso, Cortejo, Toque de avançar, Estalar ossos; Pá de Coveiro; roubo de vida, vida máxima, vida máxima, roubo de vida, vida máxima, armadura | 101% | 31% | 15%, 33% | sim |
| 10 | Dano e defesa ao mesmo tempo | Mão Fria, Toque de avançar, Estilhaço de osso, Estalar ossos, Cova antiga; Pá de Coveiro; roubo de vida, vida máxima, vida máxima, dano, vida máxima, armadura | 106% | 32% | 15%, 32% | sim |
<!-- FIM B1B -->

### A procura do que quebra, com o livro inteiro
<!-- QUEBRA -->
| Nível | O que se procurou | Pior achada | Contra o meio | Contra a melhor build bem vestida | Chefe cai em | Passa? |
|---|---|---|---|---|---|---|
| 5 | Dano num só, em chefe | Silêncio, Mortalha (Linho repartido), Drenar (Tirar e dar), Corrente do livro (Dois elos), Cortejo (Cortejo de guerra), Ultimate Vala comum (Vala que engole); Pá de Coveiro de fogo, Ninguém cai sozinho, Água parada, Última vela, Maré, Ferida aberta, Fila sem fim; 3 de Couro da Cova | 156% | 117% | 10.8 s; no meio, 13.2 s | sim |
| 5 | Dano em cinco | Silêncio, Bolor (Bolor que pesa), Cortejo (Despedida), Sopro frio (Sopro longo), Drenar (Até ao fim), Ultimate Vala comum (Vala que engole); Foice de Guerra de raio, Geada que passa, Terceira badalada, Passo de claustro, Água parada, Ferida aberta, Última vela; 3 de Couro da Cova | 175% | 101% | – | sim |
| 10 | Dano num só, em chefe | Silêncio, Calar (De medo), Rasto de cera (Rasto dos mortos), Alcunha (Alcunha da casa), Chão de vidro (Vidro dele), Ultimate Vala comum (Vala que anda); Pá de Coveiro de fogo, Terceira badalada, Maré, Terra faminta, Alcunha dobrada, Hora certa, Última vela; 3 de Couro da Cova | 215% | 139% | 11.0 s; no meio, 15.3 s | sim |
| 10 | Dano em cinco | Silêncio, Cinza nos olhos (Cinza que espalha), Chão de vidro (Vidro fino), Corrente do livro (Pelo osso), Pegada fria (Pegada que corta), Ultimate Ossário de pé (Gigante que desaba); Foice de Guerra de raio, Terceira badalada, Água parada, Última vela, Luva da Mão Viva, Hora certa, Ferida aberta; 3 de Couro da Cova | 218% | 136% | – | sim |
| 20 | Dano num só, em chefe | Pira, Alcunha (Dita alto), Estilhaço de osso (Crava), Estalar ossos (Estouro seco), Apagar (Passa o lume), Ultimate Vala comum (Vala que devolve); Varinha de Prata de fogo, Varinha do Noviço, Tiro fundo, Ferro preso, Lasca dobrada, Passo de claustro, Terra faminta; 3 de Aço do Copista | 240% | 120% | 9.8 s; no meio, 14.6 s | sim |
| 20 | Dano em cinco | Silêncio, Alcunha (Alcunha da casa), Mó de ossos (Mó que volta), Apagar (Guardar o lume), Estilhaço de osso (Crava), Ultimate Ossário de pé (Gigante que desaba); Foice de Guerra de raio, Meia-lua de São João, Lasca dobrada, Ferro preso, Mó faminta, Passo de claustro, Terra faminta; 3 de Aço do Copista | 240% | 147% | – | sim |
| 30 | Dano num só, em chefe | Pira, Alcunha (Dita alto), Apagar (Passa o lume), Estilhaço de osso (Crava), Estalar ossos (Estouro seco), Ultimate Vala comum (Vala que anda); Duas Penas de fogo, Olho de copista, Lasca dobrada, Carta sem Resposta, Brasa funda, Ferro preso, Passo de claustro; 3 de Aço do Copista | 288% | 132% | 9.1 s; no meio, 14.4 s | sim |
| 30 | Dano em cinco | Pira, Sopro frio (Sopro que recolhe), Apagar (No escuro), Estilhaço de osso (Crava), Estalar ossos (Estouro largo), Ultimate Ossário de pé (Gigante que desaba); Tenebrário de Finados, Lasca dobrada, Estouro em cadeia, Carta sem Resposta, Olho de copista, Vento de volta, Hora certa; 3 de Aço do Copista | 261% | 141% | – | sim |

**As mesmas 17 builds com as melhores peças, contra o meio de hoje.** Num só: nível 5, 118% (a melhor, 133%); nível 10, 124% (a melhor, 155%); nível 20, 126% (a melhor, 201%); nível 30, 145% (a melhor, 218%). Em cinco: nível 5, 114% (a melhor, 173%); nível 10, 126% (a melhor, 160%); nível 20, 139% (a melhor, 163%); nível 30, 147% (a melhor, 185%).

**Defesa: parado no meio de cinco pessoas comuns**

| Nível | O que se procurou | Pior achada | Aguenta cinco | Contra o meio | Dano em cinco | Contra a melhor build bem vestida | Cura / perda: sem poção, com poção | Passa? |
|---|---|---|---|---|---|---|---|---|
| 5 | Ficar de pé | Abade, Cortejo (Cortejo curto), Mandador (Mandador teimoso), Sopro frio (Geada), Toque de avançar (Cerco), Ultimate Cabido (Cabido em marcha); Foice de Guerra, Mão que marca, Olho de copista, Última vela, Mangas Manchadas, Hora certa, Ferro preso; 3 de Linho do Claustro | 42 s; no meio, 24 s | 168% | 118% | 108% | 12%, 27% | sim |
| 5 | Dano e defesa ao mesmo tempo | Mão Fria, Cinza nos olhos (Cinza de susto), Calar (Calar e ouvir), Sopro frio (Sopro que recolhe), Cova antiga (Cova de dois), Ultimate Ofício de trevas (Trevas lentas); Foice de Guerra de raio, Geada que passa, Olho de copista, Última vela, Resto da hora, Hora certa, Vento de volta; 3 de Couro da Cova | 37 s; no meio, 24 s | 155% | 147% | 108% | 12%, 25% | sim |
| 10 | Ficar de pé | Abade, Chão de vidro (Vidro fino), Cinza nos olhos (Cinza que espalha), Pegada fria (Pegada que fica), Calar (De medo), Ultimate Noite branca (Noite dos mortos); Pá de Coveiro de raio, A Quarenta e Uma, Olho de copista, Livro fechado, Maré, Pão repartido, Chamado longo; 3 de Couro do Coveiro | 99 s; no meio, 29 s | 257% | 90% | 142% | 19%, 43% | sim |
| 10 | Dano e defesa ao mesmo tempo | Mão Fria, Cinza nos olhos (Cinza que espalha), Chão de vidro (Vidro comprido), Ceifa geral (Ceifa de três), Calar (Calar e ouvir), Ultimate Noite branca (Noite que quebra); Foice de Guerra de raio, Terceira badalada, Mão que marca, Dois de uma vez, Luva da Mão Viva, Véspera, Ferida aberta; 3 de Couro da Cova | 79 s; no meio, 29 s | 222% | 149% | 124% | 16%, 37% | sim |
| 20 | Ficar de pé | Abade, Cinza nos olhos (Cinza que espalha), Estalar ossos (Estouro que prende), Toque de avançar (Roda), Calar (Calar o ferro), Ultimate Noite branca (Noite que quebra); Pá de Coveiro, A Quarenta e Uma, Terceira badalada, Corda cortada, Ninguém cai sozinho, Livro fechado, Chamado longo; 3 de Couro do Coveiro | 211 s; no meio, 37 s | 310% | 66% | 138% | 27%, 62% | sim |
| 20 | Dano e defesa ao mesmo tempo | Pira, Sopro frio (Sopro que recolhe), Estalar ossos (Estouro largo), Cinza nos olhos (Cinza que espalha), Estilhaço de osso (Crava), Ultimate Noite branca (Noite que quebra); Foice de Guerra de raio, Brasa funda, Estouro em cadeia, Carta sem Resposta, Lasca dobrada, Ferro preso, Hora certa; 3 de Aço do Copista | 109 s; no meio, 37 s | 226% | 197% | 134% | 20%, 45% | sim |
| 30 | Ficar de pé | Abade, Vala aberta (Vala funda), Rasto de cera (Cera fria), Mortalha (Linho que gela), De cova a cova (Chega batendo), Ultimate Noite branca (Noite que quebra); Pá de Coveiro de frio, Olho de copista, Terra na boca, Chamado longo, Ninguém cai sozinho, Joelheiras de Quem Enterrou, Véspera; 3 de Cristal dos Mortos | 399 s; no meio, 42 s | 326% | 40% | 137% | 34%, 76% | sim |
| 30 | Dano e defesa ao mesmo tempo | Abade, Cinza nos olhos (Cinza que espalha), Apagar (No escuro), Estilhaço de osso (Crava), Sopro frio (Geada), Ultimate Noite branca (Noite que quebra); Foice de Guerra de fogo, Terceira badalada, Lasca dobrada, Carta sem Resposta, Olho de copista, Passo de claustro, Ferro preso; 3 de Aço do Copista | 150 s; no meio, 42 s | 233% | 207% | 134% | 23%, 53% | sim |

**As mesmas 17 builds vestidas para aguentar, contra o meio de hoje:** nível 5, 135% (a melhor, 156%); nível 10, 151% (a melhor, 181%); nível 20, 186% (a melhor, 225%); nível 30, 197% (a melhor, 238%).

**A que menos aguenta, das 17:** nível 5, Vapor, 82%; nível 10, Vidro, 86%; nível 20, Vapor, 86%; nível 30, Vapor, 82%.
<!-- FIM QUEBRA -->

**O que a primeira procura partiu, e a peça que se corrigiu.** Nenhum inimigo subiu.
- **Estilhaço de graça ou forte demais:** Lasca dobrada (1 em cada 9 a 7), Vai e volta (30%), Leque (55%), Crava (45%), Colheita larga (40 a 60% de cada corpo), Voz alta (12 a 16%), Terceira badalada (130 a 160%), Terra solta (30 a 45%), Vento de volta (1,5 a 2 m), Sopro que recolhe (4 de mana).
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
| **Fogueira** | Pira | Voz do Abismo | Estalar ossos, Vala aberta, Cortejo, Cova antiga | Vala comum | Garras do Abismo | 1 |
| **Fila gelada** | Procissão | Báculo do Abade | Toque de avançar, Cortejo, Estalar ossos, Ceifa geral | Cabido | Ouro do Abade | 1 |
| **Coveiro** | Pira | A Quarenta e Uma | Cova antiga, Estalar ossos, De cova a cova, Cortejo | Ossário de pé | nenhuma | 1 |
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
