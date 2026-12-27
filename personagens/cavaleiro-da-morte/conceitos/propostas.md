# Cavaleiro da Morte: três propostas

Guia para desenhar as três em 3D e iluminar uma prancha. O usuário escolhe uma; só depois vem o design final. Fontes em `referencias.md`.

**Recomendo a 1, O Cavaleiro sem Cavalo.** O motivo está no fim.

---

## O que vale para as três

### Corpo
Mem, 46 anos, 1,86 m, cerca de 7,4 cabeças. Ombros largos, pescoço grosso, pernas de quem anda. Pesado pela armadura, não pela barriga. Nenhuma pele à vista.

Medidas em milímetros, a partir do chão, com sola de 25. `x` = lado, `y` = frente (+) e costas (−), `z` = altura.

| Topo da cabeça | Olhos | Base do pescoço | Ombro (junta) | Cintura | Quadril (junta) | Joelho |
|---|---|---|---|---|---|---|
| 1885 | 1770 | 1640 | 1540, x ± 200 | 1130 | 990 | 530 |

Largura do corpo nos ombros, sem armadura: 520.

### Regra de tamanho
- Na câmera do jogo, 1 pixel vale cerca de 11 mm. Na prova de 64 px, vale cerca de 27.
- **O que tem de ser lido mede 80 mm ou mais.** Abaixo disso é acabamento e só entra na cabeça, nos ombros e no peito.
- Uma quina gasta de 8 mm desaparece a 64 px. Quem separa as chapas de longe é o **chanfro largo** (25 a 35 mm) nas bordas grandes, que apanha a luz como um plano inteiro.
- A fenda do elmo não se vê de costas. **Por isso cada proposta tem um ponto de brasa nas costas ou no ombro.**

### Cores
| Nome | Hex | Uso | Acabamento |
|---|---|---|---|
| ferro | `#2E3136` | chapas principais, a maior área | metal 0,55; rugosidade 0,42 |
| ferro de outro homem | `#474B51` | chapas sobrepostas e remendos | metal 0,60; rugosidade 0,48 |
| quina gasta | `#9A9EA1` | beiradas, faixa de 6 a 10 mm | metal 0,80; rugosidade 0,32 |
| vão | `#121316` | avesso e fundo dos vãos | fosco, 0,95 |
| malha | `#3A3C40` | axila, virilha, dobra do braço | textura; rugosidade 0,55 |
| couro | `#33261D` | correias, cinto, luvas, bota | 0,65 |
| ferrugem | `#8A4E34` | pendão ou manta | 0,95 |
| ferrugem funda | `#4F2C20` | fundo das pregas e avesso | 0,95 |
| osso | `#C9BC9C`, sombra `#6E6148` | osso do cavalo | 0,72 |
| crina | `#1B191C` | só na proposta 1 | 0,60, com brilho comprido |
| geada | `#C4D0D8` | juntas e barra do pano | 0,80, sem emissão |
| brasa | `#D23A24`, borda `#7A1710` | fenda e pontos marcados | emissiva |

Peso aproximado: ferro 60%, ferrugem 20%, osso 10%, resto 10%. O design final reduz a paleta a dez cores.

### Ferro
- Chapa de 5 mm, com beirada virada de 10 mm de diâmetro. Termina justa ao corpo, nunca em boca de sino.
- Rebites de 14 mm só onde duas chapas se sobrepõem, de 4 a 8 por junta, com espaço regular. Na versão leve, passam a textura.
- Correias de 32 mm, com fivela lisa. Cada uma segura alguma coisa.
- Desgaste nas beiradas, no topo dos ombros, nos cotovelos e nos joelhos. O meio da chapa fica **liso**, com variação de tom suave.
- Uma ou duas mossas largas (80 a 150 mm) por proposta, nos lugares indicados. Nada de arranhões espalhados.

### Geada
Assenta no que olha para cima e nas juntas: camada irregular de 10 a 40 mm, mais densa junto da brasa. Até 10% da área. Como a câmera vem de cima, ajuda a recortar os ombros. É branca, levemente azulada, **nunca verde**.

