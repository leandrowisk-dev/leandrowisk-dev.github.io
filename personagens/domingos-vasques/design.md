# Domingos Vasques, "o Cravo" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dele. Frente = -Y, esquerda dele = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção** a partir das medidas da primeira dupla: o Modelador mede o corpo pronto e
mantém as folgas. Números de tela são calculados; o render confirma. Detalhe para máquina: `design.json`.

## Conceito visual
**"A bigorna saiu para a rua."** Um barril de couro chamuscado sobre pernas curtas, com a tenaz e o martelo na frente da barriga, como se a
peça ainda estivesse em brasa entre os dois. A ferradurinha no peito lembra que ele ferrava bicho, não gente.

## 1. Silhueta e leitura
- **Forma base: barril.** Barriga à frente, costas para trás, avental que cai a prumo da barriga até a canela.
- **Elemento marcante:** couro escuro de peito a canela, com dois braços claros e nus saindo dos lados e **duas ferramentas de ferro
  convergindo** na frente.
- **Proporção:** 1,68 m, ~7,2 cabeças, pernas curtas. Barriga dura de quem levanta peso; nada de balão nem de caricatura.
- **Assimetria:** tenaz comprida à esquerda, martelo curto e mais alto à direita; ferradura no lado esquerdo do peito; sobrancelha direita
  queimada pela metade; reforço de couro na coxa esquerda.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Avental de couro | 25 × 36 px | 39 × 56 px | clarear a crista do couro 10%, nunca a base |
| Touca, bola escura | 11 px | 17 px | baixar a gola 10 |
| Ombros claros com as correias escuras | 28 px; correia de 3 px | 44 px; 5 px | correia até 65 de largura |
| Tenaz | 20 × 3 px | 31 × 5 px | abrir a boca mais 3° |
| Cabeça do martelo | 6 × 2 px | 10 × 3 px | erguer 40, nunca aumentar |

**Valores** (luminância linear; chão 0,03 a 0,05): linho 0,40; pele 0,25; madeira 0,26; ferro 0,16 com faces claras de 0,54; cabelo 0,14;
couro 0,09, com crista de 0,16; calça 0,07; touca 0,05.

### Por que não se confunde com a primeira dupla, nem em cinza
O risco real é o Estêvão: os dois têm **cabeça escura sobre ombro claro**. O que separa:
| | Domingos | Estêvão |
|---|---|---|
| Frente vista de cima | **escura, do peito à canela** | clara, com risca escura no meio |
| Ombros | redondos, com duas correias escuras; braço **nu desde o ombro** | bloco reto de velo; manga até o cotovelo |
| Costas | camisa clara cortada por um **Y escuro**, até meia coxa | velo e, abaixo, túnica escura |
| Cabeça | bola lisa, sem cabelo no alto; bigode | mechas e barba cheia |
| Barra | canela, z 250, só na frente | meia coxa em volta toda |
| Pose | tronco para **trás**, duas mãos separadas, duas ferramentas | tronco para a frente, um machado atravessado |

Da Constança: ela inclina para a frente, com uma mão vazia adiantada e a outra baixa; ele inclina para trás, com as duas mãos cheias e juntas.

## 2. Corpo
- 50 anos. Barriga cheia que começa sob o peito e passa por cima do cós; costas largas; **braço e antebraço grossos**; pescoço curto com
  papada; perna curta e forte.
- **Rosto simples:** quadrado, nariz largo e amassado para a esquerda, olho apertado de fumo, **bigode grisalho grosso** que cobre o lábio;
  barba de três dias só na cor. Assimetrias: nariz torto, metade de fora da sobrancelha direita queimada, orelha esquerda amassada.
- **Cabelo** grisalho: só têmporas e nuca, 12 de comprimento.
- **Pele** avermelhada no rosto e no antebraço; seis cicatrizes claras de faísca, de 3 a 8, nos antebraços; fuligem nos nós dos dedos e
  nas unhas. Braço de cima mais claro. Rugosidade 0,55 a 0,65.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | **Calça de lã** | 2,5 / 4; joelho 10 | larga e curta; sobra em duas rugas sobre o sapato | amarrada na cintura, escondida |
