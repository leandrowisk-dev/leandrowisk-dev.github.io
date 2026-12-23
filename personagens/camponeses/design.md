# Camponeses de Vilar do Ermo — Design do grupo

Dez pessoas comuns que defendem a vila do necromante com a ferramenta de trabalho. Este arquivo separa as dez silhuetas e
define o que se reaproveita. O design completo de cada um está na pasta dele; **os dez estão desenhados**. Medidas em mm, salvo
indicação. Esquerda e direita são as da pessoa. Números de tela são **calculados**; o render confirma.

## 1. Regras do grupo
- **O que diz "camponês":** ferramenta de madeira e ferro, pano grosso com remendo, cabeça coberta para o trabalho, manga
  arregaçada. Nenhuma peça de guerra.
- **O que o necromante e o lacaio têm e eles não:** verde-água, violeta-escuro, luz própria, osso, junco, mozeta, corda na
  cintura, linho em tira. Aqui a cor é lã crua, pão, barro, palha e couro.
- **Contra o chão escuro** (luminância 0,03 a 0,05): a peça maior vista de cima tem 0,10 ou mais; todo mundo tem um ponto
  acima de 0,25 entre a cabeça e os ombros.
- **Quatro materiais ou mais** por pessoa, que se separem sem a cor: linho fosco, lã felpuda, couro com lustro, madeira, ferro
  que reflete, e mais um só dela (velo, palha, farinha, cana).
- **Pano:** 3 a 5 de espessura visível na barra, beirada virada com pesponto, prega que nasce de um aperto (cinto, nó, amarra)
  e fundo da prega mais escuro **na cor**. Limpo: poeira só na barra e no calçado.
- **Remendo:** no máximo 2 por pessoa, sempre onde o ofício gasta, de outro pano, com ponto à vista.
- **Pose:** ferramenta entre o corpo e o perigo, abaixo dos ombros. Joelhos até 20°: é defesa de porta, não guarda de luta.

## 2. Os dez

### Silhueta e corpo
Valores de `humano` na ordem **gênero / idade / músculo / peso / altura / proporção**. `altura_m` acerta a medida final; o campo
"altura" só muda o comprimento dos membros. Raça para todos: caucasiano 0,85, africano 0,10, asiático 0,05.

| # | Quem | Alt. | Idade | MakeHuman | De cima | De frente |
|---|---|---|---|---|---|---|
| H1 | Martim, "o Vara" | 1,84 | 40 | 1 / 0,615 / 0,45 / 0,18 / 0,85 / 0,40 | **disco de palha amarelo, Ø 460**, com um garfo comprido saindo | poste torto com chapéu largo; ombros caídos |
| H2 | Estêvão, "o Cepo" | 1,74 | 30 | 1 / 0,538 / 0,88 / 0,72 / 0,35 / 0,30 | **bloco creme de velo com cabeça escura no meio** | quadrado sobre duas pernas abertas |
| H3 | Afonso, "o Pedrisco" | 1,58 | 25 | 1 / 0,50 / 0,60 / 0,22 / 0,20 / 0,50 | **gota de burel**: capuz recuado, com o **rosto à luz**, e capa | sino pequeno inclinado à frente, bolsa saltando do lado, pernas listradas |
| H4 | Domingos, "o Cravo" | 1,68 | 50 | 1 / 0,692 / 0,78 / 0,88 / 0,30 / 0,20 | camisa clara, **bola escura da touca e barriga de couro à frente** | barril com avental até a canela, braços grossos nus |
| H5 | Pero, "o Moinha" | 1,60 | 65 | 1 / 0,808 / 0,30 / 0,20 / 0,30 / 0,30 | **costas claras compridas e a touca lá na frente** (corcunda) | gancho: cabeça na altura do peito dos outros |
| M1 | Constança, "a Restolha" | 1,63 | 30 | 0 / 0,538 / 0,66 / 0,48 / 0,45 / 0,50 | **disquinho de palha Ø 320 e dois volumes ruivos nos quadris** | ampulheta curta: saia presa em cima, saia clara embaixo |
| M2 | Maria, "a Fornada" | 1,76 | 45 | 0 / 0,654 / 0,80 / 0,72 / 0,80 / 0,35 | **a mancha mais clara**, ombros largos, pá redonda à frente | parede branca: avental de ombro a joelho |
| M3 | Sancha, "a Garça" | 1,75 | 25 | 0 / 0,50 / 0,50 / 0,18 / 0,78 / 0,62 | **estreita, cabeça nua cor de cobre**, arco em diagonal; de costas, a risca da trança | traço vertical, peso numa perna, vão entre as pernas |
| M4 | Catarina, "a Rã" | 1,50 | 35 | 0 / 0,577 / 0,80 / 0,66 / 0,12 / 0,25 | **X mostarda nas costas largas**, cabeça pequena com nó no alto | quase tão larga quanto alta; barra da saia escura |
| M5 | Guiomar, "a Tranca" | 1,60 | 55 | 0 / 0,731 / 0,42 / 0,85 / 0,30 / 0,30 | **sino escuro até o chão, véu claro atrás e roda de madeira ao lado** | pera fechada, sem pernas à vista, tampa colada ao corpo |