### Brasa
- Sempre no fundo de um vão escuro, com pelo menos 20 mm de recuo. Nunca encostada ao pano ferrugem, para não se confundirem.
- Superfície irregular de carvão: miolo claro em cerca de 30%, borda escura. Sem chama, sem faísca, sem escorrer.
- Ilumina no máximo 150 mm à volta. A geada ao lado mostra que não aquece.

### Mãos, braços e pernas (iguais nas três, para poupar trabalho)
- Braço: malha na dobra, uma chapa no braço, cotoveleira lisa, braçal de duas metades com duas correias.
- Mão: luva de couro com **uma** chapa grande nas costas da mão e uma por fila de dedos. Meio aberta quando não segura arma.
- Perna: coxote, joelheira e greva lisos. Bota de couro com três lâminas largas no peito do pé.
- As chapas terminam a 25 mm da dobra do cotovelo e a 30 mm da dobra do joelho. A malha cobre o vão.

### Folgas, para não prender o rig
| Prova | Tem de passar |
|---|---|
| Braço a 90° para o lado | ombro a 20 mm ou mais do elmo e da gola |
| Os dois braços à frente, mãos juntas na arma | ombros e peito a 15 mm ou mais entre si |
| Braço a 140° para cima | o topo do ombro segue a clavícula em cerca de 40% e as lâminas de baixo seguem o braço; 15 mm ou mais do elmo |
| Coxa a 90° (corrida) | fraldão aberto à frente e atrás; 20 mm entre a coxa e a chapa |
| Pano na corrida | nunca atravessado pela perna |

Peças rígidas: topo do ombro em `LeftShoulder`/`RightShoulder`, lâminas em `Arm`, peito e costas em `Spine2`, elmo em `Head`. A esquiva é um passo ou arranque, não uma cambalhota.

### Proibido
Verde-água, capuz, crânio humano, chama laranja, sangue, brasão, cruz. Cuidado com as **cruzes sem querer**: guarda de espada em pé, reforço em T no elmo, barras cruzadas na grade.

---

## 1. O Cavaleiro sem Cavalo

**Ideia:** perdeu o cavalo no cerco e veste-o: crânio, crina, costelas, barda e manta.

### Silhueta
| Medida | mm |
|---|---|
| Altura total, com a crina | 2150 |
| Topo do crânio de cavalo | 2060 |
| Cabeça | 245 de largura × 600 de comprimento |
| Ombros | 820 |
| Barra da manta | 900 de largura, a 360 do chão |

- **Sai do contorno:** o focinho, 370 à frente do eixo da cabeça; a crista da crina, 90 acima do crânio; a manta aberta em duas abas, com as pernas à vista.
- **Forma base:** uma seta. Comprida para a frente em cima, larga e arqueada nas costas.