| 2 | **Sapatos** | sola 6, corpo 3 / 6 | cano de 100, bico quadrado de tão gasto; duas marcas de brasa no peito do pé | tira com nó por fora |
| 3 | **Camisa de linho** | 1,5 / 15 no corpo | larga, cai por fora; barra em z 650 atrás e dos lados, com 6 pregas que nascem da correia da cintura; na frente some sob o couro | gola com cordão |
| 4 | **Rolo no ombro** | rolo de 42 × 20 | a manga inteira enrolada até o alto do braço, 4 voltas; 3 rugas do rolo à gola | o próprio aperto |
| 5 | **Avental de couro** | 3 / 8 na barriga | ver abaixo | correias em Y; correia na cintura |
| 6 | **Ferradura de burrinha** | 80 × 70 × 6 | no lado esquerdo do peito do avental, z 1235, pontas para cima | dois cravos dobrados por dentro do couro |
| 7 | **Touca justa** | 2,5 / 4 | ver abaixo | aperto; sem fita no queixo |

### O avental de couro (a peça principal)
- **Uma pele só**, grossa. Peito de 270 de largura (z 1325), abre para cobrir a barriga até 80° de cada lado; na barra, 560. **Atrás é aberto.**
- **A barriga empurra e o couro cai a prumo:** do ponto mais à frente (z ~1030) ele desce reto, 40 a 90 longe das coxas. Couro grosso não faz
  prega miúda: **duas ondas largas** nascem dos cantos da cintura, e a barra ondula 25.
- **Fenda no meio**, de z 560 até a barra: o ferrador prende o casco entre os joelhos. As duas abas passam 30 uma sobre a outra; parado, não se
  vê a calça pelo vão. É também o que deixa cada perna levar a sua aba.
- **Beirada cortada a faca**, sem bainha: parede de 3 clara, camurça à vista, contorno torto de pele. Avesso camurça.
- **Chamuscado** na barra (pintado mais baixo que a proposta, z 950 a 500, para não virar camuflagem): escurece em mancha, com 9 pingos de brasa. Três **mordidas de fogo** na beirada, de 8 a 20,
  de verdade na malha.
- **Reforço** de 150 × 110 na coxa esquerda, costurado, onde o casco apoia. É o único remendo.
- **Correias em Y:** duas de 55 sobem do peito, passam pelos ombros e se juntam atrás, em z 1190, numa só, que desce até a correia da cintura
  (32, z 1005, nó de lado, à direita). O peso pende do ombro, não do pescoço.

### A touca
Duas metades de lã pisoada com **costura do meio** em relevo de 3. Justa: cobre o alto e a nuca e para **acima da orelha**, com beirada virada de
18. Um afundado de cada lado, atrás da têmpora. Sem ponta no alto. Marca de suor clara na testa.

### Gola: não repetir a fresta
A borda de dentro da gola **já nasce como fundo do vão**: desce 45 por dentro, entra até 30 e encosta no pescoço, com os mesmos pesos da pele que
está ali; a pele escondida recua 6. Vale para cheia, leve e `_mixamo.fbx`. O avental fica 12 longe da gola. **Teste:** cabeça a 40° para cada lado e
25° para baixo; a papada não pode atravessar o linho.

## 4. Martelo de ferrador
Comprimento **320**, ~0,8 kg (estimado). Bate cravo; não é marreta nem martelo de guerra.
| Parte | Medida |
|---|---|
| **Cabo** | freixo; oval de 32 × 25, barriga no meio, 26 × 20 junto à cabeça; aparece 8 acima do olho |
| **Cabeça** | 110 de ponta a ponta, 35 de altura no olho; centro a 303 do pé do cabo |
| **Face** | redonda Ø 34, abaulada 1,5, **polida e clara**, com beirada amassada 1 a 2 para fora |
| **Cunha** | o outro lado afina para um gume rombo de 30 × 6, virado para cima e para baixo |
| **Olho** | parede de 6; canto escuro; corpo **martelado**, batidas de ~14 |

