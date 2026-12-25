# Soeiro Nogueira, "o Arreda" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dele. Frente = -Y, esquerda dele = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção** a partir dos modelos prontos: o Modelador mede o corpo pronto e mantém as
folgas. Números de tela são calculados (17 por pixel, a escala do grupo a 64 px); o render confirma. Detalhe para máquina: `design.json`.

## Conceito visual
**"O homem do ombro."** Vinte anos de pedra puxada fizeram-lhe um ombro de couro que é quase metade do corpo. Ao ombro vai a vara com o pano
cor de tijolo: quando ela se levanta, trinta homens olham. O jogador também.

## 1. Silhueta e leitura
- **Forma base: cunha torta.** Ombros largos e quadril estreito, com o lado direito quase o dobro do esquerdo.
- **Elemento marcante:** meia-lua clara de couro sobre o ombro direito, com um disco escuro ao lado, e uma vara de 2,35 m que passa por cima do ombro e acaba
  em **duas tiras cor de tijolo**, mais altas que qualquer cabeça.
- **Proporção:** 1,85 m, ~7,8 cabeças. Ombro a ombro 470, sem roupa. Perna esquerda sempre mais esticada.
- **Assimetria:** capa e vara à direita; mão esquerda pendurada na corda; corda do ombro direito ao flanco esquerdo; corte do chapéu 12° para a esquerda.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Capa de couro cru | 27 × 30 px | 42 × 47 px | clarear a crista; nunca aumentar o outro lado |
| Do meio do corpo ao limite do ombro | direito 23 px, esquerdo 13 px | 36 e 20 px | alargar a almofada 20 |
| Chapéu | 22 × 18 px | 34 × 28 px | aresta da aba mais clara |
| Pano de sinal | 10 × 20 px; de frente, o nó ~47 px acima do chapéu; de costas, ao lado dele, a ~27 px | 16 × 31 px | alargar as tiras até 100 |
| Vara | ~129 px de frente, ~34 de costas; 2 px de espessura | 201 e 53 px | clarear a crista; Ø até 42 |
| Corda | risco escuro de 4 px | 6 px | escurecer o vale, não engrossar |
| Corte do chapéu | 2 px | 4 px | é detalhe de perto |

**Valores** (luminância linear; chão 0,03 a 0,05): cal 0,35; couro cru **0,31**; pele 0,27; vara 0,24; túnica 0,20; tijolo 0,16; corda 0,07; botas 0,07; feltro
0,05. O chapéu tem o valor do chão, mas fica sempre **sobre** o couro e a túnica: lê-se como um buraco redondo ao lado da meia-lua.

### Os quatro novos, lado a lado
| | Forma vista de cima | Cor dominante | Linha da arma |
|---|---|---|---|
| **Soeiro**, 1,85 m | **meia-lua de um lado só** e disco escuro de Ø 380 | couro cru claro #B39272, sobre túnica cinza de pedra | vara lisa e clara de 2,35 m **encostada no ombro**, inclinada para trás, com pano tijolo na ponta alta |
| **Dórdia**, 1,60 m | **sino claro fechado**, com uma fenda escura na frente; vira asas de 1,25 m quando chama | linho cru #C4B797 | **nenhuma**: duas mãos abertas e um ponto amarelo |
| **Egas**, 1,88 m | **retângulo até o chão**, 48 × 71 px, o maior do mapa, com um arco de estanho | vinho #93455A, com fita clara | haste grossa de 2,05 m, riscada de claro, **em pé ao lado, com pedra redonda pendurada** e ferro no chão |
| **Senhorinha**, 1,70 m | **triângulo claro**, 35 × 29 px, com um ponto branco no meio | palha #CDB27A, sobre azul gasto #5D6A7C | vara de 1,85 m, escura, grossa e nodosa, **a prumo à frente do corpo**, duas mãos em cima, sem pano |

**As duas varas compridas:** a dele é clara, lisa, inclinada para trás e tem pano no alto; a dela é escura, torta, a prumo e tem ferro nas duas pontas. Nem a cor, nem o ângulo, nem a
ponta coincidem.

