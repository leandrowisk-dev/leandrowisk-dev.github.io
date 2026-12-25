# Pedidos de concept art: Necromante
**Regra do usuário:** ele vê o desenho e aprova antes de qualquer modelo. Aqui está só o que a peça tem de fazer e de mostrar. A forma é do Estúdio de Personagens.

**Vale para todas**
- Prova na câmera do jogo: 42° de cima, a 14 m, 32° de campo. A 14 m, só se lê a silhueta, uma cor e uma luz.
- Desenhar as duas ideias lado a lado, na mão dele, no nível de Ferro. Depois os seis níveis da que for escolhida.
- Seis níveis: **Couro, Ferro, Aço, Gravado, Encantado, do Abismo.** De Couro a Aço muda a forma e o material; do Gravado em diante entra a luz. Luz verde-água no Encantado, violeta no do Abismo.
- Sem sangue nem carne. Nada de chama amarela nele.
- Ordem: 1 Varinha, 2 Grimório, 3 Rolo dos mortos, 4 Candeia, 5 Relicário.

## 1. Varinha
**O que é:** uma varinha de osso, do comprimento do antebraço.
**O jogador:** fica longe e atira sem parar numa pessoa. O 4º tiro é mais forte, atravessa três e abre a guarda.
**Tem de se ler:** que é magia, e não faca nem pau. Uma ponta que brilha a cada tiro, e um rasto fino da ponta até ao inimigo. Deve sair uns 45 cm da mão, mais grossa do que seria de verdade.
- **Ideia A, osso torcido:** dois ossos finos enrolados um no outro, com a ponta aberta como bico de pena. O tiro sai do vão.
- **Ideia B, dedo que aponta:** haste reta e escura com uma mão pequena de osso na ponta, de dedo esticado. Aponta para quem vai cair.

| Nível | Muda |
|---|---|
| Couro | Osso nu, punho de tira de couro |
| Ferro | Anel de ferro na base da ponta |
| Aço | Ponta mais comprida, punho em aço com guarda pequena |
| Gravado | Letras fundas na haste, luz fraca dentro delas |
| Encantado | A ponta abre-se e uma lasca flutua no meio, verde-água |
| do Abismo | Haste negra e rachada, três lascas a girar na ponta, violeta |

**Variante, depois de aprovada:** Varinha de três pontas. A mesma haste, que abre em garfo de três. Tem de se distinguir de cima.

**Ações novas, duas**
| Ação | Movimento | Efeito | Pode cancelar | Dura | Repete |
|---|---|---|---|---|---|
| `wand_1` | Pulso para fora, braço meio esticado | 0,12 s | 0,35 s | 0,70 s | 0,35 s |
| `wand_2` | Pulso de volta. Para o 4º tiro o jogo segura-a mais 0,1 s e aumenta o efeito | 0,12 s | 0,35 s | 0,75 s | 0,35 s |

Emendam sem parar: `wand_2` começa na pose da `wand_1` aos 0,35 s, e ao contrário. Sai da ponta. Mão esquerda livre, com o objeto a pender da anca.

## 2. Grimório
**O que é:** o livro dos nomes, aberto na mão.
**O jogador:** bate pouco. Aponta para alguém, a página acende, e o lacaio mais perto bate já nessa pessoa. A 5ª página espanta. Todas as magias e lacaios ficam mais fortes.
**Tem de se ler:** um livro aberto, visto de cima: duas páginas claras, a luz nelas, e a mão que aponta. É a única arma que é um retângulo claro e não uma linha.
- **Ideia A, preferida: o livro que ele já traz à cintura, aberto na mão.** O que cai no jogo são encadernações novas do mesmo livro: capa, cantos, fecho e luz. É dele e só dele, e a história já o tem. Usa o segundo corpo, sem o livro à cintura (uns 870 triângulos a menos, mesmo esqueleto), que o jogo troca ao equipar.
- **Ideia B: um livro diferente e maior.** Um livro de coro, largo como o peito, apoiado no antebraço esquerdo e preso ao ombro por uma corrente. O pequeno continua à cintura. Lê-se melhor de longe, mas são dois livros nele, e pesa mais nas poses.

| Nível | Muda |
|---|---|
| Couro | Capa mole, gasta, atada com fio; páginas sem luz |
| Ferro | Cantos e fecho de ferro |
| Aço | Capa dura com placa de aço e lombada saliente |
| Gravado | Capa lavrada, letras acesas fracas nas margens |
| Encantado | Linhas de luz verde-água que sobem da página |
| do Abismo | Capa negra com fecho de dentes, páginas escuras e letras violeta, folhas soltas que não caem |

**Variante:** Grimório dos gritos. O mesmo livro e capa preta, com o fecho em forma de boca aberta.

**O que vai em cada mão:** livro aberto na esquerda; **direita vazia, para o gesto.** Conta como arma de duas mãos. Porquê: a direita a apontar e a varrer é o que diz ao jogador "eu mando, eles batem", e com um objeto nela o gesto perdia-se de cima. Em troca, não leva Rolo, Candeia nem Relicário: quem quer isso usa a Varinha.