**Mão:** centro da palma a 70 do pé do cabo. Não corre.

## 5. Tenaz
Comprimento **480**, ~1,1 kg (estimado). Duas metades iguais, cruzadas num rebite.
| Parte | Medida |
|---|---|
| **Boca** | da ponta ao rebite, 140; os últimos 60 são a mordida: chata, 26 de largura, com uma meia-cana de Ø 30 no meio |
| **Rebite** | Ø 20, cabeça batida, 5 saliente; as duas metades passam uma sobre a outra, 12 + 12 |
| **Hastes** | 340; de 16 × 12 no rebite para Ø 10 na ponta, com calombo Ø 13; levemente abertas |
| **Uso** | boca clara de atrito; pega e resto pretos de forja; batida rasa ao longo das hastes |

**Mão:** centro da palma a 90 da ponta das hastes, ou seja, **a 250 do rebite e a 390 da ponta da boca**.

**Abertura que a mão aguenta** (calculada nesse ponto):
| Estado | Ângulo entre as metades | Boca | Entre as hastes, na palma |
|---|---|---|---|
| Parado | 5° | ~12 | ~64 |
| Aberta, no golpe (proposta) | 16° | ~39 | ~112 |
| Mordendo um cabo de 33 (proposta) | 14° | ~33 | ~103 |

**Como ficou:** a tenaz abre no máximo 8°, porque a mão fica parada nos cabos (decisão do Diretor). Na pose parada os dedos abraçam as **duas** hastes; aberta, o polegar segura uma e os dedos empurram a outra.

## 6. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `couro` | #7B4A2A | dominante: avental; correias e sapatos em `couro__escuro` | a única armadura da vila, e é de trabalho |
| `linho` | #C0B394 | secundária: camisa e rolos | |
| `fuligem` | #4A3B30 | touca; calça em `fuligem__calca`, mais clara | vinte e três fios |
| `ferro` | #8F9092 | martelo, tenaz, ferradura | |
| `madeira` | #A98457 | cabo do martelo | |
| `pele` | #B27E62 | corpo | corada de forja |
| `cabelo` | #6E665C | bigode, têmporas, sobrancelha | |
| `olhos` | #5A4C3C | olhos | |

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Couro do avental | #7B4A2A | #97613A | #47291A | 0,58; barriga **0,42** | 0 | grão de 0,8; vinco largo; lustro onde ele encosta na bancada | `couro`, com `fabric_leather_02` |
| Chamuscado | #3A281E | — | #2E2019 | 0,88 | 0 | manchas de beira difusa; pingo com borda levantada 0,4 | por código, **novo** |
| Beirada e avesso | #9A7650 | #B08C64 | #6A4E34 | 0,88 | 0 | camurça | `camurca` |
| Correias, sapatos | #5E3A22 | #835A38 | #341F13 | 0,60; quina 0,42 | 0 | vinco no nó e no peito do pé; bico raspado | `couro` |
| Linho da camisa | #B8AB8C | #CABFA3 | #857A60 | 0,92 | 0 | fio de 1,3; fumo leve nos ombros; avesso #6E6450 | `linho`, com `hessian_230` |
| Lã da touca | #4A3B30 | #5C4B3E | #2A211B | 0,94 | 0 | pisoada, quase sem trama; costura no meio | `pano`, trama fraca |
| Lã da calça | #5A4C3F | #6A5A4B | #352B23 | 0,96 | 0 | trama aberta; poeira só na canela | `la_aberta` |
| Corpo do martelo | #6F7074 | #8B8C90 | #47484C | 0,46 | **0,92** | martelado de ~14, 0,6 de fundo; canto escuro | `metal(martelo)`, `aco` |
| Face e gume | #C2C4C7 | #D6D8DA | #96989B | **0,20** | **1,0** | riscos finos de cravo; a peça mais clara da ferramenta | `metal(riscos)` |
| Tenaz, preto de forja | #5C5C5F | #77787B | #3A3A3D | 0,52 | **0,90** | martelado raso ao longo da haste | `metal(martelo)` |
| Tenaz, boca e pega | #A9ABAE | #C0C2C5 | #7C7E81 | **0,28** | **1,0** | polida de atrito; passagem para o preto em 40 | `metal(riscos)` |
| Ferradura | #8D8C8A | #B4B4B2 | #55524E | 0,34; aro 0,20 | **0,95** | aro de fora gasto e claro; dois pontos de ferrugem #6B4A36 (fosca, sem metal) no furo | `metal` |
| Cabo do martelo | #A98457 | #BE9A6C | #6F5234 | 0,78; pega **0,44** | 0 | veio ao longo; pega #7F5F3B; pé esgarçado | `madeira` |
| Pele | #B27E62 | #C39277 | #99593F | 0,60 | 0 | poro; cicatriz de faísca; fuligem nos nós | `pele_base`, `mao`, `rosto` |
| Cabelo e bigode | #6E665C | #948B7F | #3F3831 | 0,70 | 0 | fio na direção da mecha; amarelado de fumo sob o nariz | `cabelo` |

