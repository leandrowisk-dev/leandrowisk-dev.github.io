# Constança Gil, "a Restolha" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dela. Frente = -Y, esquerda dela = +X, chão em z 0. Alturas do
corpo são **estimadas por proporção**: o Modelador mede o corpo pronto e mantém as folgas. Detalhe para máquina: `design.json`.

## Conceito visual
**"A postura da ceifa virou guarda."** Ela luta como trabalha: tronco inclinado, uma mão que segura e outra que corta. A saia presa
no cinto diz que veio do campo e que precisa correr; os três dedais claros dizem qual é a mão que vai à frente.

## 1. Silhueta e leitura
- **Forma base: ampulheta curta.** Disco pequeno no alto, cintura marcada, dois volumes de saia apanhada nos quadris, e embaixo uma saia
  clara mais estreita que eles.
- **Elemento marcante:** visto de cima, disquinho de palha com pano na nuca e **dois gomos ruivos** dos lados.
- **Proporção:** 1,63 m, ~7,4 cabeças, humano real, corpo médio e firme. Nada marcado para exibir: gola alta, pano grosso.
- **Assimetria:** mão esquerda à frente com os dedais; foice baixa à direita; o gomo direito 30 mais baixo que o esquerdo; ponta do
  cinto caindo à esquerda.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Chapéu, Ø 320 | 19 × 15 px | 30 × 24 px | subir a cor da palha, nunca a aba |
| Dois gomos da saia, 540 no total | 33 px de largura | 51 px | mais 20 de volume de cada lado |
| Lâmina da foice | 17 × 2 px | 27 × 3 px | girar para o plano da câmera; largura até 36 |
| Mão com os dedais | 5 px | 8 px | palma mais para cima |
| Saia clara abaixo da ruiva | 16 px de altura | 25 px | subir a frente da saia presa |

**Valores** (luminância linear; chão 0,03 a 0,05): linho 0,46; palha 0,41; pele 0,32; aveia 0,29; ferro 0,28 com fio claro; ruivo
0,11; couro 0,07; cabelo 0,04. A faixa ruiva entre duas claras é o que marca a cintura de longe.

## 2. Corpo
- 30 anos, firme: ombro redondo, antebraço forte, quadril estável. Busto discreto sob pano grosso.
- **Rosto simples:** nariz de dorso alto (o mesmo do irmão), sobrancelha escura, a esquerda mais alta, queixo com covinha leve, boca
  de quem responde depressa. Bochecha e nariz queimados de sol; testa mais clara, onde o lenço cobre.
- **Cabelo** castanho-ruivo escuro: só aparece nas têmporas e duas mechas curtas soltas. O resto fica preso sob o lenço, com volume.
- Mãos de trabalho, unha curta. Rugosidade da pele 0,55 a 0,65.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | **Camisa de linho** | 1,5 / 3; manga 12 | aparece na gola fechada (15 acima do vestido) e do cotovelo ao meio do antebraço, com punho dobrado de 25 | cordão na gola |
| 2 | **Meias de lã** | 2 / 3 | até o joelho; duas rugas no tornozelo | tira sob o joelho, escondida |
| 3 | **Sapatos** | sola 5, corpo 2,5 / 5 | baixos, bico redondo, boca aberta com uma tira | tira e nó por fora |
| 4 | **Saia de baixo** | 2,5 / 20 ou mais da perna | barra em z 230; 12 pregas de 22 de fundo; 520 de largura na barra; uma **tomada** (prega costurada) a 90 da barra, de quem encurtou a saia | cós sob o vestido |
| 5 | **Vestido ruivo, corpo** | 3 / 6 | justo no tronco sem apertar; gola redonda alta; manga dobrada acima do cotovelo em rolo de 35 × 12; rugas curtas sob a axila e na cintura | cordão lateral, sob o braço esquerdo |
| 6 | **Vestido ruivo, saia apanhada** | 3 / 15 da saia de baixo | ver abaixo | puxada e enfiada no cinto em 2 pontos |
| 7 | **Cinto** | 24 × 3,5 | z 1000; franze o pano 25 acima e abaixo; ponta de 160 caindo à esquerda | **nó**, sem fivela |
| 8 | **Lenço** | 2 / 5 | testa em faixa reta com 2 dobras; cruza sob o queixo; cai na nuca até z 1235, 210 de largura, em 4 pregas | alfinete de espinho escondido e o chapéu por cima |
| 9 | **Chapéu de palha** | 4 | aba Ø **320**, copa Ø 165 × 70; aba cai 12° na frente e ondula 6; trança de 12 em espiral, com sombra entre as voltas | cordão de linho sob o queixo, nó à esquerda |

