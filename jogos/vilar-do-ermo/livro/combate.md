# Combate
**O que é.** A conta: do golpe até a vida que se perde. O que foi medido no jogo está no diário `../combate.md`.
**Para que serve.** Para nada quebrar. Todo número de dano passa por aqui, uma vez.

## Decidido
### A fórmula
```
dano = base do golpe
     × (1 + nível + linhas de dano da peça)          grupo 1, soma
     × (1 + árvore)                                   grupo 2, soma
     × (1 + atributo)                                 grupo 3, soma
     × (1 + Vulnerável)      se a pessoa está         grupo 4, soma
     × (1 + dano crítico)    se saiu crítico          grupo 5, soma
     × regra                                          grupo 6, multiplica: Caminho, variação, poder, conjunto, Ultimate
     × elemento da pessoa    1,25 fraca, 0,8 resiste
```
1. **Dentro do grupo soma; entre grupos multiplica.**
2. **Tetos:**

| | | | |
|---|---|---|---|
| Regra, no golpe e no exército | 1,8 vez | Recarga | 40%, nunca abaixo de 2,5 s |
| Regra, em habilidade | 1,5 vez | Área; duração | +40% cada |
| Grupos 2, 3, 4 e 6 juntos | acima de 2 vezes conta metade | Menos dano recebido | 30% |
| Grupo de Vulnerável | +50% | Chance de crítico; dano | 50%; +150% |

3. Fora do teto: o tamanho dos três lacaios do Abade, os golpes que a Matraca manda, e a lâmina presa, que vale 2 vezes.
4. **O que eles tiram dele:** `golpe × (1 − menos dano) × (1 − resistência)`.

### Crítico
5. **5% de chance, metade a mais de dano,** para começar. Sobe por peça, árvore, atributo e Raspadeira.
6. **Sem azar:** a chance enche um balde, e o crítico sai quando ele transborda. Vem entre metade e uma vez e meia do esperado: nunca seca, nunca dois seguidos por sorte.
7. Um sorteio por golpe ou conjuro, e não por pessoa. Habilidade e lacaio também dão crítico; os lacaios usam a chance dele, com um balde só para todos.
8. Número maior, com som de osso rachado.

### O que limita o que se repete
9. **Muitas habilidades de ferir:** com 3 vestidas, a recarga delas demora 30% mais; com 4, 80%. A tela avisa ao trocar.
10. **Por segundo:** 4 estouros, 6 saltos de raio, 4 quedas que devolvem calor, 1 s de recarga devolvida, 1 golpe forçado por lacaio a cada 2 s, 1 corpo criado a cada 2 s. **Calor devolvido por poder e passiva:** 8 a cada 10 s.
11. **Ultimate:** tira no máximo 25% da vida de um chefe por uso, e 60% da de gente forte. O que devolve barra não conta enquanto ela dura.
12. **Guarda do chefe:** o que passa de 7% da vida dele por segundo, na média de 3 s, conta um terço.

### Inimigos
13. Vida × (1 + 0,17 por ponto de força da cidade) × Inverno. Dano × (1 + 0,36 por ponto) × Inverno; contra lacaio, 0,21. A tabela do Inverno está em `../builds.md`. **Não se sobe inimigo para tapar peça forte.**
14. O que cai: chance e nível em `invernos.json` e `rpg.json`.

### Equilíbrio
15. **Faixa:** cada build fica entre 85 e 120% do meio do seu nível, somando uma pessoa e um grupo de cinco. Cada uma é a melhor em alguma coisa.
16. **Teto da procura:** nenhuma combinação possível acima de 150%.
17. Fora da faixa, corrige-se a peça ou o Caminho, de 5 em 5 pontos.