**Metal:** só lê como metal com painel claro e vão escuro para refletir. **Teste do couro:** ao lado do velo do Estêvão e do linho da camisa, os três
têm de brilhar diferente. Se o avental parecer plástico, suba a rugosidade fora da barriga; não escureça.

## 7. Pose parada
Pés a 440, pontas 25° para fora, joelhos a 8°; quadril 40 à frente e **tronco 8° para trás**; queixo baixo, olhar de quem confere serviço ruim.
As duas mãos na frente da barriga, abertas, cotovelos longe do tronco.

| Ponto | Posição | Conta |
|---|---|---|
| Palma esquerda, tenaz | (205, -330, 985) | a ~490 do ombro; **alcance estimado de 565**: cotovelo a ~60° |
| Ponta da boca da tenaz | (43, -678, 1053) | 25° para o centro, subindo 10° |
| Ponta das hastes | (242, -250, 969) | folga ao avental: 20 ou mais |
| Palma direita, martelo | (-235, -300, 1010) | a ~455 do ombro: cotovelo a ~73° |
| Centro da cabeça do martelo | (-126, -456, 1144) | cabo a 35° para o centro e 35° para cima; face para baixo e para a frente |

Frente do avental estimada em y -270 a z 1000. Dedos ao couro: 15 ou mais. Os alvos são o centro da palma, já com o raio da pega, como em
`comum/pose.palma`. **Se a barriga sair maior, empurre as duas mãos para a frente juntas**; não abra os braços para os lados.

## 8. Ações
30 quadros por segundo.
| Ação | Quadros | Corpo |
|---|---|---|
| `idle-loop` | 96 | a barriga respira e empurra o couro 6; o peso vai aos calcanhares e volta; a tenaz abre e fecha 2°, de cisma |
| `walk-loop` | 30 | passo curto, bamboleio de 25 para cada lado, tronco para trás; ferramentas baixas, apontadas para a frente; cada aba do avental bate no joelho do seu lado e cai um quadro depois |
| `run-loop` | 20 | corre ereto, pernas curtas e rápidas, barriga atrasada 2 quadros; martelo junto ao peito, tenaz fechada ao lado da coxa; a fenda abre e fecha |
| `attack` | 40 | uma martelada em diagonal, de cima do ombro direito, com acerto no 13; vale o `animacao.md` (a versão de agarrar e bater duas vezes, abaixo, não foi usada) |
| `hit` | 14 | a barriga absorve: o couro treme, o tronco vai 10° para trás, tenaz e martelo cruzam na frente; não tira os pés do chão e devolve o peso com um bufo |
| `death` | 76 | ver abaixo |
| `alert` | 36 | avistou o inimigo: susto no 5, pose forte no 13 com o martelo apontado e a tenaz aberta; segura até o 23 e volta |