### Peças, de cima para baixo
| Peça | Forma e medida | Material e cor | Gasto ou quebrado | Como prende |
|---|---|---|---|---|
| **Crânio de cavalo** | sem mandíbula; focinho 18° abaixo da horizontal; órbitas de 60; vão do nariz aberto; dentes da frente em bloco, sem os separar | osso | ponta do osso nasal partida (60); arco da face direita lascado; duas fissuras finas | base aberta por baixo: assenta 105 no elmo. Cinta de ferro de 35 atrás das órbitas e dois rebites de cada lado |
| **Elmo** | bacinete fechado e liso, 210 de largura, topo em z 1915; fenda de 150 × 16 em z 1760 | ferro | beirada da fenda gasta | forro e correia no queixo; tudo em `Head` |
| **Crina** | crista em pé da testa à nuca; depois cai toda para o **lado esquerdo**, até z 1330. Dez mechas grossas (50 a 80 de largura), nada de fios | crina, pontas com geada | duas mechas cortadas curtas | cosida numa tira de couro rebitada ao elmo e à nuca |
| **Nuca de barda** | cinco lâminas largas, de 60 cada, sobrepostas 20 | ferro; a terceira é ferro de outro homem | a terceira tem rebites novos | sobre couro; a de cima no elmo, a de baixo nas costas |
| **Ombros de garupa** | a garupa da barda cortada ao meio: dois cascos lisos de 380 (frente a trás) × 260 (para o lado), topo em z 1640, caindo até z 1400; por baixo, duas lâminas | ferro, chanfro de 35 na borda | mossa de 120 no direito, atrás | tira de couro à gola; correia à volta do braço. Borda de dentro em x ± 150 |
| **Peito e costas** | duas chapas à frente, sobrepostas a meio; costas com vão vertical de 160 × 30 ao centro | ferro, com a chapa de cima em ferro de outro homem | beirada de cima muito gasta | duas correias em cada flanco |
| **Costelas** | quatro pares grossos: 40 de largura × 14 de espessura, 45 de intervalo; nascem ao centro das costas, passam sob os braços e fecham no peito, sem se tocar (vão de 60) | osso | a terceira do lado direito acaba a meio | dois rebites atrás e uma presilha de ferro à frente. Ficam a 3 da chapa |
| **Cinto** | couro de 70, fivela lisa, duas correias de reserva enroladas atrás | couro | furos alargados | na cintura |
| **Fraldão** | malha até meio da coxa e três chapas de 180 × 220, uma em cada lado e uma atrás | malha e ferro | — | chapas em correias, no cinto; abrem com a coxa |
| **Manta de guerra** | ver abaixo | ferrugem | ver abaixo | ver abaixo |

### Pano
Manta de cavalo em lã grossa, 5 mm, avesso escuro. Nasce por baixo dos ombros de garupa, em z 1480, presa por quatro rebites com anilha. É cortada ao meio a partir da cintura, como a manta de um cavalo, por isso a corrida abre-a em **duas abas**.
- **Queda:** quatro pregas largas em cada aba, 26 de profundidade, 35% mais aberta em baixo.
- **Buraco do emblema:** 240 de diâmetro, centro em z 1240, 60 à direita da coluna. Borda cortada à faca, com fios. **Lá dentro veem-se duas costelas e a brasa.** É o emblema novo dele.
- **Rasgos:** três dentes grandes na barra (100 a 180) e um rasgão comprido na aba esquerda. Beirada de 45 com pesponto no resto.
- **Geada** nos 120 de baixo. Pano desbotado, não enlameado.
- Acima de z 1100 quase não mexe, para o buraco ficar no lugar.

### Luz
1. Órbitas do cavalo: 100%.
2. Buraco das costas: 60%.
3. Fenda do elmo: 40%, na sombra do focinho. Mais fraca de propósito, para não parecer que há quatro olhos.

### Pose, com a lança
- Peso no pé esquerdo, recuado; pés afastados 420; joelhos quase direitos. Tronco direito, peito aberto, ombros para trás.
- Cabeça baixa 6° e virada 12° para a direita, para o focinho nunca ficar de topo para a câmera.
- **Lança, volume provisório:** 2300 de comprimento, haste de 38, ferro de 320 × 80. Na mão direita, à altura do quadril (z 1000), inclinada 30° com a **ponta baixa à frente**, a 200 do chão. Nunca em pé: seria o cajado do Venâncio.
- Mão esquerda solta, meio aberta, a 150 do corpo.

### De costas
De cima para baixo: crista preta, dois cascos de ferro lisos com geada no topo, crina a cair para a esquerda, pano ferrugem e o buraco aceso com costelas claras. O focinho ainda aparece para lá da cabeça, cerca de 240 mm na projeção.

### A 64 px
1. Cabeça de cavalo, clara e comprida.
2. Dois ombros redondos de ferro com um risco preto no meio.
3. Mancha ferrugem com um buraco aceso.