### Por que não se confunde com os outros, nem em cinza
| | Soeiro | Quem poderia confundir | O que separa |
|---|---|---|---|
| Chapéu | escuro, Ø 380, reto | Martim: palha clara, Ø 460, mole | valor oposto; ombro cheio contra ombro caído |
| Massa clara no ombro | **um lado só** | Estêvão: bloco de velo dos dois lados; Afonso: capa inteira com capuz | a metade esquerda dele é cinza e estreita |
| Vara | encostada no ombro, inclinada, com pano | Venâncio: cajado a prumo, crânio aceso; Maria: disco na ponta; Pero: pau pendurado | pano solto e nenhuma luz |
| Diagonal nas costas | corda grossa, uma só | Domingos: Y fino escuro; Catarina: X mostarda | uma linha que começa no ombro grande |
| Lacaio | homem alto, duas botas grossas | disco claro com risco aceso | disco escuro, na cabeça |
| Tijolo | duas tiras no alto | ruivo dos Gil: roupa inteira | mais vivo, pequeno, sempre no ar |

## 2. Corpo
- 44 anos, pesado de obra: ombro e costas largas, antebraço de corda, barriga firme. **Joelho esquerdo duro**: nunca dobra mais de 25° em pé.
- **Rosto simples:** quadrado, queixo largo, nariz partido uma vez, barba curta e cinza no queixo, sobrancelha baixa. Assimetrias: ponta do nariz para a esquerda, pálpebra direita
  mais baixa, maxilar mais cheio à direita.
- **Cabelo** castanho a ficar cinza, 25 de comprimento, **cabeça inteira**: o chapéu cai na `death`.
- **Pele** de sol e cal: testa mais clara, do chapéu. Rugosidade 0,60 a 0,66.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | **Calça de lã** | 2,5 / 6 | escura, metida na bota, uma sobra de 30 sobre o cano | cordão escondido |
| 2 | **Botas** | sola 8, corpo 3 / 6 | cano até z 400, mole, com três rugas no tornozelo; duas tiras. **Marca de cal** até z 180, em linha ondulada | tiras com nó por fora |
| 3 | **Túnica** | 3,5 / 10 | cinza de pedra, reta, manga até o punho, enrolada uma vez; barra em z 620 | por cima da cabeça |
| 4 | **Cinto** | 28 × 3,5 | z 1060, aperta 8, com franzido de 30 em cima e embaixo | nó de couro, sem ferro |
| 5 | **Capa de um lado** | 4 / 6 a 12 | a peça principal; ver abaixo | atacador na gola e a corda por cima |
| 6 | **Almofada** | 28 de alto | 230 × 170, cosida na capa, no alto do ombro | pesponto grosso |
| 7 | **Corda de puxar** | Ø 34 | duas voltas lado a lado; ver abaixo | nó chato na frente do flanco |
| 8 | **Chapéu** | feltro de 5 | ver abaixo | justo na cabeça |

### A capa de couro cru (a peça principal)
- Uma pele só, clara, dura e **pesada (~1,6 kg, calculado)**. Nasce no pescoço, cobre o ombro e para **40 acima do cotovelo**: z 1220 do lado, 1180 na frente, 1120 atrás.
- Na frente chega 30 além do meio do peito; nas costas, até a coluna. Do eixo do corpo à borda, **400**.
- **Corte de 140 na barra, por fora do braço.** Separa uma aba da frente e outra de trás: o braço sobe pelo corte, sem levantar a pele inteira.
- Borda irregular de couro cru, com 6 de beirada virada para cima e a aresta mais clara. Três dobras largas e duras que nascem na almofada. **Couro não faz prega fina.**
- **Almofada:** oval acolchoada, com uma calha de 40 × 10 polida onde encosta a vara (x -215, na quina da frente do ombro), e outra junto ao pescoço, de 76 × 8, onde passa a corda (x -140).