## O que o simulador diz
É **conta**, e o piloto confirma. O modelo parte do que foi medido: 0,49 golpe por segundo em 1,29 pessoa, 5,4 lacaios de pé, 60% do dano na pessoa mirada.
<!-- MEDIDO -->
| Quem | Medido | Conta | Erro |
|---|---|---|---|
| Ajudante | 2.0 s | 2.0 s | -1% |
| Restolha | 2.1 s | 2.0 s | -6% |
| Cepo | 3.6 s | 4.0 s | +10% |
| Domingos (chefe) | 16.0 s | 13.1 s | -18% |
<!-- FIM MEDIDO -->

**Supostos, não medidos:** sobram 1,3 de calor por segundo para habilidades; uma Ultimate a cada 45 s em grupo e 60 s em chefe; peça de nível 1,5, 3, 5 e 6 nos níveis 5, 10, 20 e 30.
<!-- TABELA -->
**Nível 5** (peça 1.5, vale). Meio: 27 de dano por segundo em um, 44 em cinco; aguenta 14.7 s.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 87% | 96% | 103% | 4.4 s | 11.7 s | 17.5 s |
| Lâmina de gelo | 103% | 115% | 105% | 3.7 s | 9.8 s | 14.7 s |
| Fila gelada | 126% | 109% | 93% | 3.0 s | 8.0 s | 12.0 s |
| Ossada | 123% | 112% | 103% | 3.1 s | 8.2 s | 12.3 s |
| Trovoada | 75% | 91% | 104% | 5.1 s | 13.5 s | 20.3 s |
| Três trovões | 104% | 107% | 100% | 3.7 s | 9.7 s | 14.6 s |
| Fogo-fátuo | 91% | 105% | 104% | 4.2 s | 11.1 s | 16.6 s |
| Vapor | 82% | 100% | 90% | 4.6 s | 12.3 s | 18.5 s |
| Coveiro | 89% | 86% | 96% | 4.3 s | 11.4 s | 17.1 s |
| Ofício de trevas | 76% | 93% | 97% | 5.0 s | 13.3 s | 20.0 s |
| Ceifeiro | 91% | 133% | 79% | 4.2 s | 11.1 s | 16.7 s |
| Matraca | 117% | 96% | 97% | 3.2 s | 8.6 s | 12.9 s |
| Rasura | 107% | 82% | 103% | 3.5 s | 9.5 s | 14.2 s |
| Vala de peste | 102% | 101% | 113% | 3.7 s | 9.9 s | 14.9 s |
| Vidro | 100% | 125% | 96% | 3.8 s | 10.1 s | 15.1 s |
| Cego | 92% | 75% | 96% | 4.1 s | 11.0 s | 16.5 s |
| Vigília | 107% | 100% | 103% | 3.6 s | 9.5 s | 14.2 s |

**Nível 10** (peça 3, Inverno 1). Meio: 42 de dano por segundo em um, 83 em cinco; aguenta 9.9 s.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 92% | 106% | 101% | 5.6 s | 14.9 s | 22.4 s |
| Lâmina de gelo | 116% | 112% | 115% | 4.4 s | 11.9 s | 17.8 s |
| Fila gelada | 124% | 85% | 94% | 4.2 s | 11.1 s | 16.7 s |
| Ossada | 120% | 96% | 109% | 4.3 s | 11.5 s | 17.2 s |
| Trovoada | 77% | 97% | 99% | 6.7 s | 17.8 s | 26.7 s |
| Três trovões | 117% | 109% | 103% | 4.4 s | 11.8 s | 17.6 s |
| Fogo-fátuo | 94% | 111% | 109% | 5.5 s | 14.5 s | 21.8 s |
| Vapor | 88% | 100% | 85% | 5.9 s | 15.6 s | 23.4 s |
| Coveiro | 97% | 94% | 90% | 5.3 s | 14.2 s | 21.3 s |
| Ofício de trevas | 89% | 119% | 88% | 5.8 s | 15.5 s | 23.2 s |
| Ceifeiro | 98% | 115% | 77% | 5.2 s | 14.0 s | 20.9 s |
| Matraca | 145% | 91% | 95% | 3.6 s | 9.5 s | 14.2 s |
| Rasura | 100% | 68% | 100% | 5.2 s | 13.7 s | 20.6 s |
| Vala de peste | 97% | 87% | 123% | 5.3 s | 14.1 s | 21.2 s |
| Vidro | 103% | 126% | 85% | 5.0 s | 13.4 s | 20.1 s |
| Cego | 100% | 84% | 108% | 5.1 s | 13.7 s | 20.5 s |
| Vigília | 130% | 104% | 106% | 3.9 s | 10.5 s | 15.8 s |