Ajustes finos: H4 `stomach/stomach-pregnant-incr` 0,35; H5 e H1 `cheek/*-cheek-volume-decr` 0,5; M2, M4 e M5 `hip/hip-scale-horiz-incr`
0,2 a 0,4. Nas mulheres, `cupsize` entre 0,40 e 0,60, sempre sob pano grosso e decote fechado. Curvatura é de pose, não de malha.

### Roupa, arma e objeto
| # | 3 cores dominantes | Roupa | Arma (cm) | Objeto pessoal |
|---|---|---|---|---|
| H1 | palha #CBA75C, barro #8F6B47, burel #625B51 | camisa; túnica curta que sobra na cintura, presa por cinto fino; calça; chapéu de aba 14 | **forcado de madeira**, um galho só: 170; 3 dentes de 32, abertura 26, haste Ø 3,4 | fita de cabelo bege-rosada #C79A83 no pulso esquerdo |
| H2 | velo #D2C2A0, ruivo #8F4A30, castanho #5E4936 | camisa; túnica ruiva de manga enrolada; colete de pele; calça; bota curta; cabeça nua, barba | **machado de lenha**: 84; cabeça 20,5 × 11,8; ~1,8 kg | cunha de madeira do pai, no cinto |
| H3 | burel claro #8B7B65, couro #7A5334, terra #5A5044 | camisa; capa com capuz até a panturrilha, comprida demais; calça enfaixada | **funda** de lã trançada: 69 da mão à pedra, malhete de 12 × 7; **faca** 21, sempre na bainha | chocalho 6 × 5 entupido de lã; bolsa de pedras 24 × 20 |
| H4 | couro #7B4A2A, linho #C0B394, fuligem #4A3B30 | camisa de manga enrolada no ombro; avental de couro de peito, até a canela; touca justa escura | **martelo** 32, cabeça 11 × 3,5; **tenaz** 48, boca 6 | ferradura de burrinha 8 × 7 no peito do avental |
| H5 | linho gasto #B8A987, calça #7C6A50, touca #CFC4A9 | camisa larga por fora, até meia coxa; calça com 2 remendos; touca atada sob o queixo | **mangual**: cabo 150 × Ø 3,2; pírtigo 72 × Ø 4,8; elo de couro 9 | raminho de alecrim seco no peito, 9 |
| M1 | ruivo #8F4A30, aveia #A39071, palha #CBA75C | camisa; saia-vestido ruiva apanhada no cinto; saia de baixo; lenço; chapéu pequeno atado | **foice de mão**: 43; lâmina 3,2 de largura, dente fino | três dedais de cana na mão esquerda |
| M2 | farinha #DCD0B4, côdea #A8703F, linho #C0B394 | vestido cor de côdea, manga enrolada; avental claro de peito; lenço atado na nuca com pontas | **pá de forno** toda de madeira: 205; paleta redonda Ø 31 × 1,8; cabo Ø 3,4 | carimbo de pão Ø 7 num cordão |
| M3 | musgo amarelado #7A7340, couro #5F4632, trança #A8743A | camisa; túnica até o joelho, aberta dos lados; calça justa; cabeça nua | **arco curto** 125, na mão **esquerda**; flechas 65, 6 de ponta romba; aljava 46 no quadril direito | pena de garça #9A9C9E no cordão da trança |
| M4 | mostarda #B5873C, aveia escura #8A7256, barra molhada #453930 | vestido; manto curto cruzado no peito e atado atrás; lenço com nó em cima; pés em sapato largo | **batedor de roupa**: 60; pá 33 × 13 × 3; cabo 27 × Ø 3,4 | cordel de sete nós no cinto, 38 |
| M5 | tabaco #6C5445, véu #A89C88, madeira #9C6B3F | vestido até o chão, manga enrolada sobre camisa clara; véu preso para trás; cinto | **cutelo** 34, lâmina 20 × 9; **tampa de barril** Ø 48 × 2,5, 2 travessas | argola com 9 chaves de ferro |