### A corda, sem cortar o pano
- Cânhamo escurecido de rio, três pernas torcidas, **~2,9 kg (calculado)**. Duas voltas **lado a lado, nunca empilhadas**: faixa de 72.
- Do ombro direito, por cima da capa, ao **flanco esquerdo em z 1130**, 40 acima do cinto. **Não cruza o cinto nem a saia da túnica.**
- **Antes de pôr a corda, afunde o que está por baixo:** calha de 8 na capa e na túnica, em toda a volta, com 6 de borda macia. A corda copia os pesos do ponto onde assenta.
- **A parte da capa que balança começa 40 abaixo da corda.** Pano solto nunca passa por baixo dela.
- Distância da corda ao pano: de 0 a 4 nas costas, medida nas oito ações. A correia do Afonso ficou longe e teve de voltar.

### A túnica
- Do cinto à barra: 500 de largura no quadril, **560 na barra**, 410 de fundo; roda de 1,7 m; dez pregas que nascem no cinto. Beirada virada de 14. Aberta 160 dos dois lados.
- Avesso #46433D e parede na barra.

### O chapéu
Copa redonda e baixa, 110 de alto; aba **reta**, 88 de largura, Ø 380, caída 2° no máximo, onda de 3. **Corte na frente:** entalhe em V de 46 de boca e 30 de fundo, 12° para a
esquerda, com o feltro claro à vista na ferida. Tombo de 3° para trás. Peso ~0,2 kg.

### Gola: não repetir a fresta
`cabeca_pano.Gola`, em lã fina clara, 16 acima da túnica: fundo de 45, entra até 30, pele escondida recuada 6, pesos da pele. A capa começa **por fora** da gola, a 12.
**Teste:** cabeça a 40° para cada lado e 25° para baixo, em cheia, leve e `_mixamo.fbx`.

## 4. A vara
Freixo lavado de rio. ~1,7 kg (calculado). `s` = distância a partir do pé.
| Parte | Medida |
|---|---|
| **Total** | **2350**; curva natural de 16 |
| **Diâmetro** | 44 no pé, 38 na mão, 28 na ponta |
| **Pé** | arredondado, felpudo de bater em pedra; crosta de cal nos 60 finais |
| **Linha da água** | até s 1300 a madeira é mais escura; a passagem ocupa 50 e tem um risco de cal |
| **Pegas** | s 600 a 1350, polida |
| **Pano** | atado em s 2250, numa ranhura, com três voltas de fio cru |

- **Duas tiras de lã fina,** 560 × 85 e 500 × 85, espessura 2, barra cosida nas quatro bordas, uma prega ao comprido. **~40 g cada (calculado).** Pontas direitas: nada rasgado, para
  nunca parecer sangue.
- **Prumo:** paradas, pendem a prumo, atrás do chapéu e acima do ombro, a 260 ou mais da aba. Balanço de ~1,2 s, ou 37 quadros (calculado); atrasam 4 quadros e param em duas idas.
- **Sem ferro, sem riscas de medir, sem nós de galho:** ferro e graduação são do Egas; ponteira e nós, da Senhorinha.

**Mãos** (centro da palma): parado, a andar e a correr, direita em **s 680**. No `alert` e no `order` a vara corre na mão até **1100**; no `attack`, até **1250**, e a esquerda agarra em
**770**, só depois de a direita passar de 900.
**Eixos:** `sec_arma` com origem na palma direita da pose parada (s 680), +Z para a ponta do pano. Correr na mão é mover `sec_arma` ao longo desse eixo.