### Folgas e riscos
- O focinho passa 150 acima dos ombros com a cabeça direita. Com ela 20° para baixo, continua a mais de 200 do peito.
- As mãos ficam a 120 ou mais do focinho nos golpes por cima.
- A cabeça comprida amplia o balanço: até ± 4° na corrida.
- **Risco principal:** crânio mal feito parece vaca ou dragão. Partir de uma ossada real com licença livre. Sem chifres, sem dentes de carnívoro.
- **Risco menor:** as costelas virarem riscas. Se poluírem a 64 px, passam de quatro para três pares mais largos.

---

## 2. A Companhia às Costas

**Ideia:** cento e vinte homens devolveram-lhe as armas, e ele leva-as todas.

### Silhueta
| Medida | mm |
|---|---|
| Altura total, com o leque | 2230 |
| Topo do elmo | 1915 |
| Cabeça | 230 de largura, afundada entre os ombros |
| Ombros | 920 |
| Leque | 1150 de largura |
| Barra do pendão | 620 de largura, a 430 do chão |

- **Sai do contorno:** sete pontas atrás dos ombros e dois elmos vazios no lugar das ombreiras.
- **Forma base:** triângulo invertido com raios. Tudo em cima; pernas simples e escuras.

### Peças, de cima para baixo
| Peça | Forma e medida | Material e cor | Gasto ou quebrado | Como prende |
|---|---|---|---|---|
| **Elmo** | bacia larga e baixa, viseira inteira com quilha suave ao centro; fenda de 160 × 18; sem aba nem crista | ferro | mossa de 90 na testa, à esquerda | correia no queixo; `Head` |
| **Gola** | anel de duas lâminas, topo em z 1650 | ferro | — | correias ao peito; 40 livres à volta do pescoço |
| **Leque** | sete peças **grandes**, num plano 230 atrás do eixo, inclinado 10° para trás. Tabela abaixo | ferro, e madeira na cor do couro | todas partidas ou tortas | cravadas na travessa das costas |
| **Ombro esquerdo** | elmo cilíndrico amassado, 260 de largura × 300 × 250 de altura; fenda de 170 × 26 virada para fora e 25° para trás, **com a brasa dentro** | ferro de outro homem | lado de cima afundado 40 | rebitado a uma concha de couro; correia no braço |
| **Ombro direito** | bacinete amassado do mesmo tamanho, viseira arrancada, boca vazia e preta virada para fora | ferro | rasgo de 110 na borda | igual |
| **Lâminas dos braços** | duas por lado, de 90 | ferro | — | tiras de couro; deslizam |
| **Peito** | três chapas de três homens, em diagonal, cada uma 60 mais curta que a de baixo | ferro, ferro de outro homem, ferro | borda da de cima amolgada | rebites grandes na sobreposição |
| **Escápulas do cavalo** | duas, de 380 × 200, em V nas costas, ponta para baixo. Lisas, com a crista do osso ao centro | osso | canto de baixo da direita partido | quatro rebites cada, sobre a chapa das costas |
| **Travessa** | barra de ferro de 420 × 70 sobre as escápulas, com sete encaixes; centro em z 1300 | ferro | — | dois parafusos por osso; `Spine2` |
| **Cinto** | couro de 90, três correias de reserva | couro | remendado | cintura |
| **Fraldão** | quatro lâminas largas à volta, abertas à frente e atrás; malha por baixo | ferro e malha | — | tiras de couro |
| **Pendão** | meia saia, ver abaixo | ferrugem | ver abaixo | no cinto |

**O leque.** Ângulo a partir da vertical; negativo é a esquerda dele. Comprimento a partir da travessa.

| # | Peça | Ângulo | Comprimento | Largura |
|---|---|---|---|---|
| 1 | haste partida, em lascas | −50° | 800 | 45 |
| 2 | lâmina de espada, ponta quebrada | −34° | 820 | 70 |
| 3 | lança inteira, a mais alta | −16° | 980 | 45, ferro de 95 |
| 4 | lâmina de espada, torta | +4° | 860 | 75 |
| 5 | lança com o ferro dobrado | +21° | 900 | 45, ferro de 95 |
| 6 | lâmina de espada | +36° | 720 | 70 |
| 7 | haste partida | +50° | 700 | 45 |