**Ações novas, três, e só três**
| Ação | Para | Movimento | Efeito | Pode cancelar | Dura |
|---|---|---|---|---|---|
| `book_page` | **Golpe fraco**, o comum | A direita passa por cima da página e aponta em frente. Curto, quase sem o corpo | 0,35 s | 0,60 s, e repete aí | 0,90 s |
| `book_command` | **Reforço de lacaios:** a 5ª página, Toque de avançar, Mandador, Ceifa, Cortejo | O braço direito abre para o lado e varre para a frente, à altura do ombro. O livro sobe um palmo | 0,35 s | 0,60 s | 1,10 s |
| `book_cast` | **Toda a magia:** Sopro, Vala, Estalar, Mortalha, colher e o resto | A direita sobe da página, para em cima 0,1 s e empurra para baixo ou em frente | 0,45 s | 0,70 s | 1,10 s |

- **Série do golpe:** quatro `book_page` e uma `book_command`: 3,0 s ao todo. No Grimório dos gritos, três e uma, com 0,70 s entre golpes: 2,8 s.
- **De onde sai:** `book_page`, da ponta dos dedos; `book_command`, de um meio círculo no chão à frente dele; `book_cast`, da página.
- `book_page` tem de repetir sem saltar aos 0,60 s, com mistura de 0,10 s. As outras duas entram de qualquer ponto dela.
- Parado, andar e correr: as `*_light`, com o braço esquerdo a segurar o livro. A `cast` nunca, porque leva a mão à runa da cintura.
- **A provar com o livro na mão:** `dash`, `hit`, `death` e as Ultimates. Se alguma não aguentar, o livro fecha-se e some nesses segundos; não se pede ação nova.

## 3. Rolo dos mortos
**O que é:** um rolo de pergaminho com a lista dos mortos, preso à anca.
**O jogador:** guarda duas cargas da primeira habilidade: gasta as duas seguidas ou poupa uma.
**Tem de se ler:** duas marcas de luz, uma por carga. Acesas, há; apagadas, gastou. Uma ponta do rolo solta, que balança.
- **Ideia A, rolo duplo:** dois cilindros lado a lado, com a folha esticada entre eles. Cada um acende por uma carga.
- **Ideia B, rolo ao peito:** tubo de osso a tiracolo, com dois selos pendurados que acendem.

| Couro | Ferro | Aço | Gravado | Encantado | do Abismo |
|---|---|---|---|---|---|
| Pontas de madeira, tira de couro | Pontas de ferro | Tubo de aço com tampa | Letras no tubo | Folha com linhas acesas | Folha negra, letras violeta que se movem |

## 4. Candeia
**O que é:** uma lanterna pequena de luz fria, pendurada na anca.
**O jogador:** luta perto dos corpos: a até 6 m dele não se desfazem, e quem se ergue ali volta mais forte.
**Tem de se ler:** uma luz fria que o segue e um círculo ténue no chão até aos 6 m. É a peça que mais ilumina o corpo dele.
- **Ideia A, gaiola de osso:** costelas pequenas fechadas à volta de uma chama verde-água.
- **Ideia B, lanterna de cemitério:** ferro e vidro fosco, telhado em bico, a luz a sair só para baixo.

| Couro | Ferro | Aço | Gravado | Encantado | do Abismo |
|---|---|---|---|---|---|
| Osso atado com couro | Armação de ferro | Aço, com argola larga | Desenho vazado, que risca o chão de luz | Chama maior, com faíscas que sobem | Chama violeta, que arde para baixo |

## 5. Relicário
**O que é:** uma caixa pequena de osso com uma relíquia dentro, presa à anca por corrente.
**O jogador:** quando está quase a cair, ela abre-se e devolve um quarto do calor, uma vez por minuto.
**Tem de se ler:** fechada, pronta, com uma risca de luz na tampa; aberta, um clarão que se vê a tela toda; apagada, gasta. Três estados, sem ler texto.
- **Ideia A, casinha:** caixa em forma de capela, com telhado e duas portas que se abrem.
- **Ideia B, punho fechado:** uma mão de osso fechada numa argola. Quando dispara, os dedos abrem-se.

| Couro | Ferro | Aço | Gravado | Encantado | do Abismo |
|---|---|---|---|---|---|
| Osso e couro cosido | Cantoneiras de ferro | Caixa de aço polido | Figuras gravadas nas portas | Luz verde-água nas frestas | Portas negras, luz violeta, correntes que flutuam |

**Peça única desta:** Relicário do Dedo, a mesma forma com um dedo comprido no lugar da relíquia.

## Já decidido, só para lembrar
- **Foice:** forma B, a Foice de guerra, aprovada. Em modelo.
- **Foice de corrente:** a mesma Foice, mais pequena, com corrente enrolada no cabo. O pedido escreve-se quando chegar a leva 7.