## 5. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `couro_cru` | #B39272 | dominante de cima: capa e almofada | o ombro que cresceu |
| `pedra` | #7F7A70 | dominante de corpo: túnica; gola em `pedra__gola` | cal e pedra |
| `tijolo` | #B5502F | **acento**: pano de sinal | a ordem |
| `madeira` | #9A8464 | vara | o rio |
| `corda` | #5B4A38 | corda, atacador | |
| `feltro` | #4A3F36 | chapéu; calça em `feltro__calca` | |
| `couro` | #5F4330 | botas, cinto | |
| `pele` | #B5835F | corpo | |
| `cabelo` | #4E443B | cabelo, barba, sobrancelha | |
| `olhos` | #4B3D30 | olhos | |

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Couro cru | #B39272 | #CBAE8E | #7A5F47 | 0,74; calhas **0,42** | 0 | grão de 0,8, poros e marcas de pele; manchas de tom ±8%; dobra com risco claro; avesso #8A6E54, felpudo, 0,92 | `couro`, com `fabric_leather_02`, parâmetros novos |
| Almofada | #A48363 | #BE9F7E | #6E543E | 0,66; calha **0,40** | 0 | pesponto de 9 mm a cada 14, afundado 2; topo lustroso de carga | `couro` |
| Lã da túnica | #7F7A70 | #96917F | #4A463F | 0,95 | 0 | sarja de 1,8; ombro esquerdo desbotado; pó de cal #A19A8A nos 60 da barra; avesso #46433D | `pano`, com `caban` |
| Gola | #A39C8E | #B7B0A1 | #6F695E | 0,92 | 0 | lã fina, fio de 1,1 | `linho`, fio menor |
| Pano de sinal | #B5502F | #CB6A45 | #73301C | 0,90 | 0 | trama fina de 1,2, fio à vista; metade de baixo desbotada #BE6A4A; bainha com pesponto cru | `pano`, fio menor |
| Vara, seca | #9A8464 | #B39D7B | #625139 | 0,72; pega **0,40** | 0 | veio levantado 0,5 | `madeira` |
| Vara, molhada de anos | #6B5A44 | #857158 | #40342A | 0,64 | 0 | mais lisa; risco de cal #B8B0A0 no limite | `madeira`, máscara de água da Catarina |
| Corda | #5B4A38 | #7A6650 | #30261C | 0,88; por cima da capa 0,62 | 0 | **três pernas torcidas**, passo de 46, fundo de 5; pelo curto; pó de cal nos sulcos | `la_aberta` com torção, **novo** |
| Feltro | #4A3F36 | #6E6052 | #2B241E | 0,97 | 0 | pelo curto sem trama; aresta e corte mais claros #8A7A66; suor na fita de dentro | por código, **novo** |
| Lã da calça | #544A40 | #6B6052 | #2F2922 | 0,95 | 0 | trama aberta | `la_aberta` |
| Couro da bota | #5F4330 | #84614A | #35241A | 0,58; quina 0,40 | 0 | três rugas no tornozelo; bico raspado | `couro` |
| Cal da bota | #A79E8C | #BDB5A4 | — | 0,97 | 0 | linha ondulada em z 140 a 180, craquelada **só na cor** | `poeira` |
| Pele | #B5835F | #C69A78 | #8E5C44 | 0,62 | 0 | testa #C09A7E; nós dos dedos gretados; barba #6E655B a 40% | `pele_base`, `mao`, `rosto` |
| Cabelo | #4E443B | #857B70 | #2A231D | 0,70 | 0 | um fio em quatro é cinza | `cabelo` |

Seis superfícies que se separam sem cor: couro cru com poro, lã de sarja, feltro sem trama, corda torcida, madeira lavada, couro engraxado. **A capa é a maior área lisa:** se parecer
plástico, faltam manchas de tom e o contraste entre poro fosco e calha polida, não mais escuro.

## 6. Pose parada: a vara ao ombro
Peso no pé direito, o bom; pé esquerdo 180 à frente e aberto 20°, joelho quase reto. Peito aberto, queixo nivelado. **A mão direita segura a vara deitada na almofada; o
polegar esquerdo enganchado na corda**, na frente do flanco. Ele não ameaça ninguém: espera que olhem.

| Ponto | Posição | Conta |
|---|---|---|
| Ombros | (±200, 0, 1490) | estimado |
| Apoio na almofada (s 1050) | (-215, -82, 1532) | eixo da vara; encosta na quina da frente do ombro, contato até 5 |
| Direção da vara | (-0,20; 0,49; 0,848) | sobe para trás a 58°, e um pouco para fora |
| Palma direita (s 680) | (-141, -263, 1218) | a ~383 do ombro: 59% do alcance de 645 |
| Pé da vara | (-5, -597, 642) | **o ponto mais à frente** |
| Ponta | (-475, 555, 2634) | |
| Nó do pano (s 2250) | (-455, 506, 2550) | tiras até z ~1990 |
| Palma esquerda | (170, -190, 1130) | a ~408 do ombro |