As espadas saem de **lâmina para cima, sem mostrar punho nem guarda**: em pé, seriam cruzes. As pontas têm alturas desiguais e não há aro a ligá-las: regular, viraria auréola de santo.

### Pano
Pendão de linho grosso, 4 mm, dobrado sobre o cinto, das costas ao lado esquerdo. Leve ao lado da armadura: é a única coisa que mexe.
- **Queda:** cinco pregas, 20 de profundidade; ponta mais comprida à esquerda (z 330).
- **Buraco:** 220 de diâmetro, ao centro das costas, em z 760. Vê-se o escuro do fraldão. Sem brasa.
- **Rasgos:** barra em farpas largas, de 80 a 150. Geada nos 90 de baixo.

### Luz
1. Fenda do elmo dele: 100%.
2. Fenda do elmo vazio, no ombro esquerdo: 70%.

Nada mais. O leque recorta-se pela contraluz.

### Pose, com o machado
- Peso no pé direito; esquerdo 320 à frente; pés afastados 430. Tronco direito, queixo baixo 5°.
- **Machado, volume provisório:** 1450 de comprimento, cabo de 40, cabeça de 330 × 260. Só na mão direita (z 930), cabeça para baixo e para a frente, a 125 do chão.
- Braço esquerdo afastado 20°, mão meio aberta, como quem manda parar.

### De costas
É a vista mais rica: pontas de ferro a sair de duas escápulas claras, um elmo vazio de cada lado, um deles aceso. As escápulas dão o descanso claro no meio do escuro.

### A 64 px
1. Leque de pontas.
2. Ombros enormes, com a cabeça afundada.
3. Um V claro nas costas.

### Folgas e riscos
- **Risco principal:** golpes por cima da cabeça. A arma, ao armar, passa onde está o leque. As mãos não podem recuar mais de 60 atrás da cabeça, nem o cabo descer 45° atrás dela. Isso limita as **quatro** armas.
- Nenhuma peça abaixo dos 50° do leque: o cotovelo puxado para trás passa 90 por baixo.
- As hastes finas serrilham no celular. Já estão grossas; menos do que isto, somem.
- O ombro de elmo é alto (z 1735) e pode tapar a fenda de perfil. Entre ele e o elmo dele há 85.
- É a que mais se aproxima do que o usuário recusou. **Sete peças é o máximo**: não acrescentar armas pequenas.

---

## 3. A Última Guarda

**Ideia:** a companhia era a muralha. Morreu, e ele ficou a ser a torre.

### Silhueta
| Medida | mm |
|---|---|
| Altura total | 2060 |
| Cabeça | 260 de diâmetro, topo **chato** |
| Gola | 350 de diâmetro, até z 1745 |
| Ombros | 700 |
| Barra do pendão | 640 de largura, a 60 do chão |

- **Sai do contorno:** quase nada, e é essa a força. Só o topo chato e as duas quedas a pique dos ombros.
- **Forma base:** coluna. Ombro e barra têm quase a mesma largura.