**Nível 20** (peça 5, Inverno 3). Meio: 82 de dano por segundo em um, 179 em cinco; aguenta 9.1 s.

| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|
| Fogueira | 100% | 113% | 102% | 5.1 s | 13.6 s | 20.4 s |
| Lâmina de gelo | 109% | 106% | 116% | 4.7 s | 12.4 s | 18.7 s |
| Fila gelada | 109% | 68% | 96% | 4.7 s | 12.4 s | 18.6 s |
| Ossada | 114% | 100% | 116% | 4.4 s | 11.9 s | 17.8 s |
| Trovoada | 77% | 114% | 98% | 6.6 s | 17.7 s | 26.6 s |
| Três trovões | 121% | 104% | 89% | 4.2 s | 11.2 s | 16.8 s |
| Fogo-fátuo | 87% | 98% | 118% | 5.9 s | 15.6 s | 23.4 s |
| Vapor | 87% | 95% | 81% | 5.8 s | 15.6 s | 23.4 s |
| Coveiro | 113% | 112% | 92% | 4.5 s | 12.0 s | 18.1 s |
| Ofício de trevas | 89% | 111% | 91% | 5.7 s | 15.3 s | 22.9 s |
| Ceifeiro | 92% | 95% | 72% | 5.5 s | 14.8 s | 22.2 s |
| Matraca | 146% | 87% | 96% | 3.5 s | 9.3 s | 13.9 s |
| Rasura | 102% | 69% | 116% | 5.0 s | 13.3 s | 19.9 s |
| Vala de peste | 98% | 90% | 131% | 5.2 s | 13.9 s | 20.8 s |
| Vidro | 84% | 105% | 100% | 6.1 s | 16.1 s | 24.2 s |
| Cego | 95% | 82% | 102% | 5.4 s | 14.3 s | 21.5 s |
| Vigília | 138% | 102% | 101% | 3.7 s | 9.8 s | 14.7 s |

**Nível 30** (peça 6, Inverno 6). Meio: 130 de dano por segundo em um, 297 em cinco; aguenta 8.8 s.