**No `idle-loop`, no `walk-loop` e no `run-loop` nada passa de 600 à frente dele**, para a vara não furar o vizinho no grupo. O apoio fica perto do meio do peso, por isso a mão só a guia.
A vara passa a 60 ou mais da aba. Ocupa **0,85 m** de lado e 1,15 de fundo. Se o ombro medido for outro, desloque a vara inteira e mantenha a direção.

## 7. Ações
30 quadros por segundo; tempo do quadro q = (q - 1) / 30.
| Ação | Quadros | Segundos | Corpo | Vara e pano |
|---|---|---|---|---|
| `idle-loop` | 100 | 3,30 | respira; do 40 ao 70 a cabeça corre os seus da esquerda para a direita, contando; o peso não sai do pé bom | a vara sobe 6 com o ombro; o pano balança ±4° |
| `walk-loop` | 36 | 1,17 | passo firme; **a perna esquerda vai quase reta e dá a volta por fora**, 40; ombro direito mais baixo | ao ombro; pano atrasa 4 quadros, ±14° |
| `run-loop` | 22 | 0,70 | trote duro, a coxear; a esquerda larga a corda e balança | ao ombro; pano deitado para trás até 50° |
| `attack` | 43 | 1,40 | ver abaixo | |
| `hit` | 16 | 0,50 | o ombro de couro leva o golpe: vira-o para a frente em 3 quadros; recua 60 no pé bom | a vara salta 40 na almofada e bate de volta |
| `alert` | 36 | 1,17 | ver abaixo | |
| `order` | 58 | 1,90 | ver abaixo | |
| `death` | 78 | 2,57 | ver abaixo | |

Velocidade no jogo (calculada pelo passo): **1,15 m/s** a andar, **2,5 m/s** a correr. Largura nos ciclos ~0,85 m (teto 1,1).

### `attack`: de cima, em diagonal, no ombro (pedido: acerto no 19 = 0,60 s; ficou no 21 = 0,67 s, com 45 quadros: vale o `animacao.md`)
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–5 | a esquerda larga a corda; a vara salta da almofada e começa a correr na direita; os olhos já estão no alvo | |
| 4–12 | o tronco abre 30° para a direita; a vara chega a s 1250 no 10 e a esquerda agarra-a em 770; o pé bom adianta 200 | no 12: direita (-330, 40, 1700); esquerda (-210, -224, 1316); ponta (-605, 645, 2580) |
| 13–14 | segura: é o aviso, com o pano a dar a volta | |
| 15–19 | planta o pé bom e gira; **a vara desce do alto-direita para o ombro do outro** | no 19: direita (124, -430, 1275); esquerda (286, 2, 1142); pé (545, 695, 929); **contato em s 1884: (-90, -1000, 1450)** |
| 20–22 | trava no golpe: a vara verga 20 e o pano **chicoteia por cima do ombro do alvo** | ponta não desce de z 1250 |
| 23–43 | recolhe por onde veio; a esquerda larga no 30; a vara desce na direita até s 680 e encosta na almofada no 38 | volta à pose do 1 |

Janela de dano 17 a 20; cancelável do 25. A vara fica a 60 ou mais da aba em todo o arco. O pé esquerdo não sai do lugar.

### `alert`: vi-te (pose forte no 13 = 0,40 s)
1–5: a cabeça vira de uma vez, os ombros sobem, a vara salta do ombro. 5–13: a vara cai para a frente, corre na direita até s 1100 e a esquerda apanha-a em s 1500: **apontada à garganta do inimigo, com o
pano pendurado entre os dois**. No 13: direita (-250, -100, 1130), esquerda (-150, -448, 1298), ponta (62, -1188, 1655). Segura até o 23; volta ao ombro até o 36.

### `order`: bate, ergue, aponta
| Quadros | O que acontece |
|---|---|
| 1–7 | a vara sai do ombro e **escorrega na mão até s 1100**, a prumo, à direita: palma (-330, -180, 1100) |
| **8 e 13** | **bate o pé da vara no chão, duas vezes** (som). Salto de 60 entre as duas |
| 14–23 | ergue-a a prumo com a direita: palma (-260, -140, 1950), **ponta a z 3200**. O braço esquerdo abre, o peito também |
| 22–29 | **o pano abre:** as duas tiras enchem e separam-se 40° para lados opostos |
| 30–36 | a vara cai para a frente até 10° acima da horizontal e **aponta o alvo. A ordem vale no 36 (1,17 s)** |
| 36–46 | segura, joelho esquerdo travado |
| 47–58 | a vara volta ao ombro |

