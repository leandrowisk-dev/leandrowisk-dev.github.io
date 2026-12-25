# Armas
**O que é.** O que ele tem na mão. O tipo da arma decide o golpe comum.
**Para que serve.** Como eu bato: trocar de arma muda o ritmo, a distância e em quem eu miro.

## Decidido
1. **O tipo muda o golpe;** a família, o nível e o elemento, não.
2. Arma de duas mãos: linha fixa de 12% por nível. De uma mão: 8% (a Matraca, 6% de lacaio), e a mão esquerda leva um objeto.
3. **Mão esquerda** tem uma linha fixa e até 2 extras. Sem atributo e sem poder.
4. **Arma de elemento:** uma em cada três. O golpe comum passa a ser daquele elemento; as habilidades, não. Chama-se *de brasa* (fogo), *de geada* (frio), *de trovoada* (raio), *de cova* (podridão).
5. **Caminho da Mão Fria:** cada tipo tem o seu jeito de lançar o frio. Com arma de outro elemento, lança esse elemento.
6. **Pega é o grupo de animação.** São seis no jogo todo. A classe que usa uma pega já feita muda a postura, o ritmo, o alcance e o efeito, e ganha um golpe só dela.
7. **Cada classe tem um golpe-assinatura.** O do Necromante é o do Tenebrário: apagar as sete velas.
8. As primeiras armas novas usam a pega que já existe (comprida numa mão): Pá, Tenebrário, Gadanha. As curtas vêm depois.
9. **A matraca, e não a campainha:** essa ele toca uma vez por chamado, nunca duas. Para bater em compasso, serve a madeira.
10. **Báculo de luz fria:** com arma curta, nos gestos de cajado o báculo surge na mão dele em 0,1 s, de baixo para cima, e a curta some. No fim, ou se ele cancela, troca de volta em 0,15 s.
11. **Gadanha:** o corpo alcança 1,7 m, e o rastro da lâmina leva o golpe a 2,6 m. Se não se ler na tela, baixa-se o número.
12. O que vai na mão esquerda pende da anca. A **Candeia** arde na luz fria do livro, nunca em chama amarela.

13. **Decisão do usuário (2026-12-25), vale mais que o resto desta página:** a **Matraca sai do jogo**, com a família, o único e o nome da build; e a **Gadanha passa a chamar-se Foice**, com lâmina bem curva. A ideia de mandar os lacaios baterem fica para a arma que a substituir: Chicote de ossos (preferida), Mangual de caveira ou Crânio falante. As tabelas e os dados mudam quando ela estiver escolhida.

### Do Necromante
<!-- TIPOS -->
| Tipo | Golpe | Na mão | Alcance, alvos, ciclo | Produz | Aproveita | Com Mão Fria | Pega | Leva |
|---|---|---|---|---|---|---|---|---|
| **Cajado** | Arco de até 5 pessoas; o 3º golpe é mais largo e empurra | O de hoje: serve para tudo, mantém gente à frente | 2 m, 5, 0,48 s | – | Vulnerável | Lâmina de 6 m que atravessa 3 | Comprida numa mão | 1 |
| **Pá** | Pancada numa pessoa, 40% nas 2 ao lado. A segunda na mesma pessoa dá Atordoamento. A cada 6 acertos, desenterra um corpo | Lento e certeiro: escolher um, derrubá-lo, e a pá traz o corpo | 1,8 m, 3, 0,85 s | Atordoamento, Corpo no chão | Congelamento, Fraqueza | Uma fenda de gelo de 5 m, em linha, que para no primeiro | Comprida numa mão | 1 |
| **Tenebrário** | Fagulhas em leque curto, sempre de fogo se a arma não tem outro elemento. Cada golpe que acerta acende uma das 7 velas; com as 7, o golpe seguinte apaga-as: 2,2 vezes a 3 m | Contar até sete e escolher onde soltar | 3,5 m, 4, 0,55 s | Queimadura | Veneno | As sete velas apagam-se num sopro gelado em frente, de 6 m | Comprida numa mão | 2 |
| **Gadanha** | Giro quase todo em volta. Quem está na ponta, além de 2 m, leva 50% mais e fica com Sangramento; quem está colado leva 30% menos | Manter a distância da ponta e deixar que o cerquem | 2,6 m, 8, 0,95 s | Sangramento | Lentidão | Meia-lua de gelo que abre até 4 m | Comprida numa mão | 4 |
| **Matraca** | Um estalo de madeira que chega a 5 m. Quem o ouve leva já um golpe do lacaio mais perto, com metade da força. O 5º estalo dá Medo | Bater pouco e mandar muito: a mão dele são os lacaios | 5 m, 3, 0,6 s | Medo | Lacaio de pé | Anel de geada de 3 m | Curta | 5 |
| **Raspadeira** | Quatro cortes rápidos numa pessoa só; o 4º deixa-a Vulnerável. +10% de chance de crítico | Colar em alguém importante e não largar | 1,4 m, 1, 0,3 s | Vulnerável | Sangramento | Três riscos curtos de 4 m | Curta | 6 |
<!-- FIM TIPOS -->

<!-- MAOS -->
| Mão esquerda | Efeito | Na mão | Leva |
|---|---|---|---|
| **Rolo dos mortos** | A habilidade do 1º espaço guarda duas cargas | Gastar as duas seguidas, ou guardar uma para o aperto | 6 |
| **Candeia** | Corpo a até 6 m dele não se desfaz, e quem se ergue ali tem 20% mais vida | Lutar perto dos corpos, com calma | 6 |
| **Relicário** | Quando o calor passa de 30% para baixo, devolve 25%, uma vez a cada 60 s | Um erro perdoado por minuto | 6 |
<!-- FIM MAOS -->

### As seis pegas
Cada uma: três golpes encadeados e um forte. Passar um golpe de um corpo para outro é trabalho de ajuste, não cópia.
<!-- PEGAS -->
| Pega | Base | Quem usa |
|---|---|---|
| **Comprida numa mão** | existe (cajado, mão direita) | Necromante: Cajado, Pá, Tenebrário, Gadanha; Capitão sem Paga: Chuço; Barqueira: Fisga; Defumadora: Gancho de roupa; Dizimeiro: Vara do cabido |
| **Comprida em duas mãos** | nova | Capitão sem Paga: Acha; Barqueira: Vara de barca |
| **Curta** | nova | Necromante: Matraca, Raspadeira; Capitão sem Paga: Maça; Barqueira: Rede de mão, Faca de escama; Defumadora: Tocha; Dizimeiro: Medidas de grão |
| **Curta com escudo** | nova | Capitão sem Paga: Espada e escudo |
| **Arco e besta** | nova | Capitão sem Paga: Besta; Dizimeiro: Besta do cabido |
| **Livro ou foco** | nova | Defumadora: Braseiro de corrente, Molho de zimbro; Dizimeiro: Rol do dízimo |
<!-- FIM PEGAS -->

## O que não faz
- Arma não aumenta vida nem defesa.
- Nenhuma arma é exigida por habilidade: só alguns poderes pedem um tipo.

## Com quem se liga
Com [elementos](elementos.md) pelo que o golpe põe; com [equipamentos](equipamentos.md) pela raridade e pelos poderes; com a [árvore](arvore.md) pelo Caminho.
Catálogo: [armas do Necromante](dados/necromante/armas.json), [pegas](dados/comum/pegas.json).
