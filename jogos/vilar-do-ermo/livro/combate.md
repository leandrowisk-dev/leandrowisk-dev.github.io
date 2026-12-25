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
5. **O que eles tiram dele:** `golpe × (1 − armadura) × (1 − passivas) × (1 − resistência) × (1 − Guarda)`. Multiplicam entre si, e juntos nunca passam de **50%**; as passivas sozinhas, de 15%.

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
18. Vida × (1 + 0,17 por ponto de força da cidade) × dificuldade. Dano × (1 + 0,36 por ponto) × dificuldade; contra lacaio, 0,21. Fácil: 85% da vida e 70% do dano deles; Difícil: 140% e 130%. O Tormento está em `../builds.md`. **Não se sobe inimigo para tapar peça forte.**
19. O que cai: chance e Poder em `tormento.json`.

### Equilíbrio
20. **Faixa:** cada build fica entre 85 e 120% do meio do seu nível, somando um chefe e um grupo de cinco. Cada uma é a melhor em alguma coisa.
21. **Limite da pior combinação em dano:** até uma vez e meia da melhor das 17 builds bem vestida, e nenhum chefe em menos de 60% do tempo do meio.
22. **Limite em defesa:** aguentar cinco até uma vez e meia da melhor das 17 vestida para isso. A cura devolve menos de 60% do que se perde sem contar a poção, e menos de 90% com ela: parado no meio de cinco, sempre se cai. Nenhuma das 17 abaixo de 70% do meio. **Dano e defesa ao mesmo tempo** (raiz de um vezes o outro): também até uma vez e meia da melhor vestida.
23. Fora da faixa, corrige-se a peça ou a especialização, de 5 em 5 pontos.
24. **Só as três builds da etapa 1 estão acertadas.** As outras 14 trazem o valor de hoje e a etapa em que se reveem; não se forçam antes de haver o que medir.

## O que o simulador diz
É **conta**, e o piloto confirma. São duas contas: a vida que se perde contra a que se cura, e a mana que entra contra a que sai. Primeiro pagam-se as habilidades com recarga; o que sobra vira Estilhaço.

**O medido é de antes da vida e da mana,** com o Cajado de perto. Ao lado, o que a conta prevê para o jogo novo: se acertar, **as lutas ficam mais curtas.** É a primeira coisa que o piloto mede outra vez.
<!-- MEDIDO -->
| Quem | Medido, antes da B1a | Conta, com a B1a | Diferença |
|---|---|---|---|
| Ajudante | 2.0 s | 1.5 s | -23% |
| Restolha | 2.1 s | 1.5 s | -27% |
| Cepo | 3.6 s | 3.1 s | -15% |
| Domingos (chefe) | 16.0 s | 10.1 s | -37% |
<!-- FIM MEDIDO -->

**Medido antes, e ainda usado:** 5,4 lacaios de pé e 60% do dano na pessoa mirada. No meio de cinco, 0,42 golpe por segundo chega nele.
**Suposto:** a parte do tempo em que o golpe dele acerta (45% de perto, 50% a meia distância, 55% de longe); na Pira, um corpo para estalar a cada 6 s, 9 s no chefe; corpo que sobra e vira mana a cada 4 s, 20 s no chefe; quanto cada proteção evita; Poder 15, 30, 50 e 60 nos níveis 5, 10, 20 e 30, com 0, 1, 4 e 6 lendários.
**"Num só" é um chefe,** com a Ultimate pronta à chegada. **O simulador não vê** a esquiva, quem é fraco ou resiste ao elemento, a vida dos lacaios, a distância, e quem foge ou chama reforço.
**"Aguenta"** compara quantas vezes o dano de cinco se suporta durante um minuto, com os quatro goles.

### As três da etapa 1, como se jogam já
Só o que existe na etapa 1: sem lendário, sem Ultimate, com o Estilhaço na barra. Contra o meio das três.
<!-- ETAPA1 -->
| Build | Nível 5 | 10 | 15 | Num só, em cinco (15) | Aguenta (15) | Mana: entra, gasta (15) | Estilhaço a cada |
|---|---|---|---|---|---|---|---|
| Fogueira | 98% | 95% | 97% | 85%, 109% | 102% | 9.4, 9.4 por segundo | 6.4 s |
| Fila gelada | 95% | 103% | 99% | 109%, 89% | 92% | 9.8, 9.8 por segundo | 5.7 s |
| Coveiro | 107% | 101% | 104% | 106%, 102% | 107% | 9.7, 9.7 por segundo | 6.8 s |
<!-- FIM ETAPA1 -->