**Do 14 ao 46 está aberto:** quem o ferir aí corta a ordem. O jogo só aplica o efeito no 36.

### `death`: agarra-se à vara e o couro cobre-o
| Quadros | O que acontece |
|---|---|
| 1–8 | o golpe dobra-o; crava o pé da vara no chão à direita (8), agora com as duas mãos |
| 9–24 | o joelho bom cede e chega ao chão no 24; a perna esquerda, que não dobra, escorrega **reta para a frente** |
| 25–40 | desce pela vara, mão abaixo de mão; levanta o queixo e olha para os lados, contando |
| 38–54 | a esquerda escapa (38); tomba para a **esquerda**, longe da vara: cotovelo no 47, ombro no 50, **a cabeça por último no 54**; o tronco roda um pouco para a frente |
| 41–58 | a vara cai para a frente e para a direita, bate no 52, para no 58; o pano assenta no chão, ao lado da cabeça, no 60 |
| 44–64 | o chapéu sai para trás no 44, bate no 56, para no 64 a 250 da cabeça |
| 50–66 | **a capa cai por cima dele:** as duas abas descem até tocar o chão, na frente e atrás |
| 70–78 | tudo parado do 70 em diante |

**Repouso:** sobre o lado esquerdo, meio de bruços, perna esquerda reta e direita dobrada a 60°. Ponto mais alto, a almofada, em z até 430 (estimado). A 52°: meia-lua de couro claro que
cobre meio corpo, perna de bota branca de cal, duas tiras de tijolo no chão, chapéu à parte. Martim acaba encolhido e Pero sobre o braço: nenhum dos dois é coberto por uma peça. Sem
sangue. Ocupa 1,9 × 0,95 m; com a vara, até 2,6 × 1,8.
**Volumes rígidos ao deitar:** nada duro fica nas costas nem por baixo, a não ser a corda no flanco. Ali ela achata: até 15 dentro do corpo e 0 dentro do chão. A almofada fica por cima.

## 8. Ossos extras e encaixes
**Doze** além dos 52, no limite de 64:
- `sec_arma` (mão direita); `sec_chapeu` (filho de `Head`);
- `sec_pano_1` (filho de `sec_arma`, os 150 de cima das duas tiras), `sec_pano_A` e `sec_pano_B` (filhos dele, uma tira cada);
- `sec_capa_F` e `sec_capa_T` (filhos de `Spine2`): as abas da frente e de trás, abaixo do corte. Acima dele, pesos de `Spine2` e `RightShoulder`, com `RightArm` até 45% por fora do ombro;
- **túnica, cinco:** `sec_tunica_FE` e `FD` seguem as coxas; **`sec_tunica_F` no meio da frente e `sec_tunica_T` no meio das costas** só obedecem ao peso; `sec_tunica_TT` sai do meio das costas
  até a barra e é filho de `T`, para o pano de trás deitar no chão.

**Por que o osso do meio:** com colunas só sobre as pernas, a saia da Catarina ficou armada em arco, 126 a 158 no ar. Aqui o meio da frente cai entre as coxas e o das costas dobra e deita.
- `comum/saia.py` já aceita: nome que acaba em F ou T conta metade para cada perna. `cima` = FE, FD, F, T; `baixo` = TT.
- Pesos: largura de 90 para o meio da frente, com troca de 60 para cada lado; nos lados, abaixo do corte, `UpLeg` até 50%.
- **Capa:** o `saia.py` prende ao quadril todo osso sem pai na lista. Use o que o Afonso usa, painéis presos a `Spine2`.
- **Metas:** perna fora 0 nos ciclos e em repouso, até 25 em trânsito; barra, meio incluído, até 30 do chão na pose final; pano dentro do chão até 10.