| Build | Num só | Em cinco | Média | Aguenta | Pico | Ele / habilidades / lacaios / estados | Cai comum | forte | chefe |
|---|---|---|---|---|---|---|---|---|---|
| Fogueira | 100% | 104% | **102%** | 109% | 554 | 22 / 56 / 9 / 14% | 5.3 s | 14.2 s | 21.3 s |
| Lâmina de gelo | 113% | 102% | **107%** | 111% | 421 | 50 / 32 / 19 / 0% | 4.7 s | 12.6 s | 18.9 s |
| Fila gelada | 110% | 70% | **90%** | 94% | 133 | 31 / 36 / 33 / 0% | 4.8 s | 12.9 s | 19.4 s |
| Ossada | 109% | 104% | **107%** | 111% | 275 | 22 / 55 / 23 / 1% | 4.9 s | 13.0 s | 19.5 s |
| Trovoada | 81% | 115% | **98%** | 107% | 455 | 19 / 61 / 6 / 14% | 6.6 s | 17.5 s | 26.2 s |
| Três trovões | 118% | 100% | **109%** | 87% | 310 | 33 / 14 / 39 / 14% | 4.5 s | 12.0 s | 18.0 s |
| Fogo-fátuo | 96% | 109% | **103%** | 114% | 362 | 18 / 64 / 7 / 11% | 5.5 s | 14.7 s | 22.1 s |
| Vapor | 89% | 95% | **92%** | 78% | 661 | 40 / 50 / 0 / 10% | 6.0 s | 15.9 s | 23.9 s |
| Coveiro | 113% | 111% | **112%** | 101% | 626 | 16 / 67 / 9 / 8% | 4.7 s | 12.5 s | 18.8 s |
| Ofício de trevas | 89% | 110% | **100%** | 98% | 723 | 14 / 68 / 5 / 13% | 5.9 s | 15.8 s | 23.8 s |
| Ceifeiro | 97% | 96% | **96%** | 74% | 426 | 67 / 11 / 0 / 22% | 5.5 s | 14.6 s | 22.0 s |
| Matraca | 137% | 77% | **107%** | 94% | 31 | 9 / 26 / 65 / 0% | 3.9 s | 10.4 s | 15.5 s |
| Rasura | 112% | 78% | **95%** | 111% | 344 | 30 / 47 / 14 / 9% | 4.7 s | 12.7 s | 19.0 s |
| Vala de peste | 95% | 87% | **91%** | 126% | 310 | 24 / 58 / 9 / 9% | 5.6 s | 14.9 s | 22.3 s |
| Vidro | 87% | 104% | **96%** | 96% | 423 | 46 / 40 / 9 / 5% | 6.1 s | 16.3 s | 24.5 s |
| Cego | 90% | 81% | **85%** | 100% | 248 | 10 / 32 / 57 / 1% | 5.9 s | 15.7 s | 23.6 s |
| Vigília | 129% | 98% | **114%** | 98% | 261 | 29 / 23 / 48 / 0% | 4.1 s | 11.0 s | 16.5 s |
<!-- FIM TABELA -->

### Ultimate: com e sem
<!-- ULTIMATE -->
| Build | Ultimate | Ela soma, em cinco | Nos segundos dela | Num uso, em chefe |
|---|---|---|---|---|
| Fogueira | Vala comum | +19% | 1.6 vezes o normal | 23% da vida |
| Lâmina de gelo | Noite branca | +2% | 1.4 vezes o normal | 5% da vida |
| Fila gelada | Cabido | +3% | 1.1 vezes o normal | 8% da vida |
| Ossada | Ossário de pé | +20% | 1.7 vezes o normal | 25% da vida |
| Trovoada | Dia de ira | +32% | 2.7 vezes o normal | 25% da vida |
| Três trovões | Cabido | +3% | 1.2 vezes o normal | 10% da vida |
| Fogo-fátuo | Vala comum | +27% | 2.0 vezes o normal | 25% da vida |
| Vapor | Ofício de trevas | +21% | 2.4 vezes o normal | 25% da vida |
| Coveiro | Ossário de pé | +24% | 1.9 vezes o normal | 25% da vida |
| Ofício de trevas | Ofício de trevas | +27% | 2.8 vezes o normal | 25% da vida |
| Ceifeiro | Noite branca | +2% | 1.3 vezes o normal | 5% da vida |
| Matraca | Cabido | +5% | 1.3 vezes o normal | 15% da vida |
| Rasura | Dia de ira | +26% | 2.4 vezes o normal | 25% da vida |
| Vala de peste | Vala comum | +21% | 1.8 vezes o normal | 24% da vida |
| Vidro | Ossário de pé | +22% | 1.9 vezes o normal | 25% da vida |
| Cego | Cabido | +6% | 1.2 vezes o normal | 11% da vida |
| Vigília | Cabido | +4% | 1.2 vezes o normal | 12% da vida |
<!-- FIM ULTIMATE -->

### Entre classes
Cada classe nua, no nível 1, contra o Necromante. Mesma faixa.
<!-- CLASSES -->
| Classe | Num só | Em cinco |
|---|---|---|
| Necromante | 100% | 100% |
| Capitão sem Paga | 111% | 105% |
| Barqueira | 103% | 105% |
| Defumadora | 106% | 117% |
| Dizimeiro | 105% | 90% |
<!-- FIM CLASSES -->