### As catorze a rever
A nota de hoje, sem mexer nelas. Em negrito, o que está fora de 85 a 120%.
<!-- REVER -->
| Build | Se revê na etapa | Nível 5 | 10 | 20 | 30 |
|---|---|---|---|---|---|
| Lâmina de gelo | 2 | 99% | 95% | 88% | 93% |
| Ossada | 2 | 93% | 88% | **79%** | 85% |
| Trovoada | E3 | 104% | 97% | 110% | 113% |
| Três trovões | 4 | 106% | 85% | 102% | 95% |
| Fogo-fátuo | 4 | 92% | 97% | 88% | 93% |
| Vapor | 4 | 110% | 108% | 98% | 97% |
| Ofício de trevas | 2 | 96% | 118% | 95% | 98% |
| Ceifeiro | 3 | **138%** | 116% | 110% | 111% |
| Mestre dos mortos | 4 | 87% | **81%** | 86% | **83%** |
| Atirador | 2v | 107% | 100% | **134%** | **157%** |
| Vala de peste | 5 e 6 | 109% | 98% | 102% | 92% |
| Vidro | 5 e 6 | 107% | 116% | 113% | 119% |
| Cego | 5 e 6 | 97% | 112% | 103% | 99% |
| Vigília | 4 | 98% | 96% | 105% | 105% |
<!-- FIM REVER -->

### As dezessete, completas
<!-- TABELA -->
**Nível 5** (Poder 15, Normal). Meio: 36 de dano por segundo em um, 66 em cinco; parado no meio de cinco, cai em 51 s a beber e 17 s sem beber.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 98% | 95% | 101% | 2.9 s | 7.7 s | 13.3 s |
| Lâmina de gelo | 94% | 104% | 104% | 3.0 s | 8.0 s | 13.5 s |
| Fila gelada | 104% | 83% | 88% | 2.7 s | 7.2 s | 12.9 s |
| Ossada | 102% | 84% | 105% | 2.8 s | 7.4 s | 13.1 s |
| Trovoada | 89% | 118% | 102% | 3.2 s | 8.4 s | 13.7 s |
| Três trovões | 106% | 107% | 96% | 2.7 s | 7.1 s | 12.9 s |
| Fogo-fátuo | 86% | 98% | 106% | 3.3 s | 8.8 s | 13.9 s |
| Vapor | 99% | 120% | 81% | 2.8 s | 7.6 s | 13.2 s |
| Coveiro | 112% | 99% | 102% | 2.5 s | 6.7 s | 12.6 s |
| Ofício de trevas | 92% | 100% | 97% | 3.1 s | 8.2 s | 13.6 s |
| Ceifeiro | 117% | 158% | 82% | 2.4 s | 6.4 s | 12.3 s |
| Mestre dos mortos | 94% | 80% | 100% | 3.0 s | 8.1 s | 13.5 s |
| Atirador | 102% | 112% | 99% | 2.8 s | 7.4 s | 13.0 s |
| Vala de peste | 115% | 103% | 126% | 2.5 s | 6.6 s | 12.4 s |
| Vidro | 99% | 116% | 93% | 2.9 s | 7.7 s | 13.2 s |
| Cego | 100% | 94% | 91% | 2.8 s | 7.5 s | 13.1 s |
| Vigília | 101% | 96% | 101% | 2.8 s | 7.5 s | 13.1 s |