### `attack`: agarra, puxa, bate, bate
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–7 | abre os dois braços: tenaz para a esquerda e **aberta a 8°**, martelo sobe atrás do ombro direito | palmas: esquerda (330, -150, 1060), direita (-360, 180, 1440) |
| 8–11 | passo de 280 com o pé esquerdo; a tenaz entra de fora para dentro | |
| 12 | **morde** (fecha um pouco), com tranco de um quadro | palma (170, -600, 985); boca a ~985 à frente |
| 13–18 | **puxa** com o corpo todo: quadril gira 30°, o peso volta ao pé direito, a esquerda recolhe para a cintura | palma (215, -285, 965): 315 de puxão |
| 19–21 | **primeira batida**, por cima do ombro. Acerto no **21** | cabeça do martelo em (-10, -740, 1000), ~115 à frente da boca da tenaz |
| 22–25 | o martelo **quica** só 320 | |
| 26–27 | **segunda batida**, mais curta. Acerto no **27** | 40 mais baixo |
| 28–33 | a tenaz abre e larga; ele olha o que bateu | |
| 34–54 | recolhe o pé e volta, desacelerando | |

Dano em 20–21 e 26–27; de 12 a 27 o outro está preso. Cancelável do 42. O martelo nunca passa a menos de 60 da mão esquerda nem do rebite. Lê a 52°
porque abre a mais de 1 m entre as mãos no 7 e fecha tudo no centro no 21.

### `death`: senta, e o couro cobre as pernas
| Quadros | O que acontece |
|---|---|
| 1–8 | leva o golpe na barriga; a esquerda abre e a **tenaz cai** primeiro, bate no chão no 12, para no 18, à esquerda dele |
| 9–18 | passo atrás, a mão esquerda vai à ferradura no peito |
| 19–31 | os joelhos cedem; **senta de uma vez**, impacto no 30: barriga e couro sacodem 3 quadros atrás |
| 32–46 | fica sentado, joelhos meio abertos; cada aba escorre sobre a sua coxa e o meio afunda entre as duas; o martelo bate no chão **uma vez**, sem força (40) |
| 47–62 | deita de costas, um pouco para a direita; as pernas escorregam até quase esticar; a mão abre ao lado do martelo |
| 63–76 | o couro assenta até o 70 e **para**; a mão esquerda fica na ferradura |

Sem sangue. Fica de barriga para cima: o Estêvão cai de lado e a Maria, de frente. Ocupa até 1,8 × 1,2 m com as ferramentas.

## 9. Ossos extras e encaixes
**Oito** além dos 52: `sec_arma` (martelo); `sec_tenaz` (filho de `LeftHand`) e `sec_tenaz_b` (a outra metade, gira no rebite);
`sec_avental_E1/E2` e `sec_avental_D1/D2`; `sec_camisa_T` (barra de trás da camisa). **O grupo previa até 6 para homem**: ver "Decisão pendente".

**Por que o avental cai certo:** na `death` do Estêvão, um painel só na frente servia às duas coxas, e elas o furaram em até 79. Aqui:
- são **duas colunas, uma por perna**, e não um painel central: até 60 do meio cada lado é de um osso; no meio, metade de cada, e por isso o
  couro afunda entre as coxas em vez de esticar como tampa;
- abaixo de z 560 a fenda separa mesmo: cada aba tem só o osso do seu lado;
- `E1/D1` (z 900) aceitam giro e posição; `E2/D2` (z 500), giro, posição e **escala** (0,4 a 1,2; couro encolhe menos que lã);
- o pano é **aberto atrás**: não há tubo para endurecer. Peso de couro: cai rápido, balança pouco, não esvoaça;
- simular com `comum/saia.py` (os nomes acabam em E e D, como ele espera), com o sinal de dobra mais duro que o da lã.

**Encaixes para troca:** cabeça (touca), peito (avental, correias e ferradura), braços (nus do ombro ao punho), pernas, pés, arma (martelo e tenaz).

### Decidido: ficam os ossos extras
Se um dia 6 ossos for teto firme: sai `sec_camisa_T` (a barra vai com as coxas) e sai `sec_tenaz_b` (tenaz rígida, quase fechada). O segundo corte custa
caro: sem a boca abrir e morder, o golpe perde a parte que é dele.