**Cores reservadas:** ruivo só para os irmãos Gil; mostarda só para a Catarina; o mais claro de todos só para a Maria; tabaco
escuro só para a Guiomar; musgo só para a Sancha.

### A cabeça de cada um (é o que a câmera de 52° vê primeiro)
| Forma | Quem |
|---|---|
| Disco | H1 (Ø 460, chato) e M1 (Ø 320, com pano na nuca) |
| Cabelo à mostra | H2 (curto, com barba) e M3 (trança de 550) |
| Capuz | H3 |
| Touca | H4 (escura, justa) e H5 (clara, com fitas no queixo) |
| Lenço | M2 (nó na nuca, duas pontas) e M4 (nó no alto da testa) |
| Véu | M5 |

### Pares que podem confundir a 64 px
Uma pessoa de 1,65 m com 64 px dá ~17 mm por pixel.
| Par | O que separa |
|---|---|
| H1 × lacaio (disco claro e redondo) | palha amarela × junco cinza; disco de 27 px **na cabeça**, com túnica embaixo × 39 px nos ombros, com crânio e risco aceso |
| H2 × lacaio (massa clara nos ombros) | bloco reto com **cabeça escura** × disco com cabeça clara; braços à mostra |
| H1 × M1 (palha) | 27 × 19 px; ele estreito embaixo, ela com 32 px de quadril ruivo |
| H5 × M2 (claros) | ele curvado, pernas à vista, o mais baixo parado; ela a maior, com paleta redonda |
| M4 × M5 (baixas e largas) | X mostarda e pés à vista × sino escuro com roda de madeira |
| H3 × venancio (capuz) | rosto à luz, burel quente, duas pernas claras, 1,50 m na pose; sem saia preta nem cajado |
| H3 × H5 (inclinados, de pé fino) | H3 inclina 18°, valor 0,21, capuz e bolsa; H5 inclina 46°, camisa clara (0,40) e touca |
| H3 × M4 (burel #8B7B65 e aveia #8A7256, quase a mesma cor) | gota sem acento, bolsa e pernas finas × X mostarda, larga, barra escura |
| M3 × H1 (altos e estreitos) | cabeça nua de 10 px × disco de 27; arco claro em diagonal × forcado |
| M3 × M1 (cabelo e pano avermelhados) | cobre claro só na cabeça × saia ruiva larga e disquinho de palha |

**Teste do grupo:** os dez lado a lado, câmera a 52°, chão #2A2D38, reduzidos a 64 px e em cinza. Cada um tem de ser apontado
pelo nome por quem leu esta tabela.

### Conferência dos dez
Feita sobre os designs, não sobre renders. **Nenhuma silhueta, nenhum golpe e nenhuma morte repetem.**

| # | Forma e valor da peça maior | Barra (z) | Golpe | Como termina a `death` |
|---|---|---|---|---|
| H1 | poste com disco, médio | 770 | estocada baixa e levanta | lado esquerdo, **encolhido** em vírgula |
| H2 | bloco, muito claro | 640 | de cima para baixo | lado direito, **esticado** |
| H3 | gota inclinada, 0,21 | capa, 300 | uma volta da funda | de frente, **em corrida**, joelho para fora, sob a capa |
| H4 | barril, escuro na frente e claro em cima | avental, 250 | tenaz prende, martelo bate duas vezes | de costas, **estreito**, sob o avental |
| H5 | gancho, claro | 610 | mangual, e recua | sentado que **escorrega** para a esquerda, sobre o braço |
| M1 | ampulheta curta, ruiva | 230 | agarra e puxa | **de lado para a frente**, saia em volta |
| M2 | parede, a mais clara | 170 | estocada e varrida baixa | de frente, **reta**, pá ao lado |
| M3 | traço, 0,17 | 500 | flecha | de costas, **torcida**, braço além da cabeça |
| M4 | quadrado baixo, X claro | 150 | varrida baixa e tapa | de costas, **em estrela** |
| M5 | sino, escuro | 12 | empurra com a tampa e corta | de frente, **sobre a tampa** |

- **Mais próximos na morte:** M2, M5 e H3 caem de frente. O que separa é o que está por baixo ou por cima: nada, a roda de madeira, a capa em leque. H4, M4 e M3 ficam de costas:
  estreito, aberta, torcida. H1 e H5 vão para a esquerda: um fechado, o outro comprido sobre o braço.
- **Cores repetidas de propósito:** couro #6A4429 e madeira #A98457, em peças pequenas; barro #8F6B47 em H1 e H5, pai e filho; ruivo nos dois Gil. Nenhuma cor dominante repete fora destes pares; a
  mais próxima é H3 com M4, na tabela acima.
- **Velocidade no jogo:** a M5 tem a sua, **0,7 e 1,9 m/s** (andar e correr), aprovada pelo Diretor. As dos dois de longe, calculadas pelo passo: H3, 1,2 e 3,0; M3, 1,4 e 3,3.
- **Projéteis avulsos:** `pedra.glb` (H3, sai no quadro 20) e `flecha.glb` (M3, sai no 22). Ponto e direção no `design.json` de cada um, em `projetil`.

## 3. Peças comuns
Ficam em `personagens/camponeses/comum/`, feitas uma vez para o corpo de homem e uma para o de mulher, e **reajustadas** ao corpo de
cada um. Cada peça tem parâmetros; o que muda é o corte, não só a cor.

| Peça | Construção | Parâmetros | Quem usa e como a torna sua |
|---|---|---|---|
| **Camisa de linho** | justa, 3 da pele, folga de 15 a 40 onde aparece; espessura 1,5; gola de cordão | comprimento, folga, manga (punho, rolo no cotovelo, rolo no ombro) | todos. H4 rolo no ombro; H5 larga por fora, é a roupa principal; H2, M1, M2, M5 aparece só no rolo e na gola |
| **Túnica** | tronco justo, 5 a 8 da camisa; saia de 8 a 12 pregas a partir do cinto; espessura 3 | barra, largura da saia, corte lateral, manga | H1 curta e sobrando 60 na cintura; H2 grossa, meia coxa, sob o colete; M3 lisa, até o joelho, aberta dos lados |
| **Vestido** | a túnica com saia longa, roda de 1,9 a 2,6 m | barra, roda, manga, modo de prender | M1 apanhado no cinto; M2 reto sob o avental; M4 barra escura e pesada; M5 até o chão, sem prender |
| **Calça de lã** | justa, 3,5 da pele, com sobra no joelho e no tornozelo; espessura 2,5 | sobra, remendo, enfaixada ou não | H1 curta demais; H2 metida na bota; H3 enfaixada; H5 larga, 2 remendos; M3 justa |
| **Saia de baixo** | solta, 10 a 12 pregas, roda de 1,8 m | barra, cor | M1 à vista; M2 e M4 só um dedo de barra |
| **Avental** | pano plano pendurado, folga de 8 a 15, 3 pregas de peso | peito ou cintura, comprimento, material | H4 couro de 3 com chamuscado; M2 linho de 2 com farinha. **Mais ninguém**, para não virar uniforme |
| **Sapato de couro** | virado, sola de 5, corpo de 2,5, bico redondo | altura do cano, amarra, meia sola | H2 cano 120 com meia sola; M1 baixo com tira; M4 largo; M5 escondido; H5 gasto atrás |
| **Lenço** | quadrado de 750 dobrado, espessura 2, dobra na testa | nó, queda, pontas | M1 sob o chapéu, cai na nuca; M2 nó na nuca; M4 nó em cima. A touca (H4, H5) e o véu (M5) saem da mesma base, com outra borda |
| **Cinto** | faixa de couro de 3,5, aperta o pano 6 a 10 com franzido em cima e embaixo | largura 18 a 38, fivela ou nó, o que pende | H2 38 com fivela de argola; M1 24 com nó; H1 18 e furo novo; M5 30 com a argola das chaves; M4 faixa de pano, onde vai o cordel de nós |
| **Chapéu de palha** | trança de 12 costurada em espiral; espessura 4 | aba, copa, amarra | H1 aba 140, sem amarra, uma mordida na borda; M1 aba 75, atado |

**Só de uma pessoa, não reaproveitar:** colete de velo (H2), capa com capuz (H3), manto cruzado (M4), dedais (M1), aljava (M3).

**Para não ser o mesmo boneco:** o corpo muda primeiro (tabela da seção 2); depois a cabeça; depois a **altura da barra** (meia
coxa H2 e H5, joelho M3, canela M1 e H4, chão M5); depois a cor. Trocar só a cor não conta. Rosto e mãos vêm da mesma malha
reduzida, com alvos, tom de pele e cabelo próprios; dois bigodes ou barbas iguais, nunca.

## 4. Técnica comum
- Esqueleto Mixamo de 52 ossos, com os `sec_*` que a roupa e a arma pedirem: até 6 nos homens, até 12 no H3 e nas mulheres. A arma fica em `sec_arma`, filho de
  `RightHand`, em todos. Na M3 esse osso leva a **flecha**; o arco fica em `sec_arco`, na mão esquerda, como a tampa da M5 em `sec_tampa`.
- O que some da mão (pedra, flecha) some por **escala 0,001** no osso, em degrau. O exportador não pode descartar chave de escala, nem quando é constante.
- Cheia até 18 000 triângulos e atlas 2048; leve até 5 000 e atlas 512. Uma malha e um material opacos na versão final.
- Encaixes iguais nos dez (cabeça, peito, braços, pernas, pés, arma), com os mesmos cortes de pele; ver o `design.json` da dupla.
- Metal: metálico 0,9 ou mais, corpo martelado com relevo, fio claro. Só lê como metal com ambiente de claros e escuros.
- Sete ações para todos: `idle-loop`, `walk-loop`, `run-loop`, `attack`, `hit`, `death`, `alert`.

## 5. Ordem das duplas
Foi esta, por pares que dividem peças novas: **H2 + M1**, **M2 + H4** (avental, rolo de manga), **H1 + H5** (pai e filho; forcado, mangual, palha),
**M4 + M5** (saias longas, lenço e véu), **H3 + M3** (capa, calça justa, objetos de couro).

## 6. Incertezas
- Traje popular do séc. XIV na serra é pouco documentado nas fontes que consegui ler (`estevao-gil/referencias.md` e
  `constanca-gil/referencias.md`). As formas são plausíveis, não comprovadas.
- O nó no alto do lenço da Catarina, o manto em X nas costas dela (licença aprovada) e a fivela do Estêvão são decisão minha: o roteiro
  não os define.
- As armas foram pesquisadas uma a uma, quase sempre só por resumos de busca, sem abrir páginas nem ver imagens. O que tem fonte e o
  que é decisão está no `referencias.md` de cada um.