### Peças, de cima para baixo
| Peça | Forma e medida | Material e cor | Gasto ou quebrado | Como prende |
|---|---|---|---|---|
| **Elmo** | cilindro liso de três chapas, z 1560 a 2060, a afinar 20 para cima; topo chato com chanfro de 30; fenda de 190 × 20 em z 1767. Sem furos, sem reforço vertical | ferro | mossa larga de 150 atrás, à direita; beirada do topo gasta | forro; `Head`. **É redondo para rodar dentro da gola** |
| **Gola** | anel de 5 mm, de z 1500 até logo abaixo da fenda; atrás desce para z 1700 | ferro de outro homem, chanfro de 30 no topo | geada densa na beirada | dois pinos grossos no peito, dois nas costas; `Spine2` |
| **Ombros** | três chapas grandes por lado, como telhas, caindo a pique: 300, 280 e 260 da frente a trás, 130 de altura cada; borda de fora em x ± 350. Sem bola, sem asa | ferro; a do meio em ferro de outro homem | canto da de baixo dobrado, à esquerda | tiras de couro; a de cima na clavícula, as outras no braço |
| **Peito com grade** | casco com vão de 300 × 290, z 1190 a 1480. **Cinco barras verticais** de 26, com 28 de intervalo, acabadas em bico em baixo; uma faixa de 40 em cima e outra em baixo | ferro, vão escuro | segunda barra da esquerda torta 15 para fora | rebitada ao casco; brasa 35 atrás das barras |
| **Costas com respiro** | chapa lisa; no alto, três fendas deitadas de 220 × 18, numa zona inclinada 40° para cima, em z 1480 a 1570 | ferro | geada à volta das fendas | correias nos flancos |
| **Meias mandíbulas do cavalo** | duas, de 420, uma de cada lado do respiro, com o ângulo largo para cima; os dentes de trás em bloco | osso | ponta da esquerda partida | dois parafusos cada. **São elas que mordem e seguram o pendão** |
| **Cinto** | chapa lisa de 80 sobre couro | ferro e couro | — | cintura |
| **Fraldão** | cinco chapas compridas (200 × 330), sobrepostas, abertas à frente e atrás; malha por baixo | ferro | borda de baixo gasta | correias |
| **Pendão** | ver abaixo | ferrugem | ver abaixo | sob as mandíbulas |

### Pano
O pendão da companhia, em lã e linho, 6 mm, pesado de gelo. Cai a direito do alto das costas até quase o chão: **não é capa em sino e não envolve os lados**. Veem-se as pernas dos dois lados.
- **Queda:** 480 de largura em cima, 640 em baixo; quatro pregas verticais e fundas (35).
- **Buraco:** 300 de diâmetro, ao centro, em z 950. Fundo escuro.
- **Rasgos:** dois cortes compridos a partir da barra, até z 500, que o abrem em três tiras para as pernas passarem.
- **Geada:** os 250 de baixo quase brancos, a desaparecer para cima. É a parte mais clara dele.

### Luz
1. Grade do peito: 100%, mas funda, cortada pelas barras.
2. Fenda do elmo: 80%.
3. Respiro das costas: 60%.

### Pose, com a maça
- Pés à mesma linha, afastados 460, peso igual. Coluna direita, cabeça direita. Não ameaça: espera.
- **Maça, volume provisório:** 1080 de comprimento, cabo de 42, cabeça de 190 × 240 com seis abas grossas. Em pé à frente dele, cabeça no chão, as duas mãos sobre o pomo (z 1080), por baixo da grade.
- Cotovelos afastados 130 do tronco.

### De costas
Cilindro de ferro, aro da gola com geada, três riscos de brasa entre duas peças de osso, e a queda ferrugem com o buraco até a barra branca. A mais limpa e a mais gráfica.

### A 64 px
1. Coluna de topo chato, sem pescoço.
2. Quadrado aceso no peito; de costas, um risco aceso entre dois ossos.
3. Faixa ferrugem com barra branca.

### Folgas e riscos
- Gola com 330 por dentro e elmo com 260: 35 livres à volta. Roda 60° para cada lado; para cima e para baixo, só 15°. O resto do movimento sai do tronco.
- **Risco principal:** de costas, é a mais parecida com o Venâncio de Manto de Finados (cabeça alta e pano até o chão). O topo chato, o ferro nos ombros e as pernas à vista têm de ficar.
- O pano comprido é o mais difícil na corrida e no arranque.
- Pode ler-se como carcereiro ou sentinela antes de cavaleiro: o osso do cavalo quase não se vê de frente.

---

## A prancha
Uma imagem por proposta, no arranjo das pranchas do Venâncio, e uma folha com as três lado a lado.

1. Grande: três quartos de frente e três quartos de costas, na pose, à altura do peito.
2. Câmera do jogo a 42°: frente e costas.
3. Close de cabeça, ombros e peito. Outro do alto das costas.
4. Prova a 64 px, frente e costas, ampliada sem suavizar.
5. Só o contorno, preto sobre `#E8E6E0`, com o Venâncio ao lado, na mesma escala.