### A procura do que quebra
<!-- QUEBRA -->
| Nível | O que se procurou | Pior achada | Contra o meio | Num chefe, com a guarda | Teto |
|---|---|---|---|---|---|
| 20 | Dano num só | Abade, Alcunha (Dita alto), Tirar o calor (Até ao fim), Toque de avançar (Carga), Vela posta (Vela que cai), Ultimate Vala comum (Vala que engole); Raspadeira de copista de podridao, Raspadeira do Noviço, À frente deles, Colheita larga, Mão que marca, Passo de claustro, Hora certa; Da geada 2, Do ofício 2 | 226% | 170% | 150% |
| 20 | Dano em cinco | Pira, Cinza nos olhos (Cinza acesa), Corrente do livro (Dois elos), Estalar ossos (Estouro seco), Sopro frio (Sopro longo), Ultimate Vala comum (Vala que anda); Báculo de raio, Varapau do Lopo, Brasa funda, Passo de claustro, Água parada, Colheita larga, Dois de uma vez; Do ofício 2, Do coveiro 2 | 195% | – | 150% |
| 20 | Aguentar | Pira, Tirar o calor (Tirar e dar), Alcunha (Dita alto), De cova a cova (Deixa a cova), Ceifa geral (Ceifa que paga), Ultimate Cabido (Cabido calado); Raspadeira de copista de frio, Alcunha dobrada, Olho de copista, Ferro preso, Ninguém cai sozinho, Joelheiras do Coveiro Velho, Dois de uma vez; Do ofício 4 | 161% | – | 150% |
| 30 | Dano num só | Abade, Alcunha (Dita alto), Toque de avançar (Carga), Tirar o calor (Até ao fim), Vela posta (Vela que cai), Ultimate Vala comum (Vala que devolve); Raspadeira de copista de podridao, Raspadeira do Noviço, Olho de copista, Ferro preso, À frente deles, Erguer andando, Passo de claustro; Da colheita 4 | 238% | 178% | 150% |
| 30 | Dano em cinco | Cova Rasa, Estalar ossos (Estouro largo), Cinza nos olhos (Cinza acesa), Alcunha (Alcunha da casa), Apagar (Guardar o lume), Ultimate Ossário de pé (Gigante que desaba); Vara de cinza de fogo, Brasa funda, Alcunha dobrada, Colheita larga, Mangas Manchadas, Ferro preso, Hora certa; Da colheita 4 | 211% | – | 150% |
| 30 | Aguentar | Mão Fria, De cova a cova (Leva os dele), Vala aberta (Vala funda), Ceifa geral (Ceifa de três), Tirar o calor (Tirar e dar), Ultimate Vala comum (Vala que engole); Raspadeira de copista, Olho de copista, Água parada, Ferro preso, Vala faminta, Dois de uma vez, Sandálias de Quem Não Voltou; Da geada 4 | 149% | – | 150% |
<!-- FIM QUEBRA -->

**A meta de 150% não foi atingida em dano:** a pior chega a 238% num só, 178% num chefe, e 211% em cinco. São misturas de três fontes fortes com Vulnerável quase sempre aceso. Antes das correções a pior chegava a 435%. O que segura hoje são os itens 2, 9, 10 e 12. Não se corta mais no papel: primeiro o piloto joga a pior combinação.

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
| **Cego** | Abade | Matraca de trevas | Cinza nos olhos, Costelas da terra, Mó de ossos, Calar | Cabido | Do cárcere 4 | 8 |
<!-- FIM BUILDS -->

## O que não faz
- Não mede: isso é o diário e o piloto.
- Não fala de tranqueira, sino nem alarme: `../defesas.md`.

## Com quem se liga
Com todos. Catálogos: [combate](dados/comum/jogo/combate.json), [builds](dados/necromante/builds.json).