**Nível 10** (Poder 30, Tormento 1). Meio: 58 de dano por segundo em um, 108 em cinco; parado no meio de cinco, cai em 31 s a beber e 11 s sem beber.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 87% | 100% | 100% | 4.3 s | 11.4 s | 17.1 s |
| Lâmina de gelo | 90% | 100% | 120% | 4.1 s | 11.0 s | 16.7 s |
| Fila gelada | 110% | 76% | 87% | 3.4 s | 9.0 s | 14.3 s |
| Ossada | 105% | 70% | 115% | 3.5 s | 9.4 s | 14.6 s |
| Trovoada | 87% | 107% | 102% | 4.3 s | 11.4 s | 17.3 s |
| Três trovões | 89% | 81% | 100% | 4.2 s | 11.2 s | 16.8 s |
| Fogo-fátuo | 91% | 102% | 115% | 4.1 s | 10.8 s | 16.3 s |
| Vapor | 109% | 107% | 90% | 3.4 s | 9.1 s | 15.0 s |
| Coveiro | 113% | 86% | 100% | 3.3 s | 8.8 s | 14.1 s |
| Ofício de trevas | 115% | 122% | 92% | 3.2 s | 8.6 s | 14.5 s |
| Ceifeiro | 105% | 126% | 86% | 3.5 s | 9.4 s | 14.7 s |
| Mestre dos mortos | 99% | 64% | 98% | 3.8 s | 10.0 s | 15.3 s |
| Atirador | 92% | 109% | 100% | 4.1 s | 10.8 s | 16.2 s |
| Vala de peste | 100% | 95% | 134% | 3.7 s | 9.9 s | 14.9 s |
| Vidro | 108% | 125% | 86% | 3.5 s | 9.2 s | 14.4 s |
| Cego | 116% | 108% | 104% | 3.2 s | 8.5 s | 13.8 s |
| Vigília | 98% | 93% | 100% | 3.8 s | 10.1 s | 15.1 s |

**Nível 20** (Poder 50, Tormento 3). Meio: 127 de dano por segundo em um, 245 em cinco; parado no meio de cinco, cai em 33 s a beber e 12 s sem beber.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 85% | 112% | 100% | 3.8 s | 10.2 s | 15.6 s |
| Lâmina de gelo | 85% | 91% | 137% | 3.8 s | 10.2 s | 15.8 s |
| Fila gelada | 128% | 82% | 83% | 2.6 s | 6.8 s | 12.8 s |
| Ossada | 87% | 71% | 114% | 3.7 s | 10.0 s | 15.0 s |
| Trovoada | 84% | 136% | 97% | 3.9 s | 10.4 s | 16.2 s |
| Três trovões | 107% | 96% | 88% | 3.1 s | 8.1 s | 13.6 s |
| Fogo-fátuo | 82% | 95% | 114% | 4.0 s | 10.7 s | 16.1 s |
| Vapor | 100% | 96% | 83% | 3.3 s | 8.7 s | 14.6 s |
| Coveiro | 126% | 108% | 101% | 2.6 s | 6.9 s | 12.9 s |
| Ofício de trevas | 89% | 100% | 88% | 3.7 s | 9.8 s | 15.8 s |
| Ceifeiro | 86% | 134% | 97% | 3.8 s | 10.2 s | 15.7 s |
| Mestre dos mortos | 103% | 70% | 103% | 3.2 s | 8.4 s | 13.8 s |
| Atirador | 140% | 129% | 120% | 2.3 s | 6.2 s | 12.4 s |
| Vala de peste | 110% | 95% | 140% | 3.0 s | 7.9 s | 13.6 s |
| Vidro | 95% | 130% | 88% | 3.4 s | 9.2 s | 14.4 s |
| Cego | 104% | 102% | 100% | 3.2 s | 8.4 s | 13.7 s |
| Vigília | 109% | 100% | 95% | 3.0 s | 8.0 s | 13.5 s |

**Nível 30** (Poder 60, Tormento 6). Meio: 209 de dano por segundo em um, 432 em cinco; parado no meio de cinco, cai em 36 s a beber e 13 s sem beber.