**Luz.** Esta paleta some num fundo escuro igual ao ferro.
- Fundo em gradiente: `#525A69` atrás da figura, `#1E2128` nas bordas. Chão `#3A3E4B`.
- Principal quente, `#FFF1DD`, alta, da frente e da esquerda.
- **Duas contraluzes frias**, `#DFE6FF`, mais fortes do que no Venâncio, para desenhar ombros, crina e leque.
- Ambiente de estúdio fraco, para o metal ter o que refletir.
- A mesma luz e a mesma distância nas três. A arma fica lisa, em `#474B51`, com a legenda "arma provisória".

**Antes de mostrar:** ver em cinza. Se peito e fundo tiverem o mesmo valor, clarear o fundo e o chanfro, não o ferro todo.

## Orçamento
Estimativa por partes. As imagens da prancha podem usar malhas mais pesadas.

| | 1. Sem Cavalo | 2. Companhia | 3. Última Guarda |
|---|---|---|---|
| Cabeça e gola | elmo 1000, crânio 2200, crina 1200, nuca 900 | elmo 900, gola 400 | elmo 900, gola 900 |
| Ombros | 1400 | 2500 | 1800 |
| Tronco | 2200, costelas 1200 | 2800 | 3600 |
| Costas | — | leque 1900, escápulas e travessa 1100 | mandíbulas 900 |
| Braços e mãos | 2400 | 2400 | 2400 |
| Cinto e fraldão | 1600 | 1700 | 1700 |
| Pernas | 1700 | 1800 | 1700 |
| Pano | 1600 | 1100 | 1700 |
| **Cheia (até 18 000)** | **17 400** | **16 600** | **15 600** |
| **Leve com arma (até cerca de 7 000)** | **6750** | **6130** | **5900** |

## Comparação
| | 1. Sem Cavalo | 2. Companhia | 3. Última Guarda |
|---|---|---|---|
| Lê-se "Cavaleiro da Morte" | **logo** | logo como senhor da guerra; o cavaleiro vem depois | como guarda ou torre |
| Impõe respeito | muito | **muito, pelo tamanho** | sim, pelo silêncio |
| Forma única | seta com cabeça de cavalo | leque de pontas | coluna |
| De costas, de cima | forte: crina, dois cascos, buraco aceso | **a mais forte** | limpa, mas perto do Venâncio |
| A 64 px | cabeça e buraco aceso | leque; hastes finas em risco | coluna; pouca variação |
| Perigo de detalhe miúdo | médio (costelas) | **alto** (leque e chapas) | baixo |
| Quatro armas e golpes por cima | livres | limitados pelo leque | livres; cabeça pouco móvel |
| Pano na corrida | duas abas, fácil | curto, o mais fácil | comprido, o mais difícil |
| Difícil de modelar | crânio e crina | encaixe do leque e dos ombros | pouco, fora o pano |
| Conta a história | o cavalo perdido | **a companhia** | a guarda que não acaba |

## Recomendação: a 1, O Cavaleiro sem Cavalo
1. **É a única que diz o nome sozinha.** Cavalo e morte estão na mesma forma, na parte que a câmera mais vê.
2. **Funciona dos dois lados.** De frente, a cabeça clara; de costas, crina preta, dois ombros lisos e o emblema arrancado com a brasa dentro.
3. **Não atrapalha o jogo.** Nada fica atrás da cabeça nem abraça o pescoço, por isso as quatro armas batem à vontade.
4. **Não se confunde com ninguém:** nem capuz, nem manto em sino, nem arma em pé.

O que ela perde: a companhia aparece menos do que na 2, e exige um crânio de cavalo muito bem feito. Se o crânio falhar, a proposta falha, então deve ser a primeira peça a desenhar e a mostrar.

**Segunda escolha: a 3**, se o usuário preferir calma e poucas formas. **A 2** é a mais imponente parada, mas o leque limita todos os golpes por cima.