### A saia apanhada (a peça principal)
- É a **saia do próprio vestido**, comprida, puxada para cima e **enfiada no cinto a ±60° da frente**. O pano que sobra passa por cima do cinto
  e tomba numa aba de 90, mostrando o **avesso**.
- Cada ponto preso gera um **leque de 5 pregas** que sai dele e desce em curva. Embaixo do ponto, o pano faz um **gomo pesado**, 75 para fora
  do quadril, com fundo redondo e dobra para dentro: é peso de lã dobrada, não balão.
- Beirada: arco na frente com o ponto mais baixo em z 640; dos lados sobe a z 790; atrás desce solta até z 430.
- A beirada virada de 14 com pesponto acompanha tudo e é a linha que explica a dobra. Remendo de 110 × 85 na parte de trás, à direita, em
  ponto de cruz de linha crua.
- Folga de 15 a 25 sobre a saia de baixo; na borda ela flutua e faz sombra.

**Áreas calmas:** corpo do vestido e metade de baixo da saia clara. **Focos:** chapéu e rosto; mão dos dedais; cintura.

## 4. Dedais de cana
Três canudos abertos, na mão **esquerda**: médio, anelar e mínimo. Comprimento 62 / 58 / 48; diâmetro 23 / 22 / 19; parede de 2. Cana
clara com um nó em relevo, pontas cortadas a faca, riscos rasos da foice do lado do polegar. Um cordão fino liga os três e dá uma volta no
punho. Em cada um, três talhos de faca. Cobrem a 2ª e a 3ª falange: **o dedo não dobra dentro deles** (falange 3 sempre a 0°).

## 5. Foice de mão
Comprimento total **430**; referência de museu mais próxima: 414, com lâmina de 32.

| Parte | Medida |
|---|---|
| **Cabo** | 125; oval de 32 × 28, com barriga no meio e lábio no fim; três talhos no topo |
| **Virola** | anel de ferro de 14 × Ø 27 |
| **Pescoço** | dobra que afasta a lâmina 35 do eixo do cabo: a mão não raspa no chão |
| **Lâmina** | arco de 400 ao longo da curva, 285 em linha reta, 135 de fundo; **volta 30 para trás** antes de curvar |
| **Largura** | 26 na base, **32** no meio, 8 na ponta, que é romba |
| **Espessura** | 3,5 nas costas, 1 no fio; costas com nervura de 5 |
| **Fio** | por dentro da curva; faixa clara de 7; dente fino de 1,2, gasto, só no relevo |

**Mão:** centro da palma no centro do cabo, a 62 do fim. Não corre. **Não vira foice de carrasco:** curta, estreita, ponta romba.

## 6. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `ruivo` | #8F4A30 | dominante: vestido e saia presa | o pano dos Gil |
| `aveia` | #A39071 | secundária: saia de baixo, meias | restolho |
| `linho` | #C0B394 | lenço, camisa, cordões | o que se lava |
| `palha` | #CBA75C | chapéu; dedais em `palha__cana`, mais clara | centeio |
| `couro` | #6A4429 | cinto, sapatos | |
| `madeira` | #A98457 | cabo da foice | |
| `ferro` | #8F9092 | lâmina, virola | |
| `pele` | #BE9070 | corpo | sol de campo |
| `cabelo` | #4A2F20 | cabelo, sobrancelha | o mesmo do irmão |
| `olhos` | #5A4632 | olhos | o mesmo do irmão |

| Superfície | Cores pintadas | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|
| Lã ruiva | crista #9C5438, vale #5C2C1C, avesso #6E3A26 | 0,96 | 0 | sarja de fio 1,8; ombros desbotados; pesponto cru | `caban`, Poly Haven |
| Lã aveia | #A39071, vale #5F5340 | 0,95 | 0 | trama aberta; poeira leve nos 70 da barra | `la_grossa`, por código |
| Linho do lenço | #C0B394, dobra #8E8267 | 0,92 | 0 | fio irregular; mais liso na testa | `hessian_230`, Poly Haven |
| Palha | alto #D8B870, meio #CBA75C, sombra #7E6230 | 0,72; crista 0,60 | 0 | trança em espiral de verdade no relevo; borda com pontas curtas | por código |
| Cana | #D3BE8C, nó #A98B55 | **0,42** | 0 | lisa e encerada, estria fina ao longo | por código |
| Couro | #6A4429, quina #8E6540 | 0,60; quina 0,42 | 0 | vinco no nó; bico raspado | `fabric_leather_02`, Poly Haven |
| Cabo | #A98457, meio #8C6A42 | 0,78; meio **0,45** | 0 | veio ao longo, polido pela mão | `madeira`, por código |
| Lâmina | corpo #85868A | 0,34 | **1,0** | martelado raso de ~12; nervura nas costas | `metal(martelo)` |
| Fio | #C6C8CA | **0,17** | **1,0** | risca clara contínua por dentro da curva | `metal(riscos)` |