| Build | Num só | Em cinco | Média | Aguenta | Pico | Ele / habilidades / lacaios / estados | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|---|---|---|
| Fogueira | 80% | 103% | **91%** | 99% | 356 | 16 / 64 / 7 / 13% | 4.1 s | 11.0 s | 16.6 s |
| Lâmina de gelo | 93% | 93% | **93%** | 136% | 661 | 31 / 52 / 16 / 1% | 3.6 s | 9.5 s | 14.8 s |
| Fila gelada | 135% | 82% | **109%** | 84% | 115 | 17 / 27 / 55 / 1% | 2.5 s | 6.5 s | 12.6 s |
| Ossada | 97% | 72% | **85%** | 115% | 262 | 25 / 37 / 37 / 2% | 3.4 s | 9.1 s | 14.4 s |
| Trovoada | 86% | 140% | **113%** | 100% | 316 | 14 / 65 / 5 / 16% | 3.8 s | 10.2 s | 16.1 s |
| Três trovões | 103% | 88% | **95%** | 94% | 259 | 27 / 9 / 49 / 14% | 3.2 s | 8.6 s | 13.9 s |
| Fogo-fátuo | 86% | 100% | **93%** | 117% | 300 | 16 / 65 / 6 / 12% | 3.9 s | 10.3 s | 15.7 s |
| Vapor | 99% | 95% | **97%** | 82% | 430 | 55 / 34 / 0 / 12% | 3.3 s | 8.9 s | 14.8 s |
| Coveiro | 125% | 101% | **113%** | 104% | 627 | 23 / 61 / 8 / 8% | 2.7 s | 7.1 s | 13.0 s |
| Ofício de trevas | 92% | 103% | **98%** | 89% | 463 | 16 / 63 / 6 / 15% | 3.6 s | 9.6 s | 15.6 s |
| Ceifeiro | 91% | 131% | **111%** | 95% | 367 | 73 / 9 / 0 / 19% | 3.7 s | 9.7 s | 15.1 s |
| Mestre dos mortos | 101% | 65% | **83%** | 102% | 43 | 20 / 19 / 60 / 1% | 3.3 s | 8.8 s | 14.1 s |
| Atirador | 165% | 150% | **157%** | 114% | 817 | 27 / 58 / 6 / 9% | 2.0 s | 5.4 s | 11.7 s |
| Vala de peste | 100% | 84% | **92%** | 137% | 257 | 31 / 51 / 7 / 11% | 3.3 s | 8.8 s | 14.4 s |
| Vidro | 102% | 137% | **119%** | 88% | 570 | 40 / 52 / 5 / 3% | 3.3 s | 8.7 s | 14.1 s |
| Cego | 101% | 97% | **99%** | 107% | 263 | 25 / 31 / 41 / 3% | 3.3 s | 8.8 s | 14.0 s |
| Vigília | 109% | 101% | **105%** | 97% | 238 | 19 / 44 / 36 / 1% | 3.1 s | 8.1 s | 13.6 s |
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
| Cavaleiro da Morte | 102% | 90% |
| Bruxa das Águas | 99% | 93% |
| Bruxa do Fogo | 96% | 97% |
| Clérigo Sombrio | 97% | 88% |
| Caçador Sombrio | 99% | 86% |
<!-- FIM CLASSES -->

### Arma contra arma
**No Necromante:** as mesmas 17 builds, no nível 30, trocando só a arma. A média tem de ficar na faixa do item 20.
<!-- ARMAS -->
| Arma | Golpe dele, num só | Golpe dele, em cinco | A build inteira, num só | Em cinco | Média |
|---|---|---|---|---|---|
| Cajado | 59 | 103 | 100% | 96% | **98%** |
| Pá | 78 | 109 | 114% | 98% | **106%** |
| Tenebrário | 43 | 97 | 97% | 99% | **98%** |
| Varinha | 62 | 113 | 111% | 100% | **105%** |
| Varinha de três pontas | 46 | 116 | 94% | 101% | **97%** |
| Foice | 52 | 150 | 100% | 111% | **106%** |
| Foice de corrente | 54 | 128 | 100% | 102% | **101%** |
| Grimório | 31 | 75 | 89% | 92% | **90%** |
| Grimório dos gritos | 40 | 94 | 95% | 101% | **98%** |
<!-- FIM ARMAS -->
A Pá e a Foice têm ainda a Guarda, que aqui não entra. O Grimório fere menos com a mão; a vantagem dele cresce com quem veste para lacaio ou magia. **O simulador não vê a distância:** o piloto diz se atirar de 7 m vale demais.

**Em todas as classes,** a arma nua, no nível 1, sem o que ela provoca.
<!-- NUAS -->
| Classe | Arma | Num só, por segundo | Em cinco | Contra o meio da classe | Alcance |
|---|---|---|---|---|---|
| **Necromante** | Cajado | 12.3 | 20.3 | 102% | 7 m |
|  | Pá | 16.0 | 21.2 | 121% | 1.8 m |
|  | Tenebrário | 8.6 | 18.1 | 81% | 3.5 m |
|  | Varinha | 12.9 | 22.3 | 110% | 7 m |
|  | Varinha de três pontas | 10.3 | 24.6 | 103% | 5 m |
|  | Foice | 9.0 | 24.6 | 97% | 2.6 m |
|  | Foice de corrente | 11.2 | 25.1 | 108% | 5 m |
|  | Grimório | 7.9 | 18.0 | 77% | 5 m |
|  | Grimório dos gritos | 10.5 | 23.0 | 100% | 5 m |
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