**Encaixes para troca:** cabeça (chapéu), peito (capa, almofada e corda, juntas), braços, pernas, pés, arma (vara e pano). Ver `design.json`.

## 9. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` | Novo |
|---|---|---|
| Corpo, cabeça, mãos, cabelo | `corpo.Corpo`, `cabeca`, `olhos`, `mao_antebraco`; `mechas.calota` | alvos e rosto |
| Túnica | `roupa.casca_pano`, `manga`, `costurar`, `Saia`, `malha_saia`, `beirada_virada` | calha da corda |
| Pesos da túnica | `saia_perna.pesos` como modelo | coluna do meio, na frente e atrás |
| Calça, botas, cinto, gola | `roupa.calca`, `calcado`, `cinto`; `cabeca_pano.Gola` | cano alto e mole |
| **Chapéu** | `chapeu.Feitio` com aba reta e `Mordida` estreita | pintura de feltro |
| **Capa** | `avental.folha`, `pesos_de`; `assento.passar` | peça nova: abas, corte, almofada |
| **Corda** | `avental.assentar` para o caminho; `roupa.tubo` | torção de três pernas |
| **Vara** | `estudio/props_base.py`; o cabo da pá da Maria | — |
| Pano de sinal | `avental.fita_pano`; `pendurado.pendular` para o balanço | duas tiras num pivô só |
| Queda | `pouso.cabeca`, `deita`, `braco` | — |
| Forro, atlas, exportação | `avesso`, `atlas`, `montar`, `gerar` | — |

Não servem aqui: avental, lenço, touca, saia de baixo, rolo de manga.

## 10. Onde cada detalhe é feito
Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Capa com corte, dobras e almofada; duas voltas de corda; corte do chapéu; tiras do pano | malha | malha simples; corda com 5 lados |
| Torção da corda, pesponto da almofada, rugas da bota | relevo e cor; contorno da corda ondulado | cor e relevo |
| Linha da água, cal, poros do couro, barba | cor e rugosidade | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Vara mais alta que ele, pano tijolo em duas tiras | 2,35 m ao ombro, pano a 2 m de altura; ergue-se a 3,2 m na ordem | sinal que se vê de longe |
| Capa de um lado só, com corda a tiracolo | meia-lua de couro cru, almofada com calha, duas voltas de corda | couro de trabalho |
| Chapéu de feltro com um corte | Ø 380, aba reta, V de 46 × 30 com a ferida clara | feltro com aba, 1310–1440 |
| Bate duas vezes, ergue, aponta | `order`: 8, 13, 23, 36 | |
| Joelho duro | perna esquerda reta em todas as ações | |

## Orçamento
Cheia: **17 550** de 18 000. Leve: **4 580** de 5 000. Por peça no `design.json`. O que sobrar vai para a borda da capa.

## Notas para o Modelador
**Essencial, nesta ordem:** ombro direito muito maior; pano tijolo no alto; chapéu escuro e reto; corda assentada na calha; perna esquerda reta; marca de cal.
**Pode simplificar:** calça, atacador, dentro da copa.
**Não incluir:** ferro na vara, riscas de medida, bolsa, faca, maço, insígnia, cinto por cima da corda, pano rasgado, tijolo na roupa.
**Corpo:** os prontos saíram magros. Quero 470 de ombro a ombro **antes** de vestir.
**T-pose:** a vara fica deitada ao longo de Y, à altura da mão, com o pano a prumo; a aba da capa sobe com o braço pelo corte. Chapéu e sola somam ~2,6%, dentro dos 5%.

## Histórico de correções
- 2026-12-24 — A vara escorregou para trás: antes o pé ia a 1038 à frente, agora a **597** (teto 600) no parado, a andar e a correr. A mão direita passa de s 1100 para **680**; no `attack`,
  no `alert` e no `order` a vara corre na mão até onde já estava, e os alvos desses golpes não mudaram.
- 2026-12-24 — O apoio passou de x -290 para **-215**: a -290 ficava fora do osso do ombro e a vara atravessava a carne. Calculado, não visto em render.
- 2026-12-24 — Tabela dos quatro novos atualizada com Egas e Senhorinha desenhados.