## 10. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` | Novo |
|---|---|---|
| Corpo, cabeça, mãos | `corpo.Corpo`, `cabeca`, `olhos` | alvos e rosto dele; **braço nu do ombro ao punho**: `mao_antebraco` corta no cotovelo, aqui o corte sobe a \|x\| 250 e precisa de 3 voltas de aresta no cotovelo |
| Camisa, corpo | `roupa.casca_pano` | folga de 15, sem cinto |
| Camisa, barra | `roupa.Saia`, `malha_saia` | só atrás e dos lados, 6 pregas |
| **Rolo no ombro** | `roupa.rolo_manga` como base | posição e **pesos novos** (Arm 0,8, Shoulder 0,2; a função atual supõe o cotovelo) |
| Gola | `roupa.gola` | borda funda de nascença, 45 |
| Calça, sapatos | `roupa.calca`, `calcado`, `no` | mais larga e curta; bico quadrado |
| **Avental de couro** | a base com parâmetros feita para o avental da Maria | couro de 3, sem bainha, fenda, mordidas de fogo, duas ondas em vez de pregas |
| **Correias em Y** | `roupa.cinto`, `malha.varrer` | trajeto novo sobre o ombro; pesos de `Spine2` com até 25% de `Shoulder` |
| **Touca** | `panos.lenco` (casca da cabeça com borda varrida) | outra borda, costura do meio, orelha de fora. Serve depois ao Pero |
| Bigode, têmporas | `mechas.plantar`, `sobrancelhas` | forma do bigode; sobrancelha direita pela metade |
| **Martelo, tenaz, ferradura** | `estudio/props_base.py`, `montar.de_prop`, pintura de metal do Estêvão | peças novas; a tenaz em duas metades, cada uma no seu osso |
| Forro, atlas, exportação, simulação | `avesso`, `atlas`, `montar`, `gerar`, `saia` | — |

## 11. Onde cada detalhe é feito
Só está no design o que alguém vai fazer. Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Fenda, ondas e barra do avental, correias em Y, rolo do ombro, bigode, as duas metades da tenaz | malha | malha simples |
| Mordidas de fogo, reforço, nó da correia, ferradura com 6 furos, calombo das hastes, costura da touca | malha | 1 mordida em malha; resto em relevo |
| Vincos do couro, martelado, pesponto do reforço | relevo e cor | cor |
| Chamuscado, pingos, barba de três dias, cicatrizes, fuligem, lustro | cor e rugosidade | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Barriga à frente, costas para trás, pernas curtas | barril, tronco 8° para trás, couro a prumo da barriga | baralho de formas: só ele é barril |
| Avental comprido chamuscado, touca justa | uma pele até a canela com fenda; touca de duas metades | poema inglês: aventais de couro de touro que guardam a canela das faíscas |
| Ferradura de burrinha no peito | 80 × 70, polida, com dois cravos dobrados | ferraduras medievais de museu, reduzidas |
| Tenaz agarra, martelo bate curto duas vezes | duas metades que abrem e mordem; acertos no 21 e no 27 | martelo de ferrador: uma face plana e outra em cunha |

## Orçamento
Cheia: **17 450** de 18 000. Leve: **4 550** de 5 000. Por peça no `design.json`. O que sobrar vai para a barra do avental e o cotovelo.

## Notas para o Modelador
**Essencial, nesta ordem:** avental que cai da barriga, com espessura e fenda; braços nus e grossos com rolo no ombro; tenaz que abre; touca lisa;
correias em Y; ferradura.
**Pode simplificar:** calça (só canela e trás da perna aparecem), camisa sob o couro (apagar), furos da ferradura na leve.
**Não incluir:** luva, barba cheia, cinto com fivela, bolso, bota alta, armadura, bigorna, brasa acesa, sangue, sujeira no rosto.
**Corpo:** o do Estêvão saiu atlético com os valores do design. Por isso os alvos daqui já vêm mais fortes, e `stomach-pregnant-incr` parte de 0,45,
não de 0,35. Se ainda sair reto, vá até 0,60. A barriga tem de aparecer **no perfil com o avental vestido**.
**T-pose:** martelo e tenaz ficam deitados ao longo de Y, na altura das mãos: não mudam a altura medida.