### A procura do que quebra
<!-- QUEBRA -->
| Nível | O que se procurou | Pior achada | Contra o meio | Contra a melhor build bem vestida | Chefe cai em | Passa? |
|---|---|---|---|---|---|---|
| 5 | Dano num só, em chefe | Silêncio, Mó de ossos (Mó que junta), Cinza nos olhos (Cinza acesa), Calar (De medo), Corrente do livro (Volta à mão), Ultimate Ofício de trevas (Uma por irmão); Pá de Coveiro de fogo, Resto da hora, Terra solta, Ferida aberta, Olho de copista, Ferro preso, Véspera; 3 de Couro da Cova | 167% | 126% | 10.4 s; no meio, 13.1 s | sim |
| 5 | Dano em cinco | Silêncio, Sopro frio (Sopro longo), Cortejo (Cortejo de guerra), De cova a cova (Chega batendo), Bolor (Bolor que corre), Ultimate Vala comum (Vala que devolve); Foice de Guerra de raio, Ninguém cai sozinho, Olho de copista, Última vela, Água parada, Joelheiras de Quem Enterrou, Pão repartido; 3 de Couro da Cova | 174% | 101% | – | sim |
| 10 | Dano num só, em chefe | Silêncio, Alcunha (Alcunha da casa), Mó de ossos (Mó que volta), Pegada fria (Pegada que corta), Rasto de cera (Rasto dos mortos), Ultimate Vala comum (Vala que devolve); Pá de Coveiro de fogo, Terceira badalada, Olho de copista, Véspera, Terra solta, Cera derretida, Terra faminta; 3 de Couro da Cova | 229% | 149% | 10.7 s; no meio, 15.0 s | sim |
| 10 | Dano em cinco | Silêncio, Cinza nos olhos (Cinza que espalha), Estilhaço de osso (Crava), Rasto de cera (Rasto dos mortos), Ceifa geral (Ceifa de três), Ultimate Ossário de pé (Gigante que desaba); Foice de Guerra de raio, Terceira badalada, Olho de copista, Ferro preso, Maré, Joelheiras de Quem Enterrou, Ferida aberta; 3 de Couro da Cova | 210% | 130% | – | sim |
| 20 | Dano num só, em chefe | Pira, Estilhaço de osso (Crava), Alcunha (Dita alto), Apagar (Passa o lume), Estalar ossos (Estouro seco), Ultimate Vala comum (Vala que devolve); Pá de Coveiro de fogo, Olho de copista, Lasca dobrada, Carta sem Resposta, Brasa funda, Ferro preso, Cinza quente; 3 de Aço do Copista | 255% | 126% | 9.5 s; no meio, 14.4 s | sim |
| 20 | Dano em cinco | Cova Rasa, Estilhaço de osso (Crava), Apagar (No escuro), Cinza nos olhos (Cinza acesa), Sopro frio (Sopro que recolhe), Ultimate Vala comum (Vala que engole); Tenebrário de Finados de fogo, A do Meio, Lasca dobrada, Passo de claustro, Olho de copista, Vento de volta, Ferida aberta; 3 de Aço do Copista | 246% | 149% | – | sim |
| 30 | Dano num só, em chefe | Pira, Estalar ossos (Estouro seco), Apagar (Passa o lume), Estilhaço de osso (Crava), Alcunha (Dita alto), Ultimate Vala comum (Vala que devolve); Duas Penas de fogo, Lasca dobrada, Olho de copista, Carta sem Resposta, Brasa funda, Hora certa, Ferro preso; 3 de Aço do Copista | 309% | 135% | 8.7 s; no meio, 14.4 s | sim |
| 30 | Dano em cinco | Pira, Estilhaço de osso (Crava), Apagar (Passa o lume), Sopro frio (Sopro que recolhe), Estalar ossos (Estouro largo), Ultimate Dia de ira (Ira que passa); Tenebrário de Finados, Lasca dobrada, Estouro em cadeia, Carta sem Resposta, Olho de copista, Passo de claustro, Vento de volta; 3 de Aço do Copista | 278% | 145% | – | sim |