São seis superfícies que não brilham igual: lã, linho, palha, cana, couro, ferro. É isso que afasta a massinha.

## 7. Pose parada
Pés a 340 de lado, o esquerdo 220 à frente; joelhos a 18°; quadril baixo; tronco 14° à frente, cabeça erguida para enxergar.
**Mão esquerda à frente**, palma para dentro e meio aberta, em (+120, -440, 990), pronta para agarrar. **Direita** baixa, ao lado da coxa,
em (-325, -150, 800), com o cabo apontado para a frente; a curva da foice sai da saia até (-417, -492, 708) e a ponta fica em (-225, -440, 720).
Plano da lâmina a ~35° do chão, para a câmera ver o arco. Folga da mão ao gomo direito: 20 ou mais.

## 8. Ações
30 quadros por segundo.
| Ação | Quadros | Corpo |
|---|---|---|
| `idle-loop` | 100 | balança muito pouco, no compasso de uma cantiga; a esquerda abre e fecha devagar; os olhos vão de um lado ao outro |
| `walk-loop` | 30 | passo curto e firme, quadril baixo; foice com a ponta para trás e para baixo; a esquerda continua à frente |
| `run-loop` | 20 | **a esquerda segura a saia de baixo**, 80 acima, para livrar o joelho; foice colada à coxa, fio para trás |
| `attack` | 36 | a foice abre para fora e para trás (1–7) enquanto a esquerda avança; a esquerda **agarra** (10–12); a foice entra por fora e **puxa para si, rente** (13–17, acerto no 14), a 60 ou mais da mão esquerda; segura e **repara**, cabeça de lado (18–23); solta e recua meio passo (24–36) |
| `hit` | 15 | protege o rosto com o antebraço e os dedais; o corpo gira de lado, a saia dá a volta 3 quadros depois |
| `death` | 65 | joelhos, mão esquerda no chão, senta sobre as pernas e deita de lado, como quem cansou. Solta a foice antes. Sem sangue |
| `alert` | 75 | para e **escuta**: cabeça inclina, a mão esquerda pede silêncio com a palma aberta; quatro batidas leves do cabo na coxa, no ritmo da cantiga; espera resposta; volta |

## 9. Ossos extras e encaixes
Dez ossos além dos 52: `sec_arma`; `sec_lenco` (a queda na nuca chicoteia no golpe); e oito da saia, `sec_saia_F/E/D/T1..2`, porque a saia
longa precisa seguir as coxas e atrasar. Os gomos não têm osso próprio: seguem o quadril e até 35% da coxa. Chapéu 100% na cabeça.

**Encaixes para troca:** cabeça (sai o chapéu; o lenço fica), peito, braços, pernas (abaixo da saia), pés, arma. Cortes no `design.json`.

## 10. Parentesco com o Estêvão
1. **O mesmo pano ruivo**: nela a peça maior, nele por baixo do velo.
2. **O mesmo nariz, a mesma sobrancelha** mais alta à esquerda, cabelo, olhos e covinha no queixo iguais.
3. **Os mesmos três talhos de faca:** nos dedais que ele fez, no cabo da foice, na cunha do pai e no machado.
4. **O mesmo ponto de remendo**, em cruz, de linha crua.

Os itens 1, 3 e 4 são solução visual minha: não estão no roteiro. Lado a lado: ele quadrado e claro em cima; ela ampulheta e ruiva no meio.

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Postura da ceifa, mão à frente | tronco a 14°, joelhos a 18°, palma aberta à frente | mulheres curvadas ceifando, séc. XIV |
| Saia presa, lenço, chapéu pequeno | saia do vestido enfiada no cinto; lenço que cai na nuca; aba Ø 320 atada | camisa e vestido de trabalho |
| Dedais de cana | três canudos claros com talhos | ceifeiras portuguesas (fonte moderna) |
| Agarra e corta para si | foice curta, fio por dentro, ataque a duas mãos | foice de cabo curto |

## Orçamento
Cheia: **16 990** de 18 000. Leve: **4 288** de 5 000. Por peça no `design.json`. O que sobrar vai para as pregas da saia presa.

## Notas para o Modelador
**Essencial, nesta ordem:** saia presa com leque de pregas, gomo e avesso; chapéu com lenço; mão esquerda com os dedais; arco da foice com fio
claro; saia de baixo que deixa o pé livre.
**Pode simplificar:** meias, camisa (só o que aparece), cabelo, orelhas (cobertas).
**Não incluir:** avental, decote, espartilho, saia curta, flor no chapéu, laço, sangue, lama.
**Chapéu e altura:** o topo da copa fica em z 1690 ou menos, para a versão de malha única passar no inspetor (tolerância de 5%: até 1711).