**As mesmas 17 builds com as melhores peças, contra o meio de hoje.** Num só: nível 5, 119% (a melhor, 133%); nível 10, 122% (a melhor, 153%); nível 20, 127% (a melhor, 203%); nível 30, 150% (a melhor, 230%). Em cinco: nível 5, 115% (a melhor, 173%); nível 10, 123% (a melhor, 162%); nível 20, 137% (a melhor, 165%); nível 30, 143% (a melhor, 192%).

**Defesa: parado no meio de cinco pessoas comuns**

| Nível | O que se procurou | Pior achada | Aguenta cinco | Contra o meio | Dano em cinco | Contra a melhor build bem vestida | Cura / perda: sem poção, com poção | Passa? |
|---|---|---|---|---|---|---|---|---|
| 5 | Ficar de pé | Abade, Mó de ossos (Nora), Chão de vidro (Vidro dele), Cortejo (Despedida), Ceifa geral (Ceifa que paga), Ultimate Noite branca (Noite que quebra); Pá de Coveiro de raio, Ninguém cai sozinho, Água parada, Passo de claustro, Resto da hora, Dois de uma vez, Sandálias de Quem Não Voltou; 3 de Couro do Coveiro | 125 s; no meio, 51 s | 171% | 92% | 110% | 24%, 53% | sim |
| 5 | Dano e defesa ao mesmo tempo | Mão Fria, Apagar (No escuro), Sopro frio (Sopro longo), Estalar ossos (Estouro que prende), Corrente do livro (Volta à mão), Ultimate Vala comum (Vala que devolve); Foice de Guerra de raio, Água parada, Ninguém cai sozinho, Hora certa, Luva da Mão Viva, Cinza quente, Última vela; 3 de Couro da Cova | 93 s; no meio, 51 s | 147% | 150% | 109% | 21%, 45% | sim |
| 10 | Ficar de pé | Abade, Chão de vidro (Vidro dele), Rasto de cera (Cera fria), Cinza nos olhos (Cinza que espalha), Calar (Calar e ouvir), Ultimate Noite branca (Noite que quebra); Pá de Coveiro de raio, A Quarenta e Uma, Maré, Livro fechado, Cinza no vento, Passo de claustro, Ferida aberta; 3 de Couro do Coveiro | 105 s; no meio, 31 s | 250% | 96% | 141% | 21%, 45% | sim |
| 10 | Dano e defesa ao mesmo tempo | Mão Fria, Pegada fria (Pegada que fica), Calar (Calar o ferro), Cinza nos olhos (Cinza de susto), Mó de ossos (Mó que junta), Ultimate Noite branca (Noite que quebra); Foice de Guerra de raio, Terceira badalada, Olho de copista, Carta sem Resposta, Mão que marca, Terra faminta, Véspera; 3 de Couro do Coveiro | 76 s; no meio, 31 s | 204% | 146% | 121% | 16%, 36% | sim |
| 20 | Ficar de pé | Abade, Estalar ossos (Estouro que prende), Toque de avançar (Roda), Calar (Calar o ferro), Cinza nos olhos (Cinza de susto), Ultimate Noite branca (Noite que quebra); Pá de Coveiro de frio, Ninguém cai sozinho, Coifa dos Quarenta e Um Pontos, Livro fechado, Estouro em cadeia, Corda cortada, Osso que volta; 3 de Linho do Claustro | 171 s; no meio, 33 s | 299% | 54% | 142% | 25%, 57% | sim |
| 20 | Dano e defesa ao mesmo tempo | Pira, Estilhaço de osso (Crava), Estalar ossos (Estouro largo), Sopro frio (Sopro que recolhe), Cinza nos olhos (Cinza que espalha), Ultimate Noite branca (Noite que quebra); Foice de Guerra de raio, Brasa funda, Lasca dobrada, Carta sem Resposta, Estouro em cadeia, Ferro preso, Passo de claustro; 3 de Aço do Copista | 87 s; no meio, 33 s | 208% | 202% | 131% | 17%, 40% | sim |
| 30 | Ficar de pé | Abade, Mortalha (Linho que gela), Pegada fria (Duas pegadas), Vala aberta (Vala larga), Toque de avançar (Roda), Ultimate Noite branca (Noite que quebra); Pá de Coveiro, Pena de garça, Ninguém cai sozinho, Véspera, Linho pesado, Corda cortada, Ferida aberta; 3 de Couro do Coveiro | 239 s; no meio, 36 s | 332% | 49% | 144% | 25%, 63% | sim |
| 30 | Dano e defesa ao mesmo tempo | Abade, Sopro frio (Geada), Estilhaço de osso (Crava), Apagar (No escuro), Cinza nos olhos (Cinza que espalha), Ultimate Noite branca (Noite que quebra); Foice de Guerra de fogo, Cinza no vento, Lasca dobrada, Carta sem Resposta, Terceira badalada, Vento de volta, Ferro preso; 3 de Aço do Copista | 97 s; no meio, 36 s | 212% | 216% | 131% | 17%, 41% | sim |

**As mesmas 17 builds vestidas para aguentar, contra o meio de hoje:** nível 5, 130% (a melhor, 155%); nível 10, 145% (a melhor, 177%); nível 20, 173% (a melhor, 211%); nível 30, 187% (a melhor, 231%).

**A que menos aguenta, das 17:** nível 5, Vapor, 81%; nível 10, Vidro, 86%; nível 20, Vapor, 83%; nível 30, Vapor, 82%.
<!-- FIM QUEBRA -->

**O que a primeira procura partiu, e a peça que se corrigiu.** Nenhum inimigo subiu.
- **Estilhaço de graça:** Lasca dobrada (1 em cada 6 a 5), Vai e volta (35%), Colheita larga (40 a 60% de cada corpo), mana devolvida (5 por segundo), Voz alta (15 a 20%), Terceira badalada (130 a 160%), Terra solta (30 a 45%).
- **Não cair:** Mortalha (2,5 a 4 s, a cada 26 s), Abade (lacaios com 1,3 vez a vida), Silêncio (2% por nome), Joelheiras de Quem Enterrou (15%), Ninguém cai sozinho (a cada 4 s), Relicário (120 s), Cristal dos Mortos (30 s).

**O que a procura não joga, e como ficou fechado**

| Tentativa | Antes | Agora |
|---|---|---|
| Toque de avançar sem parar | 91% do tempo | No máximo o que o vale já alcança: 6 s em cada 7,2, mais os gestos |
| Parar a mesma pessoa sem parar | Sem limite, somando fontes | Item 11: até 3 s em cada 6 |
| Mortalha, Cinza, Pegada e Calar em fila | Oito proteções multiplicavam-se | Itens 11 e 14 |
| Mortalha sem parar | Quase metade do tempo | No máximo o que o vale já alcança: 4 s em cada 15, mais o gesto |
| Duas Ultimates seguidas | As quedas de uma enchiam a outra | Recarga de 60 s, que nada encurta |
| Meia Ultimate a salvar da morte (Barra da Vigília com Noite branca) | A cada 15 quedas | Só com a recarga inteira |
| **Estilhaço sem parar:** Varapau do Lopo, Lasca dobrada e mana devolvida | 1 por segundo, 228% da melhor | O Varapau só vale nas que têm recarga; mana devolvida, 5 por segundo, e não 10 |
| **Curar mais do que se perde:** poção, 2% de cura por atributo e menos dano | Não se caía | Cura por atributo, 1%; passivas, 15%; cura da poção, +15%; Relicário a cada 120 s |
| Reação em cadeia: cinco com Veneno e um fogo | 25 explosões | Uma por pessoa em cada conjuro |
| Exército que não cai | – | No Tormento 6 um lacaio cai em 2 golpes; com tudo em vida, em 4 ou 5 |

### O que o piloto joga para confirmar
1. **Tempo de derrubar** Ajudante, Ceifeira, Lenhador e Domingos com a B1a. Se caírem depressa demais, baixa-se primeiro a volta da poção, para 40 s, e depois a mana; a vida deles, por último.
2. **Mana:** quanto tempo fica sem poder soltar o Estilhaço, e quantos solta por minuto (a conta diz 9).
3. **Guarda:** Pá contra Cajado, na mesma luta: vida perdida e poções bebidas.
4. **A pior em chefe,** níveis 10 e 30 da tabela: Domingos não cai em menos de 60% do tempo da Fila gelada.
5. **"Ficar de pé",** nível 20: parado no meio de cinco, tem de cair.
6. **Quantos lacaios ficam de pé,** agora que se erguem sozinhos: a conta usa os 5,4 de antes.
7. **O Cajado e a Varinha a 7 m:** se atirar de longe deixar de custar, baixa-se o alcance para 6 m, e não o dano.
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
